# Apache Kafka & Event Streaming (Confluent CCDAK) 종합 학습 가이드

**Apache Kafka & Event Streaming (Confluent Certified Developer for Apache Kafka · CCDAK)** 트랙은 단순한 메시지 큐 사용법을 넘어, **분산 이벤트 스트리밍 플랫폼의 내부 동작 원리, 무유실·중복 방지(EOS) 아키텍처, 데이터 파이프라인 통합(Kafka Connect · Schema Registry), 실시간 상태 기반 스트림 처리(Kafka Streams · ksqlDB), 그리고 엔터프라이즈 보안 및 운영 전략**을 실전 개발자와 아키텍트 관점에서 완벽히 마스터하기 위한 종합 교과서입니다.

> **핵심 포인트:** Confluent CCDAK 시험은 단순 문법 암기가 아니라 **"특정 장애·지연·순서·스키마 진화 시나리오에서 어떤 설정 조합과 아키텍처 패턴을 선택해야 데이터 유실, 중복, 리밸런스 폭풍 없이 SLA를 지킬 수 있는가"**를 묻는 실전 엔지니어링 시험입니다.

---

## 1. Confluent CCDAK 시험 개요 및 핵심 제원

CCDAK는 Apache Kafka 생태계 전반을 사용해 프로덕션 수준의 이벤트 기반 애플리케이션과 스트리밍 파이프라인을 설계·구현·최적화할 수 있는 개발자 역량을 검증합니다.

| 시험 항목 | 세부 내용 | 수험 전략 시사점 |
| :--- | :--- | :--- |
| **시험 명칭** | `CCDAK` (Confluent Certified Developer for Apache Kafka) | Apache Kafka + Confluent 플랫폼 핵심 개발자 인증 |
| **문항 수 및 유형** | **60문항** (다지선다 Multiple Choice / 복수선택 Multiple Response) | 코드 스니펫·설정 프로퍼티·아키텍처 트러블슈팅 중심 |
| **시험 시간** | **90분** (문항당 평균 1.5분) | 긴 시나리오 지문에서 `acks`, `min.insync`, `isolation.level` 등 키워드 속독 필수 |
| **합격 기준** | **70% 이상** (Pass/Fail, 보통 42문항 이상 정답) | 4대 도메인이 균등(25%씩) 출제되므로 편식 없는 전 영역 균형 학습 필요 |
| **주요 출제 기술 범위** | Kafka Core (KRaft/Replication), Producer/Consumer, Connect, Schema Registry, Kafka Streams, ksqlDB, Security | CLI 명령어, Java/Properties 설정명, 호환성 규칙, JMX 지표 정확히 숙지 |
| **언어 및 환경** | 영문 온라인 감독 시험 (Proctored Exam) | 영문 공식 용어(`ISR`, `LEO`, `HW`, `EOS`, `SMT`, `Tombstone`)와 한글 개념 연결 필수 |

> **시험 함정:** Kafka 기본값(Default)의 버전별 변화를 반드시 구분해야 합니다. 예를 들어 Kafka 3.0+부터 Producer는 `enable.idempotence=true`, `acks=all`, `retries=Integer.MAX_VALUE`가 기본값이지만, **브로커/토픽의 `min.insync.replicas`는 여전히 기본값이 `1`**입니다. 따라서 `acks=all`만 믿고 `min.insync.replicas=2`를 확인하지 않으면 브로커 1대 장애 시 데이터 유실 함정에 빠집니다.

---

## 2. 전통적 메시지 큐(MQ) vs Apache Kafka 패러다임 전환

기존 엔터프라이즈 메시징(RabbitMQ, ActiveMQ, JMS) 경험이 있는 개발자가 Kafka에서 가장 자주 범하는 실수는 **휘발성 큐(Queue)의 멘탈 모델을 불변 분산 로그(Immutable Distributed Log)에 그대로 적용하는 것**입니다.

| 비교 차원 | 전통적 메시지 브로커 (RabbitMQ / SQS) | Apache Kafka (분산 이벤트 스트리밍 로그) |
| :--- | :--- | :--- |
| **데이터 모델** | 소비 후 삭제(Destructive Read)되는 가변 큐 | **Append-Only 불변 커밋 로그** (소비해도 지정 기간 보존) |
| **메시지 전달 모델** | 브로커가 소비자에게 Push (Smart Broker / Dumb Consumer) | **Consumer가 오프셋 지정 Pull** (Dumb Broker / Smart Consumer) |
| **다수 소비자 팬아웃** | Exchange/Fanout으로 큐 복제 필요 (디스크 중복 증가) | **단일 토픽·파티션을 서로 다른 `group.id`가 독립 소비** (Zero-Copy 공유) |
| **리플레이(Replay)** | 소비(Ack) 완료된 메시지는 재처리 불가 | **오프셋 리셋(`--to-earliest`, `--to-datetime`)으로 과거 이력 자유 재처리** |
| **순서 보장 단위** | 단일 큐 기준 (멀티 컨슈머 경쟁 시 순서 붕괴) | **파티션(Partition) 단위 엄격한 순서 보장** (동일 Key 해시 라우팅) |
| **저장 및 I/O 최적화** | 메모리 큐 우선, 디스크 스필 시 성능 급락 | **순차 디스크 I/O + OS Page Cache + `sendfile` Zero-Copy** (테라바이트 적재도 일정 성능) |
| **상태 저장 및 조인** | 외부 DB/캐시 별도 필요 | **Log Compaction + Kafka Streams(RocksDB) + ksqlDB** 내장 |

