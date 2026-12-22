# Domain 1: OneLake · 레이크하우스 · 수집 (25%)

> **도메인 핵심 비중**: 전체 시험의 **25%** (CBT 500문항) · DP-600 "Plan, implement, and manage a solution for data analytics / Prepare and serve data" 및 PL-300 "Get data from different data sources" 핵심 영역입니다.

---

## 1. OneLake 단일 테넌트 데이터 레이크 아키텍처

Microsoft Fabric의 가장 근본적인 패러다임 전환은 **"애플리케이션별 스토리지 사일로"에서 "전사 단일 SaaS 데이터 레이크(OneLake) + 다중 컴퓨팅 엔진(OneCopy)"**로의 통합입니다.

### 1.1 OneLake의 3대 핵심 원칙

| 원칙 | 기술적 메커니즘 | 비즈니스 및 시험 핵심 효과 |
| :--- | :--- | :--- |
| **OneLake (단일 테넌트 레이크)** | Microsoft 365의 OneDrive처럼 **테넌트당 정확히 1개**의 논리적 데이터 레이크 자동 프로비저닝 (기반은 ADLS Gen2) | 별도 Azure 스토리지 계정 생성, SAS 키 관리, 네트워크 방화벽 수동 연결 불필요 |
| **OneCopy (단일 복사본)** | 모든 Fabric 엔진(Spark, Warehouse, Power BI Direct Lake, KQL)이 데이터를 **개방형 Delta Lake(Parquet) 포맷**으로 공유 | Spark에서 만든 테이블을 Warehouse로 복사하거나 Power BI로 Import 중복 적재할 필요 없음 |
| **Domains & Workspaces** | `Tenant → Domain (재무/영업/제조 등) → Workspace → Item (Lakehouse/Warehouse/Semantic Model)` | 데이터 메시(Data Mesh) 아키텍처 구현, 부서별 관리자 위임 및 용량(Capacity) 단위 과금 분리 |

### 1.2 OneLake Shortcuts (무복사 가상화 연동)

**Shortcuts**는 물리적인 데이터 이동이나 복제 없이 다른 위치의 데이터를 현재 Lakehouse의 `Tables` 또는 `Files` 폴더 아래에 심볼릭 링크처럼 마운트하는 기능입니다.

| 구분 | Internal Shortcut | External Shortcut |
| :--- | :--- | :--- |
| **대상 위치** | 동일 테넌트 내 다른 Fabric Lakehouse, Warehouse, KQL Database | 외부 클라우드 스토리지: **ADLS Gen2**, **Amazon S3**, **Google Cloud Storage(GCS)**, **Dataverse** |
| **데이터 이동** | **Zero-Copy** (물리적 복사 없음) | **Zero-Copy** (원본 클라우드에 그대로 유지, 읽기 시 온디맨드 페치 + 캐싱 옵션) |
| **Tables vs Files** | `Tables/` 아래 연결 시 대상이 유효한 **Delta 테이블**이어야 자동 테이블 인식 | `Files/` 아래는 CSV/JSON/Parquet 등 어떤 파일/폴더도 연결 가능 |
| **주의 및 제약 사항** | 대상 워크스페이스/아이템에 대한 적절한 OneLake 접근 권한 필요 | 교차 리전/교차 클라우드(S3/GCS → Fabric) 조회 시 **이그레스(Egress) 송신 비용** 및 네트워크 지연 고려 필요. **원본 삭제 시 Shortcut도 끊어짐** |

> [!TIP]
> **시험 출제 패턴 — Shortcut vs Copy Data**:
> - "기존 ADLS Gen2 또는 AWS S3 버킷에 있는 Delta Lake 데이터를 **데이터 복제 비용 없이** Fabric Lakehouse에서 바로 Spark 및 Direct Lake로 분석해야 한다" → **OneLake Shortcut**
> - "온프레미스 SQL Server 데이터를 매일 밤 정해진 시간에 스냅샷으로 Fabric에 안정적으로 격리 적재해야 한다" → **Data Pipeline (Copy Activity)** 또는 **Mirroring**(지원 클라우드 DB인 경우)

### 1.3 Delta Lake & V-Order 쓰기 최적화

Fabric의 모든 관리형 테이블(Lakehouse Tables, Warehouse Tables, Mirrored Tables)은 **Apache Delta Lake(Parquet + `_delta_log`)** 포맷을 표준으로 사용합니다. 여기에 Microsoft는 VertiPaq 엔진에 최적화된 독자 인코딩 기술인 **V-Order**를 결합했습니다.

