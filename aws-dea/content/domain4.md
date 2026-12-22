# Domain 4: Data Security and Governance (18%)

> **출제 비중**: 18% (2,000문항 CBT 중 360문항)  
> **핵심 역량**: AWS Lake Formation 세밀한 접근 제어(LF-TBAC · Row/Column/Cell 필터 · Cross-Account 공유), 저장/전송 중 암호화(SSE-KMS · S3 Bucket Key · Glue Security Config), PII 탐지·마스킹(Macie · DDM · Secrets Manager), 비즈니스 거버넌스(DataZone · CloudTrail · Lineage), 네트워크 격리(VPC Endpoints · Enhanced VPC Routing · SCP)

Domain 4는 비중은 18%이지만 **"가장 안전한 최소 권한 구성", "데이터 복제 없는 세밀한 접근 제어", "KMS/네트워크 연동 트러블슈팅"** 에서 변별력이 매우 높아 합격 당락을 가르는 핵심 도메인입니다.

---

## 4.1 AWS Lake Formation 세밀한 접근 제어 & 거버넌스

### 4.1.1 전통적 S3/IAM 제어의 한계와 Lake Formation 해결책

전통적인 IAM 및 S3 버킷 정책은 **버킷(`bucket/*`) 또는 S3 Prefix(`sales/2026/*`) 단위**로만 파일 읽기/쓰기를 허용할 수 있습니다. 즉, 단일 Parquet 파일 안에 있는 `customer_name`, `ssn(주민번호)`, `amount` 컬럼 중 특정 분석가에게 `ssn`만 빼고 보여주거나 `region = 'KR'` 행만 필터링해 주는 것이 불가능해, 과거에는 부서별로 S3 데이터를 복제해 저장해야 했습니다.

**AWS Lake Formation**은 중앙에서 Glue Data Catalog 위에 데이터베이스/테이블/컬럼/행/셀 단위 권한을 정의하고, Athena·Redshift Spectrum·EMR·Glue ETL 같은 분석 엔진이 쿼리할 때만 S3 임시 자격 증명(**Credential Vending**)을 발급해 이 문제를 해결합니다.

### 4.1.2 Lake Formation 핵심 권한 모델 4가지

1. **Named Resource 방식 vs LF-TBAC (Lake Formation Tag-Based Access Control)**:
   - **Named Resource**: 특정 테이블·컬럼에 직접 IAM 역할 권한을 부여 (`GRANT SELECT ON db.sales TO analyst_role`). 테이블이 10~20개일 때는 직관적이나 테이블이 5,000개이고 매일 신규 테이블이 생기면 관리가 불가능해집니다.
   - **LF-TBAC (시험 최빈출)**: 카탈로그의 DB, 테이블, 컬럼에 키-값 **LF-Tag** (예: `confidentiality=restricted`, `domain=finance`, `env=prod`)를 부착하고, IAM 역할에는 태그 표현식(`domain=finance AND confidentiality!=restricted`) 권한만 1회 부여합니다. **이후 새 테이블이나 컬럼이 추가되어 LF-Tag만 달면 권한이 자동으로 상속**됩니다!
2. **Data Filters (Row-Level · Column-Level · Cell-Level Security)**:
   - **Column-Level**: `SELECT` 허용 컬럼 목록 지정(Inclusion) 또는 민감 컬럼(`ssn`, `salary`) 제외(Exclusion).
   - **Row-Level**: PartiQL/SQL 조건식(`region = 'KR' AND status = 'ACTIVE'`)으로 행 필터링.
   - **Cell-Level (행 + 열 조합)**: 예) 영업팀은 `region = 'KR'` 행에서는 모든 컬럼을 보되, `region = 'US'` 행에서는 `revenue` 컬럼을 제외한 요약 컬럼만 조회.
