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


---

## 6. Transformer 추론 엔진 내부 해부: Prefill vs Decode · KV Cache · 양자화

생성형 AI 제품의 지연시간(Latency)과 토큰 비용을 설계할 때, AI PM과 아키텍트는 LLM이 두 개의 완전히 다른 계산 단계로 작동한다는 사실을 이해해야 합니다.

### 6.1 Prefill (입력 처리) vs Decode (토큰 생성) 단계 비교

| 구분 | Prefill 단계 | Decode 단계 |
| :--- | :--- | :--- |
| **수행 작업** | 사용자 입력(시스템 프롬프트 + RAG 청크 + 질문) 전체를 한 번에 **병렬** 처리해 KV Cache 생성 | 이전 토큰까지 반영된 KV Cache를 참조하며 다음 토큰을 **1개씩 순차** 생성 (Autoregressive) |
| **병목 자원** | **Compute-Bound** (GPU 연산량 FLOPs가 병목) | **Memory-Bandwidth-Bound** (거대 가중치·KV Cache를 VRAM에서 읽는 대역폭이 병목) |
| **체감 지연 지표** | **TTFT (Time To First Token)** — 첫 글자가 화면에 뜨기까지의 대기 시간 | **TPOT (Time Per Output Token)** / **ITL** — 글자가 스트리밍되는 속도 |
| **최적화 전략** | **Prompt Caching**, RAG 청크 수 축소(Top-5), 불필요한 예시 제거 | **Speculative Decoding**, **양자화(INT8/INT4)**, `maxTokens` 상한 제한, 경량 모델 라우팅 |

> **비용 계산 실무 팁**: 대부분의 파운데이션 모델(Amazon Nova, Anthropic Claude 등)은 **출력 토큰 단가가 입력 토큰 단가보다 3~5배 비쌉니다.** 따라서 `maxTokens` 제한을 걸지 않고 모델이 장황하게 부연 설명을 생성하도록 두면, 지연시간(Decode 병목)과 API 청구 금액이 동시에 폭발합니다.

### 6.2 양자화(Quantization) · 모델 증류(Distillation) · Speculative Decoding

1. **Quantization (양자화)**: 모델 가중치 표현을 `FP16`(16비트) → `INT8`(8비트) 또는 `INT4`(4비트)로 낮춰 VRAM 점유율과 메모리 대역폭 병목을 줄입니다. 메모리 읽기량이 절반~4분의 1로 줄어들어 **Decode 속도가 크게 빨라지지만**, 정교한 코딩·수학 추론에서는 품질 하락 여부를 Evals로 검증해야 합니다.
2. **Model Distillation (지식 증류)**: Amazon Bedrock Model Distillation을 통해 대형 교사 모델(Teacher: 예: Nova Pro / Claude Sonnet)의 고품질 추론 결과를 합성 데이터셋으로 생성하고, 소형 학생 모델(Student: 예: Nova Micro / Lite)을 미세조정해 **대형 모델급 정확도와 경량 모델급 비용·속도**를 동시에 달성합니다.
3. **Speculative Decoding**: 작은 초안 모델이 연속 4~5개 토큰을 빠르게 예측하면 대형 모델이 한 번의 병렬 연산으로 검증해 수락/거절함으로써, **원본 모델의 수학적 출력 분포를 100% 보존**하면서 생성 속도를 2~3배 가속합니다.

---

## 7. Amazon Bedrock Boto3 실전 Lab: Streaming · Prompt Caching · Batch Inference

### 7.1 `converse_stream` + Prompt Caching 실전 패턴

긴 사내 규정(2,000+ 토큰)을 매 질문마다 System Prompt에 포함해야 할 때 `cachePoint` 를 사용하면 반복 입력 토큰 과금과 TTFT를 획기적으로 줄일 수 있습니다.

```python
import boto3

bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")

LONG_POLICY_DOC = """
[전사 경비 처리 및 보안 감사 표준 규정 v4.2 - 2026]
... (최소 1,024 토큰 이상의 정적 규정 문서 본문) ...
"""

# 1. 정적 긴 문서는 반드시 메시지/시스템 맨 앞에 두고 cachePoint 배치!
#    동적 사용자 질문은 항상 cachePoint 뒤에 위치시켜 캐시 히트율 극대화
stream_resp = bedrock.converse_stream(
    modelId="us.anthropic.claude-3-5-sonnet-20241022-v2:0",  # Cross-Region Inference Profile
    system=[
        {"text": LONG_POLICY_DOC},
        {"cachePoint": {"type": "default"}},
    ],
    messages=[
        {
            "role": "user",
            "content": [{"text": "해외 출장 시 숙박비 상한 예외 승인 절차를 3줄로 요약해줘."}],
        }
    ],
    inferenceConfig={
        "temperature": 0.0,
        "maxTokens": 400,
        "stopSequences": ["</answer>"],
    },
)

for event in stream_resp["stream"]:
    if "contentBlockDelta" in event:
        print(event["contentBlockDelta"]["delta"].get("text", ""), end="", flush=True)
    elif "metadata" in event:
        usage = event["metadata"]["usage"]
        print(
            f"\n[Tokens] in={usage['inputTokens']}, "
            f"cache_read={usage.get('cacheReadInputTokens', 0)}, "
            f"out={usage['outputTokens']}"
        )
```

