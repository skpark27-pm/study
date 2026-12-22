# Domain 2: 검색 DSL · 집계 · Vector/ES|QL (25%)

**Domain 2 (25%)**는 Elasticsearch의 존재 이유인 **고성능 Query DSL 검색, BM25 관련도 랭킹 튜닝, 분산 Aggregations(버킷·메트릭·파이프라인)의 정확한 설계와 오차 통제, 차세대 파이프 쿼리 언어 ES|QL, 그리고 생성형 AI·RAG 시대의 핵심인 Dense Vector kNN 및 RRF 하이브리드 검색**을 검증합니다.

> **핵심 포인트:** 검색 성능을 10배 이상 좌우하는 가장 쉬운 레버는 **Query Context와 Filter Context의 철저한 분리**입니다. 그리고 집계 정확도 문제에서는 분산 샤드 환경의 근사 특성(`shard_size`, `precision_threshold`)을 이해하고 있는지가 당락을 가릅니다.

---

## 1. Query Context vs Filter Context & Bool Query 마스터

### 1.1 Query Context vs Filter Context 비교

Elasticsearch에 질의를 보낼 때 각 조건절이 어느 컨텍스트에서 평가되느냐에 따라 CPU 연산과 캐시 재사용이 극적으로 달라집니다.

| 비교 차원 | Query Context (`must`, `should`) | Filter Context (`filter`, `must_not`) |
| :--- | :--- | :--- |
| **핵심 질문** | "이 문서가 쿼리와 **얼마나 잘(How well)** 일치하는가?" | "이 문서가 조건을 **만족하는가(Yes/No)**?" |
| **관련도 점수 (`_score`)** | **BM25 알고리즘으로 계산**하여 내림차순 정렬에 반영 | **계산하지 않음 (`_score: 0.0`)** |
| **캐싱 여부** | 스코어 계산 때문에 기본적으로 캐시되지 않음 | **Node Query Cache에 Bitset으로 자동 캐싱**되어 초고속 재사용 |
| **적합한 조건** | 자연어 전문 검색 (`match`, `multi_match`, `match_phrase`) | 상태 코드(`status: 200`), 날짜 범위(`@timestamp`), 테넌트 ID, Boolean 플래그 |

### 1.2 `bool` 쿼리 조합과 `minimum_should_match` 시험 함정

`bool` 쿼리는 4가지 발생 절(`must`, `filter`, `should`, `must_not`)을 조합합니다. 여기서 **Elastic Certified Engineer 시험에 가장 빈번히 출제되는 함정**이 바로 `should`의 동작 규칙입니다.

- **규칙 1:** `bool` 쿼리에 `must`와 `filter`가 **하나도 없고** `should`만 있다면, 문서가 매칭되려면 `should` 조건 중 **최소 1개 이상**을 반드시 만족해야 합니다. (`minimum_should_match` 기본값 = `1`)
- **규칙 2 (함정!):** `bool` 쿼리에 `must`나 `filter`가 **하나라도 함께 존재하면**, `should`의 기본 `minimum_should_match`는 **`0`**으로 바뀝니다! 즉 `should` 절이 하나도 안 맞아도 결과에 포함되며 단지 점수 보너스(Boosting) 용도로만 작동합니다.

```json
// ❌ 잘못된 예: filter와 should를 같이 쓰면서 minimum_should_match 누락 → tags 조건 무시됨!
// ✅ 올바른 예: minimum_should_match: 1 명시
GET /logs-app/_search
{
  "query": {
    "bool": {
      "filter": [
        { "term": { "env": "prod" } },
        { "range": { "@timestamp": { "gte": "now-1h" } } }
      ],
      "should": [
        { "term": { "service.name": "payment" } },
        { "term": { "service.name": "checkout" } }
      ],
      "minimum_should_match": 1,
      "must_not": [
        { "term": { "http.status": 200 } }
      ]
    }
  }
}
```

### 1.3 `multi_match` 4대 전략: 다중 필드 검색의 정석

여러 필드에 동시에 검색어를 매칭할 때는 데이터 모델에 따라 `type`을 정확히 골라야 합니다.

