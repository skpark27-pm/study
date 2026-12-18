# 📖 AWS SA Professional 대백과 용어사전 (`SAP-C03` / `SAP-C02`)

> **Cloud WAN · DX BGP Communities · TGW Appliance Mode · S3 MRAP · Aurora DSQL · 7 Rs · MGN · Strangler Fig · StackSets · IAM Identity Center 36+ 엔터프라이즈 핵심 개념 심층 사전**

---

## 제1장. 멀티 계정 거버넌스 & IAM 보안 (Domain 1)

### 1.1 AWS Control Tower & CfCT (Customizations for Control Tower)
- **핵심 정의**: AWS Organizations 기반의 멀티 계정 랜딩존(Account Factory, Core OUs: Security/Log Archive/Audit)을 자동 구축하고 예방/탐지/선제 가드레일을 적용하는 거버넌스 서비스입니다.
- **동작 원리**: 기본 관리형 가드레일 외의 커스텀 SCP와 CloudFormation StackSets 배포는 콘솔에서 직접 수정하지 않고 **CfCT(GitOps 파이프라인)** 로 선언적 관리합니다.
- **실전/시험 함정**: Control Tower가 관리하는 SCP나 AWS Config 규칙을 수동 삭제하면 드리프트(Drift)가 발생하며 Control Tower 콘솔에서 복구해야 합니다.

### 1.2 AWS Organizations SCP (Service Control Policy) & RCP (Resource Control Policy)
- **핵심 정의**: 조직(Root/OU/Account) 전체에 적용되는 **최대 권한 경계(Permission Guardrail)** 로, 단독으로는 권한을 부여하지 않고 IAM/리소스 정책과의 교집합만 허용합니다.
- **동작 원리**: `SCP`는 **보안 주체(IAM User/Role)** 의 행동을 제한하고, **`RCP`(Resource Control Policy)** 는 조직 내 S3·STS·KMS·SQS·Secrets Manager 리소스에 대한 외부/내부 접근 상한선을 강제합니다. Management Account에는 SCP가 적용되지 않습니다.
- **실전/시험 함정**: "계정의 AdministratorAccess 사용자도 특정 리전(`ap-northeast-2` 외)에 EC2를 못 띄우게 하라" → `aws:RequestedRegion` 조건부 Deny SCP + 글로벌 서비스(`iam`, `sts`, `route53`, `cloudfront`) 예외 처리!

### 1.3 IAM Permission Boundaries & Session Policies
- **핵심 정의**: 개발자에게 IAM Role 생성 권한을 위임하되, 생성된 Role이 가질 수 있는 **최대 유효 권한 상한선**을 강제하는 안전장치입니다.
- **동작 원리**: 유효 권한 = `Identity Policy ∩ Permission Boundary ∩ SCP ∩ Resource Policy`. 개발자 Role에 `iam:CreateRole` 시 반드시 `iam:PermissionsBoundary` 조건을 강제해 **권한 상승(Privilege Escalation)** 을 원천 차단합니다.
- **실전/시험 함정**: Permission Boundary만 붙이고 Identity Policy를 안 주면 아무 권한도 없습니다(교집합이므로).

### 1.4 AWS IAM Identity Center (구 AWS SSO) & ABAC
- **핵심 정의**: AWS Organizations 전체 계정 및 외부 IdP(Okta, Entra ID)와 SAML 2.0 / SCIM으로 연동되는 중앙 집중식 SSO 포털입니다.
- **동작 원리**: Permission Sets를 통해 다중 계정에 역할을 일괄 배포하며, **ABAC(Attribute-Based Access Control)** 로 IdP의 `CostCenter`/`Team` 속성을 `aws:PrincipalTag`로 매핑해 수백 개 역할 생성 없이 태그 일치 리소스만 제어합니다.
- **실전/시험 함정**: 수십 개 계정에 개별 IAM User를 만드는 보기는 레거시 안티패턴이며, 반드시 IAM Identity Center + Permission Sets가 정답입니다.

### 1.5 AWS RAM (Resource Access Manager)
- **핵심 정의**: VPC 서브넷, Transit Gateway, Route 53 Resolver 규칙, License Manager 구성을 조직 내 여러 계정에 중복 없이 안전하게 공유합니다.
- **동작 원리**: 네트워크 계정(Shared Services)이 생성한 VPC 서브넷을 워크로드 계정에 공유하면, 워크로드 계정은 자체 VPC를 만들지 않고도 공유 서브넷에 EC2/RDS를 배치합니다.
- **실전/시험 함정**: 외부 조직과 실수로 리소스를 공유하지 않도록 SCP에서 `ram:AllowsExternalPrincipals: false` 조건으로 차단합니다.

