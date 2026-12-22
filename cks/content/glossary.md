# 📖 CNCF CKS (Kubernetes Security) 대백과 용어사전

> **70개 핵심 Kubernetes 보안 · NetworkPolicy · 제어 평면 하드닝 · AppArmor/Seccomp/PSA · 공급망(Trivy/Cosign/SBOM/SLSA) · Audit/Falco/Tetragon/포렌식 개념을 정의 → 동작 원리 → 실전/시험 함정 순서로 총망라한 대백과 사전입니다.**

---

## 제1장. Cluster Setup & Cluster Hardening (Domain 1)

### 1.1 Default-Deny NetworkPolicy
- **핵심 정의**: 네임스페이스 내 모든 파드(`podSelector: {}`)의 인바운드(Ingress)와 아웃바운드(Egress) 트래픽을 기본적으로 전면 차단하는 제로 트러스트 출발점 정책입니다.
- **동작 원리**: `policyTypes: [Ingress, Egress]`에 `ingress:`/`egress:` 허용 배열을 비워 두어 모든 패킷을 드롭하고, 별도 화이트리스트 NetworkPolicy와 합집합(Union)으로 필요한 경로만 엽니다.
- **실전/시험 함정**: Egress Default-Deny를 걸고 `kube-system` CoreDNS(UDP/TCP 53) 허용 정책을 빠뜨리면 클러스터 내 모든 서비스 이름 DNS 해석이 실패합니다.

### 1.2 NetworkPolicy `namespaceSelector` vs `podSelector` (AND vs OR)
- **핵심 정의**: `from`/`to` 규칙 블록 내에서 타 네임스페이스와 특정 파드 라벨을 결합해 트래픽 대상을 지정하는 셀렉터 문법입니다.
- **동작 원리**: 하나의 `-` 배열 요소 안에 `namespaceSelector`와 `podSelector`를 나란히 쓰면 **AND 조건**이고, 별도의 `-` 항목으로 쪼개면 **OR 조건**으로 평가됩니다.
- **실전/시험 함정**: 실수로 `-`를 두 번 써서 OR 조건이 되면 지정한 타 네임스페이스의 모든 파드가 들어올 수 있는 치명적 구멍이 생깁니다.

### 1.3 Cloud Metadata API SSRF Block (`169.254.169.254/32`)
- **핵심 정의**: 클라우드 워커 노드의 Instance Metadata Service(IMDS) IP인 `169.254.169.254/32`로의 파드 Egress 접근을 차단해 노드 IAM 자격증명 탈취를 막는 통제입니다.
- **동작 원리**: Egress `NetworkPolicy`의 `ipBlock: { cidr: 0.0.0.0/0, except: [169.254.169.254/32] }` 또는 IMDSv2 Hop Limit=1 설정으로 컨테이너 내 SSRF를 봉쇄합니다.
- **실전/시험 함정**: 인터넷 전체(`0.0.0.0/0`) 아웃바운드를 허용하면서 `except`로 메타데이터 IP를 제외하지 않으면 웹 파드 SSRF 한 번으로 클라우드 계정이 털립니다.

### 1.4 CiliumNetworkPolicy (eBPF L7 Policy)
- **핵심 정의**: 표준 K8s NetworkPolicy가 못 하는 HTTP 메서드/경로(`/api/v1/read`), gRPC, Kafka 토픽, FQDN 도메인 단위 필터링을 eBPF로 수행하는 확장 정책입니다.
- **동작 원리**: 커널 소켓·Envoy L7 프록시와 eBPF 맵을 연동해 IP가 수시로 변하는 외부 SaaS 도메인(`toFQDNs`)과 L7 API 경로를 파드 신원(Identity) 기반으로 제어합니다.
- **실전/시험 함정**: CNI가 NetworkPolicy를 지원하지 않는 기본 Flannel 등이라면 표준 NetworkPolicy YAML을 배포해도 아무 차단도 일어나지 않습니다(No-op).

### 1.5 Ingress TLS Termination & Gateway API
- **핵심 정의**: 클러스터 외부 HTTPS 트래픽을 `Secret(kubernetes.io/tls)` 인증서로 종단 암호화하고 평문 HTTP 요청을 HTTPS로 강제 리다이렉트하는 경계 통제입니다.
- **동작 원리**: `Ingress` `spec.tls` 또는 차세대 `Gateway API` `Gateway` 리스너의 `tls.certificateRefs`가 `tls.crt`/`tls.key`를 로드하며 `hosts`와 SNI가 일치해야 작동합니다.
- **실전/시험 함정**: Secret 키 이름을 `cert`/`key`처럼 임의로 넣거나 `tls.hosts`와 `rules.host` 도메인이 다르면 기본 가짜(Fake) 인증서로 폴백해 TLS 경고가 뜹니다.

### 1.6 `kube-apiserver` Hardening Flags
- **핵심 정의**: API Server 매니페스트(`/etc/kubernetes/manifests/kube-apiserver.yaml`)에서 익명 요청, 안전하지 않은 인가, Kubelet 미검증 연결을 차단하는 필수 플래그 집합입니다.
- **동작 원리**: `--anonymous-auth=false`, `--authorization-mode=Node,RBAC`, `--enable-admission-plugins=NodeRestriction,...`, `--profiling=false`, `--kubelet-certificate-authority`를 강제합니다.
- **실전/시험 함정**: Static Pod 매니페스트 수정 문법이 틀리면 `kubectl` 자체가 먹통이 되므로 수정 전 반드시 `/etc/kubernetes/manifests/` **바깥(`/tmp`)**에 백업해야 합니다.

### 1.7 `NodeRestriction` Admission Plugin
- **핵심 정의**: 각 워커 노드의 Kubelet이 API Server를 통해 자기 노드에 스케줄된 Pod와 자신의 상태만 수정할 수 있게 제한하는 내장 어드미션 플러그인입니다.
- **동작 원리**: `--authorization-mode=Node,RBAC`와 함께 동작하며, 침해된 노드의 Kubelet이 다른 노드의 파드·Secret을 건드리거나 `node-restriction.kubernetes.io/*` 보안 라벨을 조작하는 것을 막습니다.
- **실전/시험 함정**: `Node` Authorizer만 켜고 `NodeRestriction` 어드미션 플러그인을 누락하면 해킹된 워커 노드가 자기 라벨을 고쳐 민감 파드를 자기 노드로 끌어올 수 있습니다.

### 1.8 `etcd` Encryption at Rest (`EncryptionConfiguration`)
- **핵심 정의**: Kubernetes `Secret` 등이 etcd 키-값 저장소에 단순 Base64 평문으로 저장되지 않고 `aescbc` 또는 `kms` v2 프로바이더로 암호화 저장되게 하는 설정입니다.
- **동작 원리**: `kube-apiserver`의 `--encryption-provider-config`로 지정하며, `providers` 배열의 **첫 번째 항목**이 모든 신규/갱신 쓰기 암호화에 사용됩니다.
- **실전/시험 함정**: 설정 적용 후 `kubectl get secrets -A -o json | kubectl replace -f -`로 기존 Secret을 다시 쓰지 않으면 이전 Secret들은 계속 평문으로 남아 있습니다.

