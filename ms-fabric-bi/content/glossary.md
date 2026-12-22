# 📖 Microsoft Fabric & Power BI (DP-600 · PL-300) 대백과 용어사전

> **사용 팁**: 상단 검색창에 키워드(`OneLake`, `Shortcuts`, `V-Order`, `Query Folding`, `Direct Lake`, `CALCULATE`, `RLS`, `PBIP`, `Smoothing` 등)를 입력하면 해당 용어 카드가 즉시 필터링됩니다. 총 100개 핵심 개념이 4개 도메인별로 정리되어 있습니다.

---

## Domain 1: OneLake · 레이크하우스 · 수집 (25 Terms)

### OneLake
Microsoft 365의 OneDrive처럼 테넌트당 단 1개만 자동 프로비저닝되는 Fabric 통합 SaaS 논리 데이터 레이크입니다. ADLS Gen2를 기반으로 구축되며, 테넌트 내 모든 워크스페이스와 엔진(Spark, Data Warehouse, Power BI, Eventhouse)이 별도 스토리지 계정 생성·SAS 키 발급·연결 문자열 관리 없이 단일 네임스페이스 아래 데이터를 공유합니다. 테넌트 내 도메인(Domains)과 워크스페이스로 논리적 경계를 나누어 데이터 메시 거버넌스를 구현합니다.

### OneCopy
데이터를 엔진(Spark, T-SQL Warehouse, Power BI Import)마다 중복 복사·적재하지 않고, OneLake 위에서 단일 개방형 포맷(Delta Lake Parquet)을 그대로 공유해 읽고 쓰는 Fabric의 핵심 아키텍처 원칙입니다. 엔진 간 불필요한 ETL 복제 파이프라인, 스토리지 이중 과금, 데이터 시점 불일치 문제를 근본적으로 제거합니다. Direct Lake 모드가 가능한 이유도 바로 OneCopy 기반의 개방형 Delta 공유 덕분입니다.

### OneLake Shortcuts
ADLS Gen2, Amazon S3, Google Cloud Storage(GCS), Dataverse 또는 다른 Fabric 워크스페이스의 데이터를 물리적으로 복사하지 않고 Lakehouse의 `Tables` 또는 `Files` 아래에 심볼릭 포인터로 마운트하는 무복사(Zero-Copy) 가상화 기능입니다. `Tables/` 아래 연결 시 대상 경로는 유효한 Delta 테이블이어야 자동 인식되며, 교차 클라우드(S3/GCS) 조회 시 Shortcut Caching과 Egress 송신 비용을 고려해야 하고 원본 삭제 시 Shortcut도 끊어집니다.

### V-Order
Microsoft Fabric의 Spark, Warehouse, Dataflow Gen2가 Delta Parquet 파일을 기록할 때 적용하는 쓰기 시점(Write-time) 컬럼 정렬·RLE·사전 인코딩 최적화 기술입니다. Power BI Direct Lake 및 SQL 읽기 속도를 극대화하고 스토리지 용량을 크게 절감하지만, 쓰기 CPU 연산이 약 15% 증가하므로 고속 수집 위주의 Bronze 계층에서는 끄고(Ingestion-optimized) 읽기가 집중되는 Silver/Gold 계층에 켜는 것이 표준 모범 사례입니다.

### Delta Lake
Apache Parquet 파일 위에 트랜잭션 로그(`_delta_log`)를 결합해 ACID 트랜잭션, Time Travel(버전 조회 및 복원), Schema Enforcement/Evolution, Upsert(`MERGE INTO`)를 지원하는 개방형 레이크하우스 스토리지 포맷입니다. Microsoft Fabric의 Lakehouse, Warehouse, Database Mirroring 모든 관리형 테이블의 표준 저장 포맷으로, Spark와 T-SQL 엔진이 동일한 데이터 위에서 안전하게 동작하게 합니다.

### Fabric Lakehouse
비정형·반정형 원시 파일(`Files/`: CSV, JSON, 이미지, 로그)과 정형 Delta 테이블(`Tables/`)을 단일 아이템에 함께 저장하고 Spark(PySpark, Spark SQL, Scala) 엔지니어링 및 ML 워크로드를 수행하는 저장소입니다. 생성 시 읽기 전용 **SQL Analytics Endpoint**와 기본 시맨틱 모델이 자동으로 함께 생성되며, Medallion 아키텍처의 Bronze 및 Silver 계층 구축에 가장 널리 쓰입니다.

### SQL Analytics Endpoint (Lakehouse)
Fabric Lakehouse 생성 시 자동으로 제공되는 T-SQL 쿼리 인터페이스입니다. Lakehouse의 Delta 테이블을 T-SQL `SELECT`, View, Table-Valued Function으로 조회하고 SQL 레벨 RLS/CLS/DDM을 적용할 수 있지만, **완전 읽기 전용**이므로 `INSERT`, `UPDATE`, `DELETE`, `MERGE` DML 쓰기 작업이나 저장 프로시저 기반 데이터 변경은 불가능합니다(쓰기는 Spark 또는 Fabric Warehouse 사용).

### Fabric Data Warehouse
관계형 스키마와 다중 테이블 ACID 트랜잭션(`BEGIN TRAN ... COMMIT`), 완전한 T-SQL DDL/DML(`INSERT`, `UPDATE`, `DELETE`, `MERGE`, `CTAS`, Stored Procedure)을 지원하는 완전 관리형 엔터프라이즈 데이터 웨어하우스입니다. 내부 데이터는 OneLake에 Delta Parquet로 저장되며, 비정형 `Files/` 영역 없이 구조화된 SQL 중심 EDW/Gold 스타 스키마 구축에 최적입니다.

### Cross-Database T-SQL Query
동일 워크스페이스(또는 접근 권한이 있는 다른 워크스페이스) 내 Fabric Warehouse와 Lakehouse SQL Analytics Endpoint 간에 세 부분 이름(`DBName.SchemaName.TableName`)을 사용해 데이터를 물리적으로 복사하지 않고 실시간 T-SQL 조인을 수행하는 기능입니다. Spark로 정제한 Silver Lakehouse 테이블과 Warehouse 마스터 차원 테이블을 무복사 통합하거나 CTAS로 Gold 테이블을 생성할 때 필수입니다.

### Medallion Architecture (Bronze · Silver · Gold)
레이크하우스 데이터를 품질과 성숙도 단계에 따라 3계층으로 계층화하는 아키텍처 패턴입니다. **Bronze**는 원본 포맷·이력 그대로 Append-only 적재해 재처리 가능성(Replayability)을 보장하고, **Silver**는 중복 제거·타입 정합성·SCD Type 2 정제를 수행하며, **Gold**는 BI/Direct Lake 소비용 Star Schema(Fact/Dim)와 V-Order 최적화 테이블을 제공합니다. Power BI 보고서는 반드시 Gold(또는 정제 Silver)만 연결해야 합니다.

### Eventstream
Azure Event Hubs, IoT Hub, Apache Kafka, CDC 소스 등에서 발생하는 초 단위 실시간 스트리밍 이벤트를 노코드(No-Code) GUI로 수집·필터링·집계·변환하고 Eventhouse, Lakehouse, Data Activator 등 여러 목적지로 동시 라우팅하는 Fabric Real-Time Intelligence 수집 서비스입니다. 배치 Data Pipeline이나 Dataflow Gen2로는 감당할 수 없는 저지연 이벤트 파이프라인에 선택합니다.

