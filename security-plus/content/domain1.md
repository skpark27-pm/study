# Domain 1 & 2: 보안 기초, Zero Trust 및 위협·취약점 (34%)

> 공식 **Domain 1.0 General Security Concepts (12%)** 과 **Domain 2.0 Threats, Vulnerabilities, and Mitigations (22%)** 를 통합한 영역으로, 전체 시험의 **34%** 를 차지합니다.

---

## 1. 보안 통제 매트릭스 (Controls Matrix)

보안 통제는 **범주(Category)** 와 **기능(Function)** 의 2차원 매트릭스로 분류합니다. 시험에서는 특정 시나리오를 주고 어떤 범주/기능에 해당하는지 묻습니다.

| 기능 \ 범주 | Technical (기술적) | Managerial (관리적) | Operational (운영적) | Physical (물리적) |
| :--- | :--- | :--- | :--- | :--- |
| **Preventive (예방)** | 방화벽 ACL, MFA, 암호화, IPS | 보안 정책 수립, 백그라운드 체크 | 보안 인식 교육, 직무 순환 | 볼라드, 생체인식 출입문, 울타리 |
| **Deterrent (억제)** | 로그인 경고 배너, 허니팟 | 징계 규정 명시 | 경비원 순찰 안내 표지판 | CCTV 경고 표지, 야간 조명 |
| **Detective (탐지)** | SIEM 알림, IDS, FIM, 로그 감사 | 위험 평가, 내부 감사 | 보안 관제(SOC) 모니터링 | 모션 센서, CCTV 녹화 |
| **Corrective (교정)** | 백신 격리/치료, 백업 복원, 패치 | 사고 대응 계획(IRP) 실행 | 비상 대응팀 출동 | 소화기/스프링클러 작동 |
| **Compensating (보상)** | 레거시 OS 앞단 WAF/네트워크 격리 | 이중 통제(Two-Person Rule) | 수동 승인 절차 대체 | 정전 시 비상 발전기 |

---

## 2. Zero Trust Architecture (NIST SP 800-207)

전통적인 "신뢰하되 검증(Trust but Verify)" 경계 모델을 폐기하고 **"절대 신뢰하지 말고 항상 검증하라(Never Trust, Always Verify)"** 를 구현합니다.

### 2대 플레인(Plane)과 핵심 컴포넌트

1. **Control Plane (제어 평면 — 의사결정)**
   - **Policy Engine (PE)**: 주체(Subject)의 신원, 단말 태세(Device Posture), 위협 인텔리전스, 컨텍스트를 종합 평가해 접근 허용/거부/해제를 **결정(Brain)** 합니다.
   - **Policy Administrator (PA)**: PE의 결정을 받아 실제 세션을 생성·종료하고, PEP에 동적 접근 토큰/자격증명을 전달하는 **세션 관리자**입니다.
2. **Data Plane (데이터 평면 — 트래픽 전달 및 강제)**
   - **Policy Enforcement Point (PEP)**: 클라이언트와 리소스 사이에서 PA의 명령에 따라 실제 트래픽을 **허용·차단·모니터링(Gatekeeper)** 합니다.

> **🎯 실전/시험 함정**: "트래픽 경로상에서 실제 차단을 수행하는 컴포넌트"는 **PEP(Data Plane)** 이며, "신뢰 점수를 계산해 접근 여부를 판단하는 컴포넌트"는 **PE(Control Plane)** 입니다. PE가 직접 패킷을 드롭하지 않는다는 점을 구분하세요.

---

## 3. PKI, 인증서 검증 및 현대 암호학

### 인증서 폐지 검증: CRL vs OCSP vs OCSP Stapling

| 방식 | 동작 메커니즘 | 장점 | 단점 / 시험 포인트 |
| :--- | :--- | :--- | :--- |
| **CRL** (Certificate Revocation List) | CA가 주기적으로 서명된 폐지 목록 파일 배포 | 오프라인 검증 가능, CA 실시간 부하 적음 | 목록 파일 비대화, 갱신 주기 동안 **실시간성 결여(지연)** |
| **OCSP** (Online Certificate Status Protocol) | 클라이언트가 접속마다 CA의 OCSP Responder에 실시간 질의 | 즉각적인 폐지 상태 확인 가능 | CA 서버 병목, 클라이언트의 방문 사이트 이력이 CA에 노출(**프라이버시 침해**) |
| **OCSP Stapling** | **웹 서버가 주기적으로 CA에서 서명된 OCSP 응답을 받아 캐싱** 후 TLS 핸드셰이크 시 클라이언트에 함께 전달 | **실시간성 + 저지연 + 프라이버시 보호** 모두 달성 | 서버 설정 필요(Must-Staple 확장과 함께 사용 시 다운그레이드 방어) |

### 해싱·솔팅·키 스트레칭 vs 암호화·토큰화

- **비밀번호 저장**: 대칭키 암호화(복호화 가능)가 아닌 **단방향 해시 + 고유 Salt + Key Stretching(Argon2id, bcrypt, PBKDF2)** 을 사용해야 레인보우 테이블 및 GPU 브루트포스를 방어합니다.
- **Tokenization vs Data Masking**:
  - **Tokenization**: 원본 결제 카드 번호(PAN) 등을 안전한 볼트(Vault)에 저장하고 형식만 유사한 무의미한 토큰으로 치환 → **PCI-DSS 규제 범위(Scope) 축소**에 최적.
  - **Masking**: 화면 출력이나 개발/테스트 DB용으로 일부 문자를 가림(`4111-****-****-1234`) → 비가역적 표시 제한.

```bash
# OpenSSL을 이용한 X.509 인증서 SAN(Subject Alternative Name) 및 유효기간 점검 예시
openssl s_client -connect api.example.com:443 -servername api.example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
```

---

## 4. 위협 행위자, 사회공학 및 취약점 관리

### 고빈출 사회공학 및 악성코드 공격 기법

- **BEC (Business Email Compromise)**: 임원·거래처를 사칭해 송금이나 기밀 회신을 유도하는 표적 이메일 사기(이메일 인증 **SPF + DKIM + DMARC** 조합으로 방어).
- **Watering Hole Attack**: 특정 표적 그룹(예: 방산 엔지니어)이 자주 방문하는 정상 커뮤니티/웹사이트를 미리 감염시켜 방문 시 악성코드를 유포하는 기법.
- **Typosquatting (URL Hijacking)**: `goog1e.com`처럼 오타를 노린 도메인 선점 공격.
- **Fileless Malware (Living off the Land, LotL)**: 디스크에 실행 파일을 남기지 않고 `PowerShell`, `WMI`, `certutil` 등 정상 OS 도구를 악용해 **메모리 내에서만** 실행 → 시그니처 기반 AV 우회, **EDR 행위 탐지**로 방어.

