# Domain 4: Kibana · 클러스터 운영 · 보안 (25%)

**Domain 4 (25%)**는 사용자·운영자가 데이터를 소비하는 **Kibana 시각화·Alerting·APM 관측성**, 대규모 클러스터의 **노드 역할 분리·JVM Heap 사이징·Circuit Breaker·Disk Watermark·Split-Brain 방어·Snapshot/SLM/CCR 장애 복구**, 그리고 엔터프라이즈 **이중 계층 TLS·RBAC·DLS/FLS·SSO·Elastic Security SIEM**을 아우릅니다. 실제 프로덕션 운영과 장애 대응(RCA) 문제가 집중 출제되는 도메인입니다.

> **핵심 포인트:** 클러스터 운영 문제의 80%는 **3가지 황금 규칙**으로 풀립니다. ① **JVM Heap은 RAM의 50% 이하 & 32GB 미만**, ② **Master-eligible 노드는 최소 3대 이상 홀수**, ③ **Replica는 HA(가용성)이지 Backup(복구)이 아니므로 Snapshot이 필수**입니다.

---

## 1. Kibana: Data Views · Lens · Alerting · Observability (APM)

### 1.1 Data Views (구 Index Patterns) & Kibana Spaces 보안 경계

- **Data View:** Kibana가 하나 이상의 Elasticsearch 인덱스·Alias·Data Stream(예: `logs-*-prod`, `metrics-*`)을 논리적으로 묶어 시간 필드(`@timestamp`) 기준으로 탐색·시각화하게 해주는 메타데이터 뷰입니다.
- **Kibana Spaces:** 부서(결제팀, 보안팀, 인프라팀)나 고객사별로 대시보드, Saved Objects, Data View, Alert 규칙, ML 잡을 깔끔하게 분리하는 **UI 작업 공간 격리 기능**입니다.

> **시험 함정:** "Kibana Space를 분리했으므로 개발팀이 보안팀의 `security-audit-*` 로그를 볼 수 없다"는 **거짓**입니다! Kibana Space는 오직 **UI 저장 객체(대시보드 등)의 가시성**만 나눌 뿐, 실제 데이터 접근 통제가 아닙니다. 사용자가 Dev Tools Console이나 API로 직접 조회하지 못하게 하려면 반드시 **Elasticsearch Role(RBAC)의 인덱스 권한 및 DLS/FLS**로 데이터 계층을 잠가야 합니다.

### 1.2 Kibana Lens (Formula · Time Shift · Drilldowns)

**Kibana Lens**는 과거 Vega/TSVB의 높은 학습 곡선을 대체하는 현대적 표준 시각화 도구입니다.

- **Formula (수식 메트릭):** 별도의 Painless 스크립트나 인덱스 수정 없이 Lens UI에서 즉시 비율·증감률을 계산합니다.
  - 예: HTTP 5xx 오류율(%) 계산 → `count(kql='http.response.status_code >= 500') / count() * 100`
- **Time Shift:** 동일 차트 위에 현재 시계열과 `1w` 전(또는 `1d` 전) 추세를 겹쳐 비교합니다.
- **Dashboard Drilldowns & Controls:** 요약 대시보드에서 특정 에러 서비스를 클릭하면 해당 `service.name` 필터와 시간 범위를 유지한 채 상세 APM/로그 대시보드나 외부 티켓 시스템 URL로 즉시 이동(Drilldown)하도록 구성합니다.

### 1.3 Kibana Alerting, Connectors & `encryptionKey` 필수 요건

Kibana Alerting은 주기적으로 실행되는 **Rule**(Log Threshold, Metrics Threshold, Elasticsearch Query, Index Threshold)과 알림을 발송하는 **Connector**(Slack, PagerDuty, Email, Jira, Webhook)로 구성됩니다.

