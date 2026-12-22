# Domain 1 & 2: 위협 탐지 및 자동화 사고 대응 (30%)

> **Domain 1 (Detection, 16%) + Domain 2 (Incident Response, 14%)**
> 탐지 서비스 간의 데이터 소스·역할 구분, 중앙 집중형 로깅 아키텍처, 그리고 침해 사고 발생 시 **포렌식 증거 보전과 자동화된 격리(Containment)** 설계가 핵심입니다.

---

## 1. AWS 핵심 위협 탐지 및 보안 상태 관리 서비스

`SCS-C03`에서는 시나리오에 따라 **어떤 탐지 서비스가 적합한지** 정확히 매핑할 수 있어야 합니다.

| AWS 서비스 | 핵심 역할 | 주요 입력 데이터 / 대상 | 대표 유스케이스 |
| :--- | :--- | :--- | :--- |
| **Amazon GuardDuty** | ML·위협 인텔리전스 기반 **실시간 위협 탐지** | CloudTrail(관리/데이터), VPC Flow, DNS, S3, EKS, ECS/EC2 Runtime, RDS, Lambda | 암호화폐 채굴, 비정상 API 호출, 리버스 셸, S3 악성코드 탐지 |
| **AWS Security Hub** | 중앙 **CSPM 통합** 및 규정 준수 평가 | GuardDuty, Inspector, Macie, Firewall Manager, Config (ASFF 형식) | 멀티 계정 경보 단일 창 집계, CIS/FSBP/PCI-DSS 준수율 점검 |
| **Amazon Detective** | 경보의 **근본 원인(RCA) 그래프 조사** | CloudTrail, VPC Flow, GuardDuty Finding, EKS Audit | 침해된 IAM Role의 연쇄 API 호출 및 통신 IP 타임라인 추적 |
| **Amazon Inspector** | 지속적 **취약점(CVE) 및 네트워크 노출 스캔** | EC2(SSM Agent 또는 Agentless), ECR 컨테이너 이미지, Lambda 함수 | Log4j 등 OS/패키지 CVE 탐지, 외부 노출 포트 검사 |
| **Amazon Macie** | ML·패턴 매칭 기반 **민감정보(PII) 식별** | Amazon S3 버킷 객체 및 버킷 보안 태세 | 주민번호/신용카드 번호 노출 탐지, 퍼블릭/비암호화 버킷 식별 |

### GuardDuty 최신 보호 기능 (`SCS-C03` 빈출)
- **Runtime Monitoring (EC2 / ECS / EKS)**: 경량 보안 에이전트(eBPF 기반)를 통해 OS/컨테이너 내부의 프로세스 실행, 파일 접근, 권한 상승(Privilege Escalation)을 실시간 탐지합니다.
- **Malware Protection for S3**: 외부에서 S3 버킷에 객체가 업로드될 때 자동으로 악성코드를 스캔하고 태그(`GuardDutyMalwareScanStatus`)를 부착하여 EventBridge로 격리합니다.
- **RDS Protection / Lambda Protection**: RDS Aurora/PostgreSQL/MySQL의 비정상 로그인 시도 및 Lambda 함수의 악성 외부 IP 통신을 탐지합니다.

> **🎯 실전/시험 함정 — GuardDuty vs Inspector vs Macie**
> - **OS 패키지 CVE 취약점** 스캔은 GuardDuty가 아니라 **Amazon Inspector**의 역할입니다. (단, GuardDuty Malware Protection은 **악성코드/바이러스** 스캔에 사용)
> - **S3 버킷 내 PII(신용카드/개인정보)** 탐지는 **Amazon Macie**, **S3 API 비정상 접근/랜섬웨어 행위** 탐지는 **GuardDuty S3 Protection**입니다.
> - **Security Hub**는 자체적으로 위협을 탐지하는 엔진이 아니라, 타 서비스 Finding을 **ASFF(AWS Security Finding Format)**로 정규화·집계하고 **Config 기반 보안 표준(FSBP, CIS)**을 평가하는 허브입니다.

---

## 2. 중앙 로깅 및 감사 아키텍처 (CloudTrail & Flow Logs)

### AWS CloudTrail vs CloudTrail Lake
- **CloudTrail Trail (Organization Trail)**: 조직 전체 계정의 관리 이벤트(Management Events) 및 선택적 데이터 이벤트(S3 객체, Lambda 호출)를 중앙 **Log Archive 계정의 S3 버킷**으로 전송합니다.
  - **Log File Integrity Validation**: 로그 파일이 생성 후 변조되지 않았음을 검증하기 위해 **SHA-256 해시**와 **RSA 디지털 서명**을 Digest 파일로 생성합니다.
  - **CloudTrail Insights**: 비정상적인 API 호출 급증(Write API 스파이크, 에러율 급증)을 자동 탐지합니다.
- **CloudTrail Lake**: S3로 로그를 보내고 Athena 테이블을 수동 구축할 필요 없이, 변경 불가능한(Immutable) 매니지드 데이터 레이크에 최대 **7~10년** 보관하며 **직접 SQL 쿼리**를 실행할 수 있습니다.

### VPC Flow Logs & Route 53 Resolver Query Logs
- **VPC Flow Logs**: ENI/서브넷/VPC 단위의 IP 트래픽 메타데이터(ACCEPT/REJECT)를 수집합니다. **패킷 페이로드(L7 데이터)는 기록되지 않습니다.**
- **Route 53 Resolver Query Logs**: VPC 내부 리소스(EC2 등)가 질의한 DNS 도메인 기록을 수집하여 C2(Command & Control) 도메인 통신이나 DNS 터널링을 추적합니다.

