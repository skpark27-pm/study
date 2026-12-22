# Domain 4: Unity Catalog, ABAC 및 보안 거버넌스 (25%)

> **Unity Catalog** 는 모든 Databricks 워크스페이스를 아우르는 **계정(Account) 레벨 통합 거버넌스 레이어**입니다. 3단계 네임스페이스, Managed vs External 테이블, 세밀한 접근 통제(RBAC + ABAC), Delta Sharing, 그리고 계보/감사(System Tables)를 다룹니다.

![Unity Catalog Governance](images/02_dbx_unity_catalog.svg)

---

## 1. 3-Level Namespace & 메타스토어 아키텍처

Unity Catalog는 워크스페이스 단위가 아닌 **Account Level Metastore** 에서 중앙 관리되며, 모든 데이터 자산을 3단계 네임스페이스로 식별합니다.

$$\text{Catalog} \;\rightarrow\; \text{Schema (Database)} \;\rightarrow\; \text{Table / View / Volume / Function / Model}$$

```sql
-- 3-Level Namespace 조회 예시
SELECT * FROM prod_catalog.sales_silver.orders_clean;

-- 비정형 파일(JSON, CSV, 이미지, ML 모델 아티팩트) 관리용 Unity Catalog Volume 경로
SELECT * FROM read_files('/Volumes/prod_catalog/raw_landing/events_vol/2026/');
```

### Managed Table vs External Table (가장 빈출되는 함정!)

| 구분 | **Managed Table** *(기본 권장)* | **External Table** (`LOCATION 's3://...'`) |
| :--- | :--- | :--- |
| **스토리지 위치** | Unity Catalog 관리 스토리지(Catalog/Schema 기본 경로) | 사용자가 명시한 외부 클라우드 경로(**External Location** 필요) |
| **`DROP TABLE` 실행 시** | 메타데이터 + **실제 클라우드 스토리지 데이터 파일까지 모두 삭제** *(7일 내 `UNDROP` 복구 가능)* | **메타데이터(카탈로그 등록)만 삭제**, 클라우드 스토리지의 **원본 파일은 그대로 보존** |
| **최적화 혜택** | Predictive Optimization, 자동 파일 수명주기 관리 100% 지원 | 외부 엔진(Snowflake/Athena 등)과 스토리지 직접 공유 시 사용 |

> **🎯 실전/시험 함정**: `DESCRIBE EXTENDED <table_name>` 출력에서 `Type` 이 `MANAGED` 인지 `EXTERNAL` 인지 확인하는 문제가 자주 출제됩니다. "실수로 `DROP TABLE` 을 실행했을 때 S3/ADLS 의 Parquet 파일이 **즉시 삭제되지 않고 보존**되는 테이블 유형"은 **External Table** 입니다. (참고: Managed Table도 Unity Catalog에서는 `UNDROP TABLE` 로 7일간 복구 가능)

---

## 2. 권한 모델 (RBAC) & 2025–2026 ABAC (Governed Tags)

### 최소 권한 `GRANT` 상속 규칙

Unity Catalog에서 하위 테이블에 `SELECT` 권한을 주더라도, 사용자가 상위 **Catalog** 와 **Schema** 를 탐색할 수 있는 **`USE CATALOG`** 및 **`USE SCHEMA`** 권한이 없으면 테이블을 조회할 수 없습니다!

```sql
-- 분석가 그룹에 특정 테이블 읽기 권한 부여 (3단계 권한 필수!)
GRANT USE CATALOG ON CATALOG prod_catalog TO `data_analysts`;
GRANT USE SCHEMA ON SCHEMA prod_catalog.sales_gold TO `data_analysts`;
GRANT SELECT ON TABLE prod_catalog.sales_gold.daily_kpi TO `data_analysts`;

-- Dynamic View 또는 Row Filter / Column Masking용 내장 함수
CREATE FUNCTION prod_catalog.sec.mask_ssn(ssn STRING)
RETURN CASE WHEN is_account_group_member('pii_authorized') THEN ssn ELSE '***-**-****' END;
```

### ABAC (Attribute-Based Access Control) with Governed Tags

과거에는 테이블마다 일일이 Row Filter와 Column Mask를 수동 연결해야 했습니다. Unity Catalog **ABAC** 에서는 계정 관리자가 **Governed Tags** (예: `sensitivity = pii`, `region = kr`)를 정의하고, 태그가 붙은 모든 카탈로그/테이블/컬럼에 **동적 필터·마스킹 정책을 자동 일괄 적용**합니다. 새로운 테이블이 생성되어도 해당 태그만 붙으면 즉시 보안이 강제됩니다.

---

## 3. Delta Sharing, Lakehouse Federation & System Tables

| 기능 | 핵심 목적 | 시험 출제 시나리오 |
| :--- | :--- | :--- |
| **Delta Sharing** | 데이터 복제(ETL) 없이 **다른 조직/플랫폼(Databricks 외 Python/PowerBI/Snowflake 포함)** 과 실시간 보안 데이터 공유 | "외부 파트너사에 데이터 복사본을 SFTP/S3 복제 없이 제로 카피(Zero-Copy)로 공유" |
| **Lakehouse Federation** | 외부 DB(PostgreSQL, MySQL, Snowflake, BigQuery) 데이터를 복사하지 않고 Unity Catalog에서 **페더레이션 쿼리** | "레거시 RDBMS 데이터를 이관하기 전 실시간 조인 조회" |
| **System Tables (`system.*`)** | `system.billing.usage`(비용), `system.access.audit`(감사 로그), `system.access.table_lineage`(데이터 계보) | "지난달 가장 많은 DBU를 소비한 Job이나 특정 PII 테이블을 조회한 사용자 감사" |