- **경보 폭풍(Alert Storm) 억제:** 장애가 2시간 동안 지속될 때 1분마다 120통의 Slack 알림이 오면 운영자가 마비됩니다. 반드시 **`Notify: Only on status change`**(상태가 OK ↔ Alert로 바뀔 때만 발송) 또는 **Throttle** 주기를 설정합니다.
- **다중 Kibana 인스턴스 핵심 설정 (`kibana.yml`):** Alerting Rule과 Connector에 저장된 API Token/비밀번호는 Elasticsearch `.kibana` 시스템 인덱스에 암호화되어 저장됩니다. 이를 복호화하기 위해 **`xpack.encryptedSavedObjects.encryptionKey`**(32자 이상 랜덤 문자열)가 필수입니다. 다중 Kibana 서버를 띄울 때 이 키가 누락되거나 노드마다 다르면 Kibana 재시작 시 Alerting과 Fleet이 작동을 멈춥니다.

### 1.4 Elastic APM & OpenTelemetry (Head-based vs Tail-based Sampling)

Elastic은 **OpenTelemetry(OTel)** 표준을 네이티브 지원해 OTel SDK나 Elastic APM Agent에서 수집한 Span/Trace를 Elastic Agent(APM Integration)로 수신하고 Service Map과 Latency 분포를 시각화합니다.

| 샘플링 전략 | 결정 시점 | 장점 | 단점 및 아키텍처 요구사항 |
| :--- | :--- | :--- | :--- |
| **Head-based Sampling** | 요청이 시작되는 **진입 시점**에 확률적(예: 10%) 결정 | Stateless, 구현·확장 매우 단순, Collector 메모리 부담 없음 | 요청 시작 시에는 500 오류나 5초 지연이 날지 모르므로 **중요한 장애 트레이스도 90% 버려질 수 있음** |
| **Tail-based Sampling** | 트랜잭션의 **모든 Span이 완료된 시점**에 오류·고지연 여부 확인 후 저장 결정 | **오류(5xx)와 느린 요청(P99)을 100% 보존**하고 정상 빠른 요청만 샘플링 폐기 | 동일 `trace.id`의 모든 Span이 같은 Collector 메모리에 모이도록 **Trace-ID 기반 일관된 로드밸런싱** 및 충분한 Collector RAM 필수 |

---

## 2. Cluster Sizing · Node Roles · JVM Heap · Safety Guards

### 2.1 전용 Node Roles 아키텍처 & Master Quorum 수학

프로덕션 규모의 클러스터에서는 한 노드가 모든 역할을 겸하지 않고 **`elasticsearch.yml`의 `node.roles`**로 장애 반경을 격리해야 합니다.

| Node Role | 핵심 책임 | 프로덕션 권장 구성 |
| :--- | :--- | :--- |
| **`master`** (`master`-eligible) | 클러스터 상태(Cluster State) 관리, 인덱스 생성/삭제, 샤드 할당 결정 (데이터 저장/검색 연산 제외) | **전용 노드 최소 3대(홀수)** 권장; 무거운 데이터/검색 부하와 완전히 분리해 GC 멈춤으로 인한 마스터 이탈 방지 |
| **`data_hot` / `data_warm` / `data_cold` / `data_frozen`** | 실제 샤드 저장, 색인 쓰기, 검색/집계 연산 수행 | Tier별 하드웨어 차별화 (Hot=NVMe, Warm=대용량 SSD/HDD, Frozen=최소 로컬 + S3) |
| **`ingest`** | Ingest Pipeline(Grok, Dissect, Enrich, GeoIP) 전처리 실행 | 정규식/CPU 파싱 부하가 크면 전용 Ingest 노드로 분리해 Data 노드 보호 |
| **`coordinating_only`** (`node.roles: []`) | 클라이언트 요청 수신, Query Then Fetch 분산·결과 병합 (샤드 미보유) | 대규모 집계·정렬 병합 부하가 큰 클러스터에서 일종의 스마트 로드밸런서로 배치 |

#### Split-Brain 방어 & Quorum 공식
Elastic 7.0+부터 구형 `discovery.zen.minimum_master_nodes` 설정이 폐기되고 내장 **Voting Configuration**이 자동으로 과반수 정족수(Quorum)를 관리합니다.

$$\text{Quorum} = \left\lfloor \frac{N}{2} \right\rfloor + 1$$

