# 📖 Snowflake SnowPro Core & Architect 대백과 용어사전

> **Snowflake SnowPro Core (COF-C02) 및 Data Cloud Architect (ADA-C01) 전 도메인 핵심 아키텍처·캐시·RBAC·성능 튜닝·파이프라인·Snowpark·CDP·공유·Iceberg·Cortex AI 개념 76선을 정의 → 동작 원리 → 실전/시험 함정 순서로 총망라한 대백과 사전입니다.**

---

## 제1장. 3계층 아키텍처 · 보안 · 거버넌스 · 캐시 (Domain 1)

### 1.1 Cloud Services Layer (클라우드 서비스 계층)
- **핵심 정의**: Snowflake 3계층 아키텍처의 "두뇌"로 인증, 인프라 관리, 메타데이터, SQL 파싱·옵티마이저(Pruning), 트랜잭션 ACID, Result/Metadata Cache를 담당하는 멀티-AZ 관리형 계층입니다.
- **동작 원리**: Virtual Warehouse 없이도 메타데이터 통계 조회 및 Result Cache 응답을 수행하며, 일일 총 Compute 크레딧 사용량의 **10%까지는 무료**로 제공됩니다.
- **실전/시험 함정**: Warehouse를 거의 쓰지 않고 `SHOW`/`DESCRIBE`나 정보 스키마/메타데이터 쿼리만 과도하게 호출하면 일일 10% 무료 한도를 넘어 Cloud Services 별도 크레딧이 청구될 수 있습니다.

### 1.2 Virtual Warehouses (컴퓨팅 계층)
- **핵심 정의**: 중앙 스토리지를 공유하되 서로 Compute 자원을 전혀 경합하지 않고 독립적으로 실행·확장되는 탄력적 MPP 컴퓨팅 클러스터입니다.
- **동작 원리**: X-Small(1노드, 1크레딧/h)부터 6X-Large(512노드, 512크레딧/h)까지 단계마다 자원이 2배씩 증가하며 각 노드가 로컬 SSD 캐시와 RAM을 보유합니다.
- **실전/시험 함정**: BI 팀과 ETL 팀에 별도 Warehouse를 분리하면 Storage 데이터는 공유하면서도 ETL 부하가 BI 대시보드 속도에 전혀 영향을 주지 않습니다.

### 1.3 Micro-partitions (마이크로파티션)
- **핵심 정의**: Snowflake 스토리지 계층에 데이터가 저장될 때 자동 생성되는 **50~500MB(비압축 기준) 크기의 불변(Immutable) 컬럼형 저장 단위**입니다.
- **동작 원리**: 각 컬럼의 Min/Max·Null·Distinct 메타데이터를 Cloud Services가 유지해 쿼리 `WHERE` 조건에 맞지 않는 파티션을 완전히 건너뛰고(Pruning) 압축 컬럼만 읽습니다.
- **실전/시험 함정**: 불변 구조이므로 단 1행만 `UPDATE`/`DELETE`해도 해당 Micro-partition 전체가 Copy-on-Write로 새 파일로 재작성되며 구 파일은 Time Travel 이력으로 남습니다.

### 1.4 Snowflake Editions (Standard · Enterprise · Business Critical · VPS)
- **핵심 정의**: 보안 규제, 비즈니스 연속성(DR), 탄력 확장 및 거버넌스 기능 수준에 따라 구분되는 Snowflake 4대 계정 에디션입니다.
- **동작 원리**: **Enterprise**는 90일 Time Travel·Multi-Cluster·MV·Masking·SOS를 추가하며, **Business Critical**은 HIPAA/PCI-DSS·AWS PrivateLink·Tri-Secret Secure·Failover Group을 제공합니다.
- **실전/시험 함정**: Standard 에디션에서는 Time Travel이 최대 **1일(24시간)**로 고정되며 Multi-Cluster Warehouse와 Dynamic Data Masking을 쓸 수 없습니다.

### 1.5 Tri-Secret Secure
- **핵심 정의**: Business Critical 이상 에디션에서 Snowflake 관리 키와 고객 클라우드 KMS(AWS/Azure/GCP)의 **고객 관리형 키(CMK)**를 결합해 데이터를 이중 암호화하는 보안 기능입니다.
- **동작 원리**: 고객이 자신의 KMS 키 접근을 철회하면 Snowflake 관리자조차 해당 계정의 저장 데이터를 복호화할 수 없는 암호학적 Kill Switch를 제공합니다.
- **실전/시험 함정**: Enterprise 이하 에디션에서는 지원되지 않으며, Business Critical 계정 생성 후 지원팀/API 활성화를 통해 KMS ARN을 등록합니다.

### 1.6 Network Policy & Network Rules
- **핵심 정의**: 계정(`ACCOUNT`) 또는 특정 사용자(`USER`) 단위로 허용/차단할 IPv4 CIDR 또는 PrivateLink 엔드포인트 경계를 강제하는 네트워크 방화벽 정책입니다.
- **동작 원리**: `CREATE NETWORK RULE`로 IP 목록을 정의하고 `NETWORK POLICY`에 연결해 계정 전체나 특정 서비스 계정 접속을 제한합니다.
- **실전/시험 함정**: 특정 사용자에게 User 수준 Network Policy가 적용되어 있으면 **Account 수준 Network Policy를 덮어쓰기(Override)** 합니다.

### 1.7 Key-Pair Authentication (RSA 2048-bit)
- **핵심 정의**: ETL 파이프라인·Airflow·dbt·Snowpark CLI 같은 비대화형 서비스 계정이 비밀번호나 MFA 프롬프트 없이 안전하게 인증하는 공개키 암호 방식입니다.
- **동작 원리**: 사용자가 개인키를 보관하고 `ALTER USER ... SET RSA_PUBLIC_KEY = '...'`로 공개키를 등록해 JWT 서명으로 로그인합니다.
- **실전/시험 함정**: 사람 사용자에게 MFA가 강제된 환경에서 자동화 서비스 계정에 비밀번호 인증을 쓰면 접속이 차단되므로 반드시 Key-Pair 또는 OAuth를 써야 합니다.

### 1.8 System-Defined Roles (`ACCOUNTADMIN` · `SECURITYADMIN` · `SYSADMIN` · `USERADMIN` · `PUBLIC`)
- **핵심 정의**: Snowflake 계정에 기본 내장된 5대 직무 분리 RBAC 역할 계층입니다.
- **동작 원리**: 사용자/역할 생성(`USERADMIN`) → 권한 부여(`SECURITYADMIN`) → 웨어하우스/DB 관리(`SYSADMIN`) → 결제/계정 설정(`ACCOUNTADMIN`) 순으로 책임을 분리합니다.
- **실전/시험 함정**: 커스텀 역할을 만든 뒤 **`SYSADMIN`에 롤업(`GRANT ROLE custom TO ROLE SYSADMIN`)**하지 않으면 `SYSADMIN`이 해당 역할이 만든 객체를 관리할 수 없는 고아 객체가 됩니다.