### Eventhouse & KQL Database
대규모 시계열, IoT 텔레메트리, 애플리케이션 로그 스트리밍 데이터에 최적화된 Kusto 엔진 기반 실시간 저장소입니다. KQL(Kusto Query Language)로 수십억 건 로그를 1초 미만으로 검색·집계하며, OneLake Availability를 활성화하면 자동으로 Delta Parquet 형태로 OneLake에 미러링되어 Power BI Direct Lake와도 연계 분석이 가능합니다.

### Data Activator (Activator)
Eventstream의 실시간 스트림 데이터나 Power BI 대시보드/보고서 지표가 사전에 정의한 조건(예: 물류 창고 온도 5도 초과 3분 지속, 일 매출 임계치 미달)을 충족할 때 자동으로 Microsoft Teams 알림, 이메일, Power Automate 워크플로를 트리거하는 노코드 감지·대응 엔진입니다. 단순 모니터링을 넘어 이벤트 기반 자동 액션(Actionable BI)을 구현할 때 사용합니다.

### Data Factory Data Pipelines
온프레미스·클라우드 100+ 커넥터로부터 테라바이트급 원시 데이터를 고속 병렬 복사(Copy Activity)하고 `ForEach`, `If Condition`, `Lookup`, Notebook/Dataflow Gen2 호출을 DAG 형태로 오케스트레이션하는 제어 흐름 서비스입니다. 워터마크 제어 테이블과 결합한 메타데이터 주도 동적 반복 수집(Metadata-Driven Pipeline)에 최적입니다.

### Dataflow Gen2
Power Query GUI와 M 언어로 데이터를 로우코드 정제·결합한 뒤, 명시적 출력 대상(**Data Destination**: Lakehouse, Warehouse, Azure SQL, KQL DB)을 지정해 적재할 수 있는 Fabric 데이터 준비 아이템입니다. Power BI Dataflow Gen1과 달리 명시적 출력 대상 지정, Fast Copy 고속 스테이징, Data Pipeline Activity 호출 연계를 모두 지원합니다(단, 수십억 행 대규모 처리에는 Spark 권장).

### Database Mirroring
별도 ETL 파이프라인 코드 작성 없이 Azure SQL DB, Snowflake, Azure Cosmos DB 등의 운영 데이터베이스 변경 로그(CDC)를 OneLake Delta 테이블로 지속·자동 복제하는 무코드 준실시간 복제 기능입니다. 운영 OLTP DB 부하를 최소화하면서 항상 최신 분석용 복제본을 유지하며, 미러링된 테이블 자체는 읽기 전용입니다.

### On-Premises Data Gateway (Standard Mode)
방화벽 내부의 온프레미스 SQL Server·Oracle·파일 서버에 인바운드 포트 개방 없이 아웃바운드 Azure Service Bus 터널로 안전하게 연결하는 엔터프라이즈 게이트웨이입니다. 다중 관리자 공동 운영, 고가용성 게이트웨이 클러스터, Dataflow Gen2, Data Pipeline, DirectQuery, 예약 새로 고침을 모두 지원하는 프로덕션 표준 모드입니다.

### On-Premises Data Gateway (Personal Mode)
단일 사용자 PC에 설치되어 개인의 Power BI 시맨틱 모델 Import 수동/예약 새로 고침만 지원하는 제한된 게이트웨이 모드입니다. DirectQuery, Dataflow Gen2, Data Pipeline, 다중 사용자 관리 및 클러스터 구성을 전혀 지원하지 않으므로 엔터프라이즈 협업 및 DP-600/PL-300 운영 시나리오에서는 절대 선택하지 않습니다.

### Virtual Network (VNet) Data Gateway
별도 온프레미스 VM이나 서버 패치 관리 없이 Microsoft가 관리하는 컨테이너 형태로 Azure VNet 서브넷 내부에 주입되어 Private Endpoint 뒤에 보호된 Azure SQL·Synapse·Snowflake 등에 안전하게 연결하는 클라우드 게이트웨이입니다(Fabric F-SKU 또는 Power BI Premium 용량 필요).

### OPTIMIZE (Delta Compaction)
빈번한 스트리밍/증분 적재로 인해 수만~수십만 개의 작은 Parquet 파일이 쌓여 메타데이터 읽기 오버헤드가 커지는 Small File Problem을 해결하기 위해, 소형 파일들을 적정 크기(기본 약 1GB)의 큰 파일로 병합하는 Delta 유지관리 명령입니다. Direct Lake가 Parquet 파일 수 한도를 넘겨 DirectQuery로 Fallback되는 현상을 예방하는 데 필수적입니다.

### Z-Order
`OPTIMIZE table ZORDER BY (col1, col2)` 구문으로 실행해 자주 `WHERE` 조건으로 필터링되는 고카디널리티 컬럼(`CustomerID`, `OrderDate`) 값이 비슷한 행들을 동일한 Parquet 파일에 물리적으로 모아 배치함으로써 쿼리 시 불필요한 파일 스캔을 건너뛰게(Data Skipping) 하는 다차원 클러스터링 기법입니다. 한 번에 1~2개 핵심 필터 컬럼에만 적용하는 것이 효율적입니다.

### VACUUM
`OPTIMIZE`나 `MERGE` 이후 `_delta_log`에서 더 이상 참조하지 않는 만료된 구버전 Parquet 파일을 보존 기간(기본 7일 = 168시간) 이후 물리적으로 삭제해 스토리지 비용을 절감하는 명령입니다. 보존 기간을 `RETAIN 0 HOURS`처럼 너무 짧게 잡으면 진행 중인 장기 쿼리 실패 및 Time Travel 복구 불가 위험이 생깁니다.

### Delta Time Travel
Delta 트랜잭션 로그(`_delta_log`)의 버전 번호나 타임스탬프를 지정해(`VERSION AS OF`, `TIMESTAMP AS OF`) 과거 시점 데이터를 조회하거나 `RESTORE TABLE`로 오염된 테이블을 정상 버전으로 즉시 롤백하는 기능입니다. 단, `VACUUM` 명령으로 이미 물리 파일이 삭제된 과거 버전 시점으로는 Time Travel 조회가 불가능합니다.

### Schema Enforcement vs Schema Evolution
Delta Lake의 스키마 무결성 방어 기제입니다. **Schema Enforcement**(기본 활성화)는 대상 테이블과 컬럼명·데이터 타입이 다른 잘못된 데이터 유입 시 쓰기를 즉시 실패시켜 다운스트림 오염을 차단하고, **Schema Evolution**(`mergeSchema = true`)은 의도된 신규 컬럼 추가 시에만 선택적으로 스키마 확장을 허용합니다(`overwriteSchema`는 극히 주의).

### OneLake File Explorer & ABFS URI
Windows 파일 탐색기에서 OneLake 워크스페이스와 Lakehouse의 `Files`/`Tables`를 로컬 드라이브처럼 드래그 앤 드롭 탐색하는 데스크톱 앱과, Spark 노트북이나 외부 도구가 OneLake 경로를 참조할 때 쓰는 `abfss://<workspace>@onelake.dfs.fabric.microsoft.com/<item>.Lakehouse/...` 표준 URI 형식입니다.

