# Domain 1: Cluster Setup & Cluster Hardening (30%)

> **CKS Domain 1**은 CNCF 공식 커리큘럼의 **Cluster Setup (15%)**과 **Cluster Hardening (15%)**을 통합한 영역입니다. 클러스터 구축 직후 외부와 내부를 가르는 **네트워크 세그멘테이션(NetworkPolicy/Cilium/Ingress TLS)**, 컨트롤 플레인(`kube-apiserver`, `etcd`, `kubelet`) 및 **CIS Kubernetes Benchmark(`kube-bench`)** 하드닝, **RBAC/ServiceAccount 최소 권한**, 그리고 **Admission Controller(`ValidatingAdmissionPolicy`/OPA/Kyverno)** 설계까지 실전 매니페스트 중심으로 마스터합니다.

<figure class="textbook-figure">
  <img src="images/01_cks_4c_cluster_hardening.svg" alt="CKS Defense-in-Depth: Cluster, System & Microservice Hardening" />
  <figcaption><strong>[그림 1]</strong> CKS 클러스터 셋업 & 제어 평면 하드닝 — NetworkPolicy, API Server/etcd/Kubelet 플래그, RBAC 및 Admission 계층 방어</figcaption>
</figure>

---

## 1. 네트워크 세그멘테이션 · 메타데이터 방어 · Ingress TLS

기본 설정의 Kubernetes 클러스터는 **Flat Network** 모델을 따릅니다. 즉, 별도의 `NetworkPolicy`가 없으면 모든 네임스페이스의 모든 파드가 서로의 모든 포트로 무제한 통신할 수 있고, 클라우드 노드의 메타데이터 IP(`169.254.169.254`)에도 접근할 수 있습니다.

### 1.1 Default-Deny NetworkPolicy & CoreDNS(53) 예외 설계

CKS 실무 및 시험의 첫 번째 규칙은 **"일단 모든 Ingress/Egress를 전면 차단(Default-Deny)한 뒤, 필요한 트래픽만 최소 화이트리스트로 연다"**는 것입니다.

```yaml
# [Lab 1.1] 네임스페이스 전체 Default-Deny + CoreDNS(53) & 특정 앱 간 통신만 허용
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: prod-payments
spec:
  podSelector: {}   # 빈 셀렉터 = 해당 네임스페이스의 모든 파드에 적용
  policyTypes:
    - Ingress
    - Egress
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-api-egress-dns-and-db
  namespace: prod-payments
spec:
  podSelector:
    matchLabels:
      app: payment-api
  policyTypes:
    - Egress
  egress:
    # 1. CoreDNS(kube-system) DNS 해석 허용 (UDP/TCP 53 누락 시 서비스 이름 해석 불가!)
    - to:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: kube-system
          podSelector:
            matchLabels:
              k8s-app: kube-dns
      ports:
        - protocol: UDP
          port: 53
        - protocol: TCP
          port: 53
    # 2. 같은 네임스페이스 내 PostgreSQL DB(5432)만 허용
    - to:
        - podSelector:
            matchLabels:
              app: payment-db
      ports:
        - protocol: TCP
          port: 5432
```

* **YAML 문법 치명적 함정 (`to` 배열의 AND vs OR)**:
  - `to:` 아래 **`-` (하이픈) 1개 안에 `namespaceSelector`와 `podSelector`가 나란히 있으면 AND 조건**("kube-system 네임스페이스 내의 kube-dns 파드")입니다.
  - 반면 각각 별도의 `-` 하이픈 항목으로 분리하면 **OR 조건**("kube-system의 모든 파드 OR 현재 네임스페이스의 kube-dns 파드")이 되어 의도치 않게 `kube-system` 전체를 열어버리는 심각한 보안 버그가 발생합니다!

### 1.2 Cloud Metadata API (`169.254.169.254/32`) SSRF 봉쇄 & Cilium L7 정책