- **V-Order란?**: Parquet 파일이 기록되는 시점(Write-time)에 행 그룹 정렬(Sorting), RLE(Run-Length Encoding), 사전 인코딩(Dictionary Encoding)을 수행하여 파일 크기 압축과 읽기 속도를 극대화하는 기술입니다.
- **성능 효과**: Power BI **Direct Lake** 로드 속도 및 Spark/SQL 읽기 성능을 최대 수배 가속하며 스토리지 크기를 50% 이상 줄일 수 있습니다.
- **트레이드오프 (언제 끄고 켜는가?)**:
  - V-Order 적용 시 **쓰기 CPU 시간이 약 15% 증가**합니다.
  - 따라서 빠른 수집만 중요한 **Bronze 계층(Ingestion-optimized)**이나 초고빈도 스트리밍 적재에서는 `spark.sql.parquet.vorder.enabled = false`로 두고, 분석 조회가 집중되는 **Silver 및 Gold 계층**에서는 반드시 V-Order를 활성화(기본값 또는 명시적 설정)하는 것이 모범 사례입니다.

```python
# PySpark에서 세션 단위 V-Order 활성화 및 테이블 쓰기 확인
spark.conf.set("spark.sql.parquet.vorder.enabled", "true")
spark.conf.set("spark.microsoft.delta.optimizeWrite.enabled", "true")
spark.conf.set("spark.microsoft.delta.optimizeWrite.binSize", "1073741824") # 1GB 타겟

df_gold.write.format("delta").mode("overwrite").saveAsTable("gold_fact_sales")
```

### 1.4 OneLake File Explorer & ABFS 경로 구조

- **OneLake File Explorer**: Windows 파일 탐색기(OneDrive 스타일)에서 내 모든 Fabric 워크스페이스와 Lakehouse의 `Files` / `Tables` 폴더를 로컬 드라이브처럼 탐색하고 CSV/Excel 파일을 드래그 앤 드롭 업로드할 수 있습니다.
- **ABFS (Azure Blob File System) 경로**: Spark 노트북이나 외부 도구에서 OneLake에 접근할 때는 GUID 또는 이름 기반 ABFS URI를 사용합니다.
  ```text
  abfss://<workspace_name_or_id>@onelake.dfs.fabric.microsoft.com/<item_name_or_id>.Lakehouse/Tables/silver_orders
  ```

---

## 2. Fabric 저장소 엔진 비교: Lakehouse vs Warehouse vs Eventhouse

시험에서 가장 빈번히 출제되는 아키텍처 선택 문제는 **"주어진 요구사항(파일 유형, 개발자 스킬셋, DML 쓰기 필요성, 지연 시간)에 맞는 Fabric 데이터 저장소 선택"**입니다.

### 2.1 Lakehouse vs Data Warehouse 완벽 비교표

| 비교 항목 | Fabric Lakehouse | Fabric Data Warehouse |
| :--- | :--- | :--- |
| **주력 대상 / 페르소나** | 데이터 엔지니어, 데이터 사이언티스트 (**Spark / Python / Scala**) | SQL 기반 데이터 웨어하우스 개발자, BI 엔지니어 (**T-SQL**) |
| **지원 데이터 유형** | **구조화(Delta 테이블) + 반정형/비정형 파일(CSV, JSON, 이미지, 로그)** | **구조화된 관계형 테이블만** (`Tables` 전용, `Files` 폴더 없음) |
| **쓰기(Write/DML) 엔진** | Spark (PySpark, Spark SQL, Scala, R), Dataflow Gen2, Copy Activity | **T-SQL (`INSERT`, `UPDATE`, `DELETE`, `MERGE`, `CTAS`, Stored Proc)**, Dataflow Gen2, Copy |
| **SQL 엔드포인트 특성** | 자동 생성되는 **SQL Analytics Endpoint는 읽기 전용(`SELECT`, View, Function만 가능)** | **완전한 읽기/쓰기 T-SQL 엔진** |
| **다중 테이블 트랜잭션** | 단일 Delta 테이블 단위 ACID (다중 테이블 원자성 미지원) | **다중 테이블 ACID 트랜잭션(`BEGIN TRAN ... COMMIT`) 완벽 지원** |
| **보안(RLS/CLS/DDM)** | SQL Endpoint를 통한 RLS/OLS/CLS/DDM 적용 가능 (Spark 직접 접근 시 OneLake 보안 경계 주의) | SQL 엔진 레벨 **RLS, CLS, Dynamic Data Masking(DDM)** 완전 지원 |
| **Medallion 최적 위치** | **Bronze(원시 파일+테이블) 및 Silver(대규모 Spark 정제)** | **Gold(엄격한 관계형 스타 스키마, T-SQL 마트)** 또는 SQL 중심 조직의 Silver/Gold |

