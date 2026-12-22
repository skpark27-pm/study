# 📖 Azure Solutions Architect (AZ-305) 대백과 용어사전

> **70개 핵심 Azure 아키텍처 · 거버넌스 · ID · 데이터베이스 · BCDR · 네트워킹 · 마이그레이션 개념을 정의 → 동작 원리 → 실전/시험 함정 순서로 총망라한 대백과 사전입니다.**

---

## 제1장. Identity · Governance · Monitoring (Domain 1)

### 1.1 System-Assigned Managed Identity
- **핵심 정의**: 단일 Azure 리소스(VM, App Service, AKS 등)의 수명주기에 1:1로 종속되어 생성·삭제되는 비밀번호 없는(Secretless) Entra ID 서비스 주체입니다.
- **동작 원리**: IMDS(Instance Metadata Service) 로컬 엔드포인트(`169.254.169.254`)를 통해 플랫폼이 자동 순환하는 Entra ID 액세스 토큰을 발급받아 Key Vault/SQL/Storage RBAC으로 인증합니다.
- **실전/시험 함정**: 리소스를 삭제 후 재생성하면 Principal ID가 바뀌므로 IaC 재배포가 잦거나 여러 리소스가 동일 권한을 공유할 때는 User-Assigned Managed Identity를 써야 합니다.

### 1.2 User-Assigned Managed Identity
- **핵심 정의**: 개별 컴퓨팅 리소스와 독립된 일급 Azure 리소스로 생성되어 다수의 리소스에 공유 할당할 수 있는 Managed Identity입니다.
- **동작 원리**: 워크로드 배포 전에 미리 Identity를 생성하고 RBAC/Key Vault 권한을 부여해 둔 뒤, 여러 VMSS·App Service·AKS 파드에 연결합니다.
- **실전/시험 함정**: 리소스가 삭제되어도 Identity 자체는 남으므로 여러 백엔드 마이크로서비스가 공통 DB/스토리지 권한을 유지해야 하는 환경에 최적입니다.

### 1.3 Workload Identity Federation (OIDC)
- **핵심 정의**: GitHub Actions, GitLab CI, 외부 Kubernetes 클러스터가 Client Secret 저장 없이 OIDC JWT 토큰을 Entra ID 액세스 토큰으로 교환하는 연합 인증입니다.
- **동작 원리**: 외부 IdP가 발행한 OIDC 토큰의 `issuer`와 `subject(sub)` 클레임을 Entra ID App Registration의 Federated Credential과 대조해 단기 토큰을 발급합니다.
- **실전/시험 함정**: Managed Identity는 Azure 내부 리소스 전용이며, 외부 SaaS/CI 파이프라인에서 시크릿 없이 Azure에 접근하려면 Workload Identity Federation이 정답입니다.

### 1.4 Entra ID Privileged Identity Management (PIM)
- **핵심 정의**: 상시 특권 권한(Standing Privilege)을 제거하고 필요 시에만 승인·MFA·시간 제한을 거쳐 권한을 상승시키는 JIT(Just-In-Time) 특권 관리 서비스입니다.
- **동작 원리**: 사용자를 `Eligible` 상태로 지정해 두면 평소에는 권한이 0이며, 작업 시 최대 N시간 동안 `Active`로 승격하고 모든 활동이 감사 로그에 기록됩니다.
- **실전/시험 함정**: PIM 활성화(Entra ID P2 필요) 시에도 PIM/CA 장애를 대비한 클라우드 전용 Break-glass 계정 2개는 상시 제외 보관해야 합니다.

### 1.5 Microsoft Entra Conditional Access (조건부 액세스)
- **핵심 정의**: 사용자, IP 위치, Intune 디바이스 준수 상태, 로그인 위험 점수 등 실시간 신호를 평가해 인증 요구나 차단을 강제하는 제로 트러스트 정책 엔진입니다.
- **동작 원리**: `If (신호 조건) → Then (접근 허용 + MFA / 준수 기기 요구 / 차단)` 규칙으로 평가되며, 배포 전 `Report-only` 모드로 영향도를 검증합니다.
- **실전/시험 함정**: 단순 Per-user MFA만으로는 비관리 단말이나 이상 국가 로그인 차단 조건을 결합할 수 없으므로 항상 Conditional Access가 우선 선택입니다.

### 1.6 Microsoft Entra External ID (CIAM) vs Entra B2B
- **핵심 정의**: 일반 소비자 대상 앱 인증(소셜 로그인·자체 가입·브랜딩)을 제공하는 **External ID(CIAM)**와 파트너사 직원을 기존 계정으로 초대 협업하는 **Entra B2B**의 구분입니다.
- **동작 원리**: External ID는 사내 Workforce 디렉터리와 분리된 고객 전용 테넌트에서 MAU(월 활성 사용자) 기반으로 과금되며, B2B는 Cross-tenant Access 정책으로 파트너 IdP를 신뢰합니다.
- **실전/시험 함정**: 수백만 B2C 소비자를 내부 직원용 테넌트에 B2B 게스트로 초대하면 라이선스·보안 경계·디렉터리 관리가 붕괴됩니다.

### 1.7 Management Group (관리 그룹)
- **핵심 정의**: 여러 Azure Subscription을 논리적 계층으로 묶어 Azure Policy, RBAC, Cost Budget을 상단에서 일괄 상속 적용하는 거버넌스 컨테이너입니다.
- **동작 원리**: Tenant Root Group 아래 `Platform(Identity/Management/Connectivity)`과 `Landing Zones(Corp/Online)` 등으로 최대 6단계 깊이까지 구성합니다.
- **실전/시험 함정**: Root와 Subscription을 제외하고 최대 6레벨 깊이를 초과할 수 없으며, 실제 리소스 배포와 쿼터 격리는 하위 Subscription 단위에서 이루어집니다.

### 1.8 Azure Policy (`Deny` · `Modify` · `DeployIfNotExists`)
- **핵심 정의**: Azure 리소스의 속성(리전, SKU, 암호화, 태그, 진단 설정)이 조직 규정을 준수하도록 선언적으로 감사·차단·자동 교정하는 거버넌스 서비스입니다.
- **동작 원리**: ARM 제어 평면 요청을 가로채 평가하며, `Deny`는 생성을 차단하고, `Modify`는 속성을 수정하며, `DeployIfNotExists`는 누락된 연관 리소스를 자동 배포합니다.
- **실전/시험 함정**: RBAC으로는 "특정 리전만 허용"이나 "태그 필수"를 막을 수 없으며, `Deny`를 사후 적용해도 기존 비준수 리소스가 자동 삭제되지는 않습니다.

