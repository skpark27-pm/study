# Domain 2: Data Store Management (26%)

> **출제 비중**: 26% (2,000문항 CBT 중 520문항)  
> **핵심 역량**: S3 데이터 레이크 스토리지/포맷/수명주기 최적화, Amazon Redshift 아키텍처(RA3/Serverless/DISTKEY/SORTKEY/Spectrum/Zero-ETL), 목적별 NoSQL·검색·시계열·그래프 DB 선택, Glue Data Catalog 관리

Domain 2는 수집·변환된 데이터를 **"어디에(Purpose-Built Store), 어떤 포맷과 파티션 구조로, 어떤 비용 계층에 저장하고 인덱싱해야 쿼리 성능과 비용을 모두 잡을 수 있는가"**를 집중 평가합니다.

---

## 2.1 Amazon S3 데이터 레이크 저장소 & 파일 최적화

### 2.1.1 S3 파티셔닝(Partitioning) & Partition Projection

S3 데이터 레이크 위에 구축된 Amazon Athena, Redshift Spectrum, EMR, Glue는 쿼리의 `WHERE` 절 조건을 보고 관련 없는 S3 폴더(Prefix)를 아예 읽지 않는 **파티션 프루닝(Partition Pruning)**으로 성능과 비용을 극적으로 개선합니다.

- **적정 파티션 키 설계 원칙**:
  - **좋은 예**: `year=2026/month=12/day=22/`, `region=kr/year=2026/month=12/` (쿼리 필터에 자주 쓰이고 적당한 카디널리티를 가짐).
  - **나쁜 예 (안티패턴)**: `user_id=100234/`, `timestamp=2026-12-22T08:15:32Z/`처럼 카디널리티가 수백만 개인 컬럼을 파티션 키로 잡으면 폴더당 1 KB짜리 초소형 파일이 수백만 개 생성되어 메타데이터 리스팅 시간만 수십 분이 걸립니다.
- **S3 Prefix 분산 성능 참고**: S3는 현재 단일 Prefix당 **초당 3,500 PUT/COPY/POST/DELETE 및 5,500 GET/HEAD 요청**을 지원하며, Prefix 깊이를 늘릴 때마다 자동으로 병렬 처리량이 확장됩니다.
- **Athena Partition Projection (고속 파티션 계산)**:
  - 일별·시간별 파티션이 수십만 개로 늘어나면 Glue Data Catalog에서 `GetPartitions` API를 호출하는 계획 시간(Planning Time)이 실제 쿼리 실행 시간보다 길어지고, 매일 `MSCK REPAIR TABLE`이나 Glue Crawler를 돌리는 비용이 커집니다.
  - **해결책**: 테이블 속성(`TBLPROPERTIES`)에 파티션 범위와 경로 패턴(`projection.enabled = true`, `projection.date.type = date`, `storage.location.template`)을 선언하면 **Glue Catalog나 Crawler 없이도 Athena가 S3 경로를 인메모리로 즉시 계산**해 스캔합니다.
  - **주의**: Partition Projection은 날짜, 정수 범위, 고정 ENUM처럼 **규칙적으로 예측 가능한 키**에만 사용할 수 있으며, S3에 해당 날짜 폴더가 비어 있어도 경로 탐색을 시도할 수 있습니다.

### 2.1.2 파일 포맷 & 압축 알고리즘 선택 매트릭스

| 포맷 | 구조 | 스키마 진화 | Splittable(분할 병렬) | 최적 용도 (시험 포인트) |
| :--- | :---: | :---: | :---: | :--- |
| **Apache Parquet** | **컬럼형(Columnar)** | 좋음 (열 추가) | **예** (Row Group 단위) | **Athena, Glue, EMR, Redshift Spectrum 표준 포맷** (특정 컬럼만 읽는 집계 분석에 압도적 유리) |
| **Apache ORC** | **컬럼형(Columnar)** | 좋음 | **예** (Stripe 단위) | Hive/Presto/Trino 기반 높은 압축률과 **Predicate Pushdown(Min/Max 통계)** 극대화 |
| **Apache Avro** | **행 기반(Row-based)** | **최상** | **예** (블록 단위) | **Kinesis/MSK/Schema Registry 스트리밍 직렬화** 및 레코드 전체를 읽는 write-heavy 파이프라인 |
| **JSON / CSV** | **텍스트 행 기반** | 유연함 / 취약 | 비압축·BZIP2만 가능 (**GZIP 불가!**) | Raw(Bronze) 원본 랜딩 전용. 분석(Silver/Gold) 단계에서는 반드시 Parquet/ORC로 변환 |

