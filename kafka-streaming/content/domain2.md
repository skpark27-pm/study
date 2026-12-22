# Domain 2: Producer · Consumer · 전달 보장 (25%)

**Domain 2 (25%)**는 Kafka 애플리케이션 개발의 심장부인 **Producer 전송 파이프라인(`acks`, 멱등성, 트랜잭션 기반 EOS, 배칭·압축·파티셔닝·타임아웃 계층)**과 **Consumer 소비 파이프라인(Consumer Group, 리밸런싱 프로토콜, Static Membership, 오프셋 커밋 전략, 폴 루프 관리, `read_committed`, Non-Blocking Retry & DLQ)**을 심층적으로 다룹니다.

> **핵심 포인트:** CCDAK 개발자 영역에서 가장 변별력이 높은 주제는 **전달 보장 스펙트럼(At-Most-Once → At-Least-Once → Exactly-Once)**을 구현하는 정확한 Producer-Broker-Consumer 설정 조합과, 장애/지연 상황에서 **Rebalance Storm**과 **Head-of-Line Blocking**을 피하는 코드 패턴입니다.

---

## 1. Producer 내구성 · 멱등성 · 트랜잭션(EOS)

### 1.1 전달 보장(Delivery Semantics)과 `acks` 3단계

Producer가 `send()`를 호출하면 메시지는 즉시 네트워크로 날아가는 것이 아니라 내부 직렬화기 → 파티셔너 → **RecordAccumulator(파티션별 배치 버퍼)**를 거쳐 백그라운드 **Sender(I/O) 스레드**가 브로커로 전송합니다. 이때 브로커가 어느 시점에 성공 응답(ACK)을 돌려줄지를 `acks`로 결정합니다.

| `acks` 설정 | 브로커 ACK 반환 시점 | 지연시간 & 처리량 | 유실 가능성 및 특징 |
| :--- | :--- | :--- | :--- |
| **`acks=0`** | Producer가 소켓에 보낸 즉시 성공 간주 (브로커 응답 대기 안 함) | 최고 처리량, 최저 지연 | 브로커가 죽었거나 파티션 오류가 나도 감지 불가. **At-Most-Once** (클릭로그/IoT 메트릭 등). |
| **`acks=1`** | **Partition Leader**가 로컬 디스크(Page Cache)에 기록하자마자 ACK 반환 | 중간 (팔로워 대기 없음) | Leader 기록 직후 Follower 복제 전 Leader 브로커가 영구 장애 나면 메시지 유실. |
| **`acks=all` (`-1`)** | **Leader + 현재 ISR의 모든 Follower**가 로그를 복제한 뒤 ACK 반환 | 상대적 지연 (ISR 중 가장 느린 브로커 기준) | `min.insync.replicas >= 2`와 결합 시 **브로커 장애에도 무유실 보장**. Kafka 3.0+ 기본값. |

> **시험 함정:** "Producer에 `acks=all`을 설정했으므로 3개 브로커 중 2대가 죽어 Leader 혼자 남았을 때 쓰기가 실패(에러)하여 데이터 유실을 막을 것이다"라고 생각하기 쉽습니다. 하지만 `min.insync.replicas`가 기본값 `1`이라면 Leader 혼자만 ISR에 남아있어도 **"현재 ISR의 모든 레플리카(1개)에 기록 완료"** 조건을 충족해 성공해 버립니다! 따라서 반드시 토픽/브로커의 `min.insync.replicas=2`를 함께 설정해야만 원하는 안전망이 작동합니다.

### 1.2 Idempotent Producer (`enable.idempotence=true`)의 원리

`acks=all`과 `retries > 0`을 켜서 **At-Least-Once**를 달성하면 새로운 문제가 생깁니다. Leader와 ISR이 메시지를 디스크에 잘 기록하고 ACK를 보냈는데, 네트워크 패킷 유실이나 일시 타임아웃으로 Producer가 ACK를 못 받으면 어떻게 될까요? Producer는 실패로 간주하고 같은 배치를 재전송하며, 결과적으로 **브로커 로그에 동일 메시지가 2번 중복 기록**됩니다.

