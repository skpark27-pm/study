# 📖 AWS MLA-C01 대백과 용어사전

> **AWS Certified Machine Learning Engineer – Associate (MLA-C01) 전 도메인 핵심 서비스·알고리즘·분산학습·추론 아키텍처·MLOps·모니터링·생성형 AI·보안 개념 76선을 정의 → 동작 원리 → 실전/시험 함정 순서로 총망라한 대백과 사전입니다.**

---

## 제1장. 데이터 준비 · 레이크하우스 · Feature Store (Domain 1)

### 1.1 Amazon S3 + Apache Parquet
- **핵심 정의**: AWS ML 데이터 레이크의 표준 저장 계층으로, 행이 아닌 **열(Column) 단위로 압축·저장**하는 오픈소스 컬럼형 파일 포맷입니다.
- **동작 원리**: 필요한 피처 컬럼만 선택적으로 읽고(Column Pruning) 딕셔너리/RLE 인코딩과 Min/Max 통계 기반 필터링(Predicate Pushdown)을 수행해 CSV 대비 스캔 I/O와 비용을 극적으로 줄입니다.
- **실전/시험 함정**: Athena/Glue/Feature Store Offline Store의 기본 포맷이지만, 단일 행 단위 빈번한 `UPDATE`/`DELETE`나 시점 롤백(Time Travel)이 필요하면 **Apache Iceberg** 테이블 포맷을 결합해야 합니다.

### 1.2 Apache Iceberg on AWS
- **핵심 정의**: S3 위 대용량 Parquet 파일에 **ACID 트랜잭션, 스키마 진화, Time Travel 스냅샷 격리**를 제공하는 오픈 테이블 포맷입니다.
- **동작 원리**: 불변 메타데이터 스냅샷 트리를 유지해 여러 Spark/Glue 작업이 동시에 안전하게 Upsert/Delete를 수행하고, 특정 과거 시점(`FOR SYSTEM_TIME AS OF`)의 학습 데이터셋을 100% 동일하게 재현합니다.
- **실전/시험 함정**: 모델 재학습 검증 시 "지난달 학습에 사용한 정확히 동일한 데이터 스냅샷 재현" 문제가 나오면 일반 S3 덮어쓰기 대신 Apache Iceberg Time Travel 또는 S3 Versioning이 정답입니다.

### 1.3 AWS Glue ETL (PySpark & DynamicFrame)
- **핵심 정의**: 서버 인프라 프로비저닝 없이 대용량 데이터를 정제·변환·카탈로그화하는 **서버리스 Spark ETL** 서비스입니다.
- **동작 원리**: Auto Scaling 워커 풀과 `Job Bookmark`(이미 처리한 S3 파일 체크포인트 추적)를 통해 증분 데이터만 효율적으로 Parquet/Iceberg로 변환합니다.
- **실전/시험 함정**: 운영 오버헤드가 최소화된 배치 정제에는 Glue가 정석이며, 세밀한 YARN/Spot 튜닝이나 수백 TB 커스텀 Spark 클러스터 제어가 필요할 때만 Amazon EMR을 선택합니다.

### 1.4 AWS Glue DataBrew
- **핵심 정의**: SQL이나 PySpark 코드를 작성하지 않고 **250+ 내장 시각적 변환**으로 데이터를 프로파일링·정제하는 노코드(No-code) 데이터 준비 도구입니다.
- **동작 원리**: 결측치 대체, PII 마스킹, 이상치 제거, 원-핫 인코딩을 GUI 레시피(Recipe)로 저장해 반복 스케줄 파이프라인으로 실행합니다.
- **실전/시험 함정**: ML 특화 Target Leakage 진단이나 SageMaker Pipeline/Feature Store 직접 내보내기 통합이 필요하면 **SageMaker Data Wrangler**가 더 적합합니다.

### 1.5 AWS Glue Data Quality (DQDL)
- **핵심 정의**: 오픈소스 Deequ 기반으로 Glue Data Catalog와 ETL 파이프라인 내 데이터 무결성을 검증하는 자동화 품질 게이트입니다.
- **동작 원리**: `DQDL(Data Quality Definition Language)`로 `IsComplete`, `IsUnique`, `RowCount`, `ColumnCorrelation` 규칙을 선언해 기준 미달 시 학습 파이프라인 진입을 차단합니다.
- **실전/시험 함정**: 학습 **전(Pre-training)** ETL 단계의 데이터 스키마·결측 게이트는 Glue Data Quality이고, 배포 **후(Post-deployment)** 실시간 추론 트래픽 감시는 SageMaker Model Monitor입니다.

### 1.6 Amazon Kinesis Data Streams (KDS)
- **핵심 정의**: 초당 수십만 건의 실시간 이벤트를 수집·버퍼링하고 다수 소비자에게 동시 스트리밍하는 저지연 데이터 스트림 서비스입니다.
- **동작 원리**: 샤드(쓰기 1MB/s, 읽기 2MB/s) 또는 On-Demand 용량으로 동작하며, Managed Flink나 Lambda가 소비해 실시간 피처를 계산합니다(최대 365일 리플레이 보존).
- **실전/시험 함정**: 여러 실시간 소비자(Flink + Firehose)가 동시에 읽거나 장애 시 과거 이벤트 리플레이가 필요할 때 KDS를 씁니다.

### 1.7 Amazon Data Firehose
- **핵심 정의**: 스트리밍 데이터를 코딩과 샤드 관리 없이 S3/Redshift/OpenSearch로 자동 적재하는 완전 서버리스 전송 파이프라인입니다.
- **동작 원리**: 설정된 버퍼 크기(1~128MB)나 시간(60~900초) 단위로 데이터를 모아 **JSON → Parquet/ORC 포맷 변환** 및 동적 파티셔닝을 수행해 S3에 저장합니다.
- **실전/시험 함정**: 최소 60초 버퍼링 지연이 존재하므로 밀리초 단위 실시간 추론 피처 업데이트에는 KDS+Lambda/Flink를 써야 합니다.

### 1.8 Amazon EMR / EMR Serverless
- **핵심 정의**: 페타바이트급 빅데이터 처리를 위해 Apache Spark, Hive, Presto, Hudi 등을 실행하는 관리형 빅데이터 클러스터 및 서버리스 실행 환경입니다.
- **동작 원리**: EC2 Spot Task 노드를 혼합하거나 클러스터 크기·JVM 튜닝을 세밀하게 제어해 초대규모 분산 전처리 및 Spark MLlib 작업을 처리합니다.
- **실전/시험 함정**: 소규모(GB급) 정제에 EMR on EC2를 쓰면 클러스터 기동 시간과 관리 오버헤드가 과도하므로 Glue ETL이나 Data Wrangler를 우선 검토하세요.

