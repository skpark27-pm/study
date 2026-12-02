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
