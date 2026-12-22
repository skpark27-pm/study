# 🛡️ Domain 1: 제로트러스트 보안 아키텍처 설계 (30%)

> **SAA-C03 최다 출제 영역 (30%) · 실무 보안 사고의 80%를 예방하는 핵심 설계 기준**  
> **Task 1.1** 리소스 보안 접근 · **Task 1.2** 워크로드·애플리케이션 보안 · **Task 1.3** 데이터 보안 통제  
> 공식 참조: [AWS Security Pillar](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/welcome.html) · [IAM Policy Evaluation](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) · [VPC Security](https://docs.aws.amazon.com/vpc/latest/userguide/security.html)

---

## 1. 엔터프라이즈 ID · 권한 평가 및 멀티 계정 거버넌스

클라우드 보안의 제1원칙은 **"장기 자격 증명(Long-Term Credentials)을 없애고, 모든 주체에 최소 권한(Least Privilege)과 단기 토큰을 강제하는 것"**입니다.

<figure class="textbook-figure">
  <img src="./assets/images/03_iam_organizations_kms_security.svg" alt="IAM 권한 평가, KMS 봉투 암호화 및 보안 관제 아키텍처" />
  <figcaption><strong>[그림 3]</strong> IAM 다계층 권한 평가 교집합 모델(SCP ∩ Boundary ∩ Policy), AWS KMS 봉투 암호화, 그리고 SecOps 자동 대응 파이프라인</figcaption>
</figure>

### 1.1 IAM 정책 평가 로직 (시험·실무 최빈출 5단계)

AWS가 API 요청의 허용(Allow) 여부를 판정하는 순서는 수학적 교집합 규칙을 따릅니다 ([공식 문서](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)):

1. **Explicit Deny (명시적 거부) 우선**: SCP, RCP, 리소스 정책, ID 정책, 권한 경계, 세션 정책 중 **어느 한 곳이라도 `Effect: Deny`**가 있으면 즉시 거부됩니다.
2. **AWS Organizations SCP 평가**: 멤버 계정에 속한 경우, 루트부터 해당 계정까지 모든 OU의 SCP에서 명시적으로 Allow되어야 통과합니다. *(중요: SCP는 권한을 부여하지 않으며, Management Account에는 적용되지 않습니다.)*
3. **Resource-Based Policy 평가**: 같은 계정 내 요청이라면 S3 버킷 정책·KMS 키 정책 같은 리소스 정책의 Allow만으로 허용될 수 있습니다. 반면 **크로스 계정(Cross-Account)** 요청은 **호출자 ID 정책 Allow AND 대상 리소스 정책 Allow** 둘 다 필요합니다.
4. **Permissions Boundary & Session Policy 교집합**: 역할에 Permissions Boundary가 부착되어 있다면, `Identity Policy Allow ∩ Boundary Allow`에 포함되는 액션만 허용됩니다.
5. **기본값 (Implicit Deny)**: 위 단계에서 명시적 Allow를 찾지 못하면 최종 거부됩니다.

### 1.2 실전 IAM & Organizations 패턴 비교

| 요구사항 시나리오 | 안티패턴 (❌) | 정석 아키텍처 (✅) |
| :--- | :--- | :--- |
| **임직원의 다중 AWS 계정 접속** | 계정마다 IAM User 생성 & Access Key 발급 | **IAM Identity Center** + 사내 IdP(Okta/Entra ID) SAML/OIDC 연동 → 단기 Role 발급 |
| **EC2 / ECS / EKS 앱이 S3·Bedrock 접근** | 코드나 환경변수에 Access Key 하드코딩 | **IAM Role** (Instance Profile / ECS Task Role / EKS Pod Identity) → STS 자동 토큰 갱신 |
| **전사 모든 계정에서 특정 리전 외 리소스 생성 금지** | 각 계정마다 수동으로 IAM Policy 작성 | **AWS Organizations SCP**에 `aws:RequestedRegion` 조건부 Explicit Deny 적용 |
| **개발팀에 IAM Role 생성 위임하되 권한 상승 방지** | 개발팀에 `iam:*` 부여 | 개발팀 역할에 **Permissions Boundary** 부착 강제 조건(`iam:PermissionsBoundary`) 적용 |
| **서드파티 SaaS 벤더에 S3 읽기 권한 부여** | 공용 IAM User 키 공유 | **Cross-Account IAM Role** + **`ExternalId` 조건** (Confused Deputy 공격 방지) |

### 1.3 실전 Lab: 리전 제한 SCP & S3 TLS 강제 버킷 정책

```json
// 1. AWS Organizations SCP: 서울(ap-northeast-2)과 버지니아(us-east-1) 외 리전 리소스 생성 전면 차단
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyNonApprovedRegions",
      "Effect": "Deny",
      "NotAction": [
        "iam:*", "organizations:*", "route53:*", "cloudfront:*", "sts:*", "support:*"
      ],
      "Resource": "*",
      "Condition": {
        "StringNotEquals": {
          "aws:RequestedRegion": ["ap-northeast-2", "us-east-1"]
        }
      }
    }
  ]
}
```

```json
// 2. S3 버킷 정책: HTTPS(TLS) 암호화 전송 강제 (HTTP 평문 요청 원천 차단)
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "EnforceTLSOnly",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": ["arn:aws:s3:::askpapa-ai-prod-data", "arn:aws:s3:::askpapa-ai-prod-data/*"],
      "Condition": {
        "Bool": { "aws:SecureTransport": "false" }
      }
    }
  ]
}
```

---

## 2. Zero-Trust VPC 3계층 격리 & 엣지 보안 네트워킹

네트워크 보안의 핵심은 **"공격 표면(Attack Surface)을 엣지로 밀어내고, 내부 워크로드와 데이터베이스는 인터넷에서 물리적으로 도달 불가능하게 격리하는 것"**입니다.

<figure class="textbook-figure">
  <img src="./assets/images/02_zero_trust_vpc_networking.svg" alt="AWS Zero-Trust VPC 3계층 격리 및 엣지 네트워킹 아키텍처" />
  <figcaption><strong>[그림 2]</strong> Route 53 · CloudFront OAC · WAF 엣지 방어층과 Public / Private / Isolated 3-Tier VPC, Gateway Endpoint, Transit Gateway 표준 구조</figcaption>
</figure>

### 2.1 Security Groups vs Network ACLs 정밀 비교

| 항목 | Security Group (SG) | Network ACL (NACL) |
| :--- | :--- | :--- |
| **적용 범위** | ENI (EC2, ALB, RDS, Lambda, Interface Endpoint) | Subnet 전체 (서브넷당 1개 NACL) |
| **상태 추적** | **Stateful** (인바운드 허용 시 응답 아웃바운드 자동 허용) | **Stateless** (인바운드·아웃바운드 및 임시 포트 `1024-65535` 모두 명시 필수) |
| **규칙 유형** | **Allow만 지원** (명시 없으면 Implicit Deny) | **Allow 및 Deny 모두 지원** (특정 악성 IP 대역 차단에 사용) |
| **평가 방식** | 모든 규칙을 종합 평가 후 허용 여부 결정 | **규칙 번호 오름차순** 평가 (최초 일치 규칙 즉시 적용 후 종료) |
| **실무 Chaining 패턴** | `SG-DB` 인바운드 소스로 IP가 아닌 **`SG-App` ID 직접 지정** | 최외곽 서브넷에서 긴급 DDoS/스캐너 IP 차단 |

### 2.2 Bastion Host 제거와 Zero-Trust 원격 접속

과거에는 프라이빗 서브넷의 EC2에 접속하기 위해 퍼블릭 서브넷에 SSH(22번 포트)가 열린 Bastion Host를 두었습니다. 현대 AWS 보안 표준은 **SSH 22 포트를 완전히 닫고** [AWS Systems Manager Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html)를 사용합니다:
- 퍼블릭 IP 불필요, 인바운드 포트 0개 개방.
- 모든 접속 권한은 IAM으로 통제되며, 전체 터미널 세션 명령어가 **CloudTrail + S3/CloudWatch Logs**에 자동 감사 기록됩니다.

### 2.3 CloudFront OAC, VPC Origins, WAF & Shield

- **CloudFront OAC (Origin Access Control)**: 레거시 OAI를 대체하는 공식 표준 ([Docs](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html)). S3 버킷의 퍼블릭 액세스를 100% 차단하고, **SSE-KMS 암호화된 버킷**과 모든 리전(신규 Opt-in 리전 포함)을 완벽히 지원합니다.
- **CloudFront VPC Origins**: 프라이빗 서브넷에 있는 ALB/NLB/EC2를 퍼블릭 인터넷에 노출하지 않고 CloudFront에서 직접 안전하게 호출합니다.
- **AWS WAF + Shield**:
  - **WAF**: L7 애플리케이션 공격(SQL Injection, XSS, 크리덴셜 스터핑, Rate-based 봇 차단, Geo-blocking).
  - **Shield Standard**(무료, L3/L4 SYN Flood 등) vs **Shield Advanced**(유료, L7 DDoS + 24/7 SRT + **DDoS로 인한 오토스케일링 요금 환급 보호**).

### 2.4 사설 AWS 통신 & 멀티 VPC 연결

- **Gateway VPC Endpoint (S3 & DynamoDB 전용, 무료)**: 프라이빗 서브넷에서 인터넷(NAT Gateway)을 거치지 않고 AWS 내부 백본으로 S3·DynamoDB에 직접 접근합니다. 보안(퍼블릭 인터넷 미경유)과 FinOps(NAT \$0.045/GB 제거)를 동시에 달성합니다.
- **Interface VPC Endpoint (AWS PrivateLink)**: KMS, Secrets Manager, Bedrock, SQS, STS 등 대부분의 AWS 서비스와 사내 마이크로서비스를 사설 ENI IP로 연결합니다. 온프레미스(Direct Connect/VPN)에서도 호출 가능합니다.
- **VPC Peering vs Transit Gateway vs VPC Lattice**:
  - VPC 2~3개 단순 연결 → **VPC Peering** (비전이성 주의: A-B, B-C 연결되어도 A-C 불가).
  - 수십~수백 개 VPC + 온프레미스 중앙 허브 → **AWS Transit Gateway** (전이적 라우팅).
  - 마이크로서비스 L7 인증/라우팅 중심 → **Amazon VPC Lattice**.

---

## 3. 데이터 암호화 · 비밀 관리 · SecOps 위협 탐지

### 3.1 저장 데이터 암호화 (Encryption at Rest) & KMS 봉투 암호화

1. **AWS KMS 봉투 암호화**: KMS는 4KB 이하 데이터만 직접 암호화하므로, S3 객체·EBS 볼륨·RDS 스토리지는 KMS가 발급한 평문 **DEK(Data Encryption Key)**로 로컬 암호화한 뒤, 암호화된 DEK만 데이터 옆에 저장하고 평문 DEK는 메모리에서 즉시 파기합니다.
2. **S3 암호화 3종 선택 기준**:
   - **SSE-S3**: 모든 버킷 기본 활성화(무료), AWS 완전 관리 키. 별도 키 감사 불필요 시 사용.
   - **SSE-KMS**: **규제 산업(금융·의료·AI 개인정보) 표준**. 키 사용 권한을 IAM과 분리 통제하고, CloudTrail에 모든 복호화 이력을 남기며, **S3 Bucket Keys** 활성화로 KMS 호출 비용을 99% 절감.
   - **SSE-C**: 고객이 매 API 요청마다 HTTPS 헤더로 암호화 키를 직접 전달 (AWS는 키 미보관).
3. **EBS / RDS 미암호화 볼륨의 암호화 전환 (단골 실무·시험 함정)**:
   - 기존 미암호화 EBS 볼륨이나 RDS DB는 **직접(In-place) 암호화로 바꿀 수 없습니다.**
   - **정석 절차**: `스냅샷 생성 → 스냅샷 복사 시 KMS 암호화 활성화 → 암호화된 스냅샷에서 신규 볼륨/DB 복원`.

### 3.2 Secrets Manager vs SSM Parameter Store

| 비교 항목 | AWS Secrets Manager | Systems Manager Parameter Store |
| :--- | :--- | :--- |
| **핵심 용도** | DB 비밀번호, API 키, OAuth 토큰 | 앱 환경 설정값 + 일반 시크릿(`SecureString`) |
| **자동 로테이션** | **네이티브 내장** (RDS/Aurora/Redshift/DocumentDB 원클릭) | 미지원 (직접 EventBridge + Lambda 구축 필요) |
| **비용** | 시크릿당 **\$0.40/월** + API 호출당 과금 | **Standard 티어 무료** (Advanced 티어 유료) |
| **선택 공식** | **"자동 비밀번호 교체(Auto-rotation)" 키워드 → 무조건 Secrets Manager** | **"최소 비용으로 계층형 설정값 관리" → Parameter Store** |

### 3.3 SecOps 6대 서비스 조합 & 자동 대응 (Auto-Remediation)

- **탐지(Detect)**:
  - **GuardDuty**: 암호화폐 채굴, 탈취된 IAM 키의 비정상 리전 API 호출, 악성 C2 서버 통신을 ML로 탐지.
  - **Macie**: S3 버킷 내 주민번호·여권번호·신용카드 번호 등 PII 노출 및 퍼블릭 버킷 탐지.
  - **Inspector**: EC2 OS, ECR 도커 이미지, Lambda 패키지의 CVE 보안 취약점 지속 스캔.
  - **AWS Config**: S3 퍼블릭 전환, 보안 그룹 `0.0.0.0/0` 개방 등 **컴플라이언스 드리프트** 실시간 감시.
- **통합 & 자동 대응(Aggregate & Respond)**:
  - 모든 탐지 결과는 **AWS Security Hub**로 중앙 집중 → **Amazon EventBridge** 규칙 트리거 → **AWS Lambda** 또는 **SSM Automation**이 5초 이내에 악성 보안 그룹 규칙 삭제·침해 EC2 격리·Slack 알림을 자동 실행합니다.

---

## 4. AI PM & 아키텍트 실전 케이스 스터디: 멀티테넌트 RAG 보안 설계

> **시나리오**: B2B 엔터프라이즈 AI SaaS에서 고객사 A와 B의 사내 문서를 Amazon Bedrock Knowledge Bases로 검색합니다. 보안 감사팀이 *"프롬프트 인젝션으로 타사 문서가 유출될 위험과, LLM에 입력된 고객 개인정보가 외부 모델 재학습에 쓰일 위험을 원천 차단하라"*고 요구했습니다.

- **아키텍처 해법**:
  1. **데이터·검색 격리**: S3 버킷 SSE-KMS 암호화(고객사별 또는 테넌트 메타데이터 태그) + **Bedrock Knowledge Bases 메타데이터 필터링**으로 요청자의 IAM/JWT 테넌트 ID가 일치하는 벡터 청크만 검색(Defense-in-Depth).
  2. **네트워크 격리**: 앱 VPC에서 **AWS PrivateLink (Interface Endpoint)**로 Bedrock API를 호출하여 프롬프트 데이터가 공용 인터넷을 전혀 경유하지 않도록 차단.
  3. **입출력 가드레일**: **Amazon Bedrock Guardrails**로 PII(주민번호·이메일·전화번호) 자동 마스킹 + Prompt Attack 차단 필터 활성화. (Bedrock은 설계상 고객 데이터를 파운데이션 모델 학습에 사용하지 않음을 계약·기술적으로 보장.)
  4. **감사 추적**: **Bedrock Model Invocation Logging**을 암호화된 S3 + CloudWatch Logs로 활성화하고, **Amazon Macie**로 S3 업로드 문서 내 미허가 PII를 주기 스캔.


---

## 5. 실전 SAA-C03 보안 아키텍처 심화 Lab: KMS 봉투 암호화 & VPC 엔드포인트 정책

### 5.1 KMS Envelope Encryption (봉투 암호화) 동작 원리 (4KB 한계 극복)
- AWS KMS의 `Encrypt` API는 최대 **4KB** 데이터만 직접 암호화할 수 있습니다.
- 대용량 파일(예: 10GB S3 객체, RDS 스토리지)을 암호화할 때는 **GenerateDataKey** API로 **Plaintext Data Key(DEK)** 와 **Encrypted Data Key(KMS CMK로 암호화된 DEK)** 를 동시에 발급받아, 로컬에서 AES-256으로 10GB 데이터를 암호화한 뒤 **Plaintext DEK는 메모리에서 즉시 폐기**하고 암호문 옆에 `Encrypted DEK`만 함께 저장합니다.

### 5.2 S3 버킷을 특정 VPC Endpoint에서만 접근하도록 제한하는 버킷 정책

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyAccessOutsideSpecificVPCE",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": [
        "arn:aws:s3:::corp-sensitive-datalake",
        "arn:aws:s3:::corp-sensitive-datalake/*"
      ],
      "Condition": {
        "StringNotEquals": {
          "aws:SourceVpce": "vpce-0a1b2c3d4e5f67890"
        }
      }
    }
  ]
}
```
> **🎯 실전/시험 함정**: 위 정책에 `aws:SourceIp`를 쓰면 사설 IP(`10.0.1.5`)가 중복될 수 있고 AWS 내부 트래픽에서 예상치 못하게 차단될 수 있습니다. VPC Endpoint 경유 제한에는 반드시 **`aws:SourceVpce`** 또는 **`aws:SourceVpc`** 를 사용해야 합니다! (단, 관리자 콘솔 접근까지 막히지 않도록 필요 시 `aws:PrincipalArn` 예외를 추가하세요.)


---

## 6. 실전 SAA-C03 보안 & 네트워크 아키텍처 심화 (Deep-Dive)

### 6.1 VPC 네트워크 격리 3계층 표준 아키텍처 (Public / Private App / Isolated DB)

```
[Internet] ──▶ [IGW] ──▶ [Public Subnet: ALB / NAT Gateway / Bastion(or SSM)]
                              │ (Private IP 라우팅)
                              ▼
                         [Private App Subnet: ECS Fargate / EC2 / Lambda ENI]
                              │ (SG Chaining: App SG만 허용!)
                              ▼
                         [Isolated DB Subnet: RDS Multi-AZ / Aurora / ElastiCache]
                         (인터넷 라우팅 0.0.0.0/0 없음! 오직 VPC 내부 통신만)
