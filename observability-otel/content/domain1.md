# Domain 1: OpenTelemetry & 관측성 3대 신호 (25%)

**Domain 1 (25%)**은 벤더 중립적 클라우드 네이티브 계측 표준인 **OpenTelemetry (OTel)**와 관측성의 3대 핵심 신호(**Traces · Metrics · Logs**)를 중심으로, 애플리케이션 코드 계측부터 **Context Propagation**, **OTel Collector 파이프라인 설계**, **Agent/Gateway 2티어 토폴로지**, 그리고 프로덕션 비용·안정성을 좌우하는 **Head vs Tail Sampling 및 백프레셔 보호**까지를 다룹니다.

> **핵심 원칙:** OpenTelemetry는 "데이터 저장소(Storage)나 대시보드 UI"가 아닙니다. Prometheus, Grafana, Loki, Tempo, Jaeger 또는 상용 APM으로 데이터를 표준화된 **OTLP (OpenTelemetry Protocol)** 형태로 생성·수집·변환·라우팅하는 **계측 API/SDK + 수집기(Collector) 생태계**입니다.

---

## 1. 관측성의 3대 신호(Three Pillars)와 상관관계 통합

분산 시스템에서 단일 신호만으로는 장애의 전체 그림을 볼 수 없습니다. 3대 신호는 각기 다른 정보 밀도와 비용 구조를 가지며, **상호 연결(Correlation)**될 때 비로소 진정한 관측성을 발휘합니다.

### 3대 신호(+ Profiling) 심층 비교 매트릭스

| 신호 (Signal) | 본질적 표현 단위 | 강점 (Best For) | 구조적 한계 (Limitation) | 대표 저장소 / 쿼리 |
| :--- | :--- | :--- | :--- | :--- |
| **Metrics (메트릭)** | 타임스탬프 + 수치 + 저카디널리티 라벨 집합 | **최저 저장 비용**, 장기간 추세 분석, 수학적 집계(`rate`, `quantile`), 실시간 경보 및 SLO 판정 | 개별 요청 ID·사용자별 세부 문맥이나 실행 분기 경로 복원 불가; 고카디널리티 라벨 시 TSDB 붕괴 | Prometheus · Mimir · Thanos / **PromQL** |
| **Traces (트레이스)** | 요청 1건의 인과관계 DAG (`Trace` = `Span` 트리) | 마이크로서비스·메시지 큐를 가로지르는 지연 병목 서비스 식별, 직렬/병렬 호출 구조 파악 | 전수 수집 시 네트워크·스토리지 비용이 매우 높아 **샘플링(Sampling)** 전략이 사실상 필수 | Grafana Tempo · Jaeger / **TraceQL** |
| **Logs (로그)** | 특정 시점의 이산적(Discrete) 텍스트/구조화 이벤트 | 예외 스택 트레이스, 상세 비즈니스 검증 오류, 보안·규제 감사 증적, 개별 변수 덤프 | 초당 수백만 건 발생 시 인덱싱·저장 비용 폭증; 라벨 없는 평문 로그는 집계 효율 저하 | Grafana Loki · Elasticsearch / **LogQL** |
| **Profiles (연속 프로파일링)** | 주기적 CPU/메모리 콜스택 샘플 (pprof/eBPF) | 코드 라인/함수 단위 CPU 점유율 및 메모리 누수 핫스팟 규명 (OTel 제4의 신호로 편입 진행) | 요청 단위 비즈니스 문맥보다는 프로세스/스팬 단위 리소스 소비 분석에 특화 | Grafana Pyroscope / Flamegraph |

### 3대 신호 통합 상관관계(Correlation) 3대 연결 고리

단순히 Prometheus, Loki, Tempo를 따로 띄워놓는 것은 "3개의 사일로"일 뿐입니다. Grafana 환경에서 장애 평균 복구 시간(MTTR)을 줄이려면 아래 3가지 연결 고리를 반드시 구축해야 합니다.

1. **Metric → Trace (`Exemplars`):**
   - Prometheus 히스토그램 버킷이나 카운터 샘플에 대표 요청의 `trace_id`를 OpenMetrics **Exemplar**로 첨부합니다.
   - 대시보드의 p99 지연 스파이크 그래프 위에 찍힌 별(★) 마커를 클릭하면 즉시 해당 시간대 느린 요청의 Tempo 트레이스로 이동합니다.
