# Domain 3: 보안 아키텍처 (18%)

> 공식 **Domain 3.0 Security Architecture (18%)** 에 해당하며, 클라우드·온프레미스 네트워크 방어 계층, 보안 어플라이언스 배치, 암호화 전송 및 고가용성·백업 복원력을 다룹니다.

---

## 1. 네트워크 보안 어플라이언스 및 클라우드 아키텍처

시험에서는 각 보안 장비의 **OSI 계층**과 **배치 위치(인라인 vs 대역 외)** 를 정확히 구분해야 합니다.

| 장비 / 솔루션 | 동작 계층 | 핵심 기능 및 방어 대상 | 시험 빈출 시나리오 |
| :--- | :---: | :--- | :--- |
| **WAF** (Web Application Firewall) | **L7** (HTTP/S) | **SQLi, XSS, CSRF, API 악용** 등 웹 애플리케이션 공격 차단 | 웹 서버 앞단 리버스 프록시 배치, OWASP Top 10 방어 |
| **NGFW** (Next-Gen Firewall) | **L3–L7** | Stateful 패킷 필터링 + **DPI(Deep Packet Inspection)** + 애플리케이션 식별 + 내장 IPS | 네트워크 경계에서 특정 앱(예: 토렌트) 및 악성 페이로드 차단 |
| **NAC** (Network Access Control) | **L2–L3** (802.1X) | 단말이 사내망 접속 전 **보안 태세(패치, 백신, 인증서)** 검사 후 격리 VLAN 또는 정상망 할당 | 비인가 BYOD 노트북 접속 시 게스트/검역 VLAN으로 강제 이동 |
| **CASB** (Cloud Access Security Broker) | **L7** (SaaS/API) | 클라우드(M365, Salesforce) 사용 가시성 확보, **Shadow IT 탐지**, 클라우드 DLP 적용 | 직원이 개인 Dropbox/미승인 AI 서비스로 기밀 업로드 차단 |
| **SASE** (Secure Access Service Edge) | 클라우드 엣지 | **네트워킹(SD-WAN) + 보안(SSE: ZTNA, SWG, CASB, FWaaS)** 단일 클라우드 통합 | 원격/지사 근무자가 사내 VPN 경유 없이 클라우드 엣지에서 직접 보안 검증 |

### Forward Proxy vs Reverse Proxy

- **Forward Proxy**: **클라이언트 측** 앞단에 위치해 내부 사용자의 아웃바운드 웹 트래픽을 중계·필터링·캐싱합니다(URL 필터링, 악성 사이트 차단, 내부 IP 은닉).
- **Reverse Proxy**: **서버 측** 앞단에 위치해 외부 클라이언트의 인바운드 요청을 받아 백엔드 서버로 분산(Load Balancing)·SSL Offloading·WAF 보호를 수행합니다(백엔드 서버 구조 은닉).

---

## 2. 클라우드 책임 공유 모델 & IaC 보안

### 클라우드 서비스 모델별 보안 책임 (Shared Responsibility Model)

| 계층 | On-Premises | IaaS (EC2/VM) | PaaS (App Engine/RDS) | SaaS (M365/Salesforce) |
| :--- | :---: | :---: | :---: | :---: |
| **데이터 · 분류 · 접근통제** | 고객 | 고객 | 고객 | **고객** |
| **애플리케이션 · IAM 설정** | 고객 | 고객 | **고객** | 클라우드 제공자(CSP) |
| **OS 패치 · 런타임 · 방화벽** | 고객 | **고객** | CSP | CSP |
| **가상화 · 물리 서버 · 네트워크** | 고객 | CSP | CSP | CSP |

- **Infrastructure as Code (IaC) 보안**: Terraform/CloudFormation 템플릿을 Git에 커밋하기 전 정적 분석(Checkov, tfsec)으로 `0.0.0.0/0` 오픈 포트나 암호화 미적용 S3 버킷을 사전 차단합니다. **Immutable Infrastructure(불변 인프라)** 원칙에 따라 운영 중인 서버에 SSH로 접속해 패치하지 않고, 새 이미지를 빌드해 교체 배포합니다.

> **🎯 실전/시험 함정**: "SaaS 환경에서 직원이 기밀 문서를 외부에 전체 공개 링크로 공유해 유출되었다면 누구의 책임인가?" → **고객(Customer) 책임**입니다. SaaS라도 **데이터 거버넌스, 계정 권한, 공유 설정(SSPM/CASB)** 은 항상 고객 몫입니다.

