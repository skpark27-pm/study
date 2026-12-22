# Domain 4: Design Infrastructure Solutions (35%)

> **AZ-305 Domain 4**는 전체 시험에서 가장 비중이 높은 **35% 핵심 영역**으로, ① 워크로드별 최적 컴퓨팅 플랫폼 선택(VMSS/App Service/Container Apps/AKS/Functions), ② 엔터프라이즈 Hub-Spoke·vWAN·Private Link·Firewall·DNS 네트워킹, ③ 그리고 Azure Migrate & 7 Rs 대규모 클라우드 마이그레이션 설계를 총망라합니다.

<figure class="textbook-figure">
  <img src="images/01_azure_landing_zone_governance.svg" alt="Azure Landing Zone: Governance, Identity, Hub-Spoke & Private Link" />
  <figcaption><strong>[그림 1]</strong> Azure 인프라 핵심 토폴로지 — Hub-Spoke / Virtual WAN, Azure Firewall, Private Link, Front Door vs App Gateway, 컴퓨팅 플랫폼 계층</figcaption>
</figure>

---

## 1. Azure 컴퓨팅 플랫폼 아키텍처 선택 트리

AZ-305에서 가장 빈번히 출제되는 의사결정 중 하나는 **"이 애플리케이션을 어디에 호스팅할 것인가?"**입니다. 정답은 항상 **제어권 vs 운영 오버헤드 vs 비용/확장성** 트레이드오프에 달려 있습니다.

### 1.1 컴퓨팅 5대 플랫폼 정밀 의사결정 매트릭스

| 서비스 | 제어 수준 | Scale-to-Zero | 사설망(VNet) 격리 | 최적 아키텍처 선택 조건 |
| :--- | :--- | :--- | :--- | :--- |
| **Azure Container Apps (ACA)** | 관리형 서버리스 K8s (제어평면 비노출) | ✅ (HTTP/KEDA) | ✅ (Dedicated / Consumption Workload Profiles) | **K8s 운영/업그레이드 없이** 마이크로서비스·Dapr·KEDA 이벤트 워커·AI 에이전트 실행 시 **최우선 권장** |
| **Azure Kubernetes Service (AKS)** | **완전 K8s API 제어** (CRD, DaemonSet, CNI, GPU) | ✅ (KEDA + Node Autoprovisioning) | ✅ (Azure CNI Overlay / Cilium / Private Cluster) | 커스텀 CRD, eBPF/Cilium 보안, Service Mesh, 다중 팀 플랫폼 엔지니어링, 클라우드 이식성 필수 시 |
| **Azure App Service** | 관리형 웹/API PaaS (코드 또는 단일/Compose 컨테이너) | ❌ (최소 1인스턴스) | ✅ (`Premium v3` VNet Integration + Private Endpoint) / `ASE v3` | 전통 REST API·웹 앱(.NET/Java/Node/Python), **최소 운영 오버헤드**, 슬롯 배포(Blue-Green) |
| **Azure Functions** | FaaS 이벤트 드리븐 | ✅ (Consumption / Flex) | ✅ (`Flex Consumption`, `Premium EP`, `Dedicated`) | 단기 이벤트 처리(Queue/Blob/Timer), 상태 유지 오케스트레이션(**Durable Functions**) |
| **VM Scale Sets (VMSS Flexible)** | **전체 OS/커널 IaaS 제어** | ❌ (최소 0대 수동 가능) | ✅ (네이티브 NIC/VNet) | OS/레지스트리 제어 필수 레거시 앱, GPU/HPC, **Confidential Computing VM (TEE)** |

### 1.2 App Service VNet Integration vs ASE v3 & Functions 호스팅 플랜