---

## 3. 자동화된 사고 대응(Incident Response) 아키텍처

AWS 사고 대응 수명주기는 **준비(Preparation) → 탐지 및 분석(Detection & Analysis) → 격리, 근절 및 복구(Containment, Eradication & Recovery) → 사후 활동(Post-Incident Activity)** 순으로 진행됩니다.

### 패턴 A: EventBridge + Lambda / SSM Automation 자동 격리
GuardDuty 또는 Security Hub의 고위험 Finding 발생 시 사람의 개입 없이 즉시 격리합니다.

```json
{
  "source": ["aws.guardduty"],
  "detail-type": ["GuardDuty Finding"],
  "detail": {
    "severity": [{ "numeric": [">=", 7.0] }],
    "type": [{ "prefix": "CryptoCurrency:EC2/" }]
  }
}
```

### 패턴 B: 침해된 EC2 인스턴스 포렌식 및 격리 절차
공격자가 침투한 EC2 인스턴스를 **즉시 종료(Terminate)하면 휘발성 메모리와 디스크 증거가 소실**되므로 아래 순서를 반드시 준수해야 합니다.

1. **네트워크 격리 (Containment)**: 인스턴스에 인바운드/아웃바운드 규칙이 모두 비어 있는 **격리 전용 Security Group(`sg-isolation`)**을 연결합니다. (기존 SG 제거)
2. **Auto Scaling 분리**: 인스턴스가 ASG 소속이라면 `DetachInstances`로 분리하여 헬스 체크 실패로 인스턴스가 자동 종료되는 것을 방지하고, **Termination Protection**을 활성화합니다.
3. **인스턴스 프로필 권한 회수**: 연결된 IAM Role의 세션을 무효화하거나 역할을 분리합니다.
4. **포렌식 스냅샷 및 메모리 덤프**: EBS 볼륨의 스냅샷을 생성하여 전용 **Forensics 계정**으로 복사(KMS 키 공유 필요)하고, 필요 시 SSM Run Command로 메모리 덤프를 S3에 저장합니다.

```bash
# 1. 침해된 EC2를 격리용 보안 그룹으로 교체 (기존 트래픽 즉시 차단)
aws ec2 modify-instance-attribute \
  --instance-id i-0abc123def4567890 \
  --groups sg-isolation-empty

# 2. EBS 볼륨 스냅샷 생성 (포렌식 보존)
aws ec2 create-snapshot \
  --volume-id vol-0123456789abcdef0 \
  --description "Forensic snapshot for incident INC-2026-001"
```

