# Snowflake SnowPro Core & Data Cloud Architect 종합 학습 가이드

> **Snowflake SnowPro Core (COF-C02) 및 Data Cloud Architect (ADA-C01)** 전 영역을 아우르는 실전 심층 교재입니다. **3계층 탄력 분리 아키텍처 · Micro-partitions · 3대 캐시 · RBAC & Horizon 거버넌스 · Scale Up vs Multi-Cluster Scale Out · Clustering Key vs Search Optimization(SOS) · COPY INTO / Snowpipe / Streams / Tasks / Dynamic Tables · Snowpark & SPCS · Time Travel / Fail-safe · Secure Data Sharing · Apache Iceberg · Cortex AI (RAG/Analyst)**까지 하나의 체계로 정복하고 **2,000문항 고난도 무중복 CBT**로 완성합니다.

<figure class="textbook-figure">
  <img src="images/01_snowflake_3layer_architecture.svg" alt="Snowflake 3-Layer Elastic Architecture, Caching & Security Governance" />
  <figcaption><strong>[그림 1]</strong> Snowflake 3계층 분리 아키텍처(Cloud Services · Virtual Warehouses · Micro-partition Storage), 3대 캐시 계층 및 연속 데이터 보호(CDP)</figcaption>
</figure>

---

## 1. SnowPro Core (COF-C02) & Data Cloud Architect 시험 개요

Snowflake 자격 트랙은 단순 SQL 문법이 아니라 **컴퓨팅·스토리지 분리에 기반한 아키텍처 설계, 크레딧 FinOps 통제, 반정형·스트리밍 파이프라인 선택, 그리고 엔터프라이즈 거버넌스/보안** 판단력을 엄격히 검증합니다.

| 구분 | SnowPro Core (COF-C02) | SnowPro Advanced: Architect (ADA-C01) | 본 포털 통합 학습 전략 |
| :--- | :--- | :--- | :--- |
| **시험 구조** | **100문항 · 115분** (다중선택 포함) | 65문항 · 115분 (고난도 시나리오) | **100문항 115분 공식 모의고사** + 도메인별 500문항 집중 훈련 |
| **합격 기준** | **750 / 1,000점** (약 75% 수준) | 750 / 1,000점 | 혼동 쌍(`SOS vs Clustering`, `Stream vs Dynamic Table`, `Time Travel vs Fail-safe`) 완벽 분리 |
| **핵심 비중** | • D1 아키텍처·보안·거버넌스 (25%)<br>• D2 웨어하우스·성능·비용 (25%)<br>• D3 적재·파이프라인·Snowpark (25%)<br>• D4 보호·공유·Iceberg·AI (25%) | 다중 계정 토폴로지, Replication/Failover, Clean Rooms, Open Lakehouse | **COF-C02 전 출제 범위 + 최신 Snowpark/Dynamic Tables/Iceberg/Cortex AI**까지 완전 커버 |

---

## 2. 본 포털 4대 도메인 학습 로드맵

### Domain 1: Snowflake Architecture, RBAC Governance & Security (25% · 500문항)
- **3계층 분리 & 저장 구조**: **Cloud Services · Elastic Compute · Centralized Storage** 분리, **Micro-partitions(50~500MB 불변 컬럼형)** 및 자동 프루닝.
- **에디션 & 네트워크 보안**: **Standard vs Enterprise(90일 Time Travel·Multi-Cluster·Masking) vs Business Critical(HIPAA·Tri-Secret Secure·PrivateLink·Failover)**, **Network Policy**(User 우선), **Key-Pair Auth / OAuth / MFA**.
- **RBAC + DAC & 거버넌스**: `ACCOUNTADMIN`·`SECURITYADMIN`·`SYSADMIN`·`USERADMIN` 커스텀 롤 롤업, **Managed Access Schema**, **Secondary Roles(`USE SECONDARY ROLES ALL`)**, **Future Grants**(Schema > Database 우선순위).
- **Snowflake Horizon & 3대 캐시**: **Dynamic Data Masking(`IS_ROLE_IN_SESSION`)**, **Row Access Policy**, **Tag-Based Masking + `SYSTEM$CLASSIFY`**, **Access History 컬럼 계보**, **Result Cache(24h 무과금) vs Metadata Cache vs Warehouse SSD Cache**, **Query Profile(Remote Spilling → Scale Up / Queued → Scale Out)**.

