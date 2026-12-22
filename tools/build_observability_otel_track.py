#!/usr/bin/env python3
"""
Build dedicated Prometheus · Grafana · OpenTelemetry (CNCF PCA & Observability) track
(/observability-otel, 2,000 CBT Qs):
  - Domain 1 (25%, 500 Qs): OpenTelemetry & Three Pillars of Observability
  - Domain 2 (25%, 500 Qs): Prometheus, PromQL & Alertmanager
  - Domain 3 (25%, 500 Qs): Grafana LGTM Stack (Loki, Tempo, Mimir/Thanos)
  - Domain 4 (25%, 500 Qs): SRE SLI/SLO, Error Budgets & Incident Response
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portal_factory import build_complete_track

OBS_OTEL_CFG = {
    "slug": "observability-otel",
    "prefix": "OBS",
    "title": "Prometheus · Grafana · OpenTelemetry (CNCF PCA & Observability)",
    "short_title": "Observability (OTel · Prom · Grafana)",
    "subtitle": "CNCF PCA & 클라우드 네이티브 관측성 가이드 · OpenTelemetry 3대 신호/Collector · Prometheus/PromQL/Alertmanager · Grafana LGTM(Loki/Tempo/Mimir) · SRE SLI/SLO & 2,000문항 CBT",
    "badge_text": "CNCF · OBSERVABILITY",
    "accent": "#e6522c",
    "accent_dark": "#c2410c",
    "accent_light": "#fff7ed",
    "grad_end": "#7c2d12",
    "passing_pct": 75,
    "passing_label": "75% 이상 (CNCF PCA 기준)",
    "official_count": 60,
    "official_min": 90,
    "glossary_placeholder": "키워드 검색 (예: OpenTelemetry, W3C TraceContext, OTel Collector, Tail Sampling, Prometheus, PromQL, histogram_quantile, Recording Rules, Alertmanager, Grafana, Loki, LogQL, Tempo, TraceQL, Mimir, Thanos, Cardinality, RED, USE, SLI, SLO, Error Budget, Burn Rate)...",
    "seed": 20261262,
    "svgs": [
        (
            "01_otel_prom_grafana_pipeline.svg",
            "Cloud-Native Observability Pipeline: OpenTelemetry, Prometheus & Grafana LGTM",
            "계측(OTel SDK/W3C) → 수집 파이프라인(Collector) → 시계열/로그/트레이스 저장소(Prom/Mimir/Loki/Tempo) → 통합 시각화",
            [
                ("1. Instrumentation", "OTEL SDK & PROPAGATION", [
                    ("Three Pillars + Profiles", "Metrics · Logs · Traces 통합 상관관계"),
                    ("W3C TraceContext", "traceparent · tracestate · Baggage 전파"),
                    ("SDK vs Zero-Code", "수동 Span/Metric 제어 vs eBPF/Agent 자동화"),
                    ("Semantic Conventions", "service.name · http.request.method 표준화"),
                ]),
                ("2. OTel Collector", "RECEIVER · PROCESSOR · EXPORTER", [
                    ("OTLP Receivers", "gRPC(4317) · HTTP(4318) · Prom/Fluent 수신"),
                    ("Processors Pipeline", "memory_limiter · batch · attributes · k8s"),
                    ("Head vs Tail Sampling", "입구 확률 샘플링 vs 에러/지연 사후 선별"),
                    ("Agent & Gateway Tier", "DaemonSet 수집 + Stateful Tail-Sampling"),
                ]),
                ("3. Storage & Query", "PROMETHEUS · LGTM STACK", [
                    ("Prometheus & PromQL", "Pull Scrape · TSDB · rate/histogram_quantile"),
                    ("Mimir & Thanos", "Remote Write · 장기 객체스토리지 · 글로벌 뷰"),
                    ("Loki & LogQL", "저카디널리티 라벨 인덱스 · 로그→메트릭 추출"),
                    ("Tempo & TraceQL", "인덱스 없는 오브젝트 저장 · Exemplars 연계"),
                ]),
                ("4. Grafana & Alerting", "UNIFIED VISUALIZATION", [
                    ("Grafana Provisioning", "GitOps YAML/Terraform · 동적 Variables"),
                    ("Signal Correlation", "Metric(Exemplar) → TraceID → Loki Logs"),
                    ("Alertmanager Routing", "Group · Inhibit · Silence · HA Gossip Mesh"),
                    ("Cardinality Control", "metric_relabel_configs · labeldrop 비용 통제"),
                ]),
            ],
        ),
        (
            "02_sre_slo_burnrate_observability.svg",
            "SRE Observability Engineering: RED/USE, SLI/SLO, Burn Rate & Incident Loop",
            "서비스/인프라 계측(RED/USE) → SLI/SLO 오류 예산 설계 → 다중 창 소진율 경보 → MTTD/MTTR 단축 및 Blameless 회고",
            [
                ("1. Signal Methodologies", "RED · USE · GOLDEN SIGNALS", [
                    ("RED Method (Services)", "Rate · Errors · Duration (요청 기반 마이크로서비스)"),
                    ("USE Method (Infra)", "Utilization · Saturation · Errors (CPU/Mem/Disk)"),
                    ("Four Golden Signals", "Latency · Traffic · Errors · Saturation"),
                    ("Whitebox vs Blackbox", "내부 계측(/metrics) vs 외부 프로브(Synthetic)"),
                ]),
                ("2. SLI · SLO · Budget", "RELIABILITY MATHEMATICS", [
                    ("Good / Valid Ratio SLI", "유효 요청 대비 성공/임계 지연 이내 비율"),
                    ("SLO Target & Window", "예: 99.9% (28~30일) → 43.2분 Error Budget"),
                    ("Error Budget Policy", "예산 잔여 시 배포 가속 · 소진 시 동결/안정화"),
                    ("Tail Latency (p95/p99)", "평균 왜곡 배제 · 히스토그램 분위수 SLO"),
                ]),
                ("3. Burn Rate Alerting", "MULTI-WINDOW MULTI-BURN", [
                    ("Burn Rate = Error / (1-SLO)", "1x=30일 소진 · 14.4x=2% 예산 1시간 소진"),
                    ("Fast Burn (14.4x Page)", "5m & 1h 동시 초과 → 즉시 온콜 페이징"),
                    ("Slow Burn (3x/6x Ticket)", "30m & 6h 초과 → 티켓 생성 · 노이즈 억제"),
                    ("Symptom vs Cause Alert", "SLO 증상 경보 우선 · 원인 대시보드 드릴다운"),
                ]),
                ("4. Incident & FinOps", "MTTR · CARDINALITY · RCA", [
                    ("Actionable Runbooks", "Alert Annotation에 런북·대시보드 직접 링크"),
                    ("MTTD / MTTR Correlation", "Exemplar→Trace→Log 점프로 원인 규명 단축"),
                    ("Observability FinOps", "High Cardinality 차단 · Recording Rule 집계"),
                    ("Blameless Postmortem", "개인 문책 배제 · 구조적 재발 방지 액션 추적"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "📡", "D1: OpenTelemetry · 3대 신호", 25, 500, "Domain 1: OpenTelemetry & Three Pillars of Observability (25%)", [
            ("관측성 3대 신호(Traces · Metrics · Logs) 및 통합 상관관계", [
                {
                    "name": "분산 트레이싱(Distributed Tracing) — 요청 경로 및 병목 구간 추적",
                    "option": "마이크로서비스 간 비동기·동기 호출의 종단 간 인과관계(TraceID·ParentSpanID)와 구간별 소요 시간(Span Duration)을 기록하는 Distributed Tracing을 적용한다",
                    "best_for": "여러 서비스와 메시지 큐를 거치는 단일 트랜잭션의 레이턴시 병목 서비스와 연쇄 실패 지점을 정밀 규명",
                    "constraint": "모든 서비스 경계(HTTP/gRPC 헤더 및 Kafka 메시지 헤더)에서 Trace Context 전파가 끊기지 않아야 함",
                    "limit": "전체 시스템의 시계열 추세 집계나 대용량 장기 용량 계획에는 트래픽 비용이 커 메트릭을 대체할 수 없음",
                    "diff": "메트릭(집계 추세)·로그(이산 이벤트)와 달리 분산 트레이싱은 단일 요청의 서비스 간 인과 트리(Span DAG)를 재구성합니다.",
                },
                {
                    "name": "시계열 메트릭(Metrics) — 저비용 집계 모니터링 및 SLO/경보 기준",
                    "option": "일정 주기로 수치 값을 카운터·게이지·히스토그램 형태로 집계해 시계열(TSDB)에 저장하고 대시보드, 오토스케일링, SLO 경보의 기준으로 삼는다",
                    "best_for": "수개월 단위 추세 분석, p99 지연 계산, 저비용 고신뢰 실시간 알림(Alerting) 트리거",
                    "constraint": "user_id나 request_id 같은 무한 카디널리티 값을 라벨로 넣지 않도록 엄격히 통제해야 함",
                    "limit": "개별 요청의 상세 페이로드나 특정 사용자 1명이 겪은 정확한 실행 분기 경로는 집계 특성상 복원할 수 없음",
                    "diff": "트레이스·로그 대비 저장·질의 비용이 가장 낮고 수학적 집계(rate, quantile)가 가능해 실시간 경보와 SLO 계산의 1차 신호로 쓰입니다.",
                },
                {
                    "name": "구조화 로그(Structured Logs) & Trace-Log Correlation",
                    "option": "JSON 기반 구조화 로그에 OpenTelemetry의 trace_id, span_id, service.name을 자동 주입해 로그 검색과 분산 트레이스 조회를 1클릭으로 상호 연계한다",
                    "best_for": "예외 스택 트레이스, 비즈니스 검증 실패 사유, 감사 증적 등 풍부한 문맥 진단",
                    "constraint": "PII/비밀키 마스킹과 로그 레벨(INFO/WARN/ERROR) 동적 제어 및 보존 정책을 병행해야 함",
                    "limit": "초당 수백만 건의 비정형 텍스트 로그를 그대로 수집·인덱싱하면 스토리지 및 검색 비용이 폭증함",
                    "diff": "단순 평문 로그와 달리 OTel TraceContext 필드를 결합해 메트릭/트레이스에서 곧바로 원인 로그로 점프할 수 있게 합니다.",
                },
                {
                    "name": "신호 간 상관관계 통합(Metrics + Exemplars + Traces + Logs)",
                    "option": "Prometheus 히스토그램 버킷에 대표 TraceID를 붙이는 Exemplar를 활성화하고, Grafana에서 메트릭 이상 급등 포인트 → 해당 Trace → 동일 TraceID 로그로 즉시 드릴다운한다",
                    "best_for": "대규모 장애 시 MTTR(평균 복구 시간)을 최소화하는 3대 신호 통합 디버깅 워크플로우 구축",
                    "constraint": "애플리케이션 계측 라이브러리와 Collector·Prometheus(enable-feature=exemplar-storage)·Tempo·Loki가 모두 OTel 규격을 공유해야 함",
                    "limit": "메트릭·로그·트레이스 벤더와 라벨 이름(service vs service.name)이 제각각이면 장애 시 수동 타임스탬프 대조에 시간을 허비함",
                    "diff": "3대 신호를 별도 사일로 도구로 두는 대신 Exemplar와 공통 리소스 속성으로 연결하는 클라우드 네이티브 관측성 정석입니다.",
                },
            ]),
            ("Context Propagation, SDK 계측 & Semantic Conventions", [
                {
                    "name": "W3C Trace Context (traceparent · tracestate) 표준 전파",
                    "option": "이종 언어·프레임워크 및 외부 게이트웨이 간 분산 추적이 끊기지 않도록 HTTP 헤더에 W3C 표준 `traceparent`(버전-TraceID-ParentSpanID-Flags)와 `tracestate`를 사용한다",
                    "best_for": "Go·Java·Python·Node.js·Envoy 프록시가 혼재된 폴리글랏 환경에서 벤더 중립적인 단일 Trace ID 유지",
                    "constraint": "리버스 프록시, API Gateway, 비동기 메시지 브로커(Kafka/SQS)가 해당 헤더를 드롭하지 않고 전달해야 함",
                    "limit": "B3(Zipkin)나 Jaeger 독점 헤더만 혼용하면 경계 서비스에서 Trace가 여러 개로 단절(Orphan Span)됨",
                    "diff": "OpenTelemetry의 기본 전파 표준인 W3C TraceContext는 레거시 B3 헤더 대비 벤더 중립성과 상호운용성을 보장합니다.",
                },
                {
                    "name": "OpenTelemetry Baggage — 크로스 서비스 업무 컨텍스트 전파",
                    "option": "TraceID 외에도 `tenant.id`, `canary.cohort`, `request.region` 같은 키-값 메타데이터를 요청 경로 전체의 하위 서비스로 전달하기 위해 W3C Baggage API를 사용한다",
                    "best_for": "중간 서비스를 거쳐 호출되는 최하위 DB/캐시 스팬에서도 테넌트별 비용·지연 분배나 카나리 라우팅 속성을 기록",
                    "constraint": "Baggage는 모든 네트워크 홉의 헤더에 실려 전송되므로 민감 정보(PII)와 대용량 값을 넣지 않도록 크기를 엄격히 제한해야 함",
                    "limit": "Baggage에 넣은 키는 SpanProcessor로 명시적 복사하지 않으면 스팬 속성이나 메트릭 라벨로 자동 저장되지 않으며 네트워크 오버헤드를 유발함",
                    "diff": "TraceContext가 추적 식별자(ID/Flags)만 전파하는 반면, Baggage는 애플리케이션 레벨의 사용자 정의 Key-Value 컨텍스트를 홉 간 전파합니다.",
                },
                {
                    "name": "Zero-Code Auto-Instrumentation vs 수동 OTel SDK 계측",
                    "option": "HTTP/gRPC/DB 드라이버 계측은 언어별 OTel Agent 또는 Kubernetes OpenTelemetry Operator의 Auto-Instrumentation으로 신속히 확보하고, 핵심 비즈니스 스팬·커스텀 메트릭·도메인 속성만 수동 SDK API로 보강한다",
                    "best_for": "수십 개 마이크로서비스에 최소 공수로 표준 텔레메트리를 일괄 적용하면서도 핵심 결제/주문 단계의 도메인 가시성을 확보",
                    "constraint": "OTel API(추상 인터페이스)에만 의존하고 구체 SDK 구현체 초기화는 엔트리포인트나 Collector 연동부로 분리해야 라이브러리 결합을 막음",
                    "limit": "자동 계측에만 의존하면 결제 금액, 장바구니 상태, 내부 알고리즘 분기 같은 비즈니스 핵심 컨텍스트가 전혀 기록되지 않음",
                    "diff": "Zero-Code 자동 계측(범용 인프라/프레임워크 레이어)과 Manual SDK 계측(비즈니스 도메인 스팬/메트릭)의 역할 분담을 판별합니다.",
                },
                {
                    "name": "OpenTelemetry Semantic Conventions (OTel SemConv)",
                    "option": "`service.name`, `service.version`, `deployment.environment.name`, `http.request.method`, `db.system` 등 OTel 공식 Semantic Conventions 속성명을 전사 표준으로 강제한다",
                    "best_for": "팀마다 다른 속성명(`svc`, `app_name`, `serviceName`) 때문에 대시보드·경보·TraceQL이 깨지는 현상 방지",
                    "constraint": "Collector의 `transform` 프로세서나 CI 스키마 린터(Weaver)로 구버전/비표준 속성을 정규화해야 함",
                    "limit": "팀별로 임의의 커스텀 키 이름을 남발하면 Grafana 서비스 맵과 공통 SLO 템플릿 대시보드가 동작하지 않음",
                    "diff": "단순 OTLP 포맷 채택을 넘어 리소스·스팬·메트릭 속성 키와 값의 의미를 전사적으로 통일하는 OTel 표준 규약입니다.",
                },
            ]),
            ("OpenTelemetry Collector 아키텍처 & 배포 토폴로지", [
                {
                    "name": "OTel Collector 파이프라인 (Receivers → Processors → Exporters)",
                    "option": "애플리케이션에서 OTLP(gRPC 4317 / HTTP 4318)로 송신한 데이터를 Collector의 `receivers`로 받아 `processors`(필터링·배치·PII 마스킹·리소스 보강)를 거친 뒤 `exporters`로 Prometheus/Loki/Tempo에 동시 라우팅한다",
                    "best_for": "백엔드 관측성 벤더가 교체되더라도 애플리케이션 코드 재배포 없이 Collector YAML 설정만 변경해 유연하게 대응",
                    "constraint": "파이프라인 구성 시 `connectors`(예: spanmetrics)와 `extensions`(health_check, pprof)의 역할을 구분해 구성해야 함",
                    "limit": "애플리케이션 코드에 특정 SaaS 벤더 전용 Exporter SDK를 직접 박아 넣으면 벤더 종속과 재배포 비용이 발생함",
                    "diff": "OTel Collector의 3단 핵심 컴포넌트(Receivers/Processors/Exporters) 기반 벤더 중립 텔레메트리 게이트웨이 패턴입니다.",
                },
                {
                    "name": "Agent(DaemonSet/Sidecar) + Gateway 2티어 토폴로지",
                    "option": "각 노드(DaemonSet) 또는 파드(Sidecar)의 로컬 Agent Collector가 낮은 지연으로 호스트 메타데이터를 태깅하고, 중앙 Gateway Collector 풀(Deployment/StatefulSet)로 전달해 샘플링·집계·백엔드 전송을 전담한다",
                    "best_for": "애플리케이션 리소스 점유율을 최소화하면서 중앙에서 보안 마스킹·인증 자격증명·Tail Sampling을 일관되게 통제",
                    "constraint": "Agent→Gateway 구간에 OTLP Load Balancing Exporter를 구성해야 동일한 TraceID 스팬이 같은 Gateway로 모임",
                    "limit": "모든 파드가 외부 SaaS 백엔드로 직접 연결하면 API 키가 전 파드에 분산되고 백엔드 연결 수 폭증 및 중앙 샘플링이 불가능해짐",
                    "diff": "단일 계층 직접 전송이나 단일 Collector 대비 대규모 클러스터에서 리소스 격리와 중앙 정책 통제를 동시에 달성하는 표준 토폴로지입니다.",
                },
                {
                    "name": "k8sattributes & resourcedetection Processor — 인프라 문맥 보강",
                    "option": "Collector 파이프라인에 `resourcedetection`(클라우드 리전/AZ/인스턴스ID)과 `k8sattributes`(Pod/Namespace/Deployment/Node 라벨) 프로세서를 배치해 앱 코드 수정 없이 인프라 메타데이터를 자동 부착한다",
                    "best_for": "장애 발생 시 특정 가용 영역(AZ), 노드, 또는 쿠버네티스 네임스페이스 단위 격리 원인을 즉시 파악",
                    "constraint": "`k8sattributes` 프로세서가 동작하려면 Collector ServiceAccount에 Kubernetes API Watch 권한(RBAC)과 노드 로컬 캐시 메모리 제한이 필요함",
                    "limit": "앱 환경변수에 수동으로 파드·노드 정보를 하드코딩하면 오토스케일링·노드 이관 시 유지보수가 불가능함",
                    "diff": "애플리케이션이 알기 어려운 클라우드·쿠버네티스 계층 메타데이터를 Collector 단계에서 선언적으로 주입하는 메커니즘입니다.",
                },
                {
                    "name": "OTel Collector Connectors (spanmetrics · servicegraph)",
                    "option": "수집된 트레이스 스팬 스트림을 Collector 내부의 `spanmetrics` 커넥터를 통해 RED 메트릭(호출 수, 에러 수, 지연 히스토그램)으로 변환해 메트릭 파이프라인으로 내보낸다",
                    "best_for": "트레이스 데이터는 일부 샘플링해 버리더라도, 100% 전체 스팬에서 정확한 서비스별 RED 메트릭과 서비스 의존성 그래프를 산출",
                    "constraint": "커넥터는 한 파이프라인의 Exporter이자 다른 파이프라인의 Receiver로 동작하므로, Tail Sampling 이전에 배치해야 왜곡 없는 RED 메트릭을 얻음",
                    "limit": "Tail Sampling 이후 단계에서 스팬 메트릭을 생성하면 드롭된 정상 요청이 빠져 에러율과 요청 수(Rate)가 실제와 다르게 왜곡됨",
                    "diff": "단순 변환 프로세서와 달리 서로 다른 신호 파이프라인(Traces → Metrics)을 내부에서 연결하는 OTel Collector Connector의 고유 기능입니다.",
                },
            ]),
            ("샘플링 전략(Head vs Tail) & 파이프라인 안정성", [
                {
                    "name": "Head-Based Sampling (ParentBased / TraceIdRatioBased)",
                    "option": "트레이스가 시작되는 최앞단(Ingress/Root Span)에서 TraceID 해시 기반으로 고정 비율(예: 5%)만 샘플링 여부를 결정하고 `sampled` 플래그를 하위 서비스로 전파한다",
                    "best_for": "중앙 상태 저장이나 추가 메모리 버퍼링 없이 초고트래픽 환경의 계측·네트워크 대역폭을 선형으로 절감",
                    "constraint": "모든 SDK가 `ParentBased` 샘플러를 사용해야 부모 결정이 자식 스팬까지 일관되게 유지되어 불완전한 트레이스를 막음",
                    "limit": "요청이 끝날 때까지 에러 발생 여부나 5초 이상 지연을 알 수 없으므로 희귀한 장애 트레이스의 95%를 놓칠 수 있음",
                    "diff": "구현이 극도로 가볍고 stateless하지만, 에러·고지연 이벤트를 선별 보존할 수 없는 진입점(Head) 샘플링의 특성을 구분합니다.",
                },
                {
                    "name": "Tail-Based Sampling (`tail_sampling` Processor + TraceID 라우팅)",
                    "option": "요청의 모든 스팬이 종료될 때까지 Gateway Collector 메모리 버퍼에 잠시 대기시킨 뒤, `status_code=ERROR`, `latency > 2s`, 특정 VIP 테넌트 트레이스는 100% 저장하고 정상·저지연 트레이스만 1% 확률로 축소 저장한다",
                    "best_for": "스토리지 비용을 대폭 절감하면서도 장애·성능 저하 트레이스는 단 하나도 놓치지 않고 전수 확보",
                    "constraint": "동일 TraceID의 모든 스팬이 같은 Collector 인스턴스에 도착해야 하므로 앞단에 `loadbalancing` Exporter(routing_key: traceID) 배치와 충분한 메모리 버퍼가 필수임",
                    "limit": "단순 Round-Robin 로드밸런서 뒤에 여러 Gateway를 두면 동일 TraceID 스팬이 흩어져 부분 트레이스가 훼손되고, 수집 비용(Ingress) 자체는 줄지 않음",
                    "diff": "Head Sampling의 맹점(장애 트레이스 유실)을 해결하지만 TraceID 일관 해싱과 버퍼 메모리(decision_wait) 아키텍처가 필수인 사후 샘플링입니다.",
                },
                {
                    "name": "memory_limiter & batch Processor — Collector OOM 방지 및 처리량 최적화",
                    "option": "모든 Collector 파이프라인의 첫 번째 프로세서로 `memory_limiter`를 배치해 급증 트래픽 시 OOM Kill을 방지하고, 마지막에 `batch` 프로세서를 두어 다수 스팬/메트릭을 압축 벌크 전송한다",
                    "best_for": "트래픽 스파이크 시 Collector 프로세스 크래시로 인한 전체 관측 공백을 막고 네트워크 Syscall/CPU 오버헤드 절감",
                    "constraint": "프로세서 실행 순서는 YAML `processors` 배열 순서대로 적용되므로 `memory_limiter`가 항상 맨 앞, `batch`가 뒷단에 위치해야 함",
                    "limit": "`batch` 프로세서를 `memory_limiter`보다 앞에 두거나 `memory_limiter`를 누락하면 백엔드 장애 시 메모리 누적으로 Collector가 즉시 OOM 재시작 루프에 빠짐",
                    "diff": "OTel Collector 프로덕션 운영에서 필수적인 프로세서 배치 순서(`memory_limiter` 선행 → 변환/샘플링 → `batch` 후행)를 검증합니다.",
                },
                {
                    "name": "sending_queue + persistent_storage — 백엔드 장애 시 텔레메트리 유실 방지",
                    "option": "Exporter의 `retry_on_failure`와 디스크 기반 `file_storage` 확장을 연동한 `sending_queue`를 활성화해 대상 스토리지(Tempo/Mimir/Loki) 일시 장애 시에도 데이터를 디스크에 버퍼링했다가 복구 후 재전송한다",
                    "best_for": "네트워크 단절, 백엔드 업그레이드, 일시적 429 Rate Limit 상황에서 중요 감사·장애 추적 데이터 유실 차단",
                    "constraint": "디스크 볼륨 용량 상한과 TTL을 설정하지 않으면 장기 장애 시 노드의 로컬 디스크가 가득 차 앱 파드까지 영향을 줄 수 있음",
                    "limit": "기본 인메모리 큐만 사용하면 Collector 재시작이나 파드 퇴거 시 대기 중이던 텔레메트리가 전부 소실됨",
                    "diff": "일시적 다운스트림 장애에서 관측성 파이프라인의 내구성(Durability)을 확보하는 Persistent Queue 설계를 구분합니다.",
                },
            ]),
        ]),
        ("domain2", "🔥", "D2: Prometheus · PromQL · Alertmanager", 25, 500, "Domain 2: Prometheus, PromQL & Alertmanager (25%)", [
            ("Pull 아키텍처, Service Discovery & TSDB 내부 구조", [
                {
                    "name": "Pull 기반 Scrape 모델 & Kubernetes Service Discovery",
                    "option": "Prometheus 서버가 Kubernetes API(`kubernetes_sd_configs` role: pod/endpoints/service)를 통해 타깃 목록을 동적으로 발견하고 주기적으로 `/metrics` HTTP 엔드포인트를 Pull(Scrape)한다",
                    "best_for": "오토스케일링으로 파드 IP가 수시로 생성·소멸되는 클라우드 네이티브 환경에서 중앙 설정 수정 없이 자동 수집 및 `up` 헬스체크 동시 수행",
                    "constraint": "방화벽/NAT 뒤에 있어 인바운드 스크래핑이 불가능하거나 단명(Short-lived) 배치 잡인 경우 별도 패턴(Pushgateway/Remote Write)이 필요함",
                    "limit": "클러스터 파드 목록을 정적 `static_configs` IP로 관리하면 파드 재스케줄링 즉시 메트릭 수집이 끊김",
                    "diff": "타깃이 능동 전송하는 Push 모델과 달리 Prometheus가 타깃 상태를 직접 능동 확인(`up == 1`)하고 동적 SD·Relabeling으로 제어하는 Pull 모델의 핵심입니다.",
                },
                {
                    "name": "Pushgateway vs OTLP Receiver / Remote Write — 단명 배치 & Push 예외 처리",
                    "option": "크론잡(CronJob)처럼 스크래핑 주기보다 짧게 종료되는 배치 작업의 최종 실행 메트릭만 `Pushgateway`에 푸시해 Prometheus가 긁어가도록 하고, 스트리밍·고규모 푸시는 Pushgateway 대신 OTLP/Remote Write Receiver를 사용한다",
                    "best_for": "5초 만에 종료되는 야간 백업·정산 배치 작업의 성공 여부와 마지막 처리 건수 보존",
                    "constraint": "Pushgateway는 메트릭을 자동 만료하지 않으므로 작업 실패 후 옛날 성공 메트릭이 영구 잔존(Stale)하지 않도록 삭제 API나 타임스탬프 비교가 필수임",
                    "limit": "일반 마이크로서비스 메트릭까지 Pushgateway에 밀어 넣으면 단일 병목(SPOF)이 되고 인스턴스별 `up` 헬스체크 기능을 완전히 상실함",
                    "diff": "Prometheus 생태계에서 흔히 오용되는 Pushgateway의 정확한 적용 경계(단명 서비스 레벨 배치 잡 전용)와 함정을 구분합니다.",
                },
                {
                    "name": "Relabeling (`relabel_configs` vs `metric_relabel_configs`)",
                    "option": "스크래핑 전 타깃 필터링·메타라벨(`__meta_kubernetes_*`) 변환에는 `relabel_configs`를 사용하고, 스크래핑 후 시계열 저장 전 고비용/고카디널리티 메트릭·라벨 드롭에는 `metric_relabel_configs`를 사용한다",
                    "best_for": "특정 어노테이션(`prometheus.io/scrape: true`)이 붙은 파드만 선별 수집하고, 불필요한 고카디널리티 Go 런타임/히스토그램 버킷 메트릭이 TSDB에 저장되기 전 차단",
                    "constraint": "`__`로 시작하는 메타 라벨은 스크래핑 후 자동 제거되므로 유지하려는 라벨은 `relabel_configs`에서 정규 라벨명으로 복사해야 함",
                    "limit": "`relabel_configs` 단계에서는 개별 메트릭 이름(`__name__`)이나 시계열 라벨을 볼 수 없으므로 메트릭 단위 필터링이 작동하지 않음",
                    "diff": "수집 대상 제어(Pre-scrape `relabel_configs`)와 저장 시계열 제어(Post-scrape `metric_relabel_configs`)의 실행 시점과 용도를 정확히 구분합니다.",
                },
                {
                    "name": "Prometheus TSDB 구조 (Head Block · WAL · Compaction)",
                    "option": "수집된 샘플은 메모리 내 Head Block과 디스크 WAL(Write-Ahead Log)에 동시 기록된 뒤 2시간 단위로 불변 블록(Chunk + Index + Tombstones)으로 플러시·압축(Compaction)된다",
                    "best_for": "밀리초 단위 빠른 최근 데이터 질의 성능과 갑작스러운 프로세스 재시작 시 WAL 재생을 통한 데이터 복구 보장",
                    "constraint": "Prometheus 로컬 TSDB는 단일 노드 디스크에 묶이므로 장기 보존(수년)이나 글로벌 멀티 클러스터 조인은 Remote Write + Mimir/Thanos에 위임해야 함",
                    "limit": "로컬 Prometheus의 `--storage.tsdb.retention.time`을 무작정 수년으로 늘리면 재시작 시 WAL/인덱스 로딩 지연과 디스크 I/O 병목이 발생함",
                    "diff": "Prometheus 내장 TSDB의 2시간 불변 블록 및 WAL 영속화 메커니즘과 로컬 스토리지의 확장 한계를 이해합니다.",
                },
            ]),
            ("Prometheus 4대 메트릭 타입 & 계측 설계", [
                {
                    "name": "Counter — 누적 단조 증가 값 & `rate()` 기반 처리량/에러율",
                    "option": "HTTP 총 요청 수(`http_requests_total`), 완료 작업 수, 에러 총합처럼 오직 증가만 하거나 프로세스 재시작 시 0으로 초기화되는 누적 값은 `Counter`로 계측한다",
                    "best_for": "초당 요청률(RPS), 에러율 계산 및 재시작으로 인한 카운터 리셋(Counter Reset)을 안전하게 보정해야 하는 지표",
                    "constraint": "Counter의 원시 누적값 그래프를 직접 그리지 말고 반드시 `rate()`, `irate()`, `increase()` 함수를 감싸 변화율을 산출해야 함",
                    "limit": "현재 활성 연결 수나 메모리 사용량처럼 오르내리는 값을 Counter로 두거나, Counter에 `rate()` 없이 비교하면 파드 재시작 시 값이 0으로 떨어져 경보가 오작동함",
                    "diff": "단조 증가 특성과 `rate()`의 자동 리셋 보정 메커니즘을 통해 Gauge와 명확히 구분되는 Counter의 활용 원칙을 검증합니다.",
                },
                {
                    "name": "Gauge — 현재 시점 스냅샷 값 (증감 모두 가능)",
                    "option": "현재 메모리 사용량, 활성 고루틴/스레드 수, 큐 대기 길이, 디스크 여유 공간, 현재 온도처럼 시점에 따라 오르내리는 순간 상태 값은 `Gauge`로 계측한다",
                    "best_for": "자원 포화도(Saturation) 측정, 동시 접속자 수 모니터링, `avg_over_time()`/`max_over_time()` 기반 용량 평가",
                    "constraint": "Gauge에 `rate()`를 적용하면 음수 또는 왜곡된 변화율(실제로는 `deriv()`/`delta()` 사용)이 나오며, 스크래핑 주기 사이의 순간 스파이크는 포착되지 않을 수 있음",
                    "limit": "요청 수를 Gauge로 매 요청마다 1로 덮어쓰거나 리셋하면 스크래핑 간격 사이에 발생한 수많은 요청 유실이 발생함",
                    "diff": "스크랩 시점의 순간 상태(Gauge) vs 누적 횟수(Counter)의 계측 선택 오류를 판별합니다.",
                },
                {
                    "name": "Histogram (Classic Buckets & Native Histograms) — 서버 측 분위수 집계",
                    "option": "요청 지연 시간이나 페이로드 크기 분포를 사전 정의된 `le` 버킷 누적 카운터(`_bucket`, `_sum`, `_count`) 또는 Native Histogram으로 기록해 쿼리 시점에 `histogram_quantile()`로 여러 파드 합산 p95/p99를 계산한다",
                    "best_for": "다수의 마이크로서비스 파드/인스턴스 전체에 걸친 전역 p95/p99 레이턴시 SLO 계산",
                    "constraint": "버킷 경계(`le`)를 실제 지연 분포와 동떨어지게 잡으면 보간 오차가 커지고, 버킷을 너무 많이 늘리면 시계열 카디널리티가 버킷 수×인스턴스 수만큼 증가함(Native Histogram으로 완화 가능)",
                    "limit": "인스턴스마다 개별적으로 계산된 Summary 분위수(`0.99`)를 여러 파드 평균(`avg`)내면 통계적으로 완전히 잘못된 값이 나옴",
                    "diff": "여러 파드에 걸쳐 수학적으로 합산(Aggregatable) 가능한 Histogram vs 합산 불가능한 Summary의 결정적 차이를 묻는 시험 최다 빈출 영역입니다.",
                },
                {
                    "name": "Summary — 클라이언트 측 사전 계산 분위수 (비집계성 한계)",
                    "option": "클라이언트 애플리케이션 메모리 내에서 슬라이딩 윈도우 기반으로 정확한 분위수(p50, p90, p99)를 직접 계산해 노출하는 `Summary`는 단일 인스턴스 정밀 측정이 필요할 때만 제한적으로 사용한다",
                    "best_for": "다수 인스턴스 합산이 불필요한 단일 모놀리식 엔드포인트의 정확한 지연 백분위수 관찰",
                    "constraint": "수평 확장(Scale-out)되는 쿠버네티스 Deployment 환경에서는 파드 간 분위수를 합산할 수 없어 서비스 전체 SLO 측정에 사용할 수 없음",
                    "limit": "Summary로 노출된 p99 메트릭을 `avg()`나 `sum()`으로 묶어 전사 API SLA 대시보드를 만들면 통계적 오류가 발생함",
                    "diff": "사전 버킷 설정 없이 정밀하지만 합산이 불가능한 Summary와, 서버 측 PromQL `sum by (le)` 합산이 가능한 Histogram의 트레이드오프를 판별합니다.",
                },
            ]),
            ("PromQL 핵심 함수, 집계 연산 & Recording Rules", [
                {
                    "name": "`rate()` vs `irate()` vs `increase()` — 범위 벡터 변화율 선택",
                    "option": "장기 추세·알림·대시보드 평균 RPS에는 지정 윈도우 전체를 안정적으로 계산하는 `rate(m[5m])`를 사용하고, 고해상도 실시간 스파이크 탐색에만 마지막 두 데이터 포인트 간 순간 기울기인 `irate(m[5m])`를 사용한다",
                    "best_for": "`rate()` 기반 안정적 경보/SLO 계산 vs `irate()` 기반 초단기 마이크로버스트 시각화",
                    "constraint": "범위 벡터 윈도우(`5m`)는 최소 스크래핑 주기(`scrape_interval`)의 4배 이상으로 잡아야 데이터 포인트 부족으로 인한 `NaN` 공백을 피할 수 있음",
                    "limit": "Alerting Rule에 `irate()`를 쓰면 마지막 두 샘플의 일시적 노이즈 때문에 경보가 깜빡거리고(Flapping), 중간 샘플 스파이크가 다음 스크랩 시 완전히 무시됨",
                    "diff": "평균적 안정성(`rate`) vs 순간 변동성(`irate`) vs 구간 총합(`increase`)의 수학적 동작 차이와 경보 오용 함정을 구분합니다.",
                },
                {
                    "name": "`histogram_quantile()` 집계 패턴 (`sum by (le)` 필수)",
                    "option": "`histogram_quantile(0.99, sum by (le, service) (rate(http_request_duration_seconds_bucket[5m])))`처럼 먼저 `rate()`로 버킷별 초당 증가율을 구한 뒤 반드시 `le` 라벨을 보존해 `sum by (le, ...)`로 합산하고 분위수를 산출한다",
                    "best_for": "다중 파드·다중 가용 영역으로 구성된 서비스 전체의 정확한 p99 지연 시간 산출",
                    "constraint": "`sum()` 시 `le` 라벨을 누락하거나 `sum()`을 먼저 하고 `rate()`를 나중에 적용하면 카운터 리셋 처리가 망가지거나 `histogram_quantile`이 실패함",
                    "limit": "`histogram_quantile`에 `rate()` 없이 원시 `_bucket` 누적값을 넣으면 과거 전체 누적 히스토리가 반영되어 최근 지연 악화를 감지하지 못함",
                    "diff": "PromQL에서 가장 자주 틀리는 연산 순서(`rate` 먼저 → `sum by (le)` → `histogram_quantile`)를 정확히 검증합니다.",
                },
                {
                    "name": "집계 연산자 (`by` vs `without`) & Vector Matching (`on` / `ignoring` / `group_left`)",
                    "option": "다대일(Many-to-One) 메트릭 조인(예: 파드 CPU 사용률 메트릭에 `kube_pod_info`의 메타데이터 라벨 결합) 시 `on(pod, namespace) group_left(node)` 연산을 사용해 카디널리티 충돌 없이 라벨을 병합한다",
                    "best_for": "인프라 메트릭(cAdvisor)과 상태 정보 메트릭(kube-state-metrics)을 PromQL에서 동적으로 조인해 팀·소유자·노드별 비용 리포트 생성",
                    "constraint": "조인 키가 1:1이 아닌 N:1일 때 `group_left` 또는 `group_right`를 명시하지 않으면 `many-to-many matching not allowed` 오류가 발생함",
                    "limit": "단순 라벨 불일치 상태에서 `*`나 `/` 이항 연산을 수행하면 빈 결과(Empty Vector)가 반환되어 경보가 무음 실패함",
                    "diff": "PromQL의 관계형 라벨 매칭(`on`/`ignoring`, `group_left`/`group_right`) 및 `by`/`without` 스코핑 문법을 구분합니다.",
                },
                {
                    "name": "Recording Rules & PromQL Subqueries — 고비용 쿼리 사전 계산",
                    "option": "수천 개 시계열을 스캔하는 `histogram_quantile`이나 대시보드 공통 에러율 수식은 Prometheus `Recording Rules`(예: `job:http_requests:rate5m`)로 주기적 사전 계산해 새 시계열로 저장한다",
                    "best_for": "다수의 사용자가 동시에 여는 핵심 Grafana 대시보드 로딩 속도를 수십 초에서 밀리초로 단축하고 PromQL 타임아웃 방지",
                    "constraint": "Recording Rule 네이밍 컨벤션(`level:metric:operations`)을 준수하고, 미사용 Rule이 TSDB 용량을 낭비하지 않게 정기 감사해야 함",
                    "limit": "Subquery(`[30m:1m]`)를 Recording Rule 없이 고카디널리티 메트릭 대시보드 패널 20개에 직접 걸면 Prometheus 메모리가 고갈됨",
                    "diff": "쿼리 시점 반복 연산(Subquery)의 부하를 줄이고 사전 집계 시계열로 전환하는 Recording Rules의 아키텍처 역할을 판별합니다.",
                },
            ]),
            ("Alertmanager 라우팅, 노이즈 억제 & 고가용성", [
                {
                    "name": "Alerting Rules & `for` 지속 시간(Pending → Firing)",
                    "option": "Alerting Rule에 `for: 5m` 같은 최소 지속 조건을 부여해 일시적 네트워크 글리치나 단일 스크랩 스파이크는 `Pending` 상태로 흡수하고, 실제 지속 장애만 `Firing` 상태로 Alertmanager에 전송한다",
                    "best_for": "새벽 불필요한 오탐 페이징(Alert Fatigue)을 줄이고 유의미한 지속 장애에만 온콜 엔지니어를 호출",
                    "constraint": "임계 응답이 필요한 초고속 Burn Rate(14.4x) 경보는 `for` 대신 Multi-Window(5m + 1h 동시 조건)로 오탐을 걸러 즉시성을 확보함",
                    "limit": "`for: 0m`으로 모든 CPU/메모리 스파이크 경보를 설정하면 오토스케일링 직전 10초 스파이크마다 슬랙/PagerDuty 폭탄이 발생함",
                    "diff": "Prometheus 서버 측 평가 상태(`Inactive` → `Pending` → `Firing`)와 노이즈 제어용 `for` 절의 역할을 구분합니다.",
                },
                {
                    "name": "Alertmanager Grouping (`group_by`, `group_wait`, `group_interval`, `repeat_interval`)",
                    "option": "단일 네트워크 스위치나 DB 장애 시 수백 개 마이크로서비스에서 쏟아지는 경보를 `group_by: [cluster, alertname]`으로 묶고 `group_wait: 30s`로 대기한 뒤 단일 통합 알림으로 발송한다",
                    "best_for": "연쇄 장애(Cascading Failure) 발생 시 온콜 엔지니어가 수백 통의 알림 폭풍 대신 사건 단위 요약 1통을 받도록 보장",
                    "constraint": "`group_by: [...]`에 `instance`나 `pod`를 포함하면 파드별로 알림이 쪼개져 그룹화 효과가 사라짐",
                    "limit": "`repeat_interval`을 지나치게 짧게 잡거나 `group_wait`를 0s로 두면 동일 장애 알림이 초 단위로 쪼개져 상황 인지를 마비시킴",
                    "diff": "Alertmanager의 4대 타이밍/그룹 파라미터(`group_by`, `group_wait`, `group_interval`, `repeat_interval`)의 정확한 상호작용을 검증합니다.",
                },
                {
                    "name": "Inhibition(억제) vs Silences(음소거) — 의존성 장애와 계획 작업 분리",
                    "option": "상위 `severity=critical` 또는 클러스터 다운 경보가 발화 중일 때 동일 `cluster/service`의 하위 `warning` 경보를 자동 억제하는 `inhibit_rules`를 상시 구성하고, 계획된 유지보수 윈도우 동안만 API/UI로 `Silence`를 등록한다",
                    "best_for": "근본 원인 경보(노드 다운) 아래 파묻히는 수십 개 파생 증상 경보 자동 제거 + 예정된 패치 작업 중 일시 음소거",
                    "constraint": "`Silence`는 반드시 만료 시각(`endsAt`)과 작성자/사유를 명시해야 하며 영구 음소거로 방치하면 안 됨",
                    "limit": "근본 장애의 파생 경보를 매번 수동 Silence로 끄거나, 반대로 영구 억제 규칙으로 실제 유지보수 중 알람을 대체하려 하면 운영 사고를 놓침",
                    "diff": "규칙 기반 동적 상하위 억제(`inhibit_rules`) vs 시간 한정 수동/API 음소거(`Silences`)의 정확한 용도 구분을 확인합니다.",
                },
                {
                    "name": "Alertmanager High Availability (HA Gossip Mesh) & Routing Tree",
                    "option": "Alertmanager를 최소 2~3개 이상의 클러스터(`--cluster.peer`)로 구성해 Gossip 프로토콜로 Silence 및 알림 전송 상태를 동기화하고, Prometheus에는 모든 Alertmanager 인스턴스 주소를 `alerting.alertmanagers`에 나열한다",
                    "best_for": "단일 Alertmanager 장애 시에도 경보 누락이나 중복 알림 발송 없이 PagerDuty/Slack 라우팅 트리 보장",
                    "constraint": "Prometheus 앞단에 로드밸런서를 두어 단일 Alertmanager에만 보내는 대신, Prometheus가 모든 피어에 동시 전송해야 Alertmanager가 자체 중복 제거(Deduplication)를 수행함",
                    "limit": "Gossip 클러스터링 없이 Alertmanager 2대를 독립 실행하면 모든 알림이 2배로 중복 발송됨",
                    "diff": "Prometheus-Alertmanager 간 다중 전송 + Alertmanager 내부 Gossip 상태 동기화라는 특유의 HA 아키텍처를 판별합니다.",
                },
            ]),
        ]),
        ("domain3", "📈", "D3: Grafana · Loki · Tempo · Mimir", 25, 500, "Domain 3: Grafana LGTM Stack (Loki, Tempo, Mimir/Thanos) (25%)", [
            ("Grafana 대시보드 설계, 템플릿 변수 & GitOps Provisioning", [
                {
                    "name": "Grafana Template Variables & Chained Dynamic Filters",
                    "option": "`$cluster`, `$namespace`, `$service` 같은 쿼리 기반 Template Variable을 계층적으로 연결(Chained Variables)해 단일 표준 대시보드로 수백 개 마이크로서비스와 멀티 클러스터를 동적 탐색한다",
                    "best_for": "서비스·환경마다 동일한 패널을 수십 개 대시보드로 복제하는 유지보수 지옥을 제거",
                    "constraint": "변수 쿼리에 고비용 정규식이나 `All` 선택 시 수천 개 시계열을 한 번에 그리면 브라우저·백엔드 타임아웃이 발생하므로 `max_data_points`와 반복(Repeat) 제한을 둬야 함",
                    "limit": "대시보드 JSON에 특정 클러스터/파드 이름을 하드코딩하면 신규 환경 추가 시마다 대시보드를 수동 복사·수정해야 함",
                    "diff": "대시보드 재사용성과 드릴다운 UX를 결정하는 계층형 Template Variable 설계 원칙을 검증합니다.",
                },
                {
                    "name": "Grafana Provisioning (GitOps YAML / Terraform / Grizzly)",
                    "option": "Data Source, Alerting Rules, Folder/RBAC, Dashboard JSON을 수동 UI 클릭 대신 `/etc/grafana/provisioning/` YAML 또는 Terraform/Grizzly 코드로 선언해 Git PR 리뷰와 CI 배포로 관리한다",
                    "best_for": "DR 복구 시 Grafana 서버를 재구축해도 모든 데이터소스·대시보드·알림 규칙을 1분 내에 동일하게 재현",
                    "constraint": "Provisioned 대시보드는 기본적으로 UI에서 직접 저장 수정이 잠기므로(또는 Git 덮어쓰기) 변경 흐름을 GitOps 단일 진실 원천(SSOT)으로 통제해야 함",
                    "limit": "운영 Grafana 컨테이너 로컬 SQLite/UI 편집에만 의존하면 실수 삭제나 클러스터 마이그레이션 시 대시보드가 전부 소실됨",
                    "diff": "수동 ClickOps 대시보드 관리의 취약점을 해결하는 Grafana 선언적 Provisioning(Observability-as-Code) 아키텍처입니다.",
                },
                {
                    "name": "Grafana Transformations & Multi-Datasource Correlation",
                    "option": "서버 측 백엔드가 지원하지 않는 이종 데이터소스 간 조인(예: Prometheus 비용 메트릭 + SQL 팀 테이블)이나 컬럼 연산, Top-N 정렬은 Grafana Panel의 `Transformations`(Join by field, Organize fields, Reduce)로 처리한다",
                    "best_for": "백엔드 쿼리 언어 변경 없이 서로 다른 데이터소스(Mimir + PostgreSQL/Loki)의 지표를 단일 테이블·Stat 패널에 통합 표현",
                    "constraint": "Transformations는 Grafana 브라우저/백엔드 메모리에서 실행되므로 수십만 행 원시 데이터를 가져오기 전 데이터소스 쿼리에서 먼저 필터링/집계해야 함",
                    "limit": "수백만 건의 원시 로그를 변환기(Transformation)로 브라우저에 불러와 집계하려 하면 프론트엔드 브라우저 탭이 멈춤",
                    "diff": "데이터소스 자체 쿼리(PromQL/LogQL)로 처리할 영역과 Grafana Panel Transformation을 쓸 경계를 구분합니다.",
                },
                {
                    "name": "Grafana Unified Alerting & Data Source RBAC",
                    "option": "Prometheus/Mimir/Loki/Tempo를 아우르는 Grafana Unified Alerting으로 멀티 데이터소스 조건·표현식(Math/Reduce) 알림을 구성하고, Organization/Team RBAC 및 Data Source 권한으로 테넌트별 데이터 격리를 강제한다",
                    "best_for": "단일 Prometheus를 넘어 로그 에러 급증과 비즈니스 DB 임계치 조건을 결합한 복합 알림 및 부서별 열람 통제",
                    "constraint": "고규모 미션 크리티컬 인프라 코어 경보는 Grafana 단일 의존보다 Mimir Ruler/Prometheus Alerting + Alertmanager HA와 역할 분담하는 것이 안정적임",
                    "limit": "모든 사용자에게 Viewer 대신 Admin 권한과 공용 데이터소스를 부여하면 민감 비즈니스 로그와 쿼리 남용을 통제할 수 없음",
                    "diff": "Grafana 통합 알림 엔진과 엔터프라이즈 권한 격리 모델의 적용 기준을 판별합니다.",
                },
            ]),
            ("Grafana Loki & LogQL 아키텍처 (Index-Light Logging)", [
                {
                    "name": "Loki Index-Light 아키텍처 — 저카디널리티 Stream Labels + Object Storage Chunks",
                    "option": "전체 로그 본문을 역인덱싱(Full-text Inverted Index)하는 대신 `cluster`, `namespace`, `app`, `env` 같은 소수의 저카디널리티 스트림 라벨만 인덱싱하고 압축된 로그 청크는 S3/GCS 객체 스토리지에 저장한다",
                    "best_for": "대규모 클러스터에서 Elasticsearch/OpenSearch 대비 저장·메모리·운영 비용을 수분의 1로 절감하면서 Prometheus와 동일한 라벨 체계 공유",
                    "constraint": "요청 ID, IP 주소, TraceID처럼 고유 값이 무한히 많은 필드를 절대 Loki Stream Label로 승격시키지 말아야 함",
                    "limit": "Loki에서 `user_id`나 `trace_id`를 스트림 라벨로 지정하면 인덱스 샤드와 청크가 수억 개로 쪼개져(Tiny Chunks) 인제스터 OOM 및 검색 마비가 발생함",
                    "diff": "Elasticsearch의 전체 텍스트 인덱싱과 대조되는 Loki의 'Like Prometheus, but for logs' 설계 철학과 핵심 제약을 검증합니다.",
                },
                {
                    "name": "Structured Metadata & Bloom Filters — 고카디널리티 검색의 현대적 해법",
                    "option": "`trace_id`, `user_id`, `request_id` 같은 고카디널리티 키-값은 스트림 라벨 대신 Loki의 **Structured Metadata**로 부착해 인덱스 팽창 없이 첨부하고, 필요 시 Bloom Filters로 해당 청크만 고속 스킵 스캔한다",
                    "best_for": "스트림 카디널리티 폭발을 피하면서도 특정 `trace_id`나 `pod_uid` 로그를 빠르게 필터링",
                    "constraint": "Structured Metadata 필터링(`| trace_id='abc'`)은 여전히 스트림 라벨 셀렉터(`{app='checkout'}`) 범위 안에서 스캔하므로 최소한의 스트림 셀렉터 지정이 필요함",
                    "limit": "고카디널리티 필드를 검색하기 위해 무작정 라벨(`__label__`)로 올리거나 전체 클러스터를 라벨 없이 스캔하려 하면 성능·비용 재앙이 발생함",
                    "diff": "Loki v3+의 Structured Metadata와 스트림 라벨의 명확한 구분을 묻는 최신 클라우드 네이티브 로깅 문제입니다.",
                },
                {
                    "name": "LogQL Log Queries & Metric Queries (파이프라인 파싱 + 동적 메트릭)",
                    "option": "LogQL에서 먼저 스트림 셀렉터(`{namespace='prod', app='api'}`)로 청크 범위를 좁힌 뒤 라인 필터(`|= 'error'`), 파서(`| json | status >= 500`), 그리고 Metric Query(`sum by (path) (rate({app='api'} | json | status >= 500 [5m]))`)를 실행한다",
                    "best_for": "별도 애플리케이션 코드 재배포 없이 기존 로그 스트림에서 즉시 실시간 에러율·지연 분포 메트릭과 Recording Rule 추출",
                    "constraint": "가장 저렴한 라인 필터(`|=`, `!=`)를 무거운 `| json` 또는 `| regexp` 파싱 앞에 배치(Filter before Parse)해야 쿼리 속도가 극대화됨",
                    "limit": "`{app='api'} | json | status >= 500 |= 'timeout'`처럼 무거운 JSON 파싱을 먼저 수행하면 불필요한 수백만 줄을 파싱하느라 쿼리가 타임아웃됨",
                    "diff": "LogQL 파이프라인 최적화 순서(Label Selector → Line Filter → Parser → Label Filter → Metric Aggregation)를 검증합니다.",
                },
                {
                    "name": "Loki 마이크로서비스 배포 & Query Frontend/Querier 병렬화",
                    "option": "고트래픽 프로덕션에서는 Loki를 Simple Scalable 또는 Microservices 모드(Distributor · Ingester · Querier · Query Frontend · Compactor)로 배포하고 Query Frontend에서 대용량 시간 범위 쿼리를 분할(Sharding) 병렬 처리한다",
                    "best_for": "초당 수십 GB 로그 유입 환경에서 쓰기(Distributor/Ingester)와 읽기(Querier/Memcached) 경로를 독립적으로 오토스케일링",
                    "constraint": "Ingester가 메모리에 쥔 미플러시 청크 유실을 막기 위해 Replication Factor(기본 3)와 WAL 볼륨 영속화가 필수임",
                    "limit": "초당 기가바이트급 트래픽을 단일 모놀리식(Single Binary) 로컬 디스크 모드에 몰아넣으면 Ingester 메모리 고갈과 검색 경합으로 유실이 발생함",
                    "diff": "Loki의 읽기/쓰기 경로 분리와 Query Frontend의 쿼리 분할 캐싱 역할을 구분합니다.",
                },
            ]),
            ("Grafana Tempo & TraceQL 분산 트레이싱 저장소", [
                {
                    "name": "Grafana Tempo — Zero-Index 오브젝트 스토리지 기반 초저비용 트레이싱",
                    "option": "Elasticsearch/Cassandra 같은 거대한 검색 인덱스 클러스터 없이 S3/GCS 객체 스토리지만을 백엔드로 사용해 TraceID 직접 조회와 Parquet 블록 컴팩션으로 분산 트레이스를 저장하는 Grafana Tempo를 구축한다",
                    "best_for": "인덱스 클러스터 운영 비용 때문에 트레이스 샘플링을 0.1%로 줄여야 했던 조직이 저비용으로 대량 트레이스 보존",
                    "constraint": "TraceID 기반 조회가 가장 빠르므로 메트릭 Exemplar나 Loki 로그의 `trace_id` 링크를 함께 연동해야 탐색 효율이 극대화됨",
                    "limit": "대규모 클러스터에서 인덱스 DB 기반 도구처럼 과거 수주 치 전체 트레이스에 대해 조건 없는 전체 텍스트 와일드카드 스캔을 기대하면 지연이 발생함",
                    "diff": "인덱스 DB에 의존하는 레거시 트레이싱 백엔드 대비 Tempo의 객체 스토리지 전용 아키텍처와 비용 우위를 구분합니다.",
                },
                {
                    "name": "TraceQL — 스팬 속성·구조적 관계(Structural) 질의 언어",
                    "option": "Tempo의 TraceQL을 사용해 `{ resource.service.name='checkout' && status=error && span.http.status_code=503 }` 조건뿐 아니라 `{ span.service='api' >> span.db.system='postgresql' && duration > 500ms }` 같은 부모-자식/후손 호출 구조 조건으로 트레이스를 검색한다",
                    "best_for": "단순 서비스명 검색을 넘어 '특정 API가 특정 DB를 호출해 500ms 이상 지연된 에러 트레이스'만 정밀 발굴",
                    "constraint": "검색 범위를 좁히기 위해 시간 범위와 핵심 `resource.service.name` 조건을 함께 명시해 블록 스캔량을 통제해야 함",
                    "limit": "단순 Key-Value 태그 검색만 쓰면 마이크로서비스 간 특정 호출 체인(`A >> B`)에서만 나타나는 구조적 병목을 걸러낼 수 없음",
                    "diff": "PromQL(메트릭), LogQL(로그)과 대칭되는 Tempo의 구조적 스팬 쿼리 언어 TraceQL의 고유 기능(`>>`, `>`, `~`)을 판별합니다.",
                },
                {
                    "name": "Tempo Metrics-Generator (Span Metrics & Service Graphs)",
                    "option": "Tempo 서버 내부의 `metrics-generator`를 활성화해 수집된 트레이스로부터 실시간 RED 메트릭(`traces_spanmetrics_*`)과 서비스 토폴로지 그래프 메트릭(`traces_service_graph_*`)을 생성하고 Prometheus/Mimir로 Remote Write한다",
                    "best_for": "애플리케이션에서 별도 메트릭을 수동 계측하지 않은 서비스까지 포함해 통합 서비스 의존성 맵과 호출 지연 지표를 자동 확보",
                    "constraint": "트레이스가 앞단에서 공격적으로 Head Sampling된 경우 Metrics-Generator가 산출하는 요청 수(RPS)는 전체 트래픽이 아닌 샘플링된 트래픽만 반영함",
                    "limit": "1% Head-Sampled 트레이스만으로 Metrics-Generator를 돌려 산출한 요청 수를 100% 정확한 과금·용량 계획 지표로 오인하면 안 됨",
                    "diff": "Tempo Metrics-Generator의 작동 원리와, 샘플링 비율이 메트릭 정확도에 미치는 영향을 정확히 이해합니다.",
                },
                {
                    "name": "Exemplars (메트릭 → 트레이스 심리스 연결 고리)",
                    "option": "애플리케이션 OTel SDK가 활성화된 TraceContext 안에서 히스토그램/카운터 메트릭을 기록할 때 샘플 TraceID를 OpenMetrics Exemplar로 첨부하고, Prometheus/Mimir가 이를 저장해 Grafana 그래프 점(Star) 클릭으로 즉시 Tempo 트레이스를 연다",
                    "best_for": "평균/p99 지연 그래프에서 튀어 오른 특정 시간대의 실제 느린 요청 트레이스 1건을 즉각 포착",
                    "constraint": "Prometheus 스크랩 프로토콜이 OpenMetrics 포맷을 협상해야 하며, Prometheus/Mimir 모두 Exemplar 저장소 옵션이 켜져 있어야 함",
                    "limit": "Exemplar 없이 시간대만 보고 Tempo에서 수만 건의 트레이스를 뒤지면 장애 원인 요청을 특정하는 데 막대한 시간이 소요됨",
                    "diff": "시계열 메트릭(집계)과 분산 트레이스(개별 요청) 사이의 단절을 메우는 OpenMetrics Exemplar 메커니즘을 검증합니다.",
                },
            ]),
            ("장기 메트릭 저장소 — Mimir vs Thanos & Federation", [
                {
                    "name": "Grafana Mimir — 수평 확장형 Push(Remote Write) 장기 시계열 백엔드",
                    "option": "수십 개 클러스터의 Prometheus(또는 OTel Collector)가 `remote_write`로 메트릭을 전송하고, Grafana Mimir가 Distributor·Ingester·Compactor·Store-Gateway·Querier 마이크로서비스로 분리해 수억 개 활성 시계열과 장기 보존·멀티테넌시를 처리한다",
                    "best_for": "중앙화된 고규모 멀티테넌트 메트릭 플랫폼 구축, 빠른 쿼리 분할/캐싱 및 Prometheus 호환 Ruler/Alertmanager 통합 운영",
                    "constraint": "Prometheus의 `remote_write` 큐 메모리·네트워크 대역폭을 모니터링하고 Mimir 테넌트별(`X-Scope-OrgID`) 수집 한도(Limits)를 설정해야 함",
                    "limit": "단일 Prometheus 인스턴스의 수직 스케일업만으로 1,000만 이상 활성 시계열과 수년 치 장기 보관을 감당하려 하면 OOM과 Compaction 지연이 발생함",
                    "diff": "Remote Write 기반 Push 수신 및 마이크로서비스 아키텍처를 취하는 Grafana Mimir의 확장 모델을 판별합니다.",
                },
                {
                    "name": "Thanos — Sidecar/Receive + Object Storage 기반 글로벌 쿼리 뷰",
                    "option": "기존 각 클러스터 Prometheus 옆에 Thanos Sidecar(2시간 단위 블록을 객체 스토리지에 업로드)를 붙이고, 중앙 Thanos Querier가 실시간 Sidecar 데이터와 과거 Store Gateway 데이터를 병합 및 HA 중복 제거(Deduplication)해 글로벌 PromQL 뷰를 제공한다",
                    "best_for": "기존 각 클러스터의 로컬 Prometheus Pull 구조를 그대로 유지하면서 멀티 클러스터 글로벌 조회와 무제한 객체 스토리지 장기 보존을 추가",
                    "constraint": "동일 클러스터의 HA Prometheus 쌍(replica=A, replica=B) 간 정확한 중복 제거를 위해 `--query.replica-label=replica` 설정이 필수임",
                    "limit": "네트워크 정책상 중앙 Querier에서 각 프라이빗 클러스터의 Sidecar로 인바운드 gRPC 연결을 열 수 없는 폐쇄망 환경에서는 Sidecar 방식이 동작하지 않음(Thanos Receive 필요)",
                    "diff": "Pull 친화적 Sidecar 모델(Thanos) vs Push Remote Write 전용 모델(Mimir / Thanos Receive)의 네트워크 및 아키텍처 차이를 구분합니다.",
                },
                {
                    "name": "Prometheus Hierarchical Federation vs Remote Write",
                    "option": "단순한 상위 글로벌 대시보드용으로 하위 클러스터의 Recording Rule로 사전 집계된 소수의 메트릭만 상위 Prometheus가 `/federate`로 긁어오는 Hierarchical Federation을 쓰거나, 전체 시계열을 장기 중앙 저장소에 복제해야 할 때는 Remote Write를 선택한다",
                    "best_for": "엣지/지사 클러스터에서 대역폭이 제한될 때 요약 집계 메트릭만 본사로 수집(Federation) vs 전사 원시 메트릭 통합 분석(Remote Write)",
                    "constraint": "Federation으로 모든 원시 파드·버킷 시계열을 매칭(`{__name__=~'.+'}`)해 긁어오면 상위 Prometheus가 단일 병목으로 즉시 붕괴함",
                    "limit": "장기 보관과 멀티테넌트 격리가 필요한 중앙 플랫폼을 수직 스케일된 단일 Federation Prometheus로 구축하려 하면 확장 한계에 부딪힘",
                    "diff": "제한된 집계 시계열 수집용 Federation(`/federate`)과 대규모 장기 백엔드 전송용 `remote_write`의 올바른 선택 기준을 검증합니다.",
                },
                {
                    "name": "Downsampling & Tiered Retention (5m/1h 다운샘플링 비용 최적화)",
                    "option": "최근 7~14일 데이터는 15s~30s 고해상도로 유지해 정밀 장애 분석에 쓰고, 30일 이상 과거 블록은 Compactor를 통해 5m 및 1h 해상도(min/max/sum/count 유지)로 다운샘플링해 장기 추세 쿼리 속도와 객체 스토리지 비용을 절감한다",
                    "best_for": "1~2년 단위 연간 용량 계획(Capacity Planning) 대시보드 조회 시 수십억 개 원시 샘플 스캔으로 인한 타임아웃 방지",
                    "constraint": "다운샘플링된 장기 구간에 대해서는 `irate()`나 짧은 `[1m]` 윈도우 쿼리가 부정확해지므로 `rate([1h])` 등 구간을 넓혀 질의해야 함",
                    "limit": "수년 치 메트릭을 10초 해상도 원시 데이터 그대로 유지하면 연간 쿼리 시 오브젝트 스토리지 다운로드 비용과 Querier 메모리가 폭증함",
                    "diff": "장기 메트릭 아키텍처에서 해상도 계층화(Raw → 5m → 1h Downsampling)가 쿼리 성능과 비용에 미치는 효과를 확인합니다.",
                },
            ]),
        ]),
        ("domain4", "🎯", "D4: SRE SLI/SLO · 인시던트 대응", 25, 500, "Domain 4: SRE SLI/SLO, Error Budgets & Incident Response (25%)", [
            ("관측성 방법론 — RED · USE · Four Golden Signals", [
                {
                    "name": "RED Method (Rate · Errors · Duration) — 요청 중심 마이크로서비스 계측",
                    "option": "API 서버, gRPC 마이크로서비스, 게이트웨이처럼 요청을 받아 처리하는 서비스 계층은 초당 요청 수(Rate), 실패 요청 수(Errors), 요청 처리 시간 분포(Duration) 3가지 지표를 일관되게 계측한다",
                    "best_for": "모든 마이크로서비스에 동일한 표준 대시보드 템플릿과 고객 체감 성능 기준 적용",
                    "constraint": "Duration은 평균(Average)이 아닌 Histogram 기반 p95/p99 백분위수로 측정해야 소수 사용자의 극심한 지연을 놓치지 않음",
                    "limit": "CPU, 디스크 I/O, 네트워크 큐 같은 하드웨어/OS 리소스 자체에는 '요청' 개념이 모호해 RED 방법론만으로 포화 병목을 설명하기 어려움",
                    "diff": "비동기/요청 기반 서비스 계층에 최적화된 RED 방법론과 인프라 리소스 중심의 USE 방법론의 적용 대상을 정확히 구분합니다.",
                },
                {
                    "name": "USE Method (Utilization · Saturation · Errors) — 인프라·노드 자원 병목 진단",
                    "option": "CPU, 메모리, 디스크, 네트워크 인터페이스, DB 커넥션 풀 같은 모든 물리·논리 리소스에 대해 사용률(Utilization), 대기 큐 적체(Saturation), 하드웨어/드라이버 오류(Errors)를 체계적으로 점검한다",
                    "best_for": "인프라 성능 저하 시 어느 리소스가 먼저 100%에 도달했거나 대기 큐(CPU Run Queue, Disk Queue)가 밀렸는지 빠르게 RCA",
                    "constraint": "Utilization이 70%라도 버스트 트래픽이나 스레드 풀 고갈로 Saturation(대기열/쓰로틀링)이 치솟을 수 있으므로 두 지표를 함께 봐야 함",
                    "limit": "USE 지표만으로는 사용자 로그인 성공률이나 결제 API의 비즈니스적 오류율을 직접 알 수 없음",
                    "diff": "리소스 계층(USE) vs 서비스 요청 계층(RED)의 상호 보완적 관측 역할을 판별합니다.",
                },
                {
                    "name": "Google SRE Four Golden Signals (Latency · Traffic · Errors · Saturation)",
                    "option": "사용자 대면 핵심 시스템에서 응답 지연(정상 응답 vs 에러 응답 분리 측정), 트래픽 수요, 명시적·암묵적 오류율, 시스템 용량 대비 포화도 4가지 신호를 우선 계측한다",
                    "best_for": "서비스와 인프라를 아우르는 단일 SRE 핵심 가시성 프레임워크 수립",
                    "constraint": "실패한 요청(예: 즉각 반환되는 500 에러 1ms)을 정상 요청 레이턴시 계산에서 분리하지 않으면 장애 시 평균 지연이 오히려 빨라 보이는 왜곡이 발생함",
                    "limit": "성공/실패 지연을 한 히스토그램에 섞거나 포화도(Saturation) 없이 트래픽만 보면 시스템 임계 붕괴 직전 징후를 놓침",
                    "diff": "RED에 시스템 포화도(Saturation)를 결합하고 에러 지연을 분리 측정하도록 강조하는 Four Golden Signals의 핵심 통찰을 검증합니다.",
                },
                {
                    "name": "Whitebox Monitoring vs Blackbox (Synthetic) Monitoring",
                    "option": "내부 메트릭·로그·트레이스(Whitebox)로 시스템 내부 상태와 병목 원인을 파악하고, 동시에 외부 지역의 Blackbox Exporter/합성 프로브(Synthetic Probe)로 DNS·TLS·CDN·방화벽을 포함한 실제 사용자 관점 가용성을 검증한다",
                    "best_for": "내부 파드 메트릭(`up == 1`)은 정상인데 외부 DNS/Ingress 설정 오류로 전 세계 접속이 차단되는 사각지대 제거",
                    "constraint": "합성 프로브 트래픽이 실제 사용자 지표와 Error Budget을 왜곡하지 않도록 별도 헤더/경로로 구분하거나 전용 합성 SLO로 관리해야 함",
                    "limit": "내부 Whitebox 메트릭만 믿으면 Ingress/방화벽/TLS 인증서 만료로 인한 외부 접속 불가 장애를 전혀 감지하지 못함",
                    "diff": "원인 진단의 Whitebox vs 종단 간 외부 증상 검증의 Blackbox/Synthetic 모니터링 보완 관계를 구분합니다.",
                },
            ]),
            ("SLI · SLO · Error Budget & Multi-Window Burn Rate", [
                {
                    "name": "SLI 정의 — Good Events / Valid Events 비율 설계",
                    "option": "SLI를 `(상태코드 < 500 이고 latency <= 300ms 인 유효 요청 수) / (헬스체크·봇을 제외한 전체 유효 요청 수) × 100%`처럼 0~100% 범위의 Good/Valid 비율로 명확히 수식화한다",
                    "best_for": "모호한 '시스템이 빠르고 안정적이어야 한다'는 요구를 PromQL과 자동 경보가 가능한 객관적 엔지니어링 지표로 번역",
                    "constraint": "클라이언트 실수(400 Bad Request 등)나 `/healthz` 엔드포인트는 유효 이벤트 분모에서 제외해 SLI 왜곡을 방지해야 함",
                    "limit": "단순 CPU 사용률이나 서버 Uptime(%)만으로 사용자 체감 신뢰성을 정의하면 API가 500 에러를 반환해도 SLI가 100%로 표시됨",
                    "diff": "인프라 지표가 아닌 사용자 여정 기반의 비율형 SLI 설계 원칙과 분모(Valid Events) 필터링 기준을 판별합니다.",
                },
                {
                    "name": "SLO 목표 설정 & Error Budget 기반 배포 거버넌스",
                    "option": "100% 목표 대신 현실적인 SLO(예: 30일간 99.9% → Error Budget 0.1%, 약 43.2분)를 개발·운영·제품팀이 합의하고, 예산이 남아 있으면 기능 출시 속도를 높이고 예산 소진 시 신규 배포를 동결(Freeze)해 안정화 작업에 집중한다",
                    "best_for": "개발팀(빠른 출시)과 운영팀(안정성) 사이의 만성적 갈등을 객관적인 Error Budget 숫자로 해결",
                    "constraint": "내부 SLO는 대외 계약 SLA(금전적 배상 기준)보다 더 엄격하게 설정(예: SLA 99.5%, SLO 99.9%)해 계약 위반 전 선제 대응 완충지대를 둬야 함",
                    "limit": "100% 가용성을 SLO로 잡으면 Error Budget이 0이 되어 어떤 카나리 배포·카aos 테스트·유지보수도 허용할 수 없는 혁신 마비가 옴",
                    "diff": "SLO/Error Budget/SLA의 계층 관계와 Error Budget Policy의 조직적 의사결정 메커니즘을 검증합니다.",
                },
                {
                    "name": "Multi-Window, Multi-Burn-Rate (MWMBR) 알림 — 고속/저속 소진 정밀 탐지",
                    "option": "단순 고정 에러율 임계치 대신 Burn Rate(예: 30일 예산의 2%를 1시간에 소진하는 14.4x 고속 소진 시 `1h > 14.4*(1-SLO) AND 5m > 14.4*(1-SLO)`일 때 즉시 페이징하고, 3x/6x 저속 소진은 티켓 알림)를 적용한다",
                    "best_for": "대규모 장애는 몇 분 내에 즉시 탐지(낮은 Detection Time)하면서도 일시적 스파이크나 복구 완료된 과거 장애에 대한 오탐과 Reset Time 지연을 모두 제거",
                    "constraint": "단기 창(예: 5m)과 장기 창(예: 1h)을 `AND` 조건으로 묶어야 장애가 이미 끝난 뒤 장기 창 평균 때문에 계속 울리는 현상을 차단할 수 있음",
                    "limit": "고정 에러율(`error_rate > 1%`)만 쓰면 트래픽이 적은 야간에 1건 실패로 오탐 페이징이 울리거나, 반대로 0.5% 지속 실패로 99.9% SLO 예산을 일주일 만에 다 태워도 경보가 울리지 않음",
                    "diff": "Google SRE Workbook의 핵심인 Burn Rate 수식과 Multi-Window(`1h & 5m`, `6h & 30m`) 조합 이유를 정확히 판별합니다.",
                },
                {
                    "name": "Tail Latency SLO & Dependency SLO 예산 배분",
                    "option": "평균 응답시간 대신 `p95` 또는 `p99` 지연 임계치 기반 SLO를 수립하고, 외부 API나 하위 DB를 직렬 호출하는 서비스의 SLO는 하위 의존성 가용성 곱·병목 한계 내에서 현실적으로 설계한다",
                    "best_for": "다단계 의존성을 가진 서비스가 달성 불가능한 99.999% SLO를 약속하고 매달 예산을 초과하는 구조적 실패 예방",
                    "constraint": "하위 의존성(예: 99.9% 외부 결제 API)보다 높은 SLO(99.99%)를 보장하려면 캐싱·비동기 큐·폴백(Graceful Degradation) 아키텍처가 선행되어야 함",
                    "limit": "단순 산술 평균 레이턴시로 SLO를 잡으면 상위 5% VIP 고객이 매번 10초씩 기다려도 SLO는 항상 녹색으로 유지됨",
                    "diff": "하위 의존성 제약 하에서의 SLO 산술과 평균 vs 백분위수(Tail) 기반 지연 SLO 설계를 검증합니다.",
                },
            ]),
            ("High Cardinality & Observability FinOps 비용 통제", [
                {
                    "name": "High Cardinality(고카디널리티) 폭발 원천 차단",
                    "option": "`user_id`, `request_id`, `email`, `url_full_path`(정규화 안 된 URL), `container_id`처럼 조합 수가 수백만 이상으로 증가하는 비제한 라벨(Unbounded Labels)을 메트릭 및 Loki 스트림 라벨에서 엄격히 배제한다",
                    "best_for": "시계열 수 폭발로 인한 Prometheus/Mimir Ingester OOM 장애와 관측성 SaaS 과금 폭탄을 근본 예방",
                    "constraint": "URL 경로 라벨은 반드시 라우트 템플릿(`/users/{id}`)으로 정규화하고, 상세 식별자는 메트릭 라벨이 아닌 Trace 속성이나 Structured Metadata로 이동해야 함",
                    "limit": "요청마다 새로운 UUID가 들어간 경로를 `path` 라벨로 메트릭에 남기면 트래픽에 비례해 활성 시계열이 무한 증가하며 TSDB 인덱스가 붕괴함",
                    "diff": "관측성 운영 장애의 1순위 원인인 High Cardinality의 정의, 발생 패턴, 신호별 올바른 저장 위치(Trace/Structured Metadata)를 판별합니다.",
                },
                {
                    "name": "`metric_relabel_configs` Drop & OTel Collector `filter` / `transform` 비용 절감",
                    "option": "대시보드나 경보에서 전혀 참조되지 않는 고카디널리티 메트릭(예: 수십 개 버킷을 가진 미사용 히스토그램, 불필요한 cAdvisor 파드 라벨)을 수집 직후 `metric_relabel_configs(action: drop/labeldrop)` 또는 Collector `filter` 프로세서로 폐기한다",
                    "best_for": "실제 관측 가치는 그대로 유지하면서 TSDB 활성 시계열 수와 Mimir/SaaS 월간 인제스트 비용을 40~70% 즉시 절감",
                    "constraint": "드롭 전 사내 대시보드 JSON, Recording Rules, Alerting Rules 전체를 스캔해 참조 여부를 검증하는 자동화 감사가 선행되어야 함",
                    "limit": "비용을 줄이겠다고 무작정 `scrape_interval`을 5분으로 늘리면 `rate()` 정밀도와 장애 탐지 속도(MTTD)가 치명적으로 저하됨",
                    "diff": "스크랩 주기를 망가뜨리지 않으면서 미사용/저가치 시계열과 불필요한 라벨만 정밀 제거하는 Observability FinOps 기법을 구분합니다.",
                },
                {
                    "name": "신호별 계층화 보존(Tiered Retention) & 로그/트레이스 볼륨 최적화",
                    "option": "프로덕션 정상(INFO/DEBUG) 200 OK 헬스체크 로그는 Collector에서 드롭하고, 트레이스는 100% 에러/고지연 Tail Sampling만 보존하며, 메트릭은 14일 Raw + 1년 Downsampled 계층으로 보존 정책을 차등화한다",
                    "best_for": "예산 한도 내에서 장애 RCA에 꼭 필요한 에러·고지연·감사 신호의 보존 기간을 극대화",
                    "constraint": "규제·보안 감사 로그는 일반 디버그 로그와 파이프라인을 분리해 필터링/샘플링 대상에서 영구 제외해야 함",
                    "limit": "모든 환경(Dev/Staging/Prod)의 DEBUG 로그와 100% 정상 트레이스를 무기한 동일 티어로 저장하면 비즈니스 가치 없는 스토리지 비용이 급증함",
                    "diff": "단순 전역 보존 단축이 아니라 신호 가치(에러 vs 정상 헬스체크)와 시간대(Raw vs Downsampled)에 따라 차등 최적화하는 FinOps 전략입니다.",
                },
                {
                    "name": "Observability Usage Audit & Query Cost Governance",
                    "option": "Mimir/Loki/Prometheus의 카디널리티 분석 API(TSDB Status Top 10)와 쿼리 감사 로그로 어느 팀·서비스가 활성 시계열과 무거운 정규식 쿼리의 80%를 유발하는지 가시화(Showback)하고 테넌트별 수집 한도(Ingestion Limits)를 적용한다",
                    "best_for": "단일 팀의 잘못된 배포(라벨 폭발)가 전체 공용 관측성 플랫폼을 마비시키는 '공유지의 비극' 차단",
                    "constraint": "테넌트 한도 초과로 메트릭이 드롭될 때는 플랫폼 팀과 해당 서비스 팀에 즉시 경고 알림이 가도록 설정해야 함",
                    "limit": "무제한 공용 엔드포인트로 모든 팀을 수용하고 사후 청구서만 보면 특정 서비스의 버그 배포 한 번으로 전사 모니터링이 마비됨",
                    "diff": "테넌트 격리·Limits·TSDB Status 기반 원인 규명 등 플랫폼 엔지니어링 관점의 관측성 거버넌스를 판별합니다.",
                },
            ]),
            ("인시던트 대응, 실행 가능한 런북 & Blameless 회고", [
                {
                    "name": "Symptom-Based Alerting (증상 중심 페이징) vs Cause-Based Alerting",
                    "option": "온콜 엔지니어를 깨우는 Page 알림은 사용자에게 실제 영향을 주는 증상(SLO Burn Rate 초과, 5xx 급증, 결제 실패)에만 연결하고, CPU 높음·캐시 미스율 같은 원인(Cause) 지표는 대시보드 진단 패널이나 저우선 티켓으로 내린다",
                    "best_for": "실제 고객 영향이 없는 인프라 일시 부하로 인한 만성적인 Alert Fatigue(알림 피로) 근절",
                    "constraint": "디스크 95% 임박이나 인증서 만료 D-7처럼 곧 증상으로 이어질 임박 고갈(Imminent Exhaustion) 경고는 예외적으로 티켓/알림에 포함함",
                    "limit": "파드 CPU > 80%나 단일 노드 재시작마다 즉시 온콜 페이징을 걸면 정작 진짜 장애가 났을 때 엔지니어가 경보를 무시(Cry Wolf)하게 됨",
                    "diff": "Google SRE의 핵심 경보 철학인 '증상으로 깨우고(Page on Symptoms), 원인으로 진단하라(Debug with Causes)' 원칙을 검증합니다.",
                },
                {
                    "name": "Actionable Runbooks & Alert Annotations 자동 링크",
                    "option": "모든 Prometheus/Grafana 경보 규칙의 `annotations`에 `runbook_url`, `dashboard_url`, `summary`, `impact`를 템플릿 변수로 자동 포함해 온콜 엔지니어가 새벽 3시에도 즉시 검증된 대응 절차를 실행하도록 한다",
                    "best_for": "신규 온콜 엔지니어의 초기 상황 파악 및 완화 조치 시간(MTTR)을 수십 분에서 수 분 내로 단축",
                    "constraint": "런북은 한 번 작성 후 방치하지 말고 인시던트 발생 시 실제 명령어·대시보드 경로가 최신 상태인지 즉시 갱신해야 함",
                    "limit": "알림 본문에 단순히 `HighErrorRate firing` 한 줄만 보내면 당직자가 대시보드와 위키를 찾느라 골든타임을 허비함",
                    "diff": "실행 가능성(Actionability)을 갖춘 경보 메타데이터 설계와 런북 유지보수 체계를 판별합니다.",
                },
                {
                    "name": "MTTD / MTTR 단축형 드릴다운 트리아지 (Triage Workflow)",
                    "option": "장애 인지(MTTD) 후 가장 먼저 서비스 대시보드의 최근 배포 마커(Deployment Annotation)와 Exemplar를 확인하고, 에러 트레이스 → 연관 로그 → 인프라 USE 포화도 순으로 가설을 좁혀 롤백/완화(Mitigation)를 우선 수행한다",
                    "best_for": "근본 코드 원인을 완벽히 이해할 때까지 무작정 기다리지 않고 빠른 롤백/트래픽 전환으로 고객 영향(MTTR)을 먼저 종료",
                    "constraint": "CI/CD 배포 이벤트(Deployment Marker)를 Grafana Annotations API로 자동 기록해야 배포 직후 장애 상관관계를 수초 내에 판별 가능함",
                    "limit": "장애 한복판에서 완벽한 코드 수정 패치를 작성하느라 롤백이나 피처 플래그 해제를 미루면 고객 다운타임과 Error Budget 소진이 끝없이 늘어남",
                    "diff": "관측성 데이터를 활용한 체계적 트리아지 순서와 '완화 우선(Mitigate first, RCA later)' SRE 원칙을 검증합니다.",
                },
                {
                    "name": "Blameless Postmortem (비난 없는 사후 회고) & 추적 가능한 Action Items",
                    "option": "중대 장애 복구 후 개인의 실수를 문책하는 대신 '어떤 시스템 설계·가드레일·경보·런북의 빈틈이 해당 실수를 유발하거나 증폭시켰는가'를 타임라인(MTTD/MTTR/영향 예산)과 함께 기록하고 담당자·기한이 지정된 예방 Action Item(P0/P1)으로 추적한다",
                    "best_for": "엔지니어가 실수를 숨기지 않고 투명하게 공유해 조직 전체의 복원력과 관측성 커버리지를 지속 개선",
                    "constraint": "Action Item은 회고 문서에 적어두고 끝내지 말고 스프린트 백로그(Jira/Linear)와 연결해 완료 여부를 경영·엔지니어링 리뷰에서 추적해야 함",
                    "limit": "장애 유발 담당자에게 징계나 경고를 주는 문화에서는 엔지니어가 로그·지표 공유를 기피하고 보신주의로 전환 속도가 마비됨",
                    "diff": "관측성 데이터(타임라인/Error Budget)에 기반한 Blameless Postmortem의 목적과 실행 완료 추적(Action Item Tracking)의 필수 요건을 판별합니다.",
                },
            ]),
        ]),
    ],
    "overview_md": "# Prometheus · Grafana · OpenTelemetry (CNCF PCA & Observability) 종합 학습 가이드\n",
    "domain_mds": {
        "domain1": "# Domain 1: OpenTelemetry & Three Pillars of Observability (25%)\n",
        "domain2": "# Domain 2: Prometheus, PromQL & Alertmanager (25%)\n",
        "domain3": "# Domain 3: Grafana LGTM Stack (Loki, Tempo, Mimir/Thanos) (25%)\n",
        "domain4": "# Domain 4: SRE SLI/SLO, Error Budgets & Incident Response (25%)\n",
    },
    "glossary_md": "# 📖 Prometheus · Grafana · OpenTelemetry 대백과 용어사전\n",
}


def main():
    repo = "/Users/sungkyu/Study/study"
    content_dir = os.path.join(repo, OBS_OTEL_CFG["slug"], "content")
    if os.path.isdir(content_dir):
        ov = os.path.join(content_dir, "overview.md")
        if os.path.exists(ov) and os.path.getsize(ov) > len(OBS_OTEL_CFG["overview_md"]):
            OBS_OTEL_CFG["overview_md"] = open(ov, encoding="utf-8").read()
        gl = os.path.join(content_dir, "glossary.md")
        if os.path.exists(gl) and os.path.getsize(gl) > len(OBS_OTEL_CFG["glossary_md"]):
            OBS_OTEL_CFG["glossary_md"] = open(gl, encoding="utf-8").read()
        for dk in list(OBS_OTEL_CFG["domain_mds"].keys()):
            dp = os.path.join(content_dir, f"{dk}.md")
            if os.path.exists(dp) and os.path.getsize(dp) > len(OBS_OTEL_CFG["domain_mds"][dk]):
                OBS_OTEL_CFG["domain_mds"][dk] = open(dp, encoding="utf-8").read()

    build_complete_track(OBS_OTEL_CFG)
    # Sync UX & CBT fixes from pmp/ and sap/
    track_root = os.path.join(repo, OBS_OTEL_CFG["slug"])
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
