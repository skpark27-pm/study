# 📖 Core Web Vitals · Modern CSS & Web Performance 대백과 용어사전

> **Core Web Vitals(LCP/INP/CLS/TTFB) · 브라우저 렌더링 · HTTP/3 · 번들링 · Modern CSS(@layer/Container Queries/Top Layer/View Transitions) · Web Workers · 메모리 누수 · WCAG 2.2 · 웹 보안 핵심 개념 76선을 정의 → 동작 원리 → 실전/시험 함정 순서로 총망라한 대백과 사전입니다.**

---

## 제1장. Core Web Vitals · 측정 · TTFB (Domain 1)

### 1.1 LCP (Largest Contentful Paint)
- **핵심 정의**: 페이지 내비게이션 시작부터 뷰포트 내 가장 큰 이미지·비디오 포스터·텍스트 블록이 화면에 그려지기까지의 시간으로, **2.5초 이하**가 양호(Good) 기준입니다.
- **동작 원리**: **TTFB(<=40%) + Resource Load Delay(<=10%) + Resource Load Time(<=40%) + Element Render Delay(<=10%)** 4개 하위 단계로 분해해 병목을 처방합니다.
- **실전/시험 함정**: 초기 뷰포트(Above-the-fold) LCP 이미지에 `loading="lazy"`를 붙이면 다운로드가 지연되어 LCP가 치명적으로 악화되므로 반드시 제거하고 `fetchpriority="high"`를 써야 합니다.

### 1.2 `fetchpriority="high"` vs `<link rel="preload">`
- **핵심 정의**: HTML 내 이미지의 네트워크 다운로드 우선순위를 최상위로 끌어올리는 **`fetchpriority`** 속성과, CSS/JS 속에 숨은 자원을 미리 발견·요청하게 하는 **`preload`** 힌트입니다.
- **동작 원리**: `<img>`가 초기 HTML에 직접 있다면 Preload Scanner가 이미 찾으므로 `fetchpriority="high"`만으로 충분하며, CSS `background-image`나 웹 폰트처럼 늦게 발견되는 핵심 자원에 `preload`를 결합합니다.
- **실전/시험 함정**: 폰트 `<link rel="preload" as="font">`에 `crossorigin` 속성을 빼먹으면 브라우저가 폰트를 두 번 중복 다운로드합니다.

### 1.3 INP (Interaction to Next Paint)
- **핵심 정의**: 2024년 3월 FID를 공식 대체한 지표로, 페이지 체류 중 발생한 모든 클릭·탭·키 입력부터 다음 프레임 페인트까지의 응답성을 측정하며 **200ms 이하**가 양호 기준입니다.
- **동작 원리**: **Input Delay**(이전 Long Task 대기) + **Processing Duration**(이벤트 핸들러 JS) + **Presentation Delay**(Style/Layout/Paint) 3구간의 합계를 평가합니다.
- **실전/시험 함정**: Lighthouse 랩 테스트는 사용자 클릭을 하지 않아 INP를 직접 측정하지 못하며 대리 지표인 `TBT`만 측정합니다. 반드시 CrUX/RUM 필드 데이터로 검증해야 합니다.

### 1.4 Long Task (> 50ms) & `scheduler.yield()`
- **핵심 정의**: 메인 스레드를 **50ms 이상** 점유해 사용자 입력과 프레임 렌더링을 막는 동기 JS 작업(Long Task)과, 이를 분할하며 작업 우선순위를 보존해 양보하는 최신 **`scheduler.yield()`** API입니다.
- **동작 원리**: `await scheduler.yield()`는 대기 중인 사용자 입력과 페인트가 즉시 처리되게 양보한 뒤, 내 작업의 남은 부분을 `setTimeout(0)`처럼 큐 맨 뒤로 밀지 않고 우선 재개합니다.
- **실전/시험 함정**: `requestAnimationFrame` 콜백 내부에 무거운 연산을 넣으면 페인트 직전에 실행되어 해당 프레임의 Presentation Delay가 오히려 늘어납니다.

### 1.5 LoAF (Long Animation Frames API)
- **핵심 정의**: 기존 `longtask` API를 대체·확장하여 50ms 이상 지연된 전체 애니메이션 프레임(JS + Style/Layout/Paint)과 **정확한 원인 스크립트(`scripts` 귀속 정보)**를 제공하는 RUM API입니다.
- **동작 원리**: `PerformanceObserver({ type: 'long-animation-frame', buffered: true })`로 `sourceURL`, `sourceFunctionName`, `invoker`, `styleAndLayoutStart`를 수집해 서드파티 vs 자사 코드 병목을 분리합니다.
- **실전/시험 함정**: 크로스 오리진 서드파티 스크립트의 상세 함수/URL 귀속을 보려면 해당 리소스 응답에 `Timing-Allow-Origin` 헤더가 필요합니다.

### 1.6 CLS (Cumulative Layout Shift)
- **핵심 정의**: 페이지 로드 및 사용 중 사용자가 예상치 못하게 화면 요소 위치가 밀리는 시각적 불안정성 지표로, **0.1 이하**가 양호 기준입니다.
- **동작 원리**: 연속 이동을 최대 5초 세션 윈도우(간격 1초 미만) 단위로 합산해 최댓값을 산출하며, 클릭·입력 후 **500ms 이내** 발생한 예상된 이동(`hadRecentInput`)은 면제됩니다.
- **실전/시험 함정**: 모든 미디어에 `width`/`height`를 지정하고, 상단 동적 배너 삽입(`prepend`) 대신 공간 사전 예약(`min-height`)과 `transform`/`opacity` 전용 애니메이션을 써야 합니다.

### 1.7 `size-adjust` & `font-display` (웹 폰트 CLS/FOIT 최적화)
- **핵심 정의**: 웹 폰트 로딩 중 빈 텍스트(FOIT)나 교체 시 문단 출렁임(FOUT CLS)을 제거하는 `@font-face` 제어 속성입니다.
- **동작 원리**: `font-display: optional`은 극초기 100ms 내 없으면 폴백을 유지해 CLS 0을 보장하며, `swap`을 쓸 때는 폴백 폰트 `@font-face`에 `size-adjust`, `ascent-override`, `descent-override`를 맞춰 글자 박스 크기를 일치시킵니다.
- **실전/시험 함정**: `font-display: block`이나 기본값을 방치하면 저속 모바일 망에서 최대 3초간 텍스트가 아예 보이지 않는 FOIT 현상이 발생합니다.

### 1.8 Bfcache (Back/Forward Cache)
- **핵심 정의**: 사용자가 '뒤로/앞으로 가기'를 눌렀을 때 네트워크 재요청과 JS 재실행 없이 메모리 스냅샷에서 페이지를 **0ms에 즉시 복원**하는 브라우저 캐시입니다.
- **동작 원리**: 적중 시 재방문 내비게이션의 TTFB·LCP·CLS가 사실상 `0`이 되어 도메인 전체 CrUX 점수를 극적으로 개선합니다.
- **실전/시험 함정**: HTML 응답에 **`Cache-Control: no-store`**를 주거나 구형 **`unload`** 이벤트 리스너를 등록하면 모든 브라우저에서 Bfcache가 즉시 무효화됩니다(`pagehide` + `no-cache` 사용 필수).