### 1.9 Amazon SageMaker Feature Store (Online / Offline)
- **핵심 정의**: ML 피처의 전사 재사용과 **학습-서빙 일관성(Training-Serving Skew 제거)**을 보장하는 중앙 피처 저장소입니다.
- **동작 원리**: `RecordIdentifier`와 `EventTime`을 기준으로 최신 값 1건을 밀리초 조회하는 **Online Store**와 전체 이력을 S3 Parquet으로 축적하는 **Offline Store**를 단일 정의로 이중 동기화합니다.
- **실전/시험 함정**: Offline Store에서 과거 학습 데이터를 추출할 때 `EventTime` 기준 **Point-in-Time (ASOF) 조인**을 하지 않으면 미래 피처가 섞이는 Data Leakage가 발생합니다.

### 1.10 Training-Serving Skew (학습-서빙 불일치)
- **핵심 정의**: 오프라인 모델 학습 시 계산한 피처 로직/분포와 온라인 실시간 추론 시 입력되는 피처 값·전처리 방식이 달라 성능이 급락하는 현상입니다.
- **동작 원리**: 학습(Python/Spark)과 서빙(Java/Go API) 코드의 이원화, 결측치 처리 차이, 또는 실시간 집계 창(Window) 불일치로 발생합니다.
- **실전/시험 함정**: 해결 정답은 **SageMaker Feature Store** 도입 또는 전처리-모델을 하나로 묶은 **Scikit-learn Pipeline / Serial Inference Pipeline** 직렬화입니다.

### 1.11 Amazon SageMaker Data Wrangler
- **핵심 정의**: SageMaker Studio 내에서 코딩 없이 탐색적 데이터 분석(EDA)과 300+ 피처 변환을 수행하는 시각적 ML 데이터 준비 도구입니다.
- **동작 원리**: Target Leakage 경고, Quick Model 중요도 검증, Clarify 편향 분석을 즉시 수행하고 `.flow`를 **Processing Job / Pipeline Step**으로 내보냅니다.
- **실전/시험 함정**: 프로덕션 자동화 파이프라인에는 Studio 세션에서 수동 실행하지 않고 내보낸 Processing/Pipeline 스텝으로 실행해야 합니다.

### 1.12 Amazon SageMaker Ground Truth
- **핵심 정의**: 이미지·텍스트·비디오·3D 포인트 클라우드 등에 고품질 정답 라벨을 구축하는 관리형 데이터 라벨링 서비스입니다.
- **동작 원리**: **Active Learning(Automated Data Labeling)**으로 모델이 확신하는 샘플은 자동 라벨링하고 모호한 샘플만 인간에게 보내며 다수 작업자 합의로 비용을 최대 70% 절감합니다.
- **실전/시험 함정**: PII·의료·금융 기밀 데이터에 퍼블릭 **Mechanical Turk**를 선택하면 즉시 보안 위반 오답입니다. 반드시 **Private Workforce(Cognito)** 또는 NDA **Vendor**를 선택하세요.

### 1.13 Amazon SageMaker Clarify (Pre-training Bias)
- **핵심 정의**: 모델 학습 전 데이터셋 자체에 내재된 불균형과 공정성 편향을 정량 진단하는 도구입니다.
- **동작 원리**: **CI(Class Imbalance)**, **DPL(Difference in Proportions of Labels)**, **KL/JS Divergence**, **CDDL** 지표를 산출해 보호 속성(성별·연령) 간 라벨 격차를 보고합니다.
- **실전/시험 함정**: Clarify의 사전 편향 보고서는 진단(Detection) 도구일 뿐 자동으로 데이터를 보정해 주지는 않으므로 리샘플링·가중치 조정을 후속 적용해야 합니다.

### 1.14 AWS Lake Formation (LF-Tag Column/Row Security)
- **핵심 정의**: S3 데이터 레이크 위에 데이터베이스·테이블·컬럼·행·셀 수준의 세밀한 RBAC 접근 제어를 구현하는 거버넌스 서비스입니다.
- **동작 원리**: `LF-Tag`(예: `PII=Sensitive`)를 컬럼에 부착해 ML 엔지니어에게는 비식별 피처만 노출하고 주민번호·카드번호 컬럼을 원천 차단합니다.
- **실전/시험 함정**: Lake Formation 적용 시 기존 S3 버킷의 광범위한 직접 읽기 권한(`IAMAllowedPrincipals`)을 해제하지 않으면 우회 접근이 가능해집니다.

### 1.15 Data Leakage (데이터 누수) & Point-in-Time Join
- **핵심 정의**: 추론 시점에는 알 수 없는 미래 정보나 검증(Validation/Test) 세트의 통계량이 학습 과정에 유입되어 검증 점수가 비정상적으로 부풀려지는 오류입니다.
- **동작 원리**: Train/Test 분할 전 전체 데이터에 `StandardScaler`/`SMOTE`를 적용하거나, 시계열에 랜덤 K-Fold를 쓰거나, Target과 1:1 종속 컬럼(예: 사후 환불 승인일)을 피처에 넣을 때 발생합니다.
- **실전/시험 함정**: 반드시 분할 후 **Train Fold 내부에서만** 전처리기 `fit`을 수행하는 `sklearn.pipeline.Pipeline`을 쓰고, 시계열은 `TimeSeriesSplit`을 강제하세요.

### 1.16 SMOTE vs Class Weight (`scale_pos_weight`)
- **핵심 정의**: 극심한 클래스 불균형(예: 사기 0.5%)을 해결하기 위한 소수 클래스 합성 오버샘플링(SMOTE)과 손실 함수 가중치 조정 기법입니다.
- **동작 원리**: SMOTE는 소수 클래스 k-이웃 사이를 보간해 합성 샘플을 만들고, `scale_pos_weight`는 소수 클래스 오분류 패널티를 다수/소수 비율만큼 키웁니다.
- **실전/시험 함정**: SMOTE를 교차 검증 분할 **바깥쪽** 전체 데이터에 먼저 돌리면 검증 Fold에 합성 복제 샘플이 스며들어 성능이 거짓 급등합니다.

### 1.17 SageMaker FastFile Mode
- **핵심 정의**: 학습 시작 전 S3 데이터를 디스크로 전부 복사하지 않고 **POSIX 파일시스템처럼 즉시 스트리밍·캐싱**하는 SageMaker 입력 모드입니다.
- **동작 원리**: 기존 `File Mode` 학습 코드 수정 없이 S3 객체를 온디맨드로 읽어 시작 지연을 수 시간에서 수 초로 단축하고 EBS 디스크 용량을 크게 절감합니다.
- **실전/시험 함정**: 수십만 개의 개별 이미지/텍스트 파일을 읽을 때 최고 가성비지만, 다중 노드 GPU가 매 Epoch 동일 파일을 무작위 반복 스캔할 때는 **FSx for Lustre**가 더 빠릅니다.

