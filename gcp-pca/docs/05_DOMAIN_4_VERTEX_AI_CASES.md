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
