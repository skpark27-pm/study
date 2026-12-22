# Domain 5 & 6: IAM, 페더레이션 및 보안 평가·감사 (25%)

> **Domain 5 (13%)** 는 신원 관리(IAM), 인증 수단(MFA/FIDO2), 페더레이션 프로토콜(SAML/OAuth/OIDC/Kerberos) 및 접근통제 모델을 다룹니다. **Domain 6 (12%)** 은 취약점 진단, 모의해킹, SAST/DAST 코드 분석, 그리고 제3자 감사(SOC 1/2/3)를 통한 통제 검증을 평가합니다.

![CISSP IAM & SOC](images/02_cissp_iam_soc.svg)

---

## 1. 신원·인증(IAAA) 및 페더레이션 프로토콜

### IAAA 4단계 프레임워크
1. **Identification (식별)**: 자신이 누구인지 주장 (ID, 사번, 이메일).
2. **Authentication (인증)**: 주장을 증명 (지식: 비밀번호 / 소유: OTP·FIDO2 보안키 / 생체: 지문·홍채 / 위치·행위).
   - **생체 인식 오류 지표**: **FRR (False Rejection Rate, 오거부율)** vs **FAR (False Acceptance Rate, 오인식률/치명적)** → 두 곡선이 만나는 지점이 **CER / EER (Crossover Error Rate)** 이며 **CER이 낮을수록 정밀한 시스템**입니다.
3. **Authorization (인가)**: 인증된 주체에게 어떤 자원·행위를 허용할지 결정.
4. **Accountability (책임 추적성)**: 감사 로그(Audit Trail)를 통해 행위를 사후 추적·부인방지.

### 페더레이션 및 SSO 프로토콜 심층 비교
| 프로토콜 | 핵심 역할 | 데이터 형식 / 전송 | 주요 특징 및 시험 포인트 |
| :--- | :--- | :--- | :--- |
| **SAML 2.0** | **인증 + 인가 (엔터프라이즈 웹 SSO)** | **XML** (Assertion) / HTTPS | IdP(신원제공자)가 서명된 XML Assertion을 SP(서비스제공자)에 전달. 브라우저 기반 기업 SSO 표준. |
| **OAuth 2.0** | **위임 인가 (Delegated Authorization)** | **JSON** / REST API | 사용자가 비밀번호 공유 없이 서드파티 앱에 접근 권한(Access Token)만 위임. **자체 인증 프로토콜 아님!** |
| **OIDC (OpenID Connect)** | **인증 (Authentication) 레이어** | **JWT** (ID Token) + OAuth 2.0 | OAuth 2.0 위에 구축된 경량 인증 표준. 모바일 앱·모던 웹 SSO의 사실상 표준. |
| **Kerberos** | **내부망 SSO (인증 티켓)** | **대칭키 암호화** / UDP·TCP **88** | KDC(AS + TGS)가 TGT 및 서비스 티켓 발급. **최대 5분 시간 동기화(NTP)** 필수, Pass-the-Ticket/Golden Ticket 주의. |
| **RADIUS vs TACACS+** | 네트워크 장비 AAA | RADIUS: UDP 1812/1813<br>TACACS+: TCP 49 | RADIUS는 **비밀번호만 암호화**(인증+인가 결합). TACACS+는 **전체 패킷 암호화** 및 AAA 완전 분리(네트워크 장비 관리 표준). |

> **🎯 실전/시험 함정**: "사용자가 구글 계정으로 서드파티 앱에 로그인하여 신원(Who am I)을 확인하려 한다. 어떤 프로토콜이 인증(Authentication)을 제공하는가?" → **OIDC (OpenID Connect)** 입니다. **OAuth 2.0**만 고르면 오답(OAuth 2.0은 인가 전용)입니다!

---

## 2. 접근통제 모델 (Access Control Models)

| 모델 | 결정 주체 및 기준 | 장단점 | 대표 활용 사례 |
| :--- | :--- | :--- | :--- |
| **DAC (임의적 접근통제)** | **데이터 소유자(Owner)** 가 ACL로 권한 부여 | 유연하나 소유자가 권한을 임의로 공유해 기밀 유출·트로이목마 취약 | Windows NTFS, Linux chmod/ACL |
| **MAC (강제적 접근통제)** | **시스템/관리자**가 보안 레이블(Label)과 인가 등급(Clearance) 비교 강제 | 최고 수준 기밀성(BLP 구현), 사용자 임의 변경 불가. 관리 오버헤드 큼 | 군사·국가 기밀, SELinux |
| **RBAC (역할 기반)** | 직무 **역할(Role)** 에 권한 할당, 사용자는 역할 부여 | 직무분리(SoD) 구현 용이, 대규모 기업 입·퇴사 관리 효율적 | 기업 ERP, 클라우드 IAM |
| **ABAC (속성 기반)** | 주체·객체·환경(시간, IP, 위치, 디바이스 상태)의 **속성(Attribute)** 조합 정책 | 가장 세밀하고 동적인 컨텍스트 제어 (Zero Trust와 결합), 정책 설계 복잡 | 클라우드 동적 정책, XACML |

- **최소 권한(Least Privilege)** & **알 필요성(Need to Know)**: 직무 수행에 필요한 최소한의 권한만 부여. 권한이 누적되는 **Privilege Creep** 방지를 위해 정기적 **권한 검토(Access Review / Recertification)** 가 필수입니다.

---

## 3. 보안 평가, 취약점 진단 및 모의해킹 (Domain 6)

### 취약점 스캐닝 vs 모의해킹 (Penetration Testing)
- **취약점 평가(Vulnerability Assessment)**: 자동화 스캐너(Nessus 등)로 알려진 취약점(CVE)과 설정 오류를 **광범위하게 식별·목록화** (실제 익스플로잇 미수행).
- **모의해킹(Penetration Testing)**: 공격자 관점에서 취약점을 **실제 악용(Exploit)** 하여 침투 가능성과 비즈니스 파급력을 입증. 반드시 사전 **교전 규칙(RoE: Rules of Engagement)** 과 경영진 서면 승인(Get Out of Jail Free Card) 선행.
  - **Black Box (Zero-knowledge)**: 사전 정보 없음 (외부 공격자 시뮬레이션, 시간 소요 최대).
  - **White Box (Full-knowledge)**: 아키텍처·소스코드·IP 제공 (최대 커버리지, 효율적).
  - **Gray Box (Partial-knowledge)**: 일반 사용자 계정 등 제한된 정보 제공 (내부자 위협·비용 효율 균형).

