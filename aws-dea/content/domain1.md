# Domain 1: Data Ingestion and Transformation (34%)

> **출제 비중**: 34% (DEA-C01 최다 비중 도메인 · 2,000문항 CBT 중 680문항)  
> **핵심 역량**: 배치/스트리밍/CDC/SaaS 데이터 수집 패턴 설계, 서버리스·분산 ETL 변환, 오픈 테이블 포맷(Iceberg/Hudi/Delta) 및 스키마 진화 처리

Domain 1은 전체 시험의 **3분의 1 이상(34%)**을 차지하는 가장 중요한 영역입니다. 다양한 원천 시스템(IoT, 클릭스트림, 운영 RDBMS, SaaS, 온프레미스 스토리지)에서 데이터를 손실 없이 수집해 데이터 레이크(S3) 및 웨어하우스(Redshift)로 정제·변환하는 전 과정을 다룹니다.

---

## 1.1 실시간 스트리밍 수집 (Kinesis · Firehose · MSK · Managed Flink)

### 1.1.1 Amazon Kinesis Data Streams (KDS) 아키텍처 심층 분석

Amazon Kinesis Data Streams는 초당 수십만~수백만 건의 레코드를 **1초 미만(Sub-second)** 지연으로 수집하고, 여러 소비자(Consumer) 애플리케이션이 독립적으로 병렬 처리할 수 있게 하는 실시간 스트리밍 백본입니다.

- **샤드(Shard) 용량 단위 (필수 암기 수치)**:
  - **쓰기(Ingestion) 한도**: 샤드당 **1 MB/초** 또는 **1,000 records/초** (먼저 도달하는 기준 적용). 초과 시 `ProvisionedThroughputExceededException` 발생.
  - **읽기(Egress) 한도**:
    - **표준 소비자(Shared Fan-Out)**: 샤드당 **2 MB/초**를 해당 스트림을 구독하는 모든 소비자가 공유 (`GetRecords` 폴링). 소비자가 3개 이상 늘어나면 대역폭 경합으로 지연 발생.
    - **향상된 팬아웃(Enhanced Fan-Out, EFO)**: 소비자마다 HTTP/2 기반 **전용 2 MB/초** 푸시 파이프 제공 (지연 ~70ms 수준으로 단축). 다수 소비자가 동시에 실시간 처리할 때 필수 선택.
  - **레코드 최대 크기**: **1 MB** (초과 시 Claim Check 패턴으로 S3에 본문 저장 후 KDS에는 S3 URI만 전송).
  - **데이터 보관 기간(Retention)**: 기본 24시간, 최대 **365일(1년)** 연장 가능 (장애 시 과거 이벤트 재생·재처리 지원).

- **용량 모드 비교: Provisioned vs On-Demand**:

| 비교 항목 | Provisioned 모드 | On-Demand 모드 |
| :--- | :--- | :--- |
| **샤드 관리** | 사용자가 샤드 수를 직접 지정·분할(`SplitShard`)/병합(`MergeShards`) | AWS가 트래픽(지난 30일 피크 기준)에 맞춰 **샤드 자동 확장/축소** |
| **초기 처리량** | 지정 샤드 수 × 1 MB/s | 기본 4 MB/s 쓰기부터 시작해 최대 **200 MB/s**까지 자동 확장 |
| **최적 시나리오** | 트래픽이 예측 가능하고 일정한 24x7 워크로드 (비용 최저) | 갑작스러운 스파이크, 예측 불가 워크로드, 운영 오버헤드 최소화 |
| **주의할 함정** | 급격한 트래픽 폭증 시 자동 스케일링이 없으면 스로틀링 발생 | 단일 PartitionKey 쏠림(**Hot Shard**)은 On-Demand도 해결 못함 |

- **Hot Shard(핫 샤드) 방지 전략**:
  - KDS는 레코드의 `PartitionKey` 해시값(MD5)에 따라 특정 샤드에 할당합니다. `country='KR'`처럼 카디널리티가 낮은 키를 쓰면 전체 트래픽이 단 1개 샤드로 몰려 스로틀링이 납니다.
  - **해결책**: `user_id`, `device_uuid` 등 고유성이 높은 키를 사용하거나, 키 뒤에 난수 접미사(`KR#01`~`KR#99`)를 붙이거나, 프로듀서에서 `PutRecords` 배치 전송 + 지수 백오프(Exponential Backoff with Jitter)를 구현합니다.
  - **모니터링 필수 지표**: `WriteProvisionedThroughputExceeded`, `ReadProvisionedThroughputExceeded`, **`IteratorAgeMilliseconds`** (소비자 처리 지연 지표; 계속 증가하면 소비자 스케일 아웃 필요).

