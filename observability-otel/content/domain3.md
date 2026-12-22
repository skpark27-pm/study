# Domain 3: Grafana LGTM 스택 (Loki · Tempo · Mimir/Thanos) (25%)

**Domain 3 (25%)**은 오픈소스 클라우드 네이티브 관측성의 사실상 표준인 **Grafana LGTM 스택 (Loki: Logs, Grafana: Visualization, Tempo: Traces, Mimir/Thanos: Long-Term Metrics)**의 아키텍처, 쿼리 언어(**LogQL · TraceQL**), 데이터소스 상관관계(**Exemplars & Derived Fields**), 그리고 GitOps 기반 **Grafana Provisioning** 및 장기 스토리지 비용 최적화 전략을 다룹니다.

---

## 1. Grafana 시각화, Template Variables & GitOps Provisioning

Grafana는 단순 차트 UI가 아니라 Prometheus/Mimir, Loki, Tempo, SQL DB 등 이종 백엔드를 단일 화면에서 상관관계로 엮는 **통합 관측성 포털**입니다.

### Template Variables & Chained Dynamic Filters (계층형 동적 필터)

수백 개 마이크로서비스마다 대시보드를 복사해 만들면(Copy-Paste Dashboard) 새로운 SLO 패널을 하나 추가할 때 수십 개 JSON을 고쳐야 합니다. 이를 해결하는 핵심이 **Chained Template Variables**입니다.

```text
$datasource (Prometheus/Mimir 선택)
  └─▶ $cluster: label_values(up, cluster)
        └─▶ $namespace: label_values(kube_pod_info{cluster="$cluster"}, namespace)
              └─▶ $service: label_values(http_requests_total{cluster="$cluster", namespace="$namespace"}, service)
```

- **성능 함정과 모범 사례:**
  1. **변수 쿼리 범위 제한:** `label_values(namespace)`처럼 전체 메트릭을 스캔하는 대신 `kube_pod_info`나 `up`처럼 카디널리티가 작고 가벼운 메트릭을 지정해야 대시보드 로딩이 빠릅니다.
  2. **`All` 옵션 및 `Include All` 정규식 주의:** 변수 값이 수백 개인 `$pod`에 `All`을 선택해 `pod=~"$pod"` 정규식으로 쿼리하면 거대한 정규식이 생성되어 TSDB가 느려집니다. 다중 선택 시에도 상위 집계(`sum by (service)`)를 기본으로 두고 패널 반복(`Repeat by variable`)은 소수 항목에만 제한해야 합니다.
  3. **`$__rate_interval` 사용:** PromQL 패널에서 `[5m]`을 하드코딩하는 대신 Grafana 내장 변수 **`$__rate_interval`**을 사용하면, 사용자가 5분 화면을 보든 90일 화면을 보든 `max(scrape_interval * 4, $__interval)`을 자동 계산해 `rate()` 구간 끊김(`No data`)과 과도한 스무딩을 동시에 방지합니다.

### Observability-as-Code: Grafana Provisioning (GitOps)

프로덕션 Grafana UI에서 마우스로 대시보드를 클릭해 수정하는 행위(**ClickOps**)는 변경 감사 추적 불가, 환경 간 드리프트, 컨테이너 장애 시 설정 유실이라는 심각한 운영 리스크를 유발합니다.

| Provisioning 방식 | 작동 원리 | 장점 | 제약 및 운영 규칙 |
| :--- | :--- | :--- | :--- |
| **File-based YAML (`/etc/grafana/provisioning/`)** | Kubernetes ConfigMap 또는 Helm Chart로 `datasources/*.yaml`, `dashboards/*.yaml`, `alerting/*.yaml` 마운트 | 외부 도구 없이 Grafana 기동 즉시 자동 프로비저닝; GitOps(ArgoCD/Flux)와 자연스럽게 통합 | UI에서 직접 수정·저장이 잠기므로(또는 재시작 시 덮어쓰기) 개발자는 JSON/Grafonnet 수정 후 PR로 반영 |
| **Terraform Grafana Provider / Grizzly** | Terraform HCL 또는 Grafana Grizzly(`grr`) CLI로 Grafana HTTP API를 선언적 관리 | 멀티 조직(Org), 폴더 RBAC, 알림 연락처, 대시보드를 코드 상태로 Diff·Plan·Apply 검증 | CI 파이프라인에 Grafana Service Account 토큰 관리 및 상태(State) 동기화 필요 |
| **Grafonnet / Jsonnet / Foundation SDK** | 수천 줄짜리 raw JSON을 직접 편집하지 않고 코드(Jsonnet/Go/TS)로 재사용 가능한 대시보드 라이브러리 생성 | 팀별 표준 RED/USE 패널을 함수처럼 호출해 전사 대시보드 일관성 100% 보장 | 학습 곡선이 존재하나 대규모 플랫폼 팀의 표준 방식 |

