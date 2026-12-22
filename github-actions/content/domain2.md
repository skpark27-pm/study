# Domain 2: 워크플로우 재사용, 캐싱 및 커스텀 액션 (25%)

엔터프라이즈 규모로 리포지토리가 수백 개로 늘어나면, 동일한 CI/CD 로직의 복사-붙여넣기를 제거하고 표준화하는 **모듈화 아키텍처**가 필수입니다. Domain 2는 재사용 메커니즘의 선택 기준, 캐시 vs 아티팩트의 생명주기 차이, 커스텀 액션 개발, 서비스 컨테이너 네트워킹을 다룹니다.

---

## 1. 3대 워크플로우 재사용 패턴 비교

GitHub Actions는 목적과 제어 수준에 따라 **Reusable Workflow**, **Composite Action**, **Starter Workflow** 세 가지 재사용 모델을 제공합니다.

| 비교 항목 | Reusable Workflow (`workflow_call`) | Composite Action (`using: "composite"`) | Starter Workflow (`.github/workflow-templates`) |
| :--- | :--- | :--- | :--- |
| **호출 단위** | **Job 수준** (`jobs.<id>.uses`) | **Step 수준** (`steps[].uses`) | 초기 생성 시 파일 복사 (런타임 연결 없음) |
| **러너 할당** | 호출된 워크플로우 내 각 Job이 **독립 러너 VM** 할당 | **호출자 Job의 러너**와 작업 공간(`$GITHUB_WORKSPACE`) 공유 | 복사된 후 일반 워크플로우로 독립 실행 |
| **다중 Job / `needs` 지원** | **지원** (복잡한 파이프라인 DAG 구성 가능) | **미지원** (단일 Job 내 Step 묶음만 가능) | 지원 (일반 워크플로우와 동일) |
| **`secrets:` 직접 선언** | **지원** (`secrets:` 명시 또는 `secrets: inherit`) | **미지원** (`inputs:`로 명시적 전달 필요) | 해당 없음 |
| **Environment 승인 게이트** | **지원** (내부 Job에 `environment:` 지정 가능) | 미지원 (호출자 Job 설정을 따름) | 해당 없음 |
| **중첩 호출 한도** | 최대 **10단계 깊이**, 실행당 최대 **50회** 호출 | 다른 액션/Composite 호출 가능 | 해당 없음 |
| **최적 활용 시나리오** | 전사 표준 빌드·보안 스캔·프로덕션 배포 파이프라인 | 반복되는 Setup + Lint + Build 스텝 묶음 | 신규 마이크로서비스 리포지토리 스캐폴딩 |

### Reusable Workflow 호출 및 `secrets: inherit`

```yaml
# 호출자(Caller) 워크플로우
jobs:
  call-standard-deploy:
    uses: my-org/platform-workflows/.github/workflows/deploy-k8s.yml@<40-char-sha>
    with:
      environment: production
      image_tag: v2.4.0
    secrets: inherit # 동일 Organization 내에서 호출자의 모든 시크릿을 자동 전달
```

- **보안 주의점**: `secrets: inherit`은 편리하지만 **동일 조직(Organization) 또는 동일 엔터프라이즈** 내부의 신뢰할 수 있는 워크플로우에만 사용해야 합니다. 외부 퍼블릭 리포지토리의 재사용 워크플로우를 호출할 때는 반드시 필요한 시크릿만 명시적으로 매핑(`secrets: { DEPLOY_KEY: ${{ secrets.DEPLOY_KEY }} }`)해야 합니다.
- **호출 제약**: `jobs.<id>.uses`를 사용하는 Job에는 `steps:`나 `runs-on:`을 함께 정의할 수 없습니다. 또한 **Caller의 환경 변수(`env:`)는 Reusable Workflow로 자동 상속되지 않으므로** 반드시 `with:` (`inputs`)로 넘겨야 합니다.

> **🎯 실전/시험 함정: Composite Action의 `shell:` 필수 및 `secrets` 불가**
> Composite Action(`action.yml`) 내부의 모든 `run:` 스텝에는 **반드시 `shell:` 속성을 명시**해야 합니다(예: `shell: bash`). 일반 워크플로우처럼 `shell:`을 생략하면 파싱 에러가 발생합니다. 또한 Composite Action에서는 `${{ secrets.* }}` 컨텍스트를 직접 참조할 수 없으므로 호출자 워크플로우가 `with:` 입력으로 시크릿을 전달해야 합니다.

