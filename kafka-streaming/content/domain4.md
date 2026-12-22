# Domain 4: Kafka Streams · ksqlDB · 보안/운영 (25%)

**Domain 4 (25%)**은 Kafka 토픽을 입력으로 받아 실시간 필터링·변환·조인·윈도우 집계를 수행하는 임베디드 스트림 처리 라이브러리 **Kafka Streams(`KStream`, `KTable`, `GlobalKTable`, Co-Partitioning, `exactly_once_v2`, RocksDB State Store & Standby Replicas, 4대 Windowing, Event Time & Grace, `suppress()`, Interactive Queries)**, 선언형 SQL 엔진 **ksqlDB(Push vs Pull Query)**, 엔터프라이즈 **보안(TLS/mTLS, SASL 4종, ACLs)**, 그리고 **다중 클러스터 복제(MirrorMaker 2), Lag/JMX 모니터링 및 운영 트러블슈팅**을 다룹니다.

> **핵심 포인트:** Kafka Streams는 Spark나 Flink처럼 별도의 마스터/워커 연산 클러스터가 필요 없는 **순수 Java 라이브러리**입니다. 개발자가 배포한 마이크로서비스 인스턴스들이 Kafka의 Consumer Group 리밸런싱 프로토콜과 Changelog 컴팩트 토픽을 활용해 스스로 태스크를 분배하고 상태를 복구합니다.

---

## 1. Kafka Streams 추상화: `KStream` · `KTable` · `GlobalKTable`

### 1.1 Stream-Table Duality: `KStream` vs `KTable`

Kafka Streams의 가장 중요한 이론적 토대는 **스트림과 테이블의 이중성(Stream-Table Duality)**입니다.

| 비교 차원 | `KStream` (이벤트 스트림) | `KTable` (업데이트 상태 테이블 / Changelog) |
| :--- | :--- | :--- |
| **데이터 의미론** | **Insert-Only (Append-Only):** 모든 레코드가 독립적인 새 사실 | **Upsert / Delete:** 동일 Key의 최신 Value로 상태를 덮어씀 |
| **예시 시나리오** | `[K1: +100원], [K1: +200원]` → 총 2건, 합계 300원 | `[K1: 서울], [K1: 부산]` → 현재 K1 상태는 `부산` 1건만 유지 |
| **`null` Value 처리** | 단순 Value가 `null`인 레코드로 취급 가능 | **Tombstone(삭제 명령)**으로 해석되어 State Store에서 해당 Key 삭제 |
| **`null` Key 처리** | 가능 (집계/조인 전에는 키 없어도 무방) | **무시(드롭)됨** (`null` 키 레코드는 테이블 상태를 식별할 수 없으므로 폐기) |
| **내부 저장 비용** | 상태 저장소 불필요 (무상태 연산 시) | 로컬 RocksDB State Store + 백업 Changelog 토픽 필요 가능 |

### 1.2 `GlobalKTable` vs `KTable` — 외래 키(Non-Key) 조인 해법

- **`KTable` (파티션 분할 상태):** 클러스터의 각 Streams 인스턴스가 자신에게 할당된 파티션의 키 데이터만 로컬 RocksDB에 보유합니다. 따라서 조인 시 상대 스트림과 키가 다르면 매칭되는 데이터가 다른 서버에 있을 수 있습니다.
- **`GlobalKTable` (전체 복제 참조 테이블):** 입력 토픽의 **모든 파티션** 데이터를 **모든 Kafka Streams 인스턴스의 로컬 저장소에 100% 복제**합니다.
  - **장점 1 (Co-Partitioning 불필요):** `KStream` 파티션 수(예: 12개)와 `GlobalKTable` 토픽 파티션 수(예: 3개)가 달라도 조인할 수 있습니다.
  - **장점 2 (Non-Key / Foreign-Key Join):** `KStream<OrderId, Order>`를 `GlobalKTable<ProductId, Product>`와 조인할 때 `KeyValueMapper`로 `Order` 값 안의 `product_id`를 꺼내 바로 조인할 수 있습니다!
  - **제약사항:** 전체 데이터가 모든 인스턴스 디스크/메모리에 복제되므로 **작은 참조/마스터 데이터(국가, 환율, 상품 카탈로그)**에만 사용해야 합니다. 또한 Changelog 토픽을 별도 생성하지 않고 원본 토픽에서 직접 복구하며, 부팅 시 먼저 로드되지만 실시간 업데이트와 엄격한 Event-Time 동기화는 보장되지 않습니다.

