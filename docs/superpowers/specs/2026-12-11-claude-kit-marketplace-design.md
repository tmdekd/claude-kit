# claude-kit 마켓플레이스 설계

## 왜

- claude-setup은 새 PC·다른 계정에 같은 플러그인·스킬·전역 지침을 옮기려고 만들었다.
- 문제
  1. 설치가 번거롭다. Claude가 SETUP.md를 읽고 하나씩 따라 한다.
  2. 원하지 않는 설정까지 덮어써진다. 주로 `config/settings.partial.json`의 취향 값(model, effort, theme 등)이 문제다.
- 플러그인 마켓플레이스로 바꾸면 main에 올릴 때마다 자동 업데이트되고, 원하는 것만 골라 설치할 수 있다.
- 받는 사람: 사용자 본인(여러 PC·계정)과 지인 몇 명. 지인은 사용자 세팅을 거의 그대로 받되, 원하는 것만 골라 설치할 수도 있어야 한다.

## 목표

- 공개 레포 `tmdekd/claude-kit` 하나를 마켓플레이스로 쓴다.
- 묶음 플러그인 `kit` 하나만 설치하면 사용자가 고른 항목 전체가 깔린다. `kit-core`는 외부 서비스 연결이 많은 플러그인 5개를 뺀 묶음이다.
- 작은 플러그인을 하나씩 골라 설치할 수도 있다.
- settings.json은 사용자가 항목별로 고른 것만 바뀐다.
- main에 push하면 자동 업데이트를 켠 PC는 따로 할 일이 없다.

## 하지 않는 것

- 불특정 다수를 위한 문서·일반화. 지인용 README 정도만 쓴다.
- 한 플러그인 안의 스킬을 하나씩 켜고 끄는 기능. Claude Code가 지원하지 않는다.
- claude.ai 계정에 올린 스킬 관리, Claude in Chrome 설치 자동화.

## 실패로 보는 것

- 묻지 않고 settings.json의 기존 값을 바꾸거나 지운다.
- 공개 레포에 개인 정보가 들어간다. 내 PC 경로, 회사 정보, 개인 스킬, 파일 내용 속 이메일이 해당한다. 커밋 작성자 이메일은 예외다(아래).
- 옮기는 동안 사용자 PC에 스킬·지침이 두 번 로드되거나 빠진다.

## 제약 (공식 문서로 확인, 2026-12-11)

- 플러그인에 넣을 수 있는 것: skills, agents, hooks, MCP, output styles, `bin/`, `dependencies`.
- 플러그인이 settings.json 값(statusLine, env, model, effortLevel, permissions)을 정할 방법은 없다.
- 플러그인 루트의 CLAUDE.md는 로드되지 않는다. SessionStart 훅의 출력은 컨텍스트로 들어가지만 메인 세션에만 들어가고, CLAUDE.md처럼 "기본 동작보다 우선"하는 지침으로 주입되지 않는다(한도 10,000자).
- `dependencies`로 다른 플러그인을 함께 설치한다. 다른 마켓플레이스의 플러그인을 쓰려면 `marketplace.json`의 `allowCrossMarketplaceDependenciesOn`에 허용 목록을 적어야 한다.
- 개인(서드파티) 마켓플레이스는 자동 업데이트가 기본으로 꺼져 있다. `/plugin` → Marketplaces에서 켜거나, settings의 `extraKnownMarketplaces.<이름>.autoUpdate: true`로 켠다.
- 버전은 `plugin.json`의 `version` → 마켓플레이스 항목의 `version` → 커밋 SHA 순으로 정한다. `version`을 적지 않으면 커밋마다 새 버전이 된다.
- 다른 켜진 플러그인이 의존하는 플러그인은 따로 끌 수 없다. 끄는 명령이 실패한다. 그래서 묶음을 둘로 나눈다(2026-12-17 확인).
- 이름이 같으면 마켓플레이스에서 설치한 플러그인이 claude.ai 계정에서 동기화된 것보다 먼저 로드되고, 계정 쪽은 로드되지 않는다(2026-12-17 확인).
- 문서상 의존하는 마켓플레이스가 PC에 등록되어 있지 않으면 먼저 추가해야 한다. README의 설치 명령에 마켓플레이스 추가를 먼저 넣고, 실제로 필요한지는 아래 테스트로 확인한다.
- 스킬 이름 앞에는 마켓플레이스가 아니라 플러그인 이름이 붙는다. `claude-`로 시작하는 플러그인 이름은 `claude plugin validate`에서 오류가 난다.
- 사용자 환경: Windows 11, Git Bash, PowerShell, jq, Python 3.
- 출처: code.claude.com/docs/en/plugins/{components,manifest-reference,dependencies,create-marketplace,host-marketplace,loading,install,troubleshooting,cli-reference}.md, statusline.md, hooks.md

