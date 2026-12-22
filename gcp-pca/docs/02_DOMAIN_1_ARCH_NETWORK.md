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
