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

---

## 7. IAM 정책 평가 로직 완전 해부 (Cross-Account · VPC Endpoint · 예외 규칙)

### 7.1 전체 정책 평가 파이프라인 (6중 교집합 + 명시적 거부)
AWS IAM이 요청의 허용 여부를 결정할 때는 아래 모든 경계를 통과해야 하며, **어느 단계에서든 Explicit Deny가 발견되면 즉시 `Deny`로 종료**됩니다.

```text
[요청 수신]
   │
   ▼
(1) Explicit Deny 존재 여부 확인 (Identity / Resource / SCP / RCP / VPC Endpoint / Boundary / Session)
   ├─ 있음 ──▶ [최종 DENY]
   ▼ 없음
(2) Organizations SCP 평가 (호출자가 멤버 계정 주체인 경우 Allow 필요)
(3) Organizations RCP 평가 (대상 리소스가 조직 내 지원 리소스인 경우 Allow 필요)
(4) VPC Endpoint Policy 평가 (VPC Endpoint를 경유한 요청인 경우 Allow 필요)
(5) IAM Permissions Boundary 평가 (주체에 Boundary가 연결된 경우 Allow 필요)
(6) Session Policy 평가 (sts:AssumeRole / GetFederationToken 시 전달된 경우 Allow 필요)
   │  ※ (2)~(6) 중 하나라도 연결되어 있는데 Allow가 없으면 Implicit Deny → [최종 DENY]
   ▼ 모두 통과
(7) Identity-based Policy & Resource-based Policy 최종 평가
   ├─ 동일 계정(Same-Account): Identity Allow  OR  Resource Allow ──▶ [최종 ALLOW]
   │    (단, KMS CMK는 Key Policy에 :root 위임이 없으면 Identity Allow 무효)
   └─ 교차 계정(Cross-Account): Identity Allow  AND Resource Allow ──▶ [최종 ALLOW]
```

### 7.2 교차 계정(Cross-Account) 평가의 2가지 유형 비교
시험에서 가장 많이 헷갈리는 부분은 **"직접 리소스 호출" vs "Role 수임(`sts:AssumeRole`)"**의 차이입니다.

| 방식 | 동작 흐름 | Identity Policy 평가 주체 | Resource Policy 필요 여부 |
| :--- | :--- | :--- | :--- |
| **리소스 기반 직접 접근**<br>(S3, SQS, SNS, KMS, Lambda) | 계정 A의 Role이 계정 B의 S3 버킷 직접 호출 | 계정 A Role의 Identity Policy (`Allow s3:GetObject`) | **필수** (계정 B 버킷 정책에서 계정 A Role 허용) |
| **IAM Role 수임 접근**<br>(`sts:AssumeRole`) | 계정 A의 Role이 계정 B의 Role을 수임해 STS 토큰 획득 후 S3 호출 | ① 계정 A Role: `sts:AssumeRole` 허용<br>② 계정 B Role: S3 접근 허용 | 계정 B S3 버킷 정책 불필요 (수임 후에는 **계정 B 내부 동일 계정 접근**이 됨!) |

> **예외 규칙**: **Service-Linked Role(서비스 연결 역할)**은 AWS 서비스가 고객 대신 관리 작업을 수행할 때 사용하며, Organizations **SCP 및 RCP의 영향을 받지 않습니다.** 또한 IAM User/Role이 아닌 **Account Root User**는 Identity Policy로 제한할 수 없지만, **SCP와 RCP(멤버 계정인 경우), Resource Policy의 Explicit Deny**로는 제어됩니다.

---

## 8. 실전 IAM 조건 키(Condition Keys) 및 ABAC JSON 심화

### 8.1 데이터 경계(Data Perimeter)와 네트워크·서비스 경로 조건 키
단순 IP 제한(`aws:SourceIp`)은 AWS 서비스(CloudTrail, Athena, Lambda 등)가 백엔드에서 고객 대신 요청을 보낼 때 실패합니다. 이를 구분하는 조건 키 조합이 `SCS-C03`의 핵심입니다.