> **🎯 실전/시험 함정**: **DBFS Root (`/dbfs/FileStore` 등)** 는 모든 워크스페이스 사용자가 접근 가능한 레거시 공유 스토리지이므로 Unity Catalog 환경에서는 사용이 금지(Deprecated)됩니다. 비정형 파일 저장·조회는 반드시 **Unity Catalog Volumes (`/Volumes/<catalog>/<schema>/<volume>`)** 를 사용해야 합니다.


---

## 5. 실전 Unity Catalog Lineage · Delta Sharing · Lakehouse Monitoring 심화

### 5.1 Delta Sharing (개방형 크로스-플랫폼 데이터 공유)
- **핵심 원리**: 데이터 복제(ETL) 없이 **Databricks ↔ Snowflake / Power BI / Pandas / Spark** 간에 실시간 Delta 테이블을 제로 카피(Zero-Copy)로 공유합니다.
- **2가지 공유 모드**: 수신자도 Unity Catalog를 쓰면 **Databricks-to-Databricks (D2D)** 로 간편 연동, 수신자가 외부 플랫폼이면 **Open Sharing (Bearer Token 발급)** 을 사용합니다.

### 5.2 System Tables (`system.billing.usage`, `system.access.audit`, `system.lineage`)
- Unity Catalog가 자동 적재하는 시스템 테이블을 SQL로 조회해 **클러스터별 DBU 비용 추적, 테이블 접근 감사, 컬럼 단위 데이터 계보(Column-Level Lineage)** 를 별도 서드파티 툴 없이 즉시 구축합니다.


---

## 5. 실전 Databricks Workflows · Delta Lake Vacuum/Optimize · Photon 엔진 심화

### 5.1 Photon Engine & Predictive Optimization
- **Photon Engine**: Apache Spark의 JVM 기반 실행 엔진을 **C++ 네이티브 벡터화(Vectorized) 실행 엔진**으로 대체해 SQL/DataFrame 집계를 추가 코드 수정 없이 **2~8배 가속**합니다 (단, Python UDF가 많으면 JVM/Python 직렬화 병목이 남으므로 내장 Spark SQL 함수 우선 사용!).
- **Predictive Optimization (Unity Catalog Managed Tables)**: 개발자가 수동으로 `OPTIMIZE` (소형 파일 1GB 병합)와 `VACUUM` (오래된 미참조 파일 삭제) 스케줄을 돌리지 않아도 Databricks AI가 테이블 접근 패턴을 학습해 **자동으로 Compaction, Liquid Clustering, Vacuum을 실행**합니다.

### 5.2 Structured Streaming Trigger 4종 비교
- `processingTime="10 seconds"`: 고정 마이크로 배치 주기 실행.
- `availableNow=True`: 현재까지 쌓인 모든 미처리 파일을 여러 배치로 쪼개어 **전부 처리한 뒤 클러스터를 자동 종료** (비용 최적화된 증분 배치의 정석!).
- `continuous="1 second"`: 1ms~수 ms 초저지연 연속 처리(지원 연산 제한적).

---

## 6. Unity Catalog 보안 객체 계층: Storage Credential · External Location · Volumes · Privilege Inheritance

### 6.1 클라우드 스토리지와 Unity Catalog 연결 아키텍처

Unity Catalog는 워크스페이스 사용자에게 AWS IAM Role이나 Azure SAS 키를 직접 노출하지 않고, **2단계 보안 추상화 객체**를 통해 클라우드 스토리지를 제어합니다.

1. **Storage Credential**: 클라우드 IAM Role(AWS), Managed Identity / Access Connector(Azure), Service Account(GCP)에 대한 인증 자격증명을 캡슐화한 Account-level 객체.
2. **External Location**: `Storage Credential` + 특정 클라우드 스토리지 URL(`s3://corp-datalake-prod/raw/`)의 1:1 결합 객체. 관리자는 특정 팀에만 `READ FILES`, `WRITE FILES`, `CREATE EXTERNAL TABLE`, `CREATE EXTERNAL VOLUME` 권한을 부여합니다.
3. **Managed Storage Hierarchy**: Metastore(루트) → Catalog(사업부/환경별 버킷 분리 권장!) → Schema 순으로 **Managed Location** 을 분리 지정할 수 있습니다. Catalog 단위로 `MANAGED LOCATION` 을 지정하면 `dev` 와 `prod` 데이터를 물리적 클라우드 버킷 수준에서 완벽히 격리할 수 있습니다.

### 6.2 Unity Catalog 권한 모델 (`GRANT` vs `BROWSE` vs `ALL PRIVILEGES`)

| 권한 | 적용 대상 | 핵심 역할 및 시험 주의사항 |
| :--- | :--- | :--- |
| **`USE CATALOG` / `USE SCHEMA`** | Catalog / Schema | 하위 테이블·뷰·볼륨을 조회·생성하기 위한 **필수 통과 권한** (단독으로 테이블 읽기 권한을 주지 않으며, `SELECT` 가 있어도 이것이 없으면 접근 거부!) |
| **`BROWSE`** | Catalog / Schema | 메타데이터(테이블명, 컬럼명, 계보, 설명)만 검색/열람 허용 — **실제 데이터 `SELECT` 권한 없이 데이터 디스커버리(Catalog Explorer) 제공** |
| **`READ VOLUME` / `WRITE VOLUME`** | Volume | `/Volumes/<cat>/<sch>/<vol>/` 내 비정형 파일 읽기·쓰기 제어 |
| **`EXECUTE`** | Function (UDF) | Row Filter, Column Masking 또는 SQL 사용자 정의 함수 호출 권한 |
| **`APPLY TAG`** | Catalog / Schema / Table | 일반 태그 부여 권한 (단, **Governed Tags** 는 별도 할당 권한 필요) |

