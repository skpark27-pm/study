# AWS Certified AI Business Strategist (AIB-C01 Beta) 종합 학습 가이드

**AWS Certified AI Business Strategist (AIB-C01 Beta)**는 AWS가 새롭게 신설한 **Business 카테고리**의 첫 번째 전략·리더십 중심 자격증입니다. 이 자격증은 코드를 작성하거나 AWS 콘솔을 직접 조작하는 기술 구현 능력이 아니라, **AI 기술을 비즈니스 가치, 재무적 ROI, 엔터프라이즈 거버넌스, 그리고 조직 전환(AI Transformation)으로 연결하는 전략적 의사결정 역량**을 검증합니다.

> **핵심 포인트:** AIB-C01 시험은 "어떻게 AWS 서비스로 파이프라인을 코딩하는가"를 묻지 않습니다. 대신 **"어떤 비즈니스 문제에 어떤 수준의 AI 접근법과 거버넌스, 비용 구조, 조직 변화관리를 적용해야 지속 가능한 가치를 창출하는가"**를 묻는 경영·전략 시험입니다.

---

## 1. 시험 개요 및 AIB-C01 Beta 핵심 제원

AWS는 AI 도입 성패가 기술 부족이 아니라 **비즈니스 정렬(Business Alignment), TCO 관리, 책임 있는 거버넌스, 현업 채택(Adoption)**에서 갈린다는 점에 주목하여 Business 트랙을 신설했습니다. Beta 기간에 응시하면 비용 절감과 한정판 디지털 배지 혜택을 동시에 얻을 수 있습니다.

| 시험 항목 | 세부 내용 | 수험 전략 시사점 |
| :--- | :--- | :--- |
| **시험 코드 및 명칭** | `AIB-C01` (AWS Certified AI Business Strategist) | AWS 신규 **Business** 카테고리 자격증 |
| **Beta 시험 오픈일** | **2026-09-29** | 신규 출제 경향 파악 및 공식 가이드 기반 학습 필수 |
| **Early Adopter 배지 마감** | **2027-02-15**까지 응시 및 합격 시 발급 | 한정판 Early Adopter 디지털 배지 확보 목표 일정 |
| **문항 수 및 유형** | **85문항** (다지선다 Multiple Choice / 복수선택 Multiple Response) | 지문이 긴 비즈니스 시나리오 중심, 키워드 속독 중요 |
| **시험 시간** | **170분** (Beta 기준) | 문항당 평균 2분 배분 가능, 시나리오 정독에 충분한 시간 |
| **합격 기준 점수** | **700 / 1000점** (Scaled Score 100~1000) | 특정 도메인 과락은 없으나 Domain 2(28%) 고득점이 관건 |
| **응시료** | **$50 (Beta)** / $100 (Standard 정식 출시) | 베타 기간 중 50% 할인된 비용으로 응시 가능 |
| **실습 및 코딩 여부** | **코딩 없음 / AWS 콘솔 실습 없음** | API 문법, Python 코드, IAM JSON 정책 암기 불필요 |

> **시험 함정:** 기존 AWS 기술 자격증(SAA, MLA, AIP 등)을 공부했던 수험생일수록 "최신 아키텍처나 세부 파라미터"를 고르려는 습관 때문에 오답을 선택하기 쉽습니다. AIB-C01에서는 **가장 화려한 기술**이 아니라 **가장 타당한 비즈니스 논리와 리스크 통제**가 정답입니다.

---

## 2. 응시 대상 및 마인드셋 전환 (Engineer vs Strategist)

### 권장 응시 대상 (Target Audience)
AIB-C01은 비개발 직군부터 기술 배경을 가진 리더까지 폭넓은 비즈니스 의사결정자를 대상으로 설계되었습니다.

- **Product Manager (PM) / Program Manager:** AI 제품 로드맵 수립, PoC에서 프로덕션으로의 Stage-Gate 관리, 단위 경제성(Unit Economics) 설계
- **Business Analyst (BA) / Strategy Consultant:** AI 유스케이스 발굴, Build vs Buy 분석, ROI/NPV 재무 모델링 및 가치 검증
- **Line of Business (LoB) Leader:** 영업, 마케팅, 고객센터, 재무, HR 등 현업 부서의 AI 워크플로우 혁신과 채택(Adoption) 주도
- **Executive / C-Level (CIO, CDO, CAIO, CFO):** 전사 AI 거버넌스, 규제 준수, 데이터 해자(Data Moat) 전략 및 자본 배분(FinOps) 의사결정

### 핵심 마인드셋 전환표: 엔지니어 관점 함정 vs 비즈니스 전략가 정답

