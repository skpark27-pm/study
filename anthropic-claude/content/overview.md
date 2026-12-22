# Anthropic Claude Academy 종합 학습 가이드 (API · MCP · Claude Code · 4D Fluency)

> **Anthropic 공식 무료 교육 플랫폼 `academy.claude.com` 의 4대 핵심 트랙(AI Fluency 4D Framework · Building with the Claude API · Model Context Protocol · Claude Code in Action)** 과 최신 프로덕션 엔지니어링 스펙을 하나의 체계로 통합한 심층 교재 및 **2,000문항 고난도 무중복 CBT**입니다.

<figure class="textbook-figure">
  <img src="images/01_claude_api_mcp_architecture.svg" alt="Anthropic Claude Platform: 4D Fluency, Messages API & MCP Protocol" />
  <figcaption><strong>[그림 1]</strong> AI Fluency 4D 협업 프레임워크 · Claude Messages API(Tool Use · Structured Outputs · Prompt Caching · Extended Thinking) · MCP Host-Client-Server 3대 프리미티브 통합 아키텍처</figcaption>
</figure>

---

## 1. Anthropic Claude Academy 커리큘럼 & 학습 목표

Anthropic Claude Academy(`academy.claude.com`)는 단순한 "프롬프트 요령 모음"을 넘어, **개인·조직의 AI 협업 리터러시(4D Fluency)** 부터 **프로덕션 Claude API 아키텍처**, **개방형 표준 Model Context Protocol(MCP)**, 그리고 **에이전트 기반 소프트웨어 공학(Claude Code & Agent SDK)** 까지 엔드투엔드 Claude 엔지니어링 역량을 검증하는 커리큘럼입니다.

| 도메인 | Academy 대응 트랙 | 본 포털 비중 | 핵심 마스터리 역량 |
| :--- | :--- | :---: | :--- |
| **D1: AI Fluency 4D · 프롬프트** | *AI Fluency: Framework & Foundations* · *Prompt Engineering* · *Building Effective Agents* | **25% (500문항)** | **4D Framework**(Delegation · Description · Discernment · Diligence), 3대 협업 모드(Automation/Augmentation/Agency), XML 구조화, Multishot, CoT, 정량 Eval 파이프라인, 에이전트 워크플로우 패턴 |
| **D2: Claude API · Tool · Thinking** | *Building with the Claude API* | **25% (500문항)** | Stateless Messages API, SSE Streaming, Message Batches(50% 절감), **Tool Use 루프** & `tool_choice`, **Structured Outputs(`strict: true`)**, **Prompt Caching**(5m/1h TTL), **Extended Thinking** & `signature` 보존, Native Citations & PDF/Files API |
| **D3: Model Context Protocol (MCP)** | *Introduction to MCP* · *MCP: Advanced Topics* | **25% (500문항)** | **Host-Client-Server** 1:1 토폴로지, JSON-RPC 2.0 `initialize`, **`stdio` vs Streamable HTTP**, **Tools/Resources/Prompts**, **Roots · Sampling · Elicitation**, **OAuth 2.1 + PKCE**, Confused Deputy & Tool Poisoning 방어, **Code Execution with MCP** |
| **D4: Claude Code · Agentic Eng.** | *Claude Code in Action* · *Claude Agent SDK* | **25% (500문항)** | **`CLAUDE.md` 계층**, `/init` · `/compact` · `/clear` · Plan Mode, `Gather→Act→Verify` 루프, `.claude/settings.json` 권한, **`PreToolUse`(Exit 2) / `PostToolUse` / `Stop` Hooks**, **Subagents & Skills**, **Headless `claude -p`**, Git Worktrees, Agent SDK |

---

## 2. 4대 핵심 도메인 심층 로드맵

<figure class="textbook-figure">
  <img src="images/02_claude_code_agentic_loop.svg" alt="Claude Code & Agentic Engineering: CLAUDE.md, Loops, Hooks & CI/CD" />
  <figcaption><strong>[그림 2]</strong> Claude Code 메모리 계층(CLAUDE.md) · Gather→Act→Verify 에이전트 루프 · Subagents/Skills 컨텍스트 격리 · Deterministic Hooks & Headless CI/CD 아키텍처</figcaption>
</figure>

