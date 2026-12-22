# Domain 1: Elasticsearch 코어 · 인덱싱 (25%)

**Domain 1 (25%)**은 Elasticsearch의 심장부인 **Apache Lucene 내부 저장 구조, 분산 샤드 및 라우팅 메커니즘, 정교한 매핑과 한국어 Nori 텍스트 분석(Analysis), 그리고 시계열 대용량 데이터를 자동으로 최적화하는 Data Streams 및 ILM(Index Lifecycle Management)**을 다룹니다. 모든 성능 튜닝과 장애 예방의 출발점이 바로 이 도메인입니다.

> **핵심 포인트:** Elasticsearch는 스키마리스(Schemaless)가 아니라 **Schema-on-Write(쓰기 시점 엄격한 매핑)** 엔진입니다. 데이터가 들어오는 순간 분석기(Analyzer)와 매핑 타입이 역색인과 Doc Values의 물리적 구조를 결정하며, 한번 생성된 Primary Shard 수와 필드 타입은 제자리에서 바꿀 수 없습니다.

---

## 1. Inverted Index, Doc Values & Lucene Segment 수명주기

### 1.1 Inverted Index(역색인) vs Forward Index vs Doc Values

일반적인 관계형 DB나 문서 저장소가 **문서 ID → 포함된 단어 목록(Forward Index)** 순으로 저장하는 반면, Elasticsearch의 전문 검색(`text`) 필드는 **단어(Term) → 해당 단어가 등장한 문서 ID 목록(Postings List) 및 위치 정보**로 매핑된 **Inverted Index(역색인)**를 구축합니다.

여기에 더해 용어 사전(Term Dictionary) 전체를 메모리에 올리지 않고 prefix 트리 기반의 **FST(Finite State Transducers) Term Index**를 메모리에 캐싱해, 수억 개 용어 중에서도 단 몇 번의 디스크 시크만으로 해당 Term의 오프셋을 찾아냅니다.

반면 정렬(`sort`), 집계(`aggs`), 스크립팅(`Painless`) 작업은 "특정 문서 ID 집합이 가진 필드 값이 무엇인가?"를 빠르게 읽어야 하므로 역색인이 비효율적입니다. 이를 위해 `keyword`, 숫자, `date`, `ip`, `boolean` 필드에는 색인 시점에 디스크 기반 열 지향(Columnar) 저장소인 **Doc Values**가 자동으로 함께 생성됩니다.

| 저장 구조 | 대상 필드 타입 | 물리적 저장 위치 & 캐시 | 주 용도 | 주요 제약 및 주의사항 |
| :--- | :--- | :--- | :--- | :--- |
| **Inverted Index (+ FST)** | `text`, `keyword`, 숫자 등 (기본 활성) | 디스크 세그먼트 + **FST만 JVM Heap** 상주 | 전문 검색(`match`), 정확 일치(`term`), 범위(`range`) | 정렬·집계에 직접 쓰기 부적합; `index: false` 설정 시 미생성 |
| **Doc Values** | `keyword`, 숫자, `date`, `ip`, `boolean` (`text` 제외) | **디스크 저장 + OS Page Cache** 활용 (JVM Heap 비점유) | 정렬(`sort`), 버킷/메트릭 집계(`aggs`), 스크립트 | `text` 필드에는 생성되지 않음; 집계 안 쓰는 `keyword`는 `doc_values: false`로 디스크 절약 |
| **Fielddata** | `text` 필드 (기본 `false`) | **JVM Heap 메모리에 런타임 로드** | (비권장) `text` 필드의 정렬·집계 | 활성화 시 힙 메모리 폭발 및 Circuit Breaker 장애의 주범 → `.keyword` 서브필드 사용 권장 |
| **`_source`** | 원본 JSON 문서 전체 | 디스크 저장 (압축) | 검색 결과 반환, **Reindex**, 부분 업데이트(`_update`), Highlight | 용량 절약을 위해 `_source: {enabled: false}` 설정 시 **`_reindex`와 `_update` 영구 불가** |

> **시험 함정:** "로그의 `message`(`text` 타입) 필드로 `terms` 집계를 실행했더니 `Fielddata is disabled on text fields` 에러가 발생했다. 해결책은?"이라는 문제에서 **`fielddata: true`를 켠다**는 보기는 힙 OOM을 유발하는 대표적인 오답 함정입니다. 정답은 **`message.keyword` 서브필드를 사용하거나 `text` 대신 `keyword`로 매핑해 Doc Values를 활용**하는 것입니다.