시험 문제의 오답 보기(Distractor)는 대부분 **"기술적으로는 맞지만 비즈니스 전략 관점에서는 최악인 선택"**으로 구성됩니다. 아래 대조표를 체화해야 합니다.

| 의사결정 영역 | 엔지니어 관점 함정 (오답 패턴) | 비즈니스 전략가 정답 (AIB-C01 핵심 논리) |
| :--- | :--- | :--- |
| **기술 선택 기준** | "무조건 최신·최대 Frontier Foundation Model을 적용한다." | **Right-Sizing:** 지연시간, 비용, 정확도 요구에 맞춰 SLM·특화 AI·규칙 기반 대안을 우선 검토한다. |
| **문제 해결 접근** | "모든 자동화 과제에 생성형 AI를 도입한다." | **AI 적합성 평가:** 100% 결정론적(Deterministic) 규칙이 필요한 업무는 RPA/기존 SW를 유지한다. |
| **모델 커스터마이징** | "사내 지식을 반영하려면 즉시 Fine-Tuning이나 Pre-training을 한다." | **Adaptation Ladder:** Prompting → RAG → Fine-Tuning → Pre-training 순으로 최소 비용·최단 시간 경로를 밟는다. |
| **성공 기준 정의** | "모델 정확도(F1, BLEU)가 95%를 넘었으니 성공이다." | **비즈니스 KPI:** AHT 단축, 전환율, 순현재가치(NPV), 현업 활성 사용자 수 등 사업 지표를 대조군과 비교 검증한다. |
| **PoC 이후 단계** | "데모가 잘 작동하니 바로 전사에 배포한다." | **Stage-Gate:** 정확도 SLA, 단위 경제성, 보안/법무 승인, 운영 소유자(Owner) 확보 후 단계적 확장한다. |
| **오류 및 환각 대응** | "AI 모델은 확률적이므로 오류가 발생해도 어쩔 수 없다." | **리스크 계층화:** 영향도에 따라 Guardrails, 출처 인용(RAG), Human-in-the-Loop(HITL) 승인 절차를 설계한다. |
| **조직 변화관리** | "좋은 AI 도구를 사내에 배포하면 직원들이 알아서 쓸 것이다." | **OCM (ADKAR/CAF):** 리더십 스폰서십, 챔피언 네트워크, 직무별 교육, 심리적 안전감 및 인센티브를 정렬한다. |

---

## 3. 시험 도메인 비중 및 4대 영역 프레임워크

AIB-C01 시험은 AI의 기술적 기초부터 전략적 가치 창출, 책임 있는 거버넌스, 그리고 조직 전환 실행까지 4개의 상호 연결된 도메인으로 구성됩니다.

| 도메인 | 영문 명칭 | 출제 비중 | 예상 문항 수 (85문항 기준) | 핵심 키워드 |
| :--- | :--- | :---: | :---: | :--- |
| **Domain 1** | AI Fundamentals and Literacy (AI 기초 및 리터러시) | **24%** | 약 20문항 | AI/ML/DL/GenAI, 결정론 vs 확률론, FM/SLM, 토큰/컨텍스트, 데이터 품질, RAG vs FT, Bedrock/Q/SageMaker |
| **Domain 2** | AI Strategy and Business Value Creation (AI 전략 및 비즈니스 가치 창출) | **28%** | 약 24문항 | Business-First, 2x2 우선순위, PoC 탈출, Build vs Buy, TCO/ROI/NPV, AWS 과금(On-Demand/PT), FinOps, Kill Switch |
| **Domain 3** | AI Governance and Responsible AI Leadership (AI 거버넌스 및 책임 있는 AI 리더십) | **24%** | 약 20문항 | RAI 8대 원칙, Shadow AI 통제, GDPR/EU AI Act/NIST AI RMF, 데이터 주권/IP/저작권, Model Cards, 3 Lines of Defense |
| **Domain 4** | Business Readiness, Leadership, and AI Transformation (비즈니스 준비도, 리더십 및 AI 전환) | **24%** | 약 21문항 | AWS CAF-AI 6관점, AI 성숙도(L1~L5), 데이터/인재/플랫폼 준비도, ADKAR 변화관리, Center of Excellence(CoE), 리스킬링 |

### AIB-C01 전략·가치 및 거버넌스·전환 통합 프레임워크

아래 두 다이어그램은 시험 전체를 관통하는 비즈니스 전략가의 사고 체계를 요약합니다. 첫 번째 그림은 **기술 리터러시(D1)가 어떻게 전략적 우선순위와 재무적 가치(D2)로 전환되는지**를 보여주며, 두 번째 그림은 **거버넌스 가드레일(D3) 위에서 AWS CAF-AI 기반 조직 전환(D4)이 작동하는 구조**를 보여줍니다.

