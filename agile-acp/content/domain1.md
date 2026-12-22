# Domain 1: Agile Mindset · Scrum Guide · Empirical Process Control (25%)

> **핵심 목표**: PMI-ACP 신 ECO의 53%를 차지하는 **Mindset(28%) + Leadership(25%)** 및 PSM I/II 핵심 영역을 완벽히 정복합니다. 예측형(Defined Process)과 경험적 제어(Empirical Process Control)의 철학적·실무적 차이, Cynefin 복잡계 프레임워크, Scrum Guide 2020/2025의 3-5-3 구조 및 3대 Commitment, 서번트 리더십과 심리적 안전감, 그리고 Liberating Structures 기반 고급 퍼실리테이션 기법을 심층 학습합니다.

---

## 1. 애자일 철학, 경험적 제어(Empiricism) & 복잡계(Cynefin)

### 1.1 예측형 프로세스 제어 vs 경험적 프로세스 제어 (Empirical Process Control)

소프트웨어 및 디지털 제품 개발은 동일한 부품을 반복 생산하는 제조 공장과 본질적으로 다릅니다. 요구사항은 개발을 진행하면서 비로소 고객과 시장 반응을 통해 발견되며, 기술 환경 역시 매주 변화합니다.

| 비교 기준 | 정의된(예측형) 프로세스 제어 (Defined Process) | 경험적 프로세스 제어 (Empirical Process Control) |
| :--- | :--- | :--- |
| **핵심 전제** | 입력과 절차를 완벽히 고정하면 출력이 100% 예측 가능함 | **지식은 경험에서 나오며, 의사결정은 관찰된 사실에 기반해야 함** |
| **적합 영역** | 반복 제조, 표준 건설, 규격이 고정된 단순 작업 | 신제품 R&D, 디지털 SW, AI/SaaS, 시장 불확실성이 큰 영역 |
| **변경에 대한 태도** | 계획 대비 편차를 '실패·이탈'로 간주하고 CCB로 억제 | 변경을 **경쟁 우위 확보와 학습의 기회**로 수용 |
| **핵심 제어 메커니즘** | 상세 WBS, 초기 베이스라인 고정, 단계별 게이트(Stage-Gate) | **투명성(Transparency) → 검사(Inspection) → 적응(Adaptation)** |
| **성공 측정 기준** | 계획(일정·예산·범위) 준수율 (Conformance to Plan) | **고객 및 비즈니스 가치 실현 (Value & Outcomes)** |

### 1.2 경험주의 3기둥 (Three Pillars of Empiricism) 정밀 해부

Scrum과 모든 현대 애자일 프레임워크는 다음 **세 기둥이 톱니바퀴처럼 맞물릴 때만** 작동합니다. 하나라도 빠지면 애자일은 껍데기만 남은 '좀비 스크럼(Zombie Scrum)'이 됩니다.

1. **투명성 (Transparency)**:
   - 작업 수행자(Developers)와 결과를 수용하는 이해관계자(Stakeholders) 모두가 **동일한 기준과 사실**을 왜곡 없이 볼 수 있어야 합니다.
   - **핵심 조건**: 공통의 언어와 **공유된 완료의 정의(Definition of Done, DoD)**가 없으면 "90% 완료됐다"는 보고가 실제로는 통합 테스트도 안 된 상태일 수 있어 투명성이 붕괴됩니다.
   - **구현 도구**: Product Backlog, Sprint Backlog, Information Radiator(칸반 보드, Burn-up 차트, 빌드 상태 대시보드).
2. **검사 (Inspection)**:
   - 산출물과 목표 대비 진척도를 **자주** 점검하여 바람직하지 않은 편차나 문제를 조기에 발견하는 활동입니다.
   - 단, 검사가 너무 빈번해 실행 자체를 방해해서는 안 되며, 업무를 수행하는 전문가와 이해관계자가 직접 참여해야 합니다.
   - **Scrum의 5대 공식 검사 이벤트**: Sprint Planning, Daily Scrum, Sprint Review, Sprint Retrospective (그리고 이를 담는 컨테이너인 Sprint 자체).
3. **적응 (Adaptation)**:
   - 검사 결과 프로세스의 어떤 측면이 허용 한계를 벗어났거나 결과물이 수용 불가하다고 판단되면, **추가 편차를 최소화하기 위해 가능한 한 빨리(As soon as possible) 프로세스나 산출물을 조정**해야 합니다.
   - **적응이 실패하는 전형적 원인**: 팀원들이 임파워먼트(Empowerment)되어 있지 않거나 스스로 관리(Self-Managing)할 권한이 없을 때, 검사는 했으나 "윗선 승인을 기다리느라" 적응이 일어나지 않습니다.

> **🎯 실전/시험 함정**: "투명성 없는 검사는 오해와 낭비를 낳고, 적응 없는 검사는 무의미한 회의만 양산한다." 시험에서 "팀이 Daily Scrum과 Sprint Review를 매주 빠짐없이 진행하지만 품질 결함과 일정 지연이 계속 반복된다"면 **투명성(DoD 미흡/상태 은폐) 또는 적응(액션 미실행/권한 부재)**의 결여를 의심해야 합니다.

