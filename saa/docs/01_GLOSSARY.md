# 📖 AWS 클라우드 아키텍처 대백과 교재 & 용어사전

> **실무 아키텍트 & AI PM을 위한 6대 영역 70+ 핵심 서비스·아키텍처 용어 총정리**  
> 상단 검색창에서 서비스명(`VPC`, `OAC`, `KMS`, `Aurora`, `Bedrock`, `NAT`, `Spot`, `Valkey` 등)이나 키워드를 입력해 즉시 필터링할 수 있습니다.

---

## 제1장. ID · 보안 · 암호화 · 거버넌스 (Identity & Security)

### 1.1 IAM Identity Center (구 AWS SSO)
- **정의**: [AWS Organizations](https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html) 환경에서 임직원(Workforce)의 다중 AWS 계정 및 앱(SageMaker Unified Studio, Bedrock 등) 접근을 중앙 통합 관리하는 표준 서비스입니다.
- **실무 핵심**: Okta/Entra ID 등 외부 IdP(SAML 2.0/OIDC)와 연동해 **Permission Set**을 통해 단기 IAM Role을 발급함으로써, 유출 위험이 큰 장기 IAM User Access Key를 완전히 제거합니다.

### 1.2 STS (Security Token Service) & `AssumeRole`
- **정의**: [STS `AssumeRole`](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html) API를 통해 15분~12시간 유효한 임시 보안 자격 증명(`AccessKeyId`, `SecretAccessKey`, `SessionToken`)을 발급합니다.
- **실무 핵심**: 크로스 계정 접근, EC2 Instance Profile, EKS Pod Identity/IRSA, Lambda Execution Role 모두 내부적으로 STS 임시 토큰을 사용합니다.

### 1.3 AWS Organizations & SCP (Service Control Policies)
- **정의**: [SCP](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html)는 조직(OU) 또는 멤버 계정에 적용되는 **최대 권한 가드레일**입니다.
- **핵심 함정**:
  1. SCP는 권한을 **직접 부여하지 않으며**(Allow만 설정해도 IAM Policy가 없으면 거부), 최대 허용 경계만 제한합니다.
  2. 멤버 계정의 **Root 사용자에도 적용**되지만, **Management(관리) 계정에는 적용되지 않습니다.**

### 1.4 IAM Permissions Boundary (권한 경계)
- **정의**: IAM 사용자/역할에 부착해 해당 주체가 가질 수 있는 최대 권한 상한선을 설정합니다. 유효 권한 = `Identity Policy ∩ Permissions Boundary`.
- **실무 용도**: 개발팀에 IAM Role 생성 권한을 위임하되, 스스로 관리자 권한(`AdministratorAccess`)으로 권한 상승(Privilege Escalation)하는 것을 차단할 때 필수입니다.

### 1.5 AWS KMS (Key Management Service) & 봉투 암호화 (Envelope Encryption)
- **정의**: [KMS](https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html)는 FIPS 140-3 검증 HSM 내부에 KMS Key(구 CMK)를 안전하게 보관하며, 대용량 데이터는 평문 **DEK(Data Encryption Key)**로 빠르게 암호화한 뒤 DEK 자체를 KMS Key로 암호화해 데이터 옆에 저장합니다.
- **비용 팁**: S3 SSE-KMS 사용 시 **S3 Bucket Keys**를 활성화하면 KMS API 호출 비용을 최대 **99%** 절감할 수 있습니다.

### 1.6 AWS Secrets Manager vs Systems Manager Parameter Store
- **Secrets Manager**: DB 비밀번호·API 키 전용. **Lambda 기반 자동 로테이션(Automatic Rotation)** 및 RDS/Redshift 네이티브 연동 제공 (시크릿당 \$0.40/월).
- **Parameter Store**: 일반 앱 설정값 + KMS 암호화 `SecureString` 지원. 계층형 경로(`/prod/ai/model_id`) 관리 가능, **Standard 티어 무료**, 단 네이티브 자동 로테이션은 없음.

### 1.7 SecOps 5대 서비스 비교 (CloudTrail · Config · GuardDuty · Macie · Security Hub · Inspector)
- **CloudTrail**: *"누가, 언제, 어떤 AWS API를 호출했는가?"* — 계정 감사 로그.
- **AWS Config**: *"리소스 설정이 언제 어떻게 바뀌었고 규정을 준수하는가?"* — 설정 드리프트 추적 & 자동 복구.
- **Amazon GuardDuty**: ML/위협 인텔리전스 기반 지능형 침해 탐지(CloudTrail, VPC Flow, DNS, S3, EKS 분석).
- **Amazon Macie**: S3 버킷 내 주민번호·신용카드 등 **PII 민감정보 자동 탐지**.
- **Amazon Inspector**: EC2, ECR 컨테이너 이미지, Lambda 함수의 **CVE 취약점 지속 스캔**.
- **AWS Security Hub**: 위 모든 보안 경보를 ASFF 표준으로 통합하고 CIS/PCI-DSS 준수 점수를 산출하는 중앙 CSPM 대시보드.

---

## 제2장. VPC · 엣지 · 하이브리드 네트워킹 (Networking)

### 2.1 Public / Private / Isolated Subnet
- **Public Subnet**: 라우팅 테이블에 `0.0.0.0/0 → Internet Gateway(IGW)` 경로 존재 (ALB, NAT Gateway 배치).
- **Private Subnet**: `0.0.0.0/0 → NAT Gateway`로 아웃바운드(패치·외부 API)만 허용, 외부 인바운드 차단 (EC2, ECS, EKS 배치).
- **Isolated Subnet**: 인터넷 경로 전무. 오직 VPC Endpoint를 통해서만 AWS 서비스 통신 (RDS, Aurora, 핵심 AI 벡터 DB 배치).

### 2.2 Security Group (SG) vs Network ACL (NACL)
- **Security Group**: **Stateful**(응답 트래픽 자동 허용), ENI/인스턴스 단위, **Allow 규칙만** 존재(기본 Implicit Deny), 다른 SG ID를 소스로 참조 가능.
- **Network ACL**: **Stateless**(인바운드 + 아웃바운드 임시 포트 `1024-65535` 모두 명시 필수), 서브넷 단위, **Allow/Deny 모두 지원**(특정 악성 IP 차단에 활용), 규칙 번호 오름차순 평가(최초 일치 적용).

### 2.3 Gateway VPC Endpoint vs Interface VPC Endpoint (AWS PrivateLink)
- **Gateway Endpoint**: **오직 Amazon S3와 DynamoDB**만 지원. 라우팅 테이블에 Prefix List 주입. **시간당 \$0, 데이터 처리비 \$0 (완전 무료!)** — NAT Gateway 비용 폭탄 제거의 핵심.
- **Interface Endpoint (PrivateLink)**: 서브넷 내 사설 IP를 가진 ENI 생성. Bedrock, KMS, SQS, Secrets Manager 등 대부분의 AWS 서비스와 사내 SaaS를 인터넷 경유 없이 사설 연결. 온프레미스(DX/VPN)에서도 접근 가능.

### 2.4 VPC Peering vs AWS Transit Gateway (TGW) vs VPC Lattice
- **VPC Peering**: 1:1 사설 연결, **비전이성(Non-transitive)**, CIDR 중복 불가, 시간당 무료. 소규모(2~5개 VPC) 적합.
- **Transit Gateway**: 리전 허브 앤 스포크(Hub-and-Spoke) 라우터, **전이적 라우팅** 지원, 수백 개 VPC + VPN + Direct Connect 중앙 통합.
- **Amazon VPC Lattice**: L7 애플리케이션 계층 서비스 네트워킹. 사이드카나 복잡한 TGW 라우팅 없이 크로스 VPC/계정 서비스 간 검색·IAM 인증·관측성을 관리형으로 제공.

### 2.5 CloudFront OAC (Origin Access Control) & VPC Origins
- **OAC**: 구형 OAI를 대체하는 최신 표준. 프라이빗 S3 버킷(SSE-KMS 암호화 포함)에 오직 CloudFront만 접근하도록 강제합니다.
- **VPC Origins**: 퍼블릭 인터넷에 노출하지 않고 프라이빗 서브넷의 ALB/NLB/EC2를 CloudFront 오리진으로 직접 연결하는 최신 기능입니다.

### 2.6 AWS WAF & AWS Shield (Standard vs Advanced)
- **WAF**: L7 웹 방화벽(SQLi, XSS, 봇, 속도 제한, 국가 차단). CloudFront, ALB, API Gateway 부착.
- **Shield Standard**: 모든 계정에 **무료 자동 적용**, L3/L4 DDoS 방어.
- **Shield Advanced**: 유료. L7 DDoS 방어 강화 + 24/7 Shield Response Team(SRT) + **DDoS 공격으로 인한 오토스케일링 요금 폭탄 보상(Cost Protection)**.