### 1.9 Managed Access Schema (`WITH MANAGED ACCESS`)
- **핵심 정의**: 일반 스키마의 분산형 DAC(객체 소유자가 임의로 권한 공유)를 차단하고 중앙 보안 관리자만 권한을 부여하도록 잠그는 보안 스키마 옵션입니다.
- **동작 원리**: 테이블을 만든 개발자(`OWNERSHIP`)라도 타 역할에 `GRANT SELECT`를 할 수 없으며, 오직 **스키마 소유자 또는 `SECURITYADMIN`(`MANAGE GRANTS`)**만 권한을 관리합니다.
- **실전/시험 함정**: 엄격한 RBAC 중앙 통제와 권한 감사가 필요한 프로덕션 스키마에는 반드시 `WITH MANAGED ACCESS`를 지정해야 합니다.

### 1.10 Secondary Roles (`USE SECONDARY ROLES ALL`)
- **핵심 정의**: 세션의 주 역할(Primary Role)은 유지한 채 해당 사용자에게 부여된 다른 모든 역할의 **읽기/조회 권한을 한 세션에서 합산**해 쓰는 기능입니다.
- **동작 원리**: `USE SECONDARY ROLES ALL;` 실행 후 재무·마케팅·물류 스키마를 한 쿼리에서 조인할 수 있습니다.
- **실전/시험 함정**: `CREATE TABLE` 등 객체 생성 DDL 시 소유권(`OWNERSHIP`)과 생성 권한 검사는 **오직 Primary Role 1개만 사용**되며 Secondary Roles는 DDL에 적용되지 않습니다.

### 1.11 Future Grants (`ON FUTURE TABLES/VIEWS`)
- **핵심 정의**: 특정 스키마나 데이터베이스에 향후 새로 생성(`CREATE OR REPLACE` 포함)될 객체에 대해 자동으로 권한이 승계되도록 미리 선언하는 규칙입니다.
- **동작 원리**: `GRANT SELECT ON FUTURE TABLES IN SCHEMA s TO ROLE r;`를 걸어두면 dbt/ETL이 매일 테이블을 교체 생성해도 BI 역할 권한이 끊기지 않습니다.
- **실전/시험 함정**: 동일 객체 유형에 대해 Database 수준과 Schema 수준에 Future Grant가 모두 존재하면 **Schema 수준 Future Grant가 Database 수준을 우선 대체**합니다.

### 1.12 Dynamic Data Masking Policy (`IS_ROLE_IN_SESSION`)
- **핵심 정의**: 데이터 사본을 복제하지 않고 쿼리 실행 시점에 호출자 역할에 따라 민감 컬럼 값을 동적으로 가림(`***`/해시) 또는 노출하는 컬럼 수준 보안 정책입니다.
- **동작 원리**: Enterprise 이상에서 지원되며 `MASKING POLICY` 내부에서 `IS_ROLE_IN_SESSION('ROLE')`를 사용해 역할 계층과 Secondary Roles를 일괄 평가합니다.
- **실전/시험 함정**: `CURRENT_ROLE() = 'HR_PII'`로 단순 비교하면 상위 롤이나 Secondary Role 접속자까지 마스킹되는 오류가 발생하므로 반드시 `IS_ROLE_IN_SESSION()`을 쓰세요.

### 1.13 Row Access Policy (RAP)
- **핵심 정의**: 테이블이나 뷰에 바인딩되어 현재 사용자의 역할/세션 컨텍스트에 허용된 **행(Row)만 동적으로 필터링**해 반환하는 행 수준 보안 정책입니다.
- **동작 원리**: 보통 사용자 역할-테넌트(또는 국가) 매핑 테이블과 `EXISTS` 조인해 멀티테넌트 단일 테이블 격리를 구현합니다.
- **실전/시험 함정**: 직접 컬럼/행에 건 정책과 태그 기반 정책이 함께 있으면 **직접(Direct) 정책**이 우선하며, RAP 적용 테이블 위에 일부 성능 기능(SOS 등) 제약이 있을 수 있습니다.

### 1.14 Object Tagging & Tag-Based Masking (`SYSTEM$CLASSIFY`)
- **핵심 정의**: 테이블·컬럼에 메타데이터 분류 태그(`PII=HIGH`)를 붙이고, 그 태그 자체에 Masking Policy를 바인딩해 수천 개 컬럼에 정책을 자동 상속시키는 거버넌스 패턴입니다.
- **동작 원리**: `SYSTEM$CLASSIFY`로 자동 PII 분류 후 태그를 부착하면 태그에 연결된 마스킹 정책이 즉시 모든 해당 컬럼에 자동 적용됩니다.
- **실전/시험 함정**: 컬럼에 직접 적용된 Masking Policy가 있는 경우 Tag-Based Masking Policy보다 직접 정책이 우선 적용됩니다.

### 1.15 `ACCESS_HISTORY` (Column-Level Lineage)
- **핵심 정의**: `SNOWFLAKE.ACCOUNT_USAGE.ACCESS_HISTORY` 뷰를 통해 누가 어떤 원본 테이블·컬럼을 읽고(`BASE_OBJECTS_ACCESSED`) 어디에 썼는지(`OBJECTS_MODIFIED`) 추적하는 감사 뷰입니다.
- **동작 원리**: 중첩된 뷰나 `SELECT *` 뒤에 숨겨진 실제 물리 기반 컬럼까지 JSON 배열로 기록해 엔드투엔드 컬럼 계보를 제공합니다.
- **실전/시험 함정**: `ACCOUNT_USAGE` 스키마에 속하므로 최대 45분~3시간의 반영 지연이 있으며 Enterprise 이상에서 전체 컬럼 계보가 제공됩니다.

### 1.16 Metadata Cache
- **핵심 정의**: Cloud Services 계층에 저장된 Micro-partition 통계(행 수, Min/Max 값)만으로 **`COUNT(*)`, `MIN`, `MAX`** 같은 단순 메타데이터 질의를 **Warehouse 0크레딧**으로 즉시 응답하는 캐시입니다.
- **동작 원리**: 테이블에 `WHERE` 행 필터링이나 표현식이 없으면 스토리지나 컴퓨팅 노드를 전혀 깨우지 않고 0.1초 내 결과를 반환합니다.
- **실전/시험 함정**: `SELECT COUNT(*) FROM t WHERE status = 'PAID'`처럼 `WHERE` 조건이 붙으면 더 이상 Metadata Cache만으로 답할 수 없어 Warehouse가 실행됩니다.

### 1.17 Result Cache (24-Hour Query Result Cache)
- **핵심 정의**: 동일한 SQL 쿼리가 **24시간 이내** 재실행되고 기저 테이블 데이터가 변하지 않았을 때 **Cloud Services에서 Warehouse 0크레딧**으로 즉시 결과를 돌려주는 캐시입니다.
- **동작 원리**: 재사용될 때마다 TTL 24시간이 갱신되어 최대 31일까지 유지되며, Warehouse가 `SUSPENDED` 상태여도 깨어나지 않습니다.
- **실전/시험 함정**: 기저 테이블 단 1행 DML 변경, **`CURRENT_TIMESTAMP()`/`RANDOM()` 같은 비결정 함수 포함**, SQL 텍스트 공백/대소문자 차이, 역할 권한 불일치 시 캐시가 빗나갑니다.

