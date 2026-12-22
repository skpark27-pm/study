# 📖 GitHub Actions (GH-200) & GitOps 대백과 용어사전

> **38개 핵심 아키텍처 · 보안 · CI/CD · GitOps 개념을 정의 → 동작 원리 → 실전 YAML/CLI → 시험/운영 함정 순서로 집대성한 대백과 사전입니다.**

---

## 1. 트리거 · 이벤트 & 제어 흐름 (Triggers & Control Flow)

### `pull_request` vs `pull_request_target`
- **핵심 정의**: PR 이벤트로 워크플로우를 실행하는 두 트리거로, 실행 컨텍스트와 권한 모델이 정반대입니다.
- **동작 원리**: `pull_request`는 포크 PR의 병합 커밋에서 Read-only `GITHUB_TOKEN`과 Secrets 차단 상태로 실행됩니다. 반면 `pull_request_target`은 **베이스 브랜치(`main`) 컨텍스트**에서 쓰기 권한 토큰과 Secrets 접근이 열린 채 실행됩니다.
- **실전 예시**:
  ```yaml
  on:
    pull_request:
      branches: [main]
      paths: ['src/**', 'package.json']
  ```
- **실전/시험 함정**: `pull_request_target`에서 `actions/checkout`에 `ref: ${{ github.event.pull_request.head.sha }}`를 넘겨 포크 코드를 실행하면 **Pwn Request** 치명적 보안 사고로 Secrets가 탈취됩니다.

### `workflow_dispatch`
- **핵심 정의**: GitHub UI, REST API 또는 `gh workflow run` CLI로 워크플로우를 **수동 실행**할 수 있게 하는 트리거입니다.
- **동작 원리**: `inputs:` 블록으로 `choice`, `boolean`, `string`, `environment` 타입의 입력 파라미터를 정의해 `${{ inputs.env }}`로 참조합니다.
- **실전 예시**:
  ```yaml
  on:
    workflow_dispatch:
      inputs:
        target_env:
          type: choice
          options: [staging, production]
          required: true
  ```
- **실전/시험 함정**: `workflow_dispatch`를 새로 추가한 워크플로우 파일이 **기본 브랜치(`main`)에 아직 병합되지 않았다면** GitHub Actions UI에 'Run workflow' 버튼이 나타나지 않습니다.

### `workflow_call` (Reusable Workflow)
- **핵심 정의**: 다른 워크플로우의 **Job 단위(`jobs.<id>.uses`)** 로 호출할 수 있는 중앙 관리형 재사용 워크플로우 트리거입니다.
- **동작 원리**: 다중 Job, 자체 `runs-on`, Environment 승인 게이트, `outputs`, `secrets` 전달을 지원하며 `workflow_call` 파일은 반드시 `.github/workflows/` 아래에 위치해야 합니다.
- **실전 예시**:
  ```yaml
  jobs:
    call-deploy:
      uses: my-org/shared-ci/.github/workflows/deploy.yml@<40-char-sha>
      secrets: inherit
  ```
- **실전/시험 함정**: `secrets: inherit`는 **같은 Enterprise/Organization 내부** 호출에서만 권장되며, 서로 다른 조직 간 호출에서는 필요한 시크릿만 명시적으로 매핑해야 합니다. 또한 Reusable Workflow 내부의 Job에서 또 다른 Reusable Workflow를 호출할 때는 최대 중첩 깊이(4단계) 제한이 있습니다.

### `workflow_run`
- **핵심 정의**: 선행 워크플로우가 완료(`completed`)되거나 요청(`requested`)되었을 때 연쇄 실행되는 트리거입니다.
- **동작 원리**: 포크 PR이 `pull_request`(저권한)에서 테스트와 아티팩트를 생성한 뒤, `workflow_run`이 기본 브랜치 컨텍스트에서 아티팩트를 검증해 안전하게 라벨/코멘트/배포를 수행하는 **권한 분리 패턴**에 사용됩니다.
- **실전/시험 함정**: `workflow_run`은 트리거 대상 워크플로우가 **기본 브랜치(`main`)** 에 존재해야만 동작하며, 피처 브랜치에 있는 워크플로우 변경만으로는 트리거되지 않습니다.

### `concurrency` (`group` & `cancel-in-progress`)
- **핵심 정의**: 동일 그룹 키를 가진 워크플로우 또는 Job의 동시 실행을 제어하는 동시성 잠금 블록입니다.
- **동작 원리**: `cancel-in-progress: true`는 같은 그룹의 이전 실행을 즉시 취소하고 최신 실행만 남깁니다. `false`는 이전 실행이 끝날 때까지 대기열(Pending)에 세웁니다.
- **실전 예시**:
  ```yaml
  concurrency:
    group: ci-${{ github.workflow }}-${{ github.ref }}
    cancel-in-progress: ${{ github.ref != 'refs/heads/main' }}
  ```
- **실전/시험 함정**: 운영 배포나 Terraform `apply` Job에 `cancel-in-progress: true`를 설정하면 진행 중이던 인프라 변경이 강제 중단되어 State Lock 잔류 및 장애를 유발합니다.

### `paths` / `paths-ignore` & `branches`
- **핵심 정의**: 푸시나 PR에서 변경된 파일 경로 또는 대상 브랜치를 필터링해 불필요한 CI 실행을 방지하는 조건입니다.
- **동작 원리**: `paths`와 `paths-ignore`는 같은 이벤트 블록에서 **동시에 사용할 수 없으며**, 모노레포에서 특정 서비스 디렉토리 변경 시에만 해당 파이프라인을 실행할 때 핵심적입니다.
- **실전/시험 함정**: 브랜치 보호 규칙(Branch Protection)에서 **Required Status Check**로 지정된 워크플로우가 `paths:` 필터 때문에 아예 실행되지 않으면(Skipped가 아니라 미트리거), PR이 영구적으로 **Expected — Waiting for status to be reported** 상태로 막힙니다!

---

## 2. 워크플로우 구문 · 표현식 & Job 제어 (Syntax & Expressions)

### `needs` (Job Dependency DAG)
- **핵심 정의**: Job 간의 실행 순서와 의존성 방향 비순환 그래프(DAG)를 정의하는 키워드입니다.
- **동작 원리**: 기본값으로 `needs: [build, lint]`에 나열된 선행 Job이 모두 `success`해야 후속 Job이 시작되며, 하나라도 실패하면 후속 Job은 자동 `skipped` 됩니다.
- **실전 예시**:
  ```yaml
  deploy:
    needs: [build, test]
    if: always() && needs.build.result == 'success'
  ```
- **실전/시험 함정**: `needs`로 연결된 선행 Job이 실패했을 때 알림/정리 Job을 실행하려면 `if: failure()`만으로는 부족할 수 있으며, `always()` 또는 `!cancelled()`와 `needs.<job>.result`를 정확히 조합해야 합니다.

### Status Check Functions (`success()`, `failure()`, `always()`, `cancelled()`)
- **핵심 정의**: Step 또는 Job의 `if:` 조건식에서 이전 단계의 성공/실패/취소 여부를 판단하는 내장 함수입니다.
- **동작 원리**: `if:`를 생략하면 암묵적으로 `success()`가 적용됩니다. `always()`는 **취소(Cancelled)된 경우에도 실행**되므로, 취소 시에는 건너뛰고 싶다면 `!cancelled()`를 사용해야 합니다.
- **실전/시험 함정**: Step의 `if: failure()`는 **같은 Job 내 이전 Step 중 하나라도 실패**했을 때 참이 되며, 이전 Job의 실패를 보려면 Job 레벨에서 `if: failure()` 또는 `needs.prev.result == 'failure'`를 써야 합니다.

### `strategy.matrix` (`fail-fast` & `max-parallel`)
- **핵심 정의**: OS, 런타임 버전, 테스트 샤드 등의 조합을 자동으로 확장해 다수의 병렬 Job을 생성하는 매트릭스 전략입니다.
- **동작 원리**: `include`(추가 조합/변수 주입)와 `exclude`(특정 조합 제외)로 세밀하게 조정합니다. `fail-fast` 기본값은 `true`로, 조합 중 하나가 실패하면 나머지 진행 중인 매트릭스 Job을 모두 즉시 취소합니다.
- **실전 예시**:
  ```yaml
  strategy:
    fail-fast: false
    max-parallel: 4
    matrix:
      os: [ubuntu-latest, macos-latest]
      node: [20, 22]
  ```
- **실전/시험 함정**: 모든 OS/버전의 실패 로그를 한 번에 수집해야 하는 호환성 테스트에서는 반드시 `fail-fast: false`를 명시해야 중간 취소를 막을 수 있습니다.

### `outputs` (Job 간 데이터 전달)
- **핵심 정의**: 한 Job에서 계산한 동적 값을 다른 후속 Job으로 전달하는 공식 메커니즘입니다.
- **동작 원리**: Step 내부에서 `$GITHUB_OUTPUT` 파일에 `key=value`를 기록하고, Job의 `outputs:` 섹션에 `${{ steps.<id>.outputs.key }}`를 매핑한 뒤, 후속 Job(`needs: job1`)에서 `${{ needs.job1.outputs.key }}`로 읽습니다.
- **실전 예시**:
  ```yaml
  - id: meta
    run: echo "version=1.2.3" >> "$GITHUB_OUTPUT"
  ```
- **실전/시험 함정**: 구식 워크플로우 문법인 `::set-output name=...::...`는 **보안/유지보수 사유로 deprecated(사용 중단)** 되었으며 반드시 `>> "$GITHUB_OUTPUT"`을 사용해야 합니다.

### `$GITHUB_ENV` & `$GITHUB_PATH`
- **핵심 정의**: 같은 Job 내 후속 Step들이 공유할 환경변수와 실행 파일 검색 경로(`PATH`)를 등록하는 특수 환경 파일입니다.
- **동작 원리**: `echo "MY_VAR=val" >> "$GITHUB_ENV"`를 실행하면 해당 Step 자체에는 즉시 반영되지 않지만, **같은 Job의 다음 Step부터** 전역 환경변수로 자동 주입됩니다. 여러 줄 값은 EOF 구분자(`<<EOF`)를 사용합니다.
- **실전/시험 함정**: `$GITHUB_ENV`는 **단일 Job 스코프**에만 유효하며, 다른 Job으로는 절대 전달되지 않습니다(Job 간 전달은 `outputs` 사용).

### `GITHUB_STEP_SUMMARY`
- **핵심 정의**: 워크플로우 실행 요약(Summary) 페이지에 리치 마크다운 리포트, 표, 테스트 결과를 직접 렌더링하는 환경 파일입니다.
- **동작 원리**: `cat report.md >> "$GITHUB_STEP_SUMMARY"`로 기록하면 Job 완료 후 Actions UI 하단에 시각적 리포트가 표시됩니다(Step당 최대 1MB).
- **실전/시험 함정**: 로그 콘솔(`echo`)과 달리 마크다운 테이블·체크박스·링크가 깔끔하게 렌더링되므로 보안 스캔이나 Terraform Plan 요약 보고서에 최적입니다.

