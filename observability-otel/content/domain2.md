# Domain 2: Prometheus · PromQL · Alertmanager (25%)

**Domain 2 (25%)**은 CNCF PCA 시험의 핵심 중추로서, Prometheus의 **Pull 기반 아키텍처와 Service Discovery**, **Relabeling 파이프라인**, **TSDB 내부 구조**, **4대 메트릭 타입**, **PromQL 함수·벡터 매칭·Recording Rules**, 그리고 **Alertmanager 라우팅·억제·음소거·고가용성 Gossip 클러스터**까지를 깊게 다룹니다.

---

## 1. Pull 아키텍처, Service Discovery, Relabeling & TSDB

### Pull(Scrape) 모델 vs Push 모델 (Pushgateway 경계)

전통적인 많은 에이전트가 중앙 서버로 메트릭을 밀어 넣는(Push) 반면, Prometheus는 기본적으로 대상 타깃의 `/metrics` HTTP 엔드포인트를 주기적(`scrape_interval`, 기본 15s~1m)으로 당겨오는 **Pull(Scrape) 모델**을 채택합니다.

- **Pull 모델의 4대 아키텍처 이점:**
  1. **자동 헬스체크 (`up` 메트릭):** Prometheus가 타깃을 긁어오는 행위 자체가 서비스 가용성 검증입니다. 스크래핑에 성공하면 `up == 1`, 실패하면 `up == 0` 시계열을 자동 생성합니다.
  2. **수집 부하 제어(Backpressure):** 대상 서비스가 장애 직전 스파이크를 일으켜도 Prometheus 서버가 설정된 주기와 `sample_limit` 내에서 안전하게 수집 속도를 통제할 수 있습니다.
  3. **동적 서비스 디스커버리(SD):** 중앙 서버만 Kubernetes API 서버를 구독(`kubernetes_sd_configs`)하면 파드가 몇 개로 오토스케일링되든 앱 설정 변경 없이 자동 탐색·수집합니다.
  4. **수평 분산 및 개발 편의:** 개발 환경이나 스테이징에서도 동일한 앱 바이너리의 `:8080/metrics`를 로컬에서 `curl`로 즉시 검증할 수 있습니다.

> **시험 최다 빈출 함정 — Pushgateway의 유일한 정당한 용도:**
> - **O (정답):** 10초 만에 실행이 끝나고 종료되는 Kubernetes `CronJob`이나 배치 스크립트의 마지막 실행 상태·처리 건수 보존.
> - **X (오답):** 일반 웹 서버/마이크로서비스 메트릭을 중앙 집중화하거나 방화벽 우회 용도로 Pushgateway에 몰아넣는 것 (단일 병목화, 인스턴스별 `up` 메트릭 상실, 작업 실패 후 과거 성공 메트릭이 자동 만료되지 않고 영구 잔존하는 **Stale Metric** 문제 발생). 방화벽 내부 프라이빗 클러스터에서 외부로 밀어내야 한다면 Pushgateway가 아니라 **Prometheus Agent 모드 + `remote_write`** 또는 **OTel Collector**를 사용해야 합니다.

### Kubernetes Service Discovery & 2단계 Relabeling

Prometheus 스크래핑 파이프라인에는 실행 시점이 완전히 다른 **두 가지 Relabeling 단계**가 존재합니다. 이 둘을 혼동하는 문제가 시험에 매우 자주 출제됩니다.

```text
[Kubernetes API / SD Targets] (메타 라벨: __meta_kubernetes_pod_annotation_*, __address__ 등)
        │
        ▼  (1) Pre-Scrape: relabel_configs
        │      → 스크래핑 여부 결정(keep/drop), __address__ 포트/경로 재작성,
        │        __meta_* 라벨을 정규 타깃 라벨(namespace, pod, app)로 승격
        ▼
[HTTP GET http://<target>/metrics] (실제 메트릭 수집)
        │
        ▼  (2) Post-Scrape: metric_relabel_configs
        │      → 수집된 개별 시계열(__name__ 및 메트릭 라벨) 검사!
        │        고비용 메트릭 drop, 민감 라벨 labeldrop, 라벨 값 정규화
        ▼
[Prometheus TSDB 저장]
```