* **App Service 사설망 통신 함정**:
  - **인바운드 차단 (클라이언트 → App Service)**: **Private Endpoint** 활성화 시 공용 인터넷 인바운드가 닫히고 VNet 사설 IP로만 접속됩니다.
  - **아웃바운드 사설 접근 (App Service → 사설 SQL/Storage)**: **Regional VNet Integration**을 켜야 App Service가 VNet 내부로 트래픽을 내보내 Private Endpoint로 보호된 DB에 접속 가능합니다.
  - **App Service Environment v3 (ASE v3)**: 위 두 가지를 `Premium v3`로 조합하면 되는데 왜 비싼 `ASE v3`가 존재할까요? 오직 **물리적 단일 테넌트 호스트 격리, 초고밀도 스케일(100+ 인스턴스), 고정 전용 VNet 내부 스탬프 규제가 필수인 금융/국방 워크로드**에만 사용합니다. 단순 VNet 통신만 필요하다면 **`App Service Premium v3 + VNet Integration + Private Endpoint`**가 정답입니다!
* **Azure Functions 호스팅 4대 플랜**:
  - **Consumption**: 완전 종량제, 최대 10분 실행, 콜드 스타트 있음, **VNet Integration 미지원**.
  - **Flex Consumption (신규 표준)**: Consumption처럼 유휴 시 비용 0 + 빠른 탄력 확장되면서 **VNet 사설망 연동, 인스턴스 메모리 선택, Always Ready 인스턴스(콜드 스타트 방지)**까지 지원!
  - **Premium (Elastic Premium)**: 상시 워밍된 인스턴스 유지(콜드 스타트 0), 무제한 실행 시간(기본 30~60분 이상), VNet 연동.
  - **Durable Functions**: 서버리스 환경에서 **Function Chaining, Fan-out/Fan-in, Human Approval 대기(며칠~수주)** 같은 Stateful 워크플로우를 VM 없이 구현할 때의 유일한 서버리스 해법.

---

## 2. 엔터프라이즈 네트워킹 토폴로지 & 하이브리드 연결

### 2.1 Hub-and-Spoke VNet Topology vs Azure Virtual WAN (vWAN)

```
 [온프레미스 DC] ══ ExpressRoute / IPSec VPN ══▶ [ Hub VNet (Connectivity Sub) ]
                                                  │  • Azure Firewall Premium (IDPS/TLS)
                                                  │  • ExpressRoute / VPN Gateway
                                                  │  • Azure DNS Private Resolver
                                                  │  • Azure Bastion
                        ┌─────────────────────────┴─────────────────────────┐
              VNet Peering (Gateway Transit)                      VNet Peering (Gateway Transit)
                        ▼                                                   ▼
            [ Spoke 1: App Workload ]                           [ Spoke 2: Data / AKS ]
            • UDR: 0.0.0.0/0 → Hub Firewall                     • UDR: 0.0.0.0/0 → Hub Firewall
            • Private Endpoint 서브넷                            • AKS CNI Overlay 서브넷
```

* **VNet Peering의 비전이성(Non-Transitive) 규칙**: Spoke 1과 Spoke 2를 각각 Hub와 Peering하더라도 Spoke 1이 자동으로 Spoke 2와 직접 통신하거나 온프레미스 Gateway를 쓰지 못합니다.
  1. 온프레미스 Gateway 공유: Hub Peering에 **`Allow Gateway Transit`**, Spoke Peering에 **`Use Remote Gateways`** 체크 필수.
  2. Spoke 간 East-West 트래픽 및 인터넷 Egress 검사: Spoke 서브넷에 **User-Defined Route (UDR)**로 `0.0.0.0/0` 및 타 Spoke CIDR의 Next Hop을 **Hub의 `Azure Firewall` 사설 IP (Virtual Appliance)**로 강제 라우팅해야 합니다.
* **Azure Virtual WAN (vWAN) 선택 시점**: 1~3개 리전의 Hub-Spoke는 수동 관리가 가능하지만, **전 세계 다수 리전 + 수십~수백 개 지사 SD-WAN/VPN + ExpressRoute 간의 Any-to-Any 자동 메시 라우팅**이 필요하면 관리형 **Azure Virtual WAN (Secured Virtual Hub)**을 채택합니다.

