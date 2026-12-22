# Core Web Vitals · Modern CSS & Web Performance 종합 학습 가이드

> **Google Core Web Vitals(LCP · INP · CLS · TTFB)**, **브라우저 Critical Rendering Path & HTTP/3 · Speculation Rules**, **차세대 Modern CSS(`@layer` · Container Queries · `:has()` · `@scope` · `oklch()` · Popover · Anchor Positioning · View Transitions · Scroll-Driven Animations)**, 그리고 **런타임 메인 스레드 오프로딩(Web Workers · `scheduler.yield()`) · 메모리 누수 진단 · WCAG 2.2 접근성 · Strict CSP / Trusted Types 보안**까지 현대 프론트엔드 아키텍처 전 영역을 관통하는 심층 교재 및 **2,000문항 고난도 CBT**입니다.

<figure class="textbook-figure">
  <img src="images/01_cwv_crp_pipeline.svg" alt="Critical Rendering Path & Core Web Vitals (LCP · INP · CLS)" />
  <figcaption><strong>[그림 1]</strong> 네트워크(TTFB) → 파싱·렌더(LCP) → 레이아웃 안정(CLS) → 메인 스레드 응답성(INP/LoAF) 통합 웹 성능 파이프라인</figcaption>
</figure>

---

## 1. Core Web Vitals 2024–2026 표준 기준 & 아키텍처 맵

2024년 3월 Google이 **FID(First Input Delay)를 폐기하고 INP(Interaction to Next Paint)를 공식 Core Web Vitals로 승격**하면서, 프론트엔드 성능 최적화의 패러다임은 단순 초기 로딩(`onload`)에서 **페이지 체류 전 주기의 응답성, 시각적 안정성, 그리고 네이티브 브라우저 API 활용**으로 완전히 이동했습니다.

| 핵심 지표 | 양호 (Good) | 개선 필요 | 나쁨 (Poor) | 측정 대상 & 핵심 아키텍처 레버 |
| :--- | :---: | :---: | :---: | :--- |
| **LCP** (Largest Contentful Paint) | **<= 2.5초** | 2.5 ~ 4.0초 | > 4.0초 | 뷰포트 최대 이미지/텍스트 블록 렌더 시점 (`TTFB` + `fetchpriority="high"` + SSR + 103 Early Hints) |
| **INP** (Interaction to Next Paint) | **<= 200ms** | 200 ~ 500ms | > 500ms | 모든 클릭·탭·키 입력 → 다음 프레임 페인트까지 (`scheduler.yield()` · LoAF · `content-visibility: auto`) |
| **CLS** (Cumulative Layout Shift) | **<= 0.1** | 0.1 ~ 0.25 | > 0.25 | 예기치 않은 레이아웃 이동 (`width`/`height` 예약 · `size-adjust` · `transform` 전용 모션 · Bfcache) |
| **TTFB** (Time to First Byte, 보조) | **<= 800ms** | 800 ~ 1,800ms | > 1,800ms | 첫 바이트 수신 시간 (CDN Edge · SWR · Streaming SSR · 리다이렉트 제거) |

---

## 2. 본 포털 4대 도메인 학습 로드맵

### Domain 1: Core Web Vitals (LCP · INP · CLS · 측정) (30% · 600문항)
- **LCP 4대 하위 단계**: `TTFB` · `Resource Load Delay` · `Resource Load Time` · `Element Render Delay` 정밀 분해, `fetchpriority="high"` + HTML 발견성, **`loading="lazy"` 히어로 이미지 금지**, `<picture>` AVIF/WebP `srcset`/`sizes`, CSR vs Streaming SSR.
- **INP & LoAF**: Input Delay · Processing Duration · Presentation Delay 3구간 분해, Long Task(>50ms) 분할 **`scheduler.yield()`** vs `setTimeout(0)`, **Long Animation Frames (LoAF) API** 스크립트 귀속, `requestAnimationFrame` 페인트 분리.
- **CLS 제로화**: `width`/`height` + `aspect-ratio`, 동적 배너 `min-height`, 웹 폰트 **`font-display` + `size-adjust`**, Compositor(`transform`/`opacity`) 전용 애니메이션, **Session Window CLS & Bfcache(`pagehide`, no-store 금지)**.
- **측정 체계**: **CrUX Field Data(28일 p75)** vs **Lighthouse Lab Data(TBT 대리 지표)**, **Speculation Rules API(`prerender`/`prefetch`)**, **`web-vitals/attribution` + `sendBeacon`**.