| 조건 키 | 의미 및 용도 | 실전 활용 및 주의사항 |
| :--- | :--- | :--- |
| **`aws:PrincipalOrgID`** | 요청 주체가 속한 AWS Organizations ID (`o-xxxx`) | 조직 외부 계정의 접근 차단 (RCP 및 리소스 정책 핵심) |
| **`aws:ResourceOrgID`** | 접근 대상 리소스가 속한 AWS Organizations ID | 직원이 외부 계정의 S3 버킷으로 데이터 유출 방지 (SCP / VPC Endpoint Policy) |
| **`aws:SourceIp`** | 요청자의 공인 IP CIDR | 사내 VPN/프록시 IP 외 차단. **단, AWS 서비스 대리 호출 시 실패하므로 `aws:ViaAWSService` 예외 필수** |
| **`aws:ViaAWSService`** | AWS 서비스가 사용자를 대신해 요청을 전달했는지 여부 (`true`/`false`) | `aws:SourceIp` 차단 시 Athena·CloudFormation 등의 정상 위임 호출 허용 |
| **`aws:CalledVia`** | 요청을 전달한 AWS 서비스 체인 목록 (예: `["athena.amazonaws.com"]`) | 특정 서비스(Athena)를 경유한 S3 접근만 허용하고 직접 콘솔/CLI 다운로드 차단 |
| **`aws:RequestedRegion`** | API 요청이 향한 리전 | 서울(`ap-northeast-2`) 및 버지니아(`us-east-1`) 외 리소스 생성 차단 SCP. **단, 글로벌 서비스(`iam`, `sts`, `cloudfront`, `route53`) 예외 처리 필수!** |

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyNonCorporateIPUnlessViaAWSServiceOrVpcEndpoint",
      "Effect": "Deny",
      "Action": "*",
      "Resource": "*",
      "Condition": {
        "NotIpAddress": {
          "aws:SourceIp": ["203.0.113.0/24"]
        },
        "StringNotEquals": {
          "aws:SourceVpce": "vpce-0123456789abcdef0"
        },
        "Bool": {
          "aws:ViaAWSService": "false"
        }
      }
    },
    {
      "Sid": "AllowOnlyViaAthenaOrGlue",
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::corp-datalake-raw/*",
      "Condition": {
        "ForAnyValue:StringEquals": {
          "aws:CalledVia": ["athena.amazonaws.com", "glue.amazonaws.com"]
        }
      }
    }
  ]
}
```
> **중요 문법 포인트 (`*IfExists` vs 일반 연산자)**: 조건 키가 요청 컨텍스트에 존재하지 않을 때(예: 글로벌 요청이나 익명 요청), 일반 `StringNotEquals`는 `false`로 평가되어 Deny가 작동하지 않을 수 있습니다. 따라서 **차단(Deny) 정책에서는 `StringNotEqualsIfExists`**, **다중 값 컨텍스트 키(`aws:CalledVia`, `aws:TagKeys`)에는 `ForAllValues:` / `ForAnyValue:`** 접두사를 정확히 구분해야 합니다. *(단, `ForAllValues:`는 키가 빈 집합일 때 `true`가 되므로 Allow 문에서는 반드시 `Null` 체크를 병행해야 합니다!)*

### 8.2 ABAC(Attribute-Based Access Control) 완전한 JSON 워크스루
팀이 100개로 늘어나도 정책 1개로 모든 리소스를 격리하는 ABAC 패턴에서는 **"생성 시 태그 강제" + "태그 일치 접근" + "태그 임의 변경 차단"**의 3박자가 모두 갖춰져야 안전합니다.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowEC2ActionsMatchingPrincipalTag",
      "Effect": "Allow",
      "Action": ["ec2:StartInstances", "ec2:StopInstances", "ec2:TerminateInstances"],
      "Resource": "*",
      "Condition": {
        "StringEquals": {
          "aws:ResourceTag/Project": "${aws:PrincipalTag/Project}",
          "aws:ResourceTag/Env": "${aws:PrincipalTag/Env}"
        }
      }
    },
    {
      "Sid": "RequireMatchingTagOnRunInstances",
      "Effect": "Allow",
      "Action": "ec2:RunInstances",
      "Resource": "arn:aws:ec2:*:*:instance/*",
      "Condition": {
        "StringEquals": {
          "aws:RequestTag/Project": "${aws:PrincipalTag/Project}"
        },
        "ForAllValues:StringEquals": {
          "aws:TagKeys": ["Project", "Env", "Name"]
        }
      }
    },
    {
      "Sid": "DenyTagModificationByDevelopers",
      "Effect": "Deny",
      "Action": ["ec2:CreateTags", "ec2:DeleteTags"],
      "Resource": "*",
      "Condition": {
        "StringNotEquals": {
          "ec2:CreateAction": "RunInstances"
        }
      }
    }
  ]
}
```

---

## 9. IAM Access Analyzer 심화: Custom Policy Checks & 최소 권한 파이프라인

기존 External Access(외부 공유 탐지)와 Unused Access(미사용 역할·키 탐지)를 넘어, `SCS-C03`에서는 **CI/CD 배포 파이프라인에서 위험한 IAM 정책 변경을 사전 차단**하는 기능이 중요합니다.

| IAM Access Analyzer API / 기능 | 동작 시점 | 핵심 역할 및 시험 시나리오 |
| :--- | :---: | :--- |
| **`ValidatePolicy`** | 정적 검사 | IAM 문법 오류, 보안 경고(`OverlyPermissive`), 모범 사례 위반 검사 (100+ 체크 룰) |
| **`CheckAccessNotGranted`** | **CI/CD 배포 전** | 제안된 정책이 `s3:DeleteBucket`, `iam:PassRole` 등 **금지된 고위험 액션**을 허용하는지 검증해 비준수 시 빌드 실패 |
| **`CheckNoNewAccess`** | **CI/CD 배포 전** | 신규 버전의 정책이 기존 기준선(Reference Policy) 대비 **새로운 추가 권한을 부여하지 않는지** 수학적으로 비교 검증 |
| **`CheckNoPublicAccess`** | **CI/CD 배포 전** | S3 버킷 정책, KMS 키 정책 등 리소스 정책이 퍼블릭 접근을 허용하게 되는지 사전 차단 |
| **`StartPolicyGeneration`** | 사후 리팩토링 | 최대 **90일간의 CloudTrail 로그**를 분석해 실제로 호출한 API와 리소스만 담은 최소 권한 JSON 정책 자동 생성 |

```bash
# CI/CD 게이트: 신규 IAM 정책(new_policy.json)이 기존 정책(baseline.json)보다 권한을 확대하지 않는지 검증
aws accessanalyzer check-no-new-access \
  --new-policy-document file://new_policy.json \
  --existing-policy-document file://baseline.json \
  --policy-type IDENTITY_POLICY
# 출력 "result": "FAIL" 이면 신규 권한이 추가된 것이므로 파이프라인 중단!
```

---

## 10. STS 보안 패턴 & OIDC / SAML 2.0 자격 증명 연합 트러블슈팅

### 10.1 GitHub Actions OIDC (`AssumeRoleWithWebIdentity`) 및 Role Chaining 제약
1. **OIDC Trust Policy 모범 사례**: GitHub Actions, EKS IRSA, Google/Okta OIDC 연동 시 반드시 **`aud`(Audience)**와 **`sub`(Subject)** 조건을 구체화해야 합니다. 만약 `token.actions.githubusercontent.com:sub` 조건 없이 `StringEquals`로 `aud: sts.amazonaws.com`만 넣으면 **전 세계 모든 GitHub 저장소가 내 AWS Role을 수임**할 수 있는 치명적 취약점이 발생합니다!
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::111122223333:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com"
        },
        "StringLike": {
          "token.actions.githubusercontent.com:sub": "repo:my-org/prod-infra:ref:refs/heads/main"
        }
      }
    }
  ]
}
```
2. **Role Chaining 최대 세션 시간(1시간 하드 캡)**: Role A에서 Role B를 `sts:AssumeRole`로 연쇄 수임(Role Chaining)할 때는, Role B의 `MaxSessionDuration`이 12시간으로 설정되어 있더라도 **무조건 최대 1시간(3,600초)으로 강제 제한**됩니다. (장기 배치 작업이 1시간 뒤 `ExpiredToken`으로 실패하는 대표 원인!)

### 10.2 SAML 2.0 연합 인증 및 Session Tags 트러블슈팅 체크리스트
- **`InvalidIdentityToken` / `Signature validation failed`**: IdP(Okta/ADFS)의 SAML 메타데이터 인증서가 만료되었거나 교체되었는데 AWS IAM SAML Provider의 메타데이터 XML을 갱신하지 않았을 때 발생합니다.
- **SAML Assertion Attribute 매핑 오류**: `https://aws.amazon.com/SAML/Attributes/Role` 속성에 `<RoleARN>,<ProviderARN>` 쉼표 구분 형식이 정확히 포함되어야 하며, **ABAC용 Session Tag**를 전달하려면 `https://aws.amazon.com/SAML/Attributes/PrincipalTag:Project` 속성과 함께 Trust Policy에 **`sts:TagSession`** 액션이 반드시 허용되어 있어야 합니다.
- **`sts:SourceIdentity` 감사 추적**: 연합 사용자가 Role을 수임할 때 IdP 원본 사용자 ID를 `sts:SourceIdentity`에 기록해 두면, 이후 여러 계정을 건너뛰어 Role Chaining을 하더라도 **모든 CloudTrail 로그에 최초 실제 사용자 ID가 영구 보존**됩니다.

> **🎯 실전/시험 함정 — IAM & 연합 인증 고난도 오답 패턴**
> 1. **KMS 키 정책에서 `:root` 제거의 비극**: AdministratorAccess를 가진 IAM Admin이라도 KMS Key Policy에 `arn:aws:iam::<account>:root` 위임 문장이 없으면 해당 키를 관리·사용할 수 없습니다. (단, 키가 완전히 잠겼을 때 Root User가 아닌 AWS Support로도 일부 복구 제한 발생)
> 2. **OIDC Trust Policy에서 `sub` 누락**: `sts:AssumeRoleWithWebIdentity` 설정 시 `aud`만 검증하고 `sub`(저장소/브랜치/네임스페이스) 조건을 빠뜨리면 동일 OIDC 제공자를 쓰는 타인 계정이 Role을 수임할 수 있습니다.
> 3. **Role Chaining 1시간 제한**: `MaxSessionDuration=43200`(12시간)을 설정해도 Role → Role 연쇄 수임 시 `DurationSeconds > 3600`을 요청하면 `ValidationError`가 발생합니다.
> 4. **IAM User Access Key vs IAM Roles Anywhere**: 온프레미스 서버나 레거시 장비가 장기 AWS Access Key 없이 인증해야 할 때, 사설 PKI(ACM Private CA 등)의 **X.509 인증서를 STS 임시 자격 증명으로 교환**해 주는 서비스는 **`IAM Roles Anywhere`**입니다.



---

## 11. RCP (Resource Control Policy) vs SCP 실전 JSON Lab & 조직 경계(Data Perimeter) 패턴

`SCS-C03` 개편의 가장 중요한 변화 중 하나는 AWS Organizations의 **RCP(Resource Control Policy)** 전면 도입입니다. SCP가 조직 내 **주체(Principal)** 의 최대 권한 상한선을 정한다면, RCP는 조직 내 **리소스(Resource)** 에 대해 외부(또는 내부)에서 접근할 수 있는 최대 권한 상한선을 강제합니다.

### 11.1 Data Perimeter(데이터 경계) 3대 축: SCP · RCP · VPC Endpoint Policy

조직의 민감 데이터가 "신뢰할 수 있는 신원(Trusted Identities)이, 신뢰할 수 있는 네트워크(Trusted Networks)에서, 신뢰할 수 있는 리소스(Trusted Resources)에만 접근"하도록 강제하는 아키텍처입니다.

```json
// [예제 1] RCP: 조직 외부의 모든 AWS 계정이 조직 내 S3/SQS/KMS/Secrets Manager 리소스에 접근하는 것을 원천 차단
// (단, AWS 서비스 프린시펄 및 조직 내 계정은 예외 허용)
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "EnforceOrgBoundaryOnResources",
      "Effect": "Deny",
      "Principal": "*",
      "Action": [
        "s3:*",
        "sqs:*",
        "kms:*",
        "secretsmanager:*",
        "sts:*"
      ],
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

* **왜 `aws:PrincipalIsAWSService: "false"` 조건이 필수인가?**:
  * 이 조건을 빼면 CloudTrail, AWS Config, CloudFront, Athena 같은 **AWS 관리형 서비스(Service Principal)** 가 S3 버킷에 로그를 쓰거나 KMS 키를 호출할 때 `aws:PrincipalOrgID`가 없기 때문에 함께 차단되어 장애가 발생합니다!
* **RCP Confused Deputy 방어 패턴**:
  * AWS 서비스가 우리 계정의 S3 버킷에 접근할 때는 `aws:PrincipalIsAWSService = true`이므로 위 첫 번째 문을 통과합니다. 이때 악의적 제3자가 AWS 서비스를 이용해 우리 버킷을 찌르는 Confused Deputy 공격을 막으려면, 두 번째 Statement에서 **`aws:PrincipalIsAWSService = true`이면서 `aws:SourceOrgID != o-1234567890` (IfExists)** 인 요청을 추가로 `Deny` 해야 합니다! (단, `aws:SourceAccount`와 `aws:SourceArn`을 제공하지 않는 일부 서비스 호환성을 위해 `...IfExists` 연산자를 사용합니다.)

---

## 12. IAM Identity Center · Customer Managed Policy · Amazon Cognito 심화 Lab

### 12.1 AWS IAM Identity Center (구 AWS SSO) 멀티 계정 접근 설계

* **Permission Set 정책 4종 조합**:
  1. AWS Managed Policies (예: `ReadOnlyAccess`)
  2. **Customer Managed Policies** (각 타겟 멤버 계정에 동일한 이름으로 사전 생성해 둔 IAM 정책을 Permission Set이 참조 — 계정마다 서로 다른 버킷/환경 리소스를 동적으로 통제할 때 필수)
  3. Inline Policy (Permission Set 내부에 직접 JSON 정의)
  4. **Permissions Boundary** (Permission Set에도 Permissions Boundary를 부착해 개발자가 권한을 과도하게 위임하지 못하도록 제한 가능)
* **ABAC (Attributes for Access Control) 연동**: 외부 IdP(Okta, Entra ID)에서 SAML Assertion 또는 SCIM으로 넘어온 사용자 속성(`department`, `costCenter`)을 Identity Center의 **Access Control Attributes**로 매핑하면, 단일 Permission Set만으로도 계정 내 수백 개 프로젝트 리소스를 태그 기반으로 동적 격리할 수 있습니다.

### 12.2 Amazon Cognito User Pool vs Identity Pool 보안 흐름 비교

| 구분 | Cognito User Pool | Cognito Identity Pool (Federated Identities) |
| :--- | :--- | :--- |
| **핵심 역할** | **인증(Authentication, IdP)**: 회원가입, 로그인, MFA, 비밀번호 정책, OIDC/SAML 연동 | **인가(Authorization → AWS 자격 증명 교환)**: OIDC/JWT 토큰을 받아 **임시 AWS STS 자격 증명** 발급 |
| **발급 토큰** | ID Token, Access Token, Refresh Token (JWT) | AWS `AccessKeyId`, `SecretAccessKey`, `SessionToken` |
| **핵심 보안 설정** | Advanced Security (위험 기반 적응형 인증, 유출 자격 증명 차단), Custom Auth Lambda Triggers | **Authenticated Role** vs **Unauthenticated(Guest) Role** 분리, `cognito-identity.amazonaws.com:amr` 및 `sub` 조건 키로 DynamoDB/S3 행·객체 단위 격리 |
| **시험 함정** | User Pool만으로는 S3/DynamoDB에 직접 AWS SDK 호출을 할 수 없음 (반드시 Identity Pool 또는 API Gateway Authorizer 필요) | **Basic (Classic) Flow** 대신 **Enhanced (Simplified) Flow**를 사용해야 Identity Pool의 기본 Session Policy가 적용되어 권한 남용을 방지함 |

---

## 13. Cross-Account Role Chaining · `sts:SourceIdentity` 감사 추적 & 서비스 조건 키

### 13.1 Role Chaining (역할 체이닝)의 1시간 세션 제한 함정

* **상황**: 사용자가 Role A를 Assume한 뒤, Role A의 자격 증명으로 다시 Role B를 Assume하는 것을 **Role Chaining**이라고 합니다.
* **시험 단골 함정**: Role B의 `MaxSessionDuration`을 12시간으로 설정했더라도, **Role Chaining으로 발급된 STS 세션의 최대 유효 시간은 무조건 1시간(3600초)으로 하드 코딩 제한**됩니다! `DurationSeconds`를 3600초보다 크게 요청하면 `ValidationError`로 실패합니다.

### 13.2 `sts:SourceIdentity`로 다단계 위임 후 원래 사용자 추적

```json
// Role B의 Trust Policy: Role A가 Role B를 호출할 때 반드시 원래 SourceIdentity를 유지하도록 강제
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::111122223333:role/RoleA" },
      "Action": ["sts:AssumeRole", "sts:SetSourceIdentity"],
      "Condition": {
        "StringLike": {
          "sts:SourceIdentity": "alice@corp.example"
        }
      }
    }
  ]
}
```

* **핵심 가치**: 일반 Session Name은 호출자가 임의로 바꿀 수 있지만, **`SourceIdentity`는 최초 자격 증명 발급 시 한 번 설정되면 이후 Role Chaining을 몇 번 거치든 변경·삭제가 불가능**하여 CloudTrail에 최초 행위자가 영구 기록됩니다.

---

## 14. Domain 2 IAM/IdP/거버넌스 실전 트랩 및 권한 평가 디버깅 8선

1. **Same-Account vs Cross-Account 평가 결정적 차이**: 같은 계정 내에서는 Identity Policy **또는** Resource Policy 중 한쪽만 `Allow`해도 접근됩니다(Explicit Deny가 없는 한). 반면 **Cross-Account** 접근은 호출자 계정의 Identity Policy **AND** 리소스 계정의 Resource Policy **양쪽 모두**에서 `Allow`가 필요합니다(단, S3 ACL이나 KMS Grant 예외 제외).
2. **Permissions Boundary는 단독으로 권한을 부여하지 않음**: Permissions Boundary에 `s3:*`가 있어도, 해당 사용자/역할의 Identity Policy에 `s3:GetObject`가 없으면 접근은 **Implicit Deny**로 거부됩니다. 교집합(`Identity ∩ Boundary`) 원칙을 기억하세요.
3. **`NotAction` + `Allow`의 치명적 함정**: `"Effect": "Allow", "NotAction": "iam:*"` 정책은 IAM을 제외한 **모든 AWS 서비스(EC2, S3, KMS, STS 등)에 대한 관리자 권한**을 부여해 버립니다. `NotAction`은 반드시 **`Effect: Deny`** 와 함께 MFA 강제(`"BoolIfExists": {"aws:MultiFactorAuthPresent": "false"}`) 같은 예외 차단 용도로만 써야 합니다.
4. **KMS 키 정책에 `:root` 위임이 없을 때의 결과**: KMS Key Policy에 `"Principal": {"AWS": "arn:aws:iam::111122223333:root"}` 구문이 빠져 있으면, **계정의 IAM AdministratorAccess 사용자조차 해당 KMS 키에 접근할 수 없습니다** (다른 서비스 Resource Policy와 달리 KMS는 명시적 `:root` 위임 없이는 IAM Policy가 전혀 작동하지 않음).
5. **AWS Organizations 관리 계정(Management Account)은 SCP/RCP 면제**: 조직의 루트(Management Account) 내부의 IAM 주체와 리소스에는 SCP와 RCP가 **적용되지 않습니다**. 따라서 프로덕션 워크로드는 절대 Management Account에 두지 말고 멤버 계정으로 분리해야 합니다.
6. **VPC Endpoint Policy만 허용하고 S3 Bucket Policy는 차단일 때**: VPC Endpoint Policy는 리소스 접근의 최대 허용치를 좁히는 **필터**일 뿐, 단독으로 S3 버킷 접근을 허용하지 않습니다. 최종 접근에는 `Identity Policy ∩ VPC Endpoint Policy ∩ S3 Bucket Policy` 모두의 허용(동일 계정 시 Identity 또는 Bucket 중 하나 + VPCE)이 필요합니다.
7. **`aws:ViaAWSService` vs `aws:CalledVia`**:
   * `aws:ViaAWSService` (`true`/`false`): CloudFormation, Athena 같은 AWS 서비스가 사용자 대신 API를 호출하는지 여부.
   * `aws:CalledVia` (`cloudformation.amazonaws.com`, `athena.amazonaws.com` 등): **어느 AWS 서비스 체인**을 거쳐 호출되었는지 정확히 지정할 때 사용합니다 (`aws:SourceIp` 제한 정책과 충돌하지 않도록 예외 처리할 때 필수!).
8. **IAM Access Analyzer `CheckNoNewAccess` (CI/CD 통합)**: 개발자가 PR(Pull Request)로 IAM 정책을 수정할 때 기존 기준 정책 대비 **새로운 권한이 추가되지 않았는지(Privilege Escalation 방지)** 수학적(SMT Solver)으로 자동 검증하려면 IAM Access Analyzer의 **`CheckNoNewAccess` API**를 CI/CD 파이프라인에 통합합니다.


---

## 15. IAM 권한 경계 · STS 세션 정책 · Organizations SCP/RCP 교차 평가 진리표 Lab

실제 트러블슈팅 문제에서는 **"5가지 정책이 동시에 걸려 있을 때 이 API 호출이 최종 Allow 되는가, 아니면 어느 계층에서 Deny 되는가?"** 를 10초 안에 판정해야 합니다.

### 15.1 동일 계정(Same-Account) vs 타 계정(Cross-Account) 교차 평가 진리표

| 평가 계층 | 동일 계정 내 요청 (Principal & Resource 같은 계정) | 타 계정 간 요청 (Cross-Account: Account A → Account B) |
| :--- | :--- | :--- |
| **1. Explicit Deny (어디든 1곳 이상)** | 즉시 **DENY** | 즉시 **DENY** |
| **2. Account A의 SCP (호출자 조직)** | 반드시 **Allow** 필요 | 반드시 **Allow** 필요 |
| **3. Account B의 RCP (리소스 조직)** | 반드시 **Allow** 필요 (자체 계정 내 리소스에도 적용!) | 반드시 **Allow** 필요 |
| **4. VPC Endpoint Policy (VPCE 경유 시)** | 반드시 **Allow** 필요 | 반드시 **Allow** 필요 |
| **5. Identity Policy vs Resource Policy** | **둘 중 하나(OR)** 만 Allow면 통과 (단, KMS/IAM 등 특수 리소스 제외) | **양쪽 모두(AND)** Allow 필수 (Account A Identity Policy **AND** Account B Resource Policy) |
| **6. Permissions Boundary (부착 시)** | 반드시 **Allow** 필요 | 반드시 **Allow** 필요 (Account A Principal에 부착된 경우) |
| **7. STS Session Policy (AssumeRole 시 전달된 경우)** | 반드시 **Allow** 필요 | 반드시 **Allow** 필요 |

### 15.2 STS Session Policy 실전 디버깅 함정

* **상황**: `DataAnalystRole`의 Identity Policy는 `s3:*`를 허용하고, 애플리케이션이 `sts:AssumeRole` 호출 시 파라미터 `--policy`로 `{"Action": ["s3:GetObject"], "Resource": "arn:aws:s3:::public-data/*"}` Session Policy를 전달했습니다.
* **결과**: Role 자체에 `s3:PutObject`와 `s3:*` 권한이 있더라도, STS 임시 자격 증명의 최종 유효 권한은 **`Identity Policy ∩ Session Policy`** 의 교집합이므로 **`public-data/*` 버킷에 대한 `s3:GetObject`만 허용**되고 쓰기나 타 버킷 조회는 모두 `Implicit Deny` 됩니다. (Session Policy는 권한을 추가하지 못하며 오직 축소만 가능!)
