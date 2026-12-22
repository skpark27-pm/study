# Elastic Stack (ELK: Elasticsearch · Logstash · Kibana) 종합 학습 가이드

**Elastic Stack(구 ELK Stack)**은 분산 검색 및 분석 엔진인 **Elasticsearch**, 데이터 수집·변환 ETL 파이프라인인 **Logstash**, 경량 수집기 **Beats / Elastic Agent(Fleet)**, 그리고 시각화·관측성·보안 워크스페이스인 **Kibana**가 유기적으로 결합된 엔터프라이즈 검색·로그·Observability·SIEM 통합 플랫폼입니다. 본 가이드는 **Elastic Certified Engineer** 실무·시험 기준을 바탕으로, 내부 루씬(Lucene) 저장 구조부터 고성능 Query DSL / ES|QL / Hybrid Vector 검색, 대규모 수집 파이프라인, 그리고 프로덕션 클러스터 사이징·고가용성·보안 운영까지 전 영역을 체계적으로 정리합니다.

> **핵심 포인트:** Elastic Stack 엔지니어링의 성패는 단순히 API 문법을 암기하는 데 있지 않습니다. **Inverted Index와 Doc Values의 메모리 모델**, **샤드 수와 JVM Heap(32GB 상한)의 사이징 공식**, **Query Context와 Filter Context의 캐시 분리**, 그리고 **Data Stream + ILM 계층화를 통한 TCO 최적화**를 하나로 연결해 설계할 수 있어야 합니다.

---

## 1. Elastic Certified Engineer 시험 및 실무 역량 개요

Elastic 공식 엔지니어 인증 시험과 실제 대규모 프로덕션 운영에서는 단편적인 암기보다 **클러스터를 직접 설계하고 트러블슈팅하며 최적의 API/설정을 도출하는 실전 판단력**을 요구합니다.

| 평가 영역 | 핵심 세부 내용 | 실무 및 시험 출제 시사점 |
| :--- | :--- | :--- |
| **자격 및 트랙 기준** | Elastic Certified Engineer / Elastic Stack 8.x+ 아키텍처 | 실전 시나리오 기반 데이터 모델링·쿼리·클러스터 진단 중심 |
| **문항 및 모의고사 기준** | 60문항 / 120분 · **합격 기준 70% 이상** (본 포털 2,000문항 풀) | 유사 기술군(예: Grok vs Dissect, CCR vs CCS) 트레이드오프 판별 필수 |
| **클러스터 핵심 철학** | 분산 무중단 아키텍처 + Near Real-Time(NRT) 검색 | Primary/Replica 라우팅, Quorum(정족수), Circuit Breaker 이해 |
| **데이터 수명주기 전략** | Data Streams + ILM (Hot → Warm → Cold → Frozen → Delete) | 일일 고정 인덱스 안티패턴 제거 및 Searchable Snapshots 활용 |
| **최신 질의 패러다임** | Query DSL + Aggregations + **ES\|QL** + **Dense Vector kNN / RRF** | 키워드(BM25)와 시맨틱(HNSW)을 결합한 하이브리드 RAG 검색 설계 |
| **보안 기본 원칙** | Security by Default (Transport mTLS · HTTP HTTPS · RBAC) | Elastic 8.x부터 기본 보안 활성화; DLS/FLS 및 API Key 최소 권한 |

> **시험 함정:** 관계형 데이터베이스(RDBMS) 습관 그대로 Elasticsearch를 설계하면 거의 모든 시나리오에서 오답에 빠집니다. 예를 들어 **"검색 시점에 여러 인덱스를 JOIN"**, **"하루 50MB 로그에 매일 새 인덱스 5개 샤드 할당"**, **"정확한 상태코드 필터를 `bool.must`에 넣어 스코어링"**하는 패턴은 전부 대표적인 안티패턴입니다.

---

## 2. ELK 4대 핵심 컴포넌트 역할과 아키텍처 흐름

Elastic Stack은 데이터를 **수집(Collect) → 가공(Transform) → 색인·저장(Store & Index) → 검색·분석·시각화(Search & Act)**하는 4단계 파이프라인으로 동작합니다.