### 1.9 `kubelet` Security Configuration (`/var/lib/kubelet/config.yaml`)
- **핵심 정의**: 모든 워커 노드에서 컨테이너를 실행하는 Kubelet API(10250 포트)의 무인증 접근과 10255 읽기 전용 포트를 차단하는 호스트 설정입니다.
- **동작 원리**: `authentication.anonymous.enabled: false`, `authorization.mode: Webhook`, `authentication.x509.clientCAFile`, `readOnlyPort: 0`을 설정 후 `systemctl restart kubelet`을 실행합니다.
- **실전/시험 함정**: Kubelet 인가가 `AlwaysAllow`로 되어 있으면 10250 포트에 접근 가능한 누구든 파드 내 명령 실행(`/exec`)이 가능합니다.

### 1.10 CIS Kubernetes Benchmark & `kube-bench`
- **핵심 정의**: Center for Internet Security가 제정한 쿠버네티스 보안 표준 점검 항목을 자동 검사해 PASS/FAIL/WARN을 출력하는 Aqua Security 오픈소스 도구입니다.
- **동작 원리**: `kube-bench run --targets master,etcd,node,policies`로 Control Plane·etcd·Kubelet 플래그, PKI 파일 권한(`0600`), 소유자(`root:root`/`etcd:etcd`)를 전수 감사하고 교정 가이드를 제시합니다.
- **실전/시험 함정**: `etcd` 매니페스트의 `--client-cert-auth=true` 및 `--peer-client-cert-auth=true`, 그리고 `admin.conf` 파일 권한 `0600`이 대표 단골 FAIL 항목입니다.

### 1.11 RBAC Least Privilege (`Role` vs `ClusterRole`)
- **핵심 정의**: 사용자와 ServiceAccount에게 업무에 필요한 최소 API 리소스·동사(`get`/`list`/`watch`/`create` 등)만 허용하는 인가 체계입니다.
- **동작 원리**: 네임스페이스 단위 격리는 `Role`+`RoleBinding`을, 클러스터 전역이나 특정 네임스페이스별 재사용 템플릿은 `ClusterRole`+`RoleBinding` 조합을 활용합니다.
- **실전/시험 함정**: `ClusterRoleBinding`에 바인딩된 권한은 모든 네임스페이스(`kube-system` 포함)에 전역 적용되므로 앱 SA에는 절대 쓰지 말아야 합니다.

### 1.12 RBAC Dangerous Verbs (`escalate` · `bind` · `impersonate` · `pods/exec`)
- **핵심 정의**: 일반 권한처럼 보이지만 실질적으로 `cluster-admin` 권한 상승이나 클러스터 장악으로 직결되는 고위험 RBAC 동사 및 서브리소스입니다.
- **동작 원리**: `escalate`는 자신보다 높은 Role 생성, `bind`는 고권한 Role 바인딩, `impersonate`는 타 사용자/`system:masters` 사칭, `pods/exec`는 파드 셸 침투를 허용합니다.
- **실전/시험 함정**: `resourceNames: ["db-secret"]`로 특정 Secret만 읽게 제한할 때 `verbs`에 `list`나 `watch`를 넣지 말고 오직 `["get"]`만 허용해야 안전합니다.

### 1.13 `automountServiceAccountToken: false`
- **핵심 정의**: Kubernetes API 호출이 불필요한 파드에 `/var/run/secrets/kubernetes.io/serviceaccount/token` JWT 토큰이 자동 마운트되지 않도록 비활성화하는 설정입니다.
- **동작 원리**: `ServiceAccount` 또는 `Pod` `spec` 양쪽에서 `false`로 설정할 수 있으며, 둘 다 지정 시 Pod 설정이 우선합니다.
- **실전/시험 함정**: 정적 웹/프론트엔드 파드에 `default` SA 토큰이 자동 마운트되어 있으면 LFI 취약점만으로 K8s API 자격증명이 노출됩니다.

### 1.14 Bound Projected ServiceAccount Token (TokenRequest API)
- **핵심 정의**: K8s 1.24+ 기본 표준으로, 만료 기한 없는 구형 Secret 토큰 대신 Audience(`aud`)와 수명(`expirationSeconds`)이 제한된 단기 JWT를 Kubelet이 파드에 동적 프로젝션하는 방식입니다.
- **동작 원리**: 파드가 종료되거나 지정된 TTL이 만료되면 토큰이 자동 무효화되어 탈취 시 피해 시간 창(Window)을 극소화합니다.
- **실전/시험 함정**: 수동으로 `kubernetes.io/service-account-token` 타입의 영구 Secret을 생성하는 레거시 관행은 만료와 회전이 없어 피해야 합니다.

### 1.15 `kubeadm` Sequential Cluster Upgrade & Version Skew
- **핵심 정의**: 알려진 Kubernetes CVE 보안 취약점을 패치하기 위해 클러스터 가용성을 유지하면서 마이너 버전을 1단계씩 순차 업그레이드하는 절차입니다.
- **동작 원리**: Control Plane 노드(`kubeadm upgrade apply`) 먼저 업그레이드한 후 각 Worker Node를 `kubectl drain --ignore-daemonsets` → `kubeadm upgrade node` → `kubelet` 업그레이드 → `uncordon` 순서로 진행합니다.
- **실전/시험 함정**: 1.29에서 1.31로 마이너 버전을 건너뛰거나 Worker `kubelet` 버전을 `kube-apiserver`보다 높게 올리면 Version Skew 위반으로 장애가 발생합니다.

### 1.16 OIDC Authentication vs Static X.509 `kubeconfig`
- **핵심 정의**: 영구 정적 클라이언트 인증서 대신 중앙 IdP(Entra ID/Okta)가 발급하는 단기 OIDC JWT 토큰으로 `kube-apiserver` 사용자를 인증하는 엔터프라이즈 표준입니다.
- **동작 원리**: API Server의 `--oidc-issuer-url`과 `--oidc-client-id` 설정으로 IdP 공개키(JWKS)와 서명·만료를 검증하므로 퇴사자 발생 시 IdP 비활성화만으로 즉시 접근이 차단됩니다.
- **실전/시험 함정**: Kubernetes는 정적 클라이언트 인증서용 내장 CRL 폐기 목록이 약하므로 정적 `admin.conf` 공유는 심각한 운영 보안 리스크입니다.

### 1.17 `ValidatingAdmissionPolicy` (CEL In-Process Admission)
- **핵심 정의**: 외부 Webhook 서버나 추가 파드 운영 없이 `kube-apiserver` 내부 프로세스에서 CEL(Common Expression Language) 표현식으로 매니페스트를 검증·거부하는 K8s 1.30+ GA 정책 엔진입니다.
- **동작 원리**: `ValidatingAdmissionPolicy`(규칙 정의)와 `ValidatingAdmissionPolicyBinding`(대상 네임스페이스 및 `Deny`/`Audit`/`Warn` 액션 연결) 두 리소스로 구성됩니다.
- **실전/시험 함정**: 외부 Webhook 타임아웃이나 파드 장애에 의한 클러스터 데드락 위험이 없지만, 매니페스트 자동 수정(Mutation)이 필요할 때는 Kyverno/MutatingWebhook을 써야 합니다.

### 1.18 OPA Gatekeeper (`ConstraintTemplate` + Rego) vs Kyverno
- **핵심 정의**: 선언적 Rego 정책 언어 기반의 **OPA Gatekeeper**와, 별도 언어 없이 순수 Kubernetes YAML로 Validate·Mutate·Generate를 수행하는 **Kyverno** 양대 어드미션 엔진입니다.
- **동작 원리**: Kyverno는 새 네임스페이스가 생길 때 Default-Deny NetworkPolicy를 자동 생성(`Generate`)하거나 Cosign 이미지 서명(`verifyImages`)까지 단일 YAML로 처리할 수 있습니다.
- **실전/시험 함정**: Admission Webhook에 `failurePolicy: Fail`을 걸 때 `namespaceSelector`로 `kube-system`을 제외하지 않으면 정책 파드 재시작 시 클러스터가 마비됩니다.

