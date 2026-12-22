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

---

## 11. Lakeflow Spark Declarative Pipelines (DLT/SDP) 내부 시맨틱 & AUTO CDC 심화

### 11.1 Streaming Table vs Materialized View vs Temporary View 증분 규칙 매트릭스

Lakeflow Declarative Pipelines 설계 시 어떤 객체를 선택하느냐에 따라 증분 처리 가능 여부, 스토리지 비용, 다운스트림 재계산 방식이 완전히 달라집니다.

| 파이프라인 객체 | 물리 저장 여부 | 원천 변경(`UPDATE`/`DELETE`) 지원 | 핵심 동작 및 증분 규칙 |
| :--- | :--- | :--- | :--- |
| **Streaming Table** (`@dp.table` + `read_stream` / `CREATE STREAMING TABLE`) | **Delta 테이블로 물리 저장** | 기본 불가 (Append-Only 원천 전용, 변경 시 `skipChangeCommits` 또는 `AUTO CDC` 필요) | 체크포인트를 유지하며 **신규 도착 행만 정확히 1회(Exactly-Once)** 처리. 원천 파일이 삭제되어도 이미 적재된 테이블 데이터는 보존됨 |
| **Materialized View** (`@dp.table` + `read` / `CREATE MATERIALIZED VIEW`) | **Delta 테이블로 물리 저장** | **완벽 지원** (원천 테이블의 `UPDATE`/`DELETE`/`MERGE` 반영) | Enzyme 엔진이 쿼리(`JOIN`, `GROUP BY`, `WINDOW`)를 분석해 **변경된 파티션/행만 증분 갱신**하거나, 비결정적 함수 포함 시 Full Refresh 수행 |
| **Temporary View** (`@dp.view` / `CREATE TEMPORARY LIVE VIEW`) | **물리 저장 안 함** (파이프라인 내 논리 뷰) | 원천 따라감 (스트림/배치 모두 가능) | 중간 변환 단계를 디스크에 쓰지 않아 스토리지 비용과 I/O를 절감. 단, 파이프라인 외부 SQL이나 카탈로그에서는 직접 조회 불가 |

> [!IMPORTANT]
> **Enzyme 증분 갱신 실패(Full Recompute 폴백) 유발 요인**: Materialized View 쿼리 내부에 `CURRENT_TIMESTAMP()`, `CURRENT_DATE()`, `RAND()`, `UUID()` 같은 **비결정적(Non-deterministic) 함수**를 사용하면, Enzyme 엔진이 변경분만 계산할 수 없어 매 파이프라인 실행마다 전체 테이블을 재계산하게 됩니다.

### 11.2 `dp.read_stream` (`dlt.read_stream`) vs `spark.readStream` vs `dp.read` (`dlt.read`) 구분

파이프라인 코드(`pyspark.pipelines` as `dp` 또는 레거시 `dlt`) 내에서 데이터를 읽을 때 사용하는 3가지 함수의 정확한 차이를 구분해야 합니다.

1. **`dp.read_stream("bronze_orders")` / `STREAM(bronze_orders)` (SQL)**:
   - **동일 파이프라인 내부에 정의된** 업스트림 Streaming Table을 스트리밍으로 읽으며, Lakeflow **DAG 의존성 그래프(Lineage)에 자동 연결**됩니다.
   - 만약 외부 Unity Catalog 테이블(파이프라인 밖에서 만들어진 테이블)을 읽으려면 **`spark.readStream.table("prod.external.raw_events")`** (또는 SQL `STREAM(prod.external.raw_events)`)를 사용합니다.
2. **`dp.read("silver_dim_users")` / `LIVE.silver_dim_users` (또는 Direct UC 테이블명)**:
   - 파이프라인 내부 테이블을 **배치/스냅샷(Static 또는 MV 입력)** 으로 읽습니다. Stream-Static 조인에서 스트림 측에는 `dp.read_stream("fact_stream")`, 정적 차원 테이블 측에는 `dp.read("dim_users")` 를 결합하면 최신 차원 스냅샷을 참조하면서 DAG 실행 순서(차원 테이블 완료 후 Fact 조인)가 자동으로 보장됩니다.