### 1.3 Co-Partitioning 요건과 Repartition 트리거 연산

`KStream-KStream`, `KStream-KTable`, `KTable-KTable` 기본 키 조인(Join)이 네트워크 셔플 없이 로컬에서 즉시 실행되려면 두 입력 토픽이 **Co-Partitioned** 상태여야 합니다.

**Co-Partitioning 3대 필수 조건:**
1. 조인하는 양쪽 토픽의 **파티션 수가 정확히 같아야 합니다.** (다르면 토폴로지 구동 시 `TopologyException` 발생!)
2. 양쪽 토픽 모두 **동일한 키 타입과 동일한 키 의미**를 가져야 합니다.
3. 양쪽 Producer가 **동일한 파티셔닝 전략(기본 `murmur2`)**을 사용해야 같은 키가 같은 파티션 번호로 들어갑니다.

**Key-Changing vs Value-Only 연산 구분 (시험 단골):**
- **`map()`, `flatMap()`, `selectKey()`:** 키가 바뀔 수 있는 연산으로 마킹되므로, 뒤이어 `groupByKey()`나 `join()` 같은 상태 연산을 호출하면 Kafka Streams가 자동으로 **`<app>-repartition` 내부 토픽**을 생성해 데이터를 네트워크로 재분배합니다.
- **`mapValues()`, `flatMapValues()`:** 키를 절대 건드리지 않음이 보장되므로 내부 리파티션 토픽 없이 기존 파티션 로컬에서 즉시 처리됩니다! **따라서 키를 바꿀 필요가 없다면 무조건 `mapValues()`를 사용하는 것이 성능을 극대화하는 정석입니다.**

*(참고: 만약 `KTable`과 `KTable`을 다른 키로 조인해야 한다면 Kafka Streams 2.4+의 `KTable.join(otherTable, foreignKeyExtractor, joiner)` Foreign-Key Join API를 사용해 Co-Partitioning 없이 조인할 수 있습니다.)*

### 1.4 Topology · `StreamThread` & `processing.guarantee=exactly_once_v2`

```java
Properties props = new Properties();
props.put(StreamsConfig.APPLICATION_ID_CONFIG, "fraud-detector-v1"); // Consumer Group ID 겸 내부 토픽 접두사
props.put(StreamsConfig.BOOTSTRAP_SERVERS_CONFIG, "broker1:9092");
props.put(StreamsConfig.NUM_STREAM_THREADS_CONFIG, 4); // 인스턴스당 StreamThread 수
props.put(StreamsConfig.PROCESSING_GUARANTEE_CONFIG, StreamsConfig.EXACTLY_ONCE_V2); // EOS v2!
props.put(StreamsConfig.NUM_STANDBY_REPLICAS_CONFIG, 1); // 장애 대비 Warm Standby 상태 복제
```

- **`application.id`:** Kafka Streams에서 가장 중요한 설정으로, ① Consumer Group `group.id` 역할, ② 내부 `repartition` / `changelog` 토픽명 접두사 역할을 동시에 수행합니다.
- **`processing.guarantee`:**
  - `at_least_once` (기본값): 장애 시 일부 레코드 중복 처리 가능.
  - `exactly_once_v2` (Kafka 2.5+ KIP-447, 구 `exactly_once_beta`): **StreamThread당 1개의 Transactional Producer**만 사용하여 구버전 `exactly_once`(Task당 1개 Producer) 대비 브로커 트랜잭션 부하와 메모리를 획기적으로 낮추면서도 입력 오프셋·Changelog·출력 토픽을 원자적으로 커밋합니다. (브로커 2.5+ 필요; Kafka 4.0에서는 `exactly_once_v2`만 남고 구 `exactly_once` 제거)

---

## 2. Stateful 연산 · RocksDB · Windowing · Time Semantics

### 2.1 RocksDB State Store · Changelog 복구 & Standby Replicas

`count()`, `aggregate()`, `reduce()`, `join()`, `windowedBy()` 같은 Stateful 연산은 중간 상태를 로컬 임베디드 키-값 DB인 **RocksDB**에 저장합니다.

