# Domain 2: 데이터 수집 · 스트리밍 처리 (Ingesting and Processing Data — 25%)

> **도메인 핵심**: 실시간 이벤트 스트리밍(**Pub/Sub + Dataflow/Apache Beam**), 관리형 Spark(**Dataproc**), 서버리스 CDC(**Datastream**), 노코드 ETL(**Cloud Data Fusion**) 및 SQL ELT(**Dataform**)를 적재적소에 조합하고, 지연 데이터·중복·장애 복구·대용량 적재를 완벽히 제어하는 능력을 평가합니다. (공식 시험 비중 **25%** / CBT **500문항**)

---

## 1. Cloud Pub/Sub 심층 아키텍처

Cloud Pub/Sub은 글로벌 비동기 메시징 백본으로, 발행자(Publisher)와 구독자(Subscriber)를 분리(Decoupling)하여 트래픽 급증을 완충합니다.

### 1.1 전달 보장: At-Least-Once vs Exactly-Once Delivery

| 항목 | 기본 전달 (At-Least-Once) | Exactly-Once Delivery (구독 옵션) | Dataflow PubsubIO 중복 제거 |
| :--- | :--- | :--- | :--- |
| **동작 원리** | Ack(확인 응답)가 기한 내 안 오면 최소 1회 이상 재전달 | 동일 리전 내 Ack 만료 전까지 중복 재전달을 억제하고 Ack 결과 검증 | `withIdAttribute("event_id")` 지정 시 10분 윈도우 내 중복 ID 필터링 |
| **구독 유형 제약** | Pull / Push / BigQuery / GCS 구독 모두 지원 | **Pull 구독(단일 리전 내)**에서만 활성화 가능 | Dataflow 스트리밍 파이프라인 내부에서 작동 |
| **시험 핵심 함정** | Pub/Sub 기본값만 믿고 `SUM(amount)` 하면 중복 집계 발생 | Pub/Sub 옵션만 켜도 싱크(DB) 쓰기 도중 장애 시 2회 쓰기 가능 → **싱크 멱등성(MERGE)** 병행 필수 | 10분 초과 지연 중복은 별도 BigQuery MERGE 또는 상태 저장소로 방어 필요 |

### 1.2 순서 보장(Ordering Keys)과 Head-of-Line Blocking 트레이드오프

- **Ordering Key 작동 방식**: 발행자가 메시지 속성에 `ordering_key`(예: `customer_id` 또는 `device_id`)를 지정하고 **리전 엔드포인트(Regional Endpoint)** 로 발행하면, Pub/Sub은 동일 키를 가진 메시지를 발행 순서대로 구독자에게 전달합니다.
- **치명적 제약 — Head-of-Line (HOL) Blocking**:
  - 동일 `ordering_key`를 가진 메시지 A, B, C 중 메시지 A 처리가 지연되거나 NACK(실패)되면, A가 성공적으로 Ack될 때까지 **뒤따르는 B와 C의 전달도 모두 중단**됩니다.
  - 또한 단일 `ordering_key`당 처리량 상한(약 1MB/s)이 있으므로, 전체 스트림의 순서를 맞추겠다고 모든 메시지에 단일 상수 키(예: `"all"`)를 넣으면 병렬성이 0으로 붕괴합니다.
- **아키텍처 결론**: 엄격한 키별 상태 전이(예: 계좌 입출금 이벤트 순서)가 필요한 경우에만 `ordering_key`를 쓰고, 분석용 시간 순서가 목적이라면 **Ordering Key 없이 병렬 수집한 뒤 Dataflow에서 Event Time 기반 Windowing**으로 정렬하는 것이 모범 사례입니다.

### 1.3 불량 메시지 격리(Dead-Letter Topics) & 시점 복구(Snapshot/Seek)

1. **Dead-Letter Topics (DLT)**
   - JSON 파싱 오류나 스키마 불일치를 일으키는 **Poison Pill** 메시지가 구독 워커에서 반복 실패하면, Ack Deadline 만료마다 재전달되어 백로그와 비용이 끝없이 증가합니다.
   - 구독 설정에 **Dead-Letter Topic**과 `max_delivery_attempts`(최소 5회~최대 100회)를 지정하면, 횟수 초과 시 불량 메시지를 별도 DLT 토픽으로 자동 이동시켜 정상 파이프라인을 보호합니다.
   - **IAM 주의**: Pub/Sub 서비스 에이전트(`service-<PROJECT_NUMBER>@gcp-sa-pubsub.iam.gserviceaccount.com`)에 **원래 구독의 Subscriber 역할**과 **DLT 토픽의 Publisher 역할**을 모두 부여해야 작동합니다.
