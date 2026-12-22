# Domain 4: 거버넌스 · 보안 · 분석/ML (Preparing, Maintaining, and Governing Data — 33%)

> **도메인 핵심**: **전체 시험의 33%(최대 비중)**를 차지하는 핵심 영역입니다. **Dataplex** 데이터 메시 거버넌스, **Cloud DLP(SDP)** PII 보호, BigQuery **열/행 수준 보안 & Authorized Views**, **Cloud Composer(Airflow)** 오케스트레이션 및 **Cloud Monitoring** 관측성, **BigQuery ML(BQML)**과 **Vertex AI** 통합 파이프라인까지 엔터프라이즈 운영 역량을 총망라해 평가합니다. (공식 시험 비중 **33%** / CBT **660문항**)

---

## 1. Dataplex 거버넌스 · 데이터 품질 · 데이터 계보 (Data Mesh)

과거에는 전사 거버넌스를 위해 모든 부서 데이터를 단일 중앙 프로젝트/버킷으로 물리 복사했습니다. **Dataplex Universal Catalog**는 데이터를 **물리적으로 이동·복제하지 않고** 분산된 BigQuery 데이터셋과 Cloud Storage 버킷을 논리적 계층으로 묶어 중앙에서 보안·품질·메타데이터·계보를 일괄 통제합니다.

### 1.1 Dataplex 논리 계층 구조: Lake → Zone → Asset

| 계층 | 역할 및 의미 | 시험 출제 포인트 |
| :--- | :--- | :--- |
| **Lake (레이크)** | 전사 도메인(예: Sales, Finance, Risk)을 대표하는 논리적 거버넌스 경계 | 여러 GCP 프로젝트에 흩어진 GCS 버킷과 BigQuery 데이터셋을 단일 Lake 아래 통합 |
| **Zone (존)** | 레이크 내부의 데이터 성숙도·보안 등급 구분:<br>1) **Raw Zone**: 원시 비정형/반정형 데이터(유연한 스키마, 데이터 과학자 탐색)<br>2) **Curated Zone**: 정제·품질 검증 완료(Parquet/Avro/BigQuery 엄격한 스키마, 전사 BI 서빙) | Raw → Curated 승격 시 자동 스키마 추론 및 품질 게이트 적용, Zone 단위 IAM 권한 일괄 상속 |
| **Asset (에셋)** | 실제 물리 저장소 리소스 매핑 (Cloud Storage 버킷 또는 BigQuery 데이터셋) | Dataplex가 GCS 에셋을 자동 스캔(Discovery)해 **BigQuery External/BigLake 테이블 및 Dataplex Catalog 메타데이터로 자동 등록** |

### 1.2 Auto Data Quality · Data Profiling · Data Lineage

1. **Data Profiling & Auto Data Quality**:
   - **Data Profiling**: 테이블을 스캔해 NULL 비율, 고유값 수, 평균·표준편차, 최빈값 분포를 자동 통계화하고 권장 품질 규칙을 제안합니다.
   - **Auto Data Quality**: 선언적 YAML 또는 SQL Assertion 규칙(예: `completeness >= 0.99`, `uniqueness(order_id) == 1.0`, `age BETWEEN 0 AND 120`)을 예약 실행하거나 Cloud Composer 파이프라인 품질 게이트로 연동합니다.
   - **모범 사례**: 단순 경고 메일만 보내지 않고, 스캔 실패 시 Curated Zone 적재나 ML 재학습 태스크를 **즉시 중단(Fail-Fast)**해 불량 데이터 전파를 차단해야 합니다.
2. **Data Lineage (데이터 계보 추적)**:
   - BigQuery(DDL/DML/Copy), Cloud Data Fusion, Cloud Composer, Dataproc(Spark OpenLineage)을 거치며 테이블이 어떻게 생성·조인·변환되었는지 시각적 방향 그래프로 자동 기록합니다.
   - 커스텀 외부 ETL/Python 잡의 계보까지 연결하려면 표준 **OpenLineage** 이벤트를 Dataplex Data Lineage API로 발행하면 전체 엔드-투-엔드 그래프가 끊기지 않습니다.
   - **활용**: 원천 테이블 컬럼 삭제·변경 전 다운스트림 영향도(Impact Analysis) 파악 및 금융/의료 규제 감사 시 지표 산출 근거 증명.
3. **Business Glossary & Aspects (구 Tag Templates)**:
   - 기술적 컬럼명(`cust_ltv_amt_v2`)에 표준 비즈니스 용어 정의와 데이터 소유자(Data Steward), 민감도 태그(PII, Confidential)를 연결해 사내 전 직원이 통합 검색할 수 있게 합니다.