1. **내구성 백업 (Changelog Topic):** RocksDB는 로컬 디스크에 있으므로 컨테이너가 파괴되면 날아갑니다. 이를 막기 위해 모든 상태 업데이트는 동시에 Kafka 브로커의 컴팩트 내부 토픽(`<app>-<store>-changelog`)으로 비동기/트랜잭셔널하게 복제됩니다.
2. **복구 시간 병목과 `num.standby.replicas`:**
   - 만약 State Store 크기가 50GB인 인스턴스가 장애 나면, 새로 할당받은 인스턴스가 Changelog 토픽 처음부터 50GB를 전부 읽어 RocksDB를 재구축하는 동안 수십 분간 서비스가 멈출 수 있습니다.
   - **`num.standby.replicas=1`**(권장)으로 설정하면 다른 인스턴스들이 백그라운드에서 해당 Task의 Changelog를 미리 따라가며 **Warm Standby RocksDB 복제본**을 유지합니다. 장애 시 Active Task가 Standby가 있던 인스턴스로 우선 배치(`HighAvailabilityTaskAssignor`)되어 수 초 만에 복구가 끝납니다.
3. **RocksDB 메모리 함정 (Off-Heap OOMKilled):**
   - RocksDB는 JNI C++ 네이티브 라이브러리이므로 JVM Heap(`-Xmx`)이 아닌 **OS 네이티브 메모리(Off-Heap)**를 사용합니다. Docker/Kubernetes 컨테이너에서 `memory limit = 4GB`인데 `-Xmx3.5G`를 주면 RocksDB 블록 캐시·인덱스 메모리가 나머지 0.5GB를 초과해 커널 **OOMKilled**로 프로세스가 강제 종료됩니다. 프로덕션에서는 전체 컨테이너 메모리의 상당 부분을 RocksDB용으로 남기거나 `RocksDBConfigSetter`로 `BlockBasedTableConfig` 캐시 상한을 제한해야 합니다.

### 2.2 4대 Windowing 유형 비교

스트림 집계나 Stream-Stream Join에서 무한정 상태를 키울 수 없으므로 시간 구간(Window)으로 잘라 집계합니다.

| 윈도우 유형 | API / 정의 | 구간 고정/겹침 여부 | 대표 사용 시나리오 |
| :--- | :--- | :---: | :--- |
| **Tumbling Window** | `TimeWindows.ofSizeWithNoGrace(Duration.ofMinutes(5))` | 고정 크기 · **비겹침(Non-overlapping)** | "매 정각 5분(00:00~00:05, 00:05~00:10) 단위 결제 총액" |
| **Hopping Window** | `TimeWindows.ofSizeAndGrace(...).advanceBy(Duration.ofMinutes(1))` | 고정 크기 · **겹침(Overlapping)** (`advance < size`) | "1분마다 갱신되는 최근 5분간 이동 평균/이상 거래 탐지" |
| **Sliding Window** | `SlidingWindows.ofTimeDifferenceWithNoGrace(Duration.ofMinutes(5))` | **레코드 도착 시점 기준 동적 겹침** (격자 정렬 없음) | "두 이벤트 간 시차가 정확히 5분 이내인 상관관계 집계 / Stream-Stream Join" |
| **Session Window** | `SessionWindows.ofInactivityGapWithNoGrace(Duration.ofMinutes(10))` | **동적 크기** (비활동 간격 `gap` 초과 시 분리, 지연 도착 시 병합!) | "웹/앱 사용자 접속 세션별 클릭 수 (10분간 활동 없으면 세션 종료)" |

### 2.3 Time Semantics (Event / Ingestion / Processing) & Grace Period

Kafka 레코드 하나에는 타임스탬프가 있고, Kafka Streams는 **`TimestampExtractor`**를 통해 어떤 시각을 기준으로 윈도우를 나눌지 결정합니다.

1. **Event Time (`FailOnInvalidTimestamp` 등, 기본):** Producer가 이벤트를 생성할 때 기록한 시각(또는 페이로드 내부의 `created_at` 추출 커스텀 Extractor). **모바일 오프라인 전송이나 네트워크 지연이 있어도 실제 사건 발생 시각대로 집계되며 과거 데이터 재처리 시 동일한 결정론적 결과가 나옵니다.**
2. **Ingestion Time (`LogAppendTime`):** 토픽 설정 `message.timestamp.type=LogAppendTime` 시 Partition Leader가 브로커 디스크에 기록한 시각으로 덮어씌움.
3. **Processing Time (`WallclockTimestampExtractor`):** Kafka Streams 앱이 현재 시스템 시계로 레코드를 소비하는 시각. 빠르지만 지연 도착이나 재처리 시 과거 데이터가 현재 윈도우에 뭉개지는 왜곡이 발생합니다.

