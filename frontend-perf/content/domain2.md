# Domain 2: Critical Rendering Path, Network, Caching & Bundle Optimization (25%)

> **핵심 목표**: 브라우저가 HTML 바이트를 픽셀로 바꾸는 **Critical Rendering Path(DOM · CSSOM · Render Tree · Layout · Paint · Composite)**, `<script defer/async/module>` 및 **Resource Hints(`preconnect` · `preload` · `prefetch` · 103 Early Hints)**, **HTTP/2 vs HTTP/3(QUIC)** 및 **`Cache-Control: immutable` / `SWR` / `Vary` 헤더**, **ESM Tree Shaking & Barrel File 제거 · Islands/RSC 하이드레이션 · Third-Party Facade**, 그리고 **`content-visibility: auto` · CSS Containment · Virtualization · Layout Thrashing 제거**까지 네트워크부터 렌더링 엔진 끝단까지 완벽히 마스터합니다.

---

## 1. Critical Rendering Path (CRP) & Resource Hints

### 1.1 브라우저 렌더링 파이프라인과 블로킹 규칙

```
HTML Bytes ─▶ [HTML Parser] ─▶ DOM ──┐
                                      ├──▶ Render Tree ──▶ Layout (Reflow) ──▶ Paint ──▶ Composite
CSS Bytes  ─▶ [CSS Parser]  ─▶ CSSOM ─┘
                ▲
                └── ⚠️ CSS는 Render-blocking일 뿐만 아니라 뒤따르는 인라인 <script> 실행까지 막는 Script-blocking!
```

* **왜 CSS가 JS 실행까지 막을까?**: 인라인 스크립트가 `getComputedStyle(el).color`나 `el.offsetHeight`를 물을 수 있으므로, 브라우저는 `<head>`에 선언된 모든 `<link rel="stylesheet">`의 CSSOM 구축이 끝날 때까지 뒤에 오는 스크립트 실행을 일시 중지합니다.
* **해결 원칙**:
  1. 초기 뷰포트에 꼭 필요한 최소 스타일(**Critical CSS**)만 `<style>`로 인라인하거나 극소화하고, 나머지 하단/모달/인쇄용 CSS는 분리합니다.
  2. 모든 앱 JS는 파서를 멈추지 않도록 `<script defer>` 또는 `<script type="module">`로 로드합니다.

### 1.2 `<script>` 로딩 전략 4가지 비교

| 속성 | HTML 파싱과 병렬 다운로드 | 파싱 중단 여부 | 실행 시점 | 선언 순서 보장 | 최적 용도 |
| :--- | :---: | :---: | :--- | :---: | :--- |
| **일반 `<script>`** | X (즉시 파싱 멈춤) | **파싱 중단** | 즉시 | O | 레거시 동기 스크립트 (현대 웹에서 `<head>` 사용 금지) |
| **`<script defer>`** | **O** | 비차단 | HTML 파싱 완료 직후 (`DOMContentLoaded` 직전) | **O (선언 순서대로)** | **의존성 있는 앱 메인 번들 및 라이브러리** |
| **`<script async>`** | **O** | 다운로드 완료 순간 **파싱 중단하고 실행** | 네트워크 도착 즉시 (비결정적) | **X (먼저 온 것 먼저)** | 타 스크립트/DOM과 완전히 무관한 독립 위젯/광고 비콘 |
| **`<script type="module">`** | **O** | 비차단 (**기본이 `defer`**; `async` 병기 시 즉시) | HTML 파싱 완료 직후 | **O** | ES Module 기반 모던 앱 (내부 `import` 워터폴 주의 → 번들링/modulepreload 권장) |

### 1.3 4대 Resource Hints 정밀 사용법 & `crossorigin` 이중 다운로드 함정

