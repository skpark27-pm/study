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
---

## 9. 고급 HCL 함수 백과: 컬렉션 · 인코딩 · 에러 방어 · 날짜/네트워크 실전 Lab

Terraform 내장 함수는 별도 `import` 없이 HCL 표현식 어디에서나 호출할 수 있으며, `terraform console`에서 즉시 결과를 검증할 수 있습니다. `004` 시험에서는 특히 중첩 데이터 평탄화, 안전한 폴백 처리(`try`/`can`/`coalesce`), 그리고 CIDR 네트워크 계산이 핵심입니다.

### 9.1 실무·시험 최빈출 HCL 함수 카테고리별 정밀 표

| 카테고리 | 핵심 함수 | 동작 설명 및 실전 HCL 예시 |
| :--- | :--- | :--- |
| **안전 폴백 & 검증** | `try()`, `can()`, `coalesce()` | `try(var.config.timeout, 30)`: 에러 없이 첫 번째 유효 식 반환<br>`can(regex("^prod-", var.env))`: boolean 반환 → `validation` 블록 필수<br>`coalesce(var.custom_name, local.default_name)`: null/빈문자열 제외 첫 값 |
| **컬렉션 변환** | `merge()`, `flatten()`, `distinct()`, `zipmap()`, `chunklist()` | `merge(local.base_tags, var.extra_tags)`: 뒤의 맵이 앞의 키 덮어씀<br>`flatten([[1,2],[3]])` → `[1,2,3]`<br>`zipmap(["a","b"], [1,2])` → `{a=1, b=2}` |
| **문자열 & 템플릿** | `format()`, `join()`, `split()`, `replace()`, `startswith()`, `strcontains()`, `templatestring()` | `format("app-%03d-%s", count.index + 1, var.env)` → `app-001-prod`<br>`templatestring(var.inline_tmpl, { env = var.env })` (v1.9+) |
| **인코딩 & 해시** | `jsonencode()`, `yamlencode()`, `base64encode()`, `filebase64sha256()`, `sha256()` | IAM Policy는 heredoc 대신 `jsonencode({...})` 사용 권장 (문법 검증 + 변수 이스케이프 자동)<br>Lambda zip 변경 감지는 `source_code_hash = filebase64sha256("fn.zip")` |
| **IP / CIDR 계산** | `cidrsubnet()`, `cidrsubnets()`, `cidrhost()` | `cidrsubnet("10.0.0.0/16", 8, 2)` → `"10.0.2.0/24"`<br>`cidrhost("10.0.2.0/24", 10)` → `"10.0.2.10"` |
| **날짜 / 시간** | `plantimestamp()`, `timeadd()`, `formatdate()` | `timeadd(plantimestamp(), "8760h")`: Plan 시점 고정 타임스탬프 기반 인증서/토큰 만료일 계산 |

### 9.2 `terraform console` 인터랙티브 검증 & `lookup` vs Bracket 접근

```hcl
# terraform console 로 함수 결과 즉시 테스트 (실제 인프라 변경 없음)
$ terraform console
> cidrsubnets("10.20.0.0/16", 4, 4, 8, 8)
tolist([
  "10.20.0.0/20",
  "10.20.16.0/20",
  "10.20.32.0/24",
  "10.20.33.0/24",
])
> merge({ env = "dev", tier = "web" }, { env = "prod" })
{
  "env" = "prod"
  "tier" = "web"
}
> try(tonumber("abc"), 0)
0
```

* **시험 함정**: `lookup(map, key, default)`는 키가 존재할 때만 값을 반환하지만, 현대 HCL에서는 `try(var.map[key], "default")` 또는 `object({ port = optional(number, 443) })`가 null 안전성과 타입 검사를 동시에 제공하므로 더 선호됩니다.

---

## 10. `ephemeral` + Write-Only (`*_wo`) 아키텍처 심층 해부 & Vault/KMS Lab

