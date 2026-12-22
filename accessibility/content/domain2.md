# Domain 2: WAI-ARIA 제1원칙 및 시맨틱 HTML (25%)

WAI-ARIA(Web Accessibility Initiative – Accessible Rich Internet Applications)는 네이티브 HTML만으로 표현할 수 없는 동적 위젯(탭, 아코디언, 모달, 실시간 알림)에 **역할(Role), 상태(State), 속성(Property)**을 부여해 스크린리더 등 보조기술이 해석할 수 있게 만드는 명세입니다.

![WAI-ARIA & Focus Control](images/02_a11y_aria_focus.svg)

---

## 1. WAI-ARIA 5대 원칙 (특히 제1원칙!)

1. **제1원칙 (First Rule of ARIA): "No ARIA is better than Bad ARIA"**
   - 네이티브 HTML 요소(`<button>`, `<a href>`, `<select>`, `<dialog>`, `<nav>`)로 필요한 의미와 키보드 동작을 구현할 수 있다면 **절대 `<div>` + `role`/`aria-*`로 재구현하지 마세요.**
   - `<div role="button">`을 쓰면 `tabindex="0"`, `Enter` 키 핸들러, `Space` 키 핸들러(스크롤 방지 포함)를 모두 직접 짜야 합니다. `<button>`은 이 모든 것을 공짜로 제공합니다.
2. **제2원칙**: 네이티브 시맨틱을 불필요하게 덮어쓰지 마세요 (`<h2 role="tab">` 금지 → `<div role="tab"><h2>...</h2></div>`).
3. **제3원칙**: 모든 인터랙티브 ARIA 컨트롤은 **키보드만으로 조작 가능**해야 합니다.
4. **제4원칙**: 포커스 가능한 요소(`button`, `a`, `input`)에 `role="presentation"`이나 `aria-hidden="true"`를 절대 사용하지 마세요 (스크린리더가 침묵하는 "유령 포커스" 발생).
5. **제5원칙**: 모든 인터랙티브 요소는 **Accessible Name(접근 가능한 이름)**을 가져야 합니다.

---

## 2. Accessible Name 계산 우선순위 (AccName 1.2)

스크린리더가 요소의 이름을 읽을 때 브라우저 접근성 트리(Accessibility Tree)는 아래 우선순위를 따릅니다.

| 우선순위 | 속성 / 방법 | 특징 및 주의사항 |
| :---: | :--- | :--- |
| **1 (최상)** | `aria-labelledby="id1 id2"` | 화면에 보이는 다른 요소의 텍스트를 참조. **자기 자신의 텍스트와 `aria-label`을 덮어씀!** |
| **2** | `aria-label="..."` | 화면에 텍스트가 없는 아이콘 버튼(`X`, 돋보기)에 사용. 내부 텍스트를 덮어씀 |
| **3** | 네이티브 라벨 (`<label for>`, `alt`) | `<input>`과 1:1 연결. 클릭 영역까지 확장되어 가장 권장됨 |
| **4** | 요소 내부 텍스트 콘텐츠 | `<button>저장하기</button>` |
| **5 (최하)** | `title` 속성 / `placeholder` | 보조적 힌트일 뿐, `placeholder`는 입력 시 사라지므로 **라벨 대체 불가** |

### `aria-label` vs `aria-labelledby` vs `aria-describedby`

```html
<!-- ✅ 모범 사례: 제목(labelledby)과 부가 설명(describedby) 분리 -->
<div role="dialog" aria-labelledby="dlg-title" aria-describedby="dlg-desc">
  <h2 id="dlg-title">프로젝트 영구 삭제</h2>
  <p id="dlg-desc">삭제 후에는 모든 데이터가 즉시 파기되며 복구할 수 없습니다.</p>
  <button type="button" aria-label="창 닫기">✕</button>
</div>
```

- **`aria-labelledby`**: 요소의 **이름(Name)**을 지정 (필수 식별자).
- **`aria-describedby`**: 이름 읽힌 후 잠깐 멈춘 뒤 읽히는 **추가 설명(Description)** (예: 비밀번호 형식 조건, 오류 메시지).

