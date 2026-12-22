# Prometheus · Grafana · OpenTelemetry (CNCF PCA & Observability) 종합 학습 가이드

**클라우드 네이티브 관측성(Cloud-Native Observability)**은 현대 분산 마이크로서비스와 Kubernetes 환경에서 시스템의 내부 상태를 외부 출력(신호)만으로 추론하고 장애를 초단위로 탐지·격리·해결하기 위한 핵심 엔지니어링 역량입니다. 특히 **CNCF PCA (Prometheus Certified Associate)** 자격증과 프로덕션 SRE 실무는 단순한 모니터링 툴 설치를 넘어, **OpenTelemetry(계측 및 수집 표준) → Prometheus/PromQL/Alertmanager(시계열 메트릭 및 경보) → Grafana LGTM 스택(Loki/Tempo/Mimir 통합 시각화) → SRE SLI/SLO 및 Burn Rate 기반 인시던트 대응**까지 엔드투엔드 파이프라인 설계 능력을 검증합니다.

> **핵심 관점 전환 (Monitoring vs Observability):** 전통적인 **모니터링(Monitoring)**이 "미리 알고 있는 실패 유형(Known Unknowns)"에 대해 임계치 대시보드를 확인하는 수동적 감시라면, **관측성(Observability)**은 고차원 메타데이터와 상관관계가 연결된 3대 신호(Traces · Metrics · Logs)를 기반으로 "사전에 예상하지 못했던 새로운 장애 원인(Unknown Unknowns)"까지 질의(Query)와 드릴다운으로 해부할 수 있는 시스템 속성입니다.

---

## 1. CNCF PCA 시험 제원 및 학습 전략

**Prometheus Certified Associate (PCA)**는 Linux Foundation과 Cloud Native Computing Foundation(CNCF)이 주관하는 객관식 기반 공식 입문·실무 인증 시험으로, Prometheus 생태계뿐 아니라 관측성 원칙, OpenTelemetry 연동, PromQL 작성, Alertmanager 라우팅을 폭넓게 출제합니다.

| 시험 항목 | 세부 내용 | 수험 전략 시사점 |
| :--- | :--- | :--- |
| **시험 코드 및 명칭** | `PCA` (Prometheus Certified Associate) | CNCF 공식 클라우드 네이티브 관측성 인증 |
| **문항 수 및 시험 형식** | **60문항** (다지선다 객관식 / 선다형 시나리오) | 온라인 감독(PSI Bridge) 환경, 실습 CLI 없이 개념·PromQL 판별 |
| **시험 시간** | **90분** (문항당 평균 1.5분) | PromQL 구문·라벨 매칭·함수 차이를 빠르게 판독하는 훈련 필수 |
| **합격 기준 점수** | **75% 이상** (100점 만점 기준 75점) | 4대 영역 중 특정 영역 과락은 없으나 PromQL/Metric Type 실수가 당락을 좌우 |
| **성적 유효 기간** | **2년** (합격 시 Credly 디지털 배지 발급) | CKA/CKAD/KCNA와 함께 CNCF Kubestronaut 트랙 연계 가능 |
| **핵심 공식 출제 범위** | Observability Concepts · Prometheus Fundamentals · PromQL · Instrumentation/Exporters · Alerting/Dashboarding | 본 포털은 CNCF PCA 범위 + 실무 필수 OTel Collector · Grafana LGTM · SRE Burn Rate까지 통합 확장 |

> **시험 함정 (Top 3):**
> 1. **Histogram vs Summary:** 여러 파드(Pod)에 걸쳐 p99 지연을 합산(`sum by (le)`)해야 하는 쿠버네티스 환경에서 `Summary`를 고르면 오답입니다. 반드시 서버 측에서 분위수를 계산하는 **`Histogram` + `histogram_quantile()`**을 선택해야 합니다.
> 2. **`rate()` vs `irate()` in Alerting:** 경보 규칙(Alerting Rule)에 순간 기울기인 `irate()`를 쓰면 마지막 두 샘플의 노이즈로 경보가 깜빡거립니다(Flapping). 경보와 SLO 계산에는 항상 **`rate()`**를 사용합니다.
> 3. **Pushgateway 오남용:** "방화벽 뒤의 일반 웹 서버"나 "트래픽이 많은 마이크로서비스"를 위해 `Pushgateway`를 쓰라고 하면 함정입니다. Pushgateway는 오직 스크래핑 주기보다 짧게 끝나는 **단명(Short-lived) 배치/크론잡** 전용입니다.

---

## 2. 4대 도메인 출제 비중 및 통합 아키텍처

본 포털의 2,000문항 CBT와 교과서는 CNCF PCA 공식 영역과 실무 엔터프라이즈 관측성 스택을 4개 도메인(각 25% · 500문항)으로 균형 배치했습니다.