### 1.1.2 Amazon Data Firehose (구 Kinesis Data Firehose)

Amazon Data Firehose는 샤드 관리나 소비자 애플리케이션 코드 작성 없이 스트림 데이터를 S3, Redshift, OpenSearch, Splunk, HTTP 엔드포인트, **Apache Iceberg 테이블** 등으로 자동 전달하는 **완전관리형 준실시간(Near Real-Time) 전송 서비스**입니다.

- **핵심 동작 메커니즘**:
  - **버퍼링 조건**: Buffer Size(**1~128 MB**, Parquet 변환 시 최소 64 MB 권장) 또는 Buffer Interval(**60~900초**, 최신 동적 조절 제외 일반 최소 60초) 중 **먼저 도달하는 조건**으로 목적지에 파일을 플러시합니다.
  - **인라인 변환 & 포맷 변환**:
    - AWS Lambda 함수를 연결해 레코드 정제·필터링·보강 가능 (단, Lambda 변환 결과 크기 제한 6 MB 및 타임아웃 주의).
    - **별도 Glue ETL 없이** JSON 입력을 **Apache Parquet 또는 ORC**로 즉시 변환(Glue Data Catalog 테이블 스키마 참조)하여 S3에 저장 가능 — **비용 효율적 레이크 적재 시험 빈출 정답!**
  - **동적 파티셔닝(Dynamic Partitioning)**: JSON 레코드 내부 필드(예: `customer_id`, `event_type`, `date`)를 파싱해 S3 프리픽스(`year=!{timestamp:yyyy}/type=!{partitionKeyFromQuery:event_type}/`)로 실시간 분류 적재합니다.
  - **오류 처리**: 변환 실패 또는 전송 실패 레코드는 사용자가 지정한 S3 Error Prefix(`errors/`)로 자동 백업됩니다 (SQS DLQ가 아님에 주의).

> [!TIP]
> **시험 핵심 구분 — KDS vs Firehose**:
> - "소비자가 3개 이상이고, 1초 미만 초저지연이 필요하며, 7일 전 데이터를 다시 읽어야 한다" → **Kinesis Data Streams (EFO)**
> - "최소 운영 부담으로 스트림을 받아 JSON→Parquet 변환 후 1~5분 내 S3 또는 Redshift로 자동 적재" → **Amazon Data Firehose**

### 1.1.3 Amazon MSK (Managed Streaming for Apache Kafka) & MSK Connect

기존 온프레미스 Apache Kafka 생태계를 AWS로 옮기거나 오픈소스 표준 프로토콜이 필수일 때 선택합니다.

- **MSK 배포 옵션 비교**:
  - **MSK Provisioned**: 브로커 인스턴스 유형(예: `kafka.m5.large`), 브로커 수, EBS 스토리지, AZ(2 또는 3 AZ)를 직접 구성. **Tiered Storage**를 켜면 로컬 EBS 외에 S3로 오래된 세그먼트를 오프로드해 무제한에 가까운 비용 효율적 장기 보관이 가능합니다.
  - **MSK Serverless**: 클러스터 용량 계획과 파티션 리밸런싱 없이 워크로드에 따라 컴퓨트·스토리지를 자동 스케일링. 단, 프로토콜/클러스터 구성 세부 튜닝 제약 존재.
- **MSK Connect**: 코드 작성 없이 Kafka Connect 호환 커넥터(예: **Debezium CDC**, S3 Sink, OpenSearch Sink)를 서버리스로 자동 스케일링 실행합니다.
- **KDS vs MSK 선택 기준**:

| 판단 기준 | Amazon Kinesis Data Streams | Amazon MSK |
| :--- | :--- | :--- |
| **프로토콜 / 생태계** | AWS 독자 API (KPL/KCL, AWS SDK) | 표준 **Apache Kafka 프로토콜** (기존 Kafka 앱 무수정 이관) |
| **레코드 최대 크기** | 1 MB 고정 | 기본 1 MB, 설정으로 **수십 MB** 확장 가능 |
| **정확히 한 번(EOS)** | 소비자 측 멱등성/체크포인트 구현 필요 | Kafka 트랜잭션 기반 **Exactly-Once Semantics** 네이티브 지원 |
| **네트워크/운영** | 퍼블릭/VPC Endpoint 서버리스 | VPC 프라이빗 서브넷 배치, 브로커/토픽/파티션 관리 필요 |

### 1.1.4 Amazon Managed Service for Apache Flink (구 Kinesis Data Analytics)

KDS나 MSK에서 유입되는 무한 스트림에 대해 **상태 기반(Stateful) 연속 분석**을 수행할 때 사용합니다.

