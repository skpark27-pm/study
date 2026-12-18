# GitHub Actions (GH-200) & Enterprise GitOps 종합 학습 가이드

> **Microsoft Learn 공식 `GH-200` 시험 출제 기준**과 엔터프라이즈 **DevSecOps · Pull 기반 GitOps(Argo CD / Flux)** 실무 아키텍처를 통합한 교재 및 **2,000문항 고난도 CBT**입니다.

![GitHub Actions CI Architecture](images/01_gha_workflow_architecture.svg)

---

## 1. GH-200 시험 블루프린트 및 개요

**GitHub Actions (GH-200)** 자격증은 GitHub 플랫폼에서 CI/CD 워크플로우를 설계·작성·유지보수하고, 재사용 가능한 자동화 파이프라인과 엔터프라이즈 보안 거버넌스를 구현하는 실무 역량을 검증합니다. 단순 YAML 문법 암기가 아니라 **이벤트 트리거 보안, 컨텍스트/표현식 평가 순서, OIDC 기반 키리스 인증, 셀프 호스티드 러너 격리, 공급망 무결성** 등 실제 운영 장애 및 보안 사고를 예방할 수 있는지를 묻습니다.

| 시험 항목 | 세부 기준 |
| :--- | :--- |
| **시험 코드 / 주관** | `GH-200` (GitHub Actions · Microsoft Learn / Pearson VUE) |
| **문항 수 / 제한 시간** | 약 60~65문항 (객관식 · 시나리오 기반 다지선다) / 100분 |
| **합격 기준** | 1,000점 만점 중 **700점 (70%)** 이상 |
| **권장 선수 역량** | Git 브랜치 전략, YAML 문법, 컨테이너(Docker) 기초, 클라우드 IAM(AWS/Azure/GCP) 및 Kubernetes 기본 개념 |
| **핵심 평가 축** | 트리거 보안(`pull_request_target`), 워크플로우 재사용, `GITHUB_TOKEN` 최소 권한, OIDC, SHA 핀닝, ARC 러너 |

---

## 2. 도메인별 출제 비중 및 핵심 역량

| 도메인 | 비중 | 핵심 출제 영역 및 실무 역량 |
| :--- | :---: | :--- |
| **Domain 1: 워크플로우 작성, 트리거, 매트릭스 및 동시성** | **25%** | Webhook 이벤트(`pull_request` vs `pull_request_target`), 수동/외부 트리거(`workflow_dispatch`, `repository_dispatch`), `paths`/`branches` 필터, `strategy.matrix` (`fail-fast`, `max-parallel`, `include`/`exclude`), `concurrency` 그룹, 표현식(`if:`, `needs`, `always()`/`success()`/`failure()`/`cancelled()`), `GITHUB_OUTPUT` & `GITHUB_ENV` |
| **Domain 2: 워크플로우 재사용, 캐싱 및 커스텀 액션** | **25%** | Reusable Workflow(`workflow_call`, `secrets: inherit`, 최대 중첩 깊이), Composite Action, Starter Workflow, `actions/cache` vs `upload-artifact`, JavaScript vs Docker Container Action, `services:` 컨테이너 네트워킹 및 헬스체크 |
| **Domain 3: OIDC 키리스 인증 및 공급망 보안** | **25%** | OIDC(`id-token: write`, `sub` 클레임 커스터마이징), `GITHUB_TOKEN` 기본 권한 및 `permissions:` 최소 권한 모델, 40자 Commit SHA 핀닝, Script Injection(`env:` 경유) 방어, Artifact Attestations(SLSA Provenance), Immutable Releases, Dependabot & CodeQL |
| **Domain 4: 엔터프라이즈 러너 및 Pull 기반 GitOps** | **25%** | GitHub-hosted vs Self-hosted Runner, Ephemeral Runner & **ARC v2 (Actions Runner Controller)**, Runner Groups & Organization 정책, Environment Protection Rules(승인자·대기 타이머·브랜치 정책), **Pull 기반 GitOps(Argo CD / Flux)** 연동 아키텍처 |

---

## 3. 2025/2026 주요 플랫폼 업데이트 & 시험 반영 포인트

엔터프라이즈 DevSecOps 환경 변화에 따라 최근 GitHub Actions에서 반드시 숙지해야 할 최신 아키텍처 기준입니다.

1. **Immutable Releases & Artifact Attestations (SLSA Build Level 3 지향)**
   - `actions/attest-build-provenance`를 통해 빌드 산출물과 컨테이너 이미지의 출처(Provenance) 및 SBOM을 Sigstore 기반 OIDC 서명으로 증명합니다.
   - Immutable Releases 활성화 시 게시된 릴리스 태그와 에셋의 사후 변조를 원천 차단하여 공급망 무결성을 보장합니다.
