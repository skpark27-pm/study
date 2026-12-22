# 📖 AWS Security Specialty (`SCS-C03`) 대백과 용어사전

> `SCS-C03` 시험에 출제되는 **40대 핵심 보안 서비스·정책·아키텍처 용어**를 도메인별로 체계화했습니다. 각 항목의 **핵심 정의 → 동작 원리 → 실전 문법 → 시험/실무 함정**을 완벽히 숙지하세요.

---

## 1. IAM · 거버넌스 · 정책 평가 (Domain 4 & 6)

### RCP (Resource Control Policy)
- **핵심 정의**: AWS Organizations에서 S3·KMS·STS·SQS·Secrets Manager 등 지원 리소스에 대한 **조직 차원의 최대 허용 권한 경계**를 설정하는 정책.
- **동작 원리 / 핵심 규칙**: SCP가 조직 내부 주체(Principal)만 제어하는 것과 달리, RCP는 리소스 측에 적용되어 **조직 외부 계정이나 익명 주체(`*`)의 접근까지 일괄 차단**합니다.
- **실전 문법 / 예시**: `"Condition": {"StringNotEqualsIfExists": {"aws:PrincipalOrgID": "o-xxxx"}, "BoolIfExists": {"aws:PrincipalIsAWSService": "false"}}`
- **시험 / 실무 함정**: `aws:PrincipalIsAWSService: false` 조건을 누락하면 CloudTrail/Config 등 AWS 서비스 주체의 정상 접근까지 차단되며, Management Account에는 적용되지 않습니다.

### SCP (Service Control Policy)
- **핵심 정의**: AWS Organizations의 OU 또는 멤버 계정에 연결하여 해당 계정의 **모든 IAM 주체(루트 사용자 포함)가 가질 수 있는 최대 권한**을 제한하는 가드레일.
- **동작 원리 / 핵심 규칙**: SCP는 권한을 **부여(Grant)하지 않고 제한(Filter)만** 합니다. 실제로 작업을 수행하려면 SCP 허용과 IAM 정책 허용의 교집합이 모두 필요합니다.
- **실전 문법 / 예시**: `"Condition": {"StringNotEquals": {"aws:RequestedRegion": ["ap-northeast-2", "us-east-1"]}}`로 허용 리전 제한.
- **시험 / 실무 함정**: Management Account(관리 계정)와 서비스 연결 역할(Service-Linked Role), 그리고 외부 계정이 내 리소스를 호출하는 요청에는 SCP가 적용되지 않습니다.

### IAM Permissions Boundary
- **핵심 정의**: 특정 IAM User 또는 IAM Role 1개에 연결하여 해당 주체가 행사할 수 있는 **최대 유효 권한 상한선**을 정의하는 관리형 정책.
- **동작 원리 / 핵심 규칙**: 개발자에게 IAM Role 생성 권한(`iam:CreateRole`)을 위임하되, 생성하는 Role에 반드시 Boundary를 붙이도록 강제(`iam:PermissionsBoundary` 조건 키)하여 권한 상승을 막습니다.
- **실전 문법 / 예시**: `"Condition": {"StringEquals": {"iam:PermissionsBoundary": "arn:aws:iam::111122223333:policy/DevBoundary"}}`
- **시험 / 실무 함정**: Boundary 정책 자체도 권한을 부여하지 않습니다. Identity Policy와 Boundary의 교집합만 허용됩니다.

### Confused Deputy (`aws:SourceArn` / `sts:ExternalId`)
- **핵심 정의**: 권한이 높은 서비스나 제3자 SaaS가 공격자의 요청에 속아 자신의 권한으로 피해자 리소스에 무단 접근하는 취약점.
- **동작 원리 / 핵심 규칙**: 리소스 정책이나 Trust Policy에 **실제 요청을 유발한 원본 리소스 또는 고객 식별자**를 조건으로 강제하여 대리 실행을 차단합니다.
- **실전 문법 / 예시**: AWS 서비스에는 `aws:SourceArn` / `aws:SourceAccount`, 제3자 SaaS Cross-Account Role에는 `sts:ExternalId` 사용.
- **시험 / 실무 함정**: `aws:SourceAccount`만으로는 동일 계정 내 다른 리소스의 악용을 막지 못할 수 있으므로, 가능하면 더 구체적인 `aws:SourceArn`을 함께 사용해야 합니다.

### IAM Policy Evaluation Logic (정책 평가 순서)
- **핵심 정의**: AWS가 API 요청 수신 시 Explicit Deny, SCP, RCP, Resource Policy, Boundary, Session Policy, Identity Policy를 순차 평가해 Allow/Deny를 결정하는 규칙.
- **동작 원리 / 핵심 규칙**: 어느 계층에든 **Explicit Deny가 1개라도 있으면 즉시 거부**됩니다. Cross-Account 요청은 요청자 Identity Policy와 대상 Resource Policy **양쪽 모두 Allow**가 필요합니다.
- **실전 문법 / 예시**: Same-Account에서는 Resource Policy(예: S3 버킷 정책)에 Allow가 있으면 Identity Policy에 Allow가 없어도 접근 가능(KMS 제외).
- **시험 / 실무 함정**: KMS CMK는 동일 계정이라도 Key Policy에서 `:root` 위임 없이는 IAM 정책이 전혀 작동하지 않습니다.

### IAM Access Analyzer (External & Unused Access)
- **핵심 정의**: 수학적 논리 검증(Zelkova)으로 **외부 공유 리소스**를 탐지하고, 조직 전체의 **미사용 액세스(Unused Access)**를 식별하는 서비스.
- **동작 원리 / 핵심 규칙**: External Access Analyzer는 S3·KMS·IAM Role·SQS·Lambda 등의 외부 노출을, Unused Access Analyzer는 미사용 역할·액세스 키·과다 권한을 지속 스캔합니다.
- **실전 문법 / 예시**: CloudTrail 로그를 기반으로 최소 권한 정책을 자동 생성하는 `GeneratePolicy` API 지원.
- **시험 / 실무 함정**: Access Analyzer를 조직 전체에서 중앙 관리하려면 Organizations의 **Delegated Administrator**로 Security 계정을 지정해야 합니다.

### ABAC (Attribute-Based Access Control) & Session Tags
- **핵심 정의**: 역할(Role)이 아닌 **사용자·세션·리소스의 태그(속성) 일치 여부**로 동적 접근 제어를 수행하는 모델.
- **동작 원리 / 핵심 규칙**: IdP(SAML/OIDC)나 `sts:AssumeRole` 호출 시 전달된 `aws:PrincipalTag`와 대상 리소스의 `aws:ResourceTag`가 같을 때만 접근을 허용합니다.
- **실전 문법 / 예시**: `"Condition": {"StringEquals": {"aws:ResourceTag/Team": "${aws:PrincipalTag/Team}"}}`
- **시험 / 실무 함정**: 사용자가 태그를 임의로 수정해 권한을 우회하지 못하도록 `iam:TagRole`, `ec2:CreateTags` 권한을 엄격히 통제해야 합니다.