이를 해결하는 것이 **Idempotent Producer**(Kafka 3.0+부터 기본 `true`)입니다.
- **동작 원리:**
  1. Producer 초기화 시 브로커로부터 고유한 64비트 **Producer ID (PID)**를 발급받습니다.
  2. 각 파티션에 보내는 배치마다 `0`부터 1씩 단조 증가하는 **Sequence Number**를 붙여 보냅니다.
  3. 브로커는 파티션별로 최근 5개 배치의 `(PID, Sequence)`를 메모리에 추적합니다. 만약 이미 기록한 `Sequence <= lastSeq`가 다시 들어오면 디스크에 중복 저장하지 않고 성공 ACK만 조용히 반환합니다. 만약 `Sequence > lastSeq + 1`이면 `OutOfOrderSequenceException`으로 순서 깨짐을 감지합니다.
- **필수 선행 조건 (하나라도 어기면 예외 발생 또는 비활성화):**
  - `acks=all`
  - `retries > 0`
  - `max.in.flight.requests.per.connection <= 5`
- **명확한 한계:** Idempotent Producer는 오직 **단일 Producer 세션 × 단일 파티션 내부**에서만 중복과 순서를 보장합니다. Producer 프로세스가 크래시 후 재기동하면 새 PID를 받으므로 세션 간 중복은 못 막으며, 여러 토픽/파티션에 걸친 원자적 쓰기도 보장하지 못합니다.

### 1.3 `max.in.flight.requests.per.connection` (<= 5)와 순서 역전

`max.in.flight.requests.per.connection`은 브로커의 응답을 받기 전에 단일 TCP 연결 위로 동시에 보낼 수 있는 미확인 요청(Batch)의 최대 개수입니다.

- **Idempotence=false일 때의 순서 역전:** 값을 `5`로 두고 `Batch 1`과 `Batch 2`를 연속 발송했는데 `Batch 1`이 일시적 네트워크 오류로 실패하고 `Batch 2`가 먼저 브로커에 기록된 뒤 `Batch 1`이 재시도되어 성공하면 로그 순서가 **`[Batch 2, Batch 1]`**로 뒤집힙니다. 과거에는 이를 막기 위해 `max.in.flight=1`로 낮춰 성능을 크게 희생해야 했습니다.
- **Idempotence=true일 때의 마법 (`<= 5`):** 브로커가 각 PID당 최근 5개의 인플라이트 배치 Sequence를 버퍼링하고 재정렬하기 때문에, `max.in.flight=5`로 높은 파이프라이닝 처리량을 유지하면서도 파티션 내 엄격한 순서가 100% 보장됩니다. (단 `6` 이상으로 설정하면 `ConfigException` 발생)

### 1.4 Transactional Producer & Exactly-Once Semantics (EOS)

마이크로서비스나 스트림 처리기가 **"입력 토픽에서 메시지 읽기 → 변환 → 여러 출력 토픽에 쓰기 + 입력 오프셋 커밋"**(Consume-Transform-Produce)을 수행할 때, 출력 토픽 쓰기는 성공했는데 오프셋 커밋 직전에 프로세스가 죽으면 재시작 후 입력을 다시 읽어 출력이 중복됩니다.

이를 Kafka 내부에서 원자적으로 해결하는 것이 **Transactions API (EOS)**입니다.

```java
Properties props = new Properties();
props.put("bootstrap.servers", "broker1:9092");
props.put("transactional.id", "order-enricher-instance-01"); // 세션 간 유지되는 고유 ID
// enable.idempotence=true, acks=all 자동 강제됨

KafkaProducer<String, String> producer = new KafkaProducer<>(props);
producer.initTransactions(); // 기존 동일 transactional.id의 좀비 프로듀서 펜싱(Epoch 증가)

try {
    producer.beginTransaction();
    producer.send(new ProducerRecord<>("enriched-orders", key, enrichedValue));
    producer.send(new ProducerRecord<>("audit-logs", key, auditValue));
    // Consumer 오프셋 커밋도 동일한 트랜잭션에 묶음!
    producer.sendOffsetsToTransaction(currentOffsets, consumer.groupMetadata());
    producer.commitTransaction(); // 모든 쓰기 + 오프셋 커밋을 일괄 확정 (2PC Commit Marker 기록)
} catch (ProducerFencedException | OutOfOrderSequenceException | AuthorizationException e) {
    producer.close(); // 복구 불가능한 펜싱 예외: 즉시 종료
} catch (KafkaException e) {
    producer.abortTransaction(); // 일시적 오류: 트랜잭션 롤백 (Abort Marker 기록)
}
```

