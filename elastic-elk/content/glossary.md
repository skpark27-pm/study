# 📖 Elastic Stack (ELK) 대백과 용어사전

> **💡 검색 팁:** 상단 검색창에 영문 약어(`ILM`, `BM25`, `ES|QL`, `kNN`, `RRF`, `DLQ`, `ECS`, `DLS`, `EQL`)나 한글 키워드(`역색인`, `샤드`, `노리`, `스냅샷`, `정족수`, `워터마크`)를 입력하면 92개 핵심 Elastic Stack 용어를 즉시 필터링할 수 있습니다.

---

## 1. Elasticsearch 코어 · 저장 구조 · ILM

### Inverted Index (역색인)
- **정의:** 문서 ID 기준으로 단어를 나열하는 대신, 각 단어(Term)를 키로 삼아 해당 단어가 등장한 문서 ID 목록(Postings List), 빈도, 위치 정보를 매핑해 저장하는 Lucene의 핵심 검색 자료구조입니다.
- **운영/아키텍처 맥락:** `text` 필드에 기본 생성되며, 수억 건 문서에서도 특정 키워드가 포함된 문서를 밀리초 내에 찾아냅니다.
- **시험 포인트:** 역색인은 검색에는 최적이지만 정렬(`sort`)과 집계(`aggs`)에는 부적합하므로, 집계·정렬에는 `keyword` 등의 Doc Values를 사용해야 합니다.

### FST (Finite State Transducers, 유한 상태 변환기)
- **정의:** Lucene의 용어 사전(Term Dictionary)에서 각 용어의 디스크 오프셋을 찾기 위해 사용하는 초경량 접두사 압축 인덱스(Term Index) 구조입니다.
- **운영/아키텍처 맥락:** 전체 용어 사전을 메모리에 올리지 않고 FST만 JVM Heap(또는 오프힙)에 상주시켜 디스크 시크 횟수를 극적으로 줄입니다.
- **시험 포인트:** 불필요하게 샤드가 너무 많거나(Oversharding) `ngram` 토큰이 폭발하면 FST가 차지하는 상시 메모리 부담이 커집니다.

### Doc Values (열 지향 저장소)
- **정의:** 색인 시점에 Inverted Index와 병렬로 생성되어 디스크에 저장되는 열 지향(Columnar) 자료구조로, 문서 ID로부터 해당 필드의 값을 즉시 조회합니다.
- **운영/아키텍처 맥락:** `keyword`, 숫자, `date`, `ip`, `boolean` 필드에 기본 활성화되며 JVM Heap 대신 **OS Page Cache**를 활용해 OOM 없이 대량 정렬·집계·Painless 스크립트를 처리합니다.
- **시험 포인트:** `text` 필드에는 Doc Values가 생성되지 않으며, 절대 정렬·집계하지 않는 `keyword` 필드는 `"doc_values": false`로 꺼서 디스크를 절약할 수 있습니다.

### Fielddata (필드데이터)
- **정의:** Doc Values가 없는 `text` 필드에 대해 정렬이나 집계를 수행할 때, 런타임에 역색인을 스캔해 **JVM Heap 메모리 내부에** 동적으로 구축하는 캐시 구조입니다.
- **운영/아키텍처 맥락:** 기본값은 `false`로 비활성화되어 있으며, 활성화 시 대용량 텍스트 토큰을 힙에 올려 클러스터 Circuit Breaker 장애 및 OOM의 주범이 됩니다.
- **시험 포인트:** `text` 필드 집계 오류 발생 시 `fielddata: true`를 켜는 것은 오답 함정이며, `.keyword` 서브필드(Multi-field)를 사용해야 정답입니다.

### `_source` (원본 JSON 문서)
- **정의:** 색인 시 클라이언트가 보낸 원본 JSON 본문 전체를 압축해 저장하는 메타데이터 필드입니다.
- **운영/아키텍처 맥락:** 검색 결과 하이라이팅(Highlight), 부분 업데이트(`_update`), 그리고 매핑/샤드 변경을 위한 **`_reindex` API의 필수 원천 데이터**입니다.
- **시험 포인트:** 디스크 용량 절약을 위해 `_source: { "enabled": false }`로 끄면 향후 `_reindex`와 `_update`가 영구적으로 불가능해집니다.

### Lucene Segment (루씬 세그먼트)
- **정의:** Elasticsearch 샤드 내부를 구성하는 독립적인 최소 검색 단위이자, 한 번 디스크에 기록되면 절대 제자리 수정이 불가능한(Immutable) 파일 집합입니다.
- **운영/아키텍처 맥락:** 불변성 덕분에 읽기 락(Lock) 경합이 없고 OS Page Cache 효율이 극대화되며, 백그라운드 병합(Segment Merge) 시 `.del` 마킹된 삭제 문서가 물리적으로 회수됩니다.
- **시험 포인트:** 문서 업데이트는 실제로 기존 문서에 `.del` 톰스톤을 찍고 새 세그먼트에 새 문서를 추가(Delete + Index)하는 연산입니다.

### Refresh (`refresh_interval`)
- **정의:** 인메모리 Indexing Buffer에 쌓인 문서를 새로운 Lucene Segment로 만들어 OS Page Cache에 올리고 검색 가능(Searchable) 상태로 전환하는 경량 작업입니다.
- **운영/아키텍처 맥락:** 기본 주기는 `1s`이며 이를 통해 Elasticsearch는 **Near Real-Time(NRT)** 검색을 제공합니다. 디스크 `fsync`를 생략해 빠릅니다.
- **시험 포인트:** 대량 초기 적재 시 `refresh_interval`을 `"30s"` 또는 `"-1"`로 완화하면 세그먼트 생성·병합 비용을 크게 줄여 색인 속도를 높일 수 있습니다.

### Translog (Transaction Log)
- **정의:** 문서가 Indexing Buffer에 쓰이는 동시에 장애 복구(Durability)를 위해 디스크에 순차 기록되는 추가 전용(Append-only) 로그 파일입니다.
- **운영/아키텍처 맥락:** Refresh 직후 아직 디스크 `fsync`가 끝나지 않은 세그먼트가 노드 전원 차단으로 날아가도 재기동 시 Translog를 재생해 유실을 복구합니다.
- **시험 포인트:** `index.translog.durability` 기본값은 `request`(매 요청마다 `fsync`)이며 `async`로 바꾸면 색인 속도는 빨라지지만 노드 크래시 시 최근 수초 데이터 유실 위험이 생깁니다.

### Flush (플러시)
- **정의:** 메모리/OS 캐시 상의 세그먼트를 디스크에 **`fsync`하여 물리적으로 영구 커밋**하고 기존 Translog 파일을 비우는(Truncate) 작업입니다.
- **운영/아키텍처 맥락:** Translog가 일정 크기(기본 512MB)에 도달하거나 30분 주기로 자동 실행되며, 노드 재시작 시 Translog 재생 시간을 단축합니다.
- **시험 포인트:** Refresh는 "검색 가능(메모리/OS캐시)"을, Flush는 "디스크 영구 확정(fsync + Translog 절단)"을 담당하는 전혀 다른 단계입니다.

### Primary Shard (프라이머리 샤드)
- **정의:** 인덱스를 수평 분할한 원본 데이터 파티션으로, 모든 쓰기(색인/업데이트/삭제) 요청의 1차 처리 지점입니다.
- **운영/아키텍처 맥락:** 문서 ID 해시 기반 라우팅公式 때문에 인덱스 생성 시 결정된 Primary Shard 수는 **직접 제자리 변경이 불가능**합니다.
- **시험 포인트:** Primary 수를 바꾸려면 `_split`(배수 증가), `_shrink`(약수 축소), 또는 신규 인덱스 생성 후 `_reindex`를 수행해야 합니다.

### Replica Shard (레플리카 샤드)
- **정의:** Primary Shard의 완전한 복제본으로, 읽기/검색 트래픽을 분산 처리하고 Primary 노드 장애 시 즉시 Primary로 승격해 고가용성을 보장합니다.
- **운영/아키텍처 맥락:** Primary와 절대 같은 물리 노드에 배치되지 않으며, 인덱스 운영 중에도 `PUT /_settings`로 개수를 동적 변경할 수 있습니다.
- **시험 포인트:** Replica는 노드 장애 대비 HA 기능이지 실수 삭제(`DELETE`)나 변조를 복원하는 **백업(Snapshot)이 아닙니다**.

### Oversharding (오버샤딩)
- **정의:** 데이터 용량 대비 과도하게 많은 수의 초소형 샤드(예: 수십 MB 샤드 수천 개)를 생성해 클러스터 성능을 저하시키는 대표적인 안티패턴입니다.
- **운영/아키텍처 맥락:** 샤드 1개당 최소 수십 MB의 JVM Heap 메타데이터, 파일 디스크립터, Cluster State 부하를 점유하므로 1GB 힙당 20개 이하 샤드 유지가 원칙입니다.
- **시험 포인트:** 매일 100MB 로그에 습관적으로 일일 인덱스(`logs-YYYY.MM.DD`)를 만들면 오버샤딩이 발생하므로 ILM Rollover(`max_primary_shard_size: 50gb`)로 전환해야 합니다.

