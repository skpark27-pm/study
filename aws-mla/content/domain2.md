# Domain 2: ML Model Development (26%)

> **핵심 목표**: 비즈니스 문제에 맞는 **SageMaker Built-in 알고리즘** 선정, **SMDDP vs SMMP 분산 학습**, **Managed Spot + Checkpointing**, **Debugger/Profiler 하드웨어 병목 해소**, **Hyperband vs Bayesian HPO**, **비용 민감 평가 지표(PR-AUC · F-beta · Huber)**, 그리고 **Amazon Bedrock RAG(Knowledge Bases) · QLoRA/PEFT · Guardrails · LLM-as-a-Judge 평가**까지 모델 개발 전 과정을 실전 코드와 아키텍처로 정복합니다.

---

## 1. SageMaker Built-in 알고리즘 정밀 매핑

직접 PyTorch/Scikit-learn 컨테이너를 짜지 않고도 AWS가 분산/GPU/Pipe Mode에 최적화해 둔 **Built-in 알고리즘**은 운영 오버헤드 최소화와 비용 효율 문제의 핵심 선택지입니다.

### 1.1 지도학습 · 시계열 · 추천 · 비지도 알고리즘 매트릭스

| 알고리즘 | 학습 패러다임 | 최적 입력 포맷 | 독보적 강점 (시험 선택 트리거) | 주요 제약 / 오답 함정 |
| :--- | :--- | :--- | :--- | :--- |
| **XGBoost** | 지도 (트리 부스팅) | CSV, LibSVM, Parquet, RecordIO | 정형 테이블 분류/회귀/랭킹 #1, 스케일링 불필요, 결측치 자체 처리 | 학습 범위 밖 숫자 **외삽(Extrapolation) 불가**, 비정형 이미지 불가 |
| **Linear Learner** | 지도 (선형 분류/회귀) | RecordIO-Protobuf, CSV | 수백만 희소 피처 초고속 학습, 다중 손실함수·L1/L2 동시 탐색 | 비선형 상호작용 포착 약함, **입력 피처 스케일링 필수** |
| **DeepAR** | 지도 (RNN 기반 시계열) | JSON Lines (`start`, `target`, `cat`) | **수백~수천 개 연관 시계열 공동 학습**, Cold-start 전이, **확률적 Quantile(P10/P50/P90)** | 단일 시계열 1개뿐이면 과적합(Prophet/ARIMA가 나음) |
| **BlazingText** | 지도 분류 / 비지도 Word2Vec | Text (단어 공백 구분) | 수백만 문장 초고속 CPU/GPU 분류 및 Word2Vec 임베딩 | 장거리 문맥 추론·생성 불가 (LLM/Transformer 필요) |
| **Factorization Machines** | 지도 (고차원 희소 2차) | RecordIO-Protobuf (Float32) | **극도 희소(Sparse) 원-핫 행렬의 쌍별(Pairwise) 상호작용** CTR/추천 | 밀집(Dense) 소규모 테이블에는 XGBoost보다 느리고 비효율적 |
| **Object2Vec** | 지도/자기지도 임베딩 | JSON Lines (pairs) | 이종 객체 쌍(사용자-아이템, 질문-답변) 간 범용 저차원 유사도 임베딩 | 대용량 순수 텍스트 생성/분류 용도 아님 |
| **Random Cut Forest (RCF)** | 비지도 이상 탐지 | RecordIO-Protobuf, CSV | 시계열/다차원 스트림 각 포인트에 **Anomaly Score** 부여 | 미래 다중 스텝 예측 불가, 라벨 기반 분류 아님 |
| **IP Insights** | 비지도 접속 이상 탐지 | CSV (`entity_id, ip_addr`) | 사용자별 과거 IP 접속 패턴 학습 후 의심 IPv4 로그인 탐지 | IPv4 전용, 일반 시계열 수치 이상 탐지 용도 아님 |
| **LDA / NTM** | 비지도 토픽 모델링 | RecordIO-Protobuf, CSV | 문서 코퍼스에서 잠재 토픽 분포 추출 (LDA=변분베이즈, NTM=신경망 GPU) | 지도 텍스트 분류 정확도가 필요할 때는 BlazingText/BERT 사용 |

