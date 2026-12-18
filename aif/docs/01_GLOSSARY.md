# 📖 생성형 AI · 머신러닝 & AWS AIF-C01 대백과 용어사전

> **AI PM · 아키텍트 · 엔지니어를 위한 6개 챕터 70+ 핵심 개념·AWS AI 서비스 총정리**  
> 상단 검색창에서 키워드(`RAG`, `Temperature`, `LoRA`, `Clarify`, `Guardrails`, `Textract`, `ROUGE`, `A2I` 등)를 입력해 즉시 필터링하세요.

---

## 제1장. AI · 머신러닝 기초 & 평가 지표

### 1.1 지도 학습 (Supervised Learning) — 분류 vs 회귀
- **분류 (Classification)**: 레이블된 데이터로 이산 범주 예측(이진: 스팸/사기 여부, 다중: 고객 등급).
- **회귀 (Regression)**: 연속된 실수 값 예측(주택 가격, 매출, 수요량).

### 1.2 비지도 학습 (Unsupervised) & 자기지도 학습 (Self-Supervised)
- **비지도 학습**: 레이블 없는 데이터에서 군집화(K-Means), 차원 축소(PCA), 이상 탐지 수행.
- **자기지도 학습**: 대량의 원시 텍스트에서 다음 토큰을 가리고 스스로 맞추며 학습하는 방식으로, **현대 LLM 사전학습(Pre-training)의 핵심 원리**입니다.

### 1.3 강화 학습 (RL) · RLHF · DPO
- **RL**: 에이전트가 환경에서 행동(Action)을 선택해 누적 보상(Reward)을 최대화.
- **RLHF (인간 피드백 기반 강화학습)**: 인간 선호도 평가로 보상 모델을 학습해 LLM을 유용성·안전성에 정렬.
- **DPO (Direct Preference Optimization)**: 별도 보상 모델 없이 선호/비선호 쌍으로 LLM을 직접 정렬해 학습 안정성과 효율을 높인 최신 기법.

### 1.4 과적합 (Overfitting) vs 과소적합 (Underfitting)
- **과적합 (High Variance)**: 학습 정확도는 매우 높으나 검증/테스트에서 급락. 해법: 데이터 증량, L1/L2 정규화, Dropout, Early Stopping, 교차 검증, 모델 단순화.
- **과소적합 (High Bias)**: 학습·검증 모두 성능 저조. 해법: 모델 복잡도 증가, 피처 엔지니어링, 정규화 완화, 학습 시간 연장.

### 1.5 분류 & 회귀 핵심 지표
- **Precision (정밀도)**: 양성 예측 중 실제 양성 비율 — **False Positive 비용이 클 때** 최우선(정상 메일을 스팸으로 차단, 정상 결제를 사기로 차단).
- **Recall (재현율)**: 실제 양성 중 찾아낸 비율 — **False Negative가 치명적일 때** 최우선(암 진단 누락, 사기 거래 미탐).
- **F1 Score**: Precision과 Recall의 조화평균 (불균형 데이터셋 표준).
- **AUC-ROC**: 모든 임계치에서 분류기 분리 성능(1.0 완벽, 0.5 무작위).
- **RMSE vs MAE**: RMSE는 큰 이상치(Outlier)에 강한 페널티, MAE는 이상치에 강건함.

---

## 제2장. 생성형 AI & Transformer 추론 메커니즘

### 2.1 Token · Embedding · Context Window
- **Token**: 모델이 처리하는 하위 단어 단위(영문 평균 ~4글자). 과금과 컨텍스트 한도의 기준.
- **Embedding**: 텍스트·이미지의 의미를 고차원 숫자 벡터로 변환한 표현. 의미가 가까울수록 벡터 코사인 유사도가 높음(RAG 검색의 핵심).
- **Context Window**: 단일 요청에서 모델이 동시에 처리할 수 있는 입력+출력 총 토큰 상한.

### 2.2 Transformer & Self-Attention
- 문장 내 모든 토큰을 순차(RNN)가 아닌 **병렬**로 처리하면서, Self-Attention으로 각 단어가 다른 모든 단어와 갖는 문맥적 연관 가중치를 계산하는 현대 LLM의 핵심 아키텍처.

