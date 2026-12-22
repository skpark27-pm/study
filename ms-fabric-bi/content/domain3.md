# Domain 3: 시맨틱 모델링 · DAX 최적화 (30%)

> **도메인 핵심 비중**: 전체 시험의 **30%** (CBT 600문항 · 4대 도메인 중 **최대 배점**) · DP-600 "Design and implement semantic models / Optimize enterprise-scale semantic models" 및 PL-300 "Model the data" 핵심 영역입니다.

---

## 1. Star Schema 모델링 & 관계(Relationship) 설계

Microsoft Power BI와 Fabric 시맨틱 모델(구 Dataset) 성능의 **80%는 DAX 수식이 아니라 데이터 모델 구조(Star Schema)**에서 결정됩니다.

### 1.1 Fact vs Dimension & Snowflake 평탄화(Denormalization)

| 구분 | Fact Table (팩트 테이블) | Dimension Table (차원 테이블) |
| :--- | :--- | :--- |
| **역할** | 비즈니스 이벤트·측정 관측치 기록 (`Sales`, `Inventory`, `Budget`) | 분석·필터링·그룹화 기준 속성 (`DimDate`, `DimProduct`, `DimCustomer`) |
| **형태** | **좁고 긴(Narrow & Tall)** 구조 (수천만~수십억 행) | **넓고 짧은(Wide & Short)** 구조 (수백~수백만 행) |
| **포함 컬럼** | **외래 키(Foreign Key) + 수치 측정값(Quantity, Amount)**만 유지 | **고유 기본 키(Primary Key, 1측) + 설명 속성(Category, Brand, Region)** |
| **설계 원칙** | 고카디널리티 비고/설명 텍스트 및 중복 차원 속성은 제거 | **Snowflake(Product → Subcategory → Category) 계층은 Power Query/ETL에서 단일 `DimProduct`로 평탄화** |

> [!TIP]
> **시험 출제 포인트 — One Big Table vs Snowflake vs Star Schema**:
> - "OLTP 원천의 `Product`, `Subcategory`, `Category` 3개 테이블을 그대로 모델에 올릴지, 하나로 병합할지?" → **Power Query(또는 Silver/Gold ETL)에서 단일 `DimProduct`로 Merge(평탄화)**하여 Star Schema를 만듭니다. 조인 홉(Hop)이 줄어들어 VertiPaq 속도가 빨라지고 Report Field Pane도 깔끔해집니다.
> - "원본 주문 헤더(`OrderHeader`)와 주문 상세(`OrderDetail`)가 있다. 어떻게 모델링할까?" → 두 테이블의 공통 차원 속성(주문일, 고객 ID 등)은 `OrderDetail` 세분성(Grain)의 단일 `FactSales`로 통합하고 불필요한 고카디널리티 주문번호 등은 제거합니다(Degenerate Dimension이 꼭 필요할 때만 유지).

### 1.2 관계 카디널리티와 교차 필터 방향(Single vs Both)

| 설정 | 권장 여부 | 동작 및 시험 핵심 이유 |
| :--- | :---: | :--- |
| **1:N (One-to-Many) · Single** | ✅ **표준 정석** | Dimension(`1`) → Fact(`*`) 단방향 필터 전파. 모호성 제로, 최고 성능 |
| **1:1 · Both** | ⚠️ 특수 경우 | 가능하면 Power Query에서 단일 테이블로 병합하는 것이 더 빠름 |
| **1:N · Both (양방향)** | ❌ **원칙적 금지** | 다중 Fact 테이블(`Sales` + `Budget`) 모델에서 **모호한 경로(Ambiguity)** 오류 유발 및 필터 전파 오버헤드로 심각한 성능 저하 |
| **M:N (Many-to-Many)** | ❌ **가급적 회피** | **Bridge Table(중간 가교 테이블)**을 만들어 `Dim1(1) → (*)Bridge(*) ← (1)Dim2` 구조로 분해하거나, 일시적 필요 시 DAX **`CROSSFILTER`** 사용 |

#### 양방향 필터가 꼭 필요해 보이는 상황의 정석 해결법
> *"사용자가 `Date` 또는 `Product` 슬라이서를 고르면, `Store` 슬라이서에도 실제로 매출이 발생한 매장만 남게 하고 싶다."*
- **나쁜 해결**: `DimStore ↔ FactSales` 관계를 `Both(양방향)`으로 변경 (모델 전체 성능 저하 및 순환 참조 위험).
- **모범 해결**: 관계는 `Single`로 유지한 채, `Store` 슬라이서의 **Visual-level Filter**에 `[Total Sales] is not blank` 조건을 추가하거나, 특정 측정값 내부에서만 `CALCULATE([Count of Active Stores], CROSSFILTER(FactSales[StoreKey], DimStore[StoreKey], Both))`를 사용합니다.