> [!IMPORTANT]
> **시험 핵심 구분**:
> - *"기존 SQL Server의 T-SQL 저장 프로시저를 마이그레이션하고, 여러 테이블에 걸친 `UPDATE`/`DELETE` 트랜잭션(ACID)을 실행해야 한다"* → **Fabric Data Warehouse**
> - *"JSON 로그, 이미지, Parquet 파일을 한곳에 보관하고 PySpark 머신러닝 전처리와 읽기 전용 SQL 조회를 함께 쓰고 싶다"* → **Fabric Lakehouse**

### 2.2 Cross-Database T-SQL 무복사 쿼리

동일한 워크스페이스(또는 접근 가능한 타 워크스페이스) 안에 **Lakehouse**와 **Warehouse**가 공존할 때, 데이터 복사 없이 세 부분 이름(`database.schema.table`)으로 T-SQL 조인이 가능합니다.

```sql
-- Fabric Data Warehouse 내부에서 Lakehouse의 Silver 테이블과 Warehouse의 Gold 차원 테이블을 무복사 조인
SELECT
    d.CalendarYear,
    c.CustomerSegment,
    SUM(f.NetAmount) AS TotalSales
FROM MySilverLakehouse.dbo.silver_transactions AS f
INNER JOIN MyGoldWarehouse.dbo.DimDate AS d
    ON f.OrderDateKey = d.DateKey
INNER JOIN MyGoldWarehouse.dbo.DimCustomer AS c
    ON f.CustomerKey = c.CustomerKey
GROUP BY d.CalendarYear, c.CustomerSegment;
```

### 2.3 Real-Time Intelligence: Eventstream & Eventhouse (KQL Database)

배치(분/시간/일 단위) 처리가 아닌 **초~밀리초 단위 실시간 스트리밍** 워크로드에는 Lakehouse/Warehouse 대신 Real-Time Intelligence 스택을 선택합니다.

- **Eventstream**: Azure Event Hubs, IoT Hub, Apache Kafka, CDC 소스 등에서 실시간 이벤트를 **노코드(No-Code)**로 수집하고 필터·집계·라우팅(Eventhouse, Lakehouse, Data Activator로 분기)합니다.
- **Eventhouse (KQL Database)**: 시계열·로그·텔레메트리 데이터에 최적화된 Kusto 엔진 기반 저장소입니다. **KQL(Kusto Query Language)**로 수십억 건 로그를 1초 미만으로 검색/집계하며, **OneLake Availability**를 켜면 자동으로 Delta Parquet 형태로 OneLake에 미러링되어 Power BI Direct Lake와도 연계됩니다.
- **Data Activator (Activator)**: 스트림 데이터나 Power BI 대시보드 지표가 특정 임계치(예: 냉장 창고 온도 5도 초과 3분 지속)를 넘을 때 자동으로 Teams 알림, 이메일, Power Automate 플로우를 트리거하는 노코드 감지 엔진입니다.

---

## 3. 데이터 수집(Ingestion) 패턴 & 하이브리드 게이트웨이

### 3.1 Fabric 4대 수집 도구 선택 매트릭스

