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

---

## 6. SOC 탐지 엔지니어링: SIEM 상관분석 · Syslog/CEF · Sigma & YARA

### 6.1 로그 수집 파이프라인과 표준 포맷

보안 관제 센터(SOC)의 정확도는 이기종 장비(방화벽, Windows Event Log, Linux `auditd`, AWS CloudTrail, 프록시)의 로그를 어떻게 정규화(Normalization)하고 **시간 동기화(NTP — UTC 통일)** 하느냐에 달려 있습니다.

| 로그 포맷 / 프로토콜 | 특징 및 전송 포트 | 시험/실무 핵심 포인트 |
| :--- | :--- | :--- |
| **Syslog (RFC 5424)** | UDP 514 (비신뢰/평문) 또는 **TLS over TCP 6514 (신뢰·암호화)** | Facility(출처) + Severity(0 Emergency ~ 7 Debug) 구조. 민감 로그는 반드시 **TLS 6514** 사용 |
| **CEF / LEEF** | Common Event Format (ArcSight) / Log Event Extended Format (QRadar) | 서로 다른 벤더의 로그 필드를 키-값(`src=`, `dst=`, `spt=`)으로 정규화 |
| **Windows Security Event ID** | `4624`(로그인 성공), **`4625`(로그인 실패)**, `4672`(특수 관리자 권한 할당), **`4688`(프로세스 생성)**, `4720`(계정 생성), `1102`(감사 로그 삭제!) | 로그 삭제(`1102` 또는 Linux `history -c`/로그 파일 0바이트화)는 **공격자의 흔적 인멸(Anti-Forensics)** 최우선 경보 대상 |
| **NetFlow / IPFIX** | 패킷 페이로드를 제외한 메타데이터(출발지/목적지 IP·포트, 바이트 수, 프로토콜, 플래그) 요약 | 저장 용량이 매우 작아 장기 보관 가능. 비정상 대용량 아웃바운드(**Data Exfiltration**) 및 C2 비커닝 탐지에 최적 |

### 6.2 탐지 규칙 언어: YARA vs Sigma vs Snort/Suricata

- **YARA (악성코드/파일 정적 시그니처)**: 파일이나 프로세스 메모리 내 특정 16진수 바이트 시퀀스, 문자열, PE 헤더 조건을 매칭해 악성코드를 분류합니다.
- **Sigma (SIEM 벤더 중립 로그 탐지 규칙)**: 특정 SIEM 쿼리 언어(Splunk SPL, Elastic KQL, Sentinel KQL)에 종속되지 않고 YAML 포맷으로 탐지 로직을 작성하면 변환기(`sigmac`)를 통해 각 SIEM 룰로 컴파일됩니다.
- **Snort / Suricata (네트워크 IDS/IPS 시그니처)**: 패킷 헤더와 페이로드 패턴(`content`, `pcre`)을 실시간 매칭해 네트워크 공격을 탐지/차단합니다.

```yaml
# Sigma 룰 예시: Windows PowerShell 인코딩 명령어(Fileless/LotL) 실행 탐지
title: Suspicious Encoded PowerShell Execution
status: production
logsource:
  category: process_creation
  product: windows
detection:
  selection:
    Image|endswith: '\powershell.exe'
    CommandLine|contains:
      - ' -enc '
      - ' -EncodedCommand '
      - 'FromBase64String'
  condition: selection
level: high
tags:
  - attack.execution
  - attack.t1059.001
```

---

## 7. 위협 헌팅(Threat Hunting) · IoC vs IoA · Threat Intelligence

### 7.1 IoC(침해 지표) vs IoA(공격 행위 지표) & Pyramid of Pain

- **IoC (Indicators of Compromise — 사후/정적 증거)**: 이미 발생한 침해의 정적 아티팩트(악성 파일 MD5/SHA-256 해시, 악성 C2 IP 주소, 도메인). 공격자가 해시나 IP를 1초 만에 바꿀 수 있어 방어 효과가 일시적입니다.
- **IoA (Indicators of Attack — 실시간/행위 중심)**: 공격의 목표와 전술(예: `winword.exe`가 자식 프로세스로 `cmd.exe` 또는 `powershell.exe`를 생성한 뒤 외부로 비표준 포트 연결 시도). 공격자가 툴 이름을 바꿔도 행위 자체는 바꾸기 어렵습니다.
- **David Bianco's Pyramid of Pain (하위 → 상위 순서)**: Hash Values(쉬움) → IP Addresses → Domain Names → Network/Host Artifacts → Tools → **TTPs (Tactics, Techniques, and Procedures — 공격자에게 가장 큰 고통을 주는 최상위 방어 계층)**.

### 7.2 위협 인텔리전스 공유 표준 (`STIX` / `TAXII`) & 가설 기반 위협 헌팅

- **STIX (Structured Threat Information Expression)**: 사이버 위협 인텔리전스(공격자, IoC, TTP, 캠페인 관계)를 표현하는 표준 JSON 스키마 언어.
- **TAXII (Trusted Automated Exchange of Intelligence Information)**: HTTPS 기반으로 STIX 데이터를 조직 간에 자동 송수신(Push/Pull)하는 전송 프로토콜.
- **위협 헌팅 프로세스**: SIEM 경보가 울리기 전, 분석가가 능동적으로 **"공격자가 `certutil`이나 DNS 터널링으로 데이터를 유출하고 있을 것이다"** 라는 **가설(Hypothesis)** 을 세우고 엔드포인트/네트워크 데이터를 역추적해 잠복 위협(Dwell Time)을 단축합니다.

