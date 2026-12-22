# Domain 3: 인프라 · 네트워크 · 엣지 보안 (18%)

> **Domain 3 (Infrastructure Security, 18%)**
> 엣지 DDoS/L7 방어(WAF · Shield Advanced), VPC 내 심층 패킷 검사(AWS Network Firewall), **VPC Endpoint Policy를 통한 데이터 유출 방어**, 그리고 컴퓨팅·컨테이너(IMDSv2, SSM, EKS) 보안 강화가 핵심입니다.

![AWS SCS-C03 Network Defense](images/02_aws_sec_network.svg)

---

## 1. 엣지 보안: WAF · Shield Advanced · Firewall Manager

| 서비스 | 방어 계층 | 핵심 기능 및 `SCS-C03` 출제 포인트 |
| :--- | :---: | :--- |
| **AWS WAF** | **L7 (HTTP/HTTPS)** | SQLi, XSS, Bot Control, Geo-blocking, **Rate-based Rule**(IP당 5분 기준 요청 수 제한), CloudFront · ALB · API Gateway · AppSync 연결 |
| **AWS Shield Standard** | **L3 / L4** | 모든 AWS 고객에게 **무료 자동 적용** (SYN Flood, UDP Reflection 등 일반적 DDoS 방어) |
| **AWS Shield Advanced** | **L3 / L4 / L7** | Route 53, CloudFront, ALB, Global Accelerator, EIP 보호 · **24/7 SRT(Shield Response Team)** 지원 · **DDoS 비용 보호(Cost Protection)** · WAF 자동 완화 |
| **AWS Firewall Manager** | **중앙 정책 관리** | AWS Organizations 전체 계정에 **WAF Web ACL, Shield Advanced, Security Group, Network Firewall** 정책을 일괄 배포 및 신규 리소스 자동 적용 |

> **🎯 실전/시험 함정 — WAF Rate-based Rule & Origin 우회 방어**
> - CloudFront 뒤에 ALB가 있을 때 공격자가 CloudFront를 우회하여 ALB로 직접 요청할 수 있습니다. ALB의 Security Group에 **CloudFront Managed Prefix List**만 허용하고, CloudFront에서 커스텀 비밀 헤더(`X-Origin-Verify`)를 주입해 ALB Listener Rule에서 검증해야 완벽히 차단됩니다.
> - **Firewall Manager**를 사용하려면 반드시 **AWS Config가 모든 계정에 활성화**되어 있어야 합니다.

---

## 2. VPC 네트워크 방어: Security Group vs NACL vs Network Firewall

### Security Group vs Network ACL (NACL)
- **Security Group (SG)**: ENI 수준 적용, **Stateful**(인바운드 허용 시 응답 아웃바운드 자동 허용), **Allow 규칙만 존재**(Deny 불가), 타 SG ID 참조 가능.
- **Network ACL (NACL)**: 서브넷 수준 적용, **Stateless**(인바운드와 아웃바운드 규칙을 각각 명시해야 하며, 응답 트래픽을 위해 **Ephemeral Port 1024–65535** 허용 필요), Allow와 **Explicit Deny** 모두 지원, 규칙 번호(낮은 번호 우선) 순으로 평가.

### AWS Network Firewall (L3~L7 상태 저장 방화벽)
- Gateway Load Balancer(GWLB) 엔드포인트(`gwlb`)를 통해 라우팅 테이블에 삽입되는 완전 관리형 방화벽입니다.
- **Stateless Rule Group**: 5-tuple 기반 초고속 패킷 필터링 (Pass, Drop, Forward to Stateful).
- **Stateful Rule Group**: **Suricata 호환 IPS 시그니처**, 도메인 이름 기반 필터링(HTTP Host / TLS SNI), **Outbound TLS Inspection** 지원.
- **Inspection VPC + Transit Gateway**: 중앙 Inspection VPC에서 여러 Spoke VPC 간 East-West 및 North-South 트래픽을 검사할 때, 비대칭 라우팅을 막기 위해 **Transit Gateway Appliance Mode**를 반드시 활성화해야 합니다.

---

## 3. 사설 연결 및 데이터 유출(Exfiltration) 방어

공격자가 프라이빗 서브넷의 EC2를 장악한 뒤, **공격자 소유의 외부 AWS 계정 S3 버킷**으로 데이터를 몰래 업로드하는 것을 막는 것이 `SCS-C03`의 대표 고난도 시나리오입니다.

