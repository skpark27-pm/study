# Domain 1: 데이터 처리 시스템 설계 (Designing Data Processing Systems — 22%)

> **도메인 핵심**: 비즈니스 요구사항(지연 시간, 일관성, 데이터 규모, 규제, 비용)을 분석하여 최적의 GCP 스토리지·데이터베이스·처리 엔진·네트워크 보안 경계·마이그레이션 전략을 **엔드-투-엔드로 설계**하는 능력을 평가합니다. (공식 시험 비중 **22%** / CBT **440문항**)

---

## 1. GCP 스토리지 & 데이터베이스 선택 매트릭스

시험 시나리오의 절반 이상은 "특정 워크로드 조건이 주어졌을 때 어떤 데이터 저장소를 선택해야 하는가?"를 묻습니다. 아래 결정 트리와 비교 매트릭스를 기준으로 **단 5초 만에 후보를 좁히는 훈련**이 필요합니다.

### 1.1 GCP 8대 데이터 저장소 완벽 비교

| 서비스 | 분류 / 엔진 | 규모 & 처리량 | 트랜잭션 & 일관성 | 지연 시간 | 최적 유스케이스 (Best For) | 시험 오답 함정 (Avoid When) |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **Cloud Storage (GCS)** | 비정형 객체 스토리지 | 무제한 (단일 객체 최대 5TB) | 강한 일관성 (객체 단위) | 수십~수백 ms | 데이터 레이크 원시 파일, 백업, ML 데이터셋, 정적 미디어, Apache Iceberg | 행 단위(Row-level) 빈번한 업데이트, 10ms 미만 랜덤 DB 쿼리 |
| **BigQuery** | 서버리스 열기반 OLAP DW | 페타바이트(PB)급 | 스냅샷 일관성 (대규모 배치/스트림) | 초 단위 (BI Engine 시 서브초) | 대규모 SQL 분석, BI 대시보드, 로그 집계, 데이터 웨어하우스, BQML | 고빈도 단건 OLTP `INSERT/UPDATE/DELETE`, 밀리초 키-값 조회 |
| **Cloud Bigtable** | 와이드 컬럼 NoSQL (HBase 호환) | PB급 · 초당 수백만 건 쓰기/읽기 | 단일 행 원자성 (클러스터 내 강한 일관성, 복제 시 Eventual) | **< 10 ms** | IoT 센서 시계열, 금융 틱 데이터, 광고 애드테크, 개인화 피처 서빙, 그래프 | SQL `JOIN` 필요, 다중 행 ACID 트랜잭션, 소규모(<1TB) 워크로드 |
| **Cloud Spanner** | 글로벌 분산 관계형 DB (NewSQL) | PB급 수평 샤딩 | **글로벌 외부 일관성 (TrueTime ACID)** | 수~수십 ms | 글로벌 금융 원장, 다중 리전 Active-Active 게임/결제/재고, 99.999% SLA | 단순 리전 내 소규모 웹앱(비용 과다), 분석용 대규모 풀 스캔 집계 |
| **Cloud SQL** | 완전 관리형 RDBMS (MySQL/PG/SQL Server) | 최대 64TB (수직 확장 + 읽기 복제본) | 리전 내 ACID 트랜잭션 | ms 단위 | 기존 리전 내 웹/ERP 리프트 앤 시프트, 중소규모 OLTP | 다중 리전 동시 쓰기, 페타바이트급 수평 샤딩 필요 |
| **AlloyDB for PostgreSQL** | 엔터프라이즈 PostgreSQL 호환 + 칼럼 엔진 | 최대 64TB+ (스토리지 자동 확장, 분리형) | ACID (리전 내, 빠른 장애 조치) | < ms~ms (PG 대비 4배+ 쓰기, 100배 분석) | 고성능 PostgreSQL 이관, **HTAP(트랜잭션+실시간 분석 동시 수행)** | 글로벌 Active-Active 다중 리전 쓰기(→ Spanner), MySQL/Oracle 호환 |
| **Firestore** | 서버리스 문서형 NoSQL | TB급 자동 확장 | ACID 트랜잭션 (문서/컬렉션 그룹) | ms 단위 | 모바일·웹 실시간 리스너 동기화, 오프라인 캐싱, 카탈로그/사용자 프로필 | 대규모 컬럼 집계(`SUM`/`AVG`), 복잡한 다중 테이블 조인, 초고속 시계열 |
| **Memorystore** | 관리형 인메모리 캐시 (Redis/Memcached) | 수 GB ~ 수 TB (RAM 기반) | 인메모리 (RDB/AOF 옵션) | **서브밀리초 (<1 ms)** | DB 앞단 읽기 캐시, 게임 리더보드, 세션 저장소, 속도 제한(Rate Limiting) | 영구 원장(Source of Truth) 단독 저장, 페타바이트 비용 효율 저장 |