### 1.3 Scrum 5대 핵심 가치 (Scrum Values)

경험주의 3기둥에 생명을 불어넣는 행동 윤리가 바로 **Scrum 5대 가치**입니다.

| 가치 | 실무 행동 기준 | 가치가 훼손될 때 나타나는 안티패턴 |
| :--- | :--- | :--- |
| **Commitment (헌신)** | 목표(Product/Sprint Goal) 달성과 상호 지원에 최선을 다함 | "내 티켓만 끝났으니 타인 장애는 모른다" 또는 무리한 범위 맹종 |
| **Focus (집중)** | 현재 Sprint 목표와 최우선 가치에 에너지를 집중함 | 다중 프로젝트 겸직, 잦은 컨텍스트 스위칭, WIP 과다 |
| **Openness (개방성)** | 작업 현황·실패·장애물·어려움을 숨김없이 솔직히 공유함 | 진척 지연을 감추고 '정상(Green)'으로 허위 보고(수박 지표) |
| **Respect (존중)** | 각 팀원이 독립적이고 유능한 전문가임을 인정하고 다양성 존중 | 주니어 의견 묵살, 타 직군 비하, 마이크로매니징 |
| **Courage (용기)** | 옳은 일을 하고 어려운 문제(품질 타협 거부, 불합리한 일정 거절)를 직면 | "불가능하지만 일단 해보겠습니다"라며 기술 부채 양산 |

### 1.4 Agile Manifesto 4대 가치 & 12원칙

2001년 17인의 소프트웨어 거장이 발표한 애자일 선언문은 **"오른쪽 항목에도 가치가 있지만, 우리는 왼쪽 항목을 더 가치 있게 여긴다"**는 우선순위 선언입니다.

1. **개인과 상호작용 (Individuals and interactions)** over 프로세스와 도구 (Processes and tools)
2. **작동하는 소프트웨어 (Working software)** over 포괄적인 문서 (Comprehensive documentation)
3. **고객과의 협력 (Customer collaboration)** over 계약 협상 (Contract negotiation)
4. **변화에 대한 대응 (Responding to change)** over 계획을 따르기 (Following a plan)

> **🎯 실전/시험 함정**: "애자일 팀이므로 아키텍처 문서나 API 명세서는 전혀 작성하지 않는다"는 보기는 **100% 오답**입니다! 애자일은 *'충분히 좋은(Barely Sufficient)'* 가치 있는 문서를 작성하되, 아무도 읽지 않는 형식적 문서 작성보다 실제 작동하는 제품과 대면 대화를 우선할 뿐입니다.

### 1.5 Cynefin 프레임워크 — 문제 영역별 최적 의사결정

Dave Snowden의 **Cynefin(커네빈) 프레임워크**는 현재 팀이 마주한 문제의 복잡도(인과관계의 예측 가능성)에 따라 예측형·애자일·위기대응 중 어떤 접근법을 취해야 하는지 판단하는 핵심 나침반입니다.

```
+-----------------------------------+-----------------------------------+
|      COMPLEX (복잡 영역)          |     COMPLICATED (난해 영역)       |
|  - 인과관계가 사후에만 파악됨     |  - 인과관계 분석 가능(전문가 필요)|
|  - 전략: Probe → Sense → Respond  |  - 전략: Sense → Analyze → Respond|
|  - 방법: Scrum, XP, Lean Startup  |  - 방법: 전문가 분석, 예측/반복형 |
+-----------------------------------+-----------------------------------+
|      CHAOTIC (혼돈 영역)          |       CLEAR (단순/명확 영역)      |
|  - 인과관계 파악 불가(긴급 위기)  |  - 인과관계 자명함(Best Practice) |
|  - 전략: Act → Sense → Respond    |  - 전략: Sense → Categorize → Resp|
|  - 방법: 지시적 위기 대응, 핫픽스 |  - 방법: 표준 SOP, 체크리스트     |
+-----------------------------------+-----------------------------------+
                  [ 중앙: CONFUSED / DISORDER (혼란) ]
           → 현재 어느 영역인지 몰라 익숙한 방식만 고집하는 상태
```

* **시험 핵심 적용**: 신기술 AI 서비스 기획, 시장 반응이 불확실한 신규 기능은 **Complex** 영역이므로 거대한 사전 설계 대신 **작은 실험(Probe — MVP/Spike/Sprint) → 피드백 관찰(Sense) → 방향 적응(Respond)** 사이클을 돌려야 합니다. 반대로 프로덕션 결제 장애가 터진 긴급 상황은 **Chaotic** 영역이므로 먼저 출혈을 멈추는 즉각 조치(**Act**) 후 원인을 분석(Sense)해야 합니다.

---

## 2. Scrum Guide 2020/2025 완전 해부 (3 Accountabilities · 5 Events · 3 Artifacts)

2020년 개정(및 2025년 현행 표준) Scrum Guide는 불필요한 규정적 문구를 걷어내고 **책임(Accountabilities)**과 **약속(Commitments)** 개념을 도입해 명료성을 극대화했습니다.

### 2.1 Scrum Team 구성 & 3대 책임 (Accountabilities)

