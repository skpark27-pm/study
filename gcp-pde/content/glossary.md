# 📖 Google Cloud Professional Data Engineer (GCP PDE) 대백과 용어사전

> **검색 안내**: 상단 검색창에 키워드(예: `BigQuery`, `Bigtable`, `Hotspotting`, `Spanner`, `Watermark`, `Trigger`, `Datastream`, `Dataplex`, `DLP`, `FPE`, `Policy Tag`, `Composer`, `BQML`, `TRANSFORM`, `BigLake`)를 입력하면 관련 용어 카드만 즉시 필터링됩니다.

## 1. 시스템 설계 · 스토리지 · 마이그레이션 (D1)

### AlloyDB for PostgreSQL
Google Cloud의 완전 관리형 엔터프라이즈급 PostgreSQL 호환 데이터베이스로, 컴퓨팅 노드와 지능형 분산 스토리지 계층을 분리해 표준 PostgreSQL 대비 4배 빠른 트랜잭션 쓰기와 내장 칼럼 엔진을 통한 100배 빠른 하이브리드 분석(HTAP)을 제공합니다. 리전 내 고성능 PostgreSQL 워크로드 및 99.99% 가용성에 적합하며, 글로벌 다중 리전 Active-Active 쓰기와 페타바이트 수평 샤딩이 필요할 때는 Cloud Spanner를 선택해야 합니다.

### Analytics Hub
BigQuery 데이터셋, 테이블, 그리고 BQML 모델을 물리적 데이터 복제나 이그레스 비용 없이 조직 내부 및 외부 파트너와 안전하게 공유할 수 있는 Zero-Copy 데이터 마켓플레이스 플랫폼입니다. 게시자(Publisher)가 Exchange와 Listing을 통해 읽기 전용 접근을 통제하고, 구독자(Subscriber)는 자신의 프로젝트 슬롯으로 쿼리 비용만 부담하며, Data Clean Room 기능으로 원본 행 노출 없는 집계 조인 분석도 지원합니다.

### BigQuery Migration Service
레거시 데이터 웨어하우스(Teradata, Redshift, Snowflake, Netezza, Oracle 등)를 BigQuery로 이관하기 위한 통합 마이그레이션 도구 모음입니다. 기존 워크로드와 스키마 복잡도를 분석하는 Migration Assessment, 수만 줄의 레거시 SQL을 GoogleSQL로 자동 변환하는 Batch/Interactive SQL Translator, 그리고 이관 전후 행 수와 집계값 정합성을 검증하는 Data Validation Tool(DVT)을 포함합니다.

### BigQuery Omni
데이터 주권(Data Residency) 규제나 막대한 클라우드 간 Egress(송출) 비용 때문에 AWS S3 또는 Azure Blob Storage에 저장된 데이터를 GCP로 이동하지 않고, 해당 타 클라우드 리전 내의 관리형 컴퓨팅을 통해 직접 BigQuery SQL로 분석할 수 있게 해주는 멀티클라우드 분석 솔루션입니다. 필요한 소형 집계 결과만 GCP로 전송해 사내 마트와 조인할 수 있습니다.

### BigQuery Editions (Standard / Enterprise / Enterprise Plus)
BigQuery 컴퓨팅 슬롯(Slot)을 소비한 만큼 지불하는 Capacity 기반 과금 프레임워크입니다. Baseline 약정 슬롯과 1분 단위 Autoscale 슬롯을 조합해 비용 예측성과 팀별 Reservation 격리를 달성합니다. Standard(최대 1,600 슬롯), Enterprise(무제한 오토스케일링, Column/Row 보안, Search/Vector Index, BI Engine, Materialized View), Enterprise Plus(CMEK, Assured Workloads, 99.99% SLA)로 구분됩니다.

### Cloud Bigtable (Architecture & Sizing)
페타바이트 규모의 데이터에 대해 10ms 미만의 초저지연 읽기와 초당 수백만 건의 쓰기를 지원하는 완전 관리형 와이드 컬럼(Wide-Column) NoSQL 데이터베이스입니다. SSD 노드 1대당 약 10,000 QPS 또는 220MB/s 스캔(최대 5TB 저장), HDD 노드당 최대 16TB 저장을 처리합니다. 단일 행 원자성은 보장하지만 SQL JOIN과 다중 행 ACID 트랜잭션은 지원하지 않으며, 1TB 미만 소규모 워크로드에는 비용 효율이 떨어집니다.

### Cloud Spanner
Google의 TrueTime 원자시계/GPS 동기화 기술을 바탕으로 전 세계 다중 리전에 걸쳐 수평 확장(페타바이트급)과 **외부 일관성(External Consistency) 기반 ACID 트랜잭션**을 동시에 제공하는 유일한 글로벌 분산 관계형 데이터베이스(NewSQL)입니다. 1 노드(=1,000 PU, 100 PU 단위 소형 시작 가능)당 약 10,000+ 읽기 QPS·2,000+ 쓰기 QPS를 처리하며, 멀티 리전 구성 시 99.999% 가용성 SLA를 제공합니다.

### Cloud SQL
MySQL, PostgreSQL, SQL Server를 지원하는 완전 관리형 리전 관계형 데이터베이스 서비스입니다. 최대 64TB 스토리지 확장과 읽기 전용 복제본(Read Replica), HA 페일오버 구성이 가능하지만 쓰기 마스터는 단일 리전 내 수직 확장에 의존합니다. 기존 단일 리전 웹/ERP 애플리케이션의 최소 수정 리프트 앤 시프트에 적합하며, 수평 쓰기 샤딩이 필요하면 Cloud Spanner가 정답입니다.

### Database Migration Service (DMS)
온프레미스, AWS RDS 또는 자체 관리 VM에서 운영 중인 MySQL, PostgreSQL, Oracle, SQL Server 운영 데이터베이스를 최소 다운타임(초기 스냅샷 + CDC 연속 복제 후 컷오버)으로 **Cloud SQL 또는 AlloyDB로 통째 이관**할 때 사용하는 서버리스 마이그레이션 서비스입니다. 분석용 BigQuery 실시간 복제 목적인 Datastream과 시험에서 반드시 구분해야 합니다.

### Data Validation Tool (DVT)
Google Cloud에서 제공하는 오픈소스 CLI 검증 도구로, 레거시 DW(Oracle, Teradata, Redshift, Hive 등)에서 BigQuery나 Spanner로 마이그레이션한 후 원본 테이블과 대상 테이블 간 행 수, 스키마, 해시, 컬럼별 합계·평균 집계값이 100% 일치하는지 자동으로 대사(Reconciliation) 검증합니다.

### Dedicated & Partner Interconnect
온프레미스 데이터센터와 GCP VPC를 공용 인터넷을 거치지 않고 사설 전용선으로 연결하는 하이브리드 네트워킹 서비스입니다. Dedicated Interconnect는 10Gbps 또는 100Gbps 물리적 직결 링크를, Partner Interconnect는 50Mbps~50Gbps 대역폭을 통신사 파트너를 통해 제공하며, Cloud Router와 Private Google Access for On-Premises를 결합해 대용량 데이터를 안전하게 수집합니다.

### Firestore
서버리스 문서형(Document) NoSQL 데이터베이스로, 모바일 및 웹 애플리케이션의 실시간 리스너 동기화, 오프라인 데이터 캐싱, 유연한 JSON 계층 모델링 및 문서/컬렉션 단위 ACID 트랜잭션을 지원합니다. 소규모~테라바이트급 앱 백엔드나 사용자 프로필에는 뛰어나지만, 대규모 컬럼 집계(`SUM`/`AVG`)나 초당 수백만 건 시계열 분석에는 부적합합니다.

