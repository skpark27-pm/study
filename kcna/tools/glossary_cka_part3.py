#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Part 3 of the Textbook-Grade CKA Master Glossary (docs/01_GLOSSARY_KR_EN.md)
Covers:
- Chapter 6: API 보안, 인증/인가, RBAC & SecurityContext + Fig 6
- Chapter 7: 장애 진단 및 트러블슈팅 매뉴얼 + Fig 7
- Chapter 8: 실전 시험 영문 키워드 · 에러 로그 · Exit Code 즉시 해독 사전
"""

CKA_PART_3 = r"""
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
"""
