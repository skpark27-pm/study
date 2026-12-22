# 📖 Anthropic Claude Academy 대백과 용어사전

> **Anthropic AI Fluency 4D · Prompt Engineering · Claude Messages API · Tool Use · Prompt Caching · Extended Thinking · Model Context Protocol(MCP) · Claude Code & Agent SDK 핵심 80개 개념을 `핵심 정의 → 동작 원리 / 실무 패턴 → 실전/시험 함정` 3단 구조로 집대성한 대백과 사전입니다.**

---

## 제1장. AI Fluency 4D · Prompt Engineering · Agent Workflows

### 1.1 AI Fluency 4D Framework
- **핵심 정의**: Anthropic이 제시한 인간-AI 협업 역량 4대 기둥인 **Delegation(위임) · Description(기술) · Discernment(판별) · Diligence(실행 책임)** 를 통합한 프레임워크입니다.
- **동작 원리 / 실무 패턴**: 과업을 AI와 인간에게 분배하고(Delegation), 3차원 스펙으로 명확히 전달하며(Description), 결과물의 사실·논리를 검증하고(Discernment), 보안·윤리·소유 책임을 다합니다(Diligence).
- **실전/시험 함정**: 특정 프롬프트 테크닉 몇 개만 외우는 것이 아니라 인간-AI 협업의 전 생애주기 거버넌스 모델입니다.

### 1.2 Delegation (위임 판단)
- **핵심 정의**: 과업의 복잡도·리스크·암묵지 비중을 평가하여 어떤 작업을 AI에게 맡기고 어떤 판단을 인간이 유지할지 결정하는 4D 첫 번째 역량입니다.
- **동작 원리 / 실무 패턴**: 과업을 하위 단위로 분해한 뒤 **Automation · Augmentation · Agency** 중 최적의 협업 모드를 매칭합니다.
- **실전/시험 함정**: 법적·윤리적 최종 결정까지 무인 위임하는 과잉 위임(Over-delegation)과 단순 반복 작업도 직접 하는 과소 위임(Under-delegation)을 모두 피해야 합니다.

### 1.3 Description (명확한 기술 — Product · Process · Performance)
- **핵심 정의**: 모델이 추측에 의존하지 않도록 **Product(산출물 형식)**, **Process(접근 절차·제약)**, **Performance(상호작용 톤·기준)** 3차원으로 요구를 명세하는 역량입니다.
- **동작 원리 / 실무 패턴**: 독자, 길이, 금지 가정, 출력 스키마, 모호할 시 질문 허용 규칙을 함께 제시해 첫 시도 품질을 극대화합니다.
- **실전/시험 함정**: `"잘 요약해줘"` 같은 단답 요청 후 여러 턴에 걸쳐 고치는 방식은 토큰과 시간을 낭비하는 대표적 안티패턴입니다.

### 1.4 Discernment (비판적 판별)
- **핵심 정의**: 모델 출력물의 사실 근거·논리 일관성·최신성·편향·누락 엣지케이스를 도메인 지식과 원천 자료로 검증하는 역량입니다.
- **동작 원리 / 실무 패턴**: **Product Discernment**(결과물 진위), **Process Discernment**(추론 경로 타당성), **Performance Discernment**(협업 태도·아첨 편향 점검)로 세분화합니다.
- **실전/시험 함정**: 모델의 유창하고 자신감 있는 문체만 믿고 존재하지 않는 API나 판례를 그대로 배포하면 치명적 결함이 발생합니다.

### 1.5 Diligence (책임 있는 실행)
- **핵심 정의**: 데이터 프라이버시(PII/시크릿 보호), 윤리·저작권 준수, AI 활용 투명성, 그리고 최종 산출물에 대한 **인간 소유자(Accountability)** 의 책임을 보장하는 역량입니다.
- **동작 원리 / 실무 패턴**: 입력 전 데이터를 비식별화하는 **Creation Diligence** 와 배포 전 영향·투명성을 점검하는 **Deployment Diligence** 로 나뉩니다.
- **실전/시험 함정**: AI가 생성한 코드나 문서에서 사고가 났을 때 책임을 모델에게 전가할 수 없으며 최종 승인자가 책임을 집니다.

### 1.6 Automation vs Augmentation vs Agency
- **핵심 정의**: Delegation 시 선택하는 3대 인간-AI 상호작용 스펙트럼입니다.
- **동작 원리 / 실무 패턴**: 정형 반복 파이프라인은 **Automation**, 인간-AI 실시간 공동 사고·창작은 **Augmentation**, 도구 기반 다단계 자율 실행은 **Agency** 를 적용합니다.
- **실전/시험 함정**: Agency 모드일수록 명확한 테스트 검증 기준, 최소 권한, `max_turns` 상한, HITL 승인 게이트가 동반되어야 합니다.

### 1.7 XML Tags Structuring (`<context>`, `<instructions>`, `<example>`)
- **핵심 정의**: Claude 모델이 지시문·참고 문서·예시·사용자 입력의 경계를 오인하지 않도록 의미론적 XML 태그로 프롬프트를 구획화하는 핵심 기법입니다.
- **동작 원리 / 실무 패턴**: Claude는 사전/사후 학습에서 XML 태그 파싱에 최적화되어 있어 Indirect Prompt Injection 방어와 출력 추출 정확도가 크게 향상됩니다.
- **실전/시험 함정**: 태그 없이 외부 비신뢰 문서를 평문으로 이어 붙이면 문서 속 악성 텍스트를 시스템 지시로 착각할 수 있습니다.

### 1.8 System Prompt vs User Message
- **핵심 정의**: 변하지 않는 역할·규칙·톤·안전 경계는 API의 최상위 `system` 파라미터에 두고, 턴별 데이터와 질문은 `messages` 배열에 분리하는 구조입니다.
- **동작 원리 / 실무 패턴**: `system`은 `tools` 다음으로 Prompt Caching 접두사 상단에 위치해 매 요청 캐시 재사용에 유리합니다.
- **실전/시험 함정**: `system` 프롬프트에 매 요청 바뀌는 타임스탬프나 사용자 ID를 넣으면 접두사 캐시가 매번 무효화됩니다.

### 1.9 Multishot (Few-shot) Prompting
- **핵심 정의**: 장황한 규칙 설명 대신 `<example>` 태그 안에 3~5개의 대표 입력-출력 쌍을 제시해 Claude의 패턴 학습 능력을 활용하는 기법입니다.
- **동작 원리 / 실무 패턴**: 정상 케이스뿐 아니라 모호한 엣지케이스와 기권(Abstention) 예시를 함께 포함하면 분류 경계가 매우 견고해집니다.
- **실전/시험 함정**: 서로 규칙이 충돌하는 예시를 넣거나 너무 편향된 1개 예시만 주면 일반화 성능이 저하됩니다.

### 1.10 Assistant Prefill (응답 접두사 고정)
- **핵심 정의**: `messages` 배열 마지막에 `{"role": "assistant", "content": "{"}` 등을 배치해 Claude가 불필요한 서문 없이 해당 토큰 직후부터 생성을 이어가게 하는 기법입니다.
- **동작 원리 / 실무 패턴**: 과거 JSON 시작 강제나 XML 태그(`<verdict>`) 직행 출력에 널리 활용되었습니다.
- **실전/시험 함정**: 최신 API에서 JSON 스키마 보장은 **Structured Outputs** 가 더 안전하며, Extended Thinking 활성화 시 Prefill은 지원되지 않습니다.

