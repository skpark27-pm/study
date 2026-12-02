#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Part 2 of the Textbook-Grade CKA Master Glossary (docs/01_GLOSSARY_KR_EN.md)
Covers:
- Chapter 3: 고급 스케줄링, 리소스 제어 및 노드 유지보수 + Fig 3
- Chapter 4: 서비스, Ingress, CoreDNS 및 NetworkPolicy + Fig 4
- Chapter 5: 스토리지 아키텍처, PV/PVC, StorageClass 및 CSI + Fig 5
"""

CKA_PART_2 = r"""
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
"""