### 1.3 Role-Playing Dimension: `USERELATIONSHIP` vs 테이블 복제

`FactSales`에 `OrderDateKey`와 `ShipDateKey`가 모두 있을 때 `DimDate`와의 관계를 어떻게 맺을까요? 두 테이블 사이에는 **오직 하나의 Active(실선) 관계만** 허용됩니다.

```dax
-- 방법 A: Inactive 관계(점선) + USERELATIONSHIP() 활용 (모델 크기 최소화, 표준 권장)
Shipped Sales =
CALCULATE(
    [Total Sales],
    USERELATIONSHIP(FactSales[ShipDateKey], DimDate[DateKey])
)
```

- **방법 A (`USERELATIONSHIP` + Inactive 관계)**: `DimDate`를 1개만 유지하므로 메모리를 아끼고, 하나의 날짜 슬라이서로 "주문 매출"과 "배송 매출"을 같은 표에 나란히 비교할 수 있습니다.
- **방법 B (Role-Playing 테이블 복제 `DimOrderDate`, `DimShipDate`)**: 사용자가 두 개의 독립된 날짜 슬라이서("1월 주문 건 중 2월에 배송된 건")를 동시에 교차 필터링해야 할 때만 선택합니다.

### 1.4 전용 날짜 테이블(Mark as Date Table) & Auto Date/Time 비활성화

- **Auto Date/Time의 함정**: Power BI Desktop 기본 설정이 켜져 있으면 모델 내 모든 날짜 컬럼마다 숨겨진 로컬 날짜 테이블(`LocalDateTable_...`)을 자동 생성해 RAM을 낭비합니다. 엔터프라이즈 모델에서는 **반드시 `Options → Data Load → Auto date/time`을 비활성화**해야 합니다.
- **Mark as Date Table 필수 요건**:
  1. 1월 1일부터 12월 31일까지 **하루도 빠짐없는 연속된 날짜(Contiguous dates)** 포함
  2. 중복이나 `NULL`이 없는 고유한 `Date` 컬럼 존재
  3. 모델 뷰에서 해당 테이블 우클릭 → **Mark as date table** 지정 (내부적으로 Time Intelligence가 작동하려면 숨겨진 `REMOVEFILTERS('Date')` 동작이 보장되어야 함)

---

## 2. 스토리지 모드: Import vs DirectQuery vs Direct Lake vs Composite

### 2.1 4대 스토리지 모드 완벽 비교 (DP-600 최고 빈출)

| 비교 항목 | **Import** | **DirectQuery (DQ)** | **Direct Lake (Fabric 핵심)** | **Composite (Dual + Aggs)** |
| :--- | :--- | :--- | :--- | :--- |
| **데이터 위치** | Power BI/Fabric RAM (**VertiPaq 압축 적재**) | 원본 DB (쿼리 시 실시간 SQL 전송) | **OneLake Delta Parquet (복사 없이 RAM 온디맨드 로드)** | Import(요약/차원) + DQ(상세) 혼합 |
| **쿼리 성능** | ⚡ **최고 (밀리초)** | 🐢 **느림** (원본 DB·네트워크 의존) | ⚡ **Import와 동일 수준 (초고속)** | ⚡ 요약 고속 / 상세 DQ |
| **데이터 신선도** | 예약 새로 고침 주기 의존 (최대 일 8회 Pro / 48회 Premium) | 🔴 **실시간 (Real-time)** | 🟢 **준실시간** (Delta 커밋 즉시 또는 Framing 후 바로 반영) | 혼재 (주의: 요약/상세 시점 차이 가능) |
| **DAX / 기능 호환** | 100% 완전 지원 | 일부 DAX/Time Intelligence 제한, 100만 행 반환 한도 | 거의 모든 DAX 지원 (**단, 계산 열/계산 테이블 일부 제한 및 Fallback 존재**) | Dual 차원으로 양쪽 조인 가속 |
| **메모리 제약** | SKU 메모리 한도 내 압축 적재 필수 | 거의 무제한 (원본 DB 저장) | **SKU Guardrail 초과 시 DQ로 자동 Fallback 가능** | 상세 테이블은 RAM 미점유 |

### 2.2 Direct Lake 심층 원리 및 DirectQuery Fallback 조건

**Direct Lake**는 Microsoft Fabric에서 도입된 혁신적 스토리지 모드로, Lakehouse 또는 Warehouse의 **OneLake Delta Parquet 파일(특히 V-Order 최적화됨)을 예약 새로 고침(ETL 복사) 없이 직접 VertiPaq 메모리 컬럼으로 온디맨드 페이징(Transcode)**합니다.

#### Direct Lake에서 DirectQuery로 Fallback되는 4가지 대표 원인 (시험 필수 암기!)
`DirectLakeBehavior` 속성(기본값 `Automatic`) 상태에서 아래 조건에 걸리면 쿼리가 조용히 **DirectQuery(SQL Analytics Endpoint)**로 우회하여 속도가 급감합니다.