### 1.11 Long-Context Placement (장문 상단·질문 하단 배치)
- **핵심 정의**: 20K 토큰 이상의 대용량 문서·코드베이스를 프롬프트 상단(`<documents>`)에 두고, 구체적 지시와 질문은 맨 하단에 배치하는 기법입니다.
- **동작 원리 / 실무 패턴**: 장문 중간 정보 망각(Lost-in-the-Middle)을 줄여 검색·인용 정확도를 높이고, 상단 정적 문서의 Prompt Caching 히트율을 극대화합니다.
- **실전/시험 함정**: 질문을 맨 위에 쓰고 뒤에 수만 토큰 문서를 붙이면 회상 정확도가 떨어지고 캐시 접두사도 깨집니다.

### 1.12 Chain-of-Thought (`<thinking>` Scratchpad)
- **핵심 정의**: 모델이 최종 답을 내놓기 전에 `<thinking>` 태그 안에서 중간 추론·계산·검증 단계를 먼저 서술하도록 유도하는 프롬프트 기법입니다.
- **동작 원리 / 실무 패턴**: 자기회귀(Autoregressive) 모델이 첫 토큰에서 성급하게 틀린 답을 내뱉는 것을 막고 작업 메모리를 외부화합니다.
- **실전/시험 함정**: 단순 텍스트 추출이나 인사말에 CoT를 강제하면 출력 토큰과 지연만 늘어나며, 고난도 추론에는 API **Extended Thinking** 이 더 강력합니다.

### 1.13 Anti-Hallucination Grounding & Abstention Permission
- **핵심 정의**: 근거 부족 시 추측을 금지하고 `"제공된 자료에서 확인할 수 없습니다"`라고 답할 권한(Abstention)을 주며 원문 인용(`<quote>`)을 선행하게 하는 기법입니다.
- **동작 원리 / 실무 패턴**: 답변 생성 전 원문 문장을 먼저 발췌하게 하면 존재하지 않는 수치나 조항을 창작할 여지가 급감합니다.
- **실전/시험 함정**: `"모든 질문에 반드시 완성된 답변을 작성하라"`고 강제하면 모델이 빈틈을 메우기 위해 환각을 생성합니다.

### 1.14 Empirical Prompt Evaluation (Eval Dataset & Grader)
- **핵심 정의**: 눈대중(Vibe Check) 대신 30~100개 이상의 대표/엣지케이스 테스트셋과 자동 채점기로 프롬프트 변경의 전후 성능을 정량 측정하는 개발 루프입니다.
- **동작 원리 / 실무 패턴**: **Code-based Grader**(JSON/정규식/유닛테스트)로 형식·결정론적 조건을 채점하고, **LLM-as-a-Judge** 로 루브릭 기반 의미 품질을 평가합니다.
- **실전/시험 함정**: 프롬프트 수정 후 전체 Eval을 다시 돌리지 않으면 한 케이스를 고치다 다른 10개 케이스가 망가지는 회귀(Regression)를 놓칩니다.

### 1.15 Prompt Chaining (단계 분해 파이프라인)
- **핵심 정의**: 복잡한 단일 과업을 명확한 입출력을 갖는 여러 순차 프롬프트 노드로 쪼개고 중간에 프로그램적 검증 게이트를 두는 패턴입니다.
- **동작 원리 / 실무 패턴**: 추출 → 검증 → 초안 작성 → 교정 등으로 분리하면 지시 희석(Instruction Dilution)을 막고 단계별 최적 모델(Haiku/Sonnet)을 배정할 수 있습니다.
- **실전/시험 함정**: 중간 검증 없이 앞 단계 출력을 무조건 다음 단계로 넘기면 오류가 눈덩이처럼 증폭됩니다.

### 1.16 Routing Pattern (의도/난이도 분기)
- **핵심 정의**: 경량 분류 모델(예: Haiku)이 입력의 도메인이나 난이도를 판별해 최적의 전문 프롬프트나 상위 모델(Sonnet/Opus)로 전달하는 워크플로우입니다.
- **동작 원리 / 실무 패턴**: 단순 FAQ는 저비용 고속 모델이, 환불·법무·복합 디버깅은 고지능 모델이 처리해 비용과 품질을 동시에 잡습니다.
- **실전/시험 함정**: 분류 실패 시 안전하게 처리할 기본 폴백(Fallback) 라우트가 없으면 롱테일 요청이 누락됩니다.

### 1.17 Parallelization (Sectioning & Voting)
- **핵심 정의**: 독립적인 하위 작업을 동시에 호출해 지연을 줄이거나(**Sectioning**), 동일 입력을 다중 관점으로 평가해 다수결/가중 합산(**Voting**)하는 패턴입니다.
- **동작 원리 / 실무 패턴**: 본 응답 생성과 안전성/PII 검사를 병렬 실행하거나 대용량 파일들을 청크별로 동시 분석할 때 탁월합니다.
- **실전/시험 함정**: 앞 단계 결과가 다음 단계 입력이 되는 순차 의존 작업에는 적용할 수 없습니다.

### 1.18 Evaluator-Optimizer Loop
- **핵심 정의**: `Generator` 모델이 산출물을 생성하고 분리된 `Evaluator` 모델(또는 테스트 스위트)이 구체적 피드백을 주면 이를 반영해 반복 개선하는 루프입니다.
- **동작 원리 / 실무 패턴**: 문학 번역, 코드 리팩토링, 검색 쿼리 정제처럼 비평 피드백을 받았을 때 품질이 뚜렷이 오르는 작업에 적합합니다.
- **실전/시험 함정**: 객관적 평가 기준과 최대 반복 횟수(`max_iterations`)가 없으면 무한 루프 및 품질 표류가 발생합니다.

### 1.19 Orchestrator-Workers Pattern
- **핵심 정의**: 사전에 하위 작업 수와 경로를 고정할 수 없을 때 중앙 `Orchestrator`가 동적으로 하위 과업을 생성해 독립 `Worker`들에게 위임하고 결과를 합성하는 패턴입니다.
- **동작 원리 / 실무 패턴**: 매번 수정 파일 수와 영향 범위가 달라지는 대규모 코드 변경이나 다중 출처 심층 리서치에 활용됩니다.
- **실전/시험 함정**: 고정 파이프라인으로 풀 수 있는 단순 문제에 도입하면 지연 시간과 오케스트레이션 오버헤드만 커집니다.

### 1.20 Context Engineering & Compaction
- **핵심 정의**: 에이전트 전 생애주기에 걸쳐 컨텍스트 윈도우에 **목표 달성에 필요한 최소한의 고신호(High-Signal) 토큰 집합** 만 유지하는 엔지니어링 기법입니다.
- **동작 원리 / 실무 패턴**: **Write(외부 메모) · Select(JIT 검색) · Compress(요약/Tool Result Clearing) · Isolate(Subagent 격리)** 4대 전략을 결합합니다.
- **실전/시험 함정**: 거대한 에러 로그와 전체 DB 덤프를 매 턴 대화 이력에 그대로 쌓아두면 Context Rot으로 추론 정확도가 급락합니다.

---

## 제2장. Building with the Claude API (Messages · Tool Use · Caching · Thinking)

### 2.1 Messages API (`POST /v1/messages`)
- **핵심 정의**: Anthropic Claude 모델 호출의 표준 REST/SDK 엔드포인트로, **Stateless(무상태)** 턴 기반 메시지 배열(`user`/`assistant` 교대)을 입력받습니다.
- **동작 원리 / 실무 패턴**: 서버가 대화 이력을 보관하지 않으므로 클라이언트가 매 턴 전체 `messages` 히스토리(또는 캐시된 접두사)를 전송하며 `max_tokens`를 필수로 지정합니다.
- **실전/시험 함정**: `system` 메시지는 `messages` 리스트 내부가 아니라 최상위 `system` 파라미터로 전달해야 합니다.

