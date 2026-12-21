# Domain 3: 모듈 아키텍처, Remote State 및 선언적 리팩토링 (25%)

Domain 3은 대규모 인프라를 재사용 가능한 **모듈(Module)** 로 구조화하고, 팀 협업을 위한 **원격 상태(Remote State) 잠금**, 그리고 **무중단 선언적 리팩토링(`moved`, `import`, `removed`)** 을 다룹니다.

---

## 1. 모듈(Module) 설계 원칙과 버전 관리

### 1.1 Root Module vs Child Module
- **Root Module**: `terraform init`/`apply`를 직접 실행하는 현재 작업 디렉터리의 `.tf` 파일 집합입니다.
- **Child Module**: `module "vpc" { ... }` 블록으로 호출되는 재사용 가능한 디렉터리입니다. 모듈 내부의 리소스에 접근하려면 반드시 Child Module이 `output` 블록을 선언해야 하며, 부모는 `module.<모듈명>.<출력명>`으로 참조합니다.

### 1.2 모듈 소스(Source)와 버전 고정 전략
| 모듈 출처 | `source` 표기 예시 | 버전 고정(`version` 인자) 지원 여부 |
| :--- | :--- | :---: |
| **Terraform Registry (Public/Private)** | `"terraform-aws-modules/vpc/aws"` | **지원 (`version = "~> 5.0"`)** |
| **로컬 경로 (Local Path)** | `"./modules/network"` | **미지원** (디렉터리 그대로 참조) |
| **Git 저장소 (GitHub 등)** | `"git::https://github.com/org/repo.git//vpc?ref=v1.2.0"` | `version` 인자 미지원 → **`?ref=<태그/커밋>` 사용** |
| **S3 / HTTP Archive** | `"s3::https://s3.amazonaws.com/bucket/mod.zip"` | URL/버전 경로로 구분 |

> **🎯 실전/시험 함정: 로컬 모듈과 Git 모듈에 `version` 인자를 쓸 수 있는가?**
> **불가능합니다.** `version` 메타 인자는 오직 **Terraform Registry(Public 또는 HCP Terraform Private Registry)** 에서 모듈을 가져올 때만 유효합니다. Git 저장소는 URL 끝에 `?ref=v1.2.0`을 붙여야 하고, 로컬 모듈은 버전 제약을 지원하지 않습니다.

---

## 2. Remote State, S3 네이티브 잠금(`use_lockfile`), 그리고 State 공유

### 2.1 S3 Backend의 진화: DynamoDB에서 S3 Native Locking으로
여러 엔지니어나 CI 파이프라인이 동시에 `terraform apply`를 실행하면 State 파일이 손상(Race Condition)될 수 있습니다. 이를 방지하는 것이 **State Locking**입니다.

```hcl
terraform {
  backend "s3" {
    bucket       = "my-corp-terraform-state"
    key          = "prod/network/terraform.tfstate"
    region       = "ap-northeast-2"
    encrypt      = true
    use_lockfile = true # Terraform v1.10+ 네이티브 S3 잠금 (DynamoDB 불필요!)
  }
}
```
- **Terraform v1.10 미만(구식)**: `dynamodb_table = "tf-locks"` 필수 (별도 DynamoDB 테이블 비용/관리 부담).
- **Terraform v1.10 이상(최신 004 시험 기준)**: S3의 Conditional Write(`If-None-Match`) 기능을 활용하는 **`use_lockfile = true`** 가 표준입니다. 잠금 해제가 비정상 종료로 풀리지 않았을 때만 최후의 수단으로 `terraform force-unlock <LOCK_ID>`를 사용합니다.

### 2.2 워크스페이스 간 State 데이터 공유: `terraform_remote_state`
네트워크 팀이 만든 VPC ID를 애플리케이션 팀의 별도 State에서 읽어오려면 `terraform_remote_state` 데이터 소스를 사용합니다(또는 AWS SSM Parameter Store / HCP Outputs 공유 권장).
```hcl
data "terraform_remote_state" "network" {
  backend = "s3"
  config = {
    bucket = "my-corp-terraform-state"
    key    = "prod/network/terraform.tfstate"
    region = "ap-northeast-2"
  }
}

resource "aws_instance" "app" {
  subnet_id = data.terraform_remote_state.network.outputs.private_subnet_ids[0]
}
```

> **🎯 실전/시험 함정: `backend` 블록 내부에서 변수(`var.*`)를 사용할 수 있는가?**
> **사용할 수 없습니다!** `terraform init` 단계에서 백엔드가 초기화되는 시점에는 아직 입력 변수(`var.*`)나 `locals`가 평가되기 전이므로, `backend` 블록 안에는 오직 **정적 문자열(Literal)** 만 허용됩니다. 환경별 동적 설정이 필요하면 `-backend-config="key=prod/app.tfstate"` CLI 옵션을 사용합니다.

---

## 3. 선언적 리팩토링 3대 블록 (`moved`, `import`, `removed`) & 드리프트 탐지