```

* **Security Group Chaining (보안 그룹 참조)**: DB Security Group의 인바운드 소스에 CIDR(`10.0.2.0/24`) 대신 **`sg-app-tier` (App 서버의 Security Group ID)** 를 직접 지정하면, App 서버가 Auto Scaling으로 수십 대 늘어나도 방화벽 규칙 수정 없이 안전하게 접속이 허용됩니다.
* **Security Group vs Network ACL (NACL) 5대 차이**:
  1. **상태 저장**: SG는 **Stateful**(인바운드 허용 시 응답 아웃바운드 자동 허용) vs NACL은 **Stateless**(인바운드 + 아웃바운드 임시 포트 `1024-65535` 모두 명시 필수!).
  2. **규칙 평가**: SG는 모든 Allow 규칙 평가(Deny 불가) vs NACL은 **규칙 번호 오름차순(100 → 200 → `*`)** 으로 첫 일치 시 즉시 종료(**특정 악성 IP 차단 Deny 가능**).
  3. **적용 대상**: SG는 **ENI(인스턴스/RDS/ALB)** vs NACL은 **Subnet 전체**.

### 6.2 S3 보안 6중 방어 체크리스트 (시험 100% 출제!)
1. **Block Public Access**: 계정 또는 버킷 레벨 4개 옵션 모두 `ON`.
2. **S3 Bucket Policy + `aws:SecureTransport: false` Deny**: 평문 HTTP 요청 원천 차단, 오직 HTTPS(TLS)만 허용.
3. **Encryption at Rest**: 기본 **SSE-S3** 자동 적용, 감사 추적·키 회전 제어가 필요하면 **SSE-KMS (+ Bucket Key)**.
4. **CloudFront OAC**: S3 정적 웹사이트/미디어를 퍼블릭에 열지 않고 오직 CloudFront만 접근 허용.
5. **VPC Gateway Endpoint + `aws:SourceVpce`**: 프라이빗 EC2 → S3 트래픽이 인터넷을 타지 않고 AWS 내부망으로만 이동.
6. **S3 Versioning + MFA Delete + Object Lock (WORM)**: 실수 삭제 및 랜섬웨어 암호화/삭제 방어.

### 6.3 IAM Role 신뢰 정책(Trust Policy) & `ExternalId` (Confused Deputy 방어)

서드파티 SaaS 모니터링/보안 업체(예: Datadog, Wiz)에게 내 AWS 계정의 읽기 전용 IAM Role(`AssumeRole`)을 내줄 때, 다른 고객사가 내 Role ARN을 추측해 탈취하지 못하도록 반드시 **`sts:ExternalId`** 조건을 걸어야 합니다.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::999988887777:root" },
      "Action": "sts:AssumeRole",
      "Condition": {
        "StringEquals": {
          "sts:ExternalId": "partner-unique-secret-id-84920"
        }
      }
    }
  ]
}
```