### 1.2 스토리지 용량·처리량 사이징 기준 (Capacity Planning)

시험에서는 서비스별 노드당 처리 한계와 최소 효율 규모를 근거로 아키텍처를 비교하는 문제가 자주 나옵니다.

- **Cloud Bigtable 사이징 기준**:
  - **처리량**: SSD 노드 1대당 약 **10,000 QPS(단일 키 읽기/쓰기)** 또는 **약 220MB/s 스캔** 처리량 제공.
  - **스토리지**: SSD 노드당 최대 **5TB**(권장 활용률 70% 기준 ~3.5TB), HDD 노드당 최대 **16TB**.
  - **규모 함정**: 총 데이터가 **1TB 미만(예: 100GB)** 이거나 초당 수백 건 수준이라면 Bigtable 1~3노드 최소 비용이 비효율적이므로 **Firestore**나 **Cloud SQL**이 적합합니다.
- **Cloud Spanner 사이징 기준**:
  - **컴퓨팅 단위**: **1 Node = 1,000 Processing Units (PU)** (최소 100 PU 단위로 소형 워크로드 시작 가능!).
  - **처리량**: 리전 노드 1대당 약 **10,000+ 읽기 QPS** 또는 **2,000+ 쓰기 QPS**, 최대 스토리지 **4TB ~ 10TB/노드**(워크로드 버전에 따라 상이).
  - **고가용성**: 리전 인스턴스 **99.99%**, 멀티 리전 인스턴스 **99.999%** SLA(연간 다운타임 5분 미만) 제공.
- **Cloud SQL 한계**:
  - 스토리지 최대 **64TB**, 단일 쓰기 인스턴스(Primary)의 vCPU/RAM 수직 확장 한계(최대 96 vCPU / 624GB RAM 수준). 읽기 부하는 Read Replica로 분산 가능하나 **쓰기 수평 샤딩(Horizontal Write Sharding)**이 필요하면 애플리케이션 샤딩 대신 **Cloud Spanner**로 전환해야 합니다.

### 1.3 스토리지 선택 5단계 의사결정 플로우

1. **비정형 파일(이미지·동영상·Parquet·백업)인가?**
   → **Cloud Storage (GCS)** (오픈 레이크하우스 거버넌스/SQL 쿼리 필요 시 **BigLake** 결합)
2. **주로 대규모 집계(`SUM`, `GROUP BY`, `JOIN`), BI 리포팅, OLAP 분석인가?**
   → **BigQuery**
3. **고속 트랜잭션(OLTP) 또는 저지연 서빙인가? → SQL/ACID가 필요한가?**
   - **No (NoSQL)**: 초당 수십만~수백만 건 시계열·단일 Row Key 범위 스캔 + TB~PB 규모 → **Cloud Bigtable** / 모바일·웹 실시간 동기화·유연한 JSON 문서 → **Firestore** / 서브밀리초 휘발성 캐시 → **Memorystore**
   - **Yes (관계형 SQL + ACID)**:
     - 단일 리전·수직 확장(64TB 이하) 충분 → **Cloud SQL** (또는 고성능 PG/HTAP 필요 시 **AlloyDB**)
     - 글로벌 다중 리전 쓰기 · 수평 샤딩(PB급) · 99.999% 가용성 · TrueTime 외부 일관성 → **Cloud Spanner**

---

## 2. 스키마 설계 · 비정규화 · 멀티테넌시 전략

### 2.1 BigQuery 중첩·반복 필드 (`STRUCT` & `ARRAY`)

전통적인 RDBMS에서는 3정규형(3NF)을 따라 `orders` 테이블과 `order_items` 테이블을 분리하고 외래 키로 `JOIN`합니다. 그러나 분산 열기반 웨어하우스인 **BigQuery**에서는 두 거대 테이블을 `JOIN`할 때 막대한 네트워크 셔플(Shuffle) 비용이 발생합니다.

- **핵심 해법**: 부모와 1:N 자식 데이터를 단일 테이블의 **`ARRAY<STRUCT<...>>` (REPEATED RECORD)** 로 중첩·비정규화합니다.
- **장점**:
  1. 물리적으로 부모 행과 자식 배열이 같은 블록에 공동 배치되어 `JOIN` 셔플이 완전히 사라집니다.
  2. Capacitor 열기반 포맷 덕분에 `items.price` 컬럼만 선택해 스캔하면 나머지 중첩 필드는 읽지 않아 비용이 절감됩니다.
  3. 관계의 계층 구조를 잃지 않으면서(전통적 플랫 비정규화 시 부모 컬럼 값이 N번 중복되는 문제 회피) 고성능 집계가 가능합니다.