### 1.9 Policy Initiative (Policy Set)
- **핵심 정의**: 단일 비즈니스 목표나 컴플라이언스 프레임워크(PCI-DSS, NIST, CIS, CAF Foundation)를 달성하기 위해 다수의 Azure Policy 정의를 하나로 묶은 집합입니다.
- **동작 원리**: 수십 개의 개별 정책을 Management Group에 일일이 할당·매개변수 입력하는 대신 하나의 Initiative로 묶어 일관성 있는 준수 점수(Compliance Score)를 추적합니다.
- **실전/시험 함정**: 개별 정책 50개를 각각 할당하면 운영 드리프트가 발생하므로 대규모 거버넌스 문제에서는 Initiative 할당이 정답입니다.

### 1.10 Resource Locks (`CanNotDelete` vs `ReadOnly`)
- **핵심 정의**: Subscription Owner나 Contributor 권한을 가진 관리자조차 잠금을 명시적으로 해제하기 전까지는 리소스를 삭제·수정하지 못하게 막는 최후의 안전장치입니다.
- **동작 원리**: `CanNotDelete`는 읽기·수정은 허용하되 삭제만 차단하며, `ReadOnly`는 리소스 제어 평면 POST/PUT/DELETE를 모두 차단합니다.
- **실전/시험 함정**: Storage Account나 Key Vault에 `ReadOnly` Lock을 걸면 데이터 평면 쓰기와 키 조회(`listKeys` POST)까지 막혀 프로덕션 장애가 터집니다.

### 1.11 Azure Reservations vs Savings Plans for Compute
- **핵심 정의**: 1~3년 약정으로 컴퓨트 비용을 절감하는 FinOps 수단으로, **Reservations**는 특정 SKU/리전 고정에 최대 72% 할인을, **Savings Plan**은 리전·SKU 무관 시간당 사용액 약정에 최대 65% 할인을 제공합니다.
- **동작 원리**: Savings Plan은 VM, AKS 노드, App Service Premium, Container Apps에 자동 적용되어 아키텍처 변경 시에도 할인 혜택이 유지됩니다.
- **실전/시험 함정**: 향후 VM에서 컨테이너/타 리전으로 아키텍처를 현대화할 계획이라면 경직된 Reservations보다 Savings Plan이 유리합니다.

### 1.12 Azure Monitor Agent (AMA) & Data Collection Rules (DCR)
- **핵심 정의**: 레거시 MMA 에이전트를 대체하는 차세대 통합 모니터링 에이전트(AMA)와, 수집 대상·필터링·목적지를 선언적으로 정의하는 규칙(DCR)입니다.
- **동작 원리**: DCR의 **Ingestion-time Transformation**을 활용하면 로그를 Log Analytics에 저장하기 전에 불필요한 필드를 드롭/마스킹해 수집 과금을 절감합니다.
- **실전/시험 함정**: Azure VM과 온프레미스 Arc-enabled Server에 동일한 DCR을 연결해 중앙 단일 관측성 파이프라인을 구축할 수 있습니다.

### 1.13 Log Analytics Workspace & Resource-Context RBAC
- **핵심 정의**: Azure Monitor 로그·KQL 쿼리·Microsoft Sentinel 분석의 중앙 저장소이며, 사용자 권한에 따라 조회 가능한 로그 범위를 자동 분리하는 접근 모드입니다.
- **동작 원리**: 단일 중앙 Workspace에 전사 로그를 모으고 `Resource-Context RBAC`을 쓰면 앱 팀은 자신이 권한을 가진 리소스의 로그만 조회하고 보안팀은 전체를 조인 분석합니다.
- **실전/시험 함정**: 100GB/일 이상 수집 시 종량제 대신 Commitment Tier로 전환해야 하며, 데이터 주권 규제 시에만 리전별 Workspace를 분리합니다.

### 1.14 Application Insights & OpenTelemetry
- **핵심 정의**: 분산 마이크로서비스와 Serverless의 End-to-End 트랜잭션 추적, 의존성 지연(Application Map), 예외 분석을 제공하는 APM 서비스입니다.
- **동작 원리**: W3C TraceContext 기반 OpenTelemetry 계측으로 App Service·AKS·Functions·SQL 간 호출을 연결하고 Adaptive Sampling으로 비용을 최적화합니다.
- **실전/시험 함정**: 인프라 메트릭(CPU/Memory)이나 Metric Alert만으로는 특정 API 내부의 SQL N+1 쿼리 지연이나 서드파티 HTTP 500 예외를 추적할 수 없습니다.

### 1.15 Metric Alerts vs Log Search Alerts
- **핵심 정의**: 플랫폼/커스텀 시계열 메트릭을 1분 미만 주기로 감시하는 **Metric Alerts**와, Log Analytics KQL 쿼리를 주기적으로 실행해 복합 조건을 감시하는 **Log Search Alerts**의 구분입니다.
- **동작 원리**: Metric Alert는 파이프라인 수집 지연 없이 거의 실시간 동작하여 Autoscale과 초고속 장애 대응에 쓰이고, Log Alert는 복합 상관분석에 쓰입니다.
- **실전/시험 함정**: CPU 급증 Autoscale이나 1분 이내 장애 감지에 Log Search Alert를 쓰면 로그 수집 지연 때문에 골든타임을 놓칩니다.

### 1.16 Azure Arc (Enabled Servers / Kubernetes)
- **핵심 정의**: 온프레미스 VM, AWS EKS, GCP GKE 등 외부 인프라를 Azure Resource Manager(ARM)의 일급 리소스로 온보딩하는 하이브리드·멀티클라우드 제어 평면입니다.
- **동작 원리**: 아웃바운드 HTTPS(443) 에이전트로 연결해 Azure Policy, Defender for Cloud, Update Manager, AMA, Flux GitOps를 외부 자산에 일관 적용합니다.
- **실전/시험 함정**: ExpressRoute/VPN은 네트워크 계층 연결일 뿐, 온프레미스 서버에 Azure Policy와 RBAC을 적용하려면 반드시 Azure Arc가 필요합니다.

### 1.17 Microsoft Defender for Cloud (CSPM & CWPP) vs Microsoft Sentinel
- **핵심 정의**: 클라우드 구성 결함(Secure Score / Attack Path) 및 워크로드 위협을 탐지하는 **Defender for Cloud**와, 전사 SIEM/SOAR 상관분석·자동 대응을 수행하는 **Microsoft Sentinel**입니다.
- **동작 원리**: Defender CSPM이 외부 노출→DB 침해 경로를 사전에 차단하고, Defender 워크로드 경보를 Sentinel로 모아 Logic Apps 플레이북으로 자동 격리합니다.
- **실전/시험 함정**: Defender for Cloud는 자산 태세·워크로드 보호, Sentinel은 다중 소스 로그 상관분석과 SOAR 자동 대응이라는 역할 경계를 구분해야 합니다.

### 1.18 Azure Resource Graph
- **핵심 정의**: 수천 개의 구독과 관리 그룹에 걸쳐 모든 Azure 리소스 속성, 태그, Policy 준수 상태를 KQL로 밀리초~초 단위로 전수 조회하는 초고속 인벤토리 서비스입니다.
- **동작 원리**: ARM 변경 사항을 비동기 인덱싱하여 구독별 REST API 순차 호출의 Rate-limit 없이 대규모 자산 감사와 Tagging 누락 검사를 수행합니다.
- **실전/시험 함정**: 개별 리소스 그룹별 `az resource list` 스크립트는 대규모 환경에서 Throttling에 걸리므로 전사 인벤토리 쿼리는 항상 Resource Graph를 선택합니다.

