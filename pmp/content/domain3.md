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
