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

---

## 7. WAI-ARIA APG 복합 위젯 완전 HTML + Vanilla JS 구현 패턴

시험과 실무 코드 리뷰에서는 "무슨 Role을 쓰는가"를 넘어 **정확한 DOM 연결(`aria-controls`, `aria-labelledby`, `aria-activedescendant`)과 키보드 이벤트 핸들러**를 구현할 수 있어야 합니다.

### 7.1 Pattern 1: Accessible Tabs (Roving `tabindex` 완전 구현)

```html
<div class="tabs-container">
  <div role="tablist" aria-label="계정 설정 메뉴">
    <button role="tab" id="t-1" aria-selected="true" aria-controls="p-1" tabindex="0">프로필</button>
    <button role="tab" id="t-2" aria-selected="false" aria-controls="p-2" tabindex="-1">보안</button>
    <button role="tab" id="t-3" aria-selected="false" aria-controls="p-3" tabindex="-1">결제</button>
  </div>
  <div role="tabpanel" id="p-1" aria-labelledby="t-1" tabindex="0">프로필 설정 본문...</div>
  <div role="tabpanel" id="p-2" aria-labelledby="t-2" tabindex="0" hidden>보안 설정 본문...</div>
  <div role="tabpanel" id="p-3" aria-labelledby="t-3" tabindex="0" hidden>결제 설정 본문...</div>
</div>
<script>
const tabs = Array.from(document.querySelectorAll('[role="tab"]'));
const activateTab = (nextTab) => {
  tabs.forEach((t) => {
    const selected = t === nextTab;
    t.setAttribute('aria-selected', String(selected));
    t.setAttribute('tabindex', selected ? '0' : '-1');
    document.getElementById(t.getAttribute('aria-controls')).hidden = !selected;
  });
  nextTab.focus();
};
document.querySelector('[role="tablist"]').addEventListener('keydown', (e) => {
  const idx = tabs.indexOf(document.activeElement);
  if (idx === -1) return;
  let nextIdx = idx;
  if (e.key === 'ArrowRight') nextIdx = (idx + 1) % tabs.length;
  else if (e.key === 'ArrowLeft') nextIdx = (idx - 1 + tabs.length) % tabs.length;
  else if (e.key === 'Home') nextIdx = 0;
  else if (e.key === 'End') nextIdx = tabs.length - 1;
  else return;
  e.preventDefault();
  activateTab(tabs[nextIdx]);
});
</script>
```
> **핵심 디테일**: `role="tabpanel"`에 `tabindex="0"`을 부여하면(패널 내부 첫 요소가 버튼·링크 등 포커스 가능 요소가 없는 순수 텍스트일 때도) 사용자가 `Tab` 한 번으로 탭 목록을 빠져나와 본문 영역으로 안착할 수 있습니다.

### 7.2 Pattern 2: Accessible Accordion (Heading + Button 중첩 계약)

```html
<div class="accordion">
  <h3>
    <button type="button" aria-expanded="false" aria-controls="acc-panel-1" id="acc-btn-1">
      배송비는 얼마인가요?
    </button>
  </h3>
  <div id="acc-panel-1" role="region" aria-labelledby="acc-btn-1" hidden>
    3만 원 이상 주문 시 무료 배송됩니다.
  </div>
</div>
```
- **주의**: `<button><h3>...</h3></button>`은 HTML 명세 위반이며 스크린리더에서 헤딩 탐색(`H` 키)을 망가뜨립니다. 반드시 **`<h3>` 안에 `<button>`**을 넣으세요!

### 7.3 Pattern 3: Accessible Combobox (`aria-activedescendant`)

```html
<label for="city-input">도시 검색</label>
<input
  id="city-input"
  type="text"
  role="combobox"
  aria-autocomplete="list"
  aria-expanded="true"
  aria-controls="city-listbox"
  aria-activedescendant="opt-seoul"
/>
<ul id="city-listbox" role="listbox" aria-label="도시 목록">
  <li id="opt-seoul" role="option" aria-selected="true">서울특별시</li>
  <li id="opt-busan" role="option" aria-selected="false">부산광역시</li>
</ul>
```
- **왜 Roving `tabindex`가 아닌 `aria-activedescendant`인가?** 사용자가 `ArrowDown`을 눌러 "부산광역시"를 하이라이트한 상태에서도 곧바로 `"시"` 글자를 이어서 타이핑하거나 `Backspace`를 칠 수 있으려면 **실제 DOM 포커스는 계속 `<input>`에 머물러 있어야 하기 때문**입니다.