### 2.2 Azure Private Link / Private Endpoint vs Service Endpoints (단골 최고 난도!)

| 비교 항목 | **Azure Service Endpoints** | **Azure Private Endpoint (Private Link)** |
| :--- | :--- | :--- |
| **할당 IP 유형** | PaaS의 **기존 퍼블릭 IP 유지** (백본 라우팅만 최적화) | **고객 VNet 내부의 실제 사설 IP(`10.x.x.x`)** 직접 할당 |
| **온프레미스 접근 (ER/VPN)** | ❌ **불가능!** (온프레미스에서 PaaS 퍼블릭 IP로 직접 못 들어옴) | ✅ **가능!** (ExpressRoute/VPN을 통해 사내에서 사설 IP로 직접 접속) |
| **데이터 유출(Exfiltration) 방지** | ❌ 불완전 (같은 리전 내 공격자 개인 Storage 계정으로도 쓰기 가능) | ✅ **완벽 차단** (오직 승인된 특정 리소스 인스턴스 1개에만 연결) |
| **DNS 요구사항** | 불필요 (기존 퍼블릭 DNS 그대로 해석) | **Private DNS Zone (`privatelink.*`) 연동 필수** |
| **비용** | 무료 | 시간당 요금 + GB당 데이터 처리 요금 소액 과금 |

> **🎯 실전/시험 함정**: "온프레미스 서버가 ExpressRoute를 통해 공용 인터넷을 거치지 않고 Azure SQL / Storage에 **사설 IP로** 접근해야 한다" → **`Service Endpoints`는 온프레미스 접근이 불가능하므로 100% 오답! 반드시 `Azure Private Endpoint` + `Private DNS Zone` + `Azure DNS Private Resolver` 조합**이 정답입니다.

### 2.3 로드 밸런싱 4대 서비스 결정 트리 (Front Door · App Gateway · Standard LB · Traffic Manager)

| 서비스 | 범위 | 계층 | 핵심 차별화 기능 & 최적 위치 |
| :--- | :--- | :--- | :--- |
| **Azure Front Door** | 글로벌 (Anycast) | **L7 (HTTP/S)** | 글로벌 WAF, SSL 오프로딩, URL 캐싱, **초 단위 다중 리전 무중단 페일오버**, Private Link 오리진 |
| **Azure Traffic Manager** | 글로벌 | **DNS** | 비HTTP(TCP/UDP/RDP) 리전 라우팅, **단 DNS TTL 캐싱 지연 존재** |
| **Azure Application Gateway** | 단일 리전 | **L7 (HTTP/S)** | VNet 내부 배치, 리전 **WAF v2**, AKS Ingress Controller(**AGIC**), 쿠키 기반 세션 어피니티, SSL 종료 |
| **Azure Load Balancer (Standard)** | 단일 리전 (Zone-Redundant) | **L4 (TCP/UDP)** | **마이크로초 초저지연, 초당 수백만 플로우**, 비HTTP(게임/DB/NVA 방화벽 앞단 HA Ports) 부하분산 |

```bash
# [Lab 4.1] Azure CLI로 Private Endpoint + Private DNS Zone Group 연결 검증 패턴
az network private-endpoint create \
  --name pe-sql-orders-prod \
  --resource-group rg-app-prod \
  --vnet-name vnet-spoke-app \
  --subnet snet-private-endpoints \
  --private-connection-resource-id "$SQL_SERVER_ID" \
  --group-id sqlServer \
  --connection-name conn-sql-orders

az network private-endpoint dns-zone-group create \
  --resource-group rg-app-prod \
  --endpoint-name pe-sql-orders-prod \
  --name default \
  --private-dns-zone "$PRIVATE_DNS_ZONE_ID" \
  --zone-name privatelink.database.windows.net
```

