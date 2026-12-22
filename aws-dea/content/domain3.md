# Domain 3: Data Operations and Support (22%)

> **출제 비중**: 22% (2,000문항 CBT 중 440문항)  
> **핵심 역량**: 데이터 파이프라인 오케스트레이션(Step Functions · MWAA · EventBridge · Glue Workflows), 데이터 품질 자동 검증(Glue Data Quality DQDL · DataBrew), 관측성 및 장애 복구(CloudWatch · Spark UI · DLQ · 멱등성/백필), 성능 튜닝 및 FinOps 비용 최적화

Domain 3은 구축된 파이프라인을 프로덕션 환경에서 **자동화하고, 데이터 품질을 보증하며, 장애 발생 시 데이터 유실·중복 없이 복구하고, Spark/Redshift/Athena 병목과 비용을 최적화**하는 운영 역량을 검증합니다.

---

## 3.1 워크플로우 오케스트레이션 & 이벤트 기반 아키텍처

### 3.1.1 오케스트레이터 3파전: Step Functions vs Amazon MWAA vs Glue Workflows

시험에서 "어떤 오케스트레이션 서비스를 선택해야 하는가?"는 거의 매 회차 출제되는 단골 주제입니다.

| 비교 항목 | **AWS Step Functions** | **Amazon MWAA (Managed Airflow)** | **AWS Glue Workflows** |
| :--- | :--- | :--- | :--- |
| **정의 방식** | JSON/YAML 기반 **ASL(Amazon States Language)** 상태 머신 | **Python DAG (Directed Acyclic Graph)** 코드 | 콘솔/CLI/CloudFormation 기반 Glue 트리거 그래프 |
| **최적 범위** | **이종 AWS 서비스**(Glue, EMR, Athena, Lambda, Batch, SNS, 인간 승인 콜백) 결합 | 기존 **Apache Airflow** 자산 이관, 복잡한 조건부 의존성·동적 DAG·날짜 백필(Backfill) | **오직 AWS Glue Crawler + Glue ETL 잡**으로만 구성된 단순 체인 |
| **인프라/비용 모델** | 완전 서버리스 (상태 전환 또는 실행 기준 종량제; 유휴 비용 0) | **상시 클러스터 환경 비용** + 오토스케일링 워커 비용 | **추가 오케스트레이션 비용 없음** (실행된 Glue 잡/크롤러 비용만 과금) |
| **특화 기능** | **Distributed Map**(수백만 S3 파일 병렬), `.sync` 통합, 내장 `Retry`/`Catch` | Python Operator/Sensor 에코시스템, Catchup/Backfill UI, 멀티클라우드 연동 | Glue Job Bookmark 연동, 이벤트/온디맨드/스케줄 트리거 |

### 3.1.2 AWS Step Functions — Standard vs Express & Distributed Map

- **Standard Workflows**:
  - 최대 실행 기간 **1년**.
  - **정확히 한 번(Exactly-Once)** 실행 보장, 실행 이력 90일 보관 및 시각적 디버깅 지원.
  - 과금: **상태 전환(State Transition) 수** 기준.
  - **용도**: 15분~수 시간 걸리는 Glue/EMR ETL 파이프라인, 실패 시 자동 롤백(Saga 패턴), 사람 승인 대기(`.waitForTaskToken`).
- **Express Workflows**:
  - 최대 실행 기간 **5분**.
  - **최소 한 번(At-Least-Once)** 실행(Synchronous Express는 최대 1회 가능), 초당 **100,000+ 실행** 지원.
  - 과금: **실행 횟수 + 실행 시간 + 메모리** 기준 (수천만 건의 짧은 이벤트 처리 시 Standard보다 압도적으로 저렴).
  - **용도**: IoT/Kinesis 스트림 마이크로 배치 처리, 고빈도 데이터 변환 라우팅.
- **Distributed Map State**:
  - S3 버킷이나 CSV/JSON 매니페스트에 있는 **수백만 개의 객체**를 읽어들여 최대 **10,000개의 병렬 자식 실행(Lambda 등)** 으로 분산 처리하고 결과를 S3로 집계합니다. Spark 클러스터 없이 서버리스로 대량 파일 전처리를 팬아웃할 때 매우 유용합니다.

### 3.1.3 Amazon MWAA (Managed Workflows for Apache Airflow) 운영 핵심

