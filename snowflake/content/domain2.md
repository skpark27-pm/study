# Domain 2: Virtual Warehouses, Performance Tuning & Cost Optimization (25%)

> **핵심 목표**: **Virtual Warehouse Scale Up vs Multi-Cluster Scale Out(`STANDARD`/`ECONOMY`)**, **Snowpark-Optimized Warehouse**, **Automatic Clustering vs Search Optimization Service(SOS) vs Query Acceleration Service(QAS)** 3대 가속 엔진의 정확한 구분, **Permanent vs Transient vs Temporary Tables**, **Standard/Secure/Materialized View & Zero-Copy Cloning**, 그리고 **Resource Monitors · 60초 최소 빌링 · `ACCOUNT_USAGE` vs `INFORMATION_SCHEMA` FinOps**까지 성능과 비용을 동시에 최적화하는 아키텍트 역량을 정복합니다.

---

## 1. Virtual Warehouse 크기 · Multi-Cluster & 전용 컴퓨팅

### 1.1 Warehouse 크기별 크레딧 & Scale Up vs Scale Out 의사결정

| Size | X-Small | Small | Medium | Large | X-Large | 2X-Large | 3X-Large | 4X-Large | 5X-Large | 6X-Large |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **노드(서버) 수** | 1 | 2 | 4 | 8 | 16 | 32 | 64 | 128 | 256 | 512 |
| **시간당 크레딧 (Standard)** | **1** | **2** | **4** | **8** | **16** | **32** | **64** | **128** | **256** | **512** |

* **Scale Up (크기 상향: 예 M → L)**:
  - 클러스터 내 서버 수와 총 RAM/로컬 SSD/CPU가 **단계당 정확히 2배**로 늘어납니다.
  - **적합 상황**: 단일 대형 ETL/조인 쿼리가 느리거나 Query Profile에서 **Memory Spilling**이 발생할 때.
  - **비용 역설**: Large(8크레딧/h)는 Medium(4크레딧/h)보다 시간당 단가가 2배지만, Large에서 쿼리가 10분 대신 **5분** 만에 끝난다면 실제 소모 크레딧은 완전히 동일하고 응답 속도만 2배 빨라집니다!
* **Scale Out (Multi-Cluster Warehouse: Enterprise 이상)**:
  - 동일한 크기의 클러스터를 수평으로 여러 개(최대 10개 이상) 동적 복제해 동시 요청을 분산 처리합니다.
  - **적합 상황**: 개별 쿼리는 빠르고 가벼운데 수백 명의 BI 사용자나 대시보드 타일이 동시에 쏟아져 **`Queued` 대기 시간**이 길어질 때.

### 1.2 Multi-Cluster Scaling Policy: `STANDARD` vs `ECONOMY` & 모드

```sql
CREATE WAREHOUSE BI_READER_WH WITH
  WAREHOUSE_SIZE = 'MEDIUM'
  MIN_CLUSTER_COUNT = 1
  MAX_CLUSTER_COUNT = 6
  SCALING_POLICY = 'STANDARD'      -- vs 'ECONOMY'
  AUTO_SUSPEND = 300               -- 5분 (BI SSD 캐시 보존 최적화)
  AUTO_RESUME = TRUE
  MAX_CONCURRENCY_LEVEL = 8;       -- 클러스터당 동시 실행 슬롯 수
```

| 정책 | 클러스터 추가(Scale Out) 조건 | 클러스터 축소(Scale In) 조건 | 최적 워크로드 |
| :--- | :--- | :--- | :--- |
| **`STANDARD`** (기본값) | **즉각 확장**: 큐에 대기 중인 쿼리가 생기거나 시스템이 1개 이상 실행할 부하로 판단하면 즉시 추가 클러스터 시작 | 2~3회 연속(1분 간격) 저부하 확인 시 점진적으로 1개씩 축소 | **실시간 고객·임원 BI 대시보드** (지연 최소화 우선) |
| **`ECONOMY`** | **보수적 지연 확장**: 현재 가동 중인 클러스터들이 **최소 6분 이상** 계속 바쁠 만큼 충분한 대기 부하가 쌓였을 때만 새 클러스터 추가 | 5~6회 연속 저부하 확인 시 축소 (현재 부하를 기존 클러스터로 흡수 가능할 때) | **사내 비긴급 Ad-hoc/배치 동시성** (크레딧 절감 우선) |