### AWS IAM Identity Center (구 AWS SSO)
- **핵심 정의**: 사내 IdP(Okta, Entra ID 등)와 연동해 임직원에게 멀티 AWS 계정 및 클라우드 앱에 대한 **중앙 집중형 SSO 접근**을 제공하는 서비스.
- **동작 원리 / 핵심 규칙**: **Permission Sets**를 정의해 계정/OU별로 일괄 프로비저닝하며, 내부적으로 각 계정에 `AWSReservedSSO_*` IAM Role을 자동 생성합니다.
- **실전 문법 / 예시**: SAML 2.0 / SCIM 프로토콜로 그룹 동기화 및 세션 지속 시간(1~12시간) 제어.
- **시험 / 실무 함정**: B2C 웹/모바일 앱의 최종 사용자 수백만 명을 인증하는 용도는 IAM Identity Center가 아니라 **Amazon Cognito**입니다.

### Amazon Cognito (User Pool vs Identity Pool)
- **핵심 정의**: 웹·모바일 애플리케이션의 사용자 인증(User Pool) 및 AWS 리소스 접근용 임시 STS 자격 증명 발급(Identity Pool)을 담당하는 서비스.
- **동작 원리 / 핵심 규칙**: User Pool은 로그인·MFA·JWT 발급(Authentication)을 처리하고, Identity Pool은 JWT/소셜 토큰을 **AWS STS 임시 자격 증명**으로 교환(Authorization)합니다.
- **실전 문법 / 예시**: 모바일 앱 사용자가 S3 버킷의 자기 폴더(`s3://bucket/${cognito-identity.amazonaws.com:sub}/*`)에만 직접 업로드하도록 제어.
- **시험 / 실무 함정**: User Pool만으로는 S3/DynamoDB에 직접 접근하는 AWS 자격 증명을 받을 수 없으며, 반드시 Identity Pool과 연동해야 합니다.

### AWS Control Tower & Guardrails
- **핵심 정의**: AWS Organizations 기반의 안전한 멀티 계정 환경(Landing Zone)을 자동 구축하고 3종류의 가드레일(Control)을 제공하는 거버넌스 서비스.
- **동작 원리 / 핵심 규칙**: **Preventive(SCP/RCP 기반 차단)**, **Detective(AWS Config 기반 탐지)**, **Proactive(CloudFormation Hooks 기반 배포 전 차단)**로 구분됩니다.
- **실전 문법 / 예시**: Control Tower Account Factory로 신규 계정 생성 시 CloudTrail, Config, 보안 가드레일 자동 적용.
- **시험 / 실무 함정**: "리소스가 생성되기 **전(Pre-deployment)**에 비준수 구성을 차단"하려면 Detective(Config)가 아니라 **Proactive Controls**를 선택해야 합니다.

---

## 2. 위협 탐지 · 로깅 · 자동화 사고 대응 (Domain 1 & 2)

### Amazon GuardDuty
- **핵심 정의**: 계정 내 에이전트 설치 없이(또는 Runtime 에이전트 선택) ML과 위협 인텔리전스로 **실시간 악성 행위 및 침해 징후를 탐지**하는 서비스.
- **동작 원리 / 핵심 규칙**: CloudTrail 관리/데이터 이벤트, VPC Flow Logs, DNS Logs를 기본 분석하며, S3·EKS·ECS/EC2 Runtime·RDS·Lambda·S3 Malware Protection으로 확장됩니다.
- **실전 문법 / 예시**: `aws guardduty create-detector --enable` 후 EventBridge로 고위험 Finding(`severity >= 7`) 자동 대응 트리거.
- **시험 / 실무 함정**: VPC Flow Logs나 CloudTrail을 사용자가 S3에 직접 켜지 않아도 GuardDuty는 백엔드에서 직접 로그 스트림을 읽어 분석합니다.

### AWS Security Hub (CSPM & ASFF)
- **핵심 정의**: AWS 보안 서비스와 서드파티 도구의 경보를 **ASFF(AWS Security Finding Format)**로 통합하고 보안 표준 준수 여부를 평가하는 중앙 CSPM 허브.
- **동작 원리 / 핵심 규칙**: GuardDuty·Inspector·Macie·Firewall Manager·Config 결과를 단일 대시보드에 집계하며, **Aggregator**로 멀티 리전 데이터를 중앙 리전에 모읍니다.
- **실전 문법 / 예시**: **Automation Rules**를 사용해 특정 태그(`Env=Dev`)의 Low 심각도 Finding을 자동 `SUPPRESSED` 처리.
- **시험 / 실무 함정**: Security Hub에서 CIS/FSBP 보안 표준을 활성화하려면 반드시 **AWS Config가 먼저 활성화**되어 있어야 합니다.

### Amazon Detective
- **핵심 정의**: GuardDuty나 Security Hub 경보의 **근본 원인(Root Cause Analysis)과 영향 범위를 그래프 기반으로 시각화·조사**하는 포렌식 분석 서비스.
- **동작 원리 / 핵심 규칙**: CloudTrail, VPC Flow Logs, GuardDuty Finding 데이터를 자동으로 수집해 엔티티(IAM Role, EC2, IP) 간 관계 그래프(Behavior Graph)를 생성합니다.
- **실전 문법 / 예시**: 침해된 IAM Role이 언제, 어떤 IP에서, 어떤 API를 연쇄 호출했는지 타임라인으로 추적.
- **시험 / 실무 함정**: Detective는 **탐지(Detection)** 도구가 아니라 이미 발생한 경보를 사후 **조사(Investigation)**하는 도구이며, 사전 활성화되어 있어야 과거 데이터를 조회할 수 있습니다.

### Amazon Inspector (v2)
- **핵심 정의**: EC2 인스턴스, ECR 컨테이너 이미지, AWS Lambda 함수의 **소프트웨어 취약점(CVE) 및 의도치 않은 네트워크 노출**을 지속 스캔하는 서비스.
- **동작 원리 / 핵심 규칙**: EC2는 SSM Agent 기반 또는 Agentless 스캔을 지원하며, ECR 이미지 푸시 시점 및 신규 CVE 발표 시 자동으로 재스캔합니다.
- **실전 문법 / 예시**: Inspector Finding이 `CRITICAL`이고 `ExploitAvailable=TRUE`일 때 EventBridge로 CI/CD 파이프라인 배포 차단.
- **시험 / 실무 함정**: S3 버킷 내 악성코드 파일 스캔은 Inspector가 아니라 **GuardDuty Malware Protection for S3**의 역할입니다.

### Amazon Macie
- **핵심 정의**: 머신러닝과 패턴 매칭을 사용해 **Amazon S3 버킷에 저장된 민감정보(PII, 금융, 자격 증명)**를 자동 식별하고 버킷 보안 태세를 평가하는 서비스.
- **동작 원리 / 핵심 규칙**: S3 버킷 인벤토리를 자동 모니터링(퍼블릭/비암호화 버킷 식별)하고, Sensitive Data Discovery Job으로 객체 내부의 개인정보를 탐지합니다.
- **실전 문법 / 예시**: Macie가 S3에서 신용카드 번호를 탐지하면 Security Hub/EventBridge로 경보를 전송해 버킷 접근을 자동 차단.
- **시험 / 실무 함정**: Macie는 **S3 전용** 서비스입니다. RDS 데이터베이스나 EBS 볼륨 내부의 PII를 스캔하는 용도가 아닙니다.

