# Domain 2: Design Data Storage Solutions (25%)

> **AZ-305 Domain 2**는 워크로드의 데이터 구조(정형/반정형/비정형), 트랜잭션 일관성(ACID vs BASE/5대 일관성), 액세스 패턴(OLTP/OLAP/캐시/메시징/벡터 검색), 그리고 저장 비용과 보안(RBAC/User Delegation SAS/CMK/WORM)에 따라 최적의 Azure 데이터 서비스를 매칭하는 핵심 설계 도메인입니다.

<figure class="textbook-figure">
  <img src="images/02_azure_data_bcdr_architecture.svg" alt="Azure Data Storage Tiers, Cosmos DB Consistency & BCDR Matrix" />
  <figcaption><strong>[그림 2]</strong> Azure 데이터 아키텍처 매트릭스 — Azure SQL/SQL MI/PostgreSQL, Cosmos DB 5대 일관성, Blob/ADLS Gen2 티어링 및 BCDR 통합 설계</figcaption>
</figure>

---

## 1. 관계형 데이터베이스(RDBMS) & 인메모리 캐싱 아키텍처

### 1.1 Azure SQL Family 3대 배포 모델 정밀 비교

AZ-305 시험에서 온프레미스 SQL Server 마이그레이션 또는 신규 OLTP 설계 문제가 나오면 아래 3가지 모델의 **호환성·네트워킹·최대 용량·관리 책임** 경계로 정답이 1초 만에 갈립니다.

| 구분 | **Azure SQL Database** (Single / Elastic Pool / Hyperscale / Serverless) | **Azure SQL Managed Instance (SQL MI)** | **SQL Server on Azure VMs (IaaS)** |
| :--- | :--- | :--- | :--- |
| **관리 모델** | **완전 관리형 PaaS** (DB 단위 격리) | **완전 관리형 PaaS** (인스턴스 단위 격리) | **IaaS** (OS·SQL 패치, HA 클러스터 고객 책임) |
| **인스턴스 호환성** | Cross-DB 쿼리(`USE db2`), SQL Agent, CLR, DB Mail **미지원** | **거의 100% SQL Server 엔진 호환** (Agent, CLR, Cross-DB, Service Broker 지원) | **100% 호환** (OS 레지스트리, SSRS/SSIS/SSAS, 타사 드라이버) |
| **네트워크 배치** | 기본 공용 엔드포인트 + Private Endpoint 연동 | **전용 Delegated VNet 서브넷 내부 네이티브 배포** (사설 IP) | VNet 서브넷 내부 일반 VM |
| **최대 DB 용량** | General Purpose/BC 4TB · **Hyperscale 100TB+** | 최대 16TB (Next-gen GP 최대 32TB) | OS/Managed Disk 제한 내 수백 TB |
| **최적 시나리오** | 신규 클라우드 앱, 멀티테넌트 SaaS(**Elastic Pool**), 간헐적 앱(**Serverless**), 초대형 OLTP(**Hyperscale**) | **코드 수정 없이 최소 노력으로 온프레미스 SQL Server를 PaaS로 Lift-and-Shift** | OS/커스텀 확장 필수 레거시 앱 또는 구버전 SQL Server 고정 필요 시 |

* **Azure SQL Database 서브 티어 함정**:
  - **Elastic Pool**: 수십~수백 개의 테넌트 DB가 존재하고 각 DB의 피크 시간대가 서로 다를 때, 전체 eDTU/vCore 풀을 공유시켜 비용을 극적으로 절감.
  - **Serverless**: 비활성 시 Auto-pause(컴퓨트 비용 0, 스토리지만 과금) → 개발/테스트나 주간 9-to-5 사내 포털 최적. 단, 재기동 시 **Cold-start 워밍업 지연(수 초~1분)**을 허용해야 함.
  - **Hyperscale**: 컴퓨트와 스토리지(Page Server)를 완전 분리해 **100TB 이상** 지원, DB 크기에 무관하게 **초 단위 스냅샷 백업 및 수 분 내 스케일업**. 단, 한 번 Hyperscale로 전환하면 일반 티어로 다운그레이드 불가.
  - **Service Tier (GP vs BC)**: 읽기 전용 스케일아웃(Read Scale-Out)과 **In-Memory OLTP**, 1~2ms 초저지연 로컬 NVMe SSD, 내장 고가용성(4개 복제본)이 필수면 **Business Critical**을 선택.

