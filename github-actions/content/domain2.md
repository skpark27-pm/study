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
