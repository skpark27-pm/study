# Domain 5: 데이터 보호 · KMS · 시크릿 · PKI (18%)

> **Domain 5 (Data Protection, 18%)**
> AWS KMS의 키 정책·권한 위임·봉투 암호화 메커니즘, **Multi-Region Keys(MRK) & External Key Store(XKS)**, S3 불변성(Object Lock) 및 Bucket Keys, Secrets Manager vs Parameter Store, 그리고 ACM Private CA 설계가 핵심입니다.

---

## 1. AWS KMS 아키텍처, 키 유형 및 정책 위임

| KMS 키 유형 | 소유 및 관리 | 키 정책 수정 | 자동 로테이션 | 주요 특징 및 비용 |
| :--- | :--- | :---: | :---: | :--- |
| **AWS Owned Key** | AWS가 완전 소유·관리 | 불가 | AWS 내부 관리 | **무료**, CloudTrail에 키 사용 기록 미노출 (S3 SSE-S3 등) |
| **AWS Managed Key** (`aws/s3` 등) | 계정 내 생성되나 AWS가 관리 | 불가 | **매년 자동** (고정) | **키 월정액 무료**(API 호출만 과금), **타 계정 공유 불가** |
| **Customer Managed Key (CMK)** | 사용자가 생성·소유·통제 | **가능** | **선택 가능** (90~2,560일 또는 온디맨드) | **$1/월 + API 호출 과금**, 교차 계정 공유, 즉시 비활성화/삭제 대기(7~30일) 가능 |

### KMS Key Policy의 황금 규칙 (`:root` 위임)
일반 AWS 리소스(S3 등)와 달리 **KMS CMK는 Key Policy가 없으면 IAM 정책만으로 절대 접근할 수 없습니다.** Key Policy에 아래의 루트 위임 구문이 포함되어 있어야만 해당 계정의 IAM Policy가 비로소 효력을 발휘합니다.

```json
{
  "Sid": "Enable IAM User Permissions",
  "Effect": "Allow",
  "Principal": { "AWS": "arn:aws:iam::111122223333:root" },
  "Action": "kms:*",
  "Resource": "*"
}
```

### KMS Grants vs Key Policy & Envelope Encryption
- **KMS Grants**: Key Policy를 직접 수정하지 않고도, AWS 서비스(EC2 Auto Scaling, EBS, RDS 등)나 애플리케이션에 **임시적·조건부 키 사용 권한**을 프로그래밍 방식으로 동적 위임할 때 사용합니다. `Constraints`(`EncryptionContextEquals` 등)와 `RetiringPrincipal`을 지정할 수 있습니다.
- **Envelope Encryption (봉투 암호화)**: KMS는 API당 최대 **4KB** 데이터만 직접 암호화할 수 있습니다. 대용량 파일은 `kms:GenerateDataKey`를 호출해 **Plaintext DEK**와 **Encrypted DEK**를 받은 뒤, 로컬 메모리에서 Plaintext DEK로 데이터를 암호화하고 Plaintext DEK는 즉시 메모리에서 폐기한 후 암호문과 Encrypted DEK를 함께 저장합니다.

### Multi-Region Keys (MRK) & Custom Key Stores (CloudHSM / XKS)
- **Multi-Region Keys (`mrk-*`)**: 서로 다른 리전 간에 **동일한 Key ID와 Key Material**을 복제·공유합니다. 리전 A에서 암호화한 데이터를 리전 B에서 네트워크 왕복이나 재암호화 없이 **로컬 복호화**할 수 있어 DynamoDB Global Tables, S3 CRR의 재해 복구(DR)에 필수입니다.
- **AWS CloudHSM Custom Key Store**: FIPS 140-3 Level 3 인증을 받은 전용 단일 테넌트 HSM 클러스터에 키 물질을 보관합니다.
- **External Key Store (XKS)**: 규제 요건상 키 물질이 **AWS 클라우드 인프라 외부(온프레미스 또는 제3자 HSM)**를 절대 떠나지 않아야 할 때 XKS Proxy를 통해 연결합니다.

> **🎯 실전/시험 함정 — AWS Managed Key로 암호화된 EBS/RDS 스냅샷 공유**
> - **AWS Managed Key(`aws/ebs`, `aws/rds`)로 암호화된 스냅샷은 타 계정에 절대 공유할 수 없습니다.** 반드시 **Customer Managed Key(CMK)**로 재암호화한 뒤, 대상 계정에 CMK 사용 권한(Key Policy)을 부여해야 공유 가능합니다.
> - **KMS 키 삭제**: `ScheduleKeyDeletion`은 최소 **7일~최대 30일**의 대기 기간을 가지며 즉시 삭제가 불가능합니다. 키가 삭제되면 해당 키로 암호화된 모든 데이터는 **영구 복구 불가** 상태가 됩니다. (긴급 차단 시에는 삭제 대신 `DisableKey` 사용)

---

## 2. Amazon S3 데이터 보호 및 불변성(Immutability)

| S3 암호화 방식 | 키 관리 주체 | 특징 및 `SCS-C03` 출제 포인트 |
| :--- | :--- | :--- |
| **SSE-S3** (`AES256`) | AWS (Owned Key) | 2023년부터 모든 신규 객체에 **기본 활성화**, 추가 비용 없음, 키 정책/감사 불가 |
| **SSE-KMS** (`aws:kms`) | AWS KMS (CMK) | CloudTrail에 복호화 감사 추적 기록, `kms:Decrypt` 권한 별도 필요 |
| **DSSE-KMS** | AWS KMS (2중 암호화) | 서로 다른 두 개의 독립적인 암호화 계층 적용 (고강도 규제 준수용) |
| **SSE-C** | 고객 (요청 시 키 전송) | 고객이 매 요청마다 HTTPS 헤더로 키 전달, **콘솔 다운로드 불가** |