### Interleaved Tables (Cloud Spanner)
Cloud Spanner에서 부모 테이블의 기본 키를 자식 테이블 기본 키의 선두 접두사로 포함시켜 `INTERLEAVE IN PARENT`로 선언함으로써, 물리적으로 부모 행과 관련 자식 행들을 동일한 Split(데이터 청크)에 공동 배치(Co-location)하는 스키마 최적화 기법입니다. 크로스 노드 분산 JOIN 네트워크 홉을 제거해 조회/트랜잭션 성능을 극대화하며 `ON DELETE CASCADE`를 지원합니다.

### Memorystore (Redis / Memcached)
1밀리초 미만(Sub-millisecond)의 초저지연 응답을 제공하는 완전 관리형 인메모리 데이터 저장소 및 캐시 계층입니다. Bigtable이나 Cloud SQL 앞단에 배치해 반복 읽기 핫 키 부하를 흡수하고, 세션 상태·게임 리더보드(Sorted Set)·실시간 속도 제한(Rate Limiting)을 처리합니다. 휘발성 메모리 특성과 높은 GB당 단가 때문에 영구 원장(Source of Truth) 단독 저장소로 써서는 안 됩니다.

### Multi-Tenancy Architecture (Pool vs Silo)
B2B SaaS 환경에서 고객사(테넌트) 데이터를 격리하는 설계 방식입니다. 수천 개 이상 테넌트가 있는 BigQuery는 단일 테이블 + `tenant_id` 클러스터링 + Row-Level Access Policy(Pool)가 유리하고, Bigtable은 `tenant_id#...` Row Key 접두사 공유를, Spanner는 인스턴스당 100개 DB 제한 때문에 PK 선두에 `TenantId`를 두는 공유 스키마를 권장합니다. 반면 테넌트별 개별 CMEK 키나 데이터 레지던시 분리가 필수면 프로젝트/데이터셋 Silo 분리를 적용합니다.

### Nested and Repeated Fields (STRUCT & ARRAY)
BigQuery에서 RDBMS의 3정규형(3NF) 다중 테이블 JOIN 셔플 비용을 없애기 위해 부모-자식 1:N 계층 데이터를 단일 테이블 컬럼 내부에 중첩(`STRUCT`/RECORD) 및 반복(`ARRAY`/REPEATED) 구조로 비정규화하는 표준 스키마 모델링 기법입니다. 조회 시에는 `UNNEST()` 연산자를 사용하며, 단일 행 크기 제한(100MB)을 넘지 않도록 설계해야 합니다.

### Private Google Access (PGA) & Private Service Connect (PSC)
외부 공인 IP 주소가 할당되지 않은 VPC 내부 VM(GCE, Dataflow 워커, Dataproc 등)이 인터넷을 경유하지 않고 Google 내부 사설 네트워크 경로만으로 BigQuery, Cloud Storage, Pub/Sub API에 접근할 수 있도록 허용하는 기능입니다. Private Service Connect(PSC)를 사용하면 고객 VPC 내부 IP 주소 자체를 Google API 엔드포인트로 매핑해 온프렘 방화벽 통제를 더욱 단순화할 수 있습니다.

### RTO & RPO (복구 목표 시간 및 시점)
RTO(Recovery Time Objective)는 장애 발생 후 서비스가 복구될 때까지 허용되는 최대 중단 시간이며, RPO(Recovery Point Objective)는 장애 시 손실이 허용되는 최대 데이터 시점(예: 0초 손실 = RPO 0)입니다. 엄격한 RPO=0 및 리전 재해 무중단이 필요하면 Cloud Spanner Multi-Region 또는 GCS/BigQuery Multi-Region(또는 Dual-Region + Turbo Replication) 아키텍처를 설계합니다.

### Schema Evolution
파이프라인 수명 주기 동안 데이터 구조(컬럼 추가, 선택적 필드 확장)가 변경되어도 다운스트림 작업이 중단되지 않도록 관리하는 전략입니다. Pub/Sub Schema Registry(Avro/Protobuf)와 자기 서술형 파일 포맷(Parquet/ORC), 그리고 하위 호환성을 깨는 타입 변경·컬럼 삭제를 막고 뷰 계층으로 흡수하는 거버넌스 규칙을 통해 무중단 스키마 진화를 구현합니다.

### Star Schema vs OBT (One Big Table)
중앙 Fact 테이블과 다수의 Dimension 테이블로 분리하는 Star Schema는 차원 속성 변경 관리와 거버넌스가 뛰어난 반면, 모든 차원을 Fact에 병합한 OBT는 JOIN 없는 최고 읽기 속도를 제공합니다. BigQuery에서는 작은 Dimension 조인이 빠르므로 변경이 잦은 차원은 Star Schema를 유지하고, 불변 이벤트 로그나 BI Engine 가속 대시보드는 OBT 또는 Materialized View를 활용합니다.

### Storage Transfer Service (STS)
AWS S3, Azure Blob Storage, HTTP/HTTPS 엔드포인트, 또는 온프레미스 POSIX 파일 시스템(에이전트 설치)에서 Cloud Storage로 수 테라바이트~페타바이트 규모의 데이터를 정기적·증분으로 안전하게 전송하는 완전 관리형 서비스입니다. 체크섬 검증, 대역폭 조절, 메타데이터 보존, 스케줄링을 자동 지원하며 네트워크가 충분할 때 온라인 대용량 이관의 표준입니다.

### Transfer Appliance
네트워크 대역폭이 느려(예: 100Mbps 이하) 온라인 전송에 수주~수개월이 걸리는 **100TB~PB급** 온프레미스 데이터를 이관할 때 Google이 제공하는 암호화된 물리적 스토리지 장비입니다. 로컬 고속 네트워크로 데이터를 담아 반송하면 Google 데이터센터에서 GCS로 직접 업로드해 주므로, 대역폭 계산상 온라인 전송이 마감 기한을 넘길 때 선택합니다.

### VPC Service Controls (VPC-SC)
BigQuery, Cloud Storage, Pub/Sub, Dataflow 등 GCP 관리형 데이터 서비스 주변에 가상 보안 경계(Service Perimeter)를 설정해, 탈취된 계정 크리덴셜을 이용해 승인된 프로젝트·VPC 외부의 개인 버킷으로 데이터를 복사·반출(Data Exfiltration)하는 행위를 네트워크/컨텍스트 수준에서 원천 차단하는 보안 통제 기능입니다.

---

## 2. 데이터 수집 · 스트리밍 · 배치 처리 (D2)

### Ack Deadline & Flow Control (Pub/Sub)
Ack Deadline은 Pub/Sub 구독자가 메시지를 수신한 뒤 처리 완료 신호(Ack)를 보내기까지 허용되는 시간(기본 10초, 최대 600초)으로, 초과 시 다른 워커에게 재전달됩니다. Flow Control은 구독자 클라이언트가 감당할 수 있는 최대 미확인 메시지 수(`max_messages`)와 바이트(`max_bytes`)를 제한해 트래픽 스파이크 시 구독자 워커의 메모리 고갈(OOM)을 막는 보호 장치입니다.

### Allowed Lateness (Apache Beam)
Dataflow/Beam에서 Watermark가 특정 윈도우의 종료 시각을 지난 뒤에도 도착한 **지연 데이터(Late Data)**를 즉시 버리지 않고 수용해 해당 윈도우 결과를 재계산·재방출하도록 허용하는 시간 범위(`.withAllowedLateness(...)`)입니다. 허용 시간을 지나치게 길게 잡으면 상태 메모리 비용이 커지며, 이 한도마저 초과한 극단적 지연 데이터는 버려지거나 Side Output으로 격리됩니다.

### Apache Beam
배치(Bounded) 데이터와 스트리밍(Unbounded) 데이터를 **단일 프로그래밍 모델(Java/Python/Go)**로 통합 작성해 Dataflow, Spark, Flink 등 다양한 분산 실행 엔진(Runner)에서 실행할 수 있게 해주는 오픈소스 통합 데이터 처리 프레임워크입니다. `PCollection`(불변 분산 데이터)과 `PTransform`(변환 연산)으로 파이프라인 DAG를 정의합니다.