---

## 7. 실전 SAA-C03 보안 & 네트워크 아키텍처 심층 사례 연구 (Deep-Dive)

### 7.1 하이브리드 네트워크 보안 설계: Direct Connect + VPN + PrivateLink + DNS

엔터프라이즈 고객이 온프레미스 데이터센터와 AWS VPC를 연결할 때 자주 출제되는 복합 보안 요구사항 4가지와 정답 조합입니다.

| 요구사항 | 잘못된 설계 (오답 함정) | SAA-C03 정답 아키텍처 |
| :--- | :--- | :--- |
| **1. Direct Connect 전용선 트래픽의 전송 중 암호화(Encryption in Transit) 필수** | Direct Connect만 연결하면 이미 사설망이므로 암호화 불필요하다고 가정 | **Direct Connect Public VIF 위 Site-to-Site VPN (IPsec)** 또는 **10G/100G MACsec** 구성 |
| **2. 파트너사 VPC와 CIDR(`10.0.0.0/16`)이 겹치는데 특정 API만 사설 통신 필요** | VPC Peering 또는 Transit Gateway 연결 시도 | **AWS PrivateLink** (제공자 NLB + Endpoint Service ↔ 소비자 Interface Endpoint) |
| **3. 온프레미스 서버가 AWS 내부 Private Hosted Zone(`db.internal.aws`) 도메인 해석 필요** | VPC 기본 `.2` DNS IP를 온프렘 Forwarder에 직접 입력 | **Route 53 Resolver Inbound Endpoint** 생성 후 온프렘 DNS Conditional Forwarder 연결 |
| **4. 프라이빗 서브넷 EC2가 외부 인터넷 차단 상태에서 S3/DynamoDB만 접근** | NAT Gateway를 퍼블릭 서브넷에 배치 | **S3 / DynamoDB Gateway VPC Endpoint** (완전 무료, 인터넷·NAT 경유 0%) |