- **동작 구조**: S3 버킷(`dags/`, `requirements.txt`, `plugins.zip`)에 Python DAG와 의존성을 올리면 MWAA가 Scheduler, Web Server, Worker(Celery/Fargate 기반 오토스케일링)를 관리합니다.
- **시험 주의사항 (안티패턴)**:
  - **MWAA Worker 안에서 직접 수십 GB의 Pandas/CSV 데이터를 처리하면 Worker OOM 장애가 발생합니다!** Airflow/MWAA는 오직 **오케스트레이터(지휘자)** 역할만 수행하며, 무거운 연산은 `GlueJobOperator`, `EmrServerlessStartJobOperator`, `AthenaOperator`, `RedshiftDataOperator`로 외부 엔진에 위임해야 합니다.
  - **네트워크**: MWAA는 VPC 프라이빗 서브넷에 생성되므로 외부 PyPI 패키지 설치가 필요하면 `requirements.txt`를 로컬 휠(`.whl`)로 S3 `plugins.zip`에 포함시키거나 NAT Gateway/VPC Endpoint 구성이 필요합니다.

### 3.1.4 Amazon EventBridge Rules · Scheduler · EventBridge Pipes

- **EventBridge Rules (Event Bus)**:
  - AWS 서비스 상태 변화(예: `Glue Job State Change = FAILED`, `S3 Object Created`, `DMS Task State Change`)를 JSON 패턴으로 매칭해 **여러 타깃(SNS + Step Functions + SQS)으로 팬아웃(1:N)** 합니다.
- **EventBridge Scheduler**:
  - 수백만 개의 일회성 또는 크론/레이트 예약을 **타임존(예: `Asia/Seoul`) 및 일광 절약 시간제(DST)** 까지 정확히 반영해 관리합니다.
- **EventBridge Pipes**:
  - **SQS, Kinesis Data Streams, DynamoDB Streams, MSK** 같은 폴링 소스를 받아 **필터링(Filtering) → 보강(Enrichment: Lambda/Step Functions/API) → 타깃(Step Functions/Firehose/SQS)** 으로 **1:1 포인트-투-포인트** 연결합니다.
  - **핵심 시험 포인트**: 과거에는 Kinesis/SQS에서 특정 조건 이벤트만 걸러 Step Functions로 넘기기 위해 중간에 불필요한 글루(Glue/글루 코드) Lambda 함수를 직접 짜서 폴링해야 했으나, **EventBridge Pipes**를 쓰면 **보일러플레이트 Lambda 코드 없이 순서(Ordering)와 배치 처리를 유지하며 필터링·연결**할 수 있습니다.

---

## 3.2 데이터 품질 · 프로파일링 · CI/CD · 멱등성 설계

### 3.2.1 AWS Glue Data Quality (DQDL)

데이터 파이프라인에서 "쓰레기가 들어가면 쓰레기가 나온다(GIGO)"를 막기 위한 완전관리형 데이터 품질 검증 엔진(오픈소스 Deequ 기반)입니다.

- **DQDL (Data Quality Definition Language) 주요 규칙 예시**:

```text
Rules = [
    RowCount > 10000,
    IsComplete "order_id",
    IsUnique "order_id",
    ColumnValues "amount" > 0,
    ColumnValues "currency" in ["KRW", "USD", "JPY"],
    Mean "amount" between 1000 and 500000,
    StandardDeviation "amount" < 100000,
    DataFreshness "event_timestamp" <= 24 hours
]
```

- **2가지 실행 위치 (시험 구분)**:
  1. **Glue Data Catalog 수준**: 이미 적재된 테이블을 스케줄로 점검하고 품질 스코어/이력을 CloudWatch 및 EventBridge로 발행 (Data Quality Recommendation 기능으로 데이터 프로파일 기반 DQDL 규칙 자동 생성 가능).
  2. **Glue ETL 파이프라인 인라인 (`EvaluateDataQuality` 변환)**: 데이터가 Silver/Gold 테이블이나 Redshift에 **쓰이기 직전에** 실시간 검증합니다.
     - 전체 데이터셋 규칙 실패 시 **잡을 즉시 중단(`Fail job`)** 시켜 오염을 방지하거나,
     - **행 단위(Row-level) 평가**로 정상 레코드(`Passed`)는 Gold 테이블로 적재하고 불량 레코드(`Failed`)만 실패 사유 컬럼과 함께 S3 Quarantine(격리) 버킷으로 분기합니다!