```sql
-- BigQuery 중첩·반복 스키마 생성 및 UNNEST 조회 패턴
CREATE TABLE `project.dataset.orders_nested` (
  order_id STRING,
  customer_id STRING,
  order_date DATE,
  shipping_address STRUCT<city STRING, postal_code STRING, country STRING>,
  items ARRAY<STRUCT<
    sku STRING,
    quantity INT64,
    unit_price NUMERIC
  >>
)
PARTITION BY order_date
CLUSTER BY customer_id;

-- 특정 도시의 주문 품목별 매출 집계 (JOIN 없이 UNNEST로 고속 처리)
SELECT
  o.order_date,
  o.shipping_address.city,
  item.sku,
  SUM(item.quantity * item.unit_price) AS revenue
FROM `project.dataset.orders_nested` AS o,
UNNEST(o.items) AS item
WHERE o.order_date >= '2026-12-01'
GROUP BY 1, 2, 3;
```

- **주의사항 (Row Size Limit)**: BigQuery 단일 행 최대 크기는 **100MB**(Storage Write API/Load 기준)입니다. 만약 한 부모(예: 수천만 번 클릭하는 봇 유저) 아래 무한정 자식이 붙는다면 배열 크기가 100MB를 초과할 수 있으므로, `session` 단위로 끊거나 대용량 N:M 관계는 분리해야 합니다.

### 2.2 스타 스키마(Star Schema) vs 완전 비정규화(OBT) vs 구체화된 뷰

| 기준 | 스타 스키마 (Star Schema) | 완전 비정규화 (OBT: One Big Table) | Materialized View (구체화된 뷰) |
| :--- | :--- | :--- | :--- |
| **구조** | 중앙 Fact 테이블 + 다수 Dimension 테이블 분리 | Fact와 Dimension 속성을 1개 플랫 테이블로 병합 | 원본 기반 사전 계산/집계 결과 자동 캐싱 |
| **장점** | 차원 속성(예: 상품명·고객등급) 변경 시 1곳만 수정, 거버넌스 우수 | 대시보드 조회 시 JOIN 0회로 극대화된 읽기 속도 | 원본 변경 시 자동 증분 갱신 + 쿼리 옵티마이저 자동 리라이트 |
| **단점** | 대규모 Fact-Dim 조인 시 슬롯 소모 (단, 소형 Dim은 브로드캐스트 조인 빠름) | 차원 속성 변경 시 과거 수억 행을 DML로 재기록해야 함 | 지원 SQL 제약(특정 Outer Join, 비결정적 함수 제한) |
| **시험 정답 기준** | 차원이 자주 바뀌거나 여러 Fact에서 공유될 때 (BigQuery는 소형 Dim 조인이 매우 빠름) | 변경 없는 불변 이벤트 로그 + 최고 읽기 성능이 최우선일 때 | 반복되는 동일한 `GROUP BY` 집계 대시보드를 가속할 때 |

### 2.3 Cloud Spanner 인터리브 테이블 (`INTERLEAVE IN PARENT`)

Cloud Spanner는 기본 키(Primary Key) 범위 단위로 데이터를 **Split**이라 불리는 청크로 쪼개 분산 서버에 배치합니다.
- `Customers(CustomerId)`와 `Orders(CustomerId, OrderId)`처럼 부모-자식 관계 테이블을 자주 함께 조인하고 같은 트랜잭션으로 읽고 쓴다면, 자식 테이블에 **`INTERLEAVE IN PARENT Customers`**를 선언합니다.
- 이렇게 하면 특정 고객의 `Customers` 행과 그 고객의 모든 `Orders` 행이 **물리적으로 동일한 서버/Split에 함께 저장(Co-location)**되어 크로스 노드 분산 조인과 네트워크 홉을 제거할 수 있습니다.
- **제약 조건**: 자식 테이블의 기본 키는 반드시 부모 테이블 기본 키 컬럼을 선두 접두사(Prefix)로 포함해야 하며, `ON DELETE CASCADE` 또는 `ON DELETE NO ACTION`을 지정합니다. 단, 1:N 계층이 아닌 N:M 관계나 자식 행이 수 GB로 비대해져 부모 Split이 쪼개지지 못하게 막는 경우는 일반 독립 테이블 + Foreign Key를 사용해야 합니다.

```sql
CREATE TABLE Customers (
  CustomerId STRING(36) NOT NULL,
  Name STRING(100),
) PRIMARY KEY (CustomerId);

CREATE TABLE Orders (
  CustomerId STRING(36) NOT NULL,
  OrderId STRING(36) NOT NULL,
  OrderDate TIMESTAMP,
) PRIMARY KEY (CustomerId, OrderId),
  INTERLEAVE IN PARENT Customers ON DELETE CASCADE;
```

