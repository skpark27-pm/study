# 🧠 Domain 4: 실시간 데이터 레이크하우스 · Vertex AI & 공식 사례 연구 (25%)

> **핵심 목표**: Google Cloud의 빅데이터·AI 파이프라인(**Pub/Sub → Dataflow → BigQuery / Dataproc → Vertex AI**)을 설계하고, GCP PCA 시험의 핵심인 **공식 사례 연구(Case Studies) 4종**의 아키텍처 해법을 완벽히 체화합니다.

<figure class="textbook-figure">
  <img src="./assets/images/04_gcp_vertex_ai_data_lakehouse.svg" alt="Google Cloud 실시간 데이터 파이프라인 및 Vertex AI 아키텍처" />
  <figcaption><strong>[그림 5]</strong> Pub/Sub · Dataflow(Apache Beam) · BigQuery/BigLake · Vertex AI(Feature Store · Vector Search · Model Armor) 통합 파이프라인</figcaption>
</figure>

---

## 1. 실시간 스트리밍 & 빅데이터 레이크하우스 아키텍처

```
[IoT / App Events] ──▶ [Cloud Pub/Sub (글로벌 버퍼링)]
                             │
                             ├──▶ [Dataflow (Apache Beam: Windowing / Watermark / Late Data)]
                             │         ├──▶ [BigQuery (Partitioned + Clustered OLAP DW)]
                             │         └──▶ [Cloud Bigtable (초저지연 실시간 서빙)]
                             │
                             └──▶ [Cloud Storage (Parquet / Apache Iceberg Data Lake)]
                                       └──▶ [BigLake + Dataplex (통합 거버넌스 & 계보)]
```

### 1.1 데이터 분석 4대 서비스 선택 기준

| 서비스 | 기반 엔진 | 최적 유스케이스 & 시험 키워드 |
| :--- | :--- | :--- |
| **Cloud Pub/Sub** | 글로벌 메시징 큐 | 비동기 디커플링, **At-least-once**(기본) / **Exactly-once**(옵션), Dead-Letter Topic, 순서 보장(Ordering Key) |
| **Cloud Dataflow** | **Apache Beam** (서버리스) | **스트리밍 + 배치 통합 코드**, Tumbling/Sliding/Session Window, Watermark 기반 지연 데이터(Late Data) 처리 |
| **Cloud Dataproc** | 관리형 **Spark / Hadoop / Hive** | 온프레미스 Hadoop/Spark **최소 코드 수정으로 Lift & Shift** (`Ephemeral Cluster + GCS` 패턴으로 80% 비용 절감!) |
| **BigQuery** | Dremel + Capacitor (서버리스) | 페타바이트급 표준 SQL 분석, **BQML**(SQL로 ML/Gemini 호출), **BigLake**(GCS/S3 위 Iceberg 통합 쿼리) |

> **🎯 실전/시험 함정**: "온프레미스에 이미 수천 줄의 Apache Spark/Hive 코드가 있고 최소 변경으로 클라우드 이전하라" → **`Cloud Dataproc`** (HDFS 대신 **GCS**에 데이터 저장하고 Job 종료 시 클러스터 삭제!). 반면 "신규 서버리스 스트리밍/배치 통합 파이프라인을 운영 부담 없이 구축하라" → **`Dataflow`** 가 정답입니다.

---

## 2. Vertex AI & 엔터프라이즈 생성형 AI 아키텍처

1. **Vertex AI Workbench & Pipelines (Kubeflow)**: 노트북 실험부터 데이터 전처리 → 분산 학습 → 모델 평가 → 배포까지 재현 가능한 MLOps DAG 자동화.
2. **Vertex AI Feature Store**: 학습(Offline)과 실시간 추론(Online) 시 동일한 피처를 제공해 **Training-Serving Skew(학습-서빙 편향)** 방지.
3. **Vertex AI Vector Search + RAG Engine**: ScaNN 알고리즘 기반 수십억 개 벡터 밀리초 검색 + 기업 문서(GCS/Drive/SharePoint) 그라운딩.
4. **Model Armor + Sensitive Data Protection (Cloud DLP)**: LLM 프롬프트 인젝션·탈옥 차단(**Model Armor**) + 학습/추론 데이터 내 PII(주민번호·카드번호) 자동 마스킹/토큰화(**Cloud DLP**).
5. **BigQuery ML (BQML)**: 데이터 이동 없이 SQL(`CREATE MODEL ...`, `ML.GENERATE_TEXT`)만으로 예측·분류·임베딩·LLM 추론 실행.

---

## 3. GCP PCA 4대 공식 사례 연구 (Case Studies) 핵심 아키텍처 청사진

시험에서는 아래 가상 기업 시나리오를 바탕으로 각 기업의 **비즈니스/기술 제약 조건**에 맞는 최적 아키텍처를 묻습니다.

### 3.1 Mountkirk Games (글로벌 멀티플레이어 모바일 게임)
- **핵심 과제**: 전 세계 동시 접속자 급증 대응, 게임 상태/리더보드 초저지연, 실시간 매치메이킹 및 치트 탐지 분석.
- **정답 아키텍처**:
  - **컴퓨트**: **GKE Autopilot/Standard** (Multi-region) + Cloud Load Balancing
  - **데이터베이스**: 글로벌 트랜잭션/인벤토리 → **Cloud Spanner** / 실시간 랭킹 → **Memorystore (Redis)** / 시계열 텔레메트리 → **Bigtable**
  - **분석 파이프라인**: 게임 로그 → **Pub/Sub → Dataflow → BigQuery** (치트 패턴 BQML 분석)