### 1.9 CrUX (Field Data p75) vs Lighthouse (Lab Data)
- **핵심 정의**: 실제 Chrome 사용자 28일 롤링 **75th Percentile** 필드 데이터(**CrUX**)와, 통제된 시뮬레이션 환경의 합성 데이터(**Lighthouse**)입니다.
- **동작 원리**: Google 검색 랭킹과 실제 UX 평가는 오직 CrUX Field Data를 기준으로 하며, Lighthouse는 CI 회귀 탐지와 재현 가능한 네트워크 워터폴 디버깅에 활용됩니다.
- **실전/시험 함정**: Lighthouse 점수가 100점이어도 로그인 뒤 무거운 대시보드 상태, 저사양 모바일 기기, 사용자 인터랙션(INP) 때문에 실제 CrUX가 '나쁨'일 수 있습니다.

### 1.10 TTFB (Time to First Byte) & Streaming SSR
- **핵심 정의**: 요청 시작부터 서버 응답의 첫 바이트가 브라우저에 도착하기까지의 시간(**800ms 이하** 권장)과, 전체 DB 조회 완료 전 `<head>`와 상단 셸을 먼저 스트리밍하는 SSR 기법입니다.
- **동작 원리**: 리다이렉트 체인 제거, CDN Edge 캐싱(`s-maxage`, `stale-while-revalidate`), UTM 쿼리 파라미터 캐시 키 무시 설정으로 TTFB를 최소화합니다.
- **실전/시험 함정**: 개인화된 사용자 데이터까지 포함된 페이지에 무작정 `Cache-Control: public, s-maxage=60`을 걸면 타인 정보가 CDN에 캐시되는 치명적 보안 사고가 납니다.

### 1.11 Speculation Rules API (`prerender` · `prefetch`)
- **핵심 정의**: `<script type="speculationrules">` JSON 규칙으로 다음 이동 가능성이 높은 URL을 백그라운드에 사전 렌더링(`prerender`)해 MPA 페이지 전환을 **0ms**로 만드는 표준 API입니다.
- **동작 원리**: `eagerness`를 `moderate`(링크 호버 시) 또는 `conservative`(포인터 다운 시)로 설정해 불필요한 CPU/대역폭 낭비를 막습니다.
- **실전/시험 함정**: Prerender 중에는 페이지가 아직 화면에 보이지 않으므로 `document.prerendering`을 확인하고 `prerenderingchange` 이벤트 때 분석 비콘을 쏘아야 조회수가 부풀려지지 않습니다.

### 1.12 `web-vitals` Attribution Build & `sendBeacon`
- **핵심 정의**: 단순 점수뿐만 아니라 어떤 DOM 요소/스크립트가 느렸는지(`element`, `interactionTarget`, `largestShiftTarget`) 원인 귀속까지 수집하는 라이브러리와 비차단 전송 API입니다.
- **동작 원리**: `visibilitychange` 이탈 시점에 `navigator.sendBeacon()`으로 텔레메트리를 전송해 페이지 종료로 인한 로그 유실과 메인 스레드 블로킹을 동시에 막습니다.
- **실전/시험 함정**: `unload` 이벤트 안에서 동기 `XMLHttpRequest`로 로그를 보내면 Bfcache가 깨지고 다음 페이지 이동이 느려집니다.

---

## 제2장. Critical Rendering Path · 네트워크 · 번들 (Domain 2)

### 2.1 Critical Rendering Path (CRP)
- **핵심 정의**: 브라우저가 HTML/CSS/JS 바이트를 받아 `DOM + CSSOM → Render Tree → Layout → Paint → Composite` 단계를 거쳐 첫 픽셀을 그리는 핵심 경로입니다.
- **동작 원리**: CSS는 Render-blocking인 동시에 뒤에 오는 인라인 `<script>` 실행까지 막는 Script-blocking 성질을 가집니다.
- **실전/시험 함정**: Critical CSS만 최소 인라인하고 비핵심 CSS를 분리하며 `<head>` 내 동기 `<script>`를 없애야 First Paint가 빨라집니다.

### 2.2 `<script defer>` vs `async` vs `type="module"`
- **핵심 정의**: HTML 파싱을 멈추지 않고 병렬 다운로드하되 실행 타이밍과 순서 보장을 제어하는 스크립트 로딩 속성들입니다.
- **동작 원리**: `defer`(및 기본 `type="module"`)는 파싱 완료 후 **선언 순서대로** 실행되고, `async`는 다운로드 완료 즉시 **파싱을 멈추고** 비결정적 순서로 실행됩니다.
- **실전/시험 함정**: 서로 의존하는 두 스크립트(`vendor.js` + `app.js`)에 `async`를 붙이면 `app.js`가 먼저 실행되어 간헐적 크래시가 발생합니다.

### 2.3 `preconnect` vs `dns-prefetch` vs `preload` vs `prefetch`
- **핵심 정의**: 외부 도메인 사전 연결(`preconnect`), DNS만 사전 조회(`dns-prefetch`), 현재 페이지 필수 숨은 자원 강제 선로드(`preload`), 다음 페이지용 유휴 캐싱(`prefetch`) 4대 힌트입니다.
- **동작 원리**: `preconnect`는 3-RTT(DNS+TCP+TLS)를 앞당기지만 소켓 자원 소모 때문에 핵심 4~6개 오리진으로 제한해야 합니다.
- **실전/시험 함정**: `preload`한 자원이 3초 내 실제 사용되지 않으면 대역폭만 낭비하므로 꼭 필요한 LCP 배경 이미지/핵심 폰트에만 제한하세요.

### 2.4 HTTP `103 Early Hints`
- **핵심 정의**: Origin 서버가 동적 SSR HTML을 생성하는 시간(Think Time) 동안 CDN/서버가 먼저 `103` 응답으로 CSS·폰트·LCP 이미지 `preload` 링크를 브라우저에 내려주는 상태 코드입니다.
- **동작 원리**: 서버 백엔드 DB 조회와 브라우저 정적 자원 다운로드를 직렬에서 **병렬 파이프라인**으로 전환해 LCP를 수백 ms 단축합니다.
- **실전/시험 함정**: 해시된 정적 자산 파일명이 HTML 200 응답과 불일치하면 엉뚱한 자원을 선로드하게 되므로 빌드 메타와 정확히 동기화해야 합니다.