### 2.3 추론 파라미터 (Temperature · Top-P · Top-K · Stop Sequences)
- **Temperature (`0.0~1.0+`)**: 낮을수록 결정론적·사실적(코드·SQL·법무 RAG), 높을수록 창의적·다양(카피라이팅, 단 환각 위험↑).
- **Top-P (Nucleus Sampling)**: 누적 확률이 $P$에 도달하는 최소 후보 토큰 집합에서만 선택.
- **Top-K**: 확률 상위 정확히 $K$개 토큰만 후보로 제한.
- **Stop Sequences**: 특정 문자열 등장 시 즉시 생성을 중단해 불필요한 출력 토큰 비용을 절감.

### 2.4 생성형 AI 평가 지표 (ROUGE · BLEU · BERTScore · Perplexity)
- **ROUGE (Recall 중심)**: **텍스트 요약(Summarization)** 품질 평가.
- **BLEU (Precision 중심)**: **기계 번역(Translation)** 품질 평가.
- **BERTScore**: 단어 겹침이 아니라 임베딩 기반 **의미적 유사도** 평가(동의어·의역 인정).
- **Perplexity (혼란도)**: 다음 토큰 예측 확신도(**낮을수록 좋음**).

---

## 제3장. 프롬프트 엔지니어링 & FM 커스터마이징

### 3.1 Zero-Shot · Few-Shot · Chain-of-Thought · Prompt Chaining
- **Zero-Shot**: 예시 없이 지시만 전달.
- **Few-Shot**: 2~5개 입출력 예시를 프롬프트에 포함(In-Context Learning)해 형식·정확도 개선.
- **Chain-of-Thought (CoT)**: *"단계별로 생각하라"* 지시로 복합 논리·수학 추론 정확도 향상.
- **Prompt Chaining**: 복잡한 과업을 여러 단계 프롬프트로 분할 연결.

### 3.2 RAG (Retrieval-Augmented Generation) & 청킹(Chunking) 전략
- **RAG**: 외부 사내 최신 문서를 벡터 DB에서 검색해 프롬프트에 주입함으로써 **최신성 확보·환각 감소·출처(Citation) 제공**을 달성.
- **Bedrock Knowledge Bases 4대 청킹**: Fixed-Size(기본 고정 토큰+오버랩), Semantic(의미 전환점 분할), Hierarchical(작은 자식 청크로 정밀 검색 후 큰 부모 청크를 LLM에 전달), No Chunking(단문 FAQ).

### 3.3 Fine-Tuning (LoRA/PEFT) vs Continued Pre-Training (CPT)
- **Instruction Fine-Tuning**: 레이블된 `(프롬프트-정답)` JSONL 데이터로 특정 작업 행동·스타일·출력 형식을 미세조정. **PEFT/LoRA**는 기존 가중치를 동결하고 소형 어댑터만 학습해 비용을 대폭 절감.
- **Continued Pre-Training (CPT)**: 대규모 비레이블 도메인 코퍼스로 전문 분야(법률·의료·반도체) 언어 자체를 추가 학습. 비용·연산량 최대.

---

## 제4장. AWS 생성형 AI & 관리형 AI 서비스 지도

### 4.1 Amazon Bedrock & Amazon Nova
- **Amazon Bedrock**: 서버리스 멀티 FM API 플랫폼(Amazon Nova, Anthropic Claude, Meta Llama 등) + Knowledge Bases(RAG) + Agents + Guardrails + Model Evaluation.
- **Amazon Nova**: AWS 자체 개발 차세대 프론티어 멀티모달 파운데이션 모델 패밀리.

### 4.2 Amazon Q Business & Amazon Q Developer
- **Amazon Q Business**: 사내 S3·SharePoint·Slack·Confluence와 ACL 권한을 유지하며 연결되는 엔터프라이즈 생성형 AI 업무 비서.
- **Amazon Q Developer**: IDE·CLI·AWS 콘솔·SageMaker Unified Studio에 통합된 개발자용 코드 생성·디버깅·보안 스캔 AI 비서.