### `continue-on-error` & `timeout-minutes`
- **핵심 정의**: Step/Job 실패 시 전체 파이프라인 중단을 막는 옵션(`continue-on-error: true`)과 무한 대기 과금을 막는 시간 제한(`timeout-minutes`)입니다.
- **동작 원리**: 기본 Job 타임아웃은 **360분(6시간)** 입니다. 네트워크 행(Hang)이 걸린 Job이 6시간 동안 러너 분을 소진하지 않도록 실무에서는 `timeout-minutes: 15`처럼 짧게 설정합니다.
- **실전/시험 함정**: `continue-on-error: true`가 설정된 Step이 실패하면 Step의 `outcome`은 `failure`지만 `conclusion`은 `success`로 처리되어 Job 전체는 성공으로 간주됩니다.

---

## 3. 액션 개발 · 캐싱 & 아티팩트 (Actions, Caching & Artifacts)

### Composite Action vs JavaScript Action vs Docker Action
- **핵심 정의**: 커스텀 GitHub Action(`action.yml`)을 구현하는 3가지 아키텍처 유형입니다.
- **동작 원리**:
  - **Composite (`using: 'composite'`)**: 여러 셸 `run:` 스텝과 다른 `uses:` 액션을 YAML로 묶은 경량 패키지(OS 무관, 각 `run:`마다 **`shell:` 명시 필수**).
  - **JavaScript (`using: 'node20'`)**: Node.js 런타임에서 직접 실행되어 Linux/macOS/Windows 모두 가장 빠르게 동작.
  - **Docker (`using: 'docker'`)**: 특정 OS/바이너리 환경을 컨테이너로 완벽히 패키징(**Linux 러너에서만 실행 가능**).
- **실전/시험 함정**: Composite Action은 **`secrets` 컨텍스트에 직접 접근할 수 없으며** 반드시 호출 측에서 `inputs:`로 전달받아야 합니다.

### `actions/cache` & Cache Hit/Miss 규칙
- **핵심 정의**: 의존성 디렉토리(`~/.npm`, `~/.cache/pip`, `~/.cargo`)를 저장해 빌드 속도를 높이는 캐시 액션입니다.
- **동작 원리**: `key`로 정확히 일치(Exact Match)하는 캐시를 찾고, 실패 시 `restore-keys` 접두사로 부분 일치(Partial Match)를 찾습니다. **캐시는 불변(Immutable)** 이며, 리포지토리당 기본 **10 GB** 용량 한도(7일 미접근 시 자동 삭제)를 가집니다.
- **실전 예시**:
  ```yaml
  - uses: actions/cache@5a3ec84eff668545956fd18022155c47e93e2684 # v4.2.3
    with:
      path: ~/.npm
      key: ${{ runner.os }}-npm-${{ hashFiles('**/package-lock.json') }}
      restore-keys: |
        ${{ runner.os }}-npm-
  ```
- **실전/시험 함정**: 피처 브랜치에서 만든 캐시는 **같은 브랜치 또는 기본 브랜치(`main`)에서만** 접근 가능하며, 다른 피처 브랜치에서는 보안상 캐시를 읽을 수 없습니다.

### `actions/upload-artifact` & `download-artifact`
- **핵심 정의**: 한 워크플로우 실행(Run) 내에서 **서로 다른 Job 간**에 빌드 산출물(바이너리, 테스트 리포트, Docker tar)을 공유하거나 보관하는 액션입니다.
- **동작 원리**: `upload-artifact` v4부터는 업로드가 끝나는 즉시 불변 아티팩트로 확정되며 동일 Run의 후속 Job이나 UI에서 다운로드할 수 있습니다(기본 보관 90일, `retention-days`로 조정 가능).
- **실전/시험 함정**: `cache`는 재빌드 가능한 의존성 속도 향상용(없어도 빌드 가능해야 함)이고, `artifact`는 실제 빌드 결과물이나 테스트 리포트를 다음 Job/배포로 넘기는 용도입니다.

### `hashFiles()` Expression Function
- **핵심 정의**: 지정한 Glob 패턴 파일들의 SHA-256 해시를 계산해 캐시 키나 조건 분기에 활용하는 내장 함수입니다.
- **동작 원리**: `hashFiles('**/package-lock.json')`은 락파일 내용이 1바이트라도 바뀌면 새 해시를 반환해 자동으로 캐시를 무효화(Cache Busting)합니다.
- **실전/시험 함정**: 일치하는 파일이 하나도 없으면 빈 문자열(`""`)을 반환합니다.

### Service Containers (`services:`)
- **핵심 정의**: Job 실행 동안 같은 네트워크 브리지(또는 `localhost`) 위에서 Postgres, Redis, MySQL 같은 백엔드 의존성 컨테이너를 함께 띄워 통합 테스트를 수행하는 기능입니다.
- **동작 원리**: Job이 `runs-on: ubuntu-latest`에서 실행될 때 Job 자체도 컨테이너(`container:`) 안이면 서비스 이름으로 통신하고, 호스트 VM에서 돌면 `ports: ['5432:5432']`를 매핑해 `localhost:5432`로 접속합니다.
- **실전/시험 함정**: DB 컨테이너가 기동 직후 아직 연결 준비가 안 될 수 있으므로 `options: >- --health-cmd pg_isready --health-interval 10s --health-retries 5` 헬스체크 옵션을 반드시 추가해야 테스트 플래키(Flaky)를 막을 수 있습니다.

---

## 4. OIDC · 보안 & 공급망 방어 (Security & Supply Chain)

### `GITHUB_TOKEN` & Minimum `permissions:`
- **핵심 정의**: 워크플로우 실행 시 GitHub가 자동 발급·만료시키는 리포지토리 범위 단기 인증 토큰입니다.
- **동작 원리**: 워크플로우나 Job에 `permissions:`를 하나라도 지정하면 **명시되지 않은 나머지 모든 권한이 자동으로 `none`으로 축소**됩니다.
- **실전 예시**:
  ```yaml
  permissions:
    contents: read
    pull-requests: write
  ```
- **실전/시험 함정**: 기본 `GITHUB_TOKEN`으로 푸시하거나 PR을 생성해도 **재귀 무한 루프 방지를 위해 다른 워크플로우(`push`, `pull_request`)를 트리거하지 않습니다.** 연쇄 트리거가 필요하면 GitHub App 토큰이나 PAT를 써야 합니다.

### OIDC (`id-token: write`) & `sub` Claim
- **핵심 정의**: 정적 클라우드 비밀 키 없이 GitHub OIDC 공급자가 발급한 단기 JWT를 클라우드 IAM STS가 검증해 임시 자격증명을 발급받는 키리스 인증 표준입니다.
- **동작 원리**: `aud`(Audience)와 `sub`(Subject: `repo:<org>/<repo>:environment:<env>` 또는 `ref:refs/heads/main`) 클레임 일치를 검증합니다.
- **실전/시험 함정**: Job에 `environment:`가 지정되면 `sub` 클레임이 `ref:...`에서 `environment:<name>`으로 변경되므로 클라우드 IAM 신뢰 정책을 이에 맞춰야 합니다.

### 40-Character Commit SHA Pinning
- **핵심 정의**: 서드파티 액션의 가변 버전 태그(`@v4`) 대신 불변의 **40자리 Git Commit SHA**로 버전을 고정하는 공급망 보안 표준입니다.
- **동작 원리**: 태그나 브랜치는 원작자 계정 탈취 시 다른 악성 커밋을 가리키도록 덮어쓸 수 있지만, SHA-1/Git 커밋 해시는 내용과 결합되어 변조가 불가능합니다.
- **실전/시험 함정**: Dependabot 설정(`.github/dependabot.yml`)에 `package-ecosystem: "github-actions"`를 추가하면 SHA 핀닝된 액션도 최신 보안 릴리스로 자동 PR 갱신이 가능합니다.