### 패턴 C: 유출된 IAM 자격 증명(Access Key / Role) 대응
1. **IAM User Access Key 유출**: 해당 액세스 키를 즉시 `Inactive`로 변경하거나 삭제(`delete-access-key`)합니다.
2. **임시 자격 증명(STS Role) 유출**: 역할의 권한을 제거해도 **이미 발급된 STS 토큰은 만료 전까지 유효**합니다. 따라서 반드시 **`AWSRevokeOlderSessions`** 인라인 정책(`aws:TokenIssueTime` 조건)을 역할에 연결하여 기존 발급 세션을 일괄 무효화해야 합니다.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Deny",
      "Action": "*",
      "Resource": "*",
      "Condition": {
        "DateLessThan": {
          "aws:TokenIssueTime": "2026-12-17T06:00:00Z"
        }
      }
    }
  ]
}
```

> **🎯 실전/시험 함정 — EC2 격리 시 NACL vs Security Group & 포렌식**
> - 단일 침해 EC2를 격리할 때 **NACL을 수정하면 같은 서브넷의 정상 EC2까지 모두 차단**됩니다. 반드시 **ENI/인스턴스 단위의 Security Group 교체**를 선택해야 합니다.
> - 단, Security Group은 **Stateful**이므로 기존에 이미 수립된 아웃바운드 연결이 있다면, 아웃바운드 규칙 제거와 함께 NACL의 명시적 `DENY` 또는 **Network Firewall/인스턴스 중지(Stop)** 전 스냅샷을 고려해야 합니다. (단, Stop 시 Instance Store 및 RAM 휘발성 데이터는 소실됨!)

> **🎯 실전/시험 함정 — IAM Role 세션 무효화**
> - 시험에서 "IAM Role의 임시 자격 증명이 탈취되었다. 기존 세션을 즉시 무효화하는 방법은?"이 나오면 **IAM Role 삭제나 정책 수정만으로는 기존 유효 시간 내 토큰이 살아있으므로**, 반드시 **`aws:TokenIssueTime` 조건을 사용한 Explicit Deny 정책 연결**을 골라야 합니다.


---

## 5. 실전 SecOps Lab: 침해 대응(IR) 자동 격리 플레이북 & KMS Key Policy

```json
// 1. KMS Key Policy: Root 계정 권한 위임 + Key Admin과 Key User 직무 분리 (SoD)
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "EnableIAMUserPermissions",
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::123456789012:root" },
      "Action": "kms:*",
      "Resource": "*"
    },
    {
      "Sid": "AllowKeyUsageOnlyViaS3InRegion",
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::123456789012:role/AppRole" },
      "Action": ["kms:Decrypt", "kms:GenerateDataKey*"],
      "Resource": "*",
      "Condition": {
        "StringEquals": {
          "kms:ViaService": "s3.ap-northeast-2.amazonaws.com"
        }
      }
    }
  ]
}
```

### 침해 의심 EC2 인스턴스 자동 격리 5단계 (GuardDuty → EventBridge → SSM Automation)
1. **탐지**: GuardDuty `CryptoCurrency:EC2/BitcoinTool.B!DNS` 경보 발생 → EventBridge 트리거.
2. **네트워크 격리**: 인스턴스의 Security Group을 인바운드/아웃바운드 `0.0.0.0/0` 모두 차단된 **Quarantine SG**로 교체(인스턴스를 종료하면 메모리 휘발성 증거가 사라지므로 **절대 Terminate 금지!**).
3. **증거 보전**: EBS 스냅샷 생성 및 별도 Forensic 보안 계정으로 암호화 복사.
4. **자격증명 무효화**: 연결된 IAM Instance Profile 분리 + `aws:TokenIssueTime` 기반 기존 STS 세션 일괄 폐기(`AWSRevokeOlderSessions`).
5. **메모리 덤프 & 분석**: SSM Run Command(네트워크 격리 전 VPC Endpoint 경유) 또는 포렌식 VPC에서 디스크/메모리 분석 수행.


---

## 6. 실전 SCS-C02 탐지·사고 대응 심화: GuardDuty · Inspector · Detective · Security Hub 통합 플레이북

### 6.1 위협 탐지 5대 서비스 역할 경계 & 시험 오답 함정
| 서비스 | 분석 데이터 소스 | 탐지 대상 | 시험 핵심 함정 |
| :--- | :--- | :--- | :--- |
| **Amazon GuardDuty** | CloudTrail, VPC Flow Logs, DNS Logs, EKS Audit, S3 Data, RDS Login | **실시간 악성 행위·침해 징후** (암호화폐 채굴, C2 통신, 비정상 IAM 호출) | 에이전트 설치 불필요 (단, EKS Runtime/EC2 Runtime Monitoring은 선택적 에이전트 활용) |
| **Amazon Inspector** | EC2 SSM Agent/에이전트리스 스냅샷, ECR 이미지, Lambda 코드 | **알려진 CVE 취약점 & 네트워크 도달 가능성** | 실시간 침입 탐지(IDS)가 아니라 **취약점 스캐닝(Vulnerability Management)** 도구! |
| **Amazon Detective** | GuardDuty + CloudTrail + VPC Flow Logs 자동 수집·그래프화 | **근본 원인(Root Cause) 시각화 조사** | 알람을 생성하는 도구가 아니라 GuardDuty 경보 발생 후 **사후 포렌식/상관분석 도구**! |
| **Amazon Macie** | S3 버킷 메타데이터 및 객체 샘플링/전체 스캔 | **PII(주민번호·카드·비밀키) 노출** 및 퍼블릭/비암호화 버킷 | RDS/DynamoDB 내부 데이터는 스캔하지 않음 (**S3 전용!**) |
| **AWS Security Hub** | GuardDuty, Inspector, Macie, Config, Firewall Manager, 서드파티 | **전사 보안 태세(CSPM) 통합 점수 & ASFF 정규화** | 자체 스캔 엔진이 아니라 **여러 보안 도구의 Finding 집계 허브** |

### 6.2 EC2/IAM 자격증명 유출(Credential Exfiltration) 자동 대응 Step Functions 런북
1. GuardDuty가 `UnauthorizedAccess:IAMUser/InstanceCredentialExfiltration.OutsideAWS` 탐지 (EC2 IMDS에서 탈취된 임시 자격증명이 외부 IP에서 사용됨!).
2. EventBridge → Step Functions / Lambda 트리거:
   - ① 해당 IAM Role에 **`AWSRevokeOlderSessions` 인라인 거부 정책**(`aws:TokenIssueTime < 현재시각`) 즉시 부착해 탈취된 토큰 무효화.
   - ② EC2 인스턴스의 Security Group을 **Quarantine SG** 로 교체.
   - ③ **IMDSv2 강제 (`HttpTokens: required`)** 로 재발 방지.
   - ④ EBS 스냅샷 생성 및 Forensic 계정으로 복사.

---

## 7. 멀티 계정 GuardDuty 위임 아키텍처 & 확장 보호 이벤트 패턴

### 7.1 AWS Organizations 기반 GuardDuty 위임 관리자(Delegated Administrator) 구성
대규모 멀티 계정 환경에서는 Management Account가 아닌 **Security Tooling 계정**을 Delegated Administrator로 지정하여 모든 멤버 계정의 위협 탐지를 중앙 집중화합니다.

1. **초기 위임 및 자동 활성화(`AutoEnableOrganizationMembers`)**: 조직에 신규 계정이 편입되는 즉시 GuardDuty가 활성화되며, **EKS Audit/Runtime Monitoring, S3 Protection, Malware Protection for S3, RDS Protection, Lambda Protection** 보호 플랜을 조직 차원에서 일괄 제어합니다.
2. **Suppression Rules(억제 규칙) & Threat Intelligence Sets**: 정상적인 취약점 스캐너 IP나 특정 테스트 계정에서 발생하는 반복 오탐을 필터링하기 위해 `AutoArchive` 조건을 설정하고, 자체 수집한 IOC(악성 IP/도메인)를 S3에 업로드해 `ThreatIntelSet`으로 등록합니다.

```bash
# 1. Security Tooling 계정(111122223333)을 GuardDuty 위임 관리자로 지정 (Management Account에서 실행)
aws guardduty enable-organization-admin-account --admin-account-id 111122223333

