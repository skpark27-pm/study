# 📖 Prometheus · Grafana · OpenTelemetry 대백과 용어사전

> **💡 검색 팁:** 상단 검색창에 영문 약어(`OTLP`, `W3C`, `PromQL`, `LogQL`, `TraceQL`, `SLI`, `MWMBR`)나 한글 키워드(`카디널리티`, `테일 샘플링`, `히스토그램`, `소진율`, `억제`)를 입력하면 핵심 관측성 용어 92개를 즉시 필터링할 수 있습니다.

---

## 1. OpenTelemetry · 3대 신호 & 수집 파이프라인

### Three Pillars of Observability (관측성 3대 신호)
- **정의:** 분산 시스템의 내부 상태를 외부에서 추론하기 위한 핵심 텔레메트리 신호인 **Metrics(메트릭), Logs(로그), Traces(분산 트레이스)**를 일컫습니다(최근 Continuous Profiling이 제4의 신호로 추가).
- **아키텍처 맥락:** 세 신호는 비용과 정보 밀도가 상호 보완적이므로 `trace_id`, `service.name`, `Exemplar`로 상호 연결되어야 장애 시 단일 사일로 도구 전환 없이 통합 드릴다운이 가능합니다.
- **시험 포인트:** 메트릭(집계 추세·경보) + 트레이스(단일 요청 인과관계) + 로그(상세 이산 이벤트) 중 어느 하나로만 모든 문제를 풀려 하면 안 됩니다.

### OTLP (OpenTelemetry Protocol)
- **정의:** OpenTelemetry에서 Metrics, Traces, Logs 텔레메트리를 직렬화하여 전송하는 벤더 중립적 공식 네트워크 프로토콜(Protobuf 기반 gRPC 포트 `4317`, HTTP/Protobuf·JSON 포트 `4318`)입니다.
- **아키텍처 맥락:** 애플리케이션 SDK와 Collector 간, 그리고 Collector와 Tempo/Mimir/Loki 등 백엔드 간 표준 전송 규격으로 사용됩니다.
- **시험 포인트:** 기본 포트로 gRPC `4317`과 HTTP `4318`이 사용되며, TLS 인증 및 배치 압축 전송을 기본 지원합니다.

### OpenTelemetry API vs SDK
- **정의:** OTel **API**는 코드 내에서 Span·Metric을 생성하는 추상 인터페이스(의존성 최소)이고, OTel **SDK**는 샘플링·배치·Exporter 등 실제 처리 로직을 구현한 런타임 구현체입니다.
- **아키텍처 맥락:** 라이브러리 제작자는 OTel API만 참조해야 애플리케이션의 구체 SDK 버전이나 Exporter 설정과 충돌하지 않습니다.
- **시험 포인트:** SDK 초기화와 Exporter 바인딩은 반드시 최종 실행 애플리케이션의 진입점(`main`)에서 한 번만 수행합니다.

### Zero-Code Auto-Instrumentation (자동 계측)
- **정의:** 애플리케이션 소스 코드를 수정하거나 재컴파일하지 않고 언어별 에이전트(Java `-javaagent`, Python `opentelemetry-instrument`, K8s OTel Operator Mutating Webhook, eBPF)로 표준 라이브러리(HTTP, gRPC, DB)를 자동 계측하는 방식입니다.
- **아키텍처 맥락:** 수십 개 마이크로서비스에 신속히 W3C 헤더 전파와 기본 RED 스팬/메트릭을 도입할 때 가장 효율적입니다.
- **시험 포인트:** 도메인 특유의 비즈니스 이벤트(결제 금액, 내부 분기)는 자동 계측만으로 잡히지 않으므로 Manual SDK 계측과 병행해야 합니다.

### Manual Instrumentation (수동 SDK 계측)
- **정의:** 개발자가 소스 코드 내에 OTel API(`Tracer.startSpan`, `Meter.createHistogram`)를 직접 호출해 커스텀 스팬, 비즈니스 속성, 메트릭을 명시적으로 기록하는 방식입니다.
- **아키텍처 맥락:** 자동 계측이 포착하지 못하는 내부 알고리즘 단계, 캐시 히트율, 테넌트 ID 등의 고가치 도메인 관측성을 제공합니다.
- **시험 포인트:** 범용 프레임워크 레이어는 Auto-Instrumentation에 맡기고 핵심 비즈니스 경로에만 수동 계측을 투자하는 것이 정석입니다.

### Distributed Trace & Span (분산 트레이스와 스팬)
- **정의:** `Trace`는 사용자 요청 1건이 분산 시스템을 통과하는 전체 여정을 나타내는 DAG(방향성 비순환 그래프)이고, `Span`은 그 안의 개별 작업 단위(시작 시각, 종료 시각, 이름, 속성, 상태, 이벤트)입니다.
- **아키텍처 맥락:** 각 스팬은 공통 `TraceID`, 고유 `SpanID`, 그리고 호출 관계를 잇는 `ParentSpanID`를 가집니다.
- **시험 포인트:** 루트 스팬(Root Span)은 `ParentSpanID`가 비어 있으며 전체 요청의 최상단 진입점(Ingress/API Gateway)을 의미합니다.

### W3C Trace Context (`traceparent` & `tracestate`)
- **정의:** 이종 언어와 벤더 프록시 간 분산 트레이스 문맥을 HTTP 헤더로 표준 전파하기 위한 W3C 국제 표준입니다.
- **아키텍처 맥락:** `traceparent`는 `version-trace_id-parent_id-trace_flags`(예: `00-32hex-16hex-01`) 형식을 가지며, 마지막 플래그 `01`은 `Sampled` 여부를 나타냅니다. `tracestate`는 벤더별 보조 상태를 전달합니다.
- **시험 포인트:** 레거시 Zipkin `X-B3-*` 헤더와 달리 OpenTelemetry의 기본 표준 전파 포맷(Propagator)이며 게이트웨이/메시지 브로커가 이를 보존해야 트레이스가 단절되지 않습니다.

### OpenTelemetry Baggage
- **정의:** `traceparent`의 추적 ID와 별개로, 요청 경로 전체의 모든 다운스트림 서비스로 사용자 정의 키-값(`tenant.tier=gold`, `canary=true`)을 전파하는 W3C 표준 메커니즘입니다.
- **아키텍처 맥락:** 최상단 게이트웨이에서 설정한 테넌트·실험군 정보를 최하단 DB 스팬까지 전달해 필터링이나 비용 귀속에 활용할 수 있습니다.
- **시험 포인트:** Baggage에 넣은 값은 자동으로 스팬 속성이나 메트릭 라벨에 저장되지 않으며(SpanProcessor로 명시 복사 필요), HTTP 헤더로 외부 전송되므로 PII나 대용량 값을 넣으면 안 됩니다.

### OTel Semantic Conventions (SemConv)
- **정의:** Resource, Span, Metric, Log의 속성 키 이름과 데이터 타입, 허용 값을 표준화한 OpenTelemetry 공식 명명 규약입니다.
- **아키텍처 맥락:** `service.name`, `http.request.method`, `http.response.status_code`, `http.route`, `db.system` 같은 공통 키를 전사가 공유해야 통합 대시보드와 TraceQL이 작동합니다.
- **시험 포인트:** `url.full` 대신 라우트 템플릿(`http.route: "/users/{id}"`)을 사용하면 메트릭/스팬의 고카디널리티 폭발을 예방할 수 있습니다.

### Resource Attributes (리소스 속성)
- **정의:** 개별 요청이 아니라 텔레메트리를 방출하는 프로세스·컨테이너·인프라 주체를 설명하는 불변 메타데이터(`service.name`, `service.version`, `k8s.pod.name`, `cloud.region`)입니다.
- **아키텍처 맥락:** 동일 서비스에서 나오는 모든 메트릭·로그·트레이스에 공통 Resource 속성이 부착되어야 Grafana에서 신호 간 자동 연결이 성립합니다.
- **시험 포인트:** `service.name`이 누락되면 Tempo/Jaeger 등에서 `unknown_service`로 묶여 관측 가치가 크게 훼손됩니다.

### OTel Collector (OpenTelemetry 수집기)
- **정의:** 다양한 포맷(OTLP, Prometheus, Jaeger, Fluent)의 텔레메트리를 받아 가공(필터·마스킹·배치·샘플링)한 뒤 하나 이상의 백엔드로 내보내는 벤더 중립적 프록시/에이전트입니다.
- **아키텍처 맥락:** `Receivers → Processors → Exporters`(+ `Connectors`, `Extensions`) 파이프라인으로 구성되며, 앱 재배포 없이 백엔드 교체와 중앙 보안 통제를 가능하게 합니다.
- **시험 포인트:** Collector 자체가 저장소(DB) 역할을 하지는 않으며, 인메모리/디스크 큐를 통한 수집·변환·라우팅 게이트웨이입니다.

### OTel Collector Receivers
- **정의:** 외부에서 Collector 내부 파이프라인으로 텔레메트리를 수신하는 입력 컴포넌트입니다(Push 기반 `otlp`, Pull 기반 `prometheus`, 호스트/파일 수집 `hostmetrics`, `filelog`).
- **아키텍처 맥락:** 단일 Collector가 여러 Receiver를 동시에 열어 앱의 OTLP 데이터와 노드의 OS 메트릭을 한 파이프라인으로 통합할 수 있습니다.
- **시험 포인트:** OTLP Receiver는 gRPC(`4317`)와 HTTP(`4318`)를 기본 포트로 제공하며 TLS 설정을 지원합니다.