### Script Injection & `env:` Sanitization
- **핵심 정의**: PR 제목, 이슈 본문, 커밋 메시지, 브랜치명 등 외부 입력 컨텍스트(`${{ github.event.* }}`)를 `run:` 셸 스크립트에 직접 삽입할 때 발생하는 임의 명령 실행(RCE) 취약점입니다.
- **동작 원리**: GitHub Actions는 `run:` 실행 전 `${{ ... }}`를 단순 텍스트 치환하므로 공격자가 `;` 또는 `` ` `` 등을 삽입할 수 있습니다. 반드시 **`env:` 환경변수로 먼저 바인딩한 뒤 셸에서 `"$VAR"`로 참조**해야 합니다.
- **실전/시험 함정**: `actions/github-script`를 쓸 때도 `script:` 내부에 `${{ ... }}`를 직접 넣지 말고 `env:`나 `core.getInput` 경유로 안전하게 읽어야 합니다.

### `::add-mask::` & Secret Masking
- **핵심 정의**: 동적으로 생성되거나 외부 API에서 받아온 민감 문자열을 워크플로우 로그에서 `***`로 자동 가리는 워크플로우 커맨드입니다.
- **동작 원리**: `echo "::add-mask::$DYNAMIC_TOKEN"`을 출력하면 이후 모든 로그 출력에서 해당 문자열이 마스킹됩니다.
- **실전/시험 함정**: Base64나 JSON으로 인코딩된 시크릿은 원본 평문만 등록되어 있으면 마스킹되지 않을 수 있으므로, 시크릿을 가공해 출력하거나 디버그 로그(`ACTIONS_STEP_DEBUG`)를 켤 때 주의해야 합니다.

### Environments & Protection Rules
- **핵심 정의**: `staging`, `production` 같은 배포 대상 환경별로 시크릿·변수·승인 게이트·허용 브랜치를 격리하는 거버넌스 기능입니다.
- **동작 원리**: **Required Reviewers**(최대 6명 승인), **Wait Timer**(배포 전 대기), **Deployment Branches and Tags**(예: `main`만 허용) 규칙을 통과해야만 해당 Job이 러너에 할당되고 환경 시크릿이 복호화됩니다.
- **실전/시험 함정**: Private 리포지토리에서 Deployment Environments와 Protection Rules의 전체 기능(특히 Required Reviewers)을 사용하려면 GitHub Team/Enterprise 플랜 등 해당 요건이 충족되어야 합니다(Public 리포는 무료 지원).

### `actions/attest-build-provenance` (SLSA)
- **핵심 정의**: 빌드된 바이너리나 컨테이너 이미지에 대해 Sigstore 기반의 암호화 출처 증명서(SLSA Build Provenance Attestation)를 생성하는 공식 액션입니다.
- **동작 원리**: `attestations: write` 및 `id-token: write` 권한으로 아티팩트 SHA-256 다이제스트와 빌드 워크플로우·커밋 정보를 서명해 GitHub에 저장하며, `gh attestation verify`로 검증합니다.
- **실전/시험 함정**: 변조를 막으려면 태그(`:latest`)가 아닌 불변 이미지 다이제스트(`@sha256:...`)를 `subject-digest`로 전달해야 합니다.

### Dependabot for GitHub Actions
- **핵심 정의**: `.github/workflows/` 내 액션 버전과 SHA를 주기적으로 점검해 최신 보안 패치 PR을 자동 생성하는 봇입니다.
- **동작 원리**: `.github/dependabot.yml`에 `package-ecosystem: "github-actions"`와 `directory: "/"`를 설정합니다.
- **실전/시험 함정**: Dependabot이 생성한 PR은 `github.actor == 'dependabot[bot]'`로 트리거되며, **일반 `pull_request`와 동일하게 포크 PR처럼 Secrets 접근이 제한**되므로 Dependabot 전용 시크릿이나 안전 워크플로우 설계가 필요합니다.

### Workflow Commands (`::error::`, `::warning::`, `::group::`)
- **핵심 정의**: `run:` 스크립트가 표준 출력(`stdout`)을 통해 GitHub Actions 러너 및 PR Diff UI에 어노테이션과 접이식 로그 그룹을 생성하는 제어 구문입니다.
- **동작 원리**: `echo "::error file=app.js,line=10::Syntax error"`를 출력하면 PR의 해당 코드 라인에 인라인 에러 배지가 표시됩니다.
- **실전/시험 함정**: 구식 `::set-env`와 `::set-output`은 보안 취약점으로 차단되었으며 각각 `$GITHUB_ENV`, `$GITHUB_OUTPUT` 파일 리다이렉션으로 대체되었습니다.

---

## 5. 러너 인프라 · ARC & GitOps (Runners, ARC & GitOps)

### GitHub-Hosted Runner vs Larger Runner
- **핵심 정의**: GitHub가 관리하는 일회성 클라우드 VM 러너로, 기본 2-core 외에 고사양(4~96 core, GPU, ARM64) Larger Runner를 제공합니다.
- **동작 원리**: 매 Job 실행 시 깨끗한 스냅샷 VM이 부팅되고 완료 즉시 파기됩니다. Larger Runner는 자동 스케일링과 Static IP Range, Azure Private Networking 연동을 지원합니다.
- **실전/시험 함정**: GitHub-hosted 러너의 디스크 공간(기본 ~14GB SSD 가용)이 대용량 Docker 이미지 빌드 시 부족해질 수 있으므로 필요 시 불필요한 사전 설치 도구 정리 또는 Larger Runner를 사용해야 합니다.

### Self-Hosted Runner & Runner Groups
- **핵심 정의**: 사용자가 직접 관리하는 온프레미스 서버, 클라우드 VM 또는 컨테이너에 Actions Runner 에이전트를 설치해 사내 망 리소스에 접근하는 방식입니다.
- **동작 원리**: 러너가 GitHub로 아웃바운드 HTTPS(443) Long-poll 연결을 맺으므로 사내 방화벽 인바운드 포트를 열 필요가 없습니다. Runner Groups로 리포지토리별 접근 권한을 통제합니다.
- **실전/시험 함정**: 퍼블릭 리포지토리에는 **절대 Self-hosted 러너를 연결하지 않아야** 합니다(외부 PR을 통한 사내 네트워크 침투 위험).

### Ephemeral Runner & ARC (Actions Runner Controller)
- **핵심 정의**: Kubernetes 위에서 Actions 러너를 **일회성(Ephemeral) Pod**로 자동 확장·축소하는 공식 Kubernetes Operator(`actions-runner-controller`)입니다.
- **동작 원리**: Autoscaling Runner Scale Set(`gha-runner-scale-set`)이 GitHub 대기열을 감지해 필요한 만큼만 Pod를 생성하고, 단일 Job 완료 즉시 Pod를 삭제해 교차 오염을 0%로 만듭니다.
- **실전/시험 함정**: Docker 빌드(`docker build`)를 ARC Pod 안에서 실행하려면 Docker-in-Docker(DinD) 사이드카가 필요하지만 특권(`privileged`) 보안 위험이 있으므로 **Kaniko / Buildah / Rootless BuildKit**을 권장합니다.

### Pull-Based GitOps (Argo CD / Flux)
- **핵심 정의**: 외부 CI가 클러스터에 직접 Push(`kubectl apply`)하지 않고, 클러스터 내부 컨트롤러가 Git 저장소의 선언적 매니페스트를 **Pull 방식으로 감시·동기화**하는 CD 아키텍처입니다.
- **동작 원리**: GitHub Actions는 테스트, 이미지 빌드/서명 후 GitOps Config Repo의 이미지 태그만 PR/커밋하고, 클러스터 내 Argo CD / Flux가 변경을 감지해 무중단 배포 및 드리프트 자가 치유(Self-Heal)를 수행합니다.
- **실전/시험 함정**: GitHub Actions에서 직접 `kubectl apply`를 수행하면 클러스터 관리자 `kubeconfig`를 외부 CI에 저장해야 하므로 공격 표면이 넓어지고 수동 변경 드리프트를 감지할 수 없습니다.

### `gh` CLI (`gh run`, `gh workflow`, `gh cache`)
- **핵심 정의**: 터미널이나 자동화 스크립트에서 GitHub Actions 워크플로우를 실행·모니터링·디버깅하는 공식 CLI입니다.
- **동작 원리**: `gh workflow run deploy.yml -f env=prod`, `gh run watch`, `gh run view --log-failed`, `gh cache list` 등으로 UI 없이 전체 파이프라인을 제어합니다.
- **실전/시험 함정**: 워크플로우 내부 스텝에서 `gh` CLI를 실행할 때는 `GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}` 환경변수를 주입해야 인증이 동작합니다.

### Immutable Container Digest (`@sha256:...`)
- **핵심 정의**: 컨테이너 이미지 태그(`:v1.2`나 `:latest`) 대신 빌드 시점에 생성된 암호화 SHA-256 다이제스트로 배포 대상을 고정하는 원칙입니다.
- **동작 원리**: GitHub Actions 빌드 스텝(`docker/build-push-action`)이 반환하는 `outputs.digest`를 GitOps 매니페스트에 기록하면, 레지스트리 내 태그 덮어쓰기 공격과 노드 간 이미지 불일치를 원천 차단합니다.
- **실전/시험 함정**: `:latest` 태그는 Argo CD가 이미지 변경을 감지하지 못하거나 노드마다 서로 다른 이미지 버전을 Pull하는 장애의 주원인입니다.

### GitHub Variables (`vars.*`) vs Secrets (`secrets.*`)
- **핵심 정의**: 암호화 보호가 필요한 민감 정보(`secrets`)와 리전·버전·도메인처럼 평문 노출이 무방한 비민감 설정값(`vars`)을 분리 관리하는 저장소입니다.
- **동작 원리**: `vars.*`는 로그에 마스킹되지 않으므로 디버깅이 쉽고 `if:` 조건식에서도 자유롭게 사용할 수 있습니다. 우선순위는 **Environment > Repository > Organization** 순으로 덮어씁니다.
- **실전/시험 함정**: `secrets.*`는 **`jobs.<id>.if:` 표현식에서 직접 참조할 수 없으며**(`if: ${{ secrets.MY_FLAG == 'true' }}` 문법 에러!), 반드시 `vars.*`를 사용하거나 Step 내부 `env:`로 넘겨야 합니다.

### `GITHUB_TOKEN` vs GitHub App Token vs PAT
- **핵심 정의**: 워크플로우 내에서 GitHub API를 호출할 때 사용하는 3가지 인증 주체입니다.
- **동작 원리**:
  - `GITHUB_TOKEN`: 현재 리포지토리 한정, Job 종료 시 자동 만료, 타 워크플로우 트리거 불가.
  - **GitHub App Installation Token (`actions/create-github-app-token`)**: 특정 개인 계정에 종속되지 않으며 다중 리포지토리(예: GitOps Config Repo) PR 생성 및 연쇄 워크플로우 트리거가 가능한 **엔터프라이즈 권장 표준**.
  - **Fine-grained PAT**: 개인 계정 종속 및 만료 관리 부담으로 개인/소규모 용도 권장.
- **실전/시험 함정**: 직원이 퇴사하면 그 사람의 PAT로 돌던 모든 사내 CI/CD가 멈추므로, 조직 파이프라인의 리포지토리 간 인증에는 반드시 **GitHub App**을 사용해야 합니다.

### Required Status Checks & Merge Queue
- **핵심 정의**: PR이 `main` 브랜치에 병합되기 전에 반드시 통과해야 하는 CI 검사 목록과, 다수 PR의 충돌 없는 순차 통합을 보장하는 병합 대기열입니다.
- **동작 원리**: Merge Queue가 활성화되면 `merge_group` 이벤트가 트리거되어 여러 PR이 합쳐진 가상의 임시 브랜치 상태에서 최종 CI를 통과시킨 뒤 병합합니다.
- **실전/시험 함정**: Merge Queue를 도입할 때는 워크플로우의 `on:` 트리거에 `pull_request`뿐만 아니라 반드시 **`merge_group:`** 을 추가해야 대기열 PR이 무한 대기하지 않습니다.

### `actions/github-script`
- **핵심 정의**: 별도 액션 패키지나 JS 프로젝트를 만들지 않고 워크플로우 YAML 안에서 직접 Node.js Octokit API 스크립트를 실행하는 공식 액션입니다.
- **동작 원리**: 사전 인증된 `github`(Octokit 클라이언트)와 `context` 객체가 자동 주입되어 PR 코멘트 작성, 라벨 부착, 릴리스 노트를 몇 줄의 JS로 처리합니다.
- **실전/시험 함정**: `script:` 내부에서 `${{ github.event.issue.title }}` 같은 외부 입력을 문자열 보간하면 **JavaScript Injection**이 발생하므로 반드시 `context.payload` 객체나 `env:`를 통해 안전하게 읽어야 합니다.

---

## 6. 표현식 함수 · 컨텍스트 & 고급 제어 (Expressions, Contexts & Flow)

### `github.ref` vs `github.ref_name` vs `github.head_ref`
- **핵심 정의**: 워크플로우 실행을 트리거한 Git 참조(브랜치/태그/PR)를 나타내는 3가지 GitHub 컨텍스트 속성입니다.
- **동작 원리**: `github.ref` 는 전체 경로(`refs/heads/main`, `refs/tags/v1.0`, `refs/pull/42/merge`)를 반환하고, `github.ref_name` 은 짧은 이름(`main`, `v1.0`)을 반환합니다. `github.head_ref` 와 `github.base_ref` 는 오직 **PR 이벤트**에서만 값이 채워집니다.
- **실전 예시**: `if: github.ref == 'refs/heads/main'` 또는 `if: startsWith(github.ref, 'refs/tags/v')`
- **실전/시험 함정**: `push` 이벤트에서 `${{ github.head_ref }}` 를 참조하면 항상 빈 문자열(`""`)이 되므로, 브랜치 이름은 `github.ref_name` 으로 읽어야 합니다.

### `fromJSON()` & `toJSON()`
- **핵심 정의**: JSON 문자열을 표현식 객체/배열로 파싱하거나(`fromJSON`), 컨텍스트 객체를 디버깅용 JSON 문자열로 직렬화(`toJSON`)하는 내장 함수입니다.
- **동작 원리**: 이전 Job의 `$GITHUB_OUTPUT` 에 문자열 형태로 넘긴 배열(`'["api","web"]'`)을 다음 Job의 `strategy.matrix` 에서 `fromJSON(needs.plan.outputs.services)` 로 변환해 동적 매트릭스를 생성합니다.
- **실전 예시**: `run: echo '${{ toJSON(github.event) }}'` 로 전체 이벤트 페이로드 구조를 로그로 확인.
- **실전/시험 함정**: `fromJSON` 에 빈 문자열이나 잘못된 JSON이 전달되면 워크플로우가 즉시 실패하므로 선행 Job에서 최소 `[]` 를 보장해야 합니다.

### `outcome` vs `conclusion` (Step 상태)
- **핵심 정의**: 각 Step이 종료된 직후의 실제 성공/실패 여부(`outcome`)와 `continue-on-error` 설정을 반영한 최종 판정(`conclusion`)의 차이입니다.
- **동작 원리**: `continue-on-error: true` 인 Step이 exit code 1로 종료하면 `steps.<id>.outcome` 은 `'failure'` 이지만, `steps.<id>.conclusion` 은 `'success'` 가 되어 후속 단계와 Job 전체가 계속 진행됩니다.
- **실전 예시**: `if: steps.security_scan.outcome == 'failure'` 로 비차단 스캔 실패 시에만 Slack 경고 발송.
- **실전/시험 함정**: `continue-on-error: true` 로 설정된 Step의 실패 여부를 후속 Step에서 감지하려면 `conclusion` 이 아니라 반드시 **`outcome`** 을 확인해야 합니다.

### `merge_group` (Merge Queue 이벤트)
- **핵심 정의**: GitHub Merge Queue가 대기열에 있는 여러 PR을 가상의 임시 브랜치로 묶어 최종 CI를 검증할 때 발생시키는 워크플로우 트리거입니다.
- **동작 원리**: `on: merge_group: types: [checks_requested]` 를 선언하면 대기열 병합 직전 상태의 코드에 대해 모든 필수 테스트가 다시 실행됩니다.
- **실전 예시**: `on: { pull_request: { branches: [main] }, merge_group: { types: [checks_requested] } }`
- **실전/시험 함정**: 리포지토리에서 Merge Queue를 켰는데 워크플로우 YAML에 `merge_group:` 이 없으면 PR이 큐에서 무한 대기합니다.

### `repository_dispatch`
- **핵심 정의**: GitHub 외부 시스템(Jira, Slack, 사내 백오피스)이 REST API(`POST /repos/{owner}/{repo}/dispatches`)를 호출해 워크플로우를 실행하는 외부 웹훅 트리거입니다.
- **동작 원리**: `event_type` 이름으로 워크플로우의 `types:` 필터와 매칭하고, `client_payload` JSON 데이터를 `${{ github.event.client_payload.* }}` 로 전달받습니다.
- **실전 예시**: `on: { repository_dispatch: { types: [trigger-e2e] } }`
- **실전/시험 함정**: `repository_dispatch` 는 항상 리포지토리의 **기본 브랜치(`main`)** 에 있는 워크플로우 파일만 실행할 수 있습니다.

### `actions/checkout` (`fetch-depth` & `persist-credentials`)
- **핵심 정의**: 워크플로우 작업 공간(`$GITHUB_WORKSPACE`)으로 소스 코드를 내려받는 공식 1순위 액션과 핵심 보안/성능 옵션입니다.
- **동작 원리**: 기본값 `fetch-depth: 1` 은 최신 커밋만 얕게(Shallow) 복제해 속도를 높이고, `persist-credentials: true`(기본)는 `.git/config` 에 `GITHUB_TOKEN` 을 기록해 둡니다.
- **실전 예시**: 전체 Git 이력 분석(SonarQube/변경분 diff) 시 `fetch-depth: 0`, 비신뢰 코드 실행 시 `persist-credentials: false`.
- **실전/시험 함정**: `git diff HEAD~1` 이나 `git describe --tags` 가 실패한다면 기본 `fetch-depth: 1` 때문이므로 `fetch-depth: 0` 으로 변경해야 합니다.

### `concurrency` Pending Queue (1 Active + 1 Pending)
- **핵심 정의**: 동일 `concurrency.group` 에 여러 실행 요청이 동시에 몰릴 때 GitHub Actions가 대기열을 관리하는 내부 규칙입니다.
- **동작 원리**: 그룹당 **최대 1개 실행 중(In Progress)** 과 **최대 1개 대기 중(Pending)** 슬롯만 허용합니다. 대기 슬롯이 찬 상태에서 새 실행이 오면 기존 Pending 실행은 자동 취소되고 최신 실행으로 교체됩니다.
- **실전 예시**: `cancel-in-progress: false` 설정 시 3번째 커밋이 들어오면 2번째 대기 빌드는 취소되고 1번째(실행 중) 완료 후 3번째만 실행됩니다.
- **실전/시험 함정**: `cancel-in-progress: false` 가 모든 과거 커밋을 하나도 빠짐없이 순차 실행한다고 착각하기 쉬우나, 실제로는 **가장 최신 1개 대기 슬롯만 유지**합니다.

### Fan-In Gate Job Pattern (매트릭스 Required Check 패턴)
- **핵심 정의**: 동적 매트릭스(`strategy.matrix`)나 `paths` 필터 때문에 체크 이름이 수시로 바뀌는 환경에서 Branch Protection이 깨지지 않게 하는 단일 게이트 Job 설계 패턴입니다.
- **동작 원리**: 매트릭스 Job을 `needs:` 로 묶은 마지막 집계 Job(`if: always()`)을 두고 `needs.<matrix>.result` 를 검증한 뒤, 이 단일 Job 이름만 Branch Protection의 Required Status Check로 등록합니다.
- **실전 예시**: `if: always() && (needs.test.result == 'success' || needs.test.result == 'skipped')`
- **실전/시험 함정**: `paths` 필터로 스킵될 수 있는 워크플로우의 Job을 Required Check로 직접 지정하면 문서만 고친 PR이 영구히 병합 불가 상태에 빠집니다.

### `container:` (Job Container Execution)
- **핵심 정의**: 러너 호스트 VM OS 위에서 직접 실행하는 대신, 지정한 Docker 이미지(예: `node:22-alpine`, `ghcr.io/org/ci:latest`) 내부에서 Job의 모든 Step을 실행하는 키워드입니다.
- **동작 원리**: 러너가 해당 컨테이너를 띄우고 `$GITHUB_WORKSPACE` 를 볼륨 마운트하며, `services:` 컨테이너와 같은 Docker 사용자 정의 브리지 네트워크로 연결해 호스트명(`postgres`) 직접 통신을 지원합니다.
- **실전 예시**: `container: { image: mcr.microsoft.com/playwright:v1.48.0-noble }`
- **실전/시험 함정**: Docker Container Action과 마찬가지로 `container:` 키워드는 **Linux 러너**에서만 지원되며(macOS/Windows 미지원), Alpine 이미지 등 `tar`/`node` 가 없는 이미지는 액션 실행 시 호환성 오류가 날 수 있습니다.

### `defaults.run` (`shell` & `working-directory`)
- **핵심 정의**: 워크플로우 또는 Job 전체의 모든 `run:` 스텝에 공통 기본 셸과 작업 디렉토리를 일괄 지정하는 설정 블록입니다.
- **동작 원리**: 모노레포 하위 디렉토리(`services/billing`)에서 수십 개의 `run:` 명령을 실행할 때 매 Step마다 `cd` 나 `working-directory:` 를 반복하지 않게 합니다.
- **실전 예시**: `defaults: { run: { shell: bash, working-directory: services/billing } }`
- **실전/시험 함정**: `defaults.run` 은 오직 `run:` 스텝에만 적용되며, **`uses:` 로 호출하는 액션 내부나 Reusable Workflow(`workflow_call`)에는 상속되지 않습니다.**

---

## 7. 보안 · 거버넌스 · GHAS & 엔터프라이즈 인프라 심화

### CodeQL & SARIF (`security-events: write`)
- **핵심 정의**: 소스코드의 시맨틱 데이터 흐름을 분석해 취약점을 찾는 GitHub 네이티브 SAST 엔진(CodeQL)과 표준 정적 분석 결과 교환 포맷(SARIF).
- **동작 원리**: `github/codeql-action` 으로 코드를 DB화해 쿼리를 실행하거나, Trivy/Semgrep 같은 서드파티 스캐너가 출력한 `.sarif` 파일을 `upload-sarif` 액션으로 GitHub Security 탭(Code Scanning)에 통합 표시합니다.
- **실전 예시**: PR diff에서 새로 추가된 SQLi 취약점을 라인별 어노테이션으로 즉시 경고하고 병합 차단.
- **실전/시험 함정**: 워크플로우에서 SARIF 결과를 업로드하려면 반드시 `permissions: security-events: write` 권한이 필요합니다.

### Dependency Review Action (`actions/dependency-review-action`)
- **핵심 정의**: PR에서 새로 추가되거나 버전이 올라간 오픈소스 의존성 패키지의 알려진 취약점(CVE)과 금지된 라이선스(GPL 등)를 병합 전에 검사하는 공식 액션입니다.
- **동작 원리**: 베이스 브랜치와 PR 헤드 브랜치의 Dependency Graph 스냅샷을 비교해 **이번 PR에서 새롭게 유입된 위험 패키지**만 정확히 차단합니다.
- **실전 예시**: `fail-on-severity: high` 및 `deny-licenses: GPL-3.0, AGPL-3.0` 설정으로 취약/라이선스 위반 패키지 PR 자동 실패 처리.
- **실전/시험 함정**: 리포지토리 설정에서 **Dependency graph** 기능이 활성화되어 있어야 정상 동작합니다.

### Secret Scanning & Push Protection
- **핵심 정의**: 코드 저장소 내 노출된 API 키·클라우드 시크릿을 탐지(Secret Scanning)하고, 아예 `git push` 단계에서 원격 저장소 반영 자체를 차단(Push Protection)하는 GHAS 핵심 기능입니다.
- **동작 원리**: GitHub가 파트너사(AWS, Azure, GCP, Stripe 등)와 협력해 정의한 정규식·엔트로피 패턴과 일치하는 비밀 키가 푸시 패킷에 감지되면 `GH013: Repository rule violations found` 에러로 푸시를 거절합니다.
- **실전/시험 함정**: 이미 커밋·푸시되어 히스토리에 한 번이라도 올라간 시크릿은 `git commit --amend` 로 지워도 원격 캐시/포크에 남아 있을 수 있으므로 **반드시 해당 키를 즉시 폐기(Revoke) 및 재발급(Rotate)** 해야 합니다.

### Repository Rulesets (vs Legacy Branch Protection)
- **핵심 정의**: 브랜치와 태그(`v*`) 보호 규칙, 커밋 서명 강제, 필수 상태 체크, 선형 히스토리 등을 조직/리포지토리 단위로 계층 적용하는 차세대 거버넌스 모델입니다.
- **동작 원리**: 여러 Ruleset이 동시에 중첩 적용(가장 엄격한 규칙 우선)되며, 운영 적용 전 **Evaluate Mode** 로 실제 차단 영향을 시뮬레이션할 수 있습니다.
- **실전 예시**: 조직 내 모든 리포지토리의 `main` 브랜치와 `v*` 릴리스 태그에 Force-push 금지 및 Signed Commits 강제.
- **실전/시험 함정**: 기존 Branch Protection은 단일 리포 내 브랜치당 1개 패턴만 적용 가능했으나, Rulesets는 **조직 단위 중앙 강제 및 태그 보호**까지 지원합니다.

### Custom Deployment Protection Rules
- **핵심 정의**: Environment 배포 전 기본 리뷰어 승인 외에 Datadog, ServiceNow, Honeycomb 같은 외부 시스템 API를 검증 게이트로 연결하는 기능입니다.
- **동작 원리**: GitHub App이 `deployment_protection_rule` Webhook을 수신해 외부 헬스/티켓 상태를 확인한 뒤 GitHub API로 `approved` 또는 `rejected` 콜백을 보냅니다.
- **실전 예시**: 프로덕션 배포 직전 Datadog에 P1 인시던트가 열려 있으면 자동으로 배포를 보류.
- **실전/시험 함정**: 외부 보호 규칙이 응답하지 않으면 타임아웃까지 배포 Job이 `Waiting` 상태로 대기합니다.

### JIT (Just-In-Time) Ephemeral Self-Hosted Runner
- **핵심 정의**: 클라우드 VM이나 컨테이너 오케스트레이터가 REST API로 **단일 Job 1회 실행 후 자동 만료되는 일회용 Self-Hosted 러너 설정(JIT Config)** 을 동적 생성하는 방식입니다.
- **동작 원리**: 사전 등록된 장기 러너 대신 `generate-jitconfig` API로 얻은 인코딩 설정 문자열을 `./run.sh --jitconfig <encoded>` 에 전달해 기동하고, Job 종료 즉시 인스턴스를 삭제합니다.
- **실전 예시**: AWS EC2 Auto Scaling 또는 Lambda Webhook으로 Job 요청 시마다 새 MicroVM 생성 후 폐기.
- **실전/시험 함정**: 장기 실행형 Self-Hosted 러너에 비해 교차 오염(Cross-job Contamination)과 자격증명 잔류 위험을 원천 제거합니다.

### `ACTIONS_STEP_DEBUG` & `ACTIONS_RUNNER_DEBUG`
- **핵심 정의**: 워크플로우 실패 원인 파악을 위해 러너 내부 진단 로그와 Step 디버그 메시지를 활성화하는 특수 환경/시크릿 플래그입니다.
- **동작 원리**: 리포지토리 Secrets/Variables에 두 값을 `true` 로 등록하거나 UI에서 *Re-run jobs → Enable debug logging* 을 선택하면 API 호출, 캐시 키 해시 과정, 컨텍스트 평가 세부 내역이 출력됩니다.
- **실전 예시**: `actions/cache` 가 왜 미스(Miss)가 나는지 정확한 키 문자열과 브랜치 스코프 로그 확인.
- **실전/시험 함정**: 디버그 로그 활성화 시 평소보다 훨씬 방대한 내부 상태가 출력되므로 문제 해결 후에는 전역 변수를 반드시 비활성화해야 합니다.

### `GITHUB_STEP_SUMMARY` & Job Summary Markdown
- **핵심 정의**: 각 Step에서 생성한 마크다운 보고서를 Actions 실행 요약 페이지 상단에 시각적 표·배지·요약으로 렌더링하는 특수 파일 환경변수입니다.
- **동작 원리**: Step 스크립트에서 `echo "### Test Passed" >> "$GITHUB_STEP_SUMMARY"` 처럼 append하면 GitHub UI가 Job 종료 시 자동으로 HTML 마크다운 카드로 표시합니다.
- **실전 예시**: Terraform Plan 변경 리소스 요약(`+3 to add, ~1 to change`) 또는 pytest 커버리지 표 출력.
- **실전/시험 함정**: Step당 최대 **1MB**, Job당 최대 **20개 Step 요약**으로 크기가 제한되므로 대용량 테스트 결과 전체는 `upload-artifact` 로 저장해야 합니다.

### Runner OS Billing Multipliers & `timeout-minutes`
- **핵심 정의**: GitHub-Hosted 러너의 OS별 분당 요금 가중치와 무한 대기 과금을 막기 위한 Job 시간 상한 설정입니다.
- **동작 원리**: 기본 Linux 러너(1x) 대비 Windows는 **2배**, macOS는 **10배** 의 분(Minutes)을 차감합니다. 모든 Job의 기본 `timeout-minutes` 는 **360분(6시간)** 입니다.
- **실전 예시**: iOS 빌드용 `macos-latest` Job에는 반드시 `timeout-minutes: 25` 와 선행 Linux 린트(`needs: lint`)를 걸어 불필요한 10x 과금을 방지.
- **실전/시험 함정**: 테스트 무한 루프(Hang)가 걸린 macOS Job에 타임아웃을 안 걸면 1회 실행에 **360 × 10 = 3,600분** 치 요금이 소진됩니다.

### `actions/cache/restore` & `actions/cache/save`
- **핵심 정의**: 기본 `actions/cache` 의 복원과 저장 단계를 별도 Step으로 분리해 세밀하게 제어하는 하위 액션입니다.
- **동작 원리**: Job 초반에 `restore` 로 캐시를 내려받고, 테스트 실패 시에도 부분 컴파일 캐시를 남기고 싶을 때 `if: always()` 조건과 함께 `save` 를 명시적으로 실행합니다.
- **실전 예시**: 30분짜리 C++/Rust 빌드 중 25분 차에 테스트가 실패해도 컴파일된 아티팩트를 캐시에 보존.
- **실전/시험 함정**: 일반 `actions/cache` 는 **Job이 `success` 로 끝난 경우에만** Post-step에서 캐시를 업로드합니다.

### Organization Actions Policy (`SHA Pinning` 강제)
- **핵심 정의**: 조직/엔터프라이즈 관리자가 소속 모든 리포지토리에서 허용할 서드파티 액션 범위와 버전 고정 규칙을 일괄 강제하는 보안 정책입니다.
- **동작 원리**: *Require actions to be pinned to a full-length commit SHA* 정책을 활성화하면 `@v4` 나 `@main` 처럼 가변 참조를 사용한 워크플로우는 실행 시점에 즉시 차단됩니다.
- **실전 예시**: `actions/*`, `aws-actions/*` 만 화이트리스트에 등록하고 40자리 SHA 핀닝 강제.
- **실전/시험 함정**: Local Action(`./.github/actions/my-action`)과 동일 조직 내부의 일부 설정 예외를 제외하면 외부 퍼블릭 액션은 모두 40자리 SHA가 필요합니다.

### Attestation Verification (`gh attestation verify`) & Sigstore
- **핵심 정의**: 빌드 시점에 생성된 SLSA 출처 증명서(Attestation)가 실제 신뢰할 수 있는 리포지토리·워크플로우·커밋에서 서명되었는지 배포/소비 측에서 암호학적으로 검증하는 절차입니다.
- **동작 원리**: Sigstore Rekor 투명성 로그와 Fulcio 단기 인증서를 기반으로 서명된 OCI 아티팩트/바이너리의 다이제스트를 검증합니다.
- **실전 예시**: 프로덕션 K8s 배포 전 `gh attestation verify oci://ghcr.io/org/app@sha256:... --owner org` 통과 필수화.
- **실전/시험 함정**: 검증 대상이 변조되지 않았음을 입증하려면 반드시 **태그(`:v1.0`)가 아닌 불변 `@sha256:` 다이제스트**를 대상으로 검증해야 합니다.

### GitHub-Hosted Private Networking (Azure VNet / Static IP)
- **핵심 정의**: Self-Hosted 러너 서버를 직접 구축·패치하지 않고도 GitHub-Hosted 러너를 사내 프라이빗 네트워크나 고정 IP 방화벽 정책에 통합하는 엔터프라이즈 기능입니다.
- **동작 원리**: Azure Virtual Network에 NIC를 주입(Azure Private Networking)하거나 Enterprise Larger Runners에 전용 고정 IP 대역을 할당해 사내 리소스 접근을 허용합니다.
- **실전 예시**: 클라우드 인프라 팀 인력 없이 GitHub-Hosted 러너에서 사내 Private EKS/RDS 엔드포인트로 안전하게 마이그레이션 실행.
- **실전/시험 함정**: 고정 IP 및 VNet 주입 기능은 무료 기본 2-core 러너가 아니라 **Enterprise Cloud / Larger Runners** 환경에서 제공됩니다.

---

## 8. 실행 제어 · 모노레포 & 액션 내부 아키텍처

### `$GITHUB_OUTPUT` vs `::set-output::` (Deprecated) & Delimiter Injection
- **핵심 정의**: Step 간 및 Job 간 출력값을 전달하기 위한 공식 파일 커맨드(`$GITHUB_OUTPUT`)와, 보안 취약점(Command Injection)으로 인해 폐기된 구형 stdout 커맨드(`::set-output::`)의 대비 개념입니다.
- **동작 원리**: 러너가 Step마다 생성한 임시 파일 경로(`$GITHUB_OUTPUT`)에 `key=value` 또는 `key<<DELIM` 멀티라인 블록을 기록하면 후속 Step에서 `steps.<id>.outputs.<key>` 로 참조합니다.
- **실전 예시**: 신뢰할 수 없는 PR 본문을 저장할 때는 `DELIM="EOF_$(openssl rand -hex 16)"` 처럼 매번 예측 불가능한 구분자를 생성해 Heredoc으로 기록합니다.
- **실전/시험 함정**: 고정 문자열 `<<EOF` 를 쓰면 입력값에 포함된 `\nEOF\nKEY=evil` 에 의해 **Delimiter Injection** 이 발생하며, 구형 `::set-output::` 은 최신 러너에서 경고를 내거나 비활성화됩니다.

### `actions/checkout` Sparse Checkout (`sparse-checkout` & `ref` Override)
- **핵심 정의**: 거대한 모노레포 전체를 내려받지 않고 지정된 디렉토리만 부분 체크아웃(`sparse-checkout`)하거나, 현재 이벤트와 다른 특정 브랜치/커밋(`ref:`)을 체크아웃하는 옵션입니다.
- **동작 원리**: Git의 sparse-checkout cone 모드를 활성화해 `.github` 나 특정 서비스 폴더만 워킹트리에 전개하여 클론 시간과 디스크 I/O를 획기적으로 줄입니다.
- **실전 예시**: `with: { sparse-checkout: "services/billing\npackages/common", sparse-checkout-cone-mode: true }`.
- **실전/시험 함정**: `workflow_run` 또는 `repository_dispatch` 에서 `ref:` 를 명시하지 않으면 항상 기본 브랜치(`main`)가 체크아웃되므로, 선행 PR 코드를 받으려면 `ref: ${{ github.event.workflow_run.head_sha }}` 를 지정해야 합니다.

### `workflow_run` Privilege Isolation & Artifact Poisoning Defense
- **핵심 정의**: 권한 없는 포크 PR 워크플로우(`pull_request`)가 생성한 아티팩트를 권한 있는 후속 워크플로우(`workflow_run`)가 소비할 때 발생하는 아티팩트 변조(Artifact Poisoning) 공격과 방어 패턴입니다.
- **동작 원리**: 포크 PR이 아티팩트 안에 악성 `.github/` 파일이나 스크립트를 숨겨 업로드할 수 있으므로, 후속 `workflow_run` 은 반드시 격리된 하위 디렉토리(`path: ./untrusted`)에 내려받고 데이터(JSON 수치)만 파싱합니다.
- **실전 예시**: `actions/download-artifact@v4` 에 `run-id: ${{ github.event.workflow_run.id }}` 와 `path: ./pr-meta` 를 지정한 뒤 `jq` 로 숫자 필드만 추출해 PR 코멘트 작성.
- **실전/시험 함정**: `path:` 없이 작업 루트에 바로 다운로드하면 기존 체크아웃 파일이 덮어써지거나 Zip-Slip 경로 탐색 공격을 당할 수 있습니다.

### Required Status Checks & Skipped Job Deadlock
- **핵심 정의**: 리포지토리 Branch Protection 또는 Ruleset 에서 필수로 지정한 상태 체크 Job이 `paths:` 필터 등으로 아예 트리거되지 않아 PR 병합이 영구 차단되는 교착 상태입니다.
- **동작 원리**: 워크플로우 레벨 `on.pull_request.paths` 로 실행 자체가 막히면 GitHub에 체크 결과가 보고되지 않아 `Expected — Waiting for status to be reported` 상태로 멈춥니다. 반면 워크플로우를 실행하고 내부 Job을 `if:` 로 건너뛰면 상태가 `skipped` 로 보고되어 Required Check를 통과합니다.
- **실전 예시**: `dorny/paths-filter` 로 변경 여부를 판별하고 항상 실행되는 단일 `ci-gate` Job만 Required Status Check 로 등록.
- **실전/시험 함정**: 시험에서 "특정 폴더 미변경 시 PR 병합이 안 된다"는 문제가 나오면 1순위로 `paths:` 스킵으로 인한 Required Check 미보고를 의심해야 합니다.

### `dorny/paths-filter` vs Native `paths:` Filter
- **핵심 정의**: GitHub 기본 워크플로우 트리거 필터(`on.push.paths`)와 워크플로우 내부 Step에서 변경 파일 목록을 동적 출력(`true`/`false`)으로 계산하는 서드파티 액션의 비교입니다.
- **동작 원리**: 네이티브 `paths:` 는 YAML 트리거 시점에 워크플로우 실행 여부를 결정하지만, `dorny/paths-filter` 는 체크아웃된 Git diff(또는 GitHub API)를 분석해 서비스별 불리언/배열 아웃풋을 생성해 개별 Job의 `if:` 와 동적 매트릭스를 제어합니다.
- **실전 예시**: 공유 라이브러리 `packages/ui/**` 변경 시 `frontend` 와 `storybook` Job 두 개를 동시에 활성화하고 `backend` Job은 `skipped` 처리.
- **실전/시험 함정**: `dorny/paths-filter` 를 `pull_request` 에서 사용할 때 기본 설정은 GitHub API로 변경 파일을 조회하므로 `fetch-depth: 0` 이 꼭 필요하지 않지만, `push` 나 `merge_group` 에서는 히스토리 비교를 위해 주의가 필요합니다.

### Custom Action `pre` / `main` / `post` Lifecycle & `post-if`
- **핵심 정의**: JavaScript 및 Docker 커스텀 액션의 `action.yml` 에서 본 작업(`main`) 전후의 초기화(`pre`)와 리소스 정리(`post`) 단계를 분리 선언하는 라이프사이클 훅입니다.
- **동작 원리**: Job 시작 시 `pre` 들이 정순으로 실행되고, 모든 메인 스텝이 끝난 뒤 `post` 들이 **역순(LIFO)** 으로 실행됩니다. `post-if: always()` 를 지정하면 메인 Job이 실패·취소되어도 정리 로직이 보장됩니다.
- **실전 예시**: `actions/checkout` 이 `post` 단계에서 `.git/config` 의 임시 인증 토큰을 삭제하고, `actions/cache` 가 `post` 단계에서 캐시를 업로드함.
- **실전/시험 함정**: **Composite Action (`using: 'composite'`)은 자체 `pre:` / `post:` 훅을 지원하지 않는다**는 점이 단골 시험 포인트입니다.

### `@actions/core` & `@actions/github` Toolkit (`octokit.paginate`)
- **핵심 정의**: Node.js 커스텀 액션 개발 시 러너와 상호작용하고 GitHub REST/GraphQL API를 호출하기 위한 공식 TypeScript/JS 라이브러리 모음입니다.
- **동작 원리**: `@actions/core` 는 입력 파싱(`getInput`), 출력(`setOutput`), 마스킹(`setSecret`), 요약 작성(`summary`)을 담당하고, `@actions/github` 는 `github.context` 객체와 인증된 Octokit 클라이언트(`getOctokit`)를 제공합니다.
- **실전 예시**: 150개 파일이 수정된 PR 목록을 조회할 때 `await octokit.paginate(octokit.rest.pulls.listFiles, ...)` 로 전체 페이지를 안전하게 순회.
- **실전/시험 함정**: 러너는 커스텀 JS 액션 실행 시 `npm install` 을 수행하지 않으므로 반드시 `@vercel/ncc` 나 `esbuild` 로 단일 번들(`dist/index.js`)을 만들어 리포지토리에 커밋해야 합니다.

### Problem Matchers (`::add-matcher::` & `::remove-matcher::`)
- **핵심 정의**: 빌드 도구나 린터의 stdout 에러 로그를 정규식으로 파싱해 GitHub PR의 *Files changed* 탭 코드 라인에 인라인 주석(Annotation)으로 띄워주는 워크플로우 커맨드입니다.
- **동작 원리**: 정규식 캡처 그룹(`file`, `line`, `column`, `severity`, `message`)이 정의된 JSON 매처 파일을 `echo "::add-matcher::matcher.json"` 으로 등록하면 이후 스텝 로그가 실시간 파싱됩니다.
- **실전 예시**: 사내 커스텀 컴파일러 또는 Terraform Lint 에러를 PR 코드 리뷰 화면의 정확한 줄 번호에 표시.
- **실전/시험 함정**: 여러 매처가 중복 동작해 오탐 어노테이션이 달리는 것을 막으려면 스텝 종료 후 `if: always()` 와 함께 `::remove-matcher owner=<id>::` 로 해제해야 합니다.

### Docker Action `ENTRYPOINT` vs `args` & `/github/workspace` UID Trap
- **핵심 정의**: Docker 컨테이너 기반 커스텀 액션에서 인자 전달 구조(`ENTRYPOINT` + `args`)와 호스트 워크스페이스 마운트 시 발생하는 파일 소유권(`UID 0`) 충돌 문제입니다.
- **동작 원리**: 러너는 호스트 `$GITHUB_WORKSPACE` 를 컨테이너 내 `/github/workspace` 로 바인드 마운트하고 `action.yml` 의 `args` 를 `Dockerfile` 의 `ENTRYPOINT` 인자로 넘깁니다.
- **실전 예시**: 컨테이너가 `root(UID 0)` 로 `/github/workspace/build` 파일을 생성한 경우 종료 전 호스트 UID(`stat -c '%u:%g' /github/workspace`)로 `chown` 을 실행해 후속 `runner(UID 1001)` 스텝의 권한 오류를 방지.
- **실전/시험 함정**: `Dockerfile` 에 `ENTRYPOINT` 대신 `CMD` 만 선언하면 `action.yml` 의 `args:` 가 의도대로 전달되지 않습니다.

### `shell:` Platform Execution Flags (`bash -eo pipefail` vs `sh` vs `pwsh`)
- **핵심 정의**: `run:` 스텝에서 지정한 `shell:` 값에 따라 러너가 내부적으로 적용하는 에러 감지 및 파이프 실패 전파 플래그 차이입니다.
- **동작 원리**: Linux/macOS 기본 `bash` 는 `-eo pipefail` 이 자동 적용되지만 `sh` 는 `-e` 만 적용되어 파이프(`|`) 중간 실패를 놓칩니다. Windows 기본 `pwsh` 는 `$ErrorActionPreference = 'stop'` 을 넣지만 중간 네이티브 바이너리의 `$LASTEXITCODE` 는 자동 중단되지 않을 수 있습니다.
- **실전 예시**: `cmd_fail | tee build.log` 를 `sh` 셸에서 돌리면 `tee` 성공 때문에 Step이 초록불로 통과하므로 반드시 `shell: bash` 를 명시.
- **실전/시험 함정**: `bash` 기본 실행은 `--noprofile --norc` 이므로 러너 계정의 `~/.bashrc` 환경변수는 자동으로 읽히지 않습니다.

### `[skip ci]` / `[no ci]` Commit Directives & `paths:` Exclusion (`!`)
- **핵심 정의**: 특정 커밋에 대해 CI 워크플로우 트리거를 건너뛰게 하는 커밋 메시지 지시어와, `paths:` 필터 내부에서 특정 경로만 제외하는 부정(`!`) 패턴 문법입니다.
- **동작 원리**: 커밋 메시지에 `[skip ci]`, `[ci skip]`, `[no ci]` 등이 포함되면 `push` 및 `pull_request` 이벤트 트리거가 생략됩니다. 또한 동일 이벤트에 `paths:` 와 `paths-ignore:` 를 같이 쓸 수 없어 `paths: ['src/**', '!src/**/*.md']` 처럼 부정 패턴을 조합합니다.
- **실전 예시**: 문서 오타만 수정한 커밋 끝에 `[skip ci]` 를 추가해 불필요한 30분짜리 E2E 테스트 실행을 생략.
- **실전/시험 함정**: `paths:` 와 `paths-ignore:` 를 같은 이벤트 아래 나란히 적으면 워크플로우 YAML 파싱 에러로 실행 자체가 실패합니다.