### 4.3 AWS 사전 학습 관리형 AI 서비스 9대 핵심 (매칭 시험 최빈출)
- **Amazon Comprehend**: 자연어 처리(NLP) — 감성 분석, 개체명 인식, 핵심 구문, PII 탐지.
- **Amazon Textract**: 스캔 PDF/이미지에서 텍스트·손글씨·**표(Table)·양식(Key-Value)** 추출(단순 OCR 이상).
- **Amazon Rekognition**: 이미지·영상 객체/얼굴 인식, **유해 콘텐츠 검열(Content Moderation)**.
- **Amazon Transcribe**: 음성 → 텍스트 변환(STT), 화자 분리, PII 마스킹.
- **Amazon Polly**: 텍스트 → 자연스러운 신경망 음성 합성(TTS).
- **Amazon Translate**: 실시간/배치 다국어 신경망 번역.
- **Amazon Lex**: 음성·텍스트 대화형 챗봇/콜센터 IVR (Intent·Utterance·Slot).
- **Amazon Personalize**: 실시간 개인화 상품/콘텐츠 추천 엔진.
- **Amazon Kendra**: 사내 사일로 문서 대상 엔터프라이즈 시맨틱 검색.

### 4.4 Amazon SageMaker AI & Unified Studio 8대 핵심 컴포넌트
- **JumpStart**: 원클릭 사전학습 FM/ML 모델 허브.
- **Canvas**: 비개발자(비즈니스 분석가)용 **노코드(No-Code)** AutoML & FM UI.
- **Data Wrangler**: 시각적 데이터 정제·피처 엔지니어링.
- **Ground Truth**: 인간+능동학습 기반 데이터 레이블링.
- **Feature Store**: 학습(오프라인)·추론(온라인) 공용 중앙 피처 저장소.
- **Pipelines**: MLOps CI/CD 자동화 오케스트레이션.
- **Clarify**: 학습 전/후 **편향(Bias) 탐지** & **SHAP 설명 가능성**.
- **Model Monitor**: 운영 엔드포인트의 **데이터·모델 품질·편향·피처 기여도 드리프트(Drift)** 실시간 감시.

---

## 제5장. 책임 있는 AI (Responsible AI) & 투명성 도구

### 5.1 AWS Responsible AI 8대 핵심 차원
- **Fairness(공정성)**, **Explainability(설명가능성)**, **Privacy & Security(프라이버시·보안)**, **Safety(안전성)**, **Controllability(제어가능성)**, **Veracity & Robustness(진실성·견고성)**, **Governance(거버넌스)**, **Transparency(투명성)**.

### 5.2 SageMaker Model Cards vs AWS AI Service Cards
- **SageMaker Model Cards**: **고객이 직접 만든** 커스텀 ML 모델의 용도·위험·평가 결과를 기록하는 거버넌스 문서.
- **AWS AI Service Cards**: **AWS가 제공하는 관리형 AI 서비스**(Rekognition, Textract, Nova 등)의 작동 방식·한계·책임 사용 가이드를 담은 AWS 공식 투명성 문서.

### 5.3 Amazon Augmented AI (Amazon A2I)
- 모델 예측 신뢰도가 임계치 미만이거나 무작위 감사 대상일 때 **인간 검토자(Human-in-the-Loop)**에게 작업을 자동 라우팅하는 워크플로 서비스(Textract·Rekognition 네이티브 연동 + 사내/외부 인력 풀 지원).

---

## 제6장. AI 보안 · Guardrails · 컴플라이언스

### 6.1 Amazon Bedrock Guardrails 6대 통제
- **Content Filters**(유해 콘텐츠 + Prompt Attack 인젝션/탈옥 차단), **Denied Topics**(금지 주제), **Word Filters**(금지어), **Sensitive Info/PII**(마스킹/차단), **Contextual Grounding**(RAG 환각·관련성 검증), **Automated Reasoning Checks**(수학적 형식 검증으로 비즈니스 정책 위반 99% 정확 검증).