- **왜 Lambda가 아니라 Managed Flink인가?**:
  - Lambda는 호출 간 상태(State)를 메모리에 유지할 수 없는 Stateless 컴퓨트입니다. 따라서 "최근 5분간 동일 IP에서 로그인 실패 10회 이상 탐지", "두 스트림(주문 + 결제)을 1분 윈도우 내 조인", "세션 윈도우 기반 사용자 여정 집계"는 Lambda 단독으로 구현이 복잡합니다.
  - Managed Flink는 **Tumbling / Sliding / Session Window**, **Watermark 기반 지연 도착 데이터(Late-arriving Data) 처리**, **RocksDB 상태 백엔드 + S3 체크포인트/스냅샷 복구**, **KPU(Kinesis Processing Unit) 오토스케일링**을 네이티브로 제공합니다.

---

## 1.2 DB 마이그레이션 · SaaS · 하이브리드 파일 수집

### 1.2.1 AWS DMS (Database Migration Service) — Full Load + CDC 패턴

운영 중인 RDBMS(PostgreSQL, MySQL, Oracle, SQL Server 등)의 데이터를 운영 부하를 최소화하면서 S3 데이터 레이크나 Redshift로 지속 복제할 때 사용합니다.

- **3가지 작업(Task) 모드**:
  1. **Full Load (전체 적재)**: 소스 테이블 전체 스냅샷을 1회 추출.
  2. **CDC Only (변경 데이터 캡처)**: 특정 LSN/SCN/Binlog 위치부터 변경분만 지속 스트리밍.
  3. **Full Load and CDC (가장 빈번한 시험 시나리오)**: 초기 전체 적재 후, 적재 중 발생한 변경분까지 끊김 없이(Zero/Minimal Downtime) 지속 복제.
- **DMS CDC → S3 타깃 출력 구조 및 함정**:
  - Full Load 파일(`LOAD00000001.parquet`)에는 Op 컬럼이 없거나 기본 적재 형태이며, 이후 CDC 파일(`20261222-080000123.parquet`)에는 **`Op` 컬럼(`I`=Insert, `U`=Update, `D`=Delete)** 과 타임스탬프가 포함됩니다.
  - **핵심 후속 처리**: S3에 쌓인 CDC 파일들을 그대로 Athena로 조회하면 동일 PK 행이 여러 개 중복 출력됩니다! 따라서 **Glue ETL / Iceberg `MERGE INTO` / Hudi Upsert** 또는 Redshift 스테이징 `MERGE`를 통해 최신 상태로 병합(Compaction)해야 합니다.
  - **사전 요구사항**: 소스 DB에서 PostgreSQL `logical replication`(`wal_level=logical`), MySQL `binlog_format=ROW`, Oracle `Supplemental Logging` 활성화가 필수입니다. 또한 복잡한 DDL·저장 프로시저 이종 변환(예: Oracle → Redshift/Aurora)에는 **AWS Schema Conversion Tool(AWS SCT)** 를 함께 사용해야 합니다.
  - **모니터링 지표**: `CDCLatencySource`(소스→DMS 지연) 및 **`CDCLatencyTarget`**(DMS→타깃 적용 지연).

### 1.2.2 Amazon AppFlow vs Custom API Lambda

- **Amazon AppFlow**: Salesforce, SAP(ODP/OData), ServiceNow, Zendesk, Marketo, Slack, Google Analytics 등 엔터프라이즈 SaaS와 AWS(S3, Redshift, EventBridge) 간 **양방향 노코드 통합**을 제공합니다.
  - OAuth 토큰 자동 갱신, API 레이트 리밋 자동 백오프, 페이지네이션 처리, 필드 매핑/필터링/PII 마스킹, AWS PrivateLink 기반 사설 통신을 기본 지원합니다.
  - **시험 정답 패턴**: "외부 SaaS(Salesforce 등)에서 매일 증분 데이터를 코드 작성 없이 최소 운영 부담으로 S3/Redshift로 가져와야 한다" → **Amazon AppFlow** (EventBridge/Lambda로 REST API 직접 호출·폴링하는 선지는 오답).

### 1.2.3 하이브리드 파일 전송 (DataSync vs Transfer Family vs Snow Family)

