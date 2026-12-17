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
| `kit-core` (12개) | 아래 표의 플러그인 6개, `superpowers`, `andrej-karpathy-skills`, `mattpocock-skills`, `frontend-design`, `commit-commands`, `security-guidance` |
| `kit` (17개) | `kit-core` + `engineering`, `data`, `design`, `productivity`, `cowork-plugin-management` |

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

Claude가 따를 순서 (지우는 것은 새것이 동작한 뒤에 함):

1. `~/.claude/settings.json`, `~/.claude/CLAUDE.md`와 아래 "지울 것"을 `~/backup/claude-kit-migration-<날짜>/`에 복사
2. 위 "설치" 1번대로 `kit-core` 설치. `claude plugin list`에 `engineering`, `data`, `design`, `productivity`, `cowork-plugin-management`가 `@synced`로 없으면 `kit` 설치
3. 사용자가 새 세션을 열고 `/settings:apply`에서 상태줄 연결을 고름
4. 지울 목록을 사용자에게 보여 주고 확인받은 뒤 삭제
5. 사용자가 새 세션을 열어 스킬, 지침, 패널, 상태줄이 한 번씩만 보이는지 확인

지울 것:

- `~/.claude/skills/`의 `eli5`, `autowork`, `ui-ux-pro-max`
- `~/.claude/mods/progress-panel`과 `settings.json`의 `env.CLAUDE_CODE_PLUGIN_DIRS` (다른 폴더도 적혀 있으면 이 폴더만 뺌)
- `~/.claude/setup-sync-check.py`, `~/.claude/claude-setup-path`, `settings.json`의 `hooks.SessionStart` 중 `setup-sync-check.py`를 부르는 것
- `~/.claude/statusline-command.sh` (`statusLine`이 새 경로로 바뀐 것을 확인한 뒤)
- `~/.claude/CLAUDE.md`의 표시 구역 밖에 남은 옛 전역 지침. 표시 구역과 같은 내용과 조금 다른 옛 문장(`/autowork`, `ui-ux-pro-max` 이름)만 지우고, 직접 더한 내용은 남김
