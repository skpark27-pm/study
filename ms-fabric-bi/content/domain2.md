# Domain 2: 데이터 변환 · 전처리 (25%)

> **도메인 핵심 비중**: 전체 시험의 **25%** (CBT 500문항) · PL-300 "Prepare the data (Clean, transform, and load the data)"와 DP-600 "Prepare and serve data (Transform data using Power Query, Spark, T-SQL)" 핵심 영역입니다.

---

## 1. Power Query & M 언어 기반 정제·결합 패턴

Power Query는 PL-300과 DP-600 모두에서 가장 빈번히 테스트되는 데이터 준비 도구입니다. UI 클릭으로 생성되는 **M(Mashup) 언어**의 동작 방식과 단계별 순서가 성능과 정확성을 좌우합니다.

### 1.1 Merge Queries vs Append Queries 및 6가지 Join Kind

- **Append Queries (수직 통합 · SQL `UNION ALL`)**:
  - 동일한 컬럼 구조를 가진 여러 테이블(예: `Sales_2024`, `Sales_2025`, `Sales_2026`)을 위아래 행으로 이어 붙입니다.
  - **주의**: SQL `UNION`과 달리 **중복 행을 제거하지 않습니다(`UNION ALL`)**. 또한 **컬럼 이름(대소문자 포함)**이 정확히 일치해야 같은 열로 합쳐지며, 이름이 다르면 `null`이 채워진 새 열이 생깁니다.
- **Merge Queries (수평 조인 · SQL `JOIN`)**:
  - 공통 키 컬럼을 기준으로 좌측 테이블에 우측 테이블 컬럼을 옆으로 붙입니다. Power Query는 **6가지 Join Kind**를 제공합니다.

| Join Kind | 동작 설명 | PL-300 / DP-600 실전 활용 시나리오 |
| :--- | :--- | :--- |
| **Left Outer (기본값)** | 좌측 테이블 전체 행 유지 + 우측 일치 행 결합 | 매출(Fact)에 제품 마스터(Dim) 속성 보강 |
| **Right Outer** | 우측 테이블 전체 행 유지 + 좌측 일치 행 결합 | 전체 제품 목록 기준으로 판매 기록 유무 확인 |
| **Full Outer** | 양쪽 테이블의 모든 행 유지 (미매칭은 null) | 두 시스템 간 마스터 데이터 전체 대사(Reconciliation) |
| **Inner** | 양쪽 모두에 키가 존재하는 교집합 행만 유지 | 유효한 매핑이 검증된 레코드만 추출 |
| **Left Anti** | **좌측에만 존재하고 우측에 없는 행만 추출** | **고아 키(Orphan Keys) 탐지**, 마스터 테이블에 누락된 신규 제품 코드 감사 |
| **Right Anti** | **우측에만 존재하고 좌측에 없는 행만 추출** | 한 번도 팔리지 않은 미판매 제품(Dead Stock) 목록 추출 |

> [!WARNING]
> **Row Explosion (행 폭발) 함정**: `Left Outer` Merge 시 우측(차원) 테이블의 조인 키에 중복 값이 3건 있으면 좌측 행이 3배로 복제되어 **합계 금액이 3배로 뻥튀기**됩니다. Merge 전 반드시 우측 테이블 키에 `Remove Duplicates`를 적용하거나 유일성(Unique)을 검증해야 합니다.

### 1.2 Wide-to-Long 정규화: Unpivot Columns vs Unpivot Other Columns

Excel이나 회계 시스템에서 넘어온 보고서는 월별(`Jan`, `Feb`, ..., `Dec`) 또는 연도별(`2024`, `2025`) 컬럼이 가로로 뻗어 있는 경우가 많습니다. 이를 Star Schema에 바로 넣으면 Time Intelligence를 쓸 수 없으므로 반드시 **Unpivot**으로 세로 행(`Attribute`, `Value`)으로 내려야 합니다.