---

## 제2장. Data Storage · Databases · Messaging (Domain 2)

### 1.19 Azure SQL Database (Elastic Pool · Serverless · Hyperscale)
- **핵심 정의**: 인스턴스·OS 관리가 없는 완전 관리형 PaaS RDBMS로, 비용 최적화용 **Elastic Pool**, 자동 일시중지용 **Serverless**, 100TB+ 분리 스토리지형 **Hyperscale** 티어를 제공합니다.
- **동작 원리**: Hyperscale은 Page Server 계층으로 스토리지와 컴퓨트를 분리해 DB 용량과 무관하게 초 단위 스냅샷 백업을 수행합니다.
- **실전/시험 함정**: Cross-database 쿼리, SQL Agent, CLR이 필요하면 Azure SQL DB가 아니라 SQL Managed Instance를 선택해야 하며, Hyperscale 전환 후 일반 티어로 되돌릴 수 없습니다.

### 1.20 Azure SQL Managed Instance (SQL MI)
- **핵심 정의**: SQL Agent, Cross-DB 쿼리, CLR, Service Broker 등 온프레미스 SQL Server 엔진과 거의 100% 호환되면서 전용 VNet 서브넷에 배치되는 PaaS 인스턴스입니다.
- **동작 원리**: 전용 Delegated Subnet 내부에 사설 IP로 배포되어 온프레미스 ExpressRoute/VPN과 자연스럽게 통합되며 자동 패치·백업을 제공합니다.
- **실전/시험 함정**: OS 레지스트리 변경이나 타사 COM/드라이버·SSRS/SSAS가 동일 VM에 꼭 필요할 때만 SQL Server on Azure VMs를 선택합니다.

### 1.21 Azure Database for PostgreSQL – Flexible Server
- **핵심 정의**: 오픈소스 PostgreSQL용 현행 표준 PaaS로, Zone-Redundant HA, Burstable/General/Memory 티어, 내장 **PgBouncer**, 그리고 AI용 **pgvector** 확장을 제공합니다.
- **동작 원리**: 주/대기 인스턴스를 서로 다른 Availability Zone에 배치해 데이터센터 장애 시 60~120초 내 자동 페일오버하며 PgBouncer로 대량 단기 커넥션을 풀링합니다.
- **실전/시험 함정**: Serverless/AKS 환경에서 PgBouncer 없이 직접 DB 연결을 수천 개 열면 `max_connections` 고갈 장애가 발생합니다.

### 1.22 Azure Managed Redis / Cache for Redis
- **핵심 정의**: 밀리초 미만(Sub-ms) 인메모리 캐싱, 세션 스토어, 분산 락, 리더보드 처리를 통해 RDBMS 읽기 병목을 해소하는 관리형 Redis 서비스입니다.
- **동작 원리**: Cache-Aside 패턴으로 핫 데이터를 메모리에 유지하며, Premium/Enterprise 티어에서 VNet Private Endpoint, RDB/AOF 영속성, Active Geo-Replication을 지원합니다.
- **실전/시험 함정**: 세션 유실이 허용되지 않거나 다중 리전 Active-Active 캐시가 필요하면 Standard 이하가 아닌 Premium/Enterprise(Managed Redis) 이상이 필수입니다.

### 1.23 Cosmos DB 5대 일관성 수준 (Strong ~ Eventual)
- **핵심 정의**: 글로벌 분산 NoSQL에서 가용성·지연·비용(RU) 간 트레이드오프를 제어하는 **Strong, Bounded Staleness, Session(기본), Consistent Prefix, Eventual** 5단계 모델입니다.
- **동작 원리**: Strong과 Bounded Staleness는 정족수(Quorum) 읽기를 수행해 읽기 RU가 2배 소모되며, Session은 클라이언트 세션 토큰으로 Read-Your-Own-Writes를 보장합니다.
- **실전/시험 함정**: **Multi-region Writes(다중 쓰기 리전)**를 활성화하면 **`Strong` 일관성은 사용 불가**하며, 순서·지연 상한이 필요할 때 **`Bounded Staleness`**가 최고 수준입니다.

### 1.24 Cosmos DB Partition Key & Hierarchical Partition Key (HPK)
- **핵심 정의**: 데이터를 최대 **20GB** 논리 파티션과 최대 50GB 물리 파티션으로 해시 분산시키는 라우팅 키와, 20GB 초과 시 최대 3계층으로 쪼개는 HPK 구조입니다.
- **동작 원리**: 카디널리티가 높고(`userId`, `deviceId`) 주요 `WHERE` 쿼리에 항상 포함되는 속성을 선택해 Cross-partition 쿼리와 Hot Partition(`429` 스로틀링)을 방지합니다.
- **실전/시험 함정**: `status`나 `country` 같은 저카디널리티 키를 쓰면 소수 물리 파티션에 부하가 몰려 전체 프로비저닝 RU가 남아도 `429 Too Many Requests` 에러가 납니다.

### 1.25 Cosmos DB RU/s 용량 모델 (Provisioned · Autoscale · Serverless)
- **핵심 정의**: 고정 용량 **Standard Provisioned**, 최대치의 10~100%를 무중단 즉시 자동 조절하는 **Autoscale**, 그리고 요청당 과금 **Serverless** 3대 과금 모델입니다.
- **동작 원리**: Autoscale은 시간당 단가가 Standard의 1.5배이므로 평균 사용률이 최대치의 **66% 미만**인 스파이크 워크로드에서 비용을 절감합니다.
- **실전/시험 함정**: 연중 평균 사용률이 70% 이상으로 평탄하면 Autoscale이 오히려 1.5배 비싸므로 Standard Provisioned가 정답입니다.

### 1.26 Cosmos DB Change Feed
- **핵심 정의**: Cosmos DB 컨테이너에 발생하는 모든 문서 삽입(Insert) 및 수정(Update) 이벤트를 영구 순서 로그로 구독하는 서버리스 이벤트 스트림입니다.
- **동작 원리**: Azure Functions Cosmos DB Trigger나 Change Feed Processor가 파티션별 오프셋(Lease Container)을 추적해 실시간 집계나 AI Search 인덱싱을 트리거합니다.
- **실전/시험 함정**: Change Feed는 물리적 **Hard Delete**를 캡처하지 않으므로 삭제 이벤트 처리가 필요하면 `isDeleted: true`와 `ttl`을 결합한 Soft Delete 패턴을 써야 합니다.