### 1.18 SageMaker Pipe Mode
- **핵심 정의**: S3 데이터를 로컬 EBS에 전혀 저장하지 않고 **Linux FIFO Named Pipe**로 학습 프로세스 메모리에 직접 순차 스트리밍하는 입력 모드입니다.
- **동작 원리**: 디스크 다운로드 대기 시간과 스토리지 용량 요구를 `0`으로 만들며, `RecordIO-Protobuf` 및 `TFRecord` 기반 Built-in/TensorFlow 학습에서 최고 순차 처리량을 냅니다.
- **실전/시험 함정**: 로컬 파일 랜덤 탐색(`seek`)이나 수백만 개 작은 JPEG 파일 무작위 셔플이 필요한 일반 PyTorch `DataLoader`에는 호환성이 낮습니다(FastFile/FSx 사용).

### 1.19 Amazon FSx for Lustre (S3 Lazy Loading)
- **핵심 정의**: S3 버킷과 연동되어 수십만 IOPS와 초당 수백 GB 처리량을 제공하는 고성능 병렬 POSIX 파일시스템입니다.
- **동작 원리**: S3 데이터를 지연 로드(Lazy Loading)하고 고속 SSD에 캐싱해 멀티노드 분산 GPU 클러스터가 매 Epoch 데이터를 셔플 반복 읽기할 때 GPU I/O 대기(Starvation)를 없앱니다.
- **실전/시험 함정**: 단기 소규모 학습(30분)에는 파일시스템 생성 시간과 비용이 과도하므로 장시간 대규모 멀티노드 GPU 분산 학습에 선택합니다.

---

## 제2장. 모델 개발 · 분산 학습 · 생성형 AI (Domain 2)

### 2.1 XGBoost (SageMaker Built-in)
- **핵심 정의**: 정형 테이블 데이터의 분류·회귀·랭킹 문제에서 가장 강력한 성능을 내는 그래디언트 부스팅 결정 트리 알고리즘입니다.
- **동작 원리**: 결측치를 자체 분기 처리하고 피처 스케일링(정규화)이 필요 없으며, L1/L2 규제와 병렬 트리 분할로 과적합을 억제합니다.
- **실전/시험 함정**: 트리 구조 특성상 **학습 데이터 범위를 벗어난 수치 외삽(Extrapolation)이 불가능**하며, 비정형 이미지·자유 텍스트 문맥 처리에는 부적합합니다.

### 2.2 Linear Learner (SageMaker Built-in)
- **핵심 정의**: 대규모 고차원 희소(Sparse) 정형 데이터에 대해 초고속으로 선형 분류/회귀 모델을 학습하는 분산 알고리즘입니다.
- **동작 원리**: 다수의 병렬 모델(L1/L2 규제, 옵티마이저 조합)을 동시 탐색해 검증 지표가 가장 좋은 모델을 자동 선정합니다.
- **실전/시험 함정**: XGBoost와 달리 **입력 피처 스케일링(정규화)이 필수**이며 복잡한 비선형 상호작용 포착은 약합니다.

### 2.3 DeepAR (SageMaker Built-in)
- **핵심 정의**: 수백~수천 개의 **서로 연관된 다변량 시계열**을 단일 RNN(LSTM) 모델로 공동 학습하는 확률적 시계열 예측 알고리즘입니다.
- **동작 원리**: 유사 상품·매장 간 시계열 패턴을 전이해 이력이 짧은 신규 아이템(Cold-start)도 예측하며, 단일 점 예측이 아닌 **Quantile 확률 구간(P10/P50/P90)**을 출력합니다.
- **실전/시험 함정**: 단 1개의 독립 시계열만 있을 때는 과적합과 비용 비효율이 크므로 수백 개 이상의 연관 시계열 묶음에서 선택합니다.

### 2.4 BlazingText & Object2Vec
- **핵심 정의**: 대규모 문장 분류와 Word2Vec 임베딩에 특화된 **BlazingText**와, 범용 엔티티 쌍 관계를 저차원 벡터로 학습하는 **Object2Vec** 알고리즘입니다.
- **동작 원리**: BlazingText는 GPU/멀티코어 CPU로 수백만 단어 코퍼스를 몇 분 만에 분류/임베딩하고, Object2Vec은 사용자-아이템·문서-문서 쌍의 유사도를 학습합니다.
- **실전/시험 함정**: Bag-of-Words/n-gram 기반이므로 정교한 장거리 문맥 추론이나 요약 생성에는 JumpStart Transformer 또는 Amazon Bedrock LLM이 필요합니다.

### 2.5 Factorization Machines (FM)
- **핵심 정의**: 클릭률(CTR) 예측이나 추천 시스템처럼 **극도로 희소한(Sparse) 고차원 원-핫 피처 간 2차(Pairwise) 상호작용**을 학습하는 지도 알고리즘입니다.
- **동작 원리**: 각 피처를 저차원 잠재 벡터(Latent Factor) 내적으로 근사하여 $O(kn)$ 선형 시간 복잡도로 모든 변수 쌍 교차 항을 학습합니다.
- **실전/시험 함정**: 밀집(Dense)한 일반 정형 테이블 데이터에는 XGBoost보다 느리고 정확도가 떨어집니다.

### 2.6 Random Cut Forest (RCF) & IP Insights
- **핵심 정의**: 라벨 없는 스트리밍 시계열/다차원 데이터에서 이상치를 찾는 **RCF**와, 사용자별 의심 IPv4 로그인을 탐지하는 **IP Insights** 비지도 알고리즘입니다.
- **동작 원리**: RCF는 무작위 공간 분할 트리에서 고립되기 쉬운 포인트에 높은 Anomaly Score를 부여하고, IP Insights는 엔티티-IP 임베딩으로 비정상 접속을 식별합니다.
- **실전/시험 함정**: RCF는 미래 시계열 값을 예측(Forecasting)하는 알고리즘이 아니며, 이상 탐지 점수 산출 전용입니다.

### 2.7 SMDDP (SageMaker Distributed Data Parallel)
- **핵심 정의**: 모델이 단일 GPU 메모리에 들어갈 때 **미니배치 데이터를 다중 GPU/노드로 분할**해 학습 속도를 높이는 데이터 병렬 라이브러리입니다.
- **동작 원리**: AWS EFA(Elastic Fabric Adapter) 고속 네트워크 위에서 최적화된 Ring/Hierarchical AllReduce 통신으로 기울기를 동기화합니다.
- **실전/시험 함정**: 노드를 늘려 Global Batch Size가 커지면 수렴 안정성을 위해 **Learning Rate Warmup 및 스케일링**을 조정해야 하며, 모델 자체가 80GB VRAM을 넘으면 실행 불가합니다.