---

## 8. 실전 로그 판독 · 방화벽 ACL 디버깅 · 패킷 분석 Lab

### 8.1 시험 빈출 로그 & 방화벽 룰 트러블슈팅

```text
# [예시 1] 웹 서버 액세스 로그에서 공격 패턴 판독
203.0.113.45 - - [22/Oct/2026:03:14:09 +0000] "GET /api/user?id=1%27%20UNION%20SELECT%20username,password%20FROM%20users-- HTTP/1.1" 200 4821 "-" "sqlmap/1.8"
203.0.113.45 - - [22/Oct/2026:03:14:12 +0000] "GET /download?file=../../../../etc/shadow HTTP/1.1" 403 162 "-" "curl/8.5.0"
198.51.100.88 - - [22/Oct/2026:03:15:01 +0000] "POST /login HTTP/1.1" 401 310 "-" "python-requests/2.31.0"
```
- **해석 포인트**:
  1. 첫 번째 줄은 `UNION SELECT` 구문과 `sqlmap` 에이전트가 보이고 응답 코드가 **`200 OK` (바이트 4821)** 이므로 **SQL Injection 공격이 실제로 성공하여 데이터가 유출되었음**을 의미합니다! (`403`이나 `404`가 아닌 `200` 응답이 가장 위험!)
  2. 두 번째 줄은 `../../../../etc/shadow` 경로 탐색(**Path Traversal**) 시도이나 `403 Forbidden` 으로 차단됨.
  3. 세 번째 줄은 `python-requests` 자동화 스크립트로 `/login` 엔드포인트에 `401 Unauthorized` 반복 발생 시 **Credential Stuffing 또는 Password Spraying** 의심.

```text
# [예시 2] 방화벽 ACL 순서(Top-Down First Match) 오류 디버깅
10  DENY   TCP  10.20.0.0/16  ANY        EQ 443
20  PERMIT TCP  10.20.5.10/32 172.16.1.5 EQ 443
30  DENY   IP   ANY           ANY
```
- **해석 포인트**: 방화벽 ACL은 **위에서 아래로 순차 평가하며 첫 번째 일치 규칙(First Match)** 을 적용하고 즉시 평가를 중단합니다. 위 설정에서는 10번 줄이 `10.20.0.0/16` 전체의 443 트래픽을 먼저 거부하므로, 20번 줄의 특정 관리자 PC(`10.20.5.10`) 허용 규칙은 **영원히 도달하지 못하는 Shadowed Rule(죽은 규칙)** 이 됩니다. **가장 구체적인(Specific) `PERMIT` 규칙을 반드시 상단에 배치**해야 합니다!

### 8.2 리눅스 침해 사고 현장 초기 대응(Live Triage) CLI 플레이북

```bash
# 1. 현재 활성 네트워크 연결 및 비정상 아웃바운드 C2 통신 확인 (PID/프로세스명 포함)
ss -tunap | grep ESTAB

# 2. 실행 파일 바이너리가 디스크에서 삭제되었는데 메모리에서만 실행 중인 의심 프로세스 탐지
ls -la /proc/*/exe 2>/dev/null | grep "(deleted)"

# 3. 지속성(Persistence) 메커니즘 점검: cron 작업, systemd 서비스, SSH authorized_keys 확인
ls -la /etc/cron* /var/spool/cron/crontabs/
systemctl list-unit-files --state=enabled --type=service
find /home /root -name "authorized_keys" -exec ls -la {} +

# 4. 포렌식 무결성 확보: 디스크 이미지 획득 및 즉시 SHA-256 해시 봉인
dd if=/dev/nvme0n1p1 of=/mnt/forensic_usb/evidence_disk.raw bs=4M conv=noerror,sync status=progress
sha256sum /mnt/forensic_usb/evidence_disk.raw > /mnt/forensic_usb/evidence_disk.raw.sha256
```

---

## 9. 디지털 포렌식, 이메일 보안 및 취약점 관리 운영 심화

### 9.1 이메일 보안 3종 세트 (`SPF` · `DKIM` · `DMARC`) 장애 판독

| 프로토콜 | 검증 대상 | DNS 레코드 예시 및 역할 |
| :--- | :--- | :--- |
| **SPF** (Sender Policy Framework) | **발신 서버 IP 주소** (Envelope From / Return-Path) | `v=spf1 ip4:198.51.100.10 include:_spf.google.com -all` (`-all`: HardFail, `~all`: SoftFail) |
| **DKIM** (DomainKeys Identified Mail) | **메시지 본문/헤더의 암호화 전자서명** (개인키 서명 → DNS 공개키 검증) | 메일 포워딩 중에도 본문이 변조되지 않았다면 무결성 유지(SPF가 깨져도 DKIM으로 통과 가능) |
| **DMARC** | **Header `From:` 도메인과 SPF/DKIM 도메인 일치(Alignment)** + 실패 시 처리 정책 | `v=DMARC1; p=reject; rua=mailto:dmarc@corp.com` (`p=none` 모니터링 → `quarantine` 격리 → `reject` 거부) |

