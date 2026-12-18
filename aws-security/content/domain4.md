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
