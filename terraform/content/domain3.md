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
---

## 9. `terraform.tfstate` JSON 스키마 해부 & State 잠금(Locking) 내부 메커니즘

Terraform State는 HCL 코드와 실제 클라우드 API 사이의 **단일 진실 공급원(Mapping Registry)** 입니다. State 파일 구조를 정확히 알면 손상된 State 복구, `serial`/`lineage` 충돌 해결, 민감 정보 감사까지 완벽히 수행할 수 있습니다.

### 9.1 `terraform.tfstate` (Format Version 4) 내부 구조 해부

```json
{
  "version": 4,
  "terraform_version": "1.12.0",
  "serial": 42,
  "lineage": "7c9b1e2a-4d5f-419c-9c8a-0f1d2e3a4b5c",
  "outputs": {
    "vpc_id": {
      "value": "vpc-0abc12345def67890",
      "type": "string"
    }
  },
  "resources": [
    {
      "module": "module.network",
      "mode": "managed",
      "type": "aws_subnet",
      "name": "private",
      "provider": "provider[\"registry.terraform.io/hashicorp/aws\"]",
      "instances": [
        {
          "index_key": "ap-northeast-2a",
          "schema_version": 1,
          "attributes": { "id": "subnet-0111222333", "cidr_block": "10.0.10.0/24" },
          "sensitive_attributes": [],
          "dependencies": ["module.network.aws_vpc.main"]
        }
      ]
    }
  ]
}
```

* **`serial` (단조 증가 정수)**: State가 변경될 때마다 1씩 증가합니다. 원격 백엔드에 `serial = 42`가 있는데 로컬에서 이전 `serial = 40`을 `terraform state push` 하려고 하면 덮어쓰기 방지를 위해 거부됩니다.
* **`lineage` (UUID)**: `terraform init` 시 생성되는 고유 식별자입니다. 실수로 완전히 다른 워크스페이스의 State 파일로 덮어쓰는 참사를 막기 위해, 백엔드 State와 `lineage`가 다르면 Push가 차단됩니다.
* **`dependencies` 배열**: 코드에서 리소스가 삭제되었더라도 State 안에 저장된 `dependencies` 정보 덕분에 Terraform이 삭제 순서(서브넷 먼저 삭제 후 VPC 삭제)를 정확히 계산합니다.

### 9.2 S3 Native Locking (`use_lockfile = true`) 내부 동작 원리

| 항목 | 구형 방식 (`dynamodb_table`) | 최신 표준 (`use_lockfile = true`, Terraform v1.10+) |
| :--- | :--- | :--- |
| **잠금 저장소** | 별도 DynamoDB 테이블 (`LockID` 파티션 키) | 동일 S3 버킷 내 `<key>.tflock` 객체 |
| **원자성 보장 메커니즘** | DynamoDB `PutItem` Conditional Write | Amazon S3 **Conditional Write (`If-None-Match: *`)** |
| **추가 인프라 비용/관리** | DynamoDB 테이블 생성·IAM 권한·백업 별도 관리 | **추가 리소스 0개** (S3 PutObject/GetObject/DeleteObject 권한만 있으면 됨) |
| **강제 잠금 해제** | `terraform force-unlock <LOCK_ID>` | 동일하게 `terraform force-unlock <LOCK_ID>` 사용 |

> **실무 주의**: `use_lockfile = true`를 쓰려면 AWS S3 버킷 자체의 조건부 쓰기(2024년 8월 이후 모든 리전 기본 지원)를 활용하며, S3 호환 사설 스토리지(오래된 MinIO 등)가 `If-None-Match` 헤더를 미지원하면 기존 DynamoDB 또는 HTTP/Consul 백엔드를 써야 합니다.

---

## 10. 엔터프라이즈 모듈 거버넌스: Composition 패턴 & Source 프로토콜

대규모 조직에서 수백 개의 리소스를 단일 Root 모듈에 몰아넣으면 Plan 한 번에 15분이 걸리고 폭발 반경(Blast Radius)이 걷잡을 수 없이 커집니다.