---

## 3. 보안 프로토콜 및 터널링 (`TLS 1.3`, `mTLS`, `IPsec`)

- **TLS 1.3**: 1-RTT 핸드셰이크로 지연을 줄이고, RSA 키 교환이나 CBC 모드 등 취약한 암호 스위트를 제거해 **완전 순방향 비밀성(PFS, Perfect Forward Secrecy — ECDHE)** 을 강제합니다.
- **mTLS (Mutual TLS)**: 서버만 인증서를 제시하는 일반 TLS와 달리, **클라이언트와 서버 모두 X.509 인증서를 상호 검증**합니다. 마이크로서비스 간 통신(Service Mesh)이나 제로 트러스트 단말 인증에 필수입니다.
- **IPsec VPN**:
  - **AH (Authentication Header)**: 무결성·인증 제공 (**암호화 미지원**).
  - **ESP (Encapsulating Security Payload)**: 기밀성(암호화) + 무결성 + 인증 모두 제공 (실무 표준).
  - **Transport Mode**(호스트 간 페이로드만 암호화) vs **Tunnel Mode**(게이트웨이 간 전체 IP 패킷 캡슐화 — Site-to-Site VPN 표준).

---

## 4. 복원력(Resilience), RAID 및 백업 전략

### RPO vs RTO & 복구 사이트 비교

- **RPO (Recovery Point Objective)**: 장애 시 **감내할 수 있는 최대 데이터 손실 시간** → 백업 주기 결정(예: RPO 1시간 = 최소 1시간마다 스냅샷/복제).
- **RTO (Recovery Time Objective)**: 장애 발생 후 **서비스 정상화까지 허용되는 최대 시간** → 복구 사이트 유형 결정.

| 복구 사이트 | 장비·데이터 준비 상태 | 복구 속도 (RTO) | 구축·유지 비용 |
| :--- | :--- | :---: | :---: |
| **Cold Site** | 공간·전력·냉방만 구비 (서버·데이터 없음) | 가장 느림 (수일~수주) | 최저 |
| **Warm Site** | 기본 서버·네트워크 구비, 데이터는 주기적 백업 복원 | 중간 (수시간~수일) | 중간 |
| **Hot Site** | 운영 환경과 실시간/준실시간 동기화 (Active-Active/Passive) | **가장 빠름 (수분 이내)** | 최고 |

### 백업 방식 비교: Full vs Differential vs Incremental

| 백업 방식 | 백업 대상 | 백업 속도 | 저장 공간 | 복구 시 필요한 세트 (가장 중요!) |
| :--- | :--- | :---: | :---: | :--- |
| **Full** | 전체 데이터 | 가장 느림 | 최대 | **최신 Full 1개** |
| **Differential** | **마지막 Full 이후** 변경된 모든 데이터 누적 | 중간 (날이 갈수록 증가) | 중간 | **최신 Full 1개 + 최신 Differential 1개** (복구 빠름) |
| **Incremental** | **직전 백업(Full 또는 Inc) 이후** 변경분만 저장 | **가장 빠름** | **최소** | **최신 Full 1개 + 이후 모든 Incremental 체인** (1개 손상 시 전체 복구 실패) |

- **3-2-1-1-0 백업 원칙**: 사본 **3**개, 서로 다른 **2**종 매체, **1**개는 오프사이트, **1**개는 오프라인/불변(**Immutable/Air-gapped**, 랜섬웨어 방어), 복구 테스트 오류 **0**건.
- **RAID 핵심**: **RAID 0**(스트라이핑, 내결함성 0), **RAID 1**(미러링, 디스크 50% 효율), **RAID 5**(분산 패리티, 디스크 1개 장애 허용, 최소 3개), **RAID 6**(이중 패리티, 디스크 **2개** 장애 허용, 최소 4개), **RAID 10**(미러+스트라이프, 최소 4개, 고성능+고가용성).


---

## 5. 실전 Security+ (SY0-701) 암호화 · 인증 프로토콜 비교 마스터표

