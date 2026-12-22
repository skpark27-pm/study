# Domain 3: Data Loading, Snowpipe, Streams/Tasks, Dynamic Tables & Snowpark (25%)

> **핵심 목표**: 배치 적재 **`COPY INTO`** & 3대 Internal/External Stage 최적화, **`Snowpipe Auto-Ingest` vs `Snowpipe Streaming`**, **Streams(Standard · Append-only · Insert-only) & Tasks DAG(`SYSTEM$STREAM_HAS_DATA` 0크레딧 가드)**, 선언적 파이프라인 **`Dynamic Tables`**, 반정형 `VARIANT`(16MB 한도 & `LATERAL FLATTEN`), **Stored Procedure(`OWNER` vs `CALLER`) vs UDF/UDTF**, 그리고 **Snowpark DataFrame Lazy Pushdown · SPCS GPU · Streamlit / Native Apps**까지 데이터 엔지니어링 파이프라인 전 영역을 정복합니다.

<figure class="textbook-figure">
  <img src="images/02_snowflake_pipeline_iceberg_cortex.svg" alt="Snowflake Ingestion, Dynamic Tables, Iceberg Lakehouse & Cortex AI" />
  <figcaption><strong>[그림 2]</strong> COPY INTO · Snowpipe/Streaming 수집부터 Dynamic Tables 선언적 변환, Snowpark/SPCS, Apache Iceberg 및 Cortex AI 통합 데이터 클라우드 파이프라인</figcaption>
</figure>

---

## 1. 일괄 적재(`COPY INTO`) · Stage 계층 & 반정형 스키마 진화

### 1.1 Internal Stage 3종 vs External Stage 완전 비교

| Stage 유형 | 문법 / 별칭 | 생성/삭제(`DROP`) | 타 역할 `GRANT` 공유 | 최적 활용처 |
| :--- | :--- | :---: | :---: | :--- |
| **User Stage** | `@~` | 불가 (사용자 자동 할당) | **불가** (본인 전용) | 단일 개발자가 개인 ad-hoc 파일을 임시 적재할 때 |
| **Table Stage** | `@%my_table` | 불가 (테이블 생성 시 자동) | **불가** (해당 테이블 전용) | 1개 특정 테이블에만 여러 사용자가 파일을 올려 `COPY INTO` 할 때 |
| **Named Internal Stage** | `@my_stage` | **가능 (`CREATE STAGE`)** | **가능 (RBAC 제어)** | 여러 테이블/팀이 공유하며 `FILE_FORMAT`·암호화를 재사용할 때 |
| **External Stage** | `@s3_ext_stage` (`URL = 's3://...'`) | **가능 (`CREATE STAGE`)** | **가능 (RBAC 제어)** | 고객 S3/GCS/Azure 버킷 직접 적재/언로드 (**`STORAGE INTEGRATION` 필수 권장**) |

### 1.2 `COPY INTO` 모범 사례: 파일 크기 · Load History · 에러 제어

* **최적 파일 크기 (100~250MB 압축 기준)**:
  - 50GB짜리 단일 거대 CSV 파일 1개를 올리면 병렬 처리가 불가능해 극도로 느립니다. 반대로 10KB짜리 소형 파일 100만 개를 올리면 파일 열기/메타데이터 오버헤드가 큽니다. **Gzip/Zstd/Snappy 압축 후 100~250MB 크기로 분할**하면 Virtual Warehouse의 모든 스레드가 100% 병렬 적재합니다.
* **Load History 중복 방지 (64일)**:
  - `COPY INTO`는 Stage 내 이미 적재한 파일의 MD5 체크섬과 경로 메타데이터를 **64일간** 기억해 동일 파일을 실수로 다시 적재하지 않습니다.
  - 예외: 파일 내용이 수정되었거나 `FORCE = TRUE`를 주면 강제 재적재합니다(중복 행 주의!).