### Domain 2: Critical Rendering Path, 네트워크 & 번들 최적화 (25% · 500문항)
- **CRP & Resource Hints**: DOM/CSSOM/Render Tree/Layout/Paint/Composite, `<script defer>` vs `async` vs `type="module"`, `preconnect`/`dns-prefetch`/`preload`/`prefetch`(`crossorigin` 이중 다운로드 함정), **103 Early Hints & Critical CSS**.
- **HTTP 캐싱 & 프로토콜**: `Cache-Control: max-age=31536000, immutable` vs `no-cache` vs `stale-while-revalidate`, **HTTP/2 Multiplexing vs HTTP/3 QUIC(0-RTT & TCP HoL 제거)**, **Brotli(Static 11 vs Dynamic 4) & Zstd**, CDN **`Vary`** 파편화 차단.
- **번들 & 하이드레이션**: `import()` 코드 스플리팅 & ESM Tree Shaking(`sideEffects: false`), **Barrel File(`index.ts`) 함정**, **Islands Architecture & Partial/Resumable Hydration(RSC)**, **Third-Party Facade Pattern**.
- **DOM & GPU 최적화**: **`content-visibility: auto` + `contain-intrinsic-size`**, **CSS Containment(`contain: layout paint`)**, **Virtual Scrolling**, `will-change` 메모리 폭발 주의 & **Forced Synchronous Layout(Layout Thrashing)** 제거.

### Domain 3: Modern CSS 아키텍처 & 네이티브 UI API (25% · 500문항)
- **현대 레이아웃**: **CSS Grid(`auto-fit` vs `auto-fill` + `min(300px, 100%)` + `subgrid`)**, **Container Queries(`@container`, `cqi`)**, Intrinsic Sizing(`clamp()` + `dvh`/`svh`), **CSS Logical Properties(`inline-size`/`margin-block`)**.
- **계단식 · 셀렉터 · 컬러**: **`@layer` Cascade Layers**(명시도 전쟁 종식 & Unlayered 우선순위), **`:has()` · `:is()` vs `:where()`(0-specificity)**, **Native CSS Nesting & `@scope` 도넛 스코핑**, **`oklch()` · `color-mix()` · `light-dark()` + `color-scheme`**.
- **Top Layer 네이티브 UI**: **`<dialog>.showModal()` vs `popover="auto/manual"`**, **CSS Anchor Positioning(`anchor-name`/`@position-try`)**, **`inert` · `field-sizing: content` · `<details name>`**, **`interpolate-size: allow-keywords` & `@starting-style`**.
- **차세대 모션**: **View Transitions API(`startViewTransition` & `@view-transition`)**, **Scroll-Driven Animations(`scroll()` & `view()`)**, **`prefers-reduced-motion: reduce`**, **`@property` 커스텀 속성 애니메이션**.