| 도메인 | 영문 명칭 | 비중 | CBT 문항 | 핵심 학습 키워드 |
| :--- | :--- | :---: | :---: | :--- |
| **Domain 1** | OpenTelemetry & Three Pillars of Observability | **25%** | 500문항 | Traces/Metrics/Logs, Exemplars, W3C TraceContext (`traceparent`/`tracestate`), Baggage, SDK vs Auto-Instrumentation, Semantic Conventions, OTel Collector (Receivers/Processors/Exporters/Connectors), Agent vs Gateway, Head vs Tail Sampling, `memory_limiter`/`batch`/`persistent_storage` |
| **Domain 2** | Prometheus, PromQL & Alertmanager | **25%** | 500문항 | Pull Scrape vs Pushgateway, Kubernetes SD, `relabel_configs` vs `metric_relabel_configs`, TSDB(Head/WAL/2h Block), Counter/Gauge/Histogram/Summary, `rate`/`irate`/`increase`, `histogram_quantile`, Vector Matching(`group_left`), Recording Rules, Alertmanager (`group_by`/`inhibit_rules`/`Silences`/Gossip HA) |
| **Domain 3** | Grafana LGTM Stack (Loki, Tempo, Mimir/Thanos) | **25%** | 500문항 | Grafana Variables/Provisioning(GitOps)/Transformations/Unified Alerting, Loki Index-Light/Structured Metadata/LogQL 최적화, Tempo Zero-Index/TraceQL(`>>`)/Metrics-Generator/Exemplars, Mimir vs Thanos Sidecar/Receive, Federation vs Remote Write, Downsampling |
| **Domain 4** | SRE SLI/SLO, Error Budgets & Incident Response | **25%** | 500문항 | RED vs USE vs Four Golden Signals, Whitebox vs Blackbox, Good/Valid SLI, SLO/Error Budget/SLA, Multi-Window Multi-Burn-Rate(14.4x/6x/3x), High Cardinality FinOps, `labeldrop`/Tiered Retention, Symptom vs Cause Alerting, Actionable Runbooks, MTTD/MTTR Triage, Blameless Postmortem |

### 클라우드 네이티브 관측성 2대 통합 아키텍처 다이어그램

첫 번째 다이어그램은 **계측(OpenTelemetry) → 수집 파이프라인(Collector) → 시계열·로그·트레이스 저장소(Prometheus/LGTM) → 시각화·경보(Grafana/Alertmanager)**로 이어지는 데이터 흐름을 보여줍니다. 두 번째 다이어그램은 **신호 방법론(RED/USE) → SLI/SLO 및 오류 예산 → 다중 창 소진율 경보(Burn Rate) → 인시던트 복구 및 FinOps**로 이어지는 SRE 운영 루프를 요약합니다.

![클라우드 네이티브 관측성 파이프라인: OpenTelemetry, Prometheus 및 Grafana LGTM](./images/01_otel_prom_grafana_pipeline.svg)

![SRE 관측성 엔지니어링: RED/USE, SLI/SLO, Burn Rate 및 인시던트 루프](./images/02_sre_slo_burnrate_observability.svg)

---

## 3. 핵심 아키텍처 트레이드오프 한눈에 보기

실전 시험과 아키텍처 설계 리뷰에서는 "둘 다 작동하지만 특정 제약 조건 하에서 하나만 정답인" 미묘한 트레이드오프가 반복 출제됩니다.

| 비교 영역 | 선택지 A | 선택지 B | 실전 선택 기준 (Decision Rule) |
| :--- | :--- | :--- | :--- |
| **텔레메트리 계측** | **OTel Auto-Instrumentation** | **Manual OTel SDK** | HTTP/gRPC/DB 프레임워크는 자동 계측으로 신속 확보; 비즈니스 도메인 속성(`order.amount`, 커스텀 스팬)과 정교한 메트릭은 수동 SDK 사용 |
| **트레이스 샘플링** | **Head-Based Sampling** | **Tail-Based Sampling** | 초고트래픽에서 최소 비용·Stateless 확장이 최우선이면 Head(`ParentBased`); 에러/고지연 100% 포착이 필수면 TraceID 라우팅 + Gateway Tail Sampling |
| **메트릭 수집 모델** | **Pull Scrape (Kubernetes SD)** | **Pushgateway / Remote Write** | 일반 장기 실행 서비스는 Pull(`up` 헬스체크 자동 확보); 단명 CronJob만 Pushgateway; 다중 클러스터 중앙 집결은 `remote_write` |
| **분위수 메트릭** | **Histogram (`_bucket`)** | **Summary (`quantile`)** | 여러 파드·노드 합산 p95/p99 SLO 계산은 반드시 Histogram(`sum by (le)`); 단일 인스턴스 정밀 분위수만 필요할 때 Summary |
| **장기 메트릭 저장** | **Thanos (Sidecar + Store)** | **Grafana Mimir (Remote Write)** | 기존 각 클러스터 Prometheus Pull 구조를 유지하며 글로벌 뷰를 얹을 때는 Thanos Sidecar; 폐쇄망 Push 또는 극대 규모 멀티테넌시는 Mimir(또는 Thanos Receive) |
| **로그 인덱싱 모델** | **Full-Text Index (ELK)** | **Index-Light (Grafana Loki)** | 로그 본문 임의 키워드 전문 검색이 주력이면 ELK; Kubernetes 라벨 일관성과 저비용 대량 로그 + LogQL 메트릭 추출이 목적이면 Loki |
| **관측 대상 관점** | **RED Method** | **USE Method** | API·마이크로서비스 요청(Rate/Errors/Duration)은 RED; 노드 CPU·메모리·디스크·커넥션 풀 자원 포화도(Utilization/Saturation/Errors)는 USE |
| **경보 기준** | **고정 임계치 (Error > 1%)** | **MWMBR Burn Rate** | 트래픽 변동에 따른 오탐과 저속 예산 소진 누락을 막으려면 30일 SLO 기반 다중 창 소진율 경보(`1h & 5m` 14.4x 페이지, `6h & 30m` 6x 티켓) |