### 1.27 Blob Access Tiers (Hot · Cool · Cold · Archive)
- **핵심 정의**: 데이터 액세스 빈도에 따라 저장 단가와 조회 단가를 최적화하는 4단계 오브젝트 티어와 Lifecycle Management 자동 이동 정책입니다.
- **동작 원리**: 최소 보관 기간(Cool 30일, Cold 90일, Archive 180일) 이전에 삭제/이동 시 **조기 삭제 페널티**가 부과되며, Archive는 오프라인 상태로 읽기 전 Rehydration(1~15시간)이 필요합니다.
- **실전/시험 함정**: 180일 이상 보관하지만 감사관 요청 시 **즉시 온라인(밀리초)**으로 내려받아야 한다면 Archive가 아니라 **Cold** 티어를 선택해야 합니다.

### 1.28 Azure Data Lake Storage (ADLS) Gen2 & HNS
- **핵심 정의**: Blob Storage 위에 **Hierarchical Namespace (HNS)**를 활성화하여 실제 디렉터리 계층과 POSIX ACL을 제공하는 빅데이터 레이크하우스 저장소입니다.
- **동작 원리**: 디렉터리 Rename/Delete 연산이 파일 복사 없이 **$O(1)$ 원자적 메타데이터 연산**으로 처리되어 Spark/Databricks/Fabric ETL 성능을 극대화합니다.
- **실전/시험 함정**: HNS가 꺼진 일반 Blob에서 수만 개 파일 폴더 이름을 변경하면 $O(N)$ 복사+삭제 비용과 부분 실패 불일치가 발생합니다.

### 1.29 Azure Files & Azure File Sync
- **핵심 정의**: SMB 3.1.1 / NFS 4.1 프로토콜과 AD DS/Entra Kerberos 인증을 지원하는 관리형 파일 공유(Azure Files)와 지사 온프레미스 서버 캐싱 동기화(File Sync)입니다.
- **동작 원리**: File Sync의 **Cloud Tiering**을 켜면 로컬 온프레미스 디스크에는 최근 접근한 핫 파일만 유지하고 오래된 파일은 투명한 스텁(Stub)으로 남겨 Azure Files로 오프로드합니다.
- **실전/시험 함정**: 코드 수정 없이 SMB 네트워크 드라이브를 마운트해야 하는 레거시 앱은 Azure Files, 대용량 REST/분석 레이크는 ADLS Gen2입니다.

### 1.30 User Delegation SAS & Shared Key Disable
- **핵심 정의**: Storage Account 마스터 키(Shared Key)를 완전히 비활성화(`allowSharedKeyAccess: false`)한 상태에서 **Entra ID 자격증명으로 서명해 발급하는 단기 SAS 토큰**입니다.
- **동작 원리**: Account Key로 서명하는 Service/Account SAS와 달리 RBAC 권한과 연동되어, 사용자/앱 권한을 회수하면 발급된 User Delegation SAS도 즉시 무효화됩니다.
- **실전/시험 함정**: `allowSharedKeyAccess: false` 정책이 걸린 보안 스토리지에서 일반 Service SAS는 작동하지 않으며 반드시 User Delegation SAS(Blob/ADLS 전용)만 동작합니다.

### 1.31 Immutable Storage for Blob (WORM)
- **핵심 정의**: 지정된 보존 기간 동안 또는 Legal Hold 해제 전까지 데이터를 수정하거나 삭제할 수 없도록 보장하는 **Write-Once, Read-Many(WORM)** 정책입니다.
- **동작 원리**: Time-based Retention 정책을 **`Locked`** 상태로 전환하면 Subscription Owner와 Microsoft 지원팀조차 만료 전 Blob을 지울 수 없습니다.
- **실전/시험 함정**: SEC 17a-4, HIPAA 등 금융·의료 규정 준수 및 랜섬웨어 변조 방지에 필수이며, 일단 Lock하면 보존 기간을 단축할 수 없고 연장만 가능합니다.

### 1.32 Microsoft Fabric (OneLake & Direct Lake)
- **핵심 정의**: 데이터 엔지니어링, 웨어하우징, 실시간 분석, Data Factory, Power BI를 단일 SaaS 레이크(**OneLake**) 위에서 통합 제공하는 엔터프라이즈 분석 플랫폼입니다.
- **동작 원리**: OneLake의 Delta Parquet 파일을 복제(Import) 없이 메모리에 직접 로드해 시각화하는 **Direct Lake** 모드로 데이터 사일로와 ETL 중복을 제거합니다.
- **실전/시험 함정**: 통합 SaaS·F-SKU 관리 단순화가 최우선이면 Fabric, 고도화된 커스텀 Spark/MLOps·VNet Injection·멀티클라우드 일관성이 최우선이면 Databricks를 선택합니다.

### 1.33 Azure Data Factory (ADF) & Self-Hosted IR (SHIR)
- **핵심 정의**: 90종 이상의 이기종 데이터 소스를 수집·변환하는 하이브리드 오케스트레이션 서비스와 사설 온프레미스 망 데이터 수집용 **SHIR** 런타임입니다.
- **동작 원리**: 온프레미스 방화벽 내부 서버에 SHIR을 설치하면 인바운드 방화벽 포트를 열지 않고도 아웃바운드 TLS(443)만으로 안전하게 DB 데이터를 Azure로 끌어옵니다.
- **실전/시험 함정**: Managed VNet IR은 Azure Private Link PaaS 접근용이고, 온프레미스 사설망 DB 접근은 반드시 SHIR이 필요합니다.

### 1.34 Azure Service Bus vs Event Hubs vs Event Grid
- **핵심 정의**: 엔터프라이즈 트랜잭션 큐/토픽(**Service Bus**), 초당 수백만 건 텔레메트리 스트리밍(**Event Hubs**), 리소스 상태 변화 반응형 라우터(**Event Grid**) 3대 메시징 서비스입니다.
- **동작 원리**: Service Bus는 FIFO 세션·DLQ·중복 탐지를, Event Hubs는 Kafka 호환 파티션 오프셋 재생을, Event Grid는 푸시 이벤트 팬아웃을 제공합니다.
- **실전/시험 함정**: 주문/결제처럼 실패 메시지 재처리(DLQ)와 순서가 중요하면 Service Bus(Private Endpoint는 Premium 필수), IoT 로그는 Event Hubs입니다.

### 1.35 Azure AI Search (Hybrid Search & Semantic Ranker)
- **핵심 정의**: 벡터 유사도 검색(HNSW)과 BM25 키워드 검색을 RRF로 결합하고 딥러닝 L2 재순위화(**Semantic Ranker**) 및 문서별 ACL 보안 필터를 제공하는 엔터프라이즈 RAG 검색 엔진입니다.
- **동작 원리**: Indexer와 AI Skillset으로 Blob/ADLS 문서를 자동 청킹·임베딩·OCR 인덱싱하여 Azure OpenAI RAG 응답 정확도와 권한 격리를 보장합니다.
- **실전/시험 함정**: 고유 품번·에러코드 검색이 섞인 기업 문서는 순수 Vector DB만 쓰면 누락되므로 Hybrid(Vector + BM25) + Semantic Ranker가 정석입니다.

---