---

## 9. 테스트 최적화 · 캐싱 & 고급 공급망 보안

### Test Sharding & Blob Report Merging (`merge-multiple: true`)
- **핵심 정의**: 장시간 소요되는 테스트 스위트를 매트릭스(`shard: [1, 2, 3, 4]`)로 병렬 분할 실행한 뒤, 각 샤드가 생성한 부분 결과(Blob)를 단일 HTML/JUnit 리포트로 통합하는 패턴입니다.
- **동작 원리**: 각 샤드 Job이 고유한 이름(`blob-report-${{ matrix.shard }}`)으로 `upload-artifact@v4` 를 수행하고, `needs:` 로 묶인 후속 `merge-reports` Job이 `pattern: blob-report-*` 및 `merge-multiple: true` 로 내려받아 병합합니다.
- **실전 예시**: 40분 걸리던 Playwright E2E 스위트를 4개 샤드로 10분 만에 끝내고 `playwright merge-reports` 로 통합 리포트 1개 생성.
- **실전/시험 함정**: Artifact v4에서는 모든 샤드가 같은 이름으로 업로드하면 `409 Conflict` 가 발생하므로 반드시 샤드 번호를 이름에 포함해야 합니다.

### Docker Buildx `type=gha` Cache (`mode=min` vs `mode=max` & `scope=`)
- **핵심 정의**: `docker/build-push-action` 이 외부 컨테이너 레지스트리 없이 GitHub Actions Cache API 백엔드에 OCI 빌드 레이어를 직접 저장·복원하는 캐싱 옵션입니다.
- **동작 원리**: `mode=min` 은 최종 타깃 스테이지 레이어만 저장하고, `mode=max` 는 멀티 스테이지 빌드의 모든 중간 Builder 레이어까지 저장합니다. `scope=<name>` 은 같은 리포지토리 내 여러 이미지 빌드가 서로의 캐시를 덮어쓰지 않도록 키 공간을 분리합니다.
- **실전 예시**: `cache-from: type=gha,scope=api-amd64` 및 `cache-to: type=gha,mode=max,scope=api-amd64`.
- **실전/시험 함정**: `scope=` 없이 여러 마이크로서비스에 `mode=max` 를 쓰면 동일 기본 캐시 키가 계속 덮어써지고 10GB 한도를 금방 소진합니다.

