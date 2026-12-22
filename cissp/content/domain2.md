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

---

## 7. 보안 모델 수학적 심화 및 아키텍처 상태 머신 (Domain 3)

### 7.1 상태 머신·정보 흐름·접근 행렬 기반 보안 모델
기존 BLP·Biba 외에도 CISSP 아키텍처 영역에서는 시스템 상태 전이와 권한 위임의 수학적 안전성을 검증하는 기초 모델들이 출제됩니다.

| 보안 모델 | 핵심 개념 및 원리 | 시험 출제 키워드 및 특징 |
| :--- | :--- | :--- |
| **State Machine Model** | 시스템이 항상 **안전한 초기 상태(Secure Initial State)** 에서 시작해 인가된 상태 전이만 허용 | 모든 보안 모델(BLP, Biba 등)의 수학적 토대 |
| **Information Flow Model** | 상태가 아닌 **정보의 흐름(Flow) 방향**을 통제하여 허용되지 않은 하위·측면 유출 차단 | **Covert Channel(은닉 채널)** 분석 및 컴파일러/OS 흐름 검증 |
| **Take-Grant Protection Model** | 주체와 객체 간의 권한을 방향성 그래프(Directed Graph)로 모델링 (`Take`, `Grant`, `Create`, `Remove`) | 특정 주체가 타 주체의 권한을 합법적/비합법적으로 획득할 수 있는지 증명 |
| **Graham-Denning Model** | 접근 행렬(Access Control Matrix)에서 주체·객체를 생성/삭제하고 권한을 부여/회수하는 **8가지 기본 보호 연산** 정의 | Create/Delete Object, Create/Delete Subject, Read/Grant/Delete/Transfer Access Right |
| **Harrison-Ruzzo-Ullman (HRU)** | 접근 행렬(ACM) 상태 변화가 보안 정책을 위반하지 않는지 **튜링 머신으로 안전성 검증** | 임의의 일반 시스템에서 보안 안전성 판별은 **비결정적(Undecidable)** 임을 증명 |

### 7.2 BLP·Biba·Clark-Wilson 심화 메커니즘
- **Tranquility Principle (평온 원칙)**: BLP 모델에서 객체나 주체의 보안 등급이 실행 도중에 임의로 변경되지 않는다는 원칙입니다.
  - **Strong Tranquility**: 시스템 가동 중 보안 레이블 변경을 절대 허용하지 않음.
  - **Weak Tranquility**: 보안 정책을 위반하지 않는 범위 내에서만 레이블 상향/변경(예: 최소 권한 원칙에 따른 일시적 등급 조정)을 허용.
- **Clark-Wilson 4대 핵심 구성요소**:
  1. **CDI (Constrained Data Item)**: 무결성 보호가 필수적인 데이터 (예: 은행 원장 계좌 잔액).
  2. **UDI (Unconstrained Data Item)**: 외부에서 들어오는 검증되지 않은 입력 데이터 (예: 사용자 웹 요청).
  3. **IVP (Integrity Verification Procedure)**: 시스템 내 모든 CDI가 유효한 무결성 상태인지 주기적으로 검증하는 절차 (예: 회계 대사 감사).
  4. **TP (Transformation Procedure)**: UDI를 검증해 CDI로 변환하거나 CDI를 안전한 상태로 전이시키는 **유일하게 인가된 프로그램(Well-formed Transaction)**.

### 7.3 제로 트러스트 아키텍처 (NIST SP 800-207) 심화
- **ZTA 7대 핵심 교리 (Tenets)** 요약: ① 모든 데이터·컴퓨팅 서비스는 리소스, ② 네트워크 위치와 무관하게 모든 통신 보호, ③ 기업 리소스 접근은 **세션 단위(Per-session)** 부여, ④ 접근은 **동적 정책(신원·단말 상태·행위)** 으로 결정, ⑤ 모든 자산의 무결성·보안 태세 지속 모니터링, ⑥ 모든 인증·인가는 엄격하고 동적임, ⑦ 자산·네트워크 상태 정보를 최대한 수집해 보안 태세 개선.
- **ZTA 배포 접근 방식 3가지**:
  1. **Device Agent / Gateway Model**: 엔드포인트 에이전트(PEP)가 기기 상태를 보고하고 게이트웨이(PEP)가 트래픽 중계.
  2. **Enclave-based Model**: 마이크로서비스나 레거시 앱 묶음(Enclave) 앞단에 게이트웨이 PEP 배치.
  3. **Resource Portal Model**: 웹 포털 형태의 PEP를 통해 인증된 사용자에게만 백엔드 리소스 프록시 제공(에이전트리스 환경 유리).