# 2. 위임 관리자 계정에서 조직 전체 신규 멤버 자동 활성화 및 확장 보호 기능(Runtime/RDS/Lambda) 일괄 활성화
aws guardduty update-organization-configuration \
  --detector-id 12abc34d567e8fa901bc2d34e56789f0 \
  --auto-enable-organization-members ALL \
  --features '[
    {"Name": "S3_DATA_EVENTS", "AutoEnable": "ALL"},
    {"Name": "EKS_AUDIT_LOGS", "AutoEnable": "ALL"},
    {"Name": "RUNTIME_MONITORING", "AutoEnable": "ALL", "AdditionalConfiguration": [{"Name": "EKS_ADDON_MANAGEMENT", "AutoEnable": "ALL"}, {"Name": "ECS_FARGATE_AGENT_MANAGEMENT", "AutoEnable": "ALL"}]},
    {"Name": "RDS_LOGIN_EVENTS", "AutoEnable": "ALL"},
    {"Name": "LAMBDA_NETWORK_LOGS", "AutoEnable": "ALL"}
  ]'
```

### 7.2 GuardDuty Malware Protection for S3 & Runtime/RDS EventBridge 패턴
S3에 악성 파일이 업로드되거나 컨테이너(EKS/ECS)에서 리버스 셸/권한 상승이 발생하면 EventBridge 규칙이 즉시 격리 워크플로우를 실행해야 합니다.

```json
{
  "source": ["aws.guardduty"],
  "detail-type": [
    "GuardDuty Finding",
    "GuardDuty Malware Protection Object Scan Result"
  ],
  "detail": {
    "severity": [{ "numeric": [">=", 7.0] }],
    "type": [
      { "prefix": "Execution:Runtime/" },
      { "prefix": "PrivilegeEscalation:Runtime/" },
      { "prefix": "CredentialAccess:RDS/" },
      { "prefix": "Object:S3/MaliciousFile" }
    ]
  }
}
```
> **S3 Malware Protection 자동 격리 패턴**: 버킷에 태그(`GuardDutyMalwareScanStatus = THREATS_FOUND`)가 부착되면 S3 버킷 정책에서 해당 태그가 붙은 객체에 대한 `s3:GetObject`를 명시적으로 `Deny`하거나, EventBridge가 Lambda를 호출해 객체를 격리 버킷(Quarantine Bucket)으로 이동시킵니다.

---

## 8. Security Hub ASFF 스키마, Custom Insights 및 자동 교정(Remediation)

### 8.1 ASFF(AWS Security Finding Format) 구조 해부
Security Hub로 유입되는 모든 경보는 표준 JSON 스키마인 **ASFF**로 정규화됩니다. 자동화 룰과 EventBridge 라우팅을 설계할 때 핵심 필드를 정확히 파악해야 합니다.

```json
{
  "SchemaVersion": "2018-10-08",
  "Id": "arn:aws:securityhub:ap-northeast-2:222233334444:finding/1234",
  "ProductArn": "arn:aws:securityhub:ap-northeast-2::product/aws/guardduty",
  "AwsAccountId": "222233334444",
  "Types": ["TTPs/Initial Access/UnauthorizedAccess:IAMUser-InstanceCredentialExfiltration.OutsideAWS"],
  "Severity": { "Label": "HIGH", "Normalized": 70 },
  "Compliance": { "Status": "FAILED" },
  "Workflow": { "Status": "NEW" },
  "RecordState": "ACTIVE",
  "Resources": [
    {
      "Type": "AwsIamRole",
      "Id": "arn:aws:iam::222233334444:role/EC2AppRole",
      "Tags": { "Env": "Prod", "Owner": "Platform" }
    }
  ]
}
```

### 8.2 Custom Insights · Automation Rules · Step Functions/SSM 자동 교정
1. **Cross-Region Aggregation**: `Finding Aggregator`를 통해 모든 리전의 Security Hub 결과를 단일 홈 리전(예: `ap-northeast-2`)으로 집중시킨 뒤, **Custom Insights**(`GroupByAttribute: ResourceId` 또는 `AwsAccountId`)로 공격이 집중된 계정/리소스를 즉시 식별합니다.
2. **Automation Rules vs Custom Actions**:
   - **Automation Rules**: 이벤트 수신 시 조건(`Severity.Label == "LOW"` AND `ResourceTags["Env"] == "Sandbox"`)에 따라 `Workflow.Status`를 `SUPPRESSED`로 변경하거나 심각도를 상향(`Prod` 태그 시 `CRITICAL`)하는 코드리스 규칙입니다.
   - **Custom Actions**: 보안 분석가가 콘솔에서 특정 Finding을 선택해 수동으로 격리 플레이북을 실행할 때 EventBridge에 `Security Hub Findings - Custom Action` 이벤트를 발행합니다.
3. **자동 교정 런북(EventBridge → Step Functions / SSM Automation)**:
   - `EventBridge`가 `Security Hub Findings - Imported` 이벤트(`Workflow.Status == "NEW"`, `Compliance.Status == "FAILED"`)를 수신합니다.
   - **Step Functions** 또는 **AWS Systems Manager Automation(`AWS-DisablePublicAccessForS3Bucket` 등)**이 대상 계정의 Cross-Account 교정 Role을 `sts:AssumeRole`로 수임하여 리소스를 교정하고, 완료 후 `securityhub:BatchUpdateFindings` API를 호출해 `Workflow.Status`를 `RESOLVED`로 갱신합니다.

---

## 9. Amazon Detective 행동 그래프(Behavior Graph) 조사 및 포렌식 쿼리

### 9.1 Amazon Detective 근본 원인 분석(RCA) 워크플로우
GuardDuty나 Security Hub에서 경보가 발생했을 때 "공격자가 처음 어떻게 들어왔고(Initial Access), 이후 어떤 리소스로 수평 이동(Lateral Movement)했는가"를 추적하기 위해 Detective의 **Behavior Graph**를 사용합니다.

1. **Scope Time(조사 시간 창) 설정**: GuardDuty Finding 발생 시점을 기준으로 전후 맥락(예: 최초 의심 API 호출 24시간 전~현재)을 Scope Time으로 지정합니다.
2. **Entity Profile 전환 추적**:
   - **IAM Role / User Profile**: 침해된 역할이 호출한 API 성공/실패 비율, 평소 사용하지 않던 리전·IP·User-Agent(`kali`, `boto3` 등) 급증 여부(`Newly Observed Geolocations/ASNs`)를 확인합니다.
   - **EC2 Instance Profile**: **VPC Flow Volume** 차트에서 비정상적인 대량 아웃바운드 전송(Data Exfiltration) 또는 특정 포트 스캐닝 스파이크를 시간축으로 대조합니다.
   - **EKS Audit Finding Group**: Kubernetes Pod에서 `exec` 진입 후 `ClusterRoleBinding` 생성 등 연관 Finding들을 하나의 **Finding Group**으로 묶어 공격 킬체인 전체를 재구성합니다.

### 9.2 CloudTrail Lake SQL 포렌식 쿼리 & 무결성 검증
S3 + Athena 파티션 구성 없이 **CloudTrail Lake Event Data Store(EDS)**에 직접 Presto SQL을 실행해 침해 흔적을 추적합니다.

```sql
-- 1. 특정 시간대 외부 IP에서 IAM 자격증명으로 권한 상승/백도어 생성 시도 탐지
SELECT
    eventTime,
    awsRegion,
    userIdentity.arn AS actor_arn,
    sourceIPAddress,
    userAgent,
    eventSource,
    eventName,
    errorCode,
    requestParameters