![AIB-C01 전략 및 가치 프레임워크](./images/01_aib_strategy_value_framework.svg)

![AIB-C01 거버넌스 및 CAF-AI 전환](./images/02_aib_governance_caf_transformation.svg)

---

## 4. 4주 집중 학습 로드맵 (W1 ~ W4)

비즈니스 배경을 가진 수험생이 4주 안에 안정적으로 합격선(700점 이상)에 도달하기 위한 주차별 실행 계획입니다.

| 주차 | 학습 목표 | 핵심 학습 내용 | 실행 및 점검 과제 |
| :--- | :--- | :--- | :--- |
| **Week 1** | **AI 리터러시 및 개념 매핑 (D1)** | • AI/ML/DL/GenAI 및 결정론 vs 확률론 구분<br>• 토큰, 컨텍스트 윈도우, 환각, 데이터 6대 품질 차원<br>• Adaptation Ladder (Prompt→RAG→FT→Pre-train)<br>• Amazon Q, Bedrock, SageMaker, 특화 AI 개념 구분 | • [Domain 1](./domain1.md) 정독 및 서비스 매핑 표 암기<br>• 유스케이스별 "AI 비적용" 사례 5가지 정리<br>• D1 연습문제 30문항 이상 풀이 및 오답 노트 |
| **Week 2** | **AI 전략 및 재무적 가치 창출 (D2)** | • Value vs Feasibility 매트릭스 및 가중 스코어링<br>• PoC 연옥 탈출을 위한 Stage-Gate 기준<br>• Build vs Buy vs Partner 및 TCO/ROI/NPV 계산<br>• On-Demand vs Batch vs Provisioned Throughput<br>• FinOps (Showback/Chargeback) 및 Kill Switch | • [Domain 2](./domain2.md) 정독 (최고 비중 28% 집중 공략)<br>• 콜센터 ROI/Payback 손익계산 예시 직접 검산<br>• 허영 지표(Vanity Metrics) vs 가치 지표 구분 훈련 |
| **Week 3** | **거버넌스 및 조직 전환 리더십 (D3, D4)** | • Responsible AI 원칙, EU AI Act 위험 등급, NIST RMF<br>• Shadow AI 대응, IP/저작권, Zero Data Retention<br>• AWS CAF-AI 6대 관점 및 AI 성숙도 모델(L1~L5)<br>• ADKAR 변화관리, CoE(Hub-and-Spoke), 직무 재설계 | • Domain 3, Domain 4 정독 및 규제 비교표 정리<br>• 3 Lines of Defense 역할 분담 표 숙지<br>• D3·D4 시나리오 문제 집중 풀이 |
| **Week 4** | **실전 모의고사 및 함정 소거 훈련** | • 85문항 / 170분 실전 타임어택 모의고사 2회 이상<br>• 길고 모호한 비즈니스 시나리오에서 핵심 제약조건 추출<br>• 용어사전(Glossary) 전체 회독으로 취약 개념 보완 | • 오답 원인 분류 (기술 편향, 비용 간과, 거버넌스 누락)<br>• 시험 전날 Top 10 함정 체크리스트 최종 점검 |

---

## 5. 실전 시험 Top 10 함정 체크리스트

실제 AIB-C01 유형의 시나리오 문제에서 수험생들이 가장 빈번하게 실수하는 10가지 함정입니다. 보기 선택 전 반드시 아래 질문을 자문해 보세요.

