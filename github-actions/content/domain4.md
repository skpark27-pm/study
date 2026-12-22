# Domain 4: 엔터프라이즈 러너 및 Pull 기반 GitOps (25%)

> **핵심 목표**: GitHub-hosted vs Self-hosted 러너 아키텍처, Kubernetes 기반 Ephemeral ARC(Actions Runner Controller), Large/ARM 러너, 그리고 CI와 CD를 분리하는 Pull 기반 GitOps(Argo CD / Flux) 배포 파이프라인을 마스터합니다.

![GitHub Actions + GitOps](images/02_gha_gitops_pull.svg)

---

## 1. GitHub-Hosted vs Self-Hosted Runner 아키텍처

| 비교 항목 | GitHub-Hosted Runner | Self-Hosted Runner (VM / Bare-metal) | Ephemeral ARC (K8s Pod) |
| :--- | :--- | :--- | :--- |
| **격리 및 수명** | 매 Job마다 **새 VM 생성 후 즉시 파기** | 기본 **지속형(Persistent)** — 이전 Job 잔여물 위험 | 매 Job마다 **새 K8s Pod 생성 후 즉시 파기** |
| **네트워크 접근** | 퍼블릭 인터넷 (Private VPC 직접 접근 불가) | 사내 VPC / On-Premise DB·레지스트리 직접 접근 | K8s 클러스터 내부 Private 네트워크 직접 접근 |
| **운영 부담** | 없음 (GitHub가 패치·이미지 관리) | OS 패치, 디스크 정리, 데몬 유지보수 직접 수행 | K8s + Helm으로 선언적 자동 확장/관리 |
| **퍼블릭 리포지토리** | 안전하게 사용 가능 | **절대 연결 금지** (포크 PR 임의 코드 실행 위험) | Private/Internal 리포지토리 전용 권장 |

### 1.1 Private 네트워킹 옵션 (GitHub-Hosted 확장)

* **Azure Private Networking for GitHub-hosted runners**: 별도 Self-hosted 서버를 관리하지 않고도 GitHub-hosted 러너를 사내 Azure VNet에 주입(Inject)해 프라이빗 리소스에 접근합니다.
* **Static IP Ranges (Enterprise)**: GitHub Enterprise Cloud의 Larger Runners에 고정 IP 대역을 할당해 사내 방화벽 Allowlist를 단순화합니다.
* **Runner Groups**: 조직/엔터프라이즈 수준에서 러너 그룹을 생성해 특정 리포지토리나 특정 워크플로우만 해당 고성능/민감 러너(`runs-on: [self-hosted, prod-deploy]`)를 사용할 수 있도록 접근을 통제합니다.

> **🎯 실전/시험 함정**: **Public 리포지토리에 일반 Self-hosted Runner를 연결하면**, 외부 누구나 PR을 열어 `workflow` 파일의 `run:` 커맨드를 변조해 사내 내부망을 스캔하거나 러너 호스트의 자격증명을 탈취할 수 있습니다. 퍼블릭 오픈소스 프로젝트에는 반드시 GitHub-hosted 러너만 사용해야 합니다.

---

## 2. ARC (Actions Runner Controller) & Ephemeral Runner

### 2.1 왜 Ephemeral(일회성) 러너가 필수인가?

* 지속형 Self-hosted 러너는 이전 Job이 `/tmp`, Docker 캐시, 환경변수에 남긴 민감 파일이나 손상된 의존성이 다음 Job으로 유출되는 **교차 오염(Cross-job Contamination)** 위험이 큽니다.
* **ARC (`actions-runner-controller`)** 는 Kubernetes Operator 패턴(Scale Set Controller + Listener)을 사용해 GitHub Webhook/Long-poll 대기열을 감지하고, Job 요청이 들어올 때만 정확히 필요한 수만큼 **일회성 Runner Pod**를 기동(`minRunners` ~ `maxRunners`)한 뒤 완료 즉시 Pod를 삭제합니다.

```yaml
# 워크플로우에서 ARC Runner Scale Set 타겟팅
jobs:
  build-on-k8s:
    runs-on: arc-ubuntu-large   # ARC Helm release 이름(ScaleSet 이름)과 매칭
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683
      - run: echo "Clean ephemeral pod!"
```