### AWS CloudTrail & Log File Integrity Validation
- **핵심 정의**: AWS 계정의 모든 API 호출(관리 이벤트 및 선택적 데이터 이벤트)을 감사 로그로 기록하는 서비스.
- **동작 원리 / 핵심 규칙**: **Organization Trail**로 전체 계정의 로그를 중앙 Log Archive 계정의 S3에 모으며, **Log File Integrity Validation**은 **SHA-256 해시 + RSA 서명**으로 로그 변조 여부를 검증합니다.
- **실전 문법 / 예시**: `aws cloudtrail validate-logs --trail-arn <arn> --start-time <iso>`
- **시험 / 실무 함정**: 데이터 이벤트(S3 `GetObject`/`PutObject`, Lambda `Invoke`)는 **기본 비활성화** 상태이며 별도 비용이 발생하므로 필요 시 명시적으로 켜야 합니다.

### AWS CloudTrail Lake
- **핵심 정의**: S3와 Athena를 별도로 구성하지 않고도 CloudTrail, Config, 감사 이벤트를 **불변(Immutable) 데이터 레이크에 저장하고 SQL로 직접 쿼리**하는 매니지드 서비스.
- **동작 원리 / 핵심 규칙**: Event Data Store에 최대 7~10년간 이벤트를 보관하며, Apache Presto 기반 SQL로 즉시 침해 조사 쿼리를 실행합니다.
- **실전 문법 / 예시**: `SELECT eventTime, userIdentity.arn, sourceIPAddress FROM <eds_id> WHERE errorCode = 'AccessDenied'`
- **시험 / 실무 함정**: 기존 CloudTrail Trail 로그를 S3에 쌓고 Athena로 파티션 관리하는 복잡성을 제거할 때 최선의 선택입니다.

### `AWSRevokeOlderSessions` (`aws:TokenIssueTime`)
- **핵심 정의**: 탈취되거나 의심스러운 IAM Role의 **이미 발급된 STS 임시 자격 증명 세션을 즉시 무효화**하기 위해 연결하는 인라인 거부 정책.
- **동작 원리 / 핵심 규칙**: IAM Role의 권한을 수정해도 기존 STS 토큰은 만료 전까지 유효하므로, 토큰 발급 시각(`aws:TokenIssueTime`)이 특정 시점 이전인 모든 요청을 Explicit Deny 합니다.
- **실전 문법 / 예시**: `"Condition": {"DateLessThan": {"aws:TokenIssueTime": "2026-12-17T06:00:00Z"}}`
- **시험 / 실무 함정**: IAM Role 유출 대응 문제에서 "Access Key 비활성화"나 "Role 정책 수정"만 고르면 오답입니다. 반드시 `aws:TokenIssueTime` 조건을 확인하세요.

### EC2 Forensic Isolation (침해 인스턴스 격리)
- **핵심 정의**: 침해된 EC2의 휘발성 메모리와 디스크 증거를 보존하면서 추가 피해(C2 통신, 수평 이동)를 즉시 차단하는 사고 대응 절차.
- **동작 원리 / 핵심 규칙**: ① 인바운드/아웃바운드가 비어 있는 **격리용 Security Group 교체** → ② ASG Detach 및 Termination Protection 활성화 → ③ EBS 스냅샷 생성 및 포렌식 계정 공유 → ④ 메모리 덤프.
- **실전 문법 / 예시**: `aws ec2 modify-instance-attribute --instance-id i-xxx --groups sg-isolation`
- **시험 / 실무 함정**: 인스턴스를 **즉시 중지(Stop)하거나 종료(Terminate)하면 RAM 및 Instance Store 휘발성 증거가 영구 소실**되며, NACL 수정은 같은 서브넷의 정상 인스턴스까지 마비시킵니다.

### AWS Config & Conformance Packs
- **핵심 정의**: AWS 리소스의 구성 변경 이력을 기록하고, 정의된 보안 규칙(Config Rules) 준수 여부를 지속 평가하여 **SSM Automation으로 자동 교정**하는 서비스.
- **동작 원리 / 핵심 규칙**: **Conformance Pack**은 여러 Config Rule과 자동 교정(Remediation) 액션을 YAML 템플릿으로 묶어 AWS Organizations 전체 계정에 일괄 배포합니다.
- **실전 문법 / 예시**: `s3-bucket-public-read-prohibited` 규칙 위반 시 `AWS-DisableS3BucketPublicReadWrite` SSM 런북 자동 실행.
- **시험 / 실무 함정**: AWS Config는 리소스가 생성·변경된 **후(Detective)**에 평가하므로, 배포 전 사전 차단(Preventive)이 필요할 때는 SCP나 Control Tower Proactive Control을 써야 합니다.

---

## 3. 인프라 · 네트워크 · 엣지 보안 (Domain 3)

### AWS WAF (Web Application Firewall)
- **핵심 정의**: CloudFront, ALB, API Gateway, AppSync 앞단에서 HTTP/HTTPS(L7) 트래픽을 검사해 **SQLi, XSS, 봇, 과도한 요청**을 차단하는 방화벽.
- **동작 원리 / 핵심 규칙**: **Rate-based Rule**은 단일 IP가 5분간 보낸 요청 수가 임계치를 초과하면 자동 차단하며, AWS Managed Rules와 Bot Control을 지원합니다.
- **실전 문법 / 예시**: CloudFront-ALB 직접 우회를 막기 위해 CloudFront에서 커스텀 헤더(`X-Origin-Verify`)를 추가하고 ALB에서 검증.
- **시험 / 실무 함정**: AWS WAF는 L7(HTTP/S) 전용이므로 TCP/UDP SYN Flood 같은 **L3/L4 네트워크 DDoS 공격**을 막을 수 없습니다.

### AWS Shield Advanced
- **핵심 정의**: Route 53, CloudFront, ALB, Global Accelerator, EIP를 대상으로 **대규모 L3/L4/L7 DDoS 공격을 방어**하고 **24/7 SRT 지원 및 비용 보호**를 제공하는 유료 서비스.
- **동작 원리 / 핵심 규칙**: 공격 트래픽으로 인한 오토스케일링·데이터 전송 비용 급증을 크레딧으로 보상(Cost Protection)하며, WAF 자동 완화 규칙을 배포합니다.
- **실전 문법 / 예시**: Shield Response Team(SRT)에 신속한 대응을 위임하려면 사전 권한 역할(`AWSShieldDRTAccessPolicy`) 연결 필요.
- **시험 / 실무 함정**: Shield Advanced는 월 정액($3,000/월, 1년 약정)이 발생하며, Firewall Manager를 통해 조직 전체 계정에 일괄 적용할 수 있습니다.

### AWS Firewall Manager
- **핵심 정의**: AWS Organizations 전체 계정의 **WAF, Shield Advanced, Security Group, Network Firewall, Route 53 DNS Firewall** 정책을 중앙에서 일괄 배포·감사하는 서비스.
- **동작 원리 / 핵심 규칙**: 조직 내 특정 태그나 OU를 대상으로 정책을 설정하면, 향후 새로 생성되는 계정의 리소스에도 보안 정책이 자동 적용됩니다.
- **실전 문법 / 예시**: 모든 계정의 불필요한 `0.0.0.0/0` 인바운드 22번 포트 Security Group 자동 탐지 및 교정.
- **시험 / 실무 함정**: Firewall Manager 활성화의 필수 선행 조건은 **AWS Organizations 활성화 + 모든 계정의 AWS Config 활성화**입니다.