| 힌트 | 수행 작업 | 우선순위 | 핵심 주의사항 및 시험 함정 |
| :--- | :--- | :---: | :--- |
| **`preconnect`** | 핵심 외부 도메인(폰트·API CDN)의 **DNS + TCP + TLS 핸드셰이크** 사전 연결 | 높음 | **최대 4~6개 이하**로 제한! CORS 자원(폰트/fetch)이면 **`crossorigin` 속성 일치** 필수 |
| **`dns-prefetch`** | DNS 조회만 사전 실행 | 낮음 | 연결 비용이 싼 보조 도메인용 (`preconnect` 미지원 구형 폴백 겸용) |
| **`preload`** | **현재 페이지**에서 곧 쓰이지만 CSS/JS 속에 숨어 늦게 발견되는 핵심 자원 강제 선로드 | **매우 높음** | `as="font"`/`as="image"` 필수! **폰트 `preload`에 `crossorigin` 누락 시 2번 중복 다운로드 발생!** |
| **`prefetch`** | **다음 내비게이션**에서 쓸 가능성이 있는 자원을 브라우저 유휴 시간에 저우선 캐시 | 매우 낮음 | 현재 페이지 LCP/JS 대역폭을 빼앗지 않음 (MPA 페이지 사전 로드는 **Speculation Rules**가 더 강력) |

> **🎯 폰트 `preload` 이중 다운로드 함정 (시험 단골)**: CSS `@font-face` 요청은 CORS 익명 모드(`anonymous`)로 전송됩니다. 따라서 `<link rel="preload" href="/font.woff2" as="font" type="font/woff2">`에 **`crossorigin` 속성을 빠뜨리면** 브라우저는 일반 자격증명 요청과 익명 CORS 요청을 서로 다른 리소스로 취급해 동일한 `.woff2` 파일을 두 번 다운로드하고 콘솔 경고를 띄웁니다! 반드시 **`crossorigin`을 명시**하세요.

---

## 2. HTTP 캐싱 · CDN · HTTP/2 vs HTTP/3 & 압축 전략

### 2.1 현대 HTTP 캐싱 전략 매트릭스

| 리소스 유형 | 권장 `Cache-Control` 헤더 | 동작 원리 및 이유 | 절대 금지 함정 |
| :--- | :--- | :--- | :--- |
| **해시된 정적 자산** (`app.8f3a1.js`, `main.c29e.css`) | `public, max-age=31536000, immutable` | 파일 내용이 바뀌면 파일명 해시가 바뀌므로 1년간 재방문/새로고침 시에도 **304 확인 요청조차 생략** | 해시 없는 `app.js`에 `immutable`을 걸면 배포 후에도 사용자가 1년간 구버전 실행 |
| **HTML 진입 문서** (`index.html`) | `no-cache` (+ `ETag`) | 브라우저는 저장하되 **매번 서버에 가벼운 304 ETag 재검증**을 물어 최신 번들 해시 즉시 반영 | **`no-store`를 쓰면 Bfcache가 파괴됨!** (민감 금융 정보 외엔 `no-cache` 사용) |
| **준정적 API / SSR 페이지** | `public, max-age=0, s-maxage=60, stale-while-revalidate=86400` | CDN이 60초간 신선 응답 제공 후, 24시간 내에는 **만료된 캐시를 0ms로 즉시 주면서 백그라운드 비동기 갱신** | 사용자 개인화(`Authorization`/`Cookie` 의존) 응답에 `public` + `s-maxage` 설정 시 **타인 개인정보 캐시 유출 사고!** |

### 2.2 HTTP/2 vs HTTP/3 (QUIC) & 레거시 안티패턴 폐기

1. **HTTP/2 (TCP 기반)**:
   - 단일 TCP 연결 위에서 수십 개 요청/응답을 **멀티플렉싱(Multiplexing)**하고 헤더를 **HPACK**으로 압축합니다.
   - **도메인 샤딩(Domain Sharding) 폐기**: HTTP/1.1 시절 브라우저의 도메인당 6개 연결 제한을 피하려고 `static1.`, `static2.`로 쪼개던 기법은 HTTP/2에서 TCP/TLS 핸드셰이크만 늘리고 **Connection Coalescing**(동일 IP+와일드카드 인증서 소켓 공유)과 HPACK 압축을 깨뜨리는 최악의 안티패턴입니다!
   - **한계 (TCP HoL Blocking)**: 커널 TCP 계층에서는 모든 HTTP/2 스트림이 단일 바이트 스트림으로 흐르므로, 패킷 단 1개만 유실되어도 재전송될 때까지 **모든 이미지·JS 스트림이 일시 정지**합니다.
