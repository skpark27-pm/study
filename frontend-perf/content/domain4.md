# Domain 4: Runtime Performance, Memory Leaks, Accessibility & Web Security (20%)

> **핵심 목표**: 무거운 연산을 메인 스레드 밖으로 분리하는 **Web Workers + `Transferable` + `OffscreenCanvas` · IndexedDB vs `localStorage` 동기 블로킹 · `AbortController` · WebAssembly & `SharedArrayBuffer`**, Chrome DevTools **3-Snapshot 메모리 누수 추적(Detached DOM · `WeakMap` · Observer/Closure 누수)**, **시맨틱 HTML + ARIA Live Regions + WCAG 2.2(24px 타깃 · Focus Not Obscured · `:focus-visible` · `forced-colors`)**, 그리고 **Strict CSP(Nonce + `strict-dynamic`) · Trusted Types · DOMPurify · `__Host-` 쿠키 · WebAuthn Passkeys · SRI**까지 프로덕션 품질·신뢰성·보안을 완벽히 정복합니다.

---

## 1. 메인 스레드 오프로딩 · 스토리지 & 비동기 제어

### 1.1 Web Workers · `Transferable Objects` & `OffscreenCanvas`

메인 스레드는 오직 **사용자 입력 처리, DOM 업데이트, 프레임 페인트**에 집중해야 합니다. 50ms 이상 걸리는 대용량 CSV/JSON 파싱, 암호화, 이미지 필터링, 클라이언트 검색 인덱싱은 **Web Worker**로 오프로드해야 INP가 200ms 이하로 유지됩니다.

```javascript
// main.js — 대용량 20MB ArrayBuffer를 복사(Clone) 없이 소유권 이전(Zero-Copy Transfer!)
const worker = new Worker(new URL('./parser.worker.js', import.meta.url), { type: 'module' });

async function parseHugeBinary(arrayBuffer) {
  // 두 번째 인자 [arrayBuffer] = Transferable! O(1) 포인터 이동 (복사 비용 0ms, 단 메인 스레드 접근권 상실)
  worker.postMessage({ buffer: arrayBuffer }, [arrayBuffer]);
}

// OffscreenCanvas: WebGL/2D 차트·게임 렌더링 자체를 워커 스레드에서 직접 수행!
const offscreen = canvasEl.transferControlToOffscreen();
worker.postMessage({ canvas: offscreen }, [offscreen]);
```

* **주의점**:
  1. Web Worker 내부에서는 `window`, `document`, DOM API에 직접 접근할 수 없습니다.
  2. `Transferable` 없이 50MB 객체를 `postMessage`하면 Structured Clone 복사 비용 때문에 오히려 메인 스레드와 워커 양쪽에서 스파이크가 튑니다. 대용량 바이너리는 `ArrayBuffer`로 Transfer 하세요.
  3. 5~10ms 미만의 아주 가벼운 작업까지 워커로 넘기면 메시지 직렬화 왕복 오버헤드가 더 큽니다.

### 1.2 IndexedDB vs `localStorage` — 동기 I/O 블로킹과 XSS 함정

| 비교 기준 | `localStorage` / `sessionStorage` | `IndexedDB` | `HttpOnly` Cookie |
| :--- | :--- | :--- | :--- |
| **API 실행 방식** | **동기식 (Synchronous!)** — 메인 스레드 블로킹 | **비동기식 (Asynchronous)** — 논블로킹 트랜잭션 | HTTP 헤더 자동 전송 |
| **저장 용량** | ~5MB 문자열 전용 (직렬화 비용 큼) | **수백 MB ~ 수 GB** (인덱스, Blob, 객체 직접 저장) | ~4KB 소형 토큰 |
| **Worker 접근 가능** | 불가 | **가능** (Web Worker·Service Worker 모두 공유) | N/A |
| **인증 토큰 저장 보안** | **위험!** (XSS 발생 시 JS로 즉시 탈취) | **위험!** (XSS 발생 시 JS로 즉시 탈취) | **안전 (`HttpOnly` 시 JS 접근 0%)** |

