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

---

## 10. 대규모 분산 학습(SMDDP/SMP) & Managed Spot Training 체크포인트 아키텍처

파운데이션 모델이나 초대형 딥러닝 모델을 직접 학습·파인튜닝할 때 단일 GPU의 메모리(VRAM)와 학습 시간 한계를 돌파하려면 **분산 학습(Distributed Training)** 과 **비용 최적화 컴퓨팅** 설계가 필수입니다.

### 10.1 Data Parallelism (SMDDP) vs Model Parallelism (SMP) 선택 기준

| 비교 차원 | Data Parallelism (**SMDDP**) | Model Parallelism (**SMP**) | Hybrid (3D Parallelism) |
| :--- | :--- | :--- | :--- |
| **핵심 문제 해결** | 데이터가 너무 많아 **학습 시간**이 오래 걸림 (단일 GPU에 모델 적재 가능) | 모델 파라미터가 너무 커서 **단일 GPU VRAM을 초과(OOM)** 함 | 초거대 모델(70B~400B+)의 **메모리 + 속도** 동시 해결 |
| **분할 대상** | 미니배치 **데이터셋**을 GPU/노드마다 분할 | 모델 **레이어(Pipeline)** 또는 **가중치 행렬(Tensor)**·옵티마이저 상태(FSDP) 분할 | 노드 내 Tensor Parallel + 노드 간 Pipeline/Data Parallel |
| **통신 병목 및 AWS 가속** | AllReduce 그래디언트 동기화 → **EFA(Elastic Fabric Adapter)** 기반 SMDDP로 최대 20~40% 가속 | AllGather / ReduceScatter 활성화 값 전송 → **NVLink** + **EFA** 초저지연 인터커넥트 필수 | SMDDP + SMP(FSDP/Tensor Parallel) 통합 스케줄링 |
| **대표 적용 시나리오** | BERT, ResNet, YOLO, 1B~7B 경량 모델의 대규모 코퍼스 학습 | 30B~70B+ LLM Continued Pre-Training / SFT (VRAM 부족 해소) | 100B+ 프론티어 FM 사전학습 (**Trainium2 UltraCluster**) |

### 10.2 Managed Spot Training & Checkpointing + Warm Pools 실전 Boto3 구성

실습이나 엔터프라이즈 야간 재학습에서는 `use_spot_instances=True` 와 **S3 체크포인트(`checkpoint_s3_uri`)** 를 결합해 온디맨드 대비 학습 비용을 최대 90%까지 절감할 수 있습니다. 또한 **SageMaker Warm Pools** (`keep_alive_period_in_seconds`)를 켜두면 하이퍼파라미터 튜닝이나 반복 디버깅 시 매번 3~5분 걸리는 EC2 프로비저닝·도커 풀링 시간을 0초대로 단축합니다.

```python
import sagemaker
from sagemaker.pytorch import PyTorch

# 1. Managed Spot Training + Checkpointing으로 대규모 학습 비용 최대 90% 절감
estimator = PyTorch(
    entry_point="train_ddp.py",
    source_dir="src/",
    role="arn:aws:iam::111122223333:role/SageMakerExecRole",
    instance_count=4,
    instance_type="ml.p4d.24xlarge",
    framework_version="2.3",
    py_version="py311",
    distribution={"smdistributed": {"dataparallel": {"enabled": True}}},  # SMDDP 활성화
    use_spot_instances=True,
    max_run=36000,       # 실제 순수 학습 허용 시간 (10시간)
    max_wait=43200,      # Spot 용량 대기 포함 최대 총 시간 (12시간, max_wait >= max_run 필수!)
    checkpoint_s3_uri="s3://corp-ml-checkpoints/churn-transformer-v2/",
    checkpoint_local_path="/opt/ml/checkpoints",
    # Warm Pools는 On-Demand 반복 실험 시 활성화 (Spot과 동시 사용 불가)
    # keep_alive_period_in_seconds=1800,
)
estimator.fit({"train": "s3://corp-ml-data/train/", "val": "s3://corp-ml-data/val/"})
```