2. **HTTP/3 (UDP 기반 QUIC)**:
   - 전송 계층을 TCP에서 **UDP 위 QUIC**으로 옮겨 **스트림별 독립 손실 복구**를 구현함으로써 TCP Head-of-Line 블로킹을 완전히 제거합니다.
   - TLS 1.3을 내장해 첫 연결 왕복을 줄이고 재방문 시 **0-RTT 연결** 및 모바일 Wi-Fi ↔ 5G 전환 시 IP가 바뀌어도 연결이 유지되는 **Connection Migration**을 제공합니다.

### 2.3 Brotli (`br`) · Zstd 압축 & `Vary` 캐시 파편화 방지

* **정적 빌드 파일 (JS/CSS/SVG/JSON)**: 빌드 파이프라인에서 **Brotli Level 11**로 사전 압축(`.br`)해 서빙하면 Gzip 대비 **15~25% 작은 전송 크기**를 추가 서버 CPU 부담 없이 얻습니다.
* **동적 SSR HTML**: 요청마다 실시간 압축할 때 Brotli Level 11을 쓰면 CPU 연산에 수백 ms가 걸려 TTFB가 망가집니다. 동적 응답은 **Brotli Level 4~5** 또는 초고속 압축/해제 비율을 가진 **Zstandard (`zstd`)**를 사용하세요.
* **CDN `Vary` 헤더 함정**: 응답 헤더에 `Vary: User-Agent`나 `Vary: Cookie`를 넣으면 사용자/디바이스 조합마다 CDN 캐시 키가 수만 개로 쪼개져 캐시 적중률(Hit Ratio)이 바닥납니다. CDN 캐싱 객체에는 사실상 **`Vary: Accept-Encoding`** 정도만 허용해야 합니다.

---

## 3. JavaScript 번들 · 코드 스플리팅 & 하이드레이션

### 3.1 Tree Shaking 실패 원인 & Barrel File (`index.ts`) 함정

```javascript
// ❌ 안티패턴 1: CommonJS require는 정적 분석 불가로 Tree Shaking 실패!
const _ = require('lodash'); // 전체 70KB+ 번들 포함

// ❌ 안티패턴 2: 거대 Barrel File (src/components/index.ts)
// export * from './Button'; export * from './HeavyDataGrid'; export * from './Chart3D'; ...
import { Button } from '@/components';
// -> 단 1개 Button만 썼는데 번들러/테스트 러너가 200개 모듈 그래프를 전부 스캔·평가할 수 있음!

// ✅ 정석: ESM(import/export) + package.json "sideEffects": false + 직접 경로/Exports Map import
import Button from '@/components/Button';
import debounce from 'lodash-es/debounce';
```

* **Route-based Code Splitting (`import()`)**:
  - 초기 페이지에 당장 보이지 않는 관리자 대시보드, PDF 뷰어, 무거운 차트 라이브러리(ECharts/Three.js)는 `const Chart = lazy(() => import('./Chart'))` 동적 임포트로 분리해 초기 번들 파싱/컴파일 시간을 절반 이하로 줄입니다.
  - 단, 너무 많은 1KB짜리 마이크로 청크로 쪼개면 페이지 이동 시 연쇄 네트워크 왕복(Waterfall)이 발생하므로 적절한 논리 단위 청크 병합과 `<link rel="modulepreload">`를 조화시켜야 합니다.

### 3.2 Islands Architecture · React Server Components(RSC) & Resumability

전통적인 Monolithic SSR은 서버가 HTML을 빨리 보내더라도, 클라이언트에서 **전체 페이지 DOM에 해당하는 거대 JS 번들을 내려받아 다시 실행하고 이벤트 리스너를 붙이는 Hydration(하이드레이션) 과정** 동안 메인 스레드가 얼어붙어 심각한 INP/TBT 스파이크(Uncanny Valley 현상)를 겪습니다.

