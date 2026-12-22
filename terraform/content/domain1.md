# Domain 1: IaC 개념, 프로바이더 및 핵심 워크플로우 (25%)

![Terraform Core Workflow](images/01_tf_core_workflow.svg)

## 1. 선언적(Declarative) IaC와 Terraform 아키텍처

**Infrastructure as Code (IaC)** 는 서버, 네트워크, 데이터베이스, IAM 정책 등 모든 인프라를 수동 콘솔 클릭이 아닌 **버전 관리가 가능한 코드(Git)** 로 정의·프로비저닝·관리하는 패러다임입니다.

- **선언적(Declarative) vs 명령형(Imperative)**
  - **명령형(예: Bash/AWS CLI 스크립트)**: "EC2를 1대 생성하고, 보안 그룹을 만들고, 태그를 붙여라"처럼 **절차(How)** 를 나열합니다. 재실행 시 중복 생성이나 오류가 발생하기 쉬워 멱등성(Idempotency) 보장이 어렵습니다.
  - **선언적(Terraform HCL)**: "VPC 안에 웹 서버 2대가 존재하는 최종 상태"라는 **목표 상태(Desired State)** 만 기술합니다. Terraform Core가 현재 상태(State + 실제 클라우드 API)와 목표 상태를 비교(Diff)해 생성·수정·삭제 순서를 **DAG(Directed Acyclic Graph)** 로 자동 계산합니다.
- **Terraform의 3대 핵심 구성 요소**
  1. **Terraform Core**: Go로 작성된 단일 바이너리. HCL 파싱, 의존성 그래프(DAG) 구축, State 관리, Plan/Apply 실행 계획을 담당하며 클라우드 API를 직접 호출하지 않습니다.
  2. **Providers (프로바이더)**: AWS, Azure, GCP, Kubernetes 등 외부 API와 통신하는 **플러그인 바이너리(gRPC 통신)**. 리소스(Resource)와 데이터 소스(Data Source)의 CRUD를 실제로 수행합니다.
  3. **State (`terraform.tfstate`)**: HCL 코드의 리소스 주소와 실제 클라우드 리소스 ID(ARN 등)를 매핑하는 JSON 데이터베이스입니다.

---

## 2. 핵심 워크플로우 명령어 정밀 비교

Terraform의 표준 워크플로우는 **`Write → Init → Validate → Plan → Apply → Destroy`** 순으로 진행됩니다. 각 명령어가 **원격 State**, **로컬 플러그인**, **실제 클라우드 API** 중 무엇에 접근하는지 구분하는 것이 시험의 핵심입니다.

| 명령어 | 프로바이더 다운로드 | State 읽기/갱신 | 클라우드 API 호출 | 핵심 역할 및 실전 옵션 |
| :--- | :---: | :---: | :---: | :--- |
| **`terraform init`** | **O** | 백엔드 초기화 | 백엔드 인증만 | 작업 디렉터리 초기화, 프로바이더·모듈 설치, `.terraform.lock.hcl` 생성/검증 |
| **`terraform validate`** | X | **X** | **X** | **완전 오프라인** HCL 문법, 타입, 인자 유효성 검증 (CI 1차 게이트) |
| **`terraform fmt`** | X | X | X | HCL 코드 표준 스타일 자동 정렬 (`-check`, `-recursive`로 CI 검사) |
| **`terraform plan`** | X | 읽기 (Refresh) | **읽기(Read)만** | 실제 인프라와 State를 비교해 실행 계획(Diff) 산출 (`-out=tfplan` 저장 권장) |
| **`terraform apply`** | X | **읽기 & 쓰기** | **CRUD 실행** | Plan 승인 후 실제 인프라 변경 및 State 업데이트 (`-auto-approve`는 CI 전용) |
| **`terraform destroy`** | X | **읽기 & 쓰기** | **삭제(Delete)** | 관리 중인 모든 리소스 제거 (`terraform apply -destroy`와 동일) |

> **🎯 실전/시험 함정: `terraform validate`는 클라우드 API나 State를 보지 않는다!**
> 시험에서 "유효하지 않은 AWS AMI ID나 이미 존재하는 S3 버킷 이름 충돌을 `terraform validate`가 잡아낼 수 있는가?"라는 문제가 자주 출제됩니다. **정답은 '아니오(No)'** 입니다. `validate`는 순수하게 로컬 HCL 문법과 프로바이더 스키마(필수 인자 누락, 타입 불일치)만 검사하며, 실제 클라우드 API의 리소스 존재 여부나 권한 오류는 `plan` 또는 `apply` 단계에서만 발견됩니다.

---

## 3. 프로바이더 버전 제약, Lock 파일 및 멀티 프로바이더

### 3.1 `required_providers` 및 버전 제약 연산자 (`~>`)
프로덕션 환경에서 의도치 않은 메이저 업그레이드로 인프라가 파괴되는 것을 막기 위해 `terraform` 블록 안에 프로바이더 출처(`source`)와 버전(`version`)을 명시합니다.

```hcl
terraform {
  required_version = ">= 1.10.0, < 2.0.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.40.0" # 5.40.0 이상, 5.41.0 미만 (패치 버전만 허용)
    }
  }
}

# 기본 프로바이더 (us-east-1)
provider "aws" {
  region = "us-east-1"
}

# 멀티 리전/멀티 계정을 위한 alias 프로바이더
provider "aws" {
  alias  = "seoul"
  region = "ap-northeast-2"
}

resource "aws_s3_bucket" "dr_bucket" {
  provider = aws.seoul # <PROVIDER>.<ALIAS> 형식으로 참조
  bucket   = "my-corp-dr-bucket-apne2"
}
```