### Managed Private Endpoints (MPE)
공용 인터넷 접근이 차단된 Azure SQL, ADLS Gen2, Snowflake 등 사설 VNet 리소스에 Fabric Spark 노트북이 안전하게 접근할 수 있도록 워크스페이스 설정에서 생성하는 관리형 프라이빗 엔드포인트입니다. 대상 리소스 소유자의 Private Endpoint 승인이 완료되면 사설 네트워크 백본을 통해 암호화 통신이 이루어집니다.

### OneLake Data Hub
조직 전체에서 사용자가 접근 권한을 보유한 모든 Lakehouse, Data Warehouse, Eventhouse, Mirrored Database, Semantic Model을 한곳에 모아 보여주는 중앙 데이터 카탈로그입니다. Endorsement(`Certified`, `Promoted`) 및 도메인(Domain) 필터로 중복 ETL을 피하고 신뢰할 수 있는 자산을 즉시 재사용할 수 있습니다.

### Fabric Domains (데이터 메시 논리 격리)
테넌트 내부에서 재무, 영업, 제조, R&D 등 비즈니스 영역별로 워크스페이스들을 논리적으로 그룹화하는 거버넌스 경계입니다. Domain Admin에게 하위 도메인 설정 위임, 기본 인증/거버넌스 정책 적용, OneLake Data Hub 내 도메인별 자산 필터링 기능을 제공하여 엔터프라이즈 Data Mesh 구성을 지원합니다.

### Spark Environment & Starter Pool
워크스페이스 내 다수 PySpark 노트북이 공통으로 사용하는 Python/R 라이브러리(PyPI, Conda, `.whl`)와 Spark 런타임 속성(`vorder`, `optimizeWrite`)을 중앙 패키징하는 재사용 아이템이 **Environment**이며, 5~10초 내 즉시 기동되도록 Microsoft가 사전 예열해 둔 기본 클러스터 풀이 **Starter Pool**입니다.

---

## Domain 2: 데이터 변환 · 전처리 (25 Terms)

### Power Query & M Language
Power BI Desktop과 Fabric Dataflow Gen2에서 데이터 추출 및 단계별 변환을 담당하는 엔진과 함수형 지연 평가(Lazy Evaluation) 언어입니다. `let ... in` 블록 구조로 각 단계(Applied Steps)를 정의하며, `in` 결과식에 참조되지 않는 단계는 실행되지 않고 UI 클릭 작업이 M 코드로 자동 생성됩니다.

### Query Folding
Power Query에서 정의한 필터, 조인, 그룹화, 컬럼 선택 단계들을 로컬 Mashup 엔진 메모리에서 처리하지 않고 원본 데이터 소스(SQL Server, Fabric Warehouse 등)가 실행할 수 있는 단일 네이티브 SQL 쿼리로 번역해 푸시다운(Pushdown) 실행하는 핵심 성능 최적화 메커니즘입니다. Incremental Refresh 성능의 필수 전제 조건입니다.

### View Native Query & Step Folding Indicators
Query Folding이 어느 단계까지 유지되는지 확인하는 검증 도구입니다. Power BI Desktop에서는 Applied Steps 우클릭 후 `View Native Query` 메뉴가 활성화되고 SQL이 보이면 폴딩 성공이며, Fabric Dataflow Gen2에서는 단계 우측의 녹색/회색 Step Folding Indicator 아이콘으로 즉시 판별합니다.

### Folding Breakers (폴딩 파괴 연산)
Query Folding을 중단시켜 이후 모든 단계가 로컬 Mashup 메모리에서 실행되게 만드는 연산들입니다. 대표적으로 `Add Index Column`, `Table.Buffer()`, 비표준 커스텀 M 함수, 서로 다른 Privacy Level 소스 직접 병합, `EnableFolding=true` 없는 `Value.NativeQuery` 등이 있으며, 폴딩 가능한 `Filter`/`Remove Columns`를 앞단에 두고 파괴 연산은 반드시 맨 마지막 단계에 배치해야 합니다.

### Value.NativeQuery (`EnableFolding=true`)
Power Query에서 SQL 소스에 직접 작성한 SQL 쿼리를 실행하는 M 함수입니다. 기본적으로 네이티브 SQL을 직접 입력하면 후속 Power Query 단계(예: Incremental Refresh `RangeStart` 필터)의 폴딩이 끊어지지만, 4번째 옵션 인수로 `[EnableFolding = true]`를 명시하면 후속 단계도 원본 DB로 계속 폴딩되게 유지할 수 있습니다.

### Dynamic M Query Parameters
DirectQuery 모드 보고서에서 사용자가 슬라이서를 선택할 때 그 값을 Power Query M 매개변수(`WHERE` 절, 저장 프로시저 인수, KQL 함수 파라미터)로 실시간 바인딩해 원본 쿼리를 동적으로 재실행하는 기능입니다. Model View의 `Bind to parameter`로 설정하며 데이터가 이미 적재된 Import 모드에서는 사용할 수 없습니다.

### Merge Queries (6 Join Kinds)
두 테이블을 공통 키로 수평 조인하는 Power Query 연산입니다. Left Outer, Right Outer, Full Outer, Inner 외에 데이터 품질 감사에 쓰이는 **Left Anti**(좌측에만 존재하는 고아 키 탐지) 및 **Right Anti**(우측에만 존재하는 미판매·미매칭 레코드 탐지) 총 6종을 제공합니다. 우측 테이블 조인 키에 중복이 있으면 행 폭발(Row Explosion)로 합계가 뻥튀기되므로 사전에 중복 제거가 필수입니다.

### Append Queries
동일한 스키마(컬럼명·구조)를 가진 여러 테이블(예: 월별 매출 파일)을 위아래로 수직 통합하는 연산입니다. SQL `UNION ALL`과 동일하여 **중복 행을 자동 제거하지 않으며**, 컬럼 이름의 대소문자까지 정확히 일치해야 같은 열로 병합되고 이름이 다르면 `null`이 채워진 새 컬럼이 생성됩니다.

### Unpivot Columns vs Unpivot Other Columns
월별(`Jan`~`Dec`)처럼 가로로 펼쳐진(Wide) 크로스탭 열을 Star Schema 분석에 적합한 세로 행(`Attribute`, `Value`)으로 정규화하는 변환입니다. 고정 식별자 열만 선택하고 **Unpivot Other Columns**를 쓰면 향후 신규 월/연도 컬럼(`2027-01`)이 추가되어도 쿼리가 깨지지 않고 자동으로 행으로 편입됩니다.

### Using Locale (데이터 타입 로케일 변환)
`25/12/2026` (DD/MM/YYYY) 또는 `1.234,56`처럼 지역 문화권이 다른 날짜·숫자 텍스트를 변환할 때 기본 OS 로케일로 강제 변환해 `Error`가 나는 것을 막기 위해 `Change Type → Using Locale...`으로 원본 데이터의 문화권(예: English UK)을 명시적으로 지정하는 기능입니다.

### Fixed Decimal Number (Currency)
Power BI 및 Power Query에서 소수점 이하 4자리까지 고정 정밀도를 보장하는 통화(Currency) 데이터 타입입니다. 일반 `Decimal Number`(부동소수점)와 달리 이진 반올림 오차가 누적되지 않아 회계·재무 금액 계산 및 VertiPaq 저장의 표준 데이터 타입으로 사용됩니다.

### Data Profiling (Quality · Distribution · Profile)
Power Query `View` 탭에서 데이터 상태를 점검하는 3종 품질 진단 기능입니다. Column Quality는 Valid/Error/Empty 비율을, Column Distribution은 Distinct(고유값 수)와 Unique(단 1번만 등장한 값 수)를, Column Profile은 최소·최대·평균·표준편차 통계량과 분포 히스토그램을 보여줍니다.

