# 📖 AWS Certified Data Engineer - Associate (DEA-C01) 대백과 용어사전

> **사용 팁**: 상단 검색창에 영문 약어(`KDS`, `LF-TBAC`, `DQDL`, `RA3`, `MoR`, `AQE` 등)나 한글 키워드(`스큐`, `파티션`, `압축`, `백필`, `마스킹`, `멱등성` 등)를 입력하면 실시간 필터링됩니다. 각 항목은 **핵심 정의 · 아키텍처 적용 기준 · 시험 함정(Exam Trap)** 으로 구성되어 있습니다.

---

## 1. 데이터 수집 · 스트리밍 · ETL 변환 (Domain 1)

### Amazon Kinesis Data Streams (KDS)
초당 수백만 건의 데이터를 **1초 미만(Sub-second)** 지연으로 수집하고 다수의 소비자가 병렬로 실시간 처리할 수 있는 완전관리형 스트리밍 서비스. 샤드당 쓰기 1 MB/s(1,000 records/s), 읽기 2 MB/s를 지원하며 레코드 최대 크기는 1 MB, 보관 기간은 기본 24시간에서 최대 **365일**까지 연장해 장애 시 과거 이벤트를 재생(Replay)할 수 있다.

### Kinesis Enhanced Fan-Out (EFO)
KDS 소비자가 3개 이상일 때 샤드당 2 MB/s 공유 읽기 대역폭 경합과 `GetRecords` 폴링 지연을 없애기 위해 소비자별로 **HTTP/2 기반 전용 2 MB/s 푸시 파이프**를 할당하는 기능. 지연 시간을 약 70ms 수준으로 단축하며 소비자가 서로 간섭하지 않고 독립적으로 최대 속도를 낼 수 있다.

### Kinesis On-Demand vs Provisioned Mode
Provisioned 모드는 샤드 수를 수동으로 계획·분할(`SplitShard`)/병합(`MergeShards`)해 예측 가능한 24x7 트래픽에서 비용이 가장 저렴하며, On-Demand 모드는 최근 30일 피크에 맞춰 샤드를 자동 확장(기본 4 MB/s ~ 최대 200 MB/s+)해 갑작스러운 스파이크 트래픽에 유리하다. 단, On-Demand라도 단일 PartitionKey 쏠림은 막지 못한다.

### KPL (Kinesis Producer Library) Aggregation
100 Bytes 미만의 소형 IoT 이벤트를 단건 `PutRecord` API로 보내면 레코드 수 한도(샤드당 1,000 rec/s)에 금방 도달해 스로틀링이 난다. KPL Aggregation은 여러 작은 사용자 레코드를 최대 1 MB짜리 단일 Kinesis 레코드로 묶어(Pack) 전송해 단일 샤드 처리량을 극대화하고 비용을 절감한다.

### Hot Shard (핫 샤드)
KDS에서 `PartitionKey`의 카디널리티가 낮아(예: `country='KR'`, `status='OK'`) 전체 트래픽이 특정 샤드 1개에 집중되면서 `ProvisionedThroughputExceededException`이 발생하는 현상. `user_id`/`uuid` 등 고유성 높은 키 또는 난수 접미사(Salting)를 사용해 샤드 전반으로 트래픽을 분산해야 한다.

### IteratorAgeMilliseconds
Kinesis Data Streams 또는 DynamoDB Streams 소비자가 최신 레코드보다 얼마나 뒤처져 읽고 있는지 나타내는 핵심 CloudWatch 지표. 이 값이 계속 증가하면 소비자 처리 속도가 유입 속도를 못 따라가 데이터 만료 유실 위험이 있음을 뜻하므로 즉시 소비자 스케일 아웃이나 샤드 분할을 수행해야 한다.

### Amazon Data Firehose (구 Kinesis Data Firehose)
샤드 관리나 소비자 앱 개발 없이 스트리밍 데이터를 버퍼링(Buffer Size 1~128 MB 또는 Buffer Interval 60~900초 중 선도달 기준)해 S3, Redshift, OpenSearch, Splunk, **Apache Iceberg** 테이블로 자동 적재하는 완전관리형 전송 서비스. 별도 Glue ETL 없이 Lambda 인라인 변환, 동적 파티셔닝, JSON→Parquet/ORC 변환을 지원하나 1초 미만 초저지연에는 부적합하다.

### Firehose Dynamic Partitioning (동적 파티셔닝)
Amazon Data Firehose가 유입되는 JSON 레코드 내부 필드(예: `customer_id`, `event_type`)를 JQ 표현식이나 Lambda로 추출해 S3 목적지 경로 프리픽스를 실시간으로 분류(`year=!{timestamp:yyyy}/type=!{partitionKeyFromQuery:event_type}/`)하여 저장하는 기능.

### Amazon MSK (Managed Streaming for Apache Kafka)
기존 온프레미스 Apache Kafka 프로듀서·컨슈머·생태계(Kafka Connect, Debezium, Exactly-Once 트랜잭션, 대용량 수 MB 레코드)를 코드 수정 없이 AWS 클라우드로 이관할 때 사용하는 완전관리형 Kafka 서비스. Provisioned, Serverless, S3 오프로드 기반의 Tiered Storage를 제공한다.

### MSK Connect
별도 서버 관리 없이 Kafka Connect 호환 소스/싱크 커넥터(예: Debezium RDBMS CDC, S3 Sink, OpenSearch Sink)를 서버리스로 자동 스케일링 실행하는 MSK 통합 기능. 기존 Kafka Connect 설정 파일을 그대로 재사용할 수 있다.

### Amazon Managed Service for Apache Flink
KDS나 MSK에서 유입되는 실시간 스트림에 대해 **상태 기반(Stateful)** 윈도우 집계(Tumbling/Sliding/Session), 스트림-스트림 조인, 워터마크 기반 지연 데이터 처리를 수행하는 서버리스 Apache Flink 엔진(구 Kinesis Data Analytics). Stateless Lambda로 구현하기 어려운 5분 이동 평균이나 세션 이탈 탐지에 필수적이다.

### Tumbling / Sliding / Session Window
실시간 스트림 처리(Flink)에서 무한 스트림을 시간 구간별로 잘라 집계하는 방식. Tumbling은 겹치지 않는 고정 구간(매 5분), Sliding은 겹치는 이동 구간(1분마다 최근 5분), Session은 사용자 활동 간격(예: 15분 무활동 시 세션 종료) 기준으로 묶는다.

### Watermark (워터마크)
실시간 스트림 처리에서 모바일 오프라인 지연 등으로 늦게 도착하는 이벤트(Late-arriving Data)를 얼마나 기다린 후 윈도우 집계를 확정할지 제어하는 이벤트 시간(Event Time) 진행 기준선. 처리 시간(Processing Time)이 아닌 실제 발생 시간 기준의 정확한 집계를 보장한다.

### AWS DMS (Database Migration Service)
운영 RDBMS(PostgreSQL, MySQL, Oracle, SQL Server 등)의 데이터를 최소 다운타임으로 S3, Redshift, Aurora 등으로 복제하는 서비스. 초기 전체 적재(**Full Load**) 후 트랜잭션 로그(WAL/Binlog/Redo)를 읽는 변경분 실시간 복제(**CDC**) 조합이 표준이며, S3 타깃 출력에는 `Op`(`I`/`U`/`D`) 컬럼이 포함되므로 후속 Merge/Upsert가 필요하다.

