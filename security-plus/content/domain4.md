# Domain 5: 보안 프로그램 관리 및 감독 (20%)

> 공식 **Domain 5.0 Security Program Management and Oversight (20%)** 는 거버넌스(GRC), 보안 정책 문서 계층, 정량적/정성적 리스크 분석, 제3자 공급망 계약 및 개인정보보호 규정을 다룹니다.

---

## 1. 거버넌스 문서 계층 및 강제성

시험에서는 조직 내 보안 문서의 **위계(Hierarchy)** 와 **강제성(Mandatory vs Advisory)** 을 정확히 구분해야 합니다.

| 문서 유형 | 성격 및 강제성 | 핵심 목적 및 예시 |
| :--- | :---: | :--- |
| **Policy (정책)** | **강제 (Mandatory)** | 경영진의 최상위 의지 및 원칙 선언 (예: "모든 원격 접속은 MFA를 사용해야 한다") |
| **Standard (표준)** | **강제 (Mandatory)** | 정책을 구현하기 위한 구체적 기술·수치 기준 (예: "비밀번호 최소 14자, AES-256, TLS 1.3") |
| **Procedure (절차 / SOP)** | **강제 (Mandatory)** | 특정 작업을 수행하는 단계별(Step-by-Step) 지침 (예: "신규 입사자 AD 계정 생성 체크리스트") |
| **Baseline (베이스라인)** | **강제 (Mandatory)** | 시스템/OS 배포 시 충족해야 하는 최소 보안 설정 기준 (예: CIS Benchmark Level 1) |
| **Guideline (가이드라인)** | **권고 (Advisory)** | 강제성이 없는 모범 사례(Best Practice) 및 권장 안내 (예: "안전한 클라우드 태깅 권장안") |

---

## 2. 리스크 관리 및 정량적 계산 (`ALE`, `SLE`, `ARO`)

### 리스크 대응 전략 4가지 (4Ts)

1. **Mitigate (완화 / Reduction)**: 보안 통제(방화벽, MFA, 패치)를 구현해 발생 가능성이나 영향도를 허용 수준 이하로 낮춤.
2. **Transfer (전가 / Sharing)**: 사이버 보험 가입, 외주 위탁 등을 통해 재무적 손실 책임을 제3자에게 이전(**주의: 법적·평판 책임까지 완전히 사라지지는 않음**).
3. **Avoid (회피 / Termination)**: 위험을 유발하는 사업·시스템·프로토콜(예: Telnet, 고위험 신규 서비스) 자체를 중단·폐기.
4. **Accept (수용 / Retention)**: 통제 비용이 자산 가치보다 크거나 잔여 위험(Residual Risk)이 위험 수용 범위(Risk Appetite) 내일 때 경영진의 공식 서명(Risk Sign-off)으로 감수.

### 정량적 위험 분석(Quantitative Risk Analysis) 핵심 공식

- **AV (Asset Value)**: 자산의 화폐 가치
- **EF (Exposure Factor)**: 사고 1회 발생 시 자산 가치의 손실 비율 (0% ~ 100%)
- **SLE (Single Loss Expectancy, 단일 예상 손실액)**:
  $$\text{SLE} = \text{AV} \times \text{EF}$$
- **ARO (Annualized Rate of Occurrence, 연간 발생률)**: 1년 동안 해당 사고가 발생할 예상 횟수 (예: 5년에 1번 = `0.2`)
- **ALE (Annualized Loss Expectancy, 연간 예상 손실액)**:
  $$\text{ALE} = \text{SLE} \times \text{ARO}$$

> **🎯 실전/시험 함정**: 보안 솔루션 도입 타당성(CBA, Cost-Benefit Analysis) 문제에서 **보안 통제 비용이 통제 전 ALE와 통제 후 ALE의 차이(절감액)보다 크다면** 해당 통제는 경제적으로 정당화되지 않습니다.
> $$\text{CBA} = \text{ALE}_{\text{prior}} - \text{ALE}_{\text{post}} - \text{ACS (연간 통제 비용)}$$
> 예: 자산 가치 \$100,000, EF 40%, ARO 0.5 → $\text{SLE} = \$40,000$, $\text{ALE}_{\text{prior}} = \$20,000$. 통제 도입 후 ARO가 0.1로 줄고 연간 비용이 \$5,000이면 $\text{ALE}_{\text{post}} = \$4,000$, 순편익은 $20,000 - 4,000 - 5,000 = +\$11,000$이므로 도입 타당!

---

## 3. 제3자 공급망 리스크 & 핵심 계약서 5종

| 계약서 / 문서 | 정식 명칭 | 핵심 용도 및 시험 키워드 |
| :--- | :--- | :--- |
| **SLA** | Service Level Agreement | 가용성(99.99%), 응답 시간 등 **정량적 서비스 수준**과 미달 시 위약금(Credit) 명시 |
| **MSA** | Master Service Agreement | 양사 간 향후 반복될 거래의 **기본 법률 조건(책임, 분쟁, 지식재산권)** 을 포괄 정의 |
| **SOW** | Statement of Work | 특정 프로젝트의 **구체적 작업 범위, 일정, 마일스톤, 산출물(Deliverables)** 정의 |
| **MOU / MOA** | Memorandum of Understanding / Agreement | 양측의 협력 의향과 공동 목표를 확인하는 **비구속적(Non-binding)** 합의서(MOA는 보다 구체적) |
| **NDA** | Non-Disclosure Agreement | 기밀 정보(영업비밀, 소스코드)의 외부 유출을 금지하는 비밀유지계약 (단방향/상호) |

- **BPA (Business Partnership Agreement)** / **ISA (Interconnection Security Agreement)**: 조직 간 네트워크/시스템 직접 연동 시 기술적 보안 요구사항과 책임 경계를 정의할 때는 **ISA** 가 정답입니다.

---

## 4. 법적 책임, 감사 및 가용성 지표

- **Due Diligence vs Due Care**:
  - **Due Diligence (선관주의 조사 / 알기)**: 의사결정 전 위험을 조사·평가하고 적절한 통제가 있는지 검증하는 **사전 조사·인지 활동** (예: M&A 전 보안 실사, 벤더 SOC 2 Type II 보고서 검토).
  - **Due Care (선관주의 의무 / 행하기)**: 파악된 위험을 줄이기 위해 합리적인 보안 통제를 **실제 구현·유지·업데이트하는 실행 활동** (예: 패치 적용, MFA 강제).
