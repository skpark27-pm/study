# Domain 4: SRE SLI/SLO · 인시던트 대응 · Observability FinOps (25%)

**Domain 4 (25%)**은 수집된 텔레메트리를 실제 비즈니스 신뢰성과 엔지니어링 속도로 전환하는 **SRE(Site Reliability Engineering) 관측성 실무**를 다룹니다. **RED/USE/Four Golden Signals 방법론**, **SLI/SLO/Error Budget 수학**, **Multi-Window Multi-Burn-Rate(MWMBR) 경보 설계**, **High Cardinality 및 비용 통제(FinOps)**, 그리고 **증상 기반 경보·Actionable Runbooks·MTTD/MTTR 트리아지·Blameless Postmortem**까지를 완성합니다.

---

## 1. 관측성 계측 방법론: RED · USE · Four Golden Signals

무엇을 계측해야 할지 기준 없이 메트릭을 수백 개씩 추가하면 정작 장애 때 봐야 할 지표가 묻힙니다. 클라우드 네이티브에서는 계층에 따라 검증된 3대 방법론을 적용합니다.

### 3대 방법론 정밀 비교 및 계층 매핑

| 방법론 | 창안 / 출처 | 핵심 측정 차원 | 최적 적용 계층 | 대표 Prometheus 메트릭 예시 |
| :--- | :--- | :--- | :--- | :--- |
| **RED Method** | Tom Wilkie (Grafana Labs) | **R**ate (초당 요청 수)<br>**E**rrors (실패 요청 수/율)<br>**D**uration (요청 지연 분포) | **마이크로서비스, API Gateway, RPC 서버** (요청-응답 중심 서비스 계층) | `http_requests_total` (Counter)<br>`http_request_duration_seconds_bucket` (Histogram) |
| **USE Method** | Brendan Gregg | **U**tilization (자원 사용률 %)<br>**S**aturation (대기 큐·쓰로틀링 적체)<br>**E**rrors (하드웨어·드라이버 오류) | **CPU, 메모리, 디스크 I/O, NIC, 커넥션 풀, 스레드 풀** (인프라·자원 계층) | `node_cpu_seconds_total`<br>`container_cpu_cfs_throttled_periods_total`<br>`node_disk_io_time_weighted_seconds_total` |
| **Four Golden Signals** | Google SRE Book | **Latency** (정상 vs 에러 분리!)<br>**Traffic** (수요량)<br>**Errors** (명시+암묵적 실패)<br>**Saturation** (포화 임계 근접도) | **사용자 대면 핵심 시스템 전체** (서비스 + 용량 포화 통합 관점) | RED 지표 + `saturation`(큐 깊이, DB 커넥션 점유율, 메모리 잔여율) 결합 |

> **시험 함정 2가지:**
> 1. **Latency 측정 시 500 에러 분리 필수:** DB 연결이 끊겨 API가 0.5ms 만에 `500 Internal Server Error`를 즉시 반환할 때, 정상(2xx) 요청과 에러(5xx) 요청을 같은 히스토그램에 섞으면 장애 순간 오히려 p99 레이턴시가 빨라 보이는 착시가 발생합니다! Golden Signals는 반드시 `status!~"5.."` 조건으로 정상 요청의 지연만 분리 측정하라고 강조합니다.
> 2. **Utilization vs Saturation 구분:** CPU 사용률이 평균 65%에 불과해도 버스트 트래픽이나 Kubernetes CPU Limit(CFS Quota) 때문에 `container_cpu_cfs_throttled_seconds_total`(**Saturation**)이 치솟아 p99 지연이 폭증할 수 있습니다. 사용률만 보고 "자원 여유가 있다"고 오판하면 안 됩니다.

### Whitebox Monitoring vs Blackbox (Synthetic) Monitoring

