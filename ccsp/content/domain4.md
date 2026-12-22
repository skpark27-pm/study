# Domain 4: Cloud Security Operations (16%)

> **CCSP Domain 4**는 ISC2 CBK **Domain 5 (Cloud Security Operations — 16%)**에 해당합니다. 온프레미스 데이터센터 운영과 근본적으로 다른 **불변 인프라(Golden Image) 패치**, **가상 네트워크 모니터링(Flow Logs vs Traffic Mirroring)**, **EDoS 비용 마비 방어**, **멀티테넌트 제약 하 클라우드 포렌식**, **BCP/DRP(Failback Egress 포함)**, 그리고 **물리 데이터센터 보증(Tier I–IV · Clean Agent · SSD 파쇄)** 및 **모의해킹 Rules of Engagement**를 마스터합니다.

<figure class="textbook-figure">
  <img src="images/02_ccsp_secops_compliance_matrix.svg" alt="CCSP Cloud Security Operations, Forensics & Governance Control Matrix" />
  <figcaption><strong>[그림 2]</strong> CCSP 클라우드 보안 운영(Golden Image·Virtual TAP·EDoS), 디지털 포렌식 채증 및 BCP/DRP·감사 보증 매트릭스</figcaption>
</figure>

---

## 1. 클라우드 인프라 하드닝 · 불변 패치 · 네트워크 가시성 · DDoS/EDoS

### 1.1 전통적 패치 vs `CIS/STIG Golden Image` + `Immutable Infrastructure`

온프레미스에서는 가동 중인 서버에 SSH로 들어가 `apt upgrade`를 돌렸지만(Mutable Infrastructure), Auto-Scaling 그룹이 작동하는 클라우드에서 운영 중인 VM에만 패치를 하면 **트래픽 급증 시 새로 뜨는 VM이 여전히 미패치된 구버전 이미지로 부팅**됩니다!

* **클라우드 SecOps 표준 (Immutable Pipeline)**:
  1. **CIS Benchmarks / DISA STIG** 기준으로 보안 하드닝(불필요 포트/데몬 제거, 커널 강화, 에이전트 내장)된 **Golden Image(AMI / Managed Image)**를 CI 파이프라인에서 자동 빌드·스캔.
  2. 보안 패치나 설정 변경이 필요할 때 실행 중인 서버를 고치지 않고 새 Golden Image를 빌드한 뒤, **Blue/Green 또는 Rolling 교체**로 기존 VM을 종료하고 새 인스턴스로 대체.
  3. **Configuration Drift Auto-Remediation**: 누군가 콘솔에서 수동으로 보안 그룹 `0.0.0.0/0`을 열면 CSPM/이벤트 트리거가 즉시 차단·원복.

### 1.2 클라우드 네트워크 가시성: `Flow Logs` vs `Traffic Mirroring (Virtual TAP)`

| 비교 항목 | **VPC / NSG Flow Logs** | **Traffic Mirroring / Virtual TAP** |
| :--- | :--- | :--- |
| **수집 정보** | **L3/L4 메타데이터** (Src/Dst IP, 포트, 프로토콜, 바이트 수, ACCEPT/REJECT) | **전체 네트워크 패킷 페이로드(L2~L7 전체 복제)** |
| **주요 용도** | 비인가 포트 스캔, 비정상 대량 아웃바운드(Data Exfiltration), 방화벽 차단 감사 | **DPI(심층 패킷 분석), NIDS/Suricata 시그니처 탐지**, 암호화되지 않은 HTTP 인젝션 본문 포렌식 |
| **성능/비용 부하** | 매우 낮음 | 높음 (별도 미러링 NIC 대역폭 및 Suricata 분석기 VM 비용) |

> **🎯 실전/시험 함정**: 물리 스위치가 손에 닿지 않는 퍼블릭 클라우드에서 "하드웨어 네트워크 탭(Physical TAP)이나 스위치 SPAN 포트를 연결해 패킷을 덤프하라"는 보기는 무조건 오답! 클라우드 네이티브 **`Traffic Mirroring (Virtual TAP)`**이 정답입니다.

### 1.3 DDoS Scrubbing & 클라우드 고유 위협 `EDoS (Economic Denial of Sustainability)`

