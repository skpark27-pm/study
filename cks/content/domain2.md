# Domain 2: System Hardening & Minimize Microservice Vulnerabilities (30%)

> **CKS Domain 2**는 CNCF 커리큘럼의 **System Hardening (10%)**과 **Minimize Microservice Vulnerabilities (20%)**를 다룹니다. 워커 노드 호스트 OS의 공격 표면 축소, 리눅스 커널 보안 모듈(**AppArmor · Seccomp · Capabilities**), **Pod Security Admission (PSA)**, **gVisor/Kata 샌드박스**, **Secrets KMS / External Secrets / Service Mesh mTLS**, 그리고 **User Namespace (`hostUsers: false`)**까지 컨테이너 탈출(Escape)을 원천 봉쇄하는 실전 기술을 학습합니다.

<figure class="textbook-figure">
  <img src="images/01_cks_4c_cluster_hardening.svg" alt="CKS Defense-in-Depth: Cluster, System & Microservice Hardening" />
  <figcaption><strong>[그림 1]</strong> 호스트 OS/커널(AppArmor·Seccomp·Capabilities) 및 마이크로서비스 격리(PSA·gVisor/Kata·mTLS·Secrets) 다층 방어 아키텍처</figcaption>
</figure>

---

## 1. 호스트 OS · 커널 · AppArmor · Seccomp · Capabilities (System Hardening)

컨테이너는 VM이 아니라 **호스트 리눅스 커널을 공유하는 격리된 프로세스(Namespace + cgroups)**입니다. 따라서 컨테이너 내부 프로세스가 커널 취약점을 통해 탈출(Escape)했을 때 호스트 OS에 공격 도구나 불필요 데몬이 남아 있으면 노드 전체가 즉시 장악됩니다.

### 1.1 호스트 OS 공격 표면 최소화 & 커널 파라미터 (`sysctl`)

```bash
# [Lab 2.1] 워커 노드 불필요 포트/데몬/패키지 감사 및 제거
ss -tulnp                                # 비인가 리스닝 포트 전수 조사 (예: cups, rpcbind, nginx)
systemctl list-unit-files --state=enabled
systemctl disable --now apache2 rpcbind  # 불필요 데몬 영구 중지
apt-get purge -y gcc make netcat-openbsd # 공격자 컴파일/역셸 유틸리티 제거

# /etc/sysctl.d/99-k8s-hardening.conf 커널 강화 (주의: ip_forward=1은 K8s CNI 필수!)
cat << 'EOF' > /etc/sysctl.d/99-k8s-hardening.conf
net.ipv4.ip_forward = 1                  # K8s 파드 라우팅 필수 (절대 0으로 끄지 말 것!)
net.bridge.bridge-nf-call-iptables = 1
kernel.kptr_restrict = 2                 # /proc/kallsyms 커널 심볼 주소 노출 차단
kernel.dmesg_restrict = 1                # 비특권 유저의 dmesg 커널 로그 열람 차단
kernel.yama.ptrace_scope = 1             # 비인가 프로세스 ptrace 메모리 주입 제한
EOF
sysctl --system
```

### 1.2 AppArmor Profile (`apparmor_parser` · Enforce 모드 · K8s `appArmorProfile`)

**AppArmor**는 리눅스 커널 LSM(Linux Security Module)으로, 특정 프로그램이 접근할 수 있는 **파일 경로(Path), 읽기/쓰기/실행 권한, 네트워크 소켓, Capabilities**를 화이트리스트/블랙리스트로 강제합니다.

```text
# [Lab 2.2] /etc/apparmor.d/k8s-deny-write-proc (파일 쓰기 및 셸 차단 프로파일 예시)
#include <tunables/global>

profile k8s-deny-write-proc flags=(attach_disconnected,mediate_deleted) {
  #include <abstractions/base>
  file,
  # /proc 및 /etc/shadow, /tmp 쓰기 차단
  deny /proc/** w,
  deny /etc/shadow rwx,
  deny /bin/sh x,
  deny /bin/bash x,
}
```

```bash
# 중요: 파드가 스케줄링될 수 있는 **모든 워커 노드**에서 Enforce 모드로 커널 로드!
apparmor_parser -q /etc/apparmor.d/k8s-deny-write-proc
aa-status | grep k8s-deny-write-proc
```