| 버전 제약 표현 | 허용되는 버전 범위 | 비고 (Pessimistic Constraint) |
| :--- | :--- | :--- |
| `= 5.4.0` (또는 `"5.4.0"`) | 정확히 `5.4.0`만 허용 | 가장 엄격함 |
| `>= 5.4.0, < 5.5.0` | `5.4.0` 이상 `5.5.0` 미만 | 명시적 범위 지정 |
| **`~> 5.4.0`** | **`>= 5.4.0, < 5.5.0`** | **마지막 자리(Patch)만 증가 허용** |
| **`~> 5.4`** | **`>= 5.4.0, < 6.0.0`** | **마지막 자리(Minor)만 증가 허용** |

### 3.2 `.terraform.lock.hcl` (Dependency Lock File)
`terraform init`을 실행하면 선택된 프로바이더의 **정확한 버전과 플랫폼별 암호화 해시(`h1:`, `zh:`)** 가 `.terraform.lock.hcl`에 기록됩니다.
- **반드시 Git에 커밋**해야 팀원 전체와 CI/CD 환경이 동일한 프로바이더 바이너리를 사용합니다.
- 반면 `.terraform/` 디렉터리(다운로드된 대용량 바이너리 캐시)는 `.gitignore`에 추가합니다.
- 버전 제약을 만족하는 최신 프로바이더로 Lock 파일을 갱신하려면 **`terraform init -upgrade`** 를 실행합니다.
- 리눅스 CI 환경 등에서 다중 OS 해시를 미리 기록하려면 `terraform providers lock -platform=linux_amd64 -platform=darwin_arm64` 명령을 사용합니다.

> **🎯 실전/시험 함정: `.terraform.lock.hcl`은 모듈 버전도 잠그는가?**
> **아닙니다!** `.terraform.lock.hcl`은 오직 **프로바이더(Provider) 의존성만** 기록하며, Terraform 모듈(Module) 버전은 잠그지 않습니다. 모듈 버전을 고정하려면 `module` 블록 내 `version = "5.1.0"` 인자나 Git 태그(`?ref=v1.2.0`)를 직접 지정해야 합니다.

---

## 4. 안전한 리소스 교체(`-replace`) 및 프로비저너 주의사항

- **`terraform apply -replace="<resource_address>"`**
  - 손상된 EC2 인스턴스 등을 강제로 재생성할 때 사용합니다.
  - 구식 `terraform taint`는 실행 즉시 State에 `tainted` 마킹을 남겨 다른 팀원이 `apply`할 때 의도치 않은 삭제를 유발할 수 있어 **Deprecated** 되었습니다.
  - `-replace`는 `plan` 단계에서 교체 영향을 먼저 확인하고 `apply` 시점에만 적용되므로 훨씬 안전합니다.
- **Provisioner (`local-exec`, `remote-exec`)는 최후의 수단(Last Resort)**
  - HashiCorp는 Provisioner 사용을 공식적으로 비권장합니다. Provisioner 내부 동작은 Terraform의 선언적 모델과 Diff 계산 대상이 아니므로, 실패 시 리소스가 `tainted` 상태가 되어 다음 `apply` 때 삭제 후 재생성됩니다. 대신 `cloud-init`(`user_data`), Packer 이미지 빌드, 또는 네이티브 프로바이더 리소스를 우선 사용해야 합니다.

> **🎯 실전/시험 함정: `terraform plan -out=tfplan` 저장 시 보안 주의**
> `terraform plan -out=tfplan`으로 생성된 바이너리 Plan 파일에는 변수 값, State 정보, 리소스 설정이 평문 형태로 포함될 수 있으므로(단, `ephemeral` 값 제외) **절대 Git 저장소에 커밋하거나 공개 스토리지에 방치해서는 안 됩니다.**


---

## 5. 실전 HCL Lab: 프로바이더 버전 고정 · 다중 프로바이더 별칭(`alias`) · `-replace` 복구

```hcl
terraform {
  required_version = ">= 1.12.0, < 2.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.80.0" # 5.80.x 패치 업데이트만 허용 (< 5.81.0)
    }
  }
}

# 기본 리전 프로바이더 (서울)
provider "aws" {
  region = "ap-northeast-2"
  default_tags {
    tags = {
      ManagedBy = "Terraform"
      Env       = "prod"
    }
  }
}

# 다중 리전(CloudFront ACM 인증서는 반드시 us-east-1)용 별칭 프로바이더
provider "aws" {
  alias  = "us_east"
  region = "us-east-1"
}

resource "aws_acm_certificate" "cf_cert" {
  provider          = aws.us_east
  domain_name       = "app.example.com"
  validation_method = "DNS"
}
```

### 핵심 트러블슈팅 CLI 치트시트
- `terraform init -upgrade`: `.terraform.lock.hcl` 제약을 준수하면서 최신 패치 프로바이더로 Lock 파일 갱신.
- `terraform providers lock -platform=linux_amd64 -platform=darwin_arm64`: macOS(Apple Silicon)에서 작성한 Lock 파일에 Linux CI/CD 러너용 해시까지 사전 포함시켜 CI `init -lockfile=readonly` 실패 방지!
- `terraform apply -replace="aws_instance.web[0]"`: 구식 `terraform taint` 대신 Plan 단계에서 교체 대상을 안전하게 미리 검토 후 재생성.


