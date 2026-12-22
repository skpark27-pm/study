# Domain 4: Claude Code in Action & Agentic Engineering (25%)

> **핵심 목표**: Anthropic Academy의 실전 개발자 과정인 *Claude Code in Action* 과 **Claude Agent SDK** 기반 에이전트 엔지니어링을 마스터합니다. **`CLAUDE.md` 메모리 계층 & `/init` · `/compact` · `/clear` · Plan Mode**, 핵심 **`Gather → Act → Verify`** 에이전트 루프, **`.claude/settings.json` 권한 모델 & `.mcp.json`**, 100% 결정론적 제어를 보장하는 **Hooks (`PreToolUse` Exit 2 · `PostToolUse` · `Stop`)**, 컨텍스트 격리를 위한 **Custom Subagents & Agent Skills**, 그리고 **Headless Mode (`claude -p`) · GitHub Actions CI/CD · Git Worktrees · Claude Agent SDK** 까지 완벽히 정복합니다.

---

## 1. `CLAUDE.md` 메모리 계층 & 컨텍스트 위생 (Context Hygiene)

Claude Code는 매 세션이 새 컨텍스트 윈도우로 시작하므로, 프로젝트의 아키텍처 불변 규칙·테스트 명령·금지 패턴을 세션 간 영구 전달하는 핵심 메커니즘이 바로 **`CLAUDE.md` 계층 구조** 입니다.

### 1.1 `CLAUDE.md` 4단계 계층과 로딩 규칙

| 계층 (범위) | 파일 경로 | Git 공유 여부 | 로딩 시점 및 실무 용도 |
| :--- | :--- | :---: | :--- |
| **1. Enterprise / Managed** | OS 관리 경로(`/Library/Application Support/ClaudeCode/CLAUDE.md` 등) | IT/보안 배포 | 전사 보안 규정, 금지 도구, 컴플라이언스 정책 |
| **2. Project (팀 공유)** | `./CLAUDE.md` 또는 `./.claude/CLAUDE.md` | ✅ Git 커밋 | 프로젝트 아키텍처, 빌드/테스트/린트 명령, PR 규약 |
| **3. Project Local (개인)** | `./CLAUDE.local.md` *(자동 `.gitignore` 권장)* | ❌ 개인 전용 | 로컬 테스트 DB URL, 개인 샌드박스 환경 오버라이드 |
| **4. User (전역 개인)** | `~/.claude/CLAUDE.md` | ❌ 개인 전용 | 모든 프로젝트에 적용할 개인 선호 코딩 스타일/응답 언어 |

* **하위 디렉토리 지연 로딩(On-Demand)**: 모노레포에서 `packages/billing/CLAUDE.md`처럼 서브 디렉토리에 배치된 파일은 시작 시 한꺼번에 읽히지 않고, Claude가 실제로 `packages/billing/` 내부 파일을 읽거나 수정할 때 컨텍스트에 자동 로드됩니다.
* **`@path/to/file` 모듈화 임포트**: `CLAUDE.md` 내부에서 `@docs/api-conventions.md` 처럼 `@` 구문을 사용하면 참조 문서를 깔끔하게 모듈화해 불러올 수 있습니다. (단, 순환/과도한 임포트로 인한 토큰 낭비 주의)

### 1.2 `/init` · 고신호(High-Signal) 작성법 · `/compact` vs `/clear`

```markdown
# CLAUDE.md (모범 고신호 예시 — 150~200줄 이내 유지)

## Build & Verification Commands
- Unit tests (single file): `pytest tests/unit/test_billing.py -q`
- Full typecheck + lint: `ruff check src && mypy src`
- Never mark a task done until both `pytest` and `ruff` pass.

## Architecture Invariants
- All external API calls MUST go through `src/clients/http_pool.py` (do not instantiate raw `httpx.Client` in handlers).
- Database migrations require `alembic revision --autogenerate`; NEVER edit existing applied migration files.

## Common Pitfalls
- `PORT` 5432 is used by local Postgres; integration tests bind `5433`.
```