```yaml
# K8s 1.30+ GA 정식 필드 (구버전 container.apparmor.security.beta.kubernetes.io 어노테이션 대체)
apiVersion: v1
kind: Pod
metadata:
  name: hardened-apparmor-pod
spec:
  securityContext:
    appArmorProfile:
      type: Localhost
      localhostProfile: k8s-deny-write-proc   # /etc/apparmor.d 파일명이 아니라 'profile 이름' 일치 필수!
  containers:
    - name: app
      image: nginx:1.27-alpine
```

> **🎯 실전/시험 함정**:
> 1. Control Plane 노드에만 `apparmor_parser`를 실행해 두고 워커 노드에 프로파일을 올리지 않으면 파드가 워커 노드에서 기동 거부(`Blocked`)됩니다.
> 2. `localhostProfile`에는 파일 경로(`/etc/apparmor.d/...`)가 아니라 파일 내부 **`profile <이름>`에 선언된 프로파일 이름**을 적어야 합니다!

### 1.3 Seccomp (`RuntimeDefault` vs `Localhost` 커스텀 시스템콜 필터)

리눅스 커널에는 약 300여 개의 시스템콜(syscall)이 있으며, 컨테이너 탈출 익스플로잇의 상당수는 `unshare`, `clone`, `ptrace`, `keyctl`, `bpf`, `kexec_load` 같은 위험한 시스템콜을 통해 발생합니다. **Seccomp(Secure Computing Mode)**는 프로세스가 호출할 수 있는 **시스템콜 자체**를 필터링합니다.

| Seccomp 모드 | 동작 방식 | CKS 실전 적용 기준 |
| :--- | :--- | :--- |
| **`Unconfined`** | 시스템콜 필터링 없음 (기본 과거 동작) | ❌ **보안 감사 부적합** (모든 커널 syscall 노출) |
| **`RuntimeDefault`** | 컨테이너 런타임(containerd/CRI-O) 기본 프로파일 적용 (~44개 고위험 syscall 자동 차단) | ✅ **PSA `Restricted` 필수 최소 표준**, 대부분의 일반 앱 안전 작동 |
| **`Localhost`** | 워커 노드의 **`/var/lib/kubelet/seccomp/<상대경로>`** JSON 커스텀 화이트리스트 적용 | ✅ 고보안 워크로드 (`audit.json` 로깅 프로파일 or 특정 syscall 핀포인트 차단) |

```yaml
# [Lab 2.3] /var/lib/kubelet/seccomp/profiles/audit.json 을 참조하는 Seccomp 설정
# 주의: localhostProfile 경로는 반드시 /var/lib/kubelet/seccomp/ 기준 '상대 경로' 지정!
apiVersion: v1
kind: Pod
metadata:
  name: seccomp-audit-pod
spec:
  securityContext:
    seccompProfile:
      type: Localhost
      localhostProfile: profiles/audit.json   # 실제 파일: /var/lib/kubelet/seccomp/profiles/audit.json
  containers:
    - name: app
      image: hashicorp/http-echo:1.0
      securityContext:
        allowPrivilegeEscalation: false
        capabilities:
          drop: ["ALL"]
```

### 1.4 Linux Capabilities Drop & `allowPrivilegeEscalation: false`

전통적인 `root` 권한을 약 40개의 세분화된 조각으로 나눈 것이 **Linux Capabilities**입니다. 기본 컨테이너 런타임도 일부 Capabilities(예: `NET_RAW`, `CHOWN`, `SETUID`, `DAC_OVERRIDE`)를 기본 부여하므로, `NET_RAW`를 악용한 ARP 스푸핑/DNS 포이즈닝이나 `SYS_ADMIN`을 통한 cgroup 탈출을 막으려면 **`drop: ["ALL"]` 후 최소 필요 항목만 `add`** 해야 합니다.

```yaml
securityContext:
  runAsNonRoot: true
  runAsUser: 10001
  runAsGroup: 10001
  allowPrivilegeEscalation: false   # setuid/setgid 바이너리를 통한 권한 상승(NoNewPrivs) 원천 차단!
  readOnlyRootFilesystem: true
  capabilities:
    drop: ["ALL"]                   # 모든 기본 capability 제거
    add: ["NET_BIND_SERVICE"]       # 1024 미만 포트 바인딩이 꼭 필요할 때만 단일 추가
```

