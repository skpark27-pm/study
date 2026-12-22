# Domain 3 & 4: 보안 아키텍처·암호학 및 네트워크 (26%)

> **Domain 3 (13%)** 은 보안 모델(BLP/Biba/Clark-Wilson), 하드웨어 신뢰 기반(TPM/HSM), 제로 트러스트 아키텍처 및 현대·양자내성 암호학을 다룹니다. **Domain 4 (13%)** 는 OSI 7계층 기반 네트워크 방어, IPSec/TLS 프로토콜, SDN·SASE 및 무선 보안 설계를 검증합니다.

---

## 1. 공식 보안 모델 (Security Models)

보안 모델은 시스템이 기밀성과 무결성을 수학적·논리적으로 어떻게 강제하는지를 정의합니다.

| 보안 모델 | 핵심 보호 목표 | 주요 규칙 및 메커니즘 | 적용 환경 |
| :--- | :---: | :--- | :--- |
| **Bell-LaPadula (BLP)** | **기밀성 (Confidentiality)** | **Simple Security**: No Read Up (상위 등급 읽기 금지)<br>**`*`-Property (Star)**: No Write Down (하위 등급 쓰기 금지) | 군사·정부 기밀 시스템 (MLS) |
| **Biba** | **무결성 (Integrity)** | **Simple Integrity**: No Read Down (오염된 하위 데이터 읽기 금지)<br>**`*`-Integrity**: No Write Up (상위 등급 데이터 수정 금지) | 데이터 오염·변조 방지가 최우선인 시스템 |
| **Clark-Wilson** | **상용 무결성** | **Well-formed Transaction** (TP를 통해서만 CDI 접근), **직무분리(SoD)**, **Access Triple** (User-TP-CDI) | 금융·ERP·상용 회계 시스템 |
| **Brewer-Nash (Chinese Wall)** | **이해충돌 방지** | 사용자의 과거 접근 이력에 따라 경쟁사 데이터셋 접근을 **동적으로 차단** | 컨설팅·법무·투자은행 |
| **Non-Interference** | **은닉 채널 차단** | 상위 보안 등급의 행위가 하위 등급의 관측 결과에 전혀 영향을 미치지 않음 | 고보안 커널, covert channel 방어 |

> **🎯 실전/시험 함정**: BLP의 **No Write Down**은 기밀 정보를 가진 상위 주체가 낮은 등급 파일에 기밀을 써서 유출하는 것을 막기 위함이고, Biba의 **No Read Down**은 높은 무결성 주체가 신뢰할 수 없는 하위 데이터를 읽어 오염되는 것을 막기 위함입니다. 두 모델의 화살표 방향을 반대로 혼동하지 마세요!

---

## 2. 시스템 아키텍처, 신뢰 컴퓨팅 및 제로 트러스트

### 보안 커널과 신뢰 기반 (TCB & Reference Monitor)
- **TCB (Trusted Computing Base)**: 보안 정책을 강제하는 하드웨어·펌웨어·소프트웨어의 총합. TCB 내부 구성요소 결함은 전체 시스템 보안 붕괴로 이어짐.
- **Reference Monitor (참조 모니터)**: 주체(Subject)의 객체(Object) 접근을 중재하는 추상적 개념이며, 실제 구현체가 **Security Kernel**입니다. 반드시 ① **Tamperproof (변조 불가)**, ② **Always Invoked (항상 호출/우회 불가)**, ③ **Small Enough to Verify (검증 가능할 만큼 작음)** 3가지 요건을 충족해야 합니다.
- **TPM vs HSM**: **TPM(Trusted Platform Module)** 은 마더보드에 장착된 칩으로 부팅 무결성 측정(Measured Boot)·BitLocker 키 보관에 쓰이며, **HSM(Hardware Security Module)** 은 고성능 키 생성·암호화 가속 및 FIPS 140-3 Level 3/4 물리적 변조 방지(Tamper-responsive)를 제공하는 전용 장비입니다.

### 제로 트러스트 아키텍처 (Zero Trust, NIST SP 800-207)
- **핵심 원칙**: 네트워크 위치(내부망/VPN)에 따른 암묵적 신뢰(Implicit Trust)를 제거하고, 매 요청마다 **신원·디바이스 상태·컨텍스트**를 검증하여 최소 권한(Least Privilege)만 동적으로 부여.
- **아키텍처 구성**: **Control Plane**의 **PDP(Policy Decision Point: Policy Engine + Policy Administrator)** 가 접근 여부를 결정하면, **Data Plane**의 **PEP(Policy Enforcement Point)** 가 실제 트래픽 연결을 허용/차단합니다.

---

## 3. 현대 암호학, PKI 및 양자내성암호 (PQC)

