# ☸️ Domain 2. 쿠버네티스 핵심 아키텍처 & 오브젝트 완전 정복 교재 (Kubernetes Fundamentals)

> **공식 출제 비중**: **44% ~ 46% (KCNA 전체 시험의 거의 절반을 차지하는 최핵심 영역!)**  
> **교재 목표**: 쿠버네티스 클러스터 내부에서 **`kubectl apply` 한 줄이 실행될 때 Control Plane과 Worker Node 사이에서 벌어지는 전 과정을 바이트 수준으로 이해**하고, Kubernetes API 객체 모델, 6대 워크로드 컨트롤러, 고급 스케줄링, 네트워킹(Service/Ingress/Gateway API), 스토리지(PV/PVC/SC), 보안(RBAC/SA)을 실전 매니페스트와 함께 완벽 마스터합니다.  
> **공식 1차 참조**: [Kubernetes Components ↗](https://kubernetes.io/docs/concepts/overview/components/) | [Kubernetes API Concepts ↗](https://kubernetes.io/docs/reference/using-api/api-concepts/) | [Gateway API Docs ↗](https://gateway-api.sigs.k8s.io/)

---

<figure class="textbook-figure">
  <img src="./assets/images/01-k8s-cluster-architecture.svg" alt="쿠버네티스 클러스터 전체 아키텍처: Control Plane(kube-apiserver, etcd, kube-scheduler, controller-manager)과 Worker Node(kubelet, kube-proxy, CRI/CNI/CSI, Pods)" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 2-1] 쿠버네티스 클러스터 전체 아키텍처 (Control Plane &amp; Worker Nodes)</strong> — 모든 컴포넌트는 중앙 허브인 <code>kube-apiserver</code>의 Watch 스트림을 통해서만 비동기 협력합니다.</figcaption>
</figure>

## 2.1 Control Plane (제어 평면) 5대 컴포넌트 내부 메커니즘 심층 해부

쿠버네티스의 천재성은 **Hub-and-Spoke 비동기 이벤트 아키텍처**에 있습니다. 스케줄러가 kubelet에게 직접 전화를 걸어 "이 파드 실행해"라고 명령하지 않습니다. 모든 컴포넌트는 오직 **`kube-apiserver`** 를 중심으로 상태(State)를 읽고(Watch) 쓸(Patch/Update) 뿐입니다.

### 2.1.1 `kube-apiserver` — 클러스터의 유일한 관문 & 요청 처리 파이프라인

`kubectl apply -f deploy.yaml` 명령을 치면 HTTP REST 요청이 `kube-apiserver (:6443)`에 도착해 정확히 **5단계 파이프라인**을 통과합니다:

```text
[kubectl / SDK / kubelet]
          │ HTTPS (TLS 1.3)
          ▼
  ┌─────────────────────────────────────────────────────────────────────┐
  │ 1. Authentication (인증)   : x509 인증서 / OIDC JWT / SA Token 검증 │
  │          ▼ (실패 시 401 Unauthorized)                                │
  │ 2. Authorization (인가)    : RBAC / Node / Webhook 권한 대조        │
  │          ▼ (실패 시 403 Forbidden)                                   │
  │ 3. Mutating Admission      : 기본값 주입, Sidecar 자동 삽입 등 변형 │
  │          ▼                                                          │
  │ 4. Schema Validation       : OpenAPI / CRD 스키마 유효성 검증       │
  │          ▼                                                          │
  │ 5. Validating Admission    : PodSecurity / OPA / Kyverno 정책 검증  │
  └───────────────────────────────┬─────────────────────────────────────┘
                                  ▼ (모두 통과 시)
                           [etcd 영구 저장]
```

* **Stateless 수평 확장**: API 서버 자체에는 상태가 없으므로 고가용성(HA) 클러스터에서 3대 이상을 Active-Active로 띄우고 앞단에 로드밸런서(`:6443`)를 둡니다.
* **유일한 `etcd` 통신 주체**: 클러스터의 그 어떤 컴포넌트도 `etcd`에 직접 접근하지 않습니다. 보안과 스키마 일관성(Optimistic Concurrency Control — `resourceVersion`)을 `kube-apiserver`가 단일 지점에서 강제하기 위함입니다.
* **List-and-Watch & Shared Informer**: 컨트롤러와 kubelet이 매초 폴링(Polling)하면 API 서버가 과부하됩니다. 대신 최초 1회 목록 조회(`List`) 후 변경분만 실시간 스트리밍(`Watch`)으로 구독하고 로컬 인메모리 캐시(Informer)를 유지합니다.

