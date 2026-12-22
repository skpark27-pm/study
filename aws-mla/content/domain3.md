# Domain 3: Deployment and Orchestration of ML Workflows (22%)

> **핵심 목표**: 비즈니스 지연·페이로드·비용 요구사항에 따른 **SageMaker 4대 추론 옵션(Real-Time · Serverless · Asynchronous · Batch Transform)** 정밀 선정, **Multi-Model Endpoint vs Inference Components**, **DJL/LMI(`vLLM`/`TensorRT-LLM`) LLM 고속 서빙**, **Shadow & Canary Blue/Green 무중단 배포**, **SageMaker Pipelines & Model Registry 교차 계정 CI/CD**, **BYOC 규약**, 그리고 **Application Auto Scaling & Savings Plans**까지 실전 MLOps 배포 아키텍처를 완벽히 정복합니다.

<figure class="textbook-figure">
  <img src="images/02_sagemaker_inference_security.svg" alt="SageMaker Inference Hosting Matrix & Network/KMS Isolation" />
  <figcaption><strong>[그림 2]</strong> 페이로드·지연·비용 기준 SageMaker 4대 추론 호스팅 매트릭스 및 Air-Gapped VPC/KMS 제로 트러스트 보안 경계</figcaption>
</figure>

---

## 1. SageMaker 4대 추론 호스팅 옵션 정밀 선택 매트릭스

AWS MLA-C01 Domain 3에서 가장 자주 출제되는 문항 유형은 **트래픽 패턴·페이로드 크기·응답 시간·GPU 필요 여부**를 주고 최적의 SageMaker 추론 옵션을 고르는 문제입니다. 아래 수치 경계를 정확히 암기하세요.

| 추론 옵션 | 최대 페이로드 | 최대 처리 타임아웃 | GPU 지원 | 유휴 시 0원(Scale-to-Zero) | 최적 사용 시나리오 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Real-Time Inference** | **25 MB** (초과 시 Async) | **60초** | **지원** (G5/P4d/Inf2) | 불가 (최소 1인스턴스 상시) | 상시 실시간 API, 초저지연(<100ms), LLM 스트리밍 |
| **Serverless Inference** | **4 MB** | **60초** | **미지원 (CPU 전용, 1~6GB RAM)** | **가능 (유휴 비용 0원)** | 간헐적 스파이크·긴 유휴 CPU 정형/경량 모델 (Cold Start 허용) |
| **Asynchronous Inference** | **1 GB** | **1시간 (60분)** | **지원** | **가능 (MinCapacity=0 설정 시)** | 대용량 영상/오디오/문서 GPU 분석, 야간 유휴 0대 축소 |
| **Batch Transform** | 무제한 (S3 파일 분할) | 작업 단위 (수 시간+) | **지원** | 완료 즉시 전체 자동 종료 | 엔드포인트 불필요한 대규모 S3 오프라인 일괄 채점 |

### 1.1 Real-Time 고급 호스팅: Multi-Model Endpoint (MME) vs Multi-Container vs Inference Components

수십~수천 개의 모델을 각각 전용 Real-Time 엔드포인트로 띄우면 비용이 폭발합니다. 이를 집적하는 3가지 아키텍처를 구분하세요:

1. **Multi-Model Endpoint (MME)**:
   - 단일 엔드포인트/공유 컨테이너 메모리 위에 S3에 저장된 수백~수천 개의 모델 아티팩트를 **요청 시 동적으로 로드/언로드(LRU 캐싱)**합니다.
   - **제약**: 모든 모델이 **동일한 서빙 컨테이너 프레임워크**(예: 모두 XGBoost 또는 모두 Triton)를 공유해야 하며, 오랫동안 호출되지 않은 모델의 첫 호출 시 짧은 S3 로드 지연이 발생합니다.
