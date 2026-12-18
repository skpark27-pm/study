# 📖 CompTIA Security+ (SY0-701) 대백과 용어사전

> 시험 출제 빈도가 가장 높은 핵심 개념을 **6대 카테고리 · 38개 심층 항목**으로 정리했습니다. 각 항목은 **핵심 정의 · 동작 원리 · 실무 예시 · 시험 함정**으로 구성됩니다.

---

## 1. Zero Trust & 접근 통제

### 1. Zero Trust Architecture (PE / PA / PEP)
- **핵심 정의**: 경계 내부라도 암묵적으로 신뢰하지 않고 모든 요청을 신원·단말 태세·컨텍스트 기반으로 매번 검증하는 보안 아키텍처(NIST SP 800-207).
- **동작 원리**: Control Plane의 **Policy Engine(PE)** 이 신뢰 점수로 접근을 결정하고, **Policy Administrator(PA)** 가 세션을 생성·종료하면, Data Plane의 **Policy Enforcement Point(PEP)** 가 실제 트래픽을 허용/차단합니다.
- **실무 예시**: 원격 근무자가 사내 ERP 접속 시 PEP(ZTNA 게이트웨이)가 요청을 가로채고, PE가 Okta 인증 + CrowdStrike 단말 점수를 확인 후 임시 세션 토큰을 발급합니다.
- **시험 함정**: 트래픽 경로상에서 실제 패킷을 차단하는 주체는 PE가 아니라 **PEP(Data Plane)** 입니다.

### 2. RBAC vs ABAC vs DAC vs MAC
- **핵심 정의**: 운영체제 및 애플리케이션의 4대 접근 통제 모델.
- **동작 원리**: **DAC**(소유자가 권한 부여), **MAC**(중앙 관리자가 보안 레이블로 강제, 군사/기밀), **RBAC**(직무 역할 기반), **ABAC**(사용자·리소스·시간·위치 등 다중 속성 동적 평가).
- **실무 예시**: "영업부(Role) 직원이 업무 시간(09~18시)에 사내 IP에서만 고객 DB 열람 가능" → **ABAC**.
- **시험 함정**: 가장 엄격하며 사용자가 권한을 임의로 변경할 수 없는 모델은 **MAC(Mandatory Access Control)** 입니다.

### 3. PAM (Privileged Access Management) & JIT (Just-in-Time)
- **핵심 정의**: 관리자(`root`, `Domain Admin`) 계정의 자격증명을 볼트에 보관하고 필요 시에만 일시적으로 권한을 부여하는 체계.
- **동작 원리**: 평소에는 일반 권한으로 작업하다 승인 워크플로우를 거쳐 **JIT** 로 일정 시간(예: 2시간) 동안만 권한 상승 및 세션 녹화를 수행합니다.
- **실무 예시**: CyberArk나 AWS IAM Identity Center를 통해 프로덕션 DB 접근 시 일회용 임시 자격증명 발급.
- **시험 함정**: 상시 관리자 권한(Standing Privilege)을 유지한 채 MFA만 거는 것은 PAM의 핵심인 **JIT/Zero Standing Privilege** 와 다릅니다.

### 4. SSO · SAML 2.0 · OAuth 2.0 · OIDC
- **핵심 정의**: 연합 신원 인증(Federated Identity) 및 권한 위임 프로토콜군.
- **동작 원리**: **SAML 2.0**(XML 기반, 기업용 웹 SSO), **OAuth 2.0**(JSON/Token 기반 **권한 부여 Authorization**), **OIDC**(OAuth 2.0 위에 ID Token을 얹은 **인증 Authentication** 레이어).
- **실무 예시**: "Google로 로그인"하여 프로필 정보를 가져오는 것은 **OIDC**, 구글 캘린더 읽기 권한만 앱에 위임하는 것은 **OAuth 2.0**.
- **시험 함정**: OAuth 2.0 단독으로는 사용자 신원 인증(Authentication) 프로토콜이 아닙니다(**Authorization** 전용).