### 2.4 ExpressRoute (Global Reach · FastPath · MACsec) vs VPN Gateway

* **ExpressRoute**: 온프레미스와 Azure 엣지 라우터(MSEE) 간 통신사 전용 회선(50Mbps ~ 100Gbps, **99.95% SLA**).
  - **Microsoft Peering vs Private Peering**: Azure VNet 내 사설 리소스(VM, Private Endpoint) 접근은 **Private Peering**, Microsoft 365 / Public SaaS 접근(예외적 승인)은 **Microsoft Peering**.
  - **ExpressRoute Global Reach**: 전 세계 여러 지사(예: 서울 지사 ↔ 런던 지사)의 온프레미스 회선이 Azure Microsoft 글로벌 백본을 통해 지사 간 직접 통신.
  - **ExpressRoute FastPath**: 대용량 트래픽이 Virtual Network Gateway를 우회하여 온프레미스에서 VNet 내 VM으로 직접 패킷을 꽂아 지연과 Gateway 병목 제거.
  - **암호화 주의**: ExpressRoute 자체는 **전용 사설 회선이지만 기본적으로 IP 패킷 암호화를 하지 않습니다!** 규제상 회선 암호화가 필수라면 **MACsec(ExpressRoute Direct)** 또는 **IPSec VPN over ExpressRoute**를 결합해야 합니다.
* **고가용성 권장**: 단일 ExpressRoute Peering Location 장애(자연재해/통신사 작업)를 대비해 **2개 이상 Peering Location 이중화** 또는 **Site-to-Site VPN Failover 백업 경로**를 반드시 설계합니다.

---

## 3. 네트워크 보안 · 하이브리드 DNS · API Gateway

### 3.1 NSG/ASG vs Azure Firewall Premium

* **NSG (Network Security Group) + ASG (Application Security Group)**: 서브넷/NIC 수준 상태 저장(Stateful) **L3/L4 5-tuple** 필터링. 추가 비용 0원. **ASG**를 쓰면 IP 목록 대신 `WebTier`, `DbTier` 같은 논리적 태그로 규칙을 작성해 오토스케일링 시에도 방화벽 규칙 유지보수가 불필요합니다.
* **Azure Firewall (Standard / Premium)**: Hub VNet 중앙에 배치하는 완전 관리형 클라우드 네이티브 방화벽.
  - NSG가 못 하는 **FQDN 기반 아웃바운드 필터링**(예: AKS 노드가 `*.ubuntu.com`, `mcr.microsoft.com`만 나가도록 허용), **위협 인텔리전스 차단**, **Premium SKU의 TLS Inspection(암호화 트래픽 복호화 검사) + IDPS(침입 탐지/방지)** 수행.

### 3.2 Azure DNS Private Resolver (하이브리드 이름 해석의 완성)

과거에는 온프레미스 서버가 Azure `privatelink.database.windows.net` 주소를 해석하려면 Hub VNet에 2대의 Windows/BIND DNS Forwarder VM을 띄워 IaaS 패치와 가용성을 수동 관리해야 했습니다.
현행 AZ-305 정석 해법은 완전 관리형 PaaS인 **Azure DNS Private Resolver**입니다:
* **Inbound Endpoint** (전용 `/28` 위임 서브넷): 온프레미스 DNS 서버가 `*.database.windows.net` 조건부 포워딩을 보내면 Azure Private DNS Zone의 사설 IP(`10.x.x.x`)를 응답.
* **Outbound Endpoint + DNS Forwarding Ruleset**: Azure 내 VM/앱이 사내 `corp.internal` 도메인을 조회할 때 온프레미스 AD/DNS 서버로 안전하게 포워딩.

### 3.3 Azure API Management (APIM) & AI Gateway / DDoS / Bastion

