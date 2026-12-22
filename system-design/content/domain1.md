# Domain 1: 트래픽 · 네트워킹 · 캐싱 (25%)

**Domain 1 (25%, 500문항)**은 클라이언트 요청이 인터넷을 거쳐 데이터센터 내부의 애플리케이션과 캐시 계층까지 도달하는 **수직 트래픽 경로(Ingress & Caching Tier)**의 설계 원칙을 다룹니다. 대규모 시스템에서 백엔드 데이터베이스는 가장 비싸고 수평 확장이 까다로운 자원입니다. 따라서 Staff Architect의 첫 번째 목표는 **"트래픽이 DB까지 내려가지 않도록 앞단(Edge → LB → Rate Limiter → Cache)에서 얼마나 우아하게 흡수·제어·분산하는가"**입니다.

> **핵심 원칙:** 네트워크 엣지에서 90%의 정적·반정적 트래픽을 흡수(CDN)하고, 나머지 10%의 동적 트래픽은 무상태 L4/L7 분산과 일관 해싱(Consistent Hashing)으로 균등 배분하며, Rate Limiter로 악성·버스트 트래픽을 차단한 뒤, Redis 캐시 계층이 Stampede·Penetration 없이 DB를 보호해야 합니다.

---

## 1. 글로벌 엣지 네트워킹: DNS, Anycast, CDN

### 1.1 Unicast GeoDNS vs BGP Anycast 라우팅

전 세계 사용자에게 50ms 미만의 초기 응답(TTFB)을 제공하려면 물리적으로 사용자와 가장 가까운 엣지 PoP(Point of Presence)로 연결해야 합니다.

```
[GeoDNS (Unicast)]
User (Seoul) ──DNS Query──▶ GeoDNS (LBR) ──Returns IP 1.2.3.4 (Seoul VIP)
User (Tokyo) ──DNS Query──▶ GeoDNS (LBR) ──Returns IP 5.6.7.8 (Tokyo VIP)
  * 함정: 로컬 ISP 리졸버가 DNS TTL(예: 300s)을 무시하고 캐싱하면 PoP 장애 시 우회 지연!

[BGP Anycast]
User (Seoul) ──▶ 동일 IP (9.9.9.9) ──BGP 최단 AS Path──▶ Seoul PoP (9.9.9.9)
User (Tokyo) ──▶ 동일 IP (9.9.9.9) ──BGP 최단 AS Path──▶ Tokyo PoP (9.9.9.9)
  * 장점: 장애 PoP가 BGP 경로 철회(Withdraw) 시 수초 내 자동 우회, 대규모 L3/L4 DDoS 자연 분산!
```

| 비교 차원 | GeoDNS (Latency-Based Routing) | BGP Anycast |
| :--- | :--- | :--- |
| **IP 주소 할당** | 리전/PoP별로 서로 다른 IP 반환 | 전 세계 수백 개 PoP가 **단일/동일 IP 대역** 광고 |
| **라우팅 주체** | DNS 리졸버 & 권한 네임서버 (L7/DNS) | 인터넷 BGP 라우터 (L3 네트워크 계층) |
| **장애 복구 속도** | 느림 (DNS TTL 만료 대기 + 리졸버 캐시 무시 문제) | **매우 빠름** (수초 내 BGP 세션 철회 시 인접 PoP로 즉시 수렴) |
| **DDoS 방어력** | 특정 IP 집중 시 단일 리전 대역폭 포화 가능 | 공격 트래픽이 전 세계 PoP로 자동 분산 흡수됨 |
| **TCP 연결 안정성** | DNS 확정 후 동일 IP 유지로 연결 안정적 | BGP 경로 플랩(Flap) 발생 시 다른 PoP로 패킷이 튀어 TCP 연결 끊김 위험 |
| **최적 적용 계층** | **상태 저장형 백엔드 리전 선택(Stateful Region)** | **무상태 엣지 프록시(CDN, DNS, TLS Termination)** |

> **실전 함정 (Architect Trap):** "BGP Anycast를 쓰므로 데이터베이스 연결 같은 장기 상태 유지(Stateful TCP)도 아무 문제 없이 전 세계 PoP에서 처리할 수 있다"는 설명은 틀렸습니다. BGP 라우팅 테이블이 미세하게 변동(Route Flap)하면 동일 TCP 세션의 후속 패킷이 다른 PoP로 전달되어 `TCP RST`로 끊어질 수 있습니다. 따라서 Anycast는 **엣지 TLS 종료 + 정적/캐시 응답**을 받고, 엣지에서 백엔드 오리진까지는 **내부 전용망/장기 커넥션 풀(Anycast → Origin Tunnel)**로 연결하는 하이브리드 구조가 정석입니다.

### 1.2 CDN 캐싱 전략: Push vs Pull & Origin Shield

#### Push CDN vs Pull CDN 비교