3. **IAMAllowedPrincipals 함정 & Hybrid Access Mode**:
   - **치명적 시험 함정**: Lake Formation을 켰는데도 사용자가 금지된 컬럼이나 전체 행을 여전히 조회한다면 2가지를 의심해야 합니다:
     1. 해당 사용자의 IAM 역할에 직접 **`s3:GetObject`** 권한이 여전히 남아 있어 Lake Formation을 우회해 S3 파일을 직접 읽은 경우.
     2. Lake Formation Data Catalog Settings의 기본 설정인 **`Use only IAM access control for new databases/tables`** (`IAMAllowedPrincipals` Super 권한)가 켜져 있어 Lake Formation 세밀한 권한이 적용되지 않은 경우 → 반드시 `IAMAllowedPrincipals` 권한을 `Revoke`하고 S3 Data Location을 Lake Formation에 등록해야 합니다!
   - **Hybrid Access Mode**: 기존 IAM 기반 Glue/EMR 파이프라인을 중단 없이 점진적으로 Lake Formation으로 마이그레이션할 때, 일부 역할에는 기존 IAM 접근을 유지하고 신규 역할부터 Lake Formation 제어를 적용하는 전환 모드입니다.
4. **Cross-Account Data Sharing (AWS RAM + Resource Links)**:
   - 생산자(Producer) 계정의 Lake Formation에서 소비자(Consumer) 계정 ID(또는 AWS Organization/OU)로 테이블 또는 LF-Tag 권한을 공유하면 **AWS RAM(Resource Access Manager)** 을 통해 공유 초대가 전달됩니다.
   - 소비자 계정에서는 **S3 데이터를 한 바이트도 복제하지 않고**, 공유받은 테이블을 가리키는 **Resource Link**를 로컬 Glue Catalog에 생성해 자신의 Athena/Redshift Spectrum에서 로컬 테이블과 즉시 조인합니다.
   - **주의**: 공유된 S3 데이터가 SSE-KMS(CMK)로 암호화되어 있다면, 생산자 계정의 KMS Key Policy에도 소비자 계정의 IAM 역할(또는 Lake Formation 서비스 역할)에 대한 `kms:Decrypt` 허용이 반드시 추가되어야 합니다!

> [!NOTE]
> **S3 데이터 레이크 vs Redshift 로컬 테이블 보안 주체 구분**:
> - S3 기반 Glue Catalog 테이블(Athena, Spectrum, Glue, EMR)의 행/열/셀 보안 → **AWS Lake Formation Data Filters**
> - Redshift 내부 로컬 테이블(Managed Storage)의 행/열 보안 → **Redshift 네이티브 RLS (`CREATE ROW LEVEL SECURITY POLICY`) & Dynamic Data Masking (`CREATE MASKING POLICY`)**

---

## 4.2 암호화 · 키 관리 · 토큰화/마스킹 · 자격 증명 관리

### 4.2.1 Amazon S3 서버 측 암호화 비교 & S3 Bucket Key

| 암호화 방식 | 키 관리 주체 | 감사 추적(CloudTrail) | 세밀한 키 접근 제어 | 시험 선택 기준 |
| :--- | :--- | :---: | :---: | :--- |
| **SSE-S3** (`AES256`) | AWS S3 완전 관리 (기본 활성화) | 불가 (키 사용 로그 없음) | 불가 (`s3:GetObject`만 있으면 복호화) | 추가 관리/비용 없이 기본 저장 암호화만 필요할 때 |
| **SSE-KMS** (`aws:kms`) | AWS KMS (**CMK** 고객 관리형 키 권장) | **가능** (`kms:Decrypt` 호출 이력 기록) | **가능** (KMS Key Policy + IAM 이중 통제, 키 회전, 폐기) | **규제 준수(PCI/HIPAA/금융), 감사 추적, Cross-Account 키 통제 필수** |
| **SSE-C** | 고객이 매 요청 HTTP 헤더에 키 직접 전달 | N/A | 고객 온프레미스 키 관리 | AWS에 키 자체를 절대 저장하지 않아야 하는 특수 규제 |
| **Client-Side Encryption** | 업로드 전 클라이언트(AWS Encryption SDK)에서 직접 암호화 | 고객 관리 | 고객 관리 | AWS 인프라 관리자조차 평문 접근이 불가능해야 할 때 (단, Athena/Redshift 직접 쿼리 불가) |

- **S3 Bucket Key (성능 · 비용 필수 옵션)**:
  - S3 버킷에 수천만 개의 Parquet 객체가 있을 때 SSE-KMS를 쓰면 Athena/Spark가 객체를 읽을 때마다 KMS `Decrypt`/`GenerateDataKey` API를 호출해 **KMS 비용 폭증 및 API 스로틀링(`ThrottlingException`)** 이 발생합니다.
  - **S3 Bucket Key**를 활성화하면 버킷 수준의 단기 데이터 키를 S3 내부에서 재사용하므로 **KMS API 호출 트래픽과 비용을 최대 99% 절감**합니다!
