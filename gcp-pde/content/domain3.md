# Domain 3: 데이터 저장 · 최적화 (Storing the Data — 20%)

> **도메인 핵심**: 이미 구축된 데이터 저장소(**BigQuery, Cloud Bigtable, Cloud Storage, Cloud Spanner**)의 **쿼리 레이턴시·스토리지 비용·컴퓨팅 슬롯 효율·하드웨어 병목(Hotspotting)**을 정량적으로 진단하고 튜닝하는 능력을 평가합니다. (공식 시험 비중 **20%** / CBT **400문항**)

---

## 1. BigQuery 스토리지 레이아웃 & 비용 최적화

### 1.1 BigQuery 내부 아키텍처 요약 (Capacitor · Dremel · Colossus)

BigQuery의 최적화 기법은 내부 스토리지-컴퓨팅 분리 구조에서 출발합니다.
- **Colossus**: Google의 분산 파일 시스템으로, 페타바이트급 데이터를 자동 복제·영속 저장합니다.
- **Capacitor**: 컬럼 단위(Columnar) 압축 포맷입니다. 각 컬럼 블록에 최소/최대값(Min/Max), 비트맵, 딕셔너리 인코딩 메타데이터를 저장하므로 **쿼리에 명시된 컬럼과 조건에 부합하는 블록만 선택적으로 읽어(Pruning)** I/O를 획기적으로 줄입니다.
- **Dremel & Jupiter**: 수천 개 슬롯(Slot, 가상 CPU+RAM 단위)이 Petabit급 Jupiter 네트워크를 통해 병렬 트리 실행 및 인메모리 셔플을 수행합니다.

### 1.2 Partitioning(파티셔닝) 3대 유형과 프루닝 전략

BigQuery에서 테이블을 논리적·물리적 분할(Partition)하면 쿼리의 `WHERE` 조건에 맞는 파티션만 읽어 **스캔 바이트(On-Demand 비용)와 슬롯 사용량(Capacity 성능)을 극적으로 절감**할 수 있습니다.

| 파티셔닝 유형 | 기준 컬럼 | 적합 상황 | 핵심 옵션 및 제약 |
| :--- | :--- | :--- | :--- |
| **Time-Unit Column** | `DATE`, `TIMESTAMP`, `DATETIME` | 이벤트 발생 시각 기준 로그/주문 분석 **(가장 권장)** | `HOUR`, `DAY`(기본), `MONTH`, `YEAR` 단위 선택 가능 |
| **Ingestion-Time** | `_PARTITIONTIME` (수집 시각) | 원천 데이터에 날짜 컬럼이 없거나 수집일 기준 만료 필요 시 | 가상 컬럼 `_PARTITIONDATE` / `_PARTITIONTIME`으로 필터링 |
| **Integer Range** | `INT64` (`RANGE_BUCKET`) | 고객 ID 범위, 우편번호, 연령대 등 숫자 구간 분할 | `GENERATE_ARRAY(start, end, interval)` 지정 |

- **필수 거버넌스 옵션**: `OPTIONS (require_partition_filter = true, partition_expiration_days = 365)`
  - 분석가가 `WHERE` 절에 파티션 조건을 빠뜨리고 실수로 50TB 전체를 스캔하는 사고를 **쿼리 실행 전 에러 차단**으로 예방하며, 만료된 파티션은 무료로 자동 삭제됩니다.
- **테이블당 파티션 상한**: 테이블당 최대 **10,000개** 파티션까지 허용됩니다(시간 단위 파티셔닝 시 약 416일분). 따라서 수십만 개 고유 고객 ID로 파티셔닝하면 한도 초과로 실패합니다.
- **치명적 프루닝 무력화 안티패턴**:
  - ❌ `WHERE DATE(created_at) = '2026-12-22'` → 파티션 컬럼 `created_at`을 함수로 감싸면 **전체 파티션을 스캔**합니다!
  - ❌ `WHERE event_date = (SELECT MAX(dt) FROM other_table)` → 동적 서브쿼리 결과에 의존하는 필터는 정적(Static) 사전 프루닝이 제한될 수 있으므로 가능하면 상수 또는 스크립팅 변수(`DECLARE max_dt DATE; SET max_dt = ...`)로 분리해 동적 파티션 프루닝을 유도해야 합니다.
  - ✅ `WHERE created_at >= '2026-12-22 00:00:00' AND created_at < '2026-12-23 00:00:00'` → 정확한 **Partition Pruning** 작동!

### 1.3 Clustering(클러스터링) — 최대 4개 컬럼 자동 정렬