| `multi_match` type | 스코어 계산 방식 | 핵심 용도 및 선택 기준 | 주의할 함정 |
| :--- | :--- | :--- | :--- |
| **`best_fields`** (기본값) | 각 필드별 점수를 구한 뒤 **가장 높은 단일 필드 점수**를 채택 (`tie_breaker`로 타 필드 점수 일부 반영) | `"elasticsearch timeout"`처럼 **하나의 필드 안에 검색어들이 모여 있을 때** (예: 제목 vs 본문) | 성(`first_name`)과 이름(`last_name`)처럼 여러 필드에 단어가 흩어져 있으면 매칭 실패/저득점 |
| **`most_fields`** | 매칭된 **모든 필드의 점수를 합산** | 동일 원문을 여러 서브필드(예: `title`, `title.nori`, `title.ngram`)로 다각도 분석했을 때 | 관련 없는 여러 필드에 단어 하나씩만 걸린 문서가 과도한 합산 점수를 받을 수 있음 |
| **`cross_fields`** | 여러 필드를 **마치 하나의 큰 필드처럼** 묶어 용어 중심(Term-centric)으로 IDF/매칭 평가 | 주소(`city` + `street`), 인명(`first` + `last`), 태그+제목 등 **필드 간 분산 매칭 필수** 시 | 대상 필드들이 가급적 동일한 `search_analyzer`를 사용해야 정상 동작 |
| **`phrase` / `phrase_prefix`** | 구문 일치(`match_phrase`)를 각 필드에 수행해 최고 점수 선택 | 정확한 어순 일치 및 실시간 **자동완성(Autocomplete)** | `phrase_prefix`는 대규모 인덱스에서 prefix 확장이 느릴 수 있어 `search_as_you_type` 타입 대안 고려 |

### 1.4 Deep Pagination: `from/size` vs `search_after` + PIT vs `scroll`

| 페이징 방식 | 동작 메커니즘 | 최대 권장 범위 / 한계 | 실무·시험 정답 시나리오 |
| :--- | :--- | :--- | :--- |
| **`from` / `size`** | 각 샤드가 `from + size`개 정렬 후 코디네이터가 병합·절단 | `from + size <= 10,000` (`index.max_result_window`) | 일반 웹 검색 UI의 1~100페이지 탐색 (깊은 페이지 요청 시 OOM) |
| **`search_after` + PIT** | 이전 페이지 마지막 문서의 `sort` 커서값을 전달해 다음 N건 조회 + **Point In Time(PIT)**으로 인덱스 시점 스냅샷 고정 | **무제한** (메모리 부담 최소, 실시간 일관성 보장) | **10,000건 이상 대량 결과 무한 스크롤, API 페이지네이션 (공식 권장)** |
| **`scroll`** (레거시) | 검색 컨텍스트를 서버 메모리에 오래 열어두고 순차 덤프 | 실시간 사용자 요청용 사용 금지 | 구버전 대용량 백그라운드 덤프용 (현재는 `search_after` + PIT로 대체 권장) |

```json
// 1단계: PIT(Point In Time) 생성 (1분 유지)
POST /orders/_pit?keep_alive=1m

// 2단계: tie-breaker(_shard_doc 또는 고유 id) 포함 정렬 + search_after 커서 조회
GET /_search
{
  "size": 100,
  "query": { "term": { "status": "PAID" } },
  "pit": { "id": "<pit_id>", "keep_alive": "1m" },
  "sort": [
    { "created_at": "desc" },
    { "_shard_doc": "asc" }
  ],
  "search_after": [1766390000000, 42]
}
```

---

## 2. BM25 랭킹 튜닝, Fuzziness & Search Profiler

### 2.1 BM25 (Okapi BM25) 점수 공식의 직관적 이해

Elasticsearch의 기본 유사도 모델인 **BM25**는 다음 3가지 핵심 요소로 관련도 점수(`_score`)를 산출합니다.

1. **TF (Term Frequency, 단어 빈도) & 포화 파라미터 `k1` (기본 `1.2`):**
   - 구형 TF-IDF는 단어가 100번 나오면 점수도 무작정 계속 올랐으나, BM25는 일정 횟수 이상 반복되면 점수 상승이 **포화(Saturation)**됩니다.
   - `k1`이 클수록 빈도 증가가 점수에 오래 반영되고, `0`에 가까우면 빈도를 거의 무시(유무만 확인)합니다.
