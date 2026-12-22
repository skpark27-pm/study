# 🌐 Domain 1: 리소스 계층 · 글로벌 네트워킹 · 보안 경계 (25%)

> **핵심 목표**: Google Cloud의 가장 큰 차별점인 **Global VPC · Shared VPC · VPC Service Controls · Cloud Armor · IAP · Cloud Interconnect/HA VPN · Workload Identity Federation** 을 깊이 이해하고 엔터프라이즈 랜딩존을 설계합니다.

<figure class="textbook-figure">
  <img src="./assets/images/02_gcp_global_vpc_security.svg" alt="GCP 글로벌 VPC, Shared VPC, VPC Service Controls 및 하이브리드 네트워킹" />
  <figcaption><strong>[그림 2]</strong> GCP 글로벌 VPC, Shared VPC(Host/Service Project), VPC Service Controls 보안 경계 및 Cloud Interconnect 하이브리드 아키텍처</figcaption>
</figure>

---

## 1. 리소스 계층(Resource Hierarchy) & Organization Policy

```
[Organization (example.com)] ── Organization Policy (전사 가드레일: 리전 제한, 외부 IP 금지)
       │
       ├── [Folder: Shared-Infra] ──▶ [Host Project (Shared VPC)]
       │
       ├── [Folder: Production]   ──▶ [Service Project A (GKE)] / [Service Project B (BigQuery)]
       │
       └── [Folder: Non-Prod]     ──▶ [Sandbox / Dev Projects]
```

* **정책 평가 원칙**:
  1. **IAM Allow 정책은 누적(Additive) 하향 상속**: 상위 Folder에서 부여한 `roles/viewer`는 하위 모든 Project에 자동 상속되므로 **최소 권한 원칙상 상위 레벨에는 필수 관리자 외 일반 역할을 주지 않습니다.**
  2. **IAM Deny Policies**: `Allow` 정책보다 항상 우선하며, 특정 Principal이 조직 내 어디서든 위험한 작업(예: 키 생성, 감사 로그 삭제)을 못 하도록 차단합니다.
  3. **Organization Policy Constraints**: boolean/list 제약조건으로 `constraints/compute.vmExternalIpAccess`(VM 공인 IP 차단), `constraints/gcp.resourceLocations`(리전 거주지 제한: `in:asia-locations`), `constraints/iam.disableServiceAccountKeyCreation`(JSON 키 발급 원천 차단!)을 강제합니다.

> **🎯 실전/시험 함정**: "개별 프로젝트의 `Owner` 역할 보유자가 VM에 공인 IP를 붙이거나 미국 리전에 버킷을 생성하지 못하도록 강제하라" → 프로젝트 Owner라도 우회할 수 없는 **Organization Policy (`compute.vmExternalIpAccess`, `gcp.resourceLocations`)** 가 정답입니다!

---

## 2. Global VPC · Shared VPC · VPC Peering · NCC

### 2.1 Global VPC vs AWS Regional VPC
- GCP VPC는 **글로벌 리소스**이고, **Subnet만 리전(Regional) 리소스**입니다.
- 서울(`asia-northeast3`: `10.10.0.0/20`)과 미국(`us-central1`: `10.20.0.0/20`) 서브넷이 같은 VPC 안에 있으면 별도의 Peering이나 TGW 없이도 Google 글로벌 광백본을 통해 사설 IP로 직접 통신합니다.
- **Firewall Rules**: GCP 방화벽은 **Stateful(상태 저장)** 이며 VPC 레벨에 정의되지만 실제 적용은 인스턴스 레벨(Network Tags 또는 **Service Account 기반** — 보안상 SA 기반 권장!)로 동작합니다.

### 2.2 Shared VPC vs VPC Network Peering vs NCC

| 연결 아키텍처 | 관리 주체 및 경계 | 전이성(Transitive) | 대표 선택 시나리오 |
| :--- | :--- | :---: | :--- |
| **Shared VPC** | 중앙 네트워크 팀(**Host Project**)이 VPC·서브넷·방화벽 소유, 앱 팀(**Service Project**)이 서브넷 공유 사용 | 단일 VPC 내부 통신 | **같은 Organization 내 엔터프라이즈 표준** (중앙 보안 통제 + 팀별 과금/쿼터 분리) |
| **VPC Network Peering** | 서로 독립된 VPC 2개 연결 (**다른 Organization 간에도 가능**) | **비전이적 (Non-Transitive)** | 파트너사/인수 자회사 등 **서로 다른 Org 간** 1:1 연결 |
| **Network Connectivity Center (NCC)** | 허브-스포크 글로벌 오케스트레이터 | **허브 기반 Spoke 간 전이 통신 지원** | 10개 이상 다수 VPC·Interconnect·HA VPN을 허브로 통합 |

---

## 3. 하이브리드 네트워킹: Interconnect vs HA VPN & Private Connectivity

### 3.1 Cloud Interconnect & HA VPN 선택 매트릭스

