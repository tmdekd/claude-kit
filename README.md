# claude-kit

Claude Code 세팅을 플러그인으로 묶은 마켓플레이스입니다.

## 필요한 것

- Windows, Claude Code (`claude` 명령)
- Git Bash, jq, Python 3 (`python` 명령)

```powershell
winget install Git.Git
winget install jqlang.jq
winget install Python.Python.3.12
```

설치한 뒤 PowerShell을 새로 엽니다.

## 설치

1. PowerShell에서 기본 세트 설치

   ```powershell
   claude plugin marketplace add obra/superpowers-marketplace
   claude plugin marketplace add forrestchang/andrej-karpathy-skills
   claude plugin marketplace add anthropics/claude-plugins-official
   claude plugin marketplace add tmdekd/claude-kit
   claude plugin install kit-core@claude-kit
   ```

   전체 세트는 위 명령에 이어서 아래도 실행

   ```powershell
   claude plugin marketplace add anthropics/knowledge-work-plugins
   claude plugin install kit@claude-kit
   ```

2. 새 세션을 열고 `/settings:apply`로 원하는 설정만 고르기 (상태줄, 자동 업데이트도 여기서 켬. `kit`에만 있는 5개의 자동 업데이트는 `/plugin` → Marketplaces에서 켬)
3. 새 세션을 다시 열면 지침과 설정이 모두 적용됨

## 세트

| 세트 | 들어 있는 것 |
|---|---|
| `kit-core` (11개) | 아래 표의 플러그인 6개, `superpowers`, `andrej-karpathy-skills`, `mattpocock-skills`, `commit-commands`, `security-guidance` |
| `kit` (16개) | `kit-core` + `engineering`, `data`, `design`, `productivity`, `cowork-plugin-management` |

- `claude plugin list`에 `engineering`, `data`, `design`, `productivity`, `cowork-plugin-management`가 `@synced`로 있으면 이미 계정에서 들어온 것이므로 `kit-core`를 설치하세요.
- `kit`에는 Slack, Figma 같은 외부 서비스 연결이 36개(중복 포함) 들어옵니다. 쓰지 않으면 `kit-core`를 설치하세요.
- 세트로 설치한 플러그인은 하나만 끌 수 없습니다. 일부만 원하면 세트 대신 하나씩 설치하세요. 예: `claude plugin install eli5@claude-kit`

