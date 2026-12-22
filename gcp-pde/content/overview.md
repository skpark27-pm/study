# Google Cloud Professional Data Engineer (GCP PDE) 종합 학습 가이드

> **자격증 포지션**: Google Cloud 기반 대규모 데이터 수집·변환·저장·거버넌스·분석 및 머신러닝 파이프라인을 설계·구축·운영·최적화하는 **Google Cloud 최고 권위 데이터 엔지니어링 전문가 자격증**입니다. 단순 서비스 기능 암기가 아니라, 지연 시간(Latency)·일관성(Consistency)·비용(FinOps)·보안/거버넌스(DLP/Dataplex/IAM) 트레이드오프를 고려한 **아키텍처 의사결정** 능력을 검증합니다.

---

## 1. 시험 개요 및 출제 구조 (Exam Blueprint)

| 항목 | 세부 내용 |
| :--- | :--- |
| **시험명** | Google Cloud Certified — Professional Data Engineer |
| **문항 수 / 시험 시간** | **50~60문항** (본 포털 공식 모의고사는 **60문항 / 120분** 기준) |
| **합격 기준** | **70% 이상 수준** (Google Cloud Scaled Score 비공개, 안전권 75~80% 목표) |
| **문항 유형** | 시나리오 기반 객관식(단일 선택 · 복수 선택) — 실무 제약 조건 속 최적 아키텍처 판별 |
| **권장 선수 경험** | GCP 데이터 서비스 1년 이상 실무, SQL/Python/Spark/Beam 파이프라인 설계 경험 |
| **시험 언어** | 영어 / 한국어 (중요 용어·서비스명은 영문 병기 숙지 필수) |

### 4대 출제 도메인 및 CBT 문항 배분 (총 2,000문항 풀)

| 도메인 | 공식 출제 비중 | 포털 CBT 문항 수 | 핵심 출제 서비스 및 평가 역량 |
| :--- | :---: | :---: | :--- |
| **D1. 데이터 처리 시스템 설계**<br>*(Designing Data Processing Systems)* | **22%** | **440문항** | 스토리지/DB 선택 매트릭스(BigQuery·GCS·Bigtable·Spanner·Cloud SQL·Firestore), 스키마/비정규화(`STRUCT`/`ARRAY`, Interleaved Table), 마이그레이션(STS·Transfer Appliance·DMS·Datastream), VPC-SC·HA/DR·Slot FinOps |
| **D2. 데이터 수집 · 스트리밍 처리**<br>*(Ingesting and Processing Data)* | **25%** | **500문항** | Pub/Sub(At-Least-Once, Exactly-Once, Ordering Key, Dead-Letter Topic, Snapshot/Seek), Dataflow/Apache Beam(Window, Watermark, Trigger, Allowed Lateness, Hot Key Fanout), Dataproc(Ephemeral+GCS, Serverless), Data Fusion, Dataform, Datastream CDC |
| **D3. 데이터 저장 · 최적화**<br>*(Storing the Data)* | **20%** | **400문항** | BigQuery 파티셔닝·클러스터링·Physical/Logical 과금·BigLake·BI Engine·`INFORMATION_SCHEMA`·Time Travel, Cloud Bigtable Row-Key 설계·Hotspotting 방지·Key Visualizer·App Profile, GCS 클래스·Autoclass·Small Files Compaction, Spanner Stale Read & Change Streams |
| **D4. 거버넌스 · 보안 · 분석/ML**<br>*(Preparing, Maintaining, and Governing Data)* | **33%** | **660문항** | Dataplex Universal Catalog(Lake/Zone/Asset)·Auto Data Quality·Data Lineage·Analytics Hub, Cloud DLP(SDP) 비식별화/FPE 토큰화, Policy Tags·Row Access Policy·Authorized Views·CMEK·Audit Logs, Cloud Composer(Airflow)·Cloud Monitoring Lag, BigQuery ML(`TRANSFORM`)·Vertex AI Feature Store/Pipelines/GenAI |

