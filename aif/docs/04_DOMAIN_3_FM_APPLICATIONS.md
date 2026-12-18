# 🚀 Domain 3: 파운데이션 모델(FM) 응용 · RAG · 파인튜닝 & 평가 (28%)

> **AIF-C01 최다 출제 영역 (28%) · 생성형 AI 제품의 성패를 가르는 실무 핵심 의사결정**  
> **Task 3.1** FM 앱 설계 고려사항 · **Task 3.2** 프롬프트 엔지니어링 · **Task 3.3** 학습·파인튜닝 · **Task 3.4** FM 성능 평가(Evals)  
> 공식 참조: [Bedrock Knowledge Bases](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html) · [Prompt Engineering](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-engineering-guidelines.html) · [Model Evaluation](https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation.html)

---

## 1. Foundation Model 커스터마이징 의사결정 사다리

AI PM이 가장 자주 받는 질문은 *"우리 사내 문서를 모델에 파인튜닝해야 하나요?"*입니다. AWS 공식 모범 사례는 **가장 저렴하고 빠른 1단계부터 시작해 필요할 때만 다음 단계로 내려가는 것**입니다.

<figure class="textbook-figure">
  <img src="./assets/images/04_fm_customization_ladder.svg" alt="Foundation Model 커스터마이징 의사결정 사다리" />
  <figcaption><strong>[그림 4]</strong> Prompt Engineering → RAG(Knowledge Bases) → Fine-Tuning(LoRA/PEFT) → Continued Pre-Training 4단계 커스터마이징 사다리와 RAG vs 파인튜닝 선택 공식</figcaption>
</figure>

### 1.1 4단계 커스터마이징 정밀 비교

| 전략 | 데이터 요구사항 | 비용 & 기간 | 최신성 유지 | 최적 유스케이스 & 주의점 |
| :--- | :--- | :---: | :---: | :--- |
| **1. Prompt Engineering** | 없음 (또는 Few-shot 예시 2~5개) | **최저** (즉시) | 즉시 수정 | 어조·출력 형식(JSON)·단계별 추론 제어 |
| **2. RAG (Bedrock Knowledge Bases)** | 비정형 사내 문서(PDF, SharePoint, Confluence, S3) | **낮음~중간** | **실시간 동기화** | **자주 바뀌는 사내 정책·매뉴얼·고객 Q&A, 환각 억제, 출처(Citation) 필수** |
| **3. Fine-Tuning (Instruction / PEFT·LoRA)** | 고품질 **레이블 `(프롬프트, 정답)` JSONL** 쌍 | **중~높음** (학습 + Provisioned Throughput) | 학습 시점 고정 | 고유 브랜드 말투, 특수 분류, 엄격한 출력 스키마 학습. *주의: 치명적 망각(Catastrophic Forgetting) 위험. LoRA/PEFT로 소형 어댑터만 학습해 비용 절감* |
| **4. Continued Pre-Training (CPT)** | 대규모 **비레이블** 도메인 원시 코퍼스 | **최고** (대규모 GPU/Trainium + Provisioned) | 학습 시점 고정 | 법률·바이오·금융·반도체 등 특수 전문 언어 체계 자체 습득 |

### 1.2 RAG(Bedrock Knowledge Bases) 청킹 전략 & 벡터 DB 선택

1. **청킹(Chunking) 4대 전략**:
   - **Fixed-Size (기본값)**: 고정 토큰 크기 + Overlap(%)으로 분할. 범용 문서에 무난.
   - **Semantic Chunking**: 문장 임베딩 코사인 유사도로 주제가 바뀌는 경계에서 지능적으로 분할 (검색 품질↑).
   - **Hierarchical Chunking**: 작은 **자식 청크(Child)**로 정밀 벡터 검색한 뒤, LLM에는 문맥이 풍부한 큰 **부모 청크(Parent)**를 전달 (긴 보고서·매뉴얼 최적).
   - **No Chunking**: 이미 짧은 FAQ나 개별 CSV 레코드 그대로 유지.
2. **지원 벡터 스토어**: **Amazon OpenSearch Serverless**(관리형 기본값, 하이브리드 검색 강점), **Amazon Aurora PostgreSQL (`pgvector`)**(기존 RDB 통합·저비용), Pinecone, MongoDB Atlas, Neptune Analytics, **Amazon S3 Vector Storage**.

---

## 2. 프롬프트 엔지니어링 5대 기법 & 4대 보안 위협

<figure class="textbook-figure">
  <img src="./assets/images/05_prompt_engineering_risks.svg" alt="프롬프트 엔지니어링 5대 핵심 기법 및 4대 프롬프트 보안 위협 방어" />
  <figcaption><strong>[그림 5]</strong> Zero/Few-Shot · Chain-of-Thought · Prompt Chaining 실무 기법과 Prompt Injection · Jailbreaking · Data Poisoning · Prompt Leaking 방어 구조</figcaption>
</figure>

### 2.1 실전 프롬프트 설계 Lab (System + Few-Shot + CoT + Negative Prompt)