* **Auto-scale vs Maximized 모드**: `MIN_CLUSTER_COUNT < MAX_CLUSTER_COUNT`면 부하에 따라 탄력 확장하는 **Auto-scale 모드**이고, `MIN_CLUSTER_COUNT = MAX_CLUSTER_COUNT` (>1)이면 항상 최대 클러스터 수를 띄워두는 **Maximized 모드**입니다(급작스러운 정시 스파이크 시 기동 지연 회피 용도).

### 1.3 `MAX_CONCURRENCY_LEVEL` · 타임아웃 가드레일 & Snowpark-Optimized Warehouse

* **`MAX_CONCURRENCY_LEVEL` (기본값 8)**:
  - 클러스터당 동시에 실행할 수 있는 SQL 문 수입니다. 값을 8→4로 낮추면 동시 쿼리당 할당되는 가용 RAM이 2배로 늘어 **복잡한 메모리 집약 쿼리의 Spilling을 줄일 수 있고**, 반대로 가벼운 초고속 조회 위주라면 값을 16~32로 높여 클러스터 활용률을 높일 수 있습니다.
* **폭주 쿼리 방지 타임아웃**:
  - `STATEMENT_TIMEOUT_IN_SECONDS` (기본 172,800초 = 48시간! 반드시 3600초 등으로 제한 권장)
  - `STATEMENT_QUEUED_TIMEOUT_IN_SECONDS` (큐 대기 한계 시간 설정으로 무한 대기 차단)
* **Snowpark-Optimized Warehouse (`WAREHOUSE_TYPE = 'SNOWPARK-OPTIMIZED'`)**:
  - 일반 Standard Warehouse 대비 **노드당 16배 큰 RAM 및 더 큰 로컬 캐시**를 제공합니다(최소 크기 Medium부터, 시간당 크레딧 단가 높음). 대규모 Python DataFrame ML 학습이나 인메모리 처리 시 발생하는 OOM을 해결할 때만 전용으로 분리 생성합니다.

---

## 2. 파티션 프루닝 · Clustering · SOS & QAS 3대 가속 엔진

성능 최적화 시험 문제에서 가장 빈번히 출제되는 **3대 성능 가속 기능(Automatic Clustering vs Search Optimization Service vs Query Acceleration Service)**을 완벽히 분리해야 합니다.

### 2.1 3대 성능 가속 기능 정밀 비교 매트릭스

| 가속 기능 | 해결하는 쿼리 패턴 | 작동 메커니즘 | 적합 테이블 규모 & 제약 | 과금 방식 |
| :--- | :--- | :--- | :--- | :--- |
| **Clustering Key + Automatic Clustering** | **대용량 범위 스캔 (`BETWEEN`, `>=`, `GROUP BY`, `JOIN`)** (예: 최근 7일 로그) | 백그라운드에서 Micro-partition 행을 키 순서대로 물리 재정렬해 Min/Max 범위 겹침 축소 | **수 TB 이상 대용량 테이블**; 너무 높은 카디널리티(UUID/밀리초) 단독 사용 금지 | **Serverless Compute** + 재작성 Time Travel 스토리지 |
| **Search Optimization Service (SOS)** | **고카디널리티 단건 점 조회 (`=`, `IN`), `LIKE '%abc%'`, `VARIANT` 키, `GEOGRAPHY` 교차** | 테이블 외부에 별도의 **Search Access Path(블룸 필터류) 자료구조** 구축 | **수억~수십억 행 테이블에서 소수 행만 뽑을 때** (Enterprise+); 풀 스캔 집계엔 무용 | **Serverless Compute** + 인덱스 스토리지 |
| **Query Acceleration Service (QAS)** | **비정기·돌발성 초대형 Ad-hoc 스캔/필터/집계 쿼리** (이상치 스파이크) | 소형 Warehouse가 감당 못 하는 대량 스캔 조각만 **서버리스 컴퓨팅 풀로 동적 오프로드** | 평상시엔 S/M 유지, 가끔 거대 쿼리 실행 시 (Enterprise+) | **Serverless Compute** (`QUERY_ACCELERATION_MAX_SCALE_FACTOR` 상한) |