---

## 2. 캐싱(`actions/cache`) vs 아티팩트(`upload-artifact`)

두 기능 모두 파일을 저장하지만 **목적, 저장 수명, 스코프, 용량 정책**이 근본적으로 다릅니다.

| 구분 | `actions/cache` | `actions/upload-artifact` / `download-artifact` |
| :--- | :--- | :--- |
| **핵심 목적** | **워크플로우 실행 간(Across Runs)** 의존성 재사용으로 빌드 시간 단축 | **동일 실행 내 Job 간(Between Jobs)** 산출물 전달 및 UI 다운로드 보관 |
| **보존 기간** | 마지막 접근 후 **7일** 미사용 시 자동 삭제 (리포당 기본 **10 GB** 한도 초과 시 LRU 축출) | 기본 **90일** (리포/조직 설정으로 1~400일 조정 가능) |
| **실패 허용 여부** | **캐시 미스(Miss)가 발생해도 빌드가 정상 동작해야 함** | 필수 빌드 바이너리·테스트 리포트 전달용 (누락 시 실패) |
| **브랜치 격리** | 기본 브랜치(`main`) 캐시는 모든 브랜치에서 읽기 가능, 피처 브랜치 캐시는 해당 브랜치만 읽기 가능 | 동일 워크플로우 실행(`run_id`) 내에서만 공유 (Cross-run 다운로드 시 API/토큰 필요) |

### 캐시 키 설계와 `restore-keys` 폴백

```yaml
- name: Cache npm dependencies
  uses: actions/cache@1bd1e32a3bdc45362d1e726936510720a7c30a57 # v4.2.0
  with:
    path: ~/.npm
    key: ${{ runner.os }}-node-${{ hashFiles('**/package-lock.json') }}
    restore-keys: |
      ${{ runner.os }}-node-
```

- **불변성(Immutability)**: 동일한 `key`로 이미 캐시가 존재하면 덮어쓰지 않고 기존 캐시를 복원합니다.
- **부분 일치(`restore-keys`)**: 정확한 `key`가 없을 때 `restore-keys`의 접두사로 가장 최근 캐시를 복원합니다. 단, PR 브랜치에서 생성된 캐시는 다른 PR이나 `main` 브랜치에서 읽을 수 없으므로(캐시 포이즈닝 방지), 초기 PR은 항상 `main` 브랜치의 캐시를 폴백으로 가져옵니다.

> **🎯 실전/시험 함정: 캐시 스코프 격리와 `save-always`**
> 한 Job에서 생성된 `actions/cache`는 **Job이 성공(`success`)으로 끝나야만** 종료 시점(Post step)에 업로드됩니다. 테스트 실패 시에도 부분 캐시를 저장하려면 `actions/cache/save`를 `if: always()`와 결합해 사용해야 합니다. 또한 아티팩트 전달 목적(예: `build` Job → `deploy` Job 바이너리 전달)에 `actions/cache`를 쓰면 LRU 축출로 배포가 간헐적으로 실패할 수 있으므로 반드시 `upload-artifact`를 사용해야 합니다.

---

## 3. 커스텀 액션 유형: JavaScript vs Docker vs Composite

| 기준 | JavaScript Action | Docker Container Action | Composite Action |
| :--- | :--- | :--- | :--- |
| **지원 OS** | Linux, macOS, Windows **모두 지원** | **Linux 러너만 지원** (macOS/Windows 불가) | 호출 러너의 OS에 의존 (셸 스크립트 호환성) |
| **실행 속도** | **가장 빠름** (러너 Node.js 런타임에서 즉시 실행) | **느림** (컨테이너 이미지 풀/빌드 오버헤드) | 빠름 (별도 컨테이너 기동 없음) |
| **환경 격리** | 러너 호스트와 환경 공유 | 컨테이너 내부에 OS·바이너리·의존성 완전 캡슐화 | 러너 호스트와 환경 공유 |
| **진입점 (`runs.using`)** | `node20` (또는 `node24`) | `docker` (`image: 'Dockerfile'` 또는 레지스트리 이미지) | `composite` |