```yaml
scrape_configs:
  - job_name: 'kubernetes-pods'
    kubernetes_sd_configs:
      - role: pod
    # 1단계: 스크랩 전 타깃 필터링 및 라벨 변환
    relabel_configs:
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
        action: keep
        regex: true
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_path]
        action: replace
        target_label: __metrics_path__
        regex: (.+)
      - source_labels: [__address__, __meta_kubernetes_pod_annotation_prometheus_io_port]
        action: replace
        regex: ([^:]+)(?::\d+)?;(\d+)
        replacement: $1:$2
        target_label: __address__
      - source_labels: [__meta_kubernetes_namespace]
        target_label: namespace
    # 2단계: 스크랩 후 TSDB 저장 전 불필요/고카디널리티 시계열 제거
    metric_relabel_configs:
      - source_labels: [__name__]
        action: drop
        regex: 'go_gc_.*|http_request_duration_seconds_bucket'
      - action: labeldrop
        regex: 'pod_template_hash|controller_revision_hash'
```

- **기억할 핵심:** `relabel_configs`는 **스크랩 전(Target Discovery 단계)**에 실행되므로 개별 메트릭 이름(`__name__`)을 전혀 알 수 없습니다. 반대로 `metric_relabel_configs`는 **스크랩 직후(Ingestion 직전)**에 실행되므로 특정 메트릭(`__name__`)이나 고카디널리티 라벨을 드롭하는 **비용 최적화(FinOps)**의 핵심 수단입니다. 또한 `__`로 시작하는 모든 내부 메타 라벨은 스크랩 단계 이후 자동 삭제됩니다.

### Prometheus TSDB 내부 구조 (Head · WAL · 2h Blocks · Compaction)

1. **Head Block (In-Memory) & WAL:** 수집된 샘플은 즉시 메모리 내 Head Block에 쓰이는 동시에 디스크의 `wal/`(Write-Ahead Log, 보통 128MB 세그먼트)에 순차 기록되어 비정상 종료 시 복구를 보장합니다.
2. **2시간 단위 불변 블록(Immutable Blocks):** 매 2시간마다 메모리의 Head Block이 디스크의 불변 디렉터리(ULID 이름: `chunks/`, `index`, `meta.json`, `tombstones`)로 플러시됩니다.
3. **Compaction & Retention:** 백그라운드 Compactor가 작은 2시간 블록들을 더 큰 블록으로 병합하고 삭제 마커(Tombstones)를 정리하며, `--storage.tsdb.retention.time`(기본 `15d`) 또는 `retention.size`를 초과한 오래된 블록을 제거합니다.
4. **Prometheus Agent Mode (`--enable-feature=agent`):** 중앙 Mimir/Thanos Receive로 `remote_write`만 수행하는 엣지 클러스터에서는 로컬 TSDB 인덱싱과 쿼리 엔진을 비활성화하고 **경량 WAL만 유지**하는 Agent 모드로 메모리 사용량을 50% 이상 절감할 수 있습니다.

---

## 2. Prometheus 4대 메트릭 타입 & 계측 설계

Prometheus 텍스트/OpenMetrics 노출 포맷에는 4가지 공식 메트릭 타입이 존재하며, 잘못된 타입을 선택하면 PromQL 집계 시 치명적 오류가 발생합니다.

| 메트릭 타입 | 값의 변화 특성 | 노출 시계열 구조 | 올바른 PromQL 함수 | 절대 피해야 할 안티패턴 |
| :--- | :--- | :--- | :--- | :--- |
| **Counter** | **단조 증가(Monotonic)**만 가능 (프로세스 재시작 시 0으로 리셋) | 단일 시계열 (`http_requests_total`) | `rate()`, `irate()`, `increase()`, `resets()` | 원시 누적값 그대로 그래프/알림 사용; 현재 활성 접속자 수에 Counter 사용 |
| **Gauge** | **증가와 감소** 모두 가능 (스냅샷 상태) | 단일 시계열 (`node_memory_Active_bytes`, `queue_depth`) | `avg_over_time()`, `max_over_time()`, `deriv()`, `delta()` | Gauge에 `rate()` 적용 (재시작/감소 시 음수나 거짓 리셋 보정 왜곡 발생) |
| **Histogram** | 관측값을 **사전 정의 `le` 버킷**에 누적 카운팅 | `_bucket{le="..."}` (누적 Counter), `_sum`, `_count` (+ Native Histogram) | `histogram_quantile(0.99, sum by (le, ...) (rate(..._bucket[5m])))` | `rate()` 없이 원시 `_bucket` 사용; `sum()` 시 `le` 라벨 누락 |
| **Summary** | **클라이언트 앱 메모리**에서 슬라이딩 윈도우 분위수 직접 계산 | `{quantile="0.5"}`, `{quantile="0.99"}`, `_sum`, `_count` | 단일 인스턴스 조회 전용 (또는 `_sum`/`_count` 비율로 평균 계산) | **여러 파드의 `{quantile="0.99"}`를 `avg()`나 `sum()`으로 합산 (통계적 오류)** |