2. **Ack Deadline, Flow Control & Retry Policy**
   - 메시지 처리에 시간이 오래 걸리는 작업은 `ack_deadline_seconds`(기본 10초, 최대 600초)를 늘리거나 클라이언트 라이브러리 자동 Lease Extension을 활용합니다.
   - 다운스트림 장애 시 폭주 재시도를 막기 위해 **Exponential Backoff Retry Policy**(최소/최대 백오프 지연 10초~600초)를 설정하고, 구독자 워커가 처리 가능한 양 이상으로 메시지를 끌어와 OOM이 나는 것을 막으려면 클라이언트 **Flow Control(최대 미확인 메시지 수/바이트 제한)**을 둡니다.
3. **Snapshot & Seek (장애 후 재처리)**
   - 파이프라인 버그를 배포해 최근 3일치 메시지가 잘못 가공되었다면, **Pub/Sub Seek**으로 구독의 커서를 **과거 특정 타임스탬프**나 미리 찍어둔 **Snapshot** 시점으로 되감아 이미 Ack된 메시지까지(토픽/구독 메시지 보존 기간 `retain_acked_messages` 최대 7일/31일 이내) 다시 소비할 수 있습니다.

### 1.4 무서버리스 직통 적재: BigQuery & Cloud Storage Subscriptions (Pull vs Push)

- **Pull vs Push 구독**:
  - **Pull (StreamingPull gRPC)**: Dataflow, GCE, GKE 등 대용량·고성능 스트리밍 워커가 스스로 처리 속도에 맞춰 메시지를 당겨오는 표준 방식.
  - **Push (HTTPS Webhook)**: Cloud Run이나 Cloud Functions 같은 서버리스 HTTP 엔드포인트로 Pub/Sub이 직접 POST 요청을 밀어 넣어 주는 경량 이벤트 처리 방식(상시 리스너 불필요).
- **BigQuery Subscription & Cloud Storage Subscription**:
  - 변환 로직 없이 Pub/Sub 메시지를 원시 그대로 적재하는 파이프라인이라면 **Dataflow 워커를 띄울 필요가 없습니다**.
  - **BigQuery Subscription**: Pub/Sub 토픽 스키마(또는 단일 `data` 컬럼)를 BigQuery 테이블에 직접 매핑해 쓰기 비용 외 추가 컴퓨팅 비용 없이 초저지연 적재합니다. (단, 복잡한 조인/윈도우 집계/DLP 마스킹이 필요하면 Dataflow 필수)
  - **Cloud Storage Subscription**: 메시지를 Avro 또는 텍스트 파일로 배치 묶음(시간/크기 기준) 처리해 GCS 버킷에 직접 저장합니다.
- **Pub/Sub vs Pub/Sub Lite**: 초당 수백 MB급의 고정 대용량 트래픽에서 극단적 비용 절감이 필요하고 단일 존/리전 및 사전 용량 프로비저닝(파티션 수·스토리지 할당)을 감수할 수 있을 때만 Pub/Sub Lite를 고려했으나, 현재 Google Cloud는 완전 관리형 탄력적 과금을 제공하는 **표준 Pub/Sub**을 기본 표준으로 권장합니다.

```bash
# Pub/Sub Dead-Letter Topic + Exactly-Once + 메시지 보존 7일 구독 생성 CLI 예시
gcloud pubsub subscriptions create orders-sub \
  --topic=orders-topic \
  --ack-deadline=60 \
  --enable-exactly-once-delivery \
  --message-retention-duration=7d \
  --retain-acked-messages \
  --dead-letter-topic=orders-dlq-topic \
  --max-delivery-attempts=5
```

---

## 2. Dataflow & Apache Beam 심층 원리

Dataflow는 **Apache Beam** SDK로 작성된 통합(Unified) 배치·스트리밍 파이프라인을 완전 관리형·자동 확장(Autoscaling)으로 실행하는 서버리스 엔진입니다.

### 2.1 Beam 핵심 추상화 및 `DoFn` 수명 주기