---

## 8. CPU·메모리 하드웨어 보안 및 신뢰 실행 환경

### 8.1 x86 Protection Rings 및 메모리 보호 기법
현대 CPU는 권한 수준을 동심원 계층(**Ring 0 ~ Ring 3**)으로 분리하여 사용자 애플리케이션이 커널이나 하드웨어를 직접 침해하지 못하게 막습니다.

```text
Ring -1 : Hypervisor (VMX Root Mode — VT-x / AMD-V 가상화 계층)
Ring  0 : OS Kernel (Supervisor Mode — 하드웨어·메모리 직접 제어, Security Kernel)
Ring  1 : Device Drivers (현대 OS 대부분 Ring 0에 통합)
Ring  2 : Device Drivers (I/O 특권)
Ring  3 : User Applications (User Mode — 시스템 콜을 통해서만 커널 서비스 요청)
```

- **하드웨어·OS 메모리 보호 방어선**:
  - **DEP / NX (No-Execute Bit)**: 데이터 영역(Stack, Heap)에 저장된 페이로드가 CPU에서 코드로 실행되지 못하게 하드웨어 차원에서 차단 (코드 인젝션/버퍼 오버플로우 실행 방어).
  - **ASLR (Address Space Layout Randomization)**: 프로세스 실행 시 스택·힙·라이브러리 메모리 주소를 무작위로 배치하여 공격자의 Return Address 예측 차단.
  - **Stack Canary**: 반환 주소(Return Address) 직전에 무작위 값을 삽입하고 함수 종료 시 변조 여부를 검사해 스택 버퍼 오버플로우 탐지.
  - **SMEP / SMAP**: 커널 모드(Ring 0)가 실수로 또는 악의적으로 유저 공간(Ring 3)의 코드를 실행(SMEP)하거나 데이터에 접근(SMAP)하는 것을 CPU가 하드웨어적으로 차단.

### 8.2 부채널 공격 (Side-Channel Attacks) 및 투기 실행 취약점
알고리즘의 수학적 결함이 아니라 **하드웨어 구현 과정에서 누출되는 물리적·시간적 부수 정보**를 악용하는 공격입니다.
- **Spectre (투기 실행 및 분기 예측 악용)**: CPU가 조건문(`if`) 결과를 기다리지 않고 분기를 미리 예측 실행(Speculative Execution)할 때, 잘못 예측해 폐기된 명령어가 **CPU L1/L2 캐시 상태에 흔적을 남기는 현상**을 캐시 타이밍 공격(Flush+Reload)으로 읽어 프로세스 간 메모리를 탈취합니다.
- **Meltdown (비순차 실행 권한 우회)**: 비순차 실행(Out-of-Order Execution) 중 유저 프로세스(Ring 3)가 커널 메모리(Ring 0)를 읽을 때 권한 예외가 발생하기 직전까지 데이터를 캐시에 로드하는 현상을 악용합니다. (OS 페이지 테이블 분리 **KPTI** 및 마이크로코드 패치로 완화).
- **전력/전자기/음향/타이밍 부채널**: **SPA (단순 전력 분석)** 및 **DPA (차분 전력 분석)** 는 스마트카드·IoT 칩의 암호 연산 시 소비 전력 파형으로 비밀키 비트를 추출하며, **TEMPEST** 는 모니터·케이블의 전자파 방출을 원격 수신합니다(대책: **패러데이 케이지**, 차폐 케이블, 상수 시간 Constant-Time 연산 구현).

### 8.3 TPM 2.0 vs HSM (FIPS 140-3 Level 1–4) & 은닉 채널
- **TPM 2.0 (Trusted Platform Module)**: 마더보드 납땜 칩(또는 펌웨어 fTPM). **PCR (Platform Configuration Registers)** 에 부팅 단계(UEFI → 부트로더 → OS 커널) 해시를 순차 확장(Extend)하여 **Measured Boot**를 수행하고, 특정 PCR 상태에서만 키를 복호화하는 **Sealing(봉인)** 및 원격 서버에 무결성을 증명하는 **Remote Attestation**을 지원합니다.
- **FIPS 140-3 (HSM 암호 모듈 물리 보안 4등급)**:
  - **Level 1**: 기본 보안 요건, 물리적 변조 방지 없음 (상용 PC 소프트웨어 암호 모듈 포함).
  - **Level 2**: **Tamper-evident** (변조 증거 — 개봉 시 흔적이 남는 봉인/코팅) 및 역할 기반 인증(Role-based Auth).
  - **Level 3**: **Tamper-resistant & Tamper-detecting** (변조 저항 및 감지 시 **즉시 비밀키 영구 소거 Zeroization**), 신원 기반 인증(Identity-based Auth). 엔터프라이즈 CA Root 키·결제 HSM 표준.
  - **Level 4**: **Tamper-responsive** (물리적 침투·극한 온도/전압 공격 감지 시 전 방위 보호막 파괴 및 **즉각 완전 키 소거**). 최고 보안 환경.