```yaml
# Dataplex Auto Data Quality 선언적 품질 규칙 예시
rules:
  - nonNullExpectation: {}
    column: order_id
    dimension: COMPLETENESS
  - uniquenessExpectation: {}
    column: order_id
    dimension: UNIQUENESS
  - rangeExpectation:
      minValue: "0"
      maxValue: "100000000"
    column: amount
    dimension: VALIDITY
    threshold: 0.999
```

### 1.3 Analytics Hub & Cloud Asset Inventory

- **Analytics Hub**: 데이터셋이나 BQML 모델을 타 부서 또는 외부 협력사 프로젝트로 **물리 복사(Copy)와 Egress 비용 없이** 구독형 Exchange(Listing)로 배포합니다.
  - 게시자(Publisher)가 원본 권한과 **Data Clean Room** 규칙(직접 `SELECT *` 차단, 최소 K명 이상 집계만 허용)을 통제하고, 구독자(Subscriber)는 자신의 프로젝트 슬롯으로 쿼리 비용만 부담합니다.
- **Cloud Asset Inventory**: 조직/폴더 내 모든 GCP 리소스와 IAM 정책의 현재 스냅샷 및 변경 이력을 검색·감사할 때 사용합니다.

---

## 2. 데이터 보안 · 프라이버시 · Cloud DLP(SDP)

### 2.1 Cloud DLP (Sensitive Data Protection, SDP) 탐지 및 비식별화

Cloud DLP(현재 Sensitive Data Protection)는 GCS, BigQuery, Datastore, 실시간 스트리밍 페이로드 내의 **PII(개인식별정보: 신용카드, 주민등록번호, 이메일, 여권번호 등 150+ InfoTypes)**를 자동 식별하고 변환(De-identification)합니다.

| 비식별화 기법 | 변환 예시 (`1234-5678-9012-3456`) | 원본 복구 가능? | 동일 값 조인(JOIN) 가능? | 시험 선택 기준 (Best For) |
| :--- | :--- | :---: | :---: | :--- |
| **Redaction / Masking** | `****-****-****-3456` 또는 `[REDACTED]` | ❌ 불가 | ❌ 불가 | 고객센터 화면 표시, 단순 로그 마스킹, 통계 요약 |
| **Cryptographic Hash (SHA-256)** | `a94a8fe5ccb19ba6...` | ❌ 불가 | ✅ 가능 (단일 방향) | 복호화 불필요하나 사용자별 고유 식별·조인은 유지해야 할 때 (Salt/HMAC 권장) |
| **Format-Preserving Encryption (FPE / CryptoDeterministic)** | `8492-1044-7721-9930` (16자리 숫자 형식 유지!) | ✅ 가능 (KMS 키 보유 시) | ✅ **가능** (결정론적 동일 입력→동일 출력) | **기존 스키마/자리수 검증 유지 + 조인 가능 + 권한 시스템의 복호화 필요 시 (시험 최빈출!)** |
| **Bucketing / K-Anonymity / Generalization** | `age: 34` → `30-39`, `zip: 06236` → `062**` | ❌ 불가 | 제한적 (범주 단위) | 재식별(Re-identification) 위험을 수학적으로(K-익명성, L-다양성) 낮춘 외부 연구 데이터 공개 |

- **아키텍처 연동 및 비용 최적화 패턴**:
  - **수집 단계 마스킹**: Pub/Sub → **Dataflow(DLP Inspect/De-identify API 호출)** → 비식별화된 안전한 데이터를 BigQuery에 적재. *(단, Dataflow에서 레코드마다 DLP API를 1건씩 동기 호출하면 API 지연/비용이 급증하므로, `FinishBundle` 또는 일정 배치 크기 500KB 이하로 묶어서 일괄 호출해야 합니다!)*
  - **사후 프로파일링**: 이미 저장된 BigQuery/GCS 전체 테이블을 주기적으로 **DLP Discovery** 프로파일링하여 새로 유입된 미분류 PII 컬럼 자동 탐지 및 Dataplex Policy Tag 자동 부착.
  - **Re-identification Risk Analysis**: K-Anonymity(최소 K명 이상 동일한 준식별자 조합 보장)와 L-Diversity(민감 속성의 다양성 보장)를 계산해 통계 데이터 외부 공개 전 재식별 위험을 정량 평가합니다.

### 2.2 BigQuery 세밀한 접근 제어 (Column · Row · Authorized View)

동일한 데이터를 부서·직급별로 다르게 보여주기 위해 **테이블을 사본 복제하는 것은 대표적인 안티패턴**입니다. 아래 3가지 네이티브 제어 메커니즘을 정확히 구분해야 합니다.

