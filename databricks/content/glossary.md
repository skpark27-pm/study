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

---

## 6. Spark 실행 최적화, 스트리밍 조인 & 클론

### 39. Adaptive Query Execution (AQE)
- **핵심 정의**: Spark 3.x / Databricks에서 쿼리 실행 도중 수집된 런타임 통계를 바탕으로 실행 계획을 동적으로 최적화하는 엔진 기능.
- **동작 원리**: 셔플 후 작은 파티션을 자동 병합(Coalescing), 큰 조인을 Broadcast Join으로 동적 전환, 편향된 파티션을 분할하는 Skew Join 최적화를 수행합니다.
- **실무 예시**: `spark.sql.shuffle.partitions` 를 수동 튜닝하지 않아도 소규모 데이터 출력 시 소파일 생성을 자동 억제.
- **시험 함정**: AQE는 쿼리 시작 전 정적 카탈로그 통계가 아니라 **각 Stage 완료 후 실제 런타임 메트릭**을 기준으로 동작합니다.

### 40. Broadcast Hash Join (`broadcast()`)
- **핵심 정의**: 대용량 테이블과 소용량 차원 테이블을 조인할 때 네트워크 셔플(Shuffle) 없이 작은 테이블 전체를 모든 Executor 메모리에 복제하는 조인 전략.
- **동작 원리**: `spark.sql.autoBroadcastJoinThreshold`(기본 10MB) 이하의 테이블을 드라이버가 모아 Executor로 브로드캐스트하므로 대용량 Fact 테이블의 이동이 0이 됩니다.
- **실무 예시**: `fact_orders.join(broadcast(dim_stores), "store_id")`
- **시험 함정**: 브로드캐스트 대상 테이블이 실제로는 수 GB로 크면 드라이버/워커 **Out-Of-Memory(OOM)** 장애를 유발합니다.

### 41. Dynamic File Pruning (DFP)
- **핵심 정의**: 스타 스키마 조인 시 작은 차원 테이블의 필터 결과를 런타임에 큰 Fact Delta 테이블 스캔으로 전달해 불필요한 Parquet 파일 읽기를 건너뛰는 최적화.
- **동작 원리**: 조인 키로 클러스터링/파티셔닝된 Fact 테이블에서 차원 테이블 필터에 매칭되는 파일 통계(`min/max`) 범위 밖의 파일을 스킵합니다.
- **실무 예시**: `dim_date` 에서 최근 7일만 필터링해 `fact_sales` 와 조인할 때 전체 수년 치 파일 중 최근 7일 관련 파일만 스캔.
- **시험 함정**: 정적 파티션 프루닝(Partition Pruning)은 리터럴 `WHERE` 절에만 동작하지만, DFP는 **조인을 통한 동적 필터링**까지 가속합니다.

### 42. Data Skipping (`minValues` / `maxValues`)
- **핵심 정의**: Delta Lake가 Parquet 파일을 열지 않고 `_delta_log` 에 저장된 컬럼별 최소/최대값 통계를 이용해 쿼리 조건과 무관한 파일을 건너뛰는 기능.
- **동작 원리**: 기본적으로 테이블의 앞쪽 32개 컬럼(`delta.dataSkippingNumIndexedCols`)에 대해 통계를 자동 수집합니다.
- **실무 예시**: `CLUSTER BY (customer_id)` 또는 `OPTIMIZE ZORDER BY` 로 유사 값을 같은 파일에 모아두면 Data Skipping 효율이 극대화됨.
- **시험 함정**: 주요 필터 컬럼이 33번째 이후에 있고 통계 설정을 안 바꾸면 Data Skipping이 작동하지 않아 Full Scan이 발생합니다.

### 43. Shallow Clone vs Deep Clone (`CLONE`)
- **핵심 정의**: 기존 Delta 테이블을 복제할 때 메타데이터만 복제(`SHALLOW`)하거나 데이터 파일까지 독립 복제(`DEEP`)하는 기능.
- **동작 원리**: **Shallow Clone** 은 원본 Parquet 파일을 참조하므로 0초대에 스토리지 비용 없이 생성되지만 원본 `VACUUM` 에 영향을 받습니다. **Deep Clone** 은 파일까지 복사해 완전히 독립된 백업/마이그레이션 본을 만듭니다.
- **실무 예시**: 개발 테스트 테이블은 `SHALLOW CLONE`, 리전 간 DR 백업은 `DEEP CLONE`.
- **시험 함정**: Shallow Clone 대상 원본 테이블에서 `VACUUM` 이 오래된 파일을 지우면 Clone 테이블 조회 시 `FileNotFoundException` 이 발생합니다.

### 44. Auto Loader File Notification vs Directory Listing
- **핵심 정의**: Auto Loader(`cloudFiles`)가 클라우드 스토리지의 신규 파일을 탐지하는 2가지 메커니즘.
- **동작 원리**: **Directory Listing** 은 주기적 `LIST` API 호출로 간단히 탐지하고, **File Notification** 은 SNS/SQS, Event Grid 등 클라우드 이벤트 큐를 구독해 수억 개 파일 규모에서도 지연 없이 수신합니다.
- **실무 예시**: `.option("cloudFiles.useNotifications", "true")`
- **시험 함정**: 수백만~수억 개 파일이 쌓이는 깊은 디렉터리에서는 Directory Listing이 느리고 비용이 크므로 **File Notification** 이 정답입니다.

### 45. `_rescued_data` & `badRecordsPath`
- **핵심 정의**: 데이터 수집 시 스키마 불일치나 파싱 오류 레코드가 전체 파이프라인을 중단시키지 않도록 별도 격리·보존하는 메커니즘.
- **동작 원리**: Auto Loader 및 `read_files` 의 `_rescued_data` 컬럼은 타입 충돌·신규 필드를 JSON 문자열로 자동 저장하고, `badRecordsPath` 는 깨진 JSON/CSV 파일 경로와 원인을 로그 파일로 분리합니다.
- **실무 예시**: `.option("cloudFiles.schemaEvolutionMode", "rescue")`
- **시험 함정**: 스키마 위반 레코드를 버리지 않고 원천 데이터를 100% 보존해야 하는 Bronze 계층에서 핵심적으로 활용됩니다.

### 46. `_metadata` Hidden Column (`_metadata.file_path`)
- **핵심 정의**: 파일 기반 소스(Parquet, JSON, CSV, Auto Loader)를 읽을 때 원본 파일 경로·크기·수정시각을 추출하는 Databricks 표준 메타데이터 구조체 컬럼.
- **동작 원리**: `SELECT *, _metadata.file_path FROM read_files(...)` 처럼 명시적 프로젝션 시 자동 제공됩니다.
- **실무 예시**: Bronze 적재 시 감사 추적용 `_source_file` 컬럼으로 `_metadata.file_path` 기록.
- **시험 함정**: 구형 Spark의 `input_file_name()` 대신 Unity Catalog 및 Photon 호환 표준인 **`_metadata.file_path`** 를 사용해야 합니다.