### 1.2 Lucene Segment 불변성 · Refresh · Translog · Flush

Elasticsearch의 단일 샤드는 실제로 하나의 독립된 **Apache Lucene 인덱스**이며, 내부적으로 여러 개의 불변(Immutable) **Lucene Segment**들로 구성됩니다. 세그먼트가 불변이라는 특성은 Lock 없는 동시 읽기, OS Page Cache의 극대화, 높은 압축률이라는 엄청난 장점을 제공하지만, 동시에 독특한 쓰기·삭제 수명주기를 만듭니다.

1. **색인(Index) 요청 & In-Memory Buffer + Translog:**
   - 클라이언트가 문서를 색인하면 메모리 내 **Indexing Buffer**에 기록되는 동시에, 장애 복구용 추가 전용 로그 파일인 디스크 **Translog(Transaction Log)**에도 기록됩니다.
   - 이 시점까지는 메모리에만 있어 아직 검색 결과에 나타나지 않습니다.
2. **Refresh (준실시간 검색 가시화 — 기본 1초):**
   - `index.refresh_interval`(기본값 `1s`)마다 Indexing Buffer의 내용이 새로운 **Lucene Segment**로 변환되어 **OS Page Cache**에 올라갑니다. (비용이 큰 디스크 `fsync`는 수행하지 않음)
   - 이 순간부터 문서가 검색 가능(Searchable)해지므로 Elasticsearch를 **Near Real-Time(NRT)** 검색 엔진이라 부릅니다.
3. **Update 및 Delete의 실제 동작 (`.del` 톰스톤):**
   - 세그먼트는 불변이므로 기존 문서를 제자리 수정·삭제할 수 없습니다.
   - **삭제:** 해당 세그먼트와 매핑된 `.del` 파일에 삭제 마킹(Tombstone)만 기록하고, 검색 시 필터링합니다.
   - **업데이트:** 기존 문서를 `.del` 마킹한 뒤, 새 버전 문서를 새 세그먼트에 추가(Append)합니다.
4. **Flush (내구성 확정 — Translog `fsync` 및 절단):**
   - Translog가 일정 크기(기본 512MB)에 도달하거나 30분 주기가 되면 **Flush**가 발생합니다.
   - 메모리/캐시에 있던 모든 세그먼트를 디스크에 **`fsync`**해 물리적으로 영구 저장하고 Lucene 커밋 포인트를 기록한 뒤, 이전 Translog를 비워(Truncate) 공간과 재시작 복구 시간을 줄입니다.
5. **Background Segment Merge (병합):**
   - 수많은 작은 세그먼트가 쌓이면 검색 팬아웃과 파일 디스크립터 부담이 커지므로, 백그라운드 병합 스레드가 작은 세그먼트들을 큰 세그먼트로 합치면서 `.del` 마킹된 삭제 문서를 물리적으로 최종 제거합니다.

```json
// 대량 초기 데이터 적재(Bulk Ingestion) 전 일시적 최적화 설정
PUT /logs-bulk-load/_settings
{
  "index": {
    "refresh_interval": "-1",
    "number_of_replicas": 0
  }
}
// 적재 완료 후 반드시 정상 운영 값으로 복원!
PUT /logs-bulk-load/_settings
{
  "index": {
    "refresh_interval": "1s",
    "number_of_replicas": 1
  }
}
```

> **실무 팁:** `POST /my-index/_refresh`나 `?refresh=wait_for`는 테스트 코드나 즉각 가시성이 필수인 트랜잭션에 유용하지만, 일반 로그 색인 요청마다 `?refresh=true`를 붙이면 1건마다 세그먼트가 생성되어 클러스터가 수 분 내에 마비됩니다.

---

## 2. Primary & Replica Shard 분산 · 라우팅 · 동시성 제어

### 2.1 Primary Shard vs Replica Shard 비교 및 샤드 사이징

| 구분 | Primary Shard | Replica Shard |
| :--- | :--- | :--- |
| **핵심 역할** | 쓰기(색인/업데이트/삭제)의 1차 진입점 + 읽기 처리 | Primary의 완전한 복제본; 읽기/검색 분산 + 장애 시 Primary 승격 |
| **생성 후 수량 변경** | **직접 변경 불가** (`_split`, `_shrink`, `_reindex`로 새 인덱스 생성 필요) | **동적 변경 가능** (`PUT /_settings`로 언제든 0 → N 변경 가능) |
| **배치 원칙** | 클러스터 내 데이터 노드에 고르게 분산 | **동일한 번호의 Primary와 같은 노드에 절대 배치되지 않음** |
| **과다 할당 시 문제** | 오버샤딩(Oversharding): 힙 낭비, Cluster State 비대화, 검색 병렬 스레드 경합 | 쓰기 복제 네트워크·디스크 I/O 증가 (Replica 1개면 저장 공간 2배) |