### 1.2 오픈소스 RDBMS & Redis 캐싱 전략

* **Azure Database for PostgreSQL – Flexible Server**:
  - Single Server는 폐기되었으며, **Flexible Server**가 현행 표준입니다.
  - **Zone-Redundant HA**: 주/대기 서버를 서로 다른 Availability Zone에 배치해 물리적 데이터센터 장애 시 60~120초 내 자동 페일오버.
  - **내장 PgBouncer**: AKS/Serverless Functions에서 수천 개의 단기 연결이 폭증할 때 커넥션 고갈(`max_connections`)을 막아주는 커넥션 풀러 내장.
  - **`pgvector` 확장**: 별도 외부 벡터 DB를 추가하지 않고 기존 트랜잭션 PostgreSQL 내부에 AI 임베딩 벡터 인덱스를 통합 저장 가능.

* **Azure Managed Redis / Azure Cache for Redis**:
  - **Cache-Aside 패턴**: 앱이 먼저 Redis 조회 → Cache Miss 시 RDBMS 조회 후 TTL과 함께 Redis 저장.
  - **티어 선택**: VNet Private Endpoint, RDB/AOF **영속성(Persistence)**, 클러스터링, **Zone Redundancy**, 그리고 **Active Geo-Replication**(다중 리전 능동 읽기/쓰기 복제)은 **Premium / Enterprise (Azure Managed Redis)** 이상에서만 지원됩니다.

---

## 2. Azure Cosmos DB 글로벌 분산 NoSQL 마스터 설계

AZ-305에서 가장 깊이 출제되는 서비스 중 하나가 **Cosmos DB**입니다. 특히 **5대 일관성 수준, Partition Key 설계, RU 비용 손익분기, Change Feed**를 정확히 꿰뚫어야 합니다.

### 2.1 5대 일관성 수준 (Consistency Levels)과 CAP 트레이드오프

| 일관성 수준 | 보장 내용 | 지연 / 읽기 비용 (RU) | Multi-Region Writes 지원 | 대표 유스케이스 |
| :--- | :--- | :--- | :--- | :--- |
| **1. Strong** | 선형성(Linearizability): 모든 읽기는 항상 가장 최근 커밋된 쓰기 반환 | 최고 지연 · **읽기 RU 2배** | ❌ **불가** (단일 쓰기 리전 필수) | 금융 원장 잔액, 재고 1개 엄격 차감 |
| **2. Bounded Staleness** | 읽기가 최대 **`K`개 버전** 또는 **`T`초(예: 5초)** 이상 뒤처지지 않음 보장 | 높음 · **읽기 RU 2배** | ✅ 가능 (리전 간 순서 유지) | 다중 리전 주식 티커, 글로벌 감사 로그 |
| **3. Session (기본값)** | **단일 클라이언트 세션 내** Read-Your-Own-Writes 및 Monotonic Read 보장 | 낮음 · **읽기 RU 1배** | ✅ 가능 | 이커머스 장바구니, 사용자 프로필 설정 |
| **4. Consistent Prefix** | 최신성은 보장 안 되나, 쓰기 **순서가 절대 뒤바뀌지 않음**(A→B 순서 유지) | 최상 가용성 · **1배** | ✅ 가능 | 소셜 댓글/채팅 스레드(질문보다 답변이 먼저 뜨는 모순 방지) |
| **5. Eventual** | 순서/시점 보장 없이 시간 지나면 수렴(가장 약한 일관성) | 최저 지연 · **1배** | ✅ 가능 | 좋아요 수, 조회수 카운터, 제품 리뷰 비정렬 목록 |

> **🎯 실전/시험 함정**: "글로벌 다중 쓰기 리전(Multi-region Writes)을 활성화하면서 가장 강한 일관성이 필요하다" → **`Strong`은 다중 쓰기 리전을 지원하지 않으므로 반드시 `Bounded Staleness`가 정답**입니다!