**Grace Period (`ofSizeAndGrace(size, grace)`):**
네트워크 지연으로 Event Time 기준 `10:03` 이벤트가 실제 `10:06`에 늦게(Out-of-Order) 도착했을 때, `10:00~10:05` 윈도우를 바로 닫지 않고 `grace=2분`만큼 열어두어 정상 합산합니다. `Stream Time`이 `windowEnd + grace`를 넘긴 뒤에 도착한 레코드는 **Late Record**로 간주해 조용히 폐기(드롭)하고 `dropped-records` 메트릭을 증가시킵니다.

### 2.4 `suppress()` & Interactive Queries

- **`suppress(Suppressed.untilWindowCloses(...))`:** 기본적으로 Kafka Streams 윈도우 집계는 새 레코드가 들어올 때마다 중간 집계 결과를 매번 다운스트림으로 방출합니다. 이를 막고 **윈도우가 `windowEnd + grace`를 지나 완전히 닫힌 뒤 최종 1회만 결과를 내보내려면** `.suppress(Suppressed.untilWindowCloses(BufferConfig.unbounded()))`를 연결합니다. *(주의: Event Time 기반 `Stream Time`이 전진해야 닫히므로 토픽에 후속 메시지가 전혀 안 들어오면 마지막 윈도우가 대기할 수 있습니다.)*
- **Interactive Queries (`streams.queryMetadataForKey(...)`):** 별도 Redis/PostgreSQL 없이 Kafka Streams 인스턴스 내부의 RocksDB State Store를 직접 REST API로 노출해 조회합니다. 요청을 받은 인스턴스가 해당 Key의 파티션을 갖고 있지 않으면 `StreamsMetadata`에서 소유 호스트/포트(`application.server` 설정값)를 찾아 HTTP RPC로 포워딩합니다.

---

## 3. ksqlDB 스트림 SQL · Kafka 보안(TLS · SASL · ACL)

### 3.1 ksqlDB `CREATE STREAM` vs `CREATE TABLE` & Push vs Pull Query

**ksqlDB**는 내부적으로 Kafka Streams 토폴로지를 자동 생성·실행하는 이벤트 스트리밍 데이터베이스(SQL 엔진)입니다.

```sql
-- 1. 불변 이벤트 스트림 선언 (Avro 스키마 자동 연동)
CREATE STREAM orders_stream (
  order_id VARCHAR KEY,
  user_id VARCHAR,
  amount BIGINT
) WITH (KAFKA_TOPIC='orders.events', VALUE_FORMAT='AVRO');

-- 2. 1분 Tumbling Window 집계 테이블 생성 (Materialized View)
CREATE TABLE user_spend_1m AS
  SELECT user_id, SUM(amount) AS total_amount, COUNT(*) AS tx_count
  FROM orders_stream
  WINDOW TUMBLING (SIZE 1 MINUTE)
  GROUP BY user_id
  EMIT CHANGES;

-- 3. Push Query (지속적 실시간 스트림 구독)
SELECT * FROM user_spend_1m EMIT CHANGES;

-- 4. Pull Query (현재 시점의 특정 키 상태 단발 조회 - EMIT 없음!)
SELECT * FROM user_spend_1m WHERE user_id = 'U100';
```

| 비교 항목 | Push Query (`EMIT CHANGES` / `EMIT FINAL`) | Pull Query (`EMIT` 절 없음) |
| :--- | :--- | :--- |
| **동작 방식** | 새로운 이벤트가 도착할 때마다 실시간 변경분을 스트리밍 구독 | 요청 시점의 **Materialized State Store 스냅샷**을 즉시 반환하고 종료 |
| **대상 객체** | `STREAM` 및 `TABLE` 모두 가능 | **상태가 구체화된 `TABLE`만 가능** (일반 `STREAM` 조회 불가) |
| **주요 용도** | 실시간 대시보드 푸시, 알림 트리거, 파생 토픽 생성(`CSAS/CTAS`) | REST API 백엔드에서 특정 사용자/주문의 현재 상태 포인트 조회 |