### 2.2 Larger Runners & Runner Labels

* **GitHub-Hosted Larger Runners**: 2-core 기본 러너 외에 4/8/16/32/64/96-core, GPU 러너, ARM64(`ubuntu-24.04-arm`) 러너를 지원하며 자동 스케일링과 고정 IP 옵션을 제공합니다.
* **다중 라벨 매칭**: `runs-on: [self-hosted, linux, x64, gpu]`처럼 배열을 지정하면 **모든 라벨을 동시에(AND 조건) 만족하는** 러너에만 Job이 할당됩니다.

---

## 3. Pull 기반 GitOps (Argo CD / Flux) 통합 패턴

### 3.1 Push 방식 CI/CD vs Pull 방식 GitOps

| 구분 | 전통적 Push 기반 CD (Actions → `kubectl apply`) | 최신 Pull 기반 GitOps (Actions → Git → Argo CD) |
| :--- | :--- | :--- |
| **클러스터 자격증명 위치** | 외부 CI(GitHub Secrets)에 `kubeconfig` / Admin 토큰 저장 | **클러스터 내부에만 존재** (외부 노출 0%) |
| **배포 트리거** | CI 파이프라인 마지막 Step에서 클러스터로 Push | 클러스터 내 Argo CD / Flux가 Git 저장소를 Pull 감시 |
| **드리프트(Drift) 복구** | 누군가 `kubectl edit`으로 수동 변경 시 감지 불가 | **Self-Heal** 기능으로 Git 선언 상태와 다르면 자동 원복 |
| **감사 및 롤백** | CI 로그 추적 필요 | 모든 배포 이력이 **Git Commit Log**로 100% 일치 (Revert로 즉시 롤백) |

### 3.2 엔터프라이즈 CI → GitOps 분리 파이프라인

1. **App Repo CI (GitHub Actions)**:
   - 코드 테스트, 정적 분석(SAST), Docker 이미지 빌드 및 불변 Digest(`sha256:...`) 생성
   - `cosign` / `attest-build-provenance`로 이미지 서명
   - **GitOps Config Repo**의 `kustomization.yaml` 또는 Helm `values.yaml` 이미지 태그만 업데이트 후 PR 생성(또는 자동 커밋)
2. **Cluster CD (Argo CD / Flux)**:
   - Config Repo 변경 감지 → Sync 실행 → Rolling Update → Health Check 실패 시 자동 중단/알림

---

## 4. 배포 거버넌스: Environments, Concurrency & Audit

* **Deployment Environments (`production`, `staging`)**:
  * **Required Reviewers**: 최대 6명의 승인자(팀/개인) 지정 — 승인 전까지 Job은 `Waiting` 상태로 러너 과금 없이 대기합니다.
  * **Wait Timer**: 승인 후 실제 배포 전 대기 시간(분) 설정.
  * **Deployment Branches & Tags**: `main` 브랜치 또는 `v*` 태그에서만 `production` 시크릿·OIDC 접근 허용.
* **Concurrency 제어**:
  ```yaml
  concurrency:
    group: deploy-${{ github.ref }}
    cancel-in-progress: false  # 운영 배포는 이전 배포를 중간에 강제 취소하지 않고 대기(Queueing)!
  ```
* **Enterprise Audit Log & Metrics**: `Workflow job` / `Workflow run` 감사 로그 스트리밍(S3/Splunk/Datadog)과 GitHub Actions Performance Metrics로 큐 대기 시간, 실패율, 러너 사용량(분)을 추적합니다.

> **🎯 실전/시험 함정**: PR 빌드 테스트에서는 `cancel-in-progress: true`로 이전 커밋 빌드를 취소해 비용을 아끼는 것이 정석이지만, **운영 환경(`production`) 배포 워크플로우에서 `cancel-in-progress: true`를 켜면 진행 중인 DB 마이그레이션이나 Terraform Apply가 중간에 강제 종료되어 State 손상/장애를 유발**합니다! 배포 Job에는 반드시 `cancel-in-progress: false`를 사용하세요.


---