**Transactions 핵심 메커니즘 3가지:**
1. **Zombie Fencing (`transactional.id`):** 네트워크 단절로 갇힌 옛날 인스턴스(좀비)가 다시 살아나 중복 기록하는 것을 막기 위해, 새 인스턴스가 `initTransactions()`를 호출하면 Transaction Coordinator가 내부 `__transaction_state` 토픽에 **Producer Epoch**를 증가시킵니다. 이후 옛 좀비 인스턴스가 요청을 보내면 `ProducerFencedException`으로 즉시 차단됩니다.
2. **Transaction Marker (Commit/Abort):** 커밋 또는 롤백 시 Transaction Coordinator가 해당 트랜잭션이 쓴 모든 파티션에 제어 레코드(Control Record)를 기록합니다.
3. **Consumer `isolation.level=read_committed` 필수:** Producer가 트랜잭션을 롤백(`abortTransaction()`)해도 이미 브로커 로그에 쓰인 레코드가 물리적으로 지워지지는 않습니다. 따라서 다운스트림 Consumer가 반드시 **`isolation.level=read_committed`**로 설정되어야만 커밋된 트랜잭션 레코드만 읽고 Aborted 레코드는 건너뜁니다.
4. **EOS의 경계:** Kafka Transactions는 오직 **Kafka → Kafka** 내부 파이프라인에서만 EOS를 보장합니다. Kafka에서 읽어 외부 RDBMS나 HTTP API를 호출하는 작업은 Kafka 트랜잭션에 묶을 수 없으므로, 외부 시스템에는 멱등성 키(Idempotency Key) 기반 Upsert나 Outbox 패턴을 결합해야 합니다.

---

## 2. Producer 배치 · 압축 · 파티셔닝 · 재시도 튜닝

### 2.1 `batch.size` & `linger.ms` 처리량-지연시간 균형

Producer의 성능을 좌우하는 가장 중요한 두 개의 레버입니다.

- **`batch.size` (기본 `16384` = 16KB):** 동일 파티션으로 가는 메시지들을 하나의 요청으로 묶어 보낼 버퍼의 **최대 바이트 크기**입니다. (주의: 단일 메시지 크기가 `batch.size`보다 크면 배칭 없이 즉시 단독 전송됩니다.)
- **`linger.ms` (기본 `0` ms):** 배치가 `batch.size`만큼 아직 안 찼을 때 Sender 스레드가 추가 메시지를 기다려주는 **최대 대기 시간**입니다.
- **발송 트리거 조건 (OR 조건):**
  - 조건 A: 해당 파티션 배치가 `batch.size`에 도달함 → **즉시 전송** (`linger.ms`를 기다리지 않음!)
  - 조건 B: 첫 메시지가 배치에 들어온 후 `linger.ms` 시간이 경과함 → `batch.size`가 다 안 차도 **즉시 전송**
- **튜닝 지침:** 고처리량 로그/이벤트 파이프라인에서는 `linger.ms=5~20`, `batch.size=65536~131072`(64KB~128KB)로 올리면 배치 크기가 커져 네트워크 RPC 횟수가 급감하고 아래 설명할 압축률이 극적으로 향상됩니다.

### 2.2 압축 코덱 (`compression.type`) 선택 기준

Kafka 압축은 개별 레코드 단위가 아니라 **RecordBatch 전체**를 한 번에 압축하므로 배치가 클수록 압축률이 높아집니다.
특히 Kafka 브로커는 기본 설정(`compression.type=producer`)에서 **Producer가 보낸 압축 배치를 풀지 않고 그대로 디스크에 저장하고 Consumer에게 전달**합니다(End-to-End Compression). Consumer가 읽을 때 비로소 압축을 풉니다.

| 코덱 | 압축률 | CPU 부하 | 압축/해제 속도 | 권장 사용처 |
| :--- | :---: | :---: | :---: | :--- |
| **`none`** (기본) | 없음 | 없음 | 최고 | 이미 압축된 바이너리(JPEG/Gzip 페이로드) 전송 시 |
| **`lz4`** | 중상 | 매우 낮음 | **가장 빠름** | **대부분의 실시간 고처리량 프로덕션 표준** |
| **`snappy`** | 중 | 낮음 | 매우 빠름 | Google 생태계, 낮은 CPU 오버헤드 중심 파이프라인 |
| **`zstd`** | **매우 높음** | 중 | 빠름 (Gzip보다 훨씬 빠름) | **네트워크/스토리지 비용 절감 + 고압축 최우선 (Kafka 2.1+)** |
| **`gzip`** | 높음 | **매우 높음** | 느림 | CPU 여유가 많고 대역폭이 극도로 제한된 레거시 구간 |