> **🎯 실전/시험 함정**: 공격자가 `Return-Path` 는 자기 도메인(`evil.com`)으로 설정해 SPF를 통과시킨 뒤, 화면에 보이는 `From:` 헤더만 `ceo@victim-corp.com` 으로 위조하는 경우 **SPF 단독으로는 막지 못합니다**. 이를 차단하려면 `From:` 도메인과 SPF/DKIM 도메인 일치를 강제하는 **DMARC (`p=reject`)** 가 반드시 필요합니다.

### 9.2 침투 테스트 단계 & 정찰(Reconnaissance) 기법

- **Passive Reconnaissance (수동 정찰)**: 표적 시스템에 직접 패킷을 보내지 않고 OSINT(Open-Source Intelligence) 수집 — WHOIS, DNS/MX 조회, Shodan, Google Dorking, GitHub 유출 키 검색, Wayback Machine.
- **Active Reconnaissance (능동 정찰)**: 표적 포트 스캔(`nmap`), 배너 그래빙(Banner Grabbing), 디렉터리 브루트포싱(경보 발생 가능).
- **Lateral Movement & Post-Exploitation 용어**:
  - **Pivoting**: 초기 침투한 호스트(Jump Box)를 경유해 외부에서 직접 닿지 않는 내부 망 서브넷을 스캔·공격.
  - **Persistence**: 재부팅 후에도 접근을 유지하기 위해 스케줄 작업, 레지스트리 Run 키, 웹셸, 신규 관리자 계정 생성.
  - **Exfiltration**: 수집한 데이터를 DNS 터널링, ICMP, HTTPS 등으로 외부 유출.

### 9.3 Domain 4 핵심 오답 함정 & 오탐/미탐 매트릭스

| 개념 / 상황 | 정답 판단 | 시험 함정 주의사항 |
| :--- | :--- | :--- |
| **False Positive vs False Negative** | 오탐(FP): 안전한데 경보 / **미탐(FN): 실제 공격인데 탐지 실패** | 보안 사고 관점에서 더 치명적인 것은 **False Negative(미탐)** 이며, 운영 피로도(Alert Fatigue)의 주원인은 **False Positive(오탐)** 임 |
| **Containment 시 전원 처리** | **네트워크 격리(Unplug/EDR Isolate)** 후 메모리 덤프 | 랜섬웨어나 침해 발생 시 **즉시 전원 코드를 뽑으면 RAM의 복호화 키·프로세스 증거가 영구 소실**됨 |
| **Eradication vs Recovery** | Eradication: 백도어·악성코드·침투 원인 제거 / Recovery: 정상 복구·재가동 | 백도어를 제거하지 않고 백업만 덮어쓰면 **즉시 재감염**되므로 반드시 Eradication(근절) 및 패치 완료 후 Recovery 수행 |
| **Tabletop Exercise vs Simulation** | Tabletop: 회의실에서 시나리오 기반 **토론형 도상 훈련** | 실제 운영 시스템에 영향 없이 프로세스·역할 병목을 점검하는 가장 저비용·저위험 IR 훈련 방식 |
| **SOAR Playbook 적용 대상** | 반복적·정형화된 Tier-1 대응 (피싱 이메일 헤더 분석, 알려진 C2 IP 차단) | 중대 의사결정(전체 사내망 차단, 법 집행기관 신고 등)은 자동화하지 않고 **Human Approval 단계**를 유지 |

---

## 10. Active Directory 공격 탐지 · 엔드포인트 보안 및 취약점 생애주기 운영

### 10.1 Windows / Active Directory 핵심 침해 기법과 SOC 탐지 포인트

엔터프라이즈 보안 운영(SOC) 시험에서는 Windows 및 Active Directory 환경에서 발생하는 자격증명 탈취와 권한 상승 공격을 로그·도구 수준에서 식별할 수 있어야 합니다.

| 공격 기법 | 동작 메커니즘 | 핵심 탐지 로그 / 이벤트 | 근본 완화 통제 |
| :--- | :--- | :--- | :--- |
| **Pass-the-Hash (PtH)** | 평문 비밀번호를 크래킹하지 않고 LSASS 메모리에서 추출한 NTLM 해시 자체로 SMB/WinRM 인증 | 비정상 호스트 간 NTLM 로그인(`Event ID 4624` Logon Type 3/9), LSASS 메모리 접근(Sysmon `Event ID 10`) | **Windows Credential Guard** (VBS 기반 LSASS 격리), NTLM 비활성화 및 Kerberos 강제 |
| **Kerberoasting** | 일반 도메인 계정이 SPN이 등록된 서비스 계정의 TGS 티켓(`RC4` 암호화)을 요청 후 오프라인 크래킹 | 단시간 내 다수의 `Event ID 4769` 발생 + Ticket Encryption Type이 **`0x17` (RC4-HMAC)** 인 경우 | **gMSA (Group Managed Service Account)** 사용, 25자 이상 무작위 비밀번호, **AES-256 Kerberos 강제** |
| **DCSync Attack** | 공격자가 도메인 컨트롤러(DC)인 것처럼 위장해 `DRSUAPI` 복제 프로토콜로 krbtgt 포함 전체 계정 해시 복제 | 비-DC 컴퓨터/계정에서 `Event ID 4662` (`DS-Replication-Get-Changes-All` GUID 접근) | 도메인 복제 권한(`Replicating Directory Changes All`)을 오직 DC 계정으로만 제한, Tier-0 분리 |
| **Password Spraying** | 계정 잠금(Account Lockout)을 피하기 위해 다수의 계정에 대해 1~2개의 흔한 비밀번호(`Summer2026!`)만 시도 | 다수 계정에 걸쳐 동일 출발지 IP에서 짧은 시간 내 `Event ID 4625` 발생 (단일 계정 반복 아님!) | Smart Lockout, FIDO2/Passwordless 전환, 비정상 다중 계정 실패 SIEM 상관분석 |