### AWS Network Firewall
- **핵심 정의**: VPC 내부로 들어오고 나가는 L3~L7 트래픽을 심층 검사하는 완전 관리형 상태 저장 방화벽(GWLB 기반).
- **동작 원리 / 핵심 규칙**: **Stateless Rule**(5-tuple 초고속 처리)과 **Stateful Rule**(**Suricata IPS 시그니처**, 도메인/SNI 필터링, Outbound TLS 복호화 검사)을 결합해 동작합니다.
- **실전 문법 / 예시**: Transit Gateway + Inspection VPC 아키텍처에서 비대칭 라우팅 방지를 위해 **TGW Appliance Mode** 활성화 필수.
- **시험 / 실무 함정**: **Security Group/NACL은 도메인 이름(`.malicious.com`) 기반 아웃바운드 차단이나 패킷 페이로드(IPS) 검사가 불가능**하므로, 이 요구사항이 나오면 Network Firewall이 정답입니다.

### Security Group vs Network ACL (NACL)
- **핵심 정의**: VPC 내 인스턴스 수준 방화벽(Security Group, **Stateful**)과 서브넷 수준 방화벽(NACL, **Stateless**).
- **동작 원리 / 핵심 규칙**: SG는 Allow 규칙만 지원하고 응답 트래픽을 자동 허용합니다. NACL은 Allow/Deny 모두 지원하며, 응답을 위해 **Ephemeral Port(1024–65535)**를 명시적으로 열어야 합니다.
- **실전 문법 / 예시**: 특정 악성 공격자 IP 1개를 서브넷 진입 단계에서 즉시 차단하려면 NACL의 낮은 번호 규칙에 **Explicit Deny** 추가.
- **시험 / 실무 함정**: Security Group은 특정 IP를 명시적으로 **Deny**할 수 없습니다. 특정 IP 차단 요구사항에는 NACL 또는 WAF를 사용해야 합니다.

### VPC Endpoint Policy (`aws:ResourceOrgID`)
- **핵심 정의**: VPC Gateway/Interface Endpoint에 연결하여 해당 엔드포인트를 통과할 수 있는 주체, 액션, 대상 리소스를 제한하는 리소스 기반 정책.
- **동작 원리 / 핵심 규칙**: 프라이빗 서브넷 EC2가 S3 Gateway Endpoint를 통해 **공격자 소유의 외부 S3 버킷으로 데이터를 유출(Exfiltration)**하는 것을 차단합니다.
- **실전 문법 / 예시**: `"Condition": {"StringEquals": {"aws:PrincipalOrgID": "o-xxxx", "aws:ResourceOrgID": "o-xxxx"}}`
- **시험 / 실무 함정**: S3 Gateway Endpoint를 생성만 하고 기본 정책(`Allow *`)을 유지하면 외부 버킷으로의 데이터 반출을 막지 못합니다.

### AWS PrivateLink (Interface VPC Endpoint)
- **핵심 정의**: 인터넷 게이트웨이, NAT, VPC 피어링 없이 **AWS 백본 네트워크를 통해 사설 ENI로 서비스에 안전하게 연결**하는 L4 기술.
- **동작 원리 / 핵심 규칙**: 서비스 제공자의 NLB(Network Load Balancer)와 소비자의 VPC 내 Interface Endpoint(ENI)를 연결하며, **양쪽 VPC의 CIDR이 중복되어도 통신 가능**합니다.
- **실전 문법 / 예시**: 자체 SaaS나 온프레미스(Direct Connect 경유)에서 내부 AWS 서비스에 사설 IP로 접근할 때 사용.
- **시험 / 실무 함정**: S3와 DynamoDB는 비용이 무료인 **Gateway Endpoint**를 우선 사용하되, 온프레미스에서 VPN/DX로 S3에 사설 접근할 때는 **S3 Interface Endpoint(PrivateLink)**가 필요합니다.

### AWS VPC Lattice
- **핵심 정의**: 복잡한 VPC 피어링이나 Transit Gateway 없이 멀티 계정·멀티 VPC 간 **L7(HTTP/HTTPS/gRPC) 서비스 디스커버리와 IAM 인증**을 제공하는 애플리케이션 네트워킹 서비스.
- **동작 원리 / 핵심 규칙**: Service Network에 서비스(EC2, ECS, EKS, Lambda)를 등록하고 **Auth Policy(IAM 기반)**로 제로 트러스트 서비스 간 통신을 제어합니다.
- **실전 문법 / 예시**: IP CIDR이 겹치는 두 EKS 클러스터 간에 `aws:PrincipalOrgID` 조건을 건 L7 IAM 인증 API 호출 구현.
- **시험 / 실무 함정**: L4 NLB 기반 사설 연결은 PrivateLink, **피어링 없는 L7 마이크로서비스 간 IAM 인증 메시**는 VPC Lattice입니다.

### EC2 IMDSv2 (Instance Metadata Service v2)
- **핵심 정의**: EC2 인스턴스 내부에서 메타데이터(IAM Role 임시 자격 증명 등)를 조회할 때 **세션 기반 토큰(`PUT`)을 요구**하여 SSRF 공격을 방어하는 프로토콜.
- **동작 원리 / 핵심 규칙**: `GET` 요청만 가능한 일반 웹 취약점(SSRF)으로 `169.254.169.254`에 접근하는 것을 원천 차단합니다(`HttpTokens=required`).
- **실전 문법 / 예시**: `aws ec2 modify-instance-metadata-options --http-tokens required --http-put-response-hop-limit 1`
- **시험 / 실무 함정**: 컨테이너가 호스트 EC2의 IMDS를 탈취하지 못하게 하려면 `HopLimit=1`로 유지하고 컨테이너에 **IRSA / EKS Pod Identity / ECS Task Role**을 부여해야 합니다.

### AWS Systems Manager (SSM) Session Manager
- **핵심 정의**: 인바운드 22(SSH)/3389(RDP) 포트나 Bastion Host, SSH 키 없이 **IAM 권한만으로 EC2에 안전하게 셸 접속**하고 모든 명령을 감사 로깅하는 서비스.
- **동작 원리 / 핵심 규칙**: EC2 내 SSM Agent가 아웃바운드 HTTPS(443)로 SSM 엔드포인트에 연결하므로 인바운드 포트를 모두 닫을 수 있으며, 세션 로그를 **KMS 암호화하여 S3/CloudWatch**에 저장합니다.
- **실전 문법 / 예시**: `aws ssm start-session --target i-0123456789abcdef0`
- **시험 / 실무 함정**: 프라이빗 서브넷의 인터넷 없는 EC2에 Session Manager로 접속하려면 `ssm`, `ssmmessages`, `ec2messages` **3개의 Interface VPC Endpoint**가 모두 필요합니다.

---