### 2.2 Partition Key 설계 & Hot Partition 방지 (20GB 규칙)

Cosmos DB는 데이터를 **논리적 파티션(Logical Partition — 최대 20GB)**으로 묶고 이를 여러 **물리적 파티션(Physical Partition — 최대 50GB 및 10,000 RU/s)**에 해시 분산합니다.

1. **좋은 Partition Key 3조건**:
   - **High Cardinality**: 수백~수백만 개의 고유 값 (예: `userId`, `deviceId`, `tenantId`, `orderId`).
   - **균등한 쓰기/읽기 분산**: 특정 값 하나에만 트래픽 90%가 쏠리지 않음(Hot Partition → `429 Request rate too large` 스로틀링 유발).
   - **주요 쿼리의 `WHERE` 절 포함**: In-partition 쿼리(단일 물리 파티션 타겟, 2~3 RU)가 되며 Cross-partition fan-out 비용을 제거.
2. **Hierarchical Partition Key (HPK, 최대 3레벨)**:
   - 예: `[/tenantId, /userId, /sessionId]`. 대형 고객사(`tenantId`) 하나의 데이터가 20GB 논리 파티션 한계를 초과할 때 하위 키로 물리 파티션을 자동 분할하면서도 `tenantId` 단위 단일 테넌트 쿼리 효율을 유지합니다.

### 2.3 RU/s 용량 모델 손익분기 & Change Feed

* **Standard Provisioned vs Autoscale vs Serverless**:
  - **Autoscale**: 설정된 최대치 `Max RU`의 **10%~100%** 사이를 지연 없이 즉시 자동 스케일링합니다. 단, 시간당 단가가 Standard 대비 **1.5배**이므로 월 평균 사용률이 최대치의 **66% 이하**로 변동성이 클 때 유리하며, 연중 내내 **66% 이상 평탄하게 쓰면 Standard Provisioned가 더 저렴**합니다.
  - **Serverless**: 사용한 RU당 과금(유휴 비용 0). 간헐적 트래픽/개발환경 전용이며 최대 스토리지/단일 컨테이너 처리량 한계와 다중 리전 미지원 제약이 있습니다.
* **Change Feed 패턴**: 컨테이너의 Insert/Update 이벤트를 순차 스트림으로 방출해 Azure Functions가 실시간 집계(Materialized View), Azure AI Search 인덱싱, Event Hubs/Data Lake 적재를 수행합니다. **주의: Change Feed는 Hard Delete를 캡처하지 않으므로 `isDeleted: true` + `ttl` 속성을 사용하는 Soft Delete 패턴이 정석입니다.**

---

## 3. 비정형 스토리지 · ADLS Gen2 · 파일 공유 · Zero-Trust 스토리지 보안

### 3.1 Blob Storage Access Tiers (조기 삭제 페널티 & Rehydration)

| 티어 | 온라인/오프라인 | 최소 보관 기간 (조기 삭제 시 위약금) | 저장 단가 | 읽기/트랜잭션 단가 | 최적 용도 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Hot** | 온라인 (밀리초) | 없음 | 가장 높음 | 가장 낮음 | 활성 웹 에셋, 빈번히 읽고 쓰는 데이터 |
| **Cool** | 온라인 (밀리초) | **30일** | 낮음 | 높음 | 30일 이상 미접근 단기 백업·로그 |
| **Cold** | 온라인 (밀리초) | **90일** | 매우 낮음 | 더 높음 | 90일 이상 드물게 조회되나 **즉시 온라인 읽기**가 필요한 데이터 |
| **Archive** | **오프라인 (읽기 불가)** | **180일** | 최저 (~$0.00099/GB) | Rehydration 과금 | 180일+ 장기 규제 보관 (조회 시 Standard 15시간 / High Priority 1시간 **Rehydration** 필수) |

