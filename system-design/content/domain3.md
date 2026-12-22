# Domain 3: 비동기 메시징 · 복원력 · MSA (25%)

**Domain 3 (25%, 500문항)**은 분산 마이크로서비스 환경에서 네트워크 실패, 부분 장애(Partial Failure), 느린 다운스트림(Slow Downstream), 그리고 트래픽 폭주가 발생했을 때 **데이터 무결성을 지키고 연쇄 장애(Cascading Failure)를 차단하는 엔지니어링 패턴**을 다룹니다.

> **핵심 원칙:** 단일 머신 내부의 함수 호출은 성공 아니면 실패지만, 분산 네트워크 호출에는 **"요청이 도착했는지, 처리됐는지, 응답만 유실됐는지 알 수 없는 불확실 상태(Timeout/Unknown)"**가 존재합니다. Staff Architect는 실패를 예외가 아니라 정상 흐름의 일부로 설계해야 합니다.

---

## 1. 비동기 메시징과 데이터-이벤트 원자성

### 1.1 Dual-Write 안티패턴과 Transactional Outbox Pattern

주문 서비스가 주문을 DB에 저장(`INSERT INTO orders`)한 뒤 Kafka로 `OrderCreated` 이벤트를 발행할 때, 아래처럼 순차 호출하는 **Dual-Write**는 분산 시스템에서 가장 흔하고 치명적인 데이터 불일치 원인입니다.

```python
# ❌ 치명적 Dual-Write 안티패턴
db.execute("INSERT INTO orders ...")
db.commit()          # (1) DB 커밋 성공!
kafka.send("orders") # (2) 여기서 네트워크 끊김/OOM 크래시 발생 시 결제·배송 이벤트 영구 유실!

# 반대로 kafka.send()를 먼저 하고 db.commit()을 하면:
# Kafka는 나갔는데 DB 롤백 시 존재하지 않는 주문에 대해 결제가 실행되는 유령 이벤트 발생!
```

**해법: Transactional Outbox Pattern + CDC (Change Data Capture)**
DB 커밋과 이벤트 발행을 2PC(분산 트랜잭션)로 묶는 대신, **동일한 로컬 ACID DB 트랜잭션** 안에 비즈니스 테이블과 아웃박스 테이블을 함께 기록합니다.

```sql
BEGIN;
  INSERT INTO orders (order_id, user_id, amount, status)
  VALUES ('ord_991', 'usr_42', 50000, 'CREATED');

  INSERT INTO outbox_events (event_id, aggregate_id, event_type, payload, created_at)
  VALUES ('evt_771', 'ord_991', 'OrderCreated', '{"amount":50000}', NOW());
COMMIT;
```

그다음 별도의 릴레이 프로세스가 아웃박스 테이블의 이벤트를 Kafka로 전달합니다. 릴레이 방식에는 두 가지가 있습니다:

| 아웃박스 릴레이 방식 | 동작 원리 | 지연(Latency) | DB 부하 및 트레이드오프 |
| :--- | :--- | :---: | :--- |
| **Polling Publisher** | 워커가 주기적으로 `SELECT * FROM outbox WHERE published = false` 폴링 후 `UPDATE published = true` | 수백 ms ~ 수초 | 구현 단순, 하지만 초당 수만 건 시 DB 인덱스 폴링·삭제 IOPS 부담 증가 |
| **Transaction Log Tailing (CDC · Debezium)** | DB의 WAL(PostgreSQL) / Binlog(MySQL)를 CDC 커넥터가 실시간 스트리밍해 Kafka로 발행 | **수십 ms (초저지연)** | **프로덕션 표준.** 앱 DB 폴링 부하 0, 커밋 순서 보장. 단, Debezium/Kafka Connect 운영 및 Schema Registry 필요 |

> **Outbox + CDC의 전달 보장 수준:** Debezium이나 Polling 워커가 Kafka로 이벤트를 보낸 직후 오프셋을 커밋하기 전에 크래시하면 재시작 후 동일 이벤트를 한 번 더 발행할 수 있습니다. 즉 Outbox 패턴은 **At-Least-Once(최소 1회 전달)**을 보장하므로, **소비자(Consumer) 측의 멱등성(Idempotency) 처리가 반드시 짝을 이뤄야 합니다.**

### 1.2 At-Least-Once vs At-Most-Once vs Exactly-Once 오해와 진실

