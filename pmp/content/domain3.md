# Domain III: Agile · Kanban · XP · Scaled Agile · Hybrid 테일러링 (13%)

> **핵심 목표**: 2026 ECO에서 전체 출제의 60% 이상으로 비중이 커진 **Agile(Scrum · Kanban · XP · SAFe) 및 Hybrid 테일러링** 역량을 마스터합니다. Agile Manifesto 4대 가치와 12원칙, Scrum 3-5-3 완전 해부, Kanban WIP·Little's Law·CFD, 추정 기법, 그리고 하이브리드 전환/테일러링 패턴을 다룹니다.

![PMI PMP Agile Hybrid](images/02_pmp_agile_hybrid.svg)

---

## 1. Agile Manifesto 4대 가치 & 12원칙 & 5대 수명주기 비교

### 1.1 Agile Manifesto 4대 핵심 가치 (왼쪽을 더 가치 있게 여김)
1. **개인과 상호작용 (Individuals and interactions)** over 프로세스와 도구 (Processes and tools)
2. **작동하는 소프트웨어 (Working software)** over 포괄적인 문서 (Comprehensive documentation)
3. **고객과의 협력 (Customer collaboration)** over 계약 협상 (Contract negotiation)
4. **변화에 대한 대응 (Responding to change)** over 계획을 따르기 (Following a plan)
*(※ 오른쪽 항목들이 가치 없다는 뜻이 아니라, 왼쪽 항목에 더 높은 우선순위를 둔다는 의미!)*

### 1.2 5대 개발 수명주기(Life Cycle) 정밀 비교

| 접근 방식 | 요구사항 불확실성 | 변경 빈도 | 인도(Delivery) 방식 | 적합 프로젝트 예시 |
| :--- | :---: | :---: | :--- | :--- |
| **Predictive (Waterfall)** | 낮음 (초기 명확) | 낮음 | 종료 시 **단일 1회 인도** | 교량 건설, 원자력, 규제 준수 하드웨어 |
| **Iterative (반복형)** | 높음 | 높음 | 피드백을 통한 **정확성 점진 개선** | 프로토타입, R&D 신약/알고리즘 |
| **Incremental (증분형)** | 중간 | 중간 | **작동하는 부분 기능을 빈번히 인도** | 모듈별 순차 오픈 ERP/결제 기능 |
| **Agile (애자일)** | 매우 높음 | 매우 높음 | **반복 + 증분** (가치 중심 빈번한 인도) | SaaS 웹/모바일 앱, AI 프로덕트 |
| **Hybrid (하이브리드)** | 혼합 | 혼합 | **예측형 + 애자일 조합** | 하드웨어/규제(Predictive) + 펌웨어/UI(Agile) |

---

## 2. Scrum 프레임워크 완전 해부 (3 Roles · 5 Events · 3 Artifacts)

### 2.1 Scrum 5대 이벤트 & 타임박스 (2주 스프린트 기준)

| 이벤트 | 타임박스 | 핵심 목적 및 참석자 | 시험 핵심 포인트 |
| :--- | :---: | :--- | :--- |
| **Sprint** | 1~4주 고정 | 가치 있는 **Done Increment** 를 생성하는 컨테이너 | 기간 중 Sprint Goal 훼손 변경 불가 |
| **Sprint Planning** | 최대 4~8시간 | **What(PO) + How(Developers)** 결정, Sprint Goal 확정 | 완료 조건(DoD) 및 팀 Velocity 기반으로 용량 결정 |
| **Daily Scrum** | **매일 15분** | **개발자(Developers) 간의 일일 계획 동기화** & 장애물 식별 | **PM/SM에게 진척 보고하는 자리가 아님!** (15분 엄수, 상세 논의는 Parking Lot으로 분리) |
| **Sprint Review** | 최대 2~4시간 | 작동하는 **Increment 시연(Demo)** 및 이해관계자 피드백 수집 | 백로그 조정; 단순 슬라이드 발표 금지 |
| **Sprint Retrospective** | 최대 1.5~3시간 | **팀의 프로세스·도구·협업 방식** 자체를 개선하는 회고 | 액션 아이템 1~2개를 **다음 스프린트에 즉시 반영** |
| **Backlog Refinement** | 지속 (용량 ~10%) | 다음 스프린트를 위한 스토리 분할·구체화·추정 (**INVEST**) | 공식 이벤트가 아닌 지속적 활동 |

