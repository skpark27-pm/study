# Domain 2: HCL 고급 구성, 표현식 및 시크릿 보호 (30%)

## 1. `sensitive = true` vs `ephemeral` & Write-Only (`*_wo`)
- **`sensitive = true`**: CLI/UI 화면 출력만 가릴 뿐 **`terraform.tfstate`에는 평문으로 저장**됩니다.
- **`ephemeral` + `*_wo` (Terraform 1.10~1.12)**: DB 비밀번호·임시 토큰이 **State 파일과 Plan 파일에 절대 기록되지 않는** 최신 보안 표준입니다.

## 2. `count` vs `for_each` & `precondition` vs `check`
- **`count`**: 정수 인덱스(`[0]`, `[1]`) → 앞 항목 삭제 시 뒤 리소스 전체 연쇄 재생성!
- **`for_each`**: 맵 키/집합 문자열 → 특정 항목만 안전하게 추가·삭제.
- **`precondition`/`postcondition`**: 위반 시 Plan/Apply **즉시 중단(Hard Fail)**.
- **`check` 블록**: 인프라 지속 검증, 실패 시 **비차단 경고(Warning)** 만 출력.