---

## 2. Pod Security Admission (PSA) · 샌드박스 런타임 (`gVisor` / `Kata`)

### 2.1 Pod Security Standards (PSS) 3대 프로파일 완벽 비교

K8s 1.25부터 레거시 `PodSecurityPolicy(PSP)`가 완전히 삭제되었고, 내장 어드미션 컨트롤러인 **Pod Security Admission (PSA)**이 공식 표준입니다.

| PSS 프로파일 | 핵심 차단 항목 | 허용 대상 | 실전 용도 |
| :--- | :--- | :--- | :--- |
| **Privileged** | 제한 없음 (모두 허용) | HostPath, Privileged, hostNetwork 등 | CNI(Cilium/Calico), CSI 스토리지 드라이버 등 `kube-system` 한정 |
| **Baseline** | `privileged: true`, `hostNetwork`, `hostPID`, `hostIPC`, `hostPath`, 위험 Capabilities(`SYS_ADMIN`/`NET_ADMIN` 등), `hostPort` 차단 | `runAsUser: 0`(root) 및 `Seccomp Unconfined`는 **아직 허용됨** | 기존 레거시 컨테이너 중 root 실행이 불가피한 과도기 네임스페이스 |
| **Restricted** | **Baseline 전체 + `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `capabilities.drop: ["ALL"]` (오직 `NET_BIND_SERVICE`만 add 허용), `seccompProfile: RuntimeDefault/Localhost` 의무화** | 최소 비특권 보안 표준을 모두 통과한 파드만 허용 | **모든 프로덕션 애플리케이션 네임스페이스 표준!** |

### 2.2 PSA 3가지 제어 모드 (`enforce` · `audit` · `warn`) 점진적 전환

```bash
# [Lab 2.4] 프로덕션 네임스페이스에 중단 없이 PSA Restricted 안전 롤아웃
# 1단계: 현재는 baseline만 강제(enforce)하되, restricted 기준 위반 시 경고(warn) + 감사로그(audit) 기록
kubectl label ns prod-orders \
  pod-security.kubernetes.io/enforce=baseline \
  pod-security.kubernetes.io/enforce-version=v1.31 \
  pod-security.kubernetes.io/warn=restricted \
  pod-security.kubernetes.io/warn-version=v1.31 \
  pod-security.kubernetes.io/audit=restricted \
  pod-security.kubernetes.io/audit-version=v1.31 \
  --overwrite

# 2단계: 경고된 Deployment를 모두 비루트/Drop ALL/Seccomp으로 수정한 뒤 최종 enforce 전환
kubectl label ns prod-orders pod-security.kubernetes.io/enforce=restricted --overwrite
```

* **클러스터 전역 기본값 & 예외 (`AdmissionConfiguration`)**:
  네임스페이스 라벨을 깜빡하고 새 네임스페이스를 만들었을 때도 보호되려면 `kube-apiserver` `--admission-control-config-file`에 전역 `PodSecurity` 설정을 두고 `defaults.enforce: restricted`, `exemptions.namespaces: [kube-system]`을 정의합니다.

### 2.3 Sandbox Runtime (`gVisor` `runsc` · `Kata Containers` · User Namespace `hostUsers: false`)

* **언제 일반 `runc` + Seccomp로 부족한가?**: 외부 사용자가 업로드한 임의 코드(AI 에이전트 코드 실행기, 멀티테넌트 SaaS 플러그인, 온라인 저지)를 실행할 때는 호스트 커널을 공유하는 `runc`의 미발견 커널 제로데이 취약점이 치명적입니다.
  - **gVisor (`runsc`)**: Go로 작성된 **유저스페이스 커널(Sentry)**이 파드의 모든 시스템콜을 가로채 에뮬레이션하여 호스트 리눅스 커널 직접 호출을 차단합니다. (고I/O DB보다 웹/코드 샌드박스에 적합)
  - **Kata Containers**: 각 파드를 초경량 **하드웨어 가상화 마이크로VM(Firecracker/QEMU)** 안에서 실행해 독립된 게스트 커널을 제공합니다. (노드 중첩 가상화/KVM 지원 필수)

```yaml
# [Lab 2.5] RuntimeClass(gVisor) + K8s User Namespace(hostUsers: false) 격리 예시
apiVersion: node.k8s.io/v1
kind: RuntimeClass
metadata:
  name: gvisor