- **SOC 2 Type I vs Type II**: **Type I**은 특정 **시점(Point in Time)** 의 통제 설계 적정성 평가, **Type II**는 일정 **기간(6~12개월)** 동안 통제가 실제로 효과적으로 운영되었는지 검증 → 실무/시험에서 신뢰도가 높은 것은 **Type II**.
- **가용성 및 복구 핵심 지표**:
  - **MTBF (Mean Time Between Failures)**: 수리 가능한 시스템의 고장과 다음 고장 사이의 평균 가동 시간(높을수록 신뢰성↑).
  - **MTTR (Mean Time To Repair/Recover)**: 장애 발생 후 복구까지 걸리는 평균 시간(낮을수록 복원력↑).
  - **MTTF (Mean Time To Failure)**: 수리 불가능한 부품(디스크 등)의 고장까지 평균 수명.
- **개인정보보호 역할 (GDPR 기준)**:
  - **Data Controller**: 개인정보 수집·처리 **목적과 수단을 결정**하는 주체(예: 고객 데이터를 수집하는 기업).
  - **Data Processor**: Controller의 위탁을 받아 데이터를 **대신 처리**하는 주체(예: 클라우드 호스팅, 급여 대행 SaaS).


---

## 5. 실전 Security+ (SY0-701) 로그 해독 & 침해 지표(IoC) 대응 Lab

```bash
# 1. 의심스러운 비인가 리스닝 포트 및 프로세스 즉시 탐지
ss -tulnp | grep -E ':(4444|1337|6667|9001)'

# 2. 최근 24시간 내 SUID 비트가 새로 설정된 권한 상승 백도어 바이너리 탐지
find / -perm -4000 -type f -mtime -1 2>/dev/null

# 3. 웹 서버 로그에서 SQL Injection / Path Traversal / XSS 공격 패턴 추출
grep -iE "(union(\s)+select|\.\./\.\./|<script>|%27%20or%201=1)" /var/log/nginx/access.log
```

### NIST SP 800-61 침해 대응(IR) 6단계 vs PICERL 암기
1. **Preparation (준비)**: IR 플레이북, 점프 호스트, 포렌식 도구, 연락망 사전 구축.
2. **Identification / Detection (탐지 및 식별)**: SIEM 상관 분석, IoC 확인, 사고 선언.
3. **Containment (격리)**: 단기 격리(네트워크 차단/계정 잠금) → 증거 보전(메모리 덤프) → 장기 격리.
4. **Eradication (제거)**: 악성코드·백도어·침투 경로(취약점) 완전 제거.
5. **Recovery (복구)**: 클린 백업 복원, 패치 적용, 모니터링 강화 후 단계적 서비스 재개.
6. **Lessons Learned (교훈 도출)**: 사고 종료 후 2주 내 포스트모템(Blameless Postmortem) 작성 및 통제 강화.


---

## 6. 실전 Security+ (SY0-701) 보안 운영(SOC) · SIEM · SOAR · 방화벽 규칙 해독

### 6.1 SIEM vs SOAR vs EDR vs XDR 역할 구분
- **SIEM (Security Information and Event Management)**: 방화벽·AD·웹서버·클라우드 로그를 중앙 수집(Syslog/API) → 정규화 → 상관 분석(Correlation Rule)으로 경보(Alert) 생성.
- **SOAR (Security Orchestration, Automation, and Response)**: SIEM 경보를 받아 **플레이북(Playbook)** 으로 자동 대응(예: 악성 IP 방화벽 자동 차단 + 의심 계정 잠금 + 티켓 생성).
- **EDR / XDR**: 엔드포인트 프로세스/레지스트리 행위 탐지 및 격리(**EDR**)를 네트워크·클라우드·이메일 텔레메트리까지 확장 통합(**XDR**).

### 6.2 실전 침투 테스트(Penetration Testing) 3대 관점 & 취약점 스캔 비교
- **Black Box (Unknown Environment)**: 사전 정보 0, 외부 공격자 관점 현실적 테스트.
- **White Box (Known Environment)**: 소스코드·아키텍처·IP·계정 정보 모두 제공, 가장 깊이 있는 취약점 식별.
- **Gray Box (Partially Known Environment)**: 일반 사용자 계정/일부 문서만 제공 (비용 대비 효율 최고!).
- **Credentialed Scan vs Non-Credentialed Scan**: 인증 스캔(SSH/WinRM 계정 사용)은 설치된 패키지 버전·레지스트리·미패치 CVE까지 정확히 탐지하므로 오탐(False Positive)이 훨씬 적습니다.

---

## 7. 컴플라이언스, 프라이버시 프레임워크 및 데이터 거버넌스 심화

### 7.1 주요 글로벌 보안·개인정보보호 규정 및 표준 비교

| 규정 / 표준 | 관할 / 적용 산업 | 핵심 요구사항 및 시험 출제 포인트 |
| :--- | :--- | :--- |
| **GDPR** | EU (유럽연합 거주자 정보 처리 전 세계 기업) | **72시간 이내** 침해 사고 감독기관 통지, 잊힐 권리(Right to be Forgotten), 동의 철회, Data Controller vs Processor 구분, DPO 선임 |
| **PCI-DSS** | 결제 카드(신용/체크카드) 처리·저장·전송 조직 | 카드번호(PAN) 암호화/토큰화, 네트워크 세그멘테이션(CDE 격리), 분기별 ASV 취약점 스캔 및 연 1회 침투 테스트 |
| **HIPAA** | 미국 의료 정보(PHI/ePHI) | 의료기관(Covered Entity)과 수탁업체(Business Associate — **BAA 계약 필수**)의 기술적·관리적·물리적 보호 조치 |
| **ISO/IEC 27001 & 27701** | 국제 정보보호 및 개인정보보호 경영시스템(ISMS/PIMS) | PDCA 사이클 기반 지속적 개선, **Statement of Applicability (SoA)** 작성 및 제3자 인증 심사 |
| **NIST CSF 2.0** | 범용 사이버보안 프레임워크 (6대 핵심 기능) | **Govern(거버넌스 — 2.0 신설!)**, Identify, Protect, Detect, Respond, Recover |
| **SSAE 18 / SOC 2** | 클라우드/SaaS 서비스 조직 감사 | **5가지 Trust Services Criteria**: Security(필수), Availability, Processing Integrity, Confidentiality, Privacy |

### 7.2 데이터 분류, 소유권 및 수명주기 관리

- **데이터 역할 4종 구분**:
  1. **Data Owner**: 보통 고위 경영진(VP/C-Level). 데이터의 **보안 등급(Confidential/Internal/Public) 분류**와 접근 정책을 최종 승인하는 법적 책임자.
  2. **Data Controller**: 개인정보를 왜, 어떻게 처리할지 목적과 수단을 결정하는 조직/법인(GDPR).
  3. **Data Processor**: Controller의 지시에 따라 데이터를 대리 처리하는 외부 벤더/클라우드 서비스.
  4. **Data Custodian (Steward)**: IT/DBA 관리자. Owner가 정한 정책에 따라 실제 백업, 암호화, ACL, 접근 권한 적용 등 **기술적 운영·보존**을 수행.