- **압축 코덱(Compression Codec) 선택**:
  - **Snappy**: 압축률은 중간이나 **압축 해제 속도가 매우 빠름**. Parquet/ORC 내부 블록 압축과 함께 사용 시 파일 전체가 Splittable을 유지함 (Spark/Athena 기본 권장).
  - **ZSTD (Zstandard)**: Snappy 수준의 빠른 해제 속도와 GZIP에 가까운 높은 압축률을 동시에 제공해 최근 Parquet/Iceberg 권장 표준.
  - **GZIP**: 압축률은 높으나 **분할 읽기(Splittable) 불가**! 10 GB짜리 `.csv.gz` 파일 1개를 Spark/Glue에 넣으면 워커가 100대 있어도 단 1개 코어만 그 파일을 읽는 병목이 발생합니다.
  - **BZIP2**: Splittable하나 CPU 압축/해제 속도가 극단적으로 느려 실시간/고성능 분석에는 비권장.

### 2.1.3 S3 스토리지 클래스 · Intelligent-Tiering · Lifecycle · Object Lock

| 스토리지 클래스 | 최소 보관 기간 | 최소 과금 크기 | 검색(Retrieval) 비용 | 시험 선택 기준 |
| :--- | :---: | :---: | :---: | :--- |
| **S3 Standard** | 없음 | 없음 | 무료 | 빈번히 접근하는 활성 데이터 레이크(Hot/Silver/Gold) |
| **S3 Express One Zone** | 없음 | 없음 | 무료 (GB당 비용) | 단일 AZ 내 **한 자릿수 밀리초(Single-digit ms)** 초고속 읽기/쓰기 (분산 ML 학습, 초저지연 분석 캐시) |
| **S3 Intelligent-Tiering** | 없음 | 모니터링 128 KB 이상 | **없음 (무료)** | **접근 패턴이 예측 불가능하거나 수시로 변할 때** (자동으로 Frequent → Infrequent → Archive 이동) |
| **S3 Standard-IA / One Zone-IA** | **30일** | **128 KB** | GB당 과금 | 30일 이상 보관하며 월 1회 이하로 드물게 접근하는 백업/로그 (One Zone-IA는 단일 AZ, 재해 복구 불필요한 2차 파생물) |
| **S3 Glacier Instant Retrieval** | **90일** | **128 KB** | GB당 과금 | 아카이브 비용으로 저장하되 **즉시 밀리초 조회**가 가끔 필요한 의료 영상/규제 데이터 |
| **S3 Glacier Flexible Retrieval** | **90일** | 없음(40 KB 메타) | 속도별 과금 (분~시간) | 몇 분(Expedited)~몇 시간(Standard 3~5시간) 복원 지연을 허용하는 장기 백업 |
| **S3 Glacier Deep Archive** | **180일** | 없음(40 KB 메타) | 12~48시간 복원 | **가장 저렴한 비용**으로 7~10년 규제 의무 보관해야 하는 콜드 로그/감사 데이터 |

- **S3 Object Lock (WORM: Write-Once-Read-Many)**:
  - **Governance Mode**: 특별 IAM 권한(`s3:BypassGovernanceRetention`)을 가진 관리자는 보존 기간 변경/삭제 가능 (테스트·유연한 규정).
  - **Compliance Mode**: **루트 계정을 포함한 누구도** 보존 기간 만료 전까지 객체를 삭제하거나 덮어쓸 수 없음 (SEC/FINRA 금융 규제 완벽 대응).
  - **Legal Hold**: 보존 만료일과 무관하게 소송 종료 시까지 무기한 삭제 방지 잠금.

---

## 2.2 Amazon Redshift 아키텍처 · 분산/정렬 키 · 제로 ETL

### 2.2.1 Redshift 노드 유형 (RA3 vs DC2) & Redshift Serverless

- **RA3 노드 (Managed Storage, RMS)**:
  - 고성능 로컬 SSD 캐시 + **Amazon S3 기반 Redshift Managed Storage(RMS)** 를 결합해 **컴퓨트(CPU/RAM)와 스토리지 용량을 완전히 독립적으로 확장**할 수 있습니다.
  - 기존 **DC2** 노드는 로컬 SSD에 데이터가 묶여 있어 스토리지가 꽉 차면 컴퓨트가 남아도 노드를 추가해야 했습니다. 또한 **Data Sharing**과 **Zero-ETL** 통합은 RA3 또는 Serverless에서만 지원됩니다.
- **Amazon Redshift Serverless**:
  - 용량 단위를 **RPU (Redshift Processing Unit)** 로 자동 스케일링하며, 쿼리가 실행될 때만 초 단위로 과금(최소 60초)되고 **유휴 시 과금이 0원**이 됩니다.
  - 간헐적 BI 리포트, 예측 불가능한 임시 분석(Ad-hoc), 개발/스테이징 환경에 최적입니다. 반대로 24시간 상시 높은 사용률을 보이는 대형 DWH는 **RA3 + Reserved Instance**가 더 저렴합니다.