FROM <EVENT_DATA_STORE_ID>
WHERE eventTime BETWEEN '2026-12-17 00:00:00' AND '2026-12-17 12:00:00'
  AND eventName IN (
    'CreateAccessKey', 'AttachUserPolicy', 'AttachRolePolicy',
    'PutRolePolicy', 'CreateUser', 'UpdateAssumeRolePolicy',
    'ConsoleLogin', 'StopLogging', 'DeleteTrail'
  )
ORDER BY eventTime DESC;

-- 2. S3 대량 객체 다운로드(유출 의심) 상위 호출자 집계 (Data Events 활성화 시)
SELECT
    userIdentity.arn,
    sourceIPAddress,
    COUNT(*) AS get_count
FROM <EVENT_DATA_STORE_ID>
WHERE eventSource = 's3.amazonaws.com'
  AND eventName = 'GetObject'
  AND eventTime >= '2026-12-17 00:00:00'
GROUP BY userIdentity.arn, sourceIPAddress
HAVING COUNT(*) > 500
ORDER BY get_count DESC;
```

법적 증거 제출(Chain of Custody)을 위해 기존 CloudTrail S3 로그가 위변조되지 않았는지 Digest 파일의 SHA-256 해시와 RSA 서명을 검증해야 합니다.

```bash
# CloudTrail 로그 무결성 검증 (지정 기간 내 삭제·변조된 로그 파일이 있으면 INVALID 출력)
aws cloudtrail validate-logs \
  --trail-arn arn:aws:cloudtrail:ap-northeast-2:111122223333:trail/OrgSecurityTrail \
  --start-time 2026-12-17T00:00:00Z \
  --end-time 2026-12-17T12:00:00Z \
  --verbose
```

---

## 10. 심화 침해 대응 플레이북: 메모리 캡처 · 포렌식 계정 이관 · S3 랜섬웨어 복구

### 10.1 무중단 메모리 캡처 및 Cross-Account 암호화 스냅샷 이관
침해된 EC2의 RAM에는 파일리스 악성코드, 평문 C2 명령, 복호화 키가 남아 있으므로 **인스턴스를 중지(Stop)하거나 종료(Terminate)하기 전에** 메모리와 디스크를 확보해야 합니다.

1. **격리 이전/특수 엔드포인트 경유 메모리 수집**:
   - 격리용 Security Group 적용 시에도 **SSM Interface Endpoints(`ssm`, `ssmmessages`, `ec2messages`) 및 S3 Gateway Endpoint**로 향하는 443 아웃바운드만 제한적으로 허용하는 전용 `sg-forensic-quarantine`을 사용하면, 외부 인터넷 차단 상태에서도 SSM Run Command로 **AVML** 또는 **LiME**을 실행해 RAM 덤프를 포렌식 S3 버킷으로 직접 전송할 수 있습니다.
2. **EBS 스냅샷 Cross-Account 이관(KMS 암호화 고려)**:
   - EBS 볼륨이 **AWS Managed Key(`aws/ebs`)**로 암호화된 경우 타 계정(Forensics 계정)과 직접 공유가 불가능합니다.
   - 반드시 원본 계정에서 스냅샷 생성 → **Customer Managed Key(CMK)**로 `copy-snapshot` 재암호화 → CMK Key Policy에 Forensics 계정의 `kms:CreateGrant`, `kms:Decrypt` 허용 → `modify-snapshot-attribute`로 공유 순서를 밟아야 합니다.

```bash
# 1. AWS Managed Key 볼륨의 스냅샷을 CMK로 재암호화 복사 (타 계정 공유 전 필수 단계)
aws ec2 copy-snapshot \
  --source-region ap-northeast-2 \
  --source-snapshot-id snap-0123456789abcdef0 \
  --encrypted \
  --kms-key-id arn:aws:kms:ap-northeast-2:222233334444:key/mrk-forensic-cmk \
  --description "Re-encrypted with CMK for Forensics account sharing"

