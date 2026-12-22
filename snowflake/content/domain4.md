# Domain 4: Data Protection, Sharing, Iceberg & Cortex AI (25%)

> **핵심 목표**: Snowflake의 **Continuous Data Protection(Time Travel 0~90일 · Fail-safe 7일 · `MIN_DATA_RETENTION_TIME_IN_DAYS`)**, 리전·클라우드 재해 복구(**Replication Group vs Failover Group**), **Secure Data Sharing(Direct Share · Reader Account · Cross-Cloud Auto-Fulfillment · Data Clean Rooms)**, 오픈 레이크하우스(**Apache Iceberg Tables · Open Catalog Polaris · Unistore Hybrid Tables**), 그리고 **Snowflake Cortex AI(LLM SQL · Cortex Search · Cortex Analyst · Document AI)**까지 아키텍트 수준의 심층 지식을 완성합니다.

---

## 1. Time Travel · Fail-safe & 재해 복구(DR) 토폴로지

### 1.1 Continuous Data Protection (CDP): Time Travel vs Fail-safe 완전 구분

```
[DML 변경/DROP 발생]
   │
   ▼  0 ~ DATA_RETENTION_TIME_IN_DAYS (Standard: 0~1일, Enterprise+: Permanent 최대 90일, Transient/Temp: 0~1일)
[Time Travel 계층] — 사용자 셀프 서비스! (SELECT ... AT/BEFORE, CLONE ... AT, UNDROP TABLE/SCHEMA/DB)
   │
   ▼  Time Travel 만료 직후 (오직 Permanent Table만 진입! Transient/Temp는 0일)
[Fail-safe 계층 (고정 7일)] — 사용자 SQL 조회/UNDROP 절대 불가! 비설정 재해 시 Snowflake 지원팀만 복구 가능
   │
   ▼  7일 만료
[영구 물리 삭제 (Purged)]
```

#### [실전 Lab] Time Travel 복구 & `CREATE OR REPLACE` 후 `UNDROP` 충돌 해결

```sql
-- 1) 실수로 WHERE 절 없이 UPDATE 해버린 5분 전 또는 특정 Query ID 직전 상태 조회
SELECT * FROM prod_dw.crm.users BEFORE(STATEMENT => '01b8a9c1-0002-1111-0000-000000012345');
SELECT * FROM prod_dw.crm.users AT(OFFSET => -300);  -- 300초(5분) 전

-- 2) Zero-Copy Clone + Time Travel 결합해 안전하게 복구본 생성 후 교체
CREATE TABLE prod_dw.crm.users_recovered
  CLONE prod_dw.crm.users BEFORE(STATEMENT => '01b8a9c1-0002-1111-0000-000000012345');

ALTER TABLE prod_dw.crm.users SWAP WITH prod_dw.crm.users_recovered;

-- 3) ⚠️ 시험 단골 함정: 실수로 CREATE OR REPLACE TABLE users (...) 로 덮어쓴 뒤 원본 복구하기!
-- 이미 새 'users' 테이블이 존재하므로 바로 UNDROP TABLE users; 하면 "Object already exists" 오류 발생!
ALTER TABLE prod_dw.crm.users RENAME TO prod_dw.crm.users_new_empty;
UNDROP TABLE prod_dw.crm.users;  -- 이제 직전 버전의 원본 users 테이블이 즉시 부활!
```

* **`DATA_RETENTION_TIME_IN_DAYS` vs `MIN_DATA_RETENTION_TIME_IN_DAYS`**:
  - `DATA_RETENTION_TIME_IN_DAYS`: 계정/DB/스키마/테이블 수준 기본 보존 기간(기본 1일). 하위 객체가 명시적 설정이 없으면 상위 값을 상속받습니다.
  - `MIN_DATA_RETENTION_TIME_IN_DAYS`: `ACCOUNTADMIN`만 계정 수준에 거는 **강제 최소 하한선**입니다. 만약 계정에 `MIN = 14`, 테이블에 `DATA_RETENTION = 7`이 걸려 있다면 **14일**이 우선 적용됩니다! (단, Transient 테이블의 최대 한도 1일은 넘을 수 없음.)