웹 파드에 SSRF(Server-Side Request Forgery) 취약점이 존재하면 공격자는 파드 내부에서 `http://169.254.169.254/latest/meta-data/iam/security-credentials/` (AWS IMDSv1) 또는 GCP/Azure 메타데이터 엔드포인트를 호출해 **워커 노드 자체의 클라우드 IAM 자격증명**을 탈취합니다.

```yaml
# [Lab 1.2] 인터넷 Egress 허용하되 클라우드 메타데이터 & 사설망(RFC1918) 횡적 이동 차단
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: deny-metadata-and-private-cidr
  namespace: prod-web
spec:
  podSelector:
    matchLabels:
      role: public-frontend
  policyTypes:
    - Egress
  egress:
    - to:
        - ipBlock:
            cidr: 0.0.0.0/0
            except:
              - 169.254.169.254/32   # 클라우드 메타데이터 API 원천 차단
              - 10.0.0.0/8           # 클러스터/VPC 내부 사설 대역 스캔 차단
              - 172.16.0.0/12
              - 192.168.0.0/16
      ports:
        - protocol: TCP
          port: 443
```

* **표준 `NetworkPolicy`의 한계와 `CiliumNetworkPolicy` (eBPF)**:
  - K8s 기본 `NetworkPolicy`는 **L3/L4(IP/CIDR/포트)**만 통제할 수 있어, HTTP 경로(`GET /api/v1/public`만 허용, `DELETE /*` 거부)나 도메인(`toFQDNs: api.stripe.com`) 필터링이 불가능합니다.
  - 또한 CNI 플러그인(예: 기본 `Flannel`) 자체가 NetworkPolicy를 지원하지 않으면 매니페스트를 적용해도 **아무 일도 일어나지 않고(No-op)** 트래픽이 그대로 통과합니다! 프로덕션에서는 반드시 **Cilium(eBPF)**이나 **Calico**처럼 NetworkPolicy를 강제하는 CNI를 사용해야 합니다.

### 1.3 Ingress TLS Termination · Gateway API & Dashboard 제거

```bash
# [Lab 1.3] TLS Secret 생성 및 Ingress 강제 HTTPS 구성 검증
kubectl -n prod-web create secret tls web-tls-cert \
  --cert=/etc/certs/tls.crt \
  --key=/etc/certs/tls.key
```

* **Ingress TLS 핵심 포인트**:
  - `Secret` 타입은 반드시 `kubernetes.io/tls`여야 하며 키 이름은 정확히 `tls.crt`, `tls.key`여야 합니다.
  - `spec.tls[].hosts`와 `spec.rules[].host`의 도메인이 정확히 일치해야 SNI 인증서 매칭이 작동합니다.
  - 평문 HTTP 요청을 막기 위해 NGINX Ingress의 `nginx.ingress.kubernetes.io/ssl-redirect: "true"`(기본 true)와 최신 **Gateway API(`HTTPRoute` Redirect + `Gateway` `TLS Terminate`)**를 결합하며, 고보안 백엔드 구간은 `backend-protocol: "HTTPS"`로 End-to-End 재암호화를 구성합니다.
* **Control Plane 노출 & Dashboard 제거**:
  - `kubernetes-dashboard`가 불필요하게 설치되어 있거나 `cluster-admin` ServiceAccount가 바인딩되어 있다면 즉시 `kubectl delete`로 제거하고, API Server(6443), etcd(2379/2380), Kubelet(10250)은 신뢰된 관리망과 클러스터 내부 노드 IP로만 방화벽 격리합니다.

---

## 2. Control Plane · etcd · Kubelet 하드닝 & CIS `kube-bench`

### 2.1 `kube-apiserver` 핵심 보안 플래그 (`/etc/kubernetes/manifests/kube-apiserver.yaml`)

API Server는 클러스터의 유일한 출입문입니다. CKS 실기에서는 아래 플래그 중 취약한 값을 찾아 교정하는 문제가 핵심입니다:

| 보안 항목 | 취약한 설정 (즉시 교정 대상) | CKS 보안 하드닝 표준 설정 |
| :--- | :--- | :--- |
| **익명 인증 차단** | `--anonymous-auth=true` | **`--anonymous-auth=false`** (인증 없는 요청 무조건 401 거부) |
| **인가 모드** | `--authorization-mode=AlwaysAllow` 또는 `ABAC` | **`--authorization-mode=Node,RBAC`** |
| **Admission Plugins** | `NodeRestriction` 누락 또는 `AlwaysAdmit` | **`--enable-admission-plugins=NodeRestriction,...`** (Kubelet의 타 노드/보안라벨 변조 차단) |
| **Kubelet 통신 검증** | `--kubelet-certificate-authority` 누락 | **`--kubelet-certificate-authority=/etc/kubernetes/pki/ca.crt`** + `--kubelet-client-certificate`/`key` (API Server가 가짜 Kubelet에 속지 않도록 검증) |
| **프로파일링 비활성화** | `--profiling=true` (기본값) | **`--profiling=false`** (메모리/CPU 프로파일링 공격 표면 및 DoS 제거) |
| **etcd 암호화 연결** | 평문 HTTP | **`--etcd-cafile` + `--etcd-certfile` + `--etcd-keyfile`** (mTLS 필수) |

### 2.2 `etcd` Encryption at Rest (`EncryptionConfiguration` + 재암호화!)

Kubernetes `Secret`은 기본적으로 etcd 내부에 암호화 없이 **단순 Base64 인코딩(사실상 평문!)**으로 저장됩니다. etcd 스냅샷이나 디스크가 유출되어도 안전하려면 `EncryptionConfiguration`을 적용해야 합니다.

```yaml
# [Lab 1.4] /etc/kubernetes/enc/enc.yaml (kube-apiserver --encryption-provider-config)
apiVersion: apiserver.config.k8s.io/v1
kind: EncryptionConfiguration
resources:
  - resources:
      - secrets
      - configmaps   # 필요 시 민감 ConfigMap 포함 가능
    providers:
      # 중요: 첫 번째 프로바이더가 모든 새 쓰기 암호화에 사용됨!
      - aescbc:
          keys:
            - name: key1
              secret: c2VjcmV0LWtleS1mb3ItYWVzY2JjLTI1NmJpdC0xMjM=  # head -c 32 /dev/urandom | base64
      # 주의: identity: {} (평문)는 기존 미암호화 Secret 읽기 호환용으로만 최하단에 둠!
      - identity: {}
```

```bash
# 1. kube-apiserver.yaml에 플래그 + hostPath volumeMount 추가 후 API Server 재기동 확인
# --encryption-provider-config=/etc/kubernetes/enc/enc.yaml

# 2. [필수 단계!] 기존에 이미 생성되어 있던 Secret들은 아직 평문 상태이므로 재암호화(Rewrite) 필수!
kubectl get secrets --all-namespaces -o json | kubectl replace -f -

# 3. etcdctl로 실제 etcd 내부 값이 암호화 헤더(k8s:enc:aescbc:v1:key1)로 저장됐는지 검증
ETCDCTL_API=3 etcdctl \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  get /registry/secrets/default/my-secret | hexdump -C
```

> **🎯 실전/시험 함정**: `providers:` 목록 맨 위에 `identity: {}`를 두고 아래에 `aescbc:`를 두면 **새로 만드는 모든 Secret이 평문으로 저장**됩니다! 또한 `kube-apiserver` 설정만 바꾸고 `kubectl get secrets -A -o json | kubectl replace -f -`를 실행하지 않으면 기존 Secret은 계속 평문으로 남아 CIS 감사에서 탈락합니다. (대규모 클러스터에서 외부 HSM/클라우드 키 회전이 필요할 땐 `kms` v2 프로바이더를 사용합니다.)