* **`/init` 활용**: 새 프로젝트에 들어가 `/init`을 실행하면 Claude Code가 `package.json`, `pyproject.toml`, `Makefile` 등을 분석해 `CLAUDE.md` 초안을 자동 생성합니다. 이후 불필요한 디렉토리 설명(Claude가 `Glob`으로 금방 알 수 있는 내용)은 지우고 **반드시 지켜야 할 명령과 함정** 만 남깁니다.
* **컨텍스트 위생 3대 명령**:
  1. **`/compact [보존 초점]`**: 같은 기능을 계속 구현하는 중 컨텍스트가 70~80% 찼을 때 사용합니다. 예: `/compact 수정된 인증 미들웨어 파일 목록과 실패한 테스트 에러만 유지해줘`.
  2. **`/clear`**: 한 티켓/PR을 끝내고 **완전히 다른 작업으로 넘어갈 때** 사용합니다. 이전 디버깅 로그와 실패 시도가 남아 현재 작업을 오염(Context Contamination)시키는 것을 100% 차단합니다.
  3. **Plan Mode (`Shift+Tab` 순환 또는 `--permission-mode plan`)**: 5개 이상 파일을 건드리는 대규모 리팩토링 전에 **읽기 전용 탐색·설계 합의** 를 먼저 완료한 뒤 코드 편집으로 전환합니다.

---

## 2. Claude Code 에이전트 루프 · 내장 도구 & 권한·MCP 설정

### 2.1 `Gather → Act → Verify` 3단계 에이전트 루프

Claude Code는 단순 자동완성이 아니라 터미널과 코드베이스 위에서 스스로 루프를 도는 에이전트입니다.
1. **Gather Context**: `Glob`(파일 패턴 탐색), `Grep`(ripgrep 기반 정규식 검색), `Read`(파일 내용 읽기), MCP 도구를 호출해 오류 원인과 관련 심볼을 수집합니다.
2. **Take Action**: `Edit`(정밀 diff 치환), `Write`(신규 파일 생성), `Bash`(빌드/마이그레이션/Git 명령)로 변경을 적용합니다.
3. **Verify Results**: `Bash`로 테스트 스위트, 타입체커, 린터를 실행하거나 브라우저 MCP로 UI를 확인합니다. **테스트가 실패하면 실패 출력을 다시 Gather 단계 입력으로 삼아 통과할 때까지 자가 수정(Self-Correction)** 합니다.

> **🎯 실전/시험 함정**: 내장 전용 도구(`Glob`, `Grep`, `Read`, `Edit`) 대신 `Bash`로 `cat`, `find`, `sed`를 남용하게 두면 파일 덮어쓰기 사고가 나기 쉽고 `.claude/settings.json`의 세밀한 도구/경로 권한 제어가 우회될 수 있습니다. 부분 수정에는 항상 **`Edit`** 을, 탐색에는 **`Glob`/`Grep`** 을 우선합니다.

### 2.2 `.claude/settings.json` 권한 계층 (`deny > ask > allow`)

```json
{
  "permissions": {
    "allow": [
      "Bash(npm test:*)",
      "Bash(npm run lint:*)",
      "Bash(git status)",
      "Bash(git diff:*)"
    ],
    "ask": [
      "Bash(git commit:*)",
      "Bash(git push:*)"
    ],
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)",
      "Bash(rm -rf:*)",
      "Bash(curl:*)"
    ]
  }
}
```
* **평가 우선순위**: **`deny` → `ask` → `allow`** 순으로 평가됩니다. `deny`에 걸린 항목은 어떤 `allow` 규칙이나 모드보다 우선해 무조건 차단됩니다.
* **파일 분리**: 팀 표준 권한은 `./.claude/settings.json`에 커밋하고, 개인 실험용 허용 규칙은 `./.claude/settings.local.json`에 분리합니다.

