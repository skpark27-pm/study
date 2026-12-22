# Domain 4: Scaled Agile (SAFe · LeSS · Nexus) · Agile Coaching & Transformation (20%)

> **핵심 목표**: 단일 애자일 팀을 넘어 **수십~수천 명 규모의 엔터프라이즈 애자일 스케일링(SAFe 6.0 · LeSS · Nexus · Spotify Model)**, **SAFe ART & PI Planning · ROAM · LPM**, **애자일 코칭 역량 프레임워크(Lyssa Adkins · Shu-Ha-Ri · GROW)**, 그리고 **Systems Thinking · Conway's Law(Inverse Conway Maneuver) · Team Topologies · 기업 전환(Kotter/ADKAR/VSM)**을 완벽히 정복합니다.

<figure class="textbook-figure">
  <img src="images/02_scaled_agile_safe_less.svg" alt="Scaled Agile Architecture: SAFe 6.0, LeSS, Nexus and Agile Coaching" />
  <figcaption><strong>[그림 2]</strong> 엔터프라이즈 스케일드 애자일(SAFe 6.0 ART & PI Planning · LeSS · Nexus · Spotify) 및 애자일 코칭·조직 전환 아키텍처</figcaption>
</figure>

---

## 1. 엔터프라이즈 스케일드 애자일 프레임워크 정밀 비교

단일 Scrum 팀(10명 이하)이 성공한 조직이 수백 명의 엔지니어와 다중 제품·포트폴리오를 정렬하려 할 때, **조직 철학과 규모에 따라 서로 다른 스케일링 패턴**을 선택해야 합니다.

| 프레임워크 | 적정 규모 & 구조 철학 | 핵심 역할 및 통합 메커니즘 | 언제 선택하고 언제 피해야 하는가? |
| :--- | :--- | :--- | :--- |
| **SAFe 6.0** (Scaled Agile Framework) | • **50~125명 ART** 단위 (수백~수천 명 엔터프라이즈 적합)<br>• **구조 추가·정렬형** (Essential / Large Solution / Portfolio / Full) | • **ART (Agile Release Train)** · **RTE** · Product Mgmt · System Architect<br>• **PI Planning (2일)** · Program Board · **LPM (Value Stream Funding)** | **적합**: 기존 규제·포트폴리오·다계층 거버넌스가 복잡한 대기업.<br>**주의**: 2~3개 소팀(20명 이하)에 도입 시 관료주의 과잉(**SAFe-fall** 주의). |
| **LeSS** (Large-Scale Scrum) | • **LeSS**: 2~8개 팀 (최대 ~80명)<br>• **LeSS Huge**: 8개 팀 초과 (Requirement Areas)<br>• **탈규모화(Descaling) 철학 ("More with LeSS")** | • **단일 Product Owner + 단일 Product Backlog + 단일 Sprint**<br>• 중간 관리 계층/조율 팀 제거, **Feature Team** 필수<br>• Sprint Planning 1(공통) + Overall Retrospective | **적합**: **단일 제품**을 여러 팀이 함께 만들 때 단순성·고객 근접성 극대화.<br>**주의**: 컴포넌트 팀 사일로나 다수 PO를 고집하는 조직에선 작동 불가. |
| **Nexus** (Scrum.org) | • **3~9개 Scrum Team** (단일 제품) | • **Nexus Integration Team (NIT)**: PO + SM + 팀 대표들로 구성, **교차 팀 통합 장애물 해소·코칭**<br>• **Integrated Increment** 매 스프린트 생성 | **적합**: 순수 Scrum 문법을 유지하면서 3~9팀 간 코드·아키텍처 통합 병목을 정밀 제어.<br>**주의**: NIT가 직접 코딩을 떠맡는 별도 QA팀이 되면 안 됨. |
| **Scrum@Scale** (Jeff Sutherland) | • 모듈식 **Scale-Free Architecture** (Scrum of Scrums + MetaScrum) | • **Executive Action Team (EAT)**: 조직 장애물 제거<br>• **Executive MetaScrum (EMS)**: 전사 백로그·비전 정렬 | **적합**: Scrum Master(How) 계층과 Product Owner(What) 계층을 최소 부하로 분리 확장할 때. |
| **Spotify Model** | • **Squad** (자율 소팀) · **Tribe** (~100명 도메인 묶음)<br>• **Chapter** (Tribe 내 직군 역량) · **Guild** (전사 학습 공동체) | • 수직적 제품 자율성(Squad) + 수평적 기술 표준·성장(Chapter/Guild) **매트릭스 정렬** | **적합**: 자율성과 직무 전문성 균형.<br>**경고**: 완성된 프레임워크가 아니라 **과거 스냅샷**이므로 문맥 없이 **Copy-Paste 금지!** |