### 3.2 전송 구간 암호화 (TLS/SSL) 및 mTLS 상호 인증

프로덕션 클러스터에서 평문 `PLAINTEXT`를 끄고 **전송 구간 암호화(Encryption in Transit)**를 적용하려면 SSL/TLS 리스너를 구성합니다.

- **Keystore (`ssl.keystore.location`):** 서버/클라이언트 **자신의 개인키 + 공개 인증서**를 보관(자신의 신원 증명용).
- **Truststore (`ssl.truststore.location`):** 상대방 인증서를 검증하기 위해 **신뢰하는 CA(또는 인증서)** 목록을 보관.
- **단방향 TLS vs 상호 TLS (mTLS):**
  - **단방향 TLS:** 클라이언트가 Truststore로 브로커 신원만 검증하고 통신을 암호화.
  - **mTLS (`ssl.client.auth=required` on Broker):** 브로커가 클라이언트에게도 인증서 제출을 강제해 브로커의 Truststore로 클라이언트 신원(Principal = 인증서 CN/DN)까지 인증합니다.
- **멀티 리스너 분리 패턴:** 내부 브로커 간 통신(`inter.broker.listener.name=INTERNAL`), 외부 클라이언트(`SASL_SSL://:9093`), KRaft 컨트롤러(`CONTROLLER://:9094`)를 분리하고 `advertised.listeners`에 클라이언트가 접근 가능한 외부 DNS를 매핑합니다.

### 3.3 SASL 인증 메커니즘 4종 비교

Kafka는 TLS 위에서 다양한 **SASL(Simple Authentication and Security Layer)** 인증(`SASL_SSL` 프로토콜)을 결합합니다. (`SASL_PLAINTEXT`는 암호화가 없으므로 프로덕션 비권장.)

| SASL 메커니즘 | 인증 방식 | 동적 사용자 추가/변경 | 장단점 및 최적 환경 |
| :--- | :--- | :---: | :--- |
| **`SASL/PLAIN`** | 정적 JAAS 설정 파일의 평문 ID/PW 대조 | ❌ (파일 수정·재시작 필요) | 단순 테스트용. 평문 관리 및 동적 회전 불가로 프로덕션 비권장 |
| **`SASL/SCRAM-SHA-256` / `512`** | Salted Challenge-Response, KRaft/ZK에 해시 저장 | **✅ 가능 (`kafka-configs.sh`)** | **표준 ID/PW 프로덕션 권장.** 브로커 재시작 없이 계정 생성·비밀번호 회전 가능 |
| **`SASL/OAUTHBEARER`** | OIDC / OAuth 2.0 JWT 액세스 토큰 검증 | ✅ (중앙 IdP 관리) | **엔터프라이즈 SSO, Okta/Keycloak/IAM 연동, 단기 토큰(Short-lived) 표준** |
| **`SASL/GSSAPI`** | Kerberos 티켓 기반 인증 | ✅ (KDC 관리) | 기존 엔터프라이즈 Active Directory / Hadoop Kerberos 환경 통합 |

### 3.4 Kafka ACLs (`StandardAuthorizer`) & 최소 권한 원칙

인증(Authentication: "너는 누구인가?")을 통과했다면 인가(Authorization: "무엇을 할 수 있는가?")가 필요합니다. KRaft 모드에서는 **`authorizer.class.name=org.apache.kafka.metadata.authorizer.StandardAuthorizer`**를 사용합니다.

**ACL 5요소 구조:** `Principal` + `PermissionType(ALLOW/DENY)` + `Host` + `Operation` + `Resource(Topic/Group/Cluster/TransactionalId)`

```bash
# Consumer 앱(User:billing-svc)이 'orders.events' 토픽을 'billing-group'으로 읽기 위한 필수 ACL 2개!
# 1) Topic READ 권한
kafka-acls.sh --bootstrap-server broker1:9093 --command-config admin.properties \
  --add --allow-principal User:billing-svc \
  --operation READ --topic orders.events

# 2) Consumer Group READ 권한 (이걸 빠뜨리면 소비 불가!)
kafka-acls.sh --bootstrap-server broker1:9093 --command-config admin.properties \
  --add --allow-principal User:billing-svc \
  --operation READ --group billing-group
```