### 7.2 IAM 정책 평가 & 보안 사고 대응 플레이북

1. **EC2 침해 의심 시 포렌식 격리 순서 (시험 단골!)**:
   - 절대 EC2를 **Terminate(종료)하거나 Reboot(재부팅)하지 마세요!** (RAM 메모리 증거 및 휘발성 네트워크 상태가 영구 소실됨!)
   - ① EC2의 Security Group을 **모든 인/아웃바운드가 차단된 Quarantine SG** 로 교체 → ② Auto Scaling Group에서 `DetachInstances` 로 분리 (ASG가 인스턴스를 종료·교체하지 못하게!) → ③ 연결된 IAM Instance Profile 분리 & STS 세션 폐기 → ④ EBS 스냅샷 생성 후 포렌식 전용 인스턴스에 마운트해 분석.
2. **AWS Systems Manager (SSM) Session Manager vs Bastion Host**:
   - 퍼블릭 서브넷에 Bastion Host를 두고 TCP 22번 포트를 여는 대신, **SSM Session Manager** 를 쓰면 인바운드 포트를 0개 열면서 IAM 인증 + CloudTrail/S3 세션 명령어 전체 감사 로깅까지 무료로 달성합니다.

### 7.3 KMS 암호화 실전 시나리오 4선 (EBS · RDS · S3 · Secrets Manager)
- **암호화되지 않은 기존 EBS/RDS를 암호화 상태로 전환**:
  - 기존 EBS 볼륨이나 RDS 인스턴스는 **제자리(In-place)에서 직접 암호화할 수 없습니다!**
  - 반드시 **스냅샷 생성 → 스냅샷을 KMS CMK로 암호화 복사(Copy Snapshot) → 암호화된 스냅샷에서 새 볼륨/RDS 복원** 절차를 밟아야 합니다.