> **🎯 실전/시험 함정**: React/Vue 상태 관리 라이브러리에서 수백 KB 장바구니/상태 트리를 `persist` 미들웨어로 매 키 입력마다 `JSON.stringify` + `localStorage.setItem()` 하면, 메인 스레드가 동기 디스크 I/O로 멈추며 INP가 급락합니다! 대용량/빈번 상태 저장은 **디바운스된 비동기 `IndexedDB`**로 옮기세요.

### 1.3 `AbortController` — Race Condition & 이벤트 리스너 일괄 정리

```javascript
let searchController = null;

searchInput.addEventListener('input', async (e) => {
  // 1) 이전 타이핑의 미완료 fetch 요청 즉시 취소 → 먼저 보낸 느린 응답이 최신 결과를 덮어쓰는 Race Condition 차단!
  searchController?.abort();
  searchController = new AbortController();

  // 타임아웃 결합: AbortSignal.any([searchController.signal, AbortSignal.timeout(4000)])
  const signal = AbortSignal.any([searchController.signal, AbortSignal.timeout(4000)]);
  try {
    const res = await fetch(`/api/search?q=${encodeURIComponent(e.target.value)}`, { signal });
    renderResults(await res.json());
  } catch (err) {
    if (err.name !== 'AbortError' && err.name !== 'TimeoutError') throw err;
  }
});

// 2) 컴포넌트 마운트 시 다수 리스너를 단일 AbortController.signal로 묶어 언마운트 시 1줄 일괄 해제!
const uiController = new AbortController();
window.addEventListener('resize', onResize, { signal: uiController.signal });
document.addEventListener('keydown', onKeydown, { signal: uiController.signal });
// 언마운트 시: uiController.abort(); -> 익명 함수 포함 모든 리스너 100% 깔끔히 제거!
```

### 1.4 WebAssembly (Wasm) & `SharedArrayBuffer` (COOP / COEP)

* **Wasm 적정 경계**: 영상 인코딩(FFmpeg), 3D/CAD 연산, 암호화, ONNX 클라이언트 ML 추론처럼 CPU 바운드 연산을 네이티브급 속도로 돌릴 때 최적입니다. 단, 루프 안에서 JS ↔ Wasm 경계를 수만 번 오가며 DOM을 만지면 브리지 비용이 커지므로 Wasm 내부에서 굵직한 연산을 완결한 뒤 결과를 한 번에 돌려주세요.
* **`SharedArrayBuffer` 보안 전제 조건**: Spectre 취약점 완화 때문에 멀티스레드 공유 메모리(`SharedArrayBuffer`)와 고정밀 `performance.now()`를 쓰려면 서버 응답에 반드시 **Cross-Origin Isolation** 헤더 두 개를 모두 내려야 합니다:
  - `Cross-Origin-Opener-Policy: same-origin`
  - `Cross-Origin-Embedder-Policy: require-corp` (또는 `credentialless`)

---

## 2. JavaScript 메모리 누수 진단 & GC 최적화

장시간 켜두는 SPA/대시보드에서 메모리가 계단식으로 계속 오르다 브라우저 탭이 죽는다면(OOM), 가비지 컬렉터(V8 Mark-and-Sweep)가 더 이상 쓰이지 않는 객체를 **Root(Window/전역/활성 스코프)로부터 도달 가능(Reachable)**하다고 판단해 수거하지 못하고 있는 것입니다.

### 2.1 4대 메모리 누수 패턴 & 처방

