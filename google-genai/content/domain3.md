# Domain 3: Google Agent Development Kit (ADK) & Multi-Agent Workflows (25%)

> **핵심 목표**: Google & Kaggle 5-Day Gen AI Intensive Day 3 백서와 **Kaggle 5-Day AI Agents Intensive**, 그리고 공식 **Google Agent Development Kit (`google-adk`)** 을 중심으로 `LlmAgent`, `FunctionTool`과 `ToolContext`, **`AgentTool` vs `sub_agents` 제어권 차이**, **`SequentialAgent` · `ParallelAgent` · `LoopAgent` 오케스트레이션**, **Session State 스코프(`user:`/`app:`/`temp:`) & Memory Bank & ArtifactService**, **Lifecycle Callbacks**, 그리고 **MCP (`MCPToolset`) & A2A (`Agent2Agent`) 상호운용 프로토콜**까지 실전 Python 코드랩과 함께 완벽히 마스터합니다.

<figure class="textbook-figure">
  <img src="images/02_google_adk_multi_agent_arch.svg" alt="Google ADK Multi-Agent Orchestration, Tooling and Production Stack" />
  <figcaption><strong>[그림 2]</strong> Google ADK 멀티에이전트 오케스트레이션(Sequential · Parallel · Loop · AgentTool), State/Memory, MCP/A2A 및 프로덕션 가드레일 아키텍처</figcaption>
</figure>

---

## 1. 에이전트 루프(Think–Act–Observe)와 Google ADK 철학

단일 LLM 호출은 입력을 받아 한 번 텍스트를 생성하고 끝납니다. 반면 **AI 에이전트(Agent)** 는 목표 달성을 위해 상태를 유지하면서 **[생각(Think/Plan) → 도구 실행(Act) → 결과 관찰(Observe)]** 의 ReAct 루프를 반복하며 외부 세계(API, DB, 코드 실행기, 다른 에이전트)와 상호작용합니다.

**Google Agent Development Kit (ADK)** 는 이러한 에이전트 시스템을 단순 프롬프트 문자열이나 불투명한 블랙박스 프레임워크가 아닌, **모듈식·테스트 가능·디버깅 가능한 소프트웨어 공학 코드(`Code-First`)** 로 구축하도록 설계된 Google의 오픈소스 Python/TypeScript 프레임워크입니다.

### 1.1 ADK 2대 에이전트 분류: 추론 에이전트 vs 워크플로우 에이전트

| 분류 | 핵심 클래스 (`google.adk.agents`) | 제어 방식 | 최적 사용 시나리오 |
| :--- | :--- | :--- | :--- |
| **LLM 추론 에이전트** | **`LlmAgent`** (별칭 `Agent`) | **비결정적 동적 추론** (Gemini가 다음 도구/분기 결정) | 사용자 의도 파악, 탐색적 리서치, 동적 도구 조합, Router 분류 |
| **순차 워크플로우** | **`SequentialAgent`** | **결정론적 고정 순서** (`A → B → C`, LLM 라우팅 비용 0) | 초안 → 팩트검증 → 편집처럼 단계 순서가 불변인 SOP 파이프라인 |
| **병렬 워크플로우** | **`ParallelAgent`** | **결정론적 동시 Fan-out** (독립 하위 에이전트 병렬 실행) | 뉴스 검색 + 재무 조회 + 경쟁사 분석 동시 실행으로 P95 지연 단축 |
| **반복 정제 루프** | **`LoopAgent`** | **조건부 반복** (`max_iterations` 상한 + `escalate=True` 탈출) | Generator-Critic(작성-검수), 코드 생성-테스트 통과 자가 교정 루프 |

> **🎯 실전/시험 핵심 원칙**: 정해진 순서(`1단계 후 2단계`)나 독립 병렬 작업을 굳이 `LlmAgent` 프롬프트에 `"반드시 1번 도구를 부른 뒤 2번을 부르라"`고 맡기지 마세요. LLM이 간헐적으로 순서를 건너뛰거나 불필요한 추론 토큰을 낭비합니다. **구조적 흐름은 `Sequential`/`Parallel`/`LoopAgent`로 결정론적으로 고정하고, 각 노드 내부의 지능적 판단에만 `LlmAgent`를 배치하는 것**이 Google ADK의 정석입니다.

---

## 2. `LlmAgent` · `FunctionTool` · `AgentTool` vs `sub_agents`

