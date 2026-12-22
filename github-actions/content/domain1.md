# Domain 1: 워크플로우 작성, 트리거, 매트릭스 및 동시성 (25%)

GitHub Actions 파이프라인의 안정성과 보안은 **이벤트 트리거 선택, 실행 조건 평가, 동시성 제어, 매트릭스 스케줄링**에서 결정됩니다. Domain 1은 워크플로우 파일(`.github/workflows/*.yml`)의 구조적 원리와 실무/시험에서 가장 빈번하게 사고가 발생하는 제어 메커니즘을 다룹니다.

---

## 1. 이벤트 트리거 아키텍처 및 보안 경계

GitHub Actions 워크플로우는 Webhook 이벤트, 수동/외부 트리거, 스케줄(`cron`)에 의해 시작됩니다. 특히 PR(Pull Request) 관련 이벤트는 **실행 컨텍스트(기준 브랜치 vs 머지 커밋)** 와 **시크릿/토큰 권한**이 완전히 다르므로 보안 경계를 정확히 구분해야 합니다.

### 주요 PR 및 디스패치 트리거 비교

| 트리거 | 실행 기준 코드 (`GITHUB_REF` / `GITHUB_SHA`) | 포크 PR 시크릿 접근 | 포크 PR `GITHUB_TOKEN` 권한 | 주요 용도 |
| :--- | :--- | :---: | :---: | :--- |
| **`pull_request`** | PR과 대상 브랜치의 가상 머지 커밋 (`refs/pull/:id/merge`) | **불가** (전달 안 됨) | **읽기 전용 (`read`)** | 일반적인 CI 빌드, 린트, 단위 테스트 |
| **`pull_request_target`** | **베이스 브랜치** 최신 커밋 (`GITHUB_BASE_REF`) | **가능** | **읽기/쓰기 (`write` 가능)** | PR 라벨링, 코멘트 작성 (코드 체크아웃 금지) |
| **`workflow_run`** | 기본 브랜치(예: `main`) 컨텍스트 | **가능** | **읽기/쓰기** | 선행 워크플로우 아티팩트 검증 후 후속 처리 |
| **`workflow_dispatch`** | 사용자가 UI/API에서 선택한 브랜치 | 가능 | 설정된 권한 따름 | 파라미터(`inputs`)를 받는 수동 배포·운영 |
| **`repository_dispatch`** | 기본 브랜치(`main`) 기준 실행 | 가능 | 설정된 권한 따름 | 외부 시스템(Jira, Webhook)에서 API로 트리거 |

### 경로·브랜치 필터와 `skip ci`

```yaml
on:
  push:
    branches:
      - 'main'
      - 'release/**'
    paths:
      - 'src/**'
      - 'package-lock.json'
      - '!docs/**' # paths와 paths-ignore를 동시에 쓸 수 없으므로 '!' 부정 패턴 사용
  pull_request:
    branches: [main]
    types: [opened, synchronize, reopened] # 기본값 외에 labeled 등 추가 가능
```

- `branches`와 `branches-ignore`(또는 `paths`와 `paths-ignore`)는 **동일 이벤트 블록 내에 함께 선언할 수 없습니다.** 포함과 제외를 동시에 표현하려면 `branches:` 또는 `paths:` 목록 내부에 `!` 부정 패턴을 사용해야 합니다.
- 커밋 메시지에 `[skip ci]`, `[ci skip]`, `[no ci]` 등을 포함하면 `push` 및 `pull_request` 이벤트 실행을 건너뜁니다. 단, **Required Status Checks**가 걸린 PR에서는 체크가 영구 대기(Pending) 상태에 빠질 수 있으므로 주의해야 합니다.

> **🎯 실전/시험 함정: `pull_request_target`과 Pwn Request (RCE)**
> `pull_request_target` 워크플로우에서 `actions/checkout`에 `ref: ${{ github.event.pull_request.head.sha }}` 또는 `head.ref`를 지정해 외부 포크의 신뢰할 수 없는 코드를 체크아웃하고 `npm test`나 `make`를 실행하면, 공격자가 PR에 악성 스크립트를 심어 **리포지토리의 모든 Secrets와 쓰기 권한 `GITHUB_TOKEN`을 탈취(Pwn Request)** 할 수 있습니다. 포크 PR의 빌드 결과물에 코멘트/라벨을 달아야 한다면, ① `pull_request` 워크플로우가 아티팩트를 업로드하고 ② 권한이 분리된 `workflow_run` 워크플로우가 아티팩트를 **데이터로만** 파싱(코드 실행 금지)해 코멘트를 작성하는 2단계 패턴을 사용해야 합니다.