- **Docker Container Action 주의사항**: `Dockerfile` 기반 액션은 매 실행마다 이미지를 빌드하므로 속도가 느립니다. 실무에서는 미리 빌드해 GHCR(`ghcr.io/org/action:v1`)에 푸시한 이미지를 `image: 'docker://ghcr.io/...'`로 참조해 기동 시간을 단축합니다.

---

## 4. `services:` 컨테이너 네트워킹과 헬스체크

통합 테스트를 위해 Job 실행 중 PostgreSQL, Redis 등의 보조 컨테이너를 함께 띄울 때 `jobs.<id>.services`를 사용합니다.

```yaml
jobs:
  integration-test:
    runs-on: ubuntu-24.04
    services:
      postgres:
        image: postgres:16-alpine
        env:
          POSTGRES_PASSWORD: testpassword
          POSTGRES_DB: app_test
        ports:
          - 5432:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    steps:
      - run: pg_isready -h localhost -p 5432
```

- **호스트 vs 컨테이너 Job 네트워킹**:
  - Job이 **러너 호스트 VM**에서 직접 실행되면(`container:` 미지정), `ports: [5432:5432]`로 매핑한 뒤 `localhost:5432`로 접근합니다.
  - Job 자체가 **`container:`** 블록 안에서 실행되면, 같은 Docker 사용자 정의 브리지 네트워크를 공유하므로 `ports:` 매핑 없이 서비스 이름(`postgres:5432`)을 호스트명으로 직접 통신합니다.

> **🎯 실전/시험 함정: `services:` 헬스체크 누락으로 인한 Flaky 테스트**
> `services:`에 `--health-cmd` 옵션을 지정하지 않으면 GitHub Actions는 컨테이너가 `Running` 상태가 되자마자 즉시 첫 번째 Step을 시작합니다. 이 경우 PostgreSQL이나 MySQL 프로세스가 아직 초기화 중이어서 `Connection refused` 오류가 발생합니다. 반드시 `--health-cmd`와 `--health-retries`를 설정해 서비스 준비 완료 후 Step이 실행되도록 보장해야 합니다.


---

## 5. 실전 GitHub Actions 고급 캐싱·매트릭스·디버깅 Lab

```yaml
# 동적 매트릭스(fromJSON) + Path 필터링 + 캐시 최적화 실전 패턴
jobs:
  detect-changes:
    runs-on: ubuntu-latest
    outputs:
      services: ${{ steps.filter.outputs.changes }}
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683
      - uses: dorny/paths-filter@de90cc6fb38fc0963ad72b210f1f284cd68cea36 # v3.0.2
        id: filter
        with:
          filters: |
            auth-api: ['services/auth/**']
            billing-api: ['services/billing/**']

  test-changed-services:
    needs: detect-changes
    if: needs.detect-changes.outputs.services != '[]'
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        service: ${{ fromJSON(needs.detect-changes.outputs.services) }}
    steps:
      - run: echo "Testing ${{ matrix.service }}..."
```

### GitHub Actions 디버그 로깅 활성화
- 리포지토리 Secrets/Variables에 **`ACTIONS_STEP_DEBUG = true`** 및 **`ACTIONS_RUNNER_DEBUG = true`** 를 설정하거나 UI에서 *Re-run jobs → Enable debug logging* 을 체크하면 러너 내부 환경변수·컨텍스트 평가·캐시 키 매칭 상세 로그를 확인할 수 있습니다.


---

## 6. 실전 GitHub Actions 고급 워크플로우 패턴: 모노레포 · 환경 변수 우선순위 · API/Webhook

### 6.1 GitHub Actions 환경 변수 & 컨텍스트 우선순위 규칙
1. **환경 변수 덮어쓰기 순서** (아래로 갈수록 우선순위 높음):
   - Workflow 최상단 `env:` → Job `env:` → Step `env:` → `$GITHUB_ENV` 동적 쓰기.
2. **Variables (`vars.*`) & Secrets (`secrets.*`) 스코프 우선순위**:
   - Organization 수준 → Repository 수준 → **Environment 수준 (최우선!)**.
