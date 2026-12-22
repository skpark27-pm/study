# Domain 3: Kafka Connect · Schema Registry (25%)

**Domain 3 (25%)**은 별도의 보일러플레이트 애플리케이션 코드 없이 Kafka와 외부 시스템(RDBMS, S3, Elasticsearch, Snowflake 등)을 안정적으로 연동하는 **Kafka Connect 프레임워크(Worker 모드, Connector/Task 병렬성, Debezium Log-Based CDC, Outbox 패턴, SMT, Connect DLQ)**와, 분산 팀 간 데이터 계약(Data Contract) 및 스키마 진화를 강제하는 **Schema Registry(5바이트 와이어 포맷, Avro/Protobuf/JSON Schema 비교, Subject Naming Strategy, 7가지 호환성 모드)**를 다룹니다.

> **핵심 포인트:** 실무에서 Kafka 파이프라인 장애의 상당수는 "커넥터 오프셋 위치 혼동", "SMT와 Kafka Streams 역할 혼동", "JSON Converter `schemas.enable` 불일치", 그리고 "`BACKWARD` vs `FORWARD` 스키마 호환성 배포 순서 오류"에서 발생합니다.

---

## 1. Kafka Connect 아키텍처 · Worker 모드 · Task 병렬성

### 1.1 Standalone Mode vs Distributed Mode

Kafka Connect는 Source(외부→Kafka) 및 Sink(Kafka→외부) 데이터 통합을 선언적 JSON 설정과 플러그인으로 실행하는 분산 프레임워크입니다. 실행 모드는 크게 두 가지입니다.

| 비교 항목 | Standalone Mode | Distributed Mode (프로덕션 표준) |
| :--- | :--- | :--- |
| **실행 형태** | 단일 Worker 프로세스 (`connect-standalone.sh`) | 동일 `group.id`를 공유하는 다수 Worker 클러스터 (`connect-distributed.sh`) |
| **설정·오프셋·상태 저장** | 로컬 디스크 파일 (`offset.storage.file.filename`) | **Kafka 내부 3대 컴팩트 토픽**에 분산 저장 |
| **고가용성 및 리밸런싱** | 노드 장애 시 수동 재시작 전까지 중단 (SPOF) | Worker 장애/추가 시 다른 Worker로 Task 자동 재분배 |
| **관리 방식** | 로컬 `.properties` 파일 수정 후 재시작 | **REST API (포트 `8083`)**로 무중단 동적 등록·수정·재시작 |
| **적합한 용도** | 로컬 개발, 단일 서버 로그 파일 수집 테스트 | **모든 프로덕션 엔터프라이즈 파이프라인** |

#### Distributed Mode 필수 3대 내부 토픽 (시험 단골)

Distributed Worker 설정(`connect-distributed.properties`)에는 반드시 아래 3가지 내부 토픽을 지정해야 하며, 세 토픽 모두 **`cleanup.policy=compact`**로 생성되어야 영구 보존됩니다.

| 설정 키 | 기본 권장 토픽명 | 권장 파티션 수 | 저장 내용 |
| :--- | :--- | :---: | :--- |
| `config.storage.topic` | `connect-configs` | **반드시 `1`개!** | 커넥터 및 Task의 JSON 설정 (전역 순서 보장 필수) |
| `offset.storage.topic` | `connect-offsets` | 25개 (RF=3) | **Source Connector**의 외부 시스템 오프셋(LSN, 파일 위치 등) |
| `status.storage.topic` | `connect-status` | 5개 (RF=3) | 커넥터 및 각 Task의 상태(`RUNNING`, `PAUSED`, `FAILED`) |

> **시험 함정:** "Kafka Connect Distributed 모드에서 `config.storage.topic`의 처리량을 높이기 위해 파티션을 10개로 생성했다"는 보기는 무조건 오답입니다. 설정 변경 순서의 일관성을 위해 **`config.storage.topic`은 반드시 파티션 1개(`partitions=1`)**여야 하며, 파티션이 여러 개면 Worker 기동 자체가 실패합니다.

### 1.2 Connector vs Task 분리 및 `tasks.max` 병렬 실행