### 10.1 Deeply Nested Modules vs Module Composition (합성 패턴)

* **안티패턴 (과도한 중첩)**: `Root → App → Network → Subnet → Route` 처럼 4~5단계 깊이로 모듈을 중첩하면 하위 모듈 변수 하나를 바꾸기 위해 중간 모듈 4개를 모두 수정(Pass-through Boilerplate)해야 합니다.
* **HashiCorp 권장 모범 사례 (Module Composition)**:
  1. 각 도메인 모듈은 가급적 **최대 1~2단계 깊이**로 얇고 독립적으로 유지합니다 (`vpc`, `eks`, `rds`).
  2. 상위 모듈의 출력을 하위 모듈의 입력으로 Root Module 레벨에서 조립(Compose)합니다.
  3. 리소스 참조가 필요할 때는 모듈 내부에 `data` 소스를 남발하기보다 **명시적 입력 변수(Dependency Inversion)** 로 ID/ARN을 주입해 테스트 용이성(`mock_provider`)을 극대화합니다.

### 10.2 모듈 `source` 5대 프로토콜 및 서브디렉터리 문법

| 소스 유형 | 정확한 HCL `source` 문법 | 버전 제어 및 특징 |
| :--- | :--- | :--- |
| **로컬 경로** | `source = "./modules/vpc"` (`./` 또는 `../` 필수) | 모노레포 내부 개발; `version` 인자 사용 불가 |
| **Public/Private Registry** | `source = "terraform-aws-modules/vpc/aws"` | `version = "~> 5.13"` 인자 지원 (Registry 전용) |
| **Git 저장소 + 태그 + 하위경로** | `source = "git::https://github.com/org/infra.git//modules/eks?ref=v2.4.0"` | `//` 뒤에 저장소 내 하위 폴더 지정, `?ref=`로 불변 태그/커밋 SHA 고정 |
| **Git SSH (사내 GitLab/GitHub)** | `source = "git::ssh://git@github.com/org/private-mods.git?ref=v1.0.0"` | CI 러너의 SSH Agent / Deploy Key 인증 연동 |
| **S3 / GCS 버킷 아카이브** | `source = "s3::https://s3-ap-northeast-2.amazonaws.com/my-mods/vpc-v1.zip"` | 폐쇄망/사내 아티팩트 저장소 배포 시 활용 |

---

## 11. 선언적 리팩토링 심화 Lab: `import` + `moved` + `removed` 복합 수술 & State Surgery

### 11.1 복합 리팩토링 시나리오 (레거시 수동 리소스 편입 + 모듈화 + 안전 분리)

```hcl
# refactor.tf — 기존 수동 생성된 보안그룹을 편입하고, 기존 루트 S3 버킷을 모듈로 무중단 이관하며, 레거시 IAM 유저는 State에서만 분리

# [Case 1] 콘솔에서 수동 만든 보안 그룹을 코드 자동 생성과 함께 선언적 Import (v1.5+)
# 실행: terraform plan -generate-config-out=generated_sg.tf
import {
  to = aws_security_group.legacy_api
  id = "sg-0a1b2c3d4e5f67890"
}

# [Case 2] 루트에 있던 여러 리소스를 module.observability 내부로 무중단 이동
# chaining 지원: A -> B 후 추후 B -> C 로 또 옮겨도 기존 moved 블록 유지 시 자동 추적
moved {
  from = aws_cloudwatch_log_group.app
  to   = module.observability.aws_cloudwatch_log_group.app
}

moved {
  from = aws_kms_key.logs
  to   = module.observability.aws_kms_key.logs
}

# [Case 3] 타 팀이 인수해 별도 State로 관리할 DB 인스턴스를 파괴 없이(destroy = false) State에서만 제거
# 주의: removed 블록 사용 시 원래의 resource "aws_db_instance" "shared_legacy" {} 블록은 코드에서 지워야 함!
removed {
  from = aws_db_instance.shared_legacy

  lifecycle {
    destroy = false
  }
}
```