> **전략적 학습 포인트**: **Domain 4(33%)**와 **Domain 2(25%)** 두 개 영역만으로 전체 시험의 **58%**를 차지합니다. 특히 최신 개정 시험에서는 **Dataplex 거버넌스 · Cloud DLP 비식별화 · Row/Column 세밀한 보안 · Dataform/Datastream · BigQuery Editions/BigLake · BQML + Vertex AI 통합** 비중이 크게 높아졌으므로 집중 학습이 필수입니다.

---

## 2. GCP PDE 엔드-투-엔드 아키텍처 조감도

### (1) 스트리밍 수집 · 처리 · 레이크하우스 아키텍처 (D1 · D2)

![GCP PDE Streaming Ingestion, Processing & Lakehouse Architecture](./images/01_gcp_pde_streaming_lakehouse.svg)

위 도해는 원천 시스템에서 서빙 계층까지 이어지는 GCP 데이터 파이프라인의 표준 흐름을 보여줍니다.

1. **수집 계층 (Sources & Ingest)**: 실시간 이벤트는 **Pub/Sub**으로, 운영 DB 변경분(OLTP Binlog/WAL/Redo)은 서버리스 CDC인 **Datastream**으로, 대용량 온프렘·멀티클라우드 배치 파일은 **Storage Transfer Service** 또는 오프라인 물리 장비 **Transfer Appliance**로 유입됩니다.
2. **변환 계층 (Stream & Batch)**: 통합 스트림/배치 및 이벤트 타임 윈도우 처리는 **Dataflow(Apache Beam)**가 담당하며, 기존 Spark/Hadoop 잡은 **Dataproc Serverless** 또는 GCS 분리형 **Ephemeral 클러스터**로 실행합니다. 노코드 시각적 ETL은 **Cloud Data Fusion**, BigQuery 내부 SQL 기반 ELT 및 Git CI/CD는 **Dataform**이 맡습니다.
3. **레이크하우스 저장 계층 (Lakehouse Store)**: 비정형·오픈 포맷(Apache Iceberg/Parquet)은 **Cloud Storage + BigLake**로 통합하고, 페타바이트급 OLAP 분석은 **BigQuery**, 초저지연(ms) 시계열/IoT NoSQL은 **Cloud Bigtable**, 글로벌 다중 리전 ACID 트랜잭션은 **Cloud Spanner**를 배치합니다.
4. **서빙 및 공유 계층 (Serving & BI)**: **BI Engine** 인메모리 가속과 **Looker/Looker Studio**로 대시보드를 서빙하고, AWS S3·Azure Blob은 **BigQuery Omni**로 제자리 분석하며, 부서·파트너 간 Zero-Copy 공유는 **Analytics Hub**로 구현합니다.

### (2) 스토리지 튜닝 · 거버넌스 · 오케스트레이션 · ML 아키텍처 (D3 · D4)

![GCP PDE Storage Optimization, Governance, Orchestration & ML Architecture](./images/02_gcp_pde_storage_governance_ml.svg)

두 번째 도해는 운영 효율화·보안·자동화·AI/ML 파이프라인의 결합 구조를 정리한 것입니다.

1. **스토리지 최적화 (Storage Tuning)**: BigQuery는 **Partitioning + Clustering**으로 스캔 바이트를 최소화하고 **Editions(Autoscaling 슬롯)**로 비용을 제어합니다. Bigtable은 **Reverse Timestamp / Salting Row Key**로 핫스팟을 제거하며, GCS는 **Storage Class & Lifecycle(또는 Autoclass)**로 콜드 비용을 절감합니다.
2. **보안 및 거버넌스 (Security & Governance)**: **Dataplex Universal Catalog**로 물리 이동 없이 Lake/Zone/Asset 메타데이터·품질·계보(Lineage)를 통합 관리하고, **Cloud DLP(SDP)**로 PII를 탐지·마스킹·FPE 토큰화합니다. 테이블 내부에서는 **Policy Tags(열 보안)**, **Row-Level Access Policies(행 보안)**, **Authorized Views**로 최소 권한을 강제합니다.
3. **오케스트레이션 및 관측성 (Orchestration & Ops)**: 복잡한 DAG 의존성과 백필(Backfill)은 **Cloud Composer(관리형 Airflow)**가, 경량 API 연쇄 호출은 **Cloud Workflows**가 처리합니다. **Cloud Monitoring**으로 Pub/Sub `oldest_unacked_message_age`와 Dataflow `data_watermark_age`를 감시하고, **Data Access Audit Logs + KMS CMEK**로 규제 감사를 충족합니다.
4. **분석 및 ML 통합 (Analytics & ML)**: 정형 데이터 ML은 데이터 이동 없이 **BigQuery ML(BQML)**의 `TRANSFORM` 절로 학습-서빙 편향을 막고 **Vertex AI Model Registry**와 연동합니다. 초저지연 온라인 피처는 **Vertex AI Feature Store**, MLOps 자동화는 **Vertex AI Pipelines**, LLM/RAG는 **`ML.GENERATE_TEXT` / `VECTOR_SEARCH`**로 구축합니다.

