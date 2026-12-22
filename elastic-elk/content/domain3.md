# Domain 3: Logstash · Beats · Elastic Agent (25%)

**Domain 3 (25%)**은 다양한 소스로부터 데이터를 유실 없이 수집하고, 파싱·정규화·보강(Enrichment)하여 Elasticsearch에 최적의 스키마로 적재하는 **데이터 인제스션(Ingestion) 엔지니어링**을 다룹니다. Logstash 파이프라인의 성능 튜닝(Grok vs Dissect, Persistent Queue vs DLQ), Elasticsearch 내장 Ingest Pipeline과 Enrich Policy, Filebeat 대 Elastic Agent(Fleet), 그리고 ECS 표준과 관계형 모델링(`nested` vs `object` vs `join`, Runtime Fields)을 완벽히 구분하는 것이 핵심입니다.

> **핵심 포인트:** 현대 Elastic 아키텍처의 가장 중요한 질문 중 하나는 **"어디서 데이터를 가공할 것인가?"**입니다. 단순 JSON 파싱과 GeoIP/Enrich는 클러스터 내장 **Ingest Pipeline**으로, 이기종 소스 통합·다중 목적지 분기·디스크 버퍼링(PQ/DLQ)은 **Logstash**로, 대규모 호스트 통합 관리는 **Elastic Agent + Fleet**으로 역할을 나눕니다.

---

## 1. Logstash 파이프라인 심화: Input · Filter · Output & Queueing

### 1.1 Logstash 3단계 아키텍처 및 성능 튜닝 (`pipelines.yml`)

Logstash는 JVM 기반의 서버 측 데이터 처리 파이프라인으로, **Input(수집) → Filter(변환/파싱/보강) → Output(전송)** 3단계로 동작합니다.

- **핵심 동시성 파라미터 (`logstash.yml` / `pipelines.yml`):**
  - `pipeline.workers`: Filter 및 Output을 병렬 실행하는 스레드 수 (기본값: CPU 코어 수). CPU 바운드 정규식(Grok)이 많으면 코어 수에 맞추고, I/O 대기(ES/HTTP 출력)가 크면 소폭 상향 가능.
  - `pipeline.batch.size` (기본 `125`건) & `pipeline.batch.delay` (기본 `50ms`): 한 번에 모아 처리하고 Elasticsearch `_bulk` API로 쏠 배치 크기. 보통 `1000~2000`으로 높이면 Bulk 처리량이 크게 오르지만 그만큼 JVM 힙 사용량도 증가합니다.
  - **다중 파이프라인 격리 (`pipelines.yml`):** 하나의 거대한 파이프라인 파일에 `if/else`로 모든 로그를 섞으면 느린 Kafka 출력 하나가 전체 파이프라인의 백프레셔(Backpressure)를 유발합니다. 반드시 `pipelines.yml`에 독립된 파이프라인 ID를 분리해 장애와 큐를 격리해야 합니다.
  - **Pipeline-to-Pipeline 통신 (`distributor` / `forked` / `isolated`):** 공통 Input에서 받아 각기 다른 처리 속도의 Output(예: 빠른 ES 출력 vs 느린 S3 출력)으로 안전하게 분기할 수 있습니다.

### 1.2 Grok vs Dissect 파싱 성능 비교 (시험 최빈출)

비정형 텍스트 로그에서 구조화된 필드를 뽑아낼 때 **Grok**과 **Dissect**의 선택은 Logstash CPU 비용을 절반 이상 좌우합니다.

| 비교 항목 | Dissect Filter / Processor | Grok Filter / Processor |
| :--- | :--- | :--- |
| **내부 동작 원리** | 정규식을 전혀 쓰지 않고 **고정 구분자(공백, `:`, `[` 등) 기반 문자열 슬라이싱** | Oniguruma **정규식(Regex) 패턴 매칭** (`%{IP:client_ip}`) |
| **CPU 및 처리 속도** | **매우 빠름** (Grok 대비 수배~10배 이상 저CPU) | 상대적으로 무거움 (복잡한 패턴 시 ReDoS 백트래킹 위험) |
| **적합한 로그 유형** | Nginx, Apache, Syslog처럼 **구분자와 위치가 항상 일정한 로그** | 줄마다 선택적 필드가 나타나거나 형식이 불규칙한 로그 |
| **하이브리드 패턴** | **1단계로 Dissect로 굵직한 덩어리를 고속 분리한 뒤**, 가변적인 메시지 부분만 2단계로 Grok 파싱 (최적 모범 사례!) | 실패 시 기본 `_grokparsefailure` 태그 추가 |