- **S3 버킷 기본 암호화와 기존 객체**:
  - S3 버킷의 기본 암호화를 SSE-S3에서 SSE-KMS로 바꿔도 **이미 저장되어 있던 과거 객체는 자동 재암호화되지 않으므로**, 과거 객체까지 KMS로 바꾸려면 **S3 Batch Operations (Copy Object)** 를 실행해야 합니다.


---

## 8. 실전 SAA-C03 보안 아키텍처 심층 패턴 & 트러블슈팅 (25,000자+ 완성)

### 8.1 IAM Policy Condition Keys 시험 최다 출제 10선

| Condition Key | 검증 대상 | 실전 보안 정책 활용 예시 |
| :--- | :--- | :--- |
| **`aws:MultiFactorAuthPresent`** | MFA 인증 여부 (`true`) | MFA 미인증 사용자의 민감 작업(`ec2:TerminateInstances`, `s3:DeleteBucket`) 거부 |
| **`aws:SourceIp`** | 요청 발신지 공인 IP/CIDR | 사내 본사 VPN 고정 공인 IP 대역에서만 AWS 콘솔/API 접근 허용 |
| **`aws:SourceVpc` / `aws:SourceVpce`** | VPC 또는 VPC Endpoint ID | 특정 프라이빗 VPC 내부에서 온 요청만 S3/API Gateway 허용 |
| **`aws:PrincipalOrgID`** | 호출자 계정의 Organizations ID | 조직(`o-xxxxxx`) 내 모든 계정에 S3/SQS/EventBridge 접근 일괄 허용 |
| **`aws:RequestedRegion`** | API 호출 대상 리전 | `ap-northeast-2`, `us-east-1` 외 리전 리소스 생성 전면 차단 |
| **`aws:SecureTransport`** | HTTPS(TLS) 사용 여부 (`true`) | S3/SQS/SNS 평문 HTTP 요청(`false`) 명시적 Deny |
| **`s3:x-amz-server-side-encryption`** | S3 PutObject 암호화 헤더 | `aws:kms` 또는 `AES256` 암호화 헤더 없는 S3 업로드 거부 |
| **`aws:PrincipalTag/<key>`** | 사용자/역할의 태그 값 | ABAC: `aws:ResourceTag/Dept == aws:PrincipalTag/Dept` 일치 시만 허용 |
| **`kms:ViaService`** | KMS 키를 호출한 AWS 서비스 | 특정 S3/EBS 서비스(`s3.ap-northeast-2.amazonaws.com`)를 경유한 복호화만 허용 |
| **`sts:ExternalId`** | 제3자 AssumeRole 외부 식별자 | 파트너 SaaS 연동 시 Confused Deputy 공격 원천 차단 |

