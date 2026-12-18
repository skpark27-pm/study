# HashiCorp Terraform Associate (004 / 003) 종합 학습 가이드

> **2026년 최신 시험 기준(TA-004-P, Terraform v1.12)** 을 완벽 반영한 선언적 IaC 심층 교재 및 **2,000문항 고난도 무중복 CBT**입니다.

![Terraform Core Workflow](images/01_tf_core_workflow.svg)

## 1. 시험 블루프린트 및 개편 핵심 (`003` → `004`)

HashiCorp Terraform Associate 시험은 2026년 1월 **TA-004-P (004)** 로 개편되면서 Terraform **v1.10 ~ v1.12** 기반의 최신 보안·상태관리·리팩토링 표준을 전면 반영했습니다. 기존 `003`의 핵심 IaC 철학(선언적 구성, State 기반 드리프트 관리, 모듈 재사용, HCP Terraform 거버넌스)은 그대로 유지하되, **실무 프로덕션에서 State 평문 노출과 명령형 CLI 리팩토링의 위험을 제거하는 최신 선언적 기능**이 대거 출제됩니다.

| 평가 항목 | 세부 시험 정보 (`TA-004-P` / `003` 호환) |
| :--- | :--- |
| **시험 코드 및 버전** | `TA-004-P` (Terraform **v1.12** 기준 · 기존 `003` 핵심 개념 100% 포함) |
| **문항 수 / 시험 시간** | 약 **57문항** (객관식 단일/다중 선택, 참/거짓, 빈칸 채우기) · **60분** |
| **합격 기준 / 응시료** | **70% 이상** (Scaled Score 700점대 수준) · USD \$70.50 (세금 별도) |
| **유효 기간** | 취득일로부터 **2년** (만료 전 재시험 또는 상위 Professional 응시) |
| **선수 지식 권장** | 기본 터미널/Git 사용법, 클라우드(AWS/Azure/GCP 중 1개) 기초 개념 |

---

## 2. 도메인별 출제 비중 및 핵심 역량 표

시험은 4개 핵심 도메인으로 구성되며, **Domain 2(30%)** 와 **Domain 1·3(각 25%)** 이 전체 점수의 80%를 차지합니다.

| 도메인 | 비중 | 핵심 평가 주제 | 주요 출제 키워드 |
| :--- | :---: | :--- | :--- |
| **Domain 1** | **25%** | IaC 개념, 프로바이더 및 핵심 워크플로우 | `init`/`validate`/`plan`/`apply`/`destroy`, `.terraform.lock.hcl`, `~>` 버전 제약, `-replace`, 플러그인 아키텍처 |
| **Domain 2** | **30%** | HCL 고급 구성, 표현식 및 시크릿 보호 | `for_each` vs `count`, `ephemeral` & `*_wo`, `sensitive`, `dynamic`, `for`, `lifecycle`, `precondition`/`check` |
| **Domain 3** | **25%** | 모듈 아키텍처, Remote State 및 선언적 리팩토링 | `moved`·`import`·`removed` 블록, S3 `use_lockfile = true`, `-refresh-only`, `terraform_remote_state`, 모듈 버전 고정 |
| **Domain 4** | **20%** | HCP Terraform, 워크스페이스 격리 및 Policy-as-Code | CLI vs HCP Workspace, Projects, Variable Sets, OIDC Dynamic Credentials, Sentinel/OPA, Health Assessments |

---

## 3. 2025~2026년 Terraform v1.10–v1.12 핵심 신기능 요약 (`004` 필출)

기존 003 대비 004 시험에서 변별력을 가르는 4대 최신 기능입니다. "왜 기존 방식이 위험했고, 새 기능이 무엇을 해결하는가"를 반드시 이해해야 합니다.

1. **`ephemeral` 값 & Write-Only (`*_wo`) 인자 (Terraform v1.10 ~ v1.11)**
   - **기존 한계**: `sensitive = true`는 터미널 출력만 가릴 뿐 **`terraform.tfstate`와 `.tfplan` 파일에는 평문으로 저장**되었습니다.
   - **최신 표준**: `ephemeral` 리소스/변수와 `*_wo` (예: `password_wo`, `password_wo_version`) 인자를 사용하면 비밀번호·임시 토큰·세션 키가 **State와 Plan 파일에 절대 기록되지 않습니다**.
2. **S3 네이티브 State 잠금 (`use_lockfile = true`, Terraform v1.10+)**
   - **기존 한계**: AWS S3 백엔드에서 동시 실행 방지(State Locking)를 위해 별도 **DynamoDB 테이블**(`dynamodb_table`)을 구축·유지해야 했습니다.
   - **최신 표준**: S3의 조건부 쓰기(Conditional Writes, `If-None-Match`)를 활용하는 `use_lockfile = true` 옵션이 도입되어 **DynamoDB 없이도 안전한 원격 잠금**이 가능합니다(`dynamodb_table`은 deprecated 방향).
3. **선언적 리팩토링 3대 블록 (`moved`, `import`, `removed`)**
   - **기존 한계**: `terraform state mv`, `terraform import`, `terraform state rm`은 로컬에서 즉시 State를 변경해 `plan` 사전 검증이나 Git PR 리뷰가 불가능했습니다.
   - **최신 표준**: HCL 코드에 `moved {}`, `import {}` (`-generate-config-out`), `removed {}` (`lifecycle { destroy = false }`) 블록을 선언하여 **CI/CD 파이프라인과 코드 리뷰를 거쳐 무중단·감사 가능한 상태 변경**을 수행합니다.
4. **지속적 인프라 검증 `check` 블록 vs 중단형 `precondition`/`postcondition`**
   - `precondition`/`postcondition`은 조건 위반 시 Plan/Apply를 **즉시 중단(Hard Fail)** 시키지만, `check` 블록은 배포를 막지 않고 **비차단 경고(Warning)** 만 발생시켜 엔드포인트 헬스 체크 등 지속 검증에 사용합니다.

---

## 4. 3단계 합격 학습 로드맵

| 단계 | 학습 목표 | 권장 학습 전략 |
| :--- | :--- | :--- |
| **1단계: 구조·원리 확립** | IaC 선언적 모델과 Core-Provider-State 삼각 구조 이해 | **Domain 1·3** 정독 후 `init` → `plan` → `apply` 실행 흐름과 `.terraform.lock.hcl` 역할 완벽 암기 |
| **2단계: HCL·보안 심화** | 30% 최다 배점 영역 및 004 신규 문법 마스터 | **Domain 2**의 `for_each` vs `count`, `ephemeral`+`*_wo`, `lifecycle` 규칙, `check` 블록 코드 직접 작성 |
| **3단계: 거버넌스·실전 CBT** | HCP Terraform 워크플로우 및 함정 선지 소거 훈련 | **Domain 4**와 **용어사전** 복습 후 2,000문항 CBT에서 오답 선지("State 평문 저장 여부", "API 호출 여부") 집중 점검 |

---

## 5. 공식 HashiCorp 학습 리소스

- **Terraform Associate (004) 공식 시험 가이드**: [HashiCorp Certification Exam Overview](https://developer.hashicorp.com/certifications/infrastructure-automation)
- **Terraform 공식 문서 (v1.12 기준)**: [Terraform Language Documentation](https://developer.hashicorp.com/terraform/language)
- **HCP Terraform 공식 가이드**: [HCP Terraform Documentation](https://developer.hashicorp.com/terraform/cloud-docs)
- **HashiCorp Learn 실습 튜토리얼**: [Terraform Tutorials](https://developer.hashicorp.com/terraform/tutorials)
