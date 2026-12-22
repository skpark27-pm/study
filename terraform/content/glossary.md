# 📖 HashiCorp Terraform Associate 대백과 용어사전

## 1. IaC 핵심 아키텍처 및 CLI 워크플로우

### 1. Declarative IaC (선언적 인프라 코드)
- **핵심 정의**: 인프라를 구축하는 절차(How)가 아니라 최종 목표 상태(What)만 코드로 정의하는 방식입니다.
- **동작 원리 / 핵심 규칙**: Terraform Core가 HCL 목표 상태와 현재 State/실제 API를 비교(Diff)해 생성·수정·삭제 순서를 자동 계산하므로 멱등성(Idempotency)을 보장합니다.
- **실전 문법 / 예시**: `resource "aws_instance" "web" { ami = "ami-123" instance_type = "t3.micro" }`
- **시험 / 실무 함정**: Bash/AWS CLI 스크립트처럼 실행 순서를 직접 나열하는 명령형(Imperative) 방식과 혼동하지 마세요.

### 2. Terraform Core & Provider Architecture (코어-프로바이더 분리 구조)
- **핵심 정의**: 상태 그래프(DAG)와 Plan을 담당하는 Core 바이너리와, 클라우드 API 통신을 담당하는 Provider 플러그인의 분리 구조입니다.
- **동작 원리 / 핵심 규칙**: Core와 Provider는 로컬 gRPC 프로토콜로 통신하며, Core는 클라우드 API를 직접 호출하지 않습니다.
- **실전 문법 / 예시**: `terraform init` 실행 시 `.terraform/providers/` 경로에 OS별 프로바이더 바이너리가 다운로드됩니다.
- **시험 / 실무 함정**: Terraform 자체 바이너리를 업그레이드하지 않고도 `required_providers` 버전만 올려 최신 클라우드 리소스를 쓸 수 있습니다.

### 3. DAG (Directed Acyclic Graph, 방향성 비순환 그래프)
- **핵심 정의**: 리소스 간 종속성을 방향이 있고 순환하지 않는 그래프로 표현해 병렬 실행과 생성/삭제 순서를 결정하는 내부 구조입니다.
- **동작 원리 / 핵심 규칙**: 암시적 의존성(속성 참조)과 명시적 의존성(`depends_on`)을 모두 수집해 독립적인 리소스는 동시에 생성합니다.
- **실전 문법 / 예시**: `terraform graph | dot -Tsvg > graph.svg`
- **시험 / 실무 함정**: 두 리소스가 서로를 참조하면 순환 참조(Cycle Error)가 발생해 `validate`/`plan` 단계에서 실패합니다.

### 4. `terraform init`
- **핵심 정의**: 작업 디렉터리를 초기화하여 백엔드 구성, 프로바이더 플러그인 및 모듈을 다운로드하는 첫 번째 명령어입니다.
- **동작 원리 / 핵심 규칙**: `.terraform/` 캐시 디렉터리를 생성하고 `.terraform.lock.hcl`을 생성·검증합니다.
- **실전 문법 / 예시**: `terraform init -upgrade` (Lock 파일 무시하고 제약 내 최신 프로바이더로 갱신), `terraform init -reconfigure`
- **시험 / 실무 함정**: `init`은 HCL 코드로 리소스를 생성하거나 클라우드 인프라를 변경하지 않습니다.

### 5. `terraform validate`
- **핵심 정의**: 로컬 HCL 코드의 문법, 변수 타입, 필수 인자 누락 여부를 검증하는 명령어입니다.
- **동작 원리 / 핵심 규칙**: 원격 State나 클라우드 API를 전혀 호출하지 않는 완전 오프라인 정적 검증입니다.
- **실전 문법 / 예시**: `terraform validate -json` (CI/CD 파이프라인 연동용 JSON 출력)
- **시험 / 실무 함정**: 존재하지 않는 AMI ID나 S3 버킷 이름 중복처럼 클라우드 API를 봐야 알 수 있는 오류는 `validate`가 잡아내지 못합니다.

### 6. `terraform fmt`
- **핵심 정의**: `.tf` 및 `.tfvars` 파일을 HashiCorp 표준 HCL 스타일 규칙에 맞게 자동 포매팅하는 명령어입니다.
- **동작 원리 / 핵심 규칙**: 코드의 의미나 동작은 바꾸지 않고 들여쓰기, 등호(`=`) 정렬, 줄바꿈만 정리합니다.
- **실전 문법 / 예시**: `terraform fmt -recursive -check` (하위 모듈까지 검사하되 수정 없이 미준수 시 Exit Code 3 반환)
- **시험 / 실무 함정**: `fmt`는 문법 오류를 수정하거나 유효성을 검증(`validate`)해 주지 않습니다.

### 7. `terraform plan`
- **핵심 정의**: 현재 State를 클라우드 실제 상태와 동기화(Refresh)한 뒤 목표 HCL 코드와 비교해 실행 계획(Diff)을 산출합니다.
- **동작 원리 / 핵심 규칙**: 실제 인프라를 변경하지 않고 `+`(생성), `~`(수정), `-`(삭제), `-/+`(교체) 기호로 변경 사항을 미리 보여줍니다.
- **실전 문법 / 예시**: `terraform plan -out=tfplan` (이후 `terraform apply tfplan` 실행 시 재확인 없이 정확히 그 계획만 적용)
- **시험 / 실무 함정**: `-out=tfplan` 파일에는 변수와 State 정보가 포함될 수 있으므로 절대 Git에 커밋하면 안 됩니다.

### 8. `terraform apply`
- **핵심 정의**: `plan`에서 산출된 실행 계획에 따라 실제 클라우드 리소스를 생성·수정·삭제하고 State를 갱신합니다.
- **동작 원리 / 핵심 규칙**: Plan 파일을 지정하지 않으면 내부적으로 새 Plan을 생성한 뒤 `yes` 승인을 요구합니다.
- **실전 문법 / 예시**: `terraform apply -auto-approve` (CI/CD 무인 실행용), `terraform apply -replace="aws_instance.web"`
- **시험 / 실무 함정**: `-target` 옵션은 긴급 복구 전용이며, 일상적인 배포에 사용하면 State 불일치를 유발할 수 있어 비권장됩니다.

### 9. `terraform apply -replace` (구 `terraform taint` 대체)
- **핵심 정의**: 정상 동작 중인 것처럼 보이지만 내부가 손상된 특정 리소스를 강제로 삭제 후 재생성하는 플래그입니다.
- **동작 원리 / 핵심 규칙**: Plan 단계에서 교체 영향을 미리 검토할 수 있어, State를 사전에 오염시키는 구식 `terraform taint`를 완전히 대체했습니다.
- **실전 문법 / 예시**: `terraform apply -replace="aws_instance.app[0]"`
- **시험 / 실무 함정**: `terraform taint`는 Terraform v0.15.2부터 Deprecated 되었으며, 004 시험에서는 `-replace`가 정답입니다.

### 10. `terraform destroy`
- **핵심 정의**: 현재 State가 관리 중인 모든 원격 인프라 리소스를 의존성 역순으로 삭제합니다.
- **동작 원리 / 핵심 규칙**: 내부적으로 `terraform apply -destroy`와 완전히 동일하게 동작하며, `prevent_destroy = true` 리소스가 있으면 중단됩니다.
- **실전 문법 / 예시**: `terraform plan -destroy` (삭제될 리소스 목록 사전 확인) → `terraform destroy`
- **시험 / 실무 함정**: 코드에서 리소스 블록을 지우고 `apply`하면 해당 리소스만 삭제되지만, `destroy`는 State 내 모든 리소스를 제거합니다.

---

## 2. 프로바이더, 버전 제약 및 잠금 파일

### 11. `.terraform.lock.hcl` (Dependency Lock File)
- **핵심 정의**: `terraform init` 시 선택된 프로바이더의 정확한 버전과 OS/아키텍처별 암호화 해시를 기록하는 잠금 파일입니다.
- **동작 원리 / 핵심 규칙**: 팀원 간 동일한 프로바이더 바이너리 사용을 보장하기 위해 **반드시 Git에 커밋**해야 합니다.
- **실전 문법 / 예시**: `terraform providers lock -platform=linux_amd64 -platform=darwin_arm64`
- **시험 / 실무 함정**: Lock 파일은 **프로바이더 버전만** 잠그며, Terraform 모듈(Module)의 버전은 기록하지 않습니다.