# 2. 재암호화된 스냅샷을 Forensics 계정(999988887777)에 공유
aws ec2 modify-snapshot-attribute \
  --snapshot-id snap-0fedcba9876543210 \
  --attribute createVolumePermission \
  --operation-type add \
  --user-ids 999988887777
```

### 10.2 S3 랜섬웨어(무단 암호화·대량 삭제) 대응 및 복구 절차
공격자가 탈취한 IAM 자격 증명으로 S3 버킷 객체를 자신의 KMS 키로 덮어쓰거나(`PutObject` / `CopyObject`) 대량 삭제(`DeleteObject`)하는 시나리오가 자주 출제됩니다.

1. **즉시 차단 (Containment)**:
   - 탈취된 IAM Role에는 `AWSRevokeOlderSessions`(`aws:TokenIssueTime`)를 연결하고, IAM User의 Access Key는 즉시 비활성화합니다.
   - S3 버킷 정책에 **조직 외부 KMS 키(`kms:KeyId`) 사용을 거부**하거나, 사건 조사 중 쓰기 작업(`s3:PutObject`, `s3:DeleteObject`)을 임시 차단하는 Explicit Deny를 적용합니다.
2. **S3 Versioning & Object Lock 기반 복구**:
   - **Object Lock(Compliance Mode)**이 켜져 있었다면 공격자조차 보존 기간 내 기존 버전을 영구 삭제(`DeleteObject` with `VersionId`)할 수 없습니다.
   - **S3 Versioning**이 활성화된 경우 `DeleteObject`는 실제 객체를 지우지 않고 **Delete Marker**만 추가합니다. 따라서 공격 시점 이후 생성된 Delete Marker 또는 공격자가 덮어쓴 악성 최신 버전을 제거하면 직전 정상 버전으로 즉시 복원됩니다.
   - 수백만 개 객체의 대량 복구는 **S3 Batch Operations** 또는 **S3 Inventory + Lambda**로 Delete Marker를 일괄 삭제합니다.

> **🎯 실전/시험 함정 — 사고 대응(IR) 고난도 오답 패턴 4선**
> 1. **CloudTrail 로깅이 비활성화되었을 때 과거 API 추적이 가능한가?**: GuardDuty는 자체 백엔드 스트림으로 동작하지만, **CloudTrail이 꺼져 있던 시간대의 감사 로그 자체는 복구 불가**입니다. 따라서 Organization Trail에 `StopLogging`/`DeleteTrail`을 차단하는 **SCP**를 사전에 걸어두는 것이 Preparation 단계의 핵심입니다.
> 2. **EBS 암호화 볼륨 스냅샷 공유 실패**: 스냅샷을 `aws/ebs` 기본 키로 암호화해둔 상태에서 Forensics 계정에 `modify-snapshot-attribute`를 호출하면 실패합니다. 반드시 **CMK로 복사(재암호화)** 후 CMK 권한을 함께 부여해야 합니다.
> 3. **Stateful Security Group의 함정**: 침해된 EC2의 SG에서 아웃바운드 규칙을 삭제해도, **삭제 직전 이미 수립되어 있던 TCP 세션(예: 공격자 C2와 연결된 리버스 셸)**은 Stateful 추적 테이블에 남아 잠시 유지될 수 있습니다. 즉시 연결을 끊으려면 **SG 자체를 완전히 교체(Replace)**하거나 NACL에 명시적 `Deny`를 추가해야 합니다.
> 4. **Amazon Detective 사전 활성화 함정**: 침해 사고가 **이미 발생한 뒤**에 Amazon Detective를 처음 활성화하면 과거 30일 전 CloudTrail/VPC Flow 로그를 소급해 그래프를 그려주지 않습니다. Detective는 활성화 시점 이후 데이터만 수집·상관분석합니다.



---

## 11. CloudTrail Lake SQL 포렌식 쿼리 · CloudWatch Logs Metric Filter & Amazon Macie 자동 분류 Lab

실제 보안 사고 대응(IR)과 SCS-C02/SCS-C03 시험에서는 단순히 "CloudTrail을 활성화한다" 수준이 아니라, **수십억 건의 이벤트 중에서 공격자의 흔적을 SQL로 추출하고, 실시간 알람과 민감 데이터 유출 차단을 자동화하는 구체적 구현**을 묻습니다.

### 11.1 CloudTrail Lake SQL 위협 헌팅(Threat Hunting) 실전 쿼리 3선

CloudTrail Lake는 S3 + Athena 파이프라인을 별도로 구축하지 않고도 불변(Immutable) 이벤트 데이터 스토어에 대해 SQL을 직접 실행합니다.

```sql
-- 1. 단기간 내 다수 AccessDenied 발생 주체 탐색 (권한 정찰 / Enumeration 탐지)
SELECT
    userIdentity.arn AS principal_arn,
    sourceIPAddress,
    eventSource,
    eventName,
    COUNT(*) AS denied_count
FROM <EVENT_DATA_STORE_ID>
WHERE eventTime >= TIMESTAMP '2026-01-01 00:00:00'
  AND errorCode IN ('AccessDenied', 'UnauthorizedOperation', 'Client.UnauthorizedOperation')
GROUP BY 1, 2, 3, 4
HAVING COUNT(*) > 25
ORDER BY denied_count DESC;