Kafka Connect 내부 실행 단위는 **Connector**와 **Task** 두 계층으로 나뉩니다.
- **Connector (논리적 조정자):** 외부 시스템과 연결해 테이블 목록·파티션 목록을 파악하고, 전체 작업을 몇 개의 독립 조각으로 나눌지 결정해 Task 설정(Config)을 생성합니다. 실제 데이터 레코드를 복사하지는 않습니다.
- **Task (물리적 실행자):** Connector가 할당한 설정을 받아 실제 Source에서 읽어 Kafka Producer로 쓰거나, Kafka Consumer로 읽어 Sink에 적재하는 **Stateless 워커 스레드**입니다. Worker 클러스터의 여러 노드에 분산 배치됩니다.

**병렬성 상한 (`tasks.max`) 제약 조건:**
- **Sink Connector:** 내부적으로 Kafka Consumer Group을 사용하므로 실제 실행되는 Task 수는 **`min(tasks.max, 구독 토픽의 총 파티션 수)`**를 초과할 수 없습니다. 파티션이 4개인 토픽에 `tasks.max=8`을 주어도 4개 Task만 파티션을 할당받고 나머지 4개는 유휴 상태가 됩니다.
- **Source Connector:** 외부 소스 분할 단위(예: JDBC Source의 테이블 수, S3 프리픽스)에 따라 결정됩니다. 특히 **Debezium MySQL / PostgreSQL CDC Source Connector**는 데이터베이스 전체의 단일 트랜잭션 로그(Binlog / WAL) 순서를 유지해야 하므로 **`tasks.max`를 2 이상으로 설정해도 항상 1개의 Task만 동작**합니다(DB 인스턴스당 1 Task).

### 1.3 Source Connector vs Sink Connector 오프셋 저장 위치

장애 복구나 데이터 재처리(Replay) 시 커넥터 오프셋을 되돌려야 할 때 Source와 Sink의 동작 방식은 완전히 다릅니다.

- **Source Connector:** Kafka 외부 시스템(DB, FTP, REST API)에서 읽어오므로 표준 Kafka 오프셋 개념이 없습니다. 따라서 커넥터가 직접 정의한 키-값(예: MySQL Binlog 파일명과 포지션, PostgreSQL LSN, JDBC `incrementing` ID)을 Connect 내부의 **`offset.storage.topic`**에 저장합니다.
- **Sink Connector:** Kafka 토픽에서 읽어 외부 시스템에 쓰는 역할이므로 본질적으로 **Kafka Consumer Group(`connect-<connector-name>`)**입니다. 따라서 오프셋은 `offset.storage.topic`이 아니라 **Kafka 브로커의 표준 `__consumer_offsets` 토픽**에 커밋됩니다! (Kafka 3.6+ KIP-875에서는 Connect REST API `PATCH/DELETE /connectors/{name}/offsets`로 Source·Sink 모두 통합 오프셋 수정이 가능해졌으나, 내부 저장소 분리 원리는 CCDAK 핵심 출제 포인트입니다.)

### 1.4 Connect REST API · Converter (`schemas.enable`) & Error Tolerance

Kafka Connect는 포트 `8083` REST API로 제어합니다.

```bash
# 1. 실행 중인 커넥터 목록 조회
curl -s http://connect:8083/connectors

# 2. 커넥터 생성 또는 설정 업데이트 (Idempotent Upsert)
curl -X PUT http://connect:8083/connectors/pg-orders-cdc/config \
  -H "Content-Type: application/json" \
  -d '{
    "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
    "tasks.max": "1",
    "database.hostname": "pg-prod.internal",
    "topic.prefix": "prod",
    "table.include.list": "public.orders,public.outbox"
  }'

# 3. 커넥터 상태 조회 및 특정 Task 재시작
curl -s http://connect:8083/connectors/pg-orders-cdc/status
curl -X POST http://connect:8083/connectors/pg-orders-cdc/tasks/0/restart
```

