# AWS Certified Machine Learning Engineer – Associate (MLA-C01) 종합 학습 가이드

> **AWS MLA-C01 공식 4대 출제 도메인(Data Preparation 28% · Model Development 26% · Deployment & MLOps 22% · Monitoring, Maintenance & Security 24%)**을 중심으로 **Amazon SageMaker AI · Amazon Bedrock · AWS Glue · Kinesis · Feature Store · Clarify · Model Monitor · VPC/KMS 제로 트러스트 MLOps**까지 하나의 실전 체계로 관통하는 심층 교재 및 **2,000문항 고난도 무중복 CBT**입니다.

<figure class="textbook-figure">
  <img src="images/01_aws_mla_end_to_end_mlops.svg" alt="AWS MLA-C01 End-to-End ML Engineering & MLOps Lifecycle" />
  <figcaption><strong>[그림 1]</strong> AWS MLA-C01 4대 도메인 통합 엔드투엔드 ML 엔지니어링 및 MLOps 라이프사이클 아키텍처</figcaption>
</figure>

---

## 1. AWS MLA-C01 시험 개요 및 MLS-C01과의 핵심 차이

**AWS Certified Machine Learning Engineer – Associate (MLA-C01)**는 단순한 데이터 과학 이론이나 알고리즘 수식을 묻던 기존 Specialty(MLS-C01)와 달리, **프로덕션 환경에서 ML 및 생성형 AI 시스템을 구축·배포·자동화·모니터링·보안 통제하는 실전 MLOps 엔지니어링 역량**을 검증합니다.

| 구분 | AWS MLA-C01 (ML Engineer – Associate) | AWS AIF-C01 (AI Practitioner) | 실전 핵심 포인트 |
| :--- | :--- | :--- | :--- |
| **시험 구조** | **65문항 · 130분** (채점 50 + 비채점 15) | 65문항 · 90분 | 시나리오 기반 아키텍처·운영 트레이드오프 비중 압도적 |
| **합격 기준** | **720 / 1,000점** (약 72% 수준) | 700 / 1,000점 | 복합 오답(유사 SageMaker 기능 비교) 감점 대비 필수 |
| **도메인 비중** | • **D1 데이터 준비 (28%)**<br>• **D2 모델 개발 (26%)**<br>• **D3 배포 & MLOps (22%)**<br>• **D4 모니터링 & 보안 (24%)** | AI/ML 기초 개념 및 Bedrock 활용 중심 | **D1+D4가 전체의 52%** — 데이터 정합성, 드리프트, VPC/KMS 보안 출제율 매우 높음 |
| **생성형 AI 범위** | **Bedrock RAG/Fine-Tuning/Guardrails/Eval**, JumpStart QLoRA, LMI(`vLLM`/`TensorRT-LLM`) | 기본 프롬프트·책임감 있는 AI 개론 | 토큰 비용·지연·환각 방어·PEFT 메모리 계산까지 실무 깊이 출제 |

---

## 2. 4대 공식 출제 도메인 학습 로드맵

### Domain 1: Data Preparation for Machine Learning (28% · 560문항)
- **수집 · 레이크 포맷 · 스트리밍**: S3 파티셔닝 + **Apache Parquet / Apache Iceberg**, **AWS Glue ETL(PySpark) & Glue DataBrew**, **Kinesis Data Streams + Data Firehose** 실시간 피처 파이프라인, **Amazon EMR / EMR Serverless**.
- **특성 공학 · 라벨링 · Skew 방지**: **SageMaker Feature Store**(`Online` ms 조회 vs `Offline` S3 Parquet + `EventTime` 시점 일관성), **SageMaker Data Wrangler**(`.flow` → Processing/Pipeline), **SageMaker Ground Truth**(Active Learning & Private Workforce), **Leakage-free `ColumnTransformer`/`Pipeline`** & SMOTE vs Class Weight.
- **데이터 품질 & 사전 편향 감사**: **SageMaker Clarify Pre-training Bias**(CI, DPL, KL/JS Divergence), **AWS Glue Data Quality(DQDL)** 파이프라인 게이트, **AWS Lake Formation**(LF-Tag 열·행·셀 보안).
- **고속 학습 입력 I/O**: **FastFile Mode** vs **Pipe Mode**(RecordIO/Protobuf/TFRecord) vs **Amazon FSx for Lustre**(S3 Lazy Loading 멀티노드 GPU POSIX) vs **EFS/EBS `gp3`**.

