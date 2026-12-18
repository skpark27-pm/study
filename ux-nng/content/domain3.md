# Domain 3: 정보구조(IA), Card Sorting 및 Tree Testing (25%)

정보구조(Information Architecture, IA)는 사용자가 **"내가 어디에 있고, 무엇을 찾을 수 있으며, 어디로 갈 수 있는가"**를 직관적으로 파악하도록 콘텐츠를 조직화(Organization)·라벨링(Labeling)·내비게이션(Navigation)·검색(Search)으로 구조화하는 학문입니다.

---

## 1. Card Sorting vs Tree Testing: 생성과 검증의 이중주

IA 설계에서 가장 중요한 원칙은 **Generative(구조 생성)**와 **Evaluative(구조 검증)**를 혼동하지 않는 것입니다.

| 비교 항목 | Card Sorting (카드 소팅) | Tree Testing (트리 테스팅 / Reverse Card Sort) |
| :--- | :--- | :--- |
| **핵심 목적** | **Bottom-up** 방식으로 사용자의 멘탈 모델에 맞는 **분류·라벨 도출** | **Top-down** 방식으로 완성된 IA 계층의 **탐색성(Findability) 검증** |
| **진행 방식** | 콘텐츠 항목(카드)을 주고 사용자가 그룹핑 | 텍스트 기반 계층 트리만 주고 특정 과업의 목적지 클릭 |
| **시각 디자인** | 없음 (텍스트 카드) | **절대 배제** (UI 레이아웃·아이콘·검색창 없이 순수 계층만 테스트) |
| **산출 지표** | Similarity Matrix, Dendrogram(유사도 계통도) | Task Success Rate, Directness(직행률), First-Click, Lostness |
| **적정 표본** | 정성/정량 15~30명 | 정량 검증 30~50명+ |

### Card Sorting의 3가지 유형

1. **Open Card Sorting (개방형)**: 참여자가 카드를 자유롭게 묶고 **직접 카테고리 이름을 명명**. 신규 서비스 IA 설계, 기존 메뉴 개편 초기(Generative)에 사용.
2. **Closed Card Sorting (폐쇄형)**: 연구자가 **미리 정해둔 카테고리** 안에 카드를 분류. 기존 IA에 신규 콘텐츠를 추가할 때(Evaluative) 적합.
3. **Hybrid Card Sorting (혼합형)**: 기본 카테고리를 제공하되, 맞지 않는 카드가 있으면 참여자가 새 카테고리를 만들 수 있도록 허용.

> **🎯 실전/시험 함정**: Tree Testing은 반드시 **카드 소팅 이후, 와이어프레임/UI 디자인 전**에 수행해야 합니다. 만약 Tree Testing 화면에 검색창(Search Bar)이나 비주얼 내비게이션을 넣으면 순수 계층 구조의 결함이 가려지므로 **순수 텍스트 트리**만 제공해야 합니다.

---

## 2. First-Click Testing & 내비게이션 아키텍처

### 2.1 First-Click Testing (첫 클릭 테스트)
- **핵심 원리 (Bob Bailey & Cari Wolfson 연구)**: 사용자가 과업 수행 시 **첫 번째 클릭을 올바른 경로에서 시작하면 최종 과업 성공률이 약 87%**에 달하지만, 첫 클릭이 틀리면 성공률은 **46% 이하**로 급락합니다.
- **적용 시점**: 와이어프레임·시각 디자인 단계에서 레이블 명확성, 버튼 위치, 시각적 위계(Visual Hierarchy)를 빠르게 검증할 때(Evaluative) 사용.

### 2.2 Broad & Shallow vs Narrow & Deep