### 1.2 Database Replication vs Replication Group vs Failover Group

| 복제 객체 | 복제 대상 범위 | 페일오버 승격 (Primary 전환) | Client Redirect (URL 자동 전환) | 에디션 요구 |
| :--- | :--- | :---: | :---: | :--- |
| **Database Replication** | 단일 데이터베이스 데이터·메타데이터만 | 수동 (제한적) | 미지원 | Standard+ |
| **Replication Group** | **다수 DB + 계정 객체(Roles, Users, Warehouses, Policies, Shares)** 일관 시점 스냅샷 | 불가 (읽기 전용 Secondary) | 미지원 | Standard+ |
| **Failover Group** | **다수 DB + 계정 객체 + Shares** 모두 포함 | **지원 (읽기/쓰기 Primary 즉시 승격)** | **지원 (`CONNECTION` URL 무수정 전환)** | **Business Critical+** |

> **🎯 실전/시험 함정**: "AWS Seoul 리전에서 장애가 났을 때 BI 도구(Tableau)나 ETL 스크립트의 연결 호스트명을 수정하지 않고도 AWS Tokyo 보조 계정이 즉시 쓰기 가능한 Primary로 승격되며 모든 Role·User·Masking Policy까지 그대로 유지되어야 한다" → **Business Critical Edition + Failover Group + Client Redirect (`CONNECTION`)**가 정답입니다!

---

## 2. Secure Data Sharing · Reader Account & Clean Rooms

### 2.1 4대 데이터 공유 모델 비교 매트릭스

| 공유 방식 | 타깃 대상 | 리전/클라우드 제약 | 데이터 복사 여부 | Compute 크레딧 과금 주체 |
| :--- | :--- | :--- | :---: | :--- |
| **Direct Share (`SHARE`)** | 기존 Snowflake 고객 계정 | **동일 클라우드 · 동일 리전만** | **Zero-Copy (복사 0)** | **소비자(Consumer)** 자신의 Warehouse |
| **Reader Account** | **비-Snowflake 고객** | 동일 리전 (공급자가 관리형 계정 생성) | Zero-Copy | **공급자(Provider)** 전액 부담 (Resource Monitor 필수!) |
| **Listing + Auto-Fulfillment** | **타 클라우드·타 리전** 고객 또는 Marketplace 공개 | **전 세계 크로스 클라우드/리전 가능** | 타깃 리전으로 자동 증분 복제 | 복제·스토리지는 공급자, 쿼리는 소비자 |
| **Snowflake Data Clean Rooms** | 원시 PII 노출 불가 경쟁사/제휴사 | 정책 기반 공동 연산 | 승인된 집계만 반환 | 설정에 따름 (Privacy-Safe) |

#### [실전 Lab] Direct Share 구성 및 Secure View 필수 규칙

```sql
USE ROLE ACCOUNTADMIN;

-- 1) Direct Share 생성
CREATE SHARE partner_sales_share;

-- 2) 공유할 DB/Schema USAGE 및 객체 SELECT 부여
GRANT USAGE ON DATABASE prod_dw TO SHARE partner_sales_share;
GRANT USAGE ON SCHEMA prod_dw.public_mart TO SHARE partner_sales_share;

-- ⚠️ 일반 Standard View는 Share에 추가 시 오류 발생! 반드시 SECURE VIEW만 가능!
GRANT SELECT ON VIEW prod_dw.public_mart.v_secure_daily_kpi TO SHARE partner_sales_share;

-- 3) 동일 리전 소비자 계정 추가 (orgname.accountname)
ALTER SHARE partner_sales_share ADD ACCOUNTS = myorg.partner_prod_acct;
```

