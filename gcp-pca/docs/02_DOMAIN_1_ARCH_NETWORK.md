# 🌐 Domain 1: 리소스 계층 · 글로벌 VPC & 하이브리드 네트워킹

> **GCP 네트워킹의 본질은 "글로벌 소프트웨어 정의 네트워크(Andromeda)"다 — 단일 VPC로 전 세계를 묶고 VPC-SC로 데이터 반출을 봉쇄한다**  
> 공식 참조: [VPC Overview](https://cloud.google.com/vpc/docs/overview) · [Shared VPC](https://cloud.google.com/vpc/docs/shared-vpc) · [VPC Service Controls](https://cloud.google.com/vpc-service-controls/docs/overview) · [Cloud Load Balancing](https://cloud.google.com/load-balancing/docs/load-balancing-overview)

---

## 1. 글로벌 VPC · Shared VPC & 하이브리드 연결

<figure class="textbook-figure">
  <img src="./assets/images/02_gcp_global_vpc_security.svg" alt="GCP 글로벌 VPC, Shared VPC, VPC Service Controls 및 하이브리드 네트워킹" />
  <figcaption><strong>[그림 2]</strong> 하향식 리소스 계층, 글로벌 VPC/Shared VPC, VPC Service Controls(데이터 유출 차단), Global External ALB 및 Interconnect/HA VPN 구조</figcaption>
</figure>

### 1.1 Shared VPC vs VPC Network Peering 선택 기준
- **Shared VPC (동일 조직 내 중앙 통제 표준)**: 네트워크 보안 팀이 단일 Host Project에서 모든 서브넷·방화벽·Cloud NAT·Interconnect를 관리하고, 각 서비스 팀(Service Project)은 네트워크 설정 권한 없이 VM/GKE만 배포합니다.
- **VPC Network Peering (서로 다른 조직·독립 관리)**: 두 독립 조직이 각자 네트워크 관리 권한을 유지하면서 사설 IP로 통신할 때 사용합니다 *(주의: AWS와 마찬가지로 비전이적 Non-transitive)*.

### 1.2 하이브리드 연결 3대 옵션 선택 공식

| 연결 옵션 | 대역폭 / SLA | 암호화 기본 여부 | 최적 시나리오 |
| :--- | :--- | :---: | :--- |
| **Dedicated Interconnect** | 10 Gbps / 100 Gbps (이중화 시 99.99% SLA) | 비암호화 *(필요 시 HA VPN over Interconnect 또는 MACsec)* | 코로케이션 시설 보유, 대용량 초저지연 전용선 필수 |
| **Partner Interconnect** | 50 Mbps ~ 50 Gbps | 비암호화 *(VPN 결합 가능)* | 코로케이션 없이 통신사 경유 사설 회선 필요 |
| **HA VPN** | 터널당 3 Gbps · **99.99% SLA** | **IPsec 자동 암호화** | 빠른 구축, 암호화 필수, 중소 트래픽 또는 Interconnect 백업 |

---

## 2. Global External Application Load Balancer & Cloud Armor

- **Global External ALB**: 전 세계 단일 **Anycast IP**를 노출해 사용자를 가장 가까운 Google 엣지로 인입한 뒤, 가장 가까운 정상 리전 백엔드(GKE/Cloud Run/MIG)로 자동 라우팅·페일오버합니다.
- **Cloud Armor + Cloud CDN 통합**: Global ALB에 **Cloud Armor**를 붙여 L7 WAF(OWASP Top 10, 속도 제한, 지리 차단)와 L3/L4 DDoS를 엣지에서 원천 차단합니다.
- **Private Google Access vs Cloud NAT**:
  - 외부 IP 없는 프라이빗 VM이 **Google API(GCS, BigQuery, Vertex AI)**에 접근 → **Private Google Access** (서브넷 설정, 무료).
  - 외부 IP 없는 프라이빗 VM이 **외부 퍼블릭 인터넷(패치, 외부 SaaS)**에 아웃바운드 접근 → **Cloud NAT**.