---

## 2. 매트릭스 전략 (`strategy.matrix`) 및 병렬 제어

매트릭스는 OS, 런타임 버전, 아키텍처 조합을 선언적으로 확장하여 여러 Job을 병렬 실행합니다. 단일 워크플로우에서 매트릭스로 생성할 수 있는 Job 수는 **최대 256개**입니다.

```yaml
jobs:
  test-matrix:
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false # 1개 조합 실패 시에도 나머지 조합 계속 실행
      max-parallel: 4  # 동시 실행 Job 수 상한 제한 (API/라이선스/러너 보호)
      matrix:
        os: [ubuntu-24.04, macos-15]
        node: [20, 22]
        exclude:
          - os: macos-15
            node: 20
        include:
          - os: ubuntu-24.04
            node: 22
            experimental: true
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
      - run: echo "Testing Node ${{ matrix.node }} on ${{ matrix.os }}"
        continue-on-error: ${{ matrix.experimental == true }}
```

### 매트릭스 핵심 속성 정리

| 속성 | 기본값 | 동작 원리 및 설계 의도 |
| :--- | :---: | :--- |
| **`fail-fast`** | `true` | 어느 한 매트릭스 Job이 실패하면 **실행 중이거나 대기 중인 나머지 모든 매트릭스 Job을 즉시 취소**합니다. 전체 호환성 리포트를 수집하려면 반드시 `false`로 변경해야 합니다. |
| **`max-parallel`** | 무제한(플랜 한도 내) | 동시에 실행할 최대 Job 개수를 제한합니다. 외부 테스트 DB 커넥션 풀 고갈이나 셀프 호스티드 러너 점유 독점을 방지할 때 사용합니다. |
| **`include`** | - | 기존 조합에 추가 키-값(`experimental: true`)을 주입하거나, 기존 조합에 없던 새로운 단일 조합을 추가합니다. |
| **`exclude`** | - | 카테시안 곱 결과에서 특정 불필요 조합(예: 특정 OS + 구버전 런타임)을 제거합니다. `exclude`가 `include`보다 먼저 평가되므로, `include`로 명시한 단독 조합은 유지됩니다. |

---

## 3. 동시성 제어 (`concurrency`)와 배포 안전성

`concurrency`는 동일한 `group` 키를 공유하는 워크플로우 또는 Job이 동시에 여러 개 실행되지 않도록 직렬화하거나 이전 실행을 취소합니다.

```yaml
# 워크플로우 수준 동시성 (PR CI 최적화 vs 운영 배포 보호)
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}
```

- **실행 대기열 규칙**: 동일 `group`에 대해 **최대 1개 실행 중 + 최대 1개 대기 중(Pending)** 상태만 유지됩니다. 이미 1개가 실행 중이고 1개가 대기 중일 때 3번째 실행이 들어오면, 기존 대기 중이던 실행이 취소되고 3번째 실행이 대기열을 차지합니다.
- **PR CI vs Stateful 배포**: PR 환경에서는 새 커밋이 푸시될 때 이전 커밋의 테스트를 `cancel-in-progress: true`로 즉시 취소해 러너 비용을 절감합니다. 반면 `main` 브랜치의 **Terraform Apply, DB 마이그레이션, Helm 배포**에서는 `cancel-in-progress: false`를 유지해야 상태 파일(State Lock) 손상 및 반쪽짜리 배포를 막을 수 있습니다.

> **🎯 실전/시험 함정: Stateful 배포에 `cancel-in-progress: true` 적용**
> 프로덕션 배포 Job이나 `terraform apply` 워크플로우에 `cancel-in-progress: true`를 설정하면, 연속 커밋 발생 시 실행 중인 인프라 변경 작업 도중 프로세스가 `SIGTERM`/`SIGKILL`로 강제 종료되어 Terraform State Lock이 잠긴 채 남거나 클라우드 리소스가 불완전한 상태로 방치됩니다.

---

## 4. Job 의존성, 조건식(`if:`), 데이터 전달

