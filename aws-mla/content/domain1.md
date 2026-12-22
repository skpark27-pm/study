# Domain 1: Data Preparation for Machine Learning (28%)

> **핵심 목표**: AWS MLA-C01 시험에서 가장 높은 비중(**28%**)을 차지하는 데이터 수집·저장·정제·특성 공학·라벨링·데이터 품질 및 대용량 학습 입력 최적화 영역을 완벽히 마스터합니다. S3/Parquet/Iceberg 레이크하우스, AWS Glue vs EMR vs Kinesis, **SageMaker Feature Store(Online/Offline Skew 차단)**, **Data Wrangler**, **Ground Truth**, **Clarify 사전 편향 감사**, 그리고 **FastFile · Pipe Mode · FSx for Lustre**까지 실전 Python(boto3/SageMaker SDK) 및 SQL/CLI 코드와 함께 깊이 있게 다룹니다.

---

## 1. ML 데이터 수집 · 레이크하우스 포맷 & 스트리밍 파이프라인

머신러닝 엔지니어링에서 모델 성능의 80%는 데이터 파이프라인의 신뢰성과 확장성에서 결정됩니다. AWS MLA-C01에서는 워크로드 지연 시간(배치 vs 실시간), 데이터 볼륨, 운영 오버헤드에 따라 최적의 수집·변환 서비스를 선택하는 문제가 최빈출됩니다.

### 1.1 저장 포맷 비교: CSV/JSON vs Apache Parquet vs Apache Iceberg vs RecordIO

| 포맷 | 구조 | 압축률 & 스캔 속도 | 스키마 진화 & ACID | AWS ML 최적 활용처 |
| :--- | :--- | :--- | :--- | :--- |
| **CSV / JSON** | 행 기반 텍스트 (Row-oriented) | 낮음 (전체 컬럼 스캔 필수) | 없음 (컬럼 순서·타입 취약) | 소규모 프로토타입, 초기 원시 인입(Landing Zone) |
| **Apache Parquet** | **컬럼 기반 이진 (Columnar)** | **매우 높음** (컬럼 프루닝·딕셔너리 압축) | 제한적 (파일 단위 스키마 병합) | **표준 ML 피처 레이크**, Feature Store Offline Store, Athena/Glue |
| **Apache Iceberg** | 오픈 테이블 포맷 (Parquet + 스냅샷 메타) | 매우 높음 (파티션/Min-Max 프루닝) | **완전 ACID · Time Travel · Schema Evolution** | **재현 가능한 학습 데이터셋 버전 관리**, 동시 Upsert/Delete |
| **RecordIO-Protobuf / TFRecord** | 순차 이진 레코드 스트림 | 높음 (파싱 오버헤드 0) | 고정 스키마 | **SageMaker Pipe Mode** 고속 순차 학습 스트리밍 |

> **🎯 실전/시험 함정**: "모델 재학습 후 지난주 화요일 시점의 정확히 동일한 학습 데이터 스냅샷으로 회귀 검증을 재현해야 한다"는 시나리오에서는 S3 위 **Apache Iceberg Time Travel (`FOR SYSTEM_TIME AS OF ...`)** 또는 **S3 Versioning + SageMaker Lineage**가 정답이며, 단순 S3 Parquet 덮어쓰기는 재현성을 파괴합니다.

### 1.2 배치 & 스트리밍 ETL 서비스 선택 매트릭스

```
[실시간 이벤트: 초당 10만 건 클릭/IoT]
   ├── 서브초 실시간 피처 계산 + Online Store 적재
   │      → Kinesis Data Streams → Managed Service for Apache Flink (or Lambda) → Feature Store PutRecord
   └── 서버리스 S3 Parquet 버퍼 적재 (60초~900초 지연 허용)
          → Amazon Data Firehose (동적 파티셔닝 + Parquet 자동 변환) → S3 Lake

[배치 원시 데이터 정제: GB ~ 수백 TB]
   ├── 코딩 없는 250+ 정형/비정형 변환 · 데이터 프로파일링
   │      → AWS Glue DataBrew (비주얼 레시피 자동화)
   ├── 서버리스 PySpark ETL · 최소 운영 오버헤드 · Job Bookmark 증분 처리
   │      → AWS Glue ETL (PySpark DynamicFrame + DQDL 품질 게이트)
   └── 수십~수백 TB 초고성능 커스텀 Spark/YARN 튜닝 · Spot 노드 혼합
          → Amazon EMR (on EC2 / EKS) 또는 EMR Serverless
```