### Cache Key Prefix, 10GB LRU Eviction & Branch Scoping
- **핵심 정의**: `actions/cache` 의 리포지토리당 총 10GB 용량 제한, 7일 미사용 자동 만료, LRU(Least Recently Used) 삭제 및 브랜치 간 캐시 접근 격리 정책입니다.
- **동작 원리**: 캐시 탐색 시 현재 브랜치 → 기본 브랜치(`main`) 순으로 정확한 `key` 와 `restore-keys` 접두사를 조회합니다. Feature 브랜치 간에는 캐시가 격리되어 타인의 PR 캐시를 읽거나 `main` 캐시를 덮어쓸 수 없습니다.
- **실전 예시**: `pull_request: types: [closed]` 트리거 시 해당 PR 브랜치 전용 캐시를 `gh cache delete` 로 즉시 삭제해 10GB LRU Thrashing 예방.
- **실전/시험 함정**: Exact `key` 가 히트하면 Post-step에서 재업로드를 건너뛰지만, `restore-keys` 로 부분 히트하면 빌드 종료 시 새 `key` 로 다시 업로드합니다.

### `$RUNNER_TOOL_CACHE` & `actions/setup-*` Built-in Caching
- **핵심 정의**: 러너 로컬 디스크에 사전 설치된 언어 런타임 저장소(`$RUNNER_TOOL_CACHE`, `/opt/hostedtoolcache`)와 공식 `setup-*` 액션의 내장 패키지 매니저 캐싱(`cache: 'npm'|'pip'|'gradle'`)입니다.
- **동작 원리**: `setup-node` 등은 먼저 `$RUNNER_TOOL_CACHE` 에서 요청된 버전을 찾고, 없을 때만 GitHub Releases 에서 다운로드합니다. `cache:` 옵션을 켜면 내부적으로 `actions/cache` 를 자동 호출해 락파일 해시 기반으로 패키지 디렉토리를 캐싱합니다.
- **실전 예시**: `uses: actions/setup-python@v5` 에 `python-version: '3.12'` 와 `cache: 'pip'` 설정.
- **실전/시험 함정**: `setup-*` 의 `cache:` 파라미터는 패키지 의존성(`~/.cache/pip`)만 캐싱하며, Self-Hosted 러너에서 런타임 바이너리 자체의 다운로드를 없애려면 `$RUNNER_TOOL_CACHE` 에 미리 베이크해 두어야 합니다.

