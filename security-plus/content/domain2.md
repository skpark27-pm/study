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


---

## 12. 네트워크 심층 방어: BGP RPKI · DNSSEC 체인 · IKEv2/IPsec 패킷 해부

### 12.1 BGP Hijacking vs Route Leak & RPKI(ROA/ROV) 검증 플로우

인터넷 백본 라우팅 프로토콜인 **BGP(Border Gateway Protocol)** 는 기본적으로 자율시스템(AS) 간의 신뢰를 가정하고 설계되어 경로 검증 기능이 없습니다.

1. **BGP Hijacking vs Route Leak**:
   - **BGP Hijacking**: 악의적인 AS(또는 오설정된 라우터)가 타사 소유의 IP 프리픽스(예: `198.51.100.0/24`)를 자신이 소유한 것처럼 광고하거나, 더 구체적인 서브넷(`/24` 대신 `/25` 광고 — Longest Prefix Match 악용)을 광고해 전 세계 트래픽을 자기 네트워크로 가로채는 공격입니다.
   - **Route Leak**: 한 AS가 다수의 상위/피어 ISP로부터 받은 경로를 허용된 범위를 넘어 제3의 ISP로 재광고하여 의도치 않게 대규모 우회 트래픽 병목과 마비를 일으키는 현상입니다.
2. **RPKI (Resource Public Key Infrastructure) 방어 메커니즘**:
   - **ROA (Route Origin Authorization)**: IP 주소 대역의 실제 소유자가 RIR(ARIN/APNIC 등) 포털에서 `"특정 ASN(예: AS64500)만이 내 IP 프리픽스(예: 198.51.100.0/24, 최대 길이 /24)를 광고할 수 있다"`고 **전자서명한 인증 객체**를 발행합니다.
   - **ROV (Route Origin Validation)**: 경계 라우터가 로컬 RPKI Validator(`Routinator` 등)로부터 검증된 ROA 캐시를 받아 BGP 경로를 세 가지 상태로 판정합니다: **Valid**(일치), **Invalid**(ASN 불일치 또는 프리픽스 길이 초과 → **자동 Drop**), **Unknown**(ROA 미등록).
   - *한계 및 보완*: RPKI는 **발원(Origin) AS**의 진위만 검증하며 중간 경유 경로(AS-PATH) 위조까지는 막지 못하므로, 경로 전체를 서명하는 **BGPsec** 또는 경로 필터(IRR)와 병행합니다.

### 12.2 DNSSEC 신뢰 체인(`DNSKEY` · `RRSIG` · `DS`)과 `NSEC3`

DNSSEC은 DNS 응답의 위변조(Cache Poisoning)를 방지하기 위해 최상위 루트(`.`)부터 개별 도메인까지 **계층적 공개키 전자서명 체인(Chain of Trust)** 을 구성합니다.

- **핵심 DNSSEC 레코드 4총사**:
  1. **RRSIG (Resource Record Signature)**: `A`, `AAAA`, `MX` 등 실제 DNS 레코드 세트(RRset)를 영역 서명 키(**ZSK**, Zone Signing Key)로 서명한 값.
  2. **DNSKEY**: 해당 존(Zone)의 공개키(`ZSK`와 키 서명 키인 `KSK`가 저장됨). 리졸버는 이 공개키로 `RRSIG`를 검증합니다.
  3. **DS (Delegation Signer)**: **상위 도메인**(예: `.com` TLD)에 등록되는 하위 도메인(`example.com`)의 `KSK` 공개키 해시값입니다. 상위 존이 하위 존의 키를 보증하는 연결 고리 역할을 합니다.
  4. **NSEC / NSEC3**: 존재하지 않는 도메인(NXDOMAIN) 응답도 위조되지 않았음을 증명하는 레코드입니다. 일반 `NSEC`은 다음 알파벳 순 도메인 이름을 평문으로 노출해 공격자가 전체 서브도메인 목록을 긁어가는 **Zone Walking(존 열거)** 취약점이 있으므로, 도메인 이름을 솔트 해싱해 가리는 **`NSEC3`** 를 사용해야 합니다.

> **🎯 실전/시험 함정**: DNSSEC은 응답이 변조되지 않았음(무결성·인증)을 검증할 뿐, **DNS 쿼리 내용 자체를 암호화(기밀성)하지는 않습니다.** 도청 방지가 필요하면 **DoH(TCP 443)** 또는 **DoT(TCP 853)** 를 사용해야 하며, 반대로 기업 보안 관제팀이 악성 C2 도메인 질의를 탐지·차단(DNS Sinkholing)해야 하는 사내망에서는 브라우저의 외부 DoH 우회를 차단하고 사내 인가 DNS 리졸버만 강제해야 합니다.

