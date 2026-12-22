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


---

## 6. Bedrock Knowledge Bases & Agents 실전 Python SDK Lab

### 6.1 `retrieve_and_generate` — Hybrid Search + Metadata Filtering + Reranking

단순 벡터 검색만으로는 사번·에러코드·조항 번호 같은 정확한 키워드 매칭이 실패하고, 메타데이터 필터가 없으면 폐기된 구버전 규정 문서가 검색됩니다. 아래 패턴은 프로덕션 RAG의 표준입니다.

```python
import boto3

agent_rt = boto3.client("bedrock-agent-runtime", region_name="us-east-1")

response = agent_rt.retrieve_and_generate(
    input={"text": "2026년 개정 보안 규정상 외부 API 키 로테이션 주기는?"},
    retrieveAndGenerateConfiguration={
        "type": "KNOWLEDGE_BASE",
        "knowledgeBaseConfiguration": {
            "knowledgeBaseId": "KB9X8Y7Z6W",
            "modelArn": "arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-pro-v1:0",
            "retrievalConfiguration": {
                "vectorSearchConfiguration": {
                    "numberOfResults": 15,
                    # 1. BM25 키워드 + Dense Vector 하이브리드 검색
                    "overrideSearchType": "HYBRID",
                    # 2. 구버전 문서 및 타 부서 기밀 원천 배제 (Pre-filtering)
                    "filter": {
                        "andAll": [
                            {"equals": {"key": "department", "value": "security"}},
                            {"greaterThanOrEquals": {"key": "effective_year", "value": 2026}},
                        ]
                    },
                    # 3. Reranker로 15개 후보 중 최상위 5개 정밀 재정렬
                    "rerankingConfiguration": {
                        "type": "BEDROCK_RERANKING_MODEL",
                        "bedrockRerankingConfiguration": {
                            "modelConfiguration": {
                                "modelArn": "arn:aws:bedrock:us-east-1::foundation-model/amazon.rerank-v1:0"
                            },
                            "numberOfRerankedResults": 5,
                        },
                    },
                }
            },
            "generationConfiguration": {
                "guardrailConfiguration": {
                    "guardrailId": "gr-rag-grounding",
                    "guardrailVersion": "1",
                },
                "inferenceConfig": {
                    "textInferenceConfig": {"temperature": 0.0, "maxTokens": 500}
                },
            },
        },
    },
)

print("답변:", response["output"]["text"])
for cite in response.get("citations", []):
    for ref in cite.get("retrievedReferences", []):
        print("출처 URI:", ref["location"]["s3Location"]["uri"])
```

### 6.2 Amazon Bedrock Agents Action Group (OpenAPI 스키마 + Lambda 실행)

Bedrock Agent는 사용자의 자연어 의도를 분석해 **Knowledge Base(정적 매뉴얼 검색)** 와 **Action Group(실시간 트랜잭션 Lambda 실행)** 을 자율적으로 오케스트레이션합니다.

```yaml
# Action Group에 연결하는 OpenAPI 3.0 스키마 예시 (최소 권한 Read-Only / Step-Up 승인 분리)
openapi: 3.0.0
info:
  title: OrderSupportAPI
  version: 1.0.0
paths:
  /orders/{orderId}:
    get:
      summary: 주문 번호로 배송 상태와 환불 가능 여부를 조회한다.
      operationId: getOrderStatus
      parameters:
        - name: orderId
          in: path
          required: true
          schema:
            type: string
            pattern: "^ORD-[0-9]{6}$"
      responses:
        "200":
          description: 주문 상태 객체 반환
```

> **에이전트 보안 핵심**: 에이전트가 반환한 `User Confirmation(Return of Control)` 기능을 사용하면, 단순 조회(`GET`)는 에이전트가 즉시 실행하되 실제 환불·DB 변경(`POST/DELETE`) 직전에는 실행을 멈추고 클라이언트/사용자의 최종 승인을 받도록 제어할 수 있습니다.

---

## 7. LLM 파인튜닝 (SFT/LoRA vs DPO vs CPT) 실전 데이터셋 & 하이퍼파라미터

### 7.1 작업 유형별 학습 데이터 포맷 (S3 JSONL)