### 11.2 State 비상 수술 & 드리프트 복구 5대 CLI 매트릭스

| 발생 상황 | 증상 / 원인 | 최적 해결 명령 / 선언적 해법 |
| :--- | :--- | :--- |
| **클라우드 콘솔에서 태그/인스턴스 수동 변경됨** | Plan 시 예상치 못한 `~ update` Diff 발생 | ① 코드에 반영하거나 ② 콘솔 변경을 정본으로 인정 시 `terraform apply -refresh-only` 실행 |
| **CI 파이프라인 강제 종료로 State Lock 고착** | `Error acquiring the state lock: Lock Info: ID: ...` | 다른 파이프라인이 실제 실행 중인지 확인 후 `terraform force-unlock <LOCK_ID>` |
| **레거시 프로바이더 네임스페이스 변경 (`-/hashicorp/aws`)** | Terraform 업그레이드 시 State 내 프로바이더 주소 불일치 | `terraform state replace-provider registry.terraform.io/-/aws registry.terraform.io/hashicorp/aws` |
| **State가 손상되거나 잘못된 Apply 직후 긴급 롤백** | S3 Versioning이 켜진 원격 백엔드 사용 중 | S3 이전 버전 복구 또는 백업 JSON 확보 후 `terraform state push -force backup.tfstate` (최후 수단) |
| **특정 리소스 하나만 State에서 즉시 분리** | 로컬 긴급 조치 필요 (`removed` PR 대기 불가) | `terraform state rm 'module.legacy.aws_iam_user.bot'` (실제 클라우드 리소스는 유지됨) |

* **시험 함정**: `terraform refresh` 명령어는 사용자 확인 없이 곧바로 원격 State 파일을 덮어쓰므로 위험해 Deprecated 방향이며, 반드시 변경 내역을 먼저 검토할 수 있는 **`terraform plan -refresh-only` → `terraform apply -refresh-only`** 를 선택해야 합니다!
---

## 12. 실전 멀티 레이어(Layered) Remote State 아키텍처 완전 청사진

엔터프라이즈에서 하나의 거대한 State(`monolith.tfstate`)로 VPC, EKS, RDS, 앱을 모두 관리하면 작은 앱 태그 하나를 바꿀 때도 핵심 DB와 VPC까지 Refresh 스캔이 돌며 잠금이 걸립니다. 이를 해결하는 표준 아키텍처가 **계층형(Layered / Micro-State) 분리**입니다.

### 12.1 4계층 State 분리 모델 및 데이터 전달 경로

```text
[Layer 0: Foundation / Network] (state: network/terraform.tfstate)
   │  Outputs: vpc_id, private_subnet_ids, isolated_subnet_ids, vpc_endpoints
   ▼  (terraform_remote_state 또는 tfe_outputs / SSM Parameter Store 읽기 전용 참조)
[Layer 1: Data & Stateful Core] (state: data/terraform.tfstate)
   │  Outputs: rds_endpoint, aurora_cluster_arn, kms_key_arn, s3_datalake_bucket
   ▼
[Layer 2: Compute Platform (EKS / ECS)] (state: compute/terraform.tfstate)
   │  Outputs: eks_cluster_name, oidc_provider_arn, alb_security_group_id
   ▼
[Layer 3: Application Services] (state: apps/billing-api/terraform.tfstate)
      (각 마이크로서비스 팀이 독립 워크스페이스로 하루 20회 무중단 배포!)
```

### 12.2 `terraform_remote_state` vs SSM/Secrets Manager vs `tfe_outputs` 비교 Lab