- **Covert Channel (은닉 채널)**: 보안 정책상 통신이 금지된 두 프로세스가 정상 채널이 아닌 비정상 경로로 정보를 몰래 전달하는 수단입니다.
  - **Covert Storage Channel**: 공유 디스크 용량, 파일 잠금 여부, 임시 파일명 등 공유 자원의 **상태 변화**를 이용해 비트 전송.
  - **Covert Timing Channel**: CPU 점유율 조절, 패킷 전송 지연 등 **시간/속도 변조**를 이용해 비트 전송 (방어: **Non-Interference 모델**, 시간 노이즈 삽입, 대역폭 제한).

---

## 9. 응용 암호학 심화: 운용 모드, 키 교환, PKI & PQC

### 9.1 대칭 블록 암호 운용 모드 (Block Cipher Modes)
| 운용 모드 | 동작 방식 및 병렬성 | 보안성 및 핵심 시험 함정 |
| :--- | :--- | :--- |
| **ECB** (Electronic Codebook) | 각 평문 블록을 **독립적으로** 동일 키로 암호화 (병렬 O) | **동일 평문 → 동일 암호문!** 이미지 패턴이 그대로 노출됨(ECB Penguin). **기밀 데이터 암호화 절대 금지 ❌** |
| **CBC** (Cipher Block Chaining) | 이전 암호문 블록과 XOR 후 암호화 (첫 블록은 **IV** 사용) | 암호화는 순차적(병렬 X), 복호화는 병렬 O. 패딩 필요 → **Padding Oracle Attack** 주의, IV 매번 랜덤 필수 |
| **CTR** (Counter Mode) | Nonce+Counter 값을 암호화해 키스트림 생성 후 평문과 XOR | **블록 암호를 스트림 암호처럼 동작**시킴(패딩 불필요, 암·복호화 모두 병렬 고속 처리). **Nonce+키 재사용 시 치명적 해독 ❌** |
| **GCM** (Galois/Counter Mode) | CTR 모드 암호화 + **GMAC 무결성/인증 태그 동시 생성** | **AEAD (Authenticated Encryption with Associated Data)** 표준. 기밀성+무결성+인증 동시 보장 (TLS 1.3 필수) |

### 9.2 비대칭키 강도 비교, ECDHE 순방향 비밀성 & PKI 생명주기
- **동등 보안 강도(NIST SP 800-57) 매핑**:
  - **112-bit 강도**: RSA-2048 ≈ ECC-224
  - **128-bit 강도 (현재 표준)**: **AES-128 ≈ RSA-3072 ≈ ECC-256** (ECC가 키 길이가 훨씬 짧아 모바일·IoT 성능 압도적 우위!)
  - **256-bit 강도 (양자 대비)**: **AES-256 ≈ RSA-15360 ≈ ECC-512**
- **Perfect Forward Secrecy (PFS, 완전 순방향 비밀성)**:
  - 정적 RSA 키 교환에서는 서버의 장기 개인키가 나중에 유출되면 과거에 캡처해 둔 모든 TLS 트래픽이 복호화됩니다.
  - 반면 **DHE / ECDHE (Ephemeral Diffie-Hellman)** 는 매 세션마다 **일회용(Ephemeral) 키 쌍**을 생성해 세션키를 합의한 뒤 즉시 파기하므로, 서버의 장기 개인키가 향후 유출되더라도 과거 세션 트래픽을 절대 복호화할 수 없습니다.
- **PKI 키 복구 및 신뢰 모델**:
  - **Key Escrow (키 임탁)**: 법적 수사나 감사 목적을 위해 제3자(또는 내부 다수 관리자 Split Knowledge)에게 복호화 키 사본을 위탁 보관.
  - **Key Recovery (키 백업/복구)**: 직원의 퇴사나 키 분실 시 **기밀성(Confidentiality) 암호화 키**는 복구 가능하도록 백업해야 하나, **전자서명용 개인키(Non-repudiation)는 절대 백업/공유해서는 안 됩니다** (타인이 대신 서명 가능해져 부인방지가 깨짐!).
  - **S/MIME vs PGP**: **S/MIME**은 X.509 중앙집중형 **계층적 PKI (CA)** 신뢰 모델을 따르고, **PGP/OpenPGP**는 중앙 CA 없이 사용자들이 서로의 키에 서명해 신뢰를 형성하는 분산형 **Web of Trust** 모델을 따릅니다.
