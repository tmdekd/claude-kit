# claude-kit 마켓플레이스 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 사용자가 고른 Claude Code 세팅을 `kit-core`(12개) 또는 `kit`(17개) 설치 한 번으로 받는 공개 마켓플레이스를 만든다.

**Architecture:** 레포 하나가 마켓플레이스이고 `plugins/` 아래에 작은 플러그인을 둔다. 묶음은 `dependencies`만 가진 플러그인이다. 지침과 상태줄은 SessionStart 훅이 사용자 폴더에 맞춰 두고, settings.json은 사용자가 고른 항목만 설정 도우미가 쓴다.

**Tech Stack:** Claude Code 플러그인(2.1.351에서 확인), Python 3 표준 라이브러리, bash, jq, unittest

**Spec:** `docs/superpowers/specs/2026-12-11-claude-kit-marketplace-design.md`

## Global Constraints

- 원본 위치: 옆 폴더의 `../claude-setup` (develop). 아래에서 `SETUP/`로 적는다.
- 지원: Windows + Git Bash, jq, Python 3. 외부 Python 패키지를 쓰지 않는다.
- 마켓플레이스 이름은 `claude-kit`. 플러그인에 `version`을 적지 않는다. `claude plugin validate`의 version·author·icon 경고는 무시한다.
- `<설정 폴더>`는 환경 변수 `CLAUDE_CONFIG_DIR`, 없으면 `~/.claude`다.
- 묻지 않고 settings.json의 기존 값을 바꾸거나 지우지 않는다.
- 레포의 파일에 Windows 계정 이름, 개인 메일 주소, `C:\Users` 아래 실제 경로, 회사 정보, 개인 스킬 이름을 적지 않는다. 커밋 작성자는 글로벌 git 설정 그대로 쓴다.
- 작업 브랜치는 develop에서 딴 `feature/marketplace`. 계획 문서는 develop에서만 고친다.
- 테스트는 임시 폴더만 쓰고 실제 `~/.claude`를 건드리지 않는다.
- 빠른 테스트: `python -m unittest discover -s tests`. 느린 테스트: `python tests/slow/install_check.py` (네트워크 필요, 몇 분).

## Review Focus

1. CLAUDE.md에 시작 표시만 있고 끝 표시가 없음 → 파일을 바꾸지 않고 알린다 (Task 1)
2. CLAUDE.md가 CRLF이거나 BOM이 있음 → 구역 밖 바이트가 그대로다 (Task 1)
3. settings.json이 깨진 JSON임 → 파일을 바꾸지 않고 오류로 끝난다 (Task 3)
4. 상태줄 스크립트가 아직 복사되지 않았는데 상태줄을 고름 → 연결하지 않고 새 세션을 열라고 알린다 (Task 3)
5. 외부 마켓플레이스를 등록하지 않고 묶음을 설치함 → 묶음이 로드되지 않는다. README 첫 명령에 등록을 넣고 해결법을 적는다 (Task 5)

## 파일 구조

```
.claude-plugin/marketplace.json
plugins/guidelines/   .claude-plugin/plugin.json, hooks/hooks.json, scripts/sync_guidelines.py, guidelines.md
plugins/statusline/   .claude-plugin/plugin.json, hooks/hooks.json, statusline-command.sh
plugins/settings/     .claude-plugin/plugin.json, skills/apply/SKILL.md, scripts/settings_tool.py, recommended.json
plugins/eli5/         .claude-plugin/plugin.json, skills/eli5/SKILL.md
plugins/ui-ux-pro-max/ .claude-plugin/plugin.json, LICENSE, skills/ui-ux-pro-max/
plugins/kit-core/     .claude-plugin/plugin.json
plugins/kit/          .claude-plugin/plugin.json
tests/                test_guidelines.py, test_statusline.py, test_settings_tool.py, test_repo.py
tests/slow/install_check.py
```

---

### Task 1: guidelines 플러그인

**Files:** Create `plugins/guidelines/*`(위 구조), Test `tests/test_guidelines.py`

**Interfaces:**
- Produces: `sync_text(current: str, body: str) -> str`(표시가 잘못되면 `ValueError`), `main() -> int`(항상 0)
- 표시: `<!-- claude-kit:guidelines start -->`, `<!-- claude-kit:guidelines end -->`

- [ ] **Step 1: 실패하는 테스트 작성.** `START`, `END`는 위 표시, `BLOCK = f"{START}\n규칙\n{END}\n"`