### 2.7 Route 53 7대 라우팅 정책
- **Simple**(단순), **Weighted**(가중치 A/B·카나리), **Latency**(최저 지연 리전), **Failover**(Active-Passive DR 헬스체크), **Geolocation**(국가/대륙 규정 준수), **Geoproximity**(물리적 거리 + Bias 조정), **Multivalue Answer**(헬스체크 통과 최대 8개 IP 반환).

---

## 제3장. 복원력 · 고가용성(HA) · 재해 복구(DR) · 디커플링

### 3.1 RPO vs RTO & 4대 DR 전략
- **RPO (Recovery Point Objective)**: 장애 시 허용 가능한 최대 **데이터 손실 시간** (백업/복제 주기 결정).
- **RTO (Recovery Time Objective)**: 장애 발생 후 서비스 복구까지 허용 가능한 최대 **다운타임**.
- **4대 DR 전략**: `Backup & Restore` (수 시간/최저비) → `Pilot Light` (DB만 복제, 수십 분) → `Warm Standby` (축소 스택 상시 가동, 수 분) → `Multi-Site Active-Active` (실시간/최고비).

### 3.2 RDS Multi-AZ vs RDS Read Replicas vs Aurora Global / DSQL
- **RDS Multi-AZ**: **동기(Synchronous) 복제**, 자동 DNS 페일오버(60~120초). 오직 **고가용성(HA)** 목적이며 스탠바이 인스턴스로 읽기 분산 불가.
- **RDS Read Replicas**: **비동기(Asynchronous) 복제**, **읽기 성능 확장** 및 타 리전 DR(수동 승격) 용도.
- **Amazon Aurora**: 3개 AZ에 **6개 스토리지 복제본** 자동 유지(최대 128 TiB 자동 확장). **Aurora Global Database**는 스토리지 레벨 1초 미만 리전 복제, **Aurora DSQL**은 서버리스 Active-Active 다중 리전 99.999% 가용성을 제공합니다.

### 3.3 Amazon SQS · SNS · EventBridge · Step Functions
- **SQS (Pull 큐)**: Standard(무제한 TPS, 최소 1회) vs FIFO(엄격한 순서, 정확히 1회). **Visibility Timeout**으로 중복 처리 방지, **DLQ(Dead-Letter Queue)**로 실패 메시지 격리.
- **SNS (Push Pub/Sub)**: 1:N 팬아웃 브로드캐스트. **SNS + 다수 SQS Fan-Out**이 실무 최빈출 패턴.
- **EventBridge**: JSON 콘텐츠 기반 정교한 룰 라우팅 + SaaS 이벤트 + Archive & Replay.
- **Step Functions**: 시각적 상태 머신 오케스트레이션(Retry/Catch/보상 트랜잭션/사람 승인). Lambda 15분 한계를 넘는 멀티스텝 AI 워크플로에 필수.

---

## 제4장. 고성능 컴퓨트 · 스토리지 · 데이터베이스

### 4.1 Elastic Load Balancing (ALB vs NLB vs GWLB)
- **ALB (L7)**: HTTP/HTTPS/gRPC, 경로/호스트/헤더 라우팅, WAF 연동, **Lambda 직접 타겟 가능**.
- **NLB (L4)**: TCP/UDP/TLS, 초저지연·초당 수백만 요청, **AZ별 고정 Elastic IP 제공**, 클라이언트 원본 IP 보존.
- **GWLB (L3/L4)**: 서드파티 가상 방화벽/IDS/IPS 장비 투명 삽입(**GENEVE 프로토콜 포트 6081**).

### 4.2 AWS Lambda 핵심 한계 & 콜드스타트 최적화
- **하드 리밋**: 최대 실행 시간 **15분(900초)**, 메모리 **128MB~10,240MB**(1,769MB = 1 vCPU), 동기 페이로드 **6MB**, `/tmp` 최대 10GB.
- **SnapStart**: Firecracker 스냅샷 캐싱으로 Java/Python/.NET 콜드스타트 대폭 단축 (**추가 비용 무료**, 단 Provisioned Concurrency·EFS와 동시 사용 불가).
- **Provisioned Concurrency**: 모든 런타임에서 상시 웜 컨테이너 유지 (유료, P99 지연 보장).

### 4.3 Amazon S3 8대 스토리지 클래스
- **S3 Express One Zone**: 단일 AZ 디렉터리 버킷, **한 자릿수 ms 지연** (AI/ML 학습·실시간 분석용).
- **Standard** (빈번), **Intelligent-Tiering** (접근 패턴 불명 시 자동 티어링, 최소 보관 기간 없음), **Standard-IA / One Zone-IA** (최소 30일), **Glacier Instant** (최소 90일, ms 즉시 조회), **Glacier Flexible** (90일, 분~시간), **Glacier Deep Archive** (180일, 12~48시간, 최저가).

### 4.4 EBS 볼륨 & EFS vs FSx 패밀리
- **EBS `gp3`**: 용량과 독립적으로 IOPS(최대 16,000)·대역폭(1,000 MiB/s) 설정 가능한 기본 표준 SSD.
- **EBS `io2 Block Express`**: 최대 **256,000 IOPS**, 4,000 MiB/s, 서브 ms 지연 + 동일 AZ **Multi-Attach** 지원.
- **EBS `st1`/`sc1`**: 순차 I/O 전용 저비용 HDD (부팅 볼륨 불가).
- **Amazon EFS**: 서버리스 Multi-AZ Linux NFS 공유 파일 시스템.
- **FSx for Lustre**: **AI/ML 학습·HPC 전용** 초고속 병렬 파일 시스템(수백 GB/s, S3 양방향 네이티브 연동).
- **FSx for Windows / NetApp ONTAP**: Windows SMB+AD / 멀티프로토콜(NFS+SMB+iSCSI) 엔터프라이즈 스토리지.

### 4.5 DynamoDB (GSI/LSI/DAX) & ElastiCache (Valkey vs Memcached)
- **DynamoDB GSI vs LSI**: GSI는 언제든 생성/삭제 가능·독립 처리량·최종 일관성; LSI는 **테이블 생성 시에만 정의**·동일 파티션 키·10GB 제한·강력한 일관성 지원.
- **DAX**: DynamoDB 전용 마이크로초 인메모리 Write-Through 캐시.
- **ElastiCache for Valkey**: 오픈소스 Redis 포크 표준 엔진. 풍부한 자료구조·Multi-AZ 복제·영속성·AI 시맨틱 캐시 지원.
- **Memcached**: 멀티스레드 단순 키-값 캐시, 복제·영속성 없음.

---

## 제5장. 생성형 AI · ML · 데이터 분석 인프라

### 5.1 Amazon Bedrock (Knowledge Bases · Agents · Guardrails)
- **정의**: [Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html)은 서버 관리 없이 Claude, Nova, Llama 등 파운데이션 모델을 API로 호출하는 완전 관리형 생성형 AI 플랫폼입니다.
- **핵심 구성요소**: **Knowledge Bases**(관리형 RAG + 메타데이터 ACL 필터링), **Agents**(멀티스텝 추론 + Lambda 도구 실행), **Guardrails**(PII 마스킹·프롬프트 인젝션·환각 차단).

### 5.2 Amazon SageMaker Unified Studio & 커스텀 AI 실리콘
- **SageMaker Unified Studio**: 데이터 엔지니어링(Glue/Athena), 거버넌스(DataZone), ML 학습, Bedrock GenAI 프로토타이핑을 통합한 단일 거버넌스 워크스페이스.
- **AWS Trainium (`Trn1`/`Trn2`)**: 대규모 파운데이션 모델 **학습** 특화 칩.
- **AWS Inferentia (`Inf1`/`Inf2`)**: 고처리량·저단가 딥러닝 **추론** 특화 칩.

### 5.3 데이터 분석 4대 서비스 (Athena · Glue · Redshift · Kinesis/MSK)
- **Athena**: S3 위에서 직접 SQL 실행하는 서버리스 쿼리(스캔 TB당 과금 → Parquet 압축 + 파티셔닝으로 비용 90%↓).
- **AWS Glue**: 서버리스 ETL + 중앙 **Glue Data Catalog**.
- **Redshift**: 페타바이트급 컬럼형 MPP 데이터 웨어하우스(BI/OLAP).
- **Kinesis Data Streams vs Amazon MSK**: AWS 네이티브 실시간 스트리밍(KDS) vs 오픈소스 Apache Kafka API 호환 필요 시(MSK).

---

## 제6장. 클라우드 FinOps & 비용 최적화 (Cost Optimization)