- $N=3$일 때 Quorum = $2$: 1대 장애 시 남은 2대가 과반수를 유지해 정상 운영.
- **$N=2$일 때 Quorum = $2$ (치명적 함정!):** 2대 구성에서 1대가 다운되면 남은 1대는 과반수(2)에 미달하므로 **클러스터 전체가 마스터 선출 불가 및 쓰기 불능 상태**에 빠집니다. 따라서 Master-eligible 노드는 절대 2대로 두지 말고 **최소 3대(또는 5대)**로 구성해야 합니다.

### 2.2 JVM Heap 사이징 황금률 (50% 규칙 & 32GB Compressed OOPs)

Elasticsearch 노드의 메모리 설계에는 절대 타협할 수 없는 **2가지 상한선**이 존재합니다.

1. **물리 RAM의 50% 이하 원칙:** 시스템 RAM이 64GB라면 JVM Heap(`-Xms`, `-Xmx` 동일하게 고정)은 최대 30~31GB까지만 할당합니다. 나머지 50% 이상의 메모리는 **Lucene이 세그먼트(Inverted Index, Doc Values, HNSW 벡터 그래프)를 캐싱하는 OS Page Cache**로 비워두어야 디스크 I/O 없이 밀리초 검색이 나옵니다.
2. **단일 JVM Heap 32GB 미만(~30.5GB) 상한:** 64비트 JVM은 힙 크기가 약 32GB 미만일 때 객체 포인터를 32비트로 압축해 다루는 **Compressed OOPs(Ordinary Object Pointers)** 최적화를 사용합니다. 힙을 `32GB` 이상(예: `36GB` 또는 `48GB`)으로 올리면 Compressed OOPs가 꺼져 포인터 크기가 2배(64비트)로 커지므로, **오히려 30GB 힙보다 저장 가능한 객체 수가 줄고 GC Pause 시간만 길어지는 역전 현상**이 발생합니다.
   - *결론:* 128GB나 256GB RAM 서버가 있다면 단일 노드에 64GB 힙을 주지 말고, **최대 64GB RAM + 31GB 힙 규격의 노드 여러 대로 수평 확장(또는 물리 서버당 여러 컨테이너/노드 분할)** 해야 합니다.

- **Swapping 비활성화:** JVM 힙 메모리가 OS 디스크 스왑 영역으로 밀려나면 Garbage Collection 시 디스크 I/O 때문에 수십 초간 노드가 멈춰 클러스터에서 강제 퇴출됩니다. OS에서 `swapoff -a` 하거나 `elasticsearch.yml`에 **`bootstrap.memory_lock: true`**(OS `LimitMEMLOCK=infinity` 필수 동반)를 설정해야 합니다.

### 2.3 Circuit Breakers & Disk Watermarks (85% · 90% · 95%)

- **Circuit Breakers:** 거대한 집계나 `from` 오프셋 폭발로 JVM이 `OutOfMemoryError`로 죽기 전에 요청을 즉시 차단(`circuit_breaking_exception`)해 노드를 살립니다.
  - `indices.breaker.total.use_real_memory: true` (기본): 전체 힙의 **95%** (`indices.breaker.total.limit`) 도달 시 신규 고메모리 요청 차단.
  - 하위 브레이커: `fielddata`(기본 40%), `request`(기본 60%), `in_flight_requests`(기본 100%).
- **3단계 Disk Allocation Watermarks:**

| 단계 | 기본 임계치 | 클러스터 자동 방어 동작 | 운영자 복구 조치 |
| :--- | :---: | :--- | :--- |
| **Low Watermark** | **85%** | 해당 노드에 **신규 샤드 할당 중단** (기존 샤드의 쓰기·검색은 계속 가능) | 디스크 모니터링 및 불필요 인덱스 정리/ILM 점검 |
| **High Watermark** | **90%** | 해당 노드에 있던 기존 샤드를 **여유가 있는 다른 노드로 강제 이주(Relocate)** 시작 | 데이터 노드 증설 또는 ILM 보존 기간 단축 |
| **Flood Stage** | **95%** | 데이터 손상 막기 위해 해당 노드에 샤드를 둔 **모든 인덱스에 `index.blocks.read_only_allow_delete: true` 강제 잠금** (쓰기 전면 중단!) | 디스크 공간 확보 후 자동 해제(또는 수동 `PUT /_all/_settings {"index.blocks.read_only_allow_delete": null}`) 확인 |

---