### Domain 2: ML Model Development (26% · 520문항)
- **SageMaker Built-in 알고리즘 정밀 매핑**: **XGBoost** vs **Linear Learner**, **DeepAR**(다변량 연관 시계열 확률 예측) vs **Random Cut Forest(RCF)** vs **IP Insights**, **BlazingText** vs **Object2Vec**, **Factorization Machines** vs **K-Means** vs **LDA/NTM**.
- **분산 학습 · GPU 최적화 & 안정성**: **SMDDP**(EFA Ring AllReduce 데이터 병렬) vs **SMMP**(Tensor/Pipeline Parallelism + ZeRO/FSDP 모델 병렬), **Managed Spot Training + Checkpointing**(`/opt/ml/checkpoints`), **SageMaker Debugger & Profiler**(Overfit/VanishingGradient/DataLoader 병목).
- **HPO · AutoML & 비용 민감 지표**: **Bayesian HPO** vs **Hyperband(조기 중단)** vs **Random/Grid**, **SageMaker Autopilot**(Stack Ensemble vs HPO + 투명 노트북 생성), **PR-AUC / F2-Score / LogLoss** vs ROC-AUC/Accuracy 함정, **L1/L2·Dropout·Early Stopping**.
- **파운데이션 모델 커스터마이징 & 평가**: **Bedrock Knowledge Bases(RAG)** vs **Fine-Tuning** vs **Continued Pre-training**, **SageMaker JumpStart LoRA/QLoRA(PEFT)**, **Bedrock Model Evaluation**(LLM-as-a-Judge + Faithfulness), **Bedrock Guardrails & Intelligent Prompt Routing**.

### Domain 3: Deployment and Orchestration of ML Workflows (22% · 440문항)
- **SageMaker 4대 추론 호스팅 매트릭스**: **Real-Time**(`Multi-Model Endpoint(MME)` · `Inference Components`), **Serverless Inference**(유휴 0원 · 최대 6GB RAM · Cold Start), **Asynchronous Inference**(최대 1GB 페이로드 · 60분 타임아웃 · Scale-to-Zero), **Batch Transform**(오프라인 대용량 분할 후 자동 종료).
- **고성능 LLM 서빙 & 무중단 배포**: **DJL / LMI (`vLLM` · `TensorRT-LLM` PagedAttention + Continuous Batching)**, **Shadow Deployment** vs **ProductionVariants Canary Blue/Green**, **Inference Recommender**, **SageMaker Neo + IoT Greengrass** 엣지 컴파일.
- **MLOps 오케스트레이션 & CI/CD**: **SageMaker Pipelines**(Step Caching · `ConditionStep` · `RegisterModel`), **SageMaker Model Registry**(`PendingManualApproval` → `Approved` 교차 계정 CodePipeline), **Step Functions + EventBridge**, **Managed MLflow / SageMaker Experiments**.
- **컨테이너 & 탄력 확장**: **BYOC(`/ping` · `/invocations` 포트 8080)** vs DLC 확장, **Application Auto Scaling(`SageMakerVariantInvocationsPerInstance`)**, **SageMaker Savings Plans & Graviton**, **AWS Lambda(10GB 컨테이너 + EFS)** 경량 추론.

### Domain 4: ML Solution Monitoring, Maintenance, and Security (24% · 480문항)
- **4대 드리프트 모니터링**: **Model Monitor Data Quality**(피처 분포/스키마 위반 = Covariate Shift), **Model Quality**(Ground Truth Merge = Concept Drift), **Clarify Model Bias & Feature Attribution(SHAP) Drift**, **CloudWatch `ModelLatency` vs `OverheadLatency` & OOM/5XX RCA**.
- **폐쇄 루프 재학습 & 인적 검토**: **EventBridge + CloudWatch Alarm → Pipeline 자동 재학습**, **Amazon A2I(Augmented AI)** 저신뢰 예측 Human-in-the-Loop, **SageMaker ML Lineage Tracking**, **SageMaker Model Cards**.
- **제로 트러스트 네트워크 · 암호화 · IAM**: **Air-Gapped VPC(`enable_network_isolation=True` + PrivateLink)**, **KMS CMK**(S3 · EBS `volume_kms_key` · `encrypt_inter_container_traffic=True`), **IAM Execution Role 최소 권한 + Organizations SCP**, **Amazon Macie PII 탐지 & Guardrails 마스킹**.
- **위협 탐지 · 공급망 & 책임 있는 AI**: **GuardDuty(S3 Protection · Runtime Monitoring)**, **`.safetensors` vs `.pkl` Pickle RCE 차단 & ECR Enhanced Scanning**, **CloudTrail S3 Data Events**, **Responsible AI(Disparate Impact >= 0.8 · Explainability · Robustness)**.