### 12.3 IPsec IKEv2 SA 협상 및 ESP Tunnel vs Transport 패킷 구조

| 단계 / 모드 | 세부 프로토콜 / 구조 | 핵심 동작 및 패킷 레이아웃 |
| :--- | :--- | :--- |
| **Phase 1 (`IKE_SA_INIT` + `IKE_AUTH`)** | **IKEv2** (UDP **500**, NAT-T 시 UDP **4500**) | 양측 VPN 게이트웨이가 Diffie-Hellman 키 교환으로 제어 채널 암호화 후 인증서(PKI) 또는 PSK로 상호 인증해 **IKE SA** 수립 |
| **Phase 2 (`CREATE_CHILD_SA`)** | **IPsec SA** (단방향이므로 송수신 한 쌍 생성) | 실제 데이터 트래픽을 보호할 암호화 알고리즘(`AES-256-GCM`), PFS 설정, 수명(Lifetime) 합의 |
| **ESP Transport Mode** | `[원본 IP 헤더] [ESP 헤더] [암호화된 TCP/UDP + 페이로드] [ESP 트레일러/ICV]` | **원본 IP 헤더를 유지**하고 페이로드만 암호화 → 호스트-투-호스트(Host-to-Host) 또는 GRE 오버 IPsec에 사용 |
| **ESP Tunnel Mode** | `[새 외부 IP 헤더] [ESP 헤더] [암호화된(원본 IP 헤더 + TCP + 페이로드)] [ICV]` | **원본 IP 헤더까지 통째로 암호화**하고 게이트웨이의 새 외부 IP 헤더를 씌움 → 사설 IP 대역을 감추는 **Site-to-Site VPN 표준** |

- **NAT Traversal (NAT-T, UDP 4500)**: 일반 ESP(IP 프로토콜 번호 50)는 TCP/UDP 포트 번호가 없어 중간 NAT 장비(공유기)를 통과할 때 PAT 매핑이 불가능합니다. 따라서 NAT 환경이 탐지되면 ESP 패킷을 **UDP 4500** 으로 한 번 더 감싸(UDP Encapsulation) 전송합니다.

---

## 13. 클라우드 네이티브 런타임 격리, eBPF/Cilium L7 정책 & SASE/ZTNA 아키텍처

### 13.1 SASE / ZTNA 브로커 vs 레거시 VPN 아키텍처 비교

과거 원격 접속 VPN은 한 번 인증되면 내부 네트워크 대역 전체에 L3 IP 라우팅 접근을 허용하고, 클라우드 SaaS 트래픽까지 본사 데이터센터로 우회시키는 **VPN 헤어피닝(Hairpinning)** 문제를 일으켰습니다.

- **ZTNA (Zero Trust Network Access)**: 네트워크 위치가 아닌 **사용자 신원 + 단말 태세(EDR/디스크 암호화/OS 패치)** 를 기반으로 **특정 애플리케이션/포트 단위**로만 L7 마이크로 터널을 엽니다.
  - *Out-bound Only Connector*: 사내 서버(ERP/DB)의 인바운드 방화벽 포트를 외부에 단 하나도 열지 않고(Dark Infrastructure), 내부 커넥터가 클라우드 ZTNA 브로커로 아웃바운드 TLS 연결을 유지해 외부 스캐닝(`Shodan` 등)으로부터 공격 표면을 완전히 은닉합니다.
- **Full-Tunnel vs Split-Tunnel VPN 판단 기준**:
  - **Full-Tunnel**: 원격 단말의 **모든** 트래픽(인터넷 웹 서핑 포함)을 기업 VPN/SSE 경유 → DLP·악성 URL 필터링·보안 감시 극대화(단, 대역폭 부하 증가).
  - **Split-Tunnel**: 사내망 트래픽만 VPN으로 보내고 일반 인터넷/SaaS 트래픽은 로컬 ISP로 직접 전송 → 속도·대역폭은 좋으나 직원의 비인가 SaaS/피싱 접속에 대한 **가시성과 DLP 통제 상실**(고보안 환경에서는 금지 또는 SSE/CASB 연동 필수).

### 13.2 eBPF 기반 Cilium L3/L4/L7 Kubernetes 정책 및 런타임 통제 Lab

