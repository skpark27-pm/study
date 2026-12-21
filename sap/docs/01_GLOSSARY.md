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


---

## 제5장. 고성능 컴퓨팅 · 컨테이너 · 서버리스 · 데이터 통합 (Domain 2 & 3)

### 5.1 Amazon VPC Lattice
- **핵심 정의**: 다중 계정, 다중 VPC(심지어 **CIDR이 겹치는 VPC** 포함), 그리고 **ECS·EKS·Lambda·EC2** 이기종 컴퓨트 간 L7 HTTP/HTTPS/gRPC 서비스-투-서비스 통신을 라우팅 테이블이나 TGW 복잡성 없이 통합 연결하는 애플리케이션 네트워킹 서비스입니다.
- **동작 원리**: Service Network에 여러 서비스와 VPC를 연결하고 IAM 기반 **Auth Policy** 로 미세한 제로 트러스트 접근 제어를 적용하며, 가중치 기반 블루/그린 라우팅도 기본 지원합니다.
- **실전/시험 함정**: "서로 다른 AWS 계정의 EKS 클러스터와 Lambda 함수가 IP 대역 중복 VPC 환경에서 mTLS·IAM 인증으로 통신해야 한다" → VPC Peering/TGW가 아니라 **Amazon VPC Lattice**가 정답입니다.

### 5.2 Amazon FSx for Lustre & Elastic Fabric Adapter (EFA)
- **핵심 정의**: 대규모 ML 학습, 자율주행 시뮬레이션, 유전체 분석 등 HPC 워크로드에 수백 GB/s 처리량과 서브-밀리초 지연을 제공하는 병렬 파일 시스템(**FSx for Lustre**)과 OS 커널 우회(RDMA) 네트워크 인터페이스(**EFA**)입니다.
- **동작 원리**: FSx for Lustre는 **S3 Data Repository Association (DRA)** 로 S3 버킷과 양방향 동기화(Lazy Loading)하며, 작업 완료 후 S3로 결과를 내보내고 Lustre 클러스터를 삭제해 비용을 아낍니다.

### 5.3 Amazon FSx for NetApp ONTAP vs FSx for Windows File Server
- **핵심 정의**: 온프레미스 NetApp ONTAP의 **SnapMirror** 복제, 멀티프로토콜(NFS + SMB + iSCSI), 중복제거/압축을 그대로 제공하는 **FSx for ONTAP**과, Active Directory · SMB · NTFS ACL · DFS-R을 네이티브 지원하는 **FSx for Windows**입니다.
- **실전/시험 함정**: Linux와 Windows 클라이언트가 **동일한 파일 볼륨을 동시에 마운트**해야 하는 마이그레이션에는 **FSx for NetApp ONTAP**이 가장 적합합니다.

### 5.4 Amazon RDS Proxy
- **핵심 정의**: AWS Lambda 등 서버리스 애플리케이션이 폭주할 때 수만 개의 동시 DB 연결 요청을 소수의 **재사용 가능한 데이터베이스 커넥션 풀**로 다중화(Multiplexing)해 RDS/Aurora CPU 고갈을 막는 완전 관리형 프록시입니다.
- **동작 원리**: 장애 발생 시 애플리케이션의 DNS 캐시 재조회 없이 즉시 대기 인스턴스로 연결을 전환해 **페일오버 다운타임을 최대 66% 단축**하며, Secrets Manager + IAM Auth 통합을 강제할 수 있습니다.

### 5.5 Amazon ElastiCache (Valkey/Redis) vs DynamoDB Accelerator (DAX)
- **핵심 정의**: 범용 초저지연 인메모리 캐시·세션 저장소·리더보드(Sorted Set)·분산 락(**ElastiCache**)과, DynamoDB API와 100% 호환되는 전용 Write-Through 캐시(**DAX**)입니다.
- **실전/시험 함정**: **강한 일관성(Strongly Consistent Reads)** 이 필수이거나 **쓰기 비율이 압도적으로 높은** DynamoDB 워크로드에는 DAX가 캐시 무효화 오버헤드로 부적합하며, DAX는 최종 일관성(Eventually Consistent) 읽기 가속에 특화되어 있습니다.