### OIDC Custom Subject Claim (`sub`) Template API
- **핵심 정의**: GitHub OIDC 토큰의 기본 `sub` 클레임(`repo:org/repo:ref:...`) 구성을 조직 또는 리포지토리 단위로 커스터마이징하는 REST API 기능입니다.
- **동작 원리**: `PUT /orgs/{org}/actions/oidc/customization/sub` 로 `include_claim_keys` 배열에 `repository_owner_id`, `repository_id`, `job_workflow_ref`, `environment` 등을 지정해 불변 ID 및 호출 워크플로우 경로를 `sub` 문자열에 포함시킵니다.
- **실전 예시**: AWS Cognito 등 `sub` 단일 문자열만 검증 가능한 OIDC 소비자에게 `repository_owner_id` 와 `job_workflow_ref` 를 함께 강제.
- **실전/시험 함정**: 조직 템플릿을 변경하면 기존 클라우드 IAM 신뢰 정책의 `sub` 패턴이 즉시 불일치하므로 전환 전 양쪽 패턴을 동시에 허용해야 합니다.

### `job_workflow_ref` Claim & Reusable Workflow Trust Boundary
- **핵심 정의**: GitHub OIDC JWT 토큰 내에서 "실제로 이 Job을 정의한 워크플로우 파일과 버전(Ref)"을 나타내는 핵심 클레임입니다.
- **동작 원리**: 일반 `workflow_ref` 가 이벤트를 시작한 호출자(Caller) 워크플로우를 가리키는 반면, `job_workflow_ref` 는 호출된 **Reusable Workflow(`workflow_call`)** 의 경로를 가리킵니다.
- **실전 예시**: AWS IAM Trust Policy 조건에 `token.actions.githubusercontent.com:job_workflow_ref` 를 중앙 보안팀의 `org/sec-workflows/.github/workflows/deploy.yml@refs/tags/v2.0` 으로 고정.
- **실전/시험 함정**: `workflow_ref` 만 검증하고 `job_workflow_ref` 를 검증하지 않으면, 개별 서비스 리포지토리가 검증된 중앙 배포 워크플로우를 거치지 않고 자체 작성한 배포 YAML로 동일 IAM Role을 탈취할 수 있습니다.