전통적인 `iptables` 기반 Kubernetes NetworkPolicy는 IP 주소와 포트(L3/L4)만 제어할 수 있어, 같은 `443` 포트를 통해 들어오는 `GET /api/v1/products` 는 허용하되 `DELETE /api/v1/users` 는 막는 L7 세밀한 제어가 불가능했습니다. **eBPF (Extended Berkeley Packet Filter)** 는 리눅스 커널 내부의 샌드박스 바이트코드로 동작해 패킷 파싱과 시스템 콜(Syscall)을 커널 레벨에서 초고속으로 필터링합니다.

```yaml
# Cilium eBPF 기반 L3/L4 + L7 HTTP/API 메서드 단위 마이크로세그멘테이션 정책 예시
apiVersion: "cilium.io/v2"
kind: CiliumNetworkPolicy
metadata:
  name: "checkout-to-inventory-l7"
  namespace: "prod-commerce"
spec:
  endpointSelector:
    matchLabels:
      app: inventory-service
  ingress:
    - fromEndpoints:
        - matchLabels:
            app: checkout-api
      toPorts:
        - ports:
            - port: "8080"
              protocol: TCP
          rules:
            http:
              - method: "GET"
                path: "/v1/stock/.*"
              - method: "POST"
                path: "/v1/stock/reserve"
```

- **런타임 시스콜 모니터링 (Falco / Tetragon)**: 컨테이너 내부에서 공격자가 웹셸이나 RCE를 통해 `/bin/sh` 를 실행하거나 `/etc/shadow` 를 읽고 `ptrace` 로 호스트 탈출을 시도할 때, eBPF 센서가 커널 `execve`/`openat` 이벤트를 실시간 탐지해 즉시 Pod를 종료(SIGKILL)하거나 격리합니다.

---

## 14. 하드웨어·가상화·스토리지 격리 및 Out-of-Band(OOB) 관리 보안

### 14.1 Confidential Computing (AMD SEV-SNP · Intel TDX · AWS Nitro Enclaves)

클라우드 IaaS 환경에서 고객이 EBS 볼륨과 TLS를 암호화하더라도, 호스트 서버의 하이퍼바이저나 호스트 OS 관리자가 물리 RAM 덤프를 뜨면 처리 중인 데이터(**Data in Use**)가 평문으로 노출될 수 있습니다.

- **TEE (Trusted Execution Environment) 3대 메커니즘**:
  1. **메모리 하드웨어 암호화**: CPU 메모리 컨트롤러에 내장된 전용 키로 VM이나 Enclave의 메모리 페이지를 실시간 암호화해, 하이퍼바이저나 악성 물리 DMA 장치(PCIe 스니핑)가 RAM을 읽어도 암호문만 보입니다.
  2. **무결성 보호 (SEV-SNP / TDX)**: 하이퍼바이저가 게스트 VM의 메모리 페이지를 임의로 재매핑하거나 변조(Replay/Remapping Attack)하지 못하도록 하드웨어 수준에서 페이지 소유권을 검증합니다.
  3. **Remote Attestation (원격 증명)**: 클라우드 KMS가 Enclave 내부 코드의 암호화 해시 측정값(Measurement)이 정품 서명과 일치함을 하드웨어(CPU 제조사 루트 인증서)로부터 증명받은 뒤에야 복호화 키를 발급합니다.

### 14.2 하이퍼바이저 보안, 스토리지 격리 & Out-of-Band (OOB) 관리망

- **가상화 3대 위협과 방어**:
  - **VM Escape (가상머신 탈출)**: 게스트 VM의 취약한 가상 장치 드라이버(vGPU, 공유 폴더)를 악용해 호스트 하이퍼바이저의 루트 권한을 탈취 → 불필요한 Host-Guest 공유 기능 비활성화, 하이퍼바이저 펌웨어 즉시 패치.
  - **VM Sprawl (VM 난립)**: 승인 없이 복제된 미관리 VM이 패치 누락 상태로 방치됨 → 자동화된 VM 수명주기 관리(TTL 태깅) 및 CMDB 자산 대조.
