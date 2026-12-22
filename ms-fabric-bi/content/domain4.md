# Domain 4: 시각화 · 거버넌스 · ALM (20%)

> **도메인 핵심 비중**: 전체 시험의 **20%** (CBT 400문항) · PL-300 "Visualize and analyze the data / Deploy and maintain assets" 및 DP-600 "Manage the analytics development lifecycle / Security & Governance" 핵심 영역입니다.

---

## 1. Power BI 리포트 UX · 인터랙션 · 스토리텔링 최적화

우수한 리포트는 한 페이지에 차트 20개를 채우는 것이 아니라, **점진적 탐색(Progressive Disclosure)**과 **낮은 쿼리 부하**를 동시에 달성합니다.

### 1.1 고급 탐색 패턴: Drill-through · Tooltip · Bookmarks

| 기능 | 동작 방식 및 사용자 경험 | 핵심 구성 및 시험 함정 |
| :--- | :--- | :--- |
| **Drill-down / Expand** | 동일 차트 내부의 계층(`Year → Quarter → Month`)을 파고듦 | `Go to next level` vs `Expand all down one level` 차이 구분 |
| **Drill-through (드릴스루)** | 요약 차트의 특정 항목(예: `Seoul` 지점) 우클릭 → **상세 내역 전용 페이지**로 해당 필터 컨텍스트(`Seoul`)를 물고 이동 | 대상 페이지의 **Drill-through filters** 영역에 키 컬럼(`City`) 배치 (`Keep all filters` 옵션으로 상위 슬라이서 유지 여부 결정). 자동 생성되는 뒤로가기 버튼 활용 |
| **Report Page Tooltip** | 차트 막대 위에 **마우스를 올릴 때(Hover)** 미니 상세 보고서 페이지를 팝업으로 표시 | 페이지 크기 `Tooltip` 설정 + `Page information → Allow use as tooltip = ON` |
| **Bookmarks & Selection Pane** | 특정 시점의 필터 상태, 정렬, 비주얼 숨김/표시(Selection Pane)를 스냅샷 저장 후 버튼에 연결 | **함정**: Bookmark 생성 시 `...` 메뉴에서 **`Data` 체크를 끄지 않으면** 사용자가 방금 선택한 슬라이서까지 초기화됨! 레이어 전환용 북마크는 보통 **`Data = OFF`, `Display = ON`, `Selected visuals` 선택** |

### 1.2 Field Parameters vs What-If Parameters vs Dynamic Format Strings

- **Field Parameters (필드 매개변수 — 모던 동적 UX의 정석)**:
  - Modeling → New parameter → **Fields**를 통해 사용자가 슬라이서로 차트의 **측정값(`[Sales]`, `[Profit]`, `[Margin %]`)** 또는 **X축 차원(`Region`, `Category`, `Brand`)**을 자유롭게 바꿀 수 있습니다.
  - 과거처럼 차트 5개를 겹쳐 놓고 Bookmark로 숨김/표시를 전환하는 구식 방식보다 **비주얼 수 80% 감소, 유지보수 단순화, 쿼리 성능 대폭 향상** 효과를 줍니다.
- **Numeric Range Parameter (What-If 시뮬레이션)**:
  - `GENERATESERIES(0, 0.30, 0.01)` 테이블과 `SELECTEDVALUE()` 측정값을 자동 생성해 "할인율 +5% 조정 시 예상 영업이익 변화" 같은 민감도 시뮬레이션 슬라이서를 제공합니다.
- **Dynamic Format Strings for Measures**:
  - 측정값 서식을 `Format = Dynamic`으로 설정하면 DAX 조건에 따라 동일 측정값이 통화 기호(`$#,##0`, `₩#,##0`, `€#,##0`)나 단위(`K`, `M`)를 동적으로 변경해 표시합니다. (문자열을 반환해 차트에 못 그리는 `FORMAT()` 함수의 단점을 해결!)

### 1.3 Edit Interactions · Sync Slicers · 성능 & 접근성(Accessibility)

1. **Edit Interactions (`Format → Edit interactions`)**:
   - 차트 A를 클릭했을 때 차트 B가 어떻게 반응할지 3가지 중 하나로 지정합니다:
     - **Filter (깔때기)**: 해당 항목만 남기고 나머지 완전히 걸러냄
     - **Highlight (원형 차트/부분 강조 — 기본값 일부)**: 전체 막대는 유지한 채 선택 비중만 진하게 강조 (주의: 카드나 꺾은선 차트에는 Highlight 없음)
     - **None (금지 아이콘)**: 상호작용 차단 (예: 전사 목표 KPI 카드나 기준선 차트는 다른 차트 클릭 시 변하지 않도록 `None` 설정)