### Domain 1: AI Fluency 4D Framework & Prompt Engineering (25% · 500문항)
* **4D AI Fluency 체계**: 과업 분해 및 모드 선택(**Delegation**), Product·Process·Performance 3차원 명세(**Description**), 사실·논리·편향 비판적 검증(**Discernment**), 프라이버시·윤리·투명성·최종 책임 승인(**Diligence**).
* **프롬프트 아키텍처 정석**: `system` vs `messages` 역할 분리, Claude 특화 **XML 태그**(`<context>`, `<instructions>`, `<example>`) 경계 분리, **Multishot(3~5개)** 예시 설계, 장문 문서 상단 배치 + 질문 하단 배치(Long-Context Placement).
* **추론 및 환각 제어**: `<thinking>` 스크래치패드 vs Extended Thinking 선택, 원문 인용 선행 + **모름 허용(Abstention Permission)**, 정량 **Eval 파이프라인**(Code Grader + LLM-as-a-Judge) 및 **Prompt Chaining**.
* **에이전트 워크플로우 설계**: **Routing**, **Parallelization**(Sectioning/Voting), **Evaluator-Optimizer**, **Orchestrator-Workers**, 그리고 **Context Engineering**(최소 고신호 토큰 유지).

### Domain 2: Building with the Claude API (25% · 500문항)
* **Messages API & 비용/지연 최적화**: Stateless 턴 구조와 `stop_reason`(`end_turn`/`tool_use`/`max_tokens`/`pause_turn`) 분기, SSE Streaming(`messages.stream`), 비동기 **Message Batches API**(50% 할인), **Opus / Sonnet / Haiku** 모델 라우팅.
* **Tool Use & Structured Outputs**: `assistant: tool_use` → 로컬 실행 → `user: tool_result`(`tool_use_id` 일치) 규약, Parallel Tool Use, `tool_choice`(`auto`/`any`/`tool`/`none`), **`output_config.format`** & **`strict: true`** 문법 강제 디코딩, **Tool Search / Deferred Tool Loading**.
* **Prompt Caching & Token Economics**: `cache_control: {"type": "ephemeral"}` 접두사 캐싱, 고정 평가 순서(`tools → system → messages`), **5분 TTL(1.25x Write / 0.1x Read)** vs **1시간 TTL(2.0x Write / 0.1x Read)** 손익분기 계산, `messages.count_tokens` 사전 계측.
* **Extended Thinking & Multimodal**: `budget_tokens` / Adaptive Thinking, `max_tokens > budget_tokens` 제약, 도구 루프 중 **`thinking`/`redacted_thinking` 블록과 암호화 `signature` 보존**, **Native Citations API**, 네이티브 PDF 비전 및 **Files API**.

### Domain 3: Model Context Protocol (MCP) (25% · 500문항)
* **MCP 3계층 토폴로지 & 라이프사이클**: M×N 통합 문제를 N+M으로 해결하는 **Host · Client(1:1 세션) · Server**, JSON-RPC 2.0 `initialize` Capability Negotiation → `notifications/initialized`.
* **전송 계층(Transports)**: 로컬 서브프로세스용 **`stdio`**(`stdout`은 순수 JSON-RPC 전용, 로그는 반드시 `stderr`) vs 원격/서버리스용 **Streamable HTTP**(단일 `/mcp` 엔드포인트 + 선택적 SSE + `Mcp-Session-Id` + `Origin` 검증).
* **서버·클라이언트 프리미티브**: **Tools**(Model-Controlled) · **Resources**(Application-Controlled URI/구독) · **Prompts**(User-Controlled 슬래시 커맨드), **Tool Annotations**(`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`), **Roots** · **Sampling**(`sampling/createMessage`) · **Elicitation** · Cursor Pagination.
* **보안 & 차세대 패턴**: **OAuth 2.1 + PKCE + RFC 8707 Resource Indicators(`aud` 검증)**, **Confused Deputy** 및 **Tool Poisoning / Rug Pull** 방어, **Code Execution with MCP**(샌드박스 코드 조합으로 컨텍스트 98% 절감) & Skills over MCP.

### Domain 4: Claude Code in Action & Agentic Engineering (25% · 500문항)
* **메모리 & 컨텍스트 위생**: **`CLAUDE.md` 계층**(Enterprise / Project `./CLAUDE.md` / Local `./CLAUDE.local.md` / User `~/.claude/CLAUDE.md` / `@import`), `/init`, **`/compact` vs `/clear`**, 읽기 전용 **Plan Mode**.
* **에이전트 루프 & 도구/권한 모델**: **`Gather Context → Take Action → Verify Results`** 자가 수정 루프, 전용 도구(`Glob`/`Grep`/`Read`/`Edit`) 우선 원칙, `.claude/settings.json` **`deny > ask > allow`** 계층, **`.mcp.json`** 스코프(`local`/`project`/`user`) 및 `${ENV_VAR}` 시크릿 치환.
* **Hooks & Subagents / Skills**: **`PreToolUse`(Exit Code 2 결정론적 차단)** · **`PostToolUse`(자동 포맷/린트)** · **`Stop`(완료 검증 게이트 + `stop_hook_active`)**, **Custom Subagents**(`.claude/agents/*.md` 컨텍스트 격리), **Agent Skills**(`.claude/skills/*/SKILL.md` Progressive Disclosure).
* **자동화 & 프로덕션 SDK**: **Headless Mode(`claude -p --output-format json --allowedTools --max-turns`)**, GitHub Actions PR 리뷰/이슈 자동화, **Parallel Git Worktrees(`claude -w`)**, **Claude Agent SDK**(Python/TypeScript 임베디드 런타임).