| 연결 방식 | 대역폭 | SLA | 암호화 여부 | 핵심 선택 기준 |
| :--- | :---: | :---: | :---: | :--- |
| **Dedicated Interconnect** | 10 / 100 Gbps (Link Aggregation) | 99.9% / **99.99% (2 Metro × 2 연결)** | 평문 (MACsec/IPsec 별도) | 코로케이션 시설 입주 + 대용량 초저지연(금융·대규모 데이터) |
| **Partner Interconnect** | 50 Mbps ~ 50 Gbps | 99.9% / 99.99% | 평문 (MACsec/IPsec 별도) | 코로케이션 없이 통신사(KT/SKT/Megaport 등) 경유 직결 |
| **HA VPN** | 터널당 최대 3 Gbps (다중 터널 확장) | **99.99% (2 인터페이스 + BGP)** | **기본 IPsec 암호화** | 빠르고 저렴한 구축, 공용 인터넷 경유, 암호화 필수 |

* **Private Google Access (PGA)**: 공인 IP 없는 프라이빗 VM이 `199.36.153.8/30` (`private.googleapis.com`) 또는 `199.36.153.4/30` (`restricted.googleapis.com` — **VPC-SC 준수 API 전용!**)을 통해 Google API에 접속.
* **Private Service Connect (PSC)**: Google 관리형 서비스(Cloud SQL, AlloyDB)나 타사 SaaS를 내 VPC 내부 사설 IP 엔드포인트로 끌어와 **CIDR 충돌 없이** 안전하게 연결.

---

## 4. 제로 트러스트 보안: VPC-SC · Cloud Armor · IAP · Workload Identity

1. **VPC Service Controls (VPC-SC)**: BigQuery, Cloud Storage, Vertex AI 등 관리형 데이터 서비스 주변에 **Security Perimeter**를 둘러 데이터 유출(Data Exfiltration)을 막습니다.
   - 예: 공격자가 권한 있는 Service Account 키를 훔쳐 외부 개인 프로젝트의 GCS 버킷으로 `gcloud storage cp`를 실행해도 VPC-SC 경계 위반으로 API 단에서 즉시 차단됩니다.
2. **Identity-Aware Proxy (IAP)**: VPN 서버 운영 없이 Google 계정(SSO) + 디바이스 신뢰 상태(BeyondCorp)를 검증해 사내 HTTPS 웹 앱과 프라이빗 VM SSH(`gcloud compute ssh --tunnel-through-iap`) 접속을 허용합니다.
3. **Cloud Armor**: Global External Application Load Balancer 앞단에 배치하는 L7 WAF + DDoS 방어 (OWASP Top 10, Adaptive Protection ML 이상 탐지, Geo-blocking, Rate Limiting).
4. **Workload Identity Federation (WIF)**: AWS IAM Role, Azure Entra ID, GitHub Actions OIDC 토큰을 단기 GCP 액세스 토큰으로 교환해 **장기 Service Account JSON 키 파일을 0개로 유지**합니다.


---

## 5. 실전 GCP PCA 심화 Lab: `gcloud` 아키텍처 CLI & VPC-SC / Shared VPC 검증

```bash
# 1. Shared VPC Host Project 활성화 및 Service Project 연결
gcloud compute shared-vpc enable host-project-prod
gcloud compute shared-vpc associated-projects add service-project-gke \
  --host-project=host-project-prod

# 2. IAP 터널을 통한 공인 IP 없는 프라이빗 VM 안전 SSH 접속 (Bastion 불필요!)
gcloud compute ssh private-backend-vm \
  --zone=asia-northeast3-a \
  --tunnel-through-iap

# 3. Cloud Spanner Hotspotting 방지 DDL 설계 (UUID / Bit-Reversed Sequence)
# CREATE SEQUENCE order_seq OPTIONS (sequence_kind = 'bit_reversed_positive');
# CREATE TABLE Orders (OrderId INT64 DEFAULT (GET_NEXT_SEQUENCE_VALUE(SEQUENCE order_seq)), ...) PRIMARY KEY (OrderId);
```

### GCP Load Balancing 7종 정밀 선택 표
| 로드밸런서 유형 | 범위 | 프로토콜 / 포트 | 핵심 선택 키워드 |
| :--- | :---: | :--- | :--- |
| **Global External Application LB** | 글로벌 (단일 Anycast IP) | HTTP / HTTPS / HTTP3 | 전 세계 웹/API, **Cloud Armor + Cloud CDN + URL 경로 라우팅** |
| **Global External Proxy Network LB** | 글로벌 (단일 Anycast IP) | TCP / SSL (비-HTTP) | 전 세계 SSH/SMTP/게임 TCP 트래픽 SSL 종료 및 멀티 리전 페일오버 |
| **Regional External Passthrough Network LB** | 단일 리전 | TCP / UDP (DSR) | **클라이언트 원본 IP 보존**, 초저지연, 비프록시 UDP/게임/IoT |
| **Internal Application / Network LB** | 단일 리전 (VPC 내부) | HTTP(S) / TCP / UDP | 사내 마이크로서비스, **Private Service Connect(PSC) 게시** |


---

## 6. 실전 GCP 엔터프라이즈 랜딩존 · IAM Deny Policy · VPC-SC 트러블슈팅

### 6.1 VPC Service Controls (VPC-SC) Access Level & Ingress/Egress 규칙
- **Access Level (BeyondCorp)**: 특정 사내 공인 IP 대역 또는 회사 관리 디바이스(Endpoint Verification)에서 오는 요청만 VPC-SC 경계 통과 허용.
- **Ingress / Egress Rules**: 경계 밖의 신뢰된 특정 파트너 프로젝트나 CI/CD Service Account가 경계 안의 BigQuery/GCS에 제한적으로 접근할 수 있도록 JSON/YAML 규칙 선언 (`gcloud access-context-manager perimeters dry-run` 으로 차단 전 테스트 필수!).

