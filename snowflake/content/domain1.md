# Domain 1: Snowflake Architecture, RBAC Governance & Security (25%)

> **핵심 목표**: Snowflake의 독보적 **3계층 탄력 분리 아키텍처(Cloud Services · Compute · Storage)**와 **Micro-partitions** 저장 원리, **Standard/Enterprise/Business Critical 에디션 및 Network/Key-Pair 보안**, **RBAC+DAC 하이브리드 모델(Managed Access · Secondary Roles · Future Grants)**, **Horizon 데이터 거버넌스(Masking · Row Access · Tagging · Access History)**, 그리고 **3대 캐시 & Query Profile 병목 진단**을 SQL 실습과 함께 완벽히 정복합니다.

---

## 1. 3계층 분리 아키텍처 · Micro-partitions & 에디션 보안

### 1.1 Shared-Disk와 Shared-Nothing의 장점을 결합한 3계층 아키텍처

전통적인 온프레미스 MPP(Shared-Nothing) 시스템은 디스크 용량을 늘리려면 컴퓨팅 노드도 함께 사야 했고, 스토리지를 공유하는 구형 Shared-Disk 시스템은 노드 간 I/O 경합이 심했습니다. Snowflake는 이를 완전히 분리된 3개 계층으로 해결했습니다.

| 계층 | 구성 요소 및 책임 | 확장 방식 및 과금 특징 | 시험 핵심 함정 |
| :--- | :--- | :--- | :--- |
| **1. Cloud Services Layer** ("두뇌") | 인증(SSO/MFA), 메타데이터 관리, SQL 파싱·옵티마이저(Pruning), 트랜잭션 ACID 조율, **Result Cache**, **Metadata Cache** | 멀티-AZ 상시 가용 관리형 서비스 | **일일 Compute 크레딧의 10%까지 무료!** 초과 사용분만 별도 청구 (단, Warehouse 없는 메타데이터 쿼리 남발 시 10% 초과 가능) |
| **2. Query Processing (Compute)** ("근육") | 독립적인 MPP 클러스터인 **Virtual Warehouses** (각 노드는 로컬 SSD 캐시 + RAM 보유) | 워크로드별 독립 **Scale Up (XS~6XL)** & **Scale Out (Multi-Cluster)** | 서로 다른 팀(BI vs ETL)의 Warehouse는 Storage를 공유해도 **Compute 자원 경합이 0%** |
| **3. Database Storage** ("저장소") | AWS S3 / Azure Blob / GCP Cloud Storage 위 **50~500MB(비압축 기준) 불변 컬럼형 Micro-partition** | 페타바이트급 자동 탄력 확장, 평균 3~5배 컬럼 압축 후 월별 TB 과금 | Time Travel + Fail-safe 히스토리 파티션도 저장 용량에 합산 과금됨 |

### 1.2 Micro-partitions (마이크로파티션) 동작 메커니즘

1. **자동 생성 & 불변성(Immutability)**: Snowflake에 데이터가 적재되면 별도 파티션 키를 주지 않아도 자동으로 50~500MB(비압축 기준, 압축 시 보통 수십 MB) 단위의 연속 컬럼형 파일(Micro-partition)로 분할 저장됩니다. 한 번 쓰인 Micro-partition은 **절대 수정되지 않으며**, 1개 행만 `UPDATE`/`DELETE`해도 해당 행이 속한 Micro-partition 전체를 새로 복사·작성(Copy-on-Write)하고 구 파티션은 Time Travel 이력으로 남깁니다.
2. **메타데이터 프루닝(Pruning)**: Cloud Services는 모든 Micro-partition의 각 컬럼별 **최솟값(Min), 최댓값(Max), Null 개수, Distinct 값 근사치**를 저장합니다. `WHERE order_date = '2026-12-20'` 쿼리가 오면 Min/Max 범위 밖의 99.9% Micro-partition을 아예 읽지 않고 건너뜁니다.

### 1.3 Snowflake Editions 기능 경계 (시험 최빈출 비교표)