기존 `003` 시절에는 리소스 이름을 바꾸거나 기존 인프라를 가져올 때 명령형 CLI(`state mv`, `import`, `state rm`)를 썼지만, **로컬에서 즉시 State를 덮어쓰기 때문에 팀원 리뷰와 `plan` 검증이 불가능**했습니다. **Terraform v1.1 ~ v1.7+ 및 `004` 시험에서는 HCL 선언적 블록이 정석**입니다.

| 리팩토링 목적 | 구식 명령형 CLI (비권장) | 최신 선언적 HCL 블록 (권장) | 핵심 동작 및 장점 |
| :--- | :--- | :--- | :--- |
| **리소스 주소/모듈 이동** | `terraform state mv` | **`moved { from = ... to = ... }`** | 기존 리소스 파괴 없이 State 내 주소만 안전하게 이전 (`plan`에서 `moved` 확인) |
| **기존 클라우드 리소스 편입** | `terraform import` | **`import { to = ... id = ... }`** | `terraform plan -generate-config-out=generated.tf`로 HCL 코드까지 자동 생성 |
| **State에서만 분리(실물 유지)** | `terraform state rm` | **`removed { from = ... lifecycle { destroy = false } }`** | 실제 클라우드 인프라는 삭제하지 않고 Terraform 관리 목록에서만 제외 |
| **인프라 드리프트(Drift) 탐지** | `terraform refresh` | **`terraform plan -refresh-only`** | 실제 변경 사항을 먼저 검토한 뒤 `apply -refresh-only`로 State만 안전하게 동기화 |

```hcl
# 1. 리소스 이름 변경 또는 모듈 내부로 이동 시 무중단 이전
moved {
  from = aws_s3_bucket.logs
  to   = module.logging.aws_s3_bucket.this
}

# 2. 수동으로 만든 기존 S3 버킷을 코드로 편입
import {
  to = aws_s3_bucket.legacy
  id = "my-legacy-manual-bucket"
}

# 3. 실제 리소스는 살려두고 Terraform State 관리에서만 제거
removed {
  from = aws_iam_user.temp_admin
  lifecycle {
    destroy = false # true로 설정 시 실제 리소스도 함께 삭제됨에 주의!
  }
}
```

> **🎯 실전/시험 함정: `terraform refresh`를 단독으로 쓰면 안 되는 이유**
> `terraform refresh` 명령은 사용자 확인(Prompt) 없이 즉시 실제 클라우드 상태를 읽어 State 파일을 덮어씁니다. 만약 누군가 실수로 콘솔에서 리소스를 삭제했다면 `refresh`가 이를 정상 상태로 간주해 State에서 지워버릴 수 있습니다. 따라서 반드시 **`terraform plan -refresh-only`** 로 변경 내역을 먼저 검증한 후 `terraform apply -refresh-only`를 실행해야 합니다.


---

## 5. 실전 HCL Lab: S3 네이티브 잠금 (`use_lockfile`) & 선언적 리팩토링 3종

```hcl
# Terraform 1.10+: 별도 DynamoDB 테이블 없이 S3 Conditional Write만으로 State 잠금!
terraform {
  backend "s3" {
    bucket       = "my-org-tfstate-prod"
    key          = "network/vpc/terraform.tfstate"
    region       = "ap-northeast-2"
    encrypt      = true
    use_lockfile = true # .tflock 파일 기반 S3 네이티브 잠금 활성화
  }
}

# 1) 기존 클라우드 리소스를 코드/State로 안전 편입 (terraform plan -generate-config-out=generated.tf)
import {
  to = aws_s3_bucket.legacy_logs
  id = "company-legacy-audit-logs"
}

# 2) count -> for_each 또는 모듈 경로 이동 시 무중단 State 주소 이관
moved {
  from = aws_subnet.public[0]
  to   = module.vpc.aws_subnet.public["ap-northeast-2a"]
}

# 3) 실제 클라우드 리소스는 유지한 채 Terraform State 관리에서만 안전 분리
removed {
  from = aws_iam_role.legacy_admin
  lifecycle {
    destroy = false
  }
}
```


---

## 6. 모듈 아키텍처 모범 사례 · 표준 파일 구조 & `import -generate-config-out` 실전

### 6.1 Terraform 표준 모듈 디렉토리 구조 (Standard Module Structure)
```text
modules/vpc-network/
├── main.tf        # 핵심 리소스 정의 (vpc, subnets, nat_gateway)
├── variables.tf   # 입력 변수 (type, default, validation 블록 필수)
├── outputs.tf     # 외부 노출 출력값 (vpc_id, private_subnet_ids)
├── versions.tf    # terraform { required_version, required_providers }
└── README.md      # 입출력 명세 및 사용 예시 (terraform-docs 자동 생성)
```