3. **레거시 `LIVE.` 접두사 vs Unity Catalog Direct Publishing**:
   - 구형 Hive Metastore 기반 DLT에서는 같은 파이프라인 내 테이블을 참조할 때 `SELECT * FROM LIVE.bronze_orders` 처럼 `LIVE.` 스키마를 명시했으나, 최신 Unity Catalog **Direct Publishing Mode** 에서는 `LIVE.` 없이 **`SELECT * FROM STREAM(bronze_orders)`** 또는 풀 네임스페이스(`prod.bronze.orders`)로 직접 참조하는 것이 표준입니다.

### 11.3 `AUTO CDC` (`APPLY CHANGES INTO`) 고급 옵션: 타이브레이킹 · 삭제 처리 · SCD Type 2 이력

실무 CDC(Change Data Capture) 스트림에는 동일한 키(`customer_id`)에 대해 같은 타임스탬프를 가진 여러 변경 이벤트가 동시에 도착하거나, 삭제(`DELETE`) 및 데이터 보정(`TRUNCATE`) 이벤트가 섞여 들어옵니다.

```sql
-- [SQL] Lakeflow Declarative Pipelines: AUTO CDC (구 APPLY CHANGES) SCD Type 2 고급 패턴
CREATE OR REFRESH STREAMING TABLE prod.silver.customers_scd2;

CREATE FLOW customers_cdc_flow AS
AUTO CDC INTO prod.silver.customers_scd2
FROM STREAM(prod.bronze.customers_cdc_raw)
KEYS (customer_id)
-- 1. 삭제 조건 지정: 이 조건이 TRUE인 행은 타겟에서 논리 삭제(SCD 2에서는 __END_AT 마감)
APPLY AS DELETE WHEN op_type = 'D'
-- 2. 타이브레이킹(Tie-breaking): 동일 타임스탬프 충돌 시 복합 STRUCT로 LSN/시퀀스 번호까지 비교해 순서 결정!
SEQUENCE BY STRUCT(updated_at, lsn_seq)
-- 3. 파이프라인 메타데이터 컬럼 제외 (op_type, _rescued_data 등은 타겟 컬럼에서 배제)
COLUMNS * EXCEPT (op_type, lsn_seq, _rescued_data)
STORED AS SCD TYPE 2
-- 4. 선택적 이력 추적: email 이나 tier 가 바뀔 때만 새 버전 행 생성, last_login_ip 변경 시엔 현재 행만 제자리 업데이트!
TRACK HISTORY ON (email, membership_tier);
```

```python
# [Python] pyspark.pipelines (dp) 동일 로직 구현 (구 dlt.apply_changes 대응)
from pyspark import pipelines as dp
from pyspark.sql.functions import col, expr, struct

dp.create_streaming_table("prod.silver.customers_scd2")

dp.create_auto_cdc_flow(
    target="prod.silver.customers_scd2",
    source="prod.bronze.customers_cdc_raw",
    keys=["customer_id"],
    sequence_by=struct(col("updated_at"), col("lsn_seq")),
    apply_as_deletes=expr("op_type = 'D'"),
    except_column_list=["op_type", "lsn_seq", "_rescued_data"],
    stored_as_scd_type=2,
    track_history_column_list=["email", "membership_tier"]
)
```

> [!TIP]
> **SCD Type 2 시험 핵심 포인트**: `STORED AS SCD TYPE 2` 로 생성된 테이블에는 시스템이 **`__START_AT`** 과 **`__END_AT`** 두 개의 컬럼을 자동 생성합니다. 현재 시점의 유효한 최신 스냅샷만 조회하려면 항상 **`WHERE __END_AT IS NULL`** 조건을 걸어야 하며, 특정 과거 시점(`2026-05-01`)의 상태를 재현하려면 `WHERE '2026-05-01' >= __START_AT AND ('2026-05-01' < __END_AT OR __END_AT IS NULL)` 로 조회합니다.

---

## 12. Lakeflow Jobs 고급 제어 흐름 · 트리거 · Task Values 엔지니어링