**Converter vs Serializer 구분 & `schemas.enable` 함정:**
- 일반 Java 애플리케이션은 `Serializer/Deserializer`를 쓰지만, Kafka Connect는 외부 시스템 포맷과 무관하게 내부 표준 데이터 객체인 `ConnectRecord(Schema + Struct)`를 바이트로 바꾸기 위해 **`Converter`**(`AvroConverter`, `ProtobufConverter`, `JsonConverter`, `StringConverter`)를 사용합니다.
- **실무/시험 최다 에러:** `org.apache.kafka.connect.json.JsonConverter`의 기본값은 **`value.converter.schemas.enable=true`**입니다. 이는 JSON 페이로드 안에 `{"schema": {...}, "payload": {...}}` 구조를 기대합니다. 만약 일반 마이크로서비스 Producer가 스키마 래퍼 없이 순수 JSON(`{"orderId": 123}`)을 토픽에 썼는데 Sink Connector에서 `schemas.enable=false`를 설정하지 않으면 `JsonSchemaException` 또는 `DataException`이 발생하며 Task가 즉시 죽습니다.

---

## 2. Debezium CDC · Outbox 패턴 · Single Message Transforms (SMT)

### 2.1 Log-Based CDC (Debezium) vs Polling JDBC Source

RDBMS 데이터를 Kafka로 실시간 동기화할 때 두 가지 방식이 있습니다.

| 비교 항목 | Polling 기반 (JDBC Source Connector) | Log-Based CDC (Debezium) |
| :--- | :--- | :--- |
| **동작 원리** | 주기적으로 `SELECT ... WHERE updated_at > ?` 쿼리 실행 | DB 트랜잭션 로그(PostgreSQL WAL, MySQL Binlog, Oracle LogMiner) 실시간 테일링 |
| **운영 DB 부하** | 높음 (폴링 주기가 짧을수록 인덱스 스캔/CPU 부하 증가) | **매우 낮음** (이미 기록되는 순차 로그 파일만 비침습적 읽기) |
| **`DELETE` 이벤트 감지** | **불가능** (물리 삭제된 행은 `SELECT` 결과에 나타나지 않음) | **완벽 감지** (`op: "d"` + `before` 스냅샷 + Tombstone 발행) |
| **중간 상태 변경 누락** | 폴링 주기 사이에 2번 UPDATE되면 마지막 값만 캡처 | **모든 트랜잭션 커밋 순서대로 누락 없이 캡처** |
| **트랜잭션 경계/전후 비교** | 불가 (`after` 상태만 조회) | **`before` / `after` 페이로드 및 트랜잭션 메타데이터 제공** |
| **제약 및 준비사항** | `updated_at` 또는 단조 증가 `id` 컬럼 필수 | DB 복제 슬롯(`wal_level=logical`) 활성화, 장기 오프라인 시 WAL 디스크 누적 관리 필요 |

> **핵심 포인트:** 물리적 삭제(`DELETE`)를 다운스트림 검색 엔진(Elasticsearch)이나 데이터 웨어하우스에 반영해야 하거나, 운영 DB에 부하를 주지 않고 밀리초 지연으로 변경 이력을 캡처해야 하는 시나리오에서는 무조건 **Debezium Log-Based CDC**가 정답입니다.

### 2.2 Transactional Outbox Pattern + Debezium Event Router

마이크로서비스에서 주문 생성 시 **"주문 테이블에 INSERT하고 Kafka에 `OrderCreated` 이벤트를 발행"**해야 합니다. 만약 애플리케이션 코드에서 DB 커밋 직후 `kafkaProducer.send()`를 호출하는 **Dual-Write(이중 쓰기)**를 구현하면 어떻게 될까요?
- DB 커밋 성공 후 Kafka 발행 직전에 서버가 죽거나 네트워크가 끊기면 **DB에는 주문이 있는데 이벤트는 영구 유실**됩니다.
- 반대로 Kafka 먼저 보내고 DB 커밋이 실패하면 존재하지 않는 주문의 유령 이벤트가 전파됩니다.
- 분산 트랜잭션(XA / 2PC)은 성능이 느리고 Kafka가 지원하지도 않습니다.