### 2.1.2 `etcd` — 분산 키-값 저장소 & Raft 합의 알고리즘

* **역할**: 클러스터의 모든 리소스(Pod, Deployment, Secret, ConfigMap, Node 상태)의 **단일 진실 공급원(Single Source of Truth)** 입니다.
* **MVCC (Multi-Version Concurrency Control)**: 키를 덮어쓸 때 기존 값을 바로 지우지 않고 **Revision 번호**를 증가시키며 이력을 유지합니다. 덕분에 API 서버의 `Watch`가 특정 리비전 이후의 변경 이벤트를 유실 없이 스트리밍할 수 있습니다.
* **Raft 합의 알고리즘과 쿼럼(Quorum) 공식**:
  * 분산 환경에서 네트워크 단절(Split-Brain)이 발생해도 데이터 일관성을 지키기 위해 과반수 동의(**Quorum**)를 요구합니다:
    $$Q = \lfloor N / 2 \rfloor + 1$$
  * **노드 수별 내결함성 비교**:
    * `N = 1`: 쿼럼 1, 장애 허용 0 (단일 장애점 — 개발용)
    * `N = 3`: 쿼럼 2, 장애 허용 1 (**최소 프로덕션 HA 권장**)
    * `N = 4`: 쿼럼 3, 장애 허용 1 (**짝수 구성 안티패턴!** 3대보다 비싸고 쓰기 지연만 늘어나며 장애 허용도는 똑같이 1대)
    * `N = 5`: 쿼럼 3, 장애 허용 2 (대규모 미션 크리티컬 클러스터)
* **디스크 I/O 민감도**: `etcd`는 모든 쓰기 전 WAL(Write-Ahead Log)을 디스크에 `fsync`하므로, 반드시 저지연 **SSD / NVMe** 전용 디스크를 사용해야 리더 선출 타임아웃을 막을 수 있습니다.

### 2.1.3 `kube-scheduler` — 2단계 파드 배치 의사결정 엔진

`kube-scheduler`는 API 서버를 Watch하다가 `spec.nodeName`이 비어 있는(`Pending`) 신규 파드를 발견하면 아래 2단계 파이프라인을 수행합니다:

1. **Filtering (예선 — 실행 불가능 노드 탈락)**:
   * `NodeResourcesFit`: 노드의 남은 Allocatable CPU/Memory가 파드의 `resources.requests`를 수용할 수 있는가?
   * `TaintToleration`: 노드의 `NoSchedule` / `NoExecute` Taint를 파드가 견딜 수 있는가?
   * `NodeAffinity / NodeName`: 파드의 `nodeSelector` 또는 Hard `nodeAffinity` 조건과 일치하는가?
   * `VolumeZone`: 파드가 요구하는 PV/EBS 볼륨의 가용 영역(AZ)과 노드 AZ가 일치하는가?
2. **Scoring (본선 — 통과 노드에 0~100점 채점)**:
   * `LeastAllocated` / `BalancedAllocation`: 자원이 여유롭고 CPU·메모리 비율이 균형 잡힌 노드에 가점.
   * `ImageLocality`: 파드가 사용할 컨테이너 이미지가 이미 캐시되어 있는 노드에 가점.
   * `PodTopologySpread` / Soft `Affinity`: 장애 도메인(호스트/AZ) 분산 극대화.
3. **Binding**: 최고점 노드를 선택해 API 서버에 `Binding` 객체를 전송합니다. (**주의: 스케줄러는 파드를 직접 실행하지 않습니다! 실행은 해당 노드의 `kubelet`이 Watch로 감지해 수행합니다.**)

### 2.1.4 `kube-controller-manager` & `cloud-controller-manager`

* **`kube-controller-manager`**: 수십 개의 내장 제어 루프를 단일 프로세스 안에서 고루틴으로 실행합니다.
  * `Deployment Controller` → `ReplicaSet` 생성/갱신
  * `ReplicaSet Controller` → 부족한 수만큼 `Pod` 생성, 초과 시 삭제
  * `Node Controller` → 노드 하트비트(`Lease` 객체 10초 주기) 중단 시 40초 후 `Unknown`, 5분 후 파드 퇴거
  * `EndpointSlice Controller` → Service 셀렉터와 일치하는 `Ready=True` 파드 IP를 100개 단위 슬라이스로 실시간 갱신 (Kubernetes v1.33에서 레거시 `Endpoints` API 공식 Deprecated!)
  * `Job / CronJob / Namespace / ServiceAccount Controller`