1. **T-SQL View 참조**: 모델 테이블이 물리적 Delta 테이블이 아니라 **Warehouse/Lakehouse SQL Endpoint의 View**를 가리킬 때 (**가장 흔한 시험 함정!**)
2. **SKU Guardrail 초과**: F-SKU 용량별 최대 한도 초과 시:
   - 테이블당 **Parquet 파일 수** 과다 (Small File Problem → `OPTIMIZE` 필수!)
   - 테이블당 **Row Group 수** 또는 **총 행 수** 초과
   - 모델이 **최대 메모리(Max Memory per Semantic Model)** 한도를 넘겨 Paging/Eviction으로도 감당 불가 시
3. **OneLake Security / SQL Endpoint RLS 혼용**: 시맨틱 모델 자체가 아닌 SQL Endpoint 측에 복잡한 보안 정책이 걸려 엔진이 직접 Delta 파일을 읽을 수 없을 때 (`Fixed Identity` vs `SSO`)
4. **Reframing(Direct Lake Framing) 비활성화 또는 지원되지 않는 데이터 타입/RLS 패턴**

> [!TIP]
> **시험 팁 — Fallback 진단 및 제어**:
> Direct Lake가 의도치 않게 DirectQuery로 떨어지는 것을 막고 성능 저하를 조기 감지하려면 XMLA/TMDL에서 `DirectLakeBehavior`를 **`DirectLakeOnly`**로 설정해 Fallback 대신 명시적 에러를 발생시켜 진단할 수 있습니다.

### 2.3 Composite Model에서의 `Dual` Storage Mode

- **왜 `Dual`이 필요한가?**: `FactSales`가 `DirectQuery`이고, `FactAggSales`(월별 요약)가 `Import`인 Composite 모델에서 공통 차원 `DimDate`를 어떻게 설정해야 할까요?
  - `DimDate`를 `Import`로만 두면 `FactSales(DQ)`와 조인할 때 매번 원본 DB로 긴 필터 값 목록을 넘겨 느려집니다.
  - `DimDate`를 `DirectQuery`로 두면 `FactAggSales(Import)`와 조인할 때조차 원본 DB에 쿼리를 날리게 됩니다.
  - 정답은 **`DimDate`와 공유 차원 테이블들을 `Dual` 모드로 설정**하는 것입니다! `Dual`은 Import(메모리)와 DirectQuery(원본) 양쪽 상태를 모두 유지하며 쿼리 컨텍스트에 따라 최적 쪽으로 결합합니다.

---

## 3. DAX 핵심 원리: Evaluation Context · CALCULATE · Time Intelligence

### 3.1 Row Context vs Filter Context & Context Transition

DAX 디버깅의 모든 기초는 현재 수식이 **어떤 컨텍스트에서 평가되는가**를 파악하는 것입니다.

1. **Filter Context (필터 컨텍스트)**:
   - 보고서 슬라이서, 행/열 축(예: `Product[Category] = "Bikes"`), 페이지 필터, `CALCULATE`가 만들어내는 **테이블 필터 집합**입니다.
   - `SUM(Sales[Amount])` 같은 집계 함수는 오직 **현재 Filter Context에 살아남은 행들만** 합산합니다.
2. **Row Context (행 컨텍스트)**:
   - 테이블의 **"현재 행(Current Row)"을 한 줄씩 순회**하는 개념으로, **계산 열(Calculated Column)**과 **반복자 함수(`SUMX`, `AVERAGEX`, `FILTER`, `ADDCOLUMNS`, `RANKX`)** 내부에서만 존재합니다.
   - Row Context는 필터를 자동으로 전파하지 않습니다!
3. **Context Transition (컨텍스트 전환)**:
   - Row Context 내부에서 **`CALCULATE(...)`를 호출하거나, 다른 Measure(`[Total Sales]`)를 참조(암묵적으로 `CALCULATE`로 감싸짐!)**할 때 발생합니다.
   - 현재 행의 **모든 컬럼 값들을 동등한 Filter Context로 변환**한 뒤 `CALCULATE` 내부 식을 평가합니다.

```dax
-- ❌ [버그 사례] Row Context 안에서 SUM을 직접 쓰면 Context Transition이 일어나지 않음!
-- 결과: 모든 고객 행에 전체 고객 합계가 똑같이 찍힘 (또는 Filter Context만 반영)
Wrong Customer Sales =
SUMX(
    DimCustomer,
    SUM(FactSales[Amount])   // <-- 암묵적 CALCULATE 없음!
)

-- ✅ [정답] Measure 참조([Total Sales]) 또는 명시적 CALCULATE()로 Context Transition 유발
Correct Customer Sales =
SUMX(
    DimCustomer,
    [Total Sales]            // <-- Measure 호출 = 암묵적 CALCULATE(SUM(...))
)
```

