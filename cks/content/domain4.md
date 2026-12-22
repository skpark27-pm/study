# Domain 4: Monitoring, Logging, and Runtime Security (20%)

> **CKS Domain 4**는 앞선 3개 도메인의 예방적 통제(Prevention)를 뚫고 들어온 공격자나 제로데이 RCE 취약점을 **실시간으로 탐지·차단(Detection & Response)하고 포렌식 증거를 보전**하는 영역입니다. **Kubernetes Audit Policy**, **Falco / Cilium Tetragon (eBPF)**, **Cilium Hubble**, **컨테이너 런타임 불변성(`readOnlyRootFilesystem`)**, 그리고 **`crictl`/`nsenter`/Checkpointing 기반 침해 대응**을 실무 수준으로 마스터합니다.

<figure class="textbook-figure">
  <img src="images/02_cks_supply_chain_runtime.svg" alt="CKS Supply Chain Security & Runtime Threat Detection Pipeline" />
  <figcaption><strong>[그림 2]</strong> CKS 런타임 보안 및 감사 아키텍처 — K8s Audit Policy 4단계 · Falco eBPF · Tetragon SIGKILL 차단 · 포렌식 격리</figcaption>
</figure>

---

## 1. Kubernetes Audit Logging · 정책 설계 · SIEM 오프로딩

Kubernetes Audit Log는 클러스터 API Server에 들어오는 모든 요청에 대해 **"누가(Who), 언제(When), 어디서(SourceIP), 무엇을(Verb/Resource), 어떤 결과로(Status Code) 수행했는가"**를 JSON으로 기록하는 클러스터 블랙박스입니다.

### 1.1 Audit Policy 4대 Level & 4대 Stage 완벽 해부

| Audit Level | 기록 범위 | 비용 / 보안 트레이드오프 | 최적 적용 대상 (CKS 정석) |
| :--- | :--- | :--- | :--- |
| **`None`** | 기록하지 않음 | 로그 0 (API Server 부하 없음) | 노이즈성 헬스체크(`/healthz`, `/readyz`, `/metrics`), `kube-proxy` watch |
| **`Metadata`** | 요청 메타데이터만 (사용자, 시각, 리소스명, 동사, 상태코드 — **본문 페이로드 제외**) | 중간 용량 · **비밀 평문 보호** | **`secrets`, `configmaps`, `tokenreviews`** (절대 Request/Response 찍지 말 것!) |
| **`Request`** | Metadata + **요청 바디(Request Body)** 포함 (응답 바디 제외) | 높음 | 일반 Deployment/Pod/Service 변경 (`create`/`update`/`delete`) 추적 |
| **`RequestResponse`** | Metadata + **요청 바디 + 응답 바디** 전체 기록 | 최고 디스크/성능 부하 | 고위험 권한·실행 변경 (`pods/exec`, `roles`, `clusterrolebindings`, `validatingwebhookconfigurations`) |

* **4대 Audit Stage (`omitStages`)**:
  - `RequestReceived` (수신 직후) → `ResponseStarted` (응답 헤더 전송 — `exec`/`watch` 장기 스트림 시작 포착) → `ResponseComplete` (응답 완료) → `Panic`.
  - 실전에서는 중복 로그를 절반으로 줄이기 위해 최상단에 **`omitStages: ["RequestReceived"]`**를 반드시 선언합니다.

### 1.2 CKS 실전 `audit-policy.yaml` & `kube-apiserver` 설정 랩

```yaml
# [Lab 4.1] /etc/kubernetes/audit/audit-policy.yaml (First-Match Wins 순서 엄수!)
apiVersion: audit.k8s.io/v1
kind: Policy
omitStages:
  - "RequestReceived"
rules:
  # 1. 가장 구체적인 노이즈 제외 규칙(None)을 최상단에 배치
  - level: None
    users: ["system:kube-proxy"]
    verbs: ["watch"]
    resources:
      - group: ""
        resources: ["endpoints", "services"]
  - level: None
    nonResourceURLs:
      - "/healthz*"
      - "/readyz*"
      - "/livez*"
      - "/version"

  # 2. 민감 페이로드(Secret 평문 등) 유출 방지를 위해 반드시 Metadata만 기록!
  - level: Metadata
    resources:
      - group: ""
        resources: ["secrets", "configmaps"]
      - group: "authentication.k8s.io"
        resources: ["tokenreviews"]

  # 3. 고위험 권한 변경 및 파드 원격 실행(pods/exec)은 전체 RequestResponse 감사
  - level: RequestResponse
    resources:
      - group: ""
        resources: ["pods/exec", "pods/attach", "pods/portforward"]
      - group: "rbac.authorization.k8s.io"
        resources: ["roles", "rolebindings", "clusterroles", "clusterrolebindings"]

  # 4. 그 외 일반 리소스 변경은 Request, 나머지 읽기 요청은 Metadata (Catch-all 최하단)
  - level: Request
    verbs: ["create", "update", "patch", "delete", "deletecollection"]
  - level: Metadata
```

