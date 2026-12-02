# Domain 3: OIDC 키리스 인증 및 공급망 보안 (25%)

1. **OIDC 키리스 인증**: `permissions: id-token: write` → GitHub JWT 발급 → 클라우드 IAM에서 `sub` 클레임(`repo:org/repo:environment:prod`) 검증 후 단기 토큰 발급.
2. **`GITHUB_TOKEN` 최소 권한**: `permissions:`에 하나라도 명시하면 나머지 미지정 스코프는 **자동 `none`** 으로 잠깁니다.
3. **40자 Commit SHA 핀닝**: `@v4` 같은 가변 태그 대신 `@<40-char-sha>`로 고정하고 Dependabot으로 자동 갱신 PR을 받습니다.
4. **Script Injection 방어**: `run:` 내부에 `${{ github.event.* }}`를 직접 쓰지 말고 반드시 `env:`를 경유해 `"$VAR"`로 참조합니다.