2. **문서 길이 정규화(Field-Length Norm) & 파라미터 `b` (기본 `0.75`):**
   - 짧은 제목에서 단어가 1번 나온 것이 10,000자 본문에서 1번 나온 것보다 관련도가 높다는 원리입니다.
   - `b=1.0`이면 길이 패널티를 최대로 적용하고, `b=0.0`이면 문서 길이를 전혀 신경 쓰지 않습니다. (예: 짧은 SKU 코드나 태그 필드에서는 `b`를 낮추는 것이 유리)
3. **IDF (Inverse Document Frequency, 역문서 빈도):**
   - 전체 문서 중 드물게 등장하는 희귀 단어(`NullPointerException`)에 높은 가중치를 주고, 흔한 단어(`the`, `info`)에 낮은 가중치를 부여합니다.

> **샤드 수와 IDF 왜곡 함정:** 문서가 총 50건뿐인 소규모 테스트 인덱스에 샤드를 5개 두면 각 샤드에 10건씩만 들어가 샤드별 로컬 IDF 통계가 서로 달라져 랭킹이 왜곡됩니다. 이때는 테스트/소규모 인덱스에서 `GET /idx/_search?search_type=dfs_query_then_fetch`를 사용해 글로벌 IDF를 사전 취합하거나, 아예 샤드를 1개로 줄여야 합니다.

### 2.2 `function_score`를 이용한 비즈니스 랭킹 결합

최신 뉴스나 이커머스 상품 검색에서는 텍스트 관련도(`_score`)와 최신성·판매량·평점을 수학적으로 결합해야 합니다. 단순 `sort`로 덮어쓰면 텍스트 관련도가 완전히 사라지므로 **`function_score`**를 사용합니다.

```json
GET /products/_search
{
  "query": {
    "function_score": {
      "query": { "match": { "title": "무선 노이즈캔슬링 이어폰" } },
      "functions": [
        { "filter": { "term": { "in_stock": true } }, "weight": 2.0 },
        { "field_value_factor": { "field": "sales_count", "factor": 0.1, "modifier": "log1p", "missing": 1 } },
        { "gauss": { "released_at": { "origin": "now", "scale": "90d", "decay": 0.5 } } }
      ],
      "score_mode": "sum",
      "boost_mode": "multiply",
      "max_boost": 10
    }
  }
}
```
- `score_mode`: `functions` 배열 내 함수 점수들을 합칠 방식(`multiply`, `sum`, `avg`, `max`).
- `boost_mode`: 계산된 함수 점수를 원래 BM25 `_score`와 결합할 방식(`multiply`, `sum`, `replace`).
- `modifier: "log1p"` + `max_boost`: 조회수·판매량이 극단적으로 큰 소수 아이템이 검색 품질을 독식하지 않도록 로그 스케일로 완만하게 반영합니다.

### 2.3 오타 허용(`fuzziness`), 와일드카드 함정 & Profiler

- **Fuzziness:** Levenshtein 편집 거리(삽입·삭제·치환·인접 전치)를 허용합니다. 실무에서는 `fuzziness: "AUTO"`(길이 1~2자: 0, 3~5자: 1, 6자 이상: 2)와 함께 **`prefix_length: 1` 이상**을 설정해 첫 글자까지 변형되어 전체 사전을 뒤지는 성능 저하를 막습니다.
- **선행 와일드카드(`*error`) 안티패턴:** 일반 `keyword` 필드에 앞부분이 `*`로 시작하는 쿼리를 고빈도로 날리면 Term Dictionary 풀스캔이 일어나 클러스터 CPU가 치솟습니다. 부분 문자열 와일드카드 검색이 잦다면 전용 **`wildcard` 필드 타입**(3-gram 인덱스 내부 구축)이나 `edge_ngram` / `ngram` 분석기를 설계해야 합니다.
- **Search Profiler (`"profile": true`):** 느린 쿼리의 정확한 Lucene 내부 비용(Query Rewrite vs Advance vs Score vs Aggregation Collector)을 나노초 단위로 분해해 보여줍니다. 단, 계측 오버헤드가 크므로 디버깅 시에만 일회성으로 사용합니다.