---

## 2. 분산 학습 (SMDDP vs SMMP) · GPU 최적화 & Spot 안정성

파운데이션 모델 및 대규모 비전/멀티모달 학습에서 **단일 GPU 메모리의 한계**와 **멀티노드 통신 오버헤드**를 어떻게 극복하는지가 MLA-C01 Domain 2의 핵심 변별력입니다.

### 2.1 데이터 병렬(SMDDP) vs 모델 병렬(SMMP — Tensor/Pipeline/FSDP)

```
[질문 1: 모델 파라미터 + 옵티마이저 + 활성화 메모리가 단일 GPU VRAM(예: 80GB)에 들어가는가?]
   ├── YES (ResNet, BERT, 1B 이하 모델, 또는 QLoRA 4-bit)
   │      → SageMaker Distributed Data Parallel (SMDDP)
   │        · 각 GPU가 모델 전체 사본 보유, 미니배치 데이터를 1/N 분할 처리
   │        · AWS EFA 네트워크 + 최적화된 Ring/Hierarchical AllReduce (PyTorch DDP 대비 고속)
   │        · 주의: Global Batch Size 증가 시 Learning Rate Warmup & Linear/Sqrt Scaling 필요!
   │
   └── NO (7B~70B+ LLM 풀 파인튜닝, 100GB+ 파라미터/옵티마이저 상태)
          → SageMaker Model Parallelism (SMMP v2 — FSDP / Tensor & Pipeline Parallelism)
            · Tensor Parallelism (Intra-node): 행렬 곱셈(MLP/Attention)을 NVLink 연결 GPU 간 분할
            · Pipeline Parallelism (Inter-node): 트랜스포머 레이어 블록을 노드 간 순차 스테이지 분할 (+ Microbatch)
            · ZeRO / FSDP (Sharded Data Parallel): Optimizer 상태·Gradient·Parameter를 GPU 간 샤딩
```

### 2.2 메모리 절약 핵심 기법 4총사 (OOM 해결 치트 시트)

1. **Mixed Precision (`BF16` / `FP16`)**:
   - 가중치와 활성화를 FP32(4바이트) 대신 `BF16`(Brain Float 16, 2바이트)로 연산해 **메모리를 거의 절반으로 줄이고 Tensor Core 속도를 2~3배** 높입니다. (`BF16`은 FP32와 지수부 8비트가 같아 `FP16`과 달리 Loss Scaling 없이도 언더플로우/NaN 발산에 훨씬 강합니다 — Ampere A100 / Hopper H100 권장.)
2. **Gradient Accumulation (기울기 누적)**:
   - GPU VRAM 부족으로 `per_device_batch_size=2`밖에 못 넣을 때, `gradient_accumulation_steps=16`을 주면 **메모리는 배치 2만큼만 쓰면서 수학적으로 `batch_size=32`와 동일한 가중치 업데이트**를 수행합니다.
3. **Activation Checkpointing (Gradient Checkpointing)**:
   - 역전파(Backward)에 필요한 중간 레이어 활성화 텐서를 메모리에 전부 저장하지 않고 버린 뒤 역전파 시 재계산합니다. **연산량은 약 20~30% 늘지만 활성화 메모리를 최대 70% 절감**합니다.
4. **PEFT — LoRA & QLoRA (4-bit NF4)**:
   - 사전 학습된 베이스 모델 가중치는 동결(Freeze)하고 저랭크 행렬 어댑터($W + \Delta W = W + B A$, 전체 파라미터의 < 1%)만 학습합니다. **QLoRA**는 동결된 베이스 가중치를 4-bit NormalFloat로 양자화해 **70B 모델도 소수 GPU에서 파인튜닝** 가능하게 합니다.

### 2.3 Managed Spot Training + Checkpointing (비용 최대 90% 절감)