```yaml
# [Lab 4.2] /etc/kubernetes/manifests/kube-apiserver.yaml 플래그 및 볼륨 마운트
    - --audit-policy-file=/etc/kubernetes/audit/audit-policy.yaml
    - --audit-log-path=/var/log/kubernetes/audit/audit.log
    - --audit-log-maxage=30      # 최대 보관 일수
    - --audit-log-maxbackup=10   # 보관 로테이션 파일 수
    - --audit-log-maxsize=100    # 파일당 최대 크기(MB)
    # 원격 SIEM Webhook 오프로딩 시:
    # - --audit-webhook-config-file=/etc/kubernetes/audit/webhook-kubeconfig.yaml
    # - --audit-webhook-mode=batch  # 비동기 버퍼링으로 SIEM 장애 시 API Server 마비 방지!
...
    volumeMounts:
      - mountPath: /etc/kubernetes/audit
        name: audit-config
        readOnly: true
      - mountPath: /var/log/kubernetes/audit
        name: audit-logs
        readOnly: false
  volumes:
    - name: audit-config
      hostPath:
        path: /etc/kubernetes/audit
        type: DirectoryOrCreate
    - name: audit-logs
      hostPath:
        path: /var/log/kubernetes/audit
        type: DirectoryOrCreate
```

> **🎯 실전/시험 함정**:
> 1. **First Match Wins**: 만약 Catch-all 규칙(`- level: Metadata` 또는 `RequestResponse`)을 `audit-policy.yaml` 맨 위에 두면 아래의 `None`이나 `secrets: Metadata` 규칙은 평생 실행되지 않습니다!
> 2. **Audit Log 자체의 누락 감시**: Prometheus에서 `apiserver_audit_error_total` 및 `apiserver_audit_event_total` 메트릭을 감시해 디스크 가득 참이나 SIEM Webhook 실패로 감사 이벤트가 드롭되는 현상을 즉시 경보해야 합니다.

```bash
# [Lab 4.3] jq를 이용한 Audit Log 초고속 침해 포렌식 쿼리
# 1) pods/exec 또는 portforward 실행 이력 전수 조회
jq 'select(.objectRef.subresource == "exec" or .objectRef.subresource == "portforward") | {time: .requestReceivedTimestamp, user: .user.username, ns: .objectRef.namespace, pod: .objectRef.name, ip: .sourceIPs}' /var/log/kubernetes/audit/audit.log

# 2) 403 Forbidden(권한 열거 스캔) 또는 anonymous 요청 탐지
jq 'select(.responseStatus.code == 403 or .user.username == "system:anonymous") | {user: .user.username, verb: .verb, uri: .requestURI, code: .responseStatus.code}' /var/log/kubernetes/audit/audit.log
```

---

## 2. eBPF 런타임 위협 탐지 & 커널 차단 (`Falco` · `Tetragon` · `Hubble`)

정적 CVE 스캔과 Admission 통제를 모두 통과한 정상 컨테이너라도, 애플리케이션 코드의 제로데이 취약점(예: Spring4Shell, SSRF RCE)이 뚫리면 런타임에서 공격자가 **셸 실행, `/etc/shadow` 읽기, 암호화폐 채굴기 다운로드, C2 서버 아웃바운드 연결**을 시도합니다. 이를 실시간 포착하는 것이 **eBPF 커널 시스템콜 모니터링**입니다.

### 2.1 Falco 아키텍처 & `falco_rules.local.yaml` 실전 작성