### 애플리케이션 보안 테스트 기법 (SAST / DAST / IAST / Fuzzing)
```text
1. SAST (Static AST, 화이트박스)  : 소스코드·바이트코드 실행 없이 정적 분석 (CI/CD 초기, 오탐 높음)
2. DAST (Dynamic AST, 블랙박스)   : 실행 중인 앱에 외부 요청 전송해 동적 탐지 (런타임 설정·인증 오류 발견)
3. IAST (Interactive AST)         : 앱 내부 에이전트로 SAST+DAST 결합, 낮은 오탐률
4. SCA (Software Composition)     : 오픈소스 라이브러리 취약점(CVE) 및 라이선스 점검 (SBOM 연계)
5. Fuzzing (퍼징)                 : 무작위/변형된 비정상 입력을 대량 주입해 크래시·메모리 누수(Zero-day) 탐지
```

---

## 4. 보안 감사 및 제3자 보증 보고서 (SOC 1 / 2 / 3)

외부 클라우드·벤더의 보안 통제 적정성을 검증할 때 **SSAE 18 / ISAE 3402** 기준의 SOC 보고서를 활용합니다.

| 보고서 유형 | 감사 대상 및 목적 | 배포 범위 |
| :--- | :--- | :--- |
| **SOC 1** | **재무 보고(ICFR)** 와 관련된 내부 통제 평가 | 제한 배포 (감사인·고객사 재무팀) |
| **SOC 2** | **신뢰 서비스 기준 5대 원칙** (보안, 가용성, 처리 무결성, 기밀성, 프라이버시) 평가 | **NDA(비밀유지계약) 하에 제한 배포** (가장 상세한 기술 감사) |
| **SOC 3** | SOC 2와 동일한 기준이나 요약본 형태 (인증 씰 제공) | **대중 공개(Public)** 가능 (마케팅·신뢰 홍보용) |

- **Type I vs Type II**: **Type I**은 **특정 시점(Point-in-time)** 의 통제 설계 적정성만 평가하고, **Type II**는 **최소 6~12개월의 기간(Period of time)** 동안 통제가 실제로 일관되게 운영되었는지 실효성(Operating Effectiveness)을 검증합니다.

> **🎯 실전/시험 함정**: "클라우드 SaaS 벤더를 신규 도입할 때, 지난 1년간 보안 통제가 실제로 잘 운영되었는지 확인하기 위해 요청해야 할 가장 적합한 문서는?" → **SOC 2 Type II** 보고서입니다. (Type I은 운영 기간 검증이 없고, SOC 3은 상세 내용이 생략된 공개 요약본입니다.)


---

## 5. 실전 CISSP 비즈니스 연속성(BCP/DRP) · 물리적 보안 · 포렌식 심화

### 5.1 BCP / DRP 4대 핵심 지표 & 백업 사이트 비교
- **MTD (Maximum Tolerable Downtime)** = **RTO (복구 목표 시간)** + **WRT (Work Recovery Time: 시스템 복구 후 데이터 정합성 검증/업무 재개 시간)**. (**`RTO + WRT <= MTD` 필수!**)
- **RPO (Recovery Point Objective)**: 허용 가능한 최대 데이터 손실 시간.
- **백업 사이트 3종**:
  - **Hot Site**: 하드웨어·네트워크·실시간 데이터 완비 (**RTO 수 분~수 시간**, 비용 최대).
  - **Warm Site**: 하드웨어·전원·네트워크 완비, **실시간 데이터/일부 서버만 미적재** (RTO 수 시간~수 일).
  - **Cold Site**: 공간·전원·공조만 있음, 장비·데이터 없음 (RTO 수 주, 비용 최소).

### 5.2 디지털 포렌식 증거 수집 순서 (Order of Volatility — RFC 3227)
1. **CPU 레지스터 / 캐시** (가장 휘발성 높음) → 2. **RAM (메모리 덤프)** → 3. **네트워크 연결 상태 / 라우팅 테이블** → 4. **실행 중 프로세스** → 5. **디스크 / 스왑 파일** → 6. **원격 로깅 / 백업 테이프** (가장 영구적).
- **Chain of Custody (증거 연계성)**: 수집 시각, 수집자 서명, SHA-256 해시값, 봉인 이력을 누락 없이 기록해야 법정 증거 능력이 인정됩니다.

---

## 6. IAM 인증·인가 프로토콜 내부 메커니즘 및 공격/방어 심화 (Domain 5)

### 6.1 Kerberos 5 내부 티켓 흐름 및 주요 공격/방어
Kerberos 5는 신뢰할 수 없는 네트워크 상에서 대칭키 암호화(AES-256 또는 레거시 RC4)와 티켓을 이용해 중앙 인증을 수행하는 프로토콜입니다. KDC(Key Distribution Center)는 **AS(Authentication Server)** 와 **TGS(Ticket Granting Server)** 로 구성됩니다.

```text
1. [Client → AS] AS-REQ : 사용자 ID + 타임스탬프(사용자 비밀번호 해시로 암호화)
2. [AS → Client] AS-REP : Client/TGS 세션키(사용자 키로 암호화) + TGT (krbtgt 키로 암호화)
3. [Client → TGS] TGS-REQ : TGT + Authenticator(세션키로 암호화된 타임스탬프) + 대상 SPN
4. [TGS → Client] TGS-REP : Client/Service 세션키 + Service Ticket (대상 서비스 키로 암호화)
5. [Client → Server] AP-REQ : Service Ticket + Authenticator
6. [Server → Client] AP-REP : 상호 인증(Mutual Auth) 필요 시 타임스탬프 응답
```