#### [실전 Lab] Spot 중단에도 끊기지 않는 SageMaker PyTorch Estimator 설정

```python
from sagemaker.pytorch import PyTorch

estimator = PyTorch(
    entry_point="train_llm.py",
    source_dir="./src",
    role=role,
    instance_type="ml.p4d.24xlarge",
    instance_count=2,
    framework_version="2.3",
    py_version="py311",
    # 1) Managed Spot Training 활성화 (최대 70~90% 비용 절감)
    use_spot_instances=True,
    max_run=3600 * 6,        # 순수 학습 실행 상한 (6시간)
    max_wait=3600 * 12,      # Spot 대기 포함 전체 상한 (반드시 max_wait >= max_run!)
    # 2) 체크포인트 S3 동기화: Spot 회수 시 마지막 Epoch부터 재개!
    checkpoint_s3_uri="s3://ml-checkpoints-prod/llm-finetune-v3/",
    checkpoint_local_path="/opt/ml/checkpoints",
    # 3) SMDDP 분산 학습 활성화
    distribution={"smdistributed": {"dataparallel": {"enabled": True}}},
)
```

> **🎯 실전/시험 함정**: `train_llm.py` 코드 내부에서 `/opt/ml/checkpoints` 폴더에 주기적으로 모델·옵티마이저·에폭 상태를 저장하고, 재시작 시 해당 경로에 파일이 존재하면 `load_state_dict()`로 이어 학습(Resume)하는 로직을 구현하지 않으면 Spot 회수 시 매번 Epoch 0부터 다시 시작해 `max_wait`만 소진합니다!

### 2.4 SageMaker Debugger & Profiler — 학습 이상 및 GPU 병목 진단

* **SageMaker Debugger (Built-in Rules)**:
  - `Overfit`: 학습 손실은 계속 감소하는데 검증 손실이 연속 증가할 때 조기 알림/종료.
  - `VanishingGradient` / `ExplodingTensor`: 기울기가 $0$ 또는 `NaN/Inf`로 발산할 때 즉시 `TrainingJob` 자동 Stop → 수만 원짜리 실패 GPU 과금 차단.
  - `LossNotDecreasing`: 학습률(Learning Rate) 오류 등으로 손실 정체 시 조기 중단.
* **SageMaker Profiler**:
  - CPU Utilization vs GPU Utilization 타임라인, DataLoader 대기 시간, AllReduce 통신 지연을 분석합니다.
  - **진단 공식**: `GPU Util < 30%` & `CPU/I/O Wait 높음` → `num_workers` 증가, `pin_memory=True`, **FastFile / FSx for Lustre** 전환, 또는 **Batch Size 증가**가 해법입니다!

---

## 3. HPO · AutoML · 평가 지표 & 정규화 전략

### 3.1 하이퍼파라미터 튜닝(HPO) 4대 전략 비교

| 탐색 전략 | 동작 원리 | 병렬성 | 최적 선택 시나리오 |
| :--- | :--- | :--- | :--- |
| **Bayesian Optimization** | 가우시안 프로세스로 이전 평가 결과를 학습해 유망 영역 집중 탐색 | 낮음~중간 (`max_parallel_jobs` 1~4 권장) | 평가 1회가 비싸고 탐색 공간이 연속형(LR, Dropout, Weight Decay)일 때 |
| **Hyperband** | **Successive Halving**으로 다수 후보를 짧게 돌린 뒤 하위 후보를 **조기 중단(Early Stop)** | **높음** | 다수 Epoch 딥러닝 학습에서 **동일 예산으로 최대 3~5배 많은 후보 탐색 및 GPU 절감** |
| **Random Search** | 무작위 독립 샘플링 (고차원 공간에서 Grid보다 중요 변수 탐색 훨씬 효율적) | **무제한 병렬** | 하이퍼파라미터 수가 많고 대규모 병렬 리소스로 빠르게 훑을 때 |
| **Grid Search** | 모든 조합의 데카르트 곱 전수 탐색 | 높음 | 파라미터 1~2개 이하의 극소규모 결정론적 탐색만 권장 (차원 저주 취약) |