### 5. NAC (Network Access Control) & 802.1X
- **핵심 정의**: 단말이 유무선 네트워크에 접속하기 전 신원과 보안 태세(Posture)를 검증하는 포트 기반 접근 통제.
- **동작 원리**: Supplicant(단말) → Authenticator(스위치/AP) → Authentication Server(RADIUS/TACACS+) 구조로 EAP 인증을 수행하고, 미준수 단말은 **Quarantine(검역) VLAN** 으로 격리합니다.
- **실무 예시**: 백신 업데이트가 30일 이상 지난 노트북이 사내 LAN에 꽂히면 패치 서버만 접근 가능한 격리망으로 자동 이동.
- **시험 함정**: NAC는 L7 웹 공격을 막는 WAF와 달리 **L2/L3 네트워크 접속 시점**의 단말 상태 검증에 사용됩니다.

### 6. Least Privilege vs Separation of Duties
- **핵심 정의**: 최소 권한(Least Privilege)은 직무 수행에 필요한 최소한의 권한만 부여하는 원칙이고, 직무 분리(SoD)는 단일 개인이 중요 프로세스를 단독 완결하지 못하도록 권한을 쪼개는 원칙입니다.
- **동작 원리**: SoD는 내부자 공모나 사기를 방지하기 위해 "요청자"와 "승인자"를 분리합니다.
- **실무 예시**: 개발자는 운영 DB 스키마 변경 권한이 없고(Least Privilege), 자금 이체 요청자와 최종 승인자를 다른 직원으로 지정(SoD).
- **시험 함정**: "내부자의 횡령/부정 행위를 방지하기 위해 두 명 이상의 승인을 요구"하는 시나리오는 **Separation of Duties(또는 Two-Person Integrity)** 입니다.

---

## 2. PKI & 암호화

### 7. OCSP Stapling vs CRL vs OCSP
- **핵심 정의**: 디지털 인증서의 만료 전 폐지(Revocation) 여부를 클라이언트가 확인하는 3가지 메커니즘.
- **동작 원리**: **CRL**은 CA의 폐지 목록 전체를 주기적으로 다운로드(지연 발생), **OCSP**는 클라이언트가 CA에 실시간 질의(프라이버시 노출), **OCSP Stapling**은 웹 서버가 CA 서명 응답을 미리 받아 TLS 핸드셰이크 시 직접 첨부합니다.
- **실무 예시**: Nginx에서 `ssl_stapling on; ssl_stapling_verify on;` 설정으로 지연과 프라이버시 문제를 동시에 해결.
- **시험 함정**: 클라이언트의 브라우징 이력이 CA에 노출되지 않으면서 실시간 폐지 검증이 가능한 최선의 방식은 **OCSP Stapling** 입니다.

### 8. Symmetric vs Asymmetric Encryption & Hybrid
- **핵심 정의**: 대칭키 암호(AES, ChaCha20)는 암·복호화에 동일 키를 사용하고, 비대칭키 암호(RSA, ECC)는 공개키·개인키 쌍을 사용합니다.
- **동작 원리**: 대칭키는 대용량 데이터 처리에 매우 빠르지만 키 배송 문제가 있고, 비대칭키는 느리지만 키 교환과 전자서명에 적합합니다. 따라서 TLS는 비대칭키로 대칭 세션키를 안전하게 교환하는 **하이브리드 암호화**를 씁니다.
- **실무 예시**: TLS 1.3에서 **ECDHE** 로 세션키를 합의하고, 실제 HTTP 페이로드는 **AES-256-GCM** 으로 암호화.
- **시험 함정**: 전자서명(Digital Signature)은 송신자의 **개인키(Private Key)** 로 서명하고 수신자가 송신자의 **공개키(Public Key)** 로 검증합니다(암호화와 정반대!).

### 9. Salting & Key Stretching (`Argon2`, `bcrypt`)
- **핵심 정의**: 비밀번호 저장 시 무차별 대입 및 레인보우 테이블 공격을 무력화하는 해싱 기법.
- **동작 원리**: 사용자마다 고유한 난수(**Salt**)를 붙여 사전 계산된 해시 테이블을 무력화하고, **Key Stretching**(수천~수만 회 반복 해싱 또는 메모리 하드 연산)으로 GPU 크래킹 속도를 늦춥니다.
- **실무 예시**: `Argon2id` 또는 `bcrypt` (Cost Factor 12 이상)로 비밀번호 저장.
- **시험 함정**: 단순 SHA-256 해시는 너무 빨라 GPU 크래킹에 취약하며, **Pepper**는 DB가 아닌 별도 HSM/환경변수에 저장하는 비밀값이라는 점에서 Salt와 다릅니다.