2. **Sync Slicers (`View → Sync slicers`)**:
   - 1페이지의 `Year` 슬라이서를 바꿨을 때 2, 3페이지에서도 동기화되도록 설정합니다(실제 2, 3페이지 화면에 슬라이서를 **보이게(Visible)** 할지, 화면엔 숨긴 채 **필터만 동기화(Sync)**할지 체크박스로 분리 제어).
3. **Query Reduction (`Options → Query reduction`)**:
   - 슬라이서·필터 클릭 시마다 즉시 DAX 쿼리가 날아가는 DirectQuery 환경에서는 **'Add an Apply button to each slicer / filter pane'**을 켜서 여러 필터를 고른 뒤 한 번에 쿼리를 전송하도록 최적화합니다.
4. **접근성(Accessibility) 3대 체크리스트**:
   - **Tab Order** (`Selection Pane → Tab order`): 키보드 `Tab` 이동 순서 논리적 정렬 (장식용 도형은 Tab 순서에서 제외)
   - **Alt Text**: 모든 핵심 비주얼에 스크린 리더용 동적/정적 대체 텍스트 작성
   - **Colorblind-safe Palette & Contrast**: 빨강/초록만으로 Good/Bad를 구분하지 않고 아이콘·레이블·고대비 팔레트(최소 4.5:1 대비) 병행

### 1.4 Interactive Report(.pbix) vs Paginated Report(.rdl) vs Dashboard

| 비교 항목 | **Power BI Report (.pbix)** | **Paginated Report (.rdl)** | **Power BI Service Dashboard** |
| :--- | :--- | :--- | :--- |
| **주요 목적** | 다차원 인터랙티브 탐색, 드릴다운, 슬라이싱 | **수만 행 전체가 잘림 없이 인쇄·PDF·Excel로 출력되는 정형 문서** (송장, 월간 원장) | 여러 보고서의 핵심 KPI 타일(Tile)을 **단일 캔버스에 요약 모니터링** |
| **제작 도구** | Power BI Desktop / Web | **Power BI Report Builder** | Power BI Service (Pin Tile 기능) |
| **핵심 제약/특징** | 테이블 비주얼은 스크롤 영역만 PDF로 내보내짐 | 픽셀 단위 페이지 분할(Page Break), 헤더/푸터 반복 완벽 제어 | 슬라이서 교차 필터 불가, **Data Alerts (임계치 초과 이메일/Teams 알림)** 설정 가능 |

---

## 2. 보안 아키텍처: Workspace Roles · RLS · OLS · OneLake Security

보안 설정은 PL-300과 DP-600 양쪽에서 **가장 치명적인 오답 함정**이 집중되는 영역입니다.

### 2.1 Workspace Roles 4단계 & RLS 적용 여부 (절대 암기!)

| Workspace Role | 아이템 생성/편집/삭제 | 권한 관리 & App 게시 | 시맨틱 모델/보고서 읽기 | **RLS (행 수준 보안) 적용 여부** |
| :--- | :---: | :---: | :---: | :---: |
| **Admin** | ✅ (전체 + 워크스페이스 삭제) | ✅ | ✅ | ❌ **우회 (모든 행 조회)** |
| **Member** | ✅ | ✅ (Admin 추가 제외) | ✅ | ❌ **우회 (모든 행 조회)** |
| **Contributor** | ✅ (생성·편집·게시) | ❌ (기본 권한 관리 불가) | ✅ | ❌ **우회 (모든 행 조회)** |
| **Viewer** | ❌ (읽기 전용) | ❌ | ✅ | ✅ **정상 적용 (필터링됨!)** |

> [!CAUTION]
> **시험 최고 빈출 함정**:
> *"영업 담당자 500명이 자신이 속한 지역의 매출만 보도록 RLS를 구성했다. 그런데 영업 담당자에게 보고서 피드백을 받으려고 Workspace **Contributor** 역할을 주었더니 타 지역 매출이 다 보인다. 원인과 해결책은?"*
> → **원인**: RLS는 오직 **`Viewer`** 역할(또는 별도 Workspace App의 일반 수신자)에게만 강제됩니다. `Admin`, `Member`, `Contributor`는 데이터 수정 권한이 있는 작성자 등급이므로 RLS를 우회합니다.
> → **해결책**: 500명의 역할을 **`Viewer`**로 내리거나, 워크스페이스 접근 권한 없이 **Power BI App(Audience)**으로만 배포합니다.