### Distinct vs Unique (Column Distribution)
데이터 프로파일링에서 Primary Key 후보의 유일성을 판별할 때 구분하는 핵심 지표입니다. 예를 들어 `[A, A, B, C]`에서 **Distinct = 3**(`A, B, C`), **Unique = 2**(`B, C`)입니다. `Distinct == Total Rows`이고 `Unique == Total Rows`일 때만 중복이 전혀 없는 완전한 1측 기본 키입니다.

### Entire Data Set Profiling Toggle
Power Query Data Profiling의 기본 검사 범위가 **상위 1,000행(Top 1,000 rows)**으로 제한되어 있는 시험 함정을 해결하는 설정입니다. 편집기 좌측 하단 상태 표시줄을 클릭해 `Column profiling based on entire data set`으로 전환해야 1,001번째 행 이후의 중복 키나 NULL을 놓치지 않습니다.

### Query Diagnostics
Power BI Desktop에서 `Tools → Start Diagnostics` / `Diagnose Step`을 실행해 각 Applied Step의 원본 데이터 소스 쿼리 시간, 로컬 Mashup 평가 시간, 중복 SQL 요청 횟수를 상세 테이블로 로깅해 병목 단계와 불필요한 다중 재호출을 정밀 진단하는 도구입니다.

### Dataflow Gen2 Fast Copy & Enable Staging
Query Folding이 지원되지 않는 대용량 파일/API 소스나 수백만 행 변환 시, Dataflow Gen2가 데이터를 내부 고속 스테이징 Lakehouse로 먼저 벌크 복사한 뒤 Fabric 컴퓨팅 엔진으로 조인·변환·Destination 적재를 병렬 가속하는 기능입니다. 단, 이미 단일 SQL 소스에서 완벽히 폴딩되는 소량 쿼리에는 불필요한 스테이징을 끄는 것이 유리합니다.

### Incremental Refresh (`RangeStart` & `RangeEnd`)
대용량 Import 테이블 전체를 매번 재적재하지 않고 날짜 파티션 단위로 증분만 갱신하는 기능입니다. Power Query에 대소문자까지 정확히 일치하는 `Date/Time` 파라미터 `RangeStart`, `RangeEnd`를 만들고 반드시 **`>= RangeStart and < RangeEnd`** 조건(한쪽만 등호 포함)으로 필터링해야 파티션 경계 중복·누락을 막습니다.

### Hybrid Table & Detect Data Changes
Incremental Refresh의 고급 최적화 기능(F-SKU/Premium 및 XMLA Endpoint 지원)입니다. **Detect Data Changes**는 수정일시(`LastUpdated`) 최대값이 변한 증분 파티션만 선별 재적재하며, **Hybrid Table**은 과거 파티션은 Import로 유지하고 당일 최신 파티션만 DirectQuery로 붙여 실시간성과 인메모리 속도를 결합합니다.

### Privacy Levels & `Formula.Firewall`
외부 소스 결합 시 `Private`(기밀 DB) 데이터가 Query Folding 과정 중 `Public`(공개 웹 API) 쿼리 파라미터로 유출되는 것을 막기 위한 3단계 격리 정책(`Private`, `Organizational`, `Public`)입니다. 다른 등급 소스를 직접 병합할 때 `Formula.Firewall` 오류가 발생하면 보안 옵션을 무조건 끄기보다 독립 스테이징 쿼리로 분리 로드 후 결합해야 합니다.

### Spark High Concurrency Mode
Fabric 워크스페이스에서 여러 Spark 노트북이 매번 클러스터 기동(1~2분)을 기다리지 않고 **단일 Spark 세션을 공유**해 실행하는 최적화 모드입니다. 동일 워크스페이스, 동일 실행 사용자, 동일 기본 Lakehouse 및 Spark Environment 설정이 일치할 때 세션 공유가 활성화됩니다.

### NotebookUtils (`mssparkutils`) & Parameter Cell
Fabric Spark 노트북에서 Data Pipeline 파라미터를 주입받기 위해 첫 셀에 설정하는 `Toggle parameter cell`과, 파일 시스템 제어(`notebookutils.fs`) 및 하위 노트북 병렬 DAG 실행(`notebookutils.notebook.runMultiple`)을 담당하는 내장 유틸리티 라이브러리입니다.

### Warehouse CTAS (`CREATE TABLE AS SELECT`)
Fabric Data Warehouse의 분산 MPP 엔진에서 행 단위 루프(`CURSOR`, `WHILE`) 대신 집합 기반(Set-Based)으로 대용량 Silver/Gold 테이블을 고속 생성·재구축하는 표준 T-SQL ELT 패턴입니다.

### `NONCLUSTERED NOT ENFORCED` Constraints
Fabric Data Warehouse에서 `PRIMARY KEY`와 `FOREIGN KEY`를 선언할 때 필수적으로 붙여야 하는 T-SQL 구문입니다. 물리적 무결성 강제 검사(Enforced) 쓰기 오버헤드를 없애고 쿼리 옵티마이저 및 시맨틱 모델 관계 자동 감지 메타데이터로만 활용됩니다(Triggers/Indexed Views는 미지원).

### Surrogate Key (대체 키)
원본 운영 시스템의 자연 키(Natural Key, 예: 문자열 `CustomerID` 또는 다중 시스템 중복 키)와 분리하여 데이터 웨어하우스 차원 테이블에 부여하는 인조 정수형 기본 키(예: `CustomerSK`)입니다. VertiPaq Value Encoding 압축 효율과 SCD Type 2 이력 버전 관리에 필수적입니다.

### SCD Type 1 vs SCD Type 2
차원 속성 변경 이력을 처리하는 대표 기법입니다. **SCD Type 1**은 기존 행을 새 값으로 덮어써서 현재 상태만 유지(이력 없음)하고, **SCD Type 2**는 기존 행을 만료(`ValidTo`, `IsCurrent=0`)시키고 새 버전 행을 삽입해 거래 발생 시점(`OrderDate >= ValidFrom AND OrderDate < ValidTo`) 기준 과거 분석을 왜곡 없이 보존합니다.

### Window Deduplication (`row_number()`)
PySpark나 T-SQL에서 동일 비즈니스 키(`OrderID`)의 중복 레코드가 유입되었을 때 무작위로 행을 버리는 `dropDuplicates()` 대신 `Window.partitionBy("OrderID").orderBy(col("UpdatedAt").desc())`와 `row_number() == 1`을 결합해 가장 최신 수정 레코드만 결정론적으로 남기는 정제 표준 패턴입니다.

### Dynamic Data Masking (DDM) & SQL CLS
Fabric Data Warehouse 및 Lakehouse SQL Endpoint에서 T-SQL로 비인가 사용자의 민감 열 조회를 제어하는 기능입니다. **DDM**은 이메일·카드번호를 `aXXX@XXXX.com` 형태로 마스킹해 반환하며, **CLS(Column-Level Security)**는 `DENY SELECT ON Table(Salary)`로 특정 열 조회 자체를 거부합니다(단, `ReadAll` Spark 직접 접근과는 별개 계층임에 주의).