### 10.2 엔드포인트 보안 스택 심화: EDR · HIDS · Application Allowlisting

- **Application Allowlisting (예: Windows AppLocker / WDAC)**: 블랙리스트(알려진 악성코드만 차단)와 달리, **신뢰할 수 있는 디지털 서명 또는 해시가 일치하는 바이너리만 실행을 허용**하고 그 외 모든 미승인 스크립트/실행 파일을 차단합니다(랜섬웨어 및 제로데이 차단 효과가 가장 강력함).
- **Quarantine & Remediation Workflow**: 단말 보안 태세(패치 레벨, 디스크 암호화, EDR 에이전트 상태)가 기준 미달일 때 NAC가 검역 VLAN으로 격리하고, 패치 서버 접근만 허용해 자동 치료(Remediation) 완료 후 정상 망으로 복귀시킵니다.

### 10.3 실전 SIEM 상관분석(SPL/KQL 스타일) 및 패킷 분석 Lab

```text
# [KQL 예시] 10분 내 5회 이상 로그인 실패(4625) 직후 동일 IP에서 로그인 성공(4624) 탐지 (Brute-force 성공 의심)
SecurityEvent
| where TimeGenerated > ago(1h)
| where EventID in (4625, 4624)
| summarize
    FailCount = countif(EventID == 4625),
    SuccessCount = countif(EventID == 4624),
    TargetAccounts = make_set(Account)
  by IpAddress, bin(TimeGenerated, 10m)
| where FailCount >= 5 and SuccessCount >= 1
```

```bash
# [tcpdump & tshark] 의심스러운 DNS 터널링(비정상적으로 긴 서브도메인 질의 또는 대량 TXT 레코드) 탐지
tshark -r capture.pcap -Y "dns.qry.name" -T fields -e ip.src -e dns.qry.name -e dns.qry.type \
  | awk 'length($2) > 50 {print "SUSPICIOUS_LONG_DNS:", $0}'

# [auditd] 리눅스 서버에서 /etc/shadow 읽기/쓰기 시도 실시간 감사 규칙
auditctl -w /etc/shadow -p rwa -k shadow_access
ausearch -k shadow_access -ts today
```

---

## 11. 자동화(SOAR) · 위협 인텔리전스 운영 및 보안 지표(Metrics)

### 11.1 SOC 핵심 운영 지표 4종과 개선 레버

1. **MTTD (Mean Time to Detect)**: 공격 발생 시점부터 SOC가 침해를 인지하기까지의 평균 시간 → **SIEM 정규화, Sigma 룰 정교화, EDR 텔레메트리 통합(XDR)** 으로 단축.
2. **MTTR (Mean Time to Respond / Contain)**: 탐지 후 격리·초기 봉쇄 완료까지의 평균 시간 → **SOAR 자동 플레이북(원클릭 EDR 격리, IdP 세션 폐기)** 으로 단축.
3. **Dwell Time (잠복 기간)**: 공격자가 초기 침투한 후 탐지·제거될 때까지 내부에 머문 총 기간 → **가설 기반 위협 헌팅(Threat Hunting)** 과 Honeypot/Deception 배치로 축소.
4. **False Positive Rate (오탐률)**: 전체 경보 중 실제 위협이 아닌 비율 → **SIEM 튜닝, 자산 중요도 기반 컨텍스트 보강(UEBA), 인증된 취약점 스캔(Credentialed Scan)** 으로 감소.

> **🎯 실전/시험 함정**: 취약점 관리 팀이 스캔 결과에서 **1,000개의 High 취약점**을 발견했으나 인력이 부족할 때, 모든 서버를 무작정 순서대로 패치하는 것은 오답입니다. **① 인터넷 노출 여부(Attack Surface) ② CISA KEV 등재 여부(실제 악용 중) ③ 자산의 비즈니스 중요도(Asset Criticality)** 를 결합한 **Risk-Based Vulnerability Management (RBVM)** 순서로 우선순위를 지정해야 합니다.


---

## 12. 메모리 포렌식(`Volatility 3`) 및 엔드포인트 텔레메트리 심화

### 12.1 `Volatility 3` 라이브 메모리 포렌식 트리아지 워크플로우

디스크 포렌식만으로는 디스크에 파일을 남기지 않는 **Fileless 악성코드**, 암호화 키, 메모리 주입(Process Hollowing / Reflective DLL Injection)을 찾아낼 수 없습니다. 물리 RAM 덤프(`.raw` / `.vmem` / `.lime`)를 확보한 후 **Volatility 3** 로 분석합니다.