### 5.6 AWS Zero-ETL Integrations (Aurora / RDS / DynamoDB → Redshift / OpenSearch)
- **핵심 정의**: 복잡한 Glue ETL 잡이나 Kinesis 파이프라인을 직접 구축·운영하지 않고도 운영 OLTP 데이터베이스의 변경 데이터를 **수 초 내로 Amazon Redshift 또는 OpenSearch Service에 자동 복제**하는 완전 관리형 기능입니다.
- **실전/시험 함정**: "운영 중인 Aurora MySQL에 분석 쿼리 부하를 주지 않으면서, 최소 운영 오버헤드로 Redshift에서 준실시간 BI를 조회하라" → **Aurora Zero-ETL Integration with Redshift**가 정답입니다.

### 5.7 Amazon CloudFront Origin Access Control (OAC) & Origin Shield
- **핵심 정의**: S3 버킷과 ALB를 퍼블릭에서 완전히 차단하고 CloudFront만 접근하게 하는 최신 보안 표준(**OAC**)과, 전 세계 여러 리전 엣지 캐시(REC) 앞에 단일 중앙 캐시 계층을 추가해 오리진 부하를 극적으로 줄이는 **Origin Shield**입니다.
- **실전/시험 함정**: 구식 OAI(Origin Access Identity)는 **SSE-KMS로 암호화된 S3 객체 복호화 및 S3 MRAP 연동, 최신 리전 SigV4**를 지원하지 않으므로 시험에서는 항상 **OAC**를 선택해야 합니다.

### 5.8 CloudFront Functions vs Lambda@Edge
- **핵심 정의**: CloudFront 엣지에서 실행되는 두 가지 서버리스 엣지 컴퓨팅 옵션입니다.
- **동작 원리**: **CloudFront Functions**는 전 세계 600+ 엣지 로케이션에서 1ms 미만으로 실행(JS 전용, Viewer Request/Response 한정, 네트워크 호출/파일시스템 불가 — **헤더 조작·URL 리다이렉트·JWT 검증**에 최적, 비용 1/6). **Lambda@Edge**는 Regional Edge Cache에서 실행(Node.js/Python, Origin Request/Response 지원, 외부 DB/API 호출 및 동적 이미지 리사이징 가능).

### 5.9 AWS Fault Injection Service (FIS)
- **핵심 정의**: 프로덕션과 유사한 환경에 제어된 장애(EC2 중단, AZ 네트워크 블랙홀, RDS 페일오버, EKS Pod 삭제, API 스로틀링)를 주입해 아키텍처의 **실제 복원력과 알람·자동 복구 동작을 검증**하는 카오스 엔지니어링 서비스입니다.
- **동작 원리**: CloudWatch Alarm 기반 **Stop Condition**을 설정해 실험 중 실제 서비스 임계치가 무너지면 장애 주입을 즉시 자동 중단합니다.

### 5.10 AWS Outposts & AWS Local Zones & AWS Wavelength
- **핵심 정의**: 온프레미스 데이터센터 내부에 AWS 하드웨어 랙을 설치해 한 자릿수 ms 지연과 로컬 데이터 거주지 규제를 충족하는 **AWS Outposts**, 대도시권(서울/도쿄 외 지역 포함)에 컴퓨팅을 전진 배치하는 **Local Zones**, 그리고 5G 통신사 기지국(MEC) 내부에 임베드해 모바일 초저지연을 구현하는 **Wavelength**입니다.

---

## 제6장. 엔터프라이즈 보안 · 마이그레이션 · 거버넌스 심화 (Domain 1, 3, 4)

### 6.1 AWS Organizations SCP vs RCP vs IAM Access Analyzer
- **핵심 정의**: IAM/리소스 정책에 의도치 않은 외부/크로스 계정 접근이 열려 있는지 수학적 추론(Zelkova 자동 추론 엔진)으로 검증하는 **IAM Access Analyzer**입니다.
- **동작 원리**: **External Access Analyzer**로 S3·KMS·IAM Role·SQS의 외부 공개를 탐지하고, **Unused Access Analyzer**로 90일 이상 미사용 역할/권한을 식별해 최소 권한(PoLP)으로 축소합니다. 또한 CI/CD 파이프라인에서 `ValidatePolicy`로 배포 전 문법·보안 오류를 사전 차단합니다.