### 3.2 TerramEarth (전 세계 2,000만 대 중장비 IoT 텔레메트리)
- **핵심 과제**: 농기계/건설장비 센서 데이터(연결 불안정 지역 포함) 수집, 고장 사전 예측(Predictive Maintenance), 딜러별 데이터 격리.
- **정답 아키텍처**:
  - **수집/변환**: **Cloud Pub/Sub → Dataflow** (실시간 스트리밍 + 지연 데이터 처리)
  - **저장/분석**: 비정형/대용량 로그 → **Cloud Storage** / 분석 DW → **BigQuery** + **Vertex AI / BQML** (고장 예측 모델)
  - **보안/접근**: 파트너/딜러사 포털 → **API Gateway / Apigee + Identity Platform**

### 3.3 Helicopter Racing League (HRL — 글로벌 실시간 레이싱 스트리밍 & AI 예측)
- **핵심 과제**: 전 세계 경기장에서 초고화질 영상 실시간 수집, AI 기반 실시간 추월/순위 예측 오버레이, 글로벌 팬 저지연 스트리밍.
- **정답 아키텍처**:
  - **글로벌 전송/캐싱**: **Cloud CDN + Global External ALB**
  - **추론/API**: **Cloud Run (GPU)** 또는 **Vertex AI Prediction** (트래픽 급증 시 자동 확장)
  - **미디어 저장**: **Cloud Storage (Multi-Regional)** + **Transcoder API**

### 3.4 EHR / FinTech / Regulated Enterprise (규제 산업 하이브리드 클라우드)
- **핵심 과제**: 엄격한 데이터 주권(HIPAA/PCI-DSS), 온프레미스 메인프레임/DB 연동, 데이터 반출 원천 차단.
- **정답 아키텍처**:
  - **네트워크/보안**: **Dedicated/Partner Interconnect + Shared VPC + VPC Service Controls (VPC-SC)**
  - **암호화/감사**: **Cloud KMS (CMEK) / Cloud EKM + Confidential VM + Cloud Audit Logs (400일~7년 WORM 보관)**
  - **접근 통제**: **Organization Policy (`gcp.resourceLocations`, `disableServiceAccountKeyCreation`) + IAP + Workload Identity Federation**


---

## 4. 실전 BigQuery 최적화 · Dataflow Windowing · Vertex AI MLOps 심화

### 4.1 BigQuery 성능 & 비용 최적화 6대 철칙 (시험 100% 출제!)

1. **`SELECT *` 절대 금지**: BigQuery는 컬럼형 저장소(Capacitor)이므로 필요한 컬럼만 명시해야 스캔 바이트와 On-Demand 비용(\$6.25/TB)이 급감합니다. (`LIMIT 10`을 붙여도 전체 컬럼을 스캔하므로 비용은 동일!)
2. **Partitioning (분할) + Clustering (정렬)**:
   - 날짜/시간(`DATE`, `TIMESTAMP`) 또는 정수 범위로 **Partitioning**하고 (`require_partition_filter = true` 강제 권장!), 자주 필터링/집계하는 고카디널리티 컬럼(`customer_id`, `country`) 4개까지 **Clustering**을 지정합니다.
3. **Materialized Views & BI Engine**: 반복되는 대시보드 집계 쿼리는 **Materialized View**로 사전 계산하고, Looker/Looker Studio 초저지연(<1초) 응답이 필요하면 인메모리 분석 캐시인 **BI Engine**을 켭니다.
4. **On-Demand vs Editions (Slots)**: 간헐적 탐색 쿼리는 On-Demand, 대규모 전사 조직이 24/7 예측 가능하게 쿼리한다면 **BigQuery Editions (Standard/Enterprise/Enterprise Plus) Autoscaling Slots** 로 전환합니다.
5. **Streaming Insert vs Storage Write API**: 실시간 적재 시 구식 `insertAll` 대신 **Storage Write API** 를 쓰면 비용이 절반 이하로 줄고 **Exactly-once** 의미론을 보장합니다.
6. **Authorized Views / Row-Level Security / Column-Level Policy Tags**: **Dataplex Policy Tags** 로 `SSN`, `CreditCard` 컬럼을 마스킹하거나 `CREATE ROW ACCESS POLICY` 로 지사별 데이터만 조회하도록 제어합니다.

### 4.2 Dataflow (Apache Beam) Windowing 3대 유형
- **Fixed (Tumbling) Windows**: 겹치지 않는 고정 시간 간격(예: 매 5분마다 매출 집계).
- **Sliding (Hopping) Windows**: 겹치는 이동 창(예: 매 1분마다 최근 10분 이동 평균 이상 탐지).
- **Session Windows**: 사용자 활동이 없는 일정 간격(Gap Duration, 예: 30분 비활성)을 기준으로 동적 세션 묶기.
- **Watermark & Allowed Lateness**: 모바일/IoT 오프라인 지연 데이터(Late Data)가 워터마크 이후에 도착해도 `allowedLateness` 설정으로 정확히 재집계합니다.


---

## 5. 실전 Vertex AI · Dataflow · BigLake 아키텍처 심화 패턴

### 5.1 Apache Beam (Dataflow) Dead-Letter & Exactly-Once 패턴
- Pub/Sub → Dataflow 파이프라인에서 스키마가 깨진 JSON 메시지가 들어와 파이프라인 전체가 재시도 루프에 빠지는 것을 막으려면, **`ParDo` 변환에서 `TupleTag` (Side Output)** 으로 정상 레코드와 불량 레코드를 분리해 불량 레코드는 별도 **Dead-Letter BigQuery 테이블 / GCS 버킷**으로 우회 적재해야 합니다.

### 5.2 Vertex AI Model Monitoring (Skew & Drift Detection)
- **Training-Serving Skew**: 학습 데이터 분포 대비 현재 프로덕션 추론 입력 분포가 달라짐 (예: 학습은 평시 데이터, 서빙은 블랙프라이데이) → **Vertex AI Feature Store**로 학습/서빙 피처 일원화 + **Model Monitoring Alert** 설정 후 자동 재학습 파이프라인(Vertex AI Pipelines) 트리거.