### 2.2 Static RLS vs Dynamic RLS 구현 및 검증

1. **Static RLS (고정 역할 기반)**:
   - `[Region] = "Korea"`, `[Region] = "Japan"`처럼 부서/지역 수만큼 역할을 수동으로 여러 개 생성합니다. 지역이 5개 이하로 고정적일 때만 간단히 씁니다.
2. **Dynamic RLS (사용자 계정 기반 — 엔터프라이즈 표준)**:
   - 단 **하나의 역할(Role)**만 만들고, 현재 로그인한 사용자의 UPN(이메일)을 반환하는 **`USERPRINCIPALNAME()`** 함수를 보안 매핑 테이블(`DimSecurityUser[Email] = USERPRINCIPALNAME()`)에 필터로 겁니다.
   - **주의 (`USERPRINCIPALNAME()` vs `USERNAME()`)**: Power BI Service 클라우드 환경에서는 둘 다 이메일(`user@company.com`)을 반환하는 경우가 많지만, 로컬 Desktop/온프레미스 환경에서 `USERNAME()`은 `DOMAIN\user` 형식을 반환할 수 있으므로 **클라우드 표준은 항상 `USERPRINCIPALNAME()`**을 사용합니다.
   - **다대다(M:N) 보안 매핑 필터 전파**: 한 사용자가 여러 부서를 보고 한 부서에 여러 사용자가 있는 경우(`DimUserSecurity (*) ← (1) DimDepartment (1) → (*) FactSales`), 보안 테이블에서 차원 테이블 방향으로 필터가 넘어가야 할 때 관계 설정에서 **`Apply security filter in both directions`**를 체크하거나 DAX `IN` / `CONTAINS` 패턴을 사용합니다.

#### RLS 배포 필수 2단계 검증
1. **Desktop 테스트**: `Modeling → View as`에서 해당 역할 + **`Other user` (특정 직원 이메일 입력)**를 동시에 체크하여 화면에 데이터가 정확히 걸러지는지 확인합니다.
2. **Service 사용자 매핑**: 게시 후 Power BI Service에서 시맨틱 모델 `... → Security` 메뉴로 들어가 **해당 Role에 Microsoft Entra ID 보안 그룹 또는 사용자 계정을 추가**해야 실제 적용됩니다! (Desktop에서 역할만 만들어 게시하면 아무도 매핑되지 않음)

### 2.3 Object-Level Security (OLS) · Build Permission · Service Principal

| 보안/권한 기능 | 통제 대상 | 동작 및 시험 핵심 |
| :--- | :--- | :--- |
| **RLS (Row-Level Security)** | 특정 테이블의 **행(Row)** | 조건에 맞지 않는 행만 숨김 (컬럼/테이블 존재는 보임) |
| **OLS (Object-Level Security)** | 특정 **테이블(Table) 또는 컬럼(Column) 자체** | Tabular Editor 등으로 설정. 권한 없는 사용자에게는 해당 컬럼(예: `Salary`, `Cost`)의 존재와 메타데이터 자체가 완전히 차단됨 (**단, 해당 컬럼을 쓰는 기존 비주얼을 열면 비주얼 오류 발생** → 대상자별 별도 보고서 분리 필요) |
| **Build Permission** | 시맨틱 모델 재사용 권한 | 사용자는 새 Excel 피벗 테이블(Analyze in Excel), 새 Power BI 보고서(Live Connection), 또는 Composite 모델을 구축할 수 있음 (`Read`만 주면 기존 보고서 조회만 가능) |
| **Power BI App & Audiences** | 워크스페이스 외부 대규모 배포 | 개발 중인 중간 자산은 숨기고 승인된 보고서만 App으로 묶어 배포. 단일 App 내에서도 **최대 25개 Audience 그룹**별로 노출할 보고서 페이지 차등화 가능 |
| **Service Principal** | API / CI-CD / 자동화 인증 | 개인 사용자 계정이 아닌 Microsoft Entra ID 앱(Service Principal)으로 REST API·Git·Deployment Pipeline 실행 (Admin Portal에서 보안 그룹 허용 필요) |

---

## 3. 거버넌스 · Microsoft Purview · Lineage · Endorsement

### 3.1 Item Endorsement (Promoted vs Certified)

전사 조직에서 동일한 이름의 시맨틱 모델(`Sales_v1`, `Sales_Final`, `Sales_RealFinal`)이 난립하는 것을 막기 위해 OneLake Data Hub에서 신뢰 등급 배지를 부여합니다.