파티셔닝이 거대한 서랍을 날짜별로 나누는 것이라면, 클러스터링(`CLUSTER BY col1, col2, col3, col4`)은 서랍 내부의 파일을 특정 컬럼 값 순서대로 정렬해 **스토리지 블록 메타데이터(Min/Max 범위) 프루닝**을 수행합니다.

- **핵심 특징**:
  1. **최대 4개 컬럼**까지 지정 가능하며, **선행 컬럼 순서가 매우 중요**합니다. `CLUSTER BY country, user_id`로 설정했을 때 `WHERE country = 'KR' AND user_id = 'U123'`는 최고 성능이 나오지만, `WHERE user_id = 'U123'`만 필터링하면 프루닝 효율이 크게 떨어집니다.
  2. **고카디널리티 해결**: `user_id`, `transaction_id`, `sku`처럼 고유값이 수백만 개인 컬럼은 파티셔닝 대신 **날짜 파티셔닝 + 고카디널리티 컬럼 클러스터링** 조합이 정답입니다.
  3. **무료 자동 재클러스터링**: 데이터 스트리밍 유입이나 DML로 정렬이 흐트러지면 BigQuery가 백그라운드에서 **무료로 자동 재정렬(Re-clustering)**을 수행합니다.
  4. **비용 예측 주의**: On-Demand 환경에서 쿼리 실행 전 Dry-Run 예측 바이트는 파티셔닝 절감분만 반영하고 클러스터링 절감분은 실행 전 표시하지 못하지만, **실제 쿼리 완료 후 청구되는 바이트는 클러스터 프루닝만큼 확실히 줄어듭니다**.

```sql
CREATE TABLE `project.analytics.events` (
  event_ts TIMESTAMP,
  country STRING,
  event_type STRING,
  user_id STRING,
  payload JSON
)
PARTITION BY DATE(event_ts)
CLUSTER BY country, event_type, user_id
OPTIONS (
  require_partition_filter = TRUE,
  partition_expiration_days = 730
);
```

### 1.4 BigQuery 스토리지 과금 모델: Logical vs Physical & Long-Term Storage

1. **Active vs Long-Term Storage (자동 50% 할인)**
   - 어떤 테이블이나 **특정 파티션**이 **연속 90일 동안 수정(`INSERT`, `UPDATE`, `DELETE`, `MERGE`, `LOAD`)되지 않으면** 자동으로 **Long-Term Storage** 등급으로 전환되어 **스토리지 요금이 50% 자동 할인**됩니다.
   - 주의: 데이터 조회(`SELECT`)는 수정이 아니므로 할인이 유지됩니다! 반면 테이블 전체에 `UPDATE`를 1회라도 실행하면 모든 파티션의 90일 카운터가 0으로 초기화됩니다.
2. **Logical Bytes vs Physical Bytes 과금 (데이터셋 단위 선택)**
   - **Logical Billing**: 비압축 논리 크기 기준으로 과금 (Time Travel 및 Fail-safe 저장 공간 무료 포함).
   - **Physical Billing**: Capacitor 압축 후 **실제 디스크 물리 바이트** 기준으로 과금. 로그·시계열처럼 중복 패턴이 많아 압축률(예: 5:1 ~ 10:1)이 높은 데이터셋은 스토리지 비용을 **50~80% 이상 절감**할 수 있습니다.
   - **함정**: Physical 과금은 **Time Travel(기본 7일, 최소 2일 조정 가능)과 Fail-safe(추가 7일)에 보관되는 물리 스냅샷 바이트도 모두 과금**합니다! 따라서 매일 수억 행을 `UPDATE`/`DELETE`로 덮어쓰는 테이블은 스냅샷 오버헤드가 폭증해 Logical 과금이 더 저렴할 수 있습니다.

```sql
-- 데이터셋 내 테이블별 Logical vs Physical 스토리지 비용 비교 진단 쿼리
SELECT
  table_name,
  ROUND(active_logical_bytes / POW(1024, 3), 2) AS active_logical_gib,
  ROUND(long_term_logical_bytes / POW(1024, 3), 2) AS longterm_logical_gib,
  ROUND(active_physical_bytes / POW(1024, 3), 2) AS active_physical_gib,
  ROUND(time_travel_physical_bytes / POW(1024, 3), 2) AS timetravel_physical_gib,
  SAFE_DIVIDE(active_logical_bytes + long_term_logical_bytes, active_physical_bytes) AS compression_ratio
FROM `region-us`.INFORMATION_SCHEMA.TABLE_STORAGE
WHERE table_schema = 'analytics'
ORDER BY active_logical_bytes DESC;
```

### 1.5 BigLake · External Tables · Materialized Views · BI Engine

