---
name: eli5
description: 사용자가 /eli5:eli5 <주제> 를 입력했거나, 어떤 것의 작동 원리를 그림으로 설명해 달라고 할 때(그림으로 설명, 처음 듣는 사람도 알게) 쓴다. 그림 요청 없이 "이해하기 쉽게 설명해줘"만 하면 쓰지 않고 채팅으로 답한다.
---

# eli5

주제를 처음 듣는 사람도 이해하도록, 큰 그림과 적은 글로 된 HTML 아티팩트를 만든다.

주제: $ARGUMENTS

아티팩트 게시 규약(title, 아이콘, 외부 자원 허용 범위)은 Artifact 도구 설명을 따른다. 글꼴·크기·색·배치는 이 문서가 정한다.

## 페이지 구성 (순서대로)

1. **제목(`h1`)**: 주제의 핵심을 한 문장으로 쓴다.
2. **리드(`.lead`)**: 1~2문장.
3. **큰 그림 1장**: 전체를 한눈에 보여 준다. 제목·리드 바로 다음에 둔다.
4. **기본 구획 3~5개**: 구획마다 `h2` 1개, 그림·순서 칸·비교 칸 중 1개, 문단과 캡션을 합쳐 3문장 이내. 순서 칸과 비교 칸의 글은 칸마다 1~2줄로 쓴다. `h2` 아래 묶음은 `h3`을 쓴다.
5. **더 자세히(`details`)**: 사용자가 세부 내용을 요청했거나 실행 기록 같은 근거 자료가 있으면 맨 끝에 둔다. 실제 값, 설정, 표, 원문, 파일 경로, 확인 범위를 항목별 `details`에 나눠 접는다. 해당 내용이 없으면 이 묶음을 만들지 않는다.

글은 일상어로 쓰고, 전문 용어는 처음 나올 때 풀어 준다. 기본 구획에 값을 넣는다면 구획마다 이해에 꼭 필요한 값 하나만 쓴다. 순서 번호는 값으로 치지 않는다.

시작 틀에 doctype과 viewport가 없는 것은 게시할 때 뼈대가 씌워지기 때문이다.

## 시작 틀

아래를 페이지 맨 앞에 그대로 넣고 시작한다. 글꼴·크기·색은 이 값을 그대로 쓰고, 부족한 스타일은 이 토큰으로 덧붙인다.