| 등급 | 의미 | 부여 권한자 (핵심 시험 구분!) |
| :--- | :--- | :--- |
| **Promoted (승격됨)** | 작성자/팀이 "이 모델은 다른 사람도 재사용할 만큼 잘 정리되었다"고 **자체 권장** | 해당 아이템에 **쓰기(Write) 권한이 있는 Admin / Member / Contributor 누구나** |
| **Certified (인증됨)** | 중앙 CoE/데이터 거버넌스 팀의 공식 감사(문서화·정확성·보안)를 통과한 **전사 표준 골든 데이터셋** | **Admin Portal → Tenant settings → Certification**에 명시적으로 등록된 **공인 검토자(Authorized Reviewers) 보안 그룹 멤버만** 부여 가능 |

### 3.2 End-to-End Lineage View & Impact Analysis

- **Lineage View (계보 보기)**: 워크스페이스 상단 View 전환에서 Lineage를 선택하면 `외부 SQL Server → Data Pipeline / Dataflow Gen2 → Lakehouse → Semantic Model → 15개의 Power BI 보고서 & 대시보드`로 이어지는 전체 흐름을 그래픽으로 확인합니다.
- **Impact Analysis (영향도 분석)**: 특정 시맨틱 모델이나 Lakehouse 테이블의 스키마를 수정하기 전 `Impact analysis` 아이콘을 클릭하면 **다른 워크스페이스(Cross-workspace)에 걸쳐 연결된 다운스트림 보고서가 총 몇 개인지, 몇 명의 사용자가 조회했는지** 즉시 집계해주며, 영향받는 담당자들에게 일괄 알림 메일을 보낼 수 있습니다.

### 3.3 Microsoft Purview 민감도 레이블(Sensitivity Labels) & Downstream Inheritance

- **정보 보호 통합**: 시맨틱 모델이나 Lakehouse에 `Confidential - Internal Only` 또는 `Highly Confidential - Finance` 같은 Purview MIP(Microsoft Information Protection) 레이블을 지정합니다.
- **Downstream Inheritance (하위 전파 상속)**:
  1. 시맨틱 모델에 `Highly Confidential` 레이블을 붙이면, 이를 연결해 새로 만든 모든 **Power BI 보고서와 대시보드**에 해당 레이블이 자동 상속됩니다.
  2. 사용자가 보고서 데이터를 **Excel(.xlsx), PDF, PowerPoint(.pptx)** 파일로 내보내기(Export)할 때 **Purview 암호화 및 파일 레이블 보호가 내보낸 파일 안까지 그대로 따라가서** 비인가 외부인이 파일을 열지 못하게 차단합니다!
  - *(전제 조건)* Admin Portal에서 `Information protection` 및 `Apply sensitivity labels from data sources / Downstream inheritance` 설정이 활성화되어야 합니다.

### 3.4 Fabric Admin Portal · Monitoring Hub · Activity Log 감사

- **Tenant Settings 최소 권한 통제**: Admin Portal에서 `Export to Excel/CSV`, `Publish to web (익명 공개 URL — 기밀 유출 최대 위험!)`, `External guest sharing`, `Copilot & Azure OpenAI`, `Git integration` 등의 기능을 **'Entire organization'이 아닌 특정 보안 그룹 단위**로 제한합니다.
- **Monitoring Hub**: 테넌트/워크스페이스 내에서 현재 실행 중이거나 최근 실패한 Data Pipeline, Spark Notebook, Dataflow Gen2, Semantic Model 새로 고침 이력을 실시간 통합 추적하고 오류 로그를 확인합니다.
- **Activity Log & 감사 보존**: Microsoft Purview Audit 및 Power BI/Fabric Activity Events REST API(`GetActivityEvents`)는 최대 30일(또는 감사 보관 정책 범위)의 상세 사용자 행위(누가, 언제, 어떤 보고서를 조회/내보내기/공유했는지)를 기록하므로, 장기 규제 감사를 위해 Fabric Pipeline/Notebook으로 주기적 추출해 Lakehouse 감사 테이블에 적재하는 것이 아키텍처 모범 사례입니다.

---

## 4. ALM (Deployment Pipelines · Git) & Fabric Capacity FinOps

### 4.1 Deployment Pipelines (Dev → Test → Prod) & Deployment Rules

엔터프라이즈 운영 보고서를 Production 워크스페이스에서 직접 수정하면 작업 중 오류가 즉시 임원 화면에 노출됩니다.