### 1.6 AWS KMS Multi-Region Keys & Custom Key Store
- **핵심 정의**: 동일한 키 ID(`mrk-...`)와 키 물질(Key Material)을 여러 리전에 복제해 **한 리전에서 암호화한 데이터를 다른 리전에서 복호화**할 수 있는 키입니다.
- **동작 원리**: DynamoDB Global Tables나 Aurora Global Database의 클라이언트 측 암호화(AWS Encryption SDK)에서 리전 장애 전환 시 재암호화 없이 즉시 복호화합니다.
- **실전/시험 함정**: 일반 단일 리전 KMS CMK는 리전을 넘겨 복호화할 수 없으며, DR 리전에서 복호화가 필요하면 Multi-Region Key를 써야 합니다.

### 1.7 AWS CloudFormation StackSets (`SERVICE_MANAGED`)
- **핵심 정의**: 단일 CloudFormation 템플릿으로 AWS Organizations 내 수백 개 계정과 다중 리전에 스택을 일괄 배포·갱신하는 서비스입니다.
- **동작 원리**: `SERVICE_MANAGED` 권한 모델 + `AutoDeployment`를 켜면, 특정 OU에 새 계정이 편입될 때 자동으로 보안/로깅 스택이 배포되고 OU를 벗어나면 자동 삭제됩니다.
- **실전/시험 함정**: `SELF_MANAGED` 모델은 각 대상 계정에 수동으로 IAM Execution Role을 미리 만들어야 하지만, `SERVICE_MANAGED`는 Organizations 신뢰 통합으로 자동 처리됩니다.

---

## 제2장. 하이브리드 & 글로벌 엔터프라이즈 네트워킹 (Domain 1 & 2)

### 2.1 AWS Cloud WAN
- **핵심 정의**: 단일 선언적 **Core Network Policy(JSON)** 로 전 세계 Core Network Edge(CNE)에 걸쳐 격리된 라우팅 도메인(**Segment**: Prod/Dev/Shared)을 자동 관리하는 글로벌 매니지드 WAN입니다.
- **동작 원리**: 기존 리전별 Transit Gateway(TGW)를 수동 피어링하는 대신, 태그 기반 자동 어태치먼트와 Segment 간 라우팅/방화벽 우회 정책을 중앙에서 통제합니다.
- **실전/시험 함정**: 기존에 이미 TGW가 구축된 대규모 환경에서도 **TGW Peering / Route Table Attachment**로 Cloud WAN과 점진적 연동이 가능합니다.

### 2.2 Transit Gateway (TGW) Appliance Mode
- **핵심 정의**: Spoke VPC 트래픽을 중앙 Inspection VPC(AWS Network Firewall / Gateway Load Balancer)로 보낼 때 **대칭 라우팅을 강제**하는 필수 설정입니다.
- **동작 원리**: TGW Attachment에서 `Appliance Mode`를 활성화하면, 요청 패킷과 응답 패킷이 **반드시 동일한 가용 영역(AZ)의 상태 저장(Stateful) 방화벽 어플라이언스**를 통과하도록 해시 고정합니다.
- **실전/시험 함정**: Appliance Mode를 끄면 AZ-A로 나간 요청의 응답이 AZ-B 방화벽으로 돌아와 Stateful 검사 실패로 **패킷이 조용히 드롭(Asymmetric Routing Drop)** 됩니다!

### 2.3 Gateway Load Balancer (GWLB) & GENEVE (UDP 6081)
- **핵심 정의**: 서드파티 가상 방화벽·IDS/IPS 어플라이언스를 투명(Transparent)하게 수평 확장·고가용성으로 삽입하는 L3/L4 로드밸런서입니다.
- **동작 원리**: 원본 패킷을 수정하지 않고 **GENEVE 프로토콜(UDP 6081)** 로 캡슐화해 어플라이언스 Auto Scaling 그룹으로 전달하고, 검사가 끝난 패킷을 **Gateway Load Balancer Endpoint(GWLBE)** 를 통해 대상 서브넷으로 복원합니다.
- **실전/시험 함정**: GWLBE를 통과한 트래픽은 NACL과 라우팅 테이블이 `0.0.0.0/0 → GWLBE` 및 반환 경로 `IGW Edge Association`으로 정확히 꺾여야 동작합니다.