### 2.5 `Cache-Control: immutable` · `no-cache` · `stale-while-revalidate`
- **핵심 정의**: 불변 해시 자산의 1년 영구 캐싱(`max-age=31536000, immutable`), HTML의 조건부 ETag 재검증(`no-cache`), 만료 캐시 즉시 반환 후 백그라운드 갱신(`stale-while-revalidate`) 전략입니다.
- **동작 원리**: 정적 JS/CSS는 파일명 해시 변경으로 무효화하고, 진입 HTML만 `no-cache`로 두어 배포 즉시 최신 앱을 제공하면서 재방문 전송량을 0에 가깝게 만듭니다.
- **실전/시험 함정**: 해시 없는 `index.html`에 `max-age=31536000`을 걸면 새 배포 후에도 사용자가 1년간 삭제된 구버전 청크를 요청해 앱이 깨집니다.

### 2.6 HTTP/2 Multiplexing vs HTTP/3 (QUIC)
- **핵심 정의**: 단일 TCP 소켓에 스트림을 다중화하는 **HTTP/2**와, UDP 위 QUIC으로 TCP Head-of-Line(HoL) 블로킹을 제거하고 0-RTT·Connection Migration을 지원하는 **HTTP/3**입니다.
- **동작 원리**: HTTP/2에서는 패킷 1개 유실 시 전체 스트림이 멈추지만 HTTP/3는 유실된 스트림만 독립 재전송하므로 무선/모바일 환경에서 압도적으로 유리합니다.
- **실전/시험 함정**: HTTP/1.1 시절 기법인 **도메인 샤딩(Domain Sharding)**은 HTTP/2·3의 멀티플렉싱과 Connection Coalescing을 방해해 성능을 악화시킵니다.

### 2.7 Brotli (`br`) · Zstd & `Vary` 헤더 파편화
- **핵심 정의**: Gzip보다 15~25% 더 작게 압축하는 **Brotli**(정적 빌드 Level 11) 및 초고속 실시간 압축 **Zstd**, 그리고 CDN 캐시 키 분할을 제어하는 **`Vary`** 헤더입니다.
- **동작 원리**: 정적 JS/CSS는 빌드 시 미리 Brotli Level 11로 압축하고, 동적 HTML은 CPU 부하를 막기 위해 Brotli Level 4~5나 Zstd를 씁니다.
- **실전/시험 함정**: CDN 응답에 `Vary: User-Agent`나 `Vary: Cookie`를 넣으면 캐시 키가 수만 개로 쪼개져 캐시 적중률이 0%에 수렴합니다(`Vary: Accept-Encoding`만 유지).

### 2.8 ESM Tree Shaking & Barrel File (`index.ts`) 함정
- **핵심 정의**: ES Module 정적 `import/export` 분석과 `package.json` `"sideEffects": false`를 통해 미사용 데드 코드를 번들에서 제거하는 최적화 기법입니다.
- **동작 원리**: CommonJS(`require`) 대신 ESM 패키지를 써야 정적 그래프 분석이 가능하며, 라우트별 `import()` 코드 스플리팅으로 초기 번들 파싱 시간을 줄입니다.
- **실전/시험 함정**: 모든 컴포넌트를 `index.ts`에서 `export *`로 재수출하는 **Barrel File**을 import하면 아이콘 1개만 써도 전체 모듈 그래프가 딸려와 번들과 빌드/테스트가 느려집니다.

### 2.9 Islands Architecture · RSC · Resumability
- **핵심 정의**: 페이지 전체 DOM을 클라이언트에서 다시 실행하는 Monolithic Hydration 비용을 제거하고, 상호작용이 필요한 영역에만 JS를 전달·실행하는 현대 웹 아키텍처입니다.
- **동작 원리**: **Islands**는 정적 HTML 속 인터랙티브 섬만 `client:visible`로 하이드레이션하고, **RSC**는 서버 전용 컴포넌트를 JS 번들에서 완전히 빼며, **Resumability**는 초기 하이드레이션 자체를 생략합니다.
- **실전/시험 함정**: 읽기 전용 기사 본문 99% 페이지에 400KB SPA 하이드레이션 JS를 내리면 모바일에서 화면은 보이나 클릭이 먹통인 Uncanny Valley가 발생합니다.

### 2.10 Third-Party Facade Pattern
- **핵심 정의**: 유튜브·지도·채팅 위젯처럼 무거운 서드파티 iframe을 초기 로드 시 가벼운 정적 이미지/버튼 플레이스홀더(**Facade**)로 대체해 두고 클릭 시 실제 위젯을 로드하는 패턴입니다.
- **동작 원리**: 초기 로드에서 1MB+ 서드파티 JS와 수십 건 네트워크 요청·Long Task를 완전히 제거해 LCP와 INP/TBT를 동시에 개선합니다.
- **실전/시험 함정**: 페이지 최하단 푸터에 있는 채팅 위젯을 `<head>`나 초기 마운트 즉시 로드하면 첫 화면 입력 응답성이 크게 저하됩니다.

### 2.11 `content-visibility: auto` & `contain-intrinsic-size`
- **핵심 정의**: 뷰포트 밖에 있는 긴 문서 섹션들의 Layout·Paint 렌더링을 브라우저가 자동으로 건너뛰게 해 초기 렌더링 속도를 최대 7배 높이는 CSS 속성입니다.
- **동작 원리**: DOM 노드는 그대로 유지되어 `Ctrl+F` 페이지 검색과 SEO가 100% 작동하면서도, 스크롤이 접근할 때만 해당 섹션을 렌더링합니다.
- **실전/시험 함정**: `contain-intrinsic-size: auto 500px;`를 함께 지정하지 않으면 화면 밖 섹션 높이가 `0`으로 잡혀 스크롤바 길이가 급변하는 버그가 발생합니다.

### 2.12 CSS Containment (`contain`) & Virtual Scrolling (Windowing)
- **핵심 정의**: 컨테이너 내부 변경이 외부 페이지 전체 Reflow로 번지지 않게 가두는 **`contain: layout paint style`**과, 수만 개 행 중 화면에 보이는 20~30개만 DOM으로 마운트하는 **Virtual Scrolling**입니다.
- **동작 원리**: DOM 노드 수가 1,500개를 넘어 수만 개에 달하는 그리드/로그 뷰어에서는 Virtualization으로 Style/Layout 비용과 RAM을 일정하게 유지합니다.
- **실전/시험 함정**: Virtual Scrolling으로 DOM에서 제거된 행은 브라우저 기본 `Ctrl+F` 검색에 잡히지 않으므로 자체 필터 UI를 함께 제공해야 합니다.

### 2.13 `will-change` 메모리 함정 & Layout Thrashing (Forced Reflow)
- **핵심 정의**: 불필요한 GPU 텍스처 레이어 생성으로 VRAM을 고갈시키는 `will-change` 남용과, JS 루프에서 스타일 쓰기 직후 기하 읽기(`offsetHeight`/`getBoundingClientRect`)를 호출해 동기 Reflow를 강제하는 **Layout Thrashing**입니다.
- **동작 원리**: 모든 기하 Read 작업을 배열로 일괄 처리한 뒤 `requestAnimationFrame` 안에서 Write 작업을 일괄 수행하면 Layout이 단 1회만 일어납니다.
- **실전/시험 함정**: `* { will-change: transform; }` 전역 선언은 수천 개 GPU 레이어를 만들어 모바일 탭 OOM 크래시를 유발합니다.