-- 2. CloudTrail 로깅 방해 시도 (StopLogging / DeleteTrail / UpdateTrail) 즉시 추적
SELECT
    eventTime,
    awsRegion,
    userIdentity.principalId,
    userIdentity.sessionContext.sessionIssuer.arn AS role_arn,
    sourceIPAddress,
    eventName,
    requestParameters
FROM <EVENT_DATA_STORE_ID>
WHERE eventSource = 'cloudtrail.amazonaws.com'
  AND eventName IN ('StopLogging', 'DeleteTrail', 'UpdateTrail', 'PutEventSelectors')
ORDER BY eventTime DESC;

-- 3. 루트(Root) 계정 사용 및 콘솔 로그인 MFA 미사용 의심 세션 감사
SELECT
    eventTime,
    userIdentity.type,
    sourceIPAddress,
    userAgent,
    additionalEventData
FROM <EVENT_DATA_STORE_ID>
WHERE userIdentity.type = 'Root'
   OR (eventName = 'ConsoleLogin'
       AND json_extract_scalar(additionalEventData, '$.MFAUsed') = 'No');
```

### 11.2 CloudWatch Logs Metric Filter + Amazon Macie 민감 데이터 자동 격리 Lab

* **실시간 경보 아키텍처**: CloudTrail → CloudWatch Logs Log Group → **Metric Filter** (CIS Benchmark 14대 필수 알람: Root 로그인, IAM 정책 변경, S3 버킷 정책 변경, KMS 키 비활성화 예약, Security Group 변경 등) → CloudWatch Alarm → SNS/EventBridge.
* **Amazon Macie S3 자동 분류 및 격리 패턴**:
  1. 조직의 위임 관리자(Delegated Administrator) 계정에서 **Macie Automated Sensitive Data Discovery** 활성화 (전체 S3 버킷 샘플링 비용 최적화).
  2. Macie가 퍼블릭/외부 공유 버킷에서 주민등록번호·신용카드·AWS Secret Key(`SensitiveData:S3Object/Credentials`) 탐지 시 EventBridge로 `Macie Finding` 이벤트 발행.
  3. EventBridge Rule이 Lambda를 트리거하여 **해당 버킷에 즉시 `PutBucketPublicAccessBlock` 적용** 또는 문제 객체에 `quarantine=true` 태그를 붙여 ABAC 정책으로 일반 사용자 접근을 즉시 차단합니다.

---

## 12. AWS Config Conformance Packs · Systems Manager Automation 자동 교정(Auto-Remediation) Lab

탐지(Detection)에서 그치지 않고 규정을 위반한 리소스를 몇 초 내에 원상 복구하는 **자동 교정(Auto-Remediation)** 파이프라인은 SecOps 도메인의 단골 출제 아키텍처입니다.

### 12.1 Config + SSM Automation 엔드투엔드 설정 CLI & IAM 위임 구조

```bash
# 1. Config Rule에 자동 교정(SSM Automation Runbook) 연결
aws configservice put-remediation-configurations \
  --remediation-configurations '[
    {
      "ConfigRuleName": "s3-bucket-public-read-prohibited",
      "TargetType": "SSM_DOCUMENT",
      "TargetId": "AWS-DisableS3BucketPublicReadWrite",
      "TargetVersion": "1",
      "Parameters": {
        "S3BucketName": {
          "ResourceValue": { "Value": "RESOURCE_ID" }
        },
        "AutomationAssumeRole": {
          "StaticValue": { "Values": ["arn:aws:iam::111122223333:role/SSMConfigRemediationRole"] }
        }
      },
      "Automatic": true,
      "MaximumAutomaticAttempts": 3,
      "RetryAttemptSeconds": 60
    }
  ]'
