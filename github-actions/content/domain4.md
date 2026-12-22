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

---

## 11. ARC v2 (`gha-runner-scale-set`) 내부 아키텍처 & `containerMode` 심화

### 11.1 `gha-runner-scale-set-controller` & Listener Long-Polling 메커니즘

Actions Runner Controller v2(ARC v2)는 기존 v1의 Webhook 서버 + K8s Custom Resource Polling 방식의 병목을 제거하고, **Controller Pod** 와 **ScaleSet당 1개의 Listener Pod (`AutoscalingListener`)** 로 분리된 고성능 아키텍처를 채택했습니다.

1. **Outbound Long-Polling (방화벽 인바운드 오픈 불필요)**:
   - `AutoscalingListener` 는 GitHub Actions Scale Set API(`https://api.github.com` 또는 GHES 엔드포인트)를 향해 **아웃바운드 HTTPS Long-Polling 세션**을 유지합니다.
   - 따라서 사내 폐쇄망 K8s 클러스터에 외부 Ingress/Webhook 엔드포인트를 노출할 필요가 전혀 없으며, 아웃바운드 `443` 포트(또는 기업 HTTP 프록시)만 열려 있으면 수초 내로 Job 할당 이벤트를 수신합니다.
2. **확장 및 Ephemeral 수명주기**:
   - 대기 중인 Job 수에 맞춰 Listener가 `EphemeralRunnerSet` 스펙의 레플리카(`desiredRunners`)를 계산하면 Controller가 즉시 `EphemeralRunner` Pod를 생성합니다.
   - 각 러너 Pod는 생성 시 Controller가 발급받은 **JIT(Just-In-Time) Configuration** 을 마운트하여 기동하고, 단 1개의 Job을 실행한 뒤 Pod가 종료(`Succeeded` / `Failed`)되면 Controller가 해당 Pod와 임시 PV를 즉시 회수합니다.
   - `minRunners: 0` 으로 설정하면 유휴 시간 러너 컴퓨팅 비용을 `0` 으로 줄일 수 있으며(Cold start 약 5~15초), 응답 속도가 중요한 CI 클러스터는 `minRunners: 2~5` 로 웜 풀(Warm Pool)을 유지합니다.

### 11.2 `containerMode` 3종 정밀 비교 (`dind` vs `kubernetes` vs `kubernetes-novolume`)

ARC v2 Helm 차트(`gha-runner-scale-set`)에서 워크플로우의 Docker 빌드(`docker build`)나 Job 컨테이너(`container:`, `services:`)를 지원하기 위해 선택하는 `containerMode.type` 은 클러스터 보안 정책과 스토리지 구조에 결정적 영향을 미칩니다.

| `containerMode.type` | 동작 구조 및 Pod 구성 | 보안 / 스토리지 요구사항 | 적합 워크로드 & 함정 |
| :--- | :--- | :--- | :--- |
| **`dind`** | 러너 Pod 내부에 Docker-in-Docker(`docker:dind`) **사이드카 컨테이너**를 함께 실행하고 TCP/Unix 소켓 공유 | 사이드카에 **`privileged: true` (특권 모드)** 필수! 보안 정책(PSP / Pod Security Admission `restricted`)과 충돌 가능 | `docker buildx`, `testcontainers`, `services:` 등 Docker 소켓 의존성이 높은 일반 CI에 가장 호환성이 높음 |
| **`kubernetes`** | Docker 데몬 대신 러너가 K8s API를 호출해 Job Step/Service용 **형제 컨테이너(Sibling Pod)** 를 동적 생성 | `privileged: true` 불필요! 단, 러너 Pod와 형제 Pod가 `/_work` 디렉토리를 공유해야 하므로 **`ReadWriteMany(RWX)` PV** (EFS, NFS, CephFS 등) 필수 | Pod Security Standards `baseline`/`restricted` 를 준수해야 하는 금융·엔터프라이즈 클러스터. 주의: `docker build` 명령 자체는 동작하지 않으므로 **Kaniko / BuildKit rootless** 사용 필요 |
| **`kubernetes-novolume`** | `kubernetes` 모드와 유사하지만 **RWX 영구 볼륨 없이** 동작 (각 Job이 자체 `emptyDir` 만 사용) | 특권 모드 불필요 + RWX 스토리지(EFS 등)도 불필요! 설정이 가장 가볍고 빠름 | 일반 CLI/빌드/테스트 전용. 단, 워크플로우에 **`container:` 나 `services:` 블록을 사용하면 볼륨 공유 불가로 실패**함 |