2. **Trace ↔ Log (`trace_id` / `span_id` 구조화 주입):**
   - 애플리케이션 로거(Zap, Logback, structlog 등)가 활성 OTel Span 컨텍스트에서 `trace_id`와 `span_id`를 JSON 로그 필드에 자동 주입합니다.
   - Tempo에서 에러 스팬을 보고 `Logs for this span` 버튼을 누르면 Grafana가 해당 시간 범위와 `trace_id`로 Loki를 즉시 필터링합니다.
3. **공통 Resource Attributes (`service.name`, `deployment.environment.name`):**
   - 메트릭의 `service` 라벨, 로그의 `service_name` 스트림 라벨, 트레이스의 `resource.service.name`이 일치해야 Grafana의 Derived Fields 및 Service Graph 연결이 끊기지 않습니다.

> **시험 함정:** "메트릭만으로는 어떤 사용자가 실패했는지 알 수 없으니 Prometheus Counter에 `user_id`와 `trace_id`를 정식 메트릭 라벨로 추가하자"는 보기는 **치명적 오답**입니다. 고카디널리티 `trace_id`는 메트릭 라벨이 아니라 **Exemplar**로 첨부해야 시계열 폭발 없이 트레이스와 연결할 수 있습니다.

---

## 2. Context Propagation, OTel SDK vs Auto-Instrumentation & SemConv

분산 트레이싱이 작동하려면 프로세스 경계(HTTP, gRPC, Kafka, SQS)를 넘나드는 **컨텍스트 전파(Context Propagation)**가 필수입니다.

### W3C Trace Context (`traceparent` & `tracestate`)

과거에는 Zipkin의 `X-B3-TraceId`나 Jaeger의 `uber-trace-id` 등 벤더별 헤더가 난립해 이종 서비스 간 추적이 끊겼습니다. OpenTelemetry는 **W3C Trace Context**를 기본 표준으로 채택합니다.

- **`traceparent` 헤더 구조:** `{version}-{trace-id}-{parent-id}-{trace-flags}`
  - 예: `00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01`
  - `00` (2 hex): 프로토콜 버전 (`00`)
  - `4bf92f...` (32 hex, 16 bytes): 전역 고유 `Trace ID`
  - `00f067...` (16 hex, 8 bytes): 호출자(직전 부모) `Span ID`
  - `01` (2 hex): `Trace Flags` — 최하위 비트 `01`은 **Sampled(기록 대상)**, `00`은 **Not Sampled**를 의미 (`ParentBased` 샘플러가 이 비트를 존중함).
- **`tracestate` 헤더:** 벤더나 테넌트별 보조 라우팅/상태 정보를 `key=value` 콤마 구분 목록으로 전달하는 확장 헤더 (예: `rojo=00f067aa0ba902b7,congo=t61rcWkgMzE`).

### W3C Baggage: 업무 컨텍스트 전파와 보안 주의점

`traceparent`가 추적 ID와 샘플링 플래그만 전달한다면, **OTel Baggage**는 요청 경로 전체의 모든 하위 서비스로 사용자 정의 키-값 쌍(예: `tenant.tier=enterprise`, `canary=v2`)을 전달하는 메커니즘입니다.

- **핵심 차이 (시험 빈출):**
  1. Baggage에 값을 넣는다고 해서 하위 서비스의 스팬 속성(Span Attribute)이나 메트릭 라벨에 **자동으로 기록되지는 않습니다**. 백엔드에 저장하려면 하위 서비스 또는 Collector의 SpanProcessor에서 Baggage 값을 읽어 명시적으로 Span Attribute로 복사해야 합니다.
  2. Baggage는 모든 HTTP/gRPC 헤더에 실려 외부 서드파티 API까지 전파될 수 있으므로 **절대 PII(주민번호, 이메일, 토큰)를 넣지 않아야 하며**, 헤더 크기 제한(보통 8KB)에 유의해야 합니다.

### Zero-Code Auto-Instrumentation vs Manual OTel SDK 계측

