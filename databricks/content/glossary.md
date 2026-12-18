# 📖 Databricks Data Engineer 대백과 용어사전

> 2025–2026년 최신 Databricks 시험 및 실무 핵심 개념을 **5대 카테고리 · 38개 심층 항목**으로 정리했습니다.

---

## 1. Lakehouse & Medallion 수집

### 1. Auto Loader (`cloudFiles`)
- **핵심 정의**: Structured Streaming 기반으로 클라우드 오브젝트 스토리지의 신규 파일을 수백만 개 규모까지 확장성 있게 증분 수집하는 엔진.
- **동작 원리**: RocksDB 기반 체크포인트로 이미 처리한 파일을 추적하며, Directory Listing 또는 클라우드 이벤트 큐(File Notification)로 신규 파일을 탐지하고 스키마 추론·진화를 자동 처리합니다.
- **실무 예시**: `spark.readStream.format("cloudFiles").option("cloudFiles.format", "json").load("/Volumes/...")`
- **시험 함정**: 수백만 개 이상의 파일이 지속적으로 들어올 때는 `COPY INTO` 가 아니라 반드시 **Auto Loader** 를 선택해야 합니다.

### 2. `COPY INTO`
- **핵심 정의**: 클라우드 스토리지의 파일을 Delta 테이블로 멱등(Idempotent)하게 적재하는 배치 SQL 명령어.
- **동작 원리**: 내부 메타데이터에 이미 로드된 파일 경로를 기록해 두어 재실행 시 중복 적재를 방지합니다.
- **실무 예시**: `COPY INTO prod.bronze.codes FROM '/Volumes/...' FILEFORMAT = CSV;`
- **시험 함정**: 수천 개 이하의 소규모·일회성 배치 적재에 적합하며, 수백만 파일 규모에서는 디렉터리 리스팅 병목이 발생합니다.

### 3. `trigger(availableNow=True)` vs `trigger(once=True)`
- **핵심 정의**: 스트리밍 파이프라인을 상시 대기(24/7) 대신 **배치처럼 가용 데이터만 처리하고 클러스터를 자동 종료**시키는 트리거 옵션.
- **동작 원리**: `once=True`는 백로그 전체를 단 1개의 마이크로배치로 처리해 OOM 위험이 있는 반면, `availableNow=True`는 `maxFilesPerTrigger` 등을 존중해 여러 마이크로배치로 안전하게 분할 처리한 뒤 종료합니다.
- **실무 예시**: `.writeStream.trigger(availableNow=True).toTable("prod.bronze.events")`
- **시험 함정**: `trigger(once=True)` 는 Deprecated 되었으므로 시험에서는 항상 **`availableNow=True`** 가 정답입니다.

### 4. Output Mode (`append` / `complete` / `update`)
- **핵심 정의**: Structured Streaming이 매 마이크로배치 결과를 싱크 테이블에 기록하는 3가지 모드.
- **동작 원리**: `append`는 신규 행만 추가(기본값), `complete`는 매번 전체 집계 테이블 재작성(집계 쿼리 전용), `update`는 변경된 집계 행만 출력합니다.
- **실무 예시**: 단순 필터/변환 스트림에는 `append`, 소규모 전체 카운트 대시보드에는 `complete` 사용.
- **시험 함정**: `groupBy()` 집계가 없는 단순 스트림에 `complete` 모드를 쓰면 런타임 에러가 발생합니다.

### 5. Watermarking (`withWatermark`)
- **핵심 정의**: 스트리밍 시간 윈도우 집계 시 지연 도착(Late-arriving) 데이터 허용 한계와 상태 메모리 정리 시점을 지정하는 기능.
- **동작 원리**: 현재 최대 이벤트 시간에서 지연 임계치(`delayThreshold`)를 뺀 워터마크 이전의 윈도우 상태를 메모리에서 제거(Eviction)합니다.
- **실무 예시**: `df.withWatermark("event_time", "15 minutes").groupBy(window("event_time", "5 minutes")).count()`
- **시험 함정**: Watermark 없이 무한 스트림에서 `groupBy` 나 `dropDuplicates` 를 수행하면 State Store가 무한히 커져 OOM이 발생합니다.

