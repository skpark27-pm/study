# 📖 CKA 쿠버네티스 공인 관리자 완전 정복 대백과 교재 (CKA Master Textbook & Illustrated Glossary)

> **한 권으로 끝내는 쿠버네티스 아키텍처 · 실전 CLI/YAML · 트러블슈팅 도해 대백과**  
> **CKA CBT 문제은행 1,250문항 (125개 세부 유형) 100% 대응** | 8개 챕터 · 120+ 핵심 기술 심층 해부 · 아키텍처 삽화 7종 수록

---

## 🧭 교재 목차 및 챕터 바로가기 (Textbook Chapters)

<div class="textbook-toc">
  <a href="#ch1" class="toc-chip">🏗️ Ch.1 제어 평면 &amp; 클러스터 아키텍처</a>
  <a href="#ch2" class="toc-chip">📦 Ch.2 워크로드 &amp; 멀티 컨테이너 패턴</a>
  <a href="#ch3" class="toc-chip">🎯 Ch.3 고급 스케줄링 &amp; QoS 자원 제어</a>
  <a href="#ch4" class="toc-chip">🌐 Ch.4 서비스 · Ingress · CoreDNS · NetworkPolicy</a>
  <a href="#ch5" class="toc-chip">💾 Ch.5 스토리지 · PV/PVC · StorageClass · CSI</a>
  <a href="#ch6" class="toc-chip">🔐 Ch.6 API 보안 · RBAC · SecurityContext</a>
  <a href="#ch7" class="toc-chip">🔧 Ch.7 장애 진단 &amp; 트러블슈팅 매뉴얼</a>
  <a href="#ch8" class="toc-chip">⚡ Ch.8 실전 시험 영문 키워드 &amp; 에러 해독 사전</a>
</div>

> **💡 이 교재의 300% 활용법**: 각 챕터 상단의 **아키텍처 삽화(클릭 시 확대 가능 🔍)** 로 전체 데이터/제어 흐름을 머릿속에 먼저 그린 뒤, 개별 용어 카드의 **동작 원리 → 실전 YAML/CLI → CKA 오답 함정** 순서로 학습하세요. 상단 검색창에 `etcd`, `Headless`, `WaitForFirstConsumer`, `137`, `RBAC` 등을 입력하면 해당 개념 카드만 즉시 필터링됩니다.

---

<a id="ch1"></a>

## Chapter 1. 제어 평면과 클러스터 아키텍처 (Control Plane & Cluster Architecture)

쿠버네티스는 **선언적 상태 수렴(Declarative Desired State Reconciliation)** 을 기반으로 동작하는 분산 오케스트레이션 시스템입니다. 클러스터는 전역 의사결정과 상태 저장을 전담하는 **제어 평면(Control Plane)** 과 실제 컨테이너를 구동하는 **워커 노드(Worker Node)** 로 엄격히 분리됩니다.

<figure class="textbook-figure">
  <img src="./assets/images/01-k8s-cluster-architecture.svg" alt="쿠버네티스 클러스터 전체 아키텍처 다이어그램: Control Plane(kube-apiserver, etcd, kube-scheduler, controller-manager)과 Worker Node(kubelet, kube-proxy, CRI/CNI/CSI, Pods) 간 통신 구조" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 1] 쿠버네티스 클러스터 전체 아키텍처 (Control Plane &amp; Worker Nodes)</strong> — 모든 내부/외부 통신은 오직 <code>kube-apiserver</code>를 거쳐 처리되며, <code>etcd</code>에 직접 접근할 수 있는 컴포넌트는 API 서버가 유일합니다. (이미지를 클릭하면 크게 확대됩니다)</figcaption>
</figure>

### 1.1 Control Plane (컨트롤 플레인 / 마스터 노드)

* **핵심 정의**: 클러스터 전체의 뇌(Brain) 역할을 수행하는 제어 계층으로, API 요청 수신, 상태 영구 저장, 파드 스케줄링 결정, 장애 감지 및 자동 복구 제어 루프를 담당합니다.
* **구성 4대 핵심 컴포넌트**: `kube-apiserver`, `etcd`, `kube-scheduler`, `kube-controller-manager` (+ 클라우드 연동 시 `cloud-controller-manager`).
* **고가용성(HA) 토폴로지 비교**:
  * **Stacked etcd (적층형)**: 각 컨트롤 플레인 노드 내부에 etcd를 Static Pod로 함께 배치합니다. 구성이 단순하지만 노드 절반 이상 손실 시 쿼럼 상실 위험이 있습니다.
  * **External etcd (외부 전용형)**: etcd 클러스터를 별도 물리/가상 서버 풀로 분리합니다. 보안과 장애 격리가 뛰어나지만 관리 서버 수가 늘어납니다.

> **🎯 CKA 시험 함정**: 컨트롤 플레인 노드는 기본 테인트(`node-role.kubernetes.io/control-plane:NoSchedule`)가 걸려 있어 일반 워크로드 파드가 배치되지 않습니다. DaemonSet을 마스터 노드까지 띄우려면 반드시 해당 Toleration을 명시해야 합니다.

### 1.2 kube-apiserver (쿠버네티스 API 서버)

* **핵심 정의**: 클러스터의 **유일한 정문(Frontend Gateway)** 이자 RESTful HTTP/JSON API 허브입니다.
* **내부 동작 원리**:
  1. **Stateless 수평 확장**: 자체 상태를 저장하지 않으므로 로드밸런서(예: HAProxy, NLB `:6443`) 뒤에 여러 대를 Active-Active로 배치할 수 있습니다.
  2. **단일 etcd 접근자**: 스케줄러, 컨트롤러 매니저, kubelet조차 etcd와 직접 통신하지 않으며, 오직 `kube-apiserver`만 TLS 클라이언트 인증서로 etcd에 읽고 씁니다.
  3. **Watch 메커니즘**: 다른 컴포넌트들이 폴링 대신 HTTP Long-lived Watch 스트림을 열어 리소스 변경 이벤트를 실시간으로 구독합니다.
* **실전 설정 확인**: `/etc/kubernetes/manifests/kube-apiserver.yaml`에서 `--etcd-servers`, `--authorization-mode=Node,RBAC`, `--audit-policy-file` 플래그를 직접 수정합니다.

> **🎯 CKA 시험 함정**: API 서버 매니페스트 수정 후 오탈자가 있으면 API 서버 파드가 죽어 `kubectl` 명령이 `The connection to the server ...:6443 was refused` 오류로 마비됩니다. 이때는 즉시 마스터 노드의 `crictl ps -a` 및 `crictl logs <container-id>`로 문법 오류를 찾아 복구해야 합니다.

### 1.3 etcd (분산 키-값 저장소) & Raft Quorum (래프트 합의 및 쿼럼)

* **핵심 정의**: 클러스터의 모든 리소스 오브젝트, 시크릿, 설정, 현재 상태를 보관하는 일관성(Strong Consistency) 있는 분산 Key-Value 데이터베이스입니다.
* **Raft 합의 알고리즘과 쿼럼 공식**:
  * 쓰기 작업을 확정하려면 과반수 노드의 동의(**Quorum**)가 필요합니다: **$Q = \lfloor N / 2 \rfloor + 1$**
  * **노드 수별 장애 허용(Fault Tolerance)**:
    * 1대: 쿼럼 1, 장애 허용 0대 (단일 장애점)
    * 3대: 쿼럼 2, 장애 허용 1대 (최소 권장 HA 구성)
    * 4대: 쿼럼 3, 장애 허용 1대 (**짝수 노드는 3대와 장애 허용도가 같고 합의 지연만 증가해 비권장!**)
    * 5대: 쿼럼 3, 장애 허용 2대
* **실전 CLI (CKA 100% 빈출 백업 및 복원)**:

```bash
# 1. 스냅샷 백업 (API v3 및 TLS 3종 인증서 플래그 필수!)
ETCDCTL_API=3 etcdctl \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  snapshot save /opt/etcd-backup.db

# 2. 스냅샷 무결성 검증
ETCDCTL_API=3 etcdctl --write-out=table snapshot status /opt/etcd-backup.db

# 3. 스냅샷 복원 (새로운 데이터 디렉토리에 복원!)
ETCDCTL_API=3 etcdctl snapshot restore /opt/etcd-backup.db \
  --data-dir=/var/lib/etcd-from-backup
```

* **복원 후 필수 후속 조치**: `/etc/kubernetes/manifests/etcd.yaml` 파일에서 `volumes` 항목의 `hostPath.path`를 기존 `/var/lib/etcd`에서 새 경로(`/var/lib/etcd-from-backup`)로 수정해야 kubelet이 변경을 감지하고 etcd를 재시작합니다.

> **🎯 CKA 시험 함정**: `etcdctl` 실행 전 `ETCDCTL_API=3`을 빠뜨리면 구버전 v2 명령으로 해석되어 `snapshot save`가 실패합니다. 또한 복원 시 기존 `/var/lib/etcd`를 덮어쓰려 하면 충돌이 발생하므로 반드시 `--data-dir`로 **새 디렉토리**를 지정하세요.

### 1.4 kube-scheduler (큐브 스케줄러)

* **핵심 정의**: 아직 실행할 노드가 배정되지 않은(`spec.nodeName`이 비어 있는) 신규 파드를 감시하여 가장 적합한 워커 노드를 결정(Binding)하는 컴포넌트입니다.
* **2단계 결정 파이프라인**:
  1. **Filtering (Predicate)**: 실행 불가능한 노드를 탈락시킵니다 (CPU/Memory 요청량 부족, 허용되지 않은 Taint 존재, NodeSelector/Hard NodeAffinity 불일치 등).
  2. **Scoring (Priority)**: 예선을 통과한 노드들에 점수를 매겨 최고점 노드를 선택합니다 (Soft Affinity 가중치, 이미지 캐시 존재 여부, 자원 분산 균형).
