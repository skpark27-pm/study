# Domain 1: 데이터 수집, Structured Streaming 및 Medallion (25%)

> 원천 데이터를 클라우드 스토리지(S3/ADLS/GCS)에서 Lakehouse로 안정적으로 수집(Ingestion)하고, Structured Streaming과 Medallion 아키텍처를 통해 정제·집계하는 핵심 패턴을 다룹니다.

---

## 1. 배치 및 증분 수집: Auto Loader vs `COPY INTO`

시험에서 가장 빈번하게 출제되는 선택 문제 중 하나는 **"Auto Loader(`cloudFiles`)와 `COPY INTO` 중 언제 무엇을 쓰는가"** 입니다.

| 비교 항목 | **Auto Loader (`cloudFiles`)** | **`COPY INTO`** |
| :--- | :--- | :--- |
| **엔진 기반** | **Structured Streaming** (체크포인트로 상태 추적) | **SQL Idempotent Batch** (내부 파일 목록 로그 추적) |
| **권장 파일 규모** | **수백만 ~ 수억 개 이상**의 대규모·지속적 파일 유입 | **수천 개 이하**의 소규모·간헐적 배치 적재 |
| **파일 탐지 방식** | Directory Listing 또는 **File Notification** (클라우드 이벤트/큐 구독 — 고성능) | 매 실행 시 디렉터리 스캔(대규모 폴더에서 지연) |
| **스키마 추론/진화** | **`cloudFiles.schemaLocation`** + `schemaEvolutionMode` 로 자동 추론·진화 | 기본 스키마 고정(`mergeSchema` 옵션 제한적 지원) |
| **실행 방식** | 연속 스트리밍 또는 `trigger(availableNow=True)` 로 배치처럼 실행 | `CREATE JOB` 스케줄 또는 수동 SQL 실행 |

```python
# Auto Loader (cloudFiles) 실전 PySpark 코드 — Incremental Batch 패턴
(spark.readStream
    .format("cloudFiles")
    .option("cloudFiles.format", "json")
    .option("cloudFiles.schemaLocation", "/Volumes/prod/raw/checkpoints/events_schema")
    .option("cloudFiles.inferColumnTypes", "true")
    .option("cloudFiles.schemaEvolutionMode", "addNewColumns")
    .load("/Volumes/prod/raw/landing/events/")
  .writeStream
    .option("checkpointLocation", "/Volumes/prod/raw/checkpoints/events_cp")
    .option("mergeSchema", "true")
    .trigger(availableNow=True)  # 가용 데이터를 여러 마이크로배치로 안전 처리 후 종료
    .toTable("prod.bronze.events_raw"))
```

```sql
-- 소규모 일회성/간헐적 적재용 COPY INTO 예시 (멱등성 보장: 이미 적재된 파일은 자동 스킵)
COPY INTO prod.bronze.lookup_codes
FROM '/Volumes/prod/raw/landing/codes/'
FILEFORMAT = CSV
FORMAT_OPTIONS ('header' = 'true', 'inferSchema' = 'true')
COPY_OPTIONS ('mergeSchema' = 'true');
```

> **🎯 실전/시험 함정**: `trigger(once=True)` 는 대용량 백로그 데이터를 **단 하나의 거대한 마이크로배치**로 처리하려다 OOM(Out-Of-Memory)을 유발할 수 있어 **Deprecated** 되었습니다. 시험에서 배치 비용 절감형 증분 스트리밍을 물으면 항상 **`trigger(availableNow=True)`** 가 정답입니다.

---

## 2. Structured Streaming 핵심: Output Mode · Watermark · State

### 3대 Output Mode 비교

| Output Mode | 동작 방식 | 지원 연산 | 주요 활용처 |
| :--- | :--- | :--- | :--- |
| **`append`** *(기본값)* | 마지막 트리거 이후 **새로 추가된 행만** 싱크에 기록 | 단순 변환(`select`, `filter`), Watermark가 있는 시간 윈도우 집계 | Bronze/Silver 적재, Append-only 로그 |
| **`complete`** | 매 트리거마다 **전체 집계 결과 테이블 전체**를 다시 기록 | **집계(Aggregation)** 쿼리 필수 (비집계 쿼리 불가) | 소규모 Gold 대시보드 요약 테이블 |
| **`update`** | 마지막 트리거 이후 **값이 변경된 집계 행만** 출력 | 집계 및 상태 저장 연산 (`MERGE` 싱크와 결합) | `foreachBatch` + Delta `MERGE` Upsert |

