# Domain 3: Supply Chain Security (20%)

> **CKS Domain 3**는 컨테이너 이미지가 코드 커밋에서 빌드·스캔·서명(SBOM/SLSA/Cosign)을 거쳐 클러스터 Admission 게이트(`ImagePolicyWebhook`/Kyverno)를 통과하기까지의 **엔드투엔드 소프트웨어 공급망 무결성**을 보장하는 영역입니다. 최근 CNCF CKS 시험에서 비중과 난도가 가장 빠르게 높아진 분야입니다.

<figure class="textbook-figure">
  <img src="images/02_cks_supply_chain_runtime.svg" alt="CKS Supply Chain Security & Runtime Threat Detection Pipeline" />
  <figcaption><strong>[그림 2]</strong> CKS 공급망 보안 파이프라인 — Multi-stage Distroless · SBOM · Trivy · Cosign(Sigstore) · ImagePolicyWebhook</figcaption>
</figure>

---

## 1. 컨테이너 이미지 최소화 · 불변 다이제스트 · 정적 분석

### 1.1 Multi-Stage Build + Distroless + Non-Root (`USER 65532`)

프로덕션 이미지에 `ubuntu:latest`나 `golang:1.23` 전체를 쓰면 OS 패키지 수백 개에 포함된 CVE 취약점뿐 아니라, RCE 공격 성공 시 공격자가 `/bin/sh`, `curl`, `apt`를 즉시 악용할 수 있습니다.

```dockerfile
# [Lab 3.1] CKS 정석 Hardened Multi-stage Dockerfile (Distroless + Non-root + Exec Form)
# 1단계: Builder (컴파일러 및 의존성 포함 — 최종 이미지에서 완전히 버려짐)
FROM golang:1.23.4-alpine3.20 AS builder
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download && go mod verify   # Lockfile/해시 무결성 검증
COPY . .
RUN CGO_ENABLED=0 GOOS=linux go build -ldflags="-s -w" -o /out/payment-svc .

# 2단계: Runtime (셸 /bin/sh, 패키지매니저 전혀 없는 Distroless)
FROM gcr.io/distroless/static-debian12:nonroot@sha256:9c1d...
COPY --from=builder /out/payment-svc /app/payment-svc
USER 65532:65532                       # 명시적 비루트 UID/GID
EXPOSE 8080
ENTRYPOINT ["/app/payment-svc"]        # 주의: 셸이 없으므로 반드시 JSON Exec 배열 폼 사용!
```

* **핵심 주의사항**:
  - `USER nobody` 대신 숫자 UID(`USER 65532`)를 쓰면 Kubernetes `securityContext.runAsNonRoot: true` 검증을 별도 `runAsUser` 없이도 바로 통과합니다(문자열 이름은 K8s가 숫자로 해석 못 해 차단함!).
  - `RUN`, `CMD`, `ENTRYPOINT`에 셸 폼(`ENTRYPOINT /app/server`)을 쓰면 `/bin/sh -c`를 호출하려다 Distroless에서 실패하므로 반드시 JSON Exec 배열(`["/app/payment-svc"]`)을 사용합니다.
  - Dockerfile 내에서 `ADD` 대신 `COPY`를 사용합니다(`ADD`는 임의 원격 URL 다운로드와 자동 tar 압축 해제로 Zip Slip 취약점을 유발할 수 있음).

### 1.2 Immutable Image Digest Pinning (`@sha256:...`) & TOCTOU 방어

컨테이너 태그(`:latest`, `:1.27`, `:v2.1`)는 **가변 포인터(Mutable Pointer)**입니다. CI에서 `my-app:v2.1`을 스캔해 통과한 뒤 10분 후 공격자(또는 변조된 파이프라인)가 같은 `:v2.1` 태그로 악성 레이어를 덮어쓰기(Push Overwrite)하면, 클러스터는 스캔받지 않은 악성 이미지를 풀링해 실행합니다(**TOCTOU: Time-of-Check to Time-of-Use 공격**).