### 12.1 동적 제어 흐름: `For Each` · `If/else` 조건 분기 · `Run Job` 모듈화

복잡한 엔터프라이즈 DAG는 단일 선형 구조가 아니라 데이터 상태에 따라 동적으로 분기하거나 공통 서브 잡(Sub-job)을 호출해야 합니다.

1. **`If/else condition` 태스크**:
   - 선행 태스크가 `taskValues` 로 넘긴 건수(`{{tasks.check_data.values.row_count}} > 0`)나 Job 파라미터(`{{job.parameters.env}} == 'prod'`)를 평가해 `True` 경로(Gold 집계 및 알림) 또는 `False` 경로(조기 종료 또는 경고 Slack 발송)로 분기합니다.
2. **`For Each` 태스크**:
   - 입력 배열(예: `["region_kr", "region_us", "region_jp"]` 또는 선행 태스크 출력 `{{tasks.get_tenants.values.tenant_list}}`)을 순회하며 내부의 단일 태스크(Notebook/SQL/Python)를 동적으로 실행합니다.
   - **`concurrency` 옵션**을 지정해 최대 몇 개의 반복 태스크를 병렬 실행할지 제어할 수 있습니다(예: `concurrency: 5` 설정 시 20개 지역을 5개씩 병렬 처리해 클러스터/API 과부하 방지). 내부 태스크에서는 **`{{input}}`** 참조 문법으로 현재 요소 값을 받습니다.
3. **`Run Job` 태스크 (모듈화 & 재사용)**:
   - 여러 워크플로우에서 공통으로 쓰는 "데이터 품질 검증 Job"이나 "PII 마스킹 Job"을 별도 Job으로 분리해 두고, 상위 마스터 Job에서 **`Run Job` 태스크**로 호출해 마이크로서비스처럼 DAG를 모듈화합니다.

### 12.2 이벤트 기반 트리거: `File Arrival` vs `Table Update` vs `Continuous`

시간 기반 Cron 스케줄(`0 2 * * *`)은 원천 파일이 늦게 도착하면 빈 배치가 돌고, 일찍 도착해도 다음 날까지 대기하는 낭비가 발생합니다. Lakeflow Jobs는 3가지 비시간(Event-driven) 트리거를 지원합니다.

| 트리거 유형 | 감시 대상 | 핵심 설정 옵션 및 주의사항 |
| :--- | :--- | :--- |
| **`File Arrival` Trigger** | Unity Catalog **External Location** 또는 **Volume** 경로 | `url` 에 감시 경로 지정. **`min_time_between_triggers_seconds`** (쿨다운, 최소 대기 간격)와 **`wait_after_last_change_seconds`** (여러 파일이 한꺼번에 올라올 때 마지막 파일 도착 후 대기해 묶어 실행)로 불필요한 폭주 방지 |
| **`Table Update` Trigger** | Unity Catalog 내 **1개 이상의 Delta 테이블** 커밋 | 업스트림 테이블(`prod.silver.orders`, `prod.silver.payments`)에 새 커밋이 발생하면 다운스트림 Gold Job을 즉시 자동 기동! `condition: ALL_UPDATED` (모두 갱신 시) vs `ANY_UPDATED` (하나라도 갱신 시) 선택 가능 |
| **`Continuous` Trigger** | 상시 실행 스트리밍 Job | 1개의 Run이 종료되면 즉시 다음 Run을 시작하며, 실패 시 지수 백오프(Exponential Backoff)로 자동 재시도. `max_concurrent_runs = 1` 고정 |

### 12.3 `Repair Run` 부분 재실행 & `dbutils.jobs.taskValues` 파라미터 전달 Lab

```python
# [Task 1: extract_partitions.py] - 처리할 날짜 목록과 건수를 후속 태스크로 전달
partitions_to_process = ["2026-10-14", "2026-10-15"]
record_count = spark.table("prod.bronze.events").filter("dt IN ('2026-10-14', '2026-10-15')").count()

# JSON 직렬화 기준 최대 48 KiB 까지만 저장 가능 (대용량 데이터 전달 절대 금지!)
dbutils.jobs.taskValues.set(key="target_dates", value=partitions_to_process)
dbutils.jobs.taskValues.set(key="record_count", value=record_count)
```

