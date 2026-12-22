# Domain 4: 실전 대규모 시스템 설계 패턴 (25%)

**Domain 4 (25%, 500문항)**은 앞선 Domain 1~3의 빌딩 블록(CDN, L4/L7, Consistent Hashing, Rate Limiter, Redis, Sharding, Raft, Outbox, Saga, Circuit Breaker)을 총동원해 **실제 Staff Architect 면접 및 프로덕션에서 가장 빈번히 등장하는 6대 핵심 대규모 시스템**을 처음부터 끝까지 설계하는 종합 실전편입니다.

> **핵심 원칙:** 실전 케이스 스터디의 핵심은 "정형화된 답안 암기"가 아니라, **1) 워크로드의 Read/Write 비율과 데이터 스큐(Hot Key) 파악, 2) 용량 산정(QPS·스토리지·RAM)을 통한 병목 사전 예측, 3) 요구사항 한 줄이 바뀔 때 아키텍처가 어떻게 달라지는지(예: `301` vs `302`, `Push` vs `Pull`, `Pessimistic` vs `Optimistic`) 설명하는 능력**입니다.

---

## 1. 분산 유니크 ID 생성기 & URL Shortener (TinyURL)

### 1.1 분산 환경 유니크 ID 생성 전략 비교

| 전략 | 비트/크기 | 시간순 정렬 (K-Sorted) | 중앙 조정(SPOF) | 핵심 장단점 및 DB 인덱스 영향 |
| :--- | :---: | :---: | :---: | :--- |
| **DB `AUTO_INCREMENT` (Ticket Server)** | 64-bit Int | **완전 순차** | 단일 DB 병목 (Flickr는 홀/짝 2대 운영) | 분산 샤딩 시 다중 DB 간 조정 필요, 단일 시퀀스 잠금 경합 |
| **UUID v4 (Random)** | 128-bit | **없음 (완전 무작위)** | **없음 (무조정)** | **치명적 단점:** MySQL InnoDB Clustered B-Tree 기본키로 쓰면 무작위 삽입으로 인해 **Page Split과 버퍼 풀 캐시 미스가 폭증**해 쓰기 성능이 급락함 |
| **UUID v7 / ULID** | 128-bit | **밀리초 시간순 (상위 48bit)** | **없음** | UUID v4의 B-Tree 단편화 문제를 해결하나, 64-bit 정수 대비 저장 공간·인덱스 크기가 2배 |
| **Twitter Snowflake** | **64-bit Int** | **밀리초 시간순 (상위 41bit)** | 초기 Worker ID 할당 시만(ZooKeeper/etcd) | **대규모 분산 DB 표준:** 8바이트 정수라 인덱스 콤팩트, 노드당 초당 409만 ID 무조정 생성 |

#### Twitter Snowflake 64-bit 비트 레이아웃 해부
```
┌───┬─────────────────────────────────────────┬────────────┬────────────┬──────────────┐
│ 0 │        41-bit Timestamp (ms)            │ 5-bit DC   │ 5-bit Node │ 12-bit Seq   │
└───┴─────────────────────────────────────────┴────────────┴────────────┴──────────────┘
1bit                 ~69년 (2^41 ms)             32개 DC      DC당 32노드   ms당 4,096개
```
- **최대 처리량:** 단일 워커당 `4,096 / ms = 4,096,000 IDs/sec`.
- **실전 함정 — Clock Skew (시계 역전):** 서버 NTP 동기화 중 시스템 시계가 과거로 5ms 뒤로 점프하면 **중복 ID가 생성될 수 있습니다.**
  - **방어 로직:** 마지막 생성 타임스탬프 `lastTimestamp`를 메모리에 보관해두고, `currentTimestamp < lastTimestamp`가 감지되면 역전 폭이 수 ms 이내로 작으면 `lastTimestamp`를 따라잡을 때까지 짧게 대기(Sleep)하고, 수 초 이상 크게 역전되었으면 즉시 예외를 던져 해당 노드를 헬스체크에서 제외해야 합니다.

### 1.2 URL Shortener (TinyURL) 용량 산정 & 아키텍처