* **사전 드라이런 검증 & 오류 제어**:
  - `VALIDATION_MODE = 'RETURN_ERRORS'`: 실제 데이터를 1행도 테이블에 쓰지 않고 파싱 오류만 선별해 확인합니다.
  - `ON_ERROR = 'CONTINUE' | 'SKIP_FILE' | 'SKIP_FILE_5%' | 'ABORT_STATEMENT'(기본값)`: 일부 손상된 레코드 때문에 전체 배치 적재가 롤백되는 사고를 방지합니다.
  - `PURGE = TRUE`: 적재 성공 즉시 Stage의 원본 파일을 자동 삭제해 스테이지 스토리지 비용을 절감합니다.

#### [실전 Lab] Storage Integration + Schema Evolution + JSON `STRIP_OUTER_ARRAY` 적재

```sql
-- 1) IAM Access Key 하드코딩 대신 안전한 Storage Integration 생성 (ACCOUNTADMIN)
CREATE OR REPLACE STORAGE INTEGRATION s3_ml_lake_int
  TYPE = EXTERNAL_STAGE
  STORAGE_PROVIDER = 'S3'
  ENABLED = TRUE
  STORAGE_AWS_ROLE_ARN = 'arn:aws:iam::123456789012:role/snowflake-s3-access'
  STORAGE_ALLOWED_LOCATIONS = ('s3://enterprise-data-lake/raw/');

-- 2) JSON 최상위 배열 [...] 해제: VARIANT 16MB 행 한도 초과 방지!
CREATE OR REPLACE FILE FORMAT json_events_fmt
  TYPE = JSON
  STRIP_OUTER_ARRAY = TRUE;

CREATE OR REPLACE STAGE raw_events_stage
  STORAGE_INTEGRATION = s3_ml_lake_int
  URL = 's3://enterprise-data-lake/raw/events/'
  FILE_FORMAT = json_events_fmt;

-- 3) Parquet 스키마 자동 추론(INFER_SCHEMA) 및 자동 컬럼 진화(Schema Evolution)
CREATE OR REPLACE TABLE prod_dw.raw.user_events
  USING TEMPLATE (
    SELECT ARRAY_AGG(OBJECT_CONSTRUCT(*))
    FROM TABLE(INFER_SCHEMA(LOCATION => '@raw_events_stage/parquet/', FILE_FORMAT => 'parquet_fmt'))
  );

ALTER TABLE prod_dw.raw.user_events SET ENABLE_SCHEMA_EVOLUTION = TRUE;

-- MATCH_BY_COLUMN_NAME으로 Parquet 컬럼 순서가 바뀌거나 신규 컬럼이 추가되어도 자동 적재!
COPY INTO prod_dw.raw.user_events
  FROM @raw_events_stage/parquet/
  FILE_FORMAT = (TYPE = PARQUET)
  MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
  ON_ERROR = 'SKIP_FILE';
```

### 1.3 데이터 언로드(`COPY INTO @stage`) 주의점

* 외부 ML 학습용 S3 등으로 데이터를 내보낼 때는 기본값인 **`SINGLE = FALSE`**(다수 병렬 파일 출력)와 `MAX_FILE_SIZE = 268435456`(256MB)을 유지해야 고속 병렬 언로드가 됩니다.
* `SINGLE = TRUE`는 단일 스레드로 동작해 대용량 시 매우 느리며 **단일 출력 파일 최대 5GB 제한**에 걸려 실패할 수 있습니다.

---

## 2. 연속 수집(Snowpipe · Streaming) & CDC(Streams + Tasks)

### 2.1 `COPY INTO` vs `Snowpipe Auto-Ingest` vs `Snowpipe Streaming`