---

## 3. Live Regions: 동적 상태 변화 알리기 (`aria-live`)

SPA(React/Vue)에서 페이지 새로고침 없이 토스트 알림, 검색 결과 수, 폼 에러가 나타날 때 스크린리더에 이를 알리는 메커니즘입니다.

| 속성 / Role | 동작 방식 | 언제 사용하는가? |
| :--- | :--- | :--- |
| `aria-live="polite"` (또는 `role="status"`) | 스크린리더가 현재 읽고 있는 문장을 **끝까지 마친 후** 부드럽게 알림 | 장바구니 추가 토스트, "검색 결과 12건", 저장 완료 알림 |
| `aria-live="assertive"` (또는 `role="alert"`) | 현재 읽던 내용을 **즉시 중단(Interrupt)**하고 긴급하게 알림 | 세션 만료 10초 전 경고, 치명적 결제 실패, 폼 제출 에러 |
| `aria-live="off"` | 변경 사항을 알리지 않음 (기본값) | 실시간 주가/타이머처럼 계속 바뀌는 요소 |

### 실무 핵심 규칙: Live Region은 미리 마운트되어 있어야 합니다!
`aria-live="polite"` 컨테이너 자체를 조건부 렌더링(`{showToast && <div aria-live="polite">...</div>}`)으로 한꺼번에 DOM에 삽입하면 일부 스크린리더(NVDA/JAWS)가 이를 감지하지 못합니다. **빈 `<div aria-live="polite">` 컨테이너를 페이지 로드 시 미리 DOM에 마운트해 두고, 그 내부 텍스트만 동적으로 주입**해야 안정적으로 읽힙니다.

> **🎯 실전/시험 함정**: 아이콘 버튼 `<button aria-label="삭제"><svg>...</svg></button>`에서 내부 `<svg>`에 `aria-hidden="true"`를 빠뜨리면 일부 스크린리더가 SVG 내부의 `<title>`이나 경로를 중복으로 읽을 수 있습니다. 장식용 아이콘에는 반드시 `aria-hidden="true"` (및 IE/구형 엣지 대응 `focusable="false"`)를 부여하세요.


---

## 5. 실전 WCAG 2.2 & WAI-ARIA Lab: 접근 가능한 모달 다이얼로그 & 라이브 리전

```html
<!-- 1. 네이티브 <dialog> 우선 사용 (자동 포커스 트랩, Esc 닫기, Top Layer, 배경 inert 지원!) -->
<dialog id="confirm-dialog" aria-labelledby="dlg-title" aria-describedby="dlg-desc">
  <h2 id="dlg-title">계정을 삭제하시겠습니까?</h2>
  <p id="dlg-desc">삭제 후에는 30일 이내에만 복구할 수 있습니다.</p>
  <div class="dialog-actions">
    <button type="button" onclick="closeDialog()">취소</button>
    <button type="button" class="danger" onclick="confirmDelete()">삭제 확인</button>
  </div>
</dialog>

<!-- 2. 스크린 리더 실시간 상태 알림 (ARIA Live Region) -->
<div role="status" aria-live="polite" aria-atomic="true" id="toast-region">
  저장되었습니다.
</div>
```

### WCAG 2.2 신규 9개 성공 기준 중 실무 최다 출제 4선
1. **`2.4.11 Focus Not Obscured (Minimum, AA)`**: 스티키 헤더/배너/쿠키 팝업이 키보드 포커스를 받은 요소를 완전히 가리면 실패! (`scroll-margin-top` 적용 필수).
2. **`2.5.7 Dragging Movements (AA)`**: 드래그 앤 드롭(슬라이더, 칸반 보드)만 지원하면 실패 → 단일 포인터 클릭(상하 이동 버튼, 입력창) 대안 제공 필수.
3. **`2.5.8 Target Size (Minimum, AA)`**: 모든 인터랙티브 터치/클릭 타겟은 **최소 `24×24 CSS px`** (또는 인접 타겟과 충분한 여백) 확보 필수.
4. **`3.3.8 Accessible Authentication (Minimum, AA)`**: 로그인 시 기억력 테스트(암호 외우기)나 퍼즐 CAPTCHA 강제 금지 → 비밀번호 관리자 붙여넣기 허용 + Passkey/이메일 매직링크 지원!

