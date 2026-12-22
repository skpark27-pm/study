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