### CVSS v3.1/v4.0 & 취약점 완화(Mitigation) 우선순위

취약점 패치가 불가능한 레거시 시스템이 발견되었을 때, 시험에서는 **Compensation Control(보상 통제)** 또는 **Network Segmentation(네트워크 격리)** 을 정답으로 요구합니다.

| 공격 유형 | 핵심 원리 | 최우선 방어 / 완화 기법 |
| :--- | :--- | :--- |
| **SQL Injection (SQLi)** | 사용자 입력이 SQL 구문으로 해석됨 | **Parameterized Queries (Prepared Statements)** + 입력값 화이트리스트 검증 |
| **XSS (Cross-Site Scripting)** | 악성 JS가 피해자 브라우저에서 실행됨 | **Context-Aware Output Encoding** + **CSP(Content Security Policy)** + `HttpOnly` 쿠키 |
| **CSRF (Cross-Site Request Forgery)** | 인증된 사용자의 의도와 무관한 요청 강제 | **Anti-CSRF Token (Synchronizer Token)** + `SameSite=Strict/Lax` 쿠키 |
| **SSRF (Server-Side Request Forgery)** | 서버가 공격자 지정 내부 URL(예: `169.254.169.254`)로 요청 | 아웃바운드 URL 화이트리스트, 클라우드 **IMDSv2** 강제 |

> **🎯 실전/시험 함정**: 공격자가 이미 시스템에 침투해 **권한 상승(Privilege Escalation)** 을 시도하거나 **측면 이동(Lateral Movement)** 을 수행할 때, 가장 효과적인 구조적 방어는 **최소 권한(Least Privilege)** 과 **마이크로 세그멘테이션(Micro-segmentation)** 입니다.


---

## 5. 실전 Security+ (SY0-701) 위협 인텔리전스 · 취약점 관리 · Zero Trust 심화

### 5.1 CVSS v3.1/v4.0 점수 등급 & 취약점 우선순위화
| CVSS 점수 | 심각도 | 실무 패치 SLA 권장 |
| :---: | :---: | :--- |
| **9.0 ~ 10.0** | **Critical** | **24~72시간 이내 긴급 패치** (특히 **CISA KEV** 등재 실제 악용 취약점!) |
| **7.0 ~ 8.9** | **High** | 7~14일 이내 패치 |
| **4.0 ~ 6.9** | **Medium** | 30일 이내 (정기 패치 윈도우) |
| **0.1 ~ 3.9** | **Low** | 90일 이내 / 위험 수용 검토 |

### 5.2 Zero Trust Architecture (NIST SP 800-207) 2대 평면
- **Control Plane (제어 평면)**: **Policy Engine (PE)** + **Policy Administrator (PA)** — 사용자 ID, 디바이스 상태(EDR/패치), 위치, 리스크 점수를 매 요청마다 평가해 접근 허용/거부 결정.
- **Data Plane (데이터 평면)**: **Policy Enforcement Point (PEP)** — Control Plane의 지시에 따라 실제 리소스(앱/DB)로 가는 연결을 열거나 닫음.

---

## 6. 암호학 실전 심화: 대칭/비대칭/AEAD/PQC 및 키 수명주기

### 6.1 암호화 운영 모드(Block Cipher Modes)와 IV/Nonce 규칙

동일한 AES-256 알고리즘이라도 어떤 **운영 모드(Mode of Operation)** 를 선택하느냐에 따라 기밀성과 무결성이 완전히 달라집니다.

| 운영 모드 | 동작 구조 | 기밀성 | 무결성(인증) | 병렬 처리 | 실무/시험 핵심 포인트 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **ECB (Electronic Codebook)** | 각 평문 블록을 독립적으로 암호화 | **취약** | 불가 | 가능 | **동일 평문 블록 → 동일 암호문 블록** 생성(패턴 노출, 이미지 윤곽 그대로 드러남 → **절대 사용 금지**) |
| **CBC (Cipher Block Chaining)** | 이전 암호문 블록과 XOR 후 암호화 (첫 블록은 IV 사용) | 보통 | 불가 (HMAC 별도 필요) | 암호화 불가(복호화만 가능) | 패딩 오라클(Padding Oracle) 공격 및 BEAST/Lucky13 위험, 무작위 예측 불가 **IV(Initialization Vector)** 필수 |
| **CTR (Counter)** | `Nonce + Counter` 를 암호화한 키스트림과 평문을 XOR | 양호 | 불가 (HMAC 별도 필요) | 암·복호화 모두 가능 | 블록 암호를 스트림 암호처럼 동작시킴. **동일 Key로 Nonce 재사용 시 평문 XOR 키스트림 즉시 해독!** |
| **GCM (Galois/Counter Mode)** | CTR 암호화 + GHASH 인증 태그(Tag) 생성 (**AEAD**) | **최상** | **내장 (AEAD)** | **모두 가능 (고속)** | TLS 1.3 및 클라우드 표준. 기밀성과 변조 탐지(무결성)를 단일 패스로 제공(**Nonce 절대 재사용 금지**) |

### 6.2 양자내성암호(PQC, Post-Quantum Cryptography) & Crypto-Agility (`SY0-801` 핵심)

양자 컴퓨터의 **Shor 알고리즘**은 소인수분해(RSA)와 이산대수(ECC/ECDH/ECDSA) 기반 비대칭키 암호를 다항 시간 내에 해독할 수 있으며, **Grover 알고리즘**은 대칭키 및 해시의 유효 안전 강도를 절반으로 낮춥니다(따라서 AES-128 대신 **AES-256**, SHA-256 대신 **SHA-384/SHA-512** 권장).

1. **Harvest Now, Decrypt Later (선 수집 후 복호화) 위협**: 공격자가 현재 암호화된 금융·국방·의료 트래픽을 대량 저장해 두었다가, 수년 후 실용 양자 컴퓨터가 등장했을 때 일괄 복호화하는 위협 모델입니다.
2. **NIST PQC 표준 3대 알고리즘 (FIPS 203 / 204 / 205)**:
   - **ML-KEM (구 CRYSTALS-Kyber, FIPS 203)**: 격자(Lattice) 기반 **키 캡슐화(KEM)** — 기존 ECDHE 대체 또는 하이브리드 키 교환(`X25519+MLKEM768`).
   - **ML-DSA (구 CRYSTALS-Dilithium, FIPS 204)**: 격자 기반 **전자서명** — 코드 서명, X.509 인증서 서명.
   - **SLH-DSA (구 SPHINCS+, FIPS 205)**: 무상태 해시 기반 전자서명(격자 수학이 깨질 경우를 대비한 보수적 백업 표준).