### 10. Perfect Forward Secrecy (PFS)
- **핵심 정의**: 서버의 장기 개인키가 미래에 유출되더라도 과거에 도청·수집된 암호화 트래픽을 복호화할 수 없도록 보장하는 성질.
- **동작 원리**: 매 세션마다 일회성(Ephemeral) 디피-헬만 키 교환(**ECDHE / DHE**)을 수행해 세션 종료 후 키를 즉시 폐기합니다.
- **실무 예시**: TLS 1.3은 정적 RSA 키 교환을 아예 제거하고 **ECDHE** 기반 PFS만 허용합니다.
- **시험 함정**: 정적 RSA 키 교환은 서버 개인키 유출 시 과거 녹화된 모든 패킷이 복호화되므로 PFS를 제공하지 못합니다.

### 11. Tokenization vs Data Masking
- **핵심 정의**: 민감 데이터를 비식별화하는 두 가지 대표 기법.
- **동작 원리**: **Tokenization**은 원본 값을 보안 볼트(Vault)에 저장하고 형식만 같은 무작위 토큰으로 대체하며, **Masking**은 원본 일부를 `*` 등으로 가려 비가역적으로 표시합니다.
- **실무 예시**: 결제 시스템에서 카드번호(PAN)를 토큰으로 치환해 백엔드 DB의 PCI-DSS 감사 범위를 축소.
- **시험 함정**: 개발/테스트 DB 복제 시 원본 복원이 불필요하다면 **Masking** 또는 Synthetic Data가 적합하며, 결제 재사용이 필요하면 **Tokenization** 입니다.

### 12. HSM (Hardware Security Module) vs TPM
- **핵심 정의**: 암호화 키를 안전하게 생성·저장·연산하는 하드웨어 보안 모듈.
- **동작 원리**: **HSM**은 네트워크/서버에 장착되어 CA 루트키, 결제 키 등 대량의 키를 변조 방지(Tamper-Resistant) 환경에서 관리하고, **TPM**은 마더보드에 내장된 칩으로 BitLocker 디스크 암호화 키와 부팅 무결성(Measured Boot)을 보호합니다.
- **실무 예시**: AWS CloudHSM으로 PKI Root CA 개인키 보호 / 노트북 TPM 2.0으로 BitLocker 자동 잠금 해제.
- **시험 함정**: 단말 하드웨어 부팅 무결성 및 로컬 디스크 키 보호는 **TPM**, 엔터프라이즈 중앙 키 관리 및 고성능 암호 연산은 **HSM** 입니다.

---

## 3. 위협, 공격 & 취약점

### 13. BEC (Business Email Compromise)
- **핵심 정의**: 경영진이나 거래처를 정교하게 사칭해 송금, 기프트카드 구매, 기밀 파일 회신을 유도하는 표적 사회공학 공격.
- **동작 원리**: 도메인 스푸핑, 유사 도메인(Lookalike Domain), 또는 실제 임원 계정 탈취 후 긴급성과 비밀 유지를 강조합니다.
- **실무 예시**: "CEO인데 지금 인수합병 건으로 비밀리에 이 계좌로 송금해 주세요" 이메일.
- **시험 함정**: 기술적 방어는 **SPF + DKIM + DMARC**(`p=reject`)이며, 절차적 방어는 유선 콜백 등 **대역 외(Out-of-Band) 이중 확인**입니다.