### 2.3 Kubelet 보안 하드닝 (`/var/lib/kubelet/config.yaml`)

워커 노드마다 동작하는 Kubelet(10250 포트)이 무인증(`--anonymous-auth=true`)이거나 `AlwaysAllow` 모드이면, 10250 포트에 접근 가능한 누구든 파드 내부에서 명령을 실행(`exec`)하고 노드를 장악할 수 있습니다.

```yaml
# [Lab 1.5] /var/lib/kubelet/config.yaml 핵심 보안 설정
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration
authentication:
  anonymous:
    enabled: false          # 익명 10250 접속 차단
  webhook:
    enabled: true           # TokenReview API로 토큰 검증
  x509:
    clientCAFile: /etc/kubernetes/pki/ca.crt
authorization:
  mode: Webhook             # AlwaysAllow 절대 금지! SubjectAccessReview로 API Server 위임
readOnlyPort: 0             # 10255 무인증 읽기 포트 완전 비활성화
protectKernelDefaults: true # 커널 sysctl 값이 기본값과 다르면 Kubelet 시작 거부(선택)
```

수정 후 반드시 `systemctl daemon-reload && systemctl restart kubelet` 및 `systemctl status kubelet`으로 정상 복귀를 확인합니다.

### 2.4 CIS Benchmark (`kube-bench`) 진단 및 PKI/파일 권한 교정

```bash
# Control Plane 및 Worker Node CIS Benchmark 점검 실행
kube-bench run --targets master,etcd,policies
kube-bench run --targets node

# 대표 FAIL 항목: etcd mTLS & 파일 권한(0600) 교정
# /etc/kubernetes/manifests/etcd.yaml 확인:
#   --client-cert-auth=true
#   --peer-client-cert-auth=true
chmod 600 /etc/kubernetes/admin.conf /etc/kubernetes/pki/*.key
chown root:root /etc/kubernetes/admin.conf
```

---

## 3. RBAC 최소 권한 · ServiceAccount 격리 · 클러스터 업그레이드

### 3.1 RBAC 위험 권한 식별 (`escalate` · `bind` · `impersonate` · `pods/exec`)

RBAC 감사 시 다음 4가지 권한은 사실상 `cluster-admin` 탈취 또는 침해 도약(Privilege Escalation) 수단입니다:
1. **`secrets` `get`/`list`/`watch` (특히 ClusterRole)**: 클러스터 전체의 DB 패스워드와 타 네임스페이스 SA 토큰 탈취 가능.
2. **`pods/exec` (`create`) 또는 `pods/attach`**: 실행 중인 임의의 파드 내부에 셸을 열어 메모리·파일시스템 장악.
3. **`escalate` / `bind`**: 본인이 가진 권한보다 높은 `Role`/`ClusterRole`을 만들거나(`escalate`) 바인딩(`bind`)할 수 있게 허용하는 위험 동사.
4. **`impersonate`**: 다른 사용자나 `system:masters` 그룹으로 신원을 사칭해 API 요청 실행 가능.

```yaml
# [Lab 1.6] 최소 권한 RBAC: 특정 Secret 이름 1개만 읽기 허용(resourceNames 활용)
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  namespace: prod-api
  name: read-db-secret-only
rules:
  - apiGroups: [""]
    resources: ["secrets"]
    resourceNames: ["orders-db-creds"]   # 네임스페이스 내 타 Secret 열람 원천 차단!
    verbs: ["get"]                       # list/watch 제거 (list는 resourceNames 필터 불가 주의!)
```

> **🎯 실전/시험 함정**: `resourceNames` 필터가 적용된 Role에 `verbs: ["get", "list"]`를 넣으면 **`list`는 특정 이름을 지정해도 동작하거나 오해를 부르는 비최소 권한**이므로 오직 `["get"]`만 허용해야 합니다.

### 3.2 ServiceAccount 토큰 자동 마운트 차단 (`automountServiceAccountToken: false`)