### 2.3 `.mcp.json`과 `claude mcp add` 스코프

```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}"
      }
    },
    "sentry": {
      "type": "http",
      "url": "https://mcp.sentry.dev/mcp"
    }
  }
}
```
* **3대 등록 스코프**:
  * `local` *(기본값)*: 현재 프로젝트 경로의 `~/.claude.json` 내부에만 저장되는 개인용 설정.
  * `project`: 저장소 루트 **`.mcp.json`** 에 저장해 팀 전체와 Git 공유 (환경변수 `${VAR}` 치환으로 시크릿 노출 방지).
  * `user`: 모든 프로젝트에서 공통 사용 가능한 개인 전역 MCP 서버.

---

## 3. Hooks (결정론적 가드레일) · Subagents & Agent Skills

### 3.1 Hooks — 확률적 지시(`CLAUDE.md`)를 100% 강제력으로 보완

`CLAUDE.md`에 "절대 `.env` 파일을 건드리지 마라"고 적어도 LLM은 확률적 시스템이므로 긴 대화 끝에 실수할 수 있습니다. **Hooks** 는 에이전트 라이프사이클의 특정 지점에 OS 쉘 명령/HTTP/LLM 검증을 결합해 **100% 결정론적 통제** 를 구현합니다.

| Hook 이벤트 | 실행 시점 | 핵심 활용 사례 | Exit Code `2` 효과 |
| :--- | :--- | :--- | :--- |
| **`PreToolUse`** | 도구(`Edit`, `Write`, `Bash` 등) 실행 **직전** | 보호 파일(`.env`, `prod.tf`) 수정 차단, `rm -rf`/`git push --force` 차단 | **도구 실행 차단** + `stderr` 메시지를 Claude에게 피드백 |
| **`PostToolUse`** | 도구 실행 **직후** | 파일 편집 후 `prettier`/`ruff format` 자동 실행, 경량 타입체크 | `stderr`를 Claude에게 전달해 즉시 수정 유도 |
| **`UserPromptSubmit`** | 사용자가 프롬프트 전송 시 | 민감 키워드 검증, 동적 프로젝트 컨텍스트 자동 주입 | 프롬프트 제출 거부 |
| **`Stop`** | Claude가 최종 응답을 종료하려 할 때 | 전체 테스트/빌드 통과 검증 후 미통과 시 종료 차단(`stop_hook_active` 확인 필수!) | **종료 취소** + Claude가 실패 테스트 계속 수정 |
| **`Notification`** | Claude가 사용자 입력/승인 대기 시 | macOS 알림 / Slack 웹훅 전송 | (알림 전용) |

```json
// .claude/settings.json 내 Hooks 실전 설정
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/protect_sensitive.sh"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "jq -r '.tool_input.file_path // empty' | xargs -I{} npx prettier --write \"{}\" 2>/dev/null || true"
          }
        ]
      }
    ]
  }
}
```

```bash
#!/usr/bin/env bash
# .claude/hooks/protect_sensitive.sh — Exit Code 2 결정론적 차단 스크립트
set -euo pipefail
INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // ""')

if [[ "$FILE_PATH" == *".env"* || "$FILE_PATH" == *"prod.tfvars"* ]]; then
  echo "BLOCKED: 보안 정책상 '$FILE_PATH' 파일은 수정할 수 없습니다. .env.example을 대신 안내하세요." >&2
  exit 2
fi
exit 0
```

### 3.2 Custom Subagents (`.claude/agents/*.md`) — 컨텍스트 격리 & 최소 권한

대규모 코드 검색, 1만 줄 테스트 로그 분석, 보안 감사를 메인 세션에서 직접 실행하면 컨텍스트 창이 순식간에 쓰레기 로그로 가득 찹니다. **Subagent** 는 **독립된 컨텍스트 윈도우, 전용 시스템 프롬프트, 제한된 도구 목록, 별도 모델 티어** 로 작업을 처리하고 핵심 요약만 메인 에이전트에게 돌려줍니다.

