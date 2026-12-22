# Domain 1: Core Web Vitals (LCP · INP · CLS · Measurement) (30%)

> **핵심 목표**: Google 검색 랭킹과 실제 사용자 체감 품질을 결정짓는 **Core Web Vitals 3대 지표(LCP <= 2.5s · INP <= 200ms · CLS <= 0.1)**와 출발선 지표 **TTFB <= 800ms**를 브라우저 내부 렌더링 메커니즘 수준에서 분해합니다. LCP 4단계 처방, `scheduler.yield()` 및 **LoAF API**, `size-adjust` 폰트 메트릭 일치, **Bfcache**, **Speculation Rules API**, 그리고 **CrUX vs Lighthouse 괴리 분석**을 실전 코드와 함께 완벽히 정복합니다.

---

## 1. LCP (Largest Contentful Paint <= 2.5s) 4단계 정밀 최적화

LCP는 페이지가 내비게이션을 시작한 시점부터 뷰포트 내에 보이는 **가장 큰 이미지(`<img>`, `<svg>` 내부 `<image>`, CSS `background-image`) 또는 텍스트 블록(문단/제목)**이 화면에 페인트되는 시간입니다.

### 1.1 Google 공식 LCP 4대 하위 단계(Sub-parts) 분해

```
[Navigation Start] ────▶ [TTFB] ────▶ [Load Delay] ────▶ [Load Time] ────▶ [Render Delay] ────▶ [LCP Paint!]
                         (<=40%)        (<=10%)            (<=40%)            (<=10%)
                     첫 바이트 도착   HTML서 이미지 발견   이미지 바이트 전송   JS/CSS 블로킹 대기
```

LCP가 4.2초가 나왔다면 무작정 이미지만 WebP로 줄이지 말고 반드시 4개 구간 중 어디가 비정상인지 먼저 분해해야 합니다:

| LCP 하위 단계 | 목표 비중 | 지연되는 전형적 원인 | 정확한 엔지니어링 처방 |
| :--- | :---: | :--- | :--- |
| **1. TTFB** | <= 40% (~0.8s) | 다중 리다이렉트, 느린 SSR DB 쿼리, CDN 캐시 미스 | CDN Edge 캐싱(`s-maxage`), Streaming SSR, UTM 파라미터 캐시 키 제외 |
| **2. Resource Load Delay** | <= 10% (~0.2s) | **JS 실행 후 `<img>` 동적 생성(CSR)**, CSS `background-image` 은닉, **`loading="lazy"` 오남용** | **초기 HTML에 `<img>` 직접 배치** + **`fetchpriority="high"`** + CSS 배경 시 `<link rel="preload">` |
| **3. Resource Load Time** | <= 40% (~0.8s) | 비압축 4MB PNG/JPEG, 모바일에 4K 데스크톱 이미지 전송 | **AVIF / WebP `<picture>`** + `srcset`/`sizes` + **103 Early Hints** |
| **4. Element Render Delay** | <= 10% (~0.2s) | 거대한 Render-blocking CSS, `<head>` 동기 JS, CSR 하이드레이션 대기 | Critical CSS 인라인 + 비핵심 CSS 분리 + `<script defer>` + **SSR/SSG** |

### 1.2 히어로 LCP 이미지 HTML 정석 마크업

```html
<head>
  <!-- 외부 이미지 CDN이라면 Preconnect로 TCP/TLS 3-RTT 사전 완료 (crossorigin 일치 주의) -->
  <link rel="preconnect" href="https://cdn.example.com" crossorigin>
  <!-- 만약 LCP 이미지가 CSS background-image라면 반드시 preload + fetchpriority="high" 필수! -->
</head>
<body>
  <!-- ✅ 정석: 초기 HTML <img> 직접 노출 + fetchpriority="high" + width/height 공간 예약 + lazy 절대 금지! -->
  <picture>
    <source type="image/avif" srcset="/hero-640.avif 640w, /hero-1280.avif 1280w" sizes="(max-width: 768px) 100vw, 1280px">
    <source type="image/webp" srcset="/hero-640.webp 640w, /hero-1280.webp 1280w" sizes="(max-width: 768px) 100vw, 1280px">
    <img
      src="/hero-1280.jpg"
      alt="메인 히어로 배너"
      width="1280"
      height="720"
      fetchpriority="high"
      decoding="sync"
      style="max-width: 100%; height: auto;"
    >
  </picture>
</body>
```