Kubernetes API를 호출하지 않는 일반 웹·배치 파드는 `/var/run/secrets/kubernetes.io/serviceaccount/token`이 전혀 필요 없습니다. 만약 웹 파드에 파일 읽기(LFI) 취약점이 있다면 공격자가 이 토큰을 훔쳐 K8s API를 호출할 수 있습니다.

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: web-frontend-sa
  namespace: prod-web
automountServiceAccountToken: false   # SA 수준에서 기본 차단
---
apiVersion: v1
kind: Pod
metadata:
  name: web-frontend
  namespace: prod-web
spec:
  serviceAccountName: web-frontend-sa
  automountServiceAccountToken: false # Pod 수준에서도 명시 차단 (가장 안전)
  containers:
    - name: nginx
      image: nginx:1.27-alpine
```

### 3.3 `kubeadm` 무중단 보안 업그레이드 (CVE 패치 & Version Skew)

Kubernetes 마이너 버전 업그레이드(예: `1.30.x → 1.31.y`)는 **1개 마이너 버전씩 순차 업그레이드**만 지원하며(1.29→1.31 직행 금지), **Control Plane 먼저 → Worker Node 순차** 진행이 철칙입니다:
1. Control Plane 1번 노드: `apt-mark unhold kubeadm && apt-get update && apt-get install -y kubeadm=1.31.x-*` → `kubeadm upgrade plan` → `kubeadm upgrade apply v1.31.x` → `kubectl drain <cp-node> --ignore-daemonsets` → `kubelet`/`kubectl` 업그레이드 → `systemctl restart kubelet` → `kubectl uncordon <cp-node>`.
2. 각 Worker Node: Control Plane에서 `kubectl drain <worker> --ignore-daemonsets --delete-emptydir-data` → Worker에서 `kubeadm` 업그레이드 → `kubeadm upgrade node` → `kubelet`/`kubectl` 업그레이드 → `systemctl restart kubelet` → `kubectl uncordon <worker>`.

### 3.4 OIDC 중앙 인증 vs 정적 X.509 `kubeconfig`

정적 X.509 클라이언트 인증서(`client-certificate-data`)로 발급된 `kubeconfig`는 Kubernetes에 별도 CRL 폐기 메커니즘이 없어 **퇴사자 발생 시 인증서 만료일(보통 1년)까지 클러스터 접속을 막기 어렵습니다**. 따라서 운영 환경에서는 `--oidc-issuer-url`, `--oidc-client-id`, `--oidc-username-claim`을 설정해 기업 IdP(Entra ID/Okta)에서 발급한 **단기 JWT 토큰(1시간)**으로 인증하고, API Server 엔드포인트는 Private VNet/Bastion 내부로만 격리합니다.

---

## 4. Admission Control: `ValidatingAdmissionPolicy` (CEL) · OPA Gatekeeper · Kyverno

RBAC은 "누가 Pod를 만들 수 있는가"만 검증할 뿐, "만들려는 Pod YAML 안에 `privileged: true`나 `:latest` 태그가 들어있는가"는 검사하지 못합니다. 이를 통제하는 마지막 관문이 **Admission Controller**입니다.

### 4.1 API 요청 처리 파이프라인 순서 (반드시 암기!)

```
HTTPS Request → Authentication → Authorization (RBAC)
  → Mutating Admission (사이드카/라벨 자동 변조)
  → Object Schema Validation
  → Validating Admission (ValidatingAdmissionPolicy / OPA / Kyverno / ImagePolicyWebhook)
  → etcd Persist (암호화 후 저장)