> **시험 함정:**
> 1. Consumer에게는 반드시 **Topic `READ` + Group `READ`** 두 가지 ACL을 모두 부여해야 합니다.
> 2. Idempotent Producer(`enable.idempotence=true`)는 내부적으로 `Cluster` 리소스의 `IdempotentWrite` 권한(최신 버전에서는 일반 `WRITE`로 완화되기도 하나)과 `Topic` `WRITE`가 필요하며, **Transactional Producer**는 **`TransactionalId` 리소스에 대한 `WRITE`, `DESCRIBE` 권한**이 추가로 필요합니다.
> 3. `allow.everyone.if.no.acl.found=false`(기본값)일 때 ACL이 하나도 없는 리소스는 `super.users`를 제외한 모든 사용자의 접근이 거부(`DENY`)됩니다.

---

## 4. 다중 클러스터 복제(MirrorMaker 2) · 모니터링 · 운영 트러블슈팅

### 4.1 MirrorMaker 2 (MM2) 아키텍처와 Offset Translation

멀티 리전 재해 복구(Active-Passive DR), 지리적 분산(Active-Active), 무중단 클러스터 마이그레이션에는 Kafka Connect 프레임워크 위에 구축된 **MirrorMaker 2 (MM2)**를 사용합니다.

MM2는 내부적으로 3가지 핵심 커넥터로 동작합니다:
1. **`MirrorSourceConnector`:** 소스 토픽 데이터, ACL, 토픽 설정(`partitions`, `retention.ms`)을 타겟 클러스터로 복제하며 토픽명 앞에 소스 별칭 접두사를 붙입니다(예: `us-east.orders`). **이 토픽 접두사 분리(`IdentityReplicationPolicy`를 함부로 쓰지 않는 이유)가 Active-Active 양방향 복제 시 무한 Ping-Pong 루프를 막아줍니다.**
2. **`MirrorCheckpointConnector`:** 소스 클러스터의 Consumer Group 오프셋과 타겟 클러스터 오프셋 간의 매핑(`__consumer_offsets` vs `checkpoints.internal` 토픽)을 주기적으로 동기화합니다.
3. **`MirrorHeartbeatConnector`:** 클러스터 간 복제 연결 상태와 종단 간 복제 지연을 측정하기 위해 하트비트 이벤트를 발행합니다.

> **핵심 포인트 (Offset Translation):** 소스 클러스터 파티션 0의 오프셋 `1000`이 타겟 클러스터 파티션 0에서는 오프셋 `1000`과 **절대 1:1로 일치하지 않습니다**(보존 기간 차이, 재시도, 선별 복제 때문). 따라서 DR 페일오버 시 Consumer가 타겟 클러스터에서 중복이나 유실 없이 정확히 이어서 읽으려면 `MirrorCheckpointConnector`가 기록한 체크포인트와 `RemoteClusterUtils.translateOffsets()`를 통해 변환된 타겟 오프셋으로 시작해야 합니다.

### 4.2 Consumer Lag 모니터링

**Consumer Lag = `Log End Offset (LEO)` − `Consumer Group Committed Offset`**
(파티션에 쌓인 최신 메시지 위치 대비 컨슈머가 얼마나 뒤처져 있는지를 나타내는 가장 직관적인 서비스 건강 지표)

- **확인 도구:** `kafka-consumer-groups.sh --describe --group <name>`, 클라이언트 JMX(`records-lag-max`), **Burrow**, Prometheus Kafka Exporter.
- **정상 스파이크 vs 장애 구분:** 마케팅 푸시로 프로듀서 유입이 순간 폭증해 Lag이 10만 건으로 올라갔더라도 `CURRENT-OFFSET`이 계속 빠르게 증가하고 있다면 정상 처리 중(일시 스파이크)입니다. 반면 `LAG`은 늘어나는데 `CURRENT-OFFSET`이 멈춰 있다면 컨슈머 크래시, 데드락, 또는 Rebalance Storm 장애입니다.
- **트랜잭션 1~2 Lag 착시:** `Transactional Producer` 토픽에서는 트랜잭션 종료 마커(Commit/Abort Control Record)도 1개의 오프셋을 차지하므로 컨슈머가 모든 데이터 레코드를 다 읽었어도 컨트롤 레코드 위치 때문에 `LAG=1`이 남아있는 것처럼 보일 수 있습니다.

### 4.3 브로커 핵심 JMX 운영 알람 메트릭