---

## 6. 실시간 데이터 파이프라인 심화: Pub/Sub · Dataflow (Beam) · BigQuery/BigLake/BQML

### 6.1 Cloud Pub/Sub 아키텍처 심화 (BigQuery/GCS Direct Subscription · Exactly-Once)
* **Pull vs Push vs Direct Subscription**:
  * 변환 로직 없이 Pub/Sub JSON/Avro 이벤트를 곧바로 BigQuery나 Cloud Storage에 적재해야 한다면 중간에 **Dataflow를 두지 말고 Pub/Sub BigQuery Subscription / Cloud Storage Subscription**을 사용해 컴퓨트 비용을 0원으로 절감합니다!
  * **Ordering Key**: 동일 `ordering_key`(예: `device_id`) 내에서는 발행 순서대로 전달하지만, 앞선 메시지 Ack가 지연되면 뒤 메시지도 대기하는 **Head-of-line Blocking**이 발생할 수 있어 필수 시에만 사용합니다.
  * **Exactly-Once Delivery & Dead-Letter Topic**: 구독(Subscription)에서 Exactly-once 옵션을 켜면 Ack 만료로 인한 중복 전달을 방지하며, `max-delivery-attempts`(예: 5회)를 넘긴 독성 메시지(Poison Pill)는 **Dead-Letter Topic**으로 자동 격리합니다.

### 6.2 Dataflow (Apache Beam) 실전 최적화 & Late Data 제어
* **Streaming Engine & Shuffle Service**: 워커 VM의 CPU/디스크에서 상태 저장(State)과 셔플(Shuffle)을 분리해 Google 관리형 백엔드에 위임하므로, **워커 디스크 비용을 대폭 줄이고 오토스케일링 속도를 2배 이상** 높입니다.
* **FlexRS (Flexible Resource Scheduling)**: SLA가 여유로운 야간 배치 작업에 **Preemptible/Spot VM과 일반 VM을 혼합** 스케줄링해 배치 비용을 최대 **40% 절감**합니다.
* **Windowing + Trigger 조합**: 네트워크 단절 후 지연 도착하는 IoT 데이터(`allowedLateness`)가 워터마크를 넘겨도 조기 집계(Early Firing) 후 늦은 데이터 도착 시 결과를 갱신(Accumulating)합니다.

### 6.3 BigQuery · BigLake · BigQuery ML (BQML) 실전 SQL 아키텍처

```sql
-- 1. 파티셔닝(강제 필터) + 클러스터링 + Row-Level Security 적용 테이블 설계
CREATE TABLE `analytics_prod.sensor_telemetry` (
  event_ts TIMESTAMP NOT NULL,
  region STRING NOT NULL,
  device_id STRING NOT NULL,
  temperature FLOAT64,
  vibration FLOAT64
)
PARTITION BY DATE(event_ts)
CLUSTER BY region, device_id
OPTIONS (
  require_partition_filter = TRUE,
  partition_expiration_days = 365
);

-- 지사/딜러별 데이터 격리: 행 수준 액세스 정책(Row-Level Security)
CREATE ROW ACCESS POLICY dealer_kr_only
ON `analytics_prod.sensor_telemetry`
GRANT TO ('group:kr-dealers@terramearth.example.com')
FILTER USING (region = 'KR');

-- 2. BigLake + Apache Iceberg 외부 테이블: GCS/S3 데이터 이동 없이 BigQuery SQL + fine-grained 보안 적용
CREATE EXTERNAL TABLE `analytics_prod.iceberg_orders`
WITH CONNECTION `asia-northeast3.biglake-conn`
OPTIONS (
  format = 'ICEBERG',
  uris = ['gs://corp-datalake-iceberg/orders/metadata/v1.metadata.json']
);

-- 3. BigQuery ML: SQL만으로 이탈 예측 모델 학습 및 Gemini 원격 추론 실행
CREATE OR REPLACE MODEL `analytics_prod.churn_xgb_model`
OPTIONS (model_type = 'BOOSTED_TREE_CLASSIFIER', input_label_cols = ['churned']) AS
SELECT days_active, avg_latency_ms, purchase_count, churned
FROM `analytics_prod.player_features`;
```

> **🎯 실전/시험 함정**:
> 1. "Pub/Sub에서 받은 정형 JSON을 변환 없이 그대로 BigQuery에 적재하고 비용을 최소화하라" → Dataflow가 아니라 **Pub/Sub BigQuery Subscription**! 반면 PII 마스킹, 조인, Window 집계가 필요하면 **Dataflow**가 정답입니다.
> 2. **BigLake**는 AWS S3(Omni)나 GCS에 저장된 Parquet/Iceberg 파일을 BigQuery로 복사하지 않고도 **Row-Level Security와 Column-Level Policy Tags**를 그대로 적용할 때 선택합니다.

---

## 7. Vertex AI End-to-End MLOps · RAG · Agent Builder 엔터프라이즈 아키텍처

### 7.1 프로덕션 MLOps 7단계 파이프라인
```
[GCS / BigQuery] ─▶ [Vertex AI Feature Store (Offline/Online)]
                           │
                           ▼
[Vertex AI Pipelines (Kubeflow DAG)] ─▶ [Distributed Training (GPU/TPU)]
                           │
                           ▼
[Vertex AI Model Registry] ─▶ [Endpoint (Canary Traffic Split) / Batch Prediction]
                           │
                           ▼
[Vertex AI Model Monitoring (Skew & Drift)] ──(임계치 초과)──▶ 자동 재학습 트리거
```