### 47. Stream-Static Join vs Stream-Stream Join
- **핵심 정의**: 무한 스트리밍 DataFrame을 정적 테이블(Stream-Static) 또는 다른 스트리밍 DataFrame(Stream-Stream)과 결합하는 패턴.
- **동작 원리**: **Stream-Static** 은 상태(State) 저장 없이 매 마이크로배치마다 최신 Delta 정적 테이블 스냅샷을 읽어 조인합니다. **Stream-Stream** 은 양쪽 이벤트를 버퍼링해야 하므로 **양쪽 모두 `withWatermark` 와 시간 범위 조인 조건**이 필수입니다.
- **실무 예시**: 실시간 클릭 스트림과 사용자 마스터 Delta 테이블 조인(Stream-Static) / 노출 스트림과 30분 내 클릭 스트림 조인(Stream-Stream).
- **시험 함정**: Stream-Static 조인에서 정적 Delta 테이블이 업데이트되면 스트림을 재시작하지 않아도 다음 배치부터 최신 값이 자동 반영됩니다.

### 48. `dropDuplicatesWithinWatermark` & RocksDB State Store
- **핵심 정의**: 무한 스트리밍 중복 제거 시 상태 저장소(RocksDB)가 무한정 커지는 것을 막기 위해 워터마크 만료 상태를 자동 삭제하는 메서드.
- **동작 원리**: 지정된 지연 한계 시간 내의 중복 키만 RocksDB State Store에 보관하고, 만료된 키 상태는 안전하게 축출(Evict)합니다.
- **실무 예시**: `df.withWatermark("ts", "1 hour").dropDuplicatesWithinWatermark(["event_id"])`
- **시험 함정**: 워터마크 없는 `dropDuplicates()` 는 모든 과거 ID를 영구 보관하므로 장기 실행 스트림에서 OOM을 유발합니다.

### 49. `autoOptimize.optimizeWrite` & `autoCompact`
- **핵심 정의**: Delta 테이블에 데이터를 쓰는 시점(`optimizeWrite`)과 쓰기 직후(`autoCompact`)에 자동으로 소파일을 병합해 주는 테이블 속성.
- **동작 원리**: `optimizeWrite` 는 셔플을 통해 적정 크기(~128MB) 파일로 묶어 쓰고, `autoCompact` 는 쓰기 후 소파일이 임계치 이상 쌓이면 동기적으로 Compaction을 수행합니다.
- **실무 예시**: 다수의 동시 스트리밍 마이크로배치가 쏟아지는 Silver 테이블에 적용.
- **시험 함정**: Unity Catalog Managed 테이블에서는 이들을 수동 설정하는 것보다 상위 자동화 기능인 **Predictive Optimization** 활성화가 최신 표준입니다.

### 50. `CREATE OR REPLACE TABLE` vs `INSERT OVERWRITE`
- **핵심 정의**: Delta 테이블 데이터를 전체 교체할 때 스키마·권한·히스토리 보존 여부가 다른 두 SQL 구문.
- **동작 원리**: `CREATE OR REPLACE TABLE (CRAS)` 는 스키마 변경을 허용하고 메타데이터와 데이터를 원자적으로 교체하며 Time Travel 이력을 유지합니다(단, 기존 `GRANT` 권한 주의). `INSERT OVERWRITE` 는 기존 테이블 스키마를 엄격히 유지한 채 데이터 또는 특정 파티션(`PARTITION (...)`)만 교체합니다.
- **실무 예시**: `INSERT OVERWRITE prod.gold.daily PARTITION (dt = '2026-10-01') SELECT ...`
- **시험 함정**: `DROP TABLE` 후 `CREATE TABLE` 을 하면 기존 권한과 Time Travel 히스토리가 모두 파괴되므로, 무중단 재구축에는 `CREATE OR REPLACE` 또는 `INSERT OVERWRITE` 를 써야 합니다.

---

## 7. Lakeflow 고급 제어, Unity Catalog 보안 & 운영 심화

### 51. `Enzyme` Engine (Materialized View 증분 엔진)
- **핵심 정의**: Lakeflow Declarative Pipelines 및 Databricks SQL Materialized View에서 전체 재계산 없이 **변경된 데이터만 파악해 최소 비용으로 결과를 최신화**하는 지능형 증분 엔진.
- **동작 원리**: 원천 테이블의 `INSERT`/`UPDATE`/`DELETE` 패턴과 쿼리 구조(`JOIN`, `GROUP BY`, `Window`)를 분석해 Partition-level 또는 Row-level 증분 갱신 전략을 자동 선택합니다.
- **실무 예시**: 10억 행 원천에서 어제자 데이터만 수정되었을 때 Gold MV 전체를 스캔하지 않고 해당 그룹만 갱신.
- **시험 함정**: 비결정적 함수(`RAND()`, `CURRENT_TIMESTAMP()`)가 MV 쿼리에 포함되면 증분 갱신이 불가능해 Full Refresh로 폴백됩니다.

### 52. `dbutils.jobs.taskValues` & `For Each` Task
- **핵심 정의**: Lakeflow Jobs 내에서 선행 태스크의 실행 결과 값을 후속 태스크로 전달하고(`taskValues`), 리스트 각 요소마다 동적으로 태스크를 반복 병렬 실행(`For Each`)하는 기능.
- **동작 원리**: `dbutils.jobs.taskValues.set(key="...", value=...)` 로 저장한 JSON 값을 `If/else` 조건 분기나 `For each` 입력(`{{tasks.t1.values.list}}`)으로 연결합니다.
- **실무 예시**: 처리할 국가 코드 배열 `["KR", "US", "JP"]` 를 동적으로 추출해 3개 병렬 태스크로 분배.
- **시험 함정**: `taskValues` 크기는 JSON 직렬화 기준 **48 KiB 이하**의 소형 제어 파라미터용이며, 대용량 데이터 전달에는 Delta 테이블이나 Volumes를 써야 합니다.

### 53. `Repair and Rerun` (Lakeflow Jobs 부분 재실행)
- **핵심 정의**: 다단계 Job 실행 중 일부 태스크가 실패했을 때, 이미 성공한 태스크를 건너뛰고 **실패한 태스크와 그 하위 의존 태스크만 재실행**하는 복구 기능.
- **동작 원리**: 이전 Run의 성공 태스크 상태와 `taskValues` 를 유지한 채 실패 지점부터 이어서 실행하므로 재실행 시간과 DBU 비용을 대폭 절감합니다.
- **실무 예시**: 10개 태스크 DAG에서 8번 태스크가 일시적 API 타임아웃으로 실패 시 8·9·10번만 Repair 실행.
- **시험 함정**: 전체 Job을 처음부터 다시 돌리는 `Run Now` 와 달리 비용 낭비를 막는 표준 운영 절차입니다.