**해결책: Transactional Outbox Pattern**
1. 애플리케이션은 비즈니스 테이블(`orders`) 변경과 이벤트 기록 테이블(`outbox`) INSERT를 **단일 로컬 ACID DB 트랜잭션**으로 묶어 커밋합니다. (원자성 100% 보장)
2. **Debezium**이 `outbox` 테이블의 WAL/Binlog를 읽어 이벤트를 Kafka로 발행합니다.
3. Debezium의 **`EventRouter` SMT (`io.debezium.transforms.outbox.EventRouter`)**를 붙이면, Outbox 행의 메타데이터(`aggregatetype`, `aggregateid`, `payload`)를 추출해 원래 원하는 비즈니스 토픽명(`orders.events`)과 파티션 키(`order_id`)로 깔끔하게 라우팅합니다.
4. *(주의: Debezium은 At-Least-Once로 동작하므로 컨슈머는 `event_id` 기준 멱등 처리를 구현해야 합니다.)*

### 2.3 Single Message Transforms (SMT)

SMT는 메시지가 Source Connector를 떠나 Kafka로 들어가기 전, 또는 Kafka를 떠나 Sink Connector로 들어가기 직전에 **개별 레코드 단위로 가볍게 변형하는 플러그인 체인**입니다.

| 대표 SMT 클래스 | 주요 기능 및 활용 예시 |
| :--- | :--- |
| **`MaskField$Value`** | 주민번호·카드번호 등 PII 필드를 `****` 또는 기본값으로 마스킹 |
| **`ReplaceField$Value`** | 특정 민감 컬럼 제거(`exclude`), 컬럼명 변경(`renames`), 허용 목록 필터(`include`) |
| **`ExtractField$Key` / `$Value`** | 중첩 Struct에서 특정 단일 필드만 꺼내 Key 또는 Value로 승격 |
| **`InsertField$Value`** | 레코드에 정적 환경 태그, Kafka 오프셋, 타임스탬프 메타데이터 삽입 |
| **`TimestampRouter`** | 레코드 타임스탬프 기준으로 목적지 토픽/인덱스명 동적 변경 (예: `logs-2026-12-22`) |
| **`ExtractNewRecordState` (Debezium)** | Debezium의 복잡한 `before/after/source` 엔벨로프를 평탄화해 최신 `after` 상태만 전달 (`DELETE` 시 Tombstone 처리 옵션 포함) |

> **시험 함정 (SMT vs Kafka Streams):** "Source DB에서 읽은 `orders` 이벤트와 별도 `customers` 토픽의 고객 등급을 조인하거나, 5분 단위 매출 합계를 구해 Elasticsearch로 적재하려면 어떤 도구를 쓰는가?"
> - 정답은 **Kafka Streams (또는 ksqlDB)**로 먼저 조인/집계 토픽을 만든 뒤 Sink Connector로 보내는 것입니다.
> - **SMT는 1-to-1 무상태(Stateless) 변환만 가능**하며 다중 메시지 집계(Aggregation), 다른 토픽 조회/조인(Join), 상태 유지는 절대 할 수 없습니다!

### 2.4 Connect Error Tolerance & Dead Letter Queue (DLQ)

Sink 파이프라인에서 단 1건의 잘못된 스키마/타입 변환 에러(예: 문자열이 정수 컬럼에 들어옴) 때문에 전체 Sink Task가 `FAILED`로 정지하는 것을 막으려면 에러 격리 설정을 구성해야 합니다.

```properties
# Kafka Connect Sink DLQ 표준 설정
errors.tolerance=all
errors.deadletterqueue.topic.name=sink-postgres-dlq
errors.deadletterqueue.topic.replication.factor=3
errors.deadletterqueue.context.headers.enable=true
errors.log.enable=true
errors.log.include.messages=true
```

- **`errors.tolerance=none` (기본값):** 1건이라도 변환/직렬화 오류 시 Task 즉시 중단(Fail-Fast).
- **`errors.tolerance=all`:** 오류 레코드를 건너뛰고 Task 유지. **반드시 `errors.deadletterqueue.topic.name`을 함께 지정**해야 오류가 조용히 증발하지 않고 DLQ 토픽에 보존됩니다.
- **`context.headers.enable=true`:** DLQ 메시지의 Kafka Header에 `__connect.errors.topic`, `__connect.errors.partition`, `__connect.errors.offset`, `__connect.errors.exception.message`를 자동 첨부해 사후 디버깅을 가능하게 합니다.

---

## 3. Schema Registry 아키텍처 · 직렬화 포맷 비교