| 서비스 | 전송 방향 및 프로토콜 | 최적 유스케이스 | 핵심 제약 / 시험 포인트 |
| :--- | :--- | :--- | :--- |
| **AWS DataSync** | 온프레미스 **NFS / SMB / HDFS / Object Storage** ↔ AWS S3 / EFS / FSx | 사내 데이터센터의 수십~수백 TB 파일 및 기존 Hadoop HDFS 데이터를 전용 병렬 프로토콜로 고속 동기화 | 온프레미스 **DataSync Agent VM** 배포 필요, 대역폭 제한(Throttling) 및 체크섬 무결성 검증 지원 |
| **AWS Transfer Family** | 외부 B2B 파트너 **SFTP / FTPS / FTP / AS2** → S3 / EFS | 거래처가 기존 SFTP 클라이언트 설정을 바꾸지 않고 파일을 업로드하도록 서버리스 SFTP 엔드포인트 제공 | 관리형 워크플로우(Managed Workflows)로 파일 도착 후 자동 복호화·태깅·Step Functions 트리거 가능 |
| **AWS Snowball Edge** | 오프라인 물리 어플라이언스 (80 TB / 210 TB) | 인터넷 회선이 느리거나(수 Mbps) 완전 단절(Air-gapped) 환경에서 수백 TB~PB 초기 대량 이관 | 100 Mbps 회선으로 100 TB 전송 시 100일 이상 걸리는 계산형 문제에서 오프라인 이관 정답 |

### 1.2.4 S3 Event Notifications + SQS 백프레셔 완충 패턴

```text
[S3 버킷 업로드] ──▶ [S3 Event Notifications] ──▶ [Amazon SQS (+ DLQ)] ──▶ [Lambda / Step Functions]
                         (또는 EventBridge)           (폭주 트래픽 완충)       (Reserved Concurrency 제어)
```

- **왜 S3 → Lambda 직접 연결 대신 중간에 SQS를 두는가?**:
  - 수만 개의 소형 파일이 동시에 업로드되면 Lambda 동시성이 폭발해 다운스트림 DB(RDS/Redshift) 연결 한도를 초과하거나 계정 동시성 한도(기본 1,000)에 걸려 스로틀링이 납니다.
  - **SQS**를 버퍼로 두고 Lambda의 `ReservedConcurrentExecutions` 또는 EventBridge Pipes `BatchSize`를 제어하면 안정적인 백프레셔(Backpressure)가 유지되며, 반복 실패 레코드는 **DLQ(Dead Letter Queue)** 로 안전하게 격리됩니다.
  - 또한 S3 Event Notifications 자체를 **Amazon EventBridge**로 활성화하면 동일 객체 이벤트를 여러 타깃(Step Functions + Glue + SNS + SQS)으로 필터링해 팬아웃할 수 있습니다.

---

## 1.3 서버리스 · 분산 ETL 변환 (AWS Glue · EMR · Lambda)

### 1.3.1 AWS Glue ETL 핵심 메커니즘: DynamicFrame & Job Bookmarks

AWS Glue는 Apache Spark 기반의 완전관리형 서버리스 ETL 서비스입니다. 시험에서는 순수 Spark와의 차이점인 **DynamicFrame**, **Job Bookmarks**, **워커 사이징**, **Pushdown Predicate**가 단골 출제됩니다.

#### (1) DynamicFrame vs Spark DataFrame
- **DynamicFrame**: 각 레코드가 자체 스키마를 가질 수 있어 JSON처럼 행마다 필드 타입이 다르거나(예: `price`가 어떤 행은 `int`, 어떤 행은 `string`) 중첩 배열이 있는 반정형 데이터 처리에 특화되어 있습니다.
  - `ResolveChoice`: 타입 충돌 해결 전략 제공
    - `make_struct`: 혼재된 타입을 구조체(`{int: 10, string: "10"}`)로 보존 (데이터 손실 없음)
    - `cast:double` / `cast:string`: 특정 단일 타입으로 강제 형변환
    - `project:int`: 지정 타입 외의 값은 `null`로 처리
    - `make_cols`: 타입별로 별도 컬럼(`price_int`, `price_string`) 분리
  - `Relationalize`: 깊게 중첩된 JSON 배열 구조를 S3/Redshift에 적재 가능한 여러 관계형 테이블(FK 연결)로 자동 평탄화합니다.
- **DataFrame 전환 (`.toDF()` / `DynamicFrame.fromDF()`)**:
  - 복잡한 Spark SQL 윈도우 함수(`ROW_NUMBER() OVER (...)`), 고급 조인 최적화(Broadcast Join), MLlib 연동이 필요할 때는 `.toDF()`로 Spark DataFrame으로 변환해 처리한 뒤 다시 저장합니다.