### 6.2 AWS Certificate Manager Private Certificate Authority (ACM PCA)
- **핵심 정의**: 조직 내부 서비스(mTLS, 사내 웹, IoT 디바이스, Kubernetes Cert-Manager)를 위한 사설 Root/Subordinate CA 계층을 구축하고, **AWS RAM**으로 전사 계정에 공유해 사설 인증서를 자동 발급·갱신하는 서비스입니다.

### 6.3 Amazon GuardDuty Extended Threat Detection & Malware Protection
- **핵심 정의**: CloudTrail, VPC Flow Logs, DNS Logs, EKS Audit Logs, S3 Data Events, RDS Login Events를 상관 분석해 다단계 공격 시퀀스(Attack Sequence)를 탐지하고, 감염 의심 EC2/EBS·S3 업로드 객체를 에이전트 없이 스냅샷 스캔(**Malware Protection**)합니다.

### 6.4 AWS Audit Manager & AWS Artifact
- **핵심 정의**: AWS 리소스 설정과 CloudTrail 로그를 SOC 2, PCI-DSS, ISO 27001, HIPAA 프레임워크에 맞춰 **자동으로 감사 증적(Evidence) 수집·보고서 생성**하는 **Audit Manager**와, AWS 자체의 제3자 보안 인증서(SOC 2 Type II 리포트, BAA 계약)를 다운로드하는 포털 **AWS Artifact**입니다.

### 6.5 AWS Config Conformance Packs
- **핵심 정의**: 수십 개의 AWS Config 규칙과 SSM Automation 자동 복구(Remediation) 문서를 **단일 YAML 템플릿**으로 패키징해 Organizations 전체 계정에 일괄 배포하는 컴플라이언스 번들입니다.

### 6.6 AWS Migration Evaluator & Application Discovery Service (ADS)
- **핵심 정의**: 온프레미스 서버의 실제 성능 메트릭과 소프트웨어 라이선스 비용을 수집해 클라우드 이전 TCO를 산출하는 **Migration Evaluator**와, 서버 간 TCP 네트워크 종속성 및 프로세스 관계를 매핑해 마이그레이션 웨이브(Wave)를 그룹핑하는 **ADS**입니다.

### 6.7 AWS App2Container (A2C) & Mainframe Modernization
- **핵심 정의**: 레거시 VM의 Java/ASP.NET 앱을 컨테이너(ECS/EKS)로 자동 패키징하는 **App2Container**와, IBM z/OS COBOL 메인프레임 워크로드를 자동 리팩토링(Blu Age) 또는 리플랫폼(Micro Focus)하는 **AWS Mainframe Modernization**입니다.

### 6.8 AWS Data Exports (CUR 2.0) & AWS Cost Categories
- **핵심 정의**: 기존 Cost & Usage Report의 차세대 버전으로, SQL 기반 컬럼 선택과 Parquet 자동 변환을 지원해 S3 + Athena로 정밀 FinOps 분석을 수행하는 **Data Exports (CUR 2.0)** 와, 계정·태그·서비스를 사업부/환경별 논리적 비용 버킷으로 매핑하는 **Cost Categories**입니다.

### 6.9 AWS Budgets Actions & Anomaly Detection
- **핵심 정의**: 예산 임계치 초과 시 이메일/SNS 경고뿐 아니라 **자동으로 IAM/SCP 정책을 적용해 신규 리소스 생성을 차단하거나 EC2/RDS를 중지**하는 **Budgets Actions**, 그리고 ML로 계절성·추세를 학습해 평소와 다른 급격한 비용 스파이크(예: NAT Gateway 루프, 잘못된 Bedrock/SageMaker 호출)를 탐지하는 **Cost Anomaly Detection**입니다.