1. **Instruction Fine-Tuning (SFT / LoRA)**: `(입력, 이상적 출력)` 쌍으로 모델의 어조, JSON 구조 준수, 도메인 분류 정확도를 끌어올립니다.
   ```json
   {"schemaVersion":"bedrock-conversation-2024","system":[{"text":"당신은 의료 보험 심사 분류기입니다."}],"messages":[{"role":"user","content":[{"text":"청구 코드 E11.9 외래 진료비 45,000원"}]},{"role":"assistant","content":[{"text":"{\"category\":\"OUTPATIENT\",\"eligible\":true,\"code\":\"E11.9\"}"}]}]}
   ```
2. **Continued Pre-Training (CPT)**: 레이블 없이 방대한 원시 도메인 텍스트를 그대로 투입해 도메인 어휘와 문맥 분포를 습득시킵니다.
   ```json
   {"input": "제4조(개인정보의 처리 제한) 금융회사는 신용정보법 제32조에 따라..."}
   {"input": "반도체 식각(Etching) 공정에서 SF6 플라즈마 유량 편차는..."}
   ```
3. **Preference Alignment (DPO)**: 동일 질문에 대해 `chosen`(선호 답변)과 `rejected`(비선호 답변) 쌍을 제공해 별도 보상 모델 없이 모델의 응답 스타일과 안전성을 정렬합니다.

### 7.2 LoRA (PEFT) 핵심 하이퍼파라미터 & 비용 구조

| 파라미터 / 제약 | 설명 및 권장 설정 | 실무 주의사항 |
| :--- | :--- | :--- |
| **LoRA Rank (`r`)** | 어댑터 저차원 행렬의 랭크 (`8, 16, 32, 64`) | `r`이 너무 크면 과적합과 메모리 증가, 단순 포맷 학습은 `8~16` 으로 충분 |
| **Learning Rate & Epochs** | 보통 `1e-5 ~ 2e-4`, `1~3 Epochs` | 에포크를 너무 높이면 **치명적 망각(Catastrophic Forgetting)** 으로 일반 지시 수행력 상실 |
| **Batch Size & Warmup** | 안정적 그래디언트 수렴 제어 | 데이터가 수백~수천 건으로 적을 때는 작은 학습률 + 조기 종료 필수 |
| **Bedrock 서빙 제약** | 커스텀 모델은 **Provisioned Throughput** 으로만 배포 가능 (또는 On-Demand Custom Model Deployment 지원 모델 한정) | PoC 목적이라면 먼저 **Few-Shot 프롬프트** 로 검증한 뒤 ROI가 나올 때만 Fine-Tuning 진행! |

---

## 8. FM 평가(Evals) 파이프라인 & LLM-as-a-Judge 루브릭 설계

### 8.1 평가 방식 3종 비교 및 CI/CD 게이트 결합

| 평가 방식 | 측정 지표 예시 | 장점 | 한계 & 보완 방법 |
| :--- | :--- | :--- | :--- |
| **알고리즘/통계 자동 평가** | **ROUGE-L**(요약), **BLEU**(번역), **BERTScore**(의미), Exact Match | 비용 최저, 초고속 대량 실행 | 동의어·창의적 답변·논리적 타당성을 제대로 평가 못 함 (ROUGE는 특히 단순 어휘 겹침 의존) |
| **LLM-as-a-Judge** *(Bedrock Model Evaluation)* | **Correctness, Faithfulness, Completeness, Helpfulness, Relevance** (1~5점 + 근거 설명) | 인간 평가와 높은 상관관계, 대규모 자동화 가능 | **Position Bias**(먼저 나온 답 선호)·**Verbosity Bias**(긴 답 선호) 주의 → 평가 순서 무작위화 및 엄격한 루브릭 제공 |
| **Human Evaluation (SME)** | 사내 전문가 Side-by-Side 비교, 브랜드 톤, 법적 적정성 | 미묘한 도메인 뉘앙스·윤리적 판단의 최종 골든 기준 | 시간·비용이 가장 큼 → 모델 교체 최종 게이트 및 LLM Judge 보정(Calibration)용 200~500샘플에 집중 |

### 8.2 RAG 전용 평가 프레임워크 (RAG Triad)