- **NIST PQC 표준 (2024 확정)**: **FIPS 203 (ML-KEM / Kyber)** — 키 캡슐화(키 교환 대체), **FIPS 204 (ML-DSA / Dilithium)** — 격자 기반 전자서명, **FIPS 205 (SLH-DSA / SPHINCS+)** — 해시 기반 무상태 전자서명. **Crypto-Agility(암호 민첩성)** 를 통해 알고리즘 교체가 용이한 아키텍처를 설계해야 합니다.

---

## 10. OSI 7계층 네트워크 보안 프로토콜 및 물리적 보안 심화

### 10.1 IKEv1/v2 & TLS 1.3 프로토콜 메커니즘
- **IPsec IKE (Internet Key Exchange)**:
  - **Phase 1 (ISAKMP SA 구축)**: 양단 게이트웨이 상호 인증 및 제어 채널 보호. IKEv1에서는 **Main Mode (6메시지, 신원 보호)** 와 **Aggressive Mode (3메시지, PSK 해시 노출 위험 ❌)** 로 나뉩니다.
  - **Phase 2 (IPsec SA 구축 — Quick Mode)**: 실제 데이터 암호화용 대칭키 및 ESP/AH 파라미터 협상.
  - **IKEv2**: Phase 구분을 단순화하여 **4개 메시지만으로 SA 구축**, 기본 NAT-T 및 모바일 로밍(**MOBIKE**), EAP 인증을 네이티브 지원합니다.
- **TLS 1.3 (RFC 8446) 혁신 사항**:
  - 핸드셰이크를 기존 TLS 1.2의 2-RTT에서 **1-RTT**로 단축하고, 재방문 세션에 한해 **0-RTT (Early Data)** 지원 (**주의: 0-RTT 데이터는 Replay Attack에 취약하므로 멱등성 없는 결제·상태 변경 API에는 금지!**).
  - 취약한 RSA 정적 키 전송, CBC 모드, RC4, MD5, SHA-1, 압축(CRIME 방어)을 완전 제거하고 **ECDHE(PFS) + AEAD(AES-GCM/ChaCha20-Poly1305)** 만 허용합니다.

### 10.2 L2~L7 네트워크 공격과 정밀 방어 매트릭스
| 계층 / 프로토콜 | 대표 공격 기법 | 원리 및 핵심 방어 대책 |
| :--- | :--- | :--- |
| **L2 VLAN Hopping** | **Switch Spoofing** / **Double Tagging** | 미사용 포트에 **DTP(Dynamic Trunking Protocol) 비활성화(`switchport mode access`)**, **Native VLAN을 미사용 VLAN으로 변경** 및 전용 트렁크 격리 |
| **L2 ARP / DHCP** | **ARP Spoofing (MITM)** / **Rogue DHCP** | 신뢰 포트만 DHCP 응답 허용(**DHCP Snooping**), 그 바인딩 테이블 기반으로 비정상 ARP 패킷 드롭(**DAI: Dynamic ARP Inspection**) |
| **L7 DNS** | **DNS Cache Poisoning** | **DNSSEC** 도입 — **RRSIG**(레코드 서명), **DNSKEY**(공개키), **DS**(상위 존 위임 서명)로 응답 무결성·출처 검증 (**주의: DNSSEC은 기밀성/암호화 미제공 → 기밀성은 DoT/DoH 필수!**) |
| **L7 BGP** | **BGP Route Hijacking** | **RPKI (Resource Public Key Infrastructure)** 의 **ROA (Route Origin Authorization)** 를 통해 AS 번호와 IP 프리픽스 소유권을 암호학적으로 검증해 비인가 경로 차단 |