## 5. 실전 GitHub Actions 엔터프라이즈 ARC(Actions Runner Controller) Helm & GitOps 배포 Lab

```yaml
# Argo CD Application: GitOps Pull 기반 클러스터 자동 동기화 & Self-Heal
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: checkout-service-prod
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/my-org/gitops-manifests.git
    targetRevision: main
    path: apps/checkout/overlays/prod
  destination:
    server: https://kubernetes.default.svc
    namespace: checkout-prod
  syncPolicy:
    automated:
      prune: true      # Git에서 삭제된 리소스 자동 정리
      selfHeal: true   # 수동 kubectl edit 드리프트 즉시 원복!
```

### 엔터프라이즈 러너 & 보안 운영 5대 원칙
1. **퍼블릭 리포지토리 Self-Hosted 러너 연결 절대 금지** (포크 PR 임의 코드 실행 위험).
2. **ARC Ephemeral Runner Scale Set** 으로 Job마다 새 K8s Pod 생성 후 즉시 파기(교차 오염 0%).
3. **Runner Groups** 로 운영 배포 전용 고성능/프라이빗 러너를 특정 리포지토리·브랜치(`main`)에만 허용.
4. **Environments Protection Rules** (Required Reviewers + Wait Timer + Branch Policy) 로 운영 시크릿·OIDC 접근 통제.
5. **Audit Log Streaming** 으로 Org/Enterprise Actions 실행 및 시크릿 접근 이력을 S3/SIEM으로 실시간 전송.

---

## 6. Actions Runner Controller (ARC v2) K8s 아키텍처 & Helm 구축 Lab

### 6.1 ARC v2 (Autoscaling Runner Scale Set) 3대 컴포넌트 동작 원리

레거시 ARC v1(`RunnerDeployment`)은 폐기되었으며, 현재 공식 아키텍처는 GitHub의 공식 **Runner Scale Set (ARC v2)** 입니다.

1. **ARC Controller (`gha-runner-scale-set-controller`)**: Kubernetes 클러스터 전역(또는 네임스페이스)에서 Custom Resource(`AutoscalingRunnerSet`, `EphemeralRunner`)의 상태를 감시·조정하는 Operator.
2. **Autoscaling Listener**: 컨트롤러가 Scale Set마다 1개씩 띄우는 경량 Pod로, GitHub Actions 서비스와 **Long-Poll HTTPS(443) 연결**을 유지하며 대기 중인 Job 개수를 실시간 수신합니다(인바운드 Webhook 포트 개방 불필요!).
3. **Ephemeral Runner Pod**: Job 요청이 들어오면 Listener가 `DesiredCount` 를 올리고, Controller가 정확히 그 수만큼 일회성 Runner Pod를 생성합니다. Job 1건 완료 즉시 Pod와 EmptyDir 볼륨이 완전 파기됩니다.

### 6.2 ARC v2 Helm 설치 및 Rootless 컨테이너 빌드(Kaniko/BuildKit) 설정

```bash
# 1. ARC Controller 설치 (네임스페이스: arc-systems)
helm install arc \
  --namespace arc-systems --create-namespace \
  oci://ghcr.io/actions/actions-runner-controller-charts/gha-runner-scale-set-controller

# 2. Runner Scale Set 설치 (네임스페이스: arc-runners, GitHub App 인증 권장)
helm install arc-ubuntu-large \
  --namespace arc-runners --create-namespace \
  --set githubConfigUrl="https://github.com/my-org" \
  --set githubConfigSecret=github-app-secret \
  --set minRunners=0 \
  --set maxRunners=20 \
  --set containerMode.type="kubernetes" \
  oci://ghcr.io/actions/actions-runner-controller-charts/gha-runner-scale-set
```

> **🎯 실전/시험 함정**: ARC Pod 내부에서 `docker build` 를 실행하려고 `containerMode.type="dind"` (Docker-in-Docker)를 쓰면 컨테이너에 `privileged: true` 권한이 부여되어 **컨테이너 탈출(Container Breakout)** 위험이 생깁니다. 보안이 중요한 금융/엔터프라이즈 K8s 환경에서는 `kubernetes` 모드 + **BuildKit Rootless / Kaniko / Buildah** 를 사용하는 것이 모범 사례입니다.