```markdown
---
name: security-auditor
description: PR 변경사항이나 신규 API 엔드포인트의 보안 취약점(SQLi, XSS, 시크릿 노출, 권한 누락)을 읽기 전용으로 감사할 때 사용합니다.
tools: Read, Grep, Glob
disallowedTools: Edit, Write, Bash
model: sonnet
---
당신은 시니어 애플리케이션 보안 엔지니어입니다.
코드를 절대 수정하지 말고(Read-Only), 발견한 취약점의 파일 경로·라인·심각도·수정 권고안만 간결한 마크다운 표로 보고하세요.
```

### 3.3 Agent Skills (`.claude/skills/*/SKILL.md`) — Progressive Disclosure

* `CLAUDE.md`는 매 턴 무조건 컨텍스트에 올라갑니다. 반면 **Agent Skills**(`.claude/skills/db-migration/SKILL.md`)는 평상시 짧은 `name`과 `description`만 로드되었다가, 사용자가 DB 마이그레이션 작업을 요청하는 순간에만 전체 절차와 보조 스크립트를 **점진적 공개(Progressive Disclosure)** 방식으로 로드합니다.
* **선택 기준**: 항상 지켜야 할 전역 명령/불변식 → `CLAUDE.md` | 특정 작업 시에만 필요한 상세 플레이북/스크립트 → `Skills` | 컨텍스트 격리와 도구 제한이 필요한 독립 작업자 → `Subagents`.

---

## 4. Headless CI/CD · Git Worktrees & Claude Agent SDK

### 4.1 Headless Mode (`claude -p`) 자동화 플래그

대화형 TUI 없이 CI 러너나 쉘 파이프라인에서 Claude Code를 프로그래밍 방식으로 실행하려면 `-p`(`--print`) 플래그를 사용합니다.

```bash
# 파이프 입력 + 허용 도구 화이트리스트 + 턴/예산 상한 + 구조화 JSON 출력
git diff origin/main...HEAD | claude -p \
  "이 PR diff에서 N+1 쿼리, 누락된 에러 처리, 시크릿 노출 위험을 점검해 JSON으로 보고하라." \
  --allowedTools "Read,Grep,Glob" \
  --max-turns 5 \
  --max-budget-usd 1.50 \
  --output-format json \
  --json-schema '{"type":"object","properties":{"risk":{"type":"string","enum":["LOW","MEDIUM","HIGH"]},"findings":{"type":"array","items":{"type":"string"}}},"required":["risk","findings"]}'
```

* **핵심 안전 플래그**:
  * `--allowedTools`: 무인 환경에서 허용할 도구 화이트리스트(`Bash(npm test:*)` 등 접두사 패턴 지원).
  * `--max-turns` & `--max-budget-usd`: 무한 루프나 예상치 못한 과금을 물리적으로 차단하는 필수 안전장치.
  * `--output-format json` / `stream-json`: CI 스크립트에서 `jq`로 `.result`, `.session_id`, `.total_cost_usd`를 안정적으로 파싱.
  * `--resume <session_id>`: 이전 headless 실행 세션을 이어받아 후속 작업 수행.

### 4.2 GitHub Actions CI/CD 통합 패턴

```yaml
# .github/workflows/claude-pr-review.yml
name: Claude Automated PR Review
on:
  pull_request:
    types: [opened, synchronize]

jobs:
  review:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      pull-requests: write
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          prompt: "변경된 파일의 회귀 버그, 누락된 엣지케이스 테스트, 보안 취약점을 리뷰하고 핵심만 코멘트하라."
          claude_args: "--max-turns 8 --allowedTools Read,Grep,Glob,Bash(pytest:*)"
```
* **보안 모범 사례**: Fork PR 트리거 시 `secrets.ANTHROPIC_API_KEY` 노출을 막기 위해 권한 모델을 엄격히 분리하고, 에이전트가 생성한 수정 커밋은 반드시 **인간 리뷰어 승인 후 머지(No Auto-Merge to `main`)** 하도록 구성합니다.