---

## 제3장. Modern CSS 아키텍처 · 네이티브 UI · 모션 (Domain 3)

### 3.1 CSS Grid (`auto-fit` vs `auto-fill`) & `subgrid`
- **핵심 정의**: 미디어 쿼리 없이 컨테이너 너비에 맞춰 열 개수를 자동 조정하는 `repeat(auto-fit/fill, minmax(...))`와, 중첩 자식이 부모 그리드 트랙 크기를 상속해 수평 정렬을 맞추는 **`subgrid`**입니다.
- **동작 원리**: 아이템이 적을 때 `auto-fit`은 빈 트랙을 0으로 접어 기존 아이템을 늘리고, `auto-fill`은 빈 트랙 자리를 유지합니다. `subgrid`는 카드별 제목 줄 수가 달라도 버튼 위치를 일직선으로 맞춥니다.
- **실전/시험 함정**: `minmax(280px, 1fr)` 대신 **`minmax(min(280px, 100%), 1fr)`**를 써야 280px 미만 좁은 뷰포트에서 가로 스크롤 오버플로우를 막습니다.

### 3.2 Container Queries (`@container` · `cqi`)
- **핵심 정의**: 전체 브라우저 창(`@media`)이 아니라 컴포넌트가 배치된 **부모 컨테이너의 너비**에 반응해 스타일을 바꾸는 모듈러 CSS 기능입니다.
- **동작 원리**: 부모에 `container-type: inline-size`를 선언하고 `@container (min-width: 420px)` 조건 및 컨테이너 너비 비례 단위(`cqi`)를 적용합니다.
- **실전/시험 함정**: `container-type: size`를 일반 카드 래퍼에 쓰면 세로 높이까지 자식에 독립되어 높이가 0으로 무너질 수 있으므로 반드시 `inline-size`를 사용하세요.

### 3.3 Intrinsic Sizing (`clamp()` · `dvh`/`svh`) & Logical Properties
- **핵심 정의**: 유동 크기 함수 `clamp()`와 모바일 동적 뷰포트 단위(`dvh`/`svh`), 그리고 글쓰기 방향(LTR/RTL)에 자동 적응하는 논리 속성(`inline-size`, `margin-block`)입니다.
- **동작 원리**: `100dvh`는 모바일 주소창 확장/축소에 맞춰 높이를 동적 갱신하고, `margin-inline-start` 등은 RTL 다국어 전환 시 별도 오버라이드 없이 자동 반전됩니다.
- **실전/시험 함정**: `clamp(16px, 4vw, 32px)`처럼 선호값에 `vw`만 쓰면 브라우저 폰트 확대(200% 줌) 접근성이 깨지므로 반드시 `rem + vw`를 결합해야 합니다.

### 3.4 `@layer` Cascade Layers
- **핵심 정의**: 셀렉터의 명시도(Specificity) 점수 충돌을 근본적으로 없애고, 선언된 **계층(Layer) 순서**대로 스타일 우선순위를 강제하는 CSS 아키텍처 기능입니다.
- **동작 원리**: `@layer reset, base, components, utilities;` 순서로 선언하면 `components` 안의 `#app .btn`이 `utilities`의 `.p-2`를 절대 이기지 못합니다.
- **실전/시험 함정**: **레이어 밖의 일반 CSS(Unlayered)는 모든 `@layer`를 이기며**, 반대로 **`!important`는 앞쪽 레이어가 뒤쪽 레이어를 이기는 역순**으로 동작합니다.

### 3.5 `:has()` · `:where()` vs `:is()` & `@scope`
- **핵심 정의**: 자식/형제 상태로 부모를 스타일링하는 **`:has()`**, 명시도 `0`인 **`:where()`**, 최고 명시도를 취하는 **`:is()`**, 그리고 DOM 경계 내부만 스타일링하는 **도넛 스코핑 `@scope`**입니다.
- **동작 원리**: `@scope (.card) to (.card-slot)`은 `.card` 내부에만 스타일을 적용하되 `.card-slot` 내부의 중첩 컴포넌트는 오염시키지 않습니다.
- **실전/시험 함정**: 라이브러리 기본 리셋에 `:is(h1, .title)`을 쓰면 전체 명시도가 `.title`(0,1,0)로 상승해 덮어쓰기가 어려워지므로 리셋에는 반드시 `:where()`를 쓰세요.

### 3.6 `oklch()` · `color-mix()` & `light-dark()` + `color-scheme`
- **핵심 정의**: 인간 시각 밝기가 균일한 **`oklch(L C H)`** 색 공간, 런타임 색상 혼합 **`color-mix()`**, 그리고 `color-scheme: light dark` 연동 단일 토큰 다크 모드 함수 **`light-dark()`**입니다.
- **동작 원리**: HSL의 색상별 명암 왜곡 없이 일관된 WCAG 대비 스케일을 자동 생성하며, 미디어 쿼리·수동 토글 중복 없이 `light-dark()`로 테마를 전환합니다.
- **실전/시험 함정**: `light-dark(lightColor, darkColor)` 함수는 요소 또는 `:root`에 `color-scheme: light dark;`가 선언되어 있지 않으면 작동하지 않습니다.

### 3.7 Top Layer (`<dialog>.showModal()` vs `popover="auto/manual"`)
- **핵심 정의**: 부모 `overflow: hidden`이나 `z-index` 쌓임 맥락을 초월해 최상위 뷰포트 레이어에 그려지는 모달(`<dialog>.showModal()`)과 비모달 Popover API입니다.
- **동작 원리**: `showModal()`은 배경을 `inert` 잠금하고, `popover="auto"`는 HTML 속성만으로 Light Dismiss(바깥 클릭/ESC 닫힘)를 지원하며 `popover="manual"`은 토스트 등에 쓰입니다.
- **실전/시험 함정**: `<dialog>.show()`(비모달)는 Top Layer에 진입하지 않으며, 드롭다운 메뉴에 `showModal()`을 쓰면 바깥 화면 클릭이 막혀 UX가 망가집니다.

### 3.8 CSS Anchor Positioning (`anchor-name` · `position-anchor` · `@position-try`)
- **핵심 정의**: JS `getBoundingClientRect()` 계산이나 Popper.js 없이 순수 CSS로 툴팁·메뉴를 기준 버튼에 부착하고 화면 끝 충돌 시 자동 반전시키는 표준 API입니다.
- **동작 원리**: 기준 요소에 `anchor-name: --btn`, 팝오버에 `position-anchor: --btn; top: anchor(bottom); position-try-fallbacks: flip-block;`을 선언합니다.
- **실전/시험 함정**: 스크롤 리스너로 매 프레임 `getBoundingClientRect()`를 읽고 `top/left`를 갱신하면 Layout Thrashing으로 스크롤 버벅임이 발생합니다.