## 4. 데이터 보호 · KMS · 시크릿 · PKI (Domain 5)

### KMS Key Policy & `:root` 위임
- **핵심 정의**: KMS CMK에 대한 접근 권한을 정의하는 리소스 기반 정책으로, **계정 내 IAM 정책이 작동하려면 반드시 계정 루트(`:root`) 위임이 포함**되어야 하는 규칙.
- **동작 원리 / 핵심 규칙**: Key Policy에 `arn:aws:iam::<account-id>:root`에 대한 `Allow kms:*` 문장이 없으면, AdministratorAccess를 가진 IAM 사용자도 해당 키에 접근할 수 없습니다.
- **실전 문법 / 예시**: `"Principal": {"AWS": "arn:aws:iam::111122223333:root"}, "Action": "kms:*", "Resource": "*"`
- **시험 / 실무 함정**: Key Policy에서 `:root`를 제거하고 특정 관리자만 남겼다가 그 사용자가 삭제되면 키가 영구 잠금(Unmanageable) 상태가 되어 AWS Support에 복구를 요청해야 합니다.

### KMS Grants
- **핵심 정의**: KMS Key Policy를 직접 수정하지 않고도 AWS 서비스나 애플리케이션에 **세밀하고 임시적인 키 사용 권한을 프로그래밍 방식으로 위임**하는 메커니즘.
- **동작 원리 / 핵심 규칙**: `CreateGrant` API로 부여하며, `Constraints`(`EncryptionContextEquals` 등)로 특정 암호화 컨텍스트일 때만 복호화를 허용하고 `RetireGrant`로 즉시 회수할 수 있습니다.
- **실전 문법 / 예시**: EC2 Auto Scaling 서비스 연결 역할이 KMS로 암호화된 EBS 볼륨을 부팅 시 복호화하기 위해 내부적으로 KMS Grant 사용.
- **시험 / 실무 함정**: Cross-Account 환경에서 KMS 키를 공유할 때 Key Policy 수정 없이 동적·임시 위임이 필요하거나 정책 크기 제한(32KB)을 피하려면 **KMS Grants**가 정답입니다.

### Envelope Encryption (봉투 암호화)
- **핵심 정의**: 대용량 데이터를 평문 데이터 키(DEK)로 로컬 암호화하고, 그 DEK를 KMS의 마스터 키(CMK)로 암호화해 함께 보관하는 암호화 아키텍처.
- **동작 원리 / 핵심 규칙**: `kms:GenerateDataKey` 호출 시 KMS는 Plaintext DEK와 Encrypted DEK를 반환합니다. 로컬에서 암호화 후 Plaintext DEK는 메모리에서 즉시 삭제합니다.
- **실전 문법 / 예시**: AWS Encryption SDK를 사용해 4KB를 초과하는 대용량 파일이나 DB 컬럼을 클라이언트 측에서 안전하게 암호화.
- **시험 / 실무 함정**: `kms:Encrypt` / `kms:Decrypt` API는 최대 **4KB** 페이로드만 직접 처리할 수 있습니다. 4KB 이상 암호화 시 반드시 Envelope Encryption을 사용해야 합니다.

### KMS Multi-Region Keys (MRK)
- **핵심 정의**: 서로 다른 AWS 리전 간에 **동일한 Key ID(`mrk-*`)와 동일한 키 물질(Key Material)**을 공유하여 리전 간 재암호화 없이 복호화할 수 있는 KMS 키.
- **동작 원리 / 핵심 규칙**: Primary 키를 생성한 뒤 타 리전으로 Replicate하면, 리전 A에서 암호화한 암호문을 리전 B의 로컬 복제 키로 네트워크 지연 없이 복호화합니다.
- **실전 문법 / 예시**: DynamoDB Global Tables 클라이언트 측 암호화, S3 Cross-Region Replication(CRR)의 DR 아키텍처에 활용.
- **시험 / 실무 함정**: Multi-Region Key는 리전 장애 시 자동 페일오버되는 단일 글로벌 리소스가 아니라, 각 리전에 독립적으로 존재하는 복제 키 쌍입니다.

### KMS External Key Store (XKS) & CloudHSM
- **핵심 정의**: 키 물질(Key Material)을 AWS가 아닌 **고객 소유의 온프레미스 HSM(XKS)** 또는 **전용 단일 테넌트 CloudHSM 클러스터**에 보관하는 커스텀 키 스토어.
- **동작 원리 / 핵심 규칙**: CloudHSM은 FIPS 140-3 Level 3 전용 HSM을 제공하며, **XKS**는 키 물질이 AWS 데이터센터를 절대 떠나지 않아야 하는 초고강도 규제(예: 유럽/금융 데이터 주권)를 충족합니다.
- **실전 문법 / 예시**: XKS Proxy를 통해 AWS KMS API 호출이 고객 온프레미스 HSM으로 안전하게 라우팅됨.
- **시험 / 실무 함정**: XKS는 S3/EBS 등 일부 AWS 서비스와 통합 시 제한이 있거나 XKS 가용성에 의존하므로, 단순 FIPS 140-3 Level 3 요구사항에는 CloudHSM Custom Key Store가 더 적합합니다.

### S3 Bucket Keys
- **핵심 정의**: S3 SSE-KMS 환경에서 매 객체 요청마다 KMS API를 호출하지 않고 **버킷 수준의 단기 데이터 키를 재사용**해 KMS 비용과 스로틀링을 최대 99% 줄이는 기능.
- **동작 원리 / 핵심 규칙**: S3가 KMS로부터 버킷 키를 받아 제한된 시간 동안 자체 데이터 키를 파생시키므로 KMS API 호출 횟수가 급감합니다.
- **실전 문법 / 예시**: 버킷 속성 또는 PUT 요청 헤더 `x-amz-server-side-encryption-bucket-key-enabled: true`로 활성화.
- **시험 / 실무 함정**: S3 Bucket Keys를 켜면 CloudTrail에 개별 객체 단위의 KMS 호출 로그가 매번 기록되지 않으므로, 객체별 KMS 감사 추적이 필수인 규제 환경에서는 주의해야 합니다.

### S3 Object Lock (Governance vs Compliance)
- **핵심 정의**: S3 객체를 지정된 보존 기간 동안 삭제·덮어쓰기할 수 없도록 보호하는 **WORM(Write-Once-Read-Many)** 불변 스토리지 기능.
- **동작 원리 / 핵심 규칙**: **Governance Mode**는 `s3:BypassGovernanceRetention` 권한으로 우회/삭제 가능하지만, **Compliance Mode**는 만료 전까지 **AWS 루트 계정을 포함한 누구도 삭제 불가**합니다.
- **실전 문법 / 예시**: 랜섬웨어 백업 보호 및 SEC 17a-4 규정 준수 시 Compliance Mode + Legal Hold 조합 사용.
- **시험 / 실무 함정**: Object Lock은 **버킷 생성 시점(또는 기존 버킷의 Versioning 활성화 후)**에만 켤 수 있으며, **S3 Versioning이 필수**입니다.