| 누수 유형 | 발생 메커니즘 | 핵심 해결책 |
| :--- | :--- | :--- |
| **1. Detached DOM Nodes** | DOM에서 `.remove()` 했으나 JS 전역 캐시 배열/객체/리스너가 자식 요소 1개를 계속 참조 → `parentNode` 체인으로 **전체 거대 서브트리 영구 생존** | DOM 제거 시 JS 참조 `null` 초기화, `AbortController` 리스너 해제, **`WeakMap`** 사용 |
| **2. 미해제 Timer / Observer** | SPA 라우트 이탈 시 `setInterval`, `IntersectionObserver`, `ResizeObserver`, `MutationObserver` 정리 누락 | `clearInterval(id)`, `observer.disconnect()`, `AbortController.abort()` |
| **3. 전역 `Map`/`Set` 캐시 비대화** | DOM 요소나 사용자 세션을 일반 `Map`에 계속 `set`만 하고 `delete`를 안 해 RAM 무한 증가 | 객체/DOM 키 캐시에는 자동 GC되는 **`WeakMap` / `WeakSet`** 또는 LRU 상한 적용 |
| **4. 공유 Closure 스코프 누수** | 동일 외부 함수 내 A 클로저가 거대한 100MB 배열 `bigData`를 쓰고, 살아남은 B 클로저와 Lexical Environment를 공유해 `bigData`가 회수 불가 | 거대 임시 데이터는 사용 후 `null` 처리하거나 별도 함수 스코프로 격리 |

### 2.2 Chrome DevTools 3-Snapshot Technique (누수 100% 특정)

단일 Heap Snapshot만 찍어서는 정상 캐시와 누수 객체를 구분할 수 없습니다. Chrome DevTools Memory 패널의 표준 **3-Snapshot 기법**을 따르세요:

1. **Snapshot 1 (Baseline)**: 의심 동작 수행 전 깔끔한 상태에서 힙 스냅샷 촬영.
2. **동작 사이클 1회 (모달 열기 → 닫기, 또는 탭 A → 탭 B → 탭 A)** 수행 후 **Snapshot 2** 촬영.
3. **동일 동작 사이클을 N회(예: 3회) 반복** 후 **Snapshot 3** 촬영.
4. Snapshot 3 드롭다운을 `Summary`에서 **`Objects allocated between Snapshot 1 and Snapshot 2`**로 전환!
   - 1→2 사이에 할당되었지만 2→3 사이클을 거치면서 **정상적으로 GC된 임시 객체는 모두 걸러지고, 끝까지 살아남아 누적된 진짜 누수 객체만 남습니다.**
5. 검색창에 `Detached`를 입력하거나 누수 객체를 클릭한 뒤 하단 **`Retainers` (Retaining Tree)** 패널에서 노란색/빨간색 참조 사슬(`Distance` 따라 Root까지 역추적)을 따라가 어떤 변수/리스너가 잡고 있는지 정확히 제거합니다.

### 2.3 `WeakMap` · `WeakSet` · `WeakRef` 동작과 제약

```javascript
// ✅ DOM 노드에 부가 메타데이터를 저장할 때: DOM에서 제거되고 다른 참조가 없으면 GC가 자동 회수!
const nodeMetadata = new WeakMap();

function attachMetadata(el, info) {
  nodeMetadata.set(el, info);
}
// ⚠️ 주의: WeakMap은 GC 시점의 비결정성 때문에 .size, .keys(), for..of 순회가 불가능하며,
// 키(Key)는 원시값(문자열/숫자)이 아닌 객체(Object) 또는 비등록 Symbol만 가능!
```

---

## 3. 접근성(a11y) · 시맨틱 인터랙션 & WCAG 2.2

접근성은 규제 준수(EAA 2025, ADA, KWCAG 2.2)뿐만 아니라 시맨틱 HTML을 통한 **더 적은 JS 번들, 빠른 파싱, 더 나은 SEO**와 직결됩니다.

### 3.1 First Rule of ARIA & `<button>` vs `<a>` 키보드 계약