### 2.4 Direct Connect Gateway & BGP Communities (`7224:*`)
- **핵심 정의**: 단일 Direct Connect 연결로 전 세계 모든 AWS 리전의 다중 VPC/TGW에 접속하게 해주는 글로벌 라우팅 게이트웨이입니다.
- **경로 우선순위**: ① **Longest Prefix Match**(더 구체적인 CIDR) → ② **BGP Local Preference Communities** (`7224:7300` High > `7224:7200` Med > `7224:7100` Low) → ③ **AS_PATH Prepending**.
- **Public VIF Scope Communities**: `7224:9100`(로컬 리전), `7224:9200`(대륙), `7224:9300`(글로벌).
- **실전/시험 함정**: Active/Passive DX 구성에서 AWS→온프렘 반환 경로를 제어할 때 `AS_PATH` 길이보다 **BGP Local Preference Community (`7224:7300` vs `7224:7100`)** 가 항상 우선 평가됩니다!

### 2.5 Direct Connect VIF 3종 (Private · Public · Transit)
- **핵심 정의**: Direct Connect 물리 회선 위에 논리적으로 나누는 3가지 가상 인터페이스(VLAN)입니다.
- **동작 원리**:
  - **Private VIF**: 단일 VPC의 VGW(최대 10개 VPC까지 DXGW 경유)에 사설 IP로 연결.
  - **Public VIF**: S3, DynamoDB 등 AWS **퍼블릭 엔드포인트**에 DX 전용선으로 접속 (온프렘 공인 IP 필요).
  - **Transit VIF**: **Transit Gateway(TGW)** 에 연결해 수백~수천 개 VPC를 통합 라우팅 (DXGW 필수).
- **실전/시험 함정**: S3 백업 트래픽을 전용선으로 보내고 싶다면 Private VIF가 아니라 **Public VIF** 또는 **Private VIF/Transit VIF + S3 Interface VPC Endpoint(PrivateLink)** 를 사용합니다.

### 2.6 Route 53 Resolver Inbound & Outbound Endpoints
- **핵심 정의**: 하이브리드 클라우드(온프레미스 ↔ AWS VPC) 간 DNS 이름 해석을 양방향으로 연결하는 관리형 DNS 포워더입니다.
- **동작 원리**:
  - **Inbound Endpoint**: 온프레미스 DNS가 AWS VPC의 Private Hosted Zone(`internal.aws.corp`)을 질의할 때 사용.
  - **Outbound Endpoint + Forwarding Rules**: AWS VPC 내부 인스턴스가 온프레미스 사내 도메인(`onprem.corp`)을 질의할 때 온프렘 DNS 서버로 조건부 전달(Rules는 AWS RAM으로 전사 공유).
- **실전/시험 함정**: Outbound Rule만 만들고 Endpoint를 안 붙이거나, 보안 그룹에서 **UDP/TCP 53**을 막아두면 DNS 타임아웃이 발생합니다.

### 2.7 AWS PrivateLink (Interface Endpoint) vs VPC Peering
- **핵심 정의**: VPC 간 CIDR 대역이 겹치더라도(Overlapping CIDR) 특정 서비스 포트만 단방향·사설 IP로 노출하는 L4 프라이빗 연결입니다.
- **동작 원리**: 서비스 제공자 계정에 NLB + Endpoint Service를 두고, 소비자 계정에 Interface Endpoint(ENI)를 생성합니다. 라우팅 테이블을 열지 않고 특정 서비스만 노출하므로 제로 트러스트 B2B/멀티테넌트 SaaS 연동에 최적입니다.
- **실전/시험 함정**: VPC Peering이나 TGW는 **CIDR이 겹치면 라우팅이 불가능**하므로, 인수합병(M&A) 기업 간 IP 충돌 환경에서는 **PrivateLink**가 유일한 해답입니다.

