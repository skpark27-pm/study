# 🏢 Domain 1: 조직 복잡성 해결 — 멀티 계정 거버넌스 & 하이브리드 네트워킹 (26%)

> **핵심 목표**: 수백 개의 AWS 계정을 AWS Organizations·Control Tower·SCP/RCP·IAM Identity Center로 통제하고, AWS Cloud WAN·TGW Appliance Mode·GWLB·Direct Connect BGP·Route 53 Resolver로 글로벌 엔터프라이즈 하이브리드 네트워크를 무결점으로 설계합니다.

<figure class="textbook-figure">
  <img src="./assets/images/02_multi_account_hybrid_net.svg" alt="엔터프라이즈 멀티 계정 랜딩존, AWS Cloud WAN, DX BGP 및 하이브리드 DNS" />
  <figcaption><strong>[그림 2]</strong> 엔터프라이즈 멀티 계정 랜딩존, AWS Cloud WAN / TGW Inspection VPC, Direct Connect BGP 및 Route 53 Resolver 통합 아키텍처</figcaption>
</figure>

---

## 1. 엔터프라이즈 멀티 계정 랜딩존 & 권한 거버넌스

### 1.1 AWS Organizations · Control Tower · CfCT 계층 설계

대규모 엔터프라이즈는 단일 AWS 계정에 모든 워크로드를 넣지 않고 **Blast Radius(장애/보안 폭발 반경) 격리, 비용 분리, API 쿼터 독립성**을 위해 워크로드·환경별 다중 계정 전략(Multi-Account Landing Zone)을 채택합니다.

| 핵심 OU (Organizational Unit) | 포함 계정 및 역할 | 적용 가드레일(SCP / Config) |
| :--- | :--- | :--- |
| **Security OU** | **Log Archive** (불변 S3에 전사 CloudTrail/Config 저장)<br>**Audit / Security Tooling** (GuardDuty·Security Hub·IAM Access Analyzer 위임 관리자) | Log Archive S3 버킷 삭제/수정 Deny, CloudTrail 중지 Deny |
| **Infrastructure OU** | **Network** (Cloud WAN / TGW / DXGW / Inspection VPC / Route 53 Resolver)<br>**Shared Services** (AD, CI/CD, Artifact Registry) | AWS RAM 외부 공유 차단 (`ram:AllowsExternalPrincipals: false`) |
| **Workloads OU** (`Prod` / `Non-Prod`) | 서비스 팀별 독립 계정 (`payments-prod`, `payments-dev`) | 허용 리전 제한, 루트 사용자 차단, 미암호화 EBS/S3 생성 차단 |
| **Suspended / Sandbox OU** | 폐기 대기 계정 / 실험용 격리 계정 | Sandbox는 월 예산 초과 시 서비스 생성 차단, Suspended는 모든 API `Deny *` |

* **Delegated Administrator (위임 관리자) 패턴**: Management Account는 오직 **결제(Billing)와 조직(Organizations) 관리**에만 최소 권한으로 사용하고, GuardDuty·Security Hub·Config·Firewall Manager·StackSets의 실제 보안/운영 관리는 `Audit` 또는 `Shared Services` 계정으로 **위임**합니다.
* **CfCT (Customizations for Control Tower) / AFT (Account Factory for Terraform)**: Control Tower가 기본 관리하는 예방/탐지/선제 가드레일 외에, 사내 커스텀 SCP와 CloudFormation 스택을 GitOps 파이프라인으로 배포해 드리프트 없이 전사 계정에 자동 반영합니다.

### 1.2 SCP vs RCP vs IAM Permission Boundary vs Resource Policy 정밀 비교

어떤 요청이 최종 허용(`Allow`)되려면 **명시적 `Deny`가 전혀 없으면서, 평가 체인에 포함된 모든 정책 계층이 동시에 `Allow`해야 합니다(교집합 원칙)**.

```
최종 유효 권한 = SCP ∩ RCP ∩ Permission Boundary ∩ Identity-Based Policy ∩ Session Policy ∩ Resource Policy
(※ 단, Management Account에는 SCP와 RCP가 적용되지 않으므로 최소 사용 원칙!)
```

| 정책 유형 | 통제 대상 | 권한 부여 여부 | 주요 엔터프라이즈 활용 사례 |
| :--- | :--- | :---: | :--- |
| **SCP (Service Control Policy)** | 조직 내 계정(IAM User/Role)의 **최대 작업 한계** | X (필터만) | 특정 리전 외 리소스 생성 금지, 루트 계정 차단, 보안 도구 비활성화 방지 |
| **RCP (Resource Control Policy)** *(신규)* | 조직 내 **리소스(S3, STS, KMS, SQS 등)에 대한 접근 상한** | X (필터만) | **외부 조직 계정이 내 조직 S3 버킷에 접근하거나, 조직 내 리소스가 외부로 유출되는 것**을 리소스 측에서 일괄 차단 |
| **Permission Boundary** | 개별 IAM User/Role이 가질 수 있는 **최대 유효 권한** | X (필터만) | 개발자에게 `iam:CreateRole`을 위임하되, 생성된 Role이 Admin 권한을 못 얻도록 상한선 강제 |
| **IAM Identity Policy** | 특정 User/Group/Role에 실제 권한 부여 | **O** | `AmazonS3ReadOnlyAccess` 등 실제 작업 허용 |
| **Resource-Based Policy** | S3 Bucket, KMS Key, SQS 등에 직접 부착 | **O** | 크로스 계정 접근 허용 (`aws:PrincipalOrgID` 조건 결합) |

#### 실전 Lab 1: 리전 제한 SCP + `aws:PrincipalOrgID` 기반 RCP/버킷 정책

```json
// [SCP] ap-northeast-2, us-east-1 외 리전 차단 (글로벌 서비스는 반드시 NotAction 예외!)
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyAllOutsideApprovedRegions",
      "Effect": "Deny",
      "NotAction": [
        "iam:*", "sts:*", "organizations:*", "route53:*",
        "cloudfront:*", "wafv2:*", "support:*", "budgets:*"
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
// [RCP] 조직 외부 주체가 조직 내 S3/KMS 리소스에 접근하는 것을 원천 차단 (Confused Deputy 방지 포함)
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "EnforceOrgIdentityForS3AndKMS",
      "Effect": "Deny",
      "Principal": "*",
      "Action": ["s3:*", "kms:*"],
      "Resource": "*",
      "Condition": {
        "StringNotEqualsIfExists": {
          "aws:PrincipalOrgID": "o-exampleorgid"
        },
        "BoolIfExists": {
          "aws:PrincipalIsAWSService": "false"
        }
      }
    }
  ]
}
```

