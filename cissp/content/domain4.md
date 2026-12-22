# Domain 7 & 8: 보안 운영, 디지털 포렌식 및 SDLC 보안 (23%)

> **Domain 7 (13%)** 은 SOC 보안 운영, SIEM/SOAR, 사고 대응(IR), 디지털 포렌식(RFC 3227) 및 물리적 보안을 다룹니다. **Domain 8 (10%)** 은 안전 소프트웨어 개발 생명주기(SDLC), DevSecOps, 데이터베이스 추론/집계 방어 및 OWASP 애플리케이션 보안을 검증합니다.

---

## 1. 보안 운영(SecOps), 사고 대응(IR) 및 모니터링

### NIST SP 800-61 사고 대응 생명주기 및 우선순위
```text
[준비(Preparation)] → [탐지 및 분석(Detection & Analysis)]
        → [격리(Containment) → 근절(Eradication) → 복구(Recovery)]
        → [사후 활동 / 회고(Lessons Learned)]
```
1. **준비**: IR 플레이북 수립, 비상 연락망, 포렌식 툴킷 및 백업 검증.
2. **탐지 및 분석**: SIEM 상관분석, EDR 경보 확인, 오탐(False Positive) 배제 및 사고 등급 분류.
3. **격리 (Containment)**: 피해 확산(Lateral Movement) 차단을 위해 감염 호스트를 네트워크에서 논리적/물리적으로 분리 (**주의: 포렌식 증거 보존을 위해 즉시 전원 차단 금지!**).
4. **근절 (Eradication)**: 악성코드 제거, 침투 경로(취약점) 패치, 탈취된 계정 초기화.
5. **복구 (Recovery)**: 검증된 클린 백업으로 복원, 모니터링 강화 후 단계적 서비스 재개.
6. **사후 회고 (Lessons Learned)**: 근본 원인 분석(RCA) 및 재발 방지를 위한 정책·통제 개선.

### SIEM vs SOAR 및 로깅 원칙
- **SIEM (Security Information and Event Management)**: 방화벽, 서버, EDR, 클라우드 등 이기종 로그를 중앙 수집·정규화·상관분석하여 실시간 위협 탐지. (로그 무결성 보호를 위해 **WORM 스토리지** 또는 별도 보안 로그 서버로 실시간 전송 + **NTP 시간 동기화** 필수).
- **SOAR (Security Orchestration, Automation, and Response)**: SIEM 탐지 경보를 입력받아 사전에 정의된 **플레이북(Playbook)** 에 따라 IP 차단, 티켓 생성, 호스트 격리 등을 자동화하여 **MTTR(평균 대응 시간)** 단축.

> **🎯 실전/시험 함정**: 랜섬웨어 감염 호스트를 발견했을 때 시험에서 "가장 먼저 할 일(FIRST)"로 **"즉시 전원 코드를 뽑는다"** 를 고르면 오답입니다. 메모리(RAM)의 암호화 키·악성 프로세스 등 휘발성 증거가 소멸하므로, 먼저 **네트워크 격리(Network Isolation / VLAN 이동)** 후 메모리 덤프를 확보해야 합니다.

---

## 2. 디지털 포렌식 및 물리적 보안 (RFC 3227)

### RFC 3227 휘발성 증거 수집 순서 (Order of Volatility)
디지털 증거는 **가장 빨리 사라지는 휘발성 데이터부터 가장 오래 남는 비휘발성 데이터 순**으로 수집해야 합니다.
```text
1. CPU 레지스터, 캐시 (가장 휘발성 높음)
2. 라우팅 테이블, ARP 캐시, 프로세스 테이블, 커널 통계, RAM(메모리)
3. 임시 파일 시스템 (Swap / /tmp)
4. 디스크 (HDD/SSD — 반드시 쓰기 방지 장치 Write Blocker 연결 후 비트스트림 이미징)
5. 원격 로깅 및 모니터링 데이터
6. 물리적 구성, 네트워크 토폴로지
7. 아카이브 미디어 (오프라인 백업 테이프 등)
```
- **연계 보관성 (Chain of Custody)**: 증거가 수집된 시점부터 법정 제출까지 **누가, 언제, 어디서, 왜, 어떻게** 취급·보관했는지 서명과 해시값(SHA-256)으로 빈틈없이 기록하여 법적 증거 능력(Admissibility)을 유지합니다.