## 검토한 방법

| 방법 | 장점 | 단점 | 결정 |
|---|---|---|---|
| 1. 새 공개 레포 `claude-kit` | 커밋 기록이 깨끗함, 공개해도 되는 것만 들어감 | 옮기는 작업이 필요함 | **선택** |
| 2. claude-setup을 공개로 전환 | 레포 하나 | 커밋 작성자 이메일 2개, 내 PC 경로, 지운 파일 내용이 기록에 남아 공개됨 | 버림 |
| 3. 큰 플러그인 하나 | 가장 단순 | 골라 설치할 수 없음 | 버림 |

묶음을 나누는 방법 (2026-12-17):

| 방법 | 장점 | 단점 | 결정 |
|---|---|---|---|
| 1. 묶음 두 개 (`kit-core`, `kit`) | 하나로 전체 설치가 되고, 외부 연결 없이 받을 수도 있음 | 묶음 정의 파일이 하나 늘어남 | **선택** |
| 2. 묶음 한 개 | 가장 단순 | 외부 연결이 싫으면 묶음을 못 쓰고 하나씩 설치해야 함 | 버림 |

## 사용자가 정한 것

- 새 공개 레포 이름은 `claude-kit`이다.
- 받는 사람은 지인 몇 명과 사용자 본인이다. 모두 Windows를 쓴다. Mac·Linux는 지원하지 않는다. README에 Git Bash, jq, Python 3이 필요하다고 적는다.
- claude-setup은 옮긴 뒤 레포를 삭제한다.
  - GitHub 레포 삭제는 되돌릴 수 없다. 그래서 사용자의 모든 PC를 옮긴 뒤 사용자가 직접 삭제한다.
- 전역 지침은 `~/.claude/CLAUDE.md` 안의 표시 구역만 플러그인이 자동으로 고친다(아래 guidelines).
- 넣을 항목은 사용자가 하나씩 골랐다(2026-12-17). 아래 "구성"의 목록이 그 결과다.
- 넣지 않는 것: autowork, humanize-korean, codex, humanizer, color-expert, 개인·회사 스킬
  - autowork는 더 쓰지 않는다. PC를 옮길 때 지우고, 배포하는 지침에서 `/autowork` 문장도 뺀다.
  - 이미 설치된 humanize-korean·codex와 계정 스킬 humanizer·color-expert는 건드리지 않는다.
- 추천 설정 목록에는 모델·노력 값만 넣는다. 실험 기능, 경고 숨기기, 테마, 알림, 업데이트 채널 값은 넣지 않는다.
- 다른 PC는 claude-kit README의 "옛 claude-setup 세팅에서 옮기기" 절을 따라 옮긴다.

## 구성

레포 `tmdekd/claude-kit`:

```
claude-kit/
├─ .claude-plugin/marketplace.json   마켓플레이스 (플러그인 목록, 다른 마켓플레이스 허용 목록)
├─ plugins/
│  ├─ kit-core/            기본 묶음: dependencies만 있음
│  ├─ kit/                 전체 묶음: kit-core + 계정 플러그인 5개
│  ├─ guidelines/          전역 지침 (SessionStart 훅이 CLAUDE.md의 표시 구역을 맞춤)
│  ├─ settings/            설정 도우미 스킬 + 추천 설정 목록
│  ├─ statusline/          상태줄 스크립트
│  ├─ eli5/                스킬
│  └─ ui-ux-pro-max/       외부 스킬 복사본 (확인한 커밋 고정, LICENSE 포함)
├─ tests/
└─ README.md               지인용 설치 안내
```