```python
# AWS Glue PySpark: DynamicFrame + Pushdown Predicate + ResolveChoice + Bookmark 예시
import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job

args = getResolvedOptions(sys.argv, ["JOB_NAME"])
sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args["JOB_NAME"], args)

# 1. Pushdown Predicate로 S3 특정 파티션만 선별 로딩 (전체 스캔 방지)
# 2. transformation_ctx는 Job Bookmark 상태 추적용 고유 식별자 (필수!)
dyf = glueContext.create_dynamic_frame.from_catalog(
    database="sales_raw_db",
    table_name="events",
    push_down_predicate="year=='2026' and month=='12'",
    transformation_ctx="source_events_ctx"
)

# 스키마 타입 충돌 해결 (amount 컬럼을 double로 통일)
resolved_dyf = ResolveChoice.apply(
    frame=dyf,
    specs=[("amount", "cast:double")],
    transformation_ctx="resolve_amount_ctx"
)

# Spark DataFrame으로 변환 후 중복 제거 및 파티션 축소(Small File 방지)
df = resolved_dyf.toDF().dropDuplicates(["event_id"])
df.coalesce(4).write.mode("append").partitionBy("year", "month").parquet("s3://lake-silver/events/")

# Bookmark 상태 커밋 (이 줄이 없으면 다음 실행 시 증분 상태가 저장되지 않음!)
job.commit()
```

#### (2) AWS Glue Job Bookmarks 동작 원리 & 주의사항
- **목적**: 별도의 상태 DB(DynamoDB 등)를 직접 구축하지 않고도 **이미 처리한 데이터를 건너뛰고 신규 데이터만 증분 처리(Incremental Processing)** 하도록 Glue가 체크포인트 상태를 자동 저장합니다.
- **대상 소스**:
  - **S3**: 파일의 `LastModified` 타임스탬프를 추적합니다. (주의: 과거 파일을 수정/덮어쓰기하면 타임스탬프가 갱신되어 재처리될 수 있으며, S3에서 파일 타임스탬프가 역전되면 누락 가능).
  - **JDBC (RDBMS)**: 오름차순/내림차순으로 단조 증가하는 Bookmark Key 컬럼(예: `updated_at` 또는 auto-increment `id`)을 지정해야 동작합니다.
- **필수 조건 2가지**:
  1. 잡 설정에서 `--job-bookmark-option job-bookmark-enable` 활성화.
  2. 코드 내 모든 소스/싱크 변환에 고유한 `transformation_ctx` 전달 + 스크립트 마지막에 **`job.commit()`** 호출.
- **재처리(Rewind/Reset)**: 특정 일자로 되돌려 다시 처리하려면 콘솔/CLI에서 Bookmark를 **Reset**하거나 특정 과거 시점(Run ID)으로 **Rewind**할 수 있습니다.

### 1.3.2 AWS Glue 워커 사이징 · Auto Scaling · Glue Flex

| 워커 유형 / 실행 옵션 | 스펙 (DPU / vCPU / RAM / Disk) | 최적 워크로드 및 시험 출제 포인트 |
| :--- | :--- | :--- |
| **G.1X** (기본 권장) | 1 DPU · 4 vCPU · **16 GB RAM** · 94 GB 디스크 | 일반적인 ETL, 데이터 정제, 표준 조인 워크로드 |
| **G.2X** | 2 DPU · 8 vCPU · **32 GB RAM** · 138 GB 디스크 | **Executor OOM(Out of Memory)** 발생, 대규모 셔플, ML 변환, Glue Streaming |
| **G.4X / G.8X** | 4/8 DPU · 64/128 GB RAM | 초대용량 메모리 집약적 셔플 및 다중 대용량 테이블 조인 |
| **Auto Scaling** | 유휴 워커 자동 반납 및 피크 시 자동 증설 | 데이터 크기가 매 실행마다 크게 변할 때 유휴 DPU 과금 방지 (최대 워커 상한 지정 가능) |
| **Glue Flex 실행** | 스페어 컴퓨팅 용량 활용 (**최대 35% 비용 절감**) | 새벽 일괄 리포트, 비긴급 백필, SLA가 유연한 테스트/배치 작업 (엄격한 실시간 SLA에는 부적합) |

### 1.3.3 Amazon EMR (on EC2 · on EKS · Serverless) vs AWS Glue vs Lambda

- **AWS Lambda (경량 변환)**:
  - **한계**: 최대 실행 시간 **15분**, 메모리 최대 **10 GB**, `/tmp` 임시 스토리지 최대 **10 GB**.
  - **적합**: 단건 JSON 스키마 변환, Firehose 인라인 레코드 보강, 파일 유효성 검사, 100 MB 미만 소형 파일 처리.
- **AWS Glue**:
  - 서버리스, 시작 지연 수초~수십초(Glue 4.0+ 기준 매우 빠름), Glue Data Catalog/Lake Formation 네이티브 통합. PySpark/Scala/Python Shell 지원.