### Watermarking (지연 데이터 처리와 상태 메모리 정리)

무한 스트림에서 `groupBy(window("event_time", "10 minutes"))` 같은 상태 저장(Stateful) 집계를 수행하면, 무한정 메모리가 증가합니다. **`withWatermark("event_time", "30 minutes")`** 를 지정하면:
- 현재까지 관측된 최대 `event_time - 30분` 보다 **늦게 도착한(Late-arriving)** 데이터는 폐기(Drop)하고,
- 해당 윈도우의 상태(State Store)를 메모리에서 안전하게 정리(Eviction)합니다.

---

## 3. Medallion Architecture (Bronze → Silver → Gold)

| 계층 | 역할 및 설계 원칙 | 주요 변환 작업 | 데이터 보존 / 품질 |
| :--- | :--- | :--- | :--- |
| **Bronze (Raw)** | 원천 시스템의 **원본 데이터 무손실(Append-Only)** 보존 | 메타데이터 추가(`_ingested_at`, `_metadata.file_path`), 최소한의 타입 보존 | 원천 감사 추적 및 언제든 재처리(Replay) 가능 |
| **Silver (Cleansed / Conformed)** | 정제, 중복 제거, 스키마 표준화 및 엔티티 조인 | `DROP_DUPLICATES`, NULL 처리, `MERGE` Upsert, CDC(SCD 1/2), 데이터 품질 검증 | 전사 분석가·ML 엔지니어가 신뢰하는 **Single Source of Truth** |
| **Gold (Curated / Business)** | 비즈니스 도메인별 집계, KPI, 피처 스토어 제공 | `GROUP BY` 집계, 다차원 스타 스키마, Materialized View | BI(Databricks SQL), 대시보드, ML 모델 서빙용 저지연 조회 |

> **🎯 실전/시험 함정**: Bronze 계층에서 원천 데이터의 불량 레코드를 **즉시 삭제(Drop)하면 안 됩니다**. Bronze는 원천 그대로를 보존해야 장애 시 재처리가 가능하며, 품질 필터링·중복 제거·형변환은 **Silver 계층**에서 수행하는 것이 Medallion 아키텍처의 정석입니다.


---

## 5. 실전 Databricks Lakehouse Platform · Workflows · Git Folders · SQL Warehouse 심화

### 5.1 Databricks SQL Warehouse 유형 & 비용/성능 비교
| SQL Warehouse 유형 | 콜드 스타트(기동 시간) | 자동 확장 (Scaling) | 최적 사용처 |
| :--- | :---: | :--- | :--- |
| **Serverless SQL Warehouse** | **2~6초 (초고속!)** | Photon 기본 탑재 + Intelligent Workload Management (IWM) 자동 큐잉 | **BI 대시보드 (Power BI/Tableau), 애드혹 분석 (최우선 권장!)** |
| **Pro SQL Warehouse** | 3~5분 | Photon 탑재, Predictive IO 지원 | 고객 VNet 내부 프라이빗 리소스 직접 연결이 필수일 때 |
| **Classic SQL Warehouse** | 4~6분 | 기본 Photon 미지원 | 레거시 단순 테스트용 |

### 5.2 Databricks Asset Bundles (DABs) CI/CD 배포 구조
```yaml
# databricks.yml: GitHub Actions에서 Dev -> Prod 환경으로 Job/DLT 파이프라인 선언적 배포
bundle:
  name: retail-lakehouse-etl
targets:
  dev:
    mode: development
    workspace:
      host: https://dbc-dev.cloud.databricks.com
  prod:
    mode: production
    workspace:
      host: https://dbc-prod.cloud.databricks.com
```

---

## 6. Auto Loader 심화: 파일 탐지 모드 · 스키마 진화 · 불량 레코드(`_rescued_data`)

### 6.1 Directory Listing vs File Notification 모드 비교