> **🎯 실전/시험 함정**: Unity Catalog는 **권한이 상위에서 하위로 자동 상속되지 않는 명시적 모델**이 기본이지만, **Catalog 또는 Schema 수준에서 `GRANT SELECT ON SCHEMA prod.gold TO analysts` 를 부여하면 해당 스키마 내 현재 및 미래에 생성될 모든 테이블에 `SELECT` 가 상속**됩니다. 반대로 `USE CATALOG` 없이 `SELECT ON TABLE` 만 주면 `INSUFFICIENT_PERMISSIONS` 오류가 발생합니다.

---

## 7. 컴퓨트 Access Mode (Dedicated vs Standard) & Fine-Grained Security Lab

### 7.1 Unity Catalog 호환 컴퓨트 Access Mode 2종 비교

| Access Mode | 구 명칭 | 지원 언어 | 주요 용도 및 보안 격리 |
| :--- | :--- | :--- | :--- |
| **Standard (Shared)** | Shared | SQL, Python, Scala (격리 샌드박스) | **다수 사용자 공용 클러스터 표준**. Spark JVM 내부에서 사용자 간 권한 격리를 강제하며, Unity Catalog Row Filter / Column Masking / ABAC 완벽 지원 |
| **Dedicated (Single User)** | Single User | SQL, Python, Scala, R | 할당된 **단일 사용자 또는 단일 Service Principal만** 사용 가능. Spark RDD API, ML GPU 워크로드, 임의 Python C-확장 라이브러리 실행 시 사용 |
| **No Isolation Shared** *(레거시)* | - | - | Unity Catalog **미지원** (Hive Metastore 전용 레거시 모드 — 보안 격리 없음!) |

### 7.2 Row Filter, Column Masking & Dynamic View 실전 SQL Lab

```sql
-- 1. Column Masking: PII 권한자 외에는 이메일 앞 2자리만 남기고 마스킹
CREATE OR REPLACE FUNCTION prod.sec.mask_email(email STRING)
RETURNS STRING
RETURN CASE
  WHEN is_account_group_member('pii_readers') THEN email
  ELSE regexp_replace(email, '(^..)(.*)(@.*$)', '$1****$3')
END;

ALTER TABLE prod.silver.customers
ALTER COLUMN email SET MASK prod.sec.mask_email;

-- 2. Row Filter: 국가별 매니저는 자기 담당 국가 행만 조회 가능
CREATE OR REPLACE FUNCTION prod.sec.country_rls(country_code STRING)
RETURNS BOOLEAN
RETURN is_account_group_member('global_admins') OR
       (is_account_group_member('kr_analysts') AND country_code = 'KR') OR
       (is_account_group_member('jp_analysts') AND country_code = 'JP');

ALTER TABLE prod.silver.customers
SET ROW FILTER prod.sec.country_rls ON (country_code);
```

---

## 8. Lakehouse Monitoring (데이터 & AI 드리프트 감시) & System Tables 비용/보안 감사 Lab

### 8.1 Lakehouse Monitoring 3대 프로파일 유형

Unity Catalog 테이블의 데이터 품질과 ML 모델 예측 드리프트를 별도 코드 없이 자동 추적합니다:
1. **TimeSeries Profile**: 타임스탬프 컬럼(`event_time`) 기준으로 시간 창별 NULL 비율, 평균, 분포 변화(Data Drift) 추적.
2. **Snapshot Profile**: 매 실행 시점의 전체 테이블 스냅샷 통계 비교(마스터/차원 테이블용).
3. **InferenceLog Profile**: ML 모델 서빙의 예측값(`prediction`), 정답 레이블(`ground_truth`), 피처 분포를 추적해 **Model Drift 및 정확도 하락** 자동 경보.

### 8.2 System Tables 실전 FinOps & 보안 감사 SQL Lab

```sql
-- 1. 최근 30일간 워크스페이스·SKU별 DBU 사용량 및 추정 비용 Top 10 Job 조회 (FinOps)
SELECT
  usage_metadata.job_id,
  sku_name,
  ROUND(SUM(usage_quantity), 2) AS total_dbus,
  ROUND(SUM(usage_quantity * list_prices.pricing.default), 2) AS est_usd
FROM system.billing.usage u
JOIN system.billing.list_prices p
  ON u.sku_name = p.sku_name
 AND u.cloud = p.cloud
 AND u.usage_end_time >= p.price_start_time
 AND (p.price_end_time IS NULL OR u.usage_end_time < p.price_end_time)
WHERE u.usage_date >= current_date() - INTERVAL 30 DAYS
  AND u.usage_metadata.job_id IS NOT NULL
GROUP BY 1, 2
ORDER BY total_dbus DESC
LIMIT 10;

-- 2. 특정 민감 PII 테이블(prod.silver.customers)에 최근 7일간 접근한 사용자 및 쿼리 감사
SELECT
  event_time,
  user_identity.email AS accessor,
  action_name,
  request_params.full_name_arg AS target_table,
  source_ip_address
FROM system.access.audit
WHERE event_date >= current_date() - INTERVAL 7 DAYS
  AND request_params.full_name_arg = 'prod.silver.customers'
  AND action_name IN ('getTable', 'generateTemporaryTableCredential')
ORDER BY event_time DESC;

-- 3. 컬럼 단위 데이터 계보(Column-Level Lineage) 추적: 특정 Gold 컬럼의 원천 테이블 역추적
SELECT source_table_full_name, source_column_name, target_table_full_name, target_column_name
FROM system.access.column_lineage
WHERE target_table_full_name = 'prod.gold.daily_revenue'
  AND event_date >= current_date() - INTERVAL 7 DAYS;
```

---

## 9. Delta Sharing (D2D vs Open), Lakehouse Federation & Domain 4 트러블슈팅

### 9.1 Delta Sharing 2가지 프로토콜 비교