---

## 6. 실전 Terraform CLI 워크플로우 · State 복구 · 모듈 설계 심화 Lab

### 6.1 프로바이더 버전 제약 연산자 정밀 비교

| 연산자 | 예시 | 허용되는 실제 버전 범위 | 실무 권장 여부 |
| :--- | :--- | :--- | :--- |
| **`=` (또는 생략)** | `= 5.80.0` | 오직 `5.80.0` 만 허용 | 보안 패치 자동 수용 불가 (특수 고정 시만 사용) |
| **`>=`** | `>= 5.80.0` | `5.80.0` 이상 모든 버전 (`6.0.0`, `7.0.0` 포함!) | **위험!** Major Breaking Change 유입 가능 |
| **`~>` (2자리)** | `~> 5.80` | `>= 5.80.0` 이면서 `< 6.0.0` | 모듈 작성 시 권장 (Minor 업데이트 허용) |
| **`~>` (3자리)** | `~> 5.80.0` | `>= 5.80.0` 이면서 `< 5.81.0` | **루트 모듈 권장 (Patch 업데이트만 허용)** |

### 6.2 `terraform init` 핵심 플래그 5종
- `-upgrade`: `.terraform.lock.hcl`을 무시하고 `required_providers` 제약 내 최신 버전으로 업그레이드.
- `-reconfigure`: 기존 State를 마이그레이션하지 않고 새 백엔드 설정으로 초기화.
- `-migrate-state`: 로컬 State(`terraform.tfstate`)를 원격 S3/GCS/HCP 백엔드로 안전하게 이전.
- `-lockfile=readonly`: CI/CD 파이프라인에서 `.terraform.lock.hcl` 해시가 Git 커밋과 100% 일치하지 않으면 즉시 실패(공급망 변조 방어).
- `-backend-config=prod.s3.hcl`: 환경별 백엔드 설정(버킷명, 키)을 코드 중복 없이 동적 주입.


---

## 7. 실전 Terraform CLI & CI/CD 파이프라인 완전 자동화 (GitHub Actions + OIDC)

```yaml
# .github/workflows/terraform-prod.yml: Plan은 PR에서, Apply는 main 머지 시 환경 승인 후 실행
name: Terraform Production Pipeline
on:
  pull_request:
    branches: [main]
  push:
    branches: [main]

permissions:
  id-token: write
  contents: read
  pull-requests: write

jobs:
  plan-and-apply:
    runs-on: ubuntu-latest
    concurrency:
      group: tf-prod-network
      cancel-in-progress: false # 절대 apply 중간 취소 금지!
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683
      - uses: aws-actions/configure-aws-credentials@e3dd6a429d7300a6a4c196c265a71d2d20f41501
        with:
          role-to-assume: arn:aws:iam::123456789012:role/tf-ci-deployer
          aws-region: ap-northeast-2
      - uses: hashicorp/setup-terraform@b9cd54a3c349d3f38b388155e7214a7992c39b01
        with:
          terraform_version: "1.12.0"
      - run: terraform init -lockfile=readonly
      - run: terraform validate
      - run: terraform plan -no-color -out=tfplan
      - if: github.ref == 'refs/heads/main' && github.event_name == 'push'
        run: terraform apply -auto-approve tfplan
```

### Terraform 실행 단계별 트러블슈팅 매트릭스
| 단계 | 자주 발생하는 오류 | 근본 원인 & 즉시 해결책 |
| :--- | :--- | :--- |
| **`init`** | `Failed to install provider: checksum mismatch` | `.terraform.lock.hcl` 에 Linux용 해시가 없음 → `terraform providers lock -platform=linux_amd64 -platform=darwin_arm64` |
| **`plan`** | `Reference to undeclared resource` / `Invalid index` | `count` 또는 `for_each` 리소스 참조 시 `[0]` 또는 `["key"]` 인덱스 누락 |
| **`apply`** | `Provider produced inconsistent final plan` | 프로바이더 버그 또는 외부 값이 Apply 중 변함 → 프로바이더 패치 업그레이드 또는 `ignore_changes` |
| **`destroy`** | `BucketNotEmpty` / `DependencyViolation` | S3 `force_destroy = true` 또는 ENI/VPC 의존성 정리 (`prevent_destroy` 해제 확인) |


---

## 8. 실전 Terraform 프로바이더 아키텍처 · 플러그인 캐시 · 오프라인/폐쇄망 배포 심화

### 8.1 폐쇄망(Air-Gapped) 환경에서의 Terraform 프로바이더 미러링

인터넷이 차단된 금융/국방 폐쇄망에서 `terraform init` 을 실행하면 `registry.terraform.io` 접속 실패로 중단됩니다. 이를 해결하기 위해 **Network Mirror** 또는 **Filesystem Mirror** 를 구성합니다.

```bash
# 1. 인터넷 연결된 빌드 서버에서 Linux/macOS용 프로바이더 바이너리 일괄 미러링 다운로드
terraform providers mirror -platform=linux_amd64 -platform=darwin_arm64 /opt/tf-mirror

# 2. 폐쇄망 러너의 ~/.terraformrc (CLI Configuration File) 설정
cat << 'EOF' > ~/.terraformrc
provider_installation {
  filesystem_mirror {
    path    = "/opt/tf-mirror"
    include = ["registry.terraform.io/*/*"]
  }
  direct {
    exclude = ["registry.terraform.io/*/*"]
  }
}
EOF
```