| 보안 계층 | 구현 방식 | 핵심 권한 (IAM Role) | 언제 쓰는가? |
| :--- | :--- | :--- | :--- |
| **1. 열 수준 보안**<br>*(Column-Level Security)* | Dataplex Taxonomy & **Policy Tag**를 민감 컬럼(`ssn`, `salary`)에 부착 | • **Fine-Grained Reader**: 원본 평문 조회<br>• **Masked Reader**: Dynamic Data Masking(SHA256/Last4/Nullify) 조회<br>• 미부여 시: 해당 컬럼 SELECT 시 에러 차단 | 동일 테이블 내 **특정 민감 컬럼만** 직무별로 숨기거나 동적 마스킹할 때 |
| **2. 행 수준 보안**<br>*(Row-Level Access Policy)* | 테이블에 `CREATE ROW ACCESS POLICY` DDL 선언 (`FILTER USING (region = 'KR')`) | 정책 `GRANT TO ("group:kr-analysts@...")` + 일반 `bigquery.dataViewer` | 멀티테넌트/지역별 테이블에서 **사용자 그룹별로 보이는 행(Row)을 자동 필터링**할 때 |
| **3. 승인된 뷰 / 데이터셋**<br>*(Authorized Views / Datasets)* | 원본 데이터셋(`raw_ds`)과 분리된 공유 데이터셋(`shared_ds`)에 뷰 생성 후, 뷰를 `raw_ds`에 Authorized 등록 | 사용자는 `shared_ds`에만 `bigquery.dataViewer` 보유 (`raw_ds` 권한 없음!) | **원본 테이블 직접 접근을 전면 차단**하고, 사전 집계·조인·컬럼 필터링된 큐레이팅 뷰만 노출할 때 |

```sql
-- 1) BigQuery Row-Level Access Policy 예시: 한국 분석가 그룹은 KR 행만 조회 가능
CREATE OR REPLACE ROW ACCESS POLICY kr_region_filter
ON `project.sales.transactions`
GRANT TO ("group:kr-analysts@company.com")
FILTER USING (region = 'KR');

-- 2) 관리자 그룹은 모든 행 조회 허용 (주의: 1개라도 Row Policy가 생기면 나머지 사용자는 기본 0행 반환!)
CREATE OR REPLACE ROW ACCESS POLICY all_region_admin
ON `project.sales.transactions`
GRANT TO ("group:data-admins@company.com")
FILTER USING (TRUE);
```

> **Row-Level Access Policy 시험 함정**: 테이블에 첫 번째 Row Access Policy를 생성하는 순간, 명시적으로 정책에 `GRANT TO` 되지 않은 기존 `dataViewer` 사용자들은 **모든 행이 차단(0행 반환)**됩니다! 따라서 전사 관리자나 ETL 파이프라인 서비스 계정에도 `FILTER USING (TRUE)` 정책을 반드시 함께 추가해야 합니다.

### 2.3 BigQuery 핵심 IAM 역할 구분 & 암호화(CMEK) · 감사 로그(Audit Logs)

시험에서 최소 권한 원칙(Least Privilege) 문제로 자주 출제되는 IAM 역할 조합입니다.

| IAM Role | 핵심 권한 | 시험 단골 구분 포인트 |
| :--- | :--- | :--- |
| **`roles/bigquery.dataViewer`** | 데이터셋/테이블 내용 읽기 | 읽기만 가능, **자체 쿼리 실행(Job 생성) 불가**! |
| **`roles/bigquery.jobUser`** | 프로젝트 내 쿼리/로드 Job 실행 및 비용 청구 | **타 프로젝트 데이터셋(`dataViewer` 보유)을 쿼리할 때 본인 프로젝트에 `jobUser` 부여** (컴퓨팅 비용 분리 청구!) |
| **`roles/bigquery.user`** | `jobUser` + 본인 데이터셋 생성 권한 | `dataViewer`가 없으면 타인의 기존 데이터셋을 자동으로 읽지는 못함 |
| **`roles/bigquery.dataEditor`** | 테이블 데이터 쓰기/수정/삭제 (데이터셋 삭제 불가) | ETL 파이프라인 서비스 계정에 최소 권한 부여 시 적합 (`admin` 대신 사용) |
| **`roles/datacatalog.categoryFineGrainedReader`** | Policy Tag로 보호된 민감 컬럼 평문 조회 | 특정 Policy Tag 노드에만 제한적으로 바인딩 |