| 구분 | 대칭키 암호 (Symmetric) | 비대칭키 암호 (Asymmetric) | 해시 함수 (Hash) |
| :--- | :--- | :--- | :--- |
| **키 구조** | 송수신자 동일 **공유 비밀키 1개** | 공개키(Public) + 개인키(Private) 쌍 | 키 없음 (단방향 압축) |
| **대표 알고리즘** | **AES (128/192/256)**, ChaCha20, 3DES(폐기) | **RSA**, **ECC (ECDSA/ECDH)**, Diffie-Hellman | **SHA-256 / SHA-3** (MD5/SHA-1 폐기) |
| **제공 보안 속성** | **기밀성** (매우 빠름, 대용량 데이터) | 기밀성, **인증, 부인방지** (느림, 키 교환/서명) | **무결성** (충돌 저항성, 역상 저항성) |
| **키 개수 (n명)** | $n(n-1)/2$ (키 배포·관리 난이도 높음) | $2n$ (키 관리 확장성 우수) | 해당 없음 |

### 전자서명(Digital Signature) vs HMAC
```text
[전자서명 (Digital Signature)]
  송신자: Hash(메시지) → 송신자의 개인키(Private Key)로 암호화 = 서명값
  수신자: 송신자의 공개키(Public Key)로 복호화 == Hash(수신 메시지) 검증
  보장 속성: 무결성 + 송신자 인증 + 부인방지(Non-repudiation) ✅

[HMAC (Hash-based Message Authentication Code)]
  송신자 & 수신자: 동일한 공유 비밀키(Shared Secret)로 Hash(Key + 메시지) 생성/비교
  보장 속성: 무결성 + 인증 (단, 키를 양쪽이 공유하므로 부인방지 불가 ❌)
```

### PKI 인증서 검증 및 양자내성암호 (PQC)
- **인증서 폐기 확인**: **CRL(Certificate Revocation List)** 은 주기적 다운로드 방식으로 지연 및 대역폭 문제가 있으며, **OCSP(Online Certificate Status Protocol)** 는 실시간 상태 조회가 가능하고, **OCSP Stapling**은 웹 서버가 CA 응답을 캐싱해 TLS 핸드셰이크 시 직접 전달해 프라이버시와 속도를 개선합니다.
- **양자내성암호 (PQC)**: 양자 컴퓨터의 **쇼어 알고리즘(Shor's Algorithm)** 은 소인수분해(RSA)·이산대수(ECC/DH)를 다항 시간에 해독하고, **그로버 알고리즘(Grover's Algorithm)** 은 대칭키(AES) 탐색 강도를 절반($2^{256} \to 2^{128}$)으로 줄입니다. 따라서 대칭키는 **AES-256**으로 키 길이를 2배 늘려 방어하고, 비대칭키는 **NIST FIPS 203 (ML-KEM)**, **FIPS 204 (ML-DSA)** 같은 격자 기반 PQC로 전환해야 합니다.

> **🎯 실전/시험 함정**: "하이브리드 암호화(TLS 등)에서 대용량 세션 데이터를 암호화하는 것은 무엇인가?" → **대칭키(AES-GCM 등)** 입니다. 비대칭키는 대칭 세션키를 안전하게 교환(Key Exchange)하거나 인증·전자서명에만 사용됩니다.

---

## 4. 네트워크 보안 아키텍처 및 프로토콜 (Domain 4)

### IPSec: ESP vs AH 및 Transport vs Tunnel 모드
| 비교 항목 | **AH (Authentication Header, IP 프로토콜 51)** | **ESP (Encapsulating Security Payload, IP 프로토콜 50)** |
| :--- | :--- | :--- |
| **기밀성 (암호화)** | **미제공 ❌** | **제공 ✅ (AES 등)** |
| **무결성 / 인증** | IP 헤더 전체 포함 보호 | 페이로드(+ESP 헤더) 보호 (외부 IP 헤더 미포함) |
| **NAT 통과 (NAT-T)** | **불가 ❌** (NAT가 IP 헤더를 변조하면 무결성 깨짐) | **가능 ✅** (UDP 4500 캡슐화 지원) |

- **Transport Mode**: IP 페이로드만 보호 (종단 간 Host-to-Host 통신).
- **Tunnel Mode**: 원본 IP 패킷 전체를 암호화하고 새 IP 헤더를 부착 (Site-to-Site VPN 게이트웨이 간 통신에 사용).

### 현대 네트워크 보안: SDN, SASE, 무선 보안
- **SDN (Software-Defined Networking)**: 네트워크의 **Control Plane(제어 평면)** 과 **Data Plane(데이터 평면)** 을 분리하여 중앙 컨트롤러가 프로그래밍 방식으로 트래픽을 제어·격리합니다. (단, 중앙 컨트롤러가 **단일 장애점(SPOF)** 및 최우선 공격 표적이 되므로 다중화·강력한 인증 필수).
- **SASE (Secure Access Service Edge)**: SD-WAN(네트워킹)과 클라우드 보안 스택(SWG, CASB, FWaaS, ZTNA)을 엣지 클라우드에서 통합 제공하는 아키텍처입니다.
- **무선 보안 (WPA3)**: WPA2의 KRACK(키 재설치 공격) 및 오프라인 사전 공격 취약점을 해결하기 위해 **SAE(Simultaneous Authentication of Equals, Dragonfly 핸드셰이크)** 를 도입하여 **완전 순방향 비밀성(PFS)** 을 제공합니다. 엔터프라이즈 환경에서는 여전히 **802.1X / EAP-TLS** 기반 인증서 인증이 표준입니다.