#### [실전 Lab] Clustering 진단 → Key 설정 & SOS/QAS 적용 SQL

```sql
-- 1) Clustering Key 도입 전 반드시 현재 파티션 정렬 상태(Depth/Overlap) 정량 진단!
SELECT SYSTEM$CLUSTERING_INFORMATION('PROD_DW.EVENTS.CLICKSTREAM', '(event_date, tenant_id)');
-- 반환 JSON에서 average_depth가 1.0~2.0이면 이미 잘 정렬됨. 50+라면 클러스터링 효과 매우 큼!

-- 주의: 밀리초 TIMESTAMP 직접 지정 금지 -> 카디널리티가 너무 높아 재정렬 낭비!
-- ✅ TO_DATE 또는 DATE_TRUNC로 카디널리티를 낮춘 Expression Clustering Key 지정
ALTER TABLE PROD_DW.EVENTS.CLICKSTREAM
  CLUSTER BY (TO_DATE(event_ts), tenant_id);

-- 2) 특정 주문 ID 단건 조회 및 JSON 페이로드 검색 가속: Search Optimization Service (SOS)
ALTER TABLE PROD_DW.EVENTS.CLICKSTREAM
  ADD SEARCH OPTIMIZATION ON EQUALITY(order_id, user_uuid), SUBSTRING(raw_ua);
ALTER TABLE PROD_DW.EVENTS.CLICKSTREAM
  ADD SEARCH OPTIMIZATION ON EQUALITY(payload:device_id);

-- 3) 가끔 폭주하는 Ad-hoc 분석용 Warehouse에 Query Acceleration Service (QAS) 활성화
-- 먼저 특정 쿼리가 QAS 혜택을 받을 수 있는지 무료 추정!
SELECT PARSE_JSON(SYSTEM$ESTIMATE_QUERY_ACCELERATION('01b2c3d4-0001-2345-0000-000012345678'));

ALTER WAREHOUSE ADHOC_ANALYST_WH SET
  ENABLE_QUERY_ACCELERATION = TRUE
  QUERY_ACCELERATION_MAX_SCALE_FACTOR = 8;  -- 최대 8배 서버리스 확장 상한 (0 = 무제한)
```

> **🎯 실전/시험 3대 가속 함정**:
> 1. **Clustering Key의 카디널리티 함정**: `transaction_uuid`나 밀리초 단위 `created_at`을 그대로 Clustering Key로 잡으면 모든 값이 고유해 Micro-partition 재정렬이 끝나지 않고 Serverless 크레딧만 폭증합니다! 반드시 `DATE_TRUNC('DAY', created_at)`처럼 적절한 범위로 잘라 쓰거나, 단건 `transaction_uuid = '...'` 검색 목적이라면 Clustering 대신 **SOS**를 켜세요.
> 2. **쿼리 작성 안티패턴으로 인한 프루닝 무력화**: `WHERE TO_CHAR(order_date, 'YYYY-MM') = '2026-12'`처럼 **파티션/클러스터링 컬럼을 함수로 감싸면** Min/Max 메타데이터 프루닝이 깨져 전체 테이블을 스캔합니다! 반드시 `WHERE order_date >= '2026-12-01' AND order_date < '2027-01-01'` 형태로 원본 컬럼을 노출하세요.

---

## 3. 테이블 유형 · 뷰 계층 & Zero-Copy Cloning

### 3.1 Permanent vs Transient vs Temporary vs External vs Dynamic vs Hybrid Tables