### `_routing` (문서 라우팅)
- **정의:** 특정 문서가 어느 Primary Shard에 저장되고 검색될지 결정하는 키(`hash(_routing) % primary_shards`, 기본값은 `_id`)입니다.
- **운영/아키텍처 맥락:** 멀티테넌트 인덱스에서 `routing=tenant_id`를 주면 해당 테넌트 검색 시 전체 샤드 대신 단 1개 샤드만 스캔해 효율이 극대화됩니다.
- **시험 포인트:** 커스텀 라우팅을 써서 색인한 문서를 수정·삭제·단건 조회할 때는 반드시 동일한 `routing` 파라미터를 함께 전달해야 문서를 찾을 수 있습니다.

### Optimistic Concurrency Control (`_seq_no` · `_primary_term`)
- **정의:** 분산 환경에서 동시 수정으로 인한 데이터 덮어쓰기(Lost Update)를 방지하기 위해 문서의 단조 증가 시퀀스 번호와 Primary 세대 번호를 비교하는 메커니즘입니다.
- **운영/아키텍처 맥락:** 요청 시 `if_seq_no`와 `if_primary_term`을 명시하면 중간에 다른 클라이언트가 수정한 경우 `409 Conflict`를 반환해 안전하게 재시도를 유도합니다.
- **시험 포인트:** 구버전 `_version` 파라미터 대신 7.x+에서는 `_seq_no`와 `_primary_term` 조합을 사용하는 것이 공식 표준입니다.

### Mapping (`dynamic: true / false / strict`)
- **정의:** 인덱스의 각 필드 이름, 데이터 타입(`text`, `keyword`, `date`, `ip` 등), 적용할 분석기 구조를 정의하는 스키마 규격입니다.
- **운영/아키텍처 맥락:** `dynamic: true`는 미정의 필드를 자동 추론 추가하고, `false`는 `_source`만 보존하고 색인 제외하며, `strict`는 예외를 던져 색인을 거부합니다.
- **시험 포인트:** 가변 JSON 키가 무제한 들어오는 환경에서 `dynamic: true`를 방치하면 **Mapping Explosion**(`total_fields.limit` 1,000 초과)으로 클러스터가 불안정해집니다.

### `text` vs `keyword` & Multi-fields
- **정의:** `text`는 Analyzer를 거쳐 토큰으로 쪼개져 전문 검색에 쓰이는 타입이고, `keyword`는 분석 없이 원문 그대로 단일 토큰으로 색인되어 정확 일치·정렬·집계에 쓰이는 타입입니다.
- **운영/아키텍처 맥락:** 하나의 문자열 필드에 `fields: { "keyword": { "type": "keyword", "ignore_above": 256 } }`를 두는 Multi-fields가 실무 표준입니다.
- **시험 포인트:** `keyword` 필드의 `ignore_above` 길이를 초과한 문자열은 색인·집계에서 조용히 제외되므로 긴 URL이나 로그는 `text`를 쓰거나 상한을 조정합니다.

### Analyzer (Character Filter · Tokenizer · Token Filter)
- **정의:** `text` 필드의 문자열을 역색인에 저장할 검색 가능한 토큰(Term)으로 변환하는 3단계 텍스트 처리 파이프라인입니다.
- **운영/아키텍처 맥락:** 0개 이상의 Character Filter(`html_strip`) → **정확히 1개의 Tokenizer**(`standard`, `nori_tokenizer`) → 0개 이상의 Token Filter(`lowercase`, `synonym_graph`) 순서로 실행됩니다.
- **시험 포인트:** 인덱스 시점 분석기와 검색 시점 분석기(`search_analyzer`)의 동작은 `POST /_analyze` API로 반드시 사전 검증해야 합니다.

### Nori (`analysis-nori`) & `decompound_mode`
- **정의:** Elasticsearch 공식 한국어 형태소 분석기 플러그인으로, MeCab 기반 사전을 사용해 한국어 복합명사 분해와 품사 태깅(`nori_part_of_speech`)을 수행합니다.
- **운영/아키텍처 맥락:** `nori_tokenizer`의 `decompound_mode`는 `none`(비분해), `discard`(어근만 유지), **`mixed`(원형+어근 모두 유지, 실무 권장)** 3가지가 있습니다.
- **시험 포인트:** 한국어 문서에 기본 `standard` 분석기를 쓰면 조사(`에서`, `으로`)가 붙은 채 통째로 토큰화되어 검색 재현율이 급감합니다.

### Composable Index Template (`_index_template` & `_component_template`)
- **정의:** 재사용 가능한 매핑/설정 조각(`_component_template`)을 조립해 인덱스 패턴에 자동 적용하는 현대적 템플릿 체계(`_index_template`)입니다.
- **운영/아키텍처 맥락:** 여러 템플릿 패턴이 겹칠 경우 병합되지 않고 **`priority` 숫자가 가장 높은 단일 템플릿만 적용**됩니다.
- **시험 포인트:** 템플릿을 수정하더라도 이미 생성되어 운영 중인 기존 인덱스에는 소급 적용되지 않으며, 다음 Rollover 시점부터 반영됩니다.

### Index Alias (`_aliases` · `is_write_index`)
- **정의:** 하나 이상의 물리적 인덱스를 가리키는 논리적 포인터 이름으로, 앱 코드 수정 없이 무중단 인덱스 교체와 읽기/쓰기 분리를 가능하게 합니다.
- **운영/아키텍처 맥락:** 단일 `POST /_aliases` 요청 안에 `remove`와 `add` 액션을 함께 넣으면 검색 공백 없는 **원자적 스왑(Atomic Swap)**이 이루어집니다.
- **시험 포인트:** 여러 인덱스가 하나의 쓰기 Alias에 묶일 때는 정확히 하나의 인덱스에만 `"is_write_index": true`가 설정되어야 쓰기 오류가 나지 않습니다.

### Data Stream (데이터 스트림)
- **정의:** 로그·메트릭·트레이스 같은 추가 전용(Append-only) 시계열 데이터를 여러 숨김 Backing Index(`.ds-...-000001`)에 걸쳐 단일 논리 엔드포인트로 관리하는 추상화 객체입니다.
- **운영/아키텍처 맥락:** `@timestamp` 필드가 필수이며, 모든 쓰기는 자동으로 최신 Write Index로, 모든 검색은 전체 Backing Index로 라우팅됩니다.
- **시험 포인트:** Data Stream은 시계열 불변 데이터 전용이므로 과거 Backing Index의 개별 문서를 빈번하게 직접 수정(`_update`)하는 업무에는 부적합합니다.

### Reindex API (`_reindex`)
- **정의:** 기존 소스의 문서를 읽어 매핑 타입 변경, Primary Shard 수 조정, 또는 Ingest Pipeline 가공을 거쳐 새로운 대상 인덱스로 복사하는 API입니다.
- **운영/아키텍처 맥락:** 대량 데이터 작업 시 `slices=auto`(병렬화)와 `wait_for_completion=false`(비동기 Task 실행)를 조합해 타임아웃 없이 처리합니다.
- **시험 포인트:** 원본 인덱스의 `_source`가 활성화되어 있어야만 `_reindex`가 동작합니다.

### ILM (Index Lifecycle Management) & Rollover
- **정의:** 시계열 인덱스의 연령·크기에 따라 **Hot → Warm → Cold → Frozen → Delete** 단계로 자동 전환하며 최적화 액션을 수행하는 수명주기 엔진입니다.
- **운영/아키텍처 맥락:** `rollover` 액션(`max_primary_shard_size: 50gb`, `max_age: 7d`)으로 샤드 크기를 균일하게 유지하고, Warm에서 `shrink`·`force_merge`로 압축합니다.
- **시험 포인트:** `force_merge`는 절대 쓰기가 진행 중인 Hot 인덱스에 걸지 말고 더 이상 쓰기가 없는 Read-Only Warm 단계에서만 실행해야 합니다.

### Searchable Snapshots (Cold & Frozen Tier)
- **정의:** S3/GCS 등 오브젝트 스토리지에 저장된 스냅샷을 직접 마운트해 로컬 디스크 복제본 없이(또는 최소 캐시만 두고) 검색할 수 있게 하는 ILM 스토리지 계층 기술입니다.
- **운영/아키텍처 맥락:** **Cold Tier**는 스냅샷을 로컬에 완전 마운트해 Replica 비용을 없애고, **Frozen Tier**는 부분 마운트(Partial Mount)로 필요 블록만 온디맨드 페치해 스토리지 비용을 최대 90% 절감합니다.
- **시험 포인트:** Searchable Snapshots는 Hot 대비 조회 지연이 수초 발생할 수 있으므로 실시간 대시보드용보다는 장기 감사·보안 조사 로그에 적합합니다.