| 수집 방법 | 동작 방식 | 최적 시나리오 | 주요 제약 및 주의점 |
| :--- | :--- | :--- | :--- |
| **Data Pipeline (Copy Activity)** | 100+ 커넥터 기반 대용량 고속 병렬 복사 및 제어 흐름(ForEach, If, Lookup, Notebook 호출) | 테라바이트급 초기 일괄 적재, 파라미터 기반 다수 테이블 반복 수집, 엔드투엔드 파이프라인 오케스트레이션 | Copy 단계 자체는 복잡한 비즈니스 변환보다 이동에 초점. 온프레미스 연결 시 OPDG 필요 |
| **Dataflows Gen2** | Power Query GUI / M 언어 기반 시각적 추출·변환 + **Data Destination** 출력 지정 | 중소규모(수 GB 이하) 로우코드 정제, Excel/웹/API 결합, 기존 Power BI 분석가 역량 재사용 | 대용량(수억 행 이상) 조인/집계 시 CU 과소비. **출력 대상(Lakehouse/Warehouse)** 미지정 시 타 아이템 재사용 제한 |
| **Database Mirroring** | 운영 DB(Azure SQL, Snowflake, Cosmos DB 등)의 CDC/변경 로그를 OneLake Delta로 무코드 지속 복제 | 운영 OLTP DB 부하 없이 준실시간 복제본 유지, 복잡한 ETL 코드 배제 | 원본 DB의 변경 추적(CDC/Change Tracking) 요건 충족 필요. 미러링된 테이블 자체는 읽기 전용 |
| **Spark Notebook Ingestion** | Python(`requests`, `azure-storage`), PySpark로 REST API, 복잡 JSON, 비정형 파일 직접 파싱 적재 | 페이지네이션이 복잡한 커스텀 REST API, 중첩 다중 JSON 분해, 대용량 파일 병렬 파싱 | 코드(Python/PySpark) 유지보수 역량 필수, 소량 데이터에는 세션 기동 시간 오버헤드 |

### 3.2 Dataflow Gen1 vs Dataflow Gen2 핵심 차이

| 기능 | Power BI Dataflow (Gen1) | Fabric Dataflow Gen2 |
| :--- | :--- | :--- |
| **출력 저장 위치** | 내부 숨겨진 ADLS Gen2 저장소 (CDM 포맷) | **명시적 Data Destination 지정 가능** (Lakehouse, Warehouse, Azure SQL, KQL DB) |
| **고속 복사 스테이징** | Enhanced Compute Engine (Premium 전용 제한적) | **Fast Copy & Staging Lakehouse/Warehouse 자동 활용** |
| **파이프라인 연동** | 독립 스케줄 중심 (연계 제한) | **Data Pipeline 내 Activity로 직접 호출** 및 조건부 후속 작업 연결 |
| **시맨틱 모델 연결** | Power BI Dataflows 커넥터 필수 | Destination인 Lakehouse/Warehouse에 **Direct Lake**로 즉시 연결 가능 |

### 3.3 하이브리드 네트워크 연결: On-Premises Data Gateway(OPDG) vs VNet Data Gateway

사내 데이터센터 또는 사설망(Private Endpoint) 내부의 데이터에 Fabric이 안전하게 접근하려면 반드시 게이트웨이를 거쳐야 합니다.

1. **On-Premises Data Gateway (Standard / Enterprise Mode)**
   - 사내 Windows 서버에 설치하여 아웃바운드 Azure Service Bus 터널(포트 443 등)로 연결하므로 인바운드 방화벽 포트를 열 필요가 없습니다.
   - **고려사항**: 다중 사용자 공유, Dataflow Gen2, Data Pipeline, 예약 새로 고침, DirectQuery를 모두 지원하며 장애 복구 및 부하 분산을 위해 **게이트웨이 클러스터(2대 이상 노드)** 구성이 모범 사례입니다.
2. **On-Premises Data Gateway (Personal Mode)**
   - 단일 사용자의 PC에 설치하며 Power BI 시맨틱 모델 Import 수동/예약 새로 고침만 지원합니다.
   - **시험 함정**: Personal Mode는 **DirectQuery, Dataflow Gen2, Data Pipeline, 다중 관리자 공동 운영을 지원하지 않습니다.** 엔터프라이즈 시나리오에서는 절대 선택하지 않습니다.
3. **Virtual Network (VNet) Data Gateway**
   - 별도 온프레미스 VM 관리 없이 Azure가 관리하는 컨테이너 형태로 **Azure VNet 서브넷**에 주입됩니다. Private Endpoint 뒤에 숨겨진 Azure SQL, Synapse, Snowflake 등에 안전하게 연결할 때 최적입니다(Fabric F-SKU / Premium 용량 필요).

---

## 4. Medallion 아키텍처 & Delta Lake 테이블 유지관리

### 4.1 Bronze · Silver · Gold 3계층 설계 책임