> **아키텍트 설계 주의점**: `max_wait` 는 반드시 `max_run` 보다 크거나 같아야 하며(그렇지 않으면 `ValidationException` 발생), 학습 스크립트(`train_ddp.py`) 내부에서도 주기적으로 `/opt/ml/checkpoints` 에 `epoch`, `optimizer.state_dict()`, `model.state_dict()` 를 저장하고 시작 시 기존 체크포인트를 로드하도록 구현해야 Spot 회수 후 처음부터 재학습하는 참사를 막습니다.

---

## 11. 특화 도메인 AWS 관리형 AI 서비스 의사결정 매트릭스

AWS AIF-C01 시험과 실무 아키텍처 설계에서 가장 높은 빈도로 출제되는 영역은 **"범용 LLM(Bedrock)이나 직접 코딩(SageMaker) 대신, 가장 비용 효율적이고 정확한 특화 관리형 AI 서비스(Domain-Specific Managed AI)를 1초 만에 매핑하는 능력"** 입니다.

### 11.1 정형/시계열/추천/이상탐지/의료/대화형 특화 서비스 1:1 매핑표

| 비즈니스 문제 시나리오 | 최적 AWS 관리형 서비스 | 왜 Bedrock LLM이나 일반 SageMaker가 아닌가? | 핵심 시험 키워드 |
| :--- | :--- | :--- | :--- |
| **이커머스 개인화 추천** ("함께 구매한 상품", 맞춤 피드, 콜드스타트 아이템 추천) | **Amazon Personalize** | LLM은 실시간 사용자 클릭-아이템 협업 필터링 및 밀리초 랭킹에 부적합하며 비용이 수십 배 높음 | `User-Item Interaction`, `Real-time Recommendations`, `Cold-start` |
| **수요·재고·매출 시계열 예측** (가격/프로모션/날씨 변수 반영, P10/P50/P90 안전재고) | **Amazon Forecast** (또는 SageMaker Canvas Time-Series) | LLM은 시계열 자기상관·계절성 수치 외삽 정확도가 낮음. Forecast는 DeepAR+/Prophet 자동 앙상블 제공 | `Time-series`, `Demand Forecasting`, `Quantile (P10/P50/P90)` |
| **온라인 결제 사기·허위 가입 탐지** (과거 사기 로그 + 비즈니스 룰 결합 실시간 점수화) | **Amazon Fraud Detector** | 계정 생성/결제 시 밀리초 판정과 룰 엔진(`BLOCK`/`REVIEW`) 결합이 턴키로 내장됨 | `Fraudulent transactions`, `Account takeover`, `Guest checkout` |
| **비즈니스 KPI·제조 설비 센서 이상 탐지** (갑작스러운 매출 급락, 펌프 진동 고장 징후) | **Amazon Lookout for Metrics** / **Lookout for Equipment** | 다변량 시계열 센서·KPI의 정상 패턴 학습 및 원인 지표 자동 근본 원인 분석(RCA) 특화 | `Sensor anomaly`, `Predictive maintenance`, `Metric spike/drop` |
| **임상 기록·처방전 의학 NLP & FHIR 저장** (약물-복용량 관계, ICD-10-CM 코드 추출) | **Amazon Comprehend Medical** + **AWS HealthLake** | 일반 Comprehend는 약물 용법·진단 코드 온톨로지를 모름. HIPAA 적격 의학 개체명·FHIR 레이크 표준 | `Clinical notes`, `ICD-10`, `RxNorm`, `FHIR`, `HIPAA` |
| **음성·채팅 다중 턴 의도 완결 챗봇 & 콜센터 AI** (항공권 예약 슬롯 채우기, 상담 감정 분석) | **Amazon Lex V2** + **Amazon Connect Contact Lens** | Intent/Slot 기반 트랜잭션 완결성과 전화망(PSTN) 통합, 실시간 상담원 코칭·통화 요약 내장 | `Intent & Slots`, `IVR / Call center`, `Multi-turn booking` |