```python
def test_empty(self):        self.assertEqual(sync_text("", "규칙\n"), BLOCK)
def test_append(self):       self.assertEqual(sync_text("내 글", "규칙\n"), "내 글\n\n" + BLOCK)
def test_replace_only_block(self):
    self.assertEqual(sync_text(f"앞\n{START}\n옛것\n{END}\n뒤", "규칙\n"), f"앞\n{BLOCK}뒤")
def test_same_is_noop(self): self.assertEqual(sync_text("앞\n" + BLOCK, "규칙\n"), "앞\n" + BLOCK)
def test_broken_markers(self):
    for bad in (f"앞\n{START}\n글", f"글\n{END}", f"{END}\n{START}", BLOCK + BLOCK):
        with self.assertRaises(ValueError): sync_text(bad, "규칙\n")
```

  그리고 훅을 실제로 실행하는 테스트(`CLAUDE_CONFIG_DIR`=임시 폴더, `CLAUDE_PLUGIN_ROOT`=플러그인 폴더):
  - `test_run_creates_file`: 파일이 없으면 구역만 있는 CLAUDE.md가 생김
  - `test_run_keeps_crlf_and_bom`: `b"\xef\xbb\xbf" + "내 글\r\n".encode()`로 시작한 파일은 실행 뒤에도 그 바이트로 시작하고, 파일에 CR 없는 LF가 없음
  - `test_run_twice_does_not_write`: 두 번째 실행 뒤 `st_mtime_ns`가 같음
  - `test_run_broken_marker_keeps_bytes`: 파일 바이트가 그대로, 종료 코드 0, stdout에 `표시 구역`이 있음
  - `test_no_autowork`: `guidelines.md`에 `autowork`가 없음
- [ ] **Step 2: 실패 확인.** `python -m unittest tests.test_guidelines` → import 오류
- [ ] **Step 3: 구현.**
  - `guidelines.md`: `SETUP/config/CLAUDE.global.md`에서 문장 ```/autowork` 중에는 아래를 모두 만족하면 바로 병합한다.``만 뺀다. 나머지는 같다.
  - 바이트로 읽고 쓴다. 기존 파일이 CRLF면 구역도 CRLF로 쓴다. 같은 폴더의 임시 파일에 쓴 뒤 `os.replace`로 바꾼다. UTF-8로 읽을 수 없거나 쓰기에 실패하면 원본을 두고 stdout에 한 줄로 알린다.
  - 훅: SessionStart, matcher `startup|clear`, `python "${CLAUDE_PLUGIN_ROOT}/scripts/sync_guidelines.py"`, timeout 10
- [ ] **Step 4: 통과 확인.** 같은 명령 → OK
- [ ] **Step 5: 커밋.** `feat: guidelines 플러그인`

### Task 2: statusline 플러그인

**Files:** Create `plugins/statusline/*`, Test `tests/test_statusline.py`(`SETUP/tests/test_statusline.py`를 옮기고 `SCRIPT` 경로만 바꿈)

**Interfaces:**
- Produces: 훅 실행 뒤 `<설정 폴더>/plugins/data/statusline-claude-kit/statusline-command.sh`가 있음 (`CLAUDE_PLUGIN_DATA`가 이 폴더. 폴더 이름 규칙은 `<플러그인>-<마켓플레이스>`)

- [ ] **Step 1: 테스트 작성.** 기존 6개에 더함. hooks.json의 `command`를 읽어 Git Bash로 실행한다(두 변수에 공백이 든 경로를 준다).
  - `test_hook_copies_script`: 데이터 폴더가 없어도 만들어지고, 복사본 바이트가 원본과 같음
  - `test_hook_updates_old_copy`: 다른 내용의 복사본이 원본으로 바뀜
- [ ] **Step 2: 실패 확인.** `python -m unittest tests.test_statusline`
- [ ] **Step 3: 구현.** `SETUP/config/statusline-command.sh`를 그대로 옮긴다. 훅: SessionStart, matcher `startup|clear`, `mkdir -p`와 `cp`를 쓰는 한 줄, timeout 10. `.gitattributes`에 `*.sh text eol=lf`
- [ ] **Step 4: 통과 확인.** 8개 OK
- [ ] **Step 5: 커밋.** `feat: statusline 플러그인`

### Task 3: settings 플러그인 (설정 도우미)

**Files:** Create `plugins/settings/*`, Test `tests/test_settings_tool.py`

**Interfaces:**
- Consumes: Task 2의 상태줄 경로
- Produces: `settings_tool.py list` → JSON 배열 `[{"id","label","current","recommended","same"}]`, `settings_tool.py apply <id>...` → 고른 항목만 씀. 실패하면 종료 코드 1이고 파일은 그대로
- 항목 id 8개와 값 (`recommended.json`)