### AWS SCT (Schema Conversion Tool)
Oracle, SQL Server 같은 이종(Heterogeneous) 데이터베이스를 Aurora나 Redshift로 마이그레이션할 때 DMS가 자동 처리하지 못하는 복잡한 테이블 DDL, 뷰, 함수, 저장 프로시저(Stored Procedure)를 타깃 엔진 문법으로 자동 변환해 주는 도구.

### Limited LOB Mode vs Full LOB Mode (DMS)
AWS DMS에서 BLOB/CLOB 등 대용량 객체 컬럼을 복제할 때의 메모리 모드. `FullLobMode`는 크기를 알 수 없어 건별 재조회로 속도가 극단적으로 느려지므로, 시험 및 실무에서는 최대 크기를 명시(`LobMaxSize`)해 고속 배치 처리하는 **`LimitedLobMode`** 가 권장된다.

### Amazon AppFlow
Salesforce, SAP, ServiceNow, Zendesk, Google Analytics 등 외부 SaaS 데이터를 코드 작성 없이 OAuth 토큰 관리·API 레이트 리밋·페이지네이션 처리까지 자동화해 S3나 Redshift로 수집하는 양방향 노코드 통합 서비스. PrivateLink 사설 연동을 지원한다.

### AWS DataSync
온프레미스 NFS, SMB, HDFS 또는 타 클라우드 스토리지의 대용량 파일(수십~수백 TB)을 온프레미스 DataSync Agent와 병렬 암호화 프로토콜을 통해 S3/EFS/FSx로 고속 온라인 동기화하는 서비스. 대역폭 스로틀링과 체크섬 검증을 지원한다.

### AWS Transfer Family
외부 B2B 파트너가 기존 클라이언트 설정을 변경하지 않고 **SFTP, FTPS, FTP, AS2** 프로토콜로 S3나 EFS에 직접 파일을 업로드·다운로드할 수 있도록 제공하는 완전관리형 서버리스 파일 전송 게이트웨이. Managed Workflows로 파일 도착 즉시 Step Functions나 복호화를 트리거할 수 있다.

### AWS Snowball Edge
네트워크 대역폭이 매우 좁거나(예: 100 Mbps 미만으로 100 TB 전송 시 수개월 소요) 인터넷이 단절된(Air-gapped) 환경에서 물리적 암호화 스토리지 어플라이언스를 배송해 수백 TB~PB 데이터를 오프라인 이관하는 서비스.

### Claim Check Pattern (S3 + Kinesis/SQS)
Kinesis(최대 1 MB)나 SQS(최대 256 KB)의 메시지 페이로드 크기 한도를 초과하는 대용량 파일/JSON을 처리할 때, 본문은 Amazon S3에 먼저 저장하고 스트림/큐에는 S3 URI 포인터와 메타데이터만 담아 전송하는 표준 메시징 패턴.

### AWS Glue DynamicFrame
AWS Glue Spark 엔진의 핵심 데이터 추상화 객체로, 각 레코드가 자체 스키마를 가져 반정형 JSON의 스키마 불일치나 중첩 배열을 유연하게 처리한다. `ResolveChoice`로 타입 충돌을 해결하고 `Relationalize`로 중첩 구조를 평탄화하며, 복잡한 Spark SQL 윈도우 연산 시 `.toDF()`로 DataFrame 변환한다.

### ResolveChoice (Glue Transform)
DynamicFrame에서 동일 컬럼에 서로 다른 데이터 타입(예: `int`와 `string`)이 혼재할 때 해결 전략(`make_struct`, `cast:<type>`, `project:<type>`, `make_cols`)을 지정해 스키마 충돌로 잡이 중단되지 않게 하는 Glue 변환 메서드.

### Relationalize (Glue Transform)
깊게 중첩된 JSON 배열 및 구조체(Struct/Array)가 포함된 DynamicFrame을 관계형 DB(Redshift)나 평면 Parquet 테이블에 적재할 수 있도록 여러 개의 정규화된 하위 테이블과 외래 키(FK)로 자동 분해·평탄화하는 변환.

### AWS Glue Job Bookmarks
이미 처리한 S3 객체(`LastModified` 타임스탬프 기준) 또는 JDBC 단조 증가 키 컬럼을 Glue가 내부적으로 체크포인트 저장해 다음 실행 시 신규/변경 데이터만 증분 처리하게 하는 기능. 고유 `transformation_ctx` 인자 전달과 스크립트 마지막 **`job.commit()`** 호출이 필수며, 과거 파일 수정 시 재처리 주의가 필요하다.

### AWS Glue Worker Types (G.1X · G.2X · G.4X · G.8X)
Glue ETL 워커 스펙 단위. 일반 변환은 `G.1X`(1 DPU, 4 vCPU, 16 GB RAM), 대규모 셔플·Executor OOM 해결·ML·Glue Streaming은 **`G.2X`**(2 DPU, 8 vCPU, 32 GB RAM) 이상을 선택하며 Auto Scaling으로 유휴 워커를 즉시 반납할 수 있다.

### AWS Glue Flex Execution
AWS의 스페어 컴퓨팅 용량을 사용해 Glue ETL 잡 컴퓨트 비용을 **최대 35% 절감**하는 실행 클래스(`ExecutionClass: FLEX`). 시작 대기 시간과 실행 시간 변동성이 있으므로 엄격한 실시간 SLA 작업이 아닌 야간 배치·백필·개발 테스트에만 적합하다.

### Amazon EMR (EC2 · EKS · Serverless)
수십~수백 TB 규모 페타바이트 Spark, Hive, Trino, HBase, Flink 워크로드나 커스텀 C++/네이티브 라이브러리, Spot 인스턴스 기반 대규모 최적화, 기존 Hadoop 마이그레이션이 필요할 때 사용하는 관리형 빅데이터 플랫폼.

### Transient Cluster (EMR 임시 클러스터)
상시 가동 EMR 클러스터의 유휴 비용을 없애기 위해 작업이 필요할 때만 클러스터를 자동 생성(Step Functions 등)해 EMR Steps를 실행하고 완료 즉시 자동 종료(`KeepJobFlowAliveWhenNoSteps: false`)하는 비용 절감 패턴.

### Apache Iceberg
S3 데이터 레이크 위에 스냅샷 기반 **ACID 트랜잭션, 행 수준 MERGE/UPDATE/DELETE(GDPR 삭제), Time Travel, Hidden Partitioning, Partition Evolution**을 제공하는 전략적 오픈 테이블 포맷. Athena, Redshift, Glue, EMR, Firehose가 네이티브 지원하며 주기적 `OPTIMIZE` 및 `VACUUM` 유지보수가 필수다.

### Hidden Partitioning & Partition Evolution (Iceberg)
물리적 파티션 파생 컬럼(`year`, `month`)을 테이블에 노출하지 않고 타임스탬프 변환(`day(ts)`)으로 자동 파티션 프루닝을 수행하며(Hidden Partitioning), 기존 데이터를 재작성하지 않고 파티션 단위를 월→일로 변경(Partition Evolution)할 수 있는 Iceberg 핵심 기능.

### Apache Hudi (CoW vs MoR)
CDC 스트리밍 업서트(Upsert)에 특화된 오픈 테이블 포맷. **Copy-on-Write(CoW)**는 쓰기 시 파일을 재작성해 읽기가 빠르고, **Merge-on-Read(MoR)**는 델타 로그에 먼저 기록해 쓰기 지연이 극도로 짧으며 비동기 Compaction으로 병합한다.