#### [실전 Lab] AWS Glue PySpark + Job Bookmark + Parquet 파티셔닝 변환

```python
import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job

args = getResolvedOptions(sys.argv, ["JOB_NAME", "SRC_DB", "SRC_TABLE", "DEST_S3"])
sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args["JOB_NAME"], args)

# Job Bookmark 활성화: 이미 처리한 S3 파일은 건너뛰어 중복 연산 및 비용 절감
dyf = glueContext.create_dynamic_frame.from_catalog(
    database=args["SRC_DB"],
    table_name=args["SRC_TABLE"],
    transformation_ctx="src_bookmark_ctx",
)

# 결측치 필터링 및 Parquet(Snappy) + 날짜 파티션 출력
cleaned_df = dyf.toDF().dropna(subset=["user_id", "transaction_amount", "event_time"])
cleaned_df.write.mode("append").partitionBy("year", "month").parquet(args["DEST_S3"])

job.commit()
```

### 1.3 Kinesis Data Streams vs Amazon Data Firehose vs Amazon MSK

* **Amazon Kinesis Data Streams (KDS)**: 샤드당 쓰기 1MB/s(1,000 req/s), 읽기 2MB/s. On-Demand 모드로 자동 샤드 확장. **여러 소비자(Flink + Lambda + Firehose)가 동시에 읽거나 과거 1~365일 리플레이**가 필요할 때 선택합니다.
* **Amazon Data Firehose**: 완전 서버리스 전송 파이프라인(최소 버퍼 60초 또는 1~128MB). 내장 Lambda 변환과 **JSON → Apache Parquet/ORC 자동 포맷 변환**, **Dynamic Partitioning**을 통해 코딩 없이 S3 ML 레이크에 적재합니다. 단, 소비자가 직접 Pull/Replay할 수 없습니다.
* **Amazon MSK (Managed Streaming for Apache Kafka)**: 기존 온프레미스 Kafka 워크로드 마이그레이션이나 커스텀 Kafka Streams/Connect 생태계 유지가 필수일 때 선택합니다. 운영 오버헤드는 KDS보다 높습니다.

---

## 2. 특성 공학 · SageMaker Feature Store · 라벨링 & 누수 방지

### 2.1 Amazon SageMaker Feature Store — Training-Serving Skew 해결사

실무 ML 장애의 가장 흔한 원인 중 하나는 **Training-Serving Skew(학습-서빙 불일치)**입니다. 학습 노트북에서는 Pandas로 `최근 7일 평균 결제액`을 계산하고, 온라인 추론 API에서는 Java/Go 백엔드가 약간 다른 Null 처리나 시간창 로직으로 계산하면 오프라인 F1=0.92 모델이 프로덕션에서 0.65로 추락합니다.

**SageMaker Feature Store**는 단일 Feature Group 정의 아래 **Online Store**와 **Offline Store**를 동시에 동기화해 이 문제를 해결합니다:

| 구분 | Online Store | Offline Store |
| :--- | :--- | :--- |
| **저장 백엔드** | AWS 관리형 저지연 키-값 스토어 (In-Memory / SSD) | 고객 계정의 **Amazon S3 (Apache Parquet 자동 파티셔닝)** |
| **조회 지연 및 용도** | **한 자릿수 밀리초(ms)** · 실시간 단건 `GetRecord`/`BatchGetRecord` 추론 조회 | 분 단위 Athena/Spark/Glue 배치 쿼리 · **과거 학습 데이터셋 추출** |
| **보존 데이터** | 레코드 식별자(`RecordIdentifier`)별 **가장 최신 피처 값 1건** (Optional TTL 설정) | **`EventTime` 기준 모든 과거 변경 이력(Append-only)** 영구 보존 |
| **암호화 및 보안** | AWS KMS CMK (Online 전용 키 또는 공용 키) | S3 SSE-KMS CMK + Glue Data Catalog 연동 |