### 6.2 Cloud DNS Split-Horizon & DNS Peering / Forwarding
- 온프레미스(`corp.internal`) ↔ GCP Shared VPC 간 양방향 DNS 해석 시:
  1. **Inbound Server Policy** (VPC 설정): 온프렘 DNS 서버가 GCP Private Zone을 질의할 수 있는 Forwarder IP 생성.
  2. **Outbound Forwarding Zone**: GCP VM이 `corp.internal`을 질의하면 Cloud Router(Interconnect/HA VPN)를 타고 온프렘 DNS로 전달 (`35.199.192.0/19` 대역을 온프렘 방화벽에서 허용 필수!).


---

## 7. 실전 GCP PCA 멀티 클라우드 · 하이브리드 DNS · Anthos / GKE Enterprise 심화

### 7.1 GKE Enterprise (구 Anthos) 멀티 클라우드 & 온프레미스 통합 아키텍처
- **Fleet (Hub)**: GCP GKE, AWS EKS(Anthos on AWS), Azure AKS(Anthos on Azure), 온프레미스 VMware 클러스터를 단일 논리 Fleet으로 묶어 일관된 정책과 관측성을 제공합니다.
- **Config Sync (GitOps)**: 모든 클러스터의 RBAC, Namespace, NetworkPolicy를 Git 저장소에서 자동 동기화.
- **Policy Controller (OPA Gatekeeper 기반)**: 클러스터 전체에 Pod 보안 정책(루트 컨테이너 금지, 허용된 Artifact Registry 이미지만 배포)을 Admission 단계에서 강제.
- **Cloud Service Mesh (Anthos Service Mesh)**: Istio 기반 관리형 mTLS 암호화, 트래픽 분할, 분산 트레이싱.

---

## 8. Resource Hierarchy · Organization Policy · IAM 가드레일 심화

엔터프라이즈 랜딩존 설계에서 리소스 계층은 **과금 경계(Billing), 쿼터 경계(Quota), 정책 상속(Inheritance)** 을 동시에 결정합니다.

### 8.1 계층 설계 패턴과 태그 기반 조건부 Organization Policy
* **기능별(Functional) vs 환경별(Environment) 폴더 구조**:
  * **환경 최우선(`Org → Prod / Non-Prod / Shared → Team`)**: 프로덕션과 개발 환경의 Org Policy(예: 외부 IP 차단, KMS 강제, 리전 제한)를 폴더 단위로 일괄 분리하기 가장 쉽습니다.
  * **Shared-Infra 폴더 분리**: Shared VPC의 `Host Project`, 중앙 KMS 프로젝트, 중앙 Logging/SCC Archive 프로젝트는 반드시 별도 `Shared-Infra` 또는 `Security` 폴더에 격리하여 앱 팀의 `Folder Admin` 권한이 네트워크/보안 인프라에 미치지 않도록 **직무 분리(Separation of Duties)** 를 구현합니다.
* **Organization Policy v2 (Tag 기반 예외 처리)**: 전사 조직에 엄격한 제약(`constraints/compute.vmExternalIpAccess` 전체 차단)을 걸되, 특정 Bastion/NAT 대체 테스트 프로젝트에만 **Resource Manager Tag**(`env=sandbox-external-ok`)를 부착해 예외를 허용할 수 있습니다.

```bash
# 1. 전사 조직에 서울/도쿄 리전으로만 리소스 생성 제한 (List Constraint)
gcloud org-policies set-policy - <<'EOF'
name: organizations/123456789012/policies/gcp.resourceLocations
spec:
  rules:
    - values:
        allowedValues:
          - in:asia-northeast3-locations
          - in:asia-northeast1-locations
EOF

# 2. Service Account JSON 키 생성 및 외부 IP 할당 전면 차단 (Boolean Constraints)
gcloud org-policies enable-enforce iam.disableServiceAccountKeyCreation --organization=123456789012
gcloud org-policies enable-enforce compute.vmExternalIpAccess --organization=123456789012
gcloud org-policies enable-enforce storage.uniformBucketLevelAccess --organization=123456789012
```

```hcl
# Terraform: 특정 태그가 붙은 프로젝트만 외부 IP 허용 (조건부 Org Policy)
resource "google_org_policy_policy" "restrict_external_ip" {
  name   = "organizations/123456789012/policies/compute.vmExternalIpAccess"
  parent = "organizations/123456789012"

  spec {
    rules {
      condition {
        expression  = "resource.matchTag('123456789012/allow_ext_ip', 'true')"
        title       = "Allow external IP only for tagged sandbox"
      }
      allow_all = "TRUE"
    }
    rules {
      deny_all = "TRUE"
    }
  }
}
```

> **🎯 실전/시험 함정**:
> 1. **Essential Contacts** 설정 누락: 보안 침해, 결제 오류, 기술 공지 수신자를 Organization/Folder/Project에 카테고리로 지정하지 않으면 알림이 미전송됩니다.
> 2. **Folder 이동 시 상속 주의**: 프로젝트를 다른 Folder로 옮기면 **기존 Folder에서 상속받던 IAM 권한과 Org Policy가 즉시 소멸하고 새 Folder 정책을 상속**받습니다(장애 유발 요인!).
> 3. **Custom Organization Policy**: 기본 제공 제약조건 외에 "GKE 노드 풀에서 자동 업그레이드가 꺼진 클러스터 생성 금지" 같은 세밀한 규칙은 CEL 기반 **Custom Constraint**로 작성합니다.