### Delta Lake
Spark 기반 트랜잭션 로그(`_delta_log`)를 통해 ACID 트랜잭션, Time Travel, Upsert를 제공하는 오픈 테이블 포맷. Glue, EMR, Athena(읽기)에서 지원된다.

### AWS Glue Schema Registry
Kinesis, MSK, Flink, Lambda 등 스트리밍 프로듀서와 소비자 간 **Avro, JSON Schema, Protobuf** 스키마 버전을 중앙 관리하고 `BACKWARD`/`FORWARD`/`FULL` 호환성 규칙을 강제하는 서비스. 전체 스키마 대신 18바이트 Schema Version ID 헤더만 전송해 페이로드와 네트워크 비용을 절감한다.

### Glue Schema Compatibility Modes (`BACKWARD` · `FORWARD` · `FULL`)
스트리밍 스키마 진화 검증 정책. `BACKWARD`는 새 스키마 소비자가 구 데이터를 읽을 수 있음(기본값, 선택 필드 추가 허용), `FORWARD`는 구 소비자가 새 데이터를 읽을 수 있음, `FULL`은 양방향 모두 보장하며 필수(Required) 필드 추가나 타입 변경을 차단한다.

### AWS Glue Custom Connectors & Marketplace Connectors
기본 제공 JDBC/S3 외에 MongoDB, Snowflake, SAP HANA, Elasticsearch 등 서드파티 데이터 소스를 Glue Studio/ETL에서 읽고 쓸 수 있도록 연결하는 플러그인 커넥터 프레임워크.

### AWS Lambda Event Source Mapping (ESM)
Lambda가 Kinesis Data Streams, DynamoDB Streams, SQS, MSK를 내부적으로 폴링해 배치(`BatchSize`, `MaximumBatchingWindowInSeconds`) 단위로 함수를 동기 호출하는 리소스. `BisectBatchOnFunctionError`로 오류 배치를 이분할하고 실패 레코드를 Destination으로 보낼 수 있다.

### AWS Database Migration Service (DMS) Validation & Task Assessment
DMS 복제 완료 후 원본과 타깃 테이블의 행 수 및 데이터 해시를 비교 검증하는 `EnableValidation` 옵션과, 마이그레이션 전 호환성·LOB·PK 누락 위험을 사전 점검하는 Premigration Assessment 기능.

### Apache Spark Structured Streaming (Trigger & Checkpoint)
S3나 Kafka/Kinesis에서 유입되는 마이크로 배치를 `Trigger(availableNow=True)` 또는 일정 간격으로 증분 처리하고, S3 체크포인트 디렉터리에 오프셋/상태를 저장해 장애 시 정확히 한 번(End-to-End Exactly-Once) 처리 보장을 제공하는 엔진.

### Kinesis Client Library (KCL) & Lease Table (DynamoDB)
EC2/ECS/Flink 소비자 애플리케이션이 KDS 샤드별 읽기 위치를 추적하고 소비자 간 샤드 리밸런싱을 조율하기 위해 내부적으로 **Amazon DynamoDB 테이블(Lease Table)** 에 체크포인트를 저장하는 클라이언트 라이브러리.

---

## 2. 데이터 스토어 관리 · 웨어하우스 · 카탈로그 (Domain 2)

### Amazon S3 Partitioning (Hive-Style)
S3 키 경로를 `year=2026/month=12/day=22/` 형태로 계층화해 Athena/Spark/Spectrum 쿼리 시 관련 없는 경로를 읽지 않는(Partition Pruning) 최적화 기법. `user_id`처럼 고카디널리티 키로 파티셔닝하면 수백만 개의 초소형 파일이 생겨 성능이 급락하므로 피해야 한다.

### Athena Partition Projection
파티션 수가 수십만 개 이상으로 늘어나 Glue Catalog `GetPartitions` API 조회 및 `MSCK REPAIR TABLE` 오버헤드가 커질 때, 테이블 속성에 날짜·정수·ENUM 규칙을 정의해 **카탈로그 조회 없이 Athena가 인메모리로 S3 경로를 즉시 계산**하는 고속 스캔 기능. 단, Redshift Spectrum에서는 미지원한다.

### Apache Parquet & ORC
데이터 분석용 **컬럼형(Columnar) 저장 포맷**. 열 단위로 데이터가 모여 있어 특정 컬럼만 조회하는 SQL 쿼리 시 불필요한 디스크 I/O를 80~95% 줄여 주며, 내부 Row Group/Stripe 단위 Min/Max 통계로 Predicate Pushdown 및 병렬 분할 읽기(Splittable)를 지원한다.

### Apache Avro
스키마 진화(`Schema Evolution`) 지원이 뛰어나고 분할 읽기(Splittable)가 가능한 **행 기반(Row-based) 바이너리 포맷**. 레코드 전체를 읽고 쓰는 스트리밍 직렬화(Kafka/MSK/Kinesis) 및 Write-heavy 랜딩 영역에 적합하다.

### Splittable Compression (Snappy · ZSTD vs GZIP)
분산 Spark/Athena 처리에서 대용량 압축 파일을 여러 워커가 병렬로 쪼개 읽을 수 있는 속성. Parquet/ORC와 결합한 **Snappy 및 ZSTD**는 고속·분할 가능하지만, **단일 `.csv.gz` / `.json.gz` (GZIP)** 파일은 분할 읽기가 불가능해 워커가 많아도 단 1개 코어만 읽는 심각한 병목이 발생한다.

### S3 Intelligent-Tiering
접근 패턴을 예측하기 어렵거나 수시로 변하는 데이터 레이크 객체에 대해 **검색 수수료(Retrieval Fee) 없이** 접근 빈도에 따라 Frequent → Infrequent → Archive 계층으로 자동 이동해 비용을 절감하는 스토리지 클래스. 128 KB 미만 소형 객체는 모니터링 수수료 대상에서 제외된다.

### S3 Lifecycle Policy & Glacier Tiers
데이터 경과 일수에 따라 Standard → Standard-IA(최소 30일, 128 KB) → Glacier Instant Retrieval(밀리초 조회, 최소 90일) → Glacier Flexible Retrieval(분~시간 복원) → Glacier Deep Archive(12~48시간 복원, 최소 180일, 최저가)로 자동 전환하거나 만료 삭제하는 규칙.

### S3 Express One Zone
단일 가용 영역(AZ) 내 디렉터리 버킷을 사용해 기존 S3 Standard 대비 최대 10배 빠른 **한 자릿수 밀리초(Single-digit ms)** 지연과 초당 수십만 요청을 제공하는 초고성능 스토리지 클래스. 분산 ML 학습, 실시간 피처 스토어, 초저지연 분석 캐시에 적합하다.

### S3 Object Lock (Governance vs Compliance Mode)
S3 객체를 지정된 보존 기간 동안 삭제·수정 불가능한 WORM(Write-Once-Read-Many) 상태로 잠그는 기능(버킷 생성 시 활성화). Governance 모드는 특정 IAM 권한으로 우회 가능하나, **Compliance 모드는 루트 계정조차 만료 전 삭제가 절대 불가능**하다.

### S3 Cross-Region Replication (CRR)
규정 준수 및 재해 복구(DR)를 위해 한 리전의 S3 버킷에 업로드된 객체를 다른 리전의 S3 버킷으로 비동기 자동 복제하는 기능. **원본과 대상 버킷 모두 S3 Versioning 활성화**가 필수며, SSE-KMS 사용 시 복제 역할에 원본 복호화 및 대상 암호화 권한이 필요하다.