---

## 7. Self-Hosted Runner 보안 하드닝, Just-In-Time (JIT) 러너 및 프라이빗 네트워킹

### 7.1 Self-Hosted Runner 네트워크 요구사항과 장애 진단

- **통신 방향**: Self-Hosted Runner 에이전트는 사내 방화벽에서 외부로 향하는 **Outbound HTTPS (TCP 443)** 연결만 열려 있으면 동작합니다(`github.com`, `*.actions.githubusercontent.com`, `objects.githubusercontent.com` 등).
- **프록시 환경 설정**: 사내 망에서 아웃바운드 프록시를 강제하는 경우, 러너 서비스의 `.env` 파일에 `HTTPS_PROXY`, `HTTP_PROXY`, `NO_PROXY=localhost,127.0.0.1,169.254.169.254` 를 설정해야 합니다.
- **Just-In-Time (JIT) Ephemeral Runner**: VM 기반 Self-Hosted 환경에서도 교차 오염을 막으려면 REST API(`POST /orgs/{org}/actions/runners/generate-jitconfig`)로 **단일 Job 실행 전용 일회용 등록 토큰**을 발급해 클라우드 Spot VM / Firecracker MicroVM을 띄우고, `--ephemeral` 플래그로 1개 Job 종료 후 VM을 즉시 파기합니다.

### 7.2 GitHub-Hosted Larger Runners vs Self-Hosted 결정 매트릭스

| 요구사항 | 최적 선택 | 판단 근거 |
| :--- | :--- | :--- |
| 퍼블릭 오픈소스 리포지토리의 빠른 16코어 ARM64 빌드 | **GitHub-Hosted Larger Runner (`ubuntu-24.04-arm`)** | 퍼블릭 리포에 Self-hosted 연결 절대 금지, 유지보수 제로 |
| 사내 온프레미스 Oracle DB 및 사설 Nexus 레지스트리에 직접 연결하는 통합 테스트 | **Self-Hosted Runner (또는 Azure VNet Private Networking)** | 퍼블릭 인터넷에서 사내 망 직접 접근 불가 |
| 매 Job마다 깨끗한 환경에서 K8s 내부 리소스 배포/테스트 + 유휴 비용 0원 | **ARC v2 (`minRunners: 0`)** | Scale-to-Zero 지원 및 Job당 1회성 Pod 격리 |
| 방화벽 Allowlist에 고정 IP 2~3개만 허용해야 하는 고객사 SaaS 연동 | **Larger Runners with Static IP Ranges** | Enterprise Cloud의 Larger Runner는 전용 고정 CIDR IP 할당 가능 |

---

## 8. 엔터프라이즈 Pull 기반 GitOps (GitHub Actions + Argo CD / Flux) 풀 파이프라인

### 8.1 App Repo CI → GitOps Repo PR 자동화 실전 워크플로우

엔터프라이즈 프로덕션에서는 CI 워크플로우가 직접 `kubectl apply` 를 실행하지 않고, **GitHub App 토큰**으로 GitOps Config Repository에 이미지 다이제스트(`@sha256:...`) 업데이트 커밋 또는 PR을 생성합니다.