### 7.4 Pattern 4: Disclosure Menu vs `role="menu"` (APG 최고 함정!)
웹사이트 상단 내비게이션의 "제품 소개 ▾" 드롭다운을 구현할 때 수많은 개발자가 `role="menu"`와 `role="menuitem"`을 붙였다가 접근성 감사에서 탈락합니다.
- **`role="menu"` 사용처**: 데스크톱 앱(Word, Figma)의 `[파일 > 저장 / 내보내기]` 같은 **명령(Action) 메뉴바** 전용. `Tab` 키로 항목 이동이 불가능하고 오직 화살표 키만 쓰므로 일반 웹사이트 내비게이션 링크에 쓰면 사용자가 혼란에 빠집니다.
- **웹사이트 내비게이션 드롭다운 (Disclosure Pattern)**: 단순 `<button aria-expanded="false" aria-controls="nav-sub">제품</button>` + 내부 `<ul id="nav-sub"><li><a href="...">...</a></li></ul>` 구조가 표준이며, `Tab` 키로 자연스럽게 링크를 탐색하고 `Esc` 키로 닫히게 구현합니다.

---

## 8. 포커스 스타일링 엔지니어링 & Windows High Contrast (`forced-colors`)

### 8.1 어떤 배경에서도 3:1 대비를 보장하는 이중 포커스 링 (Dual-Tone Ring)
버튼 색상이 어두운 네이비든 흰색이든 `outline` 1개만 그리면 어떤 배경 위에서는 대비가 `3:1` 미만으로 떨어질 수 있습니다.

```css
/* 밝은 안쪽 링 + 어두운 바깥쪽 링 (또는 그 반대)으로 모든 배경에서 3:1+ 보장 */
:focus-visible {
  outline: 2px solid #1d4ed8;
  outline-offset: 2px;
  box-shadow: 0 0 0 4px #ffffff;
}

/* Windows 고대비 모드(Forced Colors)에서는 box-shadow가 제거되므로 투명 outline 필수! */
@media (forced-colors: active) {
  button, a, input {
    border: 1px solid ButtonText;
  }
  :focus-visible {
    outline: 3px solid Highlight;
    outline-offset: 2px;
  }
}
```
- **핵심 팁**: 버튼의 테두리를 디자인상 투명하게 만들고 싶을 때도 `border: none` 대신 **`border: 1px solid transparent`** 또는 `outline: 2px solid transparent`를 쓰면, 일반 모드에서는 안 보이다가 Windows High Contrast 모드(`forced-colors: active`)가 켜지는 순간 OS가 `transparent`를 시스템 텍스트/하이라이트 색상으로 자동 치환해 버튼 경계가 선명히 살아납니다!

### 8.2 모달 포커스 관리 완전 JS 패턴 (열기 → 트랩 → 복귀)

```javascript
let lastFocusedElement = null;
const dialog = document.getElementById("confirm-dialog");
const appRoot = document.getElementById("app-root");

function openModal(triggerBtn) {
  lastFocusedElement = triggerBtn || document.activeElement;
  appRoot.inert = true; // 배경 전체 클릭·Tab·스크린리더 원천 차단
  dialog.showModal();   // 네이티브 Top Layer + Esc 자동 닫기 + 첫 포커스 이동
}

dialog.addEventListener("close", () => {
  appRoot.inert = false;
  if (lastFocusedElement && typeof lastFocusedElement.focus === "function") {
    lastFocusedElement.focus(); // 닫힌 후 반드시 원래 버튼으로 초점 복귀!
  }
});
```

---

## 9. 자동화 CI(axe-core/Playwright) & 수동 접근성 감사 프로토콜

### 9.1 Playwright + `@axe-core/playwright` WCAG 2.2 AA CI 게이트

```typescript
import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

test("결제 페이지 WCAG 2.2 AA 자동 스캔", async ({ page }) => {
  await page.goto("http://localhost:3000/checkout");
  const results = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
    .analyze();
  expect(results.violations).toEqual([]);
});
```