> **시험 함정:** Grok 패턴을 작성할 때 문자열 시작 앵커(`^`) 없이 `%{GREEDYDATA:prefix} %{WORD:status}`처럼 앞부분에 광범위한 패턴을 두면 매칭 실패 시 수만 번의 정규식 백트래킹(Catastrophic Backtracking)이 발생해 CPU 100% 장애가 납니다. 항상 `^`로 앵커링하고 구체적 패턴(`NOTSPACE`, `INT`) 또는 **Dissect**를 우선 사용하세요.

### 1.3 Persistent Queue (PQ) vs Dead Letter Queue (DLQ)

두 기능 모두 데이터 무손실을 위한 디스크 기반 큐이지만 해결하는 장애 유형이 완전히 다릅니다.

| 비교 항목 | Persistent Queue (`queue.type: persisted`) | Dead Letter Queue (`dead_letter_queue.enable: true`) |
| :--- | :--- | :--- |
| **해결하는 문제** | **일시적 장애/트래픽 급증:** Logstash 프로세스 비정상 종료 또는 Elasticsearch 일시 다운·백프레셔 시 메모리 버퍼 데이터 유실 방지 | **영구 색인 거절(Poison Pill):** 매핑 타입 충돌(`400 Bad Request`, 예: `integer` 필드에 `"abc"` 유입)로 Elasticsearch가 영구 거부한 문서 격리 |
| **동작 방식** | Input 직후 이벤트를 디스크 페이지 파일에 직렬화(ACK 후 제거) | ES Output이 `400`/`404` 에러를 받은 문서를 별도 DLQ 디스크 파일에 보관해 전체 파이프라인 정지 차단 |
| **주의할 제약** | `queue.max_bytes` 한도에 다다르면 Input 자체를 멈추고 상류로 Backpressure 전파 | DLQ에 쌓인 문서는 자동 재전송되지 않으며, 별도의 `dead_letter_queue` Input 파이프라인을 만들어 수정 후 재색인해야 함 |

### 1.4 핵심 Logstash Filter 체인 (`date`, `mutate`, `geoip`, `kv`)

```ruby
input {
  beats { port => 5044 }
}

filter {
  dissect {
    mapping => { "message" => "%{log_ts} %{level} [%{service}] %{client_ip} %{rest}" }
  }
  # 1. 실제 이벤트 발생 시각으로 @timestamp 덮어쓰기 (타임존 명시 필수!)
  date {
    match => [ "log_ts", "ISO8601", "yyyy-MM-dd HH:mm:ss,SSS" ]
    timezone => "Asia/Seoul"
    target => "@timestamp"
  }
  # 2. key=value 쌍 자동 추출 및 불필요한 원본 임시 필드 제거
  kv {
    source => "rest"
    field_split => " "
    value_split => "="
  }
  mutate {
    convert => { "latency_ms" => "integer" }
    remove_field => [ "log_ts", "rest" ]
  }
  # 3. IP 위치 메타데이터 보강
  geoip {
    source => "client_ip"
    target => "client.geo"
  }
}

output {
  elasticsearch {
    hosts => ["https://es01:9200", "https://es02:9200"]
    data_stream => "true"
    ssl_certificate_authorities => "/etc/logstash/certs/http_ca.crt"
    api_key => "${ES_API_KEY}"
  }
}
```
> **실무 함정:** `date` 필터를 빠뜨리면 네트워크 지연이나 Kafka 버퍼링으로 30분 뒤에 수집된 장애 로그가 실제 발생 시각이 아니라 "Logstash가 읽은 현재 시각(`@timestamp`)"으로 색인되어 장애 타임라인 분석이 완전히 어긋납니다.

---

## 2. Elasticsearch Ingest Pipelines & Enrich Processor