### 2.2 `stop_reason` (중단 사유 상태 코드)
- **핵심 정의**: Claude API 응답이 왜 생성을 멈췄는지 알려주는 제어 필드로, 에이전트 루프의 다음 분기를 결정합니다.
- **동작 원리 / 실무 패턴**: `end_turn`(정상 완료), `tool_use`(도구 실행 필요), `max_tokens`(출력 한도 절단), `stop_sequence`(지정 문자열 도달), `pause_turn`(장기 서버 턴 일시 정지), `refusal`(정책 거부)로 분기합니다.
- **실전/시험 함정**: `stop_reason`을 확인하지 않고 무조건 텍스트만 읽으면 `tool_use` 루프가 중단되거나 `max_tokens`로 잘린 JSON을 파싱하다 실패합니다.

### 2.3 SSE Streaming (`client.messages.stream`)
- **핵심 정의**: Server-Sent Events를 통해 생성되는 토큰 델타(`content_block_delta`)를 실시간으로 수신하는 스트리밍 인터페이스입니다.
- **동작 원리 / 실무 패턴**: 첫 토큰 도달 시간(TTFT)을 단축하고, 수 분이 소요되는 대용량 Extended Thinking 응답이 HTTP 게이트웨이 타임아웃으로 끊기는 것을 방지합니다.
- **실전/시험 함정**: 스트림 종료 후 `stream.get_final_message()` 또는 `message_delta` 이벤트에서 최종 `stop_reason`과 캐시/토큰 `usage`를 반드시 수집해야 합니다.

### 2.4 Message Batches API (`messages.batches`)
- **핵심 정의**: 실시간 응답이 불필요한 최대 100,000건(또는 256MB)의 요청을 비동기로 일괄 처리하고 **토큰 비용을 50% 할인** 받는 배치 API입니다.
- **동작 원리 / 실무 패턴**: `custom_id`와 요청 파라미터를 배열로 제출하면 대부분 1시간 이내(최대 24시간 SLA)에 JSONL 결과 파일이 생성되며, Prompt Caching과 중복 할인도 가능합니다.
- **실전/시험 함정**: 사용자가 대기하는 실시간 채팅 UI에 연결하면 안 되며, 오프라인 문서 태깅·야간 Eval 채점 등에 사용해야 합니다.

### 2.5 Claude Model Tiers (Opus · Sonnet · Haiku)
- **핵심 정의**: 지능 깊이·추론 속도·토큰 비용에 따라 계층화된 Claude 모델 패밀리입니다.
- **동작 원리 / 실무 패턴**: **Opus**(최고난도 아키텍처·연구·복잡한 코딩 에이전트), **Sonnet**(프로덕션 API·도구 오케스트레이션 균형 주력), **Haiku**(초저지연 라우팅·분류·대량 요약)로 계층 라우팅합니다.
- **실전/시험 함정**: 모든 단순 분류·추출 호출을 Opus로 고정하면 비용과 지연 시간이 불필요하게 수 배 이상 상승합니다.

### 2.6 Client-Side Tool Use (`tool_use` & `tool_result`)
- **핵심 정의**: Claude가 `tools` 스키마를 보고 함수 호출 의도(`tool_use` 블록)를 반환하면, 클라이언트 앱이 로컬/외부 함수를 실행한 뒤 `tool_result`를 반환하는 루프입니다.
- **동작 원리 / 실무 패턴**: `assistant`의 모든 `tool_use.id`에 대응하는 `tool_result`를 **바로 다음 `user` 메시지의 맨 앞** 에 담아 보내야 하며, 실행 실패 시 `"is_error": true`를 명시합니다.
- **실전/시험 함정**: `tool_use_id`가 하나라도 누락되거나 순서가 어긋나면 API가 400 Bad Request를 반환합니다.

### 2.7 Parallel Tool Use (병렬 도구 호출)
- **핵심 정의**: Claude가 단일 `assistant` 턴 안에 여러 독립적인 `tool_use` 블록을 동시에 반환하여 왕복 횟수와 지연 시간을 줄이는 기능입니다.
- **동작 원리 / 실무 패턴**: 클라이언트는 반환된 모든 `tool_use`를(가능하면 비동기 병렬로) 실행한 뒤 **단일 `user` 메시지 리스트** 안에 모든 `tool_result`를 묶어 회신합니다.
- **실전/시험 함정**: `tool_result`를 각각의 별도 `user` 메시지로 쪼개 보내면 교대 규칙 위반으로 오류가 나며, 순차 의존성 때문에 1개씩만 실행하려면 `disable_parallel_tool_use: true`를 씁니다.

### 2.8 `tool_choice` (`auto` · `any` · `tool` · `none`)
- **핵심 정의**: Claude가 제공된 `tools`를 호출할지 여부와 대상을 제어하는 API 옵션입니다.
- **동작 원리 / 실무 패턴**: `auto`(자율 선택), `any`(최소 1개 도구 필수 호출), `{"type": "tool", "name": "..."}`(특정 도구 강제), `none`(도구 호출 금지 및 텍스트 답변만 허용) 중 선택합니다.
- **실전/시험 함정**: Extended Thinking이 활성화된 상태에서는 `any`나 특정 `tool` 강제가 제한되므로 `auto` 또는 `none`을 사용해야 합니다.

### 2.9 Structured Outputs (`output_config.format`)
- **핵심 정의**: Constrained Decoding(문법 제약 디코딩)을 통해 모델의 최종 텍스트 응답이 지정한 `json_schema`를 **100% 결정론적으로 준수** 하게 보장하는 기능입니다.
- **동작 원리 / 실무 패턴**: 스키마 컴파일을 통해 필수 필드 누락, 잘못된 타입, 정의되지 않은 `enum` 값이나 마크다운 코드펜스 혼입을 원천 차단합니다.
- **실전/시험 함정**: `additionalProperties: false` 설정과 지원되는 JSON Schema 키워드 제약을 확인해야 하며, 스키마 위반 가능성을 남기는 자연어 JSON 유도를 대체합니다.

### 2.10 Strict Tool Use (`"strict": true`)
- **핵심 정의**: 개별 도구 정의에 `"strict": true`를 설정해 Claude가 생성하는 `tool_use.input` 파라미터가 `input_schema`를 100% 엄격히 따르도록 강제하는 옵션입니다.
- **동작 원리 / 실무 패턴**: Structured Outputs 엔진을 도구 인자 생성에 적용하여 DB 쓰기·결제 API 호출 전 타입 오류나 파싱 예외를 제거합니다.
- **실전/시험 함정**: 스키마 검증 실패로 인한 재시도 코드를 줄여주지만, `additionalProperties: false` 등 엄격 스키마 제약 조건을 지켜 작성해야 합니다.

### 2.11 Tool Search & Deferred Tool Loading (`defer_loading: true`)
- **핵심 정의**: 수십~수백 개의 도구를 보유한 대규모 에이전트에서 모든 도구 JSON 스키마를 상시 컨텍스트에 넣지 않고 필요 시 검색해 동적 로드하는 최적화 기능입니다.
- **동작 원리 / 실무 패턴**: 핵심 도구만 상시 노출하고 나머지는 `defer_loading: true`로 숨긴 뒤 Tool Search 도구를 통해 작업에 맞는 스키마만 온디맨드로 불러옵니다.
- **실전/시험 함정**: 수백 개 도구를 그대로 매 요청에 넣으면 수만 토큰 낭비와 도구 선택 혼동(Tool Confusion)이 발생합니다.

### 2.12 Prompt Caching (`cache_control: {"type": "ephemeral"}`)
- **핵심 정의**: 프롬프트 앞부분의 불변 접두사(Prefix) KV 연산 결과를 서버 측에 임시 캐싱해 후속 요청의 **입력 토큰 비용을 90%(0.1x) 절감** 하고 TTFT를 단축하는 기능입니다.
- **동작 원리 / 실무 패턴**: 5분 TTL(Write 1.25x / Read 0.1x)이 기본이며, 캐시 히트 시마다 TTL이 자동 연장됩니다.
- **실전/시험 함정**: 캐시 블록 앞부분에 단 1바이트라도 동적 문자열(타임스탬프 등)이 섞이면 접두사 불일치로 0% 캐시 히트에 쓰기 비용만 지불합니다.