### Histogram vs Summary: 시험 1순위 출제 포인트

왜 Kubernetes 마이크로서비스 환경에서 `Summary` 대신 `Histogram`을 써야 할까요?
- **Summary의 치명적 한계:** Pod A의 p99가 100ms(요청 10건)이고 Pod B의 p99가 900ms(요청 10,000건)일 때, 두 분위수의 단순 평균(`avg`)인 500ms는 서비스 전체의 실제 p99와 아무 관계가 없습니다.
- **Histogram의 수학적 강점:** 각 파드가 동일한 버킷 경계(`le="0.1"`, `le="0.5"`, `le="1.0"`, `le="+Inf"`)의 **누적 카운터**를 노출하므로, Prometheus 서버가 모든 파드의 버킷 카운터를 `sum by (le)`로 정확히 더한 뒤 전역 분위수를 선형 보간할 수 있습니다.
- **Native Histograms (Prometheus v2.40+ / v3.0):** 기존 Classic Histogram이 `le` 버킷 개수(예: 15개) × 라벨 조합만큼 시계열 폭발을 일으키던 단점을 해결하기 위해, 지수적 버킷 구조를 **단일 시계열** 안에 저장해 고해상도 분위수와 낮은 카디널리티를 동시에 달성하는 차세대 기능입니다.

---

## 3. PromQL 심화: 연산 순서, 함수, Vector Matching & Recording Rules

### PromQL 4대 데이터 타입

1. **Instant Vector (순간 벡터):** 각 시계열마다 **현재 평가 시점의 단일 샘플**을 갖는 집합 (예: `http_requests_total{job="api"}`).
2. **Range Vector (범위 벡터):** 각 시계열마다 **지정된 과거 시간 구간 내의 샘플 배열**을 갖는 집합 (예: `http_requests_total{job="api"}[5m]`). 그래프나 이항 연산자에 직접 사용할 수 없으며 `rate()`, `avg_over_time()` 같은 함수에 입력해야 합니다.
3. **Scalar (스칼라):** 단일 부동소수점 숫자 (예: `100`).
4. **String (문자열):** 거의 사용되지 않는 단순 문자열 값.

### `rate()` vs `irate()` vs `increase()` 정밀 비교

- **`rate(v[5m])`:** 범위 내 첫 샘플과 마지막 샘플을 기반으로 **카운터 리셋을 자동 보정**하여 초당 평균 증가율을 계산합니다. 모든 **Alerting Rule, SLO 계산, 대시보드 장기 추세**의 표준입니다.
- **`irate(v[5m])`:** 범위 내 **`[5m]` 구간 안의 맨 마지막 두 데이터 포인트**만 사용해 순간 기울기를 계산합니다. 초단기 스파이크 시각화에는 민감하지만, 스크래핑 1~2회만 지나도 이전 스파이크가 완전히 사라지며 **경보 규칙에 쓰면 오탐(Flapping)을 유발**합니다.
- **`increase(v[1h])`:** 수학적으로 `rate(v[1h]) * 3600`과 동일하며, 지정 시간 동안의 총 증가량을 계산합니다(보간 외삽 특성상 정수 카운터라도 소수점 결과가 나올 수 있음).
- **최소 윈도우 규칙:** `rate()`와 `irate()`는 범위 안에 최소 2개의 샘플이 있어야 계산되므로, 범위 기간은 **최소 `scrape_interval`의 4배** 이상으로 설정해야 1~2회 스크랩 지연 시 그래프가 끊어지지(`No data`) 않습니다(예: `scrape_interval: 15s` → 최소 `[1m]`, 권장 `[5m]`).

### `histogram_quantile()` 올바른 작성 순서