| 구분 | **Databricks-to-Databricks (D2D)** | **Open Sharing (Bearer Token)** |
| :--- | :--- | :--- |
| **수신자 환경** | Unity Catalog가 활성화된 타 Databricks 워크스페이스(타 클라우드/타 계정 가능) | Databricks가 없는 외부 환경 (Python `delta-sharing`, Pandas, Power BI, Tableau, Spark) |
| **인증 방식** | 수신자 측의 **Sharing Identifier** 교환으로 자동 페더레이션 (토큰 로테이션 불필요) | Provider가 발급한 **Activation Link / Bearer Token** 파일(`.share`) 사용 |
| **지원 자산** | 테이블, **뷰(Dynamic View), 볼륨, 노트북, AI 모델** 공유 가능 | 주로 Delta 테이블 스냅샷/파티션 공유 |

### 9.2 Domain 4 거버넌스 트러블슈팅 & 시험 함정

| 장애 / 거버넌스 문제 | 원인 | 정답 해결책 |
| :--- | :--- | :--- |
| 분석가에게 `GRANT SELECT ON TABLE prod.gold.kpi TO analysts` 를 실행했는데 여전히 `PERMISSION_DENIED` 발생 | 상위 경로 탐색 권한인 **`USE CATALOG`** 와 **`USE SCHEMA`** 미부여 | `GRANT USE CATALOG ON CATALOG prod TO analysts;` 및 `GRANT USE SCHEMA ON SCHEMA prod.gold TO analysts;` 추가 |
| `DROP TABLE prod.silver.orders` 실수로 실행 후 S3 데이터 복구 요청 | Unity Catalog **Managed Table** 은 `DROP` 시 7일간 메타데이터와 파일이 Soft-delete 상태로 보존됨 | 7일 이내 **`UNDROP TABLE prod.silver.orders;`** 실행으로 즉시 복구! (단, External Table은 DROP 시 애초에 스토리지 파일이 지워지지 않음) |
| 기존 `hive_metastore.sales.orders` 레거시 테이블을 Unity Catalog `prod.sales.orders` 로 무중단 이관 필요 | 메타데이터 구조(2단계 → 3단계) 차이 | `SYNC` 명령어(`SYNC TABLE prod.sales.orders FROM hive_metastore.sales.orders`) 또는 `CREATE TABLE ... DEEP CLONE` 로 Managed Table 전환 |
| 다중 사용자 Shared 클러스터에서 직원이 `dbutils.fs.ls("dbfs:/FileStore/")` 로 타 팀 업로드 파일에 접근함 | 레거시 **DBFS Root** 는 사용자별 폴더 권한 격리가 불가능 | 모든 비정형 파일을 **Unity Catalog Volumes (`/Volumes/...`)** 로 이관하고 DBFS Root 비활성화 |

---

## 10. Lakehouse Federation, AI 자산(Models/Vector Search) 거버넌스 & 계정 관리 심화

### 10.1 Lakehouse Federation (외부 DB 페더레이션) 구성 3단계 SQL Lab

외부 운영 DB(PostgreSQL, MySQL, Snowflake, BigQuery, Redshift, SQL Server)를 Databricks로 즉시 복제하지 않고 실시간 조인하려면 Unity Catalog에 **Connection → Foreign Catalog** 를 생성합니다.

```sql
-- 1. 외부 PostgreSQL 접속 정보 및 인증 객체(Connection) 생성
CREATE CONNECTION prod_pg_conn TYPE postgresql
OPTIONS (
  host 'pg-analytics.internal.corp',
  port '5432',
  user secret('pg-scope', 'pg_user'),
  password secret('pg-scope', 'pg_pass')
);

-- 2. Connection을 기반으로 Unity Catalog에 Foreign Catalog 마운트
CREATE FOREIGN CATALOG IF NOT EXISTS pg_crm_catalog
USING CONNECTION prod_pg_conn
OPTIONS (database 'crm_prod');

-- 3. 내부 Delta Gold 테이블과 외부 PostgreSQL 테이블을 단일 SQL로 실시간 조인!
SELECT d.region, SUM(d.revenue) AS delta_rev, COUNT(p.ticket_id) AS open_tickets
FROM prod.gold.daily_sales d
JOIN pg_crm_catalog.public.support_tickets p
  ON d.customer_id = p.customer_id
WHERE p.status = 'OPEN'
GROUP BY d.region;
```

### 10.2 Unity Catalog AI/ML 자산 통합 거버넌스 & Workspace-Catalog Binding

1. **Models & Vector Search in UC**: Unity Catalog는 테이블과 파일(Volumes)뿐만 아니라 MLflow 등록 모델(`prod.ml.churn_model`)과 RAG용 Vector Search 인덱스, 그리고 SQL/Python UDF까지 동일한 `catalog.schema.object` 3단계 네임스페이스와 `GRANT/REVOKE` 권한·계보(Lineage) 아래 통합 관리합니다.
2. **Workspace-Catalog Binding (환경 격리)**: `prod_catalog` 가 개발용(`dev_workspace`)과 운영용(`prod_workspace`) 워크스페이스에 동시에 열려 있으면 개발자가 실수로 운영 데이터를 조회하거나 수정할 위험이 있습니다. 관리자는 `prod_catalog` 를 **`prod_workspace` 에만 바인딩(Isolation Mode: Isolated)** 하고 `dev_workspace` 에는 바인딩을 해제(또는 `READ_ONLY` 읽기 전용 바인딩)하여 환경 간 물리·논리적 경계를 완벽히 분리할 수 있습니다.
3. **Databricks Secrets vs Unity Catalog**: 외부 DB 비밀번호나 API 키는 노트북 코드에 평문 하드코딩하지 않고 **`dbutils.secrets.get(scope="...", key="...")`** 또는 SQL `secret('scope', 'key')` 함수로 참조합니다(노트북 출력 시 자동으로 `[REDACTED]` 로 마스킹됨).
4. **System Tables `system.query.history` 활용**: SQL Warehouse 및 Serverless 컴퓨트에서 실행된 모든 쿼리의 실행 시간, 스캔 바이트, 스필(Disk Spill) 발생 여부, 실행자, SQL 원문을 추적해 튜닝 대상 비효율 쿼리를 자동 식별할 수 있습니다.