| 아키텍처 | 동작 원리 | 클라이언트 전송 JS 크기 | 최적 적용 사례 |
| :--- | :--- | :---: | :--- |
| **Monolithic CSR / SSR** | 페이지 전체 컴포넌트 트리를 클라이언트에서 재실행·하이드레이션 | 큼 (전체 앱 + 라이브러리) | 고도로 동적인 대시보드·협업 캔버스 앱 |
| **Islands Architecture (Astro 등)** | 정적 HTML 바다 위에 인터랙티브 위젯('섬')만 `client:visible`/`client:idle`로 선택 하이드레이션 | **매우 작음** (상호작용 섬만) | 이커머스 상품 상세, 미디어, 문서/마케팅 사이트 |
| **React Server Components (RSC)** | 서버 전용 컴포넌트(마크다운 파서, DB 포맷터 등)를 서버에서만 실행하고 **JS 코드를 번들에서 0KB 제거** | 작음 (Client Component만) | Next.js 등 풀스택 React 앱의 번들 다이어트 |
| **Resumability (Qwik 등)** | 상태와 이벤트 핸들러 경계를 HTML 속성에 직렬화해 초기 하이드레이션 자체를 건너뛰고 클릭 시점에만 해당 핸들러 청크 로드 | **초소형 (O(1) 초기 실행)** | 대규모 엔터프라이즈 이커머스의 모바일 INP 극대화 |

### 3.3 Third-Party Script Facade Pattern & Partytown

유튜브 플레이어 iframe, Google Maps, 인터콤/젠데스크 채팅 위젯은 초기 로드 시 **1MB 이상의 JS와 수십 건의 네트워크 요청**을 발생시켜 메인 스레드를 마비시킵니다.
* **Facade Pattern**: 초기 로드 시에는 `<lite-youtube>`처럼 가벼운 썸네일 이미지 + 재생 버튼 HTML/CSS(약 2KB)만 렌더링하고, **사용자가 실제로 버튼을 클릭(또는 `pointerover` 시 프리커넥트)할 때만** 실제 무거운 유튜브 iframe을 주입합니다!
* **Web Worker 태그 격리 (Partytown 등)**: 무거운 마케팅/GTM/픽셀 스크립트를 메인 스레드가 아닌 Web Worker 스레드에서 프록시 실행해 자사 UI 인터랙션의 INP 보호를 극대화합니다.

---

## 4. 대규모 DOM 절감 · CSS Containment & Layout Thrashing 제거

브라우저는 DOM 노드 수가 **1,500개 이상**(경고 기준, 3,000개+ 시 심각)으로 불어나면 모든 인터랙션마다 Style Recalculation과 Layout 비용이 기하급수적으로 커져 INP Presentation Delay가 급증합니다.

### 4.1 `content-visibility: auto` vs CSS Containment vs Virtual Scrolling

| 기법 | 작동 원리 | DOM 노드 유지 여부 | Ctrl+F 검색 / SEO | 최적 사용 시나리오 |
| :--- | :--- | :---: | :---: | :--- |
| **`content-visibility: auto`** + `contain-intrinsic-size` | 뷰포트 밖 섹션의 **Layout·Paint 렌더링 작업만 스킵**하고 스크롤 접근 시 즉시 렌더링 | **유지** | **완벽 지원** | 수십~수백 개 리치 섹션·댓글·문서 페이지 (초기 렌더 최대 7배 가속) |
| **CSS Containment** (`contain: layout paint style`) | 컨테이너 내부 DOM 변화가 **외부 페이지 전체 Reflow/Repaint로 전파되지 않도록 격리** | 유지 | 완벽 지원 | 실시간 시세판, 독립 위젯 카드 내부의 빈번한 DOM 업데이트 |
| **Virtual Scrolling (Windowing)** | 화면에 실제로 보이는 **20~30개 항목만 DOM으로 마운트**하고 스크롤 시 재활용 | **삭제/교체** | 기본 `Ctrl+F` 불가 (자체 검색 필요) | **10,000행 이상 초대형 데이터 그리드·로그 뷰어** |