### 3.9 `inert` · `field-sizing: content` · `interpolate-size` & `@starting-style`
- **핵심 정의**: 배경 트리의 포커스/클릭/a11y를 잠그는 **`inert`**, 자동 높이 textarea **`field-sizing: content`**, 그리고 `height: 0 ↔ auto` 및 `display: none ↔ block` 애니메이션을 가능케 하는 **`interpolate-size: allow-keywords` + `@starting-style`**입니다.
- **동작 원리**: `@starting-style`은 `display: none`에서 `block`으로 등장할 때의 시작 프레임을 정의하고 `allow-discrete` 전환과 결합해 부드러운 네이티브 모달/팝오버 모션을 만듭니다.
- **실전/시험 함정**: `inert`를 모달 자신에게 걸면 모달 내부 버튼까지 클릭/Tab이 먹통이 되므로 반드시 형제 배경 컨테이너에 적용해야 합니다.

### 3.10 View Transitions API (`startViewTransition` & `@view-transition`)
- **핵심 정의**: DOM 변경 전·후 스냅샷을 캡처해 `::view-transition-old/new` 의사 요소로 부드러운 모핑과 공유 요소 전환을 구현하는 브라우저 네이티브 API입니다.
- **동작 원리**: SPA는 `document.startViewTransition()`, 동일 오리진 MPA는 CSS `@view-transition { navigation: auto; }` + 일치하는 `view-transition-name`으로 구동합니다.
- **실전/시험 함정**: 한 화면에 동시에 존재하는 2개 이상 요소에 동일한 `view-transition-name`을 부여하면 전환 애니메이션 전체가 취소됩니다.

### 3.11 Scroll-Driven Animations (`scroll()` & `view()`) & `prefers-reduced-motion`
- **핵심 정의**: 스크롤 진행률(`scroll()`) 또는 요소의 뷰포트 가시성(`view()`)에 애니메이션 타임라인을 묶어 **GPU 컴포지터 스레드에서 120fps**로 실행하는 API입니다.
- **동작 원리**: JS `scroll` 이벤트 리스너 없이 읽기 진행 바와 패럴랙스를 구현하며, `@media (prefers-reduced-motion: no-preference)`로 모션 민감 사용자 안전을 지킵니다.
- **실전/시험 함정**: 조상 요소에 `overflow: hidden` 대신 `overflow: clip`을 사용해야 스크롤 타임라인 및 `position: sticky` 전파가 깨지지 않습니다.

### 3.12 CSS `@property` (Houdini 등록 커스텀 속성)
- **핵심 정의**: 문자열로만 취급되던 CSS 변수를 `syntax`, `inherits`, `initial-value`로 타입 등록해 **그라데이션 각도나 숫자 카운팅까지 순수 CSS로 보간 애니메이션**할 수 있게 하는 규칙입니다.
- **동작 원리**: `@property --angle { syntax: '<angle>'; inherits: false; initial-value: 0deg; }` 등록 후 `transition: --angle 1s;`를 선언하면 브라우저가 매 프레임 각도를 부드럽게 보간합니다.
- **실전/시험 함정**: 3개 필수 디스크립터(`syntax`, `inherits`, `initial-value`) 중 하나라도 빠지면 브라우저가 해당 `@property` 등록을 무시합니다.

---

## 제4장. 런타임 · 메모리 · 접근성 · 웹 보안 (Domain 4)

### 4.1 Web Workers · `Transferable` & `OffscreenCanvas`
- **핵심 정의**: 무거운 CPU 연산을 백그라운드 스레드로 분리하는 **Web Worker**, 복사 없는 제로카피 소유권 이전 **`Transferable`**, 그리고 워커 내 직접 캔버스 렌더링 **`OffscreenCanvas`**입니다.
- **동작 원리**: `worker.postMessage(buf, [buf])`로 대용량 `ArrayBuffer`나 `OffscreenCanvas` 제어권을 넘겨 메인 스레드의 INP 블로킹을 0으로 유지합니다.
- **실전/시험 함정**: Worker 내부에서는 `document`/`window` DOM 접근이 불가능하며, Transferable 넘긴 뒤에는 메인 스레드에서 원본 버퍼에 접근할 수 없습니다.

### 4.2 IndexedDB vs `localStorage`
- **핵심 정의**: 비동기 대용량 구조화 클라이언트 DB(**IndexedDB**)와, 5MB 제한의 동기식 문자열 키-값 저장소(**`localStorage`**)입니다.
- **동작 원리**: IndexedDB는 메인 스레드를 멈추지 않으며 Web Worker에서도 접근 가능한 반면, `localStorage`는 동기 디스크 I/O로 매 호출마다 메인 스레드를 블로킹합니다.
- **실전/시험 함정**: `localStorage`와 `IndexedDB` 모두 동일 출처 JS에 열려 있으므로 인증 토큰 저장 시 XSS에 즉시 탈취됩니다(`HttpOnly` 쿠키 사용 필수).

### 4.3 `AbortController` & `AbortSignal.any()`
- **핵심 정의**: 진행 중인 `fetch()` 네트워크 요청 취소 및 다수 이벤트 리스너 일괄 해제를 통합 제공하는 표준 취소 컨트롤러입니다.
- **동작 원리**: 검색 입력 시 이전 요청을 `.abort()`해 응답 역전(Race Condition)을 막고, `addEventListener(..., { signal })`로 등록된 리스너를 한 줄로 전부 해제합니다.
- **실전/시험 함정**: `removeEventListener`에 인라인 익명 화살표 함수를 넘기면 참조가 달라 해제가 실패하므로 `{ signal }` 패턴이 훨씬 안전합니다.

### 4.4 WebAssembly (Wasm) & `SharedArrayBuffer` (`COOP`/`COEP`)
- **핵심 정의**: Rust/C++ 등을 컴파일해 네이티브급 연산 속도를 내는 **Wasm**과, Wasm 멀티스레딩 공유 메모리에 쓰이는 **`SharedArrayBuffer`**입니다.
- **동작 원리**: `SharedArrayBuffer` 활성화에는 반드시 서버 응답 헤더 **`Cross-Origin-Opener-Policy: same-origin`**과 **`Cross-Origin-Embedder-Policy: require-corp`**가 요구됩니다.
- **실전/시험 함정**: JS↔Wasm 간 호출을 작은 루프마다 수만 번 오가면 FFI 브리지 비용이 커지므로 큰 연산 블록 단위로 호출해야 합니다.