```html
<title>이름</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nanum+Gothic+Coding:wght@400;700&family=Noto+Sans+KR:wght@400;500;700&display=swap">
<style>
:root {
  --bg: #F3F5F8; --panel: #FFFFFF; --fg: #17212C; --dim: #4F5C6B; --line: #C7D0DA;
  --a: #0B7A72; --a-soft: #E3F4F2; --b: #3B4BB8; --b-soft: #E8EAFB;
  --c: #945300; --c-soft: #FBF0DE; --d: #8A3A9C; --d-soft: #F6EAF9; --no: #B3261E;
  --sans: "Noto Sans KR", "Malgun Gothic", "Apple SD Gothic Neo", sans-serif;
  --mono: "Nanum Gothic Coding", Consolas, "Malgun Gothic", monospace;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #10161D; --panel: #18212B; --fg: #E6EDF3; --dim: #A7B4C1; --line: #33414F;
  --a: #4FCBC0; --a-soft: #16282B; --b: #9AA6FF; --b-soft: #1C2138;
  --c: #F2AE4B; --c-soft: #2B2417; --d: #D795EA; --d-soft: #2A1E30; --no: #FF8A80; color-scheme: dark;
} }
:root[data-theme="dark"] {
  --bg: #10161D; --panel: #18212B; --fg: #E6EDF3; --dim: #A7B4C1; --line: #33414F;
  --a: #4FCBC0; --a-soft: #16282B; --b: #9AA6FF; --b-soft: #1C2138;
  --c: #F2AE4B; --c-soft: #2B2417; --d: #D795EA; --d-soft: #2A1E30; --no: #FF8A80; color-scheme: dark;
}
body { background: var(--bg); color: var(--fg); font: 400 18px/1.7 var(--sans); word-break: keep-all; overflow-wrap: break-word; }
.wrap { max-width: 960px; margin: 0 auto; padding-block: 40px 72px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); box-sizing: content-box; display: flex; flex-direction: column; gap: 56px; }
header, section { display: flex; flex-direction: column; gap: 16px; min-width: 0; }
h1, h2, h3, p { margin: 0; }
h1 { font-size: clamp(32px, 5vw, 44px); line-height: 1.3; font-weight: 700; text-wrap: balance; }
h2 { font-size: 28px; line-height: 1.35; font-weight: 700; text-wrap: balance; }
h3 { font-size: 21px; line-height: 1.4; font-weight: 700; }
.lead { font-size: 21px; line-height: 1.6; }
.cap { font-size: 16px; line-height: 1.6; color: var(--dim); }
code, pre, .mono { font-family: var(--mono); word-break: normal; overflow-wrap: anywhere; }
code { font-size: 17px; }
pre { margin: 0; font-size: 16px; line-height: 1.6; white-space: pre-wrap; }
ul { margin: 0; padding-left: 22px; }
.r-a { --r: var(--a); --rs: var(--a-soft); } .r-b { --r: var(--b); --rs: var(--b-soft); }
.r-c { --r: var(--c); --rs: var(--c-soft); } .r-d { --r: var(--d); --rs: var(--d-soft); }
.who { color: var(--r, var(--dim)); font-weight: 700; }
.box { background: var(--rs, var(--panel)); border: 1px solid var(--r, var(--line)); border-radius: 8px; padding: 16px; display: flex; flex-direction: column; gap: 8px; min-width: 0; }
.row { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr)); gap: 16px; }
.row2 { grid-template-columns: repeat(auto-fit, minmax(min(100%, 400px), 1fr)); }
.flow { list-style: none; margin: 0; padding: 0; counter-reset: s; display: flex; flex-direction: column; gap: 12px; }
.flow > li { counter-increment: s; position: relative; display: grid; grid-template-columns: 40px minmax(0, 1fr); gap: 12px; align-items: start; }
.flow > li::before { content: counter(s); position: relative; z-index: 1; width: 40px; height: 40px; box-sizing: border-box; border-radius: 50%; display: grid; place-items: center; font-weight: 700; background: var(--bg); border: 2px solid var(--r, var(--line)); color: var(--r, var(--fg)); }
.flow > li:not(:last-child)::after { content: ""; position: absolute; left: 19px; top: 40px; bottom: -12px; width: 2px; background: var(--line); }
.tw { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; font-size: 17px; background: var(--panel); }
th, td { text-align: left; padding: 10px 12px; border-bottom: 1px solid var(--line); vertical-align: top; }
th { font-size: 15px; color: var(--dim); font-weight: 700; }
td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
details { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; }
summary { cursor: pointer; padding: 12px 16px; font-weight: 700; }
summary:focus-visible { outline: 2px solid var(--b); outline-offset: -2px; }
.more { padding: 16px; border-top: 1px solid var(--line); display: flex; flex-direction: column; gap: 16px; min-width: 0; }
.fig { margin: 0; display: flex; flex-direction: column; gap: 8px; min-width: 0; }
.fig svg { display: block; width: 100%; height: auto; }
.fig .w { display: none; }
.fig .n { max-width: 520px; margin: 0 auto; }
@media (min-width: 992px) { .fig .w { display: block; } .fig .n { display: none; } }
svg .shape { fill: var(--rs, var(--panel)); stroke: var(--r, var(--line)); stroke-width: 2.5; }
svg .ln { fill: none; stroke: var(--r, var(--dim)); stroke-width: 2.5; stroke-linecap: round; stroke-linejoin: round; }
svg .fillr { fill: var(--r, var(--dim)); }
svg text { fill: var(--fg); font-family: var(--sans); }
svg .t { font-size: 16px; } svg .tb { font-size: 19px; font-weight: 700; }
svg .tm { font-family: var(--mono); font-size: 16px; } svg .td { fill: var(--dim); }
svg .tn { fill: var(--no); font-weight: 700; }
.fig .n .t, .fig .n .tm { font-size: 17px; } .fig .n .tb { font-size: 19px; }
</style>

<div class="wrap" lang="ko">
  <header><h1>…</h1><p class="lead">…</p></header>
  …
</div>
```

## 부품 사용법