- **3대 핵심 Kerberos 공격**:
  - **Golden Ticket**: KDC의 마스터 계정 **`krbtgt`의 비밀번호 해시**를 탈취하여 공격자가 임의의 기간·권한(Domain Admin)을 가진 **TGT를 무제한 위조**하는 공격 (**대책**: `krbtgt` 비밀번호 **2회 연속 변경** — 현재 키와 직전 키 이력 모두 무효화!).
  - **Silver Ticket**: 특정 서비스 계정(예: SQL Server, HTTP)의 해시를 탈취해 KDC(TGS)를 거치지 않고 **해당 서비스 티켓(ST)만 직접 위조** (DC 로그에 기록이 남지 않아 탐지가 어려움).
  - **Kerberoasting**: 정상 사용자가 TGS에 특정 SPN의 서비스 티켓(`TGS-REP`)을 요청하면 서비스 계정의 해시로 암호화된 티켓이 반환되는데, 이를 수집해 **오프라인 무작위 크래킹**하는 공격 (**대책**: 긴 서비스 계정 비밀번호, gMSA 자동 로테이션, RC4 비활성화 및 AES 강제).

### 6.2 SAML 2.0 vs OAuth 2.0 + PKCE vs OIDC 심층 아키텍처
- **SAML 2.0 흐름 (SP-Initiated vs IdP-Initiated)**:
  - **SP-Initiated (권장)**: 사용자가 SP(예: Salesforce) 접속 → SP가 `SAMLRequest` 생성해 IdP(Okta)로 리다이렉트 → IdP 로그인 후 서명된 XML `SAMLResponse`(Assertion)를 HTTP-POST 바인딩으로 브라우저를 통해 SP의 **ACS(Assertion Consumer Service)** 엔드포인트에 전달.
  - **IdP-Initiated**: IdP 포털에서 앱 아이콘 클릭 시 바로 Assertion 전송(SP가 요청 ID를 검증하기 어려워 **CSRF 및 Replay 공격 위험**이 상대적으로 높음).
  - **보안 위협**: **XML Signature Wrapping (XSW)** — 공격자가 유효한 XML 서명 블록은 유지한 채 위조된 Assertion 노드를 XML 트리에 삽입해 SP의 파서와 서명 검증기 간 불일치를 악용합니다.
- **OAuth 2.0 Grant Types 비교**:
  - **Authorization Code + PKCE (Proof Key for Code Exchange)**: 모바일·SPA·웹 앱 **유일한 권장 표준**. `code_verifier`와 해시값 `code_challenge`를 사용해 Authorization Code 가로채기 공격을 원천 차단합니다.
  - **Implicit Flow (폐기됨)**: Access Token이 브라우저 URL Fragment(`#access_token=...`)에 직접 노출되어 브라우저 히스토리·Referer 유출에 취약하므로 OAuth 2.1에서 제거되었습니다.
  - **Client Credentials**: 사용자 개입 없이 백엔드 마이크로서비스 간 **M2M(Machine-to-Machine)** 통신에 사용.
- **OIDC ID Token (JWT) 검증 체크리스트**: 앱은 전달받은 JWT의 `Header.Payload.Signature` 구조에서 반드시 ① IdP의 공개키(JWKS)로 **JWS 서명 검증**, ② `iss`(발급자), ③ `aud`(수신자 Client ID), ④ `exp`(만료 시각), ⑤ **`nonce`**(Replay Attack 방지용 난수)를 검증해야 합니다.

### 6.3 AAA 프로토콜 비교 (RADIUS vs TACACS+ vs Diameter) & FIDO2
| 구분 | **RADIUS** | **TACACS+** | **Diameter** |
| :--- | :--- | :--- | :--- |
| **전송 프로토콜 / 포트** | **UDP** (1812 인증·인가 / 1813 과금) | **TCP** (49) | **TCP / SCTP** (3868) |
| **암호화 범위** | **패스워드 필드만 암호화** (공유 비밀키 MD5 해시 기반) | **패킷 전체 페이로드 암호화** (헤더 제외) | TLS / DTLS / IPsec 기반 전체 보안 |
| **AAA 아키텍처** | **인증(AuthN) + 인가(AuthZ) 결합** | **인증 · 인가 · 과금 완전 분리** | 확장 가능한 AVP(Attribute-Value Pair) 구조 |
| **주 활용 영역** | Wi-Fi(802.1X), VPN 사용자 인증 | 네트워크 장비(스위치·라우터) **관리자 CLI 명령어 단위 인가** | 4G/5G 통신망 이동성·과금 AAA |

- **FIDO2 / WebAuthn / Passkeys (피싱 저항 MFA)**: 기존 SMS OTP나 TOTP(6자리 숫자)는 중간자 프록시(AiTM, Adversary-in-the-Middle) 피싱 사이트에 입력 시 탈취될 수 있습니다. 반면 **FIDO2(WebAuthn + CTAP2)** 는 브라우저가 현재 접속한 **도메인(Origin)을 암호화 챌린지에 바인딩**하여 하드웨어 보안키/생체 패스키의 개인키로 서명하므로, 가짜 피싱 도메인에서는 서명 자체가 생성되지 않아 **원천적으로 피싱을 방어(Phishing-Resistant MFA)** 합니다.

---

## 7. 접근통제 심화, ID 생명주기(IGA) 및 PAM/JIT 아키텍처

### 7.1 확장 접근통제 모델 및 직무 분리 통제
- **Rule-Based Access Control (규칙 기반)**: 방화벽 ACL이나 라우터 필터처럼 시스템 전체에 적용되는 전역 조건 규칙(`Permit TCP 443 from Any`)으로 접근 허용/거부를 결정합니다. (RBAC와 약어가 같으나 완전히 다른 개념이므로 지문 문맥 주의!).
- **PBAC / RAdAC (Policy-Based / Risk-Adaptive Access Control)**: 실시간 위협 점수, 사용자 행동 이상(UEBA), 접속 위치의 위험도를 반영해 접근을 동적 허용·거부·추가 인증(Step-up MFA) 요구하는 Zero Trust형 모델입니다.
- **Separation of Duties (SoD) vs Two-Person Control (Dual Control)**:
  - **SoD (직무 분리)**: 고위험 업무(예: 결제 요청 생성 vs 최종 송금 승인, 코드 작성 vs 프로덕션 배포)를 **서로 다른 두 역할/사람**에게 분산시켜 단독 횡령·사기를 방지.
  - **Two-Person Control (2인 통제)**: 하나의 단일 고보안 행위(예: 핵무기 발사, HSM 마스터 키 복원, 금고 개방)를 수행할 때 **두 명 이상의 인가자가 동시에 현장에서 승인/입력**해야 실행되는 통제입니다.

