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