- **암호화 3단계**:
  - **Google-managed (기본값)**: 자동 저장 시 암호화(AES-256) 및 키 순환, 추가 설정 불필요.
  - **CMEK (Customer-Managed Encryption Keys)**: **Cloud KMS**(또는 Cloud HSM/External Key Manager)에 고객이 생성한 키를 BigQuery/GCS/Bigtable/Pub/Sub/Composer에 연결. 규제상 키 순환 주기 통제나 **키 비활성화/폐기(Revoke)를 통한 데이터 즉시 접근 차단**이 필요할 때 필수.
  - **CSEK (Customer-Supplied Encryption Keys)**: 주로 GCS/GCE에서 API 호출마다 고객이 직접 256비트 키를 전송(GCP가 키를 보관하지 않음).
- **Cloud Audit Logs 구분**:
  - **Admin Activity Logs**: 리소스 생성/삭제/권한 변경 기록 — **항상 기본 활성화(무료)**.
  - **Data Access Logs (`DATA_READ`, `DATA_WRITE`)**: 누가 어떤 테이블을 `SELECT` 했고 어떤 GCS 객체를 다운로드했는지 기록 — **기본 비활성화**(BigQuery/GCS 등 데이터 볼륨이 크므로 명시적 활성화 필요). 감사 증적을 장기 보관하려면 **Cloud Logging Sink**로 전용 감사 BigQuery 데이터셋 또는 Lock(Retention Policy)이 걸린 GCS 버킷으로 내보냅니다.

---

## 3. 오케스트레이션(Cloud Composer) · 모니터링 · DataOps

### 3.1 오케스트레이션 도구 4자 비교

| 도구 | 아키텍처 기반 | 적합한 워크로드 | 비용 및 운영 특징 |
| :--- | :--- | :--- | :--- |
| **Cloud Composer 2/3** | 관리형 **Apache Airflow** (GKE 기반 자동 확장) | 다중 시스템(GCS→Dataproc→BigQuery→Vertex AI) 간 **복잡한 DAG 의존성, 센서 대기, 백필(Backfill), 재시도** | 상시 환경 비용 존재 (Composer 2/3는 워커 오토스케일링 지원) |
| **Cloud Workflows** | 서버리스 상태 머신 (YAML/JSON) | **API/Cloud Run/Cloud Functions 순차·분기 호출**, 장시간 비동기 대기(콜백), 초경량 이벤트 오케스트레이션 | **실행 스텝당 종량제**(대기 시간 비용 거의 없음, Airflow 대비 극도로 저렴) |
| **Dataform** | BigQuery 내장 SQLX ELT | **BigQuery 테이블 간 SQL 변환 DAG**, 품질 Assertion, Git 버전 관리 | **오케스트레이션 자체 무료** (BigQuery 실행 비용만 청구) |
| **BigQuery Scheduled Queries** | BigQuery 기본 스케줄러 | 외부 의존성 없는 **단일/단순 주기 SQL 쿼리** 반복 실행 | 완전 무료(쿼리 비용만 발생), 복잡한 태스크 분기 불가 |

### 3.2 Cloud Composer 2/3 실전 아키텍처 및 모범 사례

시험에서 Composer 장애 트러블슈팅 또는 DAG 설계 최적화 시 다음 5가지 원칙이 정답으로 출제됩니다.

1. **시간 기반 멱등성 (Idempotency with `{{ ds }}` / `logical_date`)**:
   - DAG 코드 안에서 `datetime.now()`를 사용하면 과거 날짜 백필(Backfill) 시 오늘 날짜 데이터가 덮어써집니다. 반드시 Airflow 실행 컨텍스트 변수인 **`{{ ds }}` (`logical_date`)** 를 사용해 `WRITE_TRUNCATE` 파티션 덮어쓰기(`table$20261222`)로 **언제 몇 번 재실행해도 동일한 결과**가 나오게 설계해야 합니다.
2. **Deferrable Operators (`deferrable=True`) & Reschedule 모드**:
   - `GCSObjectExistenceSensor`에서 기본 `poke` 모드를 쓰면 파일이 도착할 때까지 워커 슬롯 1개를 계속 점유해 **워커 고갈(Deadlock)**이 일어납니다. **`deferrable=True`**(Triggerer 활용) 또는 `mode="reschedule"`을 설정해 대기 중에는 워커 슬롯을 반환해야 합니다.
3. **XCom 용량 제한 준수**:
   - XCom은 Airflow 메타데이터 DB(Cloud SQL)에 저장되므로 수 KB 수준의 상태값·GCS 파일 경로·Job ID만 전달해야 합니다. 실제 대용량 DataFrame이나 CSV 데이터를 XCom으로 넘기면 스케줄러/DB 장애를 유발합니다.
