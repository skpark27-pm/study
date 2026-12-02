# 📊 Domain 4. 클라우드 네이티브 관측 가능성(Observability) · FinOps & SRE 심층 교재

> **공식 출제 비중**: **8% (실무 장애 대응과 클라우드 비용 통제에서 결정적 비중!)**  
> **교재 목표**: 단순 모니터링과 **관측 가능성(Observability)** 의 철학적 차이를 이해하고, **Prometheus(Pull · TSDB · PromQL)**, **Fluentd/Fluent Bit · Grafana Loki**, **OpenTelemetry (2026년 5월 CNCF Graduated!) · Jaeger**, **OpenCost 기반 FinOps**, 그리고 **SRE Golden Signals · SLI/SLO/Error Budget** 까지 실전 쿼리와 아키텍처로 마스터합니다.  
> **공식 1차 참조**: [Prometheus Docs ↗](https://prometheus.io/docs/) | [OpenTelemetry Docs (CNCF Graduated 2026) ↗](https://opentelemetry.io/docs/) | [OpenCost FinOps ↗](https://www.opencost.io/) | [Google SRE Book ↗](https://sre.google/sre-book/table-of-contents/)

---

<figure class="textbook-figure">
  <img src="./assets/images/09-observability-pillars.svg" alt="관측 가능성 3대 기둥 파이프라인: Metrics(Prometheus/PromQL/Grafana), Logs(Fluentd/Bit/Loki), Traces(OpenTelemetry/Jaeger) 및 SRE 지표" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 4-1] 관측 가능성(Observability) 3대 기둥과 SRE 신뢰성 지표 체계</strong> — 메트릭으로 이상을 감지하고(When), 트레이스로 병목 서비스를 좁히며(Where), 로그로 정확한 에러 스택을 규명(Why)하는 3단계 연계 흐름입니다.</figcaption>
</figure>

## 4.1 Monitoring vs Observability — '알려진 장애'에서 '미지의 장애'로

* **모니터링 (Monitoring — Known Unknowns)**: "CPU가 85%를 넘거나 디스크가 90% 차면 알람을 울려라"처럼 **사전에 예상 가능한 실패 조건**을 대시보드와 임계치로 감시하는 행위입니다.
* **관측 가능성 (Observability — Unknown Unknowns)**: 제어 이론에서 유래한 개념으로, 분산 시스템의 **외부 출력(Telemetry: Metrics, Logs, Traces, Profiling)만 보고도 내부에서 한 번도 겪어보지 못한 기이한 장애의 근본 원인을 임의의 차원으로 질의·추론할 수 있는 시스템의 속성**입니다.
* **4번째 기둥의 부상 — Continuous Profiling (지속적 프로파일링)**: 2025~2026년 OpenTelemetry가 Profiling 신호를 통합하면서, 프로덕션 환경에서 CPU/메모리 할당을 함수·코드 라인 단위로 초저오버헤드(eBPF) 추적하는 연속 프로파일링(Pyroscope, Parca)이 표준화되고 있습니다.

---

## 4.2 제1기둥: Metrics & Prometheus 심층 해부

### 4.2.1 Prometheus Pull (스크래핑) 아키텍처와 Service Discovery
기존 모니터링(Graphite 등)은 모든 서버에 에이전트를 깔아 중앙으로 Push했지만, 파드가 분당 수백 개씩 생겼다 사라지는 쿠버네티스에서는 Push 설정 관리가 불가능합니다.
* **Pull 모델**: Prometheus 서버가 Kubernetes API와 **Service Discovery**로 연동해 `prometheus.io/scrape: "true"` 어노테이션이나 `ServiceMonitor` CRD를 가진 파드의 `/metrics` HTTP 엔드포인트를 주기적(`scrape_interval: 15s`)으로 직접 호출해 당겨옵니다.
* **장점**: 대상 파드가 죽었는지(`up == 0`) 즉시 알 수 있고, 중앙 서버가 스크래핑 주기를 통제해 트래픽 폭주를 막습니다.
* **예외 — `Pushgateway`**: 10초 만에 실행되고 사라지는 단기 **Batch `Job` / `CronJob`** 은 스크래핑 주기를 놓칠 수 있으므로, Job 종료 직전 `Pushgateway`에 메트릭을 밀어 넣고 Prometheus가 Pushgateway를 Pull해 갑니다.
* **장기 보관 및 멀티 클러스터 확장**: Prometheus 로컬 TSDB는 보통 15~30일만 보관하므로, 수년간의 장기 데이터 보관과 글로벌 쿼리를 위해 **Thanos** (CNCF Incubating), **Cortex**, **Grafana Mimir** 와 오브젝트 스토리지(S3/GCS)를 결합합니다.