2. **Multi-Container Endpoint (MCE)**:
   - 단일 EC2 인스턴스 위에 서로 다른 프레임워크(예: 컨테이너1 Scikit-learn 전처리 + 컨테이너2 PyTorch 모델)를 최대 15개까지 함께 배치합니다. Direct Invocation으로 특정 컨테이너를 호출하거나 **Serial Inference Pipeline**으로 순차 연결 가능합니다.
3. **Inference Components (IC — 최신 다중 모델·어댑터 표준)**:
   - 단일 또는 다수 인스턴스 플릿 위에 각 모델별 **전용 vCPU, GPU 디바이스 수, 메모리, 독립 오토스케일링(0까지 축소 가능)**을 세밀하게 예약·할당합니다.
   - 특히 다수의 **LoRA 어댑터**를 단일 베이스 LLM 위에 올려 공유 서빙하거나, 트래픽 비중이 서로 다른 다수의 중대형 GPU 모델을 한 클러스터에 빈틈없이 패킹(Bin-packing)할 때 최강입니다.

### 1.2 Asynchronous Inference & Serverless Inference 실전 주의점

```python
from sagemaker.async_inference import AsyncInferenceConfig
from sagemaker.serverless import ServerlessInferenceConfig

# 1) 대용량 500MB 비디오/고해상도 이미지 GPU 비동기 추론 + 유휴 시 0대 축소
async_config = AsyncInferenceConfig(
    output_path="s3://ml-async-outputs-prod/predictions/",
    failure_path="s3://ml-async-outputs-prod/failures/",
    max_concurrent_invocations_per_instance=4,
    notification_config={
        "SuccessTopic": "arn:aws:sns:ap-northeast-2:123456789012:ml-async-success",
        "ErrorTopic": "arn:aws:sns:ap-northeast-2:123456789012:ml-async-error",
    },
)

# 2) 간헐적 CPU 트래픽: Serverless + Provisioned Concurrency(콜드 스타트 완화 옵션)
serverless_config = ServerlessInferenceConfig(
    memory_size_in_mb=4096,       # 1024, 2048, 3072, 4096, 5120, 6144 중 선택
    max_concurrency=20,           # 엔드포인트당 최대 200 (리전 쿼터 확인)
    provisioned_concurrency=2,    # 선택: 콜드 스타트 제거가 필요할 때 최소 웜 컨테이너 유지
)
```

> **🎯 실전/시험 함정**:
> - **Asynchronous Inference**에서 `MinCapacity=0`으로 Application Auto Scaling을 걸면 트래픽이 없을 때 인스턴스를 0으로 내려 비용을 아낄 수 있지만, 큐에 첫 요청이 들어올 때 인스턴스 기동 시간(3~5분)이 걸립니다. 즉각적인 1초 응답이 필요하면 Async Scale-to-Zero는 부적합합니다.
> - **Batch Transform**에서 대용량 CSV/JSON Lines 파일을 처리할 때 메모리 OOM을 막기 위해 `strategy="MultiRecord"`, `max_payload=6`(MB), `max_concurrent_transforms`를 튜닝하고, 입력 ID와 예측 결과를 매핑하려면 `join_source="Input"` + `output_filter="$[0,-1]"`(Data Join)을 사용합니다!

---

## 2. 고성능 LLM 서빙 · 무중단 배포 전략 & 엣지 컴파일

### 2.1 DJL / LMI (Large Model Inference) — `vLLM` & `TensorRT-LLM`

일반 Flask/Gunicorn 기반 PyTorch 서빙으로 Llama-3 8B/70B를 배포하면, 앞선 사용자가 긴 2,000토큰 생성을 끝낼 때까지 뒤따른 짧은 요청이 대기하고(Static Batching 한계), KV-Cache 메모리 단편화로 동시 배치 크기가 극도로 제한됩니다.