```yaml
# [Lab 3.2] 태그 대신 불변 SHA256 Digest 핀닝 + Always Pull Policy
apiVersion: apps/v1
kind: Deployment
metadata:
  name: payment-api
spec:
  template:
    spec:
      containers:
        - name: api
          # 태그(:v2.1)가 바뀌어도 해시가 다르면 절대 실행되지 않음!
          image: harbor.corp.internal/payments/api@sha256:4a8b9c...f12e
          imagePullPolicy: Always
```

### 1.3 Shift-Left 정적 분석 (Hadolint · Kubesec · Kubescape · Checkov)

* **Hadolint**: Dockerfile 린터. `DL3002`(마지막 USER root 금지), `DL3007`(`:latest` 태그 금지), `DL3008`(`apt-get install` 패키지 버전 고정 권장), `DL3020`(`ADD` 대신 `COPY`) 위반을 CI 단계에서 실패 처리합니다.
* **Kubescape / Kubesec / Checkov**: Kubernetes YAML/Helm/Terraform 매니페스트에서 `privileged: true`, `hostPath`, `allowPrivilegeEscalation` 누락, `readOnlyRootFilesystem: false`, 과다 `CAP_SYS_ADMIN` 등을 점수화해 PR 병합을 차단합니다.
* **프라이빗 레지스트리 화이트리스트**: Admission 정책으로 `docker.io/` 등 임의 퍼블릭 레지스트리를 차단하고 사내 프라이빗 레지스트리(`harbor.corp.internal/`) 프리픽스만 허용해 타이포스쿼팅(Typosquatting) 공격을 막습니다.

---

## 2. 취약점 스캔 (`Trivy`) · `SBOM` · `Sigstore Cosign` · `SLSA`

### 2.1 `Trivy` 취약점 & 설정 오류 스캔 (CI 게이트 & 클러스터 지속 감시)

```bash
# [Lab 3.3] Trivy 실전 CLI 패턴 (CKS 시험 및 CI 파이프라인 필수 명령)
# 1. CRITICAL/HIGH 취약점 존재 시 종료 코드 1 반환 (CI 파이프라인 즉시 실패 게이트)
trivy image --severity CRITICAL,HIGH --exit-code 1 --ignore-unfixed nginx:1.25.3

# 2. 테이블 외 JSON/SARIF 리포트 및 Kubernetes 매니페스트 설정 오류(misconfig) 동시 스캔
trivy config --severity CRITICAL,HIGH ./k8s-manifests/

# 3. 클러스터 내 이미 실행 중인 네임스페이스 이미지 일괄 점검 (Trivy K8s / Operator)
trivy k8s --namespace prod-payments --report summary
```

* **핵심 주의**: 빌드 시점에 CVE가 0개였더라도 내일 OpenSSL이나 `glibc`에 새로운 제로데이 CVE가 발표될 수 있습니다. 따라서 **CI 빌드 타임 스캔 + 레지스트리 주기적 재스캔 + 클러스터 Trivy Operator 실시간 감시** 3박자가 필요합니다.

### 2.2 SBOM (Software Bill of Materials — SPDX & CycloneDX)

* **왜 SBOM이 필요한가?**: Log4Shell(CVE-2021-44228)이나 XZ Utils 백도어 같은 공급망 사태가 터졌을 때, 전사 수천 개의 마이크로서비스 컨테이너를 하나씩 다시 뜯어보는 데 며칠이 걸립니다. 모든 빌드 시점에 **SBOM(소프트웨어 성분표)**을 생성해 두면 단 1초의 메타데이터 검색으로 영향 받는 서비스를 전수 식별합니다.
* **양대 표준 포맷**:
  - **SPDX** (Linux Foundation / ISO/IEC 5962 표준): 라이선스 준수 및 법적 공급망 감사에 강점.
  - **CycloneDX** (OWASP 표준): 보안 취약점(VEX), 의존성 그래프, 머신러닝(ML-BOM) 표현에 최적화.

