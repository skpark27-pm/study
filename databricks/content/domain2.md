# Domain 2: Delta Lake 3.x 내부 구조 및 성능 최적화 (25%)

> Delta Lake는 클라우드 오브젝트 스토리지(Parquet) 위에 **ACID 트랜잭션, 타임 트래블, 스키마 강제/진화, 초고속 레이아웃 최적화**를 제공하는 Lakehouse의 핵심 스토리지 레이어입니다.

---

## 1. 트랜잭션 로그 (`_delta_log`)와 ACID 격리 수준

Delta 테이블 디렉터리 내부에는 데이터 파일(`.parquet`)과 함께 **`_delta_log/`** 폴더가 존재합니다.
- 모든 커밋(`INSERT`, `UPDATE`, `DELETE`, `MERGE`, `OPTIMIZE`)은 순차 번호가 매겨진 JSON 파일(`00000000000000000000.json`, `00000001.json` ...)로 원자적(Atomic)으로 기록됩니다.
- 기본적으로 10번의 커밋마다(Delta Lake 설정에 따라 가변) 이전 상태를 압축 요약한 **Parquet Checkpoint** 파일(`00000010.checkpoint.parquet`)을 생성해 메타데이터 읽기 속도를 유지합니다.
- **Optimistic Concurrency Control (낙관적 동시성 제어)**: 두 작업이 동시에 서로 다른 파티션/파일을 수정하면 충돌 없이 커밋되지만, 동일 파일을 수정하려 하면 `ConcurrentAppendException` 등이 발생합니다(단, **Row-level Concurrency** + **Deletion Vectors** 활성화 시 동일 파일 내 다른 행 동시 수정도 허용!).

---

## 2. Liquid Clustering (`CLUSTER BY`) vs Hive Partitioning + `ZORDER BY`

**2025–2026년 Databricks 성능 최적화의 절대 표준은 Liquid Clustering** 입니다. 기존의 정적 `PARTITIONED BY` 와 `ZORDER BY` 가 가진 구조적 한계를 완전히 대체합니다.

| 비교 항목 | 구 방식: `PARTITIONED BY` + `ZORDER BY` | **신 표준: Liquid Clustering (`CLUSTER BY`)** |
| :--- | :--- | :--- |
| **스큐 및 소파일 문제** | 카디널리티 높은 컬럼 파티셔닝 시 수만 개 소파일(Small Files) 발생 | 파일 크기를 자동 균형 유지하여 **소파일/스큐 문제 근본 해결** |
| **클러스터링 방식** | `OPTIMIZE ... ZORDER BY` 실행 시마다 기존 파일 전체를 다시 스캔/재작성 | **증분(Incremental) 클러스터링** — 새로 유입된 데이터만 효율적으로 클러스터링 |
| **키 변경 유연성** | 파티션 컬럼 변경 시 **테이블 전체를 다시 써야(Full Rewrite)** 함 | `ALTER TABLE ... CLUSTER BY (new_col)` 로 **기존 데이터 재작성 없이 즉시 변경** |
| **자동 최적화** | 수동으로 컬럼 지정 필요 | **`CLUSTER BY AUTO`** — 쿼리 워크로드 패턴을 학습해 Databricks가 최적 키 자동 선택 |

```sql
-- 2026 권장: Liquid Clustering 테이블 생성 (PARTITIONED BY와 동시 사용 불가!)
CREATE TABLE prod.silver.orders (
  order_id BIGINT,
  customer_id BIGINT,
  order_date DATE,
  region STRING,
  amount DECIMAL(12, 2)
)
USING DELTA
CLUSTER BY AUTO; -- 또는 명시적 지정: CLUSTER BY (region, order_date)

-- 증분 클러스터링 실행 (Predictive Optimization 활성화 시 자동 실행됨)
OPTIMIZE prod.silver.orders;
```

> **🎯 실전/시험 함정**: `CLUSTER BY` (Liquid Clustering)는 기존 `PARTITIONED BY` 및 `ZORDER BY` 와 **함께 사용할 수 없습니다**. 시험에서 "쿼리 패턴이 자주 바뀌고 카디널리티가 높은 컬럼으로 필터링하는 대용량 테이블"이 나오면 무조건 **Liquid Clustering** 이 정답입니다.

---

## 3. Deletion Vectors (Merge-on-Read) & Photon 엔진

### Copy-on-Write (CoW) vs Merge-on-Read (MoR)

- **과거 (Copy-on-Write)**: 1억 행이 들어있는 1GB Parquet 파일에서 단 1개 행만 `DELETE` 또는 `UPDATE` 해도, 파일 전체를 메모리에 읽어 99,999,999행을 **새 Parquet 파일로 통째로 다시 써야(Write Amplification)** 했습니다.
- **현재 (Deletion Vectors — Merge-on-Read)**: `delta.enableDeletionVectors = true` (DBR 14.1+ 기본 활성화) 환경에서는 원본 Parquet 파일을 건드리지 않고, **"몇 번째 행이 삭제되었는지"만 작은 Roaring Bitmap 파일(`.bin`)에 기록**합니다. 읽기 시 비트맵을 병합해 제외하고, 이후 `OPTIMIZE` 시 물리적으로 정리(Compaction)합니다.

### Photon (C++ Vectorized Query Engine)

- JVM 기반 Spark 실행 엔진과 달리, **C++ 네이티브 벡터화(SIMD) 엔진**으로 작동하여 메모리 관리(GC 오버헤드 제거)와 CPU 캐시 효율을 극대화합니다. SQL 집계, 조인, `MERGE`, Parquet/Delta 스캔 속도를 2~8배 이상 가속합니다.

---

## 4. Time Travel, `RESTORE`, 그리고 `VACUUM` 함정

Delta Lake는 트랜잭션 로그와 이전 버전 Parquet 파일을 보존하므로 과거 시점 조회 및 복구가 가능합니다.