SageMaker의 **LMI(Large Model Inference) / DJL Serving 컨테이너**는 다음 핵심 기술을 기본 제공합니다:
* **Continuous (In-flight / Rolling) Batching**: 문장 생성이 끝난 슬롯에 즉시 새로운 대기 요청을 끼워 넣어 GPU 유휴 시간을 제거하고 처리량(Tokens/sec)을 3~10배 향상합니다.
* **PagedAttention (`vLLM`)**: KV-Cache를 고정 연속 메모리가 아닌 비연속 고정 크기 페이지(Block)로 관리해 VRAM 낭비를 4% 미만으로 줄여 더 많은 동시 사용자 처리.
* **TensorRT-LLM**: NVIDIA GPU용 커널 융합(Kernel Fusion), FP8/INT4 AWQ/SmoothQuant 양자화, In-flight Batching으로 최고 수준의 TTFT(Time-To-First-Token) 및 TPOT(Time-Per-Output-Token) 달성.

### 2.2 Shadow Deployment vs Canary / Linear Blue-Green Deployment

```
[실트래픽 100%] ──▶ Production Variant (v1, Weight=1.0) ──▶ [실제 사용자 응답 반환]
        │
        └── (비동기 복제 미러링, 응답 폐기)
            ──▶ Shadow Variant (v2) ──▶ [지연·5xx·예측 차이 S3/CloudWatch 로깅]
```

| 배포 전략 | 트래픽 영향 | 핵심 목적 및 동작 방식 | 시험 선택 기준 |
| :--- | :--- | :--- | :--- |
| **Shadow Deployment** | **사용자 영향 0%** | v1이 실제 응답을 반환하는 동안 동일 실트래픽을 v2로 미러링해 성능·메모리·오류 비교 | **"신규 모델의 지연·OOM 위험을 실제 고객에게 단 1%도 노출하지 않고 실트래픽 검증"** |
| **Canary Blue/Green** | 소수(예: 5~10%) → 100% | `DeploymentConfig` `RoutingConfig`로 10% 트래픽을 v2에 보내고 CloudWatch 알람 모니터링 후 전면 전환 | 모델 정확도/지연을 실제 응답에서 단계적으로 검증하며 **이상 시 1분 내 자동 롤백** |
| **Linear Blue/Green** | N분마다 M%씩 균등 전환 | 예: 5분마다 20%씩 점진적 트래픽 이동 + 단계별 알람 감시 | 급격한 캐시 워밍/오토스케일링 충격을 피하며 안전하게 구버전 Fleet을 교체 |
| **All-at-Once Blue/Green** | 100% 즉시 전환 | 새 Fleet 헬스체크 통과 즉시 트래픽 일괄 전환 후 알람 감시 | 개발/스테이징 또는 극히 빠른 롤아웃(단, 프로덕션 리스크 큼) |

> **🎯 실전/시험 함정**: Shadow Deployment 시 신규 모델 컨테이너가 외부 DB나 결제 API에 쓰기(Write/Side-effect) 작업을 수행한다면 실트래픽과 중복 쓰기가 발생합니다. Shadow 모델은 반드시 **순수 읽기/추론(Idempotent/Read-only)**이어야 합니다!

### 2.3 SageMaker Inference Recommender & SageMaker Neo

* **SageMaker Inference Recommender**:
  - `ml.c5.xlarge`, `ml.m5.2xlarge`, `ml.g5.xlarge`, `ml.inf2.xlarge` 중 어떤 인스턴스와 워커 수(`OMP_NUM_THREADS`, `MODEL_SERVER_WORKERS`)가 **목표 P95 Latency(예: <= 50ms)와 시간당 최저 비용**을 만족하는지 실제 부하 테스트를 자동으로 돌려 추천합니다.
* **SageMaker Neo + AWS IoT Greengrass / Edge Manager**:
  - 클라우드에서 학습된 PyTorch/TensorFlow/ONNX/XGBoost 모델을 특정 엣지 타깃 아키텍처(`jetson_xavier`, `rasp4b`, `ml_c5`, `inf2`)에 맞춰 **네이티브 바이너리 최적화 컴파일(최대 2배+ 속도, 메모리 1/10)**한 뒤, 오프라인 인터넷 단절 환경에서도 추론 가능한 **AWS IoT Greengrass** 디바이스 플릿으로 배포합니다.