### VPC Endpoint Policy 기반 데이터 경계(Data Perimeter)
프라이빗 서브넷의 트래픽은 IGW가 아닌 **S3 Gateway Endpoint**를 통과합니다. 여기에 Endpoint Policy를 설정하여 **우리 조직(`aws:ResourceOrgID`)의 S3 버킷**으로만 접근을 제한합니다.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowOnlyOrgBucketsAndOrgPrincipals",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": "*",
      "Condition": {
        "StringEquals": {
          "aws:PrincipalOrgID": "o-1234567890",
          "aws:ResourceOrgID": "o-1234567890"
        }
      }
    }
  ]
}
```

### VPC 연결 기술 비교: Gateway Endpoint vs PrivateLink vs VPC Lattice

| 구분 | Gateway Endpoint | Interface Endpoint (PrivateLink) | AWS VPC Lattice |
| :--- | :--- | :--- | :--- |
| **대상 서비스** | **S3, DynamoDB** 전용 | 대부분 AWS 서비스, SaaS, 자체 NLB 서비스 | 마이크로서비스 (EC2, ECS, EKS, Lambda) |
| **동작 계층 / 방식** | L3 (라우팅 테이블 Prefix List) | **L4** (서브넷 내 사설 ENI 생성) | **L7** (Service Network, HTTP/HTTPS/gRPC) |
| **피어링/CIDR 중복** | 해당 없음 (동일 리전) | CIDR 중복 환경에서도 사설 통신 가능 | **VPC 피어링·TGW 불필요**, CIDR 중복 허용 |
| **보안 제어** | VPC Endpoint Policy | SG + VPC Endpoint Policy | **IAM Auth Policy (L7 제로 트러스트)** |
| **비용** | **무료** | 시간당 ENI 비용 + GB당 데이터 처리 비용 | 요청 수 및 데이터 처리량 과금 |

> **🎯 실전/시험 함정 — S3 Gateway Endpoint로 외부 버킷 유출 막기**
> - 프라이빗 서브넷에서 IGW/NAT를 제거하고 S3 Gateway Endpoint만 두었더라도, **Endpoint Policy가 기본(`Allow *`)이면 공격자 계정의 S3 버킷으로 데이터 업로드가 성공**합니다! 반드시 **`aws:ResourceOrgID`** 조건으로 조직 내 버킷만 허용해야 합니다. (단, Amazon Linux/Ubuntu 패키지 저장소 S3 버킷 접근이 필요할 경우 해당 리포지토리 버킷 ARN을 예외 허용해야 함)

---

## 4. 컴퓨팅, 컨테이너 및 관리 평면 강화 (Hardening)

- **EC2 IMDSv2 (Instance Metadata Service v2)**: SSRF(Server-Side Request Forgery) 공격으로 EC2 IAM Role 임시 자격 증명이 탈취되는 것을 막기 위해 세션 기반 토큰(`PUT /latest/api/token`)을 강제합니다.
  - 컨테이너(ECS/EKS) 환경에서는 호스트에서 컨테이너로 1홉 더 넘어가므로, 컨테이너가 호스트 IMDS에 접근하지 못하게 하려면 **`HttpPutResponseHopLimit=1`**로 제한하거나 **IRSA / EKS Pod Identity**를 사용해야 합니다.
- **AWS Systems Manager (SSM) Session Manager**: 인바운드 22(SSH)/3389(RDP) 포트, Bastion Host, SSH Key Pair 없이 IAM 권한만으로 안전하게 셸에 접속하며, **CloudTrail 감사 + KMS 암호화된 세션 로그를 S3/CloudWatch Logs**로 전송합니다.
- **EKS 보안 모범 사례**: Private Endpoint 활성화, Secrets의 KMS Envelope Encryption 활성화, Pod별 최소 권한 부여를 위한 **EKS Pod Identity** (또는 IRSA), Amazon Inspector/GuardDuty EKS Runtime Monitoring 연동.

```bash
# 기존 EC2 인스턴스에 IMDSv2 강제 적용 (IMDSv1 비활성화)
aws ec2 modify-instance-metadata-options \
  --instance-id i-0abc123def4567890 \
  --http-tokens required \
  --http-put-response-hop-limit 1 \
  --http-endpoint enabled
```

> **🎯 실전/시험 함정 — TGW Appliance Mode & IMDSv2 Hop Limit**
> - Transit Gateway를 통해 Inspection VPC의 Network Firewall로 트래픽을 보낼 때, 서로 다른 가용 영역(AZ) 간 비대칭 라우팅으로 패킷이 드롭되는 문제가 나오면 정답은 **TGW Attachment의 Appliance Mode 활성화**입니다.
> - EC2 위 Docker 컨테이너에서 IMDSv2 호출이 타임아웃(실패) 나는 문제는 기본 `HopLimit`이 `1`이기 때문이며, 컨테이너에 호스트 메타데이터 접근을 차단하려면 `1`을 유지하고 **Pod/Task IAM Role(IRSA/Task Role)**을 부여해야 합니다.


---

## 5. 실전 AWS Security Specialty (SCS-C02) 트러블슈팅 & 로그 분석 Lab

```sql
-- CloudTrail Lake / Athena: 지난 24시간 내 AccessDenied 또는 KMS 복호화 실패 이력 추적
SELECT eventTime, userIdentity.arn, eventSource, eventName, sourceIPAddress, errorCode, errorMessage
FROM cloudtrail_logs
WHERE eventTime >= date_format(current_timestamp - interval '24' hour, '%Y-%m-%dT%H:%i:%sZ')
  AND errorCode IN ('AccessDenied', 'UnauthorizedOperation', 'AccessDeniedException')