### 6.2 AI 보안·감사 4대 AWS 거버넌스 도구
- **AWS Audit Manager**: **AWS Generative AI Best Practices Framework** 내장 — Bedrock/SageMaker 규제 감사 증적 자동 수집.
- **AWS Artifact**: AWS 자체의 SOC/ISO(ISO 42001 포함)/PCI 인증 보고서 온디맨드 다운로드.
- **Amazon Macie**: S3 학습/RAG 버킷 내 PII 민감정보 자동 탐지.
- **Bedrock Model Invocation Logging**: 프롬프트·응답·토큰 감사 로그를 암호화된 CloudWatch/S3에 기록 (기본 비활성화, 고객 제어).


---

## 제7장. ML 기초 · 평가 지표 · SageMaker 생태계 심화

### 7.1 Supervised vs Unsupervised vs Reinforcement Learning (RLHF)
- **핵심 정의**: 정답 레이블이 있는 **지도 학습(Supervised: 분류/회귀)**, 레이블 없이 패턴을 군집·차원 축소하는 **비지도 학습(Unsupervised: K-Means, PCA)**, 그리고 환경과의 보상(Reward) 상호작용으로 정책을 학습하는 **강화 학습(RL: DeepRacer, RLHF)** 입니다.
- **실전/시험 함정**: LLM을 인간의 가치·안전 기준에 맞추는 **RLHF (Reinforcement Learning from Human Feedback)** 는 강화 학습과 지도 미세조정의 결합입니다.

### 7.2 Confusion Matrix · Precision vs Recall · F1-Score · ROC-AUC
- **핵심 정의**: 분류 모델의 4대 예측 결과(`TP, FP, TN, FN`)에서 파생되는 평가 지표입니다.
  - **Precision (정밀도)**: `TP / (TP + FP)` — 모델이 양성이라 한 것 중 실제 양성 비율 (**스팸 메일 분류**처럼 False Positive 비용이 클 때 중시).
  - **Recall (재현율)**: `TP / (TP + FN)` — 실제 양성 중 모델이 찾아낸 비율 (**암 진단·사기 탐지**처럼 놓치면 치명적인 False Negative 방지에 필수).
  - **F1-Score**: Precision과 Recall의 조화 평균 (불균형 데이터셋 표준).
  - **RMSE / MAE / R²**: 회귀(Regression) 연속값 예측 모델의 오차 측정 지표.

### 7.3 Overfitting vs Underfitting (Bias-Variance Tradeoff)
- **핵심 정의**: 훈련 데이터에 과도하게 맞춰져 새 데이터 일반화에 실패하는 **과적합(Overfitting: High Variance)** 과, 모델이 너무 단순해 훈련 데이터조차 못 맞추는 **과소적합(Underfitting: High Bias)** 입니다.
- **해결책**: Overfitting → **더 많은 학습 데이터, Dropout, L1/L2 Regularization, Early Stopping, 교차 검증(Cross-Validation)** / Underfitting → **더 복잡한 모델, 피처 엔지니어링, 학습 Epoch 증가**.

### 7.4 Amazon SageMaker Unified Studio · Autopilot · Data Wrangler · Clarify
- **핵심 정의**: 데이터 전처리(**Data Wrangler**), 노코드 AutoML(**SageMaker Autopilot**), 편향성·SHAP 설명 가능성(**SageMaker Clarify**), 드리프트 감시(**Model Monitor**), 피처 재사용(**Feature Store**)으로 이어지는 엔드투엔드 ML 플랫폼입니다.
- **실전/시험 함정**: "비전문가 분석가가 CSV 데이터만으로 최적의 분류 모델을 자동 탐색·학습하고 설명 가능성까지 확보하라" → **SageMaker Autopilot (Canvas)** + **Clarify**가 정답입니다.

### 7.5 SageMaker JumpStart vs Amazon Bedrock
- **핵심 정의**: 오픈소스/서드파티 모델(Llama, Falcon, Stable Diffusion)의 **가중치와 전용 EC2 GPU 인스턴스를 직접 제어·호스팅**해야 할 때는 **SageMaker JumpStart**, 서버리스 API 호출만으로 파운데이션 모델을 소비하려면 **Amazon Bedrock**을 선택합니다.