### 6.10 Amazon Bedrock Guardrails & VPC PrivateLink for GenAI
- **핵심 정의**: 엔터프라이즈 생성형 AI 아키텍처에서 유해 콘텐츠·PII(주민번호/카드번호)·프롬프트 인젝션·환각(Contextual Grounding Check)을 모델과 분리해 중앙 통제하는 **Bedrock Guardrails**와, 프롬프트·응답 데이터가 퍼블릭 인터넷을 절대 거치지 않고 사내 VPC 내부에서 완결되도록 하는 **Bedrock Interface VPC Endpoint (PrivateLink)** 입니다.

### 6.11 AWS Backup Cross-Region & Cross-Account Air-Gapped Vault
- **핵심 정의**: 랜섬웨어 방어를 위해 Organizations 전 계정의 EBS·RDS·DynamoDB·EFS·S3 백업을 중앙 보안 계정의 **Logical Air-Gapped Vault** + **Backup Vault Lock (Compliance Mode WORM)** 으로 복제해, 설령 워크로드 계정의 Root/Admin이 탈취되더라도 백업 삭제를 원천 불가능하게 만드는 불변 DR 아키텍처입니다.

### 6.12 NAT Gateway 비용 최적화: Gateway VPC Endpoint vs Egress-Only IGW
- **핵심 정의**: 프라이빗 서브넷의 EC2/ECS가 동일 리전 S3·DynamoDB에 접근할 때 NAT Gateway를 경유하면 GB당 데이터 처리 요금이 부과되지만, **S3/DynamoDB Gateway VPC Endpoint (완전 무료!)** 를 라우팅 테이블에 추가하면 NAT Gateway 비용과 대역폭 병목을 동시에 0으로 줄일 수 있습니다. 또한 IPv6 아웃바운드 전용 통신에는 **Egress-Only Internet Gateway (완전 무료)** 를 사용합니다.


---

## 제7장. 멀티 계정 · 네트워킹 · 데이터 · GenAI 엔터프라이즈 심화 용어 (20+ 추가)

### 7.1 Amazon VPC IPAM (IP Address Manager)
- **핵심 정의**: AWS Organizations 전체 계정과 다중 리전에 걸친 IPv4/IPv6 CIDR 계획을 중앙 자동화하고 중복 할당을 방지하는 관리형 IPAM 서비스입니다.
- **동작 원리**: 최상위 Pool(`10.0.0.0/8`)에서 리전/환경별 하위 Pool을 쪼개어 워크로드 계정에 자동 배정하며, CloudFormation/Terraform과 연동해 수동 스프레드시트 IP 관리를 제거합니다.

### 7.2 BFD (Bidirectional Forwarding Detection) on Direct Connect
- **핵심 정의**: Direct Connect BGP 피어링에서 물리/논리 링크 단절을 **밀리초 단위(약 900ms~1초)** 로 감지해 백업 회선으로 초고속 페일오버하는 경량 헬스체크 프로토콜입니다.
- **실전/시험 함정**: BFD 없이 기본 BGP Hold Timer만 쓰면 회선 단절 감지에 최대 **90초**가 소요되어 실시간 금융/음성 트래픽이 끊깁니다.

### 7.3 MACsec (IEEE 802.1AE) on Direct Connect
- **핵심 정의**: Dedicated Direct Connect **10Gbps / 100Gbps** 물리 링크 구간을 L2 계층에서 라인 레이트(속도 저하 없이)로 AES-256-GCM 암호화하는 하드웨어 보안 표준입니다.
- **실전/시험 함정**: Hosted Connection(파트너 경유)이나 1Gbps 미만 회선에서는 MACsec이 지원되지 않으며, 이 경우 Public VIF 위 IPsec VPN을 사용합니다.

### 7.4 Amazon Verified Access
- **핵심 정의**: AWS Zero Trust 원칙에 기반하여 **VPN 클라이언트 없이** 사내 웹 애플리케이션에 접근할 수 있게 해주는 관리형 L7 액세스 프록시입니다.
- **동작 원리**: 사용자 신원(IAM Identity Center/OIDC)과 디바이스 보안 상태(CrowdStrike, Jamf 등 EDR)를 매 HTTP 요청마다 실시간 평가하는 Cedar 정책 언어로 접근을 통제합니다.