### Grafana Transformations vs Data Source Query & Unified Alerting

- **Transformations 활용 경계:** 서로 다른 데이터소스(예: Mimir의 서비스별 에러율 + PostgreSQL의 팀 소유자/담당자 테이블)를 합쳐야 할 때 Grafana Panel의 **`Join by field`** Transformation을 사용합니다. 반면 수백만 개 시계열 필터링이나 백분위수 계산처럼 무거운 연산은 반드시 브라우저(Transformations)가 아니라 **백엔드 쿼리(PromQL/LogQL)**에서 먼저 축소(Reduce)한 뒤 가져와야 합니다.
- **Grafana Unified Alerting & RBAC:** Grafana의 통합 알림 엔진은 Prometheus/Mimir, Loki, SQL 결과를 **Server-side Expression (`Reduce`, `Math`, `Resample`)**으로 조합해 단일 알림 규칙을 만들 수 있습니다. 또한 멀티테넌트 조직에서는 **Folder RBAC + Data Source Permissions**를 적용해 A팀이 B팀의 민감 고객 로그(Loki)를 조회하지 못하도록 격리합니다.

---

## 2. Grafana Loki & LogQL 아키텍처 (Index-Light Logging)

전통적인 ELK(Elasticsearch) 스택은 로그 JSON의 **모든 단어와 모든 필드**를 역인덱싱(Full-text Inverted Index)하므로, 로그량이 하루 수 테라바이트만 넘어도 막대한 JVM 힙 메모리와 SSD IOPS 비용이 발생합니다. **Grafana Loki**는 **"Like Prometheus, but for logs"** 철학으로 이 비용 구조를 근본적으로 뒤집었습니다.

### Loki의 Index-Light 설계: Stream Labels vs Chunks vs Structured Metadata

```text
[OTel Collector / Promtail / Alloy]
        │  (Labels: {cluster="prod", namespace="pay", app="checkout"})
        │  (Structured Metadata: trace_id="4bf9...", user_id="u1029")
        │  (Log Line: "2026-12-22T09:00:01Z ERROR payment gateway timeout")
        ▼
  [Loki Distributor] ──▶ [Loki Ingester] (스트림별 청크 압축 버퍼링 + WAL)
                              │
                              ▼ (플러시: 1~2시간 또는 청크 크기 도달)
                  ┌───────────────────────┐
                  │   Object Storage      │
                  │  (S3 / GCS / MinIO)   │
                  │  · TSDB Index (소형)   │
                  │  · Gzip/Zstd Chunks   │
                  └───────────────────────┘
```

1. **Stream Labels (저카디널리티 인덱스 키):**
   - `cluster`, `namespace`, `app`, `env`, `level`처럼 값의 종류가 적고(수십~수천 개) Prometheus 라벨과 일치하는 핵심 메타데이터만 인덱싱합니다.
   - **치명적 안티패턴 (시험 최빈출):** `trace_id`, `request_id`, `client_ip`, `user_id`를 Loki Stream Label로 지정하면 고유 라벨 조합마다 별도의 로그 스트림과 수 KB짜리 초소형 청크(**Tiny Chunks**)가 수억 개 생성되어 **Ingester OOM 및 인덱스 폭발**로 클러스터가 마비됩니다.
2. **Structured Metadata (Loki v3+ 고카디널리티 해법):**
   - `trace_id`, `pod_uid`, `request_id`처럼 검색은 필요하지만 인덱싱하면 안 되는 고카디널리티 키-값은 스트림 라벨이 아닌 **Structured Metadata**로 첨부합니다.
   - 인덱스를 전혀 키우지 않고 청크 블록 내부 메타데이터로 함께 압축 저장되며, **Bloom Filters**와 결합하면 특정 `trace_id`가 포함되지 않은 청크를 읽지 않고 건너뛰어 고속 필터링이 가능합니다.