| 플러그인 | 하는 일 |
|---|---|
| `guidelines` | 작업 지침을 `~/.claude/CLAUDE.md`에 넣음 |
| `settings` | `/settings:apply`: 추천 설정 중 고른 것만 적용 |
| `statusline` | 모델, 폴더, 브랜치, 컨텍스트, 사용량을 보여 주는 상태줄 |
| `eli5` | `/eli5:eli5 <주제>`: 그림으로 쉽게 설명 |
| `ui-ux-pro-max` | 화면 디자인 자료 검색 ([원본](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), MIT) |
| `progress-panel` | 작업 단계를 보여 주는 [진행 상황 패널](https://github.com/tmdekd/cc-progress-panel) |

## 선택 설치

세트에는 없습니다. 필요한 것만 설치하세요.

- `humanize-korean`: AI가 쓴 한글을 자연스럽게 다듬기 ([원본](https://github.com/epoko77-ai/im-not-ai))

  ```powershell
  claude plugin marketplace add epoko77-ai/im-not-ai
  claude plugin install humanize-korean@im-not-ai
  ```

  `python3` 명령을 씀. `python3 --version`이 실패하면 `python.exe`를 같은 폴더에 `python3.exe`로 복사

  ```powershell
  $py = (Get-Command python).Source
  Copy-Item $py (Join-Path (Split-Path $py) python3.exe)
  ```

- `codex`: OpenAI Codex에 일 맡기기 ([원본](https://github.com/openai/codex-plugin-cc)). Node.js 18.18 이상(`winget install OpenJS.NodeJS.LTS`)과 Codex CLI(`npm install -g @openai/codex`)가 필요하고, 설치한 뒤 `/codex:setup`으로 확인

  ```powershell
  claude plugin marketplace add openai/codex-plugin-cc
  claude plugin install codex@openai-codex
  ```

- Claude in Chrome: Claude가 Chrome을 직접 조작 ([공식 안내](https://code.claude.com/docs/en/chrome)). 유료 요금제 계정으로 로그인해야 함
  1. [Chrome 확장](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn) 설치
  2. `claude --chrome`으로 실행하고 `/chrome`에서 연결 확인 (늘 켜 두는 것도 여기서 고름. 컨텍스트를 더 씀)

## guidelines를 설치하면

- Claude가 [이 지침](plugins/guidelines/guidelines.md)을 따릅니다. 한국어로 답하고, 정해진 Git 브랜치·계획 문서 규칙을 지킵니다.
- `~/.claude/CLAUDE.md`에서 `<!-- claude-kit:guidelines start -->`와 `end` 표시 사이만 바꿉니다. 직접 쓴 내용은 그대로 둡니다.
- 표시 사이를 고치면 다음 세션에서 되돌아갑니다. 내 지침은 표시 밖에 쓰세요.

## 문제 해결

- `Dependency ... is not installed`: 위의 `marketplace add` 명령을 모두 실행한 뒤 세트를 지우고 다시 설치

  ```powershell
  claude plugin uninstall kit-core@claude-kit
  claude plugin install kit-core@claude-kit
  ```

  `kit`을 설치했다면 `kit@claude-kit`으로 실행. 끝나면 `claude plugin list`에 오류가 없는지 확인
- 상태줄이 안 보임: 새 세션을 연 뒤 `/settings:apply`에서 "상태줄 연결"을 고르고 새 세션 열기

## 지우기

1. 세트와 함께 깔린 플러그인 제거 (`kit`을 설치했다면 `kit@claude-kit`부터)

   ```powershell
   claude plugin uninstall kit-core@claude-kit
   claude plugin prune
   ```

2. `claude plugin list`에 `guidelines`가 없는지 확인. 남아 있으면 다음 세션에서 지침이 다시 들어감
3. `~/.claude/CLAUDE.md`에서 두 표시와 그 사이를 삭제
4. 상태줄을 연결했다면 `~/.claude/settings.json`에서 `statusLine` 삭제
5. 계속 쓸 플러그인은 하나씩 다시 설치

## 옛 claude-setup 세팅에서 옮기기

Claude Code에 붙여 넣기:

```
https://github.com/tmdekd/claude-kit README의 "옛 claude-setup 세팅에서 옮기기" 절을 따라 이 PC를 옮겨줘.
```

Claude가 따를 순서:

1. `~/.claude/settings.json`, `~/.claude/CLAUDE.md`와 아래 "지울 것"을 `~/backup/claude-kit-migration-<날짜>/`에 복사
2. 위 "설치" 1번대로 `kit-core` 설치. `claude plugin list`에 `engineering`, `data`, `design`, `productivity`, `cowork-plugin-management`가 `@synced`로 없으면 `kit` 설치
3. `~/.claude/CLAUDE.md`의 옛 전역 지침을 새 지침으로 교체 (지침이 두 벌이 되지 않게 바로 함)
   - [새 지침](plugins/guidelines/guidelines.md)과 같은 내용과 조금 다른 옛 문장(`/autowork`, `ui-ux-pro-max`와 `frontend-design`을 부르는 문장과 그 아래 "두 스킬의 안내가 엇갈리면" 문장)만 지우고, 직접 더한 내용은 남김
   - `claude plugin list --json`에서 `guidelines@claude-kit`의 `installPath`를 찾아 `python "<installPath>/scripts/sync_guidelines.py"` 실행
   - 표시 구역이 하나만 있고, 직접 더한 내용이 남아 있는지 확인
4. `settings.json`의 `env.CLAUDE_CODE_PLUGIN_DIRS`에서 `~/.claude/mods/progress-panel`만 뺌. 남는 폴더가 없으면 키를 지움 (옛 패널이 켜져 있으면 새 패널이 가려짐)
5. 사용자가 새 세션을 열고 `/settings:apply`에서 상태줄 연결과 자동 업데이트 3개(`claude-kit`, `superpowers-marketplace`, `karpathy-skills`)를 고름. 이미 켜진 것은 목록에 안 나옴
6. 사용자가 새 세션을 열어 지침, 패널, 상태줄, `/eli5:eli5`가 동작하는지 확인. 문제가 있으면 백업한 파일로 되돌림
7. 지울 목록을 사용자에게 보여 주고 확인받은 뒤 삭제. 새 세션에서 스킬이 한 번씩만 보이는지 확인

지울 것:

- `~/.claude/skills/`의 `eli5`, `autowork`, `ui-ux-pro-max`
- `frontend-design` 플러그인 (`claude plugin uninstall frontend-design@claude-plugins-official`)
- `~/.claude/mods/progress-panel`
- `~/.claude/setup-sync-check.py`, `~/.claude/claude-setup-path`, `settings.json`의 `hooks.SessionStart` 중 `setup-sync-check.py`를 부르는 것
- `~/.claude/statusline-command.sh` (`statusLine`이 새 경로로 바뀐 것을 확인한 뒤)