### 4.2.2 Prometheus 4대 메트릭 타입 (시험 & 실무 필수 구분!)

| 메트릭 타입 | 수학적 특성 | 대표 예시 및 필수 PromQL 함수 |
| :--- | :--- | :--- |
| **Counter (카운터)** | **오직 증가만 하는 누적 수치** (재시작 시 0으로 초기화) | `http_requests_total`, `errors_total` ➔ 반드시 **`rate()`** 또는 **`increase()`** 와 함께 사용! |
| **Gauge (게이지)** | 올라갔다 내려갔다 하는 **현재 시점의 스냅샷 값** | `node_memory_available_bytes`, `active_connections`, `queue_depth` |
| **Histogram (히스토그램)** | 관측값(응답 지연 등)을 사전 정의된 버킷(`le="0.1"`, `le="0.5"`)에 누적 | `http_request_duration_seconds_bucket` ➔ 여러 파드에 걸쳐 **`histogram_quantile(0.99, ...)`** 합산 가능! |
| **Summary (서머리)** | 클라이언트(앱) 측에서 직접 p50/p95/p99 백분위수 계산 | 클라이언트 단에서는 정확하지만 **여러 파드의 Summary를 수평 합산(Aggregate) 불가!** |

### 4.2.3 실전 PromQL 핵심 쿼리 레시피

```promql
# 1. 최근 5분간 서비스별 초당 HTTP 요청 수 (QPS)
sum by (service) (rate(http_requests_total[5m]))

# 2. 최근 5분간 HTTP 5xx 에러율 (%) 계산
100 * (
  sum(rate(http_requests_total{status=~"5.."}[5m]))
  /
  sum(rate(http_requests_total[5m]))
)

# 3. 전체 파드 합산 p99 응답 지연시간 (Histogram 필수 활용!)
histogram_quantile(0.99, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))

# 4. 최근 15분간 재시작이 발생한 비정상 파드 탐지
increase(kube_pod_container_status_restarts_total[15m]) > 0
```

* **Alertmanager**: Prometheus에서 경보 규칙(Alert Rule)이 발동하면 **Grouping**(수십 개 동일 장애 알람 1건으로 묶기), **Inhibition**(노드 다운 시 해당 노드 파드 알람 억제), **Silencing**(정기 점검 중 무음), Slack/PagerDuty 라우팅을 담당합니다.

---

## 4.3 제2기둥: Logs — Node-Level 수집, Fluentd vs Fluent Bit & Grafana Loki

* **12-Factor XI 연계**: 앱 컨테이너는 디스크 파일 대신 `stdout`/`stderr`로 JSON 로그를 출력 ➔ `containerd`가 이를 노드 로컬 `/var/log/containers/*.log`에 기록 ➔ 각 노드에 1개씩 뜬 **`DaemonSet` 로그 수집기**가 중앙으로 전송합니다.
* **Fluentd vs Fluent Bit 비교**:
  * **Fluentd** (CNCF Graduated, Ruby+C): 500개 이상의 방대한 플러그인과 복잡한 로그 변환/집계에 강점 (주로 중앙 Aggregator 역할, 메모리 ~40MB+).
  * **Fluent Bit** (CNCF Graduated 하위 프로젝트, 순수 C): 초경량·초고속(메모리 ~1~5MB). 워커 노드 `DaemonSet` 엣지 수집기 표준!
* **Grafana Loki vs Elasticsearch/OpenSearch**:
  * Elasticsearch는 로그 본문 모든 단어를 풀텍스트 역색인(Inverted Index)해 검색이 빠르지만 스토리지·RAM 비용이 막대합니다.
  * **Grafana Loki**는 쿠버네티스 라벨(`namespace="prod", app="checkout"`)만 인덱싱하고 로그 원문은 압축 청크로 S3에 저장해 비용을 1/5 이하로 절감합니다 (**LogQL**: `{namespace="prod", app="checkout"} |= "ERROR" | json | latency > 500ms`).

---

## 4.4 제3기둥: Distributed Tracing — OpenTelemetry (**2026년 5월 CNCF Graduated!**) & Jaeger

마이크로서비스 환경에서 사용자 결제 요청 1건이 `API Gateway → Order → Inventory → Payment → PG사 → DB` 6개 서비스를 거칠 때, 총 3.2초가 걸렸다면 **어느 서비스의 어느 쿼리에서 2.8초를 잡아먹었는지** 로그만으로는 절대 찾기 어렵습니다.