### 3.1 Schema Registry의 필요성과 5바이트 와이어 포맷 (Wire Format)

Kafka 브로커는 메시지 Key와 Value를 오직 불변 바이트 배열(`byte[]`)로만 취급할 뿐 내부 스키마를 검사하지 않습니다(기본값). 만약 Producer 팀이 사전 통보 없이 `amount` 필드를 `int`에서 `string`으로 바꾸거나 필수 필드를 삭제하면, 다운스트림 수십 개 Consumer와 Sink Connector가 일제히 역직렬화 예외로 붕괴합니다.

**Confluent Schema Registry**는 토픽 외부에서 스키마를 중앙 버전 관리하고 호환성 규칙을 강제하는 독립 REST 서비스입니다.

**네트워크 효율의 비밀 — 5바이트 와이어 포맷:**
Producer가 매 메시지마다 1KB짜리 Avro JSON 스키마 문자열을 함께 전송하면 대역폭이 낭비됩니다. 대신 Schema Registry 연동 직렬화기(`KafkaAvroSerializer`)는 다음 5바이트 헤더만 페이로드 앞에 붙입니다.

```text
+---------------+---------------------------+------------------------------------+
| Magic Byte    | 4-byte Schema ID (BigEnd) | Serialized Binary Payload          |
| 1 byte (0x00) | e.g., 0x00 0x00 0x00 0x2A | (Avro / Protobuf / JSON Bytes)     |
+---------------+---------------------------+------------------------------------+
```

1. **Producer:** 로컬 캐시(없으면 Schema Registry `POST /subjects/{subject}/versions`)에서 스키마를 등록/조회해 정수 `Schema ID`(예: `42`)를 얻은 뒤 `[0x00][42][바이너리 데이터]`를 발행합니다.
2. **Consumer:** 메시지 앞 5바이트에서 `Schema ID = 42`를 읽고 로컬 캐시(없으면 `GET /schemas/ids/42`)에서 Writer 스키마를 가져와 자신의 Reader 스키마와 매핑하여 역직렬화합니다.

> **시험 함정:** 토픽을 `KafkaAvroDeserializer`로 읽는데 **`SerializationException: Unknown magic byte!`** 에러가 발생했습니다. 원인은 무엇인가요? 해당 토픽에 Schema Registry 직렬화기를 거치지 않은 순수 문자열(`StringSerializer`), 일반 JSON, 또는 손상된 바이트가 섞여 들어와 첫 번째 바이트가 `0x00`이 아니기 때문입니다!

### 3.2 직렬화 3대 포맷 비교: Avro vs Protobuf vs JSON Schema

Schema Registry는 **Apache Avro**, **Protocol Buffers (Protobuf)**, **JSON Schema** 세 가지 포맷을 공식 지원합니다.

| 비교 차원 | Apache Avro | Protocol Buffers (Protobuf) | JSON Schema |
| :--- | :--- | :--- | :--- |
| **전송 형태** | 초경량 바이너리 (필드명/태그 없음) | 경량 바이너리 (**필드 번호 Tag `= 1, 2` 포함**) | 텍스트(UTF-8 JSON, 필드명 매번 반복) |
| **페이로드 크기** | **가장 작음** (스키마 없이는 해석 불가) | 매우 작음 | 큼 (압축 전 대역폭 소비 큼) |
| **필드 매핑 기준** | **필드 이름(Name)** 기반 (이름 변경 시 `aliases` 필요) | **필드 번호(Tag Number)** 기반 (필드명 변경 자유, 번호 재사용 금지) | 필드 이름 기반 |
| **생태계 및 장점** | Kafka Connect / Spark / Hadoop / Confluent 최강 호환 | gRPC, Go/Rust/Python 등 다중 언어 코드 생성(`protoc`) 최고 | 사람 가독성, 디버깅 용이, 기존 REST 웹 API 호환 |
| **주요 주의점** | 스키마 진화 시 모든 새 필드에 `default` 지정 습관 필수 | `required` 개념 제거(proto3), oneof/enum 진화 규칙 주의 | 호환성 모델이 Avro보다 느슨하거나 복잡할 수 있음 |