### 6.1 EC2 구매 옵션 5단계
- **On-Demand**: 약정 없음, 초당 과금 (단기·스파이크).
- **Compute Savings Plans (최대 66%↓)**: 1/3년 시간당 금액 약정. **EC2(패밀리·리전 무관) + Fargate + Lambda** 자동 적용.
- **EC2 Instance Savings Plans (최대 72%↓)**: 특정 리전·인스턴스 패밀리 고정, 사이즈/OS 유연.
- **Spot Instances (최대 90%↓)**: 유휴 용량 활용, **2분 전 회수 통지**. 상태 비저장 배치·CI/CD·체크포인트 ML 학습 최적.
- **Dedicated Hosts**: 물리 서버 소켓/코어 가시성 제공 — **BYOL(코어당 라이선스)** 및 엄격한 규제 준수 필수.

### 6.2 AWS Graviton4 (ARM64)
- AWS 자체 설계 ARM 프로세서(`M8g`, `R8g`, `C8gn`, RDS, ElastiCache, Lambda). x86 대비 **최대 30~40% 뛰어난 가성비**와 전력 효율 제공.

### 6.3 FinOps 4대 거버넌스 도구
- **Cost Explorer**: 13개월 과거 추이 분석 + 미래 예측 + SP/RI 추천.
- **AWS Budgets**: 임계치 도달/예측 시 알림 + **자동 조치(Budget Actions)**.
- **Compute Optimizer**: ML 기반 EC2/EBS/Lambda/Fargate/RDS 적정 크기(Right-Sizing) 추천.
- **Cost & Usage Reports (CUR)**: 시간·리소스·태그별 초정밀 청구 데이터를 S3로 전달 → Athena/QuickSight로 AI 단위 경제성 분석.


---

## 제7장. 네트워킹 심화 · 하이브리드 연결 · 컨테이너 오케스트레이션

### 7.1 AWS Direct Connect (DX) vs Site-to-Site VPN & VPN CloudHub
- **핵심 정의**: 온프레미스 데이터센터와 AWS VPC를 연결하는 전용 물리 회선(**Direct Connect**, 1~100Gbps, 일관된 저지연, 기본 미암호화)과 공용 인터넷 기반 IPsec 암호화 터널(**Site-to-Site VPN**, 1.25Gbps/터널, 즉시 구축)입니다.
- **동작 원리**: DX는 개통에 수 주~수 개월이 걸리므로 긴급 구축에는 **Site-to-Site VPN**을, 대용량 안정 회선+암호화가 필요하면 **DX + VPN(또는 MACsec)** 을 병행합니다. 여러 지사 VPN을 TGW 없이 저렴하게 연결할 때는 **AWS VPN CloudHub**를 사용합니다.
- **실전/시험 함정**: Direct Connect만 연결하면 트래픽이 **암호화되지 않는다**는 점을 잊지 마세요(전송 중 암호화 필수 시 VPN over DX 또는 MACsec 필요).

### 7.2 VPC Flow Logs & Traffic Mirroring
- **핵심 정의**: VPC/서브넷/ENI 수준에서 허용(`ACCEPT`) 및 거부(`REJECT`)된 IP 트래픽 메타데이터(5-tuple)를 수집하는 **VPC Flow Logs**와, 패킷의 실제 페이로드(Payload)까지 복제해 보안 어플라이언스로 보내 심층 패킷 검사(DPI)를 수행하는 **Traffic Mirroring**입니다.
- **실전/시험 함정**: VPC Flow Logs에는 **패킷 페이로드나 DNS 쿼리 도메인명, HTTP URL이 포함되지 않습니다** (오직 IP/포트/프로토콜/바이트 수만 기록).

### 7.3 NAT Gateway vs NAT Instance vs Egress-Only Internet Gateway
- **핵심 정의**: 프라이빗 서브넷의 IPv4 인스턴스가 외부 인터넷으로 아웃바운드 통신(OS 패치, 외부 API 호출)만 할 때 쓰는 관리형 **NAT Gateway**(AZ 단위 고가용성, 최대 100Gbps, 인바운드 차단)와, **IPv6 아웃바운드 전용 무료 게이트웨이**인 **Egress-Only Internet Gateway (EIGW)** 입니다.
- **실전/시험 함정**: 다중 AZ 고가용성을 위해 각 AZ의 **퍼블릭 서브넷**마다 NAT Gateway를 1개씩 배치하고, 같은 AZ의 프라이빗 서브넷 라우팅 테이블이 해당 AZ의 NAT Gateway를 가리키도록 해야 단일 AZ 장애 시 인터넷 단절과 Cross-AZ 요금을 동시에 막을 수 있습니다.

### 7.4 Amazon ECS (Fargate vs EC2) & Amazon EKS
- **핵심 정의**: AWS 네이티브 컨테이너 오케스트레이터 **ECS**와 관리형 Kubernetes **EKS**입니다. **AWS Fargate**는 EC2 호스트 서버 관리·패치 없이 컨테이너 태스크/파드 단위로 vCPU/RAM을 과금하는 서버리스 컴퓨팅 엔진입니다.
- **실전/시험 함정**: "운영 오버헤드 최소화로 Docker 컨테이너 실행" → **ECS on Fargate** (또는 단순 웹 앱이면 **AWS App Runner**). 멀티 클라우드/온프레미스 호환성이나 기존 Helm/K8s 생태계 유지가 필수면 **EKS**를 선택합니다.

### 7.5 AWS App Runner & AWS Elastic Beanstalk
- **핵심 정의**: 소스 코드나 컨테이너 이미지만 연결하면 로드밸런서·TLS·오토스케일링까지 완전 자동화하는 웹/API PaaS **App Runner**와, EC2/ALB/Auto Scaling을 직접 제어·커스터마이징할 수 있는 **Elastic Beanstalk**입니다.

### 7.6 EC2 Placement Groups (Cluster · Spread · Partition)
- **핵심 정의**: EC2 인스턴스의 물리적 배치 전략 3가지입니다.
  - **Cluster**: 동일 랙/AZ 내 초저지연·고대역폭(100Gbps) 밀집 배치 → **HPC, 머신러닝 분산 학습** (단일 랙 장애 위험).
  - **Spread**: 서로 다른 물리 하드웨어 랙에 분산(AZ당 최대 7대) → **소수의 핵심 고가용성 인스턴스**.
  - **Partition**: 논리적 파티션 단위로 하드웨어/전원/네트워크 격리(수백~수천 대 확장) → **HDFS, HBase, Cassandra, Kafka**.

---

## 제8장. 스토리지 · 데이터베이스 · 데이터 레이크 심화

### 8.1 S3 Security (SSE-S3 · SSE-KMS · SSE-C · Bucket Keys · Object Lock)
- **핵심 정의**: S3 서버 측 암호화 3종(**SSE-S3** 기본 AES-256 무료, **SSE-KMS** 감사 추적·키 회전·별도 권한 제어, **SSE-C** 고객이 매 요청마다 암호화 키 헤더 전달)과 **S3 Bucket Keys**(KMS 호출 비용 최대 99% 절감)입니다.
- **S3 Object Lock (WORM)**: **Compliance Mode**(Root 계정도 보존 기간 내 삭제/덮어쓰기 불가 — SEC/금융 규제 필수) vs **Governance Mode**(특별 IAM 권한 보유 시 삭제 가능). Versioning 활성화 필수!

### 8.2 S3 Presigned URL & S3 Transfer Acceleration & Multipart Upload
- **핵심 정의**: 비공개 S3 버킷에 임시 업로드/다운로드 권한을 URL 쿼리 서명으로 부여하는 **Presigned URL**, 전 세계 CloudFront 엣지 로케이션과 AWS 백본을 타서 대용량 업로드를 가속하는 **S3 Transfer Acceleration**(`s3-accelerate.amazonaws.com`), 그리고 100MB 이상(최대 5TB, 5GB 초과는 필수!) 파일을 병렬 조각 전송하는 **Multipart Upload**입니다.

### 8.3 EBS Multi-Attach · Snapshots · Fast Snapshot Restore (FSR)
- **핵심 정의**: 단일 가용 영역(AZ) 내 최대 16개 Nitro EC2 인스턴스에 동일 볼륨을 동시 연결하는 **EBS Multi-Attach**(`io1/io2` 전용 — GFS2/OCFS2 같은 클러스터 인식 파일시스템 필수!), 그리고 S3에 증분 저장되는 **EBS Snapshot**을 즉시 최대 성능으로 초기화하는 **Fast Snapshot Restore (FSR)** 입니다.