> **🎯 실전/시험 3대 Data Sharing 함정**:
> 1. **공유된 데이터베이스는 소비자 계정에서 100% Read-Only입니다**: 소비자는 공유받은 테이블에 `INSERT`/`UPDATE`를 할 수 없고, **`Time Travel`이나 `Zero-Copy Clone`도 불가능**합니다(단, `CREATE TABLE local_copy AS SELECT ...`로 자신의 테이블로 복사해 저장하는 것은 가능).
> 2. **Reader Account 사용자 제약**: Reader Account에서는 자신의 자체 S3 파일 `COPY INTO` 업로드나 외부 데이터와의 조인이 불가능하며 오직 공급자가 공유한 데이터만 조회할 수 있습니다. (이미 Snowflake 계정을 가진 고객에게는 절대 Reader Account를 만들지 말고 Direct Share를 쓰세요!)
> 3. **Data Clean Rooms + Aggregation/Projection Policy**: 두 회사가 공통 고객 ID(`hashed_email`)로 조인해 전환율을 보려 할 때, 특정 1명의 행만 골라내는 공격을 막기 위해 `AGGREGATION POLICY`로 **"최소 5개 이상 행이 집계된 `GROUP BY` 결과만 반환 허용"**하고 `PROJECTION POLICY`로 조인 키 컬럼 자체의 `SELECT` 출력을 차단합니다.

---

## 3. Apache Iceberg · Open Catalog (Polaris) & Unistore Hybrid Tables

### 3.1 Snowflake-Managed vs Externally-Managed Apache Iceberg Tables

데이터 레이크하우스 개방성(Zero Vendor Lock-in) 요구가 커지면서 Snowflake는 고객 소유의 클라우드 스토리지(S3/GCS/Azure) 위 오픈 **Apache Parquet + Apache Iceberg** 메타데이터를 네이티브 1급 시민으로 지원합니다.

| 구분 | Snowflake-Managed Iceberg Table | Externally-Managed Iceberg Table |
| :--- | :--- | :--- |
| **스토리지 위치** | **고객 소유 클라우드 버킷 (`External Volume`)** | **고객 소유 클라우드 버킷 (`External Volume`)** |
| **메타데이터 카탈로그** | **Snowflake 자체 카탈로그** | **외부 카탈로그 (`Catalog Integration`: AWS Glue, Apache Polaris, Tabular 등)** |
| **Snowflake DML 쓰기** | **전체 DML (`INSERT`/`UPDATE`/`DELETE`/`MERGE`) 지원** | **읽기 전용 (Read-Only)** — 외부 엔진(Spark/Flink)이 쓰기 담당 |
| **외부 엔진 접근** | Polaris REST API / 스냅샷 메타 내보내기로 읽기 가능 | 외부 엔진이 자유롭게 읽고 쓰며 Snowflake가 `REFRESH`로 동기화 |
| **성능 (vs Native)** | **Native Snowflake Table에 거의 근접하는 고속 성능** | 구형 `External Table`보다 훨씬 빠르며 최신 Iceberg 스냅샷 프루닝 지원 |

#### [실전 Lab] Snowflake-Managed Iceberg Table & Dynamic Iceberg Table 생성

```sql
-- 1) 고객 S3 버킷을 가리키는 External Volume 생성 (Storage Integration과 유사)
CREATE OR REPLACE EXTERNAL VOLUME iceberg_ext_vol
  STORAGE_LOCATIONS = (
    (
      NAME = 'my-s3-iceberg-loc'
      STORAGE_PROVIDER = 'S3'
      STORAGE_BASE_URL = 's3://corp-open-lakehouse/iceberg/'
      STORAGE_AWS_ROLE_ARN = 'arn:aws:iam::123456789012:role/snowflake-iceberg-role'
    )
  );

-- 2) Snowflake-Managed Iceberg Table 생성 (데이터는 고객 S3에 오픈 Parquet+Iceberg로 저장!)
CREATE OR REPLACE ICEBERG TABLE lakehouse.gold.transactions_iceberg (
    tx_id STRING,
    customer_id STRING,
    amount DECIMAL(12, 2),
    tx_date DATE
)
  CATALOG = 'SNOWFLAKE'
  EXTERNAL_VOLUME = 'iceberg_ext_vol'
  BASE_LOCATION = 'gold/transactions/';
```