### 1.18 Warehouse Cache (Local Disk SSD Cache)
- **핵심 정의**: Virtual Warehouse가 실행 중일 때 S3/Blob에서 읽어온 Micro-partition의 압축 컬럼 데이터를 **각 컴퓨팅 노드의 로컬 NVMe SSD**에 캐싱하는 계층입니다.
- **동작 원리**: 동일 테이블을 다른 필터/집계 조건으로 반복 조회할 때 원격 스토리지 네트워크 I/O를 건너뛰어 쿼리 속도를 높입니다.
- **실전/시험 함정**: Warehouse가 **`SUSPENDED` 되는 순간 로컬 SSD 캐시는 100% 즉시 소멸**됩니다. 과도하게 짧은 `AUTO_SUSPEND`(예: 5초)는 캐시 히트율을 파괴합니다.

### 1.19 Query Profile & Memory Spilling (`Local` / `Remote`)
- **핵심 정의**: 실행된 쿼리의 연산자별 시간, 파티션 프루닝 비율, 조인 폭발, 그리고 **RAM 부족으로 디스크/원격 S3로 넘치는 Spilling**을 시각화하는 진단 도구입니다.
- **동작 원리**: `Bytes spilled to remote storage`가 크면 메모리 고갈로 극심한 I/O 병목이 발생 중임을 의미합니다.
- **실전/시험 함정**: **Remote Spilling**은 동시성을 늘리는 Scale Out으로 절대 해결되지 않으며 반드시 **Warehouse Scale Up** 또는 `MAX_CONCURRENCY_LEVEL` 하향으로 풀어야 합니다.

### 1.20 `EXPLAIN` & `GET_QUERY_OPERATOR_STATS`
- **핵심 정의**: 쿼리를 실제 실행하지 않고 논리/물리 실행 계획을 0크레딧으로 미리 확인하는 **`EXPLAIN`**과, 실행 후 연산자 통계를 SQL로 조회하는 **`GET_QUERY_OPERATOR_STATS`** 함수입니다.
- **동작 원리**: `EXPLAIN`은 Cloud Services만 사용하여 예상 조인 순서와 파티션 프루닝(`partitionsTotal` vs `partitionsAssigned`)을 보여줍니다.
- **실전/시험 함정**: `EXPLAIN` 출력은 실제 데이터 행을 반환하지 않으며 컴퓨팅 크레딧을 전혀 소모하지 않습니다.

---

## 제2장. 가상 웨어하우스 · 성능 튜닝 · FinOps (Domain 2)

### 2.1 Scale Up vs Scale Out (Multi-Cluster Warehouse)
- **핵심 정의**: 단일 대형 쿼리 속도와 메모리 확보를 위해 클러스터 크기를 키우는 **Scale Up(XS→6XL)**과, 동시 접속자 큐잉 해소를 위해 클러스터 개수를 늘리는 **Scale Out** 전략입니다.
- **동작 원리**: Scale Up은 단계당 컴퓨팅/RAM을 2배로 늘리고, Multi-Cluster Scale Out(Enterprise+)은 동일 크기 클러스터를 최대 10개 이상 자동 복제합니다.
- **실전/시험 함정**: BI 사용자 300명 동시 접속 **`Queued` 대기**는 Scale Up이 아니라 **Multi-Cluster Scale Out**이 정답이고, 단일 거대 ETL **Spilling**은 **Scale Up**이 정답입니다.

### 2.2 Multi-Cluster Scaling Policy (`STANDARD` vs `ECONOMY`)
- **핵심 정의**: Auto-scale Multi-Cluster Warehouse가 추가 클러스터를 언제 띄우고 언제 줄일지 결정하는 두 가지 스케일링 정책입니다.
- **동작 원리**: **`STANDARD`**는 쿼리 대기 징후 즉시 클러스터를 추가해 지연을 최소화하고, **`ECONOMY`**는 기존 클러스터가 최소 **6분 이상** 바쁠 만큼 부하가 누적될 때만 추가해 크레딧을 절약합니다.
- **실전/시험 함정**: `MIN_CLUSTER_COUNT = MAX_CLUSTER_COUNT`(Maximized 모드) 상태에서는 두 정책 모두 클러스터 수를 동적 증감하지 않습니다.

### 2.3 `MAX_CONCURRENCY_LEVEL` & `STATEMENT_TIMEOUT_IN_SECONDS`
- **핵심 정의**: 클러스터당 동시 실행 SQL 수를 제어해 쿼리당 RAM 할당량을 조절하는 `MAX_CONCURRENCY_LEVEL`(기본 8)과 폭주 쿼리 강제 종료 타임아웃(기본 48시간)입니다.
- **동작 원리**: 값을 8→4로 낮추면 쿼리당 가용 메모리가 2배로 늘어 Spilling이 감소하고, 타임아웃을 1시간(3600s)으로 제한하면 무한 카테시안 조인 비용 사고를 막습니다.
- **실전/시험 함정**: 타임아웃 기본값이 **48시간(172,800초)**이므로 프로덕션 Warehouse/계정에는 반드시 더 짧은 가드레일 값을 설정해야 합니다.

### 2.4 Snowpark-Optimized Warehouse (`MEMORY_16X`)
- **핵심 정의**: 일반 Standard Warehouse 대비 **노드당 16배 큰 RAM 및 확장 로컬 캐시**를 제공하는 메모리 집약형 전용 Warehouse 유형입니다.
- **동작 원리**: `WAREHOUSE_TYPE = 'SNOWPARK-OPTIMIZED'`로 생성(최소 크기 Medium)하며 대규모 Python ML 학습 및 인메모리 데이터 프레임 OOM을 방지합니다.
- **실전/시험 함정**: 시간당 크레딧 소모가 일반 Warehouse보다 크므로 일반 SQL/BI 쿼리용으로 쓰면 비용이 낭비됩니다.

### 2.5 Automatic Clustering & `SYSTEM$CLUSTERING_INFORMATION`
- **핵심 정의**: 수 테라바이트 이상 대용량 테이블에서 `CLUSTER BY` 키를 기준으로 백그라운드 Micro-partition 물리 정렬을 유지해 **범위 스캔 프루닝**을 극대화하는 기능입니다.
- **동작 원리**: `SYSTEM$CLUSTERING_INFORMATION`으로 `average_depth`(1에 가까울수록 최적)와 `average_overlaps`를 진단한 뒤 Serverless 컴퓨팅으로 자동 재정렬합니다.
- **실전/시험 함정**: UUID나 밀리초 `TIMESTAMP`처럼 카디널리티가 극단적으로 높은 컬럼을 그대로 Clustering Key로 지정하면 재클러스터링 비용만 폭증하므로 `TO_DATE()` 등으로 잘라 써야 합니다.