3. **모노레포(Monorepo) CI/CD 최적화 3대 기법**:
   - `on.push.paths` / `dorny/paths-filter` 로 변경된 서비스만 빌드·테스트.
   - `actions/cache` 키에 `hashFiles('services/api/package-lock.json')` 처럼 서비스별 락파일 해시 지정.
   - `concurrency: group: ${{ github.workflow }}-${{ github.ref }}` 로 중복 PR 빌드 자동 취소 (`cancel-in-progress: true`).
4. **GitHub Actions REST API & Webhook**:
   - 외부 시스템에서 워크플로우를 프로그래밍 방식으로 실행하려면 `POST /repos/{owner}/{repo}/actions/workflows/{workflow_id}/dispatches` 또는 `repository_dispatch` 이벤트(`event_type`, `client_payload`)를 호출합니다.

---

## 7. Reusable Workflow 고급 설계: `outputs`, `secrets` 명시 매핑 & 버전 전략

### 7.1 Reusable Workflow 내부 정의(`workflow_call`)와 `outputs` 반환

Reusable Workflow가 계산한 이미지 다이제스트나 배포 URL을 호출자(Caller) 워크플로우의 후속 Job으로 돌려줄 때는 **Step Output → Job Output → Workflow Output** 3단계 매핑을 구성합니다.

```yaml
# 호출받는 재사용 워크플로우: .github/workflows/reusable-build.yml
name: Reusable Container Build
on:
  workflow_call:
    inputs:
      service_name:
        type: string
        required: true
    secrets:
      REGISTRY_TOKEN:
        required: true
    outputs:
      image_digest:
        description: "Built OCI image sha256 digest"
        value: ${{ jobs.build.outputs.digest }} # 호출된 Job의 outputs를 Workflow 출력으로 노출

jobs:
  build:
    runs-on: ubuntu-24.04
    outputs:
      digest: ${{ steps.push.outputs.digest }}
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
      - id: push
        env:
          TOKEN: ${{ secrets.REGISTRY_TOKEN }}
        run: echo "digest=sha256:abc123def456" >> "$GITHUB_OUTPUT"
```

```yaml
# 호출자(Caller) 워크플로우에서 재사용 워크플로우의 outputs 참조
jobs:
  build-app:
    uses: my-org/platform-ci/.github/workflows/reusable-build.yml@<40-char-sha>
    with:
      service_name: checkout-api
    secrets:
      REGISTRY_TOKEN: ${{ secrets.GHCR_PAT }}

  notify-deploy:
    needs: build-app
    runs-on: ubuntu-24.04
    steps:
      - run: echo "Ready to deploy ${{ needs.build-app.outputs.image_digest }}"
```

### 7.2 엔터프라이즈 중앙 관리형 워크플로우 vs 템플릿 비교

- **Reusable Workflow (`workflow_call`)**: 로직 변경 시 중앙 리포지토리 1곳만 수정하면 전사 수백 개 리포지토리에 즉시 반영(또는 SHA PR로 제어 배포). 단, 호출자 리포지토리가 해당 중앙 리포지토리 접근 권한을 가져야 함(**Internal/Private 리포 간 공유 시 Enterprise Settings → Actions → Access 설정 필수!**).
- **Starter Workflow (`.github/.github/workflow-templates/`)**: 조직의 `.github` 리포지토리에 템플릿(`.yml` + `.properties.json`)을 두면 개발자가 *Actions → New workflow* 를 누를 때 회사 표준 템플릿이 추천됩니다. 복사 이후에는 독립적이므로 팀별 커스터마이징이 자유롭습니다.

---

## 8. 커스텀 JavaScript / Docker / Composite Action 제작 심화 Lab

### 8.1 Composite Action (`action.yml`) 실전 작성 규격