* **Anycast Scrubbing**: L3/L4 볼류메트릭(SYN/UDP Flood) 공격을 전 세계 엣지 PoP으로 분산 흡수·정화(Scrubbing)하여 오리진까지 대역폭 고갈이 도달하지 않게 차단합니다.
* **EDoS (경제적 지속성 거부 공격)**: 클라우드의 무한 탄력성(Auto-Scaling)을 역이용해 봇넷으로 L7 API 비용이 많이 드는 검색/생성 요청을 대량 유발, 서비스가 죽지는 않더라도 **수억 원의 클라우드 컴퓨트/Egress 요금 폭탄을 발생시켜 기업을 재무적으로 파산시키는 공격**입니다.
  - **방어 4중 조합**: ① CDN/Edge 캐싱 + WAF Rate Limiting, ② Bot Mitigation(CAPTCHA/챌린지), ③ **Auto-Scaling 최대 인스턴스 상한(Max Capacity Cap)** 및 Billing Alert, ④ CSP DDoS Cost Protection 계약.

### 1.4 SIEM/SOAR 중앙 로깅 & `NTP/PTP` 시간 동기화

* **중앙 격리 로그 아카이브 (Central Security Account)**: 워크로드 계정과 분리된 보안 전용 계정에 `Write-Once(Append-only)`로 로그를 모아 워크로드 침해 시 공격자가 로그를 지우지 못하게 합니다.
* **NTP 시간 동기화의 절대성**: 전 세계 여러 클라우드 리전과 온프레미스 서버의 시스템 시계가 몇 초~몇 분만 어긋나도, **SIEM 상관분석과 디지털 포렌식 타임라인("공격자가 먼저 침투했는가, 방화벽 규칙이 먼저 풀렸는가")이 완전히 망가져 법정 증거 능력을 상실**합니다.

---

## 2. 클라우드 디지털 포렌식 · 침해 대응 · BCP/DRP 아키텍처

### 2.1 멀티테넌트 클라우드 포렌식의 제약과 정석 절차

온프레미스 포렌식에서는 침해 서버의 전원을 뽑고 하드디스크를 물리적으로 떼어내 이미지 복제(dd)를 뜨지만, **퍼블릭 클라우드에서는 타 테넌트 데이터와 프라이버시 보호 때문에 물리 디스크 압수나 CSP 공유 호스트 직접 접근이 법적·기술적으로 불가능**합니다!

```
[ 클라우드 라이브 포렌식 5단계 정석 ]
1. Isolation (격리): VM을 끄지 말고(RAM 증거 소멸 방지!) Security Group/NetworkPolicy로 네트워크만 차단
2. Snapshot & RAM Dump: CSP API로 디스크 볼륨 스냅샷 + 라이브 메모리(RAM) 덤프 획득
3. Metadata & Control Plane Logs: CloudTrail/Activity Log, Flow Logs, IAM 호출 이력 수집
4. Integrity & Chain of Custody: 모든 아티팩트에 즉시 SHA-256 해시 생성 + 증거 인계 이력(누가/언제/어떻게) 서명 기록
5. Forensic Lab Analysis: 격리된 전용 보안 계정에 스냅샷을 복제 마운트하여 오프라인 분석 (원본 보존!)
```

### 2.2 Cloud BCP / DRP 특유 함정 (`Cloud-as-DR` Failback Egress 비용 & 단일 계정 위험)

* **Cloud-as-DR 비용 모델**: 온프레미스 본사 장애 시 클라우드를 재해복구 센터로 쓰는 전략은 평상시 스토리지/Pilot Light 유지비가 극도로 저렴합니다. **단, 재해 복구 후 본사로 다시 데이터를 되돌리는 `Failback` 시 수십~수백 TB 데이터에 대한 막대한 클라우드 `Egress(송신) 비용`과 WAN 대역폭 병목**을 반드시 사전 산정해야 합니다.
* **단일 계정 백업 금지**: 랜섬웨어나 공격자가 프로덕션 클라우드 Root/Owner 권한을 쥐면 같은 계정 내 백업/스냅샷까지 1분 만에 전부 삭제합니다. 반드시 **Cross-Account / Cross-Region 격리 백업 + WORM Lock**을 적용합니다.
* **동적 자산(Ephemeral) 취약점 관리**: 1시간 만에 떴다 사라지는 오토스케일링 컨테이너/VM은 분기별 정적 IP 스캐너로 잡히지 않습니다. API 연동 **에이전트리스 CSPM + Attack Path 우선순위화**로 실시간 자산 인벤토리와 Misconfiguration을 동시에 통제해야 합니다.