| 구분 | Zero-Code (Auto-Instrumentation) | Manual Instrumentation (OTel API + SDK) |
| :--- | :--- | :--- |
| **구현 방식** | Java `-javaagent`, Python `opentelemetry-instrument`, JS `--require`, K8s OTel Operator Mutating Webhook, eBPF(Beyla) | 소스 코드 내 OTel API(`Tracer`, `Meter`)로 커스텀 Span 생성, 비즈니스 속성/이벤트 추가 |
| **강점** | 소스 코드 수정·재컴파일 없이 HTTP 서버/클라이언트, gRPC, JDBC/SQL, Redis, Kafka 계측 및 W3C 헤더 전파 즉시 확보 | 결제 금액, 장바구니 크기, 내부 캐시 히트/미스, 세밀한 비즈니스 단계별 커스텀 Span 및 정확한 Domain 메트릭 기록 |
| **한계** | 내부 도메인 로직 분기나 비즈니스 의미가 담긴 커스텀 메트릭을 스스로 추론해 만들지 못함 | 언어별 개발자 코드 작성 및 라이브러리 API 버전 유지보수 공수 발생 |
| **권장 아키텍처** | **하이브리드 정석:** 공통 프레임워크·미들웨어는 Zero-Code(또는 Operator)로 일괄 계측하고, 핵심 비즈니스 서비스만 Manual SDK로 커스텀 스팬/메트릭을 보강 |

> **OTel API vs SDK 분리 원칙:** 오픈소스 라이브러리나 사내 공통 SDK를 개발할 때는 구체 구현체인 **OTel SDK**가 아니라 추상 인터페이스인 **OTel API**에만 의존해야 합니다. 실제 Exporter 설정과 SDK 초기화는 최종 애플리케이션의 진입점(`main`)에서 한 번만 수행해야 의존성 충돌을 막을 수 있습니다.

### OpenTelemetry Semantic Conventions (OTel SemConv)

팀마다 서비스 이름을 `svc`, `service`, `app_name`으로 다르게 쓰면 통합 대시보드와 서비스 맵이 작동하지 않습니다. OTel **Semantic Conventions**은 Resource, Span, Metric, Log 속성의 표준 명명 규칙을 정의합니다.

- **Resource Attributes (실행 주체 불변 메타데이터):** `service.name`, `service.version`, `service.namespace`, `deployment.environment.name`, `k8s.pod.name`, `k8s.namespace.name`, `cloud.availability_zone`
- **HTTP Span Attributes (v1.21+ 안정화 표준):** `http.request.method`, `http.response.status_code`, `url.path`, `http.route` (주의: 구버전 `http.method`, `http.status_code`에서 전환됨; `http.route`는 `/users/{id}`처럼 템플릿화된 경로를 담아 고카디널리티를 방지함)
- **Database & Messaging Attributes:** `db.system` (`postgresql`, `mysql`, `redis`), `db.operation.name`, `messaging.system` (`kafka`), `messaging.destination.name`

---

## 3. OpenTelemetry Collector 아키텍처와 2티어 배포 토폴로지

애플리케이션이 Prometheus, Loki, Tempo, Datadog 등 백엔드로 직접 데이터를 보내지 않고 중간에 **OpenTelemetry Collector**를 두는 이유는 **벤더 중립성, 중앙 보안 통제(PII 마스킹), 리소스 절감(압축/배치), 그리고 Tail Sampling 같은 상태 기반 고급 라우팅** 때문입니다.

### OTel Collector 4대 핵심 컴포넌트

```text
[Apps: OTLP gRPC:4317 / HTTP:4318]
        │
        ▼
┌───────────────────────────────────────────────────────────┐
│ OpenTelemetry Collector                                   │
│                                                           │
│  ┌────────────┐   ┌───────────────────┐   ┌────────────┐ │
│  │ Receivers  │──▶│    Processors     │──▶│ Exporters  │ │
│  │ · otlp     │   │ 1. memory_limiter │   │ · otlp     │ │
│  │ · prom     │   │ 2. k8sattributes  │   │ · promrw   │ │
│  │ · filelog  │   │ 3. transform/mask │   │ · loki     │ │
│  │ · hostmetr │   │ 4. tail_sampling  │   │ · debug    │ │
│  └────────────┘   │ 5. batch          │   └────────────┘ │
│        ▲          └───────────────────┘         │         │
│        │          ┌───────────────────┐         │         │
│        └──────────│    Connectors     │◀────────┘         │
│   (Traces → RED)  │ · spanmetrics     │  (Pipeline 연결)   │
│                   │ · servicegraph    │                   │
│                   └───────────────────┘                   │
│  Extensions: health_check · pprof · zpages · file_storage │
└───────────────────────────────────────────────────────────┘
```