### Amazon Redshift RA3 & Managed Storage (RMS)
고성능 로컬 SSD 캐시와 S3 기반 Redshift Managed Storage(RMS)를 결합해 **컴퓨트와 스토리지를 독립적으로 확장**할 수 있는 최신 Redshift 노드 패밀리. 구형 DC2(로컬 SSD 결합형)와 달리 Cross-Cluster Data Sharing 및 Zero-ETL을 지원한다.

### Amazon Redshift Serverless (RPU)
클러스터 프로비저닝 없이 워크로드에 맞춰 **RPU(Redshift Processing Unit)** 를 자동 스케일링하고, 쿼리가 없을 때는 과금되지 않는 서버리스 DWH 옵션. 간헐적·버스트성 분석 워크로드나 개발 환경에 최적이며, 24x7 상시 고부하 환경은 RA3 예약 인스턴스가 유리하다.

### Redshift DISTKEY (`DISTSTYLE KEY / ALL / EVEN / AUTO`)
MPP 노드(Slice) 간 데이터 분산 방식. 대용량 Fact 테이블 2개를 자주 조인할 때는 조인 키를 동일 `DISTKEY`로 맞춰 네트워크 셔플(`DS_DIST`)을 없애고, 소형 Dimension 테이블은 `ALL`로 전 노드에 복제하며, 조인 없으면 `EVEN`/`AUTO`를 쓴다. 저카디널리티 키를 `DISTKEY`로 잡으면 노드 스큐가 발생한다.

### Redshift SORTKEY (Compound vs Interleaved)
각 1 MB 블록의 Min/Max 메타데이터인 **Zone Map**을 활용해 범위 필터(`WHERE date >= ...`) 시 불필요한 블록을 스킵하게 하는 정렬 키. 시계열 범위 쿼리와 적재 효율은 **Compound**(선두 컬럼 필터 필수), 다중 비연관 컬럼 독립 필터는 **Interleaved**가 유리하나 `VACUUM REINDEX` 비용이 매우 크다.

### Redshift Zone Map
Redshift가 각 데이터 블록(1 MB)마다 저장하는 최소/최대값 인메모리 메타데이터. 쿼리의 `WHERE` 조건이 블록의 Min~Max 범위 밖에 있으면 디스크 I/O 자체를 건너뛰어(Block Skipping) 속도를 극대화한다. 정렬이 흐트러지면 효율이 떨어지므로 `VACUUM`이 중요하다.

### Redshift `ENCODE AUTO` & `AZ64`
Redshift 컬럼 압축 인코딩을 워크로드에 맞게 자동 관리하는 기본 옵션. `AZ64`는 숫자·날짜/시간 컬럼에 최적화된 AWS 독자 압축 인코딩으로 저장 공간 절감과 벡터화 쿼리 스캔 성능을 동시에 높이며, 문자열에는 주로 `ZSTD`가 적용된다.

### Redshift COPY vs UNLOAD
`COPY`는 S3(또는 DynamoDB/EMR)의 대용량 분할 파일을 Redshift 모든 컴퓨트 노드가 **병렬로 직접 읽어 적재**하는 명령(파일 수는 총 Slice 수의 배수가 최적)이며, `UNLOAD`는 Redshift 쿼리 결과를 리더 노드 병목 없이 **병렬로 S3(Parquet/CSV)에 내보내는** 명령이다.

### Redshift Spectrum
데이터를 Redshift 로컬 디스크로 `COPY` 적재하지 않고도 **Amazon S3에 저장된 테라바이트~페타바이트급 외부 테이블(Parquet/ORC/Iceberg)** 을 Redshift 로컬 Hot 테이블과 단일 SQL로 직접 조인해 쿼리하는 기능. 콜드 데이터 저장 비용을 대폭 절감한다.

### Redshift Federated Query
Redshift 클러스터에서 운영 중인 **Amazon RDS 및 Aurora(PostgreSQL/MySQL)** 데이터베이스의 실시간 운영 데이터를 직접 조회해 Redshift 분석 테이블과 조인하는 기능. 소규모 실시간 참조 조회에 적합하며 대량 복제는 DMS나 Zero-ETL을 사용한다.

### Redshift Zero-ETL Integration
Aurora(MySQL/PostgreSQL), RDS MySQL, DynamoDB의 트랜잭션 변경분을 Glue나 DMS 코드 작성·운영 없이 **초 단위로 Redshift에 자동 복제**하는 완전관리형 통합 기능. Redshift Materialized View(자동 증분 갱신)와 결합해 실시간 ELT를 구현한다.

### Redshift Data Sharing & Concurrency Scaling
**Data Sharing**은 RA3/Serverless 클러스터 간 데이터 복제 없이 라이브 읽기 권한을 공유해 ETL과 BI 컴퓨트를 격리하며, **Concurrency Scaling**은 동시 쿼리 폭주 시 임시 확장 클러스터를 수초 내 투입해 WLM 대기열을 해소한다(일일 1시간 무료 크레딧 적립).

### Amazon DynamoDB Partition Key & GSI/LSI
한 자릿수 밀리초 응답의 NoSQL 스토어. 균등 분산되는 Partition Key(+ Sort Key)로 `Query`해야 하며 전체 테이블을 읽는 `Scan`(FilterExpression 포함)은 비용·지연 안티패턴이다. 테이블 생성 후 언제든 추가 가능한 보조 인덱스는 **GSI(Global Secondary Index)** 뿐이다(LSI는 생성 시만 가능, 파티션당 10 GB 제한).

### DynamoDB Write Sharding & DAX
인기 키에 초당 1,000 WCU 이상의 쓰기가 몰리는 Hot Partition을 막기 위해 키 뒤에 난수 접미사(`_0`~`_9`)를 붙여 분산하는 기법이 **Write Sharding**이며, **DAX(DynamoDB Accelerator)** 는 API 호환 인메모리 캐시로 Read-heavy 워크로드 지연을 밀리초에서 마이크로초로 단축한다.

### DynamoDB TTL (Time to Live) & PITR
**TTL**은 Epoch 초 단위 만료 시각이 지난 항목을 추가 WCU 비용 없이 백그라운드 자동 삭제하며(DynamoDB Streams로 S3 아카이브 연계 가능), **PITR(Point-in-Time Recovery)** 은 최근 **35일 이내 어느 초 시점**으로도 테이블을 새 테이블로 무중단 복구한다.

### DynamoDB Streams vs KDS for DynamoDB
DynamoDB 테이블 변경(Insert/Update/Delete) 캡처 옵션. DynamoDB Streams는 **24시간 보관** 및 Lambda 직접 트리거에 적합하고, Kinesis Data Streams 연동은 **최대 365일 보관**, 다수 EFO 소비자, Firehose 직접 S3/Redshift 적재, Managed Flink 연동에 적합하다.

### Amazon OpenSearch Service & ISM (Index State Management)
자연어 전문 검색(Full-Text Search), 퍼지 매칭, 실시간 로그·보안 이벤트 분석 및 대시보드(OpenSearch Dashboards) 제공 서비스. **ISM 정책**을 통해 로그 인덱스를 `Hot(SSD) → UltraWarm(S3 캐시) → Cold(S3) → Delete`로 자동 수명주기 전환해 비용을 최적화한다.