ORDER BY eventTime DESC
LIMIT 100;
```

### AWS 보안 트러블슈팅 5대 시나리오
1. **Cross-Account S3 `AccessDenied`**: 버킷 정책만 열어도 안 됨 → 호출자 IAM Role + S3 버킷 정책 + **S3 객체가 SSE-KMS로 암호화된 경우 KMS Key Policy + 호출자 `kms:Decrypt` 권한**까지 4곳 모두 허용되어야 함!
2. **ALB 뒤 EC2에서 WAF가 공격자 IP를 못 막고 ALB IP만 보임**: CloudFront/프록시 뒤라면 `X-Forwarded-For` 헤더를 읽도록 WAF IP Match 조건 설정.
3. **IAM Role이 `sts:AssumeRole` 불가**: Trust Policy(`Principal`) 누락 또는 외부 파트너 연동 시 **`sts:ExternalId`** 조건 불일치.
4. **S3 Bucket Policy 잠금(Lockout) 사고**: 잘못된 `Deny *` 버킷 정책으로 관리자까지 접근 불가 → **Management/Account Root User**로 로그인해서만 해당 버킷 정책을 삭제할 수 있음 (단, Organizations SCP가 Root까지 막지 않았을 때).
5. **Secrets Manager 자동 로테이션 실패**: Lambda 로테이션 함수가 프라이빗 서브넷의 RDS에 접근하지 못함 → **Secrets Manager VPC Endpoint (PrivateLink)** 생성 및 Lambda SG → RDS SG 인바운드 허용.

---

## 6. 중앙 Inspection VPC & AWS Network Firewall 심층 설계

### 6.1 Gateway Load Balancer (GWLB) + Network Firewall 라우팅 아키텍처
엔터프라이즈 환경에서 모든 Spoke VPC의 트래픽(East-West, Outbound Internet, Ingress)을 단일 지점에서 검사하려면 **Transit Gateway + Inspection VPC + AWS Network Firewall** 구조를 구성합니다.

1. **Ingress / Egress 비대칭 라우팅 방지 (Edge Association & Appliance Mode)**:
   - **단일 VPC 내 IGW Ingress 검사**: IGW에 연결된 **Ingress Routing Table**을 생성해, 공용 서브넷 CIDR로 향하는 인바운드 트래픽을 먼저 **GWLB Endpoint(`vpce-gwlb`)**로 보낸 뒤, Firewall 검사 후 실제 ALB/EC2 서브넷으로 전달합니다.
   - **Multi-VPC TGW 환경**: Spoke VPC(AZ-a)에서 나온 트래픽이 Inspection VPC의 Firewall(AZ-a)을 거쳤다면, 돌아오는 응답 패킷 역시 **동일한 AZ-a의 Firewall ENI**를 통과해야 상태 테이블(Stateful Table)에서 드롭되지 않습니다. 이를 위해 Inspection VPC의 Transit Gateway Attachment에서 반드시 **`ApplianceModeSupport: enable`**을 설정해야 합니다.

### 6.2 Stateless vs Stateful Rule Group 및 TLS Inspection / Domain Allowlist
| 규칙 엔진 | 처리 방식 및 기본 액션 | 핵심 기능 및 평가 순서 |
| :--- | :--- | :--- |
| **Stateless Rule Group** | 5-tuple(Src/Dst IP, Port, Protocol) 초고속 매칭 | `Pass`, `Drop`, **`Forward to stateful rule groups`** 중 선택 (매칭되지 않으면 Default Action 적용) |
| **Stateful Rule Group** | 연결 상태 추적 + L7 페이로드(DPI) 검사 | **Suricata IPS 호환 규칙**, **Domain List(Allow/Deny)**, 5-tuple. 평가 순서는 `Default` 또는 **`Strict Order`**(규칙 우선순위 번호 및 `Alert/Drop/Pass` 순서 엄격 지정) 권장 |

```text
# Stateful Suricata 규칙 예시: 특정 악성 User-Agent 차단 및 허용된 도메인 외 TLS SNI 차단
drop http $HOME_NET any -> $EXTERNAL_NET any (msg:"Block Suspicious Curl Exfil"; http.user_agent; content:"curl/"; nocase; sid:100001; rev:1;)
pass tls $HOME_NET any -> $EXTERNAL_NET any (tls.sni; dotprefix; content:".amazonaws.com"; nocase; endswith; sid:100002; rev:1;)
```
- **Outbound TLS Inspection**: Network Firewall에 **ACM Private CA(또는 ACM 발급 CA)** 인증서를 연결하면, 내부 EC2가 외부로 보내는 HTTPS 트래픽을 방화벽에서 일시 복호화해 **암호화된 페이로드 내부의 SQLi, 악성코드 전송, C2 명령**까지 검사한 뒤 재암호화하여 내보낼 수 있습니다. *(단, 내부 EC2 OS 신뢰 저장소에 해당 Private CA 루트 인증서 설치 필요)*

---

## 7. VPC Endpoint · PrivateLink · Security Group · NACL · Flow Logs 트러블슈팅

### 7.1 Interface Endpoint(PrivateLink) 심화: Private DNS & 온프레미스 연동
- **EnablePrivateDnsName**: Interface Endpoint(예: `secretsmanager`, `kms`, `sts`) 생성 시 Private DNS를 켜면 VPC 내부에서 기존 퍼블릭 도메인(`secretsmanager.ap-northeast-2.amazonaws.com`)을 질의해도 Route 53 Private Hosted Zone을 통해 **VPC 내 사설 ENI IP로 자동 해석**되므로 애플리케이션 코드 수정이 필요 없습니다.
- **On-Premises(Direct Connect / VPN)에서 S3 사설 접근**: S3 **Gateway Endpoint**는 VPC 라우팅 테이블 기반이므로 온프레미스 네트워크에서 직접 라우팅할 수 없습니다. 온프레미스 서버가 인터넷을 거치지 않고 사설 IP로 S3에 접근하려면 **S3 Interface Endpoint(PrivateLink)**를 생성하고 Route 53 Inbound Resolver로 DNS를 해석해야 합니다.
- **이중 보안 계층**: Interface Endpoint에는 **ENI에 붙는 Security Group**(어떤 EC2 IP/SG가 443 포트로 엔드포인트에 접근할 수 있는가)과 **VPC Endpoint Policy**(어떤 IAM 주체가 어떤 리소스/액션을 호출할 수 있는가)를 동시에 적용해야 완벽합니다.

### 7.2 Security Group vs NACL vs VPC Flow Logs 패킷 드롭 진단 플레이북
| 증상 / 로그 단서 | 원인 분석 | 해결 방법 |
| :--- | :--- | :--- |
| **VPC Flow Logs에 인바운드 `ACCEPT` 후 아웃바운드 `REJECT`** | NACL은 **Stateless**이므로 응답 패킷이 나가는 **Ephemeral Port(1024–65535)**가 NACL Outbound에서 차단됨 | NACL Outbound에 클라이언트 대상 `TCP 1024-65535 ALLOW` 추가 (또는 NAT/ALB 사용 시 해당 포트 범위 확인) |
| **VPC Flow Logs v5에서 `flow-direction=egress`인데 `dstaddr`가 외부 IP가 아닌 NAT Gateway 사설 IP로 보임** | 기본 Flow Logs 포맷(v2)은 ENI 기준 변환 후 IP만 기록해 실제 클라이언트/목적지 추적 불가 | Flow Logs 커스텀 포맷에 **`pkt-srcaddr`, `pkt-dstaddr`, `flow-direction`, `traffic-path`** 필드 추가 |
| **두 VPC 피어링 후 SG에서 상대방 SG ID 참조가 안 됨** | 리전이 다른 **Cross-Region VPC Peering**이거나 **Transit Gateway**로 연결된 VPC 간에는 타 VPC의 SG ID 참조 불가 | 상대방 VPC의 **CIDR 블록 또는 Managed Prefix List**로 SG 규칙 작성 |
| **단일 악성 외부 IP 1개를 즉시 차단해야 함** | Security Group은 Allow 전용이라 특정 IP `Deny` 불가 | 해당 서브넷 **NACL 최상단 규칙(예: Rule #10)**에 `DENY` 추가 또는 앞단 **AWS WAF** IP Set 차단 |

---

## 8. 엣지 보안 심화: CloudFront OAC · Signed URL/Cookie · WAFv2 · Shield Advanced

### 8.1 CloudFront OAC(Origin Access Control) & SSE-KMS S3 통합
과거 OAI(Origin Access Identity)는 **SSE-KMS로 암호화된 S3 객체**와 일부 리전(Opt-in Region) 및 `PUT/DELETE` 요청의 SigV4 서명을 지원하지 못했습니다. 최신 표준인 **OAC**는 모든 요청을 SigV4로 서명합니다.
- **필수 구성**: S3 버킷 정책에서 `Service: cloudfront.amazonaws.com` + `aws:SourceArn`으로 버킷 접근을 허용하는 것 외에, 객체가 **SSE-KMS**로 암호화되어 있다면 **KMS Key Policy에도 `cloudfront.amazonaws.com`에 대한 `kms:Decrypt`, `kms:GenerateDataKey*` 권한 및 `aws:SourceArn` 조건을 반드시 추가**해야 `403 AccessDenied`를 피할 수 있습니다!

### 8.2 CloudFront Signed URL vs Signed Cookie vs AWS WAFv2
- **Signed URL**: 단일 파일(예: 개별 유료 동영상, 1회성 다운로드)에 대해 만료 시간·IP 제한을 걸 때 사용.
- **Signed Cookie**: 로그인한 유료 구독자에게 **다수의 정적 파일(HLS 스트리밍 세그먼트 수백 개, 회원 전용 전체 경로 `/members/*`)** 접근을 허용할 때 URL을 매번 바꾸지 않고 쿠키로 일괄 인증. *(주의: OAC는 CloudFront↔S3 간 인증이고, Signed URL/Cookie는 클라이언트↔CloudFront 간 인증이므로 둘을 함께 써야 안전!)*
- **AWS WAFv2 고급 규칙 설계**:
  - **Rate-based Rule + Scope-down Statement**: 전체 트래픽이 아니라 `/api/login` 경로에 대해서만 IP당 5분 100회 초과 요청을 차단하도록 Scope-down 조건을 결합하면 정상 정적 페이지 탐색 사용자가 차단되는 오탐을 막습니다.
  - **Managed Rule Group 오탐 방지**: 새 AWS Managed Rule(예: `AWSManagedRulesSQLiRuleSet`) 도입 시 처음부터 `Block`으로 켜지 말고 **Rule Action Override를 `Count`로 설정**해 로그를 검증한 뒤 특정 하위 규칙만 예외 처리(`ExcludedRules`)합니다.
- **AWS Shield Advanced + Route 53 Health Check**: Shield Advanced에 **Route 53 Health Check**를 연결하면 공격 중 오리진 가용성 저하를 SRT가 즉시 감지하여 자동 완화 조치를 트리거합니다. 또한 **Proactive Engagement**를 활성화하면 공격 시 SRT가 고객의 지정 연락처로 먼저 연락합니다.

---

## 9. 컴퓨팅 하드닝: SSM Session Manager · Nitro Enclaves · IMDSv2 Hop Limit

### 9.1 Zero-Bastion SSM Session Manager & Patch Manager
- **IAM 기반 세션 제어 & 감사**: `ssm:StartSession` 권한을 주되 `aws:ResourceTag` 조건으로 접근 가능한 EC2를 제한하고, Session Manager 기본 설정에서 **Run As(OS 내 최소 권한 계정)** 지정 및 **KMS 암호화된 세션 로그**를 S3/CloudWatch Logs로 강제 전송합니다.
- **Port Forwarding**: 인바운드 3306/5432를 열지 않고도 `AWS-StartPortForwardingSessionToRemoteHost` 문서를 통해 로컬 개발자 PC에서 프라이빗 RDS로 안전한 터널링 접속이 가능합니다.

### 9.2 AWS Nitro Enclaves & KMS 암호화 증명(Cryptographic Attestation)
EC2의 루트 사용자(Root)나 관리자조차 볼 수 없는 **완전 격리된 기밀 컴퓨팅(Confidential Computing) 환경**이 필요할 때 Nitro Enclaves를 사용합니다.
- Enclave는 네트워크·영구 스토리지·SSH 접근이 모두 차단된 채 부모 EC2와 로컬 `vsock`으로만 통신합니다.
- Enclave가 KMS에서 민감한 복호화 키를 받으려면 Nitro Hypervisor가 서명한 **Attestation Document(Enclave 이미지 해시값 `PCR0` 포함)**를 제출해야 하며, KMS Key Policy의 **`kms:RecipientAttestation:PCR0`** 조건이 일치할 때만 평문 대신 Enclave 공개키로 암호화된 키를 반환합니다.

```json
{
  "Sid": "AllowDecryptOnlyForVerifiedNitroEnclave",
  "Effect": "Allow",
  "Principal": { "AWS": "arn:aws:iam::111122223333:role/ParentEC2Role" },
  "Action": "kms:Decrypt",
  "Resource": "*",
  "Condition": {
    "StringEqualsIgnoreCase": {
      "kms:RecipientAttestation:PCR0": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
    }
  }
}
```

### 9.3 IMDSv2 Hop Limit 심화: EC2 (`1`) vs Docker/ECS Bridge (`2`)
- **일반 EC2**: `HttpPutResponseHopLimit=1` 설정 시 호스트 OS에서 직접 호출하는 `169.254.169.254`는 성공하지만, EC2 내부에서 실행된 Docker 브리지 컨테이너는 네트워크 홉이 `2`가 되므로 호스트 IMDSv2 토큰 응답이 드롭됩니다.
- **권장 보안 패턴**: 컨테이너 워크로드가 호스트 EC2의 과도한 Instance Profile 권한을 훔쳐 쓰지 못하도록 **`HttpPutResponseHopLimit=1`을 유지**하고, 대신 **ECS Task IAM Role**이나 **EKS Pod Identity / IRSA**를 통해 컨테이너별 최소 권한을 부여해야 합니다. (만약 레거시 이유로 컨테이너가 호스트 IMDS를 써야만 하는 특수 시나리오라면 `HopLimit=2`로 상향해야 통신됨)

> **🎯 실전/시험 함정 — 인프라/네트워크 보안 최빈출 오답 4선**
> 1. **CloudFront OAC + SSE-KMS 403 에러**: S3 버킷 정책에 `cloudfront.amazonaws.com`을 추가해도 객체가 KMS로 암호화되어 있으면 **KMS Key Policy에 CloudFront 서비스 주체(`kms:Decrypt`)**가 없어 복호화가 실패합니다.
> 2. **VPC Flow Logs에 페이로드나 DNS 이름이 나오는가?**: 절대 나오지 않습니다. L7 HTTP 헤더/페이로드는 **ALB Access Logs / WAF Logs / Network Firewall**이 담당하며, 도메인 질의 로그는 **Route 53 Resolver Query Logs**입니다.
> 3. **ECS/EKS 컨테이너에서 IMDSv2 실패**: 컨테이너 내부 앱이 `169.254.169.254` 호출 시 타임아웃이 난다면 원인은 `HopLimit=1`입니다. 보안상 모범 답안은 `HopLimit=2`로 푸는 것이 아니라 **Task Role / IRSA / EKS Pod Identity**로 전환하는 것입니다.
> 4. **Network Firewall의 Suricata 규칙이 작동하지 않는 이유**: Stateless 규칙에서 트래픽을 `Pass`해버리면 Stateful 엔진으로 넘어가지 않습니다. 반드시 **`Forward to stateful rule groups`** 액션을 사용해야 Suricata/도메인 검사가 수행됩니다.

---

## 10. 멀티 계정 네트워크 거버넌스: DNS Firewall · Firewall Manager · EKS/SSM JSON 하드닝

### 10.1 Route 53 Resolver DNS Firewall (Fail-Open vs Fail-Closed & Rule Priority)
EC2가 C2 서버의 도메인(`c2.bad-actor.xyz`)으로 DNS 질의를 보낼 때, VPC 내 Route 53 Resolver(`.2` 주소) 단에서 선제 차단하는 계층입니다.
- **우선순위(Priority) 평가**: 낮은 숫자가 먼저 평가되며, `ALLOW`(명시적 허용 목록)를 `100`, `BLOCK`(AWS Managed Domain Lists: `AWSManagedDomainsMalwareDomainList`, `AWSManagedDomainsBotnetCommandandControl`)을 `200`으로 두어 예외 처리 후 악성 도메인을 차단합니다.
- **Fail-Open vs Fail-Closed (`FirewallFailOpen`)**: DNS Firewall 서비스 자체에 일시 장애가 발생했을 때 DNS 질의를 계속 허용할지(`ENABLED`, 가용성 우선 기본값) 아니면 차단할지(`DISABLED`, 보안 최우선) 결정합니다.

```bash
# Route 53 Resolver DNS Firewall 규칙 그룹 생성 및 VPC 연결 (Fail-Closed 보안 우선)
aws route53resolver create-firewall-rule-group --name CorpDNSFirewallGroup
aws route53resolver create-firewall-rule \
  --firewall-rule-group-id rslvr-frg-0123456789abcdef0 \
  --firewall-domain-list-id rslvr-fdl-managed-malware \
  --priority 200 \
  --action BLOCK \
  --block-response NXDOMAIN \
  --name BlockMalwareDomains

aws route53resolver update-firewall-config \
  --resource-id vpc-0123456789abcdef0 \
  --firewall-fail-open DISABLED
```

### 10.2 AWS Firewall Manager 기반 전사 Security Group & WAF 자동 거버넌스
1. **Security Group Policy 유형**:
   - **Common Security Groups**: 조직 전체 계정에 동일한 기본 SG를 자동 생성·배포합니다.
   - **Auditing and Enforcement of Security Groups**: 기존 SG들을 감사하여 `0.0.0.0/0`으로 `22`, `3389`, `3306` 포트가 열린 비준수 규칙을 탐지하고, **자동 교정(Auto-remediation)** 옵션이 켜져 있으면 해당 인바운드 규칙을 즉시 삭제합니다.
2. **필수 선행 조건**: Organizations 전체 기능 활성화 + Delegated Admin 지정 + **대상 모든 멤버 계정의 AWS Config 활성화** + Resource Tag 기반 포함/제외 범위 설정.

### 10.3 EKS 보안 심화(Pod Identity vs IRSA) & SSM Session Manager 태그 기반 IAM 제어
EKS 클러스터 보안을 강화할 때는 Control Plane API 엔드포인트를 `Private`(또는 허용된 VPN CIDR 제한 Public+Private)로 두고, Kubernetes Secrets를 KMS CMK로 암호화하며, Pod별 IAM Role을 분리합니다.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowSSMSessionOnlyToDevTaggedInstances",
      "Effect": "Allow",
      "Action": ["ssm:StartSession"],
      "Resource": [
        "arn:aws:ec2:ap-northeast-2:111122223333:instance/*",
        "arn:aws:ssm:ap-northeast-2::document/AWS-StartInteractiveCommand"
      ],
      "Condition": {
        "StringEquals": {
          "ssm:resourceTag/Env": "Dev"
        }
      }
    },
    {
      "Sid": "AllowTerminateOwnSessionOnly",
      "Effect": "Allow",
      "Action": ["ssm:TerminateSession", "ssm:ResumeSession"],
      "Resource": "arn:aws:ssm:*:*:session/${aws:username}-*"
    }
  ]
}
```
> **EKS Pod Identity vs IRSA 비교**: 기존 **IRSA**는 클러스터마다 IAM OIDC Provider를 등록해야 해 멀티 클러스터 운영이 번거로웠으나, **EKS Pod Identity**는 `pods.eks.amazonaws.com` 주체에 `sts:AssumeRole`과 `sts:TagSession`을 허용하는 단일 Trust Policy만으로 여러 클러스터에 동일 Role을 재사용할 수 있습니다.




---

## 11. AWS Network Firewall Suricata IPS 규칙 작성 & Stateful/Stateless 평가 순서 Lab

중앙 Inspection VPC에 AWS Network Firewall을 배치할 때, **Stateless 규칙 엔진**과 **Stateful 규칙 엔진(Suricata 호환)** 의 동작 차이를 정확히 이해해야 패킷 드롭 장애나 보안 우회를 막을 수 있습니다.

### 11.1 Stateless vs Stateful Rule Group 평가 아키텍처

```text
[패킷 진입]
   │
   ▼
[Stateless Rule Engine] ──(우선순위 숫자 오름차순 평가)──▶ Pass / Drop / Forward to Stateful
   │ (기본 동작: aws:forward_to_sfe 설정 시 Stateful로 전달)
   ▼
[Stateful Rule Engine (Suricata)]
   ├── Evaluation Order 1: Default Action Order (Pass → Drop → Alert 순, 우선순위 지정 불가)
   └── Evaluation Order 2: Strict Ordering (규칙 작성 순서/Priority 그대로 평가, 권장!)
```

* **실전 Suricata Stateful 규칙 예시 (특정 도메인 외 모든 아웃바운드 TLS SNI 차단 + 메타데이터 로깅)**:

```text
# 허용된 패키지 저장소(pypi.org, github.com) TLS SNI 접속만 Pass하고 Alert 기록
pass tls $HOME_NET any -> $EXTERNAL_NET any (tls.sni; dotprefix; content:".github.com"; endswith; msg:"Allow GitHub TLS"; sid:100001; rev:1;)
pass tls $HOME_NET any -> $EXTERNAL_NET any (tls.sni; dotprefix; content:".pypi.org"; endswith; msg:"Allow PyPI TLS"; sid:100002; rev:1;)

# 나머지 모든 외부 HTTPS 통신은 TCP Reset 없이 즉시 Drop 및 경고 로그 생성
drop tls $HOME_NET any -> $EXTERNAL_NET any (msg:"Drop unauthorized outbound TLS"; sid:100009; rev:1;)
```

* **시험 핵심 함정**:
  1. Stateless 규칙에서 `Pass`를 주면 **Stateful 엔진을 완전히 건너뛰고 즉시 통과**합니다. 따라서 L7 도메인 필터링(`tls.sni`, `http.host`)을 적용하려면 Stateless의 기본 동작을 반드시 **`aws:forward_to_sfe` (Forward to Stateful Engine)** 로 설정해야 합니다.
  2. 비대칭 라우팅(Asymmetric Routing) 발생 시 Stateful 방화벽이 SYN만 보고 SYN-ACK를 못 보아 정상 세션을 Drop합니다. Transit Gateway 환경에서는 반드시 **Appliance Mode (`--options ApplianceModeSupport=enable`)** 를 켜서 동일 AZ의 GWLB/Network Firewall 엔드포인트로 왕복 트래픽을 고정해야 합니다.

---

## 12. AWS VPC Lattice 서비스 네트워크 보안 · Auth Policy & TLS Passthrough 아키텍처

전통적인 VPC Peering, Transit Gateway, PrivateLink 조합은 수십 개 마이크로서비스가 다중 VPC·다중 계정(EKS, ECS, Lambda, EC2 혼합)에 흩어져 있을 때 라우팅 테이블·CIDR 충돌·SG 관리가 폭발합니다. **VPC Lattice**는 L7 애플리케이션 계층에서 네트워크 연결성과 **IAM 기반 서비스 간 인증/인가**를 통합 제공합니다.

### 12.1 VPC Lattice Auth Policy JSON (Zero-Trust 서비스 간 인증)

```json
// 결제 서비스(Payment Service)에 부착하는 VPC Lattice Auth Policy
// 같은 AWS 조직(o-1234567890) 소속의 'OrderServiceRole'이 SigV4 서명해 호출한 POST /v1/charge 만 허용
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowSignedOrderServiceOnly",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "vpc-lattice-svcs:Invoke",
      "Resource": "*",
      "Condition": {
        "StringEquals": {
          "aws:PrincipalOrgID": "o-1234567890",
          "vpc-lattice-svcs:RequestMethod": "POST",
          "vpc-lattice-svcs:ServiceNetworkArn": "arn:aws:vpc-lattice:ap-northeast-2:111122223333:servicenetwork/sn-0abc123"
        },
        "ArnLike": {
          "aws:PrincipalArn": "arn:aws:iam::*:role/OrderServiceRole"
        },
        "StringLike": {
          "vpc-lattice-svcs:RequestPath": "/v1/charge*"
        }
      }
    }
  ]
}
```

* **시험 비교 포인트 (PrivateLink vs VPC Lattice)**:
  * **PrivateLink (NLB + Endpoint Service)**: L4 TCP/TLS 패스스루, 고정 NLB 필요, CIDR 겹침 해결, L7 HTTP 경로/메서드 기반 IAM Auth Policy는 지원하지 않음.
  * **VPC Lattice**: L7 HTTP/HTTPS/gRPC, CIDR 겹쳐도 통신 가능, **Service Network 수준과 Service 수준 양쪽에서 IAM Auth Policy**로 세밀한 메서드·경로·IAM 주체 검증 가능(호출자는 요청에 **SigV4 서명** 포함).

---

## 13. AWS Verified Access · Client VPN mTLS & EC2/EBS/AMI 계정 수준 하드닝

### 13.1 VPN 없는 제로 트러스트 원격 접근: AWS Verified Access vs Client VPN

| 비교 항목 | AWS Verified Access | AWS Client VPN |
| :--- | :--- | :--- |
| **작동 모델** | **VPN 클라이언트 불필요** — 브라우저 기반 HTTP/HTTPS 사내 웹 앱에 리버스 프록시로 연결 | OpenVPN 기반 터널링 — TCP/UDP 임의 포트(SSH, RDP, DB 등) 전체 접근 |
| **정책 평가** | **Cedar 정책 언어**로 매 HTTP 요청마다 IdP 사용자 그룹 + 단말 보안 상태(CrowdStrike, Jamf 등 Device Trust) 실시간 검증 | 연결 시점의 SAML/AD/인증서 검증 + Security Group/Authorization Rule |
| **적합 시나리오** | 사내 어드민 웹 콘솔, GitLab, Jira 등 웹 앱의 제로 트러스트 접근 | 사내 DB 직접 접속, SSH/RDP 등 비(非)HTTP 프로토콜 접근 |

### 13.2 계정 수준 EC2/EBS/AMI 퍼블릭 노출 차단 CLI 하드닝 세트

```bash
# 1. 리전 내 모든 신규 EBS 볼륨 및 스냅샷 자동 암호화 강제
aws ec2 enable-ebs-encryption-by-default --region ap-northeast-2

# 2. EBS 스냅샷의 실수로 인한 퍼블릭 공유(Block Public Sharing) 계정 단위 전면 차단
aws ec2 enable-snapshot-block-public-access \
  --state block-all-sharing --region ap-northeast-2

# 3. AMI의 실수로 인한 퍼블릭 공개(Block Public Access) 계정 단위 차단
aws ec2 enable-image-block-public-access \
  --image-block-public-access-state block-new-sharing --region ap-northeast-2

# 4. IMDSv2 강제 및 컨테이너 환경(Docker/EKS)에서 SSRF 차단용 Hop Limit = 1 설정
aws ec2 modify-instance-metadata-options \
  --instance-id i-0123456789abcdef0 \
  --http-tokens required \
  --http-put-response-hop-limit 1
```

---

## 14. Domain 3 네트워크·엣지·컴퓨팅 보안 실전 트랩 8선

1. **EC2 Hop Limit = 1 vs 2 함정**: EC2 호스트 자체에서 IMDSv2를 쓸 때는 `HttpPutResponseHopLimit = 1`이 가장 안전합니다. 하지만 **Docker 컨테이너(Bridge 네트워크)** 나 **EKS Pod**가 호스트의 IMDSv2를 거쳐야만 하는 레거시 구성이라면 `HopLimit = 1`일 때 타임아웃이 나므로 `2`로 올려야 합니다(단, 모범 사례는 IMDSv2를 막고 **IRSA / EKS Pod Identity**를 사용하는 것입니다!).
2. **NACL Ephemeral Port(임시 포트) 누락 장애**: Inbound만 허용하고 Outbound에 `1024-65535` 임시 포트를 열지 않으면 Stateless 특성 때문에 응답 패킷이 차단됩니다. 특히 **AWS Lambda(NAT 경유), ALB, Linux 커널**마다 임시 포트 대역이 다르므로(`1024-65535` 전체 허용 권장) 주의해야 합니다.
3. **Security Group 자기 자신 참조 vs NACL**: Security Group은 다른 SG ID(`sg-xxx`)를 소스로 지정할 수 있지만, **NACL은 반드시 CIDR IP 대역**만 지정 가능합니다.
4. **CloudFront OAC vs OAI**: 구형 OAI(Origin Access Identity)는 **SSE-KMS 암호화된 S3 객체 복호화와 일부 신규 리전, PUT 업로드**를 지원하지 않습니다. 시험에서 "CloudFront + S3 + SSE-KMS"가 나오면 반드시 **OAC (Origin Access Control)** 와 S3 Bucket Policy의 `cloudfront.amazonaws.com` + `aws:SourceArn` 조합, 그리고 **KMS Key Policy에도 CloudFront 서비스 프린시펄 허용**이 정답입니다!
5. **WAF Rate-Based Rule의 최소 임계치 및 집계 단위**: WAFv2 Rate-Based Rule은 5분(또는 설정 가능 윈도우) 기준 IP당 요청 수(기본 최소 100건, 최신 설정 최저 10건)를 초과할 때만 차단합니다. 봇이 수천 개 IP로 분산 공격할 때는 Rate-Based Rule만으로는 부족하며 **AWS WAF Bot Control** 또는 **Shield Advanced**가 필요합니다.
6. **VPC Traffic Mirroring 대상 조건**: Traffic Mirroring은 **Nitro 기반 EC2 인스턴스**의 ENI에서만 미러링 소스를 지원하며(구형 Xen 기반 T2/M4 등은 미지원), 미러링 대상(Target)은 ENI, NLB, GWLB만 가능합니다. Security Group이 미러링 트래픽(UDP 4789 VXLAN)을 차단하지 않도록 확인해야 합니다.
7. **Route 53 Resolver DNS Firewall 우선순위와 Fail-Open**: DNS Firewall Rule Group은 우선순위(Priority) 숫자가 낮은 것부터 평가하며, DNS Firewall 장애 시 쿼리를 막을지(`FAIL_CLOSED`) 통과시킬지(`FAIL_OPEN`) 설정할 수 있습니다.
8. **SSM Session Manager 로깅 무결성**: SSM Session Manager의 모든 터미널 입출력 로그는 CloudWatch Logs 또는 S3로 전송할 때 **KMS CMK 암호화를 적용**하고, 사용자가 인스턴스 내부에서 bash history를 지워도 이미 SSM Agent가 스트리밍으로 전송했기 때문에 감사 추적이 완벽히 보존됩니다.


---

## 15. 멀티 VPC Transit Gateway Inspection · WAF/Shield/CloudFront 통합 트래픽 디버깅 Lab

### 15.1 아키텍처 계층별 DDoS & 침입 트래픽 차단 위치 매핑

실전 보안 아키텍처에서는 모든 공격을 한 곳에서 막지 않고 **비용과 성능 최적화를 위해 공격 유형별로 가장 앞단(Edge)에서 걸러내는 다층 방어(Defense-in-Depth)** 를 구성합니다.

| 공격 유형 | 방어 계층 및 서비스 | 핵심 동작 및 시험 오답 함정 |
| :--- | :--- | :--- |
| **L3/L4 볼류메트릭 SYN/UDP Flood** | **AWS Shield Standard / Advanced** + CloudFront / Global Accelerator / NLB | VPC 내부 Security Group이나 EC2 `iptables`로 DDoS를 막으려 하면 이미 회선·ENI가 포화됨 → **반드시 엣지(CloudFront/Global Accelerator)에서 흡수** |
| **L7 HTTP GET/POST Flood · SQLi/XSS** | **AWS WAFv2** (ALB / CloudFront / API Gateway / AppSync 연결) | NACL/Security Group은 L7 HTTP URI·헤더·본문을 볼 수 없음 → **WAF Managed Rules + Rate-Based Rule** 적용 |
| **우회 직접 공격 (Bypassing CloudFront → ALB 직접 호출)** | **ALB Security Group** (`com.amazonaws.global.cloudfront.origin-facing` Managed Prefix List만 인바운드 허용) + **CloudFront Custom Secret Header (`X-Origin-Verify`)** | ALB를 퍼블릭 서브넷에 두면서 `0.0.0.0/0`을 열어두면 공격자가 CloudFront/WAF를 건너뛰고 ALB IP로 직접 공격함! |
| **VPC 내부 동서(East-West) 횡적 이동 & 악성 도메인 C2 콜백** | **Route 53 Resolver DNS Firewall** (도메인 차단) + **AWS Network Firewall** (Inspection VPC 경유 Suricata IPS) | DNS Firewall은 도메인 질의를 차단하고, **IP 직접 하드코딩 C2 통신**은 DNS를 안 거치므로 Network Firewall/Security Group Egress 제어로 차단 |

### 15.2 Transit Gateway Inspection VPC 비대칭 라우팅 장애 디버깅

* **증상**: Spoke VPC A에서 Spoke VPC B로 통신 시, 첫 SYN 패킷은 가는데 응답 패킷이 중간에 드롭되어 연결 타임아웃 발생.
* **원인 체크리스트**:
  1. Transit Gateway Attachment 설정에서 **`ApplianceModeSupport = enable`** 이 꺼져 있어, 요청은 AZ-a의 방화벽 ENI로 가고 응답은 AZ-b의 방화벽 ENI로 돌아와 Stateful 상태 테이블 불일치로 드롭됨.
  2. Inspection VPC 내 방화벽 서브넷 라우팅 테이블이 GWLB Endpoint(`vpce-...`)를 가리키지 않고 직접 TGW로 빠지도록 잘못 설정됨.
  3. Spoke VPC 서브넷 라우팅 테이블의 `0.0.0.0/0` 또는 사설 대역이 TGW를 향하고, TGW의 Spoke Route Table이 Inspection VPC Attachment를 기본 경로로 가리키는지 확인 필요.