### 3.2 Amazon SageMaker Autopilot (화이트박스 AutoML)

* **두 가지 실행 모드**:
  1. **Ensembling Mode (AutoGluon 기반)**: LightGBM, CatBoost, XGBoost, NeuralNet/TabTransformer를 다층 스태킹(Stacking/Bagging)하여 소·중규모(수백 MB 이하) 정형 데이터에서 매우 빠르게 최고 정확도를 뽑아냅니다.
  2. **HPO Mode**: 대규모 데이터셋에 대해 개별 후보 파이프라인을 생성하고 Bayesian HPO로 튜닝합니다.
* **핵심 차별점**: 완성된 최고 모델만 주는 것이 아니라 **Data Exploration Notebook**과 **Candidate Definition Notebook**(전처리+피처 엔지니어링+학습 코드 전체)을 자동 생성해 ML 엔지니어가 코드를 감사·수정할 수 있습니다.

### 3.3 비즈니스 손실에 정렬된 평가 지표 선택 (시험 최빈출)

| 문제 유형 & 상황 | 잘못된 함정 지표 | 올바른 정답 지표 & 이유 |
| :--- | :--- | :--- |
| **극심한 불균형 이진 분류** (사기 0.2%, 불량 0.5%) | `Accuracy`, `ROC-AUC` (다수 음성 TN 때문에 착시 상향) | **`PR-AUC (Average Precision)`**: 소수 양성 클래스의 정밀도-재현율 곡선 면적 집중 평가 |
| **암 진단 / 보안 침해 탐지** (놓치는 FN 비용 >> 오탐 FP) | `Precision`, `F1-Score` | **`Recall`** 또는 **`F2-Score`** ($\beta=2$, Recall에 4배 가중) |
| **스팸 차단 / VIP 자동 쿠폰** (오탐 FP 비용 >> 미탐 FN) | `Recall`, `F2-Score` | **`Precision`** 또는 **`F0.5-Score`** ($\beta=0.5$, Precision에 가중) |
| **이상치(Outlier)가 많은 주택/배송시간 회귀** | `RMSE` (제곱 오차로 극단 이상치에 과민 반응) | **`MAE`** 또는 **`Huber Loss`** (작은 오차는 L2, 큰 이상치는 선형 L1 처리) |
| **확률 추정 정확도 자체가 중요** (보험 요율, 클릭 확률) | Threshold 0.5 기반 `F1-Score` | **`LogLoss (Binary Cross-Entropy)`** 또는 **`Brier Score`** + Calibration |

### 3.4 편향-분산(Bias-Variance) 진단 & 처방 매트릭스

* **High Bias (과소적합 — Train 오차 높음, Val 오차 높음)**:
  - *원인*: 모델이 너무 단순함 (선형 모델에 비선형 데이터, 과도한 정규화).
  - *해결*: 더 복잡한 모델(Deep NN, XGBoost 트리 깊이 증가), 새 유의미 피처 추가, **L1/L2 정규화 및 Dropout 감소**. *(주의: 학습 데이터를 더 모아도 High Bias는 거의 해결되지 않음!)*
* **High Variance (과적합 — Train 오차 매우 낮음, Val 오차 높음)**:
  - *원인*: 모델이 학습 데이터 노이즈까지 암기함.
  - *해결*: **더 많은 학습 데이터 수집**, **Data Augmentation**, **L1(피처 희소화)/L2(가중치 감쇠)**, **Dropout**, **Early Stopping**, 피처 수 축소(PCA/Feature Selection).

---

## 4. 생성형 AI · Amazon Bedrock 커스터마이징 & 평가

MLA-C01에서는 SageMaker의 전통적 ML뿐만 아니라 **Amazon Bedrock 및 SageMaker JumpStart를 활용한 LLM 엔지니어링 트레이드오프**가 비중 있게 출제됩니다.