1. **Receivers:** 데이터를 받아들이는 입구입니다. Push 방식(`otlp` — gRPC `4317`, HTTP `4318`, `fluentforward`, `jaeger`)과 Pull 방식(`prometheus` 스크랩, `hostmetrics`, `filelog`)을 모두 지원합니다.
2. **Processors:** 수신된 데이터를 순차 가공합니다. **`service.pipelines.<type>.processors` 배열에 적힌 순서대로 실행**된다는 점이 매우 중요합니다.
   - `memory_limiter`: 메모리 임계치 초과 시 데이터를 일시 거부(Refuse)하고 GC를 유도해 Collector OOM Kill 방지 (**항상 맨 앞 배치**).
   - `resourcedetection` & `k8sattributes`: 클라우드 메타데이터와 Kubernetes Pod/Deployment/Namespace 라벨을 자동 주입.
   - `attributes` / `transform` (OTTL - OpenTelemetry Transformation Language): 신용카드 번호/이메일 마스킹, 구버전 속성 정규화, 불필요 속성 삭제.
   - `filter`: 헬스체크(`/healthz`) 트레이스나 DEBUG 로그 드롭.
   - `batch`: 개별 스팬/메트릭을 묶어 압축 전송해 네트워크 I/O와 Exporter 요청 수를 대폭 절감 (**항상 뒷단 배치**).
3. **Exporters:** 가공된 데이터를 백엔드로 내보냅니다(`otlp`, `prometheusremotewrite`, `prometheus` 스크랩 노출 엔드포인트, `otlphttp` for Loki/Tempo).
4. **Connectors:** 앞선 파이프라인의 **Exporter**인 동시에 다음 파이프라인의 **Receiver**로 동작해 신호를 교차 생성합니다. 예: `spanmetrics` 커넥터는 Traces 파이프라인에서 모든 스팬을 받아 RED 메트릭(호출 수, 에러, 히스토그램)을 계산한 뒤 Metrics 파이프라인으로 공급합니다.
5. **Extensions:** 파이프라인 데이터 흐름에는 직접 관여하지 않는 운영 보조 기능(`health_check`, `zpages`, `pprof`, `file_storage` 디스크 큐).

### 실전 OTel Collector YAML 설정 모범 사례

```yaml
extensions:
  health_check:
    endpoint: 0.0.0.0:13133
  file_storage:
    directory: /var/lib/otelcol/queue
    timeout: 10s

receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317
      http:
        endpoint: 0.0.0.0:4318

processors:
  memory_limiter:
    check_interval: 1s
    limit_percentage: 80
    spike_limit_percentage: 25
  k8sattributes:
    auth_type: serviceAccount
    extract:
      metadata: [k8s.pod.name, k8s.namespace.name, k8s.deployment.name, k8s.node.name]
  transform/pii_mask:
    log_statements:
      - context: log
        statements:
          - replace_pattern(body, "\\b\\d{4}-\\d{4}-\\d{4}-\\d{4}\\b", "****-****-****-****")
  batch:
    send_batch_size: 8192
    timeout: 2s

connectors:
  spanmetrics:
    histogram:
      explicit:
        buckets: [5ms, 10ms, 25ms, 50ms, 100ms, 250ms, 500ms, 1s, 2.5s, 5s]
    dimensions:
      - name: http.request.method
      - name: http.response.status_code

exporters:
  otlp/tempo:
    endpoint: tempo-distributor.observability.svc:4317
    tls:
      insecure: false
    retry_on_failure:
      enabled: true
      initial_interval: 5s
      max_interval: 30s
    sending_queue:
      enabled: true
      num_consumers: 10
      queue_size: 5000
      storage: file_storage
  prometheusremotewrite:
    endpoint: http://mimir-nginx.observability.svc/api/v1/push

service:
  extensions: [health_check, file_storage]
  pipelines:
    traces:
      receivers: [otlp]
      processors: [memory_limiter, k8sattributes, batch]
      exporters: [otlp/tempo, spanmetrics]
    metrics:
      receivers: [otlp, spanmetrics]
      processors: [memory_limiter, k8sattributes, batch]
      exporters: [prometheusremotewrite]
    logs:
      receivers: [otlp]
      processors: [memory_limiter, k8sattributes, transform/pii_mask, batch]
      exporters: [otlp/tempo]
```