1. **[ ] "생성형 AI 만능주의" 함정:** 단순 계산, 규정 100% 준수 결제 승인, 고정 포맷 데이터 이관처럼 **결정론적 정확성**이 요구되는 문제에서 GenAI를 고르지 않았는가? (정답: Rule-based / RPA / 기존 ML)
2. **[ ] "과잉 커스터마이징(Over-engineering)" 함정:** 사내 최신 정책 문서를 반영해 답변해야 하는 문제에서 **Fine-Tuning**을 고르지 않았는가? (지식 최신성과 출처 인용은 **RAG**가 정답; Fine-Tuning은 말투·형식·도메인 패턴 학습용)
3. **[ ] "PoC 지표 착시" 함정:** 모델 정확도만 높고 비즈니스 ROI·통합 비용·현업 채택 계획이 없는 상태에서 즉시 전사 배포를 선택하지 않았는가? (정답: **Stage-Gate** 검증 및 단위 경제성 확인)
4. **[ ] "Provisioned Throughput 남용" 함정:** 트래픽이 불규칙하거나 초기 파일럿 단계인데 고정 용량 약정(Provisioned Throughput)을 고르지 않았는가? (불규칙·저활용 워크로드는 **On-Demand**, 비동기 대량 처리는 **Batch Inference**)
5. **[ ] "Shadow AI 전면 금지" 함정:** 직원들이 승인되지 않은 외부 챗봇에 사내 데이터를 입력할 때, 단순 "전면 차단 및 징계"만 고르지 않았는가? (정답: **안전한 엔터프라이즈 대안(예: Amazon Q Business / 내부 Bedrock 앱) 제공 + 정책/교육 + DLP 통제**의 병행)
6. **[ ] "퍼블릭 AI 데이터 학습 오해" 함정:** Amazon Bedrock이나 Amazon Q Business 사용 시 고객 데이터가 기반 파운데이션 모델 학습에 재사용된다고 가정하지 않았는가? (AWS 엔터프라이즈 AI 서비스는 고객 데이터를 기본 모델 학습에 사용하지 않음)
7. **[ ] "ACL(접근 제어) 무시 RAG" 함정:** 사내 문서 검색 챗봇을 만들 때 인사·재무 기밀 문서가 일반 직원에게 노출될 위험을 놓치지 않았는가? (정답: 문서 단위 **ACL/권한 상속** 유지)
8. **[ ] "하향식 강제 도입" 함정:** 조직 전환 문제에서 현업 부서(LoB) 참여나 교육·인센티브 없이 IT 부서 단독으로 AI 툴을 배포하는 보기를 고르지 않았는가? (정답: **비즈니스 오너십 + ADKAR 변화관리 + 챔피언 네트워크**)
9. **[ ] "매몰 비용 오류(Sunk Cost Fallacy)" 함정:** 6개월간 개발한 AI 프로젝트의 ROI가 음수이고 개선 여지가 없을 때, "이미 투자했으니 계속 진행"하는 보기를 고르지 않았는가? (정답: **Kill Switch 발동** 후 자본 재배치)
10. **[ ] "허영 지표(Vanity Metrics) 선택" 함정:** 경영진 보고 KPI로 "챗봇 총 대화 건수"나 "프롬프트 실행 횟수"를 고르지 않았는가? (정답: **대조군 대비 비용 절감액, 매출 증대, 처리 시간 단축 등 실질 사업 성과**)

---

## 6. AWS Skill Builder 공식 학습 팁 및 시나리오 독해법

### 공식 리소스 활용 전략
- **Exam Guide (시험 가이드) 정독:** AWS 공식 AIB-C01 Exam Guide에 명시된 각 도메인의 Task Statement(과업 명세)와 Knowledge/Skills 항목을 체크리스트로 활용하세요. 시험 문제는 철저히 Task Statement 단위로 출제됩니다.
- **AWS Skill Builder 학습 경로:** *AWS Skill Builder*의 **AI Business Strategist** 관련 공식 코스(Generative AI for Executives, AWS Cloud Adoption Framework for AI, Responsible AI, AI Value Creation 등)를 수강하면 AWS가 선호하는 공식 용어와 프레임워크 어휘에 익숙해질 수 있습니다.
- **AWS Official Practice Question Set:** 공식 연습 문항을 풀 때는 정답만 확인하지 말고, **나머지 3개 오답 보기가 왜 AWS 전략 프레임워크에서 부적절한지**를 Domain 1~4 관점에서 역추적하세요.

### 85문항 시나리오 지문 4단계 독해법 (170분 활용 전략)

긴 비즈니스 사례가 주어졌을 때 다음 순서로 지문을 분해하면 정답률이 급격히 올라갑니다.

```
[1단계: 주체와 목표 파악]  누가(CFO, PM, LoB 리더, CISO) 무엇을 달성하려 하는가? (비용 절감 / 매출 증대 / 리스크 통제)
[2단계: 핵심 제약조건 추출] 규제 산업인가? 지연시간이 민감한가? 데이터가 최신/실시간인가? 내부 인력이 부족한가?
[3단계: 오답 소거 필터]    코딩/과잉 튜닝/거버넌스 무시/허영 지표/매몰 비용에 해당하는 보기를 먼저 제거
[4단계: 전략적 균형 선택]  비즈니스 가치 + 실현 가능성 + 책임 있는 AI 통제가 모두 조화를 이루는 보기 확정
```

> **핵심 포인트:** 복수 선택(Multiple Response, 예: "Select TWO" 또는 "Select THREE") 문항에서는 **부분 점수가 없습니다.** 서로 보완적인 두 축—예를 들어 **기술/프로세스 통제(예: RAG + ACL)와 조직/거버넌스 통제(예: 교육 + 모니터링)**—이 짝을 이루는 경우가 많으므로 보기의 상호보완성을 점검하세요.

이제 [Domain 1: AI 기초 및 리터러시](./domain1.md)부터 체계적인 학습을 시작해 봅시다.