### 10.3 Clean Rooms · Marketplace & Delta Sharing 보안 운영 체크리스트

- **Databricks Clean Rooms**: 서로 민감한 원천 데이터를 상대방에게 직접 노출하지 않으면서도 두 기업(예: 유통사 + 광고 플랫폼)이 공통 고객 교집합 분석이나 ML 모델 학습을 수행할 수 있는 **프라이버시 보존 협업 환경**입니다(Unity Catalog + Delta Sharing + 격리된 Serverless 컴퓨트 기반).
- **Databricks Marketplace**: 데이터셋뿐만 아니라 AI 모델, 솔루션 액셀러레이터, 노트북을 조직 내부(Private Exchange) 또는 외부 고객에게 Delta Sharing 기반으로 즉시 배포·구독할 수 있습니다.
- **거버넌스 감사의 핵심 3원칙**: ① 모든 프로덕션 데이터 자산은 `hive_metastore` 가 아닌 **Unity Catalog 3-Level Namespace** 에 등록, ② 개인 계정 PAT 대신 **Service Principal + OAuth M2M** 으로 자동화 실행, ③ 비정형 파일은 DBFS Root가 아닌 **Unity Catalog Volumes** 로 일원화하여 세밀한 RBAC/ABAC 및 감사 로그(`system.access.audit`) 100% 확보.
- **Predictive Optimization 계정/카탈로그/스키마 상속**: Unity Catalog에서 카탈로그 또는 스키마 수준으로 `ENABLE PREDICTIVE OPTIMIZATION` 을 선언하면 하위의 모든 Managed Table에 자동 상속됩니다(특정 테이블만 예외적으로 끄려면 `ALTER TABLE ... DISABLE PREDICTIVE OPTIMIZATION` 실행).
- **권한 감사 실전 SQL (`SHOW GRANTS`)**: 특정 사용자가 테이블에 접근할 수 있는 이유나 차단 원인을 빠르게 추적할 때는 `SHOW GRANTS ON TABLE prod.gold.daily_sales;` 와 `SHOW GRANTS TO `data_analysts`;` 를 병행 실행해 상속된 `CATALOG`/`SCHEMA` 권한까지 함께 확인합니다.
- **Data Classification & Lineage Export**: Unity Catalog의 자동 데이터 분류(PII 탐지)와 테이블·컬럼 계보(`system.access.table_lineage`)를 결합하면, 원천 테이블에 개인정보 컬럼이 새로 추가되었을 때 다운스트림 Gold 뷰 및 BI 대시보드까지 영향 범위를 수 초 내에 역추적하고 규정에 따른 마스킹 정책을 일관되게 전파할 수 있습니다.

---

## 11. Unity Catalog 세밀한 접근 제어(FGAC) · Volumes · ABAC 생명주기 심화

### 11.1 Dynamic Views vs Native Row Filters (`SET ROW FILTER`) vs Column Masks (`SET MASK`) 실전 SQL Lab

과거에는 행/컬럼 단위 보안을 구현하려면 반드시 원본 테이블 위에 **Dynamic View** 를 별도로 만들어 사용자에게 뷰 이름(`v_customers`)을 알려주어야 했습니다. Unity Catalog에서는 원본 테이블 자체에 직접 **Row Filter** 와 **Column Mask** 함수를 바인딩하므로, 사용자가 `SELECT * FROM prod.silver.customers` 를 그대로 조회해도 실행 시점에 보안 정책이 강제됩니다.

| 비교 항목 | **Dynamic View** (`CREATE VIEW`) | **Row Filter & Column Mask** (`SET ROW FILTER` / `SET MASK`) | **ABAC (Governed Tags 기반 정책)** |
| :--- | :--- | :--- | :--- |
| **적용 방식** | 원본 테이블과 별개의 논리 뷰 객체 생성 | **원본 테이블에 직접 SQL UDF 바인딩** (테이블명 변경 불필요) | 카탈로그/스키마에 정책을 1회 선언하면 **Governed Tag가 붙은 모든 테이블·컬럼에 자동 상속** |
| **관리 확장성** | 테이블마다 뷰를 수동 작성·유지보수해야 함 | 테이블마다 `ALTER TABLE` 로 함수 연결 필요 (중규모 적합) | 수천 개 테이블에 걸친 엔터프라이즈 규모 PII 일괄 통제에 최적 |
| **주요 주의사항** | 사용자가 원본 테이블 자체에 `SELECT` 권한이 없어야 우회 차단됨 | UDF 내부에서 **다른 테이블을 조인/참조할 수 있음**(매핑 테이블 기반 ACL 가능), 단 **Standard/Serverless** 컴퓨트 필수 | 일반 사용자 태그가 아닌 관리자 통제 **Governed Tags** 만 보안 정책 트리거로 사용 가능 |

```sql
-- 1. Row Filter 함수 정의: EU 지사 소속이 아닌 사용자에게는 비EU 국가 행만 반환
CREATE OR REPLACE FUNCTION prod.security.filter_eu_region(region STRING)
RETURNS BOOLEAN
RETURN IF(
  IS_ACCOUNT_GROUP_MEMBER('eu_compliance_team'),
  TRUE,
  region != 'EU'
);

-- 2. Column Masking 함수 정의: PII 감사 그룹이 아니면 주민번호/이메일 마스킹
CREATE OR REPLACE FUNCTION prod.security.mask_ssn(ssn STRING)
RETURNS STRING
RETURN CASE
  WHEN IS_ACCOUNT_GROUP_MEMBER('pii_auditors') THEN ssn
  ELSE CONCAT('***-**-', RIGHT(ssn, 4))
END;

-- 3. 원본 테이블에 직접 Row Filter와 Column Mask 적용!
ALTER TABLE prod.silver.customers
  SET ROW FILTER prod.security.filter_eu_region ON (region);

ALTER TABLE prod.silver.customers
  ALTER COLUMN national_id SET MASK prod.security.mask_ssn;
```