```promql
# ✅ 정답: rate() 먼저 → sum by (le, ...) → histogram_quantile()
histogram_quantile(0.95,
  sum by (le, service) (
    rate(http_request_duration_seconds_bucket[5m])
  )
)

# ❌ 오답 1: le 라벨 누락 (quantile 계산 불가)
histogram_quantile(0.95, sum by (service) (rate(http_request_duration_seconds_bucket[5m])))

# ❌ 오답 2: sum() 후 rate() (파드 재시작 시 다른 파드 카운터 리셋 보정이 망가짐!)
histogram_quantile(0.95, rate(sum by (le, service) (http_request_duration_seconds_bucket)[5m]))
```

### Vector Matching (`on`, `ignoring`, `group_left`, `group_right`)

서로 다른 라벨 구조를 가진 두 Instant Vector를 연산(`/`, `*`, `+`)할 때는 매칭 규칙을 명시해야 합니다.

- **One-to-One Matching:** 기본적으로 양쪽의 모든 라벨이 완벽히 일치해야 연산됩니다. 특정 라벨만 빼고 비교하려면 `ignoring(pod)`, 특정 라벨만으로 짝짓려면 `on(namespace, pod)`를 씁니다.
- **Many-to-One Joining (`group_left`):** N개 시계열(예: 컨테이너별 CPU 메트릭)에 1개 메타데이터 시계열(예: `kube_pod_info`의 `node` 라벨)을 결합할 때 사용합니다.

```promql
# 파드별 CPU 사용률을 노드별/네임스페이스별로 집계하기 위해 kube_pod_info의 node 라벨 병합
sum by (node, namespace) (
  rate(container_cpu_usage_seconds_total{container!=""}[5m])
  * on (namespace, pod) group_left (node)
  kube_pod_info
)
```

### Subqueries & Recording Rules

- **Subquery (`<expr>[<range>:<resolution>]`):** Range Vector가 아닌 Instant Vector 표현식(예: `rate(http_requests_total[5m])`)의 과거 최대값을 구하고 싶을 때 `max_over_time(rate(http_requests_total[5m])[1h:1m])`처럼 사용합니다. 단, 쿼리 시점에 매번 전체 구간을 재평가하므로 부하가 큽니다.
- **Recording Rules:** 대시보드와 다수 경보에서 반복 호출되는 고비용 PromQL(특히 `histogram_quantile`, `rate` 집계)을 `evaluation_interval`마다 사전 계산해 새로운 시계열로 TSDB에 저장합니다.
  - 공식 네이밍 컨벤션: `level:metric:operations` (예: `namespace_service:http_requests:rate5m`, `service:http_request_duration_seconds:p99_5m`).

---

## 4. Alertmanager 라우팅, 억제, 음소거 & HA Gossip 아키텍처

Prometheus의 역할은 규칙(`Alerting Rules`)을 평가해 경보 이벤트를 생성하는 것까지입니다. 실제 중복 제거, 그룹핑, 음소거, 라우팅 및 외부(Slack, PagerDuty, Opsgenie) 발송은 **Alertmanager**가 전담합니다.

### 경보 생명주기: `Inactive` → `Pending` → `Firing`

```yaml
groups:
  - name: api-alerts
    rules:
      - alert: HighApi5xxErrorRate
        expr: |
          sum by (service) (rate(http_requests_total{status=~"5.."}[5m]))
          / sum by (service) (rate(http_requests_total[5m])) > 0.05
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "{{ $labels.service }} 5xx 에러율 5% 초과 (현재 {{ $value | humanizePercentage }})"
          runbook_url: "https://wiki.internal/runbooks/{{ $labels.service }}/5xx"
```

- **`Pending` 상태:** `expr` 조건이 처음 참이 되었지만 아직 `for: 5m` 지속 시간을 채우지 못한 대기 상태입니다. 일시적 스파이크가 2분 만에 복구되면 다시 `Inactive`로 돌아가 알림이 발송되지 않습니다.
- **`Firing` 상태:** `for` 기간 동안 연속 참으로 유지되면 `Firing`으로 전환되어 Alertmanager로 푸시됩니다.

### Alertmanager 3대 노이즈 억제 기능: Grouping · Inhibition · Silences

