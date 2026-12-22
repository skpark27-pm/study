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


---

## 6. MLOps 수명주기 실전 Boto3 & SageMaker 파이프라인 Lab

실제 엔터프라이즈 AI/ML 프로젝트에서는 모델 학습 코드 자체보다 **데이터 일관성(Feature Store), 편향 검증(Clarify), 무중단 배포(Production Variants), 운영 드리프트 탐지(Model Monitor)** 를 연결하는 MLOps 파이프라인이 성패를 좌우합니다.

### 6.1 SageMaker Feature Store + Endpoint 다중 변형(Canary / Shadow) 배포 패턴

```python
import boto3
import json

sm_client = boto3.client("sagemaker", region_name="ap-northeast-2")
fs_runtime = boto3.client("sagemaker-featurestore-runtime", region_name="ap-northeast-2")
sm_runtime = boto3.client("sagemaker-runtime", region_name="ap-northeast-2")

# 1. Online Feature Store에서 실시간 추론용 최신 피처 조회 (Training-Serving Skew 방지)
feature_resp = fs_runtime.get_record(
    FeatureGroupName="customer-churn-features-v2",
    RecordIdentifierValueAsString="CUST-90412",
    FeatureNames=["tx_count_30d", "avg_ticket_krw", "support_tickets_7d"]
)
features = {item["FeatureName"]: float(item["ValueAsString"]) for item in feature_resp["Record"]}

# 2. EndpointConfig에 Champion(90%) vs Challenger(10%) 카나리 트래픽 분할 정의
#    (Shadow 배포 시에는 ProductionVariants 외에 ShadowProductionVariants 사용)
endpoint_config = sm_client.create_endpoint_config(
    EndpointConfigName="churn-prod-canary-2026-12",
    ProductionVariants=[
        {
            "VariantName": "ChampionV1",
            "ModelName": "churn-xgboost-v1",
            "InitialInstanceCount": 2,
            "InstanceType": "ml.m5.xlarge",
            "InitialVariantWeight": 0.9,
        },
        {
            "VariantName": "ChallengerV2",
            "ModelName": "churn-xgboost-v2",
            "InitialInstanceCount": 1,
            "InstanceType": "ml.m5.xlarge",
            "InitialVariantWeight": 0.1,
        },
    ],
    DataCaptureConfig={
        "EnableCapture": True,
        "InitialSamplingPercentage": 100,
        "DestinationS3Uri": "s3://mlops-datacapture-prod/churn/",
        "CaptureOptions": [{"CaptureMode": "Input"}, {"CaptureMode": "Output"}],
        "KmsKeyId": "arn:aws:kms:ap-northeast-2:111122223333:key/mrk-mlops-cmk",
    },
)

# 3. 실시간 추론 호출 (필요 시 TargetVariant 지정으로 특정 버전 테스트 가능)
pred = sm_runtime.invoke_endpoint(
    EndpointName="churn-prod-endpoint",
    ContentType="application/json",
    Body=json.dumps({"instances": [list(features.values())]}),
)
```

> **아키텍트 설계 포인트**: `DataCaptureConfig` 를 활성화해야 **SageMaker Model Monitor** 가 실시간 입력/출력 페이로드를 S3에서 읽어 베이스라인 대비 **Data Quality Drift** 를 자동 계산할 수 있습니다. 또한 민감 데이터 캡처 버킷에는 반드시 **KMS CMK** 암호화를 적용해야 합니다.

### 6.2 SageMaker Pipelines 조건부 모델 승인 게이트 (ConditionStep)

1. **Processing Step**: AWS Glue / SageMaker Data Wrangler 스크립트로 결측치 대체·이상치 클리핑·학습/검증/테스트(70/15/15) 분할 수행.
2. **Training + Tuning Step**: Spot Instance(`EnableManagedSpotTraining=True`)를 활용해 학습 비용을 최대 **70~90%** 절감하며 하이퍼파라미터 튜닝 실행.
3. **Evaluation + Clarify Step**: 검증 세트 F1/AUC 산출 및 보호 속성(성별·연령) 편향 임계치(`Disparate Impact >= 0.8`) 검증.
4. **Condition Step (Quality Gate)**: `F1 >= 0.88` AND `DI >= 0.8` 를 모두 만족할 때만 **SageMaker Model Registry** 에 `PendingManualApproval` 상태로 등록하고, 미달 시 Slack/SNS로 실패 알림을 발송해 불량 모델의 프로덕션 유입을 원천 차단합니다.