### OTel Collector Processors
- **정의:** Receiver에서 받은 데이터를 Exporter로 보내기 전에 변환·보강·필터링·배치·샘플링하는 중간 처리 단계입니다.
- **아키텍처 맥락:** `memory_limiter`, `k8sattributes`, `resourcedetection`, `transform`(OTTL), `filter`, `tail_sampling`, `batch` 등이 있습니다.
- **시험 포인트:** **`service.pipelines.<signal>.processors` 배열에 나열된 순서대로 실행**되므로, `memory_limiter`는 항상 첫 번째에, `batch`는 항상 마지막(또는 전송 직전)에 배치해야 합니다.

### OTel Collector Exporters
- **정의:** 파이프라인에서 가공이 끝난 텔레메트리를 외부 관측성 백엔드(Tempo, Mimir, Loki, Prometheus Remote Write, S3 등)로 전송하는 출력 컴포넌트입니다.
- **아키텍처 맥락:** `prometheus` Exporter는 Pull 스크랩용 `/metrics` 엔드포인트를 열고, `prometheusremotewrite` 및 `otlp`/`otlphttp`는 Push 전송을 수행합니다.
- **시험 포인트:** 프로덕션 Exporter에는 일시적 백엔드 장애 시 유실을 막기 위해 `retry_on_failure`와 영구 디스크 `sending_queue`(`file_storage`)를 함께 구성합니다.

### OTel Collector Connectors (`spanmetrics` & `servicegraph`)
- **정의:** 한 신호 파이프라인의 Exporter인 동시에 다른 신호 파이프라인의 Receiver로 동작해, 수집된 데이터를 바탕으로 새로운 신호를 파생 생성하는 Collector 컴포넌트입니다.
- **아키텍처 맥락:** `spanmetrics` 커넥터는 Traces 파이프라인의 스팬으로부터 RED 메트릭(호출 수·에러·지연 히스토그램)을 자동 산출해 Metrics 파이프라인으로 넘깁니다.
- **시험 포인트:** 정확한 전체 트래픽 RED 메트릭을 얻으려면 `spanmetrics` 커넥터를 반드시 `tail_sampling` 이전(또는 샘플링되지 않은 전수 스트림)에 연결해야 합니다.

### Agent vs Gateway 2-Tier Collector Topology
- **정의:** 각 노드/파드에 배치된 경량 **Agent**(DaemonSet/Sidecar)가 로컬 데이터 수집과 K8s 메타데이터 보강을 맡고, 중앙 **Gateway** 풀(Deployment/StatefulSet)이 보안 마스킹·Tail Sampling·백엔드 전송을 전담하는 2계층 토폴로지입니다.
- **아키텍처 맥락:** 백엔드 API 키와 자격증명을 모든 앱 파드에 뿌리지 않고 중앙 Gateway에만 격리할 수 있습니다.
- **시험 포인트:** Tail Sampling을 Gateway에서 수행하려면 Agent→Gateway 구간에 단순 Round-Robin LB가 아니라 **`loadbalancing` Exporter(`routing_key: traceID`)**를 써야 합니다.

### `k8sattributes` & `resourcedetection` Processor
- **정의:** `resourcedetection`은 클라우드(AWS/GCP/Azure) 및 호스트 메타데이터를, `k8sattributes`는 Kubernetes API를 조회해 `k8s.pod.name`, `k8s.namespace.name`, `k8s.deployment.name` 등을 텔레메트리에 자동 추가하는 프로세서입니다.
- **아키텍처 맥락:** 애플리케이션 코드에 인프라 환경변수를 하드코딩하지 않아도 장애 시 특정 노드·네임스페이스·디플로이먼트 단위 격리가 가능해집니다.
- **시험 포인트:** `k8sattributes`가 작동하려면 Collector ServiceAccount에 Pod/ReplicaSet/Namespace에 대한 `get`/`list`/`watch` RBAC 권한이 필요합니다.

### `memory_limiter` Processor
- **정의:** OTel Collector의 힙 메모리 사용량을 주기적(`check_interval`)으로 감시하여 `limit_percentage` 초과 시 신규 데이터 수신을 거부(Refuse)하고 GC를 강제해 OOM Kill을 방지하는 안전장치 프로세서입니다.
- **아키텍처 맥락:** 다운스트림 백엔드가 느려지거나 트래픽이 폭증할 때 Collector가 멈춰 전체 노드의 관측 공백이 생기는 것을 막아줍니다.
- **시험 포인트:** 모든 파이프라인 `processors` 목록의 **반드시 첫 번째(맨 앞)**에 위치해야 효과를 발휘합니다.

### `batch` Processor
- **정의:** 개별적으로 도착하는 작은 스팬·메트릭·로그 패킷을 일정 개수(`send_batch_size`) 또는 시간(`timeout`) 단위로 묶어 압축 전송하는 프로세서입니다.
- **아키텍처 맥락:** Exporter의 네트워크 HTTP/gRPC 호출 횟수와 CPU 직렬화 비용을 대폭 낮춰 전체 파이프라인 처리량을 높입니다.
- **시험 포인트:** `memory_limiter` 뒤, 모든 변환/샘플링 프로세서 이후 파이프라인 **후단**에 배치합니다.

### Head-Based Sampling (`ParentBased` / `TraceIdRatioBased`)
- **정의:** 분산 트레이스가 시작되는 진입점(Root Span)에서 `TraceID` 해시 비율 등에 따라 샘플링 여부를 즉시 결정하고 `traceparent`의 `sampled` 플래그를 하위 서비스에 전파하는 방식입니다.
- **아키텍처 맥락:** 미샘플링 스팬을 아예 생성·전송하지 않으므로 네트워크·Collector 메모리 비용이 가장 낮고 Stateless로 동작합니다.
- **시험 포인트:** 요청이 끝나기 전에 결정하므로 에러 발생 여부나 5초 지연 여부를 조건으로 삼을 수 없어 희귀한 장애 트레이스를 놓칠 수 있는 한계가 있습니다.

### Tail-Based Sampling (`tail_sampling` Processor)
- **정의:** 요청의 모든 스팬이 종료될 때까지 Gateway Collector 버퍼(`decision_wait`)에 잠시 모은 뒤, 최종 `status_code=ERROR`, `latency > 2s`, 특정 테넌트 속성 등 결과 조건을 평가해 저장 여부를 결정하는 방식입니다.
- **아키텍처 맥락:** 정상 저지연 트레이스는 1%만 남기고 모든 에러와 느린 요청은 100% 보존해 스토리지 비용과 장애 진단력을 동시에 잡습니다.
- **시험 포인트:** 동일 `TraceID`의 모든 스팬이 같은 Gateway 인스턴스에 도착해야 하므로 앞단에 `loadbalancing` Exporter(TraceID 일관 해싱)와 충분한 버퍼 메모리가 필수입니다.

### `loadbalancing` Exporter (`routing_key: traceID`)
- **정의:** 스팬의 `TraceID`를 일관 해싱(Consistent Hashing)하여 동일한 트레이스에 속한 모든 스팬을 항상 동일한 다운스트림 Gateway Collector 인스턴스로 라우팅하는 Exporter입니다.
- **아키텍처 맥락:** 2티어 아키텍처에서 Gateway Collector를 수평 확장하면서 `tail_sampling` 또는 `servicegraph`를 정확히 동작시키기 위한 필수 연결 고리입니다.
- **시험 포인트:** 일반 쿠버네티스 ClusterIP Service(무작위/Round-Robin 분산)를 쓰면 같은 트레이스의 스팬이 여러 Gateway로 흩어져 Tail Sampling이 깨집니다.

### `persistent_storage` (`file_storage` Extension + `sending_queue`)
- **정의:** Exporter의 전송 대기 큐를 메모리가 아닌 로컬 디스크(`file_storage` 확장)에 영속화하여, 백엔드 장애나 Collector 파드 재시작 시에도 텔레메트리 유실을 방지하는 구성입니다.
- **아키텍처 맥락:** 네트워크 단절이나 Mimir/Tempo 점검 중 발생한 데이터를 디스크에 안전하게 버퍼링했다가 `retry_on_failure`로 재전송합니다.
- **시험 포인트:** 디스크 풀(Full)로 노드 장애가 나지 않도록 PVC 용량 및 큐 크기(`queue_size`) 상한을 반드시 관리해야 합니다.

### Cumulative vs Delta Temporality (누적 대 차분 시간성)
- **정의:** 메트릭의 시간적 집계 방식을 프로세스 시작 이후 누적 총합(`Cumulative`)으로 보낼지, 직전 보고 이후 발생한 증가분(`Delta`)만 보낼지 결정하는 OTel 메트릭 데이터 모델 속성입니다.
- **아키텍처 맥락:** Prometheus/Mimir/Thanos는 패킷 유실에 강한 Cumulative 모델을 요구하는 반면, 일부 상용 SaaS APM은 Delta 모델을 선호합니다.
- **시험 포인트:** OTel Collector의 `deltatocumulative` 또는 `cumulativetodelta` 프로세서를 사용하면 앱 재컴파일 없이 백엔드 요구에 맞춰 변환할 수 있습니다.

