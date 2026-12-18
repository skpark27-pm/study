# Domain 4: 보안 운영 (28% — 최다 비중)

> 공식 **Domain 4.0 Security Operations (28%)** 는 Security+ 시험에서 **가장 배점이 높은 영역**입니다. 보안 관제(SOC) 아키텍처, 로그 상관분석, 취약점 스캔, 사고 대응(IR), 디지털 포렌식 실무를 다룹니다.

![Security+ SOC & GRC](images/02_secplus_soc_grc.svg)

---

## 1. SOC 핵심 플랫폼: SIEM · SOAR · EDR · XDR · MDR

| 플랫폼 | 핵심 역할 | 주요 입력 데이터 / 동작 | 시험 선택 기준 |
| :--- | :--- | :--- | :--- |
| **SIEM** | 로그 중앙 수집·정규화·상관분석 및 경보 | 방화벽, AD, OS, 서버, 앱 로그 (Syslog/CEF) | "다수 장비의 로그를 모아 상관분석 규칙으로 탐지" |
| **SOAR** | **플레이북(Playbook)** 기반 자동 대응·오케스트레이션 | SIEM 경보 → API 호출(계정 잠금, IP 차단, 티켓 생성) | "반복적인 분석가의 수동 대응을 자동화·단축" |
| **EDR** | 단말(Endpoint) 행위 모니터링·격리·롤백 | 프로세스 트리, 레지스트리, 메모리(Fileless 탐지) | "호스트 내 악성 PowerShell 실행 탐지 및 네트워크 격리" |
| **XDR** | **단말 + 네트워크 + 이메일 + 클라우드** 텔레메트리 통합 분석 | 다계층 크로스-도메인 상관분석 및 자동 봉쇄 | "사일로화된 EDR·NDR·이메일 보안을 단일 콘솔에서 연계" |
| **MDR** | 24/7 외부 전문 보안관제 서비스(Managed Detection & Response) | 자체 SOC 인력이 부족한 조직의 위협 헌팅·대응 위탁 | "자체 24/7 관제팀 없이 즉시 위협 헌팅 역량 확보" |

---

## 2. 탐지·차단 및 데이터 보호: IDS/IPS · DLP · FIM

- **IDS vs IPS**:
  - **IDS (Intrusion Detection System)**: 네트워크 탭/SPAN 포트를 통해 **대역 외(Out-of-Band)** 로 패킷을 복제 받아 **수동 탐지 및 경보**만 수행(서비스 지연 없음).
  - **IPS (Intrusion Prevention System)**: 트래픽 경로상 **인라인(In-Line)** 에 배치되어 악성 패킷을 **능동적으로 드롭/차단**합니다.
- **DLP (Data Loss Prevention)**:
  - **Network DLP**: 메일·웹 프록시 게이트웨이에서 정규식/키워드/문서 지문으로 기밀(주민번호, 카드번호, 소스코드) 외부 유출 차단.
  - **Endpoint DLP**: USB 복사, 프린트, 스크린샷 차단.
- **FIM (File Integrity Monitoring)**: `/etc/passwd`, `System32` 등 핵심 시스템 파일과 바이너리의 **초기 해시(Baseline Hash)** 를 저장해 두고, 비인가 변조가 발생하면 즉시 경보합니다(예: Tripwire, OSSEC).

---

## 3. 취약점 스캔 vs 침투 테스트 & 로그 판독

### Credentialed vs Non-Credentialed Scan

- **Non-Credentialed (비인증) 스캔**: 외부 공격자 시선에서 열린 포트와 배너만 점검 → 빠르지만 내부 누락 패치·레지스트리 설정은 탐지 불가(False Negative 다수).
- **Credentialed (인증) 스캔**: 읽기 전용 서비스 계정으로 로그인해 설치된 패키지 버전, 로컬 설정, 누락 패치까지 정밀 점검 → **가장 정확하고 오탐(False Positive)이 적음**.

### 취약점 스캔 vs 침투 테스트(Penetration Testing)

- **Vulnerability Scan**: 자동화 도구를 이용한 수동적 결함 목록화(익스플로잇 수행 안 함).
- **Penetration Test**: 실제 공격자처럼 취약점을 **능동적으로 익스플로잇(Exploit)** 해 방어 통제의 실효성과 침투 깊이를 검증. **RoE(Rules of Engagement)** 사전 합의 필수!