3. **Crypto-Agility (암호화 민첩성)**: 하드코딩된 알고리즘(`RSA-2048` 고정)을 제거하고 설정/정책만으로 TLS, JWT, KMS 키 유형을 무중단 교체할 수 있는 아키텍처 역량입니다.

### 6.3 OpenSSL 기반 인증서 체인 · 암호 스위트 · 파일 해시 실전 검증 Lab

```bash
# 1. X.509 인증서 전체 체인(Leaf -> Intermediate -> Root) 및 OCSP Stapling 응답 검증
openssl s_client -connect auth.corp.internal:443 -servername auth.corp.internal \
  -status -showcerts </dev/null 2>/dev/null | grep -E "OCSP Response Status|Cert Status|Verify return code"

# 2. 특정 호스트가 취약한 구형 프로토콜(TLS 1.0/1.1)을 허용하는지 점검
openssl s_client -connect legacy.corp.internal:443 -tls1_1 </dev/null 2>&1 | grep -E "Protocol|alert|handshake failure"

# 3. 개인키와 인증서 공개키의 모듈러스(또는 공개키 지문) 일치 여부 확인 (키 불일치 장애 트러블슈팅)
openssl x509 -in server.crt -pubkey -noout | openssl sha256
openssl pkey -in server.key -pubout | openssl sha256

# 4. 공급망 보안: 다운로드한 바이너리의 SHA-256 무결성 및 GPG 분리 서명 검증
sha256sum -c terraform_1.9.8_SHA256SUMS --ignore-missing
gpg --verify terraform_1.9.8_SHA256SUMS.sig terraform_1.9.8_SHA256SUMS
```

---

## 7. 위협 모델링, 공격 프레임워크 및 AI/LLM 보안 (`SY0-801` 연계)

### 7.1 위협 행위자(Threat Actors) & 속성 판별 매트릭스

| 위협 행위자 | 주요 동기 | 자금력 / 정교함 | 내부/외부 | 대표 전술(TTP) 및 시험 키워드 |
| :--- | :--- | :---: | :---: | :--- |
| **Nation-State (APT)** | 첩보, 핵심 기반시설 파괴, 지정학적 우위 | 최상 (무제한/제로데이) | 외부 | 장기 잠복, Supply Chain, Zero-Day, Living off the Land |
| **Organized Crime** | 금전적 이득 (랜섬웨어, BEC, 카드 정보) | 높음 | 외부 | Ransomware-as-a-Service (RaaS), 이중/삼중 갈취, BEC |
| **Hacktivist** | 정치적·사회적 메시지 전파, 항의 | 중간 | 외부 | DDoS, 웹사이트 변조(Defacement), 내부 문서 폭로(Doxing) |
| **Insider Threat** | 금전, 불만·보복, 또는 **단순 부주의/실수** | 다양 (이미 권한 보유!) | **내부** | 권한 오남용, 대량 다운로드, Shadow IT, 피싱 클릭(비의도적) |
| **Shadow IT / Unskilled** | 업무 편의 추구 / 과시, 호기심 | 낮음 | 내부/외부 | 미승인 SaaS/AI 업로드, 공개 GitHub/Script Kiddie 툴 실행 |

### 7.2 MITRE ATT&CK vs Cyber Kill Chain vs Diamond Model

1. **Lockheed Martin Cyber Kill Chain (7단계)**: Reconnaissance(정찰) → Weaponization(무기화) → Delivery(전달) → Exploitation(익스플로잇) → Installation(설치) → Command & Control(C2) → Actions on Objectives(목표 달성).
   - *한계 및 시험 포인트*: 초기 침투 이후 내부 **측면 이동(Lateral Movement)** 을 세밀하게 설명하는 데 한계가 있으며, 이를 보완하는 것이 **MITRE ATT&CK** 입니다.
2. **MITRE ATT&CK Framework**: 공격자의 실제 행동을 **전술(Tactics — "무엇을 달성하려 하는가")** 과 **기법(Techniques — "어떻게 달성하는가", 예: `T1059` Command and Scripting Interpreter)** 매트릭스로 분류해 SIEM/EDR 탐지 룰 매핑에 사용합니다.
3. **Diamond Model of Intrusion Analysis**: 4대 꼭짓점인 **Adversary(공격자) — Infrastructure(C2/IP) — Capability(악성코드/익스플로잇) — Victim(피해자)** 의 상관관계로 침해 사고를 피벗(Pivot) 분석합니다.

### 7.3 AI / LLM 보안 위협 및 OWASP Top 10 for LLM Applications

| 공격 / 위협 유형 | 동작 메커니즘 | 핵심 방어 통제 |
| :--- | :--- | :--- |
| **Direct Prompt Injection** | 사용자가 시스템 프롬프트 지시를 무시하도록 입력 조작(`"Ignore previous instructions..."`) | 입력/출력 가드레일 모델, 시스템 지시와 사용자 입력 영역 구조적 분리 |
| **Indirect Prompt Injection** | 웹페이지·PDF·이메일에 숨겨진 악성 지시를 RAG/에이전트가 읽고 자동 실행(데이터 유출) | 외부 비신뢰 컨텍스트 격리, 도구 호출(Tool Call) 시 **Human-in-the-Loop 승인** 및 최소 권한 |
| **Training Data Poisoning** | 학습/파인튜닝 데이터셋에 오염 샘플이나 백도어 트리거 주입 | 데이터 출처 검증(Data Provenance), 이상 샘플 탐지, RLHF/정기 레드티밍 |
| **Sensitive Info Disclosure (Shadow AI)** | 직원이 기업 소스코드·PII를 퍼블릭 생성형 AI에 입력하여 학습 데이터로 유출 | CASB/SWG 기반 퍼블릭 AI 차단 또는 엔터프라이즈 Zero-Data-Retention 계약 모델 제공, DLP |
| **Model Inversion / Extraction** | 반복 API 질의를 통해 학습 데이터 복원 또는 모델 가중치 복제 | API Rate Limiting, 출력 확률(Logits) 제한, 이상 쿼리 패턴 탐지 |

---

## 8. 인증·연합 신원 및 취약점 완화 엔지니어링

### 8.1 인증 프로토콜 심층 비교: Kerberos vs RADIUS vs TACACS+ vs LDAP/LDAPS