### 3.2 `CALCULATE`와 핵심 필터 수정자 5종

`CALCULATE(<Expression>, <Filter1>, <Filter2>, ...)`는 DAX에서 **Filter Context를 변경할 수 있는 유일한 함수**입니다.

| 필터 수정자 | 동작 원리 | 대표 사용 예시 |
| :--- | :--- | :--- |
| **`REMOVEFILTERS(...)`** | 지정한 테이블/컬럼의 기존 필터를 제거 (`ALL`의 가독성 강화 모던 대체재) | 전체 매출 대비 비중 분모: `CALCULATE([Sales], REMOVEFILTERS(DimProduct))` |
| **`ALL(...)`** | 필터 제거 + 테이블 식(테이블 반환)으로도 사용 가능 (`ALLSELECTED`는 현재 보고서/슬라이서 외부 필터는 유지하고 비주얼 내부 축만 제거) | 비주얼 내 동적 점유율: `DIVIDE([Sales], CALCULATE([Sales], ALLSELECTED(DimProduct[Category])))` |
| **`ALLEXCEPT(T, Col1)`** | 테이블 `T`의 모든 필터를 제거하되 **지정한 `Col1` 필터만 유지** | 카테고리 내 제품 비중: `CALCULATE([Sales], ALLEXCEPT(DimProduct, DimProduct[Category]))` |
| **`KEEPFILTERS(Cond)`** | `CALCULATE`의 새 필터가 기존 외부 슬라이서 필터를 **덮어쓰지(Overwrite) 않고 교집합(AND)**으로 좁히도록 강제 | Red 제품 슬라이서 선택 시 Blue만 남는 버그 방지: `CALCULATE([Sales], KEEPFILTERS(DimProduct[Color] = "Red"))` |
| **`USERELATIONSHIP(A, B)`** | 두 테이블 사이의 비활성(Inactive) 관계를 해당 측정값 평가 동안만 일시 활성화 | 배송일 기준 매출 계산 |

> [!WARNING]
> **DAX 치명적 안티패턴 — `FILTER(FactTable, ...)`**:
> `CALCULATE([Sales], FILTER(FactSales, FactSales[Amount] > 100))`처럼 **거대한 Fact 테이블 전체를 첫 번째 인수로 `FILTER`**에 넘기면 수억 행을 메모리에 구체화(Materialize)하여 성능이 붕괴합니다.
> 대신 컬럼만 참조하는 **`CALCULATE([Sales], FactSales[Amount] > 100)`** (또는 `KEEPFILTERS(VALUES(...))`)을 쓰면 엔진이 훨씬 가볍게 컬럼 조건으로 변환합니다.

### 3.3 Time Intelligence 필수 패턴

전용 날짜 테이블(`DimDate`, Mark as Date Table 완료) 위에서 동작하는 4가지 필수 패턴입니다.

```dax
-- 1. 연누계 (YTD) — 회계연도가 6월 30일 마감인 경우 3번째 인수 명시!
Sales YTD = TOTALYTD([Total Sales], DimDate[Date], "06/30")

-- 2. 전년 동기 매출 (YoY 비교 기준)
Sales PY = CALCULATE([Total Sales], SAMEPERIODLASTYEAR(DimDate[Date]))
-- 참고: DATEADD(DimDate[Date], -1, YEAR)와 동일한 이동 결과 (비연속 선택 시 DATEADD 유연)

-- 3. 전년 대비 증감률 (%) — 0 나눗셈 안전 처리
YoY Growth % =
VAR CurrentSales = [Total Sales]
VAR PriorSales = [Sales PY]
RETURN
DIVIDE(CurrentSales - PriorSales, PriorSales)

-- 4. 최근 12개월 이동 합계 (Rolling 12 Months)
Sales R12M =
CALCULATE(
    [Total Sales],
    DATESINPERIOD(DimDate[Date], MAX(DimDate[Date]), -12, MONTH)
)
```

### 3.4 `VAR / RETURN` 성능 최적화 & Calculation Groups

1. **`VAR ... RETURN`의 장점과 주의점**:
   - 동일한 측정값 `[Total Sales]`를 `IF([Total Sales] > 0, [Total Sales] / ..., 0)`처럼 여러 번 쓰면 엔진이 중복 평가할 수 있습니다. `VAR`에 저장하면 **단 1회 평가 후 상수 재사용**되어 가독성과 속도가 크게 향상됩니다.
   - *함정*: `VAR`는 **`VAR`가 선언된 시점의 Filter Context에서 즉시 평가**됩니다. 따라서 `VAR SalesVal = [Total Sales]`를 선언한 뒤 `RETURN CALCULATE(SalesVal, DimDate[Year] = 2025)`를 해도 `SalesVal`은 2025년으로 재계산되지 않고 원래 값이 그대로 반환됩니다!