### 2.8 SMMP (SageMaker Model Parallelism — Tensor / Pipeline / FSDP)
- **핵심 정의**: 단일 GPU 메모리를 초과하는 거대 모델(7B~70B+ LLM)의 **가중치·옵티마이저·활성화 텐서를 여러 GPU에 분산 배치**하는 모델 병렬 라이브러리입니다.
- **동작 원리**: 노드 내 NVLink GPU 간 행렬을 쪼개는 **Tensor Parallelism**, 노드 간 레이어를 나누는 **Pipeline Parallelism**, 그리고 파라미터/옵티마이저를 샤딩하는 **ZeRO/FSDP**를 결합합니다.
- **실전/시험 함정**: 소형 모델(ResNet 등)에 SMMP를 걸면 GPU 간 통신 대기 때문에 단일 GPU나 SMDDP보다 오히려 느려집니다.

### 2.9 Mixed Precision (`BF16`/`FP16`) · Gradient Accumulation · Activation Checkpointing
- **핵심 정의**: 딥러닝 GPU 메모리 부족(OOM)을 해결하고 연산 속도를 높이는 3대 학습 최적화 기법입니다.
- **동작 원리**: `BF16`은 FP32와 같은 지수부(8비트)로 NaN 발산 없이 메모리를 반감하고, Gradient Accumulation은 작은 배치 기울기를 누적해 큰 배치 효과를 내며, Activation Checkpointing은 중간 활성화를 버리고 역전파 시 재계산해 VRAM을 최대 70% 절약합니다.
- **실전/시험 함정**: `FP16`은 동적 범위가 좁아 Loss Scaling 없이 언더플로우 위험이 있으므로 A100/H100 GPU에서는 **`BF16`**이 우선 권장됩니다.

### 2.10 Managed Spot Training + Checkpointing
- **핵심 정의**: AWS 유휴 EC2 GPU/CPU 용량을 활용해 학습 컴퓨팅 비용을 **최대 70~90% 절감**하는 SageMaker 기능입니다.
- **동작 원리**: `use_spot_instances=True`, `max_wait >= max_run`, `checkpoint_s3_uri`를 지정하면 Spot 회수 시에도 `/opt/ml/checkpoints`에서 마지막 상태를 이어 학습(Resume)합니다.
- **실전/시험 함정**: 학습 스크립트 안에 `/opt/ml/checkpoints` 저장 및 재시작 시 로드(`load_state_dict`) 코드를 작성하지 않으면 회수될 때마다 Epoch 0부터 처음 다시 시작합니다.

### 2.11 SageMaker Debugger & Profiler
- **핵심 정의**: 학습 중 텐서/기울기 이상을 감시하는 **Debugger**와 CPU-GPU-I/O 하드웨어 병목을 시각화하는 **Profiler**입니다.
- **동작 원리**: `Overfit`, `VanishingGradient`, `LossNotDecreasing` 규칙 위반 시 학습 잡을 조기 중단(Early Stop)해 비용을 아끼고, Profiler로 DataLoader I/O 병목(`GPU Util < 30%`)을 진단합니다.
- **실전/시험 함정**: 텐서 저장 간격(`save_interval`)을 매 스텝(`1`)으로 두면 S3 스토리지와 학습 시간이 급증하므로 적절한 간격을 설정해야 합니다.

### 2.12 Bayesian HPO vs Hyperband
- **핵심 정의**: 제한된 컴퓨팅 예산으로 최적 하이퍼파라미터를 찾는 대표 지능형 탐색 전략 2가지입니다.
- **동작 원리**: **Bayesian HPO**는 이전 탐색 결과를 확률 모델로 학습해 다음 유망 지점을 고르고, **Hyperband**는 다수 후보를 짧게 학습시킨 뒤 성적이 나쁜 후보를 조기 중단(Successive Halving)해 예산을 승자에게 몰아줍니다.
- **실전/시험 함정**: Bayesian HPO에서 `max_parallel_jobs`를 너무 크게 잡으면 이전 결과를 참고할 수 없어 랜덤 탐색과 같아집니다. 다중 Epoch 딥러닝 비용 절감에는 **Hyperband**가 유리합니다.

### 2.13 Amazon SageMaker Autopilot
- **핵심 정의**: 정형 데이터 전처리·피처 공학·알고리즘 선택·튜닝을 자동화하고 **전체 파이프라인 Python 노트북 코드까지 투명하게 생성**하는 AutoML 서비스입니다.
- **동작 원리**: 소·중규모 빠른 정확도에는 AutoGluon 기반 **Ensembling 모드**, 대규모 데이터에는 **HPO 모드**를 자동/수동 선택합니다.
- **실전/시험 함정**: 완전 블랙박스로 착각하기 쉬우나 생성된 Candidate Definition 노트북으로 누수 점검과 커스터마이징이 가능합니다.

### 2.14 PR-AUC · F-beta · LogLoss · Huber Loss
- **핵심 정의**: 단순 Accuracy가 실패하는 불균형·비용 비대칭·이상치 회귀 환경에 사용하는 정밀 평가 및 손실 지표입니다.
- **동작 원리**: 희귀 양성(1% 이하)에는 **`PR-AUC`**, 미탐(FN) 최소화가 중요하면 **`F2-Score`**, 오탐(FP) 최소화가 중요하면 **`F0.5-Score`**, 이상치 강건 회귀에는 **`MAE`/`Huber Loss`**, 확률 보정에는 **`LogLoss`**를 씁니다.
- **실전/시험 함정**: 불균형 데이터에서 `ROC-AUC`는 막대한 TN(True Negative) 때문에 0.98처럼 과대평가될 수 있으므로 반드시 `PR-AUC`를 함께 확인하세요.

### 2.15 Bias-Variance Trade-off (과소적합 vs 과적합)
- **핵심 정의**: 모델 단순함으로 인한 체계적 오차(**Bias**)와 데이터 노이즈 과잉 암기로 인한 변동 오차(**Variance**) 간의 균형 원리입니다.
- **동작 원리**: High Variance(과적합)는 **데이터 추가·L1/L2 정규화·Dropout·Early Stopping**으로 풀고, High Bias(과소적합)는 **더 복잡한 모델·유의미 피처 추가·정규화 완화**로 풉니다.
- **실전/시험 함정**: High Bias(Train/Val 오차 모두 높음) 상태에서는 학습 데이터를 아무리 더 모아도 검증 오차가 내려가지 않습니다.