### 7.2 비실시간 대량 처리 비용 50% 절감: Batch Inference Job

실시간 응답이 필요 없는 수십만 건의 리뷰 감성 태깅·야간 문서 요약·합성 데이터 생성 작업은 S3 JSONL 파일을 입력으로 지정해 **Batch Inference** 로 실행합니다.

```python
import boto3

bedrock_mgmt = boto3.client("bedrock", region_name="us-east-1")

job = bedrock_mgmt.create_model_invocation_job(
    jobName="nightly-support-ticket-summary-20261222",
    roleArn="arn:aws:iam::111122223333:role/BedrockBatchExecutionRole",
    modelId="amazon.nova-lite-v1:0",
    inputDataConfig={
        "s3InputDataConfig": {
            "s3Uri": "s3://corp-ai-batch-input/tickets/2026-12-22/requests.jsonl"
        }
    },
    outputDataConfig={
        "s3OutputDataConfig": {
            "s3Uri": "s3://corp-ai-batch-output/tickets/2026-12-22/"
        }
    },
    timeoutDurationInHours=24,
)
print("Batch Job ARN:", job["jobArn"])
```

---

## 8. Bedrock 요금·처리량 모델 & Cross-Region Inference (CRIS) 아키텍처

| 옵션 | 과금 구조 | 지연/처리량 SLA | 커스텀(Fine-Tuned) 모델 지원 | 최적 시나리오 |
| :--- | :--- | :--- | :---: | :--- |
| **On-Demand** | 입력/출력 1,000토큰당 종량제 | Best-Effort (피크 시 429 가능) | ❌ (일부 미지원) | 초기 MVP, 변동폭이 큰 웹/모바일 트래픽 |
| **Cross-Region Inference (CRIS)** | 소스 리전 On-Demand와 동일 단가 | **권역 내 다중 리전 유휴 용량 자동 버스트** | ❌ | 글로벌/권역 트래픽 스파이크 방어 및 429 스로틀링 해소 |
| **Provisioned Throughput** | 전용 **Model Units (MU)** 시간당/기간 약정 | **전용 대역폭 + P95 초저지연 SLA 보장** | **✅ 필수** | 24/7 대규모 상시 프로덕션, 파인튜닝/CPT 모델 호스팅 |
| **Batch Inference** | On-Demand 대비 **최대 50% 할인** | 비동기 (SLA 최대 24시간) | ❌ | 야간 로그 분류, 대용량 문서 요약, 오프라인 Evals 데이터 생성 |

> **모델 라우팅 (Model Routing / Cascading) FinOps 전략**: 모든 질의를 최고가 모델(`Claude Sonnet / Nova Premier`)로 보내지 마세요. 입력 의도를 1차 경량 모델(`Amazon Nova Micro` 또는 Bedrock Prompt Router)로 분류해 단순 FAQ/요약(70% 트래픽)은 초저가 모델로 처리하고, 고난도 추론·코딩(30%)만 플래그십 모델로 라우팅하면 품질 저하 없이 월간 토큰 비용을 **60~75% 절감**할 수 있습니다.

---

## 9. Domain 2 트러블슈팅 플레이북 & AIF-C01 고난도 함정

### 9.1 생성형 AI 추론 트러블슈팅 플레이북