| 구분 | Pull CDN (On-Demand Caching) | Push CDN (Pre-populated) |
| :--- | :--- | :--- |
| **적재 시점** | 첫 사용자 요청 시 Cache Miss → Origin에서 가져와 TTL 동안 저장 | 배포 파이프라인이 변경 파일만 CDN 엣지 스토리지에 직접 업로드 |
| **스토리지 효율** | **높음** (실제 요청되는 핫 객체만 엣지에 상주) | 낮음 (요청 없는 롱테일 파일도 모든 PoP에 복제 과금) |
| **초기 지연(Cold Start)** | 첫 요청(또는 PoP별 첫 요청)에 Origin 왕복 지연 발생 | **0ms (첫 요청부터 즉시 Cache Hit)** |
| **무효화(Purge)** | `Cache-Control` TTL 만료 또는 API Purge 호출 | 신규 파일 업로드 시 버전 URL(`app.v2.js`)로 즉시 교체 |
| **최적 워크로드** | 수억 개 사용자 프로필 이미지, SNS 미디어, 동적 웹 페이지 | OS 업데이트 바이너리, 게임 패치(수 GB), 대규모 런칭 VOD 에셋 |

#### Origin Shield (2단계 계층형 캐싱)의 필요성

전 세계에 200개의 엣지 PoP가 있는 상태에서 인기 파일의 TTL이 만료되거나 신규 바이럴 콘텐츠가 올라오면, 200개 PoP가 **동시에** Origin 서버로 Pull 요청을 보내 Origin이 마비될 수 있습니다(Origin Thundering Herd).

```
[Origin Shield 미적용]
  Edge PoP (서울)  ──Miss──▶
  Edge PoP (도쿄)  ──Miss──▶  [Origin Server / S3]  (동일 파일 200번 중복 Pull!)
  Edge PoP (싱가포르)──Miss──▶

[Origin Shield 적용 (2-Tier Hierarchy)]
  Edge PoP (서울)  ──Miss──▶
  Edge PoP (도쿄)  ──Miss──▶  [Origin Shield (단일 리전 거점 캐시)] ──단 1회 Miss──▶ [Origin]
  Edge PoP (싱가포르)──Miss──▶         └─ 나머지 199개 PoP 요청은 Shield에서 Cache Hit!
```

- **핵심 HTTP 캐시 헤더 설계:**
  - `Cache-Control: public, max-age=60, s-maxage=3600, stale-while-revalidate=300`: 브라우저는 60초만 캐싱하고 CDN은 3,600초 캐싱하며, 만료 후 300초 동안은 기존 캐시를 0ms로 즉시 응답하면서 백그라운드에서 비동기 갱신합니다.
  - `Cache-Control: private, no-store`: 인증 토큰, 개인정보, 결제 응답 등 공유 캐시에 절대 남아서는 안 되는 동적 API 응답에 강제합니다.
  - **Cache Key 정규화 & `Vary` 주의:** 불필요한 마케팅 쿼리 파라미터(`utm_source`, `fbclid`)를 Cache Key에서 제거하지 않으면 동일 이미지라도 URL마다 별도 캐시 엔트리가 생성되어 적중률(Hit Ratio)이 급락합니다. 또한 `Vary: User-Agent`처럼 카디널리티가 수만 개인 헤더를 `Vary`에 넣으면 캐시가 조각나 무력화됩니다.

---

## 2. 로드 밸런싱: L4 vs L7 & Consistent Hashing

### 2.1 L4 로드 밸런서 (Maglev · DSR) vs L7 로드 밸런서

| 비교 기준 | L4 Load Balancer (Transport Layer) | L7 Load Balancer (Application Layer) |
| :--- | :--- | :--- |
| **검사 계층** | TCP/UDP 5-Tuple (Src/Dst IP, Port, Protocol) | HTTP/HTTPS/gRPC 헤더, URL 경로, 쿠키, 메서드 |
| **TLS 종료 여부** | Pass-through (백엔드가 TLS 처리) | **LB에서 TLS Termination** (인증서 중앙 관리) |
| **응답 경로** | **DSR (Direct Server Return)** 가능 — LB는 인바운드 패킷만 받고, 백엔드가 클라이언트로 직접 대용량 응답 송신 | Full Proxy — 클라이언트↔LB, LB↔백엔드 2개의 독립 TCP 연결 유지 |
| **처리량 & 지연** | 커널 바이패스(DPDK/XDP)·Maglev 해싱으로 초당 수천만 PPS 처리 (수십 µs 지연) | 페이로드 파싱 및 암복호화로 CPU 소모 큼 (수 ms 지연) |
| **HTTP/2 & gRPC 함정** | **연결 쏠림 발생!** L4는 TCP 연결 1개를 단일 백엔드 파드에 고정하므로, gRPC 멀티플렉싱 연결 1개에 수만 RPS가 실리면 부하 불균형 발생 | **요청 단위 분산 가능!** 단일 클라이언트 HTTP/2 연결 위의 스트림들을 파싱해 백엔드 여러 파드로 균등 분배 |
| **재시도 & 카나리** | 불가 (패킷만 전달) | HTTP 502/503 재시도, `/v2/*` 경로 분기, `10%` 카나리 트래픽 분할 가능 |