---

## 9. Shared VPC vs VPC Network Peering vs PSC vs NCC 심층 의사결정 매트릭스

대규모 멀티 프로젝트·멀티 조직 환경에서 네트워크 연결 방식 선택은 IP 고갈, 방화벽 통제, 전이성(Transitivity)을 좌우합니다.

### 9.1 4대 VPC 연결 아키텍처 정밀 비교

| 비교 항목 | **Shared VPC** | **VPC Network Peering** | **Private Service Connect (PSC)** | **Network Connectivity Center (NCC)** |
| :--- | :--- | :--- | :--- | :--- |
| **관리 경계** | 동일 Organization 내 Host/Service Project | 동일 Org 또는 **서로 다른 Org 간** 독립 VPC | Provider(게시) ↔ Consumer(소비), **Org 경계 무관** | 동일/다수 VPC·Hybrid Spoke를 중앙 Hub로 통합 |
| **전이적 라우팅 (Transitivity)** | 단일 VPC이므로 내부 완전 통신 | **불가 (Non-Transitive)** — A-B, B-C여도 A-C 불가 | 단방향 L4/L7 서비스 엔드포인트 노출 (비대칭) | **VPC Spokes 간 Full-Mesh 전이 통신 지원!** |
| **IP 대역(CIDR) 충돌 허용** | 불가 (단일 VPC 내 서브넷 비중복) | **불가** (피어링 양측 서브넷 비중복 필수) | **충돌 허용!** (NAT/Proxy 기반 소비자 VPC IP 매핑) | **불가** (Hub 내 모든 VPC Spoke CIDR 비중복) |
| **확장 한계 & 규모** | Host VPC당 최대 수천 개 서브넷/VM | VPC당 **최대 25개 Peering** 제한 | VPC당 수천 개 PSC Endpoint 확장 가능 | 수백 개 VPC Spoke 대규모 엔터프라이즈 허브 |
| **최적 시나리오** | 전사 중앙 네트워크 팀 통제 + 부서별 프로젝트 과금 분리 | M&A/파트너사 **2개 독립 Org 간 1:1** 연결 | **SaaS/관리형 DB(Cloud SQL, AlloyDB)** 를 CIDR 충돌 없이 안전하게 소비 | **10개 이상 VPC + Interconnect/VPN** 을 연결하는 글로벌 허브-스포크 백본 |

### 9.2 Private Service Connect (PSC) 동작 구조와 CLI 구현
* **PSC Endpoint (Consumer) ↔ Service Attachment (Producer)**:
  * 기존 **Private Services Access (PSA)** 는 VPC Peering 기반이라 소비자와 Google 관리형 서비스(Cloud SQL) 간 CIDR 예약 충돌 및 Peering 수량 소모 문제가 발생했습니다.
  * **PSC**는 생산자 VPC의 Internal LB 앞단에 **Service Attachment**를 생성하고, 소비자 VPC에는 소비자 서브넷의 사설 IP 하나를 **PSC Endpoint**로 할당해 단방향으로 안전하게 연결합니다(소비자는 생산자 측 다른 리소스로 역접속 불가!).

```bash
# [Producer 측] Internal LB를 PSC Service Attachment로 게시 (NAT 서브넷 지정)
gcloud compute service-attachments create my-saas-attachment \
  --region=asia-northeast3 \
  --producer-forwarding-rule=my-internal-lb-fr \
  --connection-preference=ACCEPT_MANUAL \
  --consumer-accept-list=consumer-proj-id=10 \
  --nat-subnets=psc-nat-subnet

# [Consumer 측] 내 VPC 내부 사설 IP를 예약하고 Producer Service Attachment에 연결
gcloud compute addresses create psc-endpoint-ip \
  --region=asia-northeast3 \
  --subnet=app-subnet \
  --addresses=10.10.5.50

gcloud compute forwarding-rules create psc-to-saas \
  --region=asia-northeast3 \
  --network=shared-vpc-prod \
  --address=psc-endpoint-ip \
  --target-service-attachment=projects/producer-proj/regions/asia-northeast3/serviceAttachments/my-saas-attachment
```

> **🎯 실전/시험 함정**: "인수한 두 회사의 VPC IP 대역(`10.0.0.0/16`)이 서로 겹치지만, 한쪽의 API 서버를 다른 쪽에서 사설 IP로 호출해야 한다" → VPC Peering과 NCC는 IP 중첩 시 구성 자체가 불가능하므로 정답은 무조건 **Private Service Connect (PSC)** (또는 L7 Proxy)입니다!

---

## 10. 하이브리드 연결 심화: Dedicated/Partner Interconnect & HA VPN (99.99% SLA)

온프레미스와 Google Cloud 간 하이브리드 네트워크 설계에서는 **가용성(SLA), 대역폭, 암호화, BGP 경로 제어** 4가지를 동시에 만족해야 합니다.