- **Whitebox Monitoring (내부 계측):** 애플리케이션 `/metrics`, 로그, 트레이스를 통해 시스템 내부 큐 길이, GC 멈춤, DB 커넥션 풀 고갈 등 **"왜 느린가(Cause)"**를 정밀 진단합니다.
- **Blackbox Monitoring (외부 프로브):** Prometheus **Blackbox Exporter**나 Grafana Synthetic Monitoring을 이용해 클러스터 외부 여러 리전에서 실제 HTTP/TLS/DNS/ICMP 요청을 주기적으로 쏴서 **"외부 사용자가 실제로 접속할 수 있는가(Symptom)"**를 검증합니다.
- **보완 관계:** 내부 파드 `up == 1`이고 에러율도 0%인데(트래픽이 아예 안 들어옴), 외부 Ingress TLS 인증서 만료나 DNS 장애로 사용자 접속이 전면 차단되는 사고는 오직 **Blackbox Monitoring**으로만 탐지할 수 있습니다.

---

## 2. SLI · SLO · Error Budget & Burn Rate 수학

### SLI · SLO · SLA 계층 정의

1. **SLI (Service Level Indicator — 서비스 수준 지표):**
   - 시스템 신뢰성을 측정하는 객관적 비율. 항상 **0% ~ 100%** 범위의 **Good Events / Valid Events** 형태로 정의하는 것이 모범 사례입니다.
   - 예: `유효 HTTP 요청(4xx 클라이언트 오류 및 /healthz 제외) 중 HTTP 5xx가 아니면서 300ms 이내에 응답한 비율`.
2. **SLO (Service Level Objective — 서비스 수준 목표):**
   - 특정 평가 윈도우(보통 **Rolling 28일 또는 30일**) 동안 SLI가 달성해야 할 목표치(예: `99.9%`).
   - **Error Budget (오류 예산) = `100% - SLO`:** 30일(43,200분) 기준 SLO `99.9%`라면 허용된 오류 예산은 `0.1%` 즉 **43.2분**의 완전 장애(또는 전체 요청의 0.1% 실패)입니다.
3. **SLA (Service Level Agreement — 서비스 수준 협약):**
   - 외부 고객과 맺는 법적·금전적 배상(크레딧 환불) 계약. 내부 **SLO는 반드시 대외 SLA보다 엄격**해야(예: SLA `99.5%`, 내부 SLO `99.9%`) 계약 위반 전 내부 팀이 먼저 경보를 받고 조치할 수 있습니다.

### Error Budget Policy (오류 예산 정책)

Error Budget은 "아껴야 할 점수"가 아니라 **혁신 속도(출시)와 신뢰성(안정화) 사이의 균형을 조절하는 예산**입니다.
- **예산 잔여 (> 20%):** 신규 기능 배포, 카나리 실험, 카오스 엔지니어링 테스트를 적극 진행.
- **예산 소진 (<= 0%):** P0 보안 패치 및 장애 복구 PR을 제외한 **모든 신규 기능 배포 동결(Feature Freeze)**, 엔지니어링 리소스를 기술 부채·신뢰성 개선에 집중.

### Multi-Window, Multi-Burn-Rate (MWMBR) 경보 설계

왜 단순 고정 임계치(`5xx > 1% for 5m`)가 실패할까요? 99.9% SLO(허용 오류율 0.1%)에서 0.5% 에러가 일주일 내내 지속되면 **고정 임계치(1%)는 한 번도 안 울린 채 월간 오류 예산 100%를 다 태워버립니다**. 반대로 새벽 트래픽이 적은 시간에는 1건 오류에도 1%를 넘어 불필요한 페이징이 울립니다. 이를 해결하는 것이 Google SRE Workbook의 **Burn Rate(소진율)** 경보입니다.

$$\text{Burn Rate} = \frac{\text{관측 에러율}}{\text{오류 예산 비율 } (1 - \text{SLO})}$$

- **Burn Rate = 1x:** 현재 에러율이 계속되면 **정확히 30일** 만에 오류 예산 100%를 소진함 (예: 99.9% SLO에서 에러율 0.1%).
- **Burn Rate = 14.4x:** 현재 에러율(99.9% SLO 기준 `1.44%`)이 지속되면 **30일 예산의 2%를 단 1시간 만에**, 예산 전체를 50시간(약 2일) 만에 소진함 → **즉시 온콜 페이징(Page)!**

#### Google SRE 표준 Multi-Window Multi-Burn-Rate 조합표 (30일 99.9% SLO 예시)