### 2.2 사용자 스토리(User Story) 작성법: 3C & INVEST & DoR/DoD
* **3C 모델**: **Card**(요약 카드) + **Conversation**(PO와 팀의 대화) + **Confirmation**(인수 조건 Acceptance Criteria).
* **INVEST 원칙**: **I**ndependent(독립적) · **N**egotiable(협상 가능) · **V**aluable(가치 있음) · **E**stimable(추정 가능) · **S**mall(작음) · **T**estable(테스트 가능).
* **Definition of Ready (DoR)** vs **Definition of Done (DoD)**:
  - **DoR**: 스토리가 Sprint Planning에 진입하기 위한 최소 준비 조건.
  - **DoD**: 제품 증분이 **출시 가능(Potentially Shippable)** 하다고 인정되는 팀 공통 품질 체크리스트 (코드 리뷰 + 단위 테스트 + 보안 스캔). **시간이 부족해도 DoD는 절대 낮출 수 없습니다!**

---

## 3. Kanban · XP (eXtreme Programming) · Scaled Agile (SAFe / LeSS)

### 3.1 Kanban 핵심 메커니즘 & Flow 지표
* **WIP (Work In Progress) Limit**: 각 컬럼(`In Progress`, `Code Review`, `QA`)에 동시에 머무를 수 있는 작업 수를 엄격히 제한합니다.
* **병목 해결 원칙 ("Stop Starting, Start Finishing")**: 특정 단계가 WIP Limit에 도달하면 팀원들은 새 일을 시작하지 않고 **협업(Swarming)하여 막힌 작업을 먼저 완료**시킵니다.
* **Little's Law (리틀의 법칙)**: $\text{Lead Time} = \frac{\text{WIP}}{\text{Throughput}}$ → WIP를 줄이면 평균 리드 타임이 즉시 단축됩니다!
* **Cumulative Flow Diagram (CFD)**: 각 단계별 누적 작업량 시각화 그래프. 특정 단계의 대역(Band) 폭이 계속 넓어지면 그 단계에 **병목(Bottleneck)** 이 발생한 것입니다.

### 3.2 XP (eXtreme Programming) 핵심 엔지니어링 프랙티스
- **Pair Programming (짝 프로그래밍)**: 2인이 1컴퓨터에서 실시간 코드 리뷰·지식 공유.
- **TDD (Test-Driven Development)**: 실패하는 테스트 먼저 작성(`Red`) → 최소 구현(`Green`) → 리팩토링(`Refactor`).
- **Continuous Integration (CI)**: 하루 수차례 코드 통합 및 자동 빌드/테스트.
- **Refactoring & Collective Code Ownership**: 기술 부채 지속 상환 및 누구나 모든 코드 개선 가능.

### 3.3 Scaled Agile (대규모 다중 팀 애자일 협업)
- **Scrum of Scrums (SoS)**: 각 스크럼 팀 대표 1명씩 모여 팀 간 의존성·통합 이슈·장애물을 조율하는 메타 스크럼.
- **SAFe (Scaled Agile Framework)**: Team Level → Program Level (ART: Agile Release Train, **PI Planning**: 8~12주 분기 계획) → Portfolio Level.
- **LeSS (Large-Scale Scrum)**: 1명의 Product Owner + 1개의 Product Backlog를 최대 8개 팀이 공유하는 경량 스케일링.

---

## 4. 애자일 추정 · 정보 방열기 · Hybrid 테일러링 패턴

### 4.1 상대적 추정 (Relative Estimation) 기법
1. **Planning Poker (Fibonacci: 1, 2, 3, 5, 8, 13, 21)**: 동시 카드 공개로 Anchoring Bias(선입견 편향) 방지, 최소/최대 점수자가 근거 토론 후 재추정.
2. **T-Shirt Sizing (XS, S, M, L, XL)** / **Affinity Estimating**: 수백 개 백로그 항목을 빠르게 대분류 추정.
3. **Ideal Time vs Story Points**: Story Points는 노력·복잡도·불확실성을 결합한 상대 단위로 팀 고유의 속도(**Velocity**)로 릴리스 일정을 예측합니다.