### 6. Medallion Architecture (Bronze / Silver / Gold)
- **핵심 정의**: Lakehouse에서 데이터 품질과 정제 수준에 따라 데이터를 3단계로 계층화하는 설계 패턴.
- **동작 원리**: **Bronze**(원천 그대로 Append-Only 보존) → **Silver**(정제, 중복 제거, 조인, 스키마 표준화) → **Gold**(비즈니스 KPI 집계, 스타 스키마, ML 피처).
- **실무 예시**: Kafka JSON 로그를 Bronze에 적재 후 Silver에서 `MERGE` 로 중복 제거, Gold에서 일별 매출 뷰 생성.
- **시험 함정**: 불량 데이터 삭제(Drop)를 Bronze에서 수행하면 원천 재처리(Replay)가 불가능해지므로 품질 필터링은 **Silver** 에서 수행합니다.

### 7. `foreachBatch`
- **핵심 정의**: Structured Streaming의 각 마이크로배치 출력을 DataFrame 단위로 받아 임의의 배치 로직을 실행하게 해주는 싱크 메서드.
- **동작 원리**: 스트리밍 엔진이 직접 지원하지 않는 Delta `MERGE INTO`(Upsert)나 다중 테이블 분기 쓰기를 마이크로배치마다 실행합니다.
- **실무 예시**: `.writeStream.foreachBatch(upsert_to_delta).start()`
- **시험 함정**: `foreachBatch` 내부 함수는 재시도 시 중복 실행될 수 있으므로 반드시 **멱등성(Idempotency — `MERGE` 등)** 을 보장해야 합니다.

### 8. Read Files (`read_files` TVF)
- **핵심 정의**: Spark SQL에서 클라우드 스토리지/볼륨의 CSV, JSON, Parquet 파일을 직접 쿼리하거나 스트리밍(`STREAM read_files(...)`)으로 읽는 테이블 반환 함수.
- **동작 원리**: 스키마 추론, 불량 레코드(`_rescued_data`) 캡처, Auto Loader 스트리밍 연동을 SQL만으로 간결하게 처리합니다.
- **실무 예시**: `SELECT * FROM read_files('/Volumes/prod/raw/data/', format => 'csv', header => true)`
- **시험 함정**: Lakeflow Declarative Pipelines의 Streaming Table에서 SQL로 Auto Loader를 쓸 때는 `STREAM read_files(...)` 구문을 사용합니다.

---

## 2. Delta Lake 3.x & 성능 최적화

### 9. `_delta_log` (Transaction Log)
- **핵심 정의**: Delta 테이블의 모든 ACID 트랜잭션 이력과 파일 목록을 기록하는 JSON/Checkpoint 메타데이터 디렉터리.
- **동작 원리**: 커밋마다 순차 JSON 파일(`00000.json`)이 원자적으로 생성되며, 주기적으로 상태를 요약한 `.checkpoint.parquet` 파일이 생성되어 빠른 메타데이터 조회를 보장합니다.
- **실무 예시**: 테이블 경로 내 `_delta_log/00000000000000000010.checkpoint.parquet`
- **시험 함정**: Spark는 `_delta_log` 를 읽어 필요한 Parquet 파일만 스캔(Data Skipping)하므로 S3 디렉터리 전체를 `LIST` 하지 않습니다.