Terraform v1.10~v1.12에서 완성된 **Ephemeral Values & Write-Only Arguments**는 IaC 역사상 가장 큰 보안 아키텍처 전환입니다. 시험에서는 "왜 `sensitive = true`만으로 부족한가?"와 "`*_wo` + `*_wo_version` 회전 메커니즘"을 깊이 묻습니다.

### 10.1 `ephemeral` 리소스 생명주기 3단계 (`Open` → `Use` → `Close`)

1. **Open**: `plan` 또는 `apply` 실행 시 Terraform이 `ephemeral` 블록(예: `ephemeral "aws_secretsmanager_secret_version"`, `ephemeral "random_password"` 또는 Vault 동적 토큰)을 메모리 내에서 열어 임시 값을 생성/조회합니다.
2. **Use**: 오직 다른 `ephemeral` 변수, `ephemeral` 로컬/리소스 속성, 프로바이더 블록 인증, 또는 일반 리소스의 **Write-Only(`*_wo`)** 인자에만 전달됩니다.
3. **Close**: 작업이 끝나는 즉시 임시 리소스의 `Close` 메서드를 호출해 리스를 폐기(Revoke)하며, **`.tfstate` 및 `.tfplan` 바이너리 어디에도 값을 남기지 않습니다.**

### 10.2 실전 Lab: `ephemeral` + `password_wo` + `password_wo_version` 비밀번호 무흔적 회전

```hcl
# secrets_ephemeral.tf (Terraform v1.11+ & AWS Provider v5.89+)
variable "db_secret_version" {
  type        = number
  default     = 1
  description = "비밀번호를 안전하게 회전(Rotate)하고 싶을 때만 숫자를 1씩 증가"
}

# 1. 메모리에만 존재하고 State/Plan에 저장되지 않는 임시 랜덤 비밀번호 생성
ephemeral "random_password" "rds_master" {
  length           = 24
  override_special = "!#$%&*()-_=+[]{}:?"
}

# 2. Secrets Manager에도 Write-Only(secret_string_wo)로 저장 — State 파일 평문 저장 0바이트!
resource "aws_secretsmanager_secret" "rds_creds" {
  name                    = "prod/rds/master-password"
  recovery_window_in_days = 7
}

resource "aws_secretsmanager_secret_version" "rds_creds" {
  secret_id                = aws_secretsmanager_secret.rds_creds.id
  secret_string_wo         = jsonencode({
    username = "app_admin"
    password = ephemeral.random_password.rds_master.result
  })
  secret_string_wo_version = var.db_secret_version
}

# 3. RDS 인스턴스 역시 password_wo + password_wo_version 사용
resource "aws_db_instance" "prod" {
  identifier              = "prod-postgres-01"
  engine                  = "postgres"
  engine_version          = "16.4"
  instance_class          = "db.m7g.large"
  allocated_storage       = 100
  username                = "app_admin"
  password_wo             = ephemeral.random_password.rds_master.result
  password_wo_version     = var.db_secret_version
  skip_final_snapshot     = false
  final_snapshot_identifier = "prod-postgres-01-final"
}
```

```bash
# 검증: State 파일 안에 비밀번호가 단 한 글자도 없는지 jq로 직접 확인!
terraform apply -auto-approve
terraform state pull | jq '.resources[] | select(.type=="aws_db_instance") | .instances[0].attributes | {password, password_wo, password_wo_version}'
# 출력 예: { "password": null, "password_wo": null, "password_wo_version": 1 }
```

* **핵심 시험 포인트**: Write-Only(`*_wo`) 인자는 State에 이전 값을 기록하지 않으므로, Terraform은 값이 바뀌었는지 스스로 Diff할 수 없습니다. 따라서 비밀번호를 회전하려면 반드시 함께 제공되는 버전 트리거 인자(**`password_wo_version`**, `secret_string_wo_version`) 값을 올려야만 Update Plan이 생성됩니다!
* **`nonsensitive()`의 위험성**: `nonsensitive(var.secret)`는 민감 마킹을 강제로 벗겨 터미널/로그에 값을 노출시키므로, 오직 해시/길이가 중요하지 않은 비민감 파생 키(예: 맵의 키 이름)를 `for_each`에 쓸 때만 극히 제한적으로 사용합니다(`for_each` 키에는 `sensitive` 값 사용 불가 규칙 때문).