### 4.2 Burn-Down vs Burn-Up Chart

| 차트 구분 | 시각화 대상 | 결정적 장점 / 시험 출제 포인트 |
| :--- | :--- | :--- |
| **Burn-Down Chart** | 남은 작업량(Y축) vs 시간(X축) | 잔여량 직관 파악 가능하나 **범위 추가(Scope Creep)와 속도 저하를 구분하기 어려움** |
| **Burn-Up Chart** | 누적 완료량 선 + **총 범위(Total Scope) 선** | **총 범위가 중간에 늘어나는(Scope Creep) 현상을 상단 선 상승으로 명확히 시각화!** |

### 4.3 Hybrid(하이브리드) 4대 결합 모델 & 테일러링
1. **Agile Development + Predictive Rollout**: 소프트웨어 개발은 Scrum Sprint로 반복하고, 전국 지점 하드웨어 설치·교육·규제 승인은 Predictive 일정으로 진행.
2. **Predictive Planning + Agile Execution**: 전체 예산·마일스톤은 Waterfall 게이트로 관리하되, 상세 요구사항과 개발은 2주 Sprint로 실행.
3. **Spike (Technical / Functional Spike)**: 기술적 불확실성 해소를 위한 짧은 타임박스 탐색 작업.
4. **MVP (Minimum Viable Product)**: 최소 노력으로 고객 가설을 검증·학습하기 위한 최소 제품 (저품질 미완성품 아님!).


---

## 5. 애자일 Flow 지표 정량 분석 Lab (Velocity · Little's Law · CFD · Burn-Up)

단순 감이 아니라 **객관적 흐름(Flow) 지표**로 일정을 예측하고 병목을 탐지하는 능력은 2026 ECO에서 매우 높은 비중으로 출제됩니다.

### 5.1 Velocity 기반 릴리스 예측 & Cone of Uncertainty
* **실제 사례**: 팀의 최근 5개 스프린트(각 2주) 완료 스토리 포인트가 `[28, 32, 26, 34, 30]`이라면 평균 Velocity = **30 SP/스프린트**입니다.
  - 남은 Product Backlog가 180 SP라면 예상 소요 기간은 $\frac{180}{30} = 6$ 스프린트(**12주**).
  - 단, 경영진 보고 시에는 단일 날짜 대신 **낙관/비관 범위(예: 최고 평균 33 SP 기준 5.5스프린트 ~ 최저 27 SP 기준 6.7스프린트, 즉 11~14주)** 로 제시해야 **Cone of Uncertainty(불확실성 원뿔)** 를 올바르게 반영한 예측입니다.
* **주의할 안티패턴**: "미완료로 80%만 코딩된 10 SP 스토리에 대해 8 SP를 Velocity에 합산한다" → **절대 불가!** 애자일에서는 `DoD`를 100% 통과한 스토리만 `Done`으로 인정(이진법: 0 또는 10)합니다.

### 5.2 Cycle Time vs Lead Time vs Takt Time & Little's Law 수치 계산

| 지표 | 측정 구간 | 핵심 의미 |
| :--- | :--- | :--- |
| **Lead Time (리드 타임)** | 고객 요청 접수(`Backlog 등록`) → **최종 인도(`Done/배포`)** | 고객이 체감하는 총 대기+작업 시간 |
| **Cycle Time (사이클 타임)** | 팀이 실제 착수(`In Progress`) → **완료(`Done`)** | 팀 내부 생산 공정 소요 시간 |
| **Throughput (처리량)** | 단위 기간당 완료한 작업 수 (예: `주 6개 카드`) | 팀의 실질적 인도 속도 |
| **Cycle Time Efficiency** | $\frac{\text{실제 작업 시간(Touch Time)}}{\text{Lead Time}} \times 100\%$ | 대기 시간(Queue) 낭비 비율 진단 |