| 전달 보장 수준 | 의미 | 적용 사례 | 실전 주의사항 |
| :--- | :--- | :--- | :--- |
| **At-Most-Once** | 전송 후 잊음(Fire-and-Forget). 실패 시 재시도 안 함 → 유실 가능 | 실시간 클릭 로그, 비중요 메트릭, UDP 텔레메트리 | 결제·주문·알림에 절대 사용 금지 |
| **At-Least-Once** | ACK를 받을 때까지 재시도 → 유실은 없으나 **중복 전달 가능** | 대부분의 실무 메시지 큐(Kafka, SQS, RabbitMQ) | **소비자 멱등성(Deduplication) 구현 필수** |
| **Exactly-Once (EOS)** | 메시지가 정확히 1회만 처리된 것과 동일한 최종 상태 | **Kafka-to-Kafka** 스트림 파이프라인 (Kafka Streams/Flink) | **면접 함정:** 브로커의 EOS는 외부 DB나 외부 HTTP API 호출까지 자동 보장하지 못함! |

**실무에서 종단 간(End-to-End) 실질적 Exactly-Once를 달성하는 공식:**
$$\text{Effective Exactly-Once} = \text{At-Least-Once Delivery} + \text{Idempotent Consumer}$$
소비자 DB에 `processed_events(event_id PRIMARY KEY)` 테이블을 두고, 비즈니스 로직과 동일한 로컬 트랜잭션 안에서 `INSERT INTO processed_events VALUES (:event_id) ON CONFLICT DO NOTHING`을 실행해 영향받은 행(Affected Rows)이 0이면 중복 메시지로 판단해 무시합니다.

### 1.3 Dead Letter Queue (DLQ) & Poison Pill 격리

Kafka 파티션이나 SQS 큐에서 스키마가 깨진 메시지 1건(**Poison Pill**)이 계속 예외를 던질 때 컨슈머가 오프셋을 커밋하지 않고 무한 재시도하면, 해당 파티션에 대기 중인 수십만 건의 정상 메시지가 처리되지 못하는 **Head-of-Line Blocking**이 발생합니다.
- **올바른 재시도 & DLQ 파이프라인:**
  1. 일시적 네트워크 오류 구분을 위해 **지수 백오프 기반 제한된 재시도(예: 3~5회)** 또는 Non-blocking Retry Topic(`orders-retry-5s`, `orders-retry-1m`)으로 넘깁니다.
  2. 최대 재시도 초과 또는 `4xx`/역직렬화 같은 영구적 오류(Non-retryable Error)는 즉시 **`orders-dlq` 토픽으로 격리**하고 메인 파티션 오프셋을 커밋해 정상 트래픽 흐름을 살립니다.
  3. **DLQ 운영 필수 조건:** 알림(PagerDuty/Slack), 원인 분석 메타데이터(Stack Trace, Original Partition/Offset) 헤더 첨부, 버그 수정 후 안전하게 재주입할 **Replay Tool**이 있어야 합니다. 또한 순서가 중요한 엔티티(`order_id`)라면 DLQ 격리 시 후속 이벤트 처리 보류 여부도 함께 설계해야 합니다.

---

## 2. 분산 트랜잭션(Saga) 및 API 멱등성(Idempotency)

### 2.1 2PC (Two-Phase Commit) vs Saga 패턴

전통적 RDBMS의 **2PC(XA 트랜잭션)**는 Prepare 단계와 Commit 단계를 거치며 모든 참여 DB가 코디네이터의 최종 결정을 기다리는 동안 **레코드 락을 쥔 채 블로킹(Blocking)**됩니다. 코디네이터가 크래시하거나 이종 DB·외부 결제 API가 섞여 있으면 전체 가용성이 무너집니다. 따라서 현대 클라우드 MSA는 **Saga 패턴**을 표준으로 씁니다.

```
[Saga 정상 흐름 및 역순 보상 트랜잭션(Compensating Transaction)]
  T1 (주문 생성 PENDING) ──▶ T2 (결제 승인) ──▶ T3 (재고 차감) ──▶ ❌ 실패 (재고 부족!)
                                                                         │
  C1 (주문 취소 CANCELLED) ◀── C2 (결제 환불) ◀───────────────────────────┘
```