---

## 3. MLOps 오케스트레이션 · Model Registry & CI/CD

### 3.1 Amazon SageMaker Pipelines vs AWS Step Functions

| 비교 기준 | Amazon SageMaker Pipelines | AWS Step Functions (+ Data Science SDK) |
| :--- | :--- | :--- |
| **설계 목적** | **ML 전용 End-to-End DAG** (전처리→학습→평가→조건부 등록) | **범용 서버리스 상태 머신** (다중 AWS 서비스 연계 오케스트레이션) |
| **고유 강점** | • **Step Caching** (`CacheConfig`): 동일 입력/코드 스텝 자동 스킵<br>• **ML Lineage** 자동 추적<br>• `ConditionStep`, `ClarifyCheckStep`, `QualityCheckStep` | • Glue, Athena, Redshift, Lambda, DynamoDB, **인간 이메일 승인 대기(Callback Token)** 등 폭넓은 AWS 서비스 제어 |
| **선택 기준** | 순수 SageMaker 중심 ML 학습·검증·모델 등록 자동화 | 데이터 파이프라인(Glue/Redshift) + ML + 비즈니스 앱 후처리 통합 |

#### [실전 Lab] SageMaker Pipelines: Caching + ConditionStep + Model Registry 자동 등록

```python
from sagemaker.workflow.pipeline import Pipeline
from sagemaker.workflow.steps import ProcessingStep, TrainingStep, CacheConfig
from sagemaker.workflow.condition_step import ConditionStep
from sagemaker.workflow.conditions import ConditionGreaterThanOrEqualTo
from sagemaker.workflow.functions import JsonGet
from sagemaker.workflow.properties import PropertyFile
from sagemaker.workflow.model_step import ModelStep

cache_cfg = CacheConfig(enable_caching=True, expire_after="P30D")

# 1) 평가 리포트 JSON 읽기용 PropertyFile
eval_report = PropertyFile(name="EvaluationReport", output_name="evaluation", path="evaluation.json")

step_train = TrainingStep(
    name="TrainXGBoost",
    estimator=xgb_estimator,
    inputs={"train": step_process.properties.ProcessingOutputConfig.Outputs["train"].S3Output.S3Uri},
    cache_config=cache_cfg,  # 입력 S3/하이퍼파라미터 동일 시 재학습 비용 0원!
)

step_eval = ProcessingStep(
    name="EvaluateModel",
    processor=script_processor,
    inputs=[...],
    outputs=[...],
    property_files=[eval_report],
)

# 2) 품질 게이트: F1 Score >= 0.85일 때만 Model Registry에 PendingManualApproval로 등록
cond_gte = ConditionGreaterThanOrEqualTo(
    left=JsonGet(step_name=step_eval.name, property_file=eval_report, json_path="classification_metrics.f1.value"),
    right=0.85,
)

step_register = ModelStep(
    name="RegisterFraudModel",
    step_args=model.register(
        content_types=["text/csv"],
        response_types=["application/json"],
        inference_instances=["ml.m5.large", "ml.c7g.large"],
        model_package_group_name="fraud-detection-pkg-group",
        approval_status="PendingManualApproval",
        model_metrics=model_metrics,
    ),
)

step_cond = ConditionStep(name="CheckF1QualityGate", conditions=[cond_gte], if_steps=[step_register], else_steps=[])
pipeline = Pipeline(name="FraudMLOpsPipeline", steps=[step_process, step_train, step_eval, step_cond])
```

### 3.2 SageMaker Model Registry + 교차 계정(Cross-Account) CI/CD