```python
# [Task 2: transform_silver.py] - Task 1의 출력값 수신 (노트북 단독 디버깅 시 debugValue 폴백 필수!)
target_dates = dbutils.jobs.taskValues.get(
    taskKey="extract_partitions",
    key="target_dates",
    debugValue=["2026-10-15"]  # Jobs 컨텍스트가 아닌 대화형 노트북에서 실행할 때 반환할 기본값!
)
print(f"Processing dates: {target_dates}")
```

> [!CAUTION]
> **시험 빈출 함정**: `dbutils.jobs.taskValues.get(..., debugValue=...)` 에서 **`debugValue`** 를 생략한 채 대화형 노트북에서 코드를 테스트하면 `TypeError` 또는 컨텍스트 오류가 발생합니다. 또한 `Repair Run` 으로 실패한 Task 2만 재실행하더라도, 이전 실행에서 성공했던 **Task 1이 저장한 `taskValues` 는 그대로 보존되어 Task 2로 정상 전달**됩니다!

---

## 13. Databricks Asset Bundles (DABs) 멀티 환경 배포 실전 Lab

### 13.1 `databricks.yml` 엔터프라이즈 구조 (`variables` · `targets` · `presets`)

Databricks Asset Bundles(DABs)는 코드, Lakeflow Jobs, Lakeflow Pipelines, 권한, 클러스터 사양을 단일 선언적 프로젝트로 묶어 환경별(`dev` → `staging` → `prod`) 차이를 `targets` 블록으로 완벽히 격리합니다.

```yaml
# databricks.yml - 엔터프라이즈 멀티 환경(dev / staging / prod) 구성 예시
bundle:
  name: retail_lakehouse_etl

include:
  - resources/*.yml

variables:
  catalog_name:
    description: "Target Unity Catalog name per environment"
    default: "dev_catalog"
  warehouse_id:
    description: "SQL Warehouse ID for downstream KPI alerts"
    default: "dev_wh_1234"
  git_sha:
    description: "Injected by CI/CD via --var"
    default: "local"

targets:
  dev:
    mode: development
    default: true
    workspace:
      host: https://adb-dev.azuredatabricks.net
    presets:
      name_prefix: "[dev ${workspace.current_user.short_name}] "
      pipelines_development: true      # DLT/Lakeflow 개발 모드(클러스터 재사용 및 중단 없는 빠른 디버깅)
      trigger_pause_status: PAUSED     # dev 배포 시 실수로 스케줄이 돌지 않도록 자동 일시정지

  staging:
    mode: production
    workspace:
      host: https://adb-stg.azuredatabricks.net
    variables:
      catalog_name: "stg_catalog"
      warehouse_id: "stg_wh_5678"
    run_as:
      service_principal_name: "sp-etl-staging"

  prod:
    mode: production
    workspace:
      host: https://adb-prod.azuredatabricks.net
    variables:
      catalog_name: "prod_catalog"
      warehouse_id: "prod_wh_9999"
    run_as:
      service_principal_name: "sp-etl-prod"
    permissions:
      - group_name: "data-engineers"
        level: CAN_VIEW                # 프로덕션 Job은 일반 엔지니어가 UI에서 수동 수정 못 하도록 읽기 전용 잠금!
      - service_principal_name: "sp-etl-prod"
        level: IS_OWNER
```

### 13.2 `databricks bundle` CLI 표준 라이프사이클 & 트러블슈팅