RAG 시스템은 **검색(Retrieval)** 이 망가지면 **생성(Generation)** 이 아무리 좋아도 실패합니다. 따라서 아래 3대 축을 분리 측정해야 원인을 정확히 진단할 수 있습니다.
1. **Context Relevance (검색 품질)**: 검색된 청크가 사용자 질문에 답하는 데 실제로 관련 있고 노이즈가 적은가? (낮으면 청킹·임베딩·Reranking 수정)
2. **Groundedness / Faithfulness (근거 충실성)**: 생성된 답변의 모든 문장이 검색된 컨텍스트에 의해 뒷받침되는가? (낮으면 System Prompt 제약 강화 + `temperature=0` + Guardrails Contextual Grounding 적용)
3. **Answer Relevance (답변 적절성)**: 생성된 답변이 환각은 없더라도 사용자의 원래 질문에 실제로 답을 했는가? (예: "모릅니다"만 남발하는 Over-refusal 탐지)

---

## 9. Domain 3 RAG · 에이전트 · 파인튜닝 트러블슈팅 플레이북 & 시험 함정

### 9.1 실전 장애 진단 플레이북

| 증상 | 가장 흔한 원인 | 진단 방법 | 해결 액션 |
| :--- | :--- | :--- | :--- |
| **표(Table)가 포함된 PDF 질문 시 숫자를 엉뚱하게 결합해 답함** | 고정 크기 청킹이 표의 헤더와 행을 중간에서 잘라버림 | 검색된 청크 원문 확인 | **Amazon Textract** 또는 **Bedrock Data Automation** 으로 표를 Markdown/구조화 텍스트로 파싱 + **Hierarchical Chunking** 적용 |
| **에러 코드(`ERR-5021`)나 신제품 코드 검색 실패** | 순수 벡터(Semantic) 검색만 사용해 정확 토큰 매칭 누락 | Vector Score vs BM25 결과 비교 | `overrideSearchType: "HYBRID"` 활성화 + **Reranking 모델** 결합 |
| **어제 개정한 HR 규정이 오늘 챗봇 답변에 반영 안 됨** | S3 업로드 후 Knowledge Base Data Source Sync 누락 | `StartIngestionJob` 상태 및 타임스탬프 확인 | S3 EventBridge 트리거로 파일 변경 시 증분 **Ingestion Job** 자동 실행 |
| **Fine-Tuning 후 모델이 일반 질문에 엉뚱한 JSON만 출력** | 과도한 학습 에포크로 인한 **Catastrophic Forgetting** | 일반 벤치마크 회귀 평가 실행 | 학습 에포크/학습률 축소, 일반 지시 데이터(10~20%) 혼합, 또는 LoRA 랭크 축소 |
| **Bedrock Agent가 같은 Tool을 무한 반복 호출하며 지연** | Tool 설명(`description`)과 파라미터 스키마가 모호함 | Agent Trace(Orchestration Step) 확인 | OpenAPI 스키마의 `description`, 필수/선택 필드, 예시 값을 구체화하고 에러 메시지 가이드 개선 |

### 9.2 AIF-C01 Domain 3 시험 최빈출 함정

1. **함정 1 — "기계 번역(Translation) 품질 평가에 ROUGE, 텍스트 요약 평가에 BLEU를 고른다"**:
   - **BLEU = 번역 (Precision 중심)**, **ROUGE = 요약 (Recall 중심)** 입니다. 시험에서 둘을 바꿔 치기 하는 함정이 매우 자주 나옵니다.
2. **함정 2 — "Perplexity(혼란도) 점수가 높은 모델이 더 우수한 언어 모델이라고 판단한다"**:
   - Perplexity는 모델이 다음 토큰을 예측할 때 얼마나 '헷갈리는지'를 뜻하므로 **낮을수록(Lower is better)** 유창하고 확신이 높은 모델입니다!
3. **함정 3 — "사내 정책이 매주 변경되는데 정확도를 높이기 위해 Continued Pre-training(CPT)이나 Fine-Tuning을 고른다"**:
   - 변하는 사실 정보·최신 문서·출처(Citation) 표기는 무조건 **RAG (Bedrock Knowledge Bases)** 입니다.
4. **함정 4 — "긴 법률 문서에서 핵심 문단 주변 문맥까지 잃지 않고 정밀 검색하려 할 때 Fixed-size 100토큰 청킹을 고른다"**:
   - 100토큰으로 자르면 문맥이 산산조각 납니다. 정밀 검색과 풍부한 문맥 전달을 동시에 잡으려면 **Hierarchical Chunking (작은 Child 검색 + 큰 Parent 전달)** 이 정답입니다.