### Domain 2: Virtual Warehouses, Performance Tuning & Cost Optimization (25% · 500문항)
- **탄력 확장 전략**: **Scale Up(XS→6XL)** vs **Scale Out(Multi-Cluster `STANDARD` vs `ECONOMY`)**, `MAX_CONCURRENCY_LEVEL`, **Snowpark-Optimized Warehouse(`MEMORY_16X`)**.
- **초고속 쿼리 최적화**: **Automatic Clustering + `SYSTEM$CLUSTERING_INFORMATION`**(대용량 범위 스캔) vs **Search Optimization Service(SOS)**(고카디널리티 점 조회·`LIKE '%str%'`·`VARIANT`), **Query Acceleration Service(QAS)**.
- **테이블 & 뷰 설계**: **Permanent(90d+7d Fail-safe) vs Transient(1d+0d) vs Temporary(세션)**, **Standard View vs Secure View vs Materialized View(단일 테이블 전용 제약)**, **Zero-Copy Cloning**, **External Tables**.
- **FinOps & 과금 통제**: **Resource Monitor(`NOTIFY`/`SUSPEND`/`SUSPEND_IMMEDIATE`)**, **Auto-Suspend(60초 최소 과금 + SSD 캐시 수명)**, **`ACCOUNT_USAGE` vs `INFORMATION_SCHEMA`**, **Serverless vs Warehouse 과금 분리**.

### Domain 3: Data Loading, Snowpipe, Streams/Tasks, Dynamic Tables & Snowpark (25% · 500문항)
- **일괄 적재 & 언로드**: **`COPY INTO`**(100~250MB 압축 파일 · 64일 Load History · `ON_ERROR` · `VALIDATION_MODE`), **3대 Internal Stage(`@~` · `@%` · Named) vs External Stage(`STORAGE INTEGRATION`)**, **Schema Evolution & `STRIP_OUTER_ARRAY`(16MB `VARIANT` 한도)**, **`COPY INTO @stage`(`SINGLE = FALSE`)**.
- **연속 수집 & CDC 파이프라인**: **Snowpipe Auto-Ingest(SQS/SNS, 14일 이력)** vs **Snowpipe Streaming(Row-level Kafka)**, **Streams(Standard · Append-only · Insert-only, DML만 오프셋 소모, Stale 방지)**, **Tasks DAG + `WHEN SYSTEM$STREAM_HAS_DATA` 0크레딧 가드**.
- **선언적 변환 & 반정형 SQL**: **Dynamic Tables(`TARGET_LAG` / `DOWNSTREAM`)**, **`VARIANT` 대소문자 구분 경로 & `LATERAL FLATTEN(OUTER => TRUE)`**, **Stored Procedure(`OWNER` vs `CALLER`) vs UDF vs UDTF**, **External Access Integration(Network Rule + Secret)**.
- **Snowpark & 데이터 앱**: **Snowpark DataFrame Lazy Evaluation Pushdown**, **Anaconda Secure Sandbox & `@vectorized` UDF**, **Snowpark Container Services(SPCS GPU/Docker)**, **Streamlit in Snowflake vs Native App Framework**.

### Domain 4: Data Protection, Sharing, Iceberg & Cortex AI (25% · 500문항)
- **CDP & 재해 복구**: **Time Travel(`AT/BEFORE`, `UNDROP`, 0~90일)** vs **Fail-safe(7일 지원팀 전용)**, **`MIN_DATA_RETENTION_TIME_IN_DAYS`**, **Replication Group vs Failover Group(RPO/RTO & Client Redirect)**.
- **데이터 공유 생태계**: **Direct Share(동일 리전 Zero-Copy + Secure View 필수 + 소비자 과금)**, **Reader Account(비고객 + 공급자 과금)**, **Cross-Cloud Auto-Fulfillment Marketplace Listing**, **Snowflake Data Clean Rooms(`Aggregation Policy`)**.
- **오픈 레이크하우스 & Unistore**: **Snowflake-Managed vs Externally-Managed Apache Iceberg Tables**, **Snowflake Open Catalog(Apache Polaris)**, **Hybrid Tables(Unistore OLTP Row Locking)**, **Dynamic Iceberg Tables**.
- **Snowflake Cortex AI**: **Cortex LLM SQL(`COMPLETE`/`EMBED_TEXT`/`SUMMARIZE`)**, **Cortex Search(하이브리드 벡터+BM25 RAG)**, **Cortex Analyst(Semantic Model YAML Text-to-SQL)**, **Document AI & `SNOWFLAKE.ML.FORECAST`/`ANOMALY_DETECTION`**.