### 1.19 Admission Phases (Mutating → Validating) & `--dry-run=server`
- **핵심 정의**: API Server가 인가(RBAC) 통과 후 **Mutating Webhook → 스키마 검증 → Validating Webhook → etcd 저장** 순으로 실행하는 파이프라인과 서버 측 사전 모의 검증 플래그입니다.
- **동작 원리**: `kubectl apply --dry-run=server`는 실제 etcd에 쓰지 않고 모든 Mutating/Validating 어드미션과 Policy를 실서버에서 통과시켜 봅니다.
- **실전/시험 함정**: `--dry-run=client`는 로컬 YAML 문법만 볼 뿐 클러스터의 Admission Webhook이나 RBAC 정책을 전혀 검증하지 못합니다.

---

## 제2장. System Hardening & Microservice Vulnerabilities (Domain 2)

### 1.20 Host OS Footprint Reduction (`ss` · `systemctl` · `sysctl`)
- **핵심 정의**: 워커 노드 OS에서 불필요한 네트워크 리스닝 데몬, 컴파일러(`gcc`), 디버깅 도구(`nc`)를 제거하고 커널 보안 파라미터를 강화하는 시스템 하드닝입니다.
- **동작 원리**: `ss -tulnp`로 열린 포트를 식별해 `systemctl disable --now`로 끄고, `kernel.kptr_restrict=2`·`dmesg_restrict=1`로 커널 주소 노출을 차단합니다.
- **실전/시험 함정**: 보안을 강화한다며 `net.ipv4.ip_forward=0`으로 꺼버리면 Kubernetes CNI 파드 간 패킷 라우팅이 완전히 마비됩니다.

### 1.21 AppArmor Profile (`apparmor_parser` · Enforce/Complain)
- **핵심 정의**: 리눅스 커널 LSM으로서 프로그램이 접근할 수 있는 파일 경로, 실행 바이너리, 네트워크 기능을 경로 기반 규칙으로 강제하는 MAC(Mandatory Access Control) 도구입니다.
- **동작 원리**: `apparmor_parser -q /etc/apparmor.d/<file>`로 Enforce 모드로 커널에 적재하고, 파드 `securityContext.appArmorProfile: { type: Localhost, localhostProfile: <profile_name> }`로 적용합니다.
- **실전/시험 함정**: 파드가 뜰 수 있는 **모든 워커 노드**에 프로파일이 사전 로드되어 있어야 하며, `localhostProfile`에는 파일명이 아니라 파일 내부 `profile <이름>`을 적어야 합니다.

### 1.22 Seccomp Profile (`RuntimeDefault` vs `Localhost`)
- **핵심 정의**: 컨테이너 프로세스가 호스트 리눅스 커널로 호출할 수 있는 시스템콜(syscall: `ptrace`, `unshare`, `bpf` 등)을 화이트리스트/블랙리스트로 차단하는 커널 필터입니다.
- **동작 원리**: `RuntimeDefault`는 containerd 기본 ~44개 위험 syscall을 차단하고, `Localhost`는 워커 노드의 `/var/lib/kubelet/seccomp/` 하위 JSON 프로파일을 적용합니다.
- **실전/시험 함정**: `localhostProfile` 필드에 `/var/lib/kubelet/seccomp/...` 전체 절대 경로를 적으면 경로 중복으로 파드가 실패하므로 반드시 상대 경로(예: `profiles/audit.json`)만 적어야 합니다.

### 1.23 Linux Capabilities Drop (`drop: ["ALL"]`)
- **핵심 정의**: 전통적인 전지전능한 root 권한을 약 40개 세부 권한으로 쪼갠 뒤, 컨테이너에서 불필요한 모든 Capabilities(`NET_RAW`, `SYS_ADMIN` 등)를 제거하는 통제입니다.
- **동작 원리**: `securityContext.capabilities.drop: ["ALL"]`을 기본 선언하고, 1024 미만 포트 바인딩이 꼭 필요할 때만 `add: ["NET_BIND_SERVICE"]`를 최소 추가합니다.
- **실전/시험 함정**: `NET_RAW`를 제거하지 않으면 침해된 컨테이너가 동일 노드 브리지에서 ARP 스푸핑과 Raw 패킷 스니핑을 시도할 수 있습니다.

### 1.24 `allowPrivilegeEscalation: false` & `runAsNonRoot: true`
- **핵심 정의**: 컨테이너 내부 프로세스가 `setuid`/`setgid` 바이너리나 파일 Capability를 통해 부모 프로세스보다 높은 권한(root)을 획득하지 못하게 커널 `no_new_privs` 플래그를 강제하는 설정입니다.
- **동작 원리**: `runAsNonRoot: true`는 이미지의 UID 0 기동을 Kubelet 단계에서 거부하고, `allowPrivilegeEscalation: false`는 실행 중 권한 상승을 봉쇄합니다.
- **실전/시험 함정**: `privileged: true`가 설정된 컨테이너에서는 `allowPrivilegeEscalation`을 끌 수 없으며, PSA `Restricted` 프로파일은 두 필드 모두를 필수 요구합니다.

### 1.25 Pod Security Admission (PSA) & Pod Security Standards (PSS)
- **핵심 정의**: 폐기된 PodSecurityPolicy(PSP)를 대체해 네임스페이스 라벨만으로 3단계 보안 프로파일(`Privileged`, `Baseline`, `Restricted`)을 강제하는 내장 어드미션 컨트롤러입니다.
- **동작 원리**: `enforce`(거부), `audit`(감사 로그 기록), `warn`(kubectl 경고 출력) 3개 모드를 조합해 무중단으로 `Restricted` 수준까지 점진 전환합니다.
- **실전/시험 함정**: PSA는 `Deployment`가 아니라 실제 생성되는 `Pod` 스펙만 검사하므로, `apply`가 성공했더라도 ReplicaSet 이벤트를 꼭 확인해야 합니다.

### 1.26 Sandbox Runtimes (`gVisor` `runsc` & `Kata Containers`)
- **핵심 정의**: 호스트 리눅스 커널을 공유하는 일반 `runc`의 커널 탈출 위험을 없애기 위해 `RuntimeClass`로 지정하는 고격리 샌드박스 컨테이너 런타임입니다.
- **동작 원리**: **gVisor**는 Go 유저스페이스 커널(`Sentry`)로 syscall을 가로채 에뮬레이션하고, **Kata Containers**는 각 파드를 초경량 마이크로VM(독립 게스트 커널)으로 격리합니다.
- **실전/시험 함정**: AI 에이전트 코드 실행기처럼 비신뢰 외부 코드를 실행하는 Hard Multi-tenancy에는 Seccomp만으로 부족하며 gVisor/Kata가 정석입니다.

### 1.27 Kubernetes User Namespaces (`hostUsers: false`)
- **핵심 정의**: 컨테이너 내부에서는 UID 0(root)으로 실행되더라도 호스트 리눅스 커널 관점에서는 비특권 고번호 UID(예: 65536+)로 매핑해 호스트 root 탈취를 무력화하는 K8s 1.30+ 기능입니다.
- **동작 원리**: 파드 `spec.hostUsers: false`를 지정하면 containerd/Linux 커널 idmap 마운트가 컨테이너 UID 0을 호스트 비특권 유저로 완벽히 격리합니다.
- **실전/시험 함정**: `hostNetwork`, `hostPID`, `hostIPC`, `privileged: true`와 함께 사용할 수 없으며 호스트 커널(6.3+ idmap 지원) 및 런타임 호환성이 필요합니다.