* **Online Prediction vs Batch Prediction**:
  * **Online Prediction**: 실시간 API 응답(<100ms) 필요 시 Endpoint에 배포하며, 트래픽에 따른 GPU/CPU 오토스케일링 및 모델 버전 간 **Traffic Split(예: Champion 90% / Challenger 10%)** 을 지원합니다.
  * **Batch Prediction**: 수백만 명의 고객 이탈 점수를 밤사이 일괄 산출할 때는 상시 Endpoint를 띄우지 않고 **Batch Prediction**을 실행해 완료 즉시 컴퓨트 리소스를 반납(비용 80%+ 절감)합니다.
* **Enterprise GenAI & RAG 보안 4대 축**:
  1. **Zero Data Retention**: Vertex AI API(Gemini 등)에 전달된 고객 프롬프트와 응답, 파인튜닝 데이터는 Google의 공용 기반 모델 학습에 **절대 사용되지 않습니다**.
  2. **Vertex AI Vector Search (Private Endpoint via PSC)**: 임베딩 인덱스를 공인 인터넷 노출 없이 VPC 내부 사설 IP로만 쿼리합니다.
  3. **Grounding + Model Armor**: RAG 검색 결과(GCS/Drive/AlloyDB pgvector)로 환각(Hallucination)을 억제하고, **Model Armor**로 프롬프트 인젝션과 민감 PII 유출을 입출력 양방향에서 차단합니다.
  4. **VPC-SC + CMEK**: 학습 데이터, 파인튜닝 어댑터 가중치, 벡터 인덱스까지 고객 키(CMEK)로 암호화하고 VPC-SC 경계 안에 격리합니다.

---

## 8. [공식 사례 연구 1] EHR Healthcare — 규제 준수·하이브리드·Zero Trust 청사진

### 8.1 비즈니스 요구사항 & 기술 제약 조건
* **비즈니스 목표**: 100개 이상 병원·클리닉의 전자건강기록(EHR)을 클라우드로 현대화해 보험사 API 연동, 환자 포털 확장, AI 기반 재입원 예측 및 임상 인사이트 도출.
* **핵심 제약 조건**: **HIPAA / GDPR** 엄격 준수(미국/EU 데이터 주권), 온프레미스 레거시 메인프레임/SQL Server와 안정적 하이브리드 통신 유지, CI/CD 자동화 및 수동 오류 제거, 99.99% 가용성.

### 8.2 GCP 아키텍처 매핑 & 마이그레이션 경로

| 계층 | 선택된 GCP 서비스 | 설계 근거 및 시험 출제 포인트 |
| :--- | :--- | :--- |
| **네트워크 & 하이브리드** | **Dedicated / Partner Interconnect (99.99% SLA)** + **Shared VPC** | 병원 온프렘 ↔ GCP 간 저지연·고대역폭 사설 연동, 중앙 네트워크 보안 팀이 Host Project 통제 |
| **보안 & 데이터 주권** | **VPC-SC** + **Cloud KMS (CMEK/EKM)** + **Org Policy (`gcp.resourceLocations`)** | 승인된 지역(US/EU) 외 데이터 저장 원천 차단 + 탈취된 IAM 키로도 환자 PHI 반출 불가 |
| **컴퓨트 & API** | **GKE Private Cluster (Workload Identity)** + **Cloud Run** + **Apigee** | 외부 보험사/파트너 API의 OAuth2, Rate Limiting, 감사 추적은 **Apigee**가 전담 |
| **데이터 & 의료 표준** | **Cloud Healthcare API (FHIR / HL7v2 / DICOM)** + **Cloud DLP** + **BigQuery** | 병원 표준 포맷(HL7v2/FHIR) 수집 → **Cloud DLP 자동 비식별화(De-identification)** 후 BigQuery 연구 분석 |
| **DR & 감사** | **Cloud Audit Logs (Data Access 활성) → GCS Archive (Retention Lock 7년)** | 누가 어떤 환자 데이터를 조회했는지 100% 추적 및 WORM 장기 보존 |

* **마이그레이션 경로**: 1단계(Interconnect + Shared VPC 랜딩존 + VPC-SC 구축) → 2단계(Migrate to Virtual Machines / DMS로 레거시 앱·DB 리프트앤시프트) → 3단계(GKE 마이크로서비스 + Cloud Healthcare API + BigQuery 현대화).
* **시험 함정**: "연구팀이 BigQuery에서 환자 데이터를 분석하되 HIPAA 개인식별정보(PHI)가 노출되면 안 된다" → **Cloud Healthcare API의 De-identify API 또는 Cloud DLP** 로 비식별화 후 별도 연구용 BigQuery 프로젝트로 내보내기!

---

## 9. [공식 사례 연구 2] Helicopter Racing League (HRL) — 글로벌 실시간 스트리밍·저지연 AI 청사진

### 9.1 비즈니스 요구사항 & 기술 제약 조건
* **비즈니스 목표**: 전 세계 산악/해상 경기장에서 4K/HD 실시간 영상과 텔레메트리를 수집해, AI 기반 **실시간 추월·순위 예측 오버레이**를 생성하고 전 세계 팬들에게 초저지연 스트리밍 제공.
* **핵심 제약 조건**: 경기 당일 트래픽이 평소 대비 수십~수백 배 폭증, 경기 종료 후 컴퓨트 비용 0에 수렴해야 함, 글로벌 다중 리전 시청자 지연 최소화.

### 9.2 GCP 아키텍처 매핑 & DR 설계