### 7.2 ID 생명주기(JML), IGA 및 PAM/JIT
```text
[Joiner (입사)] → HR 시스템(Source of Truth) 연동 자동 프로비저닝 (SCIM / Birthright Access)
   ↓
[Mover (부서 이동/승진)] → 기존 부서 권한 회수 + 신규 직무 권한 부여 (자동화 미흡 시 Privilege Creep 발생!)
   ↓
[정기 감사 (Access Recertification)] → 관리자·데이터 소유자가 주기적으로 부하직원 권한 검토 및 불필요 권한 회수
   ↓
[Leaver (퇴사/계약 종료)] → 즉각 계정 비활성화(Disable) 및 세션/토큰 폐기 (감사 추적 위해 즉시 삭제 Delete 지양!)
```

- **PAM (Privileged Access Management) & JIT (Just-In-Time)**:
  - 상시 관리자 권한(**Standing Privilege**)을 제거하고, 작업 티켓 승인 시에만 임시로 고권한을 부여했다가 작업 종료 후 자동 회수하는 **JIT(Just-In-Time)** 및 **JEA(Just Enough Administration)** 원칙을 적용합니다.
  - **Password Vaulting & Session Recording**: 루트/관리자 비밀번호를 금고에 보관해 사용자에게 평문 노출 없이 프록시로 자동 로그인시키고 전체 CLI/RDP 화면을 녹화합니다.
  - **Break-Glass (비상 접근) 계정**: IdP나 PAM 장애 시 시스템에 진입하기 위한 최후의 비상 관리자 계정. 금고/HSM에 분리 보관하고 사용 시 즉시 고위 경영진·SOC에 긴급 경보가 발송되며 사후 비밀번호를 즉시 순환(Rotate)해야 합니다.

---

## 8. 보안 평가·테스트 심화: 모의해킹, 취약점 관리 & 코드 분석 (Domain 6)

### 8.1 모의해킹 5단계 (NIST SP 800-115 / PTES) 및 팀 훈련
1. **Planning & Scoping (계획 및 범위 설정)**: 테스트 대상 IP/앱, 허용·금지 기법(DoS 금지 등), 테스트 시간대, 비상 연락망을 담은 **교전 규칙(RoE)** 과 경영진의 서면 허가서(**Authorization / Get Out of Jail Free Card**)를 확보합니다. (**시험 최우선 선행 단계!**)
2. **Reconnaissance / Discovery (정보 수집)**: **Passive(OSINT, WHOIS, Shodan — 대상 시스템 접촉 없음)** 와 **Active(포트 스캔, 배너 그래빙 — 로그 남음)** 로 나뉩니다.
3. **Vulnerability Identification & Analysis**: 탐지된 서비스의 CVE, 잘못된 설정, 인증 우회 경로를 식별합니다.
4. **Exploitation & Post-Exploitation**: 실제 취약점을 악용하여 초기 침투(Initial Access), 권한 상승(Privilege Escalation), 측면 이동(Lateral Movement)을 검증해 **실질적 비즈니스 영향력**을 입증합니다.
5. **Reporting & Remediation Verification**: 기술적 상세 내용 + 경영진 요약 보고서 제출, 패치 완료 후 **재테스트(Retesting)** 로 종결합니다.

- **Red / Blue / Purple Team & BAS**:
  - **Red Team**: 사전 고지 없이(Blind) 실제 APT 공격자처럼 조직 전체(기술·물리·사회공학)를 대상으로 침투해 탐지·대응 역량을 시험.
  - **Blue Team**: SOC, EDR, SIEM을 운영하며 Red Team 공격을 탐지·방어·격리.
  - **Purple Team**: Red와 Blue가 실시간으로 지식을 공유·협업하여 탐지 룰(SIEM/EDR)의 사각지대를 즉시 보완.
  - **BAS (Breach and Attack Simulation)**: MITRE ATT&CK 기반 공격 시나리오를 자동화 에이전트로 지속 실행해 보안 통제 작동 여부를 상시 검증.

### 8.2 애플리케이션 보안 테스트(SAST/DAST/IAST/RASP/Fuzzing) & 취약점 우선순위
| 기법 | 시점 / 방식 | 장점 | 한계 및 시험 핵심 |
| :--- | :--- | :--- | :--- |
| **SAST** | 개발·빌드 / 화이트박스(정적) | 소스코드 내 정확한 라인·함수 지적, 조기 수정 | 실행 환경·설정 결함 탐지 불가, 오탐(FP) 높음 |
| **DAST** | 테스트·스테이징 / 블랙박스(동적) | 언어 비의존적, 런타임 인증·세션·헤더 오류 탐지 | 소스코드 위치 특정 불가, 비즈니스 로직 한계 |
| **IAST** | QA·테스트 / 앱 내부 계측 에이전트 | SAST(코드 흐름) + DAST(실행 요청) 결합, 극도로 낮은 오탐 | 언어별 에이전트 지원 필요, 약간의 성능 부하 |
| **RASP** | **프로덕션 런타임** / 앱 내부 방어 | WAF와 달리 앱 내부 실행 컨텍스트를 인지해 SQLi·역직렬화 공격 **실시간 자동 차단(Self-Protection)** | 런타임 성능 영향 고려, 앱별 통합 필요 |
| **Fuzzing** | QA·빌드 / 비정상 입력 대량 주입 | **Mutation-based**(기존 정상 입력 변형, 빠름) vs **Generation-based**(프로토콜 문법 기반 생성, 깊은 경로 탐색) | 크래시·메모리 손상(Zero-day) 발견에 탁월 |

- **취약점 스캐닝 및 우선순위 전략**:
  - **Authenticated (Credentialed) Scan** vs **Unauthenticated Scan**: 비인증 스캔은 외부 노출 포트만 보지만, **인증 스캔**은 로컬 레지스트리·패키지 버전을 직접 검사하므로 누락 패치와 로컬 설정 오류를 훨씬 정확하게 찾아냅니다.
  - **우선순위 기준**: **CVSS**(이론적 심각도) 단독 의존 시 실제 악용 가능성이 낮은 취약점에 자원이 낭비됩니다. 따라서 **EPSS(향후 30일 내 실제 악용 확률)** 와 **CISA KEV(실제 야생에서 악용이 확인된 취약점 목록)**, 그리고 자산 중요도(인터넷 노출 여부)를 결합해 패치 우선순위를 결정해야 합니다.