| 장애 / 품질 이상 | 원인 분석 | 점검 항목 | 해결 전략 |
| :--- | :--- | :--- | :--- |
| **JSON 출력이 중간에 끊겨 파싱 에러 발생** | `maxTokens` 부족 또는 장황한 서론 출력 | `stopReason == "max_tokens"` 여부 확인 | `maxTokens` 상향, System Prompt로 서론 금지 + **Tool Use / Structured Output** 강제 |
| **동일 질문에 SQL 문법이 계속 다르게 나옴** | `temperature` 가 높게(`0.7+`) 설정됨 | `inferenceConfig` 확인 | 코드·SQL·분류·RAG 태스크는 `temperature = 0.0` 으로 결정론적 제어 |
| **긴 컨텍스트 중간에 넣은 핵심 조항을 모델이 무시** | **Lost in the Middle** 현상 (LLM이 문서 처음과 끝만 집중) | 컨텍스트 내 핵심 근거 위치 점검 | 100K 토큰 통째 주입 대신 **RAG(청킹 + Reranking Top-5)** 로 핵심만 주입; 중요 지시는 맨 앞/맨 뒤에 배치 |
| **피크 시간대 `ThrottlingException (429)` 급증** | 단일 리전 On-Demand RPM/TPM 쿼터 초과 | CloudWatch `InvocationThrottles` 메트릭 | **Cross-Region Inference Profile** 전환, Exponential Backoff + Jitter 재시도, 상시 고트래픽은 **Provisioned Throughput** 전환 |
| **Prompt Caching 비용 할인이 적용되지 않음** | 동적 변수(날짜/사용자 ID)가 `cachePoint` 앞에 위치 | API `cacheReadInputTokens` 값 확인 (`0`인지) | 정적 시스템 프롬프트·문서를 맨 앞에 고정하고, 동적 사용자 입력은 반드시 `cachePoint` 뒤에 배치 |

### 9.2 AIF-C01 Domain 2 시험 핵심 함정

1. **함정 1 — "`temperature=0` 이면 100% 모든 출력이 수학적으로 동일하게 보장된다"**:
   - `temperature=0` 은 사실상 Greedy Decoding에 가까워지지만, 분산 GPU 부동소수점 연산 순서 및 MoE 라우팅 미세 차이로 극소수의 비결정성이 남을 수 있습니다. 그럼에도 **가장 결정론적인 출력을 원할 때의 정답은 `temperature=0` (및 `top_k=1`)** 입니다.
2. **함정 2 — "`temperature` 와 `top_p` 를 동시에 최대로 올리면 모델 정확도가 올라간다"**:
   - 둘 다 출력 다양성(무작위성)을 높이는 파라미터이므로 동시에 높이면 환각과 횡설수설이 폭발합니다. AWS 공식 가이드는 **둘 중 하나만 조절**할 것을 권장합니다.
3. **함정 3 — "기반 FM이 2024년 지식까지만 알고 있어 2026년 사내 신제품을 모를 때 Instruction Fine-Tuning을 고른다"**:
   - 최신 사실 지식 주입 및 지식 단절(Knowledge Cutoff) 해결은 **RAG(Bedrock Knowledge Bases)** 또는 **실시간 Tool 호출(Bedrock Agents)** 이 정답입니다. Fine-Tuning은 어조·형식·작업 패턴 학습용입니다.
4. **함정 4 — "대규모 야간 배치 문서 요약에 Provisioned Throughput을 예약한다"**:
   - 야간 2시간만 돌고 22시간 노는 배치 작업에 시간당 약정(Provisioned Throughput)을 사면 엄청난 낭비입니다. 비실시간 대량 작업은 **50% 저렴한 Batch Inference** 가 정답입니다.
5. **함정 5 — "사내 비개발자 500명에게 즉시 쓸 수 있는 문서 Q&A 비서를 만들어 주려 할 때 SageMaker JumpStart를 고른다"**:
   - 즉시 사용 가능한 엔터프라이즈 사내 AI 비서 SaaS는 **Amazon Q Business**, 개발자 IDE 코딩 비서는 **Amazon Q Developer**, 노코드 프롬프트 실험 샌드박스는 **PartyRock** 입니다.


---

## 10. 실전 엔드투엔드 아키텍처 케이스 스터디: 멀티 모델 라우팅 & FinOps 거버넌스

### 10.1 시나리오 요구사항
- **트래픽 패턴**: 월간 3,000만 건의 고객 문의가 유입되며, 이 중 65%는 단순 FAQ/인사말, 25%는 주문·배송 요약, 10%는 복잡한 약관 해석 및 다단계 추론이 필요함.
- **성능 & 비용 목표**: 첫 토큰 지연(**TTFT**)은 1.2초 이내여야 하며, 모든 요청을 최상위 플래그십 모델(`Claude Sonnet / Nova Pro`)로 호출할 때 대비 월간 LLM 추론 비용을 **60% 이상 절감**해야 함.
- **야간 배치**: 매일 자정 전일 상담 로그 10만 건의 감성·주제 분류 보고서를 생성해야 함.

### 10.2 아키텍트 정답 조합 & FinOps 비용 시뮬레이션