## 제3장. Business Continuity · HA/DR (Domain 3)

### 1.36 RPO · RTO · Composite SLA
- **핵심 정의**: 재해 시 감내 가능한 최대 데이터 손실 시간(**RPO**), 최대 허용 복구 다운타임(**RTO**), 그리고 직렬 종속 컴포넌트 가용성의 곱인 **복합 SLA**입니다.
- **동작 원리**: 직렬 구성(`App × DB`)은 가용성이 하락하므로 각 계층에 Zone Redundancy 또는 Active-Active 병렬화를 적용해 목표 SLA(99.99%+)를 달성합니다.
- **실전/시험 함정**: RTO(복구 속도)와 RPO(데이터 손실량) 요구가 전혀 다른데 무조건 백업만 두거나 무조건 Active-Active를 쓰는 극단적 오답을 피해야 합니다.

### 1.37 Storage Redundancy (ZRS vs GRS vs GZRS vs RA-GZRS)
- **핵심 정의**: 동일 리전 내 3개 가용영역 동기 복제(**ZRS**, 영역 장애 Zero RPO)와 페어 리전 비동기 복제(**GRS/GZRS**, 리전 재해 보호 16 nines) 조합입니다.
- **동작 원리**: `RA-`(Read-Access) 옵션은 보조 리전 엔드포인트에 대한 읽기 전용 조회를 상시 허용하여 주 리전 장애 시에도 읽기 연속성을 유지합니다.
- **실전/시험 함정**: GRS/GZRS의 페어 리전 복제는 비동기이므로 리전 재해 시 수 분의 RPO 손실이 가능하며, Premium Blob은 ZRS까지만 지원(GRS 불가)합니다.

### 1.38 Azure SQL Auto-Failover Groups vs Active Geo-Replication
- **핵심 정의**: 자동 리스너 DNS 엔드포인트를 통해 다중 DB를 무중단(연결문자열 수정 없음) 자동 장애조치하는 **Failover Groups**와, 최대 4개 읽기 복제본을 수동 관리하는 **Active Geo-Replication**입니다.
- **동작 원리**: Failover Group은 `*.database.windows.net` 단일 Read/Write 리스너 뒤에서 주/보조 서버 DNS 포인터를 자동 교체하며 SQL MI도 지원합니다.
- **실전/시험 함정**: SQL MI에는 Active Geo-Replication이 존재하지 않으며, 연결문자열 수정 없는 자동 페일오버는 무조건 Failover Groups입니다.

### 1.39 Availability Zones (99.99%) vs Availability Sets (99.95%)
- **핵심 정의**: 물리적으로 전력·냉각·네트워크가 분리된 독립 데이터센터 간 분산(**Availability Zones**)과, 단일 데이터센터 내 랙·업데이트 그룹 분산(**Availability Sets**)입니다.
- **동작 원리**: AZ 구성을 완성하려면 VM뿐 아니라 Standard Load Balancer, Standard Public IP, ZRS 디스크까지 모두 Zone-Redundant로 맞춰 SPOF를 없애야 합니다.
- **실전/시험 함정**: Basic Load Balancer나 동일 존 LRS 디스크를 그대로 둔 채 VM만 AZ로 쪼개면 단일 장애점이 남아 99.99% SLA를 받지 못합니다.

### 1.40 Cosmos DB Multi-Region Writes (99.999% SLA)
- **핵심 정의**: 2개 이상의 Azure 리전에서 동시에 로컬 쓰기와 읽기를 수행하여 업계 최고 **99.999% 가용성 SLA**와 10ms 미만 지연시간을 제공하는 구성입니다.
- **동작 원리**: 동시 쓰기 충돌은 기본 Last-Writer-Wins(LWW 타임스탬프) 또는 커스텀 Merge Stored Procedure로 자동 해결됩니다.
- **실전/시험 함정**: Multi-region Writes를 켜면 `Strong` 일관성은 선택 불가하며, 각 추가 리전마다 동일한 RU/s 용량이 과금됩니다.

### 1.41 Recovery Services Vault vs Backup Vault
- **핵심 정의**: Azure VM·Files·SQL in VM 백업을 담당하는 **Recovery Services Vault**와, Managed Disk·Blob·PostgreSQL·AKS 백업 전용 최신 **Backup Vault**의 구분입니다.
- **동작 원리**: RSV는 GRS 복제 시 **Cross-Region Restore(CRR)**를 통해 Microsoft의 공식 리전 장애 선언 전에도 보조 리전에서 상시 복원할 수 있습니다.
- **실전/시험 함정**: AKS나 PostgreSQL Flexible Server, Blob 백업을 구성할 때 구형 RSV가 아니라 Backup Vault를 선택해야 합니다.

### 1.42 Multi-User Authorization (MUA — Resource Guard)
- **핵심 정의**: 랜섬웨어나 악의적 내부자가 Recovery Services / Backup Vault의 백업을 삭제하거나 보존 기간을 줄이려 할 때 별도 보안 관리자의 2차 승인을 강제하는 통제입니다.
- **동작 원리**: 프로덕션 구독과 분리된 보안 구독/테넌트에 `Resource Guard` 리소스를 두고 연결해 단일 Subscription Owner 탈취로 백업이 파기되는 것을 막습니다.
- **실전/시험 함정**: Soft Delete + Immutable Vault + MUA 3종을 결합해야 완벽한 엔터프라이즈 랜섬웨어 방어가 성립합니다.

### 1.43 Azure Site Recovery (ASR) & Recovery Plans
- **핵심 정의**: 온프레미스 VMware/Hyper-V 및 Azure VM의 디스크 변경분을 보조 리전으로 지속 복제해 수 분 내 자동 부팅·장애조치하는 DR 오케스트레이션 서비스입니다.
- **동작 원리**: **Recovery Plan**을 통해 DB→미들웨어→웹 티어 부팅 순서와 Automation Runbook(DNS/IP 수정)을 묶어 **Test Failover**로 무중단 검증합니다.
- **실전/시험 함정**: ASR은 최소 RTO를 맞추는 연속 복제 DR 도구이지, 1년 전 삭제된 파일을 찾는 장기 시점 복구(Azure Backup) 대체재가 아닙니다.

### 1.44 Pilot Light · Warm Standby · Active-Active DR 패턴
- **핵심 정의**: 보조 리전에 데이터만 대기(**Pilot Light**), 축소된 풀 스택 가동(**Warm Standby**), 양 리전 풀 용량 동시 서비스(**Active-Active**)로 나뉘는 DR 스펙트럼입니다.
- **동작 원리**: 비용과 RTO/RPO 목표에 맞춰 계층화하며, Cold(Backup & Restore)는 수 시간 RTO를 감수하는 대신 평상시 컴퓨트 비용이 0입니다.
- **실전/시험 함정**: RTO 5분 이내 결제 API에 Cold DR이나 Backup 복원을 제시하면 VM 프로비저닝·데이터 복원 시간 때문에 100% 오답입니다.

