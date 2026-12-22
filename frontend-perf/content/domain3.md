# Domain 3: Modern CSS Architecture & Native UI APIs (25%)

> **핵심 목표**: JS 라이브러리와 `!important` 전쟁을 끝내는 현대 CSS의 4대 기둥을 마스터합니다. **CSS Grid(`auto-fit` vs `auto-fill` + `subgrid`) · Container Queries(`@container`, `cqi`) · `clamp()`/`dvh` · Logical Properties**, **`@layer` Cascade Layers · `:has()` · `:where()`/`:is()` · `@scope` · `oklch()`/`light-dark()`**, **Top Layer 네이티브 UI(`<dialog>` · `popover` · CSS Anchor Positioning · `inert` · `interpolate-size`)**, 그리고 **컴포지터 기반 View Transitions API & Scroll-Driven Animations(`scroll()`/`view()`)**까지 실전 코드로 완벽히 정복합니다.

<figure class="textbook-figure">
  <img src="images/02_modern_css_runtime_architecture.svg" alt="Modern CSS Native Architecture & Browser Thread Offloading" />
  <figcaption><strong>[그림 2]</strong> @layer · Container Queries · Top Layer(Popover/Anchor) · View Transitions 및 Web Workers / 보안 아키텍처</figcaption>
</figure>

---

## 1. 현대 레이아웃 (Grid · Subgrid · Container Queries · Logical Properties)

### 1.1 CSS Grid `auto-fit` vs `auto-fill` & `subgrid` 카드 정렬 정석

```css
/* 1) 미디어 쿼리 없는 내재적(Intrinsic) 반응형 그리드 + 모바일 오버플로우 방어 */
.product-grid {
  display: grid;
  /* ⚠️ min(280px, 100%) 가드 없으면 280px 미만 뷰포트에서 가로 스크롤 발생! */
  grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr));
  gap: 1.5rem;
}

/* 2) Subgrid: 카드별 제목 줄 수(1줄 vs 3줄)가 달라도 내부 3행(제목·설명·버튼)을 옆 카드와 완벽 정렬! */
.product-card {
  display: grid;
  grid-template-rows: subgrid;
  grid-row: span 3; /* 제목, 본문, 하단 CTA 버튼 3개 트랙을 부모 그리드에서 상속 */
  gap: 0.75rem;
}
```

* **`auto-fit` vs `auto-fill`의 결정적 차이**:
  - 트랙을 채울 만큼 충분한 아이템이 있을 때는 동일합니다. 하지만 4열이 들어갈 너비에 **아이템이 2개뿐일 때**, **`auto-fit`**은 빈 2개 트랙 너비를 `0`으로 접어 기존 2개 카드가 전체 가로를 50%/50% 채우게 확장하는 반면, **`auto-fill`**은 빈 2개 트랙 자리를 그대로 보존해 카드 2개가 왼쪽 절반(25%/25%)만 차지합니다.

### 1.2 Container Queries (`@container` · `cqi`) — 진정한 컴포넌트 기반 반응형

```css
/* 부모 컴포넌트 래퍼에 인라인 크기 컨테이너 선언 */
.card-slot {
  container-type: inline-size;
  container-name: card;
}

.promo-card {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  padding: clamp(0.75rem, 4cqi, 1.5rem); /* cqi = 컨테이너 너비의 1%! */
}

/* 뷰포트(@media)가 아니라 이 카드가 놓인 사이드바/메인 컨테이너 너비에 따라 전환! */
@container card (min-width: 440px) {
  .promo-card {
    flex-direction: row;
    align-items: center;
  }
}
```

* **`container-type: inline-size` vs `size`**: `size`를 쓰면 가로뿐 아니라 세로 높이까지 자식에 의존하지 않게 고정되므로 일반 흐름 레이아웃에서는 높이가 0으로 찌그러질 수 있습니다. 99%의 컴포넌트 반응형에는 반드시 **`inline-size`**를 사용하세요.
* **Style Queries & Scroll-State Queries**: 최신 CSS는 `@container style(--variant: featured)`처럼 커스텀 속성 값에 따른 조건부 스타일링 및 `@container scroll-state(stuck: top)`으로 Sticky 헤더가 상단에 붙었을 때만 그림자를 주는 기능까지 네이티브로 진화하고 있습니다.

