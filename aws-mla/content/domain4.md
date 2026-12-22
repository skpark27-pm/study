# Domain 4: ML Solution Monitoring, Maintenance, and Security (24%)

> **핵심 목표**: 배포된 ML 시스템의 수명을 지키는 **SageMaker Model Monitor(Data Quality · Model Quality)**와 **Clarify(Model Bias · SHAP Attribution Drift)**, **CloudWatch `ModelLatency` vs `OverheadLatency` 장애 RCA**, **EventBridge + A2I 폐쇄 루프 자동 재학습**, 그리고 MLA-C01의 핵심 승부처인 **Air-Gapped VPC Isolation · KMS 전 구간 암호화 · IAM/SCP · Macie PII · GuardDuty · `.safetensors` 공급망 보안 · Model Cards**까지 완벽히 정복합니다.

---

## 1. 프로덕션 4대 드리프트 모니터링 & CloudWatch 장애 진단

모델은 프로덕션에 배포된 순간부터 부패(Model Decay)하기 시작합니다. 세상의 데이터 분포와 사용자 행동이 바뀌기 때문입니다. AWS MLA-C01에서는 **어떤 변화가 발생했을 때 어떤 SageMaker 모니터링 유형을 써야 하는지** 정확히 구분하는 문제가 반복 출제됩니다.

### 1.1 Covariate Drift vs Concept Drift vs Bias/Attribution Drift 매핑

| 드리프트 유형 | 정의 (무엇이 변했는가?) | Ground Truth 라벨 필요 여부 | AWS 모니터링 도구 | 대표 실전 사례 |
| :--- | :--- | :--- | :--- | :--- |
| **Data Quality / Feature Drift (Covariate Shift)** | 입력 피처 $P(X)$ 분포 이동, 결측치(Null) 급증, 스키마/데이터 타입 깨짐 | **불필요** (실시간 입력 캡처만으로 즉시 탐지) | **Model Monitor (Data Quality)** | 업스트림 단위 변경(원→달러), 특정 연령대 유입 급증, 센서 고장 Null 유입 |
| **Model Quality / Concept Drift** | 입력 분포 $X$는 비슷하나 **입력과 정답의 관계 $P(Y \mid X)$가 변해** F1/RMSE 급락 | **필수** (추론 ID 기준 사후 정답 Ground Truth 병합) | **Model Monitor (Model Quality)** | 인플레이션/팬데믹으로 동일 소득 대비 대출 부도율 급변 |
| **Model Bias Drift** | 보호 속성(성별·지역·연령) 간 예측 격차(DI, DPPL)가 허용 임계치를 이탈 | 권장 (라벨 없이 예측 편향 DPPL/DI 감시 가능) | **SageMaker Clarify (Model Bias Monitor)** | 특정 연령대 대출 거절률이 배포 당시보다 2배 이상 편향 확대 |
| **Feature Attribution Drift** | 모델 예측에 가장 크게 기여하는 피처 순위(Kernel SHAP)가 베이스라인 대비 이동 | 불필요 | **SageMaker Clarify (Explainability Monitor)** | 학습 때는 `신용점수`가 1위였으나 운영 중 `우편번호` 기여도가 1위로 역전 |

### 1.2 Data Capture + Model Monitor 동작 아키텍처

```
[실시간 추론 요청] ──▶ SageMaker Endpoint (DataCaptureConfig: sample_percentage=20~100%, KMS 암호화)
                             │
                             ▼ (입력 JSON/CSV + 예측값 + inferenceId 저장)
                      S3 Data Capture Bucket
                             │
      ┌──────────────────────┴──────────────────────┐
      ▼ (매시간/매일 스케줄 Processing Job)         ▼ (사후 실제 정답 도착 시)
 [Data Quality Monitor]                     S3 Ground Truth Labels (inferenceId 매칭)
  Baseline Statistics/Constraints 비교               │
      │                                              ▼
      ▼                                     [Model Quality Monitor]
  CloudWatch Metrics & constraint_violations.json (F1/Precision/RMSE 위반 알람)
```