```yaml
# helm values.yaml (ARC v2 Production Hardened Example with dind & Resources)
githubConfigUrl: "https://github.com/acme-corp"
githubConfigSecret: arc-github-app-secret # PAT 대신 GitHub App Installation 권장!
minRunners: 2
maxRunners: 50

containerMode:
  type: "dind"

template:
  spec:
    nodeSelector:
      workload: ci-runners
    tolerations:
      - key: "dedicated"
        operator: "Equal"
        value: "ci-runners"
        effect: "NoSchedule"
    containers:
      - name: runner
        image: ghcr.io/actions/actions-runner:2.321.0
        resources:
          requests:
            cpu: "2"
            memory: "4Gi"
          limits:
            cpu: "4"
            memory: "8Gi"
```

### 11.3 Ephemeral Runner 캐싱 가속 & 스토리지 패턴

Ephemeral Pod는 매 Job마다 새 파일시스템으로 시작하므로, GitHub-Hosted 환경과 달리 클러스터 내부 네트워크 속도를 살려 로컬 캐시를 극대화해야 합니다.

1. **클러스터 내 S3 호환 캐시 프록시(MinIO / Garage) 또는 Rust/Bazel Remote Cache**:
   - `actions/cache` 는 기본적으로 GitHub.com 클라우드 Azure Blob을 경유하므로 사내 K8s 클러스터에서는 외부 네트워크 대역폭 병목이 생깁니다.
   - `actions/cache` 호환 오픈소스 서버 또는 Bazel/Turborepo/BuildKit Remote Cache(`type=s3`)를 동일 VPC/클러스터 내 MinIO에 배치하면 10Gbps+ 내부망 속도로 캐시를 복원할 수 있습니다.
2. **`ReadOnlyMany(ROX)` 공유 볼륨으로 대용량 SDK/AI 모델 마운트**:
   - 수십 GB에 달하는 Android NDK, LLVM 툴체인, LLM 테스트 가중치는 매번 다운로드하지 말고 ReadOnlyMany PVC로 모든 Ephemeral Runner Pod에 `/opt/toolchains` 로 읽기 전용 마운트하세요.

---

## 12. Self-Hosted Runner 장애 진단 & 대규모 Fleet 운영

### 12.1 러너 내부 디렉토리 구조 (`_diag`, `_work`) & Systemd 서비스 운영

VM 기반(EC2, Bare-metal) Self-Hosted Runner 장애가 발생했을 때 가장 먼저 확인해야 할 파일 시스템 구조와 로그 경로입니다.

- **`_diag/Runner_<timestamp>.log`**: 러너 프로세스가 GitHub API와 롱폴링 세션을 맺고 Job을 수신·할당받는 수명주기, 네트워크/프록시 에러, 자동 업데이트 이력이 기록됩니다.
- **`_diag/Worker_<timestamp>.log`**: 개별 Job의 Step 파싱, 환경변수 주입, 도커 컨테이너 기동, Post-step 실패 원인이 상세히 기록됩니다.
- **`_work/<repo_name>/<repo_name>`**: 실제 `$GITHUB_WORKSPACE` 경로. 비-Ephemeral VM 러너는 이전 Job의 빌드 잔여물이나 `chmod 000` 파일이 남을 수 있으므로, 워크플로우 시작 전 `actions/checkout` 이 clean 동작을 실패하지 않도록 Pre-job 훅(`ACTIONS_RUNNER_HOOK_JOB_STARTED`)으로 워크스페이스를 초기화해야 합니다.
- **`./svc.sh` & `runsvc.sh`**: Linux systemd 데몬으로 러너를 등록(`sudo ./svc.sh install && sudo ./svc.sh start`)하면, `runsvc.sh` 가 러너 프로세스의 종료 코드를 감시해 업데이트(`exit code 2`)나 일시 종료 시 자동으로 재시작합니다.
- **자동 업데이트 충돌 (`--disableupdate`)**: Packer/Golden Image로 불변 VM을 구워서 오토스케일링하는 환경에서 러너가 스스로 바이너리를 업데이트하면 이미지 드리프트나 디스크 풀(Full)이 발생할 수 있습니다. 단, `--disableupdate` 를 켜면 **GitHub가 요구하는 최소 러너 버전 미만으로 떨어질 때 Job 할당이 거부**되므로, 주간 Golden Image 재빌드 파이프라인을 반드시 병행해야 합니다.