### S3 Presigned URL
- **핵심 정의**: S3 버킷을 퍼블릭으로 열지 않고, 특정 IAM 주체의 권한을 위임받아 **제한된 시간 동안만 객체를 업로드/다운로드할 수 있는 서명된 임시 URL**.
- **동작 원리 / 핵심 규칙**: URL 생성 시점의 서명자 권한을 영구 부여하는 것이 아니라, **URL 사용 시점에 서명자가 여전히 해당 권한을 보유하고 있어야** 접근이 성공합니다.
- **실전 문법 / 예시**: `aws s3 presign s3://my-bucket/file.pdf --expires-in 300`
- **시험 / 실무 함정**: EC2 Instance Profile(STS 임시 자격 증명)로 7일짜리 Presigned URL을 만들어도, EC2의 STS 토큰이 6시간 뒤 만료되면 URL도 즉시 작동 중단됩니다.

### AWS Secrets Manager vs SSM Parameter Store
- **핵심 정의**: DB 비밀번호·API 키 등 민감 정보를 KMS로 암호화해 중앙 관리하는 두 서비스의 비교.
- **동작 원리 / 핵심 규칙**: **Secrets Manager**는 Lambda 기반 **자동 로테이션(RDS/Redshift/DocumentDB 네이티브)**과 Cross-Region 복제를 내장($0.40/월)하며, **Parameter Store**는 Standard 등급 무료·자동 로테이션 미내장입니다.
- **실전 문법 / 예시**: RDS 마스터 비밀번호를 30일마다 무중단 자동 교체해야 한다면 Secrets Manager 선택.
- **시험 / 실무 함정**: Parameter Store에서도 `SecureString` 타입을 사용하면 KMS 암호화가 가능하므로, 단순히 "KMS 암호화 저장"만 요구하고 "자동 로테이션"이 없다면 비용 효율적인 Parameter Store가 정답일 수 있습니다.

### AWS Certificate Manager (ACM) vs ACM Private CA
- **핵심 정의**: 퍼블릭 TLS 인증서를 무료 발급·자동 갱신하는 **ACM**과, 사내/온프레미스·IoT용 사설 PKI 인증서를 발급하는 **ACM Private CA**.
- **동작 원리 / 핵심 규칙**: ACM 퍼블릭 인증서는 ALB, CloudFront, API Gateway에 무료 배포되며 **Private Key 내보내기가 불가**합니다. ACM Private CA는 사설 루트/하위 CA를 운영해 내보내기 가능한 인증서와 mTLS를 지원합니다.
- **실전 문법 / 예시**: CloudFront에 연결할 ACM 퍼블릭 인증서는 반드시 **`us-east-1` (버지니아 북부)** 리전에서 발급해야 합니다.
- **시험 / 실무 함정**: "EC2 내부 Nginx에 직접 설치할 인증서 발급" 또는 "온프레미스 서버 간 mTLS 사설 인증서"가 나오면 ACM 퍼블릭이 아니라 **ACM Private CA**가 정답입니다.

---

## 5. 심화 실전 용어 및 메커니즘 (`SCS-C02` / `SCS-C03` 추가 22선)

### ASFF (AWS Security Finding Format)
- **정의**: AWS Security Hub가 GuardDuty·Inspector·Macie·Config 및 서드파티 경보를 통합할 때 사용하는 표준 JSON 스키마.
- **동작 메커니즘**: 이기종 경보를 `Severity.Normalized`, `Workflow.Status`, `Compliance.Status`, `Resources`로 정규화해 단일 필터링과 자동 교정을 지원합니다.
- **실전 JSON/CLI 예시**: `aws securityhub batch-update-findings --finding-identifiers Id=...,ProductArn=... --workflow '{"Status":"RESOLVED"}'`
- **시험 함정**: Security Hub는 원시 로그를 직접 추론하는 엔진이 아니라, 타 서비스 Finding을 **ASFF로 집계·표준화**하는 CSPM 허브입니다.

### Security Hub Automation Rules & Cross-Region Aggregation
- **정의**: 멀티 리전 Finding을 홈 리전으로 모으는 집계기(Aggregator)와, 조건에 따라 Finding 상태를 자동 갱신하는 코드리스 규칙.
- **동작 메커니즘**: Finding 수집 시 우선순위에 따라 심각도를 조정하거나 `Workflow.Status`를 `SUPPRESSED`/`NOTIFIED`로 자동 전환합니다.
- **실전 JSON/CLI 예시**: `aws securityhub create-automation-rule --rule-name SuppressDevLow --criteria '{"SeverityLabel":[{"Value":"LOW","Comparison":"EQUALS"}]}' --actions '[{"Type":"FINDING_FIELDS_UPDATE","FindingFieldsUpdate":{"Workflow":{"Status":"SUPPRESSED"}}}]'`
- **시험 함정**: Finding 필드 업데이트는 **Automation Rules**로 처리하지만, EC2 격리 같은 리소스 변경은 **EventBridge + Step Functions/SSM**이 필요합니다.

### GuardDuty Malware Protection for S3 & Runtime Monitoring
- **정의**: S3 업로드 객체의 악성코드를 스캔하는 기능과 EC2/ECS/EKS 내부 프로세스를 감시하는 기능.
- **동작 메커니즘**: S3 Malware Protection은 스캔 후 `GuardDutyMalwareScanStatus` 태그를 부여하며, Runtime Monitoring은 **eBPF 에이전트**로 리버스 셸·권한 상승을 탐지합니다.
- **실전 JSON/CLI 예시**: 버킷 정책에 `"StringEquals": {"s3:ExistingObjectTag/GuardDutyMalwareScanStatus": "THREATS_FOUND"}` 조건으로 `s3:GetObject`를 `Deny`.
- **시험 함정**: 기본 GuardDuty는 에이전트가 없지만, **Runtime Monitoring**은 eBPF 에이전트가 필요합니다.

### Route 53 Resolver DNS Firewall & Query Logging
- **정의**: VPC 내부 아웃바운드 DNS 질의를 기록(Query Logging)하고 악성·비인가 도메인을 차단(DNS Firewall)하는 기능.
- **동작 메커니즘**: Route 53 Resolver(`.2`) 질의 시 Domain List와 대조해 `ALLOW`, `ALERT`, `BLOCK(NXDOMAIN)` 응답을 반환합니다.
- **실전 JSON/CLI 예시**: `aws route53resolver create-firewall-rule --action BLOCK --block-response NXDOMAIN --priority 100`
- **시험 함정**: VPC Flow Logs는 도메인 이름을 기록하지 않으므로, **C2 도메인 질의 차단**에는 DNS Firewall + Query Logging이 정답입니다.

### VPC Flow Logs (v2~v5 커스텀 필드 & REJECT 분석)
- **정의**: VPC·서브넷·ENI의 IP 트래픽 메타데이터(`ACCEPT`/`REJECT`)를 CloudWatch Logs/S3로 전송하는 기능.
- **동작 메커니즘**: v3~v5 커스텀 필드로 NAT/TGW 통과 시 실제 원본/목적지 IP(`pkt-srcaddr`, `pkt-dstaddr`)와 방향(`flow-direction`), 경로(`traffic-path`)를 추적합니다.
- **실전 JSON/CLI 예시**: `aws ec2 create-flow-logs --resource-type VPC --resource-ids vpc-xxxx --traffic-type REJECT --log-format '${srcaddr} ${dstaddr} ${pkt-srcaddr} ${pkt-dstaddr} ${action}'`
- **시험 함정**: ARP, DHCP, IMDS(`169.254.169.254`), Amazon DNS(`169.254.169.253`) 및 **L7 페이로드**는 기록되지 않습니다.