### 7.5 AWS IAM Identity Center (ABAC & Permission Sets)
- **핵심 정의**: 조직 전체 AWS 계정의 인간 사용자 접근을 단일 포털에서 통합 관리하고, IdP의 사용자 속성(`Department`, `CostCenter`)을 `aws:PrincipalTag`로 전달해 동적 권한 제어를 구현하는 SSO 허브입니다.

### 7.6 Confused Deputy Problem (`aws:SourceArn` & `aws:SourceAccount`)
- **핵심 정의**: 권한이 높은 AWS 서비스(예: S3 복제, CloudTrail, EventBridge)가 제3자의 요청에 속아 내 계정의 리소스에 접근하는 취약점입니다.
- **방어 수단**: 서비스에 부여하는 Resource Policy의 `Condition`에 반드시 **`aws:SourceArn`** 과 **`aws:SourceAccount`** 를 명시해야 합니다.

### 7.7 S3 Replication Time Control (S3 RTC) & Batch Replication
- **핵심 정의**: Cross-Region Replication(CRR) 시 새로 업로드되는 객체의 99.99%를 **15분 이내(대부분 수 초)** 에 대상 리전으로 복제 완료하도록 **SLA를 보장**하는 기능(**S3 RTC**)과, 복제 설정 이전에 **이미 존재하던 과거 객체**들을 일괄 소급 복제하는 **S3 Batch Replication**입니다.
- **실전/시험 함정**: 버킷에 CRR을 켜더라도 **기존에 들어있던 객체는 자동 복제되지 않으므로** 반드시 **S3 Batch Replication** 작업을 별도로 실행해야 합니다!

### 7.8 Aurora I/O-Optimized vs Aurora Standard
- **핵심 정의**: Aurora 스토리지 I/O 요청 건당 과금 대신 컴퓨트/스토리지 단가에 I/O 비용을 무제한 포함하는 **Aurora I/O-Optimized** 요금 모델입니다.
- **실전/시험 함정**: 전체 DB 비용 중 **I/O 비용이 25%를 초과**하는 I/O 집약적(대량 쓰기/읽기) 워크로드에서는 Aurora I/O-Optimized 전환 시 즉시 최대 40% 비용이 절감됩니다.

### 7.9 Amazon DynamoDB On-Demand vs Provisioned + Auto Scaling
- **핵심 정의**: 용량 계획 없이 초당 수만 요청 급증을 즉시 흡수하는 **On-Demand**(요청당 과금)와, 예측 가능한 트래픽에서 최대 70% 저렴한 **Provisioned + Auto Scaling** 모드입니다.
- **실전/시험 함정**: 하루 1~2회 짧은 시간에 트래픽이 100배 폭증하는 예측 불가 워크로드에는 Auto Scaling 반응 지연으로 스로틀링이 발생할 수 있으므로 **On-Demand**가 정답입니다.

### 7.10 AWS Lambda SnapStart & Provisioned Concurrency
- **핵심 정의**: Java/Python/.NET 함수의 초기화 메모리/디스크 상태를 암호화 스냅샷으로 캐싱해 추가 비용 없이 Cold Start를 서브초 단위로 줄이는 **SnapStart**와, 지정된 수의 실행 환경을 항상 Warm 상태로 유지해 0ms 지연을 보장하는 **Provisioned Concurrency**입니다.

### 7.11 Amazon EKS Karpenter vs Cluster Autoscaler
- **핵심 정의**: Pod 스케줄링 실패(Pending)를 감지해 ASG를 거치지 않고 EC2 Fleet API로 직접 최적 인스턴스(Spot/Graviton/On-Demand)를 수십 초 만에 기동하고, 빈 노드를 자동 통합(Consolidation)해 비용을 대폭 줄이는 **Karpenter**입니다.

### 7.12 AWS Glue Schema Registry & Glue Data Quality
- **핵심 정의**: Kafka/MSK/Kinesis 스트리밍 데이터의 Avro/JSON/Protobuf 스키마 호환성(Backward/Forward/Full)을 중앙 검증하는 **Schema Registry**와, DQDL(Data Quality Definition Language) 규칙으로 이상 데이터 유입을 차단하는 **Glue Data Quality**입니다.