### 1.3 Intrinsic Sizing (`clamp()` · `dvh`/`svh`) & CSS Logical Properties

| 기법 | 구형 레거시 방식 (함정) | 현대 표준 방식 & 이유 |
| :--- | :--- | :--- |
| **유동적 타이포그래피** | `@media` 4구간마다 폰트 크기 점프 또는 `font-size: 4vw` 단독 사용(줌 불가!) | `font-size: clamp(1.125rem, 1rem + 1.5vw, 2.25rem);` — **반드시 `rem + vw` 결합**으로 브라우저 200% 텍스트 확대 접근성(WCAG) 보존! |
| **모바일 풀스크린 높이** | `height: 100vh;` (모바일 브라우저 상단 주소창·하단 툴바에 의해 하단 버튼 잘림) | **`100dvh`**(동적 뷰포트 변화 추적) 또는 스크롤 시 덜컹거림 없는 **`100svh`**(툴바 열린 최소 안전 뷰포트) |
| **다국어/RTL 여백** | `margin-left: 1rem; border-right: 1px solid;` + `[dir="rtl"]` 수동 반전 CSS | **`margin-inline-start: 1rem; border-inline-end: 1px solid;`** (`inline-size`, `block-size`, `padding-block`, `inset-inline`) |

---

## 2. `@layer` Cascade Layers · 모던 셀렉터 & 차세대 컬러 시스템

### 2.1 `@layer` Cascade Layers — 명시도(Specificity) 전쟁의 종식

과거에는 서드파티 위젯이나 BEM `.header .nav .btn.active`의 높은 명시도 때문에 유틸리티 클래스 `.mt-4`가 먹히지 않아 `!important` 지옥에 빠졌습니다. **`@layer`는 셀렉터의 명시도 점수보다 계층(Layer) 순서를 최우선으로 평가**합니다!

```css
/* 파일 최상단에서 계층 우선순위를 단 한 번 선언 (뒤에 올수록 우선순위 높음!) */
@layer reset, tokens, base, thirdparty, components, utilities;

@layer components {
  /* 명시도 (0, 2, 1) — 꽤 높음! */
  #main-app .card > .btn-primary {
    padding: 1rem;
    background: var(--brand-500);
  }
}

@layer utilities {
  /* 명시도는 (0, 1, 0)으로 낮지만 utilities 레이어가 components보다 뒤에 선언되어 항상 승리! */
  .p-2 {
    padding: 0.5rem;
  }
}
```

> **🎯 `@layer` 2대 시험 함정 (반드시 숙지!)**:
> 1. **Unlayered CSS 최우선 규칙**: 어떤 `@layer`에도 속하지 않은 일반 CSS 규칙은 **모든 `@layer` 내부 규칙보다 항상 우선**합니다! (따라서 기존 프로젝트에 `@layer`를 부분 도입할 때 Unlayered 유틸리티가 의도치 않게 모든 레이어를 덮어쓸 수 있음.)
> 2. **`!important` 역순 규칙**: 일반 선언은 뒤쪽 레이어(`utilities`)가 이기지만, **`!important`가 붙은 선언은 정반대로 앞쪽 레이어(`reset`)가 뒤쪽 레이어(`utilities`)를 이깁니다!** 이는 기본 리셋이나 보안 가드레일이 절대 덮어쓰이지 않도록 보호하려는 CSS 스펙의 의도적 설계입니다.

### 2.2 `:has()` · `:is()` vs `:where()` & `@scope` 도넛 스코핑