| 프로토콜 | 기본 포트 | 전송 계층 | 암호화 범위 | 주요 용도 및 시험 판별 기준 |
| :--- | :---: | :---: | :--- | :--- |
| **Kerberos v5** | **88** | UDP / TCP | 티켓 기반 (대칭키 암호화) | Active Directory 도메인 SSO 인증. **NTP 시간 동기화(최대 5분 오차)** 필수! (KDC = AS + TGS) |
| **RADIUS** | **1812** (인증) / **1813** (과금) | **UDP** | **패스워드(Password)만 암호화** (나머지 헤더 평문) | 무선랜(WPA2/3-Enterprise), VPN 사용자 인증. 인증(AuthN)과 인가(AuthZ)가 결합됨 |
| **TACACS+** | **49** | **TCP** | **패킷 페이로드 전체 암호화** | 네트워크 장비(라우터/스위치) 관리자 CLI 명령어 단위 제어. **AAA(AuthN, AuthZ, Accounting) 완전 분리** |
| **LDAP / LDAPS** | 389 / **636** | TCP | LDAP는 평문 / **LDAPS는 TLS 암호화** | 디렉터리 서비스 조회·인증. `389 + StartTLS` 또는 `636(LDAPS)` 사용 필수 |

> **🎯 실전/시험 함정**: 네트워크 스위치·방화벽 관리자 계정을 중앙 관리하면서 **"특정 운영자가 `show` 명령어는 실행할 수 있고 `conf t` 명령어는 실행 못 하게 명령어 단위로 인가(Authorization)하고 싶다"** 는 시나리오는 무조건 **TACACS+** 가 정답입니다. RADIUS는 UDP 기반이며 패스워드만 암호화하고 명령어별 세밀한 인가 분리가 어렵습니다.

### 8.2 웹·애플리케이션 취약점 공격과 근본 방어 코드 패턴

1. **Path Traversal (Directory Traversal)**: `GET /download?file=../../../../etc/passwd` 처럼 상위 디렉터리 이동 문자열을 악용.
   - *방어*: `os.path.realpath()` 정규화 후 허용된 기준 디렉터리(Base Directory) 접두사 검증 + 파일 ID 매핑(UUID).
2. **Insecure Deserialization**: 신뢰할 수 없는 직렬화 객체(Java `ObjectInputStream`, Python `pickle`)를 역직렬화할 때 가젯 체인(Gadget Chain)을 통해 **원격 코드 실행(RCE)** 발생.
   - *방어*: JSON 등 순수 데이터 포맷 사용, 역직렬화 전 HMAC 디지털 서명 검증.
3. **Race Condition (TOCTOU — Time-of-Check to Time-of-Use)**: 잔액 확인(Check)과 출금(Use) 사이의 찰나에 병렬 요청을 보내 중복 출금 성공.
   - *방어*: DB 트랜잭션 락(`SELECT ... FOR UPDATE`), 원자적 연산(Atomic CAS), 분산 락 / 멱등성 키(Idempotency Key).
4. **XML External Entity (XXE)**: XML 파서가 외부 엔터티(`<!ENTITY xxe SYSTEM "file:///etc/passwd">`)를 해석해 로컬 파일 유출 또는 SSRF 유발.
   - *방어*: XML 파서에서 DTD(Document Type Definition) 및 외부 엔터티 처리 비활성화.

### 8.3 Domain 1 & 2 고난도 의사결정 트러블슈팅 플레이북

| 발생 증상 / 시나리오 | 원인 진단 | 최우선 정답 조치 | 피해야 할 오답 함정 |
| :--- | :--- | :--- | :--- |
| 임원 명의의 긴급 송금 요청 이메일 수신 (도메인은 `corp-pay.com` 등 1글자 다름) | Lookalike Domain 기반 **BEC / Spear Phishing** | **대역 외(Out-of-Band) 유선 확인** + DMARC(`p=reject`) 및 외부 발신자 경고 배너 강화 | 이메일 회신(Reply)으로 본인 여부 확인 (공격자에게 회신됨!) |
| 벤더 지원 종료(EOL)된 구형 산업용 장비에서 Critical 원격 코드 실행 취약점 발견, 패치 불가 | 레거시 시스템 패치 불가 상태 | **Compensating Control**: 전용 격리 VLAN 배치 + 앞단 IPS/ACL로 허용 IP·포트 극소화 | 취약점 스캐너에서 해당 호스트 제외(위험 은폐) 또는 무조건 즉시 전원 차단 |
| 사용자가 `https://portal.corp.com` 접속 시 인증서 경고가 뜨지 않았으나, 실제로는 며칠 전 키 유출로 폐지된 인증서 사용 중 | 클라이언트가 CRL 갱신 지연 또는 Soft-Fail OCSP로 폐지 확인 실패 | 웹 서버에 **OCSP Stapling + Must-Staple 확장** 적용 및 CRL/OCSP 응답기 가용성 복구 | 인증서 유효기간만 90일로 연장 |
| 웹 애플리케이션 취약점 점검 중 URL 파라미터에 `http://169.254.169.254/latest/meta-data/` 입력 시 IAM Role 키가 노출됨 | **SSRF** 를 통한 클라우드 메타데이터 탈취 | EC2/VM에 **IMDSv2 (세션 토큰 필수 + Hop Limit=1)** 강제 및 아웃바운드 URL 화이트리스트 적용 | WAF에서 `169.254` 문자열만 단순 블랙리스트 차단 (10진수/16진수 IP 우회 가능) |

---

## 9. 실전 시험 함정 & 최종 체크리스트 (Domain 1 & 2)

1. **Change Management(변경 관리) 순서**: 변경 요청(RFC) → 영향 분석 & 보안 검토 → 변경 자문 위원회(**CAB**) 승인 → 샌드박스 테스트 → **백아웃 계획(Backout/Rollback Plan)** 수립 → 유지보수 창(Maintenance Window) 내 배포 → 사후 검증 및 문서화. ("긴급 패치라도 최소한의 문서화와 사후 CAB 보고는 필수!")
2. **Data States (데이터 3대 상태별 암호화)**:
   - **Data at Rest (저장 데이터)**: FDE(BitLocker/FileVault), TDE(DB 암호화), KMS/SSE-KMS.
   - **Data in Transit (전송 데이터)**: TLS 1.3, IPsec ESP, SSH, SFTP.
   - **Data in Use (사용/처리 중 데이터)**: 메모리 내 평문 노출 방지 → **Confidential Computing (TEE: Intel SGX / AMD SEV / AWS Nitro Enclaves)** 또는 동형 암호(Homomorphic Encryption).
3. **Authentication Factors (인증 요소 구분)**:
   - **Something you know**: 비밀번호, PIN, 보안 질문.
   - **Something you have**: 하드웨어 토큰(YubiKey/FIDO2), 스마트카드, OTP 앱.
   - **Something you are**: 지문, 홍채, 안면 인식(생체인증 — **CER(Crossover Error Rate)** 이 낮을수록 정확도 우수!).
   - *함정*: 비밀번호 + PIN 조합은 2가지처럼 보이지만 둘 다 "아는 것(Knowledge)"이므로 **Single-Factor(단일 요소)** 입니다! **MFA** 가 되려면 서로 다른 범주에서 최소 2개 이상 조합해야 합니다.