### 10.3 물리적 보안 (CPTED, 화재 진압 & 전산실 환경 통제)
- **CPTED (Crime Prevention Through Environmental Design)**: 물리적 환경 설계로 범죄를 사전에 억제하는 원칙 — ① **자연적 감시**(충분한 조명, 낮은 관목, 유리벽), ② **자연적 접근통제**(단일 진입로, 울타리, 볼라드), ③ **영역성 강화**(경계 표지판, 출입구 구분).
- **화재 등급 및 소화 약제 (인명 안전 1순위!)**:
  - **Class A** (일반 가연물: 종이·목재 → 물/포말), **Class B** (인화성 액체·유류 → CO2·분말·청정약제), **Class C** (통전 전기/전산 장비 → 비전도성 약제 **FM-200 / Novec 1230 / Inergen**), **Class D** (가연성 금속 마그네슘 등 → 특수 건식 분말, 물 접촉 시 폭발!), **Class K** (주방 식용유 → 습식 화학 약제).
  - **Halon 1301**은 오존층 파괴 물질(몬트리올 의정서)로 신규 제조가 금지되었으며, **CO2**는 산소를 제거해 **인명 질식사**를 유발하므로 유인 전산실 사용이 엄금됩니다.
  - **스프링클러 4종**: **Wet Pipe**(항상 물 충전, 일반 사무실) / **Dry Pipe**(압축 공기 충전, 동파 우려 창고) / **Deluge**(개방형 헤드, 일제 대량 방수, 전산실 부적합) / **Pre-action**(연기·열 감지기 + 헤드 퓨즈 용융의 2단계 작동으로 **오작동 침수 방어 → 전산실 표준!**).
- **HVAC 및 전산실 환경 기준 (ASHRAE)**:
  - 적정 온도 **18~27°C (64~80°F)**, 적정 상대습도 **40~60%**.
  - **저습(<40%)** → **정전기(ESD)** 발생으로 전자회로 파괴 / **고습(>60%)** → 금속 **부식(Corrosion)** 및 결로 단락 유발.
  - **양압 환기(Positive Pressure)** 로 외부 먼지·유독 연기 유입을 차단하고, **Hot Aisle / Cold Aisle Containment** 로 냉각 효율을 극대화합니다.
  - **Tailgating vs Piggybacking**: **Tailgating**은 앞사람이 출입문을 닫기 전 몰래 따라 들어가는 행위(앞사람 인지 X), **Piggybacking**은 앞사람의 호의·묵인 하에 함께 출입하는 행위(앞사람 인지 O). **Mantrap (이중 출입문)** 과 턴스타일(Turnstile)로 물리적 차단.

---

## 11. 🎯 실전/시험 함정: Domain 3 & 4 고난도 함정 10선

1. **BLP vs Biba 화살표 방향**: 기밀성(BLP)은 **"No Read Up, No Write Down"**, 무결성(Biba)은 **"No Read Down, No Write Up"** 입니다. BLP에서 하위 주체가 상위 등급으로 데이터를 쓰는 것(Write Up, 예: 로그 적재)은 **허용**됩니다!
2. **Clark-Wilson 핵심 키워드**: 시험 지문에 **"Well-formed Transaction"**, **"CDI/UDI"**, **"Access Triple (Subject-TP-CDI)"** 이 나오면 무조건 **Clark-Wilson**입니다.
3. **Reference Monitor 3대 요건**: ① Tamperproof(변조 불가), ② Always Invoked(항상 호출/우회 불가), ③ Small enough to verify(검증 가능할 만큼 작음) — "성능이 가장 빠름"이나 "오픈소스임"은 요건이 아닙니다.
4. **전자서명용 개인키 백업 금지**: 기밀성 복호화 개인키는 가용성을 위해 Key Escrow/백업이 필요하지만, **부인방지(Non-repudiation)용 서명 개인키는 절대 제3자에게 백업·임탁하면 안 됩니다.**
5. **ECB 모드 함정**: AES-256을 사용하더라도 운용 모드가 **ECB**이면 동일 평문 블록이 동일 암호문으로 변환되어 데이터 패턴이 노출됩니다. 기밀성과 무결성이 동시에 필요하면 **AES-GCM**이 정답입니다.
6. **IPsec과 NAT 충돌**: **AH (Protocol 51)** 는 IP 헤더까지 무결성 해시에 포함하므로 NAT 라우터를 통과하면 패킷이 폐기됩니다. NAT 환경이나 기밀성이 필요하면 **ESP (Protocol 50) + NAT-T (UDP 4500)** 를 사용하세요.
7. **DNSSEC의 한계**: DNSSEC은 DNS 응답의 위변조(Cache Poisoning)를 막는 **무결성과 출처 인증**만 제공하며, DNS 질의 내용의 **기밀성(암호화)은 제공하지 않습니다** (암호화는 DoT/DoH 필요).
8. **0-RTT Early Data 위험**: TLS 1.3의 0-RTT는 연결 속도를 극대화하지만 **재전송 공격(Replay Attack)** 에 노출되므로 민감한 금융 거래나 상태 변경 요청에는 비활성화해야 합니다.
9. **유인 전산실 화재 진압**: 사람이 상주하는 전산실 Class C 화재에 **CO2**나 **Wet Pipe 스프링클러**를 선택하면 오답입니다(**인명 질식 / 누전·침수**). **Pre-action 스프링클러 + 청정 소화 약제(FM-200 / Novec 1230)** 가 정답입니다.
10. **전산실 습도 문제**: 서버실 상대습도가 **20% 이하로 너무 낮아졌을 때** 발생하는 가장 직접적인 물리적 위협은 부식이 아니라 **정전기 방전(ESD: Electrostatic Discharge)** 에 의한 장비 손상입니다.