Scrum Team은 일반적으로 **10명 이하(10 or fewer people)**의 소규모 교차 기능(Cross-functional) 팀으로 구성되며, 팀 내부에 서브팀이나 계층(Hierarchy)이 존재하지 않습니다. (2020년부터 "Development Team"이라는 별도 서브팀 호칭을 폐기하고 **"Developers"**로 통합하여 PO·SM과 한 팀임을 강조했습니다.)

| 책임 (Accountability) | 핵심 소유 영역 | 구체적 역할과 권한 | 절대 금지 안티패턴 (시험 오답) |
| :--- | :--- | :--- | :--- |
| **Product Owner (PO)** | **제품 가치(Value) & Product Backlog** | • Product Goal 수립 및 명시적 소통<br>• Product Backlog 항목 생성·명확화·순서 결정(Ordering)<br>• 백로그가 투명하고 가시적이며 이해되도록 보장 | • 위원회(Committee)로 다수가 각자 순위 변경<br>• Developers에게 일일 기술 작업 할당<br>• PO 승인 없이 타인이 백로그 순서 강제 변경 |
| **Scrum Master (SM)** | **Scrum 효과성 & 조직 변화 촉진** | • 팀의 Self-Managing·교차기능 코칭<br>• **Developers가 해결 못 하는 장애물(Impediment) 제거**<br>• Scrum 이벤트 생산성·타임박스 유지 지원<br>• 조직 전체의 경험주의 및 Scrum 이해 확산 | • 팀원 작업 할당·일정 강요 (PM처럼 행동)<br>• 회의록 작성·Jira 티켓 대리 입력(팀 서기화)<br>• 일일 스탠드업에서 보고받는 역할 |
| **Developers** | **Sprint Backlog & 제품 품질(DoD)** | • Sprint 계획(Sprint Backlog) 수립 및 소유<br>• **Definition of Done(DoD) 준수를 통한 품질 내재화**<br>• Sprint Goal을 향해 매일 계획 적응<br>• 전문가로서 상호 책임(Accountable to each other) | • 외부 압박에 굴복해 DoD(테스트 등) 생략<br>• PO나 관리자가 산정한 추정치를 무조건 수용<br>• 타인 영역(QA/백엔드) 방관 |

> **🎯 실전/시험 함정**:
> 1. "Scrum Team이 15명으로 커져서 소통이 어렵다"면? → **유사한 Product Goal과 Product Backlog를 공유하는 여러 개의 소규모 응집된 Scrum Team으로 분할**해야 합니다.
> 2. "Developers가 스프린트 중간에 외부 마케팅 팀장의 직접 요청으로 긴급 배너 작업을 시작했다"면? → **Scrum Master는 마케팅 팀장에게 Product Owner를 통해 요청하도록 안내(Protect the team)**하고, PO가 가치 우선순위에 따라 백로그를 조정하도록 해야 합니다.

### 2.2 3대 산출물(Artifacts)과 3대 약속(Commitments)의 1:1 매핑

Scrum Guide 2020의 가장 중요한 구조적 개선은 각 산출물에 **투명성과 집중을 강화하는 Commitment**를 1:1로 연결한 것입니다.

| 산출물 (Artifact) | 연결된 약속 (Commitment) | 핵심 정의 및 실전 운영 규칙 |
| :--- | :--- | :--- |
| **1. Product Backlog** | **Product Goal** | • 제품이 미래에 도달해야 할 장기 목표 상태 (한 번에 **단 하나의 Product Goal**에만 집중; 하나를 달성하거나 폐기한 후 다음 목표로 이동)<br>• Product Backlog는 제품에 필요한 모든 것의 **단일 원천(Single Source of Truth)** |
| **2. Sprint Backlog** | **Sprint Goal** | • 이번 스프린트를 왜 수행하는가(Why)에 대한 **단일 목표** + 선택된 PBI(What) + 인도 계획(How)<br>• **Developers에 의해, Developers를 위해** 실시간 업데이트되는 고도로 가시적인 계획<br>• Sprint Goal이 유지되는 한 작업 범위는 PO와 협상하여 유연하게 재조정 가능 |
| **3. Increment** | **Definition of Done (DoD)** | • Product Goal을 향한 구체적 디딤돌. 이전 모든 Increment와 합쳐져 완벽히 검증·동작해야 함<br>• **DoD를 충족한 순간** Increment가 탄생하며, Sprint Review를 기다리지 않고도 스프린트 도중 여러 번 배포(Release) 가능<br>• 조직 표준 DoD가 없다면 Scrum Team이 직접 DoD를 정의해야 함 |

### 2.3 Scrum 5대 이벤트 (Events) 타임박스 & 운영 정석

모든 이벤트는 불필요한 별도 회의를 줄이고 **규칙적인 리듬(Cadence)**을 만들어 검사·적응을 보장하기 위한 **최대 타임박스(Time-box)**를 가집니다. (4주 스프린트 기준이며, 짧은 스프린트에서는 보통 비례해 단축됩니다.)