| 파이프라인 단계 | 채택 기술 / 패턴 | 비용 및 지연시간 절감 원리 |
| :--- | :--- | :--- |
| **1. 시맨틱 캐시 계층** | **Amazon ElastiCache (Valkey)** Vector Search | 자주 반복되는 FAQ 상위 25% 질의를 임베딩 유사도 `>= 0.96` 으로 즉시 캐시 응답 → **LLM 토큰 비용 \$0, 지연 < 20ms** |
| **2. 지능형 프롬프트 라우터** | **Amazon Bedrock Intelligent Prompt Routing** (또는 경량 분류기 `Nova Micro`) | 질의 복잡도를 판별해 단순 요약·분류는 **초저가 경량 모델(`Nova Micro/Lite`)**, 고난도 추론만 **고성능 모델(`Claude Sonnet/Nova Pro`)** 로 라우팅 |
| **3. 시스템 프롬프트 캐싱** | **Bedrock Prompt Caching (`cachePoint`)** | 공통 시스템 지시문 + 사내 핵심 정책 프리픽스(2,500토큰)를 캐싱해 **입력 토큰 단가 최대 90% 절감 및 TTFT 단축** |
| **4. 피크 스로틀링 방어** | **Cross-Region Inference (CRIS)** + **Provisioned Throughput** | 상시 베이스라인 트래픽은 전용 MU 예약으로 초저지연 SLA 보장, 돌발 피크는 CRIS 권역 버스트로 `429` 오류 방어 |
| **5. 야간 10만 건 배치** | **Amazon Bedrock Batch Inference** (S3 JSONL) | 실시간성이 불필요한 자정 로그 분석을 Batch API로 전환해 **On-Demand 대비 50% 비용 절감** |

### 10.3 AIF-C01 Domain 2 실전 점검 체크리스트 (Self-Check)

- [ ] **Prefill(TTFT 결정, Compute-bound)** 과 **Decode(TPOT 결정, Memory-Bandwidth-bound)** 단계의 병목 차이를 설명할 수 있는가?
- [ ] **`temperature` · `top_p` · `top_k` · `maxTokens` · `stopSequences`** 의 역할과 RAG/코드용 권장값(`temperature=0.0~0.2`)을 정확히 구분하는가?
- [ ] **On-Demand / Cross-Region Inference / Provisioned Throughput / Batch Inference** 중 시나리오별 최적 요금제를 고를 수 있는가?
- [ ] **Prompt Caching** 에서 동적 변수가 `cachePoint` 앞에 오면 캐시 히트가 깨진다는 실전 함정을 기억하고 있는가?


### 10.4 Amazon Bedrock 모델 패밀리 & AWS CLI 운영 검증 스니펫

| 모델 목적 | 추천 모델 / 서비스 | 선택 이유 (지연·비용·역량) |
| :--- | :--- | :--- |
| **초고속 대량 분류 · 추출 · 라우팅** | **Amazon Nova Micro** / Claude Haiku | 텍스트 전용 초저지연·초저비용, 128K 컨텍스트 지원 |
| **멀티모달 문서·이미지·영상 이해** | **Amazon Nova Lite / Pro** / Claude Sonnet | 단일 API로 PDF 차트·이미지·비디오 프레임 동시 분석 |
| **복잡한 코드 아키텍처 · 에이전트 추론** | **Claude Sonnet / Opus** / Nova Premier | 다단계 Tool Use, 정교한 코드 생성 및 장문 지시 준수 |
| **고해상도 이미지 · 마케팅 영상 생성** | **Amazon Nova Canvas / Reel** | 브랜드 워터마킹 내장 + AWS 저작권 면책 정책 연계 |
| **고정밀 다국어 시맨틱 임베딩** | **Amazon Titan Text Embeddings V2** / Cohere Embed v3 | 256~1,024차원 유연 축소(Matryoshka)로 벡터 DB 스토리지 비용 절감 |

```bash
# 리전 내 사용 가능한 Cross-Region Inference Profile 목록 확인
aws bedrock list-inference-profiles --type-equals SYSTEM_DEFINED \
  --query "inferenceProfileSummaries[?contains(inferenceProfileId,'nova')].[inferenceProfileId,status]" \
  --output table
```

---

## 11. Context Window 물리학 (RoPE · Attention Sink · Lost-in-the-Middle) & Long-Context vs RAG 경제성

최신 파운데이션 모델들이 128K~1M 이상의 초대형 Context Window를 지원하면서 "이제 RAG 없이 모든 문서를 프롬프트에 통째로 넣으면 되는 것 아닌가?"라는 질문이 자주 등장합니다. 하지만 물리적 연산 구조와 어텐션 역학을 이해하면 왜 **Long-Context와 RAG가 상호 보완 관계**인지 명확해집니다.