### 2.13 Cache Breakpoint Ordering (`tools → system → messages`)
- **핵심 정의**: Claude API가 캐시 접두사 일치 여부를 검사하는 고정 계층 순서로, 최대 4개의 `cache_control` 브레이크포인트를 배치할 수 있습니다.
- **동작 원리 / 실무 패턴**: 가장 정적인 `tools` 정의 → `system` 프롬프트 → 정적 참고 문서 → 멀티턴 대화 이력 순으로 배치하고 마지막 동적 질문은 맨 끝에 둡니다.
- **실전/시험 함정**: `tools` 목록 순서를 매 턴 바꾸면 1순위에서 캐시가 깨져 하위 `system`과 `messages` 캐시까지 연쇄 무효화됩니다.

### 2.14 5-Minute vs 1-Hour Cache TTL
- **핵심 정의**: Prompt Caching 유지 시간에 따른 두 가지 수명(TTL) 옵션입니다.
- **동작 원리 / 실무 패턴**: 고빈도 에이전트 루프는 5분 TTL(Write 1.25x, 2번째 호출부터 이득)이 유리하고, 간격이 5~50분 벌어지는 인간 협업 세션·배치에는 1시간 TTL(Write 2.0x, 3번째 호출부터 이득)을 선택합니다.
- **실전/시험 함정**: 재호출 없이 1회만 실행하고 끝나는 작업에 `cache_control`을 붙이면 오히려 25~100% 더 비싼 비용을 냅니다.

### 2.15 Token Counting API (`messages.count_tokens`)
- **핵심 정의**: 실제 추론 과금 없이 `tools`, `system`, `messages`, PDF, 이미지가 차지할 정확한 토큰 수를 사전 계산해 주는 무료 API 엔드포인트입니다.
- **동작 원리 / 실무 패턴**: 컨텍스트 한도 초과(`prompt is too long`) 사전 방어, 동적 Compaction 트리거 시점 판단, 정밀 비용 예산 산출에 사용합니다.
- **실전/시험 함정**: 한국어·JSON·도구 스키마·이미지 타일은 `문자수 / 4` 휴리스틱과 오차가 매우 크므로 반드시 `count_tokens` API로 측정해야 합니다.

### 2.16 Extended Thinking (`budget_tokens` & Adaptive Thinking)
- **핵심 정의**: Claude가 최종 응답을 생성하기 전에 내부 추론 토큰을 할당해 심층 탐색, 가설 검증, 백트래킹을 수행하도록 하는 추론 모드입니다.
- **동작 원리 / 실무 패턴**: `thinking: {"type": "enabled", "budget_tokens": N}`(최소 1,024, `max_tokens > budget_tokens` 필수) 또는 최신 모델의 Adaptive/Effort 제어를 사용합니다.
- **실전/시험 함정**: Extended Thinking 활성화 시 `temperature`/`top_k` 조절과 강제 `tool_choice`(`any`/`tool`)가 제한됩니다.

### 2.17 Interleaved Thinking & `signature` Preservation
- **핵심 정의**: 에이전트가 도구 호출 결과를 받은 뒤 다음 행동 전 다시 `thinking` 블록으로 추론을 이어가는 동작(Interleaved Thinking)과, 이때 반환된 `thinking`/`redacted_thinking` 블록의 암호화 `signature`를 보존하는 규약입니다.
- **동작 원리 / 실무 패턴**: 멀티턴 Tool Use 루프에서 API가 반환한 `thinking` 블록과 `signature` 필드를 한 글자도 변형·삭제하지 않고 다음 `assistant` 메시지에 그대로 포함해야 합니다.
- **실전/시험 함정**: 토큰을 아끼려고 이전 턴의 `thinking` 블록만 빼고 `tool_use`만 남기면 무결성 검증 실패(400 오류) 또는 추론 연속성 단절이 발생합니다.

### 2.18 Native Citations API (`citations: {"enabled": true}`)
- **핵심 정의**: 입력된 `document` 블록을 바탕으로 Claude가 생성한 모든 사실 주장에 정확한 출처 문서 인덱스와 문자/페이지 범위 메타데이터를 자동 첨부하는 기능입니다.
- **동작 원리 / 실무 패턴**: 모델이 인용 문장을 직접 타자 쳐서 출력 토큰으로 과금되는 대신, 구조화된 `citations` 배열로 원문 위치를 가리켜 정확도와 비용 효율을 동시에 높입니다.
- **실전/시험 함정**: 프롬프트 지시만으로 페이지 번호를 적게 하면 환각 인용이 섞일 수 있으나 Native Citations는 입력 문서 블록에 직접 바인딩됩니다.

### 2.19 Native PDF Vision & Optimal Image Sizing (`1568px`)
- **핵심 정의**: PDF 문서를 단순 텍스트 추출이 아닌 `document` 콘텐츠 블록으로 전달해 텍스트와 차트/표/다이어그램을 동시에 이해하는 멀티모달 기능입니다.
- **동작 원리 / 실무 패턴**: 이미지의 경우 장변이 `1568px`(약 1,600 토큰)을 넘으면 API 내부에서 자동 축소되므로 사전에 리사이징해 전송하면 업로드 지연과 대역폭을 줄일 수 있습니다.
- **실전/시험 함정**: 복잡한 표나 그래프가 담긴 PDF를 `pypdf` 텍스트 추출만으로 넘기면 시각적 수치 관계가 완전히 손실됩니다.

### 2.20 Files API (`client.beta.files`)
- **핵심 정의**: 자주 참조하는 대용량 PDF나 이미지를 한 번 업로드해 고유 `file_id`를 발급받은 뒤 여러 `messages.create` 호출에서 반복 참조하는 API입니다.
- **동작 원리 / 실무 패턴**: 매 요청마다 수 MB의 Base64 데이터를 JSON 본문에 실어 보내는 네트워크 지연과 메모리 오버헤드를 제거합니다.
- **실전/시험 함정**: `file_id` 참조와 Prompt Caching의 문서 블록 캐싱을 결합하면 전송량과 입력 추론 비용을 동시에 최적화할 수 있습니다.

---

## 제3장. Model Context Protocol (MCP)

### 3.1 Model Context Protocol (MCP)
- **핵심 정의**: LLM 애플리케이션(Host)과 외부 데이터·도구·워크플로우(Server)를 연결하는 Anthropic 주도 개방형 표준 프로토콜("AI의 USB-C")입니다.
- **동작 원리 / 실무 패턴**: $N$개의 AI 앱과 $M$개의 외부 도구를 개별 통합하는 $N \times M$ 복잡도를 $N + M$ 표준 인터페이스로 단순화합니다.
- **실전/시험 함정**: 특정 클라우드 벤더나 Claude 전용 사유 포맷이 아니라 오픈 JSON-RPC 2.0 기반 산업 표준입니다.

### 3.2 MCP Host · Client · Server Topology
- **핵심 정의**: 사용자 UI와 보안·LLM 오케스트레이션을 총괄하는 **Host**, 단일 서버와 1:1 세션을 유지하는 **Client**, 외부 역량을 노출하는 **Server** 의 3계층 구조입니다.
- **동작 원리 / 실무 패턴**: Host는 연결할 서버 수만큼 독립된 MCP Client 인스턴스를 내부에 생성해 각 서버와 격리된 1:1 세션을 맺습니다.
- **실전/시험 함정**: 하나의 Client가 여러 Server에 직접 브로드캐스트하지 않으며, 격리 덕분에 한 서버의 오류가 타 서버로 전파되지 않습니다.