---

## 6. 시맨틱 HTML5 완전 구현: 데이터 테이블, 폼 그룹화 & SVG 패턴

ARIA의 제1원칙은 **"네이티브 HTML을 먼저 써라"**입니다. 시험과 실무에서 가장 자주 깨지는 3대 HTML 시맨틱 구조를 코드 레벨로 정복합니다.

### 6.1 접근 가능한 데이터 테이블 (`<table>`) vs 레이아웃 테이블

```html
<table>
  <caption>2026년 1분기 부서별 접근성 감사 결과</caption>
  <thead>
    <tr>
      <th scope="col">부서</th>
      <th scope="col">검수 페이지</th>
      <th scope="col">AA 통과율</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th scope="row">결제 스쿼드</th>
      <td>24</td>
      <td>96%</td>
    </tr>
  </tbody>
</table>
```
- **핵심 규칙**: `<caption>`으로 테이블 제목 제공, 열 헤더는 `<th scope="col">`, 행 헤더는 `<th scope="row">` 사용. 병합 셀(`colspan`/`rowspan`)이 2단 이상인 복합 표는 각 `<th>`에 고유 `id`를 주고 데이터 `<td>`에 `headers="id1 id2"`로 명시 매핑합니다.
- **레이아웃 테이블 금지**: 만약 불가피하게 이메일 HTML 등에서 배치용 `<table>`을 썼다면 반드시 `<table role="presentation">` (또는 `role="none"`)을 달고 `<th>`, `<caption>`을 절대 쓰지 마세요.

### 6.2 폼 컨트롤 그룹화 (`<fieldset>` + `<legend>`) & 에러 연결

```html
<form novalidate>
  <fieldset>
    <legend>배송 방법 선택 (필수)</legend>
    <label><input type="radio" name="ship" value="std" required /> 일반 배송</label>
    <label><input type="radio" name="ship" value="exp" /> 당일 특급</label>
  </fieldset>

  <div class="field">
    <label for="user-email">이메일 <span aria-hidden="true">*</span></label>
    <input
      id="user-email"
      type="email"
      autocomplete="email"
      aria-required="true"
      aria-invalid="true"
      aria-describedby="email-hint email-err"
    />
    <p id="email-hint">회사 이메일 주소를 입력하세요.</p>
    <p id="email-err" role="alert">⚠ '@'를 포함한 올바른 이메일 형식을 입력하세요.</p>
  </div>
</form>
```
- **`<fieldset>` + `<legend>`가 필수인 이유**: 라디오 버튼 3개를 `<div>`로만 묶고 위에 `<p>배송 방법 선택</p>`이라고 적으면, 스크린리더 사용자는 라디오 버튼에 포커스할 때 "일반 배송, 라디오 버튼, 1/2"만 듣고 **무슨 질문에 답하는지** 전혀 모릅니다! `<legend>`를 쓰면 스크린리더가 "배송 방법 선택, 일반 배송, 라디오 버튼"으로 질문 맥락을 함께 낭독합니다.
- **`aria-describedby` vs `aria-errormessage`**: 이론상 오류 메시지 전용 `aria-errormessage`가 있으나, 구형 JAWS/VoiceOver 호환성이 완벽하지 않으므로 실무에서는 `aria-invalid="true"`와 함께 **`aria-describedby`에 힌트 ID와 에러 ID를 공백으로 나열**하는 패턴이 가장 안전합니다.

### 6.3 SVG 접근성 2가지 패턴 (장식용 vs 의미 전달용)