> **🎯 실전/시험 함정 (LeSS vs SAFe 근본 철학 차이)**:
> - **SAFe**는 거버넌스, 포트폴리오, 아키텍트, RTE 등 **새로운 역할과 계층적 구조**를 체계적으로 추가해 대규모 기업이 안전하게 정렬하도록 돕습니다.
> - 반면 **LeSS**는 *"조직 복잡성을 줄여야 민첩해진다"*는 **Descaling(탈규모화)** 철학으로 중간 조율 역할과 다수 PO를 없애고 **오직 1명의 PO와 1개의 Product Backlog, 그리고 교차 기능 Feature Team**을 강제합니다!

---

## 2. SAFe 6.0 핵심 메커니즘: ART · PI Planning · I&A · LPM

### 2.1 Agile Release Train (ART) & 트레인 3인방 (Train Leadership)

* **ART (Agile Release Train)**: 단일 비즈니스 솔루션 또는 가치 흐름(Value Stream)을 중심으로 **5~12개 애자일 팀(50~125명)**이 하나의 가상 조직으로 묶여 **동일한 PI(Program Increment, 보통 8~12주) 리듬**으로 함께 계획하고, 통합하고, 배포하는 장기 수명 팀들의 팀(Team of Teams)입니다.
  - *왜 50~125명인가?* 인류학자 Robin Dunbar가 발견한 인간의 안정적 사회적 인지 한계(**Dunbar's Number ≈ 150명**) 이내로 유지해 신뢰와 소통 효율을 극대화하기 위함입니다.
* **ART 핵심 3대 리더십 (Continuous Delivery Pipeline 정렬)**:
  1. **RTE (Release Train Engineer)**: ART 전체의 **Chief Scrum Master**. PI Planning 촉진, ART 차원의 장애물 제거, 리스크·의존성 관리 및 흐름 개선 주도.
  2. **Product Management (PM)**: ART의 **콘텐츠(What/Why) 책임자**. 고객 니즈를 파악하고 ART Backlog(Features)의 **WSJF 우선순위**를 결정하며 각 팀의 Product Owner들과 정렬.
  3. **System Architect / Engineering**: ART의 전체 시스템 비전, **Architectural Runway(아키텍처 활주로)**, NFR(비기능 요건) 및 기술 표준 가이드.
* **System Team**: 각 Feature 팀들이 만든 코드를 매 스프린트/PI마다 종단 통합(End-to-End Integration), 대규모 테스트, CI/CD 파이프라인 및 데모 환경 구성을 지원하는 전문 인에이블링 팀입니다. (단, 개별 팀의 단위/기능 테스트를 대신 떠맡아서는 안 됩니다!)

### 2.2 PI Planning (2일간의 전사 동기화) 완전 해부

SAFe에서 **"PI Planning을 하지 않으면 SAFe를 하는 것이 아니다"**라고 할 만큼 핵심인 **대면/하이브리드 전사 2일(16시간) 동기화 이벤트**입니다.

```
[Day 1: 컨텍스트 공유 → 팀 초안 계획 → 경영진 문제 해결]
  1. Business Context & Product/Solution Vision & Architecture Vision 공유
  2. Team Breakouts #1: 각 팀이 Capacity 산정 후 Feature→Story 분해, 목표 초안 & 의존성 식별
  3. Draft Plan Review: 모든 팀이 초안 계획, 리스크, 의존성 발표
  4. Management Review & Problem-Solving: 경영진/PM/RTE가 밤사이 우선순위·인력·범위 병목 즉시 조정!

[Day 2: 계획 확정 → ROAM 리스크 처리 → Confidence Vote]
  5. Planning Adjustments: 전날 밤 경영진 조정 사항 공지
  6. Team Breakouts #2: 조정 반영 후 최종 PI Objectives (Committed vs Uncommitted) 확정
  7. Final Plan Review & ART Planning Board (Program Board) 의존성 실 연결 완성
  8. Program Risks (ROAM 처리) → Confidence Vote (Fist of Five 평균 3점+ 확인) → 회고
```

* **ART Planning Board (Program Board)**: 각 팀이 어느 Iteration에 어떤 Feature를 완료하는지와 **팀 간 의존성(Dependencies)**을 빨간 실(또는 디지털 링크)로 연결해 전사 병목을 한눈에 시각화하는 정보 방사기입니다.
* **PI 리스크 관리 — ROAM 기법**:
  - **R**esolved (해결됨): 현장에서 논의해 리스크가 완전히 제거됨.
  - **O**wned (소유자 지정): 즉시 해결 못 해 특정 담당자가 책임을 맡고 추적.
  - **A**ccepted (수용됨): 발생 시 수용할 수밖에 없음을 이해관계자가 인지·합의.
  - **M**itigated (완화됨): 발생 확률이나 영향도를 줄이는 구체적 대응 계획 수립 완료.
* **Uncommitted Objectives (미약속 목표)**: 팀의 실제 Capacity 범위 내에서 현실적으로 약속(Committed)한 목표 외에, 불확실성이 큰 탐색적·여유 목표는 **Uncommitted Objectives**로 분리해 예측 신뢰도(**Plan-Do Ratio 80~100%**)를 높입니다(이것들은 팀이 "안 해도 되는 덤"이 아니라 불확실성 버퍼 역할을 수행합니다).

### 2.3 IP (Innovation and Planning) Iteration & Inspect & Adapt (I&A)

* **IP Iteration**: 보통 4개의 실행 스프린트 뒤에 배치되는 **마지막 1개 스프린트(2주)**로, ① 해커톤·신기술 탐색(**Innovation**), ② 기술 교육·인증, ③ **PI Planning 준비**, ④ **Inspect & Adapt (I&A)**를 위한 전용 시간입니다.
  - **절대 금지 함정**: IP Iteration을 직전 스프린트에서 밀린 기능 개발을 마무리하는 연장 버퍼로 쓰면 혁신과 차기 PI 준비가 모두 무너집니다!
* **Inspect & Adapt (I&A — 3파트 구조)**:
  1. **PI System Demo**: 한 PI 동안 모든 팀이 통합해 만든 실제 작동 솔루션 전체를 비즈니스 오너·고객에게 시연하고 PI Objectives 달성 점수(Business Value Planned vs Actual)를 평가.
  2. **Quantitative & Qualitative Measurement**: ART Predictability Measure(예측성 지표: 80~100% 목표), Flow Metrics, 품질 지표 검토.
  3. **Retrospective & Problem-Solving Workshop**: 파레토 차트 + 피쉬본(Fishbone/5 Whys)으로 **전 ART에서 가장 큰 시스템 병목 1개**를 뽑아 근본 원인을 분석하고 즉시 다음 PI 백로그용 **Improvement Stories** 생성.

### 2.4 Lean Portfolio Management (LPM) — 프로젝트 회계에서 가치 흐름 예산으로

* **전통적 프로젝트 예산의 3대 낭비**: ① 매년 연간 프로젝트 예산을 미리 묶어 시장 변화에 대응 불가, ② 일시적 프로젝트 팀을 모았다 해체하느라 팀 성숙도(Tuckman)가 매번 리셋, ③ "남은 예산 다 쓰기"식 불필요한 범위 확장.
* **LPM의 해결책 (`Fund Value Streams, Not Projects`)**:
  - 사람들을 일에 맞춰 이동시키지 말고, **장기 수명 ART/가치 흐름(Value Stream)에 고정 예산**을 배정하고 일(Backlog)을 팀으로 보냅니다.
  - **Lean Budget Guardrails (4대 가드레일)**: ① 투자 수평선(Horizon 1~3) 배분 비율 가이드, ② Capacity Allocation(신규 피처 vs 기술부채 Enabler 비율 고정), ③ 대규모 Epic(Portfolio Epic) 승인 게이트(**Lean Business Case + MVP 가설 검증**), ④ **Participatory Budgeting**으로 이해관계자가 함께 예산 배분.

---

## 3. LeSS · Nexus & 대규모 다중 팀 동기화 패턴

### 3.1 LeSS (Large-Scale Scrum) 핵심 규칙 & Feature Team

Craig Larman과 Bas Vodde가 창안한 LeSS는 **"더 많은 역할과 프로세스를 얹지 말고 불필요한 구조를 없애라(More with LeSS)"**는 원칙을 따릅니다.

* **LeSS 핵심 구조**:
  - **1명의 Product Owner + 1개의 Product Backlog**: 모든 팀(예: 5개 팀)이 하나의 Product Backlog에서 가장 높은 우선순위의 고객 기능들을 직접 가져가 작업합니다.
  - **동일한 Sprint 케이던스**: 모든 팀이 같은 날 시작하고 같은 날 종료해 하나의 **Shippable Product Increment**를 생성합니다.
  - **Sprint Planning 1 (전체 대표 참여) + Sprint Planning 2 (각 팀별 상세화)**: Planning 1에서 어느 팀이 어떤 항목을 가져갈지 및 팀 간 의존성을 조율한 뒤, 각 팀이 흩어져 Planning 2를 진행합니다.
  - **Team Retrospective (각 팀) + Overall Retrospective (PO·SM·각 팀 대표·관리자)**: 팀 차원을 넘어 시스템·조직 전체 장애물을 개선.

### 3.2 Feature Team vs Component Team 정밀 비교 (시험 최빈출!)

| 비교 항목 | Component Team (컴포넌트 팀 — ⚠️ 사일로) | Feature Team (피처 팀 — ✅ 애자일 정석) |
| :--- | :--- | :--- |
| **조직 구성** | 특정 기술 계층/모듈만 전담 (예: iOS팀, 결제API팀, DBA팀) | 고객 기능을 처음부터 끝까지 완성할 **모든 역량 보유(Cross-functional)** |
| **고객 가치 인도 방식** | 단일 기능 출시에도 4개 컴포넌트 팀의 스케줄을 맞춰야 함 (**대기열·핸드오프 폭발**) | **1개 팀이 백로그 최상위 고객 스토리를 UI~DB까지 단독 End-to-End 완성** |
| **백로그 우선순위 변경 시** | 특정 컴포넌트 팀에 병목이 집중되어 우선순위 변경이 극도로 경직됨 | 모든 팀이 동일한 전체 가치 백로그에서 최우선 기능을 바로 당겨 실행 (**최고 민첩성**) |
| **단기 코드 품질 vs 장기 유지보수** | 자기 컴포넌트 내부 코드만 챙기며 전체 아키텍처 책임 회피 가능 | 전체 코드베이스를 건드리므로 **Automated CI/Regression 테스트와 CoP 표준** 필수 |

### 3.3 Nexus (3~9팀 통합) & Scrum of Scrums (SoS)

* **Nexus**: Scrum.org의 Ken Schwaber가 제시한 프레임워크로, 하나의 Product Backlog를 공유하는 **3~9개 Scrum Team**이 매 스프린트 깔끔하게 통합된 **Integrated Increment**를 내놓도록 돕습니다.
  - **Nexus Integration Team (NIT)**: PO, SM, 그리고 각 팀에서 온 대표자들로 구성되며 **통합 문제 해결의 책임**을 집니다(단, 직접 다 통합해 주는 하청 팀이 아니라 팀들이 통합하도록 코칭·도구 지원·의존성 가시화를 책임!).
  - **Cross-Team Refinement**: 스프린트 착수 전 팀 간 의존성이 최소화된 상태로 백로그를 쪼개고 배치하는 것이 Nexus의 성패를 가릅니다.
* **Scrum of Scrums (SoS)**:
  - 각 팀에서 선출된 기술 대표(반드시 Scrum Master일 필요는 없으며 그 시점 의존성 이슈를 가장 잘 아는 Developer가 유동적 참석)가 주 2~3회 15~30분 모여 **팀 간 인터페이스 충돌, 블로커, 통합 일정만 조율**합니다.
  - **주의**: SoS가 관리자에게 진척 숫자를 보고하는 주간 보고 회의로 변질되면 즉시 가치를 잃습니다.

---

## 4. 애자일 코칭 역량, 성숙도 모델 & 시스템 사고

### 4.1 Lyssa Adkins의 Agile Coaching Competency Framework

위대한 애자일 코치는 언제 어떤 모자(Stance)를 써야 하는지 맥락에 따라 정확히 전환합니다.

```
         [Content (해답/지식 보유)]
              ▲
              │   Teaching (지식 전달)       Mentoring (경험 기반 조언)
              │        "Scrum의 원리는..."        "비슷한 상황에서 우리는..."
   ─────────────────────────┼─────────────────────────► [Process (질문/구조 촉진)]
              │   Facilitating (중립적 합의) Professional Coaching (질문/통찰)
              │        "모두가 발언하도록..."     "팀이 진짜 원하는 결과는 무엇인가요?"
              ▼
```

| 코칭 스탠스 | 코치의 역할 | 언제 가장 적합한가? | 주의할 함정 |
| :--- | :--- | :--- | :--- |
| **1. Teaching** | 기본 원리·프레임워크·기법을 체계적으로 강의 | 팀이 Scrum/Kanban 개념을 처음 접할 때 (**Shu 단계**) | 성숙한 팀에 계속 훈계식 강의를 하면 반발 유발 |
| **2. Mentoring** | 자신의 실전 경험과 패턴을 공유하며 조언 | 팀이 특정 실천법(예: Story Mapping) 적용 중 시행착오를 겪을 때 | "내 경험이 유일한 정답"이라며 강요 금지 |
| **3. Facilitating** | 내용에 개입하지 않는 **철저한 중립적 진행자**로 그룹의 합의 도출 | 회고, Sprint Planning, 갈등 해결, PI Planning 등 다수 의견 수렴 시 | 퍼실리테이터가 특정 결론으로 몰아가면 신뢰 붕괴 |
| **4. Professional Coaching** | 해답을 주지 않고 **강력한 질문과 경청**으로 상대방 스스로 답을 찾게 함 | 팀이나 리더가 내재적 해법·책임감·성장 통찰이 필요할 때 (**Ha/Ri 단계**) | 기초 지식이 전무한 팀에 질문만 던지면 좌절감 유발 |

### 4.2 Shu-Ha-Ri 성숙도 모델 & GROW 코칭 모델

* **Shu-Ha-Ri (수파리 — 무술/장인 학습 3단계)**:
  1. **Shu (守 — 지킬 수)**: 기본 규칙과 타임박스, WIP 제한, TDD 주기를 **변형 없이 충실히 따르며** 그 뒤에 숨은 원리를 몸으로 체득하는 단계.
  2. **Ha (破 — 깰 파)**: 왜 그 규칙이 존재하는지 이해한 뒤, 팀 맥락에 맞게 기법을 조합·응용하고 다른 실천법(예: Scrum + Kanban WIP)을 접목하는 단계.
  3. **Ri (離 — 떠날 리)**: 규칙에 얽매이지 않고 애자일 원칙의 본질로부터 **팀 고유의 새로운 방식을 자연스럽게 창조**하는 최고 경지.
  - **시험 함정**: 아직 `Shu` 단계도 거치지 않고 DoD·회고·테스트를 처음부터 전부 생략하며 "우리는 우리만의 방식을 만든다(Ri)"고 주장하는 것은 **Cargo Cult Agile(흉내내기 애자일)**입니다!
* **GROW 1:1 코칭 대화 모델 (John Whitmore)**:
  - **G**oal (이번 대화/분기에 진짜 달성하고 싶은 목표는 무엇인가?)
  - **R**eality (지금 현재 실제로 일어나고 있는 객관적 사실과 장애물은 무엇인가? — *Advice Monster 억제!*)
  - **O**ptions (제약이 없다면 선택할 수 있는 가능한 대안들은 무엇이 있는가?)
  - **W**ill / Way Forward (그중 무엇을, 언제까지, 어떤 첫 걸음으로 실행할 것인가? 1~10점 실행 의지 확인)

### 4.3 Systems Thinking (시스템 사고) & 지역 최적화 (Local Optimization) 경계

* **Systems Thinking (Peter Senge / W. Edwards Deming)**: 조직 성과 문제의 94%는 개인의 태만이 아니라 **시스템 구조**에서 비롯됩니다. 전체 시스템은 부분 최적의 단순 합이 아닙니다!
  - **지역 최적화의 비극 예시**:
    - 경영진이 개발팀의 코딩량(Story Points/시간당 커밋)만 KPI로 독려 → 개발자가 테스트와 리뷰를 대충 넘기고 대량의 코드를 QA로 넘김 → QA 대기열 폭증 및 프로덕션 장애 급증 → 긴급 핫픽스 때문에 개발자 시간 50% 증발 → **결과적으로 전사 고객 가치 인도 속도는 오히려 절반으로 추락!**
  - **Causal Loop Diagram (인과 루프 다이어그램)**: 강화 루프(Reinforcing Loop: 기술 부채 증가 → 버그 증가 → 압박 증가 → 테스트 더 생략 → 부채 더 증가)를 끊어내는 **시스템 레버리지 포인트(Leverage Point)**를 찾아야 합니다.

---

## 5. Conway's Law · Team Topologies & 엔터프라이즈 조직 전환

### 5.1 Conway's Law & Inverse Conway Maneuver (역 콘웨이 기동)

* **Melvin Conway's Law (1968)**: *"시스템을 설계하는 조직은 필연적으로 그 조직의 의사소통 구조를 복제한 설계(아키텍처)를 만들어낸다."*
  - 프론트엔드팀, 백엔드팀, DBA팀이 분리되어 서로 티켓으로만 소통하면, 아키텍처 역시 UI-API-DB 간 단단히 얽힌 계층형 모놀리스나 분산 모놀리스가 되어 독립 배포가 불가능해집니다.
* **Inverse Conway Maneuver (역 콘웨이 기동)**: 원하는 목표 아키텍처(느슨하게 결합된 도메인 서비스, 빠른 독립 배포)를 얻고 싶다면 **조직 구조와 팀 경계를 먼저 그 비즈니스 도메인 가치 흐름에 맞게 재편**해야 합니다.

### 5.2 Team Topologies (Matthew Skelton & Manuel Pais) — 4대 팀 & 3대 상호작용

현대 클라우드·애자일 조직 설계의 바이블인 Team Topologies는 팀의 **인지 부하(Cognitive Load)**를 관리 가능한 수준으로 유지하기 위해 조직을 4가지 명확한 팀 유형으로 설계합니다.

| 팀 유형 | 핵심 미션 및 특징 |
| :--- | :--- |
| **1. Stream-Aligned Team (가치 흐름 정렬 팀)** | **단일 비즈니스 도메인/고객 여정**(예: 결제, 검색, 온보딩)을 End-to-End로 소유해 타 팀 의존성 없이 빠르고 독립적으로 가치 인도 (**조직의 70~80% 주력 팀**). |
| **2. Platform Team (플랫폼 팀)** | 내부 개발자 포털, CI/CD, 쿠버네티스, 관측성 등 **자율 서비스형(Self-service) 내부 플랫폼("Thinnest Viable Platform")**을 제공해 Stream-Aligned Team의 인지 부하 경감. |
| **3. Enabling Team (활성화 팀)** | 보안, ML 엔지니어링, TDD/테스트 자동화 등 전문 역량이 부족한 Stream-Aligned Team에 일정 기간 붙어 **역량을 전수·자립시킨 뒤 철수**(영구 의존 금지!). |
| **4. Complicated-Subsystem Team (복잡 하위시스템 팀)** | 금융 정산 엔진, 영상 코덱, AI 추론 커널 등 극도로 희소한 수학·전문 지식이 필요한 핵심 서브시스템만 캡슐화해 제공 (**최소화 권장**). |

* **3대 상호작용 모드**: **Collaboration** (불확실성 탐색 중 공동 작업) · **X-as-a-Service** (명확한 API/셀프서비스 플랫폼 소비 — 인지 부하 최소) · **Facilitating** (Enabling Team의 일시적 코칭 지원).

### 5.3 엔터프라이즈 전환 모델: Value Stream Mapping · Kotter · ADKAR & CoP

* **Value Stream Mapping (VSM)**: 아이디어 승인부터 프로덕션 고객 손에 들어가기까지의 모든 단계를 종이에 그려 **작업 시간(Process Time) vs 대기 시간(Wait Time)**과 **%C&A (완전·정확도)**를 측정합니다. 대개 거대한 병목이 코딩이 아니라 **"월 1회 CAB(변경 자문 위원회) 결재 대기 3주"**나 **"수동 QA 환경 대기 2주"**에 있음을 숫자로 증명해 경영진의 전환 결단을 끌어냅니다.
* **Kotter의 변화 관리 8단계 (조직 거시 전환)**: ① 긴박감 조성 → ② 강력한 변화 주도 연대(Guiding Coalition) 구축 → ③ 변화 비전·전략 수립 → ④ 비전 소통 → ⑤ 장애물 제거와 임파워먼트 → ⑥ **단기 승리(Short-term Wins) 창출·가시화** → ⑦ 변화 가속화 → ⑧ 새로운 문화 정착.
* **Prosci ADKAR 모델 (개인 미시 전환)**: **A**wareness(변화 필요성 인식) → **D**esire(참여 열망) → **K**nowledge(방법 지식) → **A**bility(실제 실행 능력) → **R**einforcement(유지 강화). *아무리 툴(Knowledge)을 교육해도 "왜 변해야 하는지(Awareness/Desire)" 공감하지 못하면 개인은 과거 습관으로 회귀합니다!*
* **Communities of Practice (CoP, 실천 공동체)**: Feature Team/Stream-Aligned Team으로 흩어진 같은 직무(예: 프론트엔드, QA, Scrum Master, 데이터) 구성원들이 자발적으로 모여 아키텍처 표준, 재사용 라이브러리, 최신 기법을 나누는 수평적 연대체입니다. **단, CoP는 권위적 승인/통제 위원회가 아니라 자발적 학습·표준 정렬의 장**이어야 합니다.

---

## 6. Domain 4 실전 시나리오 오답 함정 총정리 6선

| 시험/현장 시나리오 | 절대 피해야 할 함정 오답 | PMI-ACP / SAFe / LeSS 정답 사고방식 |
| :--- | :--- | :--- |
| **1. 6개 팀이 단일 제품을 만드는데 팀마다 PO와 백로그가 달라 충돌과 대기가 심하다** | 팀별 조율 회의를 매일 2시간씩 추가 | **단일 Product Owner + 단일 Product Backlog + Feature Team (`LeSS` / `Nexus`) 구조로 재편** |
| **2. SAFe PI Planning 직후 팀들이 각자 개발하다 보니 PI 막판에 의존성 때문에 대규모 지연이 발생** | 의존성 지연 팀에 야근 지시 / 중간 보고서 강화 | **PI Planning 중 `ART Planning Board` 실 연결 + `ROAM` 리스크 소유 + `SoS`/정례 동기화 강화** |
| **3. 개발 속도 KPI를 독려했더니 코딩은 빨라졌는데 QA 적체와 프로덕션 장애가 3배 폭증** | QA 인력만 비난 / 개발자 코딩량 KPI 더 강화 | **`Systems Thinking`으로 지역 최적화 중단 → 품질(TDD/자동화)·전사 흐름(Lead Time) 지표로 전환** |
| **4. 3개 기능 부서(UI·API·DB)가 분리되어 사소한 기능 변경도 3개월씩 걸린다** | 각 부서 간 API 스펙 문서 결재 프로세스 강화 | **`Inverse Conway Maneuver` 적용 → 도메인 중심 `Stream-Aligned / Feature Team`으로 재편** |
| **5. 기초 Scrum 규율도 안 지키는 신생 팀이 첫 주부터 "우리는 우리식 애자일로 회고를 없애겠다"고 한다** | 팀 자율이므로 무조건 수용하고 방관 | **`Shu-Ha-Ri` 모델 설명 → `Shu` 단계에서 기본 규율과 경험주의 원리를 먼저 체득하도록 Teaching** |
| **6. 경영진이 PI의 마지막 IP Iteration에 밀린 기능 개발을 100% 채워 넣으라고 지시한다** | 일정 준수를 위해 IP Iteration에 기능 개발 배정 | **IP Iteration은 혁신·PI Planning 준비·I&A 전용 버퍼임을 설득하고 범위(Scope) 조정 협상** |


---

## 7. Evidence-Based Management (EBM) · Agile PMO & OKR 정렬

엔터프라이즈 애자일 전환 과정에서 가장 흔히 부딪히는 벽은 *"경영진과 PMO가 여전히 산출물(Output: 정시 완료율, 공수 투입률)로 팀을 평가하면서 애자일 팀에게는 혁신적 고객 가치(Outcome)를 요구하는 모순"*입니다.

### 7.1 Scrum.org Evidence-Based Management (EBM) 4대 핵심 가치 영역 (KVAs)

**EBM**은 조직이 가설 기반 실험과 실증 증거를 통해 비즈니스 민첩성과 고객 가치를 지속적으로 측정·개선하는 프레임워크로, **4가지 Key Value Areas(KVAs)**를 균형 있게 추적합니다.

| KVA (핵심 가치 영역) | 핵심 질문 | 대표 측정 지표 예시 | 함정 (편중 시 위험) |
| :--- | :--- | :--- | :--- |
| **1. Current Value (CV, 현재 가치)** | 지금 이 순간 고객과 조직에 얼마나 많은 가치를 제공하고 있는가? | 매출/고객당 이익, 고객 만족도(NPS), 제품 사용률, 직원 만족도 | CV만 추구하면 미래 성장 동력과 기술 개선이 멈춤 |
| **2. Unrealized Value (UV, 미실현 가치)** | 잠재 시장에서 우리가 추가로 얻을 수 있는 기회 격차(Satisfaction Gap)는 얼마인가? | 목표 시장 점유율 격차, 고객이 원하지만 미제공 중인 핵심 요구 Gap | UV가 너무 크면 신제품 피벗 필요; 너무 작으면 이미 포화된 레드오션 |
| **3. Time-to-Market (T2M, 시장 출시 시간)** | 새로운 아이디어나 실험을 고객에게 내놓아 피드백을 받기까지 얼마나 걸리는가? | **Release Frequency, Lead Time, Cycle Time, Build/Test 시간** | T2M이 느리면 좋은 아이디어(UV)도 시장에 내놓기 전에 진부화됨 |
| **4. Ability to Innovate (A2I, 혁신 능력)** | 제품에 새로운 가치를 추가하는 역량을 방해하는 장애물(기술 부채 등)이 얼마나 적은가? | **Innovation Rate (신규가치 vs 유지보수 비율)**, 기술 부채, 결함 추세, 컨텍스트 스위칭 비율 | A2I가 낮으면(예: 유지보수 80% + 신규 20%) 팀이 아무리 열심히 해도 혁신이 불가능함 |

* **EBM 목표 계층**:
  - **Strategic Goal (전략 목표)**: 수년 후 조직이 도달할 큰 방향 (예: 북극성 지표)
  - **Intermediate Goal (중간 목표)**: 3~6개월 단위 측정 가능한 이정표
  - **Immediate Tactical Goal (즉각 전술 목표)**: 1~4주 내 실행할 작은 실험(Hypothesis: *Experiment Loop — Form Hypothesis → Run Experiment → Inspect Results → Adapt Goals*)

### 7.2 Agile PMO (Value Management Office, VMO)의 역할 전환

| 전통적 통제형 PMO | 현대적 Agile PMO / VMO (가치 관리 오피스) |
| :--- | :--- |
| • 고정된 WBS·Gantt 일정 및 예산 이탈 감시·징계<br>• 모든 팀에 단일 획일적 방법론 강제<br>• 문서 게이트(Stage-Gate) 결재 승인권 행사 | • **Value Stream 예산(LPM)** 및 포트폴리오 우선순위(WSJF) 정렬 지원<br>• 팀 자율성을 존중하는 **가벼운 가드레일과 코칭(Enabling)** 제공<br>• Flow Metrics · EBM · OKR 기반 **비즈니스 성과(Outcome) 가시화** |

### 7.3 OKR (Objectives & Key Results)과 애자일의 결합 원칙

* **Objective (목표)**: 영감을 주는 정성적 방향 ("어디로 가고 싶은가?" — 예: *신규 고객 온보딩 경험을 업계 최고 수준으로 단순화한다*).
* **Key Results (핵심 결과)**: 목표 달성 여부를 객관적으로 측정하는 정량 지표 3~4개 ("도달했음을 어떻게 아는가?" — 예: *가입 완료율 45% → 75%, 첫 가치 도달 시간 10분 → 2분*).
* **핵심 주의사항 (시험 함정!)**:
  - KR은 **"기능 X를 출시한다(Output)"가 아니라 "고객 이탈률을 15% 줄인다(Outcome)"**여야 합니다!
  - OKR은 개인 인사 평가·연봉 고과와 직접 연동(Weaponizing)하면 팀이 안전한 낮은 목표만 세우는 Sandbagging이 발생하므로 **평가와 분리**하고 도전적 학습 목표로 운영해야 합니다.

---

## 8. 엔터프라이즈 애자일 전환 플레이북 & 프레임워크 선택 가이드

### 8.1 대규모 조직 전환 시 흔히 빠지는 5대 실패 함정과 해법

1. **도구·명칭 먼저 바꾸기 (Cargo Cult Transformation)**: 조직 문화, 의사결정 권한, 예산 체계는 그대로 둔 채 Jira 보드와 "Scrum Master / Squad" 직함만 바꿈 → *해법: 리더십 마인드셋 정렬 + Value Stream Mapping으로 실제 병목부터 타개.*
2. **전사 빅뱅 일괄 도입 (Big Bang Rollout)**: 준비 안 된 50개 팀에 하루아침에 새 프레임워크를 강제해 대규모 혼란과 반발 초래 → *해법: 고충이 크고 의지가 있는 1~2개 가치 흐름(Lighthouse Team)에서 파일럿 성공(Quick Win)을 입증한 뒤 자발적 Pull 확산.*
3. **중간 관리자 방치 (The Frozen Middle)**: 팀원과 최고 경영진은 애자일을 외치는데, 역할이 모호해진 중간 관리자들이 권한 상실 두려움으로 전환을 사보타주함 → *해법: 중간 관리자를 '작업 배분자'가 아닌 **시스템 개선자, 역량 코치, 경력 멘토, 조직 장애물 해결사(People/System Leader)**로 재교육.*
4. **개인 중심 HR 평가 유지**: 교차 기능 팀워크와 Swarming을 요구하면서 연말에는 개인별 코드 라인 수와 단독 기여도만 평가 → *해법: 팀 성과(Outcome), 동료 피드백, 지식 공유·멘토링을 포함하는 팀/가치 중심 평가로 개편.*
5. **테스트·아키텍처 투자 없는 스크럼 강행**: QA 자동화와 CI/CD 없이 2주 스프린트만 돌려 기술 부채 폭발 → *해법: 전환 1일 차부터 XP 실천법(TDD, CI, Automated Testing)과 플랫폼 팀(Self-Service Infra) 병행 구축.*

### 8.2 상황별 애자일 스케일링 프레임워크 선택 의사결정 표

| 조직 상황 / 맥락 | 추천 프레임워크 | 결정적 선택 이유 |
| :--- | :--- | :--- |
| **1개 제품, 1개 소팀 (5~9명), 불확실성 높음** | **Scrum** (+ XP 실천법) | 최소한의 역할·이벤트로 빠른 경험적 학습 루프 가동 |
| **운영·장애 대응·비정형 요청 연속 유입 팀** | **Kanban** (또는 **Scrumban**) | 인위적 스프린트 구획 없이 WIP 제한과 Pull 흐름·SLE로 예측성 극대화 |
| **1개 제품, 3~9개 Scrum 팀 간 통합 충돌 심각** | **Nexus** | Scrum 문법을 유지하면서 Nexus Integration Team(NIT)으로 통합 집중 |
| **1개 제품, 2~8개 팀+, 중간 계층을 없애고 단순화 원함** | **LeSS** / **LeSS Huge** | 단일 PO + 단일 Product Backlog + Feature Team 기반 극단적 단순성 |
| **50~125명+ 다수 팀, 포트폴리오/규제 거버넌스 정렬 필수** | **SAFe 6.0 (ART + LPM)** | PI Planning 동기화, Program Board, ROAM, Lean Budget Guardrails 완비 |
| **도메인 경계로 팀 재설계 & 플랫폼/인지 부하 최적화** | **Team Topologies + Inverse Conway** | Stream-Aligned / Platform / Enabling / Complicated-Subsystem 정렬 |


### 8.3 PMI-ACP · SAFe · LeSS 실전 의사결정 최종 체크리스트

엔터프라이즈 스케일링과 코칭 관련 시나리오 문제를 풀 때 아래 5가지 기준을 최종 점검하세요:

1. **규모 적합성 검증**: 팀이 1~2개(20명 이하)인데 SAFe Full 구성을 도입하려 하면 **오버엔지니어링(과잉 프로세스)** 오답입니다. 반대로 100명+ 대기업이 포트폴리오·규제 정렬 없이 각자 팀별 Scrum만 돌리면 의존성 폭발이 일어납니다.
2. **단일 제품 다수 팀의 핵심 원칙 (LeSS / Nexus)**: 제품이 1개라면 **Product Backlog도 1개, 최종 의사결정 Product Owner도 1명**이어야 합니다. 팀마다 별도 PO와 별도 백로그를 두는 것은 지역 최적화의 지름길입니다.
3. **코치의 중립성과 단계별 스탠스**: 팀이 문제를 안고 왔을 때 곧바로 답을 지시(Advice Monster)하지 말고 **GROW 질문(Coaching)** 또는 **그룹 합의 촉진(Facilitating)**을 우선 검토하되, 기초 지식 자체가 전혀 없는 `Shu` 단계에는 명확한 **Teaching**을 제공합니다.
4. **조직 구조가 아키텍처를 결정한다**: 기술적 의존성과 배포 지연을 기술 문서나 회의로만 풀려 하지 말고 **Inverse Conway Maneuver / Feature Team / Stream-Aligned Team** 재편을 검토합니다.
5. **측정은 학습과 가치(EBM)를 위해**: 산출량(Output)·가동률(Utilization)이 아니라 **CV · UV · T2M · A2I(EBM)** 및 **Flow Efficiency**를 중심으로 의사결정합니다.

- **대규모 전환 시 코칭 윤리 및 거버넌스 주의점**: 애자일 코치는 경영진의 일방적 인력 감축 수단이나 개인 감시 도구를 대변하지 않으며, 조직 내 투명성과 신뢰(Psychological Safety)를 해치지 않는 범위에서 Value Stream 병목과 EBM 지표를 가시화해야 합니다. 특히 SAFe·LeSS·Nexus 어느 모델을 택하든 **주기적 검사·적응(I&A / Overall Retrospective)**이 실제 실행 액션으로 이어질 때만 지속 가능한 비즈니스 민첩성이 달성됩니다.