#### [실전 Lab] SageMaker Endpoint Data Capture & Model Quality Monitor 설정

```python
from sagemaker.model_monitor import DataCaptureConfig, ModelQualityMonitor, EndpointInput
from sagemaker.model_monitor.dataset_format import DatasetFormat

# 1) 엔드포인트 배포 시 입출력 데이터 캡처 활성화 (KMS CMK 암호화 필수!)
data_capture_config = DataCaptureConfig(
    enable_capture=True,
    sampling_percentage=100,
    destination_s3_uri="s3://ml-monitoring-prod/data-capture/fraud-ep/",
    kms_key_id="arn:aws:kms:ap-northeast-2:123456789012:key/abcd-1234",
    capture_options=["Input", "Output"],
    csv_content_types=["text/csv"],
    json_content_types=["application/json"],
)

# 2) Ground Truth 병합 기반 Model Quality Monitor 생성 & 스케줄링
mq_monitor = ModelQualityMonitor(
    role=role,
    instance_count=1,
    instance_type="ml.m5.xlarge",
    volume_kms_key="arn:aws:kms:ap-northeast-2:123456789012:key/abcd-1234",
    sagemaker_session=session,
)

mq_monitor.create_monitoring_schedule(
    monitor_schedule_name="fraud-model-quality-daily",
    endpoint_input=EndpointInput(
        endpoint_name="fraud-prod-ep",
        destination="/opt/ml/processing/input/endpoint",
        start_time_offset="-PT24H",
        end_time_offset="-PT1H",
        probability_attribute="probability",
        probability_threshold_attribute=0.5,
    ),
    ground_truth_input="s3://ml-monitoring-prod/ground-truth/fraud-ep/",
    problem_type="BinaryClassification",
    output_s3_uri="s3://ml-monitoring-prod/reports/model-quality/",
    schedule_expression="cron(0 2 * * ? *)",  # 매일 새벽 2시 실행
)
```

> **🎯 실전/시험 함정 (Label Delay & `inferenceId`)**: 사기 탐지나 신용대출 부도는 추론 시점에는 정답(Ground Truth)을 알 수 없고 **며칠~수주 뒤에야** 실제 사기 확정/부도 라벨이 들어옵니다. 따라서 실시간 추론 호출 시 반드시 고유한 `InferenceId`를 전달해 캡처 로그에 남기고, Ground Truth 파일도 동일한 `inferenceId`를 키로 저장하며, `start_time_offset`을 라벨 지연 기간(예: `-P30D`)에 맞춰 병합해야 합니다!

### 1.3 CloudWatch 엔드포인트 장애 RCA: `ModelLatency` vs `OverheadLatency`

프로덕션 API에서 P99 응답 시간이 갑자기 200ms에서 2,500ms로 치솟았다면 CloudWatch 지표 2개를 가장 먼저 비교하세요:

* **`ModelLatency`**: 요청이 **추론 컨테이너 내부**로 들어가 모델 추론을 수행하고 나올 때까지의 순수 시간(마이크로초 단위).
  - *급증 원인*: 입력 배치 크기 증가, LLM 출력 토큰 폭증, GPU/CPU 포화(`GPUUtilization` 100%), 모델 코드 내 비효율적 전처리 루프.
  - *해결*: 인스턴스 Scale-Up(GPU 업그레이드), LMI(`vLLM`) 적용, `InvocationsPerInstance` 기반 Auto Scaling 목표치 하향.
* **`OverheadLatency`**: SageMaker 프론트엔드 프록시가 요청을 받아 컨테이너로 넘기고 응답을 돌려주는 데 걸린 오버헤드 시간(`TotalLatency - ModelLatency`).
  - *급증 원인*: 초대형 페이로드(20MB 이미지) 네트워크 전송/직렬화, VPC/PrivateLink 지연, 워커 프로세스 수 부족으로 컨테이너 소켓 큐 대기.
  - *해결*: 페이로드 압축/크기 축소(또는 Async 전환), `MODEL_SERVER_WORKERS` 조정.