### 3.2.2 AWS Glue DataBrew vs Glue ETL vs SageMaker Data Wrangler

| 도구 | 대상 사용자 | 핵심 기능 및 시험 선택 키워드 |
| :--- | :--- | :--- |
| **AWS Glue DataBrew** | 데이터 분석가 / BI 팀 (**No-Code**) | **250개 이상 시각적 정제 변환**, 데이터 프로파일링 리포트(분포·상관관계·결측률·PII 탐지), 재사용 가능 Recipe |
| **AWS Glue Studio / ETL** | 데이터 엔지니어 (PySpark / Scala) | 복잡한 분산 조인, DynamicFrame, Job Bookmarks, 커스텀 Spark SQL/UDF, 대규모 셔플 |
| **SageMaker Data Wrangler** | ML 엔지니어 | ML 학습용 피처 엔지니어링(One-Hot Encoding, 타깃 누수 탐지, Feature Store 직접 적재) |

### 3.2.3 멱등성(Idempotency) & 원자적 교체(Atomic Swap) 패턴

실무 데이터 파이프라인은 네트워크 단절, Spot 회수, SQS 중복 전달로 언제든 **재실행(Retry)** 될 수 있습니다. 동일 배치를 두 번 실행해도 결과가 2배로 뻥튀기되지 않게 만드는 **멱등성(Idempotency)** 이 핵심입니다.

1. **S3 동적 파티션 덮어쓰기 (Dynamic Partition Overwrite)**:
   - PySpark에서 `spark.conf.set("spark.sql.sources.partitionOverwriteMode", "dynamic")` 설정 후 `.mode("overwrite")`로 저장하면, 전체 테이블을 지우지 않고 **이번 배치에 포함된 날짜 파티션(`dt=2026-12-22`)만 정확히 덮어씁니다**.
2. **Apache Iceberg / Redshift `MERGE INTO` (Upsert)**:
   - 고유 키(`order_id`) 기준으로 존재하면 `UPDATE`, 없으면 `INSERT`를 수행해 중복 실행 시에도 동일한 최종 상태를 보장합니다.
3. **스테이징 검증 + 원자적 교체 (Stage-Validate-Publish / Atomic Swap)**:
   - 새 데이터를 `staging_sales` 테이블에 적재 → Glue Data Quality 검증 통과 → Redshift `BEGIN; ALTER TABLE prod_sales RENAME TO old; ALTER TABLE staging_sales RENAME TO prod_sales; COMMIT;`으로 다운타임·불완전 상태 노출 없이 교체합니다.

### 3.2.4 데이터 파이프라인 CI/CD 및 테스트 전략

- **IaC (Infrastructure as Code)**: AWS CDK 또는 CloudFormation으로 Glue 잡, Step Functions ASL, IAM 역할, Redshift 클러스터 구성을 코드화해 Dev → Test → Prod 환경 간 **환경 드리프트(Configuration Drift)** 를 제거합니다.
- **AWS Glue Git Integration**: Glue Studio/Job 스크립트를 GitHub 또는 AWS CodeCommit 브랜치와 연동해 Pull Request 코드 리뷰 후 배포합니다.
- **테스트 데이터 보안 원칙**: 프로덕션 개인정보(PII) 데이터를 개발/스테이징 계정으로 복사해 테스트하는 것은 **금지**입니다. 대신 Glue/DataBrew로 마스킹된 데이터셋이나 합성 데이터(Synthetic Data)를 사용해야 합니다.

---

## 3.3 모니터링 · 로깅 · 오류 처리 · 백필 복구

### 3.3.1 핵심 관측성(Observability) 지표 및 도구 매칭