4. **Top-Level Code 금지 & Secret Manager 통합**:
   - Airflow 스케줄러는 매 몇 초마다 모든 DAG `.py` 파일을 파싱합니다. DAG 파일 최상단(태스크 함수 밖)에 `bigquery.Client().query(...)` 같은 무거운 외부 API/DB 호출을 두면 스케줄러 CPU가 포화되어 전체 오케스트레이션이 마비됩니다!
   - DB 비밀번호나 API 키는 Airflow Variable 평문 대신 **Google Cloud Secret Manager 백엔드**로 연동해 안전하게 관리합니다.
5. **Private IP Composer & Dynamic Task Mapping (`expand()`)**:
   - 보안 규제가 엄격한 환경에서는 **Private IP Composer 2/3** 환경을 구성해 VPC Peering/PSC로 내부망에만 연결하고, 런타임에 GCS 파일 개수만큼 병렬 태스크를 생성할 때는 `expand()`(Dynamic Task Mapping)를 사용합니다.

### 3.3 스트리밍 & 배치 Observability (Cloud Monitoring 핵심 지표)

| 파이프라인 계층 | 핵심 SLI/메트릭 이름 | 이상 징후 해석 및 트러블슈팅 조치 |
| :--- | :--- | :--- |
| **Cloud Pub/Sub** | `subscription/oldest_unacked_message_age`<br>`subscription/num_undelivered_messages` | **수치 급증** → 구독자(Dataflow) 처리 속도 부족, 최대 워커 수(`max_num_workers`) 도달, 또는 **Poison Pill 메시지 무한 재시도(DLT 미설정)** 점검 |
| **Dataflow** | `job/system_lag` (최대 처리 지연)<br>`job/data_watermark_age` (워터마크 나이) | **Watermark 정체 + 워커 CPU 낮음** → 외부 API/Cloud SQL 쓰기 병목 또는 Hot Key로 1개 워커만 블로킹됨!<br>**CPU 95%+** → 오토스케일링 상한 상향 또는 Streaming Engine 활성화 |
| **Cloud Composer** | Scheduler Heartbeat, Task Duration, Worker Pod Evictions | 태스크 동시성(`parallelism`) 조절, Top-level Python 파싱 로직 제거, Worker 메모리/CPU 스케일 조절 |

### 3.4 DataOps CI/CD & Dataflow Flex Templates

- **CI/CD 표준 파이프라인**: Git Push → **Cloud Build**가 SQL/Beam 단위 테스트 및 `pytest` 실행 → Dataflow 파이프라인을 Docker 컨테이너 기반 **Flex Template**으로 빌드해 Artifact Registry에 푸시 → 스테이징 환경에서 소규모 데이터 통합 테스트(Dataplex Auto Data Quality 검증) → 프로덕션 Composer DAG에서 최신 Flex Template 이미지 참조 실행.

---

## 4. BigQuery ML (BQML) · Vertex AI · 생성형 AI 파이프라인

### 4.1 BigQuery ML (BQML) — 데이터 이동 없는 SQL 기반 모델링

수십 TB의 정형 데이터가 이미 BigQuery에 있다면, Python/Spark 환경으로 데이터를 내보내지 않고 **표준 SQL(`CREATE OR REPLACE MODEL`)만으로 모델 학습·평가·추론**을 수행하는 것이 비용·보안·속도 면에서 압도적으로 유리합니다.

| 예측 문제 유형 | `model_type` 옵션 | 주요 평가 지표 (`ML.EVALUATE`) & 설명 |
| :--- | :--- | :--- |
| **수치 예측 (회귀)** | `LINEAR_REG`, `BOOSTED_TREE_REGRESSOR`, `DNN_REGRESSOR`, `RANDOM_FOREST_REGRESSOR` | `mean_absolute_error`, `r2_score`, `mean_squared_error` |
| **이진/다중 분류** | `LOGISTIC_REG`, `BOOSTED_TREE_CLASSIFIER`, `DNN_CLASSIFIER` | `roc_auc`, `precision`, `recall`, `f1_score`, `log_loss` (`ML.ROC_CURVE`, `ML.CONFUSION_MATRIX`) |
| **군집화 (비지도)** | `KMEANS` | `davies_bouldin_index`, `mean_squared_distance` (고객 세그멘테이션) |
| **시계열 예측** | `ARIMA_PLUS` (자동 계절성·공휴일·이상치 분해) / `ARIMA_PLUS_XREG` (외생 변수) | `AIC`, `MAE`, `MAPE` (`ML.FORECAST` 사용) |
| **추천 시스템** | `MATRIX_FACTORIZATION` (협업 필터링) | `mean_squared_error` (`ML.RECOMMEND` 사용, Explicit/Implicit 피드백) |
| **자동 튜닝 / 설명력** | `AUTOML_CLASSIFIER`, `AUTOML_REGRESSOR` + `HPARAM_TUNING` | `ML.EXPLAIN_PREDICT`(Shapley 값 기반 개별 예측 사유), `ML.GLOBAL_EXPLAIN` |