### 10. Liquid Clustering (`CLUSTER BY` / `CLUSTER BY AUTO`)
- **핵심 정의**: 정적 파티셔닝과 `ZORDER BY` 를 대체하는 Delta Lake 차세대 동적 데이터 레이아웃 최적화 기법.
- **동작 원리**: 데이터 스큐나 소파일 문제 없이 균형 잡힌 파일 크기를 유지하며, 증분 클러스터링을 지원하고 클러스터 키 변경 시 기존 데이터를 재작성할 필요가 없습니다.
- **실무 예시**: `CREATE TABLE t (...) CLUSTER BY AUTO;` 또는 `ALTER TABLE t CLUSTER BY (region, dt);`
- **시험 함정**: Liquid Clustering(`CLUSTER BY`)은 `PARTITIONED BY` 및 `ZORDER BY` 와 **동시에 사용할 수 없습니다**.

### 11. Deletion Vectors (Merge-on-Read, MoR)
- **핵심 정의**: `DELETE`/`UPDATE`/`MERGE` 시 Parquet 파일 전체를 복사-재작성(CoW)하지 않고 삭제된 행의 위치만 비트맵으로 기록하는 기능.
- **동작 원리**: 소량의 행 변경 시 Roaring Bitmap(`.bin`) 파일만 생성해 쓰기 증폭을 없애고, 읽기 시 비트맵을 적용해 제외하며, 이후 `OPTIMIZE` 시 물리적으로 병합 정리됩니다.
- **실무 예시**: `TBLPROPERTIES ('delta.enableDeletionVectors' = 'true')` (DBR 14.1+ 기본 활성화)
- **시험 함정**: Deletion Vectors가 켜져 있으면 **Row-level Concurrency** 가 활성화되어 동일 파일 내 다른 행을 수정하는 동시 트랜잭션도 충돌 없이 성공합니다.

### 12. `OPTIMIZE` (Bin-Packing Compaction)
- **핵심 정의**: 수많은 작은 Parquet 파일들을 읽기 성능에 최적인 큰 파일(기본 약 1GB 목표)로 병합(Compaction)하는 명령어.
- **동작 원리**: 스트리밍 적재로 발생한 Small File Problem을 해결해 쿼리 I/O 오버헤드를 줄이고, Liquid Clustering이나 Deletion Vector 물리적 정리를 수행합니다.
- **실무 예시**: `OPTIMIZE prod.silver.orders;`
- **시험 함정**: `OPTIMIZE` 는 기존 작은 파일들을 논리적으로만 교체하므로, 물리적 스토리지 비용을 줄이려면 보존 기간 경과 후 `VACUUM` 이 뒤따라야 합니다.

### 13. `VACUUM` & 7일(168시간) 보존 규칙
- **핵심 정의**: Delta 트랜잭션 로그에서 더 이상 참조되지 않는 오래된 데이터 파일 및 삭제된 Deletion Vector를 물리적으로 영구 삭제하는 명령어.
- **동작 원리**: 기본 보존 기간은 **168시간(7일)** 이며, 이 기간 내의 파일은 Time Travel과 동시 실행 중인 장기 쿼리 보호를 위해 삭제하지 않습니다.
- **실무 예시**: `VACUUM prod.silver.orders RETAIN 168 HOURS;`
- **시험 함정**: `VACUUM` 실행 후에는 보존 기간 이전 버전으로 **Time Travel 조회나 `RESTORE` 가 영구히 불가능**합니다.

### 14. Time Travel (`VERSION AS OF` / `TIMESTAMP AS OF`)
- **핵심 정의**: Delta Lake의 트랜잭션 로그와 이전 Parquet 파일을 이용해 과거 특정 버전 또는 시점의 테이블 상태를 조회하는 기능.
- **동작 원리**: `_delta_log` 에서 해당 시점까지 유효했던 파일 스냅샷을 재구성해 읽기 전용으로 쿼리합니다.
- **실무 예시**: `SELECT * FROM prod.silver.orders VERSION AS OF 5;`
- **시험 함정**: Time Travel 가능 기간은 `VACUUM` 이 실행되지 않고 로그(`delta.logRetentionDuration`, 기본 30일)와 데이터 파일이 남아있는 범위로 제한됩니다.

