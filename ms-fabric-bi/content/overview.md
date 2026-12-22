# Microsoft Fabric & Power BI (DP-600 · PL-300) 종합 학습 가이드

> **자격증 통합 로드맵**: 본 가이드는 엔터프라이즈 분석 엔지니어링 자격증 **DP-600 (Microsoft Certified: Fabric Analytics Engineer Associate)**과 BI 데이터 분석가 자격증 **PL-300 (Microsoft Certified: Power BI Data Analyst Associate)**의 핵심 출제 영역을 하나의 실전 커리큘럼으로 통합한 완벽 대비서입니다.
>
> - **시험 기준(통합 CBT 모의고사)**: 총 60문항 · 120분 · 합격 기준 **700 / 1000점 (70% 이상)**
> - **핵심 주제**: OneLake & Shortcuts · Lakehouse vs Warehouse · Delta V-Order & Medallion · Power Query(M) & Query Folding · Spark/T-SQL 변환 · Star Schema & Direct Lake · DAX 평가 컨텍스트 & VertiPaq 튜닝 · Report UX · RLS/OLS/Purview · Deployment Pipelines/Git & Capacity CU FinOps

---

## 1. DP-600 & PL-300 시험 청사진 및 4대 도메인 가중치

Microsoft의 데이터 분석 생태계는 **Power BI 단일 도구 중심(PL-300)**에서 **OneLake + Delta Parquet 기반 통합 SaaS 분석 플랫폼(DP-600)**으로 진화했습니다. 두 시험은 서로 배타적이지 않으며, **Power Query 정제 · Star Schema 모델링 · DAX 최적화 · RLS 보안 및 거버넌스** 영역이 약 60% 이상 강하게 중첩됩니다.

| 도메인 | 영역명 | 비중 | CBT 문항 수 | PL-300 연계 핵심 | DP-600 연계 핵심 |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **Domain 1** | **OneLake · 레이크하우스 · 수집** | **25%** | 500문항 | Dataflows, 게이트웨이(OPDG/VNet), 데이터 소스 연결 | OneLake, Shortcuts, Lakehouse vs Warehouse, V-Order, Medallion, Pipelines, Mirroring |
| **Domain 2** | **데이터 변환 · 전처리** | **25%** | 500문항 | Power Query M, Merge/Append, Unpivot, Profiling, Incremental Refresh | Query Folding, Dataflow Gen2 Staging, Spark/PySpark, Warehouse T-SQL(CTAS/MERGE), SCD Type 2 |
| **Domain 3** | **시맨틱 모델링 · DAX 최적화** | **30%** | 600문항 | Star Schema, 1:N 단방향, Date Table, CALCULATE, Time Intelligence, Performance Analyzer | Direct Lake vs Import vs DQ, Dual/Composite, VertiPaq/DAX Studio(SE vs FE), TMDL, BPA |
| **Domain 4** | **시각화 · 거버넌스 · ALM** | **20%** | 400문항 | Drill-through, Bookmarks, Field Parameters, RLS, Apps, Endorsement | OLS, Purview 민감도 레이블, Lineage/Impact Analysis, Deployment Pipelines, Git(PBIP), Fabric CU |
| **합계** | **4개 통합 도메인** | **100%** | **2,000문항** | 데이터 준비 → 모델링 → 시각화/배포 | 수집/엔지니어링 → 시맨틱 최적화 → ALM/거버넌스 |

### DP-600 vs PL-300 시험 관점 비교