```bash
# 1. 실행 중이던 프로세스 목록 및 부모-자식 프로세스 계층 트리 확인 (비정상 자식 프로세스 식별)
vol -f memdump.raw windows.pslist
vol -f memdump.raw windows.pstree

# 2. 프로세스 실행 당시의 전체 명령행 인자(Command Line) 추출 (-EncodedCommand 등 포착)
vol -f memdump.raw windows.cmdline

# 3. 덤프 시점의 활성 TCP/UDP 소켓 및 리스닝 포트 확인 (C2 IP 연결 프로세스 PID 매핑)
vol -f memdump.raw windows.netscan

# 4. 코드 인젝션(RWX 보호 속성을 가진 숨겨진 실행 메모리 영역 및 MZ 헤더) 탐지
vol -f memdump.raw windows.malfind

# 5. 메모리 내 레지스트리 하이브에서 NTLM/도메인 캐시 해시 및 LSA 시크릿 추출 검증
vol -f memdump.raw windows.hashdump
vol -f memdump.raw windows.lsadump

# [Linux 메모리 덤프 분석 예시] 실행 프로세스, Bash 히스토리, 열린 파일/소켓 확인
vol -f linux_mem.lime linux.pslist
vol -f linux_mem.lime linux.bash
vol -f linux_mem.lime linux.lsof
```

- **분석가 판독 포인트**: `windows.pstree` 에서 `winword.exe` → `cmd.exe` → `powershell.exe` 흐름이 보이거나, 정상 경로(`C:\Windows\System32\svchost.exe`)가 아닌 `C:\Users\Public\svchost.exe` 가 실행 중이고 `windows.malfind` 에서 `PAGE_EXECUTE_READWRITE` 영역에 `4D 5A` (`MZ` PE 헤더)가 발견되면 100% 메모리 인젝션 침해입니다.

### 12.2 Windows Security Event ID · Sysmon · Linux Audit 심층 매트릭스

| 이벤트 소스 / ID | 이벤트 명칭 | 핵심 판독 필드 및 보안 의미 | 탐지 가능한 대표 공격 |
| :--- | :--- | :--- | :--- |
| **Win Sec `4624`** | 계정 로그온 성공 | **Logon Type** 구분 필수: `2`(로컬 콘솔), **`3`**(SMB/네트워크), `7`(잠금 해제), **`9`**(NewCredentials — RunAs/PtH), **`10`**(RDP 원격 데스크톱) | 외부 침입자의 RDP(`10`) 또는 SMB(`3`) 측면 이동 |
| **Win Sec `4625`** | 계정 로그온 실패 | 실패 사유(`Status`: `0xC000006A` 비밀번호 오류, `0xC0000064` 계정 없음, `0xC0000234` 계정 잠금) | Brute Force / **Password Spraying** |
| **Win Sec `4672`** | 특수 관리자 권한 할당 | `SeDebugPrivilege`(프로세스 메모리 덤프 가능!) 등 민감 권한 부여 | 관리자 탈취 또는 권한 상승 직후 행위 |
| **Win Sec `4688`** | 새 프로세스 생성 | `Creator Process Name`(부모) + `Process Command Line`(명령행 로깅 활성화 필수) | LotL, `certutil`, 난독화된 PowerShell 실행 |
| **Win Sec `4768` / `4769`** | Kerberos TGT / TGS 발급 | `4769` 내 `Ticket Encryption Type == 0x17`(RC4) 다량 발생 시 주의 | **Kerberoasting** (`4769`), Golden Ticket 이상 징후(`4768` 없는 `4769`) |
| **Win Sec `4776`** | NTLM 자격증명 검증 | DC가 NTLM 인증을 검증한 이력 (`Logon Workstation`) | Pass-the-Hash, NTLM 다운그레이드 공격 |
| **Win Sec `1102` / `7045`** | 감사 로그 삭제 / 신규 서비스 설치 | `1102`(Security 로그 초기화), `7045`(PsExec/악성 드라이버 서비스 등록) | **Anti-Forensics(흔적 인멸)** 및 Persistence 확보 |
| **Sysmon `ID 1` / `3` / `7`** | 프로세스 생성 / 네트워크 연결 / 이미지 로드 | `1`(해시·부모 포함), `3`(프로세스별 목적지 IP/포트), `7`(서명 없는 DLL 로드) | C2 통신 프로세스 추적, DLL Sideloading |
| **Sysmon `ID 8` / `10` / `11` / `22`** | 원격 스레드 / 프로세스 접근 / 파일 생성 / DNS 질의 | `8`(CreateRemoteThread), **`10`(TargetImage=`lsass.exe`)**, `11`(랜섬웨어/드롭퍼), `22`(DNS 쿼리 프로세스) | Mimikatz **LSASS 덤프(`ID 10`)**, 프로세스 인젝션(`ID 8`) |

```bash
# [Linux Systemd & Auditd 포렌식] 최근 2시간 내 SSH 인증 실패 및 sudo 권한 상승 추적
journalctl -u sshd --since "2 hours ago" | grep -E "Failed password|Accepted publickey|Invalid user"
ausearch -m USER_CMD,EXECVE -ts recent | aureport -x --summary
```

---

## 13. 탐지 엔지니어링 Lab: Splunk SPL · Sentinel KQL · Sigma 룰 작성 실전

### 13.1 고난도 위협 헌팅 쿼리 비교 (`Splunk SPL` vs `Microsoft Sentinel KQL`)