> **시험 함정:** 토픽 레벨에서 `compression.type=gzip`처럼 특정 코덱을 강제 지정하고 Producer는 `lz4`로 보내면, 브로커가 매 배치를 수신할 때마다 `lz4`를 풀고 `gzip`으로 재압축하느라 브로커 CPU가 급증합니다. 항상 토픽은 기본값 `producer`로 두고 Producer가 압축하도록 설계하세요.

### 2.3 `StickyPartitioner` & 파티셔닝 전략

1. **Key가 있는 경우 (`key != null`):** `Utils.toPositive(Utils.murmur2(keyBytes)) % numPartitions`로 파티션을 결정합니다. 동일 키는 항상 같은 파티션으로 가지만, 특정 키에 트래픽이 몰리는 **Hot Key (Data Skew)**가 발생하면 특정 파티션과 그 파티션을 맡은 브로커/컨슈머 1개만 과부하에 걸립니다. 해결책은 키에 임의 접미사(Salting)를 붙이거나 커스텀 파티셔너를 사용하는 것입니다(단 순서 요구사항과 타협 필요).
2. **Key가 없는 경우 (`key == null`):**
   - 구버전(Kafka < 2.4)은 매 메시지마다 Round-Robin으로 파티션을 돌려 배칭이 조각났습니다.
   - **Kafka 2.4+ 기본 `StickyPartitioner`:** 키가 없는 메시지들은 현재 선택된 "Sticky" 파티션의 배치가 가득 차서 전송될 때까지 계속 같은 파티션에 쌓은 뒤 다음 파티션으로 전환합니다. 이를 통해 Null-Key 트래픽의 지연시간을 줄이고 배치 크기를 극대화합니다. (Kafka 3.3+에서는 브로커 큐 상태에 따라 느린 브로커를 피하는 Adaptive Partitioning도 지원)

### 2.4 Producer 버퍼링과 타임아웃 계층 구조

```text
producer.send() 호출
  ├─ [1] max.block.ms (기본 60,000ms):
  │      메타데이터 미수신 또는 buffer.memory(기본 32MB) 가득 참 → 대기 후 TimeoutException
  └─ [2] RecordAccumulator 진입 시점부터 delivery.timeout.ms (기본 120,000ms) 타이머 시작!
       ├─ linger.ms (배치 대기)
       └─ Sender 스레드 전송 시도 (최대 retries = Integer.MAX_VALUE)
            ├─ request.timeout.ms (기본 30,000ms): 브로커 1회 응답 대기 한도
            └─ retry.backoff.ms (기본 100ms): 재시도 간 대기
```

- **핵심 부등식:** 반드시 `delivery.timeout.ms >= linger.ms + request.timeout.ms` 를 만족해야 합니다.
- **재시도 가능(Retriable) vs 불가능(Non-Retriable) 예외:**
  - *Retriable:* `NotLeaderOrFollowerException`, `NetworkException`, `TimeoutException` → `delivery.timeout.ms` 내에서 자동 재시도.
  - *Non-Retriable:* `RecordTooLargeException`(`max.request.size` 초과), `SerializationException`, `InvalidTopicException`, `TopicAuthorizationException` → 재시도 없이 즉시 실패 콜백.

---

## 3. Consumer Group · 리밸런싱 프로토콜 · 오프셋 관리

### 3.1 Consumer Group의 수평 확장 규칙

Kafka는 `group.id` 설정 하나로 Queue 모델(작업 분산)과 Pub/Sub 모델(브로드캐스트)을 동시에 구현합니다.
- **동일 `group.id` 내:** 토픽의 각 파티션은 그룹 내 **단 하나의 Consumer 인스턴스에만** 할당됩니다. (1 Partition = 1 Consumer in Group)
- **다른 `group.id` 간:** 서로 완전히 독립된 오프셋을 가지므로 동일 토픽의 모든 메시지를 각자 소비합니다.

> **시험 함정:** 파티션이 6개인 토픽을 소비하는 `group.id=billing`에 컨슈머 인스턴스를 6대에서 10대로 늘렸습니다. 처리량이 증가할까요? **전혀 증가하지 않습니다!** 나머지 4대의 컨슈머는 할당받을 파티션이 없어 완전히 유휴(Idle) 상태로 놀게 됩니다. 컨슈머 병렬성 상한은 항상 **구독 토픽의 파티션 수**입니다.

### 3.2 리밸런싱 프로토콜: Eager vs Cooperative Sticky