| id | 추천 값 |
|---|---|
| `model` | `"sonnet"` |
| `effortLevel` | `"xhigh"` |
| `modelSettings` | `SETUP/config/settings.partial.json`의 `modelSettings` 그대로 |
| `advisorModel` | `"opus"` |
| `autoUpdate:claude-kit` | 레포 `tmdekd/claude-kit` |
| `autoUpdate:superpowers-marketplace` | 레포 `obra/superpowers-marketplace` |
| `autoUpdate:karpathy-skills` | 레포 `forrestchang/andrej-karpathy-skills` |
| `statusLine` | `{"type":"command","command":"bash \"<설정 폴더>/plugins/data/statusline-claude-kit/statusline-command.sh\"","refreshInterval":30}` (기본 설정 폴더면 `$HOME/.claude`로 적음) |

- [ ] **Step 1: 실패하는 테스트 작성** (임시 `CLAUDE_CONFIG_DIR`, 명령으로 실행)
  - `test_list_does_not_write`: settings.json이 없을 때 list는 8개를 내고 파일을 만들지 않음
  - `test_apply_only_chosen`: `{"model":"opus","theme":"light","env":{"A":"1"}}`에 `apply effortLevel` → 기존 값에 `"effortLevel":"xhigh"`만 더해짐
  - `test_model_settings_merge`: 목록에 없는 모델의 설정은 남고, 목록의 모델만 추천 값이 됨
  - `test_auto_update_keeps_source`: 이미 있는 항목은 `source`를 두고 `autoUpdate: true`만 더함. 없으면 `{"source":{"source":"github","repo":...},"autoUpdate":true}`를 만듦
  - `test_statusline_missing_script`: 스크립트가 없으면 종료 코드 1, stderr에 `새 세션`, 파일 그대로
  - `test_broken_json`: 내용이 `{`이면 list·apply 모두 종료 코드 1, 파일 그대로
  - `test_unknown_id`: `apply model nope` → 종료 코드 1, `model`도 쓰지 않음
  - `test_backup`: apply 뒤 `settings.json.claude-kit.bak`이 쓰기 전 바이트와 같음
- [ ] **Step 2: 실패 확인.** `python -m unittest tests.test_settings_tool`
- [ ] **Step 3: `settings_tool.py` 구현.** 모든 id와 값을 먼저 검사한 뒤 한 번에 쓴다. 키 순서를 유지하고 들여쓰기 2칸, `ensure_ascii=False`, 임시 파일 뒤 `os.replace`
- [ ] **Step 4: `skills/apply/SKILL.md` 작성.** 순서: `list` 실행 → 지금 값과 추천 값을 표로 보여 줌 → AskUserQuestion(여러 개 선택, 질문당 4개씩)으로 고르게 함(`same`이면 빼고, 아무것도 안 고르면 끝) → 고른 id만 `apply` → 바뀐 것과 백업 위치를 알림. settings.json을 직접 고치지 않는다고 적는다. 스크립트 경로는 `${CLAUDE_PLUGIN_ROOT}/scripts/settings_tool.py`
- [ ] **Step 5: 통과 확인** 후 커밋. `feat: settings 플러그인`

### Task 4: eli5와 ui-ux-pro-max 플러그인

**Files:** Create `plugins/eli5/*`, `plugins/ui-ux-pro-max/*`, Test `tests/test_repo.py`

- [ ] **Step 1: 테스트 작성** (`tests/test_repo.py`)
  - `test_ui_search_runs`: `python scripts/search.py "keyboard focus modal" --domain ux`를 스킬 폴더에서 실행 → 종료 코드 0, 출력이 비어 있지 않음
  - `test_ui_license`: `plugins/ui-ux-pro-max/LICENSE`에 `MIT License`가 있음
  - `test_no_private_info`: git이 추적하는 모든 텍스트 파일에 환경 변수 `USERNAME` 값(대소문자 무시)과 `git config user.email` 값이 없고, 정규식 `[A-Za-z]:[\\/]+Users[\\/]+\w`에 걸리는 것이 없음. 실패 메시지에는 파일 이름만 적음. 외부 복사본의 예시가 정규식에 걸리면 그 파일만 예외로 적고 이유를 남김