| JMX 메트릭 | 정상 목표치 | 이상 징후 시 의미 및 긴급 대응 |
| :--- | :---: | :--- |
| **`UnderReplicatedPartitions` (URP)** | **`0`** | 팔로워가 리더 복제를 못 따라잡아 ISR에서 빠진 파티션 존재. 디스크 I/O 병목, 네트워크 포화, 브로커 다운, 긴 GC Pause 점검 필수. |
| **`OfflinePartitionsCount`** | **`0`** | **P1 긴급 장애!** 리더가 살아있지 않아 해당 파티션 읽기/쓰기 전면 중단. 죽은 브로커 복구 또는(`unclean` 여부 판단) 긴급 조치 필요. |
| **`ActiveControllerCount`** (클러스터 합계) | **`1`** | 합계가 `0`이면 컨트롤러 없음(클러스터 메타데이터 마비), `2 이상`이면 Split-Brain 징후. |
| **`ISRShrinksPerSec` / `ISRExpandsPerSec`** | **`0`** | 빈번한 축소/확장 반복(Flapping)은 `replica.lag.time.max.ms` 초과 유발 GC Pause 또는 네트워크 불안정 신호. |
| **`RequestHandlerAvgIdlePercent`** | **`> 0.3` (30%+)** | 브로커 요청 처리 스레드풀 포화 여부. 0에 가까워지면 `num.io.threads` 또는 브로커 증설 필요. |

### 4.4 Rolling Restart · Partition Reassignment & Client Quota

1. **무중단 Rolling Restart:** 브로커 설정 변경이나 OS 패치 시에는 반드시 한 번에 1대씩 재시작하며, `controlled.shutdown.enable=true`(기본값)로 리더십을 다른 ISR에 우아하게 넘긴 뒤 내리고, 다음 브로커를 재시작하기 전에 **`UnderReplicatedPartitions == 0`으로 완전히 복구되었는지 확인**해야 합니다.
2. **Partition Reassignment (`kafka-reassign-partitions.sh`)와 스로틀 해제:**
   - 새 브로커를 클러스터에 추가해도 기존 토픽 파티션이 자동으로 새 브로커로 옮겨가지 않습니다! `kafka-reassign-partitions.sh`로 이동 계획을 생성(`--generate`)하고 실행(`--execute`)해야 합니다.
   - 대용량 이동 시 네트워크 NIC가 포화되어 실시간 트래픽이 죽지 않도록 반드시 **`--throttle 50000000`**(예: 50MB/s)을 걸고, **`--verify`로 완료 확인 시 설정된 리플리케이션 스로틀이 자동 제거됨을 반드시 확인**해야 합니다. (스로틀을 안 풀면 이후 일반 ISR 복제 속도까지 영구 제한됩니다!)
3. **Client Quotas (`producer_byte_rate`, `consumer_byte_rate`, `request_percentage`):** 멀티테넌트 클러스터에서 특정 폭주 클라이언트가 대역폭이나 브로커 CPU를 독점하는 Noisy Neighbor 현상을 막기 위해 User 또는 `client-id` 단위로 동적 쿼터를 걸어 초과 요청 시 브로커가 의도적으로 응답을 지연(Throttling)시켜 클러스터 전체를 보호합니다.

---

## 5. 실전 Kafka Streams DSL 코드 & MM2 · Quota CLI 치트시트

### 5.1 Kafka Streams DSL 종합 예시 (GlobalKTable 조인 + Tumbling Window + `suppress`)

```java
StreamsBuilder builder = new StreamsBuilder();

// 1. 주문 이벤트 스트림 (Key: order_id)
KStream<String, Order> orders = builder.stream("orders.events");

// 2. 작은 참조 데이터(상품 정보, Key: product_id) -> Non-Key Join을 위해 GlobalKTable 사용
GlobalKTable<String, Product> products = builder.globalTable("ref.products");

// 3. Co-Partitioning 없이 Foreign-Key Join 후, 키 변경 없는 mapValues()로 금액 추출
KStream<String, EnrichedOrder> enriched = orders.join(
    products,
    (orderId, order) -> order.getProductId(),          // KeyValueMapper (외래 키 추출)
    (order, product) -> new EnrichedOrder(order, product)
);

// 4. 상품 카테고리별 5분 Tumbling Window 매출 집계 + Grace 1분 + 최종 확정 시 1회 방출
enriched
    .selectKey((orderId, eo) -> eo.getCategory())      // Key 변경 -> Repartition 토픽 자동 생성
    .groupByKey()
    .windowedBy(TimeWindows.ofSizeAndGrace(Duration.ofMinutes(5), Duration.ofMinutes(1)))
    .aggregate(
        () -> 0L,
        (category, eo, total) -> total + eo.getAmount(),
        Materialized.as("category-revenue-5m-store")   // Interactive Queries 조회 가능 Store 이름
    )
    .suppress(Suppressed.untilWindowCloses(Suppressed.BufferConfig.unbounded()))
    .toStream()
    .map((windowedKey, sum) -> KeyValue.pair(windowedKey.key(), sum))
    .to("analytics.category-revenue-5m");
```