### 1.45 Azure SQL PITR vs Long-Term Retention (LTR)
- **핵심 정의**: 최근 1~35일 이내 초 단위 트랜잭션 로그 복구(**PITR**)와 최대 10년간 주/월/연 단위 규제 스냅샷 보관(**LTR**)의 이중 백업 체계입니다.
- **동작 원리**: PITR은 실수 `DROP TABLE` 등의 즉각 복구에, LTR은 금융·의료 7년 의무 보관 감사 대응에 사용됩니다.
- **실전/시험 함정**: 삭제된 DB를 PITR로 복원하려면 **원래 논리 SQL Server가 삭제되지 않고 유지**되어 있어야 하며, LTR은 논리 서버 삭제 후에도 복원 가능합니다.

### 1.46 Azure Traffic Manager vs Azure Front Door (DR 관점)
- **핵심 정의**: DNS TTL에 의존해 비HTTP 포함 글로벌 라우팅을 수행하는 **Traffic Manager**와, L7 Anycast 프록시로 초 단위 즉시 페일오버하는 **Front Door**입니다.
- **동작 원리**: Front Door는 데이터 평면 엣지가 직접 오리진 상태를 감시하고 우회하므로 클라이언트 DNS 캐싱 문제를 완전히 우회합니다.
- **실전/시험 함정**: HTTP 웹/API에서 DNS 캐시 지연 없는 즉각 DR 전환이 요구되면 Traffic Manager가 아니라 Front Door가 정답입니다.

### 1.47 Azure Kubernetes Fleet Manager & ACR Geo-Replication
- **핵심 정의**: 다중 리전 AKS 클러스터 간 워크로드 배치·스테이징 링 업그레이드·L4/L7 멀티클러스터 부하분산을 중앙 관리하는 서비스와 레지스트리 복제입니다.
- **동작 원리**: 주 리전 AKS 장애 시 보조 리전 AKS가 독립적으로 새 파드를 띄우려면 반드시 **ACR Premium Geo-replication**이 함께 켜져 있어야 합니다.
- **실전/시험 함정**: 멀티 리전 AKS를 구축하면서 단일 리전 ACR만 쓰면 리전 장애 시 오토스케일링이 `ImagePullBackOff`로 실패합니다.

### 1.48 Azure Chaos Studio
- **핵심 정의**: 실제 Azure/AKS/Cosmos DB/네트워크 환경에 통제된 결함(CPU 과부하, 존 단절, 페일오버)을 주입해 복원력을 검증하는 Chaos Engineering 서비스입니다.
- **동작 원리**: 대상 리소스 권한과 Stop Condition(중단 조건)을 설정해 실험을 실행하고 모니터링 경보 및 자동 복구가 설계대로 작동하는지 실증합니다.
- **실전/시험 함정**: 한 번도 결함 주입 검증을 거치지 않은 DR 설계는 실제 재해 시 숨은 권한·DNS 캐시 오류로 실패할 확률이 매우 높습니다.

---

## 제4장. Compute · Networking · Migration (Domain 4)

### 1.49 Azure Container Apps (ACA) vs Azure Kubernetes Service (AKS)
- **핵심 정의**: K8s 제어 평면·노드 관리 없이 KEDA/Dapr/Scale-to-Zero를 제공하는 서버리스 컨테이너(**ACA**)와, 전체 K8s API/CRD/eBPF 제어권을 주는(**AKS**)의 선택 기준입니다.
- **동작 원리**: ACA는 플랫폼 팀이 작고 HTTP/이벤트 기반 마이크로서비스를 빠르게 띄울 때, AKS는 커스텀 CRD·DaemonSet·노드 GPU/OS 튜닝이 필요할 때 최적입니다.
- **실전/시험 함정**: 운영 오버헤드 최소화와 컨테이너 실행이 목표인데 굳이 AKS를 수동 관리하면 비효율적이며, 반대로 eBPF/DaemonSet이 필요하면 AKS가 필수입니다.

### 1.50 Azure App Service (Premium v3 + VNet Integration vs ASE v3)
- **핵심 정의**: 아웃바운드 사설 통신을 지원하는 **Regional VNet Integration**, 인바운드 차단용 **Private Endpoint**, 그리고 완전 단일 테넌트 물리 스탬프인 **ASE v3**의 구분입니다.
- **동작 원리**: 대부분의 엔터프라이즈 사설 웹 앱은 `Premium v3` + `VNet Integration` + `Private Endpoint`로 ASE v3 대비 1/5 비용으로 양방향 사설 통신을 달성합니다.
- **실전/시험 함정**: VNet Integration만 켜면 아웃바운드만 사설망으로 나가며 인바운드 퍼블릭 접속은 여전히 열려 있으므로 Private Endpoint를 함께 켜야 합니다.

### 1.51 Azure Functions (Consumption · Flex Consumption · Premium · Durable)
- **핵심 정의**: FaaS 서버리스 호스팅 4대 옵션으로, VNet 연동과 콜드 스타트 제어까지 추가된 차세대 **Flex Consumption** 및 상태 유지 워크플로우 **Durable Functions**를 포함합니다.
- **동작 원리**: Durable Functions는 Azure Storage(또는 Netherite/MSSQL) 백엔드로 상태를 체크포인트해 장기 대기(승인, Fan-out/Fan-in) 중 컴퓨트 비용을 0으로 유지합니다.
- **실전/시험 함정**: 일반 Consumption 플랜은 VNet Integration을 지원하지 않으며 10분 타임아웃 한계가 있으므로 사설 DB 접근 시 Flex Consumption이나 Premium을 써야 합니다.

### 1.52 Azure VM Scale Sets (VMSS Flexible) & Confidential Computing
- **핵심 정의**: 가용영역 분산·혼합 SKU·Spot+On-Demand 조합을 지원하는 차세대 **VMSS Flexible Orchestration**과, 메모리 암호화 TEE를 제공하는 **Confidential VM**입니다.
- **동작 원리**: AMD SEV-SNP / Intel TDX 하드웨어로 사용 중(In-use) RAM까지 암호화하고 Remote Attestation으로 클라우드 운영자 접근조차 차단합니다.
- **실전/시험 함정**: 기존 Uniform VMSS와 달리 신규 아키텍처에서는 Zone 유연성과 단일 VM API 호환성이 높은 Flexible Orchestration이 표준입니다.

### 1.53 Hub-and-Spoke VNet Topology & UDR (Non-Transitive Peering)
- **핵심 정의**: 공유 보안/연결 리소스(Firewall, ExpressRoute, Bastion, DNS)를 중앙 Hub VNet에 두고 각 워크로드 Spoke VNet을 Peering으로 연결하는 엔터프라이즈 표준 토폴로지입니다.
- **동작 원리**: VNet Peering은 비전이적이므로 Spoke 간 통신과 인터넷 아웃바운드를 Hub Firewall로 강제 경유시키려면 Spoke 서브넷에 **UDR(`0.0.0.0/0` → Firewall IP)**을 부착해야 합니다.
- **실전/시험 함정**: Spoke Peering 시 `Use Remote Gateways`와 Hub의 `Allow Gateway Transit`을 빼먹으면 온프레미스 연결이 전혀 되지 않습니다.

