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


---

## 5. 실전 Databricks DLT (Delta Live Tables) & Medallion Architecture 심화 Lab

```python
import dlt
from pyspark.sql.functions import col, current_timestamp

# 1. Bronze: 원본 JSON 스트리밍 무손실 적재 (Auto Loader)
@dlt.table(comment="Raw clickstream events")
def bronze_clicks():
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "json")
        .load("/mnt/landing/clicks/")
    )

# 2. Silver: DLT Expectations로 데이터 품질 검증 및 정제 (위반 레코드는 드롭/격리)
@dlt.table(comment="Cleaned and validated clickstream")
@dlt.expect_or_drop("valid_user_id", "user_id IS NOT NULL")
@dlt.expect_or_fail("valid_timestamp", "event_ts >= '2025-01-01'")
def silver_clicks():
    return (
        dlt.read_stream("bronze_clicks")
        .dropDuplicates(["event_id"])
        .withColumn("processed_at", current_timestamp())
    )

# 3. Gold: 비즈니스 집계 Materialized View
@dlt.table(comment="Daily active users by country")
def gold_dau_summary():
    return dlt.read("silver_clicks").groupBy("country", "event_date").count()
```

### Databricks 컴퓨트 & 최적화 핵심 함정 총정리
- **All-Purpose Cluster vs Job Cluster**: 개발·노트북 탐색용 `All-Purpose`는 비용이 약 2배 비싸므로, 프로덕션 스케줄 파이프라인(Workflows)은 반드시 실행 시 생성·종료되는 **`Job Cluster`**(또는 Serverless Workflows)를 사용해야 합니다!
- **`VACUUM` 기본 7일(168시간) 규칙**: `RETAIN 0 HOURS`를 강제 실행하면 진행 중인 리더(Reader) 쿼리가 참조하는 Parquet 파일이 삭제되어 테이블이 손상되고 **Time Travel이 불가능**해집니다.
- **Broadcast Hash Join**: 큰 테이블과 작은 차원 테이블(<10MB, `spark.sql.autoBroadcastJoinThreshold`) 조인 시 셔플(Shuffle) 없이 작은 테이블을 모든 Executor에 복제해 성능을 10배 이상 높입니다.

---

## 6. Lakeflow 파이프라인 실행 모드, Enzyme 엔진 & Quarantine 설계 패턴

### 6.1 Triggered vs Continuous 파이프라인 및 Enzyme 증분 엔진

| 비교 항목 | **Triggered Mode** *(기본/권장)* | **Continuous Mode** |
| :--- | :--- | :--- |
| **동작 방식** | 파이프라인 시작 → 가용 데이터 증분 처리 완료 후 **클러스터 자동 종료** | 클러스터가 24/7 상시 실행되며 초저지연(수 초)으로 이벤트 연속 처리 |
| **비용 효율** | **매우 높음** (배치/준실시간 주기 예: 15분~1시간 간격에 최적) | 상시 컴퓨트 과금 발생 (실시간 대시보드/초저지연 알림 전용) |
| **Enzyme Engine** | Materialized View의 복잡한 `GROUP BY` / `JOIN` / `Window` 변경 시 **전체 재계산 대신 변경된 파티션·행만 증분 계산(Incremental Refresh)** | 동일 (단, 지원 불가 연산 시 자동 Full Recomputation 폴백) |

### 6.2 Quarantine(격리) 패턴과 Event Log 품질 모니터링 Lab

시험에서 자주 나오는 고난도 시나리오: *"Expectation `DROP ROW` 는 잘못된 행을 폐기만 할 뿐 감사/재처리를 위해 따로 저장하지 못한다. 불량 레코드를 별도 `silver_orders_quarantine` 테이블로 분리하려면 어떻게 해야 하는가?"*

```python
from pyspark import pipelines as dp
from pyspark.sql.functions import col, expr

@dp.view(comment="품질 플래그를 부착한 중간 논리 뷰")
def orders_validated_view():
    return (
        spark.readStream.table("bronze_orders")
        .withColumn("is_valid", expr("order_id IS NOT NULL AND amount > 0"))
    )

@dp.table(comment="정상 데이터만 적재되는 Silver 테이블")
def silver_orders():
    return dp.read_stream("orders_validated_view").filter("is_valid = true").drop("is_valid")

@dp.table(comment="품질 기준 미달 데이터 격리(Quarantine) 테이블")
def silver_orders_quarantine():
    return dp.read_stream("orders_validated_view").filter("is_valid = false")
```