- **데이터 폐기(Sanitization) 방법 (NIST SP 800-88)**:
  - **Clearing**: 논리적 덮어쓰기(Overwrite) — 동일 보안 등급 내 재사용 시.
  - **Purging (Degaussing / Cryptographic Erase)**: 복구가 실험실 수준에서도 불가능하게 만듦(주의: **Degaussing은 자기 테이프/HDD에만 유효하며 SSD 플래시 메모리에는 작동하지 않음!** SSD는 Cryptographic Erase 또는 물리적 파쇄 필요).
  - **Destruction**: 물리적 파쇄(Shredding), 분쇄(Pulverizing), 소각(Incinerating) — 기밀 매체 영구 폐기 시.

---

## 8. 비즈니스 연속성(BCP), BIA 및 제3자 공급망 리스크 관리

### 8.1 BIA (Business Impact Analysis) 핵심 지표 4총사

```text
[장애 발생] -------- (RPO: 과거 데이터 손실 허용 한계)
    |
    +-------------> [시스템 복구 완료 (RTO)] ---------> [업무 검증/적체 데이터 처리 (WRT)]
    |                                                                |
    +-------------------- MTD (최대 허용 중단 시간: RTO + WRT <= MTD) --------------------+
```

- **MTD (Maximum Tolerable Downtime)**: 조직이 도산이나 치명적 피해 없이 버틸 수 있는 **절대적 최대 중단 시간**.
- **RTO (Recovery Time Objective)**: IT 시스템·인프라가 다시 가동될 때까지의 목표 시간.
- **WRT (Work Recovery Time)**: 시스템이 켜진 후 업무 데이터를 재입력·검증해 실제 정상 영업을 재개하기까지 걸리는 추가 시간(**반드시 `RTO + WRT <= MTD` 를 만족해야 함!**).
- **RPO (Recovery Point Objective)**: 장애 발생 직전 시점으로부터 몇 분/시간 전 데이터까지 손실을 감내할 수 있는지(백업/복제 빈도 결정).

### 8.2 공급망 리스크 평가 & 벤더 오프보딩(Offboarding)

1. **벤더 온보딩 실사**: **Vendor Questionnaire(SIG/CAIQ)** 발송 → **SOC 2 Type II** / ISO 27001 인증서 검토 → **Right-to-Audit(감사권)** 조항 및 침해 통지 SLA(예: 24시간 내 통보)를 계약(MSA/SLA)에 명시 → 연동 시 **ISA(Interconnection Security Agreement)** 체결.
2. **벤더 오프보딩(계약 종료)**: API 키/Service Principal/VPN 터널 즉시 폐기 → 공유 데이터 회수 및 **Certificate of Destruction(파기 확인서)** 수령 → 방화벽 예외 규칙 삭제.

---

## 9. 보안 거버넌스 정량 분석, 교육 및 감사 실무 Lab

### 9.1 Python 기반 정량적 리스크(ALE/CBA) & KRI 계산기 예시

실제 보안 프로그램 관리자(CISO/GRC 팀)는 다수의 보안 통제 대안 중 예산 대비 편익(CBA/ROI)이 가장 높은 통제를 선정해 리스크 레지스터(Risk Register)를 갱신합니다.

```python
# 보안 통제 투자 타당성(CBA: Cost-Benefit Analysis) 자동 산출 스크립트
def evaluate_security_control(asset_value, ef_before, aro_before, ef_after, aro_after, annual_control_cost):
    sle_before = asset_value * ef_before
    ale_before = sle_before * aro_before

    sle_after = asset_value * ef_after
    ale_after = sle_after * aro_after

    risk_reduction = ale_before - ale_after
    net_cba = risk_reduction - annual_control_cost
    return {
        "ALE_prior": ale_before,
        "ALE_post": ale_after,
        "Annual_Cost": annual_control_cost,
        "Net_Benefit_CBA": net_cba,
        "Recommended": net_cba > 0,
    }

# 예시: 웹앱(가치 $500,000), 침해 시 손실률 40%, 연 0.5회(2년에 1회) 발생 -> WAF 도입($25,000/년)으로 ARO를 0.05로 감소
print(evaluate_security_control(500_000, 0.40, 0.50, 0.40, 0.05, 25_000))
# 출력: ALE_prior=$100,000 -> ALE_post=$10,000, Net_Benefit_CBA=+$65,000 (도입 타당!)
```

### 9.2 KRI (Key Risk Indicator) vs KPI (Key Performance Indicator)

- **KPI (성과 지표)**: 보안 팀/통제의 운영 효율 측정 (예: "Critical 패치 72시간 내 적용률 98%", "평균 탐지 시간 MTTD 12분").
- **KRI (핵심 위험 지표)**: 조직이 위험 수용 한계(Risk Appetite)에 근접하고 있음을 알리는 **조기 경보 지표** (예: "미패치 CISA KEV 취약점 보유 인터넷 노출 서버 수", "피싱 모의훈련 클릭률 > 15%").

### 9.3 보안 인식 교육(Security Awareness) 맞춤화 전략

전 직원에게 동일한 일반 교육만 반복하면 효과가 떨어지므로 **직무별(Role-Based) 훈련**이 표준입니다:
- **경영진(Executives)**: BEC(임원 사칭), 딥페이크/비싱, 기밀 유출 및 여행 중 물리·와이파이 보안.
- **개발자(Developers)**: 시큐어 코딩(OWASP Top 10), 비밀 키 하드코딩 금지, 종속성 공급망 검증.
- **일반 직원**: Phishing Simulation(모의 피싱 훈련 — 실패 시 즉시 마이크로 러닝 연계), 클린 데스크(Clean Desk), Tailgating 방지.

---

## 10. Domain 5 실전 의사결정 매트릭스 & 시험 함정 총정리