### AWS Audit Manager
- **정의**: AWS 계정의 설정·로그를 지속 수집해 PCI-DSS, SOC 2, ISO 27001, HIPAA 감사 증적 보고서를 자동 생성하는 서비스.
- **동작 메커니즘**: CloudTrail, Config, Security Hub 데이터를 프레임워크 통제 항목에 자동 매핑해 불변 증거 폴더를 생성합니다.
- **실전 JSON/CLI 예시**: `aws auditmanager register-organization-admin-account --admin-account-id 111122223333`
- **시험 함정**: AWS 자체 인증서(SOC 2 등) 다운로드는 **AWS Artifact**, 고객 워크로드 감사 증적 수집은 **Audit Manager**입니다.

### CloudFormation Hooks (Control Tower Proactive Controls)
- **정의**: 리소스 프로비저닝 **직전(Pre-deployment)**에 IaC 템플릿 속성을 검증하여 비준수 배포를 차단하는 기능.
- **동작 메커니즘**: Control Tower Proactive Controls는 내부적으로 CloudFormation Hooks를 호출해 암호화 누락이나 퍼블릭 설정 시 스택 생성을 중단합니다.
- **실전 JSON/CLI 예시**: Control Tower에서 `CT.S3.PR.1` 등 Proactive Control을 대상 OU에 활성화.
- **시험 함정**: AWS Config는 배포 **후(Detective)** 평가하므로, 배포 전 IaC 속성 차단은 **Proactive Controls(CloudFormation Hooks)**가 담당합니다.

### IAM Roles Anywhere
- **정의**: 온프레미스 서버나 엣지 워크로드가 장기 Access Key 없이 **X.509 인증서**로 STS 임시 자격 증명을 받는 서비스.
- **동작 메커니즘**: ACM Private CA 또는 사내 PKI를 Trust Anchor로 등록하고, 인증서 서명 요청을 검증해 임시 STS 키를 발급합니다.
- **실전 JSON/CLI 예시**: `aws_signing_helper credential-process --certificate cert.pem --private-key key.pem --trust-anchor-arn ... --profile-arn ... --role-arn ...`
- **시험 함정**: 온프레미스 장비에서 장기 IAM Access Key를 제거하고 사내 PKI로 인증할 때의 표준 해법입니다.

### IAM Access Analyzer Custom Policy Checks (`CheckNoNewAccess`)
- **정의**: CI/CD 파이프라인에서 IAM 정책 변경이 보안 기준선을 위반하는지 배포 전에 수학적으로 검증하는 기능.
- **동작 메커니즘**: Automated Reasoning으로 `CheckNoNewAccess`(권한 확대 여부), `CheckAccessNotGranted`(금지 액션 포함 여부), `CheckNoPublicAccess`를 판별합니다.
- **실전 JSON/CLI 예시**: `aws accessanalyzer check-access-not-granted --policy-document file://policy.json --policy-type IDENTITY_POLICY --access '[{"actions":["s3:DeleteBucket"]}]'`
- **시험 함정**: 문법 체크(`ValidatePolicy`)와 달리 `CheckNoNewAccess`는 기존 정책과 논리 비교해 **우회 권한 증가 시 `FAIL`**을 반환합니다.

### `aws:ViaAWSService` & `aws:CalledVia` 조건 키
- **정의**: 사용자가 직접 호출했는지, **AWS 서비스(Athena, CloudFormation 등)가 대리 호출했는지** 구분하는 IAM 조건 키.
- **동작 메커니즘**: `aws:SourceIp` 차단 시 `"aws:ViaAWSService": "true"` 예외로 AWS 서비스 위임 호출을 허용하며, `aws:CalledVia`로 특정 서비스 경유만 허용합니다.
- **실전 JSON/CLI 예시**: `"Condition": {"ForAnyValue:StringEquals": {"aws:CalledVia": ["athena.amazonaws.com"]}}`
- **시험 함정**: `aws:CalledVia`는 다중 값 키이므로 `ForAnyValue:`/`ForAllValues:` 연산자를 써야 합니다.

### SAML 2.0 & OIDC Web Identity Federation
- **정의**: 외부 IdP(Okta, Entra ID, GitHub Actions)의 인증 토큰을 AWS STS 임시 자격 증명으로 교환하는 연합 인증 표준.
- **동작 메커니즘**: 기업 SSO는 **SAML 2.0**(`AssumeRoleWithSAML`), CI/CD 및 모바일은 **OIDC**(`AssumeRoleWithWebIdentity`)를 주로 사용합니다.
- **실전 JSON/CLI 예시**: OIDC Trust Policy에 `token.actions.githubusercontent.com:sub` 조건으로 `repo:org/repo:ref:refs/heads/main` 제한.
- **시험 함정**: OIDC Trust Policy에서 `aud`만 검사하고 `sub`를 빼면 **타 저장소/사용자 토큰도 Role을 수임**할 수 있습니다.

### AWS Organizations Delegated Administrator (위임 관리자)
- **정의**: GuardDuty·Security Hub·Macie·Config·Audit Manager 등의 조직 관리 권한을 Management Account가 아닌 Security Tooling 계정에 위임하는 기능.
- **동작 메커니즘**: Management Account의 운영 노출을 줄이기 위해 각 보안 서비스별 `enable-organization-admin-account`로 위임 계정을 지정합니다.
- **실전 JSON/CLI 예시**: `aws securityhub enable-organization-admin-account --admin-account-id 111122223333`
- **시험 함정**: **Management Account에서 보안 도구를 직접 운영하는 설계는 시험에서 항상 오답**입니다.

### AI Services Opt-Out Policy
- **정의**: Organizations 차원에서 AWS AI 서비스(Bedrock, Comprehend, Rekognition 등)가 고객 입력 데이터를 모델 학습에 쓰지 못하게 막는 정책.
- **동작 메커니즘**: Root/OU에 연결하면 하위 모든 계정에 일괄 적용되어 데이터 저장 및 모델 개선 활용을 차단합니다.
- **실전 JSON/CLI 예시**: `{"services": {"default": {"opt_out_policy": {"@@assign": "optOut"}}}}`
- **시험 함정**: 조직 전체 AI 서비스에 대한 일괄 거버넌스 증빙이 필요할 때 SCP가 아닌 **AI Services Opt-Out Policy**를 사용합니다.

### Gateway Load Balancer (GWLB) & TGW Appliance Mode
- **정의**: Network Firewall 및 서드파티 방화벽을 트래픽 경로에 투명 삽입하는 L3 로드밸런서(GENEVE UDP 6081)와 TGW 대칭 라우팅 옵션.
- **동작 메커니즘**: 요청·응답 패킷이 **동일 AZ의 방화벽 ENI**를 거치도록 TGW Attachment에 `ApplianceModeSupport=enable`을 설정합니다.
- **실전 JSON/CLI 예시**: `aws ec2 modify-transit-gateway-vpc-attachment --transit-gateway-vpc-attachment-id tgw-attach-xxxx --options ApplianceModeSupport=enable`
- **시험 함정**: Appliance Mode 미설정 시 Cross-AZ 트래픽이 상태 저장 방화벽에서 비대칭 라우팅으로 드롭됩니다.