```text
[Development Workspace]  ──(Deploy + Test Rules)──▶  [Test Workspace]  ──(Deploy + Prod Rules)──▶  [Production Workspace]
   (Dev DB / 소량 샘플)                                (UAT 검증 환경)                                (Prod DB / 전체 데이터 + App)
```

1. **지원 워크스페이스 요구사항**: 파이프라인에 할당되는 모든 워크스페이스는 **Fabric Capacity(F-SKU) 또는 Power BI Premium(P-SKU / PPU)** 용량 위에 있어야 합니다.
2. **Compare & Selective Deploy**: 배포 전 두 단계 간 스키마/정의 차이(New, Different, Identical)를 비교하고, 완성된 특정 보고서·모델·파이프라인만 선별 배포합니다.
3. **Deployment Rules (핵심 시험 출제!)**:
   - Dev 단계의 시맨틱 모델은 `dev-sql-db`를 바라보고 있고, Prod로 옮긴 뒤에는 `prod-sql-db`를 바라봐야 합니다.
   - **Data source rules** 및 **Parameter rules**는 **대상(Target) 단계(Test 또는 Prod)의 시맨틱 모델 아이콘 설정**에서 구성합니다.
   - **주의**: 첫 배포 시에는 아직 Prod에 모델이 없으므로 먼저 1차 Deploy를 수행한 뒤, Prod 단계에서 **Deployment Rules(Prod DB URL / Prod Parameter)**를 설정하고, **다시 재배포(또는 Prod 모델 Refresh)**를 실행해야 운영 DB 데이터가 로드됩니다!

### 4.2 Git Integration & PBIP (Power BI Project) 협업 워크플로

과거 `.pbix` 파일은 압축된 단일 바이너리(Zip)였기 때문에 Git에 올려도 변경 라인 비교(Diff)나 두 개발자의 작업 병합(Merge)이 불가능했습니다.

| 포맷 / 구성요소 | 구조 및 특징 | Git 협업 장점 |
| :--- | :--- | :--- |
| **`.pbip` (Power BI Project)** | 바이너리 `.pbix`를 대체하는 **텍스트 파일 기반 폴더 구조** | Git Diff, Pull Request 코드 리뷰, CI/CD 자동화 완벽 지원 |
| **`.Report` 폴더 (PBIR)** | 보고서 페이지, 비주얼 위치, 필터, 바인딩을 구조화된 **JSON(PBIR)** 파일들로 분리 저장 | 페이지별/비주얼별 변경 사항 라인 단위 추적 가능 |
| **`.SemanticModel` 폴더 (TMDL)** | 테이블, 컬럼, 관계, DAX 측정값, RLS 역할을 **YAML 유사 텍스트(TMDL)** 파일로 저장 | 두 개발자가 서로 다른 측정값 파일이나 테이블 TMDL을 동시 수정 후 Git Merge 가능 |

#### 엔터프라이즈 Git 브랜칭 모범 사례
1. **Shared Dev Workspace**를 Git `main` (또는 `dev`) 브랜치에 연결합니다.
2. 개발자 A와 B는 각각 자신의 **격리된 개인 Feature Workspace**를 생성한 뒤, `Branch out to new workspace` 기능으로 각자의 `feature/sales-kpi`, `feature/rls-fix` 브랜치에 연결해 독립적으로 작업·커밋합니다.
3. Azure DevOps / GitHub에서 **Pull Request(PR)**로 코드 리뷰 및 BPA 검증을 통과해 `main`에 병합되면, Shared Dev Workspace에서 **`Update all`**을 눌러 변경분을 동기화하고 Deployment Pipeline으로 Test → Prod 승격을 진행합니다.

### 4.3 Fabric Capacity (F-SKU) · CU · Smoothing · Bursting · Throttling

Microsoft Fabric의 모든 워크로드(Data Factory, Spark, Warehouse, Eventhouse, Power BI)는 개별 과금이 아니라 **하나의 통합 F-SKU Capacity 풀(CU: Capacity Units, 예: F2=2 CU, F64=64 CU)**을 공유합니다.

#### F64 임계점(Threshold)의 의미 (시험/실무 핵심)
- **F64 이상(F64, F128, ...)**: 일반 보고서 소비 전용 사용자에게 **Power BI Pro 라이선스가 없어도(Free 라이선스만으로) 공유된 Power BI 보고서/App 조회가 가능**합니다! (단, 보고서 제작·게시자 Contributor+는 여전히 Pro 또는 PPU 필요)
- **F64 미만(F2 ~ F32)**: 개발·중소 규모 테스트에 유리하지만, **보고서를 조회하는 모든 최종 사용자에게도 Power BI Pro 라이선스가 필요**합니다.