```json
// [Lab 2.1] Blob Lifecycle Management Policy (Hot → Cool 30일 → Cold 90일 → Archive 180일)
{
  "rules": [
    {
      "enabled": true,
      "name": "auto-tier-compliance-logs",
      "type": "Lifecycle",
      "definition": {
        "actions": {
          "baseBlob": {
            "tierToCool": { "daysAfterModificationGreaterThan": 30 },
            "tierToCold": { "daysAfterModificationGreaterThan": 90 },
            "tierToArchive": { "daysAfterModificationGreaterThan": 180 },
            "delete": { "daysAfterModificationGreaterThan": 2555 }
          }
        },
        "filters": { "blobTypes": [ "blockBlob" ], "prefixMatch": [ "audit-logs/" ] }
      }
    }
  ]
}
```

### 3.2 ADLS Gen2 vs Blob Storage vs Azure Files (+ File Sync)

* **Azure Data Lake Storage (ADLS) Gen2**: 일반 Blob Storage 계정에 **Hierarchical Namespace (HNS)**를 켠 형태입니다.
  - 일반 Flat Blob에서는 폴더 이름 변경(`mv /raw/2026 /curated/2026`) 시 내부 100만 개 파일을 전부 복사 후 삭제($O(N)$)하지만, ADLS Gen2는 디렉터리가 실제 메타데이터 객체로 존재해 **$O(1)$ 원자적 Rename/Delete**를 수행합니다.
  - **POSIX ACL(파일/폴더 단위 R/W/X) + Entra ID RBAC**을 모두 지원해 Databricks/Microsoft Fabric/Synapse Spark의 표준 레이크하우스로 필수 채택됩니다.
* **Azure Files + Azure File Sync**:
  - **Azure Files**: 완전 관리형 SMB 3.1.1 / NFS 4.1 파일 공유(On-premises AD DS 또는 Entra Kerberos 인증 지원). 레거시 앱 코드 수정 없이 네트워크 드라이브 마운트 시 최적.
  - **Azure File Sync**: 본사/지사의 온프레미스 Windows File Server를 Azure Files로 양방향 동기화하고, **Cloud Tiering**으로 자주 쓰는 최신 파일만 로컬 디스크에 남기고 오래된 파일은 투명하게 클라우드로 오프로드합니다.

### 3.3 Storage Account Zero-Trust 보안 4종 세트

1. **Shared Key 비활성화 (`allowSharedKeyAccess: false`)**: 2개의 512비트 마스터 Account Key는 전체 스토리지 계정 무제한 권한을 가지므로 프로덕션에서는 아예 꺼버리고 **Entra ID RBAC**(`Storage Blob Data Reader/Contributor`)만 강제합니다.
2. **User Delegation SAS (vs Account/Service SAS)**: 외부 클라이언트에게 임시 다운로드 URL을 줄 때 Account Key로 서명하는 Service SAS 대신 **Entra ID 자격증명으로 서명되는 `User Delegation SAS`**를 발급해야 Account Key 비활성화 상태에서도 동작하며 중앙 RBAC 철회 시 즉시 무효화됩니다.
3. **CMK (Customer-Managed Keys) + Key Vault**: 고객이 Key Vault HSM 내 암호화 키 수명주기·즉시 철회(Revocation) 제어권을 보유.
4. **Immutable Storage (WORM: Time-based Retention / Legal Hold)**: 금융·의료 규제 감사나 랜섬웨어 방어를 위해 Locked Time-based Retention 설정 시 **Subscription Owner나 Azure 지원팀조차 만료 전 Blob을 수정·삭제 불가**.

---

## 4. 엔터프라이즈 분석 · 메시징 3대장 · Azure AI Search (RAG)

### 4.1 Microsoft Fabric vs Azure Databricks vs Azure Synapse

| 플랫폼 | 핵심 아키텍처 | 최적 아키텍처 선택 조건 |
| :--- | :--- | :--- |
| **Microsoft Fabric** | **OneLake** (전사 단일 SaaS 레이크) + **Direct Lake** Power BI + F-SKU 통합 용량 | BI/웨어하우스/실시간 인텔리전스/데이터 팩토리를 단일 SaaS로 통합하고 Power BI Import 복제 낭비를 없애려 할 때 |
| **Azure Databricks** | VNet Injection + Photon Spark 엔진 + **Unity Catalog** + MLflow | 고난도 커스텀 Python/Scala 분산 Spark, 대규모 LLM 파인튜닝/MLOps, 멀티클라우드(AWS+Azure) 일관성 필요 시 |
| **Azure Data Factory (ADF)** | 90+ 커넥터 ETL/ELT 오케스트레이션 + **SHIR (Self-Hosted IR)** | 온프레미스 방화벽 내부 DB(Oracle/SQL)를 인바운드 포트 개방 없이 사설 아웃바운드 TLS로 안전하게 클라우드로 수집할 때 |

