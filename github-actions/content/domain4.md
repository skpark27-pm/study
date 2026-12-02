# Domain 4: 엔터프라이즈 러너 및 Pull 기반 GitOps (25%)

![GitHub Actions + GitOps](images/02_gha_gitops_pull.svg)

- **Ephemeral Self-Hosted Runner (ARC)**: 매 Job마다 깨끗한 K8s Pod로 기동 후 즉시 파기해 교차 오염을 차단합니다. 퍼블릭 리포지토리에는 셀프 호스티드 러너를 절대 연결하지 않습니다.
- **Pull-Based GitOps**: GitHub Actions(CI)는 이미지 빌드·서명과 선언적 매니페스트 커밋까지만 담당하고, 클러스터 내부 **Argo CD / Flux** 가 Pull 방식으로 동기화 및 드리프트 자동 복구를 수행합니다.