| 장애/지연 증상 | 확인해야 할 서비스 & 핵심 지표 | 원인 및 조치 |
| :--- | :--- | :--- |
| **Kinesis 소비자 처리가 점점 뒤처져 데이터 만료(24h) 위험** | CloudWatch **`IteratorAgeMilliseconds`** 급증 | 소비자(Lambda/Flink/KCL) 처리 속도 부족 → 샤드 분할(`SplitShard`), Lambda 동시성/배치 크기 조정, EFO 활성화 |
| **Kinesis 프로듀서 쓰기 거부 오류 발생** | **`WriteProvisionedThroughputExceeded`** | 샤드 한도(1 MB/s 또는 1,000 rec/s) 초과 또는 Hot Shard → PartitionKey 카디널리티 개선 / On-Demand 전환 |
| **DMS 복제가 소스 DB 변경분을 못 따라감** | **`CDCLatencySource` / `CDCLatencyTarget`** | 타깃 Redshift/S3 쓰기 병목 또는 LOB 컬럼 크기 → DMS 인스턴스 스케일 업, `LimitedLobMode` 최적화 |
| **Glue ETL 잡이 마지막 1~2% 구간에서 수 시간 멈추거나 OOM** | **Glue Spark UI** (Event Logs → Stage/Task 분포) | **Data Skew(데이터 편향)** 또는 메모리 부족 → `G.2X` 상향, AQE/Salting/Broadcast Join 적용 |
| **다수 Lambda + Kinesis/API 구간 중 어디가 느린지 불명** | **AWS X-Ray** 트레이스 맵 | 구간별 세그먼트(Subsegment) 지연 시간 시각화 및 병목 마이크로서비스 특정 |
| **S3의 테라바이트 규모 애플리케이션/Glue 로그 에러 패턴 검색** | **CloudWatch Logs Insights** | SQL 유사 쿼리(`fields @timestamp, @message | filter @message like /ERROR/`)로 빠른 집계 |

### 3.3.2 장애 격리: DLQ(Dead Letter Queue) · SQS Redrive · Step Functions Retry/Catch

- **Poison Pill(독성 메시지) 문제**: 스트림이나 큐에 스키마가 깨진 JSON 레코드 1건이 들어왔을 때 무한 재시도만 하면 정상 레코드까지 모두 막힙니다.
  - **해결책**: SQS `maxReceiveCount`(예: 3회) 초과 시 **DLQ(Dead Letter Queue)** 로 격리해 메인 파이프라인을 계속 흐르게 하고, CloudWatch 알람으로 운영자가 스키마/코드 버그를 수정한 뒤 **SQS DLQ Redrive** 기능으로 DLQ 메시지를 원래 큐로 일괄 재전송합니다.
  - **Lambda 비동기 호출**: Lambda 자체 `OnFailure` Destination(SQS 또는 SNS/EventBridge)으로 실패 이벤트 페이로드를 보존합니다.
- **일시적 API 스로틀링 대응**: Step Functions 상태 정의에서 `States.TaskFailed` 또는 `Glue.ConcurrentRunsExceededException` 발생 시 **`IntervalSeconds`, `MaxAttempts`, `BackoffRate: 2.0`, `JitterStrategy: FULL`** 로 지수 백오프 재시도를 설정하고, 최종 실패 시 `Catch` 블록으로 SNS 경보 및 정리 작업을 연결합니다.

### 3.3.3 Medallion Architecture (Bronze · Silver · Gold)와 백필(Backfill)

```text
[Raw / Bronze (불변 원본)] ──▶ [Cleaned / Silver (정제·중복제거·Parquet)] ──▶ [Curated / Gold (비즈니스 집계·Iceberg)]
```

- **왜 Bronze(Raw) 레이어를 절대 덮어쓰지 않고 불변(Immutable)으로 보관하는가?**:
  - Silver 변환 로직에 계산 버그가 있었거나 새로운 비즈니스 파생 컬럼이 추가되었을 때, 소스 운영 DB에 다시 부하를 주거나 이미 만료된 Kinesis 스트림을 찾을 필요 없이 **S3 Bronze 원본을 읽어 특정 날짜 파티션만 재계산(Backfill)** 할 수 있기 때문입니다!
- **백필 모범 사례**:
  - Glue 잡에 `--process_date=2026-12-15` 같은 파라미터를 넘겨 해당 날짜만 멱등하게 재처리하고, MWAA에서는 `max_active_runs`를 제한해 수개월 치 백필을 한꺼번에 실행하다가 Redshift나 소스 RDS가 다운되는 것을 방지합니다.

---

## 3.4 성능 튜닝 & FinOps 비용 최적화

### 3.4.1 Small File Problem (소형 파일 문제) 해결

Firehose, IoT 스트리밍, 혹은 과도한 Spark 파티션 수(`spark.sql.shuffle.partitions` 기본값 200)로 인해 S3에 수 KB~수 MB짜리 파일이 수만 개 이상 쌓이면 **S3 LIST/GET API 지연·비용 폭증, Glue Driver OOM, Athena Planning Time 급증**이 발생합니다.