### 11.1 Context Window 내부 메커니즘과 3대 물리적 한계

1. **RoPE (Rotary Position Embedding) 외삽 한계**: 대부분의 현대 LLM(Llama, Nova, Qwen 등)은 토큰의 절대 좌표 대신 **상대적 거리(회전 각도)** 를 인코딩하는 RoPE를 사용합니다. 학습 시 보지 못한 길이까지 컨텍스트를 무리하게 확장하면 회전 주파수 위상이 겹쳐 원거리 토큰 간 구분 능력이 급격히 저하됩니다.
2. **Attention Sink & U자형 회수 곡선 (`Lost-in-the-Middle`)**: Softmax 어텐션 합이 항상 1이 되어야 하는 구조적 특성 때문에, 모델은 초기 몇 개 토큰(System Prompt 시작부)에 불필요한 어텐션 확률을 버리는 **Attention Sink** 현상을 보입니다. 그 결과 프롬프트의 **맨 앞(Primacy)** 과 **맨 뒤(Recency)** 정보는 90%+ 정확도로 회수되지만, **중간(Middle 30%~70% 구간)** 에 삽입된 핵심 근거는 누락되는 **Lost-in-the-Middle** 현상이 발생합니다.
3. **Context Rot (문맥 부패) & 2차 복잡도($O(N^2)$) 비용**: 입력 길이가 $N$ 배 증가하면 Prefill 단계의 Self-Attention 연산량은 $O(N^2)$ 에 가깝게 폭증하고 KV Cache VRAM 점유율도 선형 비례해 커집니다. 게다가 무관한 노이즈 문단이 많을수록 모델의 추론 정확도는 반비례해 떨어집니다.

### 11.2 Long-Context 일괄 입력 vs RAG + Prompt Caching 경제성 비교

| 아키텍처 기준 | Long-Context 통째 입력 (100K 토큰 매번 전송) | RAG (Top-5 청크 2,500 토큰 추출) | Long-Context + **Prompt Caching** |
| :--- | :--- | :--- | :--- |
| **토큰 비용 (월 100만 질의)** | 매우 높음 (매 질의마다 100K 입력 과금) | **매우 낮음** (약 2.5K 토큰만 입력 → ~97% 절감) | **중간~낮음** (캐시 히트 시 입력 토큰 단가 최대 90% 할인) |
| **TTFT (첫 토큰 지연)** | 느림 (매번 100K Prefill 연산 수행) | **매우 빠름** (벡터 검색 수십ms + 2.5K Prefill) | **빠름** (캐시 적중 시 Prefill 연산 스킵) |
| **최신 데이터 반영 & 권한(ACL)** | 새 문서 추가 시 프롬프트 재구성 필요 | **실시간 증분 동기화 + 메타데이터 ACL 필터링 최적** | 캐시 TTL(예: 5분) 내 고정 매뉴얼/코드베이스 분석에 최적 |
| **최적 유스케이스** | 단일 계약서 1권 정밀 대조, 단일 코드 리포지토리 전체 리뷰 | 수만 건 사내 위키·정책·고객 FAQ 질의응답 | 고정된 대규모 시스템 지침/도구 정의/단일 대형 문서를 다수 사용자가 반복 질의 |

> **아키텍트 설계 결론**: 수백~수천 개 문서 중 필요한 몇 개만 찾아야 하는 엔터프라이즈 지식 검색은 **RAG**, 단일 긴 문서의 전체 맥락을 한 번에 대조해야 할 때는 **Long-Context + Prompt Caching** 이 정석입니다.

---

## 12. Amazon Nova 전체 패밀리 & Bedrock Custom Model Import 아키텍처

AWS는 자체 개발 파운데이션 모델군인 **Amazon Nova** 패밀리를 통해 텍스트·멀티모달 이해부터 이미지·비디오·실시간 음성 생성까지 단일 Bedrock 생태계 안에서 초저지연·초저비용으로 제공합니다.

### 12.1 Amazon Nova 7대 모델 라인업 정밀 비교

