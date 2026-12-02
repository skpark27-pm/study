# 🐳 Domain 3. 컨테이너 오케스트레이션 · 커널 격리 · 표준 인터페이스 & 서비스 메시 심층 교재 (Container Orchestration)

> **공식 출제 비중**: **22% ~ 28% (KCNA 두 번째로 높은 핵심 비중!)**  
> **교재 목표**: "컨테이너는 가벼운 VM이 아니다"라는 본질부터 시작해, 리눅스 커널의 **Namespaces · cgroups v2 · OverlayFS**, **OCI / CRI / CNI / CSI 개방형 표준**, **Service Mesh(Envoy · Istio · Cilium · Linkerd)**, 그리고 **클라우드 네이티브 보안 4C(PSS · NetworkPolicy · Kyverno/OPA · Falco)** 까지 깊이 있게 완전 정복합니다.  
> **공식 1차 참조**: [OCI Specifications ↗](https://opencontainers.org/) | [Kubernetes CRI / CNI / CSI ↗](https://kubernetes.io/docs/concepts/architecture/) | [Cilium eBPF ↗](https://cilium.io/) | [Istio Ambient Mesh ↗](https://istio.io/latest/docs/ambient/)

---

<figure class="textbook-figure">
  <img src="./assets/images/08-cloud-native-container-standards.svg" alt="리눅스 커널 컨테이너 격리(Namespaces/cgroups), OCI 표준, 쿠버네티스 3대 플러그인(CRI/CNI/CSI)" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 3-1] 리눅스 커널 격리(Namespaces/cgroups) · OCI 표준 · CRI/CNI/CSI 계층 구조</strong> — 컨테이너가 VM 대비 밀리초 단위로 기동하고 오버헤드가 극도로 낮은 기술적 원리입니다.</figcaption>
</figure>

## 3.1 컨테이너의 진짜 정체: 리눅스 커널 3대 기술 (Namespaces · cgroups v2 · OverlayFS)

가상머신(VM)은 하이퍼바이저 위에 별도의 Guest OS 커널을 통째로 부팅하므로 기동에 수십 초~수 분이 걸리고 수 GB의 메모리를 소모합니다. 반면 **컨테이너는 호스트 리눅스 커널을 공유하는 '격리된 일반 리눅스 프로세스'** 에 불과합니다. 이 착시(독립 머신처럼 보이게 하는 마법)를 만드는 3대 커널 메커니즘이 바로 **Namespaces, cgroups, OverlayFS**입니다.

### 3.1.1 Linux Namespaces — "무엇을 볼 수 있는가 (격리 · Isolation)"
커널이 전역 시스템 리소스를 프로세스 그룹별로 독립된 가상 뷰(View)로 쪼개어 보여줍니다:

| Namespace 종류 | 격리 대상 및 컨테이너 내부 동작 |
| :--- | :--- |
| **`PID`** | 컨테이너 내부 메인 프로세스가 독립된 `PID 1`을 부여받음 (호스트에서는 일반 PID 4821로 보임) |
| **`NET`** | 컨테이너마다 독립된 IP 주소, 라우팅 테이블, 포트(`:80` 충돌 방지), `veth` 가상 NIC 부여 |
| **`MNT`** | 독립된 루트 파일시스템(`/`) 마운트 트리 (`pivot_root` / `chroot`) |
| **`IPC`** | 프로세스 간 공유 메모리(Shared Memory) 및 메시지 큐 격리 |
| **`UTS`** | 컨테이너별 고유 호스트명(`hostname`) 및 도메인명 부여 |
| **`USER`** | 컨테이너 내부 `root (UID 0)`를 호스트의 비권한 일반 유저(예: `UID 100000`)로 매핑해 컨테이너 탈출(Escape) 방어 (K8s v1.33 보안 강화 기본 확대!) |
| **`CGROUP`** | 컨테이너 내부에서 `/proc/self/cgroup` 조회 시 호스트 전체 트리를 숨기고 자신의 cgroup 루트만 표시 |

