# Domain 3: 키보드 포커스 관리, 복합 위젯 및 감사 (25%)

시각장애인, 운동장애인, 그리고 파워 유저는 마우스가 아닌 **키보드(Tab, Shift+Tab, Enter, Space, Arrow Keys, Esc)**만으로 웹을 탐색합니다. Domain 3는 포커스 제어 알고리즘, WAI-ARIA APG 복합 위젯 패턴, 그리고 실무 접근성 감사(Audit) 방법을 다룹니다.

---

## 1. Focus Trapping vs Roving `tabindex`

두 패턴은 모두 키보드 사용성을 위한 핵심 기법이지만 적용 대상이 완전히 다릅니다.

| 비교 항목 | Focus Trapping (포커스 트랩) | Roving `tabindex` (이동형 탭인덱스) |
| :--- | :--- | :--- |
| **적용 위젯** | 모달 다이얼로그 (`<dialog>` / `role="dialog"`), 풀스크린 드로어 | **복합 위젯 내부** (Tabs, Toolbar, Menu, Radio Group, Grid) |
| **사용 키** | **`Tab` / `Shift+Tab`** (모달 내부 요소 간 순환) | **`Arrow Left/Right/Up/Down`** (위젯 내부 항목 간 이동) |
| **핵심 원리** | 모달 밖 배경으로 포커스가 빠져나가지 못하게 가두고, 닫을 때 **원래 트리거 버튼으로 초점 복귀** | 위젯 전체를 단 **1개의 Tab 정류장**으로 만들고, 활성 항목만 `tabindex="0"`, 비활성 항목은 `tabindex="-1"` |
| **모던 HTML/CSS** | 네이티브 `<dialog>.showModal()` + 배경에 **`inert`** 속성 사용 | JS로 화살표 키 입력 시 `tabindex` 값(`0` ↔ `-1`) 동적 스왑 및 `.focus()` 호출 |

### Roving `tabindex` 실제 HTML/JS 구현 예시 (Tablist)

```html
<div role="tablist" aria-label="계정 설정">
  <button role="tab" aria-selected="true" tabindex="0" id="tab-1">프로필</button>
  <button role="tab" aria-selected="false" tabindex="-1" id="tab-2">보안</button>
  <button role="tab" aria-selected="false" tabindex="-1" id="tab-3">알림</button>
</div>
```

- 사용자가 `Tab`을 누르면 `tab-1`에만 한 번 멈추고, 다시 `Tab`을 누르면 탭 목록을 빠져나가 다음 섹션으로 이동합니다.
- `tab-1`에서 `ArrowRight`를 누르면 `tab-1`은 `tabindex="-1"`이 되고 `tab-2`가 `tabindex="0"` + `.focus()`를 받습니다.
- **절대 금지**: `tabindex="1"`, `tabindex="2"` 같은 **양수(`> 0`) `tabindex`는 DOM 순서와 시각 순서를 파괴**하므로 어떤 경우에도 사용 금지입니다!

---

## 2. Skip Link & Landmarks (건너뛰기 링크와 랜드마크)

스크린리더 사용자와 키보드 사용자가 매 페이지마다 수십 개의 상단 GNB 링크를 반복 Tab하지 않도록 돕는 구조입니다 (`2.4.1 Bypass Blocks`).

1. **Skip Link (본문 바로가기)**: `<body>` 최상단 첫 번째 포커스 요소로 배치. 평상시에는 화면 밖(`sr-only`)에 숨겼다가 `:focus` 시 화면 상단에 선명히 노출.
   ```html
   <a href="#main-content" class="skip-link">본문 바로가기</a>
   ...
   <main id="main-content" tabindex="-1">...</main>
   ```
   > `main`에 `tabindex="-1"`을 주면 링크 클릭 시 실제 키보드 포커스까지 본문 시작점으로 확실히 이동합니다.
2. **HTML5 Landmarks**: `<header>`, `<nav>`, `<main>`, `<aside>`, `<footer>`를 중복 없이 의미에 맞게 배치. 같은 `<nav>`가 2개 이상이면 `aria-label="주 메뉴"` / `aria-label="푸터 메뉴"`로 구분해야 합니다.

---

## 3. 자동 감사 vs 수동 감사 (Accessibility Audit)