- **`PCollection`**: 불변(Immutable)의 분산 데이터셋(배치=Bounded, 스트리밍=Unbounded).
- **`PTransform`**: `PCollection`을 입력받아 변환된 `PCollection`을 반환하는 연산(`ParDo`, `GroupByKey`, `CoGroupByKey`, `Combine`, `Flatten`, `Partition`, `WindowInto`).
- **`DoFn` 수명 주기 (성능 튜닝 단골 포인트!)**:
  - `setup()`: 워커 스레드당 **1회** 호출 — 무거운 ML 모델 로드, DB 커넥션 풀 초기화에 사용 (`process()` 안에 넣으면 매 레코드마다 연결해 장애 유발!).
  - `start_bundle()`: 번들(일정 묶음의 요소) 시작 시 호출.
  - `process(element)`: 요소마다 실행되는 핵심 로직.
  - `finish_bundle()`: 번들 완료 시 호출 — 외부 API/Bigtable 배치 쓰기(Batch Flush)에 최적.
  - `teardown()`: 워커 종료 시 리소스 정리.

### 2.2 Beam의 시간 모델: Event Time vs Processing Time & Watermark

실시간 분산 환경에서는 모바일 오프라인 캐싱이나 네트워크 지연으로 인해 **데이터가 발생한 시각(Event Time)**과 **Dataflow 워커가 수신한 시각(Processing Time)** 사이에 차이(Skew)가 발생합니다.

- **Event Time**: 이벤트 페이로드 자체에 기록된 실제 발생 타임스탬프(예: 센서 측정 시각). `WithTimestamps` 변환으로 지정합니다.
- **Watermark**: Dataflow가 "이 시각 이전의 모든 Event Time 데이터는 거의 다 도착했을 것이다"라고 추적하는 **진행도 추정선(Heuristic)**입니다.
  - Watermark가 특정 윈도우 끝(End of Window)을 통과하면 해당 윈도우가 닫히고 기본 집계가 방출됩니다.
- **Late Data (지연 데이터) 처리 3단 방어선**:
  1. **Allowed Lateness (`.withAllowedLateness(Duration.standardHours(2))`)**: Watermark가 윈도우를 닫은 이후에도 지정된 허용 시간 내에 도착한 지연 데이터를 버리지 않고 해당 윈도우에 다시 합산해 갱신 결과를 내보냅니다.
  2. **Accumulation Mode**: 지연 데이터 도착 시 재발행할 형태를 결정합니다.
     - `.accumulatingFiredPanes()`: 이전 결과 + 새 데이터를 합친 **전체 누적 합계**를 다시 방출 (다운스트림에서 `MERGE`/Upsert 필요).
     - `.discardingFiredPanes()`: 이전 방출 이후 새로 들어온 **증분(Delta)**만 방출 (다운스트림 단순 `SUM` 가능).
  3. **Side Output (`TupleTag`)**: 허용 지연(`allowedLateness`)마저 초과한 극단적 지연 데이터나 파싱 에러 레코드는 파이프라인 실패 대신 **Side Output**으로 분기해 GCS 감사 버킷이나 Dead-Letter 테이블로 안전하게 격리합니다.

### 2.3 Windowing 4대 유형 비교

| 윈도우 유형 | 동작 방식 | 대표 유스케이스 | 주의사항 및 제약 |
| :--- | :--- | :--- | :--- |
| **Fixed Window (고정)** | 겹치지 않는 일정 시간 간격 분할 (예: 매 5분 `[00:00-00:05)`) | 시간대별 매출 집계, 분당 에러율 차트 | 모든 요소가 정확히 1개 윈도우에만 소속 |
| **Sliding Window (슬라이딩)** | 창 크기(Size)와 이동 간격(Period) 지정 (예: 10분 창을 1분마다 이동) | 이동 평균(Moving Average), 최근 10분간 이상 트래픽 탐지 | 창이 길고 주기가 짧으면 **1개 이벤트가 수십~수백 개 윈도우에 복제**되어 메모리/CPU 급증 |
| **Session Window (세션)** | 키별(예: `user_id`)로 비활동 간격(`Gap Duration`, 예: 30분)을 기준으로 동적 묶음 | 웹/앱 사용자 방문 세션 분석, 게임 플레이 길이 계산 | 반드시 Key-Value(`KV`) 쌍에 적용해야 하며 세션 간 병합(Merge) 비용 발생 |
| **Global Window (전역)** | 기본 단일 무한 윈도우 (배치 파이프라인의 기본값) | 전체 데이터셋 단일 카운트, 커스텀 `Trigger` 기반 스트리밍 | 스트리밍에서 Global Window를 쓸 때는 **반드시 Custom Trigger**를 지정해야 결과 방출 |