* **작동 원리**: Falco는 리눅스 커널의 eBPF 프로브(`modern_ebpf` 또는 커널 모듈)를 통해 모든 컨테이너의 시스템콜(`execve`, `openat`, `connect`, `ptrace`, `setuid`)을 커널에서 유저스페이스 규칙 엔진으로 스트리밍하고, 컨테이너 런타임 메타데이터(`container.id`, `k8s.pod.name`, `k8s.ns.name`)를 결합해 경보를 발생시킵니다.
* **규칙 오버라이드 원칙**: `/etc/falco/falco_rules.yaml`(기본 파일)을 직접 수정하면 업그레이드 시 덮어씌워지므로, 반드시 **`/etc/falco/falco_rules.local.yaml`**에 새 규칙이나 `override`를 작성합니다.

```yaml
# [Lab 4.4] /etc/falco/falco_rules.local.yaml 커스텀 탐지 규칙 & 포맷
- rule: Terminal shell in container
  desc: Detect interactive shell spawned inside a container
  condition: >
    spawned_process and container and shell_procs and proc.tty != 0
    and not container.image.repository in (trusted_debug_images)
  output: >
    Shell spawned in container (evt_time=%evt.time user=%user.name
    pod=%k8s.pod.name ns=%k8s.ns.name container_id=%container.id
    image=%container.image.repository cmd=%proc.cmdline)
  priority: WARNING
  tags: [container, shell, mitre_execution]

- rule: Read Kubernetes ServiceAccount Token or PKI
  desc: Alert when non-k8s binary reads SA token or control-plane PKI
  condition: >
    open_read and container and
    (fd.name startswith /var/run/secrets/kubernetes.io/serviceaccount or
     fd.name startswith /etc/kubernetes/pki)
  output: >
    Sensitive K8s credential read (time=%evt.time proc=%proc.name
    file=%fd.name container=%container.id pod=%k8s.pod.name)
  priority: CRITICAL
```

```bash
# CKS 실기 필수 명령: Falco 로그 확인 및 출력 필드 포맷 검증
systemctl status falco
journalctl -u falco -f
# 주의: CKS 시험에서 특정 시간 동안 테스트 파드에서 발생한 이벤트를 파일로 저장하라고 할 때
# falco -r /etc/falco/falco_rules.local.yaml -M 30 > /opt/falco-alerts.txt 형태로 실행 가능!
```

### 2.2 Falco (탐지/자동격리 Talon) vs Cilium Tetragon (커널 동기 `SIGKILL` 차단)

| 비교 항목 | **CNCF Falco (+ Falco Talon)** | **Cilium Tetragon (`TracingPolicy`)** |
| :--- | :--- | :--- |
| **탐지 계층** | eBPF로 커널 syscall을 **유저스페이스** 엔진으로 전달해 매칭 | **커널 공간 내부(In-kernel eBPF)**에서 직접 필터링 및 액션 수행 |
| **차단 방식** | 비동기 경보 → `Falcosidekick` → `Falco Talon`으로 파드 라벨 격리/종료 (수백 ms~1초 지연) | **동기 커널 차단(`Sigkill` / `Override`)**: 악성 syscall이 완료되기 **직전 커널에서 프로세스 즉시 사살!** |
| **장점 / 주의점** | 풍부한 커뮤니티 규칙·MITRE ATT&CK 매핑, 안전성 높음 | 제로타임 파일리스 공격·PKI 탈취 원천 봉쇄 (단, 오탐 방지를 위해 반드시 Monitor/Dry-run 검증 후 `Sigkill` 적용) |

### 2.3 Cilium Hubble (eBPF 네트워크 & DNS 이상 행위 관측)

`Cilium Hubble`은 사이드카 프록시 없이 eBPF 레벨에서 파드 간 L3/L4/L7 트래픽과 `NetworkPolicy` Drop 내역, 그리고 DNS 질의/응답을 추적합니다.
* 예: 특정 파드에서 갑자기 수백 건의 `NXDOMAIN` DNS 응답(DGA 봇넷 C2 도메인 탐색 징후)이나 `kube-system` 10250 포트 스캔이 발생하면 Hubble Relay/CLI(`hubble observe --verdict DROPPED`)로 즉시 포착합니다.

---

## 3. 런타임 불변성 (`readOnlyRootFilesystem`) & 라이브 포렌식 인시던트 대응