### 2.3 Change Management (GitOps IaC 기반 Cab-less 거버넌스)

감사관이 요구하는 변경 통제(Who requested, Who peer-reviewed, What diff changed, When deployed)를 가장 완벽히 충족하면서도 배포 속도를 유지하는 방법은 **수동 콘솔 쓰기 권한을 차단하고 모든 변경을 Git PR + IaC(`Terraform`/`Bicep`) + OPA Policy Check + Peer Review로 자동 증적화**하는 것입니다.

---

## 3. 물리적·환경적 클라우드 데이터센터 보증 (Physical & Environmental Controls)

CCSP는 클라우드 시험이지만 **CSP 데이터센터 실사(Due Diligence) 및 하이브리드/프라이빗 클라우드 설계를 위해 데이터센터 물리·환경 통제**를 반드시 검증합니다.

### 3.1 Uptime Institute Data Center Tier I–IV & 중복성 표기

| Tier 등급 | 특성 및 중복성 표기 | 가용성 SLA | 핵심 특징 (시험 구분 포인트) |
| :--- | :--- | :---: | :--- |
| **Tier I** | Basic Capacity (**N**, 비이중화 단일 경로) | 99.671% | 전력/냉각 정비 시 **전체 셧다운 필수**, 단일 장애 시 중단 |
| **Tier II** | Redundant Capacity Components (**N+1** 컴포넌트만) | 99.741% | UPS/발전기 부품 일부는 N+1이나 **배전/냉각 경로(Path)는 단일** |
| **Tier III** | Concurrently Maintainable (**N+1** 컴포넌트 + 이중 배전 경로, 단 1개 활성) | 99.982% | **계획된 유지보수(Planned Maintenance) 시 무중단!** 단, 예기치 않은 사고 시 영향 가능 |
| **Tier IV** | **Fault Tolerant (2N 또는 2N+1 완전 이중화 능동 경로)** | **99.995%** | **계획 정비는 물론 예기치 않은 단일 물리 사고(Fault) 발생 시에도 완전 무중단!** |

### 3.2 물리 접근 통제 & 환경/화재 진압 & 미디어 파기 (HDD vs SSD)

1. **다층 물리 접근 통제 (Layered Physical Security)**:
   - 외곽 펜스·차량 차단 볼라드(Bollard) → 경비 초소 → 출입 뱃지 + **생체 인식(Biometrics)** → **Mantrap(이중문 인터록 — Tailgating/꼬리물기 원천 차단)** → 랙 케이지 잠금 + **직무 분리(Separation of Duties)** + CCTV 감사 로그.
   - **CSP 현장 감사 불가 원칙**: 하이퍼스케일 CSP는 보안 및 타 고객 프라이버시 보호를 위해 고객 직원의 데이터센터 직접 방문 감사를 불허하므로 **SOC 2 Type II / ISO 27001 제3자 감사 보고서**로 물리 통제를 검증합니다.
2. **환경 및 공조 (HVAC · 전력 · 화재)**:
   - **ASHRAE 권장 온습도**: 너무 건조하면(낮은 습도) **정전기(ESD)**로 기판이 손상되고, 너무 습하면(높은 습도) **결로 및 부식(Corrosion)**이 발생합니다. 보통 상대습도 40~60%(ASHRAE 권장 18~27°C) 및 **Hot/Cold Aisle Containment**(냉기/열기 통로 분리)로 냉각 효율을 극대화합니다.
   - **화재 진압 (Fire Suppression)**:
     - **Clean Agent (FM-200, Novec 1230, Inergen)**: 물이나 잔여물 없이 화학 반응/산소 희석으로 불을 끄며 **사람이 있는 구역에도 안전**(과거 Halon은 오존층 파괴로 금지, CO₂는 무인실 전용 — 질식 위험!).
     - **Pre-action Sprinkler (준비작동식 스프링클러)**: 평소 배관에 물이 차 있지 않고 **열+연기 이중 센서 감지 시에만** 밸브가 열려 오작동 침수(Wet-pipe 위험)를 방지.