```css
/* ✅ content-visibility: auto 정석: 반드시 contain-intrinsic-size와 짝으로 사용! */
.article-section {
  content-visibility: auto;
  /* auto 키워드를 붙이면 1회 렌더링 후에는 브라우저가 실제 측정 높이를 기억해 스크롤 튐(CLS) 제거! */
  contain-intrinsic-size: auto 600px;
}
```

### 4.2 `will-change` 메모리 함정 & Forced Synchronous Layout (Layout Thrashing)

* **`will-change: transform` 남용 금지**: 요소마다 `will-change`를 붙이면 각각 독립 GPU 텍스처 레이어가 생성되어 수백 MB VRAM을 소모하고 모바일 Safari 탭 크래시를 유발합니다. 오직 실제 활성 애니메이션 직전에 동적으로 붙이거나 소수 핵심 요소에만 제한하세요.
* **Layout Thrashing (강제 동기 레이아웃) 제거**:

```javascript
// ❌ 최악의 Layout Thrashing: 루프마다 쓰기(Write) 직후 기하 읽기(Read) → 매 반복 동기 Reflow N회 발생!
cards.forEach((card) => {
  card.style.width = `${card.offsetWidth + 10}px`; // Read(offsetWidth)와 Write(style.width) 혼재!
});

// ✅ 정석 (Read Batch → Write Batch): 모든 기하 측정을 먼저 끝낸 뒤 스타일 일괄 변경!
const widths = cards.map((card) => card.offsetWidth); // Read 일괄 수행 (캐시된 레이아웃 1회 사용)
requestAnimationFrame(() => {
  cards.forEach((card, i) => {
    card.style.width = `${widths[i] + 10}px`;        // Write 일괄 수행 (단 1회 Layout!)
  });
});
```

---

## 5. Domain 2 실전 시험 함정 요약 6선

1. **웹 폰트 지연 해결을 위해 `<link rel="preload" href="/font.woff2" as="font" type="font/woff2">`를 넣었는데 네트워크 탭에서 같은 폰트가 2번 다운로드된다** → `preload` 태그에 **`crossorigin`** 속성이 누락되었기 때문입니다.
2. **HTTP/2로 전환한 뒤에도 이미지 로딩이 빠르길 바라며 `cdn1.`, `cdn2.`, `cdn3.`, `cdn4.`로 자산을 분산 호스팅했다** → HTTP/2·3에서는 **Domain Sharding**이 멀티플렉싱과 HPACK 압축, Connection Coalescing을 방해해 오히려 느려지는 안티패턴입니다.
3. **CDN 응답 헤더에 `Vary: User-Agent, Accept-Encoding`을 설정했더니 CDN 캐시 적중률이 8%로 추락했다** → 수천 가지 User-Agent 문자열 조합마다 캐시가 파편화되므로 **`Vary: Accept-Encoding`**만 남기세요.
4. **React 앱에서 아이콘 1개(`import { Search } from '@corp/ui'`)만 추가했는데 메인 JS 번들이 450KB나 커졌다** → Barrel File(`index.ts`) 재수출과 CJS/sideEffects 미설정 때문입니다. 직접 경로 import 또는 `exports` 맵과 ESM Tree Shaking을 적용하세요.
5. **긴 카탈로그 페이지에 `content-visibility: auto`를 적용했더니 스크롤을 내릴 때마다 오른쪽 스크롤바 손잡이가 미친 듯이 떨리고 길이가 바뀐다** → **`contain-intrinsic-size: auto 500px;`** 를 누락해 화면 밖 요소 높이가 0px로 계산되었기 때문입니다.
6. **수백 개 카드 리스트의 높이를 맞추는 JS 코드가 실행될 때마다 Chrome Performance 탭에 보라색 `Forced reflow` 경고가 200번 뜬다** → 루프 내부에서 `offsetHeight`/`getBoundingClientRect()`(Read)와 `style.height = ...`(Write)를 교차 호출하는 **Layout Thrashing**이므로 읽기와 쓰기를 배치로 분리하세요(가능하면 CSS `subgrid`로 JS 자체를 제거!).