### Job 간 실행 흐름 및 상태 체크 함수

- `needs: [build, lint]`: 선행 Job이 모두 성공(`success`)해야 실행됩니다.
- **상태 함수 4종**:
  - `success()` (기본값): 모든 직접 선행 Job(`needs`) 또는 이전 스텝이 성공했을 때 `true`.
  - `failure()`: 선행 Job/스텝 중 하나라도 실패했을 때 `true`.
  - `cancelled()`: 워크플로우가 취소되었을 때 `true`.
  - `always()`: 취소 여부를 포함해 앞선 단계의 성공/실패와 무관하게 항상 실행 (`!cancelled()`와 결합해 취소 시에는 건너뛰도록 제어하는 것이 실무 표준).

> **🎯 실전/시험 함정: `needs`와 `if: always()`의 함정**
> `deploy` Job이 `needs: [test]`를 가지고 있을 때, `test`가 실패해도 Slack 알림을 보내려고 `notify` Job에 `if: failure()`만 적으면 정상 동작하지만, `if: ${{ matrix.env == 'prod' }}`처럼 **상태 함수를 생략한 `if:` 표현식을 작성하면 GitHub Actions가 암묵적으로 `success() && (...)`를 붙입니다.** 반대로 `always()`를 사용하면 사용자가 수동으로 Cancel 버튼을 눌러도 실행되므로, 취소 시 실행을 막으려면 `if: ${{ !cancelled() }}` 또는 `if: ${{ success() || failure() }}`를 사용해야 합니다.

### Step / Job 간 데이터 전달 (`GITHUB_OUTPUT` & `GITHUB_ENV`)

과거 `::set-output` 및 `::set-env` 워크플로우 명령은 보안 취약점과 유지보수 종료로 **완전 폐기(Deprecated)** 되었으며, 현재는 환경 파일 리다이렉션만 지원됩니다.

```yaml
jobs:
  build:
    runs-on: ubuntu-24.04
    outputs:
      image_tag: ${{ steps.meta.outputs.tag }}
    steps:
      - id: meta
        run: |
          TAG="v1.2.${{ github.run_number }}"
          echo "tag=$TAG" >> "$GITHUB_OUTPUT"
          echo "BUILD_DATE=$(date -u +%Y-%m-%d)" >> "$GITHUB_ENV"

  deploy:
    needs: build
    runs-on: ubuntu-24.04
    steps:
      - run: echo "Deploying ${{ needs.build.outputs.image_tag }}"
```

- **`$GITHUB_OUTPUT`**: 현재 Step의 `outputs`를 설정하여 동일 Job 내 후속 Step이나(`steps.<id>.outputs.<key>`), `jobs.<id>.outputs`를 통해 다른 Job(`needs.<id>.outputs.<key>`)으로 값을 전달합니다.
- **`$GITHUB_ENV`**: 동일 Job 내 후속 Step들의 환경 변수로 영구 주입됩니다. (다른 Job으로는 전파되지 않으며, 시크릿 값을 `GITHUB_ENV`에 평문 기록하는 것은 권장되지 않습니다.)


---

## 5. 실전 GitHub Actions 엔터프라이즈 풀 파이프라인 Lab (OIDC + Attestation + GitOps)

```yaml
name: Enterprise CI & GitOps Release
on:
  push:
    branches: [main]
permissions:
  contents: read
  id-token: write       # OIDC JWT 발급
  attestations: write   # SLSA Build Provenance 서명
  packages: write       # GHCR 이미지 푸시

jobs:
  build-and-attest:
    runs-on: ubuntu-latest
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
```

---

## 6. 이벤트 페이로드, 스케줄링(`cron`) 및 Merge Queue 심화

### 6.1 `schedule` (`cron`) 동작 특성과 운영 제약사항

GitHub Actions의 `schedule:` 트리거는 POSIX `cron` 문법(UTC 기준)을 사용하지만, 분산 스케줄러 특성상 **정확한 정각 보장이 아닌 지연(Delay)** 이 발생할 수 있습니다.