### 4.2 `TRANSFORM` 절과 Training-Serving Skew 방지

머신러닝 운영에서 가장 흔한 장애는 **학습 시 전처리(평균/표준편차 스케일링, 퀀타일 버킷화)와 추론 시 전처리가 달라져 정확도가 붕괴하는 Training-Serving Skew**입니다.
- **해법**: BQML **`TRANSFORM(...)` 절** 안에 전처리 함수를 작성하면, 학습 데이터에서 계산된 평균·표준편차·어휘 사전이 **모델 아티팩트 내부에 함께 저장**되어 이후 `ML.PREDICT` 호출 시 원시 입력 컬럼만 넣어도 동일한 변환이 자동 적용됩니다.

```sql
-- TRANSFORM 절로 Training-Serving Skew를 원천 방지하고 Vertex AI Model Registry에 자동 등록
CREATE OR REPLACE MODEL `project.ml.churn_xgb_model`
TRANSFORM(
  churned,                                         -- Label 유지
  ML.STANDARD_SCALER(monthly_spend) OVER() AS scaled_spend,
  ML.QUANTILE_BUCKETIZE(tenure_months, 5) OVER() AS tenure_bucket,
  ML.ONE_HOT_ENCODER(plan_type) OVER() AS encoded_plan
)
OPTIONS (
  model_type = 'BOOSTED_TREE_CLASSIFIER',
  input_label_cols = ['churned'],
  auto_class_weights = TRUE,                       -- 불균형 데이터셋 클래스 가중치 자동 보정
  enable_global_explain = TRUE,                    -- Explainable AI 전역 피처 중요도 계산
  model_registry = 'VERTEX_AI',                    -- Vertex AI Model Registry 자동 연동!
  vertex_ai_model_id = 'customer_churn_xgb'
) AS
SELECT churned, monthly_spend, tenure_months, plan_type
FROM `project.analytics.customer_features`
WHERE split_date < '2026-12-01';

-- 추론 시에는 전처리 없이 원시 컬럼 그대로 전달 + 개별 예측 근거(Shapley) 조회
SELECT *
FROM ML.EXPLAIN_PREDICT(
  MODEL `project.ml.churn_xgb_model`,
  (SELECT customer_id, monthly_spend, tenure_months, plan_type FROM `project.analytics.active_customers`),
  STRUCT(3 AS top_k_features)
);
```

### 4.3 Vertex AI 통합 MLOps (Feature Store · Pipelines · Custom Training)

BQML로 해결할 수 없는 영역(이미지/텍스트 딥러닝, 커스텀 PyTorch/TensorFlow 모델, **<10ms 초저지연 온라인 API 추론**)에서는 **Vertex AI**와 BigQuery를 결합합니다.

- **Vertex AI Feature Store**:
  - BigQuery 테이블/뷰를 **Offline Source**로 연결하고, 저지연 **Online Serving(Bigtable/Optimized 백엔드)**으로 동기화하여 **학습과 실시간 API 추론이 100% 동일한 피처 값**을 쓰게 합니다(Skew 제거 + 팀 간 피처 재사용 + Point-in-time 조회로 Data Leakage 방지).
- **Vertex AI Model Registry + Endpoints**:
  - BQML에서 `model_registry = 'VERTEX_AI'`로 등록한 모델을 포함해 모든 모델을 단일 레지스트리에서 버전 관리하고, 온라인 REST/gRPC Endpoint로 트래픽 분할 배포(Canary 90/10)합니다. (또는 `EXPORT MODEL`로 SavedModel을 GCS에 내보내 서빙)
- **Vertex AI Pipelines (Kubeflow 기반)**:
  - `데이터 추출(BigQuery) → 품질 검증(Dataplex/TFDV) → 학습(Custom/BQML) → 모델 평가 게이트(AUC 임계치 확인) → 조건부 배포(Vertex Endpoint)` 전체 워크플로를 서버리스 컨테이너 DAG로 실행해 완벽한 계보와 재현성을 보장합니다.
- **Model Monitoring (Skew & Drift Detection)**:
  - 배포된 엔드포인트로 유입되는 실제 요청 데이터의 분포가 학습 데이터와 달라지거나(**Training-Serving Skew**) 시간 경과에 따라 분포가 변할 때(**Prediction Drift**) 자동 경보를 발송하고 재학습 파이프라인을 트리거합니다.

### 4.4 BigQuery + 생성형 AI & 비정형 데이터 파이프라인