* **Azure API Management (APIM)**: JWT/OAuth2 검증, Rate Limiting/Quota, OpenAPI 버전 관리, 레거시 XML→JSON 변환, 그리고 **Azure OpenAI 토큰 할당량(TPM) 제어 및 시맨틱 캐싱(AI Gateway)** 담당. 사설 백엔드/VNet 내부 전용 격리에는 **Developer/Premium 또는 v2(Standard v2/Premium v2 VNet Integration)** 티어가 필요합니다(Consumption/Basic은 VNet 미지원).
* **DDoS Protection (`Network Protection` vs `IP Protection`)**:
  - `DDoS Network Protection`: VNet 내 모든 공용 IP 일괄 보호(월 고정료 + 100개 공용 IP 포함), **DDoS Rapid Response(DRRT) 전문가 지원** 및 **공격으로 인한 스케일아웃 비용 보호(Cost Protection)** 제공.
  - `DDoS IP Protection`: 보호할 소수 공용 IP만 선택해 IP당 과금(소규모 워크로드 비용 절감).
* **Azure Bastion**: VM에 공용 IP와 `3389/22` 인바운드를 일절 열지 않고 Azure Portal(HTML5 TLS 443) 또는 네이티브 SSH/RDP 클라이언트로 안전하게 관리 접속하는 완전 관리형 점프박스 PaaS.

---

## 4. 대규모 마이그레이션 (Azure Migrate · 7 Rs · DMS · Data Box)

### 4.1 Azure Migrate 4단계 & Performance-Based Assessment

1. **Discovery (에이전트리스 어플라이언스)**: VMware vCenter, Hyper-V, 물리 서버에 경량 어플라이언스를 배포해 사양 및 성능 메트릭 수집.
2. **Dependency Analysis**: 에이전트리스 또는 서비스 맵 기반으로 **"웹 서버 10번이 DB 서버 3번 포트 1433과 통신한다"**는 프로세스 종속성 그래프를 그려, 함께 이동해야 하는 **Migration Wave** 그룹을 도출(일부만 옮겨서 장애 나는 사고 방지).
3. **Assessment (평가)**:
   - **As-is (On-premises)** 평가: 온프레미스의 과대 할당된 vCPU/RAM을 그대로 견적 내어 클라우드 요금이 2배 폭증하는 안티패턴.
   - **Performance-based (성능 기반)** 평가 (**정답 패턴**): 1~4주 실제 CPU/RAM/IOPS 사용률 백분위수(예: 95th percentile)를 분석해 적정 크기(Right-sizing) VM SKU 및 PaaS(App Service / Azure SQL) 전환 비용을 정확히 산출.

### 4.2 Migration 7 Rs 전략 선택 기준

| 전략 | 정의 | 언제 선택하는가 (시험 시나리오) |
| :--- | :--- | :--- |
| **Rehost (Lift & Shift)** | 코드 변경 없이 VM을 그대로 Azure VM으로 복제 이관 | **데이터센터 임대 만료 임박(3~6개월 내 빠른 탈출)**, 레거시 앱 |
| **Replatform / Refactor** | 최소한의 구성 변경으로 **PaaS(App Service, SQL MI, AKS)**에 안착 | 코드 전면 재작성 여유는 없으나 OS 패치·HA 운영 부담을 줄이고 싶을 때 |
| **Rearchitect** | 클라우드 네이티브(마이크로서비스, Serverless, Cosmos DB)로 분해·재설계 | 급격한 확장성, 글로벌 분산, 빠른 CI/CD 출시 속도가 핵심인 핵심 수익 앱 |
| **Rebuild** | 처음부터 PaaS/Serverless로 신규 작성 | 유지보수가 불가능한 노후 델파이/COBOL 레거시 대체 |
| **Replace** | 자체 호스팅을 버리고 상용 **SaaS**(Dynamics 365, M365, Workday) 도입 | 차별화 가치가 없는 CRM/HR/이메일 같은 범용 백오피스 시스템 |
| **Retire / Retain** | 불필요 좀비 서버 폐기(Retire) 또는 규제·지연 요건으로 온프레미스 유지(Retain) | 미사용 서버 정리 및 공장 설비 제어기(OT) 등 초저지연 로컬 잔류 |