### LogQL 문법 및 쿼리 최적화 (`Filter before Parse` 원칙)

LogQL은 **Log Stream Selector + Log Pipeline**으로 구성된 **Log Query**와, 이를 시계열 수치로 변환하는 **Metric Query**로 나뉩니다.

```logql
# ✅ 최적화된 LogQL: 스트림 선택 → 저렴한 문자열 필터(|=) → 무거운 파싱(| json) → 파싱된 필드 필터
sum by (namespace, app) (
  rate(
    {cluster="prod", namespace="checkout"}
    |= "timeout"
    != "healthcheck"
    | json
    | status >= 500
    | latency_ms > 1000
    [5m]
  )
)

# ❌ 최악의 LogQL (타임아웃 유발): 모든 200 OK 정상 로그까지 전부 JSON 파싱한 뒤 마지막에 문자열 필터
{cluster="prod", namespace="checkout"} | json | status >= 500 |= "timeout"
```

- **왜 순서가 중요한가?** `|= "timeout"` 같은 단순 **Line Filter**는 바이트 스트림 수준에서 초당 수 GB를 초고속 스캔해 관련 없는 99% 로그를 즉시 탈락시킵니다. 반면 `| json`, `| logfmt`, `| regexp` **Parser**는 매 라인을 구조화 파싱하므로 CPU 비용이 수십 배 높습니다. 따라서 항상 **Label Selector → Line Filter(`|=`, `!=`, `|~`) → Parser(`| json`) → Label Filter(`| status >= 500`)** 순서를 지켜야 합니다.
- **Loki 마이크로서비스 확장 컴포넌트:**
  - **Write Path:** `Distributor` (해시 링 검증 및 복제 분배) → `Ingester` (메모리 청크 조립, Replication Factor=3 및 WAL 보호 후 S3 플러시).
  - **Read Path:** `Query Frontend` (대용량 7일 쿼리를 1시간 단위 샤드로 쪼개어 캐싱 및 병렬 큐잉) → `Query Scheduler` → `Querier` (객체 스토리지 청크 + Ingester 미플러시 메모리 병합 스캔).
  - **Background:** `Compactor` (인덱스 병합 및 보존 기간 만료 데이터 삭제).

---

## 3. Grafana Tempo & TraceQL 분산 트레이싱

### Zero-Index 오브젝트 스토리지 아키텍처

과거 Jaeger/Zipkin은 트레이스를 검색하기 위해 Elasticsearch나 Cassandra 같은 고비용 인덱스 클러스터를 함께 운영해야 했습니다. **Grafana Tempo**는 **오직 객체 스토리지(S3/GCS/Azure Blob)만**을 영속 저장소로 사용하는 **Zero-Index** 트레이싱 백엔드입니다.

- **어떻게 인덱스 없이 빠르게 찾는가?**
  1. `TraceID`를 해싱해 블록 내 Bloom Filter와 Parquet/vParquet 컬럼형 포맷의 인덱스 페이지에 직접 접근하므로, Exemplar나 Loki 로그에서 얻은 `TraceID` 조회는 밀리초 단위로 완료됩니다.
  2. 최근 유입된 트레이스는 Ingester 메모리에 유지되다가 일정 크기마다 블록으로 S3에 플러시되고 Compactor가 대용량 Parquet 블록으로 압축합니다.

### TraceQL: 구조적 스팬 쿼리 언어

Tempo v2+의 **TraceQL**은 단순 태그 일치를 넘어 분산 호출 그래프의 **부모-자식 및 조상-후손 구조(Structural Operators)**를 직접 질의할 수 있습니다.

| TraceQL 연산자 | 의미 | 실전 쿼리 예시 |
| :--- | :--- | :--- |
| `{ ... } && { ... }` | **동일 트레이스 내** 두 조건의 스팬 모두 존재 | `{ resource.service.name="api" } && { span.http.status_code=503 }` |
| `A >> B` | **Descendant (후손):** 스팬 A 아래의 어느 깊이든 자손 스팬 B가 호출됨 | `{ resource.service.name="checkout" } >> { span.db.system="postgresql" && duration > 300ms }` |
| `A > B` | **Child (직계 자식):** 스팬 A가 스팬 B를 직접 호출 | `{ name="POST /orders" } > { span.rpc.service="InventoryService" && status=error }` |
| `A ~ B` | **Sibling (형제):** 동일 부모 아래 스팬 A와 B가 함께 호출됨 | `{ name="cache.get" } ~ { name="db.query" }` |
| `count() > N` | 스팬 집계 조건 (N+1 쿼리 탐지 등) | `{ resource.service.name="catalog" } >> { span.db.system="mysql" } \| count() > 50` |