### Accumulation Mode (Accumulating vs Discarding)
Beam 트리거가 동일 윈도우에 대해 여러 번 결과를 방출(Early/On-Time/Late)할 때 상태를 누적할지 초기화할지 결정하는 모드입니다. `ACCUMULATING`은 이전 값에 새 값을 더한 누적 전체를 다시 방출(다운스트림에서 `MERGE`/Upsert 필요)하며, `DISCARDING`은 이전 방출 이후 새로 도착한 증분(Delta)만 방출(다운스트림 단순 `SUM` 가능)합니다.

### At-Least-Once vs Exactly-Once Delivery (Pub/Sub)
Pub/Sub은 기본적으로 모든 메시지가 최소 1회 이상 전달되는 At-Least-Once를 보장하므로 네트워크 재시도 시 중복 전달이 발생할 수 있습니다. 동일 리전 Pull 구독에서 `Exactly-Once Delivery` 옵션을 켜면 Ack 만료 전 재전달 중복을 억제하며, Dataflow `PubsubIO`의 `withIdAttribute` 중복 제거(10분 윈도우) 및 멱등 싱크(`MERGE`)와 결합해 완벽한 정확성을 달성합니다.

### BigQuery Continuous Queries
별도의 Apache Beam/Dataflow 코드 없이 표준 BigQuery SQL(`APPENDS` 등)만으로 실시간 유입되는 스트리밍 데이터를 지속적으로 필터링·집계·Vertex AI 원격 모델 추론 후 다른 BigQuery 테이블에 적재하거나 Pub/Sub으로 재발행(`EXPORT DATA`)할 수 있는 연속 SQL 스트리밍 기능입니다. 실행을 위해 BigQuery Reservations 슬롯 할당이 필요합니다.

### BigQuery Load Jobs vs Storage Write API
Cloud Storage에서 파일을 일괄 적재하는 **Load Job**은 무료(공유 슬롯)로 배치 적재에 최적인 반면, **Storage Write API**는 gRPC 스트림 기반의 초저지연(수 초 내 가시화) 및 Offset 기반 **Exactly-Once 스트리밍 적재**(월 2TB 무료 이후 소액 과금)를 지원해 비용이 높고 중복 제거가 제한적인 레거시 `tabledata.insertAll`을 대체하는 권장 스트리밍 적재 경로입니다.

### BigQuery & Cloud Storage Subscriptions (Pub/Sub)
Dataflow 같은 중간 컴퓨팅 워커를 띄우지 않고, Pub/Sub 토픽으로 들어온 메시지를 설정만으로 BigQuery 테이블이나 Cloud Storage 버킷에 직접 스트리밍 적재하는 무서버리스 구독 유형입니다. 복잡한 조인·윈도우 집계·DLP 마스킹 없이 단순 패스스루(Pass-through) 적재만 필요한 파이프라인의 비용과 운영 부담을 획기적으로 줄여줍니다.

### Cloud Data Fusion
오픈소스 CDAP을 기반으로 구축된 완전 관리형 **노코드(No-Code) 시각적 데이터 통합 서비스**입니다. 드래그 앤 드롭 GUI와 Wrangler(시각적 데이터 정제/랭글링)를 통해 코딩 없이 다양한 DB/SaaS/파일 소스를 연결하는 ETL 파이프라인을 구축하며, 실행 시 내부적으로 Dataproc 클러스터를 사용해 분산 변환을 수행합니다.

### Cloud Dataflow
Apache Beam 파이프라인을 실행하는 Google Cloud의 완전 관리형 서버리스 스트림·배치 처리 서비스입니다. 작업 부하에 따른 자동 수평 확장(Autoscaling), 작업자 간 부하 불균형을 실시간 재배분하는 Dynamic Work Rebalancing, Dataflow Shuffle 및 Streaming Engine을 통해 인프라 관리 없이 대규모 파이프라인을 운영합니다.

### Cloud Dataproc
Apache Spark, Hadoop, Hive, Presto, Flink 등 오픈소스 빅데이터 에코시스템을 빠르게 프로비저닝·실행하는 관리형 서비스입니다. 데이터를 HDFS가 아닌 Cloud Storage(`gs://`)에 분리 저장하고, Cloud Composer로 작업 시에만 생성 후 삭제하는 **Ephemeral 클러스터** 또는 **Dataproc Serverless**로 사용하는 것이 비용 최적화 모범 사례입니다.

### Dataflow Flex Templates
Dataflow 파이프라인 코드와 모든 Python/Java 의존성을 Docker 컨테이너 이미지로 패키징해 Artifact Registry에 배포하고, 실행 시점에 파라미터에 따라 파이프라인 실행 그래프를 동적 구성할 수 있게 해주는 프로덕션 배포 표준 방식입니다. 컴파일 시 실행 그래프가 고정되는 Classic Template의 한계를 극복하고 Cloud Build CI/CD 및 Composer 연동을 간소화합니다.

### Dataflow Shuffle & Streaming Engine
배치 셔플(`GroupByKey`)과 스트리밍 윈도우 상태(State) 저장소를 Dataflow 워커 VM의 로컬 디스크/메모리가 아닌 GCP의 확장 가능한 백엔드 서비스로 오프로드하는 기능입니다. 워커 VM의 메모리 OOM과 영구 디스크 병목을 제거하고, 스트리밍 파이프라인의 수평 오토스케일링 반응 속도를 수 배 향상시킵니다.

### Dataform
이미 BigQuery에 적재된 데이터를 SQLX(SQL + JavaScript)로 변환·모델링·테스트·문서화하는 **SQL 기반 ELT 개발 및 Git CI/CD 플랫폼**입니다. `${ref(...)}` 참조를 통한 의존성 DAG 자동 해석, `incremental` 증분 테이블 병합, `assertions` 데이터 품질 테스트, 개발/운영 워크스페이스 분리를 무료(BigQuery 실행 비용만 청구)로 제공합니다.

### Dataproc Serverless
Spark 클러스터를 미리 생성·사이징·튜닝할 필요 없이 PySpark, Spark R, Spark SQL 배치 또는 대화형 주피터 세션을 즉시 제출하면 GCP가 필요한 리소스를 자동으로 할당·오토스케일링하고 작업 완료 즉시 회수하는 완전 서버리스 Spark 실행 환경입니다.

### Datastream
Oracle, MySQL, PostgreSQL, SQL Server, AlloyDB 등 운영 데이터베이스의 트랜잭션 로그(MySQL Binlog, PostgreSQL Logical WAL, Oracle Redo Log)에서 변경 이벤트를 저부하로 캡처해 BigQuery나 Cloud Storage로 실시간 동기화하는 **서버리스 CDC(Change Data Capture)** 서비스입니다.

### Dead-Letter Topic (DLT)
Pub/Sub 구독에서 스키마 불일치나 파싱 오류로 인해 반복 처리에 실패하는 불량 메시지(Poison Pill)가 최대 전달 시도 횟수(`max_delivery_attempts`, 5~100회)를 초과했을 때, 정상 파이프라인을 막지 않도록 격리해 보관하는 별도의 보조 Pub/Sub 토픽입니다. Pub/Sub 서비스 계정에 구독 Subscriber 및 DLT Publisher 권한 부여가 필수입니다.

### `DoFn` Lifecycle (`setup`, `process`, `finish_bundle`)
Apache Beam의 사용자 정의 변환 함수(`DoFn`)가 워커에서 실행되는 수명 주기 메서드입니다. 무거운 DB 커넥션 풀이나 ML 모델 로딩은 워커 스레드당 1회 실행되는 `setup()`에 두고, 외부 API/Bigtable 배치 쓰기는 `finish_bundle()`에 배치해야 매 레코드(`process()`)마다 연결이 폭주하는 성능 장애를 피할 수 있습니다.