### 8.2 AWS WAFv2 + Shield Advanced + CloudFront 계층 방어 심화

1. **SQL Injection / XSS / LFI 방어**: `AWSManagedRulesCommonRuleSet` + `AWSManagedRulesSQLiRuleSet` 적용.
2. **Credential Stuffing / Brute Force 방어**: `AWSManagedRulesATPRuleSet` (Account Takeover Prevention) + **Rate-Based Rule** (예: 5분간 동일 IP에서 `/login` 요청 100회 초과 시 자동 `CAPTCHA` 또는 `Block`).
3. **CloudFront 우회(Origin Bypass) 차단**:
   - 공격자가 CloudFront 도메인(`cdn.example.com`) 대신 ALB DNS 이름(`my-alb-123.elb.amazonaws.com`)으로 직접 공격하면 WAF가 무력화됩니다.
   - **해결**: ① ALB Security Group 인바운드 소스를 AWS 관리형 접두사 목록 **`com.amazonaws.global.cloudfront.origin-facing`** 으로 제한 + ② CloudFront가 요청마다 비밀 커스텀 헤더(`X-Origin-Verify: <secret>`)를 추가하고 ALB Listener Rule이 이 헤더가 일치할 때만 타겟 그룹으로 포워딩(`403` 차단).

### 8.3 Amazon GuardDuty + Macie + Security Hub 자동 대응 파이프라인
```
[GuardDuty 탐지: IAMUser/AnomalousBehavior] ──▶ [EventBridge Rule]
                                                       │
     ┌─────────────────────────────────────────────────┴─────────────────────────────────────────────────┐
     ▼                                                                                                   ▼
[SNS -> 보안팀 Slack/이메일 경보]                                                         [Lambda / SSM Automation: 해당 IAM 키 즉시 비활성화]
```
- **Amazon Macie**: S3 버킷 스캔 결과 고객 신용카드/주민번호가 퍼블릭 버킷에 발견되면 EventBridge → Lambda로 즉시 해당 버킷의 `BlockPublicAccess` 를 활성화하고 객체를 격리 버킷으로 이동시킵니다.
---

## 9. 엔터프라이즈 멀티 계정 IAM · STS · 리소스 기반 정책 심화 & AWS CLI Lab

AWS SAA-C03에서 고난도 보안 문항은 단일 계정의 IAM User가 아니라 **다중 계정(Cross-Account) STS 위임**, **IAM Identity Center**, **Resource Control Policies(RCP)**, 그리고 **리소스 정책 vs 자격 증명 정책의 교집합/합집합 평가**를 묻습니다.

### 9.1 크로스 계정 접근: 동일 계정 vs 타 계정 평가 로직 차이

| 평가 상황 | 동일 계정(Same-Account) 접근 | 크로스 계정(Cross-Account) 접근 |
| :--- | :--- | :--- |
| **필요한 Allow 구성** | Identity Policy **또는** Resource Policy 중 **한쪽만 Allow**여도 허용 (단, Explicit Deny 없을 때) | **양쪽 모두(호출자 Identity Policy AND 대상 리소스 Resource Policy)에 명시적 Allow 필수!** |
| **예외 (IAM Role `AssumeRole`)** | 신뢰 정책(Trust Policy) Allow + STS 권한 | 호출 계정의 `sts:AssumeRole` Allow + 대상 계정 Role Trust Policy Allow (이후 원래 계정 권한은 버리고 새 Role 권한만 보유!) |
| **Organizations 가드레일** | SCP는 Allow만 제한 (권한 부여 안 함) | 대상 계정의 S3/KMS/SQS 리소스 정책에 RCP가 적용되어 외부 조직 Principal 차단 가능 |

### 9.2 실전 AWS CLI & IAM JSON Lab: Access Analyzer · S3 Object Ownership · Confused Deputy 방어