```bash
# [Lab 3.4] Trivy / Syft로 컨테이너 이미지 SBOM 생성 및 취약점 재스캔 (오프라인 에어갭 활용 가능)
trivy image --format spdx-json --output payment-api.spdx.json harbor.corp.internal/payments/api:v2.1
# 생성된 SBOM 파일 자체를 대상으로 취약점DB만 갱신해 초고속 재스캔 가능!
trivy sbom payment-api.spdx.json --severity CRITICAL,HIGH
```

### 2.3 Sigstore `Cosign` 이미지 서명 · Keyless OIDC · Attestation & `SLSA`

누군가 레지스트리를 해킹해 정상 이미지를 악성 이미지로 바꿔치기하거나, 검증 없는 로컬 이미지를 직접 `docker push`하는 것을 막으려면 **암호화 서명(Signing)과 출처 증명(Provenance Attestation)**이 필수입니다.

```bash
# [Lab 3.5] Cosign 키 기반 / Keyless OIDC 서명 및 검증 워크플로우
# 1. 키 쌍 생성 또는 CI 환경(GitHub Actions)에서 Keyless OIDC 서명
cosign generate-key-pair
cosign sign --key cosign.key harbor.corp.internal/payments/api@sha256:4a8b9c...

# 2. SBOM을 서명된 Attestation으로 이미지에 첨부 (OCI 레지스트리에 .att 아티팩트로 함께 저장)
cosign attest --key cosign.key --type spdxjson --predicate payment-api.spdx.json \
  harbor.corp.internal/payments/api@sha256:4a8b9c...

# 3. 배포/Admission 전 서명 및 신뢰 발행자 검증 (태그 대신 @sha256 다이제스트 검증 필수!)
cosign verify --key cosign.pub harbor.corp.internal/payments/api@sha256:4a8b9c...

# Keyless OIDC 검증 시 반드시 --certificate-identity 및 --certificate-oidc-issuer 명시!
cosign verify \
  --certificate-identity="https://github.com/my-org/payment-svc/.github/workflows/release.yml@refs/heads/main" \
  --certificate-oidc-issuer="https://token.actions.githubusercontent.com" \
  harbor.corp.internal/payments/api@sha256:4a8b9c...
```

* **SLSA (Supply-chain Levels for Software Artifacts)**:
  - **SLSA Level 1**: 빌드 프로세스 문서화 및 Provenance 생성.
  - **SLSA Level 2**: 호스팅 버전 관리 + 변조 방지 빌드 서비스가 생성한 **서명된 Provenance**.
  - **SLSA Level 3**: **격리된 Ephemeral 빌더**에서 실행되어 빌더 환경 자체의 위조·캐시 오염을 원천 방지(Non-falsifiable Provenance).

---

## 3. Admission 이미지 검증: `ImagePolicyWebhook` vs Kyverno `verifyImages`

### 3.1 Kubernetes 네이티브 `ImagePolicyWebhook` 구성 (CKS 실기 핵심!)

Kubernetes 내장 어드미션 플러그인인 `ImagePolicyWebhook`은 파드 생성 요청 시 컨테이너 이미지 목록을 외부 검증 서버(Webhook Backend)로 보내 허용(`allowed: true/false`) 여부를 묻습니다.

```yaml
# [Lab 3.6] 1) /etc/kubernetes/admission/admission_config.yaml
apiVersion: apiserver.config.k8s.io/v1
kind: AdmissionConfiguration
plugins:
  - name: ImagePolicyWebhook
    configuration:
      imagePolicy:
        kubeConfigFile: /etc/kubernetes/admission/image_policy_kubeconfig.yaml
        allowTTL: 50
        denyTTL: 50
        retryBackoff: 500
        defaultAllow: false   # 핵심!! 웹훅 서버 장애 시 미검증 이미지 허용 금지(Fail-Closed)!
```

```yaml
# 2) /etc/kubernetes/admission/image_policy_kubeconfig.yaml
apiVersion: v1
kind: Config
clusters:
  - name: image-bouncer
    cluster:
      certificate-authority: /etc/kubernetes/admission/webhook-ca.crt
      server: https://image-bouncer-webhook.default.svc:1323/image_policy
contexts:
  - name: image-bouncer-ctx
    context:
      cluster: image-bouncer
      user: api-server
current-context: image-bouncer-ctx
users:
  - name: api-server
    user:
      client-certificate: /etc/kubernetes/admission/apiserver-client.crt
      client-key: /etc/kubernetes/admission/apiserver-client.key
```