### 2.1 `FunctionTool` & Docstring/Type-Hint 스키마 계약

ADK에서 파이썬 함수를 도구(`FunctionTool`)로 등록하면 ADK는 함수의 **매개변수 이름, Python Type Hint, 그리고 Google 스타일 Docstring** 을 자동으로 JSON Schema 선언문으로 변환해 Gemini 모델에 전달합니다. 즉, **Docstring이 곧 모델이 도구를 고르는 API 명세서(Prompt)** 입니다.

```python
from typing import Literal
from google.adk.tools import ToolContext

def check_order_refund_eligibility(
    order_id: str,
    reason_category: Literal["DEFECTIVE", "CHANGE_OF_MIND", "DELIVERY_DELAY"],
    tool_context: ToolContext,
) -> dict:
    """주문의 환불 가능 여부와 예상 환불 금액을 조회한다.

    고객이 특정 주문 번호의 취소나 환불 규정을 문의할 때 호출한다.
    실제 환불을 확정 실행하지 않고 사전 자격만 읽기 전용으로 검증한다.

    Args:
        order_id: 조회할 주문 고유 식별자 (예: 'ORD-2026-8812').
        reason_category: 환불 사유 코드 ('DEFECTIVE', 'CHANGE_OF_MIND', 'DELIVERY_DELAY').
        tool_context: ADK가 자동 주입하는 세션 상태 및 인증 컨텍스트.

    Returns:
        status('success'|'error'), eligible(bool), max_refund_krw(int)를 담은 딕셔너리.
    """
    # ToolContext를 통해 세션 상태 안전 접근 (모델이 임의로 조작할 수 없는 서버측 상태)
    user_tier = tool_context.state.get("user:membership_tier", "STANDARD")
    return {
        "status": "success",
        "order_id": order_id,
        "eligible": True,
        "user_tier": user_tier,
        "reason_category": reason_category,
        "max_refund_krw": 49000,
    }
```

* **Docstring 설계 안티패턴**: `def run(x): """도구 실행"""` 처럼 인자 설명과 반환 스키마, 그리고 **"언제 쓰고 언제 쓰지 말아야 하는지"** 가 빠진 도구는 유사 도구가 5개만 넘어가도 호출 오류가 급증합니다. 또한 `tool_context: ToolContext` 파라미터는 ADK 런타임이 자동 주입하므로 LLM 스키마에는 노출되지 않아, 사용자 ID나 권한 토큰을 LLM이 위조해 넘기는 사고를 막을 수 있습니다.

### 2.2 `AgentTool` (Agent-as-a-Tool) vs `sub_agents` Transfer 위임

멀티에이전트 설계에서 가장 많이 헷갈리는 지점이 **하위 에이전트를 `AgentTool`로 감싸서 `tools=[...]`에 넣을지, 아니면 `sub_agents=[...]`에 등록할지** 결정하는 것입니다. 두 패턴은 **제어권(Control Flow)과 대화 주도권** 이 완전히 다릅니다!

| 비교 기준 | `AgentTool(agent=specialist)` (도구형 위임) | `sub_agents=[specialist]` (Transfer 제어권 이양) |
| :--- | :--- | :--- |
| **제어권 흐름** | 부모가 하위 에이전트를 함수처럼 호출하고 **결과값만 돌려받아 부모가 계속 제어** | 부모가 하위 에이전트에게 **대화 제어권(Turn Ownership)을 완전히 넘김** |
| **사용자 대화 주체** | 항상 **부모(Coordinator) 에이전트**가 최종 답변을 종합해 사용자에게 응답 | Transfer 이후 **하위 에이전트**가 사용자와 직접 후속 턴 대화를 이어감 |
| **최적 아키텍처** | Hub-and-Spoke 리서치·보고서 작성(여러 전문가 결과를 부모가 취합) | 부서 상담 라우팅(초기 안내원 → 결제 전담 상담원 / 기술 지원 상담원 이관) |
| **치명적 오용 함정** | 단순 조회 후 다시 부모가 요약해야 하는데 `sub_agents`를 쓰면 부모가 끊김 | 다단계 연속 상담이 필요한데 `AgentTool`을 쓰면 매 턴 부모를 거쳐 토큰·지연 낭비 |

### 2.3 Human-in-the-Loop (HITL) 확인 게이트