### 14. Watering Hole Attack
- **핵심 정의**: 특정 표적 조직/직군이 자주 방문하는 제3자 웹사이트를 미리 해킹해 악성코드를 심어두는 공격.
- **동작 원리**: 피해자가 직접 피싱 링크를 누르게 하는 대신, 신뢰하는 정상 커뮤니티·협력사 사이트 방문 시 드라이브 바이 다운로드(Drive-by Download)로 감염시킵니다.
- **실무 예시**: 국방 연구원들이 자주 찾는 학회 포털을 변조해 제로데이 익스플로잇 배포.
- **시험 함정**: 불특정 다수 대상 스팸이 아니라 **특정 집단의 방문 습관을 노린 표적 공격**이라는 점이 핵심입니다.

### 15. Fileless Malware & Living off the Land (LotL)
- **핵심 정의**: 디스크에 악성 실행 파일(`.exe`)을 저장하지 않고, OS에 기본 내장된 정상 관리 도구를 악용해 메모리에서만 동작하는 공격.
- **동작 원리**: `PowerShell -EncodedCommand`, `WMI`, `mshta`, `certutil` 등을 악용해 파일 기반 시그니처 안티바이러스를 우회합니다.
- **실무 예시**: 악성 매크로가 디스크 쓰기 없이 PowerShell을 호출해 메모리 내 셸코드 직접 실행.
- **시험 함정**: 전통적 AV(시그니처 기반)로는 탐지가 어려우며 **EDR(행위·메모리 모니터링)** 과 PowerShell Script Block Logging이 필수 방어 수단입니다.

### 16. SQL Injection (SQLi) vs XSS vs CSRF
- **핵심 정의**: 웹 애플리케이션 3대 핵심 취약점.
- **동작 원리**: **SQLi**는 입력값이 DB 쿼리 구조를 변조, **XSS**는 악성 스크립트가 피해자 브라우저에서 실행, **CSRF**는 피해자의 인증된 세션 쿠키를 악용해 의도치 않은 요청을 서버로 전송합니다.
- **실무 예시**: SQLi 방어는 `SELECT * FROM users WHERE id = ?` (**Parameterized Query**), XSS 방어는 출력 인코딩 + CSP, CSRF 방어는 Anti-CSRF 토큰 + `SameSite=Strict`.
- **시험 함정**: 입력값 검증(Input Validation)만으로는 부족하며 SQLi의 근본 해결책은 항상 **Prepared Statements(Parameterized Queries)** 입니다.

### 17. SSRF (Server-Side Request Forgery)
- **핵심 정의**: 공격자가 웹 서버로 하여금 공격자가 지정한 내부 네트워크나 클라우드 메타데이터 URL로 HTTP 요청을 보내게 만드는 취약점.
- **동작 원리**: 외부에서 직접 접근할 수 없는 내부 관리자 페이지나 클라우드 인스턴스 메타데이터(`http://169.254.169.254/latest/meta-data/`)를 서버가 대신 조회해 응답을 노출합니다.
- **실무 예시**: URL 미리보기 기능에 `http://169.254.169.254/` 를 입력해 AWS IAM 임시 자격증명 탈취.
- **시험 함정**: 클라우드 환경에서 SSRF 피해를 막는 핵심 설정은 세션 토큰을 요구하는 **IMDSv2** 강제입니다.

### 18. Supply Chain Attack (소프트웨어/하드웨어 공급망 공격)
- **핵심 정의**: 표적 조직의 보안이 견고할 때, 해당 조직이 신뢰하고 사용하는 벤더의 소프트웨어 업데이트, 오픈소스 라이브러리, 하드웨어를 침해하는 공격.
- **동작 원리**: 정상적인 디지털 서명이 포함된 벤더 업데이트 서버나 CI/CD 파이프라인에 악성코드를 삽입해 고객사 전체로 자동 배포합니다(예: SolarWinds).
- **실무 예시**: `npm`이나 `PyPI` 패키지 타이포스쿼팅 또는 빌드 서버 침해.
- **시험 함정**: 공급망 투명성과 취약 라이브러리 추적에는 **SBOM (Software Bill of Materials)** 생성·검증이 핵심 대응책입니다.