### 4.5 Detached DOM Nodes & 3-Snapshot Technique
- **핵심 정의**: DOM 트리에서 삭제되었으나 JS 변수·캐시·리스너가 참조를 쥐고 있어 GC되지 않는 **Detached DOM** 누수와, Chrome DevTools **3-Snapshot** 비교 진단법입니다.
- **동작 원리**: 1→2 스냅샷 사이 생성된 객체가 3 스냅샷까지 살아남은 목록을 필터링해 `Retainers` 트리로 루트 참조자를 찾아 제거합니다.
- **실전/시험 함정**: 자식 DOM 요소 1개만 남아 있어도 `parentNode` 링크를 통해 화면 밖 전체 거대 DOM 서브트리가 통째로 RAM에 묶일 수 있습니다.

### 4.6 `WeakMap` · `WeakSet` · Closure 스코프 누수
- **핵심 정의**: 키 객체가 다른 곳에서 더 이상 참조되지 않을 때 GC 수거를 방해하지 않고 자동 정리되는 약한 참조 컬렉션(`WeakMap`/`WeakSet`)입니다.
- **동작 원리**: DOM 요소나 컴포넌트 인스턴스에 부가 메타데이터를 매핑할 때 일반 `Map` 대신 사용해 수동 삭제 누락으로 인한 누수를 원천 차단합니다.
- **실전/시험 함정**: 한 함수 내 두 클로저가 같은 스코프 객체를 공유하므로, 작은 콜백 하나만 살아 남아도 같은 스코프 안의 거대한 임시 배열이 회수되지 않을 수 있습니다.

### 4.7 시맨틱 HTML · First Rule of ARIA & `aria-live`
- **핵심 정의**: 네이티브 `<button>`/`<a>`를 최우선으로 써서 키보드/스크린리더 접근성을 기본 확보하고, 동적 상태 변화는 **`aria-live="polite/assertive"`**로 알리는 표준 원칙입니다.
- **동작 원리**: `<button>`은 Enter+Space 모두 작동하고 `<a>`는 Enter만 작동합니다. `aria-live` 요소는 초기 로드 시 DOM에 미리 비어있는 상태로 마운트되어야 합니다.
- **실전/시험 함정**: `<div onclick>`에 `tabindex`와 `keydown` 핸들러 없이 클릭만 달면 키보드 및 스크린리더 사용자는 해당 기능을 전혀 쓸 수 없습니다.

### 4.8 WCAG 2.2 (Target Size `24px` · Focus Not Obscured · `:focus-visible` · `forced-colors`)
- **핵심 정의**: 최소 클릭 영역 **`24×24 CSS px`**, Sticky UI에 포커스가 가려지지 않는 **`Focus Not Obscured`**, 키보드 포커스 전용 **`:focus-visible`**, 그리고 고대비 모드 대응입니다.
- **동작 원리**: `scroll-padding-top`으로 고정 헤더 아래 포커스 가림을 막고, Windows `forced-colors: active` 환경에서도 경계선이 사라지지 않게 `border: 1px solid transparent`를 둡니다.
- **실전/시험 함정**: `*:focus { outline: none; }`은 명백한 WCAG 위반이므로 반드시 `:focus-visible` 대체 스타일을 유지해야 합니다.

### 4.9 Strict CSP (`nonce` + `strict-dynamic`) & `Trusted Types`
- **핵심 정의**: 도메인 Allowlist 우회를 막는 **`nonce`/`hash` + `'strict-dynamic'`** 기반 Strict CSP와, `innerHTML`/`eval` 등 위험 Sink에 원시 문자열 대입 자체를 금지하는 **`Trusted Types`**입니다.
- **동작 원리**: `require-trusted-types-for 'script'` 헤더가 켜지면 오직 검증된 정책(`DOMPurify`)을 거친 `TrustedHTML`만 DOM Sink에 삽입할 수 있습니다.
- **실전/시험 함정**: `'unsafe-inline'`이나 `'unsafe-eval'`을 CSP에 포함하면 XSS 방어 효과가 사실상 무력화됩니다.

### 4.10 `DOMPurify` vs `textContent` & `__Host-` / `HttpOnly` / `SameSite` 쿠키
- **핵심 정의**: 평문 삽입 시 XSS 위험 0인 **`textContent`**, HTML 서식 필수 시 파서 기반 살균 **`DOMPurify`**, 그리고 서브도메인 쿠키 주입·XSS 탈취·CSRF를 방어하는 쿠키 속성 조합입니다.
- **동작 원리**: `__Host-` 접두사는 `Secure`, `Path=/`, `Domain` 생략을 강제해 서브도메인 쿠키 덮어쓰기를 막고, `HttpOnly`와 `SameSite=Lax`로 세션 쿠키를 보호합니다.
- **실전/시험 함정**: 정규표현식으로 `<script>`만 지우는 HTML 필터링은 이벤트 핸들러 우회 페이로드에 100% 뚫립니다.

### 4.11 Passkeys (WebAuthn) · SRI & `Permissions-Policy`
- **핵심 정의**: 도메인 바인딩 공개키 인증 **Passkeys**, CDN 변조 차단 해시 검증 **`integrity`(SRI)**, 그리고 브라우저 하드웨어 API 권한을 잠그는 **`Permissions-Policy`** 헤더입니다.
- **동작 원리**: WebAuthn은 브라우저가 실제 오리진을 검증해 서명하므로 피싱 사이트에서 인증이 불가능하며, SRI는 CDN 해킹 시 변조된 JS 실행을 거부합니다.
- **실전/시험 함정**: SRI 사용 시 외부 `<script>` 태그에 `crossorigin="anonymous"`가 빠지면 해시 검증이 실패해 스크립트 로드가 차단됩니다.


### 4.12 Layout Thrashing (Forced Synchronous Layout)
- **핵심 정의**: JS 루프 안에서 DOM 스타일 변경(Write) 직후 요소 크기/위치(`offsetWidth`, `getBoundingClientRect()`)를 읽어(Read) 브라우저가 매 반복마다 동기 레이아웃을 강제 재계산하는 성능 버그입니다.
- **동작 원리**: 모든 기하 Read 작업을 먼저 일괄 실행해 배열에 모은 뒤 `requestAnimationFrame` 내부에서 Write 작업을 일괄 처리해 Layout을 1회로 줄입니다.
- **실전/시험 함정**: `getComputedStyle()`의 기하 관련 속성이나 `scrollTop`/`clientHeight` 읽기 역시 변경 직후 호출하면 즉시 Forced Reflow를 유발합니다.

### 4.13 `requestAnimationFrame` vs `scheduler.postTask()`
- **핵심 정의**: 다음 리페인트 직전(보통 60/120Hz 주기)에 시각 업데이트를 맞추는 `rAF`와, 작업 중요도(`user-blocking`, `user-visible`, `background`)를 지정해 스케줄링하는 Prioritized Task API입니다.
- **동작 원리**: 백그라운드 분석/프리페칭을 `scheduler.postTask(fn, { priority: 'background' })`로 보내면 사용자 인터랙션이 절대 방해받지 않습니다.
- **실전/시험 함정**: `rAF`는 탭이 백그라운드로 가면 자동으로 일시 정지되며, 내부에 무거운 연산을 넣으면 해당 프레임 INP Presentation Delay가 늘어납니다.