### 4.3 Parallel Git Worktrees (`claude -w`)

단일 작업 디렉토리에서 Claude 세션 2개를 동시에 실행하면 한쪽이 체크아웃·수정하는 동안 다른 쪽의 파일 상태와 테스트가 깨집니다.
* `claude -w feature-oauth` (또는 `git worktree add ../repo-oauth -b feat/oauth`)를 사용하면 동일한 `.git` 객체 저장소를 공유하면서도 **완전히 격리된 작업 디렉토리와 브랜치** 를 갖게 되어, 2~4개의 Claude Code 에이전트가 독립적으로 코드를 고치고 테스트를 돌리는 병렬 개발이 가능합니다.

### 4.4 Claude Agent SDK (Python / TypeScript 임베디드 에이전트)

자체 백엔드 서비스(예: 24/7 온콜 장애 자동 트리아지 봇, 고객사 데이터 분석 에이전트) 안에 Claude Code의 검증된 에이전트 루프를 직접 내장하려면 **Claude Agent SDK** 를 사용합니다.

```python
# agent_sdk_sre.py — Claude Agent SDK (Python) 프로덕션 에이전트 예시
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions

async def investigate_incident(alert_summary: str):
    options = ClaudeAgentOptions(
        allowed_tools=["Read", "Grep", "Glob", "Bash"],
        permission_mode="acceptEdits",
        max_turns=12,
        system_prompt="당신은 읽기 전용 SRE 조사 에이전트입니다. 로그와 코드를 대조해 근본 원인을 요약하세요.",
    )
    async for message in query(prompt=f"다음 알림의 근본 원인을 조사하라:\n{alert_summary}", options=options):
        if hasattr(message, "result"):
            print("=== 조사 완료 ===")
            print(message.result)

asyncio.run(investigate_incident("CheckoutService 502 spike at 14:20 KST"))
```

| 선택 기준 | Raw Messages API (`anthropic`) | Headless CLI (`claude -p`) | Claude Agent SDK (`claude_agent_sdk`) |
| :--- | :--- | :--- | :--- |
| **적합 용도** | 단일 요약/분류, 커스텀 경량 챗봇, 100% 자체 루프 제어 | GitHub Actions, 쉘 스크립트, cron 배치 자동화 | 파일·쉘·MCP·서브에이전트 루프가 필요한 **상용 서비스 내장 에이전트** |
| **제공 기능** | 기본 모델 호출 + Tool Use + Caching + Thinking | 터미널 명령 한 줄로 에이전트 실행 | 스트리밍 메시지 객체, `canUseTool` 프로그래밍 콜백, In-process MCP, 세션 `resume` |


---

## 5. 심층 실전 랩: `Stop` Hook 무한루프 방지 & 멀티 에이전트 Worktree 워크플로우

### 5.1 안전한 `Stop` Quality Gate Hook 구현 (무한 루프 차단)

`Stop` Hook은 Claude가 답변을 끝내려 할 때 테스트나 타입체크가 통과했는지 강제 검증하는 최후의 품질 관문입니다. 하지만 실패 시 무조건 `exit 2`로 막으면 해결 불가능한 외부 장애 상황에서 무한 재시도 루프에 빠지므로 **`stop_hook_active` 플래그와 재시도 가드** 를 반드시 구현해야 합니다.