* **우회 메커니즘**: 파드 YAML에 `spec.nodeName: worker-2`를 직접 지정하거나 Static Pod로 생성하면 `kube-scheduler`를 거치지 않고 해당 노드의 kubelet이 직접 기동합니다.

### 1.5 kube-controller-manager & cloud-controller-manager

* **핵심 정의**: 클러스터 내부의 수많은 컨트롤러 루프(Control Loop)를 단일 바이너리로 통합 실행하여 **"현재 상태(Current State) → 원하는 상태(Desired State)"** 로 끊임없이 수렴시킵니다.
* **주요 내장 컨트롤러**:
  * `Node Controller`: 노드 하트비트 중단 시 40초 후 `Unknown`, 5분(`pod-eviction-timeout`) 후 파드 축출 시작.
  * `Replication / Deployment Controller`: 명시된 `replicas` 수량 유지.
  * `Endpoints / EndpointSlice Controller`: Service 셀렉터와 Ready 파드 IP 매핑 갱신.
  * `ServiceAccount Controller`: 네임스페이스 생성 시 기본 `default` ServiceAccount 생성.
* **cloud-controller-manager (CCM)**: AWS, GCP, Azure 등 클라우드 벤더 의존 코드를 코어에서 분리(Out-of-tree)하여 `LoadBalancer` 프로비저닝, 클라우드 노드 종료 감지, VPC 라우팅 테이블 갱신을 전담합니다.

### 1.6 kubelet (큐브릿) & Static Pods (스태틱 파드)

* **핵심 정의**: 모든 노드(마스터 및 워커)에서 쿠버네티스 파드가 아닌 **OS 레벨 `systemd` 서비스 데몬**으로 실행되는 노드 관리자입니다.
* **핵심 역할**:
  * API 서버로부터 할당받은 `PodSpec`을 받아 CRI(`containerd`)에 컨테이너 생성을 지시합니다.
  * `Liveness / Readiness / Startup` 프로브를 주기적으로 실행하고 파드 상태를 API 서버에 보고합니다.
  * **Static Pods 관리**: API 서버 연결 없이도 노드 로컬 디렉토리(`/etc/kubernetes/manifests` — `/var/lib/kubelet/config.yaml`의 `staticPodPath` 지정 경로)를 `inotify`로 감시해 YAML 파일을 넣으면 즉시 파드를 기동합니다. 이 스태틱 파드는 API 서버에 읽기 전용 **미러 파드(Mirror Pod, 이름 뒤에 `-<nodename>` 접미사)** 로 표시됩니다.

> **🎯 CKA 시험 함정**: `kubectl delete pod kube-apiserver-controlplane -n kube-system`으로 스태틱 파드를 지워도 kubelet이 로컬 YAML 파일을 보고 몇 초 만에 즉시 다시 살려냅니다. 스태틱 파드를 영구 삭제/중단하려면 노드 SSH 접속 후 `/etc/kubernetes/manifests/`에서 해당 YAML 파일을 이동하거나 삭제해야 합니다.

### 1.7 kube-proxy (큐브 프록시) — iptables vs IPVS

* **핵심 정의**: 각 노드에서 실행되며 `Service`의 가상 IP(`ClusterIP`, `NodePort`)로 들어오는 트래픽을 실제 백엔드 파드 IP로 라우팅하는 네트워크 프록시입니다.
* **동작 모드 비교**:
  * **iptables 모드 (기본값)**: Linux Netfilter `iptables` 규칙을 순차 체인으로 구성해 확률 기반 랜덤 로드밸런싱 수행. 서비스가 수만 개로 늘어나면 $O(N)$ 순차 탐색으로 성능 저하 가능.
  * **IPVS 모드**: 커널 해시 테이블 기반 $O(1)$ 조회로 대규모 클러스터에 최적화되며 Round-Robin, Least Connection 등 다양한 로드밸런싱 알고리즘 지원 (`ipvsadm` 필요).

### 1.8 CRI (Container Runtime Interface) & systemd cgroup Driver

* **핵심 정의**: `kubelet`이 특정 컨테이너 엔진에 종속되지 않고 gRPC API로 통신하기 위한 표준 인터페이스입니다. (K8s 1.24부터 `dockershim` 완전 제거 → `containerd`, `CRI-O` 표준화).
* **cgroup 드라이버 일치 원칙**: OS가 `systemd`를 초기화 시스템으로 사용할 때, `kubelet`(`cgroupDriver: systemd`)과 `containerd`(`/etc/containerd/config.toml`의 `SystemdCgroup = true`)가 동일한 cgroup 드라이버를 사용해야 자원 경합 시 노드 불안정과 OOM 오류가 발생하지 않습니다.

### 1.9 CNI (Container Network Interface)

* **핵심 정의**: 파드 생성 시 가상 네트워크 인터페이스(`veth pair`)를 연결하고 IP를 할당(IPAM)하며, 서로 다른 노드의 파드 간 **NAT 없는 직접 IP 통신**을 구현하는 플러그인 표준입니다.
* **대표 구현체**: `Calico`(BGP/IPIP + NetworkPolicy 완벽 지원), `Cilium`(eBPF 고성능 + L7 정책), `Flannel`(단순 VXLAN 오버레이 — 단독 사용 시 NetworkPolicy 미지원!).
* **핵심 규칙**: 클러스터 부트스트랩 직후 CNI 매니페스트를 적용하기 전까지 CoreDNS 파드는 `Pending` 상태이고 모든 노드는 `NotReady` 상태를 유지합니다.

### 1.10 kubeadm 클러스터 부트스트랩 & 업그레이드 수명주기

* **초기화 및 노드 조인**:
  * 마스터 초기화: `kubeadm init --pod-network-cidr=192.168.0.0/16 --apiserver-advertise-address=<IP>`
  * 토큰 만료(기본 24시간) 시 재발급: `kubeadm token create --print-join-command`
  * 클러스터 완전 초기화 정리: `kubeadm reset -f` (+ `iptables -F`, `/etc/cni/net.d` 정리)
* **무중단 순차 업그레이드 원칙** (마이너 버전 1단계씩만 허용, 예: `1.30` → `1.31`):

```bash
# [Control Plane 업그레이드 순서]
kubectl drain controlplane --ignore-daemonsets
apt-get update && apt-get install -y kubeadm=1.31.1-1.1
kubeadm upgrade plan
kubeadm upgrade apply v1.31.1 -y
apt-get install -y kubelet=1.31.1-1.1 kubectl=1.31.1-1.1
systemctl daemon-reload && systemctl restart kubelet
kubectl uncordon controlplane

# [Worker Node 업그레이드 핵심 차이!]
# 마스터에서 drain 후 워커 노드에 접속하여 apply가 아닌 'node' 실행!
kubeadm upgrade node
```

### 1.11 Kubeconfig & Context (클러스터 접속 전환)

* **핵심 정의**: `~/.kube/config` (또는 `$KUBECONFIG` 환경변수)에 저장되는 YAML 파일로, **3대 섹션**(`clusters`, `users`, `contexts`)을 조합해 다중 클러스터 및 네임스페이스 작업 환경을 전환합니다.

```bash
kubectl config get-contexts
kubectl config use-context prod-cluster-admin
# 현재 컨텍스트의 기본 네임스페이스를 영구 변경하여 -n 옵션 타이핑 절약
kubectl config set-context --current --namespace=payments
```

---

<a id="ch2"></a>

## Chapter 2. 워크로드 수명주기와 멀티 컨테이너 패턴 (Workloads & Container Patterns)

쿠버네티스는 애플리케이션의 상태 유무(Stateless vs Stateful), 실행 주기(상시 서비스 vs 1회/주기 배치), 노드 배치 목적에 따라 최적화된 **5대 컨트롤러**와 **파드 내부 패턴**을 제공합니다.

<figure class="textbook-figure">
  <img src="./assets/images/02-pod-lifecycle-workloads.svg" alt="파드 내부 Init/Sidecar 구조 및 Deployment, DaemonSet, StatefulSet, Job/CronJob 컨트롤러 비교 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 2] 파드 내부 컨테이너 패턴과 5대 워크로드 컨트롤러 비교</strong> — 좌측은 하나의 파드 내부에서 <code>Init Container</code>가 완료된 뒤 <code>Main</code>과 <code>Sidecar</code>가 <code>localhost</code> 및 <code>emptyDir</code> 볼륨을 공유하는 모습이며, 우측은 4가지 주요 컨트롤러의 파드 배치 특성을 보여줍니다.</figcaption>
</figure>

### 2.1 Pod (파드) & Pause (Infra) Container

* **핵심 정의**: 쿠버네티스에서 생성·스케줄링할 수 있는 가장 작은 컴퓨팅 배포 단위입니다.
* **내부 원리**: 파드가 뜨면 `kubelet`은 먼저 숨겨진 `pause` 컨테이너를 생성하여 **Network Namespace(단일 IP, 포트 대역)** 와 **IPC Namespace** 를 고정합니다. 이후 같은 파드 내의 모든 컨테이너는 이 `pause` 컨테이너의 네트워크를 공유하므로 서로 **`localhost`(127.0.0.1)** 로 초고속 통신할 수 있습니다. 단, 같은 파드 내 두 컨테이너가 동일한 포트(예: `:80`)를 동시에 열면 충돌이 발생합니다.