### 9.2 수동 접근성 감사 8단계 현장 프로토콜 (Mouse Unplugged)
자동화 도구(약 35% 검출)가 절대 잡지 못하는 나머지 65%를 검증하는 실무 절차입니다.
1. **마우스 선 뽑기 (Keyboard-Only Walk)**: `Tab`으로 모든 인터랙티브 요소에 도달 가능한가? 포커스 링이 모든 요소에서 선명한가(`2.4.7`)?
2. **포커스 가림 확인 (`2.4.11`)**: `Shift+Tab`으로 거꾸로 올라갈 때 스티키 헤더나 하단 쿠키 배너 뒤로 포커스가 완전히 숨지 않는가?
3. **모달 & 드로어 순환**: 모달 열기 → `Tab` 끝까지 → `Esc` 닫기 → 원래 버튼으로 포커스 복귀 확인.
4. **400% 확대 Reflow (`1.4.10`)**: `1280px` 창을 `400%` 줌(=`320px`)으로 키웠을 때 가로 스크롤 없이 모든 버튼 클릭 가능 확인.
5. **Text Spacing 북마클릿 테스트 (`1.4.12`)**: 줄 높이 1.5, 자간 0.12em 강제 주입 시 텍스트 잘림·겹침 여부 확인.
6. **스크린리더 4대 단축키 순회 (NVDA / VoiceOver)**:
   - 헤딩(`H`) 계층이 논리적인가 (`h1` → `h2` → `h3`)?
   - 랜드마크(`D` / Rotor)로 `main`, `nav` 즉시 이동 가능한가?
   - 모든 폼 입력란과 에러 메시지가 정확히 낭독되는가?
   - 동적 토스트(`aria-live="polite"`)가 페이지 새로고침 없이 읽히는가?

> **🎯 실전/시험 함정**: "내비게이션 메뉴를 `role="menu"`로 만들고 `aria-haspopup="true"`를 달았으니 모범적인 ARIA 구현이다"는 주장은 **대표적인 오답**입니다. `role="menu"`는 애플리케이션 동작 메뉴 전용이며, 웹사이트 내비게이션 링크 드롭다운에 쓰면 스크린리더의 링크 목록 탐색 기능을 망가뜨립니다. 웹사이트 내비게이션 드롭다운에는 **`<button aria-expanded>` + `<ul><a>` Disclosure 패턴**을 사용해야 합니다.

---

## 10. Pattern 5 & 6: Accessible Carousel & Toast/Notification 고급 명세

웹 서비스에서 가장 자주 접근성 감사에 걸리는 두 가지 동적 위젯의 표준 패턴입니다.

### 10.1 Pattern 5: Accessible Carousel (회전 배너, `2.2.2` + APG)

```html
<section aria-roledescription="carousel" aria-label="이달의 프로모션">
  <div class="carousel-controls">
    <button type="button" id="pause-btn" aria-label="자동 슬라이드 일시정지">❚❚</button>
    <button type="button" aria-label="이전 슬라이드">‹</button>
    <button type="button" aria-label="다음 슬라이드">›</button>
  </div>
  <!-- 자동 회전 중에는 polite가 아닌 off로 두어야 사용자 방해 방지, 수동 버튼 클릭 시만 polite 전환! -->
  <div class="slides" aria-live="off">
    <div role="group" aria-roledescription="slide" aria-label="1 / 3">
      <a href="/promo-1">봄맞이 전 품목 20% 할인</a>
    </div>
  </div>
</section>
```
- **핵심 규칙 3가지**:
  1. **자동 재생 시 `aria-live="off"` 유지**: 캐러셀이 5초마다 바뀔 때 `aria-live="polite"`가 켜져 있으면, 스크린리더 사용자가 페이지 아래쪽 본문을 읽다가 5초마다 슬라이드 광고 문구로 끼어들림을 당합니다. 사용자가 `[다음]`/`[이전]` 버튼을 직접 눌렀을 때만 일시적으로 `polite`로 알립니다.
  2. **호버·포커스 시 자동 회전 정지 + 명시적 `[일시정지]` 버튼 (`2.2.2`)**: 키보드 포커스가 슬라이드 안으로 들어오면 자동 회전을 즉시 멈추어야 Tab 이동 중 슬라이드가 도망가는 현상을 막습니다.
  3. **비활성 슬라이드 격리**: 화면 밖에 숨겨진 2번, 3번 슬라이드 내부의 링크가 Tab 키에 걸리지 않도록 반드시 `hidden` 또는 `inert`를 적용하세요.

### 10.2 Pattern 6: Toast / Snackbar 접근성 규칙 (`4.1.3` + `2.2.1`)
- **포커스 탈취(Focus Stealing) 금지**: 저장 완료 토스트가 떴다고 해서 사용자 포커스를 토스트 내부로 강제 이동시키면 안 됩니다(`3.2.1` 혼란 유발). `<div role="status" aria-live="polite">`로 음성만 전달하세요.
- **Actionable Toast의 자동 소멸 금지**: 만약 토스트 안에 `[실행 취소(Undo)]` 버튼이 들어 있다면, 4초 만에 자동으로 사라지게 만들면 운동장애나 스크린리더 사용자가 버튼을 누르러 이동하기 전에 사라져 버립니다! 액션 버튼이 있는 알림은 최소 충분한 시간 유예 또는 사용자가 직접 닫을 때까지 유지(또는 상단/인라인 영역에 영구히 실행 취소 제공)해야 합니다.