### 1.54 Azure Virtual WAN (vWAN)
- **핵심 정의**: 전 세계 다수 Azure 리전과 수백 개 지사 SD-WAN/VPN/ExpressRoute를 Microsoft 글로벌 백본 위에서 완전 메시 자동 라우팅하는 관리형 네트워킹 서비스입니다.
- **동작 원리**: Secured Virtual Hub 내부에 Azure Firewall을 통합해 수동 UDR 관리 없이 Branch-to-Branch, Branch-to-VNet, VNet-to-VNet 보안 라우팅을 자동화합니다.
- **실전/시험 함정**: 단일 리전 2~3개 Spoke 수준에는 커스텀 Hub-Spoke가 경제적이며, 다중 리전·대규모 지사 통합 환경에서 vWAN이 빛을 발합니다.

### 1.55 Azure Private Link / Private Endpoint vs Service Endpoints
- **핵심 정의**: PaaS 리소스에 VNet 내부 **사설 IP**를 부여하는 **Private Endpoint**와, 기존 퍼블릭 IP를 유지한 채 백본 경로만 최적화하는 **Service Endpoints**의 결정적 차이입니다.
- **동작 원리**: Private Endpoint는 `privatelink.*` Private DNS 레코드를 통해 1:1 인스턴스 연결을 맺으므로 온프레미스 ExpressRoute 접근과 데이터 유출 방지를 완벽히 충족합니다.
- **실전/시험 함정**: 온프레미스에서 PaaS에 사설망으로 붙어야 하거나 타인 Storage 계정으로의 유출을 막아야 한다면 Service Endpoints는 절대 불가하며 Private Endpoint가 유일한 해답입니다.

### 1.56 Azure Application Gateway (L7 + WAF) vs Standard Load Balancer (L4)
- **핵심 정의**: 리전 VNet 내 HTTP/HTTPS 경로 라우팅·SSL 종료·WAF v2를 수행하는 **Application Gateway**와, 초저지연 L4 TCP/UDP 부하분산을 수행하는 **Standard Load Balancer**입니다.
- **동작 원리**: Front Door → Application Gateway(WAF) → 백엔드 또는 Internal Standard LB → NVA 방화벽/비HTTP 서버 구조로 계층 배치합니다.
- **실전/시험 함정**: NVA 방화벽 HA 앞단이나 비HTTP TCP/gRPC/UDP 게임 서버에는 Application Gateway(HTTP 전용)를 쓸 수 없고 Standard Load Balancer(HA Ports)를 써야 합니다.

### 1.57 ExpressRoute (Global Reach · FastPath · MACsec)
- **핵심 정의**: 인터넷을 거치지 않고 통신사 전용 회선으로 온프레미스와 Azure를 연결하는 고대역폭(최대 100Gbps)·저지연(99.95% SLA) 사설 백본 서비스입니다.
- **동작 원리**: Global Reach는 지사 간 Microsoft 백본 중계를, FastPath는 Gateway를 우회한 초저지연 VM 직접 라우팅을 제공합니다.
- **실전/시험 함정**: ExpressRoute는 기본적으로 패킷을 암호화하지 않으므로 회선 암호화 규제가 있으면 IPSec VPN over ExpressRoute 또는 MACsec(ExpressRoute Direct)을 얹어야 합니다.

### 1.58 Azure Firewall (Standard / Premium IDPS & TLS Inspection)
- **핵심 정의**: Hub VNet에 배치되어 FQDN 아웃바운드 필터링, 위협 인텔리전스 차단, **L7 TLS 복호화 검사 및 IDPS**를 수행하는 클라우드 네이티브 상태 저장 방화벽입니다.
- **동작 원리**: UDR을 통해 모든 Spoke의 East-West 및 인터넷 Egress 트래픽을 중앙 검사하며 Threat Intelligence 기반으로 악성 IP/도메인을 자동 차단합니다.
- **실전/시험 함정**: NSG/ASG는 L3/L4 IP/포트만 필터링하므로 `*.github.com` 같은 동적 IP FQDN 아웃바운드 제어와 IDPS에는 Azure Firewall이 필수입니다.

### 1.59 Network Security Group (NSG) & Application Security Group (ASG)
- **핵심 정의**: VNet 서브넷 및 NIC 경계에서 무료로 동작하는 분산 L3/L4 5-tuple 상태 저장 필터(NSG)와, VM들을 IP 대신 논리적 역할 태그로 묶는 그룹(ASG)입니다.
- **동작 원리**: `WebTier` ASG에서 `DbTier` ASG로 가는 1433 포트만 허용하는 식으로 규칙을 작성해 VM IP가 바뀌거나 오토스케일링되어도 방화벽 규칙을 유지합니다.
- **실전/시험 함정**: 동일 VNet 내 서브넷 간 기본 허용 규칙(AllowVnetInBound)을 막고 마이크로세그멘테이션을 구현하려면 명시적 Deny/Allow NSG 규칙이 필요합니다.

### 1.60 Azure DNS Private Resolver
- **핵심 정의**: 하이브리드 환경에서 온프레미스 DNS와 Azure Private DNS Zone(`privatelink.*`) 간 양방향 조건부 포워딩을 처리하는 완전 관리형 PaaS DNS 프록시입니다.
- **동작 원리**: Hub VNet의 전용 위임 서브넷(`/28` 이상)에 Inbound/Outbound Endpoint와 Forwarding Ruleset을 배치해 IaaS DNS Forwarder VM 관리를 없앱니다.
- **실전/시험 함정**: Private Endpoint를 만들고 온프레미스 DNS 포워딩을 빠뜨리면 사내 PC가 여전히 PaaS의 퍼블릭 IP로 접속을 시도해 차단됩니다.

### 1.61 Azure API Management (APIM) & AI Gateway
- **핵심 정의**: API 인증(OAuth2/JWT), 속도 제한(Rate Limit), 스키마 변환, 개발자 포털 및 Azure OpenAI 토큰(TPM) 제어를 통합하는 엔터프라이즈 API 게이트웨이입니다.
- **동작 원리**: Front Door/App Gateway 뒤에서 `Internal VNet` 모드 또는 v2 VNet Integration으로 사설 백엔드 마이크로서비스와 LLM 엔드포인트를 보호합니다.
- **실전/시험 함정**: APIM Consumption과 Basic 티어는 VNet 내부 배포를 지원하지 않으므로 사설망 백엔드 격리에는 Developer/Premium 또는 v2 티어가 필요합니다.