- **4가지 해결 기법 (시험 상황에 맞춰 선택)**:
  1. **Glue DynamicFrame Grouping**: `create_dynamic_frame.from_options(..., format_options={"groupFiles": "inPartition", "groupSize": "104857600"})` 설정으로 읽기 시 수만 개 소형 파일을 ~100 MB 단위로 묶어 메모리 오버헤드를 줄임.
  2. **Spark `coalesce(N)` vs `repartition(N)`**:
     - **`coalesce(N)`**: 네트워크 **풀 셔플(Full Shuffle) 없이** 기존 파티션들을 병합해 파일 수를 줄임 → 비용이 매우 싸고 빠름. (단, 파티션 간 데이터 크기가 극단적으로 다를 경우 쏠림 가능).
     - **`repartition(N)`**: **풀 셔플을 수행**해 N개 파티션으로 크기를 균등하게 재분배함 → 셔플 비용은 들지만 파일 크기를 균일(128~512 MB)하게 맞출 때 필수.
  3. **Apache Iceberg `OPTIMIZE`**: SQL 한 줄(`OPTIMIZE db.tbl REWRITE DATA USING BIN_PACK`)로 백그라운드 Compaction 수행.
  4. **Athena CTAS / Firehose 버퍼 상향**: Athena CTAS로 소형 파일을 큰 Parquet 파일로 재병합하거나 Firehose Buffer Size를 64~128 MB로 상향.

### 3.4.2 Spark Data Skew (데이터 스큐) 해결 3대 전략

- **증상**: 200개 Spark 태스크 중 199개는 10초 만에 끝났는데, 마지막 **1개 태스크만 수 시간째 99%에 멈춰 있거나 `ExecutorLostFailure (OOM)`** 발생. (워커 수 DPU를 10개에서 100개로 늘려도 1개 파티션은 1개 코어만 처리하므로 **전혀 빨라지지 않음!**)
- **해결책 3가지**:
  1. **AQE (Adaptive Query Execution) 활성화 (Glue 3.0/4.0+ 기본/권장)**: `spark.sql.adaptive.enabled = true`, `spark.sql.adaptive.skewJoin.enabled = true` 설정 시 런타임에 큰 파티션을 자동 분할(Split)해 병렬 조인.
  2. **Broadcast Hash Join**: 큰 Fact 테이블(100 GB)과 작은 Dimension 테이블(100 MB) 조인 시 작은 테이블을 모든 익스큐터에 복제해 셔플 자체를 제거 (`spark.sql.autoBroadcastJoinThreshold` 또는 `F.broadcast(small_df)`).
  3. **Key Salting**: 조인 키(예: `customer_id = NULL` 또는 대형 거래처)가 극단적으로 편중되어 AQE로도 부족할 때 키 뒤에 난수(`0~9`)를 붙여(`concat(key, '_', floor(rand()*10))`) 10개 파티션으로 강제 분산 조인 후 재집계.

### 3.4.3 Redshift 쿼리 튜닝 & 유지보수

- **병목 진단 시스템 뷰**:
  - `SYS_QUERY_HISTORY` / `STL_ALERT_EVENT_LOG`: 디스크 스필(Disk Spill — 메모리 부족으로 임시 결과를 디스크에 씀), 브로드캐스트 경고(`Nested Loop` / `Very selective filter`), 통계 누락(`Missing statistics`) 확인.
  - `SVV_TABLE_INFO`: 테이블별 **`skew_rows`**, **`unsorted` (%)**, **`stats_off` (%)** 점검.
- **유지보수 명령어**:
  - **`VACUUM`** (자동 백그라운드 Auto Vacuum 지원): `DELETE`/`UPDATE` 후 마킹된 죽은 공간을 회수(Reclaim)하고 정렬 키(`SORTKEY`) 순서대로 데이터를 재정렬해 Zone Map 효율을 복구합니다. (공간 회수만 빠르게 할 때는 `VACUUM DELETE ONLY`).
  - **`ANALYZE`** (Auto Analyze 지원): 테이블 행 수·값 분포 통계를 갱신해 쿼리 옵티마이저가 최적의 조인 순서와 Broadcast/Hash 방식을 고르도록 합니다.