* **`Invocation5XXErrors` + `MemoryUtilization` 100%**: 컨테이너 내부 OOM(Out of Memory) 크래시 또는 Python 추론 스크립트 예외 → CloudWatch Logs `/aws/sagemaker/Endpoints/<name>` 확인 및 메모리 상위 인스턴스 교체 또는 `max_concurrent_invocations` 제한.

---

## 2. 폐쇄 루프(Closed-Loop) 자동 재학습 · A2I & Lineage 거버넌스

### 2.1 EventBridge + CloudWatch Alarm → SageMaker Pipeline 자동 재학습

```
Model Monitor 위반 감지 ──▶ CloudWatch Custom Metric (예: F1 < 0.80 or feature_drift > 0.2)
        │
        ▼
CloudWatch Alarm (ALARM 상태 전이)
        │
        ▼
Amazon EventBridge Rule ──▶ Target: SageMaker Pipeline Execution (또는 Step Functions)
        │
        ▼
[최신 Feature Store/Iceberg 데이터 추출 → 재학습 → 평가 ConditionStep]
        │
        ▼ (품질 통과 시)
Model Registry 등록 (Approved / PendingManualApproval) ──▶ CodePipeline Canary 배포
```

> **🎯 실전/시험 함정**: 단순한 주간 Cron 재학습은 드리프트가 없을 때도 비싼 GPU를 낭비하고, 반대로 프로모션/외부 사고로 급격한 드리프트가 터졌을 때는 다음 주까지 방치합니다. **드리프트 알람 기반 이벤트 드리븐 재학습(Event-Driven CT)** + **Quality Gate(`ConditionStep`)** 조합이 모범 답안입니다! (또한 재학습 시에도 데이터가 오염되었을 수 있으므로 자동 프로덕션 배포 전 반드시 Validation Set 성능 검증과 Canary 안전장치를 둡니다.)

### 2.2 Amazon Augmented AI (A2I) — 실시간 저신뢰 예측 Human-in-the-Loop

* **Ground Truth vs A2I 차이 (시험 단골 구분)**:
  - **Ground Truth**: 모델 학습 **전(Pre-training)**에 대규모 원시 데이터셋의 정답 라벨을 만들기 위한 오프라인 라벨링 서비스.
  - **Amazon A2I**: 이미 배포된 모델(Textract, Rekognition, 또는 커스텀 SageMaker 엔드포인트)이 **실시간 프로덕션 추론(Live Inference)**을 수행할 때, 예측 신뢰도(Confidence Score)가 임계치(예: `< 0.85`) 미만인 애매한 건만 조건부로 사람 검토자에게 보내 실시간 검수를 받고 그 결과를 S3에 쌓아 재학습에 활용하는 서비스입니다.

### 2.3 ML Lineage Tracking & SageMaker Model Cards

1. **SageMaker ML Lineage Tracking**:
   - SageMaker Pipelines/Experiments/Model Registry를 사용하면 Context, Action, Artifact(S3 데이터셋·코드·모델), Association 간 **방향성 계보 그래프(DAG)**가 자동 생성됩니다.
   - 규제 감사 시 *"현재 프로덕션 엔드포인트 `ep-prod-v4`가 정확히 어떤 S3 데이터셋 버전과 전처리 스크립트 해시로 학습되었는가?"*를 단 몇 줄의 API(`LineageQuery`)로 역추적합니다.
2. **SageMaker Model Cards**:
   - 모델의 의도된 용도(Intended Uses), 금지된 오용 사례, 학습/평가 데이터 분포, Clarify 공정성/성능 지표, 모델 한계와 완화 계획을 구조화 JSON 및 감사 보고서 PDF로 관리하는 **모델 위험 관리(MRM) 표준 아티팩트**입니다.

---

## 3. 제로 트러스트 ML 네트워크 격리 · KMS 암호화 & IAM 거버넌스