4. **Passwordless & FIDO2 / WebAuthn**: 공개키 암호화 기반으로 사이트 도메인(Origin)에 바인딩되므로 **실시간 피싱 프록시(AiTM, Adversary-in-the-Middle) 공격까지 원천 차단(Phishing-Resistant MFA)** 합니다(SMS OTP나 Push MFA는 AiTM 및 MFA Fatigue 공격에 취약!).

---

## 10. 암호 키 수명주기, 하드웨어 신뢰 뿌리(TPM/HSM) 및 코드 서명 심화

### 10.1 암호 키 관리 수명주기 (NIST SP 800-57)

1. **Generation (생성)**: CSPRNG(암호학적으로 안전한 의사난수 생성기) 또는 HSM 내부에서 키 생성(외부 노출 금지).
2. **Distribution & Storage (배포/저장)**: 키 암호화 키(**KEK**, Key Encryption Key)로 데이터 암호화 키(**DEK**, Data Encryption Key)를 감싸는 **Envelope Encryption(봉투 암호화)** 사용.
3. **Rotation (교체/순환)**: 정기 주기(예: 연 1회) 또는 침해 의심 시 새 키 버전 생성. 과거 데이터 복호화를 위해 이전 키 버전은 폐기하지 않고 보존(단, 신규 암호화에는 최신 키만 사용).
4. **Revocation & Destruction (폐기/파기)**: 키 유출 시 인증서 폐지(CRL/OCSP) 및 **Cryptographic Erasure**(키 완전 삭제로 데이터 영구 복구 불가화).

### 10.2 하드웨어 신뢰 기반: TPM 2.0 vs HSM vs Secure Enclave

- **Measured Boot & Remote Attestation**: PC/서버 부팅 시 UEFI → 부트로더 → OS 커널 각 단계의 해시를 **TPM PCR(Platform Configuration Register)** 에 순서대로 확장(Extend) 기록합니다. 부트킷(Bootkit)으로 부트로더가 1바이트라도 변조되면 PCR 값이 달라져 BitLocker 키 해제나 Zero Trust 정책 엔진의 장치 인증(Device Attestation)이 자동 거부됩니다.
- **Secure Boot**: 마더보드 펌웨어(UEFI)에 등록된 제조사/OS 공개키로 서명된 부트로더·커널만 실행을 허용합니다(서명 없는 악성 드라이버 차단).
- **Code Signing & Timestamping**: 소프트웨어 배포 시 개발자 개인키로 바이너리에 서명할 때 **TSA(Time Stamping Authority)** 타임스탬프를 함께 찍어야, 인증서 유효기간이 만료된 뒤에도 "서명 당시 유효했던 인증서로 서명됨"을 입증할 수 있습니다.


---

## 11. 연합 신원 및 패스워드리스 인증 프로토콜 심층 해부

### 11.1 FIDO2 / WebAuthn & CTAP2 패스키(Passkey) 인증 플로우

전통적인 비밀번호·SMS OTP·Push MFA는 공격자가 정상 로그인 페이지를 실시간으로 중계하는 **AiTM(Adversary-in-the-Middle) 피싱 프록시**(예: Evilginx)에 속수무책으로 뚫립니다. 이를 근본적으로 해결하는 표준이 **FIDO2(WebAuthn + CTAP2)** 입니다.

1. **구성 요소 분리**:
   - **WebAuthn (W3C API)**: 브라우저(User Agent)와 Relying Party(RP, 웹사이트 서버) 간 통신을 담당하는 자바스크립트 API입니다.
   - **CTAP2 (Client to Authenticator Protocol v2)**: 브라우저와 외부 하드웨어 보안 키(YubiKey) 또는 플랫폼 인증기(Touch ID / Windows Hello TPM) 간 USB/NFC/BLE 통신 규약입니다.
2. **등록(Registration) 및 서명(Assertion) 단계**:
   - **1단계 (Challenge & RP ID 전달)**: 사용자가 로그인을 요청하면 RP 서버가 1회용 난수(**Challenge**)와 자신의 도메인(**RP ID**, 예: `login.corp.com`)을 브라우저에 전달합니다.
   - **2단계 (Origin 바인딩 검증)**: 브라우저가 실제 주소창의 **Origin**(`https://login.corp.com`)을 `clientDataJSON`에 담아 인증기에 넘깁니다. 만약 사용자가 피싱 사이트(`https://l0gin-corp.com`)에 접속했다면 Origin이 불일치하므로 인증기가 서명을 즉시 거부합니다.
   - **3단계 (로컬 사용자 검증 & 서명)**: 인증기 내부의 **개인키(Private Key)** 는 절대 외부로 유출되지 않으며, 로컬 생체인증/PIN(User Verification, UV) 확인 후 `authenticatorData + SHA256(clientDataJSON)`에 서명해 RP로 반환합니다.
3. **Resident Key (Discoverable Credential) vs Non-Resident Key**:
   - **Non-Resident Key**: 서버가 Credential ID를 저장하고 인증기에 넘겨주어야 로그인 가능(사용자명 입력 필수).
   - **Resident Key (Passkey 핵심)**: 인증기 내부 보안 메모리에 사용자 식별자와 개인키 참조를 직접 저장해 **사용자명 입력 없이도(Username-less)** 원클릭 로그인이 가능하며, 클라우드 키체인(iCloud/Google Password Manager)으로 기기 간 동기화할 수 있습니다. (단, 군·금융 등 고보안 환경에서는 기기 귀속형 **Device-Bound Passkey / 하드웨어 키**를 정책으로 강제합니다.)

### 11.2 SAML 2.0 vs OAuth 2.1 (PKCE) & OIDC 토큰 교환 · 공격 벡터

| 비교 항목 | SAML 2.0 | OAuth 2.1 (PKCE 필수) | OpenID Connect (OIDC) |
| :--- | :--- | :--- | :--- |
| **핵심 목적** | **인증(AuthN) + 속성 전달** (기업용 웹 SSO) | **인가(AuthZ)** (API 접근 권한 위임) | **인증(AuthN)** (OAuth 2.1 위 신원 계층) |
| **메시지 / 토큰 포맷** | **XML** (SAML Assertion) | Opaque Token 또는 **JWT** (Access Token) | **JWT** (`id_token` 필수 + `access_token`) |
| **전송 방식** | HTTP POST / Redirect Binding (브라우저 경유) | Back-channel HTTPS (`POST /token`) | Back-channel HTTPS (`POST /token`) |
| **대표 취약점** | **XML Signature Wrapping (XSW)**, XXE, Replay | Implicit Flow 토큰 노출, Authorization Code 탈취 | **JWT `alg: none`**, **RS256→HS256 혼동**, `kid` 인젝션 |