---

## 12. 공식 보안 모델 심화 Lab: Take-Grant · Noninterference · Covert Channel 탐지

Domain 3에서는 Bell-LaPadula/Biba/Clark-Wilson 외에도 **정보 흐름(Information Flow)과 은닉 채널(Covert Channel)** 을 다루는 모델들이 고난도 문제로 출제됩니다.

### 12.1 확장 보안 모델 비교 및 은닉 채널(Covert Channel) 방어

| 모델 / 개념 | 핵심 메커니즘 | 차단 대상 및 실전 의미 |
| :--- | :--- | :--- |
| **Take-Grant Protection Model** | 방향 그래프(Subject/Object 노드)와 4대 연산(`Take`, `Grant`, `Create`, `Remove`)으로 권한 전파 가능성을 수학적으로 증명 | "특정 사용자가 최종적으로 민감 파일에 접근할 수 있는가?"를 그래프로 검증 (DAC 권한 위임 분석) |
| **State Machine Model** | 시스템이 항상 **안전한 초기 상태**에서 시작해 모든 상태 전이(State Transition) 후에도 보안 불변성 유지 | BLP, Biba 등 다수 공식 모델의 이론적 토대 |
| **Noninterference Model** | 상위 보안 등급(High) 주체의 행동이 하위 보안 등급(Low) 주체가 관측하는 출력에 **전혀 영향을 주지 못하도록** 보장 | 상위 프로세스의 CPU 점유율/디스크 응답 시간 변화를 통해 비밀 비트를 유출하는 **Covert Timing Channel** 차단 |
| **Information Flow Model** | 객체 간 모든 정보 이동 방향이 Lattice(격자) 보안 등급 질서($L_1 \le L_2$)를 따르도록 강제 | 변수 할당, 조건 분기(Implicit Flow)를 통한 비밀 유출 방지 |
| **Covert Storage vs Timing Channel** | **Storage**: 공유 파일 잠금/임시 파일명/디스크 잔여 공간 등 저장 상태를 변조해 신호 전달<br>**Timing**: CPU 캐시 충돌·응답 지연 시간·패킷 간격 변조로 0/1 신호 전달 | 시스템 감사(Audit) 강화, 공유 자원 격리, 인위적 노이즈(Jitter) 주입 및 대역폭 제한(Bandwidth Limiting)으로 실용적 전송 차단 |

---

## 13. 클라우드 · 가상화 · 컨테이너 · OT/ICS/SCADA & 하드웨어 신뢰 부팅 아키텍처 (Domain 3)

### 13.1 가상화(Hypervisor) & 하드웨어 신뢰 루트(Root of Trust)

* **Type 1 (Bare-Metal) vs Type 2 (Hosted) Hypervisor**: Type 1(ESXi, KVM, Xen, Hyper-V)은 하드웨어 위에서 직접 실행되어 공격 표면이 작고 엔터프라이즈 격리에 적합합니다. Type 2는 호스트 OS 위에 설치되어 호스트 OS 취약점이 게스트로 전이될 위험이 큽니다.
* **VM Escape 방어**: 게스트 VM이 하이퍼바이저 취약점을 악용해 호스트나 다른 VM으로 탈출하는 공격을 막으려면 공유 폴더·클립보드 비활성화, vMotion/관리 네트워크 물리·VLAN 격리, 최신 하이퍼바이저 패치가 필수입니다.
* **Measured Boot & Remote Attestation**: UEFI **Secure Boot**가 서명되지 않은 부트로더 실행을 차단한다면, **Measured Boot**는 각 부팅 단계(BIOS → Bootloader → Kernel)의 해시를 **TPM PCR(Platform Configuration Register)** 에 기록하여, 추후 네트워크 접속 시 단말이 변조되지 않았음을 원격 검증(Remote Attestation)합니다.

### 13.2 OT / ICS / SCADA 보안과 Purdue Model 계층 방어