### 2.1 Logstash vs Ingest Node Pipeline 선택 기준

Elasticsearch 5.0 이후 클러스터 내부의 **Ingest Role 노드**가 색인 직전 문서를 가공하는 **Ingest Pipeline**을 제공합니다.

| 선택 기준 | Logstash (클러스터 외부 ETL) | Elasticsearch Ingest Pipeline (노드 내장) |
| :--- | :--- | :--- |
| **입력 소스 다양성** | Kafka, JDBC(RDB), Syslog, S3, MQTT, HTTP 등 수십 종 | Elasticsearch HTTP 색인 API(`_doc`, `_bulk`)로 들어오는 JSON만 가능 |
| **외부 출력 / 분기** | ES + S3 + Kafka + PagerDuty 등 다중 출력 동시 지원 | 오직 **Elasticsearch 인덱스/Data Stream으로만** 색인 (단 `pipeline`/`reroute`로 인덱스 변경 가능) |
| **버퍼링 & 내구성** | Persistent Queue & DLQ 자체 디스크 보유 | 별도 디스크 큐 없음 (ES 쓰기 스레드 내에서 동기 실행) |
| **운영 복잡도** | 별도 JVM 프로세스·클러스터 배포·모니터링 필요 | 추가 서버 없이 **ES API/Kibana UI로 즉시 배포 및 `_simulate` 테스트** |
| **권장 선택** | 레거시 DB 폴링, Kafka 컨슈머, 다중 출력, 무거운 정규식 오프로드 | **Beats/Elastic Agent → ES 직결 환경의 JSON 파싱, PII 제거, GeoIP, Enrich 조인** |

### 2.2 Ingest Pipeline 정의, `_simulate` 테스트 & `on_failure` 격리

Ingest Pipeline은 `processors` 배열을 순차 실행하며, 특정 조건에만 실행하려면 `"if": "ctx.service == 'auth'"`를 지정합니다. 파싱 실패로 전체 `_bulk` 배치가 깨지는 것을 막기 위해 반드시 **`on_failure`** 블록을 프로세서 레벨 또는 파이프라인 레벨에 설계해야 합니다.

```json
PUT _ingest/pipeline/app_logs_pipeline
{
  "description": "앱 로그 파싱, 민감정보 제거 및 실패 격리",
  "processors": [
    {
      "dissect": {
        "field": "message",
        "pattern": "%{timestamp} %{log.level} %{user.id} %{url.path}",
        "ignore_failure": false
      }
    },
    {
      "date": {
        "field": "timestamp",
        "formats": ["ISO8601"],
        "timezone": "Asia/Seoul"
      }
    },
    {
      "remove": { "field": ["timestamp", "temp_token"], "ignore_missing": true }
    }
  ],
  "on_failure": [
    {
      "set": { "field": "error.message", "value": "{{ _ingest.on_failure_message }}" }
    },
    {
      "set": { "field": "_index", "value": "logs-failed-dlq" }
    }
  ]
}
```
- **사전 검증:** 운영 적용 전 `POST /_ingest/pipeline/app_logs_pipeline/_simulate`에 샘플 문서 2~3건을 넣어 출력 JSON과 에러 핸들링을 100% 검증합니다.
- **자동 파이프라인 바인딩:**
  - `index.default_pipeline`: 클라이언트가 `?pipeline=...`을 안 넘겼을 때 기본 적용.
  - `index.final_pipeline`: 클라이언트가 다른 파이프라인을 지정했더라도 **그 뒤에 무조건 마지막으로 강제 실행** (전사 공통 PII 마스킹, 감사 타임스탬프 강제용).

### 2.3 Enrich Processor: 색인 시점 정적 마스터 조인

Elasticsearch는 검색 시점 RDBMS `JOIN`을 지원하지 않으므로, 로그가 색인되는 순간에 자산 목록(`cmdb_assets`)이나 위협 IP 목록(`threat_ips`)을 붙여 비정규화해야 합니다. 이를 담당하는 것이 **Enrich Policy + Enrich Processor**입니다.