> **실무 팁 (N+1 쿼리 탐지):** TraceQL의 `count() > 50`이나 `by(resource.service.name)` 집계 파이프를 사용하면 단일 API 요청 안에서 SQL 쿼리를 50번 이상 반복 호출하는 N+1 안티패턴 트레이스만 쏙 골라낼 수 있습니다!

### Tempo Metrics-Generator & Exemplars 연동

- **Metrics-Generator:** Tempo 내부에서 수집 중인 스팬을 실시간 분석해 두 가지 핵심 메트릭을 생성하고 Mimir/Prometheus로 `remote_write` 합니다:
  1. **`span-metrics`:** `traces_spanmetrics_calls_total`, `traces_spanmetrics_duration_seconds_bucket` (앱 코드 수정 없이 모든 서비스의 RED 메트릭 생성).
  2. **`service-graphs`:** `traces_service_graph_request_total`, `traces_service_graph_request_failed_total` (Grafana Service Map 및 Node Graph 시각화 데이터원).
- **주의할 함정 (Sampling vs Metrics-Generator):** 만약 애플리케이션이나 OTel Collector 앞단에서 5% Head Sampling을 적용한 뒤 Tempo로 보냈다면, Tempo Metrics-Generator가 만든 `traces_spanmetrics_calls_total`은 **전체 트래픽의 5%만 반영**합니다. 정확한 전체 RPS/에러율 SLO 메트릭은 반드시 샘플링 이전의 앱 SDK 또는 Collector `spanmetrics` 커넥터에서 산출해야 합니다.
- **Exemplars 활성화 요건:** (1) OTel SDK가 활성 Span 내에서 메트릭 기록, (2) Prometheus 스크랩 시 OpenMetrics 포맷 협상 및 `--enable-feature=exemplar-storage` (또는 Mimir `max_global_exemplars_per_user`), (3) Grafana Prometheus 데이터소스 설정에서 Exemplars → Tempo 데이터소스 매핑.

---

## 4. 장기 메트릭 저장소: Grafana Mimir vs Thanos & Federation

단일 Prometheus 서버는 로컬 디스크에 묶여 있어 (1) 수개월~수년 장기 보관, (2) 수천만~수억 개 활성 시계열 확장, (3) 수십 개 Kubernetes 클러스터의 단일 글로벌 쿼리 뷰, (4) 팀별 멀티테넌트 격리에 한계가 있습니다. 이를 해결하는 대표 CNCF 아키텍처가 **Grafana Mimir**와 **Thanos**입니다.

### Grafana Mimir vs Thanos 아키텍처 정밀 대조

| 비교 차원 | Grafana Mimir | Thanos (Sidecar 모드) | Thanos (Receive 모드) |
| :--- | :--- | :--- | :--- |
| **수집 방식** | **Push 전용 (`remote_write` / OTLP)** | 각 Prometheus 옆 **Sidecar(Pull 친화)** + S3 업로드 | Push (`remote_write` 수신 Hashring) |
| **방화벽/폐쇄망 환경** | **유리 (아웃바운드 HTTPS Push만 허용되면 동작)** | 불리 (중앙 Querier가 각 프라이빗 클러스터 Sidecar로 인바운드 gRPC 접속 필요) | 유리 (아웃바운드 Push 가능) |
| **로컬 Prometheus 필요 여부** | Prometheus **Agent 모드** 또는 OTel Collector만으로 충분 (로컬 TSDB 불필요) | 각 클러스터에 완전한 로컬 Prometheus(2h+ TSDB) 유지 | Agent/Prometheus에서 Push 가능 |
| **HA 중복 제거 (Deduplication)** | `distributor`가 `ha_tracker`(cluster/replica 라벨)로 **수집 시점에 즉시 1개만 저장** (스토리지 비용 절감) | 두 HA Prometheus 블록을 모두 S3에 올린 뒤 **쿼리 시점(`Querier`)에 중복 제거** | Hashring 복제 계수 기반 |
| **쿼리 가속 구조** | Query Frontend 분할 + Sharded Querier + TSDB Index Cache + Split Compactor | Query Frontend + Store Gateway (인덱스 캐시) + Querier | 동일 (Store Gateway + Querier) |
| **멀티테넌트 격리** | 네이티브 내장 (`X-Scope-OrgID` 헤더별 수집 한도, Ruler, Alertmanager 완전 격리) | 제한적 (외부 프록시/라벨 강제 추가 필요) | Soft Tenancy (`THANOS-TENANT` 헤더) |