```
[L4 Direct Server Return (DSR) 패킷 흐름]
  Client (1.1.1.1) ──SYN/GET (Dst: VIP)──▶ L4 LB (VIP)
                                              │ L2 MAC 주소만 변조해 전달 (IP 불변)
                                              ▼
  Client (1.1.1.1) ◀──대용량 4K 비디오 응답── Backend Server (Loopback에 VIP 보유)
  * 효과: 요청 1KB vs 응답 100MB인 비대칭 트래픽에서 L4 LB의 아웃바운드 NIC 병목을 100% 제거!
```

> **면접·시험 단골 함정:** "사내 마이크로서비스 간 gRPC(HTTP/2 기반) 트래픽을 분산하려고 L4 NLB만 앞단에 두었더니, 신규 파드를 10대로 늘려도 기존 2대 파드에만 CPU가 100% 몰린다." → 원인은 **HTTP/2 Connection Multiplexing**입니다. 클라이언트가 맺은 소수의 장기 TCP 연결이 L4 수준에서 기존 파드에 고정(Pinning)되기 때문이며, 해법은 **L7 프록시(Envoy/ALB) 도입** 또는 **클라이언트 측 gRPC 로드 밸런싱(Client-side LB)**입니다.

### 2.2 동적 부하 분산 알고리즘: Round-Robin vs P2C (Power of Two Choices)

- **Round-Robin / Weighted RR:** 모든 요청 비용이 동일할 때만 작동합니다. 일부 요청이 5ms, 일부가 2,000ms 걸리는 환경에서는 느린 요청을 받은 노드에 대기열이 쌓여 Tail Latency(p99)가 폭발합니다.
- **Least Connections:** 전역적으로 가장 연결이 적은 노드를 찾으려면 모든 노드 상태를 O(N) 스캔하거나 다중 LB 간 상태를 동기화해야 합니다. 특히 **오류 응답을 1ms 만에 반환하는 고장 난 노드(Fail-fast Blackhole)**에 연결 수가 항상 0에 가까워 트래픽이 모두 쏠리는 치명적 버그가 생깁니다.
- **Power of Two Choices (P2C) + EWMA:**
  1. 전체 백엔드 노드 중 무작위로 **2개 노드**를 O(1)에 선택합니다.
  2. 두 노드 중 지수가중이동평균(EWMA) 응답 지연이 더 낮고 활성 요청 수(Outstanding Requests)가 적은 쪽으로 보냅니다(에러율이 급등한 노드는 패널티 가중치 부여).
  3. 수학적으로 최대 부하 편차를 $O(N)$에서 $O(\log \log N)$ 수준으로 줄여 Envoy, Linkerd, NGINX 등 현대 프록시의 표준으로 쓰입니다.

### 2.3 Consistent Hashing (일관 해싱)과 Virtual Nodes

분산 캐시(Memcached/Redis 샤드)나 Stateful 서버 10대(`N=10`)를 운영할 때 단순 모듈로 해싱(`server = hash(key) % N`)을 쓰면 치명적 문제가 발생합니다. 노드 1대가 추가되어 `N=11`이 되면 `hash(key) % 10 != hash(key) % 11`인 키가 전체의 **약 91%**에 달해 거의 모든 캐시가 Miss 나고 DB가 붕괴합니다.

**Consistent Hashing 동작 원리:**
1. $0$부터 $2^{32}-1$까지의 정수 공간을 원형 해시 링(Hash Ring)으로 연결합니다.
2. 각 서버 노드의 IP/ID를 해싱해 링 위에 배치하고, 데이터 키도 해싱한 뒤 시계 방향으로 가장 먼저 만나는 서버에 할당합니다.
3. **가상 노드(Virtual Nodes, vnodes):** 물리 서버가 3~4대뿐이면 링 위 배치가 불균일해 특정 서버에 키 70%가 몰릴 수 있습니다(Data Skew). 물리 서버 1대당 100~200개의 가상 노드(`serverA#001 .. serverA#200`)를 링 전체에 흩뿌려 표준편차를 5% 미만으로 낮춥니다.
4. 노드 추가/제거 시 이동하는 키 비율은 평균 **$1 / N$**으로 최소화됩니다.

> **주의:** Consistent Hashing과 Virtual Nodes는 **키 개수(Key Count)를 균등 배분**해 줄 뿐, **특정 단일 키(Hot Key)에 트래픽이 몰리는 현상**은 막지 못합니다. 단일 키는 어차피 1개의 가상 노드(즉, 1개의 물리 서버)로 매핑되기 때문입니다. Hot Key는 **로컬 인메모리 캐시(L1 Cache)** 또는 **Key Salting(`key#0..9`)**으로 해결해야 합니다.