| 이벤트 | 타임박스 (1개월 기준) | 핵심 참석자 | 검사 및 적응 대상 | 절대 주의할 시험 함정 |
| :--- | :--- | :--- | :--- | :--- |
| **Sprint** | **1개월 이하 고정** (보통 1~2주) | 전체 Scrum Team | 목표·위험·가치를 통제하는 컨테이너 | • 스프린트 기간을 유동적으로 늘리거나 단축하면 안 됨 (고정 케이던스)<br>• **Sprint 오직 PO만이 취소 가능**(Sprint Goal이 무의미해졌을 때) |
| **Sprint Planning** | 최대 **8시간** (2주 기준 4시간) | 전체 Scrum Team (필요시 외부 자문 초대) | **Topic 1 (Why)**: Sprint Goal<br>**Topic 2 (What)**: PBI 선택<br>**Topic 3 (How)**: 실행 계획 분해 | • Developers의 과거 성과·가용 용량(Capacity)을 무시하고 PO/경영진이 작업을 밀어 넣기(Push) 금지<br>• Sprint Planning 완료 전까지 모든 PBI의 하위 태스크를 100% 쪼갤 필요는 없음(첫 며칠 치만 상세화해도 무방) |
| **Daily Scrum** | **매일 15분** (고정 시간·장소) | **Developers** (PO/SM은 작업 시에만 참여) | Sprint Goal 대비 진척도 검사 및 향후 24시간 계획 적응 | • **상태 보고 회의(Status Report)가 아님!**<br>• 고전적 "어제/오늘/장애물" 3질문에 얽매일 필요 없이 Sprint Goal 달성 계획에 집중<br>• 상세 기술 토론은 Daily Scrum 종료 후 별도 세션(16분째 미팅)으로 분리 |
| **Sprint Review** | 최대 **4시간** (2주 기준 2시간) | Scrum Team + **핵심 이해관계자** | DoD를 통과한 **작동하는 Increment** & 시장/비즈니스 환경 변화 | • 파워포인트 슬라이드 발표가 아닌 **실제 제품 상호작용 + 협업 작업 세션**<br>• DoD 미달 항목은 시연 대상이 아니며 Product Backlog로 되돌림 |
| **Sprint Retrospective** | 최대 **3시간** (2주 기준 1.5시간) | **Scrum Team 내부만** (외부 이해관계자 제외) | 사람·상호작용·프로세스·도구·**Definition of Done** | • 외부 경영진이 참석하면 심리적 안전감이 파괴됨<br>• 도출된 최우선 개선 액션은 **다음 Sprint Backlog에 즉시 포함**시킬 수도 있음 |

> **🎯 실전/시험 함정 (스프린트 중간 범위 변경 & 미완료 처리)**:
> - **스프린트 중 PBI가 미완료된 경우**: 절대 스프린트 기간을 2일 연장하지 않습니다! 미완료 PBI는 **즉시 Product Backlog로 반환**되어 PO가 현재 가치 기준으로 다시 우선순위를 정합니다(다음 스프린트에 자동 이월되는 것이 아님!).
> - **스프린트 중 긴급 장애/요청이 들어온 경우**: **Sprint Goal을 위태롭게 하는 변경은 금지**됩니다. 단, Developers와 PO가 협의해 Sprint Goal을 유지하면서 비슷한 크기의 다른 PBI와 교체(Scope Negotiation)하는 것은 가능합니다.

---

## 3. 서번트 리더십, 심리적 안전감 & 갈등 해결

### 3.1 서번트 리더십 (Servant Leadership) 5대 행동 원칙

PMI-ACP Leadership(25%) 도메인에서 애자일 리더(Scrum Master, Agile Coach, Agile PM)는 팀 위에 군림하는 보스가 아니라 **팀의 자율성과 고성과를 가로막는 벽을 허무는 조력자**입니다.

1. **목적과 비전 보호 (Shielding the Team)**: 외부 이해관계자의 무분별한 중간 개입, 정치적 압력, 비현실적 데드라인으로부터 팀을 보호하고 공식 경로(PO)로 유도합니다.
2. **장애물 제거 (Impediment Removal)**: 팀 내부에서 스스로 해결 가능한 사소한 마찰은 팀이 직접 풀도록 코칭하되, 타 부서 승인 지연·개발 장비/클라우드 권한 부족·사내 보안 정책 충돌처럼 팀 권한 밖의 구조적 장애물은 리더가 직접 발로 뛰어 해결합니다.
3. **권한 위임과 Self-Managing 육성**: "내가 대신 해줄게"가 아니라 "이 문제를 해결하기 위해 팀에 어떤 권한과 정보가 필요한가?"를 묻고 의사결정 권한을 팀에 이양합니다.
4. **교육과 역량 확장 (Cross-skilling)**: 특정 시니어 1명에게 지식이 편중된 병목(Bus Factor = 1)을 해소하기 위해 페어 프로그래밍, 워크숍, 교차 학습 시간을 보호합니다.
5. **경청과 공감 (Active Listening)**: 비언어적 신호, 번아웃 징후, 갈등의 표면적 주장 이면의 진짜 우려(Interest)를 경청합니다.

### 3.2 심리적 안전감 (Psychological Safety) & 5가지 팀 기능 장애

