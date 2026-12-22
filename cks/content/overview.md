# CNCF CKS (Certified Kubernetes Security Specialist) 종합 가이드

> **CNCF Certified Kubernetes Security Specialist (CKS)**는 CKA(관리자) 자격을 전제로 하여, **클러스터 셋업 및 제어 평면 하드닝(30%) · 호스트 시스템 및 마이크로서비스 런타임 격리(30%) · 소프트웨어 공급망 보안(20%) · 감사 로깅 및 eBPF 런타임 위협 탐지(20%)**를 실무 CLI/YAML 수준에서 완벽히 구사할 수 있음을 검증하는 최고 난도 쿠버네티스 보안 전문가 교재 및 **2,000문항 무중복 CBT**입니다.

<figure class="textbook-figure">
  <img src="images/01_cks_4c_cluster_hardening.svg" alt="CKS Defense-in-Depth: Cluster, System & Microservice Hardening" />
  <figcaption><strong>[그림 1]</strong> Kubernetes 4C(Cloud · Cluster · Container · Code) 기반 CKS 심층 방어(Defense-in-Depth) 아키텍처</figcaption>
</figure>

---

## 1. CNCF CKS 시험 구조 · 응시 요건 · 6대 공식 커리큘럼 매핑

CKS 시험은 실제 터미널 환경에서 120분간 15~20개의 실기 보안 과제를 해결하는 퍼포먼스 기반 시험입니다(응시 시점에 **유효한 CKA 자격증 보유가 필수**). 본 포털은 CNCF 공식 6대 커리큘럼 가중치(15% + 15% + 10% + 20% + 20% + 20% = 100%)를 100% 보존하여 4개 핵심 도메인으로 체계화했으며, 2,000문항 CBT를 통해 미묘한 플래그·정책·공급망 트레이드오프까지 완벽히 검증합니다.

| 공식 CNCF CKS 커리큘럼 | 공식 비중 | 본 포털 매핑 도메인 | 핵심 실무·실기 도구 및 YAML API |
| :--- | :---: | :--- | :--- |
| **1. Cluster Setup** | **15%** | **Domain 1 (30% · 600문항)** | `NetworkPolicy`, Cilium L7, Ingress TLS, Gateway API, `169.254.169.254` 차단 |
| **2. Cluster Hardening** | **15%** | **Domain 1 (30% · 600문항)** | `kube-apiserver` / `etcd` / `kubelet` 하드닝, `kube-bench`, RBAC, `ValidatingAdmissionPolicy` |
| **3. System Hardening** | **10%** | **Domain 2 (30% · 600문항)** | OS/포트 최소화(`ss`), `sysctl`, `AppArmor`, `Seccomp`, Capabilities Drop |
| **4. Minimize Microservice Vulnerabilities** | **20%** | **Domain 2 (30% · 600문항)** | **PSA (Baseline/Restricted)**, OPA/Kyverno, **gVisor/Kata**, Secrets KMS, Istio mTLS, `hostUsers: false` |
| **5. Supply Chain Security** | **20%** | **Domain 3 (20% · 400문항)** | Distroless, `@sha256` Digest, `Trivy`, `Cosign`/Sigstore, `SBOM`, `ImagePolicyWebhook`, SLSA |
| **6. Monitoring, Logging & Runtime Security** | **20%** | **Domain 4 (20% · 400문항)** | `Audit Policy` 4레벨, `Falco` (eBPF), `Cilium Tetragon`, `readOnlyRootFilesystem`, `crictl`/Checkpointing |

---

## 2. 4대 핵심 보안 도메인 학습 로드맵

<figure class="textbook-figure">
  <img src="images/02_cks_supply_chain_runtime.svg" alt="CKS Supply Chain Security & Runtime Threat Detection Pipeline" />
  <figcaption><strong>[그림 2]</strong> CKS Shift-Left 공급망 보안(Distroless·SBOM·Trivy·Cosign·ImagePolicyWebhook) 및 런타임 감사·탐지(Audit Policy·Falco·Tetragon) 파이프라인</figcaption>
</figure>

### Domain 1: Cluster Setup & Cluster Hardening (30% · 600문항)
- **네트워크 세그멘테이션 & 메타데이터 봉쇄**: Default-Deny `NetworkPolicy` + DNS(53 UDP/TCP) 예외, SSRF 방어용 `except: [169.254.169.254/32]`, Cilium L7 eBPF 정책, `Ingress` TLS 종단 및 Dashboard/NodePort 제거.
- **제어 평면(Control Plane) & CIS Benchmark**: `kube-apiserver` (`--anonymous-auth=false`, `Node,RBAC`, `NodeRestriction`), `etcd` `EncryptionConfiguration`(`aescbc`/`kms` 최상단 배치 + 기존 Secret 재암호화), `kubelet` (`anonymous: false`, `Webhook`, `readOnlyPort: 0`), `kube-bench` FAIL 교정.
- **RBAC · SA · Admission & 업그레이드**: `escalate`/`bind`/`impersonate` 금지, `automountServiceAccountToken: false`, `kubeadm` 마이너 순차 업그레이드, `ValidatingAdmissionPolicy`(CEL) vs `OPA Gatekeeper` vs `Kyverno`.