> **🎯 실전/시험 함정**:
> 1. 리전 제한 SCP를 작성할 때 `iam:*`, `cloudfront:*`, `route53:*`, `sts:*` 같은 **글로벌 서비스(`us-east-1` 컨트롤 플레인)** 를 `NotAction`으로 빼주지 않으면, 사용자가 IAM 역할을 만들거나 CloudFront 배포를 수정하는 것까지 모두 막혀 장애가 납니다!
> 2. **`aws:PrincipalIsAWSService: "false"`** 조건을 RCP/S3 버킷 정책에 넣지 않으면 CloudTrail이나 Config 같은 AWS 서비스 주체가 S3에 로그를 쓸 때 `PrincipalOrgID`가 없어 차단될 수 있습니다.

### 1.3 AWS IAM Identity Center & ABAC (Attribute-Based Access Control)

* **중앙 SSO 표준**: 수십 개 계정에 IAM User를 만들거나 계정마다 개별 SAML 2.0 IdP를 연결하는 대신, **IAM Identity Center**에서 Okta / Microsoft Entra ID와 **SAML 2.0 + SCIM 자동 프로비저닝**을 1회 연동합니다.
* **ABAC 스케일링**: 팀이 200개로 늘어날 때 200개의 Permission Set을 만드는 대신, IdP의 `Department`, `CostCenter`, `Project` 속성을 **`aws:PrincipalTag/Project`** 로 전달해 단 하나의 Permission Set으로 `aws:ResourceTag/Project == aws:PrincipalTag/Project` 인 리소스만 접근하게 제어합니다.

---

## 2. 글로벌 & 하이브리드 엔터프라이즈 네트워킹

### 2.1 AWS Cloud WAN vs Transit Gateway (TGW) 아키텍처 선택

| 비교 기준 | AWS Transit Gateway (TGW) | AWS Cloud WAN |
| :--- | :--- | :--- |
| **관리 단위** | **리전별 독립 리소스** (리전 간 수동 Peering 및 라우팅 테이블 각각 관리) | **글로벌 단일 Core Network Policy(JSON)** 로 전 세계 CNE(Core Network Edge) 통합 관리 |
| **네트워크 세그멘테이션** | TGW Route Table을 수동 생성·연결·전파 | **Segment (`prod`, `dev`, `shared`)** 선언 후 VPC 태그(`domain=prod`)로 자동 부착 |
| **서비스 삽입(Inspection)** | Spoke → Inspection VPC 라우팅 수동 구성 | Policy 내 `service-insertion` 블록으로 Segment 간 자동 방화벽 경유 선언 |
| **적합 시나리오** | 단일 리전 또는 소수 리전, 세밀한 수동 라우팅 제어 | **다수 리전 글로벌 기업, 동적 세그먼트 격리, 최소 운영 오버헤드** |

### 2.2 Central Inspection VPC: TGW Appliance Mode + Gateway Load Balancer (GWLB)

엔터프라이즈 보안 팀은 모든 VPC의 아웃바운드 인터넷 트래픽(Egress)과 VPC-to-VPC(East-West) 트래픽을 중앙 **Inspection VPC**의 상태 저장 방화벽(AWS Network Firewall 또는 서드파티 Palo Alto/Fortinet NGFW)으로 통과시켜야 합니다.

```
[Spoke VPC A (AZ-a)] ──▶ [TGW Attachment (Appliance Mode ON)]
                                 │
                                 ▼ (항상 동일 AZ의 FW/GWLBE로 해시 고정!)
[Inspection VPC (AZ-a)] ─▶ [GWLB Endpoint] ─(GENEVE UDP 6081)─▶ [GWLB] ─▶ [NGFW Fleet]
                                 │
                                 ▼ (검사 완료 후)
                    [NAT Gateway / IGW] ──▶ Internet (또는 Spoke VPC B)
```

1. **TGW Appliance Mode의 결정적 역할**:
   - 일반 TGW는 발신지 AZ를 유지하려 시도하지만, 대상 VPC의 응답 트래픽이 다른 AZ에서 출발할 경우 비대칭 경로(Asymmetric Routing)가 발생합니다.
   - Stateful 방화벽은 `SYN` 패킷을 보지 못한 상태에서 `SYN-ACK`만 받으면 **세션 테이블 불일치로 패킷을 드롭**합니다.
   - Inspection VPC의 TGW Attachment에 **`ApplianceModeSupport: enable`** 을 켜면 TGW가 5-tuple 해시로 요청과 응답을 **반드시 동일한 AZ의 ENI**로 고정합니다.
2. **GWLB (Gateway Load Balancer) & GENEVE (UDP 6081)**:
   - L3/L4 투명 로드밸런서로, 원본 패킷의 Src/Dst IP를 건드리지 않고 **GENEVE 헤더(UDP 6081)** 로 감싸 방화벽 Auto Scaling 그룹에 전달합니다.
   - 방화벽이 패킷을 Drop/Allow 처리한 뒤 다시 GWLB → **GWLBE(Interface Endpoint)** 로 돌려보냅니다.

> **🎯 실전/시험 함정**: "중앙 Inspection VPC에 서드파티 Stateful 방화벽을 다중 AZ로 구축했는데, 간헐적으로 TCP 연결이 타임아웃(Timeout)되며 드롭된다" → 99% **`TGW Appliance Mode` 미활성화**가 원인입니다!

### 2.3 Direct Connect Gateway & BGP Communities (`7224:*`) 정밀 제어

온프레미스 데이터센터에서 AWS로 이중화된 Direct Connect(Active/Active 또는 Active/Passive)를 연결할 때, **AWS → 온프레미스 방향(Return Traffic)** 의 경로 우선순위는 다음 순서로 결정됩니다.

1. **Longest Prefix Match (가장 긴 프리픽스 일치)**: `/25`가 `/24`보다 무조건 우선 (BGP 속성 무시!).
2. **AWS BGP Local Preference Communities**:
   - **`7224:7300`** (High Preference — **Active 기본 경로로 선택**)
   - **`7224:7200`** (Medium Preference)
   - **`7224:7100`** (Low Preference — **Passive 백업 경로로 지정**)