### 54. Job Compute vs Serverless vs Instance Pools & Spot Fallback
- **핵심 정의**: Databricks 워크로드의 비용과 부팅 속도를 최적화하는 컴퓨트 선택 체계.
- **동작 원리**: **Serverless** 는 수 초 내 즉시 기동되고, **Job Compute** 는 작업 시작 시 생성 후 종료되며 All-Purpose 대비 매우 저렴합니다. **Worker에만 Spot(On-Demand Fallback)** 을 적용하면 비용을 크게 줄입니다.
- **실무 예시**: 프로덕션 야간 배치 클러스터는 Driver On-Demand + Worker Spot 구성.
- **시험 함정**: **Driver 노드에 Spot 인스턴스를 사용하면**, 스팟 회수 시 Spark 애플리케이션 상태 전체가 날아가 Job이 실패하므로 Driver는 반드시 On-Demand를 써야 합니다.

### 55. Storage Credential & External Location (Unity Catalog)
- **핵심 정의**: 클라우드 IAM 역할/관리형 ID 인증 정보(**Storage Credential**)와 특정 S3/ADLS 경로(**External Location**)를 추상화해 스토리지 접근을 중앙 통제하는 Unity Catalog 객체.
- **동작 원리**: 사용자에게 클라우드 IAM 키를 주지 않고, 관리자가 두 객체를 연결한 뒤 테이블/볼륨 생성 및 `READ FILES` 권한을 부여합니다.
- **실무 예시**: `CREATE EXTERNAL LOCATION prod_raw_loc URL 's3://corp-raw/' WITH (STORAGE CREDENTIAL aws_uc_cred);`
- **시험 함정**: Unity Catalog 환경에서 임의의 `s3://` 경로에 External Table을 만들려면 해당 경로를 덮는 **External Location** 에 대한 `CREATE EXTERNAL TABLE` 권한이 필수입니다.

### 56. `BROWSE` Privilege (Unity Catalog)
- **핵심 정의**: 실제 테이블의 데이터를 읽을 권한(`SELECT`) 없이도 카탈로그 탐색기에서 테이블 이름, 스키마, 설명, 계보(Lineage) 메타데이터를 검색·열람할 수 있게 해주는 권한.
- **동작 원리**: 데이터 거버넌스 포털에서 전사 직원이 어떤 데이터 자산이 존재하는지 발견(Data Discovery)한 뒤 접근 권한을 신청할 수 있게 합니다.
- **실무 예시**: `GRANT BROWSE ON CATALOG prod TO all_employees;`
- **시험 함정**: `BROWSE` 권한을 줬다고 해서 테이블 내 실제 행을 `SELECT` 할 수 있는 것은 아닙니다(접근 신청 전 메타데이터 탐색 전용).

### 57. Compute Access Modes (`Standard` vs `Dedicated`)
- **핵심 정의**: Unity Catalog 거버넌스를 강제하는 2가지 클러스터 실행 격리 모드.
- **동작 원리**: **Standard(구 Shared)** 모드는 여러 사용자가 동시에 쓰면서 사용자별 데이터 접근 권한과 Row/Column 보안을 완벽히 격리하고, **Dedicated(구 Single User)** 모드는 단일 사용자/서비스 프린시펄 전용으로 RDD API나 GPU ML을 지원합니다.
- **실무 예시**: 다수 데이터 분석가가 공용으로 쓰는 대화형 분석 클러스터는 **Standard Access Mode** 필수.
- **시험 함정**: 레거시 `No Isolation Shared` 클러스터에서는 Unity Catalog 테이블, Row Filter, ABAC 기능이 동작하지 않습니다.

### 58. `UNDROP TABLE` (7일 복구)
- **핵심 정의**: Unity Catalog에서 실수로 `DROP TABLE` 또는 `DROP SCHEMA` 한 **Managed Table** 을 7일 이내에 즉시 복구하는 명령어.
- **동작 원리**: Unity Catalog는 Managed Table 삭제 시 즉시 물리 파일을 날리지 않고 7일간 메타데이터와 파일을 보관합니다.
- **실무 예시**: `UNDROP TABLE prod.silver.orders;`
- **시험 함정**: **External Table** 은 `DROP` 시 어차피 파일이 삭제되지 않으며, Managed Table도 **7일이 경과**하면 `UNDROP` 으로 복구할 수 없습니다.

### 59. Lakehouse Monitoring (Data & Model Drift)
- **핵심 정의**: Unity Catalog 테이블에 연결해 데이터 품질 통계(NULL율, 분포 변화)와 ML 추론 성능 저하(Drift)를 자동 프로파일링·시각화하는 내장 관측 도구.
- **동작 원리**: `TimeSeries`, `Snapshot`, `InferenceLog` 3가지 프로파일 중 하나를 선택하면 주기적으로 메트릭 Delta 테이블과 대시보드를 자동 생성합니다.
- **실무 예시**: 고객 피처 테이블의 결측치 비율이 5%를 넘거나 모델 예측 분포가 급변할 때 알림 발송.
- **시험 함정**: 모델 정확도와 데이터 드리프트 감시를 별도 외부 모니터링 SaaS 없이 Unity Catalog 네이티브로 구현할 때 선택하는 기능입니다.

### 60. `SYNC` Command (Hive Metastore → Unity Catalog 마이그레이션)
- **핵심 정의**: 레거시 `hive_metastore` 에 등록된 External 테이블이나 스키마를 데이터 복사 없이 Unity Catalog 카탈로그로 일괄 업그레이드·동기화하는 SQL 명령어.
- **동작 원리**: `DRY RUN` 으로 호환성(DBFS 경로 여부 등)을 먼저 점검한 뒤 실행하면 Unity Catalog에 External Table 메타데이터를 생성합니다.
- **실무 예시**: `SYNC TABLE prod_uc.sales.orders FROM hive_metastore.sales.orders DRY RUN;`
- **시험 함정**: DBFS Root(`/dbfs/...`)에 저장된 레거시 Hive Managed 테이블은 `SYNC` 로 바로 이전할 수 없고 `DEEP CLONE` 등을 통해 클라우드 스토리지/Managed UC로 복사해야 합니다.

### 61. Databricks Connect (로컬 IDE 원격 실행)
- **핵심 정의**: 개발자 로컬 PC의 VS Code / PyCharm에서 작성한 PySpark 코드를 Databricks 클러스터 또는 Serverless 컴퓨트로 직접 전송해 실행·디버깅하는 SDK.
- **동작 원리**: Spark Connect gRPC 프로토콜을 기반으로 로컬 IDE에서 브레이크포인트 디버깅과 단위 테스트(pytest)를 수행하면서 데이터 처리는 원격 Lakehouse에서 실행합니다.
- **실무 예시**: 로컬 VS Code에서 `databricks-connect` 로 Unity Catalog 테이블을 읽어 유닛 테스트 실행.
- **시험 함정**: 웹 브라우저 노트북 UI를 벗어나 Git 기반 소프트웨어 공학(IDE + pytest + DABs) 표준 워크플로우를 구축할 때 핵심 도구입니다.