### Enhanced Flexibility Mode (EFM)
Dataproc 클러스터에서 저렴한 선점형(Spot/Preemptible) 보조 워커를 대량 사용할 때, 중간 셔플(Shuffle) 데이터를 선점될 수 있는 보조 워커가 아니라 안정적인 주 워커(Primary Worker) 또는 Cloud Storage에 저장해 Spot 회수 시 작업 전체가 재계산되는 피해를 방지하는 기능입니다.

### Event Time vs Processing Time
**Event Time**은 데이터가 실제로 생성·발생한 시각(이벤트 페이로드 내부 타임스탬프)이고, **Processing Time**은 파이프라인 워커가 해당 데이터를 수신·처리한 시스템 시각입니다. 모바일 오프라인 지연이나 장애 후 재처리 시 통계 왜곡을 막으려면 반드시 `WithTimestamps`로 지정한 Event Time 기준 윈도우를 사용해야 합니다.

### Eventarc + Cloud Run (이벤트 드리븐 수집)
Cloud Storage 버킷에 비정기적으로 파일이 업로드될 때(`OBJECT_FINALIZE`) 상시 스트리밍 워커를 띄우지 않고 Eventarc로 Cloud Run 또는 Cloud Functions를 트리거해 경량 검증 후 `bq load` Job을 호출하는 비용 효율적 서버리스 이벤트 수집 패턴입니다.

### FlexRS (Flexible Resource Scheduling)
긴급성이 낮고 6시간 이내 완료되면 되는 Dataflow 배치 파이프라인에 대해 선점형 VM과 유휴 컴퓨팅 슬롯을 조합해 실행 일정을 유연하게 배정함으로써 Dataflow 컴퓨팅 비용을 대폭 절감하는 스케줄링 옵션입니다.

### Hot Key Fanout (`withHotKeyFanout`)
Dataflow에서 `GroupByKey`나 `Combine.perKey` 실행 시 특정 키(예: NULL 또는 인기 상품)에 대량의 레코드가 쏠리는 데이터 스큐(Hot Key)로 단일 워커 병목이 발생할 때, 중간 단계에서 무작위 키 접두사를 붙여 여러 워커로 사전 부분 집계(Partial Aggregation)를 분산 처리하는 최적화 기법입니다.

### `MERGE` Statement (BigQuery Upsert)
운영 DB CDC 변경분이나 중복 가능 데이터를 BigQuery 목표 테이블에 멱등적으로 반영할 때 사용하는 SQL 구문입니다(`WHEN MATCHED THEN UPDATE/DELETE WHEN NOT MATCHED THEN INSERT`). 대용량 테이블에 단건 `MERGE`를 반복하면 풀 스캔 비용과 락 경합이 커지므로, 스테이징 테이블에 모아 **파티션 프루닝 조건**과 함께 배치 `MERGE`를 실행해야 합니다.

### Ordering Keys (Pub/Sub)
발행자가 메시지에 동일한 `ordering_key`를 부여하고 리전 엔드포인트로 발행할 때 Pub/Sub이 해당 키 단위로 발행 순서를 보장해 전달하는 기능입니다. 단, 동일 키의 선행 메시지가 Ack될 때까지 후속 메시지가 대기하는 **Head-of-Line Blocking**과 키당 처리량 제한(약 1MB/s)이 있으므로 전역 단일 상수 키 사용은 절대 금물입니다.

### SCD Type 2 (Slowly Changing Dimension Type 2)
데이터 웨어하우스 차원 테이블에서 고객 등급이나 주소 같은 속성의 변경 이력을 덮어쓰지 않고, 유효 시작일(`valid_from`), 유효 종료일(`valid_to`), 현재 여부(`is_current`) 컬럼을 두어 과거 특정 시점(Point-in-Time) 기준의 정확한 이력 분석을 가능하게 하는 모델링 기법입니다.

### Side Input & Side Output (Apache Beam)
**Side Input**은 주 스트림과 조인할 수 있는 소형 참조 데이터를 모든 워커 메모리에 브로드캐스트해 읽기 전용으로 제공하는 패턴(`pvalue.AsDict`)이며, **Side Output(`TupleTag`)**은 단일 `DoFn` 처리 중 정상 레코드 외에 불량 레코드나 허용 지연 초과 데이터를 별도 출력 스트림(DLQ)으로 분기하는 패턴입니다.

### Snapshot & Seek (Pub/Sub)
Pub/Sub 구독의 특정 시점 미확인(Unacked) 메시지 상태를 저장(Snapshot)하거나, 구독 커서를 과거 특정 타임스탬프 또는 Snapshot으로 되감아(Seek) 이미 처리/Ack된 메시지까지(보존 기간 최대 7일/31일 이내) 다시 소비·재처리할 수 있게 해주는 장애 복구 기능입니다.

### Trigger (Apache Beam)
윈도우에 누적된 집계 결과를 언제 외부로 방출(Emit)할지 결정하는 규칙입니다. 기본 `AfterWatermark` 외에도 워터마크 도달 전 중간 결과를 주기적으로 내보내는 **Early Firing**(`AfterProcessingTime`)과 지연 데이터 도착 시 결과를 갱신하는 **Late Firing**을 조합해 실시간 대시보드 가시성과 최종 정확도를 동시에 달성합니다.

### Watermark (Apache Beam)
스트리밍 파이프라인에서 "특정 Event Time 이전의 모든 데이터가 시스템에 도착했을 것"이라고 판단하는 진행도 추정 기준선(Heuristic)입니다. Watermark가 윈도우 끝을 지나면 해당 윈도우의 On-Time 집계가 방출되며, 이후 도착한 데이터는 지연 데이터(Late Data)로 분류됩니다.

### Windowing (Fixed / Sliding / Session / Global)
무한한 스트리밍 데이터를 유한한 시간 단위로 묶어 집계하는 Beam 연산입니다. 겹치지 않는 일정 간격은 **Fixed**, 이동 평균처럼 겹치는 창은 **Sliding**(과도한 복제 주의), 사용자 비활동 간격(Gap) 기준 동적 묶음은 **Session**, 배치 및 커스텀 트리거용 단일 창은 **Global** 윈도우를 사용합니다.

---

## 3. 데이터 저장 · 성능 · 비용 최적화 (D3)

### App Profile (Cloud Bigtable)
Bigtable 다중 클러스터 인스턴스에서 클라이언트 애플리케이션의 트래픽 라우팅 방식과 일관성 수준을 정의하는 설정입니다. 실시간 서빙과 배치 스캔을 분리하기 위해 특정 클러스터로 고정하는 **Single-Cluster Routing**(Read-Your-Own-Writes 강한 일관성)과 최저 지연·자동 페일오버를 제공하는 **Multi-Cluster Routing**(Eventual Consistency) 중 선택합니다.

### APPROX_COUNT_DISTINCT & APPROX_QUANTILES
BigQuery에서 수억 건 이상의 대용량 데이터에 대해 `COUNT(DISTINCT)`나 정확한 백분위(`PERCENTILE_CONT`) 수행 시 메모리 초과나 셔플 병목이 발생할 때, 약 1% 내외의 오차를 허용하는 대신 HyperLogLog++ 등의 근사 알고리즘으로 속도와 슬롯 효율을 수십 배 높이는 함수입니다. (100% 정밀도가 필수인 금융 정산에는 사용 불가)

### Autoclass (Cloud Storage)
Cloud Storage 버킷 내 객체들의 접근 빈도를 예측하기 어려울 때, 각 객체의 실제 액세스 패턴에 따라 Standard ↔ Nearline ↔ Coldline ↔ Archive 스토리지 클래스 간 이동을 완전 자동으로 처리하며 **조기 삭제 수수료(Early Deletion Fee) 및 데이터 검색 수수료를 면제**해 주는 지능형 비용 최적화 기능입니다.