### S3 Bucket Keys & S3 Object Lock (WORM)
- **S3 Bucket Keys**: 수백만 개 객체에 SSE-KMS를 적용할 때 KMS API 호출 비용과 스로틀링(`ThrottlingException`)을 최대 **99% 절감**하기 위해 버킷 수준의 단기 데이터 키를 캐싱합니다. *(단, CloudTrail의 객체별 KMS 이벤트 로깅 빈도가 줄어듦)*
- **S3 Object Lock (WORM: Write-Once-Read-Many)**: 반드시 **S3 Versioning이 활성화**되어야 사용할 수 있습니다.
  - **Governance Mode**: `s3:BypassGovernanceRetention` 권한을 가진 관리자만 보존 기간 단축 또는 삭제 가능 (테스트/유연한 거버넌스용).
  - **Compliance Mode**: 보존 기간이 만료되기 전까지 **AWS 루트 계정을 포함한 그 누구도** 객체를 삭제하거나 보존 기간을 단축할 수 없음 (SEC 17a-4 등 금융 규제).
  - **Legal Hold**: 보존 기간과 무관하게 소송/감사 종료 시까지 삭제를 무기한 차단(`s3:PutObjectLegalHold`).

> **🎯 실전/시험 함정 — S3 Presigned URL & Block Public Access**
> - **S3 Presigned URL**은 생성 시점의 권한을 박제하는 것이 아니라, **URL을 사용하는 시점에 서명자(IAM Role/User)가 여전히 해당 객체에 대한 권한을 가지고 있어야** 작동합니다. (예: EC2 Instance Profile Role로 생성한 Presigned URL은 해당 STS 임시 자격 증명이 만료되면 URL 만료 시간이 남아있어도 실패!)
> - 계정 수준 **S3 Block Public Access**를 활성화하면 개별 버킷 정책에서 퍼블릭 허용을 시도해도 원천 차단됩니다.

---

## 3. 시크릿 관리 및 PKI (Secrets Manager · SSM · ACM)

| 비교 항목 | AWS Secrets Manager | SSM Parameter Store |
| :--- | :--- | :--- |
| **자동 로테이션** | **내장 (Lambda 기반 RDS, Redshift, DocumentDB 네이티브 지원)** | **미내장** (EventBridge + Lambda 직접 구현 필요) |
| **Cross-Account / Region** | 네이티브 **Multi-Region Replication** 지원 | 리전 복제 미지원 |
| **최대 크기 / 비용** | 64KB · **시크릿당 $0.40/월** + API 과금 | Standard(4KB, **무료**) / Advanced(8KB, 유료) |
| **암호화** | 항상 KMS 암호화 | String(평문) 또는 **SecureString(KMS)** 선택 |

### AWS Certificate Manager (ACM) vs ACM Private CA
- **ACM (Public Certificates)**: ELB, CloudFront, API Gateway용 퍼블릭 TLS 인증서를 **무료 발급 및 자동 갱신**합니다. *(단, CloudFront용 인증서는 반드시 **`us-east-1` 리전**에서 발급해야 함)*
- **ACM Private CA**: 사내 전용 사설 루트/하위 CA를 구축하여 온프레미스 서버, IoT, 마이크로서비스 간 **mTLS(상호 TLS)**용 사설 인증서를 발급합니다. *(주의: Private CA는 CA당 월 $400 수준의 높은 비용이 발생하므로, 소규모 테스트/비상용 환경이 아닌 엔터프라이즈 PKI에 사용)*

```bash
# S3 버킷에 Compliance 모드로 기본 Object Lock(365일) 설정
aws s3api put-object-lock-configuration \
  --bucket my-immutable-audit-logs \
  --object-lock-configuration \
  '{"ObjectLockEnabled":"Enabled","Rule":{"DefaultRetention":{"Mode":"COMPLIANCE","Days":365}}}'
```

> **🎯 실전/시험 함정 — ACM 인증서 내보내기(Export) 제한**
> - ACM에서 발급한 **퍼블릭 인증서의 개인 키(Private Key)는 EC2 내부 웹 서버(Nginx/Apache)에 설치하기 위해 내보낼 수 없습니다.** EC2에 직접 TLS를 적용하려면 ALB/CloudFront에서 TLS를 종료하거나, **ACM Private CA**를 통해 내보내기 가능한 사설 인증서를 발급해야 합니다.


---

## 5. 실전 AWS Security Specialty (SCS-C02) 거버넌스 & 컴플라이언스 심화 매트릭스

| 컴플라이언스 / 감사 요구사항 | 최적 AWS 서비스 조합 | 시험 핵심 포인트 |
| :--- | :--- | :--- |
| **전사 계정의 SOC 2 / PCI-DSS 감사 증적 자동 수집** | **AWS Audit Manager** + CloudTrail + Config | 수동 스크린샷 대신 자동 증적 패키지 생성 |
| **AWS 자체의 제3자 보안 인증서(SOC 2, ISO 27001, BAA) 열람** | **AWS Artifact** | BAA(HIPAA) 온라인 계약 체결 포함 |
| **조직 내 모든 S3 버킷의 주민번호/카드번호 유출 자동 탐지** | **Amazon Macie (Delegated Admin)** | 1-click 전사 활성화 + Sensitive Data Discovery Job |
| **다중 계정의 GuardDuty/Inspector/Macie 경보 단일 대시보드 통합** | **AWS Security Hub** | ASFF 표준 포맷 정규화 + EventBridge 자동 복구 연동 |

---

## 6. AWS KMS 암호화 내부 메커니즘, 키 수명주기 및 하이브리드 키 관리

### 6.1 봉투 암호화(Envelope Encryption) API 및 `EncryptionContext` 무결성
KMS의 `Encrypt`/`Decrypt`는 4KB 이하만 직접 처리하므로, 대용량 데이터는 **Data Key(DEK)** 기반 봉투 암호화를 수행합니다.