| 프로토콜 / 알고리즘 | 구분 | 핵심 동작 및 보안 강점 | 시험 함정 (레거시/취약) |
| :--- | :--- | :--- | :--- |
| **AES-256 (GCM)** | 대칭키 블록 암호 | 인증된 암호화(AEAD: 기밀성+무결성 동시 보장), 하드웨어 가속 | **ECB 모드** (동일 평문 블록이 동일 암호문으로 노출 → 절대 금지!) / **DES, 3DES, RC4** 폐기 |
| **RSA vs ECC (ECDSA/ECDH)** | 비대칭키 | ECC는 **256-bit 키로 RSA 3072-bit 수준의 보안** (모바일/IoT 최적) | ECDHE = **PFS(Perfect Forward Secrecy)** 보장 |
| **SHA-256 / SHA-3 / Argon2id** | 해시 / KDF | 무결성 검증(SHA-256), 비밀번호 저장(**Argon2id / bcrypt** — 솔트+메모리 하드) | **MD5, SHA-1** 충돌 취약점으로 폐기 |
| **Kerberos (Port 88)** | 티켓 기반 SSO | AS → **TGT** 발급 → TGS → **Service Ticket** (시간 동기화 NTP 5분 필수!) | Pass-the-Ticket / Golden Ticket 공격 주의 |
| **SAML 2.0 vs OIDC vs OAuth 2.0** | 연합 인증/인가 | **SAML**(XML 기업 SSO), **OAuth 2.0**(인가 Authorization), **OIDC**(OAuth 위 JWT 인증 Layer) | OAuth 2.0 단독은 인증(Authentication) 프로토콜이 아님! |


---

## 6. 실전 Security+ (SY0-701) 5대 도메인 핵심 실무 & 시험 대비 총정리

### 6.1 주요 공격 유형별 1:1 방어 통제 매핑표 (SY0-701 최다 출제)
| 공격 기법 | 동작 원리 | 가장 효과적인 방어 통제 |
| :--- | :--- | :--- |
| **SQL Injection (SQLi)** | 사용자 입력에 SQL 구문 삽입 | **Parameterized Queries / Prepared Statements** + 최소 권한 DB 계정 |
| **XSS (Stored / Reflected)** | 악성 JS 스크립트 실행으로 세션 쿠키 탈취 | **Output Encoding (HTML Escaping)** + **CSP (Content Security Policy)** + `HttpOnly` 쿠키 |
| **CSRF (Cross-Site Request Forgery)** | 인증된 사용자 브라우저로 위조 요청 전송 | **Anti-CSRF Token** + **`SameSite=Strict/Lax` 쿠키** |
| **ARP Poisoning / Spoofing** | 가짜 MAC 주소 응답으로 LAN 트래픽 가로채기(MitM) | **DAI (Dynamic ARP Inspection)** + DHCP Snooping |
| **DNS Poisoning / Hijacking** | 위조된 DNS 레코드로 피싱 사이트 유도 | **DNSSEC** (DNS 응답 전자서명 검증) + DoH/DoT |
| **BGP Hijacking** | 악성 AS가 타사 IP 프리픽스 광고 | **RPKI (Resource Public Key Infrastructure)** |
| **Pass-the-Hash / Kerberoasting** | NTLM 해시 재사용 / 서비스 티켓(TGS) 오프라인 크래킹 | **Credential Guard**, gMSA (긴 무작위 비밀번호), **AES 암호화 강제 (RC4 비활성화)** |
| **Supply Chain Attack (SolarWinds형)** | 빌드 파이프라인/오픈소스 패키지 변조 | **SBOM 검증**, 코드 서명, 해시(SHA-256) 검증, **Zero Trust 네트워크 분리** |

---

## 7. 네트워크 세그멘테이션, L2/L3 보안 및 무선 아키텍처 심화

### 7.1 VLAN, DMZ(Screened Subnet) 및 East-West vs North-South 트래픽

전통적인 경계 보안 모델은 외부와 내부를 오가는 **North-South 트래픽**만 방화벽으로 검사했습니다. 그러나 침투에 성공한 공격자는 내부 서버 간을 수평 이동하는 **East-West 트래픽**을 악용합니다.