### 15. `RESTORE TABLE`
- **핵심 정의**: 실수로 데이터를 삭제하거나 잘못된 `UPDATE` 를 수행했을 때 Delta 테이블을 과거 특정 버전으로 즉시 되돌리는 명령어.
- **동작 원리**: 과거 버전의 파일 스냅샷을 가리키는 새로운 커밋을 `_delta_log` 에 추가하므로 데이터 복사 없이 즉시 복구됩니다.
- **실무 예시**: `RESTORE TABLE prod.silver.orders TO VERSION AS OF 4;`
- **시험 함정**: `VACUUM` 으로 이전 버전 파일이 이미 삭제되었다면 `RESTORE` 도 실패합니다.

### 16. `MERGE INTO` (Upsert & Deduplication)
- **핵심 정의**: 소스 데이터와 타겟 Delta 테이블을 조건으로 매칭해 `UPDATE`, `DELETE`, `INSERT` 를 단일 ACID 트랜잭션으로 처리하는 SQL 구문.
- **동작 원리**: `WHEN MATCHED` 와 `WHEN NOT MATCHED` 분기를 통해 CDC 반영, 중복 제거, SCD 구현에 사용됩니다.
- **실무 예시**: `MERGE INTO target t USING source s ON t.id = s.id WHEN MATCHED THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *;`
- **시험 함정**: 소스 테이블에 동일 조인 키가 2개 이상 중복 존재하면 `MERGE` 실행 시 모호성 에러(Multiple matches)가 발생하므로 소스 중복 제거가 선행되어야 합니다.

### 17. Photon Engine
- **핵심 정의**: Databricks가 C++로 처음부터 새로 작성한 벡터화(SIMD) 쿼리 실행 엔진.
- **동작 원리**: JVM 가비지 컬렉션 오버헤드를 제거하고 CPU L1/L2 캐시 친화적인 컬럼형 메모리 레이아웃으로 Spark SQL, DataFrame, Delta `MERGE` 성능을 수 배 가속합니다.
- **실무 예시**: SQL Warehouse(기본 내장) 또는 클러스터 생성 시 `Use Photon Acceleration` 체크.
- **시험 함정**: Photon은 Python UDF 내부 코드 자체를 C++로 변환하지는 못하며, 내장 Spark SQL 함수 및 Pandas/Arrow UDF 사용 시 최대 효과를 냅니다.

### 18. Predictive Optimization
- **핵심 정의**: Unity Catalog Managed 테이블을 대상으로 Databricks가 쿼리 패턴과 파일 상태를 분석해 `OPTIMIZE`, `VACUUM`, `ANALYZE`(통계 수집)를 자동 실행하는 기능.
- **동작 원리**: 엔지니어가 수동으로 최적화 Job을 스케줄링하지 않아도 AI 기반으로 유지보수를 자동 수행합니다.
- **실무 예시**: 카탈로그/스키마 레벨에서 `ENABLE PREDICTIVE OPTIMIZATION` 설정.
- **시험 함정**: Predictive Optimization은 Unity Catalog **Managed Table** 에서만 완전히 지원됩니다(External Table 미지원).

### 19. Change Data Feed (CDF)
- **핵심 정의**: Delta 테이블에서 발생한 행 단위 변경 이력(`insert`, `update_preimage`, `update_postimage`, `delete`)을 스트림/배치로 읽어오는 기능.
- **동작 원리**: `delta.enableChangeDataFeed = true` 설정 시 `_change_data` 메타데이터를 기록해 다운스트림 테이블로 변경분만 효율적으로 전파합니다.
- **실무 예시**: `SELECT * FROM table_changes('prod.silver.orders', 2, 5)`
- **시험 함정**: 단순 `INSERT` 만 발생하는 Append-Only 테이블에서는 `_change_data` 폴더를 별도로 생성하지 않고 기존 Parquet 파일에서 직접 읽습니다.