| KMS API | 반환값 및 내부 동작 | 주요 사용 시나리오 |
| :--- | :--- | :--- |
| **`GenerateDataKey`** | `Plaintext`(평문 DEK) + `CiphertextBlob`(암호화된 DEK) 동시 반환 | 애플리케이션이 즉시 평문 DEK로 로컬 암호화 후 메모리에서 평문 DEK 폐기 |
| **`GenerateDataKeyWithoutPlaintext`** | `CiphertextBlob`만 반환 (평문 DEK 미반환) | 지금은 암호화하지 않고 향후 복호화할 암호화 DEK만 생성해 저장할 때 |
| **`ReEncrypt`** | 기존 KMS 키(Source)로 복호화한 뒤 **신규 KMS 키(Destination)로 KMS 내부에서 재암호화** | 평문 노출 없이 키 교체, 리전/계정 이관 시 암호문 재래핑(Re-wrapping) |

- **Encryption Context (AAD: Additional Authenticated Data)**: 암호화 시 `{"TenantId": "cust-101", "Env": "Prod"}` 같은 키-값 쌍을 함께 전달하면, KMS는 이 컨텍스트를 암호학적으로 바인딩합니다. **복호화 시 완전히 동일한 Key-Value를 제공하지 않으면 복호화가 실패(`InvalidCiphertextException`)**하므로, 서로 다른 고객의 암호문을 바꿔치기하는 공격을 막고 CloudTrail 감사 로그에 용도를 기록합니다.

### 6.2 Cross-Account KMS 키 공유, MRK 복제 및 Custom Key Store 비교
1. **Cross-Account KMS 사용의 3가지 필수 조건**: 계정 A의 CMK를 계정 B의 IAM Role이 사용하려면 ① **계정 A의 Key Policy**에서 계정 B(`arn:aws:iam::222233334444:root` 또는 특정 Role)를 허용하고, ② **계정 B의 IAM Policy**에서 해당 키 ARN에 대한 `kms:Decrypt` 등을 허용해야 하며, ③ EBS/RDS 같은 AWS 서비스가 대리 복호화해야 한다면 **`kms:CreateGrant`(단 `kms:GrantIsForAWSResource: true` 조건 권장)**가 허용되어야 합니다.
2. **Multi-Region Keys (`mrk-*`) 승격 및 회전**: Primary 키에서 자동 키 회전을 수행하면 모든 Replica 키로 새로운 키 물질 버전이 자동 동기화됩니다. Primary 리전이 장애로 중단되면 **`UpdatePrimaryRegion`** API로 타 리전의 Replica 키를 새 Primary로 승격(Promote)할 수 있습니다.
3. **Imported Key Material (`EXTERNAL` Origin) vs CloudHSM vs XKS**:

| 비교 항목 | KMS Native (`AWS_KMS`) | Imported Key Material (`EXTERNAL`) | CloudHSM Custom Key Store | External Key Store (`XKS`) |
| :--- | :---: | :---: | :---: | :---: |
| **키 물질 보관 위치** | AWS KMS HSM (다중 AZ) | AWS KMS (고객이 업로드) | 고객 전용 **CloudHSM 클러스터** | **AWS 외부(온프레미스/제3자 HSM)** |
| **자동 키 회전** | **지원** (90~2,560일) | **미지원** (수동 새 키 생성/Alias 교체) | **미지원** (수동 Alias 교체) | **미지원** (외부 HSM에서 관리) |
| **내구성 / 가용성 책임** | AWS 완전 보장 | 고객 원본 키 백업 필수 (만료일 설정 가능) | 고객이 클러스터 최소 2대(다중 AZ) 유지 | 고객 온프레미스 HSM 및 XKS Proxy 가용성 의존 |
| **적합한 규제 요건** | 일반 엔터프라이즈 표준 | BYOK(Bring Your Own Key) 만료 통제 | FIPS 140-3 Level 3 단일 테넌트 HSM | 키 물질의 클라우드 저장 절대 금지(데이터 주권) |

---

## 7. Amazon S3 심층 보안: 암호화 헤더 · Object Ownership · Block Public Access