### 2.2 Deployment & ReplicaSet (디플로이먼트 & 레플리카셋)

* **핵심 정의**: 무상태(Stateless) 웹/API 애플리케이션의 선언적 배포, 스케일링, 롤링 업데이트 및 롤백을 관리합니다.
* **계층 구조**: `Deployment` → (관리) → `ReplicaSet` → (유지) → `Pods`. 이미지 태그가 변경되면 Deployment가 새 ReplicaSet을 만들고 점진적으로 파드 비중을 옮깁니다.
* **롤링 업데이트 제어 파라미터**:
  * `maxSurge` (기본 25%): 업데이트 중 원하는 `replicas` 수보다 **최대 얼마나 더 많이** 파드를 일시 초과 생성할 수 있는지 결정.
  * `maxUnavailable` (기본 25%): 업데이트 중 **최대 몇 개까지** 일시적으로 서비스 불능(Unavailable) 상태를 허용할지 결정.
* **실전 CLI**:

```bash
kubectl create deployment web --image=nginx:1.25 --replicas=4
kubectl set image deployment/web nginx=nginx:1.26 --record
kubectl rollout status deployment/web
kubectl rollout history deployment/web
kubectl rollout undo deployment/web --to-revision=1
```

### 2.3 DaemonSet (데몬셋)

* **핵심 정의**: 클러스터 내 **모든 노드(또는 특정 노드 셀렉터 조건을 만족하는 모든 노드)** 에 정확히 **1개씩** 파드를 실행하도록 보장하는 컨트롤러입니다. 새 노드가 클러스터에 조인하면 자동으로 파드가 추가되고, 노드가 제거되면 자동 정리됩니다.
* **주요 용도**: 로그 수집 에이전트(`Fluent Bit`), 노드 모니터링(`Node Exporter`), CNI 네트워크 데몬(`calico-node`).

> **🎯 CKA 시험 함정**: DaemonSet 매니페스트에는 `spec.replicas` 필드가 존재하지 않습니다(지정 시 스키마 오류 발생). 또한 마스터 노드에도 파드를 띄우려면 `tolerations`에 `node-role.kubernetes.io/control-plane:Exists`를 반드시 추가해야 합니다.

### 2.4 StatefulSet (스테이트풀셋)

* **핵심 정의**: 데이터베이스(MySQL, PostgreSQL, Kafka, Redis)처럼 **고유한 네트워크 식별자, 예측 가능한 기동/종료 순서, 영구적인 개별 스토리지**가 필수인 유상태(Stateful) 워크로드 컨트롤러입니다.
* **3대 핵심 특성**:
  1. **예측 가능한 서수 인덱스**: 파드 이름이 무작위 해시가 아닌 `web-0`, `web-1`, `web-2` 순으로 고정됩니다.
  2. **순차적 배포 및 역순 종료**: `web-0`이 `Ready`가 되어야 `web-1`이 시작되며, 축소/삭제 시에는 `web-2 → web-1 → web-0` 역순으로 안전하게 내려갑니다.
  3. **개별 영구 PVC (`volumeClaimTemplates`)**: 각 파드마다 전용 PVC(`data-web-0`, `data-web-1`)를 자동 생성하며, 파드가 재시작되거나 삭제되어도 데이터 볼륨은 유지되어 같은 이름의 새 파드에 다시 붙습니다.
* **필수 조건**: `spec.serviceName`에 반드시 `spec.clusterIP: None`으로 정의된 **Headless Service** 이름을 지정해야 `web-0.my-svc.default.svc.cluster.local` 형태의 개별 DNS 레코드가 부여됩니다.

### 2.5 Job & CronJob (배치 및 스케줄 작업)

* **Job (`batch/v1`)**: 한 번 실행되어 성공(`Exit Code 0`)할 때까지 파드 실행을 보장하는 배치 작업 컨트롤러입니다.
  * `completions: 5`: 총 5번 성공할 때까지 실행.
  * `parallelism: 2`: 동시에 최대 2개 파드 병렬 실행.
  * `backoffLimit: 4`: 연속 실패 시 재시도 허용 횟수 (기본 6회).
  * `activeDeadlineSeconds`: 전체 Job 실행 제한 시간(초).
* **CronJob (`batch/v1`)**: Linux cron 표현식(`schedule: "*/5 * * * *"`)에 맞춰 주기적으로 Job을 생성합니다.
  * `concurrencyPolicy`: 이전 Job이 아직 끝나지 않았을 때 다음 주기 처리 방식:
    * `Allow` (기본): 동시 중복 실행 허용
    * `Forbid`: 이전 작업 완료 전까지 새 작업 **건너뜀**
    * `Replace`: 기존 미완료 작업을 취소하고 새 작업으로 **교체**

> **🎯 CKA 시험 함정**: Job 및 CronJob의 `pod.spec.restartPolicy`는 절대 기본값인 `Always`를 사용할 수 없으며, 반드시 **`OnFailure`** 또는 **`Never`** 로 지정해야 합니다!

### 2.6 Init Container (초기화 컨테이너) vs Sidecar / Adapter / Ambassador

| 패턴 구분 | 실행 시점 및 수명주기 | 대표 실전 유스케이스 |
| :--- | :--- | :--- |
| **Init Container** | 메인 컨테이너 시작 전 **1개씩 순차 실행**되어 반드시 `Exit 0`으로 종료되어야 함 | DB 포트 오픈 대기(`nc -z`), Git/S3에서 설정 파일 선다운로드, 볼륨 파일 권한(`chown`) 설정 |
| **Sidecar Container** | 메인 컨테이너와 **동시에 상시 실행**되며 기능 보조 | 메인 앱이 `emptyDir`에 쓴 로그를 수집·전송 (`tail -F`), Envoy mTLS 프록시 |
| **Adapter Container** | 메인 앱과 동시 실행되며 출력 포맷을 표준화 | 앱의 비표준 로그/메트릭 포맷을 Prometheus/JSON 표준 포맷으로 실시간 변환 |
| **Ambassador Container** | 메인 앱과 동시 실행되며 외부 네트워크 연결을 대리 추상화 | 앱은 `localhost:6379`만 호출하고 앰배서더가 환경별 외부 Redis 클러스터로 라우팅 |

* **Native Sidecar (K8s 1.28+ / 1.29 베타 기본 활성)**: `initContainers` 블록 안에 `restartPolicy: Always`를 설정하면, init 단계에서 먼저 기동된 후 메인 컨테이너가 도는 내내 살아있다가 메인 종료 시 깔끔하게 같이 종료됩니다(Job이 Sidecar 때문에 영원히 안 끝나는 문제 해결!).

### 2.7 Container Lifecycle Hooks (`postStart` / `preStop`) & Ephemeral Containers

* **`postStart` Hook**: 컨테이너 생성 직후 비동기로 실행됩니다(Entrypoint와 경합 가능). 실패 시 컨테이너가 재시작됩니다.
* **`preStop` Hook**: `SIGTERM` 전달 직전에 동기적으로 실행되어 커넥션 드레이닝이나 `sleep 5` 같은 우아한 종료(Graceful Shutdown) 시간을 벌 때 사용됩니다 (`terminationGracePeriodSeconds` 기본 30초 내 포함).
* **Ephemeral Containers (`kubectl debug`)**: 셸(`/bin/sh`)이나 디버깅 도구가 없는 경량/Distroless 운영 파드를 재시작하지 않고 실시간으로 임시 디버그 컨테이너를 붙여 네트워크·프로세스(`--target=<container>`)를 진단합니다.

```bash
kubectl debug -it broken-pod --image=busybox:1.28 --target=app-container
```

### 2.8 PodDisruptionBudget (PDB) & HorizontalPodAutoscaler (HPA)

* **PDB (파드 중단 예산)**: `kubectl drain`이나 클러스터 오토스케일러 축소 같은 **자발적 중단(Voluntary Disruption)** 시 최소한으로 유지해야 할 정상 파드 수(`minAvailable`) 또는 최대 동시 중단 허용 수(`maxUnavailable`)를 보장합니다. 노드 하드웨어 고장 같은 비자발적 장애는 막지 못합니다.
* **HPA (수평 파드 오토스케일러)**: `metrics-server`가 수집한 CPU/메모리 사용률(또는 커스텀 메트릭)을 기반으로 Deployment/StatefulSet의 `replicas`를 최소(`minReplicas`)~최대(`maxReplicas`) 사이에서 자동 증감합니다. **파드에 `resources.requests`가 설정되어 있어야** 사용률(%)을 계산할 수 있습니다.
---

<a id="ch3"></a>

## Chapter 3. 고급 스케줄링, 리소스 제어 및 노드 유지보수 (Scheduling & QoS)

대규모 프로덕션 클러스터에서는 단순히 "아무 노드에나 파드를 띄우는 것"을 넘어, GPU/SSD 전용 노드 격리, 장애 도메인(AZ/Host) 분산, 노드 점검 시 무중단 파드 이주, 그리고 메모리 고갈 시 생존 우선순위(QoS) 설계가 필수적입니다.

<figure class="textbook-figure">
  <img src="./assets/images/03-scheduling-taints-affinity.svg" alt="kube-scheduler 파이프라인(Filtering, Scoring, Binding), Taints & Tolerations, Affinity, Cordon/Drain, QoS 퇴거 우선순위 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 3] 스케줄링 3단계 파이프라인 · Taints/Affinity · QoS 퇴거 우선순위</strong> — 노드가 파드를 밀어내는 <code>Taint</code>와 파드가 노드를 끌어당기는 <code>Affinity</code>의 방향성 차이, 그리고 리소스 고갈 시 <code>BestEffort → Burstable → Guaranteed</code> 순의 퇴거 메커니즘을 도해합니다.</figcaption>