---

## 6. 심화 실전 Lab: Vite / Rollup 청크 분리 · SVG 최적화 & Streaming SSR

번들 크기 다이어트와 HTTP 캐시 효율을 동시에 극대화하는 실전 빌드 설정 및 서버 스트리밍 아키텍처입니다.

### 6.1 Vite / Rollup `manualChunks` 전략 & Long-Term Cache 분리

앱 코드 1줄만 수정했는데 200KB짜리 `react`/`chart` 벤더 코드까지 해시가 바뀌어 재방문자가 전부 다시 다운로드한다면 캐시 전략 실패입니다. 자주 안 바뀌는 코어 프레임워크와 자주 바뀌는 비즈니스 코드를 분리하세요:

```javascript
// vite.config.js — 프레임워크 캐시 수명 극대화 + 거대 차트/에디터 분리
export default {
  build: {
    target: 'es2022', // 불필요한 구형 ES5 트랜스파일 폴리필 제거로 번들 20% 절감!
    cssCodeSplit: true,
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes('node_modules/react') || id.includes('node_modules/scheduler')) {
            return 'vendor-react';
          }
          if (id.includes('node_modules/echarts') || id.includes('node_modules/monaco-editor')) {
            return 'vendor-heavy-lazy'; // 라우트/모달 import() 시점에만 지연 로드!
          }
        },
      },
    },
  },
};
```

### 6.2 `<img>` / SVG Sprite vs Inline `<svg>` 번들 크기 트레이드오프

| 아이콘/일러스트 수량 & 성격 | 잘못된 방식 | 최적 성능 선택 |
| :--- | :--- | :--- |
| **목록/테이블 내 반복 UI 아이콘 50개** | React 컴포넌트로 거대 Inline `<svg>` 50종을 JS 번들에 모두 임포트 | **외부 SVG Sprite (`<svg><use href="/icons.svg#search" /></svg>`)** + `immutable` 캐싱 (JS 번들 0KB, DOM 노드 최소화!) |
| **초기 화면 로고/히어로 CSS 색 전환 필요 아이콘 1~2개** | 외부 네트워크 fetch 1회 추가 대기 | 가벼운 최적화(SVGO) 후 **Inline `<svg>`** (0 RTT, `currentColor` 스타일링) |
| **고해상도 일러스트/사진 (100KB+)** | Base64 Data URI로 HTML/CSS에 인라인 (압축률 저하·캐시 불가·파싱 지연) | **AVIF/WebP `<img fetchpriority="high">` (LCP) 또는 `loading="lazy"` (하단)** |

### 6.3 Service Worker 캐싱 전략 (`Stale-While-Revalidate` vs `Cache-First` vs `Network-First`)

1. **해시된 정적 자산 (`*.js`, `*.css`, `*.woff2`)**: **`Cache-First`** (캐시에 있으면 네트워크 요청 없이 0ms 반환; 파일 해시가 바뀌면 새 URL로 자동 갱신).
2. **아바타/피드 API/준실시간 카탈로그**: **`Stale-While-Revalidate`** (캐시 즉시 표시로 체감 0ms + 백그라운드 최신화).
3. **HTML 문서 / 실시간 결제·재고 조회**: **`Network-First`** (최신 서버 응답 우선, 오프라인 장애 시에만 캐시 폴백) 또는 **`Network-Only`**.

### 6.4 `fetchPriority` + `ImageDecoding` + Preload Scanner 보호 체크리스트

* 브라우저는 HTML을 위에서부터 파싱하기 전에 백그라운드 **HTML Preload Scanner**가 빠르게 문서를 훑어 `<img>`, `<link rel="stylesheet">`, `<script src>`를 미리 병렬 요청합니다.
* JS 템플릿 리터럴(`root.innerHTML = '<img src="hero.webp">'`)이나 CSR React로 렌더링하면 **Preload Scanner가 이미지 URL을 전혀 보지 못해** JS 다운로드·파싱·실행이 모두 끝날 때까지 네트워크 요청이 1~2초 뒤로 밀립니다! 항상 핵심 자산은 서버 HTML 마크업에 정적으로 노출하세요.