### 12. Pessimistic Constraint Operator (`~>`)
- **핵심 정의**: 지정한 버전의 가장 마지막 자리수(Patch 또는 Minor)만 증가를 허용하는 비관적 버전 제약 연산자입니다.
- **동작 원리 / 핵심 규칙**: 호환성이 깨지는(Breaking Change) 메이저 업그레이드를 자동으로 차단합니다.
- **실전 문법 / 예시**: `version = "~> 5.4.0"` (`>= 5.4.0, < 5.5.0`) vs `version = "~> 5.4"` (`>= 5.4.0, < 6.0.0`)
- **시험 / 실무 함정**: `~> 5.4.0`과 `~> 5.4`의 상한선 차이(`< 5.5.0` vs `< 6.0.0`)는 매 시험 단골 계산 문제입니다.

### 13. Provider `alias` (다중 프로바이더 구성)
- **핵심 정의**: 동일한 프로바이더를 다른 리전이나 다른 AWS 계정 자격증명으로 여러 개 선언할 때 사용하는 식별자입니다.
- **동작 원리 / 핵심 규칙**: 기본 프로바이더에는 `alias`를 생략하고, 추가 프로바이더에만 `alias = "seoul"`을 부여한 뒤 리소스에서 `<PROVIDER>.<ALIAS>`로 참조합니다.
- **실전 문법 / 예시**: `provider "aws" { alias = "seoul"; region = "ap-northeast-2" }` → `provider = aws.seoul`
- **시험 / 실무 함정**: `module` 블록에 별칭 프로바이더를 넘길 때는 `providers = { aws = aws.seoul }` 맵 문법을 써야 합니다.

### 14. Provisioners (`local-exec`, `remote-exec`)
- **핵심 정의**: 리소스 생성 또는 파괴 시 로컬 머신이나 원격 서버에서 스크립트를 실행하는 **최후의 수단(Last Resort)** 기능입니다.
- **동작 원리 / 핵심 규칙**: Terraform의 선언적 상태 추적 대상이 아니므로, 실행 실패 시 리소스가 `tainted` 마킹되어 다음 Apply 때 재생성됩니다.
- **실전 문법 / 예시**: `provisioner "local-exec" { command = "echo ${self.private_ip} >> ips.txt" }`
- **시험 / 실무 함정**: HashiCorp는 Provisioner 대신 `cloud-init`(`user_data`), Packer, 또는 네이티브 리소스 사용을 권장합니다.

---

## 3. HCL 고급 구성, 표현식 및 시크릿 보호

### 15. `sensitive = true`
- **핵심 정의**: 변수나 출력(`output`) 값이 CLI 콘솔 및 HCP Terraform 로그 화면에 평문으로 노출되지 않도록 마스킹하는 인자입니다.
- **동작 원리 / 핵심 규칙**: 화면 출력만 `(sensitive value)`로 가릴 뿐, 실제 데이터는 변환 없이 그대로 전달됩니다.
- **실전 문법 / 예시**: `output "db_endpoint" { value = aws_db_instance.main.endpoint; sensitive = true }`
- **시험 / 실무 함정**: `sensitive = true`를 설정해도 **`terraform.tfstate`와 `.tfplan` 파일에는 평문(Plaintext)으로 저장**됩니다!

### 16. `ephemeral` Values & Write-Only (`*_wo`) Arguments
- **핵심 정의**: Terraform v1.10~v1.12에서 도입된 시크릿 보호 표준으로, 임시 값이 **State와 Plan 파일에 절대 기록되지 않도록** 차단합니다.
- **동작 원리 / 핵심 규칙**: `ephemeral` 변수·리소스·출력은 오직 다른 `ephemeral` 컨텍스트나 프로바이더의 Write-Only(`*_wo`) 인자에만 전달할 수 있습니다.
- **실전 문법 / 예시**: `variable "pw" { ephemeral = true }` → `password_wo = var.pw`, `password_wo_version = 1`
- **시험 / 실무 함정**: `ephemeral` 값을 일반 리소스 인자(`password`)나 일반 `output`에 넣으면 Terraform이 에러를 발생시켜 차단합니다.

### 17. `count` vs `for_each`
- **핵심 정의**: 동일한 리소스/모듈 블록을 여러 개 생성하기 위한 두 가지 메타 인자입니다.
- **동작 원리 / 핵심 규칙**: `count`는 정수 인덱스(`[0]`, `[1]`)를, `for_each`는 맵/집합 키(`["alice"]`)를 State 식별자로 사용합니다.
- **실전 문법 / 예시**: 조건부 생성은 `count = var.create ? 1 : 0`, 다중 인스턴스는 `for_each = toset(var.users)`
- **시험 / 실무 함정**: `count` 리스트의 중간 항목을 삭제하면 뒤쪽 리소스가 전부 파괴 후 재생성되지만, `for_each`는 해당 키만 삭제됩니다.

### 18. `dynamic` Block
- **핵심 정의**: 리소스 블록 내부에 반복되는 중첩 설정 블록(예: `ingress`, `setting`, `tag`)을 동적으로 생성하는 문법입니다.
- **동작 원리 / 핵심 규칙**: `for_each`로 컬렉션을 순회하고 `content {}` 블록 안에 각 속성을 매핑합니다.
- **실전 문법 / 예시**: `dynamic "ingress" { for_each = var.ports; content { from_port = ingress.value ... } }`
- **시험 / 실무 함정**: 최상위 `resource` 자체를 여러 개 만들 때는 `dynamic`이 아니라 `resource` 블록의 `for_each`를 사용해야 합니다.

### 19. `for` Expression & Splat (`[*]`)
- **핵심 정의**: 리스트나 맵 컬렉션을 필터링하거나 새로운 형태로 변환하는 HCL 표현식입니다.
- **동작 원리 / 핵심 규칙**: `[...]`는 리스트를, `{...}`는 맵을 반환하며 `if` 절로 조건 필터링이 가능합니다. `[*]`는 리스트에서 특정 속성을 추출하는 축약형입니다.
- **실전 문법 / 예시**: `[for u in var.users : upper(u) if u != "guest"]`, `aws_instance.web[*].id`
- **시험 / 실무 함정**: 구식 Splat 문법(`.*.id`)은 중첩 리스트 처리 한계로 인해 현대적인 `[*].id` 문법이 권장됩니다.

### 20. `locals` (Local Values)
- **핵심 정의**: 모듈 내부에서 반복 사용되는 표현식이나 조합된 문자열에 짧은 이름을 부여하는 지역 상수입니다.
- **동작 원리 / 핵심 규칙**: 외부에서 값을 주입받는 `variable`과 달리 모듈 내부 계산 전용이며, 외부로 노출되지 않습니다.
- **실전 문법 / 예시**: `locals { name_prefix = "${var.env}-${var.service}" }` → `local.name_prefix`로 참조
- **시험 / 실무 함정**: 선언은 복수형 `locals {}` 블록이지만, 값을 참조할 때는 반드시 단수형 `local.<이름>`을 사용합니다.

### 21. Variable Precedence (변수 우선순위)
- **핵심 정의**: 동일한 입력 변수에 여러 경로로 값이 전달될 때 Terraform이 최종 값을 결정하는 우선순위 규칙입니다.
- **동작 원리 / 핵심 규칙**: 환경 변수(`TF_VAR_*`) < `terraform.tfvars` < `*.auto.tfvars` < CLI `-var` / `-var-file` 순으로 덮어씁니다.
- **실전 문법 / 예시**: `terraform apply -var="env=prod"`는 `.tfvars` 파일의 값을 항상 덮어씁니다.
- **시험 / 실무 함정**: `*.auto.tfvars` 파일이 여러 개일 때는 알파벳 순서대로 로드되어 나중 파일이 이전 값을 덮어씁니다.

### 22. `lifecycle` Meta-Argument
- **핵심 정의**: 리소스의 생성·교체·삭제 동작 방식을 세밀하게 제어하는 특수 블록입니다.
- **동작 원리 / 핵심 규칙**: `create_before_destroy`, `prevent_destroy`, `ignore_changes`, `replace_triggered_by` 4가지 핵심 옵션을 제공합니다.
- **실전 문법 / 예시**: `lifecycle { create_before_destroy = true; ignore_changes = [tags] }`
- **시험 / 실무 함정**: `prevent_destroy = true`는 실수 삭제를 막아주지만, `.tf` 코드에서 해당 리소스 블록 자체를 지우면 보호가 풀립니다.

### 23. `precondition` & `postcondition`
- **핵심 정의**: 리소스·데이터소스·출력의 가정 조건을 검증하여 위반 시 Plan/Apply를 **즉시 중단(Hard Fail)** 시키는 블록입니다.
- **동작 원리 / 핵심 규칙**: `precondition`은 리소스 생성/수정 전에, `postcondition`은 생성/수정 후 결과 속성(`self`)을 검증합니다.
- **실전 문법 / 예시**: `lifecycle { postcondition { condition = self.public_ip != ""; error_message = "No IP" } }`
- **시험 / 실무 함정**: `self` 객체는 `precondition`에서는 사용할 수 없고 `postcondition`에서만 참조 가능합니다.