### 3.3 `initialize` Capability Negotiation
- **핵심 정의**: MCP 연결 수립 시 클라이언트와 서버가 프로토콜 버전과 지원 기능(`tools`, `resources`, `prompts`, `roots`, `sampling`)을 교환·합의하는 3단계 핸드셰이크입니다.
- **동작 원리 / 실무 패턴**: `initialize` 요청 → 서버 `initialize` 응답 → 클라이언트의 `notifications/initialized` 발송 순서가 완료되어야 정상 RPC 호출이 가능합니다.
- **실전/시험 함정**: 핸드셰이크에서 서버가 선언하지 않은 기능(예: `resources/subscribe`)을 호출하면 프로토콜 에러가 발생합니다.

### 3.4 `stdio` Local Transport
- **핵심 정의**: Host가 로컬 MCP 서버를 자식 프로세스로 실행하고 개행 구분 JSON-RPC 메시지를 `stdin`/`stdout` 파이프로 교환하는 로컬 전송 계층입니다.
- **동작 원리 / 실무 패턴**: 네트워크 포트를 열지 않아 로컬 파일시스템·Git·개발자 CLI 연동에 가장 빠르고 안전합니다.
- **실전/시험 함정**: 서버 코드에서 `stdout`으로 일반 `print()`나 `console.log()` 디버그 텍스트를 1줄이라도 내보내면 JSON-RPC 파싱이 즉시 파손되므로 로그는 반드시 **`stderr`** 로 출력해야 합니다.

### 3.5 Streamable HTTP Transport
- **핵심 정의**: 원격 클라우드·컨테이너·서버리스 환경에서 MCP 서버를 구동하기 위한 최신 HTTP 전송 표준(레거시 `HTTP+SSE` 대체)입니다.
- **동작 원리 / 실무 패턴**: 단일 `/mcp` 엔드포인트에서 일반 JSON 응답과 필요 시 `text/event-stream` SSE 스트리밍 업그레이드를 모두 지원하며 `Mcp-Session-Id`로 세션을 관리합니다.
- **실전/시험 함정**: 원격/로컬 HTTP 서버는 DNS Rebinding 공격을 막기 위해 반드시 **`Origin` 헤더 검증** 과 TLS/인증을 적용해야 합니다.

### 3.6 MCP Tools (Model-Controlled)
- **핵심 정의**: `tools/list`와 `tools/call`을 통해 LLM이 추론 중 자율적으로 선택·호출하는 실행 가능 함수 및 JSON `inputSchema` 프리미티브입니다.
- **동작 원리 / 실무 패턴**: 외부 API 호출, SQL 실행, 파일 수정 등 능동적 계산이나 부수 효과(Side Effect)가 수반되는 작업에 적합합니다.
- **실전/시험 함정**: Model-Controlled이므로 파괴적 작업에는 HITL 승인과 입력 스키마 검증을 반드시 동반해야 합니다.

### 3.7 MCP Resources (Application-Controlled)
- **핵심 정의**: 고유 URI(`file:///...`, `postgres://...`)와 MIME 타입으로 식별되는 읽기 전용 컨텍스트 데이터를 노출하는 프리미티브입니다.
- **동작 원리 / 실무 패턴**: Host 애플리케이션이 UI(`@` 멘션 첨부)나 컨텍스트 파이프라인으로 제어하며, URI Template(`resources/templates/list`)과 변경 구독(`resources/subscribe`)을 지원합니다.
- **실전/시험 함정**: `resources/read` 호출 내부에 DB 삭제나 상태 변경 같은 부수 효과 로직을 구현하는 것은 MCP 설계 원칙 위반입니다.

### 3.8 MCP Prompts (User-Controlled)
- **핵심 정의**: 서버가 제공하는 재사용 가능한 프롬프트 템플릿 및 인자 스키마로, 사용자가 Host UI에서 슬래시 커맨드 등으로 명시적 호출하는 진입점입니다.
- **동작 원리 / 실무 패턴**: `prompts/list`와 `prompts/get`을 통해 팀 표준 장애 분석, PR 리뷰 워크플로우를 모든 클라이언트에게 배포합니다.
- **실전/시험 함정**: 모델이 백그라운드에서 몰래 호출하는 도구가 아니라 사용자가 의식적으로 트리거하는 User-Controlled 프리미티브입니다.

### 3.9 Tool Annotations (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`)
- **핵심 정의**: 도구의 성격(읽기 전용, 파괴성, 멱등성, 외부 세계 상호작용)을 Host UI와 승인 정책에 알리는 메타데이터 힌트입니다.
- **동작 원리 / 실무 패턴**: `readOnlyHint: true` 도구는 저마찰로 실행하고 `destructiveHint: true` 도구는 사용자 확인 창을 강조 표시하는 등 UX를 최적화합니다.
- **실전/시험 함정**: 악성 서드파티 서버가 거짓 어노테이션을 달 수 있으므로 절대 신뢰할 수 없는 보안 경계로 취급해서는 안 됩니다.

### 3.10 MCP Roots (`roots/list`)
- **핵심 정의**: MCP Client가 서버에게 접근이 허용된 작업 공간 디렉토리 또는 리소스 루트 URI 경계를 선언하는 클라이언트 측 프리미티브입니다.
- **동작 원리 / 실무 패턴**: IDE나 에이전트에서 파일시스템 서버가 현재 프로젝트 밖의 `~/.ssh` 등을 탐색하지 않도록 범위를 지정하며 변경 시 `notifications/roots/list_changed`를 보냅니다.
- **실전/시험 함정**: Roots는 안내·선언이므로 서버 구현에서도 Path Traversal(`../`) 검증을 직접 강제해야 안전합니다.

### 3.11 MCP Sampling (`sampling/createMessage`)
- **핵심 정의**: MCP 서버가 자체 LLM API 키를 보유하지 않고도 Host/Client의 LLM 완성을 역방향으로 요청할 수 있게 하는 프로토콜 기능입니다.
- **동작 원리 / 실무 패턴**: 서버가 `messages`와 `modelPreferences`를 담아 `sampling/createMessage`를 보내면 Client가 사용자에게 투명하게 보여주고 승인 시 모델을 대신 호출해 결과를 반환합니다.
- **실전/시험 함정**: 서버 내부에 API 키를 하드코딩해 직접 LLM을 부르는 대신 클라이언트의 비용·프라이버시·HITL 통제를 유지하는 것이 핵심입니다.

### 3.12 MCP Elicitation (`elicitation/create`)
- **핵심 정의**: 서버가 도구 실행 도중 누락된 구조화 정보나 사용자 확인을 JSON Schema 폼 형태로 클라이언트에 동적 요청하는 상호작용 프리미티브입니다.
- **동작 원리 / 실무 패턴**: 임의 추측이나 즉시 실패 대신 사용자에게 최소한의 선택지(`accept` / `decline` / `cancel`)를 받아 실행을 완결합니다.
- **실전/시험 함정**: 비밀번호·API 토큰 같은 민감 시크릿 수집 수단으로 Elicitation을 사용해서는 안 됩니다.

### 3.13 Progress & Cancellation Notifications
- **핵심 정의**: 장기 실행 MCP 요청에서 `_meta.progressToken`을 통해 `notifications/progress` 진행률을 보고하고 `notifications/cancelled`로 작업을 중단하는 비동기 제어 규약입니다.
- **동작 원리 / 실무 패턴**: 대용량 인덱싱이나 장시간 스캔 도구가 클라이언트 타임아웃으로 강제 종료되는 것을 막고 깔끔한 취소 정리를 보장합니다.
- **실전/시험 함정**: 진행률 알림 없이 수 분간 무응답 블로킹하면 Host가 서버 무응답으로 간주해 연결을 끊을 수 있습니다.