### 4.14 Service Worker (`Cache-First` · `Stale-While-Revalidate` · `Network-First`)
- **핵심 정의**: 브라우저와 네트워크 사이에서 동작하는 프로그래밍 가능한 클라이언트 프록시 워커로, 오프라인 지원과 맞춤형 리소스 캐싱 전략을 구현합니다.
- **동작 원리**: 해시된 정적 자산은 `Cache-First`, 준실시간 데이터는 `Stale-While-Revalidate`, HTML 문서는 `Network-First` 전략을 조합합니다.
- **실전/시험 함정**: Service Worker `fetch` 핸들러가 단순 패스스루라도 기동 지연(Navigation Preload 미설정 시)이 생길 수 있으므로 `navigationPreload.enable()`을 검토하세요.

### 4.15 HTML Preload Scanner (투기적 파서)
- **핵심 정의**: 메인 HTML 파서가 동기 `<script>` 등에 막혀 있더라도 백그라운드에서 나머지 HTML 마크업을 훑어 `<img>`, `<link>`, `<script>` URL을 미리 병렬 다운로드하는 브라우저 최적화 엔진입니다.
- **동작 원리**: 초기 HTML 응답에 직렬로 노출된 리소스를 파싱 완료 전부터 선행 수신해 네트워크 워터폴을 없앱니다.
- **실전/시험 함정**: JS 실행 후 `innerHTML`이나 CSR 컴포넌트로 이미지를 동적 생성하면 Preload Scanner가 완전히 눈이 멀어 LCP Load Delay가 폭증합니다.

### 4.16 `:user-invalid` & `:user-valid` 의사 클래스
- **핵심 정의**: 사용자가 폼 필드를 실제로 수정하거나 상호작용한 이후에만 유효성 오류/성공 스타일을 적용하는 모던 CSS 폼 상태 선택자입니다.
- **동작 원리**: 페이지 로드 직후 빈 `required` 필드를 빨갛게 칠해 UX를 해치는 기존 `:invalid`의 단점을 JS `touched` 상태 없이 해결합니다.
- **실전/시험 함정**: `:has(:user-invalid)`와 결합하면 전체 폼 그룹 라벨 강조 및 제출 버튼 스타일 제어를 CSS만으로 구현할 수 있습니다.

### 4.17 `overflow: clip` vs `overflow: hidden`
- **핵심 정의**: 넘치는 콘텐츠를 시각적으로 자르되 새로운 스크롤 컨테이너(Scroll Container)를 생성하지 않는 **`overflow: clip`**과, 스크롤 컨테이너를 생성하는 `overflow: hidden`입니다.
- **동작 원리**: `overflow: clip`은 `position: sticky` 고정 동작과 Scroll-Driven Animations(`view()`/`scroll()`) 전파를 깨뜨리지 않고 깔끔하게 넘침만 잘라냅니다.
- **실전/시험 함정**: 부모 카드에 `overflow: hidden`을 쓰면 내부 `position: sticky` 헤더가 전혀 붙지 않거나 `overflow-clip-margin` 확장이 불가능합니다.

### 4.18 `text-wrap: balance` & `text-wrap: pretty`
- **핵심 정의**: 제목 줄바꿈 시 마지막 줄에 단어 하나만 덜렁 남는 현상(Orphan/Widow)을 막고 각 줄 너비를 균등하게 맞추는 모던 CSS 타이포그래피 속성입니다.
- **동작 원리**: 제목(`h1~h3`)에는 최대 줄 수 제한(보통 6줄 이하) 내에서 균형을 맞추는 `balance`, 긴 본문 문단 마지막 줄의 외톨이 단어만 정리하는 데는 `pretty`를 씁니다.
- **실전/시험 함정**: `text-wrap: balance`를 수백 줄짜리 긴 본문 전체에 걸면 브라우저 줄바꿈 연산 비용 때문에 무시되거나 레이아웃 성능에 불리합니다.

### 4.19 `color-mix()` & Relative Color Syntax (`oklch(from ...)`)
- **핵심 정의**: CSS 런타임에서 두 색상을 지정된 색 공간(`in oklch`)으로 혼합하는 `color-mix()`와, 기존 CSS 변수 색상의 명도/채도/투명도만 변형하는 상대 색상 구문입니다.
- **동작 원리**: `background: oklch(from var(--brand) calc(l - 0.1) c h / 90%);`처럼 1개 브랜드 토큰만으로 호버·포커스·반투명 팔레트를 자동 파생합니다.
- **실전/시험 함정**: RGB/sRGB 공간에서 보간하면 중간색이 탁한 회색으로 변할 수 있으므로 반드시 `in oklch` 또는 `in oklab` 색 공간을 지정하세요.

### 4.20 `ResizeObserver` vs `IntersectionObserver`
- **핵심 정의**: 요소의 기하 크기 변화를 비동기 감시하는 `ResizeObserver`와, 뷰포트(또는 루트 컨테이너)와의 교차 여부를 비동기 감시하는 `IntersectionObserver`입니다.
- **동작 원리**: 메인 스레드 `scroll` 이벤트 폴링이나 `getBoundingClientRect()` 강제 레이아웃 호출 없이 브라우저가 최적 시점에 콜백을 전달합니다.
- **실전/시험 함정**: 컴포넌트 언마운트 시 `observer.disconnect()`를 누락하면 관찰 대상 DOM 요소가 메모리에서 해제되지 않는 Detached DOM 누수가 발생합니다.

### 4.21 Focus Trapping & `aria-hidden="true"` vs `inert`
- **핵심 정의**: 모달이 열렸을 때 키보드 `Tab` 순환을 모달 내부로 가두고 배경 스크린리더 탐색을 막는 접근성 격리 기법입니다.
- **동작 원리**: 수십 줄의 JS `keydown` Tab 가로채기 + 배경 모든 형제 노드에 `aria-hidden="true"` 수동 토글 대신 네이티브 **`<dialog>.showModal()`** 또는 배경에 **`inert`** 속성을 선언합니다.
- **실전/시험 함정**: `aria-hidden="true"`만 배경에 걸면 스크린리더는 숨겨지지만 키보드 `Tab`은 여전히 배경 버튼으로 들어가 포커스 불일치가 발생합니다(`inert`는 둘 다 차단!).

### 4.22 Cross-Origin Isolation (`COOP` · `COEP` · `CORP`)
- **핵심 정의**: Spectre 같은 부채널 공격으로부터 프로세스 격리를 보장해 `SharedArrayBuffer`와 고정밀 타이머를 여는 HTTP 보안 헤더 조합입니다.
- **동작 원리**: `Cross-Origin-Opener-Policy: same-origin`과 `Cross-Origin-Embedder-Policy: require-corp`를 함께 응답해야 `window.crossOriginIsolated === true`가 됩니다.
- **실전/시험 함정**: `COEP: require-corp`를 켜면 페이지 내 모든 외부 CDN 이미지/스크립트도 `Cross-Origin-Resource-Policy: cross-origin` 또는 CORS 헤더를 보내야 로드되므로(`credentialless` 대안 검토) 주의가 필요합니다.