3. **AS_PATH Prepending**: Local Preference가 동일할 때 AS 번호 반복 횟수가 짧은 경로 선택.
4. **MED (Multi-Exit Discriminator)**: 같은 AS 내에서만 비교.

* **Public VIF Scope Communities** (Public VIF를 통해 AWS 퍼블릭 서비스 IP 광고 범위 제한):
  - `7224:9100`: 연결된 **로컬 리전** 프리픽스만 수신
  - `7224:9200`: **동일 대륙(Continent)** 내 모든 리전 프리픽스 수신
  - `7224:9300`: **전 세계(Global)** 모든 AWS 리전 프리픽스 수신

> **🎯 실전/시험 함정**:
> - 온프렘 라우터에서 백업 회선에 `AS_PATH`를 5번 Prepend했더라도, 주 회선과 백업 회선에 각각 `7224:7300` / `7224:7100`이 다르게 설정되어 있거나 **주 회선이 `/24`, 백업 회선이 `/25`로 더 쪼개진(Specific) 프리픽스를 광고하면 백업 회선으로 트래픽이 쏠립니다!**
> - Direct Connect 자체는 기본적으로 **평문 전송**이므로 금융/규제 환경에서 전송 중 암호화가 필요하면 **MACsec(L2, 전용 포트 10G/100G)** 또는 **DX Public VIF 위 AWS Site-to-Site VPN(IPsec)** 을 구성해야 합니다.

### 2.4 AWS PrivateLink vs VPC Peering vs TGW (Overlapping CIDR 해법)

| 연결 방식 | CIDR 중복 허용 | 전이적 라우팅(Transitive) | 노출 범위 | 대표 유스케이스 |
| :--- | :---: | :---: | :--- | :--- |
| **VPC Peering** | **불가** | **불가** | 양쪽 VPC 전체/서브넷 | 소수 VPC 간 저지연·무료 대역폭 통신 |
| **Transit Gateway** | **불가** | **가능** (허브-스포크) | 라우팅 테이블 연결 VPC 전체 | 수십~수백 개 사내 VPC + 온프렘 통합 |
| **AWS PrivateLink** | **허용!** | N/A (단방향 서비스 노출) | **NLB 특정 포트 1개만** | **M&A 기업 간 IP 충돌**, B2B SaaS 제공, 외부 파트너 연동 |

### 2.5 Route 53 Resolver 하이브리드 DNS 아키텍처

* **Inbound Endpoint (온프렘 → AWS)**: 온프렘 DNS 서버가 `app.internal.aws` 질의를 Conditional Forwarder로 Inbound Endpoint ENI IP에 전달 → AWS Private Hosted Zone 해석.
* **Outbound Endpoint + Forwarding Rules (AWS → 온프렘)**: AWS VPC 내 EC2/ECS가 `erp.onprem.local`을 질의하면, VPC 기본 DNS(`.2`)가 Outbound Endpoint를 통해 온프렘 DNS 서버로 전달.
* **전사 확장 패턴**: Outbound Endpoint와 Forwarding Rule은 **Network 계정 1곳에만** 만들고 **AWS RAM**으로 수백 개 워크로드 VPC에 Rule을 공유(Associate)하면 계정마다 Endpoint를 만들 필요가 없어 비용과 운영을 90% 이상 절감합니다.

---

## 3. 하이브리드 감사 · 보안 모니터링 · 장애 대응 플레이북

### 3.1 조직 단위 보안 가시성 4대 축

1. **AWS CloudTrail (Organization Trail)**: Management Account(또는 위임 관리자)에서 단 한 번 설정으로 **조직 내 현재 및 향후 생성되는 모든 계정의 모든 리전 API 로그**를 중앙 `Log Archive` 계정의 Object Lock(WORM) S3 버킷으로 수집.
2. **AWS Config Aggregator + Conformance Packs**: 수백 개 계정의 리소스 구성 변경 이력과 규정 준수(PCI-DSS, HIPAA, ISMS-P) 상태를 단일 대시보드로 집계.
3. **Amazon GuardDuty + AWS Security Hub (Delegated Admin)**: AI/ML 기반 위협 탐지(S3 이상 접근, EKS 런타임, RDS 로그인 공격, Lambda 악성 호출)를 Security Hub의 **ASFF(AWS Security Finding Format)** 표준으로 통합하고 EventBridge → Lambda/SSM Automation으로 자동 격리.
4. **Amazon VPC Lattice**: 여러 계정과 VPC(심지어 **IP가 겹치는 VPC나 EKS/ECS/Lambda 혼합**)에 걸친 L7 애플리케이션 계층 서비스 간 통신을 라우팅 테이블이나 TGW 복잡성 없이 제로 트러스트 Auth Policy로 연결합니다.

### 3.2 Domain 1 실전 트러블슈팅 체크리스트

| 장애 증상 | 1차 점검 대상 | 근본 원인 및 해결책 |
| :--- | :--- | :--- |
| **온프렘에서 AWS Private Hosted Zone 해석 실패** | Route 53 Inbound Endpoint SG (UDP/TCP 53) & 온프렘 Forwarder | 온프렘 DNS가 VPC `.2` 주소로 직접 질의 시도함 (`.2`는 VPC 내부 전용) → **Inbound Endpoint ENI IP**로 포워딩 수정 |
| **Inspection VPC 도입 후 간헐적 연결 끊김** | TGW Attachment `ApplianceModeSupport` & GWLB Health Check | 비대칭 라우팅 드롭 → **TGW Appliance Mode 활성화** 및 GWLBE 라우팅 테이블 `0.0.0.0/0` 재검증 |
| **SCP 적용 후 IAM/CloudFront 작업 전체 실패** | 리전 제한 SCP `NotAction` 목록 | 글로벌 서비스(`iam`, `sts`, `cloudfront`, `route53`, `organizations`)가 `us-east-1`에서 동작하므로 `NotAction` 예외 추가 |
| **BGP Prepending에도 DX 백업 회선으로 트래픽 유입** | Prefix 길이 & BGP Local Preference (`7224:7300`) | 백업 회선 프리픽스가 더 구체적(`/25` vs `/24`)이거나 Community 미설정 확인 |


---

## 4. 실전 엔터프라이즈 네트워킹 & IAM 심화 시나리오 (Deep-Dive Scenarios)

### 4.1 AWS Cloud WAN Core Network Policy 실전 JSON 구조