엔터프라이즈 환경에서는 보통 **Shared Services/MLOps 계정(학습/레지스트리)** → **Staging 계정** → **Production 계정**이 분리됩니다.
1. 파이프라인이 우수 모델을 `PendingManualApproval` 상태로 **Model Package Group**에 등록합니다.
2. ML 리드가 SageMaker Studio에서 평가 지표와 **Model Card / Clarify Bias**를 검토한 뒤 상태를 **`Approved`**로 변경합니다.
3. **Amazon EventBridge**가 `SageMaker Model Package State Change` (`ModelApprovalStatus == Approved`) 이벤트를 포착해 **AWS CodePipeline**을 자동 트리거합니다.
4. CodePipeline이 Staging 계정에 CloudFormation/CDK/Terraform으로 Shadow/Canary 엔드포인트를 배포하고 통합 테스트 통과 후 Manual Approval을 거쳐 Production 계정에 배포합니다.
   - **필수 교차 계정 권한**: Dev/Shared 계정의 **S3 모델 아티팩트 버킷 정책**, **ECR 이미지 리포지토리 정책**, 그리고 **KMS CMK Key Policy**에 Production 계정의 Deployment Role 접근 권한을 반드시 허용해야 합니다!

### 3.3 Managed MLflow on SageMaker vs SageMaker Experiments

* **SageMaker Experiments**: 별도 서버 비용 없이 Trial, Run, 하이퍼파라미터, 메트릭을 AWS 네이티브로 추적하며 Lineage와 자동 연결됩니다.
* **Managed MLflow on SageMaker**: 오픈소스 MLflow API(`mlflow.log_param`, `mlflow.autolog()`)를 그대로 쓰면서 AWS가 Tracking Server와 S3/IAM 인증(SigV4)을 완전 관리해, 기존 사내 MLflow 코드를 무수정 이관할 때 이상적입니다.

---

## 4. 커스텀 컨테이너(BYOC) · 오토스케일링 & 추론 비용 최적화

### 4.1 BYOC (Bring Your Own Container) HTTP 계약 & DLC 확장 전략

SageMaker가 기본 제공하지 않는 특수 C++/Rust 바이너리나 커스텀 서빙 프레임워크(예: Triton 커스텀 백엔드)를 쓸 때는 **Amazon ECR**에 Docker 이미지를 푸시합니다.

* **DLC 확장(Extending AWS Deep Learning Containers) 우선**: 제로부터 OS·CUDA·NCCL·보안 패치를 짜기보다 AWS가 최적화·패치해 둔 DLC 베이스 이미지를 `FROM`으로 상속해 커스텀 패키지만 추가하는 것이 운영 오버헤드가 훨씬 적습니다.
* **추론 컨테이너 필수 규약 (포트 `8080`)**:
  - `GET /ping`: 컨테이너와 모델 로드가 정상일 때 **2초 이내 `HTTP 200 OK`** 반환. 실패 시 `HealthCheckFailed`로 엔드포인트 생성 롤백.
  - `POST /invocations`: 추론 요청 페이로드를 받아 예측 결과를 반환.
* **학습 컨테이너 필수 경로 규약**:
  - 입력 데이터: `/opt/ml/input/data/<channel_name>/`
  - 하이퍼파라미터 JSON: `/opt/ml/input/config/hyperparameters.json`
  - 출력 모델 저장: **`/opt/ml/model/`** (학습 종료 시 SageMaker가 자동으로 압축해 `model.tar.gz`로 S3 업로드!)
  - 실패 원인 기록: `/opt/ml/output/failure`

### 4.2 Application Auto Scaling & 비용 최적화