3. **고장 매체 폐기 (HDD vs SSD — 시험 단골 함정!)**:
   - **Degaussing (자기장 소거)**: HDD와 자기 테이프에는 유효하지만, **플래시 메모리 기반 SSD / NVMe에는 자기장이 전혀 작동하지 않아 데이터가 그대로 남습니다!**
   - 따라서 CSP 시설 내 고장 난 **SSD는 반드시 `Crypto-erase` 또는 물리적 파쇄(`Shredding / Pulverizing / Destroy`)**를 수행해야 하며, 고장 디스크를 제조사 RMA 교체를 위해 그대로 데이터센터 밖으로 반출해서는 안 됩니다.

---

## 4. 위협 헌팅 (`STIX`/`TAXII` · `MITRE ATT&CK`) & 모의해킹 (`Rules of Engagement`)

* **클라우드 모의해킹 (Penetration Testing) 절대 수칙**:
  - 고객은 오직 **자신이 소유·제어하는 테넌트 범위(VM, 웹앱, API, S3)** 내에서만 테스트할 수 있으며, CSP의 **Authorized Services 및 Rules of Engagement**를 준수해야 합니다.
  - **절대 금지 대상**: CSP 공유 하이퍼바이저, 타 테넌트 IP, CSP DNS/제어 평면, 그리고 사전 승인 없는 **볼류메트릭 DDoS 시뮬레이션** (위반 시 즉시 계정 정지 및 법적 제재!).
* **위협 인텔리전스 & 헌팅**:
  - **STIX** (위협 정보 표현 표준 JSON 포맷) + **TAXII** (STIX 데이터를 자동 교환하는 전송 프로토콜)를 SIEM에 연동합니다.
  - **MITRE ATT&CK for Cloud**: `Cloud Account Discovery`, `Steal Application Access Token`, `Implant Internal Image` 같은 클라우드 특화 TTP 기반 능동적 위협 헌팅과 **Chaos Engineering (Game Days)**으로 가용성 및 탐지 규칙을 상시 검증합니다.

### 4.1 [실전 운영 랩] 클라우드 불변 패치 파이프라인 · SIEM 중앙 격리 아키텍처 · 물리/DR 검증표

온프레미스 운영 습관을 그대로 클라우드에 들고 오면 **Auto-Scaling 시 미패치 VM 부활**, **동적 자산 스캔 누락**, **포렌식 증거 소멸**, **Failback Egress 요금 폭탄**이라는 4대 운영 재앙이 발생합니다.

```yaml
# [Lab 4.1] 클라우드 SecOps 자동 교정(Auto-Remediation) & 격리 포렌식 SOAR 런북 흐름 예시
playbook: cloud-compromised-vm-forensics-and-isolation
trigger:
  source: GuardDuty / Defender / SIEM_Correlation
  finding: "CryptoMining_or_Outbound_C2_Detected"
steps:
  1_preserve_volatility:
    action: "DO NOT STOP OR TERMINATE INSTANCE"  # RAM 내 파일리스 악성코드/키 보존!
  2_network_quarantine:
    action: "Attach Quarantine SecurityGroup (Deny All Ingress & Egress)"
  3_acquire_evidence:
    action: "Create EBS/Disk Volume Snapshot + Trigger SSM/Agent Memory Dump + Export Flow/ControlPlane Logs"
  4_integrity_and_custody:
    action: "Compute SHA-256 hashes -> Copy snapshots to Isolated Security Forensics Account -> Log Chain of Custody"
  5_eradicate_and_rotate:
    action: "Revoke IAM Role Sessions & Rotate Exposed Keys -> Redeploy from Hardened Golden Image"
```

#### 클라우드 SecOps · 물리 데이터센터 · BCP/DRP 종합 의사결정 매트릭스