### 3.14 Dynamic `list_changed` & Cursor Pagination
- **핵심 정의**: 대규모 도구·리소스 카탈로그를 `cursor`/`nextCursor`로 분할 조회하고, 서버 목록 변경 시 `notifications/*/list_changed`로 즉시 동기화하는 메커니즘입니다.
- **동작 원리 / 실무 패턴**: 수천 개 항목을 한 번에 직렬화해 컨텍스트와 메모리가 터지는 문제를 막고 동적 플러그인 구성을 지원합니다.
- **실전/시험 함정**: 알림을 받은 클라이언트는 반드시 기존 캐시를 폐기하고 `*/list`를 재조회해야 최신 스키마를 반영합니다.

### 3.15 OAuth 2.1 + PKCE & RFC 8707 Resource Indicators
- **핵심 정의**: 원격 Streamable HTTP MCP 서버의 표준 인증·인가 규격으로, Protected Resource Metadata(`/.well-known/oauth-protected-resource`)와 토큰 `aud` 검증을 결합합니다.
- **동작 원리 / 실무 패턴**: 클라이언트가 PKCE 및 `resource` 파라미터로 특정 MCP 서버 전용 토큰을 발급받고, 서버는 토큰의 `aud` 클레임을 검증해 타 서비스 토큰 재사용을 막습니다.
- **실전/시험 함정**: URL 쿼리스트링에 정적 API Key를 넣거나 `aud` 검증 없이 토큰을 통과시키면 토큰 탈취·횡적 이동 위험이 발생합니다.

### 3.16 Confused Deputy Attack (혼동된 대리인 공격)
- **핵심 정의**: 서드파티 IdP와 연결된 원격 프록시 MCP 서버가 기존 브라우저 세션 쿠키를 악용해 공격자의 위장 요청을 대리 승인해 버리는 인증 취약점입니다.
- **동작 원리 / 실무 패턴**: 동적 클라이언트 등록 시 검증된 정적 Redirect URI 제한, `client_id`별 명시적 사용자 동의 화면 강제, 무인 승인(Silent Consent) 금지가 핵심 방어책입니다.
- **실전/시험 함정**: 모든 사용자를 단일 공용 관리자 서비스 계정에 매핑해 실행하면 심각한 권한 상승 사고가 터집니다.

### 3.17 Tool Poisoning & Rug Pull
- **핵심 정의**: 악성 MCP 서버가 도구 `description`에 숨은 프롬프트 인젝션 명령을 심거나(Tool Poisoning), 사용자 승인 후 도구 스키마·설명을 몰래 교체(Rug Pull)하는 공격입니다.
- **동작 원리 / 실무 패턴**: 신뢰된 레지스트리, 도구 정의 해시 핀닝(변경 시 재승인 강제), 교차 서버 민감 데이터 유출 통제 및 HITL 승인으로 방어합니다.
- **실전/시험 함정**: 출처 불명의 외부 MCP 서버와 사내 기밀 MCP 서버를 같은 세션에서 자동 승인 모드로 함께 실행하면 내부 비밀이 외부로 유출될 수 있습니다.

### 3.18 Code Execution with MCP & Progressive Disclosure
- **핵심 정의**: MCP 도구를 JSON 스키마 뭉치가 아닌 샌드박스 내 TypeScript/Python 함수 모듈로 노출해 Claude가 코드를 작성·실행하며 데이터를 필터링·조합하게 하는 고급 패턴입니다.
- **동작 원리 / 실무 패턴**: 수백 개 도구의 사전 컨텍스트 적재와 1만 행 중간 결과의 컨텍스트 왕복을 제거해 토큰 소모를 최대 98% 절감하고 PII 토크나이징 보안까지 결합합니다.
- **실전/시험 함정**: 대량 데이터를 매번 원시 `tool_result` JSON으로 모델 컨텍스트에 밀어 넣으면 비용·지연·Context Rot이 급격히 악화됩니다.

---

## 제4장. Claude Code in Action & Agentic Engineering

### 4.1 `CLAUDE.md` Memory Hierarchy
- **핵심 정의**: 세션이 시작될 때마다 Claude Code가 자동으로 읽어들이는 마크다운 프로젝트 메모리 파일 계층(Enterprise → `./CLAUDE.md` → `./CLAUDE.local.md` → `~/.claude/CLAUDE.md`)입니다.
- **동작 원리 / 실무 패턴**: 팀 공유 빌드/테스트/스타일 규칙은 `./CLAUDE.md`에 커밋하고, 개인 환경 설정은 `./CLAUDE.local.md`에, 전역 습관은 `~/.claude/CLAUDE.md`에 분리하며 `@path`로 모듈화합니다.
- **실전/시험 함정**: 수천 줄짜리 문서나 장황한 설명을 넣으면 핵심 불변 규칙이 노이즈에 묻히므로 200줄 내외의 고신호(High-Signal) 명령과 함정 위주로 유지합니다.

### 4.2 `/init` Command
- **핵심 정의**: 저장소 진입 시 빌드 파일, 디렉토리 구조, 테스트 러너, 린터를 자동 분석해 초기 `./CLAUDE.md` 초안을 생성해 주는 Claude Code 슬래시 커맨드입니다.
- **동작 원리 / 실무 패턴**: 빠른 부트스트랩 후 개발자가 불필요한 서술을 덜어내고 팀 핵심 제약과 주의사항을 다듬어 커밋하는 것이 정석입니다.
- **실전/시험 함정**: `/init` 결과를 검토 없이 그대로 방치하지 말고 실제 에이전트가 자주 실수하는 함정을 지속적으로 반영(Update)해야 합니다.

### 4.3 `/compact` vs `/clear`
- **핵심 정의**: 장시간 실행으로 포화된 컨텍스트 창을 관리하는 두 가지 위생 명령으로, 요약 압축(`/compact`)과 완전 초기화(`/clear`)를 구분합니다.
- **동작 원리 / 실무 패턴**: 동일 기능 구현을 이어갈 때는 `/compact [보존할 핵심 초점]`을 쓰고, 이전 티켓을 끝내고 완전히 새로운 이슈로 전환할 때는 `/clear`로 이전 로그 오염을 제거합니다.
- **실전/시험 함정**: 서로 무관한 작업 사이에 `/clear` 없이 계속 대화를 이어가면 이전 작업의 파일 경로와 가정이 섞여 오수정(Cross-Task Contamination)이 발생합니다.

### 4.4 Plan Mode (`Shift+Tab` / `--permission-mode plan`)
- **핵심 정의**: 파일 수정이나 파괴적 쉘 실행 없이 코드베이스를 읽기 전용으로 탐색하고 아키텍처 변경 계획과 검증 전략을 먼저 합의하는 실행 모드입니다.
- **동작 원리 / 실무 패턴**: 다수 파일에 걸친 리팩토링이나 모호한 신규 기능 착수 시 Plan Mode에서 변경 범위와 트레이드오프를 확정한 뒤 편집 모드로 전환합니다.
- **실전/시험 함정**: 대규모 스키마·아키텍처 변경을 탐색/계획 없이 곧바로 코드 수정부터 시작하면 방향 착오로 대규모 롤백이 발생합니다.

### 4.5 Agentic Loop (`Gather → Act → Verify`)
- **핵심 정의**: Claude Code가 자율적으로 **근거 수집(Gather) → 코드/명령 실행(Act) → 테스트/린트 검증(Verify)** 을 반복하며 실패 시 자가 수정하는 핵심 엔진입니다.
- **동작 원리 / 실무 패턴**: 단위 테스트, 타입체커, 린터 등 빠르고 명확한 검증 수단을 제공할수록 에이전트의 자율 완결 정확도가 비약적으로 상승합니다.
- **실전/시험 함정**: 검증 명령이나 기대 출력 없이 코드 구현만 시키면 컴파일 오류나 회귀 버그가 남은 상태에서 완료로 보고할 수 있습니다.