```sql
-- 1. 버전 번호 또는 타임스탬프로 과거 데이터 조회 (Time Travel)
SELECT * FROM prod.silver.orders VERSION AS OF 12;
SELECT * FROM prod.silver.orders TIMESTAMP AS OF '2026-10-01 09:00:00';

-- 2. 테이블 변경 이력(커밋 로그) 확인
DESCRIBE HISTORY prod.silver.orders;

-- 3. 실수로 DELETE/DROP한 데이터 이전 버전으로 즉시 복구
RESTORE TABLE prod.silver.orders TO VERSION AS OF 11;

-- 4. 더 이상 참조되지 않는 오래된 데이터 파일 물리적 삭제 (기본 보존 기간: 7일 = 168시간)
VACUUM prod.silver.orders; -- RETAIN 168 HOURS 가 기본값
```

> **🎯 실전/시험 함정**: **`VACUUM` 을 실행하면 보존 기간(기본 7일 / 168시간) 이전의 데이터 파일이 물리적으로 영구 삭제**됩니다. 따라서 `VACUUM` 실행 후에는 그 이전 버전으로 **Time Travel 조회나 `RESTORE` 가 불가능**해집니다. 또한 `RETAIN 0 HOURS` 를 강제하려면 안전 검사(`spark.databricks.delta.retentionDurationCheck.enabled = false`)를 꺼야 하며, 동시 실행 중인 스트리밍/배치 리더의 파일 읽기가 실패할 수 있으므로 프로덕션에서는 절대 권장되지 않습니다.


---

## 5. 실전 Lakehouse Lab: PySpark · Auto Loader · DLT · Unity Catalog CLI

```python
# 1. Auto Loader (cloudFiles): S3/ADLS에서 스키마 진화를 지원하며 증분 스트리밍 수집
df = (spark.readStream
    .format("cloudFiles")
    .option("cloudFiles.format", "json")
    .option("cloudFiles.schemaLocation", "dbfs:/checkpoints/orders_schema")
    .option("cloudFiles.schemaEvolutionMode", "addNewColumns")
    .load("abfss://raw@datalake.dfs.core.windows.net/orders/")
)

(df.writeStream
    .option("checkpointLocation", "dbfs:/checkpoints/orders_bronze")
    .option("mergeSchema", "true")
    .trigger(availableNow=True) # 배치처럼 모든 대기 파일 처리 후 자동 종료 (비용 절감!)
    .toTable("prod_catalog.bronze.orders")
)
```

```sql
-- 2. Delta Lake Time Travel, OPTIMIZE + LIQUID CLUSTERING, VACUUM
SELECT * FROM prod_catalog.silver.orders VERSION AS OF 12;
RESTORE TABLE prod_catalog.silver.orders TO VERSION AS OF 12;

-- 최신 Liquid Clustering: 기존 Z-ORDER 대체, 재작성 없이 클러스터링 키 변경 가능!
ALTER TABLE prod_catalog.silver.orders CLUSTER BY (customer_id, order_date);
OPTIMIZE prod_catalog.silver.orders;
VACUUM prod_catalog.silver.orders RETAIN 168 HOURS; -- 기본 7일(168시간) 미만 삭제 금지!
```

```sql
-- 3. Unity Catalog 3-Level Namespace & Fine-Grained Row/Column Security
GRANT USAGE ON CATALOG prod_catalog TO `data_analysts`;
GRANT USAGE ON SCHEMA prod_catalog.gold TO `data_analysts`;
GRANT SELECT ON TABLE prod_catalog.gold.sales_summary TO `data_analysts`;

-- 행 수준 필터(Row Filter) & 컬럼 마스킹(Column Mask)
CREATE FUNCTION prod_catalog.security.region_filter(region STRING)
RETURN IF(IS_ACCOUNT_GROUP_MEMBER('global_admins'), true, region = 'APAC');
ALTER TABLE prod_catalog.gold.sales_summary SET ROW FILTER prod_catalog.security.region_filter ON (region);
```


---

## 6. 실전 Databricks Delta Lake `MERGE INTO` (Upsert) & Streaming Deduplication Lab

```sql
-- CDC(Change Data Capture) 스트림에서 들어온 변경분을 Delta Silver 테이블에 원자적 Upsert (MERGE INTO)
MERGE INTO prod_catalog.silver.customers AS target
USING (
  -- 동일 batch 내 중복 키가 있으면 최신 타임스탬프 1건만 추출! (미제거 시 MERGE 에러 발생)
  SELECT * FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY updated_at DESC) AS rn
    FROM prod_catalog.bronze.customers_cdc
  ) WHERE rn = 1
) AS source
ON target.customer_id = source.customer_id
WHEN MATCHED AND source.op = 'DELETE' THEN DELETE
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED AND source.op != 'DELETE' THEN INSERT *;
```
> **🎯 시험 함정**: `MERGE INTO` 실행 시 **소스(`source`) 테이블에 동일한 조인 키(`customer_id`) 행이 2개 이상 중복 존재하면 Delta Lake는 `UnsupportedOperationException: Cannot perform Merge as multiple source rows matched` 오류로 실패**합니다! 반드시 `ROW_NUMBER()` 또는 `dropDuplicates()` 로 중복을 제거한 뒤 병합해야 합니다.

---

## 7. Data Skipping, Z-Order에서 Liquid Clustering 전환 및 Shallow/Deep Clone

### 7.1 Delta Lake Data Skipping & 파일 통계(`min/max/nullCount`)

Delta Lake는 모든 `.parquet` 파일이 추가될 때마다 `_delta_log/*.json` 의 `add` 액션 내부에 각 컬럼(기본 선두 32개 컬럼, `delta.dataSkippingNumIndexedCols` 로 조정)의 **`minValues`, `maxValues`, `nullCount`** 통계를 기록합니다.

- **동작 원리**: `WHERE order_date = '2026-11-10'` 쿼리가 들어오면 Spark는 데이터 파일을 열기 전에 `_delta_log` 의 통계만 먼저 읽어 `'2026-11-10'` 이 `[min, max]` 범위에 포함되지 않는 Parquet 파일은 아예 읽지 않고 건너뜁니다(**File Pruning / Data Skipping**).
- **함정**: 긴 문자열이나 UUID 컬럼 뒤에 주요 필터 컬럼이 33번째 이후에 위치하면 통계가 수집되지 않아 Data Skipping이 동작하지 않습니다! 주요 필터·클러스터링 컬럼은 **테이블 스키마의 앞쪽 32개 컬럼 내**에 배치하거나 `delta.dataSkippingStatsColumns` 로 명시해야 합니다.