```yaml
# .github/actions/setup-node-and-lint/action.yml
name: "Setup Node & Run Standard Lint"
description: "Composite action with mandatory shell and tool caching"
inputs:
  node-version:
    description: "Node.js version"
    required: false
    default: "22"
  working-directory:
    required: false
    default: "."
outputs:
  lint-status:
    description: "Result of lint execution"
    value: ${{ steps.run-lint.outcome }}

runs:
  using: "composite"
  steps:
    - name: Setup Node.js
      uses: actions/setup-node@49933ea5288caeca8642d1e84afbd3f7d6820020 # v4.4.0
      with:
        node-version: ${{ inputs.node-version }}
        cache: "npm"

    - id: run-lint
      shell: bash   # Composite Action의 모든 run: 스텝에는 shell: 지정이 필수!
      working-directory: ${{ inputs.working-directory }}
      run: |
        npm ci --ignore-scripts
        npm run lint
```

### 8.2 JavaScript Action (`@actions/core`, `@actions/github`) 핵심 구조

- **`action.yml`**: `runs.using: 'node20'` (또는 최신 `node24`), `runs.main: 'dist/index.js'`, 선택적 `runs.pre` / `runs.post` (캐시 저장·정리 훅).
- **번들링 필수**: Node.js 액션은 `node_modules` 를 통째로 커밋하지 않고 `@vercel/ncc` 또는 `esbuild` 로 단일 `dist/index.js` 파일로 번들링해 커밋해야 러너 다운로드 속도와 실행 안정성이 보장됩니다.
- **표준 SDK**:
  - `core.getInput('token', { required: true })` / `core.setSecret(token)` (동적 시크릿 마스킹)
  - `core.setOutput('digest', val)` / `core.setFailed(err.message)`
  - `core.summary.addHeading('Report').addTable([...]).write()`

### 8.3 Docker Container Action 주의사항 (`ENTRYPOINT` & 작업 경로)

```dockerfile
FROM alpine:3.20
RUN apk add --no-cache curl jq bash
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
```
- **작업 디렉토리(`GITHUB_WORKSPACE`)**: Docker Action 실행 시 러너는 호스트의 `$GITHUB_WORKSPACE` 를 컨테이너 내부 `/github/workspace` 로 볼륨 마운트하고 `WORKDIR` 을 해당 경로로 지정합니다. 따라서 Dockerfile 내부에 별도 `WORKDIR` 을 덮어쓰거나 하드코딩된 로컬 경로를 가정하면 리포지토리 파일을 읽지 못합니다.
- **출력 기록**: Docker 컨테이너 내부에서도 `$GITHUB_OUTPUT` 과 `$GITHUB_ENV` 경로가 환경변수로 마운트되므로 동일하게 `echo "key=val" >> "$GITHUB_OUTPUT"` 으로 값을 반환할 수 있습니다.

---

## 9. 캐싱 전략, Artifact v4 격리 및 BuildKit 캐시 심화

### 9.1 `actions/setup-*` 내장 캐시 vs `actions/cache` 직접 제어

| 상황 | 권장 방식 | 이유 |
| :--- | :--- | :--- |
| 단일 언어 표준 프로젝트 (Node `npm/pnpm`, Python `pip/uv`, Go, Java `gradle/maven`) | **`actions/setup-node` 등의 `cache:` 파라미터** | 별도 `actions/cache` 스텝과 `hashFiles()` 를 수동 작성할 필요 없이 OS·아키텍처·락파일 해시 키를 자동 생성 |
| 모노레포 다중 경로, Rust Cargo 세분화, Playwright 브라우저 바이너리 캐싱 | **`actions/cache` 직접 선언** | `path:` 다중 디렉토리 지정 및 `restore-keys` 세밀한 폴백 체인 제어 가능 |
| Docker 레이어 캐싱 (`docker/build-push-action`) | **`cache-from: type=gha` & `cache-to: type=gha,mode=max`** | GitHub Actions Cache API 백엔드에 OCI 빌드 레이어를 직접 저장·복원(별도 레지스트리 불필요) |

### 9.2 Artifact v4 (`upload-artifact` / `download-artifact`) 핵심 변화