### 62. Predictive I/O
- **핵심 정의**: Databricks Runtime 및 Photon 엔진에서 클라우드 스토리지(S3/ADLS/GCS) 읽기·탐색 지연 시간을 최소화하는 지능형 I/O 가속 기술 집합.
- **동작 원리**: 파일 내 특정 행만 찾아 읽을 때 전체 Parquet 로우 그룹을 읽지 않고 인덱스 기반 선별 읽기(Selective Scan)와 병렬 프리페칭(Prefetching)을 수행해 `MERGE`, `UPDATE`, 포인트 룩업 속도를 크게 높입니다.
- **실무 예시**: Deletion Vectors + Photon + Predictive I/O가 결합된 Serverless SQL Warehouse에서 대용량 테이블 조건 조회.
- **시험 함정**: Predictive Optimization(백그라운드 `OPTIMIZE`/`VACUUM` 자동화)과 이름이 유사하지만, **Predictive I/O** 는 **실제 쿼리 실행 시 스토리지 읽기/스캔을 가속하는 런타임 엔진 기능**입니다.

---

## 8. Databricks 플랫폼 아키텍처, 스트리밍 내부 & 반정형 최적화

### 63. Control Plane vs Compute Plane (Classic vs Serverless)
- **핵심 정의**: Databricks 플랫폼에서 관리 UI·메타데이터 서비스(Control Plane)와 실제 Spark/Photon 연산 노드(Compute Plane)를 분리한 아키텍처.
- **동작 원리**: **Classic Compute Plane** 은 고객의 AWS VPC/Azure VNet 내부 VM에서 실행되고, **Serverless Compute Plane** 은 Databricks가 관리하는 격리 컨테이너 풀에서 수 초 내 즉시 기동되며, 두 경우 모두 영구 데이터 파일은 고객 스토리지에만 남습니다.
- **실무 예시**: 민감한 금융 데이터라도 Control Plane에는 쿼리 결과나 원천 Parquet 파일이 저장되지 않음.
- **시험 함정**: Serverless 컴퓨트 사용 시에도 고객 데이터는 Databricks 계정에 영구 저장되지 않고 작업 종료 시 즉시 소멸됩니다.

### 64. Driver vs Executor 메모리 구조 & OOM 방지
- **핵심 정의**: Spark 클러스터에서 실행 계획을 조율하는 단일 **Driver JVM** 과 실제 데이터를 병렬 처리하는 다수 **Executor JVM** 의 메모리 역할 구분.
- **동작 원리**: Driver 메모리는 Execution/DAG 관리 및 `collect()`·`broadcast()` 집결에 쓰이고, Executor 메모리는 Execution(셔플/정렬)과 Storage(캐시) 영역을 공유하며 Python UDF 실행 시 별도 OS 프로세스(`memoryOverhead`)를 소모합니다.
- **실무 예시**: 50GB 테이블에 `.toPandas()` 나 `.collect()` 를 호출하면 Executor가 아닌 **Driver OOM** 으로 클러스터가 다운됨.
- **시험 함정**: 대용량 데이터 결과를 확인할 때는 `collect()` 대신 `limit(100)` 이나 `.write` 분산 저장을 사용해야 합니다.

### 65. DBU (Databricks Unit) & Photon 과금 체계
- **핵심 정의**: Databricks 플랫폼에서 컴퓨트 사용량을 측정·청구하는 정규화된 초 단위 처리 역량 지표.
- **동작 원리**: 워크로드 유형(All-Purpose, Job Compute, Serverless, SQL Warehouse)과 Photon 엔진 활성화 여부에 따라 시간당 DBU 소비율이 다르며, 실제 클라우드 비용은 **(DBU 사용량 × SKU 단가) + 클라우드 인프라 VM/스토리지 비용**으로 계산됩니다.
- **실무 예시**: 동일 시간 실행 시 Job Compute의 DBU 단가가 All-Purpose Compute보다 훨씬 저렴해 프로덕션 배치 비용을 크게 절감.
- **시험 함정**: Photon을 켜면 시간당 DBU 단가는 올라가지만 쿼리 실행 시간이 3~5배 빨라져 **총 DBU 및 클라우드 VM 비용은 오히려 감소**하는 경우가 많습니다.

### 66. SQL Warehouse IWM (Intelligent Workload Management) & 채널
- **핵심 정의**: Serverless SQL Warehouse에서 AI 기반으로 쿼리 메모리/동시성 부하를 예측해 클러스터 스케일링과 큐잉을 자동 조절하는 엔진.
- **동작 원리**: 들어오는 SQL 쿼리의 예상 리소스 소비량을 분석해 소형·대형 쿼리를 효율적으로 배치하고 필요 시 수 초 만에 추가 클러스터를 확장합니다.
- **실무 예시**: 월요일 오전 9시 수백 명의 BI 사용자가 동시에 대시보드를 열어도 `Current` 채널의 Serverless Warehouse가 지연 없이 응답.
- **시험 함정**: 신규 SQL 기능이나 최신 DBR/Photon 패치를 검증할 때는 `Preview` 채널을 테스트하고 프로덕션에는 안정화된 `Current` 채널을 사용합니다.

### 67. `cloudFiles.schemaEvolutionMode` 4대 모드 비교
- **핵심 정의**: Auto Loader(`cloudFiles`)가 수집 중 소스 파일에서 새로운 컬럼이나 타입 변화를 만났을 때 대응하는 4가지 전략.
- **동작 원리**: `addNewColumns`(스키마 자동 확장 후 재시작), `rescue`(타겟 스키마 유지, `_rescued_data` 에 저장), `failOnNewColumns`(즉시 실패 중단), `none`(신규 컬럼 조용히 무시) 중 선택합니다.
- **실무 예시**: `.option("cloudFiles.schemaEvolutionMode", "rescue")` 로 Bronze 테이블 스키마 오염 방지.
- **시험 함정**: `addNewColumns` 를 쓸 때 Delta 싱크에 `.option("mergeSchema", "true")` 가 없으면 타겟 테이블 쓰기 단계에서 Schema Enforcement 에러가 날 수 있습니다.

### 68. Streaming Trigger 심화 (`processingTime` vs `continuous` vs `availableNow`)
- **핵심 정의**: Structured Streaming 쿼리가 마이크로배치나 연속 에포크를 실행하는 주기와 종료 여부를 결정하는 트리거 옵션.
- **동작 원리**: `processingTime("30 seconds")` 는 상시 주기 실행, `availableNow=True` 는 가용 백로그를 분할 처리 후 자동 종료, `continuous("1 second")` 는 밀리초 초저지연 연속 태스크 실행(집계/조인 미지원)입니다.
- **실무 예시**: 1시간마다 도는 증분 배치 Job에는 비용 효율적인 `trigger(availableNow=True)` 적용.
- **시험 함정**: `continuous` 트리거는 초저지연이지만 `groupBy` 집계나 복잡한 Stateful 연산을 지원하지 않습니다.

### 69. `spark.sql.shuffle.partitions` 스트리밍 튜닝 (`auto`)
- **핵심 정의**: 셔플(`groupBy`, `join`) 발생 시 생성되는 파티션 수를 제어하는 핵심 Spark 설정.
- **동작 원리**: 기본값 `200` 은 소규모 스트리밍 마이크로배치에서 200개의 소파일과 태스크 오버헤드를 유발하므로, Databricks에서는 `"auto"` 설정을 통해 배치 크기별 최적 파티션 수를 동적 선택합니다.
- **실무 예시**: `spark.conf.set("spark.sql.shuffle.partitions", "auto")`
- **시험 함정**: 배치 쿼리에서는 AQE가 파티션을 합쳐주지만, 스트리밍 마이크로배치에서는 `auto` 또는 적절한 고정값 지정이 필수입니다.