2. **Calculation Groups (`SELECTEDMEASURE()`)**:
   - 매출, 원가, 이익, 수량 등 30개 기본 측정값 각각에 대해 YTD, PY, YoY, YoY%, QTD, MTD를 모두 만들면 `30 × 6 = 180`개의 측정값이 생겨 모델이 난장판이 됩니다.
   - **Calculation Group (`Time Calculation`)**을 생성하고 `SELECTEDMEASURE()`를 사용하면 단 6개의 Calculation Item만으로 30개 모든 측정값에 동적으로 YTD/PY/YoY를 적용할 수 있습니다.

---

## 4. VertiPaq 메모리 최적화 · Performance Analyzer · 진단 도구

### 4.1 VertiPaq 컬럼형 엔진 & 3대 압축 인코딩

VertiPaq는 행(Row) 기반이 아니라 **컬럼(Column) 단위**로 데이터를 압축 저장하며, 모델 크기를 결정하는 가장 큰 요인은 행 수가 아니라 **컬럼 카디널리티(Cardinality: 고유 값의 개수)**입니다.

| 인코딩 방식 | 대상 데이터 | 압축 원리 및 특징 |
| :--- | :--- | :--- |
| **Value Encoding** | **정수(Integer) 컬럼** (수량, DateKey, 금액 정수 스케일링) | 최소값을 빼고 비트 수를 줄여 **사전 없이 직접 수학 연산** 수행 (메모리 최소, 연산 최고속) |
| **Dictionary Encoding** | **문자열(Text), 소수점, 고카디널리티** | 고유 값 목록(Dictionary)을 만들고 실제 컬럼에는 작은 정수 ID를 저장. **카디널리티가 높을수록 사전 크기 폭증!** |
| **RLE (Run-Length Encoding)** | **정렬되어 연속 반복되는 값** | `A, A, A, A, B, B`를 `(A, 4), (B, 2)`로 압축. **테이블 정렬 순서(V-Order)**가 좋을수록 압축률 극대화 |

#### 모델 메모리 50~80% 다이어트 실전 5원칙
1. **보고서에 쓰지 않는 고카디널리티 컬럼 제거**: `TransactionUUID`, `ModifiedTimestamp`, 긴 JSON/메모 텍스트 삭제.
2. **DateTime 컬럼을 `Date`와 `Time` 두 열로 분리**: 초/밀리초 단위 `DateTime`은 1년이면 수천만 개의 고유 값을 갖지만, `Date`(365개) + `Time`(분 단위 1,440개)으로 쪼개면 카디널리티가 99.9% 줄어듭니다.
3. **고정 소수점/반올림 적용**: `3.141592653589` 대신 필요 정밀도(예: 소수점 2자리)로 반올림해 카디널리티 축소.
4. **Calculated Column 대신 Measure (또는 Power Query/ETL 사전 계산)**: 계산 열은 RLE 압축 효율이 떨어지고 새로 고침 시간을 늘립니다.
5. **Auto Date/Time 비활성화**.

### 4.2 Performance Analyzer (Power BI Desktop) 병목 진단

느린 리포트 페이지를 진단할 때 가장 먼저 켜는 내장 도구(`Optimize / View → Performance analyzer`)입니다. 각 비주얼의 로딩 시간을 3가지 항목으로 분해합니다.

| 항목 | 의미 | 지연 시 해결 방향 |
| :--- | :--- | :--- |
| **DAX query** | 시맨틱 모델 엔진에 DAX 쿼리를 보내고 결과를 받는 시간 | DAX 식 리팩토링, Star Schema 정리, Aggregations/Direct Lake 적용 |
| **Visual display** | 브라우저/데스크톱이 받은 데이터를 화면에 그리는(렌더링) 시간 | 행렬(Matrix) 내 조건부 서식/SVG/대량 행 수 축소, 무거운 지도 비주얼 최적화 |
| **Other** | 다른 비주얼의 쿼리가 끝나기를 **큐(Queue)에서 대기**하거나 내부 스케줄링에 걸린 시간 | **한 페이지에 비주얼 개수가 너무 많음(15~30+개)** → 페이지 분할, Card 통합, Drill-through/Tooltip 활용 |

> [!TIP]
> **정확한 측정 팁**: Performance Analyzer에서 `Copy query` 버튼을 눌러 느린 비주얼의 실제 DAX 쿼리를 복사한 뒤 **DAX Studio**에 붙여넣고 `Clear Cache` 후 실행해야 캐시 왜곡 없는 Cold Performance를 측정할 수 있습니다.

### 4.3 DAX Studio: Storage Engine(SE) vs Formula Engine(FE)