### 8.4 AWS Backup & Cross-Region / Cross-Account Vault Lock
- **핵심 정의**: EBS, RDS, Aurora, DynamoDB, EFS, FSx, S3 백업 정책을 중앙에서 통합 스케줄링·암호화·교차 리전 복사하는 서비스입니다. **Backup Vault Lock**을 켜면 랜섬웨어 공격자가 관리자 권한을 탈취해도 백업을 조기 삭제할 수 없습니다.

### 8.5 Amazon Aurora Serverless v2 & RDS Blue/Green Deployments
- **핵심 정의**: 워크로드에 맞춰 0.5 ACU 단위로 밀리초 만에 용량을 자동 증감(최소 0 ACU scale-to-zero 지원)하는 **Aurora Serverless v2**와, 스테이징 복제 환경에서 스키마/메이저 버전 업그레이드를 검증한 뒤 **1분 미만으로 프로덕션과 전환**하는 **RDS Blue/Green Deployments**입니다.

### 8.6 Amazon Redshift Serverless & Redshift Spectrum & Concurrency Scaling
- **핵심 정의**: 페타바이트급 컬럼형 데이터 웨어하우스(MPP) **Redshift**의 서버리스 모드(**Redshift Serverless**, RPU 자동 확장), S3 데이터 레이크의 Parquet/ORC 파일을 적재 없이 직접 조인하는 **Redshift Spectrum**, 그리고 동시 쿼리 폭주 시 임시 클러스터를 자동 추가하는 **Concurrency Scaling**입니다.

### 8.7 Amazon OpenSearch Service vs Amazon Athena
- **핵심 정의**: 전문 검색(Full-Text Search), 로그 실시간 시각화(OpenSearch Dashboards), 벡터 k-NN 검색에 특화된 **OpenSearch**와, S3에 저장된 CSV/JSON/Parquet/Iceberg 파일을 서버 없이 표준 SQL(Trino/Presto 기반)로 스캔한 바이트만큼만 과금해 조회하는 **Athena**입니다.
- **실전/시험 함정**: Athena 비용·속도를 최적화하려면 **Parquet/ORC 컬럼형 포맷 변환 + Snappy/ZSTD 압축 + 날짜별 파티셔닝(Partition Projection)** 이 3대 정석입니다.

### 8.8 AWS Lake Formation & AWS Glue Data Catalog
- **핵심 정의**: S3 데이터 레이크 위에 중앙 메타데이터 카탈로그(**Glue Data Catalog**)를 두고, 테이블·컬럼·행(Row-level)·셀(Cell-level) 단위의 미세한 RBAC/Tag 기반 접근 제어를 제공하는 **Lake Formation**입니다.

---

## 제9장. 통합 · 메시징 · 보안 탐지 · 거버넌스

### 9.1 Amazon SQS (Standard vs FIFO) & Visibility Timeout & Long Polling
- **핵심 정의**: 완전 관리형 분산 메시지 큐입니다.
  - **Standard Queue**: 사실상 무제한 초당 처리량, **At-Least-Once**(중복 가능), 최선 순서(Best-Effort).
  - **FIFO Queue**: **Exactly-Once** 처리, 엄격한 순서 보장(MessageGroupId 단위), 기본 300 TPS (High Throughput 모드 시 수만 TPS).
- **핵심 파라미터**: **Visibility Timeout**(컨슈머가 메시지를 처리하는 동안 다른 컨슈머에게 숨기는 시간, 기본 30초), **Long Polling**(`WaitTimeSeconds=20`으로 빈 응답 비용 절감), **Dead-Letter Queue (DLQ)** (`maxReceiveCount` 초과 실패 메시지 격리).

### 9.2 Amazon SNS + SQS Fan-Out Pattern
- **핵심 정의**: 하나의 이벤트(예: 신규 주문 생성)를 **SNS Topic**으로 발행하면, 구독 중인 여러 **SQS Queue**(결제 큐, 재고 큐, 이메일 큐)로 동시에 병렬 복제(**Fan-Out**)해 각 마이크로서비스가 독립적 속도와 재시도 정책으로 처리하도록 디커플링하는 아키텍처 표준입니다.

### 9.3 Amazon Kinesis Data Streams vs Amazon Data Firehose vs Amazon MSK
- **핵심 정의**:
  - **Kinesis Data Streams**: 실시간 커스텀 스트림 수집·소비(보존 1~365일, 샤드당 쓰기 1MB/s·읽기 2MB/s, On-Demand 모드 지원).
  - **Amazon Data Firehose**: 코드 없는 **Near Real-Time(최소 60초 버퍼링)** S3/Redshift/OpenSearch/Splunk 전송 및 Lambda 변환/Parquet 포맷 변환.
  - **Amazon MSK (Managed Streaming for Apache Kafka)**: 기존 Kafka 클라이언트/에코시스템을 코드 수정 없이 그대로 클라우드 이전.

### 9.4 Amazon API Gateway (REST vs HTTP vs WebSocket)
- **핵심 정의**:
  - **HTTP API**: 최대 70% 저렴하고 지연이 짧은 최신 경량 REST 프록시 (JWT/OIDC 인증 지원).
  - **REST API**: API Key + Usage Plan, 요청/응답 매핑(VTL), Edge-Optimized, **AWS WAF 직접 연동**, 요청 유효성 검사, 캐싱 등 풀 기능 지원.
  - **WebSocket API**: 채팅·실시간 주식 시세 등 양방향 지속 연결.

### 9.5 Amazon Cognito (User Pools vs Identity Pools)
- **핵심 정의**: 웹/모바일 사용자 회원가입·로그인·MFA·소셜 로그인(JWT 발급)을 담당하는 **User Pools**와, 인증된(또는 게스트) 사용자에게 **STS 임시 AWS 자격증명**을 발급해 S3/DynamoDB에 직접 접근하게 하는 **Identity Pools (Federated Identities)** 입니다.

### 9.6 AWS WAF · Shield · Firewall Manager
- **핵심 정의**: CloudFront/ALB/API Gateway/AppSync에 부착해 SQLi·XSS·Bot·Rate Limiting(분당 IP 요청 제한)을 방어하는 L7 방화벽 **WAF**, 자동 L3/L4 DDoS 방어 **Shield Standard**(무료) 및 24/7 DRT 지원·비용 보호 **Shield Advanced**, 그리고 Organizations 전 계정의 WAF/Shield/SG 규칙을 중앙 일괄 배포하는 **AWS Firewall Manager**입니다.

### 9.7 AWS Trusted Advisor vs AWS Compute Optimizer vs AWS Inspector
- **핵심 정의**:
  - **Trusted Advisor**: 비용·성능·보안(퍼블릭 S3, 루트 MFA)·내결함성·서비스 할당량을 5대 카테고리로 점검.
  - **Compute Optimizer**: ML 기반 EC2/EBS/Lambda/ECS **적정 크기(Right-Sizing)** 추천.
  - **Amazon Inspector**: EC2, ECR 컨테이너 이미지, Lambda 함수의 **OS/패키지 CVE 취약점 및 네트워크 노출**을 에이전트리스/SSM 기반으로 지속 스캔.


---

## 제10장. SAA-C03 실전 아키텍처 심화 용어 15선

### 10.1 Amazon S3 Access Points & Multi-Region Access Points
- **핵심 정의**: 하나의 거대한 공유 데이터 레이크 S3 버킷에 팀별/앱별 독립된 전용 엔드포인트(`Access Point`)와 맞춤형 접근 정책(예: HR팀 Access Point는 `/hr/` 접두사만, 특정 VPC만 허용)을 부여하는 기능입니다.

### 10.2 AWS Resource Access Manager (RAM) & VPC Sharing
- **핵심 정의**: 중앙 네트워크 계정이 만든 VPC 서브넷, Transit Gateway, Route 53 Resolver 규칙을 조직 내 다른 AWS 계정에 공유해 중복 생성 없이 통합 네트워킹을 구현하는 서비스입니다.

### 10.3 AWS Certificate Manager (ACM) & DNS Validation
- **핵심 정의**: ALB, CloudFront, API Gateway에 무료 퍼블릭 TLS/SSL 인증서를 발급하고 만료 전 자동 갱신(DNS CNAME 검증 방식 권장)하는 관리형 인증서 서비스입니다.
- **실전/시험 함정**: CloudFront용 ACM 인증서는 반드시 **`us-east-1` (N. Virginia)** 리전에서 발급해야 합니다!

### 10.4 AWS Systems Manager Parameter Store vs AWS Secrets Manager
- **핵심 정의**: 계층적 설정값(`/prod/db/host`)과 KMS 암호화 문자열을 무료(Standard 티어)로 저장하는 **Parameter Store**와, RDS/Aurora/Redshift/DocumentDB 비밀번호의 **자동 주기적 로테이션(Rotation)** 을 내장한 **Secrets Manager**(\$0.40/월 + API 과금)입니다.