### 2.8 AWS Network Firewall & Route 53 DNS Firewall
- **핵심 정의**: VPC 경계에서 L3~L7 상태 저장 패킷 검사(Suricata 규칙, TLS SNI 도메인 필터링)를 수행하는 **Network Firewall**과 VPC DNS 쿼리 단계에서 악성 도메인을 차단하는 **DNS Firewall**입니다.
- **실전/시험 함정**: 암호화된 HTTPS 아웃바운드 트래픽에서 특정 도메인(`*.partner.com`)만 허용하려면 IP 기반 NACL/SG가 아니라 **Network Firewall의 Stateful Domain List(SNI 검사)** 또는 **DNS Firewall**을 사용해야 합니다.

---

## 제3장. Multi-Region Active-Active & 초고속 DR (Domain 2)

### 3.1 Amazon S3 Multi-Region Access Points (MRAP)
- **핵심 정의**: 여러 리전의 S3 버킷을 하나의 글로벌 S3 엔드포인트(`*.accesspoint.s3-global.amazonaws.com`)로 통합하는 서비스입니다.
- **동작 원리**: AWS 글로벌 백본을 통해 요청자에서 가장 짧은 지연 시간의 리전 버킷으로 자동 라우팅하며, **Active-Active** 또는 **Active-Passive Failover Control**을 2분 내 전환합니다 (S3 CRR/RTC와 결합).
- **실전/시험 함정**: 리전 간 RPO 15분 이하 복제 보장이 필요하면 반드시 **S3 Replication Time Control (RTC)** 을 함께 활성화해야 합니다.

### 3.2 Amazon Aurora Global Database & Write Forwarding
- **핵심 정의**: 1개 Primary 리전과 최대 5개 Read-Only Secondary 리전 간 **스토리지 레벨 1초 미만 물리 복제**를 수행하는 글로벌 DB입니다.
- **동작 원리**: **Write Forwarding**을 켜면 Secondary 리전 앱이 보낸 쓰기 쿼리를 Aurora가 Primary 리전으로 자동 포워딩해 줍니다. 장애 시 RPO ~1초, RTO 1분 미만으로 Secondary를 승격합니다.
- **실전/시험 함정**: Multi-Master가 아닌 단일 Primary 모델이므로 진정한 다중 리전 동시 쓰기(Active-Active Write)가 필요하면 **DynamoDB Global Tables** 또는 **Aurora DSQL**을 선택해야 합니다.

### 3.3 Amazon Aurora DSQL
- **핵심 정의**: 인프라 프로비저닝 없이 **다중 리전 Active-Active 강한 ACID 일관성(Strong Consistency)** 을 제공하는 서버리스 분산 SQL 데이터베이스입니다.
- **동작 원리**: 분산 합의와 스냅샷 격리(Snapshot Isolation)를 통해 여러 리전에서 동시에 읽고 쓰면서도 데이터 정합성을 보장합니다.
- **실전/시험 함정**: 전통적 Aurora Global DB의 "단일 리전 쓰기 한계"를 극복해야 하는 차세대 글로벌 금융/원장 아키텍처에 출제됩니다.

### 3.4 DynamoDB Global Tables
- **핵심 정의**: 다중 리전에 걸쳐 **완전 관리형 Multi-Active(Active-Active)** 복제를 제공하는 NoSQL 데이터베이스입니다.
- **동작 원리**: 각 리전에서 로컬 읽기/쓰기를 밀리초 단위로 처리하고 비동기 복제하며, 동시 수정 충돌 시 **Last-Writer-Wins(타임스탬프 기반)** 로 자동 해결합니다.
- **실전/시험 함정**: Global Tables를 사용하려면 모든 복제 리전 테이블에서 **DynamoDB Streams**가 활성화되어 있어야 합니다.

### 3.5 AWS Global Accelerator vs Amazon CloudFront
- **핵심 정의**: **고정 Anycast IP 2개**로 TCP/UDP L4 트래픽을 AWS 엣지 로케이션에서 최적 리전 ALB/NLB/EC2로 태우는 **Global Accelerator**와, HTTP/HTTPS L7 정적·동적 콘텐츠를 엣지에 캐싱하는 **CloudFront**입니다.
- **동작 원리**: Global Accelerator는 DNS TTL 캐싱 지연 없이 30초 내외로 리전 간 헬스체크 페일오버를 수행하며, 비-HTTP 프로토콜(게임 UDP, IoT MQTT, 금융 FIX)과 **고정 IP 화이트리스트** 요구사항에 필수입니다.
- **실전/시험 함정**: "비-HTTP(UDP/TCP) 워크로드 + 고정 IP + 1분 미만 리전 페일오버"는 무조건 **Global Accelerator**입니다.

