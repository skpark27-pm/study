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