| 테이블 유형 | 수명 범위 | Time Travel 최대 기간 | Fail-safe 기간 | 시험 핵심 선택 기준 & FinOps 포인트 |
| :--- | :--- | :--- | :--- | :--- |
| **Permanent (기본값)** | 영구 (`DROP` 전까지) | Standard 1일 / **Enterprise+ 0~90일** | **7일 (비설정 강제)** | 핵심 프로덕션 팩트/차원 테이블 (최고 내구성) |
| **Transient** | 영구 (`DROP` 전까지) | **0 ~ 1일** | **0일 (없음!)** | **매일 재적재/덮어쓰는 ETL 스테이징/중간 테이블** (7일 Fail-safe 스토리지 비용 100% 절감!) |
| **Temporary** | **단일 세션 종료 시 자동 삭제** | **0 ~ 1일** | **0일** | 세션 내 중간 연산 작업 (타 세션/타 사용자에게 절대 보이지 않음; 동일 이름 Permanent 테이블 가림 주의) |
| **External Table** | 영구 (메타데이터만) | 미지원 | 미지원 | S3/GCS 외부 Parquet 직접 읽기 전용 조회 (DML 불가, 느림 → 필요시 위에 Materialized View) |
| **Apache Iceberg** | 영구 (고객 버킷 Parquet) | 지원 (스냅샷) | N/A (고객 스토리지) | 오픈 레이크하우스 멀티엔진(Spark/Trino/Snowflake) 공유 |
| **Hybrid Table** | 영구 (Unistore) | 지원 | 지원 | Row-level Locking + PK/FK 강제 초저지연 **OLTP 단건 트랜잭션 + 분석** |

> **🎯 실전/시험 함정**: 데이터베이스나 스키마 자체를 `CREATE TRANSIENT DATABASE stage_db;` 또는 `CREATE TRANSIENT SCHEMA etl_work;`로 생성하면 그 아래에 기본 `CREATE TABLE`로 만드는 모든 테이블이 자동으로 **Transient Table**이 되어 실수로 인한 7일 Fail-safe 스토리지 폭증을 원천 차단할 수 있습니다!

### 3.2 Standard View vs Secure View vs Materialized View

| 뷰 유형 | SQL 정의 은닉 | 옵티마이저 푸시다운 | 사전 계산 저장 & 비용 | 핵심 제약 (시험 단골 함정!) |
| :--- | :---: | :---: | :--- | :--- |
| **Standard View** | 비은닉 (`GET_DDL` 가능) | **최대 최적화** (필터 푸시다운) | 저장 X (쿼리 시마다 계산) | 보안 민감 필터/로직이 실행 계획·오류 메시지로 추론될 수 있음 |
| **Secure View** | **은닉 (소유자 외 불가)** | **보안상 제한적** (약간 느려질 수 있음) | 저장 X | **Direct Data Share에 반드시 필수** (일반 View는 Share 불가!) |
| **Materialized View (MV)** | 선택 가능 (`SECURE`) | 자동 쿼리 리라이트(Rewrite) | **실제 결과 저장 + Serverless 자동 유지** | **단일 테이블만 참조 가능 (`JOIN`·`UNION`·비결정 함수·`HAVING`·`LIMIT` 절대 불가!)** |

* **Zero-Copy Cloning (`CREATE DATABASE dev_db CLONE prod_db;`)**:
  - 테라바이트급 프로덕션 DB를 개발/테스트 환경으로 복제할 때 데이터를 물리 복사하지 않고 Micro-partition 포인터만 공유합니다. 복제 직후 추가 스토리지는 **0 bytes**이며, 개발 DB에서 특정 테이블 행을 수정(Copy-on-Write)할 때만 새로 생성된 Micro-partition 만큼 과금됩니다.
  - **Time Travel 결합**: `CREATE TABLE orders_restored CLONE orders AT(OFFSET => -3600);` — 잘못된 `UPDATE` 1시간 전 상태로 즉시 복제본을 띄워 안전하게 복구 가능!
  - **주의**: Internal Stage 파일들과 Named Stream의 현재 오프셋은 Clone 시 복제되지 않으며, External Stage 메타데이터는 복제됩니다.

---

## 4. FinOps · Resource Monitor · 과금 모니터링 정복

### 4.1 Snowflake 크레딧 60초 최소 빌링 & `AUTO_SUSPEND` 최적화