- **Screened Subnet (DMZ)**: 외부 인터넷과 내부 신뢰망 사이에 완충 지대를 두는 3-Legged 또는 Dual-Homed 방화벽 아키텍처입니다. 외부 사용자는 DMZ 내 웹/메일 리버스 프록시에만 접근 가능하며, DMZ 서버가 손상되더라도 내부 DB망으로 직접 세션을 열 수 없도록 **내부 방화벽에서 인바운드 허용을 최소화**합니다.
- **Micro-segmentation & Software-Defined Networking (SDN)**: 동일 서브넷 내의 워크로드끼리도 호스트 방화벽/eBPF/서비스 메시(mTLS)를 통해 명시적으로 허용된 포트와 ID만 통신하도록 제한합니다.
- **VLAN Hopping 방어**: 스위치 포트의 DTP(Dynamic Trunking Protocol) 자동 협상을 끄고 미사용 포트를 비활성화(Shutdown)하며, Native VLAN을 기본 VLAN 1이 아닌 미사용 VLAN으로 변경합니다.

### 7.2 스위치 L2 보안 및 라우팅 무결성: DAI · DHCP Snooping · Port Security · RPKI

| 기술 / 통제 | 동작 원리 및 방어 대상 | 실무 / 시험 핵심 포인트 |
| :--- | :--- | :--- |
| **DHCP Snooping** | 스위치 포트를 Trusted(상위 라우터/정상 DHCP 서버)와 Untrusted(일반 단말)로 구분해 비인가 DHCP 서버 차단 | **Rogue DHCP(가짜 게이트웨이/DNS 배포)** 차단 및 **DAI의 기준 바인딩 테이블** 생성 |
| **DAI (Dynamic ARP Inspection)** | DHCP Snooping 바인딩 테이블을 참조해 IP-MAC 매핑이 위조된 GARP/ARP 응답 패킷을 스위치에서 드롭 | **ARP Poisoning / Spoofing (LAN MitM)** 원천 차단 |
| **802.1X + Port Security** | 포트당 허용 MAC 수 제한 및 RADIUS 기반 포트 인증 | 비인가 허브/노트북 물리 포트 연결 차단 (`Violation: Shutdown/Restrict`) |
| **DNSSEC** | DNS 레코드(`RRSIG`, `DNSKEY`, `DS`)에 공개키 전자서명을 첨부해 응답의 진위성·무결성 검증 | **DNS Cache Poisoning / Spoofing** 방어 (**주의: DNS 쿼리 자체의 암호화/기밀성은 DoH/DoT 담당!**) |
| **DoH (443) / DoT (853)** | DNS 질의를 HTTPS(443) 또는 TLS(853) 터널로 암호화 전송 | 로컬 ISP/공용 Wi-Fi에서 DNS 질의 도청 차단 (단, 기업 내에서는 **DNS 기반 가시성 상실**로 인해 사내 DNS만 강제하는 경우 많음) |
| **RPKI (ROA)** | AS(자율시스템)가 광고하는 IP 프리픽스 소유권을 암호화 서명(Route Origin Authorization)으로 검증 | **BGP Hijacking (경로 하이재킹)** 차단 |

### 7.3 무선 네트워크 보안 아키텍처 (`WPA2` vs `WPA3` & `802.1X/EAP`)

- **WPA2-Personal (PSK)의 한계**: 모든 단말이 동일한 사전 공유 키(PSK)를 공유하며, 초기 4-Way Handshake 패킷을 스니핑하면 오프라인 사전 공격(Dictionary Attack)이 가능하며 KRACK(Key Reinstallation Attack)에 노출됩니다.
- **WPA3-Personal (SAE — Simultaneous Authentication of Equals)**: Dragonfly 키 교환 프로토콜을 사용해 오프라인 사전 공격과 KRACK을 원천 차단하고, 세션마다 **완전 순방향 비밀성(PFS)** 을 제공합니다. 또한 개방형 공용 Wi-Fi에서도 트래픽을 암호화하는 **OWE (Opportunistic Wireless Encryption / Enhanced Open)** 를 지원합니다.
- **WPA3-Enterprise (802.1X + RADIUS + EAP-TLS)**:
  - **EAP-TLS**: 서버와 클라이언트 **양쪽 모두 X.509 인증서**를 사용하는 가장 안전한 무선 인증 방식(비밀번호 탈취/피싱 불가).
  - **PEAP / EAP-TTLS**: 서버만 인증서를 제시해 TLS 터널을 만든 뒤 내부에서 사용자 ID/PW를 검증(구축이 쉬우나 클라이언트 인증서 방식보다 약함).
- **Evil Twin & Rogue AP 탐지**: WIPS(무선 침입 방지 시스템)로 동일 SSID를 송출하는 비인가 AP의 MAC/신호 세기(RSSI)를 탐지하고 Deauthentication 프레임으로 접속을 차단합니다.