엔터프라이즈에서 전 세계 3개 리전(`ap-northeast-2`, `us-east-1`, `eu-west-1`)에 걸쳐 `prod`, `shared`, `dev` 세그먼트를 분리하고, `prod` ↔ `dev` 직접 통신은 차단하되 모두 `shared` 세그먼트의 보안 검사(Inspection VPC)를 경유하도록 선언하는 **Core Network Policy** 예시입니다.

```json
{
  "version": "2021.12",
  "core-network-configuration": {
    "vpn-ecmp-support": true,
    "asn-ranges": ["64512-65534"],
    "edge-locations": [
      { "location": "ap-northeast-2" },
      { "location": "us-east-1" },
      { "location": "eu-west-1" }
    ]
  },
  "segments": [
    { "name": "prod", "require-attachment-acceptance": true, "isolate-attachments": true },
    { "name": "dev", "require-attachment-acceptance": false },
    { "name": "shared", "isolate-attachments": false }
  ],
  "attachment-policies": [
    {
      "rule-number": 100,
      "condition-logic": "or",
      "conditions": [{ "type": "tag-value", "operator": "equals", "key": "env", "value": "prod" }],
      "action": { "association-method": "constant", "segment": "prod" }
    },
    {
      "rule-number": 200,
      "conditions": [{ "type": "tag-value", "operator": "equals", "key": "env", "value": "dev" }],
      "action": { "association-method": "constant", "segment": "dev" }
    }
  ],
  "segment-actions": [
    {
      "action": "share",
      "mode": "attachment-route",
      "segment": "shared",
      "share-with": ["prod", "dev"]
    }
  ]
}
```

### 4.2 IAM Policy Evaluation Logic 7단계 완전 해부 (Cross-Account vs Same-Account)

시험에서 "A 계정의 Role이 B 계정의 KMS로 암호화된 S3 객체를 읽으려는데 `AccessDenied`가 뜬다"는 시나리오가 매우 자주 출제됩니다. **동일 계정(Same-Account)** 과 **교차 계정(Cross-Account)** 의 평가 규칙 차이를 정확히 구분해야 합니다.

| 평가 규칙 | 동일 계정 (Same-Account) | 교차 계정 (Cross-Account) |
| :--- | :--- | :--- |
| **기본 허용 조건** | Identity Policy **또는** Resource Policy 중 하나만 `Allow`해도 허용 | Identity Policy **AND** Resource Policy **양쪽 모두** `Allow` 필수! |
| **KMS Key Policy** | Key Policy에 `Enable IAM User Permissions`가 있으면 IAM Policy만으로 위임 가능 | **KMS Key Policy에서 외부 계정을 명시 허용 + 외부 계정의 IAM Policy에서 `kms:Decrypt` 허용 양쪽 필수!** |
| **명시적 `Deny` 우선** | SCP / RCP / Permission Boundary / Session / Identity / Resource 중 **어디든 1곳이라도 `Deny`면 무조건 거부** | 동일 (양쪽 계정의 SCP/RCP 모두 통과해야 함) |

### 4.3 Confused Deputy (혼동된 대리자) 문제와 해결책 (`aws:SourceArn`, `aws:SourceAccount`)

* **시나리오**: CloudTrail, Config, S3 Replication, EventBridge 같은 AWS 서비스 주체(`s3.amazonaws.com` 등)가 내 계정 리소스에 접근할 수 있도록 Resource Policy를 열 때, 악의적인 제3자가 자신의 계정에서 해당 AWS 서비스를 트리거해 내 버킷에 접근하도록 악용할 수 있습니다.
* **방어 코드 (필수 Condition 키)**:
  ```json
  "Condition": {
    "StringEquals": {
      "aws:SourceAccount": "123456789012"
    },
    "ArnLike": {
      "aws:SourceArn": "arn:aws:cloudtrail:ap-northeast-2:123456789012:trail/*"
    }
  }
  ```

### 4.4 대규모 하이브리드 DNS & IPv6 전환 아키텍처

1. **Split-Horizon DNS (내부/외부 동일 도메인 분기)**:
   - Public Hosted Zone(`api.company.com`) → 외부 사용자는 CloudFront/ALB 공인 IP로 안내.
   - Private Hosted Zone(`api.company.com`) → 사내 VPC 및 온프레미스(Route 53 Inbound Endpoint 경유) 사용자는 내부 사설 ALB/PrivateLink IP로 안내.
2. **IPv6 Dual-Stack VPC & Egress-Only IGW**:
   - IPv4 주소 고갈(`/16` 부족)을 해결하기 위해 서브넷에 `/64` IPv6 CIDR을 할당하고, 프라이빗 서브넷의 아웃바운드 IPv6 통신은 NAT Gateway(유료) 대신 **Egress-Only Internet Gateway (완전 무료, 인바운드 차단)** 를 사용합니다.
   - 기존 IPv4 전용 온프레미스/레거시 서버와 통신할 때는 **DNS64 + NAT64 (NAT Gateway 지원)** 로 IPv6 전용 파드/인스턴스가 IPv4 엔드포인트에 투명하게 접속합니다.


---

## 5. 엔터프라이즈 IAM · KMS · 하이브리드 보안 심층 아키텍처 (Deep Architecture)

### 5.1 AWS IAM Identity Center (SSO) + SCIM + ABAC 전사 통합 설계

대규모 엔터프라이즈(100~1,000+ AWS 계정)에서 Okta, Microsoft Entra ID, Ping Identity 같은 외부 IdP와 연동할 때 **계정별 개별 IAM Identity Provider(SAML) 생성 방식은 운영 한계**에 부딪힙니다.

| 비교 항목 | 구식 계정별 SAML IdP 연동 | 최신 AWS IAM Identity Center (Delegated Admin) |
| :--- | :--- | :--- |
| **IdP 연동 지점** | 모든 AWS 계정에 각각 SAML Metadata 등록 | **조직 단 1곳**에만 SAML 2.0 + SCIM 연동 |
| **사용자/그룹 동기화** | 수동 또는 커스텀 Lambda 스크립트 | **SCIM v2.0** 프로토콜로 입사·부서이동·퇴사 시 실시간 자동 프로비저닝/해지 |
| **권한 배포** | 계정마다 동일한 IAM Role을 CloudFormation으로 복제 | **Permission Set**을 정의해 OU/계정/그룹에 중앙 할당 |
| **동적 세분화 (ABAC)** | 직무별 수백 개 역할 생성 필요 | IdP 속성(`CostCenter`, `Team`) → `aws:PrincipalTag` 자동 매핑 |