### 3.1.2 Linux cgroups v2 — "얼마나 쓸 수 있는가 (자원 제한 · Resource Limits)"
* **목적**: 하나의 컨테이너가 CPU 100%나 메모리를 무한정 먹어치워 같은 노드의 다른 파드까지 죽이는 **시끄러운 이웃 문제(Noisy Neighbor)** 를 차단합니다.
* **cgroups v1 → v2 전환 (Kubernetes v1.31+ 표준!)**:
  * **Kubernetes v1.31**에서 레거시 `cgroups v1`이 공식 유지보수(Maintenance) 모드로 전환되었고, 현대 리눅스 배포판과 쿠버네티스(v1.31~1.33)는 단일 통합 계층 구조(Unified Hierarchy)를 제공하는 **`cgroups v2`** 를 표준으로 사용합니다.
  * `cgroups v2`는 **Memory QoS**, **PSI (Pressure Stall Information — CPU/메모리/IO 경합 조기 감지)**, rootless 컨테이너 보안을 완벽 지원합니다.

### 3.1.3 UnionFS / OverlayFS — 컨테이너 이미지 레이어 구조
* 컨테이너 이미지는 읽기 전용 불변 레이어(`LowerDir`: OS 베이스 → Python 런타임 → 앱 코드)가 차곡차곡 쌓이고, 컨테이너가 실행될 때 맨 위에 얇은 **쓰기 가능 레이어(`UpperDir`)** 가 1장 얹히는 구조입니다.
* **Copy-on-Write (CoW)**: 같은 베이스 이미지(`ubuntu:24.04`)를 쓰는 컨테이너 50개를 띄워도 디스크에는 베이스 레이어가 단 1벌만 저장·공유되어 저장 공간과 기동 속도를 극적으로 아낍니다.

---

## 3.2 OCI 개방형 표준 & CRI 컨테이너 런타임 생태계

### 3.2.1 OCI (Open Container Initiative) 3대 사양
Docker 초기 독점 우려를 해소하기 위해 리눅스 재단 산하에 설립된 개방 표준 기구입니다:
1. **Image Spec**: 이미지 매니페스트, 설정 JSON, 레이어 압축(tar+gzip/zstd) 포맷 표준 ➔ Docker, Podman, Buildah, Kaniko 어디서 빌드해도 100% 호환.
2. **Runtime Spec**: `config.json` + `rootfs`를 받아 실제 리눅스 컨테이너를 생성·실행·삭제하는 저수준 실행 사양 (표준 구현체: **`runc`**, C 기반 초경량 **`crun`**).
3. **Distribution Spec**: OCI 레지스트리(Harbor, Docker Hub, ECR, GHCR)에 이미지와 Helm Chart·SBOM 같은 OCI 아티팩트를 Push/Pull하는 HTTP API 표준.

### 3.2.2 CRI (Container Runtime Interface) & `dockershim` 제거의 역사
```text
[과거 K8s < 1.24]  kubelet ──▶ dockershim (유지보수 악몽) ──▶ dockerd ──▶ containerd ──▶ runc
[현재 K8s >= 1.24] kubelet ──(CRI gRPC)──▶ containerd (또는 CRI-O) ──▶ containerd-shim ──▶ runc
```
* **고수준 런타임 (High-Level CRI Runtime)**: 이미지 Pull, 스냅샷 관리, 파드 샌드박스 생성 담당 — **`containerd`** (CNCF Graduated, 업계 표준), **`CRI-O`** (OpenShift/Kubernetes 전용 경량 런타임).
* **샌드박스 격리 런타임 (Multi-Tenant AI/Untrusted Code 실행용)**:
  * 일반 컨테이너는 호스트 커널을 공유하므로 커널 취약점 시 탈출 위험이 존재합니다.
  * **`Kata Containers`**: 컨테이너마다 초경량 마이크로VM(전용 커널)을 부여해 하드웨어 수준 격리.
  * **`gVisor` (`runsc`)**: 유저 공간(User-space) 커널 인터셉터로 시스템 콜을 필터링해 격리.
  * 쿠버네티스에서는 `RuntimeClass` 리소스를 지정해 특정 파드만 Kata/gVisor로 실행할 수 있습니다.

---

## 3.3 CNI (Container Network Interface) & eBPF 네트워킹 혁명

### 3.3.1 쿠버네티스 네트워크 3대 절대 규칙
쿠버네티스 자체가 네트워크를 구현하지 않고 CNI 플러그인에게 위임하되, 모든 CNI는 아래 3가지 계약을 반드시 지켜야 합니다:
1. 모든 파드는 클러스터 내에서 **고유한 IP 주소**를 가진다.
2. 서로 다른 노드에 있는 파드라도 **NAT(주소 변환) 없이 상대방 파드 IP로 직접 통신**할 수 있다.
3. 노드 상의 에이전트(`kubelet` 등)는 해당 노드의 모든 파드와 통신할 수 있다.