### 3.1 컨테이너 런타임 불변성 (Container Immutability)

런타임 시점에 컨테이너 내부 파일시스템을 수정하지 못하게 만들면, 공격자가 웹/앱 RCE 취약점을 뚫고 들어가도 디스크에 웹셸, 백도어 스크립트, 크립토마이너 바이너리를 쓸 수 없습니다.

```yaml
# [Lab 4.5] readOnlyRootFilesystem + 크기 제한 emptyDir 마운트 조합
apiVersion: v1
kind: Pod
metadata:
  name: immutable-payment-api
spec:
  containers:
    - name: api
      image: harbor.corp.internal/payments/api@sha256:4a8b9c...
      securityContext:
        readOnlyRootFilesystem: true     # 루트 파일시스템 전체 쓰기 금지!
        allowPrivilegeEscalation: false
        runAsNonRoot: true
        capabilities:
          drop: ["ALL"]
      volumeMounts:
        - name: tmp-scratch
          mountPath: /tmp
  volumes:
    - name: tmp-scratch
      emptyDir:
        medium: Memory                   # 디스크 대신 tmpfs 메모리 사용 (휘발성)
        sizeLimit: 64Mi                  # 디스크/메모리 DoS 채우기 공격 차단!
```

### 3.2 Kubernetes 침해 대응(Incident Response) 정석 5단계 & 라이브 포렌식

침해 의심 파드를 발견했을 때 **가장 최악의 대응은 곧바로 `kubectl delete pod`를 치는 것**입니다! 삭제 순간 메모리 상주 악성코드·네트워크 소켓·`/tmp` 드롭퍼 증거가 모두 사라지고, Deployment/ReplicaSet은 똑같은 취약 이미지로 새 파드를 띄워 공격자가 5분 뒤 다시 침입합니다.

1. **1단계 — 네트워크 격리 (Quarantine without Killing)**:
   - 파드를 죽이지 않고, 파드에 격리 라벨(`kubectl label pod <pod> quarantine=true`)을 붙이거나 `Quarantine NetworkPolicy`(Ingress/Egress 전면 차단)를 적용해 횡적 이동과 C2 통신을 즉시 끊고 Service 엔드포인트에서 분리합니다.
2. **2단계 — 비파괴 라이브 포렌식 증거 수집 (`crictl` · `nsenter` · Checkpointing)**:
   - Distroless라 `kubectl exec`가 안 될 때도 워커 노드에 접속해 `crictl`과 `/proc/<pid>`로 프로세스·소켓·열린 파일을 수집합니다.
   - Kubelet **Forensic Container Checkpointing API** (`POST https://<node>:10250/checkpoint/<ns>/<pod>/<container>`)를 사용하면 프로세스를 중단하지 않고 RAM·열린 파일·파일시스템 diff를 CRIU tar 아카이브로 영구 보존할 수 있습니다!
3. **3단계 — 감사 로그 & 제어 평면 지속성 헌팅**:
   - Audit Log에서 공격자의 진입 경로(`pods/exec`? 노출된 NodePort? 탈취된 SA 토큰?)와 추가 은닉 백도어(`Rogue DaemonSet`, `MutatingWebhookConfiguration`, `ClusterRoleBinding`, `/etc/kubernetes/manifests/` Static Pod 변조)를 전수 점검합니다.
4. **4단계 — 자격증명 전면 회전 (Credential Rotation)**:
   - 침해 파드가 접근 가능했던 모든 `Secret`, DB 비밀번호, API 키, SA 토큰을 즉시 회전합니다. (Control Plane PKI `ca.key`가 털렸다면 클린 클러스터 재구축!)
5. **5단계 — 근본 패치 및 클린 워크로드 교체**:
   - 취약점 패치 및 서명된 새 이미지(@sha256)로 Deployment를 업데이트한 뒤 격리된 침해 파드를 종료합니다.

```bash
# [Lab 4.6] 워커 노드에서 Distroless 침해 컨테이너 라이브 포렌식 (Docker 없는 CRI 환경)
crictl ps | grep suspicious-pod                  # Container ID 확인
PID=$(crictl inspect <CONTAINER_ID> | jq '.info.pid')
ls -la /proc/$PID/exe /proc/$PID/fd              # 삭제된 바이너리 실행((deleted)) 및 열린 파일 확인
nsenter -t $PID -n ss -tulnp                     # 컨테이너 네트워크 네임스페이스 활성 소켓 확인
cat /proc/$PID/environ | tr '\0' '\n'            # 노출된 환경변수 점검
```