| 운영 / 물리 / DR 상황 | 잘못된 대응 (함정) | CCSP 최적 SecOps & 물리/DR 해법 | 핵심 근거 |
| :--- | :--- | :--- | :--- |
| **오토스케일링 그룹 50대 VM에 치명적 OpenSSL CVE 긴급 패치 적용** | 가동 중 VM에 SSH 접속 후 수동 `apt upgrade` | **Golden Image(CIS/STIG) 재빌드 + Immutable Blue/Green 교체** | 수동 패치 시 새로 스케일아웃되는 VM이 구버전 취약 이미지로 부팅됨 |
| **가상 네트워크 내 HTTP 패킷 본문(DPI) 침입 탐지(Suricata NIDS) 수행** | VPC Flow Logs만 수집 또는 물리 스위치 SPAN 요청 | **`Traffic Mirroring (Virtual TAP)`** | Flow Logs는 L3/L4 메타데이터만 기록, 물리 TAP은 클라우드에서 불가 |
| **L7 API 봇넷 공격으로 Auto-Scaling이 무한 확장되어 수억 원 청구 위협** | Auto-Scaling Max 해제 + 단순 L4 방화벽 | **`EDoS` 방어 (Edge 캐싱 + WAF Rate Limit + Auto-Scaling Max Cap + DDoS 비용 보호)** | 가용성은 버텨도 경제적 파산(EDoS)을 당하는 클라우드 고유 위협 차단 |
| **계획 정비뿐 아니라 예기치 않은 단일 전력/냉각 사고에도 무중단 데이터센터 요건** | Tier II / Tier III (`N+1`) | **Uptime Institute `Tier IV` (`2N / 2N+1` Fault Tolerant, 99.995%)** | Tier III는 계획 정비만 무중단(Concurrently Maintainable), Tier IV가 단일 장애 내결함성 |
| **데이터센터 내 고장 난 NVMe SSD 폐기 처리 (타 고객 데이터 잔류 방지)** | **Degaussing (자기장 소거)** 후 제조사 RMA 반출 | **시설 내부에서 `Crypto-erase` 또는 물리 파쇄(`Shredding / Destroy`)** | Degaussing은 HDD에만 유효하고 NAND 플래시 SSD에는 전혀 효과 없음! |
| **유인 서버실 화재 진압 설비 선정 (장비 손상 및 인명 피해 동시 방지)** | Wet-pipe 스프링클러 또는 CO₂ 가스 | **`Clean Agent` (FM-200 / Novec 1230 / Inergen)** + **`Pre-action` 스프링클러** | Wet-pipe는 오작동 침수, CO₂는 인명 질식 위험; Clean Agent가 표준 |
| **온프레미스 본사 장애 시 클라우드로 페일오버(Cloud-as-DR) 후 정상화 시 복귀** | 평상시 유지 비용만 예산에 반영 | **복구 후 본사로 대용량 데이터를 되돌리는 `Failback Egress 비용` & 대역폭 사전 산정** | 클라우드 Ingress는 무료이나 대규모 Failback Egress는 막대한 비용·시간 소요 |

#### 시간 동기화(`NTP`) & 동적 자산(`Ephemeral`) 취약점 관리 체크리스트
* **NTP/PTP 동기화**: 클라우드 리전 간·온프레미스 간 로그 시계가 1분만 어긋나도 SIEM 공격 타임라인 인과관계가 뒤집혀 포렌식 증거 능력이 붕괴됩니다. 모든 호스트와 로그 수집기는 동일한 Stratum 1/2 신뢰 NTP 소스를 강제해야 합니다.
* **Ephemeral 자산 취약점 관리**: 수명이 몇 분~수 시간인 서버리스/컨테이너/오토스케일링 VM은 분기별 정적 IP 스캐너로 탐지 불가능합니다. **클라우드 API 연동 에이전트리스 CSPM + CI/CD 이미지 스캔(Trivy/SCA) + Attack Path 우선순위화**로 지속적 모니터링(Continuous Monitoring)을 구현해야 합니다.

---

### 4.2 [심화 Case Study] 하이브리드 금융 기업 클라우드 SecOps · 포렌식 · BCP/DRP 감사 대응

금융 감독 당국 감사를 앞둔 기업이 **① 24×7 무중단 Tier IV 데이터센터 + 클라우드 Hybrid DR 운영**, **② 클라우드 내 암호화폐 채굴 침해 사고 포렌식 대응**, **③ 제3자 CSP 물리 보안 및 모의해킹 적법성 입증**을 동시에 해결해야 하는 종합 시나리오입니다.

1. **침해 사고 초동 조치 및 디지털 포렌식**:
   - SIEM(중앙 격리 Security Account, 모든 서버 **NTP/PTP 동기화**)에서 비정상 아웃바운드 C2 및 CPU 급증 경보가 울렸을 때, 운영팀이 습관대로 VM을 재부팅하거나 `Terminate`하면 **RAM 내 파일리스 악성코드와 복호화된 런타임 키 증거가 영구 증발**합니다.
   - 따라서 즉시 **네트워크 격리(Quarantine Security Group)**를 건 뒤 CSP API로 **Volume Snapshot + RAM 메모리 덤프**를 뜨고, CloudTrail/Flow Logs와 함께 **SHA-256 해시**를 생성해 **Chain of Custody** 문서에 인계 이력을 서명합니다.