### 19. Privilege Escalation & Lateral Movement
- **핵심 정의**: 초기 침투 후 공격자가 더 높은 권한을 얻거나(Privilege Escalation) 내부 네트워크의 다른 시스템으로 이동(Lateral Movement)하는 단계.
- **동작 원리**: 수직적 권한 상승(일반 사용자 → SYSTEM/root) 후, Pass-the-Hash, Kerberoasting, RDP/SMB를 통해 도메인 컨트롤러까지 확산합니다.
- **실무 예시**: 덤프한 NTLM 해시로 비밀번호 평문 없이 다른 서버 인증(Pass-the-Hash).
- **시험 함정**: 측면 이동을 가장 효과적으로 봉쇄하는 아키텍처는 **마이크로 세그멘테이션(Micro-segmentation)** 과 관리자 워크스테이션 분리입니다.

---

## 4. 보안 아키텍처 & 네트워크

### 20. WAF vs NGFW vs IPS
- **핵심 정의**: 네트워크 및 애플리케이션 경계 방어 장비 3총사.
- **동작 원리**: **WAF**는 L7 HTTP/HTTPS 페이로드를 해석해 SQLi/XSS를 차단하고, **NGFW**는 L3~L7 상태 기반 필터링+DPI+애플리케이션 제어를 수행하며, **IPS**는 인라인에서 시그니처/이상 행위 기반 공격 패킷을 실시간 드롭합니다.
- **실무 예시**: HTTPS로 암호화된 API 서버의 JSON 페이로드 내 SQLi 탐지에는 SSL 복호화가 가능한 **WAF** 가 필수입니다.
- **시험 함정**: 일반 포트 기반 방화벽이나 네트워크 IPS는 애플리케이션 로직과 HTTP 세션 맥락을 이해하는 **WAF** 를 대체할 수 없습니다.

### 21. Forward Proxy vs Reverse Proxy
- **핵심 정의**: 트래픽 중계 방향에 따른 프록시 서버 구분.
- **동작 원리**: **Forward Proxy**는 내부 클라이언트 앞단에서 아웃바운드 요청을 대리(URL 필터링, 익명화)하고, **Reverse Proxy**는 외부 요청을 받아 내부 서버로 전달(로드 밸런싱, TLS 종단, 서버 IP 은닉)합니다.
- **실무 예시**: 사내 직원의 유해 사이트 차단(Forward Proxy) vs Cloudflare/Nginx 앞단 배치(Reverse Proxy).
- **시험 함정**: 내부 웹 서버를 보호하고 외부로부터 실제 서버 토폴로지를 숨기는 것은 **Reverse Proxy** 입니다.

### 22. CASB vs SASE (SSE)
- **핵심 정의**: 클라우드 및 원격 근무 환경의 보안 통합 프레임워크.
- **동작 원리**: **CASB**는 조직과 SaaS 사이에서 Shadow IT 탐지, 클라우드 DLP, 접근 통제를 수행하고, **SASE**는 네트워킹(SD-WAN)과 보안 서비스 엣지(**SSE**: ZTNA, SWG, CASB, FWaaS)를 클라우드로 통합 제공합니다.
- **실무 예시**: 직원이 허가되지 않은 AI 번역 사이트에 사내 문서를 붙여넣는 행위를 **CASB** 로 탐지·차단.
- **시험 함정**: 온프레미스 본사로 모든 트래픽을 되돌리는 **VPN 헤어피닝(Hairpinning)** 비효율을 제거하는 클라우드 통합 모델이 **SASE** 입니다.

### 23. TLS 1.3 vs mTLS vs IPsec (AH/ESP)
- **핵심 정의**: 전송 계층 및 네트워크 계층 암호화 프로토콜.
- **동작 원리**: **TLS 1.3**은 1-RTT 핸드셰이크와 PFS를 강제하고, **mTLS**는 클라이언트-서버 상호 인증서를 검증하며, **IPsec ESP**는 IP 패킷 전체의 기밀성(암호화)과 무결성을 제공합니다(**AH**는 암호화 미지원).
- **실무 예시**: 쿠버네티스 마이크로서비스 간 제로 트러스트 통신에 **mTLS** 적용 / 지사-본사 간 Site-to-Site VPN에 **IPsec ESP Tunnel Mode** 적용.
- **시험 함정**: IPsec 문제에서 "암호화(Confidentiality)가 필요한 경우" 반드시 **ESP** 를 선택해야 합니다(**AH** 는 무결성/인증만 제공).