* **Trace & Span & Context Propagation**:
  * **Trace**: 단일 트랜잭션의 시작부터 끝까지의 전체 여정 (고유 128-bit `Trace ID`).
  * **Span**: 그 여정 내부의 개별 작업 단위 (예: `HTTP POST /pay`, `SELECT * FROM orders`, 부모 `Parent Span ID`로 트리 구조 형성).
  * **W3C TraceContext (`traceparent` HTTP 헤더)**: 서비스 A가 서비스 B를 호출할 때 HTTP 헤더에 `Trace ID`와 `Span ID`를 자동 전파합니다.
* **OpenTelemetry (OTel — 2026년 5월 11일 CNCF 공식 Graduated!)**:
  * 과거 벤더마다 제각각이던 계측 SDK(Datadog, New Relic, Jaeger, Zipkin)를 **단일 오픈 표준 API · SDK · OTLP 프로토콜 · OTel Collector** 로 통합했습니다.
  * **OTel Collector** 3단계 파이프라인: `Receivers` (수신) → `Processors` (PII 마스킹, 배치, **Tail Sampling**으로 에러/느린 트레이스만 100% 보존하고 정상 트래픽은 5% 샘플링) → `Exporters` (Jaeger, Prometheus, Loki, Datadog 등 다중 백엔드로 동시 전송).
* **Jaeger** (CNCF Graduated): 분산 추적 데이터를 저장하고 워터폴(Waterfall) 타임라인 UI로 병목 구간을 직관적으로 시각화합니다.

---

## 4.5 클라우드 네이티브 FinOps & 비용 관리 (**OpenCost** — KCNA 공식 세부 영역!)

클라우드 네이티브에서 오토스케일링이 잘못 설정되거나 `requests`가 과도하게 부풀려지면 클라우드 비용이 하룻밤에 3배로 폭주할 수 있습니다. **FinOps**는 엔지니어링·재무·제품(AI PM) 팀이 클라우드 지출에 대한 실시간 가시성과 단위 경제성(Unit Economics)을 공동 책임지는 운영 문화입니다.

* **OpenCost (CNCF Incubating)**: 클러스터 내부의 **네임스페이스 · 디플로이먼트 · 서비스 · 라벨(`team=ai-search`)별 실시간 CPU/메모리/GPU/스토리지 비용**을 AWS/GCP/Azure 실제 단가 API와 결합해 산출하는 벤더 중립 표준 도구입니다.
* **FinOps 3단계 성숙도**:
  1. **Inform (가시화 / Showback)**: OpenCost + 라벨 태깅으로 팀/제품별 비용과 유휴 자원(Idle Cost)을 투명하게 공개.
  2. **Optimize (최적화)**: Right-sizing(과도한 `requests` 축소), Spot 인스턴스 활용, Scale-to-Zero(Knative/KEDA), 개발 클러스터 야간 자동 정지.
  3. **Operate (운영 / Chargeback)**: 각 현업 부서 P&L에 실제 사용 비용을 배부하고, **"활성 사용자 1명당 인프라 비용"** 같은 단위 경제성 KPI를 지속 추적.

---

## 4.6 SRE 핵심 방법론: Golden Signals · RED / USE · SLI / SLO / Error Budget

* **4 Golden Signals (Google SRE)**: ① **Latency** (지연시간 — 성공 vs 실패 분리 측정!), ② **Traffic** (트래픽/QPS), ③ **Errors** (에러율), ④ **Saturation** (포화도 — CPU/메모리/큐 대기율).
* **RED (마이크로서비스용)** = **R**ate, **E**rrors, **D**uration / **USE (인프라 노드용)** = **U**tilization, **S**aturation, **E**rrors.
* **SLI → SLO → SLA & Error Budget**:
  * `SLI`: 실제 측정 지표 (예: 99.94% 성공)
  * `SLO`: 내부 목표치 (예: 월간 99.9% = 월 **43.2분** 오류 예산)
  * `SLA`: 고객 법적 계약 + 위약금 (보통 SLO보다 느슨한 99.5%)
  * **Error Budget 정책**: 오류 예산이 남아 있으면 빠른 신기능 출시를 우선하고, 예산이 소진되면 신기능 배포를 동결하고 오직 안정화·신뢰성 개선에만 집중합니다.
---

## 4.7 심층 실전 랩: ServiceMonitor · OpenTelemetry Collector · OpenCost FinOps 구성