**요구사항 및 용량 산정:**
- 일일 신규 단축 URL 생성: **1억 건/일** → 쓰기 QPS `10^8 / 86,400 ≈ 1,160 QPS` (피크 ~3,500 QPS).
- **Read:Write = 100:1** → 읽기(리다이렉트) QPS **`~116,000 QPS`** (피크 ~350,000 QPS).
- 10년 보관 레코드 수: `10^8 × 365 × 10 = 3,650억 건(365B)`. 레코드당 평균 500B 시 약 **182 TB**.
- **Base62 길이 결정:** 영문 대소문자+숫자 `[0-9a-zA-Z]` = 62진수.
  - 6자리: $62^6 \approx 568\text{억 개}$ (10년 3,650억 건 부족!)
  - **7자리:** $62^7 \approx \mathbf{3.52\text{조 개}}$ (10년 수요의 약 10배 여유 → **7자 Base62 채택**!)

#### 단축 키 생성 2대 접근법 비교

| 방식 | 작동 원리 | 장점 | 단점 및 보완책 |
| :--- | :--- | :--- | :--- |
| **방식 A: 해시 후 7자 절단 (MD5/SHA256)** | 긴 URL을 해싱한 뒤 Base62 인코딩 후 앞 7글자 추출 | 무상태 계산, 같은 URL에 같은 단축키(원한다면) | **해시 충돌(Collision) 위험!** 매 생성마다 DB 존재 확인(Read-before-Write) 또는 Bloom Filter 필수 |
| **방식 B: 유일 정수 ID + Base62 / KGS 사전 생성 풀** | Snowflake/카운터 정수 또는 **KGS(Key Generation Service)**가 오프라인으로 미리 충돌 없는 7자 키를 생성해 `unused_keys`에 적재, 앱 서버는 1,000개씩 메모리 청크 할당 | **충돌 0% (DB 중복 조회 불필요), 초저지연 O(1) 메모리 Pop 발급** | 순차 카운터 그대로 Base62 변환 시 경쟁사가 일일 생성량을 예측(Enumeration) 가능 → **비트 셔플(Feistel/XOR) 또는 KGS 무작위 사전 풀**로 예측 불가성 확보 |

#### HTTP `301` vs `302` 리다이렉트 실전 함정

```
Client ──GET /aB3x9Z1──▶ [CDN / Redis Cache] ──(Miss 시만 DB)──▶ [Sharded KV / DB]
                             │
                             ├─ 301 Moved Permanently: 브라우저가 영구 캐싱 → 서버에 재방문 안 옴 (클릭 통계 불가!)
                             └─ 302 Found (또는 307): 브라우저가 매번 서버/엣지 도달 → 클릭 분석·A/B 테스트 가능!
```
- **선택 기준:** 클릭 수·국가·유입 경로 실시간 분석(Analytics)이나 추후 목적지 URL 수정 기능이 필요하면 반드시 **`302 Found`**를 반환해야 합니다. 반대로 분석이 전혀 불필요하고 오리진 서버 대역폭/비용을 극한으로 줄이는 게 목표라면 `301`을 선택합니다. (실무에서는 `302`를 주되 CDN 엣지 워커에서 리다이렉트 응답은 즉시 내려주고 클릭 이벤트만 Kafka로 비동기 스트리밍합니다.)

---

## 2. 뉴스 피드(News Feed) & 소셜 타임라인 설계

### 2.1 Fan-out on Write (Push) vs Fan-out on Read (Pull) vs Hybrid

1억 DAU 소셜 네트워크에서 팔로우한 사람들의 최신 글을 시간순으로 보여주는 홈 피드 아키텍처는 **Fan-out 전략**이 시스템 전체의 성패를 가릅니다.

| 비교 항목 | Fan-out on Write (Push 모델) | Fan-out on Read (Pull 모델) | **Hybrid Fan-out (실전 정석)** |
| :--- | :--- | :--- | :--- |
| **쓰기(글 게시) 동작** | 비동기 워커가 팔로워 목록을 순회하며 **모든 팔로워의 Redis 홈 타임라인 리스트**에 Post ID를 미리 Push | 작성자 본인의 User Timeline DB/캐시에만 **1회 기록 ($O(1)$)** | 팔로워 **10만 명 미만 일반 유저만 Push**, 팔로워 **10만 명 이상 셀럽은 Push 안 함** |
| **읽기(피드 열기) 동작** | 본인 Redis 홈 타임라인에서 최신 20개 ID만 조회 (**$O(1)$, < 5ms**) | 팔로우 중인 N명(예: 1,000명)의 타임라인을 **Scatter-Gather로 긁어 K-way 병합 정렬** | 본인 Redis 홈 타임라인($O(1)$) + 팔로우 중인 소수 셀럽의 캐시만 실시간 Pull하여 메모리에서 병합 |
| **치명적 약점** | **Celebrity Hotkey Problem:** 팔로워 5,000만 명인 스타가 글 1개 올리면 5,000만 번 Redis 쓰기 큐 적체! + 휴면 유저 캐시 낭비 | 피드 열기 트래픽(읽기 100배) 시 매번 수백~수천 개 타임라인 조인·병합으로 **읽기 p99 폭발** | 셀럽 임계치 전환 관리 및 2개 소스 중복 제거·병합 로직 필요 |