* **Snowflake Open Catalog (Apache Polaris 기반)**:
  - Apache Iceberg 공식 오픈소스 REST 카탈로그 구현체인 **Apache Polaris** 기반 관리형 서비스입니다. 여러 Snowflake 계정과 Apache Spark, Trino, Flink가 **동일한 Iceberg 테이블을 단일 RBAC 보안 및 ACID 트랜잭션 하에 동시에 읽고 쓰도록** 통합합니다.
* **Hybrid Tables (Unistore — HTAP)**:
  - 일반 분석 테이블은 컬럼형 50~500MB Micro-partition이라 초당 수천 건 단건 `UPDATE`에 취약합니다. **Hybrid Table**은 내부적으로 Row-store 인덱스(PK 고유성 강제, FK 참조 무결성 강제, Row-level Locking)와 분석용 동기화를 결합해 **올인원 OLTP 앱 백엔드 + 실시간 OLAP 조인**을 단일 Snowflake에서 수행합니다.

---

## 4. Snowflake Cortex AI · Search/Analyst & ML Functions

Snowflake Cortex AI는 고객 데이터를 외부 LLM 벤더 API로 전송하지 않고 **Snowflake 보안·RBAC 거버넌스 경계 안에서** 서버리스 SQL/Python으로 LLM과 ML을 실행합니다.

### 4.1 Cortex AI 스위트 4대 핵심 컴포넌트 매핑

| Cortex 서비스 | 핵심 기능 & 인터페이스 | 최적 사용 사례 (시험 정답 트리거) | 주요 제약 및 비용 팁 |
| :--- | :--- | :--- | :--- |
| **Cortex LLM SQL Functions** | `COMPLETE()`, `SUMMARIZE()`, `SENTIMENT()`, `TRANSLATE()`, `EMBED_TEXT_768/1024()`, `AI_CLASSIFY()` | 수백만 행 리뷰 감성/분류, 요약, 번역, 임베딩 생성을 SQL 파이프라인에서 배치 실행 | **결과를 테이블에 저장/캐싱하지 않고 BI 뷰에 `COMPLETE()`를 걸면 매 조회마다 토큰 과금!** |
| **Cortex Search** | `CREATE CORTEX SEARCH SERVICE` | **비정형 PDF/위키/티켓 기반 하이브리드(Vector + BM25 Keyword) + Reranker 관리형 RAG** | 원천 테이블 변경 시 **`TARGET_LAG`에 맞춰 자동 증분 임베딩/인덱싱** |
| **Cortex Analyst** | REST API + **Semantic Model YAML** | **정형 테이블 대상 고정밀 자연어 Text-to-SQL** (비즈니스 용어·조인·검증 쿼리 정의) | 비정형 문서 검색 불가 (정형 SQL 전용; 비정형은 Cortex Search와 에이전트 조합) |
| **Document AI & ML Functions** | Document AI UI/SQL + `SNOWFLAKE.ML.FORECAST` / `ANOMALY_DETECTION` | **PDF/이미지 송장·계약서 JSON 추출(Document AI)** 및 **SQL 기반 시계열 예측·KPI 이상 탐지** | Document AI는 전용 역할(`DOCUMENT_INTELLIGENCE_CREATOR`) 및 VLM 추론 크레딧 필요 |

#### [실전 Lab] Cortex Search(RAG) + Cortex LLM SQL 파이프라인 구현