### 4.1 LLM 커스터마이징 3단계 의사결정 트리 (RAG vs Fine-Tuning vs CPT)

| 기법 | 주입 대상 | 비용 및 유지보수 | 최적 사용 사례 (시험 정답 시그널) | 치명적 한계 (오답 함정) |
| :--- | :--- | :--- | :--- | :--- |
| **Prompt Engineering + Few-Shot** | 컨텍스트 윈도우 내 지시·예시 | **최저** (학습 0원) | 일반 추론, 분류, 간단한 포맷 제어의 첫 번째 시도 | 컨텍스트 토큰 한계 및 매 호출 입력 토큰 비용 증가 |
| **RAG (`Bedrock Knowledge Bases`)** | **외부 최신 사실·사내 문서 (Facts)** | 낮음~중간 (벡터 DB + 임베딩 동기화) | **자주 변경되는 규정/재고/가격표**, **근거 출처(Citation) 필수**, 환각 최소화 | 모델의 고유 문체·특수 JSON 출력 패턴·복잡한 도메인 추론 교정은 약함 |
| **Supervised Fine-Tuning (SFT / LoRA)** | **행동 양식 · 출력 포맷 · 톤앤매너** | 중간 (라벨 쌍 학습 + 프로비저닝 처리량) | 일관된 XML/JSON 스키마, 특화 분류/요약 스타일, 작은 모델(Haiku/8B)로 대형 모델 수준 스타일 증류 | **최신 팩트 지식 주입용으로 쓰면 지식 노후화 및 환각 위험 큼** |
| **Continued Pre-training (CPT)** | **방대한 비라벨 전문 도메인 언어** | **최고** (대규모 GPU + 전용 처리량) | 수십 GB의 비라벨 법률·생명공학·반도체 코퍼스 자체를 언어 모델에 내재화 | 라벨링된 Q&A 지시 따르기 성능은 이후 SFT 추가 필요 |

### 4.2 Amazon Bedrock Knowledge Bases 고급 RAG 아키텍처

단순 Vector Search만으로는 고유 명사, 상품 코드(`SKU-9942-B`), 최신 약어 검색에서 누락이 발생합니다. Bedrock Knowledge Bases는 다음 고급 RAG 패턴을 관리형으로 제공합니다:

1. **Chunking 전략 선택**:
   - *Fixed-size Chunking*: 균일 토큰(예: 300~512 토큰) + Overlap(10~20%)으로 경계 문맥 단절 방지.
   - *Hierarchical Chunking*: 소형 Child 청크로 정밀 벡터 검색 후, LLM에는 문맥이 풍부한 대형 Parent 청크를 전달.
   - *Semantic Chunking*: 임베딩 유사도 급락 지점을 탐지해 의미 단락 경계로 자동 분할.
2. **Hybrid Search (OpenSearch Serverless Vector + BM25 Keyword) + Reranking**:
   - 의미적 유사성(Dense Vector)과 정확한 키워드/품번 매칭(Sparse BM25)을 결합하고, **Bedrock Rerank (`Cohere Rerank` / `Amazon Rerank`)** 모델로 상위 K개 후보를 재정렬해 컨텍스트 정확도를 극대화합니다.
3. **Metadata Filtering**: `year >= 2025 AND department == 'HR'` 같은 메타데이터 필터로 벡터 검색 범위를 좁혀 검색 속도와 정확성을 동시에 개선합니다.

### 4.3 Amazon Bedrock Guardrails · Intelligent Prompt Routing · Model Evaluation

* **Bedrock Guardrails**:
  - 모든 FM(Anthropic Claude, Amazon Nova, Meta Llama 등) 앞에 독립 안전 계층을 배치합니다.
  - **6대 통제**: Denied Topics(투자 자문 등 금지 주제), Content Filters(혐오/폭력/프롬프트 공격 방어), Word Filters(금지어), **Sensitive Information Filters (PII 마스킹/차단)**, **Contextual Grounding Check (RAG 근거 대비 Grounding/Relevance 점수 검사로 환각 응답 차단)**, Automated Reasoning Checks(논리 검증).