### Trusted Publishing (NPM / PyPI OIDC Provenance)
- **핵심 정의**: 장기 저장 API 토큰(`NPM_TOKEN`, `PYPI_API_TOKEN`) 대신 GitHub Actions OIDC 토큰(`id-token: write`)으로 PyPI 및 npmjs 레지스트리에 패키지를 안전하게 게시하는 표준 방식입니다.
- **동작 원리**: 패키지 레지스트리에 신뢰할 GitHub 리포지토리·워크플로우·Environment를 사전 등록해 두면, 게시 액션(`pypa/gh-action-pypi-publish`, `npm publish --provenance`)이 단기 OIDC 토큰을 교환해 업로드하고 Sigstore 출처 증명까지 자동 부착합니다.
- **실전 예시**: `permissions: id-token: write` 와 `environment: release` 만으로 Secrets 0개 상태에서 PyPI 패키지 자동 배포.
- **실전/시험 함정**: OIDC Trusted Publisher 등록 시 입력한 워크플로우 파일명(`release.yml`) 또는 Environment 이름의 대소문자·철자가 1글자라도 다르면 `403 Forbidden` 으로 게시가 거부됩니다.

### Dependabot PR `GITHUB_TOKEN` Downgrade & `dependabot-secrets`
- **핵심 정의**: Dependabot이 자동 생성한 PR에서 트리거되는 `pull_request` 워크플로우의 권한 축소 및 전용 시크릿 격리 보안 모델입니다.
- **동작 원리**: Dependabot PR은 포크 PR과 동일하게 간주되어 `GITHUB_TOKEN` 이 `read-only` 로 강등되고 일반 리포지토리 `secrets.*` 접근이 차단되며, 대신 *Settings → Secrets → Dependabot* 에 등록된 `dependabot-secrets` 만 전달됩니다.
- **실전 예시**: 사설 npm 레지스트리에서 의존성 테스트를 돌려야 하는 경우 `NPM_REGISTRY_TOKEN` 을 Dependabot Secrets에 별도 등록.
- **실전/시험 함정**: Dependabot PR 자동 승인을 위해 `pull_request_target` 을 사용할 때는 반드시 `github.actor == 'dependabot[bot]'` 과 `dependabot/fetch-metadata` 를 검증하고 절대 PR 코드를 체크아웃/실행하지 마세요.