---

## 3. Aggregations: Bucket · Metric · Pipeline 심화 및 오차 통제

Elasticsearch 집계는 크게 **문서를 그룹으로 묶는 Bucket**, **그룹 내 수치를 계산하는 Metric**, **집계 결과를 다시 입력으로 받아 후처리하는 Pipeline** 3가지로 나뉩니다.

### 3.1 `size: 0` 원칙과 `terms` 집계 분산 오차 (`shard_size`)

대시보드나 통계 API처럼 개별 문서(`hits.hits`)가 필요 없을 때는 반드시 최상단에 **`"size": 0`**을 넣어 `_source` 페치 및 네트워크 페이로드 낭비를 제거해야 합니다.

#### `terms` 집계의 분산 근사 원리와 `shard_size` 함정
10개 샤드로 구성된 인덱스에서 상위 5개(`size: 5`) IP를 집계하면, 각 샤드는 자기가 가진 데이터 중 로컬 Top-N(`shard_size`, 기본값 `size * 1.5 + 10`)만 코디네이터 노드로 보냅니다. 만약 어떤 IP가 전체 클러스터에서는 3위인데 각 샤드에 애매하게 분산되어 로컬 순위 20위권에 머물렀다면 코디네이터에 보고되지 않아 **전체 집계에서 누락되거나 카운트가 과소 집계**됩니다.

- **해결책:**
  1. `"shard_size"`를 충분히 크게(예: `size: 10`일 때 `shard_size: 100`) 설정해 각 샤드가 더 많은 후보를 보고하게 만듭니다.
  2. `"show_term_doc_count_error": true`를 켜서 `doc_count_error_upper_bound`와 각 버킷의 잠재 누락 상한 오차를 모니터링합니다.
  3. 전체 고유 버킷을 오차 없이 전수 순회해야 한다면 `terms` 대신 **`composite` 집계**(`after` 커서 기반 페이징)를 사용합니다.

### 3.2 `cardinality` (HyperLogLog++) & `filter` vs `post_filter`

- **`cardinality` 집계:** 수천만 개의 고유 `user_id`를 정확한 Set으로 세면 힙 메모리가 터집니다. Elasticsearch는 **HyperLogLog++** 확률적 자료구조를 써서 극소량의 메모리로 고유 개수를 근사하며, `precision_threshold`(기본 `3000`, 최대 `40000`)로 정확도/메모리 트레이드오프를 제어합니다.
- **3가지 필터 위치의 결정적 차이 (시험 최빈출):**
  1. **`query.bool.filter`:** 검색 결과(`hits`)와 모든 집계(`aggs`) **모두를 필터링** (가장 빠르고 일반적).
  2. **`aggs.<name>.filter`:** 검색 결과(`hits`)는 유지하고 **특정 집계 버킷 내부만 필터링**.
  3. **`post_filter`:** 모든 검색과 집계가 **완전히 끝난 뒤 최종 `hits`만 걸러냄**. (예: 이커머스 좌측 사이드바의 전체 브랜드별 개수는 그대로 보여주면서 오른쪽 상품 목록만 '빨간색'으로 거를 때 사용. 일반 검색 필터로 쓰면 성능이 크게 저하됨!)

### 3.3 Pipeline Aggregations 활용 예시

```json
GET /network-metrics/_search
{
  "size": 0,
  "aggs": {
    "per_minute": {
      "date_histogram": { "field": "@timestamp", "fixed_interval": "1m" },
      "aggs": {
        "total_bytes": { "sum": { "field": "bytes_out" } },
        "bytes_rate": { "derivative": { "buckets_path": "total_bytes" } },
        "high_traffic_only": {
          "bucket_selector": {
            "buckets_path": { "rate": "bytes_rate" },
            "script": "params.rate > 10000000"
          }
        }
      }
    }
  }
}
```
- `derivative`: 누적 카운터(`bytes_out`)의 구간 간 변화량(초당/분당 증가량) 계산.
- `moving_fn`: 이동 평균(Simple/EWMA)으로 노이즈 제거.
- `bucket_selector`: 계산된 메트릭이 임계치를 넘는 버킷만 결과에 남기는 사후 버킷 필터.