```hcl
# Layer 2 (Compute)에서 Layer 0 (Network) 출력 읽기 — 방식 A: S3 terraform_remote_state
data "terraform_remote_state" "network" {
  backend = "s3"
  config = {
    bucket = "acme-terraform-state-prod"
    key    = "network/ap-northeast-2/terraform.tfstate"
    region = "ap-northeast-2"
  }
}

# 방식 B (더 안전한 최소 권한 디커플링): Layer 0가 SSM Parameter Store에 비민감 ID만 게시하고, Layer 2는 SSM만 읽음!
# → Layer 2 파이프라인에 Network 전체 State 파일 읽기 권한(민감 정보 포함 가능)을 주지 않아도 됨!
data "aws_ssm_parameter" "private_subnet_ids" {
  name = "/platform/network/prod/private_subnet_ids"
}

locals {
  # S3 remote_state 또는 SSM JSON 디코딩 중 아키텍처 표준 선택
  subnet_ids = jsondecode(data.aws_ssm_parameter.private_subnet_ids.value)
}
```

---

## 13. 실전 모듈 설계 심화: Dependency Inversion · Input/Output Contract · Semantic Versioning

### 13.1 재사용 가능한 엔터프라이즈 표준 모듈 작성 7대 규약

1. **표준 파일 분할 유지**: `main.tf`(핵심 리소스), `variables.tf`(모든 입력 변수 + `type` + `description` + `validation`), `outputs.tf`(외부 노출 속성 + `description`), `versions.tf`(`required_version` 및 `required_providers` 최소 버전 제약만 명시 — `~>`보다 `>=` 권장!).
2. **자식 모듈에 `backend` 및 `provider` 설정 블록 절대 금지**: 오직 Root Module만 백엔드와 프로바이더 인증을 소유합니다.
3. **모듈 내부에 `~>` 대신 하한선(`>=`) 위주 제약**: Root Module에서 최종 프로바이더 버전을 결정하고 Lock 파일로 잠그므로, 자식 모듈이 너무 좁은 `~> 5.4.0`을 걸면 여러 모듈 간 버전 충돌(Version Constraint Conflict)이 발생합니다.
4. **민감 출력 보호**: 자식 모듈이 반환하는 DB 접속 문자열이나 키에 `sensitive = true`가 빠지면 Root로 전파 시 경고 또는 에러가 발생하므로 `outputs.tf`에서 반드시 `sensitive = true`를 명시합니다.
5. **명시적 객체 출력 대신 필요한 속성 중심 노출**: 전체 `aws_vpc.this` 객체를 통째로 내보내는 것보다 `vpc_id`, `vpc_cidr_block`, `private_subnet_ids`처럼 계약(Contract)을 명확히 정의하면 내부 리팩토링(`moved`) 시 호출 측 코드가 깨지지 않습니다.
6. **`README.md` 및 `examples/` 제공**: Terraform Registry 표준에 맞춰 최소 1개의 동작 가능한 `examples/basic/main.tf`를 제공합니다.
7. **시맨틱 버저닝 (`vMAJOR.MINOR.PATCH`)**:
   - **MAJOR (`v2.0.0`)**: 필수 변수 추가, 기존 변수 삭제, 리소스 주소 변경(`moved` 미제공 시 파괴 유발) 등 하위 호환성 깨지는 변경.
   - **MINOR (`v1.5.0`)**: 선택적(`optional`) 변수 추가, 신규 기능 토글 추가 (기존 호출자 무영향).
   - **PATCH (`v1.4.2`)**: 버그 수정, 태그 로직 보완, 문서 업데이트.

### 13.2 `count` → `for_each` & 단일 모듈 → 중첩 모듈 복합 리팩토링 실전 퀴즈 Lab

```hcl
# 시나리오: 기존에 count로 만들었던 2개의 SQS 큐를 Map 기반 for_each로 바꾸고 동시에 module.messaging 안으로 이동
# [기존 주소]
#   aws_sqs_queue.workers[0]  (name = "email-queue")
#   aws_sqs_queue.workers[1]  (name = "billing-queue")
# [목표 주소]
#   module.messaging.aws_sqs_queue.workers["email"]
#   module.messaging.aws_sqs_queue.workers["billing"]

moved {
  from = aws_sqs_queue.workers[0]
  to   = module.messaging.aws_sqs_queue.workers["email"]
}

moved {
  from = aws_sqs_queue.workers[1]
  to   = module.messaging.aws_sqs_queue.workers["billing"]
}
```