> [!CAUTION]
> **시험 최고 빈출 함정 (`IS_ACCOUNT_GROUP_MEMBER` vs `IS_MEMBER` vs `CURRENT_USER`)**:
> - Unity Catalog의 그룹은 워크스페이스가 아닌 **Account Level(계정 레벨)** 에 존재하므로, 동적 뷰나 Row/Column Mask 함수에서 그룹 멤버십을 검사할 때는 반드시 **`IS_ACCOUNT_GROUP_MEMBER('group_name')`** 를 사용해야 합니다! 구형 `IS_MEMBER()` 는 워크스페이스 로컬 그룹만 확인하므로 UC 계정 그룹에서 오작동합니다.
> - 또한 개별 사용자 이메일(`CURRENT_USER() = 'alice@corp.com'`)을 하드코딩하는 것은 유지보수가 불가능하므로, 시험에서는 항상 **그룹 기반 함수(`IS_ACCOUNT_GROUP_MEMBER`)** 가 모범 답안입니다.

### 11.2 Unity Catalog Volumes 심화: Managed vs External Volumes & `dbutils.fs` 접근

Unity Catalog Volumes는 비정형 파일(JSON, CSV, Parquet, PDF, 이미지, ML 모델 아티팩트, 체크포인트)을 `catalog.schema.volume` 3단계 네임스페이스 하에 통합 관리합니다.

| 구분 | **Managed Volume** *(기본 권장)* | **External Volume** (`LOCATION 's3://...'`) |
| :--- | :--- | :--- |
| **생성 SQL** | `CREATE VOLUME prod.raw.landing_vol;` | `CREATE EXTERNAL VOLUME prod.raw.ext_vol LOCATION 's3://corp-partner-drop/in/';` |
| **필수 권한** | 스키마 내 `CREATE VOLUME` | 스키마 내 `CREATE VOLUME` + 해당 External Location에 대한 **`CREATE EXTERNAL VOLUME`** |
| **물리 경로** | 스키마/카탈로그의 Managed Storage 내부에 UC가 자동 생성·관리 | 사용자가 지정한 외부 클라우드 버킷 경로(이미 다른 시스템이 쓰는 버킷 연결 시 유용) |
| **`DROP VOLUME` 시** | 메타데이터와 함께 **내부 파일 모두 삭제** | 메타데이터만 삭제되고 **클라우드 스토리지 원본 파일은 그대로 보존** |

```python
# Volumes POSIX 표준 경로: /Volumes/<catalog>/<schema>/<volume>/<subpath>
vol_path = "/Volumes/prod/raw/landing_vol/2026/10/events.json"

# 1. Spark DataFrame & SQL
df = spark.read.json(vol_path)

# 2. dbutils.fs 파일 유틸리티
files = dbutils.fs.ls("/Volumes/prod/raw/landing_vol/2026/10/")

# 3. 표준 Python open() / pandas / OS 쉘 명령에서도 동일 POSIX 경로로 직접 접근 가능!
import pandas as pd
pdf = pd.read_csv("/Volumes/prod/raw/landing_vol/lookup/country_codes.csv")
```

### 11.3 ABAC (Governed Tags) 정책 상속 모델 & Managed vs External Storage 생명주기

1. **Unity Catalog Privilege & Tag Inheritance (권한 및 태그 상속)**:
   - Unity Catalog에서 `CATALOG` 에 부여한 권한(`GRANT SELECT ON CATALOG prod TO auditors` 또는 `BROWSE`)은 하위의 모든 `SCHEMA` 와 `TABLE` 로 자동 상속됩니다(단, 최소 권한 원칙상 프로덕션 쓰기 권한은 Schema/Table 단위로 좁히는 것이 권장됩니다).
   - 마찬가지로 **Governed Tags** 기반 ABAC 정책을 카탈로그나 스키마 레벨에 연결해 두면, 이후 새로 생성되는 모든 테이블이나 파이프라인 출력물에 해당 태그가 부여되는 즉시 별도 `ALTER TABLE` 없이 마스킹·필터링 정책이 자동 상속되어 Zero-Gap 보안을 달성합니다.
2. **Storage Hierarchy (계층별 Managed Storage 분리)**:
   - Metastore 레벨의 기본 Root Storage 외에도 **Catalog 생성 시(`MANAGED LOCATION 's3://bucket-prod/'`)** 와 **Schema 생성 시(`MANAGED LOCATION '...'`)** 별도의 클라우드 버킷을 지정할 수 있습니다. 이를 통해 `dev_catalog`, `prod_catalog`, `eu_gdpr_catalog` 의 물리적 데이터 저장소를 완전히 다른 클라우드 버킷과 KMS 암호화 키로 격리할 수 있습니다.

---

## 12. System Tables FinOps 원가 분석 · 보안 감사 · 계보(Lineage) SQL Lab

Unity Catalog의 `system` 카탈로그는 Account Admin이 활성화(`databricks unity-catalog metastores system-schemas enable`)하면 계정 내 모든 워크스페이스의 운영 데이터를 Delta Lake 테이블로 제공합니다.

### 12.1 `system.billing.usage` + `system.billing.list_prices` DBU 원가 귀속(Chargeback) SQL Lab

`system.billing.usage` 에는 사용된 **DBU 수량(`usage_quantity`)** 만 기록되고 달러 단가(`pricing.default`)는 **`system.billing.list_prices`** 에 들어 있습니다. 두 테이블을 `sku_name`, `cloud`, 그리고 가격 유효 기간(`price_start_time` ~ `price_end_time`)으로 조인해야 정확한 부서별·Job별 원가(Chargeback)를 산출할 수 있습니다.