| 계층 | 목적 및 데이터 상태 | 저장 형식 & 권장 엔진 | 주요 변환 작업 |
| :--- | :--- | :--- | :--- |
| **Bronze (Raw)** | 원본 시스템 데이터 그대로의 랜딩 존 (Single Source of Truth 보존) | Lakehouse `Files/` (원본 포맷) + `Tables/` (Append-only Delta, **V-Order OFF 권장**) | 메타데이터 태깅(`_ingested_at`, `_source_file`), 최소 스키마 검증, 절대 원본 덮어쓰기 금지 |
| **Silver (Validated / Enriched)** | 정제·표준화·통합된 엔터프라이즈 엔터티 (3NF/정규화 또는 통합 마스터) | Lakehouse Delta Tables (또는 Warehouse, **V-Order ON**) | Null/중복 제거, 데이터 타입 캐스팅, 키 정합성 검증, 다중 소스 통합, **SCD Type 2 이력 관리** |
| **Gold (Curated / Serving)** | 특정 비즈니스 도메인 BI 소비에 최적화된 집계 및 **Star Schema** | Warehouse 또는 Lakehouse Delta Tables (**V-Order ON + OPTIMIZE**) | Fact & Dimension 분리, Surrogate Key 매핑, 사전 집계(Aggregations), **Power BI Direct Lake 연결 대상** |

> [!NOTE]
> **Direct Lake 소비 원칙**: Power BI 보고서와 시맨틱 모델은 반드시 **Gold 계층**(또는 정제된 Silver 계층)만 연결해야 합니다. Bronze 원시 테이블에 보고서를 직접 연결하면 스키마 변경 시 보고서가 즉시 깨지고 중복 데이터로 KPI가 왜곡됩니다.

### 4.2 Delta Lake 유지관리 명령어 4대장 (DP-600 필수 구분)

빈번한 Append/MERGE 작업이 일어나면 수천~수십만 개의 작은 Parquet 파일이 생성되는 **Small File Problem**이 발생해 Direct Lake와 Spark 읽기 성능이 급락합니다.

| 명령어 / 기능 | 역할 | 내부 동작 및 효과 | 주의 사항 및 시험 함정 |
| :--- | :--- | :--- | :--- |
| **`OPTIMIZE`** | **파일 병합 (Compaction)** | 수많은 작은 Parquet 파일들을 적정 크기(기본 약 1GB)의 큰 파일로 재작성하여 파일 오픈/메타데이터 오버헤드 제거 | V-Order가 켜져 있으면 병합 시 V-Order 압축이 함께 적용됨 |
| **`ZORDER BY (col)`** | **다차원 데이터 스키핑** | 자주 `WHERE` 필터링되는 고카디널리티 컬럼(`CustomerID`, `Date`) 값을 기준으로 같은 범위 행을 동일 파일에 물리 배치(Min/Max 통계 활용) | 한 번에 너무 많은 컬럼(4개 이상)을 지정하면 클러스터링 효율이 급감함(보통 1~2개 키 권장) |
| **`VACUUM`** | **과거 버전 파일 물리 삭제** | `OPTIMIZE`나 `MERGE` 이후 `_delta_log`에서 더 이상 참조하지 않는 구버전 Parquet 파일을 보존 기간(기본 **7일 = 168시간**) 이후 물리 삭제해 스토리지 비용 절감 | 보존 기간을 너무 짧게(`RETAIN 0 HOURS`) 설정하면 실행 중인 장기 쿼리가 실패하고 **해당 시점으로 Time Travel 복구가 불가능**해짐 |
| **Time Travel** | **과거 스냅샷 조회 및 복구** | `_delta_log` 트랜잭션 버전을 참조해 `VERSION AS OF 12` 또는 `TIMESTAMP AS OF '...'`로 과거 상태 조회 및 `RESTORE TABLE` 복구 | `VACUUM`으로 물리 파일이 이미 삭제된 과거 버전으로는 Time Travel이 불가능함 |

```sql
-- Spark SQL에서 Delta 테이블 Compaction + Z-Order + 구버전 정리 실행 예시
OPTIMIZE gold_fact_sales
ZORDER BY (CustomerKey, OrderDateKey);

-- 기본 168시간(7일) 보존 기간 이후 고아 파일 정리
VACUUM gold_fact_sales RETAIN 168 HOURS;

-- 잘못 적재된 경우 직전 버전으로 시점 조회 및 복원
SELECT COUNT(*) FROM gold_fact_sales VERSION AS OF 14;
RESTORE TABLE gold_fact_sales TO VERSION AS OF 14;
```

### 4.3 Schema Enforcement vs Schema Evolution & CDC MERGE