* **First Rule of ARIA**: *"네이티브 HTML 요소(`<button>`, `<a href>`, `<input>`, `<select>`, `<dialog>`)로 원하는 의미와 동작을 구현할 수 있다면 `div`에 `role`을 붙이지 말고 네이티브 요소를 사용하라."*
* **`<button>` vs `<a href>` 차이**:
  - `<button type="button">`: 페이지 내 동작/모달 열기/제출용. **`Enter`와 `Space` 키 모두**로 활성화됨.
  - `<a href="...">`: URL 이동용. **`Enter` 키로만** 활성화됨. (`href`를 빼고 `<a onclick="...">`로 쓰면 키보드 `Tab` 포커스 대상에서 완전히 제외됨!)

### 3.2 ARIA Live Regions (`polite` vs `assertive`) & 모달 포커스 관리

```html
<!-- ✅ 정석: aria-live 컨테이너는 페이지 로드 시점부터 DOM에 미리 비어있는 상태로 마운트되어야 함! -->
<div id="status-announcer" aria-live="polite" aria-atomic="true" class="visually-hidden"></div>
```

```javascript
// 동적 검색 필터링 완료 시 스크린리더에 자연스럽게 안내
document.getElementById('status-announcer').textContent = '총 24개의 검색 결과가 로드되었습니다.';
```

* **`polite` vs `assertive`**:
  - `aria-live="polite"`: 스크린리더가 현재 읽고 있는 문장을 끝마친 뒤 여유 있을 때 안내 (검색 건수, 저장 완료 토스트 등 95% 사례).
  - `aria-live="assertive"` (`role="alert"`): 현재 발화를 즉시 끊고 끼어들어 안내 (세션 만료 경고, 치명적 폼 오류 등 긴급 상황만!). 매초 갱신되는 타이머에 쓰면 조작이 마비됩니다.
* **포커스 생명주기**: 모달/드로어를 열 때는 내부 첫 포커스 요소로 이동하고, 닫힐 때는 **반드시 모달을 열었던 원래 트리거 버튼(`triggerEl.focus()`)으로 포커스를 복귀**시켜야 키보드 사용자가 문서 맨 위로 튕기지 않습니다.

### 3.3 WCAG 2.2 신규 필수 기준 & `forced-colors` 대응

| WCAG 2.2 기준 | 핵심 수치 및 기술 요구사항 | 실전 구현 및 시험 함정 |
| :--- | :--- | :--- |
| **2.5.8 Target Size (Minimum) (AA)** | 모든 클릭/터치 컨트롤 최소 크기 **`24 × 24 CSS px`** (모바일 권장 44~48px) 또는 인접 타깃 간 충분한 간격 확보 | 좁은 `14×14px` 닫기 버튼에 `padding` 확장 또는 `min-width: 24px; min-height: 24px;` 강제 |
| **2.4.11 Focus Not Obscured (AA)** | 키보드 `Tab`으로 포커스된 요소가 Sticky 헤더/쿠키 배너/푸터 뒤에 **완전히 가려지지 않아야 함** | `html { scroll-padding-top: 80px; scroll-padding-bottom: 60px; }` (`scroll-margin-top` 활용) |
| **`:focus-visible` vs `outline: none`** | 마우스 클릭 시 불필요한 테두리는 감추되 키보드 `Tab` 탐색 시에는 **대비 3:1 이상의 선명한 포커스 링 필수** | `*:focus { outline: none; }` 절대 금지! `:focus-visible { outline: 2px solid var(--focus-ring); outline-offset: 2px; }` |
| **1.4.3 Contrast & `forced-colors`** | 일반 텍스트 **4.5:1**, 대형 텍스트(18pt+/14pt+ bold) 및 UI 아이콘·보더 **3:1** | Windows 고대비 모드(`forced-colors: active`)는 배경색을 지우므로 버튼/카드는 `border: 1px solid transparent;` 유지! |

---

## 4. 클라이언트 웹 보안 · 쿠키 격리 & 공급망 무결성

