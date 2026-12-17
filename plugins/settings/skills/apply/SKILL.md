---
name: apply
description: claude-kit 추천 설정(모델·노력, 자동 업데이트, 상태줄)을 고른 것만 settings.json에 적용한다. 사용자가 /settings:apply 를 입력했거나, claude-kit 추천 설정을 적용하거나 상태줄을 연결해 달라고 할 때 쓴다.
---

# 추천 설정 적용

`settings.json`은 아래 스크립트로만 바꾼다. 직접 고치지 않는다.

1. 지금 값과 추천 값 읽기

   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/settings_tool.py" list
   ```

2. `same`이 `false`인 항목을 표로 보여 준다: 항목(`label`), 지금 값(없으면 "없음"), 추천 값. 모두 `true`이면 바꿀 것이 없다고 알리고 끝낸다.
3. AskUserQuestion(`multiSelect: true`)으로 적용할 항목을 묻는다. 질문 하나에 항목은 4개까지 넣고 나머지는 다음 질문으로 나눈다. 항목이 하나뿐인 질문에는 "적용 안 함"을 더한다. 설명에 지금 값과 추천 값을 적는다.
4. 사용자가 고른 항목의 `id`만 넘긴다. 아무것도 고르지 않았으면 실행하지 않고 끝낸다.

   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/settings_tool.py" apply <id> <id>
   ```

5. 바꾼 항목을 알린다. 바꾸기 전 파일은 같은 폴더의 `settings.json.claude-kit.bak`에 있고, 새 세션부터 모두 적용된다고 적는다.

명령이 실패하면 파일은 바뀌지 않은 것이다. 오류 내용을 그대로 알리고 멈춘다.