#### [실전 Lab] SageMaker Feature Store Ingestion & Point-in-Time Time-Travel Join

```python
import time
import pandas as pd
import boto3
import sagemaker
from sagemaker.feature_store.feature_group import FeatureGroup

session = sagemaker.Session()
region = session.boto_region_name
role = sagemaker.get_execution_role()

fg = FeatureGroup(name="fraud-user-features-v2", sagemaker_session=session)

# DataFrame에는 반드시 RecordIdentifier(user_id)와 EventTime(ISO-8601 또는 Unix float) 필수
df = pd.DataFrame({
    "user_id": ["u-1001", "u-1002"],
    "tx_count_1h": [3, 19],
    "avg_amt_7d": [42.5, 310.8],
    "event_time": [time.time(), time.time()],
})
fg.load_feature_definitions(data_frame=df)

# Online + Offline Store 동시 활성화 생성
fg.create(
    s3_uri=f"s3://ml-feature-lake-{region}/offline-store/",
    record_identifier_name="user_id",
    event_time_feature_name="event_time",
    role_arn=role,
    enable_online_store=True,
    # KMS CMK 암호화 필수 시 online_store_kms_key_id / offline_store_kms_key_id 지정
)

# 실시간 피처 기록 (Online 즉시 반영 + Offline 수 분 내 S3 Parquet 적재)
fg.ingest(data_frame=df, max_workers=4, wait=True)
```

> **🎯 Point-in-Time Join (Time-Travel) 시험 핵심**: 사기 거래 라벨(`fraud_tx_time`)과 사용자 피처 테이블을 조인할 때, 단순히 `SELECT * FROM features WHERE user_id = tx.user_id`로 조인하면 사기 거래 발생 **이후** 시점의 피처(미래 정보!)가 섞여 심각한 **Data Leakage**가 발생합니다. 반드시 Offline Store에서 `features.event_time <= tx.fraud_tx_time` 조건 중 가장 최근(`ASOF`) 스냅샷만 결합하는 **Point-in-Time Query**를 수행해야 합니다!

### 2.2 SageMaker Data Wrangler vs Processing Job

* **SageMaker Data Wrangler**: SageMaker Studio UI 내에서 S3/Athena/Redshift/Snowflake 데이터를 불러와 300+ 내장 변환(One-Hot, Target Encoding, SMOTE, 텍스트 TF-IDF, 시계열 Resampling)을 클릭으로 구성합니다.
  - **내장 진단 기능**: **Target Leakage Warning**(타깃과 비정상적으로 상관관계가 높은 누수 컬럼 자동 경고), **Quick Model**(XGBoost로 몇 초 만에 피처 중요도 및 베이스라인 점수 확인), **Bias Report**(Clarify 연동).
  - **프로덕션 내보내기**: 완성된 `.flow` 파일을 Python 코드, **SageMaker Processing Job**, **SageMaker Pipeline Step**, 또는 **Feature Store Ingestion** 파이프라인으로 즉시 Export할 수 있습니다.

### 2.3 SageMaker Ground Truth — 고품질 라벨링 & 능동 학습(Active Learning)

대규모 비정형 데이터(이미지 바운딩 박스, 시맨틱 세그멘테이션, NER, 3D 포인트 클라우드, LLM RLHF 피드백)를 라벨링할 때 Ground Truth는 3가지 인력 풀과 비용 절감 엔진을 결합합니다:

1. **Workforce 유형 선택 (시험 보안 단골 출제)**:
   - **Amazon Mechanical Turk**: 불특정 다수 퍼블릭 작업자. **PII·의료(HIPAA)·기업 기밀 데이터에는 절대 사용 금지!**
   - **Private Workforce (Amazon Cognito / OIDC)**: 사내 전문가·의료진·심사역이 VPN/Cognito 인증을 거쳐 안전하게 라벨링. **기밀/규제 데이터 정답**.
   - **Vendor Workforce**: AWS Marketplace에 등록된 NDA 체결 전문 라벨링 파트너 기업.
2. **Automated Data Labeling (Active Learning)**:
   - 초기 일부 샘플만 인간이 라벨링하면 백그라운드에서 ML 모델을 학습시킵니다.
   - 모델이 높은 신뢰도로 예측한 쉬운 샘플은 **자동 라벨링**하고, 모델이 헷갈리는 불확실 샘플만 인간에게 라우팅하며 **Annotation Consolidation**(다수 작업자 투표 합의)을 거쳐 **라벨링 비용을 최대 70% 절감**합니다.

### 2.4 Data Leakage 차단 & 불균형 데이터(Imbalanced Data) 처리 정석

```python
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.model_selection import StratifiedKFold, cross_val_score
from xgboost import XGBClassifier

# ❌ 최악의 실수: 전체 X에 scaler.fit_transform(X) 후 train_test_split() -> 검증 통계 누수!
# ✅ 정석: ColumnTransformer + Pipeline을 교차 검증 Fold 내부에서만 fit!
numeric_features = ["amount", "age", "tx_count_1h"]
categorical_features = ["merchant_cat", "country"]

preprocessor = ColumnTransformer(
    transformers=[
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), numeric_features),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical_features),
    ]
)

# 불균형 데이터(양성 1%): scale_pos_weight = (음성 수 / 양성 수) = 99
clf = Pipeline([
    ("prep", preprocessor),
    ("model", XGBClassifier(scale_pos_weight=99, eval_metric="aucpr", random_state=42)),
])

skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
pr_auc_scores = cross_val_score(clf, X_train, y_train, cv=skf, scoring="average_precision")
```

* **SMOTE vs Class Weight (`scale_pos_weight`)**:
  - **SMOTE**는 소수 클래스 샘플을 K-최근접 이웃 선분 위에 합성(Synthetic) 생성합니다. **반드시 K-Fold 분할 후 오직 Train Fold 내부(`imblearn.pipeline.Pipeline`)에서만 적용**해야 하며, Validation/Test Fold는 원본 불균형 분포를 그대로 유지해야 실전 성능을 정직하게 측정합니다.
  - **트리 모델(XGBoost/LightGBM)**이나 대용량 데이터에서는 SMOTE로 학습 데이터를 인위적으로 부풀리는 것보다 `scale_pos_weight` 또는 Focal Loss로 손실 함수 가중치를 조정하는 것이 빠르고 캘리브레이션 왜곡이 적습니다.
* **시계열 누수(Temporal Leakage)**: 주가·수요·이탈처럼 시간 순서가 있는 데이터는 절대 `shuffle=True` 랜덤 K-Fold를 쓰지 말고, 과거로 학습하고 미래를 검증하는 **`TimeSeriesSplit` (Rolling/Expanding Window)**을 적용해야 합니다.

---

## 3. 데이터 품질 · 사전 편향 감사 & Lakehouse 보안

### 3.1 AWS Glue Data Quality (DQDL) — 파이프라인 게이트키핑

오픈소스 **Deequ** 엔진 기반으로 동작하는 Glue Data Quality는 Data Catalog 테이블 또는 Glue ETL 흐름 내에서 **DQDL(Data Quality Definition Language)** 규칙을 평가하고 임계치 위반 시 학습 파이프라인을 즉시 중단(Fail-fast)시킵니다.

```text
Rules = [
    RowCount > 100000,
    IsComplete "user_id",
    IsUnique "transaction_id",
    Completeness "merchant_cat" >= 0.99,
    ColumnValues "amount" between 0 and 1000000,
    Mean "amount" between 25.0 and 150.0,
    ColumnCorrelation "feature_x" "target" < 0.95
]
```

