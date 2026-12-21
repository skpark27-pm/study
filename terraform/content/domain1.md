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