#### Smoothing · Bursting · Throttling 동작 원리 (DP-600 최고 빈출!)

| 메커니즘 | 동작 시간 윈도우 / 조건 | 작동 방식 및 운영 영향 |
| :--- | :--- | :--- |
| **Bursting** | 순간 워크로드 급증 시 | 할당된 F-SKU CU보다 순간적으로 더 많은 컴퓨팅 파워(예: Spark 코어, 대형 DAX 쿼리)를 빌려와 작업을 빠르게 끝냄 |
| **Interactive Smoothing** | **5분** (최소 5분 이상 분산) | 사용자가 보고서 슬라이서를 클릭할 때 발생하는 대화형 DAX 쿼리 CU 부하를 최소 5분 창에 걸쳐 평활화(Smoothing) |
| **Background Smoothing** | **24시간** | Spark 노트북, Data Pipeline, 예약 Import 새로 고침 등 백그라운드 작업의 거대한 CU 스파이크를 **24시간(1,440분) 동안 균등 분할 과금**하여 피크 시간 충돌 완화 |
| **Throttling (스로틀링 3단계)** | 누적 Carryforward(부채) 임계치 초과 시 | 1️⃣ **Interactive Delay** (10분+ 초과 시 대화형 보고서 응답 의도적 20초 지연)<br>2️⃣ **Interactive Rejection** (60분+ 초과 시 신규 대화형 쿼리 거부 오류)<br>3️⃣ **Background Rejection** (24시간+ 초과 시 예약 새로 고침/파이프라인 실행 차단) |

### 4.4 Microsoft Fabric Capacity Metrics App & Surge Protection / Pause-Resume

- **Fabric Capacity Metrics App**: 용량 관리자가 반드시 설치해 모니터링하는 공식 앱입니다.
  - **Compute 페이지**: 시간대별 CU % Utilization(100% 선 기준), **Interactive vs Background CU 비중**, **Carryforward(Overages/Add/Burndown)** 그래프, 그리고 하단 테이블에서 **가장 많은 CU를 소모한 Top Item(예: 특정 비효율 Dataflow Gen2 또는 DAX 모델)**을 식별해 튜닝 및 비용 차지백(Chargeback)을 수행합니다.
- **Surge Protection (급증 보호)**: 특정 백그라운드 작업이 전체 용량 CU를 잠식해 대화형 사용자 보고서까지 스로틀링되는 것을 막기 위해, 백그라운드 작업이 사용할 수 있는 최대 CU 상한선을 제한하는 기능입니다.
- **Pause & Resume 과금 주의점**:
  - Azure Portal에서 F-SKU 용량을 **Pause**하면 **컴퓨팅(CU) 과금은 즉시 중단**되지만, 이미 저장된 **OneLake 스토리지 비용은 계속 부과**됩니다.
  - 또한 Pause 시 해당 용량에 속한 모든 워크스페이스의 보고서 조회 및 파이프라인 실행이 즉시 불가능해지므로, 개발(Dev) 용량은 퇴근 후/주말에 Pause 자동화하고 운영(Prod) 용량은 24시간 가동(필요시 Autoscale/Resize)하는 전략을 취합니다.


---

## 5. 심화 실전: 시각화 선택 기준 · Git `.pbip` 구조 · Throttling 대응 런북

### 5.1 비즈니스 목적별 최적 Power BI 비주얼 선택 매트릭스 (PL-300 핵심)

| 분석 목적 / 질문 | 최적 비주얼 | 피해야 할 비주얼 및 이유 |
| :--- | :--- | :--- |
| **목표(Target) 대비 현재 실적 추세 비교** | **KPI Visual** 또는 **Bullet / Combo Chart (Line & Clustered Column)** | Pie Chart (목표 대비 달성률과 시간 추이 표현 불가) |
| **두 수치 변수 간의 상관관계 및 이상치(Outlier) 탐지** | **Scatter Chart (분산형 차트)** + Play Axis(시간 변화) | Clustered Bar Chart (두 연속형 변수의 상관 분포 파악 불가) |
| **누적 증감 요인 분해 (기초 잔액 → +수익 → -비용 → 기말 잔액)** | **Waterfall Chart (폭포 차트)** | Stacked Column Chart (양수/음수 증감 흐름 직관성 부족) |
| **특정 KPI(예: 반품률 급증)의 핵심 기여 요인 통계 분석(AI)** | **Key Influencers** (회귀/의사결정 트리 기반 영향 요인 랭킹) | 일반 Table (수십 개 차원 조합 중 통계적 유의 인자 자동 발견 불가) |
| **다차원 계층을 사용자가 클릭하며 자유롭게 원인 드릴다운(AI)** | **Decomposition Tree (분해 트리)** | 고정된 Matrix (사전 정의된 1가지 드릴 순서만 강제됨) |
| **자연어 질문("2026년 서울 지역 최고 매출 제품은?") 즉시 응답** | **Q&A Visual** (모델의 **Synonyms / 동의어** 및 Linguistic Schema 사전 구성 필수!) | 일반 Slicer + Card (미리 정의되지 않은 임의 조합 질문 대응 불가) |