### 24. `check` Block (Continuous Validation)
- **핵심 정의**: Terraform v1.5+에서 도입된 독립 최상위 블록으로, 인프라 배포를 막지 않고 상태를 지속 검증합니다.
- **동작 원리 / 핵심 규칙**: 내부 `data` 소스로 실제 상태를 조회하고 `assert`가 실패하면 에러가 아닌 **비차단 경고(Warning)** 만 출력합니다.
- **실전 문법 / 예시**: `check "api_ok" { data "http" "h" { url = "..." } assert { condition = data.http.h.status_code == 200; error_message = "Down" } }`
- **시험 / 실무 함정**: `precondition`은 실패 시 배포를 중단(Fail)하지만, `check` 블록은 배포를 차단하지 않습니다.

### 25. `depends_on` (명시적 의존성)
- **핵심 정의**: 속성 참조(암시적 의존성)가 없는 두 리소스 간에 강제로 생성/삭제 순서를 지정하는 메타 인자입니다.
- **동작 원리 / 핵심 규칙**: DAG 그래프에 간선을 추가하여 선행 리소스가 완전히 준비된 후 후행 리소스를 실행합니다.
- **실전 문법 / 예시**: `depends_on = [aws_iam_role_policy.s3_read]`
- **시험 / 실무 함정**: `depends_on`에 리소스를 과도하게 지정하면 데이터 소스의 평가가 `apply` 시점으로 지연되어 불필요한 Plan 변경이 생길 수 있습니다.

### 26. Type Constraints (`list`, `set`, `map`, `object`, `tuple`) & `optional()`
- **핵심 정의**: 입력 변수가 허용하는 데이터 구조와 기본값을 엄격하게 강제하는 HCL 타입 시스템입니다.
- **동작 원리 / 핵심 규칙**: `list`는 순서가 있고 중복을 허용하며, `set`은 순서가 없고 중복을 제거합니다. `object` 내 선택 속성은 `optional(string, "default")`로 지정합니다.
- **실전 문법 / 예시**: `type = object({ port = number, protocol = optional(string, "tcp") })`
- **시험 / 실무 함정**: `map`은 모든 값의 타입이 같아야 하지만, `object`는 필드마다 서로 다른 타입을 가질 수 있습니다.

---

## 4. 모듈, Remote State 및 선언적 리팩토링

### 27. Root Module vs Child Module
- **핵심 정의**: 명령어를 실행하는 최상위 디렉터리(Root)와, `module` 블록으로 재사용 호출되는 하위 디렉터리(Child)의 구분입니다.
- **동작 원리 / 핵심 규칙**: Child Module은 캡슐화되어 있어, 부모가 내부 리소스 값을 쓰려면 반드시 `output` 블록을 통해 노출해야 합니다.
- **실전 문법 / 예시**: `module "vpc" { source = "terraform-aws-modules/vpc/aws"; version = "~> 5.0" }`
- **시험 / 실무 함정**: `version` 인자는 Terraform Registry 모듈에만 사용 가능하며, 로컬 경로(`"./mod"`)나 Git URL(`?ref=v1.0`)에는 쓸 수 없습니다.

### 28. Remote Backend & State Locking
- **핵심 정의**: `terraform.tfstate` 파일을 로컬 PC가 아닌 S3, GCS, HCP Terraform 등 중앙 원격 저장소에 보관하고 동시 수정을 잠그는 구조입니다.
- **동작 원리 / 핵심 규칙**: Apply 실행 전 잠금(Lock)을 획득해 두 사용자가 동시에 인프라를 덮어쓰는 Race Condition을 방지합니다.
- **실전 문법 / 예시**: 비정상 종료로 잠금이 남았을 때만 최후의 수단으로 `terraform force-unlock <LOCK_ID>` 실행
- **시험 / 실무 함정**: `backend` 블록 내부에서는 입력 변수(`var.*`)나 `locals`를 사용할 수 없으며 정적 문자열만 허용됩니다.

### 29. S3 Native State Locking (`use_lockfile = true`)
- **핵심 정의**: Terraform v1.10+에서 도입된 기능으로, 별도 DynamoDB 테이블 없이 S3 자체 기능만으로 State를 잠그는 표준 방식입니다.
- **동작 원리 / 핵심 규칙**: AWS S3의 Conditional Write(`If-None-Match`)를 이용해 `.tflock` 파일을 원자적으로 생성·해제합니다.
- **실전 문법 / 예시**: `backend "s3" { bucket = "tf-state"; key = "prod.tfstate"; region = "ap-northeast-2"; use_lockfile = true }`
- **시험 / 실무 함정**: 기존 `dynamodb_table` 인자는 Deprecated 방향이며, 004 시험에서는 `use_lockfile = true`가 최신 모범 사례입니다.

### 30. `terraform_remote_state` Data Source
- **핵심 정의**: 다른 워크스페이스나 프로젝트의 원격 State 파일에서 `output` 값을 읽기 전용으로 가져오는 데이터 소스입니다.
- **동작 원리 / 핵심 규칙**: 네트워크 팀의 State에서 VPC ID나 서브넷 ID를 애플리케이션 팀의 State가 참조할 때 사용합니다.
- **실전 문법 / 예시**: `data.terraform_remote_state.net.outputs.vpc_id`
- **시험 / 실무 함정**: 대상 State 전체를 읽어야 하므로 권한 관리 측면에서 SSM Parameter Store나 HCP Outputs 공유가 더 권장되기도 합니다.

### 31. `moved` Block (선언적 리소스 이동)
- **핵심 정의**: 리소스 이름을 바꾸거나 모듈 내부로 옮길 때 실제 인프라 파괴 없이 State 주소만 안전하게 이전하는 선언적 블록입니다.
- **동작 원리 / 핵심 규칙**: 구식 `terraform state mv` CLI와 달리 `plan` 단계에서 이동 내역을 미리 검증하고 Git PR 리뷰를 거칠 수 있습니다.
- **실전 문법 / 예시**: `moved { from = aws_s3_bucket.a; to = module.storage.aws_s3_bucket.a }`
- **시험 / 실무 함정**: `moved` 블록을 추가한 채로 최소 한 번 `apply`를 완료한 뒤에야 블록을 코드에서 정리할 수 있습니다.

### 32. `import` Block & `-generate-config-out`
- **핵심 정의**: 콘솔이나 수동으로 이미 생성된 클라우드 리소스를 코드 기반 선언으로 Terraform State에 편입하는 블록입니다.
- **동작 원리 / 핵심 규칙**: 구식 `terraform import` CLI를 대체하며, `-generate-config-out` 플래그와 함께 쓰면 HCL 코드까지 자동 생성합니다.
- **실전 문법 / 예시**: `import { to = aws_s3_bucket.legacy; id = "my-bucket" }` 후 `terraform plan -generate-config-out=gen.tf`
- **시험 / 실무 함정**: `import` 블록만 작성하고 대응하는 `resource` 블록(또는 자동 생성)이 없으면 Apply할 수 없습니다.

### 33. `removed` Block (`destroy = false`)
- **핵심 정의**: 실제 클라우드 리소스는 삭제하지 않고 Terraform의 State 관리 목록에서만 안전하게 분리하는 선언적 블록입니다.
- **동작 원리 / 핵심 규칙**: 구식 `terraform state rm` CLI를 대체하며, `lifecycle { destroy = false }` 설정이 핵심입니다.
- **실전 문법 / 예시**: `removed { from = aws_iam_user.legacy; lifecycle { destroy = false } }`
- **시험 / 실무 함정**: `destroy = true`로 설정하면 State 분리와 동시에 실제 클라우드 리소스까지 삭제되므로 주의해야 합니다.

### 34. Drift Detection (`terraform plan -refresh-only`)
- **핵심 정의**: 콘솔 수동 변경 등으로 발생한 실제 인프라와 State 간의 불일치(Drift)를 안전하게 탐지하고 동기화하는 방식입니다.
- **동작 원리 / 핵심 규칙**: 변경 내역을 먼저 눈으로 검증(`plan -refresh-only`)한 뒤 `apply -refresh-only`로 State만 업데이트합니다.
- **실전 문법 / 예시**: `terraform plan -refresh-only` → 검토 → `terraform apply -refresh-only`
- **시험 / 실무 함정**: 구식 `terraform refresh` 단독 명령은 확인 없이 즉시 State를 덮어써 위험하므로 사용이 비권장됩니다.

---

## 5. HCP Terraform, 워크스페이스 격리 및 거버넌스