### Prometheus Hierarchical Federation vs Remote Write

- **Hierarchical Federation (`/federate`):** 상위 글로벌 Prometheus가 하위 클러스터 Prometheus의 `/federate?match[]={__name__=~"job:.*"}` 엔드포인트를 주기적으로 스크랩하는 방식입니다.
  - **올바른 용도:** 하위 클러스터에서 **Recording Rule로 사전 집계된 소수 핵심 메트릭(`job:...`)**만 대역폭 제한이 있는 엣지/지사 환경에서 본사로 끌어올 때.
  - **치명적 오답:** 모든 원시 파드·히스토그램 버킷 메트릭(`match[]={__name__=~".+"}`)을 Federation으로 긁어오는 것 → 상위 Prometheus 1대가 전사 모든 시계열 카디널리티를 떠안고 즉시 OOM 붕괴합니다. 원시 전수 중앙 수집이나 장기 보관은 반드시 **`remote_write` → Mimir/Thanos**를 써야 합니다.

### Downsampling & Tiered Retention (장기 보관 비용 최적화)

1년 치 메트릭을 15초 해상도 원시 데이터로 조회하면 1개 시계열만 해도 210만 개 이상의 샘플을 디스크/S3에서 읽어야 합니다.
- **Compactor Downsampling 전략:**
  - `0 ~ 14일`: **Raw (15s~30s)** 고해상도 유지 → 정밀 장애 분석 및 `irate()`/`[5m]` 급증 탐지.
  - `14일 ~ 90일`: **5m Downsampled** 블록 생성 (각 5분 창 내의 `min`, `max`, `sum`, `count`, `counter` 보존).
  - `90일 ~ 2년+`: **1h Downsampled** 블록 유지 (원시 샘플 삭제 가능) → 연간 용량 계획(Capacity Planning) 대시보드가 0.5초 만에 응답.
- **주의할 함정:** 다운샘플링된 1h 해상도 구간을 조회할 때 PromQL 윈도우를 `[5m]`으로 잡으면 한 구간 내 샘플이 0~1개뿐이라 `rate()` 결과가 빈 벡터(`No data`)로 나옵니다. 장기 다운샘플링 조회 시에는 `$__rate_interval` 또는 `[2h]` 이상 충분한 윈도우를 사용해야 합니다.

---

## 5. Grafana Alloy (차세대 통합 텔레메트리 에이전트) & 데이터소스 연결 실무

Grafana Labs 생태계에서 기존의 `Promtail`(로그 수집기)과 `Grafana Agent`는 **Grafana Alloy**로 통합되었습니다. 클라우드 네이티브 아키텍처 면접과 LGTM 설계에서 OTel Collector와 함께 자주 비교되는 핵심 구성 요소입니다.

### Grafana Alloy vs OpenTelemetry Collector 비교

| 비교 항목 | Grafana Alloy | OpenTelemetry Collector |
| :--- | :--- | :--- |
| **기반 엔진 및 철학** | OTel Collector 컴포넌트 + Prometheus 스크랩 엔진 + Loki/Pyroscope 파이프라인을 단일 **River(Alloy) 선언형 HCL-유사 구문**으로 통합 | CNCF 공식 벤더 중립 OTel 표준 파이프라인 (`YAML` 기반 `receivers/processors/exporters`) |
| **강점** | Grafana LGTM(Mimir·Loki·Tempo·Pyroscope)과 **네이티브 통합**, 내장 Kubernetes Prometheus Sharding(Clustering) 및 eBPF(Beyla) 내장 | CNCF 산업 표준, 모든 벤더·클라우드 지원, OTTL 변환 및 커뮤니티 광범위한 Receiver/Exporter 생태계 |
| **선택 기준** | 전사 관측성 백엔드가 Grafana LGTM(Cloud/Enterprise)으로 통일되어 있고 단일 바이너리로 Prom+Log+Trace+Profile을 모두 다룰 때 | 벤더 중립성, CNCF OTel 표준 준수, 다수 이종 SaaS/온프레미스 백엔드 동시 라우팅이 핵심일 때 |