* **Intelligent Prompt Routing**:
  - 동일 모델 패밀리 내 단순 질의(예: 인사말·단순 분류)는 경량 모델(Claude Haiku / Nova Micro)로, 복잡 추론은 대형 모델(Claude Sonnet / Nova Pro)로 자동 라우팅해 **품질 저하 없이 토큰 비용을 최대 30% 절감**합니다.
* **Bedrock Model Evaluation**:
  - **Automatic Evaluation**: ROUGE, BERTScore(유사도), Toxicity, Robustness.
  - **LLM-as-a-Judge**: 심사자 모델이 사용자 루브릭(Correctness, Completeness, **Faithfulness**, Helpfulness)으로 RAG/생성 응답을 정량 채점.
  - **Human Evaluation**: 사내 전문가(Private Workforce)의 A/B 블라인드 평가.

#### [실전 Lab] Boto3를 이용한 Bedrock Guardrails + Contextual Grounding 호출

```python
import boto3

bedrock_rt = boto3.client("bedrock-runtime", region_name="us-east-1")

response = bedrock_rt.converse(
    modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
    messages=[
        {
            "role": "user",
            "content": [
                {"guardContent": {"text": {"text": "RAG 검색 문서: 환불은 구매 후 14일 이내 미개봉 시 가능합니다.", "qualifiers": ["grounding_source"]}}},
                {"guardContent": {"text": {"text": "구매한 지 30일 지났는데 환불 되나요?", "qualifiers": ["query"]}}},
            ],
        }
    ],
    guardrailConfig={
        "guardrailIdentifier": "gr-prod-rag-safety-01",
        "guardrailVersion": "1",
        "trace": "enabled",
    },
)
print(response["output"]["message"]["content"][0]["text"])
```

---

## 5. Domain 2 실전 시험 함정 요약 6선

1. **70B LLM 풀 파인튜닝 중 `CUDA OutOfMemoryError` 발생 (SMDDP 사용 중)** → SMDDP는 모델 전체를 각 GPU에 복제하므로 해결 불가! **SMMP (Tensor + Pipeline Parallelism / FSDP)** 또는 **SageMaker JumpStart QLoRA(4-bit PEFT)**로 전환해야 합니다.
2. **Hyperband와 Bayesian HPO 중 수천 개 Epoch 딥러닝 GPU 비용을 가장 빨리 아끼는 방법** → 성과가 나쁜 실험을 2~3 에폭 만에 조기 종료(Successive Halving)하는 **Hyperband**가 정답입니다.
3. **사기 건수 0.3% 데이터셋에서 `Accuracy 99.7%`, `ROC-AUC 0.97` 모델이 배포 후 사기를 전혀 못 잡는다** → Accuracy와 ROC-AUC의 다수 음성 착시 함정! **PR-AUC** 또는 **F2-Score**를 목적 함수로 재튜닝하고 Precision-Recall 트레이드오프 임계치(Threshold)를 조정해야 합니다.
4. **매주 바뀌는 사내 제품 매뉴얼과 가격표를 LLM에 학습시켜 답변과 출처를 제공해야 한다** → Fine-Tuning은 팩트 주입·최신화·출처 인용에 부적합! **Amazon Bedrock Knowledge Bases(RAG)**가 정석입니다.
5. **RAG 챗봇이 검색된 문서에 없는 내용을 그럴듯하게 지어내어(환각) 고객에게 안내한다** → 프롬프트 지시만 추가하지 말고 **Bedrock Guardrails `Contextual Grounding Check`** 임계치를 적용해 근거 기반이 약한 응답을 자동 차단하세요.
6. **Managed Spot Training이 3시간 돌다가 Spot 회수 후 다시 0%부터 시작해 계속 타임아웃된다** → `checkpoint_s3_uri`만 지정하고 학습 코드 내 `/opt/ml/checkpoints` 저장 및 재시작 **Resume 로드 로직**을 빠뜨린 전형적 실수입니다.


