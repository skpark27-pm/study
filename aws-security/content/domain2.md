# Domain 4 & 6: IAM 정책 평가, SCP/RCP 및 거버넌스 (34%)

> **Domain 4 (Identity & Access Management, 20%) + Domain 6 (Security Foundations & Governance, 14%)**
> `SCS-C03` 전체 배점의 **1/3 이상(34%)**을 차지하는 최중요 영역입니다. 정책 평가 순서, **신규 RCP(Resource Control Policies)**, Cross-Account 위임, Confused Deputy 방어, 그리고 AWS Organizations 거버넌스 설계가 핵심입니다.

---

## 1. IAM 정책 평가 로직 (Policy Evaluation Logic)

AWS가 요청을 수신했을 때 최종 `Allow` 또는 `Deny`를 결정하는 엄격한 평가 파이프라인입니다.

1. **Explicit Deny (명시적 거부)**: 어느 정책(Identity, Resource, SCP, RCP, Boundary, Session)에든 `Deny`가 **단 하나라도 있으면 무조건 거부**됩니다.
2. **Organizations SCP (Service Control Policy)**: 멤버 계정의 IAM 주체(Principal)가 수행할 수 있는 최대 권한 경계. (Allow 없으면 거부)
3. **Organizations RCP (Resource Control Policy)**: 조직 내 지원 리소스(S3, KMS, STS, SQS, Secrets Manager)에 대한 최대 권한 경계. (Allow 없으면 거부)
4. **Resource-based Policy (리소스 기반 정책)**: S3 버킷 정책, KMS 키 정책, SQS 정책 등.
5. **IAM Permissions Boundary**: 특정 IAM User/Role에 설정된 최대 권한 상한.
6. **Session Policy**: `sts:AssumeRole` 호출 시 파라미터로 전달된 세션 제한 정책.
7. **Identity-based Policy (자격 증명 기반 정책)**: IAM User, Group, Role에 연결된 관리형/인라인 정책.

### 핵심 시험 포인트: Same-Account vs Cross-Account 평가
- **동일 계정(Same-Account) 내 접근**: Identity-based Policy **또는** Resource-based Policy 중 **한쪽에만 Allow가 있어도 허용**됩니다. *(예외: KMS Key Policy는 기본적으로 IAM 정책만으로 허용되지 않으며 Key Policy에서 `:root` 위임이 필요)*
- **교차 계정(Cross-Account) 접근**: 요청하는 쪽의 **Identity-based Policy**와 대상 리소스의 **Resource-based Policy** **양쪽 모두에 Explicit Allow**가 있어야 합니다. (단, `AssumeRole`로 대상 계정 Role을 수임한 경우는 수임 후 동일 계정 접근으로 간주)

---

## 2. `SCS-C03` 필수 구분: SCP vs RCP vs Permissions Boundary

| 구분 | SCP (Service Control Policy) | RCP (Resource Control Policy) | Permissions Boundary |
| :--- | :--- | :--- | :--- |
| **적용 계층** | AWS Organizations (OU / 계정) | AWS Organizations (OU / 계정) | 개별 IAM User 또는 IAM Role |
| **제어 대상** | 조직 내 **IAM 주체(Principal)**의 행위 | 조직 내 **리소스(Resource)**로의 접근 | 해당 IAM User/Role **1개**의 최대 권한 |
| **외부/익명 주체 차단** | **불가능** (조직 외부 계정의 요청에는 미적용) | **가능** (`aws:PrincipalOrgID`로 외부 접근 일괄 차단) | **불가능** (외부 주체와 무관) |
| **Management Account** | **적용되지 않음 (면제)** | **적용되지 않음 (면제)** | 적용 가능 (단, 실무상 비권장) |
| **지원 서비스** | 모든 AWS 서비스 및 액션 | S3, KMS, STS, SQS, Secrets Manager (점진 확대) | IAM User / Role |