1. **SAML 2.0 SP-Initiated vs IdP-Initiated SSO**:
   - **SP-Initiated**: 사용자가 서비스(SP, 예: Jira)에 먼저 접속 → SP가 `AuthnRequest`와 함께 IdP(Okta/Entra ID)로 리다이렉트 → IdP 인증 후 서명된 `SAMLResponse`를 SP의 **ACS(Assertion Consumer Service)** URL로 POST. (일반적으로 **SP-Initiated**가 CSRF 방어에 유리함)
   - **XSW (XML Signature Wrapping) 공격**: 서명 검증 로직과 비즈니스 로직이 XML DOM 트리의 서로 다른 노드를 파싱하는 불일치를 노려, 유효한 서명 블록을 유지한 채 위조된 `<Assertion>`(예: `admin@corp.com`)을 삽입하는 공격 → 스키마 엄격 검증 및 서명 대상 노드 ID 강제 매칭으로 방어.
2. **OAuth 2.1 & PKCE (Proof Key for Code Exchange)**:
   - OAuth 2.1은 보안에 취약한 **Implicit Flow(`response_type=token`)** 와 **ROPC(비밀번호 직접 전달)** 를 공식 폐기하고, 모든 클라이언트(SPA·모바일·웹 서버 포함)에 **Authorization Code + PKCE** 를 강제합니다.
   - **PKCE 동작 원리**: 클라이언트가 임의 문자열 `code_verifier`를 생성해 SHA-256 해시인 `code_challenge`만 인가 요청 시 먼저 보냅니다. 이후 인가 코드(`code`)를 토큰으로 교환할 때 원본 `code_verifier`를 제출해 서버가 해시 일치 여부를 검증하므로, 중간에 인가 코드를 가로챈 공격자가 토큰을 발급받지 못합니다.
3. **JWT 3대 실전 공격과 방어**:
   - **`alg: none` 공격**: 헤더의 서명 알고리즘을 `"alg": "none"`으로 변조하고 서명부를 비워 전송 → 서버 검증 라이브러리에서 허용 알고리즘 화이트리스트(`algorithms=["RS256"]`) 명시 필수.
   - **Key Confusion (RS256 → HS256)**: 서버가 비대칭키(RS256) 검증에 쓰던 **공개키**를 대칭키(HS256)의 HMAC 비밀키로 오인하게 만들어 공격자가 공개키로 위조 JWT에 서명 → 키 타입별 알고리즘 엄격 바인딩.
   - **Refresh Token 탈취 방어**: 짧은 수명의 Access Token(5~15분)과 함께 **Refresh Token Rotation(RTR)** 을 적용해 1회 사용 즉시 폐기하고, 이미 사용된 Refresh Token 재사용(Reuse) 탐지 시 해당 토큰 패밀리 전체를 즉시 무효화합니다.

---

## 12. 공급망 무결성, 하드웨어 신뢰 뿌리 & 사이드 채널 심화

### 12.1 소프트웨어 공급망 무결성: SLSA · Sigstore/Cosign · SBOM/VEX

현대 공격자들은 프로덕션 방화벽을 뚫는 대신 개발자 노트북, CI/CD 러너, 오픈소스 패키지 레지스트리를 노립니다.

- **SLSA (Supply-chain Levels for Software Artifacts)**: 빌드 파이프라인의 변조 방지 성숙도 표준입니다.
  - **SLSA Level 1**: 자동화된 빌드 프로세스 및 **Provenance(빌드 출처 메타데이터)** 생성.
  - **SLSA Level 2**: 버전 관리된 소스 + 호스팅된 빌드 서비스가 서명한 Provenance 제공(로컬 개발자 PC 빌드 배제).
  - **SLSA Level 3**: **격리되고 일회성(Ephemeral)인 강화 빌드 환경**에서 빌드해, 동일 파이프라인 내 다른 작업이나 사용자가 서명 키·아티팩트를 변조할 수 없음.
- **Sigstore & Cosign Keyless Signing**:
  - 기존 GPG/코드 서명 키는 장기 개인키 유출 및 관리 부담이 컸습니다. **Cosign**은 GitHub Actions/GitLab CI의 **OIDC 워크로드 ID**를 인증해 **Fulcio(단기 루트 CA)** 로부터 수명이 몇 분에 불과한 단기 인증서를 발급받아 컨테이너 이미지에 서명하고, 서명 기록을 위변조 불가 공개 원장인 **Rekor(Transparency Log)** 에 영구 기록합니다.
- **SBOM (SPDX / CycloneDX) + VEX**:
  - **SBOM**은 소프트웨어에 포함된 모든 오픈소스 라이브러리 목록(예: `log4j-core 2.14.1`)을 명시하며, **VEX (Vulnerability Exploitability eXchange)** 는 해당 CVE가 우리 제품 코드 경로에서 실제로 호출되지 않아 **"영향 없음(Not Affected)"** 임을 기계 판독 형식으로 증명해 불필요한 오탐 패치 소모를 줄입니다.

### 12.2 Secure Boot vs Measured Boot (TPM PCR) & 사이드 채널 공격

| 구분 | Secure Boot (예방 통제) | Measured Boot (탐지·증명 통제) |
| :--- | :--- | :--- |
| **동작 방식** | UEFI 펌웨어에 등록된 서명 키(`PK`/`KEK`/`db`)로 각 부팅 단계 바이너리의 **디지털 서명 검증** | 서명 여부와 무관하게 각 단계의 SHA-256 해시를 **TPM PCR 레지스터에 순차 Extend** 기록 |
| **변조 시 결과** | 서명 불일치 드라이버·부트로더 **실행 자체를 차단** | 부팅은 진행되나 **PCR 값이 달라져** BitLocker 키 봉인 해제(Unseal) 및 **Remote Attestation 실패** |
| **주요 PCR 용도** | — | **PCR 0**(UEFI 펌웨어), **PCR 2**(옵션 ROM), **PCR 4**(부트로더/MBR), **PCR 7**(Secure Boot 정책 상태) |