| 경보 등급 | 알림 방식 | 장기 창 (Long) | 단기 창 (Short) | Burn Rate | 예산 소진 속도 | 99.9% SLO 에러율 임계치 (`BR * 0.001`) |
| :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| **Page (Critical-1)** | 즉시 온콜 호출 | **1h** | **5m** | **14.4x** | **1시간에 예산 2%** 소진 | **1.44%** |
| **Page (Critical-2)** | 즉시 온콜 호출 | **6h** | **30m** | **6x** | **6시간에 예산 5%** 소진 | **0.60%** |
| **Ticket (Warning)** | 업무 시간 티켓/슬랙 | **3d** | **6h** | **1x** (또는 3x) | 3일에 예산 10% 소진 | **0.10%** (또는 0.30%) |

- **왜 장기 창과 단기 창을 `AND`로 함께 검사하는가?**
  - **장기 창(`1h`)만 쓰면 생기는 문제 (Reset Time 지연):** 장애가 1시간 중 처음 5분 만에 끝나고 이미 복구되었는데도, `1h` 평균 에러율이 여전히 기준을 넘고 있어 엔지니어가 일어난 뒤에도 55분 동안 계속 경보가 `Firing` 상태로 남습니다.
  - **단기 창(`5m`)을 `AND`로 묶는 효과:** 실제 장애가 **현재 진행 중일 때만** 5분 창과 1시간 창이 동시에 임계치를 초과해 페이징이 울리고, 장애가 복구되면 5분 내에 즉시 경보가 `Resolved` 됩니다! (단기 창 비율은 보통 장기 창의 `1/12`로 설정).

---

## 3. High Cardinality 통제 & Observability FinOps

관측성 플랫폼 운영에서 가장 흔한 대장애 원인은 애플리케이션 버그가 아니라 **잘못된 라벨 설계로 인한 시계열 카디널리티 폭발(Cardinality Explosion)**입니다.

### 카디널리티 수학 및 폭발 원인

메트릭 1개의 활성 시계열 수는 **메트릭 이름 × 모든 라벨의 고유 값 조합(카테시안 곱)**으로 결정됩니다.

$$\text{Active Series} = |\text{status}| \times |\text{method}| \times |\text{path}| \times |\text{pod}|$$

- 만약 `path` 라벨에 정규화되지 않은 URL(`/orders/9928174/items`)이나 `user_id`, `request_id`, `client_ip`를 넣으면 요청이 들어올 때마다 새로운 시계열이 무한히 생성(**Unbounded Cardinality**)되어 Prometheus/Mimir의 메모리 인덱스가 수 분 만에 OOM으로 붕괴합니다.

### 4단계 Observability FinOps 최적화 전략

| 최적화 단계 | 구체적 기술 메커니즘 | 절감 효과 및 주의점 |
| :--- | :--- | :--- |
| **1. 계측(Instrumentation) 예방** | URL은 라우트 템플릿(`/orders/{id}`)으로 정규화, 고카디널리티 ID는 메트릭 라벨이 아닌 **Exemplar / Trace / Loki Structured Metadata**로 이동 | 가장 근본적이고 비용 0원인 해결책; OTel SemConv `http.route` 사용 |
| **2. 수집 전후 드롭(Drop & Labeldrop)** | Prometheus `metric_relabel_configs` (`action: drop` / `labeldrop`) 또는 OTel Collector `filter`/`transform` 프로세서로 미사용 고비용 메트릭(예: cAdvisor 불필요 컨테이너 라벨, 과도한 Go/JVM 버킷) 제거 | `scrape_interval`을 5분으로 늦추는 나쁜 타협 없이 **활성 시계열 40~70% 즉각 절감** |
| **3. 사전 집계 & 볼륨 필터링** | OTel Collector `transform`으로 200 OK `/healthz` 로그 드롭; Gateway에서 `tail_sampling`으로 정상 트레이스 98% 축소; Prometheus `Recording Rules`로 고비용 대시보드 쿼리 사전 집계 | 규정 준수 **감사/보안 로그**는 별도 파이프라인으로 분리해 샘플링·드롭에서 영구 제외 |
| **4. 계층화 보존 & 테넌트 쿼터** | Mimir/Thanos 14일 Raw + 1년 5m/1h Downsampling; Mimir `max_global_series_per_user` 테넌트 한도 및 TSDB Status Top-10 카디널리티 대시보드 기반 Showback | 한 서비스의 잘못된 배포(라벨 폭발)가 공용 관측성 클러스터 전체를 죽이는 사고 차단 |