---

## 3. 4대 핵심 도메인 비중 및 통합 아키텍처 프레임워크

본 학습 포털은 Confluent CCDAK 실전 출제 영역을 **각 25%(CBT 500문항씩, 총 2,000문항)**의 4대 도메인으로 체계화했습니다.

| 도메인 | 영문 명칭 | 비중 | CBT 문항 | 핵심 학습 주제 및 주요 설정/API |
| :--- | :--- | :---: | :---: | :--- |
| **Domain 1** | Kafka Architecture, KRaft & Storage | **25%** | 500문항 | KRaft 쿼럼(`__cluster_metadata`), Combined vs Isolated, Partition/Segment(`.log/.index/.timeindex`), Zero-Copy, ISR, `min.insync.replicas`, HW/LEO/Leader Epoch, Log Compaction, Tiered Storage |
| **Domain 2** | Producers, Consumers & Delivery Guarantees | **25%** | 500문항 | `acks=0/1/all`, `enable.idempotence`, `max.in.flight<=5`, Transactions(`transactional.id`), `batch.size`/`linger.ms`, 압축(`lz4/zstd`), `CooperativeStickyAssignor`, Static Membership, `CommitSync/Async`, `max.poll.interval.ms`, `read_committed`, Non-Blocking Retry & DLQ |
| **Domain 3** | Kafka Connect & Schema Registry | **25%** | 500문항 | Standalone vs Distributed(`config/offsets/status`), `tasks.max`, Source vs Sink 오프셋, Debezium CDC(WAL/Binlog), Transactional Outbox, SMT, Connect DLQ, Wire Format(`0x00 + 4B ID`), Avro/Protobuf/JSON Schema, Subject Naming Strategy, `BACKWARD/FORWARD/FULL` 호환성 |
| **Domain 4** | Kafka Streams, ksqlDB, Security & Operations | **25%** | 500문항 | `KStream`/`KTable`/`GlobalKTable`, Co-Partitioning, `exactly_once_v2`, RocksDB & Standby Replicas, Tumbling/Hopping/Sliding/Session Window, Event Time & Grace, `suppress()`, ksqlDB Push/Pull Query, TLS/mTLS, SASL(PLAIN/SCRAM/OAUTH/GSSAPI), ACLs, MirrorMaker 2, Lag & JMX(`URP=0`) |

### Apache Kafka & Ecosystem 통합 아키텍처 다이어그램

아래 두 아키텍처 다이어그램은 Kafka 코어 저장소·클라이언트 계층(D1~D2)과 통합·스트림 처리·보안·운영 계층(D3~D4)의 데이터 흐름을 한눈에 조망합니다.

![Kafka KRaft, Storage & Producer/Consumer 아키텍처](./images/01_kafka_kraft_producer_consumer.svg)

![Kafka Connect, Schema Registry, Streams & Security 아키텍처](./images/02_kafka_connect_streams_security.svg)

---

## 4. 실전 4주 집중 학습 로드맵 (W1 ~ W4)

실무 경험이 있는 백엔드/데이터 엔지니어가 4주 안에 CCDAK 합격 수준(70% 이상, 모의고사 85%+ 목표)에 도달하기 위한 단계별 계획입니다.