### 2.2.2 분산 스타일(DISTSTYLE) & 정렬 키(SORTKEY) 설계 — 시험 최빈출

Redshift는 MPP(Massively Parallel Processing) 분산 DB이므로 데이터가 여러 컴퓨트 노드(Slice)에 어떻게 나뉘고 정렬되는지가 쿼리 성능을 10배 이상 좌우합니다.

```text
[Redshift MPP 조인 시나리오 비교]
1) 나쁜 설계 (서로 다른 DISTKEY): 조인 시 네트워크로 행 재분배 발생 (DS_DIST_BOTH / DS_BCAST_INNER → 급격한 지연)
2) 좋은 설계 (동일 DISTKEY):     같은 키 값이 동일 노드의 동일 Slice에 Co-located → 로컬 조인 (DS_DIST_NONE → 최고 속도)
```

| 분산 스타일 (`DISTSTYLE`) | 동작 방식 | 최적 적용 대상 | 주의할 함정 |
| :--- | :--- | :--- | :--- |
| **`KEY`** | 지정한 `DISTKEY` 컬럼 해시값을 기준으로 Slice에 분산 | **수억~수백억 건 대용량 Fact 테이블 2개를 자주 조인할 때** (두 테이블의 조인 키를 동일 `DISTKEY`로 지정) | NULL이 많거나 특정 값(예: `status='ACTIVE'`)에 80%가 몰린 컬럼을 `DISTKEY`로 쓰면 **노드 스큐(Skew)** 및 디스크 풀 발생 |
| **`ALL`** | 테이블 전체 사본을 **모든 컴퓨트 노드의 첫 번째 Slice**에 복제 | 수십만 건 이하의 **자주 조인되는 소형 Dimension 테이블** (`store`, `date`, `category`) | 수억 건 대형 테이블에 `ALL`을 쓰면 스토리지 낭비 및 적재(`COPY`) 속도 급락 |
| **`EVEN`** | 컬럼 값과 무관하게 모든 Slice에 라운드 로빈(Round-Robin) 균등 분산 | 다른 테이블과 조인하지 않는 스테이징 테이블 또는 적절한 조인 키가 없을 때 | 조인 시 매번 네트워크 재분배가 일어남 |
| **`AUTO`** (기본값) | 초기엔 `ALL`로 시작하다가 테이블 크기가 커지면 Redshift가 `EVEN` 또는 `KEY`로 자동 전환 | 별도 설계 전 범용 테이블 (명시적 대규모 팩트 조인이 확실하면 `KEY` 직접 지정이 유리) | — |

- **정렬 키 (`SORTKEY`)**:
  - Redshift는 1 MB 단위 블록(Block)마다 해당 블록 내 값의 최솟값/최댓값을 기록하는 **Zone Map**을 유지합니다. `WHERE order_date BETWEEN '2026-12-01' AND '2026-12-07'` 쿼리가 들어오면 범위 밖의 블록은 디스크에서 아예 읽지 않고 스킵합니다.
  - **Compound SORTKEY (기본값)**: 지정된 컬럼 순서대로 정렬(`SORTKEY (date, region)`). 선두 컬럼(`date`)이 `WHERE` 절에 포함될 때 가장 빠르며, 시계열 데이터 추가 시 `VACUUM` 부담이 가장 적습니다.
  - **Interleaved SORTKEY**: 지정된 모든 컬럼에 동등한 가중치를 부여(`INTERLEAVED SORTKEY (region, category, date)`). 서로 다른 여러 컬럼이 독립적으로 필터링될 때 유리하나, 데이터 적재/수정 후 `VACUUM REINDEX` 비용이 매우 큽니다.

### 2.2.3 Redshift COPY · UNLOAD · Spectrum · Materialized Views · Zero-ETL

1. **`COPY` vs 단건 `INSERT`**:
   - S3의 대용량 파일(매니페스트 또는 다중 분할 파일 권장; Slice 수의 배수 개수 파일이 최적)을 모든 컴퓨트 노드가 **병렬로 직접 읽어 적재**합니다. `INSERT INTO ... VALUES` 반복은 리더 노드 병목이므로 안티패턴입니다.
2. **`UNLOAD`**:
   - Redshift 쿼리 결과를 S3로 내보낼 때 컴퓨트 노드들이 **병렬로 직접 Parquet/CSV 파일을 S3에 씁니다** (`PARALLEL ON` 기본). 대량 추출 시 클라이언트 `SELECT` 페이징 대신 반드시 `UNLOAD`를 써야 합니다.