### 2.4 Trigger 전략 (Early · On-Time · Late Firings) & Side Output

긴 윈도우(예: 1시간 Fixed Window)를 쓰면 워터마크가 1시간을 지나야 첫 결과가 나와 대시보드가 1시간 동안 비어 있게 됩니다. 이를 해결하기 위해 **복합 트리거(Composite Trigger)**를 구성하고, 불량 레코드는 **Side Output**으로 분리합니다.

```python
import apache_beam as beam
from apache_beam import window, pvalue
from apache_beam.transforms.trigger import AfterWatermark, AfterProcessingTime, AccumulationMode

class ParseAndRouteFn(beam.DoFn):
    def process(self, element):
        try:
            record = parse_json(element)
            yield record                                    # 정상 레코드 메인 출력
        except Exception as err:
            yield pvalue.TaggedOutput("dlq", str(element))  # 불량 레코드 Side Output!

parsed = raw_events | "Parse" >> beam.ParDo(ParseAndRouteFn()).with_outputs("dlq", main="valid")

# 1시간 고정 윈도우 + 1분마다 조기(Early) 결과 방출 + 워터마크 이후 2시간 지연 데이터 수용
windowed_events = (
    parsed.valid
    | "ApplyWindow" >> beam.WindowInto(
        window.FixedWindows(3600),
        trigger=AfterWatermark(
            early=AfterProcessingTime(60),   # 1분마다 중간 추정치 조기 방출
            late=AfterProcessingTime(300),   # 지연 데이터 도착 시 5분 간격으로 갱신
        ),
        allowed_lateness=7200,               # 2시간까지 지연 데이터 허용
        accumulation_mode=AccumulationMode.ACCUMULATING,
    )
)
```

### 2.5 Dataflow 성능 튜닝 & 엔터프라이즈 운영 패턴

1. **Streaming Engine & Dataflow Shuffle (서비스 측 오프로드)**
   - **Dataflow Shuffle** (배치용) 및 **Streaming Engine** (스트리밍용)을 활성화하면 `GroupByKey`, 윈도우 상태(State), 셔플 데이터를 워커 VM의 로컬 디스크/메모리가 아니라 **GCP 관리형 백엔드 서비스로 오프로드**합니다.
   - 효과: 워커당 로컬 영구 디스크(PD) 크기와 메모리 요구량이 크게 줄어들고, **수평 오토스케일링 반응 속도가 수 배 빨라집니다**. (시험에서 스트리밍 파이프라인의 상태 메모리 부족·느린 오토스케일링 해결책으로 최빈출!)
2. **Hot Key(데이터 스큐) 해결**:
   - 특정 고객 ID나 NULL 키에 수백만 건이 몰리면 단일 워커가 병목(Straggler)에 걸립니다.
   - **`Combine.perKey(...).withHotKeyFanout(...)`** 를 사용하면 `GroupByKey` 전 중간 단계에서 임의의 키 분할로 사전 부분 집계를 분산시켜 핫 키 병목을 제거합니다.
3. **Side Input vs `CoGroupByKey` vs 외부 비동기 조회**:
   - 작은 참조 메타데이터(수 MB~수백 MB, 주기적 갱신)를 스트림과 조인할 때는 **Side Input**(`pvalue.AsDict`)을 메모리에 올려 초고속 조인합니다.
   - 두 개의 대용량 스트림/배치 테이블을 키로 조인할 때는 **`CoGroupByKey`**를 사용합니다.
   - 수 TB 참조 테이블과 단건 스트림 보강이 필요하면 Side Input 대신 **Bigtable/Memorystore 비동기 조회(또는 `DoFn` 내 로컬 LRU 캐시 + 배치 번들링 `finish_bundle`)**를 사용합니다.
4. **Dataflow Flex Templates & FlexRS**:
   - **Flex Template**: 파이프라인 코드와 Python/Java 의존성을 Docker 컨테이너 이미지로 빌드해 Artifact Registry에 올리고 실행 시점에 그래프를 동적 생성합니다. Classic Template과 달리 파라미터에 따라 입출력 분기나 동적 스키마 처리가 가능하며 Cloud Composer와 CI/CD(Cloud Build) 연동 표준입니다.
   - **FlexRS**: 긴급성이 낮은 6시간 이내 완료 배치 잡에서 선점형 VM과 유휴 자원을 조합해 비용을 크게 절감합니다.

---

## 3. Dataproc · Data Fusion · Dataform · Datastream CDC