```

### 4.2 3대 정책 엔진 비교 및 CEL `ValidatingAdmissionPolicy` 실습

| 정책 엔진 | 실행 위치 | 언어 | 지원 기능 | CKS 선택 기준 |
| :--- | :--- | :--- | :--- | :--- |
| **ValidatingAdmissionPolicy** | **API Server 인프로세스** (외부 파드 불필요) | **CEL** (Common Expression Language) | Validate + PolicyBinding | K8s 1.30+ GA: **외부 Webhook 장애/지연 0**, 경량·고속 표준 검증 |
| **Kyverno** | 클러스터 내 Webhook 파드 | **K8s YAML** (Rego 학습 불필요) | **Validate · Mutate · Generate** (새 NS마다 NetworkPolicy 자동 생성!) | YAML 친화적 조직, 리소스 자동 생성(Generate)·이미지 서명 검증 |
| **OPA Gatekeeper** | 클러스터 내 Webhook 파드 | **Rego** (`ConstraintTemplate` + `Constraint`) | Validate · Mutate (제한적) | Terraform/CI-CD와 전사 **Rego 정책 코드 통합** 시 |

```yaml
# [Lab 1.7] K8s 네이티브 CEL ValidatingAdmissionPolicy (:latest 태그 및 hostNetwork 차단)
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata:
  name: deny-latest-and-hostnetwork
spec:
  failurePolicy: Fail
  matchConstraints:
    resourceRules:
      - apiGroups: [""]
        apiVersions: ["v1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["pods"]
  validations:
    - expression: "!has(object.spec.hostNetwork) || object.spec.hostNetwork == false"
      message: "hostNetwork: true is strictly prohibited by security policy."
    - expression: "object.spec.containers.all(c, !c.image.endsWith(':latest') && c.image.contains(':'))"
      message: "All containers must specify an immutable image tag or digest (no :latest)."
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata:
  name: enforce-prod-namespaces
spec:
  policyName: deny-latest-and-hostnetwork
  validationActions: ["Deny", "Audit"]
  matchResources:
    namespaceSelector:
      matchLabels:
        env: production
```

> **🎯 실전/시험 함정**: 커스텀 `ValidatingWebhookConfiguration`이나 OPA/Kyverno에 `failurePolicy: Fail`을 걸면서 `namespaceSelector`로 `kube-system`을 제외하지 않으면, 정책 컨트롤러 파드가 재시작될 때 **자기 자신의 파드 생성 요청까지 Webhook 타임아웃으로 거부당하는 클러스터 전체 데드락**이 발생합니다!

---

## 5. Domain 1 실전 시험 함정 Top 5 요약

1. **NetworkPolicy `to:` 블록에서 `namespaceSelector`와 `podSelector`를 별도 `-` 하이픈으로 분리함** → AND가 아니라 OR이 되어 해당 네임스페이스 전체가 열립니다! 반드시 같은 `-` 항목 아래에 묶으세요.
2. **Egress Default-Deny만 만들고 `kube-system` UDP/TCP 53번 허용을 빼먹음** → 서비스 이름으로 통신하는 모든 파드가 DNS 장애를 일으킵니다.
3. **`EncryptionConfiguration`에서 `identity: {}`를 맨 위에 적거나 기존 Secret을 재암호화하지 않음** → 새 Secret이 평문 저장되거나 기존 Secret이 평문으로 잔류합니다.
4. **Kubelet 설정 변경 시 `authorization.mode: Webhook`과 `readOnlyPort: 0` 누락 또는 `kubelet` 재시작 생략** → 10250/10255 포트가 무인증 상태로 남습니다.
5. **Admission Webhook에 `kube-system` 제외 없이 `failurePolicy: Fail`을 걸어 시스템 복구 파드까지 차단함** → 반드시 `namespaceSelector` 예외와 `timeoutSeconds`를 설정해야 합니다.

---

## 6. 공식 문서 레퍼런스
- [Kubernetes Network Policies & Cloud Metadata Protection](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Encrypting Confidential Data at Rest (EncryptionConfiguration)](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/)
- [CIS Kubernetes Benchmark & kube-bench](https://github.com/aquasecurity/kube-bench)
- [Kubernetes ValidatingAdmissionPolicy (CEL)](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/)