```sql
-- Lakeflow Pipeline Event Log에서 Expectation 통과/위반 건수 및 데이터 계보 감사 쿼리
SELECT
  timestamp,
  details:flow_progress.metrics.num_output_rows AS output_rows,
  exp.name AS expectation_name,
  exp.passed_records,
  exp.failed_records
FROM event_log('01ef8a9b-xxxx-xxxx-xxxx-xxxxxxxxxxxx'),
LATERAL VIEW explode(
  from_json(details:flow_progress.data_quality.expectations,
            'array<struct<name:string, passed_records:long, failed_records:long>>')
) AS exp
WHERE event_type = 'flow_progress'
ORDER BY timestamp DESC;
```

---

## 7. Lakeflow Jobs (Workflows) 고급 오케스트레이션 패턴

### 7.1 `For Each` 태스크 · 조건 분기(`If/else`) · Task Values(`dbutils.jobs.taskValues`)

1. **Task Values (`set` / `get`)**: 선행 Notebook/Python 태스크가 계산한 동적 값(예: 처리된 레코드 수, 파티션 리스트)을 후속 태스크로 전달할 때 사용합니다.
   ```python
   # Task A (Extract): 후속 태스크에 값 전달
   dbutils.jobs.taskValues.set(key="row_count", value=12500)
   dbutils.jobs.taskValues.set(key="regions", value=["KR", "JP", "US"])

   # Task B (Evaluate / If-else): 동적 값 조회 (Job 파라미터 {{tasks.extract.values.row_count}} 로도 참조 가능)
   count = dbutils.jobs.taskValues.get(taskKey="extract", key="row_count", default=0)
   ```
2. **`If/else condition` 태스크**: `{{tasks.extract.values.row_count}} > 0` 조건을 만족할 때만 무거운 ML 학습 태스크를 실행하고, 0건이면 Slack 알림만 보내 비용을 절감합니다.
3. **`For each` 태스크**: `{{tasks.extract.values.regions}}` JSON 배열을 순회하며 지역별 ETL 태스크를 병렬(`concurrency: 3`)로 동적 팬아웃(Fan-out) 실행합니다.
4. **Job Parameters (`{{job.parameters.*}}`) & Run-If Dependencies**: `All succeeded`(기본), `At least one succeeded`, `None failed`, `All done`(성공/실패 무관 정리 태스크) 옵션으로 세밀한 DAG 에러 핸들링을 구성합니다.

### 7.2 Cluster Policies · Instance Pools · Spot Instances 비용 최적화

| 컴퓨트 전략 | 동작 및 효과 | 시험 / 실무 적용 기준 |
| :--- | :--- | :--- |
| **Serverless Compute (Jobs/Pipelines)** | VM 프로비저닝 대기 없이 **수 초 내 기동**, 자동 스케일링·패치·Photon 기본 내장 | 간헐적·스파이크성 Job, 빠른 SLA가 필요한 파이프라인 최우선 선택 |
| **Job Compute + Spot Instances** | **Driver는 반드시 On-Demand** 로 보호하고, **Worker 노드만 Spot/Preemptible** (Fallback to On-Demand 옵션 켜기) | 대용량 Spark 배치 처리 시 클라우드 VM 비용 **50~70% 절감** (Driver에 Spot 쓰면 전체 Job 실패하므로 절대 금지!) |
| **Instance Pools** | 유휴 VM을 클러스터 풀에 미리 대기시켜 클러스터 부팅 시간을 5분 → 30초로 단축(유휴 시 클라우드 VM 비용만 발생, DBU 과금 없음) | 짧은 주기로 자주 도는 다수의 Legacy Job Compute |
| **Cluster Policies** | 관리자가 클러스터 생성 시 허용 DBU 상한, Photon 강제, **Auto-Termination(예: 15~30분)** 을 강제 제한 | 개발자 All-Purpose 클러스터 방치로 인한 요금 폭탄 예방 |

---