> **Prometheus TSDB 카디널리티 진단:** 장애 직전 어떤 메트릭/라벨이 시계열을 폭증시키는지 찾으려면 Prometheus UI의 **Status → TSDB Status** (또는 API `/api/v1/status/tsdb`)에서 `Top 10 series count by metric name` 및 `Top 10 label names with highest value count`를 즉시 확인합니다.

---

## 4. 인시던트 대응, Actionable Runbooks & Blameless Postmortem

### Symptom-Based Alerting (증상 기반 경보) 원칙

Google SRE의 불문율은 **"증상으로 깨우고(Page on Symptoms), 원인으로 진단하라(Debug with Causes)"**입니다.
- **Page 대상 (증상):** SLO Burn Rate 초과, 결제 성공률 급락, Blackbox 외부 접속 실패, 임박한 디스크/인증서 만료(예: 4시간 내 디스크 100% 도달 예측 `predict_linear()`).
- **Dashboard / Ticket 대상 (원인):** 단일 파드 CPU > 85%, GC 시간 증가, 캐시 히트율 하락, 오토스케일링 대기열 증가. 오토스케일러가 정상 대응해 사용자 에러가 0%라면 새벽 3시에 엔지니어를 깨울 이유가 없습니다.

### Actionable Runbooks & MTTD/MTTR 트리아지 루프

모든 경보는 수신 즉시 행동을 결정할 수 있어야(**Actionable**) 합니다.
1. **Alert Annotations 필수 4요소:**
   - `summary` & `impact`: 무엇이 깨졌고 사용자에게 어떤 영향이 있는가
   - `dashboard_url`: 해당 서비스의 RED/SLO 드릴다운 대시보드 직접 링크(`$cluster`, `$service` 파라미터 포함)
   - `runbook_url`: 즉시 실행 가능한 완화 명령어, 롤백 절차, 에스컬레이션 담당자 링크
2. **신속 트리아지 워크플로우 (MTTD → Mitigation → RCA):**
   - **1단계 (변경 상관관계):** Grafana 대시보드의 CI/CD **Deployment Marker(Annotation)**를 확인해 최근 15~30분 내 배포·설정 변경 여부를 확인.
   - **2단계 (신호 점프):** SLO/RED 그래프 스파이크의 **Exemplar → Tempo Trace**로 에러 스팬(`status=error`) 확인 → 동일 `trace_id`로 **Loki 에러 로그** 확인 → 필요 시 해당 노드의 **USE 포화도**(CPU 스로틀링, DB 커넥션 풀 고갈) 확인.
   - **3단계 (완화 우선 — Mitigate First):** 완벽한 코드 패치를 작성하느라 시간을 끌지 말고, **즉각적인 롤백·카나리 트래픽 차단·서킷 브레이커/오토스케일 증설**로 고객 영향(MTTR)과 Error Budget 소진을 먼저 멈춘 뒤 근본 원인 분석(RCA)을 진행합니다.

### Blameless Postmortem (비난 없는 사후 회고)

인시던트 종결 후 작성하는 Postmortem의 목적은 "누가 실수했는가"를 처벌하는 것이 아니라 **"어떤 시스템적 방어선(테스트, 카나리 게이트, 경보, 런북, 아키텍처 가드레일)이 부재해 단일 인간의 실수가 프로덕션 장애로 이어졌는가"**를 규명하는 것입니다.

- **고품질 Blameless Postmortem 필수 구성 요소:**
  1. **영향 요약 (Impact & Error Budget):** 장애 지속 시간, 영향받은 사용자 비율, 소진된 30일 Error Budget(%) 정량 기록.
  2. **정밀 타임라인 (UTC 기반 MTTD/MTTR 측정):** 장애 시작 → 경보 발화(MTTD) → 인지 → 완화 조치 완료(MTTR) → 완전 복구.
  3. **5-Whys 근본 원인 & 잘된 점 / 운이 좋았던 점:** 관측성 도구가 어디서 빠르게 작동했고 어디서 사각지대가 있었는지 식별.
  4. **추적 가능한 Action Items (Owner + Due Date + Priority):** "엔지니어가 더 주의한다" 같은 비실행성 문구 금지; 대신 "CI에 카디널리티 린터 추가(P0, @alice, 1주 내)", "14.4x Burn Rate 경보에 런북 링크 추가(P1, @bob)"처럼 티켓 시스템(Jira/Linear)에서 완료를 추적합니다.