### 3.6 Route 53 ARC (Application Recovery Controller)
- **핵심 정의**: 다중 리전 애플리케이션의 페일오버 준비 상태를 지속 검증(**Readiness Check**)하고, 장애 시 데이터 플레인 API로 안전하게 트래픽을 전환(**Routing Control**)하는 복구 오케스트레이터입니다.
- **동작 원리**: DNS 컨트롤 플레인이 장애를 겪는 극한 상황에서도 고가용성 클러스터 기반 **Routing Control**과 **Safety Rules(최소 N개 리전 활성 보장)** 로 스플릿 브레인을 방지합니다.
- **실전/시험 함정**: 단순 Route 53 헬스체크보다 대규모 엔터프라이즈의 결정론적 DR 자동화에 사용됩니다.

### 3.7 DR 4대 전략 (Backup & Restore · Pilot Light · Warm Standby · Multi-Site Active-Active)
- **핵심 정의**: 비용과 RTO/RPO 목표에 따른 4단계 재해 복구 아키텍처 스펙트럼입니다.
- **동작 원리**:
  - **Backup & Restore**: RPO/RTO 수 시간 (가장 저렴).
  - **Pilot Light**: DB/데이터만 실시간 복제, 컴퓨팅은 꺼둠(0대) → 장애 시 기동 (RTO 수십 분).
  - **Warm Standby**: 핵심 축소 버전 컴퓨팅이 상시 대기(예: 10% 용량) → 장애 시 Auto Scaling 확장 (RTO 수 분).
  - **Multi-Site Active-Active**: 모든 리전이 100% 실시간 트래픽 처리 (RPO ~0, RTO ~0, 비용 최대).

---

## 제4장. 대규모 마이그레이션 · 현대화 & 운영/FinOps (Domain 3 & 4)

### 4.1 AWS 7 Rs 마이그레이션 전략
- **핵심 정의**: 대규모 온프레미스 포트폴리오를 클라우드로 이전할 때 워크로드별 비즈니스 가치·시간 제약에 따라 선택하는 7가지 전략입니다.
- **요약**: **Rehost**(Lift & Shift, MGN) · **Relocate**(VMware Cloud on AWS / 컨테이너 무변경 이동) · **Replatform**(Lift & Reshape, RDS/Managed MQ 전환) · **Refactor/Re-architect**(클라우드 네이티브 마이크로서비스·서버리스 재설계) · **Repurchase**(SaaS 전환) · **Retire**(미사용 폐기) · **Retain**(규제/레거시 온프렘 유지).
- **실전/시험 함정**: 데이터센터 계약 만료가 **3개월 이내로 촉박**한 대량 서버 이전에는 `Refactor`가 아니라 **`Rehost (AWS MGN)`** 또는 **`Relocate`** 가 정답입니다.

### 4.2 AWS MGN (Application Migration Service)
- **핵심 정의**: 물리/가상 서버(VMware, Hyper-V, 타 클라우드)의 OS·디스크를 **연속 블록 레벨 복제(Continuous Block-level Replication)** 해 EC2로 무중단 Rehost하는 표준 서비스입니다.
- **동작 원리**: 소스 서버에 경량 에이전트 설치 → Staging Subnet의 경량 복제 EC2가 EBS 스냅샷 동기화 → 테스트 컷오버 검증 → 최종 Cutover 시 단시간 다운타임으로 EC2 전환.
- **실전/시험 함정**: 구식 서비스인 *Server Migration Service(SMS)* 나 *CloudEndure* 대신 **AWS MGN**이 현행 표준입니다.

### 4.3 AWS DMS (Database Migration Service) + AWS SCT (Schema Conversion Tool)
- **핵심 정의**: **이기종(Heterogeneous) 데이터베이스** 간 무중단 마이그레이션을 수행하는 2단계 도구 조합입니다.
- **동작 원리**: **SCT**가 Oracle/SQL Server의 DDL·저장 프로시저·뷰를 PostgreSQL/Aurora 문법으로 변환하고, **DMS**가 전체 적재(Full Load) + **CDC(Change Data Capture)** 로 운영 DB 변경분을 실시간 복제해 최소 다운타임 전환을 완수합니다.
- **실전/시험 함정**: **동종(Homogeneous) DB** (예: MySQL → Aurora MySQL)라도 무중단 CDC가 필요하면 DMS를 쓰지만, SCT는 불필요하며 `mysqldump` / 네이티브 복제(Read Replica 승격)가 더 단순할 수 있습니다.