컨슈머 그룹에 새 인스턴스가 합류하거나 기존 인스턴스가 장애로 이탈하거나 구독 토픽 파티션이 늘어나면 **Group Coordinator**(브로커 중 하나) 주도로 파티션 소유권을 재분배하는 **리밸런싱(Rebalancing)**이 일어납니다.

| 할당 전략 (`partition.assignment.strategy`) | 리밸런스 방식 | 동작 및 장단점 |
| :--- | :--- | :--- |
| **`RangeAssignor`** (과거 기본) | **Eager (Stop-the-World)** | 모든 컨슈머가 보유 파티션을 전부 반납하고 대기 후 재할당. 여러 토픽 구독 시 앞번호 파티션(`P0`)이 첫 번째 컨슈머에 몰리는 편향 발생. |
| **`RoundRobinAssignor`** | **Eager (Stop-the-World)** | 모든 토픽의 파티션을 라운드로빈으로 균등 배분하나 여전히 전체 중단 발생. |
| **`StickyAssignor`** | **Eager** (단 기존 할당 최대 유지) | 재할당 시 기존 파티션을 최대한 유지하려 하나 프로토콜상 여전히 초기 Revoke(전체 중단)를 거침. |
| **`CooperativeStickyAssignor`** (권장/최신 기본 조합) | **Incremental Cooperative** | **전체 중단 없음!** 이동이 꼭 필요한 파티션만 해당 컨슈머에서 회수(`onPartitionsRevoked`)하고 나머지 파티션은 계속 소비하면서 2차 조인 라운드에서 새 컨슈머에 부여. |

*(참고: Kafka 4.0 KIP-848 차세대 Consumer Rebalance Protocol에서는 서버 측 Coordinator가 할당 계산을 주도해 리밸런싱 지연과 Stop-the-World를 완전히 제거합니다.)*

### 3.3 Static Group Membership (`group.instance.id`)

Kubernetes 환경에서 Pod를 재배포하거나 짧은 JVM GC Pause가 발생해 컨슈머가 잠깐 내려갔다가 10초 만에 복귀하는 상황에서도, 기본 Dynamic Membership에서는 `LeaveGroup` 요청(우아한 종료)이나 타임아웃으로 인해 불필요한 리밸런스가 발생합니다. 특히 Kafka Streams처럼 대용량 RocksDB 상태 저장소를 가진 앱은 파티션이 다른 인스턴스로 이동할 때마다 수 GB의 Changelog 복구가 일어나 치명적입니다.

- **해결책:** 각 컨슈머 인스턴스에 파드/호스트별 고유하고 영속적인 **`group.instance.id`**(예: `worker-pod-0`)를 부여하고 `session.timeout.ms`(예: 45초~2분)를 재시작 시간보다 길게 설정합니다.
- **동작:**
  1. 컨슈머가 `close()`로 내려갈 때도 `LeaveGroup` 요청을 보내지 않습니다.
  2. Coordinator는 `session.timeout.ms` 동안 리밸런스를 보류합니다.
  3. 컨슈머가 타임아웃 내에 동일 `group.instance.id`로 다시 `JoinGroup`하면 Coordinator가 **리밸런스 없이 기존 파티션 할당을 그대로 즉시 반환**합니다.

### 3.4 오프셋 커밋 전략 (`__consumer_offsets`)

컨슈머가 어디까지 읽었는지는 내부 컴팩트 토픽 `__consumer_offsets`(기본 50개 파티션)에 `(group.id, topic, partition) -> offset` 형태로 저장됩니다.

1. **`enable.auto.commit=true` (기본, At-Least-Once / 유실 주의):**
   - `auto.commit.interval.ms`(기본 5,000ms)가 지날 때마다 **다음 `poll()` 호출 시점**에 이전 `poll()`이 반환한 마지막 오프셋을 자동 커밋합니다.
   - *함정 1 (중복):* 메시지 500건 중 300건 처리 후 4초 만에 크래시 → 커밋 안 됨 → 재시작 시 0번부터 다시 소비(중복).
   - *함정 2 (유실):* `poll()` 결과를 내부 비동기 스레드풀 큐에 넘기고 바로 다음 `poll()`을 호출하면 큐에 쌓인 메시지가 실제 DB 저장되기도 전에 오프셋이 커밋되어 장애 시 메시지 영구 유실.