---

## 3. 분산 Rate Limiting (처리율 제한) 설계

Rate Limiter는 악의적 DDoS·스크래핑 방어, 다운스트림 과부하 보호, 테넌트별 요금제 SLA 강제를 담당합니다.

### 3.1 4대 Rate Limiting 알고리즘 완벽 비교

| 알고리즘 | 작동 원리 | 메모리 복잡도 | 경계 버스트(Boundary Spike) | 최적 적용 사례 |
| :--- | :--- | :---: | :--- | :--- |
| **Token Bucket** | 용량 $C$ 버킷에 초당 $r$개 토큰 보충, 요청마다 토큰 소비 | $O(1)$ (토큰 수, 마지막 갱신 시각 2개 필드) | 허용된 버킷 용량 $C$만큼 **일시적 버스트 허용** | **범용 API 게이트웨이** (Stripe, AWS API Gateway) — 정상 사용자의 순간 동시 클릭 허용 |
| **Leaky Bucket** | 크기 $C$인 FIFO 큐에 적재 후 고정 속도 $r$로만 일정하게 배출 | $O(1)$ 또는 큐 크기 $O(C)$ | 출력 속도가 완전히 평탄화됨 (버스트 불가) | **결제 PG, 레거시 외부 API 연동** — 다운스트림이 순간 버스트조차 견디지 못할 때 |
| **Fixed Window Counter** | 고정 시간 슬롯(`12:00`, `12:01`)별 Redis `INCR` 카운터 | $O(1)$ (슬롯당 정수 1개) | **심각함:** `12:00:59`에 100건 + `12:01:01`에 100건 → 2초간 **2배(200건)** 통과 | 메모리 극소화, 일일 할당량(Daily Quota)처럼 경계 오차가 무방한 경우 |
| **Sliding Window Log** | Redis Sorted Set(`ZSET`)에 요청 타임스탬프를 저장하고 `[now - W, now]` 범위 밖 삭제 후 카운트 | $O(K)$ (허용 요청 수 $K$만큼 타임스탬프 저장 → 대량 트래픽 시 OOM 위험) | **없음 (100% 정확)** | 분당 10회 이하의 로그인 시도/OTP 발급/민감 인증 보안 제한 |
| **Sliding Window Counter** | 이전 윈도우 카운트와 현재 윈도우 카운트를 경과 시간 비율로 가중 합산 | **$O(1)$** (카운터 2개만 유지) | **거의 없음** (Cloudflare 실측 오차 약 0.003%) | **초대규모 멀티테넌트 SaaS API** (수천만 유저별 정밀 제한 + 메모리 절약) |

### 3.2 Sliding Window Counter 수식 및 Token Bucket Redis Lua 구현

**Sliding Window Counter 가중치 계산:**
예를 들어 분당 100건 제한(`W = 60s`), 현재 시각이 `12:01:15` (현재 윈도우 25% 경과, 즉 이전 윈도우가 75% 겹침)이고, 이전 윈도우(`12:00`) 요청이 `84건`, 현재 윈도우(`12:01`) 요청이 `36건`이라면:
$$\text{Estimated Count} = \text{prev\_count} \times \left(1 - \frac{\text{elapsed}}{W}\right) + \text{curr\_count} = 84 \times 0.75 + 36 = 99 \le 100 \text{ (허용)}$$

**분산 환경 Race Condition 방지용 Redis Lua 스크립트 (Token Bucket):**
단순히 애플리케이션에서 Redis `GET` → 계산 → `SET`을 나누어 실행하면 동시 요청 2개가 같은 잔여 토큰을 읽어 이중 허용되는 **Read-Modify-Write 경쟁 조건**이 발생합니다. Redis의 단일 스레드 원자성을 활용해 Lua 스크립트로 1 RTT에 처리합니다.

```lua
-- KEYS[1]: rate_limit:{user_id}
-- ARGV[1]: capacity (예: 10), ARGV[2]: refill_rate_per_sec (예: 2)
-- ARGV[3]: now_sec (현재 에포크 초), ARGV[4]: requested (1)
local data = redis.call("HMGET", KEYS[1], "tokens", "last_refill")
local tokens = tonumber(data[1])
local last_refill = tonumber(data[2])
local capacity = tonumber(ARGV[1])
local rate = tonumber(ARGV[2])
local now = tonumber(ARGV[3])
local req = tonumber(ARGV[4])

if tokens == nil then
  tokens = capacity
  last_refill = now
else
  local elapsed = math.max(0, now - last_refill)
  tokens = math.min(capacity, tokens + elapsed * rate)
  last_refill = now
end

if tokens < req then
  redis.call("HMSET", KEYS[1], "tokens", tokens, "last_refill", last_refill)
  redis.call("EXPIRE", KEYS[1], math.ceil(capacity / rate) * 2)
  return 0 -- 429 Too Many Requests
end

tokens = tokens - req
redis.call("HMSET", KEYS[1], "tokens", tokens, "last_refill", last_refill)
redis.call("EXPIRE", KEYS[1], math.ceil(capacity / rate) * 2)
return 1 -- Allowed
```

