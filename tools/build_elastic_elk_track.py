#!/usr/bin/env python3
"""
Build dedicated Elastic Stack (ELK: Elasticsearch · Logstash · Kibana) track (/elastic-elk, 2,000 CBT Qs):
  - Domain 1 (25%, 500 Qs): Elasticsearch Core & Indexing
  - Domain 2 (25%, 500 Qs): Search DSL, Aggregations, ES|QL & Vector Search
  - Domain 3 (25%, 500 Qs): Logstash, Beats, Ingest Pipelines & Elastic Agent
  - Domain 4 (25%, 500 Qs): Kibana, Cluster Operations & Security
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portal_factory import build_complete_track

ELASTIC_ELK_CFG = {
    "slug": "elastic-elk",
    "prefix": "ELK",
    "title": "Elastic Stack (ELK: Elasticsearch · Logstash · Kibana)",
    "short_title": "Elastic Stack (ELK)",
    "subtitle": "Elastic Certified Engineer 기준 · Inverted Index/Shard/ILM · Query DSL/Aggregations/ES|QL/kNN · Logstash/Beats/Fleet/ECS · Kibana/JVM/보안 SIEM & 2,000문항 CBT",
    "badge_text": "ELASTIC · ELK STACK",
    "accent": "#0077cc",
    "accent_dark": "#0369a1",
    "accent_light": "#f0f9ff",
    "grad_end": "#0c4a6e",
    "passing_pct": 70,
    "passing_label": "70% 이상 (Elastic Certified Engineer 기준)",
    "official_count": 60,
    "official_min": 120,
    "glossary_placeholder": "키워드 검색 (예: Inverted Index, Lucene Segment, Shard, Replica, Analyzer, Nori, Data Stream, ILM, Query DSL, BM25, Aggregations, ES|QL, kNN, Logstash, Grok, Dissect, Ingest Pipeline, Filebeat, Elastic Agent, Fleet, ECS, Kibana Lens, JVM Heap, Snapshot, RBAC)...",
    "seed": 20261261,
    "svgs": [
        (
            "01_elk_ingestion_search_arch.svg",
            "Elastic Stack (ELK): Ingestion, Indexing & Search Architecture",
            "D3 수집·파싱(Beats/Agent/Logstash/Ingest) → D1 코어 인덱싱(Lucene/Shard/Analyzer) → D2 검색·집계(DSL/ES|QL/kNN)",
            [
                ("1. Collection & Shippers", "BEATS · FLEET · AGENT", [
                    ("Filebeat & Metricbeat", "경량 로그·메트릭 수집 · Backpressure"),
                    ("Elastic Agent & Fleet", "중앙 정책 관리 · 단일 에이전트 통합"),
                    ("ECS 표준 스키마", "필드명·타입 통일 · 상관관계 분석"),
                    ("Kafka / Redis Buffer", "스파이크 완충 · 내구성 메시지 큐"),
                ]),
                ("2. Transform & Enrich", "LOGSTASH · INGEST NODE", [
                    ("Logstash Grok / Dissect", "정규식 파싱 vs 구분자 고속 추출"),
                    ("Persistent Queue & DLQ", "디스크 버퍼링 · 파싱 실패 격리"),
                    ("Ingest Node Pipeline", "노드 내 프로세서 · GeoIP/Enrich"),
                    ("Bulk API (_bulk)", "배치 색인 최적화 · 5~15MB 단위"),
                ]),
                ("3. Core Storage & Index", "ELASTICSEARCH · LUCENE", [
                    ("Inverted Index & FST", "토큰-문서 역색인 · Doc Values 집계"),
                    ("Analyzer & Nori 한국어", "CharFilter · Tokenizer · TokenFilter"),
                    ("Primary & Replica Shard", "수평 분할 · 읽기 확장 · 장애 복구"),
                    ("Dynamic vs Explicit Map", "keyword vs text · 매핑 폭발 방지"),
                ]),
                ("4. Search & Analytics", "QUERY DSL · ES|QL · KNN", [
                    ("Query vs Filter Context", "BM25 스코어링 vs 비트셋 캐싱"),
                    ("Bucket & Metric Aggs", "다차원 집계 · Pipeline 후처리"),
                    ("ES|QL Piped Query", "FROM | WHERE | STATS 통합 파이프"),
                    ("Dense Vector & Hybrid", "HNSW kNN 시맨틱 + RRF 하이브리드"),
                ]),
            ],
        ),
        (
            "02_elk_ilm_observability_security.svg",
            "Elastic Stack (ELK): ILM Tiers, Cluster Ops, Observability & Security",
            "D1 Data Stream/ILM 계층화 → D4 Kibana 시각화/알림 → 클러스터 사이징/스냅샷 → RBAC/TLS/SIEM 보안 운영",
            [
                ("1. Data Stream & ILM", "HOT · WARM · COLD · FROZEN", [
                    ("Data Stream & Rollover", "시계열 자동 인덱스 · 조건부 롤오버"),
                    ("Hot → Warm 계층 이동", "NVMe 쓰기 후 Shrink · Force Merge"),
                    ("Cold & Frozen Tier", "Searchable Snapshots · S3 직결 조회"),
                    ("Delete Phase 자동 파기", "보존 기간 만료 인덱스 안전 삭제"),
                ]),
                ("2. Kibana & Observability", "LENS · ALERTING · APM", [
                    ("Data View & Kibana Lens", "드래그앤드롭 시각화 · 수식 메트릭"),
                    ("Alerting & Connectors", "임계치·로그·메트릭 규칙 및 웹훅"),
                    ("Elastic APM & OTel", "분산 트레이싱 · 서비스 맵 · 병목"),
                    ("Kibana Spaces 격리", "팀/테넌트별 대시보드·자산 분리"),
                ]),
                ("3. Cluster & Resilience", "SIZING · JVM · SNAPSHOT", [
                    ("Node Roles 전문 분리", "Master(Quorum) · Data · Ingest"),
                    ("JVM Heap & G1GC", "RAM 50% 상한 · 32GB Compressed OOP"),
                    ("Circuit Breaker & Watermark", "OOM 차단 · 85/90/95% 디스크 방어"),
                    ("Snapshot & Restore (SLM)", "증분 백업(S3/GCS) · 클러스터 복구"),
                ]),
                ("4. Security & SIEM", "TLS · RBAC · DETECTION", [
                    ("TLS 암호화 (HTTP/Transport)", "노드 간 mTLS · 클라이언트 HTTPS"),
                    ("RBAC & DLS / FLS", "인덱스·문서·필드 단위 세밀 제어"),
                    ("SSO (SAML / OIDC / PKI)", "기업 IdP 연동 · API Key 서비스 인증"),
                    ("Elastic Security SIEM", "EQL 상관 규칙 · 이상 행위 위협 탐지"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "🔍", "D1: Elasticsearch 코어 · 인덱싱", 25, 500, "Domain 1: Elasticsearch Core & Indexing (25%)", [
            ("Inverted Index · Lucene Segment · Shard/Replica 아키텍처", [
                {
                    "name": "Inverted Index(역색인) + Doc Values / Columnar Store 분리 구조",
                    "option": "전문(Full-Text) 검색용 text 필드에는 토큰-문서 ID 매핑 구조인 Inverted Index(FST 포함)를 사용하고, 정렬·집계·스크립팅용 keyword·수치·날짜 필드에는 디스크 기반 열 지향 저장소인 Doc Values를 활성화해 메모리 폭증을 방지한다",
                    "best_for": "대용량 로그와 문서에서 밀리초 단위 전문 검색과 고성능 집계(Aggregations)를 동시에 저메모리로 처리",
                    "constraint": "text 필드는 기본적으로 Doc Values가 비활성화되며 정렬/집계 시 fielddata를 켜면 JVM Heap을 대량 점유함",
                    "limit": "text 필드에 fielddata=true를 켜서 집계·정렬을 수행하면 힙 메모리가 급격히 소진되어 Circuit Breaker 오류가 발생함",
                    "diff": "역색인(검색 최적화)과 Doc Values(집계·정렬 최적화, OS Page Cache 활용)의 저장 구조와 힙 사용 차이를 정확히 구분합니다.",
                },
                {
                    "name": "Lucene Segment 불변성(Immutability) · Refresh · Translog · Flush 수명주기",
                    "option": "문서 색인 시 In-memory Buffer와 디스크 Translog에 동시 기록한 뒤 refresh_interval(기본 1s)마다 불변 Lucene 세그먼트를 생성해 검색 가능하게 만들고, 주기적 Flush(fsync + 커밋)와 백그라운드 Merge로 세그먼트 수를 최적화한다",
                    "best_for": "Near Real-Time(NRT, 준실시간) 검색 가시성과 노드 비정상 종료 시 데이터 내구성(Durability)을 균형 있게 보장",
                    "constraint": "대량 초기 적재 시 refresh_interval을 '30s' 또는 '-1'로 완화하면 세그먼트 생성·병합 오버헤드를 크게 줄일 수 있음",
                    "limit": "문서를 업데이트하거나 삭제할 때 기존 세그먼트를 제자리 수정하지 않고 .del 톰스톤 마킹 후 새 세그먼트를 쓰므로, Force Merge 전까지 디스크 공간이 즉시 회수되지 않음",
                    "diff": "Refresh(메모리→OS 캐시 세그먼트 생성, 검색 가능) vs Flush(세그먼트 디스크 fsync + Translog 절단, 내구성 확정)의 동작을 판별합니다.",
                },
                {
                    "name": "Primary & Replica Shard 분산 · Routing 해시 · Read/Write 경로",
                    "option": "인덱스를 적정 수의 Primary Shard(생성 후 변경 불가, _routing 기본값=_id 해시)로 수평 분할하고 Replica Shard를 별도 노드에 배치해 읽기 처리량 확장과 노드 장애 시 자동 승격 고가용성을 확보한다",
                    "best_for": "노드 장애 무중단 복구와 동시 검색 QPS 확장을 위한 샤드 배치 및 라우팅 설계",
                    "constraint": "샤드당 적정 크기(보통 10GB~50GB)와 노드당 샤드 수 상한(힙 1GB당 20개 이하 권장)을 지켜 오버샤딩을 피해야 함",
                    "limit": "초기 인덱스 생성 시 Primary Shard 수를 과도하게(예: 소형 인덱스에 50개) 잡으면 클러스터 상태(Cluster State) 메타데이터 비대화 및 검색 팬아웃 지연이 발생함",
                    "diff": "Primary Shard(생성 시 고정, Split/Shrink/Reindex로만 변경) vs Replica Shard(동적 변경 가능, 장애 복구 및 읽기 분산)의 제약을 구분합니다.",
                },
                {
                    "name": "Write Consistency(wait_for_active_shards) & Optimistic Concurrency Control(_seq_no/_primary_term)",
                    "option": "동시 수정 충돌을 방지하려면 문서 버전 관리에 _seq_no와 _primary_term(if_seq_no, if_primary_term)을 사용하고, 색인 내구성 수준은 wait_for_active_shards(예: 1 또는 all)로 제어한다",
                    "best_for": "분산 환경에서 동일 문서를 여러 워커가 갱신할 때 Lost Update를 막고 샤드 가용성 기준을 제어",
                    "constraint": "Primary Shard가 요청을 수락한 뒤 모든 in-sync Replica에 복제한 후 응답하므로 Replica 수가 많을수록 쓰기 지연이 소폭 증가함",
                    "limit": "외부 version 파라미터 없이 단순 index API로 덮어쓰기를 반복하면 이전 상태의 지연 요청이 최신 문서를 덮어쓰는 경쟁 상태가 발생함",
                    "diff": "Elasticsearch의 낙관적 동시성 제어(_seq_no + _primary_term)와 구형 _version 차이를 판별합니다.",
                },
            ]),
            ("Mappings · Dynamic Template · Analyzer & 한국어 Nori 분석기", [
                {
                    "name": "Explicit Mapping(dynamic: strict/false) 및 Mapping Explosion 방지",
                    "option": "임의의 동적 키가 무제한 생성되는 JSON 로그에서는 dynamic: strict(미정의 필드 거부) 또는 dynamic: false(색인 제외, _source만 보존)와 flattened 타입을 적용해 인덱스당 필드 수 상한(기본 1,000개) 초과를 방지한다",
                    "best_for": "가변 키가 많은 마이크로서비스·쿠버네티스 라벨 환경에서 클러스터 상태(Cluster State) 팽창과 OOM 예방",
                    "constraint": "기존 필드의 데이터 타입 변경(예: long → keyword)은 제자리 변경이 불가능하므로 Reindex API 또는 multi-fields를 사전 설계해야 함",
                    "limit": "dynamic: true 기본값으로 수만 개의 임의 키를 그대로 색인하면 Master 노드와 모든 Data 노드의 클러스터 상태 메모리와 동기화 부하가 폭증함",
                    "diff": "dynamic: true vs false(저장되나 검색 불가) vs strict(예외 발생) vs flattened(단일 필드로 키-값 평탄화)의 차이를 구분합니다.",
                },
                {
                    "name": "text vs keyword & Multi-fields(.keyword 서브필드) 이중 매핑",
                    "option": "문자열 필드에 대해 전문 검색이 필요한 본문은 Analyzer를 거치는 text로, 정확한 일치·정렬·집계가 필요한 상태코드·ID·태그는 분석 없이 원문 그대로 저장하는 keyword(또는 text + fields.keyword)로 매핑한다",
                    "best_for": "하나의 문자열 필드에 대해 검색('error timeout')과 정확한 그룹핑 집계(status.keyword)를 동시에 지원",
                    "constraint": "keyword 필드의 ignore_above(기본 256자)를 초과하는 초장문 문자열은 색인·집계에서 제외되므로 필요 시 조정하거나 text만 유지해야 함",
                    "limit": "이메일 주소나 에러 코드에 text 타입만 지정해 term 쿼리를 날리면 소문자·구두점 토큰화 때문에 정확한 일치 검색이 실패함",
                    "diff": "Analyzed(text) vs Not-Analyzed(keyword) 동작과 term 쿼리 vs match 쿼리의 매핑 궁합을 판별합니다.",
                },
                {
                    "name": "Custom Analyzer 파이프라인(Char Filter → Tokenizer → Token Filter)",
                    "option": "HTML 태그 제거(html_strip)나 기호 치환 같은 Character Filter, 공백/단어 경계 분할(standard/whitespace) Tokenizer, 소문자화(lowercase)·불용어(stop)·동의어(synonym_graph) Token Filter를 조합해 Custom Analyzer를 정의한다",
                    "best_for": "도메인 특화 검색(상품 코드, HTML 본문, 동의어 확장)의 정밀도와 재현율(Recall)을 극대화",
                    "constraint": "인덱스 시점(index_analyzer)과 검색 시점(search_analyzer)의 불일치가 발생하지 않도록 _analyze API로 토큰 결과를 검증해야 함",
                    "limit": "search_analyzer에만 동의어 필터를 넣지 않고 인덱스 시점에만 무분별한 n-gram을 적용하면 인덱스 용량 폭증과 노이즈 매칭이 발생함",
                    "diff": "분석기 3단계 순서(Char Filter 0개 이상 → Tokenizer 정확히 1개 → Token Filter 0개 이상)와 search_analyzer 분리 원칙을 확인합니다.",
                },
                {
                    "name": "한국어 형태소 분석기 Nori (nori_tokenizer · decompound_mode · nori_part_of_speech)",
                    "option": "한국어 전문 검색에는 standard 분석기(음절·어절 단위 한계) 대신 analysis-nori 플러그인의 nori_tokenizer(decompound_mode: mixed 권장)와 nori_part_of_speech 조사/어미 제거 필터, nori_readingform 한자 변환을 구성한다",
                    "best_for": "한국어 복합명사('삼성전자', '클라우드보안')와 조사('에서', '으로')가 결합된 문서에서 높은 검색 재현율 달성",
                    "constraint": "모든 노드에 동일 버전의 analysis-nori 플러그인이 설치되어야 하며 사내 고유 신조어는 user_dictionary로 등록해야 함",
                    "limit": "한국어 문서에 기본 standard 분석기를 그대로 쓰면 '서울특별시에서'가 통째로 한 토큰이 되어 '서울'이나 '특별시' 검색 시 매칭되지 않음",
                    "diff": "Nori의 decompound_mode(none/discard/mixed) 중 복합명사 원형과 분리 어근을 모두 보존해 정밀도와 재현율을 잡는 'mixed' 특성을 판별합니다.",
                },
            ]),
            ("Index Templates · Reindex · Alias · Data Streams", [
                {
                    "name": "Composable Index Template (_index_template + _component_template)",
                    "option": "재사용 가능한 설정·매핑 블록을 _component_template으로 모듈화하고, 우선순위(priority)와 index_patterns를 갖는 _index_template으로 조립해 신규 생성 인덱스·Data Stream에 일관된 샤드·매핑 정책을 자동 적용한다",
                    "best_for": "수십 개 서비스의 로그·메트릭 인덱스에 공통 _mapping과 ILM 정책을 중복 없이 표준화 배포",
                    "constraint": "동일 패턴에 여러 템플릿이 겹칠 경우 가장 높은 priority 값을 가진 단일 템플릿만 적용되며 구형 _template과 병합되지 않음",
                    "limit": "템플릿을 수정해도 이미 생성된 기존 인덱스에는 소급 적용되지 않으며, 다음 롤오버 인덱스 또는 Reindex 시점부터 반영됨",
                    "diff": "Legacy 템플릿과 Composable 템플릿의 우선순위·모듈화 차이 및 기존 인덱스 비소급 원칙을 구분합니다.",
                },
                {
                    "name": "Index Alias 무중단 전환 & Filtered Alias 멀티테넌트 격리",
                    "option": "애플리케이션이 물리 인덱스명 대신 논리 Alias(예: products_read)를 조회하게 하고, 스키마 변경 시 새 인덱스 구축 후 단일 _aliases 원자적(Atomic) 요청으로 기존 인덱스 제거와 신규 인덱스 연결을 동시에 전환한다",
                    "best_for": "매핑 변경이나 재색인 작업 중 검색 다운타임 0초(Zero-Downtime) 유지 및 테넌트별 필터 조건 캡슐화",
                    "constraint": "쓰기 대상 Alias(is_write_index: true)는 여러 인덱스 중 정확히 하나에만 지정해야 쓰기 모호성 오류를 피할 수 있음",
                    "limit": "별도의 원자적 _aliases 액션 없이 remove와 add를 두 번의 API 호출로 나누면 순간적으로 검색 공백이나 중복 결과가 발생함",
                    "diff": "단일 _aliases API의 원자적 스왑과 Filtered Alias 및 is_write_index 규약을 판별합니다.",
                },
                {
                    "name": "Data Streams (Append-Only 시계열 전용 구조 및 Backing Indices)",
                    "option": "로그·메트릭·트레이스 같은 추가 전용(Append-only) 시계열 데이터에는 일반 인덱스 대신 @timestamp 필드를 필수로 갖는 Data Stream(.ds-<name>-YYYY.MM.DD-000001)을 사용해 자동 쓰기 라우팅과 롤오버를 일원화한다",
                    "best_for": "대용량 관측성 데이터에서 인덱스 명명·쓰기 인덱스 관리·ILM 연동을 자동화",
                    "constraint": "Data Stream은 문서 ID 기반의 빈번한 직접 업데이트/삭제(_update, _delete)에 부적합하며 반드시 data_stream: {} 블록이 있는 템플릿이 필요함",
                    "limit": "트랜잭션 상태가 계속 바뀌는 주문/회원 마스터 데이터를 Data Stream에 넣으면 과거 백킹 인덱스의 문서 갱신이 불가능하거나 비효율적임",
                    "diff": "Data Stream(추가 전용 시계열, @timestamp 필수, 자동 백킹 인덱스 관리) vs 일반 Alias 기반 롤오버 인덱스의 용도를 구분합니다.",
                },
                {
                    "name": "Reindex API (_reindex) + Ingest Pipeline 데이터 마이그레이션",
                    "option": "기존 인덱스의 필드 타입 변경·샤드 수 재조정·필드 가공이 필요할 때 _reindex API에 source/dest, slices=auto(병렬화), pipeline 파라미터, conflicts=proceed 옵션을 결합해 무중단으로 신규 인덱스를 구축한다",
                    "best_for": "인덱스 생성 후 수정 불가한 매핑 타입이나 Primary Shard 수를 운영 중 안전하게 변경",
                    "constraint": "Reindex가 정상 동작하려면 원본 인덱스의 _source가 활성화되어 있어야 하며(enabled: true) 대용량 작업은 wait_for_completion=false 비동기 태스크로 실행해야 함",
                    "limit": "인덱스 용량을 아낀다고 _source를 비활성화(enabled: false)하면 _reindex와 부분 업데이트(_update)가 불가능해짐",
                    "diff": "Reindex 전제 조건(_source 보존)과 slices=auto 병렬 재색인, pipeline 결합 가공을 판별합니다.",
                },
            ]),
            ("ILM (Index Lifecycle Management): Hot · Warm · Cold · Frozen", [
                {
                    "name": "Hot Phase (Rollover 조건: max_age · max_primary_shard_size · max_docs)",
                    "option": "신규 쓰기 부하가 집중되는 Hot 계층(고성능 NVMe/SSD)에서는 단순 일별 인덱스 생성 대신 ILM Rollover 액션(예: max_primary_shard_size: 50gb, max_age: 7d)을 설정해 일일 데이터량 변동과 무관하게 샤드 크기를 균일하게 유지한다",
                    "best_for": "트래픽 급증일과 한산한 날의 데이터 편차가 큰 환경에서 초소형 샤드(Small Shards)와 초대형 샤드를 동시 방지",
                    "constraint": "인덱스 템플릿에 lifecycle.name과 rollover_alias(일반 인덱스) 또는 Data Stream 구성을 연결해야 자동 롤오버가 작동함",
                    "limit": "고정 일별 인덱스(logs-2026.12.22) 방식은 하루 100MB만 쌓이는 날에도 샤드가 계속 늘어나 클러스터 샤드 고갈(Oversharding)을 유발함",
                    "diff": "고정 날짜 인덱스 패턴의 함정과 크기/시간 기반 ILM Rollover 전략의 우위를 구분합니다.",
                },
                {
                    "name": "Warm Phase (Shrink · Force Merge · Read-Only · Tier Routing)",
                    "option": "더 이상 쓰기가 발생하지 않는 롤오버 완료 인덱스는 Warm 노드(대용량 HDD/일반 SSD)로 이동(migrate/allocate)시킨 뒤 set_priority 낮춤, read_only 전환, shrink(샤드 수 축소), force_merge(max_num_segments: 1)로 스토리지와 힙을 절감한다",
                    "best_for": "최근 7~30일 조회 빈도는 보통이지만 쓰기가 끝난 대용량 로그의 샤드 수와 디스크 용량을 대폭 압축",
                    "constraint": "Force Merge와 Shrink는 오직 더 이상 쓰기가 없는 Read-Only 인덱스에만 수행해야 세그먼트 재분할 낭비를 막을 수 있음",
                    "limit": "아직 쓰기가 활발한 Hot 인덱스에 force_merge를 실행하면 엄청난 I/O 경합이 발생하고 곧바로 새 세그먼트가 쌓여 역효과가 남",
                    "diff": "Warm 계층의 3대 최적화 액션(Read-only 전환 → Shrink → Force Merge)의 실행 시점과 효과를 판별합니다.",
                },
                {
                    "name": "Cold & Frozen Tier (Searchable Snapshots · 로컬 디스크 최소/무보관)",
                    "option": "장기 보관 및 간헐적 감사 조회가 필요한 과거 데이터는 Cold(복제본 없이 스냅샷 마운트 + 로컬 캐시) 또는 Frozen(로컬 스토리지 거의 없이 S3/GCS 등 오브젝트 스토리지 스냅샷에서 직접 검색) 계층으로 전환한다",
                    "best_for": "수년 치 보안·감사 로그의 컴플라이언스 보존 비용을 로컬 SSD 대비 70~90% 절감하면서도 검색 가능 상태 유지",
                    "constraint": "Searchable Snapshots 사용을 위해 Snapshot Repository(S3/GCS/Azure)가 선행 등록되어야 하며 Frozen 조회는 Hot 대비 지연이 수초~수십초 발생할 수 있음",
                    "limit": "몇 년에 한 번 조회하는 3년 전 로그를 Replica까지 둔 Hot/Warm 로컬 디스크에 그대로 유지하면 스토리지와 노드 라이선스 비용이 폭증함",
                    "diff": "Cold(완전 마운트 스냅샷, 로컬 캐시 보유) vs Frozen(부분 마운트, 온디맨드 페치, 최소 로컬 스토리지)의 비용·지연 트레이드오프를 구분합니다.",
                },
                {
                    "name": "Delete Phase & ILM Polling Interval / Explain API 트러블슈팅",
                    "option": "보존 기한(min_age)이 지난 인덱스를 Delete Phase로 자동 파기하되, ILM 전환이 지연될 경우 _ilm/explain API로 현재 단계·에러·차단 원인(예: Shrink 조건 미충족)을 진단하고 indices.lifecycle.poll_interval(기본 10m)을 고려한다",
                    "best_for": "디스크 꽉 참(Disk Watermark 초과) 장애를 자동 예방하고 ILM 정체 원인을 신속하게 RCA",
                    "constraint": "Delete 액션 실행 전 스냅샷 보관(wait_for_snapshot) 옵션을 켜서 백업이 완료되지 않은 인덱스의 조기 삭제를 방지해야 함",
                    "limit": "Delete Phase 없이 롤오버만 설정하거나 스냅샷 실패 상태에서 삭제를 방치하면 디스크 고갈 또는 영구 데이터 유실로 이어짐",
                    "diff": "ILM 단계 전환 지연 시 poll_interval 특성과 _ilm/explain API 기반 장애 진단 절차를 판별합니다.",
                },
            ]),
        ]),
        ("domain2", "⚡", "D2: 검색 DSL · 집계 · Vector/ES|QL", 25, 500, "Domain 2: Search DSL, Aggregations, ES|QL & Vector Search (25%)", [
            ("Query Context vs Filter Context · Bool · Full-Text & Multi-match", [
                {
                    "name": "Query Context vs Filter Context (BM25 스코어링 vs Bitset 캐싱)",
                    "option": "관련도 순위(_score) 계산이 필요한 전문 검색 조건은 bool.must / should(Query Context)에 넣고, 상태코드·날짜 범위·테넌트 ID처럼 예/아니오(Yes/No) 판별만 필요한 조건은 bool.filter / must_not(Filter Context)에 배치한다",
                    "best_for": "불필요한 BM25 점수 계산을 생략하고 Elasticsearch의 Filter Cache(Bitset)를 재사용해 검색 P99 지연을 대폭 단축",
                    "constraint": "filter와 must_not 절 내부의 쿼리는 항상 _score=0.0을 반환하므로 정렬 기준이 필요하면 sort 절이나 must 절을 병행해야 함",
                    "limit": "status: 200이나 timestamp range 같은 정확한 필터 조건까지 must 절에 넣으면 매 요청마다 스코어링을 수행해 캐시 효율이 떨어짐",
                    "diff": "Query Context(스코어 계산, 캐시 불가) vs Filter Context(스코어 0, 자동 비트셋 캐싱)의 성능 및 스코어링 차이를 판별합니다.",
                },
                {
                    "name": "Bool Query 결합 (must · filter · should · must_not & minimum_should_match)",
                    "option": "복합 조건 검색 시 must(AND+점수), filter(AND+캐시), must_not(NOT+캐시)과 함께 should(OR)를 사용하며, must나 filter가 공존할 때 should가 선택 조건으로 무시되지 않도록 minimum_should_match: 1 이상을 명시한다",
                    "best_for": "정교한 다중 조건 검색에서 의도치 않은 OR 조건 무시 버그를 차단",
                    "constraint": "bool 쿼리에 must/filter가 있으면 should의 기본 minimum_should_match는 0이 되므로 점수 가산점(Boosting) 용도가 아니면 반드시 1 이상 지정해야 함",
                    "limit": "filter와 should를 같은 bool에 쓰면서 minimum_should_match를 생략하면 should 조건이 전혀 맞지 않는 문서까지 결과에 포함됨",
                    "diff": "Elastic Certified Engineer 시험의 단골 함정인 'must/filter 공존 시 should 기본값=0' 동작을 정확히 구분합니다.",
                },
                {
                    "name": "Multi-match 전략 (best_fields · most_fields · cross_fields · phrase_prefix)",
                    "option": "여러 필드(title, body, tags)를 동시에 검색할 때 단일 필드에 집중 매칭하려면 best_fields(tie_breaker 조정), 여러 형태소/서브필드 점수를 합산하려면 most_fields, 주소·성명처럼 여러 필드에 흩어진 단어를 합쳐 매칭하려면 cross_fields를 선택한다",
                    "best_for": "다중 필드 검색에서 필드별 길이 정규화와 단어 분산 매칭 요구에 맞는 정확한 랭킹 모델 선택",
                    "constraint": "cross_fields 타입은 대상 필드들이 동일한 Analyzer(특히 search_analyzer)를 공유해야 단일 용어 중심(term-centric) 그룹핑이 정상 동작함",
                    "limit": "성(last_name)과 이름(first_name)이 분리된 필드에 best_fields를 쓰면 '홍 길동' 검색 시 두 단어가 한 필드에 모두 있는 문서가 없어 매칭에 실패하거나 점수가 왜곡됨",
                    "diff": "multi_match의 4가지 핵심 type(best_fields / most_fields / cross_fields / phrase)의 스코어링·매칭 메커니즘을 구분합니다.",
                },
                {
                    "name": "Deep Pagination 제어 (search_after + PIT vs from/size vs scroll)",
                    "option": "상위 수 페이지 UI 탐색은 from/size(기본 max_result_window=10,000)로 제한하고, 10,000건 이상의 깊은 페이지네이션·전체 순회에는 Point In Time(PIT) 스냅샷과 정렬 커서 기반 search_after를 조합한다",
                    "best_for": "샤드 간 정렬 병합 폭발(OOM) 없이 일관된 스냅샷 상태에서 대용량 결과 페이징",
                    "constraint": "search_after를 사용할 때는 동일 정렬 값 문서가 누락/중복되지 않도록 고유 타이브레이커 필드(_shard_doc 또는 id)를 sort 마지막에 반드시 포함해야 함",
                    "limit": "from=50000, size=20처럼 깊은 오프셋을 요청하면 각 샤드가 50,020개씩 정렬해 코디네이터 노드로 보내므로 메모리와 CPU가 급격히 고갈됨",
                    "diff": "from/size(단기 UI 페이징) vs search_after+PIT(실시간 대용량 커서 페이징, 공식 권장) vs legacy scroll(비실시간 백그라운드 덤프)의 용도를 판별합니다.",
                },
            ]),
            ("BM25 랭킹 튜닝 · Fuzzy · Highlight · Search Templates", [
                {
                    "name": "BM25 알고리즘 원리 (TF 포화도 k1 · 문서 길이 정규화 b · IDF)",
                    "option": "단어 빈도 증가에 따른 점수 포화 속도를 조절하는 k1(기본 1.2)과 문서 길이 대비 패널티 강도를 조절하는 b(기본 0.75)를 필드 특성에 맞게 조정(예: 짧은 상품명은 b를 낮추고, 반복 스팸 방지는 k1 낮춤)해 관련도 랭킹을 미세 튜닝한다",
                    "best_for": "도메인 문서 길이 편차가 큰 카탈로그·문서 검색에서 TF-IDF 대비 현실적인 관련도 순위 구현",
                    "constraint": "인덱스 전체 문서가 적고 샤드가 많을 때는 샤드별 로컬 IDF 편차가 생기므로 search_type=dfs_query_then_fetch로 글로벌 IDF를 맞출 수 있음",
                    "limit": "제목처럼 짧은 필드에 b 값이 너무 높으면 한 단어 더 긴 제목이 과도한 패널티를 받으며, k1을 너무 높이면 동일 단어 반복 도배 문서가 상위에 노출됨",
                    "diff": "BM25의 k1(단어 빈도 포화)과 b(길이 정규화) 파라미터 역할 및 소규모 샤드 IDF 왜곡 해소(dfs_query_then_fetch)를 구분합니다.",
                },
                {
                    "name": "Function Score · Boosting & Decay Function(gauss/exp) 비즈니스 랭킹",
                    "option": "텍스트 관련도(_score)에 최신성(gauss decay on @timestamp), 인기도(field_value_factor), 재고 유무(weight filter) 같은 비즈니스 신호를 boost_mode/score_mode로 결합해 사용자 체감 검색 품질을 높인다",
                    "best_for": "이커머스·뉴스·콘텐츠 플랫폼에서 정확도(BM25)와 비즈니스 가치(최신성/인기/마진)의 균형 랭킹 구현",
                    "constraint": "극단적 field_value_factor(예: 조회수 100만)가 텍스트 관련도를 완전히 압도하지 않도록 modifier: log1p와 max_boost 상한을 적용해야 함",
                    "limit": "단순 sort: [{created_at: desc}]로 정렬해 버리면 제목만 겨우 걸친 최신 무관 문서가 가장 정확한 핵심 문서보다 먼저 노출됨",
                    "diff": "단순 sort 덮어쓰기 대신 function_score로 텍스트 관련도와 비즈니스 가중치를 수학적으로 융합하는 기법을 판별합니다.",
                },
                {
                    "name": "Fuzziness (Levenshtein Edit Distance) · Prefix Length · Wildcard 대안",
                    "option": "사용자 오타 교정에는 fuzziness: AUTO(단어 길이별 편집 거리 0/1/2 자동 적용)와 prefix_length: 1 이상을 사용하고, 선행 와일드카드(*error) 대신 wildcard 필드 타입이나 n-gram 분석기를 채택한다",
                    "best_for": "모바일 검색 오타 허용과 동시에 FST 스캔 폭발로 인한 클러스터 지연 방지",
                    "constraint": "prefix_length: 0 상태에서 fuzziness를 모든 단어나 긴 쿼리에 남용하면 Term Dictionary 확장 비용이 급증해 검색 SLA가 깨짐",
                    "limit": "일반 keyword 필드에 leading wildcard(*abc*) 쿼리를 고빈도로 실행하면 전체 용어 사전을 풀스캔해 CPU 100% 장애를 유발함",
                    "diff": "오타 허용 파라미터(fuzziness + prefix_length)와 선행 와일드카드 안티패턴의 대안(wildcard 필드/ngram)을 구분합니다.",
                },
                {
                    "name": "Search Templates (Mustache) · _validate/query & Search Profiler",
                    "option": "애플리케이션 코드에서 복잡한 Query DSL JSON을 직접 조립하지 않고 서버 측 _scripts Mustache 템플릿과 _search/template을 사용해 쿼리 로직을 분리하며, 느린 쿼리는 profile: true로 샤드별 Lucene 실행 시간을 프로파일링한다",
                    "best_for": "프론트엔드 배포 없이 검색 튜닝을 반영하고, 쿼리 병목 지점(Rewrite vs Collector)을 정량 진단",
                    "constraint": "profile: true는 상세 실행 계측 오버헤드가 크므로 프로덕션 상시 요청이 아닌 디버깅/테스트 시에만 활성화해야 함",
                    "limit": "검색 로직을 클라이언트 앱에 하드코딩하고 느린 이유를 추측으로만 수정하면 재배포 비용과 잘못된 인덱스 튜닝이 반복됨",
                    "diff": "Search Template 기반 관심사 분리와 Search Profiler(profile: true)의 용도 및 상시 사용 금지 제약을 판별합니다.",
                },
            ]),
            ("Aggregations: Bucket · Metric · Pipeline & Cardinality 근사", [
                {
                    "name": "Metric & Bucket Aggregations 중첩 + size: 0 최적화",
                    "option": "집계 결과만 필요하고 개별 hit 문서는 필요 없는 대시보드 쿼리에서는 반드시 size: 0을 지정해 _source 페치 비용을 없애고, date_histogram/terms 버킷 내부에 avg·percentiles·top_hits 메트릭을 중첩해 다차원 분석을 수행한다",
                    "best_for": "수억 건의 로그에서 시간대별·서비스별 P95 응답시간 및 오류 분포를 단일 패스로 계산",
                    "constraint": "카디널리티가 높은 terms 집계(예: user_id 수백만 개)를 상위 버킷으로 두고 하위에 다른 집계를 깊게 중첩하면 메모리 Circuit Breaker가 작동함",
                    "limit": "대시보드 집계 요청에 size: 0을 빼먹으면 기본 10건의 문서 로딩과 샤드-코디네이터 간 페이로드 전송 낭비가 매번 발생함",
                    "diff": "size: 0 최적화와 Bucket/Metric 중첩 구조 및 고카디널리티 중첩 메모리 폭증 원인을 구분합니다.",
                },
                {
                    "name": "Terms Aggregation 정확도 함정 (shard_size & doc_count_error_upper_bound)",
                    "option": "분산 샤드 환경에서 terms 집계의 상위 K개 정확도를 높이려면 각 샤드가 로컬 상위 K개를 반환할 때 생기는 누락 오차를 줄이기 위해 shard_size를 size보다 충분히 크게 설정하고 doc_count_error_upper_bound를 모니터링한다",
                    "best_for": "여러 샤드에 고르게 퍼진 중간 순위 항목이 로컬 Top-N에서 탈락해 합산 순위가 왜곡되는 현상 완화",
                    "constraint": "shard_size를 과도하게 키우면 샤드-코디네이터 간 네트워크 전송량과 집계 힙 사용량이 증가하므로(기본값: size * 1.5 + 10) 균형을 맞춰야 함",
                    "limit": "샤드가 10개인 인덱스에서 terms size: 5만 설정하면 각 샤드별 순위가 달라 실제 전체 1위 항목이 누락되거나 카운트가 과소 계산될 수 있음",
                    "diff": "분산 환경 terms 집계가 근사치인 이유(로컬 Top-N 병합)와 shard_size / show_term_doc_count_error 역할을 판별합니다.",
                },
                {
                    "name": "Cardinality (HyperLogLog++) · Composite Pagination · Filter/Post_Filter 차이",
                    "option": "고유 사용자 수(UV) 집계에는 precision_threshold를 조정한 HyperLogLog++ 기반 cardinality를 사용하고, 전체 버킷을 누락 없이 페이징하려면 composite 집계를 쓰며, 검색 결과만 거르고 집계 범위는 유지하려면 post_filter를 사용한다",
                    "best_for": "메모리 폭발 없는 고유값 추정, 전체 버킷 안전한 순회, 이커머스 패싯(Facet) 카운트 유지",
                    "constraint": "post_filter는 모든 집계가 계산된 이후 최종 hits에만 적용되므로 전체 결과 자체를 줄이려는 일반 검색에는 반드시 bool.filter를 써야 함",
                    "limit": "일반 검색 필터 조건에 bool.filter 대신 post_filter를 쓰면 집계와 전체 스캔 비용을 그대로 다 치른 뒤 문서만 버려 성능이 크게 저하됨",
                    "diff": "bool.filter(쿼리+집계 모두 필터) vs aggregations.filter(특정 버킷만 필터) vs post_filter(hits만 사후 필터)의 차이를 명확히 판별합니다.",
                },
                {
                    "name": "Pipeline Aggregations (bucket_selector · derivative · moving_fn)",
                    "option": "이전 단계 버킷 집계에서 나온 결과값을 입력으로 받아 변화율(derivative), 이동 평균(moving_fn), 특정 임계값 이상 버킷만 남기는 필터링(bucket_selector), 전체 평균(avg_bucket) 같은 후처리 연산을 Elasticsearch 내부에서 직접 수행한다",
                    "best_for": "누적 카운터(네트워크 송신 바이트)의 초당 변화율 계산이나 오류율 5% 초과 시간대만 추려내기",
                    "constraint": "Pipeline 집계는 이미 메모리에 생성된 부모/형제 버킷 결과를 후처리하므로 bucket_selector 조건은 원본 문서 수 자체를 줄여주지 못함",
                    "limit": "누적(Cumulative) 메트릭 값에 단순 avg 집계를 적용해 트래픽 추세를 보면 실제 증가 속도가 아닌 누적 총량만 보게 됨",
                    "diff": "Parent vs Sibling Pipeline Aggregation(bucket_selector, derivative, serial_diff)의 동작 계층을 구분합니다.",
                },
            ]),
            ("ES|QL (Piped Query Language) & Dense Vector kNN / Hybrid Search", [
                {
                    "name": "ES|QL (FROM · WHERE · EVAL · STATS · SORT · LIMIT) 파이프형 분석 언어",
                    "option": "고정 JSON 중첩 구조의 Query DSL 대신 `FROM logs-* | WHERE status >= 500 | EVAL err_ms = duration / 1000 | STATS cnt = COUNT(*) BY service.name | SORT cnt DESC | LIMIT 10` 형태의 파이프(|) 기반 ES|QL로 필터·파생필드·집계·Enrich를 단일 실행 엔진에서 처리한다",
                    "best_for": "Kibana Discover/Lens, 보안 위협 헌팅, 다단계 데이터 변환을 직관적이고 고속(동시 실행 엔진)으로 수행",
                    "constraint": "ES|QL은 자체 벡터화된 컴퓨트 엔진을 사용하며 기존 Query DSL의 일부 특수 쿼리(예: nested/has_child 등)와 문법/지원 범위가 다를 수 있음",
                    "limit": "간단한 임시 파생 컬럼 계산(EVAL)과 동적 그룹핑을 매번 수십 줄의 Query DSL Painless 스크립트와 중첩 Aggregations로 작성하면 개발·유지보수 속도가 크게 떨어짐",
                    "diff": "JSON 선언형 Query DSL과 파이프라인 기반 통합 질의·변환·집계 언어 ES|QL(DISSECT/GROK/ENRICH/STATS 포함)의 패러다임 차이를 판별합니다.",
                },
                {
                    "name": "Dense Vector (HNSW · int8_hnsw 양자화) 및 근사 kNN 검색",
                    "option": "임베딩 벡터를 dense_vector(dims, similarity: cosine/dot_product, index_options: int8_hnsw)로 매핑하고 _search의 knn 절(k, num_candidates)을 통해 HNSW 그래프 기반 밀리초 단위 근사 최근접 이웃(ANN) 시맨틱 검색을 수행한다",
                    "best_for": "동의어·문맥 의미를 이해하는 RAG 검색, 멀티모달 유사도 검색에서 브루트포스 대비 압도적 속도 확보",
                    "constraint": "HNSW 그래프가 OS Page Cache에 적재될 수 있도록 충분한 시스템 RAM(노드 힙 외 여유 메모리)을 확보해야 하며, int8_hnsw 양자화로 메모리 75% 절감이 가능함",
                    "limit": "수천만 건 벡터에 script_score(exact kNN)를 기본 검색 경로로 쓰면 모든 세그먼트를 선형 스캔해 응답 지연이 수초 이상으로 급증함",
                    "diff": "Approximate kNN(HNSW, num_candidates 튜닝, 사전 필터링) vs Exact kNN(script_score, 소규모/재순위용) 및 int8 양자화 이점을 구분합니다.",
                },
                {
                    "name": "Hybrid Search & RRF (Reciprocal Rank Fusion) 결합 랭킹",
                    "option": "정확한 고유명사·에러코드에 강한 BM25 키워드 검색(query)과 문맥·의미 유사도에 강한 Dense Vector 검색(knn)을 동시에 실행한 뒤, 서로 다른 점수 스케일을 정규화 없이 순위 역수 기반으로 융합하는 RRF(retriever: rrf)로 최상위 결과를 산출한다",
                    "best_for": "엔터프라이즈 RAG에서 제품 모델명 정확 일치와 자연어 질문 의미 이해를 동시에 만족하는 최고 정밀도 달성",
                    "constraint": "RRF는 rank_constant(기본 60)와 rank_window_size를 조절해 상위 후보군 풀 크기를 관리해야 하며 단순 선형 가중합보다 점수 스케일 튜닝 부담이 적음",
                    "limit": "벡터 kNN 단독 검색만 쓰면 'ELK-404' 같은 고유 코드나 희귀 약어 검색에서 엉뚱한 유사 의미 문서가 상위에 올라오는 문제가 발생함",
                    "diff": "BM25 단독 vs kNN 단독 vs RRF(순위 기반 무모수 융합) 하이브리드 검색의 정밀도 보완 원리를 판별합니다.",
                },
                {
                    "name": "Semantic Text (semantic_text) & Inference API (ELSER / 외부 임베딩 통합)",
                    "option": "애플리케이션에서 직접 문서 청킹과 임베딩 API 호출을 구현하는 대신, Elasticsearch _inference 엔드포인트(ELSER 희소 벡터 또는 OpenAI/Cohere/E5 모델)와 semantic_text 필드 타입을 연동해 색인·검색 시 자동 청킹·임베딩을 위임한다",
                    "best_for": "RAG 파이프라인의 클라이언트 복잡도를 줄이고 Elasticsearch 내부에서 일관된 시맨틱 색인·쿼리 파이프라인 운영",
                    "constraint": "대규모 자체 호스팅 모델(ELSER 등)을 클러스터 내부에서 추론할 때는 전용 ML 노드의 CPU/GPU 및 메모리 자원을 별도로 산정해야 함",
                    "limit": "색인 시 사용한 임베딩 모델과 검색 시 사용한 모델이 불일치하거나 차원 수가 다르면 벡터 공간이 깨져 무의미한 결과가 반환됨",
                    "diff": "수동 dense_vector 파이프라인 vs 관리형 semantic_text + _inference API 및 희소 벡터(ELSER) 특징을 구분합니다.",
                },
            ]),
        ]),
        ("domain3", "🔄", "D3: Logstash · Beats · Elastic Agent", 25, 500, "Domain 3: Logstash, Beats, Ingest Pipelines & Elastic Agent (25%)", [
            ("Logstash 아키텍처: Input/Filter/Output · Grok vs Dissect · PQ & DLQ", [
                {
                    "name": "Logstash 3단계 파이프라인(Input → Filter → Output) & Worker/Batch 튜닝",
                    "option": "다양한 이기종 소스(Kafka, JDBC, Syslog, Beats)를 Input으로 받아 Filter에서 정규화·외부 조회(jdbc_streaming/memcached)를 거친 뒤 Elasticsearch 등 다중 Output으로 라우팅하며, pipeline.workers와 pipeline.batch.size로 처리량을 튜닝한다",
                    "best_for": "복잡한 레거시 시스템 통합, 다중 목적지 동시 분기(ES + S3 아카이브), 클러스터 외부에서의 무거운 전처리 오프로드",
                    "constraint": "Logstash 자체도 JVM 위에서 동작하므로 다수의 파이프라인 운영 시 pipelines.yml로 파이프라인을 격리(Isolated)해 단일 병목 전파를 막아야 함",
                    "limit": "단순 JSON 로그 전달이나 가벼운 필드 이름 변경까지 무조건 Logstash 중간 계층을 거치게 하면 불필요한 JVM 인프라와 네트워크 홉만 늘어남",
                    "diff": "Logstash(강력한 이기종 ETL·버퍼·다중 출력) vs Ingest Node(ES 클러스터 내 경량 JSON 변환)의 적재적소 선택 기준을 판별합니다.",
                },
                {
                    "name": "Grok (정규식 패턴 파싱) vs Dissect (고정 구분자 고속 파싱)",
                    "option": "로그 구조가 일관되고 구분자(공백, 쉼표, 대괄호)가 고정된 포맷은 정규식 엔진을 쓰지 않는 초고속 Dissect 필터로 먼저 분리하고, 형식이 불규칙하거나 선택적 필드가 많은 복잡한 로그에만 Grok 패턴(Oniguruma 정규식)을 적용한다",
                    "best_for": "초당 수십만 건 로그 파싱 환경에서 Logstash CPU 사용량을 50% 이상 절감하고 정규식 ReDoS 병목 방지",
                    "constraint": "Grok 사용 시 앵커(^)를 명시하고 지나치게 광범위한 DATA/GREEDYDATA 남용을 피하며, 실패 시 _grokparsefailure 태그 분기 처리를 해야 함",
                    "limit": "항상 고정된 포맷의 Nginx/Apache 표준 액세스 로그에 중첩된 GREEDYDATA가 포함된 Grok을 쓰면 CPU가 포화되어 백프레셔(Backpressure)가 발생함",
                    "diff": "Dissect(구분자 기반, 저CPU, 고정 패턴) vs Grok(정규식 기반, 유연성, 고CPU)의 성능·유연성 트레이드오프를 판별합니다.",
                },
                {
                    "name": "Persistent Queue (PQ) vs Dead Letter Queue (DLQ) 내구성·격리 패턴",
                    "option": "일시적인 Elasticsearch 장애나 트래픽 폭증 시 메모리 버퍼 유실을 막기 위해 디스크 기반 Persistent Queue(queue.type: persisted)를 활성화하고, 매핑 충돌(400 오류)로 영구 색인 실패한 문서는 Dead Letter Queue(dead_letter_queue.enable: true)로 격리해 재처리 파이프라인으로 복구한다",
                    "best_for": "비정상 종료 시 데이터 유실(Zero Data Loss) 방지와 독약 메시지(Poison Pill)로 인한 전체 파이프라인 정지 차단",
                    "constraint": "PQ와 DLQ는 빠른 로컬 디스크 IOPS와 max_bytes 용량 상한 관리가 필요하며, DLQ에 쌓인 이벤트는 dead_letter_queue 입력 플러그인으로 별도 정제 후 재전송해야 함",
                    "limit": "기본 In-memory Queue만 쓰면서 Logstash가 재시작되거나 ES가 400 매핑 오류를 뱉을 때 DLQ가 꺼져 있으면 장애 로그가 영구 유실되거나 무한 재시도 루프에 빠짐",
                    "diff": "PQ(일시적 백프레셔·재시작 대비 디스크 버퍼) vs DLQ(매핑 오류 등 영구 거절 문서 격리·사후 복구)의 역할을 명확히 구분합니다.",
                },
                {
                    "name": "Logstash Filter 심화 (Mutate · Date · GeoIP · KV · Split/Clone)",
                    "option": "이벤트 발생 시각을 @timestamp로 정확히 동기화하려면 date 필터(target, timezone)를 적용하고, 형 변환·필드 정리는 mutate, key=value 문자열은 kv, IP 위치 보강은 geoip 필터를 순서대로 체이닝한다",
                    "best_for": "로그 수집 시점(@timestamp)이 아닌 실제 애플리케이션 이벤트 발생 시각 기준의 정확한 시계열 정렬 보장",
                    "constraint": "원본 타임스탬프에 타임존 오프셋이 누락된 경우 date 필터에 timezone 파라미터를 명시하지 않으면 Logstash 서버 로컬 타임존으로 오해석됨",
                    "limit": "date 필터를 누락하면 로그가 지연 수집되었을 때 실제 장애 발생 시점이 아니라 Logstash가 읽은 현재 시각으로 색인되어 타임라인 분석이 왜곡됨",
                    "diff": "Logstash date 필터를 통한 @timestamp 정규화 및 mutate/kv/geoip 필터 실행 순서의 중요성을 판별합니다.",
                },
            ]),
            ("Elasticsearch Ingest Pipelines & Enrich Processor", [
                {
                    "name": "Ingest Node Pipeline 프로세서 체인 (grok · dissect · set · remove · pipeline)",
                    "option": "별도의 Logstash 서버 없이 전용 Ingest Role 노드(또는 데이터 노드)에서 색인 직전 JSON 문서를 가공하려면 _ingest/pipeline에 프로세서 체인과 on_failure 오류 핸들러(예: error-index로 라우팅)를 정의하고 _simulate API로 사전 테스트한다",
                    "best_for": "Beats/Elastic Agent가 직접 Elasticsearch로 전송하는 환경에서 운영 서버를 늘리지 않고 경량 파싱·필드 정제 수행",
                    "constraint": "Ingest Pipeline은 오직 Elasticsearch로 들어가는 JSON 문서만 처리 가능하며, Kafka/S3 등 다중 외부 출력이나 장기 디스크 큐잉은 불가능함",
                    "limit": "무거운 정규식 파싱과 대량 스크립트 처리를 별도 Ingest 전용 노드 분리 없이 Hot Data 노드에서 동시에 돌리면 검색 및 색인 지연이 발생함",
                    "diff": "Ingest Pipeline(클러스터 내장 경량 JSON 전처리, _simulate 지원)과 Logstash(외부 다중 입력/출력/큐 ETL)의 경계를 판별합니다.",
                },
                {
                    "name": "Enrich Processor & Enrich Policy (정적 마스터 데이터 룩업 조인)",
                    "option": "실시간 유입 이벤트(예: client.ip 또는 product_id)에 사내 자산 DB나 위협 인텔리전스 데이터를 조인하려면 _enrich/policy를 생성·실행(_execute)해 읽기 전용 숨김 Enrich 인덱스를 빌드한 뒤 Ingest Pipeline의 enrich 프로세서로 매칭한다",
                    "best_for": "검색 시점 Join 없이 색인 시점에 고속으로 부서명·자산 중요도·위협 태그를 로그 문서에 비정규화 병합",
                    "constraint": "원본 마스터 인덱스가 변경되어도 Enrich 인덱스에는 자동 반영되지 않으므로 주기적으로 _execute를 재실행해야 최신 상태가 유지됨",
                    "limit": "관계형 DB처럼 매번 검색 시점에 조인하려고 하거나, 원천 데이터 갱신 후 _enrich/policy/_execute를 실행하지 않으면 과거 데이터로 조인됨",
                    "diff": "Enrich Policy의 사전 인덱스 빌드(_execute) 기반 색인 시점 조인 원리와 주기적 갱신 필요성을 판별합니다.",
                },
                {
                    "name": "index.default_pipeline / final_pipeline & Bulk API 색인 최적화",
                    "option": "클라이언트가 매 요청마다 pipeline 파라미터를 지정하지 않아도 모든 문서에 자동 적용되도록 인덱스 설정에 index.default_pipeline(또는 강제 적용용 final_pipeline)을 지정하고, 전송 시에는 _bulk API를 5~15MB 단위로 묶어 전송한다",
                    "best_for": "여러 수집기에서 들어오는 데이터에 누락 없이 표준 정규화·PII 마스킹 파이프라인을 강제 적용하고 색인 TPS 극대화",
                    "constraint": "단건 문서마다 HTTP 요청을 보내거나 _bulk 배치 크기를 수백 MB로 너무 크게 잡으면 네트워크 오버헤드 또는 OOM/타임아웃이 발생함",
                    "limit": "초당 수만 건 로그를 단건 POST /_doc API로 전송하면 스레드 풀 큐(write queue)가 즉시 포화되어 429 Too Many Requests 거절이 발생함",
                    "diff": "default_pipeline vs final_pipeline(클라이언트 지정 파이프라인 이후 강제 실행) 및 _bulk API 적정 배치 크기(5~15MB) 기준을 구분합니다.",
                },
                {
                    "name": "Script Processor (Painless) vs 내장 프로세서 & on_failure 격리",
                    "option": "조건부 분기, 배열 가공, 해시 생성은 내장 프로세서(if 조건절, foreach, fingerprint)를 우선 사용해 성능을 높이고, 불가피한 커스텀 로직에만 Painless 스크립트를 제한 적용하며, 실패 대비 on_failure 블록으로 원본 보존 및 에러 태깅을 수행한다",
                    "best_for": "파이프라인 예외로 인해 전체 _bulk 배치 내 정상 문서까지 색인 거절되거나 실패 원인을 잃는 현상 방지",
                    "constraint": "Painless 스크립트 내 정규식 컴파일(regex)은 기본 제한되거나 성능에 치명적이므로 사전에 Grok/Dissect로 필드를 추출한 뒤 연산해야 함",
                    "limit": "on_failure 핸들러 없이 엄격한 date/convert 프로세서를 배치하면 형식 불량 로그 한 줄 때문에 전체 파이프라인이 중단될 수 있음",
                    "diff": "내장 프로세서 + if 조건절 우선 원칙과 on_failure 예외 핸들링(파이프라인/프로세서 레벨) 구조를 판별합니다.",
                },
            ]),
            ("Beats (Filebeat · Metricbeat) vs Elastic Agent & Fleet", [
                {
                    "name": "Elastic Agent + Fleet 중앙 집중식 관리 아키텍처",
                    "option": "수백~수천 대의 호스트에서 로그·메트릭·보안(Endpoint/OSQuery)·합성 모니터링을 단일 에이전트로 통합 수집하고 Kibana Fleet UI에서 Agent Policy를 일괄 배포·업그레이드·조회하려면 Elastic Agent와 Fleet Server를 채택한다",
                    "best_for": "대규모 서버군에서 여러 종류의 Beats 설정 파일을 Ansible 등으로 개별 배포·재시작하던 운영 복잡도 제거",
                    "constraint": "에이전트가 Kibana에서 직접 정책을 받는 것이 아니라 Fleet Server를 경유하므로 고가용성 Fleet Server 풀과 통신 경로(HTTPS 8220)를 설계해야 함",
                    "limit": "수천 대 서버에 Filebeat·Metricbeat·Auditbeat를 각각 따로 설치해 수동 YAML 편집으로 관리하면 버전 파편화와 설정 드리프트가 심각해짐",
                    "diff": "전통적 Beats(개별 데몬, 로컬 YAML 관리) vs Elastic Agent + Fleet(단일 에이전트, 중앙 UI 정책 관리, Integration 패키지)의 진화 차이를 판별합니다.",
                },
                {
                    "name": "Filebeat (Harvester · Registry · Backpressure) 경량 로그 수집",
                    "option": "컨테이너·호스트 로그 파일을 최소 메모리 풋프린트로 수집할 때 Filebeat를 배포해 파일별 Harvester와 오프셋 상태 파일(Registry)로 중복/누락 없이 추적하며, Logstash/ES가 느려지면 자동으로 읽기 속도를 늦추는 Backpressure를 활용한다",
                    "best_for": "Kubernetes DaemonSet이나 리소스가 제한된 엣지 서버에서 안정적인 로그 테일링 및 multiline(자바 스택트레이스) 병합",
                    "constraint": "자바 예외 스택트레이스처럼 여러 줄로 나뉜 로그는 Filebeat 입력 단(multiline 설정)에서 먼저 병합해야 Logstash/ES에서 줄 단위로 쪼개지지 않음",
                    "limit": "multiline 처리를 수집기(Filebeat)가 아닌 다중 워커 기반 Logstash 필터에 맡기면 각 줄이 다른 워커/스레드로 흩어져 스택트레이스가 파손됨",
                    "diff": "Filebeat의 상태 유지(Registry), Backpressure 내장 특성, 그리고 Multiline은 반드시 입력/수집 단에서 처리해야 하는 이유를 판별합니다.",
                },
                {
                    "name": "Beats Modules / Elastic Integrations (대시보드·Ingest Pipeline 원클릭 패키지)",
                    "option": "Nginx, PostgreSQL, AWS CloudTrail, Kubernetes 같은 표준 기술 스택을 연동할 때는 직접 Grok과 대시보드를 바닥부터 짜지 않고 검증된 Elastic Integration(또는 Beats Module)을 설치해 ECS 호환 Ingest Pipeline과 사전 구축 대시보드를 즉시 활용한다",
                    "best_for": "표준 인프라/SaaS 로그 온보딩 기간을 수주에서 수십 분으로 단축하고 공식 ECS 필드 정합성 자동 보장",
                    "constraint": "커스텀 사내 앱 포맷을 추가할 때는 기본 Integration 파이프라인을 직접 수정하지 말고 @custom 파이프라인 훅을 사용해 업그레이드 덮어쓰기를 방지해야 함",
                    "limit": "관리형 Integration 자산 파일을 직접 편집해 커스터마이징하면 다음 버전 Integration 업그레이드 시 변경사항이 전부 초기화됨",
                    "diff": "Elastic Integration의 즉시성 및 업그레이드 안전 커스터마이징 패턴(@custom pipeline)을 구분합니다.",
                },
                {
                    "name": "Kafka / Redis 중간 버퍼 계층 도입 기준 (Decoupled Ingestion)",
                    "option": "초당 수십만 건의 급격한 트래픽 스파이크가 발생하거나 Elasticsearch 클러스터 점검 중에도 수집기가 멈추지 않고 장기 버퍼링되어야 하는 대규모 환경에서는 Beats/Agent → Kafka → Logstash → Elasticsearch 구조로 수집과 색인을 분리한다",
                    "best_for": "대규모 장애 격리, 다중 소비자(보안팀 SIEM + 데이터 레이크 + 운영 모니터링) 팬아웃, 수 시간 단위 디스크 버퍼링",
                    "constraint": "Kafka 클러스터 운영 비용과 엔드투엔드 지연시간(수십 ms~초)이 추가되므로 중소규모 일반 환경에는 과잉 아키텍처가 될 수 있음",
                    "limit": "일일 수 GB 수준의 소규모 클러스터에 무조건 Kafka + Zookeeper/KRaft + Logstash 클러스터를 끼워 넣으면 운영 인력과 비용만 낭비됨",
                    "diff": "직접 수집(Agent→ES) vs 버퍼링(Agent→Kafka→Logstash→ES) 아키텍처의 스케일 및 운영 복잡도 분기점을 판별합니다.",
                },
            ]),
            ("ECS (Elastic Common Schema) & 데이터 모델링 표준", [
                {
                    "name": "ECS (Elastic Common Schema) 필드 표준화 · 상관관계 분석(Correlation)",
                    "option": "방화벽, 웹서버, 애플리케이션, 인증 서버 로그마다 다르게 쓰던 IP·사용자·에러 필드를 ECS 표준 필드(source.ip, destination.ip, user.name, event.outcome, service.name)로 정규화해 단일 쿼리·대시보드·SIEM 규칙이 모든 데이터 소스를 횡단 검색하게 만든다",
                    "best_for": "이기종 보안·인프라·APM 데이터를 Cross-Index 검색, Lens 대시보드, Elastic Security 탐지 규칙에서 통합 활용",
                    "constraint": "ECS 표준에 없는 사내 고유 비즈니스 필드는 기존 표준 필드와 충돌하지 않도록 별도 네임스페이스(예: labels.*, custom.*) 아래에 배치해야 함",
                    "limit": "팀마다 src_ip, clientIP, remote_addr처럼 제각각 필드명을 유지하면 통합 보안 탐지 규칙과 공용 대시보드가 작동하지 않음",
                    "diff": "ECS 도입의 핵심 목적(이기종 데이터 간 단일 스키마 상관관계 분석 및 SIEM/Observability 앱 호환성)을 구분합니다.",
                },
                {
                    "name": "ECS Core Fields (@timestamp · event.* · host.* · log.level) & 데이터 타입 일치",
                    "option": "시계열 기준 @timestamp(date), 이벤트 분류 event.category/action/outcome(keyword), 네트워크 정보 source.ip/port(ip/long), 추적 ID trace.id(keyword) 등 ECS 규격의 정확한 데이터 타입을 매핑 템플릿으로 강제한다",
                    "best_for": "CIDR 서브넷 검색(10.0.0.0/8 on ip type), 수치 범위 비교, 분산 트레이스-로그 자동 연결(Logs-to-Traces Correlation) 구현",
                    "constraint": "IP 주소를 ip 타입 대신 text/keyword로 매핑하면 CIDR 범위 쿼리나 지리적 정렬 기능이 작동하지 않음",
                    "limit": "컨테이너 로그와 APM 트레이스에 동일한 trace.id / transaction.id ECS 필드를 넣지 않으면 Kibana Observability에서 클릭 한 번으로 연관 로그를 추적할 수 없음",
                    "diff": "ECS 특수 타입(ip CIDR 지원, keyword vs text)과 APM-로그 연동 키(trace.id, service.name) 설계를 판별합니다.",
                },
                {
                    "name": "Nested vs Object vs Flattened vs Join(Parent-Child) 관계형 모델링",
                    "option": "기본은 비정규화(Denormalization)와 object 타입(배열 내 요소 간 관계 무시)을 사용하되, 배열 안의 개별 객체 속성 쌍(예: name='Kim' AND role='Admin')을 정확히 묶어 검색해야 하면 nested 타입을, 다수 미정의 키는 flattened를 선택한다",
                    "best_for": "Lucene 평탄화(Flattening)로 인한 배열 요소 간 크로스 매칭 오탐을 막고 검색 성능을 최적 유지",
                    "constraint": "nested 문서는 내부적으로 별도 숨김 Lucene 문서를 생성하고 join(parent-child)은 검색 시 메모리/성능 비용이 크므로 1:N 규모가 거대하거나 자식만 빈번히 갱신될 때만 제한적으로 사용함",
                    "limit": "배열 필드에 기본 object 타입을 쓴 채 must(user.first='Alice', user.last='Smith')를 검색하면 Alice Johnson과 Bob Smith가 함께 들어있는 문서가 잘못 매칭됨",
                    "diff": "object(평탄화 크로스매칭) vs nested(배열 독립 문서, nested 쿼리 필수) vs join(부모-자식 독립 갱신) vs flattened(매핑 폭발 방지)의 4대 모델링 패턴을 구분합니다.",
                },
                {
                    "name": "Runtime Fields (Schema-on-Read) vs Indexed Fields (Schema-on-Write)",
                    "option": "대부분의 고빈도 검색·집계 필드는 색인 시점에 매핑하는 Indexed Fields(Schema-on-Write)로 저장해 밀리초 응답을 확보하고, 테스트 단계의 신규 파생 필드나 극히 드물게 조회하는 임시 분석 필드만 저장 비용 없이 쿼리 시 계산하는 Runtime Fields(Schema-on-Read)로 정의한다",
                    "best_for": "과거 데이터를 즉시 Reindex하지 않고도 Kibana Discover/Lens에서 새로운 파싱 필드를 즉시 검증 후 정식 인덱싱으로 승격",
                    "constraint": "Runtime Fields는 검색 시 _source를 읽어 동적으로 연산하므로 대량 데이터 집계나 고트래픽 대시보드에 남용하면 CPU와 응답 지연이 급증함",
                    "limit": "수억 건 문서의 핵심 대시보드 필터를 Runtime Field로만 구현해 상시 조회하면 매 쿼리마다 풀스캔에 가까운 Painless 실행 비용이 발생함",
                    "diff": "Schema-on-Write(고성능, 디스크 점유) vs Runtime Fields(유연성, 재색인 불필요, 저성능)의 하이브리드 활용 전략을 판별합니다.",
                },
            ]),
        ]),
        ("domain4", "📊", "D4: Kibana · 클러스터 운영 · 보안", 25, 500, "Domain 4: Kibana, Cluster Operations & Security (25%)", [
            ("Kibana: Data Views · Lens · Dashboards · Alerting & APM", [
                {
                    "name": "Kibana Data Views (구 Index Patterns) & Spaces 기반 멀티테넌트 분리",
                    "option": "Kibana에서 여러 인덱스/Data Stream(예: logs-*, metrics-*)을 묶어 시간 필드(@timestamp) 기준으로 탐색하는 Data View를 구성하고, 부서·고객사별로 접근 가능한 대시보드·시각화·Data View·Alert 규칙을 논리적으로 격리하려면 Kibana Spaces를 분리한다",
                    "best_for": "동일 Elasticsearch 클러스터를 공유하는 개발팀·보안팀·경영진에게 깔끔하게 분리된 UI 작업 공간 제공",
                    "constraint": "Kibana Spaces는 UI 자산 격리 기능이지 실제 데이터 보안 경계가 아니므로, 반드시 Elasticsearch RBAC 인덱스 권한(DLS/FLS)을 함께 부여해야 데이터 유출을 막을 수 있음",
                    "limit": "Kibana Space만 분리하고 사용자 역할에 'logs-*' 전체 읽기 권한을 주면 사용자가 직접 Dev Tools Console에서 타 부서 인덱스를 조회할 수 있음",
                    "diff": "Data View(다중 인덱스 통합 뷰) 및 Kibana Spaces(UI/Saved Object 격리, RBAC와 병행 필수)의 보안 경계를 구분합니다.",
                },
                {
                    "name": "Kibana Lens (Formula · Layers · Drilldowns) & Controls 대시보드 최적화",
                    "option": "별도 Vega 코딩 없이 드래그앤드롭으로 시계열·비율·히트맵을 조합하고, 비율 계산(예: count(kql='status>=500') / count())은 Lens Formula로 구현하며, 대시보드 간 문맥을 유지해 상세 화면으로 넘기려면 Dashboard Drilldown과 Controls를 연결한다",
                    "best_for": "비전문가도 신속하게 고품질 인터랙티브 관측성·비즈니스 대시보드를 제작하고 원인 상세 대시보드로 원클릭 이동",
                    "constraint": "하나의 대시보드에 수십 개 이상의 무거운 패널과 5초 단위 자동 새로고침을 걸면 클러스터 검색 스레드 풀(search queue)을 고갈시킬 수 있음",
                    "limit": "비율 지표나 두 기간 비교(Time Shift)를 위해 매번 복잡한 TSVB나 외부 스크립트를 짜는 것보다 Lens 내장 Formula와 Time Shift 기능을 쓰는 것이 유지보수에 유리함",
                    "diff": "Kibana Lens Formula/Time Shift/Drilldown의 실무 활용과 과도한 대시보드 패널·새로고침 주기 안티패턴을 판별합니다.",
                },
                {
                    "name": "Kibana Alerting (Rules · Connectors · Suppression/Throttling)",
                    "option": "로그 임계치(Log Threshold), 메트릭 임계치, Elasticsearch Query 기반 Rule을 정의해 Slack·PagerDuty·Webhook Connector로 경보를 발송하고, 장애 지속 중 경보 폭풍(Alert Storm)을 막기 위해 Action Frequency(Notify on status change / Throttle)를 설정한다",
                    "best_for": "SLA 위반과 보안 이상 징후를 실시간 감지해 담당 채널로 자동 전파하면서 피로도 최소화",
                    "constraint": "Kibana Alerting 규칙 실행 및 암호화된 Connector 자격증명(API Token) 보관을 위해 kibana.yml에 xpack.encryptedSavedObjects.encryptionKey가 클러스터 내 모든 Kibana 인스턴스에 동일하게 설정되어야 함",
                    "limit": "다중 Kibana 인스턴스 구성에서 encryptedSavedObjects.encryptionKey를 설정하지 않거나 다르게 두면 재시작 시 Alerting과 Fleet 커넥터가 모두 비활성화됨",
                    "diff": "Kibana Alerting Rule/Connector 구조와 다중 노드 환경의 encryptionKey 필수 요건 및 경보 스로틀링 설정을 판별합니다.",
                },
                {
                    "name": "Elastic APM & OpenTelemetry (분산 트레이싱 · Service Map · Tail-based Sampling)",
                    "option": "마이크로서비스 간 호출 병목과 DB 쿼리 지연을 추적하기 위해 OTel SDK 또는 Elastic APM Agent를 적용해 APM Server(Elastic Agent Integration)로 수집하고, 오류 트레이스·느린 요청을 우선 보존하려면 Tail-based Sampling을 구성한다",
                    "best_for": "프론트엔드부터 백엔드·DB까지 단일 trace.id로 지연 구간과 예외 스택트레이스를 시각적으로 특정",
                    "constraint": "Tail-based Sampling은 전체 트레이스가 끝날 때까지 메모리에 스팬을 모아야 하므로 동일한 trace.id가 같은 APM/Collector 노드로 라우팅되도록 로드밸런싱(Trace ID 해싱)해야 함",
                    "limit": "대규모 트래픽에서 Head-based 100% 수집을 켜두면 정상 요청 저장 비용이 폭증하고, 반대로 단순 1% 랜덤 Head Sampling을 쓰면 정작 중요한 간헐적 500 오류 트레이스를 놓칠 수 있음",
                    "diff": "Head-based vs Tail-based Sampling(오류/고지연 우선 보존, 상태 저장 Collector 필요) 및 OTel 네이티브 연동을 구분합니다.",
                },
            ]),
            ("Cluster Sizing · Node Roles · JVM Heap · Circuit Breaker", [
                {
                    "name": "전용 Node Roles 분리 (Master-eligible · Data Tiers · Ingest · Coordinating)",
                    "option": "프로덕션 클러스터에서는 클러스터 상태 관리·샤드 할당을 책임지는 전용 Master-eligible 노드(홀수 개: 3대 권장)를 무거운 색인·검색 부하를 받는 Data 노드(hot/warm/cold/frozen) 및 Ingest 노드와 엄격히 분리한다",
                    "best_for": "대량 검색이나 GC 멈춤(Stop-the-World)이 발생해도 Master 노드가 응답을 잃지 않아 클러스터 안정성 보장",
                    "constraint": "단일 노드 장애 시에도 과반수 정족수(Quorum = floor(N/2) + 1)를 유지하려면 Master-eligible 노드는 2대가 아닌 최소 3대로 구성해야 함",
                    "limit": "Master-eligible 노드를 2대로 구성하면 1대 장애 시 과반수(2/2)가 깨져 클러스터 전체가 쓰기/상태 변경 불능(Master Not Discovered) 상태에 빠짐",
                    "diff": "전용 Master 노드 홀수(3대) 정족수 원리와 Data/Ingest/Coordinating 역할 분리의 장애 격리 효과를 판별합니다.",
                },
                {
                    "name": "JVM Heap 사이징 (RAM 50% 이하 & 32GB Compressed OOPs 상한)",
                    "option": "Elasticsearch 노드의 JVM Heap(-Xms, -Xmx 동일 설정)은 물리 RAM의 50%를 넘지 않게 설정해 나머지 메모리를 Lucene FST/Doc Values용 OS Page Cache로 남기며, 단일 노드 힙 크기는 32GB 미만(보통 30~31GB)으로 제한해 Compressed OOPs(압축 객체 포인터) 효율을 유지한다",
                    "best_for": "OS 파일시스템 캐시를 극대화해 검색 디스크 I/O를 줄이면서 거대한 JVM GC 일시 정지(GC Pause) 방지",
                    "constraint": "서버 RAM이 128GB나 256GB로 매우 크더라도 단일 ES 노드의 힙을 64GB로 올리지 말고, 물리 서버 한 대에 31GB 힙 노드 여러 개를 띄우거나 64GB RAM 노드로 수평 스케일 아웃해야 함",
                    "limit": "힙을 32GB~48GB 애매한 구간으로 설정하면 64비트 포인터 비압축으로 인해 오히려 30GB 힙보다 저장 가능한 객체 수가 줄어드는 역전 현상이 발생함",
                    "diff": "RAM 50% 규칙(OS Page Cache 확보)과 32GB 경계선(Compressed OOPs 손실 구간)이라는 핵심 사이징 공식을 판별합니다.",
                },
                {
                    "name": "Circuit Breakers (parent/fielddata/request) & Disk Watermarks (85% · 90% · 95%)",
                    "option": "노드 OOM 크래시를 막기 위해 요청 시점에 힙 사용량을 선제 차단하는 Real Memory Circuit Breaker(indices.breaker.total.limit, 기본 95%)를 신뢰하고, 디스크 85%(Low: 신규 샤드 할당 중단)·90%(High: 샤드 이주 시작)·95%(Flood Stage: 모든 인덱스 read_only_allow_delete 강제 전환) 임계치를 모니터링한다",
                    "best_for": "단 하나의 악성 쿼리나 디스크 포화로 인해 데이터 노드가 통째로 다운되거나 파일시스템이 손상되는 사태 방어",
                    "constraint": "Flood Stage(95%) 발동으로 인덱스가 read_only_allow_delete로 잠겼다면 디스크를 확보한 뒤에도 수동(또는 자동 해제 임계치 복구 확인)으로 블록이 풀렸는지 점검해야 함",
                    "limit": "디스크 95% 경고 발생 시 원인을 해결하지 않고 임계치만 99%로 높이면 결국 디스크 100% 도달 시 Lucene 세그먼트 커밋 실패로 데이터가 손상됨",
                    "diff": "3단계 Disk Watermark(85% Low / 90% High / 95% Flood Stage) 동작과 Circuit Breaker의 OOM 방어 메커니즘을 판별합니다.",
                },
                {
                    "name": "Cluster Coordination · Split-Brain 방지 & Swapping 비활성화(bootstrap.memory_lock)",
                    "option": "Elasticsearch 7+/8+의 내장 Voting Configuration(과반수 정족수 기반 자동 관리)을 유지해 Split-Brain(이중 마스터)을 원천 차단하고, 운영체제가 JVM 힙 메모리를 디스크 스왑 영역으로 내리지 않도록 swapoff 또는 bootstrap.memory_lock: true를 적용한다",
                    "best_for": "네트워크 파티션 시 데이터 정합성 분열을 막고 스왑 I/O로 인한 수십 초 GC 타임아웃 및 노드 이탈 방지",
                    "constraint": "bootstrap.memory_lock: true 설정 시 OS의 memlock ulimit(infinity)과 LimitMEMLOCK systemd 설정이 동반되지 않으면 노드 기동이 실패함",
                    "limit": "네트워크 분리 시 수동으로 voting_config_exclusions를 무분별하게 쓰거나 구형 환경처럼 정족수 규칙을 무시하면 두 개의 독립 클러스터가 서로 다른 데이터를 기록하는 Split-Brain이 발생함",
                    "diff": "과반수 정족수 기반 Split-Brain 방어 원리와 JVM 스왑 방지(memory_lock + ulimit) 필수 구성을 구분합니다.",
                },
            ]),
            ("고가용성 · Snapshot & Restore · CCR · 클러스터 진단", [
                {
                    "name": "Cluster Health (Green/Yellow/Red) RCA & Unassigned Shards 복구(_cluster/allocation/explain)",
                    "option": "클러스터 상태가 Yellow(일부 Replica 미할당)나 Red(Primary Shard 유실)로 변하면 즉시 `_cluster/allocation/explain` API를 호출해 샤드가 배치되지 못한 정확한 사유(디스크 Watermark 초과, awareness 속성 충돌, max_retry_count 초과)를 진단한다",
                    "best_for": "샤드 미할당 장애 발생 시 추측성 노드 재시작 대신 정확한 근거 기반 복구 실행",
                    "constraint": "노드 수보다 Replica 수가 많거나(예: 1노드 환경에 number_of_replicas: 1) 동일 노드에 Primary와 Replica를 같이 둘 수 없어 항상 Yellow가 유지되는 경우 설정을 조정해야 함",
                    "limit": "Red 상태에서 원인(디스크 고갈·스토리지 분리) 파악 없이 reroute?retry_failed를 반복하거나 무조건 빈 인덱스를 삭제하면 정상 복구 가능했던 Primary 데이터가 영구 소실됨",
                    "diff": "Green/Yellow/Red의 정확한 의미(Primary vs Replica 할당)와 _cluster/allocation/explain 진단 순서를 판별합니다.",
                },
                {
                    "name": "Snapshot & Restore (증분 백업) + SLM (Snapshot Lifecycle Management)",
                    "option": "클러스터 백업은 파일시스템 복사가 아닌 공식 `_snapshot` API(S3/GCS/Azure/공유 NFS 저장소)를 통해 세그먼트 단위 증분(Incremental) 스냅샷을 뜨고, SLM 정책으로 스케줄링 및 오래된 스냅샷 자동 삭제(expire)를 자동화한다",
                    "best_for": "RPO/RTO 목표에 맞는 안전한 클러스터 단위·인덱스 단위 백업 및 타 클러스터 마이그레이션·오작동 복구",
                    "constraint": "단순 Replica Shard는 노드 하드웨어 장애 대비 HA 기능이지 실수로 인한 DELETE index나 데이터 변조로부터 보호하는 백업이 아님",
                    "limit": "데이터 디렉터리(/var/lib/elasticsearch)를 OS tar/rsync로 실행 중인 상태에서 직접 복사해 백업하면 Lucene 세그먼트 불일치로 복구 시 인덱스가 깨짐",
                    "diff": "Replica(고가용성, 삭제·변조 전파) vs Snapshot(시점 복구 백업, 증분 세그먼트 저장) 및 파일 복사 백업 금지를 판별합니다.",
                },
                {
                    "name": "Shard Allocation Awareness (AZ 장애 격리) & Rolling Restart 절차",
                    "option": "멀티 가용영역(AZ) 클러스터에서는 `cluster.routing.allocation.awareness.attributes: zone`을 설정해 Primary와 Replica가 서로 다른 물리 AZ에 분산되도록 강제하고, 패치 시에는 샤드 재할당 일시 중지(primaries) → flushed sync → 노드 재시작 → 할당 복원 순으로 Rolling Restart를 수행한다",
                    "best_for": "단일 AZ 전체 정전 시에도 데이터 손실 없이 서비스 유지 및 패치 중 불필요한 대규모 Replica 복제 트래픽 억제",
                    "constraint": "Rolling Restart 중 `cluster.routing.allocation.enable: primaries` 설정을 복구(all)하는 것을 잊으면 클러스터가 영구 Yellow 상태에 머무름",
                    "limit": "노드 재시작 전에 샤드 재할당을 일시 중지하지 않으면 10초 만에 재시작할 노드 때문에 클러스터가 수백 GB 데이터를 다른 노드로 재복제하느라 네트워크가 마비됨",
                    "diff": "AZ 단위 Allocation Awareness(forced_awareness 포함)와 무중단 Rolling Restart 시 allocation.enable 제어 절차를 구분합니다.",
                },
                {
                    "name": "CCR (Cross-Cluster Replication) vs CCS (Cross-Cluster Search)",
                    "option": "리전 간 재해복구(DR)와 로컬 읽기 지연 최소화를 위해 Leader 클러스터 데이터를 Follower 클러스터로 비동기 연속 복제할 때는 CCR(Cross-Cluster Replication)을 사용하고, 데이터를 복제하지 않고 중앙 클러스터에서 원격 여러 클러스터를 실시간 연합 조회할 때는 CCS(Cross-Cluster Search)를 구성한다",
                    "best_for": "글로벌 멀티 리전 데이터 주권 준수(CCS 연합 검색) 및 액티브-패시브 DR 클러스터 구축(CCR)",
                    "constraint": "CCR Follower 인덱스는 읽기 전용이며 Leader가 삭제되거나 장애가 나면 명시적 Unfollow/Promote 절차를 통해 쓰기 가능한 독립 인덱스로 승격해야 함",
                    "limit": "단순 중앙 통합 대시보드 조회가 목적인데 모든 지사 데이터를 본사로 CCR 전량 복제하면 스토리지와 네트워크 Egress 비용이 2배로 증가함",
                    "diff": "CCR(비동기 데이터 복제, DR/로컬 읽기용, 유료 엔터프라이즈 기능) vs CCS(원격 실시간 연합 검색, 복제 비용 0)의 아키텍처 차이를 구분합니다.",
                },
            ]),
            ("Elastic Security: TLS · RBAC · DLS/FLS · SSO & SIEM", [
                {
                    "name": "이중 계층 TLS 암호화 (Transport Layer mTLS vs HTTP Layer HTTPS)",
                    "option": "노드 간 내부 통신(9300번 포트, Transport Layer)에는 상호 인증서 검증(mTLS, verification_mode: full/certificate)을 필수로 적용하고, 클라이언트·Kibana·Logstash가 접속하는 REST API 계층(9200번 포트, HTTP Layer)에는 별도의 TLS 인증서와 HTTPS를 구성한다",
                    "best_for": "클러스터 내부 노드 사칭(Rogue Node Join) 차단 및 전송 중 모든 페이로드·자격증명 도청 방어",
                    "constraint": "Transport TLS가 꺼져 있거나 검증이 누락된 클러스터는 프로덕션 보안 규칙상 기동 자체가 차단되거나 심각한 취약점에 노출됨",
                    "limit": "9200번 HTTP 포트만 TLS로 감싸고 9300번 Transport 계층을 평문으로 두면 내부망에 침투한 공격자가 가짜 노드를 클러스터에 조인시켜 모든 샤드 데이터를 복제해 갈 수 있음",
                    "diff": "Transport TLS(9300, 노드 간 mTLS 필수) vs HTTP TLS(9200, 클라이언트-클러스터 HTTPS)의 역할과 보안 위협 차이를 판별합니다.",
                },
                {
                    "name": "RBAC · Document-Level Security (DLS) · Field-Level Security (FLS)",
                    "option": "Role에 인덱스 권한(read, write, manage)을 최소 권한으로 부여하고, 동일 인덱스 내에서도 특정 부서/테넌트 행만 보이게 제한하려면 DLS(Query DSL 조건)를, 주민번호·급여 같은 민감 열을 숨기려면 FLS(grant/except 필드 목록)를 적용한다",
                    "best_for": "멀티테넌트 로그 플랫폼이나 HR/금융 통합 인덱스에서 물리 인덱스 분할 없이 정밀한 행·열 단위 접근 통제 구현",
                    "constraint": "DLS/FLS는 검색 시 매 문서·필드 필터링 오버헤드가 동반되며, 서비스 계정이나 애플리케이션 인증에는 개인 비밀번호 대신 스코프가 제한된 API Key를 발급해야 함",
                    "limit": "모든 마이크로서비스와 팀에게 superuser 내장 역할이나 `*` 인덱스 권한을 공유 계정으로 발급하면 단일 키 유출 시 전체 클러스터 데이터 삭제 및 변조로 이어짐",
                    "diff": "인덱스 수준 RBAC vs 행 단위 DLS vs 열 단위 FLS 및 API Key 최소 권한 설계 원칙을 구분합니다.",
                },
                {
                    "name": "엔터프라이즈 SSO 페더레이션 (SAML · OIDC · PKI · LDAP) & Realm 우선순위",
                    "option": "중앙 IdP(Okta, Entra ID, Keycloak)와 연동해 직원 퇴사 시 즉시 Kibana 접근을 회수하려면 SAML 2.0 또는 OIDC Realm을 구성하고, 내장 계정(native/file)과 함께 elasticsearch.yml의 authc.realms order 순서에 따라 인증 체인을 운영한다",
                    "best_for": "개별 비밀번호 관리 부담 제거, MFA 강제 및 엔터프라이즈 ID 수명주기 자동 동기화",
                    "constraint": "IdP 장애 시 관리자 비상 접속 경로를 유지하려면 order 순서에서 최소 권한의 비상용 native/file 계정을 안전하게 분리 보존해야 함",
                    "limit": "모든 직원을 수동 native 로컬 계정으로 생성해 운영하면 퇴사자 계정 회수 누락으로 인해 감사(Audit) 결함이 발생함",
                    "diff": "SAML/OIDC 기반 중앙 SSO 페더레이션과 Realm order 체인 및 Role Mapping(IdP 그룹 → ES Role) 구조를 판별합니다.",
                },
                {
                    "name": "Elastic Security SIEM (Detection Rules · EQL 시퀀스 상관탐지 · Audit Logging)",
                    "option": "Elastic Agent와 ECS 로그를 기반으로 KQL/Threshold/Machine Learning 이상 탐지 규칙과 다단계 공격 흐름('프로세스 생성 → 권한 상승 → 외부 C2 연결')을 탐지하는 EQL(Event Query Language) 시퀀스 규칙을 SIEM에서 실행하고, 감사 추적용 Audit Logging을 활성화한다",
                    "best_for": "단일 이벤트로는 정상처럼 보이는 APT 다단계 침해 사고를 시간 순서 상관분석으로 조기 차단",
                    "constraint": "EQL의 `sequence by host.id with maxspan=5m` 구문이 정상 동작하려면 연관 이벤트들이 공통 조인 키와 ECS event.category 구조를 갖추어야 함",
                    "limit": "단순 단일 키워드('failed login') KQL 알람만 운영하면 정상 오탐(False Positive)에 묻혀 실제 연쇄 침투 시퀀스를 놓치기 쉬움",
                    "diff": "단일 이벤트 KQL 필터 vs 시간 순서·상관키 기반 EQL 시퀀스 탐지 및 클러스터 Audit Logging(접근·권한 변경 감사)의 역할을 구분합니다.",
                },
            ]),
        ]),
    ],
    "overview_md": "# Elastic Stack (ELK: Elasticsearch · Logstash · Kibana) 종합 학습 가이드\n",
    "domain_mds": {
        "domain1": "# Domain 1: Elasticsearch 코어 · 인덱싱 (25%)\n",
        "domain2": "# Domain 2: 검색 DSL · 집계 · Vector/ES|QL (25%)\n",
        "domain3": "# Domain 3: Logstash · Beats · Elastic Agent (25%)\n",
        "domain4": "# Domain 4: Kibana · 클러스터 운영 · 보안 (25%)\n",
    },
    "glossary_md": "# 📖 Elastic Stack (ELK) 대백과 용어사전\n",
}


def main():
    repo = "/Users/sungkyu/Study/study"
    content_dir = os.path.join(repo, ELASTIC_ELK_CFG["slug"], "content")
    if os.path.isdir(content_dir):
        ov = os.path.join(content_dir, "overview.md")
        if os.path.exists(ov) and os.path.getsize(ov) > len(ELASTIC_ELK_CFG["overview_md"]):
            ELASTIC_ELK_CFG["overview_md"] = open(ov, encoding="utf-8").read()
        gl = os.path.join(content_dir, "glossary.md")
        if os.path.exists(gl) and os.path.getsize(gl) > len(ELASTIC_ELK_CFG["glossary_md"]):
            ELASTIC_ELK_CFG["glossary_md"] = open(gl, encoding="utf-8").read()
        for dk in list(ELASTIC_ELK_CFG["domain_mds"].keys()):
            dp = os.path.join(content_dir, f"{dk}.md")
            if os.path.exists(dp) and os.path.getsize(dp) > len(ELASTIC_ELK_CFG["domain_mds"][dk]):
                ELASTIC_ELK_CFG["domain_mds"][dk] = open(dp, encoding="utf-8").read()

    build_complete_track(ELASTIC_ELK_CFG)
    # Sync UX & CBT fixes from pmp/ and sap/
    track_root = os.path.join(repo, ELASTIC_ELK_CFG["slug"])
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