- **샤드 사이징 황금률:**
  - 샤드 1개당 권장 크기는 **10 GB ~ 50 GB**입니다(검색 지연이 중요한 경우 10~30GB, 시계열 로그 저장 위주는 30~50GB).
  - 노드당 총 샤드 수는 **JVM Heap 1GB당 20개 이하**로 유지해야 합니다. (예: 30GB 힙 노드 → 최대 600샤드 이내 권장).
  - 데이터량이 500MB밖에 안 되는 작은 인덱스 100개를 기본 1~5개 샤드로 쪼개면 클러스터에 수백 개의 100MB짜리 초소형 샤드(Small Shards)가 생겨 힙 메모리와 검색 성능을 갉아먹습니다.

### 2.2 문서 라우팅(`_routing`)과 Write / Read 분산 실행 경로

문서가 어느 Primary Shard에 저장될지는 다음 결정론적 공식으로 계산됩니다.

$$\text{shard\_num} = \text{hash}(\text{\_routing}) \pmod{\text{number\_of\_primary\_shards}}$$

기본적으로 `_routing` 값은 문서의 `_id`입니다. 그래서 Primary Shard 수(`number_of_primary_shards`)를 인덱스 생성 후 마음대로 바꿀 수 없는 것입니다(모듈러 연산 결과가 전부 어긋나 기존 문서를 찾을 수 없게 됨).

- **커스텀 라우팅(`?routing=tenant_A`):** 멀티테넌트 환경에서 특정 고객사 문서를 모두 같은 샤드에 모아두면, 검색 시 `?routing=tenant_A`를 넘겨 전체 20개 샤드 대신 **단 1개 샤드만 조회**해 성능을 극대화할 수 있습니다. 단, 특정 대형 테넌트에 데이터가 쏠리는 **Shard Skew(핫스팟)** 위험을 주의해야 합니다.
- **Write (색인) 경로:**
  1. 클라이언트가 Coordinating Node(아무 노드나 가능)에 색인 요청 전송.
  2. Coordinating Node가 `_routing` 해시로 대상 Primary Shard가 있는 Data Node 계산 후 전달.
  3. Primary Shard가 로컬 유효성 검증 및 색인 실행 후, 모든 **In-Sync Replica(ISR)**에 병렬 복제 요청.
  4. `wait_for_active_shards`(기본 `1`, 즉 Primary만 활성 시 허용 또는 `all` 설정 가능) 조건이 충족되고 Replica 응답이 오면 클라이언트에 성공 반환.
- **Read (검색: Query Then Fetch) 경로:**
  1. **Query Phase:** Coordinating Node가 인덱스의 모든 샤드(Primary 또는 Replica 중 라운드로빈/Adaptive Replica Selection으로 선택)에 쿼리를 팬아웃. 각 샤드는 로컬 상위 `from + size`개의 `(문서 ID, _score)` 정렬 리스트만 반환.
  2. **Merge & Fetch Phase:** Coordinating Node가 모든 샤드의 결과를 병합해 글로벌 상위 `size`개를 추린 뒤, 실제 필요한 문서 ID에 대해서만 해당 샤드에 `_source`를 요청(Fetch)해 최종 반환.

### 2.3 낙관적 동시성 제어 (`_seq_no` & `_primary_term`)

분산 환경에서 두 워커가 같은 문서(예: 재고 `count: 10`)를 동시에 읽어 각각 `9`와 `8`로 덮어쓰면 **Lost Update**가 발생합니다. Elasticsearch 7+/8+에서는 구형 `_version` 대신 **`if_seq_no`와 `if_primary_term`** 파라미터로 엄격한 낙관적 동시성 제어(OCC)를 제공합니다.

```http
PUT /inventory/_doc/item-101?if_seq_no=14&if_primary_term=2
{
  "stock": 9
}
```
다른 요청이 먼저 수정해 `_seq_no`가 `15`로 증가했다면 위 요청은 **`409 Conflict`**를 반환하며 안전하게 충돌을 방어합니다.