| 비교 항목 | `COPY INTO` (Task 스케줄링) | `Snowpipe` (Auto-Ingest / REST) | `Snowpipe Streaming` API |
| :--- | :--- | :--- | :--- |
| **전송 단위** | Stage 파일 일괄 배치 | Stage 파일 도착 즉시 (마이크로배치) | **파일 없이 Row(행) 세트 직접 스트리밍** |
| **지연 시간** | 분 ~ 시간 (스케줄 주기) | **수십 초 ~ 1~2분** | **수 초 (Near Real-time, 1~5초)** |
| **컴퓨팅 방식** | 사용자 **Virtual Warehouse** | **Serverless Compute** | **Serverless Compute** |
| **Load History** | **64일** | **14일** | 오프셋 토큰 기반 (Kafka Connector 등) |
| **비용 함정** | 빈 배치 실행 시 60초 최소 빌링 주의 | **파일당 0.06 크레딧 오버헤드** (1KB 초소형 파일 수백만 개 시 과금 폭증!) | 초소형 빈번 이벤트에서도 파일 오버헤드가 없어 **최대 5~10배 저렴** |

> **🎯 실전/시험 함정**: "Kafka에서 초당 수천 건의 JSON 이벤트를 5초 내 지연으로 Snowflake에 적재하려는데, 기존 S3 1KB 파일 + Snowpipe Auto-Ingest 방식은 파일 오버헤드 비용이 너무 높다" → **`Snowpipe Streaming`** (Snowflake Connector for Kafka with Snowpipe Streaming)이 완벽한 정답입니다!

### 2.2 Streams 3대 유형 & 오프셋 소모 규칙 (시험 최빈출)

**Stream**은 테이블(또는 Directory Table/View)의 특정 시점 오프셋 이후 발생한 변경 내역(CDC: `METADATA$ACTION`, `METADATA$ISUPDATE`, `METADATA$ROW_ID`)만 추적합니다.

1. **Standard Stream (기본값)**: `INSERT`, `UPDATE`(Delete+Insert 쌍으로 기록), `DELETE` 모든 변경 추적.
2. **Append-only Stream**: 오직 **`INSERT`만 추적**하고 `UPDATE`/`DELETE`는 무시. 로그/이벤트 적재처럼 삭제·수정이 없거나 무시해도 되는 파이프라인에서 훨씬 가볍고 빠름.
3. **Insert-only Stream**: 오직 **External Table 또는 Iceberg Table**의 신규 파일 추가만 추적할 수 있는 전용 스트림.

#### Stream의 3가지 절대 규칙 (함정 주의!):
1. **소비(Consumption) 규칙**: **`SELECT * FROM my_stream;`만 실행해서는 Stream 오프셋이 절대 전진하지 않습니다!** 오직 커밋된 **DML 트랜잭션(`INSERT INTO ... SELECT FROM my_stream`, `MERGE INTO ... USING my_stream`, `CTAS`)**에 사용되어야만 오프셋이 다음 위치로 이동합니다. (트랜잭션이 `ROLLBACK`되면 오프셋도 원위치!)
2. **단일 소비자(Single Consumer) 규칙**: 한 Stream을 두 개의 독립 Task가 소비하면 먼저 실행된 Task가 오프셋을 소모해 버려 두 번째 Task는 빈 스트림을 보게 됩니다. 여러 타깃 테이블로 분기하려면 **타깃별로 별도 Stream을 2개 생성**해야 합니다!
3. **Stale 방지 규칙**: Stream이 생성된 후 원천 테이블의 `DATA_RETENTION_TIME_IN_DAYS`(기본 1일, 최대 `MAX_DATA_EXTENSION_TIME_IN_DAYS` 14일) 내에 한 번도 소비되지 않으면 메타데이터 보존 기간이 만료되어 **`SYSTEM$STREAM_GET_STALE_AFTER` 이후 `Stale` 상태**로 영구 고장 나므로 `CREATE OR REPLACE STREAM`으로 재생성해야 합니다.

### 2.3 Snowflake Tasks DAG & `SYSTEM$STREAM_HAS_DATA` 0크레딧 가드