### 11.2 데이터 전처리 파이프라인 선택: Data Wrangler vs Glue vs Ground Truth Plus

- **정형 테이블 EDA · 피처 생성 · 타깃 누수 탐지**: **SageMaker Data Wrangler** (+ **Feature Processor** 로 주기적 Feature Store 갱신).
- **페타바이트급 전사 ETL · 데이터 카탈로그 · 스키마 크롤링**: **AWS Glue** (Spark 분산 ETL 후 SageMaker 입력으로 전달).
- **이미지·텍스트·비디오 대규모 정답 레이블링 구축**:
  - 민감·고품질 턴키 외주 필요 → **SageMaker Ground Truth Plus**
  - 사내 보안 인력 직접 검수 → **Ground Truth (Private Workforce)**
  - 공개·단순 범용 크라우드 태스크 → **Amazon Mechanical Turk (MTurk)**

---

## 12. SageMaker Model Monitor 4종 드리프트 탐지 Boto3 Lab & EventBridge 자동 재학습

모델이 프로덕션에 배포된 순간부터 현실 세계의 데이터는 변하기 시작합니다. ML 수명주기의 마지막이자 순환 고리인 **지속적 모니터링 및 자동 재학습(Continuous Training, CT)** 파이프라인을 Boto3 코드 수준에서 완벽히 이해해야 합니다.

### 12.1 4대 드리프트 비교 및 선행 조건

1. **Data Quality Drift (데이터 품질 드리프트)**: 입력 피처의 통계 분포(평균·표준편차·결측률·범주 이탈)가 학습 기준선(Baseline)과 달라지는 현상. **정답 레이블(Ground Truth) 불필요**.
2. **Model Quality Drift (모델 품질 드리프트)**: 입력 분포와 무관하게 현실의 인과관계가 변해(Concept Drift) RMSE·F1·AUC가 하락하는 현상. **사후 수집된 정답 레이블(S3 병합) 필수**.
3. **Bias Drift (편향 드리프트)**: 운영 트래픽에서 성별·연령 등 보호 속성 간 예측 비율 차이(`DPL`, `DI`)가 악화되는 현상(**SageMaker Clarify** 연계).
4. **Feature Attribution Drift (피처 기여도 드리프트)**: 모델이 예측을 내릴 때 의존하는 **SHAP** 상위 피처 순위가 변하는 현상(예: 과거에는 `소득`이 1위였으나 갑자기 `우편번호`가 1위로 부상 → 우회 편향 징후).

### 12.2 실전 Boto3: Data Quality Baseline 생성 & 모니터링 스케줄 + EventBridge 자동 트리거

```python
import boto3
from sagemaker.model_monitor import DefaultModelMonitor, CronExpressionGenerator
from sagemaker.model_monitor.dataset_format import DatasetFormat

# 1. Data Quality Monitor 초기화 및 학습 데이터 기준선(Baseline) 통계 산출
dq_monitor = DefaultModelMonitor(
    role="arn:aws:iam::111122223333:role/SageMakerMonitorRole",
    instance_count=1,
    instance_type="ml.m5.xlarge",
    volume_size_in_gb=30,
    max_runtime_in_seconds=3600,
)

dq_monitor.suggest_baseline(
    baseline_dataset="s3://corp-ml-data/churn/train_baseline.csv",
    dataset_format=DatasetFormat.csv(header=True),
    output_s3_uri="s3://corp-ml-monitor/churn/baseline-results/",
    wait=True,
)

# 2. 매시간 운영 엔드포인트의 DataCapture와 기준선 비교 스케줄 등록
dq_monitor.create_monitoring_schedule(
    monitor_schedule_name="churn-dq-hourly-schedule",
    endpoint_input="churn-prod-endpoint",
    output_s3_uri="s3://corp-ml-monitor/churn/reports/",
    statistics=dq_monitor.baseline_statistics(),
    constraints=dq_monitor.suggested_constraints(),
    schedule_cron_expression=CronExpressionGenerator.hourly(),
    enable_cloudwatch_metrics=True,  # 위반 시 CloudWatch Alarm 연동 가능
)
```