```bash
# 실전 로그/패킷 판독 예시: tcpdump로 SYN Flood 또는 비정상 포트 스캔 탐지
tcpdump -i eth0 -nn 'tcp[tcpflags] & (tcp-syn) != 0 and tcp[tcpflags] & (tcp-ack) == 0' -c 20

# nmap 기본 서비스 버전(-sV) 및 OS(-O) 탐지 스캔
nmap -sS -sV -O -p 22,80,443,3389 10.10.20.0/24
```

> **🎯 실전/시험 함정**: 취약점 스캐너가 보고한 결과를 무조건 실제 취약점으로 간주하면 안 됩니다. 패치 버전 백포팅(Backporting) 등으로 인해 실제론 안전한 **False Positive(오탐)** 가 존재하므로 반드시 검증(Validation)이 우선입니다. 반대로 위험한 취약점을 놓치는 것은 **False Negative(미탐)** 로 보안상 훨씬 치명적입니다.

---

## 4. 사고 대응 (NIST SP 800-61) & 디지털 포렌식

### 사고 대응 6단계 (PICERL)

1. **Preparation (준비)**: IR 플레이북 수립, 콜 트리(Call Tree), 포렌식 도구킷, 점프 백 준비.
2. **Detection & Analysis (탐지 및 분석 — Identification)**: IoC(침해지표) 확인, 오탐 배제, 사고 등급 분류 및 에스컬레이션.
3. **Containment (봉쇄 — 최우선 현장 조치!)**: 피해 확산 방지(감염 호스트 네트워크 격리, **단, 전원을 끄면 메모리 휘발성 증거가 소실되므로 전원 차단 금지!**).
4. **Eradication (근절)**: 악성코드·백도어·공격자 계정 완전 제거 및 취약점 패치(Root Cause 제거).
5. **Recovery (복구)**: 검증된 클린 백업으로부터 시스템 복원, 비밀번호 일괄 재설정, 정상 모니터링 재개.
6. **Lessons Learned (사후 강평)**: 사고 종료 후 1~2주 내 근본 원인 분석(RCA) 및 정책·탐지 룰 개선.

### 디지털 포렌식: 휘발성 순서(Order of Volatility, RFC 3227) & Chain of Custody

증거 수집은 **가장 빨리 사라지는(휘발성) 데이터부터** 수집해야 합니다:
1. **CPU 레지스터 / 캐시**
2. **RAM (메모리 덤프)** — 실행 중인 프로세스, 복호화 키, Fileless 악성코드, 네트워크 소켓
3. **네트워크 상태 / 라우팅 테이블 / ARP 캐시**
4. **임시 파일 시스템 / 스왑 공간**
5. **하드 디스크 / SSD (디스크 이미지 `dd`)**
6. **원격 로그 / 아카이브 백업 매체**

- **Chain of Custody (증거 연계 보관)**: 증거를 누가, 언제, 어디서 수집·이송·분석했는지 서명과 **암호화 해시(SHA-256)** 로 무결성을 입증하는 법적 문서입니다. **Legal Hold(법적 보존)** 명령이 내려지면 자동 삭제(Retention Policy)를 즉시 중지해야 합니다.


---

## 5. 실전 Security+ (SY0-701) 무선 보안 · 클라우드 모델 · 물리 보안 비교

- **WPA2 vs WPA3**: WPA2-PSK는 4-Way Handshake 오프라인 사전 공격(KRACK)에 취약하지만, **WPA3-Personal**은 **SAE(Simultaneous Authentication of Equals / Dragonfly)** 로 오프라인 사전 공격을 원천 차단하고 **PFS**를 제공합니다. 기업용 **WPA3-Enterprise**는 802.1X + RADIUS + 192-bit 보안 스위트를 사용합니다.
- **클라우드 책임 공유 모델 (Shared Responsibility)**: IaaS(고객: OS·방화벽·데이터·IAM) → PaaS(고객: 앱 코드·데이터·접근통제) → SaaS(고객: 데이터·사용자 권한·MFA 설정; 클라우드 제공자: 인프라·앱 패치).
- **물리 보안**: **Mantrap (Access Control Vestibule)** (Tailgating/Piggybacking 방지), **Bollard** (차량 돌진 방어), **HVAC (온습도 + 정전기 방지)**, **Faraday Cage** (무선/EMI 도청 차단).