| 엔진 비교 | **Storage Engine (SE)** | **Formula Engine (FE)** |
| :--- | :--- | :--- |
| **특성** | **멀티스레드 · 병렬 처리** · 단순 스캔/필터/집계(`SUM`, `COUNT`, `MIN/MAX`) 수행 | **단일 스레드(Single-threaded)** · 복잡한 DAX 로직(`IF`, `RANKX`, 비선형 계산, 가상 테이블 조인) 처리 |
| **캐시 여부** | 결과 세트를 메모리 캐시(SE Cache)에 보관 | 캐시 없음 (매 쿼리 재실행) |
| **대표 병목 징후** | 높은 `SE Queries` 수, 과도한 `Rows` Materialization | 높은 **FE 시간 비율(>70%)**, SE 쿼리 내 **`CallbackDataID`** 출현(SE가 계산 못해 FE를 콜백 호출!) |

- **최적화 원칙**: 가능한 많은 필터와 집계가 **SE에서 병렬 처리**되도록 단순한 Star Schema 관계와 컬럼 필터를 사용하고, `CallbackDataID`를 유발하는 행 단위 `IF` 분기나 불필요한 `FILTER(Table, ...)`를 제거합니다.

### 4.4 TMDL · Semantic Link (SemPy) · Best Practice Analyzer(BPA)

- **TMDL (Tabular Model Definition Language)**: 기존 거대한 단일 JSON 파일(`model.bim`)과 달리 테이블·측정값·관계를 사람이 읽기 쉬운 YAML 스타일의 폴더/텍스트 파일들로 분해한 포맷입니다. Git PR 리뷰와 VS Code 일괄 편집에 압도적으로 유리합니다.
- **Best Practice Analyzer (BPA)**: Tabular Editor 또는 Fabric Notebook의 **Semantic Link (`sempy.fabric`)**를 이용해 모델 전체에 대해 자동화된 규칙(양방향 관계 경고, `Auto Date/Time` 존재 여부, `FORMAT` 누락 측정값, 미사용 컬럼, 부동소수점 타입 경고)을 프로그래밍 방식으로 검사·수정할 수 있습니다.

```python
# Fabric Notebook에서 Semantic Link (SemPy)를 이용해 시맨틱 모델 품질 검사 및 DAX 실행
import sempy.fabric as fabric

# 1. 워크스페이스 내 시맨틱 모델 BPA(Best Practice Analyzer) 실행
fabric.run_model_bpa(dataset="Enterprise_Sales_Gold")

# 2. Notebook에서 시맨틱 모델의 Measure를 직접 DAX로 평가해 DataFrame으로 검증
df_check = fabric.evaluate_measure(
    dataset="Enterprise_Sales_Gold",
    measure=["Total Sales", "YoY Growth %"],
    groupby_columns=["DimDate[CalendarYear]", "DimProduct[Category]"]
)
display(df_check)
```


---

## 5. 심화 실전: 고급 DAX 패턴 · Visual Calculations · VertiPaq 정밀 분석

### 5.1 실전 고빈도 DAX 함수 비교 (`SELECTEDVALUE` · `TREATAS` · `SUMMARIZECOLUMNS` · `RANKX`)

| 함수 / 패턴 | 용도 및 내부 동작 | 실전 코드 스니펫 & 주의점 |
| :--- | :--- | :--- |
| **`SELECTEDVALUE(Col, Alt)`** | 현재 Filter Context에서 `Col`의 고유 값이 정확히 1개일 때 그 값을 반환, 여러 개면 `Alt` 반환 (`IF(HASONEVALUE(...), VALUES(...), Alt)` 축약형) | `Selected Year = SELECTEDVALUE(DimDate[Year], "All Years")` |
| **`TREATAS(TableExpr, Col...)`** | 물리적 관계(Relationship)가 없는 두 테이블 간에 **가상 관계(Virtual Relationship)**를 동적으로 연결 (예: 세분성이 다른 월별 예산 테이블 필터링) | `CALCULATE([Budget], TREATAS(VALUES(DimDate[YearMonth]), FactBudget[YearMonth]))` |
| **`RANKX(Table, Expr, ...)`** | 지정 테이블 각 행의 `Expr` 순위를 산출 (**반드시 `ALL`/`ALLSELECTED`로 축 필터를 풀고 Context Transition 확인 필수**) | `Product Rank = RANKX(ALLSELECTED(DimProduct[ProductName]), [Total Sales], , DESC, Dense)` |
| **`SUMMARIZE` vs `SUMMARIZECOLUMNS`** | `SUMMARIZECOLUMNS`는 훨씬 빠르고 SE 최적화되나 **기존 Row Context가 있는 측정값 내부에서는 제약**이 있음 (`SUMMARIZE` 내 확장 컬럼 계산은 버그 위험 → **`ADDCOLUMNS(SUMMARIZE(...), ...)`** 사용 권장) | DAX 쿼리(리포트 비주얼/DAX Studio)에서는 `SUMMARIZECOLUMNS`, 측정값 내부 가상 테이블은 `SUMMARIZE` + `ADDCOLUMNS` |