---

## 5. Multi-Window Multi-Burn-Rate PromQL 구현 & Latency SLO 설계

단순한 가용성(Availability) SLO를 넘어 **지연 시간(Latency) SLO**와 **다중 창 소진율 경보**를 Prometheus Recording Rules & Alerting Rules로 실제 구현하는 방법을 정확히 이해해야 합니다.

### 1. Recording Rule 기반 2단계 SLI 계층화 (예시: 99.9% 가용성 + 99% 300ms 지연 SLO)

고트래픽 환경에서 매번 거대한 `http_request_duration_seconds_bucket`을 스캔해 Burn Rate를 계산하면 Prometheus 부하가 큽니다. Google SRE & Sloth/Pyrra 표준 패턴은 **먼저 시간 창별 에러율 Recording Rule**을 만들고 **Alerting Rule이 이를 참조**하는 2단계 구조입니다.

```yaml
groups:
  - name: checkout-slo-recordings
    rules:
      # 5분 / 30분 / 1시간 / 6시간 창별 에러 비율 (Recording Rules)
      - record: slo:http_errors_per_request:ratio_rate5m
        expr: |
          sum(rate(http_requests_total{service="checkout", status=~"5.."}[5m]))
          /
          sum(rate(http_requests_total{service="checkout"}[5m]))
      - record: slo:http_errors_per_request:ratio_rate1h
        expr: |
          sum(rate(http_requests_total{service="checkout", status=~"5.."}[1h]))
          /
          sum(rate(http_requests_total{service="checkout"}[1h]))
      - record: slo:http_errors_per_request:ratio_rate30m
        expr: |
          sum(rate(http_requests_total{service="checkout", status=~"5.."}[30m]))
          /
          sum(rate(http_requests_total{service="checkout"}[30m]))
      - record: slo:http_errors_per_request:ratio_rate6h
        expr: |
          sum(rate(http_requests_total{service="checkout", status=~"5.."}[6h]))
          /
          sum(rate(http_requests_total{service="checkout"}[6h]))

      # Latency SLI: 300ms(le="0.3") 초과 유효 요청 비율 (99% SLO → 허용 초과율 0.01)
      - record: slo:http_latency_slow_per_request:ratio_rate5m
        expr: |
          1 - (
            sum(rate(http_request_duration_seconds_bucket{service="checkout", status!~"5..", le="0.3"}[5m]))
            /
            sum(rate(http_request_duration_seconds_count{service="checkout", status!~"5.."}[5m]))
          )
```

### 2. Multi-Window Multi-Burn-Rate Alerting Rule 전체 YAML

```yaml
  - name: checkout-slo-alerts
    rules:
      # Fast Burn (14.4x): 1시간 만에 30일 예산의 2% 소진 → 즉시 온콜 Page!
      - alert: CheckoutErrorBudgetFastBurn
        expr: |
          (
            slo:http_errors_per_request:ratio_rate1h > (14.4 * 0.001)
            and
            slo:http_errors_per_request:ratio_rate5m > (14.4 * 0.001)
          )
          or
          (
            slo:http_errors_per_request:ratio_rate6h > (6 * 0.001)
            and
            slo:http_errors_per_request:ratio_rate30m > (6 * 0.001)
          )
        labels:
          severity: page
          service: checkout
        annotations:
          summary: "Checkout SLO Error Budget 급속 소진 (Burn Rate >= 6x/14.4x)"
          dashboard_url: "https://grafana.internal/d/checkout-slo?var-service=checkout"
          runbook_url: "https://wiki.internal/runbooks/checkout-error-budget"

      # Slow Burn (1x/3x): 방치 시 예산 고갈 → 업무시간 티켓/슬랙 알림
      - alert: CheckoutErrorBudgetSlowBurn
        expr: |
          slo:http_errors_per_request:ratio_rate3d > (1 * 0.001)
          and
          slo:http_errors_per_request:ratio_rate6h > (1 * 0.001)
        labels:
          severity: ticket
          service: checkout
        annotations:
          summary: "Checkout SLO Error Budget 저속 지속 소진 (1x 이상)"
          runbook_url: "https://wiki.internal/runbooks/checkout-slow-burn"
```