### 7.1 S3 서버 측 암호화 강제(Bucket Policy) 및 Object Ownership
규제 환경에서는 암호화되지 않은 객체나 허가되지 않은 방식의 업로드를 버킷 정책으로 원천 차단해야 합니다. 단, 2023년 이후 S3는 기본적으로 모든 객체에 SSE-S3를 적용하므로 **"특정 KMS CMK 사용"을 강제**하려면 아래와 같이 `s3:x-amz-server-side-encryption`과 `s3:x-amz-server-side-encryption-aws-kms-key-id` 조건을 함께 검사해야 합니다.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyUnencryptedOrWrongKMSKeyUploads",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:PutObject",
      "Resource": "arn:aws:s3:::corp-regulated-data/*",
      "Condition": {
        "StringNotEquals": {
          "s3:x-amz-server-side-encryption": "aws:kms",
          "s3:x-amz-server-side-encryption-aws-kms-key-id": "arn:aws:kms:ap-northeast-2:111122223333:key/1234abcd-12ab-34cd-56ef-1234567890ab"
        }
      }
    },
    {
      "Sid": "EnforceTLSOnly",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": [
        "arn:aws:s3:::corp-regulated-data",
        "arn:aws:s3:::corp-regulated-data/*"
      ],
      "Condition": {
        "Bool": { "aws:SecureTransport": "false" }
      }
    }
  ]
}
```

- **S3 Object Ownership (`BucketOwnerEnforced`)**: 과거 타 계정이 버킷에 객체를 업로드하면 업로더 계정이 객체 소유권을 가져 버킷 소유자조차 읽지 못하는 문제가 있었습니다. **`BucketOwnerEnforced`**(현재 신규 버킷 기본값)를 설정하면 **ACL이 완전히 비활성화**되고, 누가 업로드하든 **모든 객체의 소유권이 자동으로 버킷 소유자 계정으로 귀속**되어 IAM/버킷 정책으로 일원화됩니다.
- **S3 Block Public Access (4가지 플래그)**:
  - `BlockPublicAcls` / `IgnorePublicAcls`: 퍼블릭 ACL 부여 차단 및 기존 퍼블릭 ACL 무시
  - `BlockPublicPolicy` / `RestrictPublicBuckets`: 퍼블릭 버킷 정책 생성 차단 및 퍼블릭 정책이 있어도 타 계정/익명 접근 차단
  - **계정 수준(Account-level)**으로 활성화하면 개별 버킷 관리자가 임의로 해제할 수 없으며, SCP로 `s3:PutAccountPublicAccessBlock` 변경을 금지하는 것이 모범 사례입니다.

### 7.2 S3 Object Lock 실무 트러블슈팅
- **기존 버킷에 Object Lock 활성화**: 과거에는 버킷 생성 시점에만 켤 수 있었으나, 현재는 Versioning이 켜진 기존 버킷에도 활성화할 수 있습니다. 단, 한 번 Object Lock을 켠 버킷에서는 **Versioning을 절대 중단(`Suspended`)할 수 없습니다.**
- **Governance Mode 우회 CLI**: 테스트 완료 후 Governance 모드로 잠긴 객체를 관리자가 삭제하려면 반드시 `s3:BypassGovernanceRetention` 권한과 `--bypass-governance-retention` 플래그를 함께 전달해야 합니다.

---

## 8. Secrets Manager 4단계 자동 로테이션 · mTLS PKI · 조직 컴플라이언스

### 8.1 Secrets Manager Lambda 자동 로테이션 4단계 수명주기
애플리케이션 중단 없이 DB 비밀번호를 교체하려면 **이중 사용자(Alternating Users) 또는 단일 사용자 로테이션**과 **Staging Labels(`AWSCURRENT`, `AWSPENDING`, `AWSPREVIOUS`)** 메커니즘이 작동합니다.

1. **`createSecret`**: 새 랜덤 비밀번호를 생성해 `AWSPENDING` 레이블을 붙여 시크릿의 새 버전으로 저장합니다.
2. **`setSecret`**: `AWSCURRENT` 자격 증명으로 DB(RDS 등)에 접속한 뒤, DB 내부의 비밀번호를 `AWSPENDING` 값으로 변경(또는 교대 사용자 비밀번호 갱신)합니다.
3. **`testSecret`**: `AWSPENDING` 자격 증명으로 DB에 실제 접속 테스트를 수행해 정상 로그인 및 쿼리 가능 여부를 검증합니다.
4. **`finishSecret`**: 검증이 성공하면 `AWSCURRENT` 레이블을 새 버전으로 이동시키고 기존 버전에는 `AWSPREVIOUS`를 부여합니다. *(이 과정에서 애플리케이션은 캐시 미스/인증 실패 시 Secrets Manager에서 최신 `AWSCURRENT`를 재조회하여 무중단 전환됨)*

### 8.2 ALB / API Gateway 상호 TLS (mTLS) 및 ACM Private CA 공유
- **ALB Mutual TLS (mTLS)**:
  - **Passthrough 모드**: ALB가 클라이언트 인증서 검증을 직접 수행하지 않고, 인증서 정보를 HTTP 헤더(`X-Amzn-Mtls-Clientcert`)에 담아 백엔드 EC2/ECS로 전달합니다.
  - **Verify 모드**: ALB가 **Trust Store(S3에 저장된 신뢰할 수 있는 루트/중간 CA 번들 + 선택적 CRL 해지 목록)**를 이용해 핸드셰이크 단계에서 클라이언트 인증서를 검증하고 유효하지 않은 연결을 즉시 거절합니다.
- **ACM Private CA 비용 최적화 & AWS RAM 공유**: 계정마다 Private CA를 만들면 CA당 월 \$400 이상이 과금되므로, 중앙 Security/Shared Services 계정에 **단일 Root/Subordinate Private CA를 구축한 뒤 AWS RAM(Resource Access Manager)**으로 조직 내 모든 멤버 계정에 공유하여 인증서를 발급하도록 설계합니다.

### 8.3 AWS Organizations 거버넌스 & Audit Manager 감사 자동화
- **CloudFormation StackSets**: Organizations와 연동(`SERVICE_MANAGED`)하면 신규 계정이 OU에 추가될 때 IAM Role, Config Rule, Security Group 베이스라인 스택을 자동 배포합니다.
- **AWS Config Conformance Packs**: 여러 Config Rule과 자동 교정(SSM Automation)을 하나의 YAML 패키지로 묶어 조직 전체에 배포합니다(`aws configservice put-organization-conformance-pack`).
- **AWS Audit Manager**: CloudTrail, Security Hub, AWS Config, License Manager에서 증적(Evidence)을 지속 수집해 **PCI-DSS, ISO 27001, SOC 2, HIPAA** 표준 프레임워크별 감사 보고서(Assessment Report)를 자동 생성합니다. 마찬가지로 **Security Tooling 계정을 Delegated Administrator**로 지정해 중앙 집중 관리합니다.

> **🎯 실전/시험 함정 — 데이터 보호 · KMS · 컴플라이언스 최빈출 오답 4선**
> 1. **S3 `BucketOwnerPreferred` vs `BucketOwnerEnforced`**: ACL을 완전히 끄고 모든 객체 소유권을 버킷 소유자로 강제하려면 `BucketOwnerPreferred`(업로더가 `bucket-owner-full-control` ACL을 줘야만 소유권 이전)가 아니라 **`BucketOwnerEnforced`**를 선택해야 합니다.
> 2. **Imported Key Material 만료 및 복구**: 외부에서 가져온 키 물질(`EXTERNAL`)이 만료(`PendingImport`)되거나 삭제되면, **동일한 원본 키 물질을 재업로드**해야만 기존 암호문을 복호화할 수 있습니다. (다른 키 물질로 교체 불가!)
> 3. **CloudTrail의 `EncryptionContext` 검증**: KMS `Encrypt`/`Decrypt` 호출 시 `EncryptionContext`는 암호화되지는 않지만 무결성이 검증되며, **CloudTrail 로그에 평문으로 기록**되므로 컨텍스트 값 안에 주민번호나 비밀번호 같은 민감정보를 직접 넣으면 절대 안 됩니다.
> 4. **Secrets Manager VPC 로테이션 실패**: 프라이빗 서브넷의 RDS를 로테이션하는 Lambda가 타임아웃 나면 인터넷 NAT Gateway를 다는 대신, **Lambda를 프라이빗 서브넷에 배치하고 `secretsmanager` Interface VPC Endpoint**를 연결하는 것이 최소 노출 정답입니다.

---

## 9. KMS Grants 실전 워크플로우 · S3 복제 암호화 · AWS Backup Vault Lock

### 9.1 KMS Grants JSON/CLI 워크플로우 & 스로틀링(`ThrottlingException`) 해결
Key Policy는 최대 32KB 크기 제한이 있으며 잦은 정책 수정은 위험합니다. 반면 **KMS Grants**는 AWS 서비스(EBS, Auto Scaling, RDS)나 임시 배치 워커에 조건부 복호화 권한을 동적으로 부여하고 작업 완료 후 회수할 때 사용합니다.

```bash
# 특정 EncryptionContext가 일치할 때만 Decrypt를 허용하는 KMS Grant 생성
aws kms create-grant \
  --key-id arn:aws:kms:ap-northeast-2:111122223333:key/1234abcd-12ab-34cd-56ef-1234567890ab \
  --grantee-principal arn:aws:iam::222233334444:role/AnalyticsWorkerRole \
  --operations Decrypt GenerateDataKey \
  --constraints EncryptionContextEquals='{Department=Finance,Classification=Confidential}' \
  --retiring-principal arn:aws:iam::111122223333:role/SecurityAdminRole