### 7.13 Amazon Redshift Data Sharing & RA3 Managed Storage
- **핵심 정의**: 컴퓨트(Compute)와 S3 기반 관리형 스토리지(Managed Storage)를 분리한 **RA3 노드**를 기반으로, 데이터를 복제하지 않고 여러 Redshift 클러스터/계정 간에 실시간 읽기 전용 데이터를 공유하는 **Redshift Data Sharing**입니다.

### 7.14 AWS PrivateLink Endpoint Service (Cross-Account SaaS)
- **핵심 정의**: NLB(Network Load Balancer) + VPC Endpoint Service 조합으로, 소비자 계정의 VPC에 Interface Endpoint(ENI)를 생성하게 해 인터넷이나 TGW 없이 사설 망으로 B2B SaaS API를 안전하게 제공하는 패턴입니다.

### 7.15 AWS Resource Access Manager (RAM)
- **핵심 정의**: Shared VPC 서브넷, Transit Gateway, Route 53 Resolver 규칙, Aurora 클러스터, ACM PCA 등을 조직 내 다중 계정에 중복 생성 없이 공유해 비용과 IP 낭비를 막는 서비스입니다.

### 7.16 AWS Network Firewall (Stateful Suricata & TLS Inspection)
- **핵심 정의**: VPC 경계에서 L3~L7 상태 저장 패킷 검사, Suricata IPS 규칙, 그리고 TLS 복호화/재암호화(TLS Inspection)를 통해 암호화된 페이로드 내부의 악성 C2 통신까지 차단하는 관리형 방화벽입니다.

### 7.17 AWS Nitro Enclaves
- **핵심 정의**: EC2 인스턴스 내부에 CPU와 메모리가 완전히 격리된(네트워크·스토리지·SSH 접근 불가) 암호화 가상 머신 공간을 만들어, 주민번호·개인키·AI 추론 데이터 같은 초고민감 데이터를 호스트 OS 관리자(Root)조차 볼 수 없게 보호하는 기밀 컴퓨팅 기능입니다.

### 7.18 AWS Step Functions Distributed Map
- **핵심 정의**: S3 버킷에 저장된 수백만 개의 파일(CSV, JSON, Parquet, 이미지)을 최대 **10,000개의 병렬 Child Workflow** 로 자동 분할 처리하는 대규모 서버리스 배치 오케스트레이션 기능입니다.

### 7.19 Amazon Bedrock Cross-Region Inference & Knowledge Bases
- **핵심 정의**: 단일 리전의 토큰/분당 요청 한도(TPM/RPM) 스로틀링을 피하기 위해 동일 권역 내 타 리전 Bedrock 용량으로 자동 분산 라우팅하는 **Cross-Region Inference Profile**과, S3+OpenSearch Serverless 기반 완전 관리형 RAG 파이프라인 **Knowledge Bases**입니다.

### 7.20 AWS Clean Rooms
- **핵심 정의**: 두 개 이상의 기업(예: 유통사 + 광고주)이 서로의 원본 고객 데이터를 복제하거나 상대방에게 노출하지 않고도, 암호화·차분 프라이버시(Differential Privacy) 보호 하에 공통 고객 인사이트를 SQL/ML로 공동 분석하는 협업 환경입니다.


---

## 제8장. SAP-C03 실전 아키텍처 심화 용어 15선 (30,000자+ 완결판)

### 8.1 AWS Verified Access vs AWS Client VPN
- **핵심 정의**: VPN 클라이언트 없이 Okta/Entra ID + 디바이스 EDR(CrowdStrike/Jamf) 신뢰 점수 기반의 Cedar 정책으로 사내 웹 앱에 접속하는 **Verified Access**와, SSH/RDP/DB 등 L3/L4 포트 접속이 필요할 때 OpenVPN 프로토콜로 VPC에 연결하는 **Client VPN**입니다.
- **실전/시험 함정**: 사내 웹 어드민(HTTPS)만 접속하면 되는데 Client VPN을 띄우는 것보다 운영 오버헤드가 적은 해답은 **Verified Access** 또는 **CloudFront + ALB + OIDC**입니다.