### 35. CLI Workspace vs HCP Terraform Workspace
- **핵심 정의**: 로컬 백엔드 내 State 파일만 분리하는 CLI Workspace와, 권한·변수·실행 환경까지 완전 격리하는 HCP Workspace의 차이입니다.
- **동작 원리 / 핵심 규칙**: CLI Workspace(`terraform workspace select`)는 동일 코드와 동일 자격증명을 공유하므로 Prod/Dev 격리에 부적합합니다.
- **실전 문법 / 예시**: HCP Terraform에서는 `Organization > Project > Workspace` 계층으로 환경을 완전 격리합니다.
- **시험 / 실무 함정**: "CLI Workspace는 운영과 개발 환경의 보안 격리에 권장된다"는 선지는 무조건 오답입니다.

### 36. Variable Sets (HCP Terraform)
- **핵심 정의**: 여러 워크스페이스나 프로젝트에 공통 변수(리전, 공통 태그, 프록시 등)를 일괄 적용하고 중앙 관리하는 기능입니다.
- **동작 원리 / 핵심 규칙**: Global 또는 특정 Project/Workspace 범위로 지정 가능하며, 변경 시 연결된 모든 워크스페이스에 즉시 반영됩니다.
- **실전 문법 / 예시**: HCP UI/API에서 `Variable Set` 생성 후 `Apply to specific projects and workspaces` 선택
- **시험 / 실무 함정**: 개별 워크스페이스에 동일 이름의 변수가 정의되어 있으면, 워크스페이스 변수가 Variable Set 값을 덮어씁니다.

### 37. Dynamic Provider Credentials (OIDC)
- **핵심 정의**: 정적 API 키(`AWS_ACCESS_KEY_ID` 등)를 저장하지 않고, 매 Run마다 OIDC 토큰으로 단기 임시 자격증명을 발급받는 보안 기능입니다.
- **동작 원리 / 핵심 규칙**: HCP Terraform이 발급한 JWT/OIDC 토큰을 AWS STS, Azure AD, GCP가 검증해 임시 Role 권한을 부여합니다.
- **실전 문법 / 예시**: 워크스페이스 환경 변수에 `TFC_AWS_PROVIDER_AUTH = true`, `TFC_AWS_RUN_ROLE_ARN` 설정
- **시험 / 실무 함정**: 수명이 긴 정적 키 저장이 필요 없어 키 회전(Rotation) 및 유출 위험을 원천 제거합니다.

### 38. Speculative Plan (추측성 계획)
- **핵심 정의**: VCS(GitHub/GitLab) 연동 워크스페이스에서 Pull Request 생성 시 자동으로 실행되는 읽기 전용 가상 Plan입니다.
- **동작 원리 / 핵심 규칙**: 코드 리뷰어가 PR 머지 전에 인프라 변경 영향을 확인할 수 있도록 결과를 PR 코멘트로 표시합니다.
- **실전 문법 / 예시**: PR 오픈/커밋 푸시 시 자동 트리거 (CLI에서는 `terraform plan`을 HCP 원격 실행으로 수행 시 동일)
- **시험 / 실무 함정**: Speculative Plan은 State를 잠그거나 변경하지 않으며, **절대로 `Apply`로 이어질 수 없습니다.**

### 39. Sentinel & OPA (Policy-as-Code)
- **핵심 정의**: HCP Terraform에서 Plan 완료 후 Apply 직전에 인프라 코드가 보안·비용·규정 정책을 준수하는지 검사하는 엔진입니다.
- **동작 원리 / 핵심 규칙**: **Advisory**(경고), **Soft Mandatory**(차단 후 관리자 Override 가능), **Hard Mandatory**(무조건 차단) 3단계 강제 수준을 지원합니다.
- **실전 문법 / 예시**: Sentinel(HashiCorp 전용 언어) 또는 OPA(CNCF 오픈소스 Rego 언어)로 정책 작성 후 Policy Set에 연결
- **시험 / 실무 함정**: Policy Check는 `Apply` 이후 사후 감사가 아니라 **`Plan`과 `Apply` 사이**에 실행되는 사전 예방 통제입니다.

### 40. Health Assessments (Continuous Validation & Drift Detection)
- **핵심 정의**: 엔지니어가 수동으로 Run을 실행하지 않아도 HCP Terraform이 백그라운드에서 주기적으로 인프라 건강 상태를 감시하는 기능입니다.
- **동작 원리 / 핵심 규칙**: 주기적인 Drift Detection(상태 불일치 탐지)과 `check` 블록 기반의 Continuous Validation을 자동 수행합니다.
- **실전 문법 / 예시**: HCP Terraform Plus 이상 워크스페이스 설정에서 `Health Assessments` 활성화 및 Webhook/Slack 알림 연동
- **시험 / 실무 함정**: Health Assessments는 상태를 자동으로 원상 복구(Auto-remediate)하지 않고 드리프트를 탐지해 알림만 보냅니다.


---

## 5. 고급 HCL · 테스트 · 엔터프라이즈 운영 심화 (Advanced Topics)

### `terraform test` & Mock Providers (`.tftest.hcl`)
- **핵심 정의**: 실제 클라우드 비용이나 리소스 생성 없이 HCL 네이티브 테스트 파일(`.tftest.hcl`)로 모듈 동작과 조건 검증을 자동화하는 내장 테스트 프레임워크입니다.
- **동작 원리**: `command = plan` 또는 `command = apply` 블록과 `assert {}` 구문으로 출력/리소스 속성을 검증하며, `mock_provider "aws" {}` 를 사용하면 클라우드 자격증명 없이 오프라인 단위 테스트가 가능합니다.
- **실전/시험 함정**: `terraform validate`는 정적 문법만 검사하지만, `terraform test`는 실제 모듈의 논리적 조건(`assert`)과 변수 조합까지 검증합니다.

### `terraform_data` (구 `null_resource` 대체)
- **핵심 정의**: 외부 프로바이더 설치 없이 Terraform 코어에 내장되어 임의의 값 저장 및 `local-exec`/`remote-exec` 프로비저너 트리거(`triggers_replace`)를 수행하는 리소스입니다.
- **실전/시험 함정**: `null_resource`는 별도 `hashicorp/null` 프로바이더가 필요하지만, **`terraform_data`** 는 Terraform 1.4+ 코어 내장 리소스입니다.

### `nullable = false` & `optional()` Type Constraints
- **핵심 정의**: 변수에 `null`이 전달되어도 기본값(`default`)을 강제 유지하는 `nullable = false`와, 객체(Object) 변수 내 선택적 속성 및 기본값을 지정하는 `optional(string, "default")` 문법입니다.
- **실전/시험 함정**: `nullable = true`(기본값)인 변수에 호출자가 `null`을 명시적으로 넘기면 `default` 값이 무시되고 `null`이 들어갑니다!

### `sensitive` vs `ephemeral` vs `nonsensitive()`
- **핵심 정의**: 콘솔 출력 마스킹(`sensitive = true`), State/Plan 기록 원천 차단(`ephemeral`), 그리고 `for_each` 키로 사용 불가한 민감값의 마스킹을 의도적으로 해제하는 `nonsensitive()` 함수입니다.
- **실전/시험 함정**: `for_each` 키는 Plan 단계에서 리소스 주소(`aws_iam_user.this["alice"]`)로 노출되어야 하므로 `sensitive` 값을 그대로 넣으면 에러가 발생합니다.

### `create_before_destroy` vs `prevent_destroy` vs `ignore_changes`
- **핵심 정의**: 리소스 교체/삭제 시 동작을 제어하는 3대 `lifecycle` 메타 인자입니다.
- **동작 원리**:
  - `create_before_destroy = true`: 새 리소스를 먼저 만들고 트래픽 전환 후 기존 리소스 삭제(**무중단 교체**, 단 고유 이름 충돌 주의 — `name_prefix` 사용 권장).
  - `prevent_destroy = true`: 운영 DB/S3 실수 삭제 시 Plan/Apply 단계에서 에러로 차단.
  - `ignore_changes = [tags, desired_count]`: Auto Scaling이나 외부 시스템이 변경하는 속성의 드리프트 덮어쓰기 방지.

### `replace_triggered_by` Lifecycle Argument
- **핵심 정의**: 참조하는 다른 리소스나 특정 속성이 변경될 때 이 리소스도 함께 교체(Replace)하도록 강제하는 `lifecycle` 옵션입니다.
- **실전 예시**: `ConfigMap`이나 `Launch Template` 버전이 바뀔 때 연결된 리소스를 재배포 트리거할 때 유용합니다.

### `terraform apply -refresh-only` vs `terraform refresh`
- **핵심 정의**: 실제 인프라 변경 없이 클라우드 실제 상태를 읽어 State와 차이를 **Plan으로 먼저 검토한 뒤** 안전하게 동기화하는 `-refresh-only` 모드입니다.
- **실전/시험 함정**: 구식 `terraform refresh` 명령어는 사용자 확인(Plan 검토) 없이 즉시 State 파일을 덮어쓰므로 위험해 **deprecated(비권장)** 처리되었습니다.