### 2.16 Amazon Bedrock Knowledge Bases (RAG)
- **핵심 정의**: 사내 S3 문서·DB를 청킹·임베딩·벡터 DB(OpenSearch Serverless 등)에 동기화해 환각 없이 근거 출처(Citation)와 함께 답변하는 **완전 관리형 RAG** 서비스입니다.
- **동작 원리**: Fixed/Semantic/Hierarchical 청킹, **Hybrid Search(Vector + BM25)**, **Reranking**, Metadata Filtering을 거쳐 LLM 컨텍스트에 최신 사실을 주입합니다.
- **실전/시험 함정**: 매주 바뀌는 가격·규정 같은 최신 팩트 주입은 절대 Fine-Tuning으로 하지 말고 RAG를 선택해야 합니다.

### 2.17 PEFT — LoRA & QLoRA (SageMaker JumpStart)
- **핵심 정의**: 거대 LLM의 전체 가중치를 동결하고 소수 저랭크 어댑터 행렬($<1\%$ 파라미터)만 학습하는 고효율 파인튜닝 기법입니다.
- **동작 원리**: **QLoRA**는 베이스 모델 가중치를 4-bit NormalFloat로 양자화해 메모리 요구량을 1/4로 줄여 소수 GPU에서도 70B LLM 도메인 특화 학습을 가능케 합니다.
- **실전/시험 함정**: 특정 JSON 출력 형식이나 톤앤매너, 도메인 분류 스타일 내재화에 탁월하지만 최신 실시간 지식 주입에는 RAG와 결합해야 합니다.

### 2.18 Continued Pre-training (CPT)
- **핵심 정의**: 라벨 없는 방대한 전문 도메인 말뭉치(법률·의학·반도체)를 비지도 자기회귀 학습으로 LLM 가중치에 추가 사전 학습시키는 기법입니다.
- **동작 원리**: 모델이 전문 어휘와 도메인 추론 구조를 내재화하도록 만든 뒤, 후속 SFT/RLHF로 지시 따르기(Instruction Following)를 보강합니다.
- **실전/시험 함정**: 3가지 커스터마이징(RAG / Fine-Tuning / CPT) 중 비용과 데이터 요구량이 가장 크며, 단순 질의응답 개선이라면 RAG와 SFT를 먼저 시도해야 합니다.

### 2.19 Amazon Bedrock Guardrails (Contextual Grounding Check)
- **핵심 정의**: 모든 Bedrock 및 커스텀 파운데이션 모델 입출력에 독립적으로 안전·프라이버시·환각 차단 정책을 강제하는 안전 계층입니다.
- **동작 원리**: Denied Topics, 유해 콘텐츠 필터, **PII 마스킹/차단**, 프롬프트 인젝션 방어, 그리고 RAG 근거 문서 대비 응답의 사실 일치도를 검증하는 **Contextual Grounding Check**를 제공합니다.
- **실전/시험 함정**: 시스템 프롬프트 지시문만으로 탈옥이나 PII 유출을 막으려 하면 우회되므로 독립된 Guardrails API 계층을 결합해야 합니다.

### 2.20 Amazon Bedrock Model Evaluation & Intelligent Prompt Routing
- **핵심 정의**: 정량 지표(ROUGE/BERTScore)와 **LLM-as-a-Judge**(Faithfulness/Correctness 루브릭) 및 인간 평가를 통합한 모델 검증 기능과, 질의 난이도별 동적 모델 라우팅입니다.
- **동작 원리**: Prompt Routing은 단순 질의를 경량 모델(Haiku/Nova Micro)로 보내 토큰 비용을 최대 30% 아끼고, Evaluation은 모델/프롬프트 교체 전 품질 회귀를 정량 검증합니다.
- **실전/시험 함정**: LLM-as-a-Judge는 응답 길이가 긴 답변을 선호하는 편향이 있을 수 있으므로 루브릭 기준 설정 및 휴먼 샘플 교차 검증이 필요합니다.

---

## 제3장. 배포 · MLOps 오케스트레이션 · 스케일링 (Domain 3)

### 3.1 SageMaker Real-Time Inference
- **핵심 정의**: 24/7 상시 가동되는 HTTPS 엔드포인트로 **밀리초 단위 실시간 응답**(최대 페이로드 **25MB**, 타임아웃 **60초**)을 제공하는 표준 추론 옵션입니다.
- **동작 원리**: Multi-AZ 오토스케일링, CPU/GPU/Inferentia 지원, Data Capture 및 Shadow/Canary 무중단 배포를 모두 지원합니다.
- **실전/시험 함정**: 간헐적 스파이크·긴 유휴 트래픽에 상시 GPU를 띄우면 비용이 폭증하므로 Serverless나 Asynchronous Scale-to-Zero를 검토하세요.

### 3.2 Multi-Model Endpoint (MME) vs Inference Components (IC)
- **핵심 정의**: 단일/공유 인스턴스 클러스터 위에 다수의 모델을 효율적으로 집적(Bin-packing)하여 추론 비용을 절감하는 2가지 호스팅 패턴입니다.
- **동작 원리**: **MME**는 동일 프레임워크 수백 개 경량 모델을 S3에서 동적 로드/언로드하고, **Inference Components**는 이종 모델이나 다수 LoRA 어댑터별로 전용 vCPU/GPU/스케일링(0 축소 가능)을 할당합니다.
- **실전/시험 함정**: 프레임워크가 서로 다른 모델(PyTorch + XGBoost)은 단일 MME에 넣을 수 없으며 Multi-Container 또는 Inference Components를 써야 합니다.

### 3.3 SageMaker Serverless Inference
- **핵심 정의**: 유휴 시간 컴퓨팅 과금이 **0원**인 완전 종량제 CPU 추론 옵션입니다(최대 **6GB RAM**, **4MB 페이로드**, **60초 타임아웃**).
- **동작 원리**: 요청 시점에 컨테이너를 자동 확장·축소하며, Cold Start 완화가 필요하면 소량의 `Provisioned Concurrency`를 설정할 수 있습니다.
- **실전/시험 함정**: **GPU 인스턴스를 지원하지 않으며**, 6GB RAM이나 60초를 넘는 대용량 딥러닝 모델에는 사용할 수 없습니다.

### 3.4 SageMaker Asynchronous Inference
- **핵심 정의**: 내부 큐와 S3 입출력을 통해 **최대 1GB 페이로드** 및 **최대 1시간(60분) 추론 시간**을 지원하는 GPU/CPU 비동기 엔드포인트입니다.
- **동작 원리**: 요청 시 즉시 추론 ID와 S3 출력 경로를 반환하고 SNS로 완료를 통지하며, `MinCapacity=0` 오토스케일링으로 **유휴 시 인스턴스를 0대로 줄일 수 있습니다.**
- **실전/시험 함정**: Scale-to-Zero 상태에서 첫 요청이 들어오면 인스턴스 콜드 기동(3~5분)이 발생하므로 즉각적인 1초 응답이 필요한 UI에는 부적합합니다.