2. **수동 동기 커밋 (`commitSync()`):**
   - `enable.auto.commit=false` 설정 후 비즈니스 처리 완료 직후 호출. 브로커 응답을 기다리며 일시적 오류 시 자동 재시도하므로 **최고의 정확성**을 보장하지만 처리량이 다소 낮습니다.
3. **수동 비동기 커밋 + 종료 시 동기 커밋 (`commitAsync()` + `commitSync()`):**
   - 평상시 루프에서는 논블로킹 `commitAsync()`로 최고 처리량을 유지하되, **리밸런스 직전(`onPartitionsRevoked`)이나 종료(`finally`) 시에는 `commitSync()`**로 확실히 마무리합니다.
   - *(주의: `commitAsync()`는 재시도를 안 하므로 일시 실패 후 후속 더 큰 오프셋이 먼저 성공하면 리밸런스 시 옛 오프셋 덮어쓰기를 막기 위해 재시도를 함부로 구현하면 안 됩니다.)*

```java
try {
    while (running) {
        ConsumerRecords<String, String> records = consumer.poll(Duration.ofMillis(1000));
        for (ConsumerRecord<String, String> record : records) {
            processRecord(record);
        }
        consumer.commitAsync(); // 평상시 논블로킹 커밋
    }
} finally {
    try {
        consumer.commitSync(); // 종료 시 블로킹 최종 커밋 보장
    } finally {
        consumer.close();
    }
}
```

### 3.5 신규 그룹 시작 오프셋: `auto.offset.reset`

해당 `group.id`로 `__consumer_offsets`에 **기존 커밋된 오프셋이 전혀 없거나**, 보존 기간 만료로 커밋된 오프셋이 이미 삭제(`OffsetOutOfRange`)되었을 때 어디서부터 읽을지 결정합니다.
- **`latest` (기본값):** 컨슈머 시작 이후 새로 들어오는 메시지부터 소비 (기존 과거 데이터 무시).
- **`earliest`:** 해당 파티션의 가장 처음(존재하는 최소 오프셋)부터 모두 소비.
- **`none`:** 커밋된 오프셋이 없으면 즉시 `NoOffsetForPartitionException` 예외를 발생시켜 수동 개입 유도.

---

## 4. Consumer 폴링 · 격리 수준 · 에러 핸들링 및 DLQ

### 4.1 두 개의 생존 타이머: Heartbeat vs Poll Interval

CCDAK에서 가장 자주 출제되는 타임아웃 분리 개념입니다. Kafka 컨슈머 내부에는 **두 개의 독립된 스레드/메커니즘**이 동작합니다.

| 타이머 설정 | 담당 주체 | 기본값 | 목적 및 초과 시 결과 |
| :--- | :--- | :--- | :--- |
| **`session.timeout.ms`** & `heartbeat.interval.ms` | **백그라운드 Heartbeat 스레드** | `45,000ms` (45s) / `3,000ms` (3s) | 네트워크 단절·프로세스 OOM/Kill 감지. 이 시간 동안 하트비트가 안 오면 사망 판정 후 리밸런싱. (`heartbeat`는 보통 `session.timeout`의 1/3 이하로 설정) |
| **`max.poll.interval.ms`** & `max.poll.records` | **메인 애플리케이션 `poll()` 스레드** | `300,000ms` (5분) / `500`건 | **애플리케이션 처리 정체(Livelock/Slow Consumer) 감지.** 하트비트가 정상이어도 5분 내에 다음 `poll()`을 호출하지 않으면 그룹에서 자진 탈퇴(LeaveGroup) 후 리밸런싱 유발! |

> **실전 해결책:** 한 건 처리에 외부 API 호출 등으로 2초가 걸리는 컨슈머가 `max.poll.records=500`(기본값)을 그대로 쓰면, 1회 폴 처리에만 `500 × 2초 = 1,000초(16분)`가 걸려 `max.poll.interval.ms`(300초)를 초과하고 **끝없는 리밸런스 폭풍(Rebalance Storm)**에 빠집니다. 이 경우 `max.poll.records`를 `50` 이하로 줄이거나 비동기 워커 + `pause()/resume()`을 사용해야 합니다.

### 4.2 `isolation.level` (`read_uncommitted` vs `read_committed`)