handler: runsc
---
apiVersion: v1
kind: Pod
metadata:
  name: untrusted-ai-sandbox
spec:
  runtimeClassName: gvisor
  # 또는 일반 runc에서 호스트 UID 0 탈출을 막는 User Namespace 격리 (K8s 1.30+):
  # hostUsers: false   # 주의: gVisor/hostNetwork/privileged와는 조합 불가 여부 런타임 확인 필요
  containers:
    - name: runner
      image: python:3.12-slim
```

---

## 3. Secrets 보안 · Service Mesh mTLS · ImagePullSecrets · Ephemeral Debug

### 3.1 Kubernetes Secret 3대 함정 & External Secrets Operator (ESO)

1. **Base64 != 암호화**: Secret YAML의 `data:` 필드는 단순 Base64 인코딩입니다. GitOps 저장소에 평문 Secret YAML을 커밋하면 전 세계에 비밀번호를 공개하는 것과 같습니다.
   - **해결**: `External Secrets Operator(ESO)` 또는 `Secrets Store CSI Driver`를 사용해 AWS Secrets Manager, Azure Key Vault, HashiCorp Vault에서 파드로 직접 비밀을 동기화·마운트합니다.
2. **환경변수(`env`) vs tmpfs 볼륨 마운트(`volumeMounts`)**:
   - `env:`로 주입한 Secret은 `kubectl describe`, 크래시 덤프, `/proc/<pid>/environ`, 디버그 로그에 그대로 노출됩니다.
   - `volumeMounts` (`readOnly: true`)로 마운트하면 노드 메모리(`tmpfs`)에만 존재하며 디스크에 쓰이지 않습니다.

### 3.2 Service Mesh Mutual TLS (Istio `PeerAuthentication STRICT` / Cilium SPIFFE)

파드 간 동서(East-West) 트래픽을 암호화하고 L4 IP가 아닌 암호학적 워크로드 ID(`spiffe://cluster.local/ns/<ns>/sa/<sa>`)로 인증·인가하려면 Service Mesh mTLS가 필수입니다.

```yaml
# [Lab 2.6] Istio 네임스페이스 전체 STRICT mTLS 강제 (평문 트래픽 다운그레이드 공격 차단)
apiVersion: security.istio.io/v1beta1
kind: PeerAuthentication
metadata:
  name: default-strict-mtls
  namespace: prod-payments
spec:
  mtls:
    mode: STRICT   # PERMISSIVE는 마이그레이션 과도기용! 운영 전환 후 반드시 STRICT!
```

### 3.3 멀티테넌트 `imagePullPolicy: Always` & `kubectl debug`

* **노드 이미지 캐시 우회 취약점**: 노드 A에 테넌트 1이 `imagePullSecrets`로 풀링한 비공개 이미지 `corp/secret-app:v1`이 남아 있을 때, 같은 노드에 스케줄된 테넌트 2의 파드가 **`imagePullPolicy: IfNotPresent`(기본값 일부)**를 쓰면 레지스트리 인증 없이 로컬 캐시된 타 테넌트 비공개 이미지를 실행할 수 있습니다!
  - **해결**: `AlwaysPullImages` 어드미션 플러그인(또는 Kyverno/ValidatingAdmissionPolicy)으로 모든 파드에 `imagePullPolicy: Always`를 강제해 매번 레지스트리 자격증명을 검증하게 합니다.
* **Distroless 장애 디버깅 (`kubectl debug`)**: 프로덕션 이미지에 `bash`/`curl`을 넣지 않고도, 문제 발생 시 `kubectl debug -it <pod> --image=nicolaka/netshoot --target=<container>`로 일시적 Ephemeral Container를 붙여 네트워크·프로세스 네임스페이스를 안전하게 진단할 수 있습니다.

---

## 4. Multi-Tenancy · `hostPath`/`hostPID` 차단 · `NodeRestriction`