Snowflake Virtual Warehouse는 다음 **정확한 빌링 규칙**을 따릅니다:
1. **기동(Resume) 시 최소 60초(1분) 크레딧 무조건 과금**, 이후부터는 **1초 단위(Per-second billing)** 과금!
2. 예시: X-Small Warehouse를 15초 만에 끄고 10초 뒤 다시 켜고를 1시간 동안 20번 반복하면, 실제 일한 시간은 5분이어도 **20분치(최소 60초 × 20회)**가 청구될 뿐 아니라 매번 로컬 SSD 캐시가 날아갑니다!
3. **권장 설정**:
   - 배치/ETL 전용 Warehouse: **`AUTO_SUSPEND = 60` (1분)** — 작업 끝나면 1분 내 즉시 정지해 낭비 최소화.
   - BI/Ad-hoc 탐색용 Warehouse: **`AUTO_SUSPEND = 300 ~ 600` (5~10분)** — 반복 조회 시 로컬 SSD 캐시를 유지해 쿼리 속도를 높이고 빈번한 60초 재기동 오버헤드 방지.
   - 항상 `AUTO_RESUME = TRUE` 활성화.

### 4.2 Resource Monitor — 폭주 크레딧 차단 3대 액션

```sql
USE ROLE ACCOUNTADMIN;

CREATE OR REPLACE RESOURCE MONITOR monthly_bi_rm WITH
  CREDIT_QUOTA = 2000
  FREQUENCY = MONTHLY
  START_TIMESTAMP = IMMEDIATELY
  TRIGGERS
    ON 75 PERCENT DO NOTIFY
    ON 90 PERCENT DO NOTIFY
    ON 100 PERCENT DO SUSPEND            -- 진행 중인 쿼리는 마치고 새 쿼리 거부 후 정지
    ON 110 PERCENT DO SUSPEND_IMMEDIATE; -- 실행 중인 폭주 쿼리까지 즉시 강제 Kill!

ALTER WAREHOUSE BI_READER_WH SET RESOURCE_MONITOR = monthly_bi_rm;
```

* **`SUSPEND` vs `SUSPEND_IMMEDIATE` 차이**:
  - `SUSPEND`: 할당량 도달 시 이미 돌고 있는 쿼리가 끝날 때까지는 기다렸다가 정지합니다(따라서 실행 중인 거대 카테시안 조인이 500크레딧을 더 태워 125%까지 넘어갈 수 있음).
  - `SUSPEND_IMMEDIATE`: 진행 중인 모든 쿼리를 즉시 취소(`ABORT`)하고 강제 정지합니다.
* **중요 한계**: Resource Monitor는 **오직 사용자 관리형 Virtual Warehouse 크레딧만 통제**하며, Snowpipe, Automatic Clustering, Search Optimization, Serverless Tasks 같은 **Serverless Compute** 비용에는 작동하지 않습니다!

### 4.3 `SNOWFLAKE.ACCOUNT_USAGE` vs `INFORMATION_SCHEMA` 비교

| 비교 항목 | `INFORMATION_SCHEMA` (각 DB 내장) | `SNOWFLAKE.ACCOUNT_USAGE` (공유 DB) |
| :--- | :--- | :--- |
| **데이터 반영 지연 (Latency)** | **실시간 (0초 지연)** | **45분 ~ 최대 3시간 지연** |
| **데이터 보존 기간** | **7일 ~ 14일** (단기, 테이블 함수별 상이) | **365일 (1년)** 장기 보존 |
| **삭제된(Dropped) 객체 포함** | 미포함 (활성 객체만 조회) | **포함 (`DELETED` 타임스탬프 보유)** |
| **Serverless & 스토리지 과금** | 제한적 (Warehouse 중심 일부 함수) | **포함** (`METERING_HISTORY`, `STORAGE_USAGE`, `ACCESS_HISTORY`, `AUTOMATIC_CLUSTERING_HISTORY`) |
| **최적 용도** | 방금 1분 전 실패한 쿼리 즉시 디버깅 | 월별 부서별 FinOps 차지백(Chargeback), 6개월 추세, 보안/계보 감사 |

---

## 5. Domain 2 실전 시험 함정 요약 6선