Transactional Producer가 쓴 토픽에는 정상 메시지, 미커밋(진행 중) 메시지, Aborted 마커가 달린 메시지가 로그에 섞여 있을 수 있습니다.
- **`read_uncommitted` (기본값):** High Watermark(HW) 이하의 모든 레코드를 트랜잭션 완료/중단 여부와 무관하게 즉시 읽습니다.
- **`read_committed`:** 커밋된 트랜잭션 레코드와 일반 비트랜잭션 레코드만 반환합니다. 아직 열려 있는 트랜잭션이 있으면 그 뒤의 오프셋까지 읽지 못하도록 **LSO(Last Stable Offset)**까지만 소비를 전진시킵니다. (LSO = 아직 종료되지 않은 가장 오래된 오픈 트랜잭션의 첫 번째 오프셋)

### 4.3 Non-Blocking Retry Topics & Dead Letter Queue (DLQ)

메시지 소비 중 일시적인 DB 타임아웃이나 복구 불가능한 데이터 오류가 발생했을 때 어떻게 처리해야 할까요?

- **안티패턴 (Blocking Retry / Infinite Loop):** 예외가 났다고 오프셋 커밋을 안 하고 `seek()`로 되감거나 `Thread.sleep(60000)`을 반복하면:
  1. `max.poll.interval.ms` 초과로 리밸런스가 터져 장애가 다른 컨슈머로 전염됩니다.
  2. 단 1건의 불량 메시지(Poison Pill)가 뒤따르는 수만 건의 정상 메시지 처리를 막는 **Head-of-Line Blocking**이 발생합니다.
- **권장 패턴 1 (Non-Blocking Retry + DLQ):**
  - 일시 오류 시 메인 컨슈머는 실패 메시지를 `orders.retry-1m` → `orders.retry-5m` 토픽으로 발행하고 메인 토픽 오프셋은 즉시 커밋해 정상 트래픽을 계속 처리합니다.
  - 최대 재시도 횟수 초과 또는 역직렬화/비즈니스 검증 실패(영구 오류) 시 원본 키·값·파티션·오프셋·예외 스택트레이스를 헤더에 담아 **`orders.dlq`** 토픽으로 격리합니다.
  - *(주의: 동일 키의 엄격한 순서가 필수인 금융 원장 등에서는 Retry 토픽 분기가 순서를 바꿀 수 있으므로 Blocking Retry나 키 단위 보류 전략과 트레이드오프해야 합니다.)*

### 4.4 Backpressure 제어 (`pause/resume`) & Poison Pill 역직렬화 방어

1. **Backpressure (`consumer.pause()` / `consumer.resume()`):**
   - 다운스트림 DB 커넥션 풀이 고갈되었을 때 `poll()` 호출 자체를 멈춰버리면 `max.poll.interval.ms`가 만료되어 리밸런싱이 일어납니다.
   - 대신 `consumer.pause(partitions)`를 호출한 상태로 `poll(Duration.ofMillis(500))` 루프는 계속 돌립니다. `pause` 상태에서는 새 레코드를 가져오지 않고 빈 결과를 반환하면서도 내부 poll 타이머와 하트비트를 정상 유지해 **리밸런싱 없이 안전한 백프레셔 대기**가 가능합니다. 이후 부하가 해소되면 `consumer.resume(partitions)`를 호출합니다.
2. **Poison Pill (역직렬화 예외) 방어:**
   - 깨진 JSON이나 호환되지 않는 Avro 바이트가 토픽에 들어오면 `consumer.poll()` 내부에서 `RecordDeserializationException`이 발생합니다. 일반 `try-catch`로 `poll()`을 감싸도 오프셋이 전진하지 않아 영구 무한 루프에 빠집니다.
   - 해결책은 **`ErrorHandlingDeserializer`**(Spring Kafka 등)로 기본 역직렬화기를 감싸서 역직렬화 실패 시 예외를 던지지 않고 `null` 페이로드 + 에러 헤더 객체로 반환받아 컨슈머 코드가 해당 오프셋을 안전하게 DLQ로 보내고 다음 오프셋으로 넘어가게 하는 것입니다.

---

## 5. 실전 Producer/Consumer 패턴 & 워크로드별 프로파일 비교

### 5.1 리밸런스 안전 오프셋 커밋 (`ConsumerRebalanceListener`)

`CooperativeStickyAssignor` 또는 Eager 리밸런스가 발생해 내 컨슈머에서 파티션 소유권이 회수될 때, 아직 커밋하지 않고 처리 완료한 오프셋이 있다면 즉시 동기 커밋(`commitSync`)해야 중복 처리를 최소화할 수 있습니다. 또한 외부 DB에 오프셋을 저장해 멱등성을 직접 구현할 때는 `onPartitionsAssigned`에서 `consumer.seek()`로 저장된 위치부터 읽을 수 있습니다.