- **Amazon EMR**:
  - **EMR on EC2**: EC2 Spot/RI 인스턴스 조합 극한 비용 최적화, **Transient Cluster**(작업 완료 시 자동 종료 Step 실행) 패턴으로 대규모 배치 비용 절감, 커스텀 OS/C++ 바이너리/HBase/Presto/Trino/Flink 등 오픈소스 풀 제어.
  - **EMR on EKS**: 기존 Kubernetes(EKS) 클러스터에서 마이크로서비스와 Spark 잡 컴퓨팅 풀을 통합 공유할 때 선택.
  - **EMR Serverless**: 클러스터 프로비저닝·사이징 관리 없이 오픈소스 Spark/Hive 버전을 그대로 실행하고 싶을 때 선택.

---

## 1.4 오픈 테이블 포맷 & 스키마 진화 (Iceberg · Hudi · Delta Lake)

전통적인 S3 + Hive 스타일 Parquet 데이터 레이크는 **행 단위 `UPDATE`/`DELETE`가 불가능**(파티션 전체 파일을 다시 써야 함), **동시 쓰기 시 읽기 일관성 깨짐(Dirty Read)**, **과거 시점 롤백 불가**라는 치명적 한계가 있었습니다. 이를 해결하는 것이 오픈 테이블 포맷(Open Table Formats)입니다.

### 1.4.1 3대 오픈 테이블 포맷 비교 (DEA-C01 빈출)

| 기능 / 특성 | **Apache Iceberg** (AWS 전략적 주력) | **Apache Hudi** | **Delta Lake** |
| :--- | :--- | :--- | :--- |
| **핵심 강점** | **Hidden Partitioning**, **Partition Evolution**, 폭넓은 AWS 네이티브 통합 | **CDC 고속 Upsert** (`MoR` / `CoW`), Record-level Index, 증분 Pull | Databricks/Spark 네이티브 트랜잭션 로그 (`_delta_log`) |
| **AWS 네이티브 지원** | Athena, Redshift(읽기/쓰기), **Firehose 직접 쓰기**, Glue, EMR, S3 Tables | Glue, EMR, Athena(읽기), DMS CDC 후처리 | Glue, EMR, Athena(읽기) |
| **파티션 변경** | **Partition Evolution**: 기존 데이터 재작성 없이 파티션 규칙(예: 월→일) 변경 가능 | 파티션 변경 시 재적재 필요 | 파티션 변경 시 재작성 필요 |
| **업데이트 모델** | Copy-on-Write 및 Merge-on-Read(Position/Equality Delete) | **CoW**(읽기 빠름) vs **MoR**(쓰기 빠름, 비동기 Compaction) | CoW 및 Deletion Vectors |

### 1.4.2 Apache Iceberg 실전 핵심 개념
1. **Hidden Partitioning (숨겨진 파티셔닝)**:
   - 기존 Hive 테이블에서는 `event_ts` 컬럼 외에 `year`, `month`, `day` 파생 컬럼을 테이블에 억지로 추가해야 했고, 사용자가 SQL에 `WHERE year='2026'`을 안 적고 `WHERE event_ts >= '2026-12-01'`만 쓰면 전체 풀 스캔이 발생했습니다.
   - Iceberg는 `PARTITIONED BY (day(event_ts))`로 정의해 물리적으로 일별 폴더로 저장하면서도, SQL에서는 `WHERE event_ts >= TIMESTAMP '2026-12-01 00:00:00'`만 써도 자동으로 파티션 프루닝을 수행합니다!
2. **ACID 트랜잭션 & GDPR 행 삭제 (`DELETE` / `MERGE INTO`)**:
   - 특정 `customer_id`의 개인정보를 삭제(Right to be Forgotten)할 때 전체 데이터 레이크를 재작성할 필요 없이 `DELETE FROM iceberg_db.users WHERE customer_id = 'C123'` 한 줄로 원자적 스냅샷을 생성합니다.
3. **Time Travel (시간 여행 쿼리)**:
   - 잘못된 ETL 배치가 반영되었을 때 `SELECT * FROM tbl FOR TIMESTAMP AS OF TIMESTAMP '2026-12-22 06:00:00'` 또는 특정 `VERSION AS OF <snapshot_id>`로 과거 스냅샷을 조회·롤백합니다.
4. **필수 유지보수 (`OPTIMIZE` & `VACUUM`)**:
   - 빈번한 Iceberg 스트리밍 쓰기(Firehose 등)는 작은 Parquet 파일과 Delete 파일을 누적시키므로, 주기적으로 **`OPTIMIZE tbl REWRITE DATA USING BIN_PACK`** (Compaction)과 **`VACUUM tbl`** (만료 스냅샷·고아 파일 정리)를 스케줄링해야 합니다.

### 1.4.3 AWS Glue Schema Registry vs Glue Data Catalog