1. **Schema Enforcement (기본 활성화)**: 쓰기 시 대상 Delta 테이블 스키마와 컬럼명·데이터 타입이 다르면 파이프라인을 즉시 실패시켜 오염된 데이터 유입(Silver/Gold 파손)을 막습니다.
2. **Schema Evolution (`mergeSchema = true`)**: 의도적으로 업스트림에 신규 컬럼이 추가될 때만 선택적으로 허용하여 기존 데이터를 깨뜨리지 않고 새 컬럼을 병합합니다. (`overwriteSchema = true`는 스키마를 완전히 갈아엎으므로 운영 파이프라인에서 극히 주의해야 함)
3. **Watermark 기반 Incremental Ingestion & Delta `MERGE`**:
   - 전체 10억 행을 매일 `Overwrite`하는 대신 컨트롤/워터마크 테이블에 마지막 적재 `LastModifiedDate`를 기록해 변경분만 추출합니다.
   - 추출된 변경분은 `MERGE INTO`를 통해 **일치하면 `UPDATE`, 신규면 `INSERT`, 삭제 플래그면 `DELETE`**를 원자적으로 수행합니다.

```python
from delta.tables import DeltaTable

target = DeltaTable.forName(spark, "silver_customers")
(target.alias("t")
    .merge(df_updates.alias("s"), "t.CustomerID = s.CustomerID")
    .whenMatchedUpdate(condition="s.IsDeleted = false", set={
        "CustomerName": "s.CustomerName",
        "Tier": "s.Tier",
        "UpdatedAt": "s.UpdatedAt"
    })
    .whenMatchedDelete(condition="s.IsDeleted = true")
    .whenNotMatchedInsertAll(condition="s.IsDeleted = false")
    .execute())
```


---

## 5. 심화 실전: OneLake 보안 · Shortcuts 캐싱 · 아키텍처 의사결정 매트릭스

### 5.1 OneLake 보안 경계: Workspace Role vs Item Permissions vs SQL Endpoint Security

Microsoft Fabric에서는 "사용자가 어느 경로로 데이터를 읽는가"에 따라 적용되는 보안 계층이 달라집니다. 이 차이를 모르면 Lakehouse에 민감 데이터를 올렸다가 권한 우회 사고가 발생합니다.

| 접근 경로 | 적용되는 보안 계층 | 시험 핵심 포인트 |
| :--- | :--- | :--- |
| **Workspace Role (`Admin`, `Member`, `Contributor`, `Viewer`)** | 워크스페이스 전체 아이템 및 OneLake 파일 접근 | `Contributor` 이상은 Lakehouse/Warehouse 내부 데이터를 수정·조회할 수 있으며 Spark 노트북으로 직접 파일을 읽습니다. |
| **Item Sharing (`Read`, `ReadAll`, `Build`)** | 특정 Lakehouse 또는 Warehouse 단위 공유 | `Read`만 주면 SQL Analytics Endpoint 접근만 허용되며, **`ReadAll` (OneLake data access)**을 주어야 Spark/OneLake API로 직접 Parquet 파일을 읽을 수 있습니다. |
| **SQL Analytics Endpoint / Warehouse T-SQL Security** | SQL 엔진 레벨의 **RLS, CLS(Column-Level Security), DDM(Dynamic Data Masking)** | 사용자가 T-SQL(또는 DirectQuery 모드 시맨틱 모델)을 통해 조회할 때 행/열 단위로 마스킹·필터링됩니다. **주의: 사용자에게 `ReadAll` 또는 Workspace `Contributor+`를 주면 Spark로 OneLake 파일을 직접 읽어 SQL 보안을 우회할 수 있습니다!** |
| **OneLake Security (RBAC)** | 폴더/테이블 단위 직접 OneLake 접근 제어 | Power BI Direct Lake(SSO 모드) 및 Spark에서 동일한 OneLake 폴더/테이블 권한을 일관되게 강제하기 위한 통합 보안 모델입니다. |

### 5.2 External Shortcuts 성능 최적화: Caching & Cross-Region Egress

Amazon S3 또는 Google Cloud Storage(GCS)에 있는 대용량 Parquet/Delta 데이터를 **External Shortcut**으로 연결할 때는 네트워크 비용과 지연을 관리해야 합니다.

1. **Shortcut Caching (OneLake 캐싱)**:
   - 워크스페이스 설정에서 **OneLake Cache for Shortcuts**를 활성화하면 S3/GCS에서 한 번 읽어온 파일(보통 최근 접근 파일, 최대 24시간 TTL 등 정책 적용)을 Fabric 로컬 캐시에 임시 보관합니다.
   - 반복적인 Power BI Direct Lake 로드나 Spark 탐색 쿼리 시 매번 클라우드 간 **Egress(송신) 요금**을 내거나 네트워크 지연을 겪는 현상을 크게 줄일 수 있습니다.
   - *제약*: 캐시는 일정 크기 제한(예: 1GB 이상 초거대 단일 파일 제외 등 정책) 및 보존 기간이 있으며, 실시간성이 극도로 중요하거나 외부 데이터가 1분마다 덮어씌워지는 경우 캐시 지연 여부를 확인해야 합니다.
