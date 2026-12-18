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