### 7.2 `SHALLOW CLONE` vs `DEEP CLONE`

| 구분 | `DEEP CLONE` | `SHALLOW CLONE` |
| :--- | :--- | :--- |
| **복사 대상** | `_delta_log` + **실제 Parquet 데이터 파일 전체 복사** | `_delta_log` **메타데이터만 복사** (원본 Parquet 파일을 그대로 참조) |
| **스토리지 비용 / 속도** | 원본 크기만큼 스토리지 2배 소비, 복사 시간 소요 | **추가 스토리지 거의 0**, 수 초 내 즉시 생성 |
| **원본 `VACUUM` 영향** | 원본과 완전히 독립적이므로 원본이 `VACUUM`/`DROP` 되어도 안전 | **원본 테이블에서 `VACUUM` 으로 참조 파일이 삭제되면 Clone 테이블 조회 실패!** |
| **주요 활용처** | 운영 데이터 재해 복구(DR) 백업, 타 리전/계정 마이그레이션 | QA/개발 환경에서 수 TB 운영 테이블 대상 **무비용 즉시 테스트·실험** |

```sql
-- 개발/스테이징 테스트용 무비용 즉시 복제 (원본 영향 없음)
CREATE OR REPLACE TABLE dev.silver.orders_test
SHALLOW CLONE prod.silver.orders VERSION AS OF 42;

-- 운영 마이그레이션/백업용 완전 독립 복제 (이후 재실행 시 변경분만 증분 동기화!)
CREATE OR REPLACE TABLE backup.silver.orders_dr
DEEP CLONE prod.silver.orders;
```

---

## 8. Spark 실행 최적화: AQE · Broadcast Join · Dynamic File Pruning & Skew

### 8.1 Adaptive Query Execution (AQE) 3대 런타임 최적화

Databricks Runtime에서는 **AQE(`spark.sql.adaptive.enabled = true`)** 가 기본 활성화되어, 쿼리 실행 중 각 Stage가 끝날 때마다 실제 셔플 출력 크기와 행 수를 측정해 실행 계획을 동적으로 재작성합니다.

1. **Coalescing Post-Shuffle Partitions**: 기본 `spark.sql.shuffle.partitions = 200` 으로 인해 작은 데이터에도 200개의 빈/소형 태스크와 소파일이 생기는 문제를 런타임에 적절한 파티션 수로 자동 병합합니다.
2. **Dynamically Switching Join Strategies**: 초기 통계상 커 보였던 테이블이 필터링 후 브로드캐스트 임계치(`spark.sql.autoBroadcastJoinThreshold`, 기본 10MB) 이하로 작아지면 Sort-Merge Join을 **Broadcast Hash Join** 으로 자동 전환해 셔플을 제거합니다.
3. **Optimizing Skew Joins**: 특정 키(`customer_id = NULL` 또는 대형 거래처 1곳)에 데이터가 90% 몰려 199개 태스크는 1초 만에 끝나고 1개 태스크만 2시간 도는 **Data Skew(데이터 편향)** 를 감지하면, 편향된 파티션을 작은 조각들로 자동 분할(Split)해 병렬 처리합니다.

### 8.2 Dynamic File Pruning (DFP) & 조인 최적화 SQL Lab

- **Dynamic File Pruning (DFP)**: 조인 대상이 되는 작은 차원 테이블(`dim_store WHERE country = 'KR'`)의 필터 결과를 런타임에 큰 Fact 테이블(`fact_sales`)로 푸시다운하여, 관련된 Fact Parquet 파일만 선택적으로 읽게 만듭니다(Z-Order/Liquid Clustering과 결합 시 극대화된 성능).

```python
from pyspark.sql.functions import broadcast

# 명시적 Broadcast 힌트 + AQE 상태 확인 및 불필요한 파이썬 UDF 대신 Spark 내장 함수 사용
fact_df = spark.table("prod.silver.sales_fact")
dim_df = spark.table("prod.silver.store_dim").filter("country = 'KR'")

# 작은 차원 테이블을 모든 Executor에 복제하여 Shuffle 완전 제거
result_df = fact_df.join(broadcast(dim_df), on="store_id", how="inner")
```

> **🎯 실전/시험 함정**: 대용량 조인에서 한쪽 테이블을 강제 `broadcast()` 했는데 실제 크기가 Executor 드라이버/워커 메모리를 초과하면 **`OutOfMemoryError` 또는 `BroadcastExchange` 타임아웃(300초)** 으로 실패합니다. 또한 `SELECT *` 후 `count()` 만 하는 대신 필요한 컬럼만 먼저 프로젝션(`select`)하는 것이 Delta 컬럼형 스토리지 I/O를 줄이는 기본입니다.

---

## 9. Change Data Feed (CDF) & Row-Level Concurrency 트랜잭션 충돌 해결

### 9.1 Change Data Feed (`table_changes`) 실전 활용

Silver 테이블에서 매일 1%의 행만 `UPDATE`/`DELETE` 되는데, 이를 읽는 다운스트림 Gold 테이블이 매번 Silver 전체 10억 행을 다시 읽으면 막대한 비용이 듭니다. **CDF** 를 켜면 변경된 1%의 행과 변경 타입(`_change_type`: `insert`, `update_preimage`, `update_postimage`, `delete`)만 증분 조회할 수 있습니다.

```sql
-- 1. 기존 테이블에 CDF 활성화
ALTER TABLE prod.silver.orders SET TBLPROPERTIES (delta.enableChangeDataFeed = true);

-- 2. 버전 10 ~ 15 사이의 행 단위 변경 이력만 배치 조회
SELECT order_id, amount, _change_type, _commit_version, _commit_timestamp
FROM table_changes('prod.silver.orders', 10, 15)
WHERE _change_type IN ('insert', 'update_postimage', 'delete');
```