```python
import boto3

aas = boto3.client("application-autoscaling")

# 1) Scalable Target 등록 (최소 2대 Multi-AZ ~ 최대 20대)
aas.register_scalable_target(
    ServiceNamespace="sagemaker",
    ResourceId="endpoint/fraud-prod-ep/variant/AllTraffic",
    ScalableDimension="sagemaker:variant:DesiredInstanceCount",
    MinCapacity=2,
    MaxCapacity=20,
)

# 2) Target Tracking 정책: 인스턴스당 분당 호출 수 기준 (GPU 모델에서도 정확!)
aas.put_scaling_policy(
    PolicyName="FraudInvocationsTargetTracking",
    ServiceNamespace="sagemaker",
    ResourceId="endpoint/fraud-prod-ep/variant/AllTraffic",
    ScalableDimension="sagemaker:variant:DesiredInstanceCount",
    PolicyType="TargetTrackingScaling",
    TargetTrackingScalingPolicyConfiguration={
        "TargetValue": 700.0,  # 부하 테스트로 도출한 안전 용량(예: 1,000 req/min의 70%)
        "PredefinedMetricSpecification": {"PredefinedMetricType": "SageMakerVariantInvocationsPerInstance"},
        "ScaleInCooldown": 600,   # 성급한 축소로 인한 플랩핑(Flapping) 방지 (10분)
        "ScaleOutCooldown": 60,   # 트래픽 급증 시 신속 확장 (1분)
    },
)
```

> **🎯 실전/시험 함정**:
> - **Scale-out 지연 고려**: 새 SageMaker 인스턴스가 프로비저닝되고 ECR 이미지 풀 + S3 `model.tar.gz` 다운로드를 마치고 트래픽을 받기까지 보통 **3~6분**이 걸립니다. 따라서 Target Value를 한계치의 **60~70%** 수준으로 보수적으로 잡고, 급격한 예측 가능 스파이크(예: 오전 9시 오픈)에는 **Scheduled Scaling**으로 미리 인스턴스를 늘려두어야 타임아웃을 막습니다.
> - **Graviton & Savings Plans**: CPU 추론은 `ml.c7g`/`ml.m7g`(ARM64 Graviton)로 전환 시 최대 30~40% 가성비 향상, 상시 가동 추론 베이스라인에는 **SageMaker Savings Plans**(1년/3년 약정, 최대 64% 할인)를 적용합니다.

---

## 5. Domain 3 실전 시험 함정 요약 6선

1. **트래픽이 하루 2시간만 발생하고 나머지 22시간은 전혀 없는 2GB CPU 정형 모델 비용을 0에 가깝게 줄여야 한다** → **`SageMaker Serverless Inference`** (유휴 과금 0원, 최대 6GB RAM, 60초 타임아웃).
2. **800MB 의료 영상 DICOM을 GPU로 5분간 분석하고 야간에는 인스턴스를 0으로 끄고 싶다** → Real-Time(25MB/60s 제한) 불가! **`Asynchronous Inference`** + `MinCapacity=0` 오토스케일링이 정답입니다.
3. **동일한 XGBoost 프레임워크를 쓰는 고객사별 500개 경량 모델을 최저 비용으로 실시간 서빙해야 한다** → 500개 엔드포인트 생성 금지! **`Multi-Model Endpoint (MME)`**가 정답입니다.
4. **신규 LLM 모델의 메모리 누수와 P99 지연을 실제 고객 응답에 단 0.1% 영향도 없이 실트래픽으로 검증하려 한다** → Canary가 아니라 **`Shadow Deployment`**(응답은 v1, v2는 미러링 후 폐기·로깅)가 정답입니다.
5. **Dev 계정 Model Registry에서 `Approved`된 모델을 Prod 계정에 배포하려는데 `AccessDenied`가 뜬다** → Prod 계정의 Execution/Deployment Role에 Dev 계정의 **S3 모델 버킷, ECR 리포지토리, KMS CMK** 교차 계정 권한을 부여해야 합니다.
6. **BYOC Docker 추론 컨테이너 배포 시 `HealthCheckFailed`로 엔드포인트 생성이 롤백된다** → 컨테이너가 포트 **`8080`**에서 **`GET /ping` 200 OK**와 `POST /invocations`를 정상 응답하는지 확인하세요.