### 1.28 External Secrets Operator (ESO) & Secrets Store CSI Driver
- **핵심 정의**: Git 저장소에 Base64 K8s Secret YAML을 저장하지 않고 HashiCorp Vault, AWS Secrets Manager, Azure Key Vault 등에서 비밀을 안전하게 동기화·마운트하는 도구입니다.
- **동작 원리**: ESO는 외부 볼트 값을 주기적으로 K8s `Secret`으로 동기화하고, Secrets Store CSI Driver는 etcd에 Secret을 저장조차 하지 않고 파드 `tmpfs` 메모리에 직접 마운트합니다.
- **실전/시험 함정**: `Secret`을 `env:` 환경변수로 주입하면 프로세스 덤프와 에러 로그에 노출되므로 `volumeMounts`(`readOnly: true`)가 보안상 우월합니다.

### 1.29 Service Mesh Mutual TLS (Istio `PeerAuthentication STRICT` & SPIFFE)
- **핵심 정의**: 클러스터 내부 파드 간 동서(East-West) 통신을 양방향 TLS로 자동 암호화하고 `spiffe://` X.509 워크로드 신원으로 L7 인가를 강제하는 메커니즘입니다.
- **동작 원리**: Envoy 사이드카(또는 Cilium/Istio Ambient)가 워크로드 인증서를 자동 회전하며, `PeerAuthentication` `mode: STRICT` 설정 시 평문 HTTP 접속을 즉시 거부합니다.
- **실전/시험 함정**: 마이그레이션 과도기용인 `PERMISSIVE` 모드를 운영 환경에 그대로 방치하면 사이드카 없는 공격자 파드가 평문 다운그레이드 접속을 할 수 있습니다.

### 1.30 `AlwaysPullImages` & Multi-Tenant Cache Bypass Prevention
- **핵심 정의**: 같은 워커 노드에 다른 네임스페이스가 이미 내려받은 비공개 이미지 캐시를 자격증명 검증 없이 재사용하는 취약점을 막기 위해 항상 레지스트리 인증을 강제하는 정책입니다.
- **동작 원리**: `kube-apiserver` `--enable-admission-plugins=...,AlwaysPullImages`를 활성화하면 모든 파드의 `imagePullPolicy`가 `Always`로 강제 변조됩니다.
- **실전/시험 함정**: `imagePullPolicy: IfNotPresent` 상태에서는 `imagePullSecrets`가 없는 타 테넌트 파드도 노드에 캐시된 비밀 이미지를 띄울 수 있습니다.

### 1.31 `kubectl debug` (Ephemeral Debug Containers)
- **핵심 정의**: `bash`나 `curl`이 없는 Distroless 프로덕션 파드에서 장애가 발생했을 때, 실행 중인 파드를 재시작하지 않고 임시 디버깅 컨테이너를 붙여 진단하는 K8s 표준 명령입니다.
- **동작 원리**: `kubectl debug -it <pod> --image=busybox --target=<container>` 실행 시 대상 컨테이너와 프로세스 네임스페이스를 공유해 프로세스·파일·네트워크를 점검합니다.
- **실전/시험 함정**: 디버깅 편의를 위해 모든 프로덕션 이미지에 `curl`/`sh`를 남겨두는 대신 평시에는 Distroless를 유지하고 필요 시만 Ephemeral Container를 씁니다.

### 1.32 Host Escape Vectors (`hostPath` · `hostPID` · `hostNetwork` · `docker.sock`)
- **핵심 정의**: 파드가 호스트 노드의 파일시스템, 프로세스 트리(`PID 1`), 네트워크 스택에 직접 접근해 컨테이너 격리를 단숨에 무력화하는 4대 위험 설정입니다.
- **동작 원리**: 특히 `/var/run/docker.sock`이나 `/var/run/containerd/containerd.sock` `hostPath` 마운트는 컨테이너 안에서 호스트 전체를 제어하는 새 루트 컨테이너를 생성하게 해줍니다.
- **실전/시험 함정**: 영속 스토리지는 `hostPath` 대신 반드시 CSI 기반 `PersistentVolumeClaim(PVC)`을 사용해야 하며 PSA Baseline 이상에서 `hostPath`는 전면 금지됩니다.

### 1.33 `ResourceQuota` & `LimitRange` (Multi-Tenant DoS 방지)
- **핵심 정의**: 단일 네임스페이스가 사용할 수 있는 총 CPU/Memory/Pod 개수를 상한 제한하는 **ResourceQuota**와, 미지정 파드에 기본 `requests`/`limits`를 주입하는 **LimitRange**입니다.
- **동작 원리**: 메모리 누수나 포크 폭탄을 일으킨 파드가 워커 노드 전체 자원을 고갈시켜 인접 테넌트 워크로드까지 다운시키는 Noisy Neighbor DoS를 방어합니다.
- **실전/시험 함정**: `ResourceQuota`만 만들고 `LimitRange`를 안 만들면 `resources` 필드를 누락한 모든 파드 생성 요청이 Quota 검증 실패로 거부됩니다.

---

## 제3장. Supply Chain Security (Domain 3)

### 1.34 Multi-Stage Dockerfile & Distroless / Scratch Image
- **핵심 정의**: 빌드 도구(컴파일러·패키지 매니저)가 포함된 빌드 스테이지를 버리고, 순수 실행 바이너리만 셸 없는 최소 런타임 이미지(`Distroless`/`Scratch`)로 복사하는 기법입니다.
- **동작 원리**: `/bin/sh`, `apt`, `curl`, `wget`이 아예 존재하지 않으므로 애플리케이션에 RCE 취약점이 발생해도 공격자가 셸 스폰이나 도구 다운로드에 실패합니다.
- **실전/시험 함정**: Distroless에는 셸이 없으므로 `ENTRYPOINT`는 반드시 Exec JSON 배열(`["/app"]`)로 적어야 하며 `USER 65532`처럼 숫자 UID를 명시해야 합니다.

### 1.35 Immutable Image Digest Pinning (`@sha256:...`)
- **핵심 정의**: 변경 가능한 가변 태그(`:latest`, `:v1.2`) 대신 콘텐츠 주소 지정 암호화 해시(`image@sha256:...`)로 이미지를 고정하는 불변 배포 원칙입니다.
- **동작 원리**: CI에서 스캔·서명한 정확한 이미지 바이트열만 Kubelet이 실행하도록 보장해 레지스트리 태그 덮어쓰기(TOCTOU) 공격을 원천 차단합니다.
- **실전/시험 함정**: `:latest`나 `:1.0` 태그만 쓰면 레지스트리에 같은 이름으로 악성 이미지가 푸시된 뒤 파드 재스케줄 시 변조 이미지가 실행됩니다.

### 1.36 Dockerfile & YAML Static Analysis (`Hadolint` · `Kubescape` · `Checkov`)
- **핵심 정의**: 코드가 레지스트리에 빌드되거나 클러스터에 배포되기 전 CI 단계에서 Dockerfile 및 K8s 매니페스트의 보안 안티패턴을 사전 탐지하는 Shift-Left 도구입니다.
- **동작 원리**: `Hadolint`는 `USER root`, `ADD` URL 사용, 미고정 패키지 버전을 잡고, `Kubescape`/`Kubesec`/`Checkov`는 `privileged`, `hostPath`, Capabilities 누락을 차단합니다.
- **실전/시험 함정**: CI 정적 스캐너만 믿고 클러스터 내 Admission Controller를 생략하면 로컬에서 직접 `kubectl apply`하는 우회 배포를 막을 수 없습니다.