### 2.4 멀티테넌시(Multi-Tenancy) 아키텍처 패턴

B2B SaaS 플랫폼을 GCP 데이터 서비스로 설계할 때 테넌트 격리 수준과 운영 확장성 사이의 균형을 맞춰야 합니다.

| 서비스 | 공유 테이블 (Pool) 방식 | 테넌트별 분리 (Silo) 방식 | 시험 권장 기준 |
| :--- | :--- | :--- | :--- |
| **BigQuery** | 단일 테이블 + `tenant_id` 클러스터링 + **Row-Level Access Policy** | 테넌트별 데이터셋(`ds_tenant_a`) 또는 프로젝트 분리 | 테넌트 수천 개 이상 → 공유 테이블 + Row Policy / 대기업 고객별 CMEK·리전 분리 필요 → 데이터셋/프로젝트 분리 |
| **Cloud Bigtable** | 단일 테이블 + Row Key 접두사 `tenant_id#...` | 테넌트별 테이블(수백 개 이하) 또는 별도 App Profile/클러스터 | Bigtable 인스턴스당 테이블 수 권장 상한(약 1,000개)이 있으므로 다수 테넌트는 `tenant_id#` 접두사 공유 설계 권장 |
| **Cloud Spanner** | 테이블 PK 선두에 `TenantId` 배치 + 인터리브 | 테넌트별 Database 분리 (인스턴스당 최대 100개 DB 제한!) | 수백 개 이상 SaaS 테넌트는 단일 DB 내 `TenantId` 공유 스키마가 필수 (100개 DB 제한 회피) |

### 2.5 스키마 진화(Schema Evolution) 전략

스트리밍 파이프라인과 레이크하우스에서는 업스트림 팀이 새 필드를 추가해도 다운스트림이 중단되지 않아야 합니다.
- **Pub/Sub Schema Registry**: 토픽에 **Apache Avro** 또는 **Protocol Buffers(Protobuf)** 스키마를 연결해 발행 시점(Ingest Time)에 잘못된 형식의 메시지를 즉시 거부(Fail-fast)합니다.
- **자기 서술형 파일 포맷**: 배치 레이크 저장 시 CSV 대신 컬럼명·타입·압축 메타데이터를 내부에 포함하는 **Parquet / ORC / Avro**를 사용합니다.
- **하위 호환성 규칙**:
  - 허용됨(비파괴적): Nullable 또는 기본값(`DEFAULT`)을 가진 새 컬럼 추가
  - 위험함(파괴적): 기존 컬럼 데이터 타입 변경(`STRING` → `INT64`), 컬럼 이름 변경, 필수(`REQUIRED`) 컬럼 추가 → 반드시 **새 버전 컬럼 추가 또는 BigQuery View/Dataform 계층 매핑**으로 무중단 흡수해야 합니다.

---

## 3. 마이그레이션 · 하이브리드 · 멀티클라우드 설계

### 3.1 대용량 데이터 전송 도구 선택 기준

온프레미스 또는 타 클라우드(AWS S3, Azure Blob)에서 GCS로 데이터를 옮길 때는 **데이터 크기 × 네트워크 대역폭 = 전송 소요 시간**을 계산해야 합니다.

| 도구 | 사용 시점 | 주요 특징 및 시험 포인트 |
| :--- | :--- | :--- |
| **`gcloud storage cp/rsync`** *(구 `gsutil`)* | 수 GB ~ 수 TB, 일회성 개발/스크립트 업로드 | CLI 기반. 병렬 멀티스레드 전송 지원. 대용량 정기 동기화에는 스케줄링/체크포인트 운영 부담 |
| **Storage Transfer Service (STS)** | **AWS S3, Azure Blob, HTTP/HTTPS, 온프렘 POSIX(에이전트)** 대용량 정기 동기화 | 완전 관리형 서버리스. 증분 동기화, 스케줄링, 체크섬 검증, 대역폭 제한, 메타데이터 보존 자동 지원 |
| **Transfer Appliance** | **100TB ~ PB급**이면서 네트워크 대역폭이 느려(예: 100Mbps 이하) 온라인 전송에 수주~수개월 걸릴 때 | Google이 암호화된 물리 장비를 배송 → 고객이 온프렘 데이터 적재 후 반송 → Google 데이터센터에서 GCS로 직접 업로드 |
| **BigQuery Data Transfer Service (DTS)** | Google Ads, YouTube, Salesforce 등 SaaS 데이터, S3/GCS 정기 적재, **타 DW(Redshift/Teradata)** 연계 | 코드 작성 없이 예약된 주기로 BigQuery 테이블에 자동 적재 |

