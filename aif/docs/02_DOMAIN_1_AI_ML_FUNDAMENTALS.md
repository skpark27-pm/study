# 🧠 Domain 1: AI & 머신러닝 기초와 실무 활용 (20%)

> **모든 문제에 LLM을 쓰면 비용과 오류가 폭발한다 — 전통 ML과 생성형 AI를 정확히 구분하고 비즈니스 지표를 설계하는 기초 체력**  
> **Task 1.1** 기본 AI/ML 개념과 용어 · **Task 1.2** 실용적 AI 유스케이스 판별 · **Task 1.3** ML 개발 수명주기(MLOps)  
> 공식 참조: [AWS Well-Architected ML Lens](https://docs.aws.amazon.com/wellarchitected/latest/machine-learning-lens/machine-learning-lens.html) · [SageMaker Autopilot Metrics](https://docs.aws.amazon.com/sagemaker/latest/dg/autopilot-metrics-validation.html)

---

## 1. AI 계층 구조 & 머신러닝 3대 학습 패러다임

```text
AI (인공지능: 인간의 지능을 모방하는 모든 기술)
 └─ ML (머신러닝: 명시적 규칙 없이 데이터에서 패턴 학습)
     └─ Deep Learning (딥러닝: 다층 인공신경망 기반 표현 학습)
         └─ Generative AI (생성형 AI: 대규모 Transformer/Diffusion으로 텍스트·이미지·코드 생성)
```

<figure class="textbook-figure">
  <img src="./assets/images/02_ml_paradigms_metrics.svg" alt="머신러닝 3대 학습 패러다임, 과적합 해법 및 생성형 AI 평가 지표" />
  <figcaption><strong>[그림 2]</strong> 지도·비지도/자기지도·강화학습(RLHF/DPO) 비교, 과적합·과소적합 해결 공식, 그리고 전통 ML vs 생성형 AI 평가 지표 매핑</figcaption>
</figure>

### 1.1 언제 전통 ML을 쓰고, 언제 생성형 AI를 쓸 것인가? (AI PM 핵심 의사결정)

| 비즈니스 문제 | 최적 접근법 | 이유 & 추천 AWS 서비스 |
| :--- | :---: | :--- |
| **정형 표(Tabular) 데이터로 고객 이탈률·신용 점수·수요량 예측** | **전통 지도 학습 (ML)** | XGBoost/LightGBM이 LLM보다 정확도↑ · 지연 100배↓ · 비용 1,000배↓ (**SageMaker Canvas / Autopilot**) |
| **실시간 결제 사기 탐지 / 개인화 상품 추천** | **특화 관리형 AI** | 도메인 특화 파이프라인 내장 (**Amazon Fraud Detector / Personalize**) |
| **비정형 사내 문서 요약 · 고객 질의응답 · 코드 생성 · 멀티모달 분석** | **생성형 AI (FM)** | 비정형 언어 이해와 생성에 압도적 (**Amazon Bedrock / Amazon Q**) |
| **스캔된 세금계산서·계약서에서 표(Table)와 키-값 항목 추출** | **전용 문서 AI** | 고정밀 OCR + 레이아웃 파싱 (**Amazon Textract**) |

---

## 2. 과적합 vs 과소적합 & 비즈니스 평가 지표 선택 공식

### 2.1 과적합(Overfitting) vs 과소적합(Underfitting)

- **과적합 (Low Bias, High Variance)**: 학습 데이터 정확도 99%, 검증 데이터 정확도 64%. 모델이 노이즈까지 암기해 일반화에 실패한 상태.
  - **해결책**: ① 더 많은 다양한 학습 데이터 확보, ② **L1/L2 정규화(Regularization)**, ③ **Dropout**, ④ **Early Stopping**, ⑤ $k$-Fold 교차 검증, ⑥ 모델 단순화.
- **과소적합 (High Bias, Low Variance)**: 학습 데이터와 검증 데이터 모두 정확도 55%. 모델이 패턴을 포착하기에 너무 단순한 상태.
  - **해결책**: ① 더 복잡한 모델 선택, ② 유의미한 **피처 엔지니어링(Feature Engineering)** 추가, ③ 정규화 강도 완화, ④ 충분한 에포크 학습.

### 2.2 혼동 행렬(Confusion Matrix) 지표 — PM이 반드시 구분해야 할 트레이드오프

| 지표 | 수식 의미 | 최우선 적용 시나리오 (시험·실무 단골) |
| :--- | :--- | :--- |
| **Accuracy (정확도)** | 전체 중 맞춘 비율 | 클래스 균형(50:50)일 때만 유효. **99:1 사기 탐지에서는 함정 지표!** |
| **Precision (정밀도)** | 양성 예측 중 실제 양성 | **False Positive(오탐) 비용이 막대할 때** — 정상 고객 카드 정지, 중요 업무 메일 스팸 처리 방지 |
| **Recall (재현율)** | 실제 양성 중 탐지 비율 | **False Negative(미탐)가 치명적일 때** — 암 조기 검진, 금융 사기·보안 침입 탐지 |
| **F1 Score** | Precision과 Recall 조화평균 | 불균형 데이터에서 오탐과 미탐 균형이 모두 중요할 때 |
| **AUC-ROC** | 임계치 전반의 분리력 | 1.0 완벽, 0.5 무작위. 모델 간 전반적 분류 성능 비교 표준 |
| **RMSE vs MAE** | 회귀 오차 크기 | 큰 오차(이상치)에 강한 페널티가 필요하면 **RMSE**, 이상치 영향을 줄이려면 **MAE** |

---

## 3. ML 개발 수명주기(MLOps) & AWS 3계층 AI/ML 스택

<figure class="textbook-figure">
  <img src="./assets/images/06_aws_ai_ml_service_map.svg" alt="AWS AI/ML 서비스 3계층 스택 지도" />
  <figcaption><strong>[그림 6]</strong> Layer 1(API 관리형 AI 서비스) · Layer 2(Amazon SageMaker AI &amp; Unified Studio) · Layer 3(Trainium/Inferentia/GPU 인프라) 전체 서비스 지도</figcaption>
</figure>

### 3.1 ML 수명주기 7단계 & 대응 SageMaker 도구 (순서 배열 문항 핵심!)

1. **비즈니스 문제 정의 (Business Goal & Framing)**: KPI와 ML 지표 연결.
2. **데이터 수집 & 탐색 (Data Ingestion & EDA)**: S3, AWS Glue, Athena.
3. **데이터 정제 · 레이블링 · 피처 엔지니어링**: **SageMaker Data Wrangler**(시각적 전처리), **SageMaker Ground Truth**(인간+능동학습 레이블링), **SageMaker Feature Store**(피처 재사용).
4. **모델 학습 & 튜닝 (Training & Hyperparameter Tuning)**: **SageMaker JumpStart**(사전학습 모델), **SageMaker Canvas**(비개발자 노코드 AutoML), **AWS Trainium**.
5. **모델 평가 & 편향 검증 (Evaluation & Bias Check)**: **SageMaker Clarify**(학습 전/후 편향 탐지 & SHAP).
6. **배포 & 추론 (Deployment & Inference)**:
   - **Real-Time Endpoint**: 저지연 상시 트래픽 (ms 응답).
   - **Serverless Inference**: 간헐적·예측 불가 트래픽 (유휴 시 비용 \$0, 콜드스타트 허용).
   - **Asynchronous Inference**: 대용량 페이로드(최대 1GB)·장시간 처리(최대 1시간) 큐 기반.
   - **Batch Transform**: 수백만 건 오프라인 일괄 추론 (엔드포인트 상시 유지 불필요).
7. **모니터링 & 재학습 (Monitoring & CI/CD)**: **SageMaker Model Monitor**(4대 드리프트 감시) + **SageMaker Pipelines**(재학습 자동화).

### 3.2 실전 매칭 요약: AWS 관리형 AI 서비스 한눈에 보기

| 업무 요구사항 | 정답 AWS 서비스 |
| :--- | :--- |
| 고객 리뷰 텍스트의 긍정/부정 감성 분석 및 PII 탐지 | **Amazon Comprehend** |
| 스캔된 PDF 영수증·보험 청구서에서 표(Table)와 항목(Key-Value) 추출 | **Amazon Textract** |
| 업로드된 사용자 이미지/영상에서 부적절한 유해 콘텐츠 자동 검열 | **Amazon Rekognition** |
| 고객센터 통화 녹음(음성)을 텍스트로 변환하고 화자 분리 | **Amazon Transcribe** |
| 텍스트 뉴스 기사를 자연스러운 신경망 음성으로 읽어주기 | **Amazon Polly** |
| 다국어 고객 문의 실시간 자동 번역 | **Amazon Translate** |
| 음성·채팅 예약 봇(Intent/Slot 대화 흐름) 구축 | **Amazon Lex** |
| 이커머스 실시간 개인화 상품 추천 | **Amazon Personalize** |
| 사내 여러 저장소에 흩어진 문서를 자연어 질문으로 시맨틱 검색 | **Amazon Kendra** (또는 생성형 요약 포함 시 **Amazon Q Business**) |


---

## 5. 실전 ML 평가 지표 & 하이퍼파라미터 튜닝 심화 (Deep-Dive)

### 5.1 비즈니스 시나리오별 최적 평가 지표 선택 매트릭스

| 문제 유형 / 비즈니스 시나리오 | 오분류 비용(Cost of Error) | 최우선 선택 지표 | 시험 함정 (피해야 할 지표) |
| :--- | :--- | :--- | :--- |
| **암 조기 진단 / 신용카드 사기 탐지** | 실제 양성을 놓치면(FN) 치명적 | **Recall (재현율)** / **PR-AUC** | 단순 **Accuracy(정확도)** (99% 정상 데이터면 무조건 정상 찍어도 99% 나옴!) |
| **스팸 메일 필터 / 어린이 유해물 차단** | 정상을 오탐(FP)하면 중요 메일 누락 | **Precision (정밀도)** | Recall만 높이면 정상 메일까지 전부 스팸 처리됨 |
| **불균형 다중/이진 분류 균형 평가** | FP와 FN 모두 중요 | **F1-Score** / **ROC-AUC** | Accuracy 단독 사용 |
| **주택 가격 / 수요 예측 (연속값)** | 큰 오차(이상치)에 민감한 패널티 필요 | **RMSE** (제곱 오차라 이상치에 민감) vs **MAE** (이상치에 강건) | R²만 보고 과적합 여부 간과 |

### 5.2 SageMaker vs Bedrock vs JumpStart vs Q 서비스 선택 결정 트리

1. **사내 문서/Slack/Jira를 연결해 직원용 AI 비서를 코드 없이 1일 만에 구축**: → **Amazon Q Business**
2. **REST API로 Claude/Nova/Llama를 호출하고 S3 기반 관리형 RAG + 가드레일 적용**: → **Amazon Bedrock (Knowledge Bases + Guardrails)**
3. **오픈소스 모델(Llama 3, Mistral)을 전용 EC2 GPU에 올려 가중치·커스텀 추론 컨테이너를 직접 제어**: → **Amazon SageMaker JumpStart**
4. **표 형태(Tabular) CSV 데이터로 이탈 예측/매출 예측 모델을 코딩 없이 학습**: → **Amazon SageMaker Canvas / Autopilot**