전력망·제조 공장·수처리 시설 같은 **OT(Operational Technology)** 환경은 IT와 보안 우선순위가 정반대입니다!
* **IT vs OT 최우선 순위**: 기업 IT는 **CIA(기밀성 우선)** 이지만, 산업 제어 시스템(ICS/SCADA)은 설비 폭발·정전·인명 피해 방지를 위해 **AIC(가용성 · 무결성 최우선, 기밀성은 후순위)** 입니다!
* **Purdue Model 망분리**:
  * **Level 0~2 (Cell/Area Zone)**: 물리 센서/액추에이터(L0), PLC/RTU(L1), SCADA/HMI(L2). 실시간 응답(ms 단위)이 필요해 무거운 안티바이러스나 잦은 재부팅 패치가 불가능하므로 **가상 패치(Virtual Patching / IPS)** 및 **네트워크 화이트리스트(Allowlisting)** 적용.
  * **Level 3.5 (IDMZ — Industrial DMZ)**: IT 기업망(Level 4~5)과 OT 제어망(Level 0~3) 사이에 반드시 두는 완충 지대. Historian 미러 서버나 점프 호스트를 두어 **IT에서 OT로의 직접 통신을 원천 차단**합니다(고보안 발전소 등은 단방향 통신 **Data Diode** 사용).

---

## 14. 현대 네트워크 보안 심화(Domain 4): 802.1X NAC · BGP/DNSSEC · IPv6 & 무선 보안

### 14.1 IEEE 802.1X 네트워크 접근 제어(NAC) 3주체 아키텍처

```text
[Supplicant (단말 PC)] ──EAPoL──▶ [Authenticator (스위치/무선 AP)] ──RADIUS/Diameter──▶ [Authentication Server (ISE/NPS)]
```

* **인증 성공 전**: 스위치는 Supplicant가 있는 포트를 **Uncontrolled Port(비제어 포트)** 상태(EAPoL, DHCP/DNS만 허용)로 막아 내부망 접근을 차단합니다.
* **인증 성공 후**: Authentication Server(RADIUS)가 X.509 인증서(`EAP-TLS`, 최고 보안) 또는 자격 증명을 검증해 승인하면 스위치가 포트를 **Controlled Port**로 열고 동적 VLAN(예: 게스트 VLAN vs 사내 VLAN)을 할당합니다.

### 14.2 IPv6 보안 취약점 및 BGP/DNS 핵심 방어

| 프로토콜 / 영역 | 주요 공격 기법 | CISSP 시험 정답 방어 통제 |
| :--- | :--- | :--- |
| **IPv6 (NDP / SLAAC)** | **Rogue Router Advertisement (RA) 스푸핑**: 공격자가 가짜 라우터 광고를 보내 모든 IPv6 트래픽을 가로챔(ARP Spoofing의 IPv6 버전) | 스위치 포트에 **RA Guard** 활성화 + **SEND (Secure Neighbor Discovery)** 또는 DHCPv6 Guard 적용 |
| **BGP (경계 경로 프로토콜)** | **BGP Route Hijacking**: 악성 AS가 타사의 IP 프리픽스를 자신의 경로로 허위 광고해 인터넷 트래픽 납치 | **RPKI (Resource Public Key Infrastructure)** 로 AS-Prefix 소유권 암호화 서명 검증(ROA) + IRR 필터링 |
| **DNS (도메인 네임 시스템)** | **DNS Cache Poisoning (Kaminsky 공격)**: 가짜 응답을 먼저 주입해 사용자를 피싱 서버로 유도 | **DNSSEC** (존 데이터에 디지털 서명하여 응답의 출처 인증 및 무결성 보장 — 단, **암호화(기밀성)는 아님!** 기밀성은 DoH/DoT 사용) |
| **무선 LAN (WPA3-Enterprise)** | KRACK(키 재설치), 오프라인 사전 공격, Rogue AP | **WPA3-Enterprise (192-bit CNSA suite)** + **SAE(Dragonfly 핸드셰이크, PFS 제공)** + **PMF(Protected Management Frames, 802.11w)** 로 Deauth 플러딩 차단 |

---

## 15. 응용 암호학 트러블슈팅 Lab: 패딩 오라클 · Nonce 재사용 & PQC 전환 로드맵

1. **AES-CBC Padding Oracle 공격**:
   * 서버가 복호화 실패 시 "패딩 오류(Invalid Padding)"와 "MAC/데이터 오류"를 **서로 다른 에러 코드나 응답 시간**으로 구분해 알려주면, 공격자가 암호문을 1바이트씩 변조해 평문을 키 없이 전부 복호화합니다.
   * **근본 방어**: **Encrypt-then-MAC (EtM)** 순서 적용 또는 **AEAD 모드(AES-GCM, ChaCha20-Poly1305)** 로 전환해 복호화 전 인증 태그를 먼저 검증하고 에러 메시지를 단일화합니다.