| 모델명 | 모달리티 (Input → Output) | 핵심 강점 및 설계 포지션 | 실무 최적 적용 사례 |
| :--- | :--- | :--- | :--- |
| **Amazon Nova Micro** | Text → Text | **초저지연·초저비용** 경량 모델 (128K 컨텍스트) | 의도 분류, 라우팅, 감정 태깅, 간단한 텍스트 추출 |
| **Amazon Nova Lite** | Text, Image, Video → Text | 멀티모달 입력을 매우 낮은 단가로 고속 처리 (300K) | 영수증/차트 이미지 OCR 이해, 짧은 영상 내용 요약 |
| **Amazon Nova Pro** | Text, Image, Video → Text | 정확도·속도·비용의 황금 균형 (복잡한 에이전트/RAG 최적) | 멀티스텝 Tool Use, RAG 종합 답변, 문서-이미지 복합 추론 |
| **Amazon Nova Premier** | Text, Image, Video → Text | 최고 난이도 추론 및 **Model Distillation 교사(Teacher) 모델** | 복잡 코딩, 장문 계획 수립, Nova Micro/Lite 증류 데이터 생성 |
| **Amazon Nova Canvas** | Text, Image → Image | 고해상도 이미지 생성, 인페인팅/아웃페인팅, 색상 가이드 | 마케팅 배너, 이커머스 상품 배경 합성 (비가시성 워터마크 내장) |
| **Amazon Nova Reel** | Text, Image → Video | 카메라 모션 제어(줌/팬/트래킹)가 가능한 숏폼 비디오 생성 | SNS/제품 홍보 숏폼 영상 자동 제작 (워터마크 내장) |
| **Amazon Nova Sonic** | Speech ↔ Speech (양방향 스트리밍) | STT→LLM→TTS 3단계 직렬 지연을 없앤 **네이티브 실시간 음성 모델** | AI 고객센터 실시간 음성 상담원 (말 끊기/Barge-in, 억양 인식) |

### 12.2 Amazon Bedrock Custom Model Import (Safetensors S3 임포트) 실전 워크플로우

기업이 오픈 웨이트 모델(Meta Llama, Mistral, Qwen 등)을 자체 GPU나 SageMaker Trainium2에서 파인튜닝한 뒤, 별도 추론 EC2 플릿을 운영하지 않고 **Bedrock의 서버리스 API·Guardrails·CloudWatch·Zero-Retention 보안**을 그대로 쓰고 싶을 때 **Custom Model Import** 를 사용합니다.

```python
import boto3

bedrock = boto3.client("bedrock", region_name="us-east-1")

# 1. S3에 저장된 파인튜닝 완료 가중치(.safetensors + config.json + tokenizer)를 Bedrock으로 임포트
import_resp = bedrock.create_model_import_job(
    jobName="import-kor-finance-llama3-8b",
    importedModelName="kor-finance-llama3-8b-v1",
    roleArn="arn:aws:iam::111122223333:role/BedrockModelImportRole",
    modelDataSource={
        "s3DataSource": {
            "s3Uri": "s3://corp-custom-models/llama3-8b-sft-merged/"
        }
    },
    importedModelKmsKeyId="arn:aws:kms:us-east-1:111122223333:key/abcd-1234",
)
print("Import Job ARN:", import_resp["jobArn"])
```

- **임포트 vs Bedrock 내장 파인튜닝 구분**:
  - **Bedrock Custom Model Fine-Tuning**: S3에 **JSONL 학습 데이터**만 올리면 Bedrock이 호스팅 모델을 대신 학습해 줌(Provisioned Throughput 구매 필요).
  - **Bedrock Custom Model Import**: 이미 외부/SageMaker에서 학습이 끝난 **완성된 가중치 파일(`.safetensors`)** 을 Bedrock 서버리스 런타임으로 가져와 온디맨드(CMU, Custom Model Unit) 단위로 호출함.

---

## 13. Bedrock TPM/RPM Throttling 대응 실전 Lab (CRIS + Exponential Backoff + Provisioned Throughput)

프로덕션 GenAI 서비스가 대규모 트래픽을 만났을 때 가장 흔히 마주치는 장애는 **`ThrottlingException (HTTP 429)`** 입니다. Bedrock의 할당량 엔진(Token Bucket)을 이해하고 3단계 방어선을 코드로 구현해야 합니다.

### 13.1 Bedrock Token Bucket & 스로틀링 3대 원인

1. **RPM(Requests Per Minute) / TPM(Tokens Per Minute) 버킷 고갈**: Bedrock은 입력 토큰과 출력 토큰(일부 모델은 `max_tokens` 사전 예약치 포함)을 분당 버킷에서 차감합니다.
2. **`max_tokens` 과다 설정의 함정**: 실제 응답이 300토큰이어도 요청에 `max_tokens=4096` 을 넣으면 스로틀링 계산기가 4,096토큰을 미리 예약해 동시 처리량이 1/10로 급감할 수 있습니다.
3. **단일 리전 용량 피크**: 특정 시간대(예: 오전 9시 출근 시간)에 단일 리전의 온디맨드 풀이 포화됩니다.

