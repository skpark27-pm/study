#!/usr/bin/env python3
"""
Build dedicated Google Cloud Professional Data Engineer (GCP PDE) track (/gcp-pde, 2,000 CBT Qs):
  - Domain 1 (22%, 440 Qs): Designing Data Processing Systems
  - Domain 2 (25%, 500 Qs): Ingesting and Processing Data
  - Domain 3 (20%, 400 Qs): Storing the Data
  - Domain 4 (33%, 660 Qs): Preparing, Maintaining, and Governing Data
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portal_factory import build_complete_track

GCP_PDE_CFG = {
    "slug": "gcp-pde",
    "prefix": "PDE",
    "title": "Google Cloud Professional Data Engineer (GCP PDE)",
    "short_title": "GCP Data Engineer (PDE)",
    "subtitle": "GCP PDE 공식 가이드 기반 · Pub/Sub·Dataflow(Beam) 스트리밍 · BigQuery/Bigtable/Spanner 설계 · Dataplex/DLP 거버넌스 · Composer & BigQuery ML & 2,000문항 CBT",
    "badge_text": "GOOGLE CLOUD · DATA",
    "accent": "#059669",
    "accent_dark": "#047857",
    "accent_light": "#ecfdf5",
    "grad_end": "#064e3b",
    "passing_pct": 70,
    "passing_label": "70% 이상 (GCP Professional)",
    "official_count": 60,
    "official_min": 120,
    "glossary_placeholder": "키워드 검색 (예: BigQuery, BigLake, Bigtable Row Key, Hotspotting, Spanner, Pub/Sub, Dataflow, Apache Beam, Watermark, Trigger, Dataproc, Datastream CDC, Dataform, Dataplex, Cloud DLP, Cloud Composer, BQML)...",
    "seed": 20261252,
    "svgs": [
        (
            "01_gcp_pde_streaming_lakehouse.svg",
            "GCP PDE: Streaming Ingestion, Processing & Lakehouse Architecture",
            "D1 아키텍처 설계 · D2 Pub/Sub·Dataflow(Beam)·Datastream CDC·Dataproc · BigQuery/BigLake 레이크하우스",
            [
                ("1. Sources & Ingest", "STREAMING & CDC", [
                    ("Pub/Sub Messaging", "글로벌 At-Least-Once · Ordering"),
                    ("Datastream CDC", "MySQL·Postgres·Oracle 실시간 복제"),
                    ("Storage Transfer", "온프렘·S3·GCS 대용량 배치 이관"),
                    ("Transfer Appliance", "오프라인 100TB~PB 물리 이관"),
                ]),
                ("2. Stream & Batch", "SERVERLESS & SPARK", [
                    ("Dataflow (Beam)", "통합 스트림/배치 · Watermark"),
                    ("Dataproc Serverless", "Spark 자동 스케일 · GCS 분리"),
                    ("Cloud Data Fusion", "노코드 CDAP 기반 시각적 ETL"),
                    ("Dataform (ELT)", "BigQuery SQL 변환 · Git CI/CD"),
                ]),
                ("3. Lakehouse Store", "OPEN FORMAT & OLAP", [
                    ("GCS + BigLake", "Apache Iceberg · 통합 권한 제어"),
                    ("BigQuery Storage", "Capacitor 열기반 · 파티션/클러스터"),
                    ("Bigtable NoSQL", "ms 저지연 · Row Key 분산 설계"),
                    ("Cloud Spanner", "글로벌 ACID · TrueTime 분산 SQL"),
                ]),
                ("4. Serving & BI", "ANALYTICS & INSIGHTS", [
                    ("BI Engine", "서브초 인메모리 BigQuery 가속"),
                    ("Looker Studio / BI", "시맨틱 계층 · 실시간 대시보드"),
                    ("BigQuery Omni", "AWS S3 · Azure Blob 크로스 분석"),
                    ("Analytics Hub", "Zero-Copy 데이터 셰어링/마켓"),
                ]),
            ],
        ),
        (
            "02_gcp_pde_storage_governance_ml.svg",
            "GCP PDE: Storage Optimization, Governance, Orchestration & ML",
            "D3 스토리지·성능 최적화 · D4 Dataplex/DLP 거버넌스 · Cloud Composer · BigQuery ML & Vertex AI",
            [
                ("1. Storage Tuning", "COST & LATENCY", [
                    ("BQ Partition/Cluster", "시간/정수 범위 분할 + 정렬 프루닝"),
                    ("BQ Slots & Editions", "Autoscaling 슬롯 · Flex/Enterprise"),
                    ("Bigtable Key Design", "Reverse TS · Salting · No Hotspots"),
                    ("GCS Lifecycle", "Standard→Nearline→Coldline→Archive"),
                ]),
                ("2. Security & Gov", "DATA MESH & DLP", [
                    ("Dataplex Catalog", "통합 메타데이터 · 데이터 품질/리니지"),
                    ("Cloud DLP (SDP)", "PII 탐지 · 마스킹 · FPE 토큰화"),
                    ("Fine-Grained ACL", "Policy Tag 열 보안 · Row Access"),
                    ("Authorized Views", "원본 테이블 비노출 안전 공유"),
                ]),
                ("3. Orchestration", "WORKFLOW & OPS", [
                    ("Cloud Composer 2/3", "관리형 Airflow DAG · Auto-scaling"),
                    ("Workflows / Scheduler", "경량 서버리스 API 오케스트레이션"),
                    ("Cloud Monitoring", "Lag/Watermark 지연 알림 · SLA"),
                    ("Cloud Audit Logs", "Data Access 로그 · KMS CMEK"),
                ]),
                ("4. Analytics & ML", "BQML & VERTEX AI", [
                    ("BigQuery ML (BQML)", "SQL 기반 회귀·분류·시계열·LLM"),
                    ("Vertex AI Feature", "온라인/오프라인 피처 스토어 서빙"),
                    ("Vertex AI Pipelines", "Kubeflow 기반 재현 가능한 MLOps"),
                    ("Vector Search / GenAI", "EMBEDDING + VECTOR_SEARCH RAG"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "🏗️", "D1: 데이터 처리 시스템 설계", 22, 440, "Domain 1: Designing Data Processing Systems (22%)", [
            ("스토리지 & 데이터베이스 선택 매트릭스 (Storage Decision Matrix)", [
                {
                    "name": "BigQuery vs Cloud Storage + BigLake (OLAP·레이크하우스 선택)",
                    "option": "페타바이트급 SQL 분석·BI·집계 워크로드에는 서버리스 열기반(Capacitor) 데이터 웨어하우스인 BigQuery를 사용하고, 비정형 파일·원시 데이터 레이크·오픈 테이블(Apache Iceberg) 공유에는 Cloud Storage + BigLake를 결합한다",
                    "best_for": "대규모 애드혹 SQL 분석, BI 대시보드 서빙, 페타바이트급 데이터 웨어하우스 구축 및 오픈 포맷 기반 레이크하우스 통합",
                    "constraint": "단건 행 업데이트(OLTP)나 10ms 미만 키-값 초저지연 단건 조회에는 부적합하므로 트랜잭션 DB와 역할을 분리해야 함",
                    "limit": "올바른 트랜잭션 엔진(Cloud SQL/Spanner) 대신 BigQuery에 빈번한 단건 INSERT/UPDATE를 수행하면 슬롯 경합과 지연이 급증함",
                    "diff": "분석용 OLAP(BigQuery)와 객체 스토리지/오픈 레이크(GCS+BigLake)의 경계를 명확히 구분합니다.",
                },
                {
                    "name": "Cloud Bigtable vs Cloud Spanner vs Cloud SQL vs Firestore (운영 DB 매트릭스)",
                    "option": "초당 수백만 건 시계열·IoT·추천 피처 등 ms 단위 단일 키 스캔 NoSQL에는 Cloud Bigtable, 글로벌 다중 리전 수평 확장 + 외부 일관성 ACID SQL에는 Cloud Spanner, 리전 내 RDBMS 호환 OLTP에는 Cloud SQL/AlloyDB, 모바일·웹 오프라인 동기화 문서 DB에는 Firestore를 선택한다",
                    "best_for": "워크로드의 일관성 모델(ACID vs Eventual), 쿼리 패턴(SQL Join vs Row Key Range), 확장 범위(리전 vs 글로벌)에 맞춘 최적 DB 선정",
                    "constraint": "Cloud Bigtable은 SQL JOIN과 다중 행 트랜잭션을 지원하지 않으며, Cloud SQL은 수직 확장 한계(단일 쓰기 마스터)가 존재함",
                    "limit": "수백 TB 글로벌 트랜잭션 금융 원장에 Cloud SQL을 쓰거나, 조인이 복잡한 ERP에 Bigtable을 적용하면 아키텍처 재구축이 불가피함",
                    "diff": "GCP 4대 운영/NoSQL 스토리지의 결정 트리(SQL/NoSQL, 글로벌/리전, 지연/일관성)를 판별합니다.",
                },
                {
                    "name": "Memorystore (Redis/Memcached)와 캐싱 계층 설계",
                    "option": "Bigtable이나 Cloud SQL 앞단에 서브밀리초 응답의 인메모리 캐시(Memorystore for Redis)를 배치해 반복 읽기 부하를 흡수하고 세션 상태·리더보드·실시간 카운터를 처리한다",
                    "best_for": "동일 핫 키 반복 조회 완화, 게임 리더보드(Sorted Set), 세션 스토어 및 1ms 이하 초저지연 API 응답",
                    "constraint": "인메모리 스토리지 특성상 GB당 단가가 높고 휘발성 위험이 있으므로 영구 원장 데이터는 반드시 하위 DB에 저장해야 함",
                    "limit": "영구 보존·복잡한 분석 집계가 필요한 원천 데이터를 Memorystore에만 저장하면 노드 장애·메모리 축출(Eviction) 시 데이터 유실이 발생함",
                    "diff": "캐시 계층(Memorystore)과 영구 데이터베이스(Spanner/Bigtable/Cloud SQL)의 역할 분담을 확인합니다.",
                },
                {
                    "name": "AlloyDB for PostgreSQL vs Cloud SQL (고성능 PostgreSQL 선택)",
                    "option": "표준 PostgreSQL 호환성·소규모~중규모 OLTP에는 Cloud SQL을 선택하고, 대규모 엔터프라이즈 PostgreSQL 워크로드·높은 쓰기 처리량·하이브리드 분석(HTAP 칼럼 엔진)이 필요하면 AlloyDB를 선택한다",
                    "best_for": "기존 Oracle/PostgreSQL의 최소 코드 수정 마이그레이션 및 읽기 복제본 지연 최소화(분산 스토리지 계층 공유)",
                    "constraint": "글로벌 다중 리전 Active-Active 쓰기와 페타바이트급 수평 샤딩이 필요하면 AlloyDB 대신 Cloud Spanner가 적합함",
                    "limit": "단순 소규모 웹 앱에 고비용 AlloyDB 클러스터를 과잉 프로비저닝하거나, 글로벌 분산 쓰기가 필요한 곳에 단일 리전 DB를 고집하면 안 됨",
                    "diff": "리전 고성능 PostgreSQL(AlloyDB)과 글로벌 분산 SQL(Spanner)의 선택 기준을 비교합니다.",
                },
            ]),
            ("스키마 설계 · 비정규화 · 멀티테넌시 (Schema & Data Modeling)", [
                {
                    "name": "BigQuery 중첩·반복 필드(STRUCT & ARRAY) 기반 비정규화",
                    "option": "BigQuery에서는 3정규형(3NF) 다중 테이블 JOIN 대신, 부모-자식 관계(예: 주문과 주문상세 품목)를 STRUCT(RECORD)와 ARRAY(REPEATED)로 중첩·비정규화해 단일 테이블 스캔으로 셔플 비용을 제거한다",
                    "best_for": "주문-항목, 클릭스트림-이벤트 속성 등 1:N 계층형 데이터를 고성능·저비용으로 분석해야 하는 데이터 웨어하우스",
                    "constraint": "조회 시 UNNEST() 연산자를 통해 배열 요소를 평탄화해야 하며, 과도하게 큰 단일 행(최대 100MB 제한)을 피해야 함",
                    "limit": "OLTP용 RDBMS처럼 수십 개 테이블로 잘게 쪼갠 뒤 BigQuery에서 매번 대규모 JOIN을 수행하면 슬롯·셔플 병목이 발생함",
                    "diff": "BigQuery 표준 모범 사례인 STRUCT/ARRAY 중첩 스키마와 RDBMS 정규화 모델의 차이를 판별합니다.",
                },
                {
                    "name": "스타 스키마(Star Schema) vs 완전 비정규화(OBT) 트레이드오프",
                    "option": "차원 테이블(Dimension)이 자주 변하거나 여러 팩트(Fact)에서 공유될 때는 스타 스키마를 유지하되, 조회 성능이 최우선이고 차원 변동이 적으면 OBT(One Big Table) 또는 구체화된 뷰(Materialized View)로 비정규화한다",
                    "best_for": "BI 도구의 일관된 거버넌스(스타 스키마)와 초고속 대시보드 응답(비정규화/MV) 간의 균형 설계",
                    "constraint": "OBT는 차원 속성(예: 고객 등급) 변경 시 과거 수억 행을 일괄 갱신(DML)해야 하는 유지보수 비용이 발생함",
                    "limit": "자주 변경되는 대형 차원 테이블을 무조건 OBT로 병합하면 매 변경마다 대량 재기록(Rewrite) 비용이 폭증함",
                    "diff": "BigQuery 환경에서 스타 스키마 유지 조건과 OBT/Materialized View 활용 시점을 구분합니다.",
                },
                {
                    "name": "Cloud Spanner 인터리브 테이블(Interleaved Tables) 설계",
                    "option": "부모 테이블(예: Customers)의 기본 키를 자식 테이블(예: Orders) 기본 키의 접두사로 포함시켜 INTERLEAVE IN PARENT로 선언함으로써 부모-자식 행을 물리적으로 같은 Split에 공동 배치(Co-location)한다",
                    "best_for": "부모와 자식 데이터를 함께 조회하는 JOIN 지연을 최소화하고 분산 트랜잭션 네트워크 홉을 제거할 때",
                    "constraint": "자식 테이블의 기본 키는 반드시 부모 기본 키로 시작해야 하며, 1:N 계층이 아닌 N:M 관계에는 적용할 수 없음",
                    "limit": "연관 조회가 빈번한 Spanner 테이블을 독립 루트 테이블로 분리하면 크로스 노드 분산 조인으로 지연 시간이 급증함",
                    "diff": "Spanner 고유의 물리적 데이터 지역성 최적화 기법인 Interleaved Table과 BigQuery STRUCT의 차이를 확인합니다.",
                },
                {
                    "name": "데이터 스키마 진화(Schema Evolution) & Avro/Protobuf/Parquet 전략",
                    "option": "스트리밍 파이프라인과 레이크하우스에서는 스키마 변경(컬럼 추가/기본값)을 무중단으로 수용하기 위해 Pub/Sub 스키마 레지스트리(Avro/Protobuf)와 BigQuery 스키마 자동 감지/허용 옵션을 결합한다",
                    "best_for": "업스트림 마이크로서비스의 필드 추가 시 다운스트림 Dataflow/BigQuery 파이프라인이 중단되지 않도록 보호",
                    "constraint": "기존 컬럼의 데이터 타입 호환 불가 변경(예: STRING→INT64)이나 필수 필드 삭제는 하위 호환성을 깨므로 새 필드 또는 뷰 계층으로 흡수해야 함",
                    "limit": "CSV/JSON 무스키마 문자열만 주고받다 오타·타입 불일치가 발생하면 Dead-Letter Queue 폭주와 데이터 유실로 이어짐",
                    "diff": "스키마 레지스트리와 자기 서술형 포맷(Avro/Parquet)을 통한 파이프라인 복원력 확보 전략을 판별합니다.",
                },
            ]),
            ("마이그레이션 · 하이브리드 · 멀티클라우드 (Migration & Hybrid)", [
                {
                    "name": "Storage Transfer Service vs gsutil/gcloud storage vs Transfer Appliance",
                    "option": "AWS S3·Azure Blob·HTTP·온프렘 NAS의 대용량 정기 동기화에는 Storage Transfer Service(관리형·에이전트 기반)를, 소규모·스크립트 작업에는 gcloud storage를, 네트워크 대역폭이 부족한 100TB~PB급 오프라인 이관에는 Transfer Appliance를 사용한다",
                    "best_for": "네트워크 속도·데이터 총량·일회성/정기성 여부에 따라 가장 비용 효율적이고 빠른 데이터 이관 경로 선정",
                    "constraint": "Transfer Appliance는 물리적 배송·암호화 복호화 시간이 소요되므로 1Gbps 이상 전용선으로 며칠 내 전송 가능하면 온라인 전송이 빠름",
                    "limit": "10Mbps 저속 회선으로 500TB 온프렘 데이터를 gsutil 단일 클라이언트로 밀어 넣으면 수년이 걸려 마이그레이션 일정이 파탄남",
                    "diff": "데이터 크기와 네트워크 대역폭 계산에 따른 GCP 데이터 이관 도구 선택 문제를 판별합니다.",
                },
                {
                    "name": "BigQuery Data Transfer Service (DTS) & Batch SQL Translator",
                    "option": "Teradata·Redshift·Snowflake·Oracle 등 레거시 데이터 웨어하우스에서 BigQuery로 이관할 때는 BigQuery Migration Service(스키마 평가·Batch SQL Translator)와 DTS(SaaS·S3·타 DW 커넥터)를 활용해 변환과 적재를 자동화한다",
                    "best_for": "수천 개의 레거시 SQL 스크립트와 저장 프로시저를 BigQuery GoogleSQL 방언으로 일괄 변환하고 검증할 때",
                    "constraint": "방언별 고유 확장 함수나 동적 SQL 일부는 번역기 이후 수동 검토 및 데이터 정합성 대사(Data Validation Tool)가 필요함",
                    "limit": "수만 줄의 Teradata BTEQ 스크립트를 수작업으로 재작성하거나 비즈니스 로직 검증 없이 단순 테이블 복사만 수행하면 전환 실패 위험이 큼",
                    "diff": "레거시 DW 마이그레이션 시 BigQuery Migration Service와 DVT(Data Validation Tool)의 역할을 확인합니다.",
                },
                {
                    "name": "Database Migration Service (DMS) vs Datastream (이관 대 실시간 복제)",
                    "option": "온프렘/타 클라우드 MySQL·PostgreSQL·Oracle을 Cloud SQL/AlloyDB로 최소 다운타임 통째 이관할 때는 Database Migration Service(DMS)를, 운영 DB의 변경분(CDC)을 BigQuery·GCS로 지속 스트리밍 분석할 때는 Datastream을 사용한다",
                    "best_for": "서비스 DB 자체 이전(DMS)과 분석용 실시간 CDC 파이프라인 구축(Datastream)의 목적별 정확한 도구 매칭",
                    "constraint": "DMS는 동종/이종 운영 DB로의 컷오버(Cutover)에 특화되어 있으며, Datastream은 서버리스 CDC로 BigQuery/GCS 싱크에 최적화됨",
                    "limit": "BigQuery 실시간 분석 파이프라인을 위해 DMS를 쓰거나, Cloud SQL 버전 업그레이드 컷오버에 Datastream만 단독 적용하면 기능이 맞지 않음",
                    "diff": "운영 DB 마이그레이션(DMS)과 분석용 서버리스 CDC(Datastream)의 시험 단골 구분 포인트를 확인합니다.",
                },
                {
                    "name": "BigQuery Omni & Analytics Hub (멀티클라우드·제로 카피 공유)",
                    "option": "데이터 주권·이그레스 비용 때문에 AWS S3나 Azure Blob에 데이터를 그대로 둔 채 쿼리해야 할 때는 BigQuery Omni를 사용하고, 조직 간·외부 파트너 간 BigQuery 데이터셋 복제 없는 안전한 공유에는 Analytics Hub를 사용한다",
                    "best_for": "멀티클라우드 데이터 이동 비용(Egress) 제거 및 부서·협력사 간 Zero-Copy 데이터 마켓플레이스 운영",
                    "constraint": "BigQuery Omni는 데이터가 저장된 타 클라우드 리전 내 관리형 컴퓨팅을 사용하므로 교차 클라우드 대용량 결과 반환 시 전송 비용을 고려해야 함",
                    "limit": "타 클라우드에 있는 수백 TB 로그를 매주 GCS로 전량 복사해 분석하면 막대한 Egress 요금과 이중 저장 비용이 발생함",
                    "diff": "멀티클라우드 제자리 분석(BigQuery Omni)과 GCP 내 Zero-Copy 공유(Analytics Hub)의 목적을 구분합니다.",
                },
            ]),
            ("유연성 · 장애 복구 · SLA & 비용 설계 (Resilience, HA/DR & FinOps)", [
                {
                    "name": "RTO/RPO 기반 리전 vs 멀티리전 데이터 배치 전략",
                    "option": "엄격한 RPO=0 및 리전 장애 자동 페일오버가 필요하면 Cloud Spanner 멀티리전 또는 BigQuery/GCS 듀얼-멀티리전 + Cross-Region Replication을 적용하고, 비용 최적화와 데이터 레지던시 준수가 우선이면 단일 리전 + 교차 리전 백업/스냅샷을 구성한다",
                    "best_for": "비즈니스 연속성 요구사항(RTO/RPO)과 규제(데이터 주권), 네트워크 복제 비용 간의 아키텍처 트레이드오프 최적화",
                    "constraint": "멀티리전 구성은 교차 리전 복제 트래픽 비용과 쓰기 합의 지연(Latency)을 수반하므로 모든 워크로드에 무조건 적용해서는 안 됨",
                    "limit": "단일 리전 Cloud SQL만 운영하면서 RPO=0·리전 재해 무중단 SLA를 약속하면 리전 장애 시 데이터 손실과 복구 지연이 발생함",
                    "diff": "RTO/RPO 요구사항에 따른 리전·듀얼리전·멀티리전 스토리지 및 DB 선택 기준을 확인합니다.",
                },
                {
                    "name": "Private Google Access · VPC Service Controls 데이터 경계 설계",
                    "option": "외부 인터넷 노출 없이 온프렘(Cloud Interconnect/VPN) 및 VPC 내부에서 BigQuery·GCS·Dataflow로 안전하게 접근하려면 Private Google Access를 켜고, 데이터 반출(Exfiltration) 차단을 위해 VPC Service Controls(VPC-SC) 경계를 설정한다",
                    "best_for": "금융·의료 등 규제 산업에서 승인된 프로젝트·VPC 외부로의 무단 데이터 복사(예: 외부 버킷으로 Export) 원천 차단",
                    "constraint": "VPC-SC 경계 내부의 Dataflow·BigQuery 등 서비스 간 합법적 연동에는 Ingress/Egress 규칙 및 서비스 에이전트 권한 예외가 정확히 정의되어야 함",
                    "limit": "IAM 권한만 제한하고 VPC-SC를 구성하지 않으면 공격자가 탈취한 크리덴셜로 외부 개인 GCP 프로젝트 버킷에 데이터를 복제 유출할 수 있음",
                    "diff": "IAM(신원 기반 접근 제어)과 VPC Service Controls(네트워크·프로젝트 경계 기반 반출 차단)의 보완 관계를 판별합니다.",
                },
                {
                    "name": "서버리스 vs 관리형 클러스터(Dataflow/Dataproc Serverless vs Dataproc GCE)",
                    "option": "스파크/하둡 레거시 튜닝이나 HDFS 영속 클러스터 의존성이 없다면 운영 부담과 유휴 비용이 없는 Dataflow 또는 Dataproc Serverless(배치/노트북)를 우선 선택하고, 세밀한 커널·라이브러리 제어와 선점형(Spot) VM 클러스터 최적화가 필요할 때만 GCE 기반 Dataproc을 사용한다",
                    "best_for": "인프라 프로비저닝·패치·오토스케일링 관리 오버헤드 최소화 및 작업 단위 종량제 비용 절감",
                    "constraint": "장시간 실행되는 기존 YARN/Spark 커스텀 환경이나 특정 HDFS 에코시스템 의존성이 크면 Dataproc Ephemeral(작업별 생성-삭제) 클러스터가 유리함",
                    "limit": "하루 1시간 도는 배치 ETL을 위해 상시 가동(Persistent) 대형 Dataproc 클러스터를 24시간 띄워두면 막대한 컴퓨팅 비용이 낭비됨",
                    "diff": "Dataproc 상시 클러스터 대비 Ephemeral 클러스터 + GCS 분리 저장, 그리고 Dataproc Serverless의 선택 기준을 확인합니다.",
                },
                {
                    "name": "BigQuery Slot Capacity (On-Demand vs Editions) 비용 아키텍처",
                    "option": "탐색적·간헐적 쿼리에는 스캔 바이트당 과금되는 On-Demand 모델을 쓰고, 예측 가능한 상시 고부하 워크로드에는 Baseline + Autoscale 슬롯 기반의 BigQuery Editions(Standard/Enterprise/Enterprise Plus)를 적용한다",
                    "best_for": "예측 가능한 월간 비용 통제와 다중 팀 간 워크로드 격리(Reservations & Assignments)",
                    "constraint": "Editions 전환 시 최소 슬롯 약정 및 1분 단위 오토스케일링 특성을 이해하고, 미최적화 쿼리의 슬롯 독점을 방지해야 함",
                    "limit": "스캔량이 페타바이트 단위로 폭증하는 상시 대시보드에 On-Demand만 고수하면 요금 폭탄이 발생하며, 반대로 소량 쿼리에 대규모 약정 슬롯을 사면 유휴 낭비가 생김",
                    "diff": "BigQuery On-Demand(TB당 과금)와 Capacity(슬롯 시간당 과금) 모델의 손익분기점과 Editions 차이를 구분합니다.",
                },
            ]),
        ]),
        ("domain2", "🌊", "D2: 데이터 수집 · 스트리밍 처리", 25, 500, "Domain 2: Ingesting and Processing Data (25%)", [
            ("Pub/Sub 메시징 · 순서 보장 · 중복 제거 (Pub/Sub Architecture)", [
                {
                    "name": "Pub/Sub At-Least-Once 전달 vs Exactly-Once Delivery & Dataflow 중복 제거",
                    "option": "Pub/Sub는 기본적으로 최소 1회(At-Least-Once) 전달을 보장하므로 중복 메시지가 발생할 수 있으며, 풀(Pull) 구독의 Exactly-Once Delivery 옵션(동일 리전 내 재전달 억제)이나 Dataflow PubsubIO의 고유 메시지 ID/속성 기반 중복 제거(Deduplication)를 결합해 최종 정확성을 확보한다",
                    "best_for": "결제·재고 차감·과금 이벤트 등 중복 집계가 치명적인 실시간 스트리밍 파이프라인",
                    "constraint": "Pub/Sub Exactly-Once Delivery는 구독(Subscription) 단위로 동작하며, 다운스트림 싱크(BigQuery 등)의 멱등성(Idempotency) 또는 Dataflow 체크포인트와 함께 설계해야 완벽함",
                    "limit": "Pub/Sub이 무조건 1회만 전달한다고 가정하고 중복 제거 로직 없이 BigQuery에 누적 SUM을 하면 매출·클릭 수가 부풀려짐",
                    "diff": "Pub/Sub 기본 At-Least-Once 특성과 Exactly-Once Delivery + Dataflow ID 기반 중복 제거의 작동 범위를 구분합니다.",
                },
                {
                    "name": "Pub/Sub Ordering Keys vs Dataflow Event-Time 정렬",
                    "option": "발행자(Publisher)가 동일한 Ordering Key(예: user_id)를 지정하고 리전 엔드포인트로 발행하면 구독자(Subscriber)에게 발행 순서대로 전달할 수 있으나, 처리량 병목을 피하고 분석 정확도를 높이려면 Dataflow에서 이벤트 타임스탬프(Event Time) 윈도우로 정렬한다",
                    "best_for": "상태 머신 전이(주문 생성→결제→취소)처럼 키 단위 엄격한 FIFO 처리가 필요한 이벤트 스트림",
                    "constraint": "Ordering Key 사용 시 한 메시지 처리가 지연/NACK되면 동일 키의 후속 메시지 전달도 모두 차단(Head-of-Line Blocking)되며 초당 키당 처리량 제한이 있음",
                    "limit": "전역 순서를 원한다고 모든 메시지에 단일 상수 Ordering Key를 넣으면 전체 스트림이 직렬화되어 처리량이 붕괴됨",
                    "diff": "Pub/Sub Ordering Key의 장점과 Head-of-Line Blocking 제약을 정확히 판별합니다.",
                },
                {
                    "name": "Dead-Letter Topics(DLT) · Ack Deadline · Snapshot/Seek 복구",
                    "option": "역직렬화 오류·스키마 불일치로 반복 실패(NACK/만료)하는 Poison Pill 메시지는 최대 전달 시도 횟수 초과 시 Dead-Letter Topic으로 격리하고, 장애 복구·재처리가 필요하면 Pub/Sub Snapshot과 Seek 기능으로 특정 시점의 미처리/과거 메시지를 되감아 재소비한다",
                    "best_for": "불량 메시지 1건 때문에 전체 구독 워커가 무한 재시도 루프에 빠지는 장애 차단 및 파이프라인 버그 수정 후 과거 7일치 재처리",
                    "constraint": "Dead-Letter Topic을 설정할 때는 Pub/Sub 서비스 계정에 해당 토픽 발행(Publisher) 및 원래 구독 확인(Subscriber) 권한을 부여해야 함",
                    "limit": "DLT 없이 무제한 재시도를 두면 Poison Pill이 메시지 보존 기간(최대 31일) 동안 계속 재전달되어 백로그와 비용이 폭증함",
                    "diff": "불량 메시지 격리(Dead-Letter Topic)와 시점 복구(Snapshot/Seek)의 운영 메커니즘을 확인합니다.",
                },
                {
                    "name": "Pub/Sub Lite vs Pub/Sub (및 BigQuery/GCS 직접 구독)",
                    "option": "글로벌 확장·완전 관리형 무운영이 필요하면 표준 Pub/Sub을 사용하고, 변환 로직 없이 Pub/Sub 메시지를 곧바로 적재할 때는 Dataflow 없이 BigQuery Subscription 또는 Cloud Storage Subscription을 연결해 비용과 지연을 대폭 절감한다",
                    "best_for": "원시 JSON/Avro/Protobuf 이벤트를 별도 가공 없이 BigQuery나 GCS에 바로 적재하는 초경량 수집 파이프라인",
                    "constraint": "BigQuery Subscription은 단순 스키마 매핑(또는 단일 JSON 컬럼)만 지원하므로 복잡한 조인·윈도우 집계·PII 마스킹이 필요하면 Dataflow를 거쳐야 함",
                    "limit": "단순 패스스루 적재만 필요한데 굳이 상시 Dataflow 스트리밍 워커를 띄우면 불필요한 컴퓨팅 비용이 24시간 발생함",
                    "diff": "BigQuery/GCS 직접 구독(No-Dataflow)과 Dataflow 기반 변환 파이프라인의 선택 기준을 판별합니다.",
                },
            ]),
            ("Dataflow & Apache Beam (Window · Watermark · Trigger · Late Data)", [
                {
                    "name": "Event Time vs Processing Time & Watermark 지연 데이터 처리",
                    "option": "네트워크 지연·모바일 오프라인 전송 등으로 뒤늦게 도착한 데이터는 서버 수신 시각(Processing Time)이 아니라 페이로드 내 발생 시각(Event Time) 기준으로 윈도우에 배정하며, Watermark가 윈도우 끝을 지난 뒤 도착한 데이터는 allowedLateness(허용 지연) 설정으로 복구·재계산한다",
                    "best_for": "모바일 앱·IoT 센서처럼 연결 끊김 후 수십 분 뒤에 업로드되는 이벤트의 정확한 시간대별 집계",
                    "constraint": "allowedLateness를 지나치게 길게 잡으면 윈도우 상태(State)를 메모리에 오래 유지해야 하므로 메모리 사용량과 비용이 증가하며, 초과 데이터는 Dropped(또는 Side Output) 처리됨",
                    "limit": "Processing Time 기준 윈도우만 사용하면 장애 복구 재처리 시 과거 수일치 데이터가 모두 '현재 시각' 1개 버킷에 몰려 통계가 왜곡됨",
                    "diff": "Event Time, Watermark, Allowed Lateness, Side Output으로 이어지는 Beam의 시간 모델 핵심을 구분합니다.",
                },
                {
                    "name": "Windowing 유형 (Fixed vs Sliding vs Session vs Global)",
                    "option": "매 5분 단위 겹치지 않는 집계에는 Fixed(고정) 윈도우, 최근 10분간 이동 평균처럼 1분마다 겹쳐 계산할 때는 Sliding(슬라이딩) 윈도우, 사용자별 비활동 간격(예: 30분 Gap)으로 묶을 때는 Session(세션) 윈도우를 적용한다",
                    "best_for": "시계열 대시보드(Fixed), 이상 탐지 이동 평균(Sliding), 웹/앱 사용자 여정 분석(Session)",
                    "constraint": "Sliding Window는 주기가 짧고 기간이 길수록(예: 1시간 창을 1초마다 슬라이드) 동일 데이터가 수천 개 윈도우에 복제되어 연산량이 폭증함",
                    "limit": "사용자별 동적 체류 시간을 계산해야 하는데 고정 10분 Fixed Window를 쓰면 한 세션이 경계에서 임의로 잘려나감",
                    "diff": "비즈니스 요구(고정 버킷·이동 평균·사용자 활동 세션)에 따른 Beam Window 유형 매칭을 확인합니다.",
                },
                {
                    "name": "Trigger & Accumulation Mode (Early/On-Time/Late 결과 방출)",
                    "option": "워터마크 도달 전이라도 대시보드에 중간 결과를 먼저 보여주려면 Early Firing 트리거(예: 1분마다 처리 시간 기준 방출)를 추가하고, 후속 늦은 데이터 도착 시 누적 합계를 다시 내보내려면 Accumulating 모드를, 증분만 내보내려면 Discarding 모드를 선택한다",
                    "best_for": "긴 윈도우(예: 1시간)가 닫히기 전에 1분 단위로 실시간 대시보드를 업데이트하면서 최종 정확도도 보장할 때",
                    "constraint": "Accumulating 모드로 방출한 결과를 BigQuery 등에 단순 INSERT하면 중복 집계가 되므로 MERGE/Upsert 또는 최신 스냅샷 뷰를 사용해야 함",
                    "limit": "기본 Watermark 트리거만 사용하면 1시간 윈도우 결과를 보기 위해 1시간 내내 대시보드가 비어 있는 문제가 발생함",
                    "diff": "Early/On-Time/Late Trigger와 Accumulating vs Discarding 모드의 차이를 판별합니다.",
                },
                {
                    "name": "Dataflow 성능 튜닝 (Streaming Engine · Shuffle · Hot Key · Side Input)",
                    "option": "배치 셔플 오프로드는 Dataflow Shuffle, 스트리밍 상태 오프로드는 Streaming Engine을 활성화해 워커 디스크/메모리 병목을 줄이고, 특정 키에 트래픽이 쏠리는 Hot Key 문제는 Combine.perKey().withHotKeyFanout()으로 중간 집계를 분산하며, 불량 레코드는 TupleTag Side Output으로 분기한다",
                    "best_for": "대규모 GroupByKey/Combine 시 데이터 스큐(Data Skew) 해소, 워커 OOM 방지 및 스트리밍 오토스케일링 속도 향상",
                    "constraint": "Side Input으로 전달하는 참조 테이블은 워커 메모리에 적재되므로 너무 크면(수 GB 이상) CoGroupByKey 또는 Bigtable 비동기 조회(DoFn 캐시)로 대체해야 함",
                    "limit": "단일 키에 수백만 건이 몰리는 조인/집계에서 기본 GroupByKey만 쓰면 1개 워커가 99% 지연을 유발하는 Straggler 현상이 나타남",
                    "diff": "Hot Key Fanout, Side Output(DLQ), Streaming Engine, FlexRS(배치 비용 절감) 등 Dataflow 튜닝 포인트를 확인합니다.",
                },
            ]),
            ("Dataproc · Spark · Data Fusion · Datastream CDC (ETL & CDC)", [
                {
                    "name": "Dataproc Ephemeral 클러스터 + GCS (HDFS 분리 아키텍처)",
                    "option": "Spark/Hadoop 잡은 데이터를 HDFS에 영구 저장하지 않고 Cloud Storage(gs:// 커넥터)에 보관한 뒤, Cloud Composer(Airflow)가 작업 시작 시 Dataproc Ephemeral 클러스터를 생성하고 완료 즉시 삭제(또는 Dataproc Serverless 실행)해 비용을 극대화 절감한다",
                    "best_for": "기존 온프렘 Hadoop/Spark 코드의 최소 수정 리프트 앤 시프트 및 배치 작업 외 시간의 클러스터 비용 0원화",
                    "constraint": "임시 셔플 디스크가 필요한 작업에서 보조 워커(Secondary/Spot Worker)를 과도하게 늘리면 선점 회수 시 재연산이 발생하므로 적절한 비율을 유지해야 함",
                    "limit": "HDFS에 데이터를 저장한 채 클러스터를 삭제하면 데이터가 영구 소실되며, 상시 클러스터를 유지하면 유휴 비용이 누적됨",
                    "diff": "Dataproc의 핵심 모범 사례인 'Compute-Storage 분리(GCS 사용) + Ephemeral/Serverless' 패턴을 구분합니다.",
                },
                {
                    "name": "Dataproc Serverless vs GCE 기반 Dataproc (Autoscale & Spot VM)",
                    "option": "인프라·클러스터 사이즈 고민 없이 PySpark 배치·대화형 세션을 바로 실행하려면 Dataproc Serverless를 사용하고, 커스텀 YARN 설정·GPU/특정 초기화 액션·세밀한 Spot/Preemptible 워커 제어가 필요할 때는 GCE 기반 Dataproc + Autoscaling Policy를 사용한다",
                    "best_for": "Spark 개발자가 클러스터 프로비저닝 대기 없이 즉시 잡을 제출하거나, 대규모 고정 주기 배치 비용을 Spot 워커로 절감할 때",
                    "constraint": "GCE Dataproc에서 HDFS 데이터를 쓰면 Secondary Preemptible Worker는 컴퓨팅 전용(데이터 노드 미포함)으로만 확장되므로 오토스케일링 시 주 워커 축소에 주의해야 함",
                    "limit": "단순 PySpark 변환을 위해 복잡한 클러스터 관리 스크립트를 직접 유지보수하면 운영 부하가 커짐",
                    "diff": "Dataproc Serverless의 무관리 장점과 GCE Dataproc의 커스터마이징/Spot 제어 영역을 비교합니다.",
                },
                {
                    "name": "Cloud Data Fusion (시각적 ETL) vs Dataform (SQL ELT)",
                    "option": "비개발자·현업 분석가가 코딩 없이 드래그 앤 드롭(CDAP 기반)으로 다중 소스 파이프라인과 데이터 랭글링(Wrangler)을 구축할 때는 Cloud Data Fusion을 사용하고, 이미 BigQuery로 적재된 데이터를 버전 관리(Git)·단위 테스트·의존성 DAG 기반 SQL로 변환(ELT)할 때는 Dataform을 사용한다",
                    "best_for": "코드리스 시각적 파이프라인(Data Fusion)과 애널리틱스 엔지니어링 SQL 변환/CI·CD(Dataform)의 명확한 역할 분리",
                    "constraint": "Data Fusion은 실행 시 내부적으로 Dataproc 클러스터를 기동하므로 최소 인스턴스/클러스터 비용과 기동 시간을 고려해야 함",
                    "limit": "BigQuery 내부 테이블 간 SQL 변환만 필요한데 무거운 Data Fusion + Dataproc 파이프라인을 띄우면 비용과 지연이 불필요하게 커짐",
                    "diff": "No-code ETL(Data Fusion), Code-first 통합 스트림/배치(Dataflow), BigQuery 내 SQL ELT(Dataform) 3자 비교를 확인합니다.",
                },
                {
                    "name": "Datastream 서버리스 CDC (Change Data Capture) 파이프라인",
                    "option": "Oracle·MySQL·PostgreSQL·SQL Server 운영 DB의 로그(Redo/Binlog/WAL)에서 INSERT·UPDATE·DELETE 변경 이벤트를 저부하로 캡처해 BigQuery로 직접(또는 GCS + Dataflow CDC 템플릿 경유) 실시간 복제하려면 Datastream을 사용한다",
                    "best_for": "운영 DB에 무거운 배치 SELECT 부하를 주지 않고 실시간에 가까운 분석용 DW 동기화(수 초~수 분 지연) 구현",
                    "constraint": "운영 DB에서 로그 기반 CDC(Binlog row format, PostgreSQL logical replication publication/slot)가 사전 활성화되어야 하며, BigQuery 직접 복제 시 Primary Key 기반 MERGE가 지원됨",
                    "limit": "운영 DB에 매시간 `SELECT * FROM orders` 풀 스캔 배치를 돌리면 서비스 트랜잭션 성능 저하와 삭제(DELETE) 레코드 누락이 발생함",
                    "diff": "풀 스캔 배치 복제 대비 로그 기반 CDC(Datastream)의 이점과 BigQuery 직접 통합 구조를 판별합니다.",
                },
            ]),
            ("배치 오케스트레이션 · BigQuery 적재 패턴 (Ingestion & ELT Patterns)", [
                {
                    "name": "BigQuery Load Jobs (무료 배치 적재) vs Storage Write API (스트리밍)",
                    "option": "Cloud Storage의 Avro/Parquet/ORC/JSON/CSV 파일을 일정 주기로 적재할 때는 무료(공유 슬롯)인 BigQuery Load Job을 우선 사용하고, 초저지연(수 초 내 가시화) 및 Exactly-Once 스트리밍 적재가 필요할 때는 고성능 gRPC 기반 Storage Write API를 사용한다",
                    "best_for": "실시간성이 15분~1시간 배치로 충분할 때 수집 비용을 0원으로 낮추거나(Load Job), 초당 수백만 건 스트리밍의 정확성을 보장(Storage Write API)할 때",
                    "constraint": "레거시 `tabledata.insertAll` 스트리밍 API는 삽입 바이트당 비용과 최선형(Best-effort) 중복 제거 제한(1분)이 있으므로 신규 설계에서는 Storage Write API(Committed/Pending 스트림)를 권장함",
                    "limit": "5분마다 1번 적재해도 되는 배치 파일에 비싼 스트리밍 API를 써서 불필요한 인입 과금을 내거나, 반대로 밀리초 단위 실시간 적재에 Load Job 할당량(테이블당 일일 적재 횟수 제한)을 초과해 실패하면 안 됨",
                    "diff": "BigQuery 3대 적재 경로(무료 Batch Load Job, Storage Write API, 레거시 Streaming Insert)의 비용과 한도를 구분합니다.",
                },
                {
                    "name": "BigQuery MERGE (Upsert) & SCD Type 2 이력 관리",
                    "option": "운영 DB 변경분이나 중복 가능 데이터를 목표 테이블에 반영할 때는 `MERGE INTO ... WHEN MATCHED THEN UPDATE ... WHEN NOT MATCHED THEN INSERT` 구문을 사용하고, 시간 경과에 따른 속성 변경 이력(예: 고객 등급 변경)을 추적하려면 유효 시작/종료일(`valid_from`, `valid_to`, `is_current`)을 두는 SCD Type 2 패턴을 적용한다",
                    "best_for": "멱등한 배치/CDC 반영 및 과거 특정 시점 기준(Point-in-Time)의 정확한 비즈니스 리포팅",
                    "constraint": "매 건마다 단건 `MERGE`를 실행하면 전체 파티션 재기록 비용이 발생하므로 스테이징 테이블에 모은 뒤 주기적 배치로 파티션 프루닝 조건(`ON target.partition_date = ...`)을 걸어 병합해야 함",
                    "limit": "파티션 조건 없는 거대 테이블에 빈번한 `UPDATE`/`MERGE`를 날리면 매번 수 TB 풀 스캔 과금과 동시성 DML 충돌이 발생함",
                    "diff": "BigQuery에서 안전한 Upsert/MERGE 최적화(스테이징+파티션 프루닝)와 SCD Type 2 패턴을 확인합니다.",
                },
                {
                    "name": "Pub/Sub + Cloud Run / Eventarc 경량 이벤트 드리븐 수집",
                    "option": "Cloud Storage에 파일이 도착(`OBJECT_FINALIZE`)할 때 Eventarc/Pub/Sub 알림을 트리거해 Cloud Run 또는 Cloud Functions로 경량 메타데이터 검증·변환 후 BigQuery Load Job을 호출하는 서버리스 이벤트 기반 아키텍처를 구성한다",
                    "best_for": "가끔 도착하는 수백 MB 단위 파일 처리, API 웹훅 수집, 상시 스트리밍 클러스터가 과도한 경량 파이프라인",
                    "constraint": "Cloud Run/Functions는 요청 타임아웃(최대 60분/9분)과 메모리 한계가 있으므로 기가바이트 이상 대용량 레코드 변환은 Dataflow나 BigQuery Load+SQL로 넘겨야 함",
                    "limit": "시간당 2~3개 파일이 도착하는 워크로드에 Dataflow 스트리밍 워커를 24시간 상시 띄우면 과도한 비용이 발생함",
                    "diff": "경량 이벤트 처리(Eventarc+Cloud Run)와 대용량 분산 스트림 처리(Dataflow)의 스케일 경계를 판별합니다.",
                },
                {
                    "name": "BigQuery Continuous Queries (연속 SQL 스트리밍 처리)",
                    "option": "복잡한 Java/Python Apache Beam 코드를 작성하지 않고 표준 BigQuery SQL(`EXPORT DATA` 또는 `APPENDS` 기반 연속 쿼리)만으로 실시간 유입 데이터를 필터링·AI 추론(Vertex AI 연동)·Pub/Sub 재발행하거나 다른 테이블에 지속적으로 적재한다",
                    "best_for": "SQL 숙련도가 높은 팀이 BigQuery로 유입되는 스트리밍 이벤트를 실시간으로 이상 탐지·변환·경보 발송할 때",
                    "constraint": "연속 쿼리는 전용 BigQuery Reservations(Enterprise/Enterprise Plus 등) 슬롯 할당이 필요하며, 복잡한 세션 윈도우·외부 다중 상태 머신 로직은 여전히 Dataflow(Beam)가 적합함",
                    "limit": "단순 실시간 SQL 라우팅/보강에 거대한 Beam 코드베이스를 유지하거나, 반대로 상태 저장 세션 집계를 연속 쿼리만으로 무리하게 구현하면 안 됨",
                    "diff": "Dataflow(Beam) 대비 BigQuery Continuous Queries의 적용 영역과 제약 조건을 확인합니다.",
                },
            ]),
        ]),
        ("domain3", "🗄️", "D3: 데이터 저장 · 최적화", 20, 400, "Domain 3: Storing the Data (20%)", [
            ("BigQuery 파티셔닝 · 클러스터링 · 스토리지 모델 (BigQuery Storage & Pruning)", [
                {
                    "name": "BigQuery Partitioning (Time-Unit · Ingestion-Time · Integer Range)",
                    "option": "대용량 테이블을 날짜/시간 컬럼(`DATE`/`TIMESTAMP`/`DATETIME`), 수집 시간(`_PARTITIONTIME`), 또는 정수 범위(`RANGE_BUCKET`) 기준으로 물리적 분할하고, `require_partition_filter = true`를 설정해 WHERE 절 없는 전체 테이블 스캔 사고를 원천 차단한다",
                    "best_for": "시간 범위 조회가 대부분인 로그·트랜잭션 테이블의 스캔 비용 절감 및 만료(`partition_expiration_days`) 자동 삭제",
                    "constraint": "테이블당 파티션 수는 최대 10,000개(구 4,000개에서 상향, 1일/시간/월/년 단위 선택) 제한이 있으므로 고유 ID 등 카디널리티가 높은 컬럼으로 파티셔닝하면 안 됨",
                    "limit": "파티션 컬럼을 `FORMAT_DATE(...)`나 함수로 감싸서 WHERE 조건에 넣으면 파티션 프루닝(Pruning)이 깨져 풀 스캔이 발생함",
                    "diff": "BigQuery 파티셔닝 3대 유형과 파티션 프루닝 무력화 안티패턴(함수 래핑, 파티션 수 초과)을 판별합니다.",
                },
                {
                    "name": "BigQuery Clustering (최대 4개 컬럼 자동 정렬 및 블록 프루닝)",
                    "option": "`CLUSTER BY` 절에 필터(`WHERE`)·집계(`GROUP BY`)·조인에 자주 쓰이는 고카디널리티 컬럼(예: `customer_id`, `country`, `event_type`)을 최대 4개까지 순서대로 지정해 스토리지 블록을 정렬·공동 배치하고 주기적 자동 재클러스터링(무료 백그라운드)을 활용한다",
                    "best_for": "고유 ID 단건/범위 조회, 파티션 내 세부 필터링, 파티션 10,000개 한도를 넘는 세분화 최적화",
                    "constraint": "선행 클러스터링 컬럼 순서가 중요하며(`(A, B)`일 때 `B`만 필터링하면 프루닝 효과 감소), On-Demand에서는 쿼리 실행 전 정확한 바이트 추정치에 반영되지 않으나 실제 청구 바이트는 감소함",
                    "limit": "고유 고객 수만 개에 대해 고객 ID로 파티셔닝하려 하면 파티션 한도 초과로 실패하므로, 날짜로 파티셔닝하고 고객 ID로 클러스터링해야 함",
                    "diff": "Partitioning(고정 경계 분할·사전 비용 예측·만료 정책)과 Clustering(4개 컬럼 정렬·고카디널리티·자동 병합)의 조합 전략을 확인합니다.",
                },
                {
                    "name": "BigQuery Physical Storage Billing (압축률 기반) vs Logical Storage Billing",
                    "option": "중복 문자열·타임스탬프가 많아 압축률이 높은 테이블이나 타임 트래블/페일세이프 오버헤드가 적은 워크로드는 압축 후 물리 바이트(Physical Bytes) 과금 모델로 전환해 스토리지 비용을 크게 낮추고, 비압축성이거나 Time Travel 변경분이 폭증하는 테이블은 논리 바이트(Logical Bytes) 과금을 유지한다",
                    "best_for": "로그·시계열·IoT 등 고압축(5:1~10:1) 데이터셋의 스토리지 비용 50~80% 절감 및 90일 미수정 파티션 Long-Term Storage 50% 자동 할인 활용",
                    "constraint": "Physical 과금은 Time Travel(기본 7일)과 Fail-safe(7일)에 저장된 실제 물리 바이트까지 모두 과금하므로 빈번한 `UPDATE`/`DELETE` DML 테이블은 오히려 요금이 늘 수 있음",
                    "limit": "매시간 전체 행을 덮어쓰는 DML 테이블에 Physical 과금을 적용하면 Time Travel/Fail-safe 물리 스냅샷 누적 비용이 급증함",
                    "diff": "BigQuery Logical vs Physical 스토리지 과금 모델과 Active vs Long-Term(90일) 자동 할인 조건을 구분합니다.",
                },
                {
                    "name": "BigLake · External Tables · Materialized Views & BI Engine",
                    "option": "GCS·S3·Azure에 Parquet/Iceberg로 둔 데이터를 이동 없이 쿼리하면서 행/열 단위 세밀한 보안을 적용하려면 BigLake 테이블을 사용하고, 반복되는 무거운 집계 쿼리 가속에는 자동 새로고침되는 Materialized View(구체화된 뷰)를, 대시보드 서브초 응답에는 인메모리 BI Engine 예약을 결합한다",
                    "best_for": "데이터 복제 없는 레이크하우스 통합 거버넌스(BigLake) + 반복 대시보드 응답 시간 1초 미만 단축(MV + BI Engine)",
                    "constraint": "일반 External Table(비-BigLake)은 메타데이터 캐싱과 행/열 보안을 지원하지 않아 성능과 보안이 제한되며, Materialized View는 지원되는 SQL 집계 구문에 제약이 있음",
                    "limit": "매일 수백 명의 대시보드 사용자가 동일 10TB 팩트 테이블을 풀 스캔하게 두면 막대한 슬롯·바이트 비용과 지연이 발생함",
                    "diff": "External Table, BigLake Table, Materialized View, BI Engine 각각의 성능·보안·캐싱 역할을 정확히 구분합니다.",
                },
            ]),
            ("BigQuery 쿼리 최적화 & 슬롯 튜닝 (BigQuery Query Optimization)", [
                {
                    "name": "불필요한 스캔 방지 (`SELECT *` 금지 · `LIMIT` 함정 · Preview 활용)",
                    "option": "열기반(Columnar) 스토리지인 BigQuery에서는 필요한 컬럼만 명시해 스캔 바이트를 줄이고, 데이터 확인 시에는 `SELECT * ... LIMIT 10` 대신 테이블 Preview(무료)를 사용하며, 중첩·반복 조회 비용을 낮추기 위해 `WITH`(CTE) 재사용이 아닌 임시 테이블 또는 `QUALIFY`·윈도우 함수 1회 패스를 활용한다",
                    "best_for": "On-Demand 과금 환경의 쿼리 비용 즉각 절감 및 불필요한 I/O 대역폭 낭비 방지",
                    "constraint": "CTE(`WITH`)는 가독성은 높여주지만 BigQuery 옵티마이저가 매 참조마다 재실행할 수 있으므로 여러 번 참조되는 무거운 중간 결과는 임시/영구 테이블로 실체화(Materialize)해야 함",
                    "limit": "`SELECT * FROM large_table LIMIT 10`을 실행하면 10줄만 출력되어도 전체 컬럼을 모두 스캔해 전체 요금이 그대로 부과됨",
                    "diff": "BigQuery `LIMIT`의 과금 함정, `SELECT *` 비용 구조, CTE 재평가 특성을 판별합니다.",
                },
                {
                    "name": "JOIN 순서 최적화 · Skew 완화 · Approximate 집계 함수",
                    "option": "BigQuery 조인 시에는 가장 큰 테이블을 왼쪽(`FROM`)에 두고 작은 테이블을 오른쪽(`JOIN`)에 배치해 브로드캐스트 조인을 유도하며, 조인 키 편중(Data Skew)이나 `COUNT(DISTINCT)` 메모리 초과 시 `APPROX_COUNT_DISTINCT()`·`HLL_COUNT` 근사 집계와 `WHERE` 사전 필터링을 적용한다",
                    "best_for": "대용량 테이블 조인 시 'Resources exceeded during query execution' 오류 해결 및 셔플(Shuffle) 단계 병목 제거",
                    "constraint": "`APPROX_COUNT_DISTINCT`는 약 1% 내외의 오차를 허용하는 HyperLogLog++ 알고리즘이므로 회계·정산처럼 100% 정확한 고유 카운트가 필요한 곳에는 부적합함",
                    "limit": "`ORDER BY`를 서브쿼리 중간에 습관적으로 넣거나 카디널리티가 극도로 높은 두 거대 테이블을 필터 없이 CROSS/비효율 조인하면 셔플 슬롯이 고갈됨",
                    "diff": "BigQuery 실행 계획(Execution Details)의 셔플·스큐 진단과 근사 집계(`APPROX_*`) 활용법을 확인합니다.",
                },
                {
                    "name": "Search Index · Vector Index & Partitioned Time Travel 복구",
                    "option": "비정형 로그·JSON 내 특정 토큰/서브스트링 빠른 검색에는 BigQuery Search Index(`CREATE SEARCH INDEX`)를, 임베딩 유사도 검색에는 Vector Index(`CREATE VECTOR INDEX`)를 구축하고, 실수로 테이블을 삭제/덮어쓰기 했을 때는 Time Travel(`FOR SYSTEM_TIME AS OF`)로 최근 7일(설정 시 2~7일) 이내 시점을 즉시 복원한다",
                    "best_for": "수십 TB 로그에서 특정 트랜잭션 ID·에러 문자열을 풀 스캔 없이 밀리초~초 단위로 찾아내거나 실수 DML/DROP을 즉시 복구할 때",
                    "constraint": "Search Index는 테이블 크기가 일정 기준(예: 10GB 이상)일 때 인덱싱 효과를 발휘하며 인덱스 저장·유지 슬롯 비용이 발생함",
                    "limit": "Time Travel 기본 보관 기간(7일, 최소 2일 설정 가능) 및 Fail-safe(추가 7일, Google 지원팀 복구 전용)가 모두 지난 삭제 데이터는 셀프 복구가 불가능함",
                    "diff": "Search/Vector Index 가속과 Time Travel vs Fail-safe 복구 한계를 구분합니다.",
                },
                {
                    "name": "INFORMATION_SCHEMA & Execution Plan 기반 워크로드 진단",
                    "option": "`INFORMATION_SCHEMA.JOBS_BY_PROJECT`, `TABLES`, `RESERVATIONS` 뷰를 쿼리해 비용 상위 쿼리, 슬롯 경합(Slot Contention), 셔플 스필(Spill to Disk), 파티션 미사용 테이블을 정량적으로 감사하고 최적화 우선순위를 도출한다",
                    "best_for": "조직 전체 BigQuery 비용 급증 원인 추적, 슬롯 대기 시간(Wait ms) 분석 및 유휴 테이블 정리",
                    "constraint": "`INFORMATION_SCHEMA.JOBS` 조회는 리전(Region) 단위로 스코프가 지정되므로(`region-us.INFORMATION_SCHEMA...`) 멀티리전/단일 리전 엔드포인트를 정확히 맞춰야 함",
                    "limit": "실행 계획(Slot time vs Elapsed time, Shuffle bytes, Spill bytes)을 보지 않고 감으로 SQL을 튜닝하면 병목 단계(Wait/Compute/Shuffle)를 놓치게 됨",
                    "diff": "BigQuery `INFORMATION_SCHEMA` 감사 테이블과 쿼리 실행 단계 진단 지표를 확인합니다.",
                },
            ]),
            ("Cloud Bigtable Row-Key 설계 & Hotspotting 방지 (Bigtable Optimization)", [
                {
                    "name": "Bigtable Row Key 설계 원칙 (Reverse Domain · Reverse Timestamp · Salting)",
                    "option": "Cloud Bigtable은 Row Key 사전순(Lexicographical)으로 태블릿에 연속 저장하므로, 단조 증가하는 타임스탬프나 순차 ID를 키 선두에 두지 말고 `device_type#device_id#reverse_timestamp` 또는 도메인 역순(`com.example#...`)·해시 접두사(Salting)를 사용해 모든 노드에 쓰기 부하를 균등 분산시킨다",
                    "best_for": "초당 수십만 건의 시계열·IoT·금융 틱 데이터를 Hotspotting 없이 수평 확장하며 최신 데이터만 빠르게 범위 스캔할 때",
                    "constraint": "해시 프리픽스(Salting)를 쓰면 쓰기 분산은 완벽해지나, 특정 기간의 전체 기기 범위 스캔 시 모든 솔트 버킷을 병렬 조회(Scatter-Gather)해야 함",
                    "limit": "타임스탬프(`20261222...`)를 Row Key 맨 앞에 두면 모든 실시간 쓰기가 맨 마지막 단일 노드(태블릿)에만 집중되어 클러스터 노드를 늘려도 지연이 폭발함",
                    "diff": "Bigtable 시험 최빈출 주제인 Hotspotting 유발 안티패턴(순차 ID/TS 선두)과 해결책(Reverse TS, Hash Prefix, 복합 키)을 판별합니다.",
                },
                {
                    "name": "Key Visualizer 진단 (Diagonal Line vs Bright Horizontal Band)",
                    "option": "Bigtable 성능 저하 시 Key Visualizer 히트맵을 점검하여 대각선(순차 스캔·정상 증분)이 아닌 특정 키 범위의 밝은 수평 밴드(Hotspot)나 대량 삭제에 따른 빈 공간 스캔(Tombstone)을 식별하고 Row Key 또는 읽기 패턴을 교정한다",
                    "best_for": "특정 노드 CPU 90%+ 포화 원인 규명 및 대규모 범위 스캔으로 인한 레이턴시 급증 진단",
                    "constraint": "Key Visualizer는 클러스터 테이블 크기 또는 QPS가 최소 임계치 이상일 때 자동 활성화되며 최근 14일 지표를 보존함",
                    "limit": "Hotspot 원인을 파악하지 않고 무조건 노드만 증설하면, 핫 키가 포함된 단일 태블릿이 분할 불가능한 경우 성능이 전혀 개선되지 않음",
                    "diff": "Bigtable Key Visualizer 패턴(수평 밝은 선=Hotspot, 대각선=순차 접근) 해석법을 확인합니다.",
                },
                {
                    "name": "Bigtable Column Family · Garbage Collection(GC) & HDD vs SSD 선택",
                    "option": "함께 조회되는 컬럼들을 소수의 Column Family(테이블당 100개 미만 권장)로 묶고, 셀 버전 수(`max_versions`) 또는 보존 기간(`max_age`) GC 정책으로 오래된 데이터를 자동 제거하며, 랜덤 읽기·저지연(ms) 워크로드는 SSD를, 대용량 순차 배치 스캔·콜드 시계열 아카이브는 비용 효율적인 HDD(또는 Tiered Storage)를 선택한다",
                    "best_for": "스토리지 비용 최적화와 P99 읽기 응답 속도 SLA(<10ms) 동시 달성",
                    "constraint": "HDD 노드는 랜덤 단일 키 읽기(Point Lookup) 성능이 SSD 대비 수십 배 느리므로 실시간 API 서빙용 클러스터에 사용하면 안 됨",
                    "limit": "셀마다 무제한 버전을 쌓아두고 GC 정책을 설정하지 않으면 스토리지가 무한정 비대해지고 Compaction 부하로 읽기 속도가 저하됨",
                    "diff": "Bigtable SSD vs HDD 선택 기준과 Column Family·GC 정책의 성능 영향을 구분합니다.",
                },
                {
                    "name": "Bigtable Replication (App Profile · 단일 vs 다중 클러스터 라우팅)",
                    "option": "고아용성과 읽기 격리(실시간 서빙 클러스터 + 배치 분석/Dataflow 스캔 클러스터 분리)를 위해 Bigtable 인스턴스 내 다중 클러스터 복제를 구성하고, App Profile의 Single-Cluster Routing(강한/일관된 읽기)과 Multi-Cluster Routing(최저 지연·자동 페일오버, Eventual Consistency)을 용도별로 할당한다",
                    "best_for": "실시간 서비스 응답 지연을 해치지 않으면서 동일 Bigtable 데이터를 Spark/Dataflow로 대규모 배치 스캔할 때",
                    "constraint": "다중 클러스터 복제는 비동기(Eventual Consistency)이므로 Read-Your-Own-Writes 일관성이 필수인 트랜잭션 경로에는 Single-Cluster Routing을 지정해야 함",
                    "limit": "서빙용 단일 클러스터에 Dataflow 전수 스캔 배치를 동시에 돌리면 CPU 포화로 사용자 API 타임아웃이 발생함",
                    "diff": "Bigtable App Profile(Single vs Multi-Cluster Routing)을 활용한 워크로드 격리 패턴을 판별합니다.",
                },
            ]),
            ("Cloud Storage 클래스 · 수명주기 · Cloud Spanner 튜닝 (GCS & Spanner Tuning)", [
                {
                    "name": "Cloud Storage 스토리지 클래스 · Autoclass · Lifecycle Management",
                    "option": "접근 빈도가 명확한 데이터는 Standard(빈번), Nearline(월 1회 이하·30일 최소 보관), Coldline(분기 1회 이하·90일), Archive(연 1회 이하·365일) 및 Object Lifecycle 규칙으로 자동 전환하고, 접근 패턴을 예측하기 어렵다면 Autoclass를 켜서 액세스 빈도에 따라 자동 계층화한다",
                    "best_for": "페타바이트급 백업·규제 아카이브·원시 데이터 레이크의 스토리지 비용 70~90% 절감",
                    "constraint": "Nearline/Coldline/Archive는 최소 보관 기간(30/90/365일) 이전에 삭제·덮어쓰기하면 조기 삭제 수수료(Early Deletion Fee)가 부과되며 데이터 검색(Retrieval) 비용도 존재함",
                    "limit": "매일 반복 분석하는 데이터 레이크 버킷을 저장 단가가 싸다는 이유로 Archive 클래스에 넣으면 검색/API 비용이 저장 절감분을 압도함",
                    "diff": "GCS 4대 스토리지 클래스의 최소 보관 기간·검색 비용과 Autoclass의 조기 삭제 면제 특성을 구분합니다.",
                },
                {
                    "name": "GCS 파일 크기 & 파티션 레이아웃 최적화 (Small Files Problem 해결)",
                    "option": "Dataflow·Spark·BigQuery External/BigLake 쿼리 성능이 저하되는 수백만 개의 작은 파일(KB 단위) 문제는 주기적 컴팩션(Compaction) 잡으로 100MB~1GB 단위의 Apache Parquet/ORC 파일로 병합하고, 하이브 스타일 파티셔닝(`/year=2026/month=12/`)을 적용한다",
                    "best_for": "객체 목록 조회(List API)·파일 오픈 오버헤드 제거 및 BigLake/Spark 읽기 처리량 수십 배 향상",
                    "constraint": "반대로 단일 파일이 수십 GB를 넘고 분할 불가능한 압축(예: GZIP)이면 병렬 워커 분산이 막히므로 Parquet/Avro 또는 분할 가능한 블록 크기를 유지해야 함",
                    "limit": "스트리밍으로 1분마다 10KB짜리 JSON 파일을 수만 개씩 GCS에 쌓아두고 그대로 BigQuery/Spark로 읽으면 메타데이터 I/O 병목으로 타임아웃이 남",
                    "diff": "레이크하우스 'Small Files Problem'과 비분할(Non-splittable) GZIP 압축 함정을 판별합니다.",
                },
                {
                    "name": "Cloud Spanner 핫스팟 방지 (UUIDv4 · Bit-Reversed Sequence · Stale Reads)",
                    "option": "Cloud Spanner에서도 순차 증가 정수(`AUTO_INCREMENT`)를 기본 키로 사용하면 마지막 Split에 쓰기 핫스팟이 생기므로 UUIDv4, Bit-Reversed Positive Sequence, 또는 복합 키 해싱을 적용하며, 최신성이 수 초 늦어도 되는 읽기 조회에는 Strong Read 대신 Exact/Bounded Stale Read를 사용해 락 경합과 크로스 리전 지연을 줄인다",
                    "best_for": "글로벌 수평 확장 쓰기 성능 유지 및 Read-Only 분석/대시보드 쿼리의 읽기 지연 최소화",
                    "constraint": "Stale Read(`READ_ONLY_STALENESS`)는 `15초` 등 지정된 타임스탬프 과거 시점을 읽으므로 결제 잔액 확인 같은 최신 일관성이 필수인 경로에는 Strong Read를 유지해야 함",
                    "limit": "MySQL 습관대로 `INT64` 단조 증가 PK를 Spanner에 그대로 이식하면 노드를 100대로 늘려도 초당 쓰기 처리량이 1개 Split 한계에 갇힘",
                    "diff": "Spanner 기본 키 안티패턴(단조 증가 ID)과 Stale Read(Bounded vs Exact) 최적화 기법을 확인합니다.",
                },
                {
                    "name": "Cloud Spanner Change Streams & TTL (Row Deletion Policy)",
                    "option": "Cloud Spanner 테이블의 실시간 INSERT/UPDATE/DELETE 변경분을 추적해 Dataflow를 통해 BigQuery나 Pub/Sub으로 전송하려면 Spanner Change Streams를 사용하고, 오래된 임시/로그 행의 자동 만료에는 Spanner Row Deletion Policy(`ROW DELETION POLICY (OLDER_THAN(...))`)를 설정한다",
                    "best_for": "글로벌 OLTP 원장 변경분의 실시간 분석 파이프라인 연계 및 수동 배치 DELETE 없는 저장 용량 자동 정리",
                    "constraint": "Change Streams는 자체 보관 기간(Retention Period, 기본 1일~최대 7일) 내에 Dataflow 커넥터가 소비해야 데이터 유실이 없음",
                    "limit": "대규모 Spanner 테이블에서 수억 건을 `DELETE FROM` 단일 트랜잭션으로 지우려 하면 트랜잭션 크기/락 한도를 초과하므로 Partitioned DML 또는 Row Deletion Policy를 써야 함",
                    "diff": "Spanner Change Streams(vs 타 DB용 Datastream)와 Row Deletion Policy·Partitioned DML을 구분합니다.",
                },
            ]),
        ]),
        ("domain4", "🔐", "D4: 거버넌스 · 보안 · 분석/ML", 33, 660, "Domain 4: Preparing, Maintaining, and Governing Data (33%)", [
            ("Dataplex 거버넌스 · 데이터 품질 · 계보 (Dataplex & Data Catalog)", [
                {
                    "name": "Dataplex Universal Catalog (Lake · Zone · Asset & 데이터 메시 거버넌스)",
                    "option": "Cloud Storage와 BigQuery에 흩어진 데이터를 물리적으로 이동하지 않고 논리적 Lake → Zone(Raw Zone / Curated Zone) → Asset 계층으로 묶어 통합 메타데이터 검색, 권한 일괄 상속, 데이터 품질 및 계보(Data Lineage)를 중앙 관리한다",
                    "best_for": "분산된 도메인 팀들이 자체 데이터를 소유하면서도 전사 일관된 보안·검색·거버넌스를 적용하는 데이터 메시(Data Mesh) 구현",
                    "constraint": "Raw Zone은 원시 데이터·유연한 스키마 탐색용이고, Curated Zone은 정제·검증 완료된 BigQuery/Parquet 자산용으로 구분해 접근 권한을 차등화해야 함",
                    "limit": "모든 부서의 데이터를 단일 중앙 프로젝트 버킷으로 물리 복사해 모으려 하면 도메인 민첩성이 떨어지고 중복 저장 비용이 발생함",
                    "diff": "데이터를 물리 이동 없이 논리적으로 거버넌스하는 Dataplex Lake/Zone/Asset 구조를 확인합니다.",
                },
                {
                    "name": "Dataplex Auto Data Quality (자동 데이터 품질 규칙 & 스캔)",
                    "option": "BigQuery 및 Cloud Storage 테이블에 대해 NULL 비율, 유일성(Uniqueness), 범위 검증, SQL Assertion 등 선언적 YAML/UI 규칙 기반 Auto Data Quality 스캔을 예약 또는 파이프라인 단계로 실행하고, 실패 시 Cloud Monitoring 경보나 파이프라인 게이트를 트리거한다",
                    "best_for": "신뢰할 수 없는 불량 데이터가 대시보드나 ML 학습 파이프라인으로 전파되기 전에 자동 차단·감시",
                    "constraint": "단순 스캔 실패 알림만 두지 않고 Cloud Composer나 Dataflow 게이트와 연동해 Curated 영역 승격을 막아야 실질적 보호가 됨",
                    "limit": "정기적인 데이터 품질(완전성·유효성·적시성) 검증 없이 다운스트림 ML 모델을 재학습하면 'Garbage In, Garbage Out' 드리프트가 발생함",
                    "diff": "Dataplex Auto Data Quality와 Data Profiling의 역할 및 파이프라인 품질 게이트 연동을 판별합니다.",
                },
                {
                    "name": "Data Lineage (데이터 계보 추적) & Business Glossary",
                    "option": "BigQuery(DDL/DML/Copy), Cloud Data Fusion, Dataproc(Spark OpenLineage), Cloud Composer를 거치는 데이터의 생성·변환·소비 흐름을 Dataplex Data Lineage API로 자동 시각화하여 영향도 분석과 규제 감사 증적을 확보한다",
                    "best_for": "원천 컬럼 스키마 변경 전 다운스트림 영향 리포트 파악 및 규제 감사 시 특정 지표의 출처·변환 경로 증명",
                    "constraint": "커스텀 외부 ETL이나 비지원 스크립트 변환은 Data Lineage API를 명시적으로 호출(OpenLineage 이벤트 발행)해야 전체 계보가 끊기지 않음",
                    "limit": "수작업 엑셀 문서로 테이블 간 의존성을 관리하면 파이프라인 변경 즉시 문서가 낡아 장애 영향도 파악이 불가능해짐",
                    "diff": "Dataplex Data Lineage의 자동 수집 범위(BigQuery/Composer/DataFusion/Dataproc)와 영향도 분석 활용을 확인합니다.",
                },
                {
                    "name": "BigQuery Analytics Hub & Cloud Asset Inventory",
                    "option": "부서 간 또는 외부 고객에게 BigQuery 데이터셋과 ML 모델을 복제(Copy)나 Egress 없이 구독형 Exchange(Listing)로 안전하게 배포할 때는 Analytics Hub를 사용하고, 조직 전체의 모든 GCP 리소스·IAM 정책 변경 이력을 통합 조회할 때는 Cloud Asset Inventory를 활용한다",
                    "best_for": "Data Clean Room(데이터 클린룸) 및 엔터프라이즈 사내 데이터 마켓플레이스 구축",
                    "constraint": "Analytics Hub 구독자(Subscriber)는 자신의 프로젝트에서 쿼리 컴퓨팅(슬롯/On-Demand) 비용을 부담하며, 게시자(Publisher)가 읽기 전용 접근을 통제함",
                    "limit": "파트너사마다 테이블을 사본 복제(Copy)해 주면 동기화 지연, 스토리지 이중 과금, 권한 회수 누락 문제가 발생함",
                    "diff": "Zero-Copy 공유 마켓(Analytics Hub)과 전사 메타데이터 검색(Dataplex Catalog)의 차이를 구분합니다.",
                },
            ]),
            ("데이터 보안 · Cloud DLP(SDP) · 세밀한 접근 제어 (Security, Privacy & DLP)", [
                {
                    "name": "Cloud DLP (Sensitive Data Protection) 탐지 & 비식별화(Masking/Tokenization)",
                    "option": "이름·주민번호·신용카드·이메일 등 PII(개인식별정보)를 자동 프로파일링·탐지(InfoTypes)하고, 분석 후 복원이 불필요하면 마스킹(`***`)·해시(SHA-256)·K-익명성 일반화를 적용하며, 분석 후 조인이나 권한 있는 시스템의 원복이 필요하면 Format-Preserving Encryption(FPE) 기반 결정론적 토큰화(CryptoDeterministic/FF1)를 사용한다",
                    "best_for": "개발/분석 환경 및 ML 학습 데이터셋으로 민감한 운영 데이터를 반출하기 전 자동 가명·익명 처리",
                    "constraint": "단순 해시나 무작위 토큰화는 동일한 원본 값 간 조인(JOIN)이나 형식 검증(예: 16자리 숫자 포맷 유지)이 깨질 수 있으므로 Surrogate/FPE 기법과 키 관리(Cloud KMS 래핑)를 정확히 선택해야 함",
                    "limit": "원시 신용카드 번호나 주민등록번호가 평문 그대로 BigQuery 분석 테이블과 개발자 노트북에 적재되면 GDPR/개인정보보호법 위반 사고로 직결됨",
                    "diff": "Cloud DLP(SDP) 비식별화 기법 중 일방향 마스킹/해시 vs 조인·복호화 가능한 결정론적 FPE 토큰화의 차이를 판별합니다.",
                },
                {
                    "name": "BigQuery Column-Level Security (Policy Tags) & Dynamic Data Masking",
                    "option": "Dataplex/Data Catalog에서 민감도 분류 체계(Taxonomy)와 Policy Tag(예: High/PII, Medium)를 정의해 특정 테이블 컬럼에 부착하고, `Fine-Grained Reader` 권한이 없는 사용자에게는 해당 컬럼 조회를 전면 차단하거나 Dynamic Data Masking 규칙(예: SHA256 해시·Last 4 characters·Nullify)으로 자동 마스킹해 반환한다",
                    "best_for": "동일 테이블 내 일반 컬럼은 전체 분석가에게 개방하되 `ssn`, `salary` 같은 민감 컬럼만 직무별로 차등 마스킹/차단할 때",
                    "constraint": "Policy Tag 기반 열 보안은 BigQuery 네이티브 테이블과 BigLake 테이블에서 동작하며, 마스킹 규칙 적용 시 `Masked Reader` 역할 부여가 필요함",
                    "limit": "민감 컬럼을 가리겠다고 매 직무/국가별로 테이블을 수십 개 복제해 놓으면 스토리지 비용 증가와 스키마 불일치가 발생함",
                    "diff": "열 수준 차단(Fine-Grained Reader)과 동적 마스킹(Masked Reader) 그리고 정책 태그 분류 체계(Taxonomy)를 확인합니다.",
                },
                {
                    "name": "BigQuery Row-Level Access Policies vs Authorized Views / Authorized Datasets",
                    "option": "동일 테이블에서 사용자/그룹별로 특정 행만 보이도록(예: `region = 'KR'` 담당자는 한국 행만 조회) 필터링할 때는 Row-Level Access Policy(`CREATE ROW ACCESS POLICY`)를 사용하고, 원본 테이블 직접 접근 권한을 주지 않은 채 특정 JOIN·집계 결과만 안전하게 노출하려면 Authorized View(또는 Authorized Dataset)를 사용한다",
                    "best_for": "멀티테넌트 테이블의 행 격리(Row-Level Security)와 원본 데이터셋 비공개 기반의 큐레이팅 뷰 제공(Authorized View)",
                    "constraint": "Authorized View 사용 시 사용자는 뷰가 속한 데이터셋의 조회 권한(`bigquery.dataViewer`)만 갖고, 원본 데이터셋에는 해당 뷰 자체만 Authorized 리소스로 등록해야 함",
                    "limit": "원본 테이블에 `dataViewer` 권한을 줘버리면 사용자가 뷰를 우회해 원본 테이블을 직접 쿼리할 수 있어 보안이 무력화됨",
                    "diff": "Row-Level Access Policy(테이블 자체 행 필터), Authorized View(별도 데이터셋 뷰 경유), Policy Tag(열 필터) 3가지를 명확히 구분합니다.",
                },
                {
                    "name": "CMEK (Cloud KMS) · Cloud Audit Logs · 최소 권한 IAM 설계",
                    "option": "규제 요건에 따라 암호화 키 수명주기와 즉시 폐기(Revoke) 통제권을 고객이 직접 보유해야 할 때는 BigQuery/GCS/Bigtable/Pub/Sub에 CMEK(Customer-Managed Encryption Keys)를 적용하고, 누가 어떤 테이블/버킷을 언제 조회했는지 감사하기 위해 Data Access Audit Logs(`DATA_READ`, `DATA_WRITE`)를 활성화해 별도 감사 BigQuery/GCS로 Sink한다",
                    "best_for": "금융·공공 규제의 키 통제(BYOK/CMEK) 준수 및 내부자 데이터 유출 포렌식 감사 증적 확보",
                    "constraint": "Data Access 로그는 Admin Activity 로그와 달리 기본 비활성화되어 있으며 대규모 쿼리·스토리지 액세스 시 로그 볼륨과 비용이 크게 증가함",
                    "limit": "GCP 기본 암호화(Google-managed)는 저장 시 암호화를 제공하지만, 고객이 KMS 키를 비활성화해 데이터 접근을 즉시 차단할 수 있는 CMEK 규제 요건은 충족하지 못함",
                    "diff": "Google-managed Encryption vs CMEK vs CSEK, 그리고 Admin Activity vs Data Access Audit Logs의 기본 활성화 여부를 확인합니다.",
                },
            ]),
            ("오케스트레이션 · 모니터링 · 운영 자동화 (Cloud Composer & Observability)", [
                {
                    "name": "Cloud Composer 2/3 (관리형 Apache Airflow) vs Cloud Workflows",
                    "option": "BigQuery·Dataproc·Dataflow·GCS 파일 센서·복잡한 재시도·백필(Backfill)·크로스 시스템 의존성을 가진 데이터 파이프라인 DAG 오케스트레이션에는 Cloud Composer(Airflow)를 사용하고, 초당 높은 빈도로 호출되는 경량 마이크로서비스 API/Cloud Run 순차 호출에는 서버리스 Cloud Workflows + Cloud Scheduler를 사용한다",
                    "best_for": "복잡한 배치 데이터 파이프라인의 의존성 관리·시각적 모니터링·실패 태스크 부분 재실행(Composer)",
                    "constraint": "Cloud Composer는 GKE 기반 상시 스케줄러/웹서버 인프라가 동작하므로 단순 하루 1회 BigQuery SQL 예약 실행만 필요하다면 BigQuery Scheduled Queries나 Dataform이 훨씬 저렴함",
                    "limit": "단순 BigQuery 쿼리 1개 스케줄링에 Cloud Composer 환경을 새로 띄우면 배보다 배꼽이 큰 인프라 비용이 발생함",
                    "diff": "오케스트레이션 4총사(Composer vs Workflows vs BigQuery Scheduled Query vs Dataform)의 비용·기능 적합도를 판별합니다.",
                },
                {
                    "name": "Airflow DAG 설계 모범 사례 (Idempotency · Sensors · XCom 제한 · Dynamic Task)",
                    "option": "Airflow DAG의 각 태스크는 동일 실행 날짜(`ds`/`logical_date`)로 재실행해도 결과가 같은 멱등성(Idempotency, 예: 날짜 파티션 덮어쓰기 `WRITE_TRUNCATE`)을 보장해야 하며, 외부 파일 대기는 `poke` 대신 워커 슬롯을 점유하지 않는 `deferrable=True`(Deferrable Operator)를 쓰고, 태스크 간 대용량 데이터는 XCom이 아닌 GCS 경로만 전달한다",
                    "best_for": "Composer 워커 고갈(Deadlock) 방지, 장애 후 안전한 자동 재시도 및 과거 데이터 백필(Backfill) 무결성 확보",
                    "constraint": "Airflow 메타데이터 DB(Cloud SQL)에 저장되는 XCom은 수 KB 이하 작은 메타데이터(파일 경로, 잡 ID)용이지 실제 DataFrame/CSV 데이터를 실어 나르는 용도가 아님",
                    "limit": "태스크 내에서 `datetime.now()`를 쓰거나 XCom으로 수백 MB 데이터를 넘기면 백필 실패 및 Composer 메타 DB 장애가 발생함",
                    "diff": "Composer/Airflow 실전 트러블슈팅(Deferrable Operator, XCom 용량 제한, `logical_date` 기반 멱등성)을 확인합니다.",
                },
                {
                    "name": "스트리밍 파이프라인 Observability (Pub/Sub Backlog · Dataflow Watermark Lag)",
                    "option": "실시간 파이프라인의 SLA 준수를 감시하기 위해 Cloud Monitoring에서 Pub/Sub `oldest_unacked_message_age`·`num_undelivered_messages`와 Dataflow `system_lag`·`data_watermark_age` 메트릭에 임계치 기반 Alerting Policy를 설정하고, 장애 시 오토스케일링 한도(`max_num_workers`)와 에러 로그(Cloud Logging)를 즉시 확인한다",
                    "best_for": "소비자 지연(Backlog) 조기 경보, 워커 장애 또는 스루풋 급증으로 인한 파이프라인 정체 탐지",
                    "constraint": "Pub/Sub `oldest_unacked_message_age`가 급증하는데 Dataflow CPU는 낮다면 다운스트림 싱크(예: Cloud SQL/외부 API) 쓰기 병목이나 Dead-Letter 미설정 Poison Pill 재시도 여부를 점검해야 함",
                    "limit": "워커 CPU 사용률만 감시하면 외부 API 대기나 Poison Pill 무한 루프로 인해 실제 데이터 지연(Watermark Lag)이 몇 시간씩 밀리는 장애를 놓치게 됨",
                    "diff": "스트리밍 파이프라인 핵심 SLI 지표(`system_lag`, `data_watermark_age`, `oldest_unacked_message_age`)를 정확히 매칭합니다.",
                },
                {
                    "name": "DataOps CI/CD & 재현 가능한 파이프라인 배포 (Flex Templates)",
                    "option": "Dataflow 파이프라인은 소스 변경 시 Cloud Build를 통해 단위/통합 테스트 후 Docker 이미지 기반 Dataflow Flex Template으로 패키징해 GCS에 버전 관리함으로써 Composer나 Scheduler가 파라미터만 바꿔 안정적으로 실행할 수 있게 한다",
                    "best_for": "런타임 의존성 충돌 제거, 환경(Dev/Stage/Prod) 간 일관된 파이프라인 배포 및 빠른 롤백",
                    "constraint": "Classic Template은 파이프라인 그래프 구조가 컴파일 시 고정되어 동적 옵션 처리가 제한적이므로 신규 배포에는 Docker 기반 Flex Template이 표준임",
                    "limit": "운영자 로컬 노트북에서 매번 수동 `python main.py --runner DataflowRunner`로 직접 잡을 제출하면 의존성 불일치와 감사 누락이 발생함",
                    "diff": "Dataflow Classic Template 대비 Flex Template(컨테이너 패키징·동적 그래프)과 Cloud Build CI/CD를 구분합니다.",
                },
            ]),
            ("BigQuery ML · Vertex AI · 생성형 AI 데이터 파이프라인 (Analytics & ML)", [
                {
                    "name": "BigQuery ML (BQML) — SQL만으로 예측·분류·클러스터링·시계열 모델링",
                    "option": "BigQuery에 저장된 대규모 테이블 데이터를 외부(Python/Spark)로 내보내지 않고 표준 SQL(`CREATE MODEL ... OPTIONS(model_type=...)`)만으로 로지스틱 회귀, XGBoost(`BOOSTED_TREE_*`), K-Means, Matrix Factorization(추천), ARIMA_PLUS(시계열), AutoML Tables 모델을 학습·평가(`ML.EVALUATE`)·예측(`ML.PREDICT`)한다",
                    "best_for": "데이터 이동 비용·보안 리스크 없이 SQL 분석가가 빠르게 MVP 예측 모델을 구축하고 수천만 행을 배치 추론할 때",
                    "constraint": "비정형 이미지/오디오 딥러닝이나 커스텀 PyTorch 아키텍처, 10ms 미만 초저지연 온라인 실시간 API 추론은 Vertex AI 커스텀 학습/엔드포인트가 적합함",
                    "limit": "단순 정형 테이블 이탈 예측(Churn)을 위해 수십 TB BigQuery 데이터를 매번 GCS로 Export해 GPU VM에서 Pandas로 읽으면 시간·비용이 수십 배 소모됨",
                    "diff": "BigQuery ML의 핵심 모델 타입(`LINEAR_REG`, `LOGISTIC_REG`, `ARIMA_PLUS`, `KMEANS`, `BOOSTED_TREE`)과 적용 경계를 구분합니다.",
                },
                {
                    "name": "BQML Feature Engineering (`TRANSFORM` 절) & Model Registry 통합",
                    "option": "학습 시 `CREATE MODEL` 내부에 `TRANSFORM(...)` 절(`ML.QUANTILE_BUCKETIZE`, `ML.ONE_HOT_ENCODER`, `ML.STANDARD_SCALER`)을 내장해 전처리 로직을 모델 아티팩트에 함께 저장함으로써 추론(`ML.PREDICT`) 시 학습-서빙 편향(Training-Serving Skew)을 원천 방지하고, `model_registry='VERTEX_AI'` 옵션으로 Vertex AI Model Registry에 등록해 온라인 엔드포인트로 즉시 서빙한다",
                    "best_for": "학습 데이터와 실시간 추론 입력 간 피처 스케일링/인코딩 불일치 제거 및 BQML-Vertex AI 원활한 배포 연계",
                    "constraint": "`TRANSFORM` 절 밖의 외부 뷰에서 임의로 평균·표준편차를 계산해 넣으면 실제 추론 시 동일한 학습 통계값이 적용되지 않아 정확도가 무너짐",
                    "limit": "모델 학습 시 사용한 정규화 계수나 버킷 경계를 추론 코드에 별도로 하드코딩하면 시간 경과에 따라 Training-Serving Skew 장애가 발생함",
                    "diff": "BQML `TRANSFORM` 절의 Training-Serving Skew 방지 원리와 Vertex AI Model Registry 연동을 확인합니다.",
                },
                {
                    "name": "Vertex AI Feature Store vs Vertex AI Pipelines (MLOps 파이프라인)",
                    "option": "학습(Offline)과 실시간 추론(Online, ms 단위)에서 동일한 피처 값을 일관되게 서빙하고 피처 재사용성을 높이려면 BigQuery 소스와 직결되는 Vertex AI Feature Store를 사용하고, 데이터 추출→검증→학습→평가→배포의 전 과정을 재현 가능하게 자동화하려면 Vertex AI Pipelines(Kubeflow 기반)를 구축한다",
                    "best_for": "사기 탐지·실시간 추천처럼 Bigtable/BigQuery 기반 온라인 피처를 10ms 이내에 모델에 공급하면서 데이터 드리프트를 추적할 때",
                    "constraint": "온라인 서빙이 필요 없는 주간 배치 예측만 수행한다면 Feature Store 온라인 노드 비용 대신 BigQuery 테이블/뷰에서 직접 배치 추론하는 편이 경제적임",
                    "limit": "학습 파이프라인과 실시간 추론 API가 서로 다른 SQL/코드를 써서 피처를 계산하면 프로덕션 모델 성능이 급락함",
                    "diff": "Vertex AI Feature Store(온라인/오프라인 일관 서빙)와 Vertex AI Pipelines(MLOps 오케스트레이션)의 역할을 구분합니다.",
                },
                {
                    "name": "BigQuery + Vertex AI 원격 모델 (`ML.GENERATE_TEXT`, `ML.GENERATE_EMBEDDING`, `VECTOR_SEARCH`)",
                    "option": "BigQuery에서 Cloud Resource Connection을 통해 원격 모델(`REMOTE WITH CONNECTION`)을 등록하면 SQL만으로 Gemini LLM 텍스트 생성·요약(`ML.GENERATE_TEXT`), 임베딩 벡터 생성(`ML.GENERATE_EMBEDDING`), 그리고 `VECTOR_SEARCH` + `CREATE VECTOR INDEX`를 통한 대규모 RAG/시맨틱 검색을 네이티브로 실행할 수 있다",
                    "best_for": "고객 리뷰·문서 수백만 건에 대한 대규모 배치 LLM 감성 분석/요약 및 BigQuery 데이터 기반 RAG 검색",
                    "constraint": "BigQuery Connection 서비스 계정에 Vertex AI User(`roles/aiplatform.user`) 권한을 부여해야 하며, 대량 행 호출 시 Vertex AI API 할당량(QPM/TPM)을 고려해야 함",
                    "limit": "수백만 건의 BigQuery 행을 단일 Python 루프로 꺼내 동기 REST 호출로 임베딩/LLM 추론하면 네트워크 오버헤드와 타임아웃으로 수일이 걸림",
                    "diff": "BigQuery와 Vertex AI 원격 모델 통합(`ML.GENERATE_TEXT`, `VECTOR_SEARCH`) 및 Unstructured Object Table 연동을 확인합니다.",
                },
            ]),
        ]),
    ],
    "overview_md": "# Google Cloud Professional Data Engineer (GCP PDE) 종합 학습 가이드\n",
    "domain_mds": {
        "domain1": "# Domain 1: Designing Data Processing Systems (22%)\n",
        "domain2": "# Domain 2: Ingesting and Processing Data (25%)\n",
        "domain3": "# Domain 3: Storing the Data (20%)\n",
        "domain4": "# Domain 4: Preparing, Maintaining, and Governing Data (33%)\n",
    },
    "glossary_md": "# 📖 Google Cloud Professional Data Engineer (GCP PDE) 대백과 용어사전\n",
}


def main():
    repo = "/Users/sungkyu/Study/study"
    content_dir = os.path.join(repo, GCP_PDE_CFG["slug"], "content")
    if os.path.isdir(content_dir):
        ov = os.path.join(content_dir, "overview.md")
        if os.path.exists(ov) and os.path.getsize(ov) > len(GCP_PDE_CFG["overview_md"]):
            GCP_PDE_CFG["overview_md"] = open(ov, encoding="utf-8").read()
        gl = os.path.join(content_dir, "glossary.md")
        if os.path.exists(gl) and os.path.getsize(gl) > len(GCP_PDE_CFG["glossary_md"]):
            GCP_PDE_CFG["glossary_md"] = open(gl, encoding="utf-8").read()
        for dk in list(GCP_PDE_CFG["domain_mds"].keys()):
            dp = os.path.join(content_dir, f"{dk}.md")
            if os.path.exists(dp) and os.path.getsize(dp) > len(GCP_PDE_CFG["domain_mds"][dk]):
                GCP_PDE_CFG["domain_mds"][dk] = open(dp, encoding="utf-8").read()

    build_complete_track(GCP_PDE_CFG)
    # Sync UX & CBT fixes from pmp/ and sap/
    track_root = os.path.join(repo, GCP_PDE_CFG["slug"])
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
