# Domain 4: HCP Terraform, 워크스페이스 격리 및 Policy-as-Code (20%)

![HCP Terraform Governance](images/02_tf_modules_hcp.svg)

## CLI Workspace vs HCP Terraform Workspace
- **CLI Workspace**: 로컬/원격 State 파일명만 분리할 뿐 **동일 코드와 동일 자격증명**을 공유하므로 Prod/Dev 격리에 부적합합니다.
- **HCP Terraform Workspace (Enhanced Backend)**: 환경별 독립 State, RBAC, 변수, OIDC 동적 자격증명, VCS 자동 실행, **Sentinel/OPA Policy-as-Code** (Advisory / Soft-Mandatory / Hard-Mandatory)와 **Health Assessments(지속 드리프트 탐지)** 를 통합 제공합니다.