> **아키텍처 주의점 (`spanmetrics` 위치):** 만약 Gateway Collector에서 `tail_sampling`을 적용한다면, `spanmetrics` 커넥터는 **반드시 Tail Sampling을 통과하기 전 단계(또는 별도 전수 수신 파이프라인)**에 연결해야 합니다. Tail Sampling으로 정상 요청 99%를 버린 뒤 남은 1% 스팬만으로 `spanmetrics`를 계산하면 에러율이 실제 1%에서 50% 이상으로 왜곡되고 RPS가 1/100로 축소됩니다!

### Agent + Gateway 2티어 배포 토폴로지

| 배포 모델 | 동작 방식 | 장점 | 적합한 상황 |
| :--- | :--- | :--- | :--- |
| **No Collector (직접 전송)** | 앱 SDK가 외부 SaaS/백엔드로 직접 푸시 | 구성 요소가 적어 PoC에 단순 | 프로덕션 비권장 (API 키 분산, 재배포 없이 라우팅 변경 불가) |
| **Agent Only (DaemonSet/Sidecar)** | 각 노드(DaemonSet) 또는 파드(Sidecar)에 Collector 배치 후 백엔드로 직접 전송 | 로컬 저지연, 노드 로컬 로그 파일(`filelog`)/호스트 메트릭 수집 용이 | Head Sampling만 쓰고 중앙 Tail Sampling이 불필요한 중소 규모 클러스터 |
| **Agent + Gateway (2-Tier 정석)** | 1티어 Agent가 로컬 수집·K8s 태깅 후 `loadbalancing` Exporter로 2티어 Gateway 풀에 전송 | **중앙 PII 마스킹, 백엔드 자격증명 중앙 격리, TraceID 일관 해싱 기반 Tail Sampling 가능** | **엔터프라이즈 프로덕션 표준 아키텍처** |

---

## 4. 샘플링 전략(Head vs Tail) & 파이프라인 회복탄력성

### Head-Based Sampling vs Tail-Based Sampling 심층 비교

초당 수십만 스팬이 쏟아지는 환경에서 모든 트레이스를 100% 저장하면 관측성 비용이 프로덕션 컴퓨팅 비용을 역전할 수 있습니다.

| 비교 항목 | Head-Based Sampling | Tail-Based Sampling |
| :--- | :--- | :--- |
| **결정 시점** | 요청이 시작되는 **진입점(Root Span)**에서 즉시 결정 | 요청의 모든 스팬이 종료되어 수집된 뒤 **사후(Gateway 버퍼)**에서 결정 |
| **결정 근거** | TraceID 해시 비율(`TraceIdRatioBased`) 등 사전 정보만 사용 가능 | **최종 HTTP 500 에러, `status_code=ERROR`, `latency > 2s`, 특정 VIP 고객 ID** 등 결과 기반 선별 가능 |
| **네트워크/CPU 비용** | 미샘플링 스팬은 하위 서비스에서 아예 생성·전송하지 않아 **가장 저렴** | 모든 스팬이 일단 Gateway까지 수집되어야 하므로 **수집 대역폭 및 Gateway 메모리 비용 발생** |
| **아키텍처 요건** | Stateless (모든 SDK가 `ParentBased` 샘플러 사용 시 일관성 유지) | **Stateful:** 동일 `TraceID`의 모든 스팬이 반드시 **동일 Gateway 인스턴스**에 도달해야 함 |
| **치명적 함정** | 1% 비율 샘플링 시, 하루에 몇 건 안 되는 치명적 결제 장애 트레이스의 **99%를 놓칠 수 있음** | Gateway 앞에 단순 Round-Robin LB를 두면 스팬이 찢어져 불완전한 고아 스팬(Broken Trace) 양산 |

#### Tail Sampling을 위한 TraceID 일관 해싱 토폴로지

Tail Sampling을 Kubernetes에서 수평 확장(StatefulSet 또는 다중 Replica Deployment)하려면 2계층 Collector 구성이 필수입니다.
1. **Tier 1 (Agent 또는 Stateless Routing Collector):** `loadbalancing` Exporter에 `routing_key: traceID`를 설정해 동일 `TraceID` 해시를 가진 스팬들을 항상 같은 Tier 2 Gateway 파드(Headless Service DNS 기반)로 라우팅합니다.
2. **Tier 2 (Tail Sampling Gateway):** `tail_sampling` 프로세서가 `decision_wait: 10s` 동안 해당 TraceID의 스팬들을 메모리에 모은 뒤, 정책(`status_code=ERROR` 100%, `latency > 1000ms` 100%, 그 외 정상 요청 `probabilistic: 2%`)을 평가하여 Tempo로 내보냅니다.