```sql
-- 1) Serverless Task (Warehouse 지정 생략) + 0크레딧 스트림 체크 가드!
CREATE OR REPLACE TASK t_merge_orders
  USER_TASK_MANAGED_INITIAL_WAREHOUSE_SIZE = 'XSMALL'
  SCHEDULE = '1 MINUTE'
  WHEN SYSTEM$STREAM_HAS_DATA('raw_orders_stream')  -- 데이터 없으면 Cloud Services만 체크(Warehouse 0원!)
AS
  MERGE INTO core.orders tgt
  USING raw_orders_stream src ON tgt.order_id = src.order_id
  WHEN MATCHED AND src.METADATA$ACTION = 'DELETE' AND src.METADATA$ISUPDATE = FALSE THEN DELETE
  WHEN MATCHED AND src.METADATA$ACTION = 'INSERT' THEN UPDATE SET tgt.status = src.status, tgt.amt = src.amt
  WHEN NOT MATCHED AND src.METADATA$ACTION = 'INSERT' THEN INSERT (order_id, status, amt) VALUES (src.order_id, src.status, src.amt);

-- 2) 후행 Child Task 연결 (AFTER 지정 시 SCHEDULE 생략, 생성 직후 SUSPENDED 상태!)
CREATE OR REPLACE TASK t_agg_daily_sales
  WAREHOUSE = ETL_WH
  AFTER t_merge_orders
AS
  CALL sp_refresh_daily_summary();

-- 주의: Task DAG 재개 시 반드시 Child부터 RESUME 한 뒤 마지막에 Root Task를 RESUME!
ALTER TASK t_agg_daily_sales RESUME;
ALTER TASK t_merge_orders RESUME;
-- 또는 편리한 일괄 재개 명령: SELECT SYSTEM$TASK_DEPENDENTS_ENABLE('t_merge_orders');
```

> **🎯 실전/시험 함정**: `WHEN SYSTEM$STREAM_HAS_DATA('...')` 조건을 빠뜨리면 1분마다 데이터가 없어도 `Task`가 Warehouse를 깨우거나 Serverless 작업을 돌려 매분 최소 빌링이 청구됩니다! 또한 `SYSTEM$STREAM_HAS_DATA`는 드물게 False Positive(스트림은 비었는데 True 반환)를 낼 수는 있어도 **False Negative(데이터가 있는데 False 반환)는 절대 내지 않는** 안전한 가드입니다.

---

## 3. Dynamic Tables · 반정형 `VARIANT` & 프로시저/외부 연동

### 3.1 Dynamic Tables vs Streams + Tasks (선언적 vs 명령형)

전통적인 `Streams + Tasks + MERGE` 방식은 개발자가 수동으로 CDC 오프셋, 에러 복구, DAG 의존성, 초기 적재 vs 증분 적재를 모두 코딩해야 했습니다. **Dynamic Tables**는 **목표 SQL `SELECT` 결과와 목표 최신성 SLA(`TARGET_LAG`)만 선언**하면 Snowflake가 자동으로 업스트림 변경분을 증분(`INCREMENTAL`) 또는 전체(`FULL`) 갱신합니다!

```sql
-- Bronze -> Silver -> Gold 선언적 Medallion 파이프라인
CREATE OR REPLACE DYNAMIC TABLE silver.clean_orders
  TARGET_LAG = '5 minutes'
  WAREHOUSE = TRANSFORM_WH
AS
  SELECT order_id, user_id, amount::NUMBER(12,2) AS amount, event_ts
  FROM raw.orders_json_tbl
  WHERE status IS NOT NULL
  QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY event_ts DESC) = 1;

-- DOWNSTREAM: 하위 Gold 테이블(예: TARGET_LAG = '1 hour')이 필요할 때만 맞춰 자동 갱신!
CREATE OR REPLACE DYNAMIC TABLE gold.hourly_revenue
  TARGET_LAG = '1 hour'
  WAREHOUSE = TRANSFORM_WH
AS
  SELECT DATE_TRUNC('HOUR', event_ts) AS hr, SUM(amount) AS total_rev
  FROM silver.clean_orders
  GROUP BY 1;
-- 만약 silver.clean_orders에 TARGET_LAG = DOWNSTREAM 을 주면 gold가 1시간마다 당길 때만 같이 갱신되어 비용 절감!
```