---

## 8. 클라우드 네이티브 보안 (CNAPP · 컨테이너 · 서버리스 · SD-WAN/SASE)

### 8.1 클라우드 보안 플랫폼 계보: CSPM · CWPP · CIEM · CNAPP

| 약어 | 정식 명칭 | 핵심 검사 대상 및 기능 | 실전 탐지 예시 |
| :--- | :--- | :--- | :--- |
| **CSPM** | Cloud Security Posture Management | 클라우드 제어 평면 설정 오류(Misconfiguration) 상시 감사 | 퍼블릭 오픈 S3 버킷, `0.0.0.0/0` SSH 포트, CloudTrail 비활성화 탐지 |
| **CWPP** | Cloud Workload Protection Platform | VM, 컨테이너, Kubernetes Pod, 서버리스 런타임 내부 보호 | 컨테이너 이미지 CVE 스캔, 런타임 비정상 셸 실행 차단 |
| **CIEM** | Cloud Infrastructure Entitlement Management | 멀티 클라우드 IAM 권한 과다 부여 및 비사용 권한 분석 | 90일간 미사용된 `AdministratorAccess` 권한 회수(Least Privilege 구현) |
| **CNAPP** | Cloud-Native Application Protection Platform | **CSPM + CWPP + CIEM + IaC Scanning** 을 단일 플랫폼으로 통합 | 코드 커밋(IaC)부터 클라우드 런타임 공격 경로(Attack Path)까지 통합 분석 |

### 8.2 컨테이너 & Kubernetes 보안 아키텍처