### 24. Micro-segmentation & Air Gap
- **핵심 정의**: 네트워크 내부 확산 방지 및 물리적 망분리 기법.
- **동작 원리**: **Micro-segmentation**은 소프트웨어 정의 네트워크(SDN)나 호스트 방화벽으로 워크로드/VM 단위까지 세밀하게 East-West 트래픽을 통제하며, **Air Gap**은 중요 시스템(OT/ICS, 백업)을 외부 네트워크와 물리적으로 완전 분리합니다.
- **실무 예시**: 웹 서버와 DB 서버 간에도 지정된 포트 외 통신을 차단(Micro-segmentation) / 원자력 발전소 제어망(Air Gap).
- **시험 함정**: 에어갭 환경이라도 USB 메모리나 유지보수 노트북을 통한 감염 위험(예: Stuxnet)은 존재합니다.

### 25. RPO vs RTO & Cold/Warm/Hot Site
- **핵심 정의**: 비즈니스 연속성(BCP) 및 재해 복구(DR)의 핵심 목표 지표와 복구 사이트 유형.
- **동작 원리**: **RPO**는 허용 가능한 최대 데이터 손실 시간(백업 주기 결정), **RTO**는 서비스 복구까지 허용 가능한 최대 중단 시간(사이트 유형 결정)입니다. **Hot Site**는 실시간 동기화로 RTO가 가장 짧고 비용이 가장 높습니다.
- **실무 예시**: RPO 15분 / RTO 1시간 요구 시 → 15분 주기 스냅샷 복제 + Warm/Hot Site 구성.
- **시험 함정**: "데이터 손실량"과 직결되는 것은 **RPO**, "다운타임/복구 소요 시간"과 직결되는 것은 **RTO** 입니다.

### 26. Differential vs Incremental Backup
- **핵심 정의**: 전체 백업(Full) 이후 변경된 데이터를 효율적으로 저장하는 두 가지 증분 방식.
- **동작 원리**: **Differential**은 마지막 Full 이후 모든 변경분을 누적 저장(복구 시 Full + 최신 Diff 1개 필요), **Incremental**은 직전 백업 이후 변경분만 저장(백업은 가장 빠르지만 복구 시 Full + 모든 Inc 체인 필요).
- **실무 예시**: 일요일 Full 후 월~목 Incremental 수행 시 수요일 장애 복구에는 일(Full)+월+화+수 4개 세트가 모두 필요합니다.
- **시험 함정**: "백업 시간이 가장 빠른 것"은 **Incremental**, "복구 시간이 더 빠르고 단순한 것"은 **Differential** 입니다.

---

## 5. 보안 운영 (SOC) & 사고 대응

### 27. SIEM vs SOAR vs XDR
- **핵심 정의**: 현대 보안 관제 센터(SOC)의 3대 핵심 운영 플랫폼.
- **동작 원리**: **SIEM**은 이기종 로그를 수집·정규화해 상관분석 경보를 생성하고, **SOAR**는 플레이북으로 차단·티켓팅을 자동화하며, **XDR**은 단말·네트워크·클라우드·이메일 텔레메트리를 네이티브로 통합 탐지·대응합니다.
- **실무 예시**: SIEM이 다수 로그인 실패 후 성공을 탐지하면 SOAR가 자동으로 해당 계정을 잠그고 Slack 알림을 발송.
- **시험 함정**: 로그 보관 및 컴플라이언스 감사 추적의 중심은 **SIEM**, 반복 대응 자동화는 **SOAR** 입니다.

### 28. IDS vs IPS & Signatures vs Anomaly
- **핵심 정의**: 네트워크 침입 탐지(수동) 및 차단(능동) 시스템과 탐지 엔진 유형.
- **동작 원리**: **IDS**는 SPAN 포트에서 복제 트래픽을 감시해 경보만 울리고, **IPS**는 인라인에서 악성 패킷을 드롭합니다. **Signature** 기반은 알려진 공격에 정확하고, **Anomaly(행위)** 기반은 제로데이 탐지가 가능하나 오탐이 높습니다.
- **실무 예시**: 정상 트래픽 기준선(Baseline)을 학습해 비정상 대용량 아웃바운드 전송을 탐지하는 것은 **Anomaly-based IDS**.
- **시험 함정**: 암호화된 트래픽 내부를 검사하려면 TLS 복호화(Inspection)가 동반되어야 합니다.