- **`Unpivot Only Selected Columns`**: 선택한 열만 세로로 내립니다. 내년에 `2027` 컬럼이 추가되면 무시되어 모델이 깨집니다.
- **`Unpivot Other Columns` (모범 사례)**: 고정할 식별자 열(예: `Region`, `Product`)만 선택하고 **나머지 모든 열을 Unpivot**합니다. 향후 새로운 월(`2027-01`)이 추가되어도 코드 수정 없이 자동으로 행으로 편입됩니다!
- **`Pivot Column`**: 반대로 Long 형태(Key-Value, 예: `Attribute = "Color"`, `"Size"`)를 분석용 컬럼으로 펼칠 때 사용하며, 수치 중복이 있을 경우 Aggregate Value Function(합계/개수/**Don't Aggregate**) 선택에 유의해야 합니다.

### 1.3 데이터 타입, Locale, 오류 및 Null 처리 원칙

| 작업 항목 | 모범 사례 | 흔한 오답 / 함정 |
| :--- | :--- | :--- |
| **Using Locale (로케일 지정 변환)** | 유럽식 날짜(`"25/12/2026"`)나 쉼표 소수점(`"1.234,56"`)은 우클릭 → `Change Type → Using Locale...`으로 원본 문화권(`English (UK)` / `German`)을 지정 | 기본 미국식(`MM/DD/YYYY`)으로 바로 Date 변환 시 13일 이후 날짜 전부 `Error` 발생 |
| **Fixed Decimal Number vs Decimal** | 통화·회계 금액은 부동소수점 오차 없는 **`Fixed Decimal Number` (Currency, 소수점 4자리 고정)** 사용 | `Decimal Number` (부동소수점) 사용 시 미세 반올림 오차 누적 |
| **Replace Values vs Fill Down/Up** | 병합된 Excel 셀의 빈 `null`을 위 값으로 채울 때는 `Transform → Fill → Down` 사용 | 빈 문자열 `""`은 `null`로 인식되지 않으므로 먼저 `Replace Values("" → null)` 후 `Fill Down` 실행 필요 |
| **Remove Errors vs Replace Errors** | 데이터 오류(Type Error)가 발생한 행을 통째로 버릴 때는 `Remove Errors`, 기본값(0 또는 null)으로 대체해 팩트 손실을 막으려면 `Replace Errors` 사용 | 오류를 방치하고 Load하면 예약 새로 고침 전체가 실패하거나 해당 행이 조용히 누락됨 |

### 1.4 Power Query Parameters & Custom Function 패턴

```powerquery
// [예시] 폴더 내 다수 CSV 파일을 동일한 규칙으로 정제하는 Custom Function (fnTransformSales)
(FileContent as binary) as table =>
let
    Source = Csv.Document(FileContent, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"OrderDate", type date},
        {"ProductKey", Int64.Type},
        {"Amount", Currency.Type}
    }),
    FilteredValid = Table.SelectRows(ChangedTypes, each [Amount] <> null and [Amount] > 0)
in
    FilteredValid
```

- **Parameters 활용**: `ServerName`, `DatabaseName`, `RangeStart`, `RangeEnd`, `MinYear` 등을 Parameter로 분리하면 Power BI Service의 **Deployment Rules** 및 **Incremental Refresh**와 즉시 연동됩니다.

---

## 2. Query Folding 진단 및 성능 최적화

**Query Folding**은 Power Query에서 작성한 변환 단계들(M 코드)을 Power BI/Fabric의 로컬 Mashup 엔진에서 처리하지 않고, **원본 데이터 소스(SQL Server, Fabric Warehouse, Snowflake, OData 등)가 이해하는 단일 네이티브 쿼리(SQL)로 번역하여 푸시다운(Pushdown) 실행**하는 핵심 메커니즘입니다.

### 2.1 왜 Query Folding이 결정적인가?

1. **네트워크·메모리 절감**: 1억 행 중 최근 1개월(100만 행)만 필요할 때, 폴딩이 되면 DB가 100만 행만 추려서 전송합니다. 폴딩이 깨지면 1억 행을 전부 네트워크로 내려받은 뒤 로컬 메모리가 터집니다.
2. **Incremental Refresh 필수 조건**: 증분 새로 고침(`RangeStart`/`RangeEnd`)은 파티션별로 날짜 `WHERE` 절을 원본에 내려보내야 하므로 **Query Folding이 깨지면 모든 파티션마다 전체 테이블을 풀 스캔**하게 됩니다.

### 2.2 Query Folding 검증 방법 2가지

| 도구 환경 | 확인 방법 | 폴딩 상태 해석 |
| :--- | :--- | :--- |
| **Power BI Desktop** | Applied Steps 각 단계 우클릭 → **`View Native Query`** | 메뉴가 **활성화**되어 있고 클릭 시 SQL `SELECT ... WHERE ...`가 보이면 해당 단계까지 **폴딩 성공** (비활성화 = 폴딩 중단) |
| **Fabric Dataflow Gen2** | Applied Steps 우측의 **Step Folding Indicator 아이콘** 확인 | 🟢 **녹색(Folding)** / 🔴 **회색·주황색(Not Folding)** / 🟡 **Unknown(일부 API/동적 소스)** |

### 2.3 Folding 유지 vs 파괴 연산 분류 및 단계 순서 규칙

| 폴딩 가능 (앞단에 배치!) | 폴딩을 깨뜨리는 연산 (Folding Breakers — 맨 뒤로!) |
| :--- | :--- |
| `Filter Rows` (`WHERE`) | **`Add Index Column`** (`Table.AddIndexColumn`) |
| `Remove / Keep Columns` (`SELECT`) | 복잡한 **Custom M 함수** 및 `Text.Split`/`Regex`류 일부 |
| `Group By` (`GROUP BY`) | 서로 다른 **Privacy Level** 소스와 조인/병합 |
| `Sort` (`ORDER BY`), `Keep Top Rows` (`TOP N`) | `Table.Buffer()` / `List.Buffer()` 명시적 메모리 버퍼링 |
| `Merge` (동일 소스 간 `JOIN`), `Append` (`UNION ALL`) | 기본 `Value.NativeQuery` 직접 SQL 입력 (**단, `[EnableFolding=true]` 옵션 지정 시 폴딩 재활성화 가능!**) |
| `Rename Columns`, 기본 산술·날짜 추출 (`Year`, `Month`) | 데이터 타입을 `Text` → `Date`로 강제 변환한 직후의 일부 복잡 파싱 |

```powerquery
// Value.NativeQuery 사용 시에도 후속 단계(예: Incremental Refresh RangeStart)가 폴딩되도록 하는 방법
let
    Source = Sql.Database(ServerParam, DbParam),
    NativeWithFolding = Value.NativeQuery(
        Source,
        "SELECT OrderID, OrderDate, CustomerKey, Amount FROM dbo.FactOrders",
        null,
        [EnableFolding = true]   // <-- 핵심 시험 포인트!
    ),
    FilteredIncremental = Table.SelectRows(NativeWithFolding, each [OrderDate] >= RangeStart and [OrderDate] < RangeEnd)
in
    FilteredIncremental
```

### 2.4 Dataflow Gen2 Fast Copy & Staging 아키텍처 & Query Diagnostics

- **Dataflow Gen2 Staging & Fast Copy**: CSV, SharePoint, Web API처럼 Query Folding이 지원되지 않는 대용량 소스거나 복잡한 교차 소스 조인이 필요할 때, Dataflow Gen2에서 **Enable staging**과 **Fast Copy**를 켜면 원본 데이터를 내부 고속 스테이징 Lakehouse로 먼저 벌크 적재한 뒤 Fabric SQL/Warehouse 엔진을 빌려 후속 변환과 Destination 적재를 병렬 가속합니다.
  - *주의*: 이미 단일 SQL 소스에서 완벽히 Query Folding이 일어나는 소규모 쿼리라면 불필요한 중간 스테이징을 끄는 것이 오히려 오버헤드를 줄일 수 있습니다.
- **Query Diagnostics**: Power BI Desktop `Tools → Start Diagnostics` / `Diagnose Step`은 각 Applied Step의 **Data Source Query 시간**, **Mashup Engine 평가 시간**, **발생한 SQL 요청 횟수**를 정밀 리포트로 보여줍니다. 겉보기에 한 번 호출될 것 같은 쿼리가 UI 미리보기나 Privacy 검사 때문에 DB를 5~10번 중복 타격하는 현상을 찾아낼 수 있습니다.

---

## 3. Pro-Code 데이터 엔지니어링: Spark / PySpark · T-SQL

대용량 데이터(수천만~수십억 행)나 복잡한 분산 처리에서는 Power Query 대신 **Fabric Spark Notebook** 또는 **Fabric Warehouse T-SQL**을 사용합니다.

### 3.1 Fabric Spark Notebook 고급 최적화 패턴

1. **High Concurrency Mode (세션 공유)**:
   - Data Pipeline에서 5개의 노트북을 연달아 또는 병렬로 실행할 때, 매번 새 Spark 클러스터 세션이 뜨는 데 1~2분씩 걸리면 총 5~10분이 낭비됩니다.
   - 워크스페이스 Spark 설정에서 **High Concurrency Mode**를 켜고 Pipeline/노트북에서 `session tag`를 공유하면 **단일 Spark 세션을 여러 노트북이 재사용**하여 기동 지연을 거의 0초로 줄입니다.
   - *제약 조건*: 동일 워크스페이스, 동일 사용자(또는 동일 실행 컨텍스트), 동일한 기본 Lakehouse 및 Spark Environment 설정이 일치해야 세션을 공유합니다.
2. **Parameter Cell & `notebookutils` (`mssparkutils`) 오케스트레이션**:
   - 노트북 첫 번째 코드 셀 우측 `...` → **Toggle parameter cell**을 활성화해 두면 Data Pipeline의 Notebook Activity가 런타임에 변수를 오버라이드할 수 있습니다.
   - 하나의 마스터 노트북에서 여러 하위 노트북을 병렬 DAG로 실행하려면 `notebookutils.notebook.runMultiple()`을 사용합니다.

```python
# Parameter Cell (Data Pipeline에서 전달됨)
env = "dev"
target_date = "2026-12-22"

# notebookutils를 이용한 DAG 병렬 실행 예시
DAG = {
    "activities": [
        {
            "name": "Load_DimCustomer",
            "path": "nb_silver_customer",
            "timeoutPerCellInSeconds": 300,
            "args": {"env": env}
        },
        {
            "name": "Load_DimProduct",
            "path": "nb_silver_product",
            "timeoutPerCellInSeconds": 300,
            "args": {"env": env}
        },
        {
            "name": "Load_FactSales",
            "path": "nb_gold_fact_sales",
            "timeoutPerCellInSeconds": 600,
            "dependencies": ["Load_DimCustomer", "Load_DimProduct"],
            "args": {"target_date": target_date}
        }
    ]
}
notebookutils.notebook.runMultiple(DAG)
```

### 3.2 Fabric Data Warehouse T-SQL (CTAS · MERGE · 제약 사항)

Fabric Warehouse는 분산 MPP SQL 엔진 위에서 동작하므로 **행 단위 루프(`CURSOR`, `WHILE` 건별 처리)를 피하고 집합 기반(Set-Based) ELT**를 작성해야 합니다.

```sql
-- CTAS (CREATE TABLE AS SELECT)를 이용한 고속 Gold 팩트 테이블 재구축
CREATE TABLE dbo.GoldFactSales_New
AS
SELECT
    s.SalesOrderID,
    d.DateKey,
    c.CustomerSurrogateKey,
    p.ProductSurrogateKey,
    s.Quantity,
    s.UnitPrice,
    s.Quantity * s.UnitPrice AS ExtendedAmount
FROM SilverLakehouse.dbo.silver_sales AS s
INNER JOIN dbo.DimDate AS d
    ON CAST(s.OrderDate AS DATE) = d.FullDate
INNER JOIN dbo.DimCustomer AS c
    ON s.CustomerID = c.CustomerNaturalID
    AND s.OrderDate >= c.ValidFrom AND s.OrderDate < c.ValidTo
INNER JOIN dbo.DimProduct AS p
    ON s.ProductID = p.ProductNaturalID;
```

- **Fabric Warehouse T-SQL 제약 사항 (시험 체크)**: 지원되는 T-SQL이 방대하지만 전통적인 온프레미스 SQL Server 기능 중 **Triggers, Indexed Views, XML/Spatial/CLR 타입, Cross-database 분산 트랜잭션, Primary/Foreign Key의 강제(Enforced) 무결성 제약**(`NOT ENFORCED` 메타데이터 용도로만 선언 가능!)은 지원되지 않습니다. 특히 **`PRIMARY KEY` / `FOREIGN KEY`는 반드시 `NONCLUSTERED NOT ENFORCED`**로만 선언해야 하며, 이는 시맨틱 모델이나 쿼리 옵티마이저 힌트 용도로 활용됩니다.

### 3.3 Surrogate Key & Slowly Changing Dimension (SCD Type 1 vs Type 2)

| SCD 유형 | 변경 처리 방식 | 과거 이력 보존 여부 | 실전 적용 예시 |
| :--- | :--- | :---: | :--- |
| **SCD Type 0** | 변경 불가 (원본 고정) | 영구 원본 유지 | 출생일, 최초 가입일, 주민등록번호 |
| **SCD Type 1** | **기존 행을 새 값으로 덮어쓰기(Overwrite)** | ❌ 이력 소멸 (현재 기준만 유지) | 고객 이름 오타 수정, 전화번호/이메일 갱신 |
| **SCD Type 2** | **기존 행 만료(`ValidTo`, `IsCurrent=0`) + 신규 버전 행 삽입(`ValidFrom`, `IsCurrent=1`)** | ✅ **거래 시점 기준 과거 이력 완벽 보존** | **고객 등급(Silver→Gold), 영업사원 소속 지점 이동, 제품 카테고리 재편** |
| **SCD Type 3** | 별도 컬럼(`PreviousRegion`, `CurrentRegion`)에 직전 값만 추가 보관 | ⚠️ 직전 1단계만 제한적 보존 | 연초 1회성 조직 개편 전후 비교 |

> [!IMPORTANT]
> **SCD Type 2 + Fact 적재의 핵심 규칙**:
> SCD Type 2 차원 테이블에는 반드시 비즈니스 키(`CustomerID`)와 구별되는 **대체 키(Surrogate Key, 예: `CustomerSK`)**가 있어야 합니다. Gold Fact 테이블에 매출을 적재할 때는 단순히 `CustomerID`로 조인하는 것이 아니라 **`Fact.OrderDate >= Dim.ValidFrom AND Fact.OrderDate < Dim.ValidTo`** 조건으로 조인해 해당 주문 시점에 유효했던 `CustomerSK`를 매핑해야 과거 매출이 사후 왜곡되지 않습니다.

---

## 4. 데이터 프로파일링 · 품질 검증 · 증분 새로 고침

### 4.1 Power Query Data Profiling 3대 지표

Power Query 편집기 상단 `View` 탭에서 활성화하는 3가지 데이터 품질 진단 기능입니다.

1. **Column Quality**: 각 컬럼 헤더 바로 아래에 **Valid(초록) / Error(빨강) / Empty(회색/null)** 백분율 막대를 표시합니다.
2. **Column Distribution**:
   - **Distinct**: 중복을 제거한 고유 값의 총 개수 (예: `[A, A, B, C]` → Distinct = **3**)
   - **Unique**: 전체 데이터에서 **단 1번만 등장하는 값**의 개수 (예: `[A, A, B, C]` → Unique = **2** (`B`, `C`))
   - *시험 팁*: Primary Key가 되어야 하는 `CustomerID` 컬럼에서 **Distinct == Total Row Count AND Unique == Total Row Count**라면 중복이 전혀 없는 완벽한 PK 후보입니다!
3. **Column Profile**: 선택한 단일 컬럼의 Value Distribution 히스토그램과 Column Statistics(Count, Error, Empty, Distinct, Unique, Min, Max, Average, Standard Deviation, Even/Odd)를 표시합니다.
4. **치명적 시험 함정 — 샘플링 범위**: 기본적으로 프로파일링은 **상위 1,000행(Top 1,000 rows)**만 기준으로 계산됩니다. 1,001번째 행 이후의 NULL이나 중복 키를 놓치지 않으려면 좌측 하단 상태 표시줄을 클릭해 **`Column profiling based on entire data set`**으로 변경해야 합니다.

### 4.2 Incremental Refresh & Hybrid Tables 완벽 정리

수억 행의 Import 시맨틱 모델을 매번 전체 새로 고침하면 시간·메모리·Fabric CU가 고갈됩니다. Power BI는 **파티션 기반 증분 새로 고침**을 제공합니다.

#### 필수 구성 절차 (정확한 명명 및 연산자 규칙)
1. Power Query에서 **대소문자 정확히 일치**하는 `Date/Time` 타입 파라미터 2개 생성:
   - **`RangeStart`**
   - **`RangeEnd`**
2. 팩트 테이블의 날짜 컬럼(예: `OrderDate`)에 아래 필터 적용:
   ```powerquery
   // 한쪽만 등호 포함(>=), 다른 쪽은 미포함(<) — 경계 행 중복/누락 방지의 절대 규칙!
   Table.SelectRows(Source, each [OrderDate] >= RangeStart and [OrderDate] < RangeEnd)
   ```
   *(참고: 원본 날짜 컬럼이 정수형 `DateKey(YYYYMMDD)`라면 RangeStart/RangeEnd를 정수로 변환하는 M 함수를 감싸되 **Query Folding이 유지되는지** 반드시 `View Native Query`로 확인해야 합니다.)*
3. 테이블 우클릭 → **Incremental refresh** 정책 설정:
   - **Archive data starting**: 과거 몇 년/개월 치를 보관할지 지정 (예: `5 Years` → 5년 경과 파티션은 자동 삭제 롤링 윈도우)
   - **Incrementally refresh data starting**: 최근 며칠/몇 개월 파티션만 매번 재적재할지 지정 (예: `10 Days`)
4. **고급 옵션 2가지 (Fabric/Premium 전용 핵심)**:
   - **Detect data changes**: 지정한 수정 일시 컬럼(`LastUpdatedDate`)의 `MAX` 값이 변한 증분 파티션만 선택적으로 재처리하여 새로 고침 시간 추가 단축.
   - **Get the latest data in real time with DirectQuery (Hybrid Table)**: 과거 보관 파티션은 초고속 **Import**로 유지하고, **오늘(당일) 최신 구간 파티션 1개만 DirectQuery**로 붙여 실시간성과 인메모리 속도를 동시에 달성합니다.

### 4.3 Privacy Levels & `Formula.Firewall` 오류 해결

Power Query는 보안상 기밀 데이터(`Private` 예: 사내 급여 DB)가 Query Folding 과정을 통해 외부 데이터(`Public` 예: 웹 환율 API)의 쿼리 파라미터나 URL로 직렬화되어 유출되는 것을 막기 위해 **Data Privacy Firewall**을 작동시킵니다.

| Privacy Level | 의미 및 적용 대상 |
| :--- | :--- |
| **Private** | 인사, 급여, 개인정보(PII), 사내 기밀 ERP DB (외부 소스와 절대 결합/유출 불가) |
| **Organizational** | 사내 일반 공유 데이터, 내부 SharePoint, 데이터 웨어하우스 (같은 Organizational 및 Private과 격리 규칙 준수) |
| **Public** | 누구나 접근 가능한 공개 웹 페이지, 공개 API, Azure Open Datasets |

- **`Formula.Firewall: Query references other queries or steps, so it may not directly access a data source`** 오류 발생 원인: 단일 M 쿼리 안에서 서로 다른 Privacy Level을 가진 두 외부 소스를 직접 조인/참조할 때 발생합니다.
- **올바른 해결책**:
  1. 두 소스를 각각 **독립된 스테이징 쿼리(Staging Query)**로 분리하여 먼저 로드/스테이징한 뒤, 세 번째 쿼리에서 두 스테이징 결과를 `Table.NestedJoin`으로 병합합니다(또는 Dataflow Gen2를 통해 Lakehouse에 먼저 적재 후 조인).
  2. 두 소스의 실제 보안 등급이 동일하다면 Data Source Settings에서 Privacy Level을 일치시킵니다.
  3. *(주의)* 개발 편의를 위해 `Ignore the Privacy Levels` 옵션을 켜면 오류는 사라지지만, **운영 환경에서 Private 데이터가 Public 소스로 유출될 보안 위험**이 있으므로 시험에서는 원칙적 분리/등급 일치가 정답으로 출제됩니다.


---

## 5. 심화 실전: M 언어 지연 평가 · Dynamic M Parameters · PySpark/T-SQL 품질 구현

### 5.1 M 언어 `let ... in` 구조와 지연 평가(Lazy Evaluation)

Power Query의 M 언어는 절차적 스크립트가 아니라 **함수형 지연 평가(Lazy Evaluation)** 언어입니다.

- `let` 블록 안에 정의된 10개의 변수(단계)가 있더라도 `in` 결과식을 계산하는 데 **직접 참조되지 않는 단계는 실행조차 되지 않습니다**.
- 또한 Power Query는 최종 결과에 영향을 미치지 않는 앞단 컬럼이나 필터를 최적화하면서 단계 순서를 내부적으로 재배치할 수 있습니다(Query Folding 엔진의 핵심 원리).
- **테이블 내 참조 주의 (`Table.Buffer`)**: `Table.Buffer(table)`을 호출하면 해당 시점의 테이블을 메모리에 강제로 즉시 로드(Eager Evaluation)해 후속 반복 조인 시 원본 재조회 횟수를 줄일 수 있지만, **그 즉시 Query Folding이 완전히 끊어지고 대용량 데이터 시 OOM(메모리 부족)**을 유발하므로 소형 차원 테이블 반복 루프 등 극히 제한된 경우에만 사용해야 합니다.

### 5.2 Dynamic M Query Parameters (DirectQuery 동적 파라미터 바인딩)

PL-300 및 DP-600에서 종종 출제되는 고급 패턴으로, 보고서 슬라이서에서 사용자가 선택한 값을 **DirectQuery 원본 SQL/KQL 쿼리의 매개변수(`WHERE` 절, 저장 프로시저 인수, Azure Data Explorer 함수 파라미터)로 직접 주입**하는 기능입니다.

- **작동 방식**: Power Query에서 `Parameter`를 생성해 M 쿼리에 연결한 뒤, Model View에서 해당 슬라이서 컬럼을 선택하고 `Advanced → Bind to parameter`에서 M 파라미터를 매핑합니다.
- **제약 조건**:
  - **DirectQuery 모드**에서만 지원됩니다(Import 모델은 이미 데이터가 로드되어 있으므로 동작 불가).
  - 매핑되는 슬라이서 컬럼과 M 파라미터의 **데이터 타입이 정확히 일치**해야 하며, 다중 선택(`Multi-select`)을 허용하려면 M 쿼리가 리스트(`type list`)를 처리하고 `Select All` 처리를 별도 구현해야 합니다.

### 5.3 PySpark 데이터 품질 정제 & 중복 제거 · Window 함수 패턴

실제 DP-600 실무/시험에서는 Spark DataFrame으로 null 처리, 중복 제거(`dropDuplicates` vs Window `row_number`), SCD Type 2 해시 비교를 구현하는 코드 독해가 중요합니다.

```python
from pyspark.sql import functions as F
from pyspark.sql.window import Window

# 1. 비즈니스 키(OrderID) 기준 최신 수정 레코드(UpdatedAt DESC)만 1건 남기는 정석 중복 제거
w_latest = Window.partitionBy("OrderID").orderBy(F.col("UpdatedAt").desc())

df_deduped = (
    df_bronze
    .filter(F.col("OrderID").isNotNull())
    .withColumn("rn", F.row_number().over(w_latest))
    .filter(F.col("rn") == 1)
    .drop("rn")
)

# 2. SCD Type 2 변경 감지용 행 해시(SHA-256) 생성 및 NULL 안전 비교
df_silver_ready = df_deduped.withColumn(
    "RowHash",
    F.sha2(F.concat_ws("||",
        F.coalesce(F.col("CustomerName"), F.lit("")),
        F.coalesce(F.col("Tier"), F.lit("STANDARD")),
        F.coalesce(F.col("Region"), F.lit("UNKNOWN"))
    ), 256)
)
```

- **왜 단순 `dropDuplicates(["OrderID"])`보다 `Window + row_number()`가 나은가?**: `dropDuplicates`는 어느 행을 남길지 정렬 순서를 보장하지 않아 무작위 과거 행이 남을 수 있습니다. 반면 `Window.orderBy(UpdatedAt.desc())`는 **가장 최신 변경 레코드를 결정론적으로 선택**합니다.

### 5.4 Fabric Warehouse T-SQL 데이터 보호: RLS · CLS · Dynamic Data Masking (DDM)

Fabric Data Warehouse(및 Lakehouse SQL Endpoint)에서는 시맨틱 모델에 올리기 전 SQL 계층 자체에서도 세밀한 접근 제어를 구현할 수 있습니다.

```sql
-- 1. Dynamic Data Masking (DDM): 비인가 사용자에게 이메일·전화번호 마스킹 반환
ALTER TABLE dbo.DimCustomer
ALTER COLUMN Email ADD MASKED WITH (FUNCTION = 'email()');

-- 2. Column-Level Security (CLS): 특정 역할에 급여 컬럼 SELECT 자체를 거부
DENY SELECT ON dbo.DimEmployee (BaseSalary) TO [BI_Analysts_Role];

-- 3. SQL Row-Level Security (RLS): 인라인 테이블 반환 함수 + Security Policy
CREATE FUNCTION Security.fn_regionFilter(@Region AS sysname)
RETURNS TABLE WITH SCHEMABINDING
AS RETURN SELECT 1 AS fn_result WHERE @Region = USER_NAME() OR IS_MEMBER('db_owner') = 1;
```

> [!WARNING]
> **시험 함정 — Direct Lake와 SQL Endpoint 보안 충돌**:
> Warehouse나 Lakehouse SQL Endpoint에 SQL RLS/CLS가 걸려 있는 상태에서 Power BI **Direct Lake (SSO 모드)**로 연결하면 Direct Lake가 OneLake Parquet 파일을 직접 읽지 못하고 **DirectQuery 모드로 Fallback**될 수 있습니다! 반면 시맨틱 모델 자체에서 **Fixed Identity(고정 자격 증명)**로 연결하고 Power BI 시맨틱 모델 내부에서 RLS/OLS를 관리하면 Direct Lake 인메모리 성능이 온전히 유지됩니다.

---

## 6. Domain 2 시험 직전 5분 핵심 체크리스트 (Exam Traps)

1. **`View Native Query`가 비활성화됨**: 그 이전 단계 어딘가에서 **Query Folding이 깨졌다**는 신호입니다. `Add Index Column`, `Table.Buffer`, 커스텀 함수를 뒤로 미루고 `Filter` / `Remove Columns` / `Group By`를 맨 앞으로 옮기세요.
2. **Column Profiling에서 "오류 0%, 중복 0개"인데 모델 관계(1:N) 연결 시 실패함**: 기본 검사 범위가 **상위 1,000행**뿐이기 때문입니다. 반드시 **`Column profiling based on entire data set`**으로 전환해 전체 행의 Distinct vs Unique를 확인하세요.
3. **유럽식 날짜(`28/02/2026`) 변환 시 `Error`가 대량 발생함**: 단순 `Change Type → Date`가 아니라 **`Using Locale...` (English UK 등 원본 로케일)**을 지정해야 합니다.
4. **Incremental Refresh 적용 후 월말/자정 데이터가 중복 합산됨**: 필터 조건을 `>= RangeStart and <= RangeEnd`로 잘못 설정했습니다. 반드시 **`>= RangeStart and < RangeEnd`** (한쪽만 등호)로 수정해야 합니다.
5. **`Formula.Firewall` 오류 해결을 위해 `Ignore Privacy Levels`를 켠다**: 시험에서는 **보안 위반 위험(Private 데이터 외부 유출)** 때문에 오답 처리되는 경우가 많습니다. 스테이징 쿼리 분리 또는 동일 기밀 수준 정렬이 정석 해법입니다.


---

## 7. 실전 코드 랩: XMLA 파티션 관리 & Dataflow Gen2 Incremental vs Merge 패턴

### 7.1 XMLA Endpoint를 이용한 대규모 Incremental Refresh 파티션 제어

Power BI Service / Fabric Premium 용량에서는 **XMLA Read/Write Endpoint**를 켜면 SSMS(SQL Server Management Studio) 또는 Tabular Editor, Python `sempy`로 시맨틱 모델의 개별 파티션을 직접 관리할 수 있습니다.

- **초기 대용량 적재 타임아웃 우회 (Bootstrap Pattern)**: 10년 치 20억 행 테이블을 Power BI Service에서 한 번에 첫 새로 고침하면 2~5시간 타임아웃에 걸릴 수 있습니다. 이때는 `RangeStart`/`RangeEnd`를 최근 1개월만 필터링해 가볍게 Publish한 뒤, SSMS나 TMSL(Tabular Model Scripting Language) 스크립트로 **연도별/월별 과거 파티션만 순차적으로 `Refresh` 호출**하면 타임아웃 없이 안정적으로 수십억 행을 적재할 수 있습니다.
- **고급 병렬 처리**: XMLA 엔드포인트를 통해 특정 과거 연도 파티션에 데이터 정정이 필요할 때, 전체 모델이나 최근 파티션을 건드리지 않고 **오직 해당 과거 1개 파티션(예: `2024_Q3`)만 선택 재처리**할 수 있습니다.

### 7.2 M 언어 Null-Safe 결합 및 텍스트 정제 모범 스니펫

```powerquery
// 여러 컬럼을 안전하게 결합할 때 '+' 대신 Text.Combine 사용 (null 자동 무시!)
let
    Source = DimCustomerRaw,
    // 잘못된 예: [FirstName] & " " & [MiddleName] & " " & [LastName] -> MiddleName이 null이면 전체가 null이 됨!
    // 올바른 예: Text.Combine은 리스트 내 null 값을 자동으로 건너뜀
    AddedFullName = Table.AddColumn(Source, "FullName", each Text.Combine({[FirstName], [MiddleName], [LastName]}, " "), type text),
    TrimmedAndCleaned = Table.TransformColumns(AddedFullName, {{"FullName", each Text.Clean(Text.Trim(_)), type text}})
in
    TrimmedAndCleaned
```