---

## 3. Mappings, Dynamic Templates & 한국어 Nori 분석기

### 3.1 Explicit Mapping vs Dynamic Mapping & Mapping Explosion 방어

JSON 문서가 사전에 정의되지 않은 새 필드를 포함할 때 `dynamic` 설정에 따라 Elasticsearch의 동작이 달라집니다.

| `dynamic` 설정 값 | 동작 방식 | 미정의 필드 검색 가능 여부 | `_source` 저장 여부 | 실무 권장 환경 |
| :--- | :--- | :---: | :---: | :--- |
| **`true`** (기본값) | 새 필드를 자동 추론해 매핑에 즉시 추가 | 가능 | 저장됨 | 초기 프로토타입, 필드가 고정된 안정적 앱 |
| **`false`** | 새 필드를 매핑에 추가하지 않고 색인에서 무시 | **불가** | **저장됨** | 비정형 추가 메타데이터는 보존하되 검색은 안 할 때 |
| **`strict`** | 미정의 필드가 들어오면 `strict_dynamic_mapping_exception` 예외 발생 및 색인 거부 | 거부됨 | 거부됨 | 금융·결제·엄격한 스키마 거버넌스가 필요한 프로덕션 |
| **`runtime`** | 매핑에는 추가되나 색인하지 않고 쿼리 시 _source에서 동적 계산 | 가능 (느림) | 저장됨 | 탐색용 로그에서 즉석 검색 유연성이 필요할 때 |

- **Mapping Explosion(매핑 폭발) 방어:** 쿠버네티스 Pod 라벨이나 사용자 임의 JSON 헤더처럼 키가 수만 개로 불어나는 필드를 그대로 `dynamic: true`로 받으면 `index.mapping.total_fields.limit`(기본 1,000개)을 초과하고, 클러스터 상태(Cluster State)가 비대해져 Master 노드 장애를 일으킵니다. 해결책은 해당 상위 객체에 **`"type": "flattened"`**를 지정하는 것입니다. `flattened`는 하위 모든 키-값을 단일 필드의 `keyword`처럼 평탄화해 색인하므로 필드 수가 1개로 고정됩니다.

### 3.2 `text` vs `keyword` & Multi-fields

| 비교 항목 | `text` 타입 | `keyword` 타입 |
| :--- | :--- | :--- |
| **Analyzer 통과 여부** | **통과함** (토큰 분할, 소문자화, 형태소 분석) | **통과 안 함** (문자열 원문 그대로 단일 토큰 저장, Normalizer만 선택 가능) |
| **적합한 쿼리** | `match`, `match_phrase`, `multi_match` (전문 검색) | `term`, `terms`, `prefix`, `wildcard` (정확 일치) |
| **정렬 및 집계** | 기본 불가 (`fielddata` 비활성) | **최적화됨** (`Doc Values` 자동 활성) |
| **실무 표준 패턴** | 본문(`description`, `message`)에 사용 | 상태코드(`status`), ID, 태그, 이메일에 사용; 둘 다 필요하면 **`fields.keyword` Multi-field** 활용 |

```json
PUT /orders
{
  "mappings": {
    "dynamic": "strict",
    "properties": {
      "order_id": { "type": "keyword" },
      "customer_note": {
        "type": "text",
        "analyzer": "nori_custom",
        "fields": {
          "keyword": { "type": "keyword", "ignore_above": 256 }
        }
      },
      "raw_headers": { "type": "flattened" },
      "created_at": { "type": "date" }
    }
  }
}
```

### 3.3 Custom Analyzer 3단계 파이프라인 & 한국어 Nori

Elasticsearch의 모든 **Analyzer**는 정확히 3단계 파이프라인으로 구성됩니다.

1. **Character Filters (0개 이상):** Tokenizer 이전에 문자 스트림을 전처리합니다. (예: `html_strip`으로 `<b>에러</b>`에서 태그 제거, `mapping`으로 `&` → ` and ` 치환)
2. **Tokenizer (정확히 1개 필수):** 문자 스트림을 개별 토큰(단어)으로 분할하고 위치(offset)를 기록합니다. (예: `standard`, `whitespace`, `keyword`, `nori_tokenizer`)
3. **Token Filters (0개 이상):** 분할된 토큰 스트림을 가공·제거·확장합니다. (예: `lowercase`, `stop`, `synonym_graph`, `asciifolding`, `nori_part_of_speech`)