</figure>

### 3.1 NodeSelector (노드 셀렉터)

* **핵심 정의**: 노드에 부여된 라벨(`kubectl label nodes worker-1 disktype=ssd`)과 파드의 `spec.nodeSelector` 키-값을 **1:1 완전 일치(Exact Match)** 로 매칭하는 가장 단순한 스케줄링 방식입니다.
* **한계**: `In`, `NotIn`, `Gt`, `Exists` 같은 조건식이나 "가급적 이 노드에 배치(Soft Rule)" 표현이 불가능하므로 고급 제어에는 `nodeAffinity`를 사용합니다.

### 3.2 NodeAffinity (노드 어피니티 — Hard vs Soft 규칙)

* **핵심 정의**: 표현력 있는 연산자(`In`, `NotIn`, `Exists`, `DoesNotExist`, `Gt`, `Lt`)를 사용해 파드가 선호하거나 반드시 요구하는 노드 조건을 정의합니다.
* **2가지 핵심 규칙 비교**:
  * **Hard Rule (`requiredDuringSchedulingIgnoredDuringExecution`)**: 조건을 만족하는 노드가 없으면 파드는 절대 배치되지 않고 **`Pending`** 상태에 머뭅니다.
  * **Soft Rule (`preferredDuringSchedulingIgnoredDuringExecution`)**: 가중치(`weight: 1~100`)를 부여해 우선 배치하되, 조건 노드가 없어도 다른 일반 노드에 정상 스케줄링됩니다.
  * 뒷부분 `IgnoredDuringExecution`의 의미: 파드가 이미 실행 중일 때 노드의 라벨이 나중에 바뀌더라도 실행 중인 파드를 쫓아내지 않는다는 뜻입니다.

```yaml
affinity:
  nodeAffinity:
    requiredDuringSchedulingIgnoredDuringExecution:
      nodeSelectorTerms:
      - matchExpressions:
        - key: topology.kubernetes.io/zone
          operator: In
          values: ["ap-northeast-2a", "ap-northeast-2c"]
```

### 3.3 PodAffinity & PodAntiAffinity & TopologySpreadConstraints

* **PodAffinity (파드 친화성)**: 이미 실행 중인 특정 파드(예: Redis 캐시)와 **같은 노드/가용 영역(`topologyKey`)** 에 웹 파드를 모아 네트워크 지연시간을 최소화할 때 사용합니다.
* **PodAntiAffinity (파드 반친화성)**: 고가용성(HA)을 위해 동일한 애플리케이션 레플리카들이 **서로 다른 노드(`topologyKey: kubernetes.io/hostname`) 또는 서로 다른 AZ** 에 분산 배치되도록 강제합니다.
* **TopologySpreadConstraints**: `PodAntiAffinity`보다 정교하게 클러스터 전체 토폴로지 도메인 간 파드 개수 편차(`maxSkew: 1`)를 균등하게 맞추는 최신 권장 방식입니다 (`whenUnsatisfiable: DoNotSchedule` vs `ScheduleAnyway`).

### 3.4 Taints & Tolerations (테인트와 톨러레이션)

* **핵심 방향성**:
  * **Taint (노드에 설정)**: 노드가 특정 조건을 허용하지 않는 파드를 **밀어내는(Repel)** 방어막입니다 (`key=value:effect`).
  * **Toleration (파드에 설정)**: 파드가 노드의 Taint를 **견딜 수 있는(Tolerate) 허가증**입니다.
* **3가지 Effect 동작 차이**:
  * `NoSchedule`: Toleration이 없는 **신규 파드**의 스케줄링을 차단 (기존 실행 중인 파드는 유지).
  * `PreferNoSchedule`: 가급적 배치를 피하지만, 다른 노드에 자리가 없으면 배치 허용 (Soft).
  * `NoExecute`: 신규 배치 차단 **+ 이미 해당 노드에서 실행 중이던 기존 파드까지 즉시 축출(Evict)**! (`tolerationSeconds: 300` 지정 시 300초 유예 후 축출).

```bash
# 노드에 테인트 적용 및 제거 (끝에 하이픈 '-' 주의!)
kubectl taint nodes node-gpu gpu=nvidia:NoSchedule
kubectl taint nodes node-gpu gpu=nvidia:NoSchedule-
```

> **🎯 CKA 시험 함정**: 파드에 Toleration을 추가했다고 해서 그 파드가 **반드시** 테인트가 걸린 노드로 가는 것은 아닙니다! 일반 노드에도 갈 수 있으므로 특정 전용 노드에 묶으려면 반드시 **`Taint + Toleration` + `NodeAffinity`** 를 조합해야 합니다.

### 3.5 Cordon, Uncordon, Drain (노드 유지보수 3종 명령)

* **`kubectl cordon <node>`**: 노드를 `SchedulingDisabled` 상태로 전환해 **새로운 파드만 더 이상 스케줄되지 않도록** 막습니다 (기존 실행 중인 파드는 건드리지 않음).
* **`kubectl drain <node>`**: 노드 OS 커널 패치나 `kubeadm upgrade` 전, 노드를 `cordon`한 뒤 **기존 실행 중인 파드들을 다른 정상 노드로 안전하게 퇴거(Evict)** 시킵니다.
  * 필수 플래그: `--ignore-daemonsets` (DaemonSet 파드는 축출 불가이므로 무시), `--delete-emptydir-data` (로컬 `emptyDir` 볼륨 사용 파드 강제 퇴거 허용).
* **`kubectl uncordon <node>`**: 점검 완료 후 노드를 다시 스케줄링 가능 상태로 복귀시킵니다.

### 3.6 Resource Requests, Limits & QoS Classes (서비스 품질 3대 등급)

* **`requests` (보장 자원)**: `kube-scheduler`가 노드를 고를 때 기준으로 삼는 최소 보장 자원량입니다.
* **`limits` (상한 자원)**: 컨테이너가 사용할 수 있는 최대치입니다.
  * **CPU Limit 초과**: 커널 CFS가 CPU 시간을 제한하여 **Throttling(속도 저하)** 발생 (파드 종료 안 됨).
  * **Memory Limit 초과**: 커널이 즉시 **`OOMKilled` (Exit Code 137)** 로 컨테이너를 강제 종료!
* **QoS (Quality of Service) 3등급 (노드 메모리 부족 시 퇴거 순서)**:
  1. **`BestEffort` (퇴거 1순위)**: 파드 내 모든 컨테이너에 `requests`와 `limits`가 전혀 없는 경우.
  2. **`Burstable` (퇴거 2순위)**: 일부 컨테이너만 설정했거나 `requests < limits`인 경우.
  3. **`Guaranteed` (최후 보호)**: 파드 내 **모든** 컨테이너가 CPU와 Memory 모두에 대해 `requests == limits`로 정확히 일치하게 지정된 경우 (`limits`만 적으면 K8s가 자동으로 같은 값의 `requests`를 채워주므로 Guaranteed가 됨!).

### 3.7 PriorityClass & Preemption (파드 우선순위와 선점)

* **핵심 정의**: 클러스터 자원이 꽉 찼을 때, 높은 `PriorityClass`(`value: 1000000`)를 가진 핵심 파드가 대기(`Pending`) 중이면 스케줄러가 낮은 우선순위 파드를 강제 종료(**Preemption, 선점**)하여 자리를 확보합니다 (`preemptionPolicy: Never` 설정 시 선점 없이 대기열 앞줄에만 배치).

---

<a id="ch4"></a>

## Chapter 4. 서비스, Ingress, CoreDNS 및 NetworkPolicy (Networking)

쿠버네티스 파드는 재생성될 때마다 IP가 바뀝니다. **Service**는 변동하는 파드 집합에 고정된 가상 VIP와 DNS 이름을 부여하며, **Ingress**는 L7 HTTP/HTTPS 라우팅을, **NetworkPolicy**는 파드 간 제로 트러스트 방화벽을 구현합니다.

<figure class="textbook-figure">
  <img src="./assets/images/04-services-ingress-networking.svg" alt="쿠버네티스 네트워킹 토폴로지: External Client, Ingress Controller, Service 4대 타입, kube-proxy/EndpointSlice, CoreDNS, NetworkPolicy 방화벽" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 4] 서비스 · Ingress L7 라우팅 · CoreDNS · NetworkPolicy 전체 트래픽 흐름</strong> — <code>Ingress</code>(L7)에서 <code>Service</code>(L4 VIP)를 거쳐 <code>EndpointSlice</code>와 <code>NetworkPolicy</code> 방화벽을 통과해 백엔드 파드까지 도달하는 전 구간 네트워크 경로입니다.</figcaption>
</figure>

### 4.1 Service 3대 포트 체계 (`port`, `targetPort`, `nodePort`)

* **`port`**: 클러스터 내부에서 서비스 VIP(`<ClusterIP>:<port>`)로 요청할 때 사용하는 **서비스 대표 포트**입니다.
* **`targetPort`**: 서비스가 트래픽을 실제 백엔드 파드로 넘길 때 컨테이너가 실제로 리스닝하고 있는 **컨테이너 포트**입니다 (`containerPort`와 일치해야 함, 미지정 시 `port`와 동일).
* **`nodePort`**: `NodePort` 또는 `LoadBalancer` 타입에서 클러스터 모든 워커 노드의 물리 IP에 열리는 외부 포트 (**허용 범위: `30000 ~ 32767`**).