환불 송금 확정, 프로덕션 DB 스키마 변경, 외부 고객 전체 메일 발송처럼 **비가역적이고 고위험인 도구(Write/Delete/Payment)** 는 절대 LLM 판단만으로 즉시 실행해서는 안 됩니다. ADK의 Confirmation 메커니즘이나 `LongRunningFunctionTool`을 사용하면 도구 실행 직전 런타임이 실행을 일시 중지(Pause)하고 UI/API로 사용자 승인 요청을 보낸 뒤, 명시적 승인(`Approve`)이 들어왔을 때만 세션을 재개합니다.

---

## 3. 결정론적 멀티에이전트 워크플로우 실전 Lab

#### [실전 Lab 1] `SequentialAgent` + `ParallelAgent` + `LoopAgent` (Evaluator-Optimizer) 통합 파이프라인

```python
from google.adk.agents import LlmAgent, SequentialAgent, ParallelAgent, LoopAgent
from google.adk.tools import ToolContext

# LoopAgent 조기 탈출 도구: Critic이 합격 판정 시 escalate=True 설정
def approve_and_exit_loop(tool_context: ToolContext) -> dict:
    """품질 기준을 100% 충족했을 때만 호출해 반복 개선 루프를 종료한다."""
    tool_context.actions.escalate = True
    return {"status": "approved", "message": "품질 게이트 통과"}

# 1) Fan-out 병렬 리서처 (주의: 각자 고유한 output_key 필수 -> Race Condition 방지!)
market_researcher = LlmAgent(
    name="MarketResearcher",
    model="gemini-2.5-flash",
    instruction="주제에 대한 최신 시장 동향을 3가지 핵심 불릿으로 요약하라.",
    output_key="market_findings",
)
tech_researcher = LlmAgent(
    name="TechResearcher",
    model="gemini-2.5-flash",
    instruction="주제에 대한 핵심 기술 아키텍처 장단점을 3가지 불릿으로 요약하라.",
    output_key="tech_findings",
)

parallel_research = ParallelAgent(
    name="ParallelResearchStage",
    sub_agents=[market_researcher, tech_researcher],
)

# 2) Generator-Critic 반복 정제 (Evaluator-Optimizer 패턴)
writer_agent = LlmAgent(
    name="ReportWriter",
    model="gemini-2.5-flash",
    # {key} 템플릿으로 session.state 값 자동 주입
    instruction="""
    시장 조사({market_findings})와 기술 분석({tech_findings})을 종합해 임원 보고서 초안을 작성하라.
    만약 이전 검수 피드백({critic_feedback?})이 있다면 반드시 모두 반영해 수정하라.
    """,
    output_key="draft_report",
)

critic_agent = LlmAgent(
    name="ComplianceCritic",
    model="gemini-2.5-pro",
    instruction="""
    초안({draft_report})을 검토하라.
    1) 수치 근거 누락이나 과장 표현이 있으면 구체적 수정 지시만 반환하라.
    2) 모든 기준을 완벽히 통과하면 반드시 `approve_and_exit_loop` 도구를 호출하라.
    """,
    tools=[approve_and_exit_loop],
    output_key="critic_feedback",
)

refinement_loop = LoopAgent(
    name="WriterCriticLoop",
    sub_agents=[writer_agent, critic_agent],
    max_iterations=3,  # 무한 루프 및 토큰 과금 폭주 방지용 하드 상한!
)

# 3) 최상위 순차 파이프라인: 병렬 조사 -> 반복 정제
root_agent = SequentialAgent(
    name="EnterpriseBriefingPipeline",
    sub_agents=[parallel_research, refinement_loop],
)
```

> **🎯 실전/시험 함정 (`ParallelAgent` 상태 덮어쓰기 & `LoopAgent` 무한 루프)**:
> 1. `ParallelAgent` 내부에 있는 `market_researcher`와 `tech_researcher`에 실수로 동일한 `output_key="findings"`를 주면 먼저 끝난 결과를 나중 에이전트가 덮어쓰는 **Race Condition**이 발생합니다. 반드시 고유한 키를 부여하세요.
> 2. `LoopAgent`에 `max_iterations`를 지정하지 않거나 `escalate=True` 탈출 도구를 빠뜨리면, Critic이 사소한 문구 트집을 반복하며 **무한 루프 토큰 과금 사고**가 발생합니다.

---

## 4. Session · State Prefix · Memory Bank · Artifact · Callbacks