> **왜 Latency SLI 계산 시 `le="0.3"` 버킷을 직접 쓰는가?**
> `histogram_quantile(0.99, ...)`로 99번째 백분위수를 매번 보간하는 대신, SLO 임계치(`0.3s`)와 **정확히 일치하는 버킷 경계 `le="0.3"`**를 두면 `300ms 이내에 끝난 Good 요청 수 / 전체 Valid 요청 수`라는 **정확한 Good/Valid 비율(보간 오차 0%)**을 나눗셈 한 번으로 계산할 수 있습니다!

### 3. 저트래픽(Low Traffic) 서비스의 Burn Rate 보완 전략

하루 요청이 몇백 건밖에 안 되는 B2B 관리자 API에서는 단 1건의 실패가 5분 창에서 10% 에러율(100x Burn Rate)처럼 보여 오탐을 유발할 수 있습니다. 이를 해결하는 SRE 기법 3가지는 다음과 같습니다:
1. **최소 요청 수 가드 (`sum(rate(requests[1h])) * 3600 > 100`):** 1시간 내 최소 표본 수 조건을 `AND`로 결합하거나,
2. **합성 프로브(Blackbox Synthetic Traffic) 결합:** 트래픽이 적은 야간에도 1분마다 일정한 헬스 프로브 요청을 보내 SLI 분모의 안정성을 확보하며,
3. **평가 창(Window) 확대:** 트래픽이 희소한 서비스는 `5m/1h` 대신 `15m/2h` 또는 요청 수 기반 고정 슬라이스 창을 채택합니다.

---

## 6. 카디널리티 디버깅 실전 & Observability 성숙도 모델

### Prometheus & Mimir 카디널리티 폭증 시 5단계 긴급 진화 절차

프로덕션에서 신규 배포 직후 Prometheus/Mimir 메모리가 수직 상승하고 `target scrape`가 실패하기 시작할 때의 표준 대응 순서입니다:

1. **원인 메트릭 Top-10 즉시 특정:**
   - Prometheus UI `Status → TSDB Status` 또는 `topk(10, count by (__name__)({__name__=~".+"}))` 실행 (단, 매우 큰 클러스터에서는 `scrape_samples_scraped` 메트릭과 `prometheus_tsdb_head_series`로 어느 `job`의 샘플 수가 급등했는지 먼저 좁힘).
2. **원인 라벨 Key 특정:**
   - `topk(10, count by (label_name) (...))` 또는 TSDB Status의 `Top 10 label names with highest value count` 확인 (예: `uri` 또는 `customer_id`가 100만 개 값 보유).
3. **즉시 차단 (`metric_relabel_configs` / Collector `filter`):**
   - 앱 롤백 전이라도 Prometheus `metric_relabel_configs`에서 해당 문제 라벨을 **`action: labeldrop`** 하거나 해당 메트릭을 `action: drop`해 TSDB 붕괴를 즉시 멈춤.
4. **재발 방지 가드레일 (CI/CD & Admission Policy):**
   - Prometheus `sample_limit: 5000` (스크랩 타깃당 최대 허용 샘플 수)을 설정해 한 파드가 라벨을 폭발시키면 해당 타깃 스크랩만 차단하고 전체 Prometheus 서버를 보호 (`up` 및 `scrape_samples_limit_exceeded`로 즉시 감지).
   - Mimir/Loki에서는 테넌트별 `max_global_series_per_user` 및 `ingestion_rate_mb` 리미트 강제.
5. **근본 계측 수정:**
   - 앱 코드에서 비제한 라벨을 제거하고 라우트 템플릿(`http.route`)·Exemplar·Trace 속성으로 이전.

### 조직 Observability 성숙도 모델 (Level 1 ~ Level 4)