### 7.6 AWS Inferentia2 & AWS Trainium2 (커스텀 AI 실리콘)
- **핵심 정의**: GPU 비용을 대폭 절감하기 위해 AWS가 자체 설계한 딥러닝 **추론 전용 칩(Inferentia2 — `Inf2` 인스턴스)** 과 **학습 전용 칩(Trainium2 — `Trn2` 인스턴스)** 입니다.

---

## 제8장. 생성형 AI · Bedrock · Prompt Engineering · 에이전트 심화

### 8.1 Transformer Self-Attention · Tokens · Context Window
- **핵심 정의**: 입력 시퀀스의 모든 토큰 간 관계를 병렬로 계산하는 **Self-Attention** 메커니즘과, 모델이 한 번에 기억·처리할 수 있는 최대 입력+출력 토큰 한도인 **Context Window**입니다.
- **실전/시험 함정**: Context Window가 200K 토큰이더라도 중간 정보 손실(Lost in the Middle)과 비용·지연 증가 때문에 대량 사내 문서는 전체 프롬프트 주입 대신 **RAG(청킹 + 벡터 검색)** 를 사용합니다.

### 8.2 Inference Parameters (`temperature` · `top_p` · `top_k` · `stop_sequences`)
- **핵심 정의**: 다음 토큰 확률 분포의 샘플링을 제어하는 추론 파라미터입니다.
  - **`temperature` (0~1+)**: 낮을수록(`0.0~0.2`) 가장 확률 높은 결정론적 답변(코드·SQL·사실 요약), 높을수록(`0.7~1.0`) 창의적 브레인스토밍.
  - **`top_p` (Nucleus Sampling)**: 누적 확률 상위 `p`% 토큰 풀에서만 선택.
  - **`top_k`**: 확률 상위 `k`개 토큰만 후보로 제한.

### 8.3 Prompt Engineering 5대 기법 (Zero-Shot · Few-Shot · CoT · System Prompt · Prompt Chaining)
- **핵심 정의**:
  - **Zero-Shot**: 예시 없이 지시만 전달.
  - **Few-Shot**: 입출력 예시 2~5개를 프롬프트에 포함해 출력 포맷·분류 기준 정렬.
  - **Chain-of-Thought (CoT)**: `"단계별로 생각해 보자(Let's think step by step)"` 로 다단계 논리/수학 추론 정확도 향상.
  - **Prompt Chaining**: 복잡한 작업을 작은 하위 프롬프트 단계로 분해해 이전 출력을 다음 입력으로 전달.

### 8.4 Prompt Injection · Jailbreaking · Data Poisoning
- **핵심 정의**: 악의적 입력으로 시스템 프롬프트를 무력화하거나 기밀을 탈취하는 **Prompt Injection(직접/간접)**, 안전 필터를 우회하는 **Jailbreaking**, 학습/RAG 데이터에 오염된 샘플을 심는 **Data Poisoning**입니다.

### 8.5 Amazon Bedrock Knowledge Bases (RAG) & Chunking Strategies
- **핵심 정의**: S3 문서를 자동 청킹·임베딩(Titan Embeddings / Cohere Embed)해 벡터 DB(OpenSearch Serverless, Aurora pgvector, Pinecone)에 적재하고, 질의 시 출처(Citation)와 함께 답변을 생성하는 완전 관리형 RAG입니다.
- **청킹 전략**: Fixed-size(고정 크기), Hierarchical(계층형: 부모-자식 청크로 문맥과 정밀도 동시 확보), Semantic(의미 경계 기반 분할).

### 8.6 Amazon Bedrock Agents & Flows & Action Groups
- **핵심 정의**: 사용자 요청을 스스로 분해(ReAct 추론 루프)해 **Knowledge Bases(검색)** 와 **Action Groups(OpenAPI 스키마 + AWS Lambda 실행)** 를 호출하여 실제 업무(예: 항공권 예약, 환불 처리)를 완수하는 자율 에이전트입니다.