1. **Enrich Policy 생성 (`PUT /_enrich/policy/asset_lookup`):** `match` 타입 지정, 원천 인덱스(`cmdb_assets`), 조인 키(`match_field: "host.ip"`), 가져올 필드(`enrich_fields: ["owner_team", "criticality"]`) 정의.
2. **정책 실행 (`POST /_enrich/policy/asset_lookup/_execute`):** 이 단계에서 비로소 읽기 전용 숨김 Enrich 인덱스(`.enrich-*`)가 빌드됨. **(원천 인덱스가 바뀌면 반드시 재실행해야 반영!)**
3. **Ingest Pipeline에 `enrich` 프로세서 추가:** `policy_name: "asset_lookup"`, `field: "source.ip"`, `target_field: "asset_info"`.

### 2.4 Bulk API (`_bulk`) 색인 최적화 공식

- **NDJSON 포맷 주의:** `_bulk` 요청 본문은 일반 JSON 배열이 아니라, 한 줄의 액션 메타데이터(`{"index": ...}`) + 한 줄의 문서 본문(`{...}`)이 줄바꿈(`\n`)으로 번갈아 이어지고 **반드시 마지막 줄 끝에도 `\n`이 있어야** 합니다.
- **적정 배치 크기:** HTTP 요청 1건당 **5 MB ~ 15 MB** (문서 크기 1KB 기준 약 5,000건 내외)가 네트워크 오버헤드와 노드 메모리 압박 사이의 최적점입니다. `429 Too Many Requests` (`EsRejectedExecutionException`)가 발생하면 Exponential Backoff로 재시도하고 요청 크기를 줄여야 합니다.

---

## 3. Beats vs Elastic Agent (Fleet) & Kafka 버퍼링

### 3.1 Filebeat · Metricbeat vs Elastic Agent + Fleet

| 비교 차원 | 전통적 Beats (Filebeat · Metricbeat · Auditbeat 등) | Elastic Agent + Fleet (차세대 통합 표준) |
| :--- | :--- | :--- |
| **에이전트 구조** | 목적별로 별도 바이너리·프로세스 설치 (로그는 Filebeat, 메트릭은 Metricbeat) | **단일 통합 바이너리(Elastic Agent)** 하나가 로그·메트릭·보안(Endpoint)·APM·합성 모니터링 모두 수집 |
| **설정 및 배포** | 각 서버 로컬 YAML(`filebeat.yml`) 편집 → Ansible/Puppet 등으로 재배포 | **Kibana Fleet UI**에서 Agent Policy 수정 시 수천 대 에이전트에 원격 자동 푸시·업그레이드 |
| **사전 패키지** | Beats Modules (예: `filebeat modules enable nginx`) | **Elastic Integrations** (Kibana UI에서 클릭 한 번으로 ECS 파이프라인 + 대시보드 + ILM 설치) |
| **운영 오버헤드** | 소규모/단순 환경엔 가볍지만 대규모 다기능 환경에서 관리 복잡 | **Fleet Server**(고가용성 풀 권장, 8220 포트) 필요; 대규모 엔터프라이즈 운영 압도적 효율 |

### 3.2 Filebeat 내부 메커니즘: Harvester · Registry · Backpressure · Multiline

Filebeat는 가볍지만 장애 시에도 **최소 1회 전송(At-least-once)**을 보장하는 정교한 상태 머신을 가집니다.

- **Prospector/Input & Harvester:** 설정된 경로 패턴마다 Input이 파일 목록을 스캔하고, 파일 하나당 하나의 **Harvester**가 열려 새 줄을 읽어 내려갑니다.
- **Registry 파일 (`data/registry`):** Harvester가 각 파일의 어느 바이트 오프셋까지 읽고 Output의 ACK를 받았는지 디스크에 영구 기록합니다. Filebeat가 재시작되어도 Registry를 읽어 마지막 ACK 지점부터 이어서 읽습니다.
- **Backpressure-Sensitive Protocol:** Logstash나 Elasticsearch가 과부하로 느려지면 Lumberjack/HTTP 프로토콜을 통해 Filebeat에 전송 속도를 늦추도록 신호를 보내고, Filebeat는 파일 읽기 자체를 일시 멈추어 메모리 OOM을 방지합니다.
- **Multiline 병합 위치 (중요 시험 포인트):** 자바 `Exception` 스택트레이스처럼 하나의 로그 이벤트가 20줄에 걸쳐 기록될 때, **`multiline.pattern` 병합은 반드시 로그 파일을 직접 읽는 Filebeat(또는 Elastic Agent) 입력 단계**에서 처리해야 합니다. Logstash의 다중 워커 스레드나 분산 Ingest Pipeline 단계로 넘어가면 각 줄이 서로 다른 워커/노드로 흩어져 스택트레이스가 영구히 뒤섞입니다.