- **분산 Rate Limiter 고가용성 전략:**
  - **Fail-Open vs Fail-Closed:** Redis Rate Limiter가 장애 났을 때 일반 API 게이트웨이는 **Fail-Open**(제한 검사 생략 후 인메모리 로컬 폴백으로 전환해 정상 고객 서비스 유지)을 선택하고, 결제·OTP 무차별 대입 방어 등 보안 엔드포인트는 **Fail-Closed**(차단)를 선택합니다.
  - **응답 헤더 표준화:** `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `Retry-After`(429 발생 시 대기 초)를 반환해 정상 클라이언트가 백오프할 수 있게 합니다.

---

## 4. Redis 인메모리 캐싱 패턴 및 3대 장애 방어

### 4.1 읽기/쓰기 캐싱 패턴 비교

| 패턴 | 동작 흐름 | 일관성 | 쓰기 성능 | 장애·유실 위험 및 최적 용도 |
| :--- | :--- | :---: | :---: | :--- |
| **Cache-Aside (Lazy Loading)** | Read: 캐시 Hit → 반환 / Miss → DB 조회 후 캐시 적재.<br>Write: DB 갱신 후 **캐시 삭제(Delete)** | 최종 일관성 (짧은 Race 가능) | 빠름 | **가장 보편적 패턴.** 실제 읽히는 핫 데이터만 적재됨. 안전망으로 짧은 TTL 병행 필수 |
| **Read-Through** | 앱은 캐시 레이어만 호출, Miss 시 캐시 미들웨어(예: DAX, NCache)가 직접 DB 로드 | 최종 일관성 | 빠름 | 앱 코드에서 캐시/DB 분기 로직 제거, 캐시 라이브러리 결합 |
| **Write-Through** | 앱이 캐시에 쓰면 캐시가 **동기적으로** DB에도 즉시 기록 후 성공 반환 | **높음 (항상 최신)** | **느림** (2개 계층 동기 쓰기) | 읽기와 쓰기 정합성이 모두 중요할 때. 단, 읽히지 않는 데이터도 캐시에 쌓이므로 TTL/LRU 필수 |
| **Write-Behind (Write-Back)** | 앱은 캐시에만 즉시 기록하고 응답, 백그라운드 워커가 배치 병합해 DB에 비동기 기록 | **낮음 (비동기 지연)** | **최상 (10~100배 IOPS 절감)** | **높음:** 캐시 노드 크래시 시 DB 미반영 데이터 유실! 조회수·좋아요 카운터·IoT 좌표처럼 일부 유실 허용 + 동일 키 빈번 갱신에 최적 |

> **왜 Cache-Aside에서 쓰기 시 '캐시 갱신(Update)' 대신 '캐시 삭제(Delete)'를 쓸까?**
> 트랜잭션 A(값=1)와 트랜잭션 B(값=2)가 동시에 발생해 DB에는 `A → B` 순으로 커밋되어 최종 DB 값이 `2`가 되었지만, 네트워크 지연으로 캐시 업데이트가 `B → A` 순으로 도착하면 캐시에는 영구히 구버전 값 `1`이 남습니다(Write-Order Inversion). 반면 **DB 업데이트 후 캐시 키를 삭제(Invalidate)**하면, 다음 읽기 요청이 DB의 최신값 `2`를 읽어 적재하므로 스테일 잔존 위험을 크게 줄일 수 있습니다.
> *(참고: DB 업데이트 후 삭제 전 찰나에 다른 읽기 요청이 구버전 값을 읽어 캐시에 다시 넣는 극단적 Race까지 줄이려면 `Delayed Double Delete`나 DB Binlog CDC 기반 비동기 캐시 삭제를 사용합니다.)*

### 4.2 대규모 캐시 3대 장애 모드 (Stampede · Avalanche · Penetration)

실무 장애 리뷰에서 가장 자주 혼동되는 세 가지 캐시 장애와 각각의 정확한 방어 처방입니다.

| 장애 유형 | 발생 메커니즘 | DB에 미치는 현상 | 정확한 아키텍처 방어 기법 |
| :--- | :--- | :--- | :--- |
| **1. Cache Stampede (Thundering Herd / Dogpile)** | 트래픽이 몰리는 **단일 핫 키(Hot Key)**의 TTL이 만료되는 순간, 수천 개 스레드가 동시에 Cache Miss를 겪고 DB에 동일한 무거운 쿼리를 중복 실행 | 특정 쿼리 1종이 DB CPU 100% 점유 → 연쇄 타임아웃 | ① **Singleflight (Request Coalescing):** 동일 프로세스/노드 내 같은 키 미스를 1개 DB 호출로 병합<br>② **Distributed Mutex Lock:** 1개 요청만 락을 잡고 DB 조회(나머지는 짧은 대기 후 캐시 재조회)<br>③ **PER (Probabilistic Early Expiration):** TTL 만료 직전에 확률적으로 백그라운드 선제 갱신 |
| **2. Cache Avalanche (캐시 눈사태)** | 배치 작업으로 적재된 **수십만 개의 서로 다른 키들이 동일한 TTL(예: 정각 00:00)**로 설정되어 한꺼번에 만료되거나 Redis 클러스터 전체 다운 | DB 전반의 모든 테이블로 대규모 Read 스파이크 유입 | ① **Jittered TTL:** 기본 TTL에 무작위 오프셋 추가 (`ttl = 3600 + random(0, 600)`)<br>② **L1(로컬 인메모리 Caffeine/Go-cache) + L2(Redis)** 2단계 캐싱<br>③ Redis Sentinel/Cluster 고가용성 + Circuit Breaker 폴백 |
| **3. Cache Penetration (캐시 관통)** | 악의적 공격자나 버그가 **DB에도 아예 존재하지 않는 키**(예: `user_id = -999`, 무작위 UUID)를 초당 수만 번 요청 → 캐시도 Miss, DB도 0건 반환이라 캐싱 안 됨 | 매 요청이 캐시를 뚫고(Penetrate) DB 인덱스/풀스캔을 직접 타격 | ① **Bloom Filter (블룸 필터):** 캐시 앞단에서 "존재 가능성 없음"을 $O(k)$ 비트 연산으로 100% 차단 (False Negative = 0)<br>② **Null Object Caching:** 미존재 키도 빈 값(`NULL`)으로 짧은 TTL(30~60s) 캐싱 *(단, 무작위 키 공격 시 캐시 메모리 고갈 주의 → Bloom Filter가 근본 해법)* |

```
[완전 방어형 Read Path 파이프라인]
Request(key)
  │
  ├─▶ [1. L1 Local Cache (Process RAM)] ──Hit──▶ Return (0.01ms, Hot Key 99% 흡수)
  │
  ├─▶ [2. Bloom Filter Check] ──Not Exist (100% 확신)──▶ Return 404 (DB 보호!)
  │
  ├─▶ [3. L2 Redis Cluster (Jittered TTL)] ──Hit──▶ Populate L1 & Return (0.5ms)
  │
  └─▶ [4. Singleflight / Mutex Lock] ──1명만 DB Query──▶ Null이면 짧은 TTL 캐싱, 데이터 있으면 적재 후 대기 스레드에 공유