최신 GCP PDE 출제 범위에는 BigQuery를 중심으로 한 **LLM/RAG 및 멀티모달 데이터 파이프라인**이 포함됩니다.

1. **Object Tables (비정형 데이터 SQL 통합)**:
   - Cloud Storage에 저장된 수십만 장의 이미지, PDF 문서, 오디오 파일에 대해 **BigLake Object Table**을 생성하면 파일 메타데이터를 BigQuery SQL로 조회하고 Vertex AI 비전/문서 모델이나 Python 원격 함수(Remote Function / Cloud Run)를 일괄 호출할 수 있습니다.
2. **원격 모델 통합 (`ML.GENERATE_TEXT`, `ML.GENERATE_EMBEDDING`)**:
   - Cloud Resource Connection을 통해 Vertex AI의 **Gemini** 또는 **Text Embedding** 모델을 BigQuery `REMOTE WITH CONNECTION`으로 등록합니다.
   - 별도 Python 배치 스크립트 없이 SQL 한 줄로 수백만 건의 고객 리뷰 요약, 감성 분류, 엔티티 추출(`ML.GENERATE_TEXT`)과 임베딩 벡터 생성(`ML.GENERATE_EMBEDDING`)을 분산 처리합니다.
3. **`CREATE VECTOR INDEX` & `VECTOR_SEARCH` (엔터프라이즈 RAG)**:
   - 생성된 임베딩 컬럼(`ARRAY<FLOAT64>`)에 **Vector Index**를 생성하고 `VECTOR_SEARCH` SQL 함수로 사용자 질문과 가장 유사한 사내 지식 문서 청크를 고속 검색해 Gemini 프롬프트 컨텍스트로 공급하는 **확장 가능한 RAG 파이프라인**을 BigQuery 네이티브로 구현할 수 있습니다.

---

## 5. Domain 4 실전 시나리오 케이스 스터디

### 케이스 1: PII 보호 + 조인 유지 + 부서별 차등 조회 아키텍처
- **요구사항**: 고객 거래 테이블(`customer_ssn`, `credit_card_num`, `region`, `amount`)을 분석팀에 개방해야 함. (1) `credit_card_num`은 외부 파트너 테이블과 **조인(JOIN)**은 가능해야 하며 사기 탐지팀만 **원본 복호화**가 가능해야 함. (2) 한국 지사 분석가는 `region='KR'` 행만 보고 `customer_ssn`은 끝 4자리만 보여야 함.
- **정답 설계**:
  1. `credit_card_num`은 Cloud DLP(SDP)의 **Format-Preserving Encryption (FPE / CryptoDeterministic)** 으로 토큰화해 포맷·조인성·KMS 기반 사기 탐지팀 복호화를 모두 충족.
  2. `customer_ssn` 컬럼에 Dataplex **Policy Tag**를 부착하고 한국 분석가 그룹에 **`Masked Reader` (Last 4 characters Dynamic Data Masking)** 부여.
  3. 테이블에 **`CREATE ROW ACCESS POLICY ... FILTER USING (region = 'KR')`** 를 적용해 테이블 사본 복제 없이 행 수준 격리 완성!

### 케이스 2: Cloud Composer 워커 고갈(Deadlock) 및 백필 실패 트러블슈팅
- **상황**: 매일 100개 파트너사의 GCS 파일 도착을 기다렸다가 BigQuery로 적재하는 Composer DAG가 간헐적으로 모든 워커가 멈추는 Deadlock을 겪고, 과거 3일치 백필 시 오늘 날짜 파티션이 덮어써지는 버그가 발생함.
- **정답 해결**:
  1. `GCSObjectExistenceSensor`에 **`deferrable=True`**(또는 `mode="reschedule"`)를 설정해 파일 대기 중 워커 슬롯 점유를 해제합니다.
  2. 태스크 내 `datetime.now()`를 제거하고 Airflow 논리 날짜 **`{{ ds }}`** 로 파티션 데코레이터(`table${{ ds_nodash }}`) + `WRITE_TRUNCATE`를 적용해 완벽한 **멱등성(Idempotency)**을 확보합니다.


---

## 6. Domain 4 거버넌스·MLOps·보안 감사 실전 치트시트

### 6.1 BigQuery ML 하이퍼파라미터 튜닝 & 평가 SQL 패턴

BQML에서는 수동으로 파라미터를 바꿔가며 여러 번 학습할 필요 없이 **`NUM_TRIALS` 옵션**만으로 Vertex AI Vizier 기반 자동 하이퍼파라미터 튜닝을 실행할 수 있습니다.

