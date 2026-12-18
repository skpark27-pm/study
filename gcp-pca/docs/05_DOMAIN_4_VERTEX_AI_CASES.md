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