AWS MLA-C01 Domain 4에서 가장 까다로운 오답 함정은 보안 영역입니다. **네트워크 격리(VPC)**, **전 구간 암호화(KMS)**, **권한 경계(IAM/SCP)** 3가지가 모두 빈틈없이 맞아떨어져야 정답이 됩니다.

### 3.1 Air-Gapped VPC Training & Inference 아키텍처

```
+-------------------------------------------------------------------------+
| Customer Private VPC (No Internet Gateway / No NAT Gateway)             |
|                                                                         |
|  +-------------------------------------------------------------------+  |
|  | Private Subnets                                                   |  |
|  |  [SageMaker Studio / Training Job / Inference Endpoint]           |  |
|  |   · enable_network_isolation=True (컨테이너 아웃바운드 전면 차단) |  |
|  |   · Security Group (Egress 제한)                                  |  |
|  +---------+----------------------+----------------------+-----------+  |
|            │                      │                      │              |
|            ▼                      ▼                      ▼              |
|   [S3 Gateway Endpoint]  [Interface VPC Endpoints (AWS PrivateLink)]    |
|    (무료, VPC 라우팅)     · com.amazonaws.<reg>.sagemaker.api / runtime |
|                           · com.amazonaws.<reg>.ecr.api / dkr           |
|                           · com.amazonaws.<reg>.kms / logs / sts        |
+-------------------------------------------------------------------------+
```

#### [실전 Lab] 완전 격리(Air-Gapped) + 전 구간 KMS CMK 암호화 SageMaker Estimator

```python
from sagemaker.estimator import Estimator

secure_estimator = Estimator(
    image_uri="123456789012.dkr.ecr.ap-northeast-2.amazonaws.com/custom-xgb:1.7",
    role="arn:aws:iam::123456789012:role/SageMakerFraudTrainRole",
    instance_count=2,
    instance_type="ml.m5.2xlarge",
    output_path="s3://ml-models-encrypted-prod/artifacts/",
    # 1) 네트워크 격리: 컨테이너 내부에서 외부 인터넷 접속(pip install 등) 완전 차단!
    enable_network_isolation=True,
    # 2) 고객 VPC Private Subnet & Security Group 배치
    subnets=["subnet-0111222333aaa", "subnet-0444555666bbb"],
    security_group_ids=["sg-0999888777ccc"],
    # 3) 전 구간 KMS CMK 암호화 (출력 S3 + 로컬 EBS 볼륨 + 노드 간 통신!)
    output_kms_key="arn:aws:kms:ap-northeast-2:123456789012:key/cmk-ml-prod",
    volume_kms_key="arn:aws:kms:ap-northeast-2:123456789012:key/cmk-ml-prod",
    encrypt_inter_container_traffic=True,
)
```

> **🎯 실전/시험 4대 보안 함정 (놓치면 즉시 오답!)**:
> 1. **`enable_network_isolation=True` + `pip install` 충돌**: 네트워크 격리를 켜면 학습 컨테이너가 인터넷의 PyPI나 HuggingFace Hub에 접속할 수 없어 `requirements.txt` 설치가 실패합니다! 반드시 모든 의존성과 사전 학습 가중치를 **자사 ECR 이미지 내부 또는 Private S3/AWS CodeArtifact**에 미리 담아 두어야 합니다.
> 2. **EBS `volume_kms_key` 누락**: S3 버킷 기본 암호화(SSE-KMS)만 켜고 `volume_kms_key`를 빠뜨리면, File Mode/FastFile로 로컬 EBS 디스크에 내려받은 학습 데이터와 체크포인트가 고객 관리 키(CMK)로 암호화되지 않아 컴플라이언스 감사에 탈락합니다.
> 3. **`encrypt_inter_container_traffic=True` 누락**: 멀티노드 분산 학습(SMDDP/SMMP) 시 노드 간 기울기(Gradient)와 활성화 텐서가 평문 TCP로 오갈 수 있으므로 반드시 인터컨테이너 암호화를 활성화해야 합니다(약간의 성능 오버헤드 존재하나 규제 환경 필수).
> 4. **S3 Gateway Endpoint + VPC Endpoint Policy**: Private VPC에서 S3에 연결할 때 **S3 Gateway Endpoint**는 무료이며, Endpoint Policy로 오직 지정된 ML 버킷만 허용하면 악성 코드가 공격자 외부 S3 버킷으로 데이터를 유출(Exfiltration)하는 것까지 차단할 수 있습니다!