---

## 3. 4주 완성 전략 학습 로드맵

| 주차 | 집중 도메인 | 핵심 학습 목표 및 실습 체크리스트 | 목표 CBT 점수 |
| :---: | :--- | :--- | :---: |
| **1주차** | **D1. 시스템 설계 (22%)** | • BigQuery / GCS / Bigtable / Spanner / Cloud SQL / AlloyDB / Firestore / Memorystore 결정 트리 완벽 숙지<br>• BigQuery `STRUCT`/`ARRAY` 비정규화 vs Spanner `INTERLEAVE IN PARENT` 비교<br>• 마이그레이션 도구 선택 (STS vs `gcloud storage` vs Transfer Appliance, DMS vs Datastream) | D1 모의고사 **75%+** |
| **2주차** | **D2. 수집 · 스트리밍 (25%)** | • Pub/Sub At-Least-Once, Exactly-Once Delivery, Ordering Key(HOL Blocking), DLT, Snapshot/Seek<br>• Apache Beam / Dataflow Event Time, Watermark, Fixed/Sliding/Session Window, Trigger, `allowedLateness`, Side Output<br>• Dataproc Ephemeral+GCS vs Serverless, Data Fusion vs Dataform, BigQuery Load Job vs Storage Write API | D2 모의고사 **75%+** |
| **3주차** | **D3. 저장 · 최적화 (20%)** | • BigQuery Partitioning(시간/수집/정수범위) + Clustering(최대 4컬럼), Pruning 함정(`SELECT *`, `LIMIT`, 함수 래핑)<br>• BigQuery Physical vs Logical 과금, Long-Term Storage(90일), BigLake, Materialized View, Time Travel<br>• Bigtable Row Key 설계(Reverse TS, Salting) & Key Visualizer, GCS Lifecycle/Autoclass, Spanner Stale Read | D3 모의고사 **78%+** |
| **4주차** | **D4. 거버넌스 · ML (33%) & 실전 모의고사** | • Dataplex Lake/Zone/Asset, Auto Data Quality, Data Lineage, Analytics Hub<br>• Cloud DLP 마스킹 vs FPE 토큰화, Policy Tags(Dynamic Masking), Row Access Policy, Authorized Views, CMEK, VPC-SC<br>• Cloud Composer 모범 사례(`logical_date` 멱등성, Deferrable, XCom), BQML `TRANSFORM` & Vertex AI 연동<br>• **60문항 120분 공식 실전 CBT 3회 이상 반복 + 오답 노트** | 종합 모의고사 **80%+** |

---

## 4. GCP PDE 시험 최빈출 Top 10 함정 (Exam Traps)

실전 시험에서 오답으로 가장 자주 유도하는 10가지 함정 패턴을 미리 숙지하세요.