SOC 분석가는 단순 단일 경보가 아니라 시간창(Time Window)과 통계적 이상치를 결합해 **C2 비커닝(Beaconing)**, **Impossible Travel**, **Kerberoasting** 을 탐지합니다.

```text
# [Splunk SPL] 5분 내 단일 출발지 계정이 5개 이상의 서로 다른 SPN 서비스 티켓(4769, RC4=0x17)을 요청 -> Kerberoasting 탐지
index=wineventlog EventCode=4769 Ticket_Encryption_Type="0x17" Service_Name!="*$"
| bucket _time span=5m
| stats dc(Service_Name) as unique_spns, values(Service_Name) as spn_list, count by _time, Account_Name, Client_Address
| where unique_spns >= 5
```

```text
// [Microsoft Sentinel KQL] 동일 사용자가 30분 이내 서로 다른 두 국가(1,000km+ 거리)에서 로그인 성공 -> Impossible Travel 의심
SigninLogs
| where TimeGenerated > ago(24h) and ResultType == 0
| extend Country = tostring(LocationDetails.countryOrRegion)
| summarize Countries = make_set(Country), IPs = make_set(IPAddress),
            CountryCount = dcount(Country) by UserPrincipalName, bin(TimeGenerated, 30m)
| where CountryCount >= 2
```

### 13.2 Sigma 탐지 규칙 작성 및 오탐(False Positive) 튜닝 구조

Sigma 룰을 실무에 배포할 때는 정상 관리자 스크립트나 백업 에이전트로 인한 **Alert Fatigue** 를 막기 위해 `filter` (제외 조건)와 `falsepositives` 섹션을 반드시 포함해야 합니다.

```yaml
title: LSASS Memory Access by Non-System Process (Credential Dumping)
id: 7a3b9e1c-4d22-48f0-9b1e-8c9a12345678
status: stable
description: Detects potential Mimikatz or procdump credential dumping targeting lsass.exe via Sysmon Event ID 10
logsource:
  category: process_access
  product: windows
detection:
  selection:
    TargetImage|endswith: '\lsass.exe'
    GrantedAccess|contains:
      - '0x1010'
      - '0x1410'
      - '0x1FFFFF'
  filter_legit:
    SourceImage|startswith:
      - 'C:\Program Files\CrowdStrike\'
      - 'C:\Windows\System32\svchost.exe'
  condition: selection and not filter_legit
falsepositives:
  - Legitimate EDR/AV agents or Windows Defender scanning routines
level: critical
tags:
  - attack.credential_access
  - attack.t1003.001
```

---

## 14. 리스크 기반 취약점·패치 트리아지 플레이북 (`EPSS` · `CISA KEV` · `CVSS v4.0`)

### 14.1 CVSS v4.0 구조 변화 및 3대 우선순위 지표 결합

기존 CVSS v3.1은 기술적 심각도(Base Score)에만 치중해 실제 악용 가능성을 반영하지 못했습니다. **CVSS v4.0** 은 **Base + Threat(실제 위협 활동) + Environmental(조직 환경 중요도) + Supplemental(안전·자동화 여부)** 메트릭 그룹을 통해 `CVSS-B`, `CVSS-BT`, `CVSS-BTE` 로 맥락을 세분화합니다.

| 시나리오 사례 | CVSS 점수 | EPSS (30일 악용 확률) | CISA KEV 등재 | 자산 노출도 & 중요도 | 패치 우선순위 판정 |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **사례 A**: 외부 인터넷 노출 VPN 게이트웨이 RCE | **7.8 (High)** | **94%** | **Yes (실제 악용 중)** | 인터넷 DMZ / 전사 진입점 | **P0 — 최우선 긴급 패치 (24시간 이내)** |
| **사례 B**: 외부 노출 웹앱 내 OpenSSL DoS | **9.1 (Critical)** | **1.2%** | **No** | 인터넷 DMZ / PoC 코드 없음 | **P2 — 정기 패치 (7~14일) + WAF 모니터링** |
| **사례 C**: 에어갭 내부 공장 PLC 모니터링 서버 로컬 권한 상승 | **8.8 (High)** | **45%** | **No** | 내부 격리망 (물리 접근만 가능) | **P3 — 유지보수 창(Maintenance Window) 대기 / 보상 통제** |
| **사례 D**: 내부 HR DB 서버의 인증 우회 + SSRF **Vulnerability Chaining** | 개별 6.5 + 6.8 | **68%** | **Yes** | 핵심 PII DB / 결합 시 RCE 가능 | **P0/P1 — 즉시 긴급 패치 (취약점 연쇄 폭발 위험!)** |

- **Vulnerability Chaining (취약점 연쇄)**: 개별적으로는 Medium 등급인 두 취약점(예: SSRF + 내부 인증 미흡 관리자 API)이 결합되어 원격 코드 실행이나 전체 DB 탈취로 이어지는 현상입니다. 트리아지 시 단일 CVE 점수만 보지 말고 **공격 경로(Attack Path) 연쇄 효과**를 반드시 평가해야 합니다.

---

## 15. 침해 사고 봉쇄·근절·복구(`Containment / Eradication / Recovery`) 엣지 케이스 대응

### 15.1 랜섬웨어 볼륨 섀도 복사본(VSS) 파괴 및 클린 빌드 복구 원칙