* **`kube-apiserver.yaml` 활성화 체크리스트 (3가지 빠짐없이!)**:
  1. `--enable-admission-plugins=NodeRestriction,ImagePolicyWebhook` (추가)
  2. `--admission-control-config-file=/etc/kubernetes/admission/admission_config.yaml` (추가)
  3. **`volumeMounts` 및 `volumes`에 `/etc/kubernetes/admission` 호스트 경로 마운트 추가!** (스태틱 파드는 호스트 디렉터리를 마운트하지 않으면 설정 파일을 읽지 못해 API Server가 기동 실패합니다!)

### 3.2 Kyverno `verifyImages` (Cosign + Tag Mutate-to-Digest 통합)

```yaml
# [Lab 3.7] Kyverno ClusterPolicy로 Cosign Keyless 서명 검증 + 태그를 @sha256으로 자동 변조
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: verify-cosign-signed-images
spec:
  validationFailureAction: Enforce
  webhookTimeoutSeconds: 30
  rules:
    - name: check-org-signature
      match:
        any:
          - resources:
              kinds: ["Pod"]
              namespaces: ["prod-*"]
      verifyImages:
        - imageReferences: ["harbor.corp.internal/payments/*"]
          mutateDigest: true       # 태그를 불변 @sha256 다이제스트로 자동 치환!
          verifyDigest: true
          attestors:
            - entries:
                - keyless:
                    subject: "https://github.com/my-org/*"
                    issuer: "https://token.actions.githubusercontent.com"
                    rekor:
                      url: https://rekor.sigstore.dev
```

---

## 4. CI/CD 파이프라인 & 빌드 인프라 보안

| 위험 시나리오 | 취약한 관행 | CKS 공급망 보안 정석 해법 |
| :--- | :--- | :--- |
| **K8s 내부 이미지 빌드** | 파드에 `/var/run/docker.sock` 마운트 + `privileged: true` (DinD) | 루트리스 비특권 **`Kaniko`** 또는 **`BuildKit` Rootless** 사용 |
| **CI → 레지스트리 푸시 인증** | 정적 `DOCKER_PASSWORD` / 장기 IAM 키 저장 | **GitHub Actions OIDC Workload Identity** (브랜치 `main` `sub` 조건 제한) |
| **업스트림 패키지 오염** | `pip install pkg` (버전/해시 미고정, 퍼블릭 직접 통신) | **Lockfile + 해시 검증(`pip --require-hashes`/`npm ci`)** + 사내 **Artifact Proxy** |
| **PR 포크 빌드 캐시 오염** | `main`과 외부 PR 빌드가 동일 BuildKit 캐시 공유 | **Ephemeral Runner** + 브랜치/PR별 빌드 캐시 완전 격리 |

### 4.1 [실전 보안 랩] Kaniko 무권한 빌드 + OIDC 무비밀 Push + K8s 정적 분석 & SLSA 검증

CI/CD 파이프라인에서 `docker.sock`을 마운트(`hostPath`)하는 것은 클러스터 전체에 대한 **root 권한을 CI 잡에 넘기는 것과 같습니다**. CKS 실전 파이프라인에서는 비특권 **Kaniko** + **OIDC 단기 토큰** + **BuildKit Secret Mount**를 결합해야 합니다.