### 10.1 HA VPN 99.99% SLA (2-Interface / 4-Tunnel) & BGP MED 제어
* **99.99% SLA 필수 조건**:
  1. Cloud HA VPN Gateway는 자동으로 **2개의 인터페이스(`if0`, `if1`)** 에 서로 다른 공인 IP를 할당받습니다.
  2. 온프레미스 측에도 **물리적으로 분리된 2대의 Peer VPN Gateway** 를 두고, 각 인터페이스에 터널을 연결해 총 **2개 또는 4개 IPsec 터널**을 구성해야 합니다. (단일 온프렘 장비에 2개 터널을 붙여도 99.99% SLA 미충족 위험!)
  3. 반드시 **Cloud Router의 동적 BGP 라우팅**을 사용해야 합니다 (정적 라우팅 미지원).
* **Active-Active vs Active-Passive (MED 우선순위)**:
  * 기본적으로 동일 MED(Multi-Exit Discriminator) 값을 주면 **ECMP(Equal-Cost Multi-Path)** 로 양쪽 터널에 트래픽이 분산됩니다.
  * 온프레미스 메인 회선(Primary)과 백업 회선(Secondary)을 나누려면 Cloud Router BGP Peer의 **Advertised Route Priority (MED)** 를 `100`(Primary) vs `200`(Backup)으로 차등 부여합니다(값이 낮을수록 우선!).
* **Cloud Router Custom Route Advertisement**: 온프레미스 방화벽이 Google API VIP(`199.36.153.4/30` restricted.googleapis.com)로 직접 접근할 수 있도록 Cloud Router에서 커스텀 IP 대역을 광고할 수 있습니다.

```bash
# 1. 글로벌 동적 라우팅 모드의 VPC 및 Cloud Router 생성 (ASN 65001)
gcloud compute networks update shared-vpc-prod --bgp-routing-mode=GLOBAL
gcloud compute routers create cr-seoul-ha \
  --network=shared-vpc-prod \
  --region=asia-northeast3 \
  --asn=65001 \
  --advertisement-mode=CUSTOM \
  --set-advertisement-ranges=199.36.153.4/30="Restricted Google APIs"

# 2. HA VPN Gateway & External Peer Gateway(이중화 온프렘) 생성
gcloud compute vpn-gateways create ha-vpn-gw-seoul \
  --network=shared-vpc-prod --region=asia-northeast3

gcloud compute external-vpn-gateways create onprem-dual-gw \
  --interfaces=0=203.0.113.10,1=198.51.100.20

# 3. BGP Peer 추가 (Primary MED=100, Backup MED=200)
gcloud compute routers add-bgp-peer cr-seoul-ha \
  --region=asia-northeast3 \
  --peer-name=peer-primary \
  --interface=if-tunnel-0 \
  --peer-ip-address=169.254.1.2 \
  --peer-asn=65500 \
  --advertised-route-priority=100
```

### 10.2 Dedicated Interconnect 99.99% SLA 토폴로지 & 암호화 옵션
* **99.9% SLA (프로덕션 비권장)**: 동일 Metro 도시(예: 도쿄) 내 1개 Edge Availability Domain에 2개 연결, 또는 2개 Edge Availability Domain에 각 1개(총 2개 연결).
* **99.99% SLA (엔터프라이즈 표준)**: **서로 다른 2개의 Metro 도시**에 걸쳐 **각 Metro당 2개의 Edge Availability Domain에 총 4개 물리 연결(2×2)** + **Global Dynamic Routing(`--bgp-routing-mode=GLOBAL`)** 활성화 필수!
* **암호화 보강**: Interconnect는 기본적으로 평문 L2/L3 전송이므로, 금융/국방 규제상 회선 구간 암호화가 필수라면 **MACsec for Cloud Interconnect** (Dedicated 10/100Gbps L2 링크 암호화) 또는 **HA VPN over Cloud Interconnect** (VLAN Attachment 위 사설 IP로 IPsec 터널 구성 — 99.99% SLA + End-to-End L3 암호화)를 사용합니다.

> **🎯 실전/시험 함정**:
> 1. "비용은 줄이되 **99.99% SLA**와 **전송 중 IPsec 암호화**를 모두 만족하라" → **HA VPN (2개 인터페이스 + 2대 온프렘 게이트웨이 + BGP)**! (Classic VPN은 99.9% SLA로 오답).
> 2. "VPC의 동적 라우팅 모드가 `REGIONAL`일 때 서울 리전 Interconnect로 들어온 온프렘 트래픽이 미국 리전 서브넷과 통신 가능한가?" → **불가!** 반드시 **`GLOBAL` 동적 라우팅 모드**로 변경해야 타 리전 서브넷 경로가 Cloud Router를 통해 온프렘에 광고됩니다.

---

## 11. Global vs Regional Load Balancing & Cloud Armor WAF/Rate-Limiting 실전

### 11.1 Global vs Regional Application Load Balancer 선택 기준
* **Global External Application LB (Envoy 기반)**: 단일 **Anycast IPv4/IPv6**로 전 세계 사용자 요청을 가장 가까운 **Google Front End (GFE)** POP에서 SSL 종료한 뒤 백엔드(GCE/GKE/Cloud Run)로 라우팅합니다. 멀티 리전 자동 페일오버, **Cloud CDN**, **Global Cloud Armor**가 필요할 때 1순위 선택입니다.
* **Regional External Application LB**: 데이터 주권/컴플라이언스(예: EU GDPR 또는 한국 금융 데이터 국외 반출 금지) 때문에 **클라이언트 TLS 종료(SSL Termination)와 트래픽 처리가 반드시 특정 단일 리전 내부에서만 일어나야 할 때** 사용합니다.
* **Backend Service Capacity Scaler & Outlier Detection**: GKE/MIG 백엔드의 `max-utilization`(예: 0.8)이 차면 Global ALB가 자동으로 다음 가까운 리전으로 **Overflow** 시키며, 5xx 오류가 연속 발생하는 비정상 백엔드 인스턴스를 즉시 격리(Outlier Detection)합니다.