5. **함정 5 — "비즈니스 용어와 문체가 특수한 수만 건의 비레이블 사내 연구 문서로 모델의 언어 도메인 이해력을 높일 때 Instruction Fine-Tuning을 고른다"**:
   - 정답 쌍(`Prompt-Completion`)이 없는 대규모 **비레이블(Unlabeled)** 도메인 코퍼스로 도메인 적응을 할 때는 **Continued Pre-Training (CPT)** 가 정답입니다.


---

## 10. 실전 엔드투엔드 케이스 스터디: 엔터프라이즈 RAG + Evals CI/CD 게이트

### 10.1 시나리오 요구사항
- **데이터 소스**: S3에 저장된 PDF 제품 매뉴얼 15,000건(복잡한 스펙 표 포함) + 매일 업데이트되는 기술 공지사항.
- **정확도 요구**: 부품 번호(`PN-9041-A`)와 최신 개정 수치에 대한 환각률이 1% 미만이어야 하며, 답변에는 반드시 원문 PDF 페이지 출처가 포함되어야 함.
- **릴리스 게이트**: 프롬프트나 청킹 전략을 변경할 때마다 운영 반영 전 자동으로 품질 회귀를 검증해야 함.

### 10.2 아키텍처 & Evals 자동화 설계

1. **문서 파싱 & 계층형 청킹**: 단순 텍스트 추출 대신 **Bedrock Data Automation / Textract Layout** 파서로 표 구조를 Markdown으로 보존하고, **Hierarchical Chunking**(자식 300토큰 / 부모 1,500토큰)으로 검색 정밀도와 문맥을 동시에 확보합니다.
2. **하이브리드 검색 & 메타데이터 ACL**: OpenSearch Serverless에서 **Hybrid Search (`BM25 + Dense Vector`)** 로 부품 번호 정확 매칭과 의미 검색을 결합하고, `status == "ACTIVE"` 필터로 구버전 매뉴얼을 사전 차단합니다.
3. **LLM-as-a-Judge CI/CD 평가 게이트**: GitHub Actions / CodePipeline에서 200개 골든 QA 세트로 **Bedrock Model Evaluation** 을 실행해 `Faithfulness >= 4.5/5.0`, `Correctness >= 4.3/5.0` 를 통과할 때만 프로덕션 프롬프트 버전을 승격합니다.

### 10.3 AIF-C01 Domain 3 실전 점검 체크리스트 (Self-Check)

- [ ] **Prompt → RAG → Instruction Fine-Tuning(LoRA) → Continued Pre-Training** 4단계 사다리의 비용·데이터(레이블 유무)·적용 대상을 구분할 수 있는가?
- [ ] **ROUGE(요약/Recall)**, **BLEU(번역/Precision)**, **BERTScore(의미 유사도)**, **Perplexity(낮을수록 좋음)** 를 1초 만에 매칭할 수 있는가?
- [ ] **Bedrock Flows(고정 DAG)** vs **Bedrock Agents(동적 ReAct + Action Group)** 의 선택 기준을 설명할 수 있는가?

---

## 11. Bedrock Data Automation(BDA) 멀티모달 추출 & Knowledge Bases GraphRAG · Structured Data Retrieval

전통적인 텍스트 기반 RAG는 문서 내 복잡한 다단 표, 차트 이미지, 여러 문서에 걸친 관계(Multi-hop), 그리고 데이터베이스 집계 질의 앞에서 한계를 드러냅니다. Amazon Bedrock은 이를 해결하는 3가지 차세대 데이터 파이프라인을 제공합니다.

### 11.1 Amazon Bedrock Data Automation (BDA) 멀티모달 추출 패턴

**BDA**는 PDF·스캔 이미지·오디오·비디오를 단일 통합 API로 처리해 RAG에 바로 투입하거나 비즈니스 DB에 적재할 수 있는 구조화 JSON을 생성합니다.