### 실전 RCP JSON 예시: 조직 외부 주체의 S3/KMS 접근 원천 차단
리소스 소유자가 실수로 S3 버킷을 퍼블릭으로 열거나 외부 계정에 권한을 주더라도, RCP가 조직 레벨에서 **데이터 경계(Data Perimeter)**를 강제합니다.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "EnforceOrgIDOnResources",
      "Effect": "Deny",
      "Principal": "*",
      "Action": ["s3:*", "kms:*", "sqs:*", "secretsmanager:*"],
      "Resource": "*",
      "Condition": {
        "StringNotEqualsIfExists": {
          "aws:PrincipalOrgID": "o-1234567890"
        },
        "BoolIfExists": {
          "aws:PrincipalIsAWSService": "false"
        }
      }
    }
  ]
}
```
> 위 예시에서 `aws:PrincipalIsAWSService: false` 조건을 넣지 않으면 CloudFront, CloudTrail, Config 같은 AWS 서비스 주체가 S3/KMS에 접근할 때 함께 차단될 수 있으므로 **반드시 예외 처리**해야 합니다!

> **🎯 실전/시험 함정 — SCP만으로는 외부 공격자의 S3 접근을 막을 수 없다!**
> - "멤버 계정의 개발자가 S3 버킷 정책을 `Principal: *`로 잘못 설정해 외부 계정이 데이터를 읽는 것을 조직 차원에서 막으려면?"
> - 정답은 SCP가 아니라 **RCP(Resource Control Policy)**입니다. SCP는 멤버 계정 내부의 IAM User/Role이 API를 호출할 때만 평가되며, 외부 계정이 내 버킷을 직접 호출할 때는 평가되지 않습니다.

---

## 3. Confused Deputy (혼동된 대리인) 공격 방어

권한이 높은 AWS 서비스나 제3자 SaaS 파트너가 악의적인 사용자의 요청을 대리 실행하여, 피해자의 리소스에 무단 접근하는 취약점입니다.

- **AWS 서비스가 주체일 때**: 리소스 정책이나 Trust Policy에 **`aws:SourceArn`** 및 **`aws:SourceAccount`** 조건을 추가합니다.
- **제3자 SaaS(외부 AWS 계정)가 주체일 때**: Trust Policy에 제3자 벤더가 발급한 고유 **`sts:ExternalId`** 조건을 강제합니다.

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
          "sts:ExternalId": "vendor-unique-id-987654"
        }
      }
    }
  ]
}
```

---

## 4. 자격 증명 연합, ABAC 및 IAM Access Analyzer

### IAM Identity Center vs Amazon Cognito
- **AWS IAM Identity Center (구 AWS SSO)**: 기업 내부 직원/개발자가 Okta, Entra ID 등 사내 IdP(SAML 2.0 / OIDC)를 통해 멀티 AWS 계정에 로그인할 때 사용합니다. **Permission Sets**로 계정별 권한을 중앙 배포합니다.
- **Amazon Cognito**: B2C/B2B 웹·모바일 앱 최종 사용자 인증용입니다.
  - **User Pool**: 회원가입/로그인, MFA, JWT 토큰 발급 (Authentication).
  - **Identity Pool**: 인증된 사용자(또는 Google/Apple/User Pool 토큰)를 **임시 AWS STS 자격 증명**으로 교환하여 S3/DynamoDB 직접 접근 허용 (Authorization).

### ABAC (Attribute-Based Access Control) & Session Tags
`aws:PrincipalTag/Project`와 `aws:ResourceTag/Project`를 일치시키는 정책을 작성하면, 신규 프로젝트가 생길 때마다 IAM 정책을 수정하지 않고 태그만으로 동적 권한 제어가 가능합니다.

### IAM Access Analyzer (`SCS-C03` 핵심)
- **External Access Analyzer**: S3, KMS, IAM Role, Lambda, SQS 등이 조직/계정 외부에 의도치 않게 공유되었는지 수학적 논리 검증(Zelkova)으로 탐지합니다.
- **Unused Access Analyzer**: 조직 전체에서 장기 미사용 IAM Role, 미사용 Access Key, 미사용 권한을 탐지하여 최소 권한 달성을 지원합니다.
- **Policy Validation & Generation**: CloudTrail 로그를 분석해 실제 사용한 API만 추려낸 최소 권한 IAM 정책을 자동 생성합니다.

---

## 5. Domain 6: 멀티 계정 거버넌스 및 보안 기반 (14%)

| 서비스 / 기능 | 핵심 역할 및 시험 포인트 |
| :--- | :--- |
| **AWS Organizations** | 통합 결제, OU 계층 구조, **Delegated Administrator(위임 관리자)** 지정 (Security Hub, GuardDuty, Macie, Config 등은 Management 계정이 아닌 **Security Tooling 계정**에 위임하는 것이 AWS SRA 모범 사례) |
| **AWS Control Tower** | Landing Zone 자동 구축 및 Guardrail 관리: **Preventive(SCP/RCP)**, **Detective(Config Rules)**, **Proactive(CloudFormation Hooks)** |
| **AWS Config** | 리소스 구성 변경 이력 추적, **Conformance Packs**로 조직 전체 규정 준수 일괄 배포, SSM Automation 연동 자동 교정 |
| **AI Services Opt-Out Policy** | Organizations에서 Bedrock, Comprehend, Rekognition 등 AWS AI 서비스가 고객 입력 데이터를 서비스 개선 학습에 사용하지 않도록 조직 전체에 일괄 적용 |