```
[Hybrid Fan-out 전체 데이터 흐름]
                         ┌─ 일반 유저(팔로워 < 100K) ──▶ [Fan-out Workers] ──▶ 활성 팔로워 Redis List에 Push
Post 작성 ──▶ [Kafka] ───┤
                         └─ 셀럽(팔로워 ≥ 100K) ──────▶ [Celebrity Post Cache] 에만 저장 (Push 생략!)

피드 조회(User U) ──▶ [Feed Service]
                       ├─ 1) Redis `home_timeline:{U}` (이미 Push된 일반 팔로이 글 TOP 800)
                       ├─ 2) User U가 팔로우 중인 셀럽 목록(보통 수십 명 이하)의 `celebrity_posts:{celeb_id}` Pull
                       └─ 3) K-way Merge + Hydrate(Post ID → 본문/작성자/좋아요 캐시 조인) → Top 20 반환
```

- **메모리 최적화 디테일:**
  - Redis `home_timeline:{user_id}` 리스트에는 무거운 게시글 본문 JSON 전체를 넣지 않고 **`post_id`(8B) + `timestamp` 또는 Score**만 `ZSET`/`LIST`로 최대 800개(최근 한두 달치)만 유지합니다(Thin Timeline). 본문은 별도 `post:{post_id}` 캐시에서 `MGET`으로 일괄 조인(Hydration)하면 수정·삭제 반영이 즉각적이고 메모리를 10배 이상 아낄 수 있습니다.
  - 최근 30일간 접속하지 않은 **비활성(Inactive) 유저의 홈 타임라인은 Push 대상에서 제외**하고, 복귀 접속 시 1회성 Pull로 채워 메모리를 절감합니다.

### 2.2 무한 스크롤 페이지네이션: Offset vs Cursor (Keyset)

- **`OFFSET` 안티패턴:** `SELECT * FROM posts ORDER BY created_at DESC LIMIT 20 OFFSET 100000`
  1. DB가 앞의 `100,020`개 행을 모두 인덱스 스캔한 뒤 `100,000`개를 버리므로 페이지가 깊어질수록 선형으로 느려집니다($O(\text{OFFSET} + N)$).
  2. 사용자가 1페이지를 보는 사이 새 글 3개가 상단에 INSERT 되면 2페이지를 요청할 때 1페이지 마지막 3개 글이 2페이지 상단에 **중복 노출**됩니다.
- **Cursor (Keyset) Pagination 정석:**
  - 마지막으로 본 행의 복합 커서 `(created_at, post_id)`를 Base64 인코딩해 클라이언트에 주고, 다음 요청에서 `WHERE (created_at, post_id) < (:last_ts, :last_id) ORDER BY created_at DESC, post_id DESC LIMIT 20`를 실행합니다.
  - B-Tree `(created_at, post_id)` 인덱스를 타므로 100만 번째 행 이후라도 **$O(\log N)$ 일정한 속도**가 나오며, 상단 새 글 유입 시에도 중복 노출이 0건입니다.

---

## 3. 실시간 채팅(Real-Time Chat) & 금융 결제 원장(Payment Ledger)

### 3.1 대규모 실시간 채팅 아키텍처 (WebSocket + Presence)

| 프로토콜 비교 | 연결 방향 | 연결 유지 오버헤드 | 최적 적용 사례 |
| :--- | :---: | :--- | :--- |
| **HTTP Short Polling** | 단방향 (매 N초 요청) | 매우 높음 (빈 응답·헤더 반복, 배터리 소모) | 거의 사용하지 않음 (레거시 폴백) |
| **HTTP Long Polling** | 반이중 (응답 올 때까지 대기) | 연결 재수립 오버헤드 존재 | WebSocket이 막힌 방화벽 환경 폴백 |
| **SSE (Server-Sent Events)** | **단방향** (서버 → 클라이언트) | 일반 HTTP/2 스트림 재사용, 자동 재연결 내장 | 주식 시세, 실시간 뉴스 알림, **LLM 토큰 스트리밍 응답** |
| **WebSocket** | **전이중 양방향** (Client ↔ Server) | Stateful TCP 소켓 영구 점유 (L7 Sticky/GW 필요) | **실시간 1:1/그룹 채팅, 멀티플레이어 게임, 공동 편집** |