### `_shrink` vs `_split` API
- **정의:** 기존 Read-Only 인덱스의 Primary Shard 수를 약수로 줄이거나(`_shrink`, 예: 6 → 1), 사전 예약된 `number_of_routing_shards` 배수로 늘리는(`_split`, 예: 2 → 4) 샤드 수 변경 API입니다.
- **운영/아키텍처 맥락:** Warm 단계에서 대용량 로그의 샤드를 하나로 합쳐 힙 메모리를 아끼는 `_shrink`는 ILM의 표준 액션으로 내장되어 있습니다.
- **시험 포인트:** `_shrink`를 실행하려면 해당 인덱스가 Read-Only 상태여야 하고 모든 샤드의 한 세트가 단일 노드에 모여 있어야 하며, 임의 수량(예: 5 → 7) 변경은 `_reindex`만 가능합니다.

### Custom ID vs Auto-Generated ID (`_doc`)
- **정의:** 문서 색인 시 클라이언트가 고유 `_id`를 직접 지정하는 방식과 Elasticsearch가 Flake ID를 자동 생성(`POST /idx/_doc`)하는 방식의 구분입니다.
- **운영/아키텍처 맥락:** 커스텀 ID는 기존 문서 덮어쓰기 여부를 확인하기 위해 매번 모든 세그먼트의 Bloom Filter/용어 사전을 조회하므로 대량 색인 시 쓰기 TPS가 떨어집니다.
- **시험 포인트:** 중복 제거(Idempotency)가 필수인 트랜잭션 엔티티에는 커스텀 ID를 쓰고, 순수 Append-Only 시계열 로그(Data Stream)에는 자동 생성 ID를 써야 색인 성능이 극대화됩니다.

### `ignore_above` (Keyword 길이 제한)
- **정의:** `keyword` 타입 필드가 색인 및 Doc Values에 저장할 최대 UTF-8 문자열 바이트/문자 길이(기본 `256` 또는 동적 매핑 기준)를 제한하는 파라미터입니다.
- **운영/아키텍처 맥락:** 수 KB짜리 스택트레이스나 초장문 URL이 실수로 `keyword` 필드에 들어가 Lucene의 단일 용어 상한(32KB)을 넘어 색인 실패가 나는 것을 방어합니다.
- **시험 포인트:** `ignore_above`를 넘는 값은 `_source`에는 보존되지만 역색인과 집계(`terms`)에서는 완전히 누락되므로, 긴 문자열 검색에는 `text` 타입을 써야 합니다.

### Normalizer (노멀라이저)
- **정의:** `keyword` 타입 필드에 대해 토큰을 쪼개지 않고(Tokenizer 없음) 단일 토큰 전체에 소문자화(`lowercase`)나 공백/악센트 제거(`asciifolding`)만 적용하는 경량 전처리 파이프라인입니다.
- **운영/아키텍처 맥락:** 이메일 주소나 상품 코드처럼 정확한 일치와 집계가 필요하지만 대소문자 구분 없이(`Admin` = `admin`) 취급하고 싶을 때 `keyword` 매핑에 연결합니다.
- **시험 포인트:** `keyword` 필드는 Analyzer를 쓸 수 없으므로 대소문자 정규화가 필요할 때는 Normalizer를 사용해야 합니다.

---

## 2. 검색 DSL · BM25 · 집계 · ES|QL · Vector Search

### Query Context vs Filter Context
- **정의:** Query Context(`must`, `should`)는 문서가 얼마나 잘 맞는지 BM25 `_score`를 계산하고, Filter Context(`filter`, `must_not`)는 조건 충족 여부(Yes/No)만 판별해 점수를 계산하지 않습니다.
- **운영/아키텍처 맥락:** Filter Context 조건은 Node Query Cache에 **Bitset으로 자동 캐싱**되어 반복 조회 시 CPU를 거의 쓰지 않습니다.
- **시험 포인트:** 상태 코드, 날짜 범위, 테넌트 ID 같은 정확 조건을 `bool.must` 대신 `bool.filter`로 옮기는 것이 가장 기본적이고 강력한 검색 성능 튜닝입니다.

### `bool` Query & `minimum_should_match`
- **정의:** `must`(AND+점수), `filter`(AND+캐시), `must_not`(NOT+캐시), `should`(OR+선택적 부스팅) 절을 결합하는 최상위 복합 논리 쿼리입니다.
- **운영/아키텍처 맥락:** `should`만 단독으로 쓰면 최소 1개 매칭이 기본이지만, `must`나 `filter`가 하나라도 공존하면 `should`의 기본 요구 횟수는 `0`이 됩니다.
- **시험 포인트:** `filter`와 `should`를 함께 쓰면서 `should` 중 최소 1개 일치를 강제하려면 반드시 `"minimum_should_match": 1`을 명시해야 합니다.

### `multi_match` (`best_fields` · `most_fields` · `cross_fields`)
- **정의:** 하나의 검색어로 여러 필드를 동시에 질의할 때 필드별 점수를 어떻게 계산·결합할지 결정하는 다중 필드 검색 쿼리입니다.
- **운영/아키텍처 맥락:** `best_fields`는 가장 잘 맞은 단일 필드 점수를, `most_fields`는 매칭된 모든 서브필드 점수 합산을, `cross_fields`는 여러 필드를 하나로 합쳐 분산된 단어를 매칭합니다.
- **시험 포인트:** 성과 이름(`first_name`, `last_name`)처럼 여러 필드에 검색 단어가 나뉘어 있는 시나리오에서는 `cross_fields`를 선택해야 합니다.

### `search_after` + PIT (Point In Time)
- **정의:** 이전 페이지 마지막 문서의 정렬(`sort`) 커서 값을 기준으로 다음 결과를 이어서 조회하는 깊은 페이지네이션(Deep Pagination) 공식 기법입니다.
- **운영/아키텍처 맥락:** `from/size`는 `max_result_window`(기본 10,000)를 넘기면 코디네이터 정렬 메모리가 폭발하지만, `search_after`는 무제한 페이지 탐색이 가능합니다.
- **시험 포인트:** 페이징 도중 새 문서가 색인되어 순서가 밀리지 않도록 **PIT(Point In Time)** 스냅샷을 열고, `sort` 마지막에 고유 타이브레이커(`_shard_doc`)를 포함해야 합니다.

### BM25 (Okapi BM25: `k1` & `b`)
- **정의:** 단어 빈도(TF)의 포화 곡선과 문서 길이 정규화를 결합해 현대 정보 검색의 표준 관련도 점수를 산출하는 Elasticsearch 기본 유사도 알고리즘입니다.
- **운영/아키텍처 맥락:** `k1`(기본 `1.2`)은 단어 반복 빈도에 따른 점수 포화 속도를, `b`(기본 `0.75`)는 긴 문서에 대한 길이 패널티 강도를 조절합니다.
- **시험 포인트:** 소규모 테스트 인덱스에서 샤드가 여러 개라 IDF가 왜곡될 때는 `search_type=dfs_query_then_fetch`로 글로벌 IDF를 맞추거나 샤드를 1개로 줄입니다.

### `function_score` & Decay Functions
- **정의:** 텍스트 관련도(`_score`)에 최신성(`gauss`/`exp` 감쇠 함수), 인기도(`field_value_factor`), 프로모션 가중치(`weight`) 등 비즈니스 신호를 수학적으로 결합하는 쿼리입니다.
- **운영/아키텍처 맥락:** 단순 `sort`로 덮어쓰면 검색어 관련도가 무시되므로, `boost_mode`와 `score_mode` 및 `modifier: "log1p"`로 균형 잡힌 랭킹을 구현합니다.
- **시험 포인트:** 조회수가 수백만 배 차이 나는 경우 `field_value_factor`에 `log1p` 변환과 `max_boost` 상한을 걸지 않으면 인기 스팸 문서가 검색을 독식합니다.

### Fuzziness (Levenshtein Edit Distance) & `wildcard` Field
- **정의:** 철자 삽입·삭제·치환 등 편집 거리를 허용해 오타를 교정하는 `fuzziness: "AUTO"` 기능과, `*abc*` 부분 문자열 검색에 최적화된 3-gram 기반 `wildcard` 전용 필드 타입입니다.
- **운영/아키텍처 맥락:** `fuzziness` 사용 시 `prefix_length: 1` 이상을 주어야 첫 글자 변형으로 인한 사전 확장 폭발을 막을 수 있습니다.
- **시험 포인트:** 일반 `keyword` 필드에 선행 와일드카드(`*error`)를 고빈도로 날리는 것은 풀스캔 장애를 유발하며, `wildcard` 타입이나 `ngram` 분석기가 대안입니다.