| 출제 시나리오 키워드 | 올바른 정답 / 선택 | 흔한 오답 함정 |
| :--- | :--- | :--- |
| "경영진이 위험 완화 비용이 너무 크다고 판단해 공식 서명 후 그대로 운영하기로 함" | **Risk Acceptance (위험 수용)** + 경영진 Risk Sign-off | Risk Avoidance (회피는 사업/시스템 자체 중단), Risk Transference |
| "외부 감사에서 특정 기간(12개월) 동안 접근 통제가 실제로 잘 지켜졌는지 확인 필요" | **SOC 2 Type II** | SOC 2 Type I (특정 시점의 설계만 확인) |
| "협력사 A와 B의 데이터센터 간 전용 회선 연결 시 기술적 보안 요구사항과 책임 정의" | **ISA (Interconnection Security Agreement)** | NDA (기밀 유지), SLA (가용성/응답 속도 수치) |
| "강제성이 없으며 상황에 따라 유연하게 참고하는 모범 사례 문서" | **Guideline (가이드라인)** | Standard, Baseline, Procedure (모두 강제성 Mandatory) |
| "퇴사자나 부서 이동자가 이전 직무 권한을 계속 누적 보유하는 문제(Privilege Creep) 점검" | **정기적 Access Review / User Entitlement Audit** | Onboarding Checklist (입사 시 절차) |
| "공격/오류로 인해 비윤리적이거나 권한 없는 데이터 변경을 막기 위해 2인이 함께 작업" | **Separation of Duties (직무 분리) / Two-Person Integrity** | Job Rotation (직무 순환 — 휴가/순환 배치를 통해 장기 은폐 사기 탐지) |
| "정성적(Qualitative) vs 정량적(Quantitative) 위험 평가 선택 기준" | 금액 산정이 어려운 평판/사기 → **Qualitative(High/Med/Low)**, 예산/CBA 설득 → **Quantitative(ALE/SLE)** | 모든 자산에 무조건 ALE 공식 적용 (무형 자산은 정량화 비효율) |

---

## 11. 개인정보 강화 기술(PETs), 감사 프로세스 및 AI 거버넌스

### 11.1 개인정보 보호 및 비식별화 기법 비교 (GDPR / ISO 27701)

| 기법 | 원본 복구 가능성 | 분석/통계 유용성 | 주요 용도 및 시험 포인트 |
| :--- | :---: | :---: | :--- |
| **Encryption (암호화)** | 가능 (키 보유 시) | 낮음 (복호화 전 연산 불가) | 저장/전송 중 기밀성 보장. 법적 관점에서는 키가 분리되어도 **가명화(Pseudonymization)** 로 분류되는 경우 많음 |
| **Pseudonymization (가명화 / Tokenization)** | **가능** (별도 매핑 테이블/Vault 보유 시) | 높음 (동일인 추적 가능) | GDPR 규정은 여전히 적용되나 보안 통제로 권장. 재식별 정보(추가 정보)는 엄격히 분리 보관 필수 |
| **Anonymization (익명화 / k-Anonymity)** | **불가능** (비가역적) | 중간 (집계/통계 유지) | 어떠한 추가 정보와 결합해도 개인 식별 불가 → **GDPR 적용 대상에서 제외** 가능 (단, 재식별 공격 위험 검증 필수) |
| **Data Masking (마스킹)** | 불가능 (표시 제한) | 낮음~중간 | 상담원 화면 표시(`***-1234`), 개발·테스트(QA) 환경 DB 복제 시 실데이터 노출 차단 |
| **Differential Privacy / Synthetic Data** | 불가능 | 높음 (ML 학습 유지) | 통계적 노이즈 주입 또는 AI로 통계 분포만 모사한 합성 데이터 생성 — 개인정보 유출 없이 모델 학습 |

### 11.2 내부/외부 보안 감사 유형 및 증거 수집(Audit Evidence)

1. **Internal Audit (1st Party)**: 조직 내부 감사팀이 자체 정책·규정 준수 여부를 사전 점검(개선 권고 성격).
2. **External / Independent Audit (3rd Party)**: 외부 공인 감사인(CPA/QSA/ISO 인증원)이 객관적 기준으로 평가 후 **Attestation(인증서/SOC 2 보고서)** 발급.
3. **2nd Party Audit**: 고객사가 공급업체(벤더)의 보안 수준을 직접 실사(Vendor Audit).
4. **감사 대응 핵심 원칙**: 감사인은 "구두 설명"을 인정하지 않으며, **타임스탬프가 포함된 시스템 로그, 접근 권한 검토 승인 티켓(Change/Access Review Log), 패치 완료 보고서, 교육 수료 기록** 같은 객관적 **Audit Artifacts** 를 요구합니다.

### 11.3 AI 거버넌스 프레임워크 (NIST AI RMF & EU AI Act 핵심)

`SY0-801` 및 최신 GRC 실무에서는 조직 내 AI/LLM 도입 시 **Shadow AI** 를 금지하는 동시에 공식 AI 거버넌스 프로세스를 운영해야 합니다:
- **NIST AI RMF 4대 핵심 기능**: **Govern** (전사 AI 정책·책임자 지정) → **Map** (AI 사용 맥락·위험 식별) → **Measure** (편향·환각·프롬프트 인젝션 정량 평가) → **Manage** (위험 완화·모니터링·사고 대응).
- **Acceptable Use Policy (AUP) 개정**: 직원이 회사 기밀·소스코드·고객 PII를 무단으로 퍼블릭 LLM에 입력하지 못하도록 AUP에 명시하고, 위반 탐지를 위해 SWG/CASB DLP 룰과 연동합니다.
- **Data Sovereignty & Localization (데이터 주권 및 현지화)**: 특정 국가 법률(예: EU GDPR, 국내 신용정보법 등)에 따라 개인정보를 지정된 국가/리전 내 데이터센터에만 저장하고 국외 이전을 통제(SCC, Standard Contractual Clauses 등 법적 장치 필요)해야 합니다.

---

## 12. Security+ 프로그램 관리 최종 실전 체크리스트