### 1.37 `Trivy` Vulnerability & Misconfiguration Scanner
- **핵심 정의**: 컨테이너 이미지 OS/언어 패키지 CVE, 파일시스템, Git 저장소, Kubernetes 매니페스트 설정 오류를 통합 스캔하는 Aqua Security 대표 오픈소스 스캐너입니다.
- **동작 원리**: `trivy image --severity CRITICAL,HIGH --exit-code 1 <img >`로 CI 게이트를 구현하고, `Trivy Operator`로 실행 중 파드의 신규 CVE를 지속 감시합니다.
- **실전/시험 함정**: 빌드 당일 취약점이 0개였더라도 다음 날 새 CVE가 발표되므로 레지스트리와 클러스터 내 주기적 재스캔이 반드시 병행되어야 합니다.

### 1.38 SBOM (Software Bill of Materials — SPDX & CycloneDX)
- **핵심 정의**: 컨테이너 이미지나 애플리케이션 내부에 포함된 모든 OS 패키지, 오픈소스 라이브러리, 전이 의존성 버전과 라이선스를 기록한 기계 판독 가능 소프트웨어 성분표입니다.
- **동작 원리**: `Syft`나 `Trivy`로 **SPDX**(ISO 표준) 또는 **CycloneDX**(OWASP 보안 표준) JSON을 생성해 OCI 레지스트리에 첨부하고, 신규 제로데이 발생 시 1초 내 영향 자산을 색출합니다.
- **실전/시험 함정**: SBOM은 취약점 보고서 자체가 아니라 '재료 목록'이므로 취약점 DB(`trivy sbom`) 또는 VEX 문서와 결합해 실제 악용 가능성을 판별합니다.

### 1.39 Sigstore `Cosign` (Image Signing & Keyless OIDC + Rekor)
- **핵심 정의**: 컨테이너 이미지와 SBOM/SLSA Attestation에 암호화 서명을 부여하고, 변조 불가 공개 투명성 로그(**Rekor**)와 **Fulcio** 단기 인증서로 출처를 검증하는 도구입니다.
- **동작 원리**: CI(GitHub Actions)가 OIDC 토큰으로 키 관리 부담 없는 Keyless 서명을 생성하고, 클러스터 Kyverno/Policy Controller가 배포 전 `@sha256` 서명을 검증합니다.
- **실전/시험 함정**: `cosign verify` 시 `--certificate-identity`와 `--certificate-oidc-issuer`를 검증하지 않으면 임의의 타인이 자기 OIDC 계정으로 서명한 악성 이미지도 통과합니다.

### 1.40 `ImagePolicyWebhook` Admission Controller
- **핵심 정의**: 파드 생성 시 컨테이너 이미지 목록을 외부 이미지 보안 검증 서버로 전송해 정책 통과 여부를 판단받는 Kubernetes 내장 Validating Admission 플러그인입니다.
- **동작 원리**: `AdmissionConfiguration`의 `kubeConfigFile`로 외부 웹훅 주소·CA를 연결하며 `kube-apiserver`에서 `--enable-admission-plugins`와 `--admission-control-config-file`을 켭니다.
- **실전/시험 함정**: 설정 내 **`defaultAllow: false`**를 반드시 명시해야 웹훅 서버 장애 시 미검증 이미지가 통과하는 Fail-Open 사고를 막습니다.

### 1.41 SLSA Provenance (Supply-chain Levels for Software Artifacts)
- **핵심 정의**: 빌드 아티팩트가 언제, 어떤 Git 커밋 소스로부터, 어떤 격리된 빌더 환경에서 생성되었는지 암호화 서명된 메타데이터로 보증하는 Google/OpenSSF 프레임워크입니다.
- **동작 원리**: SLSA Level 3은 Ephemeral 격리 빌더가 비위조 가능(Non-falsifiable)한 서명된 Provenance Attestation을 생성해 개발자 로컬 임의 빌드를 걸러냅니다.
- **실전/시험 함정**: 단순 이미지 해시 서명은 키가 탈취되면 악성 소스 빌드도 서명할 수 있으므로, 빌드 출처와 빌더 무결성을 증명하는 SLSA Provenance가 필요합니다.

### 1.42 CI/CD OIDC Secretless Push & Ephemeral Runners
- **핵심 정의**: CI 파이프라인에 장기 레지스트리 비밀번호를 저장하지 않고 OIDC JWT를 클라우드 IAM 단기 토큰으로 교환하며, 매 빌드마다 일회용(Ephemeral) 격리 러너를 사용하는 패턴입니다.
- **동작 원리**: OIDC 신뢰 정책의 `sub` 클레임으로 `main` 릴리스 브랜치만 푸시를 허용하고, PR 포크 빌드의 캐시가 프로덕션 빌드 캐시를 오염(Cache Poisoning)시키지 못하게 격리합니다.
- **실전/시험 함정**: K8s 내 이미지 빌드 시 `docker.sock` 마운트 DinD는 호스트 루트 탈취 경로이므로 반드시 비특권 `Kaniko` 또는 Rootless `BuildKit`을 써야 합니다.

### 1.43 Dependency Confusion & Private Artifact Proxy
- **핵심 정의**: 사내 비공개 패키지 이름(`@corp/auth`)을 공격자가 퍼블릭 npm/PyPI에 더 높은 버전으로 등록해 빌드 서버가 악성 패키지를 내려받게 만드는 공급망 공격과 그 방어책입니다.
- **동작 원리**: Lockfile(`package-lock.json`, `pip --require-hashes`, `go mod verify`) 해시 고정과 함께 모든 외부 패키지 조회를 사내 `Artifact Proxy`의 Scope 매핑을 통해서만 허용합니다.
- **실전/시험 함정**: `pip install -r requirements.txt`에 `--require-hashes` 없이 버전 범위(`>=1.0`)만 쓰면 업스트림 악성 패치가 자동 설치됩니다.

---

## 제4장. Monitoring, Logging & Runtime Security (Domain 4)

### 1.44 Kubernetes Audit Policy 4대 Level (`None` · `Metadata` · `Request` · `RequestResponse`)
- **핵심 정의**: API Server에 들어오는 요청마다 감사 로그에 기록할 세부 수준을 리소스·동사별로 차등 제어하는 정책입니다.
- **동작 원리**: **First-Match Wins(위에서 아래로 첫 일치 규칙 적용)** 원칙에 따라 상단에 노이즈 제외(`None`)와 민감 정보 보호(`secrets` → `Metadata`), 하단에 `Request`/`RequestResponse`를 배치합니다.
- **실전/시험 함정**: `secrets` 리소스에 `RequestResponse`를 적용하면 모든 클러스터 Secret의 평문 데이터가 감사 로그 파일에 그대로 기록되는 대형 유출 사고가 발생합니다.

### 1.45 Audit Stages & `omitStages: ["RequestReceived"]`
- **핵심 정의**: 단일 API 요청 생명주기의 4단계(`RequestReceived`, `ResponseStarted`, `ResponseComplete`, `Panic`) 중 불필요한 수신 단계를 생략해 로그 중복을 50% 줄이는 최적화입니다.
- **동작 원리**: `RequestReceived`를 생략하면 요청 완료 시점(`ResponseComplete`)에 최종 상태 코드와 함께 1건만 깔끔하게 기록되며, `exec`/`watch`는 `ResponseStarted`에서 시작을 포착합니다.
- **실전/시험 함정**: Audit 플래그 설정 시 `--audit-log-maxage`/`maxbackup`/`maxsize` 로테이션과 `hostPath` 볼륨 마운트를 빼먹으면 디스크 고갈 또는 API Server 부팅 실패가 발생합니다.