| 메커니즘 | 목적 및 작동 방식 | 핵심 설정 / 운영 주의점 |
| :--- | :--- | :--- |
| **Grouping (`group_by`)** | 단일 근본 장애로 파생된 수십 개의 경보를 하나의 알림 메시지로 묶어 발송 | `group_by: ['cluster', 'alertname']` 권장. 여기에 `pod`나 `instance`를 넣으면 파드마다 개별 알림이 터져 그룹화 무력화.<br>• `group_wait` (기본 30s): 새 그룹의 첫 경보 수신 후 추가 연관 경보를 기다리는 시간<br>• `group_interval` (기본 5m): 동일 그룹 내 신규 경보 추가 시 다음 알림까지 대기 시간<br>• `repeat_interval` (기본 4h): 상태 변화 없는 기존 Firing 경보 재전송 주기 |
| **Inhibition (`inhibit_rules`)** | 이미 더 심각한 상위 경보가 Firing 중일 때, 동일 범위의 하위 경보 알림을 자동 억제 | 예: `severity="critical"`(또는 `NodeDown`) 발생 시 동일 `cluster/node`의 `severity="warning"` 억제. **상시 의존성 마스킹**에 사용 |
| **Silences** | 계획된 유지보수/배포 작업 시간 동안 특정 라벨 매처(`env="staging"`, `node="worker-03"`)의 알림을 일시 음소거 | **반드시 시작/만료 시간(`endsAt`)과 사유**를 지정해야 하며, 의존성 억제 대체 용도로 상시 사용하면 안 됨 |

### Alertmanager 고가용성 (HA Gossip Mesh)

고가용성을 위해 Alertmanager를 2대 이상 띄울 때 흔히 저지르는 치명적 실수가 있습니다:
- **❌ 잘못된 구성:** Prometheus `alerting.alertmanagers` 앞에 LoadBalancer(Round-Robin)를 두는 것 → 경보가 1번 또는 2번 서버 중 한 곳에만 전달되어 상태가 찢어짐.
- **✅ 정답 아키텍처:**
  1. Prometheus 설정의 `static_configs` 또는 `kubernetes_sd_configs`에 **모든 Alertmanager 피어 엔드포인트를 나열**해 Prometheus가 **모든 Alertmanager에 경보를 동시 전송**하도록 구성합니다.
  2. Alertmanager 인스턴스들은 `--cluster.peer` 플래그를 통해 **Gossip 프로토콜(TCP/UDP 9094)** 메시를 형성하고, `Silences` 및 `Notification Log(nflog)` 상태를 실시간 동기화해 PagerDuty/Slack으로 **오직 1회만 중복 제거(Deduplicate)하여 발송**합니다.

---

## 5. Prometheus 실전 PromQL 패턴 & 함정 해부

CNCF PCA 시험에서는 실제 PromQL 수식을 주고 "이 쿼리가 의도대로 작동하지 않는 이유" 또는 "특정 요구사항을 만족하는 정확한 PromQL"을 고르는 문항이 다수 출제됩니다.

### 1. 결측치(Gaps) 및 0 나눗셈 안전 처리

```promql
# 특정 서비스에서 아직 에러가 0건이라 http_requests_total{status="500"} 시계열 자체가 아직 생성되지 않았을 때!
# ❌ 단순 나눗셈: 분자 시계열이 없으면 결과 자체가 빈 벡터(No Data)가 되어 0%가 아니라 그래프가 비어버림
sum by (service) (rate(http_requests_total{status=~"5.."}[5m]))
/
sum by (service) (rate(http_requests_total[5m]))

# ✅ 정답: clamp_min 또는 OR 0 패턴으로 시계열 부재 시에도 0 반환 보장
(
  sum by (service) (rate(http_requests_total{status=~"5.."}[5m]))
  /
  sum by (service) (rate(http_requests_total[5m]))
) or (sum by (service) (rate(http_requests_total[5m])) * 0)
```

- **왜 중요할까?** Prometheus는 시계열이 처음 1회라도 증가하기 전에는 해당 라벨 조합의 메트릭을 노출하지 않는 경우가 많습니다(예: 에러가 한 번도 안 난 신규 서비스). `or ... * 0` 또는 계측 시점 사전 초기화(`WithLabelValues(...).Add(0)`)를 쓰지 않으면 에러율 경보나 SLO 계산이 `NaN`/`No Data`로 누락됩니다.

### 2. 디스크/메모리 고갈 예측 (`predict_linear` vs `deriv`)