### Amazon Timestream & Amazon Neptune
**Timestream**은 IoT/메트릭 등 초고빈도 시계열 데이터를 메모리 스토어(최신 고속 쓰기)와 마그네틱 스토어(장기 저비용 쿼리)로 자동 계층화해 SQL 분석하는 DB이며, **Neptune**은 사기 탐지·추천·소셜 네트워크의 다단계 관계 탐색(Gremlin/openCypher/SPARQL)에 최적화된 그래프 DB다.

### AWS Glue Data Catalog & Partition Indexes
Athena, Glue, EMR, Redshift Spectrum이 공유하는 중앙 Hive 호환 메타스토어. 수십만 개 이상의 파티션이 있는 테이블에서 쿼리 계획(Planning) 지연을 줄이기 위해 최대 3개 키 조합의 **Glue Partition Index**를 생성할 수 있다.

### AWS Glue Crawler (CombineCompatibleSchemas & Exclude Patterns)
S3 데이터 구조를 추론해 Glue Catalog 테이블과 파티션을 자동 등록하는 도구. 동일 구조 파일이 수백 개 테이블로 쪼개지는 것을 막으려면 `TableLevelConfiguration` 및 `CombineCompatibleSchemas`를 설정하고 `_SUCCESS` 등 임시 파일은 `Exclude Patterns`로 제외해야 한다.

### Redshift WLM (Workload Management) & SQE (Short Query Acceleration)
Redshift에서 BI 대시보드와 무거운 ETL 배치 간 컴퓨트/메모리 경합을 조절하는 큐 관리 체계. **Automatic WLM**과 **Query Monitoring Rules(QMR)** 로 장시간·디스크 스필 폭주 쿼리를 자동 중단(`ABORT`)하며, **SQE**는 짧은 쿼리를 고속 레인으로 즉시 우회 실행한다.

### Redshift Materialized Views (Auto-Refresh)
복잡한 조인·집계 결과를 미리 물리 저장해 대시보드 응답을 밀리초~초 단위로 가속하는 뷰. 기반 테이블(또는 Zero-ETL 복제 테이블) 변경 시 Redshift가 증분 갱신(Incremental Refresh)을 자동 수행한다.

### Amazon Aurora Read Replica & Snapshot Export to S3
운영 OLTP 인스턴스 부하 없이 분석 쿼리나 Glue JDBC 추출을 분리할 때 사용하는 읽기 전용 복제본과, RCU/IOPS 부하 없이 DB 스냅샷을 **Parquet 포맷으로 S3에 직접 내보내는** Snapshot Export 기능.

### Amazon ElastiCache (Redis OSS / Valkey)
마이크로초(Sub-ms) 지연이 필요한 실시간 랭킹 리더보드(Sorted Set), 세션 상태, 빈번한 API 응답 캐싱에 사용하는 완전관리형 인메모리 데이터 스토어. 분석용 영구 저장소나 SQL DWH로는 부적합하다.

### S3 Versioning & Delete Marker
S3 객체 덮어쓰기나 실수로 인한 삭제를 복구하기 위해 모든 버전을 보관하는 기능. 삭제 시 실제로는 **Delete Marker**가 최상단에 추가되며, 과거 비최신 버전이 누적되어 비용이 폭증하지 않도록 Lifecycle `NoncurrentVersionExpiration` 규칙을 함께 설정해야 한다.

---

## 3. 데이터 운영 · 오케스트레이션 · 성능/비용 튜닝 (Domain 3)

### AWS Step Functions (Standard vs Express)
JSON/YAML 기반 상태 머신(ASL)으로 Glue, EMR, Athena, Lambda 등을 오케스트레이션하는 서버리스 서비스. **Standard**는 최대 1년·Exactly-Once·상태 전환 과금(장기 ETL, `.waitForTaskToken` 인간 승인), **Express**는 최대 5분·At-Least-Once·초당 10만+ 실행·실행/시간/메모리 과금(대량 스트림)에 적합하다.

### Step Functions `.sync` vs `.waitForTaskToken`
Step Functions Task 통합 패턴. `arn:aws:states:::glue:startJobRun.sync`처럼 **`.sync`** 를 붙이면 Glue/EMR/Batch 잡이 끝날 때까지 자동 대기 후 다음 상태로 넘어가며, **`.waitForTaskToken`** 은 외부 시스템이나 사람 승인(`SendTaskSuccess` API)이 올 때까지 최대 1년간 무과금 대기한다.

### Step Functions Distributed Map
S3 버킷이나 CSV/JSON 매니페스트 내 **수백만 개의 객체를 최대 10,000개 병렬 자식 워크플로우**로 분산 처리하고 결과를 S3에 집계하는 Step Functions 상태. Spark 클러스터 부팅 없이 대용량 파일 팬아웃 전처리에 강력하다.

### Amazon MWAA (Managed Workflows for Apache Airflow)
S3에 올린 Python DAG 파일을 실행하는 완전관리형 Apache Airflow 서비스. 기존 Airflow 코드 이관, 복잡한 조건부 의존성, 날짜 기반 **백필(Backfill)** 에 최적이나, Worker OOM을 막기 위해 대용량 데이터 변환은 Worker 내부 Pandas가 아닌 Glue/EMR/Athena Operator로 위임해야 한다.

### Amazon EventBridge Pipes
SQS, Kinesis, DynamoDB Streams, MSK 같은 폴링 소스를 받아 **필터링 → 보강(Enrichment) → 타깃**으로 1:1 연결하는 서버리스 통합 기능. 이벤트 순서와 배치 처리를 유지하면서 중간 글루(Glue) 보일러플레이트 Lambda 코드를 완전히 제거한다.

### Amazon EventBridge Scheduler & Rules
**Rules**는 AWS 서비스 상태 이벤트(`Glue Job State Change = FAILED`, S3 업로드 등)를 JSON 패턴 매칭해 1:N 타깃으로 팬아웃하고, **Scheduler**는 타임존(`Asia/Seoul`)과 일광 절약 시간제(DST)를 인식해 수백만 건의 일회성·반복 배치 일정을 정확히 트리거한다.

### AWS Glue Workflows
Glue Crawler와 Glue ETL 잡으로만 구성된 파이프라인을 추가 오케스트레이션 과금 없이 묶고 Job Bookmark 및 조건부 트리거를 관리하는 Glue 전용 경량 워크플로우. 외부 Redshift SQL이나 SNS 승인 대기가 필요하면 Step Functions를 쓴다.

### AWS Glue Data Quality & DQDL
오픈소스 Deequ 기반으로 **DQDL(Data Quality Definition Language)** 규칙(`IsComplete`, `IsUnique`, `RowCount`, `Mean`, `DataFreshness`)을 정의·자동 추천받아 Catalog 테이블이나 Glue ETL 인라인(`EvaluateDataQuality`)에서 품질 미달 시 적재 중단 또는 불량 행 S3 격리를 수행한다.

### AWS Glue DataBrew
PySpark 코딩 없이 데이터 분석가·엔지니어가 **250개 이상 시각적 정제 변환**과 데이터 분포·결측률·상관관계·PII 프로파일링 리포트를 생성해 S3 배치 레시피로 실행하는 노코드(No-Code) 데이터 준비 도구.