* **Host 탈출 4대 금지 필드**: `hostPath`(특히 `/var/run/docker.sock`, `/var/run/containerd/containerd.sock`, `/etc/kubernetes`), `hostNetwork: true`, `hostPID: true`, `hostIPC: true`.
  - 예: `hostPID: true` + 루트 권한이 있으면 파드 안에서 `nsenter -t 1 -m -u -n -i sh` 한 줄로 호스트 노드 루트 셸을 획득합니다!
* **Soft vs Hard Multi-Tenancy**:
  - **Soft Multi-tenancy (사내 팀 간)**: `Namespace` + `RBAC` + `Default-Deny NetworkPolicy` + `PSA Restricted` + `ResourceQuota` + `LimitRange` (CPU/RAM/Pod 개수 DoS 방어).
  - **Hard Multi-tenancy (외부 비신뢰 고객)**: 호스트 커널 공유 리스크 때문에 별도 전용 클러스터 또는 전용 컨트롤 플레인(`vCluster`) + 전용 워커 노드풀 + `gVisor/Kata` 결합이 필수입니다.

### 4.1 [실전 보안 랩] Seccomp 커스텀 JSON + ExternalSecrets + ResourceQuota/LimitRange 풀 스택

```json
// [Lab 2.7] /var/lib/kubelet/seccomp/profiles/deny-unshare-ptrace.json
// 주의: 기본 허용(SCMP_ACT_ALLOW) 후 특정 탈출 시스템콜만 차단하거나, 화이트리스트 방식 사용
{
  "defaultAction": "SCMP_ACT_ALLOW",
  "architectures": ["SCMP_ARCH_X86_64", "SCMP_ARCH_ARM64"],
  "syscalls": [
    {
      "names": ["unshare", "ptrace", "kexec_load", "bpf", "mount"],
      "action": "SCMP_ACT_ERRNO"
    }
  ]
}
```

```yaml
# [Lab 2.8] PSA Restricted + External Secrets(tmpfs 마운트) + ResourceQuota/LimitRange 통합 매니페스트
apiVersion: v1
kind: ResourceQuota
metadata:
  name: tenant-quota
  namespace: prod-fintech
spec:
  hard:
    pods: "30"
    requests.cpu: "8"
    limits.memory: 16Gi
---
apiVersion: v1
kind: LimitRange
metadata:
  name: default-container-limits
  namespace: prod-fintech
spec:
  limits:
    - type: Container
      default: { cpu: "500m", memory: "512Mi" }
      defaultRequest: { cpu: "100m", memory: "128Mi" }
---
apiVersion: external-secrets.io/v1beta1
kind: ExternalSecret
metadata:
  name: db-credentials
  namespace: prod-fintech
spec:
  refreshInterval: 1h
  secretStoreRef:
    name: vault-backend
    kind: ClusterSecretStore
  target:
    name: db-credentials-k8s
  data:
    - secretKey: password
      remoteRef:
        key: prod/orders/db
        property: password
```

#### CKS Domain 2 커널/워크로드 격리 트레이드오프 심층 비교

| 격리 계층 | 보호 메커니즘 | 차단 가능한 공격 | 우회/한계점 (보완 수단) |
| :--- | :--- | :--- | :--- |
| **Capabilities Drop (`ALL`)** | 프로세스 특권 비트맵 제거 | `NET_RAW`(ARP 스푸핑), `SYS_ADMIN`(cgroups 탈출) | 정상 비루트 유저의 커널 syscall 제로데이(→ Seccomp/gVisor 보완) |
| **Seccomp (`RuntimeDefault`/`Localhost`)** | Linux 커널 syscall 필터링 | `unshare`, `ptrace`, `io_uring`, `kexec_load` 악용 | 파일 경로별 세부 제어 불가(→ AppArmor 보완) |
| **AppArmor (`Localhost`)** | 경로/바이너리 기반 MAC 강제 | `/etc/shadow`·`/proc` 쓰기, 비인가 `/bin/sh` 실행 | 모든 워커 노드에 프로파일 배포 필요 |
| **User Namespace (`hostUsers: false`)** | 컨테이너 UID 0 → 호스트 비특권 UID 매핑 | 호스트 파일/커널 UID 0 탈취 무력화 | `hostNetwork`/`privileged`와 동시 사용 불가 |
| **gVisor / Kata (`RuntimeClass`)** | 유저스페이스 커널 / 경량 마이크로VM | **미발견 호스트 커널 제로데이(Kernel Escape)** | 고성능 저지연 I/O DB에는 오버헤드 존재 |