| 기능 | Standard | Enterprise | Business Critical |
| :--- | :--- | :--- | :--- |
| **Time Travel 최대 보존 기간** | **최대 1일 (24시간)** | **최대 90일** (Permanent Table) | 최대 90일 |
| **Multi-Cluster Warehouse (Scale Out)** | 미지원 | **지원** | 지원 |
| **Materialized Views & Search Optimization** | 미지원 | **지원** | 지원 |
| **Dynamic Data Masking & Row Access Policy** | 미지원 | **지원** | 지원 |
| **AWS PrivateLink / Azure Private Link** | 미지원 | 미지원 | **지원** |
| **Tri-Secret Secure (고객 관리형 KMS CMK 결합)** | 미지원 | 미지원 | **지원** |
| **HIPAA / PCI-DSS / FedRAMP 규정 준수** | 미지원 | 부분(제한) | **지원** |
| **Database Failover / Replication Group 승격** | 읽기 복제만 | 읽기 복제만 | **자동 Failover 승격 지원** |

> **🎯 실전/시험 함정**: "의료(HIPAA) 데이터를 AWS PrivateLink 사설망으로 연결하고 고객 KMS 키(Tri-Secret Secure)로 암호화하며 Multi-Cluster Warehouse와 90일 Time Travel을 써야 한다" → **Business Critical Edition**이 정답입니다! (Enterprise에서는 PrivateLink와 Tri-Secret Secure가 불가합니다.)

### 1.4 Network Policy · Key-Pair Auth · OAuth & Tri-Secret Secure

```sql
-- 1) Account/User 수준 Network Policy: 사내 VPN/NAT IP만 허용
CREATE OR REPLACE NETWORK RULE corp_vpn_rule
  TYPE = IPV4
  VALUE_LIST = ('203.0.113.0/24', '198.51.100.42/32');

CREATE OR REPLACE NETWORK POLICY corp_access_policy
  ALLOWED_NETWORK_RULE_LIST = ('corp_vpn_rule')
  COMMENT = 'Allow only corporate VPN egress IPs';

ALTER ACCOUNT SET NETWORK_POLICY = corp_access_policy;
-- 주의: 특정 서비스 사용자에게만 User Policy를 지정하면 Account Policy를 덮어씀(Override)!

-- 2) 자동화 ETL 서비스 계정용 RSA Key-Pair 인증 설정 (MFA 우회 없이 안전)
ALTER USER svc_airflow_etl SET RSA_PUBLIC_KEY = 'MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8A...';
```

* **Tri-Secret Secure**: Snowflake가 관리하는 계층 키와 고객 클라우드 KMS(AWS KMS / Azure Key Vault / GCP Cloud KMS) 내 **고객 관리형 키(CMK)**를 결합해 이중 암호화 마스터 키를 구성합니다. 고객이 KMS 키를 비활성화하면 Snowflake조차 해당 계정 데이터를 해독할 수 없습니다.

---

## 2. RBAC · DAC · 객체 계층 & Secondary Roles

Snowflake의 접근 제어는 **RBAC(Role-Based Access Control)**와 **DAC(Discretionary Access Control — 객체 소유자가 타인에게 권한 부여 가능)**의 하이브리드 모델입니다.

### 2.1 System-Defined Roles 5대 역할 직무 분리

```
                  [ACCOUNTADMIN]  (결제, 계정 파라미터, 비상 통제 — 최소 인원만 MFA 필수!)
                 /              \
      [SECURITYADMIN]          [SYSADMIN]  (Warehouse, DB, Schema, Table 생성·관리)
            |                      ▲
       [USERADMIN]                 │ (모든 Custom Role은 반드시 SYSADMIN으로 롤업!)
     (User/Role 생성)       [CUSTOM_ENG_ROLE] / [CUSTOM_BI_ROLE]
                                   ▲
                               [PUBLIC]  (모든 사용자·역할에 자동 부여되는 기본 최하위 롤)
```