### BI Engine (BigQuery)
BigQuery와 Looker/Looker Studio 등 BI 도구 사이에 배치되는 **인메모리(In-Memory) 분석 가속 서비스**입니다. 자주 조회되는 테이블 데이터를 메모리에 캐싱하고 벡터화 실행을 수행하여 수억 건 규모 대시보드 쿼리를 1초 미만(Sub-second)으로 응답하게 합니다. 단, 과도한 `JOIN`이나 JS UDF 포함 시 일반 슬롯 실행으로 Fallback됩니다.

### BigLake
Cloud Storage, AWS S3, Azure Blob에 저장된 Apache Iceberg, Parquet, ORC 같은 오픈 포맷 데이터를 이동·복제 없이 BigQuery·Spark·Trino 등에서 통합 조회하면서, **행/열 단위 세밀한 접근 제어(Policy Tag, Row Access)와 메타데이터 캐싱 가속**을 제공하는 레이크하우스 스토리지 엔진입니다.

### Bigtable Column Family & Garbage Collection (GC)
Bigtable에서 함께 조회되는 컬럼들을 논리적으로 묶은 그룹(테이블당 100개 미만 권장)입니다. 각 셀은 타임스탬프 기반 다중 버전을 저장하므로, `max_versions` 또는 `max_age` Garbage Collection 정책을 설정해 오래된 셀 버전을 자동 삭제해야 스토리지 비대화와 Compaction으로 인한 읽기 성능 저하를 막을 수 있습니다.

### Bigtable Row Key Design & Salting
Bigtable은 Row Key의 사전순(Lexicographical)으로 태블릿에 분산 저장하므로, 순차 ID나 정방향 타임스탬프를 키 앞에 두면 마지막 노드에 부하가 쏠리는 Hotspotting이 발생합니다. 이를 방지하기 위해 **고카디널리티 접두사 + 역타임스탬프(`Reverse Timestamp`)**, 도메인 역순(`Reverse Domain`), 또는 해시 접두사를 붙이는 **Salting** 기법을 설계합니다.

### Bit-Reversed Sequence (Cloud Spanner)
Cloud Spanner에서 기존 RDBMS의 `AUTO_INCREMENT`처럼 순차 증가하는 정수 기본 키를 그대로 쓰면 마지막 Split에 쓰기 핫스팟이 발생합니다. 이를 막기 위해 생성된 순차 정수의 비트 순서를 뒤집어(Bit-reverse) 키 공간 전체에 고르게 분산시키는 Spanner 전용 고유 키 생성 방식입니다.

### Capacitor (BigQuery Columnar Format)
BigQuery 내부 스토리지 계층인 Colossus 위에 저장되는 독자적인 열기반(Columnar) 압축 파일 포맷입니다. 컬럼별 Min/Max 범위, 딕셔너리 인코딩, RLE 등 메타데이터를 블록 헤더에 저장해 쿼리 시 필요한 컬럼과 필터 조건에 맞는 블록만 선택적으로 읽어(Block Pruning) I/O 비용을 극대화 절감합니다.

### Clustering (BigQuery `CLUSTER BY`)
BigQuery 테이블 내에서 지정된 최대 4개의 컬럼 값 순서대로 스토리지 블록을 자동 정렬·공동 배치하는 기능입니다. 파티셔닝과 달리 `user_id` 같은 고카디널리티 컬럼에 효과적이며, `WHERE`/`GROUP BY` 시 불필요한 블록을 건너뛰어 실제 청구 바이트를 줄이고 백그라운드에서 무료로 자동 재클러스터링됩니다.

### Early Deletion Fee & Retrieval Fee (Cloud Storage)
Cloud Storage의 Nearline(30일), Coldline(90일), Archive(365일) 클래스는 저렴한 저장 단가 대신 **최소 보관 기간**과 **데이터 검색(Retrieval) 요금**이 존재합니다. 최소 기간을 채우기 전 객체를 삭제·덮어쓰면 남은 일수만큼 조기 삭제 위약금이 부과되므로, 자주 수정되거나 빈번히 읽는 데이터는 Standard를 써야 합니다.

### Fail-safe (BigQuery)
BigQuery 테이블의 Time Travel 보관 기간(기본 7일)이 만료된 이후에도 Google Cloud 내부에서 비상 재해 복구를 위해 데이터를 **추가 7일간(총 14일)** 보호해 두는 안전 계층입니다. 사용자는 SQL로 직접 접근할 수 없으며 Google Cloud 고객 지원팀을 통해서만 비상 복구를 요청할 수 있습니다.

### Hotspotting
Cloud Bigtable이나 Cloud Spanner에서 Row Key / Primary Key가 단조 증가(정방향 타임스탬프, 순차 ID)하거나 특정 키에 트래픽이 편중되어, 클러스터 내 전체 노드가 아닌 **단일 노드/Split에만 읽기·쓰기 부하가 집중**되어 레이턴시가 폭증하고 노드를 증설해도 성능이 개선되지 않는 병목 현상입니다.

### INFORMATION_SCHEMA (BigQuery)
BigQuery 프로젝트·리전 내 실행된 모든 쿼리 작업 이력(`JOBS_BY_PROJECT`), 테이블의 논리/물리 바이트 비교(`TABLE_STORAGE`), 예약 슬롯 사용량(`RESERVATIONS`) 등을 표준 SQL로 조회할 수 있는 시스템 메타데이터 뷰입니다. 비용 급증 원인 쿼리와 슬롯 경합 진단에 필수입니다.

### Key Visualizer (Cloud Bigtable)
Bigtable 테이블의 Row Key 범위별 및 시간대별 CPU/읽기/쓰기/크기 분포를 직관적인 히트맵(Heatmap)으로 시각화하는 진단 도구입니다. 밝은 수평 밴드로 **Hotspot**을, 대각선 패턴으로 **전체 순차 스캔**을, 삭제 후 지연 현상으로 **Tombstone 축적**을 즉시 판별할 수 있습니다.

### Long-Term Storage (BigQuery)
BigQuery 테이블 또는 개별 파티션이 **연속 90일 동안 수정(INSERT/UPDATE/DELETE/MERGE/LOAD)되지 않으면** 별도 조치 없이 자동으로 전환되는 스토리지 요금 등급입니다. `SELECT` 조회는 수정을 유발하지 않으며, Active Storage 대비 **스토리지 비용이 50% 자동 할인**됩니다.

### Materialized View (BigQuery)
반복적으로 실행되는 무거운 집계 쿼리(`SUM`, `COUNT`, `AVG` 등)의 결과를 사전에 계산해 물리 저장해 두는 뷰입니다. 원본 테이블이 변경되면 백그라운드에서 **자동으로 증분(Incremental) 최신화**되며, 사용자가 원본 테이블을 직접 쿼리해도 BigQuery 옵티마이저가 자동으로 Materialized View를 대신 읽어(Smart Tuning) 비용과 시간을 절감합니다.

### Object Lifecycle Management (GCS)
Cloud Storage 버킷 내 객체의 나이(Age), 생성일, 버전 수, 접두사(Prefix) 등의 조건에 따라 일정 기간 후 자동으로 스토리지 클래스를 낮추거나(Standard → Nearline → Coldline → Archive) 오래된 객체를 자동 삭제하는 규칙 기반 비용 거버넌스 기능입니다.

### Partition Pruning (파티션 프루닝)
파티셔닝된 BigQuery 테이블을 쿼리할 때 `WHERE` 절의 조건을 분석해 조건에 해당하는 파티션만 읽고 나머지 파티션은 아예 건너뛰는 최적화 메커니즘입니다. 파티션 컬럼을 `DATE(ts)`처럼 함수로 감싸면 프루닝이 깨져 풀 스캔이 발생하므로 범위 비교(`ts >= ...`)를 사용해야 합니다.