| 성숙도 단계 | 특징 및 도구 상태 | 한계 및 다음 단계 과제 |
| :--- | :--- | :--- |
| **Level 1: 사일로 모니터링 (Reactive)** | 서버별 CPU/메모리 그래프와 grep 기반 로그 조회; 장애는 고객 전화로 인지 | **High MTTD:** 다수 마이크로 서비스 간 원인 추적 불가, Alert Fatigue 만연 |
| **Level 2: 중앙 수집 & RED/USE 표준화** | Prometheus/Loki 중앙화, Kubernetes SD, RED/USE 템플릿 대시보드, Alertmanager 라우팅 | 신호 간(`Metric ↔ Log ↔ Trace`) 수동 타임스탬프 대조 필요; 카디널리티 통제 취약 |
| **Level 3: OTel 상관관계 통합 & SLO 기반** | W3C TraceContext + OTel Collector 2티어 + **Exemplar→Trace→Log 점프**, **MWMBR Burn Rate** 경보, GitOps Provisioning | 비용 최적화(FinOps)와 대규모 멀티테넌시 거버넌스 고도화 단계 |
| **Level 4: 자율·예측형 FinOps & SRE 문화** | Tail Sampling + Structured Metadata + Downsampling FinOps 자동화, CI 배포 마커 및 자동 카나리 롤백(Argo Rollouts), Blameless Postmortem 루프 내재화 | 조직 전체가 Error Budget 데이터 기반으로 출시 속도와 신뢰성을 자율 균형 유지 |

---

## 7. Domain 4 실전 시험 함정 및 종합 시나리오 점검표

| 시험/실무 시나리오 | 흔한 오답 선택 | 정답 아키텍처 및 근거 |
| :--- | :--- | :--- |
| **"API 서버 500 에러가 1ms 만에 떨어지기 시작했는데, 전체 p99 레이턴시 그래프가 오히려 200ms에서 5ms로 좋아졌다."** | 서비스 성능이 개선된 것이므로 경보를 해제한다. | 성공(2xx)과 실패(5xx) 응답 지연을 한 히스토그램에 섞어 생긴 착시다. Four Golden Signals에 따라 **정상 요청(`status!~"5.."`) 지연만 분리 측정**해야 한다. |
| **"99.9% SLO 서비스에 `5xx > 1% for 5m` 고정 경보를 걸었더니 0.5% 에러가 일주일 지속되어 월간 예산이 다 탔는데도 경보가 안 울렸다."** | 임계치를 `0.01%`로 낮춰 모든 1건 에러마다 새벽 페이징을 건다. | 고정 임계치의 맹점이다. **Multi-Window Multi-Burn-Rate**를 도입해 고속 소진(`14.4x`, `1h & 5m`)은 Page, 저속 지속 소진(`1x/3x`, `3d & 6h`)은 Ticket으로 분리 탐지한다. |
| **"장기 창(`1h`) 단일 Burn Rate 경보를 썼더니 장애가 5분 만에 복구된 후에도 55분 동안 계속 알람이 울린다."** | 경보가 꺼질 때까지 수동 Silence를 매번 건다. | 장기 창(`1h`)과 **단기 창(`5m`)을 `AND`로 결합**하면 장애가 실제로 끝난 뒤 5분 이내에 경보가 자동 `Resolved` 된다(짧은 Reset Time). |
| **"내부 파드 메트릭(`up == 1`)은 멀쩡한데 해외 사용자들이 30분째 접속이 안 된다고 한다."** | 내부 컨테이너 CPU/메모리 알람 임계치를 더 낮춘다. | Ingress TLS 만료나 외부 DNS/방화벽 장애는 내부 Whitebox 메트릭으로 안 보인다. **Blackbox Exporter / Synthetic Monitoring**을 외부 리전에서 실행해 종단 간 가용성을 검증한다. |
| **"중대 장애 회고에서 실수한 주니어 개발자에게 시말서를 받고 다음엔 조심하라고 결론지었다."** | 재발 방지를 위해 배포 권한을 1명의 관리자에게만 집중시킨다. | 개인 문책은 정보 은폐를 부른다. **Blameless Postmortem**을 통해 누락된 카나리 가드레일·경보·런북 등 시스템 결함을 찾아 **담당자·기한이 있는 Action Item**으로 추적해야 한다. |

---

## 8. 카나리 배포 자동 검증(Progressive Delivery) & 실전 Burn Rate 계산 연습

관측성의 궁극적 가치는 장애 후 사람이 대시보드를 보는 것을 넘어, **배포 파이프라인 자체가 SLI를 판독해 불량 배포를 자동 중단·롤백**하는 데 있습니다.