### Search Profiler (`"profile": true`)
- **정의:** 쿼리와 집계가 각 샤드의 Lucene 내부 단계(Query Rewrite, Collector, Score 등)에서 소요한 나노초 단위 실행 시간을 상세 분해해 출력하는 진단 기능입니다.
- **운영/아키텍처 맥락:** 슬로우 쿼리의 원인이 비효율적 정규식인지, 대량 버킷 집계인지 정량적으로 찾아낼 때 Kibana Search Profiler UI와 함께 사용합니다.
- **시험 포인트:** 상세 계측 오버헤드가 크므로 프로덕션 상시 요청에는 절대 켜두지 말고 디버깅 시에만 일회성으로 실행해야 합니다.

### Bucket · Metric · Pipeline Aggregations
- **정의:** 조건별로 문서 그룹을 나누는 **Bucket**(`terms`, `date_histogram`), 그룹 내 수치를 계산하는 **Metric**(`avg`, `percentiles`), 앞선 집계 결과를 입력받아 후처리하는 **Pipeline**(`derivative`, `bucket_selector`) 3대 집계 체계입니다.
- **운영/아키텍처 맥락:** 개별 문서가 필요 없는 대시보드 집계 요청에는 반드시 **`"size": 0`**을 지정해 `_source` 페치 비용을 제거해야 합니다.
- **시험 포인트:** `bucket_selector`는 이미 메모리에 형성된 버킷 결과를 거를 뿐 원본 문서 조회 비용 자체를 줄여주지는 못합니다.

### `terms` Aggregation `shard_size` & `doc_count_error_upper_bound`
- **정의:** 분산 환경에서 `terms` 집계의 상위 K개 정확도를 높이기 위해 각 샤드가 코디네이터에 보고하는 로컬 후보 버킷 수(`shard_size`, 기본 `size * 1.5 + 10`)와 잠재적 누락 오차 상한 지표입니다.
- **운영/아키텍처 맥락:** 각 샤드별 데이터 분포가 다르면 전체 상위 항목이 로컬 순위에서 탈락할 수 있으므로 `shard_size`를 키워 정확도를 높입니다.
- **시험 포인트:** 오차 없이 모든 고유 버킷을 빠짐없이 페이징 조회해야 할 때는 `terms` 대신 **`composite` 집계**를 사용해야 합니다.

### `cardinality` (HyperLogLog++)
- **정의:** 고유값 개수(Unique Count, 예: 일간 순방문자 UV)를 극소량의 메모리만 사용해 확률적으로 고속 추정하는 HyperLogLog++ 기반 메트릭 집계입니다.
- **운영/아키텍처 맥락:** `precision_threshold`(기본 3,000, 최대 40,000)를 높이면 정확도가 오르지만 버킷당 메모리 사용량이 증가합니다.
- **시험 포인트:** 수백만 개 고유 ID의 정확한 개수를 세기 위해 `terms` size를 수백만으로 잡으면 OOM이 나므로 `cardinality`가 정답입니다.

### `post_filter` vs `bool.filter` vs `aggs.filter`
- **정의:** 쿼리 결과(`hits`)와 집계(`aggs`) 범위를 어느 시점에 거를지 결정하는 3가지 필터 위치입니다.
- **운영/아키텍처 맥락:** `bool.filter`는 검색과 집계 모두를, `aggs.filter`는 특정 버킷만, `post_filter`는 모든 집계가 끝난 뒤 최종 `hits`만 필터링합니다.
- **시험 포인트:** 이커머스 패싯(전체 브랜드 카운트는 유지하되 목록만 '나이키'로 거름) 목적이 아닌 일반 검색에 `post_filter`를 쓰면 전체 집계를 다 돌린 뒤 문서를 버려 성능이 크게 저하됩니다.

### ES|QL (Elasticsearch Query Language)
- **정의:** `FROM | WHERE | EVAL | STATS | SORT | LIMIT` 형태의 순차 파이프(`|`) 구문과 벡터화된 병렬 실행 엔진을 결합한 차세대 통합 질의·분석 언어입니다.
- **운영/아키텍처 맥락:** 별도 Painless 스크립트나 중첩 JSON 집계 없이도 온더플라이 파싱(`DISSECT`/`GROK`), `ENRICH` 조인, 파생 컬럼 계산(`EVAL`), 다단계 집계를 한 줄 흐름으로 처리합니다.
- **시험 포인트:** ES|QL은 JSON Query DSL을 대체하는 것이 아니라 Kibana Discover/Lens, 보안 헌팅, 다단계 변환 분석에 압도적인 생산성과 속도를 제공합니다.

### Dense Vector (`dense_vector`) & HNSW kNN
- **정의:** 텍스트나 이미지 임베딩(수백~수천 차원 실수 배열)을 저장하고 HNSW(Hierarchical Navigable Small World) 그래프를 통해 밀리초 단위로 근사 최근접 이웃(ANN)을 찾는 벡터 검색 구조입니다.
- **운영/아키텍처 맥락:** 쿼리 시 `num_candidates`를 조절해 속도와 Recall을 튜닝하며, `filter` 절이 그래프 순회 도중 Pre-filtering으로 동작합니다.
- **시험 포인트:** HNSW 그래프는 디스크가 아닌 **OS Page Cache(RAM)**에 올라가야 제 속도가 나므로 충분한 시스템 여유 메모리가 필수입니다.

### Scalar Quantization (`int8_hnsw` / `int4_hnsw`)
- **정의:** 32비트 부동소수점(`float32`) 임베딩 벡터를 8비트 또는 4비트 정수로 양자화해 메모리 점유를 대폭 줄이는 벡터 압축 기법입니다.
- **운영/아키텍처 맥락:** `int8_hnsw` 적용 시 벡터 RAM 사용량을 **약 75% 절감**하면서도 검색 정확도 손실은 미미해 대규모 RAG 클러스터의 TCO를 크게 낮춥니다.
- **시험 포인트:** `script_score` 기반 Exact kNN은 모든 문서를 선형 스캔하므로 대용량 벡터에는 HNSW + Quantization이 표준입니다.

### Hybrid Search & RRF (Reciprocal Rank Fusion)
- **정의:** 키워드 정확 일치에 강한 BM25 검색과 문맥 의미 유사도에 강한 kNN 벡터 검색을 동시에 수행한 뒤, 점수 스케일 차이 없이 각 목록의 **순위(Rank) 역수 합**($\sum \frac{1}{k + \text{rank}}$)으로 최종 순위를 융합하는 기법입니다.
- **운영/아키텍처 맥락:** Elasticsearch의 `retriever: { rrf: ... }` 구문으로 별도 정규화 가중치 튜닝 없이도 고정밀 RAG 검색을 구현합니다.
- **시험 포인트:** 고유 에러코드·상품명 누락(kNN 단독 한계)과 동의어 누락(BM25 단독 한계)을 동시에 보완하는 엔터프라이즈 검색 정석입니다.

### `semantic_text` & `_inference` API / ELSER
- **정의:** 문서 청킹과 외부/내부 임베딩 모델(`_inference` 엔드포인트: ELSER 희소 벡터, OpenAI, Cohere 등) 호출을 Elasticsearch가 자동 대행하도록 해주는 통합 시맨틱 필드 타입입니다.
- **운영/아키텍처 맥락:** 개발자가 파이프라인 밖에서 직접 청킹·임베딩 코드를 짤 필요 없이 JSON을 넣으면 자동 벡터화되고 `semantic` 쿼리로 검색됩니다.
- **시험 포인트:** ELSER(Elastic Learned Sparse EncodeR) 같은 클러스터 내장 ML 모델을 운영할 때는 충분한 CPU/RAM을 가진 전용 `ml` 노드를 배치해야 합니다.

### `match` vs `term` Query
- **정의:** `match`는 입력 검색어를 대상 필드의 `search_analyzer`로 토큰화해 검색하는 전문(Full-Text) 쿼리이고, `term`은 입력값을 분석 없이 그대로 역색인에서 찾는 정확 일치(Term-level) 쿼리입니다.
- **운영/아키텍처 맥락:** `text` 필드에는 `match`를, `keyword`/숫자/날짜/`ip` 필드에는 `term`을 사용하는 것이 절대 원칙입니다.
- **시험 포인트:** `text` 필드에 `{"term": {"msg": "Server Error"}}`를 날리면 역색인에는 소문자 `["server", "error"]`만 존재해 검색 결과가 0건이 됩니다.

### `match_phrase` & `slop`
- **정의:** 검색어 토큰들이 모두 포함될 뿐 아니라 문서 내 등장 **순서와 인접 위치(`position`)까지 일치**하는 구문 검색 쿼리로, `slop` 파라미터로 단어 사이에 끼어들 수 있는 토큰 거리를 허용합니다.
- **운영/아키텍처 맥락:** `"database connection timeout"`처럼 단어 조합의 맥락이 중요한 로그·문서 검색에서 정확도를 높입니다.
- **시험 포인트:** `slop` 값을 2 이상으로 주면 단어 순서가 뒤바뀐 경우(예: `"timeout connection"`)도 편집 거리 내에 있으면 매칭될 수 있음을 유의해야 합니다.