2. **BCP/DRP 복원력 & Failback 비용 함정 해결**:
   - 온프레미스 시스템을 클라우드로 DR(`Cloud-as-DR`) 구성 시 평상시 비용은 저렴하지만, 실제 재해 복구 후 본사 복구 완료 시점에 수백 TB 데이터를 온프레미스로 다시 내려받는 **Failback 단계의 막대한 클라우드 Egress 비용과 전용선 대역폭 병목**을 예산·아키텍처에 반드시 사전 반영합니다.
   - 정기적인 **Chaos Engineering / Game Day** 훈련으로 이론상 RTO/RPO가 실제 장애 시에도 지켜지는지 실증합니다.
3. **CSP 물리 데이터센터 & 고장 SSD 보증**:
   - 하이퍼스케일 CSP 서버실은 타 테넌트 보호 때문에 고객 직원이 직접 들어가 생체인식·`Mantrap`·`Clean Agent(FM-200/Novec 1230)`·`Pre-action` 스프링클러·`Tier IV (2N+1)` 설비를 육안 실사할 수 없습니다. 대신 **독립 제3자 `SOC 2 Type II` 및 `ISO/IEC 27001` 감사 보고서**로 물리 통제와 고장 **SSD 물리 파쇄/Crypto-erase (Degaussing 금지!)** 절차를 증빙합니다.
4. **합법적 모의해킹 (Penetration Testing)**:
   - CSP 약관(**Rules of Engagement**)을 사전 확인하고, 자사가 제어하는 테넌트 자산(VM, Web, API)만 테스트하며 타 테넌트·공유 하이퍼바이저·사전 미승인 DDoS 플러딩은 절대 수행하지 않습니다.

---

## 5. Domain 4 실전 시험 함정 Top 5 요약

1. **"클라우드 침해 조사 시 VM을 즉시 종료(Stop/Terminate)하고 CSP에 물리 하드디스크 압수를 요청한다"** → ❌ VM 종료 시 휘발성 RAM 증거가 날아가며, 멀티테넌트 물리 디스크는 압수 불가! **네트워크만 격리 후 Volume Snapshot + RAM 덤프 + 해시/Chain of Custody**가 정석입니다.
2. **"고장 난 클라우드 데이터센터 SSD 드라이브를 Degaussing 처리해 데이터를 완전 소거했다"** → ❌ **SSD(플래시 메모리)는 자기장 Degaussing이 전혀 먹히지 않습니다!** 반드시 **물리적 파쇄(Destroy) 또는 Crypto-erase**가 필요합니다.
3. **"데이터센터 무인/유인 서버실 화재 진압에 인체에도 안전한 CO₂ 가스를 사용한다"** → ❌ CO₂는 산소를 치환해 **인명 질식 위험**이 있으므로 상주 가능 구역에는 **`Clean Agent` (FM-200 / Novec 1230 / Inergen)**를 사용해야 합니다.
4. **"클라우드 보안 강화를 위해 고객 감사팀이 CSP 데이터센터 서버실에 직접 들어가 생체인증 장비를 실사한다"** → ❌ 퍼블릭 CSP는 타 고객 프라이버시와 물리 보안상 현장 입장을 불허하므로 **독립 제3자 SOC 2 Type II / ISO 27001 감사 보고서**로 검증합니다.
5. **"클라우드 모의해킹 시 사전 고지 없이 CSP 로드밸런서에 50Gbps DDoS 부하를 쏴서 내성을 시험한다"** → ❌ CSP 공유 인프라에 피해를 주는 행위는 약관 위반 및 불법 공격으로 간주되므로 반드시 **Rules of Engagement 준수 및 Customer-controlled Scope 한정**으로 진행해야 합니다.

---

## 6. CCSP Domain 5 고난도 시나리오 오답 소거 드릴 (Decision Drills)