* **Little's Law 수치 Lab**:
  $$\text{Avg. Lead Time} = \frac{\text{WIP}}{\text{Throughput}}$$
  - *현재 상태*: 칸반 보드 전체에 진행 중인 작업($\text{WIP}$)이 **24개** 쌓여 있고, 팀의 주간 완료량($\text{Throughput}$)이 **6개/주**라면 평균 Lead Time은 $\frac{24}{6} = \mathbf{4\text{주}}$입니다.
  - *개선 조치*: PM/SM이 팀과 합의해 `WIP Limit`을 **12개**로 절반 축소하고 Swarming으로 막힌 카드를 치우면(Throughput 6개/주 유지 가정), 평균 Lead Time은 $\frac{12}{6} = \mathbf{2\text{주}}$로 **즉시 50% 단축**됩니다!

### 5.3 Cumulative Flow Diagram (CFD) 4대 이상 패턴 진단

| CFD 그래프 시각적 징후 | 발생 원인 | PM/팀의 즉각 대응 (What to do?) |
| :--- | :--- | :--- |
| **1. 특정 컬럼(예: `QA/Review`) 대역 폭이 계속 넓어짐** | 해당 단계의 **병목(Bottleneck)** 누적 | `Stop Starting, Start Finishing` — 개발자가 QA 테스트 자동화·검증을 돕는 **Swarming** 실행 및 앞단 WIP Limit 하향 |
| **2. 모든 대역이 계단식(Flat-Line)으로 수평 정체** | 외부 승인 대기, 테스트 서버 장애 등 **전면 차단(Blocker)** | Scrum Master가 즉시 외부 장애물(Impediment) 제거 |
| **3. 최상단선(Total Backlog)이 가파르게 상승** | **Scope Creep** 또는 무분별한 백로그 유입 | PO와 Backlog Refinement 재점검, 가치 낮은 항목 과감히 제거(Pruning) |
| **4. `In Progress` 대역과 `Done` 대역 사이 간격이 계속 벌어짐** | 완료보다 착수 속도가 빨라 **멀티태스킹 낭비** 발생 | 개인별 동시 진행 작업 수 제한 (WIP Limit 엄격 적용) |

---

## 6. Hybrid 테일러링 의사결정 프레임워크: Stacey Matrix · Cynefin · Tailoring

무조건 "애자일이 최신이니까 애자일을 쓰자"는 것은 오답입니다. 프로젝트 특성에 맞춰 방법론을 설계하는 **테일러링(Tailoring)** 이 PMP의 핵심 역량입니다.

### 6.1 Stacey Complexity Matrix (요구사항 불확실성 × 기술 불확실성)

| 영역 | 요구사항 합의 수준 | 기술/해법 확실성 | 최적 생명주기 | 실전 적용 예시 |
| :--- | :---: | :---: | :--- | :--- |
| **Simple (단순)** | 명확·합의됨 | 검증된 표준 기술 | **Predictive (Waterfall)** | 표준 사내 ERP 업그레이드, 규격화된 설비 공사 |
| **Complicated (복잡)** | 일부 변동 가능 | 전문가 분석으로 해결 가능 | **Iterative / Incremental / Hybrid** | 대규모 금융 코어 차세대(규제 영역 Predictive + UI Agile) |
| **Complex (복합)** | 불명확·자주 변함 | 미검증 신기술·실험 필요 | **Agile (Scrum / XP)** | 생성형 AI 고객 서비스, 신규 SaaS 플랫폼 |
| **Anarchy / Chaos (혼돈)** | 합의 전무 | 예측 불가 위기 | **긴급 안정화 후 Spike / Kanban** | 대규모 보안 침해 복구, 즉각 대응 재난 복구 |

### 6.2 Cynefin Framework 5대 도메인별 PM 의사결정 스타일