---

## 9. 보안 감사, 제3자 보증(Bridge Letter/CUEC) 및 테스트 지표

### 9.1 감사 3유형 및 SOC 보고서 심화
- **감사 주체별 분류**: **1st Party (내부 감사 — 조직 자체 독립 감사팀)** vs **2nd Party (외부 감사 — 고객사가 공급업체/파트너를 직접 감사)** vs **3rd Party (독립 인증 감사 — 공인회계사/외부 공인인증기관이 ISO 27001, SOC 2, PCI QSA 수행)**.
- **Bridge Letter (Gap Letter)**: SOC 2 Type II 보고서의 감사 기간 종료일(예: 12월 31일)과 고객사의 검토 시점(예: 다음 해 4월) 사이에 공백이 발생할 때, 서비스 제공업체(CSP) 경영진이 **"그 사이 통제 환경에 중대한 부정적 변경이 없었음"** 을 서면으로 확인해 주는 문서입니다 (**주의: 감사인이 아닌 벤더 경영진이 발행하며 감사를 대체할 수 없음**).
- **CUEC (Complementary User Entity Controls)**: 클라우드 벤더의 SOC 2 보고서가 유효하려면 **고객사(User Entity) 측에서 직접 이행해야 하는 필수 전제 통제** (예: "AWS가 인프라는 보호하지만 고객사는 S3 버킷 퍼블릭 차단 및 IAM MFA를 직접 설정해야 함").

### 9.2 소프트웨어 테스트 지표 및 커버리지 심화
- **커버리지 계층**: `Statement (구문) < Branch / Decision (분기 참·거짓) < Condition (개별 부울 조건) < Multiple Condition / Path (전체 경로)` 순으로 검증 강도가 높아집니다.
- **McCabe 순환 복잡도 (Cyclomatic Complexity, $V(G)$)**: 프로그램 제어 흐름 그래프의 독립 경로 개수를 측정하는 지표입니다 ($V(G) = E - N + 2P$). **순환 복잡도가 높을수록 코드가 복잡해 결함·보안 취약점이 숨어들 가능성이 높고, 필요한 최소 테스트 케이스 수도 증가**합니다.
- **합성 모니터링(Synthetic Transactions) & 부정 사용 사례(Misuse/Abuse Case)**: 정상 시나리오만 테스트하는 Use Case와 달리, 공격자가 시스템을 악용할 시나리오를 모델링하는 **Misuse Case Testing** 과 프로덕션에 가짜 트랜잭션을 주기적으로 발생시켜 가용성·무결성을 감시하는 **Synthetic Monitoring** 이 결합되어야 합니다.

### 9.3 자격증명 저장(Salting/Argon2id), SCIM & 감사 지표(KPI/KRI)
- **비밀번호 안전 저장 아키텍처**: 단순 해시(`SHA-256`)는 GPU 병렬 크래킹과 레인보우 테이블에 취약합니다. 반드시 계정별 고유 난수(**Salt**)를 추가하고, 의도적으로 연산 비용·메모리 사용량을 높이는 **KDF(Key Derivation Function)** 인 **Argon2id (최우선 권장)**, **bcrypt**, **PBKDF2** 를 사용해야 합니다 (**Pepper**: DB 외부 HSM/환경변수에 보관하는 전역 비밀값을 추가하면 DB 유출 시에도 오프라인 크래킹 방어 가능).
- **SCIM (System for Cross-domain Identity Management)**: 클라우드 SaaS(IdP ↔ SP) 간 사용자 계정 생성·수정·비활성화(JML)를 표준 REST/JSON API로 자동화하는 프로토콜입니다. SAML/OIDC가 '인증/SSO'를 담당한다면 **SCIM은 '자동 프로비저닝/디프로비저닝'** 을 담당하여 퇴사자 잔여 계정(Orphaned Account)을 원천 차단합니다.
- **보안 평가 핵심 지표 (KPI vs KRI)**:
  - **KPI (Key Performance Indicator)**: 보안 통제의 운영 효율성 측정 (예: "중대 취약점 72시간 내 패치율 98%", "SOC 평균 탐지 시간 MTTD 15분").
  - **KRI (Key Risk Indicator)**: 조직의 위험 수준 상승을 사전 경고하는 조기 경보 지표 (예: "외부 노출 미패치 Critical CVE 개수 급증", "MFA 미적용 특권 계정 비율 증가").

---

## 10. 🎯 실전/시험 함정: Domain 5 & 6 고난도 함정 10선

1. **OAuth 2.0 vs OIDC**: OAuth 2.0은 **인가(Authorization)** 전용 프레임워크일 뿐이며, 사용자 신원을 검증하는 **인증(Authentication)** 은 **OIDC (`ID Token` JWT)** 또는 **SAML 2.0**을 선택해야 합니다.
2. **Kerberos 시간 동기화 & `krbtgt` 변경**: Kerberos는 Replay Attack 방지를 위해 **5분 이내 NTP 동기화**가 필수이며, Golden Ticket 사고 복구 시 `krbtgt` 비밀번호는 **2회 연속 변경**(이전 키 이력까지 완전 무효화)해야 합니다.
3. **TACACS+ vs RADIUS**: 네트워크 장비 관리자의 CLI 명령어별 세밀한 통제(AAA 분리)와 **전체 패킷 암호화**를 요구하는 문제에서는 무조건 **TACACS+ (TCP 49)** 가 정답입니다.
4. **생체 인식 FAR vs FRR**: 보안을 극대화해야 하는 시설에서 비인가자를 허용하는 **FAR(Type II Error)** 을 낮추기 위해 민감도 임계값(Threshold)을 높이면, 정당한 사용자가 거부되는 **FRR(Type I Error)** 이 증가합니다.
5. **퇴사자 계정 처리 (Leaver)**: 직원이 퇴사하거나 해고될 때 가장 먼저 할 일은 계정 삭제(Delete)가 아니라 **즉시 비활성화(Disable)** 및 활성 세션/토큰 폐기입니다. 즉시 삭제하면 포렌식 감사 로그와 소유 데이터 추적이 불가능해집니다.
6. **모의해킹 최우선 단계**: 취약점 스캔이나 포트 스캔을 실행하기 전에 반드시 **교전 규칙(RoE) 합의 및 경영진의 서면 승인**을 먼저 확보해야 합니다.
7. **Credentialed vs Unauthenticated Scan**: "내부 서버의 패치 누락과 OS 설정 오류를 가장 정확히 탐지하는 스캔"을 물으면 **Authenticated (Credentialed) Scan** 이 정답입니다.
8. **SOC 2 vs SOC 3 & Bridge Letter**: 벤더의 지난 1년간 운영 실효성을 기술적으로 검토하려면 **SOC 2 Type II**가 필요하며, 보고서 기간 종료 후 현재까지의 공백 확인 문서는 **Bridge Letter**입니다.
9. **SAST vs DAST**: 소스코드 없이 실행 중인 웹 애플리케이션의 인증·세션·서버 설정 오류를 테스트해야 한다면 SAST가 아니라 **DAST** 또는 **IAST**가 정답입니다.
10. **Cyclomatic Complexity**: 소스코드의 **Cyclomatic Complexity(순환 복잡도) 수치가 비정상적으로 높은 모듈**은 유지보수가 어렵고 취약점이 존재할 확률이 가장 높으므로 우선적인 코드 리뷰·리팩터링 대상입니다.