- **Risk Register (위험 등록부)**: 식별된 모든 위협·취약점, 고유 위험(Inherent Risk), 적용된 통제, **잔여 위험(Residual Risk)**, 위험 소유자(Risk Owner), 목표 완료일을 추적하는 살아있는 문서(Living Document).
- **Risk Appetite vs Risk Tolerance**: **Risk Appetite** 은 조직 전체가 전략적 목표 달성을 위해 기꺼이 감수하려는 **광범위한 위험 수준**, **Risk Tolerance** 는 특정 비즈니스 프로세스/프로젝트 단위에서 허용되는 **구체적 편차 한계**입니다.
- **Exclusivity / Non-Compete / SOW vs SLA**: 벤더와 "월간 가용성 99.9% 미달 시 페널티"를 다투는 문서는 **SLA**, "이번 프로젝트에서 침투 테스트 보고서를 3주 내에 납품한다"는 범위 정의는 **SOW**, "계약 기간 중 타 경쟁사에 동일 기술을 제공하지 않는다"는 조항은 계약 내 **Exclusivity / Non-Compete** 조항입니다.
- **Penetration Test Compliance Check**: 외부 침투 테스트가 규정(PCI-DSS 등)을 충족하려면 단순 자동 스캔이 아니라 **독립적인 제3자 또는 분리된 레드팀**이 RoE 하에 실행하고 경영진 요약본(Executive Summary)과 기술적 수정 권고안(Remediation Report)을 함께 발행해야 합니다.
- **Playbook / SOP Governance**: 보안 정책(Policy)이 "무엇을 왜 해야 하는가"를 선언한다면, 사고 대응 플레이북과 SOP(Procedure)는 "언제 누가 어떤 명령과 에스컬레이션 경로로 실행하는가"를 정의합니다. 최소 반기 또는 연 1회, 그리고 주요 인프라 변경이나 실제 침해 사고 직후 반드시 최신화해야 합니다.
- **Cyber Insurance & Residual Risk**: 사이버 보험(Risk Transference)은 랜섬웨어 복구 비용·법적 배상금 등 재무적 타격을 완화해 주지만, 보험사 역시 **MFA 전면 적용, 오프라인/불변 백업(3-2-1-1-0), EDR 운영** 등 필수 보안 기준을 충족하지 못하면 보험금 지급을 거절(Exclusions)하거나 가입을 승인하지 않습니다. 따라서 위험 전가는 예방·탐지 통제를 대체할 수 없습니다.
- **Data Retention & Legal Hold**: 규정(세법, HIPAA, 금융법)에 따른 최소 보존 기간이 지나면 데이터는 안전하게 파기(Sanitization)하여 침해 시 노출 범위를 줄여야 합니다. 단, 소송이나 규제 조사가 개시되어 **Legal Hold(법적 보존 명령)** 가 발동되면 모든 자동 삭제·파기 정책을 즉시 중지하고 증거 원본을 보존해야 합니다.
- **Whistleblower / Ethics & NDA**: 내부 부패·보안 은폐를 제보할 수 있는 익명 채널과 보복 금지 정책은 내부 위협 거버넌스의 핵심이며, 퇴사자 오프보딩 시에는 회수 확인서와 함께 퇴직 후에도 유효한 **NDA(기밀유지계약)** 의무를 재고지합니다.


---

## 13. 글로벌 컴플라이언스 및 보안 경영 프레임워크 엔지니어링

### 13.1 SOC 2 (Type I vs Type II) · ISO/IEC 27001:2022 · PCI DSS v4.0 심층 구조

| 프레임워크 / 표준 | 핵심 구조 및 분류 체계 | 필수 산출물 및 감사 방식 | 시험 / 실무 핵심 포인트 |
| :--- | :--- | :--- | :--- |
| **AICPA SOC 2** | **5대 Trust Services Criteria (TSC)**: **Security (Common Criteria — 필수)** + Availability, Processing Integrity, Confidentiality, Privacy (선택) | CPA(공인회계사) 감사인의 Attestation 보고서 + **CUECs** (고객사가 직접 이행해야 할 보완 통제) | **Type I** = 특정 시점(Point-in-time) 설계 평가 / **Type II** = **6~12개월 운영 실효성** 검증 |
| **ISO/IEC 27001:2022** | ISMS(정보보호경영시스템) PDCA + **Annex A 4대 테마 93개 통제**: Organizational(37), People(8), Physical(14), Technological(34) | **Statement of Applicability (SoA — 적용성 선언서)** + 리스크 대우 계획(RTP) | **SoA** 에는 93개 통제 각각의 **적용 여부와 제외 사유**가 반드시 문서화되어야 함 |
| **PCI DSS v4.0** | 결제 카드(PAN/SAD) 보호 12대 요구사항. **CDE (Cardholder Data Environment)** 스코핑 및 **Customized Approach** 도입 | **ROC** (대형 가맹점, QSA 현장 감사) 또는 **SAQ** (자가평가) + **분기별 ASV** 외부 스캔 | **Network Segmentation** 및 **Tokenization** 으로 CDE 범위를 최소화해야 감사 비용·범위 급감 |

### 13.2 산업별 규제 및 최신 EU/미국 법규 비교 매트릭스

- **HIPAA (Health Insurance Portability and Accountability Act)**: 미국 의료기관(Covered Entity)과 클라우드/IT 수탁사(Business Associate) 간 **PHI/ePHI** 보호 규정. 수탁사 계약 시 **BAA (Business Associate Agreement)** 체결이 법적 필수 요건입니다.
- **GLBA (Gramm-Leach-Bliley Act)**: 미국 금융기관의 고객 금융정보 보호(Safeguards Rule) 및 개인정보 공유 Opt-out 고지 의무.
- **SOX (Sarbanes-Oxley Act)**: 상장기업의 재무 보고 내부 통제(ITGC — 접근 통제, 변경 관리, 백업 무결성) 및 경영진 법적 책임 강화.
- **GDPR vs EU DORA & NIS2**:
  - **GDPR**: 개인정보 침해 인지 후 **72시간 이내** 감독기관(DPA) 통지, 매출의 최대 4% 과징금.
  - **DORA (Digital Operational Resilience Act)**: EU 금융권 및 핵심 ICT 제3자 서비스 제공자(CSP 포함)를 대상으로 디지털 복원력 테스트(TLPT — 위협 기반 침투 테스트)와 ICT 사고 보고를 의무화합니다.
  - **NIS2 Directive**: 에너지·운송·의료·클라우드 등 EU 핵심 기반시설을 대상으로 **24시간 이내 조기 경보(Early Warning)** 및 72시간 이내 공식 침해 보고, 경영진 개인 책임을 강화합니다.

---

## 14. 정량적 리스크(`FAIR` 모델) 및 BIA 의존성 매핑 수치 실습

### 14.1 FAIR (Factor Analysis of Information Risk) 분해 구조

전통적인 `ALE = AV × EF × ARO` 공식은 단일 추정치에 의존하는 반면, **FAIR 모델** 은 사이버 리스크를 빈도(Frequency)와 손실 크기(Magnitude)의 계층적 요인으로 정밀 분해합니다.

```text
Risk (연간 예상 손실 분포)
 ├── Loss Event Frequency (LEF: 실제 손실 발생 빈도)
 │    ├── Threat Event Frequency (TEF: 위협 행위자의 공격 시도 빈도)
 │    └── Vulnerability (Vuln: 공격이 통제를 뚫고 성공할 확률)
 │         ├── Threat Capability (TCap: 공격자의 기술·자원 역량)
 │         └── Control Strength (CS: 방어 통제의 저항 강도)
 └── Loss Magnitude (LM: 건당 손실 규모)
      ├── Primary Loss (직접 복구비, 생산성 중단, 대체 비용)
      └── Secondary Loss (규제 과징금, 집단소송, 평판 하락/고객 이탈)
```