### OTel UpDownCounter
- **정의:** 단조 증가만 허용하는 `Counter`와 달리 양수와 음수 증분(`+1`, `-1`)을 모두 기록할 수 있는 OpenTelemetry 동기식 계측기(Instrument)입니다.
- **아키텍처 맥락:** 현재 활성 HTTP 연결 수, 작업 큐 대기 길이, 메모리 풀 점유 슬롯 수 등 오르내리는 수량을 추적할 때 사용합니다.
- **시험 포인트:** Prometheus로 내보낼 때는 `Counter`가 아닌 **`Gauge`** 메트릭 타입으로 변환됩니다.

### OTel Operator & Target Allocator
- **정의:** Kubernetes에서 Collector와 자동 계측을 선언적 CRD(`OpenTelemetryCollector`, `Instrumentation`)로 관리하며, **Target Allocator**를 통해 `ServiceMonitor`/`PodMonitor` 스크랩 대상을 여러 OTel Collector 파드에 샤딩 분배하는 CNCF 오퍼레이터입니다.
- **아키텍처 맥락:** 파드 어노테이션 한 줄로 무코드 계측을 주입하고 대규모 Prometheus 스크랩 부하를 수평 분산합니다.
- **시험 포인트:** 대규모 클러스터에서 단일 OTel Collector의 Prometheus Receiver 메모리 한계를 넘지 않기 위해 Target Allocator 샤딩을 활성화합니다.

---

## 2. Prometheus · PromQL & Alertmanager

### Pull (Scrape) Model
- **정의:** Prometheus 서버가 설정된 주기(`scrape_interval`)마다 대상 타깃의 `/metrics` HTTP 엔드포인트에 직접 접속해 메트릭을 가져오는(Pull) 수집 아키텍처입니다.
- **아키텍처 맥락:** 수집 행위 자체가 타깃의 생존 여부 확인(`up == 1` 자동 생성)을 겸하며, 서비스 디스커버리로 동적 파드를 자동 추적하고 부하 백프레셔를 중앙에서 통제합니다.
- **시험 포인트:** 타깃이 방화벽 뒤에 있어 Pull이 불가능하면 Pushgateway가 아니라 Prometheus Agent 모드(`remote_write`) 또는 OTel Collector를 쓰는 것이 정석입니다.

### `up` Metric (Synthetic Scrape Health Metric)
- **정의:** Prometheus가 매 스크래핑 시도마다 타깃 인스턴스에 대해 자동 생성하는 합성 게이지 메트릭으로, 스크랩 성공 시 `1`, 실패 시 `0`을 기록합니다.
- **아키텍처 맥락:** `up == 0`을 감시하면 애플리케이션이 커스텀 헬스 메트릭을 노출하지 않아도 프로세스 다운이나 네트워크 단절을 즉시 탐지할 수 있습니다.
- **시험 포인트:** `up` 메트릭은 Pushgateway로 전송한 개별 앱 메트릭에 대해서는 타깃 앱의 생존을 대변하지 못합니다(단지 Pushgateway 자체의 스크랩 성공만 의미).

### Service Discovery (`kubernetes_sd_configs`)
- **정의:** Prometheus가 Kubernetes API(`pod`, `service`, `endpoints`, `node`, `ingress` role)나 클라우드 API를 실시간 감시해 스크래핑 대상 타깃 목록과 `__meta_*` 라벨을 자동 갱신하는 기능입니다.
- **아키텍처 맥락:** 파드가 오토스케일링되거나 노드가 교체될 때 `prometheus.yml`을 수동 편집하거나 재시작하지 않고도 즉시 새 파드를 수집합니다.
- **시험 포인트:** 클라우드 네이티브 환경에서 `static_configs` IP 나열은 정적 인프라(예: 고정 외부 엔드포인트)에만 국한하고 동적 워크로드는 SD를 써야 합니다.

### Pushgateway
- **정의:** 스크래핑 주기보다 짧게 실행되고 종료되는 일회성 배치 작업이나 크론잡(CronJob)이 자신의 최종 실행 메트릭을 HTTP POST로 밀어 넣으면 Prometheus가 대신 Pull해 갈 수 있도록 중계하는 캐시 서버입니다.
- **아키텍처 맥락:** 배치 작업이 스크랩 전에 사라져 메트릭이 유실되는 문제를 해결합니다.
- **시험 포인트:** 일반 장기 실행 마이크로서비스에 Pushgateway를 쓰면 단일 병목화되고 `up` 헬스체크가 무력화되며, 삭제하지 않는 한 과거 성공 메트릭이 영구 잔존(Stale)하는 안티패턴입니다.

### `relabel_configs` (Pre-Scrape Target Relabeling)
- **정의:** Service Discovery로 타깃을 발견한 직후, 실제 HTTP 스크래핑을 수행하기 **전에** `__meta_*` 라벨을 이용해 타깃을 필터링(`keep`/`drop`)하거나 `__address__`/`__metrics_path__` 및 정규 타깃 라벨을 재작성하는 설정입니다.
- **아키텍처 맥락:** `prometheus.io/scrape: "true"` 어노테이션이 있는 파드만 선별하고, 포트를 파드 어노테이션 값으로 동적 교체할 때 사용합니다.
- **시험 포인트:** 스크래핑 이전 단계이므로 개별 메트릭 이름(`__name__`)이나 샘플 값은 전혀 볼 수 없습니다.

### `metric_relabel_configs` (Post-Scrape Metric Relabeling)
- **정의:** 타깃으로부터 `/metrics` 응답을 받아온 **직후**, TSDB에 최종 저장하기 전에 개별 시계열의 `__name__`이나 라벨을 검사해 불필요한 고카디널리티 메트릭을 `drop`하거나 라벨을 제거(`labeldrop`)하는 설정입니다.
- **아키텍처 맥락:** 서드파티 Exporter가 내뿜는 거대한 미사용 메트릭이나 버킷을 수집 직후 차단해 TSDB 메모리와 Mimir 비용을 절감하는 핵심 FinOps 수단입니다.
- **시험 포인트:** `relabel_configs`와 달리 이미 스크랩 트래픽은 발생했으나, 디스크/메모리 저장 전 시계열 카디널리티를 줄이는 데 쓰입니다.

### Prometheus TSDB (Head Block · WAL · Compaction)
- **정의:** Prometheus 내장 시계열 데이터베이스로, 인메모리 **Head Block**과 디스크 **WAL**(Write-Ahead Log)에 데이터를 쓴 뒤 **2시간 단위 불변(Immutable) 블록**으로 플러시하고 백그라운드 **Compaction**으로 병합·보존 관리합니다.
- **아키텍처 맥락:** 고도로 압축된 Gorilla/XOR 인코딩을 사용해 샘플당 1~2바이트 수준의 초고효율 저장이 가능합니다.
- **시험 포인트:** WAL 덕분에 크래시 복구가 가능하지만, 단일 서버 로컬 TSDB는 수년 단위 장기 보관이나 수천만 시계열 수평 확장에 적합하지 않아 Mimir/Thanos와 연동합니다.

### Prometheus Agent Mode (`--enable-feature=agent`)
- **정의:** 로컬 TSDB 블록 생성과 PromQL 쿼리 엔진을 비활성화하고, 오직 스크래핑 + 경량 WAL 버퍼링 + 중앙 백엔드(Mimir/Thanos)로의 `remote_write` 전송만 수행하는 초경량 동작 모드입니다.
- **아키텍처 맥락:** 엣지나 다수 스포크 클러스터에서 로컬 저장·조회 없이 메트릭을 중앙으로 수집해 보낼 때 RAM 사용량을 대폭 줄입니다.
- **시험 포인트:** Agent 모드에서는 로컬 Prometheus UI 그래프 조회나 로컬 Alerting/Recording Rules 실행이 불가능합니다.

### Counter (카운터 메트릭)
- **정의:** 누적 요청 수, 에러 총합, 전송 바이트처럼 시간이 지남에 따라 **단조 증가(Monotonic)**만 하거나 프로세스 재시작 시 0으로 초기화되는 누적 메트릭 타입입니다.
- **아키텍처 맥락:** 절대 감소하지 않으므로 두 시점 사이의 증가율을 구하는 `rate()`/`increase()`가 프로세스 재시작에 따른 카운터 리셋(Counter Reset)을 자동 보정할 수 있습니다.
- **시험 포인트:** Counter 원시 값을 그대로 대시보드나 경보에 쓰면 안 되며, 현재 활성 세션 수처럼 오르내리는 값은 Counter가 아닌 Gauge로 계측해야 합니다.

### Gauge (게이지 메트릭)
- **정의:** 현재 메모리 사용량, 큐 대기 길이, 동시 접속자 수, CPU 온도처럼 시점에 따라 **증가와 감소가 모두 가능**한 순간 스냅샷 값을 나타내는 메트릭 타입입니다.
- **아키텍처 맥락:** 인프라 포화도와 현재 자원 상태를 측정하며 `avg_over_time()`, `max_over_time()`, `deriv()`, `predict_linear()`와 함께 쓰입니다.
- **시험 포인트:** Gauge에 `rate()`를 적용하면 값이 감소할 때 Prometheus가 이를 카운터 리셋으로 오해해 완전히 잘못된 양수 스파이크를 출력합니다!