- **Glue Data Catalog**: S3/JDBC/Redshift 테이블의 **정적/배치 스키마 메타스토어** (테이블명, 컬럼, 파티션, S3 경로).
- **Glue Schema Registry**: Kinesis/MSK/Flink/Lambda 등 **스트리밍 메시지의 스키마 버전 및 호환성 계약**을 실시간 검증.
  - 지원 포맷: **Apache Avro, JSON Schema, Protobuf**.
  - **호환성 모드(Compatibility Modes)**:
    - `BACKWARD`: 새 스키마(소비자)가 이전 스키마 데이터를 읽을 수 있음 (기본값; 선택적 필드 추가·필드 삭제 허용).
    - `FORWARD`: 이전 스키마(소비자)가 새 스키마 데이터를 읽을 수 있음 (필드 추가·선택적 필드 삭제 허용).
    - `FULL`: `BACKWARD` + `FORWARD` 모두 만족 (기본값이 있는 선택적 필드 추가/삭제만 허용).
    - `NONE`: 호환성 검사 안 함.
  - **전송 효율**: 프로듀서는 레코드마다 거대한 스키마 JSON을 매번 붙이지 않고 **18바이트 헤더(Schema Version ID UUID)** 만 포함해 직렬화하므로 네트워크 대역폭을 절약합니다.

---

## 1.5 실전 아키텍처 심화: CDC · 스트리밍 · Glue CLI/SQL 레시피

### 1.5.1 AWS DMS CDC → S3 → Apache Iceberg 실시간 레이크하우스 패턴

실무와 DEA-C01 시험에서 가장 빈번히 등장하는 엔드투엔드 파이프라인 중 하나는 **운영 DB 변경분을 무중단으로 S3 Iceberg 테이블에 Upsert**하는 구조입니다.

```text
[Aurora / RDS PostgreSQL]
   │ (WAL Logical Replication)
   ▼
[AWS DMS (Full Load + CDC)] ──▶ [S3 Bronze/CDC Prefix (Parquet: Op=I/U/D)]
                                        │
                                        ▼ (Glue Streaming / Spark Structured Streaming)
                                [S3 Gold: Apache Iceberg 테이블]
                                  (MERGE INTO ... WHEN MATCHED DELETE/UPDATE)
```

1. **초기 적재(Full Load) 최적화**:
   - 대용량 테이블(수억 건)을 DMS로 한 번에 옮길 때는 `MaxFullLoadSubTasks`(최대 49)와 **Parallel Load**(범위 또는 파티션별 병렬 스레드)를 켜서 초기 스냅샷 추출 시간을 단축합니다.
   - `LOB(Large Object)` 컬럼이 있으면 `FullLobMode` 대신 크기를 제한하는 **`LimitedLobMode`**(예: `LobMaxSize=32 KB`)를 사용해야 메모리 부족과 복제 지연이 발생하지 않습니다.
2. **CDC 변경분 S3 적재 규칙 (`extraConnectionAttributes`)**:
   - `dataFormat=parquet;cdcInsertsAndUpdates=true;cdcPath=cdc_data;addColumnName=true;timestampColumnName=cdc_commit_ts;` 옵션을 통해 파케이 포맷과 커밋 타임스탬프를 함께 기록합니다.
3. **Iceberg `MERGE INTO` 멱등적 반영 SQL (Athena / Spark SQL)**:

```sql
MERGE INTO gold_db.orders AS target
USING (
    -- 동일 배치 내 같은 order_id에 여러 변경이 있으면 가장 최신 cdc_commit_ts만 선택
    SELECT * FROM (
        SELECT *,
               ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY cdc_commit_ts DESC) AS rn
        FROM bronze_db.orders_cdc_staging
    ) WHERE rn = 1
) AS src
ON target.order_id = src.order_id
WHEN MATCHED AND src.Op = 'D' THEN DELETE
WHEN MATCHED AND src.Op IN ('U', 'I') THEN UPDATE SET
    amount = src.amount,
    status = src.status,
    updated_at = src.cdc_commit_ts
WHEN NOT MATCHED AND src.Op != 'D' THEN INSERT (order_id, customer_id, amount, status, updated_at)
VALUES (src.order_id, src.customer_id, src.amount, src.status, src.cdc_commit_ts);
```

> [!WARNING]
> **시험 함정 — 동일 배치 내 중복 PK 변경(`Cardinality Violation`)**:
> 짧은 배치 주기(예: 5분) 동안 한 주문(`order_id=999`)이 `INSERT` 후 즉시 `UPDATE`되면 스테이징 테이블에 같은 PK가 2행 이상 들어옵니다. `ROW_NUMBER() OVER (PARTITION BY pk ORDER BY commit_ts DESC) = 1`로 최신 1건만 추리지 않고 바로 `MERGE INTO`를 실행하면 Spark/Athena에서 **"MERGE statement matched multiple source rows"** 오류가 발생합니다!