### 8.2 `.terraform.lock.hcl` 해시 검증 원리 (`h1:` vs `zh:`)
- **`zh:` (Zip Hash)**: `registry.terraform.io` 에서 배포하는 공식 zip 아카이브의 SHA-256 해시.
- **`h1:` (Hash v1)**: 압축 해제된 실제 바이너리 파일 내용의 해시 (로컬 캐시/미러링 시 생성).
- **CI/CD 모범 사례**: 개발자가 macOS(`darwin_arm64`)에서 `terraform init` 을 실행하면 Lock 파일에 `darwin_arm64` 해시만 기록되어 Linux(`linux_amd64`) CI 러너가 `init -lockfile=readonly` 에서 실패할 수 있습니다. 반드시 **`terraform providers lock -platform=linux_amd64 -platform=darwin_arm64`** 를 실행해 양쪽 플랫폼 해시를 모두 커밋해야 합니다!
---

## 9. Terraform Core & Provider 내부 동작: gRPC 프로토콜 · DAG 순회 · Plan 바이너리 해부

단순히 `terraform plan`과 `apply`를 치는 수준을 넘어, Terraform Core가 HCL 코드를 어떻게 방향성 비순환 그래프(DAG)로 컴파일하고 Provider 플러그인과 통신하는지 이해하면 대규모 인프라의 병목과 미묘한 State 오류를 근본적으로 해결할 수 있습니다.

### 9.1 Terraform Core ↔ Provider 통신 프로토콜 (Plugin Protocol v5 / v6)

| 구성 계층 | 담당 역할 | 내부 동작 메커니즘 |
| :--- | :--- | :--- |
| **Terraform Core** (`terraform` 바이너리) | HCL 파싱, DAG 빌드, State diff 계산, 실행 오케스트레이션 | 로컬 루프백(`127.0.0.1`) 위 **gRPC** 클라이언트로 각 프로바이더 서브프로세스 호출 |
| **Terraform Plugin Framework** (Protocol v6) | 최신 프로바이더 SDK (AWS v5+, Google v6+, Vault 등) | 중첩 속성, `ephemeral` 리소스, Write-Only(`*_wo`) 인자, 세밀한 타입 검증 네이티브 지원 |
| **Terraform Plugin SDKv2** (Protocol v5) | 레거시 프로바이더 호환 계층 | `CustomizeDiff`, `Schema` 기반 동작 (일부 최신 v1.10+ 기능 제약 가능) |
| **Provider RPC 4대 핵심 메서드** | `GetProviderSchema` · `ValidateResourceConfig` · `PlanResourceChange` · `ApplyResourceChange` | Core가 클라우드 API를 전혀 모른 채 표준 스키마 규약만으로 모든 클라우드 제어 |

> **아키텍처 핵심 인사이트**: Terraform Core는 AWS EC2나 GCP GKE의 API 스펙을 단 한 줄도 하드코딩하고 있지 않습니다. `terraform init` 시 내려받은 프로바이더 바이너리가 `PlanResourceChange` RPC를 통해 *"이 속성(`ami`)이 바뀌었으므로 `RequiresReplace = true`가 필요하다"*라고 Core에 알려줄 뿐입니다.

### 9.2 DAG 실행 엔진과 `-parallelism=n` 병렬 제어

```bash
# 1. 현재 구성의 리소스 종속성 그래프를 Graphviz DOT 포맷으로 추출해 병목/순환 분석
terraform graph -type=plan | dot -Tsvg > plan-dag.svg

# 2. 기본 동시 실행 수(10개)를 늘리거나(고속 배포) API Rate Limit 회피를 위해 축소
terraform apply -parallelism=25   # 대규모 VPC 서브넷/IAM 일괄 생성 시 속도 향상
terraform apply -parallelism=2    # 레거시 방화벽/API Rate Limit(429) 빈발 환경에서 안전 제어

# 3. 실행 계획(Binary Plan)을 JSON으로 변환해 jq/OPA로 정밀 검증
terraform plan -out=tfplan.bin
terraform show -json tfplan.bin | jq '.resource_changes[] | {address, actions: .change.actions}'
```

* **Plan Binary(`tfplan.bin`) 내부 포함 4요소**: ① Plan 시점의 Prior State 스냅샷, ② Configuration 스냅샷, ③ 실행할 Resource Change 목록(`create`, `update`, `delete`, `replace`), ④ **평문 변수 값 및 일반 리소스 민감 속성(`sensitive = true` 포함)**. 따라서 `.tfplan` 파일은 절대 Git/아티팩트 저장소에 평문 장기 보관하면 안 되며, **`ephemeral` + `*_wo` 인자만이 Plan 파일 저장을 원천 회피**합니다.

---

## 10. 프로바이더 인증 · 크로스 계정 AssumeRole · 다중 클라우드 구성 심화 Lab

실무 엔터프라이즈 환경에서는 단일 AWS 계정이 아니라 `Shared-Services`, `Security`, `Prod`, `Dev` 등 수십 개 계정을 하나의 Terraform 파이프라인이나 멀티 리전 모듈로 관리합니다.

### 10.1 AWS Cross-Account `assume_role` + `default_tags` + Multi-Region Alias Lab