* **`USERADMIN`**: 사용자(`CREATE USER`)와 역할(`CREATE ROLE`) 생성 전용 (과거에는 `SECURITYADMIN`이 겸했으나 직무 분리 가능).
* **`SECURITYADMIN`**: 전역 `MANAGE GRANTS` 권한으로 객체 권한(`GRANT ... ON ...`) 부여 및 회수 관리.
* **`SYSADMIN`**: 모든 웨어하우스·데이터베이스·애플리케이션 객체의 생성과 유지보수. **황금률: 커스텀 역할을 만들면 반드시 `GRANT ROLE custom_role TO ROLE SYSADMIN;`을 실행해 고아 객체(Orphan Object)를 방지하세요!**
* **`ACCOUNTADMIN`**: 결제 정보, Resource Monitor, Reader Account, Replication/Failover 설정. 일상적인 테이블 생성이나 ETL 실행에 `ACCOUNTADMIN`을 사용하면 향후 권한 감사가 불가능해집니다.

### 2.2 Managed Access Schema · Secondary Roles · Future Grants

#### [실전 Lab] 엔터프라이즈 표준 보안 스키마 + Future Grants + Secondary Roles 구성

```sql
USE ROLE SYSADMIN;
CREATE DATABASE IF NOT EXISTS PROD_DW;

-- 1) Managed Access Schema: 객체 소유자라도 임의로 타 역할에 GRANT 불가! (중앙 RBAC 강제)
CREATE SCHEMA IF NOT EXISTS PROD_DW.FINANCE WITH MANAGED ACCESS;

USE ROLE SECURITYADMIN;
CREATE ROLE IF NOT EXISTS FIN_ANALYST;
CREATE ROLE IF NOT EXISTS FIN_ENGINEER;
GRANT ROLE FIN_ANALYST TO ROLE FIN_ENGINEER;
GRANT ROLE FIN_ENGINEER TO ROLE SYSADMIN;  -- 필수 롤업!

-- 2) 스키마 및 기존/미래 객체 권한 일괄 부여
GRANT USAGE ON DATABASE PROD_DW TO ROLE FIN_ANALYST;
GRANT USAGE ON SCHEMA PROD_DW.FINANCE TO ROLE FIN_ANALYST;
GRANT SELECT ON ALL TABLES IN SCHEMA PROD_DW.FINANCE TO ROLE FIN_ANALYST;
GRANT SELECT ON FUTURE TABLES IN SCHEMA PROD_DW.FINANCE TO ROLE FIN_ANALYST;

-- 3) 세션 내 다중 도메인 조인 시 Secondary Roles 활성화
-- Primary Role(객체 생성 소유권 결정)은 유지하면서 부여받은 모든 읽기 역할 합산!
USE ROLE FIN_ANALYST;
USE SECONDARY ROLES ALL;
SELECT f.*, m.campaign_name
FROM PROD_DW.FINANCE.REVENUE f
JOIN PROD_DW.MARKETING.CAMPAIGNS m ON f.campaign_id = m.id;
```

> **🎯 실전/시험 3대 권한 함정**:
> 1. **Managed Access Schema에서 `GRANT`를 누가 할 수 있는가?** 일반 스키마에서는 테이블 소유자(`OWNERSHIP`)가 아무 역할에나 `SELECT`를 줄 수 있지만, `WITH MANAGED ACCESS` 스키마에서는 오직 **스키마 소유자(Schema Owner) 또는 `SECURITYADMIN` (`MANAGE GRANTS`)**만 권한을 부여/회수할 수 있습니다.
> 2. **Future Grants 우선순위 충돌**: 같은 객체 유형(`TABLES`)에 대해 **Database 수준 Future Grant**와 **Schema 수준 Future Grant**가 모두 걸려 있다면, **Schema 수준 Future Grant가 Database 수준을 완전히 덮어씁니다(Override)**!
> 3. **Secondary Roles로 `CREATE TABLE` 하기**: `USE SECONDARY ROLES ALL;`을 켠 상태라도 **`CREATE` DDL 실행 시 소유권(Ownership)과 권한 검사는 오직 현재 Primary Role 1개만 사용**됩니다. Secondary Roles는 `SELECT`/`DML`/Warehouse 사용 권한만 확장합니다!