### Partitioned DML (Cloud Spanner)
Cloud Spanner에서 수백만~수억 건의 행을 일괄 `UPDATE`하거나 `DELETE`할 때 단일 트랜잭션 변경 한도(Mutations Limit, 약 4~8만 개)를 초과하지 않도록, 작업을 키 범위 단위의 수많은 작은 독립 트랜잭션으로 자동 분할해 멱등적으로 실행하는 대량 DML 모드입니다.

### Partitioning (Time-Unit / Ingestion-Time / Integer Range)
BigQuery 테이블을 날짜/시간 컬럼, 수집 시각(`_PARTITIONTIME`), 또는 정수 범위(`RANGE_BUCKET`)를 기준으로 독립된 물리 세그먼트로 분할하는 기능입니다. 테이블당 최대 10,000개 파티션을 지원하며 `require_partition_filter=true`로 풀 스캔 실수를 차단하고 `partition_expiration_days`로 자동 만료를 설정할 수 있습니다.

### Physical vs Logical Storage Billing (BigQuery)
BigQuery 데이터셋 단위로 선택하는 스토리지 과금 방식입니다. **Logical**은 비압축 크기 기준(Time Travel/Fail-safe 무료 포함)이고, **Physical**은 Capacitor 압축 후 실제 디스크 바이트 기준이므로 압축률이 높은(5:1+) 로그 테이블은 Physical이 훨씬 저렴하지만 DML이 빈번한 테이블은 Time Travel 물리 스냅샷까지 과금되어 주의해야 합니다.

### `QUALIFY` & `ARRAY_AGG` Single-Pass Tuning
BigQuery에서 그룹별 최신 1건이나 순위를 구할 때 원본 테이블을 두 번 읽는 Self-Join 대신 `QUALIFY ROW_NUMBER() OVER (...) = 1` 또는 `ARRAY_AGG(STRUCT(...) ORDER BY ts DESC LIMIT 1)[OFFSET(0)]`를 사용하여 **단 1회 스캔(Single Pass)**으로 슬롯과 스캔 비용을 절반 이하로 줄이는 SQL 튜닝 기법입니다.

### Row Deletion Policy (Cloud Spanner TTL)
Cloud Spanner 테이블 스키마에 `ROW DELETION POLICY (OLDER_THAN(ts, INTERVAL 90 DAY))` 형태로 선언하여, 지정된 보존 기한이 지난 오래된 행을 별도 배치 스크립트 없이 백그라운드에서 저부하로 자동 영구 삭제해 주는 네이티브 TTL(Time-to-Live) 기능입니다.

### Search Index & Vector Index (BigQuery)
**Search Index**는 대용량 비정형 로그·JSON 내 특정 토큰/서브스트링 검색(`SEARCH` 함수)을 가속하는 역인덱스이며, **Vector Index**는 고차원 임베딩 벡터 간 근사 최근접 이웃 유사도 검색(`VECTOR_SEARCH`)을 풀 스캔 없이 고속 수행하기 위한 인덱스입니다.

### `SELECT *` & `LIMIT` Billing Trap (BigQuery)
행 기반 RDBMS와 달리 열기반 스토리지인 BigQuery에서는 `SELECT * FROM table LIMIT 10`을 실행해도 **모든 컬럼의 전체 바이트를 스캔한 뒤 마지막에 10줄만 반환**하므로 풀 스캔 요금이 그대로 청구됩니다. 데이터 확인에는 무료 Preview 탭을 쓰고, 쿼리에는 반드시 필요한 컬럼만 명시해야 합니다.

### Small Files Problem & Non-Splittable Compression
데이터 레이크(GCS)에 KB 단위의 수백만 개 작은 파일이 쌓이면 파일 목록 조회와 오픈 메타데이터 I/O로 인해 Spark/BigLake 성능이 급락합니다(주기적 100MB~1GB Parquet 병합 컴팩션으로 해결). 반대로 수십 GB짜리 단일 **GZIP** 파일은 분할 읽기(Splittable)가 불가능해 병렬 워커 분산이 막히는 병목을 유발합니다.

### Spanner Secondary Index (`STORING` Clause)
Cloud Spanner에서 기본 키가 아닌 컬럼 조회 성능을 높이기 위해 보조 인덱스를 생성할 때, `STORING (col1, col2)` 절에 자주 함께 조회하는 비-키 컬럼을 포함시켜 기본 테이블로의 역참조(Back-join) 없이 **인덱스 스캔만으로 쿼리를 완료(Covering Index)**하게 만드는 최적화 기법입니다.

### Stale Reads (Cloud Spanner)
Cloud Spanner에서 최신 Strong Read 대신 몇 초 과거 시점(`Exact Staleness` 또는 `Bounded Staleness`, 예: 15초)의 데이터를 읽도록 허용함으로써 Paxos 리더 합의와 락(Lock) 대기 없이 가장 가까운 로컬 읽기 전용 복제본에서 초고속으로 조회하는 읽기 최적화 기법입니다.

### Time Travel (BigQuery)
BigQuery에서 테이블이나 행이 실수로 삭제(`DROP`, `DELETE`)되거나 덮어쓰기 되었을 때, **기본 7일(테이블/데이터셋 옵션으로 2~7일 설정 가능)** 이내의 과거 특정 시점 상태를 `FOR SYSTEM_TIME AS OF` SQL 구문이나 타임스탬프 데코레이터(`table@-3600000`)로 즉시 셀프 조회·복구할 수 있는 기능입니다.

---

## 4. 거버넌스 · 보안 · 오케스트레이션 · ML (D4)

### Authorized Views & Authorized Datasets
BigQuery에서 민감한 원본 테이블이 담긴 데이터셋(`raw_ds`)에 대한 직접 접근 권한은 차단한 채, 별도 데이터셋(`shared_ds`)에 필터링·집계된 뷰를 만들고 그 뷰를 `raw_ds`에 승인(Authorized) 리소스로 등록하여 사용자에게 안전하게 큐레이팅 데이터만 노출하는 보안 공유 패턴입니다.

### Auto Data Quality & Data Profiling (Dataplex)
BigQuery와 Cloud Storage 자산에 대해 Data Profiling으로 컬럼 통계와 권장 규칙을 자동 추출하고, NULL 허용 비율·유일성·값 범위·사용자 정의 SQL Assertion 등을 선언적 YAML 규칙으로 검사하는 Dataplex의 관리형 품질 검증 서비스입니다. Cloud Composer와 연동해 품질 실패 시 다운스트림 승격을 차단(Fail-Fast)할 수 있습니다.

### BigQuery IAM Roles (`jobUser` vs `dataViewer` vs `user`)
BigQuery 최소 권한 설계의 핵심 구분입니다. `roles/bigquery.dataViewer`는 데이터 읽기만 가능하며 쿼리 실행(Job 생성)이 불가능합니다. 반면 `roles/bigquery.jobUser`는 프로젝트 내 쿼리를 실행하고 스캔 비용을 해당 프로젝트에 청구할 수 있게 하며, `roles/bigquery.user`는 `jobUser` + 본인 데이터셋 생성 권한을 포함합니다.

### BigQuery ML (BQML)
BigQuery에 저장된 페타바이트급 정형 데이터를 외부 Python/Spark 환경으로 이동하지 않고 **표준 SQL(`CREATE MODEL`, `ML.EVALUATE`, `ML.PREDICT`)**만으로 회귀, 분류, K-Means 클러스터링, ARIMA_PLUS 시계열, Matrix Factorization 추천, AutoML 모델을 학습·추론하는 인-데이터베이스 머신러닝 엔진입니다.