> **🎯 실전/시험 함정 (`loading="lazy"` & `decoding="async"`)**:
> 1. **첫 화면(Above-the-fold) LCP 이미지에 `loading="lazy"`를 달면**: 브라우저는 HTML 파싱 시점에 이미지를 다운로드하지 않고 레이아웃 계산 후 뷰포트 교차 여부를 판정한 뒤에야 다운로드를 시작합니다. Google 실측 통계에서 `loading="lazy"`가 붙은 LCP 이미지는 평균 수백 ms~1초 이상 LCP가 악화됩니다! **`loading="lazy"`는 오직 뷰포트 아래(Below-the-fold) 이미지에만 사용하세요.**
> 2. **`fetchpriority="high"` vs `<link rel="preload">`**: 초기 HTML `<img>`에 이미 존재한다면 `preload` 없이도 Preload Scanner가 즉시 찾으므로 `fetchpriority="high"`만 추가해 우선순위를 High로 끌어올리는 것이 가장 깔끔합니다. (`preload`는 `background-image`나 폰트처럼 HTML 파서가 늦게 발견하는 자원에 사용.)

---

## 2. INP (Interaction to Next Paint <= 200ms) & LoAF 정복

**INP**는 사용자가 페이지를 방문해 떠날 때까지 수행한 **모든 클릭, 터치 탭, 키보드 입력 중 가장 오래 걸린 인터랙션(이상치 제외 98th percentile 기준, 사이트 전체 평가는 p75 <= 200ms)**을 측정합니다.

### 2.1 INP 3대 구성 구간 해부

```
[사용자 클릭/키 입력]
   ├── 1. Input Delay         : 메인 스레드가 이전 Long Task(>50ms)를 실행하느라 이벤트 핸들러 시작을 기다린 시간
   ├── 2. Processing Duration : 등록된 JS 이벤트 핸들러(click, keydown, React setState) 실행 시간
   └── 3. Presentation Delay  : JS 종료 후 브라우저가 Recalculate Style → Layout → Paint → Composite로 다음 프레임을 그리는 시간
[다음 프레임 화면 페인트 (Next Paint!)]
```

* **왜 과거의 FID 최적화만으로는 INP를 못 잡는가?**:
  - FID는 오직 *첫 번째 클릭 1회*의 **Input Delay**만 측정하고, 핸들러 자체 실행 시간(`Processing Duration`)과 DOM 렌더링(`Presentation Delay`)은 무시했습니다.
  - 반면 INP는 **페이지 체류 중 모든 인터랙션**의 **전체 3구간 합계**를 측정하므로, 초기 로딩이 끝난 뒤 필터 버튼 클릭 시 2,000개 DOM이 재계산되어 400ms가 걸리면 INP가 즉시 '나쁨/개선 필요'로 떨어집니다.

### 2.2 Long Task(>50ms) 분할: `scheduler.yield()` vs `setTimeout(0)`

메인 스레드에서 250ms짜리 동기 작업(예: 대용량 목록 초기화, 복잡한 검증 루프)을 한 번에 돌리면 그사이 들어온 클릭은 최대 250ms 동안 Input Delay에 갇힙니다. 이를 50ms 이하 청크로 쪼개 메인 스레드에 양보(Yield)해야 합니다.

```javascript
// 유틸리티: 최신 scheduler.yield() 우선 사용, 미지원 브라우저만 setTimeout(0) 폴백
function yieldToMain() {
  if (globalThis.scheduler?.yield) {
    return globalThis.scheduler.yield();
  }
  return new Promise((resolve) => setTimeout(resolve, 0));
}

async function processLargeDataset(items) {
  let deadline = performance.now() + 35; // 50ms Long Task 임계치보다 여유 있게 35ms 예산 설정

  for (const item of items) {
    heavySyncWork(item);

    // 입력 이벤트가 대기 중(isInputPending)이거나 시간 예산 초과 시 즉시 양보!
    if (navigator.scheduling?.isInputPending?.() || performance.now() >= deadline) {
      await yieldToMain();
      deadline = performance.now() + 35;
    }
  }
}
```