| 기능 | 저장 위치 | 보안 & 거버넌스 | 성능 가속 원리 | 최적 사용처 |
| :--- | :--- | :--- | :--- | :--- |
| **Standard External Table** | GCS / Drive / Bigtable | **제한적** (행/열 보안 미지원, 파일 접근 권한 필요) | 캐싱 없음 (매번 GCS 읽기) | 일회성 GCS 원시 CSV/JSON 조회 |
| **BigLake Table** | GCS / S3 / Azure (Parquet, Iceberg, ORC) | **완전 지원** (Policy Tag 열 보안, Row Access 행 보안, Cloud Resource Connection 위임) | **메타데이터 캐싱**으로 BigQuery 네이티브에 근접한 속도 | 데이터 이동 없는 **오픈 레이크하우스 통합 보안·분석** |
| **Materialized View** | BigQuery 내부 (자동 관리) | 원본 테이블 보안 준수 | **사전 집계 결과 저장 + 자동 증분 갱신 + 스마트 쿼리 리라이트** | 수백만 회 반복 호출되는 동일 대시보드 집계 (`SUM`, `COUNT`) |
| **BI Engine** | BigQuery 인메모리 예약 (RAM) | BigQuery 권한 그대로 상속 | 벡터화 인메모리 실행 엔진으로 **서브초(<1s)** 응답 | Looker / Looker Studio 대시보드 동시 다중 사용자 초고속 서빙 |

> **BI Engine 제약 주의**: BI Engine은 `JOIN`, 중첩 데이터(`UNNEST`), 복잡한 JavaScript UDF가 과도하게 포함된 쿼리에서는 인메모리 가속을 건너뛰고 일반 BigQuery 슬롯 실행으로 Fallback합니다. 따라서 BI Engine을 최대 활용하려면 대시보드용 테이블을 사전에 **단일 비정규화 테이블(OBT) 또는 Materialized View**로 단순화하는 것이 좋습니다.

---

## 2. BigQuery 쿼리 성능 튜닝 & 장애 진단

### 2.1 비용 폭탄 방지 & SQL 안티패턴 교정

1. **`SELECT *` 및 `LIMIT` 함정**:
   - 행 기반 RDBMS와 달리 열기반 BigQuery에서는 `SELECT * FROM big_table LIMIT 10`을 실행해도 **모든 컬럼의 전체 바이트를 스캔한 뒤 마지막에 10줄만 출력**하므로 풀 스캔 요금이 그대로 부과됩니다.
   - 해결책: 필요한 컬럼만 명시하고, 데이터 샘플 확인 시에는 무료인 **BigQuery Preview 탭(또는 `tabledata.list` API)**을 사용하며, 테스트 시 `Maximum bytes billed` 안전 한도를 설정합니다.
2. **CTE (`WITH` 절) 중복 실행 함정**:
   - SQL 가독성을 위해 쓰는 `WITH cte AS (...)` 블록을 하위 쿼리에서 2번 이상 `JOIN`하거나 참조하면 BigQuery 옵티마이저가 `cte`를 매번 **재계산(Re-evaluate)**할 수 있습니다. 무거운 중간 결과는 **임시 테이블(`CREATE TEMP TABLE`)**이나 영구 스테이징 테이블로 실체화(Materialize)해야 합니다.
3. **셀프 조인(Self-Join) 대신 윈도우 함수 / `ARRAY_AGG` 활용**:
   - 각 고객의 "가장 최근 주문 1건"을 구할 때 `MAX(order_ts)` 서브쿼리와 원본 테이블을 `JOIN`하면 테이블을 2번 스캔합니다.
   - 대신 **`QUALIFY ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_ts DESC) = 1`** 또는 **`ARRAY_AGG(STRUCT(...) ORDER BY order_ts DESC LIMIT 1)[OFFSET(0)]`** 를 사용하면 **단 1회 테이블 스캔(Single Pass)**으로 끝납니다!
4. **JavaScript UDF 대신 SQL UDF / 정규표현식 최소화**:
   - JS UDF는 V8 샌드박스 직렬화 오버헤드가 커서 슬롯 소모가 극심합니다. 문자열 파싱은 내장 SQL 함수(`SPLIT`, `JSON_VALUE`, `LIKE`)를 우선 사용하세요.

### 2.2 대규모 JOIN 최적화 · Skew 완화 · 근사 집계

- **JOIN 순서**: BigQuery는 기본적으로 큰 테이블을 **왼쪽(`FROM`)**, 작은 테이블을 **오른쪽(`JOIN`)**에 배치할 때 작은 테이블을 각 슬롯에 **브로드캐스트(Broadcast Join)**하여 거대 셔플을 피합니다.
- **Data Skew & `Resources exceeded`**:
  - 특정 조인 키(예: `user_id IS NULL` 또는 기본값 `'-1'`)에 데이터가 수천만 건 몰리면 단일 슬롯 메모리 한도를 초과해 `Resources exceeded during query execution` 에러가 발생합니다.
  - 해결책: 조인 전 `WHERE user_id IS NOT NULL`로 편중 키를 사전 필터링하거나, 별도 쿼리로 분리 처리합니다.