---

## 4. ES|QL (Elasticsearch Query Language) 파이프형 분석

**ES|QL**은 기존의 깊게 중첩된 JSON 기반 Query DSL과 달리, Unix 파이프(`|`) 또는 Splunk SPL과 유사한 **선형 파이프라인 문법**과 **자체 벡터화된 병렬 컴퓨트 엔진**을 결합한 차세대 통합 질의 언어입니다.

### Query DSL vs ES|QL 비교

| 비교 항목 | Query DSL (전통적 JSON) | ES\|QL (Piped Query Language) |
| :--- | :--- | :--- |
| **문법 구조** | 중첩 JSON 트리 (`query` + `aggs` 분리) | 순차적 파이프 체이닝 (`FROM \| WHERE \| EVAL \| STATS \| SORT`) |
| **파생 컬럼·가공** | Painless Runtime Field 또는 `script_fields` 별도 작성 | 파이프 내부에서 즉시 `EVAL`, `GROK`, `DISSECT`, `ENRICH` 실행 |
| **다단계 집계 필터** | 복잡한 Pipeline Aggregation (`bucket_selector`) 필요 | `STATS ... BY ... \| WHERE cnt > 100`처럼 직관적 연결 |
| **실행 엔진** | 표준 Lucene Collector 경로 | **동시성·벡터화(SIMD/Block-oriented) 전용 실행 엔진** |
| **주 활용처** | 정교한 풀텍스트 랭킹, `function_score`, HNSW kNN 앱 API | **Kibana Discover/Lens, 보안 위협 헌팅, 다단계 로그 분석·변환** |

```text
POST /_query?format=txt
{
  "query": """
    FROM logs-nginx-*
    | WHERE @timestamp >= NOW() - 1 hour AND http.response.status_code >= 500
    | DISSECT message "%{client_ip} - %{?user} [%{?ts}] \"%{method} %{path} %{?proto}\""
    | ENRICH threat_intel_policy ON client_ip WITH threat_level
    | EVAL is_critical = CASE(threat_level == "high", true, false)
    | STATS error_count = COUNT(*), unique_ips = COUNT_DISTINCT(client_ip) BY service.name, is_critical
    | WHERE error_count > 10
    | SORT error_count DESC
    | LIMIT 20
  """
}
```
위 단 8줄의 ES|QL만으로 **시간/상태 필터 → 온더플라이 로그 파싱(`DISSECT`) → 위협 DB 조인(`ENRICH`) → 조건부 파생 컬럼(`EVAL`/`CASE`) → 다차원 집계(`STATS`) → 집계 후 필터(`WHERE`) → 정렬·제한**을 한 번에 처리합니다.

---

## 5. Dense Vector (kNN) · Quantization & RRF Hybrid Search

생성형 AI와 RAG(검색 증강 생성) 시대에 Elasticsearch는 키워드 검색 엔진을 넘어 **대규모 벡터 데이터베이스 및 하이브리드 검색 엔진**으로 진화했습니다.

### 5.1 Dense Vector 매핑과 HNSW 근사 kNN vs Exact kNN

| 방식 | 인덱스 구조 & 쿼리 | 속도 & 메모리 특성 | 적합한 사용 시나리오 |
| :--- | :--- | :--- | :--- |
| **Approximate kNN (ANN)** | `dense_vector` (`index: true`, HNSW 그래프) + top-level `knn` 절 | **밀리초 단위 초고속** (그래프 탐색); HNSW 그래프가 **OS Page Cache(RAM)**에 올라야 빠름 | 수백만~수억 개 벡터를 실시간 RAG/시맨틱 검색할 때의 표준 |
| **Exact kNN (`script_score`)** | `cosineSimilarity` / `dotProduct` 스크립트로 전수 계산 | 데이터량에 비례해 **선형적으로 느려짐**; 그래프 메모리 불필요 | 수만 건 이하 소규모 데이터, 100% 정확한 재순위(Re-ranking) 또는 필터 후 극소수 후보 비교 |