### Histogram (히스토그램 메트릭)
- **정의:** 요청 처리 시간이나 응답 크기 등의 관측값을 사전 정의된 `le`(less than or equal) 누적 버킷 카운터(`_bucket`, `_sum`, `_count`)로 분류해 노출하는 메트릭 타입입니다.
- **아키텍처 맥락:** 버킷 카운터가 누적 Counter 형태이므로 여러 파드·인스턴스에 걸쳐 `sum by (le)`로 합산한 뒤 `histogram_quantile()`로 전역 p95/p99를 계산할 수 있습니다.
- **시험 포인트:** 다수 파드로 수평 확장되는 서비스의 백분위수 SLO 측정에는 Summary가 아니라 반드시 **Histogram**을 선택해야 합니다(Native Histogram 사용 시 버킷 카디널리티도 대폭 절감).

### Summary (서머리 메트릭)
- **정의:** 클라이언트 애플리케이션 메모리 내에서 슬라이딩 시간 윈도우를 기준으로 직접 정확한 분위수(`quantile="0.5"`, `"0.99"`)를 계산하고 `_sum`, `_count`와 함께 노출하는 메트릭 타입입니다.
- **아키텍처 맥락:** 미리 버킷 경계(`le`)를 예측하기 어려운 단일 프로세스 환경에서 정확한 로컬 백분위수를 볼 때 유용합니다.
- **시험 포인트:** 클라이언트에서 이미 계산된 분위수는 수학적으로 인스턴스 간 합산(`avg`/`sum`)이 불가능하므로 쿠버네티스 다중 파드 환경의 SLO 측정에는 부적합합니다.

### Native Histograms (네이티브 히스토그램)
- **정의:** 고정 `le` 라벨 버킷을 수십 개 별도 시계열로 쪼개던 Classic Histogram의 카디널리티 문제를 해결하기 위해, 지수 버킷 배열을 단일 시계열 샘플 안에 내장 저장하는 Prometheus 차세대 히스토그램입니다.
- **아키텍처 맥락:** 사전에 버킷 경계를 세밀하게 튜닝하지 않아도 전 구간에서 높은 정밀도를 유지하면서 TSDB 시계열 수를 수십 분의 1로 줄입니다.
- **시험 포인트:** Classic Histogram과 동일하게 `histogram_quantile(0.99, sum by (service) (rate(metric[5m])))` 형태로 집계 가능하며 `le` 라벨 그룹화가 필요 없습니다.

### Instant Vector vs Range Vector
- **정의:** `Instant Vector`는 각 시계열마다 평가 시점의 단일 샘플만 갖는 집합이고, `Range Vector`는 `[5m]`처럼 지정 시간 범위 내의 연속 샘플 배열을 갖는 집합입니다.
- **아키텍처 맥락:** 그래프 패널과 `+`, `/`, `>` 연산자는 Instant Vector만 허용하며, Range Vector는 반드시 `rate()`, `increase()`, `*_over_time()` 함수에 전달해 Instant Vector로 변환해야 합니다.
- **시험 포인트:** PromQL에서 Range Vector(`http_requests_total[5m]`)를 `sum()`이나 `/` 연산자에 직접 넣으면 구문 오류가 발생합니다.

### `rate()` vs `irate()` vs `increase()`
- **정의:** `rate(m[5m])`는 범위 내 전체 평균 초당 증가율(리셋 보정), `irate(m[5m])`는 범위 내 마지막 두 샘플 간 순간 초당 증가율, `increase(m[1h])`는 구간 내 총 증가량을 계산하는 PromQL 함수입니다.
- **아키텍처 맥락:** `rate()`는 안정적이고 일관되어 모든 경보·SLO·추세 그래프의 표준이며, `irate()`는 초고해상도 실시간 스파이크 탐색 대시보드에 쓰입니다.
- **시험 포인트:** Alerting Rule에 `irate()`를 쓰면 마지막 2개 샘플의 노이즈로 경보가 요동치므로(Flapping) **경보에는 절대 `irate()`를 쓰지 않습니다**. 또한 범위 창은 최소 `scrape_interval`의 4배 이상이어야 합니다.

### `histogram_quantile()`
- **정의:** 누적 히스토그램 버킷 분포로부터 지정된 백분위수(예: `0.95`, `0.99`) 값을 선형 보간으로 추정하는 PromQL 함수입니다.
- **아키텍처 맥락:** `histogram_quantile(0.99, sum by (le, service) (rate(http_request_duration_seconds_bucket[5m])))` 순서로 작성해야 정확한 최근 5분 p99 지연을 얻습니다.
- **시험 포인트:** `sum` 전에 `rate()`를 먼저 적용해야 파드 재시작 리셋이 보정되며, `by (...)` 절에 반드시 **`le` 라벨을 포함**해야 합니다.

### Vector Matching (`on` / `ignoring` / `group_left` / `group_right`)
- **정의:** 두 Instant Vector 간 이항 연산 시 어떤 라벨을 기준으로 시계열을 짝지을지(`on`, `ignoring`)와 N:1 다대일 매칭 시 어느 쪽 라벨을 보존할지(`group_left`, `group_right`) 지정하는 PromQL 문법입니다.
- **아키텍처 맥락:** 예컨대 `container_cpu_usage_seconds_total * on(namespace, pod) group_left(node) kube_pod_info`처럼 메트릭에 메타데이터 라벨을 동적으로 조인할 때 사용합니다.
- **시험 포인트:** 다대일 매칭에서 `group_left` 또는 `group_right`를 생략하면 `found duplicate series for the match group` / `many-to-many matching not allowed` 오류가 발생합니다.

### PromQL Subqueries (`[range:resolution]`)
- **정의:** Range Vector가 아니라 Instant Vector를 반환하는 복잡한 표현식(예: `rate(...)`)을 지정된 과거 시간 동안 일정 간격으로 반복 평가해 다시 Range Vector로 만드는 구문입니다(예: `max_over_time(rate(m[5m])[1h:1m])`).
- **아키텍처 맥락:** "지난 1시간 동안 5분 이동 에러율이 가장 높았던 피크 값" 같은 중첩 시간 분석을 즉석에서 계산할 수 있습니다.
- **시험 포인트:** 쿼리 실행 시점에 다수의 스텝을 동적 재계산해 부하가 크므로, 자주 조회되는 대시보드/경보에서는 Recording Rule로 대체하는 것이 권장됩니다.

### Recording Rules
- **정의:** 자주 호출되거나 연산 비용이 큰 PromQL 수식(예: `histogram_quantile`, 다수 라벨 `rate` 합산)을 Prometheus 서버가 백그라운드 주기(`evaluation_interval`)로 미리 계산해 새로운 시계열로 TSDB에 저장하는 규칙입니다.
- **아키텍처 맥락:** 대시보드 로딩 시간을 수십 초에서 밀리초로 단축하고 Federation 시 상위 서버로 넘길 사전 집계 메트릭을 생성합니다.
- **시험 포인트:** 공식 네이밍 규칙인 `level:metric:operations`(예: `namespace_job:http_requests:rate5m`)를 준수해 원시 메트릭 및 다른 Recording Rule과 혼동을 방지해야 합니다.

### Alerting Rules & `for` Clause (`Pending` → `Firing`)
- **정의:** PromQL 조건이 참이 되었을 때 경보를 생성하는 규칙으로, `for: 5m` 절을 설정하면 조건이 처음 참이 된 직후에는 `Pending` 상태에 머무르다가 5분 연속 유지될 때만 `Firing` 상태로 Alertmanager에 전송합니다.
- **아키텍처 맥락:** 일시적인 스크랩 지연이나 단기 네트워크 글리치로 온콜 엔지니어가 깨는 오탐(Flapping Alert)을 걸러내는 1차 필터 역할을 합니다.
- **시험 포인트:** `annotations`에는 템플릿(`{{ $labels.service }}`, `{{ $value }}`)과 함께 반드시 `runbook_url` 및 `dashboard_url`을 포함해 즉시 대응 가능성을 높입니다.

### Alertmanager Grouping (`group_by`, `group_wait`, `group_interval`, `repeat_interval`)
- **정의:** 동일한 근본 원인으로 동시에 쏟아지는 수십 개의 경보 인스턴스를 `group_by` 라벨 기준으로 묶어 단일 요약 알림으로 발송하고 재전송 타이밍을 제어하는 Alertmanager 핵심 기능입니다.
- **아키텍처 맥락:** `group_wait`(첫 경보 후 추가 연관 경보 대기, 기본 30s), `group_interval`(동일 그룹 내 신규 경보 배치 대기, 기본 5m), `repeat_interval`(변화 없는 Firing 경보 재알림 주기, 기본 4h)로 동작합니다.
- **시험 포인트:** `group_by`에 `pod`나 `instance`를 넣으면 파드 수만큼 알림이 폭탄처럼 쪼개지므로 반드시 `cluster`, `alertname`, `service` 등 상위 차원으로 묶어야 합니다.

