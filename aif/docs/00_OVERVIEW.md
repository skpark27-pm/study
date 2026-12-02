# 🤖 생성형 AI & 머신러닝 심층 학습 가이드 개요 (AWS AIF-C01 커리큘럼 로드맵)

> **단순 용어 암기를 넘어, AI PM·기획자·엔지니어가 LLM 추론 원리 · RAG vs 파인튜닝 의사결정 · LLM 평가(Evals) · 책임 있는 AI · AI 보안을 실무 깊이로 마스터하기 위한 단행본 교재 개요**  
> **5대 핵심 영역 심층 교재** · **텍스트 선택 가능 인라인 SVG 도해 8종** · **실전 프롬프트/RAG/Guardrails 랩** · **200문항 시나리오 CBT** · **하단 AWS AIF-C01 자격증 연계**

---

## 1. 왜 생성형 AI & ML 아키텍처를 체계적으로 공부해야 하는가?

AI 제품이 PoC(개념 검증)를 넘어 프로덕션으로 나아갈 때, PM과 아키텍트는 매일 다음 4가지 의사결정에 직면합니다:

1. **커스터마이징 전략 선택**: *"프롬프트로 끝낼까? RAG(Knowledge Bases)를 붙일까? Fine-Tuning(LoRA)을 해야 할까?"* — 잘못 고르면 6개월과 수억 원이 낭비됩니다.
2. **품질과 환각의 정량 평가(Evals)**: *"이 모델이 이전 버전보다 나아졌는지 어떻게 증명할까?"* — ROUGE/BLEU/BERTScore부터 **LLM-as-a-Judge**·인간 평가까지 평가 파이프라인을 설계할 수 있어야 합니다.
3. **책임 있는 AI와 보안 가드레일**: 프롬프트 인젝션·탈옥·PII 유출·편향(Bias)·드리프트(Drift)를 **Bedrock Guardrails(Automated Reasoning 포함)**, **SageMaker Clarify**, **Amazon A2I**로 사전 차단해야 합니다.
4. **단행본 교재형 구성 & 원클릭 PDF 출력**: 상단 5개 도메인 교재와 대백과 용어사전은 한 권의 생성형 AI 실무 단행본으로 구성되어 있으며, 우측 상단 **`🖨️ 전체 교재 PDF`** 버튼으로 언제든 PDF로 소장할 수 있습니다. (모든 도해는 텍스트 드래그·복사·검색이 가능합니다.)

<figure class="textbook-figure">
  <img src="./assets/images/01_aif_c01_curriculum_map.svg" alt="AWS AI Practitioner AIF-C01 5대 도메인 및 학습 로드맵" />
  <figcaption><strong>[그림 1]</strong> AWS Certified AI Practitioner (AIF-C01 v1.4) 5대 학습 영역 비중과 5가지 공식 문항 유형(단일·복수·순서·매칭·사례연구) 구조</figcaption>
</figure>

---

## 2. 5대 핵심 학습 영역 커리큘럼 지도 (Master Curriculum Map)