```yaml
# filebeat.yml - Java 스택트레이스 Multiline 병합 예시
filebeat.inputs:
  - type: filestream
    id: spring-app-logs
    paths:
      - /var/log/spring/*.log
    parsers:
      - multiline:
          type: pattern
          pattern: '^\d{4}-\d{2}-\d{2} '
          negate: true
          match: after
```
(`YYYY-MM-DD `로 시작하지 않는 줄은 앞선 줄의 연속이므로 이전 이벤트 뒤에 붙임)

### 3.3 Elastic Integration 커스터마이징 규칙 (`@custom`)

Elastic Integration을 설치하면 `logs-nginx.access@package` 형태의 관리형 Ingest Pipeline이 생성됩니다. 여기에 사내 특화 필드를 추가하고 싶다면 **절대 `@package` 파이프라인을 직접 수정하지 말고**, 이름 규칙에 따라 **`logs-nginx.access@custom`** 파이프라인을 생성해야 합니다. 관리형 파이프라인은 자동으로 `@custom` 파이프라인을 호출하도록 설계되어 있어, 향후 Integration 버전을 업그레이드해도 사용자 정의 로직이 덮어써지지 않습니다.

### 3.4 Kafka / Redis 중간 버퍼 계층 도입 기준

- **직접 연결 (`Agent/Beats → ES` 또는 `→ Logstash → ES`):** 중소규모, 안정적인 트래픽, 운영 노드 최소화 목표.
- **버퍼 계층 도입 (`Agent/Beats → Kafka → Logstash → ES`):**
  1. 프로모션·장애 폭주 시 **10배 이상 트래픽 스파이크**를 흡입해야 할 때.
  2. Elasticsearch 클러스터 대규모 업그레이드/점검 중에도 수 시간~수일 치 이벤트를 안전하게 디스크에 적재해야 할 때.
  3. 동일 로그 스트림을 **Elasticsearch + S3 Data Lake + 실시간 Flink** 등 여러 소비자가 독립적으로 구독해야 할 때.

---

## 4. ECS (Elastic Common Schema) & 데이터 모델링 패턴

### 4.1 ECS (Elastic Common Schema) 표준화의 핵심 가치

과거에는 팀마다 출발지 IP를 `src_ip`, `clientIP`, `remote_addr`로 제각각 저장해 방화벽 로그와 웹 서버 로그를 한 번에 검색하거나 대시보드를 공유할 수 없었습니다. **ECS**는 Elastic Stack 전반의 필드명과 데이터 타입을 통일한 오픈소스 스키마 규격입니다.

| ECS 필드 그룹 | 대표 표준 필드명 & 매핑 타입 | 핵심 활용 및 상관관계 효과 |
| :--- | :--- | :--- |
| **Base / Event** | `@timestamp` (`date`), `event.category` / `event.outcome` / `event.duration` (`keyword`/`long`) | 모든 시계열 Data Stream 필수 기준 및 성공/실패(`success`/`failure`) 통합 집계 |
| **Network** | `source.ip` / `destination.ip` (`ip`), `source.port` (`long`), `network.bytes` (`long`) | **`ip` 타입 매핑으로 CIDR 서브넷 쿼리(`10.20.0.0/16`)** 및 GeoIP 지도 시각화 자동 지원 |
| **Identity / Host** | `user.name` (`keyword`), `host.name` (`keyword`), `host.os.family` (`keyword`) | 사용자별 행위 타임라인 추적 및 SIEM 이상 징후 조인 키 |
| **Tracing / Service** | `service.name` (`keyword`), `trace.id` (`keyword`), `transaction.id` (`keyword`) | **Kibana Observability에서 APM 트레이스 ↔ 애플리케이션 로그 원클릭 연결** |
| **Custom Fields** | `labels.*` 또는 사내 고유 네임스페이스(예: `acme.order_tier`) | ECS Core 필드와 충돌하지 않으면서 비즈니스 전용 속성 확장 |