---

## 11. OAuth 2.0 / OIDC / SAML 2.0 내부 토큰 흐름 & 공격 방어 심화 Lab (Domain 5)

페더레이션(Federation) 프로토콜의 내부 메시지 흐름과 취약점을 이해하는 것은 Domain 5 고득점의 열쇠입니다.

### 11.1 OAuth 2.0 Authorization Code + PKCE 흐름과 보안 파라미터

```text
[1. Client App] ──(code_challenge = SHA256(code_verifier) + state)──▶ [2. Authorization Server]
                                                                               │ (사용자 로그인·동의)
[4. Client App] ◀──(Authorization Code + state 반환)───────────────────────────┘
       │
       ├──(Authorization Code + 원본 code_verifier + client_secret 전송)──▶ [5. Token Endpoint]
       ◀──(Access Token + ID Token(OIDC) + Refresh Token 발급)────────────────┘
```

* **시험 핵심 보안 장치**:
  * **PKCE (Proof Key for Code Exchange)**: 모바일/SPA 앱에서 Authorization Code가 중간에 가로채이더라도(`Redirect URI` 하이재킹), 공격자는 원본 `code_verifier`를 모르므로 토큰 교환에 실패합니다. (OAuth 2.1에서는 모든 클라이언트에 PKCE 필수!)
  * **`state` 파라미터**: OAuth 흐름 중 **CSRF(Cross-Site Request Forgery)** 공격을 방어하는 난수 토큰입니다.
  * **OIDC `nonce` 파라미터**: ID Token 탈취 후 재사용하는 **Replay Attack**을 방어합니다.
  * **Implicit Flow 폐기 이유**: Access Token이 URL Fragment(`#access_token=...`)에 노출되어 브라우저 히스토리·Referer·XSS에 탈취되기 쉽기 때문입니다.

### 11.2 SAML 2.0 SP-Initiated vs IdP-Initiated & XML Signature Wrapping(XSW)

* **SAML Assertion 구조**: `<Assertion>` 내부에 사용자 신원(`<Subject>`), 속성(`<AttributeStatement>`), 인증 시각, 그리고 **IdP의 개인키로 서명한 `<Signature>`** 가 포함됩니다.
* **XML Signature Wrapping (XSW) 공격**: 공격자가 유효한 서명이 붙은 원본 `<Assertion>`을 그대로 둔 채 악의적 `<Assertion>`(예: `admin@corp.com`)을 XML 트리의 다른 위치에 삽입할 때, SAML 파서가 서명 검증 위치와 신원 추출 위치를 다르게 해석하면 권한 탈취가 발생합니다. **방어**: 엄격한 XML 스키마 검증 및 서명된 요소 참조(ID 기반 검증 + 단일 루트 강제).

---

## 12. Kerberos v5 티켓 교환 6단계 · Pass-the-Hash / Golden Ticket / Kerberoasting 공격 및 방어

사내 Active Directory 환경에서 가장 빈번한 침해 경로인 Kerberos 아키텍처를 완벽히 숙지해야 합니다.

### 12.1 Kerberos 티켓 교환 6단계 메커니즘

1. **AS-REQ**: 사용자가 자신의 비밀번호 NTLM/AES 해시로 타임스탬프를 암호화해 **KDC의 AS(Authentication Service)** 에 TGT 요청 (사전 인증, Pre-Authentication).
2. **AS-REP**: AS가 검증 후 **TGT(Ticket Granting Ticket, `krbtgt` 키로 암호화됨)** 와 TGS 세션 키를 발급.
3. **TGS-REQ**: 사용자가 특정 서비스(예: SQL DB) 접근을 위해 **TGS(Ticket Granting Service)** 에 TGT + 서비스 SPN 전달.
4. **TGS-REP**: TGS가 **Service Ticket(해당 서비스 계정의 키로 암호화됨)** 반환.
5. **AP-REQ**: 사용자가 대상 서버에 Service Ticket 제출.
6. **AP-REP** (상호 인증 시): 서버가 자신의 신원을 증명하고 서비스 제공.

### 12.2 3대 Kerberos 공격과 CISSP 정답 방어 대책

| 공격 기법 | 악용 원리 | 근본 방어 및 사고 대응 |
| :--- | :--- | :--- |
| **Kerberoasting** | 일반 도메인 사용자가 `TGS-REQ`로 서비스 계정(SPN)의 Service Ticket을 정상 발급받은 뒤, 오프라인에서 약한 서비스 계정 비밀번호를 크래킹 | 서비스 계정에 **25자 이상 복잡 비밀번호** 적용, **gMSA(Group Managed Service Accounts)** 자동 로테이션 사용, RC4 대신 **AES-256** 강제 |
| **Golden Ticket** | 공격자가 도메인 컨트롤러에서 **`krbtgt` 계정 해시**를 탈취해 임의의 관리자 권한 TGT를 무한 위조 | `krbtgt` 계정의 비밀번호를 **최소 10시간 이상 간격으로 2회 연속 변경(Double Reset)** (1회만 바꾸면 직전 키 N-1 히스토리가 남아 기존 위조 티켓 유효!) |
| **Pass-the-Hash (PtH)** | 평문 비밀번호 없이 메모리(LSASS)에서 추출한 NTLM 해시만으로 다른 서버에 NTLM 인증 통과 | **Credential Guard (VBS)** 로 LSASS 격리, **Protected Users 보안 그룹** 등록(NTLM 차단 및 Kerberos만 허용), 로컬 관리자 계정 비밀번호 **LAPS** 무작위화 |