```
[WebSocket Stateful Gateway 라우팅 흐름]
Sender A ──WS──▶ [Chat GW #1] ──RPC──▶ [Message Service] ──1) Persist──▶ [Cassandra/ScyllaDB (channel_id, msg_id)]
                                              │
                                              ├─ 2) Lookup Receiver B's GW (`Redis: user_gw:B → GW #4`)
                                              └─ 3) Publish to `Redis Pub/Sub (gw:4)` or Direct gRPC Stream
                                                                │
Receiver B ◀──WS── [Chat GW #4] ◀───────────────────────────────┘
```
- **채팅 메시지 ID 및 순서:** 채팅방(`channel_id`) 내 메시지 순서를 맞추기 위해 **각 채팅방 단위 또는 Snowflake 시간순 ID**를 부여합니다. 분산 DB(Cassandra/ScyllaDB)에 `(channel_id PARTITION KEY, message_id CLUSTERING KEY DESC)`로 저장하면 단일 파티션 디스크에 최신 메시지가 연속 정렬되어 최근 50개 대화 조회가 단일 순차 읽기로 끝납니다. *(주의: 수만 명이 모이는 대형 오픈 채팅방은 단일 파티션 크기 제한을 막기 위해 `bucket = YYYYMM`을 파티션 키에 추가해 `(channel_id, bucket)`로 분할!)*
- **Presence (온라인 상태) Storm 억제:**
  1. **Grace Period:** 모바일 앱이 엘리베이터 등에서 3초 끊길 때마다 친구 수백 명에게 `Offline → Online` 푸시를 쏘면 트래픽이 폭발합니다. Heartbeat(예: 20초 주기)로 Redis `presence:{user_id}` TTL(60초)을 연장하고, 단절 후 최소 유예 기간이 지나야만 Offline으로 확정합니다.
  2. **Lazy / Viewport Fan-out:** 로그인 시 모든 친구에게 브로드캐스트하지 않고, 클라이언트가 채팅 목록 화면을 열었을 때 **현재 화면에 보이는 20명의 상태만 조회·구독**합니다.
- **GW 배포 시 Reconnect Storm 방어:** Chat GW 1대당 20만 개 WebSocket 연결이 물려 있을 때 무작정 파드를 내리면 20만 유저가 0.1초 만에 다른 GW로 동시 재접속해 인증/세션 DB가 다운됩니다. 반드시 **점진적 Connection Draining(초당 일정 비율로 GoAway 전송) + 클라이언트 Exponential Backoff + Jitter 재연결**을 구현해야 합니다.

### 3.2 금융 결제 시스템 & Double-Entry Accounting (복식부기 불변 원장)

단순히 `UPDATE accounts SET balance = balance - 10000 WHERE id = 'A'`만 하는 **단식부기 모델**은 동시성 버그, 네트워크 타임아웃 재시도, 부분 환불, 외부 PG 대사(Reconciliation) 오류 시 **"돈이 언제 누구에 의해 왜 틀어졌는지" 추적할 수 없어** 금융 시스템에서 절대 금지됩니다.

```sql
-- 복식부기(Double-Entry) 불변 원장 스키마 예시 (Append-Only: UPDATE/DELETE 금지!)
CREATE TABLE ledger_entries (
    entry_id       BIGINT PRIMARY KEY,       -- Snowflake ID
    tx_id          UUID NOT NULL,            -- 하나의 이체/결제 거래 묶음
    account_id     BIGINT NOT NULL,
    direction      SMALLINT NOT NULL,        -- -1 (Debit 출금) or +1 (Credit 입금)
    amount         BIGINT NOT NULL CHECK (amount > 0), -- 소수점 부동소수점 금지! 정수로 최소 통화단위(원/센트) 저장
    created_at     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
-- 핵심 불변식(Invariant): 모든 tx_id에 대해 SUM(direction * amount) = 0 이어야 함!
```

**결제 시스템 5대 황금률:**
1. **부동소수점(`FLOAT`/`DOUBLE`) 절대 금지:** `0.1 + 0.2 != 0.3` 부동소수점 반올림 오차가 수백만 건 쌓이면 정산 대사가 틀어집니다. 반드시 `BIGINT`(센트/원 단위 정수) 또는 `DECIMAL(19, 4)`를 씁니다.
2. **Double-Entry + Append-Only:** 모든 자금 이동은 출금 계좌(`-amount`)와 입금 계좌(`+amount`)를 **단일 ACID 트랜잭션 내 두 개의 불변 행**으로 기록하며, 취소 시에도 기존 행을 `DELETE/UPDATE`하지 않고 반대 부호의 **역분개(Reversal Entry)**를 추가합니다.
3. **고경합(Hot Account) 경합 제어 — Pessimistic vs Optimistic Lock:**
   - 일반 개인 계좌처럼 충돌이 드문 경우는 `version` 컬럼 기반 **Optimistic Lock**도 무방합니다.
   - 반면 플랫폼 수익 계좌(Platform Fee Account)나 1초에 수천 건이 몰리는 핫 상품 재고는 Optimistic Lock을 쓰면 99% 롤백되어 **Livelock**에 빠집니다. 이때는 **`SELECT ... FOR UPDATE` 비관적 락**을 쓰되, 2개 이상 계좌를 잠글 때 **Deadlock 방지를 위해 항상 `account_id` 오름차순**으로 락을 획득해야 합니다(또는 핫 플랫폼 계좌는 100개 샤드 서브 계좌로 분산 후 배치 합산).
4. **외부 PG 연동 분리 + Idempotency-Key:** 외부 결제 승인 HTTP 호출(수백 ms~수초)을 DB 트랜잭션 `BEGIN..COMMIT` 안에서 실행하면 DB 커넥션 풀이 즉시 고갈됩니다. **`IN_PROGRESS` 커밋 → 외부 PG 호출(Idempotency Key 전달) → 결과에 따라 원장 기록 및 `COMPLETED` 커밋**으로 트랜잭션을 쪼개세요.
5. **사후 대사(Daily Reconciliation):** 내부 원장 합계, 외부 PG 정산 파일, 은행 입금 내역을 매일 밤 자동 대조(T+1 Reconciliation)해 1원이라도 불일치가 있으면 즉시 격리·알림을 띄웁니다.

---

## 4. 분산 검색, Top-K 스트림 & 위치 기반 공간 시스템

### 4.1 분산 역색인(Inverted Index) & Scatter-Gather 2단계 Fetch

수십억 건 문서/상품에서 키워드 검색을 할 때 RDBMS의 `LIKE '%iphone%'`는 B-Tree 앞쪽 인덱스를 타지 못해 Full Table Scan이 일어납니다.
- **Inverted Index (역색인):** 문서의 텍스트를 형태소 분석·정규화(Tokenization/Lowercasing)해 `단어 → [문서ID 리스트, 빈도(TF), 위치]` 매핑으로 저장합니다(Elasticsearch/OpenSearch Lucene 세그먼트).
- **2-Phase Scatter-Gather (대역폭 폭발 방지):**
  1. **Query Phase (Scatter):** 코디네이터가 모든 샤드(예: 20개)에 질의하면 각 샤드는 무거운 본문 전체가 아니라 **상위 K개의 `(doc_id, BM25_score)`만** 코디네이터에 반환합니다.
  2. **Merge & Fetch Phase:** 코디네이터가 20개 샤드의 결과를 모아 전역 Top-K `doc_id`를 확정한 뒤, **최종 선정된 K개 문서의 본문(Source)만** 해당 샤드에서 가져옵니다.
- **Deep Pagination 함정:** 사용자가 `page=5000, size=20`(`from=100000`)을 요청하면 20개 샤드 각각이 `100,020`개를 뽑아 코디네이터로 보내 총 `200만 건`을 정렬해야 하므로 클러스터가 OOM으로 죽습니다. 검색에서도 **`search_after` 커서 페이지네이션**을 쓰고 최대 페이지 깊이를 제한해야 합니다.

### 4.2 실시간 Heavy Hitters (Top-K) 스트림 집계

초당 100만 건의 클릭/검색어 스트림에서 "최근 1시간 가장 많이 검색된 Top 100 키워드"를 구할 때:
- **단순 HashMap의 붕괴:** 고유 검색어 문자열이 수억 개라면 모든 키의 정확한 카운터를 메모리에 올리는 것만으로 수백 GB RAM이 필요해 OOM이 발생합니다.
- **분산 로컬 Top-K 합산의 함정:** 10개 샤드에서 각각 Top 100만 뽑아 합산하면, 모든 샤드에서 101등을 기록해 전역 합계로는 1등인 키워드가 누락될 수 있습니다.
- **Count-Min Sketch + Min-Heap (근사 스트리밍 Top-K):**
  - 고정 크기 2차원 정수 배열($d$개 행 × $w$개 열, 예: `5 × 10,000` → 수백 KB 메모리)과 서로 다른 $d$개의 해시 함수를 사용합니다.
  - 단어 $x$가 들어올 때마다 $d$개 행의 해당 열 카운터를 `+1`하고, 빈도 추정 시 $d$개 행 값 중 **최솟값(`min`)**을 취합니다.
  - **특성:** 해시 충돌로 실제 빈도보다 **과대 추정(Overestimate)은 가능하지만 절대 과소 추정하지 않으며**, 메모리 $O(1)$로 고정됩니다. 이 추정 빈도를 크기 $K$의 **Min-Heap**에 유지하면 실시간 인기 급상승 Top-K를 극소 메모리로 계산할 수 있습니다. *(단, 과금·정산처럼 1건 오차도 안 되는 정확한 집계에는 Kafka+Flink 배치/윈도우 정확한 카운팅을 사용)*

### 4.3 다중 채널 우선순위 알림 시스템 설계

- **Head-of-Line Blocking 방지:** 보안 2FA OTP SMS, 결제 완료 푸시, 마케팅 전체 발송(500만 명)을 **절대 같은 큐에 넣으면 안 됩니다.** 마케팅 배치 때문에 OTP 인증 문자가 30분 지연되는 장애가 발생합니다.
- **해법:** `Critical (OTP/보안)` / `Transactional (결제/주문)` / `Marketing (프로모션)`으로 **토픽·워커 풀을 물리 분리**하고, 각 채널 어댑터(APNs, FCM, Twilio SMS, SES Email)마다 독립된 **Rate Limiter + Circuit Breaker + DLQ**를 두며, 발송 전 `notification_log(idempotency_key)`와 **사용자 수신 동의(Opt-out) 및 Quiet Hours(야간 제한)**를 검증합니다.

### 4.4 위치 기반 근접 탐색: Geohash vs Quadtree

| 비교 항목 | Geohash (Redis Geo / ZSET) | Quadtree (동적 공간 분할 트리) |
| :--- | :--- | :--- |
| **구조** | 지구를 재귀적으로 2D 그리드 분할 후 Base32 문자열 프리픽스로 인코딩 (같은 프리픽스 = 인접 격자) | 각 노드가 4사분면을 가지며, 노드 내 POI 수가 임계치(예: 100개)를 넘을 때만 동적 분할 |
| **밀도 불균형 대응** | 고정 격자 크기라 강남역 셀에는 10만 개, 사막 셀에는 0개 집중 가능 (해상도 프리픽스 조절 필요) | **뛰어남:** 밀집 도심은 깊이 쪼개고 한적한 시골은 크게 유지해 트리 리프 크기 균일 |
| **실시간 위치 갱신 비용** | **매우 낮음 ($O(\log N)$):** 드라이버 이동 시 Redis `GEOADD`(Sorted Set 52-bit Z-order 스코어) 값만 갱신 | **높음:** 초당 수백만 대 이동 시 트리 노드 Split/Merge 락 경합 발생 |
| **경계(Boundary) 함정** | 두 지점이 물리적으로 10m 떨어져 있어도 격자 경계선 양쪽에 걸치면 프리픽스가 완전히 다름 → **반드시 중앙 셀 + 인접 8개 셀(총 9개) 함께 조회 필수!** | 트리 노드 경계 시 인접 리프 탐색(Sibling Neighbor) 필요 |
| **최적 선택** | **우버/배달 실시간 이동 객체(차량·라이더)** 트래킹 | **정적/준정적 POI(맛집·주유소·병원)** 지도 탐색 |

---

## 5. Domain 4 실전 설계 Quick-Reference 매트릭스

| 시스템 설계 과제 | 핵심 병목 (Bottleneck) | Staff Architect 필승 조합 |
| :--- | :--- | :--- |
| **URL Shortener** | 100:1 읽기 트래픽 + 충돌 없는 7자 키 발급 | **KGS 사전 키 풀(or Snowflake+Base62 셔플) + Redis/CDN 캐시 + `302`(분석용) / `301`(캐시용)** |
| **News Feed (SNS)** | 팔로워 5,000만 셀럽의 쓰기 폭주 + 깊은 페이지 | **Hybrid Fan-out (일반 Push / 셀럽 Pull) + Thin Timeline + Keyset Cursor Pagination** |
| **Real-Time Chat** | 수백만 Stateful 연결 라우팅 + Presence 폭주 | **WebSocket GW + Redis User-GW 매핑/PubSub + Heartbeat Grace Period + ScyllaDB `(chan, bucket, msg_id)`** |
| **Payment Ledger** | 이중 결제 + 부동소수점 오차 + 핫 계좌 경합 | **Double-Entry 불변 원장(`BIGINT`) + `Idempotency-Key` + `FOR UPDATE` 정렬 락 + T+1 대사** |
| **Trending Top-K** | 수억 개 고유 키워드 메모리 OOM + 샤드 합산 누락 | **Count-Min Sketch ($O(1)$ 메모리 근사) + Min-Heap + 슬라이딩 시간 윈도우** |
| **Nearby / Uber** | 초당 수백만 위치 갱신 + 2D B-Tree 인덱스 붕괴 | **Geohash(인접 9셀 조회) + Redis `GEOADD`/In-Memory 샤드** (정적 POI는 **Quadtree**) |


---

## 6. 심화 실전 Case Study Deep Dive: 웹 크롤러, 분산 스케줄러 & 클라우드 파일 동기화

실제 Staff Architect 심층 라운드에서는 앞서 다룬 6대 패턴 외에도 **인프라·데이터 파이프라인 계열 대규모 설계**가 빈번히 출제됩니다.

### 6.1 대규모 분산 웹 크롤러 (Googlebot 스타일 — Politeness & URL Frontier)

- **규모:** 월간 10억 페이지 크롤링 (`10^9 / 2.6×10^6 ≈ 400 pages/sec`, 피크 2,000 pages/sec), 평균 페이지 500 KB → 월 500 TB.
- **핵심 설계 과제 4가지:**
  1. **Politeness (예의 정책) — 단일 도메인 DDoS 금지:** 한 도메인(`example.com`)에 크롤러 워커 100대가 동시에 접속하면 대상 웹 서버를 마비시켜 IP가 차단됩니다. **Mercator URL Frontier** 구조를 써서, Front Queue(우선순위/페이지랭크 기반 큐)에서 나온 URL을 `hash(hostname) % B`로 **Back Queue(호스트별 FIFO 큐)**에 배정하고, 각 워커 스레드는 동일 호스트에 대해 **최소 1~5초 대기(Crawl-Delay)** 후 순차 요청합니다.
  2. **DNS 병목 제거:** 표준 OS `getaddrinfo()`는 동기 블로킹이고 도메인당 수십 ms가 걸립니다. 크롤러 내부에 **자체 비동기 DNS 리졸버 + Redis/로컬 DNS 캐시**를 두어야 초당 수천 페이지를 유지할 수 있습니다.
  3. **URL 중복 제거 & 크롤러 함정(Spider Trap):** 수십억 개 방문 URL 중복 체크에는 `10^9`개 URL을 모두 HashSet(수백 GB)에 넣는 대신 **Bloom Filter**(수 GB RAM) + 디스크 키-밸류 저장소를 결합합니다. 또한 `example.com/cal/2026/01/02/...`처럼 무한 동적 링크를 생성하는 **Spider Trap**을 막기 위해 최대 URL 길이·경로 깊이 상한과 도메인별 할당량(Quota)을 둡니다.
  4. **컨텐츠 중복 제거:** 서로 다른 URL이 동일한 HTML을 반환할 때 매번 인덱싱하지 않기 위해 페이지 본문의 **SimHash / MinHash(유사도 핑거프린트)**를 계산해 거의 동일한 복제 문서(Near-Duplicate)를 걸러냅니다.

### 6.2 분산 작업 스케줄러 (Distributed Delayed Job Scheduler)

"초당 10만 건의 예약 푸시·결제 만료 타임아웃·구독 갱신 작업을 정확한 시각에 1회 실행하라."
- **RDBMS `SELECT * FROM jobs WHERE run_at <= NOW()` 폴링의 한계:** 수백만 행을 매초 스캔하면 인덱스 락 경합과 DB CPU 포화가 발생하고, 여러 워커가 같은 행을 집어 중복 실행하는 사고가 납니다(`SKIP LOCKED`를 써도 초당 수만 건 이상에서는 단일 DB 한계 도달).
- **고규모 하이브리드 아키텍처 (DB 파티션 버킷 + Hierarchical Timing Wheel):**
  1. **시간 버킷 파티셔닝:** 작업을 `run_at` 기준 분/시간 단위 Kafka 토픽 또는 샤딩된 DB 버킷(`bucket_20261222_1405`)에 분산 저장합니다.
  2. **In-Memory Timing Wheel:** 각 스케줄러 샤드가 향후 1~5분 이내 실행될 작업만 메모리의 **계층적 타이밍 휠(Hierarchical Timing Wheel, 초/분/시 링 버퍼)**에 올려 **$O(1)$ 시간 복잡도**로 만료 시점에 Kafka 실행 토픽으로 밀어냅니다.
  3. **중복 실행 방지:** 워커가 실행 전 `Idempotency-Key(job_id)`로 상태를 `RUNNING → DONE` 전이시키고, 크래시 시 Lease 타임아웃으로 재할당합니다.

### 6.3 대용량 클라우드 파일 동기화 (Dropbox 스타일 — Block Delta Sync)

100MB PPT 파일에서 슬라이드 1장(10KB)만 수정했을 때 매번 100MB 전체를 다시 업로드·다운로드하면 대역폭과 모바일 배터리가 고갈됩니다.
- **Chunking & Content-Addressable Storage (CAS):**
  1. **고정/가변 크기 청킹(예: 4MB 블록 또는 Rabin Fingerprinting CDC):** 클라이언트 데몬이 파일을 4MB 단위 블록으로 쪼개고 각 블록의 **SHA-256 해시**를 계산합니다.
  2. **Delta Sync (차분 동기화):** 클라이언트는 메타데이터 API에 블록 해시 리스트 `[H1, H2, H3_new, H4]`만 먼저 질의하고, **서버(S3)에 아직 없는 `H3_new` 블록 1개(4MB)만 압축·암호화해 업로드**합니다.
  3. **전역 중복 제거(Deduplication):** 두 서로 다른 사용자가 동일한 50MB 설치 파일을 올려도 SHA-256 블록 해시가 같으면 메타데이터 DB 포인터만 추가하고 S3 물리 블록은 단 1벌만 저장해 스토리지 비용을 극적으로 절감합니다.
  4. **메타데이터 vs 블록 트래픽 분리:** 메타데이터 동기화 알림(롱폴링/WebSocket)과 가벼운 JSON API는 RDBMS/Metadata Tier가 담당하고, 대용량 4MB 바이너리 블록 업/다운로드는 API 서버를 거치지 않고 **S3 Pre-Signed URL + CloudFront**로 직접 오프로드합니다.


### 6.4 대규모 비디오 스트리밍 플랫폼 (YouTube / Netflix 스타일 — ABR & Transcoding DAG)

하루 100만 개 업로드, 10억 뷰 규모 비디오 플랫폼 설계의 핵심은 **업로드 쓰기 파이프라인의 비동기 DAG 분할**과 **재생 읽기 경로의 Adaptive Bitrate(ABR) + Edge CDN 오프로드**입니다.

1. **Chunked Resumable Upload & Transcoding DAG:**
   - 수 GB 영상 업로드는 단일 HTTP 요청 대신 **5~10MB 청크 단위 Resumable Upload(S3 Multipart)**로 진행해 모바일 끊김 시 처음부터 다시 올리지 않게 합니다.
   - 업로드 완료 이벤트가 Kafka로 들어오면 영상을 **GOP(Group of Pictures) 단위 수초짜리 짧은 세그먼트로 분할(Split)**한 뒤 수십 개 트랜스코딩 워커가 병렬로 다중 해상도(`360p, 720p, 1080p, 4K`)와 다중 코덱(`H.264, VP9, AV1`)으로 동시 인코딩 후 병합합니다.
   - **파레토 최적화:** 전체 업로드 영상의 80% 이상은 조회수 100회 미만인 롱테일이므로, 모든 영상을 처음부터 비싼 `4K AV1`까지 풀 인코딩하지 않고 기본 해상도만 만든 뒤 조회수가 임계치를 넘을 때만 고화질·고압축 코덱으로 온디맨드 변환(Tiered Encoding)해 컴퓨팅 비용을 60% 이상 절감합니다.
2. **HLS / DASH Adaptive Bitrate (ABR) 스트리밍:**
   - 플레이어는 단일 `.mp4` 파일 대신 `.m3u8` 매니페스트와 2~4초짜리 작은 `.ts`/`.m4s` 세그먼트들을 순차 요청합니다.
   - 사용자의 지하철 진입 등으로 대역폭이 급락하면 플레이어가 다음 2초 세그먼트부터 자동으로 `1080p → 480p`로 내려 받아 버퍼링 없이 재생을 이어가며, 이 작은 정적 세그먼트들은 CDN Edge Cache에 완벽히 캐싱되어 Origin 대역폭을 95% 이상 흡수합니다.