### 70. `VARIANT` Data Type (DBR 15.3+ 반정형 JSON 가속)
- **핵심 정의**: 스키마가 유동적인 반정형 JSON 데이터를 바이너리 컬럼형 인코딩으로 저장해 고속 조회하는 차세대 Delta 데이터 타입.
- **동작 원리**: `parse_json()` 으로 JSON 문자열을 `VARIANT` 로 변환해 저장하고, 콜론 경로 탐색(`payload:user.id::STRING`) 또는 `variant_get()` 으로 파싱 CPU 오버헤드 없이 즉시 필드를 추출합니다.
- **실무 예시**: `CREATE TABLE t (id STRING, payload VARIANT); SELECT payload:amount::DOUBLE FROM t;`
- **시험 함정**: 기존 `STRING` 컬럼에 `get_json_object()` 를 반복 쓰는 것보다 훨씬 빠르며, `STRUCT` 처럼 고정 스키마 변경 부담도 없습니다.

### 71. Higher-Order Functions (`TRANSFORM` / `FILTER` / `AGGREGATE`)
- **핵심 정의**: 배열(`ARRAY`) 컬럼 요소를 `explode` 로 행 폭증시키지 않고 람다 표현식으로 인메모리에서 직접 변환·필터링·축약하는 Spark SQL 함수군.
- **동작 원리**: `TRANSFORM(arr, x -> ...)` 은 요소 변환, `FILTER(arr, x -> ...)` 은 조건 필터링, `AGGREGATE(arr, init, (acc, x) -> ...)` 는 단일 값 집계를 셔플 없이 처리합니다.
- **실무 예시**: `SELECT AGGREGATE(items, 0.0, (acc, i) -> acc + i.price * i.qty) FROM orders;`
- **시험 함정**: 단순 배열 내 계산을 위해 `explode` 후 다시 `groupBy` 를 호출하는 것은 불필요한 셔플 병목을 유발하는 안티패턴입니다.

### 72. `explode` vs `explode_outer` & `schema_of_json`
- **핵심 정의**: 중첩 JSON 배열을 행으로 펼칠 때 `NULL`/빈 배열 처리 방식을 결정하는 함수와 샘플 JSON에서 DDL을 추출하는 함수.
- **동작 원리**: `explode()` 는 배열이 `NULL` 이거나 비어 있으면 부모 행을 삭제(Drop)하지만, `explode_outer()` (SQL `LATERAL VIEW OUTER`)는 부모 행을 유지하고 `NULL` 로 채웁니다. `schema_of_json()` 은 샘플 문자열의 StructType DDL을 자동 추론합니다.
- **실무 예시**: `df.withColumn("item", explode_outer(col("items")))`
- **시험 함정**: 주문 내역 중 옵션/쿠폰 배열이 비어 있는 정상 주문 데이터가 결과에서 통째로 사라졌다면 `explode` 대신 **`explode_outer`** 를 써야 합니다.

### 73. `StreamingQuery.lastProgress` & Input vs Processing Rate
- **핵심 정의**: 실행 중인 Structured Streaming 마이크로배치의 처리 행 수, 단계별 지연 시간, 유입/처리 속도를 실시간 진단하는 메트릭 객체.
- **동작 원리**: `inputRowsPerSecond` (데이터 유입 속도)보다 `processedRowsPerSecond` (클러스터 처리 속도)가 계속 낮으면 백로그가 무한 적체됩니다.
- **실무 예시**: `query.lastProgress["durationMs"]["addBatch"]` 를 확인해 싱크 쓰기 병목 진단.
- **시험 함정**: 스트리밍 지연이 커질 때는 `getBatch`(소스 파일 리스팅)인지 `addBatch`(변환/MERGE 쓰기)인지 먼저 분리 진단해야 합니다.

### 74. Lakeflow Connect (Managed SaaS/RDBMS CDC 수집)
- **핵심 정의**: 외부 운영 DB(PostgreSQL, SQL Server, Oracle, MySQL)와 SaaS(Salesforce, Workday)의 변경 데이터를 커스텀 코드 없이 증분 수집하는 네이티브 관리형 커넥터.
- **동작 원리**: 초기 스냅샷 후 DB 트랜잭션 로그(WAL/Binlog/Change Tracking)나 SaaS 증분 API를 통해 `INSERT`/`UPDATE`/`DELETE` 를 자동 캡처하고 Unity Catalog Delta 테이블로 동기화합니다.
- **실무 예시**: PostgreSQL 주문 테이블을 별도 Debezium/Kafka 클러스터 구축 없이 Lakeflow Connect 파이프라인으로 Bronze에 CDC 동기화.
- **시험 함정**: 파일 기반 수집은 Auto Loader, 외부 운영 DB/SaaS의 관리형 CDC 복제는 **Lakeflow Connect** 가 최신 정답입니다.

---

## 9. Delta Lake 유지보수 · Lakeflow 오케스트레이션 & DABs 심화

### 75. Delta Log Checkpoint & V2 Checkpoints (Sidecar Files)
- **핵심 정의**: `_delta_log` JSON 파일이 누적될 때 빠른 테이블 상태 복원을 위해 주기적으로 생성하는 Parquet 요약 스냅샷 및 대용량 확장 규격.
- **동작 원리**: 기본 10커밋(`delta.checkpointInterval = 10`)마다 `.checkpoint.parquet` 를 생성하며, **V2 Checkpoints** 는 거대한 파일 목록을 `_sidecars/*.parquet` 으로 분산 저장해 초대형 테이블의 Driver 부하를 제거합니다.
- **실무 예시**: 수천만 파일 규모의 Liquid Clustering 테이블에 V2 Checkpoints 자동 적용.
- **시험 함정**: `_delta_log` 체크포인트는 Spark의 파일 메타데이터 읽기 속도를 높일 뿐, 과거 데이터 파일을 물리 삭제하는 `VACUUM` 과는 무관합니다.

### 76. `REORG TABLE ... APPLY (PURGE)` (Deletion Vector 물리 정리)
- **핵심 정의**: Deletion Vectors(MoR)로 논리 삭제 표시만 되어 있는 행들을 실제 Parquet 파일에서 물리적으로 제거해 새 파일로 재작성하는 명령어.
- **동작 원리**: `DELETE` 직후에는 `.bin` 비트맵만 기록되므로 GDPR/개인정보 파기 요건을 충족하려면 `REORG TABLE ... APPLY (PURGE)` 로 해당 데이터 파일만 가볍게 재작성한 뒤 `VACUUM` 으로 구 파일을 지워야 합니다.
- **실무 예시**: `REORG TABLE prod.silver.users APPLY (PURGE); VACUUM prod.silver.users RETAIN 168 HOURS;`
- **시험 함정**: 단순 `DELETE` 만으로는 스토리지 내 기존 Parquet 파일의 바이트가 즉시 사라지지 않으므로 물리 파기를 위해서는 `REORG ... APPLY (PURGE)` + `VACUUM` 조합이 필수입니다.