### 3.1 처리 엔진 4대장 선택 매트릭스

| 서비스 | 기반 기술 | 주요 사용자 / 방식 | 언제 선택하는가? (Exam Decision Rule) |
| :--- | :--- | :--- | :--- |
| **Dataflow** | Apache Beam (Java/Python/Go) | 데이터 엔지니어 (코드 기반) | 신규 **통합 스트림/배치**, Event Time 윈도우·워터마크·지연 데이터 정밀 제어, 완전 서버리스 자동 튜닝 |
| **Dataproc** | Apache Spark / Hadoop / Hive / Presto / Flink | Spark/Hadoop 개발자 | **기존 온프렘 Spark/Hadoop 코드의 최소 수정 리프트 앤 시프트**, Spark MLlib, 대규모 PySpark 배치 |
| **Cloud Data Fusion** | 오픈소스 CDAP (GUI) | 현업 분석가 / 로우코드 ETL 팀 | **코드 없이(No-code)** 드래그 앤 드롭으로 다중 SaaS/DB 소스 연결 및 Wrangler 시각적 정제 |
| **Dataform** | SQL + JavaScript (Git 기반) | 애널리틱스 엔지니어 | 이미 BigQuery에 적재된 데이터를 **SQL 중심 ELT(변환·테스트·문서화·의존성 DAG)**로 관리할 때 |

### 3.2 Dataproc 비용 최적화 핵심: Compute-Storage 분리 & Ephemeral / Serverless

온프레미스 Hadoop을 그대로 옮기듯 GCE VM에 상시 Dataproc 클러스터를 띄우고 HDFS에 데이터를 저장하는 것은 **가장 대표적인 시험 오답 패턴**입니다.
- **Compute-Storage 분리**: HDFS(`hdfs://`) 대신 **Cloud Storage(`gs://`, Cloud Storage Connector)**에 원천 및 결과 데이터를 저장합니다.
- **Ephemeral (일회성) 클러스터 패턴**: Cloud Composer(Airflow)의 `DataprocCreateClusterOperator` → `DataprocSubmitJobOperator` → `DataprocDeleteClusterOperator` 순서로 **작업 실행 직전에 클러스터를 생성하고 완료 즉시 삭제**하여 유휴 시간 요금을 0원으로 만듭니다. (단, 클러스터 삭제 전 모든 결과는 GCS/BigQuery에 저장되어 있어야 함)
- **Dataproc Serverless**: 아예 클러스터 생성·사이징 없이 `gcloud dataproc batches submit pyspark`로 잡만 제출하면 GCP가 자동 프로비저닝·오토스케일링 후 즉시 정리합니다.
- **Enhanced Flexibility Mode (EFM) & Spot/Preemptible Secondary Workers**: 대규모 GCE Dataproc 배치 비용을 낮추기 위해 보조 워커를 저렴한 **Spot VM**으로 채울 때, EFM을 켜면 셔플 데이터를 주 워커(Primary Worker)에 저장해 Spot 회수 시 태스크 재계산 피해를 최소화합니다. 또한 **Autoscaling Policy** 설정 시 Secondary Worker 비율을 높여도 HDFS 데이터 손실이 없도록 주 워커 축소를 보수적으로 제어합니다.

### 3.3 Datastream 서버리스 CDC (Change Data Capture)

운영 중인 관계형 DB(Oracle, MySQL, PostgreSQL, SQL Server, AlloyDB)의 변경 데이터를 최소 지연(Near Real-Time)으로 분석 환경에 동기화할 때 사용합니다.
- **동작 원리**: 운영 DB에 무거운 `SELECT` 풀 스캔 쿼리를 날리는 대신 **트랜잭션 로그(MySQL Binlog ROW format + GTID, PostgreSQL `wal_level=logical` & Publication/Replication Slot, Oracle Redo/Archive Log)**를 읽어 `INSERT`, `UPDATE`, `DELETE` 이벤트를 저부하로 캡처합니다.
- **2가지 대표 타깃 패턴**:
  1. **Datastream → BigQuery 직접 복제 (Direct Replication)**: 별도 Dataflow 없이 Datastream이 BigQuery 테이블에 Primary Key 기반 `MERGE`를 자동 적용해 최신 상태를 유지합니다(비용·운영 최소화).
  2. **Datastream → GCS → Dataflow CDC 템플릿 → BigQuery/Spanner**: 중간에 커스텀 PII 마스킹(Cloud DLP)이나 복잡한 스트림 보강/변환이 필요할 때 사용합니다.