- **암호화 강제 버킷 정책**:
  - **전송 중 암호화(TLS) 강제**: `Condition: {"Bool": {"aws:SecureTransport": "false"}}` 인 모든 요청을 명시적 `Deny`.
  - **SSE-KMS 저장 암호화 강제**: `s3:PutObject` 시 `Condition: {"StringNotEquals": {"s3:x-amz-server-side-encryption": "aws:kms"}}` 인 요청을 `Deny` (단, 버킷 기본 암호화가 켜져 있으면 헤더 없이 올려도 기본 설정이 적용되므로 정책 조건 작성 시 주의).

### 4.2.2 AWS Glue Security Configuration & Redshift 암호화

- **AWS Glue Security Configuration**: Glue 잡이나 크롤러에서 **3가지 영역을 한꺼번에 KMS 암호화**하도록 강제하는 보안 프로필입니다.
  1. **S3 Encryption**: Glue가 S3에 쓰는 출력 데이터 (`SSE-KMS`).
  2. **CloudWatch Logs Encryption**: 드라이버/익스큐터 로그 암호화 (`KMS Key Policy`에 `logs.<region>.amazonaws.com` 서비스 주체 허용 필수!).
  3. **Job Bookmarks Encryption**: S3/JDBC 증분 상태 메타데이터 암호화.
- **Amazon Redshift 암호화**: 클러스터 생성 시 KMS 암호화를 활성화하면 스토리지와 스냅샷이 모두 암호화됩니다. 비암호화 클러스터를 나중에 암호화하려면 **KMS 암호화 옵션을 켠 상태로 클러스터를 수정(Resize/Convert)하거나 스냅샷 복원**을 수행합니다.

### 4.2.3 PII 비식별화 · 동적 데이터 마스킹(DDM) · 토큰화

| 기법 | 특징 및 가역성 | 구현 AWS 도구 & 최적 시나리오 |
| :--- | :--- | :--- |
| **삭제 / 마스킹 (Redaction / Masking)** | 비가역적 (`010-****-5678`) | **Glue DataBrew** 마스킹 변환, 비정형 텍스트 PII 마스킹(**Amazon Comprehend `DetectPiiEntities`**) |
| **해싱 (Salted Hash / HMAC)** | 비가역적이나 **동일 원본은 동일 해시** 생성 | 고객별 집계/조인(`GROUP BY customer_hash`)은 유지하되 실명/이메일을 숨겨야 할 때 (레인보우 테이블 방지를 위해 **Secret Salt / HMAC-SHA256** 필수!) |
| **토큰화 (Tokenization)** | 가역적 (별도 **Token Vault** 매핑으로 원본 복원 가능) | 분석 환경에서는 토큰만 쓰고, 타깃 마케팅 발송 시에만 권한 있는 서비스가 원본 연락처로 역치환해야 할 때 |
| **동적 데이터 마스킹 (DDM)** | 저장 원본은 유지, **조회 시 역할에 따라 실시간 마스킹** | **Redshift Dynamic Data Masking**: 데이터 엔지니어는 원본 조회, 일반 분석가는 마스킹된 값(`XXX-XX-1234`) 조회 |

### 4.2.4 자격 증명 관리: Secrets Manager vs Parameter Store

- **AWS Secrets Manager**: RDS, Redshift, Snowflake 등 DB 접속 비밀번호·API 키 저장 + **AWS Lambda 기반 자동 주기적 로테이션(Automatic Rotation)** 네이티브 지원 + Glue Connection / Redshift Federated Query와 직접 통합. (**DB 비밀번호 관리의 시험 표준 정답**).
- **Systems Manager Parameter Store**: 일반 환경 설정(S3 버킷명, Glue 파라미터) 및 KMS 암호화(`SecureString`) 지원. Standard 티어는 무료이나 **자동 로테이션 네이티브 기능이 없어** 주기적 교체가 필요한 DB 자격 증명에는 Secrets Manager가 우선합니다.

---