```bash
# AWS Organizations에서 GuardDuty 위임 관리자(Security Tooling 계정) 지정
aws guardduty enable-organization-admin-account \
  --admin-account-id 111122223333
```

> **🎯 실전/시험 함정 — Management Account 예외 및 위임 관리자**
> - **Management Account(구 Master Account)**에는 SCP와 RCP가 **절대 적용되지 않습니다.** 따라서 Management Account에는 워크로드를 배포하지 않고, 보안 모니터링 서비스(GuardDuty, Security Hub, Inspector 등)는 반드시 **전용 Security 계정을 Delegated Administrator로 지정**하여 운영해야 합니다.
> - **Proactive Control(배포 전 차단)**을 구현하려면 AWS Config(배포 후 탐지)가 아니라 **AWS Control Tower Proactive Controls(CloudFormation Hooks)** 또는 CI/CD 파이프라인 내 `cfn-guard`를 사용해야 합니다.


---

## 5. 실전 AWS Security Specialty (SCS-C02) 네트워크·데이터·관리형 보안 심화

### 5.1 KMS Key Rotation vs Multi-Region Keys vs Custom Key Store
- **AWS Managed Keys (`aws/s3`)**: 1년 자동 회전, 정책 수정 불가, 크로스 계정 공유 불가.
- **Customer Managed Keys (CMK)**: 회전 주기(90~2,560일, 기본 365일) 설정 가능, **온디맨드 즉시 회전** 지원, Key Policy로 크로스 계정 및 조건(`kms:ViaService`, `kms:EncryptionContext`) 세밀 제어.
- **Imported Key Material**: 고객이 직접 생성한 키 물질 업로드(자동 회전 불가 — 수동 새 CMK 생성 후 Alias 전환 필요, 만료일 설정 가능).

### 5.2 VPC Flow Logs vs DNS Query Logs vs Route 53 Resolver DNS Firewall
- **C2 (Command & Control) 비콘 탐지**: VPC Flow Logs는 IP/포트만 기록하므로, 악성 도메인(`c2.evil-dga.com`) 질의를 탐지·차단하려면 **Route 53 Resolver Query Logging + DNS Firewall** + **GuardDuty** 조합이 필수입니다.


---

## 6. 실전 SCS-C02 데이터 보호 · TLS · KMS · Secrets 관리 심화

### 6.1 KMS Key Deletion (7~30일 대기) & Import Key Material 위험성
- **ScheduleKeyDeletion**: KMS CMK를 실수로 삭제할 때를 대비해 최소 **7일 ~ 최대 30일** 의 대기 기간(`PendingDeletion`)을 강제합니다. 대기 기간 중에는 즉시 복구(`CancelKeyDeletion`)가 가능하지만, 대기 기간이 끝나 키가 영구 삭제되면 **그 키로 암호화된 모든 S3/EBS/RDS 데이터는 영원히 복호화 불가**입니다!
- **Imported Key Material**: 고객이 직접 생성한 키 물질을 KMS에 업로드한 경우 AWS가 내구성 백업을 보장하지 않으므로, **원본 키 물질을 안전한 온프레미스 HSM에 별도 보관**해야 합니다. (또한 KMS 리전 장애나 삭제 시 재업로드 가능).

### 6.2 ACM (AWS Certificate Manager) vs IAM Server Certificate vs CloudHSM
- **ACM**: ALB/CloudFront/API Gateway용 TLS 인증서 무료 발급 및 **자동 갱신** (단, CloudFront용 인증서는 반드시 **`us-east-1`** 에서 발급!).
- **ACM Private CA**: 사내 mTLS, IoT, Kubernetes pod 간 사설 PKI 구축 (AWS RAM으로 전사 계정 공유).
- **CloudHSM**: 단일 테넌트(Single-Tenant) FIPS 140-3 Level 3 물리 HSM — **SSL Offloading, Oracle TDE, Windows CA 연동** 등 표준 PKCS#11/JCE/CNG 인터페이스가 직접 필요할 때 사용.