### CodeQL Build Modes (`none` / `autobuild` / `manual`)
- **핵심 정의**: `github/codeql-action/init` 실행 시 언어별로 소스코드 정적 분석 데이터베이스(CodeQL DB)를 생성하는 3가지 빌드 전략입니다.
- **동작 원리**: `none` 은 컴파일 없이 소스 구문과 의존성만 직접 추출(JS/TS, Python, Go, Java, C# 등 지원), `autobuild` 는 프로젝트 빌드 파일을 감지해 자동 빌드, `manual` 은 사용자가 `init` 과 `analyze` 사이에 직접 빌드 명령을 실행합니다.
- **실전 예시**: 사설 Maven 서버 인증이나 복잡한 C++ CMake 플래그가 필요한 프로젝트는 `build-mode: manual` 로 커스텀 빌드 후 분석.
- **실전/시험 함정**: `build-mode: none` 을 지원하지 않는 컴파일 언어(C/C++, Swift 등)에 `none` 을 지정하거나 `manual` 모드에서 실제 컴파일 명령을 누락하면 DB 생성 실패로 CodeQL이 중단됩니다.

### SARIF `category:` Collision & Alert Lifecycle
- **핵심 정의**: 다중 언어 또는 모노레포 다중 서비스에서 `codeql-action/analyze` 또는 `upload-sarif` 를 여러 번 호출할 때 결과 식별자(`category:`) 충돌로 기존 보안 경고가 사라지는 현상입니다.
- **동작 원리**: GitHub Code Scanning 은 동일한 `(branch, tool, category)` 로 새 SARIF가 들어오면 이전 스캔의 Alert 목록을 최신 결과로 대체하여, 누락된 Alert를 자동 `Fixed` 처리합니다.
- **실전 예시**: 매트릭스 빌드마다 `category: "/service:${{ matrix.service }}/lang:${{ matrix.lang }}"` 처럼 고유 카테고리를 부여해 Alert가 서로 덮어쓰이지 않도록 격리.
- **실전/시험 함정**: 모노레포에서 `service-a` 와 `service-b` 의 Trivy SARIF를 같은 기본 `category` 로 업로드하면 나중에 끝난 서비스 결과만 Security 탭에 남습니다.

### Secret Scanning Delegated Bypass & Custom Regex Patterns
- **핵심 정의**: GHAS Secret Scanning Push Protection 차단 시 보안 담당자에게 우회 승인 권한을 위임하는 Delegated Bypass 정책과, 사내 전용 비밀 키 형식을 탐지하는 사용자 정의 정규식 패턴입니다.
- **동작 원리**: Custom Pattern 등록 시 정규식 외에 앞뒤 문맥(*Before/After secret*)을 설정하고 **Dry Run** 으로 오탐률을 먼저 검증합니다. Push Protection이 동작하면 개발자가 우회 사유를 제출하고 지정된 보안 팀(Reviewers)이 승인해야 푸시가 완료됩니다.
- **실전 예시**: 사내 결제 키 접두사 `PAY_SECRET_[0-9a-zA-Z]{40}` 를 조직 Custom Pattern 으로 게시하고 Security Team에 Delegated Bypass 할당.
- **실전/시험 함정**: Custom Pattern 생성 직후 바로 Push Protection까지 켜면 과거 코드나 테스트 더미 문자열로 인해 모든 개발자 푸시가 막힐 수 있으므로 반드시 Dry Run 검증 후 활성화해야 합니다.

---

## 10. ARC v2 · 엔터프라이즈 운영 & 텔레메트리

### Deployment Branch Policies & Environment Wait Timer
- **핵심 정의**: GitHub Environment 에 설정하는 보호 규칙 중 배포를 허용할 브랜치/태그 패턴 제한과 승인 전 강제 대기 시간(Wait Timer) 설정입니다.
- **동작 원리**: *Deployment branches and tags* 에서 `Selected branches and tags` (예: `main`, `v*`)를 지정하면 Feature 브랜치 워크플로우가 `environment: production` 시크릿에 접근하는 것을 원천 차단합니다. Wait Timer(0~43,200분, 최대 30일)는 Job 진입 후 지정된 시간 동안 대기한 뒤 다음 단계로 넘깁니다.
- **실전 예시**: `production` 환경에 `main` 브랜치 및 `v*` 태그만 배포 허용 + 스테이징 소크 테스트용 `15분 Wait Timer` + `2인 Required Reviewers` 조합.
- **실전/시험 함정**: `environment:` 보호 규칙 검사는 해당 Job이 시작되기 **직전**에 수행되므로, 대기(`Waiting`) 중인 상태에서는 러너 실행 시간(Minutes)이 과금되지 않습니다.

### ARC Listener (`AutoscalingListener`) & Long-Polling Architecture
- **핵심 정의**: ARC v2(`gha-runner-scale-set`)에서 ScaleSet 당 1개씩 생성되어 GitHub API와 통신하며 Ephemeral 러너 수를 실시간 조절하는 핵심 제어 Pod입니다.
- **동작 원리**: 과거 v1의 Webhook 수신 서버 없이 GitHub Actions Scale Set API로 **아웃바운드 HTTPS Long-Polling** 을 유지해 대기 Job 수에 맞춰 `EphemeralRunnerSet` 레플리카를 즉시 증감합니다.
- **실전 예시**: 인바운드 포트가 전부 닫힌 사내 EKS 클러스터에서 아웃바운드 `443` 프록시만으로 수초 내 자동 스케일링 구현.
- **실전/시험 함정**: 하나의 ScaleSet 이름(`installationName`)을 여러 K8s 클러스터에 동일하게 배포하면 Listener 세션 충돌로 Job 할당 오류가 발생하므로 클러스터마다 고유한 `runnerScaleSetName` 을 부여해야 합니다.

### ARC `containerMode` (`dind` vs `kubernetes` vs `kubernetes-novolume`)
- **핵심 정의**: ARC v2 러너 Pod가 워크플로우의 Docker 빌드 및 `container:` / `services:` 스텝을 실행하는 3가지 런타임 백엔드 모드입니다.
- **동작 원리**: `dind` 는 특권(`privileged: true`) Docker-in-Docker 사이드카를 사용하고, `kubernetes` 는 Job 컨테이너를 형제 Pod로 띄우며 `/_work` 공유를 위해 `ReadWriteMany(RWX)` PV를 요구합니다. `kubernetes-novolume` 은 특권 모드와 RWX 볼륨이 모두 없는 경량 모드입니다.
- **실전 예시**: `privileged` 컨테이너가 금지된 금융권 클러스터에서는 `kubernetes` 모드 + EFS RWX 스토리지 + Kaniko rootless 빌드 조합을 채택.
- **실전/시험 함정**: `kubernetes-novolume` 모드에서 워크플로우 YAML에 `container:` 나 `services:` 를 선언하면 볼륨 마운트 불가로 Job이 즉시 실패합니다.

### Self-Hosted `_diag` Logs (`Runner_*.log` / `Worker_*.log`) & `runsvc.sh`
- **핵심 정의**: Self-Hosted 러너 호스트 내부에 기록되는 이원화된 진단 로그 파일과 systemd 데몬 래퍼 스크립트입니다.
- **동작 원리**: `Runner_*.log` 는 러너 등록, 롱폴링 연결, 자동 업데이트 상태를 기록하고, `Worker_*.log` 는 개별 Job Step 실행과 컨테이너 오류를 기록합니다. `svc.sh` 로 서비스를 설치하면 `runsvc.sh` 가 러너 종료 코드(`exit 2` = 업데이트 재시작)를 감지해 자동 재기동합니다.
- **실전 예시**: 러너가 GitHub UI에서 `Offline` 일 때는 `_diag/Runner_*.log` 에서 TLS 인증서·프록시 오류를 확인하고, 특정 Job만 죽을 때는 `_diag/Worker_*.log` 를 점검.
- **실전/시험 함정**: 비-Ephemeral 장기 VM 러너에서 `--disableupdate` 옵션을 켠 채 이미지 패치를 장기간 방치하면 최소 지원 러너 버전 미달로 Job 수신이 중단됩니다.

### Registration Token vs Removal Token vs JIT Config
- **핵심 정의**: Self-Hosted 러너를 GitHub 조직/리포지토리에 등록·해제하거나 일회용 Ephemeral 러너를 즉시 바인딩할 때 사용하는 3가지 API 토큰 방식입니다.
- **동작 원리**: 구형 Registration/Removal Token은 발급 후 1시간 동안 유효하며 만료 전 다회 재사용이 가능하지만, **JIT Config (`generate-jitconfig`)** 는 단일 Ephemeral 러너를 1회성으로 즉시 인증·기동하는 인코딩 설정 페이로드입니다.
- **실전 예시**: AWS Lambda가 `workflow_job` Webhook을 받아 `generate-jitconfig` API를 호출한 뒤 Spot EC2 유저데이터로 `./run.sh --jitconfig ...` 전달.
- **실전/시험 함정**: 장기 실행 VM 스크립트에 구형 Registration Token 생성 PAT를 박아두면 탈취 시 비인가 악성 러너가 조직 풀에 조용히 등록될 위험이 있습니다.

### Enterprise Runner Visibility & `Allow public repositories` Risk
- **핵심 정의**: 엔터프라이즈 또는 조직 Runner Group에서 어떤 리포지토리가 특정 Self-Hosted 러너 풀을 사용할 수 있는지 통제하는 접근 경계 정책입니다.
- **동작 원리**: *Selected repositories* 로 허가된 프라이빗/인터널 리포지토리에만 러너 그룹을 매핑하고, *Allow public repositories* 옵션은 반드시 비활성화(OFF)하여 외부 PR 코드가 사내 러너에 도달하지 못하게 차단합니다.
- **실전 예시**: 프로덕션 VPC 접근 권한이 있는 `prod-runners` 그룹은 오직 `infra-gitops` 리포지토리와 `main` 브랜치 워크플로우(`Selected workflows`)에만 허용.
- **실전/시험 함정**: 퍼블릭 리포지토리에 Self-Hosted 러너를 열어두면 공격자가 포크 PR을 열어 러너 호스트의 클라우드 메타데이터(`169.254.169.254`)와 사내 네트워크를 탈취할 수 있습니다.

### Larger Runners (Auto-Scaling, Static IP & GPU/ARM64)
- **핵심 정의**: GitHub가 완전 관리형으로 제공하는 고사양(최대 64 vCPU), GPU/ARM64 아키텍처, 자동 스케일링 및 고정 퍼블릭 IP/Azure VNet 연결을 지원하는 유료 Hosted 러너입니다.
- **동작 원리**: 조직/엔터프라이즈 설정에서 OS 이미지, 사양, `Max concurrency`, 고정 IP 여부를 정의하고 `runs-on: <runner-label>` 로 호출하면 수요에 따라 유휴 대기 없이 자동 확장됩니다.
- **실전 예시**: AI 모델 추론 테스트용 GPU 러너와 네이티브 `arm64` Docker 빌드를 자체 K8s 관리 없이 즉시 운영.
- **실전/시험 함정**: Larger Runners는 기본 월간 포함 무료 분(Included Minutes)에서 차감되지 않고 **사용 즉시 종량제 과금**되므로 Spending Limit 및 `Max concurrency` 상한 설정이 필수입니다.

### Fine-Grained PAT vs Classic PAT vs GitHub App Installation Token
- **핵심 정의**: 기본 `GITHUB_TOKEN` 의 단일 리포지토리 한계를 넘어 교차 리포지토리 작업이나 조직 자동화를 수행할 때 사용하는 3가지 인증 자격증명 비교입니다.
- **동작 원리**: Classic PAT는 광범위한 스코프와 소유자 퇴사 시 중단 위험이 있어 비권장됩니다. Fine-grained PAT는 특정 리포·만료일·세분화 권한을 제한할 수 있고, GitHub App은 특정 개인 계정에 종속되지 않는 비인격적 1시간 단기 Installation Token을 발급합니다.
- **실전 예시**: 중앙 CI 봇이 여러 서비스 리포의 GitOps Manifest PR을 생성할 때 `actions/create-github-app-token` 으로 단기 토큰 발급.
- **실전/시험 함정**: **Personal Access Token(Classic/Fine-grained)** 으로 푸시한 커밋이나 생성한 PR은 `GITHUB_TOKEN` 과 달리 **후속 워크플로우를 재귀 트리거**할 수 있으므로 무한 루프 방지에 유의해야 합니다.

### Actions Usage Metrics & OpenTelemetry (OTLP) Performance Telemetry
- **핵심 정의**: 조직의 CI/CD 실행 시간, 실패율, 러너 큐 대기 시간(Queue Time)과 분당 과금 소진량을 분석하고 Step 단위 트레이스로 시각화하는 관측성 체계입니다.
- **동작 원리**: GitHub Actions Performance/Usage Metrics API로 러너 병목(`queued` → `in_progress` 지연)을 집계하거나, `workflow_job` / `workflow_run` Webhook을 OpenTelemetry Collector로 수집해 Job/Step별 Span Waterfall을 생성합니다.
- **실전 예시**: 월말 Billing API 알림과 Datadog CI Visibility 트레이스로 "테스트 샤딩 누락으로 큐 대기 시간이 12분 증가"한 원인을 규명.
- **실전/시험 함정**: GitHub-Hosted 러너에서 실행 시간(Execution Time)은 과금되지만, 러너 할당을 기다리는 큐 대기 시간(Queue Time)은 과금되지 않습니다.

### GHEC Data Residency (`*.ghe.com`) vs GHES vs Standard GHEC
- **핵심 정의**: 기업의 법적 데이터 주권(GDPR 등) 및 물리적 격리 요구사항에 따른 GitHub Enterprise 3대 배포 모델 비교입니다.
- **동작 원리**: Standard GHEC는 글로벌 미국 중심 SaaS이고, GHEC Data Residency는 지정된 리전(EU/AU/JP/US 등)의 전용 서브도메인(`*.ghe.com`) 내에 코드·Actions 로그·아티팩트를 고정 저장합니다. GHES는 고객사 데이터센터/프라이빗 VPC에 직접 구축합니다.
- **실전 예시**: 유럽 금융 규제 준수를 위해 서버 패치 부담은 피하면서 Actions 아티팩트를 EU 내에 저장해야 할 때 `GHEC with Data Residency` 선택.
- **실전/시험 함정**: 완전한 Air-gapped 폐쇄망 환경에서는 SaaS형 Data Residency가 아니라 온프레미스 **GHES + Self-Hosted/ARC 러너**를 구축해야 합니다.

### Immutable Releases & Artifact Retention Governance
- **핵심 정의**: 게시(`published`) 완료된 GitHub Release의 Git 태그와 첨부 바이너리 에셋을 사후 변조·삭제할 수 없도록 잠그는 무결성 보호 기능과 아티팩트·로그 보관 주기 관리입니다.
- **동작 원리**: Immutable Releases 활성화 시 릴리스 확정 후 태그 이동(`git push -f`)이나 에셋 교체가 차단되어 재현 가능한 배포를 보장합니다. 또한 Actions 로그와 아티팩트 기본 보관 기간(90일)을 용도별로 단축(`retention-days: 1~7`)하거나 규정 준수용으로 연장(최대 400일)합니다.
- **실전 예시**: `upload-artifact@v4` 중간 빌드 산출물은 `retention-days: 1` 로 스토리지 과금을 줄이고, 최종 Release 에셋은 Immutable Release + Attestation으로 영구 보호.
- **실전/시험 함정**: 리포지토리 설정의 Artifact/Log 최대 보관일수보다 워크플로우 `retention-days:` 에 더 큰 값을 지정하면 워크플로우 파싱 또는 업로드 단계에서 에러가 발생합니다.