### 11.2 Cloud Armor WAF · Adaptive Protection · Rate-Limiting 실전 CLI

```bash
# 1. Cloud Armor 보안 정책 생성 + Adaptive Protection(ML 기반 L7 DDoS 자동 탐지) 활성화
gcloud compute security-policies create prod-waf-policy \
  --description="Global ALB WAF + Rate Limiting + Geo-blocking"
gcloud compute security-policies update prod-waf-policy \
  --enable-layer7-ddos-defense \
  --layer7-ddos-defense-rule-visibility=STANDARD

# 2. OWASP Top 10 (SQLi / XSS) 사전 구성 WAF 규칙 적용 (False Positive 튜닝용 Sensitivity Level 지정)
gcloud compute security-policies rules create 1000 \
  --security-policy=prod-waf-policy \
  --expression="evaluatePreconfiguredWaf('sqli-v33-stable', {'sensitivity': 2})" \
  --action=deny-403

# 3. IP 기반 Rate Limiting (분당 100회 초과 시 5분간 429 차단)
gcloud compute security-policies rules create 2000 \
  --security-policy=prod-waf-policy \
  --src-ip-ranges="*" \
  --action=throttle \
  --rate-limit-threshold-count=100 \
  --rate-limit-threshold-interval-sec=60 \
  --conform-action=allow \
  --exceed-action=deny-429 \
  --enforce-on-key=IP

# 4. 특정 국가 차단 (CEL 표현식)
gcloud compute security-policies rules create 3000 \
  --security-policy=prod-waf-policy \
  --expression="origin.region_code == 'KP' || origin.region_code == 'RU'" \
  --action=deny-403
```

> **🎯 실전/시험 함정**:
> * **Load Balancer Health Check 방화벽 규칙 누락**: 모든 프록시형/외부 로드밸런서(ALB, Proxy NLB)는 Google Health Checker 대역인 **`35.191.0.0/16`** 과 **`130.211.0.0/22`** 에서 백엔드 VM/GKE 노드로 들어오는 Ingress 방화벽을 허용해야 합니다! 반면 **Regional External Passthrough NLB**는 `35.191.0.0/16`, `209.85.152.0/22`, `209.85.204.0/22` 대역을 사용합니다.

---

## 12. Cloud DNS Forwarding · Peering · Split-Horizon 트러블슈팅 플레이북

### 12.1 온프레미스 ↔ GCP 양방향 DNS 아키텍처
1. **GCP → 온프레미스 (`corp.internal`)**: GCP 내 **Outbound Forwarding Zone**을 생성해 온프렘 DNS IP(`10.200.1.53`)를 타겟으로 지정합니다. 이때 Cloud DNS 포워더는 **`35.199.192.0/19`** 소스 IP 대역에서 Interconnect/HA VPN 터널을 통해 온프렘으로 질의를 보냅니다.
   * **필수 조건**: 온프렘 방화벽에서 `35.199.192.0/19` TCP/UDP 53 인바운드를 허용하고, 온프렘 라우터가 `35.199.192.0/19` 반환 경로를 알도록 Cloud Router에 Custom Route Advertisement로 해당 대역을 광고해야 합니다!
2. **온프레미스 → GCP (`gcp.internal`)**: GCP VPC에 **Inbound Server Policy**를 켜면 서브넷마다 전용 **Inbound Forwarder IP**가 자동 할당되며, 온프렘 DNS 서버가 `gcp.internal`을 이 IP로 조건부 포워딩합니다.
3. **DNS Peering 주의점**: Shared VPC가 아닌 피어링된 VPC 간에 Private DNS Zone을 공유하려면 **DNS Peering Zone**을 설정하되, **DNS Peering 역시 비전이적**이므로 허브 VPC에 모든 Forwarding/Private Zone을 집중 배치하는 것이 정석입니다.

### 12.2 네트워크 장애 트러블슈팅 플레이북

| 장애 증상 | 1차 진단 도구 | 근본 원인 및 즉시 해결 조치 |
| :--- | :--- | :--- |
| **GCE/GKE → 온프렘 핑/TCP 타임아웃** | **Network Intelligence Center Connectivity Tests** | `REGIONAL` 동적 라우팅 모드, 온프렘 방화벽 미허용, 또는 Cloud Router Custom Advertisement 누락 → `GLOBAL` 모드 전환 및 BGP 상태(`bgp-routes`) 확인 |
| **프라이빗 VM이 외부 API 호출 시 간헐적 연결 실패** | **Cloud NAT Logs + Monitoring (`nat_allocation_failed`)** | VM당 할당된 NAT 포트(`64`개 기본) 고갈 → Cloud NAT **Dynamic Port Allocation** 활성화 또는 `min-ports-per-vm` 상향 |
| **온프렘에서 `db.gcp.internal` DNS 해석 불가** | **Cloud DNS Query Logs** | VPC에 **Inbound Server Policy** 미적용 또는 온프렘 DNS 포워더 타겟 IP 오입력 → Inbound Forwarder IP 확인 |
| **Load Balancer 백엔드 전부 `UNHEALTHY`** | **VPC Firewall Rules Logging** | Google Health Check 소스 대역(`35.191.0.0/16`, `130.211.0.0/22`) Ingress 차단 또는 백엔드 앱 리슨 주소가 `127.0.0.1`(`0.0.0.0` 필요) |
| **Shared VPC Service Project VM이 생성 불가** | **Cloud Audit Logs** | Host Project가 Service Project에 특정 **Subnet 레벨 IAM(`roles/compute.networkUser`)** 을 부여하지 않음 |
---