### Field Collapsing (`collapse`)
- **정의:** 검색 결과(`hits`)에서 특정 `keyword`나 숫자 필드 값이 동일한 문서들을 묶어 각 그룹의 최상위 대표 문서 1건(또는 `inner_hits`로 N건)만 반환하는 결과 중복 제거 기능입니다.
- **운영/아키텍처 맥락:** 쇼핑몰 검색 시 동일 브랜드나 동일 상품군 중 가장 관련도 높은 대표 상품만 1차 목록으로 보여줄 때 사용합니다.
- **시험 포인트:** `collapse` 결과의 `hits.total`은 중복 제거 전 전체 매칭 건수이므로 고유 그룹 개수를 화면에 표시하려면 `cardinality` 집계를 함께 요청해야 합니다.

### `dfs_query_then_fetch`
- **정의:** 분산 샤드 간 문서 수가 적거나 데이터 편향이 있을 때 각 샤드의 로컬 IDF를 그대로 쓰지 않고, 1차 사전 라운드트립으로 전체 클러스터의 글로벌 Term/Doc 빈도(IDF)를 합산한 뒤 점수를 계산하는 검색 타입입니다.
- **운영/아키텍처 맥락:** 샤드가 여러 개인 소규모 테스트 인덱스에서 동일 검색어에 대한 랭킹 일관성을 검증할 때 유용합니다.
- **시험 포인트:** 프로덕션 대규모 인덱스에서는 데이터가 통계적으로 샤드에 고르게 퍼져 있고 `dfs` 추가 왕복 지연이 발생하므로 기본값 `query_then_fetch`를 유지합니다.

---

## 3. 수집 파이프라인 (Logstash · Beats · Agent · ECS)

### Logstash (`Input → Filter → Output`)
- **정의:** 다양한 이기종 데이터 소스(Kafka, JDBC, Syslog, Beats)를 읽어 변환·보강한 뒤 하나 이상의 목적지(Elasticsearch, S3 등)로 전송하는 JVM 기반 서버 측 ETL 엔진입니다.
- **운영/아키텍처 맥락:** `pipelines.yml`로 파이프라인을 독립 격리해야 단일 느린 출력으로 인한 전체 백프레셔 전파를 막을 수 있습니다.
- **시험 포인트:** 단순 JSON 전처리는 ES 내장 Ingest Pipeline이 효율적이며, 다중 입력/출력·RDB 조회·디스크 큐가 필요할 때 Logstash를 선택합니다.

### Grok vs Dissect
- **정의:** 둘 다 비정형 로그 문자열에서 필드를 추출하는 파서이지만, **Grok**은 정규식(Regex) 기반이고 **Dissect**는 고정 구분자(Delimiter) 기반 문자열 슬라이싱을 수행합니다.
- **운영/아키텍처 맥락:** 형식이 고정된 Nginx/Syslog 등은 Dissect가 Grok보다 CPU를 훨씬 적게 소모하며 압도적으로 빠릅니다.
- **시험 포인트:** 고부하 파이프라인에서는 Dissect로 큰 구조를 먼저 쪼갠 뒤 가변 메시지에만 앵커(`^`)를 붙인 Grok을 쓰는 하이브리드가 최적입니다.

### Persistent Queue (PQ)
- **정의:** Logstash의 기본 인메모리 버퍼 대신 로컬 디스크에 이벤트를 직렬화해, Logstash 비정상 종료나 Elasticsearch 일시 장애 시 데이터 유실을 막아주는 내구성 큐입니다.
- **운영/아키텍처 맥락:** `queue.type: persisted`로 활성화하며 `queue.max_bytes` 한도에 도달하면 상류 수집기(Beats)에 Backpressure를 전파합니다.
- **시험 포인트:** PQ는 일시적 연결 단절·백프레셔 방어용이지, 매핑 오류로 영구 거부된 문서를 격리하는 DLQ와는 목적이 다릅니다.

### Dead Letter Queue (DLQ)
- **정의:** Elasticsearch가 `400 Bad Request`(예: 매핑 타입 충돌)로 영구 거절한 이벤트를 버리지 않고 별도 디스크 큐에 격리해 파이프라인 중단과 무한 재시도를 막는 안전장치입니다.
- **운영/아키텍처 맥락:** `dead_letter_queue.enable: true` 설정 후, 격리된 문서는 별도의 `dead_letter_queue` Input 파이프라인을 통해 필드 타입을 교정하고 재전송합니다.
- **시험 포인트:** DLQ에 들어간 문서는 자동으로 ES에 다시 들어가지는 않으므로 사후 모니터링 및 재처리 파이프라인 운영이 필요합니다.

### `date` Filter (Logstash / Ingest)
- **정의:** 로그 본문에 적힌 실제 이벤트 발생 시각 문자열을 파싱해 Elasticsearch의 표준 시계열 필드인 `@timestamp`로 덮어쓰는 필터입니다.
- **운영/아키텍처 맥락:** 원본 로그에 타임존 정보가 없다면 `timezone` 파라미터(예: `Asia/Seoul`)를 명시해야 UTC 오차를 막을 수 있습니다.
- **시험 포인트:** `date` 필터가 누락되면 지연 수집된 과거 장애 로그가 수집기 실행 시각으로 기록되어 타임라인 분석이 왜곡됩니다.

### Ingest Node Pipeline & `_simulate`
- **정의:** Elasticsearch 클러스터 내 `ingest` 역할 노드가 문서 색인 직전에 `processors`(grok, dissect, set, remove, convert 등) 체인을 실행해 JSON을 가공하는 기능입니다.
- **운영/아키텍처 맥락:** `POST /_ingest/pipeline/<id>/_simulate`로 운영 데이터 적재 전에 변환 결과와 오류를 사전 검증하고, `on_failure` 핸들러로 실패 문서를 에러 인덱스로 우회시킵니다.
- **시험 포인트:** `index.final_pipeline`은 클라이언트가 다른 파이프라인을 지정하더라도 마지막에 무조건 강제 실행되는 보안/규정 준수용 훅입니다.

### Enrich Policy & Enrich Processor
- **정의:** 정적 참조 인덱스(자산 정보, 위협 IP, 상품 마스터)를 읽어 숨김 Enrich 인덱스를 빌드(`_execute`)한 뒤, 실시간 유입 문서가 색인될 때 공통 키로 속성을 자동 조인하는 기능입니다.
- **운영/아키텍처 맥락:** 검색 시점 Join을 피하고 색인 시점에 고속으로 비정규화해 검색과 대시보드 속도를 극대화합니다.
- **시험 포인트:** 원천 마스터 인덱스의 데이터가 수정되어도 **`POST /_enrich/policy/<name>/_execute`를 재실행하기 전까지는** 최신 값이 반영되지 않습니다.

### Bulk API (`_bulk`) & NDJSON
- **정의:** 단일 HTTP 요청으로 수천 건의 색인·업데이트·삭제 명령을 묶어 처리하는 고성능 색인 API입니다.
- **운영/아키텍처 맥락:** 요청 본문은 줄바꿈(`\n`)으로 구분된 NDJSON 형식이어야 하며, 배치당 **5 MB ~ 15 MB** 크기가 처리량과 메모리 안정성의 최적점입니다.
- **시험 포인트:** 대량 적재 시 단건 `_doc` 호출을 반복하면 쓰기 스레드 큐가 금세 포화되어 `429 Too Many Requests` 거절이 발생합니다.

### Filebeat (Harvester · Registry · Backpressure)
- **정의:** 호스트와 컨테이너의 로그 파일을 최소 리소스로 테일링(Tailing)해 Logstash나 Elasticsearch로 안정적으로 전달하는 경량 로그 수집기(Beat)입니다.
- **운영/아키텍처 맥락:** 파일당 1개의 Harvester가 동작하며, 읽고 ACK를 받은 바이트 오프셋을 `registry` 파일에 기록해 재시작 시에도 유실·중복을 방지합니다.
- **시험 포인트:** 대상(Logstash/ES)이 느려지면 전송을 늦추는 Backpressure 메커니즘을 내장해 메모리 폭발을 막습니다.

### Multiline Log Handling (다중 행 병합)
- **정의:** Java/Python 스택트레이스처럼 하나의 논리적 로그 이벤트가 여러 줄로 출력될 때 이를 단일 이벤트로 합치는 처리입니다.
- **운영/아키텍처 맥락:** 시작 패턴(예: 날짜 타임스탬프)에 맞지 않는 후속 줄을 이전 이벤트 뒤에 병합(`negate: true`, `match: after`)합니다.
- **시험 포인트:** Multiline 병합은 반드시 파일을 직접 순서대로 읽는 **Filebeat / Elastic Agent 입력 단계**에서 처리해야 하며, 병렬 워커가 섞이는 Logstash Filter 단계로 넘기면 줄 순서가 파손됩니다.