### 5.2 Visual Calculations (시각적 계산 — PL-300 최신 기능)

모델 전체에 측정값을 추가하지 않고 **특정 비주얼(차트/행렬) 자체의 화면 데이터 매트릭스 위에서 직접 계산**하는 기능입니다.

- **대표 함수**: `RUNNINGSUM([Sales])`(누적 합계), `MOVINGAVERAGE([Sales], 3)`(3기간 이동 평균), `PREVIOUS([Sales])`(이전 행/열 값), `COLLAPSE` / `EXPAND`(계층 상위/하위 참조).
- **장점과 한계**:
  - 복잡한 `CALCULATE + FILTER(ALLSELECTED(...))` 없이 한 줄로 누적 합계·전 행 대비 증감을 짤 수 있습니다.
  - **한계**: 해당 비주얼 내부에 로컬로만 저장되므로 **다른 페이지 비주얼이나 Excel(Analyze in Excel)에서 재사용할 수 없습니다**. 전사 표준 KPI는 반드시 모델 레벨 **Measure**로 만들어야 합니다.

### 5.3 Calculation Group Precedence (계산 그룹 우선순위)

모델에 2개 이상의 Calculation Group(예: `1) Time Intelligence (YTD, YoY%)` + `2) Currency Conversion (USD, EUR)`)이 동시에 적용될 때, 어느 계산이 먼저 바깥을 감싸고 안쪽을 감쌀지 **`Precedence`(우선순위 정수)**로 결정합니다.

- **높은 `Precedence` 숫자(예: 20)**가 먼저 평가(바깥쪽 래퍼)되고, 낮은 숫자(예: 10)가 안쪽에서 평가됩니다.
- 예를 들어 *"전년 대비 증감률(`YoY %`) 계산을 환율 변환(`EUR`)보다 먼저 해야 통화 변동 왜곡이 없는지, 아니면 환율 변환 후 증감률을 내야 하는지"*에 따라 `Precedence` 값을 명시적으로 설계해야 합니다.

### 5.4 Direct Lake Reframing & Fixed Identity vs SSO 동작

Direct Lake 시맨틱 모델이 최신 OneLake 데이터를 반영하는 메커니즘을 **Framing(리프레이밍)**이라고 합니다.

1. **Direct Lake Framing**: Lakehouse/Warehouse에 새 Delta 버전이 커밋되면(약 3초 내외 자동 갱신 옵션 `Keep your Direct Lake data up to date` ON 시, 또는 API/Pipeline의 `Semantic Model Refresh` 호출 시), Direct Lake는 **데이터를 복사하지 않고 Delta 로그의 최신 Parquet 파일 포인터 메타데이터만 1초 내외로 교체(Framing)**합니다!
2. **SSO vs Fixed Identity (고정 자격 증명)**:
   - 기본 설정은 **SSO (Single Sign-On)**이며, 사용자가 보고서를 열 때 사용자의 Entra ID 자격 증명이 OneLake로 전달됩니다.
   - 만약 **SQL Analytics Endpoint에만 RLS가 있고 OneLake에는 접근 권한이 없는 일반 Viewer**에게 보고서를 보여주려면 시맨틱 모델 Cloud Connection을 **Fixed Identity(소유자/Service Principal 고정 연결)**로 바꾸고, **RLS/OLS는 시맨틱 모델 내부에 직접 정의**해야 Fallback 없이 초고속 Direct Lake가 유지됩니다.

---

## 6. Domain 3 시험 직전 5분 핵심 체크리스트 (Exam Traps)

1. **`Auto Date/Time`이 켜져 있음**: 모델 내 모든 날짜 컬럼마다 숨겨진 `LocalDateTable`이 생겨 RAM을 낭비합니다. 반드시 끄고 **연속 날짜가 빠짐없이 들어있는 전용 `DimDate`에 `Mark as Date Table`**을 지정하세요.
2. **모든 관계가 `Both(양방향)`으로 설정됨**: 다중 Fact 모델에서 모호성 오류와 성능 붕괴의 주범입니다. **`1:N` 단방향(Single)**을 기본으로 두고, 필요 시 Bridge Table이나 `CROSSFILTER(..., Both)` 측정값을 쓰세요.
3. **`SUMX(DimCustomer, SUM(FactSales[Amount]))` 실행 시 모든 고객에 전체 합계가 나옴**: Row Context 안에서 `SUM`을 직접 써서 Context Transition이 발생하지 않았기 때문입니다. Measure 참조(`[Total Sales]`) 또는 `CALCULATE(SUM(...))`로 바꾸세요.
4. **Direct Lake 모델인데 속도가 DirectQuery처럼 느림**: Lakehouse의 **T-SQL View**를 연결했거나, 소형 Parquet 파일 과다(`OPTIMIZE` 누락)/SKU Guardrail 초과로 **DirectQuery로 Fallback**되었을 가능성이 높습니다.
5. **Performance Analyzer에서 `Other` 시간이 8초, `DAX query`가 0.5초임**: DAX 식 자체가 느린 것이 아니라 한 페이지에 30+개의 비주얼이 몰려 **렌더링/쿼리 대기열 경합**이 발생한 것입니다. 비주얼 수를 줄이거나 페이지를 분할하세요.