현대의 RaaS(Ransomware-as-a-Service)는 암호화를 시작하기 전에 먼저 `vssadmin delete shadows /all /quiet` 및 백업 카탈로그 삭제 명령을 실행해 OS 내장 복구 지점을 파괴하고, 관리자 자격증명을 탈취해 NAS/클라우드 스냅샷까지 삭제합니다.

- **Eradication vs Inline Clean 함정**: 랜섬웨어나 APT 백도어에 감염된 서버에서 백신 치료(Inline Clean)만 돌리고 계속 운영하는 것은 금물입니다. 커널 루트킷, 숨겨진 WMI 영속성, 예약 작업이 남아 재감염될 수 있으므로 **포렌식 증거 확보(메모리·디스크 이미지) 후 검증된 골든 이미지(Golden Image)로 OS를 새로 구축(Rebuild from Scratch)** 하고, 오프라인/불변 백업(Immutable S3 Object Lock)에서 데이터만 복원해야 합니다.

### 15.2 클라우드 IAM Access Key 유출 시 긴급 봉쇄(Containment) CLI 플레이북

개발자가 GitHub 퍼블릭 레포지토리에 AWS Access Key(`AKIA...`)를 실수로 커밋하면 봇이 몇 분 내에 탈취해 암호화폐 채굴 EC2를 대량 생성하거나 S3 데이터를 탈취합니다. **주의할 점**: 단순히 Access Key만 비활성화해도 공격자가 그 전에 `sts:GetSessionToken` 이나 `AssumeRole` 로 발급받아 둔 **임시 STS 세션 토큰(최대 12~36시간 유효)** 은 계속 살아 있습니다!

```bash
# 1. 유출된 장기 IAM Access Key 즉시 비활성화 (삭제 전 포렌식 추적용으로 Deactivate 우선)
aws iam update-access-key \
  --user-name ci-deploy-bot \
  --access-key-id AKIAIOSFODNN7EXAMPLE \
  --status Inactive

# 2. 이미 발급된 임시 STS 세션까지 즉시 무효화하기 위해 aws:TokenIssueTime 기준 Deny 정책 부착
# (현재 시각 이전 UTC 타임스탬프에 발급된 모든 세션을 거부하는 AWSRevokeOlderSessions 인라인 정책 적용)
aws iam put-user-policy \
  --user-name ci-deploy-bot \
  --policy-name EmergencyRevokeOlderSessions \
  --policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Deny","Action":"*","Resource":"*","Condition":{"DateLessThan":{"aws:TokenIssueTime":"2026-12-22T04:00:00Z"}}}]}'

# 3. CloudTrail에서 유출 키로 수행된 비인가 API 호출(CreateUser, RunInstances, GetObject) 전수 추적
aws cloudtrail lookup-events \
  --lookup-attributes AttributeKey=Username,AttributeValue=ci-deploy-bot \
  --max-results 50
```

> **🎯 Domain 4 최종 시험 함정**:
> 1. "사고 대응 중 공격자가 사용 중인 피싱 서버의 악성 IP를 방화벽에서 차단하는 것은 PICERL 중 어느 단계인가?" → 피해 확산을 막는 **Containment(봉쇄)** 단계입니다.
> 2. "침해 사고 발생 후 언론사 보도 대응이나 규제 기관 통지는 누가 담당하는가?" → 보안 분석가가 임의로 외부에 발송하면 안 되며, 사전에 IR 계획에 지정된 **PR(홍보팀) · Legal(법무팀) · Executive Management** 의 승인과 공식 채널을 통해 수행해야 합니다.
> 3. "디지털 포렌식 증거 디스크 이미지를 분석할 때 원본 하드디스크에 직접 포렌식 툴을 실행해도 되는가?" → 절대 불가! 반드시 **하드웨어 Write Blocker(쓰기 방지 장치)** 를 연결해 비트스트림 복사본(Working Copy)을 만들고, 원본과 복사본의 **SHA-256 해시 일치**를 검증한 뒤 복사본으로만 분석해야 법정 증거 능력(Chain of Custody)이 유지됩니다.


---

## 16. 이메일 헤더 포렌식 · 패킷 C2 탐지 & Purple Team 검증 플레이북

### 16.1 피싱 / BEC 원시 이메일 헤더(Raw Header) 포렌식 판독법

SOC Tier-1/2 분석가가 가장 빈번히 수행하는 작업은 사용자 신고 피싱 메일의 원시 헤더(`.eml`)를 열어 **실제 발신 서버 경로와 SPF/DKIM/DMARC 정렬(Alignment)** 을 검증하는 것입니다.

```text
Return-Path: <bounce-991@promo-mailer-evil.xyz>
Received: from mail.promo-mailer-evil.xyz ([198.51.100.77])
        by mx1.corp-victim.com with ESMTPS id x8k291; Tue, 22 Dec 2026 03:10:12 +0000
Authentication-Results: mx1.corp-victim.com;
        spf=pass (promo-mailer-evil.xyz: 198.51.100.77 is authorized) smtp.mailfrom=promo-mailer-evil.xyz;
        dkim=pass header.d=promo-mailer-evil.xyz;
        dmarc=fail (p=REJECT dis=NONE) header.from=corp-victim.com
From: "CFO Alex Kim" <cfo@corp-victim.com>
Reply-To: <alex.kim.urgent@gmail.com>
Subject: [긴급/대외비] 금일 M&A 계약금 송금 요청
```