```json
// [ABAC Permission Set 인라인 정책 예시]
// 사용자의 IdP 속성(aws:PrincipalTag/Project)과 리소스 태그(aws:ResourceTag/Project)가 일치할 때만 EC2/RDS 제어 허용
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowManageProjectResourcesByTag",
      "Effect": "Allow",
      "Action": ["ec2:*", "rds:*"],
      "Resource": "*",
      "Condition": {
        "StringEquals": {
          "aws:ResourceTag/Project": "${aws:PrincipalTag/Project}"
        }
      }
    },
    {
      "Sid": "DenyModifyingProjectTagItself",
      "Effect": "Deny",
      "Action": ["ec2:CreateTags", "ec2:DeleteTags", "rds:AddTagsToResource", "rds:RemoveTagsFromResource"],
      "Resource": "*",
      "Condition": {
        "ForAnyValue:StringEquals": {
          "aws:TagKeys": ["Project", "Environment"]
        }
      }
    }
  ]
}
```

> **🎯 실전/시험 함정**: ABAC 정책에서 사용자가 **`ec2:CreateTags`로 자신의 리소스 태그를 다른 팀 프로젝트명으로 바꿔치기하는 권한 상승**을 막으려면, 반드시 위 예시처럼 **`Project`/`Environment` 태그 키 수정 자체를 명시적 `Deny`** 해야 합니다!

### 5.2 AWS KMS 교차 계정 · Multi-Region Key · Custom Key Store 심층 설계

1. **교차 계정(Cross-Account) AMI / EBS / RDS 스냅샷 암호화 공유**:
   - 기본 AWS 관리형 키(`aws/ebs`, `aws/rds`)로 암호화된 스냅샷은 **절대 다른 AWS 계정과 공유할 수 없습니다!**
   - 반드시 **Customer Managed Key (CMK)** 로 암호화한 뒤, ① KMS Key Policy에서 대상 계정에 `kms:Decrypt`, `kms:CreateGrant`, `kms:DescribeKey`를 허용하고, ② 대상 계정에서 재암호화(CopySnapshot)하여 사용해야 합니다.
2. **KMS Custom Key Store (AWS CloudHSM vs External Key Store - XKS)**:
   - **CloudHSM Key Store**: FIPS 140-3 Level 3 전용 하드웨어 보안 모듈을 고객 VPC 내부에 두고 KMS API로 투명하게 사용.
   - **External Key Store (XKS)**: 암호화 키가 AWS 인프라 내부로 단 한 번도 들어오지 않고 고객 온프레미스 HSM(Thales/Entrust)에 머무르며, XKS Proxy를 통해 복호화 요청마다 외부 승인을 받음 (극단적 금융/국방 규제용 — 지연시간 증가 및 가용성 주의).

### 5.3 AWS Organizations SCP 엔터프라이즈 실전 가드레일 6종 세트

```json
// 엔터프라이즈 프로덕션 OU 표준 방어 SCP (루트 차단 + 보안 도구 보호 + 퍼블릭 S3 차단 + IMDSv2 강제 + EBS 암호화 강제)
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyRootUser",
      "Effect": "Deny",
      "Action": "*",
      "Resource": "*",
      "Condition": { "StringLike": { "aws:PrincipalArn": ["arn:aws:iam::*:root"] } }
    },
    {
      "Sid": "ProtectSecurityServices",
      "Effect": "Deny",
      "Action": [
        "cloudtrail:StopLogging", "cloudtrail:DeleteTrail",
        "guardduty:DeleteDetector", "guardduty:DisassociateFromAdministratorAccount",
        "config:StopConfigurationRecorder", "config:DeleteDeliveryChannel",
        "securityhub:DisableSecurityHub"
      ],
      "Resource": "*"
    },
    {
      "Sid": "RequireIMDSv2OnEC2Launch",
      "Effect": "Deny",
      "Action": "ec2:RunInstances",
      "Resource": "arn:aws:ec2:*:*:instance/*",
      "Condition": { "StringNotEquals": { "ec2:MetadataHttpTokens": "required" } }
    },
    {
      "Sid": "DenyUnencryptedEBS",
      "Effect": "Deny",
      "Action": "ec2:CreateVolume",
      "Resource": "*",
      "Condition": { "Bool": { "ec2:Encrypted": "false" } }
    }
  ]
}
```

---

## 6. 엔터프라이즈 멀티 리전 하이브리드 네트워킹 심층 엔지니어링

### 6.1 Transit Gateway (TGW) Route Table 격리 & Blackhole 라우팅 패턴

단일 리전 내에서도 수십 개의 VPC가 연결될 때 **모든 VPC가 서로 통신하면 보안 위반**입니다. TGW Route Table을 목적별로 분리해 **논리적 네트워크 세그멘테이션**을 구현합니다.

| TGW Route Table | 연결된 Attachment (Association) | 전파(Propagation) 대상 | 라우팅 규칙 요약 |
| :--- | :--- | :--- | :--- |
| **`Prod-RT`** | Prod VPCs | Shared Services VPC, DXGW | `10.0.0.0/8` → Inspection VPC(또는 Blackhole로 Dev 대역 차단), `0.0.0.0/0` → Inspection VPC |
| **`NonProd-RT`** | Dev/Staging VPCs | Shared Services VPC, DXGW | Prod CIDR 대역 → **Blackhole** (완전 차단!), Dev 간 통신만 허용 |
| **`Inspection-RT`** | Inspection VPC (Appliance Mode ON) | Prod, NonProd, Shared, DXGW | 검사 완료된 패킷을 최종 목적지 VPC/DXGW로 전달 |
| **`DX-RT`** | Direct Connect Gateway (Transit VIF) | Prod, NonProd, Shared | 온프레미스 → Inspection VPC 우선 경유 후 Spoke VPC 전달 |

### 6.2 Direct Connect MACsec · BFD · Active/Active ECMP 엔지니어링