## 4.3 데이터 프라이버시 · 카탈로그 거버넌스 · 감사 추적

### 4.3.1 Amazon Macie — S3 민감 데이터 자동 탐지

- **역할**: ML과 패턴 매칭(Managed/Custom Data Identifiers)을 이용해 **S3 버킷 내부의 PII(주민번호, 여권번호, 신용카드, 계좌번호, 건강정보) 및 노출된 AWS 비밀 키**를 자동 스캔·분류하고, 퍼블릭/비암호화 버킷 설정을 점검해 **EventBridge / AWS Security Hub**로 경보를 보냅니다.
- **시험 2대 함정**:
  1. **Macie는 탐지(Detection) 서비스이지 마스킹(Transformation) 서비스가 아닙니다.** Macie가 S3 객체에서 PII를 발견하면 EventBridge로 알림을 받아 **Glue/Lambda/Step Functions가 격리 또는 마스킹**하도록 파이프라인을 연결해야 합니다.
  2. 비용 절감을 위해 전체 데이터를 매번 풀 스캔하는 대신 **Automated Sensitive Data Discovery(자동 샘플링 검색)** 또는 특정 프리픽스 대상 샘플링 깊이(`Sampling Percentage`)를 조절합니다.

### 4.3.2 Amazon DataZone — 비즈니스 데이터 카탈로그 & 데이터 메시(Data Mesh)

기존 Glue Data Catalog가 엔지니어를 위한 **기술적 스키마(컬럼명·타입·S3 경로)** 중심이라면, **Amazon DataZone**은 조직 전체의 데이터 생산자와 소비자를 연결하는 **비즈니스 데이터 거버넌스 포털**입니다.

- **핵심 구성 요소**:
  - **Domain**: 조직/전사 거버넌스 최상위 경계.
  - **Project**: 데이터를 생산(Publish)하거나 소비(Subscribe)하는 팀 단위 작업 공간.
  - **Business Glossary & Metadata Forms**: 기술 컬럼명(`cust_tot_amt_30d`)에 비즈니스 용어("최근 30일 고객 순매출액")와 소유자·품질 점수·설명서를 매핑해 비개발자도 쉽게 검색 가능.
  - **Publish & Subscribe 승인 워크플로우**: 소비자가 포털에서 데이터를 검색하고 **"접근 사유"를 제출해 구독을 요청**하면, 데이터 소유자(Data Owner)가 승인 버튼을 누르는 즉시 **DataZone이 백그라운드에서 Lake Formation 또는 Redshift 권한을 자동 프로비저닝**합니다!

### 4.3.3 감사 추적 3총사: CloudTrail vs S3 Access Logs vs AWS Config vs Lineage

| 서비스 | 기록 대상 (무엇을 감사하는가?) | 핵심 시험 포인트 |
| :--- | :--- | :--- |
| **AWS CloudTrail (Management Events)** | IAM 역할 생성, S3 버킷 정책 변경, Glue 잡 수정 등 **제어 플레인(Control Plane) API** | 기본 90일 무료 보관, 장기 보관은 S3로 Trail 저장 |
| **AWS CloudTrail (Data Events)** | **`s3:GetObject`**, `s3:PutObject`, `s3:DeleteObject`, `lambda:InvokeFunction` 등 **객체/데이터 플레인 접근** | **기본 비활성(명시적 활성화 필요, 유료)**. "누가 언제 어떤 민감 S3 파일을 읽었는가" 추적 시 정답 |
| **S3 Server Access Logs** | S3 버킷 요청 상세(익명 요청, HTTP 상태 등) | 최선형(Best-Effort) 전달로 최대 수 시간 지연 가능 → 엄격한 실시간 보안 감사에는 CloudTrail Data Events 우선 |
| **Redshift Audit Logging** | Redshift 연결 로그, 사용자 활동(`User Activity`), SQL 실행 내역 | S3 버킷 또는 CloudWatch Logs로 내보내어 장기 감사 및 SIEM 분석 |
| **AWS Config** | 리소스 **구성 스냅샷 및 규정 준수(Compliance) 평가** | 예: `s3-bucket-public-read-prohibited`, `s3-bucket-server-side-encryption-enabled` 위반 탐지 및 SSM 자동 교정(Auto-remediation) |
| **Data Lineage (OpenLineage / DataZone)** | **데이터 계보**: 원천 테이블 → ETL 변환 → 최종 대시보드 지표의 산출 흐름 추적 | 규제 보고서 숫자 검증 및 업스트림 스키마 변경 시 영향도(Impact Analysis) 파악 |