### 20. Schema Enforcement vs Schema Evolution
- **핵심 정의**: 쓰기 시점 스키마 불일치 차단(Enforcement)과 신규 컬럼 자동 병합(Evolution) 메커니즘.
- **동작 원리**: Delta Lake는 기본적으로 쓰기 시 스키마를 엄격히 검증해 오염을 막으며, `.option("mergeSchema", "true")` 또는 `MERGE WITH SCHEMA EVOLUTION` 지정 시에만 신규 컬럼 추가를 허용합니다.
- **실무 예시**: `df.write.option("mergeSchema", "true").mode("append").saveAsTable("...")`
- **시험 함정**: 기존 컬럼의 데이터 타입이 호환되지 않게 변경되는 경우(예: `INT` → `STRING`)는 `mergeSchema` 가 아니라 `overwriteSchema = true` 와 전체 덮어쓰기가 필요합니다.

---

## 3. Lakeflow 파이프라인, Jobs & DABs

### 21. Lakeflow Spark Declarative Pipelines (구 DLT)
- **핵심 정의**: Streaming Table, Materialized View, Expectations, AUTO CDC를 선언적으로 정의하면 의존성과 증분 처리를 자동 오케스트레이션하는 프레임워크.
- **동작 원리**: `Triggered`(주기적 실행 후 종료) 또는 `Continuous`(초저지연 상시 실행) 모드로 파이프라인 DAG를 자동 최적화합니다.
- **실무 예시**: `@dp.table` 데코레이터 또는 `CREATE OR REFRESH STREAMING TABLE` SQL로 파이프라인 정의.
- **시험 함정**: 구 명칭인 Delta Live Tables(DLT)와 동일한 개념이며, `dlt` 모듈 대신 최신 `pyspark.pipelines` (`dp`) 네임스페이스가 표준입니다.

### 22. Streaming Table vs Materialized View
- **핵심 정의**: Lakeflow 파이프라인의 두 가지 핵심 테이블 유형.
- **동작 원리**: **Streaming Table**은 Append-Only 원천을 정확히 한 번(Exactly-Once) 증분 처리하고, **Materialized View**는 집계·조인 결과를 저장하며 변경분만 자동 증분 재계산(Enzyme 엔진)합니다.
- **실무 예시**: Bronze/Silver 수집은 Streaming Table, Gold 일별 매출 집계는 Materialized View.
- **시험 함정**: 원천 데이터에 `UPDATE`/`DELETE` 가 빈번하고 집계 결과를 최신화해야 한다면 Streaming Table이 아니라 **Materialized View** 를 써야 합니다.

### 23. Expectations (`EXPECT` / `DROP` / `FAIL`)
- **핵심 정의**: Lakeflow 파이프라인 실행 중 데이터 품질 제약 조건을 검증하고 위반 시 동작을 제어하는 선언적 규칙.
- **동작 원리**: 기본(`EXPECT`)은 경고 로그만 남기고 적재, `ON VIOLATION DROP ROW`는 위반 행만 폐기, `ON VIOLATION FAIL UPDATE`는 파이프라인을 즉시 중단합니다.
- **실무 예시**: `CONSTRAINT valid_id EXPECT (id IS NOT NULL) ON VIOLATION FAIL UPDATE`
- **시험 함정**: `DROP ROW` 는 잘못된 행을 별도 테이블로 자동 이동(Quarantine)시키지 않고 단순히 폐기 및 메트릭 기록만 수행합니다.

### 24. AUTO CDC (`APPLY CHANGES INTO`) & SCD Type 1 / 2
- **핵심 정의**: 원천 변경 로그(CDC)를 기반으로 타겟 테이블에 최신 상태 덮어쓰기(SCD 1) 또는 이력 보존(SCD 2)을 자동 구현하는 기능.
- **동작 원리**: `SEQUENCE BY` 컬럼으로 늦게 도착한 구버전 이벤트를 필터링하고, SCD Type 2 선택 시 `__START_AT` 과 `__END_AT` 컬럼을 자동 관리합니다.
- **실무 예시**: `AUTO CDC INTO target FROM STREAM(src) KEYS (id) SEQUENCE BY ts STORED AS SCD TYPE 2;`
- **시험 함정**: SCD Type 2 테이블에서 현재 유효한 최신 레코드를 조회하는 조건은 `WHERE __END_AT IS NULL` 입니다.