### Lab 4-A. Prometheus `ServiceMonitor` & Alerting Rule (Error Budget Burn Rate 경보)
```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: checkout-api-monitor
  namespace: monitoring
spec:
  selector:
    matchLabels: { app: checkout-api }
  namespaceSelector:
    matchNames: ["commerce"]
  endpoints:
  - port: http-metrics
    path: /metrics
    interval: 15s
```

### Lab 4-B. OpenTelemetry Collector 파이프라인 (수신 → PII 마스킹/Tail Sampling → 다중 내보내기)
```yaml
receivers:
  otlp:
    protocols:
      grpc: { endpoint: 0.0.0.0:4317 }
      http: { endpoint: 0.0.0.0:4318 }
processors:
  batch:
    timeout: 5s
  tail_sampling:
    decision_wait: 10s
    policies:
    - name: keep-all-errors
      type: status_code
      status_code: { status_codes: [ERROR] }        # 에러 트레이스는 100% 보존!
    - name: keep-slow-requests
      type: latency
      latency: { threshold_ms: 1000 }               # 1초 이상 느린 요청 100% 보존!
    - name: sample-normal-traffic
      type: probabilistic
      probabilistic: { sampling_percentage: 5 }     # 정상 요청은 5%만 샘플링해 비용 절감!
exporters:
  otlp/jaeger:
    endpoint: jaeger-collector.observability:4317
  prometheusremotewrite:
    endpoint: http://mimir.observability:9009/api/v1/push
service:
  pipelines:
    traces:
      receivers: [otlp]
      processors: [tail_sampling, batch]
      exporters: [otlp/jaeger]
```

### Lab 4-C. 장애 조사 3단계 상관관계(Correlation) 실전 워크플로우
1. **Step 1 (Metrics / Alertmanager)**: `p99 latency`가 180ms에서 2.4초로 급등하고 `5xx error rate`가 4%를 넘어 경보 발생.
2. **Step 2 (Distributed Traces / Jaeger)**: 해당 시점의 느린 `Trace ID`를 클릭해 워터폴을 보니 `payment-svc`의 `POST /pg/authorize` Span에서 2.1초가 소요됨을 3초 만에 특정.
3. **Step 3 (Logs / Grafana Loki)**: 해당 `Trace ID`로 Loki 로그를 필터링(`{app="payment-svc"} |= "trace_id=9f8a..."`)해 `"connection pool exhausted: max_conns=20"` 근본 원인을 100% 규명!

## 4.5 🎯 실전 CBT 문제 은행 핵심 출제 포인트 & 해설 매핑 (Questions & Key Concepts)

이 섹션은 CBT 문제 은행(**questions_kcna_domain4.json 30문항**)의 모든 핵심 개념(`key_concept`), 정답 해설 및 빈출 함정 키워드와 1:1로 일치하도록 정리된 요약본입니다.

| 출제 핵심 개념 (Key Concept) | 공식 출제 의도 및 모니터링 표준 | CBT 대표 오답 함정 & 판별 포인트 |
| :--- | :--- | :--- |
| **관측 가능성 3대 기둥** | • **Metrics**: 시계열 수치 데이터 (CPU, Memory, 요청 수)<br>• **Logs**: 타임스탬프가 찍힌 이벤트 텍스트 기록<br>• **Traces**: 분산 서비스 간 요청의 엔드투엔드 여정 추적 | • 메트릭만으로는 특정 에러의 근본 원인을 파악하기 어려우며, 3대 요소를 상호 연계해야 완전한 관측 가능성 달성. |
| **Prometheus 풀 모델** | 대상 엔드포인트(`/metrics`)를 일정한 주기(scrape_interval)로 직접 HTTP GET 요청하여 메트릭을 당겨오는(Pull) 아키텍처 | • 에이전트가 중앙 서버로 능동 전송하는 Push 방식이 아니라 서버가 대상을 Pull하는 방식임 (Pushgateway는 배치 작업 예외용). |
| **OpenTelemetry (OTel)** | 분산 시스템에서 메트릭, 로그, 트레이스를 생성, 수집, 내보내기 위한 벤더 중립적 오픈소스 표준 프레임워크 | • 특정 시각화 백엔드(Datadog, Jaeger 등)에 종속되지 않고 OTel Collector를 통해 다중 백엔드로 전송 가능. |
| **Jaeger 분산 추적** | 마이크로서비스 간의 트랜잭션 호출 흐름, 병목 지점 및 지연 시간(Latency)을 Span과 Trace 단위로 시각화 | • 단일 서버 로그만으로는 마이크로서비스 간 호출 지연 원인을 찾을 수 없으므로 Jaeger 분산 추적이 필수적임. |
