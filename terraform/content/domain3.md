# Domain 3: 모듈 아키텍처, Remote State 및 선언적 리팩토링 (25%)

## 선언적 리팩토링 3대 블록 (CI/CD 정석)

| 목적 | 구식 명령형 CLI (비권장) | 최신 선언적 HCL 블록 (권장) | 핵심 장점 |
| :--- | :--- | :--- | :--- |
| **주소/모듈 이동** | `terraform state mv` | `moved { from = ... to = ... }` | `plan` 검토 가능, 무중단 리팩토링 |
| **기존 리소스 편입** | `terraform import` | `import { to = ... id = ... }` | `-generate-config-out` 코드 자동 생성 |
| **State에서만 분리** | `terraform state rm` | `removed { lifecycle { destroy = false } }` | 실제 리소스 유지 + Git 감사 이력 |
| **드리프트 탐지** | `terraform refresh` | `terraform plan -refresh-only` | State 무단 덮어쓰기 방지 |
