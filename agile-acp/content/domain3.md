# Domain 3: Kanban · XP · Flow Metrics · Technical Excellence (25%)

> **핵심 목표**: PMI-ACP Delivery(28%) 도메인의 양대 축인 **Kanban(흐름 제어 및 Flow Metrics)**과 **Extreme Programming(XP 기술 탁월성 · CI/CD · BDD/ATDD)**을 완전히 정복합니다. Kanban 6대 실천법, **WIP Limit & Swarming**, **Classes of Service**, **Little's Law (`Cycle Time = WIP / Throughput`)**, **Flow Efficiency**, **Cumulative Flow Diagram (CFD)** 병목 진단, **Work Item Age & 85% SLE**, **TDD (`Red-Green-Refactor`)**, **Trunk-Based CI**, **Technical Debt Quadrant**, **BDD/ATDD (`Three Amigos`)**, 그리고 **Feature Toggle (Deployment vs Release 분리)**까지 심층 분석합니다.

---

## 1. Kanban 방법론 & Pull 기반 흐름 제어 (Flow Management)

### 1.1 Kanban의 4대 기본 원칙 & 6대 핵심 실천법 (David J. Anderson)

Scrum이 역할·이벤트·산출물을 새로 규정하는 프레임워크라면, Kanban은 **현재 조직이 하고 있는 방식에서 출발해 마찰 없이 점진적·진화적 개선을 이끄는 흐름 관리 방법론**입니다.