- **근사 집계 (`APPROX_COUNT_DISTINCT`, `APPROX_QUANTILES`, `APPROX_TOP_COUNT`)**:
  - 수억 건의 고유 사용자 수(`COUNT(DISTINCT user_id)`)나 중앙값(`PERCENTILE_CONT`)을 정확히 계산하려면 모든 값을 단일 파티션/메모리에 정렬·셔플해야 해 리소스가 고갈됩니다.
  - 약 **1% 내외 오차가 허용되는 웹 트래픽/DAU/백분위 대시보드**에서는 HyperLogLog++ 기반 **`APPROX_COUNT_DISTINCT(user_id)`** 또는 **`APPROX_QUANTILES(latency, 100)[OFFSET(99)]`** 를 사용해 속도와 메모리를 수십 배 개선합니다. *(단, 금융 정산·과금 등 100% 정확도가 필수인 곳에는 사용 금지!)*

### 2.3 Search Index · Vector Index & Time Travel 복구

- **Search Index (`CREATE SEARCH INDEX`)**: 비정형 JSON이나 대용량 텍스트 로그에서 특정 UUID·IP·에러 토큰을 빠르게(`SEARCH(log_col, 'err_503')`) 찾을 때 풀 스캔 없이 역인덱스로 초 단위 검색합니다. (보통 테이블 크기 10GB 이상에서 효과 발휘)
- **Vector Index (`CREATE VECTOR INDEX`)**: LLM 임베딩 배열(`ARRAY<FLOAT64>`)에 대해 ScaNN/IVF 기반 근사 최근접 이웃 검색(`VECTOR_SEARCH`)을 가속합니다.
- **Time Travel vs Fail-safe**:
  - 실수로 테이블을 `DROP`하거나 `DELETE`/`UPDATE`로 덮어썼을 때, **기본 7일(테이블/데이터셋 옵션으로 2~7일 설정 가능)** 이내라면 `SELECT * FROM table FOR SYSTEM_TIME AS OF TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)` 또는 `bq cp table@-3600000 restored_table`로 셀프 즉시 복구가 가능합니다.
  - Time Travel 기간이 지난 후 **추가 7일간은 Fail-safe** 기간으로 Google Cloud 지원팀을 통해서만 비상 복구가 가능하며, 총 14일이 지나면 영구 삭제됩니다.

### 2.4 `INFORMATION_SCHEMA` & Execution Plan 기반 워크로드 감사

성능이 느리거나 비용이 급증할 때는 감으로 추측하지 말고 리전 단위 `INFORMATION_SCHEMA`를 조회합니다.

```sql
-- 최근 7일간 가장 많은 스캔 비용/슬롯을 소모한 상위 10개 쿼리 추적
SELECT
  job_id,
  user_email,
  ROUND(total_bytes_billed / POW(1024, 4), 3) AS billed_tib,
  ROUND(total_slot_ms / 1000 / 60, 2) AS slot_minutes,
  TIMESTAMP_DIFF(end_time, start_time, SECOND) AS duration_sec,
  SUBSTR(query, 1, 120) AS query_snippet
FROM `region-us`.INFORMATION_SCHEMA.JOBS_BY_PROJECT
WHERE creation_time >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
  AND job_type = 'QUERY'
  AND state = 'DONE'
ORDER BY total_bytes_billed DESC
LIMIT 10;
```

- **Execution Details 4단계 병목 판독**:
  - **Wait 시간 긴 경우**: 슬롯 경합(Slot Contention) → Reservation 슬롯 증설 또는 스케줄 분산.
  - **Read 시간 긴 경우**: 파티션/클러스터링 미적용, `SELECT *` → 프루닝 최적화.
  - **Compute 시간 긴 경우**: 복잡한 정규표현식(`REGEXP_*`), 무거운 JavaScript UDF → 네이티브 SQL 함수 전환.
  - **Write / Shuffle Spill to Disk 발생**: 셔플 메모리 초과 → `JOIN` 전 사전 필터링, `APPROX_*` 활용, 불필요한 `ORDER BY` 제거.

---

## 3. Cloud Bigtable Row-Key 설계 & Hotspotting 방지