### 3.4.4 Athena · Glue FinOps 비용 통제

- **Amazon Athena 과금 구조**: 스캔한 데이터량 **TB당 \$5** (실패한 쿼리는 과금되지 않음, 취소된 쿼리는 취소 전까지 스캔한 양만큼 과금).
  - **비용 절감 공식**: ① **Parquet/ORC 컬럼형 변환** (필요한 컬럼만 `SELECT`, `SELECT *` 금지) + ② **파티션 프루닝** (`WHERE year='2026' AND month='12'`) + ③ **Snappy/ZSTD 압축** + ④ **Athena Workgroup Per-Query Data Scan Limit** 설정 (예: 단일 쿼리 10 GB 초과 시 자동 차단) + ⑤ **Query Result Reuse** 활성화 (동일 쿼리 반복 실행 시 S3 캐시 결과 재사용으로 스캔 비용 \$0).

---

## 3.5 실전 아키텍처 심화: Step Functions ASL · PySpark 튜닝 · 트러블슈팅

### 3.5.1 Step Functions 에러 핸들링(Retry · Catch) & Glue 동기 실행(`.sync`) 패턴

시험에서는 오케스트레이션 파이프라인이 일시적 스로틀링(`ThrottlingException`)에는 자동 재시도하고, 치명적 데이터 품질 오류(`DQDLFailed`)에는 알람을 보내고 안전하게 중단하도록 설계하는 패턴이 자주 출제됩니다.

```json
{
  "StartAt": "RunGlueSilverETL",
  "States": {
    "RunGlueSilverETL": {
      "Type": "Task",
      "Resource": "arn:aws:states:::glue:startJobRun.sync",
      "Parameters": {
        "JobName": "silver-orders-etl",
        "Arguments": {
          "--process_date.$": "$.process_date"
        }
      },
      "Retry": [
        {
          "ErrorEquals": [
            "Glue.ConcurrentRunsExceededException",
            "States.Timeout"
          ],
          "IntervalSeconds": 30,
          "MaxAttempts": 3,
          "BackoffRate": 2.0,
          "JitterStrategy": "FULL"
        }
      ],
      "Catch": [
        {
          "ErrorEquals": ["States.ALL"],
          "ResultPath": "$.error_info",
          "Next": "NotifyFailureSNS"
        }
      ],
      "Next": "RunRedshiftLoad"
    },
    "NotifyFailureSNS": {
      "Type": "Task",
      "Resource": "arn:aws:states:::sns:publish",
      "Parameters": {
        "TopicArn": "arn:aws:sns:ap-northeast-2:111122223333:data-pipeline-alerts",
        "Message.$": "States.Format('Glue ETL Failed for date {}: {}', $.process_date, $.error_info.Cause)"
      },
      "End": true
    }
  }
}
```

- **`.sync` (Run a Job 패턴)의 중요성**: `glue:startJobRun`만 호출하면 Step Functions는 Glue 잡을 시작만 시키고 0.1초 만에 다음 단계로 넘어가 버립니다! 반드시 **`.sync`** 를 붙여야 Glue 잡이 완전히 성공/실패로 끝날 때까지 대기한 뒤 다음 단계(Redshift Load)를 실행합니다.
- **인간 승인 대기 (`.waitForTaskToken`)**: 민감한 대량 데이터 삭제나 재무 마감 테이블 배포 전, Step Functions가 Task Token을 SQS/SNS로 보내고 담당자가 승인 API(`SendTaskSuccess`)를 누를 때까지 최대 1년간 비용 없이 일시 중지(Pause)할 수 있습니다.

### 3.5.2 PySpark Key Salting & Glue Data Quality 행 단위 격리 코드 패턴

```python
from pyspark.sql import functions as F

# 1. Data Skew 해결: 편중된 조인 키(customer_id)에 0~9 Salt 부여 후 Broadcast 불가 대용량 테이블 분산 조인
SALT_BUCKETS = 10

# 큰 Fact 테이블에 랜덤 Salt 부여
salted_fact = fact_df.withColumn(
    "salted_key",
    F.concat(F.col("customer_id"), F.lit("_"), (F.rand() * SALT_BUCKETS).cast("int"))
)

# 상대편 중간 크기 테이블을 0~9까지 10배 복제(Explode)하여 모든 Salt와 매칭
salt_array = F.array([F.lit(i) for i in range(SALT_BUCKETS)])
salted_dim = dim_df.withColumn("salt", F.explode(salt_array)).withColumn(
    "salted_key",
    F.concat(F.col("customer_id"), F.lit("_"), F.col("salt"))
)

joined_df = salted_fact.join(salted_dim, on="salted_key", how="inner")
```

