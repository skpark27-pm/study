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