| 비교 차원 | Saga Choreography (코레오그래피) | Saga Orchestration (오케스트레이션) |
| :--- | :--- | :--- |
| **조율 주체** | 없음 — 각 서비스가 도메인 이벤트를 발행·구독해 연쇄 반응 | **중앙 Saga Orchestrator**(Temporal, AWS Step Functions 등)가 명령(Command) 지휘 |
| **결합도** | 이벤트 토픽을 통한 느슨한 결합 | 각 참여 서비스는 오케스트레이터의 지시에 응답 (의존성 단방향) |
| **가시성·디버깅** | **낮음** (서비스가 늘면 전체 흐름과 현재 단계 파악 극난) | **매우 높음** (오케스트레이터 상태 머신에서 진행 단계·재시도·보상 일목요연) |
| **순환 의존 위험** | 서비스 A → B → A 순환 이벤트 루프 발생 위험 높음 | 오케스트레이터가 중앙 통제하므로 순환 의존 없음 |
| **단일 장애점 / 비대화** | 중앙 병목 없음 | 오케스트레이터가 비즈니스 로직을 품어 **God Service화**되지 않도록 주의 |
| **최적 적용 규모** | 참여 서비스 **2~4개**의 단순한 비동기 연쇄 작업 | **5개 이상 다단계**, 조건부 분기·타임아웃·복잡한 역순 보상이 필요한 결제/예약 |

#### Saga의 격리성(Isolation) 부재 문제와 ACD 대책 (Countermeasures)
Saga는 ACID 중 **I(Isolation, 격리성)가 없습니다.** `T1(주문 생성)`이 커밋된 직후 `T2(결제)`가 끝나기 전에 다른 요청이 해당 주문을 조회하거나 수정하는 Anomaly(Lost Update, Dirty Read)가 발생할 수 있습니다. 이를 막기 위한 실무 대책 3가지입니다:
1. **Semantic Lock (의미론적 락):** `T1`에서 주문을 `CREATED`가 아닌 `PENDING` 상태로 커밋하고, 타 작업이 `PENDING` 레코드를 건드리지 못하게 애플리케이션 레벨에서 보호한 뒤 마지막 `Pivot Transaction` 이후 `CONFIRMED`로 확정합니다.
2. **Commutative Updates (교환 법칙 연산):** 계좌 잔액을 `setBalance(100)`으로 덮어쓰지 않고 `debit(50)` / `credit(50)` 같은 가감 연산으로 설계해 보상 순서가 뒤바뀌어도 최종 결과가 같게 만듭니다.
3. **Pivot Transaction 기준 구분:** Saga의 트랜잭션은 **Compensatable**(취소 가능: 예약 생성), **Pivot**(성패의 분기점: 카드 최종 승인), **Retriable**(Pivot 성공 후 반드시 끝까지 재시도로 성공시켜야 하는 단계: 배송 지시·포인트 적립)으로 나누어 설계합니다.

### 2.2 Idempotency Key (멱등성 키) 프로덕션 상태 머신

모바일 앱이 결제 API(`POST /v1/payments`)를 호출했는데 서버는 결제를 완료하고 응답을 보내기 직전 지하철 터널에서 네트워크가 끊겼다면, 클라이언트는 결과를 모르므로 안전하게 재시도해야 합니다. 이때 이중 결제를 막는 표준 메커니즘이 **`Idempotency-Key` (Stripe 표준)**입니다.

| 상태 전이 및 시나리오 | 서버 처리 로직 (원자적 DB 트랜잭션 / Redis Lua) | HTTP 응답 |
| :--- | :--- | :--- |
| **1. 최초 요청 (`key_abc`, payload hash `H1`)** | `idempotency_records`에 `(key_abc, H1, IN_PROGRESS)` 원자적 `INSERT` 성공 → 결제 처리 후 상태를 `COMPLETED`로 갱신하고 응답 본문/상태코드 저장 | `200 OK` (실제 결제 결과) |
| **2. 동일 키 + 다른 페이로드 (`key_abc`, `H2 != H1`)** | 클라이언트가 1만 원 결제 키를 5만 원 요청에 재사용한 버그! 저장된 `H1`과 불일치 즉시 감지 | **`422 Unprocessable Entity`** (파라미터 불일치 차단) |
| **3. 처리 중 동시 도착 (`IN_PROGRESS`)** | 앞선 요청이 아직 PG사 응답 대기 중인데 더블 클릭/재시도 도착 → 중복 실행 막고 즉시 충돌 반환 | **`409 Conflict`** (`Retry-After` 제공) |
| **4. 완료 후 재시도 (`COMPLETED`, `H1 == H1`)** | PG사를 다시 호출하지 않고 저장해 둔 기존 응답 상태코드와 JSON 본문을 그대로 재생(Replay) | `200 OK` (캐시된 최초 응답) |

> **실전 포인트:** `Idempotency-Key` 레코드에는 반드시 **TTL(예: 24~72시간)**을 두어 테이블 무한 비대화를 막고, **외부 PG사 호출 전 `IN_PROGRESS` 커밋 → PG 호출 → `COMPLETED` 커밋** 순서로 분리해 DB 트랜잭션이 외부 HTTP I/O를 쥔 채 커넥션 풀을 고갈시키지 않도록 설계해야 합니다.

---