1. **불변성(Immutability)과 속도 향상**: v4부터는 동일 이름의 아티팩트에 여러 Job이 덮어쓰기 업로드를 할 수 없습니다(`merge-multiple: true` 옵션으로 다운로드 시 병합). 매트릭스 빌드처럼 여러 Job이 업로드할 때는 `name: dist-${{ matrix.os }}` 처럼 **고유한 이름**을 붙여야 충돌(`409 Conflict`)을 피할 수 있습니다.
2. **Cross-Run / Cross-Repo 다운로드**: `actions/download-artifact@v4` 에 `run-id:` 와 `github-token:` 을 넘기면 `workflow_run` 후속 워크플로우에서 선행 워크플로우가 생성한 아티팩트를 직접 내려받을 수 있습니다.
3. **압축 레벨 조정**: 이미 압축된 바이너리·Docker tar 파일은 `compression-level: 0` 으로 설정하면 불필요한 CPU 압축 시간을 대폭 단축할 수 있습니다.

---

## 10. Domain 2 트러블슈팅 플레이북 & 시험 함정

| 장애 / 오류 메시지 | 근본 원인 | 해결 조치 |
| :--- | :--- | :--- |
| `Error: Invalid composite action: 'shell' is required for run steps` | Composite `action.yml` 내 `run:` 스텝에 `shell:` 미기재 | 모든 `run:` 스텝에 `shell: bash` (또는 `pwsh`) 명시 |
| `Cache not found` 후 매번 풀 설치, 그런데 Post-Job에서 캐시가 저장되지 않음 | 앞선 테스트 Step이 실패해 Job이 `failure` 로 종료되면서 기본 Post-cache 업로드가 스킵됨 | `actions/cache/restore` 로 복원하고 `actions/cache/save` 를 `if: always()` 와 함께 분리 배치 |
| `services: postgres` 연결 시 첫 번째 마이그레이션 Step에서 `ECONNREFUSED 127.0.0.1:5432` 간헐적 발생 | DB 컨테이너가 부팅만 되고 TCP 리스닝 준비 전 Step 시작 | `services.<name>.options` 에 `--health-cmd pg_isready --health-interval 10s --health-retries 5` 추가 |
| `workflow_call` 호출 시 `Caller` 에 설정된 `env:` 값이 `Called` 워크플로우에서 빈 문자열로 나옴 | Reusable Workflow는 호출자의 `env:` 컨텍스트를 **상속하지 않음** | `with:` (`inputs`) 로 명시적 전달하거나 Called 워크플로우 내부에 `env:` 재선언 |
| 매트릭스 Job들이 `upload-artifact` 호출 시 `Failed to CreateArtifact: Conflict` 에러 발생 | Artifact v4에서 모든 매트릭스 Job이 동일한 `name: build-output` 으로 동시 업로드 시도 | `name: build-output-${{ matrix.os }}-${{ matrix.arch }}` 로 고유화 후 후속 Job에서 `pattern: build-output-*` 및 `merge-multiple: true` 로 일괄 다운로드 |

---

## 11. 로컬 개발 검증(`act`), 액션 배포 모델 및 모노레포 최적화 심화

### 11.1 워크플로우 로컬 테스트와 버전 관리(Major Tag Floating vs Commit SHA)

- **액션 배포 및 버전 전략**: 커스텀 액션을 사내/퍼블릭에 배포할 때 제작자는 `v1.2.3` 시맨틱 버전 태그와 함께 이동 가능한 주 버전 태그(`v1`)를 관리하는 것이 관례입니다. 그러나 **소비자(워크플로우 작성자)** 관점에서는 항상 불변의 40자리 SHA(`@<sha> # v1.2.3`)로 고정해 공급망 변조를 차단해야 합니다.
- **내부 Organization Action 공유**: Private 또는 Internal 리포지토리에 있는 Composite/JS 액션을 같은 조직 내 다른 리포지토리에서 `uses: my-org/shared-actions/setup@main` 형태로 호출하려면, 해당 액션 리포지토리의 *Settings → Actions → General → Access* 에서 **"Accessible from repositories in the 'my-org' organization"** 을 반드시 활성화해야 합니다.
- **로컬 실행 한계 이해**: `nektos/act` 같은 로컬 시뮬레이터는 Docker 컨테이너 위에서 기본 `run:` 과 일부 액션을 빠르게 테스트할 수 있지만, GitHub OIDC 토큰 발급, Environment Protection Rules, `GITHUB_STEP_SUMMARY` UI, Larger Runner 등은 실제 GitHub 인프라에서만 정확히 동작하므로 전용 테스트 브랜치/워크플로우(`workflow_dispatch`) 검증과 병행해야 합니다.