### 6.2 모듈 설계 4대 원칙
1. **모듈 내부에 `provider` 블록 금지**: 모듈 안에 하드코딩된 `provider "aws" { region = ... }` 를 넣으면 호출 측의 `for_each` / `count` / `depends_on` 메타 인자를 모듈에 적용할 수 없습니다! 대신 `configuration_aliases`로 전달받습니다.
2. **모듈 내부에 `backend` 블록 금지**: 백엔드는 오직 **루트 모듈(Root Module)** 에만 1회 선언합니다.
3. **모듈 소스 버전 핀닝**: Public/Private Registry(`version = "~> 5.0"`) 또는 Git 태그(`?ref=v2.1.0` 또는 커밋 SHA `?ref=a1b2c3d`)로 반드시 버전을 고정합니다.
4. **기존 인프라 자동 코드화**:
   ```bash
   # import 블록만 작성한 뒤 아래 명령 실행 시 generated.tf에 HCL 리소스 코드 자동 생성!
   terraform plan -generate-config-out=generated.tf
   ```


---

## 7. 실전 Remote State 아키텍처 · 드리프트 복구 · State 수술(Surgery) 플레이북

### 7.1 Workspace / 디렉토리 기반 환경 격리(Environment Isolation) 패턴 비교

| 격리 패턴 | 장점 | 단점 & 권장 여부 |
| :--- | :--- | :--- |
| **디렉토리 분리 (`envs/dev/`, `envs/prod/`)** | 환경별 **독립 Backend, 독립 자격증명, 독립 모듈 버전** 적용 가능 — Prod 안전성 100% | 약간의 보일러플레이트(Terragrunt/공통 모듈로 해결) → **엔터프라이즈 표준!** |
| **HCP Terraform Workspaces** | UI/API 기반 환경별 변수·RBAC·OIDC 자격증명·Sentinel 정책 완벽 격리 | HCP Terraform 유료/클라우드 연동 필요 → **클라우드 네이티브 팀 표준!** |
| **OSS CLI Workspaces (`terraform workspace new prod`)** | 단일 코드베이스로 빠른 복제 | **동일한 Backend 버킷과 동일한 AWS 자격증명 공유** → 실수로 Prod 파괴 위험 높아 비권장! |

### 7.2 State 복구 & 비상 수술 4대 CLI 명령
1. **`terraform state list` / `terraform state show <addr>`**: 현재 State에 기록된 리소스 주소와 실제 속성(ID, ARN) 조회.
2. **`terraform state pull > backup.tfstate` / `terraform state push`**: 원격 State를 로컬 JSON으로 백업 후 수동 복구(항상 수정 전 백업 필수!).
3. **`terraform plan -refresh-only` → `terraform apply -refresh-only`**: 콘솔에서 누군가 수동 변경한 태그/설정을 안전하게 Plan 검토 후 State에 동기화.
4. **선언적 `moved` + `import` + `removed`**: Terraform 1.5~1.7+에서는 구식 `state mv` / `import` / `state rm` 명령형 CLI 대신 **반드시 HCL 블록으로 선언해 Git PR 리뷰를 거치는 것**이 정석입니다.


---

## 8. 실전 Terraform 대규모 멀티 계정/모듈 오케스트레이션 & State 분리 전략

### 8.1 Monolithic State vs Layered (Micro-State) Architecture

수백 개의 리소스(VPC + EKS + RDS + S3 + IAM + App)를 단일 `terraform.tfstate` 에 몰아넣으면 ① `plan` 시간이 10분 이상 걸리고, ② 1개 앱 수정 시 전체 네트워크 Blast Radius 위험에 노출되며, ③ 팀 간 Lock 경합이 발생합니다.

```text
infra/
├── 01-network/        (VPC, Subnets, TGW — 변경 빈도: 월 1회, State A)
├── 02-data-platform/  (Aurora, ElastiCache, S3 — 변경 빈도: 주 1회, State B)
└── 03-app-services/   (ECS/EKS Apps, ALB — 변경 빈도: 일 10회, State C)
```

* **계층 간 데이터 연결 모범 사례**:
  - `01-network` 가 `aws_ssm_parameter` (또는 `tfe_outputs`) 로 `vpc_id`, `private_subnet_ids` 를 발행하면, `03-app-services` 는 `data "aws_ssm_parameter"` 로 안전하게 읽어옵니다.
  - 이 방식은 `terraform_remote_state` 와 달리 **상위 계층의 전체 State JSON 읽기 권한(민감 정보 노출 위험)** 이 전혀 필요 없습니다!

### 8.2 대규모 리팩토링 실전: `count` → `for_each` 무중단 전환
```hcl
# 기존: count = length(var.buckets) 로 생성되어 주소가 aws_s3_bucket.logs[0], [1] 이던 경우
# 변경: for_each = toset(var.buckets) 로 바꾸면서 moved 블록으로 실제 S3 삭제/재생성 0건 보장!
moved {
  from = aws_s3_bucket.logs[0]
  to   = aws_s3_bucket.logs["app-audit-logs"]
}
moved {
  from = aws_s3_bucket.logs[1]
  to   = aws_s3_bucket.logs["vpc-flow-logs"]
}
```