### 4.3 Azure Database Migration Service (DMS) & 대용량 데이터 전송 (Data Box)

* **DB 이관 (DMA/Assessment + DMS)**:
  - 이관 전 **Azure Migrate DB Assessment / Data Migration Assistant**로 스키마 호환성 결함(예: SQL MI 미지원 기능)을 먼저 점검합니다.
  - 중단 허용 시 **Offline Migration**, 24×7 무중단 서비스는 초기 풀 적재 후 변경분을 지속 복제(**CDC / Log Shipping**)하다가 수 분 내 컷오버하는 **Online Migration**을 선택합니다.
* **온라인(AzCopy / Storage Mover) vs 오프라인(Azure Data Box)**:
  - 네트워크 전송 시간이 1주 이상 걸리거나 업무망 회선을 마비시킬 수 있는 **수십 TB ~ 수 PB** 대량 초기 적재(예: 100Mbps 회선으로 50TB 전송 시 약 46일+ 소요)에는 암호화된 물리 디스크/어플라이언스인 **Azure Data Box (Disk 8TB×5 / Data Box 80TB / Data Box Heavy 770TB)**를 배송받아 오프라인 이관하고, 이후 증분 변경분만 **AzCopy** 또는 관리형 **Azure Storage Mover**로 동기화합니다.

### 4.4 [실전 아키텍처 랩] Hub-Spoke UDR + AKS Private Cluster + DNS Private Resolver 설계

대규모 AZ-305 인프라 아키텍처 Case Study에서는 개별 리소스가 아니라 **Zero Trust 네트워크 경로 전체**를 조립해야 합니다.

```bicep
// [Lab 4.2] Spoke VNet에서 모든 아웃바운드 및 East-West 트래픽을 Hub Azure Firewall로 강제 라우팅하는 UDR
resource spokeRouteTable 'Microsoft.Network/routeTables@2023-11-01' = {
  name: 'rt-spoke-app-to-hub-fw'
  location: resourceGroup().location
  properties: {
    disableBgpRoutePropagation: true   // ExpressRoute/VPN BGP 기본 경로가 Firewall을 우회하지 못하게 차단!
    routes: [
      {
        name: 'route-all-to-hub-firewall'
        properties: {
          addressPrefix: '0.0.0.0/0'
          nextHopType: 'VirtualAppliance'
          nextHopIpAddress: '10.100.1.4' // Hub VNet 내 Azure Firewall 사설 IP
        }
      }
    ]
  }
}
```

* **비대칭 라우팅(Asymmetric Routing) 주의**:
  - `disableBgpRoutePropagation: true`를 설정할 때 만약 Hub에 `GatewaySubnet`이 있다면 `GatewaySubnet` 자체의 UDR에는 `disableBgpRoutePropagation: false`를 유지해야 온프레미스 BGP 경로를 학습할 수 있습니다! 반면 **Spoke 서브넷**에서 모든 트래픽이 Azure Firewall을 반드시 거치도록 강제할 때는 Spoke UDR에 `disableBgpRoutePropagation: true`와 함께 `0.0.0.0/0 → Firewall IP`를 설정해 온프레미스 트래픽까지 방화벽 검사를 통과하게 만듭니다.
* **Azure Front Door → Application Gateway / App Service 우회 차단(Origin Lock-down)**:
  - 글로벌 L7 엣지인 Front Door 뒤의 리전 Application Gateway나 App Service가 공용 인터넷에서 직접 공격당하지 않으려면 ① **Private Link Origin**(Front Door Premium → 백엔드 Private Endpoint 직결 — **최선!**), 또는 ② **Service Tag `AzureFrontDoor.Backend` + `X-Azure-FDID` 헤더 매칭**으로 타인 Front Door 테넌트의 우회 접속까지 차단해야 합니다.

