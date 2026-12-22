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