- **Q&A 정확도를 높이는 PL-300 핵심 팁**: 모델 뷰에서 컬럼/측정값에 사용자가 실제로 부르는 동의어(**Synonyms**, 예: `Revenue` 컬럼에 `"Sales"`, `"Turnover"`, `"매출"` 추가)를 등록하고, 불필요한 기술 ID 컬럼(`CustomerSK`)은 보고서 보기에서 **Hide** 처리해야 Q&A 오인식을 막을 수 있습니다.

### 5.2 Git 통합 `.pbip` 폴더 구조 & Azure DevOps CI/CD 흐름

Power BI Desktop에서 `Save as → Power BI Project files (*.pbip)`로 저장하면 아래와 같은 텍스트 기반 디렉터리가 생성됩니다.

```text
EnterpriseSales.pbip                <-- 프로젝트 진입점 메타데이터 JSON
├── EnterpriseSales.Report/         <-- 보고서 레이아웃 폴더 (PBIR 포맷)
│   ├── definition.pbir             <-- 연결된 SemanticModel 참조 경로
│   └── definition/
│       └── pages/                  <-- 페이지별·비주얼별 JSON 파일 (Git Diff 가능!)
└── EnterpriseSales.SemanticModel/  <-- 시맨틱 모델 폴더 (TMDL 포맷)
    ├── definition.pbism
    └── definition/
        ├── model.tmdl
        ├── relationships.tmdl
        ├── roles/                  <-- RLS 역할 정의 .tmdl
        └── tables/
            ├── FactSales.tmdl      <-- 테이블 컬럼·파티션·Measure DAX 코드!
            └── DimDate.tmdl
```

- **CI/CD 자동화 가치**: Pull Request가 올라오면 Azure DevOps Pipeline이 `.SemanticModel/definition/tables/*.tmdl` 파일만 파싱해 **BPA 규칙 위반(예: 양방향 관계 추가 여부, `FORMAT` 누락)을 자동 검증**하고 통과 시에만 `main` 브랜치 병합 및 Fabric REST API(`UpdateFromGit`) 배포를 트리거할 수 있습니다.

### 5.3 Fabric Capacity Throttling 발생 시 단계별 대응 런북

Capacity Metrics App에서 과부하(100% 초과 및 Carryforward 누적)가 감지되었을 때의 체계적 트러블슈팅 순서입니다.

1. **1단계 — 주범 아이템 식별 (Top Consumers)**:
   - Capacity Metrics App → Compute 페이지에서 피크 시간대를 클릭하고 하단 **Timepoint Detail** 테이블에서 `CU (s)` 점유율 상위 1~3위 아이템(예: 15분마다 도는 무거운 Dataflow Gen2, `FILTER(Fact, ...)`가 들어간 DAX 보고서, V-Order 미적용 대량 Spark 작업)을 찾습니다.
2. **2단계 — 스케줄 분산 & Surge Protection 적용**:
   - 정각(00:00, 06:00, 09:00)에 몰려 있던 백그라운드 파이프라인과 Import 새로 고침 시간을 **30분~2시간 간격으로 분산(Staggering)**합니다.
   - 필요 시 **Surge Protection**을 켜서 백그라운드 작업이 가용 CU를 100% 독점해 대화형 사용자 보고서가 20초 지연(Interactive Delay)되는 현상을 차단합니다.
3. **3단계 — 코드/모델 최적화 후 Scale-Up 검토**:
   - Non-folding Dataflow Gen2를 Spark/Warehouse ELT로 전환하거나, Import 모델을 Direct Lake + V-Order로 재설계하고 불필요한 고카디널리티 컬럼을 제거합니다.
   - 모든 튜닝 후에도 지속적인 피크 초과가 발생하면 F-SKU를 한 단계 상향(예: F16 → F32)하거나 Autoscale을 검토합니다.