### 13.2 3단계 스로틀링 방어 코드 & Auto-Scaling 패턴

```python
import time
import random
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

# 1단계: Botocore Adaptive Retry + Cross-Region Inference Profile (CRIS) 사용
retry_config = Config(
    retries={"max_attempts": 5, "mode": "adaptive"}  # 클라이언트 측 Token Bucket 기반 자동 재시도
)
brt = boto3.client("bedrock-runtime", region_name="ap-northeast-2", config=retry_config)

def invoke_with_cris_and_fallback(prompt_text: str):
    # apac.* Cross-Region Inference Profile ID 사용 시 서울/도쿄/싱가포르 등 리전 풀 자동 분산
    primary_model = "apac.amazon.nova-pro-v1:0"
    fallback_model = "apac.amazon.nova-lite-v1:0"

    for model_id in [primary_model, fallback_model]:
        for attempt in range(4):
            try:
                resp = brt.converse(
                    modelId=model_id,
                    messages=[{"role": "user", "content": [{"text": prompt_text}]}],
                    inferenceConfig={
                        "maxTokens": 800,       # 작업에 꼭 필요한 상한선으로 타이트하게 설정!
                        "temperature": 0.2,
                    },
                )
                return resp["output"]["message"]["content"][0]["text"]
            except ClientError as e:
                code = e.response["Error"]["Code"]
                if code == "ThrottlingException":
                    # 2단계: Full Jitter Exponential Backoff (Thundering Herd 방지)
                    sleep_sec = min(16.0, (2 ** attempt)) * random.uniform(0.5, 1.0)
                    time.sleep(sleep_sec)
                else:
                    raise
    raise RuntimeError("Primary & Fallback Inference Profile 모두 일시적 용량 초과")
```

- **3단계: Provisioned Throughput + Application Auto Scaling (초대규모 예측 트래픽)**:
  - 고정 SLA(예: 분당 50만 토큰 보장)나 커스텀 파인튜닝 모델 서빙이 필요하면 **Model Unit(MU)** 단위로 Provisioned Throughput을 예약합니다.
  - 예측 가능한 트래픽 파동이 있다면 `No-Commitment`(약정 없음) 단기 예약이나 **Application Auto Scaling** 으로 낮 시간대 MU를 늘리고 야간에는 축소할 수 있습니다(약정 기간 내 최소 MU 하한 준수).

---

## 14. Domain 2 고난도 시나리오 드릴 & GenAI FinOps ROI 계산 워크숍

### 14.1 실전 FinOps 비용 시뮬레이션 워크숍

**시나리오**: 사내 고객센터 FAQ 봇이 하루 20만 건의 질의를 처리합니다.
- 매 질의마다 **시스템 프롬프트 + 사내 정책 매뉴얼 요약본 = 4,000 입력 토큰**, **동적 사용자 질문 = 200 입력 토큰**, **평균 답변 = 300 출력 토큰**이 발생합니다.
- 모델 A(고성능 플래그십, 입력 \$3.00 / 1M, 출력 \$15.00 / 1M)로 전부 처리할 때와, **의도 라우팅(Nova Micro) + Prompt Caching + 경량 모델(Nova Lite)** 조합의 월간 비용 차이를 계산합니다.

1. **단일 플래그십 모델 직결 시 (월 600만 건 기준)**:
   - 월 입력 토큰: `6,000,000 * 4,200 = 25,200M` → `25,200 * $3.00 = $75,600`
   - 월 출력 토큰: `6,000,000 * 300 = 1,800M` → `1,800 * $15.00 = $27,000`
   - **총 월간 비용: \$102,600 / 월**
2. **FinOps 최적화 아키텍처 적용 시**:
   - **Prompt Caching** 적용으로 정적 4,000 토큰 비용 최대 **90% 절감** (`$3.00 -> $0.30/1M` 수준).
   - **Model Routing** 으로 전체 질의의 80%인 단순 FAQ를 **Nova Lite**(입력/출력 단가가 플래그십 대비 ~1/20 수준)로 라우팅하고, 20% 고난도 질의만 플래그십 모델로 전달.
   - **최적화 후 월간 비용: 약 \$6,500 ~ \$9,000 / 월 (약 91% 이상의 TCO 절감 달성!)**

### 14.2 Domain 2 고난도 시험 함정 5선

6. **함정 6 — "KV Cache를 활성화하면 출력 품질(Perplexity)이 약간 떨어지지만 속도가 빨라진다"**:
   - **오답**입니다. KV Cache는 수학적으로 동일한 Key·Value 행렬 재계산을 생략하는 무손실 캐싱이므로 **출력 품질 변화 없이 오직 속도(TPOT)만 향상**시킵니다(품질 트레이드오프가 발생하는 것은 **Quantization** 입니다).