### Alertmanager Inhibition (`inhibit_rules`) vs Silences
- **정의:** `Inhibition`은 상위 심각도 경보(예: `ClusterDown` 또는 `severity=critical`)가 활성 중일 때 동일 범위의 하위 경보(`severity=warning`) 알림을 규칙 기반으로 **상시 자동 억제**하는 기능이며, `Silences`는 계획된 유지보수 시간 동안만 특정 라벨 매처 알림을 **시간 한정으로 수동/API 음소거**하는 기능입니다.
- **아키텍처 맥락:** 노드 다운 장애 시 해당 노드 위 파드 30개의 `PodUnreachable` 경보가 온콜 채널을 도배하는 연쇄 알림 폭풍을 Inhibition으로 차단합니다.
- **시험 포인트:** 계획 작업에는 만료 시각(`endsAt`)이 있는 `Silence`를, 상시 아키텍처 의존성 마스킹에는 `inhibit_rules`를 써야 하며 이 둘을 혼용하면 안 됩니다.

### Alertmanager High Availability (Gossip Mesh)
- **정의:** 2대 이상의 Alertmanager 인스턴스가 `--cluster.peer` 설정을 통해 Gossip 프로토콜(TCP/UDP 9094)로 Silence 상태와 알림 전송 로그(`nflog`)를 실시간 공유하여, 중복 전송 없이 고가용성을 달성하는 클러스터 구성입니다.
- **아키텍처 맥락:** 장애 시에도 PagerDuty/Slack 경보 유실과 2배 중복 발송을 모두 막아줍니다.
- **시험 포인트:** Prometheus `alerting.alertmanagers` 앞단에 로드밸런서를 두면 안 되며, Prometheus가 **모든 Alertmanager 인스턴스에 동시에 경보를 전송**하고 Alertmanager 클러스터가 자체적으로 중복을 제거(Deduplication)하는 구조입니다.

### `absent()` & `absent_over_time()`
- **정의:** 지정된 라벨 셀렉터와 일치하는 시계열이 현재 TSDB에 하나도 없을 때 `1`을 반환하고, 존재할 때는 빈 벡터를 반환하는 PromQL 함수입니다.
- **아키텍처 맥락:** Service Discovery 자체에서 타깃이 사라졌거나 필수 데몬셋/워커가 완전히 삭제되어 `up == 0`조차 생성되지 않는 무음 장애를 감시합니다.
- **시험 포인트:** `up == 0`은 타깃이 SD에 남아있을 때만 작동하므로, 중요 작업의 실종 감시에는 반드시 `absent()`를 병행해야 합니다.

### `predict_linear()` & `deriv()`
- **정의:** `deriv(v[1h])`는 게이지의 초당 선형 회귀 변화율을, `predict_linear(v[4h], t)`는 현재 추세가 `t`초 후 도달할 예상 값을 계산하는 PromQL 함수입니다.
- **아키텍처 맥락:** 디스크나 PVC 용량이 현재 증가 속도로 4시간 뒤에 가득 찰지 미리 예측해 선제 경보를 띄우는 데 활용됩니다.
- **시험 포인트:** 반드시 `Counter`가 아닌 **`Gauge`** 시계열(예: `node_filesystem_avail_bytes`)에만 사용해야 정확한 추세 예측이 가능합니다.

### Prometheus Operator (`ServiceMonitor` / `PodMonitor` / `PrometheusRule`)
- **정의:** Kubernetes 환경에서 Prometheus와 Alertmanager 구성을 수동 YAML 편집 대신 `ServiceMonitor`, `PodMonitor`, `PrometheusRule`, `AlertmanagerConfig` 같은 선언적 CRD로 분리 관리하는 오퍼레이터입니다.
- **아키텍처 맥락:** 각 애플리케이션 팀이 자신의 네임스페이스에서 독립적으로 스크랩 대상과 경보 규칙을 GitOps로 관리할 수 있게 합니다.
- **시험 포인트:** `ServiceMonitor`는 Kubernetes `Service` 객체를 통해 엔드포인트를 찾고, `PodMonitor`는 Service 없이 동작하는 워커 파드를 직접 타깃팅합니다.

---

## 3. Grafana LGTM 스택 (Loki · Tempo · Mimir · Thanos)

### Grafana LGTM Stack
- **정의:** **L**oki(Logs) · **G**rafana(Visualization/Alerting) · **T**empo(Traces) · **M**imir(Metrics)로 구성된 Grafana Labs의 오픈소스 통합 클라우드 네이티브 관측성 스택입니다.
- **아키텍처 맥락:** 모든 백엔드가 S3/GCS 같은 저비용 오브젝트 스토리지를 공유하고, Prometheus 라벨 규약과 OpenTelemetry 신호 상관관계로 심리스하게 연결됩니다.
- **시험 포인트:** 각 신호 백엔드가 독립적으로 마이크로서비스 수평 확장이 가능하며 Grafana가 단일 쿼리/상관관계 포털 역할을 수행합니다.

### Grafana Template Variables & `$__rate_interval`
- **정의:** 대시보드 상단 드롭다운(`$cluster`, `$namespace`, `$service`)으로 사용자가 대상을 동적 전환할 수 있게 하는 계층형 변수(Chained Variables)와, 타임라인 줌 수준에 맞춰 `rate()` 구간을 자동 조정하는 내장 변수 `$__rate_interval`입니다.
- **아키텍처 맥락:** 서비스별로 대시보드를 복제하는 유지보수 낭비를 없애고, 장기간(90일) 조회 시에도 쿼리 다운샘플링 간격에 맞춰 안전하게 `rate()`를 계산합니다.
- **시험 포인트:** 변수 쿼리로 카디널리티가 거대한 메트릭 대신 `up`이나 `kube_pod_info` 같은 경량 메트릭을 참조해야 대시보드 초기 로딩 지연을 막습니다.

### Grafana Provisioning (Observability-as-Code)
- **정의:** 데이터소스, 대시보드 JSON, 폴더 RBAC, 통합 알림 규칙을 Grafana UI 수동 클릭 대신 YAML 설정 파일(`/etc/grafana/provisioning/`)이나 Terraform/Grizzly 코드로 선언해 GitOps로 배포하는 방식입니다.
- **아키텍처 맥락:** 재해 복구(DR) 시 Grafana 서버를 재설치해도 코드 저장소로부터 수초 만에 모든 대시보드와 데이터소스를 100% 동일하게 재현합니다.
- **시험 포인트:** Provisioning으로 관리되는 대시보드는 Git이 단일 진실 원천(SSOT)이므로 UI에서 임시 편집 후 저장이 제한되며 PR 리뷰를 거쳐 반영합니다.

### Grafana Transformations
- **정의:** 데이터소스에서 쿼리 결과가 반환된 후 Grafana 패널 렌더링 직전에 컬럼 이름 변경, 필드 기준 조인(`Join by field`), 행 필터링, 집계(`Reduce`) 등을 수행하는 후처리 파이프라인입니다.
- **아키텍처 맥락:** Mimir 메트릭과 PostgreSQL 비즈니스 메타데이터 테이블처럼 서로 다른 백엔드의 결과를 하나의 표로 결합할 때 매우 유용합니다.
- **시험 포인트:** 브라우저/Grafana 서버 메모리에서 실행되므로 대용량 원시 데이터를 통째로 가져와 가공하기 전에 반드시 백엔드 쿼리(PromQL/LogQL)에서 먼저 집계·축소해야 합니다.

### Grafana Unified Alerting
- **정의:** Prometheus/Mimir, Loki, Tempo, SQL 등 여러 데이터소스 결과를 서버 측 표현식(`Reduce`, `Math`, `Threshold`)으로 결합해 단일 UI/API에서 통합 관리하는 Grafana 알림 엔진입니다.
- **아키텍처 맥락:** 내장 Alertmanager와 연동해 Slack, PagerDuty, Webhook 등으로 라우팅하며 Provisioning YAML로 코드화할 수 있습니다.
- **시험 포인트:** 멀티 데이터소스 상관 경보에 강점이 있으나, 초고규모 코어 인프라 메트릭 경보는 Mimir Ruler / Prometheus + 전용 Alertmanager HA와 역할을 분담하는 경우가 많습니다.

### Grafana Loki Index-Light Architecture
- **정의:** ELK 스택처럼 로그 본문 전체를 역인덱싱하는 대신, Prometheus와 유사한 소수의 저카디널리티 **Stream Labels**(`namespace`, `app`, `env`)만 인덱싱하고 압축된 로그 청크(Chunks)를 오브젝트 스토리지에 저장하는 로그 시스템입니다.
- **아키텍처 맥락:** 인덱스가 매우 작아 저장·메모리·운영 비용을 Elasticsearch 대비 획기적으로 낮추면서도 Kubernetes 라벨 체계를 100% 공유합니다.
- **시험 포인트:** `trace_id`, `user_id`, `ip` 같은 고유 값이 많은 필드를 Loki Stream Label로 넣으면 Tiny Chunks 및 인덱스 폭발로 장애가 발생합니다.