**Avro 스키마 예시 (`orders-value.avsc`):**
```json
{
  "type": "record",
  "name": "OrderCreated",
  "namespace": "com.example.events",
  "fields": [
    {"name": "order_id", "type": "string"},
    {"name": "amount", "type": "long"},
    {"name": "currency", "type": "string", "default": "KRW"},
    {"name": "coupon_code", "type": ["null", "string"], "default": null}
  ]
}
```
*(주의: Avro에서 선택적(Nullable) 필드를 표현하는 Union 타입 `["null", "string"]`에 기본값 `null`을 주려면, 반드시 **`null`이 Union 배열의 첫 번째 요소**여야 `default: null`이 유효합니다! `["string", "null"]`에 `default: null`을 쓰면 Avro 스키마 컴파일 오류가 발생합니다 — 시험 자주 출제.)*

### 3.3 Subject Naming Strategy (다중 이벤트 토픽 설계)

Schema Registry에서 스키마 버전과 호환성은 **Subject** 단위로 관리됩니다.

| 전략 클래스 | Subject 이름 형식 | 특징 및 사용 시나리오 |
| :--- | :--- | :--- |
| **`TopicNameStrategy`** (기본값) | `<topic>-key` / `<topic>-value` | **토픽당 하나의 스키마 타입**을 강제할 때 사용. 동일 토픽에 다른 이벤트 타입을 넣으면 호환성 검사에서 거부됨. |
| **`RecordNameStrategy`** | `<namespace>.<recordName>` | **하나의 토픽에 여러 이벤트 타입**(예: `OrderCreated`, `OrderPaid`, `OrderShipped`)을 섞어 넣어 동일 엔티티 인과 순서를 지킬 때 사용. |
| **`TopicRecordNameStrategy`** | `<topic>-<namespace>.<recordName>` | 멀티 이벤트 토픽이면서 동시에 토픽별로 스키마 진화 생명주기를 격리하고 싶을 때 사용. |

### 3.4 Schema Registry 고가용성 (`_schemas` 토픽)

Schema Registry 자체는 별도 DB를 두지 않고, Kafka 클러스터 내 **`_schemas`** 라는 단일 파티션(`partitions=1`), 컴팩트(`cleanup.policy=compact`) 내부 토픽을 상태 저장소로 사용합니다. 여러 Schema Registry 노드를 띄우면 Kafka 그룹 코디네이터(또는 리더 선출)를 통해 1대의 **Primary**와 다수의 **Secondary**로 동작하며, Secondary로 들어온 스키마 등록(쓰기) 요청은 내부적으로 Primary로 자동 포워딩됩니다.

---

## 4. Schema Evolution · 호환성 모드(Compatibility Modes)

Schema Registry의 핵심 가치는 **"Producer와 Consumer를 동시에 재배포(Big Bang)하지 않고도 스키마를 안전하게 변경"**하게 해주는 7가지 호환성 모드에 있습니다.

### 4.1 7가지 호환성 모드 완벽 정리

| 호환성 모드 | 의미 (누가 누구의 데이터를 읽는가?) | 허용되는 스키마 변경 (Avro 기준) | 안전한 업그레이드 순서 |
| :--- | :--- | :--- | :--- |
| **`BACKWARD`** *(기본값)* | **새 Consumer(V2)**가 **이전 Producer(V1)** 데이터를 읽을 수 있음 | • **기본값(`default`) 있는 필드 추가**<br>• 필드 삭제 | **Consumer 먼저** 업그레이드 → 그 다음 Producer |
| **`BACKWARD_TRANSITIVE`** | 새 Consumer(Vn)가 **과거 모든(V1..Vn-1)** 데이터를 읽을 수 있음 | 위와 동일 (전체 이력 누적 검사) | **Consumer 먼저** |
| **`FORWARD`** | **이전 Consumer(V1)**가 **새 Producer(V2)** 데이터를 읽을 수 있음 | • 필드 추가 (기본값 없어도 됨)<br>• **구 스키마에 기본값이 있던 필드 삭제** | **Producer 먼저** 업그레이드 → 그 다음 Consumer |
| **`FORWARD_TRANSITIVE`** | 모든 이전 Consumer(V1..Vn-1)가 새 데이터(Vn)를 읽을 수 있음 | 위와 동일 (전체 이력 누적 검사) | **Producer 먼저** |
| **`FULL`** | V2 Consumer가 V1 읽고 **AND** V1 Consumer가 V2 읽음 (양방향) | • **기본값 있는 필드 추가만 허용**<br>• **기본값 있던 필드 삭제만 허용** | **아무 쪽이나 먼저** 업그레이드 가능! |
| **`FULL_TRANSITIVE`** | 모든 과거/미래 버전 간 양방향 호환 보장 | 위와 동일 (전체 버전 누적 검사) | **아무 쪽이나 먼저** (엔터프라이즈 최강 엄격) |
| **`NONE`** | 호환성 검사 비활성화 | 제한 없음 (필드 타입 변경·필수 삭제 모두 통과) | 프로덕션 금지 (개발 초기만) |