```yaml
# App Repo (.github/workflows/ci-gitops.yml)
name: Build, Sign & Update GitOps Manifest
on:
  push:
    branches: [main]

permissions:
  contents: read
  packages: write
  id-token: write
  attestations: write

jobs:
  build-sign:
    runs-on: ubuntu-24.04
    outputs:
      digest: ${{ steps.build.outputs.digest }}
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
      - uses: docker/login-action@9780b0c442fbb1117ed29e0efdff1e18412f7567 # v3.3.0
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - id: build
        uses: docker/build-push-action@263435318d21b7e681c2217830c9dd6c0c205120 # v6.10.0
        with:
          push: true
          tags: ghcr.io/${{ github.repository }}:${{ github.sha }}
      - uses: actions/attest-build-provenance@1c608d11d69870c2092266b3f9a6f3abbf17002c # v2.1.0
        with:
          subject-name: ghcr.io/${{ github.repository }}
          subject-digest: ${{ steps.build.outputs.digest }}
          push-to-registry: true

  promote-gitops:
    needs: build-sign
    runs-on: ubuntu-24.04
    environment: production  # Required Reviewers 승인 후에만 GitOps Config Repo 수정!
    steps:
      - name: Generate short-lived GitHub App Token for GitOps Repo
        id: app-token
        uses: actions/create-github-app-token@df432ceedc7162793a195dd1713ff69aefc7379e # v1.11.1
        with:
          app-id: ${{ vars.GITOPS_APP_ID }}
          private-key: ${{ secrets.GITOPS_APP_PRIVATE_KEY }}
          repositories: gitops-manifests

      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
        with:
          repository: my-org/gitops-manifests
          token: ${{ steps.app-token.outputs.token }}

      - name: Update immutable sha256 image digest & push PR
        env:
          NEW_DIGEST: ${{ needs.build-sign.outputs.digest }}
        run: |
          yq -i '.images[0].digest = env(NEW_DIGEST)' apps/checkout/overlays/prod/kustomization.yaml
          git config user.name "gitops-bot[bot]"
          git config user.email "gitops-bot[bot]@users.noreply.github.com"
          git checkout -b "deploy/checkout-${GITHUB_SHA::7}"
          git add apps/checkout/overlays/prod/kustomization.yaml
          git commit -m "chore(prod): promote checkout@${NEW_DIGEST:0:19}"
          git push origin HEAD
        # 이후 gh pr create 또는 Argo CD Image Updater / 자동 머지로 클러스터 반영
```

### 8.2 Custom Deployment Protection Rules (외부 게이트 통합)

GitHub Environments의 기본 리뷰어 승인 외에도, **Custom Deployment Protection Rules (GitHub App Webhook)** 를 연동하면 배포 직전 외부 서비스의 상태를 자동 검증할 수 있습니다:
- Datadog / New Relic 에러 버짓(SLO) 잔여량 확인 → 정상 시 자동 승인 API 콜백.
- ServiceNow 변경 티켓(Change Ticket) 승인 여부 자동 검증 후 통과 시에만 러너 할당.

---

## 9. 비용 거버넌스, 감사 로그(Audit Log) & Enterprise 트러블슈팅

### 9.1 러너 과금(Minutes) 및 스토리지 최적화 원칙

- **OS별 분당 과금 승수(Multiplier)**: Linux 1x, Windows 2x, **macOS 10x** (GitHub-hosted 기준). 따라서 iOS/macOS 빌드가 아닌 일반 웹·백엔드·도커 워크로드는 반드시 Linux(`ubuntu-24.04`)에서 실행하고, 크로스 플랫폼 테스트에서도 핵심 로직은 Linux에서 먼저 검증해 실패 시 macOS Job을 아예 실행하지 않도록 DAG(`needs: linux-test`)를 설계합니다.
- **Spending Limits & Artifact Retention**: Enterprise/Org 설정에서 월별 Actions Spending Limit(예산 상한)을 걸고, PR 빌드 아티팩트 보관 기간은 기본 90일 대신 `retention-days: 7` 로 줄여 스토리지 과금을 절감합니다.
- **Runner Group 접근 통제**: `prod-deploy-runners` 그룹은 오직 `main` 브랜치와 선택된 3개 운영 리포지토리만 사용할 수 있게 제한(**Selected repositories + Selected branches**).

### 9.2 Domain 4 러너 & 배포 장애 트러블슈팅 매트릭스