#### 한국어 검색의 핵심: `analysis-nori` 플러그인

기본 `standard` 분석기는 한국어를 공백·기호 단위로만 자르기 때문에 `"삼성전자에서"`와 `"삼성전자"`를 서로 다른 토큰으로 취급해 검색이 실패합니다. 따라서 한국어 전문 검색에는 반드시 **Nori(`analysis-nori`)**를 사용해야 합니다.

- **`nori_tokenizer`의 `decompound_mode` 3가지 옵션 (시험 단골):**
  - `none`: 복합명사를 분해하지 않음 (`"삼성전자"` → `["삼성전자"]`)
  - `discard`: 복합명사를 어근으로 분해하고 원형은 버림 (`"삼성전자"` → `["삼성", "전자"]`) → `"삼성전자"` 정확 구문 검색이 약해질 수 있음
  - **`mixed` (실무 권장):** 원형과 분해된 어근을 모두 동일 위치에 저장 (`"삼성전자"` → `["삼성전자", "삼성", "전자"]`) → 정밀도와 재현율(Recall)을 동시에 확보
- **`nori_part_of_speech` 필터:** 조사(`J`), 어미(`E`), 구두점 등 검색 가치가 없는 품사 태그를 불용어처럼 제거해 인덱스 크기와 노이즈를 줄입니다.
- **`nori_readingform` 필터:** 한자어(`韓國`)를 한글 독음(`한국`)으로 변환해 한자/한글 혼용 검색을 지원합니다.
- **사용자 사전(`user_dictionary`):** 사내 서비스명, 신조어(`쿠버네티스`, `엘라스틱서치`)가 엉뚱하게 쪼개지지 않도록 등록합니다.

```json
PUT /korean-docs
{
  "settings": {
    "analysis": {
      "tokenizer": {
        "ko_nori_tokenizer": {
          "type": "nori_tokenizer",
          "decompound_mode": "mixed",
          "discard_punctuation": true
        }
      },
      "filter": {
        "ko_pos_filter": {
          "type": "nori_part_of_speech",
          "stoptags": ["E", "IC", "J", "MAG", "MAJ", "MM", "SP", "SSC", "SSO", "SC", "SE", "XPN", "XSA", "XSN", "XSV", "UNA", "NA", "VSV"]
        }
      },
      "analyzer": {
        "ko_nori_analyzer": {
          "type": "custom",
          "char_filter": ["html_strip"],
          "tokenizer": "ko_nori_tokenizer",
          "filter": ["ko_pos_filter", "nori_readingform", "lowercase"]
        }
      }
    }
  }
}
```

> **검증 필수:** 분석기를 설정한 뒤에는 반드시 `POST /korean-docs/_analyze` API를 호출해 `"삼성전자 클라우드에서 장애 발생"` 입력이 어떤 토큰들로 쪼개지는지 눈으로 확인해야 합니다.

---

## 4. Index Templates, Alias, Reindex & Data Streams

### 4.1 Composable Index Templates (`_component_template` + `_index_template`)

Elastic 7.8+ / 8.x의 표준 템플릿 체계는 재사용 가능한 조각(**Component Template**)을 만들고 이를 조합(**Index Template**)하는 구조입니다.

- **`_component_template`:** 공통 `settings`(샤드 수, ILM 정책, Nori 분석기)나 공통 `mappings`(ECS 기본 필드)를 모듈 단위로 저장.
- **`_index_template`:** `index_patterns`(예: `["logs-app-*"]`), `priority`(숫자가 클수록 우선, 충돌 시 단일 최고 priority만 적용), `composed_of`(컴포넌트 목록)를 지정.
- **중요 제약:** 템플릿을 수정해도 **이미 존재하는 인덱스에는 소급 적용되지 않으며**, 이후 새로 생성되거나 Rollover되는 인덱스부터 적용됩니다.

### 4.2 Index Alias 무중단 전환 & Filtered Alias

애플리케이션은 절대 물리 인덱스명(`products_v1`)을 직접 하드코딩하지 말고 논리 별칭(`products_read`, `products_write`)을 바라보아야 합니다.

- **무중단 원자적 스왑(Atomic Swap):** 스키마 변경 시 `products_v2`를 만들어 `_reindex`로 데이터를 채운 뒤, 단일 `POST /_aliases` 호출 안에 `remove`와 `add`를 함께 넣어 검색 단절 0초를 달성합니다.
- **Filtered Alias:** 하나의 인덱스 위에 `"filter": {"term": {"tenant_id": "acme"}}`를 건 Alias를 만들어 논리적 뷰를 분리할 수 있습니다. (단, 엄격한 보안 격리에는 RBAC + DLS를 함께 사용해야 함)