1. **Clear (명확)**: 인과관계가 자명함 → `Sense → Categorize → Respond` (매뉴얼·체크리스트·SOP 적용).
2. **Complicated (난해)**: 인과관계가 있으나 전문가 분석 필요 → `Sense → Analyze → Respond` (전문가 자문, CPM, 상세 설계).
3. **Complex (복합)**: 해본 뒤에야 결과를 알 수 있음 → **`Probe → Sense → Respond`** (MVP 출시, Spike 탐색, 빠른 회고).
4. **Chaotic (혼돈)**: 인과관계 파악 불가능한 위기 → **`Act → Sense → Respond`** (지시적 리더십으로 일단 출혈을 막은 뒤 안정화).
5. **Confused (혼란)**: 어느 영역인지조차 모름 → 문제를 잘게 쪼개 각 조각을 4개 영역으로 분류.

### 6.3 PMBOK 8th Tailoring(맞춤형 조정) 4단계 프로세스
1. **초기 접근법 선택**: 조직 문화, 규제 강도, 제품 특성에 따라 Predictive/Agile/Hybrid 기본 뼈대 결정.
2. **조직 맞춤 조정**: PMO 거버넌스, EEF(보안 규정·계약 형태), 팀 숙련도에 맞게 산출물·회의 간소화 또는 보강.
3. **프로젝트 맞춤 조정**: 릴리스 주기, DoD 기준, 변경 통제 임계값(예: 예산 5% 이상만 CCB) 설정.
4. **지속적 개선**: 매 회고(Retrospective)와 단계 게이트(Phase Gate)마다 프로세스 효과성을 점검해 재조정.

---

## 7. Scaled Agile 심화: SAFe · WSJF 정량 계산 · LeSS · Disciplined Agile

대규모 엔터프라이즈 프로젝트에서는 단일 스크럼 팀(5~9명)이 아니라 수십 개 팀을 조율하는 **Scaled Agile** 역량이 시험에 출제됩니다.

### 7.1 SAFe (Scaled Agile Framework) 핵심 구조 & PI Planning
* **ART (Agile Release Train)**: 공통의 비즈니스/기술 미션을 향해 움직이는 5~12개 애자일 팀(약 50~125명)의 가상 조직("팀들의 팀").
* **PI (Program Increment)**: 보통 **8~12주(예: 2주 스프린트 5개: 4개 실행 + 1개 Innovation & Planning Sprint)** 단위의 박자(Cadence).
* **PI Planning (2일 전체 합동 워크숍)**: ART 소속 전원(비즈니스 오너, PO, SM, 개발자)이 모여 **Program Board** 에 팀 간 의존성(빨간 실 연결)과 리스크(**ROAM**: Resolved, Owned, Accepted, Mitigated)를 가시화하고 **PI Objectives** 에 커밋합니다.

### 7.2 WSJF (Weighted Shortest Job First) 정량 우선순위 계산 Lab

SAFe에서 제한된 용량(Capacity)으로 경제적 가치를 극대화하기 위해 백로그 순위를 매기는 핵심 공식입니다.

$$\text{WSJF} = \frac{\text{Cost of Delay (CoD)}}{\text{Job Size (또는 Duration)}}, \quad \text{CoD} = \text{User-Business Value} + \text{Time Criticality} + \text{RR|OE}$$
*(여기서 `RR|OE` = Risk Reduction or Opportunity Enablement, 각 항목은 수정 피보나치 `1, 2, 3, 5, 8, 13, 20`으로 상대 평가)*

* **실전 백로그 우선순위 산출 예제**:

| 피처 후보 | User-Business Value | Time Criticality | Risk Reduction / Opp. Enablement | **Cost of Delay (합계)** | Job Size (상대 크기) | **WSJF (`CoD / Size`)** | 실행 순위 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Feature A (법규 대응 암호화)** | 5 | **13** | 8 | $5+13+8 = \mathbf{26}$ | **2** | $26 / 2 = \mathbf{13.0}$ | **1순위** |
| **Feature B (대형 신규 AI 검색)** | **20** | 5 | 5 | $20+5+5 = \mathbf{30}$ | **13** | $30 / 13 = \mathbf{2.31}$ | **3순위** |
| **Feature C (결제 전환율 개선)** | 8 | 8 | 3 | $8+8+3 = \mathbf{19}$ | **5** | $19 / 5 = \mathbf{3.80}$ | **2순위** |