### 4.1 Strict CSP (Nonce + `strict-dynamic`) & Trusted Types DOM XSS 방어

단순 도메인 화이트리스트(`script-src 'self' https://cdn.example.com`)는 해당 CDN의 JSONP/구형 라이브러리 가젯을 통해 우회되므로 현대 보안 표준은 **암호학적 일회용 `nonce` 기반 Strict CSP**와 **Trusted Types**를 결합합니다:

```http
Content-Security-Policy:
  default-src 'self';
  script-src 'nonce-R4nd0mUn1qu3B64' 'strict-dynamic';
  object-src 'none';
  base-uri 'none';
  require-trusted-types-for 'script';
```

* **`'strict-dynamic'`**: 유효한 `nonce`를 가진 신뢰 스크립트가 동적으로 로드하는 하위 청크(`import()`)는 도메인 화이트리스트 없이도 자동 신뢰하고, 공격자가 XSS로 삽입한 인라인 `<script>`나 `'unsafe-inline'`/`'unsafe-eval'`은 원천 차단합니다.
* **`require-trusted-types-for 'script'` (Trusted Types)**: 공격자가 `el.innerHTML = userInput`이나 `eval()` 같은 위험한 DOM Sink에 원시 문자열을 대입하는 것 자체를 브라우저 타입 검사 단계에서 `TypeError`로 즉시 차단합니다! 오직 `DOMPurify.sanitize()` 등을 거친 `TrustedHTML` 객체만 대입할 수 있습니다.
* **순수 텍스트 출력**: 서식 있는 HTML이 필요 없다면 파서 비용도 없고 XSS 위험도 0인 **`el.textContent`**를 무조건 사용하세요. 정규표현식(`str.replace(/<script>/gi, '')`) 블랙리스트 필터링은 `<img src=x onerror=alert(1)>` 등에 100% 뚫립니다.

### 4.2 현대 쿠키 보안 (`__Host-` · `HttpOnly` · `SameSite`) · WebAuthn & SRI

| 보안 메커니즘 | 방어하는 공격 벡터 | 실전 설정 및 함정 |
| :--- | :--- | :--- |
| **`__Host-` 쿠키 접두사** | **서브도메인 쿠키 덮어쓰기/고정(Session Fixation)** | 반드시 `Secure`, `Path=/`, 그리고 **`Domain` 속성 생략** 조건을 모두 지켜야 브라우저가 수락함 |
| **`HttpOnly` + `SameSite=Lax/Strict`** | **XSS 쿠키 탈취(`HttpOnly`)** & **CSRF(`SameSite`)** | 외부 SSO POST 리다이렉트 복귀 시 `Strict`는 쿠키 누락 위험 → 일반 세션엔 `Lax` + 상태 변경 POST에 CSRF 토큰 병행 |
| **Passkeys (WebAuthn / FIDO2)** | **피싱 · 크리덴셜 스터핑 · SIM 스왑 OTP 탈취** | 브라우저가 실제 **Origin 도메인**에 암호학적으로 바인딩된 공개키 서명을 수행하므로 가짜 피싱 도메인에서 인증 자체가 작동 안 함 |
| **SRI (`integrity="sha384-..."`)** | **서드파티 CDN 해킹·스크립트 변조** | 외부 고정 버전 CDN 스크립트 로드 시 해시 불일치하면 브라우저가 즉시 실행 거부 (`crossorigin="anonymous"` 필수) |
| **`Permissions-Policy`** | **서드파티/광고 iframe의 카메라·마이크·위치 무단 호출** | `Permissions-Policy: camera=(), microphone=(), geolocation=(self)` 헤더로 불필요한 하드웨어 API 전면 봉쇄 |

---

## 5. Domain 4 실전 시험 함정 요약 6선