### Pivot Column & Don't Aggregate
Power Query에서 세로 행(Key-Value 형태: `Attribute = "Color"`, `"Size"`)을 가로 컬럼으로 펼치는 변환입니다. 수치 합산이 아니라 텍스트 속성 값을 그대로 셀에 배치해야 할 때는 고급 옵션에서 `Aggregate Value Function`을 기본값(`Count`)이 아닌 **`Don't Aggregate`**로 설정해야 오류가 나지 않습니다.

### Watermark Table (증분 수집 제어)
대용량 원천 테이블을 매일 Full Load하지 않고 마지막으로 성공 수집한 `LastModifiedDate` 또는 `MaxID` 값을 Lakehouse/Warehouse의 별도 제어 테이블에 기록해 두었다가 다음 파이프라인 실행 시 `WHERE ModifiedAt > @Watermark`로 변경분만 추출하는 메타데이터 주도 증분 패턴입니다.

---

## Domain 3: 시맨틱 모델링 · DAX 최적화 (25 Terms)

### Semantic Model (구 Dataset)
Power BI 보고서와 Excel 분석(Analyze in Excel)의 단일 진실 공급원 역할을 하는 메타데이터·데이터 모델 계층입니다. 테이블, 관계, DAX 측정값, 계산 그룹, 동적 서식, RLS/OLS 보안 규칙을 중앙 집중 캡슐화하여 다수 보고서에서 재사용(Golden Dataset)합니다.

### Star Schema (별형 스키마)
집계할 수치와 외래 키만 담긴 좁고 긴 **Fact 테이블**을 중심에 두고, 필터·그룹화 속성이 담긴 넓고 짧은 **Dimension 테이블**들을 `1:N 단방향` 관계로 방사형 연결하는 BI 데이터 모델링의 황금 표준입니다. VertiPaq 압축률, 필터 전파 단순성, DAX 성능을 극대화합니다.

### Snowflake Denormalization (눈송이 스키마 평탄화)
`Product → Subcategory → Category`처럼 정규화되어 다단계로 쪼개진 차원 테이블 체인을 Power Query 또는 Gold ETL 단계에서 하나의 `DimProduct` 테이블로 병합·평탄화하는 작업입니다. 조인 깊이와 관계 수를 줄여 VertiPaq 성능과 Field Pane 사용성을 높입니다.

### Bi-Directional Cross-Filtering (양방향 교차 필터)
관계의 필터 방향을 `Both`로 설정해 `Fact`에서 `Dimension` 쪽으로도 필터가 역전파되게 하는 옵션입니다. 다중 팩트 테이블 모델에서 모호성(Ambiguity) 오류와 심각한 쿼리 지연을 초래하므로 원칙적으로 피하고 `Single` + `CROSSFILTER(..., Both)` DAX 또는 비주얼 레벨 필터(`[Sales] is not blank`)를 사용합니다.

### Bridge Table (가교 테이블) & M:N 해소
계좌-고객 다대다(M:N) 관계처럼 직접 연결 시 모호성과 중복 합계 문제가 발생하는 두 테이블 사이에 고유 키 조합만 담은 중간 테이블을 두어 `Dim1(1) → (*)Bridge(*) ← (1)Dim2` 구조의 표준 `1:N` 관계로 분해하는 설계 패턴입니다.

### Role-Playing Dimension & `USERELATIONSHIP`
하나의 차원 테이블(예: `DimDate`)이 Fact 테이블에서 주문일(`OrderDate`)과 배송일(`ShipDate`) 등 여러 역할로 참조되는 구조입니다. 두 테이블 간 Active(실선) 관계는 오직 하나만 가능하므로 나머지는 Inactive(점선)로 두고 측정값 내에서 `CALCULATE(..., USERELATIONSHIP(...))`로 동적 활성화합니다.

### Mark as Date Table & Auto Date/Time
`TOTALYTD`, `SAMEPERIODLASTYEAR` 등 DAX Time Intelligence가 정확히 작동하도록 1년 365일 연속된 날짜가 빠짐없이 포함된 전용 `DimDate`를 공식 날짜 테이블로 지정하는 설정입니다. 반대로 날짜 컬럼마다 숨겨진 로컬 테이블(`LocalDateTable`)을 자동 생성해 RAM을 낭비하는 `Auto Date/Time` 옵션은 엔터프라이즈 모델에서 반드시 비활성화합니다.

### Import Storage Mode
원본 데이터를 VertiPaq 인메모리 컬럼 스토리지로 압축 복제해 밀리초 단위의 최고 속도와 100% DAX 호환성을 제공하는 모드입니다. 예약 새로 고침 주기에 따른 데이터 지연과 용량(SKU) 메모리 한도가 제약 사항입니다.

### DirectQuery Storage Mode
데이터를 메모리에 복제하지 않고 보고서 상호작용 시마다 원본 DB로 실시간 SQL 쿼리를 전송하는 모드입니다. 초 단위 실시간성이나 메모리 한도를 초과하는 초거대 데이터에 사용하지만, 원본 DB 동시성·인덱스 성능 의존도와 일부 DAX 제한 및 100만 행 반환 한도가 있습니다.

### Direct Lake Storage Mode
Microsoft Fabric 전용 스토리지 모드로, Lakehouse/Warehouse의 OneLake Delta Parquet(V-Order) 컬럼을 예약 새로 고침 ETL 복사 없이 직접 VertiPaq 메모리로 온디맨드 로드해 Import급 DAX 속도와 준실시간 최신성을 동시에 제공하는 엔터프라이즈 표준 모드입니다.

### Direct Lake Framing & Fallback (`DirectLakeBehavior`)
Delta 테이블 커밋 후 Parquet 파일 포인터 메타데이터만 1초 내외로 교체해 최신 데이터를 반영하는 것이 **Framing**입니다. 반면 T-SQL View를 참조하거나 F-SKU Guardrail(Parquet 파일 수, Row Group 수, 총 행 수, 모델 최대 메모리)을 초과하면 `Automatic` 모드에서 느린 DirectQuery로 **Fallback**되며, `DirectLakeOnly` 설정으로 강제 진단할 수 있습니다.

### Composite Model & Dual Storage Mode
하나의 시맨틱 모델에 Import(예: 요약 집계 테이블)와 DirectQuery(예: 수십억 행 상세 Fact 테이블)를 혼용하는 구조입니다. 이때 양쪽 팩트 테이블이 공유하는 차원 테이블(`DimDate`, `DimProduct`)은 **`Dual`** 모드로 설정해야 Import·DQ 어느 쪽과 조인할 때도 최적 경로로 동작합니다.

### User-Defined Aggregations (`Manage Aggregations`)
수십억 행의 DirectQuery Fact 테이블 위에 월/카테고리 수준의 요약 Import 테이블을 얹고 컬럼 매핑(`Manage Aggregations`)을 설정하면, 사용자가 상위 요약 차트를 볼 때 Power BI가 자동으로 초고속 Import 집계 테이블로 쿼리를 라우팅해 가속하는 기법입니다.

### Filter Context (필터 컨텍스트)
보고서의 슬라이서, 행/열 축, 필터 창, 그리고 `CALCULATE`에 의해 형성되어 DAX 집계 함수가 평가될 때 실제로 필터링되는 테이블 행들의 집합입니다. 관계를 따라 `1 → *` 단방향으로 전파되며 DAX에서 가장 기본이 되는 평가 컨텍스트입니다.