### 25. Lakeflow Jobs (구 Workflows) & Repair Run
- **핵심 정의**: Notebook, SQL, Python, Pipeline, dbt 등 다양한 태스크를 DAG 의존성으로 묶어 스케줄링·모니터링하는 오케스트레이터.
- **동작 원리**: 태스크 실패 시 전체 Job을 처음부터 다시 돌리지 않고, **Repair and Rerun** 으로 실패한 태스크와 그 하위 의존 태스크만 재실행합니다.
- **실무 예시**: `Bronze_Ingest` → `Silver_Transform` → `Gold_Aggregate` 3단계 태스크 DAG 구성.
- **시험 함정**: 프로덕션 Job에는 All-Purpose Cluster 대신 단가가 훨씬 저렴한 **Job Compute** 또는 **Serverless Compute** 를 사용해야 합니다.

### 26. Declarative Automation Bundles (DABs — `databricks.yml`)
- **핵심 정의**: Jobs, Pipelines, 권한, 클러스터 설정을 YAML 코드로 정의해 Dev/Staging/Prod 환경에 일관되게 배포하는 IaC/CI-CD 도구.
- **동작 원리**: `databricks bundle validate` → `deploy` → `run` 명령으로 배포하며 `dev` 타겟에서는 리소스 접두사 격리와 스케줄 중지를 자동 적용합니다.
- **실무 예시**: GitHub Actions에서 PR 머지 시 `databricks bundle deploy -t prod` 실행.
- **시험 함정**: DABs는 기존의 수동 UI 클릭이나 구형 `databricks-cli` 레거시 스크립트를 대체하는 공식 배포 표준입니다.

### 27. Databricks Git Folders (구 Repos)
- **핵심 정의**: Databricks 워크스페이스와 Git 저장소(GitHub, GitLab, Azure DevOps)를 연동해 노트북과 `.py`/`.sql` 파일을 버전 관리하는 기능.
- **동작 원리**: 브랜치 생성, 커밋, 푸시, 풀 리퀘스트 협업을 UI에서 직접 지원하며 Job 실행 시 특정 Git 브랜치/태그를 직접 참조할 수 있습니다.
- **실무 예시**: Production Job 소스를 `Workspace` 경로가 아닌 `Git repository (main branch)` 로 지정해 불변성 확보.
- **시험 함정**: 프로덕션 Job이 개인 사용자의 Git Folder 브랜치를 바라보게 하면 안 되며, 서비스 프린시펄 또는 전용 Git 참조를 써야 합니다.

---

## 4. Unity Catalog, 보안 & 거버넌스

### 28. 3-Level Namespace (`catalog.schema.table`)
- **핵심 정의**: Unity Catalog에서 모든 데이터와 AI 자산을 식별하는 최상위 3계층 논리 구조.
- **동작 원리**: Account-level Metastore 아래 `Catalog`(환경/사업부) → `Schema`(도메인/DB) → `Table / View / Volume / Function / Model` 순으로 계층화됩니다.
- **실무 예시**: `SELECT * FROM prod.finance.transactions`
- **시험 함정**: 구형 `hive_metastore` 는 2단계(`schema.table`) 구조이며 계정 통합 거버넌스나 계보 추적을 지원하지 않습니다.

### 29. Managed Table vs External Table (`DROP TABLE`)
- **핵심 정의**: 테이블의 데이터 파일 수명주기를 Unity Catalog가 직접 관리하는지(Managed) 외부 경로에 위임하는지(External)의 구분.
- **동작 원리**: `DROP TABLE` 시 **Managed Table**은 메타데이터와 스토리지 파일 모두 삭제(7일간 `UNDROP` 가능)되지만, **External Table**은 메타데이터만 삭제되고 클라우드 파일은 보존됩니다.
- **실무 예시**: `CREATE TABLE t (id INT) LOCATION 's3://ext-bucket/t/';` (External)
- **시험 함정**: 외부 엔진과의 직접 파일 공유 목적이 없다면 성능·최적화·관리 측면에서 **Managed Table** 이 기본 권장입니다.