```html
<!-- 1. 장식용 아이콘 (옆에 텍스트 라벨이 있거나 버튼에 aria-label이 있는 경우) -->
<button type="button" aria-label="알림 설정">
  <svg aria-hidden="true" focusable="false" viewBox="0 0 24 24">...</svg>
</button>

<!-- 2. 단독으로 중요한 정보를 전달하는 인포그래픽/아이콘 SVG -->
<svg role="img" aria-labelledby="svg-title svg-desc" viewBox="0 0 200 100">
  <title id="svg-title">서버 가동률 게이지</title>
  <desc id="svg-desc">현재 가동률은 99.98%로 정상 상태입니다.</desc>
  ...
</svg>
```

---

## 7. WAI-ARIA 상태·속성 심층 분류 및 치명적 오용 10선

### 7.1 자주 혼동되는 상태(State) 속성 4인방

| 속성 | 정확한 용도 | 지원 Role 예시 | 혼동 주의사항 |
| :--- | :--- | :--- | :--- |
| **`aria-pressed`** | **Toggle Button** (음소거, 굵게, 좋아요 등 누름 상태 유지 버튼) | `<button aria-pressed="true">` | 일반 링크나 탭에 사용 금지! |
| **`aria-selected`** | 선택 가능한 **Tab, Option, Gridcell** 중 현재 활성 항목 | `tab`, `option`, `treeitem` | 체크박스나 아코디언에 쓰면 안 됨 |
| **`aria-checked`** | 체크박스, 라디오, 스위치의 체크 상태 (`true`, `false`, **`mixed`**) | `checkbox`, `radio`, `switch` | 전체 선택 체크박스 일부 선택 시 **`"mixed"`** 사용 |
| **`aria-current`** | 내비게이션이나 위자드에서 **현재 위치** 표시 | `page`, `step`, `location`, `date`, `true` | 활성 메뉴 링크에 `aria-selected` 대신 **`aria-current="page"`** 사용! |

### 7.2 실무에서 가장 많이 적발되는 Bad ARIA 안티패턴 8선

1. **내비게이션 링크에 `aria-selected="true"` 남발**: 현재 페이지 메뉴 링크에는 `aria-current="page"`를 써야 합니다 (`aria-selected`는 `tab`/`option` 전용).
2. **`role="heading"`만 쓰고 `aria-level` 누락**: `<div role="heading">`은 수준(1~6)을 알 수 없으므로 `aria-level="2"`가 필수입니다(그냥 `<h2>`를 쓰는 것이 제1원칙).
3. **포커스 가능한 요소에 `aria-hidden="true"`**: `<button aria-hidden="true">`는 키보드 Tab은 걸리는데 스크린리더는 침묵하는 "유령 포커스"를 만듭니다(`4.1.2` 위반).
4. **`aria-disabled="true"`만 달고 클릭 이벤트 미차단**: HTML `disabled` 속성은 브라우저가 클릭과 Tab을 막아주지만, `aria-disabled="true"`는 Tab 포커스를 유지하면서(툴팁 설명 등을 읽게 하려 할 때 유용) 개발자가 JS에서 `onClick` 실행을 직접 막아야 합니다.
5. **시맨틱 없는 `<div>`에 `aria-label` 부여**: `<div>`, `<span>` 같은 Generic 요소에 `aria-label="안내"`를 붙여도 많은 스크린리더(NVDA/JAWS)가 무시합니다. 반드시 의미 있는 `role`이나 랜드마크 요소에 부여하세요.
6. **`<ul role="tablist">` 내부 `<li>` 처리 누락**: `<ul role="tablist"><li><button role="tab">` 구조에서는 `<li>`의 리스트 시맨틱이 `tablist`와 `tab`의 소유 관계를 끊으므로, `<li role="presentation">` (또는 `role="none"`)으로 중간 `<li>` 시맨틱을 지워줘야 스크린리더가 "탭 1/3"을 정확히 셉니다!
7. **Placeholder를 Label 대용으로 사용**: `<input placeholder="이름">`은 입력 순간 사라지고 AccName 계산에서 불안정하며 대비도 낮아집니다. 시각적으로 숨겨야 한다면 `.sr-only` `<label>`을 반드시 연결하세요.
8. **중복 읽기 유발**: `<button aria-label="닫기">닫기</button>`이나 `<a href="/a" title="공지사항">공지사항</a>`처럼 동일 문구를 `title`에 또 적으면 스크린리더가 두 번 반복해서 읽습니다.