* **`cloud-controller-manager` (CCM)**: 쿠버네티스 코어 바이너리에서 AWS/GCP/Azure 등 특정 클라우드 종속 코드를 완전히 떼어낸 Out-of-Tree 컨트롤러. `Service type: LoadBalancer` 생성 시 AWS NLB/ALB 프로비저닝, 클라우드에서 삭제된 VM 노드 자동 정리 등을 담당합니다.

---

## 2.2 Worker Node (워커 노드) 3대 핵심 컴포넌트 & `kubectl apply` 전체 여정

### 2.2.1 `kubelet` (노드 현장 에이전트)
* 쿠버네티스 파드가 아니라 **노드 OS의 `systemd` 데몬**으로 직접 실행됩니다.
* 자기 노드에 배정된 `PodSpec`을 API 서버에서 받아 **CRI(Container Runtime Interface)** gRPC 호출로 `containerd`/`CRI-O`에 샌드박스(`Pause` 컨테이너) 및 앱 컨테이너 생성을 지시합니다.
* **PLEG (Pod Lifecycle Event Generator)**: 컨테이너 상태를 주기적으로 수집해 API 서버에 보고하고, `Startup`/`Readiness`/`Liveness` 프로브를 직접 실행합니다.
* **Static Pods**: API 서버 연결 없이도 로컬 디렉토리(`/etc/kubernetes/manifests`)의 YAML 파일을 감시해 컨트롤 플레인 파드 자체를 부트스트랩합니다.

### 2.2.2 `kube-proxy` (노드 네트워크 프록시) — iptables vs IPVS vs eBPF
* 각 노드에 `DaemonSet`으로 실행되며 `Service`와 `EndpointSlice` 변경을 Watch해 **Service 가상 IP(VIP)로 향하는 패킷을 실제 백엔드 파드 IP로 DNAT 라우팅**합니다.
* **iptables 모드**: 커널 Netfilter 규칙을 순차 탐색 ($O(N)$). 소규모 클러스터에서 기본 안정성 우수.
* **IPVS 모드**: 커널 해시 테이블 기반 $O(1)$ 조회 + Round-Robin, Least Connection 등 정교한 L4 로드밸런싱 지원.
* **eBPF (`Cilium` kube-proxy replacement)**: 아예 `kube-proxy`를 제거하고 리눅스 커널 소켓 레벨 eBPF 프로그램으로 초고속 패킷 처리 (현대 대규모 프로덕션 표준!).

### 2.2.3 실전 시퀀스: `kubectl apply -f deploy.yaml` 실행 시 내부에서 벌어지는 8단계

```text
1. [kubectl]       ──▶ HTTPS POST /apis/apps/v1/namespaces/default/deployments ──▶ [kube-apiserver]
2. [apiserver]     ──▶ AuthN ➔ AuthZ(RBAC) ➔ Admission ➔ Deployment 객체를 [etcd]에 저장
3. [Deploy Ctrl]   ──▶ Watch로 새 Deployment 감지 ➔ [ReplicaSet] 객체 생성 요청 ──▶ [apiserver/etcd]
4. [RS Ctrl]       ──▶ Watch로 새 ReplicaSet 감지 ➔ replicas=3 만큼 빈 [Pod] 객체 생성 ──▶ [etcd]
5. [Scheduler]     ──▶ Watch로 nodeName="" 인 Pending Pod 감지 ➔ Filtering/Scoring ➔ Binding 기록
6. [kubelet]       ──▶ Watch로 자기 노드에 배정된 Pod 감지 ➔ CRI(containerd)로 이미지 Pull & 컨테이너 구동
7. [CNI Plugin]    ──▶ 파드에 고유 클러스터 IP 할당(veth pair + 라우팅 테이블)
8. [EndpointSlice] ──▶ 파드 ReadinessProbe 성공 감지 ➔ Service 백엔드 IP 목록 추가 ➔ [kube-proxy] 규칙 반영!
```

---

## 2.3 Kubernetes API 객체 모델 완전 해부 (GVK, Spec vs Status, Metadata)

쿠버네티스의 모든 리소스 YAML은 동일한 **4대 최상위 필드**를 따릅니다:

```yaml
apiVersion: apps/v1          # Group(apps) + Version(v1) — 핵심 코어 그룹은 v1만 표기
kind: Deployment             # 리소스 종류 (GVK: Group-Version-Kind)
metadata:                    # 리소스 신원: name, namespace, uid, labels, annotations, ownerReferences, finalizers
  name: payment-api
  namespace: commerce
  labels:
    app.kubernetes.io/name: payment-api
    tier: backend
    env: prod
  annotations:
    prometheus.io/scrape: "true"
spec:                        # 사용자가 선언한 '원하는 상태(Desired State)'
  replicas: 3
status:                      # 쿠버네티스 컨트롤러가 기록하는 '현재 상태(Current State)' — 사용자가 직접 수정 불가!
  readyReplicas: 3
```

### 2.3.1 핵심 API 메커니즘 5종
1. **API Groups & Versions**: 안정성에 따라 `v1alpha1`(실험, 기본 비활성) → `v1beta1`(검증, 스키마 소폭 변경 가능) → `v1`(GA, 장기 하위 호환 보장)으로 진화합니다.
2. **Labels vs Annotations**:
   * **`Labels` (식별·선택용 키-값)**: `Service`, `Deployment`, `NetworkPolicy`가 대상 파드를 묶을 때 **Selector로 쿼리하는 인덱스 키**입니다 (짧은 값, 63자 제한).
   * **`Annotations` (비식별 메타데이터)**: Ingress 리라이트 규칙, Prometheus 스크래핑 설정, Git 커밋 해시 등 도구·운영자가 읽는 대용량 부가 정보입니다 (Selector 쿼리 불가).
3. **Namespaces (가상 클러스터 격리)**: 하나의 물리 클러스터를 팀/환경(`dev`, `staging`, `prod`)별로 논리 분할합니다.
   * **네임스페이스 소속 리소스**: `Pod`, `Deployment`, `Service`, `ConfigMap`, `Secret`, `PVC`, `Role`.
   * **클러스터 전역(비네임스페이스) 리소스**: `Node`, `PersistentVolume`, `StorageClass`, `Namespace`, `ClusterRole`, `CRD`.
4. **OwnerReferences & Cascading Garbage Collection**: `Deployment` → `ReplicaSet` → `Pod`는 `metadata.ownerReferences`로 부모-자식 연결되어 있어, Deployment를 삭제하면 하위 ReplicaSet과 Pod가 자동으로 연쇄 정리됩니다.
5. **Finalizers (안전 삭제 보호 잠금)**: `metadata.finalizers` 배열에 값이 남아 있으면(예: `kubernetes.io/pvc-protection`) 리소스 삭제 요청 시 `deletionTimestamp`만 찍히고 `Terminating` 상태로 보류됩니다. 컨트롤러가 정리 작업을 끝내고 Finalizer를 제거해야 비로소 `etcd`에서 영구 삭제됩니다.

---

## 2.4 파드(Pod)와 6대 워크로드 컨트롤러 심층 비교 & 실전 YAML

<figure class="textbook-figure">
  <img src="./assets/images/02-pod-lifecycle-workloads.svg" alt="Pod 내부 Init/Main/Sidecar 구조와 Deployment, DaemonSet, StatefulSet, Job/CronJob 컨트롤러 비교" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 2-2] 파드 내부 멀티 컨테이너 패턴과 5대 워크로드 컨트롤러 비교</strong> — Kubernetes v1.33에서 정식 GA된 <strong>Native Sidecar</strong>(<code>initContainers</code> + <code>restartPolicy: Always</code>)를 포함한 최신 파드 수명주기 구조입니다.</figcaption>
</figure>

### 2.4.1 Pod 내부 구조와 컨테이너 패턴 (Native Sidecar GA — K8s v1.33!)
* **왜 컨테이너 1개가 아니라 'Pod'가 최소 단위인가?**: 밀접하게 결합된 주 앱과 보조 프로세스(로그 수집기, Envoy 프록시)가 **단일 IP(`localhost` 통신), 단일 IPC 네임스페이스, 공유 볼륨(`emptyDir`)** 을 원자적으로 함께 스케줄링·이동·종료할 수 있도록 감싼 래퍼(Wrapper)이기 때문입니다.
* **Pause(Infra) 컨테이너**: 파드 기동 시 가장 먼저 떠서 Network Namespace를 붙잡아 두는 초경량 컨테이너. 앱 컨테이너가 크래시되어 재시작해도 파드 IP가 바뀌지 않는 이유가 바로 Pause 컨테이너 덕분입니다.
* **Native Sidecar (Kubernetes v1.33 Stable/GA!)**:
  * 과거 일반 `containers`에 사이드카를 넣으면 `Job`의 메인 컨테이너가 끝났는데도 사이드카가 계속 살아있어 Job이 영원히 `Running`으로 멈추는 고질병이 있었습니다.
  * **해법**: `initContainers` 안에 **`restartPolicy: Always`** 를 지정하면, ① 메인 컨테이너보다 **먼저 기동**되고(프록시/네트워크 준비 보장), ② 메인 컨테이너 실행 내내 살아있다가, ③ 메인 컨테이너가 끝나면 **자동으로 우아하게 종료**됩니다!