- **`deriv(gauge[1h])`:** 게이지 시계열의 초당 변화 속도(선형 회귀 기울기)를 반환합니다. 예: `deriv(node_filesystem_avail_bytes[6h]) < 0`이면 디스크 여유 공간이 줄어드는 중임을 의미합니다.
- **`predict_linear(gauge[4h], 4 * 3600) <= 0`:** 지난 4시간 추세를 기반으로 **앞으로 4시간 뒤 디스크 여유 공간이 0 바이트 이하로 고갈될지** 선형 예측합니다. 단순 정적 임계치(`disk > 85%`)보다 훨씬 실용적인 임박 고갈 경보 패턴입니다.

### 3. 시간 이동 비교 (`offset` & `@` Modifier) & `absent()`

```promql
# 1주일 전 동일 시간대 대비 현재 트래픽이 50% 이상 급감했는지 탐지 (offset 연산자)
sum(rate(http_requests_total[10m]))
<
0.5 * sum(rate(http_requests_total[10m] offset 7d))

# 특정 필수 잡(job="payment-worker")의 메트릭 자체가 완전히 사라졌는지 감시 (absent)
absent(up{job="payment-worker"} == 1)
```

- **`offset` 주의점:** `offset 7d`는 반드시 Range Selector `[10m]` 바로 뒤(`metric[10m] offset 7d`)에 붙어야 하며, 전체 함수 바깥(`rate(m[10m]) offset 7d`)에 쓰면 구문 오류가 발생합니다.
- **`absent()` 용도:** `up == 0`은 타깃이 SD에 등록되어 있는데 스크랩이 실패할 때 발화합니다. 반면 Kubernetes Deployment가 실수로 삭제되거나 라벨이 깨져 **타깃 목록(SD)에서조차 사라진 경우**에는 `up == 0`조차 발화하지 않으므로 **`absent()`**로 시계열 자체의 실종을 감시해야 합니다.

### 4. `topk()` 와 `count by ()` 활용 팁

- **`topk(5, sum by (pod) (rate(container_cpu_usage_seconds_total[5m])))`:** Instant Query에서는 상위 5개 파드만 반환하지만, Grafana Range Graph(시간 추이 그래프)에 그대로 넣으면 매 타임스텝마다 1~5위 파드가 바뀌면서 그래프에 5개 이상의 파드 선이 난잡하게 그려집니다. 이를 막으려면 `topk` 결과를 테이블에 표시하거나, `and` 조건으로 마지막 시점 Top 5만 필터링하는 패턴을 씁니다.

---

## 6. Prometheus Operator, Remote Write 튜닝 & 보안 모델

### Prometheus Operator CRD 생태계 (`Prometheus`, `ServiceMonitor`, `PodMonitor`, `PrometheusRule`)

Kubernetes 환경에서 수백 개 마이크로서비스의 `scrape_configs`와 경보 규칙을 하나의 거대한 `prometheus.yml` ConfigMap에 몰아넣으면 팀 간 설정 충돌과 구문 오류로 Prometheus 전체가 재시작 실패에 빠질 수 있습니다. **Prometheus Operator**는 이를 선언적 K8s CRD로 분산 위임합니다:

| CRD 리소스 | 담당 역할 | 관리 주체 |
| :--- | :--- | :--- |
| **`Prometheus`** | Prometheus StatefulSet 버전, 레플리카 수, WAL/보존 기간, `remote_write`, 샤드 수 선언 | 플랫폼 / SRE 팀 |
| **`ServiceMonitor`** | Kubernetes `Service` 라벨 셀렉터를 기준으로 엔드포인트 포트/경로/Relabeling 선언 | 각 서비스 개발 팀 |
| **`PodMonitor`** | Service 없이 동작하는 워커/사이드카 파드의 메트릭 포트를 직접 스크랩 선언 | 각 서비스 개발 팀 |
| **`PrometheusRule`** | `Alerting Rules`와 `Recording Rules`를 네임스페이스별 YAML로 분리 선언 (Operator가 유효성 검증 후 반영) | 플랫폼 + 개발 팀 공동 |
| **`AlertmanagerConfig`** | 네임스페이스별 팀 자체 Slack/PagerDuty 라우팅 규칙을 격리 선언 | 각 서비스 개발 팀 |

### Prometheus `remote_write` 내부 큐 및 WAL 튜닝