1. **MACsec (IEEE 802.1AE)**: Dedicated Direct Connect **10Gbps / 100Gbps** 물리 포트에서 L2 계층 와이어 속도 암호화(AES-GCM-256) 제공 — IPsec VPN의 1.25Gbps 터널 속도 제한 없이 **100Gbps 전체 대역폭 암호화** 달성!
2. **BFD (Bidirectional Forwarding Detection)**: 기본 BGP Hold Timer(90초)는 링크 단절 감지에 최대 90초가 걸리지만, DX VIF에 **BFD (기본 300ms × 3 = ~1초)** 를 활성화하면 회선 장애 시 **1초 미만으로 BGP 세션을 끊고 백업 회선으로 즉시 페일오버**합니다.
3. **ECMP (Equal-Cost Multi-Path)**: 두 개의 Active DX 회선에 동일한 Prefix, 동일한 BGP Community(`7224:7300`), 동일한 `AS_PATH` 길이를 광고하면 AWS가 트래픽을 두 회선으로 균등 분산(20Gbps 합산 대역폭)합니다.

### 6.3 대규모 VPC IPAM (IP Address Manager) & BYOIP 설계

- 수백 개 계정이 각자 `10.0.0.0/16`을 만들면 나중에 TGW/Cloud WAN 연동 시 **CIDR 충돌**로 전체 네트워크를 재구축해야 합니다.
- **Amazon VPC IPAM**을 Organizations 위임 관리자(Network 계정)에서 운영하면:
  - 전사 IP Pool 계층(`Global 10.0.0.0/8` → `APAC 10.10.0.0/12` → `Prod 10.10.0.0/16`)을 자동 할당하고 중복 할당을 원천 차단합니다.
  - **IPAM Public IP Insights**로 조직 전체의 미사용 Elastic IP 및 공인 IP 노출 현황을 단일 대시보드에서 감사할 수 있습니다.
  - 기존 회사가 보유한 공인 IPv4 대역(`/24` 이상)을 AWS로 가져와 쓰는 **BYOIP (Bring Your Own IP)** 도 IPAM으로 통합 관리합니다.

### 6.4 AWS Verified Access vs Client VPN vs Site-to-Site VPN

| 원격 접속 솔루션 | 기반 아키텍처 | 적합 시나리오 & 시험 키워드 |
| :--- | :--- | :--- |
| **AWS Verified Access** | **VPN 없는(VPN-less) Zero Trust L7 프록시** | 사내 웹 앱을 Okta/Entra ID + CrowdStrike/Jamf 디바이스 신뢰 점수 기반으로 인터넷에서 안전 접속 |
| **AWS Client VPN** | 관리형 **OpenVPN** (SSL/TLS) | 엔지니어가 사내 **SSH, RDP, DB 포트(L3/L4)** 에 직접 붙어야 할 때 (AD/SAML 인증 + Split-Tunnel 지원) |
| **AWS Site-to-Site VPN** | 관리형 **IPsec** 터널 (터널당 1.25Gbps) | 본사/지사 데이터센터 라우터와 AWS VGW/TGW 연결, DX 장애 대비 백업 터널 |


---

## 7. 엔터프라이즈 멀티 계정 · 하이브리드 네트워킹 실전 CloudFormation & CLI 아키텍처 랩

### 7.1 AWS Control Tower + CfCT 기반 멀티 계정 보안 베이스라인 자동화

실제 대기업 환경에서는 신규 서비스 계정이 발급될 때마다 **① CloudTrail 조직 로깅 편입, ② GuardDuty/Security Hub 위임 계정 연동, ③ 기본 VPC 삭제 및 IPAM 할당, ④ S3 퍼블릭 액세스 전사 차단, ⑤ IAM Identity Center Permission Set 바인딩**이 100% 자동으로 완료되어야 합니다.

```yaml
# [CloudFormation StackSet 템플릿 예시: 신규 계정 편입 시 자동 배포되는 보안 가드레일]
AWSTemplateFormatVersion: '2010-09-09'
Description: Enterprise Baseline Security Guardrails (S3 Public Access Block + EBS Default Encryption + IMDSv2)

Resources:
  AccountS3PublicAccessBlock:
    Type: AWS::S3::AccountPublicAccessBlock
    Properties:
      BlockPublicAcls: true
      BlockPublicPolicy: true
      IgnorePublicAcls: true
      RestrictPublicBuckets: true

  DefaultEBSEncryptionLambdaRole:
    Type: AWS::IAM::Role
    Properties:
      AssumeRolePolicyDocument:
        Version: '2012-10-17'
        Statement:
          - Effect: Allow
            Principal: { Service: lambda.amazonaws.com }
            Action: sts:AssumeRole
      ManagedPolicyArns:
        - arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
      Policies:
        - PolicyName: EnableEBSEncryptionByDefault
          PolicyDocument:
            Version: '2012-10-17'
            Statement:
              - Effect: Allow
                Action:
                  - ec2:EnableEbsEncryptionByDefault
                  - ec2:ModifyEbsDefaultKmsKeyId
                Resource: "*"
```

### 7.2 Inspection VPC + GWLB + Network Firewall 라우팅 테이블 완전 해부

`SAP-C03` 시험에서 가장 고난도로 출제되는 **중앙 Inspection VPC의 서브넷별 라우팅 테이블 구성**을 패킷 흐름대로 정확히 이해해야 합니다.

```
[1] Spoke VPC Private Subnet (10.1.1.0/24)
    └── Route: 0.0.0.0/0 ──▶ TGW Attachment (Spoke)

[2] TGW Route Table (Spoke-RT)
    └── Route: 0.0.0.0/0 ──▶ TGW Attachment (Inspection VPC - Appliance Mode: ENABLED!)

[3] Inspection VPC - TGW Attachment Subnet (AZ-a: 10.255.0.0/28, AZ-b: 10.255.0.16/28)
    └── Route: 0.0.0.0/0 ──▶ GWLBE (동일 AZ의 Gateway Load Balancer Endpoint!)
    └── Route: 10.0.0.0/8 ──▶ GWLBE (East-West VPC 간 통신도 반드시 방화벽 경유!)

[4] Inspection VPC - Firewall / GWLBE Subnet (AZ-a: 10.255.1.0/28)
    └── 인터넷 아웃바운드(Egress): 0.0.0.0/0 ──▶ NAT Gateway (동일 AZ의 Public Subnet!)
    └── 사내 내부망(East-West):   10.0.0.0/8 ──▶ TGW Attachment (Inspection)

[5] Inspection VPC - Public Subnet (NAT Gateway 위치, AZ-a: 10.255.2.0/28)
    └── Route: 0.0.0.0/0 ──▶ Internet Gateway (IGW)
    └── Route: 10.0.0.0/8 ──▶ GWLBE (인터넷 응답 복귀 패킷도 반드시 동일 AZ 방화벽 경유!)
```