### 2.6 Search Optimization Service (SOS)
- **핵심 정의**: 수억~수십억 행 대형 테이블에서 고카디널리티 **단건 점 조회(`=`, `IN`), `LIKE '%str%'`, `VARIANT` 필드, `GEOGRAPHY` 교차** 쿼리를 초고속 가속하는 Enterprise+ 서비스입니다.
- **동작 원리**: 테이블 외부에 별도의 Search Access Path 자료구조를 Serverless로 유지해 불필요한 Micro-partition 스캔을 건너뜁니다.
- **실전/시험 함정**: 범위 스캔 집계(`BETWEEN` + `SUM`)는 **Clustering Key**, 특정 주문번호 1건 점 조회(`=`, `IN`, 부분문자열)는 **SOS**가 정답입니다.

### 2.7 Query Acceleration Service (QAS)
- **핵심 정의**: 평상시엔 소형 Warehouse로 저렴하게 운영하다가 간헐적으로 들어오는 **초대형 Ad-hoc 스캔/필터 쿼리만 서버리스 컴퓨팅 풀로 동적 오프로드**해 가속하는 기능입니다.
- **동작 원리**: `SYSTEM$ESTIMATE_QUERY_ACCELERATION`으로 수혜 여부를 미리 확인한 뒤 `ENABLE_QUERY_ACCELERATION = TRUE`와 `MAX_SCALE_FACTOR` 상한을 지정합니다.
- **실전/시험 함정**: 모든 쿼리가 항상 무거운 전용 ETL Warehouse에는 QAS보다 Warehouse 자체를 Scale Up하는 것이 더 예측 가능하고 효율적입니다.

### 2.8 Permanent vs Transient vs Temporary Tables
- **핵심 정의**: 데이터 보존 보호 기간(Time Travel + Fail-safe)과 수명 범위에 따라 선택하는 Snowflake 3대 네이티브 테이블 유형입니다.
- **동작 원리**: **Permanent**는 최대 90일 Time Travel + **7일 Fail-safe**, **Transient**는 0~1일 Time Travel + **0일 Fail-safe**, **Temporary**는 **단일 세션 종료 시 자동 삭제**(0일 Fail-safe)됩니다.
- **실전/시험 함정**: 매일 덮어쓰는 대용량 ETL 스테이징 테이블을 Permanent로 두면 7일 Fail-safe 스토리지가 눈덩이처럼 불어나므로 **`TRANSIENT TABLE`**(또는 Transient Schema)이 FinOps 정석입니다.

### 2.9 Standard View vs Secure View vs Materialized View (MV)
- **핵심 정의**: 논리 가상 뷰(**Standard**), SQL 정의와 실행 계획 노출을 막는 보안 뷰(**Secure**), 집계 결과를 물리 저장·자동 갱신하는 뷰(**Materialized View**)입니다.
- **동작 원리**: MV는 쿼리 리라이트를 자동 수행해 단일 테이블 고비용 집계/JSON 파싱을 즉시 응답하지만 백그라운드 Serverless 유지보수 크레딧이 과금됩니다.
- **실전/시험 함정**: Snowflake의 **Materialized View는 반드시 단일 테이블만 참조(`JOIN`·`UNION`·비결정 함수 불가)**해야 하며, Direct Data Share에는 반드시 **Secure View**만 넣을 수 있습니다.

### 2.10 Zero-Copy Cloning (`CLONE`)
- **핵심 정의**: 테라바이트급 DB·스키마·테이블을 추가 스토리지 복사 비용 `0`으로 몇 초 만에 개발/QA 환경이나 시점 백업본으로 복제하는 기능입니다.
- **동작 원리**: 원본 Micro-partition 포인터만 메타데이터로 공유하고 이후 복제본에서 수정·추가되는 행(Copy-on-Write)만 별도 스토리지로 과금됩니다.
- **실전/시험 함정**: Internal Stage 파일들과 Named Stream의 현재 오프셋은 Clone 시 복제되지 않으며, `CLONE ... AT(OFFSET => ...)`으로 Time Travel과 결합할 수 있습니다.

### 2.11 External Tables
- **핵심 정의**: 데이터를 Snowflake 스토리지로 적재하지 않고 S3/GCS/Azure External Stage 위 Parquet/ORC/CSV 파일을 직접 읽기 전용 조회하는 테이블입니다.
- **동작 원리**: External Stage 위에 메타데이터 레이어만 정의해 타 엔진이 소유한 레이크 데이터를 조인하며 필요시 위에 Materialized View를 올려 성능을 보완합니다.
- **실전/시험 함정**: Native/Iceberg Table보다 스캔 속도가 느리고 DML(`INSERT`/`UPDATE`) 및 Time Travel을 지원하지 않습니다.

### 2.12 Resource Monitor (`NOTIFY` · `SUSPEND` · `SUSPEND_IMMEDIATE`)
- **핵심 정의**: 계정 또는 지정 Warehouse 그룹에 크레딧 한도(Quota)를 걸어 초과 시 알림·정지·강제 종료를 자동 실행하는 비용 방화벽입니다.
- **동작 원리**: `NOTIFY`(경고), `SUSPEND`(진행 중 쿼리 완료 후 정지), `SUSPEND_IMMEDIATE`(실행 중 폭주 쿼리까지 즉시 Abort 후 정지) 3가지 액션을 조합합니다.
- **실전/시험 함정**: Resource Monitor는 **사용자 관리형 Virtual Warehouse만 통제**하며 Snowpipe/Clustering 등 Serverless Compute 크레딧은 통제하지 않습니다.

### 2.13 60초 최소 빌링 & `AUTO_SUSPEND` 최적화
- **핵심 정의**: Virtual Warehouse가 시작/재개될 때마다 **최초 60초는 무조건 최소 과금**되고 이후 **1초 단위**로 과금되는 Snowflake 빌링 규칙입니다.
- **동작 원리**: 배치용은 `AUTO_SUSPEND = 60`으로 낭비를 자르고, BI 탐색용은 `300~600`초로 두어 로컬 SSD 캐시 보존과 빈번한 60초 재과금 반복을 방지합니다.
- **실전/시험 함정**: `AUTO_SUSPEND = 5`처럼 1분 미만으로 설정하면 매분 재기동 시 60초 최소 요금을 반복 지불하고 SSD 캐시까지 계속 증발합니다.

### 2.14 `SNOWFLAKE.ACCOUNT_USAGE` vs `INFORMATION_SCHEMA`
- **핵심 정의**: 실시간 단기 모니터링(**`INFORMATION_SCHEMA`**, 0초 지연 · 7~14일)과 장기 전사 감사/과금 뷰(**`ACCOUNT_USAGE`**, 45분~3시간 지연 · 365일)입니다.
- **동작 원리**: `ACCOUNT_USAGE`는 삭제(`DROP`)된 객체 이력, Serverless 비용(`METERING_HISTORY`), 컬럼 계보(`ACCESS_HISTORY`)를 모두 포함합니다.
- **실전/시험 함정**: 6개월 전 쿼리 이력이나 Snowpipe/Clustering Serverless 과금은 `INFORMATION_SCHEMA`에 없으므로 반드시 `ACCOUNT_USAGE`를 조회해야 합니다.