→ 총 가치(`CoD = 30`)는 `Feature B`가 가장 크지만, 크기가 너무 커서(`Job Size = 13`) **가장 작고 긴급한 `Feature A`(WSJF 13.0) → `Feature C`(3.80) 순으로 먼저 처리해야 전체 지연 비용을 최소화**할 수 있습니다!

### 7.3 주요 Scaled Agile 프레임워크 4종 비교

| 프레임워크 | 규모 및 철학 | 백로그 & PO 구조 | 핵심 조율 메커니즘 |
| :--- | :--- | :--- | :--- |
| **Scrum of Scrums (SoS)** | 2~5개 스크럼 팀 경량 조율 | 팀별 또는 통합 백로그 | 각 팀 대표(Ambassador)가 주 2~3회 모여 의존성/블로커 해결 |
| **LeSS (Large-Scale Scrum)** | 최대 8개 팀 (LeSS Huge는 그 이상) | **단 1명의 PO + 단 1개의 Product Backlog** | 모든 팀이 같은 Sprint 주기로 움직이며 공통 Sprint Review |
| **SAFe** | 대기업 포트폴리오·다수 ART (50~1000+명) | Portfolio → Program → Team 계층 백로그 | PI Planning, Release Train Engineer(RTE), WSJF |
| **Disciplined Agile (DA)** | PMI 공식 툴킷 ("Context Counts") | 상황별 맞춤 선택 (**Choose Your WoW**) | 특정 방법론 강제 없이 수백 개 프랙티스 중 팀 상황에 맞게 조합 |

---

## 8. 애자일 조달 계약 & Hybrid 전환 저항 극복 · 실전/시험 함정

### 8.1 애자일/하이브리드 프로젝트에 적합한 계약 모델
전통적 `FFP`는 요구사항이 확정되지 않은 애자일에 맞지 않아 변경 분쟁을 유발합니다.
1. **Fixed-Price Increments (고정가격 증분 계약)**: 전체 제품이 아니라 **개별 스프린트 또는 마일스톤 증분 단위로 고정 가격**을 책정하고, 매 반복 후 고객이 계속 진행 또는 조기 종료(Exit)를 선택합니다.
2. **Capped Time & Materials (상한선 T&M / NTE)**: 시간·자재 단가로 유연하게 개발하되 총 지출 상한선(Not-to-Exceed)을 설정해 구매자 예산 폭증을 막습니다.
3. **Target Cost + Risk/Reward Sharing**: 목표 원가보다 싸게 완성하면 절감액을 공유하고, 초과 시에도 리스크를 공동 분담합니다.