```yaml
spec:
  initContainers:
  - name: envoy-sidecar
    image: envoyproxy/envoy:v1.31
    restartPolicy: Always     # K8s 1.33 GA Native Sidecar!
  containers:
  - name: batch-worker
    image: ghcr.io/askpapa/worker:v1.0
```

### 2.4.2 6대 워크로드 컨트롤러 의사결정 매트릭스

| 컨트롤러 | 상태 특성 | 파드 이름 & 스토리지 | 대표 실전 유스케이스 & 핵심 파라미터 |
| :--- | :--- | :--- | :--- |
| **Deployment** | 무상태 (Stateless) | 무작위 해시(`web-7d8f-x9k`), 공유/무저장 | 웹/REST API 서버. `RollingUpdate` (`maxSurge`, `maxUnavailable`), `kubectl rollout undo` |
| **ReplicaSet** | 무상태 (Stateless) | Deployment 하위 관리 객체 | 직접 생성하지 않고 항상 `Deployment`를 통해 간접 관리 |
| **DaemonSet** | 노드당 정확히 1개 | 노드 추가 시 자동 생성 | `Fluent Bit` 로그 수집, `Prometheus Node Exporter`, `Calico/Cilium` CNI (`replicas` 필드 없음!) |
| **StatefulSet** | 유상태 (Stateful) | 고정 서수(`db-0`, `db-1`), 개별 PVC | MySQL/PostgreSQL, Kafka, Elasticsearch. **`Headless Service`(`clusterIP: None`)** + `volumeClaimTemplates` 필수 |
| **Job** | 1회성 완료 배치 | 성공(`Exit 0`) 후 `Completed` | DB 마이그레이션, 일괄 데이터 변환. `completions`, `parallelism`, `backoffLimit`, `restartPolicy: OnFailure/Never` |
| **CronJob** | 주기적 스케줄 배치 | `schedule: "0 3 * * *"` | 야간 백업, 정기 리포트. `concurrencyPolicy`: `Allow` / `Forbid`(중복 방지) / `Replace` |

---

## 2.5 스케줄링, 리소스 관리(Requests/Limits/QoS) & 쿼터 제어

<figure class="textbook-figure">
  <img src="./assets/images/03-scheduling-taints-affinity.svg" alt="kube-scheduler 파이프라인, Taints & Tolerations, NodeAffinity/PodAntiAffinity, Cordon/Drain 및 QoS 퇴거 우선순위" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 2-3] 고급 스케줄링과 QoS 퇴거 우선순위</strong> — 장애 도메인 분산(<code>PodAntiAffinity</code> / <code>TopologySpreadConstraints</code>)과 메모리 고갈 시 생존 등급(<code>Guaranteed</code>) 설계 기준입니다.</figcaption>
</figure>

### 2.5.1 스케줄링 제어 4대 도구 요약
1. **`nodeSelector`**: 가장 단순한 `key: value` 1:1 매칭.
2. **`nodeAffinity`**: `In`, `NotIn`, `Exists`, `Gt` 표현식 지원. **Hard(`requiredDuringScheduling...`)** 는 미충족 시 `Pending`, **Soft(`preferredDuringScheduling...`)** 는 가중치 우선 배치.
3. **`podAffinity` / `podAntiAffinity` & `topologySpreadConstraints`**: 다른 파드와 같은 노드/AZ에 모으거나(지연 최소화), 서로 다른 노드/AZ로 흩어 고가용성(HA)을 확보 (`topologyKey: topology.kubernetes.io/zone`, `maxSkew: 1`).
4. **`Taints & Tolerations`**: 노드가 원치 않는 파드를 밀어냄(`NoSchedule`, `PreferNoSchedule`, `NoExecute`). Toleration은 "들어가도 된다는 허가증"일 뿐 "반드시 거기 가라"는 명령이 아니므로 전용 노드 격리 시 `nodeAffinity`와 반드시 병행합니다.

