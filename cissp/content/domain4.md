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