| 비교 항목 | **Directory Listing** *(기본값)* | **File Notification** (`useNotifications = true`) |
| :--- | :--- | :--- |
| **동작 원리** | 스토리지 경로를 주기적으로 `LIST` API 스캔하여 신규 파일 탐색 | 클라우드 이벤트(AWS SNS/SQS, Azure Event Grid/Queue, GCP Pub/Sub)를 구독해 신규 파일 도착 즉시 수신 |
| **적합한 규모** | 일 수만~수십만 개 파일, 얕은 폴더 구조 | **하루 수백만~수억 개 파일**, 깊은 파티션(`year/month/day/hour/`) 디렉터리 |
| **클라우드 비용/지연** | 디렉터리가 커질수록 `LIST` API 과금 및 지연 증가 (단, **Lexicographical Ordering** 활성화 시 최신 폴더만 스캔해 최적화 가능) | 추가 클라우드 큐 인프라(Managed 또는 수동) 필요하지만 **API 스캔 지연 제로** |

### 6.2 `schemaEvolutionMode` 4종과 `_rescued_data` 복구 패턴

원천 JSON/CSV 데이터에 예고 없이 신규 필드가 추가되거나 타입이 충돌할 때 파이프라인이 멈추지 않도록 `cloudFiles.schemaEvolutionMode` 와 `_rescued_data` 컬럼을 조합합니다.

| `schemaEvolutionMode` 옵션 | 동작 방식 | 적합 계층 / 운영 패턴 |
| :--- | :--- | :--- |
| **`addNewColumns`** *(기본값)* | 새 컬럼 발견 시 스트림을 한 번 종료(Fail)하고 스키마 로그 업데이트 후 **다음 재시작/재시도 시 자동 반영** | Workflows 자동 재시작(Retry)과 결합한 표준 Bronze 수집 |
| **`addNewColumnsWithTypeWidening`** | 새 컬럼 추가 + 안전 타입 확장(`INT` → `BIGINT`, `FLOAT` → `DOUBLE`)까지 자동 수용 | 타입 확장이 잦은 반정형 이벤트 로그 |
| **`rescue`** | 스키마를 변경하지 않고 알 수 없는 컬럼·타입 불일치 필드를 JSON 문자열로 **`_rescued_data`** 컬럼에 전부 격리 | 엄격한 스키마 고정이 필요하지만 데이터 유실은 막아야 할 때 |
| **`failOnNewColumns`** | 새 컬럼 등장 즉시 파이프라인 실패(자동 진화 차단) | 계약된 스키마(Data Contract) 위반을 즉시 경보해야 하는 금융 원장 |

```python
# 실전 Auto Loader: File Notification + _rescued_data + Bad Records 격리 + 메타데이터 추적
from pyspark.sql.functions import col, current_timestamp

raw_df = (
    spark.readStream
    .format("cloudFiles")
    .option("cloudFiles.format", "json")
    .option("cloudFiles.useNotifications", "true")          # 대규모 버킷용 이벤트 큐 모드
    .option("cloudFiles.schemaLocation", "/Volumes/prod/bronze/checkpoints/click_schema")
    .option("cloudFiles.schemaEvolutionMode", "rescue")     # 예상 외 필드는 _rescued_data에 보존
    .option("cloudFiles.rescuedDataColumn", "_rescued_data")
    .option("badRecordsPath", "/Volumes/prod/bronze/bad_records/clicks")
    .load("/Volumes/prod/raw/landing/clicks/")
    .withColumn("_source_file", col("_metadata.file_path")) # DBR 표준 파일 메타데이터 컬럼!
    .withColumn("_ingested_at", current_timestamp())
)

(
    raw_df.writeStream
    .option("checkpointLocation", "/Volumes/prod/bronze/checkpoints/click_cp")
    .trigger(availableNow=True)
    .toTable("prod.bronze.clicks_raw")
)
```

> **🎯 실전/시험 함정**: 구형 Spark의 `input_file_name()` 함수는 Unity Catalog Shared Access Mode 등에서 deprecated 되었으며, 최신 Databricks(DBR 13.3+)에서는 반드시 숨겨진 메타데이터 컬럼인 **`_metadata.file_path`** (`_metadata.file_modification_time`, `_metadata.file_size`) 를 사용해야 합니다!

---

## 7. Structured Streaming 상태 저장(Stateful) 연산 & 조인 전략

### 7.1 `dropDuplicates` vs `dropDuplicatesWithinWatermark` & RocksDB State Store