---

## 6. 심화 실전 Lab: Hyperband HPO · SMMP v2 & Bedrock 평가 파이프라인

실제 프로덕션 ML 엔지니어링에서는 **제한된 GPU 예산으로 최고 성능을 뽑는 튜닝 자동화**와 **생성형 AI 품질의 정량적 회귀 검증**이 필수입니다.

### 6.1 SageMaker Hyperband HPO + Early Stopping 실전 코드

```python
from sagemaker.tuner import HyperparameterTuner, ContinuousParameter, IntegerParameter

hyperparameter_ranges = {
    "eta": ContinuousParameter(0.01, 0.3, scaling_type="Logarithmic"),
    "max_depth": IntegerParameter(3, 10),
    "subsample": ContinuousParameter(0.5, 1.0),
    "colsample_bytree": ContinuousParameter(0.5, 1.0),
    "scale_pos_weight": ContinuousParameter(10.0, 100.0),
}

tuner = HyperparameterTuner(
    estimator=xgb_estimator,
    objective_metric_name="validation:aucpr",  # 불균형 데이터: Accuracy 대신 PR-AUC!
    objective_type="Maximize",
    hyperparameter_ranges=hyperparameter_ranges,
    strategy="Hyperband",                     # 저성능 후보 조기 종료로 GPU/CPU 절감
    max_jobs=40,
    max_parallel_jobs=8,                      # Hyperband는 높은 병렬성 활용 가능!
    early_stopping_type="Auto",
)
tuner.fit({"train": train_input, "validation": val_input})
```

### 6.2 LLM 파인튜닝 메모리 계산 치트 시트 (7B 모델 기준)

시험에서 *"단일 A10G(24GB VRAM) GPU에서 7B LLM을 파인튜닝하려는데 OOM이 발생했다. 가장 비용 효율적인 해결책은?"* 같은 문제가 나오면 메모리 계산 공식으로 즉시 판단할 수 있습니다:

* **Full Fine-Tuning (FP32)**: 파라미터(28GB) + 그래디언트(28GB) + AdamW 옵티마이저 상태(56GB) + 활성화 = **~120GB+ VRAM** → 단일 GPU 불가 (`ml.p4d.24xlarge` 8×A100 + **SMMP FSDP/ZeRO** 필요).
* **Mixed Precision (BF16) + LoRA**: 베이스 모델 BF16(14GB) + 소수 LoRA 어댑터/옵티마이저(<1GB) + 활성화 = **~20~28GB VRAM** → A10G(24GB)에서 Activation Checkpointing 적용 시 가능.
* **QLoRA (4-bit NF4 + BF16 Compute + Paged AdamW)**: 베이스 모델 4-bit(**~4GB**) + LoRA(<1GB) + 활성화 = **~10~14GB VRAM** → 단일 `ml.g5.xlarge`(24GB A10G)에서 여유롭게 고속 파인튜닝!

### 6.3 Amazon Bedrock RAG vs Fine-Tuning vs Agents 설계 체크리스트

1. **다단계 도구 호출(API 조회 → 계산 → DB 업데이트)**: 단순 RAG가 아니라 **Amazon Bedrock Agents**가 ReAct(Reasoning + Acting) 프롬프트로 OpenAPI 스키마 Action Group(Lambda)과 Knowledge Bases를 자율 조율합니다.
2. **예측 가능한 고트래픽 LLM 서비스 비용 절감**: On-Demand 토큰 과금보다 **Provisioned Throughput**이 유리해지는 손익분기점을 계산하고, 단순 분류/요약 요청은 **Batch Inference for Bedrock**(On-Demand 대비 **50% 할인**)으로 야간 일괄 처리하세요.
3. **임베딩 모델 차원 및 청킹 최적화**: `Amazon Titan Text Embeddings v2`는 출력 차원(256/512/1024)을 Matryoshka 표현으로 축소해 OpenSearch Serverless 벡터 스토리지와 검색 지연을 최대 75% 절감할 수 있습니다.