```hcl
# providers.tf — 보안 감사 계정 + 서울 운영 리전 + 버지니아 글로벌 엣지(ACM/CloudFront) 통합
terraform {
  required_version = ">= 1.10.0, < 2.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.80"
    }
  }
}

provider "aws" {
  region = "ap-northeast-2"

  assume_role {
    role_arn     = "arn:aws:iam::222233334444:role/TerraformDeployRole"
    session_name = "gh-actions-prod-deploy"
    external_id  = var.assume_external_id
    duration     = "1h"
  }

  # 모든 생성 리소스에 FinOps 표준 태그 자동 주입 (리소스별 개별 tags와 자동 병합)
  default_tags {
    tags = {
      ManagedBy   = "Terraform"
      Environment = "prod"
      CostCenter  = "platform-core"
    }
  }

  # 외부 보안 에이전트(CrowdStrike/Cloud Custodian)가 동적으로 붙이는 태그는 드리프트 무시
  ignore_tags {
    key_prefixes = ["kubernetes.io/", "SecurityScan:"]
  }
}

# CloudFront용 ACM 인증서 및 WAFv2 GLOBAL 스코프 전용 별칭 프로바이더
provider "aws" {
  alias  = "us_east_1"
  region = "us-east-1"

  assume_role {
    role_arn     = "arn:aws:iam::222233334444:role/TerraformDeployRole"
    session_name = "gh-actions-global-edge"
  }
}

# 네트워크 공유(RAM/TGW)를 위한 별도 Network Hub 계정 프로바이더
provider "aws" {
  alias  = "network_hub"
  region = "ap-northeast-2"

  assume_role {
    role_arn = "arn:aws:iam::999988887777:role/NetworkHubReadWriteRole"
  }
}

# 모듈 호출 시 명시적 providers 맵 전달 (모듈 내부에 provider 블록 하드코딩 금지!)
module "edge_cdn" {
  source = "./modules/cloudfront-waf"
  providers = {
    aws           = aws
    aws.us_east_1 = aws.us_east_1
  }
}
```

### 10.2 자식 모듈(Child Module) 내 `provider` 블록 금지 원칙

* **왜 자식 모듈 안에 `provider "aws" {}`를 넣으면 안 되는가?**: 자식 모듈이 자체 `provider` 구성을 가지면 호출 측(Root Module)에서 `for_each`, `count`, `depends_on`을 모듈에 적용할 수 없으며, 모듈 제거(`terraform destroy` 전 코드 삭제) 시 Terraform이 해당 리소스를 삭제할 프로바이더 설정을 찾지 못해 **고아 State(Orphaned Provider Configuration) 에러**가 발생합니다.
* **정석 패턴**: 자식 모듈은 `terraform { required_providers { aws = { configuration_aliases = [aws.us_east_1] } } }` 로 빈 별칭만 선언하고, 실제 인증/리전 설정은 오직 **Root Module에서 `providers = {}`로 주입**합니다.

---

## 11. 엔터프라이즈 CLI 환경변수 · 업그레이드 · 디버깅 플레이북 & `004` 시험 함정

### 11.1 Terraform 핵심 환경변수 레퍼런스

| 환경변수 | 용도 및 실무 활용 | 주의사항 / 시험 포인트 |
| :--- | :--- | :--- |
| `TF_VAR_<name>` | 입력 변수 값 주입 (예: `TF_VAR_env="prod"`) | HCL 변수 이름과 대소문자 정확히 일치; 우선순위 최하위권 (`-var` / `.tfvars`가 덮어씀) |
| `TF_CLI_ARGS` / `TF_CLI_ARGS_<cmd>` | 모든 명령 또는 특정 명령(`plan`, `apply`)에 기본 플래그 자동 삽입 | 예: `TF_CLI_ARGS_plan="-lock-timeout=5m -compact-warnings"` |
| `TF_DATA_DIR` | `.terraform` 디렉터리 위치 변경 (기본 `.terraform`) | 여러 브랜치를 같은 작업 디렉터리에서 테스트할 때 캐시 충돌 방지 |
| `TF_PLUGIN_CACHE_DIR` | 프로바이더 바이너리 로컬 공유 캐시 경로 | **동시 실행 CI 에이전트 간 공유 디렉터리 쓰기 경합(Race Condition) 주의** (읽기 전용 마운트 또는 `TF_PLUGIN_CACHE_MAY_BREAK_DEPENDENCY_LOCK_FILE` 숙지) |
| `TF_LOG` / `TF_LOG_PATH` | 디버그 로그 레벨(`TRACE`, `DEBUG`, `INFO`, `WARN`, `ERROR`) 및 파일 저장 | `TF_LOG_CORE`와 `TF_LOG_PROVIDER`를 분리해 프로바이더 API HTTP 요청/응답만 정밀 추적 가능 |
| `TF_IN_AUTOMATION` | CI/CD 환경임을 알려 대화형 안내 문구 생략 | `true` 설정 시 `terraform plan` 출력에서 불필요한 후속 명령 안내 제거 |

### 11.2 프로바이더 멀티 플랫폼 Lock 및 디버깅 실전 CLI

```bash
# 1. macOS 개발자 + Linux CI 러너가 함께 쓰는 .terraform.lock.hcl 멀티 아키텍처 해시 일괄 생성
terraform providers lock \
  -platform=linux_amd64 \
  -platform=linux_arm64 \
  -platform=darwin_arm64

# 2. 현재 디렉터리와 하위 모듈이 요구하는 모든 프로바이더 및 버전 제약 트리 확인
terraform providers

# 3. 특정 프로바이더 API 호출(403/429/Timeout)만 정밀 추적해 파일로 저장
TF_LOG_PROVIDER=TRACE TF_LOG_PATH=./tf-provider-trace.log terraform plan

# 4. 구버전 Terraform에서 v1.12로 업그레이드 후 포맷/검증 일괄 점검
terraform fmt -recursive -check
terraform init -upgrade
terraform validate -json
```