```bash
#!/usr/bin/env bash
# .claude/hooks/verify_before_stop.sh
set -euo pipefail

PAYLOAD=$(cat)
STOP_ACTIVE=$(echo "$PAYLOAD" | jq -r '.stop_hook_active // false')

# 이미 Stop Hook에 의해 재작업 루프를 1회 이상 돈 상태라면 무한 루프 방지를 위해 통과(또는 별도 카운터 제한)
if [[ "$STOP_ACTIVE" == "true" ]]; then
  echo "[StopHook] 재시도 후에도 미통과 항목이 남아 있어 인간 검토를 위해 종료를 허용합니다." >&2
  exit 0
fi

# 변경된 파일이 없다면 테스트 생략
if git diff --quiet && git diff --cached --quiet; then
  exit 0
fi

# 빠른 단위 테스트 및 린트 검증
if ! pytest tests/unit -q >&2; then
  echo "BLOCKED: 단위 테스트가 실패했습니다. 실패 원인을 수정한 뒤 다시 완료하세요." >&2
  exit 2
fi

exit 0
```

### 5.2 Claude Code 확장 기능 결정 매트릭스 (`CLAUDE.md` vs `Skills` vs `Subagents` vs `Hooks` vs `MCP`)

| 확장 메커니즘 | 언제 쓰이는가? | 제어 성격 | 컨텍스트 비용 | 대표 활용 예시 |
| :--- | :--- | :--- | :--- | :--- |
| **`CLAUDE.md`** | **매 세션/매 턴 항상** 적용되어야 하는 핵심 규칙 | 확률적 (지시) | 상시 로드 (200줄 이내 권장) | 빌드/테스트 명령, 금지 패턴, 아키텍처 불변식 |
| **Agent Skills (`SKILL.md`)** | **특정 도메인 과업 감지 시에만** 온디맨드 로드 | 확률적 + 스크립트 동반 | 평소 메타데이터만, 필요 시 전체 로드 | DB 마이그레이션 절차, 사내 배포 체크리스트 |
| **Subagents (`.claude/agents`)** | **대규모 탐색/감사/테스트** 를 격리 실행 | 격리 컨텍스트 + 최소 도구 | 메인 컨텍스트 오염 0 (요약만 반환) | 읽기 전용 보안 감사, 로그 대량 분석, 리서치 |
| **Hooks (`PreToolUse`/`Stop`)** | **예외 없이 100% 강제** 해야 하는 보안·포맷·검증 | **100% 결정론적** (OS/스크립트) | 컨텍스트 0 (차단 시만 `stderr` 전달) | `.env` 수정 Exit 2 차단, `prettier` 자동 포맷 |
| **MCP (`.mcp.json`)** | **외부 시스템·API·DB·이슈 트래커** 연결 | 프로토콜 표준 (Tools/Resources) | 연결 도구 수에 비례 (Tool Search/Code로 절감) | GitHub, Sentry, Postgres, Slack 연동 |

### 5.3 Parallel Git Worktrees 실전 운영 패턴

```bash
# 1) 기능 A와 핫픽스 B를 서로 다른 격리 워크트리에서 동시 실행
claude -w feat-oauth-pkce "OAuth 2.1 PKCE 검증 미들웨어를 구현하고 단위 테스트를 통과시켜라"
# (다른 터미널 탭에서)
claude -w hotfix-cache-ttl "Prompt Caching 1시간 TTL 파싱 버그를 수정하고 회귀 테스트를 추가하라"

# 2) 작업 완료 후 각 워크트리 브랜치 PR 머지 및 워크트리 정리
git worktree list
git worktree remove .claude/worktrees/hotfix-cache-ttl
```

---

## 6. Domain 4 고빈도 실전/시험 오답 패턴 6선