| 셀렉터 / 규칙 | 핵심 기능 | 명시도 (Specificity) 특성 | 실전 활용 및 주의점 |
| :--- | :--- | :--- | :--- |
| **`:has(...)`** ("부모 선택자") | 자식·후손·형제 존재 여부에 따라 부모/선행 요소 선택 | 인자 내 최고 명시도 | `form:has(:invalid) button[type="submit"] { opacity: 0.5; }` / `.card:has(> img) { ... }` (JS 상태 클래스 불필요!) |
| **`:where(...)`** | 목록 중 매칭되는 요소 선택 (리셋·라이브러리 기본값용) | **항상 `0` (0, 0, 0)!** | `:where(h1, h2, h3) { margin-block: 0; }` → 단일 태그 `h1`로도 즉시 덮어쓰기 가능 |
| **`:is(...)`** | 목록 축약 선택 (`:matches` 표준화) | **목록 중 가장 높은 명시도** 채택 | `:is(header, .hero) a` → 명시도가 `(0, 1, 1)`로 올라가므로 리셋용에는 사용 주의! |
| **`@scope (.root) to (.boundary)`** | **도넛 스코핑**: `.root` 내부에만 적용하되 `.boundary` 하위 슬롯에서는 차단 | 근접성(Proximity) 우선 평가 | `@scope (.card) to (.card-content) { a { color: navy; } }` → 중첩 위젯 오염 원천 차단! |

### 2.3 `oklch()` · `color-mix()` & `light-dark()` 단일 토큰 다크 모드

전통적인 `hsl(50, 100%, 50%)`(노랑)과 `hsl(240, 100%, 50%)`(파랑)은 수치상 명도 `L`이 둘 다 50%지만 인간 눈에는 노랑이 3배 이상 밝게 보여 접근성 대비(Contrast) 계산이 망가집니다.

```css
:root {
  /* 시스템 설정과 사용자 토글 지원 */
  color-scheme: light dark;

  /* 1) 지각 균일(Perceptually Uniform) 색 공간 oklch(Lightness Chroma Hue) */
  --brand: oklch(55% 0.22 275);
  /* 2) color-mix로 호버/비활성 변형을 런타임 CSS에서 자동 생성 */
  --brand-hover: color-mix(in oklch, var(--brand) 85%, black);
  --brand-tint: color-mix(in oklch, var(--brand) 12%, transparent);

  /* 3) light-dark(): 중복 @media (prefers-color-scheme: dark) 블록 없이 1줄로 다크 모드 토큰 정의! */
  --surface-bg: light-dark(#ffffff, #0f172a);
  --text-main: light-dark(#0f172a, #f8fafc);
}

/* 사용자가 수동으로 다크 모드 버튼을 누르면 color-scheme만 변경하면 모든 light-dark()가 즉시 전환! */
:root[data-theme="dark"] { color-scheme: dark; }
:root[data-theme="light"] { color-scheme: light; }
```

---

## 3. Top Layer 네이티브 UI API (Dialog · Popover · Anchor Positioning)

더 이상 드롭다운이나 툴팁이 부모 카드의 `overflow: hidden`에 잘리거나, 모달끼리 `z-index: 999999` 경쟁을 벌이거나, Popper.js/Floating UI 번들을 추가할 필요가 없습니다. 브라우저의 **Top Layer**가 모든 DOM 트리 쌓임 맥락(Stacking Context) 위에 독립적으로 그려줍니다!

### 3.1 `<dialog>.showModal()` vs Popover API (`popover="auto"` / `"manual"`)

| 비교 기준 | `<dialog>.showModal()` (모달) | `popover="auto"` (비모달 자동 닫힘) | `popover="manual"` (수동 토스트/배지) |
| :--- | :--- | :--- | :--- |
| **Top Layer & `::backdrop`** | **지원** (단, `.show()`는 Top Layer 미진입!) | **지원** | 지원 |
| **배경 페이지 상호작용** | **차단 (`inert`)** — 모달 닫기 전 뒤쪽 클릭/Tab 불가 | **허용** — 뒤쪽 요소 바로 클릭 가능 | **허용** |
| **Light Dismiss (바깥 클릭 / ESC)** | ESC만 닫힘 (바깥 클릭 닫힘은 JS/closedby 처리) | **HTML 기본 자동 지원!** (선언적 `popovertarget`으로 JS 0줄) | 지원 안 함 (명시적 버튼/타이머로만 닫힘) |
| **최적 UI 패턴** | 결제 확인, 삭제 경고, 로그인 모달 | **드롭다운 메뉴, 툴팁, 콤보박스, 날짜 선택기** | **알림 토스트(Snackbar), 지속 상태 배너** |

### 3.2 CSS Anchor Positioning (`anchor()` · `@position-try`) + `inert` + `interpolate-size`