### 29. DLP (Data Loss Prevention) & FIM (File Integrity Monitoring)
- **핵심 정의**: 데이터 유출 방지(DLP)와 핵심 파일 변조 감시(FIM).
- **동작 원리**: **DLP**는 정규식·키워드·태깅으로 기밀 데이터의 외부 전송/복사를 차단하고, **FIM**은 중요 시스템 파일의 암호화 해시(SHA-256)를 주기적으로 비교해 무단 수정을 탐지합니다.
- **실무 예시**: 직원이 고객 주민번호 CSV를 개인 Gmail로 첨부할 때 차단(DLP) / `/etc/shadow` 파일 해시 변경 즉시 경보(FIM).
- **시험 함정**: DLP는 **데이터 기밀성(반출 차단)**, FIM은 **시스템 파일 무결성(변조 탐지)** 에 초점을 둡니다.

### 30. Credentialed Scan vs Penetration Test
- **핵심 정의**: 보안 취약점을 점검하는 두 가지 검증 기법.
- **동작 원리**: **Credentialed Scan**은 시스템 계정으로 로그인해 로컬 설정과 누락 패치까지 정확히 스캔(수동적)하며, **Penetration Test**는 실제 공격자처럼 취약점을 익스플로잇해 침투 가능성을 입증(능동적)합니다.
- **실무 예시**: OpenVAS/Nessus에 SSH 키를 넣어 내부 패키지 취약점 점검(Credentialed Scan) / RoE 합의 후 모의 해킹 수행(Pen Test).
- **시험 함정**: 비인증 스캔에서 보이지 않던 로컬 OS 패치 누락을 찾으려면 **Credentialed Scan** 을 수행해야 합니다.

### 31. Incident Response 6단계 (PICERL)
- **핵심 정의**: NIST SP 800-61 기반 표준 사고 대응 수명주기.
- **동작 원리**: **Preparation**(준비) → **Identification/Detection**(탐지·분석) → **Containment**(봉쇄) → **Eradication**(근절) → **Recovery**(복구) → **Lessons Learned**(사후 강평).
- **실무 예시**: 랜섬웨어 감염 PC 발견 시 가장 먼저 LAN 케이블 분리 또는 EDR 네트워크 격리(**Containment**) 수행.
- **시험 함정**: 사고 초기 분석(Identification) 직후 가장 먼저 해야 할 일은 전원 차단이 아니라 **네트워크 격리(Containment)** 입니다(전원 차단 시 RAM 증거 소실).

### 32. Order of Volatility & Chain of Custody
- **핵심 정의**: 디지털 포렌식 증거 수집 순서와 법적 증거 무결성 유지 절차.
- **동작 원리**: **Order of Volatility** 에 따라 CPU/캐시 → **RAM(메모리)** → 네트워크 상태 → 디스크 순으로 가장 휘발성이 높은 데이터부터 수집하고, **Chain of Custody** 양식에 수집자·일시·SHA-256 해시를 기록합니다.
- **실무 예시**: 침해된 리눅스 서버에서 `LiME` 등으로 메모리 덤프를 먼저 뜬 뒤 디스크 이미지(`dd`) 생성.
- **시험 함정**: 살아있는 시스템(Live System)의 전원을 바로 끄면 암호화 키와 메모리 상주 악성코드가 영구 손실됩니다.

---

## 6. GRC, 리스크 & 계약

### 33. Quantitative Risk (`SLE`, `ARO`, `ALE`)
- **핵심 정의**: 자산 가치와 손실 확률을 화폐 단위로 정량화하는 리스크 계산 프레임워크.
- **동작 원리**: $\text{SLE} = \text{AV} \times \text{EF}$, $\text{ALE} = \text{SLE} \times \text{ARO}$. 연간 보안 통제 비용이 통제로 인한 ALE 감소분보다 적어야 투자 타당성이 인정됩니다.
- **실무 예시**: 서버 가치 \$50,000, 손실률(EF) 50%, 연간 발생률(ARO) 0.2 → $\text{SLE} = \$25,000$, $\text{ALE} = \$5,000$.
- **시험 함정**: **ARO**는 1년 기준 횟수이므로 "4년에 1번 발생"이라면 `ARO = 1/4 = 0.25` 를 대입해야 합니다.