### 4.2 Service 4대 타입 + Headless Service & Manual Endpoints

| 서비스 타입 | 접근 범위 & 메커니즘 | 핵심 시험 출제 포인트 |
| :--- | :--- | :--- |
| **`ClusterIP`** (기본) | 클러스터 내부 전용 단일 가상 IP(VIP) 할당 | 파드 간 내부 마이크로서비스 통신 표준 |
| **`NodePort`** | 모든 노드 IP의 `30000~32767` 포트로 외부 노출 | `externalTrafficPolicy: Local` 설정 시 클라이언트 원본 IP 보존 및 노드 간 홉 제거 |
| **`LoadBalancer`** | 클라우드 제공자(AWS NLB/ALB 등) 외부 LB 자동 생성 | NodePort + ClusterIP를 내부적으로 모두 포함 |
| **`ExternalName`** | 셀렉터·VIP 없이 외부 도메인 **CNAME 레코드** 반환 | 예: 외부 RDS 도메인 `prod-db.rds.amazonaws.com`을 내부 서비스명처럼 호출 |
| **`Headless`** (`clusterIP: None`) | 단일 VIP를 만들지 않고 DNS 질의 시 **개별 파드 IP 목록** 직접 반환 | `StatefulSet`과 필수 결합해 `web-0`, `web-1` 개별 직접 접속 제공 |

* **셀렉터 없는 수동 Service & Endpoints**: 클러스터 외부의 레거시 DB 서버(예: `10.10.50.20:3306`)를 쿠버네티스 내부 서비스 이름으로 연결할 때, `spec.selector`를 비운 `Service`와 **이름이 완전히 동일한 `Endpoints`** 리소스를 수동 생성해 IP를 매핑합니다.
* **`EndpointSlice`**: 대규모 클러스터에서 파드 1개만 바뀌어도 거대한 단일 `Endpoints` 객체 전체를 재전송해야 하는 병목을 해결하기 위해, 엔드포인트 목록을 **기본 100개 단위의 슬라이스**로 쪼개 관리하는 차세대 표준입니다.
* **`sessionAffinity: ClientIP`**: 동일 클라이언트 IP에서 온 요청을 일정 시간 동안 같은 백엔드 파드로 고정 라우팅합니다 (`sessionAffinityConfig.clientIP.timeoutSeconds`).

### 4.3 Ingress & Ingress Controller (L7 HTTP/HTTPS 라우팅)

* **역할 분리**: `Ingress` 리소스는 라우팅 규칙(YAML)만 선언할 뿐이며, 실제 트래픽을 받아 프록시하는 주체는 **`Ingress Controller`** 파드(Nginx, Traefik, HAProxy 등)입니다. 컨트롤러가 없으면 Ingress는 주소(`ADDRESS`)를 받지 못하고 동작하지 않습니다.
* **`pathType` 3가지 구분**:
  * **`Prefix`**: URL 경로의 `/` 단위 접두사 매칭 (`/app` ➔ `/app`, `/app/users` 모두 일치. 단 `/apple`은 불일치!).
  * **`Exact`**: 대소문자까지 **100% 정확히 일치**할 때만 라우팅 (`/app`만 허용, `/app/` 불일치).
  * **`ImplementationSpecific`**: 사용하는 Ingress Controller의 자체 규칙에 위임.
* **Nginx Rewrite Annotation & TLS 종료**:
  * `nginx.ingress.kubernetes.io/rewrite-target: /$2`: `/api/v1/users` 요청을 백엔드 서비스에는 `/users`로 경로를 재작성해 전달 (누락 시 백엔드 404 에러 빈발!).
  * **TLS/SSL 종료**: `kubectl create secret tls my-tls --cert=tls.crt --key=tls.key`로 `kubernetes.io/tls` 타입 Secret을 만들고 Ingress의 `spec.tls[0].secretName`에 연결합니다. (Secret 키 이름은 반드시 `tls.crt`, `tls.key`!).

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: app-ingress
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
spec:
  ingressClassName: nginx
  tls:
  - hosts: ["app.example.com"]
    secretName: app-tls-secret
  rules:
  - host: app.example.com
    http:
      paths:
      - path: /web
        pathType: Prefix
        backend:
          service:
            name: web-svc
            port:
              number: 80
```

### 4.4 Gateway API (차세대 표준 트래픽 API)

* **핵심 정의**: 기존 `Ingress`의 어노테이션 난립과 L4/역할 분리 한계를 극복하기 위해 도입된 쿠버네티스 공식 차세대 L4/L7 라우팅 API입니다.
* **역할 기반 3계층 구조**:
  1. `GatewayClass` (인프라 공급자 정의, 예: Istio/Envoy)
  2. `Gateway` (클러스터 운영자가 여는 리스너 포트·TLS 인증서 정의)
  3. `HTTPRoute` / `GRPCRoute` (애플리케이션 개발자가 각 네임스페이스에서 연결하는 경로 분할·트래픽 가중치 카나리 규칙)

### 4.5 CoreDNS (클러스터 내부 DNS 서비스 디스커버리) & Loop / ndots:5

* **표준 FQDN 구조**:
  * 서비스: **`<service-name>.<namespace>.svc.cluster.local`** (동일 네임스페이스 내에서는 `<service-name>`, 타 네임스페이스는 `<svc>.<ns>`로 단축 호출 가능).
  * 파드: **`<10-244-1-5>.<namespace>.pod.cluster.local`** (IP의 점을 하이픈 `-`으로 치환).
* **CoreDNS `Loop detected` 장애**: 호스트 노드의 `/etc/resolv.conf`가 `127.0.0.1`이나 `127.0.0.53`(systemd-resolved 스텁)을 가리킬 때 CoreDNS의 `forward . /etc/resolv.conf`가 자기 자신을 무한 루프 호출하며 `CrashLoopBackOff`에 빠집니다. `Corefile`의 `loop` 플러그인을 확인하고 호스트 업스트림 DNS를 `/run/systemd/resolve/resolv.conf`로 교정해야 합니다.
* **`ndots:5` DNS 성능 이슈**: 파드의 기본 `/etc/resolv.conf`에는 `options ndots:5`가 들어가 있어 외부 도메인(`api.github.com`처럼 점이 2개인 이름)을 질의할 때도 클러스터 search 도메인 4개를 먼저 다 찔러본 뒤에야 외부 DNS를 조회합니다. 외부 호출이 잦은 앱은 `pod.spec.dnsConfig`로 `ndots: "2"`로 튜닝하거나 도메인 끝에 점(`.`)을 붙여 FQDN(`api.github.com.`)으로 호출해 지연시간을 줄입니다.

### 4.6 NetworkPolicy (네트워크 정책 — 제로 트러스트 방화벽)

* **기본 동작 원칙**:
  * NetworkPolicy가 하나도 없으면 모든 파드의 Ingress(인입)와 Egress(송출) 트래픽은 **모두 허용(Allow All)** 됩니다.
  * 특정 파드를 `spec.podSelector`로 선택하는 NetworkPolicy가 하나라도 생성되는 순간, **명시적으로 허용(`from`/`to`)하지 않은 모든 트래픽은 차단(Default Deny)** 됩니다!
* **Default Deny All 모범 YAML (Ingress + Egress 모두 차단)**:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: prod
spec:
  podSelector: {}   # 해당 네임스페이스(prod)의 모든 파드에 적용
  policyTypes:
  - Ingress
  - Egress
```

* **AND vs OR 문법 함정 (CKA 최다 오답 포인트!)**:

```yaml
ingress:
- from:
  # [Case 1: OR 조건] 대시(-)가 2개! -> ns=frontend 전체 파드 OR 동일 NS의 app=web 파드
  - namespaceSelector:
      matchLabels: { team: frontend }
  - podSelector:
      matchLabels: { app: web }

  # [Case 2: AND 조건] 대시(-)가 1개! -> team=frontend 네임스페이스 안의 app=web 파드만 허용!
  - namespaceSelector:
      matchLabels: { team: frontend }
    podSelector:
      matchLabels: { app: web }
```

* **Egress 차단 시 CoreDNS (포트 53) 필수 예외 규칙**: Egress를 제한하면 파드가 CoreDNS로 DNS 질의를 날리는 트래픽까지 막혀 서비스 호출이 타임아웃됩니다. 반드시 `egress` 규칙에 `ports: [{protocol: UDP, port: 53}, {protocol: TCP, port: 53}]`을 함께 허용해야 합니다!
* **`ipBlock`과 `except`**: 외부 특정 대역을 허용하되 내부 관리 대역만 뺄 때 `cidr: 172.16.0.0/16` + `except: [172.16.1.0/24]`를 사용합니다.

---

<a id="ch5"></a>

## Chapter 5. 스토리지 아키텍처, PV/PVC, StorageClass 및 CSI (Storage)

컨테이너 내부 파일시스템은 파드가 재시작되면 초기화됩니다. 쿠버네티스는 **임시 볼륨(`emptyDir`, `hostPath`)** 부터 클러스터 독립적인 영속 스토리지인 **PV / PVC / StorageClass / CSI** 체계까지 일관된 추상화를 제공합니다.

