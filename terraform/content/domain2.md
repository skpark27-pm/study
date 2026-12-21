# Domain 2: HCL 고급 구성, 표현식 및 시크릿 보호 (30%)

Domain 2는 전체 시험에서 가장 높은 비중(**30%**)을 차지하며, Terraform **v1.10~v1.12의 핵심 보안 혁신(`ephemeral` & `*_wo`)** 과 선언적 반복·조건·검증 문법을 깊이 있게 다룹니다.

---

## 1. 변수 우선순위, 타입 제약 및 `sensitive` vs `ephemeral` + `*_wo`

### 1.1 입력 변수(Input Variables) 값 할당 우선순위
동일한 변수가 여러 곳에 정의된 경우, Terraform은 아래 순서대로 값을 덮어씁니다(**아래로 갈수록 높은 우선순위**).

1. 환경 변수: `TF_VAR_<name>` (가장 낮음)
2. `terraform.tfvars` 또는 `terraform.tfvars.json`
3. `*.auto.tfvars` 또는 `*.auto.tfvars.json` (파일명 알파벳 역순으로 덮어쓰기)
4. CLI 플래그: `-var="foo=bar"` 또는 `-var-file="prod.tfvars"` (**가장 높음**)

### 1.2 시크릿 보호의 패러다임 전환: `sensitive = true` vs `ephemeral` & Write-Only (`*_wo`)

| 구분 | `sensitive = true` (기존) | `ephemeral = true` + `*_wo` (Terraform v1.10–v1.12 최신) |
| :--- | :--- | :--- |
| **CLI / UI 출력 마스킹** | 마스킹됨 (`(sensitive value)`) | 마스킹됨 및 Plan/State 기록 자체 불가 |
| **`terraform.tfstate` 저장** | **평문(Plaintext)으로 저장됨 (치명적 한계)** | **State 파일에 절대 저장되지 않음** |
| **`.tfplan` 파일 저장** | **평문으로 저장됨** | **Plan 파일에 절대 저장되지 않음** |
| **주 사용처** | 단순 출력 숨김 | DB 마스터 비밀번호, 임시 STS 토큰, Vault 동적 시크릿 |

```hcl
# 1. Ephemeral 변수 선언 (State/Plan에 영구 저장 불가)
variable "db_password" {
  type      = string
  ephemeral = true
}

# 2. Ephemeral 리소스로 임시 시크릿 동적 생성 (Apply 종료 시 폐기)
ephemeral "aws_secretsmanager_secret_version" "db_secret" {
  secret_id = "prod/rds/master"
}

# 3. Write-Only (*_wo) 인자에만 전달 가능 (일반 인자에는 전달 시 에러)
resource "aws_db_instance" "main" {
  identifier          = "prod-db"
  engine              = "postgres"
  instance_class      = "db.t4g.medium"
  username            = "admin"
  password_wo         = var.db_password # State에 미저장!
  password_wo_version = 1               # 비밀번호 회전 시 버전 숫자만 증가
}
```

> **🎯 실전/시험 함정: `sensitive = true`가 보안을 보장한다는 착각**
> 시험에서 "`sensitive = true`를 설정하면 `terraform.tfstate` 파일에서도 암호화되어 숨겨진다"는 선지는 **100% 오답**입니다. `sensitive = true`는 오직 콘솔 화면과 로그 출력만 가릴 뿐, State 파일에는 여전히 평문으로 저장됩니다. State 자체에서 시크릿을 배제하려면 반드시 **`ephemeral` 값과 `*_wo` (Write-Only) 인자**를 조합해야 합니다.

---

## 2. 반복문(`count` vs `for_each`), `dynamic` 블록 및 `for` 표현식

### 2.1 `count` vs `for_each` 아키텍처 비교

| 비교 항목 | `count` | `for_each` |
| :--- | :--- | :--- |
| **허용 타입** | 정수 (`number`) | 집합 (`set(string)`) 또는 맵 (`map(any)`) |
| **State 인덱스 키** | 숫자 인덱스 (`aws_iam_user.this[0]`) | 문자열 키 (`aws_iam_user.this["alice"]`) |
| **중간 항목 삭제 시** | 뒤쪽 인덱스 전체가 밀리며 **연쇄 파괴·재생성** | 해당 키의 리소스만 정확히 삭제 (**타 리소스 무영향**) |
| **권장 용도** | `count = var.enable ? 1 : 0` (조건부 생성) | 다중 인스턴스(서브넷, IAM 유저, S3 버킷 등) |