```json
POST /_aliases
{
  "actions": [
    { "remove": { "index": "products_v1", "alias": "products_read" } },
    { "add":    { "index": "products_v2", "alias": "products_read" } }
  ]
}
```

### 4.3 Data Streams (시계열 Append-Only 전용 구조)

로그, 메트릭, APM 트레이스처럼 **한번 기록되면 수정되지 않고 `@timestamp` 순으로 계속 추가(Append-Only)**되는 시계열 데이터에는 일반 인덱스+Alias 수동 관리 대신 **Data Stream**을 쓰는 것이 정석입니다.

- **구조:** 하나의 Data Stream(예: `logs-nginx-prod`) 뒤에는 여러 개의 숨김 **Backing Indices**(`.ds-logs-nginx-prod-2026.12.22-000001`, `000002`...)가 생성됩니다.
- **동작 규칙:**
  - 모든 쓰기(`POST /logs-nginx-prod/_doc` 또는 `_bulk`의 `op_type: create`)는 자동으로 가장 최신 **Write Index**로 라우팅됩니다.
  - 모든 검색은 모든 Backing Indices를 자동 횡단 검색합니다.
  - 반드시 템플릿에 `"data_stream": {}`가 선언되어 있어야 하며, 모든 문서에 **`@timestamp`** 필드가 필수입니다.
  - 과거 Backing Index의 문서를 일반 `_update`나 `_delete`로 직접 고칠 수 없습니다(시계열 불변성).

### 4.4 Reindex API (`_reindex`)

기존 인덱스의 필드 타입 변경(`keyword` → `ip`)이나 Primary Shard 수 변경이 필요할 때 사용합니다.

```json
POST /_reindex?slices=auto&wait_for_completion=false
{
  "source": {
    "index": "orders-v1",
    "query": { "range": { "created_at": { "gte": "2026-01-01" } } }
  },
  "dest": {
    "index": "orders-v2",
    "pipeline": "normalize_orders_pipeline"
  },
  "conflicts": "proceed"
}
```
- `slices=auto`: Primary Shard 수에 맞춰 내부적으로 병렬 스크롤·색인을 수행해 속도를 수배 향상시킵니다.
- `wait_for_completion=false`: HTTP 타임아웃을 피하기 위해 비동기 Task ID를 받고 `GET /_tasks/<task_id>`로 진행률을 추적합니다.

---

## 5. ILM (Index Lifecycle Management): Hot · Warm · Cold · Frozen

시계열 데이터의 80~90%는 며칠만 지나도 조회 빈도가 급락합니다. ILM은 데이터를 액세스 빈도와 SLA에 맞춰 비용 효율적인 스토리지 계층(Data Tiers)으로 자동 이동·압축·삭제합니다.

| ILM 단계 | 대상 노드 티어 (`node.roles`) | 핵심 수행 액션 (Actions) | 비즈니스 목적 및 비용 효과 |
| :--- | :--- | :--- | :--- |
| **1. Hot** | `data_hot` (고성능 NVMe SSD, 고CPU/RAM) | **`rollover`** (`max_primary_shard_size: 50gb`, `max_age: 7d`, `max_docs`) | 활발한 쓰기·실시간 대시보드 처리; 균일한 샤드 크기 유지 |
| **2. Warm** | `data_warm` (대용량 일반 SSD/HDD) | `set_priority`(낮춤) → `readonly` → **`shrink`**(샤드 축소) → **`force_merge`**(`max_num_segments: 1`) | 더 이상 쓰기가 없는 최근 데이터 압축; 세그먼트·샤드 수 70~90% 절감 |
| **3. Cold** | `data_cold` (저가 대용량 스토리지) | Replica `0` 전환 + **`searchable_snapshot`** (Full Mount, 로컬 캐시 유지) | S3/GCS 스냅샷을 기반으로 복제본 없이도 빠른 감사 조회 유지 (디스크 50%+ 추가 절감) |
| **4. Frozen** | `data_frozen` (최소 로컬 캐시 + 오브젝트 스토리지) | **`searchable_snapshot`** (Partial Mount, 온디맨드 블록 페치) | 수년 치 규정 준수 아카이브를 SSD 대비 80~90% 저렴하게 직접 검색 가능 상태로 보관 |
| **5. Delete** | - | **`delete`** (옵션: `wait_for_snapshot`) | 보존 기한(`min_age: 365d`) 만료 시 디스크 고갈 방지를 위해 안전 파기 |