## 3. 장애 격리와 복원력 엔지니어링 패턴

### 3.1 Circuit Breaker (서킷 브레이커) & Bulkhead (격벽)

```
[Circuit Breaker 3-State Machine]
         실패율/SlowCall율 > 임계치 (예: 최근 100건 중 50% 실패)
  ┌──────────┐ ─────────────────────────────────────────────▶ ┌──────────┐
  │  CLOSED  │                                                │   OPEN   │ (Fail-Fast!
  │ (정상통과)│ ◀───────────────────────────────────────────── │ (즉시차단)│  폴백 반환)
  └──────────┘   시험 요청 전부 성공                            └──────────┘
       ▲                                                            │
       │            일부 실패 시 다시 OPEN                           │ Wait Duration 경과
       └─────────────────────── ┌───────────┐ ◀─────────────────────┘
                                │ HALF-OPEN │ (소수 시험 요청만 통과)
                                └───────────┘
```

- **Circuit Breaker 설계 주의사항:**
  - `400 Bad Request`나 `404 Not Found` 같은 **비즈니스/클라이언트 오류는 서킷 실패 카운트에 절대 포함하면 안 됩니다.** 그렇지 않으면 악의적 클라이언트가 잘못된 파라미터만 100번 보내서 서킷을 강제 `OPEN`시켜 정상 사용자까지 서비스 장애(Self-DoS)를 일으킬 수 있습니다. 오직 `5xx`, 연결 거부, 타임아웃만 실패로 집계하세요.
  - **Retry와 Circuit Breaker 순서:** 서킷이 `OPEN` 상태일 때는 재시도(Retry)조차 하지 않고 즉시 폴백을 타야 하므로, 일반적으로 **Retry가 바깥쪽에서 Circuit Breaker를 감싸되 `CallNotPermittedException`은 재시도하지 않도록** 설정합니다.
- **Bulkhead (격벽) 패턴:**
  - **Thread/Semaphore/Connection Pool 격리:** 주문 API와 비핵심 통계/추천 API가 동일한 HTTP 클라이언트 커넥션 풀이나 DB 커넥션 풀을 공유하면, 추천 서비스가 느려질 때 모든 커넥션이 추천 요청에 묶여 핵심 주문 API까지 503으로 죽습니다.
  - 서비스/우선순위별로 커넥션 풀과 워커 스레드 풀(또는 Semaphore 동시성 상한)을 분리하면, 추천 풀 20개가 꽉 차더라도 주문 풀 80개는 100% 정상 동작합니다.

### 3.2 Retry Storm 방지: Exponential Backoff + Full Jitter & Retry Amplification

장애에서 갓 복구 중인 서버에 수만 개 클라이언트가 `1초마다` 혹은 동일한 지수 간격(`2s, 4s, 8s`)으로 일제히 재시도하면 **Thundering Herd(Retry Storm)**가 발생해 서버를 영구히 눕힙니다.

- **Full Jitter 공식 (AWS Architecture Blog 권장):**
  $$\text{sleep} = \text{random}\left(0, \min(\text{cap}, \text{base} \times 2^{\text{attempt}})\right)$$
  무작위 범위를 `0 ~ 지수 상한` 전체로 퍼뜨려 동시 재시도 파형을 완전히 평탄화합니다.
- **Retry Amplification (재시도 증폭) 함정:**
  `Client → Gateway → Order Service → Payment Service → DB`처럼 4홉 깊이의 MSA에서 **모든 계층이 각각 3회씩 재시도**하면, 최하단 DB가 1번 느려졌을 때 들어오는 총 요청 수는 $3^4 = \mathbf{81\text{배}}$로 폭증해 **Metastable Failure(복구 불가능한 자가 증폭 장애)**에 빠집니다.
  - **해법:** 재시도는 원칙적으로 **최외곽 또는 호출 체인의 단 1개 계층**에서만 수행하고, 서비스 내부에는 **Retry Budget(예: 전체 트래픽의 최대 10~20%까지만 재시도 허용)**과 **Deadline Propagation**을 둡니다.

### 3.3 Deadline Propagation (마감 시한 전파) & Hedged Requests