* **`scheduler.yield()`가 `setTimeout(0)`보다 압도적으로 우월한 이유**:
  - `setTimeout(0)`으로 양보하면 내 작업의 뒷부분이 브라우저 태스크 큐 **맨 끝(Back of the Queue)**으로 밀려, 그사이 대기하던 서드파티 광고/분석 스크립트가 먼저 실행되어 내 작업 완료가 지연됩니다.
  - 반면 **`scheduler.yield()`**는 사용자 입력과 렌더링 프레임이 먼저 처리되도록 양보하면서도, 내 작업의 남은 컨티뉴에이션은 **우선순위를 보존해 다른 일반 백그라운드 태스크보다 먼저** 재개됩니다!

### 2.3 즉각적 시각 피드백 분리 패턴 (rAF + Yield)

사용자가 "주문 제출"이나 "대형 표 필터 적용"을 클릭했을 때 300ms짜리 상태 변경/저장 로직이 한꺼번에 돌면 버튼 눌림 피드백조차 화면에 안 그려집니다.
```javascript
saveBtn.addEventListener('click', async () => {
  // 1) 즉시 가벼운 UI 상태만 변경 → 다음 프레임(16ms 내)에 로딩 스피너/눌림 표시가 페인트됨!
  saveBtn.disabled = true;
  spinner.hidden = false;

  // 2) 다음 페인트까지 양보 후 무거운 작업 실행 (INP 측정 지점은 스피너가 그려진 직후 종료!)
  await yieldToMain();
  await heavyClientValidationAndAnalytics();
});
```
*(주의: `requestAnimationFrame(cb)` 내부에 무거운 작업을 넣으면 페인트 **직전**에 실행되어 오히려 해당 프레임의 Presentation Delay가 늘어납니다! 페인트 이후로 미루려면 `yieldToMain()` 또는 `rAF` 안의 `setTimeout(0)`을 씁니다.)*

### 2.4 LoAF (Long Animation Frames API) — 현장에서 범인 스크립트 특정하기

기존 `longtask` PerformanceObserver는 50ms 이상 걸렸다는 사실만 알리고 **어떤 스크립트/함수가 원인인지, Style/Layout 렌더링 지연 때문인지** 알려주지 못했습니다. 최신 **LoAF API**는 렌더링 단계 포함 전체 프레임 지연(>50ms)과 정확한 원인 스크립트(`scripts`)를 제공합니다:

```javascript
const loafObserver = new PerformanceObserver((list) => {
  for (const entry of list.getEntries()) {
    if (entry.duration > 100 && entry.blockingDuration > 50) {
      // entry.styleAndLayoutStart 등으로 렌더링 병목 vs 스크립트 병목 구분!
      const culprits = entry.scripts.map((s) => ({
        url: s.sourceURL,
        fn: s.sourceFunctionName,
        invoker: s.invoker,          // 예: "BUTTON#checkout.onclick"
        duration: Math.round(s.duration),
      }));
      sendRumTelemetry({ type: 'loaf', duration: entry.duration, culprits });
    }
  }
});
loafObserver.observe({ type: 'long-animation-frame', buffered: true });
```
*(참고: 서드파티 크로스 오리진 스크립트의 상세 `sourceURL`/`sourceFunctionName`을 보려면 해당 CDN 응답에 `Timing-Allow-Origin: *` 헤더가 필요합니다.)*

---

## 3. CLS (Cumulative Layout Shift <= 0.1) 제로화 아키텍처

**CLS**는 페이지 수명 동안 발생한 예기치 않은 레이아웃 이동 점수(`Impact Fraction × Distance Fraction`)를 **최대 5초 세션 윈도우(간격 1초 미만 연속 이동 그룹) 중 최댓값**으로 계산합니다.

### 3.1 CLS 4대 주범과 완벽한 방어 패턴

1. **크기 미지정 이미지/비디오/광고 슬롯**:
   - 모든 `<img>`/`<video>`에 HTML `width`·`height` 속성을 명시하고 CSS `img { max-width: 100%; height: auto; }`를 적용하면 브라우저가 이미지 다운로드 전 종횡비(`aspect-ratio`)를 계산해 정확한 높이를 예약합니다.
   - 비동기 광고 배너/동적 배지는 `min-height: 250px;` 또는 `aspect-ratio: 16 / 9;`로 빈 슬롯 크기를 고정하고, 위쪽 DOM에 공지 배너를 밀어 넣기(`prepend`) 대신 **오버레이(`position: fixed` / `popover`)** 또는 **사전 예약 영역**을 씁니다.