### 34. Due Diligence vs Due Care
- **핵심 정의**: 법적·관리적 보안 책임의 두 축.
- **동작 원리**: **Due Diligence**는 위험을 사전에 조사·식별·평가하는 행위("알기"), **Due Care**는 합리적인 보안 통제를 실제로 구현하고 유지하는 행위("행하기")입니다.
- **실무 예시**: 클라우드 벤더 계약 전 SOC 2 보고서 검토(**Due Diligence**) / 취약점 발표 즉시 긴급 패치 적용(**Due Care**).
- **시험 함정**: "정책 수립 및 위험 평가(조사)"는 **Due Diligence**, "통제 구현 및 실무 적용"은 **Due Care** 로 구분합니다.

### 35. SLA vs MSA vs SOW vs MOU vs NDA
- **핵심 정의**: 제3자 벤더 및 파트너십 관리에 사용되는 5대 계약·합의 문서.
- **동작 원리**: **SLA**(가용성/응답시간 등 수치 지표), **MSA**(장기 거래 기본 법적 틀), **SOW**(특정 프로젝트 범위/산출물), **MOU**(비구속 협력 의향), **NDA**(기밀 유지).
- **실무 예시**: "업타임 99.95% 미달 시 월 이용료 10% 크레딧" → **SLA**.
- **시험 함정**: 시스템 간 기술적 네트워크 연동 보안 요구사항을 정의하는 문서는 **ISA (Interconnection Security Agreement)** 입니다.

### 36. Policy vs Standard vs Procedure vs Guideline
- **핵심 정의**: 조직 보안 문서 계층의 강제성 구분.
- **동작 원리**: **Policy**(최상위 원칙), **Standard**(구체적 수치/기술 기준), **Procedure**(단계별 작업 지침)는 모두 **강제(Mandatory)** 이며, **Guideline**만 **권고(Advisory)** 입니다.
- **실무 예시**: "모든 데이터는 전송 중 암호화한다"(Policy) → "TLS 1.3 이상 사용"(Standard) → "Nginx TLS 설정 절차"(Procedure).
- **시험 함정**: 시험에서 "강제성이 없는 권장 사항(Recommended, Not Mandatory)"이 나오면 무조건 **Guideline** 입니다.

### 37. SOC 2 Type I vs Type II
- **핵심 정의**: 서비스 조직(클라우드/SaaS 벤더)의 보안·가용성·기밀성 통제를 검증하는 AICPA 감사 보고서.
- **동작 원리**: **Type I**은 특정 시점의 통제 설계 적정성만 평가하고, **Type II**는 일정 기간(보통 6~12개월) 동안 통제가 실제로 일관되게 운영되었는지 검증합니다.
- **실무 예시**: 금융권 SaaS 도입 실사 시 벤더에게 최소 **SOC 2 Type II** 보고서 제출 요구.
- **시험 함정**: 벤더의 지속적인 보안 운영 실효성을 보려면 Type I이 아닌 **Type II** 가 필요합니다.

### 38. MTBF vs MTTR vs MTTF
- **핵심 정의**: 시스템 신뢰성과 복구 민첩성을 측정하는 가용성 지표.
- **동작 원리**: **MTBF**(고장 간 평균 시간 — 높을수록 좋음), **MTTR**(평균 복구 시간 — 낮을수록 좋음), **MTTF**(수리 불가 부품의 평균 수명).
- **실무 예시**: 이중화(HA)와 자동 장애 조치(Failover) 도입으로 **MTTR** 을 4시간에서 5분으로 단축.
- **시험 함정**: 재해/장애 대응 자동화(SOAR, 자동 백업 복구)의 직접적 개선 효과는 **MTTR 감소**로 나타납니다.