* **변화 관리 3+1 원칙**: ① *지금 하고 있는 일에서 시작하라(Start with what you do now)*, ② *진화적 변화를 추구하기로 합의하라*, ③ *현재의 프로세스·역할·직책을 존중하라*, ④ *모든 계층에서 리더십 행동을 장려하라*.
* **서비스 인도 6대 핵심 실천법 (6 Core Practices)**:
  1. **흐름 시각화 (Visualize the Workflow)**: 보이지 않는 지식 노동(대기·리뷰·QA·블로커)을 Kanban 보드 컬럼과 스윔레인으로 완전히 드러냄.
  2. **진행 중 작업 제한 (Limit WIP)**: 각 단계(In Dev, Code Review, QA)의 동시 진행 상한을 강제해 **Push 시스템을 Pull 시스템으로 전환**.
  3. **흐름 관리 (Manage Flow)**: 개인의 바쁨(Busyness)이 아니라 **작업 아이템이 보드를 통과하는 속도와 예측성(Flow Metrics)**을 최적화.
  4. **정책 명시화 (Make Policies Explicit)**: "어떤 조건을 만족해야 Review 컬럼으로 넘어갈 수 있는가?", "긴급 작업 조건은?" 같은 암묵적 규칙을 보드 위에 명확히 게시.
  5. **피드백 루프 구현 (Implement Feedback Loops)**: Kanban 케이던스(데일리 스탠드업, 보충 회의, 서비스 인도 리뷰, 운영 리뷰) 정례화.
  6. **협력적 개선 및 실험적 진화 (Improve Collaboratively, Evolve Experimentally)**: 과학적 가설과 모델(TOC, Little's Law)을 바탕으로 실험·측정·개선.

### 1.2 WIP Limit · Pull System · Swarming ("Stop Starting, Start Finishing")

왜 모든 개발자에게 일을 동시에 3개씩 할당하면 완료 속도가 느려질까요?
* **컨텍스트 스위칭(Context Switching) 비용**: Gerald Weinberg의 연구에 따르면 동시에 2개 프로젝트를 수행하면 전환 비용으로 20% 손실, 3개는 40% 손실, 5개 이상을 동시에 진행하면 **가치 창출 시간은 25% 미만**으로 추락하고 75%가 상태 복구와 오버헤드로 증발합니다.
* **Push vs Pull System**:
  - **Push**: 상사나 앞 단계가 팀의 여유와 무관하게 계속 일을 밀어 넣음 → 대기열(Queue) 폭증, 결함 누적.
  - **Pull**: 뒤 단계(예: QA 또는 Code Review)의 WIP 슬롯이 비었을 때만 앞 단계의 완료 작업을 **당겨옴**.
* **WIP 한계 도달 시 행동 — Swarming (스워밍)**:
  - `Code Review (WIP Limit: 2)` 컬럼이 꽉 찼는데 개발자 A가 자기 티켓을 끝냈다면? **절대 새 티켓을 `In Dev`로 끌어오지 않습니다!** 대신 개발자 A는 즉시 멈추고 `Code Review`나 `QA`에 막혀 있는 동료의 작업을 함께 돕는 **Swarming**을 수행해 우측 병목을 먼저 해소합니다.
* **Kanban 일일 스탠드업의 핵심 차이**: Scrum의 사람 중심 진행이 아니라 **보드의 우측(완료에 가장 가까운 컬럼)에서 좌측 방향으로 티켓을 훑으며(`Walk the Board`)** "왜 이 티켓이 아직 끝나지 못하고 막혀 있는가?"에 집중합니다.

### 1.3 4대 Classes of Service (서비스 등급) & 차등 정책

모든 작업이 동일한 Cost of Delay를 갖지 않으므로, Kanban 보드에는 수평 스윔레인(Swimlane)으로 **4가지 서비스 등급**과 명시적 SLA를 둡니다.

| Class of Service | Cost of Delay 프로파일 | 보드 처리 규칙 & WIP 통제 | 시험·실무 함정 |
| :--- | :--- | :--- | :--- |
| **1. Expedite (긴급 — 은색/빨간 탄환)** | 즉각 발생하며 시간 경과 시 지수적으로 폭증 (치명적 프로덕션 장애) | **다른 WIP Limit을 일시 무시하고 최우선 Swarming** — 단, **동시 허용 건수는 전체 보드에서 1건(또는 극소수)**으로 제한 | 경영진·영업이 모든 기능을 Expedite로 넣으면 표준 흐름이 100% 마비됨 → **엄격한 진입 자격(Explicit Policy) 필수!** |
| **2. Fixed Date (고정 납기)** | 특정 날짜 전까진 낮으나 마감일 경과 시 막대한 페널티/가치 0 | 마감일에서 85% Cycle Time을 역산한 시점에 투입, 마감 임박 시 우선순위 상향 | 너무 일찍 시작해 장기 WIP로 방치하거나, 너무 늦게 시작해 납기 폭발 |
| **3. Standard (표준)** | 선형적으로 증가 | FIFO 또는 WSJF 순서로 일반 Pull 흐름 진행 (전체 용량의 70~80%) | 표준 항목이 Expedite에 밀려 기아(Starvation) 상태에 빠지지 않도록 모니터링 |
| **4. Intangible (무형/기술기반)** | 단기 손실 0처럼 보이나 장기 누적 시 시스템 마비 (리팩토링, 인프라 업그레이드) | **전체 WIP/용량의 일정 비율(예: 15~20%)을 고정 할당(Capacity Allocation)** | 할당량 없이 우선순위로만 경쟁하면 영원히 Standard에 밀려 기술 부채 폭발 |

### 1.4 Kanban 핵심 케이던스 & Scrumban 전환 패턴

* **Kanban 3대 핵심 미팅 케이던스**:
  1. **Replenishment Meeting (보충 회의)**: 주 1~2회 또는 풀(To Do)이 Trigger Point 아래로 내려갈 때 PO와 팀이 모여 다음에 착수할 최고 가치 항목을 선별·보충.
  2. **Service Delivery Review (서비스 인도 리뷰)**: 격주/월간 단위로 실제 고객 인도 성과(Cycle Time 분포, SLE 준수율, Throughput 추세)를 점검하고 흐름 정책을 개선.
  3. **Operations Review (운영 리뷰)**: 다수의 Kanban 서비스 팀 간 상호 의존성과 시스템 전체 엔드투엔드 병목을 조율하는 상위 거버넌스 리뷰.
* **Scrumban (스크럼반)**: Scrum의 정례 리뷰/회고 리듬과 역할은 유지하되, 고정 스프린트 커밋 대신 Kanban의 **컬럼별 WIP Limit, Pull 보충(On-demand Planning), Flow Metrics**를 결합한 하이브리드 형태입니다. 신규 개발과 비정형 운영/핫픽스 대응이 뒤섞인 팀에 매우 강력합니다.

---

## 2. Flow Metrics, Little's Law & CFD 정밀 진단

### 2.1 Little's Law (리틀의 법칙) — 흐름 경제학의 물리 법칙

대기행렬 이론(Queueing Theory)의 근간인 John Little의 정리는 어떤 안정된 흐름 시스템에서도 성립합니다.

$$\text{Average Cycle Time} = \frac{\text{Average WIP}}{\text{Average Throughput}}$$

* **실전 수치 해석**:
  - 현재 팀의 평균 WIP가 **20개**이고, 주당 평균 완료량(Throughput)이 **5개/주**라면?
  - 어떤 작업 하나가 착수되어 완료되기까지 평균 걸리는 시간(`Cycle Time`)은 `20 / 5 = 4주`입니다!
  - 팀이 인원을 2배로 늘리지 않고도 **WIP Limit을 20개에서 10개로 절반만 줄이면**(Throughput은 컨텍스트 스위칭 감소로 보통 유지되거나 오히려 상승), 평균 Cycle Time은 **`10 / 5 = 2주`로 즉시 50% 단축**됩니다!
* **성립 전제 조건 (시험 중요!)**: ① 시스템 평균 유입률(Arrival Rate) ≈ 평균 완료율(Departure Rate), ② 장기간 관측 시 WIP 연령이 무한정 증가하지 않고 보존(Conservation of Flow)되어야 하며, 일관된 시작·종료 경계를 유지해야 합니다.

### 2.2 Cycle Time vs Lead Time vs Flow Efficiency

```
[고객 요청 접수] ──── 대기(Backlog) ────▶ [팀 착수(In Progress)] ──── 개발/대기/리뷰/QA ────▶ [프로덕션 배포/완료]
|<─────────────────────────── Lead Time (고객 관점 총 소요시간) ────────────────────────────────────>|
                                         |<──────────── Cycle Time (실행 관점 소요시간) ─────────────>|
```

* **Lead Time (리드 타임)**: 고객이 요청을 접수한 순간(Commitment Point 이전 Backlog 대기 포함)부터 최종 가치를 인도받을 때까지의 총 시간. **고객이 실제로 체감하는 응답 속도**입니다.
* **Cycle Time (사이클 타임)**: 팀이 작업을 실제로 착수(In Progress 진입)한 순간부터 완료(Done)할 때까지의 경과 시간. **팀의 내부 실행 프로세스 속도**입니다.
* **Flow Efficiency (흐름 효율성)**:
  $$\text{Flow Efficiency (\%)} = \frac{\text{Active Touch Time (실제 가치 작업 시간)}}{\text{Total Lead Time (작업 시간 + 대기 시간)}} \times 100$$
  - **놀라운 실증 사실**: 일반 기업 소프트웨어 조직의 Flow Efficiency는 놀랍게도 **5% ~ 15%**에 불과합니다! 즉, 20일 걸리는 기능 중 실제 개발/테스트가 이뤄진 시간은 고작 2일이고 나머지 **18일(90%)은 리뷰 대기, QA 대기, 타 부서 승인 대기, 환경 구축 대기로 허비**됩니다.
  - 따라서 납기를 절반으로 줄이려면 개발자에게 "타자를 더 빨리 치라"고 다그칠 것이 아니라, **대기열(Wait States)과 핸드오프를 제거**해야 합니다!

### 2.3 Cumulative Flow Diagram (CFD) 해부 & 병목 패턴 진단

**누적 흐름도(CFD)**는 X축을 시간(날짜), Y축을 누적 작업 아이템 수(Count)로 하여 각 워크플로우 상태(예: Done, In QA, In Review, In Dev, Ready)를 아래에서 위로 쌓아 올린 면적 차트입니다.

| CFD 기하학적 요소 | 측정하는 핵심 지표 | 정상/건강한 상태 | 위험/병목 진단 패턴 |
| :--- | :--- | :--- | :--- |
| **수직 두께 (Vertical Height)** | 특정 시점의 해당 단계 **WIP** | 모든 상태 밴드의 두께가 **일정하고 얇음** | 특정 밴드(예: `In QA`)만 위아래로 급격히 두꺼워짐(Bulging) → **QA 단계에 막대한 병목 발생!** |
| **수평 거리 (Horizontal Distance)** | 대략적 평균 **Cycle Time** (선입선출 가정 시) | 상단 투입선과 하단 Done선 간격이 좁고 일정 | 두 선의 수평 거리가 점점 넓어짐 → **고객이 기능을 받는 시간이 계속 지연되는 중** |
| **최하단 Done선 기울기 (Slope)** | 평균 **Throughput (처리율)** | 일정하고 가파른 우상향 직선 유지 | 기울기가 수평(0)에 가까워짐 → **완료되는 일이 없음 (블로커 정체 또는 QA/배포 마비)** |
| **평행하지 않고 벌어지는 밴드 (S-Curve / 계단식)** | 유입률 > 완료율 불균형 | 착수선과 완료선이 **평행하게** 나아감 | 착수만 계속하고 완료가 멈춘 계단식 폭증 → **WIP Limit 미작동 또는 거대 배치(Big Batch) 릴리스 습관** |

> **🎯 실전/시험 함정**: CFD에서 `Done` 곡선이 절대로 아래로 내려갈 수 있을까요? **불가능합니다!** (완료된 아이템을 되돌리지 않는 한 누적 차트이므로 항상 단조 증가하거나 수평이어야 합니다.) 만약 CFD가 계단식으로 평평하다가 2주마다 한 번씩 수직 점프한다면, 팀이 작은 단위로 지속 배포하지 않고 **스프린트 마지막 날 한꺼번에 몰아서 완료 처리(Mini-Waterfall)**하고 있다는 확실한 증거입니다.

### 2.4 Work Item Age (Aging WIP) & Cycle Time Scatterplot (85% SLE)

* **4대 필수 Flow Metrics (ProKanban / Kanban Guide)**:
  1. **WIP**: 현재 진행 중인 아이템 수
  2. **Throughput**: 단위 시간당 완료된 아이템 수
  3. **Cycle Time**: 완료된 아이템의 착수→완료 경과 시간
  4. **Work Item Age (작업 연령)**: **아직 완료되지 않은 현재 진행 중(In-Progress) 아이템이 착수 후 몇 일째 머물러 있는가?**
* **왜 Work Item Age가 가장 강력한 선행(Leading) 지표인가?**:
  - `Cycle Time`은 작업이 이미 끝난 뒤에야 나오는 사후(Lagging) 지표입니다. 반면 `Work Item Age`는 데일리 스탠드업에서 **"지금 `In Review`에 있는 티켓 #402가 벌써 7일째인데 우리 85% SLE가 8일이다!"**처럼 문제가 터지기 전에 실시간 조기 경보를 울려줍니다.
* **Service Level Expectation (SLE) & Scatterplot (산점도)**:
  - 과거 완료된 수백 개 티켓의 Cycle Time을 점으로 찍은 산점도(Scatterplot)를 보면 정규분포가 아니라 오른쪽 꼬리가 긴 비대칭 분포(Long-tail)를 보입니다.
  - 따라서 **평균(Average)이 아니라 백분위수(Percentile)**를 써야 합니다! 예를 들어 점들의 아래쪽 85%를 자르는 선이 `8일`이라면, 팀의 **SLE는 "85%의 작업은 착수 후 8일 이내에 완료한다"**가 됩니다.

---

## 3. Extreme Programming (XP) 기술 탁월성 & 지속적 통합

애자일 프로젝트가 초기 몇 달은 빠르다가 6개월 뒤부터 버그와 수정 공포로 멈춰 서는 이유는 **프로세스(Scrum)만 도입하고 기술 실천법(XP)을 빠뜨렸기 때문**입니다.

### 3.1 XP 5대 가치 & 12대 핵심 기술 실천법

* **XP 5대 가치 (Kent Beck)**: **Communication (소통)** · **Simplicity (단순성)** · **Feedback (피드백)** · **Courage (용기)** · **Respect (존중)**.
* **XP 핵심 엔지니어링 실천법 상호 보완 고리**:
  - **Whole Team (전체 팀)** · **Planning Game** · **Small Releases (작은 릴리스)** · **Customer Tests (인수 테스트)**
  - **Simple Design** · **TDD (Test-First)** · **Pair Programming** · **Refactoring**
  - **Collective Code Ownership (공동 코드 소유권)** · **Continuous Integration (지속 통합)** · **Coding Standards** · **Sustainable Pace (지속 가능한 속도 — 주 40시간/야근 금지)** · **Metaphor (시스템 메타포)**.

### 3.2 TDD (`Red → Green → Refactor`) & Simple Design 4원칙

```
   ┌────────────────────────────────────────────────────────────┐
   ▼                                                            │
[1. RED] 실패하는 자동화 단위 테스트 1개를 먼저 작성            │
   │     (원하는 외부 동작과 인터페이스 먼저 설계)              │
   ▼                                                            │
[2. GREEN] 해당 테스트만 통과하는 가장 단순한 최소 코드 작성    │
   │       (죄악이라도 허용 — 빠르고 단순하게 통과 확인)        │
   ▼                                                            │
[3. REFACTOR] 테스트가 100% 초록불인 안전망 아래 코드 구조 개선 │
   │          (중복 제거, 명명 명확화, 결합도 축소)             │
   └────────────────────────────────────────────────────────────┘
```

* **Kent Beck의 Simple Design 4대 규칙 (우선순위 순)**:
  1. **Passes all tests** (모든 테스트를 통과해 의도한 대로 정확히 동작한다)
  2. **Reveals intention** (코드를 읽는 다른 개발자에게 설계 의도가 명확히 드러난다)
  3. **No duplication (DRY)** (지식·로직의 중복이 없다)
  4. **Fewest elements** (위 3가지를 만족하는 선에서 불필요한 클래스·추상화·메서드 수를 최소화한다 — **YAGNI**: You Aren't Gonna Need It).

> **🎯 실전/시험 함정**: "일정이 촉박하므로 이번 스프린트에는 TDD와 리팩토링을 생략하고 기능만 빠르게 구현한 뒤 다음 달에 테스트를 작성하자"는 결정은 **속도를 오히려 가장 늦추는 치명적 안티패턴**입니다. 테스트 없는 코드는 작은 변경마다 회귀 결함을 만들어 디버깅 시간을 기하급수적으로 늘립니다.

### 3.3 Pair Programming · Mob Programming · Collective Code Ownership

* **Pair Programming (짝 프로그래밍)**:
  - **Driver (운전자)**: 키보드를 잡고 현재 줄의 코드 구현에 집중.
  - **Navigator (항해사)**: 한 걸음 물러나 전체 아키텍처, 놓친 엣지 케이스, 테스트 시나리오, 더 나은 네이밍을 실시간 검토.
  - **핵심 효과**: ① 비동기 Pull Request(PR) 리뷰 대기열(`Flow Efficiency` 저하 주범)을 **0초**로 제거, ② 1인 독점 지식(**Bus Factor = 1**) 해소, ③ 약 15%의 추가 인시 비용으로 **결함률 15~50% 감소**.
* **Mob / Ensemble Programming**: 팀 전체(3~6명, 개발+QA+UX)가 하나의 화면과 키보드를 공유(타이머 10~15분마다 Driver 순환)하며 복잡하거나 고위험인 도메인을 실시간으로 함께 설계·구현합니다. 핸드오프와 대기 시간이 **완전히 0**이 됩니다.
* **Collective Code Ownership (공동 코드 소유권)**: "이 모듈은 김 대리만 건드릴 수 있다"는 개인 소유권을 폐기하고, 자동화 테스트(TDD)의 보호 아래 **팀의 누구든 필요한 어느 파일이든 안전하게 수정·개선**할 수 있게 합니다.

### 3.4 Continuous Integration (CI) & Trunk-Based Development (TBD)

* **CI의 진정한 의미**: 단순히 Jenkins나 GitHub Actions 서버를 띄우는 것이 CI가 아닙니다! Martin Fowler의 정의에 따라 **모든 개발자가 하루 최소 1회 이상 자신의 작업을 메인 브랜치(Trunk/Main)에 통합**하고, 통합 시마다 자동화 빌드와 전체 회귀 테스트가 수분 내에 실행되어 즉각 검증하는 **개발 습관**입니다.
* **Trunk-Based Development (TBD) vs Long-Lived Feature Branches**:
  - **장기 브랜치 안티패턴**: 3주짜리 `feature/payment` 브랜치를 따서 따로 일하면 병합일(Merge Day)에 수천 줄의 충돌과 동작 불일치(**Integration Hell**)가 폭발합니다.
  - **TBD 정석**: 모든 커밋은 하루 내로 `main` (또는 아주 짧은 수명의 1~2일 PR)에 병합되며, 미완성 기능이 사용자에게 노출되지 않도록 **Branch by Abstraction**과 **Feature Toggle**로 보호합니다.
  - **Broken Build 철칙**: `main` 빌드가 빨간불(실패)이 되면 **새 기능 개발을 모두 멈추고 즉시 복구하거나 커밋을 롤백**하는 것이 최우선 임무입니다.

### 3.5 Refactoring & Technical Debt Quadrant (Martin Fowler)

* **Refactoring**: 소프트웨어의 **외부 관측 가능한 동작(External Behavior)은 단 하나도 바꾸지 않으면서** 내부 코드의 가독성·유지보수성·설계 구조를 개선하는 행위입니다. (단, 자동화 테스트 없이 구조를 고치는 것은 리팩토링이 아니라 위험한 도박입니다!)
* **Boy Scout Rule**: *"캠핑장을 떠날 때는 처음 왔을 때보다 더 깨끗하게 치우고 떠나라"* — 기능을 추가하거나 버그를 수정할 때마다 주변의 지저분한 코드도 조금씩 리팩토링합니다(별도의 '리팩토링 스프린트'를 모으지 않음).
* **Martin Fowler의 기술 부채 사분면 (Technical Debt Quadrant)**:

| 구분 | **신중함 (Prudent)** | **무모함 (Reckless)** |
| :--- | :--- | :--- |
| **의도적 (Deliberate)** | *"지금 당장 출시해야 시장 기회를 잡는다. 이 트레이드오프 결과(이자)를 감수하고 다음 스프린트에 갚겠다."* **(전략적 레버리지 허용)** | *"설계나 테스트를 짤 시간이 어디 있나? 일단 돌아가게만 짜고 넘기자."* **(❌ 최악의 붕괴 원인)** |
| **비의도적 (Inadvertent)** | *"만들고 나서야 더 나은 도메인 설계 패턴이 있었음을 깨달았다."* **(학습의 자연스러운 부산물 → 지속 리팩토링)** | *"계층 분리나 의존성 주입이 뭔가요? 그냥 복붙했는데요."* **(❌ 역량 교육 및 페어링 필요)** |

---

## 4. BDD · ATDD · Specification by Example & 현대 DevOps 파이프라인

### 4.1 TDD vs ATDD vs BDD 비교

| 구분 | TDD (Test-Driven Dev) | ATDD (Acceptance TDD) | BDD (Behavior-Driven Dev) |
| :--- | :--- | :--- | :--- |
| **초점 & 질문** | 코드·단위 모듈 구현 품질<br>(*"코드를 올바르게 만들었는가?"*) | 비즈니스 인수 기준 충족 여부<br>(*"올바른 시스템을 만들었는가?"*) | **비즈니스 행위와 도메인 공통 언어**<br>(*"시스템이 기대한 가치대로 행동하는가?"*) |
| **주요 참여자** | 개발자 | **Three Amigos (PO · Dev · QA)** | 비즈니스 이해관계자 · PO · Dev · QA |
| **명세 형식** | xUnit 단위 테스트 코드 | 구체적 입출력 예시 표 (Specification by Example) | **Gherkin (`Given - When - Then`)** Living Documentation |

* **Three Amigos (세 친구 협업)**: 스토리에 착수하기 전 **비즈니스(PO: 무엇을?) + 개발(Dev: 어떻게?) + 테스트(QA: 만약 ~하면?)** 3인이 짧게 모여 구체적 예시와 예외 케이스를 합의합니다. 이를 통해 코딩 후 QA에서 반송되는 핑퐁 낭비를 원천 제거합니다.
* **BDD Gherkin 예시** (UI 버튼 클릭이 아니라 도메인 행위 기술):
  ```gherkin
  Feature: VIP 고객 장바구니 무료 배송 적용
    Scenario: VIP 등급 고객이 최소 주문 금액 이상 결제 시 배송비가 면제된다
      Given 고객의 회원 등급이 "VIP"이고
      And 장바구니 상품 합계가 30,000원일 때
      When 고객이 주문 결제 화면으로 이동하면
      Then 계산된 배송비는 0원이어야 한다
  ```

### 4.2 Deployment vs Release 분리 (Feature Toggles · Canary · Blue-Green)

현대 애자일·DevOps에서는 코드를 서버에 올리는 기술 작업(**Deployment**)과 고객에게 기능을 여는 비즈니스 의사결정(**Release / Launch**)을 완전히 분리합니다.

* **Feature Toggle (Feature Flag)**:
  - 미완성 기능이 아직 숨겨져 있어도 코드를 하루 수차례 `main`에 통합하고 프로덕션에 안전하게 배포할 수 있게 합니다(**Dark Launch**).
  - 장애 발생 시 재배포·롤백 빌드 없이 **1초 만에 설정 플래그(Kill Switch)를 OFF**하여 장애 영향 반경을 0으로 만듭니다.
  - **주의**: 수명이 다한 임시 Release Toggle을 삭제하지 않고 방치하면 코드 분기 복잡도가 폭발하는 **Toggle Debt**가 발생하므로 만료일과 정리 태스크를 함께 관리해야 합니다.
* **Canary Release & Blue-Green Deployment**:
  - **Blue-Green**: 구버전(Blue)과 신버전(Green) 동일 환경을 두고 로드밸런서 라우팅을 일괄 전환 (즉각 롤백 가능).
  - **Canary**: 신버전에 전체 트래픽의 1% → 5% → 25% → 100% 순으로 점진 유입하며 에러율·지연시간 모니터링 후 안전 확장.

### 4.3 Definition of Done (DoD) vs Acceptance Criteria (AC)

| 비교 항목 | Definition of Done (DoD) | Acceptance Criteria (AC) |
| :--- | :--- | :--- |
| **적용 범위** | **제품의 모든 Increment 항목에 공통 적용**되는 글로벌 품질 체크리스트 | **특정 단일 User Story / PBI 하나에만 고유하게 적용**되는 비즈니스 동작 조건 |
| **작성 및 소유 주체** | 조직 표준 또는 **Scrum Team 전체** | **Product Owner** (Three Amigos 대화를 통해 구체화) |
| **포함 내용 예시** | • 단위 테스트 커버리지 80%+ & CI 통과<br>• 동료 코드 리뷰(또는 페어링) 완료<br>• SAST 보안 스캔 치명적 취약점 0건<br>• 스테이징 환경 배포 및 스모크 테스트 완료 | • 비밀번호는 영문+숫자+특수문자 10자 이상<br>• 5회 연속 실패 시 15분 계정 잠금<br>• 잠금 시 안내 이메일 자동 발송 |
| **시험 핵심 규칙** | **모든 AC를 통과해도 DoD를 충족 못 하면 'Done'이 아님!** | 스토리가 진화함에 따라 Refinement 중 업데이트 가능 |

---

## 5. Domain 3 실전 시나리오 오답 함정 총정리 6선

| 시험/현장 시나리오 | 절대 피해야 할 함정 오답 | PMI-ACP / Kanban / XP 정답 사고방식 |
| :--- | :--- | :--- |
| **1. `Code Review` 컬럼이 WIP Limit 5에 도달해 꽉 찼는데 개발자 A가 새 일을 시작하려 한다** | WIP Limit을 10으로 일시 상향 / A에게 새 티켓 할당 | **Pull 원칙 준수 — 새 작업 착수를 멈추고(`Stop Starting`) 리뷰 병목에 `Swarming` 투입** |
| **2. 고객이 개발 착수 후 완료까지 평균 3주나 걸린다고 불만이며 팀원들은 야근 중이다** | 개발자 충원 / 1인당 동시 할당 태스크 수 증가 | **Little's Law (`CT = WIP / Throughput`) 적용 → WIP Limit 축소 + `Flow Efficiency` 대기열 제거** |
| **3. CFD에서 `In QA` 밴드가 위아래로 두꺼워지고 `Done` 기울기가 수평으로 누웠다** | 개발 속도를 높여 더 많은 티켓을 QA에 투입 | **QA 병목(품질·테스트 자동화 부족) 진단 → 개발자도 QA/자동화(`ATDD`/`Swarming`)에 합류** |
| **4. 10개 백로그 중 3주 넘게 머무른 티켓 때문에 고객 SLA를 반복 위반한다** | 평균 Cycle Time만 보고하며 정상이라 안심 | **`Work Item Age (Aging WIP)` 매일 추적 + `85% SLE` 초과 임박 항목 우선 해결** |
| **5. 4주마다 긴 기능 브랜치를 합칠 때 수백 건의 Merge Conflict와 회귀 버그가 터진다** | 브랜치 관리 담당자 지정 / 코드 프리즈 기간 2주 설정 | **`Trunk-Based Development` + 일일 `Continuous Integration` + `TDD` + `Feature Toggle` 도입** |
| **6. 스토리는 기능(AC)이 다 동작하는데 보안 스캔과 통합 테스트가 안 되어 있다** | 일단 Done으로 치고 보안은 릴리스 직전 몰아서 검사 | **보안·테스트를 `Definition of Done (DoD)`에 내재화 — 미달 시 Increment 불인정** |


---

## 6. 애자일 품질 전략: 테스트 피라미드 · 탐색적 테스팅 · Shift-Left

### 6.1 Mike Cohn의 Test Pyramid vs Ice-Cream Cone 안티패턴

```
        / \             ← 10% E2E / UI 통합 테스트 (느림·취약·비용↑)
       /───\
      /     \           ← 20% Integration / API / Component 테스트
     /───────\
    /         \         ← 70% Unit Test (TDD · 밀리초 단위 실행 · 격리)
   /___________\
  [건강한 Test Pyramid]    vs    [❌ Ice-Cream Cone: 수동 UI/QA 70% + Unit 10% → 회귀 지옥]
```

* **왜 Ice-Cream Cone이 치명적인가?**: UI/E2E 셀레늄 테스트와 수동 QA에만 의존하면 테스트 1회 실행에 수 시간이 걸려 개발자가 변경을 두려워하고 피드백 루프가 끊깁니다. 애자일 팀은 **빠르고 결정론적인 단위 테스트(Unit Test) 70% 이상**을 TDD로 쌓아 즉각적 피드백을 얻습니다.

### 6.2 Agile Testing Quadrants (Brian Marick · Lisa Crispin) & Exploratory Testing

| 사분면 | 목적과 방향 | 주요 테스트 기법 | 자동화 / 실행 방식 |
| :--- | :--- | :--- | :--- |
| **Q1 (기술 지향 · 팀 지원)** | 내부 코드 설계·품질 보증 | **Unit Tests (TDD)**, Component Tests | **완전 자동화** (CI 매 커밋 실행) |
| **Q2 (비즈니스 지향 · 팀 지원)** | 비즈니스 기대 동작 검증 | **BDD / ATDD (Specification by Example)**, Prototype, Story Tests | **자동화** (Three Amigos 합의) |
| **Q3 (비즈니스 지향 · 제품 비평)** | 실제 사용자 관점의 예상 밖 결함 발견 | **Exploratory Testing (탐색적 테스팅)**, Usability Testing, UAT | **수동(인간 지능/호기심 활용)** |
| **Q4 (기술 지향 · 제품 비평)** | 비기능 요구사항(NFR) 한계 검증 | 성능/부하 테스트, 보안 취약점(SAST/DAST), 카오스 엔지니어링 | **전용 도구 자동화** |

* **Exploratory Testing (탐색적 테스팅 — Elisabeth Hendrickson / James Bach)**: 사전에 고정된 스크립트("1번 버튼 클릭 → 2번 입력")만 기계적으로 따라 하는 수동 테스트는 이미 아는 버그만 확인합니다. 탐색적 테스팅은 **학습 · 테스트 설계 · 실행을 동시에 수행하는 Session-Based 시간 박스(예: 60~90분 Charter) 탐사**로, 인간의 창의성과 직관을 동원해 예상치 못한 엣지 케이스를 찾아냅니다.
* **Shift-Left Testing & Security (DevSecOps)**: 보안 심사, 성능 테스트, 접근성 검증을 개발 완료 후 릴리스 직전(Right)으로 미루지 않고, **설계·코딩·CI 단계(Left)로 앞당겨** 발견 및 수정 비용을 10~100배 절감합니다.

---

## 7. Theory of Constraints (TOC) · 대기행렬 이론 · DORA 4대 지표

### 7.1 Eliyahu Goldratt의 제약 이론(TOC) 5단계 집중 프로세스

어느 사슬이든 그 강도는 **가장 약한 고리(제약/병목, Bottleneck)**에 의해 결정됩니다. 병목이 아닌 단계(Non-bottleneck)의 속도를 아무리 높여봐야 병목 앞의 대기열(WIP)만 쌓일 뿐 전체 처리량(Throughput)은 단 1%도 늘지 않습니다!

1. **Identify (제약 식별)**: CFD나 Flow Metrics에서 작업이 쌓이는 가장 좁은 병목(예: QA 환경, 보안 리뷰, 시니어 1인의 코드 리뷰)을 찾는다.
2. **Exploit (제약 극대화)**: 병목 자원이 가치 없는 회의·행정·결함 재작업으로 낭비되지 않도록 보호하고 최우선 작업만 집중시킨다.
3. **Subordinate (종속화)**: **앞선 모든 단계(예: 개발팀)의 속도와 WIP를 병목 단계의 처리 속도에 맞춰 의도적으로 늦춘다** (Pull System / Drum-Buffer-Rope).
4. **Elevate (제약 확장)**: 위 3단계로도 부족할 때 자동화 도구 투자, 교차 교육(Swarming), 인력 보강으로 병목 자체의 용량을 키운다.
5. **Prevent Inertia (타성 방지 & 반복)**: 한 병목이 해소되면 반드시 시스템 어딘가에 새로운 제약이 이동하므로 1단계로 돌아가 반복한다.

### 7.2 Kingman's Formula (대기행렬 U-커브) — 왜 100% 가동률이 재앙인가?

운영 관리(Queueing Theory)의 킹맨 공식에 따르면 대기 시간(Wait Time)은 자원 가동률(Utilization, $u$)에 대해 비선형으로 폭발합니다:
$$\text{Wait Time} \propto \frac{u}{1 - u}$$
* 가동률 $u = 50\%$ 일 때 대기 계수 = $0.5 / 0.5 = 1$
* 가동률 $u = 80\%$ 일 때 대기 계수 = $0.8 / 0.2 = 4$
* 가동률 $u = 95\%$ 일 때 대기 계수 = $0.95 / 0.05 = 19$ (**무려 19배 지연!**)
* 가동률 $u = 100\%$ 일 때 대기 시간 = **$\infty$ (무한대 — 시스템 마비!)**

> **🎯 실전/시험 함정**: 관리자가 *"개발자·QA 엔지니어가 잠시라도 노는 꼴을 못 보겠다며 모든 인원의 가동률(Utilization)을 100%로 꽉 채워 업무를 할당하라"*고 지시하면, 작은 변동이나 긴급 버그 하나만 들어와도 전체 납기가 무한대로 밀립니다. 고성능 애자일/Kanban 조직은 **예상치 못한 변동과 학습·Swarming을 흡수할 15~20%의 전략적 여유(Slack Time)**를 의도적으로 유지합니다!

### 7.3 DORA 4대 엔지니어링 성과 지표 & Flow Metrics 통합

| DORA 4대 지표 (Accelerate 연구) | 측정 대상 (속도 vs 안정성) | Elite 성과 기준 | 연계되는 Agile/XP 실천법 |
| :--- | :--- | :--- | :--- |
| **1. Deployment Frequency (배포 빈도)** | 인도 속도 (Throughput) | 온디맨드 (하루 수회 배포) | Small Batches, Trunk-Based CI, Feature Toggle |
| **2. Lead Time for Changes (변경 리드타임)** | 인도 속도 (Flow) | 1시간 ~ 1일 미만 | WIP Limit, Automated CI/CD, Pair Programming |
| **3. Change Failure Rate (변경 실패율)** | 안정성 / 품질 | 0 ~ 15% (낮을수록 우수) | **TDD**, **BDD/ATDD**, Definition of Done |
| **4. MTTR (평균 복구 시간)** | 복원력 (Resilience) | 1시간 미만 | Canary Rollback, **Feature Flag Kill Switch**, 관측성 |

* **DORA 연구의 핵심 결론**: 속도와 안정성은 트레이드오프가 아닙니다! Elite 팀은 느리게 조심조심 배포하는 저성과 팀보다 **배포를 수백 배 자주 하면서도 장애율은 훨씬 낮고 복구 속도도 수십 배 빠릅니다.**


### 7.4 실전 Kanban · Flow Metrics 계산 마스터 예제

어느 플랫폼 팀의 지난 8주간 실제 흐름 데이터를 측정한 결과는 다음과 같습니다:
- 평균 **WIP** = `18개` 티켓 (`In Dev 8` + `Code Review 6` + `In QA 4`)
- 평균 **Throughput** = `주당 6개` 완료
- 실제 **Active Touch Time**(개발·리뷰·QA 순수 작업) 합계 = `평균 1.5일`

1. **현재 평균 Cycle Time 계산 (Little's Law)**:
   - $\text{Cycle Time} = \frac{18}{6} = \mathbf{3\text{주 (21일)}}$
2. **현재 Flow Efficiency 계산**:
   - $\text{Flow Efficiency} = \frac{1.5\text{일}}{21\text{일}} \times 100 \approx \mathbf{7.1\%}$ (나머지 **92.9%**가 대기 시간!)
3. **개선 처방 및 결과**:
   - 팀이 `Code Review` WIP Limit을 `2`로, 전체 WIP Limit을 **`9개`**로 절반 제한하고, 리뷰 적체 시 개발자들이 즉시 **Swarming**하며 **Pair Programming**을 도입한 결과 Throughput은 `주당 6개`로 유지(오히려 `7개`로 상승)되었습니다.
   - 개선 후 Cycle Time = $\frac{9}{6} = \mathbf{1.5\text{주 (10.5일)}}$ → **인력 1명 추가 없이 고객 인도 속도가 2배 빨라졌습니다!**