### 10.5 Amazon GuardDuty · Amazon Macie · Amazon Inspector
- **핵심 정의**:
  - **GuardDuty**: CloudTrail/VPC Flow/DNS/EKS/S3 로그를 ML 분석하는 지능형 위협 탐지.
  - **Macie**: S3 버킷 내 주민번호·신용카드·API 키 등 PII 민감정보 자동 발견.
  - **Inspector**: EC2·ECR 이미지·Lambda 함수의 소프트웨어 CVE 취약점 및 네트워크 노출 스캔.

### 10.6 AWS CloudTrail (Management Events vs Data Events vs Insights)
- **핵심 정의**: API 제어 평면 호출(`CreateBucket`, `RunInstances`)을 90일 무료 기록하는 **Management Events**, S3 객체 읽기/쓰기(`GetObject`, `PutObject`) 및 Lambda 호출을 기록하는 **Data Events**(유료, S3 감사 필수), 그리고 평상시와 다른 비정상 API 폭증을 자동 탐지하는 **CloudTrail Insights**입니다.

### 10.7 AWS Global Accelerator vs Amazon Route 53
- **핵심 정의**: DNS TTL 캐싱에 의존하는 **Route 53**과 달리, 전 세계 엣지 로케이션에서 고정 Anycast IP 2개로 TCP/UDP 트래픽을 받아 AWS 백본으로 최적 리전까지 30초 내 페일오버하는 **Global Accelerator**입니다.

### 10.8 AWS Step Functions (Standard vs Express)
- **핵심 정의**: 분산 마이크로서비스·Lambda 작업을 시각적 상태 머신으로 오케스트레이션하는 서비스로, 최대 1년·Exactly-once 보장의 **Standard**와 최대 5분·초고처리량 이벤트용 **Express**로 구분됩니다.

### 10.9 Amazon EventBridge (Event Bus · Pipes · Scheduler)
- **핵심 정의**: AWS 서비스·SaaS(Zendesk/Datadog)·커스텀 앱 이벤트를 패턴 매칭 라우팅하는 **Event Bus**, SQS/Kinesis/DDB Streams를 타겟과 코드 없이 연결하는 **Pipes**, 그리고 타임존 기반 수백만 크론 작업을 실행하는 **Scheduler**입니다.

### 10.10 AWS Glue · Amazon Athena · Amazon EMR · AWS DataSync
- **핵심 정의**: 서버리스 ETL + 메타데이터 카탈로그(**Glue**), S3 위 표준 SQL 쿼리(**Athena**), 관리형 Spark/Hadoop(**EMR**), 온프렘 NAS ↔ S3 고속 온라인 전송(**DataSync**)입니다.

### 10.11 Amazon Bedrock & Amazon Q Business / Developer
- **핵심 정의**: 다중 파운데이션 모델 서버리스 API + Knowledge Bases(RAG) + Guardrails(**Bedrock**), 사내 40+ 커넥터 기반 ACL 준수 AI 어시스턴트(**Q Business**), 코드 생성/리뷰 어시스턴트(**Q Developer**)입니다.

### 10.12 AWS Storage Gateway (S3 File · FSx File · Volume · Tape)
- **핵심 정의**: 온프레미스 서버가 로컬 NFS/SMB/iSCSI로 데이터를 쓰면 로컬 SSD 캐시로 즉시 응답하고 백그라운드에서 S3/FSx/Glacier와 동기화하는 하이브리드 스토리지 어플라이언스입니다.

### 10.13 AWS Snowcone & Snowball Edge
- **핵심 정의**: 네트워크 대역폭이 부족하거나 에어갭 환경에서 수십~수백 TB 데이터를 오프라인 물리 배송 + 엣지 컴퓨팅(EC2/Lambda)으로 이관하는 물리 장치입니다.

### 10.14 AWS Compute Optimizer & Cost Explorer & AWS Budgets
- **핵심 정의**: ML 기반 EC2/EBS/Lambda 적정 크기 추천(**Compute Optimizer**), 과거 비용 시각화·예측(**Cost Explorer**), 임계치 초과 시 알림 및 IAM/EC2 자동 제한(**AWS Budgets Actions**)입니다.

### 10.15 AWS Well-Architected Framework 6대 원칙
- **핵심 정의**: 운영 우수성, 보안, 안정성, 성능 효율, 비용 최적화, 지속가능성 — 모든 SAA-C03 아키텍처 트레이드오프 문제의 최종 판단 기준입니다.


---

## 제11장. SAA-C03 실전 아키텍처 심화 용어 15선 (30,000자+ 완결판)

### 11.1 Amazon VPC Flow Logs & Traffic Mirroring
- **핵심 정의**: VPC/서브넷/ENI 수준에서 허용(`ACCEPT`) 및 거부(`REJECT`)된 IP 트래픽 메타데이터를 수집해 S3/CloudWatch로 보내는 **VPC Flow Logs**와, 실제 패킷 페이로드까지 복제해 보안 어플라이언스(IDS/DPI)로 전달하는 **Traffic Mirroring**입니다.

### 11.2 AWS Network Firewall & DNS Firewall
- **핵심 정의**: VPC 경계에서 Suricata 기반 Stateful 패킷 검사 및 TLS SNI 도메인 필터링을 수행하는 **Network Firewall**과, VPC 내부 DNS 쿼리 단계에서 악성 C2 도메인 질의를 차단하는 **Route 53 Resolver DNS Firewall**입니다.

### 11.3 Amazon Cognito User Pools vs Identity Pools
- **핵심 정의**: 회원가입·로그인·MFA·소셜 로그인(JWT 발급)을 담당하는 **User Pools**와, 인증된(또는 게스트) 사용자에게 AWS STS 임시 자격증명을 발급해 S3/DynamoDB에 직접 접근하게 하는 **Identity Pools**입니다.

### 11.4 AWS Directory Service (Managed Microsoft AD · AD Connector · Simple AD)
- **핵심 정의**: AWS 클라우드 내 완전 관리형 실제 Microsoft AD를 구축하는 **Managed Microsoft AD**, 온프렘 AD로 인증 요청을 프록시만 해주는 **AD Connector**, 그리고 소규모 Samba 기반 호환 AD인 **Simple AD**입니다.

### 11.5 Amazon Aurora Serverless v2 & RDS Proxy
- **핵심 정의**: 0.5 ACU 단위로 밀리초 만에 용량을 자동 스케일링하는 **Aurora Serverless v2**와, Lambda 등 서버리스 앱의 수만 개 연결을 소수의 DB 커넥션 풀로 다중화해 연결 고갈과 페일오버 지연을 줄이는 **RDS Proxy**입니다.

### 11.6 Amazon ElastiCache (Valkey/Redis) vs Memcached
- **핵심 정의**: 복제(Multi-AZ), 영속성(Snapshot), Sorted Set/Pub-Sub, IAM 인증을 지원하는 엔터프라이즈 표준 **Valkey/Redis**와, 멀티스레드 기반 단순 초고속 캐싱 전용 **Memcached**입니다.

### 11.7 Amazon Redshift (RA3 · Serverless · Spectrum · Concurrency Scaling)
- **핵심 정의**: 페타바이트급 MPP 컬럼형 데이터 웨어하우스 **Redshift**에서 S3 데이터 레이크 파일을 적재 없이 직접 조인하는 **Spectrum**과, 피크 시간 동시 쿼리 폭주를 자동 처리하는 **Concurrency Scaling**입니다.

### 11.8 Amazon Kinesis Data Streams vs Data Firehose vs Amazon MSK
- **핵심 정의**: 초저지연 커스텀 스트림 수집·소비(**Kinesis Data Streams**), 서버리스 Near Real-Time S3/Redshift/OpenSearch 적재 및 Parquet 변환(**Data Firehose**), 기존 Apache Kafka 무수정 이관(**Amazon MSK**)입니다.

### 11.9 AWS Glue Data Catalog & Crawlers & Glue ETL
- **핵심 정의**: S3 데이터 레이크의 스키마 메타데이터를 자동 추론(**Crawler**)하여 Athena·Redshift·EMR이 공유하는 중앙 카탈로그(**Glue Data Catalog**)와 서버리스 Spark ETL(**Glue ETL**)입니다.

### 11.10 Amazon OpenSearch Service
- **핵심 정의**: 대용량 로그 실시간 분석(ELK 스택), 전문 검색(Full-Text Search), 그리고 RAG용 k-NN 벡터 검색을 제공하는 관리형 검색·분석 엔진입니다.