---

## 6. 심화 실전 Lab: LMI(`vLLM`) 서빙 설정 & Canary Blue/Green 자동 롤백

프로덕션 LLM 및 고가용성 ML 엔드포인트 배포 시 **컨테이너 동시 처리량 극대화**와 **CloudWatch 알람 기반 무중단 자동 롤백**은 MLA-C01 Domain 3의 핵심 실무 역량입니다.

### 6.1 SageMaker LMI (`vLLM` + `Continuous Batching`) `serving.properties` 구성

```properties
# DJL / LMI (Large Model Inference) 컨테이너 설정 파일: serving.properties
engine=Python
option.model_id=s3://ml-models-prod/llama-3-8b-safetensors/
option.rolling_batch=vllm
option.tensor_parallel_degree=1
option.dtype=bf16
option.max_rolling_batch_size=32
option.max_model_len=8192
option.gpu_memory_utilization=0.90
```

* **`option.rolling_batch=vllm`**: PagedAttention과 Continuous Batching을 동시에 활성화해 동시 접속 32명 환경에서 일반 PyTorch 서빙 대비 **5~8배 높은 토큰 처리량**을 기록합니다.
* **`option.tensor_parallel_degree`**: 모델이 단일 GPU에 안 들어갈 때(예: 70B 모델 → `ml.g5.48xlarge` 8×A10G 또는 `ml.p4d.24xlarge` 8×A100) `8`로 지정해 단일 인스턴스 내 NVLink GPU들에 가중치를 병렬 분할합니다.

### 6.2 Blue/Green Canary 트래픽 전환 + CloudWatch 자동 롤백 (`DeploymentConfig`)

```python
blue_green_config = {
    "BlueGreenUpdatePolicy": {
        "TrafficRoutingConfiguration": {
            "Type": "CANARY",
            "CanarySize": {"Type": "CAPACITY_PERCENT", "Value": 10},  # 우선 10%만 신규 Fleet 전환
            "WaitIntervalInSeconds": 600,                              # 10분간 지표 관찰
        },
        "TerminationWaitInSeconds": 300,                               # 전환 후 구버전 5분 대기
        "MaximumExecutionTimeoutInSeconds": 3600,
    },
    "AutoRollbackConfiguration": {
        "Alarms": [
            {"AlarmName": "FraudEndpoint-High-5XX-Errors"},
            {"AlarmName": "FraudEndpoint-P99-Latency-Breach"},
        ]
    },
}
```

### 6.3 추론 지연(Latency) 및 콜드 스타트 트러블슈팅 치트 시트

| 증상 | 근본 원인 | 즉각적 해결 처방 |
| :--- | :--- | :--- |
| **Serverless 엔드포인트 첫 요청이 8초 걸림** | 유휴 후 Cold Start + 거대 모델 S3 다운로드/언패킹 | **`Provisioned Concurrency`** 소량 유지 또는 경량 `Real-Time` 엔드포인트 전환 |
| **Async Scale-to-Zero 복구 시 요청 타임아웃** | `MinCapacity=0`에서 새 EC2+GPU 기동에 3~5분 소요 | `ApproximateBacklogSizePerInstance` 기반 민감한 Scale-out 및 클라이언트 타임아웃 상향 |
| **MME(Multi-Model)에서 특정 모델만 가끔 느림** | 호출 빈도가 낮아 LRU 메모리 캐시에서 언로드된 모델 재로드 | 자주 호출되는 핵심 모델은 전용 엔드포인트 또는 **`Inference Components`** 최소 카피 유지 |
| **Batch Transform 시 `Payload Too Large` / OOM** | 단일 CSV 파일 통째로 전송 또는 `MaxPayloadInMB` 초과 | `SplitType="Line"`, `BatchStrategy="MultiRecord"`, `MaxPayloadInMB=6` 이하 조정 |