---

## 7. SageMaker 추론 엔드포인트 4종 & AI 실리콘(Trainium2/Inferentia2) 트레이드오프

### 7.1 4대 SageMaker 추론 옵션 정밀 비교

| 추론 옵션 | 최대 페이로드 | 최대 처리 시간 | 콜드 스타트 | 과금 방식 | 최적 워크로드 & 시험 시그널 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Real-Time Inference** | 25 MB | 60초 | **없음 (상시 기동)** | 인스턴스 시간당 (Auto Scaling) | 밀리초 단위 SLA가 필수인 **24/7 실시간 API** (결제 사기 탐지, 실시간 추천) |
| **Serverless Inference** | 4 MB | 60초 | **있음 (수초~수십초)** | 요청 처리 시간 + 메모리 | **간헐적·예측 불가** 트래픽, 야간/주말 유휴 시간이 긴 사내 도구 (**유휴 비용 \$0**) |
| **Asynchronous Inference** | **1 GB** | **1시간** | 0으로 축소 가능 (Scale-to-Zero) | 인스턴스 가동 시간 | **대용량 영상/오디오/고해상도 PDF** 처리, 장시간 대기열(SQS) 기반 추론 |
| **Batch Transform** | 무제한 (S3 파일) | 수 시간~수 일 | 배치 시작 시 프로비저닝 | 작업 실행 시간만 과금 | **오프라인 일괄 스코어링** (매일 새벽 전체 고객 1,000만 명 이탈 확률 재계산) |

### 7.2 AWS 커스텀 AI 실리콘 vs NVIDIA GPU 선택 가이드

| 컴퓨트 패밀리 | 칩셋 / 주 용도 | 강점 | 선택 기준 (FinOps & 성능) |
| :--- | :--- | :--- | :--- |
| **EC2 `Trn1` / `Trn2`** | **AWS Trainium / Trainium2** (딥러닝 **학습** 전용) | NVIDIA GPU 대비 동일 학습 비용 최대 **50% 절감**, 대규모 클러스터 EFA 고속 인터커넥트 | 수십억~수천억 파라미터 FM/LLM **사전학습 또는 대규모 파인튜닝** (SageMaker HyperPod 연계) |
| **EC2 `Inf2`** | **AWS Inferentia2** (딥러닝 **추론** 전용) | 고처리량·저지연 추론에서 GPU 대비 **달러당 성능 40%+ 향상**, Neuron SDK | 대규모 상시 LLM/비전 모델 **실시간 추론 비용 절감** |
| **EC2 `P5` / `P5e`** | NVIDIA H100 / H200 GPU | CUDA 생태계 100% 호환, 최고 절대 연산 성능 | CUDA 커널 커스텀 코드가 있거나 최단 시간 학습이 최우선일 때 |
| **EC2 `G5` / `G6`** | NVIDIA A10G / L4 GPU | 중·소형 모델 추론 및 경량 LoRA 파인튜닝에 가성비 우수 | Llama 8B~70B(양자화), Stable Diffusion, 임베딩 모델 자체 호스팅 |

---

## 8. Domain 1 트러블슈팅 플레이북 & AIF-C01 빈출 오답 함정

### 8.1 프로덕션 ML 장애 대응 플레이북