| 입력 자산 유형 | BDA Standard Output (RAG 최적화) | BDA Custom Blueprint Output (업무 자동화) |
| :--- | :--- | :--- |
| **문서 / PDF / 차트** | 레이아웃 계층, 표(Markdown/HTML), 차트·도표 자연어 설명 자동 생성 | 보험 청구서·선하증권(B/L)·계약서 커스텀 필드 JSON + **신뢰도 점수 + 바운딩 박스** |
| **이미지** | 장면 설명, 객체 텍스트(OCR), IAB 콘텐츠 카테고리 분류 | 제품 불량 유형, 영수증 품목·금액 스키마 추출 |
| **오디오 / 비디오** | 타임스탬프별 씬 분할, 전체 요약, 화자 분리 스크립트, 음향 이벤트 | 콜센터 통화 품질 점검 항목, 방송 영상 규정 위반 구간 탐지 |

> **RAG 결합 팁**: Bedrock Knowledge Bases 데이터 소스 생성 시 `parsingConfiguration` 의 `parsingStrategy` 로 **`BEDROCK_DATA_AUTOMATION`** 을 지정하면 PDF 안의 건축 도면이나 재무 차트 이미지까지 텍스트로 정교하게 해석해 벡터 인덱스에 포함합니다.

### 11.2 Knowledge Bases 3대 검색 아키텍처 비교 (Vector vs GraphRAG vs Structured Data)

1. **표준 Vector / Hybrid RAG (`OpenSearch Serverless` / `Aurora pgvector` / `S3 Vectors`)**:
   - 단일 문단 내 의미 검색 및 키워드 매칭에 최적화.
2. **GraphRAG (`Amazon Neptune Analytics` 연동)**:
   - 문서 인제스천 시 LLM이 개체(Entity)와 관계(Edge)를 추출해 지식 그래프를 자동 구축합니다. *"A 협력사의 반도체 공급 지연이 B 모델 출시 일정과 C 고객사 위약금 조항에 미치는 연쇄 영향은?"* 같은 **다중 문서 횡단(Multi-hop) 추론**에서 일반 벡터 검색 대비 월등한 회수율을 보입니다.
3. **Structured Data Retrieval (`Amazon Redshift` 연동)**:
   - 정형 테이블 스키마·비즈니스 용어집·과거 검증된 SQL 예제를 학습해 자연어 질의를 **Text-to-SQL** 로 변환하고 Redshift에서 직접 실행합니다. *"지난달 서울 지점 VIP 고객 반품률 Top 5"* 같은 **집계·필터링·정렬** 질문에 환각 없는 100% 정확한 수치를 반환합니다.

---

## 12. Bedrock Multi-Agent Collaboration (Supervisor vs Collaborator Routing) 실전 Boto3 아키텍처

단일 에이전트에 15~20개 이상의 Tool(Action Group)과 방대한 지침을 넣으면 컨텍스트가 비대해져 잘못된 도구를 고르거나 루프에 빠지기 쉽습니다. **Bedrock Multi-Agent Collaboration** 은 이를 전문화된 에이전트 팀으로 분업화합니다.

### 12.1 2가지 협업 모드 비교

- **Supervisor Mode**: 모든 요청을 중앙 Supervisor 에이전트가 받아 작업을 분해하고, 여러 Collaborator에게 하위 과업을 위임한 뒤 결과를 종합(Synthesize)해 최종 응답을 생성합니다. 복합 다중 도메인 과업에 적합합니다.
- **Supervisor with Routing Mode**: Supervisor가 사용자 의도를 파악한 뒤, 단일 Collaborator로 완결 가능한 질문은 중간 가공 없이 **해당 Collaborator에게 직접 라우팅**해 불필요한 LLM 왕복 지연을 크게 줄입니다.

### 12.2 실전 Boto3: Collaborator 연결 및 호출 패턴

```python
import boto3

bedrock_agent = boto3.client("bedrock-agent", region_name="us-east-1")

# 1. Supervisor 에이전트에 전문 Collaborator(예: OrderAgent, RefundPolicyAgent) 연결
bedrock_agent.associate_agent_collaborator(
    agentId="SUPERVISOR_AGENT_ID",
    agentVersion="DRAFT",
    agentDescriptor={
        "aliasArn": "arn:aws:bedrock:us-east-1:111122223333:agent-alias/ORDER_AGENT_ID/PROD_ALIAS"
    },
    collaboratorName="OrderTrackingSpecialist",
    collaborationInstruction=(
        "주문 번호 조회, 배송 상태 추적, 반품 접수 가능 여부 확인이 필요할 때만 이 에이전트에게 위임하세요."
    ),
    relayConversationHistory="TO_COLLABORATOR",  # 직전 대화 맥락 전달로 중복 질문 방지
)

# 2. Supervisor 에이전트 준비(Prepare) 후 Runtime 호출 시 내부 협업 트레이스(Trace) 관찰 가능
bedrock_agent.prepare_agent(agentId="SUPERVISOR_AGENT_ID")
```