### `terraform force-unlock <LOCK_ID>`
- **핵심 정의**: CI/CD 러너 강제 종료 등으로 원격 State 잠금(`.tflock` 또는 DynamoDB Lock)이 해제되지 않아 모든 `plan`/`apply`가 멈췄을 때 수동으로 잠금을 해제하는 비상 복구 명령입니다.
- **실전/시험 함정**: 다른 팀원의 실제 `apply`가 아직 실행 중일 때 `force-unlock`을 실행하면 State 파일이 손상(Corruption)되므로 반드시 실행 중인 프로세스가 없음을 확인한 후 사용해야 합니다.

### `terraform graph` & Resource Dependency (Implicit vs Explicit)
- **핵심 정의**: 리소스 간 참조(`aws_vpc.main.id`)로 자동 생성되는 **암시적 의존성(Implicit)** 과 `depends_on = [...]`으로 강제하는 **명시적 의존성(Explicit)** 입니다.
- **실전/시험 함정**: `depends_on`을 남용하면 Terraform의 병렬 생성 성능이 저하되고, `data` 소스에 `depends_on`을 걸면 Plan 단계에서 값을 알 수 없어 `(known after apply)` 가 증가합니다.

### `terraform console`
- **핵심 정의**: `for` 표현식, `cidrsubnet()`, `merge()`, `lookup()`, `flatten()` 같은 HCL 내장 함수와 현재 State 값을 대화형 REPL에서 즉시 테스트해 보는 디버깅 명령입니다.

### `TF_LOG` & `TF_LOG_PATH`
- **핵심 정의**: 프로바이더 API 호출·인증·gRPC 통신 디버깅 시 로그 상세도(`TRACE`, `DEBUG`, `INFO`, `WARN`, `ERROR`)와 파일 저장 경로를 제어하는 환경변수입니다.

### `HCP Terraform` Run Triggers & Workspace Outputs
- **핵심 정의**: 네트워크 Workspace(`vpc-prod`)가 성공적으로 `apply`를 마치면, 이를 구독하는 앱 Workspace(`eks-prod`)의 Plan/Apply를 자동으로 연쇄 실행하는 **Run Triggers**와, `tfe_outputs` 데이터 소스로 다른 Workspace의 `output`을 안전하게 참조하는 패턴입니다.

### `HCP Terraform` Private Registry & No-Code Modules
- **핵심 정의**: 조직 내부에서 검증·버전 관리되는 모듈을 배포하는 **Private Registry**와, 비전문가도 HCL 코드 작성 없이 UI 폼 입력만으로 표준 인프라를 배포할 수 있게 해주는 **No-Code Provisioning** 기능입니다.

### `HCP Terraform` Drift Detection & Continuous Validation (Health Assessments)
- **핵심 정의**: 백그라운드에서 주기적으로 실제 클라우드 상태와 State를 비교해 수동 변경(Drift)을 조기 경보하고, `check` 블록의 지속 검증(Continuous Validation) 실패를 알리는 거버넌스 기능입니다.

### `terraform_remote_state` Data Source vs `tfe_outputs` / SSM Parameter Store
- **핵심 정의**: 다른 State 파일의 전체 JSON을 읽어오는 `terraform_remote_state`는 호출자에게 **상대 State의 모든 민감 정보 읽기 권한까지 열어줘야 하는 보안 한계**가 있어, 최신 실무에서는 최소 권한 공유가 가능한 **`tfe_outputs`** 나 **AWS SSM Parameter Store / Consul** 경유 패턴이 권장됩니다.


---

## 6. Terraform 핵심 CLI · 함수 · 프로바이더 심화 용어 10선 (25,000자+ 완결판)

### `terraform init -reconfigure` vs `-migrate-state`
- **핵심 정의**: 백엔드 설정을 변경할 때 기존 State 데이터를 새 백엔드로 복사할지 여부(`-migrate-state`)와 기존 State 연동을 끊고 새 백엔드만 초기화할지(`-reconfigure`)를 결정하는 플래그입니다.

### `terraform apply -target=<addr>` (Targeted Apply)
- **핵심 정의**: 전체 구성이 아닌 특정 리소스(`-target=aws_instance.bastion`)와 그 의존성만 제한적으로 Plan/Apply하는 비상용 플래그입니다. HashiCorp는 일상 사용을 금지하고 장애 복구 시에만 사용하도록 권장합니다.

### `cidrsubnet(prefix, newbits, netnum)` & `cidrhost(prefix, hostnum)`
- **핵심 정의**: 상위 VPC CIDR(`10.0.0.0/16`)에서 서브넷 비트(`newbits = 8` → `/24`)와 인덱스(`netnum`)를 계산해 서브넷 CIDR을 자동 생성하는 HCL 내장 네트워크 함수입니다.

### `templatefile(path, vars)`
- **핵심 정의**: 외부 템플릿 파일(`.tftpl`)을 읽어 `${var}`, `%{for ...}`, `%{if ...}` 지시문을 평가한 문자열을 반환하는 HCL 함수로, EC2 `user_data`나 JSON/YAML 생성에 표준으로 사용됩니다.

### `validation` Block & `error_message`
- **핵심 정의**: 입력 변수(`variable`) 블록 내부에 `condition` 과 `error_message` 를 선언해 `plan` 실행 초반에 잘못된 입력값(예: CIDR 형식 오류, 비인가 인스턴스 타입)을 즉시 차단하는 사전 방어 장치입니다.

### `ephemeral` Resources & Write-Only (`*_wo`) Lifecycle
- **핵심 정의**: Plan 단계에서 임시 자격증명(Vault/Secrets Manager)을 생성·조회하되, Apply가 끝나면 즉시 폐기되어 **State와 Plan 파일에 어떠한 흔적도 남기지 않는** Terraform 1.10~1.12 핵심 보안 아키텍처입니다.

### `mock_provider` & `override_resource` (in `terraform test`)
- **핵심 정의**: `.tftest.hcl` 단위 테스트 시 실제 클라우드 API를 호출하지 않고 가짜 프로바이더 응답과 리소스 속성을 주입해 오프라인 CI에서 1초 만에 인프라 로직을 검증하는 테스트 기능입니다.

### `Dynamic Provider Credentials` (Workload Identity / OIDC)
- **핵심 정의**: HCP Terraform이 매 Plan/Apply 실행마다 서명된 OIDC JWT를 발급해 AWS/GCP/Azure IAM으로부터 단기 토큰을 자동 교환받는 키리스(Keyless) 인증 방식입니다.

### `terraform fmt -check -recursive` & `terraform validate`
- **핵심 정의**: CI 파이프라인 PR 검사 1단계에서 모든 `.tf` 파일의 표준 포맷팅 준수 여부(`fmt -check`)와 오프라인 HCL 문법/타입 정합성(`validate`)을 검증하는 필수 게이트 명령입니다.

### `Cloud-Agnostic` vs `Provider-Specific` IaC
- **핵심 정의**: Terraform은 단일 워크플로우(HCL)로 AWS·GCP·Azure·Kubernetes·SaaS를 통합 제어(**Multi-Cloud Workflow**)하지만, 각 클라우드의 리소스 스키마(`aws_vpc` vs `google_compute_network`)는 의도적으로 추상화하지 않고 프로바이더별로 명시해 클라우드 고유 기능을 100% 활용할 수 있게 설계되었습니다.
---

## 7. Terraform 004 실전 CLI · HCL · State · HCP 심화 용어 30선

### 7.1 `terraform graph` & DOT Dependency Visualization
- **핵심 정의**: HCL 코드 또는 실행 계획(`.tfplan`) 내부의 방향성 비순환 그래프(DAG)를 Graphviz DOT 포맷으로 출력해 리소스 간 암시적·명시적 의존성을 시각화하는 명령어입니다.
- **동작 원리 / 핵심 규칙**: `terraform graph -type=plan | dot -Tsvg > graph.svg` 형태로 파이프라인에서 의존성 병목이나 순환 참조 원인을 진단합니다.
- **시험 / 실무 함정**: `terraform graph`는 그래프 텍스트를 출력할 뿐 클라우드 리소스를 조회·변경하지 않습니다.

### 7.2 `terraform show -json <planfile>`
- **핵심 정의**: 바이너리 형태의 `.tfplan` 파일이나 현재 State를 기계 판독 가능한 표준 JSON 포맷으로 직렬화해 출력하는 명령어입니다.
- **동작 원리 / 핵심 규칙**: OPA(`conftest`), Sentinel, 또는 `jq` 기반 커스텀 CI 보안 검사 스크립트가 `.resource_changes[]` 배열을 파싱해 변경 유형과 속성 값을 검증할 때 필수입니다.
- **시험 / 실무 함정**: JSON 출력에는 민감 속성(`sensitive = true` 일반 변수/속성)이 포함될 수 있으므로 CI 로그에 전체 JSON을 그대로 출력하면 안 됩니다.