```

* **핵심 시험 포인트**:
  1. **IAM Role 권한 분리**: `SSMConfigRemediationRole`은 `ssm.amazonaws.com`을 Trust Policy의 Principal로 두고 실제 S3 차단(`s3:PutBucketPublicAccessBlock`) 권한을 가지며, Config 서비스 역할에는 이 Role에 대한 `iam:PassRole`이 허용되어야 합니다.
  2. **Conformance Packs**: 여러 개의 Config Rule과 Remediation 정의를 **단일 YAML 템플릿**으로 묶어 AWS Organizations 전체 계정에 일괄 배포할 때 사용합니다 (`aws configservice put-organization-conformance-pack`).
  3. **무한 루프 및 파괴적 변경 방지**: 프로덕션 DB 암호화 미적용처럼 즉시 교정이 서비스 중단을 유발하는 항목은 `Automatic: false`(수동 승인 후 교정) 또는 Step Functions + Slack 승인 워크플로우를 거치도록 설계합니다.

---

## 13. 컨테이너(EKS/ECS) · Lambda 서버리스 침해 대응(IR) & GuardDuty Runtime Monitoring 심화

현대 클라우드 워크로드는 EC2 중심에서 EKS(컨테이너)와 Lambda(서버리스)로 이동했으며, SCS-C03에서는 이들의 휘발성 환경에 특화된 격리 및 포렌식 기법을 묻습니다.

### 13.1 EKS / ECS 및 Lambda 침해 대응 플레이북 비교

| 워크로드 유형 | 탐지 신호 (GuardDuty / CloudTrail) | 즉각 격리(Containment) 조치 | 포렌식 증거 확보 & 근본 교정 |
| :--- | :--- | :--- | :--- |
| **Amazon EKS (Kubernetes)** | `Execution:Runtime/ReverseShell`, `PrivilegeEscalation:Kubernetes/PrivilegedContainer` | ① Pod를 즉시 삭제(`kubectl delete`)하면 메모리/파일시스템 증거가 소실되므로 먼저 **격리 NetworkPolicy** 적용(Ingress/Egress All Deny) 및 **Pod 레이블 분리**(Service 엔드포인트에서 제외)<br>② 해당 워커 노드를 `kubectl cordon` 처리 | ① `kubectl logs`, `kubectl exec`로 실행 중 프로세스/네트워크 소켓·컨테이너 오버레이 파일시스템 덤프<br>② EKS Control Plane Audit Logs를 CloudWatch에서 분석<br>③ Pod IAM Role(`IRSA`/`Pod Identity`) 세션 무효화 |
| **AWS Lambda** | `UnauthorizedAccess:IAMUser/InstanceCredentialExfiltration.InsideAWS`, 비정상 아웃바운드 호출 | ① **함수 삭제 금지!** 대신 `ReservedConcurrentExecutions`를 **`0`** 으로 설정해 즉시 모든 실행 중단(`throttling`)<br>② Lambda Execution Role에 `AWSRevokeOlderSessions` 또는 Deny 정책 부착 | ① CloudWatch Logs, X-Ray 트레이스, Lambda 버전/레이어 해시 및 환경변수(탈취된 시크릿 확인) 점검<br>② VPC 연결 Lambda라면 VPC Flow Logs로 외부 C2 통신 IP 추출 |
| **Amazon ECS (Fargate)** | `RuntimeMonitoring`의 `CryptoCurrency` 또는 컨테이너 탈출 시도 | ① Task의 Security Group을 격리 SG로 교체 (Fargate ENI 변경) 또는 ECS Service Desired Count 축소 전 로그/아티팩트 확보 | ① Fargate는 호스트 OS 접근 불가 → FireLens/CloudWatch Logs, VPC Flow Logs, ECR 이미지 취약점(Inspector) 스캔 결과로 원인 규명 |

```bash
# 침해 의심 Lambda 함수를 삭제하지 않고 즉시 실행만 전면 차단 (Reserved Concurrency = 0)
aws lambda put-function-concurrency \
  --function-name compromised-payment-processor \
  --reserved-concurrent-executions 0
```

---

## 14. Domain 1 실전 SCS-C02/SCS-C03 고난도 트랩 및 아키텍처 판별 8선

1. **EventBridge 리전 범위 함정**: AWS EventBridge는 **리전(Region) 단위 서비스**입니다. `us-east-1`에서 발생한 GuardDuty/IAM 이벤트(참고: IAM 글로벌 이벤트는 항상 `us-east-1`에 기록됨!)를 `ap-northeast-2`의 중앙 EventBridge Bus로 모으려면 각 리전마다 EventBridge Rule을 두어 중앙 리전/계정의 Event Bus로 포워딩해야 합니다.
2. **CloudTrail Data Events vs Management Events 비용/탐지**: S3 버킷 내 특정 객체 삭제(`DeleteObject`)나 DynamoDB 항목 조회(`GetItem`), Lambda `Invoke`는 **Management Events가 아니라 Data Events**입니다. 기본 Trail은 Management Events만 기록하므로 객체 수준 포렌식이 필요하면 Data Events를 명시적으로 켜야 합니다.
3. **CloudTrail KMS 암호화 시 Log File Validation 차이**: CloudTrail 로그의 변조 여부를 확인하는 기능은 KMS 암호화가 아니라 **`--enable-log-file-validation`** (SHA-256 해시 + RSA 서명된 Digest 파일 생성)입니다. S3 Object Lock은 삭제 방지(불변성), Log File Validation은 무결성(변조 탐지)입니다.
4. **Amazon Inspector v2 에이전트리스 vs SSM Agent**: Inspector v2는 EC2 취약점 스캔 시 **SSM Agent**를 통해 패키지 인벤토리를 수집하며, SSM Agent가 없거나 오프라인이어도 **EBS 스냅샷 기반 에이전트리스(Agentless) 스캔**을 보조 모드로 지원합니다. 단, CIS 벤치마크 OS 설정 점검이 아니라 CVE 취약점 + 네트워크 도달 가능성(Network Reachability)에 집중합니다.
5. **Security Hub 크로스 리전 집계 시 Finding 수정 주의**: 중앙 집계 리전(Aggregation Region)에서 Finding의 워크플로우 상태(`RESOLVED`/`SUPPRESSED`)를 변경하면 소스 리전과 양방향 동기화되지만, 각 리전별로 Security Hub 자체가 활성화되어 있어야 데이터가 수집됩니다.
6. **GuardDuty Trusted IP List vs Threat List**: Trusted IP List(화이트리스트)에 등록된 IP에서 발생한 트래픽은 **GuardDuty가 탐지 자체를 억제**하므로 내부 프록시/NAT Gateway IP를 잘못 등록하면 실제 내부 침해 탐지가 마비될 수 있습니다.
7. **침해된 EC2의 EBS 스냅샷 암호화 해제 불가**: 기존 암호화된 볼륨의 스냅샷을 포렌식 계정으로 공유할 때는 **해당 KMS CMK의 키 정책(Key Policy)에 포렌식 계정을 추가**하고 `kms:CreateGrant` 및 `kms:Decrypt` 권한을 부여해야만 포렌식 계정에서 볼륨을 마운트할 수 있습니다(AWS 관리형 키 `aws/ebs`는 타 계정 공유 불가!).
8. **Detective 그래프 최대 보관 기간**: Amazon Detective는 활성화 후 최대 **1년(365일)** 간의 집계된 행동 그래프 데이터를 보관하며, 활성화 이전의 과거 CloudTrail/VPC Flow Logs는 소급 분석하지 않습니다.