1. **오전 9시에 200명의 직원이 동시에 대시보드를 열어 `Queued` 대기 시간이 40초씩 걸린다. 관리자가 Warehouse 크기를 Medium→2XL로 키웠는데 여전히 대기한다** → 동시성 큐잉은 Scale Up이 아니라 **Multi-Cluster Scale Out (`MAX_CLUSTER_COUNT` 확장, `STANDARD` 정책)**으로 풀어야 합니다!
2. **매일 밤 `TRUNCATE` 후 `INSERT`하는 10TB 스테이징 테이블의 스토리지 요금이 실제 데이터 크기의 8배나 나왔다** → 기본 `Permanent Table`이라서 **7일 Fail-safe + Time Travel** 이전 버전 파티션이 모두 과금된 것입니다! **`TRANSIENT TABLE`**로 전환하세요.
3. **주문번호 `order_id = 'ORD-9928172'` 단건 점 조회가 느려서 아키텍트가 `CLUSTER BY (order_id)`를 걸었더니 오히려 Serverless 크레딧만 폭증했다** → 고카디널리티 UUID/주문번호 단건 점 조회는 Clustering Key가 아니라 **`Search Optimization Service (SOS)`**를 적용해야 합니다!
4. **3개 테이블을 `JOIN`하는 복잡한 대시보드 쿼리를 가속하려고 `CREATE MATERIALIZED VIEW`를 실행했는데 오류가 발생했다** → Snowflake의 **Materialized View는 단일 테이블만 참조 가능(JOIN 불가)**합니다. 다중 테이블 사전 집계에는 **`Dynamic Table`**을 사용하세요.
5. **유휴 비용을 극한으로 줄이기 위해 BI Warehouse의 `AUTO_SUSPEND = 5`(5초)로 설정했더니 오히려 월간 크레딧이 늘고 쿼리가 느려졌다** → 60초 최소 빌링 규칙 때문에 매번 1분치 요금이 청구되고, 5초마다 꺼지며 **Warehouse 로컬 SSD 캐시가 계속 초기화**되었기 때문입니다.
6. **어제 밤에 발생한 Snowpipe 및 Automatic Clustering 비용을 확인하려고 `INFORMATION_SCHEMA.WAREHOUSE_METERING_HISTORY`를 조회했는데 안 보인다** → Serverless 비용과 장기 과금 감사에는 **`SNOWFLAKE.ACCOUNT_USAGE.METERING_HISTORY`**를 조회해야 합니다!


---

## 6. 심화 실전 Lab: FinOps 차지백(Chargeback) & Serverless 비용 감사 SQL

엔터프라이즈 Data Cloud Architect 실무에서는 부서별 Warehouse 비용과 숨은 Serverless 백그라운드 비용을 정확히 분리해 추적하는 SQL 대시보드가 필수입니다.

### 6.1 부서별 Warehouse 크레딧 + Serverless 비용 통합 집계 (`METERING_HISTORY`)

```sql
-- 최근 30일간 서비스 유형별(Warehouse vs Snowpipe vs Clustering vs SOS vs Cortex) 크레딧 합계
SELECT
    service_type,
    name AS object_or_wh_name,
    ROUND(SUM(credits_used_compute), 2) AS compute_credits,
    ROUND(SUM(credits_used_cloud_services), 2) AS cloud_services_credits,
    ROUND(SUM(credits_used), 2) AS total_credits
FROM SNOWFLAKE.ACCOUNT_USAGE.METERING_HISTORY
WHERE start_time >= DATEADD('day', -30, CURRENT_TIMESTAMP())
GROUP BY 1, 2
ORDER BY total_credits DESC;

-- Query Attribution History: 동일 공유 BI Warehouse 내에서 '누가' 크레딧을 가장 많이 썼는지 추정
SELECT
    user_name,
    role_name,
    COUNT(*) AS query_cnt,
    ROUND(SUM(credits_attributed_compute), 2) AS est_compute_credits
FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_ATTRIBUTION_HISTORY
WHERE start_time >= DATEADD('day', -30, CURRENT_TIMESTAMP())
GROUP BY 1, 2
ORDER BY est_compute_credits DESC
LIMIT 20;
```

### 6.2 `WAREHOUSE` vs `SERVERLESS` 비용 폭주 방지 5대 체크리스트