> **🎯 실전/시험 함정 (Ingress / Egress 비대칭 완전 정복)**:
> - **5번(Public Subnet)** 에 `10.0.0.0/8 → GWLBE` 경로가 빠지고 기본 `local` 경로만 있으면, NAT Gateway로 돌아온 응답 패킷이 방화벽(GWLBE)을 거치지 않고 곧장 TGW Attachment로 빠져나가 Stateful 방화벽 세션이 깨집니다!
> - 반대로 **3번(TGW Subnet)** 과 **4번(GWLBE Subnet)** 의 NAT Gateway가 서로 다른 AZ에 있으면 Cross-AZ 비용과 비대칭 드롭이 동시에 발생하므로, **반드시 각 AZ마다 `TGW ENI — GWLBE — NAT GW` 3종 세트를 1:1:1로 수직 정렬**해야 합니다.

### 7.3 Direct Connect Gateway + 다중 리전 + 온프레미스 BGP 장애조치 시나리오

| 장애 시나리오 | 장애 감지 메커니즘 | 전환 소요 시간 | 아키텍처 개선 포인트 |
| :--- | :--- | :---: | :--- |
| **주 DX 물리 회선 단절 (BGP Hold Timer 기본 90초)** | BGP Keepalive 타임아웃 | 최대 **90초** | **BFD (Bidirectional Forwarding Detection)** 활성화 시 **1초 미만** 전환! |
| **DX Location (코로케이션) 전체 정전** | 단일 DX Location 2회선 모두 다운 | 복구 불가 (단일 장애점!) | **서로 다른 2개 이상의 DX Location**에 각각 회선 구성 (**Maximum Resiliency = 99.99% SLA** — 4개 연결) |
| **DX 비용 최소화 + 장애 시 백업 필수** | DX 1회선 다운 시 BGP 경로 회수 | 수 초~수십 초 | **DX 1회선 + Site-to-Site VPN (IPsec over Internet) 백업** (단, VPN은 최대 1.25Gbps 대역폭 한계 주의!) |
| **온프렘에서 AWS로 보낸 트래픽이 백업 VPN으로 돌아옴** | AWS → 온프렘 BGP 우선순위 | — | DX Private VIF/Transit VIF에 BGP Community **`7224:7300`** 적용 및 VPN보다 구체적인 Prefix 광고 |

### 7.4 엔터프라이즈 DNS 복합 장애 진단 매트릭스

1. **Private Hosted Zone (PHZ)가 다른 계정의 VPC에서 해석되지 않음**:
   - 원인: PHZ는 생성한 계정의 VPC에만 기본 연결됨.
   - 해결: `aws route53 create-vpc-association-authorization` (PHZ 소유 계정) → `aws route53 associate-vpc-with-hosted-zone` (타 계정 VPC) 실행! (또는 **AWS RAM** 으로 Outbound Resolver Rule 공유).
2. **Route 53 Resolver Outbound Rule 무한 루프(DNS Loop)**:
   - 원인: 온프레미스 DNS(`10.0.0.5`)로 `corp.local`을 포워딩하는 Rule이 걸린 VPC의 Inbound Endpoint(`10.1.0.10`)로 온프렘 DNS가 다시 `corp.local`을 포워딩함.
   - 해결: 도메인 네임스페이스 분리(`aws.corp.local` vs `onprem.corp.local`) 또는 조건부 포워딩 예외 지정.
3. **VPC 내 EC2에서 PrivateLink(Interface Endpoint) 접속 시 공인 IP로 나감**:
   - 원인: VPC 설정에서 **`enableDnsHostnames`** 또는 **`enableDnsSupport`** 가 꺼져 있거나, Endpoint 생성 시 **Private DNS Name** 옵션을 비활성화함.
   - 해결: VPC DNS 2대 속성 활성화 + Interface Endpoint `PrivateDnsEnabled: true` 설정.


---

## 8. 엔터프라이즈 거버넌스 · 네트워크 보안 심화 실전 Q&A & CLI 플레이북 (30,000자+ 완결)

### 8.1 AWS Organizations 위임 관리자(Delegated Administrator) 전체 매트릭스

보안 모범 사례상 **Management Account(루트 결제 계정)** 에는 워크로드나 일상 보안 운영자가 로그인하지 않습니다. 아래 서비스들은 반드시 전담 `Security/Audit` 또는 `Shared Services` 계정에 위임 관리자를 지정해 운영합니다.

| 서비스 | 권장 위임 계정 | 위임 시 핵심 이점 & 자동화 효과 |
| :--- | :--- | :--- |
| **Amazon GuardDuty** | Security Tooling (Audit) | 신규 계정이 조직에 편입되면 자동으로 GuardDuty 탐지 활성화 + 모든 Finding 중앙 집계 |
| **AWS Security Hub** | Security Tooling (Audit) | 전 계정의 CIS/PCI/AWS Foundational 점수 통합 관리 + 중앙 EventBridge 자동 복구 |
| **AWS Config & Conformance Packs** | Security Tooling (Audit) | 전 계정의 리소스 구성 변경 이력 및 규정 준수 상태를 `Config Aggregator`로 단일 조회 |
| **AWS CloudTrail** | Log Archive / Security | Organization Trail 1개로 모든 계정·모든 리전 API 로그를 불변 S3(Object Lock)로 수집 |
| **AWS Firewall Manager** | Network / Security | 전사 WAFv2, Shield Advanced, Network Firewall, VPC Security Group 기준선 강제 배포 |
| **AWS CloudFormation StackSets** | Shared Services / Platform | Management Account 로그인 없이 `--call-as DELEGATED_ADMIN`으로 전사 IaC 배포 |
| **Amazon VPC IPAM** | Network | 전사 IPv4/IPv6 CIDR 풀 관리 및 계정 간 CIDR 충돌 원천 차단 |
| **AWS IAM Access Analyzer** | Security Tooling (Audit) | 조직 전체 S3·KMS·IAM Role의 외부 노출 및 90일 미사용 권한 자동 감사 |

### 8.2 대규모 하이브리드 네트워크 보안 & 패킷 검증 실전 CLI