1. **초당 60프레임으로 움직이는 20MB 이미지 필터링 데이터를 Web Worker에 `worker.postMessage(buf)`로 넘겼는데 여전히 메인 스레드가 버벅인다** → 20MB 버퍼가 복사(Structured Clone)되고 있습니다! **`worker.postMessage(buf, [buf])`**로 **Transferable 소유권 이전**을 사용하세요.
2. **사용자 입력마다 앱 상태(500KB JSON)를 `localStorage.setItem()`으로 저장했더니 입력 지연(INP)이 350ms로 악화되었다** → `localStorage`는 **동기식(Synchronous) 메인 스레드 블로킹** API입니다! 디바운스된 **비동기 `IndexedDB`**로 전환하세요.
3. **검색 자동완성 입력 시 "react"를 빠르게 쳤는데 이전 "r" 요청이 네트워크 지연으로 늦게 도착해 최종 검색 결과를 덮어써 버렸다** → 새 입력마다 이전 요청을 **`AbortController.abort()`**로 취소해 Race Condition을 제거하세요.
4. **SPA에서 모달을 수십 번 열고 닫을수록 메모리가 1GB씩 증가한다. Heap Snapshot 1장만 찍어보니 `Array`가 많아 보여 원인을 못 찾겠다** → **3-Snapshot Technique**(`Objects allocated between Snapshot 1 and 2`) + `Detached` 필터로 살아남은 객체의 **`Retainers` 트리**를 추적하세요.
5. **모든 `<button>` 포커스 테두리가 못생겨 보여 CSS 리셋에 `*:focus { outline: none; }`을 넣었다** → 치명적인 WCAG 접근성 위반! 마우스 클릭 시엔 숨기고 키보드 Tab 포커스만 선명하게 보여주는 **`:focus-visible`**을 사용하세요.
6. **인증 JWT를 `localStorage`에 넣고 CSP에 `script-src 'self' 'unsafe-inline'`을 허용해 두었다** → 단 한 번의 XSS로 `localStorage` 토큰이 즉시 탈취되고 `'unsafe-inline'` 때문에 CSP 방어력이 0이 됩니다. 토큰은 **`__Host-` + `HttpOnly` + `Secure` + `SameSite=Lax`** 쿠키로 옮기고 **Nonce + `'strict-dynamic'` + `Trusted Types`**를 적용하세요!


---

## 6. 심화 실전 Lab: DevTools 메모리 프로파일링 · Trusted Types 정책 & WCAG 감사

실제 프로덕션 보안과 메모리 안정성을 배포 직전에 검증하고 강제하는 실전 코드 패턴입니다.

### 6.1 Trusted Types + DOMPurify 정책 등록 (원시 `innerHTML` XSS 원천 봉쇄)

서버가 `Content-Security-Policy: require-trusted-types-for 'script'; trusted-types app-sanitizer;` 헤더를 내려주면, 애플리케이션 초기화 시점에 아래처럼 단 하나의 안전한 정책만 등록할 수 있습니다:

```javascript
import DOMPurify from 'dompurify';

let sanitizerPolicy = null;

if (window.trustedTypes && window.trustedTypes.createPolicy) {
  sanitizerPolicy = window.trustedTypes.createPolicy('app-sanitizer', {
    createHTML: (dirtyHtml) =>
      DOMPurify.sanitize(dirtyHtml, {
        USE_PROFILES: { html: true },
        FORBID_TAGS: ['style', 'iframe', 'object', 'embed'],
        RETURN_TRUSTED_TYPE: false,
      }),
  });
}

export function setSafeHtml(targetEl, rawHtml) {
  if (sanitizerPolicy) {
    // TrustedHTML 타입 반환 → CSP require-trusted-types-for 통과!
    targetEl.innerHTML = sanitizerPolicy.createHTML(rawHtml);
  } else {
    targetEl.innerHTML = DOMPurify.sanitize(rawHtml);
  }
}

// 만약 공격자나 서드파티 스크립트가 `el.innerHTML = '<img src=x onerror=alert(1)>'` 직접 호출 시
// 브라우저가 실행 전에 즉시 TypeError: Failed to set 'innerHTML' property 차단!
```