### 2.5.2 리소스 제어: `Requests` / `Limits` · `QoS` · `LimitRange` · `ResourceQuota`
* **CPU (압축 가능 자원)**: `1000m = 1 vCPU`. Limit 초과 시 리눅스 CFS가 **CPU Throttling(속도 제한)** 만 걸고 파드를 죽이지 않습니다.
* **Memory (비압축 자원)**: `Mi / Gi`. Limit 초과 시 커널 OOM Killer가 즉시 **`OOMKilled (Exit Code 137)`** 로 강제 종료합니다.
* **QoS 3등급 (노드 메모리 부족 시 퇴거 순서)**: `BestEffort` (미설정, 1순위 퇴거) → `Burstable` (`requests < limits`) → `Guaranteed` (모든 컨테이너 CPU/Mem `requests == limits`, 최후 보호).
* **`ResourceQuota` vs `LimitRange`** (멀티테넌트 네임스페이스 통제):
  * **`ResourceQuota`**: 네임스페이스 **전체가 쓸 수 있는 총합 상한** (예: `dev` 팀 전체 CPU 합계 최대 16코어, 파드 최대 50개).
  * **`LimitRange`**: 네임스페이스 안의 **개별 파드/컨테이너 1개당 기본값(`defaultRequest`/`default`) 및 최소·최대 한도** 강제 (개발자가 requests를 까먹고 배포해도 자동 주입!).

---

## 2.6 네트워킹(Service · Ingress · Gateway API · CoreDNS) & 스토리지 · RBAC 핵심

<figure class="textbook-figure">
  <img src="./assets/images/04-services-ingress-networking.svg" alt="Service 4대 타입, Ingress L7 라우팅, Gateway API, CoreDNS, NetworkPolicy 트래픽 흐름" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 2-4] 쿠버네티스 네트워킹 전체 계층</strong> — <code>Ingress</code>에서 차세대 표준 <code>Gateway API</code>로의 진화와 <code>ClusterIP/NodePort/LoadBalancer/Headless</code> 서비스 분기 구조입니다.</figcaption>
</figure>

### 2.6.1 Service 4대 타입 + Headless & Gateway API (차세대 표준!)
* **`ClusterIP`** (내부 고정 VIP), **`NodePort`** (`30000~32767` 모든 노드 포트 개방), **`LoadBalancer`** (클라우드 외부 LB 연동), **`ExternalName`** (외부 도메인 CNAME 매핑), **`Headless` (`clusterIP: None`)** (VIP 없이 DNS가 개별 파드 IP 목록을 직접 반환 — `StatefulSet` 필수).
* **Ingress의 한계와 차세대 `Gateway API` (SIG-Network 공식 표준)**:
  * 기존 `Ingress`는 HTTP/HTTPS만 지원하고, Nginx·ALB·Traefik마다 제각각인 비표준 어노테이션(`nginx.ingress.kubernetes.io/...`)이 난립하며, 인프라 운영자와 앱 개발자의 권한 분리가 어려웠습니다.
  * **Gateway API 3계층 역할 분리**:
    1. **`GatewayClass`** (인프라 공급자 — Istio, Cilium, Envoy Gateway)
    2. **`Gateway`** (클러스터 운영자 — 리스너 포트 80/443, TLS 인증서, 네임스페이스 허용 정책)
    3. **`HTTPRoute` / `GRPCRoute` / `TCPRoute`** (앱 개발자 — 가중치 기반 카나리 트래픽 분할 `weight: 90 / 10`, 헤더 변조, 경로 라우팅을 표준 YAML로 선언!)

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: checkout-canary
spec:
  parentRefs:
  - name: prod-gateway
  rules:
  - matches:
    - path: { type: PathPrefix, value: /checkout }
    backendRefs:
    - name: checkout-v1
      port: 80
      weight: 90        # 표준 필드로 카나리 90:10 분할! (비표준 어노테이션 불필요)
    - name: checkout-v2
      port: 80
      weight: 10