1. **Image Supply Chain & Minimal Base Image**: `latest` 태그 대신 불변 Digest(`@sha256:...`)를 사용하고, `ubuntu:latest` 대신 셸과 패키지 매니저가 없는 **Distroless / Scratch** 이미지를 사용해 공격 표면을 최소화합니다.
2. **Non-Root 실행 & Read-Only Root Filesystem**: 컨테이너가 호스트 커널을 공유하므로 `USER 10001`(Non-root)과 `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, `privileged: false` 를 강제합니다.
3. **Kubernetes Pod Security & NetworkPolicy**: 기본적으로 K8s 클러스터 내부 모든 Pod 간 통신이 허용되어 있으므로 **Default Deny NetworkPolicy** 를 적용해 필요한 마이크로서비스 간 통신만 화이트리스트로 허용합니다.

### 8.3 Terraform IaC 보안 점검 및 클라우드 방화벽 비교 CLI/Code Lab

```hcl
# 안전하지 않은 레거시 IaC 패턴 vs 보안 강화된 IaC 패턴 (Terraform AWS 예시)
resource "aws_s3_bucket_public_access_block" "audit_logs" {
  bucket                  = aws_s3_bucket.audit_logs.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "audit_logs" {
  bucket = aws_s3_bucket.audit_logs.id
  rule {
    apply_server_side_encryption_by_default {
      kms_master_key_id = aws_kms_key.log_key.arn
      sse_algorithm     = "aws:kms"
    }
  }
}
```

```bash
# CI/CD 파이프라인에서 IaC 정적 보안 스캔 실행 (Checkov / Trivy)
trivy config --severity HIGH,CRITICAL --exit-code 1 ./infra/terraform/

# 컨테이너 이미지 취약점 및 SBOM(CycloneDX) 생성 검증
trivy image --format cyclonedx --output sbom.json ghcr.io/corp/payment-api:v2.4.1
```

---

## 9. 고가용성, OT/ICS/IoT 보안 및 물리적 통제 심화

### 9.1 OT / ICS / SCADA 보안 아키텍처 (Purdue Model)

제조, 전력, 상수도 등 산업 제어 시스템(ICS/SCADA)은 일반 IT 시스템과 달리 **가용성(Availability)과 물리적 안전(Safety)** 이 기밀성보다 최우선입니다.

- **IT vs OT 우선순위 역전**: IT 환경은 `Confidentiality > Integrity > Availability` 인 반면, OT 환경은 **`Availability & Safety > Integrity > Confidentiality`** 입니다. 운영 중인 PLC(Programmable Logic Controller)에 무작정 능동 취약점 스캔이나 자동 재부팅 패치를 적용하면 설비 정지나 물리적 사고가 발생하므로 **수동 트래픽 감시(Passive Monitoring)** 와 **가상 패칭(Virtual Patching)** 을 사용합니다.
- **Purdue Model (네트워크 계층 분리)**: Level 0~2(현장 센서, PLC, HMI)와 Level 4~5(기업 IT 망) 사이에 **Level 3.5 Industrial DMZ** 를 두고 단방향 데이터 다이오드(Data Diode) 또는 Jump Host를 통해서만 텔레메트리를 전달합니다.
- **RTOS & IoT 제약사항**: 임베디드 기기는 메모리와 연산 능력이 제한되어 무거운 EDR이나 TLS 암호화를 수행하기 어려우므로 **전용 IoT VLAN 격리 + 802.1X MAC Auth Bypass(MAB) 제한 + 화이트리스트 방화벽** 으로 보호합니다.

### 9.2 클라우드/온프레미스 복원력(Resilience) 및 백업 설계 매트릭스

| 요구 시나리오 | 최적 아키텍처 선택 | 이유 및 시험 핵심 포인트 |
| :--- | :--- | :--- |
| RTO < 1분, RPO ≈ 0 (금융 결제 코어 시스템) | **Active-Active Multi-Region + Hot Site** | 양쪽 리전이 동시에 트래픽 처리, 한쪽 장애 시 DNS/Anycast로 즉시 우회(비용 최고) |
| RTO 4시간, RPO 1시간 (일반 ERP) | **Warm Site + 1시간 주기 스냅샷 복제** | 기본 서버·DB 스탠바이 구비, 장애 시 최신 로그/스냅샷 복원 후 가동 |
| 랜섬웨어로 운영 스토리지 및 온라인 NAS까지 모두 암호화된 상황에서의 최후 보루 | **3-2-1-1-0 원칙 (Immutable / Air-gapped 백업)** | WORM(Write-Once-Read-Many) Object Lock 또는 오프라인 테이프 백업은 랜섬웨어가 변조·삭제 불가 |
| 대용량 파일 서버에서 디스크 2개가 동시에 고장 나도 데이터 유실 없이 무중단 운영 필요 | **RAID 6 (이중 패리티, 최소 4디스크)** | RAID 5는 디스크 1개 장애만 허용(리빌드 중 2번째 디스크 고장 시 전체 파손), RAID 6은 **2개 동시 장애 허용** |
| 백업 윈도우(야간)가 1시간밖에 안 되지만, 장애 복구 시에는 빠르게 복원하고 싶음 | **Differential Backup** (주간 Full + 일일 Diff) | Incremental보다 백업은 조금 느리지만, 복구 시 `Full 1개 + 최신 Diff 1개` 만 읽으면 되어 복구 안정성·속도 우수 |

---

## 10. 물리적 보안 및 Domain 3 실전 트러블슈팅 플레이북

### 10.1 물리적 보안 통제 매핑 (시험 고빈출)

1. **Tailgating vs Piggybacking 방지**: **Mantrap (Access Control Vestibule)** — 앞뒤 문이 동시에 열리지 않는 이중 출입실(1회 1인 통과 센서/체중계 연동).
2. **차량 돌진(Vehicle Ramming) 방지**: **Bollard** (강철/콘크리트 기둥) 및 지그재그 진입로 설계.
3. **데이터센터 환경 통제**: **HVAC** (적정 온도 유지 및 너무 건조해 정전기 ESD가 발생하거나 너무 습해 결로가 생기지 않도록 습도 조절), **Hot/Cold Aisle Containment** (냉·온기 분리), **Fire Suppression** (물 스프링클러는 서버 파손 유발 → 전산실은 **FM-200 / Clean Agent 불활성 가스** 소화 설비 사용).
4. **전자기 도청(TEMPEST / Emanation) 차단**: **Faraday Cage** (전도성 금속 차폐실 — 무선 신호 및 전자기파 외부 유출 원천 차단).

### 10.2 아키텍처 장애/보안 사고 의사결정 트러블슈팅

| 상황 | 원인 / 취약 지점 | 정답 해결책 |
| :--- | :--- | :--- |
| 원격 지사 직원이 클라우드 SaaS(M365)에 접속할 때마다 본사 데이터센터 VPN을 경유해 속도가 급감함 | **VPN Hairpinning (트롬본 현상)** | 본사 VPN 경유를 제거하고 **SASE / SSE (ZTNA + SWG + CASB)** 클라우드 엣지로 직접 접속 전환 |
| 웹 서버 앞단에 NGFW가 있지만 공격자의 JSON 기반 SQL Injection 요청이 차단되지 않음 | NGFW의 일반 시그니처가 L7 HTTP/JSON 애플리케이션 페이로드·세션 맥락을 완벽히 파싱하지 못함 | HTTPS 종단 복호화를 수행하는 **WAF(L7)** 를 리버스 프록시로 배치하고 OWASP CRS 룰셋 적용 |
| 마이크로세그멘테이션 환경에서 컨테이너 Pod 간 API 통신이 평문으로 흐르며 인증 없이 호출됨 | 내부 East-West 트래픽 신뢰 가정 | Service Mesh(Istio/Envoy) 기반 **mTLS (상호 인증서 검증)** 및 SPIFFE 워크로드 ID 정책 적용 |
| 지사-본사 간 IPsec VPN 연결에서 패킷 무결성은 검증되나 스니핑 시 내부 IP 페이로드가 그대로 보임 | IPsec 설정이 **AH (Authentication Header)** 만 사용 중 | 기밀성(암호화)을 제공하는 **ESP (Encapsulating Security Payload) Tunnel Mode** 로 전환 |

---

## 11. 클라우드 네트워킹 · 하이브리드 접속 및 데이터 보호 아키텍처 심화

### 11.1 클라우드 네트워크 보안 경계: VPC · Security Group vs NACL · PrivateLink

| 통제 수단 | 상태 추적(Stateful) 여부 | 적용 범위 | 규칙 평가 방식 | 시험 출제 포인트 |
| :--- | :---: | :--- | :--- | :--- |
| **Security Group (AWS) / NSG** | **Stateful** (인바운드 허용 시 반환 아웃바운드 자동 허용) | 인스턴스/ENI 단위 | **Allow 규칙만 존재** (명시되지 않은 것은 암묵적 거부) | 특정 IP 차단(Deny) 규칙을 걸 수 없음! |
| **Network ACL (NACL)** | **Stateless** (인바운드·아웃바운드 모두 명시 필요 — 임시 포트 1024-65535 주의) | **서브넷(Subnet) 전체** 단위 | Allow + **Explicit Deny** 모두 지원 (번호 낮은 규칙 우선) | 특정 공격자 IP/대역을 서브넷 입구에서 명시적으로 차단(Deny)할 때 필수 |
| **VPC Endpoint / PrivateLink** | 프라이빗 백본 통신 | VPC ↔ 클라우드 서비스(S3/KMS/SaaS) | 퍼블릭 인터넷 게이트웨이(IGW) 미경유 | 규제가 엄격한 금융/의료 워크로드에서 S3/DB 트래픽의 인터넷 노출 원천 제거 |

### 11.2 스토리지 · 데이터베이스 암호화 및 키 관리 옵션 (SSE-S3 vs SSE-KMS vs Client-Side)

1. **CSP 관리 키(SSE-S3 / Platform-Managed)**: 구축이 가장 단순하지만 키 교체 주기·접근 감사·즉시 폐기 제어권이 클라우드 벤더에 있음.
2. **고객 관리 키(CMK / SSE-KMS)**: CloudTrail에 모든 `Decrypt` API 호출이 기록되고 키 정책(Key Policy)으로 특정 IAM Role만 복호화 가능(단일 계정·규제 감사 표준).
3. **BYOK (Bring Your Own Key) / HYOK (Hold Your Own Key)**: 기업 내부 HSM에서 생성한 키를 KMS로 임포트(BYOK)하거나, 키를 클라우드에 아예 올리지 않고 외부 키 스토어(XKS)에서만 복호화 수행(HYOK — 최고 수준의 데이터 주권/기밀성 보장).

### 11.3 아키텍처 설계 실전 CLI: Kubernetes NetworkPolicy & AWS Security Group 점검

```yaml
# Kubernetes Default-Deny Ingress + 명시적 API-to-DB 허용 NetworkPolicy
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-api-to-postgres
  namespace: prod-payments
spec:
  podSelector:
    matchLabels:
      app: postgres
  policyTypes:
    - Ingress
  ingress:
    - from:
        - podSelector:
            matchLabels:
              app: checkout-api
      ports:
        - protocol: TCP
          port: 5432
```