- [ ] **Step 2: 실패 확인.** `python -m unittest tests.test_repo`
- [ ] **Step 3: 파일 옮기기.** eli5는 `SETUP/skills/eli5/SKILL.md` 그대로. ui-ux-pro-max는 `nextlevelbuilder/ui-ux-pro-max-skill`의 커밋 `10228aa6ab781b803a3f3fe9e47c19344376d728`에서 `.claude/skills/ui-ux-pro-max`와 `LICENSE`만 받는다. `plugin.json`의 설명에 원본 주소와 커밋을 적는다. `.gitignore`에 `__pycache__/`
- [ ] **Step 4: 통과 확인** 후 커밋. `feat: eli5, ui-ux-pro-max 플러그인`

### Task 5: 마켓플레이스, 묶음, README

**Files:** Create `.claude-plugin/marketplace.json`, `plugins/kit-core/.claude-plugin/plugin.json`, `plugins/kit/.claude-plugin/plugin.json`, `tests/slow/install_check.py`, Modify `README.md`, `tests/test_repo.py`

**Interfaces:**
- `kit-core` dependencies: `guidelines`, `settings`, `statusline`, `eli5`, `ui-ux-pro-max`, `progress-panel`, `superpowers@superpowers-marketplace`, `andrej-karpathy-skills@karpathy-skills`, `mattpocock-skills@claude-plugins-official`, `frontend-design@claude-plugins-official`, `commit-commands@claude-plugins-official`, `security-guidance@claude-plugins-official`
- `kit` dependencies: `kit-core`, 그리고 `engineering`, `data`, `design`, `productivity`, `cowork-plugin-management` (모두 `@knowledge-work-plugins`)
- `allowCrossMarketplaceDependenciesOn`: `superpowers-marketplace`, `karpathy-skills`, `claude-plugins-official`, `knowledge-work-plugins`
- `progress-panel` 소스: `{"source":"github","repo":"tmdekd/cc-progress-panel"}`

- [ ] **Step 1: 빠른 테스트 추가.** `test_bundles`: 두 묶음의 dependencies가 위 목록과 정확히 같음. `test_marketplace`: 플러그인이 `plugins/`의 폴더 7개와 `progress-panel`이고 허용 목록이 위와 같음
- [ ] **Step 2: 느린 테스트 작성.** 임시 `CLAUDE_CONFIG_DIR`을 쓰고 `CLAUDE_CODE_PLUGIN_DIRS`를 뺀 환경에서, README의 등록 명령과 같은 순서로 실행한다(claude-kit만 로컬 경로).
  - `claude plugin validate`가 마켓플레이스와 플러그인 7개에서 종료 코드 0
  - `kit-core` 설치 → `@inline`·`@builtin`을 뺀 목록이 묶음 자신 + 12개이고 모두 `enabled`, 오류 없음
  - 새 임시 폴더에 `kit` 설치 → `kit` + `kit-core` + 17개, 모두 `enabled`
- [ ] **Step 3: 실패 확인** 후 매니페스트 3개 작성
- [ ] **Step 4: README 작성** (개조식, 짧게)
  1. 필요한 것: Windows, Claude Code, Git Bash, jq, Python 3 (`winget` 명령 포함)
  2. 설치: `claude plugin marketplace add` 4줄(`obra/superpowers-marketplace`, `forrestchang/andrej-karpathy-skills`, `anthropics/claude-plugins-official`, `tmdekd/claude-kit`) → `claude plugin install kit-core@claude-kit`. `kit`은 `anthropics/knowledge-work-plugins` 등록을 더하고 `kit@claude-kit`. 그다음 새 세션 → `/settings:apply` → 다시 새 세션
  3. 두 세트의 차이와 낱개 설치 예. `kit`에는 외부 서비스 연결 36개(중복 포함)가 들어오고, 세트로 깐 것은 하나만 끌 수 없음
  4. `guidelines`가 하는 일: `~/.claude/CLAUDE.md`의 표시 구역을 고치며, 받는 사람의 Claude도 한국어 답변·Git·계획 규칙을 따름. 지우는 방법(플러그인 제거 뒤 표시 구역 삭제)
  5. 문제 해결: `Dependency ... is not installed` → 마켓플레이스 등록 뒤 묶음 다시 설치
  6. "옛 claude-setup 세팅에서 옮기기": 설계의 순서 1~5와 "지울 것" 그대로. Claude에게 붙여 넣을 한 줄 포함. 지우기 전에 목록을 보여 주고 확인받게 함. 옛 지침은 표시 구역 밖에 있는 같은 내용만 지우고, 직접 더한 내용은 남김