> **네트워크 전송 시간 계산 공식**: $100\text{ TB} \approx 800\text{ Terabits}$. 1Gbps 전용선(실효 800Mbps 가정)으로 전송 시 약 $1,000,000\text{ 초} \approx 11.5\text{ 일}$ 소요됩니다. 1Gbps 이상으로 며칠 내 끝나면 **Storage Transfer Service**가 빠르고, 100Mbps 이하 저속 회선으로 수백 TB를 옮겨야 하면 **Transfer Appliance**가 정답입니다.

### 3.2 레거시 DW & 운영 DB 마이그레이션 도구 구분

1. **BigQuery Migration Service (레거시 DW → BigQuery)**
   - **Migration Assessment**: 기존 Teradata, Redshift, Snowflake, Netezza, Oracle DW의 워크로드와 스키마 복잡도를 분석해 전환 계획을 수립합니다.
   - **Batch / Interactive SQL Translator**: 수만 줄의 레거시 SQL 방언(Teradata BTEQ 등)을 BigQuery **GoogleSQL**로 자동 번역합니다.
   - **Data Validation Tool (DVT)**: 오픈소스 CLI 도구로, 이관 전후 원본 DW와 BigQuery 테이블 간 행 수·해시·집계값 정합성을 자동 검증합니다.
2. **Database Migration Service (DMS) vs Datastream**
   - **Database Migration Service (DMS)**: 온프렘/AWS RDS/자체 VM의 MySQL, PostgreSQL, Oracle, SQL Server 운영 DB를 **Cloud SQL 또는 AlloyDB로 최소 다운타임 통째 이관(Cutover)**할 때 사용합니다.
   - **Datastream**: 운영 DB의 변경 로그(CDC)를 캡처해 **BigQuery 또는 GCS로 지속 실시간 복제(분석용 동기화)**할 때 사용하는 서버리스 CDC 서비스입니다.

### 3.3 멀티클라우드 & Zero-Copy 공유 아키텍처

- **BigQuery Omni**: 데이터 주권(Data Residency) 규정이나 막대한 타 클라우드 **Egress(송출) 비용** 때문에 AWS S3 또는 Azure Blob Storage에 저장된 데이터를 GCP로 옮기지 않고 **해당 클라우드 리전 내 관리형 컴퓨팅으로 직접 BigQuery SQL을 실행**합니다. 결과 집계본만 GCP로 가져오거나 타 클라우드에 저장할 수 있습니다.
- **Analytics Hub**: 사내 여러 부서나 외부 파트너에게 BigQuery 데이터셋, 테이블, **BQML 모델**을 **물리적 복제(Copy)와 스토리지 이중 과금 없이** Zero-Copy로 게시·구독(Exchange & Listing)합니다. 데이터 클린룸(Data Clean Room) 기능으로 원본 행 노출 없이 조인 분석도 가능합니다.

---

## 4. 고가용성(HA/DR) · 네트워크 보안 경계 · 비용(FinOps) 설계

### 4.1 리전 vs 듀얼-리전 vs 멀티-리전 배치 전략

| 배치 유형 | 설명 및 특징 | 적용 서비스 예시 | 적합한 요구사항 (RTO/RPO & 규제) |
| :--- | :--- | :--- | :--- |
| **단일 리전 (Region)** | 1개 리전 내 복수 Zone(AZ)에 복제 | BigQuery Region, GCS Region, Spanner Regional | 데이터 레지던시(예: 한국 `asia-northeast3` 내 저장 필수), 최저 비용·최저 쓰기 지연 |
| **듀얼 리전 (Dual-Region)** | 동일 대륙 내 지정된 2개 리전 간 비동기/터보 복제 | GCS Dual-Region (`NAM4`, `EUR4` 또는 맞춤형) | 특정 2개 국가/도시에 국한된 재해 복구(DR) + 컴플라이언스 동시 충족 |
| **멀티 리전 (Multi-Region)** | 대륙 단위(`US`, `EU`, `nam-eur-asia1`) 다중 리전 자동 분산 | BigQuery `US`/`EU`, GCS Multi-Region, **Cloud Spanner Multi-Region** | 대륙 단위 리전 장애 시에도 무중단(RPO=0, RPO/RTO 최소화), 글로벌 사용자 읽기 로컬리티 |