### Grafana Data Source Correlation (Loki · Tempo · Mimir 상호 점프 설정)

실제 Grafana 프로비저닝 YAML(`datasources.yaml`)에서 3대 신호가 클릭 한 번으로 연결되도록 구성하는 핵심 연결 필드는 다음과 같습니다:

```yaml
apiVersion: 1
datasources:
  - name: Mimir
    type: prometheus
    uid: mimir-ds
    url: http://mimir-nginx.observability.svc/prometheus
    jsonData:
      httpMethod: POST
      exemplarTraceIdDestinations:
        - name: traceID
          datasourceUid: tempo-ds   # Metric Exemplar → Tempo 트레이스 점프

  - name: Loki
    type: loki
    uid: loki-ds
    url: http://loki-gateway.observability.svc
    jsonData:
      derivedFields:
        - datasourceUid: tempo-ds   # Log 내 trace_id 정규식/JSON 추출 → Tempo 점프
          matcherRegex: '"trace_id":"([a-f0-9]+)"'
          name: TraceID
          url: '$${__value.raw}'

  - name: Tempo
    type: tempo
    uid: tempo-ds
    url: http://tempo-query-frontend.observability.svc:3200
    jsonData:
      tracesToLogsV2:
        datasourceUid: loki-ds      # Tempo Span → 동일 trace_id Loki 로그 점프
        filterByTraceID: true
        filterBySpanID: false
      tracesToMetrics:
        datasourceUid: mimir-ds     # Tempo Span → Mimir RED 메트릭 점프
      serviceMap:
        datasourceUid: mimir-ds     # Tempo Service Graph 메트릭 조회용
```

- **Derived Fields vs TracesToLogs:**
  - **Loki → Tempo (`derivedFields`):** 로그 본문이나 Structured Metadata의 `trace_id`를 정규식(`matcherRegex`)으로 파싱해 로그 줄 옆에 `[Tempo]` 링크 버튼을 자동 생성합니다.
  - **Tempo → Loki (`tracesToLogsV2`):** 트레이스 스팬을 클릭했을 때 해당 스팬의 `service.name`과 `trace_id` 조건으로 Loki LogQL 쿼리를 자동 실행해 바로 아래에 관련 로그를 펼쳐 보여줍니다.

---

## 6. Loki · Tempo · Mimir 프로덕션 튜닝 & 장애 대응 가이드

### 1. Loki 쿼리 타임아웃 & 메모리 튜닝

- **Split & Parallelism:** `Query Frontend`의 `split_queries_by_interval: 15m` ~ `1h`와 `max_outstanding_per_tenant`를 조정해 7일 치 대용량 로그 검색이 단일 Querier를 뻗게 만들지 않도록 병렬 샤딩합니다.
- **Loki Compactor & Retention:** S3에서 만료된 로그를 삭제하려면 반드시 `compactor.retention_enabled: true`와 `limits_config.retention_period: 720h`를 함께 활성화해야 합니다(기본값은 무기한 보관).
- **Loki Ruler (로그 기반 경보 & Recording Rules):** 애플리케이션에서 메트릭으로 미처 뽑지 못한 특정 에러 로그 패턴(예: `OutOfMemoryError` 또는 결제 게이트웨이 특정 에러 코드)이 발생했을 때 LogQL Metric Query를 `Loki Ruler`에 등록하면 Alertmanager로 즉시 경보를 쏘거나 Mimir로 `remote_write` Recording Rule 메트릭을 저장할 수 있습니다.

### 2. Tempo TraceQL 성능과 Parquet/Compactor 전략