2. **웹 폰트 FOUT/FOIT 및 글자 크기 불일치**:
   ```css
   @font-face {
     font-family: 'CustomSans-Fallback';
     src: local('Apple SD Gothic Neo'), local('Malgun Gothic'), local('Arial');
     size-adjust: 104%;       /* 웹 폰트와 폴백 폰트의 글자 폭/줄바꿈 일치! */
     ascent-override: 92%;
     descent-override: 22%;
   }
   body { font-family: 'CustomSans', 'CustomSans-Fallback', sans-serif; }
   ```
   - `font-display: optional`은 아주 짧은 100ms 블록 기간 내 폰트가 캐시/로드되지 않으면 폴백을 유지해 **CLS를 0**으로 만들며, `font-display: swap`을 써야 할 때는 위 **`size-adjust` + `ascent/descent-override`**로 폴백 폰트 박스와 웹 폰트 박스 크기를 일치시켜 교체 시 문단 밀림을 제거합니다.
3. **Layout 유발 애니메이션 vs Compositor-only 애니메이션**:
   - 절대 금지: `top`, `left`, `width`, `height`, `margin`, `padding` 애니메이션 → 매 프레임 Layout+Paint 재실행 & CLS 유발!
   - 필수 정답: GPU 컴포지터 스레드 전용 **`transform: translate3d(...) / scale(...)`** 및 **`opacity`**만 애니메이션!
4. **500ms 사용자 입력 유예 규칙 (`hadRecentInput`)**:
   - 사용자가 버튼이나 아코디언을 클릭한 직후 **500ms 이내**에 발생한 레이아웃 변화는 예상된 반응으로 간주해 CLS 점수에서 면제됩니다. 단, 클릭 후 느린 API 응답을 기다리다 **600ms 뒤에 화면이 확 밀리면** CLS로 그대로 감점되므로 즉시 스켈레톤/예약 높이를 확보해야 합니다!

### 3.2 Bfcache (Back/Forward Cache) — 뒤로 가기 즉시 복원의 비밀

사용자가 목록 페이지 → 상품 상세 → 브라우저 '뒤로 가기'를 누를 때, **Bfcache**가 활성화되어 있으면 네트워크 요청이나 JS 재실행 없이 메모리 스냅샷에서 페이지를 **0ms에 복원**해 LCP/CLS/TTFB가 사실상 `0`이 됩니다.
* **Bfcache를 깨뜨리는 3대 실수 (시험 최빈출)**:
  1. HTML 응답에 **`Cache-Control: no-store`** 헤더 사용 → 모든 브라우저에서 Bfcache 즉시 차단! (`no-cache` + ETag로 대체 필요)
  2. **`window.addEventListener('unload', ...)`** 리스너 등록 → 반드시 **`pagehide`** 또는 **`visibilitychange`** 이벤트로 교체!
  3. 페이지 이탈 시 열려 있는 IndexedDB 트랜잭션, WebSocket, WebLock 미정리 (`pagehide`에서 닫고 `pageshow`의 `event.persisted === true`일 때 재연결).

---

## 4. Field(CrUX) vs Lab(Lighthouse) · TTFB & Speculation Rules

### 4.1 Field Data (CrUX p75) vs Lab Data (Lighthouse) 비교

| 구분 | Field Data (CrUX · RUM) | Lab Data (Lighthouse · WebPageTest) |
| :--- | :--- | :--- |
| **데이터 원천** | 실제 전 세계 Chrome 사용자의 28일 롤링 실측값 (**75th Percentile 기준**) | 통제된 단일 시뮬레이션 기기/네트워크 환경 |
| **측정 가능 지표** | **LCP, INP, CLS, TTFB, FCP** (실제 클릭·스크롤·Bfcache·로그인 상태 반영) | LCP, CLS, FCP, TTFB, **TBT (Total Blocking Time)** *(INP 직접 측정 불가!)* |
| **주요 역할** | Google 검색 랭킹 판정, 실제 비즈니스 UX 진실 원천 | 배포 전 CI 회귀 감지, 재현 가능한 폭포수(Waterfall) 디버깅 |

* **왜 Lighthouse는 98점인데 CrUX INP가 나쁨(400ms)으로 나올까?**: Lighthouse는 기본 로드만 실행하고 사용자의 복잡한 필터 클릭·스크롤 인터랙션을 수행하지 않기 때문에 **TBT만 보고 INP를 놓칩니다**. 또한 실제 사용자의 저사양 Android 폰, 로그인 후 무거운 대시보드 상태, 서드파티 광고 지연이 반영되기 때문입니다.