### 물리적 보안 및 화재 진압 (인명 안전 최우선!)
| 화재 등급 | 연소 대상 | 적합한 소화 약제 | 주의사항 |
| :--- | :--- | :--- | :--- |
| **Class A** | 일반 가연물 (종이, 목재) | 물, 포말 | 전산실 사용 금지 (장비 손상·감전) |
| **Class B** | 인화성 액체/가스 (유류) | CO2, 할론 대체제, 분말 | 물 사용 시 화재 확산 |
| **Class C** | **통전 중인 전기/전산 장비** | **FM-200(HFC-227ea), Novec 1230, CO2** | **CO2는 질식 위험**으로 유인 전산실 금지 (무인실만 허용) |

- **프리액션 스프링클러 (Pre-action)**: 화재 감지기 작동 시 배관에 물이 차고, 헤드의 열 감지 퓨즈가 녹아야 살수되는 2단계 방식으로 전산실 오작동 침수 피해를 방지합니다.
- **물리적 침입 방지**: **Mantrap (이중 출입문)** 은 Tailgating(꼬리물기) 방지, **Fail-Safe**는 정전 시 문이 열림(인명 안전 우선), **Fail-Secure**는 정전 시 문이 잠김(고보안 금고).

---

## 3. SDLC 보안, DevSecOps 및 DB 보안 (Domain 8)

### Shift-Left 보안과 DevSecOps 파이프라인
보안 테스트를 개발 후반부(배포 직전)가 아닌 **요구사항·설계·코딩 초기 단계로 앞당기는(Shift-Left)** 전략으로 수정 비용을 최대 100배 절감합니다.
```text
[설계] 위협 모델링 (STRIDE: Spoofing, Tampering, Repudiation, Info Disclosure, DoS, EoP)
  ↓
[구현] IDE 보안 플러그인 + Git Secret Scanning (하드코딩된 API 키 차단)
  ↓
[빌드] SAST (소스코드 분석) + SCA (오픈소스 CVE & SBOM 생성)
  ↓
[테스트] DAST (실행 앱 동적 스캔) + 컨테이너 이미지 스캔
  ↓
[배포/운영] IaC 스캔 + 불변 인프라(Immutable Infra) + WAF/RASP 런타임 방어
```

### 소프트웨어 성숙도 및 개발 모델
- **CMMI (Capability Maturity Model Integration)**: 1. Initial(초기) → 2. Managed(관리) → 3. Defined(정의) → 4. Quantitatively Managed(정량적 관리) → 5. Optimizing(최적화).
- **Agile vs Waterfall**: Waterfall은 단계별 게이트(Gate)가 명확하나 변경 대응이 느리며, Agile은 짧은 스프린트(Sprint)마다 **보안 사용자 스토리(Security User Story)** 와 자동화된 CI/CD 보안 게이트를 통합해야 합니다.

### 데이터베이스 보안: 추론(Inference)과 집계(Aggregation)
| 공격 기법 | 원리 및 위협 | 핵심 방어 대책 |
| :--- | :--- | :--- |
| **Aggregation (집계)** | 각각은 낮은 등급의 개별 레코드를 **대량 수집·결합**하여 전체 기밀 정보(예: 전 직원 급여 총액/명단)를 도출 | 질의 결과 건수 제한, 최소 권한, 이상 대량 조회 탐지 |
| **Inference (추론)** | 인가된 일반 질의 결과와 공개 정보를 **논리적으로 연역·추론**하여 미인가 기밀을 알아냄 | **Polyinstantiation (다중 인스턴스화)**, 셀 억제(Cell Suppression), 노이즈 추가 |