> **아키텍트 모범 사례**: Collaborator 에이전트 간 **순환 참조(Cyclic Dependency)** 가 생기지 않도록 단방향 계층(Tree) 구조를 유지하고, 각 Collaborator는 반드시 자기 도메인의 최소 권한 IAM 역할과 전용 Action Group만 소유하도록 격리해야 보안 사고 시 피해 반경(Blast Radius)을 최소화할 수 있습니다.

---

## 13. Bedrock Flows 조건 분기 · 반복(Iterator/Collector) · Prompt Node 실전 정의 패턴

**Amazon Bedrock Flows** 는 결정론적 실행 순서·재현성·감사가 필수인 업무 워크플로우를 시각적 DAG(Directed Acyclic Graph) 및 JSON/CloudFormation으로 정의하는 서비스입니다.

### 13.1 Bedrock Flows 핵심 8대 노드 역할

1. **Input / Output Node**: 워크플로우 시작 페이로드 검증 및 최종 JSON/텍스트 반환.
2. **Condition Node**: CEL(Common Expression Language) 조건식으로 경로 분기 (`category == "REFUND"` vs `"TECH_SUPPORT"`).
3. **Prompt Node**: 버전 관리되는 Bedrock Prompt Management 템플릿과 모델(`Nova Lite`/`Claude`) 결합 실행.
4. **Knowledge Base Node**: 검색 전용 또는 검색+생성(RAG) 수행.
5. **Lambda Function Node**: 외부 DB 조회, 정규식 검증, 비즈니스 수식 계산 등 결정론적 코드 실행.
6. **Lex Node**: 자연어 슬롯 채우기(Slot Filling) 대화 위임.
7. **Iterator / Collector Node**: 배열 입력(예: 계약서 조항 20개 리스트)을 1건씩 병렬/순차 분해 처리(Iterator)한 뒤 결과를 하나의 배열로 재취합(Collector).
8. **Guardrails 통합**: Prompt Node 및 Knowledge Base Node마다 별도 Guardrail 버전 연결 가능.

### 13.2 실전 Flow 정의 구조 (JSON 스니펫: 문서 분류 → 조건 분기 → 다국어 번역)

```json
{
  "nodes": [
    { "name": "FlowInput", "type": "Input", "outputs": [{ "name": "document", "type": "Object" }] },
    {
      "name": "ClassifyDoc",
      "type": "Prompt",
      "configuration": {
        "prompt": {
          "sourceConfiguration": {
            "inline": {
              "modelId": "amazon.nova-micro-v1:0",
              "templateType": "TEXT",
              "templateConfiguration": {
                "text": { "text": "다음 문서가 CONTRACT 또는 INVOICE 중 무엇인지 한 단어로 답하시오: {{text}}" }
              }
            }
          }
        }
      },
      "inputs": [{ "name": "text", "type": "String", "expression": "$.data.body" }],
      "outputs": [{ "name": "modelCompletion", "type": "String" }]
    },
    {
      "name": "RouteByDocType",
      "type": "Condition",
      "inputs": [{ "name": "docType", "type": "String", "expression": "$.data" }],
      "configuration": {
        "condition": {
          "conditions": [
            { "name": "IsContract", "expression": "docType == \"CONTRACT\"" },
            { "name": "default", "expression": "default" }
          ]
        }
      }
    }
  ]
}
```

> **언제 Flows vs Agents?**: "1단계 분류 → 계약서면 법무 KB 조회 → 요약"처럼 **흐름이 이미 정해져 있고 100% 일관된 경로로 실행되어야 할 때**는 **Bedrock Flows** 를, "사용자 목표에 따라 에이전트가 스스로 어떤 API를 몇 번 부를지 판단해야 할 때"는 **Bedrock Agents** 를 선택합니다.