---

## 6. Domain 4 시험 직전 5분 핵심 체크리스트 (Exam Traps)

1. **"RLS를 설정했는데 Contributor 사용자가 모든 부서 데이터를 본다"**: **Workspace `Admin`, `Member`, `Contributor`는 RLS를 무조건 우회합니다!** 소비자는 반드시 **`Viewer`** 역할로 내리거나 **Power BI App**으로 배포하세요.
2. **"Desktop에서 RLS 역할을 만들고 게시했는데 사용자가 아무 데이터도 못 본다"**: Power BI Service 시맨틱 모델의 **`Security` 메뉴에서 해당 역할에 사용자 또는 Microsoft Entra ID 보안 그룹을 매핑**하지 않았기 때문입니다.
3. **"Promoted와 Certified 배지의 차이"**: `Promoted`는 쓰기 권한이 있는 누구나 지정 가능하지만, **`Certified`**는 Admin Portal에서 지정된 **공인 검토자 보안 그룹**만 부여할 수 있습니다.
4. **"Deployment Pipeline으로 Prod에 배포했는데 Prod 보고서가 Dev DB 데이터를 보여준다"**: Prod 단계에서 **Deployment Rules (Data source / Parameter rules)**를 설정하지 않았거나, 규칙 설정 후 **재배포 및 모델 새로 고침**을 누락했습니다.
5. **"일반 Free 라이선스 사용자에게도 Pro 라이선스 없이 Fabric 보고서를 보여주려면?"**: 워크스페이스를 **F64 이상(F64, F128...)** Fabric Capacity에 할당하고 사용자를 **Viewer / App 사용자**로 추가해야 합니다(F32 이하에서는 모든 조회자도 Pro 라이선스 필요).


---

## 7. 실전 코드 랩: Dynamic RLS · REST API 자동화 · Theme JSON 표준화

### 7.1 다대다(M:N) Dynamic RLS 모델링 정석 패턴

조직에서 한 명의 매니저가 여러 국가(`KR`, `JP`)를 담당하고, 한 국가에도 여러 매니저가 배정될 때(`M:N`)의 보안 설계입니다.

```dax
-- Bridge_UserCountry 테이블 구조: [UserEmail], [CountryCode]
-- 관계: Bridge_UserCountry (*) <--- (1) DimCountry (1) ---> (*) FactSales
-- 주의: DimCountry(1) -> Bridge_UserCountry(*) 방향이 기본이므로,
--       Bridge_UserCountry에서 DimCountry 쪽으로 필터가 넘어가게 하려면
--       두 테이블 관계에서 'Apply security filter in both directions'를 활성화하거나
--       아래와 같이 DimCountry 테이블 자체에 RLS DAX 필터를 작성합니다! (양방향 보안 필터 없이도 안전!)

-- DimCountry 테이블에 거는 RLS Role 필터 (추천 무결성 패턴):
DimCountry[CountryCode] IN
CALCULATETABLE(
    VALUES(Bridge_UserCountry[CountryCode]),
    Bridge_UserCountry[UserEmail] = USERPRINCIPALNAME()
)
```

- **왜 `IN CALCULATETABLE(...)` 패턴이 우수한가?**: 관계에 양방향 보안 필터(`Apply security filter in both directions`)를 켜지 않고도 한쪽 방향으로만 깔끔하게 필터링하므로 모델 내 다른 관계와 충돌하거나 모호성(Ambiguity)을 일으키지 않습니다.

### 7.2 엔터프라이즈 리포트 테마(JSON Theme) & 모바일 레이아웃

- **Custom Theme JSON (`View → Themes → Browse for themes`)**: 전사 브랜드 컬러(`dataColors`), 기본 폰트 패밀리, 카드/테이블 패딩, 색각 이상자 친화 팔레트(Colorblind-safe)를 단일 `.json` 파일로 표준화하여 모든 `.pbix`/`.pbip` 보고서에 일관 적용합니다.
- **Mobile Layout (`View → Mobile layout`)**: Power BI 모바일 앱에서 임원이 세로 화면으로 볼 때 데스크톱 가로 화면이 축소되어 글씨가 깨지는 것을 막기 위해 모바일 전용 캔버스에 핵심 KPI 카드와 추세 차트만 재배치합니다. (모바일 레이아웃에 없는 비주얼은 모바일 세로 보기에서 숨겨집니다.)