> **🎯 실전/시험 함정**: **Polyinstantiation**은 동일한 기본키(Primary Key)에 대해 사용자의 보안 등급(Clearance)에 따라 **서로 다른 값의 행(Row)을 공존**시킴으로써, 하위 등급 사용자가 상위 등급 데이터의 존재 자체를 추론(Inference)하지 못하게 막는 핵심 DB 방어 기법입니다.


---

## 5. 실전 CISSP 네트워크·소프트웨어·운영 보안 심화 비교표

### 5.1 OSI 7계층별 주요 보안 프로토콜 & 공격/방어 매핑
| 계층 | 보안 프로토콜 / 표준 | 대표 공격 기법 | 핵심 방어 통제 |
| :--- | :--- | :--- | :--- |
| **L7 (응용)** | HTTPS(TLS 1.3), OAuth 2.0, OIDC, SAML 2.0, DNSSEC | SQLi, XSS, CSRF, SSRF, DNS Cache Poisoning | WAF, Prepared Statements, CSP, SameSite Cookie |
| **L4 (전송)** | TLS/SSL, SSH, DTLS | SYN Flood, Session Hijacking | SYN Cookies, Stateful Firewall |
| **L3 (네트워크)** | **IPsec (AH / ESP — Transport vs Tunnel)** | IP Spoofing, Smurf, ICMP Flood | Ingress/Egress Filtering, **IPsec VPN (ESP 암호화+인증)** |
| **L2 (데이터링크)** | **802.1X (EAP/RADIUS)**, MACsec, ARP Inspection | ARP Spoofing, MAC Flooding, VLAN Hopping | **DAI (Dynamic ARP Inspection)**, Port Security, DHCP Snooping |

### 5.2 소프트웨어 개발 보안 (SDLC) 4대 테스트 기법
- **SAST (정적 분석)**: 소스코드 실행 없이 컴파일 전 취약점 탐지 (IDE/PR 단계, 오탐 가능).
- **DAST (동적 분석)**: 실행 중인 웹 앱에 블랙박스 공격 요청 전송 (운영 유사 스테이징, 인증/세션·설정 오류 탐지).
- **IAST (대화형 분석)**: 앱 내부 계측 에이전트로 SAST + DAST 결합.
- **SCA (소프트웨어 구성 분석)**: 오픈소스 서드파티 라이브러리 CVE 및 라이선스 위험 분석 (**SBOM: CycloneDX/SPDX** 생성).

---

## 6. 보안 운영(SecOps) 심화: 사고 대응, E-Discovery & 변경 관리 (Domain 7)

### 6.1 NIST SP 800-61 사고 대응 심화 의사결정 및 지표
사고 대응(IR)은 단순 기술 복구가 아니라 **법적·비즈니스 피해를 최소화하는 위기 관리 프로세스**입니다.
- **탐지 및 분석(Detection & Analysis)**: **IoC (Indicator of Compromise: 해시, 악성 IP — 사후 흔적)** 와 **IoA (Indicator of Attack: 비정상 PowerShell 실행, 권한 상승 시도 — 실시간 행위)** 를 상관분석하여 Triage(초기 분류)를 수행합니다. **MTTD (평균 탐지 시간)** 단축이 핵심 지표입니다.
- **격리(Containment) 전략 판단**:
  - 즉시 차단/재구축이 원칙이나, 지능형 지속 위협(APT)의 전체 공격 범위와 침투 경로 파악을 위해 법무·경영진 승인 하에 일시적으로 감시(Monitoring)하거나 허니팟으로 유도할 수도 있습니다.
  - 단, **즉시 전원을 끄거나(Pull the plug) 재부팅**하면 메모리 내 암호화 키·악성 프로세스·네트워크 소켓 등 휘발성 증거가 모두 소멸하므로 절대 금지됩니다(네트워크 케이블 분리·VLAN 격리 우선).
- **외부 법 집행기관(Law Enforcement) 통보 원칙**: 보안 분석가가 임의로 경찰·FBI에 신고해서는 안 되며, 반드시 **고위 경영진과 법무팀(Legal Counsel)의 사전 검토·승인** 하에 공식 채널로 보고해야 합니다.

