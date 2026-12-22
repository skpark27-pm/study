#!/usr/bin/env python3
"""
Build dedicated AWS Certified Data Engineer - Associate (DEA-C01) track (/aws-dea, 2,000 CBT Qs):
  - Domain 1 (34%, 680 Qs): Data Ingestion and Transformation
  - Domain 2 (26%, 520 Qs): Data Store Management
  - Domain 3 (22%, 440 Qs): Data Operations and Support
  - Domain 4 (18%, 360 Qs): Data Security and Governance
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portal_factory import build_complete_track

AWS_DEA_CFG = {
    "slug": "aws-dea",
    "prefix": "DEA",
    "title": "AWS Certified Data Engineer - Associate (DEA-C01)",
    "short_title": "AWS Data Engineer (DEA-C01)",
    "subtitle": "AWS 공식 DEA-C01 블루프린트 기반 · Kinesis/MSK/Glue/Iceberg 수집·변환 · S3/Redshift/DynamoDB 스토어 · MWAA/Step Functions 운영 · Lake Formation/DataZone 보안 거버넌스 & 2,000문항 CBT",
    "badge_text": "AWS · DATA ENGINEER",
    "accent": "#ea580c",
    "accent_dark": "#c2410c",
    "accent_light": "#fff7ed",
    "grad_end": "#7c2d12",
    "passing_pct": 72,
    "passing_label": "720점 / 1000점 (72% 이상)",
    "official_count": 65,
    "official_min": 130,
    "glossary_placeholder": "키워드 검색 (예: Kinesis, Firehose, MSK, DMS CDC, Glue DynamicFrame, Bookmarks, Apache Iceberg, Redshift RA3, DISTKEY, SORTKEY, Spectrum, MWAA, Step Functions, Glue Data Quality, Lake Formation, LF-TBAC, Macie, DataZone)...",
    "seed": 20261251,
    "svgs": [
        (
            "01_aws_dea_ingestion_lakehouse.svg",
            "AWS DEA-C01: Data Ingestion, Transformation & Lakehouse Architecture",
            "D1 스트리밍·CDC·ETL 변환 · 오픈 테이블 포맷(Iceberg/Hudi) · D2 S3/Redshift/DynamoDB 목적별 데이터 스토어",
            [
                ("1. Streaming & CDC (D1)", "REAL-TIME INGESTION", [
                    ("Kinesis Streams & Firehose", "샤드 기반 초저지연 vs S3/Redshift 자동 전송"),
                    ("Amazon MSK & Flink", "완전관리형 Kafka · 실시간 윈도우 상태 처리"),
                    ("AWS DMS + CDC", "Full Load 후 지속 변경분 S3/Redshift 복제"),
                    ("AppFlow & DataSync", "SaaS 양방향 연동 · 온프레미스 대용량 전송"),
                ]),
                ("2. ETL & Lakehouse (D1)", "SERVERLESS TRANSFORM", [
                    ("Glue DynamicFrame", "resolveChoice · Bookmarks 증분 처리"),
                    ("EMR Serverless / EKS", "대규모 Spark · 커스텀 의존성/비용 제어"),
                    ("Lambda Micro-Transform", "15분 이내 경량 이벤트 · Firehose 변환"),
                    ("Iceberg · Hudi · Delta", "ACID 트랜잭션 · Time Travel · Upsert"),
                ]),
                ("3. Lake & DWH (D2)", "STORAGE & ANALYTICS", [
                    ("S3 Lake + Parquet/ORC", "년/월/일 파티셔닝 · Compaction 최적화"),
                    ("Redshift RA3 / Zero-ETL", "컴퓨트-스토리지 분리 · Aurora 실시간 복제"),
                    ("DISTKEY & SORTKEY", "조인 셔플 최소화 · Zone Map 블록 스킵"),
                    ("Redshift Spectrum", "S3 외부 테이블 직접 조인 · 콜드 데이터 쿼리"),
                ]),
                ("4. Catalog & NoSQL (D2)", "METADATA & PURPOSE-BUILT", [
                    ("Glue Data Catalog", "중앙 메타스토어 · Partition Index 고속 조회"),
                    ("DynamoDB + Streams", "밀리초 KV 조회 · GSI · TTL · Zero-ETL"),
                    ("OpenSearch Service", "전문 검색 · 로그 분석 · ISM 인덱스 수명주기"),
                    ("S3 Lifecycle & Tiering", "Intelligent-Tiering · Glacier 아카이브 비용 절감"),
                ]),
            ],
        ),
        (
            "02_aws_dea_ops_governance_security.svg",
            "AWS DEA-C01: Data Operations, Quality, Security & Governance",
            "D3 오케스트레이션·품질·FinOps 튜닝 · D4 Lake Formation LF-TBAC·암호화·Macie/DataZone 거버넌스",
            [
                ("1. Orchestration (D3)", "WORKFLOW & EVENTS", [
                    ("Step Functions", "상태 머신 · Standard(장기) vs Express(고처리량)"),
                    ("Amazon MWAA (Airflow)", "Python DAG 기반 복잡 의존성 · 백필 스케줄링"),
                    ("EventBridge & Pipes", "이벤트 패턴 라우팅 · Point-to-Point 필터링"),
                    ("Glue Workflows", "Glue 크롤러·ETL 잡 전용 경량 오케스트레이션"),
                ]),
                ("2. Quality & FinOps (D3)", "RELIABILITY & TUNING", [
                    ("Glue Data Quality", "DQDL 규칙 자동 검증 · 실패 시 파이프라인 차단"),
                    ("Small File & Skew 해결", "Coalesce/Repartition · Salting · Spark AQE"),
                    ("CloudWatch & X-Ray", "DPU/지연 경보 · DLQ 재처리 · 멱등성(Idempotency)"),
                    ("Athena & Glue FinOps", "Pushdown Predicate · Flex Job · Workgroup 제한"),
                ]),
                ("3. Fine-Grained Auth (D4)", "LAKE FORMATION & IAM", [
                    ("Lake Formation LF-TBAC", "LF-Tag 기반 대규모 테이블·컬럼 권한 자동 상속"),
                    ("Row & Cell-Level 보안", "Data Filters로 민감 행·열 마스킹/필터링"),
                    ("Cross-Account Sharing", "RAM + Resource Link 기반 데이터 메시 공유"),
                    ("IAM & VPC Endpoints", "최소 권한 · Gateway/Interface PrivateLink 격리"),
                ]),
                ("4. Encryption & Audit (D4)", "PRIVACY & CATALOG", [
                    ("SSE-KMS & Bucket Key", "CMK 키 제어 · KMS API 호출 비용 대폭 절감"),
                    ("Amazon Macie", "S3 버킷 내 PII/신용카드/주민번호 자동 탐지"),
                    ("Amazon DataZone", "비즈니스 용어집 · 도메인 단위 데이터 구독 승인"),
                    ("CloudTrail Data Events", "S3 객체 읽기/쓰기 · KMS 사용 감사 로그 추적"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "🔄", "D1: 데이터 수집 · 변환", 34, 680, "Domain 1: Data Ingestion and Transformation (34%)", [
            ("실시간 스트리밍 수집 (Kinesis · Firehose · MSK · Flink)", [
                {
                    "name": "Amazon Kinesis Data Streams (KDS) — On-Demand vs Provisioned",
                    "option": "샤드(Shard)당 쓰기 1 MB/s(1,000 records/s)·읽기 2 MB/s 단위로 용량을 직접 설계하거나 트래픽 변동이 크면 On-Demand 모드로 자동 샤드 확장을 적용하고, 소비자 수가 많으면 Enhanced Fan-Out(EFO, HTTP/2 2 MB/s 전용 파이프)을 활성화한다",
                    "best_for": "다수의 실시간 소비자가 밀리초 단위로 동일 스트림을 병렬 구독하고 최대 365일 재처리가 필요한 클릭스트림·IoT 수집",
                    "constraint": "핫 샤드(Hot Shard) 방지를 위해 카디널리티가 높은 PartitionKey를 선택하고, 소비 지연 시 IteratorAgeMilliseconds를 모니터링해야 함",
                    "limit": "단일 샤드의 공유 읽기 한도(2 MB/s)를 여러 소비자가 나누어 쓰면 스로틀링이 발생하며, 소규모 고정 트래픽에서는 Provisioned 대비 On-Demand 단가가 높을 수 있음",
                    "diff": "KDS(실시간 다중 소비자·재처리·최대 365일 보관)와 Kinesis Data Firehose(버퍼링 기반 목적지 직접 적재)의 아키텍처 경계를 구분합니다.",
                },
                {
                    "name": "Amazon Data Firehose — 버퍼링 · 인라인 변환 · 직접 적재",
                    "option": "샤드 관리 없이 스트림 데이터를 받아 버퍼 크기(1~128 MB) 또는 버퍼 시간(60~900초) 조건 중 먼저 충족되는 시점에 S3·Redshift·OpenSearch·Iceberg 테이블로 자동 전송하며, 필요 시 Lambda 변환이나 Parquet/ORC 포맷 변환을 인라인으로 수행한다",
                    "best_for": "운영 오버헤드 없는 완전관리형 준실시간(Near Real-Time) S3 데이터 레이크 적재 및 동적 파티셔닝",
                    "constraint": "최소 60초 버퍼링 지연이 발생하므로 1초 미만 초저지연(Sub-second) 반응이 필요한 경보·사기 탐지에는 부적합함",
                    "limit": "S3 직접 적재와 달리 소비자 애플리케이션이 임의 오프셋으로 과거 데이터를 반복 재생(Replay)할 수 없음",
                    "diff": "스트림 소비 앱을 직접 작성하지 않고 목적지 저장소로 자동 적재·포맷 변환할 때 Firehose를 선택하는 기준을 판별합니다.",
                },
                {
                    "name": "Amazon MSK (Managed Streaming for Apache Kafka) & MSK Connect",
                    "option": "기존 온프레미스 Apache Kafka 프로듀서·컨슈머 코드를 수정 없이 마이그레이션하거나 토픽 단위 무한 보관(Tiered Storage)·정확히 한 번(EOS) 시맨틱이 필요할 때 MSK Provisioned 또는 MSK Serverless를 사용한다",
                    "best_for": "Kafka 생태계(Kafka Connect, Debezium CDC, Schema Registry) 호환성과 고처리량 멀티 토픽 이벤트 백본 구축",
                    "constraint": "MSK Provisioned는 브로커/파티션/AZ 배치를 관리해야 하며, VPC 내 프라이빗 서브넷 통신 및 IAM/SASL-SCRAM/mTLS 인증 구성이 필요함",
                    "limit": "단순 S3 적재 목적이라면 Kafka 클러스터·주키퍼/KRaft 및 컨슈머 그룹 관리 부담이 Firehose 대비 과도할 수 있음",
                    "diff": "AWS 네이티브 Kinesis 대신 오픈소스 Kafka 호환성과 Debezium 기반 MSK Connect가 요구되는 시나리오를 식별합니다.",
                },
                {
                    "name": "Amazon Managed Service for Apache Flink (구 Kinesis Data Analytics)",
                    "option": "KDS나 MSK에서 유입되는 실시간 스트림에 대해 슬라이딩/텀블링/세션 윈도우 집계, 스트림-스트림 조인, 상태 기반(Stateful) 이상 탐지를 서버리스 Apache Flink 엔진으로 수행한다",
                    "best_for": "5분 이동 평균, 세션별 이탈 감지, 워터마크 기반 지연 데이터(Late-arriving Data) 처리가 필요한 연속 스트림 분석",
                    "constraint": "체크포인트(Checkpoint) 및 스냅샷을 통한 상태 복구와 병렬성(KPU) 오토스케일링 임계치 설계가 필요함",
                    "limit": "단순 레코드 단위 JSON→Parquet 필터링이나 1회성 경량 변환에 Flink 클러스터를 상시 띄우면 Lambda/Firehose 대비 비용이 큼",
                    "diff": "상태를 유지하는 윈도우 집계(Stateful Stream Processing)에 Flink가 필수적인 이유를 Stateless Lambda와 비교해 확인합니다.",
                },
            ]),
            ("DB 마이그레이션 · SaaS · 하이브리드 파일 수집 (DMS · AppFlow · DataSync)", [
                {
                    "name": "AWS DMS (Database Migration Service) — Full Load + CDC",
                    "option": "운영 RDBMS(PostgreSQL, MySQL, Oracle, SQL Server)의 스냅샷을 초기 적재(Full Load)한 뒤 트랜잭션 로그(WAL, Binlog, Redo Log)를 읽어 변경 데이터(CDC)를 S3(Parquet)나 Redshift로 지속 복제한다",
                    "best_for": "운영 DB 부하를 최소화하면서 무중단에 가까운 실시간 변경분(INSERT/UPDATE/DELETE)을 데이터 레이크로 동기화",
                    "constraint": "소스 DB에서 보충 로깅(Supplemental Logging) 또는 논리적 복제(Logical Replication)를 활성화해야 하며, S3 타깃 사용 시 Op 컬럼(I/U/D) 처리 로직이 필요함",
                    "limit": "이종 DB 간 복잡한 스키마·저장 프로시저 변환은 DMS 단독으로 불가해 AWS SCT(Schema Conversion Tool)를 병행해야 함",
                    "diff": "CDC로 S3에 쌓인 I/U/D 변경 로그를 Iceberg/Hudi Merge로 반영하는 패턴과 DMS vs Glue JDBC 전체 스캔의 차이를 구분합니다.",
                },
                {
                    "name": "Amazon AppFlow — SaaS 데이터 양방향 노코드 통합",
                    "option": "Salesforce, SAP, ServiceNow, Zendesk, Google Analytics, Slack 등 외부 SaaS 데이터를 코드 작성 없이 일정 주기 또는 이벤트 트리거로 S3나 Redshift로 수집하고 필터링·마스킹·필드 매핑을 수행한다",
                    "best_for": "API 페이지네이션·토큰 갱신·레이트 리밋 관리 없이 엔터프라이즈 SaaS 데이터를 안전하게 S3/Redshift로 통합",
                    "constraint": "AWS PrivateLink 연동을 지원하는 SaaS 커넥터인지, 증분(Incremental) vs 전체 전송(Full) 지원 여부를 확인해야 함",
                    "limit": "커스텀 사내 REST API나 비정형 크롤링에는 범용 커넥터가 없어 Lambda/Glue Custom Connector가 필요함",
                    "diff": "SaaS 애플리케이션 데이터 수집 문제에서 Lambda 커스텀 API 폴링 대신 AppFlow를 선택하는 핵심 근거를 판별합니다.",
                },
                {
                    "name": "AWS DataSync vs AWS Transfer Family — 파일 전송 패턴 구분",
                    "option": "온프레미스 NFS/SMB/HDFS 또는 타 클라우드 스토리지의 수백 TB 대용량 파일을 전용 에이전트와 병렬 암호화 프로토콜로 S3에 고속 동기화할 때는 DataSync를 사용하고, 외부 파트너가 SFTP/FTPS/FTP로 파일을 업로드할 때는 Transfer Family를 사용한다",
                    "best_for": "대규모 온프레미스 데이터 마이그레이션(DataSync) vs B2B 거래처 SFTP 엔드포인트 서버리스 제공(Transfer Family)",
                    "constraint": "DataSync는 온프레미스 에이전트 VM과 네트워크 대역폭 제어(Bandwidth Throttling)가 필요하며, 인터넷 단절 환경에는 Snowball Edge를 고려함",
                    "limit": "실시간 DB 트랜잭션 CDC나 Kafka 이벤트 스트림 수집에는 파일 기반 전송 도구인 DataSync/Transfer Family를 사용하지 않음",
                    "diff": "DataSync(내부 대용량 스토리지 고속 동기화), Transfer Family(외부 SFTP/FTPS 게이트웨이), Snowball(오프라인 물리 전송)을 정확히 구분합니다.",
                },
                {
                    "name": "S3 Event Notifications + SQS/EventBridge 이벤트 기반 수집 파이프라인",
                    "option": "S3 버킷에 원본 파일이 도착(ObjectCreated)하면 S3 Event Notifications를 EventBridge 또는 SQS(DLQ 포함)로 전달해 중복·폭주 트래픽을 완충한 뒤 Lambda/Step Functions/Glue 워크플로우를 트리거한다",
                    "best_for": "고정 크론 배치 폴링(Polling) 대신 파일 도착 즉시 지연 없이 처리하면서도 급격한 파일 유입 시 백프레셔를 제어하는 수집 구조",
                    "constraint": "S3 이벤트는 최소 1회 전송(At-Least-Once)이므로 다운스트림 처리에 반드시 멱등성(Idempotency)을 구현해야 함",
                    "limit": "S3 Event Notifications를 Lambda에 직접 연결하면 파일 수만 건 동시 업로드 시 Lambda 동시성 한도 초과 및 스로틀링이 발생할 수 있음",
                    "diff": "S3 → SQS → Lambda/Batch 완충 패턴과 EventBridge를 통한 다중 타깃 팬아웃 패턴의 안정성 차이를 확인합니다.",
                },
            ]),
            ("서버리스 · 분산 ETL 변환 (AWS Glue · EMR · Lambda)", [
                {
                    "name": "AWS Glue DynamicFrame & Job Bookmarks 증분 변환",
                    "option": "Glue PySpark 잡에서 스키마 불일치(Choice Type)를 자동 해석(resolveChoice)·관계형화(Relationalize)하는 DynamicFrame을 활용하고, Job Bookmarks를 활성화해 이미 처리한 S3 객체나 JDBC 증가 키를 건너뛰고 신규 데이터만 증분 처리한다",
                    "best_for": "반정형 JSON의 중첩 배열 평탄화, 스키마 드리프트 대응 및 코드 변경 없는 S3/JDBC 증분 ETL",
                    "constraint": "Job Bookmarks는 transformation_ctx 고유 키가 필수이며, S3 파일의 마지막 수정 시간(LastModified)이나 정렬된 증가 컬럼을 기준으로 동작함",
                    "limit": "기존 S3 파일을 덮어쓰거나(Overwrite) 파티션을 재작성하면 Bookmark가 변경을 놓칠 수 있고, 복잡한 윈도우/ML 연산 시 Spark DataFrame(.toDF()) 전환이 유리함",
                    "diff": "Glue DynamicFrame vs Spark DataFrame 변환 시점과 Job Bookmarks의 동작/재설정(Rewind/Reset) 시나리오를 구분합니다.",
                },
                {
                    "name": "AWS Glue 워커 유형(G.1X · G.2X · G.4X) · Auto Scaling · Flex 실행",
                    "option": "일반 변환은 G.1X(4 vCPU, 16 GB RAM), OOM이 발생하는 대규모 셔플·조인은 G.2X/G.4X/G.8X를 선택하고, Auto Scaling으로 유휴 워커를 반납하며, SLA가 유연한 비긴급 배치는 Glue Flex(최대 35% 비용 절감)로 실행한다",
                    "best_for": "Spark 메모리 부족(Executor OOM) 해결 및 SLA 기반 Glue DPU 컴퓨팅 비용 최적화",
                    "constraint": "Glue Flex는 스페어 용량을 사용하므로 시작 대기 시간과 실행 시간 변동성이 있어 실시간/엄격한 SLA 배치에는 부적합함",
                    "limit": "단순 워커 수(NumberOfWorkers)만 늘려도 단일 파티션 데이터 스큐(Skew)로 인한 드라이버/익스큐터 OOM은 해결되지 않음",
                    "diff": "G.1X vs G.2X 선택, Auto Scaling 활성화, Glue Flex vs Standard 잡 구분 문제를 정확히 판별합니다.",
                },
                {
                    "name": "Amazon EMR (EC2 · EKS · Serverless) — 대규모 커스텀 Spark 처리",
                    "option": "수십~수백 TB 규모 페타바이트 처리, Spot 인스턴스 혼용 세밀한 튜닝, Hive/Presto/Trino/HBase 등 오픈소스 에코시스템이나 커스텀 C++/네이티브 라이브러리가 필요할 때 EMR on EC2/EKS/Serverless를 사용한다",
                    "best_for": "Glue로 실행 시간·메모리·패키지 제약에 걸리는 초대용량 Spark/Flink/Trino 워크로드 및 기존 Hadoop 마이그레이션",
                    "constraint": "EMR on EC2는 유휴 클러스터 방지를 위해 작업 완료 후 자동 종료(Transient Cluster) 또는 Managed Scaling 구성이 필수임",
                    "limit": "소규모·단기 ETL이나 서버리스 메타스토어 통합 위주 작업에 상시 EMR 클러스터를 운영하면 관리·비용 비효율이 큼",
                    "diff": "AWS Glue(서버리스·카탈로그 네이티브·빠른 시작) vs EMR Serverless(Spark/Hive 오픈소스 유연성) vs EMR on EC2(인스턴스/Spot 극한 최적화)를 구분합니다.",
                },
                {
                    "name": "AWS Lambda 경량 변환 vs Glue/EMR 선택 기준",
                    "option": "이벤트당 크기가 작고(메모리 최대 10 GB, /tmp 최대 10 GB) 15분 이내에 완료되는 JSON 필터링, PII 마스킹, Firehose 인라인 레코드 변환, 파일 헤더 검증 등 경량 작업에만 Lambda를 사용한다",
                    "best_for": "클러스터 부팅 지연(Cold Start of Spark) 없이 초단위 이벤트 기반 마이크로 변환 수행",
                    "constraint": "단일 실행 최대 15분, 배포 패키지/레이어 크기 및 동시 실행(Concurrency) 한도를 준수해야 함",
                    "limit": "GB 단위 대용량 파일 전체 조인, 셔플, 대규모 Parquet Compaction을 Lambda에서 처리하면 타임아웃·OOM이 발생함",
                    "diff": "15분·10 GB 한계 내에서 Lambda로 처리 가능한 작업과 Spark(Glue/EMR)로 넘겨야 하는 경계를 식별합니다.",
                },
            ]),
            ("오픈 테이블 포맷 & 스키마 진화 (Iceberg · Hudi · Delta · Schema Registry)", [
                {
                    "name": "Apache Iceberg on S3 — ACID 트랜잭션 · Time Travel · Hidden Partitioning",
                    "option": "S3 데이터 레이크 위에 스냅샷 기반 ACID 트랜잭션, 행 수준 MERGE/UPDATE/DELETE(GDPR 삭제), 과거 시점 조회(Time Travel), 파티션 컬럼 노출 없는 Hidden Partitioning 및 Partition Evolution을 제공한다",
                    "best_for": "Athena · Redshift · EMR · Glue · Firehose 등 멀티 엔진에서 동시에 읽고 쓰는 엔터프라이즈 트랜잭션 데이터 레이크하우스",
                    "constraint": "정기적인 Compaction(optimize), 만료 스냅샷 정리(vacuum/expire_snapshots), 고아 파일 삭제 유지보수 작업이 필수임",
                    "limit": "원본 Parquet 파일을 Iceberg 메타데이터 없이 S3에서 직접 덮어쓰면 스냅샷 일관성이 깨짐",
                    "diff": "전통적 Hive 스타일 S3 파티셔닝의 재작성 한계(파티션 변경 시 전체 재적재 필요)를 해결하는 Iceberg의 Hidden Partitioning/Evolution을 확인합니다.",
                },
                {
                    "name": "Apache Hudi (CoW vs MoR) & Delta Lake 업서트(Upsert) 전략",
                    "option": "DMS CDC처럼 빈번한 레코드 UPDATE/DELETE가 발생하는 환경에서 읽기 속도 우선 시 Copy-on-Write(CoW)를, 쓰기 지연 최소화 시 델타 로그에 먼저 기록 후 비동기 병합하는 Merge-on-Read(MoR)를 선택한다",
                    "best_for": "높은 빈도의 CDC 스트리밍 업서트와 증분 Pull 쿼리 파이프라인 구축",
                    "constraint": "MoR 테이블은 읽기 시 델타 로그 병합 오버헤드를 줄이기 위해 비동기 Compaction 주기를 조율해야 함",
                    "limit": "AWS 서비스 전반(Firehose 직접 쓰기, Redshift 네이티브 통합 등)에서는 Iceberg가 가장 폭넓은 네이티브 지원을 제공함",
                    "diff": "Hudi CoW(쓰기 시 파일 재작성·읽기 빠름) vs MoR(쓰기 빠름·Compaction 필요) 트레이드오프를 판별합니다.",
                },
                {
                    "name": "AWS Glue Schema Registry — 스트리밍 스키마 호환성 검증",
                    "option": "Kinesis, MSK, Flink, Lambda 프로듀서/컨슈머 간 Avro·JSON Schema·Protobuf 스키마를 중앙 관리하고 BACKWARD·FORWARD·FULL 호환성 모드를 강제해 파손된 스키마 유입을 사전 차단한다",
                    "best_for": "다수의 마이크로서비스 프로듀서가 스키마를 변경해도 다운스트림 ETL 파이프라인이 중단되지 않도록 스키마 계약 보장",
                    "constraint": "레코드 페이로드 크기 절감을 위해 전체 스키마 대신 Schema Version ID만 직렬화(Serializer)해 전송함",
                    "limit": "기존 필드의 데이터 타입 변경이나 필수(Required) 필드 추가처럼 호환성 규칙을 깨는 변경은 FULL 호환성 정책에서 거부됨",
                    "diff": "배치 테이블 메타스토어인 Glue Data Catalog와 스트리밍 레코드 계약 검증 도구인 Glue Schema Registry의 역할을 구분합니다.",
                },
                {
                    "name": "스키마 진화(Schema Evolution) & 데이터 타입 변환 모범 사례",
                    "option": "업스트림 JSON에 새 필드가 추가되거나 타입이 혼재(예: int와 string 혼용)될 때 Glue DynamicFrame의 resolveChoice(make_struct/cast/project)나 Iceberg 스키마 진화(ALTER TABLE ADD COLUMN)로 파이프라인 중단을 방지한다",
                    "best_for": "반정형 로그 및 외부 API 스키마 변경에 유연하게 대응하는 탄력적 ETL 파이프라인",
                    "constraint": "Parquet 파일 내부 스키마 변경 시 Athena/Redshift 쿼리 호환성을 위해 컬럼 이름 기반 매핑(Name Mapping) 설정을 확인해야 함",
                    "limit": "Glue Crawler가 매 실행마다 테이블 스키마를 덮어쓰도록 두면 의도치 않은 타입 변경으로 다운스트림 BI 뷰가 깨질 수 있음",
                    "diff": "resolveChoice 옵션(cast vs make_struct vs project)과 Crawler의 SchemaChangePolicy 설정 차이를 확인합니다.",
                },
            ]),
        ]),
        ("domain2", "🗄️", "D2: 데이터 스토어 관리", 26, 520, "Domain 2: Data Store Management (26%)", [
            ("Amazon S3 데이터 레이크 저장소 & 파일 최적화", [
                {
                    "name": "S3 파티셔닝(Partitioning) & Partition Projection 고속 스캔",
                    "option": "S3 경로를 year=2026/month=12/day=22/ 등 Hive 스타일로 계층화해 쿼리 스캔량을 줄이고, 파티션 수가 수십만 개로 늘어나 Glue Catalog/Crawler 부하가 커지면 Athena Partition Projection으로 S3 경로 규칙을 메타데이터 조회 없이 즉석 계산한다",
                    "best_for": "시계열·지역별 대용량 데이터 레이크에서 Athena/Spectrum 스캔 비용과 메타데이터 조회 지연 시간(Planning Time) 동시 절감",
                    "constraint": "카디널리티가 지나치게 높은 컬럼(예: user_id, timestamp 초 단위)으로 파티셔닝하면 수백만 개의 초소형 파일이 생성되어 성능이 급락함",
                    "limit": "Partition Projection은 S3에 실제로 없는 빈 파티션도 규칙 범위 내에서는 스캔 경로로 생성할 수 있어 날짜/ENUM처럼 예측 가능한 범위에서만 유효함",
                    "diff": "Partitioning(카디널리티 적절히 유지) vs Partition Projection(MSCK REPAIR/Crawler 제거) vs Glue Partition Index의 선택 기준을 구분합니다.",
                },
                {
                    "name": "컬럼형 포맷(Parquet · ORC) · 압축(Snappy · ZSTD) · 파일 크기 최적화",
                    "option": "분석 워크로드(Athena, Redshift Spectrum, EMR)에는 행 기반 CSV/JSON 대신 컬럼형(Columnar) 포맷인 Apache Parquet 또는 ORC로 변환하고, 분할 가능(Splittable)하고 압축률·해제 속도 균형이 뛰어난 Snappy 또는 ZSTD 압축과 128 MB~1 GB 파일 크기를 유지한다",
                    "best_for": "SELECT 특정 컬럼 조회 시 불필요한 컬럼 I/O를 80~95% 이상 제거해 Athena 스캔 과금과 쿼리 응답 시간을 대폭 단축",
                    "constraint": "GZIP으로 압축된 단일 대용량 CSV/JSON 파일은 분할 읽기(Splittable)가 불가능해 Spark 병렬 처리가 단일 코어로 제한됨",
                    "limit": "컬럼을 전부 읽어 레코드 전체를 복원해야 하는 단순 아카이브 추출이나 초당 단건 쓰기에는 컬럼형 포맷 변환 오버헤드가 불필요할 수 있음",
                    "diff": "CSV/JSON vs Parquet(Spark/Athena 범용) vs ORC(Hive ACID 최적화) vs Avro(행 기반 스키마 진화·스트리밍) 포맷 선택을 판별합니다.",
                },
                {
                    "name": "S3 Intelligent-Tiering & Lifecycle 수명주기 비용 최적화",
                    "option": "접근 패턴을 예측하기 어려운 데이터 레이크 객체는 검색 수수료 없이 자동 계층 이동하는 S3 Intelligent-Tiering을 적용하고, 90일/365일 경과 규칙이 명확한 로그·백업은 S3 Lifecycle 정책으로 Standard-IA → Glacier Instant/Flexible Retrieval → Deep Archive로 전환한다",
                    "best_for": "성능 저하 없이 콜드 데이터 스토리지 비용을 최대 70~95% 절감하는 데이터 레이크 FinOps",
                    "constraint": "128 KB 미만의 소형 객체는 Intelligent-Tiering 모니터링 수수료 대상에서 제외되거나 IA 최소 과금 크기(128 KB)·최소 보관 기간(30~90일) 페널티를 고려해야 함",
                    "limit": "자주 재접근하거나 수명 주기가 30일 미만인 임시 중간 스테이징(Staging) 파일에 IA/Glacier 전환을 걸면 조기 삭제 위약금과 검색 비용이 발생함",
                    "diff": "예측 불가 패턴(Intelligent-Tiering) vs 예측 가능 아카이브(Lifecycle + Glacier) vs 초저지연 고성능(S3 Express One Zone) 선택을 구분합니다.",
                },
                {
                    "name": "S3 Versioning · Object Lock(WORM) · Cross-Region Replication(CRR)",
                    "option": "우발적 덮어쓰기/삭제 복구를 위해 Versioning을 켜고, 금융·의료 등 규제 감사 데이터는 S3 Object Lock(Compliance vs Governance 모드)으로 변조 불가능한 WORM 보관을 적용하며, 재해 복구(DR)를 위해 CRR을 구성한다",
                    "best_for": "랜섬웨어 방어, SEC/HIPAA 규정 준수 영구 보존, 다중 리전 데이터 레이크 DR 구성",
                    "constraint": "Object Lock은 버킷 생성 시 활성화해야 하며, Compliance 모드는 루트 계정조차 보존 기간 만료 전 객체를 삭제할 수 없음",
                    "limit": "Versioning이 켜진 버킷에서 삭제 마커(Delete Marker)와 과거 버전을 Lifecycle NoncurrentVersionExpiration으로 정리하지 않으면 스토리지 비용이 무한 증가함",
                    "diff": "Object Lock Governance(특정 IAM 권한으로 우회 가능) vs Compliance(절대 삭제 불가)의 규제 강도 차이를 확인합니다.",
                },
            ]),
            ("Amazon Redshift 아키텍처 · 분산/정렬 키 · 제로 ETL", [
                {
                    "name": "Redshift RA3 노드(Managed Storage) vs Redshift Serverless",
                    "option": "컴퓨트(CPU/메모리)와 스토리지(RMS, S3 기반 자동 확장)를 독립적으로 확장하고 노드 간 Data Sharing을 쓰려면 RA3 노드를 선택하고, 예측 불가능한 간헐적·버스트 분석 워크로드는 사용량(RPU-초) 기반 과금 및 유휴 시 자동 일시 중지되는 Redshift Serverless를 사용한다",
                    "best_for": "예측 가능한 24x7 대규모 DWH(RA3 + Reserved) vs 간헐적·변동성 높은 워크로드(Serverless)",
                    "constraint": "구형 DC2 노드는 로컬 SSD 용량에 컴퓨트가 묶여 있어 스토리지 확장 시 불필요한 컴퓨트 노드까지 증설해야 함",
                    "limit": "지속적 고부하 상시 가동 환경에서는 Serverless RPU 단가가 RA3 예약 인스턴스(Reserved Instance)보다 비쌀 수 있음",
                    "diff": "DC2 vs RA3(스토리지 분리·Data Sharing) vs Redshift Serverless(RPU 자동 스케일링·유휴 비용 0) 선택 기준을 판별합니다.",
                },
                {
                    "name": "Redshift DISTKEY(분산 스타일) · SORTKEY(정렬 키) · WLM 튜닝",
                    "option": "대용량 팩트 테이블 간 빈번한 조인 키에는 DISTSTYLE KEY를 동일 컬럼에 지정해 네트워크 재분배(DS_BCAST/DS_DIST)를 없애고, 소형 디멘전 테이블은 ALL, 분산 조인이 없으면 EVEN 또는 AUTO를 선택하며, WHERE 범위 조건 컬럼에 Compound/Interleaved SORTKEY를 지정한다",
                    "best_for": "수십억 행 조인 성능 극대화 및 Zone Map(Min/Max 메타데이터)을 활용한 디스크 블록 스킵 최적화",
                    "constraint": "카디널리티가 낮거나 특정 값에 편중된 컬럼(예: NULL 다수, 국가코드)을 DISTKEY로 잡으면 노드 간 데이터 스큐(Data Skew)가 발생함",
                    "limit": "Interleaved SORTKEY는 다중 필터에 유리하나 데이터 적재 후 VACUUM REINDEX 비용이 매우 커서 시계열 범위 쿼리에는 Compound SORTKEY가 적합함",
                    "diff": "DISTSTYLE(KEY/ALL/EVEN/AUTO)과 SORTKEY(Compound vs Interleaved) 선택에 따른 실행 계획(Explain Plan) 변화를 구분합니다.",
                },
                {
                    "name": "Redshift Spectrum · Materialized Views · Concurrency Scaling",
                    "option": "S3 데이터 레이크의 콜드/대용량 데이터를 Redshift 로컬 스토리지로 적재(COPY)하지 않고 직접 조인하려면 Redshift Spectrum 외부 테이블을 사용하고, 반복 대시보드 집계는 자동/증분 갱신되는 Materialized View로 가속하며, 동시 쿼리 폭주 시 Concurrency Scaling으로 자동 확장한다",
                    "best_for": "스토리지 비용 절감(Hot=Redshift, Warm/Cold=S3 Spectrum) 및 월말/아침 보고서 폭주 시간대 대기열 해소",
                    "constraint": "Spectrum은 S3 데이터 스캔량(TB당 과금)과 Parquet/파티션 프루닝 품질에 성능과 비용이 직접 좌우됨",
                    "limit": "동시성 확장은 읽기 쿼리를 주로 처리하며, 짧은 초단위 OLTP Point Lookup이나 빈번한 단건 UPDATE에는 Redshift 자체가 부적합함",
                    "diff": "COPY 적재 vs Spectrum 외부 쿼리 vs Zero-ETL vs Federated Query(RDS/Aurora 실시간 조인)의 용도 차이를 확인합니다.",
                },
                {
                    "name": "Redshift Zero-ETL Integration & Cross-Cluster Data Sharing",
                    "option": "Aurora(MySQL/PostgreSQL), RDS, DynamoDB의 트랜잭션 변경분을 ETL 파이프라인 코드(Glue/DMS) 없이 초 단위로 Redshift에 자동 복제하려면 Zero-ETL 통합을 사용하고, 부서/계정 간 데이터를 복제 없이 라이브 공유하려면 Redshift Data Sharing을 사용한다",
                    "best_for": "운영 OLTP 데이터의 거의 실시간(Near Real-Time) BI 대시보드 반영 및 사일로 없는 멀티 워크로드 데이터 격리",
                    "constraint": "Zero-ETL은 타깃 Redshift에 복잡한 임의 커스텀 변환 로직을 넣는 대신 원시 스키마 복제 후 Redshift 내 Materialized View로 변환하는 ELT 패턴임",
                    "limit": "Data Sharing은 RA3 클러스터 또는 Redshift Serverless 엔드포인트 간에만 지원되며 구형 DC2 클러스터에서는 불가함",
                    "diff": "복잡한 다중 소스 정제 ETL(Glue/DMS)과 단순 OLTP→Redshift 실시간 복제(Zero-ETL)의 적용 경계를 구분합니다.",
                },
            ]),
            ("목적별 NoSQL · 검색 · 관계형 스토어 (DynamoDB · OpenSearch · Aurora)", [
                {
                    "name": "Amazon DynamoDB — Partition Key 설계 · GSI/LSI · Streams & TTL",
                    "option": "단일 자릿수 밀리초 지연의 키-값/문서 조회를 위해 고르게 분산되는 Partition Key(+ Sort Key)를 설계하고, 다른 접근 패턴에는 GSI(비동기)를 추가하며, 만료 데이터 자동 삭제는 비용 없는 TTL을, 변경 이벤트 스트리밍은 DynamoDB Streams 또는 Kinesis Data Streams 연동을 사용한다",
                    "best_for": "초당 수백만 건의 예측 가능한 저지연 OLTP, 세션/장바구니, IoT 최신 상태 저장 및 이벤트 소싱",
                    "constraint": "LSI는 테이블 생성 시에만 정의 가능하고 파티션당 10 GB 제한이 있는 반면, GSI는 언제든 추가 가능하지만 자체 RCU/WCU를 소비함",
                    "limit": "임의의 비인덱스 컬럼 다중 JOIN, GROUP BY 집계, 대용량 전체 Scan 기반 BI 분석은 DynamoDB 대신 Redshift/Athena로 오프로드해야 함",
                    "diff": "Scan(전체 테이블 읽기·안티패턴) vs Query(키 조건)와 DynamoDB Streams(24시간 보관·Lambda 트리거) vs KDS 연동(장기 보관·다중 소비자)을 구분합니다.",
                },
                {
                    "name": "Amazon OpenSearch Service (Managed / Serverless) — 전문 검색 & 로그 분석",
                    "option": "자연어 전문 검색(Full-Text Search), 퍼지 매칭, 시계열 로그 실시간 집계 및 Kibana/OpenSearch Dashboards 시각화가 필요할 때 OpenSearch를 사용하고, Index State Management(ISM)로 Hot → UltraWarm → Cold(S3) 계층 전환을 자동화한다",
                    "best_for": "애플리케이션 로그·보안 이벤트 실시간 탐색, 전자상거래 검색 엔진, 벡터/하이브리드 검색",
                    "constraint": "샤드 수가 과도하게 많거나(Oversharding) JVM 힙 메모리 부족 시 클러스터가 불안정해지므로 일별/크기별 Rollover 정책이 필요함",
                    "limit": "대규모 관계형 JOIN이나 다년간의 페타바이트 SQL 데이터 웨어하우징 용도로 쓰면 S3+Athena/Redshift 대비 비용이 급증함",
                    "diff": "SQL DWH(Redshift), 키-값 조회(DynamoDB), 전문 검색·로그 대시보드(OpenSearch)의 목적별 데이터베이스 선택을 판별합니다.",
                },
                {
                    "name": "Amazon Aurora / RDS — Read Replica · Federated Query · Backtrack",
                    "option": "분석/ETL 추출 쿼리가 운영 OLTP 데이터베이스 성능을 저하시키지 않도록 Read Replica에서 데이터를 추출하거나, Redshift Federated Query로 실시간 소규모 조인을 수행하고, 대량 정적 분석은 Aurora/RDS Snapshot Export to S3(Parquet)로 오프로드한다",
                    "best_for": "ACID 관계형 트랜잭션 데이터 원본 유지 및 운영 DB 부하 없는 분석 파이프라인 분리",
                    "constraint": "DMS CDC나 Glue JDBC 병렬 읽기를 운영 Primary 인스턴스에 직접 걸면 IOPS/CPU 경합이 발생할 수 있음",
                    "limit": "RDS Snapshot Export to S3는 전체 스냅샷 덤프이므로 초단위 실시간 증분 반영이 필요하면 DMS CDC 또는 Zero-ETL을 써야 함",
                    "diff": "RDS Snapshot Export(배치 전체 덤프) vs DMS CDC(실시간 증분) vs Zero-ETL(Redshift 직접 실시간 복제)의 차이를 확인합니다.",
                },
                {
                    "name": "AWS 목적별 데이터 스토어 매트릭스 (Timestream · Neptune · ElastiCache)",
                    "option": "고빈도 IoT/메트릭 시계열 자동 계층화 분석에는 Amazon Timestream을, 소셜/사기 탐지 다단계 관계 탐색에는 그래프 DB인 Amazon Neptune을, 마이크로초 단위 인메모리 캐싱 및 리더보드에는 ElastiCache(Redis OSS/Valkey)를 선택한다",
                    "best_for": "단일 DB에 억지로 모든 워크로드를 우겨넣지 않고 데이터 구조(시계열·그래프·캐시)에 최적화된 엔진 매칭",
                    "constraint": "Timestream은 메모리 스토어(최신 고속 쓰기)와 마그네틱 스토어(장기 저비용 쿼리) 보존 기간을 워크로드에 맞게 분리 설정해야 함",
                    "limit": "관계형 RDBMS에서 5단계 이상 재귀 JOIN으로 사기 네트워크를 추적하면 성능이 붕괴하므로 Neptune(Gremlin/openCypher)이 적합함",
                    "diff": "시험 시나리오 키워드('다단계 관계/추천/사기 그래프'→Neptune, '초저지연 시계열 롤업'→Timestream, '마이크로초 캐시'→ElastiCache)를 매칭합니다.",
                },
            ]),
            ("메타데이터 카탈로그 · 뷰 · 백업 및 내구성 관리", [
                {
                    "name": "AWS Glue Data Catalog & Partition Indexes",
                    "option": "S3, JDBC, DynamoDB, Redshift 스키마 메타데이터를 Hive 호환 중앙 카탈로그에 저장해 Athena, EMR, Glue, Redshift Spectrum이 공유하도록 하고, 수십만 개 이상의 파티션 필터링 지연을 없애기 위해 Glue Partition Indexes를 생성한다",
                    "best_for": "엔진 간 중복 메타데이터 관리 제거 및 대용량 파티션 테이블의 Athena/Glue 계획 단계(Planning) 시간 단축",
                    "constraint": "Partition Index는 최대 3개 키 조합까지 생성 가능하며 쿼리의 WHERE 절이 인덱스 선두 키를 포함해야 효과가 있음",
                    "limit": "Crawler가 주기적으로 모든 S3 prefix를 재스캔하면 비용과 실행 시간이 급증하므로, 새 파티션 추가 시 Glue API(batch_create_partition)나 Partition Projection을 병행함",
                    "diff": "Glue Crawler 자동 추론 vs 명시적 DDL/API 파티션 등록(성능·안정성 우위) vs Partition Index의 역할을 구분합니다.",
                },
                {
                    "name": "AWS Glue Crawler 동작 원리 · Exclude Patterns · Grouping",
                    "option": "Glue Crawler로 S3/JDBC 데이터 스키마와 파티션을 자동 발견하되, 임시 파일/_SUCCESS/로그 폴더는 Exclude Patterns로 제외하고, 동일 스키마의 다수 파일이 별도 테이블로 쪼개지지 않도록 TableLevelConfiguration이나 CombineCompatibleSchemas 옵션을 설정한다",
                    "best_for": "초기 데이터 레이크 온보딩 시 스키마 자동 탐지 및 신규 파티션 자동 등록",
                    "constraint": "스키마가 약간 다른 파일들이 같은 버킷에 섞여 있으면 수천 개의 개별 테이블이 생성되는 사고가 빈번함",
                    "limit": "운영 환경에서 스키마 변경 시 자동 덮어쓰기(UPDATE_IN_DATABASE)를 무작정 켜두면 다운스트림 SQL 쿼리가 예기치 않게 실패할 수 있음",
                    "diff": "Crawler가 수십 개 테이블을 잘못 생성할 때 해결책(상위 폴더 구조화, CombineCompatibleSchemas, Exclude Patterns)을 판별합니다.",
                },
                {
                    "name": "Athena vs Redshift 뷰(View) · CTAS · UNLOAD 전략",
                    "option": "Athena에서 대용량 CSV를 Parquet/Iceberg로 변환하거나 집계 결과를 S3에 저장할 때 CTAS(CREATE TABLE AS SELECT) 또는 UNLOAD를 활용하고, Redshift에서 대용량 결과를 S3로 병렬 내보내기할 때는 SELECT 대신 병렬 처리되는 UNLOAD 명령을 사용한다",
                    "best_for": "별도 Spark 클러스터 없이 순수 SQL만으로 S3 데이터 포맷 변환·압축·재파티셔닝 및 병렬 내보내기 수행",
                    "constraint": "Athena CTAS는 단일 실행당 생성할 수 있는 신규 파티션 수(기본 100개 버킷/파티션 제한)를 초과하면 분할 실행하거나 Iceberg를 써야 함",
                    "limit": "Redshift에서 리더 노드(Leader Node)를 거쳐 단일 스트림으로 덤프하는 방식은 병목이 되므로 반드시 컴퓨트 노드 병렬 UNLOAD를 써야 함",
                    "diff": "Redshift COPY(S3→Redshift 병렬 적재) vs UNLOAD(Redshift→S3 병렬 내보내기)와 Athena CTAS의 차이를 확인합니다.",
                },
                {
                    "name": "데이터 백업 · PITR(시점 복구) · AWS Backup 중앙 거버넌스",
                    "option": "S3 Versioning/CRR, Redshift 자동/수동 Cross-Region Snapshot, DynamoDB PITR(최대 35일 초 단위 복구) 및 On-Demand 백업을 AWS Backup 중앙 정책과 Vault Lock으로 통합 관리한다",
                    "best_for": "데이터 엔지니어링 파이프라인 실수(잘못된 DELETE/Overwrite) 및 리전 장애 시 정해진 RPO/RTO 내 신속한 복구",
                    "constraint": "백업 보관 주기와 교차 리전 복제 비용을 데이터 중요도(Tier 1/2/3)별로 차등 설계해야 함",
                    "limit": "S3 버킷에 Versioning 없이 덮어쓰기를 수행했거나 Redshift 스냅샷이 없는 상태에서 테이블을 TRUNCATE하면 복구가 불가능함",
                    "diff": "각 서비스 네이티브 복구 기능(DynamoDB PITR, Iceberg Time Travel, Redshift Snapshot)과 AWS Backup의 통합 관리 범위를 구분합니다.",
                },
            ]),
        ]),
        ("domain3", "⚙️", "D3: 데이터 운영 · 오케스트레이션", 22, 440, "Domain 3: Data Operations and Support (22%)", [
            ("워크플로우 오케스트레이션 & 이벤트 기반 실행", [
                {
                    "name": "AWS Step Functions — Standard vs Express Workflows & Map State",
                    "option": "장기 실행(최대 1년), 정확히 한 번(Exactly-Once) 실행 및 감사 이력이 중요한 ETL 파이프라인에는 Standard Workflow를, 초당 10만 건 이상 초고속·단기(최대 5분) 스트리밍 마이크로 배치 처리에는 Express Workflow를 사용하며, 수백만 S3 객체 병렬 처리는 Distributed Map을 활용한다",
                    "best_for": "Glue, EMR, Athena, Lambda, SageMaker 등 다양한 AWS 서비스를 상태 머신(ASL)으로 시각적·서버리스 오케스트레이션",
                    "constraint": "Standard는 상태 전환(State Transition) 수당 과금되고 Express는 실행 수·시간·메모리 기준 과금되므로 루프가 많은 작업은 비용 구조가 달라짐",
                    "limit": "Python Airflow 생태계의 복잡한 백필(Backfill), 동적 DAG 생성, 커스텀 Operator 재사용에는 Step Functions보다 MWAA가 자연스러움",
                    "diff": "Standard(Exactly-Once·1년·상태전환 과금) vs Express(At-Least-Once·5분·대량 이벤트) 및 Distributed Map의 용도를 판별합니다.",
                },
                {
                    "name": "Amazon MWAA (Managed Workflows for Apache Airflow)",
                    "option": "S3 버킷에 Python DAG 파일을 업로드하면 완전관리형 Apache Airflow 환경(Scheduler, Worker, Web Server)이 복잡한 태스크 의존성, 센서(Sensor), 재시도, 날짜 기반 백필(Backfill) 및 온프레미스/멀티클라우드 연동 파이프라인을 실행한다",
                    "best_for": "기존 Airflow DAG 자산 이관 및 Python 코드 중심의 복잡한 조건부 스케줄링·백필 오케스트레이션",
                    "constraint": "상시 실행되는 환경 비용(Environment Class + Min/Max Workers)이 발생하며, VPC 프라이빗 네트워크와 IAM Execution Role 설정이 필요함",
                    "limit": "단순 S3 파일 도착 시 Lambda/Glue 하나만 실행하는 이벤트 기반 작업에 상시 MWAA 클러스터를 유지하면 과도한 고정 비용이 발생함",
                    "diff": "MWAA(Python Airflow DAG·복잡 의존성·백필) vs Step Functions(서버리스 상태 머신·AWS 네이티브) vs Glue Workflows(Glue 전용) 선택 기준을 확인합니다.",
                },
                {
                    "name": "Amazon EventBridge Rules · Scheduler & EventBridge Pipes",
                    "option": "S3/Glue/DMS 상태 변화 이벤트를 필터링해 다수 타깃으로 팬아웃할 때는 EventBridge Rules를, 고정밀 타임존·일회성/반복 예약 실행에는 EventBridge Scheduler를, SQS/Kinesis/DynamoDB Streams 소스를 필터링·보강(Enrich)해 타깃으로 직접 연결할 때는 보일러플레이트 Lambda 없이 EventBridge Pipes를 사용한다",
                    "best_for": "폴링(Polling) 코드를 제거하고 결합도가 낮은(Decoupled) 이벤트 기반 데이터 파이프라인 구축",
                    "constraint": "EventBridge Pipes는 소스 순서를 유지하면서 1:1 포인트-투-포인트 통합을 제공하며, 다중 타깃 브로드캐스트에는 Event Bus/Rules가 적합함",
                    "limit": "다단계 분기·재시도·장시간 대기 상태 관리는 EventBridge 단독이 아니라 Step Functions와 결합해야 함",
                    "diff": "EventBridge Rules(이벤트 버스 팬아웃) vs Pipes(SQS/Kinesis→필터/보강→타깃 1:1 연결) vs Scheduler의 차이를 구분합니다.",
                },
                {
                    "name": "AWS Glue Workflows vs Step Functions vs MWAA 비교 선택",
                    "option": "Glue Crawler와 Glue ETL 잡만으로 구성된 단순 체인은 추가 비용 없는 Glue Workflows로 묶고, Athena/EMR/Lambda/SNS 승인 등 이종 AWS 서비스와 세밀한 Catch/Retry가 필요하면 Step Functions를, Python 기반 대규모 DAG와 백필은 MWAA를 선택한다",
                    "best_for": "파이프라인 복잡도와 팀의 기술 스택(JSON ASL vs Python DAG)에 맞춘 최소 운영 비용 오케스트레이터 선정",
                    "constraint": "Glue Workflows는 Glue 서비스 외부의 타깃(예: Redshift stored procedure 호출, SNS 사람 승인 대기)을 직접 제어하기 어렵다는 제약을 이해해야 함",
                    "limit": "오케스트레이터 내부에서 대용량 데이터 변환 자체를 직접 수행(예: MWAA Worker 안에서 수십 GB Pandas 처리)하면 Worker OOM 장애가 발생함",
                    "diff": "데이터 엔지니어링 시험의 핵심 오케스트레이터 3파전(Glue Workflows vs Step Functions vs MWAA)의 정답 분기점을 확인합니다.",
                },
            ]),
            ("데이터 품질 · 프로파일링 · CI/CD · 멱등성 설계", [
                {
                    "name": "AWS Glue Data Quality (DQDL) — 자동 규칙 추천 & 파이프라인 게이트",
                    "option": "Glue Data Catalog 테이블이나 Glue ETL 잡 내부에서 DQDL(Data Quality Definition Language) 규칙(예: Completeness, Uniqueness, RowCount, Mean, ColumnValues)을 정의·자동 추천받아 실행하고, 품질 임계치 미달 시 다운스트림 적재를 즉시 중단하거나 격리 버킷으로 분기한다",
                    "best_for": "불량 데이터(NULL 폭증, 중복 PK, 스키마 이상)가 Redshift 프로덕션 대시보드를 오염시키기 전 자동 차단",
                    "constraint": "Glue ETL 잡 내 `EvaluateDataQuality` 변환을 쓰면 행 단위(Row-level) 통과/실패 레코드를 분리해 오류 레코드만 S3에 격리 저장할 수 있음",
                    "limit": "사후 대시보드 점검만으로는 이미 오염된 데이터가 보고서에 반영되므로 수집/정제 단계 인라인 게이트가 필수임",
                    "diff": "코드 기반 자동 파이프라인 품질 게이트(Glue Data Quality/DQDL)와 노코드 시각적 프로파일링 도구(Glue DataBrew)를 구분합니다.",
                },
                {
                    "name": "AWS Glue DataBrew — 노코드 프로파일링 & 데이터 정제",
                    "option": "데이터 분석가나 엔지니어가 코드 없이 250개 이상의 내장 변환(이상치 제거, PII 마스킹, 날짜 포맷 통일, 결측치 보간)과 데이터 프로파일링 리포트(상관관계, 분포, 결측률)를 시각적 레시피(Recipe)로 만들어 S3 배치 잡으로 실행한다",
                    "best_for": "PySpark 코드를 작성하기 어려운 분석가·비즈니스 팀과의 협업 정제 및 초기 데이터셋 품질 탐색(Profiling)",
                    "constraint": "복잡한 다중 조인이나 커스텀 UDF, 초저지연 스트리밍 변환은 Glue Studio/PySpark 잡으로 구현해야 함",
                    "limit": "단순 데이터 탐색·정제 레시피를 넘어서 엔터프라이즈 CI/CD 기반 대규모 분산 ETL 코어 엔진으로 쓰기에는 유연성이 제한됨",
                    "diff": "Glue DataBrew(노코드 시각적 정제/프로파일링) vs Glue ETL(PySpark/Scala 코드) vs SageMaker Data Wrangler(ML 피처 엔지니어링)를 구분합니다.",
                },
                {
                    "name": "데이터 파이프라인 멱등성(Idempotency) & Atomic Swap 설계",
                    "option": "재실행·중복 이벤트·부분 실패 시 데이터가 2배로 중복 적재되지 않도록 S3 파티션 단위 덮어쓰기(Dynamic Partition Overwrite), Iceberg/Redshift MERGE(Upsert), 또는 스테이징 테이블 검증 후 원자적 교체(Atomic Swap / ALTER TABLE RENAME)를 적용한다",
                    "best_for": "장애 재시도나 백필(Backfill) 시에도 항상 동일한 최종 결과 상태를 보장하는 견고한 파이프라인 구축",
                    "constraint": "At-Least-Once 전달을 보장하는 SQS·S3 이벤트·Kinesis 소비자는 처리 전 고유 ID/배치 키 중복 제거(Deduplication)를 수행해야 함",
                    "limit": "단순 APPEND 모드로 S3나 Redshift에 데이터를 계속 추가하는 잡을 실패 후 재시작하면 중복 행이 발생해 집계 수치가 왜곡됨",
                    "diff": "장애 복구 및 백필 문제에서 '안전하게 재실행(Idempotent Re-run)'을 보장하는 아키텍처 패턴을 판별합니다.",
                },
                {
                    "name": "데이터 파이프라인 CI/CD (IaC · Git 통합 · Dev/Prod 격리)",
                    "option": "Glue/Step Functions/MWAA/Redshift 인프라를 CloudFormation이나 AWS CDK(IaC)로 코드화하고, AWS Glue Git Integration으로 스크립트 버전을 관리하며, 별도 AWS 계정(Dev → Stage → Prod)과 합성/마스킹된 테스트 데이터셋으로 자동 단위·통합 테스트 후 배포한다",
                    "best_for": "콘솔 수동 수정(Configuration Drift) 방지 및 프로덕션 데이터 사고 없는 안전한 파이프라인 변경 배포",
                    "constraint": "프로덕션 PII 데이터를 개발/테스트 환경에 비식별화 없이 그대로 복사하는 것은 보안 위반임",
                    "limit": "IaC 없이 콘솔에서 Glue 잡 파라미터나 IAM 정책을 수동 변경하면 장애 복구 및 감사 추적이 불가능해짐",
                    "diff": "Glue Git Integration, CDK/CloudFormation 파라미터화, 환경별 KMS/S3/계정 분리 원칙을 확인합니다.",
                },
            ]),
            ("모니터링 · 로깅 · 오류 처리 · 백필 복구", [
                {
                    "name": "Amazon CloudWatch Metrics · Logs Insights · Spark UI 모니터링",
                    "option": "Glue DPU 사용률·실행 시간, Kinesis IteratorAgeMilliseconds(소비 지연), DMS CDCLatencyTarget, Redshift CPU/디스크 사용량을 CloudWatch 경보로 감시하고, Spark 셔플·태스크 편향(Skew) 원인은 Glue Spark UI(History Server)로 진단하며, 로그 패턴 분석은 CloudWatch Logs Insights를 사용한다",
                    "best_for": "병목 지점(소비 지연, OOM, 데이터 스큐)의 정량적 조기 탐지 및 근본 원인(RCA) 분석",
                    "constraint": "Kinesis IteratorAgeMilliseconds가 계속 증가하면 소비자 처리 속도가 유입 속도를 못 따라가 데이터 만료 유실 위험이 있음을 의미함",
                    "limit": "Continuous Logging이나 Spark UI 이벤트 로그를 활성화하지 않으면 Glue 잡 실패 후 드라이버/익스큐터 세부 원인을 추적하기 어려움",
                    "diff": "핵심 장애 지표(IteratorAge=소비 지연, CDCLatency=복제 지연, Spark UI=셔플/스큐, CloudTrail=API 감사)의 용도를 구분합니다.",
                },
                {
                    "name": "DLQ(Dead Letter Queue) · Redrive · Step Functions Catch/Retry",
                    "option": "Lambda 비동기 호출이나 SQS 처리에서 최대 재시도(maxReceiveCount) 후에도 실패하는 독성 메시지(Poison Pill)는 DLQ로 격리해 전체 파이프라인 정지를 막고, 원인 수정 후 SQS Redrive로 재처리하며, Step Functions에서는 오류 유형별 지수 백오프(Exponential Backoff) Retry와 Catch 폴백 분기를 정의한다",
                    "best_for": "단일 손상 JSON 레코드 때문에 수백만 건의 정상 스트림/배치 처리가 무한 재시도 루프에 빠지는 장애 예방",
                    "constraint": "DLQ에 적재된 메시지의 보존 기간(최대 14일) 내에 알람을 받고 원인을 수정·재처리해야 데이터 유실을 막을 수 있음",
                    "limit": "Firehose S3 적재나 변환 실패 레코드는 별도 설정된 S3 Backup/Error Prefix로 자동 라우팅되므로 SQS DLQ와 구분해 모니터링해야 함",
                    "diff": "Poison Pill 격리(SQS DLQ, Firehose Error Prefix, Glue EvaluateDataQuality)와 일시적 스로틀링 대응(Exponential Backoff + Jitter)을 구분합니다.",
                },
                {
                    "name": "AWS X-Ray 분산 추적 & Glue/EMR 작업 실패 알림 자동화",
                    "option": "API Gateway → Lambda → Kinesis → DynamoDB로 이어지는 마이크로서비스 수집 구간 병목을 X-Ray 트레이스로 추적하고, Glue Job State Change 또는 DMS Task State Change 이벤트를 EventBridge로 포착해 SNS/Slack 알림 및 자동 복구 워크플로우를 실행한다",
                    "best_for": "분산 수집 구간의 지연 구간 특정 및 운영자 개입 없는 신속한 장애 전파·복구",
                    "constraint": "X-Ray는 요청 헤더를 통해 Trace ID가 전파되는 구간에서 동작하며, Glue 내부 Spark 태스크 분석은 Spark UI가 담당함",
                    "limit": "수동으로 CloudWatch 콘솔을 새로고침하며 실패를 확인하면 SLA 위반 복구 시간(MTTR)이 길어짐",
                    "diff": "EventBridge 기반 비동기 상태 변화 알림과 X-Ray 구간별 지연 추적의 적용 대상을 확인합니다.",
                },
                {
                    "name": "부분 실패 백필(Backfill) & 스키마/데이터 재처리 아키텍처",
                    "option": "과거 특정 일자 데이터에 버그가 발견되거나 신규 파생 컬럼이 추가될 때 전체 데이터 레이크를 재처리하는 대신 S3 원본(Raw/Bronze) 레이어 불변성을 유지한 채 해당 날짜 파티션만 파라미터(예: `--process_date`)로 재실행하고 Glue Job Bookmark를 선택적으로 되감기(Rewind)한다",
                    "best_for": "Bronze(Raw) 불변 데이터 보존을 통한 언제든 가능한 결정론적(Deterministic) 재계산과 복구 시간 단축",
                    "constraint": "MWAA의 catchup/backfill 기능이나 Step Functions 파라미터 루프를 사용할 때 동시 실행으로 인한 소스 DB/타깃 Redshift 과부하를 제어(max_active_runs)해야 함",
                    "limit": "원본(Raw) 데이터를 변환과 동시에 덮어써 삭제해 버리면 로직 버그 수정 후 과거 데이터를 복원·재처리할 방법이 없음",
                    "diff": "Medallion Architecture(Bronze Raw 불변 보관 → Silver 정제 → Gold 집계)가 장애 복구·백필에 필수적인 이유를 판별합니다.",
                },
            ]),
            ("성능 튜닝 & FinOps 비용 최적화", [
                {
                    "name": "Small File Problem 해결 — S3 Compaction · Coalesce vs Repartition",
                    "option": "스트리밍 적재나 과도한 파티셔닝으로 S3에 수만 개의 수 KB 소형 파일이 쌓여 NameNode/메타데이터 리스팅·파일 오픈 오버헤드가 폭증할 때, Spark에서 파티션 수를 줄여 출력 파일을 합치는 `coalesce(N)`(셔플 없음) 또는 균등 재분배 `repartition(N)`(셔플 발생), 혹은 Iceberg `OPTIMIZE` Compaction을 실행한다",
                    "best_for": "Athena/Spark/Spectrum 쿼리 성능 급락 해결 및 S3 LIST/GET API 요청 비용 대폭 절감",
                    "constraint": "데이터 스큐가 심한 상태에서 셔플 없는 `coalesce(1)`을 호출하면 단일 익스큐터로 데이터가 몰려 OOM이나 병목이 발생할 수 있음",
                    "limit": "읽기 성능 개선을 위해 `repartition`을 무분별하게 남발하면 불필요한 네트워크 셔플 비용이 증가하므로 출력 파일 크기 목표(128~512 MB)에 맞춰 사용함",
                    "diff": "coalesce(셔플 없이 파티션 축소) vs repartition(풀 셔플로 균등 재분배) vs Glue grouping(`groupFiles`/`groupSize`)의 차이를 구분합니다.",
                },
                {
                    "name": "Spark 데이터 스큐(Data Skew) 해결 — Salting & AQE(Adaptive Query Execution)",
                    "option": "특정 조인 키(예: NULL, 기본값, 대형 고객 ID)에 데이터가 몰려 전체 태스크의 99%는 끝났는데 마지막 1개 태스크가 수 시간 멈춰 있거나 OOM이 나면, Spark 3+의 AQE Skew Join 최적화를 활성화하거나 키에 난수 접미사를 붙이는 Salting 기법과 소형 테이블 Broadcast Join을 적용한다",
                    "best_for": "단일 스트래글러(Straggler) 태스크로 인한 Glue/EMR 배치 시간 지연 및 Executor OOM 근본 해결",
                    "constraint": "Broadcast Join은 드라이버/익스큐터 메모리에 적재 가능한 소형 디멘전 테이블에만 적용해야 하며 대용량 테이블에 강제하면 OOM이 발생함",
                    "limit": "데이터 스큐 상황에서는 단순히 클러스터 워커 수(DPU)를 2배로 늘려도 1개 파티션을 처리하는 코어는 여전히 1개라 실행 시간이 줄지 않음",
                    "diff": "워커 증설로 해결되지 않는 Data Skew 증상과 3대 해법(AQE, Broadcast Join, Key Salting)을 정확히 판별합니다.",
                },
                {
                    "name": "Redshift 쿼리 튜닝 — VACUUM · ANALYZE · STL/SYS 뷰 진단",
                    "option": "Redshift에 대량 UPDATE/DELETE 또는 비정렬 적재가 누적되면 `VACUUM`으로 삭제 공간 회수 및 정렬 순서를 복구(최신 버전은 Auto Vacuum/Auto Analyze 동작)하고, 옵티마이저 통계 갱신을 위해 `ANALYZE`를 실행하며, `SYS_QUERY_HISTORY` / `SVV_TABLE_INFO`로 디스크 스필(Disk Spill), 브로드캐스트 조인, 스큐를 점검한다",
                    "best_for": "시간이 지날수록 느려지는 Redshift 대시보드 쿼리 응답 속도 회복 및 임시 디스크 스필 제거",
                    "constraint": "대량 삭제 후 정렬이 깨진 테이블에 `VACUUM`이 제때 돌지 않으면 Zone Map 효율이 떨어져 전체 블록을 스캔하게 됨",
                    "limit": "행 단건 `INSERT/DELETE`를 루프로 반복하면 커밋과 스냅샷 오버헤드가 폭증하므로 반드시 S3 스테이징 후 `COPY` 일괄 적재를 써야 함",
                    "diff": "Redshift `COPY`(S3 병렬 적재), `VACUUM`(공간 회수·재정렬), `ANALYZE`(통계 갱신), Disk Spill(메모리 부족→WLM 메모리 증설)을 구분합니다.",
                },
                {
                    "name": "Athena · Glue FinOps — Pushdown Predicate · Workgroup 비용 통제",
                    "option": "Athena에서는 Workgroup별로 쿼리당 스캔 데이터 상한(Data Usage Control)을 걸어 `SELECT *` 폭탄을 차단하고 Parquet+파티션 프루닝을 적용하며, Glue에서는 `push_down_predicate`로 S3 파티션 전체를 메모리에 올리기 전 필터링하고 `job_bookmark`와 `Flex` 실행으로 DPU 비용을 절감한다",
                    "best_for": "멀티팀 셀프서브 분석 환경에서 예기치 않은 수천만 원대 스캔/컴퓨트 과금 폭증 예방",
                    "constraint": "Glue `push_down_predicate`는 DynamicFrame 생성 시 카탈로그의 파티션 키 컬럼에 대해서만 동작함",
                    "limit": "Athena에서 CSV/JSON 원본을 압축·파티셔닝 없이 그대로 두고 `LIMIT 10`만 붙여도 내부적으로 전체 파일(또는 전체 파티션)을 스캔해 과금될 수 있음",
                    "diff": "Athena 과금 단위(스캔 바이트당 $5/TB) 절감 기법과 Glue `push_down_predicate` vs 일반 Spark `.filter()`의 차이를 확인합니다.",
                },
            ]),
        ]),
        ("domain4", "🔐", "D4: 데이터 보안 · 거버넌스", 18, 360, "Domain 4: Data Security and Governance (18%)", [
            ("AWS Lake Formation 세밀한 접근 제어 & 거버넌스", [
                {
                    "name": "Lake Formation LF-TBAC (Tag-Based Access Control) 확장형 권한 관리",
                    "option": "테이블과 컬럼 수가 수천 개로 늘어날 때 사용자/역할마다 개별 테이블 리소스 권한(Named Resource)을 매번 부여하는 대신, 카탈로그 DB/테이블/컬럼에 LF-Tag(예: `classification=pii`, `domain=sales`)를 부착하고 IAM 역할에 태그 표현식 기반 권한을 부여해 신규 테이블 생성 시에도 권한이 자동 상속되게 한다",
                    "best_for": "수백 개 팀과 수만 개 테이블이 존재하는 엔터프라이즈 데이터 레이크의 최소 권한 운영 자동화",
                    "constraint": "기존 S3 버킷 정책 및 IAM 정책 기반 접근 제어와 충돌하지 않도록 Lake Formation의 `IAMAllowedPrincipals` 기본 권한을 제거하고 Data Location을 등록해야 함",
                    "limit": "태그 설계(Taxonomies) 없이 무분별하게 LF-Tag를 남발하면 오히려 권한 상속 경로 추적이 어려워짐",
                    "diff": "Named Resource 방식(소규모·정적 테이블) vs LF-TBAC(대규모·신규 테이블 자동 상속)의 확장성 차이를 판별합니다.",
                },
                {
                    "name": "Lake Formation Row-Level · Column-Level · Cell-Level 보안 (Data Filters)",
                    "option": "동일한 S3 Parquet 테이블에 대해 부서/국가별로 허용된 행(Row Filter, 예: `region = 'KR'`)만 조회하고 민감 컬럼(예: 주민번호, 급여)은 제외(Column Exclusion/Inclusion)하거나 조합해 셀 단위(Cell-Level)로 접근을 통제하는 Lake Formation Data Filters를 적용한다",
                    "best_for": "민감 정보 보호를 위해 부서별로 S3 데이터를 물리적으로 복제·분리 저장하지 않고 단일 골드 테이블에서 통합 보안 제공",
                    "constraint": "Athena, Redshift Spectrum, EMR(Lake Formation 통합), Glue ETL 등 Lake Formation Credential Vending을 지원하는 엔진을 통해 접근해야 함",
                    "limit": "사용자에게 S3 버킷 직접 읽기(`s3:GetObject`) IAM 권한을 그대로 열어두면 Lake Formation의 행/열 필터를 우회해 원본 파일을 읽을 수 있음",
                    "diff": "S3 복제 없이 단일 테이블에 다중 부서 권한을 적용하는 Lake Formation Data Filters와 S3 직접 IAM 접근 차단의 필수성을 확인합니다.",
                },
                {
                    "name": "Lake Formation 권한 모델 vs IAM/S3 Policy 우선순위 및 Hybrid Access Mode",
                    "option": "Lake Formation이 관리하는 테이블은 IAM 정책에서 Glue/S3 최소 접근 허용 후 Lake Formation이 발급하는 임시 자격 증명(Credential Vending)으로 세밀하게 통제하며, 기존 IAM 기반 레거시 파이프라인을 점진적으로 Lake Formation으로 전환할 때는 Hybrid Access Mode를 활용한다",
                    "best_for": "무중단으로 레거시 S3/IAM 기반 데이터 레이크를 Lake Formation 중앙 거버넌스로 마이그레이션",
                    "constraint": "Lake Formation 관리 모드에서 기본값인 `IAMAllowedPrincipals` 그룹에 Super 권한이 남아 있으면 Lake Formation 세밀한 권한 제어가 무력화됨",
                    "limit": "Redshift 내부 로컬 테이블의 행/열 권한은 Lake Formation이 아닌 Redshift 네이티브 RLS(Row-Level Security) 및 Dynamic Data Masking(DDM)으로 제어함",
                    "diff": "S3 데이터 레이크(Lake Formation) vs Redshift 내부 테이블(Redshift RLS/DDM)의 세밀한 보안 제어 주체를 구분합니다.",
                },
                {
                    "name": "Cross-Account Lake Formation Sharing (RAM + Resource Links)",
                    "option": "중앙 데이터 레이크 계정의 카탈로그 DB/테이블이나 LF-Tag를 AWS RAM(Resource Access Manager)으로 소비자 계정에 공유하면, 소비자 계정에서는 S3 데이터를 복제하지 않고 Resource Link를 생성해 자신의 Athena/Redshift Spectrum으로 즉시 조인·쿼리한다",
                    "best_for": "멀티 계정 Data Mesh 아키텍처에서 스토리지 중복 비용과 파이프라인 복사 지연 없는 안전한 교차 계정 데이터 공유",
                    "constraint": "공유 데이터의 S3 객체가 SSE-KMS로 암호화되어 있다면 소비자 계정의 IAM 역할에도 해당 KMS CMK의 `kms:Decrypt` 권한을 부여해야 함",
                    "limit": "Resource Link 자체는 별칭(Alias)이므로 소비자 계정 관리자가 로컬 사용자에게 권한을 재위임하려면 `GRANTABLE` 옵션과 로컬 GRANT 관리가 필요함",
                    "diff": "S3 Cross-Account Bucket Policy(버킷/접두사 단위) vs Lake Formation + RAM + Resource Link(테이블/행/열 단위 공유)의 차이를 확인합니다.",
                },
            ]),
            ("암호화 · 키 관리 · 토큰화/마스킹 · 자격 증명 관리", [
                {
                    "name": "Amazon S3 암호화 (SSE-S3 · SSE-KMS · SSE-C) & S3 Bucket Key",
                    "option": "감사 추적과 키 회전·접근 제어가 필요한 규제 데이터 레이크는 고객 관리형 키(CMK) 기반 SSE-KMS를 적용하고, 수백만 개 소형 Parquet 파일 읽기/쓰기 시 KMS API 스로틀링과 호출 비용을 최대 99% 줄이기 위해 반드시 S3 Bucket Key를 활성화한다",
                    "best_for": "CloudTrail을 통한 데이터 복호화 감사 추적 보장 및 대규모 스파크/Athena 환경에서의 KMS 비용·스로틀링 최적화",
                    "constraint": "S3 버킷 정책이나 SCP로 `s3:x-amz-server-side-encryption` 헤더 또는 전송 중 암호화(`aws:SecureTransport`)를 강제해야 비암호화 업로드를 차단할 수 있음",
                    "limit": "SSE-KMS 사용 시 IAM 역할에 `s3:GetObject`만 있고 KMS 키 정책/IAM에 `kms:Decrypt`가 없으면 접근이 거부됨",
                    "diff": "SSE-S3(기본 암호화·키 제어 없음) vs SSE-KMS(CMK 감사·세밀 제어) vs S3 Bucket Key(KMS 호출 99% 절감)의 역할을 판별합니다.",
                },
                {
                    "name": "전송 중 암호화(TLS) & Glue/Redshift/MSK 종단 간 암호화",
                    "option": "S3 버킷 정책에 `aws:SecureTransport: false` 조건으로 `Deny`를 걸어 HTTPS(TLS)만 허용하고, Redshift 클러스터는 KMS 암호화(Enhanced VPC Routing 병행)를, Glue 잡은 Security Configuration으로 S3·CloudWatch 로그·Job Bookmark 모두 KMS 암호화를 강제한다",
                    "best_for": "컴플라이언스 감사(PCI-DSS, HIPAA, GDPR)에서 저장 중(At-Rest) 및 전송 중(In-Transit) 전 구간 암호화 증빙",
                    "constraint": "기존 비암호화 Redshift 클러스터를 KMS 암호화로 전환할 때는 스냅샷 복사 및 암호화 클러스터 복원 절차가 필요함",
                    "limit": "Glue 잡에서 S3 출력만 암호화하고 CloudWatch Logs나 임시 S3 스필(Temp Dir)을 암호화하지 않으면 민감 에러 데이터가 평문 로그에 남을 수 있음",
                    "diff": "Glue Security Configuration(S3 + CloudWatch + Job Bookmarks 암호화)과 S3 SecureTransport 버킷 정책의 핵심 포인트를 확인합니다.",
                },
                {
                    "name": "PII 비식별화 · 동적 데이터 마스킹(DDM) · 토큰화(Tokenization)",
                    "option": "분석에 불필요한 개인식별정보(PII)는 수집/정제 단계(Glue/DataBrew/Lambda)에서 SHA-256 해시·HMAC 또는 토큰화로 비가역/가역 익명화하고, Redshift DWH에서는 역할별로 원본 또는 마스킹된 값(`***-1234`)을 반환하는 Dynamic Data Masking(DDM) 정책을 적용한다",
                    "best_for": "데이터 분석·ML 학습 가치는 유지하면서도 개인정보 노출 위험과 GDPR/개인정보보호법 규제 범위를 최소화",
                    "constraint": "단순 SHA-256 해시는 레인보우 테이블 공격에 취약하므로 솔트(Salt)나 비밀 키 기반 HMAC 또는 KMS/전용 토큰 금고(Token Vault)를 사용해야 함",
                    "limit": "원본 식별자로 역추적이 필요한 고객 알림 업무에는 단방향 해시 대신 가역적 토큰화 또는 역할 기반 DDM을 적용해야 함",
                    "diff": "수집 단계 영구 마스킹/토큰화(Glue/DataBrew) vs 조회 시점 동적 마스킹(Redshift DDM)의 사용 구분을 판별합니다.",
                },
                {
                    "name": "AWS Secrets Manager vs Systems Manager Parameter Store 자격 증명 보안",
                    "option": "RDS/Redshift/외부 API 접속 DB 비밀번호를 Glue, Lambda, MWAA 코드에 하드코딩하지 않고 AWS Secrets Manager에 저장해 자동 교체(Automatic Rotation)를 구성하며, 비비밀 일반 환경 설정 파라미터는 비용 효율적인 Parameter Store를 사용한다",
                    "best_for": "소스 코드 및 Git 저장소 내 DB 크레덴셜 노출 원천 차단 및 무중단 비밀번호 자동 로테이션",
                    "constraint": "Glue Connection이나 Redshift Federated Query에서 Secrets Manager 시크릿을 읽을 때 실행 역할에 `secretsmanager:GetSecretValue` 및 KMS 복호화 권한이 필요함",
                    "limit": "Parameter Store(Standard)는 무료이나 자동 비밀 교체(Rotation) 네이티브 기능이 없어 운영 DB 자격 증명에는 Secrets Manager가 표준임",
                    "diff": "Secrets Manager(자동 로테이션·DB 자격 증명) vs Parameter Store(저비용 설정 문자열)의 보안 설계 기준을 구분합니다.",
                },
            ]),
            ("프라이버시 탐지 · 비즈니스 거버넌스 · 감사 추적", [
                {
                    "name": "Amazon Macie — S3 내 PII/민감 데이터 자동 탐지 & 경보",
                    "option": "Amazon Macie를 활성화해 데이터 레이크 S3 버킷의 비암호화/퍼블릭 노출 상태를 평가하고, ML 및 정규식 기반 검색 작업(Discovery Job)으로 주민번호·신용카드·여권·AWS 비밀 키 등 민감 정보(PII)를 자동 식별해 EventBridge/Security Hub로 경보를 보낸다",
                    "best_for": "엔지니어가 인지하지 못한 채 S3 Raw/스테이징 버킷에 섞여 들어온 PII 유출 위험을 지속 탐지",
                    "constraint": "수 PB 전체 버킷을 매번 전체 스캔하면 비용이 크므로 샘플링(Sampling Depth) 설정과 신규 객체 대상 자동 민감 데이터 검색을 활용함",
                    "limit": "Macie는 S3 내 민감 데이터를 '탐지하고 경보'하는 서비스이지, 데이터 변환 파이프라인에서 직접 PII를 마스킹·삭제(Glue/DataBrew 담당)해 주지는 않음",
                    "diff": "탐지·감사(Macie) vs 마스킹·변환(Glue DataBrew/Macie 결과를 받은 Lambda·Glue) vs 비정형 텍스트 실시간 PII 제거(Amazon Comprehend)를 구분합니다.",
                },
                {
                    "name": "Amazon DataZone — 도메인 · 비즈니스 데이터 카탈로그 · 구독 워크플로우",
                    "option": "기술 스키마(Glue Data Catalog) 위에 비즈니스 용어집(Glossary), 데이터 품질·소유자 메타데이터를 얹고, 생산자 도메인이 데이터 자산(S3/Redshift)을 게시하면 소비자 도메인이 검색 후 접근 사유를 입력해 구독 승인(Approval Workflow)을 받아 자동으로 Lake Formation/Redshift 권한을 프로비저닝받는다",
                    "best_for": "조직 전반의 데이터 민주화(Self-Service Discovery)와 소유권 기반 분산 데이터 메시(Data Mesh) 거버넌스 구현",
                    "constraint": "기술 메타스토어인 Glue Data Catalog를 대체하는 것이 아니라 그 위에서 비즈니스 맥락과 접근 승인 워크플로우를 오케스트레이션함",
                    "limit": "단순 Spark ETL 잡 실행 시 컬럼 타입을 읽는 하위 엔진 연동은 Glue Data Catalog가 직접 수행함",
                    "diff": "기술 메타스토어(Glue Data Catalog) vs 세밀한 접근 제어 집행(Lake Formation) vs 비즈니스 검색·구독 승인 포털(Amazon DataZone) 3자 관계를 판별합니다.",
                },
                {
                    "name": "AWS CloudTrail Data Events · S3 Access Logs · Redshift Audit Logging",
                    "option": "S3 버킷 생성/IAM 변경 같은 제어 플레인(Management Events)뿐 아니라 누가 어떤 S3 객체를 읽고(`GetObject`) 썼는지(`PutObject`) 추적하려면 CloudTrail Data Events를 활성화하고, Redshift SQL 실행·연결 이력은 Redshift Audit Logging으로 S3/CloudWatch에 기록한다",
                    "best_for": "보안 사고 포렌식(누가 어느 시점에 어떤 민감 Parquet 파일을 조회했는가) 및 규제 감사 증빙",
                    "constraint": "CloudTrail은 기본적으로 Management Events만 무료 기록하며, S3/Lambda Data Events는 명시적으로 로깅을 켜야 기록됨(추가 비용 발생)",
                    "limit": "S3 Server Access Logging은 최선형(Best-Effort) 전달로 수 시간 지연될 수 있어 엄격한 보안 감사·실시간 탐지에는 CloudTrail Data Events가 표준임",
                    "diff": "CloudTrail Management vs Data Events(`s3:GetObject` 추적) vs S3 Server Access Logs의 정합성 및 용도 차이를 확인합니다.",
                },
                {
                    "name": "데이터 계보(Data Lineage) · AWS Config · 규정 준수 리텐션",
                    "option": "원본에서 집계 테이블까지 데이터가 어떻게 변환·이동했는지 추적하기 위해 Amazon DataZone/SageMaker Lineage/OpenLineage(Spark/Glue)를 연계하고, S3 버킷 퍼블릭 차단 해제나 KMS 비암호화 등 인프라 규정 위반은 AWS Config 규칙으로 실시간 탐지·자동 교정(Remediation)한다",
                    "best_for": "재무·규제 보고서 수치의 산출 근거 역추적(Lineage) 및 보안 설정 일탈(Drift) 상시 차단",
                    "constraint": "OpenLineage 통합을 위해서는 Glue/EMR/MWAA 작업 설정에 리니지 이벤트 에미터를 구성해야 함",
                    "limit": "리소스 구성 상태 감사(AWS Config)와 API 호출 이력 감사(CloudTrail)의 목적을 혼동하면 안 됨",
                    "diff": "인프라 설정 상태 준수 검사(AWS Config) vs API 행위 감사(CloudTrail) vs 데이터 흐름 추적(Data Lineage)을 구분합니다.",
                },
            ]),
            ("네트워크 격리 · IAM 최소 권한 · 리소스 정책", [
                {
                    "name": "VPC Gateway Endpoint (S3/DynamoDB) vs Interface Endpoint (PrivateLink)",
                    "option": "프라이빗 서브넷의 Glue, EMR, Redshift, Lambda가 퍼블릭 인터넷이나 NAT Gateway를 거치지 않고 AWS 백본으로 통신하도록 S3와 DynamoDB에는 무료 VPC Gateway Endpoint를 연결하고, KMS·Secrets Manager·Glue·Kinesis·STS 등에는 Interface Endpoint(AWS PrivateLink)를 구성한다",
                    "best_for": "NAT Gateway 데이터 처리 비용(GB당 과금) 절감 및 모든 데이터 이동 트래픽의 VPC 프라이빗 네트워크 격리",
                    "constraint": "Glue 잡이 VPC 내 RDS/Redshift/MSK에 접속하려면 Glue Network Connection을 연결해야 하며, 이 경우 같은 서브넷에서 S3에 접근하기 위한 S3 VPC Gateway Endpoint가 반드시 라우팅 테이블에 있어야 함",
                    "limit": "Gateway Endpoint는 동일 리전 내 S3/DynamoDB에만 무료로 동작하며, 온프레미스 VPN/Direct Connect에서 프라이빗으로 S3에 접근하려면 S3 Interface Endpoint(PrivateLink)가 필요함",
                    "diff": "Glue VPC Connection + S3 Gateway Endpoint 누락 시 타임아웃 장애 원인과 Gateway vs Interface Endpoint 선택 기준을 확인합니다.",
                },
                {
                    "name": "IAM 최소 권한 · Condition Keys · Permission Boundaries",
                    "option": "데이터 파이프라인 실행 역할에는 `s3:GetObject` 대상을 특정 버킷/접두사(`arn:aws:s3:::lake-silver/sales/*`)로 제한하고, `aws:PrincipalOrgID`, `aws:SourceVpc`, `s3:prefix` 같은 IAM Condition 키로 접근 맥락을 제한하며, 개발자 셀프서브 역할 생성 시 Permission Boundary로 권한 상승을 원천 차단한다",
                    "best_for": "역할 오남용 및 과도한 와일드카드(`s3:*`, `*`) 권한으로 인한 측면 이동(Lateral Movement) 방지",
                    "constraint": "S3 버킷 자체 작업(`s3:ListBucket`)과 객체 작업(`s3:GetObject`, `s3:PutObject`)의 ARN 형식(`bucket` vs `bucket/*`)이 다름을 정확히 구분해 작성해야 함",
                    "limit": "개발자에게 `iam:CreateRole` 권한을 주면서 Permission Boundary를 강제하지 않으면 Administrator 권한을 가진 새 역할을 만들어 권한을 상승시킬 수 있음",
                    "diff": "IAM Policy Condition(VPC/OrgID 강제), Bucket ARN vs Object ARN 구분, Permission Boundary의 역할을 판별합니다.",
                },
                {
                    "name": "AWS Organizations SCP & S3 Block Public Access 가드레일",
                    "option": "계정 전체에서 S3 버킷의 퍼블릭 노출을 원천 차단하기 위해 계정 수준 S3 Block Public Access를 켜고, AWS Organizations SCP(Service Control Policy)로 비암호화 S3 업로드 금지, 특정 리전 외 데이터 저장 금지, CloudTrail 중지 불가 등 조직 가드레일을 강제한다",
                    "best_for": "개별 개발자나 계정 관리자의 실수로도 조직 보안 기준이 절대 무너지지 않는 예방적 통제(Preventive Guardrail)",
                    "constraint": "SCP는 권한을 직접 부여(Allow)하지 않고 허용 가능한 최대 상한선(Boundary)만 제한하며 관리 계정(Management Account)에는 적용되지 않음",
                    "limit": "SCP만으로 세밀한 테이블·컬럼 단위 데이터 접근 제어를 구현하려 하면 관리가 불가능하므로 Lake Formation과 계층을 분리해야 함",
                    "diff": "예방적 조직 경계(SCP) vs 계정/리소스 단위 접근(IAM/Bucket Policy) vs 데이터 카탈로그 단위(Lake Formation)의 다층 방어를 확인합니다.",
                },
                {
                    "name": "VPC Flow Logs · Redshift Enhanced VPC Routing · 보안 그룹 격리",
                    "option": "Redshift의 COPY/UNLOAD 트래픽이 퍼블릭 인터넷으로 새어나가지 않고 VPC 내부 경로(VPC Endpoint/NAT/Direct Connect)만 타도록 Enhanced VPC Routing을 활성화하고, MSK·RDS·OpenSearch는 프라이빗 서브넷 배치 및 최소 포트 보안 그룹(Security Group) 체이닝으로 격리한다",
                    "best_for": "금융·공공 데이터 웨어하우스 환경의 데이터 유출(Data Exfiltration) 경로 차단 및 네트워크 흐름 감사",
                    "constraint": "Redshift Enhanced VPC Routing을 켰을 때 S3 VPC Gateway Endpoint나 적절한 라우팅이 없으면 COPY/UNLOAD 명령이 즉시 실패함",
                    "limit": "S3 VPC Endpoint 정책에서 특정 버킷만 허용하지 않으면 VPC 내부 침해된 인스턴스가 공격자 외부 계정의 S3 버킷으로 데이터를 반출할 수 있음(Endpoint Policy + `aws:ResourceOrgID`로 차단)",
                    "diff": "VPC Endpoint Policy의 `aws:ResourceOrgID`를 활용한 데이터 반출(Data Exfiltration) 방어와 Redshift Enhanced VPC Routing 동작을 판별합니다.",
                },
            ]),
        ]),
    ],
    "overview_md": "# AWS Certified Data Engineer - Associate (DEA-C01) 종합 학습 가이드\n",
    "domain_mds": {
        "domain1": "# Domain 1: Data Ingestion and Transformation (34%)\n",
        "domain2": "# Domain 2: Data Store Management (26%)\n",
        "domain3": "# Domain 3: Data Operations and Support (22%)\n",
        "domain4": "# Domain 4: Data Security and Governance (18%)\n",
    },
    "glossary_md": "# 📖 AWS Certified Data Engineer - Associate (DEA-C01) 대백과 용어사전\n",
}


def main():
    repo = "/Users/sungkyu/Study/study"
    content_dir = os.path.join(repo, AWS_DEA_CFG["slug"], "content")
    if os.path.isdir(content_dir):
        ov = os.path.join(content_dir, "overview.md")
        if os.path.exists(ov) and os.path.getsize(ov) > len(AWS_DEA_CFG["overview_md"]):
            AWS_DEA_CFG["overview_md"] = open(ov, encoding="utf-8").read()
        gl = os.path.join(content_dir, "glossary.md")
        if os.path.exists(gl) and os.path.getsize(gl) > len(AWS_DEA_CFG["glossary_md"]):
            AWS_DEA_CFG["glossary_md"] = open(gl, encoding="utf-8").read()
        for dk in list(AWS_DEA_CFG["domain_mds"].keys()):
            dp = os.path.join(content_dir, f"{dk}.md")
            if os.path.exists(dp) and os.path.getsize(dp) > len(AWS_DEA_CFG["domain_mds"][dk]):
                AWS_DEA_CFG["domain_mds"][dk] = open(dp, encoding="utf-8").read()

    build_complete_track(AWS_DEA_CFG)
    # Sync UX & CBT fixes from pmp/ and sap/
    track_root = os.path.join(repo, AWS_DEA_CFG["slug"])
    pmp_portal_js = os.path.join(repo, "pmp", "portal.js")
    if os.path.exists(pmp_portal_js):
        shutil.copy2(pmp_portal_js, os.path.join(track_root, "portal.js"))
    sap_portal_css = os.path.join(repo, "sap", "portal.css")
    if os.path.exists(sap_portal_css):
        shutil.copy2(sap_portal_css, os.path.join(track_root, "portal.css"))
    sap_cbt_css = os.path.join(repo, "sap", "cbt-app", "style.css")
    if os.path.exists(sap_cbt_css):
        shutil.copy2(sap_cbt_css, os.path.join(track_root, "cbt-app", "style.css"))


if __name__ == "__main__":
    main()