* **Amy Edmondson의 심리적 안전감**: *"팀원이 대인 관계의 불이익(비난·조롱·징계)을 두려워하지 않고 질문, 실수 인정, 반대 의견 제시, 실험적 시도를 안전하게 할 수 있다는 공유된 믿음."*
* **Google Project Aristotle**: 수백 개 팀 연구 결과, 고성과 팀을 결정짓는 #1 예측 변수는 개인의 지능이나 경력이 아니라 **심리적 안전감(Psychological Safety)**이었습니다.
* **Lencioni의 팀의 5가지 기능 장애 (Five Dysfunctions of a Team)** 피라미드 (아래에서 위로 쌓임):
  1. **신뢰의 부재 (Absence of Trust)** ← *가장 기초! 취약성(실수/도움 요청)을 드러내지 못함*
  2. **갈등에 대한 두려움 (Fear of Conflict)** ← *표면적 가짜 화합(Artificial Harmony), 건설적 논쟁 회피*
  3. **헌신의 결여 (Lack of Commitment)** ← *논의에 참여하지 않았으니 결정에 동의·몰입하지 않음*
  4. **책임 회피 (Avoidance of Accountability)** ← *동료의 기준 미달 행동을 지적하지 못함*
  5. **결과에 대한 무관심 (Inattention to Results)** ← *팀 공동 목표(Sprint Goal)보다 개인 에고/부서 이익 우선*

### 3.3 갈등의 5단계 (Speed Leas's 5 Levels of Conflict) & 애자일 중재

단순한 Thomas-Kilmann 5기법(Collaborate 최선)과 더불어 PMI-ACP에서는 **Speed Leas의 갈등 5단계 모델**에 따른 개입 강도 조절이 중요하게 다뤄집니다.

| 갈등 단계 | 특징 및 언어 패턴 | 리더/코치의 최적 개입 전략 |
| :--- | :--- | :--- |
| **Level 1: Problem to Solve** | 사실 중심, 정보 공유, 협업 분위기 ("이 버그를 어떻게 해결할까요?") | **개입 최소화** — 팀이 스스로 해결(Self-Manage)하도록 둠 |
| **Level 2: Disagreement** | 개인 보호 본능 등장, 의견 대립 ("내 방식이 맞고 네 건 위험해") | **촉진(Facilitate)** — 사실 기반 옵션 비교, 공통 목표 재확인 |
| **Level 3: Contest** | 이기는 것이 목표, 파벌 형성, 상대 비난 ("저 팀 때문에 망했다") | **적극 중재(Mediate)** — 비공개 1:1 면담 후 사실과 감정 분리, 안전한 대화 구조 설계 |
| **Level 4: Crusade** | 상대를 악으로 규정, 이념화 ("저들은 절대 변하지 않을 사람들이다") | **구조적 분리·강력 중재** — 대화 안전선(Ground Rules) 재설정, 중립적 제3자 코치 투입 |
| **Level 5: World War** | 상대를 파괴하려는 상태, 건설적 대화 불가능 | **즉각 분리(Separate)** — 안전 보호 우선, 인사/조직적 분리 조치 |

---

## 4. 고급 퍼실리테이션 · 해방 구조 (Liberating Structures) & 참여적 의사결정

전통적인 회의에서는 목소리가 가장 크거나 직급이 높은 10%의 사람이 대화의 90%를 독점합니다. 애자일 리더는 모든 참가자의 지성을 동등하게 끌어내는 **마이크로구조(Microstructure)**를 설계합니다.

### 4.1 Liberating Structures 핵심 5대 기법 (시험·실무 최빈출)

1. **`1-2-4-All` (1분 혼자 → 2분 짝 → 4분 소그룹 → 전체 공유)**:
   - **해결하는 문제**: 오픈 브레인스토밍에서 내향적 팀원이나 주니어, 원격 참여자가 침묵하고 첫 발언자의 의견에 쏠리는 앵커링/집단사고 방지.
   - **효과**: 15분 만에 10명~100명의 아이디어가 동시에 생성·정제되며 전원 발언권 보장.
2. **`TRIZ` (창의적 파괴 — 최악의 결과를 만드는 확실한 방법 찾기)**:
   - **진행 3단계**: ① "우리 제품을/스프린트를 완벽히 망치는 가장 확실한 행동 목록을 만들어라" → ② "우리가 현재 실제로 하고 있는 행동과 놀랍도록 닮은 것을 체크하라" → ③ "그것을 멈추기 위한 첫 행동을 정하라".
   - **효과**: 민감한 조직적 병폐나 금기시된 습관을 유머와 객관성으로 안전하게 폭로하고 제거(회고에서 매우 강력).
3. **`Fishbowl` (어항 토론 — 안쪽 원 대담 & 바깥쪽 원 경청/교체)**:
   - 안쪽 원(4~5명)만 발언권을 갖고 바깥쪽 원은 경청하다가, 빈 의자(또는 탭 아웃)를 통해 누구든 안으로 들어가 대화에 합류합니다.
   - **효과**: 20~50명 규모의 대규모 회고나 이해관계자 정렬에서 투명한 경청과 교차 학습 촉진.