```sql
-- 1) 고객 지원 문서 테이블 위에 완전 관리형 하이브리드 RAG 검색 서비스 생성 (Vector + BM25 + Rerank)
CREATE OR REPLACE CORTEX SEARCH SERVICE support_kb_search
  ON chunk_text
  ATTRIBUTES category, doc_lang, updated_at
  WAREHOUSE = AI_SEARCH_WH
  TARGET_LAG = '10 minutes'
AS (
  SELECT doc_id, category, doc_lang, updated_at, chunk_text
  FROM prod_dw.support.kb_chunks
);

-- 2) 검색 + LLM 답변 생성(RAG)을 단일 SQL로 결합하거나 Streamlit 앱에서 REST/Python 호출
WITH retrieved AS (
  SELECT PARSE_JSON(
    SNOWFLAKE.CORTEX.SEARCH_PREVIEW(
      'prod_dw.support.support_kb_search',
      '{"query": "환불 기간이 며칠인가요?", "columns": ["chunk_text", "doc_id"], "filter": {"@eq": {"doc_lang": "ko"}}, "limit": 3}'
    )
  )['results'] AS hits
)
SELECT SNOWFLAKE.CORTEX.COMPLETE(
  'llama3.1-70b',
  CONCAT('다음 공식 근거 문서만 참고하여 답변하세요:\n', hits::STRING, '\n\n질문: 환불 기간이 며칠인가요?')
) AS rag_answer
FROM retrieved;

-- 3) 내장 시계열 ML: Python/SageMaker 없이 SQL만으로 일일 매출 예측 모델 훈련 & 미래 14일 예측
CREATE OR REPLACE SNOWFLAKE.ML.FORECAST sales_forecaster(
  INPUT_DATA => SYSTEM$REFERENCE('TABLE', 'gold.daily_sales_ts'),
  TIMESTAMP_COLNAME => 'sale_date',
  TARGET_COLNAME => 'revenue'
);
CALL sales_forecaster!FORECAST(FORECASTING_PERIODS => 14);
```

### 4.2 Cortex Analyst Semantic Model YAML 핵심 구조

왜 단순 테이블 DDL만 LLM에게 주지 않고 **Semantic Model YAML**을 작성할까요? 실제 기업 DB에는 `ORD_AMT_ADJ_V2`, `STAT_CD = '04'` 같은 암호 같은 컬럼명과 복잡한 다중 조인이 가득하기 때문입니다. Semantic Model YAML은:
- **`logical_tables` & `dimensions` / `measures` / `time_dimensions`**: 컬럼의 비즈니스 동의어(`synonyms: ['매출', '거래액']`)와 기본 집계(`default_aggregation: sum`) 명시.
- **`relationships`**: 모호하지 않은 정확한 `JOIN` 키와 카디널리티(`many_to_one`) 정의.
- **`verified_queries`**: 현업이 검증한 골든 SQL 질문-쿼리 쌍을 제공해 Text-to-SQL 정확도를 95%+ 수준으로 끌어올립니다.

---

## 5. Domain 4 실전 시험 함정 요약 6선