```sql
-- 최근 30일간 Lakeflow Job별 · 커스텀 태그(cost_center)별 추정 DBU 비용 Top 20 산출
SELECT
  u.custom_tags['cost_center'] AS cost_center,
  u.usage_metadata.job_id AS job_id,
  u.sku_name,
  ROUND(SUM(u.usage_quantity), 2) AS total_dbus,
  ROUND(SUM(u.usage_quantity * CAST(lp.pricing.default AS DOUBLE)), 2) AS estimated_list_cost_usd
FROM system.billing.usage u
JOIN system.billing.list_prices lp
  ON u.sku_name = lp.sku_name
  AND u.cloud = lp.cloud
  AND u.usage_end_time >= lp.price_start_time
  AND (u.usage_end_time < lp.price_end_time OR lp.price_end_time IS NULL)
WHERE u.usage_date >= CURRENT_DATE() - INTERVAL 30 DAYS
  AND u.record_type = 'ORIGINAL'
GROUP BY 1, 2, 3
ORDER BY estimated_list_cost_usd DESC
LIMIT 20;
```

### 12.2 `system.access.audit` 보안 추적 & `table_lineage` / `column_lineage` 영향도 분석 SQL

```sql
-- 1. 보안 감사: 최근 7일간 Unity Catalog 권한 거부(PERMISSION_DENIED) 또는 비정상 토큰 생성 추적
SELECT
  event_time,
  user_identity.email AS actor,
  service_name,
  action_name,
  request_params.full_name_arg AS target_object,
  response.error_message
FROM system.access.audit
WHERE event_date >= CURRENT_DATE() - INTERVAL 7 DAYS
  AND (
    response.status_code = 403
    OR action_name IN ('createToken', 'generateDbToken', 'changeTableOwner')
  )
ORDER BY event_time DESC;

-- 2. 컬럼 계보(Column Lineage) 영향도 분석: 원천 고객 이메일 컬럼 변경 시 영향받는 모든 다운스트림 테이블/뷰 추적
SELECT DISTINCT
  source_table_full_name,
  source_column_name,
  target_table_full_name,
  target_column_name,
  entity_type,          -- JOB, PIPELINE, NOTEBOOK, DASHBOARD 등
  entity_id
FROM system.access.column_lineage
WHERE source_table_full_name = 'prod.bronze.customers_raw'
  AND source_column_name = 'email'
  AND event_date >= CURRENT_DATE() - INTERVAL 30 DAYS;
```

### 12.3 `system.lakeflow.job_run_timeline` & `system.query.history` SLA·성능 모니터링 SQL

```sql
-- 1. 최근 14일간 실패가 잦거나 장시간 실행되어 SLA를 위협하는 Lakeflow Job 식별
SELECT
  job_id,
  result_state,
  COUNT(*) AS run_count,
  ROUND(AVG(TIMESTAMPDIFF(MINUTE, period_start_time, period_end_time)), 1) AS avg_duration_min
FROM system.lakeflow.job_run_timeline
WHERE period_start_time >= CURRENT_DATE() - INTERVAL 14 DAYS
GROUP BY 1, 2
HAVING result_state IN ('FAILED', 'TIMEDOUT') OR avg_duration_min > 60
ORDER BY run_count DESC;

-- 2. SQL Warehouse / Serverless에서 메모리 부족으로 Disk Spill(디스크 스필)을 유발한 비효율 쿼리 색출
SELECT
  executed_by,
  warehouse_id,
  ROUND(total_duration_ms / 1000.0, 2) AS duration_sec,
  ROUND(spilled_local_bytes / (1024.0 * 1024 * 1024), 2) AS spilled_gb,
  LEFT(statement_text, 120) AS query_snippet
FROM system.query.history
WHERE start_time >= CURRENT_DATE() - INTERVAL 7 DAYS
  AND spilled_local_bytes > 0
ORDER BY spilled_local_bytes DESC
LIMIT 20;
```

---

## 13. 워크스페이스 보안 관리 · Serverless 네트워크(NCC) · 인증 아키텍처

### 13.1 Service Principal + OAuth 2.0 M2M vs PAT 로테이션 및 권한 최소화

1. **OAuth 2.0 Machine-to-Machine (M2M) 인증 표준**:
   - 과거 개인 사용자(User)가 발급하던 **Personal Access Token(PAT)** 은 만료 관리가 어렵고 직원 퇴사 시 CI/CD 파이프라인이 중단되는 치명적 약점이 있습니다.
   - 현대 Databricks 자동화(GitHub Actions DABs 배포, Terraform, 외부 BI)에서는 반드시 **Service Principal** 을 생성하고 **OAuth M2M (`client_id` + `client_secret`)** 을 통해 수명이 짧은(Short-lived) OAuth 액세스 토큰을 동적으로 발급받아 인증해야 합니다.
   - Databricks CLI / GitHub Actions에서는 `DATABRICKS_CLIENT_ID` 와 `DATABRICKS_CLIENT_SECRET` 환경변수만 설정하면 자동으로 OAuth M2M 인증을 수행합니다.
2. **Account Admin vs Workspace Admin vs Metastore Admin 역할 분리**:
   - **Account Admin**: 워크스페이스 생성, 계정에 사용자/그룹(SCIM IdP 연동) 동기화, Metastore 생성, System Tables 스키마 활성화 담당.
   - **Metastore Admin**: 최상위 카탈로그 생성 및 계정 전역 거버넌스 위임(단, 원칙적으로 데이터 자체에 대한 무조건적 `SELECT` 권한은 자동 부여되지 않으며 소유권/명시적 `GRANT` 필요).
   - **Workspace Admin**: 특정 워크스페이스 내부의 클러스터 정책, IP Access List, Git Folders 설정, 워크스페이스 사용자 할당 관리.