3. **Redshift Spectrum**:
   - 데이터를 Redshift 로컬 스토리지에 적재하지 않고 **S3에 있는 수 TB~PB급 Parquet/ORC/Iceberg 외부 테이블을 Redshift 로컬 Hot 테이블과 단일 SQL로 직접 조인**합니다. (콜드 데이터 저장 비용 절감 + DWH SQL 일원화).
4. **Federated Query**:
   - Redshift에서 **운영 중인 Amazon RDS / Aurora PostgreSQL·MySQL** 데이터베이스의 최신 데이터를 실시간으로 조회해 Redshift 테이블과 직접 조인합니다. (소규모 실시간 참조 조회에 적합; 대용량 복제는 DMS/Zero-ETL 사용).
5. **Redshift Zero-ETL Integration**:
   - Aurora MySQL/PostgreSQL, RDS MySQL, DynamoDB의 트랜잭션 변경분을 **Glue/DMS 파이프라인 코드 없이 초 단위로 Redshift에 자동 복제**합니다. 복제된 데이터를 Redshift 내부에서 **Materialized View(자동 증분 갱신)** 로 변환하면 유지보수 없는 실시간 ELT 아키텍처가 완성됩니다.
6. **Redshift Data Sharing & Concurrency Scaling**:
   - **Data Sharing**: RA3/Serverless 간 스토리지 복제 없이 읽기 전용 라이브 데이터를 안전하게 크로스 클러스터·크로스 계정 공유합니다(ETL 팀과 BI 팀 컴퓨트 격리).
   - **Concurrency Scaling**: 월요일 아침 대시보드 동시 접속 폭주 시 Redshift가 수초 내에 임시 확장 클러스터를 자동 투입해 WLM 대기열 지연을 없앱니다(매일 1시간 무료 크레딧 적립).

---

## 2.3 목적별 NoSQL · 검색 · 관계형 · 시계열 · 그래프 스토어

### 2.3.1 Amazon DynamoDB 데이터 엔지니어링 패턴

DynamoDB는 일관된 **한 자릿수 밀리초(Single-digit ms)** 지연을 제공하는 완전관리형 Key-Value/Document NoSQL DB입니다.

- **핵심 키 설계 및 인덱스**:
  - **Partition Key(PK) + Sort Key(SK)**: 복합 기본 키를 통해 1:N 계층 데이터(예: `PK=USER#123`, `SK=ORDER#2026-12-22`)를 `Query` 오퍼레이션으로 초고속 범위 조회합니다. (주의: **`Scan`** 은 테이블 전체를 읽어 비용과 지연이 폭증하는 최악의 안티패턴).
  - **GSI (Global Secondary Index) vs LSI (Local Secondary Index)**:
    - **LSI**: 테이블 생성 시에만 정의 가능(추후 추가/삭제 불가), 기본 테이블과 동일 PK 공유 + 다른 SK, 파티션당 **10 GB 용량 제한**, 기본 테이블 RCU/WCU 공유.
    - **GSI**: 언제든 생성/삭제 가능, **완전히 다른 PK/SK** 지정 가능, 자체 독립 RCU/WCU 보유, 용량 제한 없음 (**시험에서 기존 운영 테이블에 새 조회 패턴 추가 시 무조건 GSI 정답**).
- **TTL (Time to Live)**:
  - Unix Epoch 초 단위 타임스탬프 컬럼을 지정하면 만료된 항목을 **추가 WCU 비용 없이** 백그라운드(보통 48시간 이내)로 자동 삭제합니다. 삭제된 항목도 DynamoDB Streams로 흘려보내 S3 아카이브를 자동화할 수 있습니다.
- **DynamoDB Streams vs Kinesis Data Streams for DynamoDB**:
  - **DynamoDB Streams**: 보관 기간 **24시간**, Lambda 트리거와 네이티브 통합, 샤드당 최대 2개 소비자 권장.
  - **KDS for DynamoDB**: Kinesis Data Streams로 변경분을 직접 흘려보내 **최대 365일 보관**, 다수 EFO 소비자, Firehose 직접 S3/Redshift 적재, Managed Flink 연동 가능.
- **DynamoDB Export to S3 & Zero-ETL to Redshift**:
  - 테이블 RCU를 전혀 소비하지 않고 PITR 스냅샷 기반으로 전체 데이터를 S3(JSON/ION)로 내보내거나(Export to S3), Zero-ETL로 Redshift에 실시간 복제할 수 있습니다.

### 2.3.2 Amazon OpenSearch Service