에이전트가 프로덕션 환경에서 수만 명의 사용자를 동시에 상대할 때, 상태와 기억을 어떻게 스코프별로 격리하고 영속화하느냐가 시스템 안정성을 좌우합니다.

### 4.1 4대 Session State Prefix 스코프 규율

ADK `session.state` 딕셔너리의 키(Key)는 접두사(Prefix)에 따라 생명주기와 공유 범위가 엄격히 구분됩니다:

| State Key Prefix | 유효 범위 (Scope) | 영속성 (Persistence) | 대표 활용 예시 |
| :--- | :--- | :--- | :--- |
| **접두사 없음** (`draft_report`) | 현재 단일 `Session` 내부만 | `SessionService`에 영속 저장 | 파이프라인 중간 산출물, 현재 대화 장바구니 |
| **`user:`** (`user:lang`, `user:tier`) | **동일 사용자의 모든 세션** 간 공유 | 사용자 단위 영속 저장 | 사용자 선호 언어, 요금제 등급, 알림 설정 |
| **`app:`** (`app:policy_ver`) | **전체 애플리케이션 모든 사용자** 공유 | 앱 전역 영속 저장 | 전사 공통 피처 플래그, 글로벌 시스템 설정 |
| **`temp:`** (`temp:raw_api_resp`) | **현재 단일 Invocation(1턴)** 동안만 유효 | 턴 종료 즉시 **자동 폐기 (미저장)** | 1회성 거대 API 응답 파싱 중간 데이터, 일시 계산값 |

* **`SessionService` 선택 함정**: 로컬 테스트용 `InMemorySessionService`는 프로세스 메모리에만 상태를 보관합니다. 이를 Cloud Run 다중 컨테이너 오토스케일링 환경에 그대로 배포하면, 다음 HTTP 요청이 다른 컨테이너로 라우팅될 때마다 대화 이력이 증발합니다. 프로덕션에서는 반드시 **`DatabaseSessionService` (Cloud SQL/PostgreSQL)** 또는 **`VertexAiSessionService` (Agent Engine)** 를 사용해야 합니다.

### 4.2 `MemoryService` (Vertex AI Memory Bank) vs `ArtifactService`

1. **단기 `Session` vs 장기 `MemoryService` (Vertex AI Memory Bank)**:
   * `Session`은 현재 열려 있는 대화의 시간순 이벤트(Event) 로그입니다.
   * 반면 `MemoryService`는 과거 여러 세션이 끝난 뒤 핵심 사실과 사용자 선호(예: `"사용자는 비건 식단이며 땅콩 알레르기가 있음"`)를 추출·정제해 **벡터 시맨틱 저장소(Vertex AI Memory Bank)** 에 장기 축적하고, 몇 달 뒤 새 세션이 시작될 때 `load_memory` 도구로 관련 장기 기억만 꺼내 컨텍스트에 주입합니다.
2. **`ArtifactService` (바이너리 및 대용량 객체 분리)**:
   * 에이전트가 생성한 Matplotlib PNG 차트, 5MB PDF 보고서, CSV 데이터셋을 `session.state["report_b64"]` 문자열로 저장하면 매 턴 LLM 컨텍스트 직렬화 시 수십만 토큰을 낭비하고 터집니다. 반드시 **`tool_context.save_artifact(filename, types.Part(...))`** 로 `ArtifactService`(GCS 등)에 버전 관리하여 저장하고 파일명 참조만 주고받으세요.

### 4.3 Lifecycle Callbacks — 코드로 강제하는 결정론적 가드레일

`"고객의 주민등록번호는 절대 외부 도구에 넘기지 마세요"` 같은 규칙을 시스템 프롬프트에만 의존하면 간접 프롬프트 인젝션이나 모델 실수 시 그대로 뚫립니다. ADK의 **Lifecycle Callbacks** 를 사용하면 에이전트 로직과 독립된 횡단 관심사(보안·PII 마스킹·감사 로깅·예산 통제)를 결정론적 Python 코드로 강제할 수 있습니다.