### 파이프라인 백프레셔 및 데이터 유실 방지 체크리스트

- **순서 규칙:** `memory_limiter`는 항상 파이프라인 첫 번째에 두어 `limit_mib`(예: 컨테이너 메모리 Limit의 80%) 도달 시 데이터를 드롭하거나 업스트림에 429/ResourceExhausted 백프레셔를 전파해 OOM Kill을 방지합니다.
- **영구 큐 (`sending_queue` + `file_storage`):** Tempo/Mimir/Loki 업그레이드나 일시적 네트워크 단절 시 인메모리 큐만 있으면 Collector 파드 재시작 때 대기 중인 모든 텔레메트리가 증발합니다. `file_storage` 확장을 연결하면 디스크 WAL에 버퍼링 후 `retry_on_failure` 지수 백오프로 재전송합니다.
- **신뢰할 수 있는 종료 (`num_consumers` & `timeout`):** Kubernetes Pod 종료 시 `terminationGracePeriodSeconds`를 충분히(예: 60s) 주어 `batch` 프로세서와 `sending_queue`가 남은 버퍼를 플러시할 시간을 확보해야 합니다.

---

## 5. OpenTelemetry Metrics Data Model & Temporality (Cumulative vs Delta)

CNCF PCA 및 엔터프라이즈 OTel 설계에서 가장 미묘하고 자주 문제를 일으키는 영역이 **OTel Metrics Temporality(집계 시간성)**입니다. Prometheus 생태계와 상용 APM(Datadog, Dynatrace) 간의 충돌이 바로 여기서 발생합니다.

### Cumulative Temporality vs Delta Temporality

| 비교 차원 | Cumulative Temporality (누적 시간성) | Delta Temporality (차분 시간성) |
| :--- | :--- | :--- |
| **측정 방식** | 프로세스 시작 시점(`start_time_unix_nano`)부터 현재까지의 **누적 총합**을 매 주기 전송 | 직전 보고 시점부터 현재까지 발생한 **증분(Delta)**만 전송 후 내부 값 초기화 |
| **패킷 유실 내성** | **매우 높음:** 1~2회 전송이 누락되어도 다음 스크랩/푸시에 누적 총합이 오므로 전체 합산과 `rate()`가 정확히 복구됨 | **취약:** UDP/일시적 네트워크 드롭으로 패킷 1개가 유실되면 해당 시간 구간의 트래픽/에러 카운트가 영구 손실됨 |
| **메모리 사용량 (SDK)** | 모든 라벨 조합 상태를 프로세스 종료까지 메모리에 유지해야 하므로 고카디널리티 시 메모리 누적 주의 | 매 주기 플러시 후 SDK 내부 카운터 상태를 비울 수 있어 클라이언트 메모리 압박 감소 |
| **대표 호환 백엔드** | **Prometheus, Grafana Mimir, Thanos, Cortex** (Prometheus 표준) | Datadog, New Relic, Dynatrace 등 일부 상용 SaaS APM |

- **OTel Collector `cumulativetodelta` & `deltatocumulative` 프로세서:**
  - 만약 앱 SDK가 Delta로 내보내는데 백엔드가 Prometheus/Mimir라면 Collector 파이프라인에 `deltatocumulative` 프로세서를 두어 누적 시계열로 변환할 수 있습니다.
  - 반대로 Prometheus 스크랩 데이터를 Delta 기반 SaaS로 내보낼 때는 `cumulativetodelta` 프로세서를 사용합니다.

### OTel Instruments (계측기) → Prometheus Metric Type 매핑표

OpenTelemetry Meter API는 6가지 Instrument를 제공하며, Prometheus Exporter나 `prometheusremotewrite`를 거칠 때 아래와 같이 변환됩니다.

