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