### 12.2 Registration Token vs Removal Token vs JIT Config 수명주기

| 방식 | API 엔드포인트 | 유효 기간 및 재사용성 | 보안 등급 & 권장 사용처 |
| :--- | :--- | :--- | :--- |
| **Registration Token** (구형) | `POST /orgs/{org}/actions/runners/registration-token` | **1시간 만료**, 만료 전까지 여러 러너 등록에 재사용 가능 | **비권장** (토큰 유출 시 1시간 내 악성 러너 다수 등록 위험) |
| **Removal Token** | `POST /orgs/{org}/actions/runners/remove-token` | **1시간 만료**, 호스트에서 `./config.sh remove` 수행 시 사용 | 장기 실행 VM 폐기(Decommission) 시 사용 |
| **JIT Config** (`generate-jitconfig`) | `POST /orgs/{org}/actions/runners/generate-jitconfig` | **1회성(Single-use)**, 즉시 Ephemeral 러너로 바인딩 | **엔터프라이즈 표준** (ARC v2 및 AWS Lambda/EC2 오토스케일러) |

### 12.3 Label Routing & Runner Groups 접근 경계 매트릭스

워크플로우의 `runs-on:` 은 지정된 **모든 라벨을 동시에(AND 조건) 보유한 러너**에만 할당됩니다.

```yaml
# linux, self-hosted, x64, gpu-a100 네 가지 라벨을 모두 가진 러너에만 스케줄링
runs-on: [self-hosted, linux, x64, gpu-a100]
```

- **조직(Organization) Runner Group 보안 거버넌스**:
  - 조직 관리자는 *Settings → Actions → Runner groups* 에서 특정 러너 그룹에 접근할 수 있는 리포지토리를 **`Selected repositories`** 로 엄격히 제한해야 합니다.
  - **절대 금지 규칙 (`Allow public repositories = OFF`)**: 퍼블릭 리포지토리에서 Self-Hosted 러너 사용을 허용하면, 외부 악의적 사용자가 포크 PR(또는 `workflow_dispatch`/리뷰 트리거 악용)을 통해 사내 VPC 내부에 위치한 Self-Hosted 러너 위에서 임의 코드를 실행하고 AWS Instance Metadata(`169.254.169.254`)나 사내 DB로 피벗(Pivot)할 수 있습니다!

---

## 13. 엔터프라이즈 거버넌스, 과금 최적화 & 관측성(Observability)

### 13.1 GHEC vs GHEC with Data Residency (`*.ghe.com`) vs GHES

| 비교 항목 | GitHub Enterprise Cloud (GHEC) | GHEC with Data Residency | GitHub Enterprise Server (GHES) |
| :--- | :--- | :--- | :--- |
| **호스팅 주체** | GitHub 멀티테넌트 SaaS (`github.com`) | GitHub SaaS **전용 리전 격리** (`<company>.ghe.com`, EU/US/AU/JP 등) | 고객사 온프레미스 또는 프라이빗 VPC 내 직접 설치·패치 |
| **데이터 저장 위치** | 기본 미국(US) 중심 글로벌 인프라 | 코드·이슈·**Actions 로그 및 아티팩트 모두 지정 리전에 고정 저장** | 100% 고객사 스토리지 (S3/Azure Blob/MinIO 연결) |
| **GitHub-Hosted 러너** | 기본 제공 (Larger Runners & Private Networking 포함) | 리전 내 Hosted Runners 제공 (지정된 지리적 경계 유지) | 기본 미제공 (Self-Hosted / ARC 필수, 단 *GitHub-hosted runners for GHES* 연결 옵션 별도 지원) |
| **시험 선택 기준** | 일반 엔터프라이즈 SaaS, 운영 부담 최소화 | **GDPR 등 법적 데이터 주권 규제**가 있지만 서버 직접 운영은 원치 않을 때 | **완전 폐쇄망(Air-gapped)** 또는 온프레미스 물리 제어 필수 시 |

### 13.2 Actions Usage Metrics, Performance Telemetry & OpenTelemetry 통합

대규모 조직에서 CI 비용과 병목 구간을 정량적으로 추적하려면 단순 UI 확인을 넘어 메트릭 파이프라인을 구축해야 합니다.