### Loki Structured Metadata & Bloom Filters
- **정의:** Loki v3+에서 스트림 라벨 인덱스를 키우지 않으면서도 `trace_id`, `request_id`, `pod_uid` 같은 고카디널리티 키-값을 로그 라인과 함께 청크 내부에 구조화 첨부하고, **Bloom Filters**로 해당 값이 없는 청크를 스킵 스캔하는 기능입니다.
- **아키텍처 맥락:** 스트림 라벨 폭발 없이도 특정 사용자 요청이나 `trace_id`로 수테라바이트 로그를 빠르게 추적할 수 있는 현대적 해법입니다.
- **시험 포인트:** Structured Metadata 필터링은 여전히 `{app="checkout"}` 같은 최소한의 스트림 라벨 셀렉터 범위 내에서 실행해야 고속 조회가 가능합니다.

### LogQL (`Filter before Parse`)
- **정의:** Loki의 쿼리 언어로, 스트림 셀렉터(`{app="api"}`)와 파이프라인(라인 필터 `|=`, 파서 `| json`, 라벨 필터 `| status >= 500`)으로 로그를 조회하거나 `rate()`/`count_over_time()`으로 즉석 메트릭을 추출합니다.
- **아키텍처 맥락:** 앱 코드 재배포 없이도 로그 스트림으로부터 에러율·지연 메트릭 대시보드와 Loki Ruler 경보를 즉시 생성할 수 있습니다.
- **시험 포인트:** CPU 비용이 높은 `| json`/`| regexp` 파서 **앞에** 저렴한 바이트 기반 라인 필터(`|= "ERROR" != "healthz"`)를 배치(**Filter before Parse**)해야 쿼리 타임아웃을 방지합니다.

### Loki Query Frontend & Ingester WAL
- **정의:** Loki 마이크로서비스 모드에서 `Ingester`는 메모리 청크 유실을 막기 위해 WAL(Write-Ahead Log)과 복제(RF=3)를 유지하고, `Query Frontend`는 장시간 쿼리를 작은 시간 단위로 분할(Sharding)·캐싱해 다수 `Querier`에 병렬 분배합니다.
- **아키텍처 맥락:** 대량 쓰기 부하와 30일 이상 읽기 쿼리 부하를 서로 간섭 없이 독립적으로 오토스케일링합니다.
- **시험 포인트:** 단순 단일 바이너리(Monolithic) 모드는 로컬 디스크 제약 때문에 초당 GB급 프로덕션 트래픽에 부적합하므로 Simple Scalable 또는 Microservices 모드를 사용합니다.

### Grafana Tempo (Zero-Index Tracing)
- **정의:** Elasticsearch나 Cassandra 같은 검색 인덱스 데이터베이스 없이 S3/GCS 오브젝트 스토리지만을 백엔드로 사용하여 분산 트레이스를 저장하는 초저비용 오픈소스 트레이싱 백엔드입니다.
- **아키텍처 맥락:** 내부 Parquet 컬럼형 블록과 Bloom Filter를 이용해 `TraceID` 조회 및 최근 트레이스 검색을 저렴한 비용으로 처리합니다.
- **시험 포인트:** 인덱스 DB 유지 비용이 없어 높은 샘플링 비율로 트레이스를 장기간 보관할 수 있으며, Exemplar 및 Loki `trace_id` 링크와 결합할 때 진가를 발휘합니다.

### TraceQL (Structural Span Query Language)
- **정의:** Grafana Tempo의 전용 쿼리 언어로, 스팬 속성(`{ resource.service.name="api" && status=error }`)뿐 아니라 스팬 간 부모-자식(`>`), 조상-후손(`>>`), 형제(`~`) 호출 구조와 `count()` 집계를 질의합니다.
- **아키텍처 맥락:** "결제 API가 PostgreSQL을 후손으로 호출해 500ms 이상 지연된 에러 트레이스"나 "SQL을 50회 이상 부른 N+1 쿼리 트레이스"를 정확히 발굴합니다.
- **시험 포인트:** 단순 키-값 태그 검색을 넘어 마이크로서비스 호출 체인 구조(`>>`, `>`)를 조건으로 걸 수 있다는 점이 핵심입니다.

### Tempo Metrics-Generator (`span-metrics` & `service-graphs`)
- **정의:** Tempo 서버가 수집한 트레이스 스팬을 실시간 분석해 서비스별 RED 메트릭(`traces_spanmetrics_*`)과 서비스 의존성 그래프 메트릭(`traces_service_graph_*`)을 자동 생성해 Mimir/Prometheus로 `remote_write`하는 컴포넌트입니다.
- **아키텍처 맥락:** 별도 메트릭 계측이 미흡한 레거시/이종 서비스까지 통합 서비스 맵(Service Map)으로 시각화할 수 있습니다.
- **시험 포인트:** 앞단에서 1% Head Sampling된 트레이스만 Tempo로 들어온다면 Metrics-Generator의 호출 수(RPS) 역시 1%만 반영되므로 전체 용량 지표로 오인하면 안 됩니다.

### OpenMetrics Exemplars
- **정의:** Prometheus/Mimir의 시계열 메트릭 샘플(특히 히스토그램 버킷이나 카운터 증가분)에 대표 요청 1건의 `trace_id` 메타데이터를 꼬리표처럼 첨부하는 OpenMetrics 표준 기능입니다.
- **아키텍처 맥락:** Grafana 시계열 그래프의 이상 스파이크 위 별표(★)를 클릭해 즉시 Tempo 분산 트레이스로 점프하는 Metric→Trace 상관관계의 핵심 고리입니다.
- **시험 포인트:** Prometheus가 OpenMetrics 포맷으로 스크랩해야 하며 `--enable-feature=exemplar-storage` 플래그(또는 Mimir Exemplar 설정)가 활성화되어야 저장됩니다.

### Grafana Mimir
- **정의:** Prometheus `remote_write` 및 OTLP를 Push 방식으로 수신해 Distributor·Ingester·Compactor·Store-Gateway·Querier 마이크로서비스로 수평 확장하는 고성능 장기 시계열 백엔드입니다.
- **아키텍처 맥락:** `X-Scope-OrgID` 기반 네이티브 멀티테넌시, 수집 시점 HA 중복 제거(`ha_tracker`), split-compactor를 통해 수억 개 활성 시계열을 처리합니다.
- **시험 포인트:** 폐쇄망에서 아웃바운드 `remote_write`만 허용되거나, 100% Push 기반의 거대 중앙 멀티테넌트 메트릭 플랫폼을 구축할 때 최적입니다.

### Thanos (Sidecar · Receive · Store Gateway · Querier)
- **정의:** 기존 각 클러스터 Prometheus 옆에 **Sidecar**를 붙여 2시간 블록을 S3에 업로드하거나 **Thanos Receive**로 Push를 받아, 중앙 **Querier**가 실시간 데이터와 과거 **Store Gateway** 데이터를 병합해 글로벌 PromQL 뷰를 제공하는 CNCF 프로젝트입니다.
- **아키텍처 맥락:** 기존 클러스터별 로컬 Prometheus Pull 구성을 유지하면서 손쉽게 멀티 클러스터 통합 조회와 무제한 장기 보관을 얹을 수 있습니다.
- **시험 포인트:** Sidecar 모드는 중앙 Querier가 각 클러스터 Sidecar로 인바운드 gRPC 연결을 열어야 하며, HA 중복 제거(`--query.replica-label`)가 쿼리 시점에 수행됩니다.

### Prometheus Hierarchical Federation (`/federate`)
- **정의:** 상위 Prometheus 서버가 하위 Prometheus 서버들의 `/federate` 엔드포인트를 스크랩하여 지정된 매처(`match[]`)에 해당하는 시계열만 끌어와 계층적으로 통합하는 방식입니다.
- **아키텍처 맥락:** 대역폭이 제한된 엣지/지사에서 Recording Rule로 사전 집계된 소수 요약 메트릭만 본사 대시보드용 Prometheus로 모을 때 유용합니다.
- **시험 포인트:** 하위 클러스터의 모든 원시 시계열(`{__name__=~".+"}`)을 Federation으로 모으면 상위 서버 1대가 OOM으로 붕괴하므로 전수 중앙 수집은 `remote_write`를 써야 합니다.

### Downsampling & Tiered Retention
- **정의:** 최근 데이터(예: 14일)는 15s~30s Raw 고해상도로 유지하고, 오래된 과거 블록은 Compactor를 통해 5분(5m) 및 1시간(1h) 해상도(min/max/sum/count 유지)로 압축해 장기 조회 속도와 스토리지 비용을 최적화하는 기법입니다.
- **아키텍처 맥락:** 1년 치 연간 추세 그래프를 조회할 때 수십억 개 원시 샘플 대신 다운샘플링된 블록을 읽어 응답 속도를 수십 배 향상시킵니다.
- **시험 포인트:** 다운샘플링된 과거 구간을 조회할 때 PromQL 범위 창을 `[1m]`처럼 짧게 잡으면 데이터가 비어 보이므로 `$__rate_interval` 또는 `[2h]` 이상을 써야 합니다.

### Grafana Alloy
- **정의:** 기존의 `Promtail`과 `Grafana Agent`를 대체하며 OTel Collector 파이프라인, Prometheus 스크랩(클러스터 샤딩 내장), Loki 로그 수집, eBPF 프로파일링을 단일 River 구문으로 통합한 Grafana Labs의 차세대 에이전트입니다.
- **아키텍처 맥락:** 여러 에이전트를 파드/노드마다 따로 띄우는 대신 단일 바이너리로 LGTM + OTel 텔레메트리를 통합 수집합니다.
- **시험 포인트:** LGTM 스택과 네이티브 연동에 강점이 있으며, 순수 벤더 중립 CNCF 표준이 최우선이면 OTel Collector와 비교 선택합니다.