- **용도**: 자연어 **전문 검색(Full-Text Search)**, 오타 허용 퍼지(Fuzzy) 검색, 실시간 로그·보안 이벤트 집계, **벡터 검색(k-NN / RAG 임베딩)**, OpenSearch Dashboards 시각화.
- **ISM (Index State Management) 계층화**:
  - 로그 인덱스를 시간에 따라 **Hot(SSD 인스턴스) → UltraWarm(S3 캐시 기반 저비용 읽기) → Cold(S3 객체 기반 아카이브) → Delete**로 자동 전환해 비용을 대폭 절감합니다.
- **OpenSearch Serverless**: 클러스터 노드/샤드 수 관리 없이 검색(Search) 및 시계열(Time Series) 워크로드용 OCU(OpenSearch Compute Unit)를 자동 스케일링합니다.

### 2.3.3 목적별 스토어 한눈에 고르기 (시험 시나리오 매칭)

| 시나리오 요구사항 키워드 | 정답 서비스 | 오답 함정 (피해야 할 선택) |
| :--- | :--- | :--- |
| "수억 행 SQL 집계, Window 함수, BI 대시보드, S3 조인" | **Amazon Redshift (+ Spectrum)** | DynamoDB, OpenSearch |
| "밀리초 단위 단건/사용자별 키-값 조회, 초당 수십만 TPS" | **Amazon DynamoDB (+ DAX)** | Redshift, Athena |
| "애플리케이션 로그 키워드 검색, 자동 완성, 대시보드 탐색" | **Amazon OpenSearch Service** | Redshift, RDS |
| "IoT 센서 초당 수백만 시계열 적재, 최근/장기 자동 계층화, 보간 SQL" | **Amazon Timestream** | RDS MySQL, Redshift |
| "소셜 네트워크 최단 경로, 사기 계좌 다단계(5-hop) 연관 탐지" | **Amazon Neptune** | RDS 재귀 JOIN |
| "마이크로초(Sub-ms) 랭킹 리더보드, 세션 캐시, 빈번한 카운터" | **Amazon ElastiCache (Redis/Valkey)** | DynamoDB(ms 단위) |
| "S3 파일 변환 없이 즉석 SQL 탐색, 사용한 만큼만 과금(Serverless)" | **Amazon Athena** | 상시 가동 EMR / Redshift |

---

## 2.4 메타데이터 카탈로그 · 뷰 · 백업 관리

### 2.4.1 AWS Glue Data Catalog & Crawler 최적화 전략

- **Glue Data Catalog**: Hive Metastore API와 호환되는 중앙 메타데이터 저장소로, Athena, Glue, EMR, Redshift Spectrum이 동일한 테이블 정의를 공유합니다.
- **Glue Crawler 주의사항 & Best Practices**:
  - **과도한 테이블 분열(Too Many Tables) 문제**: 서로 다른 폴더에 파일이 있을 때 상위 폴더에 1개 테이블로 묶고 싶다면 폴더 내 파일 스키마가 호환되는지 확인하고 **`TableLevelConfiguration`**(예: S3 경로 깊이를 `4`로 지정)과 **`CombineCompatibleSchemas`** 옵션을 활성화해야 합니다.
  - **불필요한 파일 제외**: `_SUCCESS`, `.crc`, 임시 스테이징 파일을 스캔하지 않도록 **Exclude Patterns** (`**/_SUCCESS`, `**/temp/**`)를 지정합니다.
  - **Partition Indexes**: 수십만 개의 파티션이 있는 대용량 테이블에서 Athena/Glue 쿼리 계획 지연을 줄이려면 Glue 테이블에 **Partition Index(최대 3개 키)** 를 생성합니다.
  - **Crawler vs DDL/API**: 이미 스키마가 고정되고 파티션 규칙을 아는 운영 파이프라인에서는 매번 S3 전체를 훑는 Crawler 대신 Glue ETL 종료 시 `enableUpdateCatalog`를 쓰거나 `Glue API (batch_create_partition)` / Athena `ALTER TABLE ADD PARTITION` / Partition Projection을 쓰는 것이 훨씬 빠르고 저렴합니다.

### 2.4.2 백업 · 복원 · 내구성 정책 비교