Prometheus가 중앙 Mimir나 Thanos Receive로 메트릭을 전송할 때 `remote_write`가 밀리면 메모리 폭증이 발생할 수 있습니다.
- **WAL Watcher 기반 동작:** `remote_write`는 메모리 버퍼만 쓰지 않고 로컬 디스크 **WAL**을 꼬리 따라 읽으며(Tail) HTTP Snappy 압축 배치로 전송합니다.
- **핵심 튜닝 파라미터 (`queue_config`):**
  - `max_shards` / `min_shards`: 백엔드 지연에 따라 동적으로 병렬 전송 샤드 수를 조절.
  - `capacity`: 샤드당 메모리 버퍼 샘플 수 (너무 크게 잡으면 백엔드 장애 시 Prometheus OOM 유발).
  - `max_samples_per_send`: 단일 HTTP 요청당 묶어 보내는 샘플 수.
  - `write_relabel_configs`: 로컬 TSDB에는 남기더라도 중앙 장기 저장소(`remote_write`)로 보낼 때만 특정 고비용 메트릭을 한 번 더 필터링해 전송 비용 절감 가능!

### Prometheus Scrape 보안 및 타임아웃/Staleness 규칙

- **TLS & Bearer Token 인증:** Kubernetes API나 kubelet `/metrics/cadvisor` 스크랩 시 `tls_config` 및 `authorization.credentials_file`(`/var/run/secrets/kubernetes.io/serviceaccount/token`)을 통해 mTLS/RBAC 인증을 수행합니다.
- **Scrape Timeout 제약:** `scrape_timeout`은 반드시 **`scrape_interval`보다 작아야** 합니다(예: interval `15s`, timeout `10s`).
- **Staleness (부실 마커, 5분 규칙):** 타깃 파드가 정상 종료되어 SD에서 사라지면 Prometheus는 즉시 **Staleness Marker(`NaN`)**를 기록해 해당 시계열을 즉시 종료 처리합니다. 만약 스크랩이 그냥 중단된 채 마커가 없더라도 마지막 샘플 후 **기본 5분(Lookback Delta)**이 지나면 PromQL 평가에서 더 이상 과거 값을 끌고 오지 않고 만료 처리합니다.

---

## 7. Domain 2 시험 함정 & PromQL 오답 패턴 요약

| 함정 질문 패턴 | 오답 유혹 | 정확한 정답 및 이유 |
| :--- | :--- | :--- |
| **"파드 10대의 p99 지연을 합산해 서비스 전체 SLO 대시보드를 만들려 한다."** | 앱에서 `Summary`로 `{quantile="0.99"}`를 노출하고 PromQL에서 `avg()` 한다. | **`Histogram`**(`_bucket`)을 노출하고 **`histogram_quantile(0.99, sum by (le) (rate(..._bucket[5m])))`**로 서버 측 합산해야 통계적으로 정확하다. |
| **"PromQL에서 `irate()`를 Alerting Rule에 적용해 즉각 알림을 받으려 한다."** | `irate()`는 최신 2샘플만 보므로 가장 빠르고 정확하다. | `irate()`는 단기 노이즈에 극도로 민감해 경보가 요동치며(Flapping), 스크랩 간격 내 스파이크를 놓칠 수 있어 **경보에는 반드시 `rate()`**를 쓴다. |
| **"Alertmanager 2대를 HA로 띄웠더니 모든 슬랙 알림이 2통씩 온다."** | Prometheus 앞단에 LoadBalancer를 붙여 1대에만 보낸다. | LB를 붙이면 상태가 찢어진다. Prometheus는 **2대 모두에 전송**하고 Alertmanager끼리 **`--cluster.peer` Gossip Mesh**를 연결해 자체 중복 제거해야 한다. |
| **"스크랩하기 전에 특정 메트릭 이름(`go_memstats_*`)을 drop 하려는데 `relabel_configs`가 동작하지 않는다."** | 정규식 오타 때문이므로 `relabel_configs` regex를 바꾼다. | `relabel_configs`는 스크랩 **이전** 단계라 `__name__`을 모른다. 메트릭 이름·라벨 필터링은 스크랩 **이후** 단계인 **`metric_relabel_configs`**에 적어야 한다. |

---

## 8. Prometheus 실전 운영 점검 · `promtool` 검증 & Alertmanager 라우팅 트리