> **데이터 위치 제약(Data Location Constraint)**: BigQuery는 원천 데이터셋과 동일한 리전/멀티리전에서만 쿼리 조인이 가능합니다. 예를 들어 `asia-northeast3`(서울) 데이터셋과 `US` 멀티리전 데이터셋은 단일 SQL로 직접 조인할 수 없으며, 필요 시 Cross-Region Dataset Replication이나 GCS 전송을 설계해야 합니다.

### 4.2 하이브리드 네트워크 연결 & 데이터 반출 차단 (PGA · PSC · VPC-SC)

- **온프렘 하이브리드 연결**: 대용량 온프렘 ETL/DB가 인터넷을 타지 않고 GCP로 전송하려면 **Dedicated Interconnect**(10Gbps/100Gbps 전용선) 또는 **Partner Interconnect** + **Cloud Router**를 구성하고, 내부 IP로만 Google API에 닿도록 **Private Google Access for On-Premises** 또는 **Private Service Connect (PSC)** 엔드포인트를 구성합니다.
- **Private Google Access (PGA)**: 외부 공인 IP가 없는 GCE/Dataflow/Dataproc 워커 VM이 사내 VPC 내부 IP만으로 Google API(`bigquery.googleapis.com`, `storage.googleapis.com`)에 접근하도록 허용합니다.
- **VPC Service Controls (VPC-SC)**: IAM은 "누가 무엇을 할 수 있는가(Identity-based)"를 통제하지만, 탈취된 계정 키로 회사 데이터를 외부 개인 GCP 프로젝트 버킷으로 복사해 가는 **데이터 반출(Data Exfiltration)** 은 막기 어렵습니다. **VPC-SC**는 BigQuery·GCS·Pub/Sub·Dataflow 등 프로젝트 주변에 **가상 보안 경계(Service Perimeter)**를 둘러, 승인된 경계 밖의 외부 프로젝트로 데이터가 복사되거나 경계 외부 IP에서 API가 호출되는 것을 원천 차단합니다.

### 4.3 컴퓨팅 & BigQuery 비용 아키텍처 (FinOps)

1. **서버리스 우선 & 컴퓨팅-스토리지 분리**
   - 배치 ETL을 위해 GCE 기반 Dataproc 클러스터를 24시간 띄우는 대신, 원천 데이터는 **GCS**에 두고 작업 실행 시에만 생성-삭제하는 **Ephemeral 클러스터** 또는 인프라 관리가 전혀 없는 **Dataproc Serverless / Dataflow**를 채택합니다.
   - Dataflow 배치 작업에 긴급성이 낮다면 **FlexRS (Flexible Resource Scheduling)**를 활성화해 선점형 VM과 유휴 시간대 예약 실행을 조합하여 비용을 대폭 절감할 수 있습니다.
2. **BigQuery On-Demand vs BigQuery Editions (Capacity Slots)**
   - **On-Demand**: 실행된 쿼리가 **스캔한 바이트(TiB당 과금)**만큼 지불합니다(매월 첫 1TiB 무료). 탐색적 분석·간헐적 워크로드에 적합합니다.
   - **BigQuery Editions (Standard / Enterprise / Enterprise Plus)**: 가상 CPU 단위인 **슬롯(Slot)** 시간당 요금을 지불하며, **Baseline 슬롯 + Autoscale 슬롯(1분 단위 자동 확장)**을 조합합니다. 대규모 상시 BI/ETL 환경에서 비용 예측성을 높이고 팀별 Reservation 격리를 적용할 때 유리합니다.
     - *Standard Edition*: 최대 1,600 슬롯 제한, 기본 분석용.
     - *Enterprise Edition*: 무제한 오토스케일링, Column/Row 보안, Search/Vector Index, Materialized View, BI Engine, Cross-Region Replication 지원.
     - *Enterprise Plus Edition*: CMEK, Assured Workloads, 최고 수준 SLA(99.99%) 및 거버넌스 규제 대응.

---

## 5. Domain 1 실전 시나리오 케이스 스터디

### 케이스 1: 글로벌 멀티리전 게임 아이템 거래소 원장 설계
- **요구사항**: 북미·유럽·아시아 동시 접속 플레이어가 실시간으로 아이템을 거래. 지역 간 이중 판매(Double Spending)를 막는 엄격한 트랜잭션 일관성(ACID) 필수, 연간 다운타임 5분 이하(99.999% SLA), 향후 사용자 10배 증가 시 무중단 수평 확장.
- **오답 분석**:
  - *Cloud SQL Multi-Region HA*: 쓰기 Primary가 1개 리전에만 있어 글로벌 쓰기 지연이 크고 64TB/수직 확장 한계에 부딪힘.
  - *Cloud Bigtable*: 글로벌 수평 확장은 되지만 다중 행 ACID 트랜잭션(구매자 잔액 차감 + 판매자 아이템 이전 원자성)과 SQL 조인을 지원하지 않음.
