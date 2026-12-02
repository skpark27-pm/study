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