- **Glue Data Quality `EvaluateDataQuality` 행 단위 분기(Multiframe) 활용**:
  - `additional_options={"publishAggregatedMetrics.status": "ENABLED", "observations.scope": "ALL"}` 를 설정하면 CloudWatch Metrics에 규칙별 통과/실패 개수가 자동 발행됩니다.
  - 반환된 `DynamicFrameCollection`에서 **`rowLevelOutcomes`** 를 꺼내 `DataQualityEvaluationResult == 'Passed'` 행만 Gold Iceberg 테이블로 적재하고, `'Failed'` 행은 `DataQualityRulesFail` 사유 컬럼과 함께 S3 Quarantine 버킷(`s3://quarantine/orders/`)으로 보내 나중에 데이터 스튜어드가 원인 분석 후 재처리할 수 있습니다.

### 3.5.3 운영 장애 시나리오별 10초 진단 가이드 (Exam Quick Triage)

| 시험 문제 속 장애 상황 | 가장 먼저 점검할 원인 & 정답 해결책 |
| :--- | :--- |
| **"Glue ETL이 99% 진행 상태에서 멈춘 뒤 `ExecutorLostFailure (OOM)`로 실패"** | 1) **Data Skew** (특정 NULL/인기 키 편중) → **AQE / Broadcast / Salting** 적용<br>2) 셔플 메모리 부족 → 워커 유형을 `G.1X` → **`G.2X`** 로 업그레이드 |
| **"Athena 쿼리가 어제까지는 5초였는데 오늘 갑자기 3분으로 느려지고 비용이 5배 증가"** | 최근 스트리밍 적재로 **Small File Problem** 발생 또는 파티션 미등록/비파티션 스캔 → **Iceberg `OPTIMIZE` / Parquet Compaction / Partition Projection** |
| **"SQS → Lambda 파이프라인에서 잘못된 포맷의 파일 1건 때문에 전체 처리가 막히고 재시도 비용 폭증"** | Poison Pill 무한 루프 → SQS에 **`maxReceiveCount` + DLQ** 설정 후 실패 메시지만 격리하고 원인 수정 뒤 **SQS Redrive** |
| **"Glue 잡을 실패 후 재실행했더니 Redshift 집계 테이블 매출이 2배로 뻥튀기됨"** | 멱등성 부재(`append` 모드 단순 재실행) → **Dynamic Partition Overwrite / `MERGE` Upsert / Staging + Atomic Swap** 적용 |
| **"MWAA Worker가 매달 1일 배치 시 OOM으로 크래시됨"** | MWAA Worker 내부 Python 메모리에서 대용량 Pandas/CSV 직접 가공 중 → 데이터 처리는 **`GlueJobOperator` / `EmrServerlessStartJobOperator`** 로 오프로드 |
| **"Athena에서 분석가가 실수로 `SELECT *`를 실행해 하루 예산 \$500 소진"** | **Athena Workgroup**에 쿼리당 최대 스캔 용량 제한(**Per-Query Data Scan Limit**) 설정 + CloudWatch 알람 구성 |

### 3.5.4 Glue · EMR · Step Functions 비용 및 동시성 거버넌스

운영 환경에서 데이터 파이프라인 규모가 커지면 성능만큼이나 **예산 초과 방지와 서비스 할당량(Quota) 관리**가 중요합니다.

1. **Glue 동시 실행 한도 및 `JobRunQueuingEnabled`**:
   - 동일 Glue 잡을 이벤트 트리거로 수십 건 동시 호출할 때 `MaxConcurrentRuns`를 초과하면 `ConcurrentRunsExceededException`이 발생합니다.
   - 이를 방지하려면 잡 설정에서 `MaxConcurrentRuns`를 워크로드에 맞게 높이고, 일시적 한도 초과 시 즉시 실패시키지 않고 대기열에 넣는 **Glue Job Queuing (`--enable-job-insights` / Job Run Queuing)** 또는 **Step Functions Retry + Jitter**를 적용합니다.