| 계층 | 핵심 도구 | 주요 역할 및 강점 | 언제 선택하고 언제 피해야 하는가? |
| :--- | :--- | :--- | :--- |
| **1. 수집 (Shippers)** | **Beats (Filebeat/Metricbeat)** · **Elastic Agent (Fleet)** | 호스트·컨테이너에서 최소 리소스로 로그·메트릭·보안 이벤트 수집, Backpressure 및 Registry 상태 관리 | 수백~수천 대 노드의 중앙 관리 및 통합 수집에는 **Elastic Agent + Fleet**이 표준; 초경량 단일 파일 테일링에는 Filebeat 유효 |
| **2. 변환 (ETL & Enrich)** | **Logstash** · **Ingest Node Pipeline** | 이기종 소스(Kafka, JDBC, Syslog) 통합, Grok/Dissect 파싱, PII 마스킹, Enrich 조인, 다중 목적지 출력 | 다중 입력·외부 DB 조회·Persistent Queue/DLQ가 필요하면 **Logstash**, 단순 JSON 전처리는 ES 내장 **Ingest Pipeline** 우선 |
| **3. 검색/저장 (Core)** | **Elasticsearch (Lucene)** | 분산 역색인(Inverted Index), Doc Values 열 저장소, 분산 집계, HNSW 벡터 인덱스, ILM 수명주기 관리 | 전문 검색·로그 집계·RAG 벡터 검색에 최적; ACID 다중 행 트랜잭션이 필요한 원장 DB 대체 용도로는 부적합 |
| **4. 시각화/운영 (UI)** | **Kibana** (Lens · Discover · Alerting · APM · SIEM) | Data View 탐색, Lens 수식 차트, Alert Rule/Connector, 분산 트레이싱, Fleet 제어, Elastic Security | **Kibana Spaces**는 UI 자산 격리 기능이며, 실제 데이터 접근 통제는 반드시 Elasticsearch **RBAC/DLS/FLS**와 병행해야 함 |

### 전체 아키텍처 도해: 수집·색인·검색 & ILM·운영·보안

아래 두 아키텍처 도해는 본 학습 포털의 4개 도메인이 실제 시스템에서 어떻게 맞물려 작동하는지 전체 그림을 제시합니다.

![Elastic Stack 수집, 색인 및 검색 아키텍처](./images/01_elk_ingestion_search_arch.svg)

![Elastic Stack ILM, 관측성, 클러스터 운영 및 보안](./images/02_elk_ilm_observability_security.svg)

---

## 3. 4대 학습 도메인 구성 및 출제 비중 (25% × 4)

본 포털은 전체 Elastic Stack 역량을 4개의 균등한 핵심 도메인(각 25%, 도메인당 500문항씩 총 2,000문항)으로 구조화했습니다.

| 도메인 | 영문 명칭 | 비중 | CBT 문항 | 핵심 정복 주제 |
| :--- | :--- | :---: | :---: | :--- |
| **Domain 1** | Elasticsearch Core & Indexing | **25%** | 500문항 | Inverted Index vs Doc Values, Segment/Refresh/Translog/Flush, Primary/Replica 샤딩, Mapping(text/keyword/flattened), Custom Analyzer & 한국어 Nori, Composable Template, Alias, Data Streams, ILM(Hot/Warm/Cold/Frozen) |
| **Domain 2** | Search DSL, Aggregations, ES\|QL & Vector Search | **25%** | 500문항 | Query vs Filter Context, Bool(`minimum_should_match`), Multi-match(`best/most/cross_fields`), `search_after`+PIT, BM25(`k1`/`b`), `function_score`, Fuzziness, Bucket/Metric/Pipeline 집계(`shard_size`, `post_filter`, `cardinality`), ES\|QL, HNSW kNN & RRF Hybrid |
| **Domain 3** | Logstash, Beats, Ingest Pipelines & Elastic Agent | **25%** | 500문항 | Logstash Input/Filter/Output, Grok vs Dissect, Persistent Queue vs DLQ, `date`/`mutate`/`geoip`, Ingest Pipeline(`on_failure`, `_simulate`), Enrich Policy, `_bulk` 5~15MB 튜닝, Filebeat Multiline/Registry, Elastic Agent & Fleet, Kafka 버퍼, ECS 표준, `nested` vs `object` vs `join`, Runtime Fields |
| **Domain 4** | Kibana, Cluster Operations & Security | **25%** | 500문항 | Data Views & Spaces, Kibana Lens Formula/Drilldown, Alerting & `encryptionKey`, Elastic APM & Tail-based Sampling, Node Roles(Master Quorum 3대), JVM Heap 50%/32GB 상한, Circuit Breaker & Watermark(85/90/95%), Split-Brain & `memory_lock`, Green/Yellow/Red RCA, Snapshot & SLM, CCR vs CCS, Dual TLS(9300 mTLS / 9200 HTTPS), RBAC/DLS/FLS, SAML/OIDC, SIEM & EQL |