<figure class="textbook-figure">
  <img src="./assets/images/05-storage-pv-pvc-csi.svg" alt="쿠버네티스 스토리지 동적 프로비저닝(PVC -> StorageClass WaitForFirstConsumer -> CSI -> PV), 바인딩 조건, AccessModes(RWO/ROX/RWX), ReclaimPolicy, subPath, pvc-protection 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 5] 스토리지 수명주기: 동적 프로비저닝 · PV/PVC 바인딩 · AccessModes &amp; ReclaimPolicy</strong> — <code>WaitForFirstConsumer</code>가 AZ 토폴로지 불일치 장애를 막는 원리와 <code>Retain vs Delete</code> 정책, <code>subPath</code> 단일 파일 마운트 구조를 정리했습니다.</figcaption>
</figure>

### 5.1 Ephemeral Volumes (`emptyDir` vs `hostPath` vs `Projected`)

* **`emptyDir`**: 파드가 노드에 배정될 때 빈 디렉토리로 생성되어 **같은 파드 내 컨테이너 간 파일 공유(Sidecar 로그 수집 등)** 에 사용됩니다. 파드가 삭제되면 함께 소멸합니다 (`medium: Memory` 지정 시 디스크가 아닌 RAM 기반 tmpfs로 초고속 동작하며 파드 메모리 limit에 합산됨!).
* **`hostPath`**: 워커 노드의 로컬 호스트 파일/디렉토리(`/var/log`, `/etc/kubernetes/pki`)를 파드에 직접 마운트합니다. 파드가 다른 노드로 재스케줄링되면 데이터가 없으므로 일반 앱에는 비권장하며, DaemonSet 로그 수집기 등에만 사용합니다 (`type: DirectoryOrCreate`, `FileOrCreate`).
* **`Projected Volume`**: `Secret`, `ConfigMap`, `downwardAPI`, `serviceAccountToken` 등 여러 볼륨 소스를 **하나의 마운트 디렉토리 아래로 깔끔하게 통합 마운트**합니다.

### 5.2 ConfigMap & Secret 볼륨 마운트 & `defaultMode` / `subPath`

* **환경변수(`envFrom`) vs 볼륨 마운트(`volumeMounts`) 차이**:
  * **환경변수**: 파드 시작 시 1회 주입되므로, 나중에 ConfigMap/Secret을 수정해도 **파드를 재시작하기 전에는 값이 갱신되지 않습니다**.
  * **볼륨 마운트**: `kubelet`의 sync 주기(약 1분)마다 심볼릭 링크를 교체해 **파드 재시작 없이 자동 업데이트**됩니다! (**단, `subPath`로 마운트하면 자동 업데이트가 작동하지 않는다는 것이 핵심 함정!**)
* **`defaultMode: 0400`**: Secret/ConfigMap 볼륨 파일의 POSIX 권한을 8진수(`0400` = 소유자 읽기 전용)로 강제 제한합니다 (YAML에서 앞자리 `0`을 생략해 10진수 `400`으로 쓰면 완전히 다른 권한이 되므로 주의!).
* **`subPath`**: 볼륨 전체를 `/etc/nginx/conf.d`에 마운트하면 기존 디렉토리 내의 다른 파일들이 모두 가려집니다. **기존 파일들을 그대로 유지하면서 단 1개의 설정 파일만 교체**하려면 `volumeMounts[0].subPath: nginx.conf`를 사용해야 합니다.

### 5.3 PersistentVolume (PV) & PersistentVolumeClaim (PVC) 바인딩 원리

* **책임 분리**: 관리자는 물리 스토리지 풀인 **`PV`** (클러스터 전역 리소스, 네임스페이스 없음)를 준비하고, 개발자/사용자는 필요한 용량과 접근 모드를 적은 요청서인 **`PVC`** (네임스페이스 단위 리소스)를 제출합니다.
* **PV ↔ PVC 자동 바인딩 3대 필수 조건**:
  1. **`storageClassName` 일치** (동적 프로비저닝 미사용 시 `""` 일치 포함)
  2. **`accessModes` 호환** (PVC가 요청한 모든 모드를 PV가 지원해야 함)
  3. **용량 조건**: `PV capacity >= PVC requests.storage` (단, 요청량보다 너무 큰 PV가 선택될 수 있음. PVC 요청량이 PV보다 단 1MiB라도 크면 영원히 `Pending`!)
* **PV 상태 머신 (4단계)**: `Available` (대기) → `Bound` (PVC와 1:1 연결) → `Released` (PVC 삭제 후 데이터 보존 대기) → `Failed` (자동 회수 실패).

### 5.4 AccessModes 4대 유형 (RWO · ROX · RWX · RWOP)

| 접근 모드 | 약어 | 의미 및 지원 스토리지 | CKA 빈출 함정 |
| :--- | :---: | :--- | :--- |
| **`ReadWriteOnce`** | **RWO** | **단일 노드**에서만 읽기/쓰기 마운트 (같은 노드의 여러 파드는 접근 가능) | AWS EBS, GCE PD 같은 블록 스토리지는 물리적으로 1대 노드에만 붙으므로 **RWX 불가!** |
| **`ReadOnlyMany`** | **ROX** | 여러 노드에서 동시에 **읽기 전용** 마운트 | 정적 웹 에셋·AI 모델 가중치 다중 파드 공유 |
| **`ReadWriteMany`** | **RWX** | 여러 노드의 파드들이 동시에 **읽기/쓰기** 마운트 | **NFS, AWS EFS, CephFS** 등 파일 스토리지 필수 |
| **`ReadWriteOncePod`** | **RWOP** | 클러스터 전체에서 **단 하나의 파드만** 읽기/쓰기 접근 (CSI 전용) | 엄격한 단일 라이터 락(Lock) 보장 시 사용 |

### 5.5 ReclaimPolicy (`Retain` vs `Delete`) & `claimRef` 복구

* **`Retain`**: PVC가 삭제되어도 PV와 백엔드 실제 데이터는 삭제하지 않고 **`Released`** 상태로 보존합니다.
  * **재바인딩 방법**: `Released` 상태의 PV에는 이전 PVC 정보가 `spec.claimRef`에 남아 있어 다른 새 PVC와 자동으로 묶이지 않습니다. `kubectl edit pv <pv>`로 **`claimRef` 블록을 삭제**하면 다시 `Available` 상태로 돌아와 재사용할 수 있습니다.
* **`Delete`**: PVC가 삭제되는 순간 PV 객체와 백엔드 클라우드 디스크(EBS 볼륨 등)까지 즉시 영구 삭제합니다 (`StorageClass` 동적 프로비저닝의 기본값!).

### 5.6 StorageClass, `WaitForFirstConsumer` & 온라인 볼륨 확장

* **`StorageClass` 동적 프로비저닝**: 관리자가 미리 PV를 수십 개 만들어 둘 필요 없이, PVC 생성 시 `provisioner`(예: `ebs.csi.aws.com`)가 클라우드 디스크와 PV를 실시간 자동 생성합니다. 기본 스토리지 클래스 지정 어노테이션: `storageclass.kubernetes.io/is-default-class: "true"`.
* **`volumeBindingMode: WaitForFirstConsumer` (CKA 단골 문제!)**:
  * 기본값인 `Immediate` 모드에서는 PVC를 만들자마자 임의의 가용 영역(예: `us-east-1a`)에 디스크가 생성됩니다. 만약 이후에 뜬 파드가 CPU 여유가 있는 `us-east-1b` 노드에 스케줄링되면 디스크와 노드의 AZ가 달라 **파드가 `Pending`으로 멈추는 장애**가 발생합니다.
  * **`WaitForFirstConsumer`** 를 설정하면 파드가 실제로 스케줄될 노드가 확정된 후에야 그 노드와 같은 AZ에 볼륨을 생성·바인딩하므로 토폴로지 불일치 장애를 100% 방지합니다!
* **온라인 볼륨 확장 (`allowVolumeExpansion: true`)**: StorageClass에 해당 필드를 `true`로 켜두면, 실행 중인 PVC의 `spec.resources.requests.storage` 값을 **더 큰 값으로 상향 편집**해 무중단 확장이 가능합니다. **단, 쿠버네티스는 볼륨 용량 축소(Shrink)를 절대 지원하지 않습니다.**

### 5.7 Storage Protection Finalizer & VolumeSnapshot & Raw Block

* **Storage Object in Use Protection (`kubernetes.io/pvc-protection`)**: 실행 중인 파드가 마운트하고 있는 PVC에 `kubectl delete pvc`를 날려도 데이터 손실을 막기 위해 즉시 삭제되지 않고 **`Terminating`** 상태로 보류됩니다. 해당 파드가 먼저 종료되어야 비로소 PVC 삭제가 완료됩니다.
* **CSI VolumeSnapshot & Clone**: CSI 드라이버는 실행 중인 PVC의 특정 시점 스냅샷(`VolumeSnapshot`)을 뜨거나, 새 PVC의 `dataSource`로 스냅샷을 지정해 복제 볼륨을 즉시 생성할 수 있습니다.
* **Raw Block Volume (`volumeMode: Block`)**: 일반 파일시스템(`Filesystem`, `mountPath` 사용) 대신 블록 장치 원형 그대로(`/dev/xvda` 등) 컨테이너에 `volumeDevices.devicePath`로 직접 노출할 때 사용합니다 (고성능 DB 엔진 등).

---

<a id="ch6"></a>

## Chapter 6. API 보안, RBAC, 인증서 및 SecurityContext (Security)

쿠버네티스 보안은 클러스터 관문(`kube-apiserver`)에서 **"누가(Authentication), 무엇을(Authorization/RBAC), 허용된 정책 범위 내에서(Admission Control)"** 요청하는지 검사하는 계층과, 실제 컨테이너 프로세스가 커널 권한을 탈취하지 못하도록 막는 **`SecurityContext`** 계층의 이중 방어로 이루어집니다.