### 4.2 Azure 메시징 3대장 구분 (시험 필수 출제!)

| 서비스 | 패러다임 | 핵심 기능 & 제약 | 최적 선택 키워드 |
| :--- | :--- | :--- | :--- |
| **Azure Service Bus** | **엔터프라이즈 메시지 브로커 (Queue / Topic)** | **FIFO 세션**, **Dead-Letter Queue(DLQ)**, 분산 트랜잭션, 중복 탐지, Peek-Lock (Premium 티어: Private Endpoint, 최대 100MB, Zone Redundant) | **"금융 결제/주문 처리, 순서 보장, 실패 메시지 DLQ 재처리, 1회 정확 처리"** |
| **Azure Event Hubs** | **초고속 빅데이터 이벤트 스트리밍 (Kafka 호환)** | 파티션 기반 초당 수백만 이벤트 수집, **Consumer Group별 오프셋 재생(Replay)**, Capture(ADLS 자동 적재) | **"IoT 센서, 클릭스트림, 애플리케이션 로그 스트리밍, Kafka 호환 리프트"** |
| **Azure Event Grid** | **경량 서버리스 리액티브 이벤트 라우터 (Pub/Sub)** | Azure 리소스 상태 변화(예: Blob 생성됨)를 Push 전달, 필터링 라우팅 (최대 1MB, 순서 미보장, Pull 아님) | **"Blob 업로드 즉시 Function 트리거, 이벤트 기반 알림 팬아웃"** |

### 4.3 Azure AI Search (엔터프라이즈 RAG 아키텍처)

* **Hybrid Search (Vector HNSW + BM25 Keyword + RRF)**: 의미론적 유사도(벡터 검색)와 정확한 품번·에러코드 매칭(BM25 키워드)을 Reciprocal Rank Fusion으로 결합해 단일 벡터 검색의 한계를 극복합니다.
* **Semantic Ranker**: 1차 검색된 상위 50개 문서를 Microsoft 딥러닝 언어 모델로 2차 재순위화(Re-ranking)하여 RAG LLM에 들어가는 컨텍스트 정확도를 극대화합니다.
* **Document-level Security (ACL Trimming)**: 인덱스 문서 메타데이터에 Entra ID Group/User SID를 저장해, 사용자가 질문할 때 본인이 권한을 가진 문서 조각만 검색되도록 필터링합니다.

### 4.4 [실전 아키텍처 랩] Azure Storage Zero-Trust Bicep + Cosmos DB & Event Hubs 통합 설계

실제 AZ-305 시험의 Case Study에서는 **단일 서비스가 아니라 스토리지 보안, 비동기 스트리밍, 데이터 레이크 적재가 하나로 맞물린 아키텍처**를 요구합니다. 아래 Bicep 패턴과 의사결정 테이블은 시험에 자주 나오는 보안·데이터 통합 구성을 그대로 보여줍니다.

```bicep
// [Lab 2.2] Shared Key 완전 비활성화 + HNS(ADLS Gen2) + Private Network 기본 차단 Bicep 템플릿
resource datalake 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: 'stdlenterpriseprod01'
  location: resourceGroup().location
  sku: { name: 'Standard_ZRS' }
  kind: 'StorageV2'
  properties: {
    isHnsEnabled: true                    // ADLS Gen2 Hierarchical Namespace 활성화
    allowSharedKeyAccess: false           // 마스터 Account Key 인증 영구 차단! (Entra RBAC/User Delegation SAS 강제)
    allowBlobPublicAccess: false          // 익명 퍼블릭 컨테이너/Blob 노출 원천 차단
    minimumTlsVersion: 'TLS1_2'
    supportsHttpsTrafficOnly: true
    publicNetworkAccess: 'Disabled'       // Private Endpoint 전용 접근 강제
    networkAcls: {
      defaultAction: 'Deny'
      bypass: 'AzureServices'
    }
    encryption: {
      requireInfrastructureEncryption: true // 이중 암호화(256-bit AES) 적용
      keySource: 'Microsoft.Keyvault'
    }
  }
}
```

