# Domain 3: Lakeflow 파이프라인, Jobs 및 DABs CI/CD (25%)

> **Lakeflow Spark Declarative Pipelines(구 DLT)** 를 활용한 선언적 ETL 구축, 데이터 품질 게이트(Expectations), AUTO CDC(SCD Type 1/2), 그리고 **Lakeflow Jobs** 및 **DABs(Declarative Automation Bundles)** 기반 프로덕션 배포를 다룹니다.

---

## 1. Lakeflow Spark Declarative Pipelines (구 DLT) 핵심 객체

선언적 파이프라인에서는 "어떻게(How)" 스케줄링하고 체크포인트를 관리할지가 아니라, **"무엇을(What)"** 만들지만 정의하면 엔진이 DAG 의존성, 재시도, 증분 처리를 자동 관리합니다.

| 객체 유형 | SQL / Python 정의 | 처리 방식 및 특징 | 적합한 계층 |
| :--- | :--- | :--- | :---: |
| **Streaming Table (ST)** | `CREATE OR REFRESH STREAMING TABLE` / `@dp.table` (with `spark.readStream`) | **Append-Only** 원천 데이터를 **Exactly-Once** 로 증분 1회만 처리 | **Bronze / Silver** |
| **Materialized View (MV)** | `CREATE OR REFRESH MATERIALIZED VIEW` / `@dp.table` (with `spark.read`) | 배치/집계/조인 결과를 사전 계산해 저장. **Triggered/Continuous 시 변경분만 자동 증분 갱신(Enzyme 엔진)** | **Silver / Gold** |
| **Temporary View** | `CREATE TEMPORARY VIEW` / `@dp.view` | 카탈로그에 물리 테이블로 게시되지 않는 파이프라인 내부 중간 논리 뷰 | 중간 변환 |

```sql
-- Lakeflow Spark Declarative Pipelines (SQL) 실전 예시: Bronze ST + Silver Expectations + Gold MV
CREATE OR REFRESH STREAMING TABLE bronze_orders
AS SELECT *, current_timestamp() AS _ingested_at
FROM STREAM read_files('/Volumes/prod/raw/orders/', format => 'json');

CREATE OR REFRESH STREAMING TABLE silver_orders (
  CONSTRAINT valid_order_id EXPECT (order_id IS NOT NULL) ON VIOLATION FAIL UPDATE,
  CONSTRAINT positive_amount EXPECT (amount > 0) ON VIOLATION DROP ROW,
  CONSTRAINT valid_region EXPECT (region IN ('NA', 'EU', 'APAC')) -- 기본값: WARN (통과+기록)
)
AS SELECT order_id, customer_id, CAST(amount AS DECIMAL(12,2)) AS amount, region
FROM STREAM(bronze_orders);

CREATE OR REFRESH MATERIALIZED VIEW gold_daily_sales
AS SELECT region, count(*) AS order_cnt, sum(amount) AS total_sales
FROM silver_orders
GROUP BY region;
```

---

## 2. 데이터 품질 관리: Expectations 3단계

| Python 데코레이터 | SQL `ON VIOLATION` | 위반 레코드 처리 방식 | 파이프라인 상태 |
| :--- | :--- | :--- | :--- |
| **`@dp.expect("name", "cond")`** | *(생략 — 기본값)* | 위반 행도 **테이블에 그대로 적재**, 이벤트 로그에 위반 건수만 기록(Warn) | 계속 실행 |
| **`@dp.expect_or_drop("name", "cond")`** | **`ON VIOLATION DROP ROW`** | 위반 행만 **폐기(Drop)** 하고 정상 행만 적재 | 계속 실행 |
| **`@dp.expect_or_fail("name", "cond")`** | **`ON VIOLATION FAIL UPDATE`** | 위반 행 1건이라도 발견 시 **파이프라인 즉시 중단 및 롤백** | **실패(Fail)** |

> **🎯 실전/시험 함정**: `expect_or_drop` 으로 폐기된 레코드는 기본적으로 테이블에 들어가지 않고 메트릭 카운트만 남습니다. 만약 **폐기된 불량 레코드 자체를 격리(Quarantine) 테이블에 저장**하려면 Expectations가 아니라 두 개의 분기 테이블(`WHERE valid` vs `WHERE NOT valid`)로 라우팅해야 합니다.

---

## 3. AUTO CDC (`APPLY CHANGES INTO`) & SCD Type 1 vs Type 2

원천 DB(Debezium, Kafka 등)에서 들어오는 `INSERT / UPDATE / DELETE` 변경 이벤트를 Silver 테이블에 반영할 때 사용합니다.

| 구분 | **SCD Type 1** (최신 상태 덮어쓰기) | **SCD Type 2** (전체 변경 이력 보존) |
| :--- | :--- | :--- |
| **동작 방식** | 동일 `KEYS`의 기존 행을 최신 값으로 **덮어쓰기(Overwrite)** | 기존 행을 만료 처리하고 **새 행을 추가(Insert)** |
| **자동 생성 컬럼** | 없음 | **`__START_AT`**, **`__END_AT`** (현재 활성 행은 `__END_AT IS NULL`) |
| **순서 보장 컬럼** | `SEQUENCE BY <timestamp_or_version>` 필수 (늦게 도착한 구버전 이벤트 무시) | 동일 |

```sql
-- Lakeflow Declarative Pipelines AUTO CDC (SCD Type 2) SQL 예시
CREATE OR REFRESH STREAMING TABLE silver_customers_scd2;

CREATE FLOW customers_cdc_flow AS
AUTO CDC INTO silver_customers_scd2
FROM STREAM(bronze_customers_cdc)
KEYS (customer_id)
APPLY AS DELETE WHEN op = 'DELETE'
SEQUENCE BY updated_at
COLUMNS * EXCEPT (op, updated_at)
STORED AS SCD TYPE 2;
```

---

## 4. Lakeflow Jobs (구 Workflows) & DABs CI/CD

### Lakeflow Jobs 비용 및 클러스터 전략

- **Job Compute vs All-Purpose Compute**: 프로덕션 스케줄 작업은 반드시 **Job Compute** 를 사용해야 합니다(All-Purpose 대비 DBU 단가가 대폭 저렴하며 작업 종료 시 자동 반납). 또는 **Serverless Compute** 를 사용하면 클러스터 기동 대기 시간 없이 즉시 실행되고 사용한 만큼만 과금됩니다.
- **Task 의존성 & Repair and Rerun**: 멀티 태스크 DAG에서 3번 태스크가 실패하면, 성공한 1·2번 태스크를 다시 돌리지 않고 **Repair Run** 으로 실패한 태스크부터만 재실행해 비용과 시간을 절약합니다.

### Declarative Automation Bundles (DABs — `databricks.yml`)

```yaml
bundle:
  name: retail_etl_pipeline

include:
  - resources/*.yml

targets:
  dev:
    mode: development   # 리소스 이름에 [dev user] 접두사 자동 부여, 스케줄 일시중지
    workspace:
      host: https://adb-dev.azuredatabricks.net
  prod:
    mode: production    # 서비스 프린시펄(Service Principal) 권한으로 엄격 배포
    workspace:
      host: https://adb-prod.azuredatabricks.net
```

```bash
# DABs 표준 CI/CD 배포 CLI 3단계
databricks bundle validate -t prod   # 문법 및 리소스 스키마 검증
databricks bundle deploy -t prod     # 워크스페이스에 Jobs/Pipelines 배포
databricks bundle run etl_job -t prod
```