### BigQuery ML `TRANSFORM` Clause
`CREATE MODEL` 구문 내부에 `ML.STANDARD_SCALER`, `ML.QUANTILE_BUCKETIZE`, `ML.ONE_HOT_ENCODER` 같은 피처 전처리 로직을 내장하는 절입니다. 학습 시 산출된 통계값과 변환 규칙이 모델 아티팩트 자체에 저장되므로 추론(`ML.PREDICT`) 시 학습-서빙 편향(Training-Serving Skew)을 원천 방지합니다.

### Cloud Asset Inventory
조직(Organization) 또는 폴더 전체에 걸쳐 모든 GCP 리소스(BigQuery 테이블, GCS 버킷, Composer 환경, KMS 키)와 IAM 정책의 현재 상태 스냅샷 및 시간별 변경 이력을 검색·감사·BigQuery 내보내기할 수 있는 중앙 인벤토리 서비스입니다.

### Cloud Audit Logs (Admin Activity vs Data Access)
GCP 내 모든 API 호출을 기록하는 감사 로그입니다. 리소스 생성/삭제/IAM 변경을 기록하는 **Admin Activity Logs**는 항상 무료로 기본 활성화되어 있으나, 테이블 `SELECT`나 GCS 객체 다운로드를 기록하는 **Data Access Logs(`DATA_READ`, `DATA_WRITE`)**는 기본 비활성화되어 있어 보안 감사 시 명시적으로 활성화하고 Cloud Logging Sink로 장기 보관해야 합니다.

### Cloud Composer (Managed Apache Airflow)
GKE 기반으로 구축된 완전 관리형 **Apache Airflow** 워크플로 오케스트레이션 서비스입니다. BigQuery, Dataproc, Dataflow, GCS 파일 센서, Vertex AI 등 다중 서비스에 걸친 복잡한 DAG 의존성, 장애 재시도, 과거 날짜 백필(Backfill)을 통합 관리하며 Composer 2/3는 워커 오토스케일링과 Private IP를 지원합니다.

### Cloud DLP (Sensitive Data Protection / SDP)
데이터 내 150개 이상의 민감 정보 유형(InfoTypes: 신용카드, 주민등록번호, 이메일, API 키 등)을 자동 스캔·프로파일링(Discovery)하고, 요구사항에 따라 마스킹(`***`), SHA-256 해싱, K-익명성 일반화, 또는 조인·복원이 가능한 **FPE 토큰화**로 비식별화하는 Google Cloud 데이터 보호 서비스입니다.

### Cloud Monitoring Streaming Metrics (`system_lag` & `oldest_unacked_message_age`)
실시간 스트리밍 파이프라인의 지연 SLA를 감시하는 핵심 지표입니다. Pub/Sub의 **`oldest_unacked_message_age`**는 가장 오래 미처리된 메시지 체류 시간을, Dataflow의 **`data_watermark_age`**와 **`system_lag`**는 이벤트 타임 처리 지연과 워커 파이프라인 내부 정체를 나타내며, 장애 조기 경보의 기준이 됩니다.

### Cloud Workflows
상태 비저장 서버리스 워크플로 오케스트레이션 서비스로, YAML/JSON 정의를 통해 Cloud Run, Cloud Functions, BigQuery REST API, 외부 HTTP 웹훅 등을 순차/병렬 호출합니다. 상시 클러스터 비용이 있는 Cloud Composer와 달리 실행 스텝당 종량 과금되므로 경량 API 오케스트레이션에 비용 효율적입니다.

### CMEK (Customer-Managed Encryption Keys)
Google이 기본 관리하는 암호화 키 대신, 고객이 **Cloud KMS**(또는 Cloud HSM/External Key Manager)에서 직접 생성하고 순환 주기 및 폐기(Revoke) 권한을 통제하는 암호화 키를 BigQuery, GCS, Bigtable, Composer 등에 적용하는 보안 방식입니다. 키를 비활성화하면 해당 데이터 접근이 즉시 차단됩니다.

### Column-Level Security (Policy Tags & Dynamic Data Masking)
Dataplex/Data Catalog에서 민감도 분류 체계(Taxonomy)와 **Policy Tag**를 정의해 BigQuery/BigLake 테이블의 특정 컬럼에 부착하는 열 보안 기법입니다. `Fine-Grained Reader`가 없는 사용자에게는 컬럼 조회를 차단하거나 `Masked Reader` 권한을 통해 SHA-256 해시·끝 4자리 노출 등 **동적 데이터 마스킹(Dynamic Data Masking)**을 적용합니다.

### Data Lineage (Dataplex)
BigQuery(DDL/DML/Copy), Cloud Composer, Cloud Data Fusion, Dataproc(OpenLineage) 등을 거치며 데이터가 어디서 유래해 어떤 변환을 거쳐 최종 테이블에 도달했는지 엔드-투-엔드 계보 그래프를 자동으로 추적·시각화하여 스키마 변경 영향도 분석과 규제 감사를 지원하는 기능입니다.

### Dataplex Universal Catalog
여러 프로젝트의 Cloud Storage 버킷과 BigQuery 데이터셋에 흩어진 데이터를 물리적으로 이동하지 않고 논리적 **Lake → Zone(Raw/Curated) → Asset** 구조로 묶어, 통합 메타데이터 검색, 권한 상속, 품질 검증, 데이터 계보를 중앙 관리하는 데이터 메시(Data Mesh) 거버넌스 플랫폼입니다.

### Deferrable Operators (Airflow / Composer)
Cloud Composer에서 외부 파일 도착이나 장시간 외부 작업 완료를 기다리는 Sensor/Operator가 대기 시간 내내 Airflow 워커 슬롯을 점유해 워커가 고갈(Deadlock)되는 현상을 막기 위해, 대기 작업을 경량 비동기 **Triggerer**로 넘기고 워커 슬롯을 즉시 반환하는(`deferrable=True`) 최적화 패턴입니다.

### Explainable AI (`ML.EXPLAIN_PREDICT` & `ML.GLOBAL_EXPLAIN`)
BigQuery ML 모델에서 예측 결과만 내놓는 것이 아니라 각 피처가 예측값에 얼마나 기여했는지(Shapley Values 기반 Attribution)를 개별 행 수준(`ML.EXPLAIN_PREDICT`)과 모델 전체 수준(`ML.GLOBAL_EXPLAIN`)에서 SQL로 산출해 모델의 투명성과 규제 설명 가능성을 확보하는 기능입니다.

### Format-Preserving Encryption (FPE / CryptoDeterministic)
Cloud DLP(SDP)에서 신용카드 번호(16자리 숫자)나 주민등록번호 같은 PII를 비식별화할 때 **원본과 동일한 문자열 길이 및 데이터 형식을 유지**하면서도, 동일 입력+동일 KMS 키에 대해 항상 동일한 암호화 토큰을 생성(결정론적)하여 **다른 테이블과의 JOIN 연산과 권한 시스템의 원본 복호화를 모두 가능**하게 하는 핵심 비식별화 기법입니다.

### Idempotency with `logical_date` (`{{ ds }}`)
Cloud Composer(Airflow) DAG 태스크를 설계할 때 `datetime.now()`가 아니라 스케줄 논리 날짜(`{{ ds }}`)를 파라미터로 사용해 특정 날짜 파티션을 덮어쓰기(`WRITE_TRUNCATE`)함으로써, 장애 재시도나 과거 데이터 백필(Backfill) 시 몇 번을 재실행해도 중복 데이터 없이 동일한 결과가 보장되도록 만드는 핵심 원칙입니다.