1. **"민감 파일(`.env`) 수정을 절대 막기 위해 `./CLAUDE.md` 상단에 굵은 글씨로 경고 문구만 추가한다" → ❌ 오답**: `CLAUDE.md`는 확률적 지시입니다. 100% 결정론적 차단은 **`.claude/settings.json`의 `permissions.deny`** 와 **`PreToolUse` Hook(Exit Code 2)** 으로 구현해야 합니다.
2. **"작업 A(인증 수정)를 끝낸 뒤 컨텍스트를 아끼기 위해 `/compact`를 치고 곧바로 무관한 작업 B(결제 UI)를 시작한다" → ❌ 오답**: 완전히 다른 작업으로 전환할 때는 이전 작업의 파일·오류 맥락이 남아 오염시키는 것을 막기 위해 **`/clear`** 를 써야 합니다. (`/compact`는 *같은 작업* 을 계속 이어갈 때 사용)
3. **"방대한 1만 줄 테스트 로그와 50개 파일 스캔을 메인 세션에서 실행해 모든 내용을 기억하게 한다" → ❌ 오답**: 대량 탐색과 로그 분석은 **Custom Subagent** 에 위임해 독립 컨텍스트에서 소화하고 요약만 메인 세션으로 받아야 메인 추론 품질이 유지됩니다.
4. **"CI/CD Headless 실행(`claude -p`) 시 속도를 위해 `--allowedTools`와 `--max-turns`를 생략한다" → ❌ 오답**: 비대화형 환경에서는 사용자가 승인 팝업을 누를 수 없으므로 허용 도구 화이트리스트와 `--max-turns`/`--max-budget-usd` 상한이 필수입니다.
5. **"팀 공유 `.mcp.json` 파일에 개발자의 개인 GitHub PAT 토큰 문자열을 직접 적어서 커밋한다" → ❌ 오답**: 공유 `.mcp.json`에는 반드시 **`${GITHUB_TOKEN}` 환경변수 치환** 을 사용하거나 개인 토큰 서버를 `local`/`user` 스코프로 격리해야 합니다.
6. **"간단한 단문 번역 API를 호출하면서 파일시스템·쉘 런타임이 포함된 Claude Agent SDK를 띄운다" → ❌ 오답**: 단일 추론이나 경량 챗봇은 **Raw Messages API** 가 훨씬 빠르고 가벼우며, Claude Agent SDK는 자율적 파일/쉘/MCP 에이전트 루프가 필요할 때 선택합니다.


---

## 7. 심층 아키텍처 랩: Claude Agent SDK (TypeScript) & 엔터프라이즈 배포 가드레일

프로덕션 웹 서비스나 내부 자동화 플랫폼 안에 Claude Code 엔진을 내장할 때는 **TypeScript / Python Claude Agent SDK** 의 `canUseTool` 콜백과 `permissionMode`, 그리고 **In-Process MCP 서버** 결합 패턴이 핵심입니다.

### 7.1 TypeScript Claude Agent SDK (`canUseTool` + `mcpServers` + `maxBudgetUsd`)

```typescript
// src/agents/prSecurityReviewer.ts
import { query } from "@anthropic-ai/claude-agent-sdk";

export async function runAutomatedSecurityAudit(repoPath: string, prBranch: string) {
  const result = query({
    prompt: `브랜치 '${prBranch}'의 변경사항을 origin/main과 비교해 OWASP Top 10 취약점과 시크릿 하드코딩 여부를 감사하라.`,
    options: {
      cwd: repoPath,
      model: "claude-sonnet-4-20250514",
      // 1) 읽기 전용 도구만 허용해 코드 임의 변경 원천 차단
      allowedTools: ["Read", "Grep", "Glob", "Bash"],
      maxTurns: 15,
      maxBudgetUsd: 2.0,
      // 2) 프로그래밍 방식 동적 권한 게이트(canUseTool)
      canUseTool: async (toolName, input) => {
        if (toolName === "Bash") {
          const cmd = String((input as { command?: string }).command ?? "");
          // 오직 git diff / git log / pytest 읽기·검증 명령만 허용
          if (!/^(git (diff|log|status|show)|pytest)\b/.test(cmd.trim())) {
            return {
              behavior: "deny",
              message: `보안 감사 에이전트는 허용되지 않은 쉘 명령('${cmd}')을 실행할 수 없습니다.`,
            };
          }
        }
        return { behavior: "allow", updatedInput: input };
      },
    },
  });

  for await (const msg of result) {
    if (msg.type === "result") {
      console.log("Audit Status:", msg.subtype, "Cost USD:", msg.total_cost_usd);
      return msg;
    }
  }
}
```