1. **기본 RocksDB State Store**: 스트리밍 집계(`groupBy`), 중복 제거(`dropDuplicates`), `flatMapGroupsWithState` 는 상태 정보를 드라이버가 아닌 **Executor 로컬 RocksDB + 클라우드 체크포인트**에 저장합니다.
2. **Watermark 없는 `dropDuplicates(["event_id"])` 의 위험**: 모든 과거 `event_id` 를 영구히 State Store에 보관하므로 몇 주 뒤 디스크/메모리 고갈 장애가 발생합니다.
3. **해결책**: `df.withWatermark("event_time", "2 hours").dropDuplicatesWithinWatermark(["event_id"])` 를 사용하면 2시간이 지난 오래된 `event_id` 상태를 RocksDB에서 안전하게 축출(Evict)합니다.

### 7.2 Stream-Static Join vs Stream-Stream Join

| 조인 유형 | 동작 메커니즘 | Watermark 필수 여부 | 주의할 실전/시험 함정 |
| :--- | :--- | :---: | :--- |
| **Stream-Static Join** | 스트리밍 Fact 테이블(`events`) + 정적 Delta 차원 테이블(`dim_users`) 조인 | **불필요** (Stateless) | Delta 차원 테이블이 갱신되면 **매 마이크로배치 시작 시 최신 버전 스냅샷을 자동 재로드**합니다. 단, `LEFT OUTER JOIN` 에서 스트림이 오른쪽이면 불가(왼쪽이 Stream이어야 함). |
| **Stream-Stream Join** | 두 개의 무한 스트림(`impressions` + `clicks`) 결합 | **양쪽 모두 Watermark + 시간 범위 조건 필수!** | Outer Join이나 상태 정리를 위해 반드시 양쪽 스트림에 `withWatermark` 와 `click_time BETWEEN imp_time AND imp_time + INTERVAL 1 HOUR` 같은 시간 범위 술어를 함께 명시해야 합니다. |

```python
# 실전 Stream-Stream Left Outer Join 예시 (광고 노출 후 30분 내 클릭 매칭)
impressions = (
    spark.readStream.table("prod.silver.ad_impressions")
    .withWatermark("imp_time", "1 hour")
)
clicks = (
    spark.readStream.table("prod.silver.ad_clicks")
    .withWatermark("click_time", "2 hours")
)

joined = impressions.join(
    clicks,
    expr("""
        impressions.ad_id = clicks.ad_id AND
        clicks.click_time >= impressions.imp_time AND
        clicks.click_time <= impressions.imp_time + interval 30 minutes
    """),
    how="leftOuter"
)
```

---

## 8. `foreachBatch` 멱등 Upsert 패턴 & Medallion 계층별 설계 원칙

### 8.1 `foreachBatch` 내부에서 반드시 지켜야 할 3가지 규칙

스트리밍에서 `MERGE INTO` 를 직접 쓸 수 없을 때 `foreachBatch(func)` 를 사용합니다.

```python
from delta.tables import DeltaTable
from pyspark.sql.window import Window
from pyspark.sql.functions import row_number, desc

def upsert_to_silver(micro_batch_df, batch_id):
    # 1. 동일 마이크로배치 내 중복 키 제거 (미제거 시 Delta MERGE Multiple Match 오류!)
    w = Window.partitionBy("order_id").orderBy(desc("updated_at"))
    dedup_df = (
        micro_batch_df
        .withColumn("_rn", row_number().over(w))
        .filter("_rn = 1")
        .drop("_rn")
    )

    # 2. Delta MERGE INTO 실행 (동일 batch_id 재시도 시에도 멱등성 보장)
    silver_tbl = DeltaTable.forName(spark, "prod.silver.orders")
    (
        silver_tbl.alias("t")
        .merge(dedup_df.alias("s"), "t.order_id = s.order_id")
        .whenMatchedDelete(condition="s.op = 'D'")
        .whenMatchedUpdateAll()
        .whenNotMatchedInsertAll(condition="s.op != 'D'")
        .execute()
    )

(
    spark.readStream.table("prod.bronze.orders_cdc")
    .writeStream
    .foreachBatch(upsert_to_silver)
    .option("checkpointLocation", "/Volumes/prod/silver/checkpoints/orders_merge_cp")
    .trigger(availableNow=True)
    .start()
)
```