### 6.2 전자 증거 개시 (E-Discovery, EDRM 9단계) & 디지털 포렌식 심화
소송이나 규제 조사 발생 시 전자적 저장 정보(**ESI: Electronically Stored Information**)를 체계적으로 보존·제출하는 국제 표준 프레임워크가 **EDRM (Electronic Discovery Reference Model)** 입니다.

```text
1. Information Governance (정보 거버넌스: 평상시 보존·파기 정책 수립)
2. Identification (식별: 소송 관련 데이터 위치·소유자 파악)
3. Preservation (보존: Legal Hold 발동 → 자동 삭제/백업 덮어쓰기 중지!)
4. Collection (수집: Write Blocker 이용 포렌식 무결성 유지 수집)
5. Processing (처리: 중복 제거, 텍스트 인덱싱)
6. Review (검토: 관련성 및 변호사-의뢰인 특권 정보 필터링)
7. Analysis (분석: 타임라인 및 패턴 분석)
8. Production (제출: 상대방/법원에 합의된 포맷으로 전달)
9. Presentation (제시: 법정 증거 현출)
```

- **Legal Hold (소송 보존 명령)**: 소송이 합리적으로 예측되는 시점에 법무팀이 IT/보안팀에 지시하여, 기존의 **자동 데이터 파기(Retention/Purge) 정책이나 백업 테이프 재사용을 즉시 정지**시키는 명령입니다. 이를 어기면 증거 인멸(Spoliation)로 패소 판결을 받을 수 있습니다.
- **포렌식 증거 확보 원칙**:
  - **로카르의 교환 법칙 (Locard's Exchange Principle)**: "모든 접촉은 흔적을 남긴다." 공격자가 시스템을 침투하면 반드시 로그, 타임스탬프, 메모리, 레지스트리에 흔적이 남습니다.
  - **Bitstream Image (dd / E01) vs Logical Copy**: 논리적 파일 복사(`cp`)는 삭제된 파일이 남아있는 **미할당 공간(Unallocated Space)** 과 **슬랙 공간(Slack Space)** 을 누락하고 MACB 타임스탬프를 변조합니다. 반드시 하드웨어 **Write Blocker** 를 연결해 섹터 단위 물리적 복제(Bitstream Image)를 뜨고 **SHA-256 해시**로 원본과 동일함을 증명해야 합니다(**Best Evidence Rule**).
  - **증거 유형**: **Real Evidence**(물리적 증거: 디스크 원본), **Documentary Evidence**(문서/로그: 반드시 인증·Chain of Custody 필요), **Testimonial Evidence**(증인 진술), **Demonstrative Evidence**(도표·시각 자료).

### 6.3 UEBA, 패치 관리 & 변경 관리 (Change Management)
- **UEBA (User and Entity Behavior Analytics)**: 머신러닝으로 사용자·계정·호스트의 정상 행동 기준선(Baseline)을 학습한 뒤, 새벽 3시 대용량 DB 다운로드나 불가능한 이동 속도(Impossible Travel) 같은 **내부자 위협(Insider Threat)과 계정 탈취**를 탐지합니다.
- **변경 관리 (Change Management) 6단계**:
  1. **RFC (Request for Change) 제출** → 2. **영향 및 리스크 평가** → 3. **CAB (Change Advisory Board) 승인** → 4. **테스트 및 롤백 계획(Backout Plan) 검증** → 5. **운영 적용** → 6. **사후 검토(PIR: Post-Implementation Review)**.
  - **긴급 변경(Emergency Change)** 도 ECAB(Emergency CAB)의 신속 승인(또는 사후 공식 문서화)과 롤백 계획 없이는 적용할 수 없으며, 모든 구성 기준선은 **CMDB**에 기록해 **Configuration Drift(설정 이탈)** 를 방지합니다.

---

## 7. DRP 테스트 5단계, 백업 전략 & 운영 복원력 심화

### 7.1 DRP 테스트 5단계 상세 비교
| 테스트 유형 | 수행 방식 | 운영 영향 | 리스크/비용 | 핵심 특징 |
| :--- | :--- | :---: | :---: | :--- |
| **1. Checklist** | 각 팀이 개별적으로 DRP 체크리스트 최신화·누락 점검 | 없음 | 최저 | 가장 기초적, 팀 간 상호작용 검증 불가 |
| **2. Structured Walk-through (Tabletop)** | 관련 부서 담당자들이 회의실에 모여 시나리오를 **구두로 단계별 리허설** | 없음 | 낮음 | 역할 모호성·절차 공백 발견에 매우 효율적 |
| **3. Simulation** | 가상의 재해 상황을 부여해 실제 대응 팀이 경보·연락·시스템 기동을 모의 수행 | 없음 (테스트계) | 중간 | 대응 속도·커뮤니케이션 실전 검증 |
| **4. Parallel Test** | **대체(백업) 사이트에 시스템을 실제 가동**해 검증하되, **주 운영계는 계속 서비스** | 없음 | 높음 | 운영 중단 없이 대체 사이트 실효성 완벽 검증 |
| **5. Full Interruption Test** | **실제 운영 시스템을 중단(Shutdown)** 하고 백업 사이트로 완전 전환(Failover) | **중단 발생!** | 최고 | 가장 현실적이나 실제 장애 유발 위험 → **경영진 명시적 승인 필수** |

### 7.2 백업 전략 5종 비교 및 랜섬웨어 방어 아키텍처
| 백업 방식 | 백업 대상 | Archive Bit | 백업 속도 | 복구 속도 및 필요 세트 |
| :--- | :--- | :---: | :---: | :--- |
| **Full (전체)** | 선택된 모든 데이터 | **초기화 (0)** | 가장 느림 | **가장 빠름** (마지막 Full 1개) |
| **Incremental (증분)** | 마지막 **Full 또는 Incremental 이후** 변경분 | **초기화 (0)** | **가장 빠름** | **가장 느림** (마지막 Full + **모든 Incremental** 순차 복원) |
| **Differential (차등)** | 마지막 **Full 이후** 누적 변경분 | **미초기화 (유지)** | 중간 (점점 증가) | **빠름** (마지막 Full + **가장 마지막 Differential 1개**) |
| **Synthetic Full** | 스토리지 서버가 기존 Full + Incremental을 합성해 새 Full 생성 | - | 운영망 부하 최소 | Full과 동일하게 빠름 |
| **Immutable / WORM** | Object Lock 등으로 일정 기간 **수정·삭제 물리적 차단** | - | 정책 의존 | **랜섬웨어의 백업 암호화·삭제 공격을 원천 방어** |

- **3-2-1-1-0 백업 원칙**: 최소 **3**개의 데이터 사본을 **2**가지 다른 매체에 저장하고, **1**개는 오프사이트(Off-site)에, **1**개는 오프라인(**Air-Gapped 또는 Immutable**)에 보관하며, 정기 복구 테스트로 오류 **0**건을 검증합니다.
- **내부자 부정 적발 2대 관리 통제**:
  - **Job Rotation (직무 순환)**: 한 직원이 특정 중요 시스템을 독점 운영하며 백도어·횡령을 은폐하지 못하도록 정기적으로 업무를 교대시킵니다.
  - **Mandatory Vacation (의무 휴가)**: 직원을 최소 1~2주 연속 강제 휴가 보내고 대리인이 업무를 대신 처리하게 함으로써, **지속적 개입으로 감추고 있던 내부 사기·부정 행위**를 적발합니다.

---

## 8. 소프트웨어 개발 보안(Domain 8) 심화: 위협 모델링, 성숙도 & 공급망

### 8.1 위협 모델링(Threat Modeling) 프레임워크 비교
- **STRIDE** (Microsoft): 위협 분류 중심 (**S**poofing, **T**ampering, **R**epudiation, **I**nformation Disclosure, **D**oS, **E**levation of Privilege). 데이터 흐름도(**DFD**)의 **신뢰 경계(Trust Boundary)** 를 통과하는 모든 흐름에 적용.
- **PASTA** (Process for Attack Simulation and Threat Analysis): **7단계 리스크 중심(Risk-Centric)** 방법론으로, 비즈니스 목표 정의 → 기술 범위 → 앱 분해 → 위협 분석 → 취약점 분석 → 공격 모델링 → 리스크 및 영향도 분석을 수행해 비즈니스 가치와 공격 가능성을 결합합니다.
- **DREAD** (위험 점수 산정 — Microsoft가 주관성으로 인해 공식 폐기했으나 시험 출제): **D**amage, **R**eproducibility, **E**xploitability, **A**ffected Users, **D**iscoverability 5가지 항목으로 위협 심각도 점수화.

### 8.2 소프트웨어 성숙도 모델: CMMI vs OWASP SAMM vs BSIMM
| 모델 | 초점 및 구조 | 핵심 특징 |
| :--- | :--- | :--- |
| **CMMI** | 일반 소프트웨어 공학·프로세스 성숙도 (5단계) | `1. Initial(무질서) → 2. Managed(프로젝트 관리) → 3. Defined(조직 표준화) → 4. Quantitatively Managed(정량 지표 제어) → 5. Optimizing(지속적 혁신)` |
| **OWASP SAMM** | **규범적(Prescriptive)** 보안 성숙도 프레임워크 | 조직이 단계적으로 적용할 수 있는 5대 비즈니스 기능(Governance, Design, Implementation, Verification, Operations) 및 성숙도 0~3단계 제시 |
| **BSIMM** | **서술적(Descriptive)** 실측 벤치마크 모델 | 실제 글로벌 기업들의 보안 활동(120여 개)을 관찰·통계화하여 타사 대비 자사 보안 수준 비교 |

### 8.3 현대 웹·API·메모리·LLM 보안 취약점 및 방어
- **OWASP API Security Top 10 핵심**:
  - **BOLA (Broken Object Level Authorization / IDOR)**: API 요청의 객체 ID(`/api/orders/1002` → `1003`)만 변조해도 타인 데이터가 조회되는 취약점 → **모든 API 엔드포인트에서 현재 인증된 주체의 해당 객체 소유권·권한을 서버 측에서 검증**해야 합니다.
  - **SSRF (Server-Side Request Forgery)**: 서버가 외부 URL을 대신 호출하는 기능에서 공격자가 `http://169.254.169.254/latest/meta-data/`(클라우드 IAM 크리덴셜)나 내부망 IP를 입력 → **Allowlist 기반 도메인 검증 및 메타데이터 IMDSv2(세션 토큰 강제)** 로 방어합니다.
  - **Insecure Deserialization**: 신뢰할 수 없는 이진 직렬화 객체(Java, Pickle 등)를 역직렬화할 때 원격 코드 실행(RCE) 발생 → JSON 같은 순수 데이터 포맷 사용 및 무결성 서명(HMAC) 검증.
- **동시성 및 메모리 보안**:
  - **TOCTOU (Time-of-Check to Time-of-Use) / Race Condition**: 권한·잔액 검사 시점과 실제 사용 시점 사이의 미세한 시간차에 경쟁 스레드를 끼워 넣어 이중 인출·권한 상승 유발 → **원자적 연산(Atomic Operation), DB 트랜잭션 Lock(Mutex/Semaphore)** 으로 방어.
  - **Buffer Overflow**: 경계 검사 없는 메모리 복사(`strcpy`, `gets`)로 인접 스택/힙 덮어쓰기 → **Bounds Checking**, 안전 함수(`strncpy`, `snprintf`), 컴파일러 보안 플래그(Stack Canary), OS 방어(**ASLR + DEP/NX**), 메모리 안전 언어(Rust 등) 적용.
- **LLM / 생성형 AI 보안 (OWASP Top 10 for LLM)**:
  - **Prompt Injection (Direct / Indirect)**: 악의적 프롬프트나 외부 웹페이지에 숨긴 지시문으로 시스템 프롬프트 우회 및 기밀 유출 → 시스템·데이터 컨텍스트 분리, 최소 권한 Tool 호출(Human-in-the-loop 승인), 입출력 가드레일 적용.
  - **Training Data Poisoning**: 학습/파인튜닝 데이터에 편향이나 백도어 트리거 주입 → 데이터 출처 검증 및 이상치 탐지.
- **소프트웨어 공급망 & 코드 서명**:
  - **Code Signing + Timestamping**: 개발자 개인키로 바이너리에 전자서명할 때 반드시 **신뢰할 수 있는 타임스탬프 기관(TSA)** 의 타임스탬프를 포함해야, 향후 서명 인증서가 만료되더라도 **유효 기간 내에 서명되었음이 증명되어 지속 신뢰**됩니다.
  - **SLSA (Supply-chain Levels for Software Artifacts)**: 빌드 환경 격리, 서명된 출처 증명(Provenance), 위변조 불가 빌드 파이프라인 등급(Level 1~3+)을 정의합니다.

---

## 9. 데이터베이스 보안 심화 & CISSP 관리자 마인드셋

### 9.1 데이터베이스 ACID, 뷰(View), 암호화 & SQLi 근본 방어
- **트랜잭션 ACID 속성**: **Atomicity**(원자성: All or Nothing), **Consistency**(일관성: 무결성 제약 유지), **Isolation**(격리성: 동시 실행 간섭 차단 — Race Condition 방어), **Durability**(지속성: 커밋 후 영구 보존).
- **최소 권한 DB 통제**: 사용자에게 베이스 테이블 전체 권한을 주지 않고 **View(뷰)** 를 통해 허용된 컬럼·행만 노출하며, **TDE (Transparent Data Encryption)** 는 디스크·백업 탈취(Data-at-rest)만 방어하고 DBA의 쿼리 열람은 막지 못하므로 고기밀 컬럼은 **애플리케이션 레벨 암호화(Column-level Encryption)** 가 필요합니다.
- **SQL Injection 근본 방어**: 문자열 결합 동적 쿼리 대신 **Parameterized Queries (Prepared Statements)** 를 사용해 **명령어(SQL 구문)와 데이터(사용자 입력)를 컴파일 단계에서 엄격히 분리**합니다. (단순 특수문자 블랙리스트 필터링은 인코딩 우회 가능하므로 보조 수단일 뿐 근본 대책이 아님!).
- **Inference & Aggregation 추가 방어**: **Query Set Size Control**(집계 함수 `SUM/COUNT` 결과가 최소 N건 미만이면 결과 반환 거부), **Cell Suppression**(특정 셀 마스킹), **Noise and Perturbation**(통계 결과에 미세 무작위 오차 삽입), **Polyinstantiation**(보안 등급별 동일 PK 다중 행 공존).

### 9.2 CISSP 시험 최종 관리자(Manager) 의사결정 나침반
1. **"기술적 패치 vs 절차적 통제"**: 긴급 취약점이나 설정 변경 시 바로 프로덕션에 패치를 밀어 넣는 보기보다 **"변경 관리(Change Management) 절차에 따라 리스크 평가 후 테스트 환경 검증 및 CAB 승인"** 을 받는 보기가 항상 우선합니다. (단, "지문에 이미 승인이 완료되었거나 즉시 격리해야 하는 Active Breach 상황"은 예외).
2. **"시스템 격리 vs 전원 차단"**: 침해 사고 서버 발견 시 최우선 행동은 전원 차단이 아니라 **네트워크 격리(Network Isolation)** 후 포렌식 휘발성 데이터(RAM) 확보입니다.
3. **"비용과 비즈니스 가치"**: 아무리 완벽한 보안 통제라도 **자산 가치(ALE)를 초과하는 통제 비용(ACS)** 을 요구한다면 경영진에게 권고할 수 없습니다.

### 9.3 클라우드 보안 운영(CASB/CSPM/CWPP) & 컨테이너·런타임 보호
- **클라우드 공유 책임 모델 (Shared Responsibility Model)**: IaaS(고객이 OS·네트워크·앱·데이터 책임) → PaaS(고객이 앱·데이터·IAM 설정 책임) → SaaS(클라우드 벤더가 대부분 관리하나, **데이터 분류·사용자 접근 권한·설정 오류 책임은 항상 고객사(Data Owner)** 에 남음).
- **클라우드 3대 보안 운영 플랫폼**:
  - **CASB (Cloud Access Security Broker)**: Shadow IT 탐지, SaaS 데이터 유출 방지(DLP), 클라우드 접근 정책 집행.
  - **CSPM (Cloud Security Posture Management)**: 퍼블릭 S3 버킷, 과도한 IAM 권한, 암호화 미설정 등 클라우드 인프라 **설정 오류(Misconfiguration)** 를 지속 탐지·자동 교정.
  - **CWPP (Cloud Workload Protection Platform)**: VM, 컨테이너, 서버리스 워크로드의 취약점, 런타임 행위, 호스트 무결성을 통합 보호.
- **컨테이너 & IaC 보안 원칙**: 프로덕션 컨테이너는 `root` 권한 실행 금지(Least Privilege), **읽기 전용 루트 파일시스템(Immutable Container)** 적용, **IaC(Terraform/CloudFormation) 정적 스캔**을 배포 전 CI/CD에 통합해 취약한 보안 그룹(`0.0.0.0/0`) 배포를 사전 차단합니다.

---

## 10. 🎯 실전/시험 함정: Domain 7 & 8 고난도 함정 10선

1. **침해 사고 시 첫 행동**: 멀웨어/랜섬웨어 감염 호스트 발견 시 "즉시 전원을 끈다"나 "즉시 파일을 삭제/포맷한다"는 모두 오답입니다. **네트워크 격리(Containment) → 휘발성 메모리(RAM) 수집** 순서가 정답입니다.
2. **RFC 3227 휘발성 순서**: `CPU 레지스터/캐시 → RAM(메모리) → 네트워크 연결/프로세스 → 스왑/임시파일 → 디스크 → 원격 로그/백업`. 반드시 메모리 덤프가 디스크 이미징보다 먼저입니다!
3. **Legal Hold와 자동 삭제**: 소송 가능성이 인지된 즉시 **Legal Hold**를 발동해 **백업 테이프 순환 덮어쓰기와 이메일 자동 삭제 정책을 중지**해야 합니다.
4. **백업 복구 속도 비교**: 복구 속도가 가장 빠르고 필요한 백업 미디어가 가장 적은 증분 계열 방식은 Incremental(Full + 모든 증분)이 아니라 **Differential (Full + 마지막 차등 1개)** 입니다.
5. **내부자 부정/횡령 탐지**: 장기간 휴가 없이 혼자 야근하며 권한을 독점하는 직원의 부정을 가장 효과적으로 적발하는 관리적 통제는 **Mandatory Vacation (의무 휴가)** 과 **Job Rotation**입니다.
6. **DRP Full Interruption Test**: 가장 현실적인 테스트지만 운영 중단 위험이 크므로, 실행 전 반드시 **경영진의 명시적 승인**이 필요하며 사전에 Tabletop/Simulation/Parallel 테스트로 검증해야 합니다.
7. **SQL Injection 최선 방어**: 웹 방화벽(WAF)이나 입력값 블랙리스트 필터링보다 코드 수준의 **Parameterized Query (Prepared Statements)** 사용이 항상 근본적이고 최우선인 정답입니다.
8. **Polyinstantiation 목적**: DB에서 동일한 Primary Key를 가진 행을 보안 등급별로 중복 유지하는 이유는 성능 향상이 아니라 **Inference(추론) 공격으로 인한 상위 등급 정보 유출 방지**입니다.
9. **TOCTOU / Race Condition**: "파일 존재 여부나 잔액을 확인(Check)한 직후 실제 처리(Use)하기 전 짧은 틈을 노려 값을 바꾸는 공격"은 **TOCTOU (Race Condition)** 이며, **원자적 락(Atomic Locking)** 으로 방어합니다.
10. **Code Signing 타임스탬프**: "코드 서명용 인증서가 1년 뒤 만료되더라도 과거에 정상 배포된 실행 파일이 계속 신뢰받기 위해 필수적인 요소"는 **Trusted Timestamping (TSA 서명)** 입니다.