## 13. Cloud Service Mesh · Cross-Region Internal ALB · Cloud NGFW Enterprise 심화

엔터프라이즈 멀티 리전 및 제로 트러스트 네트워크 환경에서는 단순한 VPC 방화벽과 단일 리전 Load Balancer를 넘어 L7 서비스 메시, 리전 간 내부 트래픽 장애 조치, 그리고 L7 IPS 기반 차세대 방화벽(Cloud NGFW)을 결합해야 합니다.

### 13.1 Cloud Service Mesh & Cross-Region Internal Application Load Balancer

| 기술 컴포넌트 | 아키텍처 역할 | 핵심 설계 포인트 및 시험 키워드 |
| :--- | :--- | :--- |
| **Cloud Service Mesh (구 Traffic Director)** | GKE 및 GCE 워크로드 간 Envoy 기반 **mTLS 자동 암호화**, 카나리 트래픽 분할, 서킷 브레이킹, 근접성 기반 라우팅 | 컨트롤 플레인을 Google이 완전 관리. 사내 다중 클러스터 간 Zero-Trust 서비스 간 인증(SPIFFE ID) 표준 |
| **Cross-Region Internal ALB** | 서로 다른 리전(예: `asia-northeast3` 서울 + `asia-northeast1` 도쿄)의 프라이빗 백엔드를 **단일 내부 Anycast VIP**로 통합 | 내부 마이크로서비스가 한 리전의 장애 시 클라이언트 코드 수정 없이 자동으로 타 리전 백엔드로 페일오버! |
| **Cloud NGFW Enterprise** | Hierarchical Firewall Policy + Palo Alto Networks 기반 **L7 IPS(침입 방지) & TLS 복호화 검사** | 보안 규정상 VPC 내부 동서(East-West)·남북(North-South) 트래픽의 페이로드 IPS 스캔이 필수일 때 별도 방화벽 VM 없이 통합 적용 |

### 13.2 GCP VPC IPv6 Dual-Stack & Hierarchical Firewall Policies Lab

```bash
# 1. 조직(Organization) 또는 폴더 레벨에 계층형 방화벽 정책(Hierarchical Firewall Policy) 생성
#    → 하위 프로젝트 Owner가 방화벽을 임의로 열어도 상위 보안팀의 Goto-next/Deny 규칙이 최우선 평가됨!
gcloud compute firewall-policies create \
  --short-name=org-baseline-security \
  --organization=123456789012

# 2. 외부 SSH(22) 및 RDP(3389) 직접 접속을 조직 전체에서 차단하고 IAP 대역(35.235.240.0/20)만 허용
gcloud compute firewall-policies rules create 100 \
  --firewall-policy=org-baseline-security \
  --organization=123456789012 \
  --action=allow \
  --direction=INGRESS \
  --src-ip-ranges=35.235.240.0/20 \
  --layer4-configs=tcp:22,tcp:3389

gcloud compute firewall-policies rules create 200 \
  --firewall-policy=org-baseline-security \
  --organization=123456789012 \
  --action=deny \
  --direction=INGRESS \
  --src-ip-ranges=0.0.0.0/0 \
  --layer4-configs=tcp:22,tcp:3389
```

* **방화벽 평가 우선순위 핵심 규칙**: `Hierarchical Firewall Policies (Org → Folder)` → `Global Network Firewall Policies` → `VPC Firewall Rules`. 상위 정책에서 `allow` 또는 `deny`가 결정되면 즉시 평가가 종료되며, 하위 VPC 규칙으로 위임하고 싶을 때만 **`goto_next`** 액션을 사용합니다!

---

## 14. 엔터프라이즈 랜딩존 자동화 청사진 & Domain 1 고난도 시험 함정 10선

### 14.1 Google Cloud Landing Zone 5계층 표준 청사진

1. **Bootstrap & Org Hierarchy**: `Organization` → `fldr-common` (`prj-c-logging`, `prj-c-kms`, `prj-c-net-hub`), `fldr-prod`, `fldr-nonprod`, `fldr-sandbox`.
2. **Networking Hub**: `prj-c-net-hub`에서 **Shared VPC Host Project** + **Network Connectivity Center (NCC)** 로 Dedicated Interconnect / HA VPN 및 DNS Hub 통합.
3. **Zero-Trust Identity**: Google Cloud Directory Sync(GCDS) / Workforce Identity Federation(Okta/Entra ID) 연동 + **Workload Identity Federation**으로 JSON 키 발급 전면 금지(`constraints/iam.disableServiceAccountKeyCreation`).
4. **Central Logging & Security**: Organization-level **Aggregated Log Sink**로 모든 감사 로그를 `prj-c-logging`의 CMEK 암호화 BigQuery/Cloud Storage 버킷(Bucket Lock 적용)에 영구 보관.
5. **Perimeter Protection**: 프로덕션 데이터 프로젝트들을 **VPC Service Controls** 경계로 묶고, 외부 웹 노출은 Global External ALB + **Cloud Armor**만 허용.