## 3. 고가용성 · 장애 RCA · Snapshot/SLM · CCR vs CCS

### 3.1 Cluster Health (Green · Yellow · Red) & `_cluster/allocation/explain`

| 상태 색상 | 정확한 기술적 의미 | 주요 원인 | 대응 긴급도 및 진단 절차 |
| :--- | :--- | :--- | :--- |
| **🟢 Green** | 모든 인덱스의 **모든 Primary Shard와 모든 Replica Shard가 정상 할당**됨 | 정상 상태 | 일상 모니터링 유지 |
| **🟡 Yellow** | 모든 **Primary Shard는 정상**이나, **하나 이상의 Replica Shard가 미할당(Unassigned)** | 노드 1대 다운, 1노드 환경에 `replicas: 1` 설정, 디스크 85% Low Watermark 초과 | 데이터 유실은 없으나 추가 장애 시 Red 위험 → 즉시 `_cluster/allocation/explain` 실행 |
| **🔴 Red** | **하나 이상의 Primary Shard가 유실/미할당**됨 | 복제본 없는 인덱스(Replica=0) 노드 다운, 디스크 손상, 노드 2대 동시 장애 | **부분 데이터 검색 불가/쓰기 실패** → 즉시 노드/디스크 복구 또는 Snapshot Restore |

```http
// Yellow 또는 Red 상태에서 "왜 샤드가 할당되지 않는가?"를 정확히 알려주는 최우선 진단 API
GET /_cluster/allocation/explain
{
  "index": "logs-payment-000012",
  "shard": 0,
  "primary": false
}
```
> **시험 함정:** Red 상태가 되었을 때 원인 조사 없이 무턱대고 `POST /_cluster/reroute?retry_failed=true`만 반복하거나 `allocate_empty_primary`를 실행하면 기존 디스크에 살아 돌아올 수 있던 Primary 데이터가 빈 샤드로 덮어써져 영구 소실됩니다! 반드시 **`_cluster/allocation/explain`** 결과를 먼저 확인하고 죽은 노드의 스토리지 복구를 최우선으로 해야 합니다.

### 3.2 Snapshot & Restore + SLM (Snapshot Lifecycle Management)

- **Replica ≠ Backup:** Replica Shard는 하드웨어 장애를 버티기 위한 **고가용성(HA)** 기능입니다. 사용자가 실수로 `DELETE /orders-*`를 날리거나 랜섬웨어/버그로 문서를 덮어쓰면 그 삭제·변조 명령이 모든 Replica에도 밀리초 만에 복제됩니다.
- **Snapshot 동작 원리:** S3, GCS, Azure Blob, 공유 NFS 저장소(`_snapshot` Repository)에 **Lucene 세그먼트 단위 증분(Incremental) 백업**을 수행합니다. 첫 스냅샷만 전체 세그먼트를 올리고 이후에는 새로 생긴 세그먼트만 전송하며, 오래된 스냅샷을 지워도 다른 스냅샷이 참조하는 세그먼트는 안전하게 보존됩니다.
- **SLM (Snapshot Lifecycle Management):** 정해진 Cron 스케줄(`0 30 2 * * ?`)에 따라 자동 스냅샷을 찍고 `retention`(예: `expire_after: 30d`, `min_count: 5`) 정책으로 만료 스냅샷을 자동 정리합니다.

> **절대 금지 안티패턴:** 실행 중인 Elasticsearch의 데이터 디렉터리(`/var/lib/elasticsearch`)를 `tar`나 `rsync`로 파일시스템 직접 복사해 백업하면, 복사 도중 Lucene 세그먼트가 Flush/Merge되며 파일 간 정합성이 깨져 복구 불가능한 손상 백업이 됩니다.

### 3.3 Shard Allocation Awareness & 무중단 Rolling Restart 절차

멀티 가용영역(AZ) 환경에서 Primary와 같은 Replica가 우연히 같은 AZ의 다른 서버에 들어가면, 해당 AZ 정전 시 둘 다 죽어 클러스터가 Red가 됩니다. 이를 막기 위해 각 노드 `elasticsearch.yml`에 `node.attr.zone: ap-northeast-2a`를 지정하고 클러스터 설정에 `cluster.routing.allocation.awareness.attributes: zone`을 등록하면 Primary와 Replica가 반드시 서로 다른 AZ에 분리 배치됩니다.

