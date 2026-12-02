# Domain 1: 워크플로우 작성, 트리거, 매트릭스 및 동시성 (25%)

## 실전 최다 함정 비교

| 비교 항목 | 안전/권장 패턴 | 위험/주의 함정 |
| :--- | :--- | :--- |
| **포크 PR 트리거** | `pull_request` (읽기 전용 토큰, 시크릿 비노출) | `pull_request_target` + PR 코드 체크아웃 (**Pwn Request** RCE) |
| **동시성 제어** | PR CI: `cancel-in-progress: true` / Prod 배포: `false` | Terraform Apply에 `true` 설정 시 State 손상 |
| **매트릭스 전략** | `fail-fast: false`로 모든 OS 실패 원인 수집 | 기본값 `true`는 1개 실패 시 나머지 Job 즉시 취소 |