### Domain 2: System Hardening & Minimize Microservice Vulnerabilities (30% · 600문항)
- **호스트 & 커널 MAC 격리**: 불필요 서비스·패키지 제거(`ss -tulnp`, `systemctl`), `AppArmor`(`apparmor_parser -q`, `appArmorProfile`), `Seccomp`(`RuntimeDefault` vs `/var/lib/kubelet/seccomp/...` `Localhost`), `capabilities.drop: ["ALL"]` & `allowPrivilegeEscalation: false`.
- **PSA · 샌드박스 · 시크릿 · mTLS**: Pod Security Standards(`Privileged`/`Baseline`/`Restricted`)와 `enforce`/`audit`/`warn` 점진 롤아웃, `gVisor`(`runsc`)/`Kata Containers` `RuntimeClass`, `External Secrets Operator`/CSI, Istio `PeerAuthentication STRICT`, `imagePullPolicy: Always`, `kubectl debug` Ephemeral Container, K8s User Namespace(`hostUsers: false`).

### Domain 3: Supply Chain Security (20% · 400문항)
- **컨테이너 이미지 최소화 & 불변성**: Multi-stage + Distroless/Scratch(`USER 65532`, Exec Form), 불변 `@sha256` Digest 핀닝(TOCTOU 방지), `Hadolint`/`Kubescape`/`Checkov` 정적 분석, 사내 허용 레지스트리 화이트리스트.
- **검증·서명·Provenance 파이프라인**: `Trivy` CVE 차단(`--exit-code 1`), `SBOM`(SPDX/CycloneDX via Syft/Trivy), `Sigstore Cosign`(Keyless OIDC + Rekor) 서명·Attestation, `ImagePolicyWebhook`(`defaultAllow: false`), `SLSA Provenance`, OIDC CI/CD 무비밀 푸시, `Kaniko`/Rootless BuildKit.

### Domain 4: Monitoring, Logging & Runtime Security (20% · 400문항)
- **Kubernetes Audit 파이프라인**: 4단계 Audit Level(`None` · `Metadata` · `Request` · `RequestResponse`)과 First-Match 순서, `secrets` `Metadata` 제한(평문 유출 방지), `omitStages: ["RequestReceived"]`, 로그 로테이션 & 원격 SIEM 오프로딩.
- **eBPF 런타임 탐지·차단 & 라이브 포렌식**: `Falco`(`modern_ebpf`, `falco_rules.local.yaml` 오버라이드) + `Falco Talon` 자동 격리, `Cilium Tetragon` `TracingPolicy`(`Sigkill` 커널 동기 차단), `Cilium Hubble` DNS/플로우 감시, `readOnlyRootFilesystem: true`, `crictl`/`nsenter`/Kubelet Checkpointing 기반 무중단 침해 증거 보존.

---

## 3. CKS 실기·시나리오 시험 5대 황금률

1. **Static Pod 수정 전 백업 & 로그 확인**: `/etc/kubernetes/manifests/kube-apiserver.yaml` 수정 실수 시 API Server가 죽어 `kubectl`이 먹통이 됩니다! 수정 전 반드시 `/tmp` 등 외부(manifests 디렉터리 **바깥**!)에 원본을 백업하고, 실패 시 `/var/log/pods/kube-system_kube-apiserver*` 또는 `crictl logs`로 즉시 원인을 파악하세요.
2. **Audit Policy와 EncryptionConfig는 순서가 생명**: Audit Policy는 **First-Match Wins**(구체적 `None`/`Metadata` 규칙을 최상단), `EncryptionConfiguration`은 **첫 번째 Provider로 암호화**(`aescbc`/`kms`를 맨 위, `identity: {}`는 맨 아래)합니다.
3. **PSA는 Pod 스펙만 직접 검사**: `enforce: restricted` 네임스페이스에서 `Deployment`를 만들면 `kubectl apply`는 통과하지만 파드가 안 뜹니다! 반드시 `kubectl get rs`, `kubectl describe rs` 이벤트로 거부 원인을 확인하세요.
4. **침해 파드를 바로 `kubectl delete pod` 하지 말 것**: 삭제하면 휘발성 메모리·프로세스·`/tmp` 악성 파일 증거가 영구 증발하고 ReplicaSet이 똑같은 취약 파드를 즉시 재생성합니다. **Quarantine `NetworkPolicy` 격리 → 증거 수집(`crictl`/logs/checkpoint) → 시크릿 회전 → 패치/교체** 순서가 정석입니다.
5. **`/var/lib/kubelet/seccomp/` 상대 경로 규칙**: `seccompProfile.type: Localhost`의 `localhostProfile`은 절대 경로가 아니라 Kubelet seccomp 루트(`/var/lib/kubelet/seccomp/`) 기준 상대 경로입니다!

---

## 4. 공식 1차 문서 레퍼런스 (Primary Sources)

- [CNCF Official CKS Exam Curriculum & Candidate Handbook](https://github.com/cncf/curriculum)
- [Kubernetes Official Docs — Security Checklist & Hardening](https://kubernetes.io/docs/concepts/security/overview/)
- [Kubernetes Pod Security Standards & Admission](https://kubernetes.io/docs/concepts/security/pod-security-standards/)
- [Falco Official Documentation & Rules Reference](https://falco.org/docs/)
- [Sigstore Cosign & SLSA Supply Chain Framework](https://docs.sigstore.dev/)