| 내용 | 부품 |
|---|---|
| 순서가 있는 단계 | `<ol class="flow"><li class="r-a"><div class="box">…</div></li></ol>` |
| 나란히 비교하는 칸 2~3개 | `<div class="row">` 안에 `.box` |
| 나란히 비교하는 칸 4개 | `<div class="row row2">` 안에 `.box` |
| 세부 값, 원문, 표 | `<details><summary>…</summary><div class="more">…</div></details>` |
| 넓은 표 | `<div class="tw"><table>…</table></div>` |
| 그림 설명 | `<figure class="fig">` 안에 그림 + `<figcaption class="cap">` |

- 페이지의 박스는 `.box`와 `details` 두 종류로 만든다.
- 모서리는 8px(그림 사물은 `rx="8"`), 원은 원으로 그린다.
- 글과 그림은 `.wrap` 폭 전체를 쓴다.

## 역할 색

- 주제에 서로 다른 행위자가 있으면 행위자마다 `.r-a` ~ `.r-d` 중 하나를 정해 페이지 끝까지 유지한다.
- 행위자가 5개 이상이면 하는 일이 비슷한 것끼리 묶어 4개로 줄이고, 묶은 내용은 글로 설명한다.
- 역할 색은 그 행위자의 칸, 그림 사물, 이름, 그 행위자가 보내는 화살표에 쓴다. HTML의 이름은 `.who`, 그림 속 이름은 `.fillr`로 쓴다.
- 스스로 움직이지 않는 사물(파일, 웹사이트, 결과물)은 색 없는 `class="shape"`로 그린다.
- 행위자가 아닌 정보(반복 여부, 보조 문구, 파일 경로)는 `--dim`으로 쓴다.
- 행위자가 없는 주제는 `.r-b` 하나를 핵심 결과에만 쓴다.
- 금지·없음을 알릴 때는 `.tn`(`--no`)에 글자를 함께 쓴다.

## 그림

그림은 인라인 SVG로 넓은판과 좁은판 두 벌을 그린다. 각 벌은 모두 다음을 갖춘다.

| 판 | 클래스 | viewBox 폭 | 배치 |
|---|---|---|---|
| 넓은판 | `class="w"` | 960 | 가로 |
| 좁은판 | `class="n"` | 360 | 세로 |

- 글자는 `.t`(16), `.tb`(19 굵게), `.tm`(코드), `.td`(보조 색 추가)를 쓰고 `font-size`를 새로 정하지 않는다.
- 사물은 `class="shape r-a"`, 선은 `class="ln r-a"`, 화살촉은 아래 marker로 그린다.
- 글자 칸은 글자보다 양옆 12 이상 넓게 잡는다. 한글 한 글자 폭은 글자 크기와 같게 계산한다(`.t`는 16, `.tb`는 19, 좁은판 `.t`는 17).
- 라벨은 가리키는 대상 안이나 바로 옆(12 이내)에 둔다. 가로 화살표 라벨은 선 위에 8 이상 띄우고, 세로 화살표 라벨은 선 옆 12 이내에 둔다.
- 화살표와 선은 사물·라벨을 지나지 않는 경로로 그린다.
- 그림 속 글자는 공백을 포함해 한 줄 12자 이내 짧은 말로 쓴다.
- SVG마다 `role="img"`, `<title>`을 넣고 그 SVG 안의 `<defs>`에 marker를 둔다. 숨겨진 SVG의 marker는 표시되지 않으므로 id를 그림마다 다르게 붙인다(`arr1w`, `arr1n`).

```html
<marker id="arr1w" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker>
```

## 게시 전 확인

- [ ] 넓은 화면의 첫 화면에 제목, 리드, 큰 그림이 있고(좁은 화면은 그림이 시작되면 된다) 기본 구획은 3~5개다.
- [ ] 세부 값, 원문, 표, 파일 경로는 `details` 안에 있다.
- [ ] 시작 틀의 글꼴과 크기를 그대로 썼고, 폭 360px 이상 화면에서 글자는 15px 이상이다.
- [ ] 모든 그림에 `.w`, `.n` 두 벌이 있고 marker id가 겹치지 않는다.
- [ ] 역할 색이 행위자를 가리킬 때만 쓰였다.
- [ ] 라벨과 화살표가 사물과 겹치지 않고, 글자가 칸 밖으로 나가지 않는다.
- [ ] 설명한 내용이 그림에도 보인다.