### 8.2 AWS Wavelength vs AWS Local Zones vs AWS Outposts
- **핵심 정의**: 5G 통신사 기지국(MEC) 내부에 임베드해 모바일 초저지연(<10ms)을 구현하는 **Wavelength**, 대도시권에 컴퓨팅을 전진 배치하는 **Local Zones**, 온프레미스 데이터센터 랙에 AWS 하드웨어를 직접 설치하는 **AWS Outposts**입니다.

### 8.3 Amazon Route 53 Traffic Flow & Alias Records
- **핵심 정의**: Geolocation, Latency, Weighted, Failover 정책을 시각적 트리로 조합하는 **Traffic Flow**와, Zone Apex(`example.com`)에 CNAME 대신 CloudFront/ALB/S3를 무료 쿼리로 매핑하는 **Alias Record**입니다.

### 8.4 AWS Step Functions Standard vs Express & Distributed Map
- **핵심 정의**: 최대 1년·Exactly-once·감사 이력 보장의 **Standard**(결제/Saga 필수), 최대 5분·초고속 대량 이벤트용 **Express**, 그리고 S3 수백만 파일을 최대 10,000개 병렬 워커로 처리하는 **Distributed Map**입니다.

### 8.5 Amazon EventBridge Global Endpoints & Pipes
- **핵심 정의**: 리전 장애 시 Route 53 헬스체크와 연동해 이벤트 수집을 보조 리전 Event Bus로 자동 페일오버하는 **Global Endpoints**와, SQS/Kinesis/DDB Streams를 필터링·보강해 대상 서비스로 코드 없이 연결하는 **EventBridge Pipes**입니다.

### 8.6 AWS Elastic Beanstalk vs AWS App Runner vs ECS Fargate
- **핵심 정의**: Docker 이미지만 주면 ALB·TLS·오토스케일링을 완전 자동화하는 **App Runner**, EC2/ALB 세부 제어 및 `.ebextensions` 커스터마이징이 필요한 **Elastic Beanstalk**, 대규모 마이크로서비스 오케스트레이션 표준 **ECS on Fargate**입니다.

### 8.7 Amazon MSK (Provisioned vs Serverless) & Kinesis Data Streams
- **핵심 정의**: 기존 Apache Kafka 생태계(Connect, MirrorMaker 2) 무수정 이전에 쓰는 **Amazon MSK**, 그리고 서버리스 샤드 관리와 365일 보존을 지원하는 **Kinesis Data Streams (On-Demand)** 입니다.

### 8.8 Amazon OpenSearch Serverless & Zero-ETL from DynamoDB/S3
- **핵심 정의**: OCU(OpenSearch Compute Unit) 기반 자동 확장 검색/벡터 엔진 **OpenSearch Serverless**와, DynamoDB 변경분을 파이프라인 코드 없이 실시간 인덱싱하는 **Zero-ETL Integration**입니다.

### 8.9 AWS Glue Crawlers · Glue Studio · Glue Data Quality
- **핵심 정의**: S3 데이터 스키마를 자동 추론해 Data Catalog를 갱신하는 **Crawler**, 시각적 PySpark ETL **Glue Studio**, 그리고 DQDL 규칙으로 이상 레코드를 격리하는 **Glue Data Quality**입니다.

### 8.10 AWS Lake Formation LF-Tags (TBAC)
- **핵심 정의**: 수천 개 테이블과 컬럼에 일일이 IAM 정책을 붙이는 대신 `Sensitivity=Confidential` 같은 **LF-Tag**를 붙여 조직 전체 데이터 레이크 권한을 확장 가능하게 관리하는 태그 기반 접근 제어(TBAC)입니다.

### 8.11 Amazon EMR on EKS vs EMR Serverless
- **핵심 정의**: 기존 Kubernetes(EKS) 클러스터 유휴 자원을 Spark 작업과 공유하는 **EMR on EKS**와, 클러스터 프로비저닝 없이 Spark/Hive 잡을 즉시 실행·종료하는 **EMR Serverless**입니다.