### 9.2 Delta Lake 동시성 충돌(Concurrency Exceptions) 진단 및 해결 매트릭스

| 예외(Exception) 유형 | 발생 원인 | 해결 방법 |
| :--- | :--- | :--- |
| **`ConcurrentAppendException`** | 두 스트림/배치가 동시에 데이터를 추가하거나, 한쪽이 읽은 조건 범위(파티션)에 다른 쪽이 `INSERT` 함 | **Liquid Clustering + Deletion Vectors (Row-level Concurrency)** 활성화, 또는 작업 간 격리된 파티션/조건(`REPLACE WHERE`) 사용 |
| **`ConcurrentDeleteReadException`** | 내가 읽고 있던 파일을 다른 동시 작업(`OPTIMIZE` 제외, `DELETE`/`OVERWRITE`)이 삭제함 | `OPTIMIZE` 는 낙관적 충돌에서 안전하나 동시 `DELETE`/`MERGE` 스케줄 겹침 회피 |
| **`MetadataChangedException`** | 두 작업이 동시에 `ALTER TABLE` / 스키마 진화(`mergeSchema`) 수행 | DDL/스키마 변경 작업 직렬화(Workflows DAG 의존성 연결) |
| **`ConcurrentTransactionException`** | 동일 스트리밍 체크포인트로 두 개의 스트림 인스턴스가 동시 실행됨 | Lakeflow Jobs `Max Concurrent Runs = 1` 설정으로 중복 실행 차단 |

---

## 10. Spark UI 진단 및 Delta 성능 트러블슈팅 플레이북

1. **Small File Problem (소파일 병목)**: 스트리밍 마이크로배치가 10초마다 10KB짜리 파일을 쏟아내어 쿼리 메타데이터 오버헤드가 커진 경우 → **`delta.autoOptimize.optimizeWrite = true` (쓰기 시 128MB 병합)** + **Predictive Optimization (`OPTIMIZE` 자동 실행)** + **Liquid Clustering (`CLUSTER BY`)** 조합 적용.
2. **Python UDF 병목 (Photon 미가속)**: Photon 엔진이 켜진 클러스터에서도 쿼리가 느릴 때 Spark UI의 Physical Plan에 **`BatchEvalPython`** 이 보인다면 일반 Python Row-by-Row UDF 때문에 JVM↔Python 직렬화가 발생 중인 것입니다 → Spark 내장 SQL 함수(`expr`, `regexp_extract`) 또는 **Pandas/Arrow Vectorized UDF** 로 교체해야 Photon/벡터화 가속이 살아납니다.
3. **Table Bloat (스토리지 비용 폭증)**: `MERGE`/`UPDATE` 를 매일 돌렸더니 실제 유효 데이터는 100GB인데 S3 버킷 용량이 5TB로 불어남 → 과거 버전 미참조 파일이 삭제되지 않은 것이므로 **`VACUUM tbl RETAIN 168 HOURS`** (또는 Predictive Optimization 활성화)로 오래된 스냅샷 파일 정리.
4. **Schema Enforcement 에러 (`AnalysisException`)**: 업스트림 스키마에 새 컬럼이 추가되어 적재가 실패할 때, 무작정 `overwriteSchema` 를 쓰면 기존 데이터가 날아가므로 **`.option("mergeSchema", "true")`** (`append` 또는 `MERGE WITH SCHEMA EVOLUTION`)를 사용해야 기존 컬럼과 데이터를 보존하면서 신규 컬럼을 추가합니다.

---

## 11. Delta Lake 고급 SQL 패턴: `MERGE WITH SCHEMA EVOLUTION` · `REPLACE WHERE` · `DESCRIBE` 진단 Lab

### 11.1 `REPLACE WHERE` 로 특정 날짜/영역만 원자적 덮어쓰기

일별 배치 파이프라인이 실패해 2026년 10월 15일 데이터만 재처리해야 할 때, `INSERT OVERWRITE` 전체나 `DELETE + INSERT` 2단계 트랜잭션을 쓰면 중간에 빈 데이터가 보일 수 있습니다. `replaceWhere` 는 **단일 ACID 커밋**으로 조건에 맞는 기존 행 삭제와 신규 행 삽입을 원자적으로 처리합니다.

```python
# 특정 일자(order_date = '2026-10-15') 범위만 단일 ACID 트랜잭션으로 안전 재적재
(
    reprocessed_df.write
    .format("delta")
    .mode("overwrite")
    .option("replaceWhere", "order_date = '2026-10-15'")
    .saveAsTable("prod.silver.orders")
)
```

```sql
-- Delta Lake 3.x / DBR 15.x+: MERGE 실행 중 소스 신규 컬럼 자동 병합 (WITH SCHEMA EVOLUTION)
MERGE WITH SCHEMA EVOLUTION INTO prod.silver.customers AS t
USING prod.bronze.customers_stage AS s
ON t.customer_id = s.customer_id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

-- 테이블 물리적 파일 수, 크기, 클러스터링 상태, Deletion Vector 적용 여부 종합 진단
DESCRIBE DETAIL prod.silver.customers;
DESCRIBE HISTORY prod.silver.customers LIMIT 10;
```

### 11.2 Delta 테이블 레이아웃 선택 최종 결정 매트릭스