### 3.2 IAM 최소 권한 · Organizations SCP & Presigned URL 통제

* **SageMaker Execution Role 분리**: 팀별/프로젝트별로 Execution Role을 분리하고, `s3:GetObject`/`PutObject` 권한을 전체 `*`가 아닌 특정 프로젝트 S3 Prefix(`arn:aws:s3:::ml-lake/team-fraud/*`)로 제한합니다.
* **AWS Organizations SCP (예방적 가드레일)**:
  - `sagemaker:CreateDomain`이나 `CreateNotebookInstance`에서 `DirectInternetAccess == "Enabled"`이면 `Deny` 처리 (`"sagemaker:DirectInternetAccess": "Enabled"`).
  - `CreateTrainingJob` 요청 시 `sagemaker:VolumeKmsKey`가 없거나 `sagemaker:NetworkIsolation`이 `false`이면 조직 전체에서 생성 자체를 거부(`Deny`).
* **Studio Presigned URL 사내망 제한**: `sagemaker:CreatePresignedDomainUrl` 호출 시 `aws:SourceIp` 또는 `aws:SourceVpce` 조건 키를 강제해 외부 카페 Wi-Fi에서 Studio URL 생성·접속 차단.

### 3.3 Amazon Macie PII 탐지 & Bedrock Guardrails 마스킹

* **Amazon Macie**: 학습 데이터 레이크 S3 버킷을 스캔해 실수로 적재된 주민등록번호, 신용카드, 여권번호, AWS 비밀키 등 PII를 탐지하고 Security Hub/EventBridge로 경보를 보냅니다.
* **왜 학습 전 PII 제거가 절대적인가?**: LLM 파인튜닝 또는 임베딩 인덱싱에 고객 PII가 한 번 들어가 모델 가중치에 암기(Memorization)되면 사후에 특정 1명의 데이터만 지우는 것(Machine Unlearning)이 사실상 불가능합니다. 반드시 **Macie 탐지 + Glue/Comprehend PII Redaction**을 학습 파이프라인 투입 전에 강제하고, 추론 입출력에는 **Bedrock Guardrails PII Filter**를 이중으로 씌워야 합니다.

---

## 4. 위협 탐지 · 공급망 보안 & Responsible AI

### 4.1 Amazon GuardDuty — ML 데이터 레이크 및 컨테이너 런타임 보호

* **GuardDuty S3 Protection**: CloudTrail 데이터 이벤트를 분석해 ML 학습용 S3 버킷에 대한 비정상적 대량 다운로드, 익명 접근, Tor IP 출처 다운로드, 권한 상승 시도 등 데이터 유출(Exfiltration) 징후를 즉시 탐지합니다.
* **GuardDuty Runtime Monitoring**: SageMaker/EKS/ECS 컨테이너 내부에서 발생하는 암호화폐 채굴(Cryptojacking), 비정상 외부 리버스 셸, 권한 탈취 프로세스 실행을 eBPF 에이전트 기반으로 실시간 포착합니다.

### 4.2 모델 직렬화 공급망 보안: `.safetensors` vs `.pkl` (Pickle RCE) & ECR Scanning

* **Python Pickle(`.pkl`, `.pt`, `.bin`)의 치명적 위험**: `pickle.load()` / `torch.load(weights_only=False)`는 역직렬화 과정에서 파일 내 임의의 Python 바이트코드(`__reduce__`)를 실행할 수 있어, 오염된 외부 오픈소스 가중치 파일을 로드하는 순간 사내 VPC 내부에서 원격 코드 실행(RCE)이 발생합니다!
* **방어 원칙**:
  1. 반드시 순수 텐서 데이터만 저장해 코드 실행 자체가 불가능한 **`.safetensors`** 포맷만 승인합니다.
  2. 외부 모델/패키지는 사내 보안 검증 후 **Private S3 + AWS CodeArtifact**에 미러링합니다.
  3. **Amazon Inspector 기반 ECR Enhanced Scanning**으로 추론/학습 Docker 이미지의 OS 및 Python 라이브러리 CVE 취약점을 지속 모니터링합니다.