#### 데이터 파이프라인 & 메시징 프로토콜 트레이드오프 심층 매트릭스

| 설계 요구사항 | 잘못된 선택 (함정) | AZ-305 최적 아키텍처 선택 | 핵심 기술 근거 |
| :--- | :--- | :--- | :--- |
| **초당 50만 IoT 텔레메트리를 Spark로 실시간 집계 + Parquet 장기 적재** | Azure Service Bus Queue | **Azure Event Hubs + Capture (ADLS Gen2)** | Kafka 호환 파티션 스트리밍 및 **Event Hubs Capture**로 코드 없이 자동 Avro/Parquet 적재 |
| **결제 승인 트랜잭션 1건도 유실/중복 없이 순서대로 처리 + 실패 시 수동 재처리** | Azure Event Grid | **Azure Service Bus Premium (Session + DLQ)** | FIFO Session, Dead-Letter Queue, Duplicate Detection, Private Endpoint 지원 |
| **Blob에 PDF가 업로드되자마자 Azure Function을 비동기 실행해 AI Search 인덱싱** | 5분 주기 Timer Trigger 폴링 | **Azure Event Grid → Azure Functions** | 서버리스 이벤트 푸시 라우팅으로 지연 및 불필요한 폴링 트랜잭션 비용 제거 |
| **온프레미스 Oracle/SQL DB를 방화벽 인바운드 개방 없이 밤마다 레이크로 적재** | Azure Integration Runtime 직접 연결 | **ADF Self-Hosted IR (SHIR)** | 사내 서버에 설치된 SHIR이 아웃바운드 TLS(443)로만 ADF와 통신하여 안전 수집 |
| **글로벌 다중 쓰기(Multi-region Writes) 환경에서 100GB IoT 문서 쓰기 및 즉시 읽기** | Partition Key = `/region` | **Cosmos DB HPK `[/tenantId, /deviceId]` + `Bounded Staleness` 또는 `Session`** | 저카디널리티 `/region`은 Hot Partition 유발; `Strong`은 다중 쓰기 불가 |

#### Cosmos DB 프로덕션 장애 RCA 시나리오
1. **증상**: 블랙프라이데이 직후 Cosmos DB 전체 프로비저닝은 50,000 RU/s인데 실제 소비량이 12,000 RU/s에서 계속 `429 Request rate too large` 오류가 발생한다.
   - **원인(RCA)**: Partition Key가 `/country` 또는 `/orderDate`(단조 증가)처럼 카디널리티가 낮아 5개의 물리 파티션 중 **단 1개 파티션(상한 10,000 RU/s)**에만 모든 쓰기가 집중된 **Hot Partition** 현상.
   - **해결**: 고카디널리티 키(`/customerId` 또는 Synthetic Key `customerId-orderMonth` / Hierarchical Partition Key)로 컨테이너를 재설계하고 Change Feed로 데이터를 마이그레이션합니다.
2. **증상**: Azure Storage `allowSharedKeyAccess: false` 적용 후 외부 협력사용 2시간 다운로드 링크 생성 API가 `403 KeyBasedAuthenticationNotPermitted`로 실패한다.
   - **원인(RCA)**: 애플리케이션 SDK가 여전히 `StorageSharedKeyCredential` 기반 Service SAS를 서명하고 있음.
   - **해결**: 앱에 **Managed Identity (`Storage Blob Delegator` 역할)**를 부여하고 **`User Delegation SAS`** 생성 API로 교체합니다.

---

### 4.5 [심화 Case Study] 하이브리드 AI RAG + 실시간 주문 데이터 파이프라인 설계

대형 엔터프라이즈 이커머스/핀테크 기업이 **① 초당 10만 건의 결제/주문 이벤트 처리**, **② 사내 규정·약관 PDF 문서 기반 RAG 챗봇(사용자 권한별 문서 필터링)**, **③ 온프레미스 ERP Oracle DB의 야간 델타 적재**를 동시에 요구하는 복합 아키텍처 시나리오를 가정해 봅시다.