### Derived Fields & `tracesToLogsV2`
- **정의:** Grafana에서 **Loki → Tempo**(`derivedFields` 정규식으로 로그 내 `trace_id` 링크 추출)와 **Tempo → Loki**(`tracesToLogsV2`로 스팬의 `trace_id` 기반 로그 즉시 조회)를 양방향 연결하는 데이터소스 상관관계 설정입니다.
- **아키텍처 맥락:** 메트릭(Exemplar) → 트레이스(Tempo) → 로그(Loki)로 이어지는 끊김 없는 장애 트리아지 UI 경험을 완성합니다.
- **시험 포인트:** 양방향 점프가 작동하려면 애플리케이션 로그에 OTel `trace_id`가 일관된 필드명으로 기록되어야 합니다.

### Out-of-Order Ingestion (`out_of_order_time_window`)
- **정의:** 네트워크 단절, IoT 지연, 또는 Collector 디스크 큐 재전송 등으로 인해 현재 TSDB 최신 타임스탬프보다 과거 시간의 샘플이 뒤늦게 도착했을 때 이를 거부하지 않고 수용하는 허용 시간 창 설정입니다.
- **아키텍처 맥락:** 엣지 디바이스나 Persistent Queue 재전송 시 발생하는 `out of order sample` 데이터 유실 오류를 해결합니다.
- **시험 포인트:** Mimir 및 최신 Prometheus TSDB에서 `out_of_order_time_window`를 적절히 열어두어야 지연 도착 메트릭을 보존할 수 있습니다.

---

## 4. SRE SLI/SLO · 인시던트 대응 & FinOps

### RED Method (Rate · Errors · Duration)
- **정의:** Tom Wilkie가 제안한 서비스 계층 관측 표준으로, 모든 마이크로서비스에 대해 초당 요청 수(**R**ate), 실패 요청 수(**E**rrors), 요청 처리 시간 분포(**D**uration) 3가지 핵심 지표를 일관되게 계측하는 방법론입니다.
- **아키텍처 맥락:** 모든 API 서비스에 동일한 표준 Grafana 대시보드를 적용해 신규 온콜 엔지니어도 즉시 서비스 건강도를 파악할 수 있게 합니다.
- **시험 포인트:** Duration은 평균이 아니라 Histogram 기반 p95/p99 백분위수로 측정해야 꼬리 지연을 놓치지 않으며, OS 하드웨어 자원 계측에는 USE Method가 적합합니다.

### USE Method (Utilization · Saturation · Errors)
- **정의:** Brendan Gregg이 제안한 인프라·리소스 계층 병목 진단 방법론으로, 모든 물리/논리 자원(CPU, 메모리, 디스크, NIC, 커넥션 풀)에 대해 사용률(**U**tilization), 대기 큐 적체/스로틀링(**S**aturation), 자원 오류(**E**rrors)를 점검합니다.
- **아키텍처 맥락:** RED 지표에서 API가 느려졌음이 확인되었을 때, 어느 하드웨어/OS 리소스가 병목인지 하향식(Top-Down)으로 빠르게 좁혀줍니다.
- **시험 포인트:** 평균 CPU 사용률이 낮아도 CFS 스로틀링이나 디스크 I/O 대기 큐(Saturation)가 높으면 심각한 성능 저하가 발생하므로 두 지표를 반드시 함께 봐야 합니다.

### Four Golden Signals (Latency · Traffic · Errors · Saturation)
- **정의:** Google SRE Book이 정의한 사용자 대면 시스템의 4대 핵심 관측 신호로, 지연 시간(Latency), 트래픽 수요(Traffic), 오류율(Errors), 시스템 용량 대비 포화도(Saturation)로 구성됩니다.
- **아키텍처 맥락:** 서비스 관점(RED)과 인프라 용량 관점(Saturation)을 결합한 가장 포괄적인 단일 지표 프레임워크입니다.
- **시험 포인트:** 빠른 500 에러가 정상 요청 평균 지연을 왜곡하지 않도록 **Latency는 반드시 정상 응답과 실패 응답을 분리 측정**해야 합니다.

### Whitebox vs Blackbox (Synthetic) Monitoring
- **정의:** Whitebox는 앱 내부 메트릭·로그·트레이스를 통해 내부 병목과 원인을 파악하는 것이고, Blackbox(Prometheus Blackbox Exporter 등)는 외부에서 HTTP/TLS/DNS 프로브를 보내 실제 사용자 관점의 종단 간 접속 가능성을 검증하는 방식입니다.
- **아키텍처 맥락:** 방화벽 오설정, DNS 장애, TLS 인증서 만료처럼 내부 파드 메트릭이 정상(`up == 1`)일 때도 발생하는 외부 차단 장애를 조기 포착합니다.
- **시험 포인트:** 외부 합성 프로브 트래픽이 실제 사용자 지표와 Error Budget 통계를 오염시키지 않도록 전용 경로/라벨로 분리 관리해야 합니다.

### SLI (Service Level Indicator)
- **정의:** 사용자 입장에서 서비스 신뢰성을 측정하는 정량 지표로, `(성공적이고 임계 지연 이내인 좋은 이벤트 수) / (헬스체크·클라이언트 실수를 제외한 유효 이벤트 수) × 100%`의 비율 형태로 정의하는 것이 모범 사례입니다.
- **아키텍처 맥락:** 모호한 품질 기대치를 PromQL로 자동 계산·경보화할 수 있는 객관적 엔지니어링 지표로 바꿉니다.
- **시험 포인트:** 서버 CPU 사용률이나 단순 Uptime이 아니라 사용자 여정(로그인, 결제, API 응답)에 직접 닿는 가용성·지연·정확성 지표를 SLI로 삼아야 합니다.

### SLO (Service Level Objective) & SLA (Service Level Agreement)
- **정의:** `SLO`는 특정 평가 기간(보통 Rolling 28~30일) 동안 SLI가 달성해야 할 내부 신뢰성 목표(예: 99.9%)이고, `SLA`는 이를 어겼을 때 금전적 환불·페널티가 따르는 대외 고객 계약입니다.
- **아키텍처 맥락:** 내부 SLO는 항상 대외 SLA보다 엄격하게 설정(예: SLO 99.9% vs SLA 99.5%)해 법적 계약 위반 전 선제 대응할 수 있는 완충지대를 둡니다.
- **시험 포인트:** 100%를 SLO로 설정하면 Error Budget이 0이 되어 어떤 배포·유지보수도 할 수 없는 마비 상태가 되므로 절대 100%를 목표로 삼지 않습니다.

### Error Budget & Error Budget Policy
- **정의:** `100% - SLO`로 주어지는 허용 실패 한도(예: 30일 99.9% SLO의 경우 0.1% = 43.2분)이며, 잔여 예산에 따라 배포 속도를 높일지 아니면 기능을 동결하고 안정화에 집중할지 정한 팀 간 합의 규칙이 Error Budget Policy입니다.
- **아키텍처 맥락:** 개발팀(빠른 기능 출시)과 SRE/운영팀(안정성 수호) 간의 이해 충돌을 감정이 아닌 객관적 수치로 조율합니다.
- **시험 포인트:** Error Budget은 아껴두기만 하는 점수가 아니라, 남은 범위 내에서 카나리 배포와 과감한 혁신을 실행하기 위한 **위험 허용 예산**입니다.

### Burn Rate (오류 예산 소진율)
- **정의:** 현재 관측된 에러율이 SLO가 허용하는 기준 에러율(`1 - SLO`) 대비 몇 배 빠르게 Error Budget을 태우고 있는지를 나타내는 배수입니다(`Burn Rate = Error Rate / (1 - SLO)`).
- **아키텍처 맥락:** 30일 99.9% SLO에서 에러율이 `0.1%`이면 `1x`(정확히 30일 만에 고갈), 에러율이 `1.44%`이면 `14.4x`(단 1시간 만에 월간 예산의 2% 소진)가 됩니다.
- **시험 포인트:** 트래픽 크기에 무관하게 월간 SLO 고갈 위험을 직접 반영하므로 고정 에러율 임계치보다 훨씬 일관된 경보 기준을 제공합니다.

### Multi-Window, Multi-Burn-Rate (MWMBR) Alerting
- **정의:** 고속 소진(예: `14.4x` → 즉시 페이징)과 저속 소진(예: `3x/6x` → 티켓)을 구분하고, 각 등급마다 장기 창(`1h`)과 단기 창(`5m`)이 **동시에(`AND`)** 임계치를 초과할 때만 경보를 울리는 Google SRE 표준 알림 기법입니다.
- **아키텍처 맥락:** 14.4x(1h & 5m)와 6x(6h & 30m) 조합은 대규모 장애를 수 분 내 포착(낮은 Detection Time)하면서도 장애 종료 후 5분 내 즉시 경보가 해제(짧은 Reset Time)됩니다.
- **시험 포인트:** 장기 창만 쓰면 장애 복구 후에도 수십 분간 알람이 꺼지지 않고, 단기 창만 쓰면 1~2분 스파이크에 온콜이 깨므로 반드시 `Long AND Short` 결합을 씁니다.