| 서비스 | 기본 복구/백업 메커니즘 | 핵심 시험 포인트 |
| :--- | :--- | :--- |
| **Amazon S3** | **Versioning + CRR(Cross-Region Replication) + Object Lock** | 리전 장애 복구(DR)를 위해 CRR 사용 시 **반드시 양쪽 버킷 모두 Versioning 활성화** 필수 |
| **Amazon Redshift** | 자동/수동 **Snapshot + Cross-Region Snapshot Copy** | 스냅샷은 S3에 증분 저장되며, 클러스터 삭제 후에도 수동 스냅샷은 유지(자동 스냅샷은 삭제 설정 확인) |
| **Amazon DynamoDB** | **PITR (Point-in-Time Recovery) + On-Demand Backup** | PITR 활성화 시 최근 **35일 이내 어느 초(Second) 시점**으로도 새 테이블로 무중단 복구 가능 |
| **Apache Iceberg** | **Snapshot Time Travel & `ROLLBACK`** | 논리적 오적재(잘못된 배치) 시 스냅샷 포인터만 이전 ID로 되돌려 초 단위로 원상 복구 |
| **AWS Backup** | **중앙 집중식 백업 정책 · Backup Vault Lock** | DynamoDB, Aurora, RDS, EFS, S3 백업 일정과 불변 보관 규정을 단일 조직 정책으로 통합 관리 |

---

## 2.5 실전 아키텍처 심화: Redshift DDL · Athena SQL · DynamoDB 패턴

### 2.5.1 Amazon Redshift 프로덕션 테이블 설계 및 `COPY`/`UNLOAD` 실전 코드

시험에서는 Redshift의 분산 키, 정렬 키, 압축 인코딩(`ENCODE AUTO`), S3 병렬 적재/내보내기 옵션의 정확한 의미를 묻는 문제가 자주 나옵니다.

```sql
-- 1. 대용량 Fact 테이블: 조인 키(customer_id)를 DISTKEY, 시계열 필터(order_ts)를 Compound SORTKEY로 지정
CREATE TABLE dw.fact_orders (
    order_id      VARCHAR(36)   NOT NULL ENCODE ZSTD,
    customer_id   BIGINT        NOT NULL DISTKEY ENCODE AZ64,
    store_id      INT           NOT NULL ENCODE AZ64,
    order_ts      TIMESTAMP     NOT NULL SORTKEY ENCODE AZ64,
    total_amount  DECIMAL(14,2) NOT NULL ENCODE AZ64,
    region_code   VARCHAR(10)   NOT NULL ENCODE ZSTD
)
DISTSTYLE KEY;

-- 2. 소형 Dimension 테이블: 모든 컴퓨트 노드에 복제(ALL)하여 Fact 조인 시 셔플 완전 제거
CREATE TABLE dw.dim_stores (
    store_id      INT           NOT NULL SORTKEY ENCODE AZ64,
    store_name    VARCHAR(100)  NOT NULL ENCODE ZSTD,
    city          VARCHAR(50)   NOT NULL ENCODE ZSTD
)
DISTSTYLE ALL;

-- 3. S3 Parquet에서 Redshift로 병렬 COPY (Manifest 활용으로 정확히 지정된 파일만 적재)
COPY dw.fact_orders
FROM 's3://corp-datalake-silver/orders/2026-12-22/orders.manifest'
IAM_ROLE 'arn:aws:iam::111122223333:role/RedshiftCopyRole'
FORMAT AS PARQUET
MANIFEST;

-- 4. Redshift 집계 결과를 S3로 병렬 Parquet 내보내기 (파일당 최대 256 MB, 파티션 분할)
UNLOAD ('SELECT region_code, order_ts::date AS dt, SUM(total_amount) AS rev FROM dw.fact_orders GROUP BY 1, 2')
TO 's3://corp-datalake-gold/regional_revenue/'
IAM_ROLE 'arn:aws:iam::111122223333:role/RedshiftUnloadRole'
FORMAT AS PARQUET
PARTITION BY (dt)
MAXFILESIZE 256 MB
ALLOWOVERWRITE;
```

- **압축 인코딩 (`ENCODE AUTO` / `AZ64` / `ZSTD`)**:
  - **중요**: `SORTKEY` 선두 컬럼에는 보통 압축을 걸지 않거나(`RAW`) 최소 압축을 권장해 Zone Map과 이진 탐색 성능을 유지했으나, 최신 Redshift는 **`ENCODE AUTO`** 를 기본으로 제공해 워크로드에 맞춰 `AZ64`(숫자/날짜에 최적화된 AWS 독자 인코딩)와 `ZSTD`(문자열에 최적화)를 자동 선택합니다.
- **S3 파일 분할 개수 팁**: `COPY` 성능을 극대화하려면 S3에 업로드할 파일 개수를 Redshift 클러스터 **총 Slice 수의 배수**(예: Slice가 16개면 16개 또는 32개 파일)로 맞추어야 모든 노드가 유휴 시간 없이 병렬로 읽습니다.

### 2.5.2 Redshift Spectrum + Athena Partition Projection DDL 비교