### 6.5 프로덕션 번들 & 네트워크 감사 CLI 명령어 모음

실제 배포 전 CI/로컬에서 번들 구성과 HTTP 압축/캐시 헤더를 검증하는 필수 커맨드입니다:

```bash
# 1) HTTP/3 지원 여부, Brotli/Zstd 압축 및 Cache-Control / Vary 헤더 즉시 검증
curl -sI --http2 -H "Accept-Encoding: br, gzip" https://example.com/assets/app.8f3a1.js
# 기대 출력:
# content-encoding: br
# cache-control: public, max-age=31536000, immutable
# vary: Accept-Encoding  (⚠️ User-Agent / Cookie 포함 금지!)

# 2) 번들 구성 시각화 분석 (Vite / Rollup / Webpack)
npx vite-bundle-visualizer
# 점검 포인트: CJS 라이브러리(moment/lodash), 거대 Barrel 파일, 중복 React/폴리필 즉시 제거!
```

* **Moment.js → `date-fns` / `Intl.DateTimeFormat` 교체 효과**: 레거시 `moment.js`(다국어 로케일 포함 약 70KB+ gzipped) 대신 브라우저 내장 `Intl.DateTimeFormat` 및 `Intl.RelativeTimeFormat`을 쓰면 **날짜 포맷팅 JS 번들을 0KB**로 줄이고 Tree Shaking 문제까지 한 번에 해결할 수 있습니다.
* **CSS 파일 크기 & Unused CSS 정리**: Tailwind CSS나 PurgeCSS 기반 원자적(Atomic) CSS 시스템을 사용하면 프로젝트 규모가 커져도 프로덕션 CSS 번들이 보통 10~25KB(Brotli 기준 4~7KB)에서 수렴하여 CRP 블로킹이 사실상 사라집니다.


### 6.6 Streaming SSR (`renderToPipeableStream`) & Selective Hydration

전통적인 동기 SSR(`renderToString`)은 페이지에서 가장 느린 API 호출(예: 개인화 추천 900ms)이 끝날 때까지 HTML을 1바이트도 보내지 못해 TTFB와 LCP가 함께 지연됩니다. **Streaming SSR**은 React `<Suspense>` 경계를 기준으로 작동합니다:

1. **즉시 셸 전송 (TTFB ~50ms)**: 내비게이션, Critical CSS, 히어로 LCP `<img>` 등 빠른 정적/핵심 영역을 담은 HTML을 즉시 전송합니다.
2. **비동기 스트리밍**: 느린 추천/댓글 컴포넌트가 서버에서 준비되는 즉시 동일한 HTTP 연결 위로 `<template>` + 인라인 `<script>` 조각을 스트리밍해 화면을 채웁니다.
3. **Selective Hydration (선택적 하이드레이션)**: 아직 다른 위젯의 JS 청크가 다운로드 중이라도, 사용자가 먼저 클릭한 `<Suspense>` 내부 버튼의 하이드레이션 우선순위를 즉각 최상위로 끌어올려(Prioritize) INP Input Delay를 획기적으로 줄입니다.

| 렌더링 방식 | TTFB 속도 | LCP 발견 시점 | 하이드레이션 INP 위험 | 최적 대상 |
| :--- | :---: | :---: | :---: | :--- |
| **Pure CSR (SPA)** | 빠름 (빈 HTML) | 매우 느림 (JS 실행 후) | 높음 | 인증 뒤 사내 백오피스·캔버스 앱 |
| **Blocking SSR (`renderToString`)** | 느림 (최장 DB 대기) | 보통 | 높음 (일괄 하이드레이션) | 레거시 SSR (Streaming 전환 권장) |
| **Streaming SSR + RSC / Islands** | **매우 빠름** | **매우 빠름 (즉시 셸)** | **매우 낮음 (선택적/0KB)** | **대규모 이커머스·미디어·SEO 서비스** |