| 비교 항목 | PL-300 (Power BI Data Analyst) | DP-600 (Fabric Analytics Engineer) |
| :--- | :--- | :--- |
| **주된 페르소나** | 셀프서비스 BI 분석가, 리포트/대시보드 디자이너 | 엔터프라이즈 분석 엔지니어, 시맨틱 모델 아키텍트 |
| **주력 저장소/엔진** | Import / DirectQuery / Composite, Power Query Desktop | OneLake, Lakehouse(Spark), Warehouse(T-SQL), Direct Lake |
| **핵심 코드 언어** | M 언어(UI 중심 + 일부 편집), DAX | DAX, T-SQL, PySpark/Spark SQL, M, TMDL |
| **보안 및 거버넌스** | Workspace Role, Static/Dynamic RLS, App 배포 | RLS + OLS, Purview 민감도 레이블 상속, Lineage, Admin Tenant 설정 |
| **배포 및 DevOps** | Workspace 게시, 기본 App 업데이트, 수동 .pbix 관리 | Deployment Pipelines(Rules), Git Integration(PBIP/TMDL/PBIR), Fabric CU FinOps |

---

## 2. 한눈에 보는 아키텍처 블루프린트

### Blueprint 1: OneLake · Medallion · 데이터 수집 및 변환 파이프라인 (D1 · D2)

![Microsoft Fabric: OneLake, Medallion & Data Engineering Flow](./images/01_fabric_onelake_medallion.svg)

1. **OneLake (OneCopy)**: 테넌트당 단 1개의 통합 논리 데이터 레이크 위에 모든 엔진(Spark, T-SQL Warehouse, Power BI Direct Lake, Eventhouse)이 개방형 **Delta Parquet** 포맷으로 데이터를 복사 없이 공유합니다.
2. **Shortcuts & Mirroring**: ADLS Gen2, Amazon S3, GCS, Dataverse 데이터를 물리적 복사 없이 마운트(Zero-Copy)하거나, Azure SQL/Snowflake 변경분(CDC)을 무코드로 실시간 미러링합니다.
3. **Medallion 3-Tier**: Bronze(원시 보존/Append) → Silver(중복 제거·정규화·SCD Type 2) → Gold(Star Schema·V-Order 최적화) 계층으로 품질과 재처리 가능성을 보장합니다.
4. **Low-Code vs Pro-Code**: Power Query/Dataflow Gen2(Query Folding 우선)와 PySpark High Concurrency 노트북 및 T-SQL(CTAS/MERGE)을 데이터 규모와 팀 역량에 맞춰 조합합니다.

### Blueprint 2: 시맨틱 모델링 · DAX 엔진 · 보안 · ALM & FinOps (D3 · D4)

![Power BI & Fabric: Semantic Modeling, DAX, Governance & ALM](./images/02_fabric_semantic_dax_governance.svg)

1. **Star Schema & Direct Lake**: Fact(수치)와 Dimension(속성)의 `1:N 단방향` 관계 위에 **Direct Lake** 모드를 결합하면, 데이터 복사 새로 고침 없이도 Import 모드에 필적하는 VertiPaq 인메모리 속도를 얻을 수 있습니다.
2. **DAX & VertiPaq 최적화**: Row Context와 Filter Context의 전환(Context Transition), `CALCULATE` 필터 수정자(`REMOVEFILTERS`, `KEEPFILTERS`, `USERELATIONSHIP`), 카디널리티 축소, DAX Studio의 SE(멀티스레드) vs FE(단일스레드) 병목 제거가 30% 배점의 핵심입니다.
3. **거버넌스 · 보안 · ALM**: RLS는 오직 **Workspace Viewer(또는 App 사용자)**에게만 적용된다는 철칙부터, Purview 민감도 레이블의 내보내기 파일 상속, `.pbip`(TMDL/PBIR) Git 협업, Deployment Rules, Fabric F-SKU의 Smoothing/Bursting/Throttling 관리까지 완벽히 다룹니다.

---

## 3. 4주 집중 마스터 로드맵