---

## 3. Snowflake Horizon 거버넌스 · 마스킹 & 컬럼 계보

**Snowflake Horizon**은 데이터 검색, 분류, 동적 마스킹, 행 수준 보안, 컬럼 계보 감사를 하나로 통합한 내장 거버넌스 스위트입니다.

### 3.1 Dynamic Data Masking Policy vs Row Access Policy

| 비교 기준 | Dynamic Data Masking Policy | Row Access Policy |
| :--- | :--- | :--- |
| **보호 단위** | **컬럼(Column)** 값 변형/마스킹 (`***`, SHA2 해시, 부분 노출) | **행(Row)** 단위 필터링 (특정 테넌트/리전 행 자체를 결과에서 숨김) |
| **적용 방식** | `ALTER TABLE ... MODIFY COLUMN col SET MASKING POLICY p` (또는 Tag-Based) | `ALTER TABLE ... ADD ROW ACCESS POLICY p ON (tenant_id)` |
| **계층 역할 평가** | **`IS_ROLE_IN_SESSION('FIN_PII')`** 사용 권장 (상위 롤 + Secondary Roles 인식) | 매핑 테이블(`JOIN` 또는 `EXISTS`)과 결합해 다중 테넌트 동적 제어 |
| **에디션 요구** | **Enterprise 이상** | **Enterprise 이상** |

#### [실전 Lab] Tag-Based Masking Policy + Row Access Policy 구현

```sql
USE ROLE SECURITYADMIN;

-- 1) 거버넌스 태그 생성 및 Dynamic Masking Policy 바인딩
CREATE OR REPLACE TAG gov_db.tags.pii_level ALLOWED_VALUES 'HIGH', 'LOW';

CREATE OR REPLACE MASKING POLICY gov_db.policies.email_mask AS (val STRING)
RETURNS STRING ->
  CASE
    -- IS_ROLE_IN_SESSION: Primary + Secondary + Role Hierarchy 모두 평가!
    WHEN IS_ROLE_IN_SESSION('PII_UNMASKED_ROLE') THEN val
    WHEN SYSTEM$GET_TAG_ON_CURRENT_COLUMN('gov_db.tags.pii_level') = 'LOW'
         THEN REGEXP_REPLACE(val, '^[^@]+', '***')
    ELSE '***MASKED***'
  END;

-- 태그에 마스킹 정책을 한 번만 연결하면 앞으로 태그가 붙는 모든 STRING 컬럼 자동 보호!
ALTER TAG gov_db.tags.pii_level SET MASKING POLICY gov_db.policies.email_mask;

-- 2) 테이블 컬럼에 태그 부착 (+ SYSTEM$CLASSIFY로 자동 PII 분류 후 태그 제안 가능)
ALTER TABLE prod_dw.crm.customers
  MODIFY COLUMN email SET TAG gov_db.tags.pii_level = 'LOW';

-- 3) Row Access Policy: 사용자 역할별 허용 국가 행만 반환 (매핑 테이블 활용)
CREATE OR REPLACE ROW ACCESS POLICY gov_db.policies.region_rap AS (country_code STRING)
RETURNS BOOLEAN ->
  IS_ROLE_IN_SESSION('GLOBAL_ADMIN')
  OR EXISTS (
    SELECT 1 FROM gov_db.policies.role_region_map m
    WHERE m.role_name = CURRENT_ROLE() AND m.allowed_country = country_code
  );

ALTER TABLE prod_dw.crm.customers
  ADD ROW ACCESS POLICY gov_db.policies.region_rap ON (country_code);
```

