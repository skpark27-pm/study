# 📖 GitHub Actions (GH-200) & GitOps 대백과 용어사전

### `pull_request_target` (Pwn Request 위험)
베이스 브랜치 컨텍스트로 쓰기 권한 `GITHUB_TOKEN`과 시크릿을 가진 채 실행되는 트리거. 외부 포크 PR 코드를 체크아웃해 실행하면 치명적 시크릿 탈취 사고가 발생합니다.

### Reusable Workflow (`workflow_call`)
Job 단위(`jobs.<id>.uses`)로 호출되는 중앙 관리형 재사용 워크플로우. 독립 러너, 다중 Job, `secrets: inherit`, Environment 승인 게이트를 지원합니다.

### OIDC (`id-token: write`)
정적 클라우드 시크릿 없이 GitHub OIDC 공급자가 발급한 단기 JWT의 `sub` 클레임을 검증해 AWS/Azure/GCP 임시 자격증명을 발급받는 키리스 인증 표준입니다.

### 40-Character Commit SHA Pinning
가변 버전 태그(`@v4`)가 공급망 공격으로 변조되는 위험을 막기 위해 서드파티 액션을 불변 40자 커밋 해시로 고정하는 보안 모범 사례입니다.

### Ephemeral Runner / ARC (Actions Runner Controller)
단일 Job 실행 직후 스스로 삭제되는 일회성 셀프 호스티드 러너로, Kubernetes ARC를 통해 자동 확장과 교차 오염 차단을 동시에 달성합니다.

### Pull-Based GitOps (Argo CD / Flux)
외부 CI에 클러스터 관리자 키를 주지 않고, 클러스터 내부 컨트롤러가 Git 선언 상태를 지속 감시(Pull)해 배포 및 드리프트 자가 치유를 수행하는 운영 패턴입니다.