### 2.15 Serverless Compute 과금 모델
- **핵심 정의**: 사용자가 Warehouse 크기를 고르지 않고 Snowflake가 관리형 컴퓨팅 풀을 동적 할당해 초 단위로 과금하는 백그라운드 실행 모델입니다.
- **동작 원리**: **Snowpipe, Automatic Clustering, Materialized View 갱신, Search Optimization, Serverless Tasks, Replication, Cortex**가 모두 Serverless 크레딧을 사용합니다.
- **실전/시험 함정**: `TASK` 생성 시 `WAREHOUSE` 파라미터를 생략하고 `USER_TASK_MANAGED_INITIAL_WAREHOUSE_SIZE`를 지정하면 Serverless Task로 동작해 소형 작업 비용을 절약합니다.

---

## 제3장. 데이터 적재 · 스트리밍 · Dynamic Tables · Snowpark (Domain 3)

### 3.1 `COPY INTO <table>` & 64일 Load History
- **핵심 정의**: Internal/External Stage의 파일을 Virtual Warehouse 병렬 스레드로 테이블에 일괄 적재(또는 `@stage`로 언로드)하는 표준 명령입니다.
- **동작 원리**: 100~250MB 압축 분할 파일에서 최고 병렬 성능을 내며, **64일 Load History**로 중복 적재를 자동 방지하고 `VALIDATION_MODE`로 적재 전 드라이런 검증을 지원합니다.
- **실전/시험 함정**: 언로드(`COPY INTO @stage`) 시 `SINGLE = TRUE`를 주면 단일 스레드 직렬화 및 **5GB 최대 크기 제한**에 걸리므로 대용량에는 기본 `SINGLE = FALSE`를 유지하세요.

### 3.2 Internal Stage 3종 (`@~` · `@%` · Named) & `STORAGE INTEGRATION`
- **핵심 정의**: 개인 전용 **User Stage(`@~`)**, 특정 테이블 전용 **Table Stage(`@%tbl`)**, 공유·RBAC 가능한 **Named Stage(`@stg`)**, 그리고 클라우드 인증 객체 **`STORAGE INTEGRATION`**입니다.
- **동작 원리**: `STORAGE INTEGRATION`은 AWS IAM Role(또는 Azure/GCP 서비스 주체)을 신뢰 관계로 연결해 S3 Access Key/Secret 하드코딩 없이 안전하게 External Stage를 운영합니다.
- **실전/시험 함정**: User Stage와 Table Stage는 `DROP`하거나 다른 역할에 권한을 `GRANT`할 수 없으므로 팀 공유 적재에는 **Named Stage**가 필수입니다.

### 3.3 `STRIP_OUTER_ARRAY` & Schema Evolution (`INFER_SCHEMA`)
- **핵심 정의**: 대괄호 `[...]` 최상위 JSON 배열을 개별 행으로 풀어 `VARIANT` 16MB 행 한도를 피하는 옵션과, 업스트림 Parquet 스키마 변경을 자동 반영하는 기능입니다.
- **동작 원리**: `ENABLE_SCHEMA_EVOLUTION = TRUE`와 `COPY INTO ... MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE`를 결합하면 새 컬럼이 추가되어도 파이프라인 중단 없이 테이블이 자동 진화합니다.
- **실전/시험 함정**: `VARIANT` 단일 값 최대 크기는 압축 기준 **16MB**이며, Schema Evolution 실행 역할에 테이블 `EVOLVE SCHEMA` 또는 `OWNERSHIP` 권한이 필요합니다.

### 3.4 Snowpipe Auto-Ingest vs Snowpipe Streaming
- **핵심 정의**: S3/SQS 이벤트 알림으로 도착 파일을 수십 초~1분 내 Serverless 적재하는 **Snowpipe**와, 파일 스테이징 없이 행(Row)을 직접 밀어 넣는 초저지연 **Snowpipe Streaming**입니다.
- **동작 원리**: Snowpipe는 Load History를 **14일간** 유지하며 파일당 0.06 크레딧 오버헤드가 있는 반면, Snowpipe Streaming은 Kafka 등에서 수 초 내 직접 스트리밍해 초소형 파일 비용을 제거합니다.
- **실전/시험 함정**: 초당 수천 건의 1KB 미만 이벤트를 파일로 쪼개 Snowpipe로 올리면 파일 오버헤드 크레딧이 폭증하므로 **Snowpipe Streaming**으로 전환해야 합니다.

### 3.5 Snowflake Streams (Standard · Append-only · Insert-only)
- **핵심 정의**: 원천 테이블의 특정 오프셋 이후 Insert/Update/Delete 변경분(CDC)만 추적하는 가상 변경 테이블 객체입니다.
- **동작 원리**: `METADATA$ACTION`과 `METADATA$ISUPDATE` 컬럼을 제공하며, **오직 커밋된 DML(`INSERT`/`MERGE`) 소비 시에만 오프셋이 전진**합니다.
- **실전/시험 함정**: `SELECT * FROM stream`만 해서는 소비되지 않으며, 하나의 Stream을 2개 Task가 읽으면 한쪽만 데이터를 얻습니다. 보존 기간 초과 시 **`Stale`** 상태가 됩니다.

### 3.6 Snowflake Tasks DAG & `WHEN SYSTEM$STREAM_HAS_DATA`
- **핵심 정의**: SQL·Stored Procedure를 주기 스케줄이나 `AFTER` 선후행 DAG 의존성으로 자동 실행하는 내장 오케스트레이터입니다.
- **동작 원리**: `WHEN SYSTEM$STREAM_HAS_DATA('s')` 조건은 Cloud Services에서만 평가되므로 스트림에 새 데이터가 없을 때 Warehouse를 깨우지 않아 **크레딧 0원**을 유지합니다.
- **실전/시험 함정**: `CREATE TASK` 직후 기본 상태는 `SUSPENDED`이며, DAG 재개 시 Child Task부터 먼저(또는 `SYSTEM$TASK_DEPENDENTS_ENABLE`) 재개해야 Root Task가 정상 실행됩니다.

### 3.7 Dynamic Tables (`TARGET_LAG` · `DOWNSTREAM`)
- **핵심 정의**: Streams/Tasks/MERGE 보일러플레이트 없이 목표 `SELECT` 쿼리와 최신성 목표(**`TARGET_LAG`**)만 선언하면 Snowflake가 자동 증분 파이프라인을 운영하는 선언적 테이블입니다.
- **동작 원리**: `TARGET_LAG = '5 minutes'` 또는 하위 테이블 일정에 맞춰 갱신하는 `DOWNSTREAM` 모드로 Bronze→Silver→Gold 다단계 메달리온 변환을 자동화합니다.
- **실전/시험 함정**: Materialized View와 달리 다중 테이블 `JOIN`과 윈도우 함수(`QUALIFY`)를 자유롭게 지원하며, 지원되지 않는 비결정 구문 사용 시 자동 `FULL` 리프레시 모드로 전환됩니다.