- **헤더 판독 4원칙**:
  1. **`Received:` 헤더는 아래(최초 발신지)에서 위(최종 수신 MX) 순서로 역추적**합니다. 공격자는 상단이나 가짜 `Received` 줄을 끼워 넣을 수 있으므로, 반드시 **우리 조직의 수신 서버(`mx1.corp-victim.com`)가 직접 기록한 첫 번째 `Received:` 줄의 출발지 IP(`198.51.100.77`)** 를 신뢰해야 합니다.
  2. **`spf=pass` + `dmarc=fail` 조합의 의미**: 공격자가 자기 도메인(`promo-mailer-evil.xyz`)으로 `Return-Path`와 DKIM을 정상 통과시켰더라도, 사용자 화면에 보이는 `From:` 도메인(`corp-victim.com`)과 불일치(**Alignment Failure**)하므로 **DMARC가 Fail** 됩니다. 만약 메일 게이트웨이가 `p=reject` 대신 모니터링 모드(`p=none` 또는 `dis=NONE`)로 되어 있었다면 이 위조 메일이 수신함으로 통과하게 됩니다!
  3. **`From:` vs `Reply-To:` 불일치**: 발신자는 사내 임원(`@corp-victim.com`)인데 회신 주소가 외부 무료 메일(`@gmail.com`)로 설정되어 있다면 전형적인 BEC 회신 탈취 수법입니다.

### 16.2 네트워크 C2 비커닝(Beaconing) 탐지 & Purple Team 검증 (`Atomic Red Team`)

- **C2 Beaconing 식별**: 감염 호스트의 악성코드는 방화벽이나 탐지를 피하기 위해 매 60초(±5초 Jitter)마다 외부 C2 서버로 작은 HTTPS/DNS 패킷을 주기적으로 보냅니다. NetFlow나 Zeek `conn.log` 에서 **동일 `(src_ip, dst_ip, dst_port)` 쌍의 연결 간격 표준편차가 매우 낮고(주기적) 전송 바이트 크기가 일정**한 패턴을 추적합니다.

```bash
# 1. tshark로 HTTP/TLS 비표준 User-Agent 및 의심 외부 IP별 패킷 통계 집계
tshark -r suspect_capture.pcap -Y "http.request" -T fields -e ip.src -e ip.dst -e http.host -e http.user_agent

# 2. TLS JA3/SNI(Server Name Indication) 추출로 암호화된 C2 도메인 및 비정상 인증서 확인
tshark -r suspect_capture.pcap -Y "tls.handshake.type == 1" -T fields -e ip.src -e ip.dst -e tls.handshake.extensions_server_name
```

- **Purple Team (Red + Blue 협업 검증)**: 방어팀(Blue)이 작성한 Sigma/KQL 탐지 룰이 실제로 작동하는지 확인하기 위해, 공격 시뮬레이션 프레임워크(예: **Atomic Red Team**, **CALDERA**)로 특정 MITRE ATT&CK 기법(`T1003.001` LSASS 덤프 등)을 격리된 테스트 호스트에서 실행한 뒤 **SIEM 경보 생성 여부와 탐지 지연 시간(MTTD)을 즉시 검증·튜닝**하는 폐루프(Closed-Loop) 운영이 현대 SOC 표준입니다.


### 16.3 SOAR 자동화 가드레일(Guardrails) & Blameless Postmortem 실전 체크리스트

SOAR 플레이북을 잘못 설계하면 정상 관리자 IP나 핵심 도메인 컨트롤러를 자동 차단해 오히려 자가 유발 서비스 장애(Self-Inflicted DoS)를 일으킬 수 있습니다.

1. **SOAR 자동 차단 예외(Allowlist) 및 Human-in-the-Loop 설계**:
   - **자동 실행(Zero-Touch)**: 알려진 외부 악성 C2 IP 차단, 의심 피싱 URL 샌드박스 분석, Tier-1 티켓 자동 보강(Whois/VirusTotal 조회).
   - **승인 게이트 필수(Approval Gate)**: 내부 핵심 서버(`Domain Controller`, `Payment-DB`) 격리, 임원 계정 강제 잠금, 사내 전체 방화벽 정책 변경, 법 집행기관/규제기관 외부 통보.
   - **보호 목록(Safelist)**: DNS 서버, SIEM 수집기, 백업 서버, 스캐너 IP는 자동 차단 대상에서 하드코딩으로 제외합니다.
2. **Lessons Learned (Blameless Postmortem) 5대 필수 항목**:
   - ① **타임라인 재구성(UTC 기준)**: 초기 침투(T0) → 탐지(MTTD) → 봉쇄(MTTR) → 근절·복구 시점 명시.
   - ② **근본 원인(Root Cause)과 탐지 공백(Detection Gap)**: 왜 초기 침투 시 경보가 울리지 않았는가?
   - ③ **통제 개선 액션 아이템**: 신규 Sigma/KQL 룰 등록, GPO/IAM 권한 축소, 담당자·기한 지정.
   - ④ **개인 비난 배제(Blameless Culture)**: 피싱 클릭 직원을 징계하는 데 그치지 않고 DMARC·FIDO2·이메일 격리 등 시스템적 방어선을 강화합니다.