### 11.3 Domain 1 시험 최다 출제 함정 6선 (`004` 완벽 대비)

1. **`terraform validate`는 API 호출을 하는가?** → **아니다.** 오직 로컬 HCL 문법, 타입 제약, 변수 참조 정합성만 오프라인으로 검사하며 State나 클라우드 리소스를 조회하지 않습니다.
2. **`.terraform.lock.hcl`은 모듈 버전도 잠그는가?** → **아니다.** 오직 **Provider 버전과 해시**만 기록합니다. 모듈 버전은 `module` 블록의 `version = "~> 5.0"` 또는 Git `?ref=v1.2.3`으로 고정합니다.
3. **`terraform init`은 `.tf` 코드의 리소스를 생성하는가?** → **아니다.** Backend 초기화, Provider 다운로드, Module 설치만 수행합니다.
4. **`terraform taint` vs `terraform apply -replace`?** → `taint`는 v0.15.2부터 Deprecated. Plan 미리보기가 가능한 **`terraform apply -replace="<address>"`** 가 유일한 현대적 정답입니다.
5. **Provisioner(`local-exec`, `remote-exec`)는 언제 쓰는가?** → HashiCorp 공식 입장은 **Last Resort(최후의 수단)**. `cloud-init`(`user_data`), Packer 이미지 베이킹, 또는 네이티브 프로바이더 리소스로 대체 가능하면 절대 쓰지 않습니다.
6. **`~> 3.2.1` vs `~> 3.2` 범위 계산**: `~> 3.2.1`은 `>= 3.2.1, < 3.3.0`(Patch만 허용), `~> 3.2`는 `>= 3.2.0, < 4.0.0`(Minor까지 허용)입니다.
---

## 12. 실전 멀티 클라우드 & 하이브리드 프로바이더 오케스트레이션 Lab (AWS + Kubernetes + Helm)

엔터프라이즈 환경에서는 단일 클라우드 프로바이더만 사용하지 않고, AWS EKS 인프라 생성(`aws`)과 동시에 클러스터 내부 네임스페이스·RBAC·Ingress Controller(`kubernetes`, `helm`)까지 하나의 일관된 의존성 그래프로 조율하는 패턴을 자주 구현합니다. 이때 **프로바이더 초기화 시점 함정**을 정확히 이해해야 합니다.

### 12.1 EKS + Kubernetes/Helm 프로바이더 안전 연동 패턴 (Data Source vs Exec Auth)

```hcl
# eks_addons.tf — EKS 클러스터 생성과 동시에 kubeconfig 없이 임시 토큰(aws eks get-token)으로 인증
data "aws_eks_cluster_auth" "this" {
  name = aws_eks_cluster.prod.name
}

provider "kubernetes" {
  host                   = aws_eks_cluster.prod.endpoint
  cluster_ca_certificate = base64decode(aws_eks_cluster.prod.certificate_authority[0].data)

  # 정적 토큰 대신 exec 플러그인을 쓰면 15분 STS 토큰 만료로 장시간 Apply가 실패하는 현상을 원천 방지!
  exec {
    api_version = "client.authentication.k8s.io/v1beta1"
    command     = "aws"
    args        = ["eks", "get-token", "--cluster-name", aws_eks_cluster.prod.name, "--region", "ap-northeast-2"]
  }
}

provider "helm" {
  kubernetes {
    host                   = aws_eks_cluster.prod.endpoint
    cluster_ca_certificate = base64decode(aws_eks_cluster.prod.certificate_authority[0].data)
    exec {
      api_version = "client.authentication.k8s.io/v1beta1"
      command     = "aws"
      args        = ["eks", "get-token", "--cluster-name", aws_eks_cluster.prod.name, "--region", "ap-northeast-2"]
    }
  }
}

resource "helm_release" "aws_load_balancer_controller" {
  name       = "aws-load-balancer-controller"
  repository = "https://aws.github.io/eks-charts"
  chart      = "aws-load-balancer-controller"
  namespace  = "kube-system"
  version    = "1.10.0"

  set {
    name  = "clusterName"
    value = aws_eks_cluster.prod.name
  }
  set {
    name  = "serviceAccount.annotations.eks\\.amazonaws\\.com/role-arn"
    value = aws_iam_role.alb_controller.arn
  }
}
```

* **아키텍처 핵심 주의사항**: Terraform 공식 문서는 *동일한 Root Module 안에서 아직 생성되지 않은 EKS 클러스터에 `kubernetes`/`helm` 프로바이더를 직접 연결하는 것*을 주의 대상으로 꼽습니다. 초기 `plan` 시점에 `host` 값이 미정(`known after apply`)이면 일부 Helm/K8s 리소스 검증이 지연되거나 Destroy 순서가 꼬일 수 있으므로, 프로덕션에서는 **Layer 1(VPC+EKS)과 Layer 2(Helm Addons)를 별도 State로 분리**하거나 `exec` 블록 인증을 사용하는 것이 정석입니다.

---