### 3.5 SageMaker Batch Transform
- **핵심 정의**: 상시 엔드포인트 없이 S3의 거대한 오프라인 데이터셋을 다중 인스턴스로 병렬 채점한 뒤 **즉시 모든 리소스를 자동 종료**하는 일괄 추론 서비스입니다.
- **동작 원리**: Mini-Batch(`MaxPayloadInMB`, `MaxConcurrentTransforms`)로 분할 처리하고 `join_source="Input"`으로 원본 ID와 예측값을 결합해 S3에 저장합니다.
- **실전/시험 함정**: 실시간 단건 API 엔드포인트를 생성하지 않으므로 온라인 서비스 호출용으로 선택하면 오답입니다.

### 3.6 DJL / LMI (`vLLM` · `TensorRT-LLM`) & PagedAttention
- **핵심 정의**: LLM 프로덕션 서빙 처리량을 극대화하는 AWS Large Model Inference(LMI) 최적화 컨테이너 스택입니다.
- **동작 원리**: **Continuous(In-flight) Batching**으로 생성이 끝난 토큰 슬롯에 새 요청을 즉시 끼워 넣고, **PagedAttention**으로 KV-Cache VRAM 단편화를 막아 처리량을 수배 끌어올립니다.
- **실전/시험 함정**: 일반 Flask/Gunicorn 동기 서버는 앞선 긴 LLM 응답 동안 후속 요청이 전부 블로킹되어 GPU 활용률이 급락합니다.

### 3.7 Shadow Deployment vs Canary / Linear Blue-Green
- **핵심 정의**: 신규 모델 배포 리스크를 통제하는 무중단 트래픽 검증 및 전환 전략입니다.
- **동작 원리**: **Shadow**는 실트래픽을 복제 미러링하되 v2 응답은 폐기하고 로그/지연만 검증(고객 영향 0%)하며, **Canary**는 5~10% 소수 실트래픽을 v2로 보내고 알람 정상 시 100% 전환(이상 시 자동 롤백)합니다.
- **실전/시험 함정**: Shadow 모델이 외부 DB 쓰기 같은 비멱등 부작용을 일으키면 프로덕션 데이터가 오염되므로 반드시 읽기 전용이어야 합니다.

### 3.8 SageMaker Inference Recommender
- **핵심 정의**: 모델 아티팩트와 목표 지연 시간/트래픽 패턴을 기반으로 실제 부하 테스트를 자동 실행해 **최적 추론 인스턴스와 워커 설정**을 추천하는 도구입니다.
- **동작 원리**: 다양한 CPU/GPU/Inferentia 인스턴스에서 P95/P99 Latency, Throughput, 시간당 비용을 실측 비교합니다.
- **실전/시험 함정**: 모델의 정확도(F1/AUC)를 높여주는 튜닝 도구가 아니라 서빙 하드웨어·동시성 가성비 최적점을 찾는 벤치마킹 도구입니다.

### 3.9 SageMaker Neo & AWS IoT Greengrass
- **핵심 정의**: 학습 모델을 엣지 디바이스 하드웨어에 맞게 컴파일 최적화하는 **Neo**와, 오프라인 현장 디바이스에 배포·관리하는 **IoT Greengrass** 조합입니다.
- **동작 원리**: 프레임워크 런타임 오버헤드를 제거한 네이티브 머신코드로 컴파일해 추론 속도를 2배 이상 높이고 인터넷 단절 환경에서도 로컬 추론을 실행합니다.
- **실전/시험 함정**: Neo가 지원하지 않는 커스텀 C++ 비표준 연산자가 많다면 ONNX 표준 변환 또는 일반 엣지 Docker 컨테이너 배포가 필요합니다.

### 3.10 Amazon SageMaker Pipelines (Caching & ConditionStep)
- **핵심 정의**: 전처리·학습·평가·편향검사·조건부 모델 등록을 Python SDK DAG로 정의·자동화하는 ML 전용 CI/CD 오케스트레이터입니다.
- **동작 원리**: `CacheConfig`로 입력/코드가 동일한 이전 스텝을 재실행하지 않아 비용을 아끼고, `ConditionStep`이 평가 지표 임계치를 통과한 모델만 Registry에 등록합니다.
- **실전/시험 함정**: Glue/Redshift/인간 이메일 승인 대기 등 SageMaker 외부 이기종 AWS 서비스가 복잡하게 얽힌 워크플로우는 **Step Functions**가 더 적합합니다.

### 3.11 SageMaker Model Registry & Cross-Account CI/CD
- **핵심 정의**: 학습된 불변 모델 아티팩트 버전(`Model Package Group`), 평가 지표, Model Card, 승인 상태(`PendingManualApproval` → `Approved`)를 중앙 관리하는 저장소입니다.
- **동작 원리**: 모델 상태가 `Approved`로 변경되면 EventBridge가 CodePipeline을 트리거해 스테이징/운영 계정으로 자동 배포합니다.
- **실전/시험 함정**: 교차 계정 배포 시 운영 계정 Deployment Role에 Dev 계정의 **S3 버킷, ECR 이미지, KMS CMK** 권한을 모두 허용해야 `AccessDenied`를 피합니다.

### 3.12 Managed MLflow on SageMaker / SageMaker Experiments
- **핵심 정의**: 모델링 과정의 수많은 하이퍼파라미터, 학습 곡선, Git 커밋, 아티팩트를 중앙 기록·비교하는 실험 추적 서비스입니다.
- **동작 원리**: Managed MLflow는 오픈소스 MLflow SDK와 100% 호환되면서 AWS IAM(SigV4) 인증 및 VPC 통합 Tracking Server를 관리형으로 제공합니다.
- **실전/시험 함정**: 실험 추적(Experiments/MLflow)은 탐색적 비교용이고, 프로덕션 배포 승인 파이프라인의 진실 원천은 Model Registry입니다.

### 3.13 BYOC (Bring Your Own Container) — `/ping` & `/invocations`
- **핵심 정의**: 특수 서빙 엔진이나 독점 라이브러리를 사용하기 위해 직접 Docker 이미지를 ECR에 빌드해 SageMaker에서 실행하는 패턴입니다.
- **동작 원리**: 추론 컨테이너는 포트 **`8080`**에서 헬스체크 **`GET /ping`**(200 OK)과 추론 **`POST /invocations`**를 구현해야 하며, 학습 컨테이너는 `/opt/ml/model/`에 결과를 저장합니다.
- **실전/시험 함정**: 가능하면 제로부터 Dockerfile을 만들기보다 **AWS Deep Learning Containers(DLC)를 확장(Extending)**해야 CUDA/보안 패치 부담이 줄어듭니다.