### 4.4 AWS DataSync vs Storage Gateway vs Snowball Edge
- **핵심 정의**: 하이브리드 스토리지 데이터 이동 및 캐싱을 담당하는 3대 서비스입니다.
- **동작 원리**:
  - **DataSync**: 온프렘 NFS/SMB ↔ S3/EFS/FSx 간 네트워크 기반 **대량 고속 온라인 병렬 전송** (검증·스케줄링 내장).
  - **Storage Gateway (File/Volume/Tape)**: 온프렘 앱이 클라우드 S3를 로컬 NFS/SMB/iSCSI로 쓰면서 **로컬 캐시**를 유지하는 상시 하이브리드 게이트웨이.
  - **Snowball Edge**: 네트워크 대역폭이 부족하거나 오프라인/수백 TB 이상 초기 적재 시 물리 장치 배송(예: 100TB를 100Mbps 회선으로 보내면 수개월 소요 시 선택!).

### 4.5 Strangler Fig Pattern (교살자 무화과 패턴)
- **핵심 정의**: 거대한 레거시 모놀리스 애플리케이션을 한 번에 재작성(Big Bang)하지 않고, 앞단에 프록시/파사드(API Gateway, ALB)를 두어 기능 하나씩 신규 마이크로서비스로 점진적 대체하는 현대화 패턴입니다.
- **동작 원리**: `/orders/*` 경로만 신규 ECS/Lambda 마이크로서비스로 라우팅하고 나머지 경로는 기존 모놀리스로 유지하다가, 모든 기능이 이전되면 모놀리스를 종료(`Retire`)합니다.

### 4.6 EventBridge Pipes · Step Functions · SQS DLQ
- **핵심 정의**: 대규모 분산 워크로드의 **비동기 디커플링 및 오케스트레이션** 조합입니다.
- **동작 원리**: **EventBridge Pipes**는 SQS/Kinesis/DynamoDB Streams에서 이벤트를 받아 필터링·보강 후 Step Functions/SNS로 코드 없이 연결합니다. **Step Functions**는 표준(Standard: 최대 1년, Exactly-once, 감사 이력)과 익스프레스(Express: 최대 5분, 초고처리량, 비용 절감) 워크플로우로 보상 트랜잭션(Saga 패턴)을 구현합니다.

### 4.7 AWS Systems Manager (Patch Manager · Automation · Session Manager)
- **핵심 정의**: 수천 대의 EC2 및 온프레미스 서버를 SSH/Bastion 포트 개방 없이 중앙에서 보안 패치·자동 복구·세션 감사하는 운영 허브입니다.
- **동작 원리**: **Session Manager**는 IAM + CloudTrail/S3 세션 로깅으로 SSH 키 없는 접속을 제공하며, **Automation Runbook**은 AWS Config 비준수 감지 시 EventBridge를 통해 자동 복구(예: 퍼블릭 S3 자동 차단)를 실행합니다.

### 4.8 Compute Optimizer & Savings Plans Discount Sharing
- **핵심 정의**: ML 기반 워크로드 프로파일링으로 과도하게 프로비저닝된 EC2/EBS/Lambda/ECS 크기를 줄이는 **Compute Optimizer**와, 조직 내 다중 계정 간 약정 할인을 공유/제한하는 **Savings Plans Discount Sharing**입니다.
- **실전/시험 함정**: 특정 사업부 계정이 구매한 Reserved Instance/Savings Plans 할인이 다른 부서 계정으로 새어나가지 않게 하려면 Management Account Billing 설정에서 **Discount Sharing을 해당 계정 그룹으로 제한**해야 합니다.

### 4.9 AWS Well-Architected Tool & Resilience Hub
- **핵심 정의**: 6대 원칙(운영 우수성, 보안, 안정성, 성능 효율, 비용 최적화, 지속가능성) 기준으로 아키텍처를 주기적 평가하는 **Well-Architected Tool**과, 실제 배포된 스택의 RTO/RPO 달성 여부를 지속 검증·카오스 테스트(FIS 연계)하는 **AWS Resilience Hub**입니다.