* **Dynamic Tables vs Materialized Views**:
  - **Materialized View**: 단일 테이블 전용(`JOIN` 불가), 항상 동기적 최신성 보장(비쌈), 쿼리 리라이트 자동 지원.
  - **Dynamic Table**: **다중 테이블 `JOIN`·집계·윈도우 함수(`QUALIFY`) 자유롭게 지원**, `TARGET_LAG` 기반 제어 가능한 지연 및 비용 최적화, 파이프라인 체인(`DOWNSTREAM`) 구성 가능!

### 3.2 반정형 JSON (`VARIANT` · `LATERAL FLATTEN` · 대소문자 규칙)

```sql
-- JSON 예시: {"Customer": {"Name": "Kim", "Orders": [{"id": 101, "total": 50}, {"id": 102, "total": 80}]}}
SELECT
    raw_v:Customer.Name::STRING AS customer_name,  -- ⚠️ VARIANT 키 경로는 대소문자(Case-Sensitive) 엄격 구분!
    f.index AS item_idx,
    f.value:id::NUMBER AS order_id,
    f.value:total::NUMBER(10,2) AS order_total
FROM raw_customer_json,
LATERAL FLATTEN(INPUT => raw_v:Customer.Orders, OUTER => TRUE) f;
-- ⚠️ OUTER => TRUE 없으면 Orders 배열이 비었거나 NULL인 고객 행 전체가 결과에서 사라짐!
```

> **🎯 실전/시험 3대 반정형 함정**:
> 1. `VARIANT` 컬럼 단일 행 최대 크기는 **16MB(압축)**입니다.
> 2. 일반 SQL 컬럼명(`raw_v`)은 대소문자를 구분하지 않지만, **`VARIANT` 내부 JSON 경로(`:Customer.Name`)는 반드시 원본 JSON과 대소문자가 정확히 일치**해야 하며 틀리면 오류 없이 조용히 `NULL`을 반환합니다!
> 3. `FLATTEN` 시 빈 배열/NULL을 가진 부모 행도 보존하려면 반드시 **`OUTER => TRUE`**를 지정하세요.

### 3.3 Stored Procedures (`OWNER` vs `CALLER`) · UDFs · UDTFs & External Access

| 객체 유형 | 호출 방식 | 트랜잭션 / DDL (`CREATE`/`ALTER`) | 보안 실행 컨텍스트 |
| :--- | :--- | :---: | :--- |
| **Stored Procedure** | `CALL my_sp(...)` (독립 문장) | **가능** | 기본 **`EXECUTE AS OWNER`** (소유자 권한으로 실행, 세션 파라미터 제한) vs **`EXECUTE AS CALLER`** (호출자 역할/세션 변수 상속) |
| **UDF (Scalar)** | `SELECT my_udf(col)` | 불가 (순수 계산) | 호출 쿼리 문맥 |
| **UDTF (Tabular)** | `SELECT * FROM TABLE(my_udtf(col))` | 불가 (1행 입력 → 다수 행 테이블 출력) | 호출 쿼리 문맥 |

* **External Network Access Integration**: UDF/프로시저가 외부 REST API(Slack, OpenAI, 결제 API)를 호출하려면 ① `CREATE NETWORK RULE (MODE = EGRESS)`로 허용 도메인 지정 → ② `CREATE SECRET`으로 API 키 암호화 보관 → ③ `CREATE EXTERNAL ACCESS INTEGRATION`으로 연결한 뒤 함수 생성 시 `EXTERNAL_ACCESS_INTEGRATIONS = (...)`에 바인딩합니다.

---

## 4. Snowpark · Container Services(SPCS) & 앱 생태계

### 4.1 Snowpark DataFrame Lazy Evaluation & Pushdown 안티패턴

```python
from snowflake.snowpark.functions import col, sum as s_sum

# 1) Lazy Evaluation: 아래 코드는 아직 DB에서 데이터를 가져오지 않고 논리 SQL AST만 조립!
df = session.table("PROD_DW.SALES.ORDERS")
agg_df = (
    df.filter(col("order_status") == "COMPLETED")
      .group_by("region")
      .agg(s_sum("amount").alias("total_sales"))
)

# 2) Action 호출 시점에 단 1개의 최적화된 SQL로 컴파일되어 Warehouse 내부에서 분산 실행(Pushdown)!
agg_df.write.mode("overwrite").save_as_table("GOLD.REGION_SALES")

# ❌ 최악의 안티패턴: raw_pd = session.table("ORDERS").to_pandas() 후 로컬 Pandas 필터링!
#    -> 수억 건 데이터를 네트워크로 끌어내리다 클라이언트 Python 프로세스 OOM 크래시!
```