<figure class="textbook-figure">
  <img src="./assets/images/06-rbac-security-context.svg" alt="쿠버네티스 API 3단계 보안 파이프라인(Authentication, Authorization RBAC, Admission Control), Role/RoleBinding vs ClusterRole/ClusterRoleBinding 비교, SecurityContext 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 6] 쿠버네티스 보안 3단계 파이프라인 · RBAC 적용 범위 · Pod SecurityContext</strong> — API 서버 관문 통과 순서와 네임스페이스(<code>Role</code>) vs 클러스터 전역(<code>ClusterRole</code>) 바인딩 조합 규칙, 컨테이너 최소 권한 격리 속성을 한눈에 비교합니다.</figcaption>
</figure>

### 6.1 API 서버 3단계 보안 파이프라인 & Admission Controllers

1. **Authentication (인증 — 401 Unauthorized 방어)**: 요청자가 누구인지 검증 (x509 클라이언트 인증서, OIDC JWT, ServiceAccount Projected Token).
2. **Authorization (인가 — 403 Forbidden 방어)**: 인증된 주체가 해당 리소스에 `get`, `list`, `create`, `delete` 동사(verbs)를 수행할 권한이 있는지 RBAC 규칙과 대조.
3. **Admission Control (어드미션 제어)**: 인가를 통과한 요청 객체가 `etcd`에 저장되기 직전 가로채어 처리:
   * **Mutating Admission Webhook (먼저 실행)**: 객체 필드를 자동 수정/주입 (예: 사이드카 컨테이너 자동 주입, `ServiceAccount` 기본 토큰 마운트).
   * **Validating Admission Webhook (나중 실행)**: 최종 객체가 조직 보안 정책에 부합하는지 검증하고 위반 시 거부 (`PodSecurity`, `ResourceQuota`, `OPA Gatekeeper`).

### 6.2 RBAC 4대 리소스 조합 공식 (`Role` / `ClusterRole` / `Binding`)

| 권한 정의 (`rules`) | 권한 연결 (`subjects`) | 유효 범위 및 핵심 규칙 |
| :--- | :--- | :--- |
| **`Role`** | **`RoleBinding`** | 특정 **단일 네임스페이스** 내부의 리소스만 허용 (`pods`, `deployments`, `secrets`) |
| **`ClusterRole`** | **`ClusterRoleBinding`** | **클러스터 전역** 모든 네임스페이스 + **비네임스페이스 리소스**(`nodes`, `pv`, `namespaces`) 허용 |
| **`ClusterRole`** | **`RoleBinding`** ⭐ | **실무 고급 패턴!** 공통 `ClusterRole`(예: `view`, `edit`, `admin`)을 재사용하되 `RoleBinding`을 통해 **특정 네임스페이스 1개에만** 권한을 한정 부여 |
| `Role` | `ClusterRoleBinding` ❌ | **불가능!** `Role`은 특정 네임스페이스에 종속되므로 전역 바인딩으로 연결 불가 |

### 6.3 `kubectl auth can-i` 권한 검증 및 Impersonation (대리 실행 테스트)

* **핵심 정의**: RBAC를 새로 구성한 뒤 실제 사용자나 ServiceAccount 계정을 대신해 권한이 정확히 허용/거부되는지 즉시 검증하는 필수 CLI입니다.

```bash
# 1. 일반 사용자 권한 테스트
kubectl auth can-i create deployments --as=developer-kim -n dev

# 2. ServiceAccount 권한 테스트 (접두사 system:serviceaccount:<ns>:<sa> 필수!)
kubectl auth can-i get nodes --as=system:serviceaccount:monitoring:prometheus-sa
```

> **🎯 CKA 시험 함정**: `ServiceAccount` 권한을 `--as=`로 검증할 때 `--as=prometheus-sa`라고만 적으면 일반 사용자 계정으로 오인하여 `no`가 나옵니다. 반드시 **`system:serviceaccount:<네임스페이스>:<SA이름>`** 전체 형식을 사용하세요!

### 6.4 ServiceAccount (SA) & Projected Bounded Tokens

* **핵심 정의**: 사람(`User`)이 아닌 **파드 내부에서 실행되는 애플리케이션 프로세스**가 `kube-apiserver`와 통신할 때 사용하는 신원 계정입니다.
* **K8s 1.22+ 토큰 보안 강화**: 예전처럼 만료 기한이 없는 정적 Secret 토큰을 자동 생성하지 않고, `TokenRequest API`를 통해 **시간 제한(예: 1시간)과 대상(`audience`)이 한정된 Projected Volume JWT 토큰**을 `/var/run/secrets/kubernetes.io/serviceaccount/token`에 동적 마운트합니다.
* **최소 권한 베스트 프랙티스**: API 서버를 호출할 필요가 없는 일반 웹 파드는 **`automountServiceAccountToken: false`** 로 설정해 파드 탈취 시 클러스터 API 접근을 원천 봉쇄합니다.

### 6.5 CertificateSigningRequest (CSR) & 인증서 수명주기 관리

* **신규 사용자 x509 인증서 발급 4단계**:
  1. 개인키(`openssl genrsa`) 및 CSR(`.csr`) 파일 생성
  2. Base64 인코딩 후 `CertificateSigningRequest` (`certificates.k8s.io/v1`) 매니페스트 제출 (`signerName: kubernetes.io/kube-apiserver-client`)
  3. 관리자 승인: **`kubectl certificate approve <csr-name>`** (거부는 `deny`)
  4. 발급된 인증서 추출: `kubectl get csr <name> -o jsonpath='{.status.certificate}' | base64 -d > user.crt`
* **클러스터 컴포넌트 인증서 점검 및 갱신**:

```bash
kubeadm certs check-expiration   # apiserver, etcd, kubelet 등 만료일 확인
kubeadm certs renew all          # 제어 평면 인증서 1년 연장 갱신
```

### 6.6 SecurityContext & Pod Security Standards (PSS)

* **`SecurityContext` 적용 계층 차이**:
  * **Pod 수준 (`spec.securityContext`)**: 파드 내 모든 컨테이너 및 볼륨 소유권(`fsGroup`, `runAsUser`, `runAsGroup`, `runAsNonRoot`)에 일괄 적용.
  * **Container 수준 (`containers[0].securityContext`)**: 특정 컨테이너에 개별 적용하며 Pod 수준 설정을 덮어씀. **`capabilities` (`add`/`drop`)와 `readOnlyRootFilesystem`, `allowPrivilegeEscalation`은 오직 Container 수준에서만 설정 가능!**

```yaml
securityContext:
  runAsNonRoot: true
  runAsUser: 1000
  allowPrivilegeEscalation: false
  readOnlyRootFilesystem: true
  capabilities:
    drop: ["ALL"]
    add: ["NET_BIND_SERVICE"]
```