### Row Context (행 컨텍스트)
테이블의 현재 행(Current Row) 한 줄을 순회하며 컬럼 값을 직접 참조할 수 있는 평가 환경으로, 계산 열(Calculated Column)과 반복자 함수(`SUMX`, `AVERAGEX`, `FILTER`, `RANKX`) 내부에서만 생성됩니다. 행 컨텍스트 자체는 다른 테이블로 필터를 전파하지 않으므로 집계 시 Context Transition 이해가 필수입니다.

### Context Transition (컨텍스트 전환)
Row Context 내부에서 명시적 `CALCULATE(...)`를 호출하거나 다른 **Measure(`[Total Sales]`)를 참조(암묵적 `CALCULATE`)**할 때, 현재 행의 모든 컬럼 값을 동등한 Filter Context로 변환하여 관계를 따라 전파시키는 핵심 DAX 메커니즘입니다. `SUMX` 안에서 `SUM()`만 직접 써서 전체 합계가 반복되는 버그의 원인이 바로 이 메커니즘입니다.

### `CALCULATE` & Filter Modifiers (`REMOVEFILTERS`, `KEEPFILTERS`, `ALLEXCEPT`)
Filter Context를 수정·재정의할 수 있는 유일한 DAX 함수입니다. `REMOVEFILTERS`/`ALL`은 기존 필터를 제거하고, `ALLEXCEPT`는 지정한 컬럼 필터만 남기며, `KEEPFILTERS`는 새 필터 조건이 기존 슬라이서 필터를 덮어쓰지 않고 교집합(AND)으로 좁히도록 강제합니다. 전체 Fact 테이블을 `FILTER(Fact, ...)`로 넘기는 안티패턴은 피해야 합니다.

### Virtual Relationships (`TREATAS`) & `SELECTEDVALUE`
`TREATAS(VALUES(Dim[Key]), UnrelatedFact[Key])`는 물리적 관계가 없는 테이블 간에 DAX로 가상 필터를 전파해 다중 세분성 예산 비교 등에 쓰이며, `SELECTEDVALUE(Col, Alt)`는 현재 컨텍스트에서 고유 값이 1개일 때만 그 값을 안전하게 반환하는 모던 패턴입니다.

### DAX Time Intelligence (`TOTALYTD`, `SAMEPERIODLASTYEAR`, `DATESINPERIOD`)
연속 날짜 테이블(`DimDate`)을 기반으로 연누계(YTD), 전년 동기 비교(YoY), 이동 합계(Rolling 12M)를 계산하는 시계열 함수군입니다. 회계연도가 12월 31일이 아닌 경우 `TOTALYTD(..., "06/30")`처럼 마감일 인수를 명시해야 합니다.

### `VAR / RETURN` & `DIVIDE`
복잡한 DAX 식에서 중간 계산 결과를 `VAR` 변수에 선언 시점 컨텍스트에서 한 번만 평가·저장해 `RETURN`에서 재사용함으로써 중복 연산을 없애고 속도와 가독성을 높이는 패턴입니다. 나눗셈 시 `/` 대신 `DIVIDE(분자, 분모, 0)`를 쓰면 0으로 나눌 때 `Infinity` 오류를 안전하게 방지합니다.

### Calculation Groups (`SELECTEDMEASURE()`) & Precedence
수십 개의 측정값마다 YTD, PY, YoY, MoM 버전을 수작업으로 복제하는 측정값 폭발을 막기 위해 `SELECTEDMEASURE()` 플레이스홀더로 로직을 캡슐화하는 기능입니다. 다중 계산 그룹 적용 시 높은 **`Precedence`** 숫자가 바깥쪽에서 먼저 평가됩니다.

### Visual Calculations (`RUNNINGSUM`, `MOVINGAVERAGE`)
모델 전체에 Measure를 추가하지 않고 특정 비주얼(차트/행렬) 화면의 데이터 매트릭스 위에서 직접 누적 합계나 이동 평균을 한 줄로 계산하는 기능입니다. 작성은 매우 쉽지만 해당 비주얼 로컬에만 저장되어 다른 페이지 비주얼이나 Excel에서 재사용할 수 없습니다.

### VertiPaq Encoding (Value · Dictionary · RLE)
Power BI 인메모리 엔진이 컬럼 데이터를 압축하는 3가지 기법입니다. 정수 연산에 최적인 **Value Encoding**, 고유 값 목록을 매핑하는 **Dictionary Encoding**(카디널리티가 클수록 메모리 폭증), 연속 반복 값을 압축하는 **RLE(Run-Length Encoding)**로 구성됩니다. DateTime을 Date와 Time으로 분리하면 카디널리티가 극적으로 줄어듭니다.

### Performance Analyzer & DAX Studio (SE vs FE · `CallbackDataID`)
**Performance Analyzer**는 비주얼 로딩을 `DAX query`, `Visual display`, `Other`(비주얼 수 과다 대기열)로 분해하며, **DAX Studio**의 Server Timings는 쿼리를 멀티스레드 **Storage Engine(SE)**과 단일 스레드 **Formula Engine(FE)**으로 분석해 `CallbackDataID` 병목과 캐시 미스 여부를 진단합니다.

### TMDL · Semantic Link (SemPy) · Best Practice Analyzer (BPA)
거대한 JSON(`model.bim`) 대신 시맨틱 모델 메타데이터를 가독성 높은 YAML 유사 텍스트로 분리한 **TMDL**, Python/Spark 노트북에서 시맨틱 모델 Measure와 BPA 규칙을 프로그래밍 방식으로 평가·감사하는 **Semantic Link(`sempy.fabric`)**, 그리고 모델 결함을 자동 점검하는 **BPA** 체계를 뜻합니다.

### XMLA Read/Write Endpoint
Fabric F-SKU 또는 Power BI Premium 용량에서 시맨틱 모델에 대한 개방형 Analysis Services 프로토콜 접근을 열어주는 엔드포인트입니다. `Read Write` 모드를 켜면 SSMS, Tabular Editor, DAX Studio가 모델에 직접 붙어 개별 파티션 증분 새로 고침, Calculation Groups, OLS, TMSL 배포를 수행할 수 있습니다.

### DirectQuery for Power BI Semantic Models (Chained Models)
중앙 팀이 게시한 Golden `Import` 시맨틱 모델에 Live Connection으로 연결한 상태에서, 부서 분석가가 자신만의 로컬 Excel/CSV 예산 테이블을 추가 결합하고 싶을 때 기존 원격 시맨틱 모델 연결을 **DirectQuery (Local Model)**로 전환해 확장하는 복합 모델 패턴입니다.

### Implicit vs Explicit Measures
보고서 비주얼 캔버스에 숫자 컬럼(`FactSales[Amount]`)을 그냥 끌어다 놓아 Power BI가 자동 합계(`Sum of Amount`)를 만드는 것이 **Implicit Measure**이고, 개발자가 `Total Sales = SUM(FactSales[Amount])`처럼 DAX로 명시 정의한 것이 **Explicit Measure**입니다. Analyze in Excel 및 Calculation Groups는 오직 **Explicit Measure**만 정상 지원합니다.

### Cardinality Reduction (DateTime Split)
VertiPaq 엔진의 Dictionary 메모리 점유율을 극적으로 줄이기 위한 핵심 모델링 최적화 기법입니다. 고유 값이 수천만 개에 달하는 `DateTime` 타임스탬프 컬럼을 **`Date` 컬럼(연 365개 고유값)과 `Time` 컬럼(분 단위 1,440개 고유값) 두 개로 분리**하고 미사용 UUID/감사 열을 제거해 모델 RAM 크기를 50~80% 절감합니다.