- **규칙 1 (외부 SparkSession 주의)**: `foreachBatch` 함수 내부에서 전역 변수에 의존하지 말고 `micro_batch_df.sparkSession` 을 사용합니다.
- **규칙 2 (재실행 멱등성)**: 스트림 장애 복구 시 마지막 `batch_id` 가 재실행될 수 있으므로 `append` 가 아닌 **`MERGE INTO` 또는 `txnVersion` / `txnAppId` 옵션**으로 중복 삽입을 차단합니다.
- **규칙 3 (다중 테이블 분기 시 `cache()`/`persist()`)**: 한 마이크로배치 DF를 유효 테이블과 격리(Quarantine) 테이블 2곳에 쓸 때는 입력 스트림을 두 번 읽지 않도록 `micro_batch_df.persist()` 후 `unpersist()` 해야 합니다.

---

## 9. 수집 장애 트러블슈팅 플레이북 & Domain 1 시험 함정 총정리

| 장애 현상 / 문제 시나리오 | 근본 원인 | 해결 방법 / 시험 정답 |
| :--- | :--- | :--- |
| Auto Loader 실행 시 `checkpointLocation` 을 변경했더니 기존에 처리한 수백만 개 파일이 전부 다시 중복 적재됨 | Auto Loader의 파일 처리 상태(RocksDB)가 **체크포인트 디렉터리**에 저장되므로, 경로 변경 시 처음부터 전체 재수집 | 체크포인트 경로는 테이블 수명 동안 불변 유지(재처리 시에만 의도적으로 변경) |
| 기존 CSV 파일들이 들어있는 폴더에 새 파일만 추가했는데 `COPY INTO` 를 실행하니 아무것도 적재되지 않음 (또는 특정 파일 재적재 필요) | `COPY INTO` 는 멱등성 로그에 이미 적재된 파일은 자동 스킵함 | 의도적으로 재적재하려면 `COPY_OPTIONS ('force' = 'true')` 지정 |
| `trigger(availableNow=True)` 로 설정한 스트림에서 `maxFilesPerTrigger = 1000` 을 줬더니 1,000건만 처리하고 종료됨? | **아님!** `availableNow=True` 는 1,000개씩 **여러 마이크로배치로 반복 실행**해 현재 가용한 모든 파일을 끝까지 다 처리한 뒤 정상 종료함 | `once=True` 는 1개 배치에 모든 파일을 몰아넣어 OOM 유발 → 항상 `availableNow=True` 사용 |
| Bronze 테이블에서 `WHERE user_id IS NOT NULL` 필터링을 바로 적용하여 Null 데이터를 버림 | Medallion 설계 위반 — 추후 스키마/매핑 버그 발견 시 원천 재처리(Replay) 불가 | Bronze는 원천 무손실 보관(`_rescued_data` 포함), 정제/필터링은 **Silver** 에서 수행 |
| Structured Streaming 집계 쿼리에서 `outputMode("append")` 로 실행했는데 결과가 1건도 출력되지 않고 지연됨 | `append` 모드는 **Watermark가 만료되어 윈도우가 완전히 닫힌 후에만** 결과를 출력함 | 중간 갱신 결과를 즉시 보려면 `update` 또는 `complete` 모드로 변경 (단, `withWatermark` 필수 여부 확인) |

---

## 10. Kafka / Lakehouse Connect 수집, 멀티홉 스트리밍 & 성능 튜닝 Lab

### 10.1 Apache Kafka / Event Hubs → Bronze → Silver 스트리밍 파이프라인

실시간 메시지 브로커(Kafka, AWS MSK, Azure Event Hubs)에서 들어오는 바이너리 페이로드(`value`)를 파싱하고, 장애 시 오프셋 유실 없이 정확히 한 번(Exactly-Once) 처리하려면 체크포인트와 `startingOffsets` 설정을 명확히 이해해야 합니다.