### 11.11 Amazon AppFlow & AWS Transfer Family
- **핵심 정의**: Salesforce, Slack, Google Analytics, ServiceNow 등 SaaS 데이터를 코드 없이 S3/Redshift와 양방향 연동하는 **AppFlow**와, SFTP/FTPS/AS2 B2B 파일 전송을 S3/EFS로 바로 연결하는 **Transfer Family**입니다.

### 11.12 AWS Elastic Beanstalk vs AWS App Runner
- **핵심 정의**: EC2/ALB/Auto Scaling 제어권과 `.ebextensions` 커스터마이징을 유지하는 PaaS **Elastic Beanstalk**과, 소스 코드/컨테이너 이미지 URL만 주면 빌드·스케일링·TLS를 완전 자동화하는 **App Runner**입니다.

### 11.13 AWS Batch & Spot Instances
- **핵심 정의**: 수십만 개의 배치/HPC 작업을 큐에 넣어 EC2 On-Demand / Spot / Fargate 컴퓨팅 환경에서 자동 스케일링 실행하는 **AWS Batch**입니다.

### 11.14 AWS Artifact & AWS Audit Manager
- **핵심 정의**: AWS의 SOC 2 / ISO 27001 / PCI-DSS 인증서 및 BAA를 다운로드하는 **AWS Artifact**와, 내 계정의 리소스/로그 감사 증적을 자동 수집·보고하는 **Audit Manager**입니다.

### 11.15 AWS Backup & Backup Vault Lock
- **핵심 정의**: EBS, RDS, Aurora, DynamoDB, EFS, FSx, S3 백업을 중앙에서 통합 스케줄링·크로스 리전 복사하고, **Vault Lock (Compliance Mode WORM)** 으로 랜섬웨어 삭제를 원천 차단하는 서비스입니다.


---

## 제12장. SAA-C03 네트워킹 · 컨테이너 · 서버리스 · 마이그레이션 심화 용어 15선 (30,000자+ 완결)

### 12.1 Amazon Route 53 Resolver Inbound / Outbound Endpoints
- **핵심 정의**: 온프레미스 DNS ↔ AWS Private Hosted Zone 간 양방향 이름 해석을 연결하는 관리형 DNS 포워더입니다. Inbound는 온프렘→AWS 질의, Outbound+Rules는 AWS→온프렘 질의에 사용합니다.

### 12.2 AWS Site-to-Site VPN vs AWS Direct Connect (DX)
- **핵심 정의**: 공용 인터넷 기반 IPsec 암호화 터널(터널당 1.25Gbps, 1시간 내 즉시 구축)인 **Site-to-Site VPN**과, 코로케이션 물리 광회선 직결(1~100Gbps, 일관된 저지연, 기본 미암호화)인 **Direct Connect**입니다.

### 12.3 AWS Client VPN vs AWS Verified Access
- **핵심 정의**: 엔지니어가 사내 Private IP(SSH/RDP/DB)에 접속할 때 쓰는 관리형 OpenVPN **Client VPN**과, VPN 클라이언트 없이 IdP+디바이스 신뢰 기반 L7 웹 앱에 접속하는 제로 트러스트 프록시 **Verified Access**입니다.

### 12.4 Amazon ECS (EC2 vs Fargate) & Service Auto Scaling
- **핵심 정의**: AWS 네이티브 컨테이너 오케스트레이터 **ECS**에서 EC2 호스트 관리 없이 태스크 단위로 서버리스 실행하는 **AWS Fargate**와, Target Tracking / Step Scaling 기반 태스크 자동 확장입니다.

### 12.5 Amazon EKS & AWS Fargate / Karpenter
- **핵심 정의**: 관리형 Kubernetes 컨트롤 플레인 **EKS**로, Pod 단위로 서버리스 실행(**Fargate**)하거나 EC2 노드를 워크로드에 맞춰 수십 초 만에 자동 프로비저닝(**Karpenter**)합니다.

### 12.6 Amazon EventBridge Scheduler & Pipes
- **핵심 정의**: 타임존/DST를 지원하며 수백만 개의 일회성·크론 작업을 실행하는 **Scheduler**와, SQS/Kinesis/DDB Streams를 필터링·보강해 타겟과 코드 없이 연결하는 **Pipes**입니다.

### 12.7 AWS AppSync (GraphQL & Real-Time Subscriptions)
- **핵심 정의**: 다중 데이터 소스(DynamoDB, Aurora, Lambda, OpenSearch)를 단일 GraphQL API로 통합하고 WebSocket 실시간 구독과 오프라인 동기화를 제공하는 서버리스 서비스입니다.

### 12.8 Amazon QuickSight (SPICE Engine)
- **핵심 정의**: S3/Athena/Redshift/RDS 데이터를 초고속 인메모리 엔진(**SPICE**)에 적재해 수만 명에게 서버리스 BI 대시보드를 제공하는 서비스입니다 (사용자/세션당 과금, 서버 관리 0).

### 12.9 AWS DataSync vs AWS Storage Gateway
- **핵심 정의**: 온프렘 NFS/SMB ↔ S3/EFS/FSx 간 고속 온라인 병렬 전송·검증 도구 **DataSync**와, 온프렘 앱이 로컬 SSD 캐시로 S3를 NFS/SMB/iSCSI 마운트해 지속 사용하는 **Storage Gateway**입니다.

### 12.10 AWS Application Migration Service (MGN) & AWS DMS
- **핵심 정의**: 온프렘 서버(VM/물리)를 연속 블록 레벨 복제로 EC2로 무중단 이관(Rehost)하는 **AWS MGN**과, 이기종/동종 DB를 초기 적재 + CDC 무중단 복제하는 **AWS DMS (+ SCT)** 입니다.

### 12.11 AWS CloudFormation & AWS CDK (Cloud Development Kit)
- **핵심 정의**: YAML/JSON 선언형 IaC 표준 **CloudFormation**과, TypeScript/Python/Java 등 익숙한 프로그래밍 언어로 인프라를 정의해 CloudFormation 템플릿으로 컴파일(`cdk synth`)하는 **AWS CDK**입니다.

### 12.12 AWS Systems Manager (Session Manager · Patch Manager · Automation)
- **핵심 정의**: 22번 포트/Bastion 없이 IAM+VPC Endpoint로 EC2/온프렘 셸에 접속하는 **Session Manager**, OS 패치 자동화 **Patch Manager**, 장애 자동 복구 런북 **Automation**입니다.

### 12.13 AWS Config & AWS Trusted Advisor
- **핵심 정의**: 리소스 구성 변경 이력 추적 및 규정 준수 감사를 수행하는 **AWS Config**와, 비용·성능·보안·내결함성·할당량 5대 영역 모범 사례를 자동 진단하는 **Trusted Advisor**입니다.

### 12.14 Amazon CloudWatch (Logs Insights · Synthetics · Anomaly Detection)
- **핵심 정의**: 대용량 로그를 SQL 유사 쿼리로 즉시 분석하는 **Logs Insights**, 실제 사용자 시나리오를 주기적 테스트하는 **Synthetics Canary**, ML로 동적 임계치를 학습하는 **Anomaly Detection**입니다.

### 12.15 AWS X-Ray & OpenTelemetry (ADOT)
- **핵심 정의**: API Gateway → Lambda → SQS → ECS → DynamoDB로 이어지는 분산 마이크로서비스 요청의 구간별 지연시간과 병목/오류 원인을 시각화하는 분산 트레이싱 서비스입니다.
---

## 제13장. SAA-C03 클라우드 네이티브 · 보안 · GenAI · FinOps 심화 용어 16선

### 13.1 AWS IAM Access Analyzer
- **핵심 정의**: 조직 또는 계정 내 S3, KMS, IAM Role, SQS, Lambda 리소스 정책을 수학적 정형 검증(Automated Reasoning)으로 분석해 외부/퍼블릭 노출을 탐지하고 CloudTrail 기반 최소 권한 정책을 자동 생성하는 서비스입니다.
- **시험 함정**: 실행 전 CI/CD 파이프라인에서도 IAM JSON 문법과 과도한 권한을 사전 검증(`ValidatePolicy`)할 수 있습니다.

### 13.2 S3 Bucket Owner Enforced (ACL 비활성화)
- **핵심 정의**: S3 버킷의 레거시 ACL을 완전히 비활성화하고, 외부 계정이 업로드한 모든 객체의 소유권을 무조건 버킷 소유 계정으로 귀속시키는 권장 설정입니다.
- **시험 함정**: 이 옵션을 켜면 더 이상 복잡한 객체별 ACL 부여 없이 오직 S3 Bucket Policy와 IAM Policy만으로 단일화된 권한 제어가 가능합니다.