```yaml
# [Lab 3.8] GitHub Actions OIDC Secretless Build → Trivy Gate → Cosign Keyless Sign & Attest
jobs:
  build-sign-attest:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      id-token: write       # Keyless Cosign(Fulcio/Rekor) 및 클라우드 OIDC 토큰 발급 필수 권한!
      packages: write
    steps:
      - uses: actions/checkout@v4
      - name: Static Dockerfile Lint (Hadolint)
        run: hadolint --failure-threshold error Dockerfile
      - name: Build & Push Image (Get Immutable Digest)
        id: build
        run: |
          docker build -t ghcr.io/org/pay-svc:${{ github.sha }} .
          docker push ghcr.io/org/pay-svc:${{ github.sha }}
          DIGEST=$(docker inspect --format='{{index .RepoDigests 0}}' ghcr.io/org/pay-svc:${{ github.sha }})
          echo "digest=$DIGEST" >> $GITHUB_OUTPUT
      - name: Trivy CVE Gate (CRITICAL/HIGH Exit 1)
        run: trivy image --severity CRITICAL,HIGH --ignore-unfixed --exit-code 1 "${{ steps.build.outputs.digest }}"
      - name: Generate SBOM (SPDX) & Keyless Cosign Sign + Attest
        run: |
          trivy image --format spdx-json --output sbom.spdx.json "${{ steps.build.outputs.digest }}"
          cosign sign --yes "${{ steps.build.outputs.digest }}"
          cosign attest --yes --type spdxjson --predicate sbom.spdx.json "${{ steps.build.outputs.digest }}"
```

#### Dockerfile 레이어 시크릿 잔류 방지 (BuildKit Secret Mount)
* **안티패턴**: `COPY .npmrc /root/.npmrc && RUN npm ci && rm -f /root/.npmrc` → 삭제했더라도 이전 OCI 레이어에 `.npmrc` 토큰이 영구 저장되어 `trivy image --scanners secret`에 즉시 적발됩니다!
* **정석 해법 (`--mount=type=secret`)**:
  ```dockerfile
  # 어떤 이미지 레이어나 히스토리에도 비밀 파일이 남지 않음!
  RUN --mount=type=secret,id=npmrc,target=/root/.npmrc npm ci --only=production
  ```

#### 공급망 공격 유형 vs CKS 방어 매트릭스

| 공급망 공격 벡터 | 공격 메커니즘 | CKS 핵심 방어 수단 |
| :--- | :--- | :--- |
| **Tag Mutability (TOCTOU)** | 스캔 통과한 `:v1.0` 태그를 악성 레이어로 덮어쓰기 | **`@sha256:...` Digest Pinning** + `imagePullPolicy: Always` + Kyverno `mutateDigest: true` |
| **Dependency Confusion** | 사내 비공개 패키지명(`@corp/utils`)을 퍼블릭 npm/PyPI에 고버전 등록 | Lockfile 해시 고정(`pip --require-hashes`) + **사내 Private Artifact Proxy** 스코프 격리 |
| **Unauthorized Image Push** | 레지스트리 탈취 또는 개발자가 스캔 없이 직접 Push | **Cosign 서명 + Rekor 투명성 로그** + Admission 단계 **`ImagePolicyWebhook` / Kyverno `verifyImages`** |
| **Build Runner Tampering** | 공유 빌드 VM/캐시 오염을 통해 릴리스 바이너리 변조 | **Ephemeral Runner** + PR 캐시 격리 + **SLSA Level 3 Provenance** 검증 |
| **Fat Image RCE Lateral Move** | 취약한 앱 침투 후 컨테이너 내 `curl`/`sh`/`gcc`로 2차 페이로드 실행 | **Multi-stage + Distroless + `USER 65532`** + `readOnlyRootFilesystem: true` |

---

### 4.2 [실전 문제 풀이 랩] Trivy + Kubesec + Air-Gapped Kubelet Credential Provider & Helm Provenance

공급망 보안의 또 다른 실전 포인트는 **Helm 차트 및 OCI 아티팩트의 무결성 검증**과 **폐쇄망(Air-gapped) 레지스트리 미러링**입니다.