---

## 4. 엔지니어 실무 마인드셋: 흔한 안티패턴 vs 정석 설계

실전 장애(OOM, Cluster Red, 검색 P99 급증, 색인 거절 429)의 90%는 아래 의사결정 함정에서 비롯됩니다.

| 의사결정 영역 | 흔한 안티패턴 (오답 패턴) | Elastic 엔지니어 정석 설계 (정답 논리) |
| :--- | :--- | :--- |
| **문자열 매핑** | 모든 문자열을 기본 `text`+`keyword`로 두거나 임의 키 JSON에 `dynamic: true` 방치 | 검색 전용은 `text`, 집계·정렬은 `keyword`로 제한하고 가변 키 JSON에는 `flattened` 또는 `dynamic: strict/false`로 매핑 폭발 차단 |
| **샤드 설계** | 소형 인덱스에도 습관적으로 샤드 10개 생성, 일별 인덱스(`logs-YYYY.MM.DD`) 고집 | 샤드당 **10GB~50GB** 목표, **Data Stream + ILM Rollover(`max_primary_shard_size: 50gb`)**로 균일한 샤드 유지 |
| **한국어 검색** | 기본 `standard` 분석기로 한국어 문서 색인 | `analysis-nori` 플러그인의 `nori_tokenizer`(`decompound_mode: mixed`)와 `nori_part_of_speech` 필터 적용 |
| **검색 쿼리 최적화** | 날짜·상태코드 조건을 `bool.must`에 넣거나 `from=50000` 깊은 페이징 요청 | 정확 조건은 `bool.filter`(Bitset 캐시)로 분리, 대량 페이징은 **PIT + `search_after`** 사용 |
| **로그 파싱** | 고정 포맷 Nginx 로그에 `GREEDYDATA` 남용 Grok 사용, Logstash에서 multiline 조립 | 고정 구분자는 초고속 **Dissect** 우선, **multiline 병합은 반드시 Filebeat 입력 단**에서 수행 |
| **JVM 메모리** | 128GB RAM 서버에 단일 노드 JVM Heap을 `-Xmx64g`로 할당 | **물리 RAM 50% 이하 & 단일 힙 32GB 미만(30~31GB)** 유지 → Compressed OOPs 보존 + OS Page Cache 극대화 |
| **백업 및 고가용성** | Replica=1을 백업으로 착각하거나 `/var/lib/elasticsearch`를 rsync 복사 | Replica는 하드웨어 장애용 HA일 뿐이며, 백업은 반드시 **S3/NFS `_snapshot` + SLM**으로 증분 수행 |
| **보안 경계** | 9200 HTTP만 TLS 적용하고 9300 Transport 평문 유지, Kibana Space로 테넌트 격리 | **9300 Transport mTLS 필수**, Space 격리와 함께 Elasticsearch **RBAC + DLS/FLS**로 데이터 계층 강제 통제 |

---

## 5. 핵심 사이징 및 운영 숫자 치트시트

시험과 아키텍처 리뷰에서 즉각 떠올려야 할 핵심 수치와 임계치입니다.