1. **개발자가 실수로 `DROP TABLE orders`를 실행한 지 10일이 지났는데 Standard Edition 계정에서 `UNDROP TABLE orders`가 안 된다** → Standard Edition의 Time Travel 최대 한도는 **1일(24시간)**이므로 이미 **Fail-safe(7일)**마저 지나 영구 삭제되었습니다! (Enterprise 이상이어도 기본 보존 1일이었다면 7일 Fail-safe 만료 후 복구 불가; Fail-safe 기간 중에도 SQL 셀프 복구는 불가하며 Snowflake 지원팀 문의만 가능.)
2. **실수로 `CREATE OR REPLACE TABLE prod_tbl (...)`을 실행해 기존 데이터를 날린 뒤 바로 `UNDROP TABLE prod_tbl`을 쳤더니 오류가 발생했다** → 새 빈 테이블이 이미 그 이름을 차지하고 있으므로 먼저 **`ALTER TABLE prod_tbl RENAME TO prod_tbl_temp`** 후 `UNDROP`을 실행해야 합니다.
3. **미국 리전 Snowflake 계정의 데이터를 한국 서울 리전 파트너사의 Snowflake 계정으로 Zero-Copy Direct Share 하려는데 계정이 추가되지 않는다** → Direct Share는 **동일 클라우드·동일 리전**만 지원합니다! **`Listing + Cross-Cloud Auto-Fulfillment`**를 사용해야 합니다.
4. **이미 자체 Snowflake 계정을 보유한 대기업 고객에게 데이터를 팔면서 Reader Account를 생성해 주었더니 고객이 자사 테이블과 조인도 못 하고 우리 회사에 컴퓨팅 요금이 청구되었다** → Snowflake 보유 고객에게는 **Direct Share** 또는 **Listing**을 써야 소비자가 자체 Warehouse로 조인하고 비용을 냅니다.
5. **외부 Spark 잡이 고객 S3 버킷에 계속 새로운 데이터를 쓰는 오픈 Iceberg 테이블에 대해 Snowflake SQL에서 `INSERT`/`UPDATE`를 실행하려다 실패했다** → **`Externally-Managed Iceberg Table`**은 Snowflake에서 **읽기 전용(Read-Only)**입니다. Snowflake에서 쓰기까지 하려면 **Snowflake-Managed Iceberg**와 Open Catalog를 구성하세요.
6. **정형 매출 테이블에 대해 "지난 분기 VIP 고객 재구매율 알려줘"라는 자연어 챗봇을 만들려는데 `Cortex Search`만 붙였더니 숫자 집계 오답이 나온다** → 비정형 텍스트 검색은 `Cortex Search`, 정형 테이블 SQL 집계/분석은 **`Cortex Analyst (Semantic Model YAML)`**가 정답입니다!


---

## 6. 심화 실전 Lab: Failover Group DR 전환 · Clean Room 정책 & Cortex Analyst YAML

아키텍트 레벨(ADA-C01) 및 SnowPro Core에서 고득점을 가르는 다중 리전 재해 복구(Failover Group)와 Cortex Analyst Semantic Model 실전 구현 예시입니다.

### 6.1 Multi-Region Failover Group + Client Redirect (`CONNECTION`)

```sql
-- [Primary 계정: AWS Seoul] 1) 계정 객체와 DB를 묶은 Failover Group 생성 (10분 주기 증분 복제)
USE ROLE ACCOUNTADMIN;
CREATE FAILOVER GROUP corp_dr_fg
  OBJECT_TYPES = USERS, ROLES, WAREHOUSES, RESOURCE MONITORS, DATABASES, SHARES
  ALLOWED_DATABASES = PROD_DW, GOV_DB
  ALLOWED_ACCOUNTS = myorg.dr_tokyo_acct
  REPLICATION_SCHEDULE = '10 MINUTE';

-- 2) Client Redirect용 Global Connection URL 생성 (앱/BI는 이 URL만 바라봄!)
CREATE CONNECTION corp_prod_conn;
ALTER CONNECTION corp_prod_conn ENABLE FAILOVER TO ACCOUNTS myorg.dr_tokyo_acct;

-- [Secondary 계정: AWS Tokyo] 3) 복제본 생성 및 장애 발생 시 1분 내 Primary 승격!
CREATE FAILOVER GROUP corp_dr_fg AS REPLICA OF myorg.prod_seoul_acct.corp_dr_fg;
-- 실제 Seoul 리전 장애 시 Tokyo 계정에서 실행:
ALTER FAILOVER GROUP corp_dr_fg PRIMARY;
ALTER CONNECTION corp_prod_conn PRIMARY;  -- 모든 BI/ETL 클라이언트가 코드 수정 없이 Tokyo로 자동 라우팅!
```

### 6.2 Cortex Analyst Semantic Model YAML 표준 구조 (Text-to-SQL 환각 방지)