```

### 2.6.2 CoreDNS, 스토리지(PV/PVC/StorageClass) & RBAC 요약
* **CoreDNS FQDN**: `<service>.<namespace>.svc.cluster.local` (동일 NS에서는 `<service>`만으로 해석).
* **스토리지 추상화**: `PV`(물리 스토리지, 클러스터 전역) ↔ `PVC`(사용자 요청서, 네임스페이스 단위) ↔ `StorageClass`(동적 프로비저닝 템플릿, `WaitForFirstConsumer`로 AZ 불일치 방지). 접근 모드: `RWO`(단일 노드), `ROX`(다중 읽기), `RWX`(다중 읽기/쓰기 — NFS/EFS), `RWOP`(단일 파드).
* **RBAC 4대 조합**: `Role + RoleBinding`(단일 NS), `ClusterRole + ClusterRoleBinding`(클러스터 전역 + `nodes`/`pv` 비네임스페이스 리소스), `ClusterRole + RoleBinding`(공통 역할 정의를 특정 NS 1개에만 재사용).

---

## 2.7 실전 장애 포스트모텀 & Domain 2 자가 점검

### 📌 실전 장애 사례: `LimitRange` 누락과 `BestEffort` 파드 연쇄 OOM
* **상황**: 신규 AI 추론 워커 파드를 `requests`/`limits` 없이(`BestEffort`) 배포했는데, 트래픽 증가 시 워커 1개가 노드 메모리 32GB를 독점해 같은 노드의 핵심 API 파드까지 메모리 압박(`MemoryPressure`)으로 축출됨.
* **해법**: 네임스페이스에 `LimitRange`(기본 requests/limits 자동 강제)와 `ResourceQuota`(팀 총량 상한)를 적용하고, 핵심 결제/API 파드는 `requests == limits`(`Guaranteed` QoS) + 높은 `PriorityClass`로 보호.

### ✅ Domain 2 마스터 체크리스트
- [ ] `kubectl apply` 한 줄이 `apiserver → etcd → Deployment/RS Controller → Scheduler → kubelet → CRI/CNI → EndpointSlice/kube-proxy`로 흘러가는 8단계를 막힘없이 설명할 수 있는가?
- [ ] `etcd`에서 짝수 노드(4대)가 왜 3대보다 비효율적인지 쿼럼 공식($Q=\lfloor N/2 \rfloor + 1$)으로 증명할 수 있는가?
- [ ] Native Sidecar(K8s v1.33 GA)가 기존 Sidecar의 어떤 문제를 해결하는지 설명할 수 있는가?
- [ ] 기존 `Ingress` 대비 `Gateway API`의 3계층 역할 분리(`GatewayClass` / `Gateway` / `HTTPRoute`) 장점을 설명할 수 있는가?
---

## 2.8 심층 실전 랩: 프로덕션급 Deployment · StatefulSet · NetworkPolicy · RBAC 풀 매니페스트

### Lab 2-A. 고가용성 프로덕션 Deployment (Guaranteed QoS + PDB + TopologySpread + 3대 Probe)
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: checkout-api
  namespace: commerce
spec:
  replicas: 4
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0       # 무중단 보장: 새 파드가 Ready 되기 전까지 기존 파드 종료 금지!
  selector:
    matchLabels: { app: checkout-api }
  template:
    metadata:
      labels: { app: checkout-api }
    spec:
      serviceAccountName: checkout-sa
      automountServiceAccountToken: false   # 불필요한 API 서버 토큰 마운트 차단
      topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: topology.kubernetes.io/zone
        whenUnsatisfiable: DoNotSchedule
        labelSelector:
          matchLabels: { app: checkout-api }
      containers:
      - name: api
        image: ghcr.io/askpapa/checkout-api:v3.2.0
        ports: [{ containerPort: 8080 }]
        resources:                           # requests == limits -> Guaranteed QoS!
          requests: { cpu: "500m", memory: "512Mi" }
          limits:   { cpu: "500m", memory: "512Mi" }
        startupProbe:
          httpGet: { path: /healthz, port: 8080 }
          failureThreshold: 30
          periodSeconds: 5
        readinessProbe:
          httpGet: { path: /readyz, port: 8080 }
          periodSeconds: 5
        livenessProbe:
          httpGet: { path: /healthz, port: 8080 }
          periodSeconds: 10
        lifecycle:
          preStop:
            exec: { command: ["sh", "-c", "sleep 5"] }
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: checkout-api-pdb
  namespace: commerce
spec:
  minAvailable: 3             # 노드 점검(drain) 시에도 최소 3개 파드 상시 유지
  selector:
    matchLabels: { app: checkout-api }
```