### 7.2 엔터프라이즈 Claude Code 팀 온보딩 & 보안 거버넌스 체크리스트

| 계층 | 팀 표준 구현 항목 | 검증 기준 |
| :--- | :--- | :--- |
| **1. 메모리 & 컨텍스트** | 루트 `./CLAUDE.md` 200줄 이내 유지 + 모노레포 하위 패키지별 `CLAUDE.md` 지연 로드 + `./CLAUDE.local.md` `.gitignore` 등록 | 에이전트가 매 세션 빌드/테스트 명령을 오차 없이 첫 시도에 실행하는가? |
| **2. 권한 & 샌드박싱** | `.claude/settings.json`에 `.env`, `secrets/**`, `rm -rf`, `git push --force`를 `deny`로 고정하고 안전한 테스트 명령만 `allow` | `deny` 규칙이 `allow`보다 항상 우선해 시크릿 파일 읽기를 차단하는가? |
| **3. 결정론적 Hooks** | `PreToolUse` Hook(Exit Code 2)으로 보호 파일·금지 패턴 차단 + `PostToolUse` 자동 포맷 + `Stop` Hook(`stop_hook_active` 포함) 테스트 게이트 | 모델이 실수로 보호 파일을 수정하려 할 때 OS 수준에서 100% 차단되는가? |
| **4. 격리 & 확장성** | 대규모 탐색/감사는 `.claude/agents/*.md` Subagent로 격리하고, 절차 플레이북은 `.claude/skills/*/SKILL.md`로 분리 | 메인 컨텍스트가 1만 줄 테스트 로그로 오염되지 않고 70% 이하로 유지되는가? |
| **5. CI/CD & SDK 통제** | `claude -p` 및 GitHub Actions에서 `--allowedTools`, `--max-turns`, `--max-budget-usd` 필수 지정 및 인간 PR 리뷰 후 머지 | Fork PR 시크릿 유출 없이 비용 상한 내에서 자동 리뷰/트리아지가 동작하는가? |


### 7.3 Claude Code 핵심 운영 커맨드 & 디버깅 치트시트

| 커맨드 / 플래그 | 동작 및 실무 활용 시점 | 주의할 점 |
| :--- | :--- | :--- |
| **`/context` & `/cost`** | 현재 컨텍스트 윈도우 점유율(시스템·`CLAUDE.md`·MCP·대화 비중)과 세션 누적 토큰 비용을 즉시 점검 | 컨텍스트가 70%를 넘기면 `/compact` 또는 작업 전환 시 `/clear` 실행 |
| **`/mcp` & `/hooks` & `/agents`** | 연결된 MCP 서버 상태, 등록된 Hook 목록, 사용 가능한 Custom Subagents를 대화 중 실시간 진단 | `stdio` 서버 실패 시 `stderr` 로그와 `${ENV_VAR}` 설정 여부 우선 확인 |
| **`claude --continue` (`-c`) / `--resume` (`-r`)** | 가장 최근 세션 또는 특정 `session_id`의 대화 이력을 복원해 중단된 작업을 이어서 수행 | 완전히 새로운 이슈로 전환할 때는 `--resume` 대신 클린 세션 사용 |
| **`claude mcp add --transport http <name> <url>`** | 원격 Streamable HTTP MCP 서버를 CLI 한 줄로 등록 (`--scope project` 시 `.mcp.json` 기록) | OAuth 인증 필요 시 최초 연결에서 브라우저 PKCE 인증 흐름 완료 |
| **`--verbose` & `claude --debug`** | Hook 실행 입출력 JSON, 도구 호출 지연, Subagent 위임 로그를 상세 출력해 파이프라인 디버깅 | 프로덕션 CI 로그에 민감 환경변수가 찍히지 않도록 마스킹 확인 |