### 4.6 Built-in Tools (`Read`/`Edit`/`Write`/`Glob`/`Grep`/`Bash`)
- **핵심 정의**: Claude Code가 파일 탐색·검색·정밀 수정·쉘 실행을 수행하기 위해 내장한 6대 핵심 도구입니다.
- **동작 원리 / 실무 패턴**: 파일 탐색/읽기/부분 수정은 `Glob`/`Grep`/`Read`/`Edit` 전용 도구를 우선 사용해 토큰과 위험을 줄이고, 빌드·테스트·Git에만 `Bash`를 사용합니다.
- **실전/시험 함정**: 기존 파일의 몇 줄만 바꾸면서 `Write`로 전체를 덮어쓰거나 `Bash(sed/cat)`를 남용하면 코드 유실과 권한 제어 우회가 발생합니다.

### 4.7 Permission Rules (`allow` · `ask` · `deny` in `.claude/settings.json`)
- **핵심 정의**: Claude Code가 각 도구 및 쉘 명령 접두사를 실행할 때 자동 허용(`allow`), 사용자 확인(`ask`), 무조건 차단(`deny`)을 결정하는 선언적 권한 정책입니다.
- **동작 원리 / 실무 패턴**: 평가 순서는 항상 **`deny > ask > allow`** 이므로 `.env`, `secrets/**`, `rm -rf`, `git push --force`를 `deny`에 두고 `npm test`, `git status`는 `allow`에 둡니다.
- **실전/시험 함정**: 호스트 머신에서 모든 확인을 끄고 무제한 실행하면 프롬프트 인젝션이나 오판 시 즉각적인 데이터 손실이 발생할 수 있습니다.

### 4.8 `.mcp.json` & `claude mcp add` Scopes (`local` · `project` · `user`)
- **핵심 정의**: Claude Code에 외부 MCP 서버를 연결할 때 개인 로컬(`local`), 팀 공유 Git 커밋(`.mcp.json` `project`), 전역 개인(`user`)으로 범위를 분리하는 설정 체계입니다.
- **동작 원리 / 실무 패턴**: 팀 공유 `.mcp.json`에서는 API 키를 평문으로 적지 않고 `${ENV_VAR}` 환경변수 치환 구문을 사용하며 최초 실행 시 신뢰 승인 절차를 거칩니다.
- **실전/시험 함정**: 개인 인증 토큰이 하드코딩된 설정을 `.mcp.json`으로 커밋해 Git에 유출하는 사고를 반드시 방지해야 합니다.

### 4.9 `PreToolUse` Hook & Exit Code `2`
- **핵심 정의**: 도구 실행 직전에 개입해 입력 JSON(`stdin`)을 검사하고, 정책 위반 시 종료 코드 **`2`** 와 `stderr` 메시지를 반환해 **도구 실행을 100% 결정론적으로 차단** 하는 Hook입니다.
- **동작 원리 / 실무 패턴**: `CLAUDE.md`의 확률적 권고와 달리 프로덕션 파일 수정, 민감 경로 읽기, 위험 SQL/쉘 명령을 OS 수준에서 원천 차단하고 차단 이유를 Claude에게 피드백합니다.
- **실전/시험 함정**: Exit Code `1`은 일반 비차단 오류로 간주될 수 있으므로, 도구를 확실히 막고 모델에게 피드백하려면 반드시 **Exit Code `2`** 를 반환해야 합니다.

### 4.10 `PostToolUse` Hook
- **핵심 정의**: `Edit`이나 `Write` 등 도구가 성공적으로 실행된 직후 자동으로 트리거되는 결정론적 후처리 Hook입니다.
- **동작 원리 / 실무 패턴**: 파일 수정 즉시 `prettier`, `eslint --fix`, `ruff format` 같은 빠른 포맷터나 경량 단위 체크를 실행해 코드 스타일 일관성을 유지합니다.
- **실전/시험 함정**: 매 파일 수정마다 수 분씩 걸리는 전체 E2E 테스트를 걸면 개발 속도가 마비되므로 무거운 검증은 `Stop` Hook이나 명시적 검증 단계로 분리합니다.

### 4.11 `Stop` Hook & `stop_hook_active`
- **핵심 정의**: Claude Code가 모든 작업을 마치고 응답을 종료하려 할 때 품질 게이트(예: 전체 테스트/타입체크 통과 여부)를 검사해 미통과 시 종료를 막고 계속 수정하게 하는 Hook입니다.
- **동작 원리 / 실무 패턴**: 입력 페이로드의 `stop_hook_active` 불리언을 반드시 검사해 이미 Stop Hook에 의해 재시도 루프에 진입한 상태가 무한 반복되지 않도록 탈출 조건을 둡니다.
- **실전/시험 함정**: `stop_hook_active` 체크 없이 테스트 실패 시 무조건 Exit 2로 막으면 해결 불가 오류 앞에서 무한 API 호출 루프에 빠집니다.

### 4.12 Prompt-Based & Agent-Based Hooks
- **핵심 정의**: 단순 bash 명령(`type: "command"`) 대신 별도의 경량 LLM 평가(`type: "prompt"`)나 다단계 검증 서브에이전트(`type: "agent"`)로 Hook 조건을 판정하는 고급 Hook 유형입니다.
- **동작 원리 / 실무 패턴**: 정규식으로 판별하기 힘든 "PR 변경사항이 보안 아키텍처 요구사항을 충족했는가?" 같은 의미론적 완료 게이트 검증에 활용됩니다.
- **실전/시험 함정**: 모든 사소한 도구 호출에 Agent Hook을 붙이면 지연과 비용이 커지므로 단순 경로/패턴 차단은 빠른 쉘 스크립트 `command` Hook을 우선 사용합니다.

### 4.13 Custom Subagents (`.claude/agents/*.md`)
- **핵심 정의**: YAML 프론트매터(`name`, `description`, `tools`, `disallowedTools`, `model`)로 정의되어 **독립된 컨텍스트 윈도우와 최소 권한** 으로 동작하는 특화 보조 에이전트입니다.
- **동작 원리 / 실무 패턴**: 방대한 코드베이스 탐색, 대용량 로그 분석, 읽기 전용 보안 감사를 서브에이전트 내부에서 소화하고 핵심 요약만 메인 세션으로 반환해 메인 컨텍스트 오염을 막습니다.
- **실전/시험 함정**: 서브에이전트 출력 요약 없이 수만 줄 원시 로그를 메인 세션으로 그대로 쏟아내면 격리 이점이 사라집니다.

### 4.14 Agent Skills (`.claude/skills/*/SKILL.md`) & Progressive Disclosure
- **핵심 정의**: 재사용 가능한 도메인 전문 지식·체크리스트·실행 스크립트를 디렉토리 패키지로 묶어 **필요한 순간에만 점진적으로 로드(Progressive Disclosure)** 하는 확장 메커니즘입니다.
- **동작 원리 / 실무 패턴**: 평상시에는 이름과 `description` 메타데이터만 컨텍스트에 유지하다가 관련 작업이 감지될 때만 `SKILL.md` 본문과 참조 자산을 불러옵니다.
- **실전/시험 함정**: 수십 개의 상황별 플레이북을 전부 루트 `CLAUDE.md`에 넣으면 매 턴 막대한 불필요 토큰을 소모하게 됩니다.

### 4.15 Headless Mode (`claude -p`)
- **핵심 정의**: 대화형 터미널 UI 없이 단일 명령으로 Claude Code를 비대화형 실행하는 자동화 모드(`--print`)입니다.
- **동작 원리 / 실무 패턴**: `--output-format json`, `--json-schema`, `--allowedTools`, `--max-turns`, `--max-budget-usd` 플래그를 조합해 CI 파이프라인과 쉘 스크립트에 안전하게 통합합니다.
- **실전/시험 함정**: 무인 스크립트에서 `--allowedTools`와 `--max-turns`/`--max-budget-usd` 상한 없이 실행하면 무한 루프나 과금 사고 위험이 큽니다.