---

## Domain 4: 시각화 · 거버넌스 · ALM (25 Terms)

### Drill-through (드릴스루)
요약 보고서 페이지의 특정 데이터 포인트(예: 특정 지점 또는 제품)를 우클릭해 해당 필터 컨텍스트(`Keep all filters` 옵션 제어 가능)를 그대로 물고 상세 내역 전용 페이지로 이동해 원천 레코드를 탐색하는 UX 패턴입니다. 대상 페이지의 Drill-through 필터 웰에 키 컬럼을 등록해 구성합니다.

### Report Page Tooltip
별도 작은 캔버스 페이지(`Allow use as tooltip = ON`)를 만들어 두고 사용자가 기본 차트의 막대나 데이터 포인트 위에 마우스를 올릴 때(Hover) 미니 보조 차트나 상세 수치가 즉석 팝업되도록 구성하는 시각화 기법입니다. 한 화면에 과도한 정보를 채우지 않고 맥락 정보를 제공합니다.

### Bookmarks & Selection Pane
특정 필터 상태, 정렬, 페이지 뷰 및 Selection Pane의 비주얼 표시/숨김 상태를 저장해 버튼 액션에 연결하는 기능입니다. 레이어 전환용 북마크를 만들 때는 사용자의 기존 슬라이서 선택이 초기화되지 않도록 북마크 옵션에서 **`Data` 체크를 해제**하고 `Display` + `Selected visuals`만 저장하는 것이 정석입니다.

### Field Parameters & What-If Numeric Parameters
**Field Parameters**는 사용자가 슬라이서로 차트의 측정값(매출 vs 이익)이나 분석 차원 축(지역 vs 제품)을 동적 교체하게 해 다중 차트+북마크 겹치기를 대체합니다. **Numeric Range Parameter(What-If)**는 `GENERATESERIES` 기반의 시뮬레이션 슬라이서를 제공합니다.

### Dynamic Format Strings for Measures
DAX `FORMAT()` 함수처럼 숫자를 문자열로 바꿔 차트 집계를 망가뜨리지 않고도, 조건(통화 선택, K/M 단위 등)에 따라 숫자 데이터 타입을 유지한 채 표시 서식 문자열(`$#,##0`, `0.0%`)만 동적으로 변경하는 측정값 기능입니다.

### Edit Interactions & Sync Slicers
**Edit Interactions**는 한 차트를 클릭했을 때 다른 비주얼이 Filter(거름), Highlight(강조), None(반응 안 함) 중 어떻게 반응할지 제어하며, **Sync Slicers**는 한 페이지의 슬라이서 선택 상태를 다른 여러 페이지의 슬라이서/필터와 동기화(보임 여부와 동기화 여부 분리 제어)합니다.

### AI Visuals (Key Influencers · Decomposition Tree · Q&A Synonyms)
**Key Influencers**는 특정 KPI 변화의 통계적 기여 요인을 자동 랭킹하며, **Decomposition Tree**는 다차원 계층을 자유 순서로 드릴다운 분해합니다. **Q&A Visual**의 자연어 정확도를 높이려면 모델 뷰에서 컬럼·측정값에 **Synonyms(동의어)**를 등록하고 기술 ID 열을 숨겨야 합니다.

### Paginated Reports (`.rdl`)
Power BI Report Builder로 제작하며, 수만 행에 달하는 재무 원장·송장·거래 명세서를 스크롤 잘림 없이 **완벽하게 페이지 분할된 PDF/Excel/인쇄물**로 내보내기 위해 사용하는 픽셀 퍼펙트 정형 보고서 포맷입니다. 일반 `.pbix` 테이블 비주얼의 PDF 인쇄 잘림 한계를 해결합니다.

### Power BI Service Dashboard & Data Alerts
여러 보고서에서 핀(Pin)한 핵심 타일(Tile)들을 단일 캔버스에 모아 모니터링하는 Power BI Service 전용 화면입니다. 슬라이서 교차 필터는 없지만 카드/KPI/게이지 타일에 **Data Alerts(임계치 초과 시 이메일/Teams/Power Automate 알림)**를 설정할 수 있습니다.

### Accessibility (Tab Order · Alt Text · Colorblind-Safe Theme)
시각·운동 장애 사용자도 보고서를 완벽히 탐색할 수 있도록 Selection Pane에서 논리적 **Tab Order**를 지정하고, 모든 비주얼에 스크린 리더용 **Alt Text**를 작성하며, 빨강/초록 구분 대신 고대비 색상과 아이콘·레이블을 Custom Theme JSON으로 표준화하는 설계 원칙입니다.

### Workspace Roles (`Admin` · `Member` · `Contributor` · `Viewer`)
워크스페이스 접근 권한 4단계입니다. **RLS(행 수준 보안)는 오직 `Viewer` 역할(및 App 수신자)에게만 적용**되며, `Admin`, `Member`, `Contributor`는 편집 권한을 가진 작성자 등급이므로 RLS를 우회해 모든 행을 조회한다는 점이 최고 빈출 시험 함정입니다.

### Static vs Dynamic Row-Level Security (RLS)
데이터 모델 테이블의 행을 사용자별로 필터링하는 보안 기법입니다. Static은 부서별 고정 역할을 여럿 만들고, Dynamic은 보안 매핑 테이블과 **`USERPRINCIPALNAME()`** 함수를 결합해 단 하나의 역할만으로 로그인 사용자별 행을 동적 필터링합니다. Desktop `View as` 검증 후 Service Security에 사용자/그룹을 추가해야 작동합니다.

### Object-Level Security (OLS)
행 단위를 필터링하는 RLS와 달리, 민감한 **테이블 전체 또는 특정 컬럼(예: 원가, 연봉, SSN)의 존재와 메타데이터 자체를** 특정 역할 사용자에게 완전히 숨겨 접근을 차단하는 Tabular 모델 보안 기능입니다. 숨겨진 컬럼을 직접 참조하는 비주얼에는 오류가 발생하므로 대상자별 별도 보고서 분리가 필요합니다.

### Build Permission & Power BI Apps (Audiences)
**Build Permission**은 분석가가 승인된 시맨틱 모델에 연결해 Excel 피벗(Analyze in Excel)이나 새 보고서를 작성할 수 있게 허용하는 재사용 권한입니다. **Power BI App**은 워크스페이스 내부 개발 자산을 숨기고 승인된 보고서만 패키징하며, 단일 App 내 최대 25개 **Audience** 그룹별로 노출 콘텐츠를 차등 배포할 수 있습니다.

### Service Principal (Microsoft Entra ID App)
사람의 개인 계정(ID/비밀번호/MFA) 대신 자동화 파이프라인, Power BI/Fabric REST API 호출, Git/Deployment Pipeline CI-CD 실행 시 사용하는 비대화형 앱 인증 주체입니다. Admin Portal에서 보안 그룹 단위로 Fabric API 접근 허용이 필요합니다.

### Item Endorsement (`Promoted` vs `Certified`)
OneLake Data Hub에서 신뢰할 수 있는 데이터 자산을 식별하기 위한 2단계 인증 배지입니다. **Promoted**는 쓰기 권한이 있는 작성자가 자체 권장하는 표시이고, **Certified**는 Admin Portal에 등록된 공인 검토자(Authorized Reviewers) 그룹만 부여할 수 있는 공식 엔터프라이즈 골든 인증입니다.