Cloud Bigtable은 **행 키(Row Key)의 사전식 순서(Lexicographical Order)**로 데이터를 정렬해 여러 태블릿(Tablet) 노드 서버에 분산 저장합니다. 따라서 **Row Key 설계가 Bigtable 성능의 90%**를 결정합니다.

### 3.1 Hotspotting 유발 안티패턴 vs 올바른 Row Key 패턴

| 안티패턴 (Hotspotting 발생!) | 왜 문제가 되는가? | 권장 해결 패턴 (Best Practice) |
| :--- | :--- | :--- |
| **정방향 타임스탬프 선두**<br>(`202612220800#sensor1`) | 현재 시각이 항상 맨 끝이므로 **모든 실시간 쓰기가 마지막 단일 태블릿/노드 1대에 집중**됨 | **고카디널리티 접두사 + 역타임스탬프**: `sensor1#797387779199` (또는 `device_type#device_id#reverse_ts`) |
| **단조 증가 순차 ID**<br>(`00001`, `00002`, `00003`...) | 신규 가입자/주문이 항상 테이블 끝에 몰려 노드 증설 효과가 0이 됨 | **해시 프리픽스(Salting)** (`hash(id)%16#id`) 또는 **UUIDv4 / Reverse ID** |
| **정방향 도메인 이름**<br>(`com.google.mail`, `com.google.docs`) | 같은 상위 도메인이 한 노드에 몰림 | **도메인 역순(Reverse Domain)**: `mail.google.com`, `docs.google.com` |
| **저카디널리티 값 선두**<br>(`KR#...`, `US#...`) | 전체 트래픽의 80%가 특정 국가(`US`) 노드 1~2대에 쏠림 | 국가 대신 **`user_id` 또는 해시 버킷을 선두**에 배치 |

> **Reverse Timestamp 공식**: `Long.MAX_VALUE - epoch_millis` (또는 `9999999999999 - timestamp_ms`). 이렇게 하면 가장 최신 데이터가 사전순으로 **각 기기 키 블록의 맨 앞**에 저장되므로 "특정 센서의 최근 100건 조회" 시 `LIMIT 100` 스캔이 단 몇 밀리초 만에 끝납니다!

### 3.2 Key Visualizer 히트맵 진단 & Compaction 내부 동작

Bigtable의 **Key Visualizer**는 시간(가로축)과 Row Key 범위(세로축)에 따른 CPU/읽기/쓰기 부하를 히트맵으로 보여줍니다.
- **정상 균등 분산**: 전체 세로축에 걸쳐 고르고 어두운 톤이 퍼져 있습니다.
- **밝은 수평 밴드 (Bright Horizontal Band)**: 특정 좁은 Row Key 범위에 트래픽이 폭발하는 **Hotspot** 상태입니다(단일 사용자 봇 공격, 순차 키 집중).
- **대각선 줄무늬 (Diagonal Line)**: 배치 작업이 테이블 처음부터 끝까지 **순차 전체 스캔(Full Table Scan)**을 수행하고 있음을 의미합니다.
- **읽기 지연 + 낮은 데이터량 (Tombstones)**: 대량의 행을 삭제한 직후 삭제 마커(Tombstone)를 건너뛰며 스캔할 때 발생하며, 백그라운드 **Major Compaction**이 완료되면 해소됩니다.
- **CPU 권장 임계치 & 오토스케일링**:
  - 단일 클러스터 인스턴스 권장 최대 CPU 활용률은 **70%**, 다중 클러스터 복제 인스턴스는 장애 페일오버 여유분을 위해 **50%** 이하로 유지하도록 **Bigtable Autoscaling**을 설정합니다.
  - 주의: 노드를 증설해도 Bigtable이 태블릿을 재분산(Load Balancing)하는 데 **최대 수십 분(보통 10~20분)**이 걸릴 수 있으므로 급격한 트래픽 스파이크(예: 블랙프라이데이) 직전에는 미리 워밍업/증설해야 합니다.

### 3.3 Column Family · Garbage Collection · SSD vs HDD · App Profile

1. **Column Family & GC 정책**:
   - 함께 자주 조회하는 컬럼들만 묶어 **테이블당 Column Family 100개 미만**(보통 1~5개)으로 유지합니다.
   - Bigtable은 각 셀에 타임스탬프 버전 이력을 저장하므로, **`max_versions = 1`** 또는 **`max_age = 30d`** 같은 Garbage Collection(GC) 정책을 설정해 불필요한 과거 버전이 스토리지와 Compaction 성능에 미치는 악영향을 차단해야 합니다.
2. **SSD vs HDD 선택**:
   - **SSD (기본 권장)**: 랜덤 단일 키 읽기(<10ms SLA), 실시간 피처 서빙, 높은 QPS 워크로드.
   - **HDD**: 대용량(수십~수백 TB) 콜드 시계열 아카이브, 순차 배치 스캔 전용(랜덤 읽기 속도는 SSD 대비 수십 배 느리므로 온라인 API 서빙 절대 금지).
