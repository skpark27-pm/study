#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Part 1 of the Textbook-Grade CKA Master Glossary (docs/01_GLOSSARY_KR_EN.md)
Covers:
- Header, Study Strategy & Chapter TOC
- Chapter 1: 제어 평면과 클러스터 아키텍처 (Control Plane, HA, etcd, kubeadm, CNI/CRI/CSI) + Fig 1
- Chapter 2: 워크로드 수명주기와 멀티 컨테이너 패턴 (Pods, Deployments, DaemonSet, StatefulSet, Jobs) + Fig 2
"""

CKA_PART_1 = r"""# 📖 CKA 쿠버네티스 공인 관리자 완전 정복 대백과 교재 (CKA Master Textbook & Illustrated Glossary)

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
"""