### 3.4 Dataform (BigQuery SQL ELT의 표준)

데이터가 이미 BigQuery나 GCS(BigLake)로 수집(Extract & Load)되었다면, 데이터 정제·마트 테이블 생성(Transform)에는 **Dataform**을 사용합니다.
- **SQLX 문법**: `config { type: "table" | "incremental" | "view", bigquery: { partitionBy: "...", clusterBy: [...] } }` 선언과 `${ref("source_table")}` 참조만으로 의존성 DAG를 자동 구성합니다.
- **Assertions (데이터 품질 테스트)**: `uniqueKey`, `nonNull`, `rowConditions` 선언적 단언을 통해 이상 데이터가 다운스트림 마트로 전파되기 전에 파이프라인을 중단시킵니다.
- **Git 통합**: GitHub/GitLab 브랜치 기반 코드 리뷰, 개발/운영 워크스페이스 격리, CI/CD 자동 배포를 네이티브로 지원합니다.

```sql
-- Dataform SQLX 증분(Incremental) + 품질 단언(Assertions) 모델 예시
config {
  type: "incremental",
  schema: "mart",
  bigquery: { partitionBy: "order_date", clusterBy: ["customer_id"] },
  assertions: {
    uniqueKey: ["order_id"],
    nonNull: ["order_id", "order_date", "amount"],
    rowConditions: ["amount >= 0"]
  }
}

SELECT order_id, customer_id, DATE(order_ts) AS order_date, amount
FROM ${ref("staging", "orders_raw")}
${when(incremental(), `WHERE DATE(order_ts) >= DATE_SUB(CURRENT_DATE(), INTERVAL 3 DAY)`)}
```

---

## 4. BigQuery 데이터 적재(Ingestion) & 변환 패턴

### 4.1 BigQuery 3대 적재 경로 비교

| 적재 방식 | 지연 시간 | 비용 구조 | 중복 방지(Exactly-Once) | 권장 시나리오 |
| :--- | :---: | :--- | :---: | :--- |
| **Batch Load Job** (`bq load`, Composer, GCS→BQ) | 수 분 ~ 시간 | **무료** (공유 슬롯 사용, 단 GCS 저장/작업 할당량 내) | 멱등성 (`WRITE_TRUNCATE` 파티션 덮어쓰기 또는 스테이징+MERGE) | 15분~일 단위 배치, 비용 최적화가 최우선인 대용량 Parquet/Avro 적재 |
| **Storage Write API** (gRPC 스트리밍) | **수 초** | 2TB/월 무료 이후 TiB당 소액 과금 (Committed/Default 모드) | **지원** (Offset 기반 Exactly-Once) | Dataflow/커스텀 앱의 초당 수백만 건 초저지연 스트리밍 및 정확한 적재 |
| **Legacy Streaming (`tabledata.insertAll`)** | 수 초 | **가장 비쌈** (200MB/10MB 단위 높은 삽입 요금) | Best-effort (1분 내 `insertId` 기반) | 레거시 호환 유지용 — **신규 설계에서는 Storage Write API로 대체** |

### 4.2 BigQuery `MERGE` Upsert & SCD Type 2 이력 관리

스트리밍이나 CDC로 중복·변경 레코드가 들어올 때 대상 테이블을 안전하게 동기화하는 표준 패턴입니다.
- **주의사항**: 큰 테이블에 매 단건마다 `MERGE`를 실행하면 전체 파티션 스캔 및 잠금 경합이 일어납니다. 반드시 **스테이징 테이블에 일정 배치로 모은 뒤 파티션 필터 조건을 포함해 1회 `MERGE`**를 실행해야 합니다.

```sql
-- 파티션 프루닝을 결합한 멱등 BigQuery MERGE 패턴
MERGE `project.dw.orders` AS T
USING (
  SELECT * EXCEPT(rn)
  FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC) AS rn
    FROM `project.staging.orders_delta`
  )
  WHERE rn = 1
) AS S
ON T.order_id = S.order_id
   AND T.order_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY) -- 대상 파티션 스캔 최소화!
WHEN MATCHED AND S.is_deleted = TRUE THEN
  DELETE
WHEN MATCHED AND S.updated_at > T.updated_at THEN
  UPDATE SET status = S.status, amount = S.amount, updated_at = S.updated_at
WHEN NOT MATCHED AND S.is_deleted = FALSE THEN
  INSERT (order_id, order_date, status, amount, updated_at)
  VALUES (S.order_id, S.order_date, S.status, S.amount, S.updated_at);
```