```sql
-- Athena / Glue Catalog에서 Partition Projection 활성화 예시 (Crawler/MSCK REPAIR 불필요!)
CREATE EXTERNAL TABLE IF NOT EXISTS logs_db.clickstream_raw (
    event_id   STRING,
    user_id    STRING,
    page_url   STRING,
    event_ts   TIMESTAMP
)
PARTITIONED BY (dt STRING, region STRING)
STORED AS PARQUET
LOCATION 's3://corp-datalake-bronze/clickstream/'
TBLPROPERTIES (
    'projection.enabled' = 'true',
    'projection.dt.type' = 'date',
    'projection.dt.range' = '2024-01-01,NOW',
    'projection.dt.format' = 'yyyy-MM-dd',
    'projection.dt.interval' = '1',
    'projection.dt.interval.unit' = 'DAYS',
    'projection.region.type' = 'enum',
    'projection.region.values' = 'ap-northeast-2,us-east-1,eu-west-1',
    'storage.location.template' = 's3://corp-datalake-bronze/clickstream/dt=${dt}/region=${region}/'
);
```

- **왜 Partition Projection이 강력한가?**: 매일 전 세계 로그가 쌓여 파티션이 수십만 개가 되어도 `ALTER TABLE ADD PARTITION`이나 `Glue Crawler`를 매일 돌릴 필요가 전혀 없으며, Athena가 `WHERE dt = '2026-12-22' AND region = 'ap-northeast-2'`를 받는 즉시 `s3://.../dt=2026-12-22/region=ap-northeast-2/` 경로를 1ms 만에 계산합니다.
- **제약사항(시험 함정)**: **Redshift Spectrum**은 Athena의 Partition Projection 속성을 동일하게 해석하지 못하므로, Redshift Spectrum으로 조회할 테이블에는 **Glue Partition Index** 또는 정기적인 파티션 등록(`batch_create_partition`) / **Apache Iceberg**를 사용해야 합니다!

### 2.5.3 DynamoDB Hot Partition 방지 & Write Sharding / DAX

- **DynamoDB 용량 및 Hot Partition**:
  - 단일 파티션은 최대 **초당 3,000 RCU** 또는 **1,000 WCU** 및 **10 GB**(LSI 존재 시) 한도를 가집니다.
  - **Write Sharding**: 실시간 투표 집계나 특정 인기 상품 ID처럼 단 1개 키에 초당 수만 건의 쓰기가 몰리면 `PK = ITEM#100_0` ~ `ITEM#100_9`처럼 0~9 접미사를 붙여 10개 파티션으로 분산 저장한 뒤, 읽기 시 10개를 병렬 `Query`해 합산합니다.
- **DAX (DynamoDB Accelerator) vs ElastiCache**:
  - **DAX**: DynamoDB API와 100% 호환되는 완전관리형 **인메모리 Write-Through 캐시**. 애플리케이션 코드 변경 없이 Read-heavy 워크로드의 응답 지연을 **밀리초(ms) → 마이크로초(μs)** 로 단축하고 RCU 비용을 절감합니다. (단, Write-heavy 또는 복잡한 집계 결과 캐싱에는 ElastiCache Redis/Valkey가 적합).
- **DynamoDB Capacity Mode 선택**:
  - **Provisioned + Auto Scaling**: 예측 가능한 트래픽에서 가장 저렴 (Reserved Capacity 추가 시 대폭 할인).
  - **On-Demand**: 스파이크가 수십 배 튀거나 트래픽 예측이 불가한 신규 서비스, 혹은 대부분의 시간 동안 유휴 상태인 테이블.

### 2.5.4 S3 스토리지 비용 및 요청 수 최적화 계산 포인트

- **S3 Lifecycle 전환 함정**:
  - 작은 파일(예: 평균 **32 KB**) 1억 개를 S3 Standard에서 `Standard-IA`로 전환하면 **1) 1,000건당 전환(Transition) API 비용**이 발생하고, **2) 객체당 최소 128 KB로 과금**되므로 오히려 스토리지 요금이 **4배 이상 폭증**합니다!
  - **정답 패턴**: 소형 파일은 Lifecycle 전환 전 반드시 **Compaction(128 MB+ 병합)** 을 수행하거나, S3 Intelligent-Tiering(128 KB 미만은 Frequent Tier에 유지되어 모니터링 비용·최소 크기 손해 없음)을 선택해야 합니다.

### 2.5.5 S3 · Redshift · Athena 스토리지 및 쿼리 트러블슈팅 매트릭스

시험에서 "저장소 아키텍처 개선"을 요구할 때 아래 5가지 증상-처방 매핑을 즉시 적용할 수 있어야 합니다.