#### 무중단 패치/업그레이드를 위한 Rolling Restart 5단계 정석
1. **샤드 재할당 일시 제한:** 노드 1대가 잠깐 꺼질 때 클러스터가 즉시 수백 GB를 다른 노드로 복제하지 않도록 `PUT /_cluster/settings` → `"cluster.routing.allocation.enable": "primaries"` (또는 `"none"`).
2. **Synced Flush / 쓰기 정리 후 1개 노드 중지 & 패치 기동.**
3. **노드 재조인 확인:** `_cat/nodes`에서 해당 노드 합류 확인.
4. **샤드 재할당 재개 (매우 중요!):** `"cluster.routing.allocation.enable": "all"`로 복구 → Green 상태 확인.
5. 다음 노드로 이동해 1~4 반복.

### 3.4 CCR (Cross-Cluster Replication) vs CCS (Cross-Cluster Search)

| 비교 항목 | CCR (Cross-Cluster Replication) | CCS (Cross-Cluster Search) |
| :--- | :--- | :--- |
| **핵심 메커니즘** | Leader 클러스터의 인덱스를 **Follower 클러스터로 비동기 연속 복제** (Pull 기반) | 데이터를 복사하지 않고, 연결된 원격 클러스터들(`cluster_us:logs-*`)에 **실시간 연합 검색 쿼리 전송** |
| **스토리지/네트워크 비용** | 데이터 **2배 이상 저장** 및 상시 복제 트래픽 발생 | **추가 복제 스토리지 0** (검색 시에만 요약 결과 전송) |
| **주 사용 시나리오** | **리전 간 재해복구(Active-Passive DR)**, 글로벌 지사 사용자의 로컬 초저지연 읽기 | **데이터 주권(GDPR)으로 국가별 원시 데이터 이동 금지** 시 중앙 통합 관제 대시보드 조회 |
| **제약 사항** | Follower 인덱스는 읽기 전용; 장애 승격(Failover) 시 Unfollow 절차 필요 | 원격 클러스터 중 하나가 네트워크 단절 시 `skip_unavailable: true` 옵션 없으면 검색 실패 가능 |

---

## 4. Elastic Security: Dual TLS · RBAC · DLS/FLS · SSO & SIEM

Elastic Stack 8.x부터는 **"Security by Default"** 원칙에 따라 별도 설정 없이도 설치 직후 TLS와 인증이 자동 구성됩니다.

### 4.1 이중 계층 TLS 암호화 (Transport Layer vs HTTP Layer)

| TLS 계층 | 기본 포트 | 통신 대상 | 보안 요구 수준 및 미적용 시 치명적 위험 |
| :--- | :---: | :--- | :--- |
| **Transport Layer TLS** | **9300** | **클러스터 내부 노드 간** 통신 (샤드 복제, 클러스터 상태 동기화) | **상호 인증(mTLS) 프로덕션 필수!** 이 계층이 평문이면 내부망 공격자가 가짜 노드를 클러스터에 조인(`join`)시켜 모든 인덱스를 자기 샤드로 복제해 탈취 가능 |
| **HTTP Layer TLS** | **9200** | **클라이언트(Kibana, Logstash, Agent, API) ↔ 클러스터** REST 통신 | HTTPS 암호화 필수; API Key 및 Bearer 토큰, 검색 페이로드 스니핑 방어 |

### 4.2 RBAC · Document-Level Security (DLS) · Field-Level Security (FLS)

하나의 공용 인덱스(`hr-employee-logs`)를 여러 부서가 공유해야 할 때, 인덱스를 부서마다 쪼개지 않고도 Elastic RBAC Role 한 번으로 행(Row)과 열(Column)을 정밀하게 통제할 수 있습니다.

- **Index Privileges:** `read`, `write`, `create_index`, `manage`, `all` 등을 인덱스 패턴(`logs-web-*`) 단위로 최소 권한 부여.
- **DLS (Document-Level Security):** Role 내부에 Query DSL 필터를 내장해 **특정 조건을 만족하는 문서(행)만 조회 허용**.
- **FLS (Field-Level Security):** Role 내부에 `grant` 또는 `except` 필드 목록을 지정해 **민감 필드(열, 예: `salary`, `ssn`)를 아예 숨김**.