2. **Glue Auto Scaling + Flex + Spot 결합 전략**:
   - **EMR on EC2**: Core 노드(HDFS 데이터 유실 방지용 On-Demand) + **Task 노드(100% EC2 Spot 인스턴스 + Allocation Strategy)** 조합으로 셔플/연산 비용을 최대 70% 절감합니다.
   - **AWS Glue**: 야간 비긴급 배치는 **Glue Flex**(`ExecutionClass: FLEX`)로 최대 35% 비용 절감하고, 데이터 크기 편차가 큰 잡은 **Auto Scaling**(`--enable-auto-scaling: true`)으로 유휴 DPU를 즉시 반납합니다.
3. **CloudWatch Logs 보존 기간 & 비용 통제**:
   - Glue Continuous Logging이나 Lambda 로그를 기본값인 `Never Expire`로 방치하면 수 TB의 로그 스토리지 비용이 누적됩니다. 모든 Log Group에 규정 준수 기간(예: 30일 또는 90일)에 맞는 **Retention Policy**를 IaC로 강제하고, 장기 보관이 필요한 로그만 S3 Glacier로 Export합니다.
4. **Canary / Blue-Green 파이프라인 배포**:
   - 기존 프로덕션 ETL 스크립트를 한 번에 덮어쓰기 전에, 소수 파티션 또는 복제된 스테이징 S3 경로를 대상으로 새 버전 Glue 잡(Canary)을 실행해 **Glue Data Quality(DQDL) 규칙과 출력 행 수·합계**를 기존 출력과 대조한 뒤 트래픽/스케줄을 전환합니다.

### 3.5.5 AWS Glue Python Shell vs PySpark Job vs Glue Ray 선택 기준

| 실행 엔진 | 리소스 단위 | 최적 용도 & 시험 구분 포인트 |
| :--- | :--- | :--- |
| **AWS Glue Python Shell** | **0.0625 DPU** 또는 **1 DPU** (단일 노드, 최대 16 GB RAM) | API 호출, Redshift `COPY`/`VACUUM` SQL 트리거, 소형 CSV(<1 GB) 전처리 등 **Spark 분산 클러스터가 필요 없는 작업의 초저비용 실행** |
| **AWS Glue PySpark / Scala** | 2 ~ 수백 DPU (G.1X / G.2X / G.4X / G.8X) | 수 GB~수십 TB 분산 조인, 셔플, Parquet/Iceberg 변환, DynamicFrame/Job Bookmarks |
| **AWS Glue for Ray** | Ray 분산 Python 워커 (Z.2X) | Pandas/NumPy/Scikit-learn 등 기존 Python 데이터 과학 코드를 Spark로 재작성하지 않고 분산 스케일링 |

> [!TIP]
> **FinOps 시험 빈출 패턴**: "Glue PySpark 잡으로 Redshift `COPY`와 `ANALYZE` SQL 명령만 실행하고 있는데 비용이 너무 많이 나온다" → Spark 워커(최소 2 DPU) 대신 **Glue Python Shell (`0.0625 DPU`)** 또는 **Redshift Data API + Step Functions**로 전환!

---

## 3.6 Domain 3 실전 시험 체크리스트

- [ ] **오케스트레이션 선택**: Glue 전용 체인(**Glue Workflows**), AWS 서비스 혼합/장기 상태/Distributed Map(**Step Functions**), Python Airflow DAG/백필(**MWAA**), 폴링 코드 없이 SQS/Kinesis 필터링 연결(**EventBridge Pipes**).
- [ ] **품질 게이트**: 파이프라인 적재 전 자동 규칙 검사·불량 행 격리 → **Glue Data Quality (`EvaluateDataQuality`, DQDL)**; 비개발자 노코드 프로파일링 → **Glue DataBrew**.
- [ ] **장애 복구**: Poison Pill 격리(**DLQ + Redrive**), 재실행 중복 방지(**멱등성: Dynamic Partition Overwrite / MERGE / Atomic Swap**), 백필 기반(**Bronze 불변 원본 유지**).
- [ ] **튜닝 & FinOps**: Small File → **`coalesce` / `repartition` / Iceberg `OPTIMIZE` / `groupFiles`**; Data Skew → **워커 증설(X) → AQE / Broadcast Join / Salting(O)**; Athena 폭주 방지 → **Parquet + 파티션 + Workgroup 스캔 상한**.