### End-to-End Lineage View & Impact Analysis
데이터 소스 → Pipeline/Dataflow → Lakehouse → Semantic Model → 다수 워크스페이스 보고서로 이어지는 전체 데이터 흐름을 시각화(**Lineage View**)하고, 업스트림 스키마 변경 전 영향받는 다운스트림 보고서 수와 사용자를 사전 파악해 공지(**Impact Analysis**)하는 거버넌스 기능입니다.

### Microsoft Purview Sensitivity Labels & Downstream Inheritance
시맨틱 모델이나 Lakehouse에 `Confidential` 등의 MIP 민감도 레이블을 부여하면, 이를 기반으로 만든 다운스트림 보고서·대시보드뿐만 아니라 **내보낸 Excel, PDF, PowerPoint 파일까지 레이블과 암호화 보호가 자동 상속**되어 외부 유출을 방지합니다.

### Monitoring Hub & Activity Events Audit Log
**Monitoring Hub**는 현재 실행·실패 중인 파이프라인, Spark 노트북, 새로 고침 작업을 실시간 추적하는 통합 관제 화면이며, **Activity Events API / Purview Audit**은 누가 언제 어떤 보고서를 조회/내보내기/공유했는지 기록하는 감사 로그로 장기 규정을 위해 Lakehouse에 주기 수집 저장합니다.

### Deployment Pipelines (`Dev → Test → Prod`)
Development, Test, Production 3단계 워크스페이스를 연결해 Diff 비교(Compare), 선별 배포(Selective Deploy), 단계별 승격을 수행하는 Fabric 내장 ALM 도구입니다. 할당되는 모든 워크스페이스는 F-SKU 또는 Premium 용량에 있어야 합니다.

### Deployment Rules (Data Source & Parameter Rules)
Deployment Pipeline에서 Dev → Test → Prod로 승격할 때, 대상 단계의 시맨틱 모델이 Dev DB 대신 Prod DB를 가리키도록 데이터 소스 연결이나 Power Query 파라미터를 자동 치환하는 규칙입니다. 대상 단계에서 규칙 설정 후 재배포 및 데이터 새로 고침을 해야 반영됩니다.

### PBIP (Power BI Project · PBIR + TMDL)
압축 바이너리 `.pbix` 파일을 대체하는 텍스트 기반 프로젝트 포맷입니다. 보고서 정의는 `.Report` 폴더의 JSON(**PBIR**)으로, 시맨틱 모델은 `.SemanticModel` 폴더의 **TMDL**로 저장되어 Git Diff·PR 코드 리뷰·다중 개발자 병합(Merge)을 완벽히 지원합니다.

### Git Integration & Branch-out Workflow
Fabric 워크스페이스를 Azure DevOps 또는 GitHub 저장소 브랜치와 양방향 동기화하는 기능입니다. 여러 개발자가 충돌 없이 협업하려면 Shared Dev 워크스페이스에서 각자 개인 Feature 워크스페이스와 Git 브랜치로 **`Branch out`**해 작업한 뒤 PR로 병합합니다.

### Fabric Capacity (F-SKU) & CU (Capacity Units)
Data Factory, Spark, Warehouse, Eventhouse, Power BI 등 모든 Fabric 워크로드가 공유하는 통합 컴퓨팅 용량 풀입니다. **F64 이상** 용량에서는 일반 보고서 소비 전용 사용자(Viewer)에게 별도 Power BI Pro 라이선스 없이도(Free 라이선스로) 보고서 조회를 제공할 수 있습니다.

### Smoothing · Bursting · Throttling & Capacity Metrics App
단기 스파이크를 빌려 쓰는 **Bursting**과 CU 부하를 **Interactive 5분 / Background 24시간**으로 분산하는 **Smoothing**을 거쳐 누적 부채 초과 시 **Interactive Delay(20초) → Interactive Rejection → Background Rejection** 순으로 스로틀링이 발동합니다. **Capacity Metrics App**으로 Top Consumer를 추적하고 **Surge Protection** 및 비업무 시간 **Pause/Resume**(스토리지 과금은 유지)으로 비용을 통제합니다.

### Surge Protection
Fabric Capacity에서 특정 백그라운드 작업(예: 폭주하는 Spark 잡이나 Dataflow Gen2 새로 고침)이 가용 CU를 100% 잠식하여 사용자들의 대화형 보고서 조회(Interactive)까지 스로틀링·지연되는 현상을 막기 위해, 백그라운드 워크로드가 소비할 수 있는 최대 CU 상한을 제한하는 용량 보호 설정입니다.

### Query Reduction (Apply Button for Slicers/Filters)
DirectQuery 또는 대용량 보고서에서 사용자가 슬라이서나 필터 항목을 하나씩 클릭할 때마다 불필요한 중간 DAX/SQL 쿼리가 즉시 발송되는 것을 막기 위해 `Options → Query reduction`에서 **'Add an Apply button'**을 활성화해 모든 필터 선택 완료 후 단 1번만 일괄 쿼리 전송하도록 최적화하는 설정입니다.

### Publish to Web (익명 공개 링크 위험)
Power BI Service에서 인증이나 로그인 없이 누구나 URL이나 iframe으로 보고서를 볼 수 있는 공개 임베드 링크를 생성하는 기능입니다. RLS가 전혀 적용되지 않으며 사내 기밀 데이터가 검색 엔진이나 외부에 무방비 노출될 수 있으므로, 엔터프라이즈 Admin Portal 테넌트 설정에서는 원칙적으로 비활성화하거나 홍보 전용 제한 그룹에만 허용합니다.

### Custom Theme JSON & Mobile Layout
전사 브랜드 색상(`dataColors`), 기본 폰트, 비주얼 여백 및 색각 이상자 친화 팔레트를 단일 `.json` 파일로 표준화해 적용하는 **Custom Theme**과, Power BI 모바일 앱 세로 화면에 맞춰 핵심 KPI 카드와 추세 차트만 별도 재배치하는 **Mobile Layout** 기능입니다.


### Real-Time Hub (실시간 스트림 중앙 카탈로그)
Microsoft Fabric 내에서 조직 전체의 스트리밍 이벤트 소스(Eventstream, Azure Event Hubs, IoT Hub, Kafka, CDC, Microsoft 시스템 이벤트)를 한곳에서 검색·구독·모니터링하고 KQL Eventhouse나 Data Activator로 즉시 연결할 수 있는 중앙 스트리밍 허브입니다.

### Copy Job (Fabric Data Factory 간소화 수집)
Data Pipeline이나 별도 제어 흐름 구성 없이도 다수 테이블의 초기 전체 적재(Full Load)와 이후 변경분 증분 적재(Incremental Copy)를 마법사 UI만으로 간편하게 설정·스케줄링할 수 있는 Fabric Data Factory의 경량 수집 전용 아이템입니다.

### Autoscale Billing & Workspace Monitoring
Fabric F-SKU 또는 Power BI Premium 환경에서 순간적인 Spark/DAX 부하 급증을 처리하기 위해 Azure 구독과 연동해 일시적으로 v-core/CU를 탄력 확장하는 **Autoscale**과, 워크스페이스 내 모든 쿼리·새로 고침·실행 로그를 Eventhouse KQL DB에 자동 적재해 세부 분석할 수 있게 해주는 **Workspace Monitoring** 기능입니다.