### 8.12 AWS License Manager & Dedicated Hosts (BYOL)
- **핵심 정의**: 온프레미스 Windows/SQL Server/Oracle 코어·소켓 기반 영구 라이선스를 AWS Dedicated Hosts에 할당하고 라이선스 규정 준수를 강제·추적하는 거버넌스 서비스입니다.

### 8.13 AWS Well-Architected Framework 6 Pillars
- **핵심 정의**: ① Operational Excellence(운영 우수성), ② Security(보안), ③ Reliability(안정성), ④ Performance Efficiency(성능 효율), ⑤ Cost Optimization(비용 최적화), ⑥ Sustainability(지속가능성) — 모든 `SAP-C03` 트레이드오프 문제의 판단 기준입니다.

### 8.14 AWS Resilience Hub & AWS Systems Manager Incident Manager
- **핵심 정의**: 배포된 애플리케이션의 실제 RTO/RPO 달성 가능성을 지속 평가하고 FIS 실험을 추천하는 **Resilience Hub**와, 장애 발생 시 온콜 에스컬레이션·런북 자동 실행·포스트모템을 통합하는 **Incident Manager**입니다.

### 8.15 Amazon Q Developer & Bedrock Agents
- **핵심 정의**: IDE/CLI/AWS 콘솔에서 아키텍처 트러블슈팅·코드 변환(Java 8→17, .NET 포팅)을 지원하는 **Amazon Q Developer**와, ReAct 루프 + Knowledge Bases + Lambda Action Groups로 기업 업무를 자율 실행하는 **Bedrock Agents**입니다.


### 8.16 AWS DataSync Discovery & Snowcone / Transfer Family
- **핵심 정의**: 온프레미스 스토리지(NetApp, Dell EMC, NFS/SMB)의 실제 용량·성능·접근 패턴을 자동 분석해 이관 계획을 세우는 **DataSync Discovery**, 8TB~14TB 초소형 엣지 장치 **Snowcone**, 그리고 기존 SFTP/FTPS/AS2 B2B 파일 전송 파이프라인을 코드 변경 없이 S3/EFS로 이관하는 완전 관리형 **AWS Transfer Family**입니다.
- **실전/시험 함정**: 파트너사가 여전히 SFTP/AS2 프로토콜만 지원하고 S3 API를 호출할 수 없을 때 EC2에 직접 OpenSSH 서버를 띄우지 말고 **AWS Transfer Family (VPC Endpoint + Custom Identity Provider)** 를 선택합니다.

### 8.17 Amazon VPC Lattice vs AWS PrivateLink vs Transit Gateway
- **핵심 정의**:
  - **Transit Gateway**: L3 IP 라우팅 허브-스포크 (CIDR 중복 불가).
  - **AWS PrivateLink**: L4 NLB 기반 특정 서비스 포트 단방향 사설 노출 (CIDR 중복 허용).
  - **Amazon VPC Lattice**: L7 HTTP/gRPC 서비스 메시형 통신, **CIDR 중복 허용 + EKS/ECS/Lambda/EC2 이기종 통합 + IAM Auth Policy + 가중치 카나리 라우팅**.
- **실전/시험 함정**: "CIDR이 겹치는 여러 계정의 EKS 파드와 Lambda가 서로 HTTP API를 호출하며 요청 경로별 세밀한 IAM 인증이 필요하다" → **VPC Lattice**가 정답입니다.


### 8.18 AWS CloudTrail Lake vs Athena over S3
- **핵심 정의**: CloudTrail 이벤트를 별도 Glue Crawler/Athena 테이블 구성 없이 **최대 7~10년 불변 저장(Immutable Lake)** 하며 SQL로 즉시 조회하는 관리형 보안 데이터 레이크(**CloudTrail Lake**)입니다.
- **실전/시험 함정**: 다중 계정 조직 전체의 API 감사 로그를 7년 보존하면서 즉각적인 SQL 침해 조사가 필요하면 **CloudTrail Lake (Organization Event Data Store)** 가 운영 오버헤드가 가장 적습니다.