| CLI 명령어 | 실행 시점 & 역할 | 실무 주의사항 |
| :--- | :--- | :--- |
| **`databricks bundle validate -t prod`** | 배포 전 `databricks.yml` 문법, 변수 치환, `run_as` Service Principal 존재 여부, 스키마 검증 | PR(Pull Request) 체크 단계에서 실행해 설정 오류를 병합 전에 차단 |
| **`databricks bundle deploy -t prod`** | 로컬/CI의 소스 파일(.py, .sql)을 워크스페이스 `.bundle/` 경로에 업로드하고 Jobs/Pipelines 리소스를 생성·갱신 (Idempotent) | `mode: production` 배포 시 누군가 UI에서 임의로 고친 설정을 YAML 기준으로 덮어써 구성 드리프트(Configuration Drift) 제거 |
| **`databricks bundle run -t prod <job_key>`** | 배포된 Job 또는 Lakeflow Pipeline을 즉시 원격 실행하고 완료/실패 상태를 CLI로 스트리밍 모니터링 | 파이프라인 검증 시 `--full-refresh` 플래그를 추가해 전체 재구축 테스트 가능 |
| **`databricks bundle destroy -t dev`** | `dev` 타겟으로 배포했던 임시 Job, Pipeline, 아티팩트를 깔끔히 일괄 삭제 | Feature 브랜치 종료 시 CI 정리(Cleanup) 훅으로 실행 (`prod` 에서는 실수 방지를 위해 권한 제한) |

---

## 14. Lakeflow Event Log SQL 감사 & 고급 클러스터 정책(Cluster Policies) 거버넌스

### 14.1 Event Log SQL 쿼리로 Expectations 실패율 · 계보 · 런타임 병목 자동 추출

Lakeflow Spark Declarative Pipelines의 모든 실행 이력, Expectations 통과/탈락 건수, 오토스케일링 이벤트는 파이프라인의 **Event Log** 에 Delta 테이블 형태로 저장됩니다. 파이프라인 설정에서 `event_log` 타겟 테이블을 Unity Catalog에 게시해 두면 SQL만으로 사내 데이터 품질 SLA 대시보드를 즉시 구축할 수 있습니다.

```sql
-- Unity Catalog에 게시된 파이프라인 Event Log 테이블에서 최근 실행의 Expectations 품질 지표 추출
SELECT
  timestamp,
  details:flow_progress.metrics.num_output_rows AS output_rows,
  exp.name AS expectation_name,
  exp.dataset AS target_table,
  exp.passed_records,
  exp.failed_records,
  ROUND(exp.failed_records * 100.0 / NULLIF(exp.passed_records + exp.failed_records, 0), 2) AS failure_rate_pct
FROM prod.monitoring.retail_pipeline_event_log,
LATERAL VIEW explode(
  from_json(
    details:flow_progress.data_quality.expectations,
    'ARRAY<STRUCT<name: STRING, dataset: STRING, passed_records: BIGINT, failed_records: BIGINT>>'
  )
) t AS exp
WHERE event_type = 'flow_progress'
  AND details:flow_progress.data_quality.expectations IS NOT NULL
ORDER BY timestamp DESC;
```

### 14.2 Cluster Policies · Job Task Retries & 실패 복구 정책 설계

1. **Cluster Policies (클러스터 정책)로 비용 폭주 원천 차단**:
   - 개발자가 실수로 GPU 대형 노드 32대짜리 All-Purpose 클러스터를 띄우고 `Auto Termination` 을 끄는 사고를 막으려면 Workspace Admin이 JSON 기반 **Cluster Policy** 를 강제합니다.
   - 예: `"autotermination_minutes": { "type": "range", "minValue": 10, "maxValue": 60, "defaultValue": 20 }`, `"cluster_type": { "type": "fixed", "value": "job" }`, `"spark_conf.spark.databricks.cluster.profile": { "type": "fixed", "value": "singleNode" }`.
2. **Task Retry Policy (태스크 재시도 정책) vs Job Timeout**:
   - 외부 SaaS API나 클라우드 스팟 인스턴스 회수로 인한 일시적 네트워크 오류(Transient Error)에는 태스크 레벨에서 **`max_retries: 3`**, **`min_retry_interval_millis: 60000`** 을 설정해 자동 복구되도록 설계합니다.
   - 반대로 코드 문법 오류나 `ON VIOLATION FAIL UPDATE` 같은 결정적 데이터 오류에는 무의미한 재시도로 DBU를 낭비하지 않도록 재시도 횟수를 제한하거나 `retry_on_timeout: false` 를 명시해 즉시 알림을 보내고 `Repair Run` 으로 대응합니다.