- 진행 패널: `marketplace.json`의 항목이 공개 레포 `tmdekd/cc-progress-panel`을 `github` 소스로 가리킨다. claude-kit에 복사하지 않는다. 그 레포 main의 내용이 지금 `mods/progress-panel/`과 같음을 확인했다(2026-12-11).
- `kit-core`의 `dependencies` (11개)
  - claude-kit 플러그인 6개: guidelines, settings, statusline, eli5, ui-ux-pro-max, progress-panel
  - 외부 플러그인 5개 (`frontend-design`은 `ui-ux-pro-max`와 역할이 겹쳐 2026-12-22에 뺌)

    | 플러그인 | 마켓플레이스 (레포) |
    |---|---|
    | superpowers | superpowers-marketplace (`obra/superpowers-marketplace`) |
    | andrej-karpathy-skills | karpathy-skills (`forrestchang/andrej-karpathy-skills`) |
    | mattpocock-skills, commit-commands, security-guidance | claude-plugins-official (`anthropics/claude-plugins-official`) |
- `kit`의 `dependencies`: `kit-core`와 아래 5개 (모두 16개)
  - engineering, data, design, productivity, cowork-plugin-management
  - 마켓플레이스는 knowledge-work-plugins(`anthropics/knowledge-work-plugins`, Apache-2.0)다. claude-plugins-official에도 `data`가 있지만 다른 플러그인(Astronomer)이므로 쓰지 않는다.
  - Slack, Figma 같은 외부 서비스 연결이 함께 들어온다(중복 포함 36개). README에 적는다.
- 사용자 PC에는 `kit-core`를 설치한다. 위 5개는 계정 동기화로 들어온다.
- 모든 플러그인에 `version`을 적지 않는다. main 커밋마다 업데이트된다.

### guidelines

- `config/CLAUDE.global.md`를 옮긴다. "병합" 절의 "`/autowork` 중에는 아래를 모두 만족하면 바로 병합한다." 문장만 뺀다.
- README에 이 플러그인을 설치하면 받는 사람의 Claude도 한국어 답변, Git 규칙, 계획 규칙을 따르게 된다고 적는다.
- SessionStart 훅이 `~/.claude/CLAUDE.md` 안의 표시 구역(예: `<!-- claude-kit:guidelines start -->` ~ `end`)만 플러그인의 지침 파일 내용으로 맞춘다.
  - 파일이 없으면 구역만 있는 파일을 만든다. 구역이 없으면 파일 끝에 덧붙인다.
  - 구역 밖의 내용은 한 글자도 바꾸지 않는다. 내용이 같으면 파일을 쓰지 않는다.
- 이렇게 하면 지금처럼 "기본 동작보다 우선"하는 지침으로 들어가고 서브에이전트에도 전달된다.
- 한계: CLAUDE.md는 세션 시작 때 읽히므로, 바뀐 지침은 그다음 세션부터 적용된다. 처음 설치한 세션도 마찬가지다.
- 플러그인을 지워도 구역은 남는다. README에 지우는 방법을 적는다.

### settings (설정 도우미)

- 스킬 하나(예: `/settings:apply`)와 추천 설정 목록(JSON)으로 구성한다.
- 목록: `model`, `effortLevel`, `modelSettings`, `advisorModel`. 값은 `config/settings.partial.json`에서 가져온다.
- 한 번 적어 주는 기본값이다. 사용자가 나중에 `/model` 등으로 바꾼 값을 업데이트가 되돌리지 않는다.
- 동작
  1. 항목마다 지금 값과 추천 값을 보여 준다.
  2. 사용자가 고른 항목만 settings.json에 쓴다.
  3. 목록에 없는 키는 건드리지 않는다. 지우지 않는다.
- 추가 항목
  - claude-kit와 외부 마켓플레이스의 자동 업데이트 켜기(`autoUpdate: true`)
  - 상태줄 연결(아래)

### statusline

- `config/statusline-command.sh`와 그 테스트를 옮긴다.
- 업데이트되어도 statusLine 경로가 바뀌지 않게 하는 것이 목표다.
- 제안: 플러그인의 SessionStart 훅이 스크립트를 `${CLAUDE_PLUGIN_DATA}`에 복사하고, 설정 도우미가 statusLine을 그 경로로 연결한다.
- 공유 사용량 파일 경로(`~/.claude/statusline-rate-limits`)는 그대로 둔다.