### 8.7 Model Customization Ladder (Prompt → RAG → CPT → Fine-Tuning → Pre-training)
- **핵심 정의**: 비용과 난이도가 낮은 **Prompt Engineering** → 최신/비공개 지식 주입 **RAG** → 도메인 비지도 적응 **Continued Pre-training (CPT)** → 특정 어조/작업 최적화 **Fine-Tuning** → **From-Scratch Pre-training** 순서의 비용·효과 사다리입니다.
- **실전/시험 함정**: Bedrock에서 **Fine-Tuning**을 하면 **Provisioned Throughput(유료 전용 처리량)** 구매가 필수인 경우가 많고 실시간 사내 데이터 반영에 부적합하므로, 최신 데이터 반영은 항상 **RAG**가 정답입니다.

### 8.8 ROUGE · BLEU · BERTScore · LLM-as-a-Judge (Bedrock Model Evaluation)
- **핵심 정의**: 요약 품질(**ROUGE**), 기계 번역(**BLEU**), 임베딩 의미 유사도(**BERTScore**), 그리고 대규모 평가 자동화(**LLM-as-a-Judge** + **Human Evaluation**)를 결합한 생성형 AI 평가 체계입니다.

---

## 제9장. AWS 관리형 AI 서비스 & 책임 있는 AI (Responsible AI)

### 9.1 Amazon Q Business & Amazon Q Developer
- **핵심 정의**: 사내 40+ 커넥터(Slack, Jira, Confluence, S3, SharePoint)와 Entra ID/ACL 권한을 연동해 임직원 질의에 답하는 **Q Business**와, IDE/CLI에서 코드 생성·보안 취약점 스캔·Java/IaC 업그레이드를 지원하는 **Q Developer**입니다.

### 9.2 Amazon Textract · Comprehend · Rekognition · Transcribe · Polly · Translate · Kendra
- **핵심 정의**: AWS 사전 학습 AI 서비스 7종입니다.
  - **Textract**: 스캔 문서/PDF에서 텍스트 + 표(Table) + 양식(Form) 키-값 추출 (단순 OCR 이상).
  - **Comprehend / Comprehend Medical**: NLP 감성 분석, 개체명(NER), PII 탐지, 의료 엔티티 추출.
  - **Rekognition**: 이미지/비디오 객체·얼굴·부적절 콘텐츠(Content Moderation) 탐지.
  - **Transcribe**: 음성-텍스트(STT) + 화자 분리(Speaker Diarization) + 커스텀 어휘/PII 마스킹.
  - **Polly**: 텍스트-음성(TTS) 신경망 합성.
  - **Translate**: 실시간/배치 다국어 신경망 번역.
  - **Kendra**: ML 기반 엔터프라이즈 지능형 검색 엔진.

### 9.3 Responsible AI 6대 핵심 차원 & Model Cards / Service Cards
- **핵심 정의**: 공정성(**Fairness**), 설명 가능성(**Explainability**), 개인정보·보안(**Privacy & Security**), 안전성(**Safety**), 제어 가능성(**Controllability**), 진실성·강건성(**Veracity & Robustness**), 투명성(**Transparency** — **AWS AI Service Cards** & **SageMaker Model Cards** 제공)입니다.

### 9.4 Bedrock Data Privacy Guarantee (Zero-Retention & No Training)
- **핵심 정의**: Amazon Bedrock을 통해 전송되는 고객의 프롬프트, 완성(Completion), 파인튜닝 데이터는 **절대 기본 파운데이션 모델(Anthropic/Meta/Amazon 등) 학습에 재사용되지 않으며**, 모델 제공자(서드파티)와 공유되지 않고 고객의 AWS 리전 내부에만 머무릅니다.

### 9.5 Amazon Bedrock Provisioned Throughput vs On-Demand vs Batch Inference
- **핵심 정의**: 토큰당 종량제 **On-Demand**, 대량·고정 지연시간 SLA 또는 커스텀(Fine-tuned) 모델 서빙용 시간당 약정 **Provisioned Throughput**, 그리고 비동기 대용량 일괄 처리 시 **On-Demand 대비 50% 할인**되는 **Batch Inference**입니다.