| 주차 | 학습 목표 | 핵심 학습 범위 | 실습 및 점검 과제 |
| :--- | :--- | :--- | :--- |
| **Week 1** | **코어 저장소 & 복제 메커니즘 (D1)** | • KRaft vs ZooKeeper 구조 및 쿼럼 정족수 `(N/2)+1`<br>• Partition, Segment(`.log/.index/.timeindex`), Active Segment 규칙<br>• Replication, ISR, `min.insync.replicas`, HW/LEO, Unclean Leader Election<br>• Log Compaction(Tombstone) 및 Tiered Storage | • [Domain 1](./domain1.md) 정독 및 브로커/토픽 CLI 실습<br>• RF=3, min.isr=2, 브로커 N대 장애 시나리오 가용성 표 암기<br>• CBT Domain 1 100문항 이상 풀이 |
| **Week 2** | **클라이언트 전달 보장 & 튜닝 (D2)** | • `acks`, `enable.idempotence`, `max.in.flight<=5`, Transactions(EOS)<br>• `batch.size`/`linger.ms`, `StickyPartitioner`, `lz4`/`zstd` 압축<br>• Consumer Group, `CooperativeStickyAssignor`, Static Membership<br>• `CommitSync/Async`, `max.poll.interval.ms`, `read_committed`, DLQ | • [Domain 2](./domain2.md) 정독 및 Producer/Consumer 타임아웃 수식 정리<br>• Eager vs Cooperative 리밸런싱 및 Auto Commit 유실 시나리오 분석<br>• CBT Domain 2 100문항 이상 풀이 |
| **Week 3** | **Connect · Schema Registry · Streams (D3, D4)** | • Connect Distributed 3대 내부 토픽, `tasks.max`, Debezium Outbox, SMT<br>• Schema Registry 5바이트 와이어 헤더, Subject 전략, 7가지 호환성 모드<br>• `KStream`/`KTable`/`GlobalKTable`, Co-Partitioning, RocksDB, 4대 Window<br>• ksqlDB Push/Pull Query, TLS/mTLS, SASL, ACL, MM2, JMX | • [Domain 3](./domain3.md) 및 [Domain 4](./domain4.md) 정독<br>• Avro 스키마 변경별 BACKWARD/FORWARD/FULL 통과 여부 훈련<br>• CBT Domain 3·4 각 100문항 이상 풀이 |
| **Week 4** | **실전 모의고사 & 함정 완전 소거** | • 60문항 / 90분 실전 CBT 타임어택 반복<br>• [대백과 용어사전](./glossary.md) 90+ 핵심 용어 전체 회독<br>• 오답 패턴별 약점 보완 (설정명 철자, 기본값 착각, 경계 조건) | • 실전 모의고사 3회 연속 85% 이상 달성<br>• 시험 전날 아래 Top 10 함정 체크리스트 최종 점검 |

---

## 5. CCDAK 실전 시험 Top 10 함정 체크리스트

실제 시험 문제에서 수험생들이 가장 빈번하게 틀리는 10가지 함정 패턴입니다. 보기 선택 전 반드시 아래 기준을 대조해 보세요.