### ILM 실전 정책 예시 및 함정 방지

```json
PUT /_ilm/policy/logs_standard_policy
{
  "policy": {
    "phases": {
      "hot": {
        "actions": {
          "rollover": {
            "max_primary_shard_size": "50gb",
            "max_age": "7d"
          },
          "set_priority": { "priority": 100 }
        }
      },
      "warm": {
        "min_age": "7d",
        "actions": {
          "set_priority": { "priority": 50 },
          "shrink": { "number_of_shards": 1 },
          "force_merge": { "max_num_segments": 1 }
        }
      },
      "cold": {
        "min_age": "30d",
        "actions": {
          "searchable_snapshot": { "snapshot_repository": "s3_archive_repo" }
        }
      },
      "delete": {
        "min_age": "365d",
        "actions": {
          "delete": {}
        }
      }
    }
  }
}
```

> **시험 함정 3가지:**
> 1. **`min_age` 기준 시점:** Warm/Cold/Delete의 `min_age`는 인덱스 최초 생성 시점이 아니라 **Rollover가 완료된 시점(또는 생성 시점 설정)**을 기준으로 계산되므로, Rollover가 일어나지 않으면 다음 Phase로 넘어가지 않습니다.
> 2. **쓰기 중인 인덱스에 `force_merge` 금지:** `force_merge`는 오직 더 이상 문서가 들어오지 않는 `readonly` 인덱스(Warm 단계)에만 실행해야 합니다. Hot 인덱스에 걸면 극심한 디스크 I/O 경합으로 색인이 멈춥니다.
> 3. **ILM 정체 진단:** 정책이 예상대로 안 움직일 때는 `GET /my-index/_ilm/explain` API로 현재 step과 에러 메시지를 확인하며, 기본 폴링 주기 `indices.lifecycle.poll_interval`이 **10분**임도 기억해야 합니다.


---

## 6. 실전 트러블슈팅 & 샤드·매핑 시나리오 랩

### 6.1 `_split` vs `_shrink` vs `_reindex` 선택 매트릭스

기존 인덱스의 Primary Shard 수를 바꿔야 할 때 상황에 따른 최적 API 선택 기준입니다.

| 변환 방법 | 방향 및 조건 | 전제 조건 (Prerequisites) | 실무 활용 시나리오 |
| :--- | :--- | :--- | :--- |
| **`_shrink`** | **축소만 가능** (기존 샤드 수의 약수로만: 12 → 6, 4, 3, 2, 1) | 인덱스가 `read_only`이고 **모든 Primary/Replica 중 한 세트 전체가 단일 노드에 존재**해야 함 (`allocation.require._name`) | Warm 단계에서 6개 샤드 인덱스를 1개 샤드로 압축해 힙·오버헤드 83% 절감 |
| **`_split`** | **확장만 가능** (기존 샤드 수의 배수로만: 2 → 4, 6, 8...) | `index.number_of_routing_shards`가 목표 샤드 수의 배수로 사전 설정되어 있어야 하며, 인덱스가 `read_only`여야 함 | 향후 급증에 대비해 초기 생성 시 `number_of_routing_shards: 30`, `number_of_shards: 5`로 열어둔 인덱스 확장 |
| **`_reindex`** | **임의 수량 변경** (5 → 7, 10 → 3 등 자유) + **매핑 타입 변경 동시 가능** | 원본 인덱스의 **`_source: true`** 필수, 새 타겟 인덱스 사전 생성 필요 | `keyword`를 `ip`로 바꾸거나, 소수 약수/배수 제약 없이 샤드 수를 자유롭게 재설계할 때 |

### 6.2 세그먼트 병합(`_forcemerge`), Translog 및 I/O 쓰로틀링