```bash
# 1. VPC Reachability Analyzer: Spoke EC2 -> TGW -> Inspection VPC -> Target RDS 경로에서
# 어느 Security Group, NACL, 또는 Route Table이 패킷을 막고 있는지 실제 패킷 전송 없이 정적 수학 검증!
aws ec2 create-network-insights-path \
  --source eni-0a1b2c3d4e5f00001 \
  --destination eni-0a1b2c3d4e5f00002 \
  --protocol tcp --destination-port 5432

aws ec2 start-network-insights-analysis \
  --network-insights-path-id nip-0123456789abcdef0

# 2. Transit Gateway Network Manager: 글로벌 TGW + Cloud WAN + DX + VPN 토폴로지 및 BGP 상태 추적
aws networkmanager get-network-routes \
  --global-network-id global-network-0123456789abcdef0 \
  --route-table-identifier '{"CoreNetworkSegmentEdge":{"CoreNetworkId":"core-network-xxx","SegmentName":"prod","EdgeLocation":"ap-northeast-2"}}'
```

### 8.3 IAM Cross-Account + Resource Policy + SCP 트러블슈팅 5대 함정

1. **S3 버킷 정책에 `Principal: "*"` 와 `Condition: StringNotEquals aws:PrincipalOrgID` 사용 시 AWS 서비스 차단**:
   - CloudTrail, Config, ALB Access Logs가 S3에 로그를 쓸 때 해당 AWS 서비스 주체에는 `aws:PrincipalOrgID` 키가 없습니다.
   - 반드시 **`BoolIfExists: { "aws:PrincipalIsAWSService": "false" }`** 를 함께 걸어 AWS 서비스 주체는 통과시켜야 합니다!
2. **`iam:PassRole` 누락으로 인한 ECS/EC2/Lambda/Glue 배포 실패**:
   - 개발자가 `lambda:CreateFunction`이나 `ec2:RunInstances` 권한은 있는데 해당 리소스에 붙일 Execution Role에 대한 **`iam:PassRole`** 권한이 없으면 배포가 거부됩니다.
   - 최소 권한 원칙상 `iam:PassRole`에는 항상 `Condition: { "StringEquals": { "iam:PassedToService": "lambda.amazonaws.com" } }` 를 붙여 권한 상승을 막습니다.
3. **STS 세션 지속 시간(MaxSessionDuration) 초과**:
   - 기본 Role 최대 세션 시간은 **1시간(3,600초)** 이며 최대 **12시간(43,200초)** 까지 늘릴 수 있습니다. 단, IAM User가 아닌 **Role Chaining(Role A → Role B AssumeRole)** 시에는 AWS 강제 제한으로 **최대 1시간**을 넘길 수 없습니다!
4. **VPC Endpoint Policy vs S3 Bucket Policy 교집합**:
   - S3 Gateway Endpoint에 기본 전체 허용 정책 대신 특정 버킷만 허용하는 Endpoint Policy를 걸었다면, 호출자 IAM Role이 다른 버킷(`my-temp-bucket`) 접근 권한이 있어도 **Endpoint Policy에서 차단**됩니다.
5. **Route 53 Resolver Inbound Endpoint의 Source IP 보안 그룹**:
   - 온프레미스 DNS 서버가 AWS Private Hosted Zone을 질의할 때 Inbound Endpoint의 Security Group에 온프레미스 DNS 서버 IP 대역으로부터의 **`TCP 53` 및 `UDP 53`** (대용량 DNSSEC/다수 레코드 응답 시 TCP 53 전환 필수!)을 모두 열어야 합니다.


---

## 9. 엔터프라이즈 멀티 계정 네트워크 · 보안 심층 사례 연구 (Case Study Walkthrough)

### 사례: 글로벌 제조사 A사의 150개 AWS 계정 랜딩존 및 하이브리드 망 통합 설계
- **배경 및 제약**:
  1. 본사 온프레미스(서울)와 3개 해외 지사(미국, 독일, 싱가포르)를 보유하며, 기존에 각 팀이 임의로 만든 VPC `10.0.0.0/16` 대역이 12개나 중복됨.
  2. 모든 인터넷 아웃바운드 트래픽은 중앙 보안팀의 L7 SNI/IPS 검사를 거쳐야 하며, AWS와 온프레미스 간 DNS 양방향 해석 필수.
  3. 150개 계정의 루트 사용자 차단, 리전 제한(`ap-northeast-2`, `us-east-1`, `eu-central-1`), 그리고 외부 조직으로의 S3 데이터 유출 원천 차단.
- **최종 `SAP-C03` 모범 아키텍처**:
  1. **거버넌스**: Control Tower + CfCT로 Core OU(`Security`, `Infrastructure`) 및 `Workloads OU` 분리. Organization **SCP**로 루트/리전 차단, **RCP**로 `aws:PrincipalOrgID` 외 S3/KMS 접근 차단.
  2. **글로벌 망**: 신규 VPC는 **Amazon VPC IPAM**으로 비중복 CIDR 할당 후 **AWS Cloud WAN** (`prod`, `nonprod`, `shared` 세그먼트)에 태그 기반 자동 부착 + **Service Insertion**으로 Inspection VPC(GWLB + Network Firewall) 강제 경유.
  3. **중복 CIDR 레거시 연동**: 기존 `10.0.0.0/16`이 겹치는 12개 레거시 VPC 간 API 호출은 **AWS PrivateLink** 또는 **Amazon VPC Lattice** 로 연결해 재IP 할당 없이 해결.
  4. **하이브리드 DNS & 전용선**: 서울 코로케이션 2곳에 **Direct Connect (Maximum Resiliency, BFD + MACsec)** + **DXGW** 연결, Network 계정 1곳의 Route 53 Inbound/Outbound Endpoint Rule을 **AWS RAM**으로 150개 계정에 공유.


### 9.1 엔터프라이즈 거버넌스 최종 점검 5계명
1. **Management Account 격리**: 워크로드 배포 금지, 오직 결제·Organizations 관리만 수행하고 보안/운영 서비스는 모두 Delegated Admin 계정으로 위임한다.
2. **예방(SCP/RCP) + 탐지(Config/GuardDuty) + 자동 복구(SSM)**: 콘솔 수동 수정 대신 CfCT/StackSets GitOps로 가드레일을 코드화한다.
3. **Inspection VPC 수직 정렬**: TGW Appliance Mode 활성화 + AZ별 `TGW ENI ↔ GWLBE ↔ NAT GW` 1:1 정렬로 비대칭 드롭을 0%로 만든다.