```json
POST /_security/role/hr_korea_analyst
{
  "cluster": ["monitor"],
  "indices": [
    {
      "names": ["hr-employees-*"],
      "privileges": ["read", "view_index_metadata"],
      "query": {
        "term": { "region.keyword": "KR" }
      },
      "field_security": {
        "grant": ["name", "department", "region", "@timestamp"],
        "except": ["salary", "national_id"]
      }
    }
  ]
}
```
- **API Key 인증:** 마이크로서비스, Logstash, CI/CD 파이프라인에는 사람이 쓰는 username/password나 `superuser` 역할 대신 만료 기한과 최소 인덱스 권한이 스코핑된 **API Key**(`POST /_security/api_key`)를 발급해 자격증명 유출 반경을 최소화합니다.

### 4.3 엔터프라이즈 SSO 페더레이션 (`authc.realms`) & Role Mapping

- **지원 Realm:** `saml` (SAML 2.0), `oidc` (OpenID Connect), `ldap`/`active_directory`, `pki` (클라이언트 인증서), `native` (ES 내장 유저 DB), `file`.
- **Realm `order` 체인:** `elasticsearch.yml`의 `xpack.security.authc.realms.<type>.<name>.order` 숫자가 작은 순서대로 인증을 시도합니다. IdP 장애 시 비상 복구를 위해 `native` 또는 `file` Realm을 안전하게 남겨두고, 일반 직원은 IdP 그룹 속성과 Elastic Role을 연결하는 **Role Mapping API**(`PUT /_security/role_mapping/...`)로 퇴사 시 즉시 권한을 자동 회수합니다.

### 4.4 Elastic Security SIEM · EQL 상관 탐지 · Audit Logging

Elastic Security는 ECS 정규화 데이터 위에서 작동하는 통합 SIEM 및 XDR 플랫폼입니다.

- **Detection Rules 5가지 유형:** Custom Query(KQL), Threshold(횟수 초과), Event Correlation (**EQL**), Indicator Match(위협 인텔리전스), Machine Learning Anomaly.
- **EQL (Event Query Language) 시퀀스 상관 탐지:** 단일 로그인 실패 알람은 오탐이 너무 많지만, EQL은 시간 순서(`sequence by`)를 추적해 다단계 APT 공격을 정확히 잡아냅니다.

```text
sequence by host.id with maxspan=5m
  [process where process.name == "powershell.exe" and process.args : "*EncodedCommand*"]
  [network where destination.port == 4444 and event.type == "start"]
```
- **Audit Logging (`xpack.security.audit.enabled: true`):** 누가 언제 로그인에 성공/실패했는지, 어떤 Role이 수정되었는지, 누가 민감 인덱스에 접근했는지를 별도 감사 로그(`_audit.json` 또는 전용 모니터링 클러스터)로 남겨 금융·공공 컴플라이언스 증적을 확보합니다.


---

## 6. 실전 클러스터 사이징 계산 · 장애 RCA & 보안 감사 체크리스트

### 6.1 프로덕션 클러스터 스토리지 및 노드 사이징 공식

실무에서 일일 유입 로그량 기준으로 Data Node 스펙과 샤드 수를 산정하는 표준 계산 절차입니다.

1. **일일 원시 로그량 ($R$):** 예) 하루 **500 GB/day** 원시 JSON 로그 유입, Hot 보존 **7일**, Warm 보존 **23일** (총 30일 로컬 보관), Replica **1개**.
2. **디스크 점유 배수 적용:**
   - 원본 JSON 대비 Lucene 압축·역색인·Doc Values 합계는 보통 **원시 크기의 약 1.1배 ~ 1.3배** (보수적으로 `1.2x`, Nori/다수 keyword 서브필드가 많으면 더 증가).
   - **Replica 1개 포함:** 총 데이터 크기 = $\text{원시 크기} \times 1.2 \times (1 + 1\text{ replica}) = \text{원시 크기} \times 2.4$.
   - **Disk Watermark(85%) + OS 오버헤드 여유분:** 실제 프로비저닝 디스크는 계산된 데이터 크기를 `0.75`(75% 이하 가동 목표)로 나누어 확보합니다.