* **Drill 1 (데이터센터 환경 통제 — 저습도 vs 고습도)**: 데이터센터 내 HVAC 가습기가 고장 나 상대습도가 15% 이하로 떨어졌다. 가장 즉각적인 하드웨어 위협은 무엇인가?
  - **정답**: **정전기 방전(ESD — Electrostatic Discharge)**에 의한 서버 보드·메모리 소손! (반대로 습도가 70% 이상으로 치솟으면 결로와 금속 단자 부식/합선이 발생하므로 ASHRAE 권장 범위 유지가 필수입니다).
* **Drill 2 (생체인식 FAR vs FRR vs CER)**: CSP 데이터센터 물리 출입 생체 시스템의 임계치(Sensitivity)를 너무 엄격하게 높이면 어떤 현상이 발생하는가?
  - **정답**: **FRR (False Rejection Rate — 오거부율, Type I Error)**이 증가해 정상 출입 직원들이 반복 거부되어 운영이 지연되며, 반대로 임계치를 너무 느슨하게 낮추면 비인가자가 통과하는 **FAR (False Acceptance Rate — 오수락율, Type II Error)**이 증가해 보안이 뚫립니다. 두 곡선이 만나는 **CER (Crossover Error Rate = EER)**이 낮을수록 정밀한 생체 장비입니다.
* **Drill 3 (클라우드 DR 백업 복원 vs Failover 우선순위)**: 주 리전이 대지진으로 완전히 불능 상태가 되었을 때, 1년 전 감사 데이터 복원과 10분 내 실시간 주문 서비스 재개 중 각각 무엇을 써야 하는가?
  - **정답**: 10분 내 서비스 재개는 타 리전 **Warm Standby / Pilot Light + DB 자동 복제 페일오버**가 담당하고, 1년 전 시점 데이터 복원은 **Cross-Region 격리 백업(Immutable Archive)**이 담당합니다.
* **Drill 4 (클라우드 변경 관리 — Emergency Change 사후 통제)**: 새벽 2시 대규모 장애 복구를 위해 보안 담당자가 Break-glass 권한으로 프로덕션 클라우드 콘솔에 직접 들어가 방화벽 규칙을 수정했다. 장애 복구 직후 반드시 완료해야 할 CCSP 변경 관리 절차는?
  - **정답**: 긴급 변경(Emergency Change)이라 하더라도 복구 직후 **① 사후 변경 승인과 감사 로그 기록(Post-Implementation Review)**, **② 변경 내역을 Git IaC(Terraform/Bicep) 코드에 역반영**하여 구성 드리프트(Drift)를 제거하고, **③ Break-glass 임시 자격증명을 즉시 회수/회전**해야 합니다.
* **Drill 5 (Parallel Test vs Full Interruption Test)**: 클라우드 BCP/DRP 테스트 중 프로덕션 운영을 전혀 중단하지 않으면서 보조 리전 DR 시스템이 실제 부하와 트랜잭션을 처리할 수 있는지 검증하는 가장 현실적인 무중단 테스트 기법은?
  - **정답**: **Parallel Test (병행 테스트)** — 주 리전 프로덕션을 유지한 채 보조 리전 DR 환경에 실제/복제 트래픽을 병행 투입해 성능·정합성을 검증합니다(Full Interruption Test는 주 시스템을 실제 끄므로 최고 현실성이지만 장애 유발 위험이 큼).
* **Drill 6 (클라우드 보안 운영의 Threat Hunting vs Reactive Alerting)**: SIEM이 기존 알려진 공격자 IP 목록(IOC)만 차단하는 수준을 넘어, 공격자가 정상 IAM 자격증명을 탈취해 `GetCallerIdentity` → `ListBuckets` → `CreateAccessKey` 순으로 정찰하는 행위(TTP)를 사전에 찾아내려면?
  - **정답**: **MITRE ATT&CK for Cloud 기반 Threat Hunting + UEBA 이상 탐지** — 정적 시그니처(IOC)를 넘어 클라우드 API 호출 시퀀스(TTP)와 불가능한 이동/비정상 시간대 대량 조회를 선제 탐지합니다.

---

## 7. 공식 문서 레퍼런스
- [Uptime Institute Tier Classification System (Tier I–IV)](https://uptimeinstitute.com/tiers)
- [NIST SP 800-86 — Guide to Integrating Forensic Techniques into Incident Response](https://csrc.nist.gov/publications/detail/sp/800-86/final)
- [MITRE ATT&CK Cloud Matrix & OASIS STIX/TAXII](https://attack.mitre.org/matrices/enterprise/cloud/)