### 13.2 IP Access Lists · PrivateLink · Network Connectivity Configuration (NCC) for Serverless Egress

Classic 컴퓨트는 고객 VPC/VNet 내부에서 실행되므로 기존 AWS PrivateLink / Azure Private Endpoint로 사내 DB나 방화벽이 걸린 S3/ADLS에 쉽게 접근할 수 있었습니다. 반면 **Serverless Compute Plane(Serverless SQL Warehouse, Serverless Jobs, Lakeflow Serverless)** 은 Databricks 관리 클라우드 계정에서 실행되므로 고객 사설 네트워크에 안전하게 도달하기 위한 전용 아키텍처가 필요합니다.

- **Network Connectivity Configuration (NCC)**:
  - Account Console에서 생성해 워크스페이스에 연결하는 **Serverless 전용 아웃바운드(Egress) 네트워크 제어 객체**입니다.
  - **2가지 핵심 보안 연결 방식 제공**:
    1. **Stable Egress Public IPs (고정 NAT 아웃바운드 IP)**: 고객사의 클라우드 스토리지 방화벽이나 외부 API 화이트리스트에 등록할 수 있도록 Databricks 리전별 고정 Serverless 송신 IP 목록을 할당합니다.
    2. **Private Endpoint Rules (PrivateLink / Azure Private Link)**: Serverless Compute Plane에서 고객 VPC 내부의 RDS/PostgreSQL, Kafka 브로커, 또는 프라이빗 S3/ADLS 버킷으로 **퍼블릭 인터넷을 전혀 거치지 않고 프라이빗 백본으로 직접 연결**합니다.
- **IP Access Lists (Ingress 제어)**:
  - 반대로 외부 사용자/CI 서버가 Databricks 워크스페이스 웹 UI와 REST API로 들어오는 인바운드(Ingress) 트래픽을 회사 VPN 및 CI Runner 공인 IP 대역으로만 제한합니다(Account/Workspace Admin이 설정).

> [!IMPORTANT]
> **시험 핵심 구분**:
> - 사용자/CI → Databricks 워크스페이스 접속 차단: **IP Access Lists** (또는 Front-end PrivateLink)
> - Serverless Compute → 고객의 사설 DB(Lakehouse Federation) / 방화벽이 걸린 S3·ADLS 스토리지 접근: **Network Connectivity Configuration (NCC)**!

---

## 14. Delta Sharing 히스토리(`WITH HISTORY`) · Open Sharing & 계정 거버넌스 운영 심화

### 14.1 Delta Sharing `WITH HISTORY` & Change Data Feed (CDF) 증분 공유 SQL Lab

기본 `ALTER SHARE ... ADD TABLE` 은 수신자(Recipient)에게 테이블의 **최신 스냅샷(Latest Snapshot)만** 읽기 전용으로 노출합니다. 만약 파트너사가 매일 전체 테이블을 다시 복사하지 않고 **어제 이후 변경된 행(`table_changes` CDF)만 증분 수집**하거나 Time Travel 조회를 해야 한다면 공유 시 **`WITH HISTORY`** 옵션을 반드시 명시해야 합니다.

```sql
-- 1. Share 생성 및 Time Travel / CDF 이력을 포함한 테이블 공유
CREATE SHARE IF NOT EXISTS partner_analytics_share
COMMENT 'B2B 파트너사용 일일 증분 매출 데이터 공유';

ALTER SHARE partner_analytics_share
  ADD TABLE prod.gold.daily_sales
  AS analytics.daily_sales          -- 수신자에게 노출될 별칭(내부 카탈로그/스키마 구조 은닉!)
  WITH HISTORY;                     -- Time Travel(VERSION AS OF) 및 CDF(table_changes) 허용!

-- 2. Open Sharing용 Recipient 생성 (Databricks 미사용 외부 파트너 → Bearer Token 발급)
CREATE RECIPIENT IF NOT EXISTS partner_acme_corp
COMMENT 'Power BI / Python Open Sharing 수신자';

-- 3. Recipient에 Share 접근 권한 부여
GRANT SELECT ON SHARE partner_analytics_share TO RECIPIENT partner_acme_corp;
```

- **보안 주의사항**: Open Sharing(Bearer Token 방식)으로 생성된 Recipient의 활성화 링크(`activation_url`)는 1회성으로만 다운로드 가능하며, 프로덕션 환경에서는 **IP Access List(수신자 IP 제한)** 와 **토큰 만료 주기(Token Lifetime)** 를 계정 설정에서 단축해 유출 리스크를 최소화해야 합니다. 반면 양쪽 모두 Unity Catalog를 쓰는 **D2D Sharing** 은 토큰 파일 교환 없이 글로벌 Metastore ID(`sharing_identifier`)만으로 자동 인증·암호화되므로 항상 D2D가 우선 권장됩니다.

### 14.2 계정 SCIM 프로비저닝 · 거버넌스 감사 체크리스트

- **Account-level SCIM Sync**: Okta, Microsoft Entra ID(Azure AD) 같은 기업 IdP(Identity Provider)를 개별 워크스페이스가 아니라 **Databricks Account Console** 에 SCIM으로 1회 연동해야 합니다. 이렇게 하면 퇴사자 발생 시 IdP에서 비활성화하는 즉시 모든 워크스페이스·Unity Catalog 권한·클러스터 접근이 중앙에서 자동 회수됩니다.
- **거버넌스 감사 최종 점검**: `hive_metastore` 레거시 테이블을 `SYNC` 로 이전 완료한 후에는 워크스페이스 설정에서 `hive_metastore` 신규 테이블 생성을 차단하고, 모든 팀이 **Unity Catalog 3-Level Namespace + Volumes + Managed Tables + Predictive Optimization + ABAC** 체계로 단일화되도록 강제하는 것이 엔터프라이즈 표준입니다.