> **시험 함정 (비전이적 vs Transitive):** `BACKWARD`(비전이적)는 **직전 버전 V(n-1)하고만** 호환성을 검사합니다. 만약 V1에서 필드 `A`(기본값 있음)를 추가해 V2를 만들고, V3에서 다시 필드 `A`를 삭제했다면 V2↔V3은 BACKWARD 통과, V1↔V2도 통과하지만 만약 타입/구조 변화가 끼어 V1↔V3가 깨지는 경우 비전이적 모드에서는 탐지하지 못합니다. 토픽에 여러 버전의 과거 데이터가 장기 보관되어 리플레이된다면 반드시 **`*_TRANSITIVE`** 모드를 써야 합니다.

### 4.2 필드 이름 변경(Rename) & 타입 변경 함정

- **필드 이름 변경(`user_id` → `customer_id`):** Avro에서 단순 이름 변경은 "기존 `user_id` 삭제 + 새로운 필수 `customer_id` 추가"로 인식되므로 **`BACKWARD`, `FORWARD`, `FULL` 모두에서 즉시 거부(409 Conflict)**됩니다! 해결책은 2단계(새 필드 기본값 포함 추가 → 모든 클라이언트 이관 후 옛 필드 제거) 또는 Avro `aliases` 속성을 활용하는 것입니다.
- **필드 타입 변경(`int` → `string`):** 거의 모든 호환성 모드에서 깨집니다. 단, Avro에서 `int → long`, `float → double`, `int → double` 같은 정밀도 확장(Type Promotion)은 호환 규칙으로 허용됩니다.

### 4.3 Broker-Side Schema Validation & Logical Types

Schema Registry는 기본적으로 **클라이언트 측 라이브러리**가 협력해 호출하는 구조이므로, 악의적이거나 실수한 외부 Producer가 `StringSerializer`로 Schema Registry를 우회해 토픽에 아무 문자열이나 밀어 넣는 것 자체는 막지 못합니다.
- **해결책:** Confluent Server(또는 호환 브로커)의 토픽/브로커 설정 **`confluent.value.schema.validation=true`**를 켜면, 브로커가 Produce 요청 수신 시 5바이트 매직 바이트와 Schema ID가 Schema Registry에 실제 등록된 스키마인지 입구에서 검증하고 위반 시 즉시 `InvalidRecordException`으로 거부합니다.
- **Avro Logical Types:** 날짜/시각/고정소수점 금액을 표현할 때는 `string` 대신 `{"type": "long", "logicalType": "timestamp-millis"}` 또는 `{"type": "bytes", "logicalType": "decimal", "precision": 10, "scale": 2}`를 써서 정밀도와 타임존 오류를 방지합니다.

---

## 5. 실전 Connect Outbox + SMT 설정 & Schema Registry REST 치트시트

### 5.1 Debezium Outbox + SMT + DLQ 통합 커넥터 JSON 예시

실무와 CCDAK에서 자주 등장하는 Debezium PostgreSQL + Transactional Outbox + SMT 체인 설정 구조입니다.