| 계층 구조 | 특징 | 사용자 인지 및 탐색 영향 |
| :--- | :--- | :--- |
| **Broad & Shallow** (넓고 얕은 구조) | 최상위 카테고리가 많고 Depth가 2~3단계로 얕음 | 한 화면에서 선택지가 많아 스캔 비용 증가(Hick's Law), 하지만 **클릭 수 감소 및 목표 도달률 상승** (현대 웹·모바일 권장) |
| **Narrow & Deep** (좁고 깊은 구조) | 최상위가 적고 Depth가 4~6단계 이상 깊음 | 각 단계는 단순해 보이나 **중간 단계에서 길 잃음(Lostness) 급증**, Pogo-sticking(왔다 갔다) 발생 |

### 2.3 내비게이션 패턴 비교

- **Global Navigation**: 사이트 최상위 핵심 영역(보통 5~7개 이내, Miller's Law와 혼동 주의 — 핵심은 인지적 청킹).
- **Local / Contextual Navigation**: 현재 섹션 내부의 하위 페이지나 관련 콘텐츠 연결.
- **Breadcrumbs (브레드크럼)**: 현재 위치(Location-based) 또는 이동 경로(Path-based)를 표시. **Location-based Breadcrumb**이 사용자가 IA 계층을 이해하고 상위 카테고리로 탈출하는 데 훨씬 유리합니다.
- **Mega Menu**: Broad & Shallow 구조를 시각적 그룹핑으로 한 번에 스캔 가능하게 만드는 패턴(단, 호버 의도 지연 `hover-intent` 및 키보드 접근성 필수).

---

## 3. Faceted Navigation (패싯 내비게이션) & IA 평가 지표

이커머스·채용·SaaS 대시보드처럼 다차원 속성을 가진 데이터를 탐색할 때는 단일 계층(Hierarchy) 대신 **Faceted Navigation(다중 속성 필터링)**을 사용합니다.

```text
[이커머스 패싯 내비게이션 설계 모범 사례]
카테고리: 노트북 (계층)
├── 브랜드: [✓] Apple (42)  [ ] Lenovo (38)   ← 동일 패싯 내 OR 조건
├── 화면크기: [✓] 14인치 (18) [ ] 16인치 (24)  ← 다른 패싯 간 AND 조건
└── 가격대: 150만 ~ 250만원 (실시간 결과 수 갱신, 0건 옵션은 비활성화/숨김)
```

### IA 및 탐색성 핵심 정량 지표

1. **Directness (직행률)**: Tree Testing에서 뒤로가기(Backtrack) 없이 첫 경로 그대로 정답에 도달한 비율. (낮으면 라벨 모호성 또는 카테고리 중복 의미)
2. **Lostness Score (L)**: $L = \sqrt{(N/S - 1)^2 + (R/N - 1)^2}$
   - $N$: 방문한 고유 노드 수, $S$: 총 방문 노드 수, $R$: 최소 필요 노드 수.
   - $L < 0.4$이면 탐색성 양호, **$L > 0.5$이면 사용자가 길을 잃고 헤매는 심각한 IA 결함**을 의미합니다.
3. **Pogo-sticking**: 목록(List)과 상세(Detail) 페이지를 반복해서 들락날락하는 행동. 목록 페이지의 **Information Scent(정보 냄새, 미리보기 단서)**가 부족할 때 발생합니다.

> **🎯 실전/시험 함정**: Tree Testing에서 "성공률(Success Rate)은 80%인데 직행률(Directness)이 35%"라면, 사용자는 결국 정답을 찾긴 했지만 여러 카테고리를 헤매다 우연히 발견한 것입니다. 이 경우 **IA가 통과했다고 판단하면 오답**이며, 사용자가 처음 잘못 클릭한 1차 카테고리(First-Click)의 라벨과 구조를 반드시 재설계해야 합니다.


---

## 5. 실전 NN/g UX 심화: 정보 구조(IA) · 카드 소팅 · 트리 테스트 & HEART 지표

### 5.1 IA 검증 2대 기법: Card Sorting vs Tree Testing
- **Open Card Sorting**: 사용자가 직접 항목을 그룹핑하고 카테고리 이름을 지음 → **초기 메뉴/IA 구조 발산 설계**에 사용.
- **Closed Card Sorting**: 미리 정해진 카테고리 안에 항목을 배치 → **기존 카테고리 명명법 검증**에 사용.
- **Tree Testing (Reverse Card Sorting)**: 디자인 시안(UI) 없이 오직 텍스트 계층 트리만으로 `"어디에서 [환불 신청]을 찾으시겠습니까?"` 태스크를 수행 → **내비게이션 구조 자체의 찾기 쉬움(Findability)** 을 정량 검증!

### 5.2 Google HEART UX 프레임워크
| 차원 | 정의 | 대표 측정 지표 (Metrics) |
| :--- | :--- | :--- |
| **H**appiness (만족도) | 주관적 태도 및 만족감 | NPS, CSAT, **SUS 점수** |
| **E**ngagement (참여도) | 일정 기간 내 상호작용 깊이 | 주간 활성 일수, 세션당 체류/방문 빈도 |
| **A**doption (도입률) | 신규 사용자/신규 기능 채택 | 온보딩 완료율, 신규 기능 7일 내 첫 사용률 |
| **R**etention (유지율) | 기존 사용자의 지속적 재방문 | D7/D30 리텐션, 구독 갱신률(Churn 역수) |
| **T**ask Success (과업 성공) | 효율성·효과성·오류율 | **Task Completion Rate**, Time-on-Task, Error Rate |