#### 엔터프라이즈 인프라 아키텍처 트레이드오프 최종 점검표

| 요구사항 | 잘못된 선택 (함정) | AZ-305 최적 아키텍처 |
| :--- | :--- | :--- |
| **전 세계 15개 리전 + 80개 지사 SD-WAN/ExpressRoute 풀 메시 자동 라우팅** | 수동 VNet Peering + UDR | **Azure Virtual WAN (Secured Virtual Hub)** |
| **K8s 운영/업그레이드 없이 Dapr 사이드카 + KEDA 스케일투제로 컨테이너 실행** | 수동 AKS 클러스터 | **Azure Container Apps (ACA)** |
| **비HTTP TCP/UDP 게임 서버 초저지연 L4 부하분산 (99.99% AZ)** | Application Gateway | **Azure Load Balancer (Standard, Zone-Redundant)** |
| **PaaS Azure OpenAI 토큰 할당량(TPM) 제한 + OAuth2/JWT 검증 + 사설망 격리** | Front Door WAF 단독 | **Azure API Management (Internal VNet / v2 VNet Integration)** |
| **온프레미스 VMware 300대를 실제 피크 사용률 기반 적정 SKU로 산정 및 종속성 그룹화** | As-is 엑셀 스펙 산정 | **Azure Migrate (Performance-based Assessment + Dependency Analysis)** |

---

## 5. Domain 4 실전 시험 함정 Top 5 요약

1. **"App Service에서 VNet 내 Private Endpoint로 보호된 SQL DB에 연결하고 외부 인터넷 인바운드를 차단하라 (최소 비용)"** → `ASE v3`가 아니라 **`App Service Premium v3 + Regional VNet Integration (아웃바운드) + Private Endpoint (인바운드)`**입니다.
2. **"온프레미스 서버가 ExpressRoute를 통해 Azure Storage에 사설 IP로 접근해야 한다"** → `Service Endpoints`는 온프레미스에서 접근 불가! **`Private Endpoint` + `Azure DNS Private Resolver`**가 정답입니다.
3. **"두 Spoke VNet이 Hub의 Azure Firewall을 거쳐 서로 통신해야 한다"** → VNet Peering만으로는 비전이적이므로 통신 불가! 각 Spoke 서브넷에 **`UDR (0.0.0.0/0 & 상대 Spoke → Hub Firewall IP)`**을 연결해야 합니다.
4. **"Azure Functions에서 VNet 연동이 필요하며 유휴 비용을 최소화하고 싶다"** → 일반 `Consumption`은 VNet 미지원! **`Flex Consumption` (또는 `Premium EP`)** 플랜이 정답입니다.
5. **"100Mbps 회선 지사에서 80TB 영상 아카이브를 2주 내에 Azure Blob으로 이관하라"** → 온라인 `AzCopy`로는 두 달 이상 소요! 오프라인 **`Azure Data Box`**가 정답입니다.

---

## 6. 공식 문서 레퍼런스
- [Azure Compute Decision Tree (AKS vs ACA vs App Service vs Functions)](https://learn.microsoft.com/en-us/azure/architecture/guide/technology-choices/compute-decision-tree)
- [Hub-Spoke Network Topology & Azure Virtual WAN](https://learn.microsoft.com/en-us/azure/architecture/networking/architecture/hub-spoke)
- [Azure Private Link & DNS Private Resolver Architecture](https://learn.microsoft.com/en-us/azure/dns/dns-private-resolver-overview)
- [Azure Migrate Assessment & Cloud Adoption Migration Guide](https://learn.microsoft.com/en-us/azure/migrate/migrate-services-overview)