### Elastic Agent & Fleet
- **정의:** 과거 여러 개로 쪼개졌던 Beats(Filebeat, Metricbeat 등)와 Endpoint 보안 에이전트를 단일 바이너리로 통합하고, **Kibana Fleet UI**를 통해 수천 대 호스트의 정책을 중앙에서 원격 배포·업그레이드하는 아키텍처입니다.
- **운영/아키텍처 맥락:** 에이전트는 Fleet Server(HTTPS 8220)를 통해 정책을 동기화받으며, Elastic Integrations 클릭 한 번으로 ECS 파이프라인과 대시보드를 일괄 적용합니다.
- **시험 포인트:** 관리형 Integration 파이프라인을 커스터마이징할 때는 기본 파이프라인을 직접 고치지 말고 **`@custom` 파이프라인**을 만들어 업그레이드 덮어쓰기를 방지해야 합니다.

### Kafka Buffering Layer (Decoupled Ingestion)
- **정의:** 수집기(Beats/Agent)와 색인 파이프라인(Logstash/ES) 사이에 Apache Kafka를 두어 대규모 트래픽 스파이크를 완충하고 다중 소비자에게 팬아웃하는 아키텍처입니다.
- **운영/아키텍처 맥락:** ES 클러스터 장시간 점검 중에도 수 시간~수일 치 로그를 안전하게 디스크에 보존합니다.
- **시험 포인트:** 일일 수 GB 수준 중소규모 클러스터에 무조건 Kafka를 도입하면 운영 복잡도와 지연시간만 늘어나므로 스파이크·다중 소비자 요구가 있을 때만 채택합니다.

### ECS (Elastic Common Schema)
- **정의:** 방화벽, 웹서버, OS, APM 등 이기종 로그의 필드명과 데이터 타입(`source.ip`, `user.name`, `event.outcome`, `service.name`, `trace.id`)을 표준화한 공통 스키마입니다.
- **운영/아키텍처 맥락:** 모든 데이터 소스가 동일한 필드 체계를 따르므로 단일 Cross-Index 쿼리, 공용 Lens 대시보드, 그리고 Elastic Security SIEM 탐지 규칙이 즉시 호환됩니다.
- **시험 포인트:** 로그와 APM 트레이스를 연결하려면 양쪽 모두에 ECS 표준 `trace.id`와 `service.name` 필드가 일관되게 기록되어야 합니다.

### `object` vs `nested` vs `join` vs `flattened`
- **정의:** Elasticsearch에서 계층·배열·관계형 데이터를 매핑하는 4가지 모델링 타입입니다.
- **운영/아키텍처 맥락:** `object`는 배열을 평탄화해 크로스 매칭 오탐을 유발할 수 있고, **`nested`**는 배열 각 요소를 숨김 독립 문서로 색인해 정확한 쌍 매칭을 보장하며, **`join`**은 1:N 부모-자식 독립 갱신 시, **`flattened`**는 임의 키 폭증 방지에 쓰입니다.
- **시험 포인트:** 배열 내 객체의 두 속성이 동시에 같은 요소에 속해야 하는 쿼리에는 반드시 `nested` 매핑과 `nested` 쿼리를 사용해야 합니다.

### Runtime Fields (Schema-on-Read)
- **정의:** 데이터를 디스크에 색인하지 않고 매핑 정의에 Painless 스크립트만 등록해 두었다가, 검색·집계 요청 시 `_source`를 읽어 동적으로 필드를 계산하는 유연한 기능입니다.
- **운영/아키텍처 맥락:** 과거 수억 건의 데이터를 재색인(`_reindex`)하지 않고도 즉시 새로운 파생 필드를 만들어 Kibana Discover/Lens에서 활용할 수 있습니다.
- **시험 포인트:** Runtime Fields는 디스크 비용은 0이지만 쿼리 시 CPU 부하가 크므로, 검증 후 상시 고빈도 사용 필드는 정식 Indexed Field로 승격해야 합니다.

### Painless Scripting Language
- **정의:** Elasticsearch의 스크립트 필드, `update_by_query`, `bucket_selector`, Runtime Fields, Ingest Script Processor에서 안전하고 빠르게 실행되도록 설계된 JVM 바이트코드 기반 샌드박스 스크립트 언어입니다.
- **운영/아키텍처 맥락:** 문법이 Java/Groovy와 유사하며, 무한 루프나 위험한 OS 시스템 호출을 원천 차단하는 화이트리스트 기반 보안을 제공합니다.
- **시험 포인트:** Painless 내부에서 정규식(`=~`)은 기본 비활성화되어 있거나 성능에 매우 치명적이므로 문자열 파싱은 항상 Ingest Dissect/Grok 단계에서 끝내야 합니다.

### `index.final_pipeline` vs `index.default_pipeline`
- **정의:** 인덱스에 문서가 들어올 때 자동 실행되는 Ingest Pipeline 지정 설정으로, `default_pipeline`은 클라이언트가 파이프라인을 지정하지 않았을 때만 동작하고 `final_pipeline`은 지정 여부와 무관하게 마지막에 무조건 강제 실행됩니다.
- **운영/아키텍처 맥락:** 여러 팀이 각자의 파싱 파이프라인을 쓰더라도 전사 공통 PII 마스킹이나 감사 필드 주입을 절대 우회하지 못하게 강제할 때 `final_pipeline`을 씁니다.
- **시험 포인트:** `final_pipeline`을 사용하면 클라이언트 요청 파라미터(`?pipeline=custom`)로 보안/거버넌스 전처리를 건너뛰는 실수를 원천 차단할 수 있습니다.

### `_update_by_query`
- **정의:** 쿼리 조건에 일치하는 기존 문서들을 검색한 뒤, Painless 스크립트나 `pipeline` 파라미터를 적용해 제자리(In-place)에서 일괄 수정해 재색인하는 API입니다.
- **운영/아키텍처 맥락:** 이미 색인된 수백만 건 문서의 오타 필드 값을 교정하거나 새 Ingest Pipeline을 소급 적용할 때 유용합니다.
- **시험 포인트:** 매핑 타입 자체를 바꾸거나 Primary Shard 수를 바꿀 때는 `_update_by_query`가 아니라 새 인덱스를 만들어 `_reindex`해야 합니다.

### Metricbeat (시스템·서비스 메트릭 수집기)
- **정의:** 호스트 CPU, 메모리, 디스크 I/O, 네트워크 및 Docker/Kubernetes/PostgreSQL/Nginx 등의 수치 메트릭을 주기적으로 폴링해 ECS 형식으로 Elasticsearch에 전송하는 경량 Beat입니다.
- **운영/아키텍처 맥락:** 로그를 다루는 Filebeat와 짝을 이루어 인프라 가시성을 제공하며, 현대 환경에서는 Elastic Agent의 System/Kubernetes Integration으로 통합 관리되는 추세입니다.
- **시험 포인트:** 메트릭 데이터는 시간이 지남에 따라 수치 롤업(Downsampling)이나 Data Stream ILM을 결합해 장기 저장 비용을 최적화합니다.

---

## 4. Kibana · 클러스터 운영 · 고가용성 · 보안 & SIEM

### Data View (구 Index Pattern)
- **정의:** Kibana가 하나 이상의 Elasticsearch 인덱스·Alias·Data Stream을 와일드카드 패턴(`logs-*`)으로 묶어 시간 필드(`@timestamp`) 기반 탐색과 시각화를 수행하도록 연결하는 설정 객체입니다.
- **운영/아키텍처 맥락:** 인덱스 자체가 아니라 Kibana Saved Object로 존재하며, Runtime Fields를 Data View 수준에서 추가해 실험할 수도 있습니다.
- **시험 포인트:** 새 인덱스를 Elasticsearch에 적재했더라도 Kibana에서 조회·시각화하려면 해당 패턴을 포함하는 Data View가 생성되어 있어야 합니다.

### Kibana Spaces
- **정의:** 하나의 Kibana 인스턴스 내에서 대시보드, 시각화, Data View, Alert 규칙 등의 UI 자산을 부서·팀·테넌트별로 논리적 분리하는 멀티테넌시 UI 기능입니다.
- **운영/아키텍처 맥락:** 마케팅팀과 보안팀이 서로의 대시보드 목록에 방해받지 않고 독립된 작업 공간을 사용할 수 있습니다.
- **시험 포인트:** Spaces는 UI 자산 격리 기능이지 **실제 데이터 접근 보안 경계가 아니므로**, 반드시 Elasticsearch RBAC(인덱스 권한·DLS/FLS)와 함께 적용해야 합니다.