| 테이블 특성 및 워크로드 | 선택할 레이아웃 전략 | 핵심 이유 |
| :--- | :--- | :--- |
| 대부분의 신규 Silver / Gold 대용량 테이블 (특히 쿼리 필터가 자주 바뀌거나 카디널리티가 높은 경우) | **Liquid Clustering (`CLUSTER BY AUTO` 또는 `CLUSTER BY (col1, col2)`)** | 소파일/스큐 문제 없음, 증분 클러스터링, 키 변경 시 테이블 재작성 불필요 |
| 외부 오픈소스 엔진(Presto/Trino 구버전) 호환을 위해 물리적 폴더 구조 분리가 꼭 필요한 경우 | **Hive Partitioning (`PARTITIONED BY (dt)`)** — 단, 파티션당 최소 1GB 이상 보장되는 저카디널리티 컬럼만! | `user_id` 나 `timestamp` 로 파티셔닝하면 수백만 개 소파일로 클러스터 마비 |
| 빈번한 단건 `UPDATE` / `DELETE` / `MERGE` 가 발생하는 CDC 테이블 | **Deletion Vectors + Row-level Concurrency** | Copy-on-Write 쓰기 증폭 제거 및 동시 쓰기 충돌(`ConcurrentAppendException`) 최소화 |
| 100GB 이하의 작거나 중간 크기 차원/마스터 테이블 | **별도 파티셔닝 없이 Delta 기본 관리 + Predictive Optimization** | 과도한 파티셔닝은 오히려 파일을 쪼개 Data Skipping 효율만 떨어뜨림 |

### 11.3 Delta Lake 스토리지 관리 & 격리 수준(Isolation Level) 심화

- **WriteSerializable vs Serializable 격리 수준**: Delta Lake의 기본 쓰기 격리 수준은 **`WriteSerializable`** 입니다. 이 모드에서는 동시 실행되는 두 `INSERT` 또는 서로 다른 조건의 `UPDATE`/`DELETE` 가 논리적 직렬화가 가능하면 충돌 없이 커밋을 허용합니다. 만약 감사 로그나 은행 원장처럼 엄격한 직렬성(Read-after-Write까지 100% 직렬)이 요구되면 `ALTER TABLE tbl SET TBLPROPERTIES ('delta.isolationLevel' = 'Serializable')` 로 상향할 수 있습니다(동시성 감소).
- **Delta Log Retention vs File Retention**:
  - `delta.deletedFileRetentionDuration` (기본 `interval 7 days`): `VACUUM` 이 삭제하지 않고 보존하는 오래된 데이터 파일(.parquet) 기간.
  - `delta.logRetentionDuration` (기본 `interval 30 days`): `_delta_log/*.json` 트랜잭션 로그가 자동 정리되기 전까지 보존되는 기간.
  - *함정*: `logRetentionDuration` 이 30일이더라도 `VACUUM` 으로 7일 이전 Parquet 파일을 지웠다면 8일 전 버전 Time Travel은 실패합니다! 장기 Time Travel이 필요하면 두 속성을 함께 늘려야 합니다.
- **Z-Order vs Liquid Clustering 실전 마이그레이션**: 기존에 `PARTITIONED BY (dt)` 로 생성된 테이블에는 바로 `ALTER TABLE ... CLUSTER BY` 를 적용할 수 없습니다(`PARTITIONED BY` 와 `CLUSTER BY` 는 상호 배타적). 반면 파티션이 없는 기존 Z-Order 테이블은 `ALTER TABLE tbl CLUSTER BY (col1, col2)` 한 줄로 즉시 Liquid Clustering으로 전환할 수 있으며, 파티션 테이블은 `CREATE OR REPLACE TABLE ... CLUSTER BY (...) AS SELECT * FROM ...` 로 마이그레이션합니다.

---

## 12. Delta Lake 트랜잭션 로그 심화 & 유지보수 엔지니어링

### 12.1 Delta Log Checkpoint Parquet · `delta.checkpointInterval` & V2 Checkpoints

Delta Lake의 `_delta_log/` 디렉터리는 매 커밋마다 순번 JSON 파일(`00000000000000000000.json`, `00000000000000000001.json`, ...)을 원자적으로 생성합니다. 하지만 커밋이 수만 번 누적되면 Spark Driver가 모든 JSON 파일을 순차 파싱하는 데 수 분이 걸립니다.

1. **전통적 Checkpoint (V1 Checkpoint)**:
   - 기본 설정인 `delta.checkpointInterval = 10` 에 따라 **10번째 커밋마다** 그때까지의 모든 유효한 파일 추가(`add`)와 삭제(`remove`) 상태를 요약한 **`.checkpoint.parquet`** 파일과 `_last_checkpoint` 포인터 파일을 자동 생성합니다.
   - 쿼리 엔진은 가장 최신 Checkpoint Parquet 파일만 읽고, 그 이후의 소수 JSON 커밋만 덧대어(Replay) 테이블 스냅샷을 밀리초 단위로 재구성합니다.
2. **V2 Checkpoints (Sidecar Files & UUID Checkpoint)**:
   - 수천만 개의 파일과 Deletion Vectors, Liquid Clustering 메타데이터를 가진 초대형 테이블에서는 단일 Checkpoint Parquet 파일 자체가 거대해져 Driver 병목이 됩니다.
   - **V2 Checkpoints**(`delta.checkpointPolicy = v2`)는 체크포인트 본문과 실제 파일 액션 목록을 **Sidecar Parquet 파일(`_delta_log/_sidecars/*.parquet`)** 로 분산 저장하며, UUID 기반 파일명을 사용해 클라우드 스토리지 쓰기/읽기 병렬성과 확장성을 획기적으로 높입니다(Liquid Clustering 및 Deletion Vectors 테이블에서 점진적 기본 적용).

### 12.2 Deletion Vectors 물리 정리: `REORG TABLE ... APPLY (PURGE)` vs `OPTIMIZE` vs `VACUUM`

Deletion Vectors(MoR)를 사용하는 테이블에서 `DELETE FROM prod.silver.users WHERE user_id = 42;` 를 실행하면, 기존 Parquet 파일은 수정되지 않고 삭제된 행의 오프셋을 표시한 **`.bin` Deletion Vector 파일**만 새로 생성됩니다. 이 상태에서는 실제 Parquet 파일 안에 여전히 `user_id = 42` 의 물리적 바이트가 남아 있습니다.

