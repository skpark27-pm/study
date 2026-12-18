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