```

- **KMS `ThrottlingException` 대응 전략**:
  1. **S3**: **S3 Bucket Keys**를 활성화하여 객체당 KMS API 호출을 최대 99% 절감합니다.
  2. **애플리케이션 봉투 암호화**: 대량 데이터를 처리할 때 매 레코드마다 `GenerateDataKey`를 호출하지 말고, **AWS Encryption SDK의 Data Key Caching(로컬 캐시)**을 사용해 일정 시간/메시지 수 동안 DEK를 안전하게 재사용합니다.
  3. **할당량 상향**: 계정별 KMS 초당 요청 수(RPS) 할당량 확인 후 Service Quotas 상향 요청을 수행합니다. *(단, **XKS**는 온프레미스 네트워크 지연 및 고객 HSM 처리량에 직접 제약을 받습니다.)*

### 9.2 S3 Cross-Region Replication (CRR) + SSE-KMS + Multi-Region Keys
암호화된 S3 버킷을 타 리전(DR) 또는 타 계정으로 복제할 때 `SCS-C03`에서 가장 자주 출제되는 권한 누락 포인트입니다.
1. **기본 KMS 키(`mrk-*`가 아닌 일반 리전 CMK) 복제 시**: S3 Replication Role은 ① 원본 버킷의 `s3:GetObjectVersionForReplication` 및 **원본 리전 CMK의 `kms:Decrypt`** 권한, ② 대상 버킷의 `s3:ReplicateObject` 및 **대상 리전 CMK의 `kms:Encrypt`** 권한을 모두 가져야 합니다. (또한 대상 계정이 다르면 대상 버킷 정책에 `s3:ObjectOwnerOverrideToBucketOwner` 고려)
2. **Multi-Region Keys (`mrk-*`) 사용 시**: 원본 리전과 대상 리전에 동일한 Key Material을 가진 복제 키가 있으므로, 재암호화 없이도 DR 리전에서 동일한 암호문을 로컬로 즉시 복호화할 수 있어 장애 조치(Failover) 지연이 크게 줄어듭니다.

### 9.3 AWS Backup Vault Lock vs S3 Object Lock 비교
| 비교 항목 | S3 Object Lock | AWS Backup Vault Lock |
| :--- | :--- | :--- |
| **보호 대상** | Amazon S3 객체 전용 | EBS, RDS, DynamoDB, EFS, S3 등 **멀티 AWS 서비스 복구 시점(Recovery Point)** |
| **불변성 모드** | Governance Mode vs **Compliance Mode** | **Governance Mode** vs **Compliance Mode** |
| **잠금 확정 유예(Cooling-off)** | 객체 업로드 즉시 잠금 적용 | **Compliance Mode 전환 시 최소 72시간(3일)의 유예 기간** 후 영구 잠금(유예 기간 내에만 취소 가능) |
| **대표 활용** | WORM 감사 로그, S3 랜섬웨어 방어 | 전사 RDS/EBS 스냅샷의 삭제·변조 방지(사이버 볼트 아키텍처) |

---

## 10. ACM Private CA 계층 구조 · 해지 검증(CRL/OCSP) · 조직 컴플라이언스 파이프라인

### 10.1 ACM Private CA PKI 계층 설계 및 인증서 해지(CRL vs OCSP)
- **2-Tier PKI 모범 사례**: **Root CA**는 상시 인증서 발급에 쓰지 않고 **Subordinate(Issuing) CA**에만 서명한 뒤 최소 사용 상태로 보호하며, 실제 mTLS 서버/클라이언트/IoT 인증서는 Subordinate CA가 발급합니다.
- **인증서 해지(Revocation) 메커니즘**:
  - **CRL (Certificate Revocation List)**: ACM Private CA가 해지된 인증서 시리얼 번호 목록을 지정된 S3 버킷(선택적으로 CloudFront 배포)에 주기적으로 게시합니다.
  - **OCSP (Online Certificate Status Protocol)**: 클라이언트가 실시간으로 단일 인증서의 유효 상태를 조회할 때 사용하며, CRL 전체 다운로드보다 지연 시간이 낮습니다.

### 10.2 AWS Organizations 거버넌스 통합 체크리스트 (SCP · RCP · Config · Audit Manager)
엔터프라이즈 멀티 계정 환경에서 **예방 → 탐지 → 교정 → 감사 증적**의 4중 컴플라이언스 파이프라인을 구축하는 표준 조합입니다.

1. **예방 (Preventive)**: **SCP**(멤버 계정 주체의 KMS 키 삭제/CloudTrail 중지/비인가 리전 생성 차단) + **RCP**(조직 외부 주체의 S3/KMS/Secrets Manager 접근 일괄 차단) + **Control Tower Proactive Controls**(CloudFormation Hooks로 비암호화 리소스 배포 전 차단).
2. **탐지 및 자동 교정 (Detective & Corrective)**: **AWS Config Conformance Packs**로 전 계정에 암호화/퍼블릭 차단 규칙을 배포하고, 비준수 리소스 발견 시 **SSM Automation** 런북으로 자동 암호화·격리합니다.
3. **사후 감사 증적 (Audit & Assurance)**: **AWS Audit Manager**가 CloudTrail·Config·Security Hub 로그를 수집해 프레임워크(PCI-DSS, ISO 27001, SOC 2)별 감사 증적 패키지를 자동 생성하고, **AWS Artifact**에서 AWS 자체 인프라 인증서를 다운로드해 외부 감사인에게 제출합니다.

> **🎯 실전/시험 함정 — KMS 복제 · Backup Vault Lock · ACM Private CA**
> 1. **SSE-S3 vs SSE-KMS S3 Replication**: SSE-S3 객체는 추가 키 설정 없이 자동 복제되지만, **SSE-KMS 객체는 복제 규칙에서 명시적으로 복제 대상 KMS 키를 지정하고 Replication Role에 복호화/암호화 권한을 주지 않으면 복제가 실패**합니다.
> 2. **AWS Backup Vault Lock Compliance 유예 기간**: AWS Backup Vault Lock을 Compliance Mode로 설정하면 즉시 영구 잠금되는 것이 아니라 지정된 **유예 기간(최소 3일/72시간)**이 지난 뒤에야 루트 사용자조차 삭제할 수 없는 완전 불변 상태가 됩니다.
> 3. **ACM Private CA + API Gateway mTLS**: API Gateway Custom Domain에 mTLS를 구성할 때는 클라이언트가 제출하는 인증서를 검증할 **Trust Store(CA 체인 PEM 파일)**를 **S3 버킷(Versioning 활성화 권장)**에 업로드해 연결해야 하며, 신뢰할 수 없는 클라이언트는 TLS 핸드셰이크 단계에서 차단됩니다.




---

## 11. KMS Multi-Region Keys (MRK) 복제 · Primary 승격 · 글로벌 암호화 아키텍처 Lab

단일 리전 KMS 키(`arn:aws:kms:us-east-1:...`)로 암호화한 데이터 키(DEK)를 `ap-northeast-2`로 복제하면, 타 리전에서는 원래 키가 없어 `Decrypt`가 실패합니다. **KMS Multi-Region Keys (MRK)** 는 동일한 키 물질(Key Material)과 동일한 키 ID(`mrk-...`)를 여러 리전에 걸쳐 공유하여 **네트워크 홉이나 재암호화 없이 로컬 리전에서 즉시 복호화**할 수 있게 합니다.

### 11.1 MRK 생성 · 복제 · 재해복구(Primary 승격) CLI Lab

```bash
# 1. Primary 리전(ap-northeast-2)에 Multi-Region 키 생성
aws kms create-key \
  --multi-region \
  --description "Global Customer Data MRK" \
  --region ap-northeast-2