### Idempotency (멱등성) & Atomic Swap
네트워크 오류나 재실행으로 동일 배치가 2번 이상 실행되어도 데이터가 중복 적재되지 않고 동일한 최종 상태를 유지하는 설계 원칙. S3 **Dynamic Partition Overwrite**, Iceberg/Redshift **`MERGE`**, 스테이징 검증 후 **`ALTER TABLE RENAME` 원자적 교체**로 구현한다.

### Medallion Architecture (Bronze · Silver · Gold)
데이터 레이크를 **Bronze(불변 Raw 원본) → Silver(정제·중복제거·Parquet) → Gold(집계·비즈니스 마트)** 3계층으로 나누는 표준 아키텍처. Bronze 원본을 절대 덮어쓰지 않고 불변 보관하므로 로직 버그 시 언제든 특정 날짜 **백필(Backfill)** 재처리가 가능하다.

### Small File Problem (소형 파일 문제)
스트리밍 적재나 과도한 파티셔닝으로 S3에 수 KB 소형 파일이 수만 개 누적되어 S3 LIST/GET API 비용 증가, Spark Driver OOM, Athena Planning 지연이 발생하는 문제. **Iceberg `OPTIMIZE`**, Spark `coalesce`/`repartition`, Glue `groupFiles`로 128~512 MB 단위로 병합해야 한다.

### Coalesce vs Repartition (PySpark)
둘 다 Spark 출력 파티션(파일) 수를 조절하지만, **`coalesce(N)`** 은 풀 셔플 없이 기존 파티션을 합쳐 빠르고 저렴한 반면 파티션 크기 불균형이 남을 수 있고, **`repartition(N)`** 은 풀 셔플로 데이터를 균등 재분배한다.

### Data Skew (데이터 스큐) & Key Salting
특정 조인/그룹 키(예: `NULL`, 대형 고객)에 레코드가 편중되어 1개 Spark 태스크만 99%에서 수 시간 정체되거나 OOM이 나는 현상. 워커 DPU 증설로는 해결되지 않으며, **AQE(`skewJoin.enabled`), Broadcast Join, Key Salting(난수 접미사 분산)** 으로 해결한다.

### Spark AQE (Adaptive Query Execution)
Spark 3+(Glue 3.0/4.0+)에서 런타임 통계에 따라 셔플 파티션 수를 동적으로 병합(Coalescing)하고, 소형 테이블 조인을 Broadcast Join으로 자동 전환하며, **Skew Join**을 자동 분할해 성능을 최적화하는 엔진 기능.

### Broadcast Hash Join
대용량 Fact 테이블과 소형 Dimension 테이블(보통 수십~수백 MB 이하) 조인 시 작은 테이블 전체를 모든 Spark 익스큐터 메모리에 복제해 거대한 네트워크 셔플(Shuffle)을 원천 제거하는 최적화 기법. 대용량 테이블에 강제하면 OOM이 난다.

### Glue Pushdown Predicate (`push_down_predicate`)
Glue `create_dynamic_frame.from_catalog` 호출 시 S3 파티션 전체 파일을 Spark 메모리에 올린 뒤 필터링하지 않고, **카탈로그 파티션 메타데이터 단계에서 대상 파티션만 선별 로드**해 실행 시간과 메모리를 대폭 줄이는 옵션.

### Redshift VACUUM & ANALYZE
`VACUUM`은 `DELETE`/`UPDATE` 후 남겨진 빈 공간을 회수하고 `SORTKEY` 순서로 데이터를 재정렬해 Zone Map 효율을 복구하며(Auto Vacuum 지원), `ANALYZE`는 테이블 값 분포 통계를 갱신해 쿼리 옵티마이저가 최적 실행 계획을 세우게 한다.

### Redshift `SYS_QUERY_HISTORY` & Disk Spill
Redshift 쿼리 성능 진단 시 실행 계획, 큐 대기 시간, **디스크 스필(Disk Spill — WLM 메모리 부족으로 중간 결과를 디스크에 씀)** 을 파악하기 위해 조회하는 시스템 뷰(`STL_ALERT_EVENT_LOG`, `SVV_TABLE_INFO` 포함).

### DLQ (Dead Letter Queue) & SQS Redrive
파이프라인을 멈추게 하는 손상된 독성 메시지(**Poison Pill**)를 최대 재시도(`maxReceiveCount`) 후 별도 SQS 큐(DLQ)로 격리해 정상 메시지 흐름을 보호하고, 오류 수정 후 **SQS Redrive**로 원 큐에 일괄 재투입하는 복구 패턴.

### Athena Workgroups & Query Result Reuse
Athena에서 팀별 비용을 분리 추적하고 **단일 쿼리당 최대 스캔 바이트 상한(Per-Query Data Data Usage Control)** 을 강제해 `SELECT *` 요금 폭탄을 막는 관리 단위. **Query Result Reuse**를 켜면 최근 동일 쿼리 결과를 재사용해 스캔 과금(\$5/TB)을 피할 수 있다.

### AWS X-Ray & CloudWatch Logs Insights
**X-Ray**는 API Gateway → Lambda → Kinesis → DynamoDB 등 분산 수집 구간의 구간별 지연과 오류를 추적하며, **CloudWatch Logs Insights**는 Glue/Lambda 대량 로그를 SQL 유사 쿼리로 고속 검색·집계한다.

### AWS Glue Git Integration & IaC (CDK / CloudFormation)
Glue ETL 스크립트 및 파이프라인 인프라(Step Functions, IAM, Redshift)를 Git 브랜치와 IaC 코드로 버전 관리해 콘솔 수동 변경(Configuration Drift)을 막고 Dev → Stage → Prod 자동 배포(CI/CD)를 구현하는 체계.

### AWS Glue Python Shell vs Glue for Ray
Spark 클러스터(최소 2 DPU)가 과도한 소규모 API 호출·Redshift SQL 실행에는 **0.0625 DPU의 Glue Python Shell**로 비용을 95% 이상 절감하며, 기존 Pandas/NumPy 기반 대용량 Python 데이터 과학 코드는 Spark 재작성 없이 **Glue for Ray**로 분산 실행한다.

### Glue Job Run Queuing (`JobRunQueuingEnabled`)
동일 Glue 잡이 이벤트 폭주로 `MaxConcurrentRuns` 할당량을 초과할 때 `ConcurrentRunsExceededException`으로 즉시 실패시키지 않고, 동시성 슬롯이 빌 때까지 안전하게 대기열(Queue)에 보관했다가 순차 실행하는 탄력적 운영 옵션.

### Dynamic Partition Overwrite (Spark)
`spark.conf.set("spark.sql.sources.partitionOverwriteMode", "dynamic")` 설정 후 `mode("overwrite")`로 저장할 때 S3 테이블 전체를 삭제하지 않고 **이번 배치 DataFrame에 존재하는 날짜 파티션만 정확히 덮어쓰는** 멱등성 및 백필 핵심 기법.

### Spark UI (Glue History Server)
Glue ETL 잡이 느리거나 OOM 실패할 때 드라이버/익스큐터 메모리 사용량, Stage별 Task 실행 시간 분포(Straggler/Data Skew 탐지), 셔플 읽기/쓰기 바이트, GC 시간을 시각적으로 심층 진단하는 도구.

### Amazon EventBridge Dead Letter Queue & Retry Policy
EventBridge Rule이 타깃(Lambda, Step Functions, SQS) 호출에 실패할 때 기본 최대 24시간(185회) 재시도한 후, 최종 실패 이벤트를 손실 없이 SQS DLQ로 보관해 추후 원인 수정 및 재처리할 수 있게 하는 복원력 설정.