### 7.3 `terraform state pull` & `terraform state push`
- **핵심 정의**: 원격 백엔드에서 현재 State JSON 전체를 표준 출력(stdout)으로 내려받거나(`pull`), 로컬에서 복구한 State를 원격 백엔드에 업로드(`push`)하는 저수준 명령어입니다.
- **동작 원리 / 핵심 규칙**: `push` 시 원격 백엔드의 `serial` 번호가 로컬보다 크거나 `lineage` UUID가 다르면 안전을 위해 거부됩니다.
- **시험 / 실무 함정**: `terraform state pull > backup.tfstate`로 백업하는 것은 안전하지만, `push -force`는 최후의 비상 복구 수단으로만 써야 합니다.

### 7.4 `terraform state mv` vs `moved` Block
- **핵심 정의**: 리소스 주소 변경(이름 변경, 모듈 이동, `count` → `for_each`) 시 파괴/재생성 없이 State 주소만 이전하는 명령형 CLI(`state mv`)와 선언적 HCL 블록(`moved`)입니다.
- **동작 원리 / 핵심 규칙**: `moved` 블록은 Git PR 리뷰와 `terraform plan` 사전 검증이 가능하고 팀원/CI 환경에서도 자동 적용되므로 현대적 표준입니다.
- **시험 / 실무 함정**: `moved` 블록은 실행이 끝난 뒤에도 코드에 잠시 남겨두었다가 모든 환경(dev/stage/prod) 적용이 완료된 후 정리할 수 있습니다.

### 7.5 `terraform state rm` vs `removed` Block
- **핵심 정의**: 실제 클라우드 인프라는 삭제하지 않고 Terraform State 추적 목록에서만 리소스를 분리하는 명령형 CLI(`state rm`)와 선언적 HCL 블록(`removed`, v1.7+)입니다.
- **동작 원리 / 핵심 규칙**: `removed` 블록 내에 `lifecycle { destroy = false }`를 선언하면 코드에서 리소스 블록을 지워도 실제 클라우드 리소스를 파괴하지 않습니다.
- **시험 / 실무 함정**: `removed` 블록을 추가할 때는 반드시 기존 `resource` 블록을 코드에서 삭제해야 하며, `destroy = true`로 두면 일반 삭제와 동일하게 파괴됩니다.

### 7.6 `terraform state replace-provider`
- **핵심 정의**: State 파일 내부에 기록된 프로바이더 소스 주소(예: 레거시 `-/aws` → `registry.terraform.io/hashicorp/aws` 또는 사내 미러 도메인)를 일괄 치환하는 명령어입니다.
- **동작 원리 / 핵심 규칙**: 리소스를 건드리지 않고 State 메타데이터의 `provider` 경로만 재매핑합니다.
- **시험 / 실무 함정**: 사내 Private Registry로 프로바이더 미러를 이전하거나 오래된 Terraform v0.12 State를 업그레이드할 때 필수입니다.

### 7.7 `terraform providers lock`
- **핵심 정의**: 현재 작업 디렉터리가 사용하는 모든 프로바이더의 다중 OS/아키텍처(`linux_amd64`, `darwin_arm64` 등) 암호화 해시를 `.terraform.lock.hcl`에 미리 기록하는 명령어입니다.
- **동작 원리 / 핵심 규칙**: macOS에서 작업한 개발자가 Linux CI/CD 러너용 `zh:`/`h1:` 해시까지 Lock 파일에 포함해 커밋할 수 있게 해 줍니다.
- **시험 / 실무 함정**: `-platform` 플래그 없이 기본 `init`만 돌리면 현재 실행 중인 OS 아키텍처 해시만 저장되어 타 OS CI에서 `init`이 실패할 수 있습니다.

### 7.8 `terraform providers mirror <dir>`
- **핵심 정의**: 구성에 필요한 프로바이더 바이너리와 메타데이터 JSON을 로컬 파일시스템 디렉터리로 내려받아 폐쇄망(Air-Gapped) 배포 번들을 만드는 명령어입니다.
- **동작 원리 / 핵심 규칙**: 생성된 미러 디렉터리를 폐쇄망 러너로 복사한 뒤 `~/.terraformrc`의 `filesystem_mirror` 설정으로 연결합니다.
- **시험 / 실무 함정**: 미러링 시에도 타겟 서버의 OS에 맞게 `-platform=linux_amd64` 옵션을 정확히 지정해야 합니다.

### 7.9 `TF_CLI_ARGS` & `TF_CLI_ARGS_<subcommand>`
- **핵심 정의**: Terraform CLI 실행 시 사용자가 직접 타이핑하지 않아도 모든 명령 또는 특정 하위 명령에 기본 플래그를 자동 주입하는 환경변수입니다.
- **동작 원리 / 핵심 규칙**: `TF_CLI_ARGS_apply="-lock-timeout=3m"` 설정 시 `terraform apply` 실행 시마다 해당 플래그가 앞쪽에 자동 추가됩니다.
- **시험 / 실무 함정**: 사용자가 커맨드라인에 직접 입력한 플래그가 `TF_CLI_ARGS`보다 우선합니다.

### 7.10 `TF_PLUGIN_CACHE_DIR` (Shared Plugin Cache)
- **핵심 정의**: 여러 Terraform 프로젝트가 매번 수백 MB의 프로바이더 바이너리를 중복 다운로드하지 않도록 로컬 공통 캐시 폴더를 지정하는 환경변수입니다.
- **동작 원리 / 핵심 규칙**: 이미 캐시에 동일 버전이 있으면 `.terraform/providers/`로 심볼릭 링크(Symlink)를 연결해 초기화 속도를 비약적으로 높입니다.
- **시험 / 실무 함정**: 동일 머신에서 여러 CI 잡이 동시에 `terraform init`을 실행하며 같은 캐시 폴더에 쓰기를 시도하면 파일 손상 경합이 발생할 수 있습니다.

### 7.11 `-parallelism=n`
- **핵심 정의**: `plan` 또는 `apply` 단계에서 DAG 그래프의 독립 노드를 동시에 처리하는 최대 고루틴(동시 워커) 수를 제어하는 플래그입니다.
- **동작 원리 / 핵심 규칙**: 기본값은 `10`이며, API 스로틀링(`429 Too Many Requests`)이 심한 사내 API나 방화벽 장비 대상 배포 시 `-parallelism=1~3`으로 낮춰 안정성을 확보합니다.
- **시험 / 실무 함정**: 의존성이 직렬로 연결된 리소스(`depends_on` 체인)는 `-parallelism`을 100으로 올려도 순차 실행됩니다.

### 7.12 `-lock=false` & `-lock-timeout=<duration>`
- **핵심 정의**: Remote Backend State 잠금 대기 시간(`-lock-timeout=5m`)을 설정하거나 긴급 읽기 시 잠금을 건너뛰는(`-lock=false`) 플래그입니다.
- **동작 원리 / 핵심 규칙**: CI/CD 파이프라인에서 선행 배포가 끝나기를 기다렸다가 실행하려면 `-lock-timeout=5m`을 반드시 설정해야 즉시 실패하지 않습니다.
- **시험 / 실무 함정**: `apply`에서 `-lock=false`를 습관적으로 켜면 두 사람이 동시에 State를 수정해 인프라 State가 파손(Corruption)됩니다.

### 7.13 `ephemeral` Block Lifecycle (`Open`, `Renew`, `Close`)
- **핵심 정의**: Terraform v1.10+에서 `ephemeral` 리소스가 State/Plan에 저장되지 않고 실행 시간 동안만 임시 자격증명을 유지하는 3단계 프로토콜입니다.
- **동작 원리 / 핵심 규칙**: 실행 시작 시 `Open`으로 임시 시크릿/토큰을 열고, 장시간 Apply 중 만료 방지 시 `Renew`하며, 작업 종료 시 `Close`로 리스를 즉시 폐기합니다.
- **시험 / 실무 함정**: 일반 `resource`나 일반 `output` 블록에서는 `ephemeral` 값을 절대 참조할 수 없으며, 오직 `*_wo` 인자나 다른 `ephemeral` 컨텍스트만 허용됩니다.