* **검증 명령어**: `terraform plan` 실행 시 출력 상단에 **`Plan: 0 to add, 0 to change, 0 to destroy.`** 와 함께 `# aws_sqs_queue.workers[0] has moved to module.messaging.aws_sqs_queue.workers["email"]` 메시지가 표시되면 무중단 리팩토링이 100% 성공한 것입니다!

### 13.3 Domain 3 시험 최다 출제 함정 6선

1. **Remote Backend(`s3`, `azurerm`, `gcs`, `remote`) 사용 시 로컬에 `terraform.tfstate`가 남는가?** → 남지 않습니다(백엔드 마이그레이션 직전 백업본인 `.tfstate.backup`만 제외). 모든 읽기/쓰기와 잠금이 원격에서 직접 이루어집니다.
2. **S3 `backend` 블록 내부에 `var.bucket_name` 같은 변수를 쓸 수 있는가?** → **불가능!** `backend "s3" {}` 블록은 `terraform init`의 가장 초기 단계에서 파싱되므로 **변수(`var.*`), `locals`, 리소스 참조를 일절 허용하지 않습니다.** 동적 주입이 필요하면 `-backend-config="bucket=..."` 또는 `.tfbackend` 파일을 사용합니다.
3. **`terraform_remote_state`는 대상 워크스페이스의 민감하지 않은 `output`만 노출하는가?** → 기술적으로는 `outputs`만 읽을 수 있게 보이지만, S3 백엔드 등에서는 대상 State 파일 전체 JSON을 다운로드해 파싱하므로 **S3 버킷에 저장된 모든 시크릿까지 호출자가 읽을 수 있게 되는 보안 한계**가 있습니다.
4. **모듈 소스(`source`) 문자열에도 변수를 쓸 수 있는가?** → **불가능!** 모듈 설치 역시 `terraform init` 단계에서 정적으로 수행되므로 `source`와 `version`에는 리터럴 상수 문자열만 허용됩니다.
5. **`moved` 블록은 리소스가 아예 다른 AWS 계정이나 다른 State 파일로 옮겨질 때도 작동하는가?** → **불가능!** `moved` 블록은 **동일한 State 파일 내부의 주소 변경**만 처리합니다. 다른 워크스페이스/State로 옮기려면 출발지에서 `removed { lifecycle { destroy = false } }` + 목적지에서 `import {}` 조합을 써야 합니다!
6. **S3 `use_lockfile = true`를 켰을 때 어떤 IAM 권한이 필요한가?** → State 파일(`key`)과 같은 버킷 내 `.tflock` 객체에 대한 `s3:PutObject`, `s3:GetObject`, `s3:DeleteObject` 권한만 있으면 되며 DynamoDB 권한은 전혀 필요 없습니다.
---

## 14. 다중 Remote Backend 비교 (S3 · GCS · AzureRM · HTTP) & State 보안 아키텍처

Terraform은 클라우드별로 다양한 원격 백엔드를 지원하지만, 엔터프라이즈 프로덕션에서는 반드시 **① 전송 중/저장 시 암호화(TLS + KMS)**, **② 버전 관리(Versioning)**, **③ 동시 수정 방지(State Locking)**, **④ 최소 권한 접근 통제** 4요소를 모두 충족해야 합니다.

### 14.1 주요 Remote Backend 기술 스펙 정밀 비교표