- **실습 계산 예시**:
  - 어떤 결제 API에 대해 연간 위협 시도 빈도(**TEF**)가 `20회/년` 이고, 공격 역량 대비 현재 WAF/인증 통제 강도 평가 결과 뚫릴 확률(**Vulnerability**)이 `10% (0.10)` 라면, 손실 발생 빈도(**LEF**)는 `20 × 0.10 = 2.0회/년` 입니다.
  - 사고 1건당 직접 복구비(Primary Loss)가 `$30,000` 이고, 고객 통지·규제 벌금(Secondary Loss, 발생 확률 50% × `$140,000`)의 기댓값이 `$70,000` 이라면 건당 손실 규모(**LM**)는 `$100,000` 이며, 연간 리스크 기댓값은 `2.0 × $100,000 = $200,000` 으로 산출됩니다.

### 14.2 BIA(비즈니스 영향 분석) 의존성 매핑 & 단일 장애점(SPOF) 제거

BIA를 수행할 때는 개별 서버만 보지 않고 **상·하위 의존성 매핑(Upstream / Downstream Dependency Mapping)** 으로 전체 크리티컬 패스를 계산해야 합니다.

1. **Worked Example (의존성 기반 RTO/WRT 계산)**:
   - 전자상거래 주문 서비스(`Order-Web`)의 **MTD = 4시간** 입니다.
   - 그런데 `Order-Web` 을 복구(RTO 1시간)하더라도, 이 서비스가 의존하는 **결제 DB(`Payment-DB`, RTO 2시간)** 와 **사내 인증 IdP(`AD/SSO`, RTO 1.5시간)** 가 먼저 살아나야 정상 영업이 가능하고, 복구 후 미결제 트랜잭션 정합성 검증(**WRT**)에 **1시간**이 걸립니다.
   - 병렬 복구 시 IT 인프라 최대 소요 시간은 `max(Payment-DB 2h, IdP 1.5h) + Order-Web 1h = 3시간(실효 RTO)` 이므로, `3h + 1h(WRT) = 4시간 <= MTD(4h)` 로 턱걸이 충족합니다. 만약 `Payment-DB` 복구에 2.5시간이 걸리면 MTD를 초과하므로, DB에 **Multi-AZ 자동 장애 조치(SPOF 제거)** 를 도입해 DB RTO를 5분으로 단축해야 합니다.

---

## 15. 제3자 공급망(TPRM) 계약 플레이북 및 SBOM/VEX 조달 검증

### 15.1 제3자 계약서 & 합의서 8종 완벽 판별 매트릭스

| 문서 약어 | 구속력(Binding) | 핵심 목적 및 포함 내용 | 시험 시나리오 정답 키워드 |
| :--- | :---: | :--- | :--- |
| **NDA** | 법적 구속 | 기밀·영업비밀의 외부 유출 금지 (단방향/상호 Mutual) | "벤더와 아키텍처 문서 공유 전 기밀 보호" |
| **MSA** | 법적 구속 | 장기 거래의 기본 법률 조항(책임 한도, 분쟁 해결, IP) | "향후 모든 프로젝트에 공통 적용할 기본 계약" |
| **SOW** | 법적 구속 | 특정 프로젝트의 작업 범위, 일정, 산출물, 검수 기준 | "모의 해킹 컨설팅 범위·납품물·마감일 정의" |
| **SLA** | 법적 구속 | 외부 벤더와의 정량적 가용성(`99.95%`), MTTR, 미달 시 크레딧 | "클라우드 장애 시 복구 시간 보장 및 위약금" |
| **OLA** | 내부 합의 | **동일 조직 내** 부서 간(예: 네트워크팀 ↔ 보안관제팀) 지원 수준 | "내부 헬프데스크와 인프라팀 간 티켓 처리 시간 합의" |
| **ISA** | 기술/구속 | 두 조직의 네트워크/시스템 **직접 연동 시 기술 보안 요구사항** | "파트너사와 VPN/API 직접 연결 시 암호화·포트·책임 명세" |
| **BPA** | 법적/운영 | 두 기업 간 공동 사업·데이터 교환의 **비즈니스·운영 파트너십** 조건 | "결제 대행사 또는 공동 마케팅 파트너와의 사업 계약" |
| **MOU / MOA** | **비구속(Non-binding)** | 양 기관의 협력 의향과 공동 목표 선언 (MOA가 조금 더 구체적) | "초기 협력 단계에서 법적 강제 없이 의향만 확인" |

### 15.2 TPRM 수명주기: Fourth-Party 리스크 & SBOM/VEX 조달 게이트

1. **Fourth-Party (Nth-Party) Risk**: 우리 회사가 계약한 SaaS 벤더(3rd Party)가 하청으로 사용하는 클라우드·CDN·오픈소스 라이브러리(4th Party)에서 발생한 장애나 침해(예: MOVEit, Log4j)가 연쇄 타격을 주는 위험입니다. 계약서에 **하청업체(Sub-processor) 사전 승인 및 통지 의무**를 반드시 포함해야 합니다.
2. **표준화 질의서 & 조달 게이트**: 신규 벤더 평가 시 **SIG (Standardized Information Gathering)** 또는 클라우드 특화 **CAIQ (Consensus Assessments Initiative Questionnaire)** 를 수집하고, 소프트웨어 납품 시에는 **SBOM(SPDX/CycloneDX)** 과 **VEX** 제출을 의무화해 알려진 고위험 컴포넌트가 포함되지 않았는지 자동 검증합니다.

---

## 16. 감사 자동화(`Policy-as-Code` · `OSCAL`) 및 DR/IR 테스트 성숙도 검증

### 16.1 Continuous Control Monitoring (CCM) · Policy-as-Code · NIST OSCAL

연 1회 감사 시즌에만 스크린샷을 수동 캡처하는 방식(Point-in-Time)은 감사 직후 설정이 드리프트(Drift)되어 보안 공백이 생깁니다.

- **Policy-as-Code (OPA / Rego)**: 보안 기준(Standard/Baseline)을 사람이 읽는 PDF가 아닌 **코드(Rego/Sentinel)** 로 정의해 CI/CD 배포 시마다 자동 검증하고, 통과 로그를 불변 감사 증적(Audit Trail)으로 저장합니다.
- **NIST OSCAL (Open Security Controls Assessment Language)**: NIST 800-53, FedRAMP 등 보안 통제 카탈로그, 시스템 보안 계획(SSP), 감사 평가 결과(SAR)를 **JSON/YAML/XML 기계 판독 표준 형식**으로 표현해 GRC 도구가 자동으로 컴플라이언스 적합성을 판정할 수 있게 합니다.