### CloudFront OAC (Origin Access Control) & Signed URL/Cookie
- **정의**: CloudFront→S3 오리진 인증을 SigV4로 처리하는 OAC와, 사용자→CloudFront 콘텐츠 접근을 제어하는 Signed URL/Cookie.
- **동작 메커니즘**: OAC는 구형 OAI와 달리 **SSE-KMS와 전 리전, PUT/DELETE**를 지원합니다. 다수 파일 접근에는 Signed Cookie, 단일 파일에는 Signed URL을 씁니다.
- **실전 JSON/CLI 예시**: SSE-KMS 사용 시 S3 버킷 정책 외에 **KMS Key Policy에도 `cloudfront.amazonaws.com`의 `kms:Decrypt` 허용 + `aws:SourceArn` 조건** 추가.
- **시험 함정**: OAC + SSE-KMS에서 `403` 에러가 나면 대부분 **KMS Key Policy 권한 누락**입니다.

### AWS WAF Bot Control & Scope-Down Statements
- **정의**: 스크래핑·크리덴셜 스터핑 봇을 차단하는 WAF 관리형 규칙과, 규칙 적용 대상을 특정 경로로 좁히는 Scope-down 조건.
- **동작 메커니즘**: `/api/login` 등 민감 경로에만 Scope-down을 적용해 불필요한 Bot Control 과금과 정적 리소스 오탐을 줄입니다.
- **실전 JSON/CLI 예시**: `"ScopeDownStatement": {"ByteMatchStatement": {"SearchString": "/login", "FieldToMatch": {"UriPath": {}}, "PositionalConstraint": "STARTS_WITH"}}`
- **시험 함정**: 전체 트래픽에 Bot Control을 걸면 비용이 급증하므로 **Scope-down Statement** 병행이 모범 사례입니다.

### AWS Nitro Enclaves
- **정의**: EC2 내부에서 네트워크·디스크·부모 루트 관리자까지 차단된 **완전 격리 기밀 컴퓨팅(TEE) 환경**.
- **동작 메커니즘**: 로컬 `vsock`으로만 통신하며, KMS 복호화 시 Nitro Hypervisor가 서명한 **Attestation Document(`PCR0` 해시)**를 검증해 인가된 코드에만 키를 반환합니다.
- **실전 JSON/CLI 예시**: KMS 조건 `"StringEqualsIgnoreCase": {"kms:RecipientAttestation:PCR0": "<enclave-hash>"}`
- **시험 함정**: EC2 루트 사용자조차 메모리 내 평문 데이터를 볼 수 없어야 할 때 정답은 Nitro Enclaves입니다.

### EKS Pod Identity vs IRSA
- **정의**: EKS 개별 Pod(Service Account)에 IAM Role 최소 권한을 부여하는 두 표준 메커니즘.
- **동작 메커니즘**: IRSA는 클러스터별 OIDC Provider가 필요하지만, **EKS Pod Identity**는 `pods.eks.amazonaws.com` 주체와 에이전트로 멀티 클러스터 Role 재사용 및 ABAC Session Tags를 네이티브 지원합니다.
- **실전 JSON/CLI 예시**: Trust Policy에 `"Principal": {"Service": "pods.eks.amazonaws.com"}`, `"Action": ["sts:AssumeRole", "sts:TagSession"]` 설정.
- **시험 함정**: 노드 Instance Profile 공유를 막기 위해 반드시 **Pod Identity(또는 IRSA) + IMDSv2 `HopLimit=1`**을 함께 적용합니다.

### KMS Imported Key Material (`EXTERNAL` Origin)
- **정의**: 고객이 온프레미스에서 생성한 256비트 대칭 키 물질을 KMS CMK로 업로드(BYOK)하는 방식.
- **동작 메커니즘**: `GetParametersForImport`로 래핑 키를 받아 업로드하며, 만료일 설정 및 `DeleteImportedKeyMaterial`로 즉시 키 파기가 가능합니다.
- **실전 JSON/CLI 예시**: `aws kms delete-imported-key-material --key-id <cmk-id>`
- **시험 함정**: **자동 키 회전이 불가능**하며 AWS가 키 물질 백업을 보장하지 않으므로 원본을 온프레미스에 별도 보관해야 합니다.

### KMS `EncryptionContext` & `kms:ViaService`
- **정의**: 암호화 시 무결성 바인딩에 쓰는 키-값 쌍(`EncryptionContext`)과 특정 AWS 서비스 경유 호출만 허용하는 조건(`kms:ViaService`).
- **동작 메커니즘**: 복호화 시 동일한 `EncryptionContext`가 없으면 실패하며, `kms:ViaService`로 직접 KMS 복호화 API 남용을 차단합니다.
- **실전 JSON/CLI 예시**: `"Condition": {"StringEquals": {"kms:ViaService": "rds.ap-northeast-2.amazonaws.com"}}`
- **시험 함정**: `EncryptionContext`는 암호화되지 않고 **CloudTrail에 평문 기록**되므로 민감정보를 넣으면 안 됩니다.

### S3 Object Ownership (`BucketOwnerEnforced`) & Block Public Access
- **정의**: S3 객체 소유권을 버킷 소유자에게 귀속하고 ACL을 비활성화하는 설정(`BucketOwnerEnforced`)과 4계층 퍼블릭 차단 기능.
- **동작 메커니즘**: Cross-Account 업로드 시에도 버킷 소유자가 완전한 통제권을 가지며, 계정 수준 Block Public Access로 모든 하위 버킷의 퍼블릭 노출을 원천 차단합니다.
- **실전 JSON/CLI 예시**: `aws s3api put-public-access-block --account-id 111122223333 --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true`
- **시험 함정**: ACL을 완전히 끄려면 `BucketOwnerPreferred`가 아니라 **`BucketOwnerEnforced`**를 써야 합니다.

### Secrets Manager 4단계 자동 로테이션 & S3 DSSE-KMS
- **정의**: Lambda로 DB 자격 증명을 무중단 교체하는 4단계 수명주기(`createSecret`→`setSecret`→`testSecret`→`finishSecret`) 및 S3 이중 계층 암호화(`DSSE-KMS`).
- **동작 메커니즘**: Secrets Manager는 `AWSPENDING`·`AWSCURRENT`·`AWSPREVIOUS` 레이블로 무중단 전환하며, DSSE-KMS(`aws:kms:dsse`)는 서로 다른 두 암호화 계층으로 객체를 이중 암호화합니다.
- **실전 JSON/CLI 예시**: `aws s3api put-object --bucket sec-bucket --key data.bin --body data.bin --server-side-encryption aws:kms:dsse --ssekms-key-id <cmk-arn>`
- **시험 함정**: 프라이빗 RDS 로테이션 실패 시 `secretsmanager` Interface Endpoint 연결을 확인하고, **DSSE-KMS에는 S3 Bucket Keys를 사용할 수 없음**을 기억하세요.