### 2.2 `for` 표현식과 `dynamic` 블록
- **`for` 표현식**: 리스트나 맵을 변환할 때 사용합니다. `[for s in var.list : upper(s)]`는 리스트를, `{for k, v in var.map : k => v if v.enabled}`는 맵을 반환합니다. `...` (ellipsis)를 붙이면 중복 키를 리스트로 그룹화합니다.
- **`dynamic` 블록**: 리소스 내부의 **중첩 블록(Nested Block)** (예: `aws_security_group`의 `ingress`)을 동적으로 반복 생성할 때 사용합니다. 단, 최상위 리소스 자체를 반복할 때는 `dynamic`이 아니라 `for_each`를 써야 합니다.

```hcl
resource "aws_security_group" "web" {
  name = "web-sg"

  dynamic "ingress" {
    for_each = var.allowed_ports # 기본 반복자 이름은 블록명(ingress)
    content {
      from_port   = ingress.value
      to_port     = ingress.value
      protocol    = "tcp"
      cidr_blocks = ["10.0.0.0/8"]
    }
  }
}
```

> **🎯 실전/시험 함정: `for_each`에 `toset()` 사용 시 Apply 전 미확정 값(Unknown) 오류**
> `for_each`의 키는 **`plan` 단계에서 이미 확정(Known)되어 있어야** 합니다. 다른 리소스가 `apply`로 생성된 후에야 알 수 있는 ID(예: `aws_instance.app[*].id`)를 `for_each`에 직접 넣으면 `Invalid for_each argument` 오류가 발생합니다. 이 경우 `count`를 사용하거나 알려진(Known) 키 맵으로 구조를 설계해야 합니다.

---

## 3. `lifecycle` 메타 인자 & 검증 블록 (`precondition`/`postcondition` vs `check`)

### 3.1 `lifecycle` 4대 핵심 규칙
1. **`create_before_destroy = true`**: 리소스 교체(Replace) 시 기존 리소스를 먼저 삭제하는 기본 동작을 뒤집어, **새 리소스를 먼저 생성하고 트래픽 전환 후 기존 리소스를 삭제**해 무중단 교체를 구현합니다. (단, 고유 이름 충돌 주의)
2. **`prevent_destroy = true`**: 해당 리소스를 삭제하려는 Plan/Apply가 실행되면 **에러를 발생시켜 삭제를 원천 차단**합니다(프로덕션 DB, KMS 키 보호). 단, 코드 블록 자체를 지우면 효력이 사라집니다.
3. **`ignore_changes = [tags, desired_count]`**: 외부(콘솔, Auto Scaling 등)에서 변경된 특정 속성의 드리프트를 Terraform이 되돌리지 않도록 무시합니다. (`all` 키워드 사용 가능)
4. **`replace_triggered_by = [null_resource.trigger.id]`**: 참조하는 다른 리소스나 속성이 변경될 때 현재 리소스를 강제로 교체합니다.

### 3.2 중단형 검증(`precondition`/`postcondition`) vs 비차단 지속 검증(`check`)

```hcl
# 1. 리소스 내부 검증: 실패 시 즉시 실행 중단 (Hard Fail)
resource "aws_instance" "web" {
  ami           = data.aws_ami.ubuntu.id
  instance_type = var.instance_type

  lifecycle {
    precondition {
      condition     = data.aws_ami.ubuntu.architecture == "x86_64"
      error_message = "AMI 아키텍처는 반드시 x86_64여야 합니다."
    }
    postcondition {
      condition     = self.public_ip != ""
      error_message = "퍼블릭 IP가 할당되지 않았습니다."
    }
  }
}

# 2. 독립 최상위 check 블록: 실패해도 Apply를 막지 않고 경고(Warning)만 출력
check "health_check" {
  data "http" "api" {
    url = "https://${aws_instance.web.public_ip}/health"
  }
  assert {
    condition     = data.http.api.status_code == 200
    error_message = "경고: 웹 엔드포인트가 HTTP 200을 반환하지 않습니다."
  }
}
```