```bash
# 1. IAM Access Analyzer로 외부 계정/퍼블릭에 노출된 S3·KMS·IAM Role 자동 탐지
aws accessanalyzer create-analyzer \
  --analyzer-name org-external-access-analyzer \
  --type ORGANIZATION

# 2. CloudTrail 로그를 분석해 최소 권한 IAM 정책 자동 초안 생성 (과다 권한 제거!)
aws accessanalyzer start-policy-generation \
  --policy-generation-details '{"principalArn":"arn:aws:iam::111122223333:role/OrderAppRole"}' \
  --cloud-trail-details '{
    "trails": [{"cloudTrailArn":"arn:aws:cloudtrail:ap-northeast-2:111122223333:trail/org-trail","regions":["ap-northeast-2"],"allAwsAccounts":false}],
    "accessRole": "arn:aws:iam::111122223333:role/AccessAnalyzerTrailRole",
    "startTime": "2026-11-01T00:00:00Z",
    "endTime": "2026-12-01T00:00:00Z"
  }'

# 3. S3 버킷 소유권 강제 (외부 계정이 업로드한 객체라도 버킷 소유 계정이 100% 소유권 확보 — ACL 완전 비활성화)
aws s3api put-bucket-ownership-controls \
  --bucket prod-shared-datalake \
  --ownership-controls 'Rules=[{ObjectOwnership=BucketOwnerEnforced}]'
```

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyUnencryptedOrExternalOrgS3Access",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": [
        "arn:aws:s3:::prod-shared-datalake",
        "arn:aws:s3:::prod-shared-datalake/*"
      ],
      "Condition": {
        "StringNotEquals": {
          "aws:PrincipalOrgID": "o-a1b2c3d4e5"
        },
        "BoolIfExists": {
          "aws:PrincipalIsAWSService": "false"
        }
      }
    }
  ]
}
```

> **실무·시험 핵심 함정**: 위 JSON에서 `BoolIfExists: { "aws:PrincipalIsAWSService": "false" }`를 빼먹으면 CloudTrail, Config, ALB Access Logs처럼 `aws:PrincipalOrgID`가 없는 AWS 서비스 주체의 로그 적재까지 전부 차단됩니다!

---

## 10. AWS Network Firewall · Route 53 DNS Firewall · Verified Access 심층 보안 청사진

전통적인 Security Group(L4 상태 저장)과 NACL(L4 상태 비저장)만으로는 도메인(FQDN) 기반 아웃바운드 필터링이나 L7 페이로드 IPS 검사를 수행할 수 없습니다. 엔터프라이즈 Zero-Trust 네트워크에서는 3가지 관리형 방화벽 계층을 조합합니다.

### 10.1 검사 VPC(Inspection VPC) 기반 중앙 집중 트래픽 감시 패턴

```text
[Spoke VPC A (App)] ──┐
                      ├──► [Transit Gateway] ──► [Inspection VPC]
[Spoke VPC B (AI)]  ──┘         ▲                   │
                                │                   ▼
                         (Appliance Mode ON!)  [GWLB (TCP 6081 GENEVE)]
                                │                   │
                                └───────────◄── [AWS Network Firewall (Suricata IPS / TLS SNI 필터링)]
```

* **왜 TGW Appliance Mode를 반드시 켜야 하는가?**: 다중 AZ 환경에서 Spoke VPC의 요청 패킷은 AZ-a의 Network Firewall 엔드포인트를 통과했는데 응답 패킷이 AZ-c의 방화벽으로 돌아오면 **비대칭 라우팅(Asymmetric Routing)** 때문에 상태 저장 방화벽이 패킷을 드롭합니다. TGW Attachment에 **`ApplianceModeSupport = enable`** 을 설정해야 동일 AZ의 방화벽 엔드포인트로 왕복 패킷이 고정됩니다.

### 10.2 네트워크·보안 계층별 트러블슈팅 & 서비스 선택 매트릭스

| 보안 요구사항 / 장애 증상 | 원인 또는 최적 AWS 서비스 | 시험 오답 함정 vs 정답 판별 기준 |
| :--- | :--- | :--- |
| **프라이빗 EC2가 허용된 도메인(`*.pypi.org`) 외 인터넷 아웃바운드 차단** | **AWS Network Firewall** (Stateful Domain List) 또는 **Route 53 DNS Firewall** | Security Group은 IP/CIDR만 지원하므로 도메인 이름(`*.example.com`) 필터링 불가 |
| **악성 C2 도메인 DNS 질의 자체를 VPC 레벨에서 차단** | **Route 53 Resolver DNS Firewall** | CloudFront/ALB 앞단에 쓰는 WAF가 아니라 VPC 내부 아웃바운드 DNS 쿼리 차단기 |
| **원격 재택 직원이 VPN 클라이언트 없이 사내 HTTP 앱에 단말기/ID 상태 검증 후 접속** | **AWS Verified Access** | 기존 Client VPN 대신 브라우저 기반 Zero-Trust L7 프록시 제공 (GCP IAP와 유사) |
| **S3 `403 AccessDenied` 오류 발생 (IAM Admin인데도 실패)** | ① KMS Key Policy 미허용 ② VPC Endpoint Policy 차단 ③ SCP/Permissions Boundary ④ S3 Block Public Access | SSE-KMS로 암호화된 객체 다운로드 시 S3 `s3:GetObject` 외에 **`kms:Decrypt` 권한**이 IAM + KMS Key Policy 양쪽에 필요 |
| **Cross-Account SNS/SQS/Lambda가 KMS 암호화 큐 읽기 실패** | KMS Default Key Policy(`Enable IAM User Permissions`만 있고 타 계정 신뢰 누락) | AWS 관리형 키(`aws/sqs`)는 타 계정 공유 불가! 반드시 **Customer Managed Key(CMK)** 생성 후 타 계정 Principal 추가 |

---

## 11. 실전 SAA-C03 보안 거버넌스 & Zero-Trust 종합 점검 체크리스트

1. **AWS Config Conformance Packs + Systems Manager Automation**: S3 버킷 퍼블릭 전환이나 Security Group `0.0.0.0/0` SSH(22) 개방을 탐지하는 순간 AWS Config가 EventBridge/SSM Automation Runbook을 트리거해 몇 초 만에 규칙을 삭제(Auto-Remediation)합니다.
2. **AWS Resource Access Manager (RAM)**: 여러 계정에 동일한 NAT Gateway나 Transit Gateway, Subnet(VPC Sharing), Route 53 Resolver Rule을 중복 생성하지 않고 중앙 네트워크 계정에서 공유해 비용과 IP 고갈을 동시에 절감합니다.
3. **AWS Certificate Manager (ACM) + DNS Validation**: CloudFront용 인증서는 반드시 **`us-east-1`** 리전에 발급해야 하며, DNS Validation CNAME 레코드를 Route 53에 두면 만료 전 **무인 자동 갱신**됩니다.
4. **Amazon Cognito User Pools vs Identity Pools**: 로그인/회원가입/MFA/JWT 발급(OIDC)은 **User Pools**, 로그인한 사용자에게 S3/DynamoDB 직접 접근용 임시 AWS STS 자격증명(IAM Role)을 발급하려면 **Identity Pools (Federated Identities)** 를 결합합니다.
5. **AWS KMS Multi-Region Keys (`mrk-...`)**: Active-Active 글로벌 애플리케이션이 서울 리전에서 암호화한 데이터를 도쿄 리전에서 복호화 지연이나 재암호화 없이 즉시 복호화하려면 동일한 Key ID를 공유하는 **Multi-Region Key**를 복제합니다.
---

## 12. AWS KMS 키 정책 vs IAM 정책 · Nitro Enclaves · Secrets Manager 자동 로테이션 Lab

### 12.1 KMS Key Policy의 결정적 함정 (Default Policy vs Custom Policy)

* **중요 시험 법칙**: 일반 AWS 리소스(EC2, Lambda, DynamoDB)는 IAM Identity Policy만 Allow해도 접근되지만, **AWS KMS CMK(Customer Managed Key)는 Key Policy가 모든 접근의 출발점**입니다.
* 만약 KMS Key Policy에 `Principal: { AWS: "arn:aws:iam::111122223333:root" }` 와 `Action: "kms:*"` (Enable IAM User Permissions) 문장이 **빠져 있다면**, 계정의 AdministratorAccess를 가진 IAM Role이라도 그 KMS 키를 사용할 수 없습니다!
* **AWS Nitro Enclaves**: 금융·의료 규제 환경에서 민감한 복호화 키(KMS 연동)나 AI 추론 모델을 **동일 EC2 내부의 네트워크/스토리지 없는 격리된 CPU/메모리 Enclave** 안에서만 처리하며, KMS 키 정책의 `kms:RecipientAttestation:ImageSha384` 조건으로 검증된 Enclave 이미지가 아니면 평문 키 반환 자체를 거부합니다.

### 12.2 실전 CloudFormation/CLI: Secrets Manager 30일 자동 로테이션 + KMS Cross-Account 복호화

```bash
# 1. RDS PostgreSQL 자격 증명을 Secrets Manager에 등록하고 30일마다 무중단 자동 로테이션 활성화
aws secretsmanager rotate-secret \
  --secret-id prod/orders/rds-postgres \
  --rotation-lambda-arn arn:aws:lambda:ap-northeast-2:111122223333:function:SecretsManagerRDSPostgreSQLRotationSingleUser \
  --rotation-rules AutomaticallyAfterDays=30