### 3.3.2 대표 CNI 구현체 심층 비교

| CNI 플러그인 | 데이터 플레인 방식 | NetworkPolicy 지원 | 핵심 특징 및 실전 선택 기준 |
| :--- | :--- | :---: | :--- |
| **Flannel** | 단순 VXLAN 오버레이 | ❌ (단독 미지원) | 설치가 매우 간단해 학습·소규모 테스트용. 프로덕션 보안 정책 불가 |
| **Calico** | BGP L3 네이티브 라우팅 / IPIP / VXLAN / eBPF | ✅ (L3/L4 + 확장) | 엔터프라이즈 표준. 오버레이 캡슐화 오버헤드 없는 BGP 고성능 라우팅 |
| **Cilium** ⭐ (CNCF Graduated) | **Linux 커널 eBPF** | ✅ (L3/L4/**L7 HTTP·gRPC**) | `kube-proxy` 완전 대체 가능, **Hubble** 실시간 네트워크 관측성, 사이드카 없는 서비스 메시 통합 |

---

## 3.4 CSI (Container Storage Interface) 아키텍처 심층 해부

<figure class="textbook-figure">
  <img src="./assets/images/05-storage-pv-pvc-csi.svg" alt="StorageClass 동적 프로비저닝, CSI Driver, PV/PVC 바인딩, AccessModes 및 ReclaimPolicy" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 3-2] CSI 기반 동적 스토리지 프로비저닝과 바인딩 수명주기</strong> — 스토리지 벤더 드라이버를 쿠버네티스 코어에서 분리(Out-of-tree)해 독립 업그레이드와 스냅샷 표준화를 달성했습니다.</figcaption>
</figure>

* **왜 CSI가 탄생했는가?**: 과거(In-tree)에는 AWS EBS, GCP PD, Ceph 드라이버 코드가 쿠버네티스 본체 소스 코드 안에 들어가 있어, 스토리지 버그 하나 고치려면 쿠버네티스 전체 버전을 업그레이드해야 했습니다. **CSI**는 표준 gRPC 인터페이스만으로 벤더가 드라이버를 파드 형태로 독립 배포(Out-of-tree)하게 해줍니다.
* **CSI 2대 컴포넌트**:
  * **CSI Controller Plugin (`Deployment`)**: 클라우드 스토리지 API를 호출해 볼륨 생성(`CreateVolume`), 삭제, 노드 연결(`Attach`), 스냅샷(`VolumeSnapshot`) 수행.
  * **CSI Node Plugin (`DaemonSet`)**: 모든 워커 노드에서 실행되며, 연결된 블록/파일 장치를 포맷하고 실제 파드 컨테이너 경로에 `Mount`/`Unmount` 수행.

---

## 3.5 Service Mesh (서비스 메시): Envoy · Istio · Linkerd & mTLS

마이크로서비스가 50개를 넘어가면 모든 언어(Java, Python, Go, Node.js)의 애플리케이션 코드마다 재시도(Retry), 타임아웃, 서킷 브레이커, 상호 암호화(mTLS), 분산 추적을 일일이 구현하는 것은 불가능합니다. **Service Mesh**는 이 네트워크 횡단 관심사를 **애플리케이션 코드 수정 0줄로 인프라 계층으로 분리**합니다.

```text
  ┌────────────────────────── Control Plane (istiod / Linkerd) ──────────────────────────┐
  │  • SPIFFE/SPIRE 인증서 자동 발급 & 로테이션    • 트래픽 분할(Canary)·정책 규칙 배포       │
  └────────────────────────┬─────────────────────────────────────┬───────────────────────┘
                           │ xDS API (실시간 설정 푸시)             │
                           ▼                                     ▼
        ┌─────────────────────────────────┐   mTLS 암호화   ┌─────────────────────────────────┐
        │ Pod A: [App] ⇄ [Envoy Sidecar]  │ ══════════════▶ │ Pod B: [Envoy Sidecar] ⇄ [App]  │
        └─────────────────────────────────┘  (L7 트래픽 제어) └─────────────────────────────────┘
```

* **Data Plane (데이터 평면)**: 실제 패킷을 가로채어 라우팅·mTLS 암복호화·메트릭 수집을 수행하는 고성능 L7 프록시 (**`Envoy`** — CNCF Graduated, 또는 Rust 기반 초경량 `linkerd2-proxy`).
* **Control Plane (제어 평면)**: 수많은 프록시에게 라우팅 규칙과 단기 X.509 mTLS 신원 인증서(**SPIFFE ID**: `spiffe://cluster.local/ns/prod/sa/order-sa`)를 자동 배포·갱신 (`istiod`).
* **최신 트렌드 — Sidecarless Ambient Mesh (Istio Ambient / Cilium)**: 파드 수천 개마다 Envoy 사이드카를 붙이면 메모리 오버헤드가 커집니다. 최신 Istio **Ambient Mode**는 L4 mTLS를 노드당 공유 데몬(`ztunnel`)으로 내리고, 필요한 네임스페이스에만 L7 Waypoint 프록시를 띄워 비용과 운영 복잡도를 획기적으로 줄였습니다.

---

## 3.6 클라우드 네이티브 보안 4C & 런타임/정책 자동화

| 보안 계층 | 핵심 위협 | 쿠버네티스 표준 통제 & CNCF 도구 |
| :--- | :--- | :--- |
| **Pod / Container 보안** | Root 권한 탈취, 호스트 파일시스템 접근 | `SecurityContext` (`runAsNonRoot: true`, `readOnlyRootFilesystem: true`, `capabilities.drop: ["ALL"]`), **Pod Security Admission (PSS: Privileged / Baseline / Restricted)** |
| **네트워크 격리** | 침해된 웹 파드에서 내부 DB로 측면 이동(Lateral Movement) | **NetworkPolicy** (Default Deny All Ingress/Egress + 명시적 허용 + CoreDNS 53 예외) + Service Mesh **mTLS** |
| **정책 코드화 (Policy as Code)** | 보안 규칙을 어긴 YAML 배포 차단 | Admission Webhook 기반 **OPA Gatekeeper** (Rego 언어) / **Kyverno** (순수 YAML 정책 작성, 이미지 서명 검증) |
| **런타임 침입 탐지** | 실행 중인 컨테이너에서 `/etc/shadow` 읽기, 리버스 셸 실행 | **Falco** (CNCF Graduated — eBPF 커널 시스템 콜 실시간 감시 및 이상 행위 즉시 경보) |

---

## 3.7 Domain 3 자가 점검 체크리스트
- [ ] 리눅스 커널의 **Namespaces(격리)** 와 **cgroups v2(자원 제한)** 의 역할을 혼동하지 않고 설명할 수 있는가?
- [ ] **OCI(Image/Runtime/Distribution Spec)** 와 **CRI(`containerd`/`CRI-O`)**, 그리고 `dockershim` 제거 배경을 설명할 수 있는가?
- [ ] **Calico vs Flannel vs Cilium(eBPF)** 의 차이와 Flannel 단독 사용 시 NetworkPolicy 한계를 알고 있는가?
- [ ] **Service Mesh**의 Control Plane vs Data Plane(`Envoy`) 역할과 mTLS·트래픽 분할·관측성 이점을 설명할 수 있는가?
- [ ] **OPA Gatekeeper / Kyverno(배포 전 정책 차단)** 와 **Falco(실행 중 커널 침입 탐지)** 의 방어 시점 차이를 구분할 수 있는가?
---

## 3.8 심층 실전 랩: 커널 격리 검증 · NetworkPolicy · Kyverno 정책 · Istio 트래픽 제어

### Lab 3-A. 제로 트러스트 NetworkPolicy (Default Deny + 특정 네임스페이스/파드 AND 허용 + CoreDNS 53)
```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: db-zero-trust
  namespace: database
spec:
  podSelector:
    matchLabels: { app: postgres }
  policyTypes: ["Ingress", "Egress"]
  ingress:
  - from:
    - namespaceSelector:
        matchLabels: { env: prod }       # 동일 블록(-) -> AND 조건!
      podSelector:
        matchLabels: { app: checkout-api }
    ports:
    - protocol: TCP
      port: 5432
  egress:
  - to:
    - namespaceSelector:
        matchLabels: { kubernetes.io/metadata.name: kube-system }
      podSelector:
        matchLabels: { k8s-app: kube-dns }
    ports:
    - protocol: UDP
      port: 53
    - protocol: TCP
      port: 53
```

### Lab 3-B. Kyverno Policy-as-Code (Root 실행 금지 및 `:latest` 태그 배포 원천 차단)
```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: disallow-latest-and-root
spec:
  validationFailureAction: Enforce       # 위반 시 kube-apiserver 입구에서 즉시 차단!
  rules:
  - name: require-image-tag
    match:
      any:
      - resources: { kinds: ["Pod"] }
    validate:
      message: "프로덕션 파드는 :latest 태그를 사용할 수 없습니다. 불변 버전 태그나 sha256 다이제스트를 지정하세요."
      pattern:
        spec:
          containers:
          - image: "!*:latest"
```

### Lab 3-C. 오케스트레이션 심층 비교 정리 (컨테이너 vs VM vs 샌드박스 런타임)
| 구분 | 일반 OCI 컨테이너 (`runc`) | 샌드박스 컨테이너 (`gVisor` / `Kata`) | 전통적 VM (KVM / EC2) |
| :--- | :--- | :--- | :--- |
| **커널 공유 여부** | 호스트 커널 공유 | 유저공간 커널(`gVisor`) / 전용 마이크로 커널(`Kata`) | 완전 독립 Guest OS 커널 |
| **기동 시간** | ~100ms ~ 1초 | ~200ms ~ 1.5초 | ~30초 ~ 수 분 |
| **보안 격리 강도** | 보통 (Namespaces + seccomp + AppArmor) | **매우 높음** (멀티테넌트 AI 코드 실행 샌드박스 최적) | 최상 (하드웨어 VT-x/AMD-V) |

## 3.6 🎯 실전 CBT 문제 은행 핵심 출제 포인트 & 해설 매핑 (Questions & Key Concepts)

이 섹션은 CBT 문제 은행(**questions_kcna_domain3.json 50문항**)의 모든 핵심 개념(`key_concept`), 정답 해설 및 빈출 함정 키워드와 1:1로 일치하도록 정리된 요약본입니다.

| 출제 핵심 개념 (Key Concept) | 공식 출제 의도 및 표준 인터페이스 정의 | CBT 대표 오답 함정 & 판별 포인트 |
| :--- | :--- | :--- |
| **CRI (Container Runtime Interface)** | kubelet과 컨테이너 런타임(containerd, CRI-O) 간의 gRPC 통신 사양 | • 쿠버네티스 1.24에서 레거시 dockershim이 완전히 제거되어 containerd 직접 통신 표준화. |
| **OCI (Open Container Initiative)** | 컨테이너 런타임 표준(runtime-spec, runc) 및 이미지 포맷 표준(image-spec) | • 특정 벤더(Docker)에 종속되지 않고 어떤 OCI 호환 런타임에서도 동일하게 컨테이너 실행 보장. |
| **CNI (Container Network Interface)** | 파드에 IP 주소를 할당하고 파드 간 오버레이 네트워크 통신을 구성하는 플러그인 사양 (Calico, Flannel, Cilium) | • CNI 플러그인이 미설치되면 클러스터의 모든 워커 노드는 `NotReady` 상태로 유지됨. |
| **CSI (Container Storage Interface)** | 서드파티 스토리지 벤더가 쿠버네티스 코어 코드 수정 없이 플러그인 형태로 볼륨을 연동할 수 있게 해주는 외부(Out-of-tree) 사양 | • In-tree 스토리지 플러그인 방식의 유지보수 한계를 극복하기 위해 제정됨. |
| **Namespaces vs cgroups (Linux)** | • **Namespaces**: 프로세스 간 격리 (PID, Mount, Network, IPC, UTS, User)<br>• **cgroups**: CPU, Memory, I/O 등 시스템 자원 사용량 제한 및 계측 | • 격리(Isolation)는 Namespaces가 담당하고, 자원 제한(Resource Limits)은 cgroups가 담당함 (혼동 금지). |
| **3대 컨테이너 프로브** | • **StartupProbe**: 애플리케이션 초기 기동 완료 대기<br>• **LivenessProbe**: 컨테이너 멈춤(Hang) 감지 시 강제 재시작<br>• **ReadinessProbe**: 준비 미완료 시 서비스 엔드포인트에서 트래픽만 격리 | • Liveness 실패는 파드를 재시작시키지만, Readiness 실패는 파드를 죽이지 않고 트래픽 인입만 차단함. |