1. **Multi-Cluster Max 상한 점검**: 급한 Ad-hoc 팀 Warehouse에 `MAX_CLUSTER_COUNT = 10`을 열어두고 `ECONOMY` 대신 `STANDARD`를 쓰면 동시 쿼리 시 순식간에 10배 크레딧이 청구됩니다. 용도별로 2~4 상한을 설정하세요.
2. **Cloud Services 10% 초과 경보**: `METERING_DAILY_HISTORY`에서 `credits_used_cloud_services > credits_used_compute * 0.1`인 날이 반복되면 JDBC/ODBC 드라이버의 불필요한 `SHOW TABLES`/`GET_DDL` 폴링이나 비효율적 Metadata 쿼리를 제거하세요.
3. **고비용 Clustering Key 재검토**: `AUTOMATIC_CLUSTERING_HISTORY` 비용이 해당 테이블 조회 Warehouse 비용보다 높다면 Clustering Key 컬럼의 카디널리티가 너무 높거나 불필요하게 자주 `MERGE`/`UPDATE`가 발생하고 있는 것입니다.
4. **미사용 Materialized View / SOS 정리**: `ACCESS_HISTORY`에서 최근 90일간 아무도 조회하지 않는 테이블 위의 MV나 SOS를 제거해 백그라운드 유지보수 크레딧을 회수합니다.
5. **Query Tagging 강제**: dbt 모델·Airflow DAG·BI 대시보드마다 `ALTER SESSION SET QUERY_TAG = 'team=mkt;dag=daily_attribution';`를 삽입해 `QUERY_HISTORY` 기반 100% 정확한 팀별 비용 배분을 구현합니다.


### 6.3 `STORAGE_USAGE` vs `TABLE_STORAGE_METRICS` 스토리지 비용 분해

```sql
-- Active 데이터보다 Time Travel / Fail-safe가 비정상적으로 큰 "비용 누수 테이블" TOP 15 찾기!
SELECT
    table_catalog || '.' || table_schema || '.' || table_name AS fqtn,
    is_transient,
    ROUND(active_bytes / POWER(1024, 3), 2) AS active_gb,
    ROUND(time_travel_bytes / POWER(1024, 3), 2) AS time_travel_gb,
    ROUND(failsafe_bytes / POWER(1024, 3), 2) AS failsafe_gb,
    ROUND((time_travel_bytes + failsafe_bytes) / NULLIF(active_bytes, 0), 2) AS retention_overhead_ratio
FROM SNOWFLAKE.ACCOUNT_USAGE.TABLE_STORAGE_METRICS
WHERE deleted IS NULL
  AND (time_travel_bytes + failsafe_bytes) > 10 * POWER(1024, 3)
ORDER BY (time_travel_bytes + failsafe_bytes) DESC
LIMIT 15;
```

* **FinOps 진단**: `is_transient = 'NO'`(Permanent)이면서 `retention_overhead_ratio`가 `3.0` 이상인 스테이징/배치 덮어쓰기 테이블을 발견하면 즉시 **`CREATE OR REPLACE TRANSIENT TABLE`**로 전환해 Fail-safe 7일 스토리지 비용을 0으로 줄이세요!


### 6.4 Warehouse 크기 선정 및 Multi-Cluster 동시성 튜닝 치트 시트

| 워크로드 특성 | 권장 Warehouse 구성 | 핵심 파라미터 근거 |
| :--- | :--- | :--- |
| **대형 야간 ETL / Spark-대체 SQL 조인** | `LARGE` 또는 `XLARGE` 단일 클러스터 | Spilling 제거 우선; `AUTO_SUSPEND = 60`, `MAX_CONCURRENCY_LEVEL = 4` |
| **주간 200명 동시 BI 대시보드 (Looker/Tableau)** | `MEDIUM` × Multi-Cluster (`MIN=1`, `MAX=5`) | 큐잉 제거 우선; `SCALING_POLICY = 'STANDARD'`, `AUTO_SUSPEND = 300` (SSD 캐시 보존) |
| **ML Python/XGBoost 대용량 인메모리 처리** | `SNOWPARK-OPTIMIZED` (`MEMORY_16X`, `MEDIUM`+) | RAM 16배 확보로 Python `MemoryError` 방지 |