## 8. Databricks Asset Bundles (DABs) & GitHub Actions 풀 CI/CD 파이프라인 Lab

### 8.1 DABs `resources/` 모듈화 & GitHub Actions 연동 YAML

```yaml
# resources/etl_job.yml (DABs 리소스 정의 — Service Principal + Job Compute + Serverless)
resources:
  jobs:
    daily_sales_etl:
      name: "[${bundle.target}] Daily Sales Medallion ETL"
      run_as:
        service_principal_name: ${var.prod_sp_id}
      schedule:
        quartz_cron_expression: "0 0 2 * * ?"
        timezone_id: "Asia/Seoul"
        pause_status: ${var.schedule_pause_status}
      tasks:
        - task_key: refresh_lakeflow_pipeline
          pipeline_task:
            pipeline_id: ${resources.pipelines.sales_dlt.id}
        - task_key: run_quality_audit
          depends_on:
            - task_key: refresh_lakeflow_pipeline
          sql_task:
            file:
              path: ../src/sql/audit_sales.sql
            warehouse_id: ${var.sql_warehouse_id}
```

```yaml
# .github/workflows/deploy-dab.yml (OIDC 또는 Service Principal OAuth 기반 무중단 배포)
name: Deploy Databricks Asset Bundle
on:
  push:
    branches: [main]
jobs:
  deploy-prod:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
      - uses: databricks/setup-cli@v0.238.0
      - env:
          DATABRICKS_HOST: https://dbc-prod.cloud.databricks.com
          DATABRICKS_CLIENT_ID: ${{ vars.DBX_SP_CLIENT_ID }}
          DATABRICKS_CLIENT_SECRET: ${{ secrets.DBX_SP_CLIENT_SECRET }}
        run: |
          databricks bundle validate -t prod
          databricks bundle deploy -t prod
```

---

## 9. 파이프라인 트러블슈팅 & Domain 3 시험 함정 총정리

1. **`@dp.table` 에서 `read` vs `read_stream` 혼용 함정**:
   - 원천 테이블이 `INSERT` 만 일어나는 로그라면 `dp.read_stream()` (Streaming Table)을 써야 각 레코드를 정확히 한 번만 증분 처리합니다.
   - 만약 원천 테이블에 **`UPDATE` 나 `DELETE` (또는 `OVERWRITE`)** 가 발생한다면, `read_stream()` 은 기본적으로 Append-Only만 허용하므로 실패(`skipChangeCommits` 없이는 오류!)합니다. 이 경우 **Materialized View (`dp.read()` / `CREATE MATERIALIZED VIEW`)** 또는 **AUTO CDC** 를 선택해야 합니다!
2. **Continuous Pipeline에서의 `Repair Run` vs Job Retry**:
   - Lakeflow Jobs에서 5단계 중 4번째 태스크가 네트워크 타임아웃으로 실패했을 때, 전체 Job을 `Run now` 로 새로 시작하면 1~3번 태스크 비용이 이중 청구됩니다. 반드시 **`Repair run`** 을 눌러 실패한 4번과 그 하위 5번 태스크만 재실행하세요.
3. **DABs `mode: development` vs `mode: production`**:
   - `dev` 모드에서는 모든 Job/Pipeline 이름 앞에 `[dev <username>]` 접두사가 자동으로 붙고, 스케줄(`pause_status`)이 자동으로 일시 정지(PAUSED)되며, 개발자가 워크스페이스에서 직접 수정·디버깅이 허용됩니다.
   - `prod` 모드에서는 배포 시 워크스페이스 내 수동 변경을 덮어쓰고(Lock), `run_as` 로 개인 계정이 아닌 **Service Principal** 지정을 강제(미지정 시 검증 경고/정책 차단)합니다.
4. **Git Folders(구 Repos) vs Workspace Files**:
   - 프로덕션 Job의 태스크 소스 경로를 개발자 개인 Workspace 홈(`/Users/hong/etl.py`)으로 두면 퇴사·수정 시 장애가 납니다. DABs로 배포된 `.bundle/...` 경로 또는 **Git Provider(Remote Git Repo의 특정 `main` 브랜치/태그)** 를 직접 참조하도록 설정해야 합니다.

---