1. **Actions Usage & Performance Metrics (REST API / UI)**:
   - **Organization Actions Performance Metrics**: 워크플로우별 평균 실행 시간, P95 실행 시간, **큐 대기 시간(Queue Time: `queued` → `in_progress`)**, 실패율(Failure Rate)을 집계하여 어느 러너 그룹에 병목(Queue Time 급증)이 있는지 식별합니다.
   - **Billing Usage API (`GET /organizations/{org}/settings/billing/actions`)**: Linux(1x), Windows(2x), macOS(10x), Larger Runner 분당 과금 소진 추이를 모니터링해 월말 예산 초과를 방지합니다.
2. **OpenTelemetry (OTLP) Trace Export 패턴**:
   - GitHub Actions는 Job/Step 메타데이터를 Webhook(`workflow_job`, `workflow_run`)으로 실시간 전송합니다.
   - `otel-export-trace-action` 또는 중앙 Webhook Collector(예: Datadog CI Visibility, Grafana Tempo, Honeycomb)를 연결하면 하나의 워크플로우 실행을 Root Span으로, 각 Job과 Step을 Child Span으로 시각화하여 **"전체 18분 파이프라인 중 `docker build` 캐시 미스 구간이 11분을 차지한다"** 는 사실을 즉시 병목 프로파일링할 수 있습니다.

### 13.3 Custom Deployment Protection Rules 실전 게이팅 아키텍처

단순한 사람 승인(Required Reviewers)이나 Wait Timer(최대 30일 고정 대기)를 넘어, 외부 ITSM/관측성 플랫폼의 실시간 상태에 따라 프로덕션 배포를 자동 허용/거부하려면 **Custom Deployment Protection Rules** 를 GitHub App으로 구현합니다.

1. 워크플로우가 `environment: production` Job에 진입하면 GitHub가 등록된 GitHub App의 Webhook URL로 **`deployment_protection_rule` 이벤트**(포함 정보: `deployment_callback_url`, `environment`, `deployment.sha`, `deployment.creator`)를 전송합니다.
2. GitHub App 백엔드는 Webhook을 수신한 뒤:
   - **ServiceNow API** 를 조회해 해당 커밋/릴리스와 연결된 Change Request(`CHG...`)가 `Scheduled` / `Approved` 상태인지 검증하고,
   - **Datadog API** 를 조회해 현재 프로덕션 서비스에 `P1/P2` 활성 인시던트나 Error Budget 소진 알람이 없는지 확인합니다.
3. 검증이 완료되면 GitHub App은 전달받은 `deployment_callback_url` 로 Installation Token과 함께 `{"environment_name": "production", "state": "approved", "comment": "CHG0041298 approved & Datadog SLO healthy"}` 를 POST 합니다(실패 시 `"state": "rejected"`).
4. **감사 및 타임아웃 주의**: 외부 규칙이 응답하지 않으면 배포는 무기한이 아니라 환경 보호 규칙 타임아웃 후 자동 실패하며, 모든 승인/거부 결과와 코멘트는 GitHub Environment **Deployment History** 에 변경 불가 감사 기록으로 남습니다.

### 13.4 Larger Runners, Private Networking & 비용 거버넌스 설계

Self-Hosted 러너 서버를 직접 관리할 운영 인력이 부족하면서도 더 큰 사양(4~64 vCPU, GPU, ARM64)과 고정 IP/사설망 접근이 필요한 엔터프라이즈에서는 **GitHub-Hosted Larger Runners** 가 최적의 대안입니다.

- **고정 IP(Static IP Ranges) & Azure Private Networking**:
  - Larger Runners 그룹에 전용 고정 IP 대역(최대 10개 퍼블릭 IPv4 풀)을 할당해 사내 방화벽 인바운드 Allowlist 에 등록하거나, Azure VNet Injection 을 통해 GitHub-Hosted 러너가 사내 Private Subnet 내부로 직접 NIC를 연결해 외부 인터넷 경유 없이 Private EKS/RDS에 배포할 수 있습니다.