| 장애 현상 | 원인 진단 | 해결 방법 |
| :--- | :--- | :--- |
| Job이 `Queued` 상태에서 수십 분째 시작되지 않음 | ① 지정한 `runs-on: [self-hosted, gpu, arm64]` 라벨 전체를 AND 조건으로 만족하는 온라인 러너가 없음, ② Runner Group이 해당 리포/브랜치를 허용하지 않음 | 러너 등록 라벨 확인(`gh api /orgs/{org}/actions/runners`) 및 Runner Group 정책 점검 |
| `production` 환경 배포 Job이 자동 실행되지 않고 `Waiting for review` 상태로 멈춤 | Environment Protection Rule의 **Required Reviewers** 승인 대기 중 (참고: 대기 중에는 러너 분 과금이 발생하지 않음!) | 지정된 리뷰어 팀/사용자가 UI 또는 API로 Approve 수행 |
| Self-hosted 러너에서 이전 빌드의 `node_modules` 나 Docker 볼륨이 남아 다음 빌드가 오염·실패함 | 지속형(Persistent) VM 러너 사용으로 인한 **교차 오염** | ARC Ephemeral Runner 또는 `--ephemeral` JIT VM으로 전환 |
| Argo CD가 GitOps Repo의 새 이미지 태그를 배포했는데 클러스터 Pod가 구버전 컨테이너를 계속 실행함 | 매니페스트가 가변 태그(`:latest` 또는 `:prod`)를 사용해 K8s `imagePullPolicy: IfNotPresent` 가 캐시된 이미지를 재사용 | 불변 **`@sha256:...` Digest** 기반으로 매니페스트 업데이트 |

---

## 10. GitHub Actions 메트릭, Flux CD 비교 및 대규모 조직 마이그레이션 전략

### 10.1 Argo CD vs Flux CD (Pull-Based GitOps 양대 엔진 비교)

| 비교 기준 | **Argo CD** | **Flux CD (v2)** |
| :--- | :--- | :--- |
| **아키텍처 / UX** | 풍부한 **웹 UI + Application CRD** + RBAC/SSO 내장 | **UI 없는 경량 Kubernetes 네이티브 컨트롤러 집합** (Source, Kustomize, Helm, Image Automation) |
| **멀티 테넌시 & 가시성** | 대시보드에서 리소스 트리, Sync 상태, Diff 시각화에 압도적 강점 | GitOps Toolkit 기반으로 클러스터 리소스 점유율이 극도로 낮고 선언적 자동화 우수 |
| **이미지 자동 업데이트** | Argo CD Image Updater + GitHub Actions PR 연동 | Flux Image Update Automation Controller가 레지스트리 스캔 후 Git 커밋 자동 반영 |
| **GitHub Actions 역할** | 앱 테스트, 이미지 빌드/서명(Attestation), GitOps Repo PR/커밋 생성에 집중 | 동일 (CI는 Actions, 클러스터 상태 수렴은 Flux가 전담) |

### 10.2 엔터프라이즈 Actions 마이그레이션 & 성능 관측(Metrics) 체크리스트

1. **Actions Performance Metrics & Usage Metrics**: 조직/리포지토리 인사이트에서 워크플로우별 **Queue Time(대기 시간)** 과 **Failure Rate(실패율)** 를 추적해 러너 병목(예: 특정 Runner Group 포화)과 Flaky 테스트를 정량적으로 식별합니다.
2. **Audit Log Streaming 필수 감시 이벤트**: `workflows.prepared_workflow_job` (실행된 Job과 주입된 시크릿 목록), `org.add_runner_to_runner_group` (러너 그룹 변경), `environment.update_protection_rule` (운영 승인 규칙 우회/수정 시도)를 실시간 SIEM으로 스트리밍해 내부자 권한 남용을 탐지합니다.
3. **Jenkins / CircleCI에서 단계적 이관 전략**: 모놀리식 파이프라인을 한 번에 옮기지 않고 ① PR 린트/테스트 CI부터 GitHub-Hosted 러너로 전환 → ② 중앙 Reusable Workflow 표준화 → ③ OIDC 키리스 인증 및 ARC Ephemeral 러너 도입 → ④ Pull 기반 GitOps 배포 분리 순으로 점진 전환합니다.
4. **Deployment History & Rollback Governance**: GitHub Environments 배포 이력 대시보드에서 각 환경에 현재 활성화된 커밋 SHA와 승인자(Reviewer) 감사 로그를 추적할 수 있습니다. 장애 발생 시에는 과거 정상 배포 커밋의 GitOps Config PR을 `git revert` 하거나 `workflow_dispatch` 에 불변 아티팩트 다이제스트(`@sha256:...`)를 지정해 1분 이내에 결정론적 롤백을 수행합니다.
