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