1. **[ ] `acks=all` 단독 무용지물 함정:** Producer에 `acks=all`만 설정했다고 무유실이 보장되는가? 아니다. 토픽/브로커의 `min.insync.replicas`가 기본값 `1`이면 리더 혼자만 살아있을 때도 성공 응답을 반환한다. 반드시 **`acks=all` + `min.insync.replicas=2` + `replication.factor=3`** 세트가 갖춰져야 한다.
2. **[ ] `min.insync.replicas == replication.factor` 함정:** RF=3일 때 더 안전하려고 `min.insync.replicas=3`으로 설정하면 어떻게 되는가? 브로커 1대만 패치 재시작해도 ISR이 2개가 되어 모든 `acks=all` 쓰기가 `NotEnoughReplicasException`으로 중단된다. 항상 `min.insync.replicas < replication.factor`(보통 `RF-1`)여야 한다.
3. **[ ] 파티션 수 증가와 키 순서 함정:** 키 기반 순서를 쓰는 토픽의 처리량이 부족해 운영 중 파티션 수를 6개에서 12개로 늘리면 기존 키 메시지는 안전할까? 아니다. `murmur2(key) % 12` 결과가 바뀌어 기존 키의 새 메시지가 다른 파티션으로 라우팅되며 과거 메시지와 순서가 섞인다. 또한 **파티션 수는 늘릴 수는 있어도 줄일 수는 없다.**
4. **[ ] `retention.bytes` 단위 함정:** 토픽에 `retention.bytes=10GB`를 주고 파티션 10개를 만들면 전체 토픽 최대 디스크는 10GB인가? 아니다. `retention.bytes`와 `retention.ms`는 **파티션당(Per-Partition)** 기준이므로 복제 팩터(RF=3)까지 곱하면 `10GB × 10 × 3 = 300GB`를 차지한다.
5. **[ ] Consumer `enable.auto.commit=true` 유실 함정:** 자동 커밋은 정확히 `auto.commit.interval.ms`(5초)마다 백그라운드 스레드가 커밋하는가? 아니다. 다음 `poll()` 호출 시 경과 시간이 5초를 넘겼을 때 이전 배치의 마지막 오프셋을 커밋한다. 처리 중 크래시 시 중복(At-Least-Once)이 발생하고, 별도 워커 스레드에 넘겼다면 처리 완료 전에 커밋되어 메시지 유실이 발생한다.
6. **[ ] `max.poll.interval.ms` vs `session.timeout.ms` 혼동 함정:** 컨슈머의 `poll()` 처리 루프가 오래 걸릴 때 `heartbeat` 스레드가 살아있으면 리밸런스가 일어나지 않는가? 일어난다! `max.poll.interval.ms`(기본 5분) 내에 다음 `poll()`을 부르지 못하면 Coordinator가 해당 컨슈머를 정체 상태로 간주하고 그룹에서 추방(Rebalance)한다.
7. **[ ] Connect Source vs Sink 오프셋 위치 함정:** Sink Connector가 데이터를 중복 적재해 오프셋을 되돌려야 할 때 `offset.storage.topic`을 수정하는가? 아니다. Source Connector 오프셋은 `offset.storage.topic`에 저장되지만, **Sink Connector는 일반 Consumer Group이므로 `__consumer_offsets`에 오프셋이 저장**된다.
8. **[ ] Schema Registry `BACKWARD` vs `FORWARD` 배포 순서 함정:** 기본값인 `BACKWARD` 호환성 모드에서 필드를 추가(기본값 포함)한 뒤 Producer부터 먼저 업그레이드하면 되는가? 위험하다. `BACKWARD`는 **새 Consumer가 옛 데이터를 읽는 것**을 보장하므로 **Consumer를 먼저 업그레이드**해야 한다. Producer를 먼저 올리려면 `FORWARD` 또는 `FULL`이어야 한다.
9. **[ ] Kafka Streams `KTable` vs `GlobalKTable` 조인 함정:** `order_id`가 키인 KStream과 `product_id`가 키인 참조 데이터를 조인하려 할 때 일반 `KTable`을 쓰면 되는가? 안 된다. 일반 `KTable` 조인은 양쪽이 동일한 키와 동일한 파티션 수(Co-Partitioning)를 가져야 하므로, 외래 키(Foreign-Key) 브로드캐스트 조인에는 **`GlobalKTable` + `KeyValueMapper`**를 사용하거나 KTable Foreign-Key Join(KTable-KTable)을 써야 한다.
10. **[ ] Consumer ACL 누락 함정:** 특정 토픽 데이터를 읽기 위해 Principal에게 해당 `Topic`의 `READ` ACL만 부여했는데 `TopicAuthorizationException` 또는 `GroupAuthorizationException`이 나는 이유는 무엇인가? Consumer Group을 사용하는 모든 컨슈머는 `Topic` `READ` 권한과 함께 **`Group` 리소스에 대한 `READ` 권한**이 반드시 필요하다.

---

## 6. 핵심 CLI 및 클라이언트 설정 치트시트

시험과 실무에서 즉각 참조할 수 있는 핵심 CLI 명령어와 프로덕션 표준 설정 요약입니다.

```bash
# 1. KRaft 토픽 생성 (파티션 6, RF 3, min.insync.replicas 2, 컴팩션 예시)
kafka-topics.sh --bootstrap-server broker1:9092,broker2:9092 \
  --create --topic orders.events \
  --partitions 6 --replication-factor 3 \
  --config min.insync.replicas=2 \
  --config cleanup.policy=delete \
  --config retention.ms=604800000

# 2. Consumer Group Lag 및 할당 파티션 실시간 조회
kafka-consumer-groups.sh --bootstrap-server broker1:9092 \
  --describe --group order-fulfillment-service

# 3. Consumer Group 오프셋 리셋 (반드시 그룹 내 모든 컨슈머 중지 후 실행)
kafka-consumer-groups.sh --bootstrap-server broker1:9092 \
  --group order-fulfillment-service --topic orders.events \
  --reset-offsets --to-datetime 2026-12-01T00:00:00.000 --execute
```

```properties
# 프로덕션 무유실 + 고처리량 Producer 표준 설정
acks=all
enable.idempotence=true
max.in.flight.requests.per.connection=5
retries=2147483647
delivery.timeout.ms=120000
linger.ms=10
batch.size=65536
compression.type=lz4

# 프로덕션 안정형 Consumer 표준 설정
enable.auto.commit=false
auto.offset.reset=earliest
partition.assignment.strategy=org.apache.kafka.clients.consumer.CooperativeStickyAssignor
isolation.level=read_committed
max.poll.interval.ms=300000
max.poll.records=250
```

이제 각 도메인 문서([Domain 1](./domain1.md), [Domain 2](./domain2.md), [Domain 3](./domain3.md), [Domain 4](./domain4.md))와 [대백과 용어사전](./glossary.md)을 순서대로 학습하며 실전 CBT 2,000문항을 정복해 보세요!