### 3.14 Application Auto Scaling (`InvocationsPerInstance`)
- **핵심 정의**: SageMaker 엔드포인트 트래픽 변화에 맞춰 인스턴스 수를 탄력적으로 증감시키는 자동 확장 정책입니다.
- **동작 원리**: GPU 모델에서도 정확한 **`SageMakerVariantInvocationsPerInstance`** Target Tracking 지표를 사용하며, 새 인스턴스 기동 시간(3~6분)을 감안해 목표치를 안전 용량의 60~70%로 설정합니다.
- **실전/시험 함정**: 예측 가능한 대규모 오픈 트래픽에는 반응형 Target Tracking만으로 부족하므로 **Scheduled Scaling**을 선행 결합해야 합니다.

### 3.15 SageMaker Savings Plans & AWS Graviton (`c7g`/`m7g`)
- **핵심 정의**: 상시 가동 추론 및 정기 재학습 베이스라인의 TCO를 대폭 절감하는 FinOps 약정 및 실리콘 최적화 전략입니다.
- **동작 원리**: 1년/3년 시간당 컴퓨팅 약정으로 최대 64% 할인받는 Savings Plans와 ARM64 기반 Graviton CPU 인스턴스를 결합합니다.
- **실전/시험 함정**: 간헐적 스파이크나 일회성 R&D GPU 클러스터까지 3년 약정에 포함하면 미사용 약정 비용 손실이 발생합니다.

### 3.16 AWS Lambda 컨테이너 이미지 추론 (10GB + EFS)
- **핵심 정의**: 15분 이내 실행, 10GB 이하 Docker 이미지(또는 EFS 마운트)로 동작하는 경량 CPU 모델을 이벤트 기반으로 서버리스 추론하는 패턴입니다.
- **동작 원리**: API Gateway/EventBridge/Kinesis와 초밀착 통합되며 밀리초 단위 실행 시간만 과금됩니다.
- **실전/시험 함정**: GPU 가속이 필요하거나 10GB를 초과하는 딥러닝/LLM 및 내장 Model Monitor 통합이 필요하면 SageMaker 엔드포인트가 정답입니다.

---

## 제4장. 모니터링 · 유지보수 · 보안 · 거버넌스 (Domain 4)

### 4.1 SageMaker Model Monitor — Data Quality (Covariate Drift)
- **핵심 정의**: 엔드포인트 `DataCaptureConfig`로 수집한 실시간 입력 데이터와 학습 베이스라인 통계를 비교해 **피처 분포 이동, 결측치 증가, 스키마 위반**을 감시하는 기능입니다.
- **동작 원리**: 실제 정답(Ground Truth) 라벨 없이도 입력 $P(X)$의 이상 징후를 매시간 스케줄 Processing Job으로 즉시 포착해 CloudWatch 경보를 울립니다.
- **실전/시험 함정**: 입력 분포 $X$는 동일한데 세상 규칙이 바뀌어 정확도만 떨어지는 **Concept Drift**는 Data Quality만으로 탐지할 수 없습니다.

### 4.2 SageMaker Model Monitor — Model Quality (Concept Drift)
- **핵심 정의**: 실시간 추론 기록과 사후 수집된 **실제 정답(Ground Truth) 라벨을 `inferenceId`로 병합**해 운영 중 F1·Precision·RMSE 저하를 직접 측정하는 기능입니다.
- **동작 원리**: 추론 ID 매칭을 통해 라벨 도착 지연(Label Delay, 예: 30일)을 감안한 슬라이딩 윈도우 성능 평가를 수행합니다.
- **실전/시험 함정**: 사후 Ground Truth 라벨을 S3에 적재하지 않거나 추론 호출 시 `InferenceId`를 누락하면 Model Quality Monitor가 동작하지 않습니다.

### 4.3 SageMaker Clarify — Bias Drift & Feature Attribution (SHAP) Drift
- **핵심 정의**: 프로덕션 운영 중 보호 속성별 예측 편향(DI, DPPL) 변화와 **Kernel SHAP 기반 피처 기여도 순위 변동**을 상시 감시하는 기능입니다.
- **동작 원리**: 학습 시점 베이스라인 SHAP 순위와 운영 중 추론 샘플의 SHAP 순위 간 거리(NDCG/Kendall Tau)를 계산해 모델 판단 근거 왜곡을 조기 경보합니다.
- **실전/시험 함정**: SHAP 연산 비용이 높으므로 100% 실시간 요청마다 돌리지 않고 스케줄 샘플링 분석으로 비용을 통제해야 합니다.

### 4.4 CloudWatch `ModelLatency` vs `OverheadLatency`
- **핵심 정의**: 추론 API 지연 발생 시 **모델 연산 병목**인지 **네트워크/프록시/직렬화 병목**인지 분리 진단하는 핵심 지표 쌍입니다.
- **동작 원리**: `ModelLatency`는 컨테이너 내부 추론 시간, `OverheadLatency`는 SageMaker 프록시-컨테이너 왕복 오버헤드(`Total - Model`)를 나타냅니다.
- **실전/시험 함정**: `ModelLatency`만 치솟았다면 GPU/인스턴스 성능 또는 LMI 배칭 문제이고, `OverheadLatency`만 높다면 대형 페이로드나 VPC/네트워크 오버헤드를 점검해야 합니다.

### 4.5 EventBridge + CloudWatch Alarm 자동 재학습 (Continuous Training)
- **핵심 정의**: 드리프트 임계치 초과 알람을 트리거로 삼아 **수동 개입 없이 재학습 파이프라인을 기동**하는 폐쇄 루프(Closed-Loop) MLOps 패턴입니다.
- **동작 원리**: Model Monitor 위반 → CloudWatch Alarm → EventBridge Rule → SageMaker Pipeline 재실행 → `ConditionStep` 품질 게이트 통과 시 재배포.
- **실전/시험 함정**: 오염된 데이터로 재학습해 성능이 더 나쁜 모델이 자동 배포되는 사고를 막기 위해 반드시 Validation 게이트와 Canary 롤백을 동반해야 합니다.

### 4.6 Amazon Augmented AI (A2I)
- **핵심 정의**: 프로덕션 실시간 추론 결과 중 **예측 신뢰도(Confidence Score)가 낮은 경계선 사례만 조건부로 사람 검토자에게 전달**하는 Human-in-the-Loop 서비스입니다.
- **동작 원리**: Flow Definition의 임계치(예: `< 0.85`) 발동 시 Private/Vendor 검토자 UI에 과제를 생성하고 확정된 정답을 S3에 축적해 재학습 데이터로 환류합니다.
- **실전/시험 함정**: 사전 학습 데이터셋 라벨링(Ground Truth)과 달리 실시간 운영 추론 경로에 인적 안전장치를 결합할 때 선택합니다.