| Backend 유형 | 암호화 (At Rest) | State Locking 메커니즘 | 버전 관리 / 복구 | 특이사항 및 시험 포인트 |
| :--- | :--- | :--- | :--- | :--- |
| **`s3`** (AWS) | SSE-S3 / SSE-KMS (`kms_key_id`) | **`use_lockfile = true`** (S3 Conditional Write, v1.10+) 또는 레거시 `dynamodb_table` | S3 Bucket Versioning | `encrypt = true` 권장; AWS STS `assume_role` 지원 |
| **`gcs`** (Google Cloud) | Google-managed 또는 CMEK (`encryption_key`) | GCS Object Generation Precondition **네이티브 자동 잠금** | GCS Object Versioning | 별도 DB 없이 기본 잠금 지원 (`prefix`로 경로 분리) |
| **`azurerm`** (Azure) | Azure Storage Encryption (AES-256) | Azure Blob **Lease** 네이티브 자동 잠금 | Blob Soft Delete & Versioning | `use_azuread_auth = true`로 Storage Access Key 대신 Entra ID 인증 권장 |
| **`remote` / `cloud`** | HCP Terraform 플랫폼 AES-256 | HCP Terraform 내장 분산 잠금 | UI/API 무제한 State 히스토리 | `cloud {}` 블록은 `backend` 블록과 동시 선언 불가 |
| **`http`** | 백엔드 서버 구현에 따름 | `LOCK` / `UNLOCK` HTTP 메서드 지원 시 가능 | 서버 측 구현에 의존 | GitLab Managed Terraform State가 대표적 `http` 백엔드 활용 사례 |

### 14.2 State 버킷 엔터프라이즈 보안 잠금 HCL 패턴 (S3 예시)

```hcl
# state_bucket_bootstrap.tf — State 저장소 자체를 보호하는 최소 보안 기준선
resource "aws_s3_bucket" "tfstate" {
  bucket = "acme-org-tfstate-ap-northeast-2"
  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_s3_bucket_versioning" "tfstate" {
  bucket = aws_s3_bucket.tfstate.id
  versioning_configuration {
    status = "Enabled" # 실수/손상 시 이전 State JSON 즉시 복구 필수!
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "tfstate" {
  bucket = aws_s3_bucket.tfstate.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.tfstate.arn
    }
    bucket_key_enabled = true
  }
}

resource "aws_s3_bucket_public_access_block" "tfstate" {
  bucket                  = aws_s3_bucket.tfstate.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
```

---

## 15. 대규모 모듈 테스트(`override_module`) & State 드리프트 자동 감지 CI 파이프라인

자식 모듈을 호출하는 상위 Composition 모듈을 테스트할 때, 실제 하위 VPC/EKS 모듈을 생성하지 않고 `override_module`로 하위 모듈의 출력만 모킹(Mocking)하면 복잡한 멀티 레이어 조합 로직을 1초 만에 검증할 수 있습니다.

### 15.1 `override_module` 단위 테스트 & GitHub Actions Drift 탐지 Lab

```hcl
# tests/app_layer.tftest.hcl — 하위 network 모듈 전체를 가짜 출력으로 대체하여 상위 앱 계층만 테스트
mock_provider "aws" {}

override_module {
  target = module.network
  outputs = {
    vpc_id             = "vpc-mock-99999"
    private_subnet_ids = ["subnet-mock-1a", "subnet-mock-1c"]
  }
}

run "verify_ecs_uses_injected_subnets" {
  command = plan

  assert {
    condition     = length(aws_ecs_service.api.network_configuration[0].subnets) == 2
    error_message = "ECS 서비스는 module.network에서 전달받은 2개의 프라이빗 서브넷에 배치되어야 합니다."
  }
}
```

```bash
# [야간 Cron Drift Check 스크립트] 클라우드 콘솔 수동 변경 여부만 비파괴 점검
terraform init -input=false
set +e
terraform plan -refresh-only -detailed-exitcode -lock=false -no-color > drift-report.txt
DRIFT_CODE=$?
set -e

if [ "$DRIFT_CODE" -eq 2 ]; then
  echo "[DRIFT DETECTED] 콘솔에서 수동 변경된 리소스가 감지되었습니다!"
  # Slack Webhook으로 drift-report.txt 요약 전송 후 SRE 검토 (자동 덮어쓰기 금지!)
fi
```