> **🎯 실전/시험 함정 (`CURRENT_ROLE()` vs `IS_ROLE_IN_SESSION()`)**: Masking Policy 내부에 `CURRENT_ROLE() = 'PII_ADMIN'`이라고 하드코딩하면, `PII_ADMIN`을 상속받은 상위 역할이나 `USE SECONDARY ROLES ALL`로 접속한 사용자까지 마스킹되어 버립니다. 반드시 **`IS_ROLE_IN_SESSION('PII_ADMIN')`**을 사용해야 역할 계층과 Secondary Roles가 정상 작동합니다! (또한 직접 컬럼에 건 Masking Policy가 Tag-Based Policy보다 우선합니다.)

### 3.2 자동 민감 데이터 분류(`SYSTEM$CLASSIFY`) & `ACCESS_HISTORY` 계보

* **Data Classification (`CALL SYSTEM$CLASSIFY('schema.table', {'auto_tag': true})`)**: Snowflake가 컬럼명과 샘플 값 패턴을 분석해 `SEMANTIC_CATEGORY`(EMAIL, PHONE, SSN 등)와 `PRIVACY_CATEGORY`(IDENTIFIER, QUASI_IDENTIFIER) 시스템 태그를 자동 제안·부착합니다.
* **`SNOWFLAKE.ACCOUNT_USAGE.ACCESS_HISTORY`**:
  - `DIRECT_OBJECTS_ACCESSED`: 사용자가 쿼리에서 직접 호출한 뷰/테이블.
  - `BASE_OBJECTS_ACCESSED`: 뷰가 중첩되어 있어도 실제로 읽힌 근원 물리 테이블 및 컬럼 목록!
  - `OBJECTS_MODIFIED`: `CTAS`, `INSERT INTO ... SELECT`, `COPY INTO`로 데이터가 기록된 타깃 테이블·컬럼 목록(End-to-End Column Lineage 감사).

---

## 4. 3대 캐시 계층 & Query Profile 병목 진단

Snowflake는 비용(크레딧)과 지연을 줄이기 위해 서로 다른 계층에 **3가지 캐시**를 유지합니다. 각각의 **저장 위치, 과금 여부, 무효화 조건**을 완벽히 구분해야 합니다.

### 4.1 3대 캐시 계층 완전 비교

| 캐시 계층 | 저장 위치 | Warehouse 필요 및 과금 | TTL / 유지 조건 | 무효화(Miss) 조건 (시험 함정!) |
| :--- | :--- | :--- | :--- | :--- |
| **1. Metadata Cache** | Cloud Services 계층 | **불필요 (0 크레딧)** | 테이블 변경 시 자동 최신 갱신 | `COUNT(*)`/`MIN`/`MAX` 외 실제 행 데이터 필터링(`WHERE col = 'A'`)이 들어가면 Warehouse 필요 |
| **2. Result Cache (Query Result)** | Cloud Services 계층 | **불필요 (0 크레딧)** | **24시간** (동일 쿼리 재실행 시 24h 타이머 최대 31일까지 연장) | • 기저 테이블 데이터 단 1행이라도 DML 변경<br>• **비결정 함수(`CURRENT_TIMESTAMP()`, `RANDOM()`) 포함**<br>• SQL 텍스트/역할 권한 불일치<br>• `ALTER SESSION SET USE_CACHED_RESULT = FALSE` |
| **3. Warehouse Cache (Local Disk SSD)** | Virtual Warehouse 로컬 NVMe SSD | **필요 (컴퓨팅 과금)** | **Warehouse가 Running 상태인 동안만 유지** | • **Warehouse가 `SUSPENDED` 되는 즉시 100% 소멸!**<br>• 다른 대형 쿼리가 SSD 공간을 덮어씀 (LRU 축출) |

### 4.2 Query Profile 병목 진단 & 대응 치트 시트

느린 쿼리를 만났을 때 Snowsight **Query Profile**에서 가장 먼저 확인해야 할 4대 지표입니다:

1. **`Bytes spilled to local storage` / `Bytes spilled to remote storage`**:
   - 연산자(Join, Sort, Window, Aggregate)가 Warehouse 노드의 RAM을 초과해 로컬 SSD나 심지어 원격 S3(`remote storage`)로 임시 데이터를 내보내고 다시 읽는 최악의 병목입니다.
   - **해결**: Warehouse **Scale Up** (S→M→L로 노드당 RAM 2배 확장), `MAX_CONCURRENCY_LEVEL` 하향, 또는 쿼리 조인 순서/필터 개선(불필요한 컬럼 조기 제거). *(주의: Multi-Cluster Scale Out으로는 단일 쿼리 Spilling을 해결할 수 없습니다!)*
2. **`Queued (Overload)` 시간 비율 높음**:
   - 동시 실행 요청이 `MAX_CONCURRENCY_LEVEL`을 초과해 대기 중입니다.
   - **해결**: **Multi-Cluster Warehouse Scale Out** (`MAX_CLUSTER_COUNT` 증가, `STANDARD` 정책).
3. **`Partitions scanned` vs `Partitions total` 비율 높음 (예: 9,800 / 10,000)**:
   - 파티션 프루닝이 전혀 작동하지 않는 풀 스캔 상태입니다.
   - **해결**: `WHERE` 절 컬럼을 `TO_CHAR(dt)`처럼 함수로 감싸지 말고 원본 컬럼 비교 유지, **Clustering Key** 또는 단건 조회 시 **Search Optimization Service(SOS)** 적용.
4. **`Exploding Join` (조인 출력 행 수가 입력보다 수백 배 폭증)**:
   - 조인 키 중복(M:N 카테시안 곱)이나 조인 조건 누락. **사전 점검 시 `EXPLAIN` (0 크레딧)으로 실행 계획을 먼저 확인**하고, 사후 분석 시 `SELECT * FROM TABLE(GET_QUERY_OPERATOR_STATS(LAST_QUERY_ID()))`로 어느 노드가 행을 폭발시켰는지 추적합니다.

---

## 5. Domain 1 실전 시험 함정 요약 6선

1. **커스텀 역할 `DATA_ENG`를 만들어 테이블을 생성했는데 `SYSADMIN`이 해당 테이블을 보거나 관리할 수 없다** → 커스텀 역할을 **`SYSADMIN`에 롤업(`GRANT ROLE DATA_ENG TO ROLE SYSADMIN`)**하지 않았기 때문입니다.
2. **일반 스키마에서 개발자가 자신이 만든 민감 테이블의 `SELECT` 권한을 타 팀 역할에 마음대로 부여해 버렸다** → 스키마를 **`WITH MANAGED ACCESS`**로 생성해 중앙 `SECURITYADMIN`/스키마 소유자만 권한을 관리하도록 통제해야 합니다.
3. **테이블 데이터는 전혀 안 바뀌었는데 5분 전 실행한 동일한 BI SQL이 Result Cache를 타지 않고 Warehouse를 깨웠다** → 쿼리 안에 **`CURRENT_TIMESTAMP()`** 또는 `UUID_STRING()` 같은 비결정 함수가 포함되어 있는지 확인하세요 (`CURRENT_DATE()`는 일부 조건하 최적화되지만 `CURRENT_TIMESTAMP()`는 매초 변해 캐시 미스).
4. **Query Profile을 보니 `Bytes spilled to remote storage`가 120GB 발생했다. 아키텍트가 Multi-Cluster Max를 1→5로 늘렸는데도 쿼리 속도가 똑같다** → 단일 쿼리는 클러스터 1개 안에서만 실행되므로 Scale Out은 효과가 없습니다! **Warehouse 크기를 Scale Up** 해야 합니다.
5. **HIPAA 규제 환경에서 AWS PrivateLink와 Tri-Secret Secure(CMK)가 필요한데 Enterprise 에디션을 선택했다** → 두 기능 모두 **Business Critical Edition 이상** 전용입니다.
6. **Masking Policy에서 `CURRENT_ROLE() = 'HR_MGR'`로 조건을 걸었더니 `SYSADMIN`이나 Secondary Role 사용자의 데이터까지 마스킹되었다** → 역할 계층과 Secondary Roles를 모두 인식하는 **`IS_ROLE_IN_SESSION('HR_MGR')`**로 작성해야 합니다.