### 7.14 `*_wo` & `*_wo_version` (Write-Only Pattern)
- **핵심 정의**: 프로바이더 스키마에서 값은 클라우드 API로 전송하지만 State와 Plan에는 전혀 저장하지 않는 Write-Only 인자(`password_wo`)와 변경 감지용 버전 트리거(`password_wo_version`) 쌍입니다.
- **동작 원리 / 핵심 규칙**: Terraform이 이전 비밀번호를 State에 저장하지 않기 때문에, 비밀번호를 바꾸고 싶을 때는 `*_wo_version` 정수/문자열을 증가시켜야 Update가 트리거됩니다.
- **시험 / 실무 함정**: `password_wo` 값만 바꾸고 `password_wo_version`을 그대로 두면 Terraform은 변경 사항을 감지하지 못하고 `No changes`를 출력합니다!

### 7.15 `terraform test` (`run`, `assert`, `expect_failures`)
- **핵심 정의**: 외부 테스트 프레임워크 없이 `.tftest.hcl` 파일로 Plan/Apply 단위·통합 검증을 수행하는 Terraform 내장 테스트 엔진(v1.6+)입니다.
- **동작 원리 / 핵심 규칙**: 각 `run` 블록은 `command = plan` 또는 `command = apply`를 선택하며 `assert` 조건 실패 시 테스트를 실패 처리하고, 생성된 리소스는 자동 정리(`destroy`)됩니다.
- **시험 / 실무 함정**: 잘못된 변수 입력이 정상적으로 차단되는지 검증하는 네거티브 테스트에는 `expect_failures = [var.env]`를 선언합니다.

### 7.16 `mock_provider` & `override_resource` (in `.tftest.hcl`)
- **핵심 정의**: 실제 클라우드 계정 인증이나 과금 없이 `terraform test`가 가짜(Mock) 리소스 속성 값을 합성해 단위 테스트를 실행할 수 있게 해 주는 기능(v1.7+)입니다.
- **동작 원리 / 핵심 규칙**: `mock_provider "aws" {}` 선언 시 계산된 속성(`id`, `arn`)에 더미 값을 채워 주며, 특정 ARN 포맷이 필요하면 `override_resource`로 원하는 값을 지정합니다.
- **시험 / 실무 함정**: `mock_provider`는 `command = apply` 모드에서도 실제 클라우드 API를 호출하지 않고 빠르게 HCL 로직·출력·조건식을 검증합니다.

### 7.17 `try()` & `can()` Error-Safe Functions
- **핵심 정의**: 표현식 평가 중 발생하는 오류(존재하지 않는 키, 타입 변환 실패 등)를 예외 중단 대신 안전하게 처리하는 HCL 내장 함수입니다.
- **동작 원리 / 핵심 규칙**: `try(a, b, c)`는 왼쪽부터 에러 없이 평가되는 첫 값을 반환하고, `can(expr)`은 에러 없이 평가 가능하면 `true`, 에러 시 `false`를 반환합니다.
- **시험 / 실무 함정**: `variable`의 `validation` 블록 `condition` 작성 시 `can(regex(...))` 패턴이 정규식 불일치 에러를 `false`로 바꾸는 표준 공식입니다.

### 7.18 `flatten()`, `merge()`, `zipmap()` Collection Functions
- **핵심 정의**: 중첩 리스트/맵 구조를 `for_each`가 요구하는 평탄한 단일 레벨 맵/집합으로 가공할 때 가장 많이 쓰이는 3대 컬렉션 함수입니다.
- **동작 원리 / 핵심 규칙**: `flatten()`으로 다중 루프 결과(`[[a,b],[c]]`)를 1차원 리스트로 펴고, `for` 표현식으로 `{ for item in local.flat : item.key => item }` 맵을 만들어 `for_each`에 넘깁니다.
- **시험 / 실무 함정**: `merge(map1, map2)`에서 동일한 키가 양쪽에 모두 존재하면 **가장 뒤에 전달된 `map2`의 값이 승리**합니다.

### 7.19 `cidrsubnet()` & `cidrsubnets()` Network Math
- **핵심 정의**: VPC 기본 CIDR 대역으로부터 서브넷 CIDR 블록을 프로그래밍 방식으로 자동 분할 계산하는 네트워크 함수입니다.
- **동작 원리 / 핵심 규칙**: `cidrsubnet(prefix, newbits, netnum)`은 기존 마스크에 `newbits`를 더한 뒤 `netnum`번째 블록을 반환하며, `cidrsubnets(prefix, newbits...)`는 크기가 다른 여러 서브넷을 겹치지 않게 연속 분할합니다.
- **시험 / 실무 함정**: 두 번째 인자 `newbits`는 최종 서브넷 마스크(예: 24)가 아니라 **기존 마스크(예: 16)에 더할 비트 수(예: 8)** 임을 절대 혼동하지 마세요!

### 7.20 `jsonencode()` & `yamlencode()` vs Heredoc
- **핵심 정의**: HCL 맵/객체 구조를 유효한 JSON 또는 YAML 문자열로 안전하게 직렬화하는 인코딩 함수입니다.
- **동작 원리 / 핵심 규칙**: Heredoc(`<<EOF`)에 문자열 보간을 직접 쓰는 방식과 달리 쉼표 누락, 따옴표 이스케이프 오류를 컴파일 타임에 원천 차단합니다.
- **시험 / 실무 함정**: AWS IAM 정책은 `jsonencode()` 또는 `data "aws_iam_policy_document"` 사용이 공식 모범 사례입니다.

### 7.21 `plantimestamp()` vs `timestamp()`
- **핵심 정의**: 실행 시점의 UTC 타임스탬프를 반환하지만, 매번 `plan`마다 값이 달라져 불필요한 리소스 변경 Diff를 유발하는 `timestamp()`를 대체하기 위해 Plan 시점에 값을 고정하는 `plantimestamp()`(v1.5+)입니다.
- **동작 원리 / 핵심 규칙**: `timestamp()`는 Plan 단계에서는 알 수 없는 값(`known after apply`)으로 처리되어 매 Apply마다 태그나 설정을 계속 수정하지만, `plantimestamp()`는 Plan 단계에서 타임스탬프가 확정됩니다.
- **시험 / 실무 함정**: 리소스 태그에 `CreatedAt = timestamp()`를 넣으면 실행할 때마다 매번 업데이트되는 영구 드리프트 함정에 빠집니다.

### 7.22 `import` Block with `-generate-config-out`
- **핵심 정의**: 클라우드 콘솔에 이미 존재하는 수동 리소스의 ID를 `import {}` 블록에 적고 `terraform plan -generate-config-out=generated.tf`를 실행해 HCL 코드까지 자동 생성하는 기능(v1.5+)입니다.
- **동작 원리 / 핵심 규칙**: 생성된 `.tf` 코드를 검토·정제한 뒤 `terraform apply`를 실행하면 실제 인프라 변경 없이 State로 편입됩니다.
- **시험 / 실무 함정**: `import {}` 블록은 Terraform v1.7+부터 `for_each`도 지원해 수십 개 리소스를 한꺼번에 선언적으로 Import할 수 있습니다.

### 7.23 `check` Block vs `precondition` / `postcondition`
- **핵심 정의**: 인프라 배포를 중단시키는 하드 검증(`precondition`/`postcondition`)과, 배포를 막지 않고 지속적 경고(Warning)만 출력하는 비차단 검증(`check` 블록, v1.5+)의 구분입니다.
- **동작 원리 / 핵심 규칙**: `check` 블록 내부에 `data "http"` 등 `scoped` 데이터 소스를 두어 배포 직후 실제 웹사이트 HTTP 200 응답 여부를 무중단 검증할 수 있습니다.
- **시험 / 실무 함정**: `check` 블록의 `assert`가 실패해도 Exit Code는 0(Apply 성공)이며, HCP Terraform Health Assessments가 이를 주기적으로 재평가합니다.

### 7.24 `terraform_data` vs `null_resource`
- **핵심 정의**: 외부 `hashicorp/null` 프로바이더 설치 없이 Terraform Core에 내장된 범용 트리거·상태 저장 리소스(`terraform_data`, v1.4+)입니다.
- **동작 원리 / 핵심 규칙**: `triggers_replace` 속성에 입력한 값이 바뀌면 교체를 트리거하고, `input` 값을 `output`으로 보존해 `replace_triggered_by`와 결합합니다.
- **시험 / 실무 함정**: `null_resource`는 별도 프로바이더 다운로드가 필요하지만 `terraform_data`는 내장(`terraform.io/builtin/terraform`)이므로 `init`이 필요 없습니다.

### 7.25 `provider` `default_tags` & `ignore_tags`
- **핵심 정의**: AWS 프로바이더 레벨에서 모든 관리형 리소스에 공통 태그를 자동 부여(`default_tags`)하고, 외부 시스템이 동적으로 추가한 태그 변경은 Plan Diff에서 무시(`ignore_tags`)하는 설정입니다.
- **동작 원리 / 핵심 규칙**: 리소스 개별 `tags` 블록과 자동 병합되며, 동일 키 충돌 시 리소스 레벨 `tags`가 우선합니다.
- **시험 / 실무 함정**: 일부 리소스(예: `aws_autoscaling_group`의 `tag` 블록)는 프로바이더 `default_tags`를 자동 상속하지 않아 별도 확인이 필요합니다.