### 13.3 AWS Network Firewall & TGW Appliance Mode
- **핵심 정의**: Suricata 호환 상태 저장 L3~L7 IPS 규칙과 TLS SNI 도메인 필터링을 제공하는 관리형 VPC 방화벽입니다.
- **시험 함정**: Transit Gateway 기반 중앙 Inspection VPC에 배치할 때는 비대칭 라우팅 패킷 드롭을 막기 위해 반드시 TGW Attachment에 **Appliance Mode**를 활성화해야 합니다.

### 13.4 Route 53 Application Recovery Controller (ARC)
- **핵심 정의**: 다중 리전/다중 AZ 아키텍처의 페일오버 준비 상태(Readiness Check)를 상시 감사하고, 제어 평면 장애 시에도 안전하게 트래픽을 전환하는 Routing Control 및 Zonal Shift를 제공합니다.
- **시험 함정**: 단일 AZ의 부분 장애(Gray Failure) 시 해당 AZ의 ALB/NLB 트래픽을 즉시 우회시킬 때 **Zonal Shift / Zonal Autoshift**를 사용합니다.

### 13.5 AWS Fault Injection Service (FIS)
- **핵심 정의**: 프로덕션 유사 환경에 EC2 강제 종료, 네트워크 패킷 지연, RDS 페일오버, CPU 스파이크 같은 제어된 장애를 주입하는 완전 관리형 카오스 엔지니어링 서비스입니다.
- **시험 함정**: CloudWatch Alarm을 **Stop Condition**으로 걸어 실제 SLA 침해 전에 실험을 자동 중단·복구할 수 있습니다.

### 13.6 Elastic Fabric Adapter (EFA)
- **핵심 정의**: 고성능 컴퓨팅(HPC) 및 분산 AI/ML 학습 워크로드를 위해 OS 커널 네트워크 스택을 우회(OS-bypass)해 초저지연 RDMA/MPI 통신을 제공하는 네트워크 인터페이스입니다.
- **시험 함정**: 단일 AZ 내 물리적 인접 배치인 **Cluster Placement Group**과 결합해야 최대 성능이 나옵니다.

### 13.7 EKS Karpenter
- **핵심 정의**: Kubernetes 클러스터의 Pending Pod 리소스 요구사항을 실시간 분석해 수십 초 내에 가장 비용 효율적인 EC2/Spot 인스턴스를 직접 프로비저닝하고 유휴 노드를 자동 통합(Consolidation)하는 오픈소스 노드 오토스케일러입니다.
- **시험 함정**: 고정 인스턴스 타입의 ASG 기반 Cluster Autoscaler보다 훨씬 빠른 스케일아웃과 Spot 다각화(Spot Flexibility)를 제공합니다.

### 13.8 AWS Lambda SnapStart
- **핵심 정의**: Java, Python, .NET Lambda 함수의 초기화(Init) 완료 상태 메모리·디스크 스냅샷을 암호화해 캐싱함으로써 콜드스타트를 수 초에서 수백 밀리초로 단축하는 기능입니다.
- **시험 함정**: 추가 시간당 유료 고정비가 발생하는 Provisioned Concurrency와 달리 SnapStart는 Java 등에서 훨씬 비용 효율적으로 콜드스타트를 줄여줍니다(단, 스냅샷 복원 시 고유 난수/DB 커넥션 재생성 주의).

### 13.9 Amazon S3 Express One Zone
- **핵심 정의**: 단일 가용 영역(AZ)의 Directory Bucket에 저장하여 기존 S3 Standard 대비 최대 10배 빠른 한 자릿수 밀리초(1~5ms) 지연시간과 요청 비용 50% 절감을 제공하는 초고성능 스토리지 클래스입니다.
- **시험 함정**: 단일 AZ 고장 시 데이터 내구성은 타 리전/다중 AZ 클래스와 다르므로, 재계산 가능한 ML 학습 데이터·실시간 피처 캐시 같은 고성능 임시/가공 워크로드에 적합합니다.

### 13.10 Amazon FSx for Lustre (with S3 Lazy Loading)
- **핵심 정의**: 초당 수백 GB 처리량과 서브 밀리초 지연을 제공하는 병렬 POSIX 파일시스템으로, Amazon S3 버킷과 연결해 필요한 파일만 실시간으로 불러와(Lazy Loading) HPC/SageMaker 학습을 가속합니다.
- **시험 함정**: 학습 완료 후 결과 모델을 다시 S3로 내보낸 뒤(Export) FSx 파일시스템을 삭제해 비용을 아낄 수 있습니다.

### 13.11 Amazon Bedrock Guardrails & Prompt Caching
- **핵심 정의**: 생성형 AI 입출력에서 유해 콘텐츠·PII·탈옥 공격을 차단하고 근거 기반 환각 검사(Contextual Grounding)를 수행하는 **Guardrails**와, 반복 긴 컨텍스트를 캐싱해 토큰 비용을 최대 90% 낮추는 **Prompt Caching**입니다.
- **시험 함정**: 모델 자체를 파인튜닝하지 않고도 엔터프라이즈 규정 준수 및 비용·지연시간 최적화를 동시에 달성하는 핵심 아키텍처 패턴입니다.

### 13.12 AWS Data Exports (CUR 2.0)
- **핵심 정의**: 모든 AWS 계정·리소스·태그별 시간 단위 상세 사용량과 요금을 Parquet/CSV 형식으로 S3에 자동 전달하여 Athena 및 QuickSight FinOps 분석의 원천 데이터로 쓰는 차세대 Cost and Usage Report입니다.
- **시험 함정**: 과거 3년 이상의 정밀 리소스 단위 원가 분석 및 태그별 Chargeback 구축 문제에서는 Cost Explorer UI가 아니라 **CUR 2.0 + Athena**가 정답입니다.

### 13.13 Amazon S3 Storage Lens
- **핵심 정의**: AWS Organizations 전체 수천 개 버킷의 스토리지 사용량, 암호화 비율, 비최신 버전 용량, 미완료 멀티파트 업로드(Incomplete Multipart Uploads) 비율을 단일 대시보드에서 집계·권고하는 서비스입니다.
- **시험 함정**: 무료 기본 지표(28개 이상)는 자동 활성화되며, 유료 Advanced Metrics를 켜면 접두사(Prefix) 단위와 CloudWatch 내보내기까지 지원합니다.

### 13.14 On-Demand Capacity Reservations (ODCR)
- **핵심 정의**: 특정 가용 영역(AZ) 내에 원하는 EC2 인스턴스 타입·플랫폼 용량을 언제든 즉시 기동할 수 있도록 물리적으로 사전 예약(Reserve)하는 기능입니다.
- **시험 함정**: ODCR은 요금 할인을 제공하지 않으며, **Regional Savings Plans / RI와 결합해야 용량 보장과 약정 할인을 동시에** 얻을 수 있습니다.

### 13.15 AWS Resource Control Policies (RCP)
- **핵심 정의**: AWS Organizations 수준에서 멤버 계정 내 S3, KMS, SQS, Secrets Manager, STS 같은 리소스 자체에 최대 허용 권한 경계를 일괄 강제하는 중앙 거버넌스 정책입니다.
- **시험 함정**: SCP가 계정의 **주체(IAM User/Role)** 를 통제한다면, **RCP는 계정 내 리소스(Resource Policy)** 로 들어오는 외부 요청(`aws:PrincipalOrgID` 외 접근 차단)을 전사적으로 막아줍니다.

### 13.16 CloudFront Origin Shield & VPC Origins
- **핵심 정의**: 전 세계 엣지 로케이션과 오리진 사이에 단일 중앙 L2 캐시를 추가해 오리진 부하를 줄이는 **Origin Shield**와, 프라이빗 서브넷 내부의 ALB/NLB/EC2를 퍼블릭 노출 없이 CloudFront에 직접 연결하는 **VPC Origins**입니다.
- **시험 함정**: 프라이빗 백엔드를 인터넷에 `0.0.0.0/0`으로 열지 않고 CloudFront만 통과시키려면 과거의 커스텀 헤더+WAF 트릭 대신 **CloudFront VPC Origins**가 최신 정답입니다.
### 13.17 AWS Nitro Enclaves
- **핵심 정의**: EC2 호스트 내부에 네트워크·스토리지·SSH 접근이 완전히 차단된 격리 CPU/메모리 연산 공간(Enclave)을 생성해 PII, 암호화 키, 금융 서명 데이터를 처리하는 기밀 컴퓨팅 기술입니다.
- **시험 함정**: KMS 키 정책의 암호화 증명(`ImageSha384`) 조건과 결합해 검증된 Enclave 코드만 평문 데이터 키를 받도록 강제합니다.