4. **`Troika Consulting` (3인 동료 컨설팅)**:
   - 1명이 2분간 자신의 고민(예: PO와의 갈등)을 말하고, 나머지 2명이 컨설턴트가 되어 질의응답 후 **의뢰인이 등을 돌리고 듣는 동안** 2명이 4~5분간 솔직한 해결 아이디어를 논의합니다.
   - **효과**: 방어적 반박 없이 동료들의 객관적 지혜를 흡수하고 신뢰 결속 강화.
5. **`Shift & Share` / `Open Space Technology`**:
   - 정해진 발표자 일방 전달 대신 여러 스테이션이나 참가자 주도 아젠다 마켓플레이스(Law of Two Feet: 배우거나 기여하지 못하면 다른 세션으로 이동)로 자발적 몰입을 극대화합니다.

### 4.2 애자일 참여적 의사결정 모델 비교

| 의사결정 기법 | 메커니즘 | 언제 사용하는가? | 핵심 장단점 및 함정 |
| :--- | :--- | :--- | :--- |
| **Fist of Five** | 0(반대/거부) ~ 5(열렬 지지) 손가락 동시 제시 | 팀 규범, 아키텍처, PI Confidence Vote 등 **실행 몰입(Buy-in)** 필수 안건 | **1~2손가락**(우려 있음)이 나오면 반드시 발언 기회를 주어 우려를 해소한 후 재투표. |
| **Decider Protocol** | 제안 후 엄지 위(찬성)·옆(중립/유보)·아래(반대) 확인 | 빠른 속도가 필요한 팀 결정 (Core Protocols 기반) | 엄지 아래(No)가 1명이라도 있으면 "무엇을 고치면 찬성할 수 있는가?" 물어 **Consent** 도출. |
| **Consensus vs Consent** | **Consensus**: 모두의 100% 선호 합의<br>**Consent**: **합리적이고 치명적인 이의(No reasoned objection)가 없으면 전진** | 변화가 빠른 애자일 팀은 완벽한 Consensus보다 **"충분히 안전하고 시도해볼 만한가(Safe enough to try)"**의 Consent 지향 | 완벽한 Consensus만 고집하면 분석 마비(Analysis Paralysis)로 아무 실험도 못 함. |
| **Dot Voting** | 인당 3~5표 스티커를 후보에 배분해 다득표 압축 | 회고 액션 아이템 10개 중 상위 2개 압축, 아이디어 우선순위 필터링 | **단순 필터링 도구**임. 상위 항목 간 최종 결정은 반드시 대화로 맥락 검증. |
| **Roman Voting** | 엄지 위(찬성)·아래(반대)·옆(기권) 즉석 표결 | 단순 이진 안건(예: 회의 시간 15분 연장 여부) 10초 내 결정 | 복잡한 가치 트레이드오프를 Roman Voting만으로 결정하면 소수 의견 묵살 위험. |

### 4.3 Information Radiator & Osmotic Communication (삼투적 소통)

* **Information Radiator (정보 방사기 / Big Visible Chart)**: Alistair Cockburn이 명명한 개념으로, 지나가는 사람 누구나 질문을 던지지 않고도 3초 내에 프로젝트의 실제 상태(Kanban 보드, Release Burn-up, 빌드 성공/실패 모니터, 장애물 목록)를 한눈에 파악할 수 있는 공개 시각화 보드입니다.
  - **조건**: ① 크고 눈에 잘 띌 것, ② 누구나 접근 가능할 것, ③ **최신 상태가 자동/지속 갱신**될 것, ④ 숨김없이(Openness) 나쁜 소식도 그대로 드러낼 것.
* **Osmotic Communication (삼투적 소통)**: 같은 물리적 공간(Co-located Cave & Common)이나 가상 상시 음성 허들 공간에 팀원이 함께 근무할 때, 타인의 대화를 의식적으로 집중하지 않아도 배경 소음처럼 흘려듣다가 필요한 순간 자연스럽게 개입해 문제를 30초 만에 해결하는 고대역폭 소통 방식입니다.
  - **원격/분산 팀 보완 전략**: 물리적 코로케이션이 불가능한 글로벌 분산 팀에서는 **Core Overlap Hours(핵심 중첩 근무 시간)** 확보, 상시 화상 페어링 룸, 디지털 Information Radiator(실시간 Miro/Jira 대시보드), 비동기 영상(Loom) 및 명확한 Working Agreements로 삼투적 소통 손실을 보완합니다.

---

## 5. Domain 1 실전 시나리오 오답 함정 총정리 6선