2. **AES-GCM IV(Nonce) 재사용의 치명성**:
   * AES-GCM은 내부적으로 카운터 모드(CTR) 스트림 암호를 사용합니다. 동일한 Key로 동일한 IV(Nonce)를 두 번 쓰면 $C_1 \oplus C_2 = P_1 \oplus P_2$가 되어 **평문 XOR 복구 및 GHASH 인증 키 복구(임의 위조 가능)** 가 발생합니다.
   * **방어**: 96비트 난수 IV 대신 결정론적 카운터 증가 방식 사용 또는 **2^32회 암호화마다 키 회전(Key Rotation)**, 혹은 192비트 대용량 Nonce를 지원하는 XChaCha20-Poly1305 사용.
3. **양자 내성 암호(PQC) 전환과 Crypto-Agility**:
   * "지금 암호화된 트래픽을 도청해 저장했다가 10년 뒤 양자 컴퓨터(Shor 알고리즘)로 복호화"하는 **Harvest Now, Decrypt Later (HNDL)** 위협에 대비해, NIST 표준 **ML-KEM (FIPS 203, 키 캡슐화)** 과 **ML-DSA / SLH-DSA (FIPS 204/205, 전자서명)** 를 기존 ECDHE/RSA와 함께 사용하는 **하이브리드 키 교환** 및 알고리즘 교체가 용이한 **Crypto-Agility(암호 민첩성)** 아키텍처를 선제 구축해야 합니다.


---

## 16. 아키텍처 · 암호학 · 네트워크 보안 통합 판별 매트릭스 (Domain 3 & 4 총정리)

Domain 3과 4는 방대한 기술 표준이 출제되므로, 유사한 개념들의 **핵심 목적(기밀성 vs 무결성 vs 가용성 vs 부인방지)** 을 명확히 갈라두어야 함정을 피할 수 있습니다.

### 16.1 보안 모델 · 암호화 · 네트워크 프로토콜 핵심 구분표

| 비교 쌍 | 왼쪽 (핵심 목적 & 메커니즘) | 오른쪽 (핵심 목적 & 메커니즘) |
| :--- | :--- | :--- |
| **Bell-LaPadula vs Biba** | **BLP**: 기밀성(Confidentiality) — *No Read Up, No Write Down* | **Biba**: 무결성(Integrity) — *No Read Down, No Write Up* |
| **HMAC vs Digital Signature** | **HMAC**: 대칭키 + 해시 → 무결성·인증 제공 (**제3자 부인방지 불가**, 양쪽이 같은 키 보유) | **Digital Signature**: 송신자 개인키로 해시 서명 → 무결성·인증 + **부인방지(Non-repudiation) 제공** |
| **IPsec AH vs ESP** | **AH (Protocol 51)**: 인증·무결성만 제공(외부 IP 헤더 포함), **암호화 없음, NAT 통과 불가** | **ESP (Protocol 50)**: **암호화(기밀성) + 인증/무결성** 제공, NAT-T(UDP 4500) 지원 |
| **IPsec Transport vs Tunnel** | **Transport Mode**: 페이로드만 암호화, 원래 IP 헤더 유지 (호스트-투-호스트 통신) | **Tunnel Mode**: 원래 IP 패킷 전체 암호화 + 새 외부 IP 헤더 추가 (**Site-to-Site VPN 게이트웨이 간 표준**) |
| **TLS 1.2 vs TLS 1.3** | **TLS 1.2**: RSA 키 교환 허용(PFS 미보장 가능), 2-RTT 핸드셰이크, 취약 암호군 잔존 | **TLS 1.3**: **ECDHE 기반 PFS(완전 순방향 비밀성) 강제**, 1-RTT(0-RTT 재개), CBC/RC4/SHA-1 완전 제거 |
| **Link vs End-to-End Encryption** | **Link Encryption**: 매 라우터/노드 홉마다 복호화 후 재암호화 (라우팅 헤더까지 보호) | **End-to-End Encryption**: 출발지~최종 목적지 간 페이로드만 암호화 유지 (중간 노드 해킹에도 안전, 헤더는 평문) |
| **Circuit-Level vs Application Proxy** | **Circuit-Level (SOCKS)**: 세션 수립만 중계, 내부 L7 페이로드는 검사 안 함 | **Application-Level Proxy (WAF)**: L7 프로토콜 전체를 해석·검증 후 새 연결로 대리 전달 (고보안, 지연 증가) |
| **Microsegmentation vs VLAN** | **VLAN (L2)**: 브로드캐스트 도메인 분리(MAC/ARP 기반, VLAN Hopping 주의) | **Microsegmentation**: 동서(East-West) 워크로드/VM/Pod 단위 L3-L7 제로 트러스트 방화벽 격리 |