* **Anaconda Secure Sandbox & `@vectorized` UDF**:
  - Snowpark Python UDF/SP는 Snowflake 내장 Anaconda 채널의 검증된 라이브러리(`scikit-learn`, `xgboost`, `pandas`)를 외부 인터넷 차단 샌드박스 안에서 안전하게 실행합니다.
  - 수백만 행 추론 시 행별(Row-by-row) Python 함수 호출 대신 **`@vectorized(input=pd.DataFrame)`** 데코레이터를 쓰면 Apache Arrow 배치 단위로 Pandas DataFrame을 넘겨 직렬화 오버헤드를 대폭 줄입니다.

### 4.2 Snowpark Container Services (SPCS) vs Streamlit in Snowflake vs Native Apps

| 플랫폼 기능 | 실행 환경 | 핵심 강점 및 사용 시나리오 | 시험 구분 기준 |
| :--- | :--- | :--- | :--- |
| **Snowpark Container Services (SPCS)** | Snowflake 관리형 OCI Docker + **NVIDIA GPU Compute Pool** | 커스텀 C++/Rust, 풀 LLM 파인튜닝/vLLM 서빙, 상주 마이크로서비스 API를 데이터 이동 없이 실행 | **"Snowpark Python 샌드박스가 못 돌리는 GPU LLM 또는 임의 Docker 컨테이너 실행"** |
| **Streamlit in Snowflake** | Warehouse 내부 Python 앱 호스팅 | 데이터 과학자가 Python만으로 사내 BI/AI 대시보드를 10분 내 배포 (기존 RBAC 자동 승계) | **"사내 사용자용 인터랙티브 데이터/Cortex 앱 신속 구축"** |
| **Snowflake Native App Framework** | 공급자 패키징 → **소비자 계정 내부** 설치·실행 | 공급자의 **SQL/Python/SPCS IP(코드)를 숨긴 채** 외부 고객에게 Marketplace로 유료 배포·과금 | **"코드 지식재산을 보호하면서 타사 Snowflake 계정 안에서 데이터 이동 없이 앱 실행"** |

---

## 5. Domain 3 실전 시험 함정 요약 6선

1. **초당 5,000건 IoT JSON이 들어오는데 S3에 1KB 파일로 잘라 올려 Snowpipe를 돌렸더니 파일 오버헤드 크레딧이 폭증했다** → 파일 기반 Snowpipe(파일당 0.06 크레딧) 대신 행 단위 직접 스트리밍인 **`Snowpipe Streaming`**을 선택하세요!
2. **Task가 매 1분마다 실행되어 `raw_stream`을 읽게 했더니 새 데이터가 전혀 없는 야간에도 크레딧이 계속 소모되었다** → Task 정의에 **`WHEN SYSTEM$STREAM_HAS_DATA('raw_stream')`** 조건을 추가해 빈 스트림 시 Cloud Services에서만 무과금 스킵하도록 막으세요.
3. **한 개발자가 `SELECT * FROM my_stream`으로 데이터를 확인한 뒤 "어! 내가 SELECT해서 스트림 오프셋이 사라진 거 아니야?"라고 걱정한다** → **`SELECT`만으로는 Stream 오프셋이 절대 소비되지 않습니다!** 오직 커밋된 DML(`INSERT`/`MERGE`/`CTAS`)만 오프셋을 전진시킵니다.
4. **동일한 `my_stream`을 두 개의 서로 다른 테이블 적재 Task가 동시에 읽도록 연결했더니 두 번째 테이블에는 항상 0건만 들어간다** → 한 Stream은 단일 소비자가 DML을 실행하면 오프셋이 전진합니다. 타깃이 2개라면 **별도의 Stream 2개**를 만들어야 합니다.
5. **100MB짜리 JSON 배열 파일(`[ {...}, {...} ]`)을 `VARIANT` 컬럼에 `COPY INTO`로 넣으려다 16MB 제한 오류로 실패했다** → File Format에 **`STRIP_OUTER_ARRAY = TRUE`**를 지정해 배열 각 원소를 개별 행으로 분할 적재하세요.
6. **관리자용 프로시저에서 `USE ROLE`이나 세션 변수를 동적으로 변경하려는데 `EXECUTE AS OWNER` 권한 오류로 실패한다** → 프로시저를 **`EXECUTE AS CALLER`**로 생성해야 호출자의 세션 컨텍스트와 역할을 그대로 사용할 수 있습니다.