### Canary / Blue-Green Pipeline Deployment
프로덕션 ETL 파이프라인 변경 시 즉시 전체 데이터를 덮어쓰지 않고 일부 파티션 또는 스테이징 버킷에서 신규 버전을 실행(Canary)해 Glue Data Quality 규칙과 결과 행 수를 검증한 뒤 전환하는 무사고 배포 전략.

---

## 4. 데이터 보안 · 거버넌스 · 네트워크 격리 (Domain 4)

### AWS Lake Formation
S3 데이터 레이크 위에 중앙 집중식 보안·거버넌스 계층을 제공해 Athena, Redshift Spectrum, EMR, Glue가 동일한 세밀한 권한(DB/테이블/컬럼/행/셀 단위)으로 데이터를 조회하게 하는 서비스. 임시 S3 자격 증명(**Credential Vending**)을 발급한다.

### LF-TBAC (Lake Formation Tag-Based Access Control)
테이블·컬럼마다 개별 사용자 권한을 부여(Named Resource)하는 대신 카탈로그 자산에 **LF-Tag**(`domain=sales`, `pii=true`)를 붙이고 IAM 역할에는 태그 조건식 권한만 부여해 신규 테이블 생성 시에도 권한이 자동 상속되는 대규모 확장형 모델.

### Lake Formation Data Filters (Row · Column · Cell-Level)
S3 데이터를 부서별로 복제하지 않고 단일 테이블에 대해 허용 행 조건(`region='KR'`)과 제외/포함 컬럼(`ssn` 제외)을 조합해 **행·열·셀 단위 접근 제어**를 집행하는 Lake Formation 객체. 사용자 IAM에서 직접 `s3:GetObject`를 제거해야 우회를 막을 수 있다.

### `IAMAllowedPrincipals` & Hybrid Access Mode
Lake Formation 초기 설정에서 `IAMAllowedPrincipals` 그룹에 Super 권한이 남아 있으면 세밀한 행/열 제어가 무력화되므로 이를 제거(Revoke)해야 한다. **Hybrid Access Mode**는 기존 IAM 기반 레거시 파이프라인을 중단 없이 점진적으로 Lake Formation으로 전환할 때 사용한다.

### Cross-Account Lake Formation Sharing (RAM + Resource Link)
AWS RAM을 통해 생산자 계정의 테이블 또는 LF-Tag 권한을 소비자 계정과 공유하고, 소비자 계정은 S3 복사 없이 **Resource Link(별칭)** 를 생성해 로컬 테이블처럼 조인·쿼리하는 멀티 계정 Data Mesh 표준 패턴. SSE-KMS 사용 시 소비자 계정에 `kms:Decrypt` 허용이 필수다.

### SSE-S3 vs SSE-KMS vs SSE-C
S3 서버 측 암호화 옵션. **SSE-S3**는 AWS 관리 기본 암호화(감사 로그 없음), **SSE-KMS**는 고객 관리형 키(CMK) 기반으로 CloudTrail 복호화 감사·키 정책·자동 회전 제어 가능, **SSE-C**는 매 요청 시 고객이 직접 암호화 키를 전달하는 방식이다.

### S3 Bucket Key
SSE-KMS 암호화된 S3 버킷에서 수백만 개 소형 파일을 읽고 쓸 때 버킷 단위 단기 데이터 키를 재사용해 **KMS API 호출 비용과 스로틀링을 최대 99% 절감**하는 필수 설정. 대규모 Parquet 데이터 레이크에서 KMS 요금 폭탄을 방지한다.

### `aws:SecureTransport` (전송 중 암호화 강제)
S3 버킷 정책이나 KMS 키 정책의 `Condition`에서 `{"Bool": {"aws:SecureTransport": "false"}}` 인 비암호화 HTTP 요청을 명시적 `Deny` 처리해 모든 클라이언트 통신이 HTTPS(TLS)만 사용하도록 강제하는 보안 패턴.

### AWS Glue Security Configuration
Glue 잡과 크롤러가 생성하는 **S3 출력 데이터, CloudWatch Logs, Job Bookmarks** 세 가지를 모두 지정한 KMS 키로 일괄 암호화하도록 강제하는 재사용 가능 보안 설정 프로필. Logs 암호화 시 KMS 키 정책에 CloudWatch Logs 서비스 주체 허용이 필요하다.

### Redshift RLS (Row-Level Security) & Dynamic Data Masking (DDM)
Lake Formation이 S3 외부 테이블을 보호하는 반면, Redshift 내부 로컬 테이블에 대해서는 **RLS(`CREATE RLS POLICY`)** 로 역할별 허용 행을 필터링하고 **DDM(`CREATE MASKING POLICY`)** 으로 권한 없는 사용자의 민감 컬럼을 조회 시점에 동적 마스킹(`***-1234`)한다.

### Salted Hash / HMAC vs Tokenization
PII 비식별화 기법. **Salted Hash / HMAC**은 레인보우 테이블 공격을 막으면서 동일 값 조인·집계가 가능한 비가역 변환이며, **토큰화(Tokenization)** 는 Token Vault 매핑을 통해 권한 있는 프로세스만 원본 복원이 가능한 가역 치환이다.

### AWS Secrets Manager vs SSM Parameter Store
DB 접속 비밀번호·API 키처럼 주기적 **자동 교체(Automatic Rotation)** 와 Glue/Redshift 네이티브 연동이 필요한 민감 자격 증명은 **Secrets Manager**에 저장하며, 일반 비비밀 설정 파라미터는 비용 효율적인 Parameter Store를 사용한다.

### Amazon Macie
ML과 패턴 식별자를 사용해 **S3 버킷 내 PII(주민번호, 신용카드, 건강정보) 및 노출된 AWS 키**를 자동 탐지·분류하고 퍼블릭/비암호화 버킷을 감시해 EventBridge/Security Hub 경보를 생성하는 보안 서비스. 직접 마스킹하지 않으므로 변환은 Glue/DataBrew가 담당한다.

### Amazon Comprehend (`DetectPiiEntities`)
S3 Parquet의 정형 컬럼이 아닌 **고객 상담 내역, 이메일, 리뷰 등 비정형 자연어 텍스트** 내부에 섞인 이름·전화번호·주소·계좌번호 등 PII 엔티티를 NLP로 식별하고 마스킹(`*`) 처리할 때 사용하는 관리형 AI 서비스.

### Amazon DataZone
기술적 Glue Data Catalog 위에 **비즈니스 용어집(Glossary), 데이터 품질·소유자 정보, 도메인·프로젝트 단위 게시 및 구독 승인 워크플로우**를 제공해 승인 시 Lake Formation/Redshift 접근 권한까지 자동 프로비저닝하는 엔터프라이즈 거버넌스 포털.

### AWS CloudTrail Data Events
기본 무료인 Management Events(인프라 변경)와 달리 S3 객체 읽기/쓰기(`s3:GetObject`, `PutObject`) 및 Lambda 호출 같은 **데이터 플레인(Data Plane) 행위**를 누락 없이 감사 기록하는 기능. 보안 포렌식 및 규제 감사에 필수적이다.

### AWS Config & Auto-Remediation
S3 퍼블릭 접근 허용, 비암호화 버킷, CloudTrail 비활성화 등 리소스 **구성 설정의 규정 준수 여부**를 지속 평가하고 위반 시 Systems Manager Automation을 통해 즉시 자동 교정(Remediation)하는 거버넌스 서비스.

