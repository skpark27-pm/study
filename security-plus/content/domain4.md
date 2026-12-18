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