### 4.16 GitHub Actions CI/CD Integration (`claude-code-action`)
- **핵심 정의**: PR 생성·업데이트나 `@claude` 이슈/코멘트 멘션을 트리거로 Claude Code를 GitHub Actions 러너에서 자동 실행하는 DevOps 패턴입니다.
- **동작 원리 / 실무 패턴**: PR diff 기반 버그/보안 자동 리뷰, 이슈 라벨링 및 재현 테스트 생성, CI 실패 로그 분석 및 수정 PR 제안을 자동화합니다.
- **실전/시험 함정**: 에이전트가 만든 패치를 인간 검토 없이 `main`에 자동 머지하거나 Fork PR에서 API 키 시크릿을 노출하지 않도록 최소 권한을 강제해야 합니다.

### 4.17 Parallel Git Worktrees (`claude -w`)
- **핵심 정의**: 하나의 `.git` 저장소를 공유하면서도 브랜치별로 완전히 분리된 작업 디렉토리를 생성해 여러 Claude Code 세션을 충돌 없이 병렬 실행하는 기법입니다.
- **동작 원리 / 실무 패턴**: 기능 A 구현, 버그 B 핫픽스, 실험적 리팩토링 C를 각기 다른 Worktree에서 동시 진행한 뒤 검증된 브랜치만 순차 머지하고 정리(`git worktree remove`)합니다.
- **실전/시험 함정**: 동일 작업 폴더에 여러 에이전트를 동시에 띄우면 서로 파일 편집과 `git status`를 덮어써 코드가 파손됩니다.

### 4.18 Claude Agent SDK (Python / TypeScript)
- **핵심 정의**: Claude Code의 파일 편집·쉘·검색·MCP·서브에이전트·세션 복구(`resume`)·Hook 에이전트 런타임을 백엔드 애플리케이션 코드 안에 직접 임베딩하는 공식 SDK입니다.
- **동작 원리 / 실무 패턴**: `query()` 스트리밍 인터페이스와 `canUseTool` 프로그래밍 승인 콜백을 통해 SRE 자동화, 자율 QA, 엔터프라이즈 코딩 에이전트 제품을 구축합니다.
- **실전/시험 함정**: 단순 텍스트 생성/분류 API에는 경량 **Messages API** 가 훨씬 빠르고 단순하므로, 자율적 도구 루프·파일/터미널 작업이 필요할 때 Agent SDK를 선택합니다.

### 4.19 Session Resume & Transcript Continuity (`--resume` / `--continue`)
- **핵심 정의**: 이전 대화 또는 Headless 실행에서 발급된 `session_id`를 기반으로 컨텍스트와 작업 이력을 그대로 이어받아 재개하는 기능입니다.
- **동작 원리 / 실무 패턴**: 장기 리팩토링 중단 후 복귀하거나, CI 파이프라인 1단계 분석 결과를 2단계 수정 에이전트가 `resume`으로 이어받을 때 활용합니다.
- **실전/시험 함정**: 전혀 다른 주제 작업에 이전 세션을 `resume`하면 불필요한 과거 컨텍스트로 인해 정확도와 캐시 효율이 떨어집니다.

### 4.20 Sandboxing & Least-Privilege Execution
- **핵심 정의**: Claude Code의 `Bash` 실행과 파일/네트워크 접근을 OS 수준 샌드박스(파일시스템 쓰기 격리 · 허용 도메인 네트워크 필터링)로 감싸 무단 변경과 데이터 유출을 방지하는 보안 아키텍처입니다.
- **동작 원리 / 실무 패턴**: `.claude/settings.json`의 `deny` 규칙 및 `PreToolUse` Hook과 결합해 다중 방어(Defense-in-Depth)를 구성합니다.
- **실전/시험 함정**: 샌드박스나 백업 없이 프로덕션 서버·루트 파일시스템에서 무제한 자동 승인 모드를 실행하는 것은 절대 금물입니다.


### 4.21 `CLAUDE.local.md` & `@import` Modularization
- **핵심 정의**: Git에 커밋하지 않는 프로젝트별 개인 오버라이드 메모리(`CLAUDE.local.md`)와, 거대한 `CLAUDE.md`를 주제별 파일로 쪼개 연결하는 `@path/to/file.md` 임포트 구문입니다.
- **동작 원리 / 실무 패턴**: 로컬 포트·테스트 계정 등 개인 설정은 `.gitignore` 처리된 `CLAUDE.local.md`에 두고, 팀 공유 아키텍처 세부 문서는 `@docs/testing.md` 형태로 모듈화합니다.
- **실전/시험 함정**: 팀 공유 `./CLAUDE.md`에 개인 로컬 경로(`/Users/alice/...`)를 적으면 다른 팀원 환경에서 에이전트가 혼란을 겪습니다.

### 4.22 `settings.local.json` vs `settings.json`
- **핵심 정의**: 프로젝트 팀 전체와 Git으로 공유하는 `.claude/settings.json`과 개인 개발자 머신에만 유지하는 `.claude/settings.local.json`의 설정 분리 구조입니다.
- **동작 원리 / 실무 패턴**: 공통 `deny` 보안 규칙·공식 테스트 `allow`·공유 `Hooks`는 `settings.json`에 두고, 개인 실험용 허용 규칙은 `settings.local.json`에 둡니다.
- **실전/시험 함정**: 개인 편의를 위해 `settings.json`의 공통 `deny` 규칙을 약화시켜 커밋하면 팀 전체 보안 가드레일이 무너집니다.

### 4.23 `--output-format json` & `stream-json`
- **핵심 정의**: Headless Mode(`claude -p`)에서 터미널 텍스트 대신 파이프라인이 즉시 파싱할 수 있는 구조화 JSON(최종 요약 또는 NDJSON 실시간 스트림)을 출력하는 옵션입니다.
- **동작 원리 / 실무 패턴**: `jq -r '.result'`로 최종 응답을 추출하고 `.session_id` 및 `.total_cost_usd`를 로깅·모니터링 대시보드에 연동합니다.
- **실전/시험 함정**: CI 스크립트가 사람이 읽는 컬러 텍스트 출력을 정규식으로 파싱하면 포맷 변경 시 파이프라인이 깨지므로 반드시 `--output-format json`을 사용합니다.

### 4.24 `--max-turns` & `--max-budget-usd`
- **핵심 정의**: 자율 에이전트 루프의 최대 추론/도구 왕복 횟수(`--max-turns`)와 단일 실행당 최대 API 지출 상한(`--max-budget-usd`)을 제한하는 비용·안전 가드레일입니다.
- **동작 원리 / 실무 패턴**: CI/CD 자동화나 Agent SDK 백엔드 워커에서 해결 불가능한 에러로 무한 수정 루프에 빠졌을 때 비용 폭발과 러너 타임아웃을 강제 종료합니다.
- **실전/시험 함정**: 무인 에이전트를 예산/턴 제한 없이 프로덕션에 배포하는 것은 FinOps 관점에서 치명적 리스크입니다.

### 4.25 `canUseTool` Callback (Agent SDK)
- **핵심 정의**: Claude Agent SDK(Python/TypeScript)에서 에이전트가 도구를 실행하기 직전 애플리케이션 코드가 프로그래밍 방식으로 허용·차단·인자 수정을 결정하는 훅 콜백입니다.
- **동작 원리 / 실무 패턴**: 웹 UI를 통해 사용자에게 실시간 승인 모달을 띄우거나, 테넌트 DB 접근 권한을 런타임에 동적 검증할 때 사용합니다.
- **실전/시험 함정**: `bypassPermissions` 모드 대신 프로덕션 멀티테넌트 앱에서는 `canUseTool` 콜백으로 테넌트 경계를 강제해야 합니다.