### 1.46 Audit Webhook Backend (`batch` vs `blocking`) & SIEM Offloading
- **핵심 정의**: 로컬 마스터 노드 디스크의 감사 로그가 공격자에게 삭제·변조(`rm -f`)되지 않도록 외부 WORM SIEM 서버로 실시간 스트리밍하는 전송 메커니즘입니다.
- **동작 원리**: `--audit-webhook-config-file`로 외부 HTTPS 엔드포인트를 연결하며, 일반적으로 `--audit-webhook-mode=batch`를 사용해 SIEM 일시 장애 시에도 API Server가 멈추지 않게 합니다.
- **실전/시험 함정**: 극고보안 환경에서 `blocking` 모드를 쓸 때 SIEM Webhook 서버가 다운되면 클러스터의 모든 `kubectl` API 요청이 타임아웃으로 마비됩니다.

### 1.47 Falco Runtime Behavioral Detection (`modern_ebpf`)
- **핵심 정의**: 리눅스 커널 시스템콜 스트림을 eBPF로 실시간 감시해 컨테이너 내 셸 실행, `/etc/shadow`·PKI 읽기, 비인가 아웃바운드 등 런타임 침해 행위를 탐지하는 CNCF 표준 도구입니다.
- **동작 원리**: 시스템콜 이벤트에 파드·네임스페이스·이미지 메타데이터를 결합해 규칙을 평가하며, 커스텀 규칙은 반드시 `/etc/falco/falco_rules.local.yaml`에 작성합니다.
- **실전/시험 함정**: `falco_rules.yaml` 기본 파일을 수정하면 패키지 갱신 시 초기화되며, 탐지 후 자동 격리가 필요하면 `Falcosidekick` + `Falco Talon`을 연동합니다.

### 1.48 Cilium Tetragon (`TracingPolicy` & Kernel `SIGKILL`)
- **핵심 정의**: eBPF를 활용해 유저스페이스로 이벤트를 올리지 않고 **커널 공간 내부에서 직접 프로세스 실행·파일 열기·네트워크 연결을 `SIGKILL`로 동기 차단**하는 런타임 강제 도구입니다.
- **동작 원리**: CRD `TracingPolicy`로 감시할 커널 함수(`sys_execve`, `security_file_open`)와 프로세스 인자를 정의하면 악성 행위가 완료되기 직전 커널이 프로세스를 즉시 종료합니다.
- **실전/시험 함정**: 커널 동기 `Sigkill`은 오탐 시 프로덕션 핵심 프로세스를 즉시 죽일 수 있으므로 반드시 Monitor 모드로 충분한 검증 후 차단 액션을 활성화해야 합니다.

### 1.49 Cilium Hubble (eBPF Network & DNS Anomaly Observability)
- **핵심 정의**: Cilium CNI의 eBPF 데이터패스를 활용해 사이드카 없이 파드·네임스페이스·DNS·HTTP L7 플로우와 Policy Drop 내역을 실시간 가시화하는 관측성 도구입니다.
- **동작 원리**: `hubble observe --verdict DROPPED` 또는 `--protocol dns`로 비인가 횡적 이동 시도, `NXDOMAIN` DGA 비코닝, 169.254.169.254 접근 시도를 즉시 색출합니다.
- **실전/시험 함정**: Hubble Relay/UI 대시보드가 인증 없이 외부에 열리면 클러스터 내부 전체 서비스 토폴로지가 노출되므로 사설망과 RBAC으로 보호해야 합니다.

### 1.50 Container Runtime Immutability (`readOnlyRootFilesystem: true`)
- **핵심 정의**: 실행 중인 컨테이너의 루트 파일시스템을 읽기 전용으로 잠가 공격자가 RCE 침투 후에도 웹셸·백도어·랜섬웨어를 디스크에 쓰지 못하게 막는 런타임 통제입니다.
- **동작 원리**: 앱이 임시 쓰기를 필요로 하는 `/tmp`나 `/var/run` 경로만 `emptyDir`(가급적 `medium: Memory` 및 `sizeLimit` 지정)으로 좁혀 마운트합니다.
- **실전/시험 함정**: `readOnlyRootFilesystem: true` 상태에서도 `/tmp` `emptyDir`에 `sizeLimit`이 없으면 공격자가 임시 디스크를 가득 채워 워커 노드 `DiskPressure` 장애를 유발할 수 있습니다.

### 1.51 Quarantine NetworkPolicy & Incident Forensics Workflow
- **핵심 정의**: 침해 의심 파드를 성급히 삭제해 증거를 없애지 않고, 먼저 네트워크만 완전 차단(`Quarantine`)한 채 메모리·프로세스·로그를 채증하는 K8s 인시던트 대응 정석입니다.
- **동작 원리**: 격리 라벨 부착으로 Ingress/Egress를 전면 차단하고 `crictl`/`nsenter`/Kubelet Checkpointing으로 아티팩트를 수집한 뒤, 시크릿 회전 후 패치된 파드로 교체합니다.
- **실전/시험 함정**: Deployment가 관리하는 파드를 바로 `kubectl delete pod` 치면 증거가 사라지고 3초 만에 똑같은 취약 파드가 재기동해 재침해를 당합니다.

### 1.52 `crictl` & `nsenter` Live Container Forensics
- **핵심 정의**: `docker` 데몬이 제거된 현대 CRI(`containerd`/`CRI-O`) 워커 노드에서 Distroless 등 셸 없는 컨테이너의 PID, 네트워크 소켓, 열린 파일을 검사하는 라이브 포렌식 기법입니다.
- **동작 원리**: `crictl inspect <id>`로 호스트 PID를 찾은 뒤 `/proc/<pid>/fd`, `/proc/<pid>/exe`, `nsenter -t <pid> -n ss -tulnp`로 런타임 침해 흔적을 비파괴 조회합니다.
- **실전/시험 함정**: 노드에 접속해 습관적으로 `docker ps`를 찾으면 실패하며, containerd 환경에서는 반드시 `crictl` (`crictl.yaml` 소켓 설정 확인)을 사용해야 합니다.

### 1.53 Kubelet Forensic Container Checkpointing API
- **핵심 정의**: Kubelet이 CRIU를 통해 실행 중인 침해 의심 컨테이너의 메모리(RAM), CPU 레지스터, 열린 파일, 파일시스템 변경분을 무중단으로 tar 스냅샷에 동결 저장하는 기능입니다.
- **동작 원리**: 워커 노드 Kubelet 포트(10250)의 `/checkpoint/<ns>/<pod>/<container>` POST API로 아카이브를 추출해 격리된 포렌식 샌드박스에서 파일리스 악성코드를 분석합니다.
- **실전/시험 함정**: 체크포인트 아카이브 안에는 복호화된 메모리 내 시크릿/토큰이 그대로 들어 있으므로 암호화된 격리 포렌식 볼륨에 보관해야 합니다.

