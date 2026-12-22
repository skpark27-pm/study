# ✨ Domain 2: 생성형 AI 기초와 AWS GenAI 플랫폼 (24%)

> **LLM은 "지식을 저장한 데이터베이스"가 아니라 "다음 토큰 확률 분포를 계산하는 추론 엔진"이다**  
> **Task 2.1** 생성형 AI 기본 원리 · **Task 2.2** 비즈니스 역량과 한계(환각·비결정성) · **Task 2.3** AWS 생성형 AI 인프라·기술  
> 공식 참조: [Amazon Bedrock Docs](https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html) · [Inference Parameters](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-parameters.html) · [Amazon Nova](https://aws.amazon.com/ai/generative-ai/nova/)

---

## 1. Transformer 추론 원리 & 하이퍼파라미터 제어

<figure class="textbook-figure">
  <img src="./assets/images/03_transformer_inference_params.svg" alt="생성형 AI Transformer 추론 파이프라인 및 하이퍼파라미터 제어 원리" />
  <figcaption><strong>[그림 3]</strong> Tokenization → Embeddings → Self-Attention → Sampling(Temperature/Top-P/Top-K) → Autoregressive Output 전체 추론 과정</figcaption>
</figure>

### 1.1 핵심 구성 요소 4가지

1. **Tokenization (토큰화)**: 텍스트를 모델이 처리할 수 있는 하위 단어(Subword) 정수 ID로 분할합니다. (영어 1토큰 ≈ 4글자, 한국어는 토크나이저에 따라 1~2음절당 1~2토큰). **입력·출력 토큰 수 = API 비용 및 지연시간**과 직결됩니다.
2. **Embeddings (임베딩)**: 토큰이나 문장의 의미를 고차원 실수 벡터로 매핑합니다. `"강아지"`와 `"반려견"`은 철자는 다르지만 벡터 공간에서 매우 가까운 거리에 위치하여 시맨틱 검색(RAG)을 가능하게 합니다.
3. **Transformer & Self-Attention**: 문장 내 모든 토큰을 병렬로 처리하면서, 각 단어가 문맥 내 다른 모든 단어에 얼마나 주의를 기울여야 하는지(Attention Weight) 계산합니다. 기존 RNN/LSTM의 장기 의존성 손실과 순차 병목을 해결했습니다.
4. **Foundation Model (FM) 유형**:
   - **LLM (텍스트-투-텍스트)**: Claude, Amazon Nova Text, Llama, Mistral.
   - **Multimodal Model**: 텍스트·이미지·비디오·문서를 동시 이해/생성 (**Amazon Nova Pro/Lite/Canvas/Reel**, Claude).
   - **Diffusion Model**: 노이즈에서 점진적으로 고해상도 이미지/영상을 생성 (Stability AI, Amazon Nova Canvas).
   - **Embedding Model**: 텍스트/이미지를 벡터로 변환 (Amazon Titan Text Embeddings, Cohere Embed).

### 1.2 추론 파라미터(Inference Parameters) 실전 튜닝 공식

| 파라미터 | 작동 원리 | 낮을 때 (`0.0~0.2`) | 높을 때 (`0.7~1.0`) | AI PM 실무 권장 |
| :--- | :--- | :--- | :--- | :--- |
| **Temperature** | 다음 토큰 확률 분포의 평탄도 조절 | 일관적·결정론적·사실 중심 | 창의적·다양·의외성 증가 | **RAG·SQL·JSON 추출 = `0.0~0.2`**, 마케팅 카피 = `0.7+` |
| **Top-P (Nucleus)** | 누적 확률 합이 $P$가 되는 최소 상위 토큰 풀만 허용 | 상위 핵심 어휘만 보수적 선택 | 넓은 어휘로 표현력 다양화 | Temperature와 **둘 중 하나만** 조절 권장 |
| **Top-K** | 확률 상위 정확히 $K$개 토큰만 후보로 제한 | `K=1` 시 항상 최다 확률(Greedy) | 다양한 단어 후보 허용 | 극단적 엉뚱한 단어(롱테일) 차단용 |
| **Max Tokens** | 모델이 생성할 최대 출력 토큰 수 제한 | 짧은 응답 · 비용/지연 상한 통제 | 긴 리포트·코드 생성 허용 | 출력 토큰이 입력보다 3~5배 비싸므로 적정 상한 필수 |
| **Stop Sequences** | 지정 문자열 등장 시 즉시 생성 중단 | 불필요한 사족·비용 차단 | — | 구조화 출력(`</json>`, `\n\nHuman:`) 종료 제어 |

---

## 2. 생성형 AI의 비즈니스 한계 & 극복 아키텍처

| 한계 (Limitation) | 발생 원인 | 실무·시험 정답 해결 아키텍처 |
| :--- | :--- | :--- |
| **환각 (Hallucination)** | 사실 조회가 아니라 확률적으로 그럴듯한 다음 토큰을 생성하기 때문 | **RAG (Bedrock Knowledge Bases)** + **Temperature 하향** + **Guardrails Contextual Grounding / Automated Reasoning** |
| **지식 단절 (Knowledge Cutoff)** | 사전학습 종료 시점 이후의 최신 뉴스·사내 정책을 알지 못함 | **RAG (실시간 문서 동기화)** 또는 **Bedrock Agents (실시간 외부 API/DB 도구 호출)** |
| **비결정성 (Non-determinism)** | 같은 입력에도 매번 표현이 조금씩 달라짐 | `Temperature = 0`, 구조화 출력(JSON Schema), 결정론적 검증 로직 분리 |
| **컨텍스트 윈도우 & 비용/지연** | 수백 페이지 문서를 매번 통째로 넣으면 비용·TTFT 폭증 및 "Lost in the Middle" 발생 | **RAG 청킹 검색**으로 관련 상위 청크만 주입 + **Prompt Caching** + **시맨틱 캐싱(Valkey)** |
| **지식재산권·저작권·편향** | 웹 크롤링 사전학습 데이터의 저작권·편향 내재 | AWS 저작권 면책 정책 확인 + **Guardrails** + **SageMaker Clarify** 감사 |

---

## 3. AWS 생성형 AI 플랫폼 & 2025–2026 최신 생태계

### 3.1 Amazon Bedrock vs Amazon SageMaker AI vs Amazon Q 선택 기준

| 서비스 | 제어 수준 | 운영 부담 | 최적 실무 시나리오 |
| :--- | :---: | :---: | :--- |
| **Amazon Q Business / Developer** | SaaS 앱 (즉시 사용) | **최저** | 별도 개발 없이 사내 문서 Q&A 비서(Q Business) 또는 개발자 코딩 비서(Q Developer) 즉시 도입 |
| **Amazon Bedrock** | 완전 관리형 API | **낮음** | 서버 관리 없이 Claude·**Amazon Nova**·Llama 등 멀티 FM을 API로 호출하고 **Knowledge Bases(RAG)·Agents·Guardrails**로 엔터프라이즈 GenAI 앱 구축 (**90% 기업의 1순위**) |
| **Amazon SageMaker AI (JumpStart / Unified Studio)** | 풀 커스텀 MLOps | **중~높음** | 오픈웨이트 모델 직접 호스팅, 독자적 커스텀 학습 아키텍처, **HyperPod** 기반 대규모 분산 학습, **Unified Studio**에서 데이터(Glue/Redshift)+ML+Bedrock 통합 협업 |
| **PartyRock (Amazon Bedrock Playground)** | 노코드 샌드박스 | **없음** | AWS 계정 없이도 비개발자·PM이 프롬프트 체이닝 미니 GenAI 앱을 5분 만에 프로토타이핑 |

### 3.2 Bedrock 요금 모델 3종 (AI PM FinOps 필수!)

1. **On-Demand (종량제)**: 입력/출력 토큰 수만큼 과금. 초기 MVP, 변동이 큰 트래픽, 실험 단계에 최적.
2. **Batch Inference (배치 추론)**: 대량의 비실시간 작업(야간 문서 수만 건 요약·분류)을 S3로 일괄 처리하며 **On-Demand 대비 최대 50% 저렴**.
3. **Provisioned Throughput (프로비저닝된 처리량)**: 전용 모델 유닛(MU)을 시간/1개월/6개월 예약. **24/7 대규모 상시 트래픽의 지연 SLA 보장** 및 **커스텀 Fine-Tuning 모델 서빙**에 필수.


---

## 5. 실전 LLM 추론 · 토큰 · 어텐션 & 파인튜닝 전략 심화 (AIF-C01)

### 5.1 Transformer 아키텍처 핵심 4단계 흐름
1. **Tokenization & Embeddings**: 텍스트를 서브워드 토큰(BPE 등, 약 4영문자/1~2한글자 = 1토큰)으로 쪼개고 고차원 의미 벡터로 변환.
2. **Positional Encoding + Self-Attention**: 문장 내 단어 위치 정보와 모든 토큰 쌍의 문맥 연관성(Query·Key·Value 행렬 연산)을 병렬 계산.
3. **Feed-Forward Network & Softmax**: 다음 토큰 후보 어휘 전체에 대한 확률 분포 산출.
4. **Decoding (`temperature`, `top_p`, `top_k`)**: 확률 분포에서 다음 토큰을 1개씩 순차 생성(Auto-regressive).

### 5.2 Fine-Tuning vs Continued Pre-training vs RAG 시험 결정 표
- **프롬프트만 수정 (Prompt Engineering)**: 비용 \$0, 가장 먼저 시도.
- **RAG (Knowledge Bases)**: 최신 사내 문서, 규정, 제품 매뉴얼 반영 + 출처 인용 + 환각 감소.
- **Continued Pre-training (CPT)**: 방대한 **비라벨 도메인 문서**(예: 사내 수만 건의 의료/법률 논문)를 비지도 학습으로 추가 학습해 모델의 도메인 언어 이해력 자체를 높일 때 사용.
- **Instruction Fine-Tuning (SFT)**: 라벨된 `(Prompt, Completion)` 쌍으로 특정 출력 형식·어조·분류 작업 정확도를 높일 때 사용 (**새 사실 지식 주입용 아님!**).