- **SCD Type 2 (Slowly Changing Dimension Type 2)**: 고객 등급이나 상품 카테고리 변경 이력을 과거 시점 기준으로 정확히 추적해야 한다면 기존 행의 `valid_to`를 업데이트해 닫고(`is_current = FALSE`), 새 변경 행을 `valid_from = CURRENT_TIMESTAMP(), valid_to = '9999-12-31', is_current = TRUE`로 삽입합니다.

### 4.3 경량 이벤트 드리븐 수집 & BigQuery Continuous Queries

- **Eventarc + Cloud Run**: GCS 버킷에 하루 몇십 번 부정기적으로 파일이 업로드될 때(`google.cloud.storage.object.v1.finalized`), 상시 Dataflow 워커를 띄우지 않고 Eventarc로 Cloud Run을 깨워 경량 검증 후 `bq load` Job을 트리거합니다.
- **BigQuery Continuous Queries**: SQL만으로 유입되는 스트리밍 데이터를 실시간 감시(`SELECT ... FROM APPENDS(...)`)하면서 이상 거래를 즉시 **Pub/Sub 토픽으로 재발행(`EXPORT DATA`)**하거나 **Vertex AI 원격 모델로 실시간 감성/분류 추론** 후 타 테이블에 삽입할 수 있습니다. (단, BigQuery Reservations 슬롯 할당이 필요합니다.)

---

## 5. Domain 2 실전 시나리오 케이스 스터디

### 케이스 1: 오프라인 모바일 앱 결제 이벤트의 중복·지연·불량 메시지 방어
- **요구사항**: 지하철 등 오프라인 환경에서 생성된 결제 이벤트가 수 시간 뒤에 재접속 시 일괄 전송됨. 일부 구버전 앱은 깨진 JSON을 보내며, 중복 전송도 발생함. 시간대별 매출 대시보드는 5분 내 반영되어야 함.
- **정답 설계**:
  1. **Pub/Sub** 구독에 **Dead-Letter Topic(DLT)** 설정 및 **Exactly-Once Delivery** 활성화.
  2. **Dataflow** 파이프라인에서 `ParseAndRouteFn`으로 깨진 JSON은 **Side Output(`TupleTag`)**으로 격리(DLQ BigQuery 테이블).
  3. 페이로드의 실제 결제 시각 기준 **Event Time + Fixed Window(1시간)** 적용 후 **`AfterWatermark(early=AfterProcessingTime(300))`** 으로 5분마다 중간 결과 방출 + **`allowed_lateness=86400`**(24시간)으로 오프라인 지연 데이터 복구.
  4. `payment_id` 기준 중복 제거 후 BigQuery 스테이징 → `MERGE`로 최종 멱등성 보장.

### 케이스 2: 기존 온프렘 PySpark 일일 배치 50개를 최소 비용·운영으로 이관
- **요구사항**: 매일 새벽 2시에 40분간 실행되는 PySpark 배치 잡 50개를 GCP로 옮기려 함. 코드 재작성 시간은 부족하며, 클러스터 관리와 유휴 비용을 없애고 싶음.
- **오답 분석**: *GCE에 상시 Dataproc 클러스터를 두고 HDFS에 저장*하면 하루 23시간 20분 동안 유휴 요금이 발생. *Apache Beam(Dataflow)으로 전면 재작성*하면 일정 초과.
- **정답 설계**: 원천 데이터를 **Cloud Storage(`gs://`)**로 옮기고, 기존 PySpark 코드는 경로만 `gs://`로 바꾼 뒤 **Cloud Composer**가 매일 새벽 2시에 **Dataproc Serverless**(`DataprocCreateBatchOperator`) 또는 **Ephemeral Dataproc 클러스터**(작업 후 자동 삭제)로 실행합니다.


---

## 6. Domain 2 고급 스트리밍·배치 튜닝 & 실전 치트시트

### 6.1 Pub/Sub · Dataflow · Datastream 장애 대응 체크리스트

1. **Pub/Sub 메시지 유실 및 중복 방지 점검**:
   - 발행자(Publisher) 측에서 일시적 네트워크 오류 시 지수 백오프 재시도를 켜고, 구독자(Subscriber) 측에서는 **반드시 비즈니스 로직(BigQuery 적재, DB 업데이트)이 완전히 성공한 뒤에만 `ack()`를 호출**해야 합니다. (수신 즉시 `ack()`하면 처리 중 워커 크래시 시 메시지가 영구 유실됨!)
   - 메시지 보존 기간(`message_retention_duration`)은 기본 7일(최대 31일)까지 늘릴 수 있으며, `retain_acked_messages`를 켜야만 과거 시점 `Seek` 재처리가 가능합니다.