- **HNSW 핵심 파라미터:**
  - `m` (기본 `16`): 그래프 노드당 양방향 연결 수 (클수록 정확도↑, 메모리·색인 시간↑).
  - `ef_construction` (기본 `100`): 그래프 빌드 시 탐색 후보 리스트 크기 (클수록 그래프 품질↑, 색인 속도↓).
  - 쿼리 시 **`num_candidates`**(예: `k: 10, num_candidates: 100`): 각 샤드에서 탐색할 후보 수. `k`보다 충분히 크게 줄수록 Recall이 올라갑니다.
  - **`int8_hnsw` / `int4_hnsw` (Scalar Quantization):** `float32`(차원당 4바이트) 벡터를 8비트 정수(`int8`)로 양자화해 **RAM 메모리 사용량을 약 75% 절감**하면서도 정확도 손실을 1% 내외로 방어합니다(Elasticsearch 8.12+ 기본 권장).
- **Pre-filtering의 강점:** Elasticsearch `knn` 절 내부의 `filter`는 벡터 탐색 이후에 거르는 Post-filtering이 아니라, HNSW 그래프 순회 도중 조건을 만족하는 노드만 평가하는 **Pre-filtering**으로 동작해 `k`개 결과 부족 현상을 방지합니다.

### 5.2 Hybrid Search & RRF (Reciprocal Rank Fusion)

실제 기업 검색에서 **벡터(kNN) 검색만 쓰면 `"ERR-5042"` 같은 정확한 모델명·에러코드 매칭이 약하고**, **BM25 키워드만 쓰면 `"로그인 안 됨"` vs `"인증 실패"` 같은 의미적 동의어를 놓칩니다.**

두 검색 결과를 단순 합산(`0.5 * bm25 + 0.5 * knn`)하려 하면 BM25 점수(0 ~ 수십)와 코사인 유사도(0 ~ 1)의 스케일이 완전히 달라 튜닝이 매우 까다롭습니다. 이를 해결하는 공식 기법이 점수 값 대신 **각 검색 목록에서의 순위(Rank)만 사용하는 RRF(Reciprocal Rank Fusion)**입니다.

$$\text{RRF Score}(d) = \sum_{r \in R} \frac{1}{k + \text{rank}_r(d)}$$

여기서 $k$는 `rank_constant`(기본값 `60`)로, 상위권과 중위권 순위 차이를 부드럽게 완화하는 상수입니다.

```json
GET /kb-articles/_search
{
  "retriever": {
    "rrf": {
      "retrievers": [
        {
          "standard": {
            "query": {
              "multi_match": {
                "query": "ELK-5042 타임아웃 해결",
                "fields": ["title^2", "body"]
              }
            }
          }
        },
        {
          "knn": {
            "field": "body_embedding",
            "query_vector": [0.012, -0.045, "..."],
            "k": 20,
            "num_candidates": 100
          }
        }
      ],
      "rank_window_size": 50,
      "rank_constant": 60
    }
  }
}
```

### 5.3 `semantic_text` & `_inference` API + ELSER

Elasticsearch 8.15+에서는 개발자가 직접 파이썬으로 문서를 청킹하고 임베딩을 호출하는 번거로움을 없애기 위해 **`_inference` API**(OpenAI, Cohere, HuggingFace E5, Elastic 자체 **ELSER** 희소 벡터 모델 지원)와 **`semantic_text` 필드 타입**을 제공합니다. `semantic_text`로 매핑된 필드에 원문을 넣으면 Elasticsearch가 자동으로 문단을 청킹하고 지정된 `_inference` 엔드포인트를 호출해 벡터를 색인하며, 검색 시에도 `semantic` 쿼리 한 줄로 자동 임베딩 변환 검색을 수행합니다.


---

## 6. 실전 Query DSL · ES|QL · Vector 트러블슈팅 & 패턴 북

### 6.1 `match` vs `term` vs `match_phrase` vs `query_string` 정밀 비교

