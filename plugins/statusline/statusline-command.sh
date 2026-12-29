#!/usr/bin/env bash
# Claude Code Status Line
#
# Line 1 (항상): Model effort | wt/Dir | Branch | ctx Context% | Tokens
#   - 아이콘 없이 | 와 색으로 구분한다. 타이틀은 숫자만으로 뜻을 알기 어려운 ctx 에만 붙인다
#   - effort / wt / branch / tokens 는 해당 값이 있을 때만 칸이 생긴다
# Line 2 (사용량 값이 있을 때): 5h XX%  ·  7d XX%
#
# stdin으로 세션 상태 JSON을 받는다 (settings.json 의 statusLine.command).
# Windows Git Bash 는 프로세스 생성이 느리므로 jq 는 한 번만 부르고 나머지는 bash 내장 기능으로 처리한다.
# 원본: 노션 "클로드코드 스태터스 라인 세팅 스크립트"

input=$(cat)

# ── 필드 추출 (jq 1회, 빈 값이 유지되도록 공백이 아닌 구분자 \x1f 사용) ──
settings="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/settings.json"
[ -f "$settings" ] || settings=/dev/null
IFS=$'\x1f' read -r model effort workspace_dir git_worktree git_branch context_pct tok_in tok_max rl_5h rl_7d acw reset_5h reset_7d <<< "$(
  jq -r --rawfile cfg "$settings" '($cfg | fromjson? // {}) as $s
  | (.model.id // "" | sub("\\[1m\\]$"; "") | sub("-[0-9]{8}$"; "")) as $m
  | ($m | split("-")[1] // "") as $alias  # claude-opus-5-6 -> opus. 별칭은 최신 버전에만 적용되지만 여기서는 구분하지 못함
  | [
    (.model.display_name // "Unknown"),
    (.effort.level // ""),
    (.workspace.current_dir // .cwd // ""),
    (.workspace.git_worktree // ""),
    (.worktree.branch // ""),
    (.context_window.used_percentage // ""),
    (.context_window.total_input_tokens // ""),
    (.context_window.context_window_size // ""),
    (.rate_limits.five_hour.used_percentage // ""),
    (.rate_limits.seven_day.used_percentage // ""),
    ($s.modelSettings[$m].autoCompactWindow // $s.modelSettings[$alias].autoCompactWindow // $s.autoCompactWindow // ""),
    (.rate_limits.five_hour.resets_at // ""),
    (.rate_limits.seven_day.resets_at // "")
  ] | map(tostring) | join("\u001f")' <<< "$input" | tr -d '\r'
)"

# 폴더 이름 (Windows 경로의 \ 도 처리)
workspace_path=${workspace_dir//\\//}
workspace_path=${workspace_path%/}
workspace_name=${workspace_path##*/}
[ -n "$workspace_name" ] || workspace_name="~"

# 브랜치 (JSON 우선, 없으면 git 직접 호출)
if [ -z "$git_branch" ] && [ -n "$workspace_dir" ] && [ -d "$workspace_dir" ]; then
  git_branch=$(git -C "$workspace_dir" rev-parse --abbrev-ref HEAD 2>/dev/null)
fi

# 소수점 버리고 정수로 (첫 API 응답 전에는 값 없음)
context_pct=${context_pct%%.*}
rl_5h=${rl_5h%%.*}
rl_7d=${rl_7d%%.*}

# ── 사용량: 창끼리 공유 ──
# 응답이 없는 창의 값은 옛것이라 파일로 나눠 씀. 초기화 시각이 늦은 쪽, 같으면 사용률이 큰 쪽이 최신
rl_file="$HOME/.claude/statusline-rate-limits"
printf -v now '%(%s)T' -1

# latest <이 창 %> <이 창 초기화 시각> <파일 %> <파일 초기화 시각> -> pct, reset
latest() {
  pct=$1 reset=${2%%.*}
  [[ $pct =~ ^[0-9]+$ && $reset =~ ^[0-9]+$ ]] && [ "$reset" -gt "$now" ] || { pct="" reset=0; }
  if [[ $3 =~ ^[0-9]+$ && $4 =~ ^[0-9]+$ ]] && [ "$4" -gt "$now" ]; then
    if [ "$4" -gt "$reset" ] || { [ "$4" -eq "$reset" ] && [ "$3" -gt "$pct" ]; }; then
      pct=$3 reset=$4
    fi
  fi
}

f5p=- f5r=- f7p=- f7r=-
[ -f "$rl_file" ] && read -r f5p f5r f7p f7r < "$rl_file"
# 7d 초기화 시각은 계정마다 하나라 계정 구분에 씀. 이 창 값과 다르면 다른 계정이 쓴 줄이므로 무시
r7_own=${reset_7d%%.*}
if [[ $rl_7d =~ ^[0-9]+$ && $r7_own =~ ^[0-9]+$ && $f7r =~ ^[0-9]+$ ]] && [ "$r7_own" -gt "$now" ] && [ "$f7r" -gt "$now" ] && [ "$f7r" != "$r7_own" ]; then
  f5p=- f5r=- f7p=- f7r=-
fi
latest "$rl_5h" "$reset_5h" "$f5p" "$f5r"; rl_5h=$pct r5=$reset
latest "$rl_7d" "$reset_7d" "$f7p" "$f7r"; rl_7d=$pct r7=$reset
shared="${rl_5h:--} ${r5} ${rl_7d:--} ${r7}"
[ "$shared" != "$f5p $f5r $f7p $f7r" ] && { printf '%s\n' "$shared" > "$rl_file"; } 2>/dev/null

if [ -n "$context_pct" ]; then
  context_display="${context_pct}%"
else
  context_display="--"
fi

# 8200 -> 8k, 1234567 -> 1.2M
humanize() {
  local n=$1 tenths
  if [ "$n" -ge 1000000 ]; then
    tenths=$(( (n + 50000) / 100000 ))
    REPLY="$(( tenths / 10 )).$(( tenths % 10 ))M"
  elif [ "$n" -ge 1000 ]; then
    REPLY="$(( (n + 500) / 1000 ))k"
  else
    REPLY="$n"
  fi
}

# 토큰 (지금 컨텍스트에 들어있는 입력 토큰 / 자동 압축 값. 숫자로 정하지 않았으면 auto)
token_display=""
if [ -n "$tok_in" ]; then
  humanize "$tok_in"; token_display=$REPLY
  if [[ $acw =~ ^[0-9]+$ ]]; then
    [ -n "$tok_max" ] && [ "$acw" -gt "$tok_max" ] && acw=$tok_max
    humanize "$acw"; token_display="${token_display}/${REPLY}"
  else
    token_display="${token_display}/auto"
  fi
fi

# ── 색상 (1번째 줄에만 사용) ──────────────────────────────
RESET=$'\033[0m'; BOLD=$'\033[1m'; DIM=$'\033[2m'
BLUE=$'\033[34m'; GREEN=$'\033[32m'; YELLOW=$'\033[33m'
MAGENTA=$'\033[35m'; CYAN=$'\033[36m'; RED=$'\033[31m'

# 컨텍스트 색상: ~69% 초록 / 70~89% 노랑 / 90%+ 빨강, 값 없으면 흐리게
CTX_COLOR=$DIM
if [ -n "$context_pct" ]; then
  if   [ "$context_pct" -ge 90 ]; then CTX_COLOR=$RED
  elif [ "$context_pct" -ge 70 ]; then CTX_COLOR=$YELLOW
  else                                  CTX_COLOR=$GREEN
  fi
fi

SEP=" ${DIM}|${RESET} "

# ── Line 1 ───────────────────────────────────────────────
# 색 문법: 모델·effort 파랑 / 폴더 마젠타 / 브랜치 시안 / 컨텍스트군 상태색.
#          그룹 안에서 주 값은 볼드, 부 값은 볼드 없음.
#          구분자는 흐린 기본색, 노랑/빨강은 컨텍스트 경고 전용.
line1="${BLUE}${BOLD}${model}${RESET}"
[ -n "$effort" ] && line1+=" ${BLUE}${effort}${RESET}"

# 워크트리 하위 디렉토리에 있을 때만 "워크트리/" 를 앞에 붙인다 (부 값이라 볼드 없음).
# 워크트리 루트에 있으면 두 이름이 같으므로 생략.
line1+="${SEP}${MAGENTA}"
[ -n "$git_worktree" ] && [ "$git_worktree" != "$workspace_name" ] && line1+="${git_worktree}/"
line1+="${BOLD}${workspace_name}${RESET}"

[ -n "$git_branch" ] && line1+="${SEP}${CYAN}${git_branch}${RESET}"

line1+="${SEP}${CTX_COLOR}${BOLD}ctx ${context_display}${RESET}"
[ -n "$token_display" ] && line1+="${SEP}${CTX_COLOR}${token_display}${RESET}"

printf '%s\n' "$line1"

# ── Line 2 (사용량 값이 있을 때, 색상 없음) ───────────────
line2=""
[ -n "$rl_5h" ] && line2="5h ${rl_5h}%"
if [ -n "$rl_7d" ]; then
  [ -n "$line2" ] && line2="${line2}  ·  "
  line2="${line2}7d ${rl_7d}%"
fi
[ -n "$line2" ] && printf '%s\n' "$line2"

exit 0