---

## 8. 스크린리더 동작 메커니즘: Browse Mode vs Focus Mode & CSS 트릭

개발자가 ARIA를 잘못 써서 스크린리더 사용자를 먹통으로 만드는 가장 흔한 원인은 **스크린리더의 두 가지 탐색 모드**를 모르기 때문입니다.

### 8.1 Browse Mode (가상 커서) vs Focus / Forms Mode

| 모드 | 작동 방식 (NVDA / JAWS) | 사용자 조작 단축키 |
| :--- | :--- | :--- |
| **Browse Mode (탐색 모드)** | 웹 문서를 읽을 때의 기본 모드. 스크린리더가 자체 가상 커서로 이동 | `H`(다음 헤딩), `K`(링크), `D`(랜드마크), `T`(테이블), `1~6`(제목 레벨) 단축키 작동 |
| **Focus / Forms Mode (초점 모드)** | `<input>`, `<textarea>`, `role="combobox"` 등 입력/복합 위젯 진입 시 자동 전환 | 키 입력이 스크린리더 단축키가 아니라 **웹 페이지의 JS 이벤트**로 직접 전달됨 |

> **치명적 안티패턴 — `role="application"` 남용**: 페이지 전체나 일반 영역에 `role="application"`을 선언하면 스크린리더가 Browse Mode를 완전히 꺼버립니다! 그 순간 시각장애인 사용자는 `H` 키로 헤딩 점프도 못 하고 `ArrowDown`으로 본문을 읽을 수도 없는 **먹통 상태**에 빠집니다. `role="application"`은 온라인 엑셀 시트나 피아노 건반처럼 100% 자체 키보드 바인딩을 구현한 극소수 앱 위젯에만 제한해야 합니다.

### 8.2 완벽한 `.sr-only` (시각적 숨김) CSS & CSS `content` 대체 텍스트

```css
/* 화면에서만 숨기고 접근성 트리에는 100% 보존하는 표준 클래스 */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
  border: 0;
}

/* CSS 가상 요소 장식 문자가 스크린리더에 읽히는 것을 방지 (CSS Content Level 3) */
.badge::before {
  content: "★" / ""; /* 슬래시 뒤 빈 문자열이 대체 텍스트 역할을 해 스크린리더 침묵! */
}
```
> **🎯 실전/시험 함정**: `display: none`이나 `visibility: hidden`은 화면뿐 아니라 **접근성 트리(Accessibility Tree)에서도 요소를 완전히 삭제**합니다. 따라서 스크린리더 전용 보조 설명을 숨길 때는 절대 `display: none`을 쓰지 말고 반드시 `.sr-only` 패턴을 사용해야 합니다. 반대로 모달이 열렸을 때 뒤쪽 배경 콘텐츠는 키보드와 스크린리더 모두에서 숨겨야 하므로 `<div id="app-root" inert>`를 사용합니다.

---

## 9. 동적 SPA(React/Next.js) 라우팅 & Live Region 고급 패턴

전통적인 다중 페이지 웹(MPA)에서는 링크를 클릭하면 브라우저가 새 문서를 로드하면서 스크린리더가 자동으로 페이지 제목(`<title>`)을 읽고 초점을 최상단으로 옮겨줍니다. 하지만 **SPA(Single Page Application)**에서는 URL만 바뀌고 전체 페이지 로드가 일어나지 않으므로, 별도 처리를 안 하면 스크린리더 사용자는 **"링크를 눌렀는데 아무 일도 안 일어난 줄 알고"** 멈춰 있게 됩니다.