### 3.2 Amazon SageMaker Clarify — Pre-training Data Bias 정량 지표

모델을 학습시키기 전 단계에서 데이터 자체의 공정성 결함을 감사하기 위해 **Clarify Pre-training Bias Analysis**를 실행합니다. 시험에 자주 등장하는 핵심 지표를 정확히 구분하세요:

| 사전 편향 지표 (Pre-training) | 수식/의미 | 해석 기준 |
| :--- | :--- | :--- |
| **CI (Class Imbalance)** | $\frac{n_a - n_d}{n_a + n_d}$ (우대 그룹 $a$ vs 소외 그룹 $d$ 샘플 수 불균형) | 0에 가까울수록 균형, 양수면 우대 그룹 과다 표집 |
| **DPL (Difference in Proportions of Labels)** | $q_a - q_d$ (각 그룹 내 긍정 라벨 $y=1$ 비율 차이) | **0에 가까울수록 공정** (+값이면 우대 그룹에 긍정 라벨 편중) |
| **KL / JS Divergence** | 두 그룹 간 라벨 분포의 정보이론적 거리 (Kullback-Leibler / Jensen-Shannon) | 0이면 분포 동일, 값이 클수록 심각한 라벨 분포 격차 |
| **CDDL (Conditional Demographic Disparity in Labels)** | 하위 계층(예: 소득/신용등급)을 통제한 상태에서의 라벨 격차 | 심슨의 역설(Simpson's Paradox) 보정 공정성 감사 |

### 3.3 AWS Lake Formation — 컬럼/행/셀 세밀한 접근 제어

* S3 버킷 정책만으로는 "ML 엔지니어 A팀은 `customer_profiles` 테이블을 읽되 `ssn`과 `phone` 컬럼은 제외하고 `region = 'KR'` 행만 읽는다"를 구현하기 어렵습니다.
* **AWS Lake Formation**에서 `LF-Tag` 기반 **Column-level / Row-level / Cell-level Security**를 설정하고, 기존 S3 직접 IAM 접근(`IAMAllowedPrincipals`)을 제거한 뒤 Athena/Glue/EMR 쿼리로 비식별 학습 스냅샷을 추출합니다.

---

## 4. 대용량 학습 데이터 입력 I/O 채널 최적화

멀티 GPU 분산 학습 클러스터(`ml.p4d.24xlarge`, 시간당 수만 원)를 띄웠는데 **GPU Utilization이 15%에 머무른다면 대부분 데이터 I/O 병목(I/O Starvation)** 때문입니다. SageMaker `TrainingInput`의 `input_mode` 4가지를 정확히 구분해야 합니다.

| 입력 모드 | 동작 메커니즘 | 학습 시작 지연 | 디스크(EBS) 필요량 | 최적 워크로드 및 제약 |
| :--- | :--- | :--- | :--- | :--- |
| **File Mode** (기본값) | 학습 시작 전 S3 데이터를 컨테이너 `/opt/ml/input/data/` EBS로 **전부 다운로드** | 느림 (TB급 시 수 시간 소요) | **매우 큼** (데이터 크기 이상 필수) | 수 GB 이하 소규모 데이터셋 |
| **FastFile Mode** | S3 객체를 다운로드 없이 **POSIX 파일시스템처럼 온디맨드 스트리밍·캐싱** | **즉시 시작 (수 초)** | 매우 작음 (메타/캐시만) | **수십만 개 이상 개별 파일(이미지/텍스트)**, 기존 File Mode 코드 무수정 전환 |
| **Pipe Mode** | S3 데이터를 디스크 저장 없이 **Linux FIFO Named Pipe**로 메모리 직접 순차 스트리밍 | **즉시 시작 (수 초)** | **0 (디스크 불필요)** | **RecordIO / TFRecord / Protobuf** 순차 스트리밍 지원 Built-in/TF 모델 |
| **Amazon FSx for Lustre** | S3와 지연 연결(Lazy Loading)되는 **초고속 병렬 POSIX 파일시스템** 마운트 | 빠름 (초기 클러스터 생성 5~10분) | S3 백업 + Lustre SSD | **멀티노드 분산 GPU 학습**에서 매 Epoch 동일 파일 랜덤 셔플 반복 읽기 (수백 GB/s) |

#### [실전 Lab] SageMaker SDK에서 FastFile Mode 및 FSx for Lustre 연결

```python
from sagemaker.inputs import TrainingInput, FileSystemInput

# 1) 코드 수정 없이 대용량 이미지/Parquet를 S3에서 즉시 스트리밍 (FastFile Mode)
fast_input = TrainingInput(
    s3_data="s3://ml-data-lake/imagenet-1tb/train/",
    input_mode="FastFile",
    distribution="ShardedByS3Key",  # 멀티노드 학습 시 노드별로 S3 파일 균등 분할!
)

# 2) 멀티노드 분산 LLM/비전 학습용 최고 I/O: Amazon FSx for Lustre 연결
fsx_input = FileSystemInput(
    file_system_id="fs-0a1b2c3d4e5f67890",
    file_system_type="FSxLustre",
    directory_path="/fsx/imagenet/train",
    file_system_access_mode="ro",
)
```

> **🎯 실전/시험 함정 (`ShardedByS3Key` vs `FullyReplicated`)**: 8개 노드로 분산 학습(SMDDP)할 때 기본값인 `FullyReplicated`를 쓰면 8개 노드가 전부 동일한 100% 데이터를 내려받아 8배 중복 I/O가 발생합니다. 반면 `ShardedByS3Key`를 지정하면 각 노드가 데이터의 `1/8`만 수신해 I/O와 전처리 시간을 8배 단축합니다! (단, S3 파일 개수가 노드 수 이상으로 충분히 분할되어 있어야 합니다.)

---

## 5. Domain 1 실전 시험 함정 요약 6선

1. **Feature Store에서 과거 학습용 스냅샷과 실시간 추론 값이 다르다** → Offline Store 조회 시 `EventTime` 기준 **Point-in-Time (ASOF) 조인** 적용 여부 확인.
2. **HIPAA 의료 영상 수만 장을 저렴하게 라벨링해야 한다** → Mechanical Turk 절대 금지! **Ground Truth Private Workforce + Automated Data Labeling(Active Learning)** 선택.
3. **10TB 데이터를 SageMaker File Mode로 돌리다 `DiskFull` / 시작 지연 3시간 발생** → **`FastFile` Mode**(범용 PyTorch/개별 파일) 또는 **`Pipe` Mode**(RecordIO/Built-in) 또는 **`FSx for Lustre`**(반복 Epoch 분산 GPU)로 전환.
4. **불균형 사기 탐지 데이터셋 전체에 SMOTE를 적용한 뒤 Train/Test Split을 했다** → 명백한 **Data Leakage**! Split 후 **Train Fold 내부에서만** SMOTE 또는 `scale_pos_weight` 적용, 지표는 Accuracy 대신 **PR-AUC**.
5. **업스트림 팀이 CSV 컬럼 타입을 갑자기 바꿔 학습 파이프라인이 엉뚱한 결과로 완료되었다** → **AWS Glue Data Quality(DQDL)** 규칙 또는 **Model Monitor/Clarify** 게이트로 학습 진입 전 실패 차단.
6. **S3 버킷에 민감 PII 컬럼이 섞여 ML 팀에 노출될 위험이 있다** → **Lake Formation LF-Tag 컬럼/행 보안** + **Amazon Macie** 자동 탐지 및 Glue/DataBrew 마스킹 적용.


---

## 6. 심화 실전 Lab: Feature Store Point-in-Time 조인 SQL & 데이터 버전 관리

실무와 MLA-C01 시험 모두에서 **시점 일치(Point-in-Time Correctness)**와 **비정형/반정형 전처리 파이프라인의 재현성**은 매우 중요합니다. 아래는 Athena/Iceberg 및 PySpark를 이용해 Feature Store Offline Store에서 미래 정보 누수 없이 학습 데이터셋을 생성하는 완전한 실전 패턴입니다.

### 6.1 Athena SQL: `ASOF` Point-in-Time Feature Extraction

```sql
-- 사기 거래 발생 시각(tx_time) 직전(<=)의 가장 최신 사용자 피처 1건만 매칭
WITH ranked_features AS (
    SELECT
        t.tx_id,
        t.user_id,
        t.tx_time,
        t.is_fraud,
        f.tx_count_1h,
        f.avg_amt_7d,
        f.event_time AS feature_event_time,
        ROW_NUMBER() OVER (
            PARTITION BY t.tx_id
            ORDER BY f.event_time DESC
        ) AS rn
    FROM fraud_labels_iceberg t
    LEFT JOIN sagemaker_featurestore.fraud_user_features_v2 f
        ON t.user_id = f.user_id
        AND f.event_time <= t.tx_time
        AND f.is_deleted = FALSE
)
SELECT
    tx_id, user_id, tx_time, tx_count_1h, avg_amt_7d, is_fraud
FROM ranked_features
WHERE rn = 1;
```

### 6.2 SageMaker Processing Job (SKLearnProcessor) vs Glue ETL 선택 기준

| 비교 항목 | SageMaker Processing (`SKLearnProcessor` / `PySparkProcessor`) | AWS Glue ETL (`PySpark` / `Python Shell`) |
| :--- | :--- | :--- |
| **주요 목적** | ML 특화 전처리(Train/Val/Test Split, Scaling, Tokenizer), 모델 평가, Clarify | 전사 데이터 레이크 ETL, Data Catalog 크롤링, CDC 병합, 다중 소스 조인 |
| **파이프라인 통합** | **SageMaker Pipelines `ProcessingStep` 네이티브 결합 + Step Caching + Lineage** | Step Functions / EventBridge / Glue Workflow 결합 |
| **환경 제어** | 커스텀 Docker(BYOC)로 HuggingFace/PyTorch/Polars 자유 설치 | AWS Glue 런타임 버전 기반 (추가 wheel/jar 지정 가능) |
| **과금 및 시작** | 인스턴스 기동(3~4분) 후 초 단위 과금 | Glue Flex / Standard DPU 초 단위 과금 (기동 약 30~60초) |

### 6.3 비정형 데이터(이미지·텍스트·오디오) 전처리 체크리스트

1. **대용량 이미지(수십만 장) S3 저장 최적화**: 50KB짜리 JPEG 200만 개를 File Mode로 내려받으면 S3 LIST/GET API 지연과 메타데이터 병목이 극심합니다. **WebDataset(`.tar` 샤드)**, **TFRecord**, **RecordIO-Protobuf**로 100~300MB 단위 샤드 파일로 묶어 저장하거나 **FastFile Mode / FSx for Lustre**를 적용하세요.
2. **텍스트 RAG 코퍼스 전처리 (Bedrock / OpenSearch)**: PDF/HTML/DOCX 원본에서 표·머리글·꼬리글 노이즈를 **Amazon Textract** 또는 **Bedrock Data Automation**으로 구조화 추출한 뒤, 문단 의미를 보존하는 **Semantic/Hierarchical Chunking**을 거쳐 PII를 마스킹(Macie/Comprehend)한 후 임베딩을 생성합니다.
3. **고카디널리티(High-Cardinality) 범주형 피처 인코딩 함정**: `merchant_id`가 50만 개일 때 `OneHotEncoder`를 쓰면 50만 차원 희소 행렬이 생성되어 메모리와 학습 시간이 폭발합니다. 반드시 **Target Encoding(K-Fold Out-of-Fold 스무딩 적용 필수!)**, **Frequency/Count Encoding**, 또는 **Entity Embedding / Hashing Trick**을 사용해 차원을 압축하세요.