---

## 14. Advanced RAG Failure Mode · Reranking/Query Decomposition 튜닝 매트릭스 & 시나리오 해설

RAG 시스템이 프로덕션에서 실패할 때는 "LLM 성능이 나쁘다"고 단정 짓기 전에, **검색(Retrieval) 실패인지 생성(Generation) 실패인지** 7가지 실패 모드(Failure Mode)로 분해 진단해야 합니다.

### 14.1 RAG 7대 실패 모드 & 정밀 튜닝 매트릭스

| 실패 현상 (증상) | 근본 원인 | 검증된 엔지니어링 해법 (AWS Bedrock 기능 매핑) |
| :--- | :--- | :--- |
| **1. 관련 문서가 아예 검색되지 않음** | 사용자 모호한 질문, 동의어/약어 불일치 | **Query Transformation(HyDE / Query Expansion)** + **Hybrid Search(BM25 + Vector)** |
| **2. 복합 질문에서 한쪽 정보만 찾음** | *"A 정책과 B 예외 조항을 비교해줘"* 단일 벡터화 | **Query Decomposition** (질문을 2개 하위 쿼리로 분해 후 병렬 검색) |
| **3. 정답 청크가 12위에 있는데 Top-5에 못 듦** | 단순 코사인 유사도의 미세 문맥 판별 한계 | 1차 `numberOfResults=25` 회수 후 **Amazon Rerank / Cohere Rerank** 로 Top-5 재정렬 |
| **4. 청크 앞뒤 문맥/표 헤더가 잘려 오독** | 고정 길이(Fixed-size) 청킹이 표/문단을 절단 | **Hierarchical Chunking** (자식 300토큰 매칭 → 부모 1,500토큰 전달) + **Semantic Chunking** |
| **5. 구버전 문서·타 부서 문서가 섞여 답변** | 메타데이터 권한·유효기간 필터 미적용 | `vectorSearchConfiguration.filter` 에 `status == "ACTIVE"` 및 사용자 부서 ACL 적용 |
| **6. 검색은 완벽한데 LLM이 없는 내용을 지어냄** | 불충분한 시스템 프롬프트 제약 + 높은 Temperature | `temperature=0.0`, `"모르면 모른다고 답하라"` 명시 + **Guardrails Contextual Grounding** 차단 |
| **7. 통계·합계·순위 질의에서 산술 오류** | 정형 집계 질의를 비정형 텍스트 청크 검색으로 처리 | **Knowledge Bases Structured Data Retrieval (Redshift)** 또는 Tool Use SQL 쿼리 라우팅 |

### 14.2 Domain 3 실전 시나리오 문제 해설 (AIF-C01 스타일)

**문제 예시**: *"한 글로벌 제조사가 10만 개의 설비 부품 매뉴얼 PDF를 기반으로 RAG 챗봇을 구축했으나, 엔지니어가 정확한 부품 코드(`PART-994-X`)를 입력할 때 엉뚱한 유사 부품 문서가 검색되고, 긴 복합 질문 시 답변의 근거가 빈약하다. 비용을 최소화하면서 검색 정확도를 높이는 최적 조합은?"*

- **오답 선지 분석**:
  - *"전체 매뉴얼로 Foundation Model을 Continued Pre-Training 한다"* → 최신 부품 추가 시마다 막대한 재학습 비용 발생 및 출처 인용 불가.
  - *"Context Window 200K 모델에 매번 매뉴얼 50개를 통째로 넣는다"* → 비용 폭발 및 Context Rot 유발.
- **정답 설계**:
  1. **Hybrid Search (`HYBRID`)** 활성화로 부품 코드(`PART-994-X`)의 정확한 키워드(BM25) 매칭 보장.
  2. **Reranking 모델(Amazon/Cohere Rerank)** 을 결합해 1차 후보 25개 중 가장 정확한 Top-5만 LLM에 전달.
  3. **Query Decomposition** 으로 복합 질문을 분해하고 **RAG Triad(`Context Relevance`, `Faithfulness`, `Answer Relevance`)** 로 회귀 테스트 수행.

### 14.3 Bedrock Knowledge Bases Sync · Structured Data Retrieval · Flows 운영 검증 CLI & Boto3 Lab