| 쿼리 종류 | 입력 검색어 Analyzer 통과 여부 | 주요 용도 | 대표적 실수 / 시험 함정 |
| :--- | :---: | :--- | :--- |
| **`match`** | **통과함** (대상의 `search_analyzer` 사용) | `text` 필드 일반 전문 검색 (`operator: "and"` 또는 `minimum_should_match` 조절 가능) | `keyword` 필드에 `match`를 쓰면 구두점/공백은 안 잘려도 `standard` 분석기가 검색어를 소문자화해 대문자 원본과 불일치 발생 가능 |
| **`term` / `terms`** | **통과 안 함** (입력값 그대로 정확 일치) | `keyword`, 숫자, boolean, 날짜의 정확한 값 필터링 (`bool.filter` 내부) | `text` 필드에 `{"term": {"title": "Elastic Stack"}}`를 쓰면 역색인에는 소문자 `["elastic", "stack"]`만 있어 **결과 0건 반환**! |
| **`match_phrase`** | **통과함** + **토큰 순서·인접 위치(`position`)까지 일치** | `"connection timed out"` 같은 정확한 구문 검색 (`slop`으로 중간 단어 허용) | `slop`을 크게 주면 단어 순서가 뒤집힌 경우까지 매칭될 수 있음 |
| **`query_string` / `simple_query_string`** | **통과함** (`AND`, `OR`, `+`, `-`, `*` 연산자 지원) | Kibana Discover(KQL/Lucene 문법) 및 파워 유저 고급 검색 | 사용자 입력창에 검증 없이 `query_string`을 그대로 노출하면 문법 오류 시 `400` 예외가 나고 `a*`·`/regex/` 입력으로 클러스터가 마비됨 → 대외 서비스엔 **`simple_query_string`** 권장 |

### 6.2 `collapse` (Field Collapsing) vs `terms` + `top_hits`

검색 결과에서 "카테고리별로 가장 점수 높은 상품 1개씩만 중복 제거해서 실제 문서 Hits 형태로 보여달라"는 요구사항이 자주 나옵니다.

- **`collapse` (`"collapse": { "field": "category.keyword" }`):** 일반 검색 `hits` 형태를 그대로 유지하면서 특정 `keyword`/숫자 필드 기준으로 대표 문서 1건(또는 `inner_hits`로 N건)만 추려냅니다. **`search_after`와 함께 쓰기 어렵거나 전체 그룹 수 집계가 안 되는 제약**이 있으므로 전체 그룹 개수(`total_categories`)가 함께 필요하면 `cardinality` 집계를 병행합니다.
- **`terms` + `top_hits` 집계:** UI가 순수 그룹별 요약 카드 형태라면 `size: 0` + `terms` 버킷 안에 `top_hits` 메트릭 집계를 넣는 것이 더 유연하고 여러 메트릭(`avg(price)`, `min(price)`)을 함께 뽑을 수 있습니다.

### 6.3 ES|QL 실무 치트시트: Query DSL 변환 매핑표

| 분석 요구사항 | Query DSL 방식 | ES\|QL 파이프 구문 |
| :--- | :--- | :--- |
| **조건 필터 + 최신순 10건** | `bool.filter` + `sort` + `size: 10` | `FROM logs-* \| WHERE status >= 500 \| SORT @timestamp DESC \| LIMIT 10` |
| **서비스별 요청 수 & P95 지연** | `size: 0` + `terms` + `percentiles(95)` | `FROM logs-* \| STATS cnt = COUNT(*), p95 = PERCENTILE(duration, 95) BY service.name` |
| **집계 후 임계치 필터링** | Pipeline `bucket_selector` + Painless | `FROM logs-* \| STATS cnt = COUNT(*) BY client.ip \| WHERE cnt > 1000` |
| **파생 컬럼(단위 변환/조건식)** | Runtime Field 또는 `script_fields` | `FROM logs-* \| EVAL sec = duration / 1000.0, tier = CASE(sec > 3, "SLOW", "OK")` |
| **문자열 분리 + 룩업 조인** | Ingest Pipeline `dissect` + `enrich` | `FROM raw-* \| DISSECT message "%{ip} %{path}" \| ENRICH geo_policy ON ip` |

### 6.4 RAG & Vector Search 사이징 계산 예제

HNSW 벡터 인덱스를 설계할 때는 **벡터 데이터가 차지하는 RAM 용량(OS Page Cache)**을 반드시 사전에 계산해야 합니다.