### 5.2 MirrorMaker 2 (`mm2.properties`) & Client Quota / Reassignment CLI

```properties
# MirrorMaker 2 Dedicated Mode (Active-Passive / Active-Active 설정 핵심)
clusters = us-east, eu-west
us-east.bootstrap.servers = east-broker1:9092,east-broker2:9092
eu-west.bootstrap.servers = west-broker1:9092,west-broker2:9092

# us-east -> eu-west 단방향 복제 활성화 (타겟에 us-east.<topic> 생성)
us-east->eu-west.enabled = true
us-east->eu-west.topics = orders\..*, payments\..*
us-east->eu-west.groups = .*
sync.group.offsets.enabled = true
emit.checkpoints.interval.seconds = 30
```

```bash
# 1. Client Quota 설정 (특정 User의 Producer/Consumer 대역폭을 10MB/s로 제한)
kafka-configs.sh --bootstrap-server broker1:9093 --command-config admin.properties \
  --alter --add-config 'producer_byte_rate=10485760,consumer_byte_rate=10485760' \
  --entity-type users --entity-name analytics-batch-svc

# 2. 파티션 재할당 스로틀 실행 후 반드시 --verify로 스로틀 해제!
kafka-reassign-partitions.sh --bootstrap-server broker1:9092 \
  --reassignment-json-file move-plan.json --throttle 50000000 --execute
kafka-reassign-partitions.sh --bootstrap-server broker1:9092 \
  --reassignment-json-file move-plan.json --verify
```

---

## 6. Domain 4 핵심 자가 점검 요약

- **추상화 3종 & 조인:** `KStream`(Append-Only 이벤트), `KTable`(키별 최신 Upsert, `null` Value=Tombstone 삭제, `null` Key 무시), `GlobalKTable`(모든 파티션 전체 복제, Co-Partitioning 불필요, Non-Key Foreign-Key Join). 기본 키 조인은 양쪽 토픽의 **파티션 수·키·파티셔너 일치(Co-Partitioning)** 필수.
- **성능 & EOS:** 키 변경 없는 변환은 `mapValues()`/`flatMapValues()`(내부 리파티션 토픽 생성 회피), **`processing.guarantee=exactly_once_v2`**(StreamThread당 1 Transactional Producer), `num.standby.replicas=1`(RocksDB 빠른 Warm Standby 장애 복구), 컨테이너 메모리 설정 시 RocksDB Off-Heap 블록 캐시 여유 확보 필수.
- **Windowing & Time:** Tumbling(비겹침 고정), Hopping(겹침 고정), Sliding(도착 시차), Session(비활동 간격 동적 병합). Event Time + `grace()` + `suppress(untilWindowCloses)`로 지연 데이터 반영 후 최종 1회 방출.
- **ksqlDB & 보안:** Push Query(`EMIT CHANGES`, 스트림/테이블 구독) vs Pull Query(`EMIT` 없음, Materialized `TABLE` 포인트 조회 전용). 프로덕션 보안 = `SASL_SSL`(`SCRAM-SHA-512` 또는 `OAUTHBEARER`) + `StandardAuthorizer` ACL(**Consumer는 Topic `READ` + Group `READ` 둘 다 필수**).
- **운영 & DR:** MM2(토픽 별칭 접두사로 무한 루프 방지 + `MirrorCheckpointConnector` 오프셋 변환), 핵심 JMX 알람 **`URP=0`, `OfflinePartitions=0`, `ActiveControllerCount=1`**, 파티션 재할당 후 `--verify`로 스로틀 해제, Client Quota로 Noisy Neighbor 차단.