2. **ARC v2 (Actions Runner Controller `gha-runner-scale-set`)**
   - 기존 v1(`RunnerDeployment`)에서 **Listener + Ephemeral Runner Scale Set** 아키텍처로 전환되었습니다. GitHub API 롱폴링 효율이 대폭 향상되었으며, Job 1건당 1개 Pod를 생성 후 즉시 폐기하여 작업 간 교차 오염(Cross-job Contamination)을 방지합니다.
3. **OIDC Custom Claims (Subject Claim Customization)**
   - 조직/리포지토리 단위로 OIDC JWT의 `sub` 클레임 템플릿을 커스터마이징(예: `job_workflow_ref`, `repository_owner_id` 포함)하여, 특정 재사용 워크플로우를 경유한 배포에만 클라우드 IAM 역할을 허용하는 엄격한 정책을 구현할 수 있습니다.
4. **Reusable Workflow 중첩 호출 제한 확장**
   - 재사용 워크플로우(`workflow_call`)는 최대 **10단계 깊이(nesting depth)**, 단일 워크플로우 실행당 최대 **50회 호출**까지 지원됩니다. (단, 2024년 말 이전의 4단계 제한과 혼동하는 구버전 함정에 주의해야 합니다.)
5. **`GITHUB_TOKEN` 기본 Read-Only 원칙 & `pull_request_target` 격리**
   - 신규 조직/리포지토리에서 `GITHUB_TOKEN`의 기본 권한은 `read-only`(Restricted)로 설정하는 것이 표준입니다.
   - `pull_request_target`은 베이스 브랜치 컨텍스트와 쓰기 토큰·시크릿을 가지므로, 외부 포크 PR의 코드를 `actions/checkout`으로 받아 빌드/테스트하는 행위(**Pwn Request**)를 절대 금지합니다.

---

## 4. 3단계 전략적 학습 로드맵

### 1단계: 기본기 및 실행 모델 정립 (1~2주차)
- **목표**: Domain 1 & Domain 2 핵심 문법과 실행 생명주기(`Event → Job → Runner → Step`) 완벽 이해.
- **실습 과제**:
  - `pull_request`, `workflow_dispatch` inputs, `paths-ignore`가 포함된 CI 워크플로우 작성.
  - `matrix` + `fail-fast: false` + `concurrency` 조합으로 PR 자동 취소 구성.
  - 반복 빌드 스텝을 **Composite Action**으로, 전사 배포 파이프라인을 **Reusable Workflow**로 각각 분리해 차이점 체득.

### 2단계: 보안 아키텍처 및 엔터프라이즈 운영 (3주차)
- **목표**: Domain 3 & Domain 4의 Zero-Trust 보안 모델과 Kubernetes 기반 러너·GitOps 분리 이해.
- **실습 과제**:
  - AWS IAM 또는 Azure Entra ID와 GitHub OIDC 신뢰 정책(`sub` 조건 포함) 연동 설계.
  - 모든 서드파티 액션을 40자 Commit SHA로 핀닝하고, `run:` 블록 내 `${{ github.event.* }}` 직접 참조를 `env:`로 리팩토링.
  - CI(GitHub Actions)에서 이미지 빌드·서명 후 GitOps 매니페스트 리포지토리에 PR/커밋하고, Argo CD가 Pull 동기화하는 흐름 설계.

### 3단계: 2,000문항 CBT 실전 압축 & 오답 클리닉 (4주차)
- **목표**: 시험 빈출 함정 패턴 체화 및 700점 이상 안정권 확보.
- **집중 점검 리스트**:
  - `permissions:` 일부 선언 시 미지정 스코프의 동작(`none`으로 잠김).
  - `if:` 조건식에서 `github.event.pull_request.head.repo.fork` 판별 및 상태 함수(`always()`, `failure()`) 조합.
  - `cache` 키 폴백(`restore-keys`)과 `upload-artifact` 보존 기간(`retention-days`) 차이.
  - Self-hosted Runner를 퍼블릭 리포지토리에 연결하면 안 되는 이유.

---

## 5. 공식 학습 리소스 (Official Resources)

- **Microsoft Learn — GH-200 Study Guide & Learning Path**: `Automate your workflow with GitHub Actions` 및 공식 Exam GH-200 출제 기준 문서
- **GitHub Docs — Actions Security Hardening**: `Security hardening for GitHub Actions` (OIDC, Script Injection, Third-party Action Pinning, `GITHUB_TOKEN` 권한 가이드)
- **GitHub Docs — Actions Runner Controller (ARC)**: `Deploying runner scale sets with Actions Runner Controller` 공식 아키텍처 및 Helm 차트 가이드
- **OpenSSF / SLSA Framework**: `actions/attest-build-provenance` 및 공급망 보안 모범 사례