- **Segment Merge 비용과 대용량 색인:** Lucene은 작은 세그먼트가 많아지면 검색 시 모든 세그먼트를 순회하느라 속도가 느려지므로 백그라운드에서 TieredMergePolicy로 세그먼트를 합칩니다. 대량 색인 중 디스크 대역폭이 병목이라면 SSD/NVMe 환경 기준 `indices.store.throttle` 기본 제한이 해제되어 있는지 확인하고, 반대로 HDD 환경에서는 병합 I/O가 검색을 방해하지 않도록 주의합니다.
- **Force Merge의 정확한 용법:**
  ```http
  POST /logs-warm-000005/_forcemerge?max_num_segments=1&only_expunge_deletes=false
  ```
  `max_num_segments=1`을 실행하면 샤드 내 모든 세그먼트가 단 하나의 초대형 세그먼트로 합쳐지면서 FST Term Index 메모리 효율이 최고조에 달하고 `.del` 삭제 문서 공간이 100% 반환됩니다. 단, 반드시 **더 이상 쓰기가 없는 Read-Only 인덱스**에서만 실행해야 합니다.

### 6.3 `_cat` & Index Stats API 기반 코어 진단 치트시트

| 목적 | 실행 API | 핵심 확인 지표 |
| :--- | :--- | :--- |
| **인덱스별 샤드·용량·문서 수 요약** | `GET /_cat/indices?v&s=store.size:desc` | `pri`, `rep`, `docs.count`, `docs.deleted`(높으면 병합 필요), `store.size` |
| **샤드 배치·상태·미할당 사유 요약** | `GET /_cat/shards?v&h=index,shard,prirep,state,docs,store,node,unassigned.reason` | `UNASSIGNED` 샤드의 1차 사유 즉시 파악 |
| **세그먼트 수 및 메모리 점유 확인** | `GET /_cat/segments/logs-app-*?v` | 샤드당 세그먼트 수, `size.memory`(FST 등 힙/오프힙 점유) |
| **필드 매핑 개수 및 폭발 점검** | `GET /logs-app-*/_mapping` 또는 `GET /logs-app-*/_stats/fielddata` | `total_fields.limit` 근접 여부 및 `fielddata` 힙 누수 추적 |

### 6.4 Domain 1 실전 시험 빈출 함정 Q&A

1. **Q. `_doc` ID를 클라이언트가 직접 지정(Custom ID)하는 것과 Elasticsearch가 자동 생성(Auto-generated ID)하는 것 중 어느 쪽이 대량 색인 속도가 빠른가?**
   - **A. 자동 생성 ID(`POST /idx/_doc`)가 훨씬 빠릅니다.** 커스텀 ID를 지정하면 Lucene이 해당 샤드의 모든 기존 세그먼트와 Bloom Filter를 뒤져 "이미 같은 `_id`가 존재해서 업데이트해야 하는지" 매번 중복 검사를 수행해야 하기 때문입니다. 시계열 로그(Data Stream)는 항상 자동 생성 ID를 사용해야 합니다.
2. **Q. 인덱스 템플릿의 `number_of_shards`를 3에서 5로 수정했다. 오늘 자정 이전부터 운영 중인 `logs-2026.12.22` 인덱스의 샤드 수도 5개로 바뀌는가?**
   - **A. 바뀌지 않습니다.** 템플릿은 오직 새로 생성되는 인덱스의 초기화 시점에만 적용됩니다. 기존 인덱스는 그대로 3개 샤드로 남으며, 다음 Rollover 인덱스부터 5개 샤드가 적용됩니다.
3. **Q. 한국어 `"데이터베이스"`와 `"데이터"`를 모두 검색하고 싶다. Nori 토크나이저의 `decompound_mode`는 무엇으로 설정해야 하는가?**
   - **A. `"mixed"`**입니다. `none`은 `"데이터베이스"`만, `discard`는 `"데이터"`, `"베이스"`만 남겨 `"데이터베이스"` 구문/정확 매칭이 약해질 수 있는 반면, `mixed`는 원형과 분리 어근을 모두 보존합니다.


### 6.5 Dynamic Templates 자동 매핑 거버넌스 예제

대규모 마이크로서비스 로그에서 수백 개 필드를 일일이 수동 매핑하지 않으면서도 `text` + `.keyword` 중복 폭발을 막고 싶다면 **`dynamic_templates`**를 템플릿에 정의합니다. 예를 들어 모든 `*_id` 문자열은 자동으로 `keyword`로, 나머지 문자열은 `ignore_above: 256` 제한이 걸린 `keyword`로만 매핑하도록 강제하면 인덱스 크기와 힙 사용량을 30% 이상 절감할 수 있습니다.

```json
"mappings": {
  "dynamic_templates": [
    {
      "strings_as_keywords": {
        "match_mapping_type": "string",
        "mapping": { "type": "keyword", "ignore_above": 256 }
      }
    }
  ]
}
```