### 6.2 SPA 메모리 누수 방지용 Lifecycle Cleanup 패턴 (Observers + Listeners + Timers)

```javascript
export function mountDashboardWidget(containerEl) {
  const ac = new AbortController();
  const { signal } = ac;

  // 1) ResizeObserver & IntersectionObserver 생성
  const ro = new ResizeObserver((entries) => redrawChart(entries[0].contentRect));
  ro.observe(containerEl);

  // 2) 전역 리스너는 모두 signal 바인딩
  window.addEventListener('online', () => syncQueue(), { signal });
  document.addEventListener('visibilitychange', () => pauseIfHidden(), { signal });

  // 3) 폴링 타이머 ID 보관
  const timerId = setInterval(() => fetchLiveMetrics(signal), 5000);

  // ✅ 언마운트 시 100% 누수 없는 정리 함수 반환 (Detached DOM 참조 0!)
  return function unmount() {
    ac.abort();       // 진행 중인 fetch + 모든 eventListener 일괄 제거
    ro.disconnect();  // ResizeObserver가 containerEl을 붙잡는 Detached DOM 누수 차단!
    clearInterval(timerId);
  };
}
```

### 6.3 실전 Accessibility(a11y) 자동·수동 5분 감사 체크리스트

1. **키보드 전용 완주 테스트**: 마우스를 치우고 `Tab`, `Shift+Tab`, `Enter`, `Space`, `Escape`, 화살표 키만으로 로그인 → 검색 → 모달 열기/닫기 → 결제까지 100% 가능한가?
2. **포커스 가시성 & 가림 확인**: `Tab`을 눌렀을 때 현재 포커스가 어디 있는지 선명히 보이며(`:focus-visible`), Sticky 상단바나 하단 쿠키 배너 아래에 가려지지 않는가(`scroll-padding-top`)?
3. **모달 포커스 트랩 & 복귀**: 모달이 열릴 때 배경이 `inert`로 잠기고, `Escape`로 닫았을 때 모달을 열었던 버튼으로 포커스가 되돌아가는가?
4. **이미지 대체 텍스트 & 폼 라벨**: 장식용 아이콘은 `aria-hidden="true"` 또는 `alt=""`, 정보성 이미지는 구체적 `alt`, 모든 `<input>`은 `placeholder`가 아닌 연결된 `<label for="...">`을 가지는가?
5. **명도 대비 & 200% 텍스트 확대**: 일반 텍스트 4.5:1 이상이며 브라우저 설정에서 글꼴 크기를 200%로 키워도 텍스트가 잘리거나 겹치지 않는가?


### 6.4 DOM Clobbering & `rel="noopener"` 보안 방어 보충 수칙

* **DOM Clobbering 공격 방어**: 공격자가 사용자 입력 HTML(`<form id="config"><input name="apiUrl" value="https://evil.com"></form>`)을 삽입할 수 있을 때, JS가 `window.config?.apiUrl`로 전역 변수에 접근하면 브라우저가 DOM 요소 ID/Name을 `window` 속성에 덮어쓰는 **DOM Clobbering**이 발생합니다.
  - *해결*: DOMPurify의 `SANITIZE_DOM: true`(기본 활성화) 유지 + 중요 설정은 `window` 전역 대신 ES Module 스코프 상수/Closure 내부에 보관하세요.
* **외부 링크 `target="_blank"` 보안**: 최신 브라우저는 `target="_blank"`에 암묵적으로 `noopener`를 적용하지만, 레거시 브라우저 호환과 명시적 방어를 위해 `rel="noopener noreferrer"`를 유지하면 새 탭이 `window.opener`로 원본 탭을 피싱 리다이렉트(Tabnabbing)하거나 동일 렌더러 프로세스를 공유해 메인 스레드를 느리게 만드는 현상을 막습니다.