| 장애 증상 | 근본 원인 (Root Cause) | 진단 지표 / 도구 | 즉시 조치 및 영구 해결책 |
| :--- | :--- | :--- | :--- |
| **학습 정확도 99%인데 운영 정확도 58%로 폭락** | ① 과적합(Overfitting) 또는 ② **Training-Serving Skew**(학습과 추론 전처리 불일치) | Validation Loss 상승 곡선 / Feature Store 스키마 대조 | L2 정규화·Dropout·데이터 증강 적용; 전처리 로직을 **SageMaker Feature Store** 또는 Inference Pipeline 컨테이너로 일원화 |
| **사기 탐지 모델 정확도 99.8%인데 사기 피해액 급증** | 극심한 클래스 불균형(99.8:0.2)으로 모델이 모든 거래를 '정상' 예측 | Confusion Matrix의 **FN(미탐) 폭증, Recall ≈ 0%** | 지표를 **Recall / PR-AUC** 로 교체, `scale_pos_weight`·SMOTE 적용 및 확률 임계치 하향 조정 |
| **배포 3개월 후 예측 분포가 점진적 왜곡** | **Data Drift / Concept Drift** (외부 시장·고객 연령 분포 변화) | **SageMaker Model Monitor** 통계 위반 알람 | `DataCaptureConfig` 샘플 분석 후 최신 데이터셋으로 **SageMaker Pipelines** 자동 재학습 트리거 |
| **실시간 엔드포인트 새벽 시간대 비용 낭비 & 낮 피크 504 타임아웃** | 고정 인스턴스 수동 운영 | CloudWatch `InvocationsPerInstance`, `ModelLatency` | 간헐적 트래픽이면 **Serverless Inference**, 상시 피크 변동이면 **Target Tracking Auto Scaling** + **Inferentia2(`Inf2`)** 전환 |
| **신규 상품 이미지 분류 모델이 특이 제품만 오분류** | 학습 데이터 다양성 부족 (조명·각도 편향) | SageMaker Ground Truth 오류 샘플 클러스터링 | **Data Augmentation**(회전·밝기·크롭) 및 능동 학습(Active Learning) 기반 **Ground Truth** 추가 레이블링 |

### 8.2 AIF-C01 시험 단골 오답 함정 (Exam Traps)

1. **함정 1 — "정형 CSV 예측에도 무조건 Bedrock Claude/Nova를 쓴다"**:
   - 고객 이탈·매출 예측·신용 스코어링 같은 표 형식 수치 예측은 전통 ML(**XGBoost / SageMaker Canvas / Autopilot**)이 훨씬 정확하고 수백 배 저렴합니다.
2. **함정 2 — "비개발자 비즈니스 분석가가 코딩 없이 표 데이터를 학습해야 할 때 JumpStart를 고른다"**:
   - **SageMaker JumpStart** 는 사전학습 모델/알고리즘 허브(코드/인스턴스 선택 필요)이고, 코딩 없는 GUI AutoML은 **SageMaker Canvas** (또는 노코드 AutoML 엔진 **Autopilot**)가 정답입니다.
3. **함정 3 — "스캔 PDF 세금계산서 표(Table)와 양식(Key-Value) 추출에 Amazon Comprehend를 고른다"**:
   - 문서 이미지/PDF에서 글자와 **표·양식 구조**를 뽑는 것은 **Amazon Textract** 이며, 추출된 평문에서 감성·개체명·PII를 분석하는 것이 **Amazon Comprehend** 입니다.
4. **함정 4 — "Inferentia2를 대규모 모델 학습(Training) 가속 칩으로 고른다"**:
   - **Trainium(`Trn1/Trn2`) = Training(학습)**, **Inferentia(`Inf1/Inf2`) = Inference(추론)** 입니다. 이름 앞글자(`Train` vs `Infer`)를 혼동하게 만드는 선택지에 주의하세요.
5. **함정 5 — "야간 수백만 건 일괄 예측에 Serverless Inference를 고른다"**:
   - Serverless Inference는 페이로드 4MB·실행 60초 제한이 있는 **단건 실시간 API** 용도입니다. 대규모 오프라인 일괄 처리는 **SageMaker Batch Transform** 이 정답입니다.


---

## 9. 실전 엔드투엔드 아키텍처 케이스 스터디: 금융 이탈 예측 & 자동 재학습 파이프라인

단편적인 서비스 지식을 넘어, 실제 프로덕션 요구사항이 주어졌을 때 어떻게 AWS AI/ML 서비스를 조합하는지 종합 아키텍처 케이스로 검증합니다.

### 9.1 시나리오 요구사항
- **비즈니스 목표**: 500만 명의 카드 회원을 대상으로 30일 내 해지 확률을 매일 새벽 예측(일괄 스코어링)하고, 고객센터 상담 중 실시간으로 이탈 위험 점수를 50ms 이내에 조회해야 함.
- **규제 및 거버넌스 요건**: 금융감독 감사에 대비해 연령·성별 편향이 없어야 하며, 상담원 화면에는 "왜 이 고객이 이탈 위험인지" 상위 3개 사유를 표시해야 함.
- **개발 인력**: 데이터 분석가는 SQL/CSV만 다루고, MLOps 팀은 Python/Boto3 파이프라인 자동화를 담당함.