7. **함정 7 — "Temperature를 0으로 설정하면 동일 프롬프트에 대해 100% 수학적으로 결정론적(Bit-exact) 출력을 항상 보장한다"**:
   - Greedy Decoding(`temperature=0`)은 거의 동일한 답을 내지만, GPU 부동소수점 병렬 연산 순서나 MoE 라우팅 미세 차이로 극소수 토큰 변동이 발생할 수 있습니다.
8. **함정 8 — "Batch Inference는 실시간 사용자 채팅 화면의 TTFT 지연을 줄이기 위해 사용한다"**:
   - **오답**입니다. Batch Inference는 S3 JSONL 파일을 비동기 일괄 처리해 **비용을 50% 절감**하는 오프라인 기능이며, 실시간 응답 지연 단축은 **Prompt Caching · Model Distillation · Nova Micro/Lite · Inferentia2** 가 담당합니다.
9. **함정 9 — "Cross-Region Inference(CRIS)를 켜면 요청당 추가 라우팅 수수료가 20% 붙고 데이터가 글로벌 리전으로 복제 저장된다"**:
   - **오답**입니다. CRIS는 **추가 비용 없이 소스 리전 단가**로 과금되며, 데이터는 지정된 지리적 경계(`us.*`, `eu.*`, `apac.*`) 내부에서 전송 중 암호화 처리될 뿐 **저장(Retention)되지 않습니다**.
10. **함정 10 — "Bedrock에 이미 외부(SageMaker)에서 파인튜닝 완료한 Llama `.safetensors` 가중치를 배포할 때 Bedrock Fine-Tuning Job을 생성한다"**:
    - 이미 학습된 가중치를 가져와 Bedrock 서버리스로 서빙하는 기능은 Fine-Tuning Job이 아니라 **Bedrock Custom Model Import** 입니다.

### 14.3 Bedrock Application Inference Profile & Model Distillation 실전 CLI/아키텍처 패턴

멀티 테넌트 또는 다수 사업부가 하나의 AWS 환경에서 Bedrock을 공유할 때, 부서별 비용 정산(Chargeback)과 경량 모델 증류(Distillation)를 적용하는 실전 운영 패턴입니다.

- **Application Inference Profile**: 시스템 기본 CRIS(`apac.amazon.nova-pro-v1:0`)를 복사해 사업부별 태그(`CostCenter=Marketing`, `Env=Prod`)가 부착된 전용 Inference Profile ARN을 생성합니다. 이를 통해 AWS Cost Explorer에서 부서별 토큰 과금을 정확히 분리 추적할 수 있습니다.
- **Amazon Bedrock Model Distillation (지식 증류)**: 고성능 교사 모델(**Nova Premier / Claude Sonnet**)의 프롬프트-응답 로그 또는 S3 입력 데이터를 바탕으로 소형 학생 모델(**Nova Micro / Nova Lite**)을 자동 파인튜닝해, 동급 작업 정확도를 유지하면서 **추론 지연 최대 5배 단축 + 비용 최대 75% 절감**을 달성합니다.

```bash
# 1. 부서별 비용 추적용 Application Inference Profile 생성 (CRIS 기반)
aws bedrock create-inference-profile \
  --inference-profile-name marketing-nova-pro-profile \
  --model-source '{"copyFrom": "arn:aws:bedrock:ap-northeast-2:111122223333:inference-profile/apac.amazon.nova-pro-v1:0"}' \
  --tags '[{"key":"CostCenter","value":"MKT-AI"},{"key":"Environment","value":"Production"}]'

# 2. 생성된 Application Inference Profile 상태 및 태그 확인
aws bedrock list-inference-profiles --type-equals APPLICATION \
  --query "inferenceProfileSummaries[*].[inferenceProfileName,inferenceProfileArn,status]" \
  --output table
```

> **Cross-Account Bedrock 접근 & FinOps 경보 팁**: 중앙 플랫폼 계정에 Provisioned Throughput이나 Application Inference Profile을 집중 배치할 때는 AWS RAM(Resource Access Manager) 또는 STS AssumeRole 기반 교차 계정 역할을 구성하고, CloudWatch Billing Alarm과 Bedrock `Invocations`/`InputTokenCount`/`OutputTokenCount` 메트릭 대시보드를 연결해 토큰 폭주 이상 징후를 분 단위로 감지하는 것이 엔터프라이즈 운영 표준입니다.