- [ ] **Step 5: 통과 확인.** 빠른 테스트 전체 OK, 느린 테스트 종료 코드 0
- [ ] **Step 6: 커밋** 후 `/code-review medium develop...HEAD`와 `/security-review`. 실제 문제를 고치고 사용자 승인을 받아 develop에 `--no-ff`로 병합. ROADMAP 1단계 완료

### Task 6: cc-progress-panel 기록에서 PC 경로 지우기

되돌리기 어려운 작업이다. 이 레포에 한해 force push를 허용받았다(2026-12-17). push 직전에 결과를 보여 주고 한 번 더 확인받는다.

- [ ] **Step 1: 시작 상태 확인.** 로컬 클론 `../cc-progress-panel`에 커밋·push하지 않은 것과 stash가 있는지 본다. 있으면 멈추고 묻는다
- [ ] **Step 2: 백업.** `git clone --mirror`로 받고 `git bundle create`로 `~/backup/cc-progress-panel-<날짜>.bundle`을 만든 뒤 `git bundle verify` 통과
- [ ] **Step 3: 새 mirror 클론에서 다시 쓰기.** 임시 가상환경에 `git-filter-repo`를 설치해 쓴다. `--replace-text`와 `--replace-message`로 Windows 계정 이름을 대소문자 구분 없이 `USER`로 바꾼다. 작성자 정보는 바꾸지 않는다. 계정 이름이 든 규칙 파일은 임시 폴더에만 둔다
- [ ] **Step 4: 검사**
  - 모든 ref의 모든 커밋 내용과 메시지에 계정 이름이 0건
  - 브랜치 이름 목록과 브랜치별 커밋 수가 전과 같음
  - main의 파일 차이가 계획 문서 5개의 8줄뿐
  - main에서 플러그인 `claude plugin validate` 종료 코드 0
- [ ] **Step 5: 사용자 확인 후** 브랜치만 `--force`로 push. push 직전 원격 ref가 백업과 같은지 확인하고, 다르면 멈춘다
- [ ] **Step 6: 새로 받은 클론에서 Step 4를 다시 확인.** 로컬 클론은 이름을 바꿔 남기고 새로 받는다. ROADMAP 2단계 완료

### Task 7: 배포와 첫 PC 옮기기

main push와 이 PC의 설정 변경은 각각 사용자 지시를 받은 뒤에 한다.

- [ ] **Step 1:** develop을 main에 `--no-ff`로 병합하고 push
- [ ] **Step 2:** 느린 테스트를 GitHub 주소로 다시 실행(`install_check.py --source tmdekd/claude-kit`) → 종료 코드 0
- [ ] **Step 3:** `~/.claude/settings.json`, `~/.claude/CLAUDE.md`, 지울 파일을 `~/backup/claude-kit-migration-<날짜>/`에 복사
- [ ] **Step 4:** README의 옮기기 절차를 그대로 따름. 절차가 틀리면 README를 고침
- [ ] **Step 5: 설정 확인.** 옮기기 전후 settings.json을 비교해 고른 항목, 지우기로 한 항목, 플러그인 설치가 더한 항목 말고는 같음. 표시 구역 밖에 같은 지침이 남아 있지 않음
- [ ] **Step 6: 실제 LLM 확인 (느림).** 새 세션 `claude -p`로 아래를 3번씩 실행. 합격선은 매회 모두 맞음(6번 중 6번)
  - 입력 `What is a git branch? One sentence.` → 답이 한국어
  - 입력 `전역 지침에서 기능 브랜치 이름 형식만 답해` → `feature/`가 들어 있음
- [ ] **Step 7: 화면 확인 (사용자와 함께).** 새 세션에서 상태줄과 진행 상황 패널이 한 번씩 보이고, 스킬 목록에 `eli5`·`ui-ux-pro-max`가 하나씩 있고 `autowork`가 없음. `/settings:apply`에서 아무것도 고르지 않으면 settings.json이 그대로임
- [ ] **Step 8:** ROADMAP 3단계 완료. PLAN.md를 `docs/plans/<날짜>_claude-kit-마켓플레이스.md`로 옮김

## 테스트 요약

| 테스트 | 속도 | 확인하는 것 |
|---|---|---|
| `tests/test_*.py` | 빠름 | 지침 구역, 상태줄, 설정 도우미, 묶음 목록, 개인 정보 |
| `tests/slow/install_check.py` | 느림 | 임시 폴더에 실제 설치 (12개, 17개) |
| Task 7 Step 6 | 느림 | 실제 Claude가 지침을 따름 (6번 중 6번) |
| Task 7 Step 7 | 사람 | 상태줄, 패널, 스킬이 한 번씩 보임 |