```

### 4.3 메모리 축출 정책(Eviction Policy) 및 Big Key 회피
- **`allkeys-lru` vs `allkeys-lfu`:** 단순 순수 캐시로 쓸 때 `volatile-lru`는 TTL이 없는 키 때문에 OOM 에러를 낼 수 있습니다. 순수 캐시는 **`allkeys-lru`** 또는 최근성보다 빈도를 중시하는 Hot Key 환경의 **`allkeys-lfu`**를 선택합니다. 반면, 세션·분산 락·Rate Limiter 상태가 공존하는 Redis 인스턴스는 절대 캐시와 섞지 말고 인스턴스를 분리해 **`noeviction`**으로 설정해야 락이나 결제 멱등성 키가 갑자기 삭제되는 참사를 막을 수 있습니다.
- **Big Key & Single-Thread Blocking 주의:** Redis의 명령 실행 엔진은 싱글 스레드이므로 `KEYS *`, 수백만 원소가 든 `HGETALL`, 수십 MB 문자열 삭제(`DEL`)는 수백 ms 동안 Redis 전체를 멈춥니다. 비동기 백그라운드 해제인 **`UNLINK`**를 쓰고, `KEYS` 대신 커서 기반 **`SCAN`**, 그리고 거대한 List/Hash는 1,000개 단위 버킷으로 분할(Sharded Hash)해 저장하세요.

---

## 5. Domain 1 핵심 의사결정 요약표

| 직면한 문제 / 시나리오 | 오답(피해야 할 선택) | Staff Architect 정답 |
| :--- | :--- | :--- |
| 전 세계 PoP의 동시 캐시 만료로 Origin DB 폭주 | Origin 스케일 업 또는 TTL 무한 연장 | **CDN Origin Shield + `stale-while-revalidate`** |
| gRPC HTTP/2 연결이 신규 백엔드 파드로 분산 안 됨 | L4 NLB 인스턴스 추가 또는 Round-Robin | **L7 Proxy(Envoy/ALB) 요청 단위 분산** 또는 Client-side LB |
| 캐시 서버 1대 증설 시 캐시 적중률 90% 급락 | `hash(key) % N` 모듈로 해싱 유지 | **Consistent Hashing + Virtual Nodes** |
| 정각마다 DB 트래픽이 수직 상승하고 CPU 100% | 단일 Redis 스펙 업그레이드 | **Jittered TTL (Avalanche 방어) + Singleflight (Stampede 방어)** |
| 존재하지 않는 상품 ID 대량 크롤링으로 DB 마비 | Null 값 무제한 영구 캐싱 | **Bloom Filter** + 짧은 TTL Null Caching |
| 분당 100건 API 제한에서 정각 경계 2배 트래픽 유입 | Fixed Window Counter | **Sliding Window Counter (O(1) 메모리)** 또는 **Token Bucket** |


---

## 6. 심화 아키텍처 Deep Dive: 프로토콜 튜닝 · 클러스터링 · 다중 리전 Rate Limit

### 6.1 TLS 1.3, Connection Pooling & Keep-Alive 튜닝 함정

대규모 트래픽에서 백엔드 장애의 상당수는 애플리케이션 버그가 아니라 **TCP/TLS 핸드셰이크와 소켓 고갈**에서 비롯됩니다.

- **TLS 1.3 1-RTT & 0-RTT:** TLS 1.2는 TCP 3-way 핸드셰이크(1 RTT) 후 TLS 협상에 2 RTT가 추가로 소요되어 서울-미국 간 첫 요청만 ~400ms가 걸립니다. **TLS 1.3**은 협상을 1 RTT로 단축하고 세션 재개 시 **0-RTT Early Data**를 지원합니다. 단, 0-RTT 데이터는 **Replay Attack(재전송 공격)**에 취약하므로 반드시 `GET` 같은 멱등한 읽기 요청에만 허용하고 `POST` 결제 요청에서는 0-RTT를 비활성화해야 합니다.
- **Keep-Alive Idle Timeout Race Condition (ALB ↔ Node.js/Nginx 502 에러):**
  - **장애 메커니즘:** L7 로드밸런서(예: AWS ALB)의 Keep-Alive 유휴 타임아웃이 60초인데 백엔드 애플리케이션(예: Node.js 기본 5초, Nginx 65초)의 유휴 타임아웃이 60초보다 **짧으면**, 백엔드가 먼저 TCP `FIN`을 닫는 찰나에 LB가 재사용 요청을 그 소켓으로 밀어 넣어 클라이언트에게 `502 Bad Gateway`를 반환합니다.
  - **해법:** 백엔드 서버의 `keepAliveTimeout`을 항상 앞단 L7 LB보다 **더 길게(예: LB 60s → App 65~75s)** 설정해야 LB가 먼저 안전하게 연결을 종료합니다.
- **Ephemeral Port Exhaustion (`TIME_WAIT` 고갈):** L7 프록시나 NAT 게이트웨이가 백엔드 단일 IP:Port(예: `10.0.1.5:8080`)로 매 요청 새 TCP 연결을 열면 소스 포트가 ~28,000~60,000개 한계에 도달해 `EADDRNOTAVAIL` 오류가 발생합니다. 반드시 업스트림 커넥션 풀(HTTP Keep-Alive / gRPC Channel Pool)을 재사용하고 멀티 IP 또는 `SO_REUSEPORT`를 활용하세요.

### 6.2 Redis Cluster 16,384 Hash Slots vs Memcached 멀티스레드 아키텍처

| 비교 항목 | Redis Cluster | Memcached |
| :--- | :--- | :--- |
| **스레딩 모델** | 명령 실행 **Single-Threaded** (Redis 6+ I/O 스레드 선택) — O(N) 명령 시 블로킹 주의 | **Multi-Threaded** 워커 — 단순 `GET/SET` CPU 코어 수 선형 확장 유리 |
| **데이터 구조** | String, Hash, List, Set, **Sorted Set(ZSET)**, Stream, HyperLogLog, Geo, **Lua Script** | 단순 Key-Value (최대 1MB 슬랩 할당) |
| **샤딩 방식** | **16,384개 고정 Hash Slot** (`CRC16(key) % 16384`), 클러스터 내장 리밸런싱 | 클라이언트 측 **Consistent Hashing** (노드 간 Gossip 통신 없음) |
| **영속성 & 복제** | RDB 스냅샷 + AOF 로그, Master-Replica 자동 Failover (Sentinel/Cluster) | **순수 휘발성 (No Persistence, No Replication)** |
| **해시 태그(Hash Tag)** | `{user123}:profile`, `{user123}:cart` → 중괄호 내부만 해싱해 동일 슬롯 배치 (트랜잭션/Lua 지원) | 해당 없음 (단일 키 단위) |
| **선택 기준** | 순위표(ZSET), Rate Limiter(Lua), 세션, 분산 락, PUB/SUB 등 **다기능 인메모리 상태 저장소** | 수십만 코어 규모에서 100바이트 이하 단순 HTML/객체만 극한 속도로 캐싱할 때 |

> **왜 Redis Cluster는 16,384(2^14)개의 해시 슬롯만 쓸까? (면접 단골 질문):**
> Redis Cluster 노드들은 매초 Gossip Heartbeat 패킷을 주고받으며 자신의 슬롯 소유권 비트맵을 실어 보냅니다. `16,384 bits = 2 KB`로 패킷 크기가 매우 작아 수백 대 클러스터에서도 Gossip 오버헤드가 낮습니다. 만약 $2^{16} = 65,536$ 슬롯을 썼다면 비트맵만 매 패킷 `8 KB`가 되어 네트워크 대역폭을 낭비하며, 실제로 Redis Cluster 권장 최대 마스터 노드 수가 ~1,000대이므로 16,384개면 노드당 수십 개 슬롯 분할에 충분합니다.

### 6.3 다중 리전(Multi-Region) 분산 Rate Limiting 동기화 전략

글로벌 서비스에서 서울 리전과 미국 리전의 API 게이트웨이가 동일한 사용자의 분당 100건 할당량을 공유해야 할 때, 매 요청마다 대륙 간 중앙 Redis(예: 미국)로 동기 왕복하면 모든 서울 요청에 `+130ms` RTT가 붙습니다.

1. **로컬 버킷 배치 동기화 (Local Quota Leasing + Async Sync):** 각 리전 PoP는 로컬 Redis에서 즉시 O(1)로 검사(0.5ms)하고, 100~500ms 주기로 백그라운드에서 리전 간 카운터 델타를 비동기 병합(CRDT G-Counter 방식)하거나 중앙 코디네이터로부터 "10개 토큰 묶음(Batch Lease)"을 미리 할당받아 로컬에서 소비합니다.
2. **트레이드오프:** 비동기 동기화 주기(예: 500ms) 동안 소량의 초과 허용(Soft Limit Drift)이 발생할 수 있지만, 가용성과 초저지연 SLO를 지킬 수 있습니다. 결제 한도처럼 1건 초과도 절대 안 되는 Hard Limit은 사용자 홈 리전(Home Region Affinity)으로만 쓰기 라우팅해 단일 리전 내 원자적 검사를 수행합니다.


### 6.4 Surrogate-Key (Tag-Based) CDN 무효화 & Singleflight 구현 패턴

대규모 이커머스 상품 상세 API나 뉴스 기사 페이지가 CDN에 캐싱되어 있을 때, "특정 판매자(Seller)가 상품 가격을 수정하면 해당 판매자가 포함된 50개의 카테고리/검색/상세 URL 캐시를 한 번에 날려야 한다"는 요구가 흔합니다.
- **URL Prefix Purge의 한계:** URL이 수십 개 변형(`?sort=price`, `?page=2`)을 가지면 모든 URL 조합을 열거해 Purge API를 호출하는 것이 불가능합니다.
- **Surrogate-Key (Cache-Tag) 기반 $O(1)$ 일괄 무효화:**
  - Origin 응답 헤더에 `Surrogate-Key: product-991 seller-42 category-electronics`를 실어 보내고, CDN이 엣지 전송 직전 이 헤더를 제거(`strip`)해 클라이언트에 숨깁니다.
  - 판매자 정보가 바뀌면 CDN 관리 API에 `PURGE Surrogate-Key: seller-42`를 **단 1회 호출**해 수만 개 연관 URL 캐시를 150ms 이내에 전 세계 엣지에서 동시 무효화합니다.

#### Singleflight (In-Process Request Coalescing) 의사코드
단일 앱 인스턴스 내에서 동일 핫 키가 만료되었을 때 수백 개 고루틴/코루틴이 DB를 동시에 찌르지 않도록 통합합니다:
```go
// Singleflight 패턴: 동일 key에 대한 동시 요청 중 1개만 fn()을 실행하고 결과를 공유
func GetProductWithCoalescing(ctx context.Context, productID string) (*Product, error) {
    if cached := l1Cache.Get(productID); cached != nil {
        return cached, nil
    }
    val, err, _ := sfGroup.Do("prod:"+productID, func() (any, error) {
        // 1. L2 Redis 재확인 (다른 파드가 이미 채웠을 수 있음)
        if rVal, ok := redisClient.Get(ctx, "prod:"+productID); ok {
            return rVal, nil
        }
        // 2. DB 단 1회 조회 후 Jittered TTL로 Redis 적재
        prod, err := db.QueryProduct(ctx, productID)
        if err != nil {
            return nil, err
        }
        ttl := 300*time.Second + time.Duration(rand.Intn(60))*time.Second
        redisClient.Set(ctx, "prod:"+productID, prod, ttl)
        return prod, nil
    })
    return val.(*Product), err
}
```
- **주의:** `sfGroup.Do` 내부에서 `ctx` 취소(첫 번째 요청자가 브라우저를 닫아 취소됨)가 발생하면 대기하던 나머지 500명의 요청까지 모두 `context.Canceled`로 실패할 수 있으므로, 내부 DB 호출에는 **`context.WithoutCancel(ctx)` + 독립 타임아웃**을 걸어야 연쇄 취소를 막습니다.