```json
{
  "name": "orders-outbox-cdc",
  "config": {
    "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
    "tasks.max": "1",
    "database.hostname": "pg-primary.internal",
    "database.port": "5432",
    "database.user": "debezium_cdc",
    "database.dbname": "orders_db",
    "plugin.name": "pgoutput",
    "topic.prefix": "prod",
    "table.include.list": "public.outbox",
    "transforms": "outbox,maskPii",
    "transforms.outbox.type": "io.debezium.transforms.outbox.EventRouter",
    "transforms.outbox.route.topic.replacement": "domain.${routedByValue}.events",
    "transforms.outbox.table.expand.json.payload": "true",
    "transforms.maskPii.type": "org.apache.kafka.connect.transforms.MaskField$Value",
    "transforms.maskPii.fields": "customer_ssn",
    "key.converter": "org.apache.kafka.connect.storage.StringConverter",
    "value.converter": "io.confluent.connect.avro.AvroConverter",
    "value.converter.schema.registry.url": "http://schema-registry:8081"
  }
}
```

### 5.2 Schema Registry REST API (포트 `8081`) 핵심 명령어

```bash
# 1. 등록된 모든 Subject 목록 조회
curl -s http://schema-registry:8081/subjects

# 2. 특정 Subject의 최신 스키마 조회
curl -s http://schema-registry:8081/subjects/orders.events-value/versions/latest

# 3. 배포 전 호환성 사전 검증 (CI/CD 게이트에서 필수 활용!)
curl -X POST http://schema-registry:8081/compatibility/subjects/orders.events-value/versions/latest \
  -H "Content-Type: application/vnd.schemaregistry.v1+json" \
  -d '{"schema": "{\"type\":\"record\",\"name\":\"OrderCreated\",\"fields\":[...]}"}'

# 4. Subject 단위 호환성 모드를 FULL_TRANSITIVE로 상향
curl -X PUT http://schema-registry:8081/config/orders.events-value \
  -H "Content-Type: application/vnd.schemaregistry.v1+json" \
  -d '{"compatibility": "FULL_TRANSITIVE"}'

# 5. Schema ID 번호로 원문 스키마 역조회 (Consumer 캐시 미스 시 동작)
curl -s http://schema-registry:8081/schemas/ids/42
```

> **핵심 포인트:** CI/CD 파이프라인에서 신규 Producer/Consumer를 배포하기 전에 `POST /compatibility/subjects/{subject}/versions/latest`를 호출해 `{"is_compatible": true}` 응답을 검증하면 운영 배포 중 직렬화/역직렬화 장애를 사전에 100% 차단할 수 있습니다.

---

## 6. Domain 3 핵심 자가 점검 요약

- **Kafka Connect 모드:** 프로덕션은 **Distributed Mode** + 3대 컴팩트(`cleanup.policy=compact`) 내부 토픽(`config.storage.topic`은 **파티션 1개 필수**, `offset.storage.topic`, `status.storage.topic`). REST API 포트는 `8083`.
- **오프셋 & 병렬성:** Source 오프셋은 `offset.storage.topic`, **Sink 오프셋은 표준 `__consumer_offsets`**. Sink 병렬성 상한은 `min(tasks.max, 구독 토픽 총 파티션 수)`. Debezium DB 로그 Source는 단일 로그 순서 때문에 `tasks.max=1` 고정.
- **Debezium · Outbox · SMT · DLQ:** 삭제(`DELETE`) 캡처·무부하 CDC는 Debezium WAL/Binlog. Dual-Write 방지는 **Transactional Outbox + EventRouter**. SMT는 단일 레코드 무상태 변환만 가능(조인/집계는 Kafka Streams). Connect DLQ는 `errors.tolerance=all` + `errors.deadletterqueue.topic.name` + `context.headers.enable=true`.
- **Converter 함정:** 일반 클라이언트 `Serializer`와 별도 계층. `JsonConverter` 사용 시 스키마 래퍼 없는 순수 JSON에는 반드시 **`schemas.enable=false`** 지정.
- **Schema Registry & 호환성:** 5바이트 헤더(`0x00` + 4B Schema ID), 미준수 데이터 소비 시 `Unknown magic byte`. 다중 이벤트 토픽은 `RecordNameStrategy`/`TopicRecordNameStrategy`. `BACKWARD`(기본, 새 Consumer→옛 데이터, Consumer 선 배포), `FORWARD`(옛 Consumer→새 데이터, Producer 선 배포), `FULL`(양방향, 기본값 있는 추가/삭제만 허용).