**CloudWatch Alarm → EventBridge → SageMaker Pipelines 자동 재학습 연결 JSON 패턴**:
CloudWatch에서 `feature_baseline_drift_age` 또는 `Violations > 0` 알람이 `ALARM` 상태로 전이되면, 아래 EventBridge 규칙이 자동으로 최신 S3 데이터를 읽어 **SageMaker Pipeline(`ChurnRetrainPipeline`)** 을 시작합니다.

```json
{
  "source": ["aws.cloudwatch"],
  "detail-type": ["CloudWatch Alarm State Change"],
  "detail": {
    "alarmName": ["churn-prod-data-drift-alarm"],
    "state": { "value": ["ALARM"] }
  }
}
```
> **Target**: `arn:aws:sagemaker:ap-northeast-2:111122223333:pipeline/ChurnRetrainPipeline` (Pipeline 실행 후 Model Registry `PendingManualApproval` 등록 → MLOps/리스크 팀 최종 승인 후 Canary 10% 배포).

---

## 13. Domain 1 고난도 멀티 시나리오 의사결정 드릴 & 시험 함정 10선

실제 AIF-C01 Domain 1에서는 2~3개 서비스 요건이 결합된 복합 시나리오가 출제됩니다. 아래 드릴로 핵심 판단 기준을 체화하십시오.

### 13.1 복합 시나리오 판단 드릴 (Decision Drills)

- **드릴 1 (불균형 사기 탐지 + 오프라인/실시간 이원화)**:
  - *요건*: 1,000만 건 카드 거래 중 0.2% 사기 탐지. 개발 리소스 최소화로 실시간 결제 승인(50ms 이내)과 매주 오프라인 정밀 모델 학습을 원함.
  - *정답 설계*: 결제 사기 실시간 판별은 **Amazon Fraud Detector**, 자체 커스텀 정형 데이터 학습 시 평가 지표는 **PR-AUC / Recall / F1-Score** (절대 Accuracy 아님), 불균형 처리는 **Class Weights / SMOTE** 적용.
- **드릴 2 (대용량 비동기 vs 서버리스 vs 배치 변환)**:
  - *요건*: 사내 법무팀이 150MB짜리 스캔 PDF 묶음을 부정기적으로 업로드하면 3분 내 비전 모델로 분류해야 하며, 야간에는 호출이 전혀 없어 유휴 비용을 0원으로 만들고 싶음.
  - *정답 설계*: 페이로드 4MB/타임아웃 60초 제한인 Serverless Inference는 탈락. 최대 1GB·1시간·Scale-to-Zero를 지원하는 **SageMaker Asynchronous Inference** 가 유일한 정답.
- **드릴 3 (하드웨어 칩셋 & 컴파일 선택)**:
  - *요건*: ① 70B LLM 사전학습 비용을 40% 줄이고 싶음 → **AWS Trainium2**, ② 프로덕션 LLM/비전 추론 단가를 낮추고 싶음 → **AWS Inferentia2**, ③ 공장 내 오프라인 Jetson 카메라에서 10ms 추론하고 싶음 → **SageMaker Neo + Edge Manager**.

### 13.2 Domain 1 추가 빈출 오답 함정

6. **함정 6 — "Model Quality Monitor는 레이블 없이도 입력 데이터만으로 모델 정확도 하락을 감지한다"**:
   - 입력 분포 변화만 감시하는 것은 **Data Quality Monitor** 입니다. **Model Quality Monitor** 는 실제 관측된 **정답 레이블(Ground Truth)** 이 있어야만 F1/RMSE 저하를 측정할 수 있습니다.