### 7.26 HCP Terraform Execution Modes (`Remote` · `Local` · `Agent`)
- **핵심 정의**: HCP Terraform 워크스페이스에서 `plan`/`apply` 연산이 실제로 어느 컴퓨팅 환경에서 실행되는지 결정하는 3가지 실행 모드입니다.
- **동작 원리 / 핵심 규칙**: `Remote`는 HCP 클라우드 러너, `Local`은 사용자/기존 CI 머신(HCP는 State만 저장), `Agent`는 프라이빗 사내망의 `tfc-agent` 컨테이너가 실행합니다.
- **시험 / 실무 함정**: 방화벽 뒤 프라이빗 네트워크의 DB/온프레미스 서버를 HCP Terraform으로 관리하려면 `Local`이 아니라 **`Agent` 모드**가 표준 해법입니다.

### 7.27 HCP Terraform `tfe_outputs` Data Source
- **핵심 정의**: HCP Terraform 워크스페이스 간 출력(`output`) 값을 공유할 때 전체 State 파일 접근 권한 없이 비민감 Output만 안전하게 읽어오는 전용 데이터 소스입니다.
- **동작 원리 / 핵심 규칙**: `terraform_remote_state` 데이터 소스는 대상 워크스페이스의 전체 State JSON 접근을 요구해 시크릿 노출 위험이 있으나, `tfe_outputs`는 Remote State Sharing 설정과 함께 최소 권한 원칙을 지킵니다.
- **시험 / 실무 함정**: HCP Terraform 환경에서 워크스페이스 간 의존성 데이터 전달 시 `tfe_outputs`가 최신 권장 패턴입니다.

### 7.28 HCP Terraform Run Tasks (`pre_plan` · `post_plan` · `pre_apply` · `post_apply`)
- **핵심 정의**: HCP Terraform 실행 파이프라인의 4개 시점에 외부 서드파티 보안·비용·티켓팅 도구(Snyk, Wiz, Datadog, ServiceNow 등)를 Webhook으로 통합하는 확장 게이트입니다.
- **동작 원리 / 핵심 규칙**: 각 Run Task는 워크스페이스별로 `Advisory`(경고 후 진행) 또는 `Mandatory`(통과 시까지 차단) 수준을 선택할 수 있습니다.
- **시험 / 실무 함정**: Plan 결과를 기반으로 실제 인프라 보안 취약점을 평가하는 도구(Wiz, Prisma Cloud)는 **`post_plan` 단계**에 연결해야 변경 후 리소스 속성을 검사할 수 있습니다.

### 7.29 HCP Terraform No-Code Ready Modules
- **핵심 정의**: 플랫폼 팀이 Private Registry에 배포한 표준 모듈을 비전문가(앱 개발자)가 HCL 코드 작성 없이 HCP UI 폼 입력만으로 셀프서비스 배포할 수 있게 해 주는 기능입니다.
- **동작 원리 / 핵심 규칙**: 모듈 설계 시 변수 타입, 기본값, 설명을 명확히 정의하고 No-Code 호환 옵션을 활성화하면 클릭 몇 번으로 전용 워크스페이스와 인프라가 생성됩니다.
- **시험 / 실무 함정**: No-Code 배포된 인프라도 HCP Terraform 내부에서는 일반 워크스페이스와 동일하게 State 관리, Drift 탐지, Policy-as-Code 검사를 모두 받습니다.

### 7.30 Terraform Stacks (`.tfcomponent.hcl` & `.tfdeploy.hcl`)
- **핵심 정의**: 상호 의존적인 다수의 인프라 계층(네트워크+클러스터+애드온)과 다중 리전/다중 환경(dev/stage/prod) 배포를 단일 선언적 단위로 묶어 오케스트레이션하는 차세대 HCP Terraform 기능입니다.
- **동작 원리 / 핵심 규칙**: 컴포넌트 간 의존성이 있는 상태에서 아직 값이 확정되지 않은 경우 **Deferred Changes(지연 변경)** 로 두 단계에 걸쳐 자동 수렴(Converge)하며, `orchestrate` 규칙으로 조건 충족 시 자동 승인(`auto_approve`)합니다.
- **시험 / 실무 함정**: 기존 단일 Workspace는 리전·환경마다 State와 Run Trigger를 수동 복제해야 했으나, Stacks는 컴포넌트 선언과 배포 대상(`deployment`)을 분리해 대규모 복제 반복을 제거합니다.
### 7.31 `one()` Built-in Function
- **핵심 정의**: 0개 또는 1개의 요소를 가진 리스트/집합/튜플에서 단일 값(또는 0개일 때 `null`)을 안전하게 꺼내며, 2개 이상이면 즉시 에러를 발생시키는 HCL 내장 함수입니다.
- **동작 원리 / 핵심 규칙**: `count = var.create_eip ? 1 : 0` 패턴의 리소스 속성을 참조할 때 `aws_eip.this[0].public_ip`(생성 안 됐을 때 인덱스 에러 발생) 대신 `one(aws_eip.this[*].public_ip)`를 쓰면 안전합니다.
- **시험 / 실무 함정**: `for_each`로 생성한 맵 리소스에 직접 `one()`을 쓸 수 없으므로 `values(aws_eip.this)[*].public_ip`처럼 리스트로 먼저 변환해야 합니다.

### 7.32 Ellipsis (`...`) Grouping Operator in `for` Expressions
- **핵심 정의**: 맵을 생성하는 `for` 표현식의 값(Value) 뒤에 `...`를 붙여, 동일한 키로 매핑되는 여러 항목을 에러 대신 리스트로 자동 그룹화하는 연산자입니다.
- **동작 원리 / 핵심 규칙**: `{ for u in var.users : u.team => u.name... }` 실행 시 `{"platform" = ["alice", "bob"], "data" = ["carol"]}` 형태의 `map(list(string))`을 생성합니다.
- **시험 / 실무 함정**: `...` 없이 중복 키가 발생하면 Terraform은 `Duplicate object key` 에러를 내고 중단합니다.

### 7.33 `-detailed-exitcode` Flag
- **핵심 정의**: `terraform plan` 실행 결과를 단순 성공/실패(0/1)가 아니라 `0`(변경 없음), `1`(에러), `2`(변경 사항 존재)로 세분화해 반환하는 CI/CD 자동화 플래그입니다.
- **동작 원리 / 핵심 규칙**: 야간 Drift 탐지 스케줄 잡에서 `terraform plan -refresh-only -detailed-exitcode`를 실행해 Exit Code `2`일 때만 경보를 울리는 패턴이 표준입니다.
- **시험 / 실무 함정**: Bash 스크립트에 `set -e`가 켜져 있으면 Exit Code `2`를 에러로 간주해 스크립트가 중단되므로 `set +e`로 감싸서 코드 값을 분기 처리해야 합니다.

### 7.34 `TF_IN_AUTOMATION` Environment Variable
- **핵심 정의**: Terraform이 사람이 보는 터미널이 아니라 CI/CD 파이프라인에서 실행 중임을 CLI에 알리는 환경변수(`true` 설정)입니다.
- **동작 원리 / 핵심 규칙**: `plan` 완료 후 *"To perform exactly these actions, run the following command..."* 같은 대화형 후속 명령 안내 문구를 생략해 CI 로그를 깔끔하게 유지합니다.
- **시험 / 실무 함정**: `-input=false`나 `-auto-approve` 플래그를 자동으로 활성화해 주지는 않으므로 CI에서는 플래그를 별도로 명시해야 합니다.

### 7.35 Sentinel `tfplan/v2` vs `tfconfig/v2` vs `tfrun`
- **핵심 정의**: HCP Terraform의 Sentinel Policy-as-Code가 실행 컨텍스트 데이터를 참조하기 위해 임포트하는 3대 핵심 데이터 소스입니다.
- **동작 원리 / 핵심 규칙**: `tfplan/v2`는 Plan 결과(계산된 리소스 변경점), `tfconfig/v2`는 정적 HCL 코드 구조(프로바이더/모듈 선언), `tfrun`은 워크스페이스 이름·비용 추산(`tfrun.cost_estimate`)·커밋 정보를 제공합니다.
- **시험 / 실무 함정**: 모듈 내부 리소스나 동적 변수가 적용된 실제 배포 예정 속성을 검사하려면 `tfconfig/v2`가 아니라 **`tfplan/v2`** 를 사용해야 합니다.