* **아키텍처 핵심 원칙**: 야간 Drift 탐지 잡에서 무조건 `terraform apply -auto-approve`를 돌려 원복하는 것은 위험합니다. 장애 대응 중 SRE가 임시로 스케일아웃한 인스턴스 수를 자동화로 되돌려 버릴 수 있으므로, 탐지(`-refresh-only -detailed-exitcode`) 후 사람이 판단해 코드 반영 또는 원복을 결정하는 것이 정석입니다.
---

## 16. 실전 다중 환경 디렉토리 구조 vs CLI Workspace 비교 & `moved` 체이닝 아키텍처 Lab

실제 엔터프라이즈 조직에서는 `dev` / `staging` / `prod` 환경을 격리할 때 단순 `terraform workspace` 하나에 의존하기보다 **환경별 루트 디렉토리 분리 + 공통 버전 고정 모듈 호출** 구조를 표준으로 채택합니다.

### 16.1 디렉토리 기반 환경 격리(Directory-Based Separation) 표준 레이아웃

```text
infra-repo/
├── modules/
│   └── app-stack/                 # 재사용 가능한 버전 관리 모듈 (main.tf, variables.tf, outputs.tf)
└── environments/
    ├── dev/
    │   ├── backend.tf             # key = "env/dev/app.tfstate" (개발용 AWS 계정)
    │   ├── terraform.tfvars       # instance_type = "t4g.small", min_capacity = 1
    │   └── main.tf                # module "app" { source = "../../modules/app-stack" }
    ├── staging/
    │   ├── backend.tf             # key = "env/staging/app.tfstate"
    │   └── main.tf
    └── prod/
        ├── backend.tf             # key = "env/prod/app.tfstate" (별도 운영 AWS 계정 OIDC Role!)
        ├── terraform.tfvars       # instance_type = "m7g.large", multi_az = true
        └── main.tf                # module "app" { source = "app.terraform.io/acme/app-stack/aws", version = "~> 2.1.0" }
```

* **아키텍처 장점**:
  1. `dev`에는 `main` 브랜치 커밋 시 최신 로컬 모듈이나 `-alpha` 버전을 즉시 배포해 테스트하고, `prod`에는 검증이 끝난 불변 모듈 버전(`version = "~> 2.1.0"`)만 단계적으로 승격(Promote)할 수 있습니다.
  2. Git PR 리뷰 시 `environments/prod/` 폴더 변경 여부만 봐도 운영 환경 영향도를 즉시 식별(`CODEOWNERS` 강제 리뷰어 지정)할 수 있습니다.

### 16.2 다단계 `moved` 체이닝(Chaining)과 버전 호환성 관리

```hcl
# 리팩토링 1차 (v1.1): 루트 리소스 -> module.storage 로 이동
moved {
  from = aws_s3_bucket.uploads
  to   = module.storage.aws_s3_bucket.uploads
}

# 리팩토링 2차 (v1.4): module.storage -> module.core_platform.module.storage 로 한 번 더 이동!
# 1차 moved 블록을 지우지 않고 유지하면, v1.0 State를 가진 늦은 환경도 A -> B -> C 경로를 한 번에 무중단 추적!
moved {
  from = module.storage.aws_s3_bucket.uploads
  to   = module.core_platform.module.storage.aws_s3_bucket.uploads
}
```

* **실전 주의**: `moved` 블록은 **로컬 소스(`source = "./modules/..."`) 또는 동일 Root State 내부**에서의 주소 이동을 추적합니다. 만약 외부 Terraform Registry 모듈 작성자가 내부 리소스 이름을 바꿀 때 `moved` 블록을 해당 모듈 내부에 포함해 배포하면, 모듈을 업그레이드하는 모든 사용자 환경에서도 파괴 없이 자동 State 이관이 이루어집니다!