| 시험/현장 시나리오 | 절대 피해야 할 함정 오답 | PMI-ACP / PSM 정답 사고방식 |
| :--- | :--- | :--- |
| **1. Daily Scrum이 45분씩 걸리고 PO/경영진에게 보고하는 자리가 되었다** | PO가 진행 순서를 통제하거나 각자 3분 타이머로 보고만 압축 | **Developers만의 15분 자율 동기화(Sprint Goal 점검)임을 코칭, 상세 논의는 회의 후로 분리** |
| **2. 스프린트 종료 시 PBI 2개가 DoD를 통과하지 못하고 90% 완성되었다** | 스프린트를 2일 연장 / 90% 만큼 Velocity에 부분 반영 | **Increment로 인정 불가(Velocity 0 반영) → 즉시 Product Backlog로 반환해 PO가 재우선순위화** |
| **3. 목소리 큰 시니어 2명이 회고를 독점하고 주니어들이 침묵한다** | PM이 발언 순서를 지명해 강제 발표시킴 | **`1-2-4-All` 또는 `Troika Consulting` 등 Liberating Structures로 전원 안전 참여 설계** |
| **4. 영업 이사가 스프린트 3일 차에 개발팀장에게 직접 신규 기능 추가를 요청했다** | 개발자가 야근으로 처리 / Scrum Master가 즉시 백로그에 삽입 | **Scrum Master가 팀을 보호하고 영업 이사를 Product Owner에게 안내해 백로그 우선순위 논의** |
| **5. 팀원들이 실수를 숨기고 "다 잘 되고 있다"고 보고하다 배포 직전 장애가 터졌다** | 보고 지연 팀원 징계 / 체크리스트 결재 단계 추가 | **심리적 안전감(Blameless) 문화 구축, 투명성(DoD·Information Radiator) 복구** |
| **6. 신규 AI 프로젝트인데 고객조차 원하는 바를 몰라 3개월간 상세 스펙을 쓰는 중이다** | 스펙 완성 후 개발 착수(Defined Process) | **Cynefin Complex 영역 인식 → Walking Skeleton / Spike / MVP로 빠른 Probe-Sense-Respond 실험** |


---

## 6. Team Charter, 역량 형상(T/Comb-Shaped) & 분산 팀 운영 심화

### 6.1 Team Charter (팀 헌장) vs Working Agreements (협업 규칙)

새로운 애자일 팀이 결성되거나(Forming), 신규 팀원이 합류해 기존 팀 역학이 흔들릴 때 가장 먼저 공동 수립해야 하는 핵심 산출물이 **Team Charter**입니다.

| 구성 요소 | 핵심 질문과 합의 내용 | 실전 시험 적용 포인트 |
| :--- | :--- | :--- |
| **Purpose & Shared Vision** | "우리 팀은 왜 존재하며 누구에게 어떤 가치를 주는가?" | Product Goal과 연계하여 팀원 각자의 일상 업무에 목적의식 부여 |
| **Working Agreements** | Daily Scrum 시각, PR 리뷰 응답 SLA(예: 4시간 이내), 핵심 집중 시간(No-Meeting Blocks), 회의 에티켓 | **관리자가 하달하는 규칙이 아니라 팀 전체가 Co-create**해야 자발적 준수(Commitment) 발생 |
| **Conflict & Decision Rules** | 의견 충돌 시 1차 당사자 대화, 교착 시 Fist of Five / Consent 적용, 에스컬레이션 기준 | 팀 내 무례함·지각·비협조가 발생했을 때 **질책 전 Team Charter 재확인**이 1순위 정답 |
| **Definition of Done (DoD)** | 코드 리뷰, 자동화 테스트, 보안 검증, 스테이징 배포 등 팀의 최소 품질 약속 | 팀 성숙도에 따라 Retrospective에서 지속적으로 상향(Ratchet Up) |

### 6.2 I-Shaped vs T-Shaped vs Comb-Shaped 역량 (Generalizing Specialists)

* **I-Shaped (단일 전문화)**: 오직 DB만, 또는 오직 프론트엔드만 알고 타 영역에는 전혀 손대지 않는 사일로 전문가. 특정 직군에 작업이 몰리면 타 팀원은 놀고 병목 팀원만 과부하에 걸립니다.
* **T-Shaped / Comb-Shaped (일반화 전문가, Generalizing Specialists)**: 자신의 주력 전문 분야(깊은 수직 기둥 1~2개)를 유지하면서도 인접 분야(테스트 자동화, 백엔드/프론트 기본, 배포 파이프라인 등 넓은 수평 보)를 이해하고 도울 수 있는 역량 구조입니다.
  - **핵심 이점**: ① WIP Limit 도달 시 **Swarming**이 실제로 작동 가능함, ② Bus Factor(특정 1인 부재 시 프로젝트 마비 위험) 제거, ③ 교차 기능 팀 내 공감대·소통 속도 극대화.

### 6.3 글로벌 분산·원격 애자일 팀 5대 실행 전략

1. **Core Overlap Hours (핵심 중첩 시간대)**: 서울(UTC+9)과 런던(UTC+0) 또는 샌프란시스코(UTC-8)가 협업할 때 모든 팀원이 동시에 깨어 있는 2~3시간을 정해 Daily Scrum, Planning, Pairing에 할당하고, 나머지 시간은 비동기(Async)로 깊은 집중을 보장합니다.
2. **Time Zone Pain Rotation**: 회의 시간이 한쪽 지역 팀원에게만 항상 심야가 되지 않도록 분기마다 불편한 시간대를 공평하게 순환(Rotating Meeting Times)합니다.
3. **One Team, One Video Policy**: 한 명이라도 원격으로 접속할 때는 회의실에 모인 사람들도 각자 노트북 카메라를 켜서 **동등한 디지털 존재감(Remote-First Equality)**을 유지해 회의실 내 사적 소곤거림 배제를 막습니다.
4. **Virtual Information Radiator**: Miro/FigJam, Jira/Linear 보드, Slack 자동 빌드 알림 채널로 물리적 벽면 보드 이상의 투명성을 상시 유지합니다.
5. **High-Bandwidth 초기 대면 킥오프**: 가능하면 프로젝트 극초기(Inception/PI Planning) 1주일만이라도 오프라인이나 집중 화상 워크숍으로 신뢰 은행 계좌(Trust Bank Account)를 채워두면 이후 수개월의 원격 협업 마찰이 절반 이하로 줄어듭니다.