---

## 4. 4주 집중 마스터 로드맵 (W1 ~ W4)

| 주차 | 학습 목표 | 집중 학습 영역 | 실습 · CBT 검증 과제 |
| :---: | :--- | :--- | :--- |
| **1주차** | **관측성 기초 & OTel 파이프라인 정복** | [Domain 1](./?tab=domain1): 3대 신호 상관관계, W3C `traceparent`/Baggage, SemConv, OTel Collector 3계층(Receivers/Processors/Exporters), Tail Sampling | Collector YAML에서 `memory_limiter` → `k8sattributes` → `tail_sampling` → `batch` 순서 검증 및 D1 500문항 중 100문항 집중 풀이 |
| **2주차** | **Prometheus · PromQL · Alertmanager 체화** | [Domain 2](./?tab=domain2): Kubernetes SD, `relabel_configs` vs `metric_relabel_configs`, 4대 메트릭, `rate` vs `irate`, `histogram_quantile`, Recording Rules, Alertmanager Gossip HA | `sum by (le)`와 `group_left` 조인 수식 암산 훈련, D2 500문항 중 150문항 오답 노트 정리 |
| **3주차** | **Grafana LGTM 스택 심화** | [Domain 3](./?tab=domain3): Template Variables & Provisioning, Loki Stream Label vs Structured Metadata, LogQL `Filter before Parse`, Tempo TraceQL(`>>`) & Exemplars, Mimir vs Thanos | PromQL/LogQL/TraceQL 3대 쿼리 언어 구문 대조표 숙지 및 D3 500문항 집중 풀이 |
| **4주차** | **SRE SLI/SLO · FinOps · 실전 모의고사** | [Domain 4](./?tab=domain4): RED/USE, Burn Rate 14.4x/6x/3x 수학, High Cardinality 차단, Symptom Alerting, Blameless Postmortem | 60문항 90분 공식 모의고사(75% 합격선) 3회 이상 반복 응시, 오답 유형별 [대백과 용어사전](./?tab=glossary) 복습 |

---

## 5. 3대 쿼리 언어(PromQL · LogQL · TraceQL) 핵심 문법 치트시트

실전에서는 메트릭(PromQL), 로그(LogQL), 트레이스(TraceQL)를 장애 상황 속에서 교차 사용합니다.

```promql
# [PromQL] 5분 이동 평균 기반 서비스별 p99 레이턴시 (초 단위)
histogram_quantile(0.99,
  sum by (le, service) (
    rate(http_server_request_duration_seconds_bucket{env="prod"}[5m])
  )
)

# [PromQL] 14.4x Fast Burn Rate (99.9% SLO, 1시간 & 5분 다중 창 동시 초과)
(
  sum(rate(http_requests_total{status=~"5.."}[1h])) / sum(rate(http_requests_total[1h])) > (14.4 * 0.001)
)
and
(
  sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m])) > (14.4 * 0.001)
)
```

```logql
# [LogQL] Filter before Parse 원칙: 스트림 선택 → 저렴한 라인 필터 → JSON 파싱 → TraceID 추출 메트릭화
sum by (service) (
  rate(
    {cluster="prod-kr", namespace="checkout"}
    |= "ERROR" != "healthz"
    | json
    | status >= 500
    [5m]
  )
)
```

```traceql
# [TraceQL] 결제 API가 PostgreSQL DB를 후손 스팬(>>)으로 호출하며 500ms 이상 지연되거나 에러가 난 트레이스
{ resource.service.name="checkout-api" && status=error }
  >> { span.db.system="postgresql" && duration > 500ms }
```

> **학습 팁:** 본 포털의 **실전 CBT 탭**에서는 4개 도메인 각 500문항씩 총 **2,000문항 100% 무중복 고난도 문제 은행**을 제공합니다. 동일 기술 클러스터에서 가장 헷갈리는 4개 보기를 정교하게 대조 출제하므로, 오답 해설의 `왜 이 대안이 한계가 있는지`를 끝까지 읽으면 CNCF PCA 시험과 SRE 아키텍처 면접을 동시에 완벽히 대비할 수 있습니다.