---

## 6. 심화 실전 Lab: Query Profile SQL 감사 & 인증/네트워크 거버넌스

Snowsight UI를 열 수 없는 CI/CD 자동화나 주간 성능 리뷰에서도 SQL만으로 무거운 쿼리와 보안 설정을 일괄 감사할 수 있습니다.

### 6.1 `GET_QUERY_OPERATOR_STATS` + `ACCOUNT_USAGE.QUERY_HISTORY` 병목 TOP-10 추출

```sql
-- 1) 최근 7일간 Remote Storage Spilling이 가장 심한 쿼리 TOP 10 감사 (Scale Up 대상 발굴!)
SELECT
    query_id,
    warehouse_name,
    warehouse_size,
    user_name,
    ROUND(execution_time / 1000, 1) AS exec_sec,
    ROUND(bytes_spilled_to_local_storage / POWER(1024, 3), 2) AS local_spill_gb,
    ROUND(bytes_spilled_to_remote_storage / POWER(1024, 3), 2) AS remote_spill_gb,
    partitions_scanned,
    partitions_total,
    LEFT(query_text, 120) AS sql_preview
FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY
WHERE start_time >= DATEADD('day', -7, CURRENT_TIMESTAMP())
  AND bytes_spilled_to_remote_storage > 0
ORDER BY bytes_spilled_to_remote_storage DESC
LIMIT 10;

-- 2) 특정 문제 쿼리의 연산자(Operator)별 Spilling 및 카디널리티 폭발 추적
SELECT
    operator_id,
    operator_type,
    operator_statistics:input_rows::NUMBER AS in_rows,
    operator_statistics:output_rows::NUMBER AS out_rows,
    operator_statistics:spilling:bytes_spilled_remote_storage::NUMBER AS remote_spill_bytes
FROM TABLE(GET_QUERY_OPERATOR_STATS('01b8c1d2-0001-9999-0000-000000abcdef'))
ORDER BY operator_id;
```

### 6.2 `AUTHENTICATION POLICY` & MFA/Workload Identity 강제 패턴

| 인증 시나리오 | 권장 방식 | 시험 주의점 |
| :--- | :--- | :--- |
| **사람(분석가/관리자) 대화형 접속** | SAML 2.0 SSO + Okta/Entra ID MFA (또는 Snowflake Duo MFA) | `ACCOUNTADMIN` 역할 사용자에게 MFA 미설정은 중대한 보안 감사 지적 사항 |
| **ETL/BI 서비스 계정 (Airflow/dbt/Tableau)** | **RSA Key-Pair Auth** 또는 **OAuth 2.0** (Workload Identity) | `AUTHENTICATION POLICY`로 서비스 계정 타입(`TYPE = SERVICE`) 지정 시 패스워드 로그인 차단 가능 |
| **사설망 전용 엔터프라이즈 접속** | **AWS PrivateLink / Azure Private Link** + Network Policy | Business Critical 이상 필수; 퍼블릭 인터넷 경로 우회 차단용 `BLOCKED_IP_LIST` (`0.0.0.0/0` 차단 + PrivateLink 허용) 구성 |


### 6.3 PrivateLink + Tri-Secret Secure 엔터프라이즈 점검 명령

```sql
-- 1) 현재 계정에서 PrivateLink(Business Critical) 엔드포인트 구성 정보 확인
SELECT SYSTEM$GET_PRIVATELINK_CONFIG();

-- 2) Snowflake가 아웃바운드/인바운드 연결 시 허용할 IP 목록 확인
SELECT SYSTEM$WHITELIST();
```
* **아키텍트 체크**: `SYSTEM$WHITELIST()` 반환 호스트를 방화벽에만 여는 것과 **AWS PrivateLink**를 쓰는 것은 완전히 다릅니다. PrivateLink는 트래픽이 AWS 내부 백본(`*.privatelink.snowflakecomputing.com`)만 타도록 격리하며, 반드시 **Business Critical Edition** 이상에서만 활성화됩니다.