3. **다중 클러스터 복제 & App Profile 라우팅**:
   - 실시간 서비스 서빙과 무거운 Dataflow/Spark 배치 스캔을 동시에 수행하면 서빙 P99 지연이 튀게 됩니다.
   - 인스턴스 내 **Cluster A(실시간 서빙용)**와 **Cluster B(배치 분석/백업용)**로 비동기 복제하고, App Profile에서 실시간 앱에는 **Single-Cluster Routing(Cluster A, 강한 Read-Your-Own-Writes 일관성)** 또는 고가용성 Multi-Cluster Routing을, 분석 잡에는 **Single-Cluster Routing(Cluster B)**을 할당해 워크로드를 완벽히 격리합니다.

---

## 4. Cloud Storage & Cloud Spanner 최적화

### 4.1 Cloud Storage 스토리지 클래스 · Lifecycle · Autoclass

| 스토리지 클래스 | 가용성/내구성 | 최소 보관 기간 | 검색(Retrieval) 비용 | 최적 용도 |
| :--- | :--- | :---: | :---: | :--- |
| **Standard** | 99.99% (멀티리전) | **없음** | **무료** | 상시 접근 핫 데이터, 분석 레이크, 스트리밍 적재 |
| **Nearline** | 월 1회 이하 접근 | **30일** | GB당 과금 | 월간 백업, 30일 이상 묵은 리포팅 아카이브 |
| **Coldline** | 분기 1회 이하 접근 | **90일** | GB당 과금 (높음) | 분기별 감사 데이터, 재해 복구(DR) 백업 |
| **Archive** | 연 1회 이하 접근 | **365일** | GB당 과금 (최고) | 7년 법적 규제 보관(금융/의료 장기 아카이브) |

- **시험 함정 (Early Deletion Fee & Retrieval Fee)**: 최소 보관 기간(예: Archive 365일)이 지나기 전에 객체를 삭제하거나 덮어쓰면 **남은 일수만큼의 조기 삭제 수수료**가 부과됩니다. 또한 매일 읽는 분석 파일을 싸다는 이유로 Coldline/Archive에 두면 검색 요금이 저장 절감분을 초과합니다.
- **Autoclass vs Lifecycle**:
  - 접근 주기가 일정하다면(예: 30일 후 Nearline, 90일 후 Coldline) **Object Lifecycle Management** 규칙이 정석입니다.
  - 데이터의 향후 접근 빈도를 예측할 수 없다면 버킷에 **Autoclass**를 활성화합니다. Autoclass는 접근 빈도에 따라 자동으로 Standard ↔ Nearline ↔ Coldline ↔ Archive 간 전환을 수행하며 **조기 삭제 수수료와 검색 수수료를 면제**해 줍니다.

### 4.2 레이크하우스 파일 최적화 (Small Files Problem & 비분할 압축)

- **Small Files Problem**: Dataflow/IoT가 매 10초마다 5KB짜리 JSON/Parquet 파일을 수백만 개씩 GCS에 생성하면, BigQuery/BigLake/Spark가 쿼리할 때마다 수백만 번의 파일 메타데이터 조회(List/Open I/O)가 발생해 성능이 붕괴합니다.
  - **해결책**: 주기적 배치 컴팩션(Compaction) 잡을 돌려 **100MB ~ 1GB 크기의 Apache Parquet 또는 ORC 파일**로 병합하고 Hive 파티션 경로(`/dt=2026-12-22/`)로 저장합니다.
- **비분할 압축(Non-splittable GZIP) 함정**: 하나의 거대한 20GB CSV.gz 파일은 여러 워커가 쪼개서 병렬 읽기(Splittable)할 수 없어 단일 코어 병목이 됩니다. 대용량 병렬 처리를 위해서는 **Parquet(Snappy/ZSTD)**, **Avro**, 또는 256MB~1GB 단위로 분할 저장된 파일을 사용해야 합니다.

### 4.3 Cloud Spanner 성능 튜닝 (핫스팟 방지 · Secondary Index · Stale Read · TTL)

1. **기본 키 핫스팟 방지**: Spanner도 Bigtable과 마찬가지로 키 범위 기반 Split을 사용하므로 **`AUTO_INCREMENT` / 순차 정수 PK**를 쓰면 마지막 Split에 쓰기 집중(Hotspotting)이 발생합니다.
   - 해결책: **UUIDv4**, **Bit-Reversed Positive Sequence** (자동 생성 시퀀스의 비트를 뒤집어 분산), 또는 복합 키 해싱을 사용합니다.