## 10. Lakeflow + dbt 통합, Unity Catalog 카탈로그 타겟팅 & CI 테스트 자동화

### 10.1 Lakeflow 파이프라인 Publish Mode (Legacy HMS vs Unity Catalog Direct Publishing)

- **Unity Catalog Target (`catalog` + `schema` 지정)**: Lakeflow Declarative Pipelines 생성 시 대상 카탈로그와 스키마를 지정하면 생성되는 모든 Streaming Table과 Materialized View가 자동으로 Unity Catalog에 등록되어 계보(Lineage), ABAC, System Tables 추적이 즉시 활성화됩니다.
- **Direct Publishing Mode (신규 표준)**: 단일 파이프라인 내부에서 다른 카탈로그/스키마(`bronze.raw_orders`, `silver.clean_orders`, `gold.daily_kpi`)로 테이블을 직접 지정하여 게시할 수 있어, 계층별로 파이프라인을 쪼개지 않고도 통합 관리가 가능합니다.
- **Full Refresh vs Selective Refresh**: 파이프라인 로직을 크게 수정해 과거 데이터를 처음부터 다시 계산해야 할 때는 UI/CLI에서 `Full Refresh All`(또는 특정 테이블만 `Full Refresh Selected`)을 실행합니다. 단, 원천 Kafka/보존 기간이 지난 스트리밍 테이블을 Full Refresh 하면 만료된 데이터는 유실될 수 있으므로 주의해야 합니다.

### 10.2 Databricks Connect + `pytest` + DABs 단위 테스트 패턴

```python
# tests/test_transforms.py: 로컬 IDE에서 Databricks Connect로 Serverless/클러스터 원격 검증
import pytest
from databricks.connect import DatabricksSession
from pyspark.sql.functions import col

@pytest.fixture(scope="session")
def spark():
    return DatabricksSession.builder.serverless(True).getOrCreate()

def test_silver_order_filter(spark):
    sample = spark.createDataFrame([(1, 100.0), (2, -5.0), (None, 50.0)], ["order_id", "amount"])
    cleaned = sample.filter(col("order_id").isNotNull() & (col("amount") > 0))
    assert cleaned.count() == 1
    assert cleaned.first()["order_id"] == 1
```

- **CI/CD 모범 흐름**: ① PR 시 로컬/CI에서 `pytest` (Databricks Connect Serverless) + `databricks bundle validate -t dev` 실행 → ② `main` 머지 시 `databricks bundle deploy -t prod` 로 Service Principal 권한으로 배포 및 실행.

### 10.3 Lakeflow Jobs 알림 · 동시성(`max_concurrent_runs`) & 타임아웃 거버넌스

1. **`max_concurrent_runs` (기본값 `1`)**: 주기적으로 15분마다 실행되는 배치 Job에서 특정 회차가 데이터 폭증으로 20분째 돌고 있을 때, 다음 스케줄 실행이 겹쳐 동일 테이블에 동시 쓰기 충돌을 일으키지 않도록 기본값 `1` 을 유지(또는 대기열 큐잉 `queue: enabled: true`)하는 것이 표준입니다.
2. **예상 실행 시간 임계치 & Health Rules**: 모든 프로덕션 Job에는 `timeout_seconds` (예: 3600초)와 `health.rules` (`RUN_DURATION_SECONDS`) 를 설정해, 무한 루프나 외부 API 행으로 클러스터가 24시간 동안 과금되는 사고를 방지하고 Slack/PagerDuty/Webhook으로 즉시 경보를 전송합니다.
3. **dbt Core / SQL Warehouse 태스크 통합**: Lakeflow Jobs는 Python/Notebook/Pipeline 태스크 외에 **`dbt` 태스크**(`dbt run`, `dbt test`)와 **`SQL` 태스크**(SQL Warehouse에서 `.sql` 쿼리 및 알림 실행)를 단일 DAG 안에 결합해 end-to-end 오케스트레이션을 제공합니다.
4. **DABs 변수 오버라이드(`--var`)**: `databricks bundle deploy -t prod --var="git_sha=$GITHUB_SHA"` 처럼 CI 실행 시점의 동적 메타데이터를 번들 변수로 주입해 감사 추적성을 확보할 수 있습니다.