- **정답 설계**: **Cloud Spanner (Multi-Region 구성, `nam-eur-asia1` 등)** + 부모-자식(`Players` → `Inventory`) **`INTERLEAVE IN PARENT`** 적용으로 글로벌 TrueTime 외부 일관성과 99.999% SLA를 동시에 달성합니다.

### 케이스 2: 레거시 400TB 온프렘 NAS → GCP 이관 (50Mbps 회선)
- **요구사항**: 온프레미스 데이터센터에 400TB의 과거 연구 이미지와 Parquet 파일 보관 중. 사내 인터넷 회선 여유 대역폭은 50Mbps에 불과하며, 3주 이내에 GCS로 이관을 완료해야 함.
- **계산 검증**: $400\text{ TB} = 3,200,000\text{ Gigabits}$. 50Mbps(0.05Gbps)로 전송 시 $3,200,000 / 0.05 = 64,000,000\text{ 초} \approx 740\text{ 일}$(약 2년) 소요 → 온라인 전송 불가능!
- **정답 설계**: **Transfer Appliance** 여러 대를 주문해 오프라인 로컬 고속 네트워크로 데이터를 적재 후 반송하여 2~3주 내 GCS로 일괄 업로드하고, 이후 발생하는 소규모 증분만 **Storage Transfer Service(에이전트)**로 동기화합니다.

### 케이스 3: AWS S3 500TB 규제 데이터의 크로스 클라우드 분석
- **요구사항**: 유럽 연합(EU) 규정과 AWS Egress 비용 문제로 AWS S3(`eu-central-1`)에 저장된 500TB 클릭스트림 로그를 GCP로 복사하지 않고, 사내 BigQuery 마케팅 마트(`EU` 데이터셋)와 결합해 대시보드를 제공해야 함.
- **오답 분석**: *Storage Transfer Service로 매일 500TB를 GCS로 복제*하면 막대한 AWS Egress 비용과 이중 스토리지 비용이 발생함.
- **정답 설계**: **BigQuery Omni**로 AWS 리전 내 S3 데이터를 제자리(In-Place)에서 쿼리해 소형 집계 결과 테이블만 BigQuery `EU` 데이터셋으로 가져와(Cross-Cloud Transfer) 마케팅 마트와 조인합니다.


---

## 6. Domain 1 고급 아키텍처 심화 & 실전 명령어 치트시트

### 6.1 일관성 모델(Consistency) & 트랜잭션 격리 수준 비교

GCP PDE 시험에서는 단순히 서비스 이름만 묻는 것이 아니라 **일관성 모델과 분산 트랜잭션 한계**를 정확히 이해하고 있는지 검증합니다.

- **Cloud Spanner 외부 일관성 (External Consistency / Linearizability)**:
  - 트랜잭션 $T_1$이 커밋된 직후 시작된 트랜잭션 $T_2$는 전 세계 어느 리전에서 읽더라도 반드시 $T_1$의 결과를 볼 수 있습니다.
  - 이를 구현하기 위해 Google은 데이터센터마다 **TrueTime API(원자시계 + GPS 기반 정밀 시간 불확실성 범위 $\epsilon < 7\text{ms}$)**를 두고, 커밋 대기(Commit Wait)를 통해 글로벌 타임스탬프 순서를 물리적으로 보장합니다.
- **Cloud Bigtable 일관성 모델**:
  - 단일 행(Single-Row) 단위의 읽기-수정-쓰기(`CheckAndMutateRow`, `ReadModifyWriteRow`)는 원자적(Atomic)입니다.
  - 그러나 **다중 행 트랜잭션(Multi-Row Transaction)** 과 외래 키 제약은 지원하지 않습니다.
  - 단일 클러스터에서는 **강한 일관성(Strong Consistency)**을 제공하지만, 다중 클러스터 복제(Multi-Cluster Replication) 환경에서는 비동기 복제로 인해 **최종 일관성(Eventual Consistency)** 이 기본이며, Read-Your-Own-Writes가 필요할 때는 App Profile을 **Single-Cluster Routing**으로 고정해야 합니다.
- **Cloud Storage 일관성**:
  - 객체 생성, 덮어쓰기, 삭제, ACL/메타데이터 업데이트 및 버킷 내 목록 조회(`List`)까지 **전역 강한 일관성(Strong Global Consistency)** 을 보장합니다. (과거 객체 스토리지와 달리 업로드 직후 `List` 시 파일이 안 보이는 문제가 없습니다.)

### 6.2 엔터프라이즈 마이그레이션 & 네트워크 보안 CLI / 설계 체크리스트