```java
consumer.subscribe(List.of("orders.events"), new ConsumerRebalanceListener() {
    @Override
    public void onPartitionsRevoked(Collection<TopicPartition> partitions) {
        // 회수 직전: 지금까지 처리 완료한 오프셋을 동기 커밋해 중복 방지
        if (!currentOffsets.isEmpty()) {
            consumer.commitSync(currentOffsets);
            currentOffsets.clear();
        }
    }

    @Override
    public void onPartitionsAssigned(Collection<TopicPartition> partitions) {
        // 외부 DB에 오프셋을 직접 관리하는 경우에만 seek() 호출
        for (TopicPartition tp : partitions) {
            long savedOffset = externalDb.getCommittedOffset(tp);
            if (savedOffset >= 0) {
                consumer.seek(tp, savedOffset);
            }
        }
    }
});
```

### 5.2 워크로드별 Producer/Consumer 튜닝 프로파일 3선

| 튜닝 파라미터 | 초저지연(Low Latency) | 고처리량(High Throughput) | 최고 내구성(Zero Data Loss / EOS) |
| :--- | :--- | :--- | :--- |
| **Producer `acks`** | `1` (또는 `all`) | `1` 또는 `all` | **`all` (`-1`) + `min.insync.replicas=2`** |
| **Producer `linger.ms`** | `0` ~ `2` ms | **`20` ~ `100` ms** | `5` ~ `10` ms |
| **Producer `batch.size`** | `16384` (16KB) | **`131072` ~ `524288` (128~512KB)** | `65536` (64KB) |
| **Producer `compression.type`** | `none` 또는 `lz4` | **`lz4` 또는 `zstd`** | `lz4` |
| **Producer 멱등성/트랜잭션** | `enable.idempotence=true` | `enable.idempotence=true` | **`transactional.id` + `enable.idempotence=true`** |
| **Consumer `fetch.min.bytes`** | `1` (기본, 즉시 응답) | **`65536` ~ `1048576`** (`fetch.max.wait.ms=500`) | `1` ~ `1024` |
| **Consumer `isolation.level`** | `read_uncommitted` | `read_uncommitted` | **`read_committed`** |
| **Consumer 오프셋 커밋** | `commitAsync()` | `commitAsync()` + 주기적 `commitSync()` | **트랜잭션 오프셋 커밋 또는 처리 후 `commitSync()`** |

> **시험 함정:** `fetch.min.bytes`를 1MB로 높이고 `fetch.max.wait.ms`를 500ms로 높이면 브로커에서 Consumer로 오는 네트워크 왕복 횟수가 줄어 처리량은 올라가지만, 트래픽이 한산할 때는 최대 500ms의 읽기 지연이 추가된다는 점을 구분해야 합니다.

---

## 6. Domain 2 핵심 자가 점검 요약

- **Producer 무유실/중복 방지:** `acks=all` + `min.insync.replicas=2` + `enable.idempotence=true` + `max.in.flight<=5`. 다중 파티션/오프셋 원자성은 **`transactional.id` + `sendOffsetsToTransaction()` + Consumer `isolation.level=read_committed`** (Zombie Fencing은 `initTransactions()` Epoch 상향으로 수행).
- **Producer 성능 & 타임아웃:** `batch.size` 도달 **OR** `linger.ms` 만료 시 발송. End-to-End 압축은 **`lz4`**(속도) 또는 **`zstd`**(압축률). Null-Key는 `StickyPartitioner`. 타임아웃 부등식 `delivery.timeout.ms >= linger.ms + request.timeout.ms` 준수.
- **Consumer 확장 & 리밸런싱:** 최대 병렬성 = 구독 토픽 파티션 수. 무중단 점진 리밸런스는 **`CooperativeStickyAssignor`**, 컨테이너 재시작 리밸런스 억제는 **`group.instance.id`**(Static Membership) + 충분한 `session.timeout.ms`.
- **Consumer 안전 소비:** `enable.auto.commit=false` + 루프 내 `commitAsync()` + `onPartitionsRevoked()`/`finally`의 `commitSync()` 조합. 긴 처리 시간 시 `max.poll.records` 축소 또는 `pause()/resume()`으로 `max.poll.interval.ms` 초과 방지.
- **에러 격리:** 역직렬화 Poison Pill은 `ErrorHandlingDeserializer` + Non-Blocking Retry/DLQ 토픽 격리로 Head-of-Line Blocking 해소.