### 4.2 관계형 데이터 모델링 4대 패턴 (`object` vs `nested` vs `join` vs `flattened`)

Elasticsearch는 비정규화(Denormalization)가 원칙이지만, 1:N 관계를 표현할 때 잘못된 타입을 고르면 미묘한 오탐 버그가 발생합니다.

| 모델링 타입 | 내부 Lucene 저장 방식 | 적합한 경우 | 치명적 함정 및 제약 |
| :--- | :--- | :--- | :--- |
| **`object`** (기본 JSON 객체/배열) | 배열 내 모든 요소의 값을 **평탄화(Flatten)**해 단일 문서에 병합 저장 | 단일 객체이거나, 배열 안 요소끼리 쌍(Pair)으로 묶어 AND 검색할 필요가 없을 때 | `users: [{first:"Alice", last:"White"}, {first:"Bob", last:"Smith"}]`일 때 `first:Alice AND last:Smith`가 **잘못 매칭됨(Cross-object matching)!** |
| **`nested`** | 배열의 **각 객체를 별도의 숨김 Lucene 문서**로 독립 색인 | 배열 안의 각 요소 내부 필드 조합(`user.first='Alice' AND user.last='Smith'`)을 정확히 일치시켜야 할 때 | 검색 시 반드시 전용 **`nested` 쿼리/집계**를 써야 하며, 한 문서에 nested 객체가 수천 개면 색인/수정 비용 급증 |
| **`join`** (`parent-child`) | 동일 샤드 내에 부모 문서와 자식 문서를 별도 문서로 저장 | 부모 1개에 자식이 수만~수백만 개이고, **자식 문서만 매우 빈번하게 독립 갱신**될 때 (예: 게시글-댓글 수십만 개) | 부모와 자식이 반드시 **같은 샤드(`_routing`)**에 있어야 하며, `has_child`/`has_parent` 쿼리는 검색 시 높은 힙/CPU 비용 유발 |
| **`flattened`** | 하위 모든 키-값 쌍을 단일 필드(`keyword` 토큰)로 평탄화 | 쿠버네티스 라벨, 임의 HTTP 헤더처럼 **키 이름이 예측 불가능하게 폭증**하는 객체 | 하위 숫자 필드에 대한 수치 범위(`range`)나 부분 `text` 전문 검색이 제한됨 |

### 4.3 Runtime Fields (Schema-on-Read) vs Indexed Fields (Schema-on-Write)

- **Indexed Fields (Schema-on-Write, 기본):** 색인 시점에 Lucene 역색인·Doc Values에 미리 기록. **검색·집계 속도가 압도적으로 빠르지만** 디스크 공간을 차지하며 과거 데이터 구조 변경 시 `_reindex` 필요.
- **Runtime Fields (Schema-on-Read):** 매핑에 Painless 스크립트만 정의해 두고 디스크 색인을 하지 않음. 쿼리 시 `_source`를 읽어 실시간 계산하므로 **디스크 비용 0, 재색인 없이 즉시 과거 수억 건 데이터에 새 필드 적용** 가능.
- **실무 황금 패턴:** 탐색적 분석이나 긴급 장애 대응 시 먼저 **Runtime Field**로 새 필드를 즉시 만들어 검증한 뒤, 해당 필드가 대시보드·경보에서 상시 고빈도로 쓰이게 되면 정식 **Indexed Field(Ingest Pipeline + Mapping)**로 승격시켜 성능을 확보합니다. (단, Runtime Field를 대량 트래픽 대시보드에 계속 방치하면 CPU가 고갈됨)


---

## 6. 실전 수집 파이프라인 트러블슈팅 & 스키마 설계 패턴

### 6.1 Grok vs Dissect vs Ingest Pipeline 실전 패턴 비교

동일한 Nginx 액세스 로그 한 줄을 처리할 때 3가지 방식의 구현 차이와 선택 기준입니다.