| 계층 | 선택된 GCP 서비스 | 설계 근거 및 시험 출제 포인트 |
| :--- | :--- | :--- |
| **글로벌 수신 & 배포** | **Global External Application LB** + **Media CDN / Cloud CDN** | 단일 Anycast IP로 글로벌 시청자 요청을 엣지 POP에서 캐싱·서빙해 오리진 부하와 Egress 비용 절감 |
| **실시간 미디어 & 예측** | **Cloud Run (GPU / Min-instances 탄력 확장)** + **Transcoder API** | 경기 중 폭증 트래픽에 밀리초 확장, 비경기 시 **Scale-to-Zero**로 비용 절감 |
| **실시간 텔레메트리 AI** | **Pub/Sub → Dataflow (Sliding Window) → Vertex AI Endpoint** | 헬기 위치/풍속/배터리 스트리밍과 영상 프레임을 실시간 결합해 추월 확률 추론 |
| **저장 & 팬 서비스** | **Cloud Storage (Multi-Regional `US`/`EU`/`ASIA`)** + **Cloud Spanner** (유료 구독/베팅 트랜잭션) | 전 세계 유료 패스 결제/리더보드의 강한 일관성 보장, 경기 VOD는 GCS Lifecycle로 Coldline/Archive 자동 이관 |

* **시험 함정**: "HRL이 전 세계 경기장에서 들어오는 비정기적 이벤트에 맞춰 AI 추론 API 비용을 최소화하면서 수만 QPS까지 즉시 확장하려면?" → 상시 GCE VM 풀 유지(X) / **Cloud Run** 또는 **Vertex AI Autoscaling Endpoint** + **Media CDN** 조합!

---

## 10. [공식 사례 연구 3] Mountkirk Games — 글로벌 멀티플레이어 게임·초저지연·스케일 아키텍처

### 10.1 비즈니스 요구사항 & 기술 제약 조건
* **비즈니스 목표**: 전 세계 동시 접속 수백만 명을 처리하는 실시간 멀티플레이어 모바일 게임 백엔드, 글로벌 매치메이킹, 실시간 리더보드, 게임 로그 기반 치트 탐지 및 이탈 방지.
* **핵심 제약 조건**: 기존 온프레미스/단일 리전 MySQL의 쓰기 병목 해소, 신작 론칭 시 예측 불가능한 폭발적 스케일링, 게임 세션 중 **패킷 손실 및 레이턴시 스파이크 최소화**.

### 10.2 GCP 아키텍처 매핑 & 마이그레이션 경로

| 계층 | 선택된 GCP 서비스 | 설계 근거 및 시험 출제 포인트 |
| :--- | :--- | :--- |
| **글로벌 게임 네트워킹** | **Global External Proxy NLB** (TCP) / **Regional External Passthrough NLB** (UDP) | 클라이언트 원본 IP 보존 및 초저지연 UDP 게임 패킷 전송은 **Regional Passthrough NLB** + **Premium Network Tier** |
| **게임 서버 오케스트레이션** | **Multi-Region GKE (Standard + Agones)** | 게임 세션(Stateful Pod) 수명주기 관리 및 동시 접속자 증가 시 **Node Auto-Provisioning** |
| **글로벌 트랜잭션 & 캐시** | **Cloud Spanner (`nam-eur-asia1`)** + **Memorystore for Redis** | 글로벌 유저 인벤토리/결제는 **Spanner(Bit-Reversed PK)**, 초저지연 실시간 Top-100 리더보드는 **Memorystore(Sorted Set)** |
| **텔레메트리 & 치트 분석** | **Pub/Sub → Dataflow → Bigtable (실시간 상태) / BigQuery + BQML (치트 탐지)** | 비정상 이동 속도/승률 패턴을 **BigQuery ML**로 탐지, 모바일 오프라인 지연 이벤트는 **Dataflow Watermark/Allowed Lateness** 처리 |

* **시험 함정**: "유저 프로필/인벤토리 테이블에서 `UserID`를 Auto-increment 정수로 두었더니 오픈 직후 Spanner CPU가 100%에 도달했다" → **단조 증가 PK로 인한 Hotspotting** → **UUIDv4 또는 Bit-Reversed Sequence** 로 변경!

---

## 11. [공식 사례 연구 4] TerramEarth — 글로벌 2,000만 대 중장비 IoT·예지 정비 청사진

### 11.1 비즈니스 요구사항 & 기술 제약 조건
* **비즈니스 목표**: 전 세계 건설/농업 현장의 2,000만 대 중장비에서 120여 개 센서 데이터를 수집해 **고장 발생 전(24시간 이내) 딜러사에 정비 부품 사전 배송 알림**, 딜러사별 데이터 격리 API 제공.
* **핵심 제약 조건**: 현장 통신 음영 지역으로 인해 차량이 며칠 뒤 기지국에 닿았을 때 한꺼번에 **지연 데이터(Late Data)** 를 업로드, 레거시 온프레미스 250TB 데이터 이관, 딜러사별 다중 테넌트 보안.

### 11.2 GCP 아키텍처 매핑 & 2026 최신 사례 브리지

| 계층 | 선택된 GCP 서비스 | 설계 근거 및 시험 출제 포인트 |
| :--- | :--- | :--- |
| **대규모 IoT 수집 & 스트리밍** | **Cloud Pub/Sub → Dataflow (Apache Beam)** | 초당 수백만 건 스파이크 버퍼링 + **Watermark & Allowed Lateness**로 오프라인 지연 센서 데이터 정확히 재집계 |
| **시계열 & 레이크하우스** | **Cloud Bigtable** (차량별 최신 상태 조회) + **GCS + BigQuery** | 차량 ID+역순 타임스탬프(`vehicle_id#reverse_ts`) Row Key로 10ms 미만 최근 센서 이력 조회 |
| **예지 정비 AI** | **Vertex AI Pipelines + Feature Store + Custom/Tabular Training** | 엔진 온도/진동 시계열 피처 기반 고장 확률 예측 후 Pub/Sub으로 정비 알림 트리거 |
| **딜러 API & 데이터 이관** | **Apigee** + **BigQuery Row-Level Security** + **Transfer Appliance / Storage Transfer Service** | 딜러사별 API 키/할당량 제어(**Apigee**) + 250TB 레거시 저속 회선 데이터는 **Transfer Appliance**로 일괄 이관 |