---

## 6. 심화 실전 Lab: Snowpark Python UDF · External Access & Dynamic Table 모니터링

실무 데이터 파이프라인 운영 시 Python 생태계 연동과 선언적 Dynamic Table의 갱신 비용·지연 모니터링 패턴입니다.

### 6.1 External Network Access Integration + Vectorized Python UDF

```sql
-- 1) 외부 도메인 Egress 허용 Network Rule + API Key Secret
CREATE OR REPLACE NETWORK RULE ext_api_rule
  MODE = EGRESS
  TYPE = HOST_PORT
  VALUE_LIST = ('api.exchange-rates.example.com:443');

CREATE OR REPLACE SECRET ext_api_token
  TYPE = GENERIC_STRING
  SECRET_STRING = 'prod-token-secret-xyz';

CREATE OR REPLACE EXTERNAL ACCESS INTEGRATION ext_api_access_int
  ALLOWED_NETWORK_RULES = (ext_api_rule)
  ALLOWED_AUTHENTICATION_SECRETS = (ext_api_token)
  ENABLED = TRUE;

-- 2) Snowflake 내부에서 외부 API 호출이 가능한 Python UDF 생성
CREATE OR REPLACE FUNCTION get_fx_rate(currency_pair STRING)
RETURNS FLOAT
LANGUAGE PYTHON
RUNTIME_VERSION = '3.11'
PACKAGES = ('requests')
EXTERNAL_ACCESS_INTEGRATIONS = (ext_api_access_int)
SECRETS = ('api_key' = ext_api_token)
HANDLER = 'fetch_rate'
AS
$$
import _snowflake
import requests

def fetch_rate(currency_pair: str) -> float:
    token = _snowflake.get_generic_secret_string('api_key')
    resp = requests.get(
        f"https://api.exchange-rates.example.com/v1/rate/{currency_pair}",
        headers={"Authorization": f"Bearer {token}"},
        timeout=5,
    )
    return float(resp.json()["rate"])
$$;
```

### 6.2 Dynamic Tables 갱신 상태·모드(`INCREMENTAL` vs `FULL`) 검증 SQL

```sql
-- Dynamic Table이 실제로 증분(INCREMENTAL) 갱신 중인지, 지원 불가 SQL 때문에 FULL 리프레시 중인지 감사!
SELECT
    name,
    schema_name,
    target_lag_sec,
    refresh_mode,        -- AUTO로 두었을 때 실제 선택된 모드
    refresh_mode_reason, -- FULL로 떨어진 경우 구체적 SQL 원인 표시!
    scheduling_state
FROM TABLE(INFORMATION_SCHEMA.DYNAMIC_TABLES())
ORDER BY name;
```

* **실무 핵심**: `DYNAMIC_TABLES()` 정보 스키마 뷰에서 `refresh_mode = 'FULL'`로 찍혀 있다면, 쿼리 내부에 증분 미지원 연산(예: 일부 비결정 함수, 지원 제한 Outer Join/Window 패턴)이 들어가 **매 `TARGET_LAG`마다 전체 테이블을 다시 계산**하고 있다는 뜻입니다. `refresh_mode_reason`을 확인해 SQL을 리팩토링하면 크레딧을 90% 이상 절약할 수 있습니다.