---

## 3. SnowPro 시험 고득점 황금률 6원칙

1. **'어디에서 실행되고 누가 돈을 내는가?'를 먼저 따져라**: Result Cache와 Metadata Cache, `EXPLAIN`, `SYSTEM$STREAM_HAS_DATA`는 **Cloud Services(Warehouse 0크레딧)**이고, Direct Share 컴퓨팅은 **소비자**, Reader Account는 **공급자**가 과금합니다.
2. **Scale Up과 Scale Out을 절대 혼동하지 마라**: 단일 거대 쿼리가 느리거나 Query Profile에 **Remote Spilling**이 보이면 **Scale Up(크기 확장)**이고, 다수 사용자가 몰려 **Queued** 대기 시간이 길면 **Scale Out(Multi-Cluster)**입니다.
3. **Clustering Key vs Search Optimization Service(SOS)를 정반대로 기억하라**: 날짜/테넌트 **대량 범위(Range) 스캔**에는 **Clustering Key**, 수십억 행 중 특정 주문번호 **단건 점 조회(`=`, `IN`, `LIKE '%...'`, `VARIANT`)**에는 **SOS**입니다.
4. **Transient vs Permanent의 7일 Fail-safe 비용 함정을 잡아내라**: 매일 덮어쓰는 스테이징/중간 ETL 테이블은 Fail-safe(7일)와 Time Travel(1일 이상) 스토리지가 불필요하므로 **`CREATE TRANSIENT TABLE`**이 FinOps 정답입니다.
5. **Stream 오프셋과 Stale 규칙을 정확히 적용하라**: `SELECT`나 롤백된 트랜잭션은 Stream 오프셋을 전진시키지 않으며 **커밋된 DML(`INSERT`/`MERGE`)**만 소비합니다. 또한 `DATA_RETENTION_TIME_IN_DAYS` 내에 소비하지 않으면 **Stale** 상태가 됩니다.
6. **Direct Share에는 일반 View가 아니라 반드시 `Secure View`만 넣을 수 있다**: 그리고 리전/클라우드가 다르면 Direct Share가 불가하므로 **Listing + Cross-Cloud Auto-Fulfillment**를 선택해야 합니다.

---

## 4. 공식 Snowflake 문서 & 추천 레퍼런스

| 영역 | 공식 Snowflake 문서 (Primary Sources) | 시험 직결 핵심 포인트 |
| :--- | :--- | :--- |
| **핵심 아키텍처 & 에디션** | [Snowflake Key Concepts & Architecture ↗](https://docs.snowflake.com/en/user-guide/intro-key-concepts) | 3계층 구조, Micro-partitions, 3대 캐시, 에디션별 기능 차이 |
| **성능 최적화 & FinOps** | [Optimizing Storage & Warehouse Performance ↗](https://docs.snowflake.com/en/user-guide/performance-query) | Clustering, SOS, QAS, Resource Monitors, `ACCOUNT_USAGE` |
| **파이프라인 & Snowpark** | [Data Loading, Dynamic Tables & Snowpark ↗](https://docs.snowflake.com/en/user-guide/data-load-overview) | `COPY INTO`, Snowpipe Streaming, Dynamic Tables, SPCS |
| **Iceberg & Cortex AI** | [Apache Iceberg Tables & Snowflake Cortex AI ↗](https://docs.snowflake.com/en/user-guide/snowflake-cortex/aisql) | Open Catalog(Polaris), Cortex Search/Analyst, Document AI |