---

## 7. PMI-ACP & PSM II 고급 실전 케이스 6선 (Zombie Scrum & Agile Triangle)

### 7.1 Inverted Triangle (Agile Triangle) — 철의 삼각형 뒤집기

전통적 폭포수 프로젝트는 **범위(Scope)를 고정**하고 비용(Cost)과 일정(Schedule)을 추정합니다. 반면 애자일은 **비용(고정 팀 용량)과 일정(고정 스프린트/릴리스 타임박스)을 고정하고, 가치 기반 우선순위에 따라 범위(Scope)를 유연하게 변동**시킵니다!

```
   [전통적 예측형 삼각형]               [애자일 역전 삼각형 (Value/Quality 중심)]
      고정: 범위 (Scope)                     고정: 비용(팀) & 일정(Time-box)
            ▲                                      ▲
           / \                                    / \
          /   \                                  /   \
   추정: 일정 ↔ 비용                       가변: 범위 (Scope) — WSJF/MoSCoW 협상
                                         (단, 내재적 품질/DoD는 절대 타협 불가!)
```

### 7.2 Zombie Scrum (좀비 스크럼) 8대 징후와 치료 처방

겉으로는 Scrum 이벤트와 용어를 다 쓰지만 실제로는 가치 전달과 경험적 학습이 죽어 있는 상태를 **Zombie Scrum**이라 합니다.

| Zombie Scrum 징후 | 근본 원인 (경험주의 붕괴) | 애자일 코치의 치료 처방 |
| :--- | :--- | :--- |
| **1. Sprint Review에 실제 이해관계자·고객이 안 온다** | 슬라이드 발표만 하거나 가치 없는 기술 티켓만 보여줌 | 실제 사용자 여정 기준 **Vertical Slice** 시연 + 리뷰 후 즉시 백로그 조정 권한 부여 |
| **2. 몇 달째 프로덕션에 나간 Increment가 없다** | DoD 미흡, 수동 QA/승인 병목, 거대 배치 습관 | **DoD에 통합·배포 기준 포함**, Trunk-Based CI 및 자동화 테스트 투자 |
| **3. Sprint Retrospective가 불평 토로 후 아무 변화도 없다** | 액션 아이템을 다음 Sprint Backlog에 넣지 않고 방치 | 회고당 **단 1~2개의 구체적 실험**만 뽑아 담당자 지정 후 다음 스프린트 착수 |
| **4. Product Owner가 'Jira 대필자(Ticket Writer)'로 전락했다** | 경영진이 하달한 스펙을 PO가 그대로 타이핑만 함 | PO에게 **비즈니스 KPI·ROI·Product Goal 소유권**과 거절("No") 권한 부여 |
| **5. Daily Scrum이 SM/PM에게 하는 15분 상태 보고다** | 팀에 권한이 없고 관리자가 지시·감시함 | SM이 회의에서 한 걸음 물러나고 Developers가 **Sprint Goal 달성 계획**을 직접 조율 |
| **6. 10명의 팀원이 각자 다른 독립 프로젝트 티켓 10개를 처리한다** | Sprint Goal 부재, 개인별 가동률 KPI | 단일 공동 **Sprint Goal** 수립 및 **WIP Limit + Pair/Swarming** 도입 |


### 7.3 PMI-ACP Mindset 의사결정 5초 필터 (실전 시험 치트 시트)

시험장에서 4개의 선택지가 모두 그럴듯해 보일 때 다음 5단계 필터를 위에서부터 순서대로 적용하면 정답이 선명하게 드러납니다:

1. **권한과 자율성 필터**: "누가 결정하는가?" — 백로그 순위·가치는 **PO**, 작업 할당·추정·기술 해법은 **Developers**, 프로세스 코칭·장애물 제거는 **SM/Coach**. 이 경계를 침범하는 보기는 즉시 소거합니다.
2. **투명성과 대면 대화 필터**: 문서 보고나 이메일 에스컬레이션보다 **직접 대면 대화, 시각화(Information Radiator), 팀과의 공동 논의**를 먼저 택합니다.
3. **경험적 검증 필터**: 예측이나 논쟁이 길어질 때 **"작은 실험(Spike / MVP / Walking Skeleton)을 통해 실제 피드백을 수집한다"**는 보기가 90% 이상 정답입니다.
4. **지속 가능한 품질 필터**: 일정을 맞추기 위해 DoD·테스트·리팩토링을 생략하는 보기는 무조건 오답이며, **범위 협상(Scope Adjustment)** 또는 **장애물 제거**를 택합니다.
5. **심리적 안전감 필터**: 개인을 비난·징계·교체하기보다 **시스템과 프로세스의 근본 원인(5 Whys)**을 블레임 없이 탐구하고 교육·페어링·지원을 제공합니다.
