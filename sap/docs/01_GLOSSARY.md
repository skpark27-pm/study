# 📖 AWS SA Professional 대백과 용어사전 (`SAP-C03` / `SAP-C02`)

> **Cloud WAN · DX BGP Communities · TGW Appliance Mode · S3 MRAP · Aurora DSQL · 7 Rs · MGN · Strangler Fig · StackSets 50+ 엔터프라이즈 핵심 개념**

---

## 제1장. 멀티 계정 거버넌스 & 하이브리드 네트워킹

### 1.1 AWS Control Tower & CfCT (Customizations for Control Tower)
- **정의**: [AWS Control Tower](https://docs.aws.amazon.com/controltower/latest/userguide/what-is-control-tower.html)는 Account Factory, Core OUs(Security/Log Archive/Audit), 예방/탐지/선제 가드레일을 자동 구축합니다. 커스텀 SCP와 스택 배포는 기본 SCP를 직접 수정하지 않고 **CfCT**를 통해 선언적으로 관리합니다.

### 1.2 AWS RAM (Resource Access Manager)
- **정의**: [AWS RAM](https://docs.aws.amazon.com/ram/latest/userguide/what-is.html)은 VPC 서브넷, Transit Gateway, Route 53 Resolver 규칙, License Manager 구성을 조직 내 여러 계정에 중복 없이 안전하게 공유합니다. SCP의 `ram:AllowsExternalPrincipals` 조건으로 외부 조직 공유를 원천 차단합니다.

### 1.3 AWS Cloud WAN & TGW Inter-Region Peering
- **AWS Cloud WAN**: 단일 선언적 **Core Network Policy**로 전 세계 Core Network Edge(CNE)에 걸쳐 격리된 라우팅 도메인(**Segment**: Prod/Dev 등)을 자동 관리하고 기존 TGW와 동적 BGP 연동합니다.
- **TGW Inter-Region Peering**: 서로 다른 리전의 TGW를 AWS 글로벌 암호화 백본(AES-256)으로 연결합니다.

### 1.4 TGW Appliance Mode (Inspection VPC 필수 설정!)
- Spoke VPC 트래픽을 중앙 Inspection VPC(AWS Network Firewall / GWLB)로 보낼 때, **TGW Attachment에서 Appliance Mode를 활성화**해야 요청과 응답 패킷이 **반드시 동일한 AZ의 상태 저장(Stateful) 방화벽 어플라이언스**를 통과해 비대칭 라우팅 드롭을 방지합니다.

### 1.5 Direct Connect Gateway & BGP Communities (`7224:*`)
- **경로 우선순위**: ① Longest Prefix Match → ② **BGP Local Preference Communities** (`7224:7300` High > `7224:7200` Med > `7224:7100` Low) → ③ **AS_PATH Prepending**.
- **Public VIF Scope Communities**: `7224:9100`(로컬 리전), `7224:9200`(대륙), `7224:9300`(글로벌).

### 1.6 Route 53 Resolver Inbound & Outbound Endpoints
- **Inbound Endpoint**: 온프레미스 DNS가 AWS VPC의 Private Hosted Zone을 해석할 때 사용.
- **Outbound Endpoint + Forwarding Rules**: AWS VPC가 온프레미스 사내 도메인을 조건부 포워딩 해석할 때 사용 (Rules는 AWS RAM으로 전사 공유).

---

## 제2장. Multi-Region Active-Active & 초고속 DR

### 2.1 Amazon S3 Multi-Region Access Points (MRAP)
- 전 세계 단일 글로벌 S3 엔드포인트를 제공해 AWS 글로벌 백본으로 가장 낮은 지연의 리전 S3 버킷으로 자동 라우팅하고 Active-Active / Active-Passive 페일오버를 제어합니다.

### 2.2 Amazon Aurora DSQL & Aurora Global Database
- **Aurora Global DB**: 스토리지 레벨 1초 미만 리전 복제, Secondary Write Forwarding, 1분 미만 페일오버.
- **Aurora DSQL**: 서버리스 분산 SQL로 **다중 리전 Active-Active 강한 ACID 일관성**을 인프라 관리 없이 제공합니다.

### 2.3 AWS Global Accelerator & Route 53 ARC
- **Global Accelerator**: 고정 Anycast IP 2개로 DNS TTL 캐싱 지연 없이 1분 미만 결정론적 페일오버.
- **Route 53 ARC (Application Recovery Controller)**: Readiness Check와 Routing Control로 안전한 리전 전환을 보장합니다.

---

## 제3장. 7 Rs 대규모 마이그레이션 · 현대화 · SAP 운영/FinOps

### 3.1 7 Rs 마이그레이션 전략
- **Rehost**(MGN), **Relocate**(VMware/컨테이너), **Replatform**(RDS/Amazon MQ), **Refactor**(Strangler Fig 마이크로서비스), **Repurchase**(SaaS), **Retire**(폐기), **Retain**(온프렘 유지).

### 3.2 AWS MGN · DMS + SCT · DataSync · Snowball Edge · Strangler Fig
- **AWS MGN (Application Migration Service)**: 연속 블록 레벨 복제 기반 Rehost 표준.
- **AWS SCT + AWS DMS**: 이기종 DB(Oracle/MSSQL → Aurora) 스키마 변환(SCT) + CDC 무중단 복제(DMS).
- **Strangler Fig Pattern**: 모놀리스 앞단에 API Gateway/ALB 파사드를 두고 신규 마이크로서비스로 점진 트래픽 전환.

### 3.3 CloudFormation StackSets · SSM · Savings Plans Discount Sharing
- **StackSets (`SERVICE_MANAGED`)**: AWS Organizations OU에 연동해 신규 계정 편입 시 자동으로 보안/로깅 스택 배포.
- **Systems Manager Patch Manager & Automation**: 대규모 EC2·온프렘 패치 베이스라인 및 EventBridge/Config 자동 복구 런북.
- **Savings Plans Discount Sharing**: Management Account에서 조직 전체·그룹별·계정별 할인 공유 범위를 정밀 통제.