엔터프라이즈 RAG와 에이전트·워크플로우가 운영 환경에 올라간 뒤에는 문서 증분 동기화(`StartIngestionJob`), RAG 검색 품질 디버깅(`Retrieve` 단독 호출), 그리고 Flows 실행 추적이 핵심 운영 과제가 됩니다.

```python
import boto3

agent_rt = boto3.client("bedrock-agent-runtime", region_name="ap-northeast-2")

# 1. LLM 생성을 생략하고 순수 검색(Retrieve) 품질 + Reranking 점수만 단독 디버깅!
retrieve_resp = agent_rt.retrieve(
    knowledgeBaseId="KB_ID_PROD_01",
    retrievalQuery={"text": "해외 출장 시 비즈니스석 탑승 가능 근속 및 직급 기준"},
    retrievalConfiguration={
        "vectorSearchConfiguration": {
            "numberOfResults": 20,  # 1차 후보군을 넉넉히 회수
            "overrideSearchType": "HYBRID",
            "rerankingConfiguration": {
                "type": "BEDROCK_RERANKING_MODEL",
                "bedrockRerankingConfiguration": {
                    "modelConfiguration": {
                        "modelArn": "arn:aws:bedrock:ap-northeast-2::foundation-model/amazon.rerank-v1:0"
                    },
                    "numberOfRerankedResults": 5,  # 교차 인코더로 정밀 Top-5 압축
                },
            },
        }
    },
)

for idx, chunk in enumerate(retrieve_resp["retrievalResults"], 1):
    score = chunk.get("score", 0.0)
    src = chunk["location"]["s3Location"]["uri"]
    print(f"[{idx}] score={score:.4f} | source={src}")
```

```bash
# 2. Knowledge Base 데이터 소스 증분 동기화(Ingestion Job) 트리거 및 상태 모니터링
aws bedrock-agent start-ingestion-job \
  --knowledge-base-id KB_ID_PROD_01 \
  --data-source-id DS_S3_HR_POLICY

aws bedrock-agent list-ingestion-jobs \
  --knowledge-base-id KB_ID_PROD_01 \
  --data-source-id DS_S3_HR_POLICY \
  --max-results 3 \
  --query "ingestionJobSummaries[*].{Id:ingestionJobId,Status:status,Scanned:statistics.numberOfDocumentsScanned,Indexed:statistics.numberOfNewDocumentsIndexed}" \
  --output table
```

> **RAG 운영 팁**: 답변 품질이 갑자기 떨어졌을 때 곧바로 프롬프트부터 고치지 말고, 먼저 위 `retrieve()` 단독 호출로 **Top-5 청크 안에 정답 문단이 실제로 포함되었는지** 확인하십시오. 검색(Retrieval)에 정답이 없다면 프롬프트를 아무리 수정해도 환각이 해결되지 않습니다.

### 14.4 Synthetic Evaluation Data 생성 & LLM-as-a-Judge Swap Testing 검증 체크리스트

RAG 및 에이전트 파이프라인의 지속적 품질 관리를 위해 골든 평가셋을 구축하고 자동 채점기(Judge)의 편향을 통제하는 실무 절차입니다.

- **합성 평가 데이터(Synthetic QA) 생성**: 사내 문서 청크를 고성능 교사 모델(Nova Premier / Claude Opus)에 입력해 ① 단순 사실 추출형, ② 다중 문서 종합형(Multi-hop), ③ 문서에 답이 없어 거절해야 하는 부정 테스트(Negative/Unanswerable) 3가지 유형의 질문-정답 쌍을 생성한 뒤, 도메인 전문가가 15~20% 샘플 검증을 수행합니다.
- **Swap Testing (Position Bias 제거)**: 모델 A와 모델 B의 답변 품질을 LLM Judge로 비교 평가할 때는 `(A, B)` 순서와 `(B, A)` 순서로 각각 1회씩 총 2회 평가해 위치 편향을 상쇄해야 신뢰할 수 있는 승률(Win Rate)을 얻습니다.
- **Verbosity Bias 통제**: Judge 시스템 프롬프트에 *"문장의 길이나 화려한 미사여구와 무관하게 오직 출처 근거성(Faithfulness)과 핵심 사실 정확성만 채점하라"* 는 명시적 루브릭을 고정합니다.