---

## 3. Claude Academy 실전 마스터리 황금률 6원칙

1. **확률적 지시(`CLAUDE.md`/프롬프트)와 결정론적 통제(Hooks/`strict: true`)를 구분하라**: "절대 `.env`를 읽지 마라"거나 "반드시 JSON으로 답하라"는 문장만으로는 100% 보장이 안 됩니다. 출력 스키마 강제는 **`strict: true` / `output_config.format`**, 도구·파일 차단은 **`PreToolUse` Hook(Exit 2) 및 `permissions.deny`** 로 시스템 레벨에서 강제해야 합니다.
2. **컨텍스트 윈도우는 '고신호(High-Signal)' 예산으로 관리하라**: 무분별한 로그 덤프·수백 개 도구 정의 나열은 Context Rot을 유발합니다. **Subagent 격리**, **Tool Search(`defer_loading`)**, **Skills(Progressive Disclosure)**, **`/compact` & `/clear`**, **Code Execution with MCP** 로 컨텍스트 밀도를 극대화하세요.
3. **Prompt Caching 접두사 순서를 절대 깨지 마라**: 캐시 평가는 **`tools → system → messages`** 순서로 진행됩니다. 정적인 도구 스키마와 시스템 지시, 대용량 문서를 상단에 두고 매 턴 변하는 타임스탬프·사용자 질문·대화 이력은 하단에 배치해야 90% 캐시 읽기 할인(0.1x)이 유지됩니다.
4. **MCP 프리미티브는 '제어 주체(Who Controls It)'로 설계하라**: 모델이 자율적으로 실행·변경할 액션은 **Tools**, 앱/사용자가 첨부해 읽는 URI 데이터는 **Resources**, 사용자가 명시적으로 호출하는 팀 워크플로우는 **Prompts**, 클라이언트 경로 제한은 **Roots**, 서버의 역방향 LLM 요청은 **Sampling** 입니다.
5. **`stdio` MCP 서버에서는 `stdout`을 절대 오염시키지 마라**: Python의 `print()`나 JS의 `console.log()`가 `stdout`으로 나가면 JSON-RPC 2.0 파싱이 즉시 붕괴합니다. 모든 로그는 **`stderr`** 또는 파일/MCP 로깅 알림으로만 출력하세요.
6. **Human-in-the-Loop(4D Discernment & Diligence)를 최종 안전장치로 유지하라**: Tool Annotations(`readOnlyHint`), MCP Sampling, CI/CD 자동 PR 패치 모두 모델 또는 외부 서버의 잠재적 인젝션/실수 가능성을 전제로 **최소 권한 · 인간 검토 · 명시적 승인 게이트**를 설계해야 합니다.

---

## 4. Anthropic 공식 무료 학습 리소스 & 원전 문서

| 영역 | 공식 플랫폼 및 문서 링크 | 핵심 학습 포인트 |
| :--- | :--- | :--- |
| **Claude Academy (무료 공식 코스)** | [Anthropic Academy (academy.claude.com) ↗](https://academy.claude.com) | AI Fluency 4D · Building with Claude API · MCP · Claude Code in Action 무료 수료증 과정 |
| **Claude API & Prompt Engineering** | [Anthropic Developer Docs ↗](https://docs.anthropic.com) | Messages API · Tool Use · Structured Outputs · Prompt Caching · Extended Thinking · Eval |
| **Model Context Protocol (MCP)** | [MCP Official Specification (modelcontextprotocol.io) ↗](https://modelcontextprotocol.io) | Host-Client-Server · `stdio` / Streamable HTTP · Tools/Resources/Prompts · OAuth 2.1 |
| **Claude Code & Agent SDK** | [Claude Code Official Docs ↗](https://code.claude.com/docs) | `CLAUDE.md` · Hooks · Subagents · Skills · Headless `claude -p` · GitHub Actions · Agent SDK |
| **Anthropic Engineering Blog** | [Anthropic Engineering Research ↗](https://www.anthropic.com/engineering) | *Building Effective Agents* · *Effective Context Engineering* · *Code Execution with MCP* |