* **Pod Security Standards (PSS) 3단계 프로파일** (구 PodSecurityPolicy 대체, 네임스페이스 라벨 `pod-security.kubernetes.io/enforce: restricted`로 적용):
  * `Privileged`: 제한 없음
  * `Baseline`: 알려진 권한 상승 차단 (`hostNetwork`, `hostPID`, `privileged: true` 금지)
  * `Restricted`: 최고 보안 (`runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `capabilities.drop: ["ALL"]`, `seccompProfile: RuntimeDefault` 필수)

---

<a id="ch7"></a>

## Chapter 7. 장애 진단 및 트러블슈팅 매뉴얼 (Troubleshooting — 30% 최다 비중)

CKA 시험에서 **가장 높은 배점(30%)** 을 차지하는 트러블슈팅 영역은 증상(`STATUS`)만 보고도 곧바로 점검할 명령어와 로그 파일을 떠올릴 수 있는 체계적 진단 루틴이 승부처입니다.

<figure class="textbook-figure">
  <img src="./assets/images/07-troubleshooting-diagnostics.svg" alt="CKA 트러블슈팅 의사결정 트리: Pod Pending, ImagePullBackOff, CrashLoopBackOff/OOMKilled(137), Node NotReady/Control Plane Down(crictl), 3대 프로브 및 Service/DNS 장애 진단" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 7] CKA 실전 트러블슈팅 의사결정 트리 (4대 장애 유형 + 프로브/서비스 진단)</strong> — 증상 발생 시 <code>kubectl describe</code> ➔ <code>kubectl logs -p</code> ➔ <code>systemctl / journalctl</code> ➔ <code>crictl</code> 순으로 원인을 좁혀가는 표준 복구 경로입니다.</figcaption>
</figure>

### 7.1 `Pod Pending` (스케줄링 대기 장애)

* **진단 1순위**: `kubectl describe pod <name>` 최하단 **`Events`** 확인!
* **4대 대표 원인 및 조치**:
  1. `0/3 nodes are available: Insufficient cpu/memory` → 파드의 `resources.requests`를 과도하게 크게 잡지 않았는지 확인 후 하향 조정.
  2. `node(s) had untolerated taint` → 파드에 `tolerations` 추가 또는 노드의 불필요한 Taint 제거.
  3. `node(s) didn't match Pod's node affinity/selector` → `kubectl get nodes --show-labels`로 오탈자 및 누락 라벨 보완.
  4. `Events` 자체가 비어 있고 아예 스케줄 시도조차 안 된 경우 → `kubectl get pods -n kube-system`으로 **`kube-scheduler` 파드가 다운되었거나 Static Pod YAML 오타가 있는지** 즉시 확인!

### 7.2 `ImagePullBackOff` / `ErrImagePull`

* **3대 원인**:
  1. 이미지 이름 또는 태그 오탈자 (`404 Not Found` / `manifest unknown`) → Deployment/Pod 이미지명 교정.
  2. 프라이빗 레지스트리 인증 실패 (`401 Unauthorized`) → `kubectl create secret docker-registry regcred ...` 생성 후 파드 `spec.imagePullSecrets`에 연결.
  3. 노드 DNS 또는 방화벽 문제 → 해당 노드 SSH 접속 후 `crictl pull <image>` 직접 테스트.

### 7.3 `CrashLoopBackOff` & `OOMKilled (Exit Code 137)`

* **의미**: 컨테이너 프로세스가 실행 직후 계속 죽어서 `kubelet`이 지수 백오프(10s, 20s, 40s ... 최대 5분) 간격으로 재시작을 반복하는 상태입니다.
* **필수 진단 명령 (시험장 1초 습관!)**:

```bash
# 현재 재시작 중일 때는 로그가 비어 있을 수 있으므로 반드시 직전(-p) 로그 확인!
kubectl logs <pod> -c <container> -p
kubectl describe pod <pod>   # Last State: Terminated, Reason: OOMKilled, Exit Code: 137 확인
```

* **Exit Code별 즉시 판별**:
  * **Exit Code `137` (`128 + 9 SIGKILL`)**: 커널 OOM Killer에 의한 강제 종료 (`OOMKilled`) → `resources.limits.memory` 상향!
  * **Exit Code `1` 또는 `2`**: 애플리케이션 내부 오류, 잘못된 `command`/`args`, 누락된 환경변수/파일 경로.
  * **Exit Code `143` (`128 + 15 SIGTERM`)**: 정상/유예 종료 신호 수신 (`LivenessProbe` 실패 시 kubelet이 SIGTERM 후 재시작).

### 7.4 `Node NotReady` & Pressure Conditions (`DiskPressure`, `PIDPressure`)

* **원인 추적 루틴**:
  1. 마스터에서 **`kubectl describe node <node>`** 실행 → `Conditions` 표 확인 (`Ready=False`, `MemoryPressure`, `DiskPressure`, `PIDPressure`) 및 `Addresses`/`System Info` 확인.
  2. 해당 워커 노드 SSH 접속 후 **`kubelet` 데몬 진단**:

```bash
systemctl status kubelet
journalctl -u kubelet -n 100 --no-pager
```

  3. **빈출 설정/인증서 결함**:
     * `/var/lib/kubelet/config.yaml` 내 문법 오타 또는 잘못된 `clusterDNS` / `staticPodPath` / `cgroupDriver`.
     * `/etc/kubernetes/kubelet.conf`의 API 서버 주소 오타 또는 x509 인증서 만료.
     * `containerd` 서비스 중단 (`systemctl restart containerd`) 또는 CNI 플러그인 파드(`kube-system`) 장애.

### 7.5 제어 평면 장애 (`kubectl` 응답 불가 시 `crictl` 디버깅)

* **상황**: `The connection to the server <IP>:6443 was refused - did you specify the right host or port?`
* **대처 절차**: API 서버 자체가 죽었으므로 **`kubectl`은 절대 동작하지 않습니다!**
  1. 컨트롤 플레인 노드에 SSH 접속.
  2. 컨테이너 런타임 CLI로 직접 죽은 컨테이너 조회: **`crictl ps -a`** (Exited 상태인 `kube-apiserver`, `etcd` 확인).
  3. 로그 확인: **`crictl logs <container-id>`** (예: `--etcd-servers` 포트 오타 `2378` vs `2379`, 인증서 경로 오타 발견).
  4. **`/etc/kubernetes/manifests/kube-apiserver.yaml`** 수정 저장 → `kubelet`이 수 초 내 자동 재기동!

### 7.6 3대 컨테이너 프로브 (`Startup`, `Readiness`, `Liveness`) 장애 구분

* **`StartupProbe`**: 기동이 매우 오래 걸리는 레거시/대용량 앱이 초기 기동 중 `LivenessProbe`에 의해 죽는 것을 방지합니다 (`Startup` 성공 전까지 다른 두 프로브 비활성화).
* **`ReadinessProbe`**: 실패해도 컨테이너를 재시작하지 **않습니다!** 대신 **`Endpoints` 목록에서 해당 파드 IP를 즉시 제거**해 외부/내부 서비스 트래픽만 격리합니다.
* **`LivenessProbe`**: 실패하면 컨테이너가 데드락(Hang) 상태에 빠진 것으로 간주하고 **`kubelet`이 컨테이너를 강제 재시작**합니다 (`timeoutSeconds`, `failureThreshold`가 너무 짧으면 정상 앱도 `CrashLoopBackOff` 유발).

### 7.7 서비스/Ingress 타임아웃 & 파드 강제 삭제

* **서비스 접속 불가 시 3단계 체크**:
  1. **`kubectl get ep <svc>`**: `<none>`으로 비어 있으면 Service `spec.selector` 라벨 오탈자이거나 파드의 `ReadinessProbe` 실패!
  2. **`targetPort` vs `containerPort`**: Service가 찌르는 `targetPort` 번호와 실제 파드 컨테이너가 리스닝 중인 포트가 다른 경우.
  3. **CoreDNS / 임시 파드 검증**: `kubectl run tmp --rm -it --image=busybox:1.28 -- nslookup <svc>.<ns>` 또는 `wget -qO- http://<svc>:<port>`.
* **Ingress `502 Bad Gateway` / `504 Gateway Timeout`**: Ingress backend의 `service.name` / `port.number` 불일치, 백엔드 파드의 `Endpoints` 부재, 또는 `NetworkPolicy`가 Ingress Controller 네임스페이스에서 오는 인입 트래픽을 차단한 경우!
* **멈춘 `Terminating` 파드 강제 삭제**: `kubectl delete pod <name> --force --grace-period=0`

---

<a id="ch8"></a>

## Chapter 8. 실전 시험 영문 키워드 · 에러 로그 · Exit Code 즉시 해독 사전

시험 지문의 영문 요구사항이나 `kubectl describe` 에러 메시지를 보자마자 **정답 리소스와 명령어로 1초 만에 매핑**하는 최종 치트 테이블입니다.

| 시험 영문 지문 / 에러 시그널 (Exam Signal) | 즉시 매핑해야 할 쿠버네티스 해법 & 명령어 |
| :--- | :--- |
| `"backup etcd snapshot"` / `"restore snapshot"` | `ETCDCTL_API=3 etcdctl --cacert=... --cert=... --key=... snapshot save/restore --data-dir=...` |
| `"grant user X permission only in namespace Y"` | `kubectl create role ...` + `kubectl create rolebinding ... -n Y` |
| `"allow ServiceAccount to list nodes cluster-wide"` | `nodes`는 비네임스페이스 리소스 ➔ `ClusterRole` + `ClusterRoleBinding` (`--serviceaccount=ns:sa`) |
| `"upgrade controlplane / worker node to 1.31"` | `drain` ➔ `kubeadm upgrade apply`(마스터) vs `kubeadm upgrade node`(워커) ➔ `kubelet/kubectl` ➔ `uncordon` |
| `"run pod on every node including control-plane"` | `DaemonSet` + `tolerations: [{key: node-role.kubernetes.io/control-plane, operator: Exists, effect: NoSchedule}]` |
| `"ordered pod names (web-0, web-1) & persistent storage"` | `StatefulSet` + `Headless Service` (`clusterIP: None`) + `volumeClaimTemplates` |
| `"run batch job 5 times, max 2 concurrent, skip if running"` | `Job` (`completions: 5, parallelism: 2, restartPolicy: OnFailure`) / `CronJob` (`concurrencyPolicy: Forbid`) |
| `"prevent pods from co-locating on same node"` | `podAntiAffinity` + `topologyKey: kubernetes.io/hostname` (또는 `topologySpreadConstraints`) |
| `"mount single file without hiding existing dir files"` | `volumeMounts`에 **`subPath: <filename>`** 지정 (단, ConfigMap 자동 갱신은 불가) |
| `"create disk only in the AZ where Pod gets scheduled"` | `StorageClass`의 **`volumeBindingMode: WaitForFirstConsumer`** |
| `"restrict traffic from ns A's pod B to port 80"` | `NetworkPolicy` 단일 `- from:` 블록 내 `namespaceSelector` + `podSelector` 동시 배치 (AND 조건) |
| `"allow DNS resolution when blocking all Egress"` | `NetworkPolicy` `egress`에 `ports: [{protocol: UDP, port: 53}, {protocol: TCP, port: 53}]` 필수 추가 |
| `"Reason: OOMKilled, Exit Code: 137"` | 컨테이너 메모리 Limit 초과 ➔ `resources.limits.memory` 상향 |
| `"kubectl connection refused :6443"` | API 서버 다운 ➔ 마스터 SSH 후 `crictl ps -a` / `crictl logs` 및 `/etc/kubernetes/manifests/kube-apiserver.yaml` 복구 |
| `"Node status is NotReady"` | 워커 노드 SSH ➔ `systemctl status kubelet`, `journalctl -u kubelet`, `/var/lib/kubelet/config.yaml`, CNI 상태 점검 |
| `"Service exists but curl times out"` | `kubectl get ep <svc>` 확인 (셀렉터 오타, `ReadinessProbe` 실패, `targetPort` 불일치, `NetworkPolicy` 차단) |