```html
<button id="menu-btn" popovertarget="action-menu" style="anchor-name: --menu-anchor;">
  옵션 열기 ▾
</button>

<div id="action-menu" popover="auto" class="floating-menu">
  <button type="button">복제하기</button>
  <button type="button">삭제하기</button>
</div>
```

```css
/* 1) JS 위치 계산 0줄로 앵커 아래에 정렬 + 화면 끝 충돌 시 자동 상단 반전! */
.floating-menu {
  position: fixed;
  position-anchor: --menu-anchor;
  inset: auto;
  top: anchor(bottom);
  left: anchor(left);
  margin-top: 6px;
  position-try-fallbacks: flip-block, flip-inline; /* 하단 공간 부족 시 위로 자동 뒤집기! */

  /* 2) display: none ↔ block 등장/퇴장 부드러운 네이티브 애니메이션 (@starting-style) */
  opacity: 0;
  transform: translateY(-6px);
  transition: opacity 0.18s ease, transform 0.18s ease,
              display 0.18s allow-discrete, overlay 0.18s allow-discrete;
}

.floating-menu:popover-open {
  opacity: 1;
  transform: translateY(0);
}

@starting-style {
  .floating-menu:popover-open {
    opacity: 0;
    transform: translateY(-6px);
  }
}

/* 3) height: 0 ↔ auto 아코디언 애니메이션을 JS scrollHeight 측정 없이 허용! */
:root { interpolate-size: allow-keywords; }
```

* **`inert` 속성**: 사이드 드로어(Non-dialog)가 열려 있는 동안 메인 페이지 `<main inert>`를 지정하면, 배경 안의 모든 링크·버튼 클릭, 키보드 `Tab` 진입, 스크린리더 탐색이 HTML 속성 1개로 완벽히 잠깁니다!
* **`field-sizing: content`** & **`<details name="faq">`**: `<textarea>`가 입력 글자 수에 맞춰 자동으로 세로/가로 확장되며, `<details>`에 동일한 `name` 속성을 주면 JS 없이 하나를 열 때 다른 항목이 자동으로 닫히는 배타적 아코디언이 동작합니다.

---

## 4. View Transitions API & Scroll-Driven Animations

### 4.1 View Transitions API — Same-Document (SPA) & Cross-Document (MPA)

1. **Same-Document (`document.startViewTransition`)**:
   ```javascript
   async function switchCategory(filter) {
     if (!document.startViewTransition) {
       renderCards(filter);
       return;
     }
     document.startViewTransition(() => {
       renderCards(filter); // DOM 변경 전/후를 브라우저가 스크린샷 찍어 부드럽게 모핑!
     });
   }
   ```
2. **Cross-Document (MPA 페이지 이동 간 앱 같은 전환)**:
   - 두 HTML 페이지(동일 오리진)의 CSS에 `@view-transition { navigation: auto; }`를 선언하고, 목록 썸네일과 상세 히어로 이미지에 동일한 `view-transition-name: hero-product-42;`를 지정하면 MPA 이동에서도 사진이 날아가며 확대되는 네이티브 전환이 일어납니다!
   - **치명적 함정**: 한 화면 안에 동시에 보이는 두 요소가 같은 `view-transition-name`을 가지면 View Transition 전체가 즉시 취소(Skip)됩니다.

### 4.2 Scroll-Driven Animations (`scroll()` · `view()`) & `@property`

기존에는 스크롤 읽기 진행 바나 패럴랙스를 구현하려고 `window.addEventListener('scroll', ...)`로 메인 스레드를 괴롭혔지만, **CSS Scroll-Driven Animations는 GPU 컴포지터 스레드에서 직접 실행**되므로 메인 스레드 JS가 바빠도 **완벽한 60/120fps**를 유지합니다!

```css
/* 1) 페이지 상단 읽기 진행 바: scroll() 타임라인 (JS 0줄!) */
.reading-progress {
  position: fixed;
  inset: 0 0 auto 0;
  height: 4px;
  transform-origin: 0 50%;
  background: var(--brand);
  animation: scaleProgress linear both;
  animation-timeline: scroll(root block);
}
@keyframes scaleProgress {
  from { transform: scaleX(0); }
  to   { transform: scaleX(1); }
}

/* 2) 요소가 뷰포트에 들어올 때 페이드+슬라이드 인: view() 타임라인 */
@media (prefers-reduced-motion: no-preference) {
  .reveal-card {
    animation: fadeUp linear both;
    animation-timeline: view();
    animation-range: entry 0% cover 35%;
  }
}

/* 3) @property: 일반 CSS 변수로 못 하던 그라데이션 각도 애니메이션 가능! */
@property --glow-angle {
  syntax: '<angle>';
  inherits: false;
  initial-value: 0deg;
}
```