- **최근 데이터 vs 과거 블록:** 최근 수 시간 트레이스는 Ingester 메모리에 있어 빠르지만, 과거 수일 전 트레이스를 TraceQL로 광범위 검색할 때는 S3의 Parquet 블록을 읽어야 합니다. 따라서 TraceQL 실행 시에는 반드시 **`resource.service.name`과 짧은 시간 범위**를 우선 지정해 불필요한 블록 스캔을 최소화합니다.
- **Max Bytes Per Trace & Span Limit:** 무한 재귀 호출이나 배치 잡에서 스팬 10만 개짜리 거대 단일 트레이스가 들어오면 Tempo Ingester 메모리가 고갈될 수 있습니다. `max_bytes_per_trace`와 Collector의 스팬 상한을 설정해 보호해야 합니다.

### 3. Mimir & Thanos 멀티클러스터 운영 함정

- **Out-of-Order Ingestion (순서 어긋난 샘플 유입):** IoT 엣지 디바이스나 네트워크 단절 후 재전송(Persistent Queue)된 과거 타임스탬프 메트릭이 들어올 때, 기본 설정의 TSDB는 현재 Head보다 오래된 샘플을 `out of order sample` 오류로 거부합니다. Mimir(`out_of_order_time_window: 1h`) 및 최신 Prometheus(`storage.tsdb.out_of_order_time_window`)에서 허용 창을 열어주어야 유실을 막을 수 있습니다.
- **Mimir `ha_tracker` 중복 제거 조건:** 2대의 HA Prometheus(`replica=prom-a`, `replica=prom-b`)가 동일 메트릭을 Mimir에 `remote_write` 할 때, Mimir Distributor는 **`cluster` + `__replica__` 라벨**을 보고 선출된 리더 1대의 샘플만 기록하고 나머지는 드롭합니다. 만약 두 Prometheus에 서로 다른 `cluster` 값을 주거나 `__replica__` 라벨을 누락하면 Mimir는 이를 별개의 시계열로 인식해 2배의 스토리지 비용과 이중 카운팅을 초래합니다!

---

## 7. Domain 3 실전 아키텍처 함정 및 시나리오 점검표

| 시험/실무 시나리오 | 흔한 오답 선택 | 정답 아키텍처 및 근거 |
| :--- | :--- | :--- |
| **"Loki에 `trace_id`와 `user_id`를 스트림 라벨로 추가했더니 클러스터가 OOM으로 죽었다."** | Loki Ingester 파드 수만 늘리고 계속 스트림 라벨로 유지한다. | 고카디널리티 키(`trace_id`, `user_id`)는 스트림 라벨에서 즉시 제거하고 **Loki Structured Metadata**로 이동해 인덱스 폭발(Tiny Chunks)을 원천 차단한다. |
| **"LogQL 쿼리 `{app='order'} \| json \| status >= 500 \|= 'DB timeout'`이 매번 60초 타임아웃된다."** | `json` 대신 더 복잡한 `regexp` 파서를 맨 앞에 둔다. | **`Filter before Parse`** 원칙에 따라 가장 저렴한 라인 필터 `\|= "DB timeout"`을 **`\| json` 파서 앞**으로 옮겨 99% 무관한 로그를 파싱 전에 버린다. |
| **"Grafana 대시보드에서 90일 범위를 선택하자 `rate(http_requests_total[1m])` 그래프가 전부 빈칸(`No data`)이 된다."** | Prometheus `scrape_interval`을 1초로 줄인다. | 장기 구간에서는 다운샘플링(5m/1h) 해상도로 조회되므로 `[1m]` 창에 샘플이 부족하다. 하드코딩 대신 **`$__rate_interval`**을 사용한다. |
| **"프라이빗 망에 있는 20개 클러스터의 메트릭을 본사 중앙으로 모으려는데 인바운드 방화벽 오픈이 불가능하다."** | Thanos Sidecar 모드를 배포해 중앙 Querier가 20개 클러스터로 접속하게 한다. | 인바운드 접속이 막혀 있으면 Pull 기반 Sidecar는 동작하지 않는다. 아웃바운드 HTTPS Push만 사용하는 **Grafana Mimir(또는 Thanos Receive)** + Prometheus Agent `remote_write`를 선택한다. |

---

## 8. LGTM 스택 통합 점검: Query Performance, Caching & Multi-Tenancy

대규모 엔터프라이즈에서 Grafana LGTM(Loki, Tempo, Mimir) 스택이 느려지거나 비용이 급등할 때 가장 먼저 점검해야 할 캐싱·테넌트·백엔드 연동 아키텍처 패턴입니다.

