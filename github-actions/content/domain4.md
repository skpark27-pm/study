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