> **🎯 실전/시험 함정 (`overflow: hidden` vs `overflow: clip` & `prefers-reduced-motion`)**:
> 1. 조상 컨테이너에 `overflow: hidden`을 쓰면 `position: sticky`와 Scroll-Driven 타임라인이 깨질 수 있으므로, 스크롤 컨테이너를 새로 만들지 않고 넘침만 잘라내는 **`overflow: clip`**을 사용해야 합니다.
> 2. 화려한 View Transition 및 Scroll-Driven 패럴랙스는 전정기관 어지럼증을 유발할 수 있으므로 반드시 **`@media (prefers-reduced-motion: no-preference)`**로 감싸 접근성 안전을 보장하세요.

---

## 5. Domain 3 실전 시험 함정 요약 6선

1. **CSS `@layer utilities`에 `.mt-0 { margin-top: 0; }`을 넣었는데도 `@layer components` 밖(Unlayered)에 있던 `h2 { margin-top: 2rem; }`을 이기지 못한다** → **Unlayered CSS는 모든 `@layer`보다 항상 우선**하므로 레거시 스타일도 `@layer legacy { ... }`로 감싸야 합니다.
2. **레이어 순서가 `@layer reset, base, utilities;`일 때, `reset` 안의 `* { box-sizing: border-box !important; }`와 `utilities` 안의 `.content-box { box-sizing: content-box !important; }` 중 무엇이 이기는가?** → **`!important` 선언에서는 앞쪽 레이어(`reset`)가 뒤쪽 레이어(`utilities`)를 역전해 이깁니다!**
3. **유동적 폰트 크기를 위해 `font-size: clamp(16px, 4vw, 32px)`를 썼는데 브라우저 텍스트 크기 200% 확대 테스트(WCAG)에서 글자가 전혀 안 커진다** → 최소/최대값과 선호값에 **`rem` 기반(`clamp(1rem, 0.75rem + 2vw, 2rem)`)**을 써야 사용자 기본 폰트 줌 설정을 존중합니다.
4. **드롭다운 메뉴에 `<dialog>.showModal()`을 사용했더니 메뉴가 열린 상태에서 사용자가 페이지의 다른 메뉴나 검색창을 한 번에 클릭할 수 없다** → 비모달(Non-modal) Light Dismiss UI에는 `showModal()`이 아니라 **`popover="auto"`**를 사용해야 합니다.
5. **MPA 목록 페이지의 10개 카드에 일괄로 `view-transition-name: product-img;`를 주었더니 페이지 전환 애니메이션이 아예 작동하지 않는다** → `view-transition-name`은 뷰포트 내 요소마다 **반드시 고유한 이름**이어야 하므로 `product-img-1`, `product-img-2`처럼 고유 ID를 부여(또는 클릭된 카드 1개에만 동적 부여)해야 합니다.
6. **조상 요소에 `overflow: hidden`을 적용했더니 내부 `position: sticky` 헤더와 `animation-timeline: view()`가 작동하지 않는다** → 스크롤 컨테이너 생성을 피하고 시각적 클리핑만 수행하는 **`overflow: clip`**으로 교체하세요.


---

## 6. 심화 실전 Lab: 모던 CSS 실전 컴포넌트 3선 (Zero-JS UI & 반응형 시스템)

실무 프로덕션에서 수백 줄의 JavaScript와 서드파티 라이브러리를 완전히 제거하고 성능·접근성·유지보수성을 동시에 끌어올리는 모던 CSS 패턴입니다.

### 6.1 `:has()` + CSS Grid 기반 제로-JS 인터랙티브 필터 & 빈 상태 처리