```yaml
name: retail_revenue_model
description: "전사 이커머스 매출 및 환불 분석용 공식 시맨틱 모델"
tables:
  - name: orders_fact
    base_table:
      database: PROD_DW
      schema: GOLD
      table: ORDERS_FACT
    time_dimensions:
      - name: order_date
        expr: ORDER_DT
        data_type: DATE
        synonyms: ["주문일", "매출일자"]
    measures:
      - name: net_revenue
        expr: NET_AMT_KRW
        data_type: NUMBER
        default_aggregation: sum
        synonyms: ["순매출", "매출액", "실적"]
    dimensions:
      - name: customer_tier
        expr: CUST_TIER_CD
        data_type: VARCHAR
        sample_values: ["VIP", "GOLD", "STANDARD"]
verified_queries:
  - name: vip_monthly_net_revenue
    question: "최근 3개월 VIP 고객 월별 순매출 알려줘"
    sql: |
      SELECT DATE_TRUNC('MONTH', order_dt) AS mth, SUM(net_amt_krw) AS net_revenue
      FROM PROD_DW.GOLD.ORDERS_FACT
      WHERE cust_tier_cd = 'VIP' AND order_dt >= DATEADD('month', -3, CURRENT_DATE())
      GROUP BY 1 ORDER BY 1;
```

### 6.3 Data Clean Rooms 보호 정책 (`AGGREGATION POLICY` + `PROJECTION POLICY`)

* **`CREATE AGGREGATION POLICY min_5_rows_ap AS () RETURNS AGGREGATION_CONSTRAINT -> AGGREGATION_CONSTRAINT(MIN_GROUP_SIZE => 5);`**: 테이블에 이 정책을 걸면 소비자는 최소 5개 이상 행이 묶인 `GROUP BY` 집계 쿼리만 실행할 수 있고, `SELECT *`나 1명만 필터링해 개인 신원을 역추적하는 쿼리는 Snowflake 엔진이 원천 거부합니다.
* **`CREATE PROJECTION POLICY hide_join_key AS () RETURNS PROJECTION_CONSTRAINT -> PROJECTION_CONSTRAINT(ALLOW => FALSE);`**: `hashed_email` 컬럼에 적용하면 `JOIN` 및 `WHERE` 조인 키로는 사용할 수 있지만 최종 `SELECT` 결과 목록에 값을 출력(`Project`)하는 것은 차단됩니다!


### 6.4 Document AI & Anomaly Detection 실전 SQL 파이프라인

```sql
-- 1) Document AI 모델(예: invoice_extractor)을 이용해 Internal Stage PDF에서 JSON 일괄 추출
SELECT
    relative_path,
    invoice_extractor!PREDICT(GET_PRESIGNED_URL(@docs_stage, relative_path), 1) AS extracted_json
FROM DIRECTORY(@docs_stage)
WHERE relative_path ILIKE '%.pdf';

-- 2) SNOWFLAKE.ML.ANOMALY_DETECTION: 일일 결제 건수 이상치(스파이크/급락) 자동 탐지
CREATE OR REPLACE SNOWFLAKE.ML.ANOMALY_DETECTION tx_anomaly_model(
    INPUT_DATA => SYSTEM$REFERENCE('TABLE', 'gold.daily_tx_baseline'),
    TIMESTAMP_COLNAME => 'tx_date',
    TARGET_COLNAME => 'tx_count',
    LABEL_COLNAME => ''  -- 비지도 학습 시 빈 문자열
);

CALL tx_anomaly_model!DETECT_ANOMALIES(
    INPUT_DATA => SYSTEM$REFERENCE('TABLE', 'gold.daily_tx_recent'),
    TIMESTAMP_COLNAME => 'tx_date',
    TARGET_COLNAME => 'tx_count',
    CONFIG_OBJECT => {'prediction_interval': 0.99}
);
```
* **Directory Table (`DIRECTORY(@docs_stage)`) 주의**: Stage에서 PDF/이미지 메타데이터를 SQL로 조회하려면 Stage 생성 또는 수정 시 `DIRECTORY = (ENABLE = TRUE)`를 활성화해야 하며, 파일 추가 후 `ALTER STAGE docs_stage REFRESH;` 또는 Auto-refresh 설정이 필요합니다.