## 13. Terraform CLI 상세 종료 코드 · 출력 제어 · JSON 파싱 자동화 매트릭스

CI/CD 파이프라인(GitHub Actions, GitLab CI, Jenkins)에서 Terraform을 안정적으로 자동화하려면 Exit Code, 머신 리더블 JSON 출력, 그리고 잠금 타임아웃 옵션을 정밀하게 조합해야 합니다.

### 13.1 `terraform plan` / `fmt` 종료 코드(Exit Code) 표준 규약

| 명령어 | 플래그 | Exit Code 0 | Exit Code 1 | Exit Code 2 / 3 | CI 파이프라인 활용 전략 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `terraform plan` | `-detailed-exitcode` | 변경 사항 없음 (`No changes`) | 문법/API/인증 오류 발생 | **Code 2: 변경 사항 있음(Diff 존재)** | Drift 탐지 크론잡에서 Exit Code 2 감지 시에만 Slack 알림 발송! |
| `terraform fmt` | `-check -diff -recursive` | 모든 파일 포맷 완벽 준수 | CLI 사용법 오류 | **Code 3: 포맷 미준수 파일 발견** | PR Lint 1단계에서 자동 차단 후 개발자에게 `terraform fmt -recursive` 안내 |
| `terraform validate` | `-json` | HCL 정합성 통과 | HCL 문법/타입/필수값 오류 | - | `jq '.diagnostics[] \| select(.severity=="error")'` 로 PR 코멘트 자동 생성 |
| `terraform test` | `-json` | 모든 `run`/`assert` 통과 | 1개 이상 테스트 실패 또는 오류 | - | JUnit/JSON 리포트 변환 후 GitHub Checks 연동 |

### 13.2 Plan 안전 검증 및 민감 데이터 유출 감사 스크립트 Lab

```bash
# 1. CI 환경 표준 초기화 및 상세 종료코드 기반 Plan 생성
export TF_IN_AUTOMATION=true
terraform init -input=false -lock-timeout=5m

set +e
terraform plan -input=false -lock-timeout=5m -detailed-exitcode -out=tfplan.bin
PLAN_EXIT=$?
set -e

if [ "$PLAN_EXIT" -eq 1 ]; then
  echo "[ERROR] Terraform Plan 실패 — 파이프라인 즉시 중단"
  exit 1
elif [ "$PLAN_EXIT" -eq 0 ]; then
  echo "[OK] 인프라 변경 사항 없음 — Apply 생략"
  exit 0
fi

# 2. Exit Code 2(변경 존재)인 경우 파괴적 변경(Delete/Replace)이 포함되었는지 사전 감사!
DESTROY_COUNT=$(terraform show -json tfplan.bin | jq '[.resource_changes[] | select(.change.actions | index("delete"))] | length')
echo "파괴 또는 교체 예정 리소스 수: ${DESTROY_COUNT}"

if [ "$DESTROY_COUNT" -gt 0 ]; then
  echo "[WARN] 파괴적 변경이 포함되어 수동 보안 승인이 필요합니다."
  terraform show -json tfplan.bin | jq -r '.resource_changes[] | select(.change.actions | index("delete")) | "\(.address): \(.change.actions | join(","))"'
fi
```

### 13.3 Terraform Core & Provider 트러블슈팅 심층 진단 매트릭스

| 실제 에러 메시지 / 증상 | 근본 원인 (Root Cause) | 정확한 진단 및 해결 절차 |
| :--- | :--- | :--- |
| `Error: Failed to query available provider packages` | 사내 방화벽이 `registry.terraform.io` 또는 `releases.hashicorp.com` 차단, 혹은 프록시 SSL 인증서 미신뢰 | `HTTPS_PROXY` 및 `SSL_CERT_FILE` 확인 또는 `terraform providers mirror` + `~/.terraformrc` `filesystem_mirror` 전환 |
| `Error: Inconsistent dependency lock file` | 코드의 `required_providers` 버전 제약은 바뀌었는데 `.terraform.lock.hcl`이 갱신되지 않음 | `terraform init -upgrade` 실행 후 갱신된 `.terraform.lock.hcl`을 Git에 커밋 |
| `Error: Provider produced inconsistent final plan` | 프로바이더 버그 또는 외부 제어기(AWS Tagging/K8s Mutating Webhook)가 Apply 중 속성을 변조 | `TF_LOG_PROVIDER=DEBUG`로 실제 API 응답 비교 후 `lifecycle { ignore_changes = [...] }` 또는 프로바이더 패치 버전 업그레이드 |
| `Error: Cycle: aws_security_group.a, aws_security_group.b` | 두 리소스가 인라인 블록 안에서 서로의 ID를 동시에 참조(순환 의존성) | 인라인 `ingress` 대신 독립 리소스 **`aws_vpc_security_group_ingress_rule`** 로 분리해 DAG 순환 고리 제거 |
| `Error: Request cancelled` / `Plugin did not respond` | 프로바이더 플러그인 OOM(메모리 부족) 또는 고루틴 패닉 | `-parallelism=3`으로 동시성 낮추고 `TF_LOG=TRACE`로 마지막 RPC 호출 지점 확인 |
| `Error: Reference to undeclared resource` | `count` 또는 `for_each`가 붙은 리소스를 인덱스/키 없이 단수로 참조함 | `aws_instance.web.id` → `aws_instance.web[0].id` 또는 `aws_instance.web["app"].id`로 수정 |

---