### Lab 2-B. StatefulSet + Headless Service + volumeClaimTemplates 완전 구성
```yaml
apiVersion: v1
kind: Service
metadata:
  name: pg-headless
  namespace: database
spec:
  clusterIP: None             # Headless Service 필수!
  selector: { app: postgres }
  ports: [{ name: pg, port: 5432 }]
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: pg
  namespace: database
spec:
  serviceName: pg-headless
  replicas: 3                 # pg-0.pg-headless.database.svc.cluster.local 등으로 고정 DNS 부여
  selector:
    matchLabels: { app: postgres }
  template:
    metadata:
      labels: { app: postgres }
    spec:
      containers:
      - name: postgres
        image: postgres:16-alpine
        ports: [{ containerPort: 5432 }]
        volumeMounts:
        - name: pgdata
          mountPath: /var/lib/postgresql/data
  volumeClaimTemplates:
  - metadata: { name: pgdata }
    spec:
      accessModes: ["ReadWriteOnce"]
      storageClassName: gp3-wait-first-consumer
      resources:
        requests: { storage: 50Gi }
```

### Lab 2-C. 실전 `kubectl` 진단 및 JSONPath/Dry-Run 필수 명령어 15선
```bash
# 1. 클러스터 컴포넌트 및 API 리소스 범위(Namespaced vs Cluster-wide) 확인
kubectl api-resources --namespaced=true
kubectl api-resources --namespaced=false

# 2. 선언적 매니페스트 초고속 생성 (Dry-Run)
kubectl create deployment web --image=nginx:1.27 --replicas=3 --dry-run=client -o yaml > deploy.yaml

# 3. 리소스 스키마 현장 문서 조회 (시험·실무 최강 도구!)
kubectl explain pod.spec.containers.livenessProbe --recursive

# 4. 파드 이벤트·노드 상태·엔드포인트·권한 일괄 점검
kubectl get pods -A -o wide
kubectl get events -n commerce --sort-by='.lastTimestamp'
kubectl get endpointslices -n commerce
kubectl auth can-i get secrets --as=system:serviceaccount:commerce:checkout-sa -n commerce
```

## 2.6 🎯 실전 CBT 문제 은행 핵심 출제 포인트 & 해설 매핑 (Questions & Key Concepts)

이 섹션은 CBT 문제 은행(**questions_kcna_domain2.json 100문항**)의 모든 핵심 개념(`key_concept`), 정답 해설 및 빈출 함정 키워드와 1:1로 일치하도록 정리된 요약본입니다.

| 출제 핵심 개념 (Key Concept) | 공식 출제 의도 및 쿠버네티스 원리 | CBT 대표 오답 함정 & 판별 포인트 |
| :--- | :--- | :--- |
| **Control Plane 컴포넌트 분담** | • **kube-apiserver**: 유일하게 etcd와 직접 통신하는 관문 REST API<br>• **etcd**: 분산 합의(Raft) 기반 고가용성 키-값 저장소<br>• **kube-scheduler**: 노드 리소스 평가 후 파드 배치 결정<br>• **kube-controller-manager**: Desired State 수렴 제어 루프 | • kube-scheduler는 파드를 직접 실행하는 프로세스가 아님 (실행은 워커 노드의 kubelet이 담당).<br>• etcd와 직접 통신할 수 있는 컴포넌트는 오직 apiserver뿐임. |
| **Worker Node 에이전트** | • **kubelet**: 노드 데몬, PodSpec 기반 컨테이너 구동/상태 보고<br>• **kube-proxy**: 서비스 가상 IP 포워딩 (iptables/IPVS)<br>• **CRI**: 컨테이너 런타임(containerd) | • kubelet은 쿠버네티스 파드로 뜨지 않고 노드 OS의 systemd 데몬으로 직접 실행됨. |
| **워크로드 컨트롤러 5종 비교** | • **Deployment**: 무상태 롤링 업데이트<br>• **DaemonSet**: 모든 노드 1개씩 실행 (로깅/모니터링)<br>• **StatefulSet**: 고유 식별자, 순차 배포, Headless 연계, DB<br>• **Job**: 1회성 완료 작업<br>• **CronJob**: 주기적 스케줄링 | • 모니터링 데몬 배포에 Deployment를 쓰면 특정 노드에 몰릴 수 있으므로 반드시 DaemonSet 사용. |
| **서비스 4대 타입** | `ClusterIP`(내부), `NodePort`(외부 30000~32767), `LoadBalancer`(클라우드 LB), `ExternalName`(CNAME) | • Headless 서비스는 `spec.clusterIP: None`으로 설정하여 DNS 직접 질의 지원. |
| **RBAC 인가 체계** | `Role` & `RoleBinding` (네임스페이스 단위) vs `ClusterRole` & `ClusterRoleBinding` (클러스터 전역) | • 노드(`nodes`)나 네임스페이스 자체는 비네임스페이스 리소스이므로 RoleBinding이 아닌 ClusterRoleBinding 필요. |