---

## 13. Zero Trust Policy Engine · 생체인증 공격 · 물리적 접근통제(Mantrap)

### 13.1 생체 인식(Biometrics) 공격과 Type I/II 오류 트레이드오프

* **FRR (False Rejection Rate, Type I Error)**: 정당한 본인인데 거부당하는 오류 (사용자 편의성 저하, 너무 높은 민감도 설정 시 증가).
* **FAR (False Acceptance Rate, Type II Error)**: **비인가 타인이 본인으로 잘못 승인되는 오류 (보안상 가장 치명적!)**.
* **CER / EER (Crossover Error Rate)**: `FAR == FRR`이 교차하는 지점의 오류율. **CER이 낮을수록 전반적으로 더 정확한 생체 인식 시스템**입니다.
* **Presentation Attack (위조 스푸핑 방어)**: 실리콘 지문이나 고해상도 사진/딥페이크 영상으로 생체 센서를 속이는 공격을 막으려면 체온·맥박·3D 깊이·눈 깜빡임을 검사하는 **Liveness Detection(생체 활성 탐지)** 이 필수입니다.

### 13.2 물리적 접근통제 심화: Tailgating vs Piggybacking & Mantrap

* **Tailgating**: 출입 권한자가 문을 열고 들어갈 때 **모르는 사이(무단으로)** 뒤따라 들어오는 것.
* **Piggybacking**: 출입 권한자가 친절함이나 사회공학에 속아 **인지하면서(동의 하에)** 문을 잡아주어 비인가자가 함께 들어오는 것.
* **최고의 물리적 방어**: **Mantrap (이중 출입문 통제실)** + 무게 센서/단일 인원 감지(1인 통과 후 앞문 닫혀야 뒷문 개방) + 보안 교육.

---

## 14. 보안 평가 및 테스트(Domain 6) 심화 Lab: Fuzzing · Mutation Testing · CVSS v4.0 · SOC 2 TSC

### 14.1 소프트웨어·시스템 심화 테스트 기법 비교

| 테스트 기법 | 동작 원리 | 탐지 목적 및 시험 포인트 |
| :--- | :--- | :--- |
| **Dumb (Mutation) Fuzzing** | 기존 정상 입력 데이터에 무작위 비트 변조·경계값(Null, 초장문)을 대량 주입 | 입력값 검증 누락으로 인한 크래시, 메모리 손상(Buffer Overflow), DoS 취약점 조기 발견 |
| **Smart (Generational) Fuzzing** | 파일 포맷이나 프로토콜 문법(Grammar)을 이해한 상태에서 유효 구조 기반 비정상 입력 생성 | 파서 깊숙한 로직(깊은 상태 머신)까지 도달해 더 많은 코드 커버리지 확보 |
| **Mutation Testing (변이 테스트)** | 소스코드에 의도적으로 작은 버그(Mutant, 예: `>` 를 `>=`로 변경)를 심고 기존 단위 테스트가 실패하는지 측정 | 애플리케이션 코드가 아니라 **테스트 스위트(Test Suite) 자체의 결함 탐지 품질** 평가 |
| **Synthetic Monitoring vs RUM** | **Synthetic**: 스크립트가 주기적으로 가상 트랜잭션 실행(가용성/SLA 검증)<br>**RUM**: 실제 사용자 브라우저 트래픽의 성능·오류 측정 | 장애를 사용자가 겪기 전 선제 탐지하려면 **Synthetic Monitoring** |
| **Breach & Attack Simulation (BAS)** | 실제 공격자 TTP(MITRE ATT&CK)를 자동 에이전트로 지속 재현 | 보안 통제(EDR, SIEM, 방화벽)가 현재도 정상 탐지·차단하는지 **지속적 검증** |

### 14.2 CVSS v4.0 & SOC 2 Trust Services Criteria (TSC) 5원칙

* **CVSS v4.0 4대 메트릭 그룹**:
  1. **Base**: 취약점 자체의 고유 특성(Attack Vector, Complexity, Privileges Required, User Interaction + Vulnerable/Subsequent System CIA 영향).
  2. **Threat** (구 Temporal): 실제 악용 코드/익스플로잇 공개 여부(Active Exploitation 시 점수 상향).
  3. **Environmental**: 조직 내 실제 자산 중요도와 보상 통제 적용 여부 반영(패치 우선순위 최종 결정 기준!).
  4. **Supplemental**: 안전(Safety), 자동화 가능성(Automatable), 복구(Recovery) 등 추가 맥락 정보(점수 계산에는 미반영).
* **SOC 2 TSC 5가지 신뢰 서비스 기준**: **Security (공통 필수)** + Availability, Processing Integrity, Confidentiality, Privacy (조직 목적에 따라 선택).


---

## 15. IAM · 접근통제 · 보안 평가/감사 통합 의사결정 매트릭스 (Domain 5 & 6 총정리)

Domain 5(신원 및 접근 관리)와 Domain 6(보안 평가 및 테스트)은 **기업 환경에서 "누가 무엇에 접근할 수 있는가"를 통제하고, 그 통제가 실제로 작동함을 "어떻게 객관적으로 입증하는가"** 를 다룹니다.

### 15.1 접근통제 모델 5종 & 인증 프로토콜 비교표

