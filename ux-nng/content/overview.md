# NN/g UX 리서치 · 휴리스틱 · 전략 종합 학습 가이드

> **Nielsen Norman Group (NN/g) 2025–2026 UX Certification & UX Master** 공식 커리큘럼(Interaction · Research · Management · AI 4대 스페셜티)을 기반으로, 실무 제품 설계와 고난도 자격 대비를 동시에 완수하기 위한 심층 교과서입니다.

![NN/g UX Research Landscape](images/01_ux_research_landscape.svg)

---

## 1. NN/g UX Certification & Master 블루프린트

NN/g 자격 체계는 단순 이론 암기가 아니라 **“사용자 행동 데이터에 기반해 제품·인터랙션·정보구조·전략 의사결정을 내릴 수 있는가”**를 검증합니다.

| 자격 등급 | 이수 요건 및 시험 구조 | 핵심 역량 |
| :--- | :--- | :--- |
| **UX Certification** | 5개 정규 코스 이수 + 각 코스 객관식 시험 합격 | 리서치·휴리스틱·IA·지표의 표준 프레임워크 실무 적용 |
| **UX Specialty** | 특정 트랙(Interaction / Research / Management / AI) 집중 5코스 | 트랙별 심화 방법론(예: Tree Testing, AI UX, UX ROI) |
| **UX Master** | 총 15개 코스 이수 + 전 영역 시험 통과 | 조직 단위 UX 거버넌스, ResearchOps, 윤리적 제품 전략 |

### 출제 및 실무 역량 비중 (4대 핵심 도메인)

| 도메인 | 영역명 | 비중 | 핵심 평가 초점 |
| :--- | :--- | :---: | :--- |
| **Domain 1** | UX 리서치 방법론 및 실험 설계 | **25%** | 3차원 리서치 매트릭스, 표본 수(5 vs 20~40), 편향 통제 |
| **Domain 2** | Nielsen 10대 사용성 휴리스틱 & 인터랙션 | **25%** | 휴리스틱 10원칙 경계 구분, Mental vs Conceptual Model |
| **Domain 3** | 정보구조(IA), Card Sorting & Tree Testing | **25%** | Bottom-up/Top-down IA 검증, First-Click, Faceted Search |
| **Domain 4** | 정량 UX 지표(SUS/HEART) & 윤리적 UX | **25%** | SUS(평균 68) 해석, HEART 프레임워크, Deceptive Patterns |

---

## 2. UX 의사결정의 3대 기준 (3-Dimensional Research Landscape)

NN/g 방법론의 모든 선택은 아래 **3개 축(Dimension)**의 교차점에서 결정됩니다.

| 차원 | 양극단 | 대표 기법 | 언제 선택하는가? |
| :--- | :--- | :--- | :--- |
| **목적 (Purpose)** | **Generative** (생성형) vs **Evaluative** (평가형) | Contextual Inquiry, Diary Study vs Usability Testing, A/B Test | "무엇을 만들지" 탐색할 때 vs "만든 것이 작동하는지" 검증할 때 |
| **데이터 원천 (Source)** | **Attitudinal** (말/태도) vs **Behavioral** (행동) | 설문조사, 인터뷰, NPS, CSAT vs 사용성 테스트, 히트맵, 세션 로그 | 사용자의 인식·선호 파악 vs 실제 과업 수행 능력·병목 측정 |
| **분석 성격 (Nature)** | **Qualitative** (정성) vs **Quantitative** (정량) | Think-Aloud(5명 반복) vs 벤치마킹(20~40명+), A/B(수천 명) | "왜(Why) 실패하고 어떻게(How) 고칠지" vs "얼마나(How many) 개선되었는지" |

> **🎯 실전/시험 함정**: "사용자에게 새 기능 아이디어를 물어보는 인터뷰"는 **Attitudinal + Generative + Qualitative**입니다. 반면 "새 체크아웃 화면에서 결제 완료율과 소요 시간을 측정하는 테스트"는 **Behavioral + Evaluative + Quantitative**입니다. 시험에서는 "인터뷰로 사용성을 검증했다"처럼 **Attitudinal 기법으로 Behavioral 결과를 대체하려는 오류**를 자주 출제합니다.

---

## 3. 2025–2026 NN/g 최신 핵심 표준 및 패러다임

1. **Nielsen 10대 휴리스틱의 AI·멀티모달 확장 (2025–2026)**
   - **#1 시스템 상태 가시성**: LLM 스트리밍 응답 중 토큰 생성 상태, 출처(Citation) 로딩, 에이전트 도구 호출 단계의 투명한 노출.
   - **#5 오류 예방 & #9 오류 복구**: AI 환각(Hallucination)을 사전에 제한하는 가드레일(Guardrail)과, 잘못된 프롬프트/생성 결과를 즉시 되돌리는 Undo·재생성(Regenerate) UX.
   - **#7 유연성과 효율성**: 초보자를 위한 자연어 프롬프트 가이드와 숙련자를 위한 슬래시 명령어(`/`)·단축키·템플릿 가속기(Accelerators) 공존.
2. **ResearchOps & 연속적 발견 (Continuous Discovery)**
   - 일회성 대형 리서치 대신, 스프린트 주기에 맞춘 주간 5명 단위 정성 사용성 테스트 + 상시 텔레메트리(Behavioral Analytics) 결합.
3. **글로벌 규제와 윤리적 UX (EU DSA & 한국 전자상거래법)**
   - Confirmshaming, Roach Motel, Forced Continuity, Drip Pricing 등 **Deceptive Patterns(기만적 패턴)**의 법적 금지 및 투명한 동의 철회(Unsubscribe) 동선 의무화.

---

## 4. 3단계 마스터 학습 로드맵

### Stage 1: 개념 체계화 및 3차원 매핑 (1~2주차)
- **목표**: 모든 리서치 기법과 휴리스틱을 3차원 매트릭스에 즉시 배치하는 감각 확립.
- **핵심 활동**:
  - `Domain 1`의 Generative/Evaluative, Attitudinal/Behavioral 경계 완벽 암기.
  - `Domain 2`의 Nielsen 10대 휴리스틱 중 **자주 혼동되는 쌍(#5 vs #9, #6 vs #7, #2 vs #4)** 집중 비교.

### Stage 2: IA·정량 지표·실무 시나리오 적용 (3~4주차)
- **목표**: 문제 상황에 가장 적합한 방법론과 표본 크기(5명 vs 15~30명 vs 20~40명)를 즉각 처방.
- **핵심 활동**:
  - `Domain 3`에서 Open/Closed/Hybrid Card Sorting과 Tree Testing의 순서 및 Dendrogram 해석 연습.
  - `Domain 4`에서 SUS 점수(원점수 → 0~100 환산, 평균 68, 백분위가 아님)와 HEART 지표(Happiness, Engagement, Adoption, Retention, Task Success) 매핑.

### Stage 3: 고난도 함정 판별 및 CBT 실전 검증 (5~6주차)
- **목표**: 2,000문항 CBT에서 오답률 높은 함정 패턴(유도 질문, 호손 효과, 양수 표본 오류, 기만적 패턴 분류) 제로화.
- **핵심 활동**:
  - `Glossary` 35개+ 핵심 용어의 "흔한 함정(Pitfall)" 섹션 반복 점검.
  - 실무 프로덕트(결제, 온보딩, AI 챗봇)를 대상으로 휴리스틱 평가(3~5명의 평가자 독립 수행 후 통합) 직접 수행.