```
[주문 API] ──▶ Azure Service Bus Premium (FIFO Session + DLQ + Private Endpoint)
                    └──▶ Azure Functions (Flex Consumption in VNet) ──▶ Azure SQL Hyperscale / Cosmos DB
[PDF 약관/정책] ──▶ ADLS Gen2 (HNS + allowSharedKeyAccess:false)
                    └──▶ Azure AI Search (Indexer + HNSW Vector + BM25 + Semantic Ranker + Entra ACL)
[온프레미스 Oracle] ──▶ SHIR (Outbound 443) ──▶ ADF / Fabric Pipeline ──▶ OneLake Delta Parquet (Direct Lake)
```

* **핵심 설계 검증 포인트**:
  1. **Service Bus Premium 필수 이유**: Standard 티어는 VNet Private Endpoint와 Zone Redundancy, 대용량 메시지(최대 100MB)를 지원하지 않으므로 사설망 격리가 필수인 핀테크 환경에는 반드시 Premium 티어를 선택해야 합니다.
  2. **Azure AI Search ACL Trimming**: RAG 챗봇이 부서별 기밀 문서를 타 부서 직원에게 노출하지 않으려면, 인덱스 스키마에 `allowedGroups` 문자열 컬렉션 필드를 두고 쿼리 시 `search.in(allowedGroups, '<user_entra_groups>')` OData 보안 필터를 강제해야 합니다.
  3. **Cosmos DB TTL + Soft Delete**: 주문 이력 중 90일 지난 임시 장바구니 문서는 별도 배치 삭제 Job(RU 폭증 유발) 대신 컨테이너 **`Default Time-to-Live (TTL)`**을 설정해 유휴 RU로 비용 없이 자동 만료 삭제시킵니다.

---

## 5. Domain 2 실전 시험 함정 Top 5 요약

1. **"SQL Agent와 Cross-Database 쿼리를 쓰는 온프레미스 SQL Server를 최소 수정으로 PaaS 이관한다"** → `Azure SQL Database`가 아니라 **`Azure SQL Managed Instance (SQL MI)`**입니다.
2. **"글로벌 다중 쓰기(Multi-region Writes) Cosmos DB에서 가장 강력한 일관성을 원한다"** → `Strong`은 단일 쓰기 리전 전용! 다중 쓰기 리전 최고 일관성은 **`Bounded Staleness`**입니다.
3. **"HNS가 꺼진 일반 Blob Storage에서 매일 수만 개 파일 폴더 이름을 바꾼다"** → $O(N)$ 복사+삭제로 지연·과금 폭발! **`ADLS Gen2 (Hierarchical Namespace)`**를 활성화해야 $O(1)$ 원자적 Rename이 됩니다.
4. **"고객이 Archive 티어에 저장된 문서를 즉시(5초 내) 다운로드해야 한다"** → Archive는 오프라인(Rehydration 최대 15시간)! 즉시 액세스 + 최저 비용은 **`Cold` 티어**입니다.
5. **"Account Key를 끈 Storage에서 외부 파트너에게 1시간짜리 다운로드 링크를 발급한다"** → Account/Service SAS는 Account Key 서명이라 작동 불가! 반드시 **`User Delegation SAS`**(Entra ID 서명)를 사용해야 합니다.

---

## 6. 공식 문서 레퍼런스
- [Choose an Azure SQL Option (SQL DB vs SQL MI vs SQL VM)](https://learn.microsoft.com/en-us/azure/azure-sql/azure-sql-iaas-vs-paas-what-is-overview)
- [Azure Cosmos DB Consistency Levels & Partitioning](https://learn.microsoft.com/en-us/azure/cosmos-db/consistency-levels)
- [Azure Blob Storage Access Tiers & Lifecycle Management](https://learn.microsoft.com/en-us/azure/storage/blobs/access-tiers-overview)
- [Choose between Azure Messaging Services (Service Bus · Event Hubs · Event Grid)](https://learn.microsoft.com/en-us/azure/event-grid/compare-messaging-services)