---

### 4.2 [실전 문제 풀이 랩] PSA `Restricted` 위반 Pod 교정 & Service Mesh `AuthorizationPolicy`

CKS 실기 시험에서 자주 출제되는 패턴은 **"기존 Deployment가 PSA `restricted` 네임스페이스에서 생성되지 못하고 있다. 원인을 찾고 보안을 준수하도록 수정하라"**입니다.

```bash
# 1. 원인 진단: Deployment는 생성됐으나 ReplicaSet이 파드 생성에 실패한 이벤트 확인
kubectl -n prod-fintech describe rs -l app=legacy-billing

# 2. 오류 예시:
# Error creating: pods "legacy-billing-xxx" is forbidden: violates PodSecurity "restricted:latest":
# allowPrivilegeEscalation != false, unrestricted capabilities, runAsNonRoot != true, seccompProfile
```

```yaml
# 3. 교정된 Pod Template + Istio L7 AuthorizationPolicy (특정 ServiceAccount의 GET만 허용)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: legacy-billing
  namespace: prod-fintech
spec:
  template:
    spec:
      automountServiceAccountToken: false
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: billing
          image: harbor.corp.internal/fintech/billing@sha256:91ab...
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: ["ALL"]
---
apiVersion: security.istio.io/v1beta1
kind: AuthorizationPolicy
metadata:
  name: allow-checkout-only
  namespace: prod-fintech
spec:
  selector:
    matchLabels:
      app: legacy-billing
  action: ALLOW
  rules:
    - from:
        - source:
            principals: ["cluster.local/ns/prod-checkout/sa/checkout-api"]  # SPIFFE mTLS ID!
      to:
        - operation:
            methods: ["GET", "POST"]
            paths: ["/api/v1/charge"]
```

---

## 5. Domain 2 실전 시험 함정 Top 5 요약

1. **Seccomp `Localhost` 경로에 `/var/lib/kubelet/seccomp/audit.json` 전체 절대경로를 적음** → ❌ Kubelet이 `/var/lib/kubelet/seccomp/var/lib/kubelet/...`을 찾다 실패합니다! 반드시 상대 경로 `audit.json` (또는 `profiles/audit.json`)을 적어야 합니다.
2. **AppArmor 프로파일 적용 시 `/etc/apparmor.d/my-file` 파일명을 적거나 마스터 노드에만 로드함** → ❌ 파일 내부 **`profile <이름>`**과 일치해야 하며 **모든 워커 노드**에 `apparmor_parser -q`로 로드해야 합니다.
3. **PSA `enforce: restricted` 네임스페이스에서 `kubectl apply -f deploy.yaml`이 성공해서 통과한 줄 앎** → ❌ PSA는 ReplicaSet이 **Pod**를 생성할 때 차단하므로 `kubectl get rs`/`events`를 꼭 확인해야 합니다.
4. **Pod `securityContext`에 `runAsNonRoot: true`만 넣고 `allowPrivilegeEscalation: false`와 `capabilities.drop: ["ALL"]`을 빼먹음** → ❌ PSA `Restricted` 기준 미달로 거부됩니다.
5. **Istio `PeerAuthentication`을 `PERMISSIVE`로 두고 mTLS가 강제된다고 생각함** → ❌ `PERMISSIVE`는 평문 HTTP 접속도 허용하므로 반드시 **`STRICT`**여야 합니다.

---

## 6. 공식 문서 레퍼런스
- [Kubernetes Pod Security Standards (Privileged, Baseline, Restricted)](https://kubernetes.io/docs/concepts/security/pod-security-standards/)
- [Restrict a Container's Syscalls with seccomp](https://kubernetes.io/docs/tutorials/security/seccomp/)
- [Restrict a Container's Access to Resources with AppArmor](https://kubernetes.io/docs/tutorials/security/apparmor/)
- [Kubernetes User Namespaces (`hostUsers: false`) & RuntimeClass](https://kubernetes.io/docs/concepts/workloads/pods/user-namespaces/)