| 실무/시험 장애 및 비효율 증상 | 근본 원인 | 정답 처방 (Best Practice) |
| :--- | :--- | :--- |
| **Athena `MSCK REPAIR TABLE` 실행 시 타임아웃 및 Glue Catalog 비용 증가** | 수십만 개 일별/시간별 파티션 스캔 | **Partition Projection** 활성화 또는 Glue API `batch_create_partition` + **Partition Index** |
| **Redshift 두 Fact 테이블(`orders`, `order_items`) 조인 시 네트워크 지연 폭증** | `DISTKEY` 불일치로 `DS_DIST_BOTH` 발생 | 두 테이블 모두 조인 키(`order_id`)를 **`DISTKEY`** 로 지정해 Co-located 조인(`DS_DIST_NONE`) 유도 |
| **Redshift `fact_sales`와 5만 행 `dim_product` 조인 시 브로드캐스트/재분배 발생** | `dim_product`가 `EVEN` 분산 상태 | 소형 디멘전 테이블을 **`DISTSTYLE ALL`** 로 변경해 모든 노드에 복제 |
| **수 TB의 3년 전 과거 로그를 Redshift에 쌓아 RA3 스토리지/백업 관리 부담 증가** | 콜드 데이터를 로컬 DWH에 과다 보관 | 과거 콜드 데이터는 S3 Parquet로 `UNLOAD` 후 **Redshift Spectrum** 외부 테이블로 조인 조회 |
| **DynamoDB 테이블에서 특정 기간 주문만 조회하는데 RCU 비용이 수십 배 폭증** | `FilterExpression`을 동반한 **`Scan`** 호출 | `Scan`은 전체 읽기 후 필터링하므로 과금 동일 → **GSI** 생성 후 **`Query`** 오퍼레이션 사용 |

> [!TIP]
> **DynamoDB `Scan` + `FilterExpression` 함정**: DynamoDB에서 `FilterExpression`은 테이블을 다 읽은(RCU 전부 소비) 뒤 응답 반환 직전에만 필터링합니다! 따라서 비용과 지연 시간을 줄이려면 반드시 기본 키 또는 **GSI/LSI**를 통한 `Query`를 사용해야 합니다.

### 2.5.6 Amazon Redshift WLM (Workload Management) & Query Monitoring Rules (QMR)

대규모 조직이 하나의 Redshift 클러스터를 공유할 때 무거운 야간 ETL 작업과 1초 응답이 필요한 경영진 BI 대시보드가 리소스를 놓고 충돌합니다.
- **Automatic WLM (기본 권장)**: Redshift가 동시 실행 수(Concurrency)와 메모리 할당을 워크로드에 맞춰 동적 조절합니다.
- **Query Priority & QMR (Query Monitoring Rules)**:
  - BI 대시보드 큐에 `HIGH` 또는 `CRITICAL` 우선순위를 부여해 리소스를 선점하게 합니다.
  - 잘못 작성된 카테시안 곱(`CROSS JOIN`) 쿼리가 클러스터를 마비시키지 않도록 QMR 규칙으로 `query_execution_time > 300s` 또는 `query_temp_blocks_to_disk > 10000` 조건 위반 시 자동 `ABORT` 또는 `HOP`(다른 큐로 이동) 조치를 설정합니다.
- **SQE (Short Query Acceleration)**: 1초 미만의 짧은 쿼리가 무거운 배치 쿼리 뒤에서 대기하지 않도록 별도 고속 레인으로 즉시 우회 실행합니다.

---

## 2.6 Domain 2 실전 시험 체크리스트

- [ ] **S3 최적화 3종 세트**: 분석용 포맷은 **Parquet/ORC**, 압축은 **Snappy/ZSTD**(GZIP은 Splittable 불가 함정!), 파티션 수 폭발 시 **Partition Projection** 또는 **Glue Partition Index** 선택.
- [ ] **Redshift 성능 트러블슈팅**: 대용량 Fact 조인 셔플 제거 → 동일 **`DISTKEY`**, 소형 Dimension → **`ALL`**, 시계열 범위 필터 블록 스킵 → **`Compound SORTKEY`**, 대량 S3 적재/추출 → **`COPY` / `UNLOAD`**.
- [ ] **Zero-ETL vs DMS vs Spectrum vs Federated Query**: Aurora 변경분 코드 없는 Redshift 실시간 복제(**Zero-ETL**), Oracle/온프레미스 DB S3 복제(**DMS CDC**), S3 콜드 데이터 직접 조인(**Spectrum**), RDS 소량 실시간 조인(**Federated Query**).
- [ ] **DynamoDB**: 전체 `Scan` 금지 → PK/SK `Query` 또는 **GSI** 추가, 만료 삭제 → **TTL**(비용 무료), 장기 복구 → **PITR**(35일).