* **2025–2026 최신 공식 사례 연구(Altostrat · Cymbal · KnightMotives) 1:1 아키텍처 브리지**:
  * **KnightMotives Automotive** ↔ *TerramEarth* 진화형: 커넥티드 카 텔레메트리(`Pub/Sub → Dataflow → Bigtable/BigQuery`) + **Vertex AI(차량 내 음성 AI/예지 정비)** + **Cloud Run/Apigee** 딜러/OTA 플랫폼.
  * **Altostrat Media** ↔ *HRL* 진화형: 글로벌 미디어 스트리밍(**Media CDN + Global ALB + GCS + Transcoder API**) + **Vertex AI Multimodal / RAG** 콘텐츠 검색 및 개인화 추천.
  * **Cymbal Retail** ↔ *글로벌 리테일/이커머스*: **Cloud Spanner**(글로벌 재고/주문) + **AlloyDB**(리전 분석형 HTAP) + **Vertex AI Search for Retail / Agent Builder** + **VPC-SC/CMEK** 결제 보안.
* **시험 함정**: "TerramEarth 현장의 불도저가 3일간 인터넷이 끊겼다가 연결되면서 과거 타임스탬프 데이터를 한꺼번에 보냈는데 Dataflow 집계가 누락된다" → **Dataflow의 `withAllowedLateness()` 미설정으로 Watermark 이후 도메인 데이터가 Drop됨!** 허용 지연 시간과 Accumulating Pane 설정이 정답입니다.
---

## 12. 2025–2026 신규 공식 사례 연구 3종 심층 청사진 (Altostrat · Cymbal · KnightMotives)

Google Cloud PCA 시험은 2025~2026년 개편과 함께 기존의 Mountkirk/TerramEarth/HRL/EHR에 더해 **Altostrat Media**, **Cymbal Retail**, **KnightMotives Automotive** 사례를 최신 출제 축으로 반영했습니다. 시험 당일 분할 화면(Split-Screen)에 뜨는 사례 지문을 보자마자 10초 안에 핵심 아키텍처를 매핑할 수 있도록 완벽 정리합니다.

### 12.1 [신규 사례 1] Altostrat Media — 글로벌 AI 미디어 스트리밍 & 멀티모달 콘텐츠 플랫폼

* **비즈니스 & 기술 제약**: 전 세계 수천만 시청자에게 초저지연 4K/8K 라이브·VOD 스트리밍 제공, 수십 페타바이트(PB) 과거 영상 아카이브에서 특정 장면·대사를 자연어로 검색(Multimodal RAG), 급격한 스포츠/이벤트 시청자 폭주 대응, 저작권/콘텐츠 유출 방지.
* **GCP 아키텍처 정석 매핑**:

| 계층 | 선택된 GCP 서비스 | 설계 근거 및 시험 포인트 |
| :--- | :--- | :--- |
| **글로벌 엣지 & 스트리밍** | **Media CDN** + **Global External ALB** + **Cloud Armor** | Google의 YouTube 엣지 인프라를 활용한 대용량 비디오 전송 최적화 + **Signed Cookies/URL**로 유료 구독자 외 핫링크 차단 |
| **미디어 처리 & 저장** | **Cloud Storage (Dual-Region + Autoclass)** + **Transcoder API** + **Eventarc / Cloud Run** | 원본 업로드 시 Eventarc → Transcoder API로 HLS/DASH 다중 해상도 자동 변환, 과거 방송분은 Autoclass로 자동 비용 절감 |
| **멀티모달 AI 검색 & 추천** | **Vertex AI (Gemini Multimodal Embedding)** + **Vector Search** + **Vertex AI Search** | 영상 프레임·자막·오디오를 임베딩해 *"골 장면 10초 전부터 찾아줘"* 같은 의미론적 검색 및 개인화 추천 구현 |
| **보안 & 관측성** | **VPC-SC** + **CMEK** + **Cloud Trace / Monitoring (SLO)** | 미개봉 영화/독점 중계 영상의 무단 반출을 VPC-SC로 차단하고 버퍼링률(Rebuffering Ratio)을 핵심 SLI/SLO로 관리 |

### 12.2 [신규 사례 2] Cymbal Retail — 옴니채널 글로벌 이커머스 & Agentic AI 고객 경험

* **비즈니스 & 기술 제약**: 블랙프라이데이 등 트래픽 20배 폭주 시에도 글로벌 재고 정합성(이중 판매 방지) 유지, 오프라인 POS 데이터와 온라인 클릭스트림 실시간 통합 분석, 고객 맞춤형 AI 쇼핑 어시스턴트(반품·배송 조회·상품 추천) 구축, PCI-DSS 결제 보안 준수.
* **GCP 아키텍처 정석 매핑**:

| 계층 | 선택된 GCP 서비스 | 설계 근거 및 시험 포인트 |
| :--- | :--- | :--- |
| **글로벌 주문 & 재고 DB** | **Cloud Spanner** (Multi-Region) + **Memorystore for Valkey** | 전 세계 재고 차감의 강한 ACID 일관성(Overselling 방지) + 플래시 세일 상품 카탈로그는 Memorystore로 서브 ms 캐싱 |
| **마이크로서비스 & 통합** | **GKE Autopilot** (Gateway API) + **Cloud Pub/Sub** + **Apigee** | 결제/재고/배송 서비스 간 비동기 디커플링(Pub/Sub Dead-Letter Topic) 및 파트너 물류 API 게이트웨이(Apigee) |
| **데이터 레이크하우스 & AI** | **BigQuery (BigLake + BQML)** + **Vertex AI Agent Builder / Search for Retail** | 고객 환각 방지용 **Grounding** 적용 AI 에이전트가 주문 DB API를 호출해 실제 배송 상태 안내 + **Model Armor**로 프롬프트 인젝션 방어 |
| **규정 준수 (PCI-DSS)** | **VPC-SC** + **Cloud KMS (CMEK)** + **Cloud DLP (SDP)** | 카드 번호·개인정보 마스킹/토큰화 후 BigQuery 적재 및 결제 VPC를 별도 Folder/Perimeter로 격리 |

### 12.3 [신규 사례 3] KnightMotives Automotive — 커넥티드 카 IoT · OTA · 예지 정비 & 차량 내 음성 AI

* **비즈니스 & 기술 제약**: 전 세계 수백만 대 커넥티드 카에서 매초 주행/배터리/센서 텔레메트리 수집, 터널/산간 음영 지역 통과 후 뒤늦게 도착하는 **지연 데이터(Late Data)** 정확한 집계, 차량 내 저지연 음성 AI 어시스턴트 및 OTA(Over-the-Air) 펌웨어 무중단 배포, 딜러/파트너사별 데이터 접근 격리.
* **GCP 아키텍처 정석 매핑**:

| 계층 | 선택된 GCP 서비스 | 설계 근거 및 시험 포인트 |
| :--- | :--- | :--- |
| **IoT 수집 & 지연 처리** | **Cloud Pub/Sub** + **Dataflow (Apache Beam)** | 차량 음영 지역 후폭풍 **Late Data**를 Dataflow `Watermark` + `Allowed Lateness`로 누락 없이 윈도우 재계산! |
| **시계열 & 분석 레이크** | **Cloud Bigtable** (차량 최신 상태) + **BigQuery (Iceberg/BigLake)** | `vin#reverse_timestamp` Row Key로 대시보드/진단 앱에 5ms 내 최근 차량 상태 응답 |
| **예지 정비 & 차량 AI** | **Vertex AI Pipelines** + **Feature Store** + **Model Monitoring** | 배터리 열화·브레이크 마모 예측 모델의 **Training-Serving Skew & Drift** 자동 탐지 및 재학습 파이프라인 트리거 |
| **OTA 배포 & 하이브리드** | **Media CDN / GCS Signed URL** + **Binary Authorization** + **Cloud Interconnect** | 수백만 대 차량 동시 OTA 펌웨어 다운로드를 Media CDN으로 오프로드하고, 온프레미스 R&D 공장 시뮬레이션 서버와 Interconnect 연결 |

---

## 13. Vertex AI Agent Engine · Grounding · Model Armor & BigQuery BigLake 실전 Lab

```bash
# 1. BigQuery BigLake Managed Apache Iceberg 테이블 생성 (GCS 오픈 포맷 + BigQuery 거버넌스 통합)
bq query --use_legacy_sql=false "
CREATE TABLE lakehouse_prod.telemetry_iceberg (
  vehicle_id STRING,
  event_ts TIMESTAMP,
  battery_temp FLOAT64,
  dtc_code STRING
)
CLUSTER BY vehicle_id
WITH CONNECTION \`asia-northeast3.biglake-gcs-conn\`
OPTIONS (
  file_format = 'PARQUET',
  table_format = 'ICEBERG',
  storage_uri = 'gs://knightmotives-datalake-curated/telemetry_iceberg/'
);"
```

* **Vertex AI 엔터프라이즈 3대 가드레일 (시험 최빈출)**:
  1. **Model Armor**: LLM 입력/출력 직전에 프롬프트 인젝션(Prompt Injection), 탈옥(Jailbreak), PII 유출, 악성 URL, 유해 콘텐츠를 API 레벨에서 일괄 차단·정화하는 독립 보안 게이트웨이.
  2. **Grounding with Google Search / Vertex AI Search**: 모델이 학습 시점 이후의 최신 정보나 사내 비공개 문서를 모를 때 실시간 검색 결과와 사내 RAG 문서를 인용(Citation)해 **환각(Hallucination)을 극적으로 억제**.
  3. **Vertex AI Evaluation & Model Monitoring**: 프로덕션 모델의 입력 피처 분포 변화(**Data Drift**)와 학습 대비 서빙 분포 괴리(**Training-Serving Skew**)를 감지해 Vertex AI Pipelines 재학습을 자동 트리거.

### 13.1 Domain 4 데이터 · AI · 사례 연구 시험 함정 6선