- **Out-of-Band Management (iLO · iDRAC · IPMI · BMC) 격리**:
  - 서버의 전원 제어, BIOS 설정, 가상 콘솔(KVM over IP)을 제공하는 **BMC(Baseboard Management Controller)** 는 OS가 죽어도 동작하므로, 침해 당하면 공격자가 펌웨어 루트킷을 심거나 전체 디스크를 포맷할 수 있습니다.
  - **필수 아키텍처**: OOB 인터페이스를 일반 업무/프로덕션 VLAN에 절대 연결하지 않고 **전용 관리 VLAN(Dedicated Management Network)** 으로 물리·논리 분리하며, MFA가 적용된 **Bastion / Jump Host** 를 통해서만 접근을 허용합니다. 또한 평문 비밀번호 해시 노출 취약점(`IPMI v2.0 RAKP` 오프라인 크래킹) 방어를 위해 IPMI over LAN 대신 TLS 기반 **Redfish API / HTTPS** 만 활성화합니다.

---

## 15. 다중 리전 재해 복구(DR) 아키텍처 비교 및 복원력 트러블슈팅 Lab

### 15.1 클라우드 재해 복구 4대 전략 비교 (비용 vs RTO/RPO)

| DR 전략 | 리전 B(보조) 준비 상태 | RTO | RPO | 월간 유지 비용 | 시험 / 아키텍처 선택 기준 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Backup & Restore** | S3/Object Lock에 백업만 저장 (컴퓨트 0) | 수시간 ~ 수일 | 수시간 (백업 주기) | **최저** | 비핵심 아카이브·내부 배치 시스템(RPO/RTO 완화 가능) |
| **Pilot Light** | **핵심 DB만 실시간 복제 가동**, 앱 서버는 꺼둠(AMI/IaC만 준비) | 수십 분 | 수초 ~ 수분 | 낮음 | 비용을 아끼면서 데이터 유실(RPO)은 최소화해야 하는 핵심 업무 |
| **Warm Standby** | DB 복제 + **축소된 규모(Scale-down)의 앱 서버 상시 가동** | 수분 | 수초 ~ 수분 | 중간 | 장애 시 Auto Scaling으로 즉시 확장해 빠른 서비스 전환 필요 |
| **Multi-Site Active-Active** | 양쪽 리전 모두 **100% 풀 스케일 동시 트래픽 처리** | **거의 0 (초 단위)** | **거의 0** | **최고** | 글로벌 금융 결제·항공 예약 등 다운타임 불허(Zero Downtime) 시스템 |

### 15.2 고가용성 클러스터 장애: Split-Brain과 Quorum / Fencing

Active-Active 또는 HA 클러스터에서 두 노드 간의 **하트비트(Heartbeat) 네트워크 링크만 단절**되면, 양쪽 노드 모두 "상대방이 죽었다"고 오판하여 동시에 자신이 Primary(Master)라고 선언하고 동일 스토리지에 쓰기를 시도하는 **Split-Brain(스플릿 브레인)** 이 발생해 데이터가 영구 손상됩니다.

- **해결 아키텍처**:
  1. **Quorum (정족수 — 홀수 노드/Witness)**: 과반수(`N/2 + 1`) 투표를 얻은 파티션만 쓰기 권한을 유지하도록 3대 이상 홀수 노드 또는 클라우드 **Quorum Witness** 를 배치합니다.
  2. **STONITH / Fencing (강제 격리)**: 정족수를 잃은 노드의 전원을 PDU/BMC API로 즉시 강제 차단(Shoot The Other Node In The Head)해 데이터 쓰기 충돌을 원천 봉쇄합니다.

### 15.3 실전 아키텍처 점검 CLI & Domain 3 시험 함정 총정리

```bash
# 1. BGP RPKI 상태 및 DNSSEC 서명 체인 검증 (dig +dnssec)
dig +dnssec +multi cloudflare.com A @1.1.1.1 | grep -E "flags:|RRSIG|DNSKEY"

# 2. AWS KMS CMK 자동 키 교체(Annual Key Rotation) 활성화 여부 감사
aws kms get-key-rotation-status --key-id alias/prod-pii-cmk

# 3. Kubernetes 네임스페이스 내 Default-Deny 정책 누락 여부 빠른 확인
kubectl get networkpolicy -A -o custom-columns="NAMESPACE:.metadata.namespace,NAME:.metadata.name,PODS:.spec.podSelector"
```