- **대상 원시 로그:** `203.0.113.42 - alice [22/Dec/2026:10:15:30 +0900] "GET /api/v1/orders HTTP/1.1" 200 1842`
1. **Dissect 패턴 (최고 성능 — 고정 공백/대괄호 구조):**
   ```text
   %{source.ip} - %{user.name} [%{log_ts}] "%{http.request.method} %{url.path} %{?proto}" %{http.response.status_code} %{http.response.bytes}
   ```
   `%{?proto}`처럼 `?`를 붙이면 추출만 건너뛰고 버리는 Named Skip 문법이며, `->`를 붙이면 연속된 공백(`%{a->} %{b}`)도 하나로 처리합니다. 정규식 엔진을 전혀 호출하지 않아 초당 처리량이 압도적입니다.
2. **Grok 패턴 (유연성 우선 — 선택적 필드/복잡한 변형 존재 시):**
   ```text
   ^%{IPORHOST:source.ip} - %{USER:user.name} \[%{HTTPDATE:log_ts}\] "%{WORD:http.request.method} %{URIPATHPARAM:url.path} HTTP/%{NUMBER}" %{INT:http.response.status_code:int} %{INT:http.response.bytes:int}
   ```
   Grok에서는 `:int` 캐스팅을 통해 즉시 정수 변환이 가능하지만, 반드시 `^` 앵커를 사용해 백트래킹 폭주를 막아야 합니다.

### 6.2 Logstash Backpressure & `429` 쓰기 거절 대응 아키텍처

대규모 트래픽 스파이크 시 파이프라인 전체의 흐름 제어(Backpressure)가 어떻게 전파되는지 순서대로 이해해야 합니다.

1. **Elasticsearch 색인 포화:** Data 노드의 `write` 스레드 풀 큐(기본 10,000 크기)가 가득 차면 ES가 `_bulk` 요청에 대해 `429 Too Many Requests` (부분 실패 포함)를 응답합니다.
2. **Logstash 재시도 및 큐 적재:** Logstash Elasticsearch Output 플러그인은 `429`나 `503`을 받으면 Exponential Backoff로 해당 배치만 재시도합니다. 만약 **Persistent Queue(`queue.type: persisted`)**가 켜져 있으면 밀리는 이벤트가 디스크 큐에 차곡차곡 쌓입니다.
3. **Beats/Filebeat Backpressure 전달:** PQ의 `queue.max_bytes`까지 차거나 Memory Queue가 가득 차면 Logstash Input(Beats 플러그인)이 ACK를 지연시키고, 이를 감지한 **Filebeat가 로그 파일 읽기(Harvester) 속도를 스스로 늦춥니다.** (파일만 디스크에 남아있다면 데이터 손실 0!)
4. **무한 유입 소스(Syslog UDP / HTTP Webhook)의 함정:** Filebeat처럼 Backpressure를 이해하고 멈춰주는 파일 소스가 아니라, 멈추지 않고 밀어붙이는 **UDP Syslog나 Webhook** 트래픽 앞단에는 반드시 **Kafka(또는 Redis) 버퍼 계층**을 세워야 패킷 드롭을 막을 수 있습니다.

### 6.3 `_update_by_query` vs `_reindex` vs `Runtime Fields` 선택 기준

운영 중 이미 색인된 수억 건 문서에 스키마 변경이나 보강이 필요할 때의 3단계 판단 기준입니다.

| 변경 요구사항 | 최적 해법 | 근거 및 주의사항 |
| :--- | :--- | :--- |
| **기존 필드의 매핑 타입 변경** (`text` → `keyword`, `keyword` → `ip`) 또는 **Primary Shard 수 변경** | **`_reindex`** (새 인덱스 생성 + Alias 원자적 스왑) | 기존 인덱스의 매핑 타입과 Primary Shard 수는 절대 제자리 수정 불가 |
| **매핑 타입은 그대로인데 새 필드 추가·값 보정** (예: 기존 문서에 `region: "KR"` 일괄 추가 또는 새 `ingest` 파이프라인 재적용) | **`_update_by_query?pipeline=...`** (`slices=auto&conflicts=proceed`) | 새 인덱스 생성 없이 제자리에서 `_source`를 읽어 새 버전 세그먼트 기록 (단, 구 문서 톰스톤 `.del` 발생으로 일시적 디스크 2배 사용 가능) |
| **디스크 재색인 비용 없이 즉시 파생 필드 테스트/임시 분석** | **`Runtime Fields`** (또는 **ES\|QL `EVAL`**) | 저장 비용 0; 단, 상시 대시보드 고빈도 조회 시 CPU 병목이 되므로 검증 후 정식 색인으로 승격 |