- **사이드 채널 및 마이크로아키텍처 공격 (Side-Channel Attacks)**:
  - **Timing / Cache Attack (Spectre & Meltdown)**: CPU의 **투기적 실행(Speculative Execution)** 과 분기 예측(Branch Prediction) 과정에서 CPU 캐시 적중 시간 차이(Cache Hit vs Miss)를 측정해 커널 메모리나 타 프로세스의 비밀 키를 추론합니다. → 커널 페이지 테이블 격리(**KPTI**), 마이크로코드 패치, **Constant-Time 암호화 구현**으로 방어.
  - **Rowhammer**: 인접한 DRAM 메모리 셀(Row)에 초고속으로 반복 접근해 전자기 간섭으로 옆 셀의 비트를 `0`에서 `1`로 뒤집어(Bit Flip) 권한 상승이나 암호 키 변조 유발 → ECC 메모리, TRR(Target Row Refresh) 적용.
  - **Power / EM Analysis (SPA / DPA)**: 스마트카드·HSM·IoT 칩이 암호 연산을 수행할 때 소비 전력이나 전자기파 파형을 오실로스코프로 통계 분석(**Differential Power Analysis**)해 AES/RSA 키 비트를 추출 → 전력 노이즈 삽입, 마스킹(Masking), 차폐.

### 12.3 하드웨어 신뢰 검증 · Cosign · SSH 서명 확인 실전 Lab

```bash
# 1. Linux TPM 2.0 PCR 레지스터(SHA-256 뱅크) 현재 측정값 판독 (Measured Boot 검증)
tpm2_pcrread sha256:0,2,4,7

# 2. Sigstore Cosign으로 컨테이너 이미지의 Keyless 서명 및 OIDC 발행자(Issuer) 검증
cosign verify \
  --certificate-identity="https://github.com/corp-sec/payments-api/.github/workflows/release.yml@refs/tags/v2.4.1" \
  --certificate-oidc-issuer="https://token.actions.githubusercontent.com" \
  ghcr.io/corp-sec/payments-api@sha256:9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08

# 3. Git 커밋/릴리스 아티팩트의 SSH 공개키 서명 검증 (Allowed Signers 파일 기반)
ssh-keygen -Y verify -f ~/.ssh/allowed_signers -I "release-bot@corp.com" -n "file" -s release.tar.gz.sig < release.tar.gz
```

---

## 13. 고급 위협 모델링(STRIDE · PASTA · Attack Trees) 및 메모리 안전성

### 13.1 설계 단계 위협 모델링 3대 프레임워크

| 프레임워크 | 중심 관점 | 핵심 구조 및 단계 | 시험 / 실무 활용 시나리오 |
| :--- | :--- | :--- | :--- |
| **STRIDE** | **개발자·아키텍처 중심** (컴포넌트별 위협 분류) | **S**poofing(위장) · **T**ampering(변조) · **R**epudiation(부인) · **I**nformation Disclosure(정보 노출) · **D**enial of Service(서비스 거부) · **E**levation of Privilege(권한 상승) | DFD(데이터 흐름도)의 각 노드와 경계(Trust Boundary)마다 6가지 위협을 매핑해 설계 결함 조기 제거 |
| **PASTA** | **비즈니스 리스크 중심** (7단계 공격 시뮬레이션) | ① 비즈니스 목표 정의 → ② 기술 범위 → ③ 앱 분해 → ④ 위협 분석 → ⑤ 취약점 분석 → ⑥ 공격 모델링 → ⑦ 리스크 및 영향 분석 | 경영진의 비즈니스 리스크(손실액·규제 위반)와 기술적 공격 시나리오를 직접 연결할 때 사용 |
| **Attack Trees** | **공격자 목표 중심** (논리 트리 분해) | 최상위 Root(목표: "DB 탈취") 아래 **AND 노드**(모든 조건 필요)와 **OR 노드**(하나만 성공해도 달성)로 공격 경로 및 비용 계산 | 최소 비용·최단 경로 공격 벡터를 식별하고 가장 효율적인 차단 지점(Cut Set) 선정 |

- **STRIDE 1:1 보안 속성 및 방어 매핑**:
  - **Spoofing** ↔ Authentication(mTLS, FIDO2) | **Tampering** ↔ Integrity(HMAC, 디지털 서명) | **Repudiation** ↔ Non-Repudiation(불변 감사 로그 + 전자서명) | **Info Disclosure** ↔ Confidentiality(TLS 1.3, AES-GCM) | **DoS** ↔ Availability(Rate Limiting, Anycast) | **Elevation of Privilege** ↔ Authorization(최소 권한, RBAC/ABAC).

### 13.2 메모리 안전성 취약점과 OS/컴파일러 완화 기법

C/C++ 기반 네이티브 바이너리에서 발생하는 메모리 오염(Memory Corruption)은 원격 코드 실행(RCE)의 주요 원인입니다.

1. **Buffer Overflow (Stack / Heap)**: 할당된 버퍼 크기를 넘어 인접 메모리의 복귀 주소(Return Address)나 함수 포인터를 덮어써 공격자 셸코드를 실행합니다.
2. **Use-After-Free (UAF)**: `free()`로 해제된 힙 메모리 포인터(Dangling Pointer)를 초기화하지 않고 재참조할 때, 공격자가 같은 위치에 악성 객체를 재할당해 코드 실행을 탈취합니다.
3. **OS 및 컴파일러 4대 완화 기법**:
   - **DEP / NX (Data Execution Prevention / No-Execute)**: 스택과 힙 데이터 영역에 실행 권한(`X`)을 제거해 공격자가 주입한 셸코드 실행을 CPU 레벨에서 차단합니다.
   - **ASLR (Address Space Layout Randomization)**: 프로세스 실행 시마다 스택, 힙, 공유 라이브러리(`libc`)의 메모리 주소를 무작위화해 공격자의 하드코딩된 점프 주소를 무력화합니다(주의: 메모리 정보 노출 취약점이나 ROP 가젯으로 우회 가능하므로 **PIE(Position Independent Executable)** 와 함께 사용 필수).
   - **Stack Canary**: 스택의 지역 변수와 복귀 주소 사이에 무작위 값(Canary)을 배치하고 함수 반환 직전에 변조 여부를 확인해 스택 버퍼 오버플로우를 즉시 탐지·종료합니다.
   - **CFI (Control Flow Integrity) & Memory-Safe Languages**: 간접 분기/호출 대상이 사전에 컴파일러가 계산한 정상 제어 흐름 그래프 내에 있는지 검증하며, 근본적으로는 **Rust, Go, Java** 등 메모리 안전 언어를 채택합니다.

---

## 14. Domain 1 & 2 고난도 시나리오 판별 및 `SY0-701/801` 시험 함정 집중 해부