- **Deadline Propagation:** API 게이트웨이가 클라이언트에 `2,000ms` SLA를 약속했다면, 요청 헤더(`grpc-timeout` 또는 `X-Request-Deadline`)에 **남은 시간 예산**을 실어 보냅니다. A(300ms 소모) → B(1,800ms 소모) 시점에서 이미 남은 예산이 `-100ms`라면, B는 C와 DB를 호출하지 않고 즉시 중단합니다. 이미 게이트웨이가 504를 보낸 뒤 하위 DB가 무의미한 쿼리를 돌리는 "좀비 작업 낭비"를 막습니다.
- **Hedged Requests (꼬리 지연 절감):** 분산 스토리지 읽기에서 95%는 5ms 만에 오는데 1%가 가비지 컬렉션 등으로 500ms가 걸릴 때, 요청 후 **p95 시간(예: 10ms)이 지나도 응답이 없으면 다른 복제본 노드에 동일한 멱등 읽기 요청을 1개 더 보내고 먼저 오는 응답을 채택**(나머지는 취소)합니다. 전체 부하는 고작 **~5%만 증가**하면서 p99 Tail Latency를 10배 이상 낮출 수 있습니다. *(단, 반드시 멱등한 읽기 전용 연산에만 적용하고 쓰기에는 절대 금지!)*

---

## 4. 과부하 제어(Overload Control)와 관측성(Observability)

### 4.1 Backpressure & Adaptive Load Shedding (메타안정적 장애 방어)

시스템 수용 한계(예: 10,000 RPS)를 넘어 `15,000 RPS`가 들어올 때 무제한 큐(Unbounded Queue)에 요청을 계속 쌓아두면 어떤 일이 벌어질까요?

```
Goodput (유효 처리량)
  ▲
  │        /‾‾‾\  ◀── Adaptive Load Shedding (초과 5K만 503 조기 드롭 → 10K 생존!)
  │       /     ‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾
  │      /   \
  │     /     \   ◀── 무제한 큐 / 타임아웃 방치 시: 대기열 폭증 + 클라이언트 재시도
  │    /       \      → 모든 요청이 타임아웃 만료된 뒤에야 처리되어 Goodput = 0 붕괴!
  └───┴─────────┴──────────────────────▶ 유입 트래픽 (Offered Load)
               10K (수용한계)
```