### 3.8 `VARIANT` 경로 탐색 & `LATERAL FLATTEN(OUTER => TRUE)`
- **핵심 정의**: 반정형 JSON/Avro/Parquet 데이터를 저장하는 `VARIANT` 타입에서 콜론/점 표기법으로 속성을 추출하고 배열을 행으로 전개하는 SQL 기법입니다.
- **동작 원리**: `v:Customer.Orders[0]:total::NUMBER` 형태로 타입 캐스팅하며, `LATERAL FLATTEN(INPUT => v:Orders, OUTER => TRUE)`로 중첩 배열을 관계형 행으로 펼칩니다.
- **실전/시험 함정**: SQL 식별자와 달리 **`VARIANT` JSON 키 경로는 대소문자를 엄격히 구분**하며, `OUTER => TRUE`를 생략하면 빈 배열 행이 통째로 탈락합니다.

### 3.9 Stored Procedures (`OWNER` vs `CALLER`) · UDF · UDTF
- **핵심 정의**: `CALL`로 트랜잭션·DDL을 제어하는 **Stored Procedure**, `SELECT` 스칼라 계산용 **UDF**, 1행 입력에 다수 행 테이블을 반환하는 **UDTF**입니다.
- **동작 원리**: Stored Procedure는 기본 `EXECUTE AS OWNER`(소유자 권한)로 실행되며 호출자의 세션 변수·현재 역할 컨텍스트를 쓰려면 `EXECUTE AS CALLER`를 명시해야 합니다.
- **실전/시험 함정**: UDF와 UDTF 내부에서는 `CREATE`/`ALTER`/`DROP` 같은 DDL이나 트랜잭션 제어(`COMMIT`)를 실행할 수 없습니다.

### 3.10 External Network Access Integration (`NETWORK RULE` + `SECRET`)
- **핵심 정의**: Snowflake Python/Java UDF 및 프로시저가 외부 SaaS REST API(Slack, 지오코딩 등)를 안전하게 직접 호출하도록 허용하는 아웃바운드 통제 구조입니다.
- **동작 원리**: `NETWORK RULE (MODE = EGRESS)`로 목적지 호스트를 화이트리스트 지정하고 `SECRET` 객체로 인증 토큰을 분리한 뒤 Integration에 바인딩합니다.
- **실전/시험 함정**: 구형 External Functions(AWS API Gateway/Lambda 프록시 필수)와 달리 별도 클라우드 프록시 인프라 없이 네이티브 아웃바운드 호출이 가능합니다.

### 3.11 Snowpark DataFrame API (Lazy Evaluation & Pushdown)
- **핵심 정의**: Python/Scala/Java 개발자가 익숙한 DataFrame API로 로직을 짜면 실행 시점에 최적화된 SQL로 컴파일되어 **데이터 이동 없이 Warehouse 내부에서 분산 실행**되는 프레임워크입니다.
- **동작 원리**: `.filter()`, `.group_by()`는 지연 평가(Lazy)로 쿼리 트리만 구축하고 `.collect()`, `.save_as_table()` 호출 시점에만 Warehouse에서 실행(Pushdown)됩니다.
- **실전/시험 함정**: 파이프라인 중간에 `.to_pandas()`를 호출하면 수억 행이 클라이언트 단일 메모리로 전송되어 네트워크 지연과 OOM 장애가 터집니다.

### 3.12 Snowpark Container Services (SPCS) & Streamlit / Native Apps
- **핵심 정의**: 임의 Docker 컨테이너와 GPU를 실행하는 **SPCS**, 사내 Python 앱을 10분 내 호스팅하는 **Streamlit in Snowflake**, IP를 보호하며 타 고객 계정에 상용 배포하는 **Native App Framework**입니다.
- **동작 원리**: SPCS는 NVIDIA GPU Compute Pool에서 vLLM·딥러닝 컨테이너를 데이터 곁에서 직접 구동하고, Native App은 공급자 코드를 감춘 채 소비자 계정 내부에서 실행됩니다.
- **실전/시험 함정**: 외부 고객에게 소스 코드를 숨긴 채 유료 데이터 앱을 판매·실행하려면 Streamlit 단독이 아니라 **Snowflake Native App Framework**로 패키징해야 합니다.

---

## 제4장. 데이터 보호 · 공유 · Iceberg · Cortex AI (Domain 4)

### 4.1 Time Travel (`AT` / `BEFORE` · `UNDROP`)
- **핵심 정의**: 실수로 수정·삭제·`DROP`된 테이블·스키마·데이터베이스를 **최대 90일(Enterprise+ Permanent)** 이전 시점까지 사용자가 SQL로 셀프 조회·복제·복구하는 CDP 기능입니다.
- **동작 원리**: `AT(TIMESTAMP/OFFSET/STATEMENT)` 및 `UNDROP TABLE`을 지원하며, `DATA_RETENTION_TIME_IN_DAYS`로 보존 일수를 제어하고 `MIN_DATA_RETENTION_TIME_IN_DAYS`로 최소 하한을 강제합니다.
- **실전/시험 함정**: `CREATE OR REPLACE TABLE t`로 덮어쓴 뒤 `UNDROP TABLE t`를 실행하면 이름 충돌 오류가 나므로 먼저 새 테이블을 `RENAME`한 뒤 `UNDROP`해야 합니다.

### 4.2 Fail-safe (7일 비설정 재해 복구 계층)
- **핵심 정의**: Permanent Table의 Time Travel 기간이 끝난 직후 **추가 7일간** Snowflake가 극단적 시스템 재해 복구를 위해 보존하는 최종 안전망입니다.
- **동작 원리**: 사용자가 임의로 끄거나 일수를 바꿀 수 없으며(고정 7일), 해당 기간 중 과거 Micro-partition 스토리지 요금이 부과됩니다.
- **실전/시험 함정**: Fail-safe 기간의 데이터는 **사용자가 SQL이나 `UNDROP`으로 절대 셀프 복구할 수 없으며** 오직 Snowflake 고객지원팀 개입을 통해서만 복구 가능합니다.

### 4.3 Replication Group vs Failover Group (`RPO`/`RTO`)
- **핵심 정의**: 다수 데이터베이스와 계정 보안 객체(Roles, Users, Network/Masking Policies, Shares)를 타 리전·타 클라우드로 복제하는 그룹 객체입니다.
- **동작 원리**: `Replication Group`은 읽기 전용 Secondary를 유지하고, **Business Critical+** 전용 `Failover Group`은 Primary 승격과 **`CONNECTION` Client Redirect URL** 무수정 전환을 지원합니다.
- **실전/시험 함정**: 단순 `Database Replication`만 쓰면 테이블 데이터만 복제되고 Role·User·Masking Policy 등 계정 수준 거버넌스 객체가 누락됩니다.