| 모델 / 프로토콜 | 제어 주체 및 핵심 기준 | 최적 적용 환경 및 시험 포인트 |
| :--- | :--- | :--- |
| **DAC (Discretionary)** | **데이터 소유자(Owner)** 가 ACL을 통해 임의 권한 부여 | 일반 OS 파일시스템(Windows NTFS, Linux `chmod`) — **트로이 목마나 권한 전파 통제 취약** |
| **MAC (Mandatory)** | **중앙 시스템/관리자**가 주체(Clearance)와 객체(Label) 보안 등급 비교 강제 | 국방/정보기관(BLP 기반), SELinux/AppArmor — 사용자가 소유한 파일도 임의 공유 불가 |
| **RBAC (Role-Based)** | 사용자의 **직무 역할(Role)** 에 권한 할당 | 인사 이동·신규 입사가 잦은 일반 기업 환경 — Role Explosion(역할 폭발) 관리 주의 |
| **ABAC (Attribute-Based)** | 주체·자원·환경(시간, 위치, 단말 신뢰도) **속성 조합 정책(XACML/Cedar)** | 클라우드, Zero Trust, 세분화된 동적 접근 제어(예: "근무시간 내 사내 IP에서 부서 일치 시만 허용") |
| **Rule-Based (RuBAC)** | 관리자가 설정한 **명시적 규칙 목록**(방화벽 ACL, 시간대 차단) | 네트워크 방화벽, 라우터 ACL |
| **RADIUS vs TACACS+** | **RADIUS**: UDP 1812/1813, **비밀번호만 암호화**, 인증+인가 통합 | **TACACS+**: TCP 49, **패킷 페이로드 전체 암호화**, AAA 완전 분리(네트워크 장비 관리자 명령어 단위 통제) |

### 15.2 보안 평가 · 모의해킹 · 감사 시나리오별 정답 매칭표

1. **취약점 스캔(Vulnerability Assessment) vs 모의해킹(Penetration Testing)**:
   * **취약점 스캔**: 알려진 CVE·설정 오류 목록을 자동 도구(Nessus, Qualys)로 넓고 빠르게 탐지(실제 악용은 안 함, False Positive 포함 가능).
   * **모의해킹**: 허용된 범위(Rules of Engagement) 내에서 실제 공격자처럼 **취약점을 연쇄 악용(Exploitation)해 어디까지 침투 가능한지** 비즈니스 영향을 증명.
2. **모의해킹 전 필수 선행 조건**:
   * **서면 허가(Written Authorization / Get-Out-of-Jail Card)** 및 **Rules of Engagement (RoE)** — 대상 IP, 제외 시스템, 테스트 시간, 비상 연락망, 파괴적 테스트 허용 여부를 사전에 서명 확정해야 합니다!
3. **Black Box vs White Box (Crystal Box) vs Gray Box**:
   * 외부 해커 관점의 탐지 대응력 테스트(비용/시간 소모 큼) → **Black Box**; 내부 소스코드·아키텍처 문서를 모두 받아 짧은 시간에 가장 깊이 취약점을 찾는 테스트 → **White Box**; 일반 로그인 사용자나 협력사 권한 수준만 주고 내부 권한 상승을 시험 → **Gray Box**.
4. **코드 커버리지와 보안 테스트 한계**:
   * `100% Statement Coverage`를 달성했더라도 `if (A && B)` 같은 분기 조건의 모든 참/거짓 경로가 검증되지 않으므로 **`Branch/Condition Coverage`** 가 더 엄격하며, 정적 분석(SAST) 도구는 실행 중 비즈니스 로직 결함이나 인증 우회를 못 잡으므로 **DAST/수동 코드 리뷰**를 병행해야 합니다.
5. **제3자 감사 보고서 선택**:
   * 급여/회계 아웃소싱 업체(재무 보고 내부 통제) → **SOC 1 Type II** (일반 공개 불가).
   * 클라우드 SaaS 업체의 보안·가용성·기밀성 운영 검증(NDA 체결 고객/감사인용) → **SOC 2 Type II**.
   * 웹사이트 배지처럼 대외 마케팅용 공개 요약본 → **SOC 3** (세부 통제 목록과 예외 사항 미포함).
   * 감사 대상 기간(예: 1~9월) 이후 연말 결산 시점(10~12월)까지의 공백 메우기 → **Bridge Letter (Gap Letter)** 요청.


---

## 16. 자격 증명 생명주기(IGA) · PAM/Break-Glass & 제로 트러스트 실전 디버깅 Lab (Domain 5 & 6)

### 16.1 ID 거버넌스 및 관리(IGA) 5단계 통제 & Break-Glass 계정 설계

* **Joiner → Mover → Leaver 자동화**:
  * **Joiner (신규 입사)**: HR 시스템(Workday 등) 입사 이벤트 트리거로 직무 역할(RBAC)에 맞는 최소 권한 계정 자동 프로비저닝.
  * **Mover (부서 이동/승진)**: **가장 흔한 Privilege Creep(권한 누적) 발생 지점!** 부서 이동 시 기존 부서 권한을 자동 회수(Revoke)한 뒤 새 부서 권한만 부여해야 합니다.
  * **Leaver (퇴사)**: HR 퇴사 일시 기준으로 모든 SSO/VPN/API Token 즉시 정지(`Disable`) 및 소유 데이터 이관.
* **Emergency Access (Break-Glass) 계정 보안 4원칙**:
  1. IdP/SSO 장애 시에도 로그인 가능하도록 외부 IdP와 분리된 **로컬/네이티브 비상 계정**으로 유지 (일반 일상 업무에 절대 사용 금지).
  2. 물리적 하드웨어 MFA 토큰(FIDO2 보안 키) 또는 분할 비밀번호(Split Knowledge)를 금고에 봉인 보관.
  3. Break-Glass 계정 로그인 이벤트 발생 시 **SIEM/SOC로 P1 최고 우선순위 경보 즉시 발송** 및 사후 감사 보고서 작성.
  4. 분기별 1회 이상 비밀번호 회전 및 접속 테스트 수행.

### 16.2 API / 웹 보안 자동화 스캔 시 False Positive vs False Negative 관리

* **False Negative (미탐 — 실제 취약점이 있는데 통과시킴)**: 보안상 가장 위험합니다. DAST가 로그인 세션 만료나 Multi-step 폼을 통과하지 못해 내부 페이지를 전혀 스캔하지 못할 때 대량 발생하므로, **인증된 스캔(Authenticated Scan)** 과 비즈니스 로직 수동 모의해킹으로 보완해야 합니다.
* **False Positive (오탐 — 정상 코드를 취약점으로 잘못 경보)**: 개발팀의 경보 피로(Alert Fatigue)를 유발해 보안 도구를 무시하게 만듭니다. SAST 규칙 튜닝과 컨텍스트(Sanitizer 함수 인식) 반영으로 오탐률을 낮추는 것이 DevSecOps 정착의 핵심입니다.