### 14.2 Domain 1 시험 최다 출제 함정 10선

| 시험 문제 상황 | 흔한 오답 | 정확한 GCP PCA 정답 |
| :--- | :--- | :--- |
| **3개 부서 VPC A-B, B-C가 VPC Peering인데 A에서 C로 통신이 안 됨** | 방화벽 규칙 추가 | VPC Peering은 **비전이적(Non-transitive)**! **Shared VPC** 또는 **NCC**로 재설계 |
| **Private Google Access를 켰는데 GKE Pod가 `storage.googleapis.com` 접속 실패** | NAT Gateway 추가 | DNS가 `private.googleapis.com` (`199.36.153.8/30`) 또는 `restricted.googleapis.com`으로 해석되는지 확인 |
| **VPC-SC 경계 내부의 서비스가 다른 외부 GCP 프로젝트로 `bq extract` 시 차단됨** | 정상 동작(방화벽 열기) | **VPC-SC의 본래 목적(데이터 반출 차단)**! 합법적 예외라면 **Egress Rule** 또는 **Access Level** 명시 |
| **Cloud NAT를 연결했는데 VM이 외부에서 들어오는 TCP 443 요청을 못 받음** | Cloud NAT 포트 수 증가 | Cloud NAT는 **아웃바운드 전용**! 인바운드 수신은 반드시 **External Load Balancer** 사용 |
| **Shared VPC에서 Service Project 개발자가 서브넷 IP를 쓸 수 없음** | 프로젝트 Owner 부여 | Host Project 관리자가 해당 **특정 Subnet에 `roles/compute.networkUser`** 부여 필요 |
| **HA VPN을 구성했는데 SLA가 99.99%가 아니라 99.9%만 필요하거나 단일 터널만 만듦** | Classic VPN 권장 | Classic VPN은 Deprecated 방향! 반드시 2개 인터페이스를 가진 **HA VPN** 사용 |
| **온프렘 DNS가 GCP 사설 영역(`corp.internal`) 이름을 해석하지 못함** | Outbound Forwarding Policy | 온프렘 → GCP 질의는 VPC에 **Inbound Server Policy** 적용 후 169.254.x.x가 아닌 **Inbound Entrypoint IP**로 포워딩 |
| **Global External ALB 백엔드 헬스체크가 전부 `UNHEALTHY`로 뜸** | VM 외부 IP 부여 | Google Health Check 전용 대역(`35.191.0.0/16`, `130.211.0.0/22`) 인그레스 방화벽 허용 필수 |
| **인터넷에 공개된 정적 SPA 웹사이트 + API 앞단 L7 SQLi/DDoS 방어** | Cloud IDS 또는 IAP | **Global External ALB + Cloud Armor** (IAP는 사내 인증 직원용!) |
| **동일한 IP 대역(`10.0.0.0/16`)을 쓰는 M&A 자회사 VPC와 SaaS 서비스 연동** | VPC Network Peering | IP 충돌 시 Peering 불가! **Private Service Connect (PSC)** 로 NAT 기반 단방향 사설 엔드포인트 연결 |
---

## 15. Network Intelligence Center · Packet Mirroring · Cloud IDS 심층 보안 관제 Lab

네트워크 규모가 수십 개 VPC와 하이브리드 회선으로 커지면 단순 핑(Ping)이나 방화벽 로그만으로는 패킷 드롭 지점과 내부 침입을 진단하기 어렵습니다.

### 15.1 Network Intelligence Center 4대 진단 모듈 & Packet Mirroring

| 도구 | 핵심 역할 | 실전 장애 진단 활용 사례 |
| :--- | :--- | :--- |
| **Connectivity Tests** | 실제 패킷을 보내지 않고 라우팅 테이블·방화벽·Shared VPC·Cloud NAT·PSC 구성을 정적 시뮬레이션 | *"GKE Pod → 온프렘 DB(10.50.1.10:5432) 연결이 왜 끊기는지" 10초 내 정확히 어느 방화벽 규칙에서 막히는지 특정!* |
| **Network Topology** | 전 세계 리전 간 VPC·GKE·로드밸런서·하이브리드 트래픽 및 패킷 손실/지연 히트맵 시각화 | 리전 간 우회 트래픽 병목 및 비정상 Cross-Region 송신 비용 원인 파악 |
| **Packet Mirroring + Cloud IDS** | 지정 서브넷의 전체 L2~L7 패킷(페이로드 포함)을 복사해 Palo Alto 기반 **Cloud IDS**로 전송 | 규제 컴플라이언스상 VPC 내부 침입·멀웨어·횡적 이동(Lateral Movement) 심층 패킷 검사(DPI) |
| **VPC Flow Logs** | VM/GKE 파드 NIC 통과 5-tuple 메타데이터 샘플링 기록 (페이로드 미포함) | 방화벽 허용/거부 트래픽 감사 및 비정상 대용량 아웃바운드 Egress 발신지 색출 |

```bash
# Connectivity Test 실행: Shared VPC Service Project의 GKE 노드에서 온프렘 DB 포트로의 경로 정적 검증
gcloud network-management connectivity-tests create test-gke-to-onprem-db \
  --source-instance=projects/app-prod/zones/asia-northeast3-a/instances/gke-node-01 \
  --destination-ip-address=10.50.1.10 \
  --destination-port=5432 \
  --protocol=TCP
```