2. **Secondary Index & `STORING` 절 (Covering Index)**:
   - 기본 키가 아닌 컬럼(`email`) 조회가 빈번하면 `CREATE INDEX UsersByEmail ON Users(email) STORING (name, status)`를 생성합니다. `STORING`에 자주 함께 조회하는 컬럼을 포함시키면 기본 테이블로 Back-join 할 필요 없이 **인덱스 스캔만으로 쿼리가 완료**됩니다.
3. **Stale Reads (`READ_ONLY_STALENESS`)**:
   - Strong Read는 Paxos 합의와 TrueTime 검증을 거쳐 최신 상태를 보장하지만 원거리 리전 읽기 시 지연이 발생합니다.
   - 분석 대시보드나 상품 카탈로그처럼 **10~15초 전 스냅샷**을 읽어도 무방한 조회에는 **Exact Staleness** 또는 **Bounded Staleness**(`15s`)를 사용하면 리더 합의 없이 **가장 가까운 로컬 읽기 전용 복제본에서 락 없이 초고속 응답**이 가능합니다.
4. **대량 삭제 최적화 (Partitioned DML & Row Deletion Policy)**:
   - 수억 건을 단일 `DELETE FROM` 트랜잭션으로 지우면 Spanner 트랜잭션 변경 제한(Mutations Limit, 약 40,000~80,000개)을 초과합니다.
   - 주기적 수동 정리는 **Partitioned DML**을, 오래된 데이터의 자동 만료는 테이블 DDL에 **`ROW DELETION POLICY (OLDER_THAN(created_at, INTERVAL 90 DAY))`**(TTL)를 선언합니다.
5. **Spanner Change Streams**: Spanner 테이블의 실시간 변경 이벤트를 캡처해 Dataflow 커넥터로 BigQuery나 Pub/Sub으로 스트리밍합니다. *(타 DB용 Datastream이 아니라 Spanner 네이티브 Change Streams를 쓰는 점에 유의!)*

---

## 5. Domain 3 실전 시나리오 케이스 스터디

### 케이스 1: BigQuery 월간 요금 5배 급증 원인 진단 및 해결
- **상황**: 마케팅 분석팀이 50TB `clickstream` 테이블(`ts TIMESTAMP`, `user_id STRING`, `url STRING`)을 매일 대시보드와 애드혹 SQL로 조회하면서 On-Demand 과금이 월 5배 폭증함.
- **진단**: `INFORMATION_SCHEMA.JOBS_BY_PROJECT` 확인 결과 `WHERE DATE(ts) = CURRENT_DATE()` 조건(파티션 프루닝 무력화)과 `SELECT * ... LIMIT 100` 패턴이 반복되고 있었음.
- **정답 조치**:
  1. `DATE(ts)` 기준 일별 파티셔닝 + `CLUSTER BY country, user_id` 적용 및 `require_partition_filter = TRUE` 설정.
  2. 쿼리 조건을 `ts >= TIMESTAMP(CURRENT_DATE())` 범위 필터로 수정하고, 대시보드 집계 쿼리는 **Materialized View + BI Engine**으로 전환.
  3. 90일 이상 수정 없는 과거 파티션의 **Long-Term Storage 50% 할인**과 데이터셋 **Physical Storage Billing** 전환 검토.

### 케이스 2: Bigtable 노드 3대 → 15대 증설에도 지연 시간 개선 실패
- **상황**: IoT 센서 10만 대의 초당 20만 건 측정치를 Bigtable에 적재 중인데, 노드를 5배 늘려도 쓰기 지연이 줄지 않고 Key Visualizer에서 맨 아래 행 범위에 **밝은 수평 밴드**가 보임.
- **원인**: Row Key를 `timestamp_ms#sensor_id` 형태로 설계해 모든 최신 쓰기가 마지막 단일 태블릿에만 몰리는 **Hotspotting** 발생!
- **정답 조치**: Row Key를 **`sensor_id#(Long.MAX_VALUE - timestamp_ms)`** (고카디널리티 센서 ID 선두 + Reverse Timestamp)로 재설계해 모든 태블릿과 노드 15대에 부하를 균등 분산시킵니다.


---

## 6. Domain 3 스토리지·성능 튜닝 실전 체크리스트 & CLI

### 6.1 BigQuery Editions 슬롯 오토스케일링 및 Reservation 격리 전략

On-Demand(스캔 TB당 과금)에서 대규모 상시 운영 환경으로 넘어가면 **BigQuery Editions** 기반의 Reservation 관리가 핵심 시험 주제가 됩니다.