### Argo Rollouts + Prometheus AnalysisTemplate 기반 자동 카나리 게이트

```yaml
apiVersion: argoproj.io/v1alpha1
kind: AnalysisTemplate
metadata:
  name: checkout-canary-slo-gate
spec:
  args:
    - name: service-name
  metrics:
    - name: canary-success-rate
      interval: 1m
      successCondition: result[0] >= 0.995
      failureLimit: 2
      provider:
        prometheus:
          address: http://mimir-nginx.observability.svc/prometheus
          query: |
            sum(rate(http_requests_total{service="{{args.service-name}}", role="canary", status!~"5.."}[2m]))
            /
            sum(rate(http_requests_total{service="{{args.service-name}}", role="canary"}[2m]))
```

- **동작 원리:** 새 버전 카나리 파드(`role="canary"`)로 트래픽의 10%만 보낸 상태에서 1분마다 Prometheus/Mimir에 SLI를 질의합니다. 성공률이 `99.5%` 미만으로 2회 연속 떨어지면 **새벽 온콜 엔지니어를 깨우기도 전에 CI/CD(Argo Rollouts)가 자동으로 트래픽을 0%로 되돌리고 구버전으로 롤백**합니다.

### 실전 Burn Rate 수치 계산 빠른 공식 (시험 암산용)

시험에서 "30일 `99.95%` SLO 서비스에서 현재 에러율이 `0.72%`일 때 Burn Rate와 30일 예산의 5%가 소진되는 데 걸리는 시간은?" 같은 계산형 시나리오가 출제될 수 있습니다.

1. **허용 오류 예산 비율 (`1 - SLO`):** `1 - 0.9995 = 0.0005` (`0.05%`).
2. **Burn Rate 계산:** `0.72% / 0.05% = 0.0072 / 0.0005 = 14.4x`.
3. **예산 전체(100%) 소진 시간:** `30일(720시간) / 14.4 = 50시간`.
4. **예산 5% 소진 시간:** `50시간 × 0.05 = 2.5시간` (또는 `2%` 소진 = `1시간`).
5. **표준 암기 기준표 (30일 = 720시간 기준):**
   - `Burn Rate 14.4x` → **1시간에 2%** 소진 (전체 50시간) → `1h & 5m` 동시 조건 **Page**
   - `Burn Rate 6x` → **6시간에 5%** 소진 (전체 120시간 = 5일) → `6h & 30m` 동시 조건 **Page**
   - `Burn Rate 3x` → **1일에 10%** 소진 (전체 10일) → `1d & 2h` 동시 조건 **Ticket**
   - `Burn Rate 1x` → **30일에 100%** 소진 (정확히 30일 유지) → `3d & 6h` **Ticket**

### On-Call 로테이션, 에스컬레이션 정책 & 인시던트 지휘 체계 (ICS)

아무리 정교한 SLI/SLO와 MWMBR 경보가 있어도 이를 받아 처리할 사람과 에스컬레이션 체계가 불명확하면 MTTR은 줄어들지 않습니다.
- **Primary / Secondary On-Call & Escalation Timeout:** 1차 당직자가 PagerDuty/Opsgenie 페이징을 5~10분 내 Acknowledge하지 않으면 자동으로 2차 당직자 및 팀 리드로 에스컬레이션되도록 설정해 단일 인력 부재로 인한 무응답 사고를 방지합니다.
- **역할 분담 (Incident Commander vs Comms Lead vs Ops Lead):** 대규모 Sev-1 장애에서는 기술 트리아지와 복구를 지휘하는 **Operations Lead**와, 전체 타임라인·대외/경영진 상태 페이지 공지(`status.company.com`)를 전담하는 **Incident Commander / Comms Lead**를 분리해야 엔지니어가 슬랙 질문 폭탄에 시달리지 않고 복구(MTTR 단축)에만 집중할 수 있습니다.
- **Alert Review Ritual (주간 경보 위생 점검):** 매주 온콜 교대 시 지난주 발생한 모든 Page/Ticket 경보의 정확도(True Positive vs Noise/Unactionable)를 리뷰해, 오탐 경보나 런북 없는 경보를 즉시 수정·삭제함으로써 조직의 Alert Fatigue를 지속적으로 `0`에 가깝게 유지합니다.