### 4.23 `AVIF` vs `WebP` vs `JPEG XL` 이미지 코덱
- **핵심 정의**: 차세대 손실/무손실 웹 이미지 포맷으로, `WebP`는 JPEG 대비 약 25~35%, `AVIF`는 AV1 기반으로 JPEG 대비 **약 50%+ 크기 절감**과 HDR/투명도를 지원합니다.
- **동작 원리**: `<picture>` 내 `<source type="image/avif">` → `<source type="image/webp">` → `<img src="fallback.jpg">` 순서로 선언해 지원 브라우저에 최소 바이트를 전송합니다.
- **실전/시험 함정**: 동적 업로드 시 고해상도 AVIF 인코딩 CPU 비용은 JPEG보다 크므로 CDN 이미지 변환 파이프라인이나 백그라운드 사전 변환을 권장합니다.

### 4.24 HTTP `103 Early Hints` vs `Link` Preload Header
- **핵심 정의**: 최종 200 HTML 응답이 준비되기 전 먼저 보내는 비최종 `103` 응답과, 일반 200 HTTP 응답 헤더에 포함하는 `Link: </style.css>; rel=preload; as=style`입니다.
- **동작 원리**: 200 응답 헤더 `Link`는 HTML 파싱 직전에 발견되는 수준이지만, `103 Early Hints`는 서버 DB 연산 중(TTFB 대기 시간)에 이미 클라이언트가 CSS/이미지를 받기 시작하게 만듭니다.
- **실전/시험 함정**: `103` 응답을 보냈는데 실제 200 응답이 리다이렉트(301/302)되거나 오류(404/500)가 나면 사전 로드 자원이 낭비되므로 캐시 가능한 정상 200 경로에 정확히 매칭해야 합니다.

### 4.25 `PerformanceLongAnimationFrameTiming` (`blockingDuration` · `styleAndLayoutStart`)
- **핵심 정의**: LoAF API 엔트리가 제공하는 세부 타이밍 필드로, 50ms 초과 프레임 중 실제 입력 차단 시간(`blockingDuration`)과 스타일/레이아웃 진입 시점(`styleAndLayoutStart`)을 구분해 줍니다.
- **동작 원리**: `styleAndLayoutStart` 이후 시간이 길다면 JS 연산이 아니라 **과도한 DOM 크기나 Layout Thrashing**이 원인임을 즉시 판별할 수 있습니다.
- **실전/시험 함정**: INP 디버깅 시 LoAF `scripts` 배열만 보고 JS 최적화만 하다가 정작 `styleAndLayoutStart` 이후 Presentation Delay(3,000개 DOM) 병목을 놓치는 실수를 피해야 합니다.


### 4.26 `Intl.DateTimeFormat` / `Temporal` vs 레거시 날짜 라이브러리
- **핵심 정의**: 번들 크기 0KB로 다국어 날짜·숫자·통화·상대 시간을 포맷팅하는 브라우저 내장 `Intl` API 및 차세대 시간 API입니다.
- **동작 원리**: `moment.js`처럼 수십 KB 로케일 데이터를 JS 번들에 싣지 않고 브라우저 내장 ICU 데이터를 직접 활용합니다.
- **실전/시험 함정**: 매 루프마다 `new Intl.DateTimeFormat(...)` 인스턴스를 새로 생성하면 느리므로 포맷터 객체를 1회 생성해 재사용해야 합니다.

### 4.27 CSS-in-JS 런타임 오버헤드 vs Zero-Runtime CSS
- **핵심 정의**: 컴포넌트 렌더링마다 JS로 CSS 규칙 문자열을 생성·주입하는 런타임 CSS-in-JS의 INP/하이드레이션 비용을 제거하고 빌드 타임 정적 CSS 또는 네이티브 CSS 변수로 전환하는 아키텍처입니다.
- **동작 원리**: React Server Components(RSC) 및 Streaming SSR 환경에서는 JS 실행에 의존하는 런타임 스타일 주입이 지연과 번들 크기를 키우므로 `@layer` + CSS Modules / Vanilla Extract / Tailwind 등 정적 추출이 유리합니다.
- **실전/시험 함정**: 수천 개 리스트 행을 렌더링할 때 매 행마다 동적 `<style>` 규칙을 생성하면 Recalculate Style 비용이 폭발해 INP가 악화됩니다.

### 4.28 `navigator.scheduling.isInputPending()`
- **핵심 정의**: 메인 스레드에서 긴 루프 작업을 분할 실행하는 도중 **사용자의 클릭·터치·키 입력이 큐에 대기 중인지 즉시 확인**할 수 있는 브라우저 스케줄링 API입니다.
- **동작 원리**: `scheduler.yield()`와 결합해 평상시엔 35~50ms 청크로 빠르게 돌리다가 `isInputPending() === true`가 감지되는 순간 즉시 양보합니다.
- **실전/시험 함정**: 아직 모든 브라우저(Safari 등)가 지원하지 않으므로 옵셔널 체이닝(`navigator.scheduling?.isInputPending?.()`) 및 시간 예산(`performance.now()`) 폴백을 함께 써야 합니다.

### 4.29 `rel="noopener"` & Tabnabbing 방어
- **핵심 정의**: 새 탭(`target="_blank"`)으로 연 외부 페이지가 `window.opener` 참조를 통해 원본 페이지를 조작(Tabnabbing)하거나 동일 프로세스 메인 스레드를 공유해 성능을 저하시키는 것을 막는 링크 속성입니다.
- **동작 원리**: 최신 브라우저는 `target="_blank"`에 기본적으로 `noopener`를 적용하나, 구형 호환 및 명시적 보안 감사 준수를 위해 `rel="noopener noreferrer"`를 권장합니다.
- **실전/시험 함정**: 외부 링크 클릭 후에도 `window.opener`가 살아있으면 두 탭이 같은 렌더러 프로세스 스레드에 묶여 INP가 동반 저하될 수 있습니다.

### 4.30 `SVGO` & SVG Sprite (`<use href>`)
- **핵심 정의**: SVG 파일에서 불필요한 에디터 메타데이터·주석·소수점을 압축하는 **SVGO**와, 반복 UI 아이콘을 하나의 캐시 가능한 파일로 묶어 참조하는 **SVG Sprite** 패턴입니다.
- **동작 원리**: `<svg><use href="/icons.svg#cart" /></svg>`로 수십 개 아이콘의 DOM 노드 수와 JS 번들 크기를 0에 가깝게 유지합니다.
- **실전/시험 함정**: 50종 UI 아이콘을 React/Vue JSX 컴포넌트로 만들어 메인 JS 번들에 인라인하면 초기 JS 파싱 크기와 DOM 노드 수가 불필요하게 급증합니다.