---

## 3. MLA-C01 고득점 실전 시험 황금률 6원칙

1. **가장 관리형·최소 운영 오버헤드(Least Operational Overhead) 해법을 우선 선택하라**: 동일한 기능이라면 직접 EC2에 Airflow/Kubernetes/vLLM을 구축하는 보기보다 **SageMaker Pipelines · Glue ETL · Bedrock Knowledge Bases · Model Monitor · Managed MLflow**가 정답입니다.
2. **추론 호스팅 4대 옵션의 수치 경계를 기계적으로 암기하라**: 실시간 25MB/60s 이내는 **Real-Time**, 유휴 0원 CPU 간헐 트래픽은 **Serverless(6GB/60s)**, 1GB 대용량·60분 이하 GPU 비동기는 **Asynchronous(Scale-to-Zero)**, 엔드포인트 없이 S3 오프라인 일괄 채점은 **Batch Transform**입니다.
3. **Training-Serving Skew와 Data Leakage를 0순위로 차단하라**: 실시간+오프라인 피처 일관성은 **SageMaker Feature Store**, 교차 검증 내 누수 방지는 **`Pipeline` 내부 `fit`**, 시계열 분할은 **`TimeSeriesSplit`**을 선택하세요.
4. **LLM 커스터마이징 3단계 트리를 정확히 구분하라**: 자주 바뀌는 최신 사실·출처 인용(Citation)은 **RAG(Bedrock Knowledge Bases)**, 출력 형식/스타일/어조 적응은 **Fine-Tuning(QLoRA/LoRA)**, 비라벨 방대한 도메인 언어 습득은 **Continued Pre-training**입니다.
5. **보안 문제에서는 '단일 방어'가 아닌 '전 구간(At-Rest + In-Transit + Network Isolation)'을 확인하라**: S3만 암호화하고 EBS `volume_kms_key`나 `encrypt_inter_container_traffic=True`를 빼먹은 보기, 또는 `enable_network_isolation=True` 없이 NAT/인터넷을 열어둔 보기는 감점 함정입니다.
6. **실제 정답 라벨 유무에 따라 Model Monitor 모드를 구분하라**: 정답(Ground Truth) 없이 입력 분포 변화만 볼 때는 **Data Quality**, 사후 실제 정답과 병합해 F1/RMSE 저하를 볼 때는 **Model Quality**, 공정성·SHAP 이동은 **Clarify Bias/Explainability Monitor**입니다.

---

## 4. 공식 AWS 문서 및 추천 학습 레퍼런스

| 영역 | 공식 AWS 문서 (Primary Sources) | 시험 직결 핵심 포인트 |
| :--- | :--- | :--- |
| **MLA-C01 공식 가이드** | [AWS Certified Machine Learning Engineer – Associate ↗](https://aws.amazon.com/certification/certified-machine-learning-engineer-associate/) | 4대 도메인 세부 Task Statement 및 합격 기준 |
| **SageMaker AI 개발자 가이드** | [Amazon SageMaker AI Developer Guide ↗](https://docs.aws.amazon.com/sagemaker/latest/dg/whatis.html) | Feature Store, FastFile/FSx, SMDDP/SMMP, Pipelines, Model Monitor |
| **Amazon Bedrock 문서** | [Amazon Bedrock User Guide ↗](https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html) | Knowledge Bases, Guardrails(Grounding), Model Evaluation, Prompt Routing |
| **Well-Architected ML Lens** | [AWS Well-Architected Machine Learning Lens ↗](https://docs.aws.amazon.com/wellarchitected/latest/machine-learning-lens/machine-learning-lens.html) | MLOps 성숙도, FinOps, Responsible AI, 제로 트러스트 보안 설계 |