| OTel Instrument | 동기/비동기 | OTel 의미 | Prometheus 매핑 결과 |
| :--- | :--- | :--- | :--- |
| `Counter` | Synchronous | 단조 증가 값 (`Add(x >= 0)`) | **Counter** (`_total` 접미사) |
| `UpDownCounter` | Synchronous | 증감 모두 가능한 가감 카운터 (`Add(+1/-1)`) | **Gauge** (활성 요청 수, 큐 길이 등) |
| `Histogram` | Synchronous | 값 분포 기록 (`Record(latency)`) | **Histogram** (`_bucket`, `_sum`, `_count` 또는 Native Histogram) |
| `Gauge` | Synchronous | 현재 순간 값 직접 기록 (`Record(val)`) | **Gauge** |
| `ObservableCounter` | Asynchronous | 콜백 함수가 주기적으로 누적값 읽기 (예: OS 네트워크 바이트) | **Counter** |
| `ObservableGauge` | Asynchronous | 콜백 함수가 주기적으로 상태 읽기 (예: 현재 힙 메모리) | **Gauge** |

> **시험 함정:** OpenTelemetry에서 "현재 대기 중인 작업 큐 길이(증가와 감소가 모두 발생)"를 계측할 때 `Counter`를 쓰면 음수 전달이 금지되어 실패합니다. 반드시 **`UpDownCounter`**(또는 `ObservableGauge`)를 사용해야 하며, 이는 Prometheus로 넘어갈 때 `Gauge`로 매핑됩니다.

---

## 6. OTel Logs Bridge, eBPF Zero-Code & Kubernetes Operator 심화

### OTel Logs Data Model & 기존 로거 브리지(Log Appender)

OpenTelemetry Logs는 처음부터 새로운 로거 라이브러리(`console.log` 대체제)를 만드는 것을 목표로 하지 않습니다. 대신 기존의 성숙한 로깅 프레임워크(**Java Logback/Log4j2, Go Zap/Slog, Python logging/structlog**)를 그대로 유지하면서 **OTel Log Appender(Bridge)**를 연결하는 방식을 권장합니다.

- **Log Appender 동작 방식:**
  1. 앱 코드가 `logger.error("Payment failed")`를 호출할 때 활성화된 `Span`이 있으면 OTel Log Bridge가 현재 `TraceContext`에서 `TraceId`, `SpanId`, `TraceFlags`를 자동으로 읽어 LogRecord에 주입합니다.
  2. 애플리케이션이 로컬 `stdout`으로 JSON 로그를 출력하면 노드 `DaemonSet` OTel Collector의 **`filelog` Receiver**(`/var/log/pods/*/*/*.log`)가 CRI(containerd) 포맷을 파싱해 수집하거나, 또는 앱 내 OTLP Log Exporter가 직접 Collector `4317`로 푸시합니다.
- **실무 선택 기준:**
  - **`filelog` Receiver (DaemonSet):** 앱이 표준 출력(`stdout`)에만 쓰고 디스크/CRI 버퍼링을 활용하므로 앱 프로세스 블로킹 위험이 낮고 Kubernetes 파드 로그 표준(12-Factor App)에 부합.
  - **OTLP Direct Push:** 컨테이너 파일시스템 접근이 제한된 서버리스(Lambda)나 고빈도 구조화 이벤트에 유리.

### Kubernetes OpenTelemetry Operator & Target Allocator

수백 개의 마이크로서비스를 Kubernetes에 배포할 때 각 팀이 매번 Collector 사이드카와 `-javaagent`를 수동 YAML로 짜는 것은 운영 부담이 큽니다. CNCF **OpenTelemetry Operator**는 두 가지 강력한 CRD를 제공합니다:

1. **`Instrumentation` CR + 파드 어노테이션 자동 주입:**
   - Deployment 파드 템플릿에 `instrumentation.opentelemetry.io/inject-java: "true"` 어노테이션 한 줄만 추가하면 Mutating Admission Webhook이 초기화 컨테이너(InitContainer)와 `JAVA_TOOL_OPTIONS` 환경변수를 자동 주입해 코드 수정 없는 Zero-Code 계측을 실현합니다.
2. **`OpenTelemetryCollector` CR + Prometheus Target Allocator:**
   - 기존 Prometheus Operator의 `ServiceMonitor` / `PodMonitor` CRD를 재사용하면서도 수집은 OTel Collector StatefulSet이 분산 수행하고 싶을 때 **Target Allocator**를 활성화합니다.
   - Target Allocator는 `ServiceMonitor`/`PodMonitor` 타깃 목록을 해싱해 여러 OTel Collector 파드에 균등 분배(**Sharding**)함으로써 단일 Collector 병목을 해소합니다.

### eBPF 기반 무침습 관측성 (eBPF Auto-Instrumentation / Beyla)