- **UTC 기준 및 최소 간격**: 모든 스케줄은 **UTC(협정 세계시)** 로 동작합니다(한국 KST = UTC+9, 예: KST 오전 09:00 실행은 `0 0 * * *`). 최소 실행 주기는 **5분(`*/5 * * * *`)** 입니다.
- **정각 트래픽 스파이크와 지터(Jitter)**: 매시 정각(`0 * * * *`)이나 자정(`0 0 * * *`)에는 전 세계 수백만 개 워크플로우가 동시에 큐에 들어가므로 10~40분 이상 지연되거나 드물게 실행이 누락될 수 있습니다. 실무에서는 `17 3 * * *` 처럼 **비정각 분(Off-peak Minute)** 을 지정합니다.
- **기본 브랜치 전용 & 60일 비활성 자동 중지**: `schedule` 워크플로우는 오직 **기본 브랜치(`main`)** 의 최신 커밋에서만 스케줄링됩니다. 또한 퍼블릭 리포지토리에서 **60일 동안 커밋 활동이 없으면** 예약된 워크플로우가 자동으로 비활성화(Disable)됩니다.

### 6.2 `merge_group` 이벤트와 GitHub Merge Queue 통합

대규모 팀에서 여러 PR이 동시에 통과한 뒤 순차 병합할 때 발생하는 **논리적 충돌(Semantic Conflict — PR A와 PR B가 각각 통과했지만 합치면 테스트가 깨지는 문제)** 을 막기 위해 GitHub Merge Queue를 사용합니다.

```yaml
on:
  pull_request:
    branches: [main]
  merge_group:
    types: [checks_requested] # Merge Queue가 임시 병합 그룹(gh-readonly-queue/...) 생성 시 트리거!
```

- **필수 규칙**: Merge Queue가 활성화된 리포지토리에서 워크플로우의 `on:` 에 `pull_request:` 만 있고 `merge_group:` 이 누락되면, PR을 "Merge when ready" 대기열에 넣은 뒤 **Required Status Check가 영원히 Pending 상태**로 대기합니다.

### 6.3 `workflow_dispatch` vs `repository_dispatch` vs `check_run` 비교 매트릭스

| 이벤트 | 트리거 주체 | 실행 대상 브랜치 | 페이로드 크기 / 입력 방식 | 실전 활용 시나리오 |
| :--- | :--- | :--- | :--- | :--- |
| **`workflow_dispatch`** | GitHub UI / `gh workflow run` / REST API | 사용자가 선택한 임의의 브랜치·태그 | `inputs:` 최대 10개 (`string`, `choice`, `boolean`, `environment`) | 운영자 수동 롤백, 특정 환경 핫픽스 배포 |
| **`repository_dispatch`** | 외부 시스템 Webhook / REST API | **항상 기본 브랜치(`main`)** | `event_type` + 자유 JSON `client_payload` (최대 10개 최상위 키) | Jira 티켓 상태 변경, CMS 발행, 외부 모니터링 알림 기반 자동 CI |
| **`workflow_run`** | 선행 워크플로우의 상태 변화(`completed`/`requested`) | **기본 브랜치(`main`)** | 선행 실행 객체(`github.event.workflow_run`) + 아티팩트 다운로드 | 포크 PR(`pull_request`) 결과를 권한 분리 후 안전하게 코멘트/배포 |

---

## 7. 표현식 엔진, 컨텍스트 우선순위 및 동적 매트릭스(Fan-Out / Fan-In)

### 7.1 GitHub Actions 컨텍스트 7대 핵심 객체

표현식(`${{ ... }}`) 내부에서는 문자열(`'single quotes'`), 불리언, 숫자, 객체 접근(`.` 또는 `['key']`)을 지원합니다.

1. **`github`**: 이벤트 정보(`github.event_name`, `github.ref`, `github.sha`, `github.actor`, `github.repository`, `github.run_id`, `github.run_attempt`).
   - *주의*: `github.ref` 는 브랜치일 때 `refs/heads/main`, 태그일 때 `refs/tags/v1.0.0`, PR일 때 `refs/pull/42/merge` 입니다. 짧은 브랜치명만 얻으려면 `github.ref_name` (`main`) 또는 PR의 경우 `github.head_ref` 를 씁니다.
2. **`env` & `vars` & `secrets`**:
   - **`vars.*`**: 조직/리포/환경 변수(평문 설정값, `if:` 조건식에서도 사용 가능).
   - **`secrets.*`**: 암호화된 비밀값(**Job 레벨 `if:` 조건식에서는 직접 참조 불가**!).