---

## 7. 실전 코드 랩: DAX Studio Server Timings 판독 & Calculation Group 예제

### 7.1 DAX Studio Server Timings 핵심 지표 판독법

DAX Studio에서 `Server Timings`를 켜고 쿼리를 실행했을 때 아래 지표들을 보고 즉시 병목의 성격을 판별할 수 있어야 합니다.

| 지표 | 의미 | 정상 기준 / 위험 신호 및 처방 |
| :--- | :--- | :--- |
| **`Total (ms)`** | 전체 쿼리 실행 시간 (`SE + FE`) | 대화형 BI 목표는 보통 **< 1,000ms (1초)**, 최대 < 3,000ms |
| **`FE %` vs `SE %`** | Formula Engine vs Storage Engine 시간 비율 | `FE`가 70% 이상이면 단일 스레드 로직 병목 (`IF`, `RANKX`, 복잡 반복자 리팩토링 필요) |
| **`SE Queries`** | Storage Engine에 날린 xmSQL 스캔 요청 수 | 1개 비주얼 측정값에 SE 쿼리가 수십 개 이상이면 불필요한 중첩 `CALCULATE`/분기문 의심 |
| **`CallbackDataID`** | SE가 자체 처리 못 해 FE 함수를 콜백 호출한 흔적 | **빨간불!** `IF(SUM(...) > 0, ...)`를 `SUMX` 안에 넣거나 비표준 분기를 쓰면 발생 → 분기 제거 및 필터 사전 계산으로 해결 |
| **`SE Cache`** | SE 메모리 캐시 히트 비율 | 벤치마크 시 반드시 상단 **`Clear Cache`** 버튼으로 캐시를 비운 뒤 Cold 실행 시간을 측정해야 정확함 |

### 7.2 Calculation Group (Time Intelligence) 실전 스크립트

```dax
-- Calculation Group: 'Time Intelligence' 내부의 Calculation Items 예시
-- 1) Current
SELECTEDMEASURE()

-- 2) YTD (Year-to-Date)
CALCULATE(
    SELECTEDMEASURE(),
    DATESYTD(DimDate[Date])
)

-- 3) PY (Prior Year)
CALCULATE(
    SELECTEDMEASURE(),
    SAMEPERIODLASTYEAR(DimDate[Date])
)

-- 4) YoY % (Year-over-Year Growth %) — Format String Expression 동적 변경 포함!
VAR Curr = SELECTEDMEASURE()
VAR Prev = CALCULATE(SELECTEDMEASURE(), SAMEPERIODLASTYEAR(DimDate[Date]))
RETURN
DIVIDE(Curr - Prev, Prev)
-- Format String Expression: "0.0%;-0.0%;0.0%"
```

- **주의사항**: `YoY %` 같은 비율 Calculation Item을 만들 때는 반드시 해당 Item의 **Format String Expression**을 `"0.0%;-0.0%;0.0%"`로 지정해야 원래 금액 서식(`$#,##0`)이 퍼센트로 올바르게 바뀝니다. 또한 특정 측정값(예: `[Margin %]`에 다시 `YoY %` 적용 방지)을 제어하려면 `ISSELECTEDMEASURE([Total Sales], [Total Cost])` 조건으로 보호할 수 있습니다.


### 7.3 XMLA Read/Write Endpoint & DirectQuery over Power BI Datasets
- **XMLA Read/Write Endpoint**: Fabric/Premium 용량 설정에서 XMLA Endpoint를 `Read Write`로 활성화하면 Tabular Editor, SSMS, DAX Studio, GitHub Actions가 시맨틱 모델에 직접 연결하여 개별 파티션 새로 고침, Calculation Groups 생성, OLS 정의, TMSL 스크립트 배포를 수행할 수 있습니다.
- **DirectQuery for Power BI Semantic Models (Chained Composite)**: 중앙 팀이 배포한 Golden `Import` 시맨틱 모델에 직접 Live Connection으로 연결한 상태에서 로컬 부서 전용 Excel/CSV 테이블을 추가하고 싶을 때, 기존 시맨틱 모델 연결을 **DirectQuery (Local Model)**로 전환해 확장할 수 있습니다.