### K-Anonymity & L-Diversity (Re-identification Risk)
Cloud DLP(SDP)가 통계용 데이터셋을 외부에 공개하기 전 재식별 위험을 평가하는 수학적 지표입니다. **K-Anonymity**는 나이·우편번호 같은 준식별자(Quasi-identifier) 조합이 최소 K명 이상과 동일하도록 일반화/버킷화하는 기준이며, **L-Diversity**는 동일 동질 그룹 내 민감 속성(예: 질병명)이 최소 L개 이상 다양하게 분포하도록 보장합니다.

### `ML.GENERATE_TEXT` & `VECTOR_SEARCH` (BigQuery GenAI)
BigQuery에서 Cloud Resource Connection으로 연결된 Vertex AI 원격 Gemini LLM 및 임베딩 모델을 SQL 함수로 직접 호출하는 기능입니다. 수백만 건의 텍스트 요약/감성 분석(`ML.GENERATE_TEXT`), 임베딩 벡터 생성(`ML.GENERATE_EMBEDDING`), 그리고 Vector Index 기반 유사도 검색(`VECTOR_SEARCH`)으로 대규모 RAG 파이프라인을 SQL로 구현합니다.

### Object Tables (BigLake)
Cloud Storage에 저장된 이미지, PDF, 오디오, 비디오 같은 비정형 파일의 메타데이터(URI, 크기, 콘텐츠 타입, 해시)를 BigQuery 테이블 행으로 노출하는 읽기 전용 BigLake 테이블입니다. 정형 SQL 데이터와 비정형 파일을 조인하거나 Vertex AI 비전/LLM 모델로 일괄 추론하는 멀티모달 파이프라인의 기반이 됩니다.

### Row-Level Access Policies (BigQuery)
단일 BigQuery 테이블에 `CREATE ROW ACCESS POLICY` 구문을 적용해 사용자나 Google 그룹별로 조회 가능한 행(Row)을 자동 필터링(예: 한국 지사 담당자는 `region='KR'` 행만 조회)하는 행 수준 보안 제어 기능입니다. 첫 정책 생성 시 미지정 사용자는 기본 0행이 반환되므로 관리자 정책(`FILTER USING (TRUE)`)도 함께 두어야 합니다.

### Top-Level Code Anti-Pattern (Airflow / Composer)
Cloud Composer에서 Airflow 스케줄러가 수 초마다 모든 DAG `.py` 파일을 파싱하는 특성을 간과하고, DAG 파일 최상단(태스크 함수 밖)에 BigQuery 쿼리나 DB 연결 코드를 작성해 스케줄러 CPU 포화와 DAG 타임아웃 장애를 유발하는 안티패턴입니다. 외부 호출은 반드시 Operator 실행 내부에 위치해야 합니다.

### Training-Serving Skew & Prediction Drift
**Training-Serving Skew**는 모델 학습 시 사용한 피처 분포나 전처리 로직이 프로덕션 실시간 추론 시점과 달라져 정확도가 급락하는 현상이며(해결: BQML `TRANSFORM` 절 또는 Vertex AI Feature Store), **Prediction Drift**는 시간 경과에 따라 실제 입력 데이터 분포 자체가 변해 모델 성능이 저하되는 현상입니다(해결: Vertex AI Model Monitoring 경보 및 재학습).

### Vertex AI Feature Store
머신러닝 피처를 중앙에서 정의·관리하고, BigQuery 기반의 **Offline 배치 학습**과 Bigtable 기반의 **Online 초저지연(<10ms) 실시간 추론**에 100% 동일한 피처 값을 서빙하며 Point-in-time 조회로 데이터 누수(Leakage)까지 방지하는 관리형 피처 저장소입니다.

### Vertex AI Model Registry
BigQuery ML(`model_registry='VERTEX_AI'`), AutoML, 또는 커스텀 PyTorch/TensorFlow로 학습된 모든 조직 내 ML 모델을 단일 공간에 등록해 버전 관리, 평가 지표 비교, 배포 승인, Vertex AI Endpoint 온라인 서빙 연결을 통합 관리하는 중앙 모델 저장소입니다.

### Vertex AI Pipelines
Kubeflow Pipelines SDK 기반으로 데이터 추출, 품질 검증, 모델 학습, 평가 게이트, 엔드포인트 배포까지 ML 워크플로 전체를 컨테이너화된 서버리스 DAG로 자동화하여 재현성과 MLOps 거버넌스를 보장하는 파이프라인 오케스트레이션 서비스입니다.

### XCom Limit (Airflow / Composer)
Cloud Composer의 Airflow 태스크 간 소규모 메타데이터(예: GCS 경로, BigQuery Job ID, 행 수)를 주고받는 경량 통신 메커니즘입니다. XCom 데이터는 Airflow 메타데이터 DB(Cloud SQL)에 저장되므로 대용량 DataFrame이나 원시 파일 내용을 XCom에 넣으면 DB 성능 장애와 태스크 실패를 유발합니다.

### BigQuery `ML.ROC_CURVE` & `ML.CONFUSION_MATRIX`
BigQuery ML 분류 모델 학습 후 다양한 확률 임계값(Threshold)에 따른 민감도(Recall), 특이도(FPR), 정밀도(Precision) 트레이드오프를 정량 평가하는 SQL 함수입니다. 특히 사기 탐지나 질병 진단처럼 클래스 불균형이 심한 문제에서는 정확도(Accuracy) 대신 ROC AUC와 임계값 튜닝된 Confusion Matrix를 기준으로 비즈니스 최적 임계값을 결정합니다.

### BigQuery `HPARAM_TUNING` (`NUM_TRIALS`)
BigQuery ML에서 `CREATE MODEL` 실행 시 `num_trials`, `HPARAM_RANGE`, `HPARAM_CANDIDATES` 옵션을 지정하면 내부적으로 Vertex AI Vizier 베이지안 최적화 알고리즘을 사용해 학습률(Learn Rate), 트리 깊이(`max_tree_depth`), L1/L2 정규화 계수 등의 최적 하이퍼파라미터 조합을 자동으로 탐색해 주는 기능입니다.

### `KubernetesPodOperator` (Cloud Composer Isolation)
Cloud Composer(Airflow) 워커의 기본 Python 환경과 충돌하는 특수 라이브러리 버전(예: 특정 ML/PDF 파싱 패키지)이나 C++ 바이너리를 실행해야 할 때, Composer의 GKE 클러스터 위에 격리된 전용 Docker 컨테이너 Pod를 띄워 태스크를 실행한 뒤 즉시 종료함으로써 Airflow 환경 안정성을 지키는 패턴입니다.

### Secret Manager Backend (Cloud Composer)
Cloud Composer(Airflow) DAG에서 외부 데이터베이스 비밀번호, API 토큰, SFTP 키를 Airflow 메타데이터 DB에 평문 Variable/Connection으로 저장하지 않고, Google Cloud Secret Manager와 연동해 암호화된 시크릿을 실행 시점에만 안전하게 주입받는 보안 모범 사례입니다.

### Retention Policy & Bucket Lock (GCS WORM)
Cloud Storage 버킷에 지정된 보존 기간(예: 금융 규정 7년) 동안 어떠한 사용자나 프로젝트 소유자도 객체를 삭제하거나 덮어쓸 수 없도록 강제하는 불변(WORM: Write-Once-Read-Many) 규정 준수 기능입니다. 보존 정책에 Lock을 걸면 기간을 줄이거나 정책을 해제하는 것이 영구적으로 불가능하므로 테스트 후 신중히 잠가야 합니다.

### Idle Slot Sharing (BigQuery Reservations)
BigQuery Editions에서 여러 팀/워크로드(예: BI 대시보드와 야간 배치 ETL)별로 Reservation 슬롯을 격리해 할당하되 `Idle Slot Sharing`을 활성화하면, 특정 Reservation이 사용하지 않고 노는 유휴 슬롯을 다른 바쁜 Reservation이 일시적으로 무료로 빌려 써서 전체 클러스터 효율을 극대화하고 지연 시간을 줄이는 기능입니다.