3. **`runner`**: 실행 중인 러너 정보(`runner.os` = `Linux`/`Windows`/`macOS`, `runner.arch` = `X64`/`ARM64`, `runner.temp`).
4. **`strategy` & `matrix`**: 현재 매트릭스 조합 값(`matrix.node`) 및 `strategy.job-index`, `strategy.job-total`.
5. **`needs` & `steps`**: 선행 Job의 출력/결과(`needs.build.result`, `needs.build.outputs.tag`) 및 동일 Job 내 이전 Step 출력(`steps.meta.outputs.version`, `steps.test.outcome` vs `conclusion`).

### 7.2 표현식 내장 함수와 Fan-Out / Fan-In 실전 YAML Lab

- **`contains(search, item)` / `startsWith()` / `endsWith()`**: 대소문자 구분 없이 문자열이나 배열 포함 여부 검사(예: `contains(github.event.pull_request.labels.*.name, 'deploy-preview')`).
- **`format('Hello {0} {1}', a, b)`**: 문자열 템플릿 조립.
- **`fromJSON()` / `toJSON()`**: 동적 문자열 JSON을 배열·객체로 파싱해 `strategy.matrix` 에 주입할 때 필수!

```yaml
# 실전 Fan-Out (동적 테스트 샤딩) -> Fan-In (최종 집계 게이트) 패턴
name: Dynamic Sharded Testing
on: [pull_request]

jobs:
  plan-shards:
    runs-on: ubuntu-24.04
    outputs:
      shards: ${{ steps.calc.outputs.shards }}
    steps:
      - id: calc
        run: |
          # 테스트 수에 따라 동적으로 샤드 배열 생성 (예: [1, 2, 3, 4])
          echo 'shards=[1,2,3,4]' >> "$GITHUB_OUTPUT"

  run-tests:
    needs: plan-shards
    runs-on: ubuntu-24.04
    strategy:
      fail-fast: false
      matrix:
        shard: ${{ fromJSON(needs.plan-shards.outputs.shards) }}
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
      - run: echo "Running test shard ${{ matrix.shard }} of ${{ strategy.job-total }}"

  test-summary-gate:
    # Fan-In 패턴: Branch Protection의 Required Status Check를 매트릭스 개별 Job이 아닌 단일 게이트 Job으로 고정!
    needs: run-tests
    if: always()
    runs-on: ubuntu-24.04
    steps:
      - name: Verify all matrix shards succeeded
        run: |
          if [[ "${{ needs.run-tests.result }}" != "success" ]]; then
            echo "::error::One or more test shards failed or were cancelled (${{ needs.run-tests.result }})"
            exit 1
          fi
          echo "All shards passed!" >> "$GITHUB_STEP_SUMMARY"
```

> **🎯 실전/시험 함정**: 매트릭스 Job(`run-tests (1)`, `run-tests (2)`) 자체를 GitHub Branch Protection의 **Required Status Check** 로 직접 걸어두면, 매트릭스 개수가 동적으로 변하거나 `paths-filter` 로 건너뛰어질 때 PR 병합이 막힙니다. 항상 위처럼 **`test-summary-gate` 단일 집계 Job(`if: always()`)** 을 두고 이 Job 1개만 Required Check로 등록하는 것이 엔터프라이즈 정석입니다!

---

## 8. `actions/checkout` 심화, Step 상태(`outcome` vs `conclusion`) 및 `gh` CLI 트러블슈팅

### 8.1 `actions/checkout` 필수 옵션 4가지

| 옵션 | 기본값 | 동작 및 실무 주의사항 |
| :--- | :---: | :--- |
| **`fetch-depth`** | `1` (Shallow Clone) | 마지막 커밋 1개만 가져와 고속화. `git log`, SonarQube, Semantic Release, 변경 파일 diff 비교 시 **`0` (전체 히스토리)** 지정 필수! |
| **`persist-credentials`** | `true` | `.git/config` 에 `GITHUB_TOKEN` 을 저장해 후속 `git push` 가능. 단, 신뢰할 수 없는 서드파티 테스트 도구를 실행할 때는 **`false`** 로 꺼서 토큰 유출 차단 |
| **`submodules`** | `false` | `true` 또는 `'recursive'` 지정 시 `.gitmodules` 서브모듈까지 체크아웃(Private 서브모듈은 별도 `token:` 또는 SSH 키 필요) |
| **`sparse-checkout`** | - | 거대한 모노레포에서 특정 디렉토리(`services/billing`)만 부분 체크아웃해 클론 시간 및 디스크 절약 |