# 반환된 KeyId 예시: mrk-1234abcd12ab34cd56ef1234567890ab

# 2. DR 리전(ap-southeast-1)으로 복제본(Replica Key) 생성 (각 리전별 독립 Key Policy 적용!)
aws kms replicate-key \
  --key-id mrk-1234abcd12ab34cd56ef1234567890ab \
  --replica-region ap-southeast-1 \
  --policy file://dr-region-key-policy.json \
  --region ap-northeast-2

# 3. Primary 리전 장애 시 DR 리전의 Replica를 새 Primary로 승격 (키 회전 등은 Primary만 수행 가능)
aws kms update-primary-region \
  --key-id mrk-1234abcd12ab34cd56ef1234567890ab \
  --primary-region ap-southeast-1 \
  --region ap-northeast-2
```

* **시험 핵심 함정**:
  * **Key Policy는 리전별로 복제되지 않습니다!** Primary 키와 Replica 키는 서로 다른 리전 경계를 가지므로, **`replicate-key` 실행 시 각 리전의 운영 계정/역할에 맞는 별도 Key Policy와 Alias를 관리**해야 합니다.
  * S3 Cross-Region Replication(CRR)으로 MRK 암호화 객체를 복제하더라도, 복제 시 **S3가 자동으로 재암호화(또는 Replica 키 지정) 처리**를 하며 클라이언트 측 암호화(AWS Encryption SDK)나 DynamoDB Global Tables에서는 MRK를 통해 원격 리전 애플리케이션이 로컬 KMS 엔드포인트로 초저지연 복호화를 수행합니다.

---

## 12. KMS External Key Store (XKS) & AWS CloudHSM 비교 아키텍처 및 가용성 설계

금융·공공·방산 규제에서 "키 물질이 AWS 데이터센터 물리 서버 메모리에도 절대 저장되지 않거나(XKS), 단일 테넌트 전용 FIPS 140-3 Level 3 HSM을 고객이 독점 제어(CloudHSM)"해야 할 때의 선택 기준입니다.

| 비교 기준 | AWS KMS (표준 / Custom Key Store with CloudHSM) | KMS External Key Store (XKS) | AWS CloudHSM 직접 연동 (PKCS#11 / JCE) |
| :--- | :--- | :--- | :--- |
| **키 저장 위치** | AWS 멀티테넌트 HSM 또는 고객 전용 CloudHSM 클러스터 내부 | **AWS 외부**(고객 온프레미스 또는 코로케이션 HSM) | 고객 전용 VPC 내 단일 테넌트 CloudHSM 하드웨어 |
| **네트워크 장애 시** | AWS 내부 KMS 고가용성 유지 | XKS Proxy 단절 시 **암·복호화 API 즉시 실패 (Fail-Closed)** | Multi-AZ 클러스터(최소 2대 이상 권장)로 자체 고가용성 유지 |
| **AWS 관리형 서비스 통합** | S3, EBS, RDS, DynamoDB 등 **거의 모든 서비스 네이티브 연동** | 일부 통합 지원 (단, **CloudTrail 로그 암호화, S3 Bucket Keys 등 다수 기능 제약** 및 높은 지연시간) | S3/EBS/RDS SSE-KMS와 직접 연동 불가 (애플리케이션 코드에서 직접 호출하거나 Custom Key Store로 연결해야 함) |
| **키 관리 주체** | AWS IAM + Key Policy | 고객 온프레미스 HSM + XKS Proxy | **Crypto Officer(CO) / Crypto User(CU)** 를 고객이 직접 관리 (AWS는 키 복구 불가!) |

> **시험 함정**: CloudHSM 클러스터에서 관리자 암호(Crypto Officer)를 분실하거나 단일 HSM 인스턴스가 장애 나면 **AWS Support도 데이터를 복구할 수 없습니다**. 따라서 프로덕션 CloudHSM은 **반드시 서로 다른 AZ에 최소 2개 이상의 HSM 인스턴스**를 배치해야 자동 키 동기화 및 고가용성이 보장됩니다.

---

## 13. Amazon S3 고급 데이터 보호: Access Points · Object Lambda · Cross-Account KMS & Glacier Vault Lock

### 13.1 Cross-Account S3 복제 및 SSE-KMS 객체 접근의 4중 권한 검증

Account A의 S3 버킷(KMS Key A 암호화)에서 Account B의 Role B가 객체를 읽거나 Account B의 버킷(KMS Key B 암호화)으로 복사할 때, 다음 **4곳 모두**에 권한이 없으면 `AccessDenied`가 발생합니다.
1. **Role B의 IAM Identity Policy**: `s3:GetObject`, `kms:Decrypt` (Key A), `s3:PutObject`, `kms:GenerateDataKey` (Key B).
2. **Account A의 S3 Bucket Policy**: Role B에 대한 `s3:GetObject` 허용.
3. **Account A의 KMS Key A Key Policy**: Account B(또는 Role B)에 대한 `kms:Decrypt` 허용.
4. **Account B의 KMS Key B Key Policy**: Role B에 대한 `kms:GenerateDataKey` / `kms:Encrypt` 허용.

### 13.2 S3 Access Points + VPC 제한 & Glacier Vault Lock 2단계 잠금

```bash
# 1. S3 Access Point 생성 시 특정 VPC 내부에서만 접근하도록 Network Origin 강제
aws s3control create-access-point \
  --account-id 111122223333 \
  --name finance-vpc-ap \
  --bucket corp-sensitive-data \
  --vpc-configuration VpcId=vpc-0a1b2c3d4e5f