```bash
# [Lab 3.9] Helm Chart Provenance 검증 및 OCI 레지스트리 Cosign 검증 패턴
# 1. GPG 기반 Helm 차트 서명(.prov) 검증 후 설치
helm install payment-chart ./payment-0.4.2.tgz --verify --keyring ~/.gnupg/pubring.gpg

# 2. OCI 레지스트리에 저장된 Helm 차트/SBOM 아티팩트 Cosign 서명 검증
cosign verify \
  --certificate-identity-regexp="https://github.com/my-org/charts/.*" \
  --certificate-oidc-issuer="https://token.actions.githubusercontent.com" \
  harbor.corp.internal/charts/payment@sha256:7d3e...

# 3. Kubesec으로 매니페스트 보안 점수 및 고위험 필드 감사
kubesec scan k8s-deployment.yaml | jq '.[0] | {score: .score, critical: .scoring.critical}'
```

* **Harbor / ACR 레지스트리 취약점 배포 차단 게이트**:
  - 사내 프라이빗 레지스트리(Harbor 등)에 **Replication & Vulnerability Gate**를 설정하면, `CRITICAL` CVE가 1개라도 탐지된 이미지는 아예 `Pull` 자체를 차단(Prevent vulnerable images from running)할 수 있습니다.
  - 또한 노드의 **Kubelet Credential Provider** 플러그인을 사용하면 네임스페이스마다 정적 `imagePullSecrets`를 복사하지 않고도 노드의 단기 클라우드 IAM 역할로 프라이빗 레지스트리를 안전하게 인증합니다.
* **ImagePolicyWebhook 트러블슈팅 체크리스트 (실기 시험에서 API Server가 안 뜰 때)**:
  1. `/etc/kubernetes/manifests/kube-apiserver.yaml`에 `--admission-control-config-file` 경로가 정확한가?
  2. `volumeMounts`와 `volumes`에 해당 디렉터리가 마운트되었는가?
  3. `admission_config.yaml`의 `kubeConfigFile` 경로가 컨테이너 **내부 마운트 경로**와 일치하는가?
  4. `crictl ps -a | grep kube-apiserver` 및 `crictl logs <id>`로 YAML 파싱/경로 오류 즉시 확인!

---

## 5. Domain 3 실전 시험 함정 Top 5 요약

1. **`ImagePolicyWebhook` 설정에서 `defaultAllow: true`를 방치함** → ❌ 웹훅 서버가 일시 다운되면 검증 안 된 악성 이미지가 모두 통과하는 Fail-Open 보안 사고! 반드시 **`defaultAllow: false`**로 설정하세요.
2. **Distroless 이미지에 `ENTRYPOINT /app/server` (셸 폼) 또는 `USER root`를 둠** → ❌ Distroless에는 `/bin/sh`가 없어 Exec 배열 폼(`["/app/server"]`) 필수이며, 숫자 UID(`USER 65532`)로 설정해야 `runAsNonRoot`를 통과합니다.
3. **이미지 스캔 후 `:v1.0` 태그로 배포해 TOCTOU 태그 덮어쓰기 공격에 노출됨** → ❌ 반드시 불변 **`@sha256:...` Digest Pinning**과 `imagePullPolicy: Always`를 사용해야 합니다.
4. **Cosign Keyless 검증 시 `--certificate-identity`와 `--certificate-oidc-issuer` 없이 `cosign verify`만 실행함** → ❌ 아무 GitHub 개인 계정으로 키리스 서명한 악성 이미지까지 통과합니다! 발행자 identity/issuer를 반드시 핀포인트 검증해야 합니다.
5. **빌드 시점에 한 번 Trivy 돌리고 운영 중인 이미지 재스캔이나 SBOM 보관을 안 함** → ❌ 신규 Zero-day CVE 대응을 위해 **SBOM (SPDX/CycloneDX)** 저장과 **Trivy Operator 지속 스캔**이 필수입니다.

---

## 6. 공식 문서 레퍼런스
- [Kubernetes ImagePolicyWebhook Admission Controller](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/#imagepolicywebhook)
- [Sigstore Cosign Signing, Attestation & Keyless Verification](https://docs.sigstore.dev/signing/overview/)
- [SLSA Supply-Chain Security Framework Specifications](https://slsa.dev/spec/v1.0/)
- [Aqua Security Trivy Documentation (Image, Config, SBOM, K8s)](https://aquasecurity.github.io/trivy/)