---

## 6. 실전 CISSP 보안 아키텍처 & 엔지니어링 심화: 암호화·네트워크·IAM 트랩 총정리

### 6.1 Kerberos vs SAML 2.0 vs OAuth 2.0 vs OIDC 실전 비교
| 프로토콜 | 토큰 포맷 / 포트 | 핵심 역할 | 시험 오답 함정 |
| :--- | :--- | :--- | :--- |
| **Kerberos** | 대칭키 티켓 (TCP/UDP **88**) | 사내 Active Directory SSO (AS → TGT → TGS → Service Ticket) | KDC(Key Distribution Center) 단일 장애점 & **5분 이내 NTP 시간 동기화 필수** |
| **SAML 2.0** | **XML** Assertion (HTTPS) | 엔터프라이즈 B2B 웹 페더레이션 (IdP ↔ SP) | 모바일/SPA 앱보다 웹 브라우저 SSO에 최적화 |
| **OAuth 2.0** | Bearer Token (JSON/Opaque) | **인가(Authorization)** 프레임워크 (API 접근 권한 위임) | OAuth 2.0 단독으로는 사용자 신원(Authentication)을 검증하지 못함 |
| **OIDC** | **JWT** ID Token (OAuth 2.0 확장) | **인증(Authentication)** + 인가 (모바일/SPA/클라우드 표준) | `id_token` 서명(JWS) 검증 필수! |

### 6.2 보안 모델(Bell-LaPadula vs Biba vs Clark-Wilson vs Brewer-Nash)
- **Bell-LaPadula (기밀성 — 군사 보안)**: *Simple Security Property* (**No Read Up**) + *\*-Property* (**No Write Down**) → 상위 기밀 유출 차단.
- **Biba (무결성 — 데이터 변조 방지)**: *Simple Integrity Axiom* (**No Read Down**) + *\*-Integrity Axiom* (**No Write Up**) → 신뢰도 낮은 입력 오염 차단.
- **Clark-Wilson (상업 무결성)**: 잘 정의된 트랜잭션(Well-Formed Transactions) + **직무 분리(Separation of Duties)**.
- **Brewer-Nash (Chinese Wall)**: 이해상충(Conflict of Interest) 방지 — A은행 데이터를 열람한 컨설턴트는 경쟁사 B은행 데이터 접근 즉시 차단.


---

## 6. 실전 CISSP 8대 도메인 핵심 심화: 위험 관리 · 자산 보안 · IAM · 소프트웨어 보안

### 6.1 CISSP 8대 도메인 시험 핵심 결정 원칙 8선
1. **인명 안전(Human Life & Safety) 최우선**: 어떤 자산·데이터·가용성보다 사람의 생명과 안전이 항상 1순위입니다.
2. **비즈니스 정렬(Business Alignment)**: 보안 통제의 비용은 보호하려는 자산의 가치(ALE)를 절대 초과할 수 없습니다(Cost-Benefit Analysis).
3. **데이터 분류 & 소유권**: **Data Owner** (임원/사업부장)가 분류 등급(Top Secret / Confidential / Public)을 결정하고, **Data Custodian** (IT/보안팀)이 백업·암호화·접근통제를 구현합니다.
4. **Due Care vs Due Diligence**: **Due Diligence** 는 위험을 조사·평가·정책 수립하는 것(Thinking/Planning), **Due Care** 는 그 정책을 실제로 이행·패치·유지하는 것(Doing/Acting)입니다.
5. **물리적 보안**: **CPTED** (조명, 조경, 울타리), **Dry Pipe** vs **Pre-Action** 스프링클러(서버실은 오작동 방지를 위해 **Pre-Action** 또는 **Clean Agent FM-200/Inergen** 가스 소화기 사용!).
6. **소프트웨어 보안 (SDLC)**: 입력값 검증(Allowlist 우선), 파라미터화 쿼리(Prepared Statements — SQLi 근본 방어), 메모리 안전(ASLR, DEP/NX, Bounds Checking — Buffer Overflow 방어).
7. **가상화 & 클라우드 보안**: VM Escape 방어, 컨테이너 이미지 서명·최소 권한, **CASB** (Shadow IT 탐지 & DLP).
8. **보안 거버넌스 문서 계층**: **Policy** (경영진 고수준 의무) → **Standard** (구체적 기술 기준, 예: AES-256) → **Procedure** (단계별 실행 매뉴얼) → **Baseline** (최소 보안 설정) → **Guideline** (권고 사항, 선택적).