### 4.7 SageMaker ML Lineage Tracking & Model Cards
- **핵심 정의**: 프로덕션 모델이 어떤 S3 데이터·코드·하이퍼파라미터에서 나왔는지 그래프로 추적하는 **Lineage**와, 모델 용도·한계·공정성 지표를 문서화하는 **Model Cards**입니다.
- **동작 원리**: Pipelines/Experiments/Model Registry와 자동 연동되어 규제 감사 시 엔드포인트 역추적 및 표준 모델 리스크 보고서(MRM)를 생성합니다.
- **실전/시험 함정**: 로컬 노트북에서 수동 S3 업로드로 덮어쓴 모델은 계보 연결이 끊기므로 반드시 Pipelines와 Registry를 통해 배포해야 합니다.

### 4.8 Air-Gapped VPC (`enable_network_isolation=True` + PrivateLink)
- **핵심 정의**: 학습/추론 컨테이너의 인터넷 아웃바운드를 전면 차단하고 **PrivateLink(VPC Endpoint)**로만 AWS 서비스와 통신하게 하는 제로 트러스트 네트워크 격리 구성입니다.
- **동작 원리**: `enable_network_isolation=True`, 인터넷 게이트웨이 없는 Private Subnet, S3 Gateway Endpoint, ECR/SageMaker/KMS Interface Endpoint를 결합합니다.
- **실전/시험 함정**: 네트워크 격리 시 컨테이너 내부 `pip install`이나 외부 모델 다운로드가 차단되므로 모든 의존성을 사내 ECR/CodeArtifact/S3에 사전 패키징해야 합니다.

### 4.9 전 구간 KMS CMK 암호화 (`volume_kms_key` · `output_kms_key` · `encrypt_inter_container_traffic`)
- **핵심 정의**: S3 저장소뿐만 아니라 학습/추론 인스턴스 **로컬 EBS 볼륨**과 **분산 학습 노드 간 네트워크 통신**까지 고객 관리형 키(CMK)로 암호화하는 규격입니다.
- **동작 원리**: Estimator/EndpointConfig에 3가지 옵션을 모두 활성화하고 IAM Execution Role에 해당 KMS CMK 사용 권한을 부여합니다.
- **실전/시험 함정**: S3 버킷 기본 암호화만 켜고 `volume_kms_key`를 빠뜨리면 FastFile/File Mode 로컬 디스크 임시 데이터가 CMK로 암호화되지 않아 감사에 실패합니다.

### 4.10 IAM 최소 권한 + AWS Organizations SCP 가드레일
- **핵심 정의**: 프로젝트 Prefix 단위 IAM Execution Role 최소 권한과, 조직 전체에서 보안 미준수 SageMaker 리소스 생성을 사전 차단하는 **SCP(Service Control Policy)** 조합입니다.
- **동작 원리**: `sagemaker:VolumeKmsKey` 미지정 또는 `DirectInternetAccess == Enabled`인 Studio/노트북/학습 잡 생성 API를 SCP로 조직 차원에서 `Deny`합니다.
- **실전/시험 함정**: `AmazonSageMakerFullAccess` 관리형 정책을 모든 개발자에게 공유하면 타 팀 S3 학습 데이터와 모델 아티팩트가 모두 노출됩니다.

### 4.11 Amazon Macie + Bedrock Guardrails PII 보호
- **핵심 정의**: S3 데이터 레이크 내 의도치 않게 유입된 PII를 자동 탐지하는 **Macie**와, 생성형 AI 입출력에서 PII를 실시간 마스킹하는 **Guardrails** 조합입니다.
- **동작 원리**: Macie가 주민번호·카드번호·키 유출을 탐지해 학습 투입 전 Glue 마스킹을 유도하고, Guardrails가 추론 응답 유출을 2차 차단합니다.
- **실전/시험 함정**: LLM 가중치에 PII가 한 번 학습되면 사후 삭제가 거의 불가능하므로 반드시 학습 파이프라인 진입 전 사전 스캔·마스킹을 강제해야 합니다.

### 4.12 Amazon GuardDuty (S3 Protection & Runtime Monitoring)
- **핵심 정의**: S3 ML 버킷의 비정상 데이터 유출 접근(`S3 Protection`)과 컨테이너 내부 악성 프로세스·채굴 실행(`Runtime Monitoring`)을 탐지하는 지능형 위협 탐지 서비스입니다.
- **동작 원리**: CloudTrail 데이터 이벤트와 컨테이너 런타임 텔레메트리를 상시 분석해 침해 지표 발생 시 EventBridge로 자동 격리 워크플로우를 실행합니다.
- **실전/시험 함정**: 예방적 통제(IAM/VPC)만 두고 런타임 위협 탐지를 끄면 자격 증명 탈취 후 내부 데이터 반출을 수개월간 인지하지 못합니다.

### 4.13 `.safetensors` vs Pickle(`.pkl`) 공급망 보안 & ECR Enhanced Scanning
- **핵심 정의**: 임의 코드 실행(RCE)이 가능한 Python Pickle 모델 역직렬화를 금지하고 순수 텐서 포맷 **`.safetensors`**만 허용하며 **Amazon Inspector(ECR Scanning)**로 컨테이너 CVE를 감시하는 공급망 보안 표준입니다.
- **동작 원리**: `.pkl`의 `__reduce__` 악성 페이로드 실행 경로를 구조적으로 원천 배제하고, 사내 검증을 통과한 패키지/모델만 Private S3/CodeArtifact에 미러링합니다.
- **실전/시험 함정**: 인터넷에서 받은 `.pt`/`.bin`/`.pkl` 가중치를 검증 없이 VPC 내부에서 `torch.load()`로 여는 순간 내부망 침해 사고로 직결됩니다.

### 4.14 AWS CloudTrail S3 Data Events & Responsible AI
- **핵심 정의**: 제어 평면 API뿐 아니라 개별 S3 학습 데이터/모델 객체의 `GetObject`/`PutObject` 이력까지 기록하는 **Data Events**와, 공정성(`0.8 <= DI <= 1.25`)·설명성·견고성을 통합 관리하는 **Responsible AI** 프레임워크입니다.
- **동작 원리**: 민감 ML 버킷 ARN에만 선택적으로 CloudTrail Data Events를 걸어 비용을 통제하면서 감사 증적을 남기고, Model Card + Clarify로 책임 있는 AI 임계치를 지속 검증합니다.
- **실전/시험 함정**: 기본 CloudTrail Management Events만 켜두면 누가 언제 민감한 학습 CSV와 모델 가중치를 내려받았는지 전혀 기록되지 않습니다.