> **🎯 실전/시험 함정: `check` 블록은 배포를 차단(Fail)하는가?**
> **아닙니다!** `precondition`과 `postcondition`은 조건이 `false`이면 **에러(Error)를 내고 `plan`/`apply`를 즉시 중단**하지만, `check` 블록 내의 `assert`는 실패하더라도 **비차단 경고(Warning)만 출력**하고 인프라 배포는 정상 완료합니다. 또한 `self` 객체는 `precondition`에서는 쓸 수 없고 **`postcondition`에서만** 생성된 자기 자신의 속성을 참조할 수 있습니다.


---

## 5. 실전 HCL Lab: `ephemeral` + `*_wo` 시크릿 무흔적 배포 & `check` 지속 검증

```hcl
# 1. State와 Plan 파일에 절대 평문 기록되지 않는 임시 자격증명 (Terraform 1.10~1.12)
ephemeral "aws_secretsmanager_secret_version" "db_pw" {
  secret_id = "prod/rds/master-password"
}

resource "aws_db_instance" "main" {
  identifier          = "prod-postgres"
  engine              = "postgres"
  instance_class      = "db.m7g.large"
  allocated_storage   = 100
  username            = "pgadmin"
  password_wo         = ephemeral.aws_secretsmanager_secret_version.db_pw.secret_string
  password_wo_version = 1 # 비밀번호 회전 시 이 버전 숫자만 2로 올리면 갱신 트리거!

  lifecycle {
    prevent_destroy = true
    precondition {
      condition     = var.env != "prod" || self.allocated_storage >= 100
      error_message = "운영 DB는 최소 100GB 이상이어야 합니다."
    }
  }
}

# 2. 배포를 중단하지 않고(Non-blocking Warning) 인프라 상태를 지속 검증하는 check 블록
check "api_health_endpoint" {
  data "http" "health" {
    url = "https://${aws_lb.api.dns_name}/healthz"
  }
  assert {
    condition     = data.http.health.status_code == 200
    error_message = "API 헬스체크가 200 OK를 반환하지 않습니다 (경고)."
  }
}
```


---

## 6. 실전 Terraform 고급 표현식(`for`, `dynamic`, `cidrsubnet`) & 트러블슈팅 마스터

```hcl
# 1. cidrsubnet()으로 VPC /16 대역에서 AZ별 /24 퍼블릭/프라이빗 서브넷 자동 계산
variable "azs" {
  default = ["ap-northeast-2a", "ap-northeast-2b", "ap-northeast-2c"]
}

locals {
  public_cidrs  = { for idx, az in var.azs : az => cidrsubnet("10.0.0.0/16", 8, idx) }      # 10.0.0.0/24, 1.0/24, 2.0/24
  private_cidrs = { for idx, az in var.azs : az => cidrsubnet("10.0.0.0/16", 8, idx + 10) } # 10.0.10.0/24, 11.0/24, 12.0/24
}

# 2. dynamic 블록으로 보안 그룹 인바운드 규칙 반복 생성
resource "aws_security_group" "app" {
  name   = "app-sg"
  vpc_id = aws_vpc.main.id

  dynamic "ingress" {
    for_each = var.allowed_ports
    content {
      from_port   = ingress.value.port
      to_port     = ingress.value.port
      protocol    = "tcp"
      cidr_blocks = ingress.value.cidrs
    }
  }
}
```

### Terraform 실전 트러블슈팅 5대 시나리오
1. **`Error acquiring the state lock`**: 이전 CI 잡이 강제 종료됨 → 실행 중인 `apply`가 없음을 확인 후 `terraform force-unlock <LOCK_ID>`.
2. **`Cycle: aws_security_group.a -> aws_security_group.b`**: 두 SG가 인라인 `ingress/egress`로 서로를 참조 → 반드시 별도의 **`aws_vpc_security_group_ingress_rule` / `aws_security_group_rule`** 리소스로 분리!
3. **`for_each` map key cannot be determined until apply**: `for_each` 키로 아직 생성되지 않은 리소스의 `id`를 사용함 → 변수/정적 키(`var.subnets` 키)를 사용하거나 2단계 `-target` 적용.
4. **리소스 이름 충돌로 `create_before_destroy` 실패**: `name = "my-sg"` 고정 이름 사용 시 새 리소스가 먼저 만들어질 때 이름 충돌 → **`name_prefix = "my-sg-"`** 사용!
5. **모듈 소스 변경 후 `plan` 에러**: 모듈 `source`나 `version`을 바꾼 뒤에는 반드시 **`terraform init`**(또는 `init -upgrade`)을 재실행해야 `.terraform/modules` 캐시가 갱신됩니다.