| 점검 영역 | 핵심 질문 및 아키텍처 검증 기준 |
| :--- | :--- |
| **네트워크 경계 (VPC-SC)** | 민감 프로젝트 간 데이터 공유가 필요하면 경계(Perimeter)를 합치거나 **Ingress/Egress Policy** 및 **Access Level**(특정 IP/디바이스/서비스 계정)을 명시적으로 허용해야 합니다. |
| **데이터 위치와 조인 제약** | BigQuery는 `US` 멀티리전 데이터셋과 `asia-northeast3` 리전 데이터셋 간 직접 SQL `JOIN`을 허용하지 않습니다. 설계 초기에 분석 대상 테이블들을 **동일한 리전/멀티리전**에 배치해야 합니다. |
| **하이브리드 대역폭 산정** | 온프렘 100TB 이상 데이터 이관 시 `전송 시간 = (총 바이트 × 8) / (가용 대역폭 bps × 0.8 효율)`로 계산해 1~2주 내 불가능하면 **Transfer Appliance**를 선택합니다. |
| **레거시 DW SQL 변환** | Teradata/Redshift/Snowflake 이관 시 `bq` 스키마 복사 전에 **BigQuery Migration Assessment + Batch SQL Translator + DVT** 3단 파이프라인을 적용합니다. |

```bash
# 1) Storage Transfer Service로 AWS S3 → GCS 일일 증분 동기화 작업 생성 예시
gcloud transfer jobs create s3://source-analytics-bucket gs://gcp-lake-raw-bucket \
  --source-creds-file=aws-creds.json \
  --schedule-starts=2026-12-22T02:00:00Z \
  --schedule-repeats-every=24h \
  --delete-from=never

# 2) BigQuery Data Validation Tool (DVT)로 레거시 DW와 BigQuery 행 수·컬럼 집계 대사
data-validation validate column \
  --source-conn=my_teradata_conn \
  --target-conn=my_bq_conn \
  --tables-list=sales.orders=dw.orders \
  --sum=amount --count=order_id
```

### 6.3 고가용성(HA) vs 재해 복구(DR) 아키텍처 구분

- **Cloud SQL High Availability (HA)**: 동일 리전 내 서로 다른 2개 Zone(Primary + Standby) 간 동기식(Synchronous) 디스크 복제로 Zone 장애 시 자동 페일오버(RTO 수십 초~1분, RPO=0)를 보장합니다. 단, **리전 전체 재해**에는 대비하지 못하므로 리전 간 보호를 위해서는 **Cross-Region Read Replica**를 추가하고 비상 시 Replica를 Standalone으로 승격(Promote)해야 합니다.
- **GCS Dual-Region Turbo Replication**: 2개 특정 리전(예: `NAM4` 또는 커스텀 Dual-Region) 간 복제 RPO를 **15분 이내(99.9% 객체 대상)** 로 보장해 엄격한 금융 DR 규제를 충족합니다.


### 6.4 Domain 1 최종 시험 직전 체크리스트 (5-Second Decision Rules)

| 시험 키워드 (시나리오 단서) | 즉시 연결할 정답 서비스 / 패턴 | 절대 고르면 안 되는 오답 |
| :--- | :--- | :--- |
| **"글로벌 ACID 트랜잭션 + 수평 확장 + 99.999% SLA"** | **Cloud Spanner** (`INTERLEAVE IN PARENT` + UUIDv4/Bit-Reversed PK) | Cloud SQL, Cloud Bigtable |
| **"초당 수백만 건 IoT/시계열 쓰기 + 10ms 미만 조회"** | **Cloud Bigtable** (고카디널리티 접두사 + Reverse Timestamp) | BigQuery, Cloud SQL, Firestore |
| **"기존 PostgreSQL 이관 + HTAP 실시간 분석(칼럼 엔진)"** | **AlloyDB for PostgreSQL** | Cloud Bigtable, Memorystore |
| **"모바일/웹 실시간 리스너 + 오프라인 동기화"** | **Firestore** | Bigtable, BigQuery |
| **"서브밀리초(<1ms) 캐싱 · 리더보드 · 세션"** | **Memorystore (Redis)** | Bigtable, Spanner 단독 |
| **"100TB~PB 오프라인 이관 (저속 회선 50~100Mbps)"** | **Transfer Appliance** | `gcloud storage` 단일 전송 |
| **"AWS S3 / Azure Blob 데이터를 복사/Egress 없이 쿼리"** | **BigQuery Omni** (공유는 **Analytics Hub**) | STS 매일 전량 복제 |
| **"탈취된 계정으로 외부 버킷 복사(Exfiltration) 차단"** | **VPC Service Controls (VPC-SC)** | IAM 역할만 단독 사용 |