### 77. `ANALYZE TABLE COMPUTE STATISTICS` (CBO 통계 수집)
- **핵심 정의**: Spark Cost-Based Optimizer(CBO)가 최적의 다중 조인 순서와 Broadcast 여부를 판단할 수 있도록 테이블·컬럼 통계를 카탈로그에 수집하는 명령어.
- **동작 원리**: 테이블 전체 행 수·바이트 크기와 컬럼별 고유값 수(NDV), 최소/최대값, NULL 비율을 계산해 Unity Catalog 메타데이터에 기록합니다.
- **실무 예시**: `ANALYZE TABLE prod.silver.orders COMPUTE STATISTICS FOR COLUMNS customer_id, store_id;`
- **시험 함정**: `ANALYZE TABLE` 은 쿼리 실행 전 정적 계획(CBO)을 돕고, AQE는 쿼리 실행 중 동적 통계를 활용하므로 상호 보완 관계입니다.

### 78. `REPLACE WHERE` (원자적 조건부 덮어쓰기)
- **핵심 정의**: Delta 테이블 전체를 덮어쓰지 않고 특정 날짜나 조건에 해당하는 부분 데이터만 단일 ACID 트랜잭션으로 안전하게 교체하는 쓰기 옵션.
- **동작 원리**: 지정된 `replaceWhere` 조건절에 맞는 기존 행 삭제와 신규 DataFrame 삽입을 한 번의 `_delta_log` 커밋으로 원자적 처리하며, 조건 밖 데이터가 섞여 있으면 실패해 사고를 막습니다.
- **실무 예시**: `df.write.mode("overwrite").option("replaceWhere", "dt = '2026-10-15'").saveAsTable("prod.silver.sales")`
- **시험 함정**: 파티션 컬럼이 아닌 일반 컬럼 조건에도 사용할 수 있으며, 실패 시 중간 상태가 노출되지 않습니다.

### 79. Delta Universal Format (`UniForm`) & Column Mapping
- **핵심 정의**: 단일 Delta Lake 테이블을 데이터 복제 없이 Apache Iceberg 또는 Hudi 클라이언트가 그대로 읽을 수 있게 메타데이터를 자동 병행 생성하는 기능.
- **동작 원리**: `delta.columnMapping.mode = 'name'` 활성화 후 `delta.universalFormat.enabledFormats = 'iceberg'` 를 설정하면 커밋마다 Iceberg 메타데이터가 비동기 생성됩니다.
- **실무 예시**: Databricks에서 관리하는 Gold 테이블을 Snowflake/Trino에서 Iceberg 카탈로그로 직접 읽기 전용 조회.
- **시험 함정**: `ALTER TABLE ... DROP COLUMN` 이나 `RENAME COLUMN` 을 데이터 재작성 없이 수행할 때도 **`delta.columnMapping.mode = 'name'`** 이 선행되어야 합니다.

### 80. `dp.read_stream` (`dlt.read_stream`) vs `dp.read` (`dlt.read`) vs `spark.readStream`
- **핵심 정의**: Lakeflow Declarative Pipelines 내부에서 업스트림 데이터를 스트리밍 또는 배치 스냅샷으로 읽을 때 사용하는 3가지 API 구분.
- **동작 원리**: `dp.read_stream()` / `dp.read()` 는 동일 파이프라인 내 테이블을 읽어 DAG 리니지 그래프를 자동 연결하고, 외부 UC 테이블을 스트리밍으로 읽을 때는 `spark.readStream.table()` (SQL `STREAM(uc_table)`)을 사용합니다.
- **실무 예시**: Stream-Static 조인 시 스트림 팩트는 `dp.read_stream("orders")`, 정적 차원은 `dp.read("dim_users")` 사용.
- **시험 함정**: 파이프라인 내부 테이블을 `dp.read_stream` 으로 읽을 때 업스트림에 `UPDATE`/`DELETE` 가 발생하면 기본 Append-Only 제약으로 실패합니다.

### 81. AUTO CDC 고급 옵션 (`TRACK HISTORY ON` · `APPLY AS DELETE WHEN` · Tie-breaking)
- **핵심 정의**: Lakeflow `AUTO CDC` (`APPLY CHANGES INTO`)에서 동시 타임스탬프 충돌 해결, 삭제 반영, SCD Type 2 이력 추적 컬럼 범위를 정밀 제어하는 옵션.
- **동작 원리**: `SEQUENCE BY STRUCT(ts, lsn)` 로 타이브레이킹을 수행하고, `APPLY AS DELETE WHEN op = 'D'` 로 삭제를 처리하며, `TRACK HISTORY ON (col1, col2)` 지정 컬럼 외 변경은 새 버전 행을 만들지 않고 제자리 덮어쓰기합니다.
- **실무 예시**: 고객 등급(`tier`) 변경 시에만 SCD 2 이력 행을 생성하고 마지막 접속 IP 변경은 기존 행 업데이트.
- **시험 함정**: `EXCEPT COLUMN LIST` 를 쓰면 `op_type` 같은 CDC 제어 컬럼이 최종 타겟 스키마에 불필요하게 남지 않도록 제외할 수 있습니다.

### 82. Lakeflow Quarantine 패턴 & Event Log SQL 감사
- **핵심 정의**: `EXPECT ... ON VIOLATION DROP ROW` 로 버려지는 불량 레코드를 별도 격리 테이블에 보존하고(`Quarantine`), 파이프라인 품질 메트릭을 `event_log` SQL로 분석하는 운영 패턴.
- **동작 원리**: 정상 규칙(`is_valid`)을 만족하는 행은 Silver로, 위반(`NOT is_valid`) 행만 별도 Quarantine 테이블로 분기 스트리밍해 데이터 엔지니어가 사후 원인 분석 후 재처리(Replay)할 수 있게 합니다.
- **실무 예시**: `details:flow_progress.data_quality.expectations` JSON을 `event_log` 테이블에서 SQL로 추출해 실패율 모니터링.
- **시험 함정**: Lakeflow 기본 `DROP ROW` 는 자동으로 Quarantine 테이블을 만들어 주지 않으므로, 별도 출력 테이블 분기 로직을 명시적으로 작성해야 합니다.

### 83. `If/else` 조건 분기 & `Run Job` 모듈화 태스크
- **핵심 정의**: Lakeflow Jobs DAG 내에서 런타임 값에 따라 실행 경로를 동적으로 갈라주거나(`If/else`), 별도의 공통 Job을 서브루틴처럼 호출(`Run Job`)하는 제어 태스크.
- **동작 원리**: `If/else` 태스크는 `taskValues` 또는 Job 파라미터 조건식을 평가해 True/False 하위 태스크를 선택 실행하며, `Run Job` 은 재사용 가능한 독립 Job(예: 공통 품질 검사)을 마스터 파이프라인에 통합합니다.
- **실무 예시**: 전처리 건수가 0건이면 `If/else` 로 Gold 집계 태스크를 건너뛰어 불필요한 컴퓨트 과금 방지.
- **시험 함정**: 다중 환경 반복 병렬 실행은 `For Each`, 조건에 따른 경로 분기는 `If/else`, 공통 서브 파이프라인 호출은 `Run Job` 입니다.