# 2. S3 Glacier Vault Lock (SEC 17a-4 등 WORM 규정 준수): 24시간 내 Complete 필수!
aws glacier initiate-vault-lock \
  --account-id - \
  --vault-name compliance-archive \
  --policy '{"Policy":"{\"Version\":\"2012-10-17\",\"Statement\":[{\"Sid\":\"DenyDeleteBefore10Years\",\"Effect\":\"Deny\",\"Principal\":\"*\",\"Action\":\"glacier:DeleteArchive\",\"Resource\":\"arn:aws:glacier:ap-northeast-2:111122223333:vaults/compliance-archive\",\"Condition\":{\"NumericLessThan\":{\"glacier:ArchiveAgeInDays\":\"3650\"}}}]}"}'
# 반환된 LockId로 24시간 내에 complete-vault-lock 호출 시 Root 계정으로도 절대 삭제/수정 불가
```

---

## 14. Domain 4 암호화·키관리·컴플라이언스 실전 트랩 8선

1. **S3 Bucket Policy로 SSE-KMS 강제 시 함정**: `"StringNotEquals": {"s3:x-amz-server-side-encryption": "aws:kms"}`를 `Deny` 하면, `PutObject` 요청에 암호화 헤더가 아예 없는 경우(S3 Default Encryption에 의존하는 업로드)도 **`StringNotEquals`가 참이 되어 차단**됩니다! S3 Default Encryption이 자동 적용되길 원한다면 `Null` 조건이나 특정 키 ARN 제한(`s3:x-amz-server-side-encryption-aws-kms-key-id`)과 함께 클라이언트 헤더 명시 여부를 정확히 설계해야 합니다.
2. **S3 Presigned URL 만료 전 IAM 권한 회수**: Presigned URL은 생성한 IAM 주체의 권한을 위임받습니다. URL 유효기간(최대 7일, 단 **IAM Role STS 세션으로 생성 시 Role 세션 만료 시점까지만 유효!**)이 남았더라도, 생성자의 IAM 권한이 회수되거나 Role이 삭제되면 Presigned URL은 즉시 무효화됩니다.
3. **KMS Key Deletion 최소 대기 기간**: KMS CMK 삭제 예약(`schedule-key-deletion`)은 최소 **7일**, 최대 **30일** 대기 기간을 가지며 즉시 삭제(`Immediate Delete`)는 불가능합니다. 단, **Imported Key Material(`EXTERNAL`)은 `delete-imported-key-material`로 0초 만에 즉시 파기** 가능(키 메타데이터는 남고 복호화 불능 상태)합니다.
4. **AWS Backup Vault Lock (Governance vs Compliance)**: S3 Object Lock과 마찬가지로 AWS Backup Vault Lock도 **Governance 모드**(특정 IAM 권한으로 잠금 해제 가능)와 **Compliance 모드**(Cool-off 기간 경과 후 Root 계정과 AWS Support도 삭제·단축 불가)를 구분합니다.
5. **ACM vs ACM Private CA 비용 및 용도**: 퍼블릭 도메인 TLS 인증서(ALB, CloudFront, API Gateway)는 **무료 ACM 퍼블릭 인증서**를 씁니다. **VPC 내부 사설 도메인(mTLS, IoT, EKS 내부 통신)** 인증서는 유료 **ACM Private CA**가 필요하며, ACM이 발급한 퍼블릭 인증서의 Private Key는 **절대 다운로드(Export)하여 EC2 Nginx에 직접 설치할 수 없습니다** (ALB/CloudFront 등 통합 서비스에서만 사용, EC2에 직접 쓰려면 Private CA + `export-certificate` 또는 Nitro Enclave ACM 사용).
6. **RDS 암호화 전환 함정**: 생성 시 암호화하지 않은 기존 RDS/EBS 볼륨을 **인플레이스(In-place)로 바로 암호화할 수는 없습니다**. 반드시 ① 스냅샷 생성 → ② 스냅샷 복사(`copy-db-snapshot`) 시 KMS 키를 지정해 암호화된 스냅샷 생성 → ③ 암호화된 스냅샷에서 새 DB 인스턴스로 복원(Restore) 순서를 밟아야 합니다.
7. **Secrets Manager vs SSM Parameter Store 로테이션**: Parameter Store(SecureString)는 네이티브 자동 로테이션 기능이 없어 EventBridge + Lambda를 직접 구현해야 합니다. 반면 **Secrets Manager**는 RDS/Redshift/DocumentDB에 대한 네이티브 4단계 로테이션 템플릿을 제공합니다.
8. **AWS Artifact NDA 및 보고서 범위**: AWS의 물리적 데이터센터 보안, SOC 2 Type II, ISO 27001, PCI-DSS AoC 보고서는 **AWS Artifact**에서 NDA 동의 후 다운로드합니다. 단, 이 보고서는 **공동 책임 모델(Shared Responsibility Model) 중 AWS 측 영역("Security OF the Cloud")** 만 입증하며, 고객의 애플리케이션/IAM 설정("Security IN the Cloud")은 고객이 AWS Audit Manager/Config로 별도 증빙해야 합니다.


---

## 15. S3 암호화 4종 · KMS 키 유형 · 시크릿 저장소 통합 의사결정 매트릭스

시험 지문에서 요구사항 키워드(감사, 회전, 키 소유권, 비용, 이중 암호화)를 보고 최적의 AWS 암호화·시크릿 옵션을 즉시 선택하기 위한 최종 비교표입니다.

### 15.1 Amazon S3 서버 측·클라이언트 측 암호화 4종 비교

| 암호화 방식 | 키 관리 주체 | 감사 추적(CloudTrail) | S3 Bucket Keys 지원 | 시험 최적 선택 시나리오 |
| :--- | :--- | :--- | :--- | :--- |
| **SSE-S3 (`AES256`)** | AWS 완전 관리 | 객체 복호화 키 사용 이력 미기록 | 미필요 (기본 저비용) | 추가 비용·권한 관리 없이 기본 저장 암호화만 필요할 때 (현재 모든 신규 버킷 기본값) |
| **SSE-KMS (`aws:kms`)** | AWS KMS (CMK 또는 AWS 관리형) | **KMS 호출 이력 전부 CloudTrail 기록** | **지원 (KMS 비용 최대 99% 절감!)** | 키 정책 분리, 누가 언제 복호화했는지 감사 필요, Cross-Account 복호화 제어 시 |
| **DSSE-KMS (`aws:kms:dsse`)** | AWS KMS (이중 독립 암호화 계층) | CloudTrail 기록 | **미지원** | 국방·금융 등 서로 다른 두 암호화 계층 적용 규제(CNSA/FIPS 이중 보호) 충족 시 |
| **SSE-C (Customer-Provided)** | 고객이 매 요청 헤더에 256비트 키 직접 전달 | AWS는 키를 절대 저장하지 않음 | **미지원** | 고객이 AWS 외부에 키를 완벽 보관하고 S3 콘솔 미리보기조차 허용하지 않을 때 (단, 키 분실 시 영구 복구 불가) |

### 15.2 KMS 키 정책 vs IAM 정책 & 시크릿 관리 최종 체크리스트

* **KMS Key Rotation 주의**: `AWS 관리형 키(aws/s3 등)`는 **1년(365일)마다 자동 회전**되며 주기를 바꿀 수 없습니다. `고객 관리형 키(CMK)`는 90일~2,560일(기본 365일) 범위에서 자동 회전 주기를 설정할 수 있고, `RotateKeyOnDemand`로 **수동 즉시 회전**도 지원합니다. 단, **`EXTERNAL`(Imported) 키와 비대칭 키는 자동 회전 불가**입니다.
* **S3 Object Lock Legal Hold vs Retention Period**: `Retention Period`는 지정 날짜(예: 7년)가 지나면 잠금이 풀리지만, **`Legal Hold`는 소송 등이 끝날 때까지 무기한(만료일 없음)** 삭제를 막으며 `s3:PutObjectLegalHold` 권한자가 명시적으로 해제해야만 풀립니다.