| 감사 방식 | 대표 도구 | 탐지 가능한 이슈 (전체 중 약 30~50%) | 탐지 불가능한 이슈 (수동 검증 필수) |
| :--- | :--- | :--- | :--- |
| **자동화 도구 (Automated)** | axe-core, Lighthouse, WAVE, Pa11y | 명도 대비 수치 미달, `alt` 속성 누락, `<label>` 없는 `<input>`, 잘못된 ARIA 속성명 | `alt="이미지"` 같은 **부적절한 대체 텍스트 품질**, **논리적 Tab 순서**, 모달 닫힘 후 초점 복귀, 키보드 트랩, 직관적 에러 메시지 |
| **수동 감사 (Manual)** | 키보드 단독 탐색 + 스크린리더(NVDA, VoiceOver, JAWS) | 모든 인터랙션 플로우, 동적 상태 알림(`aria-live`), 초점 가림(`2.4.11`), 인지적 이해도 | 대규모 전체 페이지 일괄 스캔 속도 |

> **🎯 실전/시험 함정**: "Lighthouse 접근성 점수 **100점**을 받았으니 우리 사이트는 WCAG 2.2 AA를 100% 준수한다"는 주장은 **대표적인 거짓**입니다. axe-core 기반 자동화 도구는 전체 접근성 결함의 **약 30~50%만 기계적으로 검출**할 뿐이며, 나머지 핵심(키보드 운용성, 대체 텍스트 의미, 스크린리더 실사용성)은 반드시 **수동 테스트**로 검증해야 합니다.


---

## 6. 실전 WAI-ARIA 4대 복합 위젯 키보드 명세 (APG 기준)

| 위젯 패턴 | 필수 ARIA 역할 & 속성 | 필수 키보드 인터랙션 |
| :--- | :--- | :--- |
| **Tabs (`tablist` / `tab` / `tabpanel`)** | `aria-selected="true/false"`, `aria-controls`, `aria-labelledby` | `Left/Right`(수평 탭 전환), `Home/End`(첫/끝 탭), `Tab` 키는 패널 본문으로 즉시 이동 |
| **Accordion** | 버튼(`aria-expanded`, `aria-controls`)을 **`<h2~h4>` 헤딩 내부에** 배치 | `Enter`/`Space` 토글 (헤딩 자체가 버튼이 아니라 헤딩 안에 `<button>` 배치!) |
| **Combobox / Autocomplete** | `<input role="combobox" aria-expanded aria-controls aria-activedescendant>` | `Down/Up` 옵션 탐색(포커스는 input 유지!), `Enter` 선택, `Esc` 닫기 |
| **Tooltip** | `role="tooltip"` + 트리거 요소에 `aria-describedby` | 마우스 호버뿐 아니라 **키보드 `Focus` 시에도 표시**, **`Esc` 키로 즉시 닫힘 (WCAG 1.4.13!)** |


---

## 6. 실전 WCAG 2.2 AA/AAA 심화: 명도 대비 · 미디어 · 인지 접근성 체크리스트

| WCAG 기준 | 최소 요구 수치 / 규칙 | 실무 구현 및 검증 포인트 |
| :--- | :--- | :--- |
| **1.4.3 Contrast (Minimum, AA)** | 일반 텍스트 **`4.5:1`** / 큰 텍스트(18pt 또는 14pt Bold) **`3:1`** | 플레이스홀더(`::placeholder`)와 비활성(Disabled) 외 에러 문구도 반드시 `4.5:1` 준수! |
| **1.4.11 Non-text Contrast (AA)** | UI 컴포넌트 경계선(Input 테두리, 버튼, 체크박스, 포커스 링), 아이콘, 차트 **`3:1`** | 연한 회색(`#e2e8f0`) Input 테두리는 흰 배경 대비 `1.3:1`로 **불합격** → `#64748b`/`#767676` 이상 사용! |
| **1.4.1 Use of Color (A)** | 색상만으로 정보 전달 금지 (빨간 테두리만 표시 X) | 에러 아이콘 + 텍스트 메시지, 차트는 패턴/라벨 병행 |
| **2.4.7 & 2.4.11 Focus Visible / Not Obscured** | 키보드 포커스 링 명확히 표시 (`:focus-visible`) + Sticky 헤더에 가리지 않음 | `outline: none` 단독 사용 **절대 금지!** `scroll-margin-top` 설정 |
| **1.2.2 Captions & 1.2.5 Audio Description** | 영상 자막(Captions) + 시각 정보 음성 해설(Audio Description) | 자동 생성 자막은 오탈자 검수 후 제공 필수 |
