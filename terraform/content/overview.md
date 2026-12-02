# HashiCorp Terraform Associate (004 / 003) 종합 학습 가이드

> **2026년 최신 시험 기준(TA-004-P, Terraform v1.12)** 을 완벽 반영한 선언적 IaC 심층 교재 및 **2,000문항 고난도 무중복 CBT**입니다.

![Terraform Core Workflow](images/01_tf_core_workflow.svg)

## 1. 시험 구조 및 2026년 핵심 변화 (`003` → `004`)

| 항목 | 세부 내용 |
| :--- | :--- |
| **시험 코드** | `TA-004-P` (2026년 1월 개편, Terraform v1.12 기준 · 기존 003 호환) |
| **문항 / 시간 / 합격** | 약 57문항 · 60분 · 70% 이상 합격 |
| **2026 핵심 신기능** | `ephemeral` 값 & Write-Only(`*_wo`) 인자, S3 네이티브 잠금(`use_lockfile = true`), 선언적 `import`·`moved`·`removed` 블록, `check` 블록 |

## 2. 4대 핵심 영역 학습 로드맵

1. **D1: IaC · 프로바이더 · 핵심 워크플로우 (25%)** — `init`/`validate`/`plan`/`apply`, `.terraform.lock.hcl`, `~>` 버전 제약, `-replace`
2. **D2: HCL 고급 구성 & 시크릿 보호 (30%)** — `for_each` vs `count`, `ephemeral` & `*_wo`, `dynamic` vs `for`, `lifecycle`, `precondition`/`check`
3. **D3: 모듈 · Remote State · 선언적 리팩토링 (25%)** — `moved`·`import`·`removed` 블록, S3 `use_lockfile`, `-refresh-only` 드리프트 탐지
4. **D4: HCP Terraform & Policy-as-Code (20%)** — Projects/Workspaces, Sentinel/OPA, Variable Sets, Dynamic Credentials, Health Assessments