### 4.4 Secure Data Sharing (Direct Share vs Reader Account)
- **핵심 정의**: 데이터 물리 복제나 Egress 없이 라이브 데이터를 공유하는 **Direct Share(소비자 과금)**와, 비-Snowflake 고객을 위해 공급자가 관리 계정을 만들어 주는 **Reader Account(공급자 과금)**입니다.
- **동작 원리**: `SHARE` 객체에는 테이블과 **Secure View**만 추가할 수 있으며 소비자 계정에서는 공유 DB가 철저히 읽기 전용(Read-Only)입니다.
- **실전/시험 함정**: Direct Share는 **동일 클라우드·동일 리전**만 지원하므로 타 리전/타 클라우드 공유에는 반드시 **Listing + Cross-Cloud Auto-Fulfillment**를 써야 합니다.

### 4.5 Snowflake Data Clean Rooms (`Aggregation Policy` · `Projection Policy`)
- **핵심 정의**: 두 개 이상의 조직이 서로의 원시 PII 데이터를 일절 노출하지 않은 채 승인된 집계/ML 분석만 공동 실행하는 프라이버시 보호 협업 환경입니다.
- **동작 원리**: 최소 그룹 크기(예: 5명 이상)만 결과를 반환하는 `Aggregation Policy`와 조인 키 직접 조회를 막는 `Projection Policy`로 차분 추적 공격을 방어합니다.
- **실전/시험 함정**: 일반 Direct Share만으로는 소비자가 원시 조인 결과를 추출하는 것을 막거나 승인된 쿼리 템플릿만 강제할 수 없습니다.

### 4.6 Apache Iceberg Tables (Snowflake-Managed vs Externally-Managed)
- **핵심 정의**: 고객 소유의 S3/GCS/Azure 버킷(`External Volume`)에 개방형 **Parquet + Apache Iceberg** 포맷으로 데이터를 저장해 멀티엔진 Lock-in을 없애는 테이블입니다.
- **동작 원리**: **Snowflake-Managed**는 전체 DML·Time Travel·네이티브급 성능을 제공하고, **Externally-Managed**(Glue/Polaris 카탈로그)는 외부 엔진이 쓰고 Snowflake가 읽기 전용으로 고속 조회합니다.
- **실전/시험 함정**: Externally-Managed Iceberg Table에서는 Snowflake 내부 `INSERT`/`UPDATE`/`DELETE` DML을 직접 실행할 수 없습니다.

### 4.7 Snowflake Open Catalog (Apache Polaris)
- **핵심 정의**: 오픈소스 Apache Polaris REST 카탈로그 표준을 기반으로 다수 Snowflake 계정과 Spark/Flink/Trino가 Iceberg 테이블을 일관되게 공유·갱신하도록 중재하는 카탈로그 서비스입니다.
- **동작 원리**: 엔진별 분산된 메타데이터 사본을 단일 중앙 RBAC 카탈로그로 통합해 멀티엔진 동시 읽기/쓰기 정합성을 보장합니다.
- **실전/시험 함정**: 스토리지만 Iceberg로 두고 카탈로그를 개방하지 않으면 외부 엔진이 Snowflake와 동시에 안전하게 트랜잭션을 커밋하기 어렵습니다.

### 4.8 Hybrid Tables (Unistore)
- **핵심 정의**: Snowflake 내부에 Primary Key/Foreign Key 무결성과 **Row-level Locking** 기반 초저지연 단건 `INSERT/UPDATE`(OLTP)를 구현한 통합 테이블 유형입니다.
- **동작 원리**: 행 기반 트랜잭션 인덱스와 분석용 컬럼형 동기화를 결합해 별도 RDBMS+ETL 없이 OLTP 앱 상태와 OLAP 분석을 단일 조인으로 처리합니다.
- **실전/시험 함정**: 수 테라바이트 로그 배치 적재나 대량 스캔 전용 분석에는 일반 컬럼형 Standard Table이 훨씬 빠르고 저렴합니다.

### 4.9 Snowflake Cortex LLM SQL Functions (`COMPLETE` · `EMBED_TEXT` · `AI_CLASSIFY`)
- **핵심 정의**: 외부 API 키나 GPU 인프라 없이 SQL/Python에서 즉시 LLM 추론·요약·감성·번역·벡터 임베딩을 호출하는 서버리스 AI 함수군입니다.
- **동작 원리**: 데이터가 Snowflake 보안/RBAC 경계 밖으로 나가지 않으며 Serverless 토큰 단가로 크레딧이 청구됩니다.
- **실전/시험 함정**: 대량 리뷰 테이블에 `COMPLETE()`를 실행할 때 결과를 물리 테이블에 저장하지 않고 뷰(View)에 걸어두면 BI 조회 때마다 토큰 요금이 중복 청구됩니다.

### 4.10 Snowflake Cortex Search (관리형 하이브리드 RAG)
- **핵심 정의**: 문서 테이블 위에 선언하면 임베딩 계산, **Vector(HNSW) + Keyword(BM25) 하이브리드 검색**, 시맨틱 리랭킹, 자동 증분 동기화를 모두 관리해 주는 RAG 엔진입니다.
- **동작 원리**: `CREATE CORTEX SEARCH SERVICE`로 `TARGET_LAG`를 지정하면 원천 문서 테이블 추가/수정 시 인덱스가 자동 갱신되며 RBAC 필터링 검색을 지원합니다.
- **실전/시험 함정**: 수동 `VECTOR_COSINE_SIMILARITY` 풀 스캔 SQL과 달리 인덱스 가속 및 키워드 하이브리드 검색·리랭킹을 자동으로 결합합니다.

### 4.11 Snowflake Cortex Analyst & Semantic Model YAML
- **핵심 정의**: 비기술 현업 사용자의 자연어 질문을 정형 테이블 대상 고정밀 Snowflake SQL로 변환(Text-to-SQL)해 주는 관리형 분석 에이전트입니다.
- **동작 원리**: 테이블 스키마에 비즈니스 동의어, 계산식, 조인 관계, 검증된 골든 쿼리(`verified_queries`)를 담은 **Semantic Model YAML**을 결합해 SQL 환각을 방지합니다.
- **실전/시험 함정**: 비정형 PDF/매뉴얼 문서 QA는 **Cortex Search**이고, 정형 테이블 숫자 집계·SQL 생성은 **Cortex Analyst**입니다.

### 4.12 Document AI & Snowflake ML Functions (`FORECAST` · `ANOMALY_DETECTION`)
- **핵심 정의**: 비정형 PDF/이미지 문서에서 구조화 JSON 필드를 추출하는 **Document AI**와, SQL만으로 시계열 예측 및 KPI 이상 탐지를 훈련·추론하는 **Cortex ML Functions**입니다.
- **동작 원리**: Document AI는 VLM 기반 Zero-shot/Fine-tuning으로 송장·계약서 필드를 추출하고, `SNOWFLAKE.ML.FORECAST`/`ANOMALY_DETECTION`은 예측 구간과 이상 플래그를 SQL로 반환합니다.
- **실전/시험 함정**: 커스텀 PyTorch 딥러닝 비전 모델이나 오픈웨이트 LLM 풀 파인튜닝이 필요할 때는 내장 ML Functions가 아니라 **SPCS GPU**를 선택해야 합니다.