7. **함정 7 — "단일 GPU에서 OOM이 발생하는 70B 모델에 SMDDP(Data Parallelism)를 켜면 메모리가 부족하지 않다"**:
   - Data Parallelism은 **각 GPU가 모델 전체 사본을 모두 보유**해야 하므로 메모리 부족을 해결하지 못합니다. 모델이 단일 GPU VRAM을 초과할 때는 **SMP(Model Parallelism: Tensor/Pipeline/FSDP)** 가 정답입니다.
8. **함정 8 — "고객의 민감한 의료 차트 레이블링 비용을 아끼려고 Amazon Mechanical Turk(MTurk)에 작업을 올린다"**:
   - MTurk는 불특정 다수 공용 워커입니다. HIPAA/PII 민감 데이터는 반드시 **Ground Truth Private Workforce** 또는 NDA가 보장된 **Ground Truth Plus** 를 사용해야 합니다.
9. **함정 9 — "Shadow Deployment를 쓰면 신규 모델(Challenger)에 대한 인스턴스 비용이 부과되지 않는다"**:
   - Shadow 변형 역시 트래픽을 복제받아 실제로 추론 연산을 수행하므로 **실시간 엔드포인트와 동일한 컴퓨팅 비용이 발생**합니다. 비용 절감이 아니라 **무위험 운영 검증**이 목적입니다.
10. **함정 10 — "시계열 재고 수요 예측이나 개인화 상품 추천을 구축할 때 가장 먼저 Amazon Bedrock LLM 프롬프트 엔지니어링을 시도한다"**:
    - 정형 시계열 예측은 **Amazon Forecast / SageMaker Canvas**, 행동 기반 추천은 **Amazon Personalize** 가 정확도·지연·비용 모든 면에서 LLM보다 압도적으로 우수합니다.

### 13.3 SageMaker Training Compiler & 파이프라인 캐싱/리니지 검증 CLI

대규모 PyTorch/TensorFlow 학습 시 연산 그래프를 퓨전해 GPU 활용률을 끌어올리는 **SageMaker Training Compiler** 와, 운영 중인 파이프라인·모델 계보(Lineage)를 점검하는 AWS CLI 운영 검증 스니펫입니다.

| 최적화 기능 | 적용 대상 | 기대 효과 및 주의사항 |
| :--- | :--- | :--- |
| **SageMaker Training Compiler** | Hugging Face Transformer / PyTorch XLA 호환 모델 | 연산자 융합(Operator Fusion)으로 학습 속도 최대 **50% 가속** (초기 XLA 컴파일에 수분 소요되므로 단기 5분 실험에는 비효율) |
| **SageMaker Pipelines Step Caching** | `ProcessingStep`, `TrainingStep` (`CacheConfig(enable_caching=True, expire_after="P7D")`) | 전처리 입력·코드 해시가 동일하면 재실행을 건너뛰고 이전 S3 아티팩트를 즉시 재사용해 반복 MLOps 비용 절감 |
| **SageMaker Lineage Tracking** | 학습 데이터셋 → 전처리 → 모델 아티팩트 → 엔드포인트 계보 | 규제 감사 시 특정 운영 엔드포인트가 정확히 어떤 S3 데이터 버전과 하이퍼파라미터로 학습되었는지 역추적 |

```bash
# SageMaker Pipelines 최근 실행 상태 및 단계별 캐시 적중 여부 확인
aws sagemaker list-pipeline-execution-steps \
  --pipeline-execution-arn arn:aws:sagemaker:ap-northeast-2:111122223333:pipeline/churn-retrain/execution/abc123 \
  --query "PipelineExecutionSteps[*].{Step:StepName,Status:StepStatus,CacheHit:CacheHitResult.SourcePipelineExecutionArn}" \
  --output table
```