1. **Backpressure (배압 제어):** 소비자의 처리 속도를 생산자가 넘지 않도록 **Bounded Queue**를 두고, Reactive Streams(`request(n)`)처럼 소비자가 처리 가능한 만큼만 Pull하거나 큐 포화 시 생산자에게 즉시 `429`를 반환해 **OOM 크래시**를 막습니다.
2. **Adaptive Load Shedding (Little's Law 기반):** 단순 CPU %만 보면 지연 폭발을 늦게 잡습니다. Little's Law($L = \lambda \cdot W$)에 따라 서버 내 **동시 실행 중인 요청 수(In-flight Concurrency)**나 **큐 체류 시간(Queue Sojourn Time, 예: 50ms 초과 시 이미 썩은 요청)**을 감시해 초과 시 즉시 드롭합니다. 이때 **비즈니스 중요도 우선순위(`결제 > 장바구니 > 추천 > 분석 로그`)**를 매겨 낮은 우선순위부터 먼저 버리면 핵심 매출 기능은 100% 살아남습니다.

### 4.2 Graceful Degradation (우아한 성능 저하)과 가용성 곱셈 법칙

한 화면을 그리기 위해 10개의 마이크로서비스를 **직렬·필수 동기 호출**로 묶었고 각 서비스 가용성이 `99.9%`라면, 전체 화면의 가용성은 다음과 같이 급락합니다.
$$\text{Total Availability} = 0.999^{10} \approx \mathbf{99.0\%} \text{ (연간 다운타임 8.7시간 → 87.6시간으로 10배 악화!)}$$

이를 피하려면 의존성을 두 그룹으로 엄격히 분류해야 합니다:
- **Fail-Closed (차단 필수 — 강결합):** 사용자 인증/JWT 검증, 결제 잔액 차감, 권한(ACL) 확인. 장애 시 안전한 거절(`503`)이 정답.
- **Fail-Open (Graceful Degradation — 폴백 허용):** 개인화 ML 추천(→ 사전 계산된 글로벌 인기 Top 20 정적 캐시 반환), 실시간 리뷰 별점(→ 리뷰 영역 숨김 또는 캐시된 어제 값 반환). 핵심 구매 여정이 100% 유지됩니다.

### 4.3 Distributed Tracing: Head-Based vs Tail-Based Sampling

초당 10만 건 트래픽 환경에서 모든 분산 트레이스 스팬을 저장하면 하루 수십 TB의 비용이 발생합니다.

| 샘플링 방식 | 결정 시점 | 장점 | 치명적 한계 및 아키텍처 해법 |
| :--- | :--- | :--- | :--- |
| **Head-Based Sampling** | 요청 진입점(Ingress)에서 난수로 결정 (예: 1%만 수집) | 구현이 매우 단순하고 메모리 버퍼 불필요 | **치명적 한계:** 전체의 0.01% 빈도로 터지는 희귀 500 에러나 p99 지연 스파이크 트레이스의 **99%가 시작 시점에 버려짐** |
| **Tail-Based Sampling** | 요청의 모든 스팬이 끝난 뒤 수집기(OTel Collector)에서 결정 | **에러(`status=ERROR`)와 고지연(`duration > 1s`) 트레이스는 100% 보존**, 정상 요청은 0.5%만 저장 | 동일 `trace_id`의 모든 스팬이 같은 Collector 인스턴스에 모여야 하므로 **Trace-ID 기반 Load-Balancing Exporter(일관 해싱)**와 Collector 메모리 버퍼 관리 필수 |

---

## 5. Domain 3 핵심 의사결정 요약표

| 직면한 문제 / 시나리오 | 오답(피해야 할 선택) | Staff Architect 정답 |
| :--- | :--- | :--- |
| DB 커밋 후 `kafka.send()` 실패로 주문-결제 데이터 불일치 | Kafka Retry 횟수 증가 또는 2PC XA 적용 | **Transactional Outbox Pattern + Debezium CDC + 멱등 소비자** |
| 8단계 복합 주문·결제·배송·정산 워크플로우 및 보상 | 이벤트만 흩뿌리는 Choreography | **Saga Orchestration (Temporal/Step Functions)** + Semantic Lock |
| 네트워크 끊김 후 결제 POST 재시도로 고객 카드 2중 결제 | 클라이언트 버튼 비활성화(UI 의존) | **Idempotency-Key 상태 머신 (`IN_PROGRESS`/`COMPLETED` + Payload Hash)** |
| 비핵심 추천 API 지연으로 전체 웹 서버 워커 스레드 고갈 | 타임아웃 30초 연장 또는 Pod 무작정 오토스케일 | **Bulkhead 풀 격리 + Circuit Breaker(Fail-Fast) + Static Fallback** |
| 장애 복구 직후 수만 개 클라이언트가 동시에 재접속해 재다운 | 고정 2초 간격 무한 재시도 | **Exponential Backoff + Full Jitter + Retry Budget** |
| 0.05% 빈도의 간헐적 타임아웃 근본 원인(RCA) 추적 불가 | 1% Head-Based Sampling 비율만 5%로 상향 | **W3C Trace Context + Tail-Based Sampling (에러·고지연 100% 수집)** |


---

## 6. 심화 아키텍처 Deep Dive: Kafka 파티션 리밸런싱, Outbox SMT & SLO 번 레이트

### 6.1 Kafka Consumer Group Rebalancing: Eager vs Cooperative Sticky

대규모 이벤트 기반 아키텍처에서 Kafka 컨슈머 파드 1대가 배포(Rolling Update)나 오토스케일링으로 추가·종료될 때 **Consumer Rebalance**가 일어납니다.

- **Eager Rebalance (Stop-the-World 함정):**
  - 기존 기본 파티션 할당 전략(`RangeAssignor`, `RoundRobinAssignor`)은 리밸런싱이 시작되면 **모든 컨슈머가 현재 소유한 모든 파티션 소비를 전면 중단(Revoke All)**하고, Group Coordinator가 파티션을 새로 재분배할 때까지 전체 토픽 처리가 수초~수십 초 멈춥니다.
  - 특히 `max.poll.interval.ms` 내에 1개 배치 처리를 끝내지 못한 느린 컨슈머가 그룹에서 쫓겨나면 연쇄 리밸런싱 폭풍(Rebalance Storm)이 발생해 컨슈머 랙이 폭발합니다.
- **CooperativeStickyAssignor (점진적 무중단 리밸런싱):**
  - **Incremental Cooperative Rebalancing**을 사용해, 이동이 꼭 필요한 일부 파티션만 기존 컨슈머에서 회수해 새 컨슈머에게 넘기고, **나머지 90% 이상의 파티션은 중단 없이 계속 메시지를 소비**합니다.
  - 여기에 **Static Group Membership(`group.instance.id`)**을 결합하면 파드 롤링 재시작 시 `session.timeout.ms` 이내에 복구될 경우 아예 리밸런싱 자체를 건너뛰어 파티션 이동 오버헤드를 0으로 줄일 수 있습니다.

### 6.2 Kafka 파티션 수 산정 및 Key 순서 보장 함정

1. **파티션 수 결정 공식:**
   - 토픽 목표 처리량 $T$ (예: `100 MB/s`), 단일 파티션 생산 속도 $p$ (`10 MB/s`), 단일 파티션 소비 속도 $c$ (`5 MB/s`)라면 최소 파티션 수는 $\max(T/p, T/c) = 100/5 = \mathbf{20\text{개}}$ 이상이어야 합니다.
   - 단, 한 토픽의 파티션을 무조건 10,000개로 늘리면 브로커 파일 디스크립터, 리더 선출 시간, End-to-End 복제 지연, 메모리 버퍼가 급증하므로 **향후 2~3년 확장 목표(컨슈머 최대 병렬 인스턴스 수)**의 약 2배 수준(예: 12, 24, 48, 96)으로 잡는 것이 실무 표준입니다.
2. **순서 보장(Ordering)과 Hot Partition 트레이드오프:**
   - `order_id`를 파티션 키로 쓰면 동일 주문의 `Created → Paid → Shipped` 이벤트가 **항상 같은 파티션**으로 들어가 순서가 보장됩니다.
   - 반면 B2B 멀티테넌트 시스템에서 `tenant_id`를 파티션 키로 썼는데 1개 대형 엔터프라이즈 고객사가 전체 트래픽의 80%를 차지하면 **단일 파티션·단일 컨슈머만 포화되는 Hot Partition**이 발생합니다. 이때는 `(tenant_id, entity_id)`처럼 더 세밀한 복합 키로 쪼개어 순서 보장 단위를 "엔터티 단위"로 좁혀야 병렬 처리가 살아납니다.

### 6.3 Outbox + Debezium SMT(Single Message Transform) 실전 파이프라인

Outbox 테이블에 쌓인 행을 Debezium으로 읽으면 기본적으로 `dbserver1.public.outbox_events`라는 단일 토픽으로 원본 Debezium Envelope JSON이 나갑니다. 실전에서는 **Outbox Event Router SMT**를 설정해 도메인별 토픽으로 깔끔하게 분기합니다.

```json
{
  "name": "order-outbox-connector",
  "config": {
    "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
    "table.include.list": "public.outbox_events",
    "transforms": "outbox",
    "transforms.outbox.type": "io.debezium.transforms.outbox.EventRouter",
    "transforms.outbox.table.field.event.id": "event_id",
    "transforms.outbox.table.field.event.key": "aggregate_id",
    "transforms.outbox.table.field.event.type": "event_type",
    "transforms.outbox.table.field.event.payload": "payload",
    "transforms.outbox.route.by.field": "aggregate_type",
    "transforms.outbox.route.topic.replacement": "domain.events.${routedByValue}"
  }
}
```
- **아키텍처 팁:** Outbox 테이블은 쓰기 후 즉시 커밋된 행을 주기적으로 `DELETE`하거나 **일별 시간 파티션(Range Partitioning)**으로 만들어 `DROP PARTITION`으로 날려야 합니다. PostgreSQL에서 대량 `DELETE`만 반복하면 **Dead Tuple(MVCC Bloat)**이 쌓여 Autovacuum 부하와 테이블 풀스캔 지연이 폭증하기 때문입니다. (더 나아가 트랜잭션 안에서 `INSERT` 후 같은 트랜잭션이나 직후 트리거 없이 **트랜잭션 로그에만 남기고 즉시 삭제**하거나 일별 파티션 드롭을 쓰는 것이 고성능 패턴입니다.)

### 6.4 Chaos Engineering & Multi-Window SLO Error Budget Burn Rate

복원력 패턴(Circuit Breaker, Bulkhead, Failover)은 **장애가 실제로 터지기 전에 검증하지 않으면 설정 오류로 작동하지 않는 경우**가 많습니다.
- **GameDay & Fault Injection:** 프로덕션과 동일한 트래픽/카나리 파드에 인위적으로 **패킷 지연(+500ms), 10% HTTP 503 주입, 단일 AZ 네트워크 블랙홀, Primary DB 강제 Failover**를 주기적으로 주입해 서킷 브레이커 Open 전환, Fallback UI 동작, 모니터링 알람 발동을 검증합니다.
- **SLO Error Budget Burn Rate Alerting (Google SRE 표준):**
  - 30일 기준 가용성 `99.9%` SLO라면 허용 오류 예산(Error Budget)은 `0.1%`(약 43.2분)입니다.
  - 단순 "에러율 > 1%면 알람"은 1분 튐에도 새벽 오탐을 울리고, 0.2% 지속 장애는 30일 내내 놓칩니다.
  - **Multi-Window Burn Rate:** "최근 1시간과 최근 5분 모두에서 에러 예산 소진 속도(Burn Rate)가 **14.4배**(이 속도면 2일 만에 한 달 예산 고갈, 즉 1시간에 월 예산 2% 소진)를 넘을 때만 Pager(긴급 호출)를 울리고, 2배 속도(15일 소진)는 티켓으로만 생성해 **Alert Fatigue(경보 피로)** 없이 진짜 장애만 잡아냅니다.


### 6.5 CQRS, Strangler Fig 무중단 마이그레이션 & API Gateway vs. Service Mesh 책임 분리

대규모 모놀리스를 마이크로서비스(MSA)로 전환하거나 읽기/쓰기 부하가 극단적으로 비대칭인 시스템을 운영할 때 자주 출제되는 구조적 패턴입니다.

| 패턴 / 계층 | 핵심 원리 | 적용 이유 및 실전 함정 |
| :--- | :--- | :--- |
| **CQRS (Command Query Responsibility Segregation)** | 상태 변경 쓰기 모델(Command → 정규화된 RDBMS)과 복잡한 조회/집계 모델(Query → 비정규화 Elasticsearch/Redis Read Model)을 물리적으로 분리하고 **CDC/Outbox 이벤트로 비동기 동기화** | 주문 입력은 강한 ACID 트랜잭션으로 지키면서, 판매자 대시보드 다중 조인·검색은 RDBMS 부하 0으로 밀리초 응답 달성. 단, **Eventual Consistency 복제 지연(수백 ms)**을 UI가 수용해야 함 |
| **Strangler Fig Pattern (교살자 무화과)** | 레거시 모놀리스를 한 번에 재작성(Big Bang Rewrite)하지 않고, 앞단 L7 Proxy/API Gateway에서 특정 URL 경로(`/api/v2/payments`)만 신규 MSA로 **점진적 라우팅 전환(Canary % → 100%)**하고 CDC로 양쪽 DB를 동기화 | Big Bang 전환의 6~12개월 개발 동결 및 전사 장애 리스크 제거. Shadow Traffic(요청 미러링)으로 신규 서비스 응답 정확도와 지연을 프로덕션 트래픽으로 사전 검증한 뒤 컷오버하는 것이 정석 |
| **API Gateway vs. Service Mesh (North-South vs. East-West)** | **API Gateway**는 외부 클라이언트↔내부 진입점(North-South: JWT 인증, 테넌트 Rate Limit, WAF, API 키/과금)을 담당하고, **Service Mesh(Envoy Sidecar)**는 내부 서비스 간 통신(East-West: mTLS 자동 회전, Circuit Breaker, P2C 로드밸런싱, Deadline 전파)을 담당 | API 게이트웨이 하나에 모든 내부 서비스 간 mTLS·서킷 브레이커·재시도 정책을 몰아넣으면 모든 내부 호출이 게이트웨이를 다시 거치는 헤어피닝(Hairpinning) 병목과 SPOF가 발생함 |


### 6.6 Graceful Shutdown (무중단 배포) & L7 Pod 종료 레이스 컨디션 방어

Kubernetes 환경에서 마이크로서비스를 롤링 배포할 때 매 배포마다 수십 건의 `502 Bad Gateway` 또는 `Connection Reset` 오류가 뜬다면 **Pod Termination Lifecycle과 로드밸런서 엔드포인트 제거(EndpointSlice) 비동기 경합** 때문입니다.

```
[Pod 종료 시 흔한 502 Race Condition]
t=0s: kubelet이 Pod에 SIGTERM 전송 + 동시에 API Server에 Endpoint 제거 요청 (비동기!)
t=0.1s: Spring/Node 앱이 SIGTERM을 받자마자 즉시 8080 포트를 닫아버림!
t=0.5s: 아직 Endpoint 제거가 전파되지 않은 kube-proxy / ALB가 종료된 Pod로 신규 트래픽 전송 → 💥 502!
```

**무중단 Graceful Shutdown 3단계 정석:**
1. **`preStop` Hook 대기 (`sleep 5~15s`):** `SIGTERM`이 애플리케이션에 전달되기 전 `preStop` 훅에서 5~15초 대기해, kube-proxy·Envoy·ALB가 해당 Pod를 라우팅 테이블에서 완전히 뺄 시간을 벌어줍니다.
2. **Readiness Probe 실패 전환 + In-Flight Drain:** `SIGTERM` 수신 시 신규 요청용 Readiness는 실패로 바꾸되 기존 인플라이트 HTTP 요청과 DB/Kafka 커밋이 끝날 때까지 최대 `terminationGracePeriodSeconds`(예: 30~60초) 동안 소켓을 열어두고 처리 후 종료합니다.
3. **Kafka Consumer Graceful Leave:** 컨슈머 파드도 종료 시 현재 처리 중인 배치 커밋을 완료하고 명시적 `LeaveGroup`을 보내야 다음 리밸런싱 지연과 중복 처리 폭을 최소화할 수 있습니다.