### 4.3 AWS CloudTrail Data Events vs Management Events

* 기본 CloudTrail Management Events는 `CreateTrainingJob`, `CreateEndpoint` 등 **제어 평면 API 호출만 기록**하며 누가 S3 버킷에서 학습 CSV 파일이나 `model.tar.gz`를 내려받았는지(`s3:GetObject`)는 남기지 않습니다.
* 감사 추적성(Auditability)을 위해 **핵심 ML 데이터/모델 S3 버킷 ARN에 한정해 `CloudTrail Data Events`를 활성화**하여 객체 단위 접근 이력을 변조 불가 상태로 보존합니다.

### 4.4 Responsible AI (책임 있는 AI) 5대 정량 통제 기준

| 차원 | 핵심 측정 지표 및 검증 도구 | 프로덕션 적용 기준 |
| :--- | :--- | :--- |
| **Fairness (공정성)** | **Disparate Impact (DI = 소외그룹 양성률 / 우대그룹 양성률)** · Clarify | 법적·실무적 4/5 규칙(**`0.8 <= DI <= 1.25`**) 및 `DPL ≈ 0` 유지 |
| **Explainability (설명성)** | **Kernel SHAP / TreeSHAP** · Clarify · Partial Dependence Plot(PDP) | 대출 거절·의료 판단 시 개별 예측 사유(Local SHAP) 및 전역 중요도 제공 |
| **Privacy & Security** | Macie PII 탐지 · Bedrock Guardrails PII 마스킹 · PrivateLink/KMS | 학습 데이터 비식별화 및 프롬프트 인젝션/탈옥(Jailbreak) 방어 |
| **Robustness (견고성)** | 입력 스키마 검증(DQDL) · Adversarial/Prompt Attack Evaluation | 변조·노이즈 입력에 따른 오동작 차단 및 저신뢰 시 **A2I/안전 폴백** |
| **Governance & Sustainability** | **Model Cards · ML Lineage · Inferentia/Graviton · Spot/Serverless** | 감사 가능한 계보 유지 및 불필요한 상시 GPU 유휴 전력·비용 제거 |

---

## 5. Domain 4 실전 시험 함정 요약 6선

1. **Ground Truth 라벨이 60일 뒤에나 수집되는데, 배포 다음 날 모델 입력 분포가 갑자기 이상해졌다** → 라벨이 불필요한 **`Model Monitor Data Quality`**(피처 분포/결측치/스키마 감시)를 먼저 가동해야 합니다.
2. **입력 피처 통계는 완전히 정상인데 실제 모델 예측 정확도(F1)만 0.88에서 0.62로 추락했다** → Concept Drift! 사후 라벨을 `inferenceId`로 병합하는 **`Model Monitor Model Quality`**로 탐지하고 **EventBridge → SageMaker Pipeline**으로 재학습해야 합니다.
3. **CloudWatch에서 `OverheadLatency`는 5ms인데 `ModelLatency`만 1,200ms로 치솟았다** → 네트워크/프록시 문제가 아니라 **컨테이너 내부 모델 추론 연산(GPU 포화 또는 배치/토큰 폭증)**이 병목입니다.
4. **`enable_network_isolation=True`로 학습 잡을 돌리니 `pip install` 단계에서 타임아웃 실패한다** → 인터넷 아웃바운드가 차단되었으므로 의존성과 베이스 모델을 **ECR 이미지 또는 Private S3/CodeArtifact**에 사전 번들링해야 합니다.
5. **S3 버킷은 KMS CMK로 암호화했는데 보안 감사에서 "학습 인스턴스 임시 디스크가 고객 키로 암호화되지 않았다"고 지적받았다** → Estimator에 **`volume_kms_key`**와 **`output_kms_key`**, **`encrypt_inter_container_traffic=True`**를 모두 명시해야 합니다.
6. **외부에서 내려받은 오픈소스 `.bin`/`.pkl` 모델 가중치 로드 시 보안 팀이 RCE 위험을 경고한다** → 임의 코드 실행이 불가능한 **`.safetensors`** 포맷으로 변환·검증하고 **ECR Enhanced Scanning(Inspector)** 및 **GuardDuty Runtime Monitoring**을 적용하세요.