### 4.2 Speculation Rules API — MPA 제로 레이턴시 Prerender

구형 `<link rel="prefetch">`는 하위 리소스만 받거나 구버전으로 폐기되고, JS 기반 스파(SPA) 전환은 번들 크기가 커집니다. 최신 **Speculation Rules API**는 MPA에서도 다음 페이지를 백그라운드에 사전 렌더링(`prerender`)해 클릭 즉시 0ms 전환을 구현합니다:

```html
<script type="speculationrules">
{
  "prerender": [
    {
      "where": {
        "and": [
          { "href_matches": "/products/*" },
          { "not": { "href_matches": "/logout" } }
        ]
      },
      "eagerness": "moderate"
    }
  ]
}
</script>
```
* **`eagerness` 3단계**: `immediate`(즉시 — 과도한 대역폭/CPU 소모 주의), **`moderate`(링크 위 200ms 호버 시 — 가장 균형 잡힌 권장값)**, `conservative`(포인터 다운/터치 시작 시).
* **중복 분석/결제 방지 가드**: Prerender된 페이지에서 사용자가 실제로 탭을 열기 전에 페이지뷰 분석 비콘이 쏘아지면 안 되므로, `if (document.prerendering) { document.addEventListener('prerenderingchange', trackPageView, { once: true }); }` 가드를 적용해야 합니다.

### 4.3 `web-vitals` Attribution + `sendBeacon` RUM 수집

```javascript
import { onLCP, onINP, onCLS } from 'web-vitals/attribution';

function sendToAnalytics(metric) {
  const body = JSON.stringify({
    name: metric.name,
    value: metric.value,
    rating: metric.rating,
    // Attribution build 핵심: "왜 느린지" 정확한 DOM 요소/서브파트 포함!
    target: metric.attribution?.element || metric.attribution?.interactionTarget || metric.attribution?.largestShiftTarget,
    subParts: metric.attribution,
  });
  navigator.sendBeacon('/rum-collect', body);
}

onLCP(sendToAnalytics);
onINP(sendToAnalytics);
onCLS(sendToAnalytics);
```

---

## 5. Domain 1 실전 시험 함정 요약 6선

1. **히어로 배너 `<img>`가 크고 무거워서 다른 이미지들과 함께 일괄 `loading="lazy"`를 붙였더니 LCP가 1.8초에서 3.2초로 느려졌다** → Above-the-fold LCP 이미지에는 절대 `loading="lazy"`를 쓰지 말고 **`fetchpriority="high"`**를 적용하세요.
2. **INP를 개선하려고 클릭 핸들러 안에 있던 무거운 200ms 연산을 `requestAnimationFrame(() => heavyWork())`로 감쌌는데 INP가 여전히 250ms다** → `rAF`는 **다음 페인트 직전**에 실행되므로 Presentation Delay에 그대로 합산됩니다! UI 상태만 먼저 바꾸고 **`await scheduler.yield()`**로 양보한 뒤 실행해야 페인트가 먼저 나갑니다.
3. **웹 폰트에 `font-display: swap`을 적용했더니 글자는 빨리 뜨지만 웹 폰트가 도착하는 순간 본문 전체가 아래로 3줄 밀리며 CLS가 0.25로 튀었다** → `@font-face` 폴백 폰트에 **`size-adjust` / `ascent-override` / `descent-override`**를 설정하거나 `font-display: optional`을 사용하세요.
4. **로그인/보안 때문에 모든 HTML 페이지 응답 헤더에 `Cache-Control: no-store`를 일괄 적용했더니 뒤로 가기 시 매번 전체 화면이 처음부터 새로 로딩된다** → `no-store`는 **Bfcache**를 전면 파괴합니다! 인증 개인화 페이지가 아닌 일반 탐색 페이지는 `no-cache`(+ ETag)를 사용하고 `unload` 리스너를 `pagehide`로 교체하세요.
5. **Lighthouse CI에서 Performance 100점과 TBT 20ms가 나왔으니 실제 사용자 INP도 200ms 이하일 것이라고 보고했다** → Lighthouse는 사용자 클릭 인터랙션을 수행하지 않아 **INP를 측정할 수 없습니다**. 반드시 **CrUX 또는 `web-vitals/attribution` + LoAF RUM**으로 검증해야 합니다.
6. **Speculation Rules로 목록 내 상품 링크 100개에 `"eagerness": "immediate"`를 걸었더니 서버 트래픽이 10배 폭증하고 저사양 모바일 브라우저가 느려졌다** → `"eagerness": "moderate"`(호버 시 트리거)로 제한하고 Chrome의 동시 Prerender 상한 내에서 핵심 내비게이션만 타기팅하세요.


