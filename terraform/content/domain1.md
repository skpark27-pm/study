# Domain 1: IaC 개념, 프로바이더 및 핵심 워크플로우 (25%)

![Terraform Core Workflow](images/01_tf_core_workflow.svg)

## 핵심 비교: 명령어 및 버전 제약 정밀 구분

| 구분 | 역할 및 동작 | 실전 시험 핵심 함정 |
| :--- | :--- | :--- |
| **`terraform validate`** | 오프라인 HCL 문법·타입 검증 | 원격 State나 클라우드 API를 호출하지 않음 |
| **`terraform plan`** | 원격 State + 실제 API 비교 후 Diff 계산 | 실제 인프라 변경 없음 (`-out=tfplan` 저장 권장) |
| **`.terraform.lock.hcl`** | 선택된 정확한 프로바이더 버전·해시 고정 | **반드시 Git 커밋**, 갱신은 `terraform init -upgrade` |
| **`~> 5.4.0` vs `~> 5.4`** | `5.4.0`은 `<5.5.0`까지, `5.4`는 `<6.0`까지 | 마지막 자리수만 증가 허용(Pessimistic Constraint) |
| **`-replace=<addr>`** | Plan 검토 후 특정 리소스 안전 교체 | 구식 `terraform taint` 대체 (State 사전 오염 없음) |