```sql
-- 1) BQML 자동 하이퍼파라미터 튜닝 + 검증 분할(DATA_SPLIT_METHOD)
CREATE OR REPLACE MODEL `project.ml.fraud_tuned_xgb`
OPTIONS (
  model_type = 'BOOSTED_TREE_CLASSIFIER',
  input_label_cols = ['is_fraud'],
  num_trials = 12,
  max_parallel_trials = 4,
  hparam_tuning_objectives = ['ROC_AUC'],
  learn_rate = HPARAM_RANGE(0.01, 0.3),
  max_tree_depth = HPARAM_CANDIDATES([4, 6, 8]),
  data_split_method = 'SEQ',
  data_split_col = 'event_ts'
) AS
SELECT is_fraud, amount, merchant_category, event_ts
FROM `project.analytics.transactions`;

-- 2) 불균형 분류 모델의 임계값별 Precision/Recall 및 혼동 행렬 확인
SELECT * FROM ML.ROC_CURVE(MODEL `project.ml.fraud_tuned_xgb`);
SELECT * FROM ML.CONFUSION_MATRIX(MODEL `project.ml.fraud_tuned_xgb`, STRUCT(0.7 AS threshold));
```

### 6.2 Cloud Composer 환경 사이징 & 운영 트러블슈팅 요약

- **환경 크기 선택 (Composer 2/3)**:
  - **Small**: DAG 50개 이하, 경량 SQL/BigQuery 트리거 위주.
  - **Medium / Large**: 수백 개 DAG, 다수의 Python 처리 및 동시 태스크(Task Concurrency)가 높을 때. (가능하면 무거운 데이터 처리는 Composer 워커 메모리가 아니라 **Dataflow/Dataproc/BigQuery**로 오프로드해야 워커 OOM과 비용을 막습니다!)
- **PyPI 의존성 충돌 방지**: Composer 환경에 커스텀 Python 패키지 버전을 설치할 때 Airflow 핵심 라이브러리와 충돌이 잦다면, 해당 로직을 컨테이너화해 **`KubernetesPodOperator`**(또는 **Cloud Run Job / Dataflow Flex Template**)로 격리 실행하는 것이 가장 안전한 엔터프라이즈 패턴입니다.

### 6.3 데이터 거버넌스 통합 플로우 (엔드-투-엔드 시나리오 요약)

1. **수집 & 분류**: 원천 데이터가 GCS Raw 버킷이나 BigQuery Staging으로 들어오면 **Dataplex Discovery**가 스키마를 스캔해 카탈로그에 등록합니다.
2. **PII 보호**: **Cloud DLP(SDP)** Discovery 또는 인라인 Dataflow 마스킹/FPE 토큰화로 민감 정보를 보호하고, 민감 컬럼에 **Policy Tag**를 부착합니다.
3. **품질 게이트 & 승격**: **Dataplex Auto Data Quality** 또는 **Dataform Assertions** 검증을 통과한 데이터만 Curated Zone으로 승격하고, **Data Lineage**로 전체 계보를 기록합니다.
4. **안전한 소비 & ML**: **Row-Level Access Policy / Authorized View / Analytics Hub**로 최소 권한 소비를 보장하며, **BQML(`TRANSFORM`) / Vertex AI**로 예측 및 RAG 분석을 수행합니다.


### 6.4 Domain 4 최종 시험 직전 체크리스트 (Governance & ML Rules)

| 시험 키워드 (시나리오 단서) | 즉시 연결할 정답 패턴 |
| :--- | :--- |
| **"물리 복사 없이 분산 GCS/BQ 통합 거버넌스·품질·계보"** | **Dataplex Universal Catalog (Lake → Zone → Asset) + Auto Data Quality + Data Lineage** |
| **"신용카드/주민번호 비식별화 후 JOIN 가능 + 권한자 복호화"** | **Cloud DLP Format-Preserving Encryption (FPE / CryptoDeterministic)** |
| **"동일 테이블에서 직무별 컬럼 마스킹 & 지역별 행 필터링"** | **Policy Tag (Dynamic Data Masking)** + **Row-Level Access Policy** (+ `FILTER USING (TRUE)` 관리자) |
| **"원본 테이블 비공개로 큐레이팅 뷰만 외부/타부서 노출"** | **Authorized View / Authorized Dataset** (또는 **Analytics Hub**) |
| **"Airflow 워커 고갈(Sensor 대기) & 백필 시 날짜 덮어쓰기 오류"** | **`deferrable=True`** + **`{{ ds }}` (`logical_date`) 기반 멱등성** + XCom 경량화 |
| **"BQML 학습-서빙 편향(Training-Serving Skew) 제거"** | **`CREATE MODEL ... TRANSFORM(...)`** 절 내장 + **`model_registry='VERTEX_AI'`** |