$$\text{Float32 Vector RAM} \approx N_{\text{vectors}} \times \text{dims} \times 4\text{ bytes} + \text{HNSW Graph Overhead}$$
$$\text{int8\_hnsw Quantized RAM} \approx N_{\text{vectors}} \times \text{dims} \times 1\text{ byte} + \text{Graph Overhead}$$

- **계산 예시:** 1,536차원(OpenAI embedding) 문서 **1,000만 건($10^7$)**을 저장할 때:
  - `float` 원본 HNSW: $10^7 \times 1,536 \times 4\text{ bytes} \approx \mathbf{61.4\text{ GB}}$ (+ 그래프 링크 약 5~10GB → 최소 70GB+ 여유 RAM 필요).
  - **`int8_hnsw` 양자화 적용 시:** $10^7 \times 1,536 \times 1\text{ byte} \approx \mathbf{15.4\text{ GB}}$ (+ 그래프 오버헤드 → 약 20~24GB 여유 RAM으로 소화 가능!).
  - *참고:* `int8_hnsw`를 쓰더라도 정밀도 유지를 위해 디스크에는 원본 `float` 벡터가 함께 보관되어 상위 후보 재채점(Rescoring)에 쓰일 수 있으며, 메모리 압박이 극심할 때는 `bbq_hnsw` / `int4_hnsw` 양자화로 추가 압축합니다.

### 6.5 Domain 2 실전 시험 빈출 함정 Q&A

1. **Q. `bool` 쿼리의 `filter` 절에 `{ "term": { "env": "prod" } }`를 넣고, `should` 절에 2개의 `term` 조건을 넣었다. 그런데 2개의 `should` 조건 중 아무것도 맞지 않는 문서도 검색 결과에 나온다. 이유는?**
   - **A.** `bool` 쿼리에 `filter`(또는 `must`)가 존재하면 `should`의 `minimum_should_match` 기본값이 `0`이 되기 때문입니다. 반드시 `"minimum_should_match": 1`을 명시해야 합니다.
2. **Q. 이커머스 검색에서 좌측 필터 패널에 전체 카테고리별 상품 수는 그대로 보여주면서, 우측 상품 목록만 `'할인 중(on_sale: true)'` 상품으로 제한하고 싶다. 어디에 필터를 걸어야 하는가?**
   - **A.** 최상위 **`post_filter`**입니다. `query.bool.filter`에 넣으면 좌측 집계 카운트까지 줄어들고, `post_filter`는 집계가 모두 계산된 이후 `hits`만 걸러냅니다.
3. **Q. `terms` 집계 결과에서 `sum_other_doc_count`가 매우 크고 `doc_count_error_upper_bound`가 0이 아니다. 정확한 Top-10을 얻으려면?**
   - **A.** **`shard_size`**를 `size`(10)보다 훨씬 크게(예: `100` 또는 `500`) 늘려 각 샤드가 코디네이터로 더 많은 로컬 후보 버킷을 올리도록 조정합니다.


### 6.6 `search_shards` & `_explain` API를 활용한 랭킹·라우팅 디버깅

특정 문서가 왜 검색 결과 상위에(또는 아예 안) 나오는지 이해하려면 `_explain` API를 사용하고, 특정 쿼리가 어느 샤드로 라우팅되는지 확인하려면 `_search_shards` API를 호출합니다.

```http
// 1. 특정 문서(id=doc-42)가 왜 해당 점수를 받았는지 BM25 TF/IDF 산식 세부 분해
GET /products/_explain/doc-42
{
  "query": { "match": { "title": "무선 이어폰" } }
}

// 2. 커스텀 라우팅 키가 실제로 어느 노드의 어느 샤드를 히트하는지 사전 검증
GET /orders/_search_shards?routing=tenant_kr_01
```
`_explain`은 개발 환경에서 `function_score` 가중치나 Nori 분석기 토큰 매칭 여부를 검증할 때 가장 정확한 근거를 제공합니다. 다만 연산 비용이 높으므로 대량 검색 루프에서는 절대 호출하지 않고 단건 디버깅 용도로만 사용합니다.