### 30. Unity Catalog Volumes (`/Volumes/...`)
- **핵심 정의**: 테이블 형태가 아닌 비정형 파일(CSV, JSON, PDF, 이미지, ML 모델 가중치)을 거버넌스 하에 저장·접근하는 Unity Catalog 객체.
- **동작 원리**: 레거시 DBFS Root(`/dbfs/`)를 대체하며, `READ VOLUME` / `WRITE VOLUME` 권한으로 파일 단위 접근 통제를 적용합니다.
- **실무 예시**: `spark.read.json("/Volumes/prod/raw/landing_vol/events.json")`
- **시험 함정**: Unity Catalog 활성 환경에서 신규 파이프라인의 랜딩 존이나 체크포인트 경로로 DBFS Root를 사용하면 안 되고 **Volumes** 를 써야 합니다.

### 31. `USE CATALOG` / `USE SCHEMA` 권한 상속
- **핵심 정의**: Unity Catalog에서 하위 객체(`SELECT ON TABLE`)를 조회하기 위해 반드시 선행되어야 하는 상위 탐색 권한.
- **동작 원리**: 테이블에 `SELECT` 권한이 있어도 상위 Catalog에 `USE CATALOG`, 상위 Schema에 `USE SCHEMA` 가 없으면 접근이 거부됩니다.
- **실무 예시**: `GRANT USE CATALOG ON CATALOG prod TO analysts; GRANT USE SCHEMA ON SCHEMA prod.gold TO analysts;`
- **시험 함정**: 권한 모델 문제에서 `SELECT` 만 부여하고 `USE CATALOG / USE SCHEMA` 가 빠진 선지는 반드시 오답입니다.

### 32. ABAC (Governed Tags 기반 동적 보안)
- **핵심 정의**: 테이블/컬럼에 부착된 **Governed Tags** 속성을 기반으로 행 필터(Row Filter)와 컬럼 마스킹(Column Mask)을 계정 전역에 자동 적용하는 정책 엔진.
- **동작 원리**: 개별 테이블마다 수동으로 뷰나 함수를 연결할 필요 없이, 태그(`pii=ssn`)가 감지되면 즉시 마스킹 정책이 상속·강제됩니다.
- **실무 예시**: `sensitivity=high` 태그가 붙은 모든 컬럼을 일반 분석가에게 자동 마스킹 처리.
- **시험 함정**: 일반 사용자 정의 태그는 누구나 수정할 수 있어 보안 정책에 쓸 수 없으며, 반드시 관리자 승인 기반의 **Governed Tags** 를 써야 합니다.

### 33. Dynamic Views (`is_account_group_member`)
- **핵심 정의**: 쿼리 실행 사용자의 그룹 멤버십에 따라 특정 컬럼을 마스킹하거나 행을 필터링해 보여주는 읽기 전용 뷰.
- **동작 원리**: 뷰 정의 내부에 `CASE WHEN is_account_group_member('hr_admin') THEN salary ELSE NULL END` 조건을 삽입합니다.
- **실무 예시**: 단일 고객 테이블을 기반으로 부서별 접근 범위가 다른 통합 뷰 제공.
- **시험 함정**: 구형 `is_member()` 대신 Unity Catalog 계정 레벨 그룹을 정확히 인식하는 **`is_account_group_member()`** 사용이 표준입니다.