- **Baseline Slots + Max Slots (Autoscale)**:
  - 상시 80% 시간 동안 최소 100 슬롯이 필요하다면 Baseline을 100으로 두고, 피크 시간(오전 9시 출근 대시보드 폭주)을 대비해 Max Reservation을 500으로 설정하면 **100~500 구간을 1분 단위(최소 1분 과금, 50/100 슬롯 증분)로 자동 확장·축소**합니다.
- **워크로드 격리 (Assignments)**:
  - 중요도 높은 CEO/결제 대시보드 프로젝트와 무거운 애드혹 데이터 탐색 프로젝트를 서로 다른 Reservation에 배정하면, 분석가의 무거운 쿼리가 BI 대시보드 슬롯을 뺏어 **대시보드 타임아웃을 유발하는 Noisy Neighbor 문제**를 원천 차단할 수 있습니다.
  - 또한 `Idle Slot Sharing`을 켜두면 대시보드 Reservation이 한가한 새벽 시간에 남는 슬롯을 배치 ETL Reservation이 무료로 빌려 써서 전체 클러스터 활용률을 극대화할 수 있습니다.

### 6.2 `cbt` (Bigtable CLI) & `bq` / `gcloud storage` 핵심 운영 명령어

```bash
# 1) Bigtable Garbage Collection(GC) 정책 설정: 최근 1개 버전만 유지 & 30일 이상 셀 자동 만료
cbt -project=my-proj -instance=iot-prod setgcpolicy metrics cf1 "maxversions=1 or maxage=30d"

# 2) Bigtable 테이블의 최근 10개 Row Key와 값 빠르게 샘플링 점검 (Hotspot/키 포맷 검증)
cbt -project=my-proj -instance=iot-prod read metrics count=10

# 3) BigQuery Time Travel: 실수로 30분 전 삭제된 테이블을 새 테이블로 즉시 복원
bq cp my_dataset.orders@-1800000 my_dataset.orders_restored

# 4) Cloud Storage 버킷에 Autoclass 활성화 (예측 불가 접근 패턴 비용 자동 최적화)
gcloud storage buckets update gs://my-datalake-bucket --enable-autoclass
```

### 6.3 BigQuery 스키마 설계 및 저장소 선택 최종 점검표

- **테이블 크기가 1GB 미만인 소형 테이블**에 파티셔닝과 클러스터링을 무리하게 걸면 오히려 수천 개의 초소형 메타데이터 파일이 생겨(Over-partitioning) 쿼리 오버헤드가 커집니다. 파티셔닝/클러스터링은 **보통 파티션당 최소 1GB 이상(총 수십 GB~PB 테이블)** 일 때 효과가 극대화됩니다.
- **GCS Retention Policy & Bucket Lock**: 금융·감사 규정상 특정 기간(예: 7년) 동안 관리자가 실수나 악의로도 로그 파일을 삭제·수정할 수 없게 WORM(Write-Once-Read-Many)을 강제하려면 버킷에 **Retention Policy**를 설정한 뒤 **Lock**을 겁니다. *(단, Lock을 걸면 기간 단축이나 해제가 영구 불가능하므로 주의!)*


### 6.4 Domain 3 최종 시험 직전 체크리스트 (Storage & Performance Rules)

| 시험 키워드 (시나리오 단서) | 즉시 연결할 정답 패턴 |
| :--- | :--- |
| **"BigQuery `SELECT * LIMIT 10` 비용 폭탄"** | 필요한 컬럼만 명시 + 무료 **Preview** + `require_partition_filter = TRUE` |
| **"BigQuery `WHERE DATE(ts) = ...` 실행 시 풀 스캔 발생"** | 함수 래핑 제거 → 범위 조건(`ts >= ... AND ts < ...`)으로 **Partition Pruning** 복구 |
| **"고카디널리티(`user_id`) 조회 최적화"** | 날짜 **Partitioning** + `CLUSTER BY country, user_id` (최대 4개 컬럼) |
| **"90일 미수정 데이터 자동 비용 절감 + 고압축 로그"** | **Long-Term Storage (자동 50% 할인)** + **Physical Storage Billing** |
| **"GCS 오픈 포맷(Iceberg/Parquet)에 행/열 보안 + 캐싱"** | **BigLake Table** (일반 External Table 대신 사용) |
| **"Bigtable Key Visualizer 밝은 수평 밴드(Hotspot)"** | 정방향 Timestamp/순차 ID 제거 → **Reverse Timestamp / Salting / Reverse Domain** |
| **"GCS에 수백만 개 10KB 소형 파일로 쿼리 지연"** | 주기적 **100MB~1GB Parquet 컴팩션** (비분할 GZIP 대신 Parquet/Avro) |