2. **Dataflow Watermark 정체(Stuck Watermark) 원인 진단**:
   - 특정 파티션 또는 Kafka/Pub/Sub 소스에서 데이터가 아예 안 들어오는 **유휴 소스(Idle Source)**가 섞여 있거나, 하나의 `DoFn` 단계에서 예외를 처리하지 못하고 **무한 재시도(Retry Loop)** 에 빠지면 전체 파이프라인의 Watermark가 전진하지 못해 모든 윈도우 결과가 방출되지 않습니다.
   - 해결책: 파싱 오류 레코드는 즉시 `try-except`로 잡아 **Side Output(DLQ)** 으로 우회시켜 파이프라인 막힘을 차단해야 합니다.
3. **Datastream 운영 DB 사전 준비 요구사항**:
   - **MySQL**: `binlog_format = ROW`, `binlog_row_image = FULL`, GTID 활성화 및 바이너리 로그 보관 기간(최소 7일 권장) 확보.
   - **PostgreSQL**: `wal_level = logical`, 대상 테이블에 `REPLICA IDENTITY` 설정, 전용 Publication 및 Replication Slot 생성. (주의: 소비자 중단 시 WAL 로그가 운영 DB 디스크를 채우지 않도록 `max_slot_wal_keep_size` 및 Cloud Monitoring 알람을 함께 관리해야 함!)
   - **Oracle**: Archivelog 모드 및 Supplemental Logging 활성화(LogMiner 또는 Binary Reader 방식).

### 6.2 Dataproc Serverless & Flex Template 실행 CLI 예시

```bash
# 1) Dataproc Serverless로 클러스터 생성 없이 PySpark 배치 잡 즉시 실행
gcloud dataproc batches submit pyspark gs://my-code-bucket/etl_orders.py \
  --region=asia-northeast3 \
  --deps-bucket=gs://my-staging-bucket \
  --subnet=projects/my-proj/regions/asia-northeast3/subnetworks/data-subnet \
  --properties=spark.executor.instances=4,spark.sql.shuffle.partitions=200

# 2) Dataflow Flex Template으로 스트리밍 파이프라인 실행 (Streaming Engine 활성화)
gcloud dataflow flex-template run "orders-streaming-v2" \
  --template-file-gcs-location="gs://my-templates/orders_flex_spec.json" \
  --region=asia-northeast3 \
  --enable-streaming-engine \
  --max-workers=20 \
  --parameters="input_subscription=projects/my-proj/subscriptions/orders-sub,output_table=my-proj:dw.orders_stream"
```


### 6.3 Domain 2 최종 시험 직전 체크리스트 (Streaming & ETL Rules)

| 시험 키워드 (시나리오 단서) | 즉시 연결할 정답 패턴 |
| :--- | :--- |
| **"Pub/Sub 깨진 JSON(Poison Pill) 무한 재시도 방지"** | **Dead-Letter Topic (DLT)** + `max_delivery_attempts` |
| **"버그 수정 후 이미 Ack된 최근 3일치 Pub/Sub 재처리"** | **Pub/Sub Snapshot & Seek** (`retain_acked_messages`) |
| **"Dataflow 없이 Pub/Sub → BigQuery 단순 직통 적재"** | **Pub/Sub BigQuery Subscription** (또는 GCS Subscription) |
| **"모바일 오프라인 지연 이벤트 + 1시간 창 5분마다 중간 대시보드"** | **Event Time + Fixed Window(1h) + `AfterWatermark(early=5m)` + `allowed_lateness`** |
| **"Dataflow GroupByKey 워커 1대 병목 (Hot Key) / 상태 메모리 부족"** | **`withHotKeyFanout()`** + **Streaming Engine / Dataflow Shuffle** |
| **"운영 DB(MySQL/PG/Oracle) 부하 없이 실시간 BigQuery CDC 복제"** | **Datastream** (운영 DB 통째 컷오버 이전은 **DMS**) |
| **"기존 PySpark/Hadoop 최소 수정 + 유휴 비용 0원"** | **Dataproc Serverless** 또는 **Composer + Ephemeral 클러스터 + GCS** |