- **GDPR / 개인정보 영구 파기(Right to be Forgotten) 2단계 절차**:
  1. **`REORG TABLE ... APPLY (PURGE)`** (또는 `OPTIMIZE`): Deletion Vector로 논리 삭제 표시된 행들을 물리적으로 제외한 **새로운 Parquet 파일을 재작성**하고, 기존 Parquet 파일과 Deletion Vector 파일은 로그에서 `remove` 처리합니다. (`OPTIMIZE` 가 파일 병합과 클러스터링 재정렬까지 수행하는 반면, `REORG TABLE ... APPLY (PURGE)` 는 삭제 마킹된 행이 포함된 파일만 선별적으로 정화 재작성하므로 훨씬 빠르고 가볍습니다!)
  2. **`VACUUM tbl RETAIN 168 HOURS`**: 보존 기간 경과 후 `remove` 처리된 구형 Parquet 파일(피삭제자 데이터 포함)과 `.bin` 파일을 스토리지에서 물리적으로 영구 삭제합니다.

```sql
-- 1. Deletion Vectors에 의해 논리 삭제된 행만 물리적으로 제거하여 새 Parquet 생성 (빠른 정화)
REORG TABLE prod.silver.customers APPLY (PURGE);

-- 2. 보존 기간(기본 7일 = 168시간) 경과 후 구버전 데이터 파일 및 Deletion Vector 물리 삭제
VACUUM prod.silver.customers RETAIN 168 HOURS;
```

### 12.3 Predictive Optimization vs 수동 `OPTIMIZE`/`VACUUM`/`ANALYZE TABLE COMPUTE STATISTICS`

| 유지보수 명령 | 수행 역할 | 실행 주체 (Predictive Optimization 활성 시 vs 비활성 시) |
| :--- | :--- | :--- |
| **`OPTIMIZE`** | 소파일 병합(Bin-packing) 및 Liquid Clustering/Z-Order 데이터 재배치 | UC Managed Table + Predictive Optimization 활성 시 **자동 실행** (그 외 수동 Job 필요) |
| **`VACUUM`** | 보존 기간(기본 7일)이 지난 미참조 Parquet/DV 파일 물리 삭제 | Predictive Optimization 활성 시 **자동 실행** (스토리지 비용 낭비 자동 차단) |
| **`ANALYZE TABLE`** | Cost-Based Optimizer(CBO)를 위한 테이블 행 수·크기 및 컬럼별 NDV(고유값 수)·NULL 수·최소/최대값 통계 수집 | Predictive Optimization 활성 시 최신 통계 자동 갱신(Auto Stats) 지원 |

```sql
-- CBO(Cost-Based Optimizer)의 다중 테이블 조인 순서(Join Reordering) 및 Broadcast 판단 정확도를 높이기 위한 통계 수집
ANALYZE TABLE prod.silver.orders COMPUTE STATISTICS FOR ALL COLUMNS;

-- 특정 핵심 조인/필터 컬럼만 선별해 빠르게 통계 수집
ANALYZE TABLE prod.silver.orders COMPUTE STATISTICS FOR COLUMNS customer_id, order_date, store_id;

-- 수집된 통계 확인
DESCRIBE EXTENDED prod.silver.orders customer_id;
```

> [!NOTE]
> **CBO 정적 통계 vs AQE 동적 통계**: `ANALYZE TABLE` 은 쿼리 컴파일 시점(Static Planning)에 다중 조인 트리의 순서(예: 가장 많이 필터링되는 작은 테이블을 먼저 조인)를 최적화할 때 핵심이며, AQE는 쿼리 실행 중(Runtime) 각 Stage 완료 후 실제 크기를 보고 조인 방식을 전환합니다. 두 기능을 함께 쓰면 최적의 성능을 얻습니다.

---

## 13. 반정형 데이터(JSON / Array / Struct) & `VARIANT` 타입 심화 PySpark · Spark SQL Lab

### 13.1 `from_json` · `schema_of_json` · `explode` vs `explode_outer` · `LATERAL VIEW` 실전 Lab

현업 Lakehouse에서 Kafka나 Webhook으로부터 Bronze에 적재된 원천 `raw_payload` 문자열 컬럼은 중첩 JSON과 배열(`items: [...]`)을 포함하는 경우가 많습니다. 이때 가장 치명적인 실수가 **`explode()` 와 `explode_outer()` 의 NULL 처리 차이**를 간과하는 것입니다.

- **`explode(array_col)`**: 배열이 `NULL` 이거나 빈 배열(`[]`)인 경우 **해당 부모 행(Row) 자체를 결과에서 완전히 탈락(Drop)** 시킵니다! (예: 주문은 했으나 쿠폰 배열이 비어 있는 고객 주문이 집계에서 사라짐)
- **`explode_outer(array_col)`**: 배열이 `NULL` 이거나 빈 배열(`[]`)이어도 부모 행을 보존하고 펼쳐진 컬럼 값을 `NULL` 로 반환합니다(`LEFT OUTER JOIN` 과 동일한 안전성).

```python
from pyspark.sql.functions import col, from_json, schema_of_json, explode_outer, lit
from pyspark.sql.types import StructType, StructField, StringType, ArrayType, DoubleType

# 1. 정적/동적 스키마 정의 및 from_json 파싱
item_schema = StructType([
    StructField("sku", StringType()),
    StructField("qty", DoubleType()),
    StructField("price", DoubleType())
])
order_schema = StructType([
    StructField("order_id", StringType()),
    StructField("customer", StructType([
        StructField("id", StringType()),
        StructField("tier", StringType())
    ])),
    StructField("items", ArrayType(item_schema))
])

parsed_df = (
    spark.table("prod.bronze.raw_orders")
    .withColumn("payload", from_json(col("raw_json"), order_schema))
    # 반드시 explode_outer 사용: items가 NULL 또는 [] 인 주문도 유실하지 않음!
    .withColumn("item", explode_outer(col("payload.items")))
    .select(
        col("payload.order_id").alias("order_id"),
        col("payload.customer.id").alias("customer_id"),
        col("payload.customer.tier").alias("customer_tier"),
        col("item.sku").alias("sku"),
        col("item.qty").alias("qty"),
        col("item.price").alias("unit_price")
    )
)
```