```python
from pyspark.sql.functions import col, from_json, current_timestamp
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, TimestampType

event_schema = StructType([
    StructField("event_id", StringType(), False),
    StructField("user_id", StringType(), True),
    StructField("amount", DoubleType(), True),
    StructField("event_ts", TimestampType(), True),
])

# 1. Kafka에서 원천 바이너리 메시지 그대로 Bronze 적재 (Replay 보장)
kafka_raw = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "kafka-broker:9092")
    .option("subscribe", "orders.events")
    .option("startingOffsets", "earliest")        # 최초 실행 시에만 적용, 이후 checkpoint 우선!
    .option("maxOffsetsPerTrigger", 500000)       # 마이크로배치당 최대 처리량 제한으로 OOM 방어
    .load()
)

bronze_df = (
    kafka_raw
    .select(
        col("key").cast("string").alias("kafka_key"),
        col("value").cast("string").alias("raw_json"),
        col("topic"),
        col("partition"),
        col("offset"),
        col("timestamp").alias("kafka_ts"),
        current_timestamp().alias("_ingested_at"),
    )
)

# 2. Bronze -> Silver 파싱 및 워터마크 기반 중복 제거
silver_df = (
    spark.readStream.table("prod.bronze.kafka_orders")
    .withColumn("parsed", from_json(col("raw_json"), event_schema))
    .select("parsed.*", "_ingested_at")
    .filter("event_id IS NOT NULL")
    .withWatermark("event_ts", "1 hour")
    .dropDuplicatesWithinWatermark(["event_id"])
)
```

### 10.2 스트리밍 처리량 제어(`maxFilesPerTrigger` / `maxBytesPerTrigger`) & 스키마 관리 주의사항

1. **초기 백로그(Backlog) 폭주 방지**: 수개월 치 파일이 이미 쌓인 S3 버킷에 Auto Loader를 처음 연결할 때 제한을 두지 않으면 첫 번째 마이크로배치가 수백만 파일을 한꺼번에 읽으려다 클러스터가 멈춥니다. `cloudFiles.maxFilesPerTrigger` (예: `10000`) 또는 `cloudFiles.maxBytesPerTrigger` (예: `'10g'`) 를 지정하면 `trigger(availableNow=True)` 가 이를 10GB 단위 마이크로배치로 안전하게 쪼개어 처리합니다.
2. **Medallion 계층 간 재처리(Replay) 아키텍처**: Silver 변환 로직에 버그가 있었음이 3주 뒤에 발견되었을 때, Bronze 테이블을 지우지 않고 그대로 보존해 두었다면 **Silver 테이블과 Silver 체크포인트만 초기화하고 Bronze로부터 3주 치 데이터를 처음부터 다시 스트리밍(Replay)** 하여 데이터를 완벽히 복구할 수 있습니다.
3. **JSON/CSV 파싱 시 `PERMISSIVE` vs `DROPMALFORMED` vs `FAILFAST`**:
   - `PERMISSIVE` (기본값): 깨진 레코드는 컬럼을 `NULL` 로 두고 `_corrupt_record` (또는 Auto Loader의 `_rescued_data`)에 원문 보존.
   - `DROPMALFORMED`: 파싱 실패 행을 조용히 버림(감사 추적 불가하므로 운영 비권장).
   - `FAILFAST`: 깨진 행 발견 즉시 Job 실패(엄격한 계약 데이터 전용).

### 10.3 `read_files` Table-Valued Function (SQL) vs Auto Loader (PySpark) 선택 기준

- **SQL 중심 팀 & 선언적 Lakeflow 파이프라인**: `CREATE OR REFRESH STREAMING TABLE bronze_events AS SELECT * FROM STREAM read_files('/Volumes/prod/raw/events/', format => 'json', schemaEvolutionMode => 'addNewColumns');` 구문을 사용하면 Python 코드 한 줄 없이도 내부적으로 Auto Loader(`cloudFiles`) 엔진과 동일한 체크포인트·스키마 진화 기능을 SQL로 실행할 수 있습니다.
- **배치 애드혹 탐색**: `STREAM` 키워드 없이 `SELECT * FROM read_files(...)` 를 실행하면 Unity Catalog Volume이나 External Location의 원천 파일을 테이블 생성 전에 즉시 SQL로 미리보기(Schema Inspection)할 수 있습니다.
- **Streaming Watermark + State Timeout 주의**: `flatMapGroupsWithState` 또는 `applyInPandasWithState` 같은 임의 상태 연산(Arbitrary Stateful Operations)에서는 반드시 `GroupStateTimeout.EventTimeTimeout` 과 `withWatermark` 를 함께 설정해, 더 이상 이벤트가 오지 않는 비활성 세션 키가 영구적으로 메모리를 점유하지 않도록 타임아웃 정리를 구현해야 합니다.