### 3.3 [실전 대응 랩] Quarantine NetworkPolicy + Tetragon `TracingPolicy` + Checkpointing

실제 침해 사고 발생 시 1초라도 빠르게 추가 유출을 막고 증거를 보전하는 실전 YAML과 API 호출입니다.

```yaml
# [Lab 4.7] 침해 의심 파드 즉시 네트워크 격리 (Pod 삭제 금지! 라벨만 추가해 트래픽 전면 차단)
# 실행: kubectl -n prod-web label pod compromised-api-7d9f quarantine=true
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: quarantine-compromised-pods
  namespace: prod-web
spec:
  podSelector:
    matchLabels:
      quarantine: "true"
  policyTypes:
    - Ingress
    - Egress
  # ingress/egress 배열 생략 = 모든 입출력 패킷 100% 드롭 (파드 메모리·프로세스는 보존!)
---
# [Lab 4.8] Cilium Tetragon TracingPolicy: 컨테이너 내 /etc/kubernetes/pki 접근 시 커널에서 즉시 SIGKILL!
apiVersion: cilium.io/v1alpha1
kind: TracingPolicy
metadata:
  name: block-pki-access-in-containers
spec:
  kprobes:
    - call: "security_file_open"
      syscall: false
      args:
        - index: 0
          type: "file"
      selectors:
        - matchArgs:
            - index: 0
              operator: "Prefix"
              values: ["/etc/kubernetes/pki", "/var/run/secrets/kubernetes.io"]
          matchActions:
            - action: Sigkill   # 경보만 띄우는 것이 아니라 커널 공간에서 프로세스를 즉시 종료!
```

```bash
# [Lab 4.9] Kubelet Forensic Container Checkpointing API로 실행 중 파드 RAM/상태 아카이브 보존
curl -sk -X POST \
  --cert /etc/kubernetes/pki/apiserver-kubelet-client.crt \
  --key /etc/kubernetes/pki/apiserver-kubelet-client.key \
  "https://worker-01:10250/checkpoint/prod-web/compromised-api-7d9f/api"
# 생성된 /var/lib/kubelet/checkpoints/checkpoint-*.tar 파일을 암호화 포렌식 볼륨으로 이송!
```

#### 런타임 보안 & 침해 대응 도구 선택 매트릭스

| 목표 / 상황 | 최적 도구 / 기능 | 핵심 동작 원리 및 CKS 실기 포인트 |
| :--- | :--- | :--- |
| **API Server 누가 무엇을 바꿨는지 사후 추적** | **K8s Audit Policy** (`Metadata`/`RequestResponse`) | `secrets`는 반드시 `Metadata`, `pods/exec`·RBAC은 `RequestResponse`, `omitStages: ["RequestReceived"]` |
| **컨테이너 내 비인가 셸·파일 접근 실시간 탐지** | **CNCF Falco** (`modern_ebpf`) | 커널 syscall 감시, 커스텀 규칙은 `/etc/falco/falco_rules.local.yaml` 작성, `Falco Talon` 자동 격리 연동 |
| **악성 바이너리/PKI 읽기를 탐지 즉시 커널에서 차단** | **Cilium Tetragon** (`TracingPolicy`) | 유저스페이스 지연 없이 커널 eBPF에서 직접 `Sigkill` 동기 차단 |
| **파드 간 DNS `NXDOMAIN` DGA 비코닝 및 Drop 관측** | **Cilium Hubble** (`hubble observe`) | 사이드카 없이 eBPF로 파드 라벨·DNS·HTTP 플로우 가시화 |
| **셸 없는 Distroless 침해 파드의 소켓·열린 파일 조사** | **`crictl inspect` + `/proc/$PID` + `nsenter`** | 노드 CRI 소켓 기반 PID 추출 후 비파괴 메모리/소켓 검사 (삭제 금지!) |

---

### 3.4 [실전 문제 풀이 랩] Falco 출력 커스터마이징 · Control Plane 지속성 헌팅 명령어 모음