### 84. `File Arrival Trigger` vs `Table Update Trigger`
- **핵심 정의**: 고정 Cron 시간 스케줄 대신 스토리지 파일 도착 또는 Delta 테이블 커밋 이벤트에 반응해 Lakeflow Job을 자동 기동하는 이벤트 기반 트리거.
- **동작 원리**: **File Arrival** 은 UC Volume/External Location 경로를 감시(`wait_after_last_change_seconds` 로 묶음 처리)하고, **Table Update** 는 선행 UC 테이블(들)에 새 커밋이 완료되는 즉시 다운스트림 Job을 실행(`ALL_UPDATED` / `ANY_UPDATED`)합니다.
- **실무 예시**: 서로 다른 팀이 관리하는 두 Silver 테이블이 모두 갱신되면 Gold 보고서 Job을 자동 실행(`Table Update` + `ALL_UPDATED`).
- **시험 함정**: `File Arrival` 트리거는 쿨다운(`min_time_between_triggers_seconds`) 설정으로 파일이 1초마다 도착할 때 Job이 수백 번 폭주하는 것을 막아야 합니다.

### 85. Cluster Policies · `max_concurrent_runs` & DABs `presets`
- **핵심 정의**: 클러스터 사양·자동 종료를 JSON 정책으로 통제하고(Cluster Policies), Job 중복 실행을 방지(`max_concurrent_runs`)하며, DABs 환경별 기본 동작(`presets`)을 일괄 적용하는 거버넌스 체계.
- **동작 원리**: `max_concurrent_runs: 1` 은 이전 배치가 끝나기 전에 다음 스케줄 배치가 겹쳐 동시 쓰기 충돌이 나는 것을 막고, DABs `mode: development` 는 `trigger_pause_status: PAUSED` 프리셋으로 개발 환경 스케줄 자동 실행을 차단합니다.
- **실무 예시**: `Cluster Policy` 로 개발용 클러스터의 최대 워커 수를 4대로 제한하고 `autotermination_minutes` 최대 30분 강제.
- **시험 함정**: 프로덕션 Job에는 `timeout_seconds` 와 `health.rules` 를 함께 설정해야 무한 행(Hang) 상태에서의 과금을 방어할 수 있습니다.

---

## 10. Unity Catalog 보안 심화 · 네트워크(NCC) · System Tables FinOps

### 86. Row Filter (`SET ROW FILTER`) & Column Mask (`SET MASK`)
- **핵심 정의**: 별도의 Dynamic View를 만들지 않고 Unity Catalog 테이블 자체에 직접 SQL UDF 보안 정책을 바인딩하는 네이티브 세밀한 접근 제어(FGAC).
- **동작 원리**: `ALTER TABLE ... SET ROW FILTER fn ON (col)` 과 `ALTER COLUMN ... SET MASK fn` 을 적용하면 원본 테이블 조회 시 실행 엔진이 사용자 그룹에 따라 자동으로 행을 거르거나 컬럼 값을 마스킹합니다.
- **실무 예시**: `IS_ACCOUNT_GROUP_MEMBER('kr_hr')` 가 거짓이면 급여 컬럼을 `'***'` 로 반환하는 마스킹 함수 적용.
- **시험 함정**: Row Filter / Column Mask는 레거시 `hive_metastore` 나 `No Isolation` 클러스터에서 동작하지 않으며, **Standard(Shared) 또는 Dedicated/Serverless 컴퓨트**가 필수입니다.

### 87. Managed Volumes vs External Volumes (`DROP VOLUME`)
- **핵심 정의**: 비정형 파일을 관리하는 Unity Catalog Volume의 스토리지 소유권 및 삭제 시 동작 구분.
- **동작 원리**: **Managed Volume** 은 UC 관리 스토리지에 생성되며 `DROP VOLUME` 시 내부 파일도 함께 삭제되지만, **External Volume** 은 지정된 외부 클라우드 버킷(`LOCATION`)을 매핑하며 `DROP VOLUME` 시 메타데이터만 지워지고 실제 파일은 보존됩니다.
- **실무 예시**: 외부 파트너 SFTP 버킷 연동에는 `CREATE EXTERNAL VOLUME`, 파이프라인 체크포인트 저장에는 `Managed Volume` 사용.
- **시험 함정**: `/Volumes/<catalog>/<schema>/<volume>/...` 경로는 Spark API뿐 아니라 `pandas`, `open()`, `dbutils.fs` 에서도 표준 POSIX 경로로 동일하게 접근할 수 있습니다.

### 88. Workspace-Catalog Binding (환경 격리 & Isolation Mode)
- **핵심 정의**: Account 레벨 Metastore에 존재하는 특정 Catalog를 지정된 워크스페이스(예: `prod_workspace`)에서만 접근 가능하도록 논리적으로 결속하는 보안 격리 기능.
- **동작 원리**: Catalog의 Isolation Mode를 **`ISOLATED`** 로 전환하면 바인딩된 워크스페이스 목록에 없는 다른 워크스페이스(예: `dev_workspace`)에서는 설령 권한이 있는 사용자라도 해당 카탈로그가 아예 보이거나 조회되지 않습니다.
- **실무 예시**: `prod_catalog` 를 `prod_workspace` 에만 Read-Write 바인딩하고 `dev_workspace` 에서는 차단(또는 `READ_ONLY` 바인딩).
- **시험 함정**: 동일한 계정의 Metastore를 공유할 때 개발 워크스페이스에서 운영 테이블에 실수로 쓰기 작업을 하는 사고를 막는 핵심 통제 장치입니다.

### 89. `SHOW GRANTS` & Catalog-to-Table Privilege Inheritance
- **핵심 정의**: Unity Catalog에서 상위 객체에 부여한 권한이 하위 모든 객체로 내려가는 권한 상속 모델과, 유효 권한을 감사하는 SQL 명령어.
- **동작 원리**: `GRANT SELECT ON CATALOG prod TO auditors` 를 실행하면 `prod` 아래 모든 스키마와 향후 생성될 테이블까지 자동 상속되며, `SHOW GRANTS ON TABLE ...` 또는 `SHOW GRANTS TO <principal>` 로 실제 적용된 권한 출처를 추적합니다.
- **실무 예시**: 감사팀에 전체 읽기 권한을 줄 때 개별 테이블 수백 개 대신 카탈로그/스키마 단위 상속 권한 부여.
- **시험 함정**: Unity Catalog 권한 모델에서 상위 객체 권한을 취소(`REVOKE`)하지 않는 한 하위 테이블에서 단독으로 상속 권한을 `DENY` 로 덮어쓸 수 없으므로(Explicit Deny 미지원), 권한 설계 시 최소 권한(Least Privilege) 계층에서 부여해야 합니다.