```text
[System Prompt]
당신은 B2B 엔터프라이즈 AI 프로덕트의 계약서 리스크 검토 전문가입니다.
반드시 아래 <context> 태그 내부의 근거 문서에만 기반하여 답변하고, 문서에 없는 내용은 절대 추측하지 말고 "제공된 문서에서 확인할 수 없습니다"라고 답하세요. (Negative Prompting)

[Few-Shot Example]
입력: "계약 해지 시 30일 전 서면 통지 필수"
출력: {"risk_level": "LOW", "clause_type": "Termination", "reason": "표준 30일 사전 통지 조항"}

[User Turn + Chain-of-Thought]
<context>{retrieved_rag_chunks}</context>
위 계약 조항의 독소 조항 여부를 단계별로 검토한 뒤(Think step by step), 최종 결과를 위 JSON 형식으로 출력하세요.
```

---

## 3. 파운데이션 모델(FM) 성능 평가 (Evals) 파이프라인

모델을 교체하거나 프롬프트를 수정할 때 "느낌상 좋아졌다"가 아니라 **정량적 평가(Evals)**로 회귀(Regression)를 검증해야 합니다 ([Bedrock Model Evaluation](https://docs.aws.amazon.com/bedrock/latest/userguide/model-evaluation.html)).

### 3.1 전통 NLP 자동 지표 4종 (단골 시험 매칭!)

| 지표 | 측정 원리 | 최적 태스크 | 해석 주의점 |
| :--- | :--- | :---: | :--- |
| **ROUGE** (1/2/L) | 참조 텍스트 대비 생성 텍스트의 N-gram **재현율(Recall)** | **텍스트 요약 (Summarization)** | 핵심 내용이 빠지지 않았는지 측정 |
| **BLEU** | 참조 번역 대비 생성 번역의 N-gram **정밀도(Precision)** | **기계 번역 (Translation)** | 간결성 페널티 포함 |
| **BERTScore** | 문맥 임베딩 간 코사인 **의미 유사도** | **의역·생성형 Q&A** | 단어가 달라도 의미가 같으면 높은 점수 |
| **Perplexity** | 모델이 다음 토큰을 예측할 때의 불확실성 | **언어 유창성** | **낮을수록 좋음** (단, 사실성/환각은 측정 못 함) |

### 3.2 Amazon Bedrock Model Evaluation 3대 모드

1. **자동 평가 (Automatic / Algorithmic)**: 내장 또는 S3 커스텀 데이터셋으로 정확도·견고성(오타/동의어 흔들림)·유해성(Toxicity)을 빠르고 저렴하게 대량 채점.
2. **LLM-as-a-Judge (모델 심판 평가)**: 고성능 심판 모델(예: Claude / Nova Pro)이 후보 모델의 출력을 **정확성(Correctness), 완전성(Completeness), 충실성(Faithfulness), 유용성(Helpfulness), 일관성(Coherence), 지시 준수(Instruction Following)** 기준으로 점수 + 자연어 근거까지 자동 채점 ([Docs](https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation-judge.html)).
3. **인간 평가 (Human Evaluation)**: 사내 도메인 전문가(SME)가 나란히(Side-by-Side) 비교하거나 커스텀 루브릭으로 브랜드 톤·고난도 전문성을 정성 평가 (비용·시간은 크지만 최종 골든 기준).


---

## 5. 실전 Amazon Bedrock SDK (Boto3 `converse` API) & RAG 아키텍처 패턴

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="ap-northeast-2")

# Converse API: 모델 제공자(Anthropic, Amazon Nova, Meta Llama)에 무관한 단일 통합 호출 표준!
response = client.converse(
    modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
    system=[{"text": "당신은 AWS 보안 아키텍트입니다. 근거가 없으면 '모르겠습니다'라고 답하세요."}],
    messages=[{"role": "user", "content": [{"text": "S3 MRAP에서 RTC의 SLA는?"}]}],
    inferenceConfig={"temperature": 0.1, "maxTokens": 512, "topP": 0.9},
    guardrailConfig={"guardrailIdentifier": "gr-prod-sec", "guardrailVersion": "1"}
)
print(response["output"]["message"]["content"][0]["text"])
```

### RAG 정확도 극대화 5대 엔지니어링 전략
1. **청킹(Chunking) 최적화**: 너무 작으면(100토큰) 문맥 손실, 너무 크면(2,000토큰) 노이즈 증가 → **Hierarchical Chunking**(자식 300토큰으로 정밀 검색, 부모 1,500토큰을 LLM에 전달) 권장.
2. **Hybrid Search**: 벡터 유사도 검색(의미 검색) + BM25 키워드 검색(에러 코드 `0x80070005`, 사번, 제품명 정확 매칭) 결합.
3. **Metadata Filtering**: 검색 시 `department == 'HR'` 및 `year >= 2025` 필터를 먼저 걸어 엉뚱한 구버전 문서 검색 차단.
4. **Reranking**: 1차 검색 상위 20개 청크를 Cohere Rerank 모델로 재정렬해 Top-5만 LLM 컨텍스트에 주입.
5. **Contextual Grounding Check**: Bedrock Guardrails로 응답이 검색된 청크에 근거했는지(Grounding Score) 검증해 환각 차단.