1. **BigQuery에서 `SELECT *`를 자주 날리는 분석 팀 때문에 월 스캔 비용이 폭증함**: → **Columnar 저장소이므로 필요한 컬럼만 명시** + 날짜/시간 컬럼 **Partitioning** (`require_partition_filter = true` 강제!) + 자주 필터링하는 컬럼 **Clustering** + 예측 가능한 대용량은 **BigQuery Editions (Slots)** + **BI Engine** 인메모리 캐시 적용!
2. **Dataflow 스트리밍 파이프라인에서 3시간 지연된 오프라인 센서 데이터가 집계에서 버려짐**: → **`withAllowedLateness()`** 기간 확장 + **`accumulatingFiredPanes()`** 설정!
3. **사내 수만 건의 PDF 매뉴얼 기반 RAG 챗봇을 최소 코드·최소 운영으로 빠르게 구축**: → 직접 GKE에 오픈소스 벡터 DB를 띄우기 전에 관리형 **Vertex AI Search / RAG Engine** 또는 **Vertex AI Vector Search** 우선 검토!
4. **Dataproc (Hadoop/Spark) 클러스터 비용을 70% 이상 줄이면서 데이터를 잃지 않는 법**: → 입력/출력 데이터를 HDFS가 아니라 **Cloud Storage(GCS)** 에 저장(스토리지-컴퓨트 분리)하고 작업 완료 즉시 클러스터 삭제 (**Ephemeral Dataproc Clusters** 또는 **Dataproc Serverless** + Secondary Worker에 **Spot VM** 사용)!
5. **Cloud Composer (Airflow)가 무거운 Spark 변환 작업까지 직접 파이썬 태스크로 돌리다가 OOM으로 죽음**: → Cloud Composer는 오직 **오케스트레이션(지휘자)** 용도! 실제 무거운 데이터 처리는 `DataflowCreatePythonJobOperator` 또는 `DataprocSubmitJobOperator`로 외부 서버리스 엔진에 위임해야 합니다.
6. **Vertex AI Feature Store의 목적**: → 학습(Offline Training Batch)과 실시간 추론(Online Low-Latency Serving) 시 피처 계산 로직이 달라져 발생하는 **Training-Serving Skew를 원천 제거**하고, 여러 ML 팀 간 검증된 피처를 중앙 재사용합니다.
---

## 14. 4대 기존 공식 사례 연구 ↔ 2025–2026 신규 사례 종합 아키텍처 비교 매트릭스

Google Cloud PCA 시험에서 분할 화면으로 주어지는 모든 사례 연구(Case Studies)는 결국 **"데이터 수집 · 트랜잭션 DB · 실시간/배치 분석 · AI/ML · 하이브리드 네트워크 · 보안/컴플라이언스"** 6개 축의 조합입니다. 아래 통합 매트릭스로 7개 사례 전체를 한눈에 비교해 보세요.

### 14.1 GCP PCA 공식 사례 연구 7종 아키텍처 총정리 표

| 사례 연구 | 핵심 비즈니스 도메인 | 트랜잭션 / 상태 DB | 실시간 스트리밍 & 분석 DW | 컴퓨트 & 네트워킹 핵심 | AI/ML & 보안 가드레일 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Mountkirk Games** | 글로벌 멀티플레이어 모바일 게임 | **Cloud Spanner** + **Memorystore** | Pub/Sub → Dataflow → Bigtable / BigQuery | **Multi-Region GKE (Agones)** + **Regional Passthrough NLB (UDP)** | BQML 치트/이탈 탐지 + Bit-Reversed PK |
| **TerramEarth** | 전 세계 2,000만 대 중장비 IoT | **Cloud Bigtable** (최신 센서) | Pub/Sub → Dataflow(`AllowedLateness`) → BigQuery | **Apigee** (딜러 API) + **Transfer Appliance** (250TB) | Vertex AI 예지 정비 + Row-Level Security |
| **Helicopter Racing League (HRL)** | 글로벌 실시간 레이싱 & AI 예측 | Firestore / Spanner | **Pub/Sub → Dataflow → BigQuery / BQML** | **Cloud Run** + **Media CDN / Cloud CDN** | Vertex AI 실시간 순위/추월 예측 + SLO/Error Budget |
| **EHR Healthcare** | 규제 의료 전자건강기록 (HIPAA) | Cloud SQL / AlloyDB / Spanner | BigQuery (De-identified) | **Shared VPC + Dedicated Interconnect + GKE Private** | **Cloud DLP + VPC-SC + CMEK/EKM + Access Approval** |
| **Altostrat Media** *(2025–2026)* | 글로벌 4K/8K 스트리밍 & 아카이브 | Cloud SQL / Firestore | GCS(Autoclass) + Transcoder API + BigQuery | **Media CDN** + Global ALB + Cloud Armor | **Vertex AI Multimodal RAG + Vector Search + Signed Cookies** |
| **Cymbal Retail** *(2025–2026)* | 옴니채널 글로벌 리테일 & 쇼핑 AI | **Cloud Spanner** + **Memorystore** | Pub/Sub → BigQuery (**BigLake**) | **GKE Autopilot (Gateway API)** + Apigee | **Vertex AI Agent Builder / Grounding + Model Armor + PCI-DSS VPC-SC** |
| **KnightMotives Automotive** *(2025–2026)* | 커넥티드 카 IoT · OTA · 음성 AI | **Cloud Bigtable** + Spanner | Pub/Sub → Dataflow(`Late Data`) → **BigQuery Iceberg** | **Media CDN (OTA)** + **Cloud Interconnect** + GKE | **Vertex AI Pipelines + Feature Store + Model Monitoring** |

### 14.2 GCP PCA 시험 직전 10초 의사결정 치트시트 (키워드 → 정답 매핑)

* *"전 세계 동시 쓰기 RDBMS + 강한 일관성 + 99.999% SLA"* → **Cloud Spanner**
* *"단일 리전 PostgreSQL + 초고속 HTAP 분석 + 유지보수 다운타임 60초 미만"* → **AlloyDB for PostgreSQL**
* *"초당 수백만 시계열/IoT 쓰기 + 1~6ms 지연 + SQL 불필요"* → **Cloud Bigtable**
* *"Apache Beam 단일 코드로 배치+스트리밍 처리 + 지연 데이터(Late Data) 재계산"* → **Cloud Dataflow**
* *"데이터를 복사/이동하지 않고 GCS/S3 위 Parquet/Iceberg 오픈 포맷을 BigQuery로 직접 거버넌스 쿼리"* → **BigQuery BigLake**
* *"Google 지원 엔지니어의 접근까지 고객이 사전 승인하고 로그로 감사"* → **Access Approval + Access Transparency**
* *"내부자 IAM 권한 탈취 시에도 외부 프로젝트로 데이터 추출 원천 차단"* → **VPC Service Controls (VPC-SC)**