---

## 11. `terraform test` (`.tftest.hcl`) · Mock Providers · `lifecycle` 심화 검증

Terraform v1.6에서 정식 도입되고 v1.7+에서 **Mock Provider (`mock_provider`)** 로 완성된 `terraform test` 프레임워크는 외부 Python/Go(Terratest) 없이 순수 HCL만으로 단위 테스트와 통합 테스트를 모두 실행합니다.

### 11.1 `mock_provider` + `override_resource` 단위 테스트 완전 예제

```hcl
# tests/security_unit.tftest.hcl — 클라우드 비용 0원, API 자격증명 없이 1초 만에 실행!
mock_provider "aws" {
  # 모든 aws 리소스의 계산된 속성(arn, id 등)을 가짜 값으로 자동 생성
  override_resource {
    target = aws_s3_bucket.artifacts
    values = {
      arn    = "arn:aws:s3:::mock-prod-artifacts-bucket"
      bucket = "mock-prod-artifacts-bucket"
    }
  }
}

variables {
  environment = "prod"
  enable_kms  = true
}

run "verify_s3_encryption_and_public_access_block" {
  command = plan

  assert {
    condition     = aws_s3_bucket_public_access_block.artifacts.block_public_acls == true
    error_message = "운영 환경 S3 버킷은 반드시 퍼블릭 ACL 차단이 true여야 합니다."
  }

  assert {
    condition     = one(aws_s3_bucket_server_side_encryption_configuration.artifacts.rule[*].apply_server_side_encryption_by_default[0].sse_algorithm) == "aws:kms"
    error_message = "enable_kms = true 일 때 SSE 알고리즘은 aws:kms 여야 합니다."
  }
}

run "reject_invalid_environment_name" {
  command = plan
  variables {
    environment = "local-hack"
  }
  # variable validation 실패를 의도한 네거티브 테스트 (실패해야 테스트 통과!)
  expect_failures = [
    var.environment,
  ]
}
```

### 11.2 `lifecycle` 5대 메타 인자 실전 함정 매트릭스

| 메타 인자 | 핵심 동작 | 실무·시험 치명적 함정 |
| :--- | :--- | :--- |
| `create_before_destroy = true` | 새 리소스 먼저 생성 후 기존 리소스 삭제 | 고정 이름 리소스(`bucket = "my-app"`, IAM Role 고정 `name`)에 켜면 이름 충돌 에러 발생 → `name_prefix` 사용 필수! 또한 의존하는 리소스로 전파됨 |
| `prevent_destroy = true` | Plan/Apply/Destroy 시 리소스 파괴 시도를 즉시 에러로 차단 | **코드 블록 자체를 파일에서 삭제해 버리면 `prevent_destroy` 설정도 같이 사라져 파괴됨!** 안전한 해제는 `removed {}` 블록 사용 |
| `ignore_changes = [tags, desired_count]` | 외부(ASG, 콘솔)에서 변경된 특정 속성의 Diff 무시 | 최초 리소스 **생성(Create)** 시에는 무시되지 않으며, 이후 Update 시에만 적용됨 (`ignore_changes = all` 가능) |
| `replace_triggered_by = [null_resource.cfg]` | 참조 대상 리소스/속성이 변경될 때 현재 리소스를 강제 교체 | v1.2+ 도입. `terraform_data`와 결합해 설정 파일 해시 변경 시 EC2/컨테이너 자동 롤링 교체에 활용 |
| `precondition` / `postcondition` | 리소스 생성 전(`pre`)·후(`post`) 조건 검증 실패 시 실행 중단 | `check` 블록과 달리 실패 시 즉시 Hard Fail로 Apply를 멈춤 (`check`는 Warning만 출력) |
---