### Kibana Lens & Formula
- **정의:** 드래그앤드롭 기반의 현대적 Kibana 시각화 엔진으로, 내장 **Formula** 수식(`count(kql='...') / count()`)과 Time Shift 비교 기능을 제공합니다.
- **운영/아키텍처 맥락:** 복잡한 Vega/TSVB JSON 코딩 없이도 오류율, P95 지연 추이, 전주 대비 증감률 차트를 신속히 제작합니다.
- **시험 포인트:** 하나의 대시보드에 무거운 시각화 패널을 수십 개 넣고 5초 자동 새로고침을 걸면 검색 스레드 풀이 고갈되므로 패널 수와 주기를 적정화해야 합니다.

### Kibana Alerting & `encryptionKey`
- **정의:** 로그·메트릭 임계치나 쿼리 조건 위반 시 Slack, PagerDuty, Webhook 등의 Connector로 경보를 자동 발송하는 Kibana 내장 경보 엔진입니다.
- **운영/아키텍처 맥락:** 상태 변화 시점 알림(`On status change`) 및 Throttle 설정으로 장애 중 알람 폭풍을 방지합니다.
- **시험 포인트:** 다중 Kibana 인스턴스 운영 시 `kibana.yml`에 동일한 **`xpack.encryptedSavedObjects.encryptionKey`**를 설정하지 않으면 Connector 자격증명 복호화가 실패해 Alerting과 Fleet이 비활성화됩니다.

### Elastic APM & Tail-based Sampling
- **정의:** OpenTelemetry(OTel) 또는 Elastic APM Agent를 통해 분산 마이크로서비스 간 호출 트레이스, DB 쿼리 병목, 예외 스택트레이스를 수집·시각화하는 애플리케이션 성능 모니터링 체계입니다.
- **운영/아키텍처 맥락:** **Tail-based Sampling**은 요청의 모든 Span이 끝난 뒤 오류(5xx)나 고지연 트레이스만 선별해 100% 보존하는 고급 샘플링 전략입니다.
- **시험 포인트:** Tail-based Sampling은 동일 `trace.id`의 Span들을 같은 Collector 메모리에 모아야 하므로 Trace-ID 기반 일관된 로드밸런싱과 충분한 메모리 산정이 필요합니다.

### Node Roles (`master` · `data_*` · `ingest` · `coordinating`)
- **정의:** 클러스터 안정성과 장애 격리를 위해 노드별로 수행할 기능(클러스터 상태 관리, 티어별 데이터 저장, 인제스트 전처리, 쿼리 조율)을 분리 지정하는 `elasticsearch.yml` 설정입니다.
- **운영/아키텍처 맥락:** 대규모 색인·검색 부하나 JVM GC 멈춤이 발생해도 클러스터 조정자가 흔들리지 않도록 **전용 Master-eligible 노드**를 분리하는 것이 정석입니다.
- **시험 포인트:** 전용 `coordinating_only` 노드(`node.roles: []`)는 샤드를 저장하지 않으면서 분산 쿼리 병합(Merge)과 TLS/인증 부하를 분산해 줍니다.

### Master Quorum & Split-Brain 방지
- **정의:** 분산 클러스터가 네트워크 단절 시 두 개의 독립 마스터로 쪼개져 데이터가 분열되는 Split-Brain을 막기 위해, 과반수 정족수($\lfloor N/2 \rfloor + 1$) 투표를 통과한 쪽만 클러스터 상태를 변경하게 하는 합의 메커니즘입니다.
- **운영/아키텍처 맥락:** Elastic 7.x+에서는 Voting Configuration이 자동으로 정족수를 관리합니다.
- **시험 포인트:** Master-eligible 노드가 **2대**일 때 정족수는 2이므로 1대만 장애가 나도 클러스터가 정지합니다. 따라서 프로덕션 Master 노드는 반드시 **최소 3대 이상 홀수**로 구성합니다.

### JVM Heap 50% & 32GB Compressed OOPs 상한
- **정의:** Elasticsearch 노드의 JVM Heap(`-Xms`, `-Xmx`)은 물리 RAM의 50% 이하로 유지하고, 동시에 단일 힙 크기를 32GB 미만(보통 30~31GB)으로 제한해야 한다는 핵심 메모리 사이징 규칙입니다.
- **운영/아키텍처 맥락:** 나머지 50% 이상 RAM은 Lucene의 FST, Doc Values, HNSW 벡터 그래프를 캐싱하는 **OS Page Cache**에 필수이며, 32GB 초과 시 JVM의 Compressed OOPs 압축 포인터가 비활성화되어 오히려 메모리 효율이 떨어집니다.
- **시험 포인트:** 128GB RAM 서버에 단일 ES 노드 힙을 64GB로 주는 것은 대표적 오답이며, 31GB 힙 노드 여러 개로 수평 분할해야 합니다.

### `bootstrap.memory_lock` (Swapping 방지)
- **정의:** OS가 Elasticsearch JVM 힙 메모리를 디스크 스왑 영역으로 내보내는(Swapping) 것을 원천 차단해 극심한 GC 멈춤과 노드 이탈을 막는 설정입니다.
- **운영/아키텍처 맥락:** OS 레벨에서 `swapoff -a`를 실행하거나 `elasticsearch.yml`에 `bootstrap.memory_lock: true`를 설정합니다.
- **시험 포인트:** `bootstrap.memory_lock: true`를 켰을 때 OS의 `LimitMEMLOCK=infinity`(`ulimit -l unlimited`)가 동반되지 않으면 노드 부팅이 실패합니다.

### Circuit Breakers (`parent` · `fielddata` · `request`)
- **정의:** 과도한 집계나 잘못된 쿼리가 JVM Heap을 초과 소진해 노드가 `OutOfMemoryError`로 크래시하기 전에 해당 요청만 즉시 에러(`circuit_breaking_exception`)로 거절해 클러스터를 보호하는 안전장치입니다.
- **운영/아키텍처 맥락:** Real Memory Circuit Breaker(`indices.breaker.total.limit`, 기본 95%)가 실제 힙 점유량을 감시하며 최후 방어선 역할을 합니다.
- **시험 포인트:** Circuit Breaker가 반복 발동할 때 한도(limit)만 높이는 것은 미봉책이며, `fielddata` 오용·과도한 샤드 수·깊은 `terms` 중첩 집계를 교정해야 합니다.

### Disk Watermarks (85% Low · 90% High · 95% Flood Stage)
- **정의:** 데이터 노드의 디스크 포화를 단계적으로 방어하기 위해 샤드 할당 중지(Low 85%) → 샤드 타 노드 이주(High 90%) → 인덱스 읽기 전용 잠금(Flood Stage 95%)을 자동 발동하는 3단계 임계치입니다.
- **운영/아키텍처 맥락:** 95% Flood Stage에 도달하면 클러스터가 `index.blocks.read_only_allow_delete: true` 블록을 걸어 모든 쓰기를 차단합니다.
- **시험 포인트:** 색인이 갑자기 `FORBIDDEN/12/index read-only / allow delete` 에러로 막히면 디스크 95% 초과 때문이며, 디스크 확보 후 블록 해제 여부를 확인해야 합니다.

### Cluster Health (`Green` · `Yellow` · `Red`) & `_cluster/allocation/explain`
- **정의:** 모든 Primary/Replica 할당 완료(**Green**), Primary 정상·일부 Replica 미할당(**Yellow**), 하나 이상의 Primary 유실(**Red**)을 나타내는 클러스터 건전성 지표입니다.
- **운영/아키텍처 맥락:** Yellow나 Red 발생 시 즉각 `GET /_cluster/allocation/explain` API를 호출해 미할당 사유(디스크 부족, 노드 버전 불일치, max_retry 초과)를 파악합니다.
- **시험 포인트:** 1노드 개발 클러스터에서 인덱스 `number_of_replicas`가 `1`이면 Primary와 같은 노드에 Replica를 둘 수 없어 항상 **Yellow** 상태가 됩니다.

### Snapshot & Restore / SLM (Snapshot Lifecycle Management)
- **정의:** 클러스터 데이터를 S3, GCS, Azure, 공유 NFS Repository에 Lucene 세그먼트 단위 증분(Incremental) 방식으로 백업하고 시점 복구하며, SLM으로 스케줄·만료 삭제를 자동화하는 체계입니다.
- **운영/아키텍처 맥락:** Replica와 달리 실수로 인한 인덱스 삭제(`DELETE`), 잘못된 `_update_by_query`, 랜섬웨어로부터 데이터를 복구할 수 있는 유일한 공식 수단입니다.
- **시험 포인트:** 실행 중인 ES 노드의 `/var/lib/elasticsearch` 폴더를 `rsync`나 `tar`로 직접 복사하는 것은 세그먼트 손상을 일으키므로 절대 금지됩니다.