레거시 C++/Rust 바이너리나 소스 코드 수정 권한이 없는 서드파티 컨테이너에 언어별 OTel 에이전트를 붙이기 어려울 때 **Linux 커널 eBPF(Extended Berkeley Packet Filter)** 기반 관측(예: Grafana Beyla / OTel eBPF Instrumentation)을 활용합니다.
- 커널 소켓(`uprobe`/`kprobe`/`tracepoint`) 수준에서 HTTP/gRPC/TLS/SQL 트래픽을 가로채 **프로세스 재시작이나 코드 수정 없이** RED 메트릭과 기본 분산 트레이스 스팬을 생성합니다.
- 단, eBPF는 커널 레벨에서 작동하므로 애플리케이션 내부의 비즈니스 변수(결제 ID, 내부 함수 분기)나 명시적 `traceparent` 전파 제어는 언어별 OTel SDK보다 제한적이며 Linux 커널 버전(5.8+ 권장)과 `CAP_BPF`/`CAP_SYS_ADMIN` 권한 제약을 확인해야 합니다.

---

## 7. Domain 1 실전 아키텍처 함정 및 시나리오 점검표

| 시험/실무 시나리오 | 흔한 오답 선택 | 정답 아키텍처 및 근거 |
| :--- | :--- | :--- |
| **"API Gateway→주문→결제→Kafka→정산 서비스 간 트레이스가 Kafka 구간에서 끊어진다."** | Kafka 파티션 수를 늘리거나 Collector 배치 크기를 키운다. | Kafka 프로듀서/컨슈머가 메시지 헤더(`Headers`)에 W3C `traceparent`를 **Inject / Extract**하도록 Propagator를 구성해야 비동기 경계에서도 단일 `TraceID`가 이어진다. |
| **"OTel Collector가 트래픽 급증 시 계속 OOMKilled 되며 재시작한다."** | `batch` 프로세서의 타임아웃을 늘리거나 Exporter 스레드를 100개로 올린다. | 파이프라인 `processors` 배열 **맨 앞**에 `memory_limiter`를 배치하고 `limit_percentage`와 `spike_limit_percentage`를 설정해 OOM 직전 백프레셔를 건다. |
| **"Tail Sampling을 쓰는데 Gateway 파드를 3대로 늘리자 트레이스가 절반씩 잘린다."** | Gateway 메모리 Limit을 2배로 증설한다. | 1티어 Agent/LB가 Round-Robin으로 분산해 동일 `TraceID` 스팬이 다른 파드로 갔다. **`loadbalancing` Exporter(`routing_key: traceID`)**로 일관 해싱 라우팅을 구성해야 한다. |
| **"트레이스 저장 비용 때문에 99% 버리고 1%만 남겼더니 Service Map RPS가 1/100로 줄었다."** | Tempo Metrics-Generator 샘플링 보정 계수를 수동 곱셈한다. | **`spanmetrics` 커넥터**를 Tail Sampling 통과 전(또는 샘플링 전 Gateway 파이프라인)에 배치해 100% 전체 스팬에서 정확한 RED 메트릭을 먼저 산출해야 한다. |

---

## 8. OTel Collector 검증·디버깅 & 실전 YAML 체크리스트

프로덕션에 OpenTelemetry Collector 설정을 배포하기 전에는 반드시 정적 검증과 로컬 디버그 파이프라인으로 데이터 손실·속성 누락 여부를 점검해야 합니다.

- **`otelcol-contrib validate --config=config.yaml`:** YAML 문법뿐 아니라 파이프라인에 정의된 모든 Receiver/Processor/Exporter/Connector가 실제로 사용 중인지, `service.extensions` 등록 누락이 없는지 사전 검증합니다.
- **`zpages` (`55679`) & `pprof` (`1777`) Extensions:** 운영 중 Collector의 수신/드롭 카운터, 내부 파이프라인 지연, 고루틴·메모리 프로파일을 실시간 점검할 때 활성화합니다(단, 보안상 클러스터 내부 `127.0.0.1` 바인딩 권장).
- **OTel Self-Observability (`otelcol_processor_dropped_spans`, `otelcol_exporter_queue_size`):** Collector 자체가 포트 `8888`로 노출하는 내부 Prometheus 메트릭을 스크래핑해 백프레셔로 인한 `memory_limiter` 드롭이나 Exporter 전송 큐 적체를 즉시 경보화해야 관측 파이프라인의 침묵 장애를 막을 수 있습니다.