```sql
-- SQL에서 schema_of_json 으로 샘플 문자열의 DDL 스키마를 즉시 추론하고 LATERAL VIEW OUTER 적용
SELECT
  parsed.order_id,
  parsed.customer.id AS customer_id,
  item_row.sku,
  item_row.qty
FROM prod.bronze.raw_orders
LATERAL VIEW OUTER explode(
  from_json(
    raw_json,
    'order_id STRING, customer STRUCT<id: STRING, tier: STRING>, items ARRAY<STRUCT<sku: STRING, qty: DOUBLE, price: DOUBLE>>'
  ).items
) exploded_table AS item_row;
```

### 13.2 Higher-Order Functions (`TRANSFORM` · `FILTER` · `AGGREGATE` / `REDUCE` · `EXISTS`)

배열(`ARRAY`) 컬럼 내부의 값을 변환하거나 합산하기 위해 매번 `explode()` → `groupBy()` 를 수행하면, 행 수가 수십 배 폭증했다가 다시 셔플(Shuffle)로 합쳐지는 막대한 네트워크 비용이 발생합니다. **Higher-Order Functions(고차 함수)** 를 사용하면 `explode` 와 **셔플 없이(Zero-Shuffle) 메모리 내부에서 배열을 직접 변환·필터링·집계**할 수 있습니다.

```sql
-- 1. TRANSFORM: 배열 내 모든 상품의 (qty * price) 금액 계산 배열 생성 (Zero-Shuffle)
-- 2. FILTER: 가격이 100 이상인 고가 상품만 배열 내 필터링
-- 3. AGGREGATE (또는 REDUCE): 배열 내 상품 총액을 단일 스칼라 값으로 합산
SELECT
  order_id,
  TRANSFORM(items, x -> x.qty * x.price) AS line_totals,
  FILTER(items, x -> x.price >= 100.0) AS premium_items,
  AGGREGATE(items, CAST(0.0 AS DOUBLE), (acc, x) -> acc + (x.qty * x.price)) AS order_total_amount,
  EXISTS(items, x -> x.sku LIKE 'VIP-%') AS has_vip_item
FROM prod.silver.orders_nested;
```

### 13.3 DBR 15.3+ `VARIANT` 데이터 타입 (반정형 JSON 초고속 처리)

전통적으로 JSON 데이터를 `STRING` 컬럼에 넣으면 쿼리 시마다 전체 문자열을 재파싱해야 해 느리고, `STRUCT` 로 고정하면 업스트림 JSON 필드가 바뀔 때마다 스키마 진화 충돌이 일어났습니다. **DBR 15.3+ 및 Delta Lake 4.0** 에 도입된 **`VARIANT`** 데이터 타입은 **Schema-on-read의 유연성**과 **바이너리 컬럼형 인코딩(Shredding)의 초고속 쿼리 성능**을 동시에 제공합니다.

```sql
-- 1. VARIANT 컬럼을 가진 Delta 테이블 생성 (고정 스키마 없이 반정형 페이로드 수용)
CREATE TABLE prod.bronze.events_variant (
  event_id STRING,
  ingested_at TIMESTAMP,
  payload VARIANT
) CLUSTER BY AUTO;

-- 2. parse_json()으로 JSON 문자열을 바이너리 VARIANT로 변환 적재
INSERT INTO prod.bronze.events_variant
SELECT event_id, current_timestamp(), parse_json(raw_json)
FROM prod.bronze.raw_json_staging;

-- 3. 콜론(:) 경로 탐색 및 ::TYPE 캐스팅 문법으로 초고속 조회 (기존 get_json_object 대비 수 배~수십 배 빠름)
SELECT
  event_id,
  payload:user.id::STRING AS user_id,
  payload:device.os::STRING AS device_os,
  variant_get(payload, '$.metrics.latency_ms', 'DOUBLE') AS latency_ms
FROM prod.bronze.events_variant
WHERE payload:event_type::STRING = 'checkout_completed';
```

> [!IMPORTANT]
> **시험 핵심 비교**: `STRING` 컬럼에 `get_json_object()` 를 반복 호출하는 것은 매번 텍스트 파싱 CPU를 소모하지만, **`VARIANT` 타입 (`parse_json` + `:path::TYPE`)** 은 Delta Lake의 바이너리 인코딩과 통계 추출(Shredding)을 활용해 `STRUCT` 에 근접하는 속도로 중첩 JSON을 쿼리할 수 있습니다.

---

## 14. 고난도 스큐(Skew) 완화 · 파일 크기 튜닝 & `VACUUM` 안전장치 해제 리스크

### 14.1 Data Skew 심화 대응: AQE Skew Join vs Salting(솔팅) 기법

AQE의 `spark.sql.adaptive.skewJoin.enabled = true` 는 **Sort-Merge Join** 에서 특정 파티션이 중앙값(Median)의 5배 이상 크고 `advisoryPartitionSizeInBytes` 를 초과할 때 해당 편향 파티션을 작은 조각으로 자동 분할(Split)하고 반대편 테이블의 매칭 파티션을 복제해 병목을 풉니다.

하지만 다음과 같은 경우에는 AQE Skew Join만으로는 해결되지 않으므로 **Salting(솔팅) 기법**을 직접 구현해야 합니다:
1. 조인이 아니라 **단일 테이블의 `GROUP BY skew_key` (예: `country = 'US'` 가 전체의 85%)** 집계에서 특정 리듀서 1개가 OOM으로 죽는 경우.
2. `NULL` 또는 기본값(`"UNKNOWN"`, `-1`) 키가 수억 건 몰려 있는 거대 조인.

```python
from pyspark.sql.functions import col, concat, lit, floor, rand, explode, array

SALT_FACTOR = 16

# 1. GROUP BY 편향 완화: 2단계 집계 (Salted Partial Agg -> Final Agg)
salted_agg = (
    orders_df
    .withColumn("salt", (floor(rand() * SALT_FACTOR)).cast("int"))
    .groupBy("country", "salt")
    .agg({"amount": "sum"})
    .withColumnRenamed("sum(amount)", "partial_sum")
    .groupBy("country")
    .agg({"partial_sum": "sum"})
)

# 2. 극단적 조인 Skew 수동 Salting: 큰 테이블엔 0~15 랜덤 salt, 작은 테이블엔 0~15 explode 복제
large_salted = large_df.withColumn("salt", floor(rand() * SALT_FACTOR).cast("int"))
small_exploded = small_df.withColumn("salt", explode(array([lit(i) for i in range(SALT_FACTOR)])))
joined_df = large_salted.join(small_exploded, ["join_key", "salt"])
```