### 8.2 Hybrid 환경에서의 4대 전형적 충돌과 해법
* **충돌 1 (예산·일정 게이트 vs 애자일 유연성)**: 경영진은 연간 확정 예산과 출시일을 요구하고 팀은 2주 스프린트로 범위를 조율할 때 → **고정된 예산과 출시일(Timebox/Costbox) 내에서 범위(Scope)를 유연하게 조정(MoSCoW 우선순위: Must/Should/Could/Won't)** 합니다.
* **충돌 2 (규제 문서 요구 vs Working Software)**: 의료/금융 규제 감사가 상세 설계서와 추적 매트릭스(RTM)를 요구할 때 → **"Working software over comprehensive documentation"은 문서 제로(0)가 아닙니다!** 규제 필수 문서는 `DoD`에 포함하거나 자동 생성(CI/CD 테스트 로그 = 증거)으로 경량화해 충족합니다.

> **🎯 실전/시험 함정 6선 (Domain III 심화)**
> 1. **PO의 부재/응답 지연**: 개발팀이 스토리 명확화를 기다리느라 스프린트가 멈췄다면? Scrum Master/PM이 대신 요구사항을 결정하지 말고, **즉시 PO와의 협업을 촉진(Impediment 제거)하고 PO 대리 권한 또는 정기 Backlog Refinement 시간을 확보**해야 합니다.
> 2. **스프린트 중반 범위 변경**: 스폰서가 진행 중인 스프린트에 급한 신규 기능을 넣으려 하면? **스프린트 목표(Sprint Goal)를 훼손하므로 거부하고 Product Backlog에 등록(PO 우선순위화)** 하되, 만약 시장 상황 급변으로 기존 Sprint Goal 자체가 무의미해졌다면 **PO만이 해당 스프린트를 취소(Cancel)** 할 수 있습니다.
> 3. **Daily Scrum 15분 초과**: 개발자들이 매일 기술 아키텍처 논쟁으로 Daily Scrum을 45분씩 끈다면? PM이 참석해 중단시키기보다 **15분 타임박스를 지키고 상세 기술 토론은 별도 후속 회의(Parking Lot / After-party)로 분리하도록 코칭**합니다.
> 4. **Kanban 병목 방치**: 테스트 컬럼의 `WIP Limit`이 3인데 5개가 쌓여 있다면? 개발자가 새 기능 코딩을 멈추고(**Stop Starting**) 테스트가 끝날 때까지 다 같이 돕도록(**Swarming**) 유도합니다.
> 5. **Velocity 비교 오용**: 경영진이 A팀(Velocity 45)과 B팀(Velocity 30)을 비교해 B팀을 문책하려 한다면? PM은 **Story Point는 팀 고유 상대 단위이므로 팀 간 비교는 무의미하며 가치(Value/Outcome)와 예측 안정성으로 평가해야 함**을 설명해야 합니다.
> 6. **MVP 오해**: "일정이 촉박하니 테스트를 빼고 버그가 있어도 MVP로 먼저 출시하자" → 오답! MVP라도 **Definition of Done(DoD)과 핵심 품질 기준을 반드시 충족**해야 합니다.


---

## 9. Value Stream Mapping(VSM) 정량 최적화 & 하이브리드 전환 6단계 로드맵

### 9.1 Value Stream Mapping(VSM)과 Process Cycle Efficiency(PCE) 계산 Lab
애자일과 린(Lean)에서는 개별 개발자의 코딩 속도보다 **"고객 요청이 최종 가치로 인도되기까지 전체 흐름에서 대기(Wait) 낭비를 얼마나 줄였는가"** 를 중시합니다.

* **실전 워크플로우 계측 사례**:
  1. 백로그 대기: 5일 (대기)
  2. 기능 개발(Coding & Unit Test): **3일 (Value-Added)**
  3. 코드 리뷰 큐 대기: 2일 (대기) + 리뷰 **0.5일 (Value-Added)**
  4. QA 환경 배정 대기: 6일 (대기) + 통합/보안 테스트 **1.5일 (Value-Added)**
  5. 운영 배포 승인(CAB) 대기: 4일 (대기)
* **정량 지표 산출**:
  - **Total Lead Time**: $5 + 3 + 2 + 0.5 + 6 + 1.5 + 4 = \mathbf{22\text{일}}$
  - **Total Value-Added Time (Touch Time)**: $3 + 0.5 + 1.5 = \mathbf{5\text{일}}$
  - **Process Cycle Efficiency (PCE)**: $\frac{5}{22} \times 100\% = \mathbf{22.7\%}$ (전체 시간의 **77.3%가 대기 낭비**!)
* **PM의 개선 우선순위**: 코딩 시간(3일)을 2일로 줄이려 야근을 시키는 것은 효과가 미미합니다. 대신 **QA 자동화(6일 대기 제거)** 와 **사전 승인된 표준 배포 파이프라인(4일 CAB 대기 제거)** 을 구축하면 Lead Time이 22일 → 12일로 단축되고 PCE가 **41.7%** 로 급상승합니다.

### 9.2 전통 조직의 Hybrid/Agile 전환 6단계 로드맵
1. **변화 명분 확립 & 파일럿 선정**: 전체 조직을 한 번에 바꾸려다 실패하지 말고, 가시성이 높고 실패 비용이 감당 가능한 1~2개 파일럿 팀을 선정합니다.
2. **경영진 스폰서십 & PMO 거버넌스 정렬**: 연간 고정 예산 승인 방식을 **분기별 투자 펀딩(Lean Portfolio Funding) 및 마일스톤 게이트 기반 하이브리드** 로 조정합니다.
3. **도구 및 정보 방열기(Information Radiator) 구축**: 물리적/디지털 칸반 보드, Burn-Up 차트, CI/CD 파이프라인을 구축해 진척을 투명하게 공개합니다.
4. **역할 재정의 & 집중 교육**: 기존 기능 관리자(Functional Manager)와 PM에게 **Servant Leadership, PO 역할, Story Point 추정** 교육을 제공합니다.
5. **규제·감사 요구사항의 애자일 통합**: 기존 Waterfall식 수백 페이지 문서 대신, 자동 테스트 로그와 스프린트 리뷰 녹화/승인 기록을 **규제 증적(Audit Evidence)** 으로 인정받도록 감사팀과 사전 합의합니다.
6. **점진적 확장 & 회고 루프**: 파일럿 성과(Lead Time 단축, 결함 감소)를 바탕으로 CoP(실천 공동체)를 통해 타 부서로 확산합니다.

---

## 10. Agile · Hybrid 종합 실전 케이스 스터디

### 케이스: 글로벌 커머스 플랫폼 차세대 개편 (하드웨어 POS + 클라우드 결제 앱)
* **상황**: 전국 500개 오프라인 매장의 POS 단말기 교체(하드웨어 발주·설치·규제 인증)와 클라우드 기반 모바일 앱/결제 백엔드 개발을 동시에 추진 중입니다. 모바일 팀은 2주 Sprint로 개발하고 있는데, 3번째 스프린트 도중 ① 마케팅 임원이 신규 쿠폰 기능을 이번 스프린트에 즉시 넣어달라고 개발팀 리드에게 직접 요청했고, ② QA 컬럼의 `WIP Limit = 3`에 카드 5개가 몰려 이월(Carryover)이 발생했으며, ③ 하드웨어 POS 인증 지연으로 전체 통합 테스트 일정이 위협받고 있습니다.
* **PMP 모범 해법 단계별 분석**:
  1. **생명주기 선택 (Hybrid)**: 하드웨어 POS 발주·설치·인증 트랙은 **Predictive(CPM & 조달 계약)** 로 관리하고, 모바일·백엔드 트랙은 **Scrum + Kanban WIP 제어** 로 운영하는 이중 트랙 하이브리드 구조를 유지합니다.
  2. **스프린트 중 범위 침투 차단**: Scrum Master/PM은 개발팀 리드를 보호하고, 마케팅 임원을 **Product Owner(PO)에게 안내해 Product Backlog에 신규 쿠폰 스토리를 등록·WSJF/비즈니스 가치 기준으로 우선순위화**하도록 합니다.
  3. **QA 병목 해소 (`Stop Starting, Start Finishing`)**: 일일 스크럼에서 개발팀이 새 스토리 착수를 중단하고 **QA 테스트 자동화·검증에 Swarming** 해 WIP Limit(3개) 이내로 흐름을 복구합니다.
  4. **트랙 간 의존성 조율**: `Scrum of Scrums` 또는 주간 통합 동기화 회의에서 하드웨어 인증 지연(이슈)에 대응해 **소프트웨어 Mock/에뮬레이터 기반 선행 통합 테스트**를 수행하도록 리스크 완화(Mitigate) 계획을 세웁니다.


### 10.1 Agile · Hybrid 최종 시험 점검표 (Quick Decision Check)
* **Daily Scrum 참가자 제한**: 개발자(Developers) 중심의 15분 자체 동기화 행사이며, PO나 경영진이 진척을 추궁하는 자리가 아닙니다. 장애물(Impediment)만 Scrum Master가 받아서 해결합니다.
* **Sprint Review vs Sprint Retrospective**: Review는 **"제품(Product/Increment)"** 에 대한 데모와 이해관계자 피드백 수집이고, Retrospective는 **"사람·프로세스·도구(Way of Working)"** 에 대한 팀 내부 개선 회고입니다.
* **Agile Escalation 금지 원칙**: 애자일 팀 내에서 스토리 추정 이견이나 기술 선택 갈등이 생겼을 때 PM이 임의로 결정하거나 스폰서에게 넘기지 말고, 팀이 **Spike 또는 합의 워크숍**으로 스스로 결정하도록 촉진해야 합니다.