### High Cardinality (고카디널리티 폭발)
- **정의:** 메트릭이나 Loki 스트림 라벨에 `user_id`, `request_id`, `email`, 비정규화 URL 경로처럼 고유 값의 조합이 무제한으로 증가하는(Unbounded) 필드를 넣어 활성 시계열 수가 폭증하는 현상입니다.
- **아키텍처 맥락:** TSDB 역인덱스 크기를 폭발시켜 Prometheus/Mimir Ingester OOM 장애와 관측성 플랫폼 비용 폭탄을 일으키는 가장 흔한 원인입니다.
- **시험 포인트:** 고카디널리티 식별자는 메트릭 라벨이나 Loki 스트림 라벨이 아니라 **Trace Span 속성, OpenMetrics Exemplar, 또는 Loki Structured Metadata**에 저장해야 합니다.

### Observability FinOps & Showback
- **정의:** 관측성 데이터(메트릭 활성 시계열, 로그 볼륨, 트레이스 스팬)의 비용 대비 진단 가치를 극대화하기 위해 드롭 규칙(`metric_relabel_configs`), Tail Sampling, 계층화 보존, 팀별 비용 가시화(Showback) 및 테넌트 쿼터를 적용하는 운영 거버넌스입니다.
- **아키텍처 맥락:** 단일 팀의 잘못된 라벨 배포가 공용 클러스터 전체를 마비시키는 공유지의 비극을 방지합니다.
- **시험 포인트:** 스크랩 주기를 5분으로 늦춰 장애 탐지 속도를 훼손하는 대신, TSDB Status Top-10 분석으로 미사용 고비용 메트릭과 불필요 라벨을 정밀 제거해야 합니다.

### Symptom-Based vs Cause-Based Alerting
- **정의:** 고객에게 실제 피해를 주는 **증상**(SLO 소진율 초과, 5xx 급증, 외부 접속 불가)에만 온콜 엔지니어를 호출(Page)하고, **원인** 지표(CPU > 80%, 캐시 미스)는 대시보드 진단 패널이나 저우선 티켓으로 내리는 경보 철학입니다.
- **아키텍처 맥락:** 오토스케일링이 흡수하는 일시적 CPU 부하마다 새벽에 엔지니어가 깨어나는 **Alert Fatigue(경보 피로)**를 근절합니다.
- **시험 포인트:** 단, 디스크 95% 도달이나 TLS 인증서 만료 임박처럼 방치 시 곧 확실히 증상으로 번질 임박 고갈(Imminent Exhaustion)은 선제 알림 예외로 다룹니다.

### Alert Fatigue (경보 피로)
- **정의:** 오탐(False Positive), 비실행적(Non-actionable) 알림, 중복 알림 폭풍이 반복되어 온콜 엔지니어가 경보에 둔감해지고 정작 치명적 실제 장애 알림을 놓치거나 무시하게 되는 현상입니다.
- **아키텍처 맥락:** `for` 지속 시간, MWMBR 경보, Alertmanager `group_by`/`inhibit_rules`, 증상 기반 페이징 도입을 통해 체계적으로 제거해야 합니다.
- **시험 포인트:** "모든 Warning 경보도 즉시 PagerDuty로 보내 누락을 없앤다"는 전략은 Alert Fatigue를 극대화해 오히려 MTTR을 악화시키는 대표 오답입니다.

### Actionable Runbooks
- **정의:** 경보의 `annotations`(`runbook_url`)에 직접 링크되어, 온콜 엔지니어가 해당 경보 수신 즉시 따라 할 수 있는 검증 명령어, 롤백 단계, 대시보드 링크, 에스컬레이션 기준을 담은 실행 가이드입니다.
- **아키텍처 맥락:** 시스템 지식이 적은 신규 당직자도 새벽 시간대에 일관되고 안전하게 초기 완화 조치를 수행할 수 있게 합니다.
- **시험 포인트:** 런북은 정적 위키에 방치하지 말고 매 인시던트 대응 직후 실제 환경 변화에 맞게 최신화해야 합니다.

### MTTD & MTTR (평균 탐지 시간 & 평균 복구 시간)
- **정의:** `MTTD`(Mean Time To Detect)는 장애 발생부터 인지·경보 발화까지의 평균 시간이고, `MTTR`(Mean Time To Recover/Resolve)은 인지부터 서비스 정상화(완화 완료)까지의 평균 시간입니다.
- **아키텍처 맥락:** MWMBR 고속 버닝 경보는 MTTD를 단축하고, CI/CD 배포 마커 + Exemplar→Trace→Log 상관관계 + Actionable Runbook은 MTTR을 획기적으로 줄입니다.
- **시험 포인트:** 장애 중 MTTR을 최소화하는 최우선 원칙은 근본 코드 수정이 아니라 **롤백·트래픽 우회 등 빠른 완화 우선(Mitigate First, RCA Later)**입니다.

### Deployment Markers (Grafana Annotations)
- **정의:** CI/CD 파이프라인이 신규 버전 배포, 설정 변경, 피처 플래그 전환 시점을 Grafana Annotations API로 전송해 시계열 대시보드 그래프 위에 세로선 마커로 중첩 표시하는 기능입니다.
- **아키텍처 맥락:** p99 지연이나 5xx 에러율이 급등한 정확한 시점 직전에 어떤 서비스가 배포되었는지 수초 내에 상관관계를 파악하게 해줍니다.
- **시험 포인트:** 프로덕션 장애의 상당수가 변경 직후 발생하므로 배포 마커 자동 연동은 MTTR 단축의 가성비가 가장 높은 실무 패턴입니다.

### Blameless Postmortem (비난 없는 사후 회고)
- **정의:** 중대 인시던트 복구 후 특정 개인의 실수를 문책하지 않고, 타임라인·영향받은 Error Budget·관측성 사각지대·시스템 방어선 결함을 객관적으로 분석해 담당자와 기한이 지정된 예방 Action Item을 도출하는 SRE 회고 문화입니다.
- **아키텍처 맥락:** 심리적 안전감을 보장해 엔지니어들이 실수와 징후를 숨기지 않고 투명하게 공유하도록 유도함으로써 조직의 장기 신뢰성을 높입니다.
- **시험 포인트:** "담당자 주의 촉구" 같은 비실행적 문구 대신, CI 가드레일·자동 롤백·경보/런북 개선처럼 백로그(Jira/Linear)에서 완료 추적 가능한 구조적 Action Item을 반드시 남깁니다.

### `scrape_samples_limit` & Tenant Ingestion Limits
- **정의:** 단일 타깃 스크랩당 허용 최대 시계열 수(`sample_limit`) 또는 Mimir/Loki 테넌트당 활성 시계열·수집 속도 상한(`max_global_series_per_user`)을 강제하여 라벨 폭발 장애가 플랫폼 전체로 전염되는 것을 막는 격리 보호 장치입니다.
- **아키텍처 맥락:** 한 팀의 잘못된 배포로 고카디널리티 메트릭이 폭증해도 공용 Prometheus/Mimir 클러스터 전체의 OOM 붕괴를 막습니다.
- **시험 포인트:** 리미트 초과로 수집이 차단될 때 플랫폼 팀과 해당 서비스 팀에 즉시 알림이 가도록 설정해야 조용한 데이터 누락을 방지할 수 있습니다.

### Continuous Profiling (연속 프로파일링 · Pyroscope)
- **정의:** 프로덕션 애플리케이션의 CPU, 메모리 할당, 고루틴/락 경합 콜스택을 극소 오버헤드(1% 미만)로 상시 샘플링하여 Flamegraph로 시각화하는 관측성의 제4의 신호입니다(OpenTelemetry Profiling 시그널 및 Grafana Pyroscope).
- **아키텍처 맥락:** 메트릭과 트레이스가 "어떤 서비스의 어떤 API 엔드포인트가 느린지"를 알려준다면, 연속 프로파일링은 **"그 API 내부의 정확히 몇 번째 줄 함수가 CPU/메모리를 잡아먹는지"**까지 내려갑니다.
- **시험 포인트:** eBPF 또는 언어 프로파일러와 OTel `SpanID`를 연계하면 특정 느린 트레이스 스팬에 해당하는 코드 라인별 Flamegraph를 즉시 볼 수 있습니다.

### Graceful Degradation & Mitigate First
- **정의:** 장애 발생 시 완벽한 근본 원인 코드 패치를 작성할 때까지 기다리지 않고 즉시 롤백, 카나리 차단, 또는 비핵심 기능 우회(Graceful Degradation)를 통해 고객 영향(MTTR)과 Error Budget 소진을 먼저 중단시키는 SRE 대응 원칙입니다.
- **아키텍처 맥락:** 관측성 데이터(배포 마커 + Exemplar + Runbook)는 엔지니어가 "이게 최근 배포 때문인가?"를 1분 안에 판별해 즉각 롤백 결정을 내리게 돕습니다.
- **시험 포인트:** 장애 복구 순서 시험 문제에서는 항상 **완화/롤백 우선(Mitigate First) → 사후 근본 원인 분석(RCA & Blameless Postmortem)** 순서를 선택합니다.