3. **예시 계산 (Hot 7일 계층):**
   - 7일 원시량 = $500\text{ GB} \times 7 = 3.5\text{ TB}$.
   - Replica + 색인 오버헤드 = $3.5\text{ TB} \times 2.4 = 8.4\text{ TB}$.
   - 75% 목표 디스크 용량 = $8.4 / 0.75 \approx \mathbf{11.2\text{ TB}}$ (예: 2TB NVMe × 6대 Hot 노드).
4. **메모리·샤드 계산:**
   - 각 Hot 노드를 **64 GB RAM + 31 GB JVM Heap**으로 구성하면 노드당 권장 샤드 상한은 $31 \times 20 = 620$개.
   - 하루 500GB 원시 데이터(Primary 기준 ~600GB/일)를 샤드당 50GB로 롤오버하면 하루 약 **12개 Primary + 12개 Replica = 24샤드/일** → 7일치 총 168샤드(노드당 불과 28샤드)로 매우 쾌적하게 유지됩니다.

### 6.2 프로덕션 장애 Top 5 RCA 플레이북

| 장애 증상 / 에러 메시지 | 1차 진단 API / 명령 | 근본 원인 | 즉시 복구 및 영구 재발 방지 |
| :--- | :--- | :--- | :--- |
| **`FORBIDDEN/12/index read-only / allow delete`** | `GET /_cat/allocation?v` | 데이터 노드 디스크 **95% Flood Stage Watermark** 초과 | 불필요 인덱스 삭제 또는 ILM 정리로 디스크 85% 이하 확보 → `read_only_allow_delete: null` 해제 확인 |
| **`EsRejectedExecutionException` (429)** | `GET /_cat/thread_pool/write,search?v` | `_bulk` 배치 과다/단건 호출 폭주 또는 무거운 쿼리 적체 | `_bulk` 5~15MB 단위 조절, 클라이언트 Exponential Backoff 적용, 샤드/노드 수평 확장 |
| **`circuit_breaking_exception` (Data too large)** | `GET /_nodes/stats/breakers` | `fielddata` 활성화, 고카디널리티 중첩 `aggs`, 깊은 `from` 페이징 | `text` 집계 대신 `.keyword` 사용, `size: 0` 및 `search_after` 전환, 오버샤딩 해소 |
| **클러스터 `Red` + `MasterNotDiscoveredException`** | `GET /_cluster/state/master_node` & 로그 | Master-eligible 노드 2대 구성 중 1대 다운 (정족수 2 미달) 또는 GC 30초+ 멈춤 | 전용 Master **3대 이상 홀수** 구성, `bootstrap.memory_lock: true`, 힙 31GB 상한 준수 |
| **Kibana Alerting / Fleet 전체 비활성화** | Kibana 로그 (`encryptedSavedObjects`) | `kibana.yml`에 `encryptionKey` 미설정 또는 다중 Kibana 노드 간 키 불일치 | 모든 Kibana 노드의 `kibana.yml`에 동일한 32자+ `xpack.encryptedSavedObjects.encryptionKey` 적용 |

### 6.3 엔터프라이즈 보안 감사(Security Audit) 필수 6대 체크리스트

- **[ ] Transport Layer(9300) mTLS 활성화:** `xpack.security.transport.ssl.enabled: true` 및 `verification_mode: full`(또는 `certificate`)로 비인가 노드의 클러스터 조인을 차단했는가?
- **[ ] HTTP Layer(9200) HTTPS 적용:** 클라이언트 및 Kibana 통신이 평문 HTTP가 아닌 CA 서명 인증서 기반 HTTPS로 암호화되어 있는가?
- **[ ] 최소 권한 RBAC + API Key:** Logstash, Beats, 외부 앱이 `elastic` 슈퍼유저 대신 전용 최소 권한 Role이나 만료 기한이 있는 **API Key**를 사용하는가?
- **[ ] DLS / FLS 데이터 계층 통제:** Kibana Spaces 분리와 별개로, 공용 인덱스 내 타 부서 행(`query`)과 민감 열(`field_security.except`)을 Elasticsearch Role로 잠갔는가?
- **[ ] 중앙 SSO & Role Mapping:** Okta/Entra ID 등 SAML/OIDC IdP와 연동해 퇴사자 계정이 중앙에서 즉시 회수되도록 구성했는가?
- **[ ] Audit Logging & SLM 백업:** `xpack.security.audit.enabled: true`로 권한 변경/접근 이력을 기록하고, `_snapshot` + SLM으로 오브젝트 스토리지 증분 백업 및 **분기별 실제 복구 테스트(Restore Drill)**를 수행하는가?