| 주차 | 학습 목표 | 핵심 실습 & 정독 문서 | 목표 달성 기준 |
| :---: | :--- | :--- | :--- |
| **1주차** | **OneLake · Lakehouse/Warehouse · 수집 전략** | [Domain 1 가이드](./domain1.md) 정독 + 용어사전 D1 25개 숙지 | Shortcuts vs Copy 구분, Lakehouse SQL Endpoint 읽기 전용 제약 파악, V-Order/OPTIMIZE/VACUUM 명령 구분 |
| **2주차** | **Power Query · Query Folding · Spark & T-SQL** | [Domain 2 가이드](./domain2.md) 정독 + M/PySpark/T-SQL 코드 리뷰 | View Native Query 검증, Folding 깨는 연산 식별, RangeStart/RangeEnd(`>=`, `<`) 규칙 및 SCD Type 2 구현 |
| **3주차** | **Star Schema · Direct Lake · DAX & VertiPaq** | [Domain 3 가이드](./domain3.md) 정독 + CBT D3 600문항 중 200문항 풀이 | Context Transition 이해, Time Intelligence 연속 날짜 요건 확인, Direct Lake Fallback 조건 및 SE vs FE 판별 |
| **4주차** | **UX · RLS/OLS · Purview · ALM & CU FinOps** | [Domain 4 가이드](./domain4.md) + 전체 2,000문항 CBT 모의고사 3회(60문항/120분) | RLS 우회 역할(Admin/Member/Contributor) 완벽 방어, Deployment Rules/PBIP/Smoothing·Throttling 정복, 실전 850+점 안정화 |

---

## 4. 시험 직전 필수 암기: Top 10 고빈도 출제 함정 (Exam Traps)

> [!WARNING]
> 아래 10가지 함정은 PL-300 및 DP-600 실제 시험에서 오답률이 가장 높은 시나리오들입니다. 보기에 아래 키워드가 등장하면 즉시 경계하십시오.

| 순위 | 자주 틀리는 함정 시나리오 | 시험이 요구하는 정확한 정답 원칙 |
| :---: | :--- | :--- |
| **1** | **"모든 팀원에게 Workspace Contributor 역할을 부여하고 RLS를 설정했다."** | **RLS는 `Viewer` 역할(또는 App 사용자)에게만 적용됩니다.** `Admin`, `Member`, `Contributor`는 RLS를 **우회**하여 모든 데이터를 봅니다. 소비자는 반드시 `Viewer` 또는 `App`으로 제한해야 합니다. |
| **2** | **"Lakehouse SQL Analytics Endpoint에서 T-SQL `INSERT/UPDATE/DELETE`로 데이터를 적재한다."** | **불가능합니다.** Lakehouse의 SQL Analytics Endpoint는 **읽기 전용(`SELECT`, View, Function)**입니다. T-SQL DML 쓰기가 필요하면 **Fabric Data Warehouse**를 사용하거나 Lakehouse에서는 Spark를 써야 합니다. |
| **3** | **"Power Query에서 초기 단계에 `Add Index Column`을 추가한 후 날짜 필터를 걸었다."** | `Add Index Column`은 대표적 **Query Folding Breaker**입니다. 필터링(`Filter Rows`), 컬럼 제거(`Remove Columns`), 그룹화(`Group By`) 등 폴딩 가능한 단계를 반드시 앞단에 두고 인덱스나 커스텀 M 함수는 맨 뒤로 미뤄야 합니다. |
| **4** | **"Power Query Column Profiling에서 중복 ID가 없다고 나와서 1:N 관계를 연결했다가 새로 고침에 실패했다."** | Column Profiling의 기본 범위는 **상위 1,000행(Top 1,000 rows)**뿐입니다. 전체 데이터를 검증하려면 하단 상태 표시줄을 **`Column profiling based on entire data set`**으로 전환해야 합니다. |
| **5** | **"Incremental Refresh에서 `>= RangeStart`와 `<= RangeEnd` 조건을 모두 포함으로 설정했다."** | 양쪽 모두 등호(`>=`, `<=`)를 넣으면 파티션 경계 시각 데이터가 두 파티션에 **중복 적재**됩니다. 반드시 한쪽은 포함, 다른 쪽은 미포함(**`>= RangeStart` AND `< RangeEnd`**)으로 설정해야 합니다. |
| **6** | **"Auto Date/Time 옵션을 켠 채 거래 테이블의 날짜 컬럼으로 `SAMEPERIODLASTYEAR`를 계산했다."** | 거래가 없는 주말/휴일이 빠진 테이블에서는 시계열 함수가 누락되거나 왜곡됩니다. 반드시 **연속된 모든 날짜가 담긴 별도 Date Dimension을 생성해 `Mark as Date Table`로 지정**하고, `Auto Date/Time`은 비활성화해야 합니다. |
| **7** | **"Lakehouse T-SQL View 위에 Direct Lake 시맨틱 모델을 만들면 가장 빠르다."** | Direct Lake는 물리적 **Delta 테이블**에만 직접 연결됩니다. T-SQL View를 참조하면 자동으로 **DirectQuery 모드로 Fallback**되어 기대한 인메모리 속도가 나오지 않습니다. |
| **8** | **"다중 팩트 모델(Sales + Budget)에서 차원 간 슬라이서 연동을 위해 모든 관계에 `Both(양방향)` 필터를 켰다."** | 양방향 관계는 모호한 경로(Ambiguity)와 심각한 성능 저하를 일으킵니다. **1:N 단방향**을 유지하고 필요시 특정 측정값 내부에서만 `CROSSFILTER(..., Both)`를 쓰거나 비주얼 레벨 필터를 사용하십시오. |
| **9** | **"Deployment Pipeline으로 Dev → Prod 배포만 실행하면 즉시 운영 DB 데이터를 보여준다."** | **Deployment Rules(Data source / Parameter rules)**를 대상(Test/Prod) 단계에 설정하지 않으면 Prod 모델이 여전히 Dev DB를 참조합니다. 규칙 설정 후 재배포 및 데이터 새로 고침을 실행해야 운영 데이터가 반영됩니다. |
| **10** | **"Capacity Metrics App에서 백그라운드 Spark 작업이 폭주할 때 즉시 Background 작업만 차단된다."** | Fabric은 **Smoothing(Background 24시간, Interactive 5분)**으로 부하를 분산하다가 누적 부채가 임계치를 넘기면 **Interactive Delay(대화형 보고서 20초 지연) → Interactive Rejection → Background Rejection** 순으로 스로틀링을 발동합니다. |