프로덕션 환경에서 잘못된 `prometheus.yml`이나 Alerting Rule을 그대로 리로드(`/-/reload`)하면 설정 적용이 거절되거나 예상치 못한 팀으로 새벽 알림이 오배송될 수 있습니다. CNCF PCA 및 실무에서는 **CI 파이프라인 내 `promtool` 자동 검증**이 필수입니다.

### `promtool` 3대 핵심 검증 명령

```bash
# 1. Prometheus 설정 파일 및 참조된 모든 Rule 파일 문법 검사
promtool check config /etc/prometheus/prometheus.yml

# 2. Alerting/Recording Rules 단위 테스트 (가상 시계열을 주입해 의도한 시간에 경보가 발화하는지 검증!)
promtool test rules tests/slo_alerts_test.yml

# 3. Alertmanager 라우팅 트리 시뮬레이션 (특정 라벨 조합이 어느 Receiver로 가는지 확인)
amtool config routes test --config.file=/etc/alertmanager/alertmanager.yml \
  severity=critical service=checkout env=prod
```

### Alertmanager 계층형 Routing Tree (`continue: true` vs 기본 중단)

Alertmanager의 `route` 트리는 **위에서 아래로 매칭**하며, 기본적으로 첫 번째 일치하는 자식 라우트에서 평가를 멈춥니다(`continue: false`). 만약 **동일한 `critical` 경보를 Slack 채널과 PagerDuty 양쪽에 동시에 보내야 한다면** 첫 번째 매칭 라우트에 **`continue: true`**를 명시해야 다음 형제 라우트까지 계속 평가됩니다.

```yaml
route:
  receiver: 'default-slack'
  group_by: ['cluster', 'alertname']
  group_wait: 30s
  group_interval: 5m
  repeat_interval: 4h
  routes:
    - matchers:
        - severity = "critical"
      receiver: 'pagerduty-oncall'
      continue: true           # PagerDuty 호출 후 아래 Slack 감사 채널에도 중복 라우팅
    - matchers:
        - env = "prod"
      receiver: 'prod-ops-slack'
```

- **시험 함정:** `continue: true`를 빼먹으면 `severity="critical", env="prod"` 경보가 `pagerduty-oncall`만 타고 `prod-ops-slack`에는 도달하지 않습니다. 반대로 `matchers` 조건이 너무 넓고 `continue: true`를 남발하면 원치 않는 다중 채널 스팸이 발생합니다.

### Prometheus `http_sd_configs` & Consul/EC2 동적 디스커버리 확장

Kubernetes 환경 외부(하이브리드 베어메탈, VM, 멀티 클라우드)에서는 `kubernetes_sd_configs` 대신 **`http_sd_configs`**(사내 CMDB/인벤토리 API가 표준 JSON 타깃 목록을 주기적 반환)나 `ec2_sd_configs`, `consul_sd_configs`를 사용합니다. `http_sd_configs`는 별도 커스텀 파일 쓰기 스크립트 없이 HTTP JSON 폴링만으로 Prometheus 재시작 없이 동적 타깃을 갱신하며, 동일하게 `relabel_configs`에서 `__meta_url`과 사용자 정의 `labels`를 가공해 정규 라벨로 승격시킬 수 있습니다.

### Scrape Lifecycle 주요 내부 메트릭 자가 진단

Prometheus는 자신이 수행한 매 스크래핑 결과에 대해 5가지 자동 메트릭을 시계열로 기록합니다. 장애 시 타깃 문제인지 Prometheus 부하 문제인지 구분할 때 즉시 조회합니다:
- `up{job="..."}`: 타깃 도달 및 유효 응답 여부 (`1` = 성공, `0` = 실패/타임아웃).
- `scrape_duration_seconds`: 타깃 `/metrics` HTTP 응답 소요 시간 (`scrape_timeout`에 근접하면 타깃 앱 병목 또는 너무 많은 시계열 노출).
- `scrape_samples_scraped`: 해당 스크랩에서 파싱된 샘플 수 (급증 시 카디널리티 폭발 신호).
- `scrape_samples_post_metric_relabeling`: `metric_relabel_configs` 드롭 적용 후 TSDB에 실제 저장된 샘플 수.
- `scrape_series_added`: 이번 스크랩으로 새롭게 Head Block에 생성된 신규 시계열 수 (지속적으로 높으면 라벨 폭발 중).