### 90. OAuth 2.0 M2M 인증 & Databricks Secrets (`secret()` 함수)
- **핵심 정의**: 비인간 자동화 주체(Service Principal)의 단기 토큰 인증 표준(OAuth M2M)과 외부 접속 비밀번호를 암호화 보관하는 Secrets 관리 체계.
- **동작 원리**: CI/CD 도구는 `DATABRICKS_CLIENT_ID`·`SECRET` 으로 OAuth M2M 토큰을 동적 발급받고, SQL/노트북 내 외부 DB 비밀번호는 `dbutils.secrets.get()` 또는 SQL `secret('scope', 'key')` 로 참조하며 화면 출력 시 `[REDACTED]` 로 자동 가려집니다.
- **실무 예시**: Lakehouse Federation `CREATE CONNECTION` 에서 `password secret('pg-scope', 'pg_pass')` 사용.
- **시험 함정**: 노트북 코드에 API 키나 클라우드 키를 평문으로 넣으면 Git에 유출되므로 반드시 **Databricks Secrets** 또는 **Storage Credential** 을 써야 합니다.

### 91. Network Connectivity Configuration (NCC) & Serverless Egress
- **핵심 정의**: Databricks 관리 계정에서 실행되는 Serverless Compute가 고객의 사설 VPC/VNet DB나 방화벽 보호 스토리지로 안전하게 아웃바운드(Egress) 연결하기 위한 계정 레벨 네트워크 설정.
- **동작 원리**: Account Console에서 NCC를 생성해 워크스페이스에 연결하면, **Private Endpoint Rules(PrivateLink)** 로 사설망 직결 통신을 하거나 **고정 Egress Public IP** 목록을 방화벽 화이트리스트에 등록할 수 있습니다.
- **실무 예시**: Serverless SQL Warehouse에서 사내 방화벽 뒤의 Azure SQL / AWS RDS에 Lakehouse Federation으로 안전 접속.
- **시험 함정**: **IP Access Lists** 는 워크스페이스로 **들어오는(Ingress)** 사용자 접속을 제한하고, **NCC** 는 Serverless 컴퓨트에서 고객 리소스로 **나가는(Egress)** 연결을 제어합니다.

### 92. IP Access Lists & PrivateLink (Ingress 네트워크 보안)
- **핵심 정의**: 허용된 사내 VPN 및 CI/CD IP 대역에서만 Databricks 웹 UI와 REST API 접근을 허용하고(IP Access Lists), 퍼블릭 인터넷 노출 자체를 차단하는(PrivateLink) 인바운드 보안 계층.
- **동작 원리**: Account/Workspace 레벨에서 `ALLOW` 목록 외의 모든 IP 요청을 403으로 거부하며, 클라우드 백본 전용 Front-end/Back-end PrivateLink와 결합해 제로 트러스트 네트워크를 구축합니다.
- **실무 예시**: 퇴근 후 외부 카페 공용 와이파이에서 회사 Databricks 워크스페이스 로그인 및 API 토큰 호출 차단.
- **시험 함정**: GitHub Actions 등 클라우드 CI Runner에서 DABs를 배포할 때는 해당 Runner IP 또는 OIDC/Private Runner를 IP Access List에 포함해야 차단되지 않습니다.

### 93. `system.billing.usage` & `system.billing.list_prices` (FinOps 원가 조인)
- **핵심 정의**: 워크스페이스별 실제 DBU 소비량(`usage`)과 SKU별 공식 단가(`list_prices`)를 결합해 부서·Job·Warehouse 단위 비용(Chargeback)을 산출하는 System Tables.
- **동작 원리**: `sku_name`, `cloud`, 그리고 `usage_end_time` 이 `price_start_time` 과 `price_end_time` 사이인 조건으로 두 테이블을 조인한 뒤 `usage_quantity * pricing.default` 를 합산합니다.
- **실무 예시**: `custom_tags['cost_center']` 별로 월간 Serverless vs Job Compute 비용 대시보드 구축.
- **시험 함정**: `system.billing.usage` 테이블 단독으로는 달러 단가 컬럼이 없으므로 반드시 `system.billing.list_prices` 와 유효 기간 조인이 필요합니다.

### 94. `system.access.audit` & `system.access.table_lineage` / `column_lineage`
- **핵심 정의**: 누가 언제 어떤 테이블과 API를 호출했는지 기록하는 보안 감사 로그(`audit`)와 데이터 흐름을 컬럼 단위까지 자동 추적하는 계보 테이블(`table_lineage` / `column_lineage`).
- **동작 원리**: Unity Catalog를 경유하는 모든 쿼리, 권한 변경, 토큰 발급 이력이 `audit` 에 남으며, SQL/PySpark/Lakeflow 실행 계획에서 추출된 소스→타겟 관계가 `column_lineage` 에 자동 축적됩니다.
- **실무 예시**: 원천 테이블의 PII 컬럼 스키마 변경 전 `column_lineage` 를 조회해 영향받는 모든 Gold 뷰와 대시보드 사전 파악.
- **시험 함정**: Legacy `hive_metastore` 에서 실행된 쿼리나 `No Isolation Shared` 클러스터 작업은 Unity Catalog 컬럼 계보가 추적되지 않습니다.

### 95. `system.lakeflow.job_run_timeline` & `system.query.history`
- **핵심 정의**: Lakeflow Jobs의 실행 성공/실패·소요 시간 이력(`job_run_timeline`)과 SQL/Serverless 쿼리의 실행 시간·스캔량·디스크 스필(`query.history`)을 추적하는 운영 관측 테이블.
- **동작 원리**: 별도 에이전트 설치 없이 모든 Job과 SQL Warehouse 실행 메트릭이 자동 적재되어 SLA 위반 Job이나 메모리 부족으로 `spilled_local_bytes > 0` 인 병목 쿼리를 SQL로 즉시 색출합니다.
- **실무 예시**: 지난 7일간 실행 시간이 2배 이상 급증한 야간 배치 Job과 디스크 스필 상위 10개 쿼리 자동 알림.
- **시험 함정**: `system.query.history` 에서 `spilled_local_bytes` 가 크다면 클러스터 메모리 부족이나 데이터 스큐로 인해 디스크 I/O가 발생 중임을 의미합니다.

### 96. Databricks Clean Rooms & Marketplace
- **핵심 정의**: 서로의 민감한 원천 데이터를 직접 노출하거나 복제하지 않고 다자간 공동 분석·ML 학습을 수행하는 협업 환경(**Clean Rooms**)과 데이터·AI 자산 유통 허브(**Marketplace**).
- **동작 원리**: Delta Sharing과 격리된 Serverless 컴퓨트를 기반으로, 참여 기업들이 사전에 합의·승인된 SQL/노트북 분석 코드만 실행하고 집계 결과만 받아가며 원천 행은 절대 열람할 수 없습니다.
- **실무 예시**: 카드사와 이커머스 기업이 고객 개인정보를 공유하지 않은 채 교집합 구매 전환율 분석.
- **시험 함정**: 단순 일방향 라이브 데이터 제공은 **Delta Sharing**, 원천을 서로 숨긴 채 공동 연산 결과만 공유하는 프라이버시 협업은 **Clean Rooms** 입니다.