### 34. Delta Sharing
- **핵심 정의**: 데이터 복제나 벤더 종속 없이 조직 간·플랫폼 간 라이브 데이터를 안전하게 공유하는 오픈 프로토콜.
- **동작 원리**: Provider가 Unity Catalog에서 Share를 생성하고 Recipient에 토큰 또는 D2D(Databricks-to-Databricks) 권한을 부여하면, Recipient가 원본 스토리지를 직접 읽습니다.
- **실무 예시**: 외부 파트너사(Python Pandas/Power BI 사용자 포함)에게 매일 최신 판매 데이터 제로 카피 공유.
- **시험 함정**: 타 클라우드(예: AWS → Azure) 간 공유 시에는 수신 측에서 복제 비용 없이 읽거나, 필요 시 클라우드 간 이그레스 비용을 고려해야 합니다.

### 35. Lakehouse Federation
- **핵심 정의**: 외부 RDBMS 및 데이터 웨어하우스(PostgreSQL, MySQL, Snowflake, BigQuery 등) 데이터를 이관하지 않고 Databricks에서 직접 쿼리·조인하는 기능.
- **동작 원리**: Unity Catalog에 `CONNECTION` 과 `FOREIGN CATALOG` 를 생성해 Predicate Pushdown으로 외부 소스를 실시간 조회합니다.
- **실무 예시**: 마이그레이션 전 레거시 Oracle DB 테이블과 Delta Lake 테이블을 단일 SQL로 조인.
- **시험 함정**: 대용량 반복 분석 워크로드는 Federation으로 매번 원천을 두드리지 말고 Delta Lake로 수집(Ingestion)해 캐싱하는 것이 성능·비용상 유리합니다.

### 36. System Tables (`system.billing` / `system.access`)
- **핵심 정의**: 계정 내 모든 워크스페이스의 비용(DBU), 감사 로그(Audit), 데이터 계보(Lineage)가 자동 적재되는 Unity Catalog 내장 분석 테이블.
- **동작 원리**: `system.billing.usage`, `system.access.audit`, `system.access.table_lineage` 등을 SQL로 직접 쿼리해 모니터링 대시보드를 구축합니다.
- **실무 예시**: `SELECT sku_name, sum(usage_quantity) FROM system.billing.usage GROUP BY 1;`
- **시험 함정**: System Tables는 **Account Admin** 이 스키마를 활성화해야 조회할 수 있으며 읽기 전용입니다.

---

## 5. 컴퓨트, SQL & 운영

### 37. Serverless SQL Warehouse vs Classic/Pro Warehouse
- **핵심 정의**: BI 및 SQL 쿼리 워크로드를 위해 Databricks가 관리하는 탄력적 SQL 컴퓨트 엔드포인트.
- **동작 원리**: **Serverless**는 클라우드 인스턴스 할당 대기 없이 **수 초 내 즉시 시작(Instant Start)** 되고 지능형 오토스케일링(IWM)을 제공하며 Photon이 기본 탑재됩니다.
- **실무 예시**: 갑작스러운 대시보드 트래픽 스파이크에 대응하는 BI 전용 엔드포인트.
- **시험 함정**: 비용 효율과 즉각적 응답이 모두 중요한 간헐적 SQL 워크로드에는 Always-on Classic 클러스터보다 **Serverless SQL Warehouse** 가 최적입니다.

### 38. Service Principal vs Personal Access Token (PAT)
- **핵심 정의**: 프로덕션 자동화(Jobs, DABs, CI/CD) 실행 주체 인증 방식의 구분.
- **동작 원리**: **Service Principal**은 특정 개인 계정에 종속되지 않는 비인간(Non-human) ID로, 직원이 퇴사하더라도 파이프라인이 중단되지 않고 OAuth M2M 토큰으로 안전하게 인증됩니다.
- **실무 예시**: 프로덕션 Lakeflow Job의 `Run as` 주체를 개인 계정이 아닌 `sp-prod-etl` 로 지정.
- **시험 함정**: 프로덕션 파이프라인을 개인 계정의 PAT로 실행하면 퇴사·권한 변경 시 장애가 발생하므로 시험에서는 항상 **Service Principal** 이 정답입니다.