```css
/* 장바구니/필터 리스트에 아이템이 1개도 남아있지 않을 때 JS 없이 빈 상태 배너 자동 표시! */
.item-list:not(:has(.item-card:not([hidden]))) + .empty-state {
  display: grid;
}
.empty-state { display: none; }

/* 체크박스가 선택된 카드 전체 강조 (:has(:checked)) */
.plan-card:has(input[type="radio"]:checked) {
  border-color: var(--brand);
  background: color-mix(in oklch, var(--brand) 8%, var(--surface-bg));
  box-shadow: 0 0 0 2px var(--brand);
}

/* 수량 입력창 오류 시 부모 폼 그룹 라벨 색상과 Submit 버튼 동시 제어 */
.field-group:has(:user-invalid) label {
  color: oklch(55% 0.22 25);
}
```
* **`:user-invalid` vs `:invalid` 차이 (UX 핵심)**: 일반 `:invalid`는 사용자가 아직 폼에 아무 글자도 치지 않은 초기 페이지 로드 직후부터 `required` 필드를 빨간 테두리로 표시해 짜증을 유발합니다. 최신 **`:user-invalid`**는 사용자가 실제로 값을 입력하거나 포커스를 떠난(Blur) 이후에만 유효성 오류 스타일을 적용해 JS `touched` 상태 변수를 없애줍니다!

### 6.2 `popover` + `anchor-name` + `@position-try` 커스텀 툴팁 100% CSS 구현

```css
/* 앵커 기반 툴팁: 뷰포트 상하좌우 어느 모서리에 있어도 잘리지 않고 자동 뒤집힘 */
.tooltip-target {
  anchor-name: --tip-trigger;
}

.tooltip-bubble[popover] {
  position: fixed;
  position-anchor: --tip-trigger;
  inset: auto;
  bottom: calc(anchor(top) + 8px);
  left: anchor(center);
  translate: -50% 0;
  /* 상단 공간이 부족하면 아래로, 좌우가 좁으면 반대쪽으로 자동 폴백 */
  position-try-fallbacks: flip-block, flip-inline;
  margin: 0;
}
```

### 6.3 Modern CSS 브라우저 호환성 & `@supports` 점진적 향상(Progressive Enhancement)

* 최신 CSS(`anchor-name`, `interpolate-size`, `animation-timeline: view()`)를 도입할 때 구형 브라우저에서 레이아웃 자체가 깨지지 않도록 **점진적 향상(Progressive Enhancement)**을 적용하세요:
  1. **기본 레이아웃(100% 필수)**: Grid, Flexbox, `@layer`, `:has()`, `@container`, `popover`, `<dialog>`는 모든 모던 브라우저(Baseline Widely Available)에서 지원됩니다.
  2. **향상 레이어(`@supports`)**:
     ```css
     @supports (animation-timeline: view()) {
       @media (prefers-reduced-motion: no-preference) {
         .hero-card { animation: reveal linear both; animation-timeline: view(); }
       }
     }
     ```
     처럼 지원 브라우저에서는 120fps 컴포지터 애니메이션이 동작하고, 미지원 브라우저에서도 정적 콘텐츠가 100% 정상 표시되도록 설계하는 것이 시니어 프론트엔드 아키텍트의 정석입니다.


### 6.4 Modern CSS 디자인 토큰 & 유동 간격 시스템 실전 템플릿

```css
@layer tokens {
  :root {
    color-scheme: light dark;
    /* 지각 균일 oklch 팔레트 + color-mix 파생 */
    --brand: oklch(54% 0.23 275);
    --brand-subtle: color-mix(in oklch, var(--brand) 14%, transparent);
    --surface: light-dark(oklch(99% 0.005 260), oklch(17% 0.02 260));
    --ink: light-dark(oklch(20% 0.02 260), oklch(95% 0.01 260));

    /* 접근성 줌 호환 유동 타이포그래피 & 여백 */
    --text-h1: clamp(1.75rem, 1.2rem + 2.5vw, 3rem);
    --space-section: clamp(2rem, 1rem + 4cqi, 5rem);
  }
}
```
* **디자인 시스템 결합 이점**: `@layer tokens` 아래에 `oklch()` + `light-dark()` + `rem/vw clamp()`를 묶어두면 다크 모드·고대비·모바일 반응형이 별도 JS 테마 런타임(`styled-components` 등 CSS-in-JS 런타임 오버헤드 0KB!) 없이 브라우저 네이티브로 동작합니다.