| 순위 | 함정 패턴 (안티패턴) | 시험 정답 (Best Practice) |
| :---: | :--- | :--- |
| **1** | **Bigtable / Spanner 순차 증가 Key (`AUTO_INCREMENT` 또는 정방향 Timestamp 선두)** | 마지막 노드(태블릿/Split)에 모든 쓰기가 몰리는 **Hotspotting** 유발! **Reverse Timestamp, Reverse Domain, Hash Prefix(Salting), UUIDv4, Bit-Reversed Sequence** 적용 |
| **2** | **`SELECT * FROM table LIMIT 10`으로 BigQuery 비용이 줄어든다고 착각** | BigQuery는 **열기반(Columnar)** 스토리지이므로 `LIMIT`은 비용을 전혀 줄이지 못함! 필요한 컬럼만 명시하거나 무료 **Preview** 및 **파티션 필터** 사용 |
| **3** | **WHERE 절에 `DATE(timestamp_col) = '2026-12-22'`처럼 파티션 컬럼에 함수 적용** | 파티션 컬럼을 함수로 감싸면 **Partition Pruning이 무력화**되어 풀 스캔 발생! 범위 조건(`timestamp_col >= '2026-12-22' AND timestamp_col < '2026-12-23'`) 사용 |
| **4** | **Pub/Sub 단독으로 중복 없는 1회 처리 보장 가정** | Pub/Sub 기본은 **At-Least-Once**! 중복 제거는 **Pub/Sub Exactly-Once Delivery + Dataflow ID 기반 Deduplication + 멱등 싱크(MERGE)** 조합으로 해결 |
| **5** | **늦게 도착한 모바일/IoT 데이터를 Processing Time 윈도우로 집계** | 재처리나 네트워크 지연 시 통계가 왜곡됨! **Event Time + Watermark + `allowedLateness` + Side Output**으로 지연 데이터 정합성 확보 |
| **6** | **Dataproc 클러스터를 상시 유지하거나 HDFS에 원천 데이터 영구 저장** | **Compute-Storage 분리**: 데이터는 **Cloud Storage(`gs://`)**에 저장하고, Composer로 **Ephemeral 클러스터**를 작업 시 생성-삭제하거나 **Dataproc Serverless** 사용 |
| **7** | **운영 DB 컷오버(DMS)와 실시간 분석 CDC(Datastream) 혼동** | Cloud SQL/AlloyDB로 서비스 DB 자체를 이전할 때는 **DMS**, 운영 DB 변경분을 BigQuery/GCS로 실시간 복제해 분석할 때는 **Datastream** |
| **8** | **민감 컬럼 가리려고 부서별 사본 테이블을 복제하거나 원본 테이블 권한을 줌** | **Column-Level Security(Policy Tags + Dynamic Data Masking)**, **Row-Level Access Policy**, 또는 원본 미노출 **Authorized View** 사용 |
| **9** | **Cloud DLP에서 조인이 필요한 키 컬럼을 단방향 마스킹(`***`) 처리** | 동일 값 조인이나 원본 복원이 필요하면 일방향 마스킹이 아니라 **Format-Preserving Encryption(FPE) / CryptoDeterministic 토큰화** 사용 |
| **10** | **BQML 학습 전 외부 SQL 뷰에서 수동 정규화해 추론 시 Skew 발생** | **`CREATE MODEL` 내부 `TRANSFORM()` 절**에 `ML.STANDARD_SCALER`, `ML.QUANTILE_BUCKETIZE` 등을 내장해 학습 통계를 모델과 함께 저장 |

---

## 5. 핵심 의사결정 요약 치트시트

- **서버리스 우선 원칙 (Google Recommended)**: 관리형 서버리스 옵션이 요구사항(SLA, 비용, 커스텀 제약)을 만족하면 항상 우선 선택합니다. *(예: Dataflow > 수동 Beam on GCE, Dataproc Serverless/Ephemeral > 상시 Dataproc, BigQuery > 자체 Hadoop Hive, Datastream > 자체 Debezium on GCE)*
- **데이터 이동 최소화 (Zero-Copy / In-Place)**: 분석·ML을 위해 데이터를 불필요하게 복사하지 않습니다. *(예: BigQuery ML로 SQL 내 학습, BigQuery Omni로 S3/Azure 직접 쿼리, Analytics Hub로 Zero-Copy 공유, BigLake로 GCS 오픈 포맷 통합 제어)*
- **단일 지표 과신 금지**: "가장 싸다(Archive)"나 "가장 빠르다(Memorystore/Spanner)"만으로 고르지 말고 **접근 빈도(Retrieval/Early Deletion Fee), 일관성(Strong vs Eventual), 쿼리 패턴(SQL Join vs Key Range)**을 반드시 함께 검증하세요.