# 2. AWS WAFv2 Web ACL에 Managed Rule + Rate-based Rule(5분간 IP당 2,000건 초과 차단) 적용 확인
aws wafv2 get-web-acl \
  --name prod-edge-waf \
  --scope CLOUDFRONT \
  --id a1b2c3d4-5678-90ab-cdef-111122223333 \
  --region us-east-1
```

### 12.3 Domain 1 보안 아키텍처 실전 트러블슈팅 사례 4선

1. **EC2 인스턴스가 S3에 파일을 올릴 때 "Access Denied"가 나지만 같은 Role을 로컬에서 Assume하면 성공하는 경우**: EC2가 속한 VPC에 **S3 Gateway VPC Endpoint**가 연결되어 있고, 해당 Endpoint Policy가 특정 버킷(`company-logs-*`)만 허용하도록 제한되어 있을 가능성이 1순위입니다.
2. **CloudTrail은 켜져 있는데 누가 S3 객체 `secret.pdf`를 다운로드했는지 안 보이는 경우**: CloudTrail의 기본 Trail은 **Management Events(Control Plane)** 만 기록합니다. `GetObject`, `PutObject` 같은 **Data Events(Data Plane)** 를 별도로 활성화해야 합니다.
3. **IAM Role의 Permissions Boundary를 설정했는데 여전히 모든 S3 버킷 접근이 거부되는 경우**: Permissions Boundary는 권한 상한선일 뿐 권한을 부여하지 않으므로, Identity Policy와 Permissions Boundary **양쪽 모두**에 `s3:*` 허용이 있어야 합니다.
4. **S3 버킷에 Public Access Block을 껐는데도 인터넷에서 객체가 안 열리는 경우**: 상위 **AWS Account 레벨의 S3 Block Public Access**가 켜져 있으면 개별 버킷 설정과 무관하게 계정 전체 퍼블릭 차단이 강제됩니다.
---

## 13. 실전 AWS GuardDuty + Security Hub + AWS Config 자동 격리 파이프라인 Lab

```json
{
  "source": ["aws.guardduty"],
  "detail-type": ["GuardDuty Finding"],
  "detail": {
    "severity": [{"numeric": [">=", 7.0]}],
    "type": [{"prefix": "UnauthorizedAccess:IAMUser/"}]
  }
}
```

* **EventBridge → Systems Manager Automation 무인 대응 흐름**: High Severity(`>= 7.0`) 침해 경보가 발생하면 EventBridge가 SSM Automation 런북을 즉시 호출해 ① 유출된 IAM Access Key 비활성화(`UpdateAccessKey: Inactive`), ② 침해된 EC2 인스턴스의 Security Group을 인바운드/아웃바운드 전체 차단 격리 SG로 교체, ③ 포렌식 EBS 스냅샷 자동 생성 후 Security Hub 상태를 `NOTIFIED`로 갱신합니다.