## 12. 실전 HCL 고급 패턴 Lab: Multi-Tier VPC · IAM Policy Builder · 동적 조건부 모듈

단일 리소스 문법을 넘어 실제 프로덕션 수준의 모듈을 작성할 때는 `data "aws_iam_policy_document"`, `locals` 기반 정규화(Normalization), `null` 병합 패턴, 그리고 `for_each` + `dynamic` 조합이 핵심입니다.

### 12.1 `aws_iam_policy_document` vs `jsonencode()` 조합 및 동적 Statement 생성

```hcl
# iam_policy_builder.tf — 조건부 S3 버킷 접근 + KMS 복호화 권한을 안전하게 조립
variable "allowed_s3_arns" {
  type    = list(string)
  default = []
}

variable "kms_key_arn" {
  type     = string
  default  = null
  nullable = true
}

data "aws_iam_policy_document" "app_role" {
  # 기본 CloudWatch Logs 쓰기 권한 (항상 포함)
  statement {
    sid       = "AllowCloudWatchLogs"
    effect    = "Allow"
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["arn:aws:logs:ap-northeast-2:123456789012:log-group:/aws/app/*"]
  }

  # allowed_s3_arns 리스트가 비어있지 않을 때만 S3 읽기 Statement 동적 추가!
  dynamic "statement" {
    for_each = length(var.allowed_s3_arns) > 0 ? [1] : []
    content {
      sid       = "AllowScopedS3Read"
      effect    = "Allow"
      actions   = ["s3:GetObject", "s3:ListBucket"]
      resources = var.allowed_s3_arns
    }
  }

  # kms_key_arn이 null이 아닐 때만 KMS 복호화 Statement 추가
  dynamic "statement" {
    for_each = var.kms_key_arn != null ? [var.kms_key_arn] : []
    content {
      sid       = "AllowKMSDecrypt"
      effect    = "Allow"
      actions   = ["kms:Decrypt", "kms:GenerateDataKey"]
      resources = [statement.value]
      condition {
        test     = "StringEquals"
        variable = "kms:ViaService"
        values   = ["s3.ap-northeast-2.amazonaws.com"]
      }
    }
  }
}
```

### 12.2 중첩 객체 `optional()` + 기본값 병합 + `validation` 크로스 변수 검사 (v1.9+)

Terraform v1.9부터는 `variable` 내부의 `validation` 블록이 **다른 입력 변수(`var.other`)나 `locals`, `data` 소스까지 직접 참조**할 수 있게 되었습니다! (기존 v1.8까지는 오직 자기 자신 `var.<self>`만 참조 가능했습니다.)

```hcl
# variables_advanced.tf (Terraform v1.9 ~ v1.12)
variable "environment" {
  type = string
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment는 dev, staging, prod 중 하나여야 합니다."
  }
}

variable "rds_config" {
  type = object({
    instance_class      = optional(string, "db.t4g.medium")
    multi_az            = optional(bool, false)
    deletion_protection = optional(bool, false)
    backup_retention    = optional(number, 7)
  })

  # Terraform v1.9+ Cross-Variable Validation: 다른 변수(var.environment) 참조 가능!
  validation {
    condition     = var.environment != "prod" || (var.rds_config.multi_az == true && var.rds_config.deletion_protection == true && var.rds_config.backup_retention >= 14)
    error_message = "prod 환경에서는 반드시 multi_az=true, deletion_protection=true, backup_retention>=14 를 설정해야 합니다."
  }
}
```

---

## 13. HCL 표현식 · 타입 변환 · 연산자 함정 마스터

### 13.1 HCL 타입 시스템과 자동/명시적 형 변환 규칙