### 6.4 Domain 4 실전 시험 빈출 함정 Q&A

1. **Q. 256GB RAM을 탑재한 베어메탈 서버를 구매했다. 단일 Elasticsearch 노드에 JVM Heap을 `-Xmx128g`로 설정하면 가장 빠를까?**
   - **A. 아닙니다 (최악의 설정).** 단일 JVM Heap은 Compressed OOPs 최적화가 깨지는 **32GB 경계(실무 30~31GB)**를 절대 넘기지 말아야 하며, RAM의 50% 이상은 Lucene용 OS Page Cache로 남겨야 합니다. 256GB 서버라면 64GB RAM/31GB 힙 스펙의 컨테이너·VM 노드로 쪼개거나 여러 중형 노드로 스케일 아웃해야 합니다.
2. **Q. 실수로 `DELETE /orders-2026*` 명령을 실행해 인덱스를 통째로 날렸다. 다행히 모든 인덱스에 `number_of_replicas: 2`가 걸려 있었다. Replica에서 데이터를 복구할 수 있는가?**
   - **A. 불가능합니다.** `DELETE` 명령은 Primary와 모든 Replica에 즉시 복제되어 물리적으로 함께 삭제됩니다. 이 상황에서 데이터를 살릴 수 있는 유일한 수단은 사전에 S3/NFS 등에 떠둔 **`_snapshot`**뿐입니다.
3. **Q. Kibana에서 `logs-*`에 대한 Space A(개발팀)와 Space B(보안팀)를 분리했다. 이제 개발팀 직원이 `logs-security-*` 데이터를 절대 볼 수 없게 되었는가?**
   - **A. 아닙니다.** Kibana Space는 대시보드·시각화 등 UI Saved Object만 분리할 뿐입니다. 개발팀 Role에 여전히 `logs-*` 읽기 권한이 있다면 Dev Tools Console이나 API로 `logs-security-*`를 조회할 수 있으므로, 반드시 **Elasticsearch Role에서 인덱스 권한과 DLS/FLS를 제한**해야 합니다.


### 6.5 Kibana Dev Tools Console & Saved Objects 백업/이관 전략

운영자가 Kibana에서 대시보드, Lens 시각화, Data View, Alerting Rule을 구축한 뒤 개발(Dev) 환경에서 운영(Prod) 환경으로 안전하게 배포(GitOps)하려면 **Kibana Saved Objects API**를 활용합니다.

- **Export / Import API:**
  - 내보내기: `POST /api/saved_objects/_export` (`type: ["dashboard", "lens", "index-pattern"]`, `includeReferencesDeep: true` 옵션으로 대시보드가 참조하는 하위 Data View와 시각화까지 한 번에 `.ndjson` 번들로 추출).
  - 가져오기: `POST /api/saved_objects/_import?overwrite=true`로 운영 Kibana Space에 무중단 반영.
- **주의할 시스템 인덱스 직접 수정 금지:** `.kibana*` 시스템 인덱스를 Elasticsearch `_doc` API로 직접 수정·삭제하면 스키마 버전 불일치로 Kibana 기동 자체가 실패할 수 있습니다. 반드시 **Kibana REST API (`/api/saved_objects/...`)**를 통해서만 관리해야 합니다.
- **Dev Tools Console 보안 통제:** Dev Tools는 매우 강력한 REST API 실행기이므로 운영 환경에서는 일반 뷰어(Viewer) 사용자 Role에서 `Kibana Feature Privileges → Dev Tools`를 비활성화하고, 관리자/SRE Role에만 제한적으로 허용하는 것이 보안 모범 사례입니다.