---

## 6. 심화 실전 Lab: Chrome DevTools Performance Trace · TBT vs INP & Early Hints 검증

실제 프로덕션 트래픽과 개발 환경(DevTools)에서 Core Web Vitals 병목을 수치로 재현하고 배포 전 CI 게이트로 차단하는 실전 워크플로우입니다.

### 6.1 DevTools Performance 패널 & Lighthouse CI 성능 예산(Performance Budget)

```json
// lighthouserc.json — CI/CD PR 병합 전 성능 회귀 자동 차단 예산
{
  "ci": {
    "assert": {
      "assertions": {
        "largest-contentful-paint": ["error", { "maxNumericValue": 2500 }],
        "cumulative-layout-shift": ["error", { "maxNumericValue": 0.1 }],
        "total-blocking-time": ["error", { "maxNumericValue": 200 }],
        "server-response-time": ["warn", { "maxNumericValue": 600 }],
        "resource-summary:script:size": ["error", { "maxNumericValue": 250000 }],
        "uses-rel-preload": "off"
      }
    }
  }
}
```

### 6.2 실시간 `PerformanceObserver` 통합 진단 스니펫 (LCP · CLS · INP 동시 디버깅)

브라우저 콘솔이나 스테이징 디버그 모드에서 별도 확장 프로그램 없이 즉시 원인을 짚어내는 원스톱 스니펫입니다:

```javascript
// 1) LCP 후보 변화 실시간 로깅 (왜 최종 LCP 요소가 늦게 교체되었는가?)
new PerformanceObserver((list) => {
  const entries = list.getEntries();
  const last = entries[entries.length - 1];
  console.log('[LCP]', Math.round(last.startTime), 'ms', last.element, last.url || '(text)');
}).observe({ type: 'largest-contentful-paint', buffered: true });

// 2) CLS 발생 시점마다 어떤 노드가 얼마나 밀렸는지 즉시 출력!
new PerformanceObserver((list) => {
  for (const entry of list.getEntries()) {
    if (!entry.hadRecentInput) {
      console.warn('[CLS]', entry.value.toFixed(4), entry.sources.map((s) => s.node));
    }
  }
}).observe({ type: 'layout-shift', buffered: true });

// 3) Event Timing API: INP 200ms 초과 인터랙션의 3구간 분해 출력
new PerformanceObserver((list) => {
  for (const entry of list.getEntries()) {
    if (entry.duration > 150) {
      const inputDelay = entry.processingStart - entry.startTime;
      const procTime = entry.processingEnd - entry.processingStart;
      const presentDelay = entry.startTime + entry.duration - entry.processingEnd;
      console.warn(`[INP ${entry.name}] total=${entry.duration}ms`, { inputDelay, procTime, presentDelay }, entry.target);
    }
  }
}).observe({ type: 'event', durationThreshold: 40, buffered: true });
```

### 6.3 `103 Early Hints` + `fetchpriority` 결합 시 주의사항

* Cloudflare나 Nginx/Node 서버에서 `103 Early Hints` `Link: </hero.avif>; rel=preload; as=image; fetchpriority=high`를 보낼 때는 **동일 HTML 내부에서 실제 사용하는 정확한 URL 및 `crossorigin`/`as` 속성과 100% 일치**시켜야 합니다. 조금이라도 URL 쿼리나 `as` 타입이 다르면 브라우저가 리소스를 두 번 받아 오히려 LCP 대역폭이 분산됩니다.
* 또한 `103 Early Hints`는 서버가 HTML 200 응답을 즉시 0.01초 만에 내려줄 수 있는 정적 CDN 캐시 환경에서는 큰 이득이 없지만, **SSR DB 연산 때문에 TTFB가 300~800ms 걸리는 동적 페이지**에서 유휴 대역폭을 활용해 LCP를 극적으로 앞당깁니다.