### LGTM 공통 캐싱 계층 (Memcached / Redis 역할 분리)

Mimir, Loki, Tempo는 모두 오브젝트 스토리지(S3/GCS)를 영속 저장소로 쓰기 때문에, 캐싱 없이 과거 30일 데이터를 반복 조회하면 S3 GET API 호출 비용과 쿼리 레이턴시가 크게 증가합니다.

| 캐시 종류 | 적용 대상 (Loki / Mimir / Tempo) | 저장 내용 및 아키텍처 효과 |
| :--- | :--- | :--- |
| **Results Cache** | Mimir · Loki `Query Frontend` | 이미 계산된 시간대별 PromQL/LogQL 최종 JSON 결과를 캐싱해 동일 대시보드를 50명이 동시에 새로고침해도 백엔드 쿼리 부하를 `0`으로 유지 |
| **Chunks / Parquet Cache** | Mimir `Store-Gateway` · Loki `Querier` · Tempo | S3에서 읽어온 압축 시계열 청크·로그 청크·Parquet 트레이스 페이지를 메모리에 보관해 반복 범위 검색 시 S3 다운로드 지연과 Egress 비용 제거 |
| **Index / Deduplication Cache** | Mimir · Loki `Ingester` / `Store-Gateway` | TSDB 포스트링/인덱스 조회 결과와 Ingester 중복 쓰기 필터링 상태 캐싱 |

### 멀티테넌트 격리 모델 (`X-Scope-OrgID` vs RBAC)

- **백엔드 테넌트 격리 (`X-Scope-OrgID`):** Mimir, Loki, Tempo 모두 멀티테넌시 모드를 켜면 모든 수집(`push`/`remote_write`)과 조회 HTTP 요청 헤더에 **`X-Scope-OrgID: <tenant-id>`**를 요구합니다. 이를 통해 `payments-team`의 로그와 메트릭이 `marketing-team`의 데이터와 S3 경로 수준에서 완전히 분리됩니다.
- **Grafana Cross-Tenant 조회 주의:** 관리자가 전사 통합 뷰를 보기 위해 여러 테넌트를 동시에 조회해야 할 경우, Mimir/Loki의 Federation Header(`X-Scope-OrgID: tenant-a|tenant-b`)를 지원하는 데이터소스 설정을 사용하되 일반 개발자 팀용 Data Source에는 단일 테넌트 ID만 고정하고 Grafana RBAC으로 접근을 제한해야 정보 유출을 막을 수 있습니다.
- **Grafana Query Inspector 활용:** 대시보드 패널이 느릴 때는 패널 메뉴의 `Inspect → Query` 및 `Stats` 탭을 열어 **백엔드 쿼리 실행 시간(Data source execution)**이 느린지, 아니면 **브라우저 Transformations/렌더링**이 느린지 즉시 분리 진단할 수 있습니다.

### Grafana Dashboards: Library Panels, Alerts Annotation & Kiosk Mode

엔터프라이즈 환경에서 다수의 팀 대시보드가 공통적으로 쓰는 핵심 SLO/RED 패널(예: "전사 표준 API 에러율 패널")을 수정할 때 수십 개 JSON을 일일이 고치지 않으려면 **Grafana Library Panels**를 활용합니다. Library Panel로 한 번 정의해 두면 여러 대시보드에서 참조(Link)할 수 있어 원본 패널 1개 수정 시 모든 대시보드가 일관되게 업데이트됩니다.

또한 관측성 상황실(NOC/War Room) 대형 모니터나 임베디드 운영 포털에는 URL 쿼리 파라미터 **`&kiosk`**(사이드바·상단 네비게이션 숨김)와 **`&refresh=30s`**를 조합하고, CI/CD 배포 이벤트와 인시던트 시작·종료 시각을 **Grafana Annotations**로 중첩 표시하면 비전문 운영자도 실시간 이상 징후와 배포 시점 간의 인과관계를 한눈에 파악할 수 있습니다. 마지막으로 `Data Links`를 패널 값에 걸어두면 특정 서비스 행 클릭 시 `$__data.fields.service` 변수를 넘기며 상세 서비스 드릴다운 대시보드로 매끄럽게 이동합니다.