---

## 7. 실전 Terraform HCL 고급 타입 시스템 · 함수 · 커스텀 검증 마스터

### 7.1 HCL 복합 타입(Complex Types) & 컬렉션 함수 정밀 비교
| 타입 / 함수 | 특징 및 문법 | 실무 활용 예시 |
| :--- | :--- | :--- |
| **`list(string)` vs `set(string)`** | `list`는 순서·중복 허용(`count` 적합) / `set`은 중복 불가·순서 없음(`for_each` 직접 전달 가능!) | `for_each = toset(["dev", "staging", "prod"])` |
| **`map(any)` vs `object({...})`** | `map`은 모든 값 타입이 동일해야 함 / `object`는 필드마다 다른 타입(`string`, `number`, `bool`) 허용 | `variable "vpc_cfg" { type = object({ cidr = string, az_count = number, nat = optional(bool, true) }) }` |
| **`flatten()`** | 중첩 리스트(`[[a, b], [c]]`)를 단일 1차원 리스트(`[a, b, c]`)로 평탄화 | 다중 VPC × 다중 서브넷 중첩 루프를 단일 `for_each` 맵으로 펼칠 때 필수! |
| **`merge()` & `coalesce()`** | `merge(default_tags, env_tags)` (뒤 맵이 우선) / `coalesce(a, b, "fallback")` (첫 non-null 값) | 모듈 기본 태그 + 환경별 오버라이드 태그 병합 |
| **`try()` & `can()`** | `try(var.cfg.endpoint, "default")` (에러 시 대체값) / `can(regex("^[a-z]+$", var.name))` | `validation` 블록에서 정규식/타입 검사 시 매우 유용! |

### 7.2 `terraform test` (`.tftest.hcl`) 완전 자동화 예제
```hcl
# tests/vpc_validation.tftest.hcl
mock_provider "aws" {}

run "verify_subnet_count_and_tags" {
  command = plan
  variables {
    env      = "prod"
    vpc_cidr = "10.10.0.0/16"
    azs      = ["ap-northeast-2a", "ap-northeast-2b"]
  }
  assert {
    condition     = length(aws_subnet.private) == 2
    error_message = "Private subnet count must match AZ count."
  }
  assert {
    condition     = aws_vpc.main.tags["Environment"] == "prod"
    error_message = "VPC Environment tag must be 'prod'."
  }
}
```


---

## 8. 실전 Terraform 고급 HCL 패턴: `for` 중첩 · `cidrsubnets` · `templatefile` · 동적 검증

```hcl
# 1. templatefile()로 EC2 User Data / IAM Policy / K8s Manifest 동적 렌더링
resource "aws_instance" "app" {
  ami           = data.aws_ami.al2023.id
  instance_type = "m7g.large"
  user_data = templatefile("${path.module}/templates/init.sh.tftpl", {
    db_host = aws_db_instance.main.address
    ports   = [8080, 8443]
  })
}

# 2. 다중 조건 validation 블록 (Terraform 1.9+: 타 변수 및 data/locals 참조까지 가능!)
variable "instance_type" {
  type = string
  validation {
    condition     = var.env != "prod" || startswith(var.instance_type, "m7g.") || startswith(var.instance_type, "c7g.")
    error_message = "운영 환경(prod)에서는 Graviton 3/4(m7g/c7g) 패밀리만 허용됩니다."
  }
}

# 3. 중첩 맵 평탄화(flatten): VPC별 다중 서브넷을 단일 for_each 맵으로 변환
locals {
  subnet_pairs = flatten([
    for vpc_key, vpc in var.vpcs : [
      for az, cidr in vpc.subnets : {
        key  = "${vpc_key}-${az}"
        vpc  = vpc_key
        az   = az
        cidr = cidr
      }
    ]
  ])
  subnet_map = { for s in local.subnet_pairs : s.key => s }
}
```