### Domain 4: 런타임 성능, 메모리 누수, 접근성 & 웹 보안 (20% · 400문항)
- **오프로딩 & 비동기**: **Web Workers + `Transferable` + `OffscreenCanvas`**, **IndexedDB vs `localStorage` 동기 블로킹**, **`AbortController`** Race Condition 및 리스너 일괄 정리, **WebAssembly & `SharedArrayBuffer`(COOP/COEP)**.
- **메모리 누수 & GC**: **Detached DOM Nodes**, Chrome DevTools **3-Snapshot 기법 & Retainers 트리**, **`WeakMap`/`WeakSet`** 자동 GC 캐시, 미해제 `setInterval`/Observer/Closure 스코프 누수.
- **접근성(a11y)**: 시맨틱 HTML(`<button>`/`<a>`) & First Rule of ARIA, **`aria-live="polite/assertive"` & 모달 포커스 복귀**, **WCAG 2.2(Target Size 24×24px · Focus Not Obscured · `:focus-visible`)**, 명도 대비 4.5:1 & **`forced-colors: active`**.
- **클라이언트 보안**: **Strict CSP(Nonce/Hash + `strict-dynamic`) & `Trusted Types`**, `DOMPurify` vs `textContent` vs `innerHTML`, **`__Host-` + `HttpOnly` + `SameSite=Lax/Strict`**, **Passkeys(WebAuthn) · SRI · `Permissions-Policy`**.

---

## 3. 실전 웹 성능 · 모던 CSS 아키텍처 황금률 6원칙

1. **초기 뷰포트(Above-the-fold) LCP 자원은 절대 `loading="lazy"`나 JS 렌더링 뒤에 숨기지 마라**: 초기 HTML `<img>` + `fetchpriority="high"` + SSR이 LCP Load/Render Delay를 0으로 줄입니다.
2. **메인 스레드가 50ms 넘게 막히면 즉시 양보하거나 워커로 옮겨라**: 긴 동기 JS 작업은 `await scheduler.yield()`로 분할하고, 순수 CPU 연산은 Web Worker로, 스크롤 애니메이션은 `animation-timeline: scroll()/view()` 컴포지터로 오프로드하세요.
3. **JS로 해결하던 UI(모달·툴팁·포지셔닝·아코디언·컨테이너 반응형)를 네이티브 HTML/CSS로 대체하라**: `<dialog>`/`popover`, CSS Anchor Positioning, `@container`, `:has()`, View Transitions는 번들 크기를 줄이면서 동시에 INP와 접근성을 높입니다.
4. **모든 성능 처방은 CrUX 75th Percentile(필드)과 Attribution으로 검증하라**: 개발자 맥북 Lighthouse 100점이 아니라 실제 저사양 모바일 유저의 LoAF·LCP 4단계 데이터를 기준으로 우선순위를 정하세요.
5. **Layout Thrashing(강제 동기 레이아웃)과 `no-store` Bfcache 파괴를 경계하라**: 루프 안 DOM 읽기/쓰기 교차와 `unload`/`no-store` 남용은 프론트엔드 성능을 조용히 무너뜨리는 2대 적입니다.
6. **보안과 접근성은 성능과 대립하지 않는다**: Strict CSP + Trusted Types, `__Host-` HttpOnly 쿠키, 시맨틱 HTML + `inert`는 코드 복잡도와 서드파티 XSS 리스크를 함께 제거합니다.

---

## 4. 공식 웹 표준 & 추천 학습 레퍼런스

| 영역 | 공식 표준 및 1차 문서 (Primary Sources) | 실전 직결 포인트 |
| :--- | :--- | :--- |
| **Core Web Vitals** | [web.dev Core Web Vitals & INP / LCP / CLS ↗](https://web.dev/explore/learn-core-web-vitals) | LCP 4구간 분해, `scheduler.yield()`, LoAF, Speculation Rules |
| **Modern CSS & UI** | [MDN CSS & Chrome for Developers CSS UI ↗](https://developer.chrome.com/docs/css-ui) | `@layer`, `@container`, `:has()`, Popover, Anchor, View Transitions |
| **메모리 · DevTools** | [Chrome DevTools Performance & Memory ↗](https://developer.chrome.com/docs/devtools/memory-problems) | 3-Snapshot Heap 비교, Detached DOM, LoAF 타임라인 |
| **접근성 · 웹 보안** | [W3C WCAG 2.2 & OWASP/MDN Strict CSP ↗](https://www.w3.org/TR/WCAG22/) | Target Size 24px, Focus Not Obscured, Trusted Types, WebAuthn |