### 4.13 Direct Share vs Cross-Cloud Listing (Auto-Fulfillment)
- **핵심 정의**: 동일 클라우드·동일 리전 계정끼리 복사 없이 즉시 공유하는 **Direct Share**와, 다른 클라우드/리전 계정에 자동 증분 복제를 수행해 제공하는 **Listing + Auto-Fulfillment**입니다.
- **동작 원리**: Direct Share는 스토리지 복사 및 Egress 비용이 0이며 소비자 Warehouse만 과금되지만 리전 경계를 넘을 수 없어, 글로벌 타 리전 공유 시 Listing Auto-Fulfillment가 타깃 리전에 복제본을 유지합니다.
- **실전/시험 함정**: 타 리전(예: AWS us-east-1 → AWS ap-northeast-2) 계정을 Direct Share에 추가하려 하면 실패하므로 반드시 Listing으로 전환해야 합니다.

### 4.14 Reader Account (비-Snowflake 고객 공유)
- **핵심 정의**: Snowflake 계정이 없는 외부 파트너/고객에게 데이터를 공유하기 위해 공급자(`ACCOUNTADMIN`)가 생성·관리해 주는 전용 읽기 계정입니다.
- **동작 원리**: 공급자가 `TYPE = READER` 계정을 생성해 Warehouse와 사용자를 프로비저닝하며, Reader Account에서 발생한 모든 Compute 비용은 **공급자가 지불**합니다.
- **실전/시험 함정**: Reader Account 사용자는 자체 파일을 `COPY INTO`로 올리거나 자사 테이블과 조인할 수 없으며, 이미 Snowflake 계정을 가진 고객에게 만들어 주면 불필요한 비용 전가가 발생합니다.

### 4.15 `DATA_RETENTION_TIME_IN_DAYS` vs `MIN_DATA_RETENTION_TIME_IN_DAYS`
- **핵심 정의**: 객체별 기본 Time Travel 보존 일수를 정하는 파라미터와, `ACCOUNTADMIN`이 계정 전체에 강제하는 최소 보존 하한선 파라미터입니다.
- **동작 원리**: 하위 스키마/테이블이 상위 값을 상속받되, `MIN_DATA_RETENTION_TIME_IN_DAYS`가 테이블 설정값보다 크면 계정 최소 하한선이 우선 적용됩니다.
- **실전/시험 함정**: Transient/Temporary 테이블은 계정 최소값이 크게 걸려 있어도 최대 **1일**을 넘을 수 없습니다.

### 4.16 Client Redirect (`CONNECTION`)
- **핵심 정의**: 리전/클라우드 장애로 Failover Group을 보조 계정으로 승격했을 때, BI 도구와 ETL 앱의 접속 호스트 URL을 수정하지 않고 트래픽을 자동 전환해 주는 글로벌 연결 객체입니다.
- **동작 원리**: Failover Group과 짝을 이루어 `ALTER CONNECTION ... PRIMARY` 실행 시 DNS/라우팅이 새 Primary 계정으로 즉시 전환됩니다.
- **실전/시험 함정**: Business Critical 이상 에디션에서 지원되며, Client Redirect 없이 계정 URL을 직접 연결해 두면 DR 전환 시 모든 앱 설정을 재배포해야 합니다.

### 4.17 `AGGREGATION POLICY` & `PROJECTION POLICY`
- **핵심 정의**: 행 수 최소 임계치(`MIN_GROUP_SIZE`) 이상의 집계 결과만 허용하는 정책과, 특정 컬럼을 `JOIN`/`WHERE`에는 쓰되 `SELECT` 출력은 금지하는 Horizon 프라이버시 정책입니다.
- **동작 원리**: Snowflake Data Clean Rooms 및 민감 테이블 공유 시 1인 역추적(Differencing Attack)과 원시 PII 키 추출을 SQL 엔진 차원에서 차단합니다.
- **실전/시험 함정**: 일반 Secure View는 `WHERE` 조건으로 1행만 좁혀 평균/합계를 역산하는 공격을 완전히 막기 어려우므로 `AGGREGATION POLICY`를 결합해야 합니다.

### 4.18 `STORAGE INTEGRATION` & `EXTERNAL VOLUME`
- **핵심 정의**: 클라우드 IAM Access Key를 평문 저장하지 않고 IAM Role 신뢰 관계로 External Stage를 인증하는 `STORAGE INTEGRATION`과, Apache Iceberg 테이블 스토리지를 연결하는 `EXTERNAL VOLUME`입니다.
- **동작 원리**: 두 객체 모두 `ACCOUNTADMIN`(또는 `CREATE INTEGRATION/VOLUME` 권한)이 생성해 AWS IAM Role ARN을 바인딩하고 Snowflake 서비스 주체에 AssumeRole 신뢰를 부여합니다.
- **실전/시험 함정**: `CREATE STAGE` 구문에 `AWS_KEY_ID`와 `AWS_SECRET_KEY`를 직접 적는 방식은 보안 안티패턴으로 시험에서 항상 오답입니다.

### 4.19 `QUALIFY` 절 (윈도우 함수 필터링)
- **핵심 정의**: `ROW_NUMBER()`, `RANK()`, `LAG()` 같은 윈도우 함수의 결과를 별도 CTE/서브쿼리 감싸기 없이 단일 `SELECT` 문에서 직접 필터링하는 Snowflake SQL 확장 절입니다.
- **동작 원리**: 실행 순서상 `WHERE` → `GROUP BY` → `HAVING` → **윈도우 함수** → **`QUALIFY`** → `ORDER BY` 순으로 평가되어 최신 중복 제거(Deduplication) 코드를 절반으로 줄입니다.
- **실전/시험 함정**: Dynamic Tables나 CDC 머지 전처리에서 `QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY ts DESC) = 1` 패턴이 표준으로 널리 쓰입니다.

### 4.20 `ASOF JOIN` (시계열 근접 매칭 조인)
- **핵심 정의**: 금융 호가-체결, IoT 센서, ML 피처 스토어 추출 시 정확히 일치하는 타임스탬프가 없어도 **지정 시점 이전(`<=`) 가장 가까운 1건**을 초고속으로 결합하는 전용 조인 구문입니다.
- **동작 원리**: `ASOF JOIN feat MATCH_CONDITION (tx.tx_ts >= feat.event_ts)` 형태로 작성하면 `ROW_NUMBER()` 정렬 오버헤드 없이 시계열 정렬 병합으로 처리합니다.
- **실전/시험 함정**: 일반 `LEFT JOIN` 후 `ROW_NUMBER()` 방식보다 대용량 시계열 조인에서 Spilling과 실행 시간을 획기적으로 절감합니다.