### 14.2 `delta.targetFileSize` 튜닝 & `spark.databricks.delta.retentionDurationCheck.enabled` 함정

- **`delta.targetFileSize` 튜닝**: `OPTIMIZE` 및 `optimizeWrite` 가 생성하는 목표 Parquet 파일 크기는 테이블 크기에 따라 자동 조절(보통 256MB~1GB)되지만, 동시 `UPDATE`/`MERGE` 가 매우 빈번하고 포인트 룩업이 많은 테이블에서는 `ALTER TABLE tbl SET TBLPROPERTIES ('delta.targetFileSize' = '128mb')` 처럼 파일 크기를 적정 수준으로 낮춰 쓰기 재작성 범위를 줄일 수 있습니다.
- **`retentionDurationCheck.enabled = false` 의 치명적 위험성**:
  - Delta Lake는 실수로 최근 파일을 지워 실행 중인 스트리밍/배치 리더가 깨지는 것을 막기 위해 `VACUUM ... RETAIN 0 HOURS` (7일 = 168시간 미만) 실행을 **기본 차단**합니다.
  - 간혹 비용 절감이나 즉각 삭제를 위해 `spark.conf.set("spark.databricks.delta.retentionDurationCheck.enabled", "false")` 후 `VACUUM tbl RETAIN 0 HOURS` 를 실행하는 경우가 있는데, **동시에 다른 Job이 이 테이블을 읽고 있거나 쓰기 트랜잭션이 커밋 중이라면, 아직 커밋 전이거나 참조 중인 Parquet 파일까지 삭제되어 데이터 영구 손실 및 `FileNotFoundException` 테이블 손상**을 초래할 수 있습니다!
  - 따라서 운영 환경에서는 절대 `retentionDurationCheck` 를 끄지 말고, 긴급한 물리 데이터 삭제가 필요하면 `REORG TABLE ... APPLY (PURGE)` 후 최소 안전 유예 시간(예: 진행 중인 최장 Job 시간 이상)을 확보하거나 **Predictive Optimization** 에 위임하는 것이 원칙입니다.

---

## 15. Delta Lake 3.x / 4.0 상호운용성 (`UniForm`) · Column Mapping · 프로토콜 버전 관리

### 15.1 Delta Universal Format (`UniForm`): Iceberg / Hudi 클라이언트 무복제 읽기

조직 내 일부 팀이 Snowflake, Trino, BigQuery 등 **Apache Iceberg** 또는 **Apache Hudi** 리더만을 지원하는 경우에도 데이터를 복제해 두 벌로 유지할 필요가 없습니다. **Delta Lake UniForm** 을 활성화하면 Delta Lake가 커밋할 때마다 경량 Iceberg/Hudi 메타데이터를 `_delta_log` 옆에 비동기로 자동 생성해 **단일 Parquet 데이터 파일 복사본**을 모든 엔진이 동시에 읽을 수 있습니다.

```sql
-- 기존 또는 신규 Delta 테이블에 Iceberg 호환 UniForm 활성화 (Column Mapping 필수 선행!)
CREATE TABLE prod.gold.shared_metrics (
  metric_id STRING,
  metric_date DATE,
  val DOUBLE
)
TBLPROPERTIES (
  'delta.columnMapping.mode' = 'name',
  'delta.enableIcebergCompatV2' = 'true',
  'delta.universalFormat.enabledFormats' = 'iceberg'
);
```

- **주의사항**: UniForm을 켜려면 `delta.columnMapping.mode = 'name'` 과 `delta.enableIcebergCompatV2 = 'true'` 가 필수입니다. 또한 외부 Iceberg 클라이언트는 **읽기 전용(Read-Only)** 으로만 소비하고 쓰기는 Unity Catalog/Delta Lake로 일원화하는 것이 표준 아키텍처입니다.

### 15.2 Column Mapping (`RENAME` / `DROP COLUMN`) & Table Features 프로토콜 업그레이드

기본적으로 Parquet 파일은 컬럼 이름(`name`) 기반으로 저장되어 있어, Delta 테이블에서 **`ALTER TABLE ... DROP COLUMN`** 이나 **`RENAME COLUMN`** 을 실행하면 과거 Parquet 파일을 모두 다시 쓰지 않는 한 스키마 불일치가 발생합니다. 이를 논리적 메타데이터 변경만으로 0초 만에 처리하려면 **Column Mapping** 을 활성화해야 합니다.

```sql
-- Column Mapping 활성화 후 데이터 재작성 없이 즉시 컬럼 이름 변경 및 삭제
ALTER TABLE prod.silver.orders SET TBLPROPERTIES (
  'delta.columnMapping.mode' = 'name',
  'delta.minReaderVersion' = '2',
  'delta.minWriterVersion' = '5'
);

ALTER TABLE prod.silver.orders RENAME COLUMN cust_nm TO customer_name;
ALTER TABLE prod.silver.orders DROP COLUMN legacy_temp_flag;
```

- **Table Features & `DROP FEATURE` 주의**: Deletion Vectors, Liquid Clustering, Column Mapping, Type Widening 같은 최신 기능을 켜면 테이블 프로토콜 버전(`minReaderVersion`/`minWriterVersion`)이 업그레이드되며, 구형 오픈소스 Spark 리더는 해당 테이블을 읽지 못할 수 있습니다. 구형 리더와 호환이 다시 필요해진 경우 **`ALTER TABLE tbl DROP FEATURE deletionVectors;`** 명령으로 해당 기능을 안전하게 비활성화하고(내부적으로 자동 데이터 정화 수행) 프로토콜 호환성을 낮출 수 있습니다.