CKS 실기 시험에서는 Falco 서비스가 동작 중인 노드에서 **"특정 파드의 `/dev/mem` 또는 `/etc/shadow` 접근을 탐지하는 규칙을 추가하고 지정된 포맷으로 로그를 저장하라"**거나, **"이미 침해된 클러스터에서 공격자가 심어둔 백도어 리소스를 색출하라"**는 과제가 출제됩니다.

```bash
# [Lab 4.10] 침해 클러스터 Control Plane 지속성(Persistence) 위협 헌팅 10대 명령어
# 1. system:masters 그룹에 바인딩된 비정상 ClusterRoleBinding 색출
kubectl get clusterrolebindings -o json | jq -r '.items[] | select(.roleRef.name=="cluster-admin") | {name: .metadata.name, subjects: .subjects}'

# 2. 악성 트래픽/토큰 가로채기용 비인가 Mutating/Validating Webhook 색출
kubectl get mutatingwebhookconfigurations,validatingwebhookconfigurations

# 3. 모든 노드에 숨겨진 비인가 DaemonSet / CronJob 점검
kubectl get daemonsets,cronjobs -A

# 4. 호스트 탈출 위험 설정(privileged / hostPID / hostNetwork / hostPath) 보유 파드 전수 검색
kubectl get pods -A -o json | jq -r '.items[] | select(.spec.hostPID==true or .spec.hostNetwork==true or (.spec.containers[].securityContext.privileged==true)) | "\(.metadata.namespace)/\(.metadata.name)"'

# 5. Control Plane Static Pod 디렉터리에 숨겨진 비인가 YAML 및 파일 변조 여부 확인
ls -la /etc/kubernetes/manifests/
```

```yaml
# [Lab 4.11] Falco 규칙 Override 예시 (/etc/falco/falco_rules.local.yaml)
# 기존 기본 규칙을 통째로 베끼지 않고 'override:'로 출력 포맷이나 priority만 안전하게 변경 가능
- rule: Write below etc
  override:
    priority: CRITICAL
    output: >
      CRITICAL_ETC_WRITE timestamp=%evt.time uid=%user.uid
      proc=%proc.name file=%fd.name container=%container.id
```

---

## 4. Domain 4 실전 시험 함정 Top 5 요약

1. **`audit-policy.yaml` 최상단에 포괄적 규칙(`RequestResponse` 또는 `Metadata`)을 두고 아래에 `None`/`secrets` 예외를 적음** → ❌ First-Match Wins 원칙 때문에 하단 예외가 무시되어 Secret 평문이 로그에 유출되고 디스크가 폭발합니다!
2. **`kube-apiserver.yaml`에 `--audit-policy-file`과 `--audit-log-path`만 추가하고 `volumeMounts`/`volumes` 마운트를 누락함** → ❌ 스태틱 파드 내부에서 호스트 파일을 못 찾아 API Server가 CrashLoopBackOff에 빠집니다!
3. **Falco 기본 규칙 파일(`/etc/falco/falco_rules.yaml`)을 직접 수정함** → ❌ 업그레이드 시 덮어씌워지는 안티패턴! 반드시 **`/etc/falco/falco_rules.local.yaml`**을 사용하세요.
4. **침해 의심 파드를 발견하자마자 `kubectl delete pod`로 삭제해 버림** → ❌ 메모리/네트워크 포렌식 증거가 영구 증발합니다! 먼저 **Quarantine `NetworkPolicy`로 격리** 후 `crictl`/Checkpointing/로그로 증거를 채증하세요.
5. **노드에서 컨테이너 상태를 보려고 `docker ps` / `docker inspect`를 실행함** → ❌ 현대 Kubernetes(1.24+)는 containerd/CRI-O를 쓰므로 반드시 **`crictl`**을 사용해야 합니다.

---

## 5. 공식 문서 레퍼런스
- [Kubernetes Auditing Concepts & Policy Reference](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/)
- [Forensic Container Checkpointing in Kubernetes](https://kubernetes.io/docs/reference/node/kubelet-checkpoint-api/)
- [Falco Rules & Deployment Documentation](https://falco.org/docs/rules/)
- [Cilium Tetragon eBPF Security Observability & Enforcement](https://tetragon.io/docs/)