---

## 11. 키보드 접근성 & 복합 위젯 결함 트리아지(Triage) 실전 6선

실무 감사에서 발견되는 대표 결함들을 WCAG 성공 기준과 코드 수정안으로 매핑한 레퍼런스입니다.

| 발견된 결함 현상 | 위반 WCAG 기준 | 심각도 | 근본 원인 & 즉시 적용 수정 코드 |
| :--- | :---: | :---: | :--- |
| **1. `<div onclick="open()">` 클릭은 되나 키보드 Tab 도달 불가** | `2.1.1` Keyboard (A)<br>`4.1.2` Name, Role, Value | **Blocker** | 시맨틱 `<button type="button">`으로 태그 교체 (가장 빠르고 완벽한 해결) |
| **2. 단일 문자 단축키(`J`, `K`, `/`)가 스크린리더·음성입력과 충돌** | `2.1.4` Character Key Shortcuts (A) | **Serious** | ① 단축키 끄기 설정 제공, ② `Ctrl`/`Alt` 등 수정키 조합으로 재매핑 허용, 또는 ③ **포커스가 있을 때만** 작동하도록 제한 |
| **3. 드롭다운이 DOM 맨 끝(`</body>` 직전 Portal)에 렌더링되어 Tab 순서 이탈** | `2.4.3` Focus Order (A) | **Critical** | 트리거 버튼 바로 다음 DOM에 렌더링하거나, 열릴 때 포커스를 팝오버 첫 요소로 이동시키고 닫힐 때 트리거 버튼으로 `.focus()` 복귀 |
| **4. 커스텀 체크박스 `<span class="box">`에 `outline: none` 적용** | `2.4.7` Focus Visible (AA) | **Serious** | 실제 `<input type="checkbox">`를 시각적 크기(`24×24px`)로 유지한 채 투명(`opacity: 0`) 오버레이하고 `input:focus-visible + .box`에 포커스 링 표시 |
| **5. 모달이 열렸는데 뒤쪽 페이지 링크로 계속 Tab 이동됨** | `2.4.3` Focus Order (A) | **Critical** | 네이티브 `<dialog>.showModal()` 사용 또는 배경 컨테이너에 `inert` 속성 적용 |
| **6. `tabindex="1"`, `tabindex="2"`로 강제 순서 지정 후 새 배너 추가로 순서 꼬임** | `2.4.3` Focus Order (A) | **Moderate** | 모든 양수 `tabindex` 삭제, 시각적 배치(Flex/Grid `order` 왜곡 금지)와 DOM 순서를 일치시킴 |

---

## 12. 문서 개요(Heading Outline) & 랜드마크 설계 실전 감사 기준

시각장애인 스크린리더 사용자의 **67% 이상이 새로운 웹페이지에 진입했을 때 가장 먼저 헤딩(`<h1>`~`<h6>`) 목록을 탐색**하여 페이지 구조를 파악합니다(WebAIM Screen Reader User Survey).

### 12.1 헤딩 계층(`1.3.1` + `2.4.6` Headings and Labels) 4대 규칙
1. **페이지당 핵심 주제를 대표하는 `<h1>` 1개 권장**: 대시보드나 SPA에서도 현재 뷰의 최상위 제목은 `<h1>`으로 지정하고 `document.title`과 맥락을 일치시킵니다.
2. **단계 건너뛰기(Level Skipping) 금지**: 디자인 폰트 크기 때문에 `<h1>` 다음에 곧바로 `<h4>`를 쓰지 마세요! 시맨틱은 `<h2>`로 유지하고 시각적 크기만 CSS 클래스(`.text-sm`)로 조절해야 합니다.
3. **로고에 `<h1>` 남발 금지**: 모든 서브 페이지의 상단 헤더 로고에 `<h1>`을 달면, 막상 본문 제목이 `<h2>`로 밀려나 스크린리더 사용자가 본문 시작점을 찾기 어려워집니다. 로고는 `<a><img alt="홈"></a>`으로 두고 본문 제목에 `<h1>`을 사용하세요.
4. **고유한 랜드마크 라벨링**: 한 페이지에 `<nav>`가 2개 이상(상단 GNB + 좌측 사이드바 + 하단 페이지네이션) 있으면 반드시 `aria-label="주 메뉴"`, `aria-label="보조 메뉴"`, `aria-label="페이지네이션"`으로 구분해 `D` 키/Rotor 탐색 시 혼동을 방지합니다.