| 항목 | 공식 권장 수치 / 임계치 | 근거 및 초과 시 증상 |
| :--- | :--- | :--- |
| **단일 샤드 적정 크기** | **10 GB ~ 50 GB** (검색 위주는 10~30GB, 로그 시계열은 30~50GB) | 너무 작으면 힙/파일디스크립터 낭비(Oversharding), 너무 크면 복구(Recovery) 시간 장기화 |
| **노드당 샤드 수 상한** | **JVM Heap 1GB당 최대 20개 이하** (30GB 힙 기준 약 600개 권장, 하드 리밋 기본 1,000개/노드) | 샤드마다 Lucene 인덱스·세그먼트 메타데이터가 힙을 상시 점유하여 OOM 유발 |
| **JVM Heap 상한** | **시스템 RAM의 50% 이하 AND 32GB 미만(30~31GB)** | 나머지 50%는 Lucene FST·Doc Values용 OS Page Cache에 필수; 32GB 초과 시 Compressed OOPs 비활성화 |
| **Master 정족수(Quorum)** | 전용 Master 노드 **최소 3대** (홀수 구성, $\lfloor N/2 \rfloor + 1$) | 2대 구성 시 1대 장애가 나면 과반수(2/2)가 깨져 Split-Brain 방지를 위해 클러스터 쓰기 중단 |
| **Disk Watermarks** | **Low 85% → High 90% → Flood Stage 95%** | 85%: 신규 샤드 할당 중지 / 90%: 기존 샤드 타 노드 이주 / 95%: 인덱스 `read_only_allow_delete` 강제 잠금 |
| **Bulk API 배치 크기** | 요청당 **5 MB ~ 15 MB** (문서 수로는 약 1,000~5,000건) | 너무 작으면 HTTP 오버헤드, 너무 크면 코디네이터 노드 메모리 압박 및 `429` 거절 발생 |
| **인덱스 필드 수 상한** | `index.mapping.total_fields.limit`: **기본 1,000개** | 임의 JSON 키 폭증(Mapping Explosion) 시 클러스터 상태 동기화 마비 방지 |
| **Deep Pagination 한도** | `index.max_result_window`: **기본 10,000건** (`from + size`) | 초과 시 코디네이터 병합 메모리 폭증; `search_after` + PIT로 우회 |
| **Refresh / Poll 기본 주기** | `refresh_interval`: **1s** / `ilm.poll_interval`: **10m** | 대량 적재 시 `30s` 또는 `-1`로 완화 후 복구; ILM 전환은 최대 10분 지연 가능 |

---

## 6. 4주 완성 집중 학습 로드맵

1. **1주차 — Domain 1 (코어 & 수명주기 정복):** Inverted Index와 Doc Values의 차이를 이해하고, Custom Analyzer + Nori 한국어 분석기를 `_analyze` API로 직접 검증하는 감각을 익힙니다. 이어서 Data Stream과 ILM 5단계(Hot/Warm/Cold/Frozen/Delete)의 전환 조건을 마스터합니다.
2. **2주차 — Domain 2 (검색 DSL · 집계 · ES\|QL · Vector):** `bool` 쿼리의 Query vs Filter Context, `minimum_should_match` 함정, `multi_match` 4대 타입을 완벽히 구분합니다. `terms` 집계의 `shard_size` 오차와 `post_filter`, 그리고 최신 **ES\|QL 파이프라인**과 **HNSW kNN + RRF 하이브리드 검색**을 집중 학습합니다.
3. **3주차 — Domain 3 (수집 파이프라인 & ECS 모델링):** Logstash의 Dissect vs Grok, Persistent Queue vs DLQ를 비교하고, Ingest Pipeline(`on_failure`, Enrich Policy), Filebeat Multiline 처리, Elastic Agent + Fleet 아키텍처, ECS 표준과 `nested` vs `object` 차이를 정리합니다.
4. **4주차 — Domain 4 (운영 · 장애 복구 · 보안 & 2,000문항 CBT):** Kibana Lens/Alerting, JVM 32GB 규칙, Watermark 85/90/95%, Cluster Red/Yellow 원인 진단(`_cluster/allocation/explain`), Snapshot/SLM, Transport mTLS와 RBAC/DLS/FLS/SIEM까지 학습한 뒤 **60문항 120분 실전 CBT 모의고사**로 85% 이상을 안정적으로 달성합니다.