### 9.1 SPA 페이지 전환 접근성 해결 2대 패턴 (`2.4.2` & `4.1.3`)

```jsx
// Pattern A: Route Announcer (Live Region으로 페이지 변경 알림) + H1 포커스 이동
function useAccessibleRouteFocus(pageTitle) {
  const headingRef = React.useRef(null);
  React.useEffect(() => {
    // 1. 문서 <title> 동적 갱신 (WCAG 2.4.2 Page Titled)
    document.title = `${pageTitle} | Askpapa`;
    // 2. 새 페이지의 <h1>으로 프로그램적 포커스 이동 (h1에 tabIndex={-1} 필요)
    if (headingRef.current) {
      headingRef.current.focus();
    }
  }, [pageTitle]);
  return headingRef;
}
```
- **`aria-live` 보조 속성 정밀 제어**:
  - **`aria-atomic="true"`**: Live Region 내부의 일부 텍스트(예: `"남은 시간: 30초"` 중 `"30"`)만 바뀌더라도 영역 전체 문장(`"남은 시간: 30초"`)을 처음부터 다 읽어주도록 강제합니다.
  - **`aria-relevant="additions text"`**: 노드가 추가되거나 텍스트가 바뀔 때만 읽고, 항목이 삭제(`removals`)될 때는 불필요하게 읽지 않도록 제어합니다(기본값이 `additions text`이며 `all`로 두면 삭제 알림까지 시끄럽게 낭독될 수 있음).
  - **`aria-busy="true"`**: 실시간 피드나 스켈레톤 영역이 아직 비동기 데이터를 불러오는 중일 때 `aria-busy="true"`를 걸어두면, 로딩이 끝나고 `false`로 바뀔 때까지 스크린리더가 미완성 중간 상태를 읽지 않고 대기합니다.

---

## 10. WAI-ARIA Roles 6대 분류 & HTML5 암묵적(Implicit) ARIA 매핑표

WAI-ARIA 1.2 명세의 모든 역할(Role)은 6가지 카테고리로 분류되며, 네이티브 HTML 요소는 이미 암묵적인 ARIA Role을 내장하고 있습니다.

### 10.1 WAI-ARIA Roles 6대 카테고리

| 카테고리 | 역할 설명 | 대표 Role 목록 | 주의사항 |
| :--- | :--- | :--- | :--- |
| **1. Landmark Roles** | 페이지 대분류 구역 탐색 (`D` 키 점프) | `banner`, `navigation`, `main`, `complementary`, `contentinfo`, `search`, `region` | `region`은 반드시 `aria-label`/`aria-labelledby`가 있어야 랜드마크로 노출됨 |
| **2. Widget Roles** | 사용자와 상호작용하는 UI 컨트롤 | `button`, `checkbox`, `combobox`, `slider`, `switch`, `tab`, `tabpanel`, `menu`, `tooltip` | 네이티브 HTML이 없는 복합 위젯에만 사용(제1원칙) |
| **3. Document Structure** | 문서의 정적 구조 및 의미 표현 | `article`, `heading`, `img`, `list`, `listitem`, `table`, `separator`, `none`/`presentation` | `presentation`과 `none`은 완전히 동의어(시맨틱 제거용) |
| **4. Live Region Roles** | 동적 업데이트 자동 음성 안내 | `status` (`polite`), `alert` (`assertive`), `log`, `marquee`, `timer` | `role="alert"`는 기본적으로 `aria-live="assertive"` + `aria-atomic="true"` 내장 |
| **5. Window Roles** | 별도 레이어 창 표현 | `dialog`, `alertdialog` | 네이티브 `<dialog>` 사용 시 `role="dialog"` 자동 매핑 |
| **6. Abstract Roles** | 스펙 내부 상속 추상 역할 (**사용 절대 금지!**) | `command`, `composite`, `input`, `roletype`, `widget`, `landmark` | HTML 코드에 직접 쓰면 접근성 오류 발생 |