## 14. Terraform 004 vs 003 실전 아키텍처 의사결정 비교표 (빠른 암기 요약)

| 실무 과제 / 시험 요구사항 | 구버전 / 안티패턴 (오답) | 2026 Terraform 004 정석 해법 (정답) |
| :--- | :--- | :--- |
| 손상된 EC2 인스턴스 1대만 강제 재생성 | `terraform taint aws_instance.app` | **`terraform apply -replace="aws_instance.app"`** |
| 비밀번호가 State/Plan에 절대 안 남게 배포 | `sensitive = true` 일반 변수/인자 | **`ephemeral` 변수/리소스 + `password_wo` / `*_wo_version`** |
| S3 Remote Backend에서 State 동시 수정 잠금 | 별도 `dynamodb_table` 생성·연결 | **`use_lockfile = true`** (S3 Conditional Write 네이티브 잠금) |
| 수동 생성된 클라우드 리소스를 코드와 State로 편입 | `terraform import` CLI 후 수동 코딩 | **`import {}` 블록 + `terraform plan -generate-config-out=...`** |
| State에서만 리소스 제거 (실제 인프라 유지) | `terraform state rm` 로컬 수동 실행 | **`removed {}` 블록 + `lifecycle { destroy = false }`** |
| 모듈/리소스 이름 변경 시 파괴 없이 이전 | `terraform state mv` 로컬 수동 실행 | **`moved {}` 블록** (Git PR 리뷰 및 Plan 사전 검증 가능) |
| 배포 후 URL 헬스체크 실패 시 경고만 출력 | `postcondition` (실패 시 Apply 중단) | **최상위 `check {}` 블록** (비차단 Warning + Health Assessments) |
| 클라우드 비용/인증 없이 HCL 로직 단위 테스트 | 수동 `terraform plan` 눈으로 확인 | **`terraform test` (`.tftest.hcl`) + `mock_provider`** |
---

## 15. Terraform CLI 설정 파일(`~/.terraformrc`) · 사내 미러 · 체크포인트 비활성화

엔터프라이즈 폐쇄망이나 사내 보안 프록시 환경에서는 `.tf` 코드가 아니라 **실행 머신(노트북 또는 CI 러너)의 CLI 설정 파일**(`~/.terraformrc`, Windows는 `%APPDATA%\terraform.rc`)을 통해 인증 토큰과 프로바이더 다운로드 경로를 제어합니다.

### 15.1 `~/.terraformrc` (CLI Configuration) 실전 구성 예시

```hcl
# ~/.terraformrc — 사내 Private Registry 인증 + 프로바이더 로컬 미러 우선 + 텔레메트리 차단
credentials "app.terraform.io" {
  token = "REDACTED_HCP_TEAM_TOKEN"
}

credentials "registry.internal.acme.com" {
  token = "REDACTED_INTERNAL_ARTIFACTORY_TOKEN"
}

# 프로바이더 바이너리 공유 캐시 경로 (동시 실행 시 주의)
plugin_cache_dir = "$HOME/.terraform.d/plugin-cache"

# HashiCorp 업데이트/보안 공지 외부 통신 비활성화 (폐쇄망 타임아웃 방지)
disable_checkpoint = true

provider_installation {
  # 1순위: 사내 검증된 미러 디렉터리 또는 Artifactory Network Mirror에서 다운로드
  network_mirror {
    url     = "https://artifactory.internal.acme.com/artifactory/terraform-providers/"
    include = ["registry.terraform.io/*/*"]
  }
  # 2순위: 사내 커스텀 프로바이더만 직접 통신 허용
  direct {
    include = ["registry.internal.acme.com/*/*"]
  }
}
```

### 15.2 `required_version` & `required_providers` 충돌 해결 시나리오

* **문제 상황**: Root 모듈은 `required_version = "~> 1.11.0"`인데, CI 러너에 Terraform `v1.12.2`가 설치되어 있으면 `terraform init` 단계에서 즉시 에러가 납니다 (`~> 1.11.0`은 `< 1.12.0`까지만 허용하기 때문!).
* **모범 사례**: Root 모듈은 `required_version = ">= 1.10.0, < 2.0.0"`처럼 마이너 업그레이드를 허용하고, 실제 팀 내 CLI 버전 통일은 `.terraform-version`(tfenv) 또는 Docker 베이스 이미지 태그(`hashicorp/terraform:1.12.0`)로 고정합니다.

---

## 16. Domain 1 종합 실전 시나리오: 초기화부터 `-replace` 복구까지 End-to-End 워크플로우

```bash
# Step 1. 코드 정형화 및 문법 정적 검증 (네트워크·자격증명 불필요)
terraform fmt -recursive
terraform validate

# Step 2. 작업 디렉터리 초기화 및 멀티 플랫폼 Lock 해시 확보
terraform init -lock-timeout=3m
terraform providers lock -platform=linux_amd64 -platform=darwin_arm64

# Step 3. 변경 계획 생성 및 저장 (민감 값 포함 가능하므로 로컬 임시 경로에만 저장)
terraform plan -out=tfplan.bin

# Step 4. 저장된 Plan 적용 (재검증 없이 tfplan.bin 내용만 정확히 실행)
terraform apply tfplan.bin && rm -f tfplan.bin

# Step 5. [장애 발생] app_server[1]의 OS 커널 패치 실패로 부팅 불가 → State는 정상으로 보이나 교체 필요!
terraform apply -replace='aws_instance.app_server[1]' -lock-timeout=3m
```