---

## 6. 심화 실전 Lab: Organizations SCP 가드레일 & 폐쇄 루프 EventBridge 자동화

보안 감사(Compliance)와 MLOps 자율 복구를 코드 수준으로 완결하는 실전 정책 및 이벤트 패턴입니다.

### 6.1 AWS Organizations SCP — 암호화/네트워크 격리 미준수 학습 잡 원천 차단

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyUnencryptedOrNonIsolatedSageMakerTraining",
      "Effect": "Deny",
      "Action": "sagemaker:CreateTrainingJob",
      "Resource": "*",
      "Condition": {
        "BoolIfExists": {
          "sagemaker:NetworkIsolation": "false",
          "sagemaker:InterContainerTrafficEncryption": "false"
        }
      }
    },
    {
      "Sid": "RequireVolumeKmsKeyOnSageMakerTraining",
      "Effect": "Deny",
      "Action": "sagemaker:CreateTrainingJob",
      "Resource": "*",
      "Condition": {
        "Null": {
          "sagemaker:VolumeKmsKey": "true"
        }
      }
    }
  ]
}
```

### 6.2 EventBridge Rule — Model Monitor 드리프트 위반 시 Pipeline 자동 재학습 트리거

```json
{
  "source": ["aws.cloudwatch"],
  "detail-type": ["CloudWatch Alarm State Change"],
  "detail": {
    "alarmName": ["fraud-data-quality-drift-alarm", "fraud-model-quality-f1-drop"],
    "state": {
      "value": ["ALARM"]
    }
  }
}
```
* **Target**: SageMaker Pipeline (`StartPipelineExecution`) + SNS 알림(ML 엔지니어 슬랙/이메일 경보).
* **안전 가드레일**: 재학습 파이프라인이 무한 루프(드리프트 → 재학습 → 또 알람 → 즉시 재학습)에 빠지지 않도록 **Cool-down 기간(예: 하루 1회 제한)**을 두거나 DynamoDB 락/Step Functions 상태 확인을 결합하는 것이 프로덕션 정석입니다.

### 6.3 Model Monitor 비용 및 정확도 최적화 베스트 프랙티스

1. **Data Capture 샘플링 조절**: 초당 10,000건 추론 엔드포인트에서 `sampling_percentage=100`으로 24시간 캡처하면 S3 저장 비용과 시간당 Model Monitor Processing 비용이 급증합니다. 통계적 대표성이 충분하다면 **`sampling_percentage=10~20`**으로 조정하고 S3 Lifecycle 규칙으로 90일 후 Glacier/만료 처리하세요.
2. **모니터링 인스턴스 라이트사이징**: Model Monitor 기본 인스턴스는 `ml.m5.xlarge`이지만, 캡처 데이터가 소량이면 `ml.t3.medium` 또는 `ml.m5.large`로 낮추어 고정 운영 비용을 절감할 수 있습니다.
3. **LLM / 비정형 텍스트 모니터링**: 정형 테이블용 기본 Data Quality Monitor는 이미지 픽셀이나 자유 텍스트 임베딩 드리프트를 직접 비교하기 어렵습니다. 비정형/LLM 시스템에서는 **텍스트 길이, 토큰 수, 언어 분포, 임베딩 코사인 거리 요약치, Bedrock Guardrails 차단률, 사용자 Thumbs-up/down 피드백**을 커스텀 CloudWatch 메트릭으로 발행해 감시하세요.