> **🎯 Domain 3 최종 시험 함정**:
> 1. "클라우드 S3 버킷 데이터를 암호화하되, 클라우드 제공자(CSP)조차 복호화 키를 절대 보유하지 못하게 하고 싶다" → **HYOK (Hold Your Own Key / External Key Store)** 또는 **Client-Side Encryption** (SSE-S3나 일반 SSE-KMS는 CSP 내부에서 KMS 복호화가 일어남).
> 2. "AWS Security Group에서 특정 공격자 IP `203.0.113.5` 하나만 차단(Explicit Deny)하고 싶다" → Security Group은 Allow 규칙만 지원하므로 불가하며, 서브넷 경계의 **Network ACL (NACL — Explicit Deny 지원)** 또는 앞단 **WAF / Network Firewall** 에 차단 규칙을 넣어야 합니다.
> 3. "지사-본사 VPN에서 트래픽이 정상 통신하다가 대용량 파일 전송만 먹통이 된다" → IPsec/GRE 터널 헤더 추가에 따른 **MTU 초과 및 ICMP Fragmentation Needed 차단(PMTUD 블랙홀)** 문제이므로 터널 인터페이스의 **MTU 축소(예: 1400) 및 TCP MSS Clamping** 을 적용해야 합니다.


---

## 16. 무선 PKI 검증 · Service Mesh 신원(`SPIFFE`) 및 SD-WAN 아키텍처 심화

### 16.1 WPA3-Enterprise (`192-bit CNSA`) 및 EAP-TLS vs PEAP 인증서 검증 함정

기업 무선랜(802.1X) 구축 시 단순히 암호화 방식만 WPA2에서 WPA3로 올리는 것으로는 부족하며, **단말(Supplicant)이 RADIUS 서버의 진위 여부를 검증하는 설정**이 빠지면 공격자의 가짜 AP(**Evil Twin + Rogue RADIUS**)에 자격증명이 그대로 탈취됩니다.

- **PEAP/MSCHAPv2 환경의 Evil Twin 탈취 원리**: 단말 OS 설정에서 **"서버 인증서 유효성 검사(Validate Server Certificate)"** 및 **신뢰할 수 있는 루트 CA / RADIUS 서버 SAN 고정(Pinning)** 을 누락하면, 공격자가 동일 SSID의 Evil Twin AP를 띄워 자체 서명 인증서로 TLS 터널을 맺고 내부 MSCHAPv2 챌린지-응답을 가로채 오프라인 크래킹합니다.
- **최고 보안 해법 (`WPA3-Enterprise 192-bit` + `EAP-TLS`)**:
  - `EAP-TLS` 는 **클라이언트 단말과 RADIUS 서버 양쪽이 모두 사내 PKI 인증서로 상호 인증**하므로 비밀번호 자체가 네트워크를 흐르지 않아 Evil Twin 피싱이 원천 불가능합니다.
  - **WPA3-Enterprise 192-bit 모드**는 국방·금융용 CNSA Suite 수준인 **AES-256-GCM**, **HMAC-SHA-384**, **ECDSA/ECDH P-384** 를 강제합니다.

### 16.2 Zero Trust 워크로드 신원(`SPIFFE / SPIRE`) & SD-WAN 오버레이 보안

클라우드와 Kubernetes 환경에서는 Pod의 IP 주소가 수시로 바뀌므로 IP 기반 방화벽 규칙이 금방 무력화됩니다. 이를 해결하기 위해 **IP가 아닌 암호학적 워크로드 ID** 를 부여하는 표준이 **SPIFFE (Secure Production Identity Framework for Everyone)** 입니다.

1. **SPIFFE ID & SVID**: 각 마이크로서비스 Pod는 `spiffe://prod.corp.internal/ns/payments/sa/checkout` 형식의 고유 URI와 수명이 짧은 X.509 인증서(**SVID**)를 자동 발급받아 Service Mesh(Istio/Envoy)에서 **mTLS** 상호 인증에 사용합니다.
2. **SD-WAN Underlay vs Overlay 분리**: 다수 지사를 연결할 때 공용 인터넷(Broadband/5G)과 MPLS 같은 물리 회선(**Underlay**) 위에, 중앙 SD-WAN 컨트롤러가 관리하는 암호화된 IPsec/DTLS 터널(**Overlay**)을 얹어 애플리케이션 중요도별로 경로를 동적 제어하고 SASE/SSE 클라우드 엣지로 트래픽을 직접 보냅니다.

```yaml
# Istio Service Mesh L7 AuthorizationPolicy: SPIFFE 워크로드 ID 기반 mTLS 접근 통제
apiVersion: security.istio.io/v1
kind: AuthorizationPolicy
metadata:
  name: ledger-strict-mtls
  namespace: prod-finance
spec:
  selector:
    matchLabels:
      app: ledger-core
  action: ALLOW
  rules:
    - from:
        - source:
            principals: ["cluster.local/ns/prod-payments/sa/checkout-api"]
      to:
        - operation:
            methods: ["POST"]
            paths: ["/v1/ledger/commit"]
```