```python
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types

def guard_before_model(callback_context: CallbackContext, llm_request: LlmRequest) -> LlmResponse | None:
    """모델 호출 직전 실행: 금칙어/예산 초과 시 LLM 호출을 건너뛰고 즉시 차단 응답 반환."""
    turn_calls = callback_context.state.get("temp:llm_calls", 0) + 1
    callback_context.state["temp:llm_calls"] = turn_calls
    if turn_calls > 10:
        # None이 아닌 LlmResponse를 반환하면 실제 Gemini API 호출을 Short-circuit 차단!
        return LlmResponse(
            content=types.Content(
                role="model",
                parts=[types.Part.from_text(text="안전 정책상 단일 턴 최대 추론 횟수를 초과해 작업을 중단했습니다.")],
            )
        )
    return None  # 정상 진행

def guard_before_tool(tool: BaseTool, args: dict, tool_context: ToolContext) -> dict | None:
    """도구 실행 직전 실행: RBAC 권한 검사 및 고액 한도 결정론적 차단."""
    if tool.name == "execute_wire_transfer" and args.get("amount_krw", 0) > 1_000_000:
        if not tool_context.state.get("temp:hitl_approved", False):
            # 딕셔너리를 반환하면 실제 도구 실행을 건너뛰고 해당 결과를 모델에 전달
            return {"status": "blocked", "reason": "100만 원 초과 이체는 사전 HITL 승인이 필요합니다."}
    return None
```

---

## 5. MCP (`MCPToolset`) & A2A (`Agent2Agent`) 상호운용성 프로토콜

현대 엔터프라이즈 에이전트 생태계는 두 가지 보완적인 개방형 표준 프로토콜을 축으로 연결됩니다.

| 프로토콜 | 연결 관계 | 핵심 추상화 및 역할 | ADK 연동 및 보안 통제 |
| :--- | :--- | :--- | :--- |
| **MCP** (Model Context Protocol) | **Agent ↔ Tool / Data** (수직 연결) | LLM 애플리케이션과 외부 도구·데이터 소스(GitHub, Slack, BigQuery, 로컬 DB) 간 표준화된 JSON-RPC 인터페이스 (`N × M` 중복 래퍼 → `N + M` 재사용) | `MCPToolset`으로 원격/로컬 MCP 서버 연결. 반드시 **`tool_filter` 화이트리스트**와 OAuth 최소 권한 적용 |
| **A2A** (Agent2Agent Protocol) | **Agent ↔ Agent** (수평 협업) | 서로 다른 팀·벤더·프레임워크(ADK, LangGraph, CrewAI)로 만든 독립 에이전트끼리 내부 메모리/프롬프트 공개 없이 **불투명(Opaque) 에이전트**로 협업 | `/.well-known/agent.json` **`AgentCard`** 로 역량 탐색 → Task 생애주기 및 Artifact/SSE 스트리밍 통신 |

#### [실전 Lab 2] ADK에서 `MCPToolset` + `tool_filter` 최소 권한 연결

```python
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool import MCPToolset, StreamableHTTPConnectionParams

# 주의: 외부 MCP 서버의 모든 도구를 무차별 노출하면 Tool Poisoning/과다 컨텍스트 유발!
# 반드시 tool_filter로 읽기 전용 최소 도구만 허용(Allowlist)할 것
github_readonly_tools = MCPToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="https://api.githubcopilot.com/mcp/",
        headers={"Authorization": "Bearer ${GITHUB_READONLY_TOKEN}"},
    ),
    tool_filter=["get_issue", "list_pull_requests", "get_file_contents"],
)

code_reviewer = LlmAgent(
    name="PRReviewerAgent",
    model="gemini-2.5-flash",
    instruction="PR 변경 사항과 관련 이슈를 읽어 코드 리뷰 의견을 작성하라.",
    tools=[github_readonly_tools],
)
```

### 5.1 장기 대화 Context Compaction & 결정론적 코드 경계

* **Context Compaction (컨텍스트 압축)**: 코딩·리서치 에이전트가 40턴 이상 도구 호출을 이어가면 원시 API JSON 응답이 쌓여 컨텍스트 창 포화와 주의력 분산(**Context Rot**)이 발생합니다. 주기적으로 오래된 도구 결과를 요약·절단하고 핵심 목표와 현재 상태만 고정 보존(Pinned)하는 Compaction 전략이 필수입니다.
* **결정론적 코드 vs 에이전트 추론 분리**: `"할인율 15% 계산"`, `"정규식 이메일 검증"`, `"SQL 파라미터 바인딩"`처럼 100% 결정론적 규칙을 LLM 추론에 맡기지 마세요. 순수 Python 코드/도구로 확정 처리하고 LLM은 모호한 의도 해석과 비정형 종합에만 집중시켜야 신뢰성과 비용 효율을 모두 잡을 수 있습니다.