2. **동일 리전 배치 원칙**: Shortcut 대상인 ADLS Gen2 스토리지 계정은 가급적 Fabric Capacity와 **동일한 Azure 리전**에 두어야 교차 리전 데이터 전송 비용과 대역폭 병목을 피할 수 있습니다.

### 5.3 엔드투엔드 수집·저장 아키텍처 의사결정 시나리오 6선

| 시험 시나리오 요구사항 | 최적 Fabric 솔루션 조합 | 배제해야 할 오답 선택지 |
| :--- | :--- | :--- |
| **1. 사내 온프레미스 SQL Server(500GB)를 매일 밤 적재 후 T-SQL 저장 프로시저로 변환** | **OPDG (Standard)** + **Data Pipeline (Copy Activity)** → **Fabric Warehouse** | Personal Mode OPDG (Pipeline/다중 사용자 미지원), Lakehouse SQL Endpoint (저장 프로시저 쓰기 불가) |
| **2. Amazon S3에 이미 Delta 포맷으로 저장된 10TB 로그를 복사 비용 없이 Power BI로 분석** | **Lakehouse `Tables/` External Shortcut (S3)** → **Direct Lake Semantic Model** | Data Pipeline Copy Activity (불필요한 10TB 복제 비용 및 시간 소요) |
| **3. 분석가 팀(SQL/Spark 비숙련)이 SharePoint Excel + 웹 API를 결합해 Lakehouse 테이블로 매주 적재** | **Dataflow Gen2** (Power Query GUI + **Data Destination = Lakehouse**) | Spark Notebook (코드 역량 불일치), Dataflow Gen1 (Lakehouse 직접 출력 미지원) |
| **4. Azure SQL DB 운영 데이터를 ETL 코드 없이 5분 내외 지연으로 OneLake에 동기화** | **Database Mirroring (Azure SQL DB)** | 매 5분마다 Full Overwrite Copy Pipeline (OLTP 부하 폭증 및 비용 낭비) |
| **5. 공장 IoT 센서에서 초당 5만 건 JSON 이벤트를 받아 5초 이내 임계치 초과 알림 발송** | **Eventstream** → **Eventhouse (KQL DB)** + **Data Activator** | Dataflow Gen2 / 배치 Spark (초 단위 지연 요구사항 충족 불가) |
| **6. 반정형 중첩 JSON 수백만 개를 파싱·정규화한 뒤 향후 시점 롤백이 가능해야 함** | **Lakehouse (`Files/` → `Tables/` Delta)** + **PySpark Notebook** (Time Travel 활용) | Fabric Warehouse (비정형 JSON 파일 직접 저장소 `Files/` 미지원) |

---

## 6. Domain 1 시험 직전 5분 핵심 체크리스트 (Exam Traps)

1. **"SQL Analytics Endpoint에서 `UPDATE`/`INSERT` 실행"** → 절대 불가! Lakehouse의 SQL Endpoint는 **읽기 전용**입니다. DML 쓰기가 필요하면 **Fabric Warehouse** 또는 Lakehouse의 **Spark**를 선택하세요.
2. **"Shortcuts로 연결한 뒤 원본 S3/ADLS 파일을 삭제해도 안전하다"** → 거짓! Shortcut은 단순 가상 포인터(Zero-Copy)이므로 원본이 지워지면 즉시 깨집니다.
3. **"모든 Bronze 테이블에 V-Order를 무조건 켜야 가장 빠르다"** → 거짓! Bronze는 고속 수집(Ingestion-optimized)이 목적이므로 V-Order를 끄고, 읽기가 집중되는 **Silver/Gold**에 켜는 것이 정석입니다.
4. **"Personal Mode 게이트웨이로 Dataflow Gen2와 DirectQuery를 운영한다"** → 절대 불가! 공유·Dataflow Gen2·Pipeline·DirectQuery에는 반드시 **Standard(Enterprise) Mode OPDG** 또는 **VNet Data Gateway**를 써야 합니다.
5. **"`VACUUM RETAIN 0 HOURS`로 매일 스토리지를 비운다"** → 매우 위험! 진행 중인 장기 쿼리 실패 및 **Delta Time Travel 복구 불가**를 초래합니다(기본 안전 보존 기간 168시간 = 7일 유지).