### 16.2 DR / BCP / IR 훈련 5단계 스펙트럼 (비용·위험 vs 현실성)

| 훈련 유형 | 운영 시스템 영향 | 진행 방식 및 특징 | 시험 선택 기준 |
| :--- | :---: | :--- | :--- |
| **1. Checklist Review / Desk Check** | **없음 (0)** | 각 담당자가 개별적으로 비상 연락망·DR 문서를 읽고 최신화 여부 점검 | 가장 단순하고 저렴한 문서 최신성 확인 |
| **2. Tabletop Exercise (도상 훈련)** | **없음 (0)** | 회의실에 모여 가상 랜섬웨어/정전 시나리오를 놓고 역할·의사결정·에스컬레이션 **토론** | **가장 가성비 높고 안전한 프로세스 병목 검증** |
| **3. Structured Walkthrough / Simulation** | **거의 없음 (격리)** | 실제 담당자들이 플레이북 절차를 단계별로 모의 실행(테스트 환경 시뮬레이션) | 도상 훈련보다 실무 절차 숙련도 검증 강화 |
| **4. Parallel Test** | **낮음 (운영 병행)** | **보조 DR 사이트에 시스템을 실제로 가동**하되, 운영 트래픽은 기존 주 사이트가 계속 처리 | 서비스 중단 없이 보조 사이트 실제 성능·복구 검증 |
| **5. Full-Interruption Test** | **매우 높음 (실제 중단)** | **주 사이트 전원을 실제로 차단**하고 모든 운영 트래픽을 DR 사이트로 전면 전환(Cutover) | 가장 현실적이나 실제 장애 유발 위험이 커 사전 경영진 승인 필수 |

> **🎯 Domain 5 최종 시험 함정**:
> 1. "감사인이 지난 1년간 모든 퇴사자의 계정이 24시간 내에 비활성화되었는지 확인하고자 할 때 가장 신뢰할 수 있는 증거는?" → 담당자 인터뷰나 정책 문서가 아니라 **HR 퇴사 티켓 로그와 AD/IdP 계정 비활성화 감사 로그의 타임스탬프 대조 기록**입니다.
> 2. "조직이 서비스 중단 위험 없이 재해 복구 사이트의 실제 가동 능력을 검증하고 싶다" → **Parallel Test** 가 정답입니다(Full-Interruption은 주 사이트를 실제로 내립니다).
> 3. "신규 AI 채용 시스템 도입 시 편향성(Bias) 테스트와 지속적 위험 모니터링을 체계화하는 프레임워크는?" → **NIST AI RMF (`Govern - Map - Measure - Manage`)** 입니다.


---

## 17. 프라이버시 영향평가(`DPIA` · `PIA`), 내부 위협 프로그램 & AI 조달 거버넌스

### 17.1 PIA vs DPIA (개인정보 영향평가) 및 데이터 흐름 인벤토리

신규 IT 시스템, AI 챗봇, 클라우드 SaaS를 도입할 때는 개발이나 계약이 끝난 뒤가 아니라 **기획·설계 단계(Privacy by Design)** 에서 프라이버시 영향평가를 수행해야 합니다.

| 평가 유형 | 적용 근거 및 성격 | 필수 수행 트리거(Trigger) 예시 | 핵심 산출물 및 검토 포인트 |
| :--- | :--- | :--- | :--- |
| **PIA (Privacy Impact Assessment)** | 일반적 개인정보 보호 리스크 사전 평가 (미국 공공기관 E-Gov Act 등 다수 표준) | 신규 DB 구축, PII 수집 양식 변경, 외부 API 연동 | 수집 항목 최소화(Data Minimization), 보관 기간, 암호화·접근 통제 계획 |
| **DPIA (Data Protection Impact Assessment)** | **EU GDPR 제35조 법적 의무 사항** (고위험 처리 시 필수) | **① 대규모 민감정보(의료·생체·위치) 처리 ② AI 기반 자동화된 프로파일링/채용 평가 ③ 공공장소 대규모 CCTV/모니터링** | 처리 목적의 비례성, 정보주체 권리 보장 방안, 잔여 위험이 높을 경우 **감독기관(DPA) 사전 협의** |

- **Data Flow Inventory (데이터 흐름 목록) & RoPA (Records of Processing Activities)**: 조직이 보유한 개인정보가 **어디서 수집(Ingress) → 어디에 저장(Storage) → 어떤 제3자/AI 모델로 전달(Sharing/Egress) → 언제 파기(Disposal)** 되는지 데이터 계보(Lineage)를 시각화해야 침해 사고 시 영향 범위와 72시간 내 통지 대상을 즉시 산출할 수 있습니다.

### 17.2 내부 위협 거버넌스(Insider Threat Program) 4대 비기술/관리 통제

기술적 DLP와 UEBA만으로는 권한을 정당하게 보유한 악의적 내부자(Malicious Insider)나 퇴사 예정자를 완전히 막을 수 없습니다. GRC 차원의 4대 관리 통제가 반드시 결합되어야 합니다.

1. **Pre-Employment Background Check (채용 전 신원·범죄·신용 조회)**: 관리자나 재무·기밀 취급 직무 채용 시 사전에 신뢰성을 검증하는 예방적·관리적(Preventive/Managerial) 통제.
2. **Mandatory Vacation & Job Rotation (강제 휴가 및 직무 순환)**: 특정 직원이 장기간 혼자 담당하며 은폐해 온 횡령·백도어·사기 행위를 다른 직원이 대직하는 동안 자연스럽게 적발하는 탐지적(Detective/Operational) 통제.
3. **Separation of Duties (SoD) & Two-Person Integrity**: 프로덕션 코드 배포 승인자와 개발자 분리, 자금 이체 기안자와 최종 승인자 분리.
4. **엄격한 오프보딩 및 해지 절차(Termination Checklist)**: 비자발적 해고(Involuntary Termination) 시에는 **해고 통보 직전 또는 통보와 동시에(미리 예고하지 않고!)** VPN·SSO·배지·클라우드 IAM 세션을 일괄 폐기하고, 법인 자산 회수 및 퇴직 후에도 비밀유지 의무가 유효함을 확인하는 **Exit Interview + NDA 재서명**을 완료합니다.

### 17.3 AI / SaaS 벤더 조달 실사(Procurement Due Diligence) 및 이사회 보고 지표