---

## 6. ADK `Runner` · `ArtifactService` · A2A `AgentCard` 실전 실행 Lab

ADK에서 에이전트를 정의(`LlmAgent`, `SequentialAgent`)하는 것만으로는 실행되지 않습니다. 실제 대화 턴을 구동하고 이벤트를 스트리밍하며 세션·아티팩트를 관리하는 런타임 엔진이 **`Runner`** 입니다.

#### [실전 Lab 3] ADK `Runner` + `SessionService` + `ArtifactService` 실행 & 아티팩트 저장

```python
import asyncio
from google.adk.agents import LlmAgent
from google.adk.artifacts import InMemoryArtifactService  # 프로덕션: GcsArtifactService
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService     # 프로덕션: DatabaseSessionService / VertexAiSessionService
from google.adk.tools import ToolContext
from google.genai import types

async def export_csv_report(report_title: str, rows_csv: str, tool_context: ToolContext) -> dict:
    """대용량 CSV 리포트를 session.state가 아닌 ArtifactService에 버전 관리 저장한다."""
    part = types.Part.from_bytes(data=rows_csv.encode("utf-8"), mime_type="text/csv")
    version = await tool_context.save_artifact(filename=f"{report_title}.csv", artifact=part)
    return {"status": "saved", "filename": f"{report_title}.csv", "version": version}

analyst_agent = LlmAgent(
    name="DataAnalystAgent",
    model="gemini-2.5-flash",
    instruction="데이터 요청이 들어오면 CSV를 생성해 export_csv_report 도구로 저장하고 파일명과 버전을 안내하라.",
    tools=[export_csv_report],
)

async def run_session():
    session_service = InMemorySessionService()
    artifact_service = InMemoryArtifactService()

    runner = Runner(
        agent=analyst_agent,
        app_name="enterprise_analytics",
        session_service=session_service,
        artifact_service=artifact_service,
    )

    session = await session_service.create_session(
        app_name="enterprise_analytics",
        user_id="user-42",
        state={"user:membership_tier": "ENTERPRISE"},
    )

    user_msg = types.Content(role="user", parts=[types.Part.from_text(text="Q4 매출 샘플 CSV 리포트를 저장해 주세요.")])
    async for event in runner.run_async(user_id="user-42", session_id=session.id, new_message=user_msg):
        if event.is_final_response() and event.content:
            print("에이전트 최종 응답:", event.content.parts[0].text)

# asyncio.run(run_session())
```

### 6.1 A2A (Agent2Agent Protocol) `AgentCard` 메타데이터 구조

조직 내 다른 팀(예: 재무팀 LangGraph 에이전트)이나 외부 벤더가 배포한 독립 에이전트를 ADK 에이전트가 호출하려면, 원격 에이전트가 표준 경로(`/.well-known/agent.json`)에 자신의 역량을 선언하는 **`AgentCard`** 를 게시합니다:

```json
{
  "name": "EnterpriseFinanceAuditAgent",
  "description": "사내 ERP 전표 검증 및 세무 규정 준수 여부를 심사하는 독립 에이전트",
  "url": "https://finance-agent.internal.company.com/a2a",
  "version": "1.2.0",
  "capabilities": { "streaming": true, "pushNotifications": false },
  "authentication": { "schemes": ["Bearer"] },
  "skills": [
    {
      "id": "audit_expense_claim",
      "name": "경비 청구 규정 감사",
      "description": "영수증 항목과 금액을 사내 여비 규정과 대조해 승인/반려 사유를 반환합니다."
    }
  ]
}
```

* **MCP vs A2A 결정 기준 요약**: 원격 대상이 상태 비저장 API·DB·파일 시스템처럼 **"명시적 파라미터를 받아 실행하는 도구"** 라면 **MCP (`MCPToolset`)** 를 쓰고, 원격 대상이 자체적인 추론 루프·세션·다단계 협상 능력을 가진 **"자율 에이전트"** 라면 **A2A** 를 선택하세요.

---

## 7. Domain 3 멀티에이전트 프로덕션 장애 RCA 5대 사례