| 영역 | 핵심 학습 주제 | 실무·AI PM 핵심 역량 | 공식 비중 |
| :--- | :--- | :--- | :---: |
| **Domain 1. AI & ML 기초** | 지도/비지도/자기지도/강화학습(RLHF), 과적합·과소적합, 분류(Precision/Recall/F1/AUC)·회귀(RMSE/MAE) 지표, ML 수명주기, AWS 3계층 AI/ML 서비스 | 전통 ML vs 생성형 AI 적합성 판단, 비즈니스 목표에 맞는 평가지표 선정 | **20%** |
| **Domain 2. 생성형 AI 기초** | 토큰·임베딩·Transformer Self-Attention, Context Window, 추론 파라미터(Temperature/Top-P/Top-K), 환각·한계, Bedrock · Amazon Nova · Amazon Q · SageMaker Unified Studio | LLM 동작 원리와 비용·지연 구조 이해, AWS 생성형 AI 스택 설계 | **24%** |
| **Domain 3. FM 응용 (최다)** | 프롬프트 엔지니어링(Zero/Few-shot, CoT, Chaining), 커스터마이징 사다리(Prompt → RAG → Fine-Tuning/LoRA → CPT), RAG 청킹·벡터 DB, 모델 평가(ROUGE/BLEU/BERTScore/LLM-as-a-Judge) | **가장 중요한 실무 영역**: RAG 청킹 전략, 파인튜닝 ROI 판단, Evals 설계 | **28%** |
| **Domain 4. 책임 있는 AI** | AWS Responsible AI 8대 차원(공정성·설명가능성·안전성·제어가능성·진실성·투명성 등)과 트레이드오프, SageMaker Clarify(SHAP), Model Cards vs AI Service Cards, Amazon A2I(HITL) | 편향·설명가능성 감사, 인간 감독(HITL) 루프 설계, 투명성 문서화 | **14%** |
| **Domain 5. AI 보안 & 거버넌스** | AI 공동 책임 모델, 프롬프트 인젝션·탈옥·데이터 중독 방어, Bedrock Guardrails(Contextual Grounding & Automated Reasoning), PrivateLink/KMS/Invocation Logs, Audit Manager · ISO 42001 · NIST AI RMF | 고객 데이터 프라이버시 보장, 멀티테넌트 격리, 규제 감사 증적 자동화 | **14%** |

---

## 3. 실무 중심 3주 집중 학습 로드맵

| 주차 | 학습 목표 | 추천 학습 동선 |
| :---: | :--- | :--- |
| **1주차** | **ML 기초 + Transformer 추론 & AWS AI 서비스 지도** | `📖 대백과 용어사전` + `🧠 D1: AI & ML 기초` + `✨ D2: 생성형 AI 기초` → D1·D2 CBT 각 40문항 |
| **2주차** | **프롬프트 · RAG vs 파인튜닝 · LLM 평가(Evals) 완전 정복** | `🚀 D3: FM 응용 (28%)` 정독 + 그림 4·5 완벽 이해 → D3 CBT 40문항 |
| **3주차** | **책임 있는 AI · AI 보안 거버넌스 & 실전 65문항 모의고사** | `⚖️ D4: 책임 있는 AI` + `🛡️ D5: AI 보안·거버넌스` → **65문항 90분 실전 모의고사** 3회 80%+ 달성 |

---

## 4. (선택 목표) AWS Certified AI Practitioner (`AIF-C01`) 공식 자격증 안내

생성형 AI 실무 원리를 체계적으로 학습한 뒤 공신력 있는 글로벌 인증으로 검증하고 싶다면 **AWS Certified AI Practitioner (`AIF-C01`)** 취득으로 바로 연결할 수 있습니다.

| 항목 | 공식 기준 (AWS Exam Guide v1.4) |
| :--- | :--- |
| **시험 코드 / 등급** | **`AIF-C01`** — Foundational (비개발자·AI PM·엔지니어 모두 응시 가능한 가장 대중적인 AI 공인 자격) |
| **문항 수 & 시간** | 총 **65문항** (채점 **50문항** + 비채점 **15문항**) · **90분** (비영어권 ESL +30분 사전 신청 가능 → 120분) |
| **5가지 공식 문항 유형** | 단일 선택(MC) · 복수 선택(MR) · **순서 배열(Ordering, 3~5단계)** · **매칭(Matching, 3~7항목)** · **사례 연구(Case Study)** |
| **합격 기준 / 응시료** | **700 / 1,000점** (Scaled Score 100~1,000) · **\$100 USD** (부가세 별도) · 유효기간 **3년** |
| **공식 안내 링크** | [AWS AIF-C01 공식 페이지](https://aws.amazon.com/certification/certified-ai-practitioner/) · [공식 시험 가이드 v1.4 PDF](https://d1.awsstatic.com/training-and-certification/docs-ai-practitioner/AWS-Certified-AI-Practitioner_Exam-Guide.pdf) · [시험 등록](https://aws.amazon.com/certification/exams/) |
