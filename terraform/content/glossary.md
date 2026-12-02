# 📖 HashiCorp Terraform Associate 대백과 용어사전

### `.terraform.lock.hcl` (Dependency Lock File)
프로바이더의 정확한 버전과 플랫폼별 해시를 고정하는 잠금 파일. 반드시 Git에 커밋하며, 버전 갱신은 `terraform init -upgrade`로 수행합니다.

### `ephemeral` & Write-Only (`*_wo`) Arguments
Terraform 1.10~1.12에서 도입된 보안 기능으로, 비밀번호·임시 자격증명이 `terraform.tfstate` 및 Plan 파일에 평문으로 저장되는 것을 원천 차단합니다.

### `for_each` vs `count`
`for_each`는 맵/집합 키로 인스턴스를 식별해 항목 제거 시 타 리소스 재생성을 방지하며, `count`는 정수 인덱스 기반이라 조건부(0/1) 생성에만 권장됩니다.

### `moved` / `import` / `removed` Blocks
명령형 CLI(`state mv`, `import`, `state rm`) 대신 HCL 코드에 선언해 `terraform plan` 검증과 Git 코드 리뷰를 거쳐 안전하게 리팩토링·편입·분리하는 표준 블록입니다.

### `precondition` / `postcondition` vs `check` Block
`precondition`/`postcondition`은 위반 시 실행을 중단(Hard Fail)하며, `check` 블록은 배포를 막지 않고 경고(Warning)만 발생시키는 지속 검증 도구입니다.

### S3 Native State Locking (`use_lockfile = true`)
Terraform 1.10+에서 추가된 기능으로 별도 DynamoDB 테이블 없이 S3 Conditional Write만으로 안전한 원격 State 잠금을 제공합니다.

### Sentinel / OPA (Policy-as-Code)
HCP Terraform에서 Plan 완료 후 Apply 직전에 실행되어 보안·비용·태깅 정책 위반 인프라 생성을 사전 차단하는 코드 기반 정책 엔진입니다.