### 1.5.2 Kinesis 샤드 용량 산정 & 프로듀서/컨슈머 코드 패턴

시험에서 정량 계산 문제가 나오면 아래 공식을 그대로 대입합니다.

- **쓰기 샤드 수 계산 공식**:
  $$\text{Shards}_{\text{write}} = \max\left(\left\lceil \frac{\text{Total KB/s}}{1024} \right\rceil,\; \left\lceil \frac{\text{Records/s}}{1000} \right\rceil\right)$$
  - **예시 1**: 초당 2,500개 레코드, 레코드당 10 KB → 데이터량 $= 25{,}000\text{ KB/s} \approx 24.4\text{ MB/s}$ ($\lceil 24.4 \rceil = 25$ 샤드), 레코드 수 $= \lceil 2500/1000 \rceil = 3$ 샤드 → **최소 25 샤드 필요**.
  - **예시 2**: 초당 4,500개 레코드, 레코드당 100 Bytes → 데이터량 $= 450\text{ KB/s}$ ($\lceil 0.44 \rceil = 1$ 샤드), 레코드 수 $= \lceil 4500/1000 \rceil = 5$ 샤드 → **최소 5 샤드 필요** (레코드 수 한도가 먼저 걸림!).
- **KPL (Kinesis Producer Library) Aggregation vs `PutRecords`**:
  - 100 Bytes짜리 소형 IoT 이벤트를 단건 `PutRecord`로 쏘면 레코드 수 한도(1,000 rec/s)에 금방 걸립니다.
  - **KPL Aggregation**은 여러 개의 작은 사용자 레코드를 최대 1 MB짜리 단일 Kinesis 레코드로 묶어 전송하므로 **단일 샤드에서도 초당 수만 건의 소형 이벤트를 처리**하며 샤드 비용을 획기적으로 절감합니다. (단, 소비자 측 KCL이나 AWS Lambda Event Source Mapping은 KPL 집계를 자동 해제합니다).

### 1.5.3 AWS Glue Streaming vs Managed Flink vs Lambda 이벤트 매핑 선택

| 비교 기준 | **AWS Lambda (ESM)** | **AWS Glue Streaming (Spark)** | **Managed Service for Apache Flink** |
| :--- | :--- | :--- | :--- |
| **처리 모델** | Micro-batch (Stateless) | Micro-batch (Spark Structured Streaming) | **True Continuous Streaming (Stateful)** |
| **지연 시간** | 수백 ms ~ 수 초 | 수 초 ~ 수십 초 (기본 Trigger 간격) | **수십 ms ~ 1초 미만** |
| **윈도우/상태 유지** | 불가 (외부 DynamoDB/ElastiCache 필요) | 제한적 (Watermark + State Store) | **최상** (RocksDB 상태, 100% 체크포인트, 세션/슬라이딩) |
| **최적 시나리오** | 레코드별 간단 검증·필터링 후 DynamoDB/SQS 전달 | S3 데이터 레이크(Parquet/Iceberg)로 지속 정제·조인·적재 | 실시간 이상 거래 탐지, 5분 이동 평균, 두 스트림 실시간 조인 |

---

## 1.6 Domain 1 실전 시험 체크리스트

- [ ] **Kinesis Data Streams 샤드 계산**: 초당 `N` KB 레코드 × `M`건/초 입력 시 필요한 최소 쓰기 샤드 수(`ceil(총 MB/s / 1)` 또는 `ceil(총 레코드/s / 1000)` 중 큰 값)를 계산할 수 있는가?
- [ ] **KDS vs Firehose vs MSK vs Flink**: "초저지연 다중 소비자 + 재처리"는 KDS, "코드 없는 S3/Redshift/Parquet 적재"는 Firehose, "Kafka 호환"은 MSK, "5분 윈도우 상태 집계"는 Managed Flink로 즉시 매칭되는가?
- [ ] **DMS CDC 후처리**: DMS가 S3에 기록한 `Op = I/U/D` 변경 로그를 그대로 쿼리하지 않고 Iceberg `MERGE` / Hudi `Upsert` / Redshift 스테이징 병합으로 처리해야 함을 아는가?
- [ ] **Glue 증분 처리 & 트러블슈팅**: `Job Bookmarks` + `transformation_ctx` + `job.commit()`, `ResolveChoice` 옵션, OOM 시 `G.2X` 상향 및 Data Skew 구분을 할 수 있는가?
- [ ] **오픈 테이블 포맷**: Iceberg의 Hidden Partitioning / Time Travel / `OPTIMIZE` + `VACUUM` 유지보수 필요성을 설명할 수 있는가?
