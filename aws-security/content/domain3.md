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