### 1.62 Azure DDoS Protection (Network Protection vs IP Protection)
- **핵심 정의**: L3/L4 볼류메트릭·프로토콜 DDoS 공격을 트래픽 패턴 자동 튜닝으로 완화하고 공격 시 오토스케일링 요금 보전(Cost Protection) 및 DRRT를 제공하는 방어 서비스입니다.
- **동작 원리**: VNet 전체(최대 100 IP 포함)는 **DDoS Network Protection**, 소수 공용 IP만 선별 보호할 때는 **DDoS IP Protection**으로 비용을 최적화합니다.
- **실전/시험 함정**: L7 애플리케이션 HTTP 플러딩 방어는 DDoS Protection만으로는 부족하므로 Application Gateway/Front Door WAF Rate Limiting을 반드시 결합해야 합니다.

### 1.63 Azure Bastion
- **핵심 정의**: VM에 공용 IP를 부여하거나 NSG에 `3389/22` 인바운드 포트를 열지 않고도 TLS(443)로 안전하게 RDP/SSH 관리 접속을 제공하는 관리형 PaaS 점프박스입니다.
- **동작 원리**: 전용 `AzureBastionSubnet`(`/26` 이상)에 배포되어 브라우저 HTML5 또는 네이티브 CLI 터널링을 통해 VNet 및 Peered Spoke VM에 접속합니다.
- **실전/시험 함정**: 공용 IP 없는 관리 접속과 IaaS 점프박스 VM 패치 제거가 요구되면 항상 Azure Bastion이 정답입니다.

### 1.64 Azure Migrate (Performance-Based Assessment & Dependency Analysis)
- **핵심 정의**: 온프레미스 VMware/Hyper-V/물리 서버를 에이전트리스로 탐색해 실제 사용률 기반 Right-sizing(성능 기반 평가)과 서버 간 통신 종속성을 매핑하는 통합 이관 허브입니다.
- **동작 원리**: 1~4주 피크 사용률 수집 후 과대 할당된 온프레미스 스펙을 줄여(Right-sizing) 최적 Azure VM/PaaS SKU를 추천하고 Migration Wave를 구성합니다.
- **실전/시험 함정**: As-is 스펙 그대로 이관하면 클라우드 비용이 폭증하므로 반드시 Performance-based Assessment와 Dependency Analysis를 선행해야 합니다.

### 1.65 Migration 7 Rs (Rehost · Refactor · Rearchitect · Replace · Retire)
- **핵심 정의**: 비즈니스 마감일과 현대화 ROI에 따라 워크로드별 이관 방식을 분류하는 CAF 프레임워크(Rehost, Replatform/Refactor, Rearchitect, Rebuild, Replace, Retire, Retain)입니다.
- **동작 원리**: 긴급 DC 철수는 코드 수정 없는 Rehost로, 최소 변경 PaaS 최적화는 Refactor/Replatform으로, 핵심 경쟁력 앱은 Rearchitect로 이원화합니다.
- **실전/시험 함정**: 데이터센터 종료 마감일이 3개월 남은 상황에서 수백 개 레거시 앱을 마이크로서비스 Rearchitect로 계획하면 일정 파산에 이릅니다.

### 1.66 Azure Database Migration Service (DMS) Online Migration
- **핵심 정의**: 온프레미스 SQL/PostgreSQL/MySQL/MongoDB를 Azure PaaS DB로 최소 다운타임(CDC 연속 동기화) 또는 오프라인으로 이관하는 관리형 서비스입니다.
- **동작 원리**: 사전 스키마 호환성 검사(DMA/Azure Migrate) 후 초기 풀 백업을 복원하고, 변경 데이터 캡처(CDC)로 최신 트랜잭션을 따라잡은 뒤 수 분 내 컷오버합니다.
- **실전/시험 함정**: 24×7 무중단 프로덕션 대용량 DB 이관 시 Offline Backup/Restore 방식은 수십 시간 다운타임을 유발하므로 반드시 DMS Online(CDC) 모드를 선택합니다.

### 1.67 Azure Data Box vs AzCopy / Storage Mover
- **핵심 정의**: 네트워크 대역폭 한계를 우회해 수십 TB~PB 데이터를 물리 암호화 장비 배송으로 이관하는 **Data Box**와, 온라인 고속 전송 도구인 **AzCopy / Storage Mover**의 구분입니다.
- **동작 원리**: 100Mbps 회선으로 50~80TB를 온라인 전송하면 1~2개월이 걸려 업무망이 마비되므로 오프라인 Data Box(Disk/Box/Heavy)로 1~2주 내 시딩 후 증분만 온라인 동기화합니다.
- **실전/시험 함정**: 대역폭 대비 전송 소요 시간이 1주 이상 걸리는 초기 대량 적재 문제는 항상 Azure Data Box가 정답입니다.

### 1.68 Azure Deployment Stacks
- **핵심 정의**: 여러 리소스 그룹이나 구독에 걸친 Bicep/ARM 리소스 집합의 생성·업데이트·미사용 리소스 자동 정리(Detach/Delete) 및 삭제 보호를 단일 단위로 관리하는 수명주기 기능입니다.
- **동작 원리**: 템플릿에서 특정 리소스를 제거하고 배포하면 Deployment Stack이 고아 리소스(Orphaned Resources)를 자동 삭제하고 `denySettings`로 수동 변경을 막습니다.
- **실전/시험 함정**: 일반 증분 모드(`Incremental`) ARM 배포만으로는 코드에서 삭제한 리소스가 클라우드에 그대로 방치되지만 Deployment Stacks는 이를 자동 정리합니다.

### 1.69 Azure Verified Modules (AVM) & Bicep `what-if`
- **핵심 정의**: Microsoft가 Well-Architected 기준으로 공식 검증·유지보수하는 표준 IaC(Bicep/Terraform) 모듈 라이브러리와 배포 전 변경 미리보기(`what-if`) 기능입니다.
- **동작 원리**: CI/CD 파이프라인에서 `az deployment group what-if`로 의도치 않은 리소스 삭제·교체 여부를 사전 검토한 뒤 OIDC Workload Identity로 안전 배포합니다.
- **실전/시험 함정**: Bicep은 Azure 네이티브 Zero-day 리소스 지원과 State 파일 불필요가 장점이고, 멀티클라우드 통합 State 관리에는 Terraform이 유리합니다.

### 1.70 Azure Kubernetes Service (AKS) Automatic & Karpenter (NAP)
- **핵심 정의**: 클러스터 노드 프로비저닝(Karpenter 기반 Node Autoprovisioning), OS 패치, 보안 기본값, Ingress/모니터링 애드온을 자동 관리해 운영 부담을 대폭 낮춘 AKS 최신 아키텍처입니다.
- **동작 원리**: 파드 스케줄링 요청(`Pending`)에 맞춰 가장 비용 효율적인 VM SKU(Spot 포함)를 즉시 프로비저닝하고 유휴 노드를 자동 통합 축소합니다.
- **실전/시험 함정**: 노드 OS 패치나 복잡한 VMSS 수동 풀 관리를 줄이면서도 K8s API 풀 제어권이 필요할 때 표준 수동 AKS 대신 AKS Automatic / NAP가 최적입니다.