---

## 4.4 네트워크 격리 · IAM 최소 권한 · 리소스 정책

### 4.4.1 VPC Endpoints (Gateway vs Interface) & Glue VPC 함정

데이터 엔지니어링 시험에서 가장 자주 출제되는 네트워크 장애 트러블슈팅 패턴입니다.

- **VPC Gateway Endpoint (무료 · 라우팅 테이블 기반)**:
  - 지원 서비스: **Amazon S3** 및 **Amazon DynamoDB** 단 2개뿐.
  - VPC 내부 프라이빗 서브넷에서 인터넷 게이트웨이(IGW)나 NAT Gateway를 거치지 않고 AWS 백본으로 직접 통신하므로 **NAT Gateway의 GB당 데이터 처리 비용(\$0.045/GB)을 완전히 0원으로 절감**합니다!
- **VPC Interface Endpoint (AWS PrivateLink · 시간/GB당 과금 · ENI 기반)**:
  - 지원 서비스: **AWS Glue, KMS, Secrets Manager, Kinesis, STS, Redshift Data API, CloudWatch Logs** 등 대부분의 AWS 서비스.
- **필수 암기 장애 패턴 — Glue Network Connection + S3 Gateway Endpoint 누락**:
  - Glue ETL 잡이 프라이빗 VPC 서브넷 내부의 RDS나 Redshift, MSK에 접속하려면 **Glue Network Connection**을 연결해야 합니다.
  - 그런데 **Glue Network Connection을 연결하는 순간 Glue 워커의 모든 트래픽(S3 포함)이 해당 VPC 서브넷으로 라우팅**됩니다! 이때 서브넷 라우팅 테이블에 **S3 VPC Gateway Endpoint**(또는 NAT)가 없으면, Glue 잡이 S3에서 스크립트나 데이터를 읽지 못하고 **타임아웃(Timeout)** 으로 실패합니다!
  - **보안 그룹 추가 규칙**: Glue Network Connection 서브넷의 보안 그룹에는 자기 자신(Self-referencing)을 소스로 하는 **모든 TCP 포트(`All Traffic`) 인바운드 허용** 규칙이 필수입니다(Spark 드라이버-익스큐터 간 통신용).

### 4.4.2 Redshift Enhanced VPC Routing & 데이터 반출(Exfiltration) 방어

- **Redshift Enhanced VPC Routing**:
  - 기본 설정에서는 Redshift `COPY`/`UNLOAD` 시 VPC를 거치지 않고 AWS 내부 공용망 경로를 탈 수 있습니다. 보안 규정상 모든 `COPY`/`UNLOAD` 트래픽을 VPC 내부 라우팅 테이블(VPC Endpoint, VPC Flow Logs 감사, 방화벽)로 강제 통과시키려면 **Enhanced VPC Routing**을 활성화합니다. (이 경우에도 S3 VPC Gateway Endpoint가 필수!).
- **VPC Endpoint Policy로 외부 계정 S3 데이터 반출 차단**:
  - 침해된 EC2나 내부자가 S3 VPC Gateway Endpoint를 통해 공격자의 외부 개인 AWS 계정 S3 버킷으로 회사 기밀 데이터를 업로드(`s3:PutObject`)하는 **데이터 반출(Data Exfiltration)** 을 막으려면, S3 VPC Endpoint Policy에 `Condition: {"StringEquals": {"aws:ResourceOrgID": "o-xxxxxxxxxx"}}`를 걸어 **우리 조직(Organization) 소유의 S3 버킷으로만 트래픽이 나가도록** 차단합니다.