| 고난도 시험 시나리오 | 핵심 단서 키워드 | 최우선 정답 | 흔한 오답 함정 및 배제 이유 |
| :--- | :--- | :--- | :--- |
| 모바일 앱이 사용자의 Google 드라이브 사진만 읽도록 권한 위임을 요청함 | 권한 위임(Authorization), API 스코프 제한 | **OAuth 2.1 (+ PKCE)** | SAML 2.0(기업 웹 SSO), OIDC(단순 로그인 신원 확인용 — API 스코프 위임은 OAuth 역할) |
| 공격자가 유효한 서명이 포함된 SAML 응답 XML을 가로채 서명되지 않은 위치에 관리자 속성을 복제 삽입함 | XML 구조 조작, 서명 검증 우회 | **XML Signature Wrapping (XSW)** | Cross-Site Scripting, Kerberoasting |
| 조직이 양자 컴퓨터 상용화 이후에 복호화될 것을 노려 지금 암호화 트래픽을 대량 저장하는 공격에 대비하려 함 | "Harvest Now, Decrypt Later", 장기 기밀성 | **Hybrid PQC (`X25519 + ML-KEM`)** 도입 | AES-128 유지 또는 단순 RSA-4096 전환(RSA는 키를 늘려도 Shor 알고리즘에 결국 해독됨) |
| CI/CD 파이프라인에서 생성된 컨테이너 이미지가 변조되지 않았고 승인된 GitHub 워크플로우에서 빌드되었음을 검증하려 함 | 빌드 출처 증명, 투명성 원장, 단기 인증서 | **SLSA Provenance + Sigstore/Cosign** | 단순 MD5 해시 비교 또는 자체 서명(Self-signed) 인증서 |
| C++ 서비스에서 힙 메모리가 해제된 직후 재할당된 악성 객체 포인터가 호출되어 크래시 및 RCE 발생 | Dangling Pointer, 해제 후 참조 | **Use-After-Free (UAF)** (완화: 메모리 안전 언어/포인터 초기화) | Integer Overflow, Path Traversal |
| 사내 LLM 챗봇이 외부 고객 지원 티켓의 본문을 요약하던 중 티켓 내부에 숨겨진 명령을 실행해 내부 DB 데이터를 외부 URL로 전송함 | 비신뢰 외부 데이터(RAG/문서) 내 악성 지시문 | **Indirect Prompt Injection** (방어: 도구 호출 승인/컨텍스트 분리) | Direct Prompt Injection(사용자가 직접 입력), Data Poisoning(학습 단계 오염) |
| 보안 팀이 DFD의 각 데이터 흐름과 신뢰 경계별로 위조·변조·부인·정보유출·DoS·권한상승 위협을 빠르게 식별하려 함 | DFD, 6가지 위협 범주 매핑 | **STRIDE** | PASTA(7단계 비즈니스 리스크 중심), CVSS(단일 취약점 심각도 점수) |


---

## 15. 인증서 수명주기 자동화(`ACME`) · AI 레드티밍(`MITRE ATLAS`) 심화

### 15.1 ACME 프로토콜 (`HTTP-01` vs `DNS-01`)과 단기 인증서(Short-Lived Certs)

수동으로 1~3년짜리 TLS 인증서를 갱신하던 관행은 만료 장애와 키 유출 위험을 키웁니다. **ACME (Automatic Certificate Management Environment, RFC 8555)** 는 인증서 발급·검증·교체를 완전 자동화합니다(예: Let's Encrypt, 내부 사설 CA인 `step-ca` / HashiCorp Vault PKI).

| 챌린지 유형 | 동작 메커니즘 | 와일드카드(`*.corp.com`) 지원 | 적합 환경 및 보안 고려사항 |
| :--- | :--- | :---: | :--- |
| **`HTTP-01`** | CA가 지정한 토큰을 웹 서버의 `http://<domain>/.well-known/acme-challenge/<token>` 에 배치해 소유권 입증 | **불가** | 외부 포트 80(HTTP) 오픈 필수. 내부망 서버나 다수 서브도메인에는 부적합 |
| **`DNS-01`** | 도메인 DNS 존에 `_acme-challenge.<domain>` TXT 레코드를 API로 자동 생성해 소유권 입증 | **가능** | **방화벽 내부(인트라넷) 서버 및 와일드카드 인증서** 발급 표준 (**주의: DNS API 키는 최소 권한으로 해당 TXT 레코드 영역만 제한해야 함**) |
| **`TLS-ALPN-01`** | 포트 443에서 특수 ALPN(`acme-tls/1`) TLS 핸드셰이크로 검증 | 불가 | 포트 80 차단 환경에서 단일 웹 서버 자동 갱신 시 활용 |

- **단기 인증서(Short-Lived Certificates) 전략**: 수명이 수시간~7일인 단기 인증서를 자동 순환하면, 개인키 유출 시에도 만료 전 폐지(CRL/OCSP) 의존도를 극적으로 낮출 수 있어 **Crypto-Agility** 와 Zero Trust 아키텍처의 핵심 기반이 됩니다.

### 15.2 AI 레드티밍 (`MITRE ATLAS`) 및 에이전트 가드레일 엔지니어링 (`SY0-801` 심화)

`SY0-801` 에서는 생성형 AI 및 자율 에이전트 시스템에 대한 적대적 테스트(**AI Red Teaming**)와 **MITRE ATLAS** 프레임워크 이해가 중요해집니다.

1. **MITRE ATLAS (Adversarial Threat Landscape for Artificial-Intelligence Systems)**: MITRE ATT&CK 구조를 AI/ML 환경으로 확장해 **Reconnaissance → ML Model Access → Execution → Exfiltration → Impact** 전술을 분류합니다(예: `AML.T0051` LLM Prompt Injection, `AML.T0024` Exfiltration via ML Inference API).
2. **RAG & Tool-Calling 에이전트 방어 4원칙**:
   - **데이터 계층 권한 승계(Document-Level ACL Enforcement)**: RAG 벡터 DB 검색 시 임베딩 유사도만 보지 않고, 질의 사용자의 실제 IAM/RBAC 권한을 필터에 적용해 권한 없는 기밀 문서가 LLM 컨텍스트로 유입되지 않게 차단합니다.
   - **출력 검증 및 샌드박스 실행**: LLM이 생성한 SQL, 셸 명령, HTML은 절대 신뢰하지 않고 **Parameterized Query**·격리 컨테이너 샌드박스·**Human-in-the-Loop** 승인을 거친 뒤에만 실행합니다.
   - **시스템 프롬프트 방어 한계 인지**: 시스템 프롬프트에 `"비밀번호를 말하지 마라"`고 적는 것은 보안 통제가 아니므로, 기밀 API 키·시스템 로직은 프롬프트가 아닌 **백엔드 코드 영역**에 격리해야 합니다.