### 1.54 Control Plane Persistence Hunting & Compromise Recovery
- **핵심 정의**: 침해 조사 시 단순 파드 외에 공격자가 심어둔 `MutatingWebhookConfiguration`, Rogue `DaemonSet`, `/etc/kubernetes/manifests/` Static Pod, `system:masters` 바인딩을 색출하고 키를 회전하는 절차입니다.
- **동작 원리**: 파드 재배포 후에도 모든 노출 Secret·DB 키·CI OIDC 설정을 교체하며, 만약 Control Plane `ca.key`가 유출된 것이 확인되면 클린 클러스터 재구축이 유일한 해법입니다.
- **실전/시험 함정**: 파드만 재배포하고 파드가 환경변수로 들고 있던 DB 비밀번호나 외부 API 키를 회전하지 않으면 공격자는 탈취한 키로 외부에서 계속 접속합니다.

---

## 제5장. 심화 CKS 보안 플래그 · 프로토콜 · 아키텍처 보충 (55~70)

### 1.55 Security Profiles Operator (SPO) & Seccomp Recording
- **핵심 정의**: 클러스터 내에서 Seccomp, AppArmor, SELinux 프로파일의 배포·동기화를 자동 관리하고, 워크로드 실행 중 실제 사용하는 syscall을 자동 녹화해 최소 권한 프로파일을 생성하는 Kubernetes SIG-Security 프로젝트입니다.
- **동작 원리**: `ProfileRecording` CR을 생성하면 eBPF/OCI 훅으로 스테이징 테스트 중 호출된 syscall만 추출해 `SeccompProfile` CR로 변환 후 모든 노드에 자동 배포합니다.
- **실전/시험 함정**: 녹화 기간 중 에러 처리나 드문 배치 경로가 실행되지 않으면 프로덕션에서 해당 정상 동작이 차단될 수 있으므로 충분한 통합 테스트 커버리지가 필수입니다.

### 1.56 `apiserver_audit_error_total` & API Security Metrics
- **핵심 정의**: 감사 로그 파이프라인 자체의 이벤트 드롭 여부와 API Server 인증 실패(`401`), RBAC 거부(`403`) 급증을 실시간 감시하는 Prometheus 보안 메트릭입니다.
- **동작 원리**: `/metrics` 엔드포인트를 스크래핑해 감사 로그 디스크 풀이나 Webhook 장애(`apiserver_audit_error_total > 0`)를 즉시 경보합니다.
- **실전/시험 함정**: `/metrics` 엔드포인트 자체도 클러스터 내부 메타데이터를 담고 있으므로 RBAC `nonResourceURLs: ["/metrics"]`로 모니터링 SA에만 허용해야 합니다.

### 1.57 `kubelet` Static Pod Manifest Tampering & FIM
- **핵심 정의**: Control Plane 노드 `/etc/kubernetes/manifests/` 디렉터리의 YAML 변경 시 Kubelet이 API Server 인증/인가를 우회해 즉시 파드를 띄우는 특성과 이에 대한 파일 무결성 감시(FIM)입니다.
- **동작 원리**: 공격자가 마스터 노드 디스크 쓰기 권한을 얻으면 manifests 폴더에 백도어 스태틱 파드를 심을 수 있으므로 `AIDE`/Falco FIM 및 엄격한 디렉터리 권한(`0700` `root:root`)이 필수입니다.
- **실전/시험 함정**: 백업 파일을 `/etc/kubernetes/manifests/kube-apiserver.yaml.bak`처럼 같은 폴더에 두면 Kubelet이 백업 파일도 파드로 띄우려다 충돌 에러를 냅니다! 백업은 반드시 `/tmp` 등 외부에 두세요.

### 1.58 `kubectl proxy` & `kubectl port-forward` 보안 위험
- **핵심 정의**: 로컬/배스천 호스트에서 API Server나 파드 내부 사설 포트로 터널을 열어주는 개발 편의 명령이지만, 오남용 시 인증·NetworkPolicy 경계를 우회하는 고위험 경로입니다.
- **동작 원리**: `kubectl port-forward`는 Kubelet SPDY/WebSocket 스트림을 통해 파드로 직접 연결되므로 일부 NetworkPolicy L3/L4 경계를 우회할 수 있으며, `kubectl proxy --address=0.0.0.0`는 인증 없는 API 터널을 외부에 열어버립니다.
- **실전/시험 함정**: 프로덕션 RBAC에서 `pods/portforward` `create` 권한을 일반 개발자·CI 계정에 부여하지 않도록 감사 로그(`RequestResponse`)와 RBAC에서 엄격히 통제해야 합니다.

### 1.59 KMS v2 Provider (`EncryptionConfiguration`)
- **핵심 정의**: etcd 정적 키(`aescbc` 로컬 파일) 대신 클라우드 KMS 또는 외부 HSM의 KEK(Key Encryption Key)와 자동 회전되는 로컬 DEK(Envelope Encryption)를 연동하는 K8s 1.29+ GA 암호화 프로바이더입니다.
- **동작 원리**: 로컬 `kube-apiserver.yaml` 옆 디스크에 평문 AES 키를 두는 `aescbc`의 한계를 극복하고, 마스터 노드 디스크가 탈취되어도 KMS 권한 없이는 etcd Secret 복호화를 불가능하게 만듭니다.
- **실전/시험 함정**: KMS gRPC 소켓(UNIX Domain Socket)을 제공하는 KMS 플러그인 데몬셋/소켓이 응답 불능이면 API Server가 Secret을 읽고 쓸 수 없으므로 고가용성 구성이 필수입니다.

### 1.60 Kubelet Server Certificate Rotation & TLS Bootstrap
- **핵심 정의**: 워커 노드 Kubelet이 API Server로부터 `logs`/`exec` 요청을 받을 때 제시하는 서버 TLS 인증서를 `certificates.k8s.io` CSR API로 자동 발급·갱신하고 신뢰성을 검증하는 체계입니다.
- **동작 원리**: `serverTLSBootstrap: true`와 `--kubelet-certificate-authority`를 결합해 Kubelet 자체 서명(Self-signed) 인증서 대신 클러스터 CA가 서명한 인증서만 신뢰하도록 강제합니다.
- **실전/시험 함정**: `kube-apiserver`에 `--kubelet-certificate-authority`가 빠져 있으면 마스터-워커 간 구간에서 가짜 Kubelet 중간자 공격(MITM)에 노출됩니다.

### 1.61 `seccomp` `SCMP_ACT_LOG` Audit Profiling
- **핵심 정의**: 프로덕션에 곧바로 `SCMP_ACT_ERRNO` 차단 프로파일을 적용해 장애를 내기 전에, 파드가 실제로 어떤 syscall을 쓰는지 커널 `syslog`/`auditd`에만 기록하는 Seccomp 감사 모드입니다.
- **동작 원리**: `defaultAction: SCMP_ACT_LOG`로 설정한 JSON을 `/var/lib/kubelet/seccomp/`에 두고 파드를 실행하면 `/var/log/syslog`에 호출된 syscall 번호가 기록됩니다.
- **실전/시험 함정**: CKS 실기에서 `audit.json` Seccomp 프로파일을 적용하라는 문제가 나올 때, `Localhost` 경로 지정 및 `SCMP_ACT_LOG`/`SCMP_ACT_ERRNO` 구분을 정확히 이해해야 합니다.

### 1.62 `ValidatingWebhookConfiguration` `caBundle` & `objectSelector`
- **핵심 정의**: API Server가 동적 어드미션 웹훅 서버와 HTTPS 통신 시 서버 인증서를 검증하기 위한 Base64 CA 인증서(`caBundle`)와, 불필요한 파드 가로채기를 줄이는 라벨 필터(`objectSelector`)입니다.
- **동작 원리**: `caBundle`이 누락되거나 만료되면 API Server가 웹훅 TLS 핸드셰이크를 거부하며, `failurePolicy: Fail` 설정 시 모든 해당 리소스 배포가 중단됩니다.
- **실전/시험 함정**: cert-manager `cert-manager.io/inject-ca-from` 등을 연동해 인증서 갱신 시 `caBundle`이 자동 주입되도록 관리해야 운영 중단이 발생하지 않습니다.