| 표현식 / 패턴 | 반환 타입 | 실무 및 시험에서 자주 틀리는 함정 |
| :--- | :--- | :--- |
| `toset(["a", "b", "a"])` | `set(string)` | 중복 자동 제거 & **순서 소실**. `for_each`에 리스트를 넣을 때 반드시 `toset()` 변환 필요 |
| `[for k, v in var.map : "${k}=${v}" if v != null]` | `tuple` / `list` | `[]` 대괄호는 **List/Tuple** 생성, `{}` 중괄호는 **Map/Object** 생성! |
| `{ for s in var.items : s.env => s... }` | `map(list(object))` | **Ellipsis (`...`)** 연산자는 중복 키를 에러 대신 **리스트로 그룹화**함! (모르면 100% 틀리는 고급 문법) |
| `aws_subnet.priv[*].id` (Splat) | `list(string)` | **`count`로 만든 리소스(리스트)** 에만 Splat(`[*]`) 사용 가능! `for_each` 리소스(맵)에 `[*]` 쓰면 에러 → `[for s in aws_subnet.priv : s.id]` 또는 `values(aws_subnet.priv)[*].id` 사용 |
| `var.a == null ? "default" : var.a` | `string` | `var.a`가 `""`(빈 문자열)일 때는 삼항 연산자가 `""`를 그대로 반환함. 빈 문자열까지 걸러내려면 `coalesce(var.a, "default")` 사용 |
| `one(aws_eip.nat[*].public_ip)` | `string` or `null` | 요소가 0개면 `null`, 1개면 그 값 반환, 2개 이상이면 즉시 에러! 조건부 `count = var.enabled ? 1 : 0` 리소스 참조 시 `[0]` 인덱스 에러 방지에 최적 |

### 13.2 `for_each` Unknown Value 함정 (Plan-time Determinism)

```hcl
# [오류 발생] apply 전에 개수를 알 수 없는 동적 속성을 for_each 키로 쓰면 Plan 단계에서 즉시 실패!
# Error: Invalid for_each argument — The "for_each" map includes keys derived from resource attributes that cannot be determined until apply.
resource "aws_route53_record" "wrong" {
  for_each = { for dvo in aws_acm_certificate.cert.domain_validation_options : dvo.domain_name => dvo }
  # ... 만약 aws_acm_certificate의 domain_name 자체가 미정 리소스 출력에서 왔다면 실패!
}

# [정석 해법] for_each 키는 항상 var/local 같은 정적 문자열(Domain Name)로 고정하고, 값(Value)만 동적 참조!
resource "aws_route53_record" "cert_validation" {
  for_each = toset(var.cert_domains) # 키는 Plan 시점에 100% 확정됨!
  name     = each.value
  # ...
}
```

* **시험 핵심 철칙**: Terraform은 `plan` 단계에서 리소스 그래프(DAG)를 확정해야 하므로, **`count` 수량과 `for_each`의 Key(집합 원소 또는 맵의 키)** 는 반드시 Apply 이전(Plan 시점)에 알려져 있어야 합니다. 단, 맵의 Value는 Apply 이후(`known after apply`)에 결정되어도 무방합니다!
---

## 14. Data Source 고급 활용 (`http`, `archive_file`) · `check` 지속 검증 · 문자열 추출 Lab

Terraform의 `data` 블록은 자신이 생성·관리하지 않는 외부 리소스 정보(최신 AMI, 현재 AWS 계정 ID, 이미 존재하는 VPC 등)를 **읽기 전용(Read-Only)** 으로 조회할 때 사용합니다. 특히 `check` 블록 내부에 `data "http"`를 스코핑하면 배포 후 엔드포인트 생존 여부까지 검증할 수 있습니다.

### 14.1 `data "http"` Scoped Data Source + `check` 지속 검증 + Lambda 패키징 Lab

