# OpenAI Academy (Prompting · Agents & Workflows · Evals · API) 종합 학습 가이드

> **OpenAI 공식 무료 학습 플랫폼 [OpenAI Academy (`academy.openai.com`) ↗](https://academy.openai.com)** 의 **Apply AI at Work** 및 **Build with AI (OpenAI API · Codex)** 커리큘럼과 **[OpenAI Developer Platform 공식 문서 (`platform.openai.com/docs`) ↗](https://platform.openai.com/docs)** 를 하나의 체계로 통합한 심층 교재 및 **2,000문항 고난도 무중복 CBT**입니다.

<figure class="textbook-figure">
  <img src="images/01_openai_responses_agents_arch.svg" alt="OpenAI Production Stack: Responses API, Built-in Tools & Agents SDK" />
  <figcaption><strong>[그림 1]</strong> OpenAI 프로덕션 아키텍처 스택: 프롬프트 계층/추론 모델(D1) · Responses API/내장 도구/캐싱(D2) · OpenAI Agents SDK Handoffs/Guardrails/HITL(D3)</figcaption>
</figure>

---

## 1. OpenAI Academy 공식 무료 커리큘럼 & 수료 트랙 맵

**OpenAI Academy (`academy.openai.com`)** 는 ChatGPT 계정만 있으면 누구나 전 세계 어디서나 무료로 수강할 수 있는 공식 AI 역량 인증 플랫폼입니다. 각 과정을 학습하고 평가에서 **80% 이상**을 획득하면 **OpenAI Academy 공식 디지털 배지 및 수료증**을 취득할 수 있습니다. 본 학습 포털은 OpenAI Academy의 실무·개발자 양대 트랙을 **4대 핵심 엔지니어링 도메인**으로 재구성하여 단순 사용법이 아닌 **프로덕션 AI 시스템 설계·오케스트레이션·평가 의사결정**을 집중 훈련합니다.

| 학습 트랙 | OpenAI Academy 공식 과정 | 핵심 학습 목표 | 본 포털 매핑 & 비중 |
| :--- | :--- | :--- | :--- |
| **Apply AI at Work**<br>(ChatGPT & 업무 자동화) | • **AI Foundations** (60~75분)<br>• **Applied AI Foundations**<br>• **Agents and Workflows** (75~90분) | • LLM 작동 원리와 환각(Confabulation) 통제<br>• 맥락·제약·구조화 기반 반복 워크플로우 설계<br>• 에이전트 위임 경계, 운영 가드레일, Human-in-the-Loop 감독 | • **D1: AI Foundations & Prompting (25%)**<br>• **D3: Agents & Orchestration (25%)** |
| **Build with AI**<br>(OpenAI API · Agents · Evals) | • **Scope AI Solutions** (30분)<br>• **Design and Build Agentic Systems**<br>• **Evaluate AI Applications** (70분) | • 유스케이스 타당성·오류 비용(Cost-of-Error) 스코핑<br>• **Responses API**, Built-in Tools, **Agents SDK** 구현<br>• **Golden Dataset**, Code/Model/Trace **Graders**, **SFT/DPO/RFT** | • **D2: Applied Workflows & Responses API (25%)**<br>• **D3: Agents & Orchestration (25%)**<br>• **D4: Scope AI & Systematic Evals (25%)** |

<figure class="textbook-figure">
  <img src="images/02_openai_evals_flywheel.svg" alt="Scope AI Solutions & Eval-Driven Development (EDD) Flywheel" />
  <figcaption><strong>[그림 2]</strong> Scope AI Solutions & Eval-Driven Development (EDD) 플라이휠: 유스케이스 스코핑 → Golden Dataset & 다중 Grader → SFT/DPO/RFT & 배포 게이트</figcaption>
</figure>

---

## 2. 본 포털 4대 도메인 학습 로드맵 (각 500문항 · 총 2,000문항)

### Domain 1: AI Foundations & Prompt Engineering (25% · 500문항)
- **LLM 메커니즘 & 제어 파라미터**: 자기회귀 다음 토큰 예측(Next-Token Prediction) 본질, `Context Window`와 **Lost-in-the-Middle** 완화, `temperature`/`top_p` 샘플링 제어, `developer`/`system` vs `user`/`assistant` **Instruction Hierarchy(지시 계층)**.
- **프롬프트 엔지니어링 정석**: Role·Context·Constraints·Delimiters 구조화, **Few-Shot Prompting**(경계 사례 앵커링), 복합 태스크의 **단일 책임 분해(Prompt Decomposition)**, 근거 부재 시 **명시적 기권(Abstention) 및 인용 강제**.
- **추론 모델(`o3`/`o4-mini`) vs GPT 플래그십(`GPT-4o`/`GPT-4.1`)**: `reasoning.effort`(`low`/`medium`/`high`) 조절과 `max_output_tokens` 예산 관리, Planner(추론 모델)와 Fast Executor(플래그십/미니) 역할 분리.
- **Structured Outputs & 안전 파싱**: JSON Mode(`json_object`)와 Constrained Decoding 기반 **Structured Outputs(`strict: true` / `client.responses.parse`)** 의 차이, `response.refusal` 안전 거부 분기, 근거 필드(`reasoning_steps`) 선행 배치 기법.

### Domain 2: Applied AI Workflows & Responses API (25% · 500문항)
- **Responses API 아키텍처**: `client.responses.create` 통합 인터페이스, `previous_response_id` / Conversations 기반 서버 상태 체이닝과 `store=False`(ZDR) 제약, Chat Completions 대비 마이그레이션 기준, 시맨틱 SSE 스트리밍(`response.output_text.delta`).
- **Function Calling & Built-in Tools**: `strict: true` 커스텀 함수 호출(`call_id` ↔ `function_call_output` 루프), 호스티드 **`web_search`**(`allowed_domains`), **`file_search`** & Vector Stores 관리형 하이브리드 RAG, **`code_interpreter`** 정밀 연산 샌드박스, **`computer_use`** GUI 자동화.
- **대규모 비용·지연 FinOps 최적화**: **Prompt Caching**(1,024+ 토큰 정적 접두사 선두 배치로 50% 비용 절감), **Batch API**(`/v1/batches`, 24시간 SLA & 50% 할인), **Model Cascading Router**, 지수 백오프 + 지터(Exponential Backoff + Jitter) & TPM 선점유 관리.
- **Realtime API & 고급 워크플로우 패턴**: WebRTC Ephemeral Token 기반 초저지연 **Realtime API** 음성 스트리밍(Barge-in/VAD), Vision `detail: 'low'|'high'` 최적화, Prompt Chaining vs Fan-Out/Gather 병렬화, **Evaluator-Optimizer** 반복 루프.

### Domain 3: Agents & Orchestration (25% · 500문항)
- **에이전트 아키텍처 경계**: 결정론적 **Workflow** vs 자율형 **Agent** 선택 기준, **Single-Agent First** 원칙 및 멀티 에이전트 분할 임계치, **Context Hygiene**(상태 압축·오염 방지), `max_turns` & 무한 루프 **Circuit Breaker**.
- **OpenAI Agents SDK 프리미티브**: 선언적 `Agent` + `Runner.run()` 루프, 대화 제어권을 완전 이양하는 **`handoff()`**(`input_type`, `on_handoff`, `input_filter`) vs 매니저가 결과를 통합하는 **`agent.as_tool()`**, 표준 **MCP(Model Context Protocol)** 서버 도구 동적 바인딩.
- **Guardrails & 신뢰 경계 방어**: **Input Guardrails**(Parallel vs Blocking `run_in_parallel=False` 조기 차단), **Output Guardrails**(PII 유출·정책 위반 차단), **Tool Guardrails & 최소 권한 분리**(서버 컨텍스트 주입으로 IDOR 차단), **Indirect Prompt Injection** 심층 방어.
- **Human-in-the-Loop(HITL) & 관측성**: 고위험 쓰기/결제 도구 실행 전 **HITL Approval Gate**, Agents SDK **Tracing & Span**(Workflow/Agent/LLM/Tool/Handoff/Guardrail), 맥락 요약 포함 **Graceful Escalation**, **Idempotency Key** & 상태 영속 체크포인트.

### Domain 4: Scope AI Solutions & Systematic AI Evals (25% · 500문항)
- **Scope AI Solutions & ROI 스코핑**: 규칙 기반 문제 배제 및 비정형 인지 병목 선정, **Cost-of-Error × Latency SLA 매트릭스**, **Prompting → RAG → Fine-Tuning** 에스컬레이션 사다리, 엔터프라이즈 데이터 비학습 정책 & **Zero Data Retention(ZDR)** 거버넌스.
- **Eval-Driven Development (EDD) & 실패 분석**: Vibe Check 탈피 및 **Baseline Eval** 선행 구축, 대표/엣지/적대적 케이스 균형 **Golden Dataset** & Hold-out 누수 방지, **Open Coding → Axial Coding** 체계적 에러 분석, **Promptfoo / CI/CD 회귀 게이트**.
- **다중 Grader 아키텍처**: **Code-Based Graders**(Exact/Regex/JSON Schema/AST/단위 테스트 0비용 검증) 우선 원칙, **Model-Based Graders**(LLM-as-a-Judge 명시적 루브릭 + 인간 판정 Calibration), **Pairwise Swap Auditing**(위치 편향 제거), **Agent Trajectory/Trace Grading**.
- **모델 커스터마이징 & 배포 플라이휠**: **SFT / Vision SFT**(50~100+ 시연 쌍으로 형식·행동 압축), **DPO**(Preferred vs Rejected 선호 정렬), **RFT**(Grader 보상 기반 추론 모델 강화 및 Reward Hacking 방어), Shadow/Canary 배포 및 프로덕션 실패 로그의 **Eval Flywheel** 환류.

---

## 3. 실전 시험(OpenAI Academy 80%+ 수료) & 프로덕션 아키텍처 6대 황금률

1. **Vibe Check 대신 Baseline Eval을 먼저 세워라**: "예시 3개를 돌려보니 괜찮아 보인다"는 접근은 프로덕션 장애의 지름길입니다. 프롬프트나 모델을 수정하기 전에 반드시 **Golden Dataset + 자동화된 Grader**로 기준선 점수를 먼저 측정하세요.
2. **작업의 성격에 맞게 모델과 API를 분리하라**: 실시간 응답과 명확한 규칙 이행에는 **GPT 플래그십(`GPT-4o`/`GPT-4.1`)**, 다단계 계획·난제 디버깅에는 **추론 모델(`o3`/`o4-mini`)**, 정형 대량 분류·라우팅에는 **`GPT-4o-mini`** 와 **Batch API(50% 절감)** 를 조합해야 성능과 단위 경제성이 동시에 성립합니다.
3. **자율성은 비용이자 리스크다 — Workflow 우선, Single Agent 우선**: 고정된 코드 흐름(Workflow)으로 해결 가능한 문제에 자율 에이전트를 도입하지 마세요. 에이전트가 필요할 때도 단일 에이전트 + 명확한 도구(`strict: true`)로 시작하고, `max_turns`와 **HITL 승인 게이트**를 반드시 걸어야 합니다.
4. **지식 추가는 RAG(`file_search`), 행동·형식·추론 강화는 Fine-Tuning(`SFT/DPO/RFT`)**: 자주 바뀌는 사내 규정이나 최신 사실을 외우게 하려고 파인튜닝을 돌리지 마세요. 지식은 RAG로 주입하고, 파인튜닝은 긴 프롬프트 압축·도메인 어조 정렬·추론 경로 강화에만 사용하세요.
5. **신뢰 경계(Trust Boundary)는 프롬프트 문구가 아니라 코드와 구조로 강제하라**: `developer` 메시지와 외부 입력을 구분자로 격리하더라도, `tenant_id`·결제 권한·SQL 스코프는 절대 LLM 인자로 맡기지 말고 서버 컨텍스트 주입, `Blocking Input Guardrail`, 최소 권한 도구로 물리적 격리해야 합니다.
6. **Code-Based Grader를 최우선으로 두고 LLM Judge는 반드시 인간과 보정(Calibration)하라**: JSON 스키마·정규식·AST·단위 테스트처럼 코드로 판정 가능한 항목은 비용 0원·100% 결정론적 Code Grader로 검증하고, LLM-as-a-Judge를 쓸 때는 구체적 루브릭·Swap Auditing·인간 일치도 검증을 거쳐야 합니다.

---

## 4. 공식 무료 학습 링크 & 개발자 핵심 레퍼런스

| 구분 | 공식 리소스명 | 공식 URL | 학습 및 실무 활용 포인트 |
| :--- | :--- | :--- | :--- |
| **공식 학습 허브** | **OpenAI Academy** | [academy.openai.com ↗](https://academy.openai.com) | 무료 자기주도형 과정(*AI Foundations*, *Agents and Workflows*, *Scope AI Solutions*, *Design and Build Agentic Systems*, *Evaluate AI Applications*) 및 **80%+ 공식 배지/수료증** 취득 |
| **API 총괄 문서** | **OpenAI Developer Platform** | [platform.openai.com/docs ↗](https://platform.openai.com/docs) | **Responses API**, Reasoning Models(`o3`/`o4-mini`), **Structured Outputs**, **Prompt Caching**, **Batch API**, **Realtime API** 공식 레퍼런스 |
| **에이전트 프레임워크** | **OpenAI Agents SDK** | [openai.github.io/openai-agents-python ↗](https://openai.github.io/openai-agents-python/) | `Agent`, `Runner`, `handoff()`, `agent.as_tool()`, Input/Output/Tool Guardrails, Tracing, MCP 연동 공식 SDK 가이드 |
| **모델 평가 및 튜닝** | **Evals & Fine-Tuning Guides** | [platform.openai.com/docs/guides ↗](https://platform.openai.com/docs/guides) · [Promptfoo ↗](https://www.promptfoo.dev/) | Evaluation-Driven Development, Golden Dataset, SFT / Vision SFT / DPO / RFT 가이드 및 오픈소스 **Promptfoo** CI/CD 회귀 평가 하네스 |