### 8.2 Step의 `outcome` vs `conclusion` 차이

```yaml
- id: lint
  continue-on-error: true
  run: npm run lint   # exit code 1 로 실패했다고 가정
- run: |
    echo "outcome=${{ steps.lint.outcome }}"         # 출력: failure (실제 종료 상태)
    echo "conclusion=${{ steps.lint.conclusion }}"   # 출력: success (continue-on-error 반영 후 최종 판정!)
```

### 8.3 `gh` CLI 실전 워크플로우 운영 & 디버깅 Playbook

```bash
# 1. 수동 워크플로우 실행 및 입력값 전달
gh workflow run release.yml -f target_env=production -f dry_run=false --ref main

# 2. 최근 실행 목록 확인 및 실시간 진행 상황 Watch
gh run list --workflow=ci.yml --limit 10
gh run watch <run-id> --exit-status

# 3. 실패한 Step의 로그만 즉시 필터링하여 터미널에서 확인
gh run view <run-id> --log-failed

# 4. 실패한 Job만 재실행 (전체 성공 Job은 건너뛰어 시간·비용 절약) 또는 디버그 모드 재실행
gh run rerun <run-id> --failed
gh run rerun <run-id> --debug
```

---

## 9. Domain 1 고빈출 시험 함정 & 의사결정 체크리스트

1. **이벤트 미트리거 장애 진단 1순위**: `on.push` 또는 `on.pull_request` 로 워크플로우를 작성했는데 실행조차 안 된다면 ① YAML 문법 오류(인덴테이션/콜론), ② `paths:` / `branches:` 필터 불일치, ③ 커밋 메시지에 `[skip ci]` 포함, ④ 기본 `GITHUB_TOKEN` 으로 생성한 커밋/PR의 재귀 방지 차단을 순서대로 확인합니다.
2. **`paths:` 와 `paths-ignore:` 동시 사용 불가**: 동일 이벤트 아래에 두 키를 같이 쓰면 워크플로우 파싱 실패가 발생합니다. 제외할 경로는 `paths:` 배열 안에 `!docs/**` 부정 패턴을 사용하세요.
3. **`if:` 표현식 내 `${{ }}` 생략 규칙**: `if:` 조건식에서는 `${{ ... }}` 를 생략할 수 있지만(`if: github.ref == 'refs/heads/main'`), **부정/논리 연산자(`!`)로 시작하는 표현식을 YAML 값으로 쓸 때**는 YAML 태그 문법 충돌을 막기 위해 반드시 `${{ !cancelled() }}` 처럼 감싸거나 따옴표로 묶어야 합니다.
4. **Job `outputs` 와 민감 정보**: `outputs` 는 워크플로우 메타데이터와 로그/API를 통해 누구나 볼 수 있으므로, **시크릿 값이나 마스킹 대상 토큰을 절대 `$GITHUB_OUTPUT` 에 기록하지 마세요** (GitHub Actions 러너가 시크릿 값을 감지하면 `outputs` 전달 자체를 자동 차단/비움 처리합니다!).
5. **Re-run Jobs 동작 범위**: *Re-run failed jobs* 는 실패한 Job과 그 Job에 의존하는 후속(`needs:`) Job만 다시 실행하며, 이미 성공한 선행 Job의 `outputs` 와 캐시는 기존 실행 상태를 그대로 재사용합니다. 단, 동일한 `GITHUB_RUN_NUMBER` 는 유지되고 `GITHUB_RUN_ATTEMPT` 만 `1` 에서 `2` 로 증가합니다.
6. **Workflow Run & Retention Limits**: 하나의 워크플로우는 최대 **256개 Job**(매트릭스 포함)을 생성할 수 있고, 각 Job은 최대 6시간(360분) 실행 가능합니다. 워크플로우 실행 이력과 로그는 기본 **90일** 보관(리포/조직 설정으로 최대 400일 조정 가능)되며, 6시간이 넘는 장시간 작업은 자가 호스팅 러너 또는 다중 Job 분할로 설계해야 합니다.