```hcl
# health_and_package.tf — Lambda Zip 자동 해시 계산 및 배포 후 API 응답 비차단(Non-blocking) 검증
data "aws_caller_identity" "current" {}
data "aws_region" "current" {}

# 로컬 파이썬 코드를 자동으로 zip 압축하고 변경 시에만 Lambda 재배포
data "archive_file" "api_handler" {
  type        = "zip"
  source_dir  = "${path.module}/src/handler"
  output_path = "${path.module}/dist/handler.zip"
}

resource "aws_lambda_function" "api" {
  function_name    = "orders-api-${var.environment}"
  role             = aws_iam_role.lambda_exec.arn
  handler          = "index.handler"
  runtime          = "python3.12"
  filename         = data.archive_file.api_handler.output_path
  source_code_hash = data.archive_file.api_handler.output_base64sha256
}

# check 블록 내부에만 존재하는 Scoped Data Source: 실패해도 Apply는 성공(Exit 0)하고 Warning만 발생!
check "api_health_verification" {
  data "http" "healthz" {
    url = "https://${aws_apigatewayv2_api.main.api_endpoint}/healthz"
    request_headers = {
      Accept = "application/json"
    }
  }

  assert {
    condition     = data.http.healthz.status_code == 200
    error_message = "경고: API Gateway /healthz 엔드포인트가 200 OK를 반환하지 않았습니다 (현재: ${data.http.healthz.status_code})."
  }
}
```

### 14.2 정규식(`regex`, `regexall`) & 문자열 조작 실전 패턴

* **`regex(pattern, string)`**: 문자열에서 첫 번째 매칭 캡처 그룹을 반환합니다. 매칭 실패 시 에러를 내므로 **`can(regex(...))`** 로 감싸 `validation` 블록에 씁니다.
* **`regexall(pattern, string)`**: 매칭되는 모든 결과를 리스트로 반환하므로 매칭이 없어도 에러 없이 빈 리스트 `[]`를 반환합니다.
* **`path.module` vs `path.root` vs `path.cwd`**:
  - `path.module`: 현재 블록이 작성된 **자식 모듈 디렉터리** 경로 (모듈 내부 파일 `templatefile("${path.module}/templates/policy.json.tftpl", ...)` 참조 시 필수!).
  - `path.root`: 최상위 Root 모듈 디렉터리 경로.
  - `path.cwd`: `terraform` 명령을 실행한 현재 작업 디렉터리 경로.

---

## 15. Domain 2 시험 최다 출제 HCL 함정 8선 요약표

| 함정 주제 | 자주 나오는 오답 보기 | 정확한 HCL 정답 원리 |
| :--- | :--- | :--- |
| **변수 우선순위 최고 위계** | `terraform.tfvars` 또는 `TF_VAR_*` | CLI 플래그 **`-var` / `-var-file`** (가장 나중에 지정된 것이 최종 승리) |
| **`sensitive = true` 보안 범위** | State 파일에서도 암호화/마스킹된다 | **아니다!** 터미널/UI 출력만 가리므로 State/Plan 보호에는 **`ephemeral` + `*_wo`** 필수 |
| **`count` vs `for_each` 동시 사용** | 한 리소스에 `count`와 `for_each` 함께 사용 | **문법 에러(불가)**. 또한 `for_each`는 Set/Map만 받으므로 List는 `toset()` 변환 필수 |
| **`dynamic` 블록 용도** | 최상위 `resource`를 반복 생성할 때 사용 | **오류.** `dynamic`은 리소스 **내부 중첩 블록(`ingress`, `tag`)** 전용 |
| **`local` vs `variable`** | `locals` 블록에도 `validation` 사용 가능 | **불가능.** `validation` 블록은 오직 `variable` 블록 내부에만 선언 가능 |
| **`precondition` vs `check`** | `check` 실패 시 Apply가 즉시 중단된다 | **아니다.** `precondition`/`postcondition`만 중단(Hard Fail), `check`는 **경고(Warning)** 만 출력 |
| **`ephemeral` 출력 가능 여부** | `output`에 `ephemeral` 값을 넣으면 자동 마스킹 | 일반 `output`에는 참조 자체를 컴파일 에러로 차단 (`ephemeral` 전용 컨텍스트만 허용) |
| **대괄호 `[]` vs 중괄호 `{}` in `for`** | `[for k, v in map : k => v]` | `=>` 키-값 매핑은 반드시 **중괄호 `{}`** (`{for k, v in map : k => v}`) 사용 |