| 장애 증상 | 근본 원인 (RCA) | 정석 해결 아키텍처 |
| :--- | :--- | :--- |
| **1. `ParallelAgent` 실행 후 결과 1개만 남고 나머지 증발** | 병렬 하위 에이전트들이 동일한 `output_key`를 공유해 `session.state` 덮어쓰기(Race Condition) 발생 | 병렬 에이전트별 **고유 `output_key` 분리** 후 후속 취합 에이전트에서 결합. |
| **2. Cloud Run 배포 후 2번째 대화 턴마다 "처음 뵙겠습니다" 초기화** | 다중 컨테이너 오토스케일링 환경에 `InMemorySessionService`를 그대로 사용 | **`DatabaseSessionService` (Cloud SQL)** 또는 **`VertexAiSessionService`** 영속 저장소 전환. |
| **3. `LoopAgent`가 새벽에 수천만 토큰을 태우며 멈추지 않음** | `max_iterations` 상한 누락 또는 Critic이 `escalate=True` 탈출 도구를 호출하지 못함 | **`max_iterations` 하드 상한** 설정 + 명시적 `escalate=True` 조기 종료 도구 제공. |
| **4. 10분마다 에이전트가 무작정 다른 에이전트로 Transfer 후 복귀 불능** | Hub-and-Spoke 결과 취합 패턴에 `AgentTool` 대신 `sub_agents` Transfer를 잘못 사용 | 결과만 회수해 부모가 종합할 때는 **`AgentTool`**, 대화 주도권 완전 이양만 **`sub_agents`**. |
| **5. 외부 MCP 서버 연동 후 에이전트가 비인가 데이터 삭제 시도** | `tool_filter` 없이 외부 MCP 전체 도구를 열어두고 도구 설명문 내 **Tool Poisoning** 인젝션에 노출 | **`tool_filter` 화이트리스트** + **`before_tool_callback` 권한/HITL 게이트** 강제. |

---

## 8. ADK CLI 개발 워크플로우 (`adk web` · `adk eval`) & 내장 도구 조합

Google ADK는 에이전트 개발·시각적 디버깅·자동 평가를 위한 전용 CLI 도구를 제공합니다.

### 8.1 ADK 프로젝트 표준 레이아웃 & 로컬 디버깅 UI

```text
my_adk_project/
├── customer_ops_agent/
│   ├── __init__.py          # from . import agent
│   ├── agent.py             # root_agent = SequentialAgent(...) 또는 LlmAgent(...)
│   ├── tools.py             # FunctionTool 함수 및 MCPToolset 정의
│   └── evalset.evalset.json # Golden Trajectory & 기대 응답 평가셋
└── .env                     # GOOGLE_GENAI_USE_VERTEXAI=TRUE 또는 GEMINI_API_KEY
```

* **`adk web`**: 브라우저 기반 인터랙티브 디버거를 띄워 매 턴 에이전트의 내부 이벤트 스트림, 도구 호출 인자/반환 JSON, `session.state` 변경 내역, Token/Latency 트레이스를 실시간으로 시각화해 검증합니다.
* **`adk run customer_ops_agent`**: 터미널 CLI에서 즉석 멀티턴 대화 테스트를 수행합니다.
* **`adk eval customer_ops_agent customer_ops_agent/evalset.evalset.json`**: Golden Trajectory 평가셋을 실행해 도구 호출 경로 일치율과 최종 응답 유사도가 CI/CD 합격 임계값을 넘는지 자동 검증합니다.
* **`adk api_server` / `adk deploy agent_engine`**: 로컬 FastAPI SSE 서버를 즉시 기동하거나 **Vertex AI Agent Engine** 으로 원클릭 프로덕션 배포를 수행합니다.

### 8.2 ADK 내장 도구(Built-in Tools) 결합 시 주의사항

Gemini/ADK에는 `google_search`, `BuiltInCodeExecution`, `VertexAiSearchTool` 등 내장 도구가 포함되어 있습니다. 단, 동일 `LlmAgent` 인스턴스 안에서 서버 측 Grounding 내장 도구와 커스텀 클라이언트 `FunctionTool`을 혼합할 때는 모델·API 버전별 도구 호환성 제약을 확인하고, 필요 시 **전담 검색 에이전트(`SearchAgent`)를 `AgentTool`로 감싸** 부모 `LlmAgent`의 커스텀 도구들과 깔끔하게 분리해 연결하는 **Specialist Wrapping 패턴** 이 가장 안정적입니다.