### 1.63 Container Image Layer Secrets Leakage
- **핵심 정의**: `Dockerfile`의 한 `RUN` 레이어에서 API 키나 `.npmrc`/SSH 개인키를 복사해 쓴 뒤 다음 `RUN rm -f` 레이어로 지웠더라도, OCI 이미지 히스토리의 이전 레이어에 평문 비밀이 영구 잔류하는 취약점입니다.
- **동작 원리**: 컨테이너 이미지는 UnionFS(OverlayFS) 불변 레이어 스택이므로 이전 레이어의 삭제는 화이트아웃(Whiteout) 파일만 만들 뿐 실제 바이트는 `docker save`나 `trivy` 시크릿 스캔으로 복구됩니다.
- **실전/시험 함정**: 빌드 시 자격증명이 꼭 필요할 때는 Multi-stage 분리 또는 BuildKit의 `--mount=type=secret,id=mysecret` 마운트를 써야 어떤 레이어에도 시크릿이 남지 않습니다.

### 1.64 `kube-scheduler` / `kube-controller-manager` Hardening
- **핵심 정의**: Control Plane 보조 컴포넌트인 스케줄러와 컨트롤러 매니저의 메트릭·디버그 바인딩을 루프백(`127.0.0.1`)으로 제한하고 `--profiling=false`와 `--use-service-account-credentials=true`를 강제하는 설정입니다.
- **동작 원리**: `--use-service-account-credentials=true`를 켜면 컨트롤러 매니저가 각 내장 컨트롤러(Replication, Endpoint, Node 등)마다 단일 슈퍼계정 대신 분리된 최소 권한 ServiceAccount로 동작합니다.
- **실전/시험 함정**: CIS Benchmark Master 점검 시 `--bind-address=127.0.0.1`과 `--profiling=false` 누락이 자주 보고됩니다.

### 1.65 `imagePullSecrets` vs Node IAM Registry Auth
- **핵심 정의**: 프라이빗 레지스트리에서 이미지를 당겨올 때 네임스페이스 내 `kubernetes.io/dockerconfigjson` Secret을 쓰는 방식과, 클라우드 Kubelet Credential Provider로 단기 IAM 토큰을 쓰는 방식입니다.
- **동작 원리**: ServiceAccount `imagePullSecrets`에 등록하면 해당 SA를 쓰는 모든 파드가 자동으로 레지스트리 인증을 수행하며, 클라우드에서는 영구 정적 비밀번호 저장을 없앨 수 있습니다.
- **실전/시험 함정**: 프라이빗 레지스트리 인증 정보(`dockerconfigjson`)를 `default` ServiceAccount에 걸어두면 동일 네임스페이스 내 비인가 파드도 이미지를 풀링할 수 있습니다.

### 1.66 `Kyverno` `generate` Rule (Zero-Touch Namespace Security)
- **핵심 정의**: 관리자가 새 네임스페이스를 생성하는 순간 `Default-Deny NetworkPolicy`, `ResourceQuota`, `LimitRange`를 클러스터가 자동으로 복제·생성해 보안 누락을 0으로 만드는 자동화 정책입니다.
- **동작 원리**: 클러스터 수준 정책 엔진(Kyverno)이 `Namespace` `CREATE` 이벤트를 감지해 `synchronize: true` 모드로 템플릿 리소스를 자동 생성·유지합니다.
- **실전/시험 함정**: 수동 위키 체크리스트로 "새 네임스페이스 만들 때 NetworkPolicy도 함께 apply하세요"라고 안내하면 반드시 휴먼 에러로 무방비 네임스페이스가 생깁니다.

### 1.67 `Falcosidekick` & `Falco Talon` (SOAR for Kubernetes)
- **핵심 정의**: Falco 탐지 경보를 Slack·Prometheus·SIEM 등 50여 개 채널로 팬아웃하는 **Falcosidekick**과, 경보 수신 즉시 파드 격리·종료·체크포인트 등 K8s 대응 액션을 실행하는 **Falco Talon**입니다.
- **동작 원리**: Falco 본체는 읽기 전용 커널 감시에만 집중해 최소 권한을 유지하고, 실제 K8s API 쓰기 대응 권한은 전용 규칙을 가진 Talon이 분리 담당(직무 분리)합니다.
- **실전/시험 함정**: 탐지 경보만 띄우고 자동 격리가 없으면 공격 스크립트가 수 초 내에 lateral movement를 끝내므로 고확신 규칙에 `label` 격리 액션을 연결하는 것이 정석입니다.

### 1.68 `CertificateSigningRequest` (CSR) & Short-lived Client Certs
- **핵심 정의**: 신규 사용자나 Kubelet 노드가 클러스터 CA 서명 클라이언트 인증서를 발급받기 위해 제출하고 관리자가 `kubectl certificate approve`로 승인하는 내장 PKI 워크플로우입니다.
- **동작 원리**: `expirationSeconds`(예: 86400초 = 24시간)를 짧게 지정해 단기 인증서를 발급할 수 있으며, `O=<group>`(특히 `system:masters`) 지정 여부를 승인 전 엄격히 검증해야 합니다.
- **실전/시험 함정**: 누군가 `CN=hacker, O=system:masters`로 CSR을 올렸을 때 내용을 확인하지 않고 `kubectl certificate approve`하면 즉시 RBAC을 우회하는 최고 관리자 권한을 내주게 됩니다.

### 1.69 `Kubernetes` `4C` Security Model (Cloud · Cluster · Container · Code)
- **핵심 정의**: 클라우드 인프라(Cloud), 제어 평면·네트워크(Cluster), 런타임 샌드박스·시크릿(Container), 애플리케이션·공급망(Code)으로 구성된 쿠버네티스 공식 심층 방어 4계층 모델입니다.
- **동작 원리**: 어느 한 계층(예: Code CVE)이 뚫리더라도 다음 계층(Container Distroless/ReadOnlyRootFS → Cluster NetworkPolicy/RBAC → Cloud 메타데이터 차단)이 연쇄 장악을 저지합니다.
- **실전/시험 함정**: 외부 방화벽(Cloud 계층) 하나만 믿고 내부 파드 `NetworkPolicy`나 `PSA Restricted`를 비워두면 내부 침해 시 클러스터 전체가 무방비로 노출됩니다.

### 1.70 `VEX` (Vulnerability Exploitability eXchange)
- **핵심 정의**: SBOM이나 CVE 스캐너가 보고한 취약점 중 해당 애플리케이션에서 실제로 호출·악용 가능한지 여부(`affected`, `not_affected`, `fixed`, `under_investigation`)를 기계 판독 형태로 전달하는 보안 표준입니다.
- **동작 원리**: OpenVEX / CycloneDX VEX 문서를 Trivy/Grype 스캐너에 함께 전달해 실제 실행 경로와 무관한 False Positive CVE 알람 피로(Alert Fatigue)를 제거합니다.
- **실전/시험 함정**: 수천 개의 `not_affected` OS 패키지 CVE를 일일이 무시하다 진짜 치명적 취약점을 놓치지 않도록 SBOM + VEX 통합 파이프라인으로 우선순위를 정제해야 합니다.