### 6.4 Domain 3 실전 시험 빈출 함정 Q&A

1. **Q. 자바 애플리케이션 로그의 예외 스택트레이스(20줄짜리)가 Elasticsearch에 20개의 별도 문서로 쪼개져 들어가고 있다. Logstash의 `pipeline.workers`가 8개일 때, 어느 위치에서 Multiline 병합을 해야 해결되는가?**
   - **A.** 반드시 로그 파일을 직접 읽는 **Filebeat (또는 Elastic Agent) 입력 단계(`multiline` 파서)**에서 병합해야 합니다. Logstash `workers > 1` 환경으로 쪼개진 채 넘어가면 각 줄이 다른 스레드로 분산되어 복원이 불가능합니다.
2. **Q. Logstash에 `dead_letter_queue.enable: true`를 설정했다. 어제 매핑 충돌로 DLQ에 500건이 쌓였는데, 오늘 매핑을 고쳤으니 자동으로 ES에 재색인되는가?**
   - **A. 자동으로 재색인되지 않습니다.** DLQ는 오류 문서를 디스크에 안전하게 격리만 해줄 뿐이므로, 별도의 `input { dead_letter_queue { ... } }` Logstash 파이프라인을 실행해 문제 필드를 `mutate` 등으로 교정한 뒤 ES로 재전송해야 합니다.
3. **Q. `Enrich Policy` 원천 인덱스(`cmdb_hosts`)에 오늘 신규 서버 50대를 추가했다. 그런데 새로 유입되는 로그에 해당 50대 서버 정보가 조인되지 않는다. 원인은?**
   - **A.** 원천 인덱스 변경 후 **`POST /_enrich/policy/<policy_name>/_execute`** API를 재실행해 숨김 Enrich 인덱스(`.enrich-*`)를 재생성하지 않았기 때문입니다.


### 6.5 Logstash 모니터링 API & 파이프라인 병목 진단

프로덕션에서 Logstash 처리 속도가 느려질 때는 추측으로 `pipeline.workers`만 늘리지 말고, Logstash가 기본 노출하는 **Node Stats Monitoring API (`localhost:9600`)**를 통해 어느 플러그인이 병목인지 정확히 계측해야 합니다.

```bash
curl -s http://localhost:9600/_node/stats/pipelines?pretty
```

| 확인 지표 (`pipelines.<id>`) | 병목 진단 의미 | 권장 튜닝 조치 |
| :--- | :--- | :--- |
| **`events.duration_in_millis` vs `out`** | `in` 대비 `out`이 적고 Filter 플러그인 개별 소요 시간이 매우 높음 | 무거운 Grok 정규식을 **Dissect**로 교체하거나 `pipeline.workers` 증설 |
| **`plugins.outputs[].bulk_requests.responses`** | Elasticsearch Output에서 `429` 또는 `503` 재시도가 급증 | ES Data 노드 증설, `pipeline.batch.size` 적정화, 또는 Kafka 버퍼 앞단 배치 |
| **`queue.events_count` & `queue.capacity`** | Persistent Queue 사용량이 `max_bytes`에 근접해 상류 Filebeat 정체 | ES 색인 쓰기 속도 확보 및 Logstash 디스크 IOPS 점검 |
| **`reloads.failures > 0`** | `config.reload.automatic: true` 상태에서 문법 오류 설정 배포됨 | `--config.test_and_exit` 옵션으로 CI/CD 단계 사전 문법 검증 필수화 |

또한 **Elastic Stack Monitoring (Metricbeat / Elastic Agent)**을 연동하면 Kibana Stack Monitoring UI에서 Logstash 파이프라인별 CPU, JVM Heap, Event Throughput(EPS), 그리고 각 Filter/Output 플러그인의 지연 그래프를 실시간으로 추적할 수 있습니다.