- **ARM64 & GPU 가속 러너 + 오토스케일링 상한**:
  - `ubuntu-24.04-arm` 또는 엔터프라이즈 Larger Runner (`runs-on: my-arm64-runner`)를 사용하면 AWS Graviton 기반 멀티아키텍처 Docker 이미지를 QEMU 에뮬레이션 없이 네이티브 속도로 빌드할 수 있습니다(에뮬레이션 대비 5~10배 빠름).
  - **과금 폭주 방지 (`maximum_concurrency`)**: Larger Runners 는 월간 포함 무료 분(Included Minutes)에서 차감되지 않고 **사용한 만큼 별도 종량제(Pay-as-you-go)로 과금**됩니다. 따라서 러너 정의 시 최대 동시 실행 상한(`Max concurrency`)을 설정하고, 조직 Billing 설정에서 **Actions Spending Limit** 을 월간 예산에 맞게 하드 캡(Hard Cap)으로 걸어야 무한 매트릭스/루프 사고로 인한 청구서 쇼크를 예방할 수 있습니다.

### 13.5 엔터프라이즈 대규모 마이그레이션 & 트러블슈팅 의사결정 표

| 상황 / 장애 시나리오 | 근본 원인 | 엔터프라이즈 권장 해결책 |
| :--- | :--- | :--- |
| ARC v2 에서 워크플로우 `services: postgres` 실행 시 볼륨/네트워크 실패 | `containerMode.type: kubernetes-novolume` 로 설정되어 형제 컨테이너 간 `/_work` 공유 불가 | Docker 빌드가 필요하면 `dind`, 특권 모드 금지가 우선이면 `kubernetes` + `RWX` 스토리지(EFS) 구성 |
| Self-Hosted VM 러너 재부팅 후 `Offline` 상태로 돌아오지 않음 | `./run.sh` 를 포그라운드로만 실행하고 systemd 서비스로 미등록 | `sudo ./svc.sh install && sudo ./svc.sh start` 로 `runsvc.sh` 데몬화 |
| Public 리포지토리에서 Self-Hosted 러너 사용 요청 | 외부 포크 PR 이 사내 VPC 내부 러너에서 악성 코드 실행 가능 | **절대 불허** (`Allow public repositories = OFF` 유지, Public 리포는 GitHub-Hosted 만 사용) |
| GHEC 조직에서 GDPR 감사로 Actions 로그·아티팩트 EU 저장 요구 | 기본 `github.com` 멀티테넌트 스토리지가 미국 리전 기반 | **GHEC with Data Residency** (`*.ghe.com` EU 테넌트) 도입 및 리전 내 Hosted/ARC 러너 배치 |
| `Deployment` 가 `Waiting` 상태에서 30분 이상 멈춤 | Environment Required Reviewers 미승인 또는 Custom Deployment Protection Rule 콜백 미수신 | GitHub App Webhook 서버 로그 확인 및 외부 ITSM(ServiceNow) 콜백 타임아웃 알림 연동 |

### 13.6 엔터프라이즈 배포 동결(Freeze Window) & GitOps Drift 복구 패턴

블랙프라이데이·연말 결산처럼 프로덕션 변경이 금지되는 **Change Freeze Window** 기간 동안 CI 빌드·테스트는 계속 허용하되 프로덕션 배포만 자동 차단하려면 두 가지 메커니즘을 결합합니다.

1. **Custom Deployment Protection Rule 기반 자동 거부(Auto-Reject)**:
   - `environment: production` 배포 직전 호출되는 GitHub App Webhook 핸들러가 사내 캘린더/ITSM API(또는 Change Freeze 설정 테이블)를 조회해 동결 기간 중이면 즉시 `"state": "rejected"`, `"comment": "Production change freeze active until 2026-01-02"` 콜백을 전송합니다.
   - 긴급 핫픽스 예외가 필요하면 티켓 승인자 또는 비상 라벨(`emergency-hotfix`)이 붙은 PR만 별도 검증을 거쳐 승인합니다.
2. **Pull-Based GitOps Self-Healing & Drift 감사**:
   - Argo CD 의 `selfHeal: true` 와 `prune: true` 를 활성화하면 누군가 `kubectl edit` 로 클러스터 상태를 수동 변경(Drift)하더라도 3분 이내에 GitOps 저장소의 선언적 상태(`main`)로 자동 복원됩니다.
   - 동시에 GitHub Actions 정례 스케줄(`cron`) 워크플로우로 `argocd app list --output json` 의 `OutOfSync` 상태를 슬랙으로 경보하고, 모든 프로덕션 이미지 태그를 `@sha256:` 불변 다이제스트로 고정해 환경 간 해시 불일치를 영구 차단합니다.