### 13.18 AWS Cost Anomaly Detection
- **핵심 정의**: 계절성과 과거 지출 패턴을 머신러닝으로 학습해 예상치 못한 서비스·계정·태그별 비용 급증을 실시간 탐지하고 SNS/Slack/이메일로 근본 원인과 함께 경보를 발송하는 FinOps 도구입니다.
- **시험 함정**: 고정 임계치($1,000 초과)만 감시하는 AWS Budgets와 달리, 평일/주말 패턴 변화를 반영해 급격한 이상 스파이크(예: 무한 루프 Lambda)를 조기에 잡아냅니다.

### 13.19 AWS Budgets Actions
- **핵심 정의**: 설정한 비용(Cost) 또는 사용량(Usage) 임계치에 도달했을 때 단순 알림을 넘어 지정된 IAM Policy/SCP를 자동 부착하거나 대상 EC2·RDS 인스턴스를 자동 중지하는 능동적 비용 통제 기능입니다.
- **시험 함정**: 샌드박스 개발 계정의 월 예산을 넘길 때 신규 인스턴스 생성을 자동 차단하는 거버넌스 정답입니다.

### 13.20 Amazon Aurora I/O-Optimized
- **핵심 정의**: 인스턴스·스토리지 기본 요금을 약 30% 높이는 대신 스토리지 I/O 요청 과금을 완전히 0원으로 만드는 Aurora 클러스터 스토리지 구성입니다.
- **시험 함정**: 기존 Aurora Standard 구성에서 **I/O 비용이 전체 클러스터 비용의 25%를 초과**하는 고트래픽 OLTP 워크로드는 I/O-Optimized로 전환 시 비용이 즉시 절감됩니다.

### 13.21 Amazon RDS Proxy
- **핵심 정의**: Lambda·ECS 등 서버리스 애플리케이션과 RDS/Aurora 사이에 위치해 수천 개의 짧은 DB 연결을 재사용 가능한 풀로 멀티플렉싱하고 Multi-AZ 페일오버 시간을 최대 66% 단축하는 완전 관리형 프록시입니다.
- **시험 함정**: Lambda 동시성 폭주로 RDS `Too many connections` 에러가 발생하는 시나리오의 1순위 정답입니다.

### 13.22 Kinesis Enhanced Fan-Out (HTTP/2)
- **핵심 정의**: Kinesis Data Streams의 각 컨슈머 애플리케이션에 샤드당 전용 2MB/s 읽기 처리량과 밀리초(~70ms) 푸시 전달을 독립적으로 보장하는 기능입니다.
- **시험 함정**: 여러 마이크로서비스(사기 탐지, 실시간 대시보드, 감사 적재)가 하나의 스트림을 동시에 지연 없이 읽어야 할 때 일반 공유 Polling 한계(2MB/s 공유)를 해결합니다.

### 13.23 Amazon Redshift RA3 & AQUA
- **핵심 정의**: 컴퓨팅 노드와 S3 기반 관리형 스토리지(Managed Storage)를 분리해 독립적으로 확장 가능한 차세대 Redshift 노드 패밀리(`RA3`)와 하드웨어 가속 캐시 계층입니다.
- **시험 함정**: 데이터 용량만 커지는데 비싼 컴퓨트 노드까지 함께 늘려야 했던 `dc2`/`ds2`의 한계를 완전히 해결합니다.

### 13.24 S3 Transfer Acceleration & Multipart Upload
- **핵심 정의**: 전 세계 사용자가 AWS 엣지 로케이션으로 업로드한 뒤 전용 백본망을 통해 S3 버킷으로 고속 전송하는 **Transfer Acceleration**과, 100MB 이상 대용량 객체를 병렬 청크로 올려 안정성·속도를 높이는 **Multipart Upload**(5GB 초과 시 필수)입니다.
- **시험 함정**: 미완료된 Multipart Upload 조각은 숨겨진 스토리지 요금을 발생시키므로 반드시 7일 만료 **Lifecycle Rule**을 걸어야 합니다.

### 13.25 AWS Organizations Tag Policies
- **핵심 정의**: 조직(OU) 또는 전사 계정 수준에서 특정 태그 키의 대소문자 표기와 허용되는 값 목록(예: `Env: prod|dev`)을 표준화하고 미준수 리소스를 감사·차단하는 거버넌스 정책입니다.
- **시험 함정**: Tag Policy 자체는 규정 준수 리포팅과 콘솔 입력 제어 역할을 하며, 잘못된 태그가 붙은 리소스 생성 자체를 API 레벨에서 막으려면 **SCP의 `aws:RequestTag` 조건**을 함께 사용해야 합니다.

### 13.26 Amazon DynamoDB Standard-IA
- **핵심 정의**: 거의 조회되지 않는 장기 보관 데이터(로그, 주문 이력, 감사 기록)를 위해 테이블 스토리지 비용을 60% 낮추고 대신 읽기/쓰기 요청 단가를 높인 테이블 클래스입니다.
- **시험 함정**: 테이블 전체 월 비용에서 **스토리지 비중이 50% 이상**일 때만 비용 효율적이며, 자주 읽고 쓰는 핫 테이블에 적용하면 오히려 총비용이 상승합니다.

### 13.27 AWS Fault Injection Service (FIS) & GameDay
- **핵심 정의**: 실제 프로덕션 아키텍처에 제어된 장애(AZ 격리, 인스턴스 강제 종료, 네트워크 패킷 손실, RDS 페일오버)를 주입해 복원력과 알람·자동 복구 체계를 검증하는 카오스 엔지니어링 서비스입니다.
- **시험 함정**: 실험 중 예상 외 장애 확산을 막기 위해 CloudWatch Alarm 기반 **Stop Condition** 설정이 모범 사례입니다.

### 13.28 AWS Lambda `arm64` (Graviton2) & Power Tuning
- **핵심 정의**: Lambda 함수의 CPU 아키텍처를 x86_64에서 AWS Graviton2(`arm64`)로 전환해 **최대 19% 높은 성능과 20% 낮은 비용**을 동시에 달성하고, Step Functions 기반 오픈소스 **AWS Lambda Power Tuning**으로 메모리-실행시간-비용 최적점을 찾는 기법입니다.
- **시험 함정**: Python/Node.js 순수 코드나 ARM64 호환 컨테이너 이미지에서는 코드 수정 거의 없이 즉각 비용을 절감할 수 있습니다.
### 13.29 AWS Schema Conversion Tool (SCT) & AWS DMS
- **핵심 정의**: Oracle·SQL Server 같은 상용 데이터베이스의 스키마와 저장 프로시저를 PostgreSQL/MySQL로 자동 변환하는 **SCT**와, 가동 중인 원본 DB의 초기 적재(Full Load) 및 실시간 변경분 복제(CDC)를 수행해 무중단 이관을 지원하는 **AWS DMS**입니다.
- **시험 함정**: 동종 이관(MySQL → Aurora MySQL)에는 SCT가 불필요하며 DMS(또는 네이티브 스냅샷/복제)만 사용합니다.

### 13.30 AWS AppSync (GraphQL & Subscriptions)
- **핵심 정의**: DynamoDB, Aurora, Lambda, OpenSearch 등 여러 백엔드 데이터 소스를 단일 GraphQL API로 통합하고 WebSocket 기반 실시간 구독(Subscriptions)과 모바일 오프라인 캐싱을 제공하는 완전 관리형 서버리스 서비스입니다.
- **시험 함정**: 모바일/웹 클라이언트가 여러 REST 엔드포인트를 여러 번 호출하는 병목(Over-fetching)을 줄이면서 실시간 푸시가 필요할 때 선택합니다.

### 13.31 AWS Instance Scheduler
- **핵심 정의**: 지정된 태그(예: `Schedule=office-hours`)가 붙은 비운영(Dev/Test) EC2 및 RDS 인스턴스를 업무 시간 외(야간·주말)에 자동으로 중지(Stop)하고 출근 시간에 다시 시작(Start)하는 AWS 공식 솔루션입니다.
- **시험 함정**: 평일 10시간(주 50시간)만 사용하는 개발 환경에 적용 시 주 168시간 대비 즉시 약 **70%의 컴퓨트 비용**을 절감합니다.

### 13.32 AWS License Manager & EC2 Dedicated Hosts
- **핵심 정의**: 온프레미스에서 구매한 코어·소켓 기반 상용 소프트웨어 라이선스(BYOL: Windows Server, SQL Server, Oracle)의 사용량을 추적·강제하는 **License Manager**와, 단일 고객에게 물리 서버 1대를 통째로 할당하는 **Dedicated Hosts**입니다.
- **시험 함정**: "물리적 소켓/코어 수에 묶인 기존 영구 라이선스를 재사용(BYOL)해야 한다"는 문제에서는 Shared/Dedicated Instances가 아니라 반드시 **Dedicated Hosts**가 정답입니다.