### 4.4.3 IAM 최소 권한 · Bucket Policy · SCP 다층 방어

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowReadSilverPrefixOnlyFromVPC",
      "Effect": "Allow",
      "Action": ["s3:GetObject"],
      "Resource": "arn:aws:s3:::corp-datalake-silver/analytics/*",
      "Condition": {
        "StringEquals": {
          "aws:SourceVpc": "vpc-0123456789abcdef0"
        }
      }
    },
    {
      "Sid": "AllowListOnlySpecificPrefix",
      "Effect": "Allow",
      "Action": ["s3:ListBucket"],
      "Resource": "arn:aws:s3:::corp-datalake-silver",
      "Condition": {
        "StringLike": {
          "s3:prefix": ["analytics/*"]
        }
      }
    }
  ]
}
```

- **IAM 정책 작성 핵심 디테일**:
  - `s3:ListBucket`은 **버킷 ARN**(`arn:aws:s3:::bucket`)에 적용되고, `s3:GetObject`/`PutObject`는 **객체 ARN**(`arn:aws:s3:::bucket/*`)에 적용됩니다.
  - **IAM Permission Boundaries**: 데이터 팀 개발자에게 자체 파이프라인용 IAM 역할을 생성(`iam:CreateRole`)할 권한을 위임하되, 생성하는 역할에 반드시 `PermissionsBoundary`를 부착하게 강제해 관리자 권한 탈취(Privilege Escalation)를 막습니다.
  - **AWS Organizations SCP (Service Control Policy)**: 계정 경계 밖에서 절대 어길 수 없는 조직 가드레일(예: `ap-northeast-2`/`us-east-1` 외 리전 리소스 생성 거부, CloudTrail 중지 거부, 비암호화 S3 업로드 거부). 단, **SCP는 권한을 직접 부여하지 않고 최대 허용 상한선만 제한**하며 관리 계정(Management Account)에는 적용되지 않습니다.
  - **S3 Block Public Access (Account-level)**: 조직 내 모든 계정에서 계정 단위로 S3 Block Public Access를 활성화해 실수로 버킷 정책이나 ACL이 퍼블릭으로 열리는 사고를 원천 봉쇄합니다.

---

## 4.5 실전 보안 정책 · Lake Formation · Redshift RLS/DDM 레시피

### 4.5.1 Redshift 네이티브 Row-Level Security (RLS) & Dynamic Data Masking (DDM)

S3 데이터 레이크는 Lake Formation이 보호하지만, Redshift 내부 테이블(`dw.fact_orders`)에 대해 부서별로 행과 민감 컬럼을 통제해야 할 때는 Redshift 네이티브 RLS와 DDM을 사용합니다.

```sql
-- 1. Redshift Row-Level Security (RLS): 분석가는 자기 부서 리전(region) 행만 조회
CREATE RLS POLICY region_isolation_policy
WITH (region VARCHAR(10))
USING (region = current_setting('app.user_region', true));

ATTACH RLS POLICY region_isolation_policy
ON dw.fact_orders
TO ROLE regional_analyst;

ALTER TABLE dw.fact_orders ROW LEVEL SECURITY ON;

-- 2. Redshift Dynamic Data Masking (DDM): 민감 컬럼(ssn, email)을 역할에 따라 동적 마스킹
CREATE MASKING POLICY mask_ssn_policy
WITH (ssn VARCHAR(20))
USING ('XXX-XX-' || RIGHT(ssn, 4));

ATTACH MASKING POLICY mask_ssn_policy
ON dw.dim_customers (ssn)
TO ROLE junior_analyst
PRIORITY 10;
```

- **시험 핵심 구분**:
  - "Redshift 클러스터 내부 테이블에서 HR 팀은 모든 급여를 보고 일반 매니저는 마스킹된 급여만 보게 하라" → **Redshift Dynamic Data Masking (DDM)**.
  - "S3 Parquet 테이블을 Athena와 Redshift Spectrum으로 조회할 때 부서별로 행과 컬럼을 통제하라" → **AWS Lake Formation Data Filters (Row/Column/Cell Security)**.

### 4.5.2 S3 보안 강제 버킷 정책 (TLS 강제 + SSE-KMS 강제 + VPC Endpoint 반출 차단)

시험에서는 IAM 정책이나 S3 버킷 정책 JSON의 `Effect`, `Action`, `Resource`, `Condition` 블록 중 빈칸을 채우거나 오류를 찾는 문제가 출제됩니다.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyInsecureTransport",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": [
        "arn:aws:s3:::corp-datalake-gold",
        "arn:aws:s3:::corp-datalake-gold/*"
      ],
      "Condition": {
        "Bool": {
          "aws:SecureTransport": "false"
        }
      }
    },
    {
      "Sid": "DenyUnencryptedOrWrongKMSPut",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:PutObject",
      "Resource": "arn:aws:s3:::corp-datalake-gold/*",
      "Condition": {
        "StringNotEquals": {
          "s3:x-amz-server-side-encryption": "aws:kms"
        }
      }
    }
  ]
}
```

- **VPC Endpoint Policy로 외부 S3 반출(Exfiltration) 차단 패턴**:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowOnlyOrganizationS3Buckets",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": "*",
      "Condition": {
        "StringEquals": {
          "aws:ResourceOrgID": "o-1234567890"
        }
      }
    }
  ]
}
```

### 4.5.3 Lake Formation 트러블슈팅 체크리스트 (권한 문제 4대 원인)

시험에서 *"Lake Formation에서 특정 컬럼 접근 권한을 회수했는데도 여전히 조회되거나, 반대로 권한을 줬는데 `AccessDenied`가 난다"* 는 시나리오가 나오면 아래 4가지를 순서대로 점검합니다.

| 증상 | 가장 흔한 원인 | 해결 방법 |
| :--- | :--- | :--- |
| **Lake Formation에서 컬럼을 제외했는데 사용자가 여전히 민감 컬럼을 봄** | 1) 기본 그룹 **`IAMAllowedPrincipals`** 에 테이블/DB Super 권한이 남아 있음<br>2) 사용자 IAM 역할에 **`s3:GetObject`** 직접 권한이 남아 있음 | 1) `IAMAllowedPrincipals` 권한 Revoke + Catalog 기본 설정 해제<br>2) 사용자 IAM에서 S3 버킷 직접 읽기 제거 (LF Credential Vending만 사용) |
| **Cross-Account로 테이블을 공유받았는데 소비자 계정 Athena에서 `KMS AccessDenied` 발생** | S3 데이터가 SSE-KMS(CMK)로 암호화되었는데 **생산자 계정의 KMS Key Policy**에 소비자 계정 역할이 없음 | 생산자 계정 KMS CMK 정책에 소비자 계정(또는 실행 역할)의 **`kms:Decrypt`** 및 `kms:DescribeKey` 허용 추가 |
| **Glue ETL 잡이 Lake Formation 테이블을 읽으려는데 `AccessDenied` 발생** | Lake Formation의 **Data Location**에 S3 경로가 등록되지 않았거나 Glue 실행 역할에 Lake Formation `DATA_LOCATION_ACCESS` 권한 누락 | Lake Formation에 S3 경로 등록(Register Location) + Glue 역할에 해당 테이블 `SELECT`/`ALTER` 및 Data Location 권한 부여 |
| **DataZone에서 데이터 자산 구독 승인을 받았는데 Redshift 쿼리가 실패** | DataZone 환경 역할(Environment Role)과 Redshift/Lake Formation 연결 통합(Blueprint) 설정 누락 또는 KMS 권한 누락 | DataZone 도메인/프로젝트 환경 블루프린트의 IAM/KMS 권한 확인 |

### 4.5.4 컴플라이언스 아키텍처 심화: GDPR 삭제 · KMS 키 회전 · PrivateLink 구성

1. **GDPR / 개인정보보호법 "잊혀질 권리(Right to be Forgotten)" 구현**:
   - 전통적인 불변 S3 Parquet 데이터 레이크에서는 특정 고객(`customer_id='C999'`) 1명의 행만 삭제하려고 해도 해당 고객이 포함된 모든 날짜/월별 Parquet 파일을 전부 다시 읽고 필터링해 재작성해야 했습니다.
   - **모던 AWS 권장 아키텍처**: S3 레이크 테이블을 **Apache Iceberg**(또는 Hudi) 포맷으로 관리해 `DELETE FROM gold.users WHERE customer_id = 'C999'` 한 줄로 원자적 삭제를 수행하고, 반드시 **`VACUUM` / `expire_snapshots`** 로 물리적 백업 파일과 Time Travel 스냅샷까지 만료 삭제해야 법적 완전 삭제 요건을 충족합니다!
2. **AWS KMS 키 관리 및 교차 리전 재해 복구(DR)**:
   - **Customer Managed Key (CMK)** 는 연간 자동 키 회전(Automatic Key Rotation, 매년 1회)을 1클릭으로 켤 수 있으며, 기존 데이터 복호화를 위해 이전 키 물질(Backing Key)을 KMS가 투명하게 유지합니다.
   - S3 Cross-Region Replication(CRR)으로 SSE-KMS 암호화 객체를 다른 리전(예: `ap-northeast-2` → `ap-northeast-1`)으로 복제할 때는 대상 리전의 KMS 키를 지정하고 복제 IAM 역할에 원본 키 `kms:Decrypt` 및 대상 키 `kms:Encrypt` 권한을 모두 부여해야 합니다. (또는 **KMS Multi-Region Key** 활용).
3. **비공개 데이터 API & 프라이빗 대시보드 연동 (AWS PrivateLink)**:
   - Amazon QuickSight가 프라이빗 VPC 내부의 Redshift/RDS/Athena(via VPC Interface Endpoint)에 접속하거나, 파트너 계정의 데이터 소비자가 공용 인터넷 없이 데이터를 수집할 때는 **QuickSight VPC Connection(ENI)** 또는 **AWS PrivateLink**를 통해 사설 IP 대역 안에서만 트래픽이 흐르도록 격리합니다.

### 4.5.5 AWS Nitro Enclaves · Clean Rooms · Lake Formation Fine-Grained 감사 요약

1. **AWS Clean Rooms (협업 파트너 간 원시 데이터 비공개 조인)**:
   - 두 기업(예: 유통사 + 카드사)이 **서로의 원시 고객 데이터(PII)를 상대방에게 절대 노출하거나 복사하지 않고**, 공통 매칭 고객의 통계·광고 효과만 안전하게 조인·분석해야 할 때 사용합니다. (별도 ETL 복사나 S3 공유 없이 차등 프라이버시 및 암호화 컴퓨팅 정책 지원).
2. **S3 Access Points (액세스 포인트)로 복잡한 단일 버킷 정책 분리**:
   - 수백 개 부서와 애플리케이션이 단일 공용 S3 버킷을 쓰면서 버킷 정책 크기 한도(20 KB)에 도달하면, 부서/용도별 전용 호스트 이름과 독립 정책을 가진 **S3 Access Points**를 생성해 관리 복잡도와 보안 실수를 줄입니다. (VPC 전용 Access Point 지정도 가능).
3. **KMS Key Policy vs IAM Policy 핵심 규칙**:
   - 일반 AWS 서비스와 달리 **AWS KMS CMK**는 IAM 정책만으로 접근을 허용할 수 없으며, 반드시 **KMS Key Policy** 자체에 계정의 루트(`arn:aws:iam::<acct>:root`) 또는 특정 역할에 대한 위임이 명시되어 있어야 합니다.

---

## 4.6 Domain 4 실전 시험 체크리스트

- [ ] **Lake Formation vs Redshift 보안**: S3 레이크 행·열·셀 보안(**Lake Formation Data Filters + `IAMAllowedPrincipals` 제거 + S3 직접 접근 차단**), 대규모 자동 상속(**LF-TBAC**), 크로스 계정 복제 없는 공유(**RAM + Resource Link**), Redshift 내부 테이블(**Redshift RLS / DDM**).
- [ ] **KMS & 비용 최적화**: 감사 추적·키 통제가 필요한 S3 암호화(**SSE-KMS**) + 수백만 소형 파일 스로틀링/비용 99% 절감(**S3 Bucket Key**) + Glue 로그/북마크까지 암호화(**Glue Security Configuration**).
- [ ] **Macie vs DataZone vs CloudTrail**: S3 내 PII 자동 탐지(**Macie** — 마스킹은 Glue/DataBrew!), 비즈니스 용어집·구독 승인(**Amazon DataZone**), S3 객체 누가 읽었는지 감사(**CloudTrail Data Events**), 인프라 설정 위반 감시(**AWS Config**).
- [ ] **VPC & 데이터 반출 차단**: Glue VPC Connection + S3 접근 시(**S3 VPC Gateway Endpoint** 필수 + 보안 그룹 Self-referencing All TCP), 외부 계정 S3 반출 차단(**Endpoint Policy + `aws:ResourceOrgID`**), DB 비밀번호 자동 로테이션(**Secrets Manager**).