### 9.2 아키텍트 정답 조합 & 설계 근거

| 아키텍처 계층 | 채택 서비스 / 패턴 | 설계 근거 (Trade-off 분석) |
| :--- | :--- | :--- |
| **1. 빠른 PoC & 베이스라인** | **SageMaker Canvas** (비개발자 분석가용) | 코드 없이 CSV 조인 후 최적 XGBoost/LightGBM 모델을 1시간 내 탐색하고, 생성된 모델을 MLOps 팀의 SageMaker Studio로 내보내기(Share to Studio) 가능 |
| **2. 피처 일관성 저장소** | **SageMaker Feature Store** (Offline + Online) | 새벽 배치와 실시간 상담 조회가 정확히 동일한 `30일 결제 건수`·`연체 횟수` 피처를 참조해 **Training-Serving Skew** 원천 차단 |
| **3. 편향 감사 & 사유 설명** | **SageMaker Clarify** (Bias + Local SHAP) | 학습 전 데이터 불균형(`CI`, `DPL`) 및 학습 후 연령대별 `DI` 검증 통과 후, 실시간 예측 시 상위 3개 **Local SHAP** 기여 피처를 CRM 화면에 전달 |
| **4. 이중 추론 엔드포인트** | **Batch Transform** (새벽 500만 건) + **Real-Time Endpoint (`ml.m5` / Auto Scaling)** | 야간 대량 스코어링은 상시 엔드포인트 비용을 낭비하지 않는 **Batch Transform**, 상담 중 50ms 조회는 콜드스타트가 없는 **Real-Time Endpoint** 로 분리 |
| **5. 드리프트 감지 & 자동 재학습** | **SageMaker Model Monitor** + **EventBridge** + **SageMaker Pipelines** | Data Quality / Model Quality Drift 알람 발생 시 EventBridge가 Pipelines 재학습을 자동 트리거하고, **Model Registry** 수동 승인 후 블루/그린 교체 |

### 9.3 AIF-C01 Domain 1 실전 점검 체크리스트 (Self-Check)

- [ ] 정형 데이터 예측 문제에서 **LLM(Bedrock)** 이 아닌 **전통 지도 학습(XGBoost/Canvas/Autopilot)** 을 먼저 선택할 수 있는가?
- [ ] **Accuracy 함정**(불균형 데이터 99:1)을 피하고 **Recall(미탐 방지)** vs **Precision(오탐 방지)** 를 비즈니스 손실 함수와 정확히 매칭할 수 있는가?
- [ ] **Real-Time / Serverless / Asynchronous / Batch Transform** 4가지 엔드포인트의 페이로드·타임아웃·콜드스타트·비용 차이를 즉답할 수 있는가?
- [ ] **Trainium(학습)** 과 **Inferentia(추론)**, 그리고 **Textract(표/양식)** 와 **Comprehend(NLP/감성/PII)** 를 절대 혼동하지 않는가?


### 9.4 AWS CLI & MLOps 운영 검증 스니펫

```bash
# 1. Model Registry에서 승인 대기 중인 최신 모델 패키지 조회
aws sagemaker list-model-packages \
  --model-package-group-name churn-xgb-group \
  --model-approval-status PendingManualApproval \
  --sort-by CreationTime --sort-order Descending

# 2. 운영 엔드포인트 상태 및 트래픽 가중치(Canary) 확인
aws sagemaker describe-endpoint --endpoint-name churn-prod-endpoint \
  --query "ProductionVariants[*].{Variant:VariantName,Weight:CurrentWeight,Instances:CurrentInstanceCount}"

# 3. Model Monitor 스케줄 최근 실행 결과(Violations 여부) 확인
aws sagemaker list-monitoring-executions \
  --monitoring-schedule-name churn-data-quality-schedule \
  --max-results 5
```

> **운영 전환 체크포인트**: Challenger 변형이 24시간 동안 지연(`ModelLatency < 50ms`), 오류율(`Invocation5XXErrors == 0`), 드리프트 위반(`Violations == 0`) 기준을 모두 통과하면 `update_endpoint_weights_and_capacities` API로 무중단 100% 트래픽 승격을 완료합니다.