기업이 외부 생성형 AI 또는 SaaS 솔루션을 도입할 때 보안·법무팀은 계약서(MSA/DPA) 체결 전 다음 5대 항목을 반드시 확인해야 합니다:

- **Zero Data Retention & Training Opt-Out**: 고객사가 입력한 프롬프트와 업로드 문서가 벤더의 기반 모델(Foundation Model) 재학습에 절대 사용되지 않음을 계약서에 법적으로 명시(API/Enterprise 티어 필수).
- **Tenant Isolation (테넌트 격리)**: 멀티테넌트 SaaS 환경에서 타 고객사와의 데이터·벡터 DB 인덱스·암호화 키 분리(고객별 CMK 지원 여부) 검증.
- **Shadow AI 방지 및 공식 대안 제공**: 무조건적인 차단만으로는 직원이 개인 스마트폰으로 우회(Shadow AI)하므로, **승인된 엔터프라이즈 AI 게이트웨이**를 제공하고 DLP/CASB로 비인가 AI 사이트 전송을 통제합니다.
- **이사회(Board) 보고용 보안 프로그램 대시보드**: 경영진은 기술적 CVE 목록이 아니라 비즈니스 언어로 된 지표를 원합니다 — ① **전사 위험 수용선 대비 잔여 위험 추이(Risk Posture)**, ② **크리티컬 자산의 KEV 패치 SLA 준수율(KPI)**, ③ **침해 시 재무적 최대 예상 손실 변화(FAIR/ALE)**, ④ **규제 감사 결함 시정 완료율**.


---

## 18. GRC 심화: 국외 데이터 이전 · 클라우드 출구 전략(Exit) & 감사 샘플링

### 18.1 국외 데이터 이전 메커니즘 (Cross-Border Data Transfer)

글로벌 기업이 EU나 특정 국가 거주자의 개인정보를 해외 리전(예: 미국)의 클라우드나 SOC 분석 센터로 전송할 때는 단순 암호화만으로는 법적 요건을 충족할 수 없으며, 합법적 이전 메커니즘을 갖춰야 합니다.

| 이전 메커니즘 | 핵심 원리 및 적용 대상 | 실무 / 시험 판별 포인트 |
| :--- | :--- | :--- |
| **Adequacy Decision (적정성 결정)** | EU 집행위가 제3국의 개인정보 보호 수준이 GDPR과 동등하다고 공식 인정 | 별도 계약 없이 데이터 이전 가능(단, 결정 취소 시 즉각 대체 수단 필요) |
| **SCCs (Standard Contractual Clauses)** | EU가 승인한 표준 계약 조항을 데이터 수출자(Controller)와 수입자(Processor) 간 계약에 삽입 | **가장 보편적인 클라우드/SaaS 벤더 계약 수단** + 이전영향평가(TIA) 동반 |
| **BCRs (Binding Corporate Rules)** | 다국적 그룹 계열사 간 내부 데이터 이전을 위해 감독기관 승인을 받은 구속력 있는 사규 | 그룹 내부 이전용(외부 제3자 벤더에는 적용 불가) |

### 18.2 클라우드 출구 전략 (Cloud Exit Strategy) & Vendor Lock-in 완화

EU DORA 및 금융권 규제에서는 핵심 워크로드를 특정 클라우드 벤더에 과도하게 의존(Concentration Risk)하다가 장애·가격 폭등·계약 종료 시 빠져나오지 못하는 상황을 막기 위해 **출구 전략(Exit Plan)** 수립을 의무화합니다.

- **기술적 Lock-in 완화 원칙**:
  1. 클라우드 고유 독점 PaaS(예: 특정 벤더 전용 NoSQL/워크플로우) 대신 **컨테이너(Kubernetes), PostgreSQL, Terraform(IaC), OpenTelemetry** 등 오픈 표준 추상화 계층 채택.
  2. **데이터 이식성(Data Portability) 검증**: 백업·오브젝트 스토리지 데이터를 타 CSP나 온프레미스로 이관할 때 발생하는 **이그레스 비용(Egress Fee)** 과 복호화 키(BYOK/CMK) 이관 절차를 연 1회 시뮬레이션.
  3. **계약상 전환 지원 의무(Transition Assistance)**: 계약 해지 시 벤더가 최소 90~180일간 데이터 삭제를 유예하고 이관을 지원하도록 MSA에 명시.

### 18.3 외부 감사 방법론: Sampling vs Full Population & Corrective Action Plan (CAP)

- **Sampling vs Population Testing**: 감사인이 수만 건의 변경 관리 티켓을 모두 볼 수 없을 때는 통계적 **표본 추출(Sampling)** 로 테스트하고, 반대로 Privileged Admin 계정 목록이나 방화벽 `ANY-ANY` 규칙처럼 모수가 작거나 위험이 극단적인 항목은 **전수 검사(100% Population Testing)** 를 수행합니다.
- **감사 지적 사항 시정 절차(CAP / POA&M)**: 감사 보고서에 **Finding(부적합/결함)** 이 기록되면 보안 거버넌스 팀은 ① 원인 분석, ② 보완 통제(Compensating Control) 또는 영구 수정 계획, ③ 책임자(Owner)와 완료 목표일(Target Date)을 담은 **CAP (Corrective Action Plan) / POA&M (Plan of Action and Milestones)** 을 제출하고, 차기 감사(Follow-up Audit)에서 증적을 통해 **Closure(종결)** 승인을 받아야 합니다.


### 18.4 Security+ GRC 핵심 표준 · 법규 · 문서 1초 매칭 요약표

| 시험 키워드 / 상황 | 1초 정답 선택 | 핵심 구분 근거 |
| :--- | :--- | :--- |
| "신규 클라우드 AI 서비스가 EU 고객 데이터를 처리할 때 법적 위험 사전 평가" | **DPIA (GDPR Art. 35)** | 고위험·대규모 프로파일링/AI 처리 시 법적 의무 |
| "ISO 27001 인증 심사에서 93개 Annex A 통제 중 적용/제외 사유 명시" | **Statement of Applicability (SoA)** | 제외 항목 정당화 필수 |
| "EU 외 제3국 SaaS 벤더로 개인정보를 합법적으로 이전하기 위한 계약 조항" | **SCCs (Standard Contractual Clauses)** | 그룹 내부용 BCR과 구분 |
| "의료기관이 클라우드 업체에 환자 진료기록(ePHI) 저장을 위탁할 때 필수 계약" | **BAA (Business Associate Agreement)** | HIPAA 법적 의무 계약 |
| "감사 결함(Finding) 발견 후 시정 책임자·일정·보완 통제를 추적하는 계획서" | **CAP / POA&M** | Audit Evidence와 함께 종결 검증 |