---

## 5. 학습 콘텐츠 구성 안내

- **[Domain 1: OneLake · 레이크하우스 · 수집](./domain1.md)**: OneLake/Shortcuts 무복사 아키텍처, V-Order & OPTIMIZE/VACUUM, Lakehouse vs Warehouse vs Eventhouse 의사결정, Data Pipelines vs Dataflows Gen2 vs Mirroring, OPDG/VNet 게이트웨이, Medallion 3계층 설계.
- **[Domain 2: 데이터 변환 · 전처리](./domain2.md)**: Power Query M 고급 패턴, 6대 Merge Join Kind & Unpivot Other Columns, Query Folding 심화 및 Query Diagnostics, Spark High Concurrency & `notebookutils`, Warehouse T-SQL(`CTAS`/`MERGE`), SCD Type 2, Incremental Refresh & Privacy Levels.
- **[Domain 3: 시맨틱 모델링 · DAX 최적화](./domain3.md)**: Star Schema & Role-Playing Dimension, Import/DirectQuery/Direct Lake/Dual/Composite 비교, Row vs Filter Context & Context Transition, `CALCULATE` 수정자/Time Intelligence/`VAR`/Calculation Groups, VertiPaq 인코딩, Performance Analyzer, DAX Studio(SE vs FE), TMDL & BPA.
- **[Domain 4: 시각화 · 거버넌스 · ALM](./domain4.md)**: Drill-through/Bookmarks/Field Parameters, Interactive vs Paginated Report(.rdl), Workspace Role & Static/Dynamic RLS/OLS, Promoted vs Certified, Purview 민감도 레이블 & Lineage, Deployment Pipelines & Git(`.pbip`/PBIR/TMDL), Fabric F-SKU CU/Smoothing/Bursting/Throttling.
- **[대백과 용어사전](./glossary.md)**: 시험 직전 빠른 검색이 가능한 85+ 핵심 용어 완벽 정리.