### 10.2 네이티브 HTML5 ↔ 암묵적(Implicit) ARIA Role 매핑표 (시험 고빈도)

| HTML5 마크업 | 암묵적 ARIA Role | 함정 (암묵적 역할이 깨지는 조건!) |
| :--- | :--- | :--- |
| `<header>` (최상위 `body` 직속) | `banner` | `<article>` 또는 `<section>` 내부에 넣으면 `banner`가 아닌 일반 영역이 됨! |
| `<footer>` (최상위 `body` 직속) | `contentinfo` | `<article>` 또는 `<section>` 내부에 넣으면 `contentinfo` 역할 상실! |
| `<a href="/path">` | `link` | **`href` 속성을 빼고 `<a>`만 쓰면** `link`가 아닌 generic(`div`와 동일)이 되어 키보드 포커스 불가! |
| `<section aria-label="공지">` | `region` | `aria-label`이나 `aria-labelledby` 이름이 없으면 `region` 랜드마크로 인식 안 됨! |
| `<h1>` ~ `<h6>` | `heading` (`aria-level="1~6"`) | `<h2 role="presentation">`처럼 역할을 지우면 문서 개요에서 사라짐 |
| `<input type="checkbox">` | `checkbox` | `switch` 역할을 주려면 `<input type="checkbox" role="switch">`로 명시적 확장 가능 |
| `<dialog>` (`.showModal()`) | `dialog` (`aria-modal="true"`) | `.show()`(비모달)로 열면 `aria-modal="true"`가 적용되지 않음 |

> **실무 점검**: Chrome DevTools의 **Elements → Accessibility 패널**이나 Playwright의 `page.accessibility.snapshot()`을 실행하면, 브라우저가 DOM에서 실제로 계산해 낸 `role`, `name`, `states` 트리를 눈으로 직접 검증할 수 있습니다.

---

## 11. Accessible Name & Live Region 실무 디버깅 5단계 프로토콜

스크린리더가 버튼을 `"버튼"`이라고만 읽거나, 토스트 알림이 뜨는데도 조용히 침묵할 때 원인을 1분 만에 찾아내는 디버깅 체크리스트입니다.

| 장애 증상 | 1차 점검 대상 (DevTools Accessibility 탭) | 근본 원인 & 즉시 수정 방법 |
| :--- | :--- | :--- |
| **1. 아이콘 버튼이 `"버튼"`(이름 없음)으로 읽힘** | `Computed Properties > Name` 값이 비어 있음 | `<button>` 내부 `<svg>`만 있고 텍스트·`aria-label` 누락 → `<button aria-label="메뉴 닫기">` 추가 및 `<svg aria-hidden="true">` |
| **2. 화면 글자와 다른 이상한 이름을 읽음 (`2.5.3` 위반)** | `aria-labelledby` 또는 `aria-label`이 내부 텍스트를 덮어씀 | `aria-label`을 삭제해 내부 텍스트가 노출되게 하거나, 화면 글자를 포함하도록 수정 |
| **3. 토스트 메시지가 떴는데 NVDA/JAWS가 안 읽음** | `aria-live` 요소가 토스트 발생 순간 DOM에 새로 마운트됨 | 빈 `<div role="status" aria-live="polite"></div>`를 페이지 초기 로드 시 미리 마운트해 두고 텍스트만 업데이트 |
| **4. `<ul role="tablist">`에서 탭 개수를 `"1 / 1"`로 잘못 읽음** | 중간 `<li>` 요소가 `tablist`→`tab` 소유 관계를 가로막음 | `<li role="presentation">` (또는 `role="none"`) 추가하여 리스트 시맨틱 제거 |
| **5. `<label>`이 있는데도 입력창 이름이 `"편집창"`만 읽힘** | `<label for="...">`의 `for` 값과 `<input id="...">` 불일치 또는 중복 ID | `for`와 `id`를 1:1 고유 ID로 정확히 일치시키거나 `<label>이메일 <input ...></label>` 암묵적 래핑 병행 |