### Shard Allocation Awareness (`zone`)
- **정의:** 노드에 부여된 토폴로지 속성(`node.attr.zone`)을 인식해 Primary Shard와 그에 대응하는 Replica Shard가 서로 다른 가용영역(AZ)이나 랙에 분산 배치되도록 강제하는 기능입니다.
- **운영/아키텍처 맥락:** `cluster.routing.allocation.awareness.attributes: zone` 설정을 통해 단일 AZ 전체 장애 시에도 클러스터가 Red로 빠지지 않게 보호합니다.
- **시험 포인트:** 특정 AZ가 다운되었을 때 남은 한쪽 AZ에 복제본을 과도하게 몰아넣어 과부하가 걸리는 것을 막으려면 `forced_awareness.attributes`를 병행 설정할 수 있습니다.

### Rolling Restart (`allocation.enable: primaries`)
- **정의:** 클러스터 서비스 중단 없이 노드를 한 대씩 순차적으로 패치·재시작하는 운영 절차로, 노드 중지 전 샤드 재할당을 일시 제한해 불필요한 대용량 복제 폭풍을 막습니다.
- **운영/아키텍처 맥락:** `cluster.routing.allocation.enable`을 `primaries`(또는 `none`)로 바꾼 뒤 1대 재시작하고, 복귀 후 반드시 **`all`로 원복**하고 Green을 확인한 뒤 다음 노드로 진행합니다.
- **시험 포인트:** Rolling Restart 후 `allocation.enable: all` 복원을 누락하면 이후 장애 시 새 Replica가 할당되지 않아 클러스터가 영구 Yellow에 머뭅니다.

### CCR (Cross-Cluster Replication) vs CCS (Cross-Cluster Search)
- **정의:** **CCR**은 원격 Leader 클러스터 데이터를 Follower 클러스터로 비동기 연속 복제하는 DR/로컬 읽기 최적화 기술이고, **CCS**는 데이터 복제 없이 여러 원격 클러스터를 실시간 연합 검색하는 기술입니다.
- **운영/아키텍처 맥락:** 액티브-패시브 재해복구(DR)에는 CCR이, 국가별 데이터 주권 준수로 원시 데이터를 이동하지 않고 중앙 대시보드만 조회할 때는 CCS가 적합합니다.
- **시험 포인트:** CCR Follower 인덱스는 읽기 전용이며, Leader 장애 시 쓰기를 재개하려면 명시적인 Unfollow/Promote 절차가 필요합니다.

### Dual TLS (`9300` Transport mTLS vs `9200` HTTP HTTPS)
- **정의:** Elasticsearch의 노드 간 내부 통신 계층(9300 포트)과 외부 클라이언트 REST API 통신 계층(9200 포트)에 각각 독립적으로 적용되는 암호화 및 인증서 검증 계층입니다.
- **운영/아키텍처 맥락:** 9300 Transport 계층은 상호 인증(mTLS)을 통해 승인된 인증서를 가진 노드만 클러스터에 조인하도록 엄격히 제한합니다.
- **시험 포인트:** 9200 HTTP만 TLS를 켜고 9300 Transport를 평문으로 두면 내부망 침투 공격자가 가짜 노드를 조인시켜 전체 샤드 데이터를 탈취할 수 있습니다.

### RBAC · DLS (Document-Level Security) · FLS (Field-Level Security)
- **정의:** Role 기반 접근 제어(RBAC)를 인덱스 단위를 넘어 **문서 행 단위(DLS, Query DSL 조건)**와 **필드 열 단위(FLS, grant/except 목록)**까지 세밀하게 통제하는 Elastic 보안 기능입니다.
- **운영/아키텍처 맥락:** 멀티테넌트 로그나 인사/급여 통합 인덱스에서 물리적 인덱스를 쪼개지 않고도 부서·직급별 열람 범위를 정확히 격리합니다.
- **시험 포인트:** 마이크로서비스나 파이프라인 연동에는 공유 비밀번호 대신 스코프와 만료일이 제한된 **API Key**를 발급해야 유출 피해를 최소화합니다.

### SSO Realms (`SAML` · `OIDC` · `PKI` · `native`)
- **정의:** Okta, Entra ID, LDAP 등 외부 기업 ID 공급자(IdP)와 연동해 사용자 인증을 위임하고 IdP 그룹을 Elastic Role에 자동 매핑하는 인증 체인(`authc.realms`)입니다.
- **운영/아키텍처 맥락:** `order` 숫자가 낮은 Realm부터 순차 평가되며, IdP 장애 시를 대비해 최소 권한의 비상용 `native`/`file` 계정을 유지합니다.
- **시험 포인트:** 중앙 IdP(SAML/OIDC)를 연동하면 직원 퇴사 시 IdP 비활성화만으로 Kibana 접근이 즉시 차단되어 보안 감사 결함을 방지할 수 있습니다.

### Elastic Security SIEM · EQL (Event Query Language) & Audit Logging
- **정의:** ECS 표준 보안 로그 위에서 위협 탐지 규칙을 실행하고, **`EQL`의 시간 순서 시퀀스(`sequence by`)**로 다단계 침해 공격을 상관 분석하며, 클러스터 내부 접근·권한 변경 이력을 Audit Log로 남기는 보안 운영 체계입니다.
- **운영/아키텍처 맥락:** 단일 로그인 실패 같은 단순 KQL 알람의 오탐 폭주를 줄이고, "의심 프로세스 실행 → 권한 상승 → 외부 C2 접속" 같은 연쇄 공격 흐름을 정확히 포착합니다.
- **시험 포인트:** EQL `sequence` 규칙이 동작하려면 이벤트들이 공통 조인 키(`host.id`, `user.name`)와 ECS `event.category` 규격을 갖추고 있어야 합니다.

### API Key Authentication (`_security/api_key`)
- **정의:** 외부 애플리케이션, Logstash, Elastic Agent, CI/CD 파이프라인이 사람 계정의 비밀번호 대신 만료 기한과 최소 권한 Role 스코프가 내장된 토큰으로 Elasticsearch에 인증하는 방식입니다.
- **운영/아키텍처 맥락:** `elastic` 슈퍼유저 자격증명을 여러 서버 설정 파일에 뿌리는 위험을 없애고, 서비스별 개별 폐기(Revocation)와 감사를 가능하게 합니다.
- **시험 포인트:** API Key는 생성한 시점의 사용자 권한과 키 자체에 명시된 Role Descriptor의 교집합 권한만 가질 수 있습니다.

### Adaptive Replica Selection (ARS)
- **정의:** Coordinating Node가 검색 요청을 보낼 때 단순히 Primary와 Replica를 순차 라운드로빈으로 고르지 않고, 각 노드의 응답 시간·큐 길이·스레드 풀 부하를 실시간 추적해 가장 여유로운 노드의 샤드로 자동 라우팅하는 기능입니다.
- **운영/아키텍처 맥락:** 특정 데이터 노드에 GC 멈춤이나 디스크 경합이 발생했을 때 전체 검색 P99 지연이 동반 상승하는 Tail Latency 전파를 억제합니다.
- **시험 포인트:** Elastic 7.0+부터 기본 활성화(`cluster.routing.use_adaptive_replica_selection: true`)되어 검색 안정성을 높여 줍니다.

### `_cat` API & Cluster Task Management (`_tasks`)
- **정의:** `_cat/nodes`, `_cat/indices`, `_cat/shards`, `_cat/thread_pool`처럼 사람이 읽기 쉬운 표 형태로 클러스터 상태를 즉시 점검하는 진단 API와, 장시간 비동기 작업(`_reindex`, `_update_by_query`)을 추적·취소하는 `_tasks` API입니다.
- **운영/아키텍처 맥락:** `wait_for_completion=false`로 백그라운드 재색인을 던진 뒤 Task ID로 진행률을 모니터링하거나 폭주 쿼리를 `_tasks/<id>/_cancel`로 강제 중단합니다.
- **시험 포인트:** 장애 트러블슈팅 시 `?v`(헤더 표시)와 `?s=...`(정렬) 파라미터를 결합하면 문제 샤드와 노드를 수초 내에 특정할 수 있습니다.

### Kibana Dashboard Drilldowns
- **정의:** 하나의 요약 대시보드 차트에서 특정 데이터 포인트를 클릭했을 때, 현재 선택된 필터와 시간 범위를 그대로 유지한 채 상세 원인 대시보드나 외부 URL(예: Jira, APM Trace)로 즉시 이동하게 연결하는 인터랙션 기능입니다.
- **운영/아키텍처 맥락:** 단일 거대 대시보드에 50개 차트를 몰아넣어 클러스터를 느리게 만드는 대신, Overview → Service Detail → Raw Logs/Trace 계층형 탐색을 가능하게 합니다.
- **시험 포인트:** 대시보드 성능 최적화와 운영자 MTTR(평균 복구 시간) 단축을 동시에 달성하는 Kibana UI 설계 모범 사례입니다.