### Data Lineage (OpenLineage / DataZone)
원천 데이터(Source)에서 다단계 ETL 변환을 거쳐 최종 대시보드 지표(Gold)에 이르기까지의 데이터 이동 및 변환 이력 계보. 규제 보고서 수치 검증(Auditability) 및 업스트림 스키마 변경 시 영향도(Impact Analysis) 분석에 사용된다.

### VPC Gateway Endpoint vs Interface Endpoint (PrivateLink)
프라이빗 서브넷에서 인터넷/NAT 없이 AWS 백본으로 통신하게 하는 엔드포인트. **S3와 DynamoDB**는 무료 **Gateway Endpoint**(라우팅 테이블 기반)를, **Glue, KMS, Secrets Manager, Kinesis, STS** 등은 **Interface Endpoint(PrivateLink, ENI 기반)** 를 사용한다.

### Glue VPC Network Connection & S3 Endpoint 트랩
Glue 잡이 프라이빗 VPC 내 RDS/Redshift/MSK에 접속하려면 VPC Connection이 필요하며, 이때 모든 트래픽이 VPC로 라우팅되므로 **같은 서브넷에 S3 VPC Gateway Endpoint(또는 NAT)와 Self-referencing All TCP 보안 그룹**이 없으면 S3 접근 타임아웃이 발생한다.

### Redshift Enhanced VPC Routing
Redshift의 `COPY`/`UNLOAD` 데이터 이동 트래픽이 AWS 공용 네트워크 경로를 우회하지 않고 반드시 고객 VPC 라우팅 테이블(VPC Endpoint, 방화벽, VPC Flow Logs 감사)만 통과하도록 강제하는 보안 옵션. S3 VPC Gateway Endpoint가 없으면 즉시 실패한다.

### `aws:ResourceOrgID` (Data Exfiltration Prevention)
S3 VPC Endpoint Policy나 IAM 정책 조건에 조직 ID(`aws:ResourceOrgID`)를 제한해 VPC 내부 침해된 인스턴스가 공격자의 외부 개인 AWS 계정 S3 버킷으로 기밀 데이터를 무단 반출(Data Exfiltration)하지 못하게 차단하는 통제 키.

### IAM Permission Boundaries & AWS Organizations SCP
**Permission Boundary**는 개발자가 새 IAM 역할을 생성할 때 권한 상승을 막는 최대 권한 상한선이며, **SCP(Service Control Policy)** 는 AWS Organizations 계정/OU 전체에 적용되는 예방적 가드레일(허용 상한 제한, 관리 계정은 예외)이다.

### S3 Block Public Access (Account-Level)
버킷 정책이나 ACL 설정 실수와 무관하게 AWS 계정 전체(또는 개별 버킷) 수준에서 퍼블릭 읽기/쓰기 노출을 최우선 순위로 원천 차단하는 예방적 보안 통제.

### S3 Access Points (액세스 포인트)
단일 공용 데이터 레이크 S3 버킷 정책 크기 한도(20 KB) 초과 및 관리 복잡성을 해결하기 위해 부서·애플리케이션·VPC별로 전용 엔드포인트 호스트 이름과 독립 접근 정책을 부여하는 S3 기능.

### AWS Clean Rooms
서로 다른 조직이나 파트너 기업(예: 유통사와 금융사)이 **각자의 원시 고객 데이터(PII)를 상대방에게 절대 공개하거나 복사하지 않고**, 암호화된 환경에서 공통 매칭 고객에 대한 SQL 조인·통계 분석만 수행하도록 지원하는 협업 분석 서비스.

### AWS KMS Key Policy & Multi-Region Key
KMS 고객 관리형 키(CMK)의 접근을 제어하는 리소스 정책(IAM 정책만으로 접근 불가하며 반드시 Key Policy 위임 필수). **Multi-Region Key**를 사용하면 리전 간 S3 복제(CRR) 또는 Redshift DR 복구 시 동일 키 ID로 암호화 데이터를 원활히 복호화할 수 있다.

### AWS QuickSight VPC Connection (Private Data Access)
BI 대시보드 서비스인 Amazon QuickSight가 공용 인터넷을 거치지 않고 프라이빗 VPC 서브넷 내부에 배치된 Redshift, RDS, Aurora, OpenSearch, Athena(PrivateLink)에 ENI를 통해 사설 통신으로 직접 쿼리하게 하는 보안 연결 구성.

### AWS Audit Manager & Compliance Retention
HIPAA, PCI-DSS, GDPR, SOC 2 등 규제 감사에 필요한 CloudTrail, AWS Config, Security Hub, Lake Formation 증빙 자료를 자동 수집해 감사 보고서로 패키징하는 거버넌스 서비스.

### AWS IAM Identity Center (구 AWS SSO) & Lake Formation 통합
조직 내 사용자·그룹(Okta, Azure AD 등 외부 IdP 연동)에게 임시 자격 증명을 발급하고, Amazon QuickSight, DataZone, Athena 사용자가 개별 IAM 사용자 생성 없이도 통합 로그인으로 Lake Formation 행/열 권한을 적용받게 하는 표준 인증 계층.

### KMS `kms:ViaService` Condition Key
사용자가 AWS 서비스(예: S3 또는 Redshift)를 통해서만 특정 KMS CMK를 사용해 복호화하도록 허용하고, 동일 사용자가 직접 `aws kms decrypt` CLI를 호출해 로컬로 평문을 빼내는 것을 막는 세밀한 KMS 키 정책 조건 키.

### S3 Presigned URL (임시 서명 URL)
S3 버킷을 퍼블릭으로 열지 않고도 특정 시간(예: 15분) 동안만 지정된 객체의 다운로드(`GetObject`) 또는 업로드(`PutObject`)를 허용하는 임시 서명 URL. 외부 파트너에게 대용량 리포트 1회성 다운로드를 제공할 때 유용하다.

### VPC Flow Logs (네트워크 트래픽 감사)
Redshift Enhanced VPC Routing, Glue Network Connection, MSK 브로커가 속한 VPC/서브넷/ENI 수준에서 수락(`ACCEPT`) 및 거부(`REJECT`)된 IP 트래픽 메타데이터를 CloudWatch Logs나 S3로 수집해 네트워크 격리 위반이나 보안 그룹 차단을 진단하는 로그.

### AWS Security Hub (중앙 보안 태세 통합)
Amazon Macie(PII 탐지), AWS Config(규정 위반), GuardDuty(이상 S3 접근 탐지)에서 발생한 보안 발견 사항(Findings)을 ASFF 표준 포맷으로 단일 대시보드에 집계하고 EventBridge 자동 교정 워크플로우로 연결하는 허브.

### Amazon GuardDuty S3 Protection
CloudTrail S3 Data Events를 실시간 머신러닝으로 분석해 비정상적인 대량 객체 다운로드(Data Exfiltration), Tor IP에서의 접근, 비정상 API 호출 패턴 등 데이터 레이크 침해 징후를 탐지하는 위협 탐지 기능.

### AWS Resource Access Manager (RAM)
AWS 계정 간에 리소스(Lake Formation 카탈로그/LF-Tag, VPC 서브넷, Glue/DataZone 자산)를 물리적 복제 없이 안전하게 공유할 수 있게 하는 중앙 공유 인프라 서비스. Organization 전체 또는 OU 단위 자동 공유를 지원한다.