## 사용자 PC 옮기기 (claude-kit 설치 후)

PC마다 같은 절차를 따른다. 이 절차를 claude-kit README의 "옛 claude-setup 세팅에서 옮기기" 절로 쓰고, 각 PC에서 Claude에게 한 줄로 시키면 따라 하게 한다.

- 지울 것
  - `~/.claude/skills/{eli5,autowork,ui-ux-pro-max}`
  - `~/.claude/mods/progress-panel`과 `env.CLAUDE_CODE_PLUGIN_DIRS`
  - `~/.claude/setup-sync-check.py`, 그 SessionStart 훅, `~/.claude/claude-setup-path`
  - `~/.claude/statusline-command.sh`: 새 경로로 연결한 뒤 지운다.
- `~/.claude/CLAUDE.md`: 표시 구역 밖에 남은 옛 전역 지침을 지운다(같은 지침이 구역 안팎에 두 번 있지 않게).
- 순서 (지우는 것은 새것이 동작한 뒤에 한다)
  1. `kit-core` 설치. `claude plugin list`에 계정 플러그인 5개가 `@synced`로 없으면 `kit` 설치
  2. 새 세션을 열어 훅 실행
  3. 설정 도우미로 상태줄을 새 경로에 연결
  4. 위 "지울 것"과 옛 지침 삭제
  5. 새 세션에서 스킬·지침·패널·상태줄이 한 번씩만 보이는지 확인
- 모든 PC를 옮긴 뒤 사용자가 claude-setup 레포를 삭제한다.
- 이 설계 문서는 claude-kit의 `docs/superpowers/specs/`로 옮긴다.

## 옮긴 뒤 작업 방식

- 스킬·지침·상태줄은 claude-kit 레포에서 고친다. 각 PC의 플러그인 복사본은 업데이트 때 덮어써진다.
- Git 규칙은 지금과 같다: `feature/` → develop → main. main 병합은 사용자가 지시할 때만 한다. 그래서 배포 시점은 사용자가 정한다.
- "동기화해줘"와 시작 알림은 없어진다.

## 공개 레포 개인 정보

- 커밋 작성자 이름·이메일은 글로벌 git 설정을 그대로 쓴다(사용자 결정, 2026-12-17).
- `cc-progress-panel`의 계획 문서 5개에 내 PC 경로가 있다. 과거 커밋 기록까지 고쳐 지운다(사용자 결정, 2026-12-17).
  - claude-kit을 배포하기 전에 한다. 이 레포에 한해 force push를 허용받았다.
  - 먼저 레포 전체를 백업한다. 고친 뒤 모든 브랜치·태그의 기록에 경로가 없고, main의 파일이 경로 말고는 전과 같은지 확인한 다음 push한다.
  - 커밋 작성자 이메일은 바꾸지 않는다.
  - 이미 받아 둔 클론은 새로 받아야 한다. GitHub에는 옛 커밋이 주소로 한동안 남을 수 있다.
- 옮기는 파일에서 내 PC 경로, 이메일, 회사 언급(예: SETUP.md의 "회사 화면")을 지운다.
- push 전에 개인 정보 검사를 한다(Windows 계정 이름, 개인 메일 주소, `C:\Users` 경로). 검사할 이름·주소 자체를 공개 레포에 적지 않는다.

## 만드는 사람에게 맡기는 것

- 플러그인 이름, 폴더 이름, 스킬 문구
- 테스트 방법. 다만 아래는 포함한다.
  - `claude plugin validate` 통과
  - 임시 설정 폴더에 `kit-core`를 설치하면 11개, `kit`을 설치하면 16개가 모두 설치됨
  - 설정 도우미가 고르지 않은 키를 바꾸지 않음
  - 지침 훅이 표시 구역 밖을 바꾸지 않음(파일 없음, 구역 없음, 구역 있음 세 경우)
  - 다른 마켓플레이스의 dependency가 그 마켓플레이스를 미리 추가하지 않아도 설치되는지. 미리 추가해야 하면 README와 설정 도우미에 그 단계를 넣는다.
  - 상태줄 기존 테스트 통과