---

## 7. 실전 코드 랩: Data Pipeline 파라미터화 & Lakehouse Schema Management

### 7.1 Data Pipeline 동적 파라미터화 (Metadata-Driven Ingestion)

엔터프라이즈 환경에서는 테이블 100개를 수집하기 위해 Copy Activity를 100개 그리지 않습니다. **메타데이터 주도 파이프라인(Metadata-Driven Pipeline)** 패턴을 사용합니다.

1. **Control Table (`etl_metadata_tables`)**: Lakehouse 또는 Warehouse에 `SourceSchema`, `SourceTable`, `WatermarkColumn`, `LastWatermarkValue`, `TargetTable` 컬럼을 가진 제어 테이블을 둡니다.
2. **Lookup Activity**: 활성화된(`IsActive = 1`) 수집 대상 목록을 조회합니다.
3. **ForEach Activity (Batch Count 병렬 제어)**: `@activity('LookupTables').output.value`를 순회하며 각 항목의 `@item().SourceTable`과 워터마크 조건을 Copy Activity의 동적 SQL 쿼리(`SELECT * FROM @{item().SourceSchema}.@{item().SourceTable} WHERE @{item().WatermarkColumn} > '@{item().LastWatermarkValue}'`)에 주입합니다.
4. **Script / Stored Procedure / Notebook Activity**: Copy 성공 후에만 워터마크 테이블의 `LastWatermarkValue`를 최신 최대값으로 갱신하여 멱등성(Idempotency)을 보장합니다.

### 7.2 Spark Environment · Library Management & Resource Profile

- **Fabric Environment Item**: 워크스페이스 내에서 PySpark 노트북들이 공통으로 사용할 Python/R 패키지(PyPI, Conda, 커스텀 `.whl` 파일)와 Spark 런타임 속성(`spark.sql.parquet.vorder.enabled`, `spark.microsoft.delta.optimizeWrite.enabled`)을 중앙 관리하는 재사용 가능 아이템입니다.
- **Starter Pool vs Custom Pool**: **Starter Pool**은 Microsoft가 사전 예열해 둔 클러스터 풀로 5~10초 내로 빠르게 기동되므로 대부분의 워크로드에 기본 권장됩니다. 특정 GPU/초대형 메모리 노드나 VNet Managed Private Endpoint 구성이 필요할 때만 Custom Spark Pool을 구성합니다.
- **Resource Profile (`readHeavy` vs `writeHeavy`)**: Fabric Spark는 `spark.fabric.resourceProfile` 설정을 통해 읽기 중심 분석 작업과 대량 쓰기/ETL 작업에 맞춰 동적 할당·캐싱·Shuffle 파티션 전략을 자동 튜닝할 수 있습니다.


### 7.3 OneLake Data Hub & Managed Private Endpoints 요약
- **OneLake Data Hub**: 조직 내 자신이 접근 권한을 가진 모든 Lakehouse, Warehouse, KQL DB, Semantic Model을 한곳에서 검색하고 Endorsement(`Promoted`, `Certified`) 필터로 신뢰할 수 있는 골든 자산을 즉시 재사용하는 중앙 카탈로그입니다.
- **Managed Private Endpoints (MPE)**: 공용 인터넷을 차단한 Azure SQL, Azure Storage, Snowflake 등의 VNet 리소스에 Fabric Spark 런타임이 사설 IP로 안전하게 연결할 수 있도록 워크스페이스 수준에서 구성하는 관리형 프라이빗 엔드포인트입니다(F-SKU 용량 및 승인 필요).

### 7.4 Fabric Mirroring vs Shortcuts vs Copy Activity 요약 비교
- **Zero-Copy 가상 참조(Shortcuts)**: ADLS Gen2/S3/GCS에 이미 존재하는 Delta/Parquet 자산을 복사 없이 즉시 마운트할 때 최적입니다.
- **무코드 지속 CDC 복제(Database Mirroring)**: Azure SQL DB·Snowflake·Cosmos DB 운영 데이터를 별도 파이프라인 유지보수 없이 OneLake에 준실시간 동기화할 때 선택합니다.
- **제어형 배치 수집(Data Pipeline Copy)**: 온프레미스 DB, 다중 파일 벌크 적재, 파라미터 기반 동적 루프(`ForEach`) 및 스냅샷 아카이빙이 필요할 때 사용합니다.
