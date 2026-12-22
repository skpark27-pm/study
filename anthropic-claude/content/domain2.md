# Domain 2: Building with the Claude API (25%)

> **핵심 목표**: Anthropic Academy의 핵심 개발자 트랙인 *Building with the Claude API* 를 프로덕션 수준으로 마스터합니다. **Stateless Messages API & SSE Streaming**, 50% 비용 절감 **Message Batches API**, 클라이언트 주도 **Tool Use 루프 & `tool_choice`**, 문법 수준의 100% 스키마 보장 **Structured Outputs(`output_config.format` & `strict: true`)**, 최대 90% 입력 비용을 절감하는 **Prompt Caching(5분/1시간 TTL)**, 그리고 **Extended Thinking(Signature 보존) · Native Citations · PDF/Files API** 를 Python/TypeScript SDK 코드와 함께 깊이 있게 다룹니다.

---

## 1. Messages API · Streaming · Message Batches & 모델 라우팅

### 1.1 Stateless Messages API와 `stop_reason` 상태 머신

Anthropic Messages API(`POST /v1/messages`)는 OpenAI Assistants API나 스레드 기반 API와 달리 **완전한 Stateless(무상태)** 입니다. 서버는 이전 대화를 기억하지 않으므로, 클라이언트 애플리케이션이 매 턴 `user`와 `assistant`가 엄격히 교대(Alternating)하는 전체 `messages` 배열을 전송해야 합니다.

* **핵심 파라미터 구조**:
  * `model`: 사용할 Claude 모델 ID (예: `claude-opus-4-20250514`, `claude-sonnet-4-20250514`, `claude-haiku-4-5-20251001` 등 최신 스냅샷 ID)
  * `max_tokens`: **필수(Required)** 파라미터. 생성할 최대 출력 토큰 상한(컨텍스트 한도가 아니라 응답 길이 상한).
  * `system`: `messages` 배열 내부가 아닌 최상위 파라미터로 전달하는 시스템 지시(문자열 또는 `cache_control` 포함 블록 리스트).
  * `messages`: `[{"role": "user", "content": ...}, {"role": "assistant", "content": ...}]`.

| `response.stop_reason` 값 | 의미 | 프로덕션 애플리케이션이 취해야 할 다음 액션 |
| :--- | :--- | :--- |
| **`end_turn`** | 모델이 자연스럽게 답변을 완료함 | 최종 `text` 블록을 사용자에게 반환하고 턴 종료 |
| **`tool_use`** | 모델이 하나 이상의 도구를 호출하고자 중단함 | 응답 내 모든 `tool_use` 블록을 로컬 실행한 뒤 `tool_result`를 `user` 메시지로 재전송 |
| **`max_tokens`** | 지정한 `max_tokens` 상한에 도달해 출력이 잘림 | `max_tokens`를 늘려 재시도하거나, 잘린 응답을 컨텍스트로 이어 생성(Continuation) |
| **`stop_sequence`** | 개발자가 지정한 `stop_sequences` 문자열을 만나 중단됨 | 중단 시퀀스 기준 후속 파싱 및 워크플로우 분기 처리 |
| **`pause_turn`** | 서버 측 장기 실행 도구가 턴 제한에 걸려 일시 정지함 | 반환된 `assistant` 콘텐츠를 그대로 포함해 후속 API 호출로 작업 재개 |
| **`refusal`** | 안전 정책상 요청을 거부함 | 사용자에게 안전한 안내 메시지 반환 (재시도 루프 금지) |

### 1.2 SSE Streaming (`client.messages.stream`) 구현

긴 코드 생성이나 Extended Thinking처럼 응답 완료까지 수십 초~수 분이 걸리는 요청은 동기 HTTP 호출 시 게이트웨이 타임아웃 위험이 크고 체감 지연(TTFT)이 나빠집니다. 공식 SDK의 스트리밍 헬퍼를 사용하는 것이 정석입니다.

```python
import anthropic

client = anthropic.Anthropic()

with client.messages.stream(
    model="claude-sonnet-4-20250514",
    max_tokens=4096,
    system="간결한 한국어 기술 아키텍트로 답변하세요.",
    messages=[{"role": "user", "content": "Prompt Caching과 Batch API의 결합 전략을 설명해줘."}],
) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)

    # 스트림 종료 후 완전한 Message 객체(usage, stop_reason, tool_use 블록 포함) 확보
    final_message = stream.get_final_message()
    print(f"\n[Tokens] in={final_message.usage.input_tokens}, out={final_message.usage.output_tokens}")
```

* **SSE 이벤트 순서**: `message_start` → (`content_block_start` → `content_block_delta` × N → `content_block_stop`) × M → `message_delta`(최종 `stop_reason`, 누적 `output_tokens`) → `message_stop`. (중간에 `ping` 이벤트와 오류 시 `error` 이벤트 발생 가능)

### 1.3 Message Batches API (비동기 대량 처리 & 50% 비용 절감)

실시간 대기 사용자가 없는 오프라인 대량 작업(수천~수만 건 문서 요약, 야간 프롬프트 Eval, 대규모 RAG 메타데이터 태깅)에는 **Message Batches API** 를 사용합니다.

* **비용 및 SLA 특성**:
  * 입력 및 출력 토큰 단가 **일괄 50% 할인** (Prompt Caching과 중복 결합 시 추가 절감 가능!).
  * 단일 배치당 최대 100,000건(또는 256MB) 요청을 `custom_id`와 함께 제출.
  * 대부분의 배치는 1시간 이내, 최대 **24시간 이내** 완료 보장. 완료 후 `.results_url`에서 JSONL 스트림으로 결과 회수.

```python
batch = client.messages.batches.create(
    requests=[
        {
            "custom_id": "doc-eval-001",
            "params": {
                "model": "claude-haiku-4-5-20251001",
                "max_tokens": 512,
                "messages": [{"role": "user", "content": "다음 문서를 3줄 요약하세요..."}],
            },
        },
        {
            "custom_id": "doc-eval-002",
            "params": {
                "model": "claude-haiku-4-5-20251001",
                "max_tokens": 512,
                "messages": [{"role": "user", "content": "다음 고객 티켓의 긴급도를 분류하세요..."}],
            },
        },
    ]
)
print("Batch ID:", batch.id, "Status:", batch.processing_status)
```

---

## 2. Tool Use (Function Calling) & Structured Outputs

### 2.1 Client-Side Tool Use 루프의 엄격한 규약

Claude의 기본 Tool Use는 서버가 자동으로 함수를 실행해 주는 것이 아니라, **"Claude가 호출 의도(`tool_use`)를 JSON으로 반환 → 개발자 앱이 실제 실행 → 실행 결과(`tool_result`)를 다시 Claude에게 전달"** 하는 클라이언트 주도 루프입니다.

```python
import json
import anthropic

client = anthropic.Anthropic()

tools = [
    {
        "name": "get_order_status",
        "description": "주문 번호(예: ORD-1024)로 현재 배송 상태와 결제 금액을 조회합니다. 사용자가 주문 상태를 물을 때 사용하세요.",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "ORD-로 시작하는 주문 고유 ID"}
            },
            "required": ["order_id"],
            "additionalProperties": False,
        },
        "strict": True,  # 스키마 100% 준수 보장
    }
]

def run_agent(user_query: str):
    messages = [{"role": "user", "content": user_query}]

    while True:
        resp = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2048,
            tools=tools,
            messages=messages,
        )
        # 1) 반드시 assistant 응답 전체(content 블록 리스트)를 이력에 추가
        messages.append({"role": "assistant", "content": resp.content})

        if resp.stop_reason != "tool_use":
            return "".join(b.text for b in resp.content if b.type == "text")

        # 2) Parallel Tool Use 대응: 응답 내 모든 tool_use 블록을 처리해 단일 user 메시지로 반환
        tool_results = []
        for block in resp.content:
            if block.type == "tool_use":
                try:
                    # 실제 로컬/백엔드 함수 실행
                    result_data = {"order_id": block.input["order_id"], "status": "SHIPPED", "eta": "2026-12-24"}
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": json.dumps(result_data, ensure_ascii=False),
                    })
                except Exception as exc:
                    # 에러 발생 시에도 반드시 is_error=True와 함께 tool_result를 반환해야 함!
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": f"도구 실행 오류: {exc}",
                        "is_error": True,
                    })

        messages.append({"role": "user", "content": tool_results})
```

> **🎯 실전/시험 함정 (Tool Use 3대 400 Bad Request 원인)**:
> 1. `assistant` 메시지 안에 `tool_use` 블록이 N개 있으면, 바로 다음 `user` 메시지에는 **모든 N개의 `tool_use_id`에 대응하는 `tool_result` 블록이 빠짐없이, 그리고 텍스트 블록보다 먼저** 포함되어야 합니다.
> 2. Parallel Tool Use에서 2개 도구가 동시에 호출되었는데, 루프를 `break`해 1개 결과만 보내면 API 400 에러가 발생합니다.
> 3. 로컬 함수 실행 중 예외가 나면 그냥 넘기지 말고 **`"is_error": True`** 로 반환해야 Claude가 파라미터를 수정해 재시도하거나 사용자에게 실패를 안내할 수 있습니다.

### 2.2 `tool_choice` 4가지 모드 완벽 비교

| `tool_choice` 설정 | 동작 방식 | 주요 실전 용도 | Extended Thinking 호환 |
| :--- | :--- | :--- | :---: |
| **`{"type": "auto"}`** *(기본값)* | Claude가 도구를 쓸지 직접 텍스트로 답할지 자율 결정 | 일반 에이전트 대화 및 다중 도구 라우팅 | ✅ 지원 |
| **`{"type": "any"}`** | 제공된 `tools` 중 **반드시 하나 이상**의 도구를 호출하도록 강제 | 검색/조회 단계를 건너뛰고 추측 답변하는 것 방지 | ❌ 불가 (400 오류) |
| **`{"type": "tool", "name": "fn"}`** | 지정된 특정 도구 `fn`을 **반드시** 호출 | 정형화된 데이터 추출/분류 강제 (단일 도구 바인딩) | ❌ 불가 (400 오류) |
| **`{"type": "none"}`** | 도구 목록이 정의되어 있어도 **도구 호출을 금지**하고 텍스트만 생성 | 최대 턴 도달 후 도구 정의(캐시 유지)를 지우지 않고 최종 요약 강제 | ✅ 지원 |

* **Parallel Tool Use 비활성화**: 순차적 상태 의존성 때문에 한 번에 도구 1개만 호출하게 하려면 `tool_choice: {"type": "auto", "disable_parallel_tool_use": True}` 를 지정할 수 있습니다.

### 2.3 Structured Outputs (`output_config.format` & `strict: true`)

과거에는 프롬프트에 `"JSON만 출력하세요"`라고 적고 Assistant Prefill과 정규식 추출에 의존했지만, 프로덕션에서는 1%의 파싱 실패도 장애가 됩니다. Anthropic **Structured Outputs** 는 **문법 제약 디코딩(Constrained Decoding)** 으로 토큰 샘플링 단계에서 스키마 위반 토큰의 생성 확률을 원천 차단합니다.

1. **JSON Outputs (`output_config.format`)**: 최종 텍스트 응답 자체가 지정한 JSON Schema를 100% 준수하도록 보장합니다.
2. **Strict Tool Use (`"strict": true`)**: 도구 정의에 `"strict": true`를 추가하면 Claude가 생성하는 `tool_use.input` 인자가 `input_schema`(타입, 필수 필드, `enum`, `additionalProperties: false`)를 100% 준수합니다.

```typescript
import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic();

const response = await client.messages.create({
  model: "claude-sonnet-4-20250514",
  max_tokens: 1024,
  messages: [{ role: "user", content: "인보이스 #INV-2026-88 금액 $420.50 (납부 완료) 추출해줘." }],
  output_config: {
    format: {
      type: "json_schema",
      schema: {
        type: "object",
        properties: {
          invoice_id: { type: "string" },
          amount_usd: { type: "number" },
          status: { type: "string", enum: ["PAID", "PENDING", "OVERDUE"] },
        },
        required: ["invoice_id", "amount_usd", "status"],
        additionalProperties: false,
      },
    },
  },
});
// JSON.parse(response.content[0].text) 는 스키마 위반 없이 항상 안전하게 파싱됨
```

### 2.4 Tool Search & Deferred Tool Loading (대규모 도구 카탈로그)

엔터프라이즈 에이전트가 GitHub, Jira, Slack, Postgres, Salesforce 등 수십 개 MCP 서버(총 100~300개 도구)를 연결하면, 도구 스키마 정의 JSON만으로 매 턴 30K~50K 토큰이 소모되고 유사 도구 간 혼동이 발생합니다.
* **해결책 (`defer_loading: true`)**: 자주 쓰는 3~5개 핵심 도구만 기본 로드하고, 나머지 롱테일 도구는 `defer_loading: true`로 표시한 뒤 **Tool Search 도구**를 제공합니다. Claude가 필요할 때 키워드/정규식으로 관련 도구를 검색하면 해당 도구의 스키마만 온디맨드로 컨텍스트에 동적 적재되어 토큰과 오류율을 대폭 낮춥니다.

---

## 3. Prompt Caching & Token Economics (토큰 경제학)

### 3.1 Prefix Caching 원리와 비용 구조

Claude의 Prompt Caching은 요청의 **정확한 접두사(Exact Prefix Match)** 를 메모리에 저장해 두고, 후속 요청의 앞부분이 동일하면 사전 연산된 KV Cache를 재사용하는 기술입니다.

| 과금 항목 | 5분 TTL (기본 `ephemeral`) | 1시간 TTL (`ttl: "1h"`) | 핵심 의미 |
| :--- | :---: | :---: | :--- |
| **Cache Write (최초 생성)** | 기본 입력 단가의 **1.25x** | 기본 입력 단가의 **2.0x** | 캐시 미스 시 1회 지불 (유료 쓰기) |
| **Cache Read (적중 재사용)** | 기본 입력 단가의 **0.10x (90% 할인!)** | 기본 입력 단가의 **0.10x (90% 할인!)** | 적중 시 입력 비용 90% 절감 + TTFT 대폭 단축 |
| **TTL 갱신 규칙** | 캐시 히트마다 **5분 자동 연장** | 캐시 히트마다 **1시간 자동 연장** | 활발한 대화에서는 5분 TTL만으로 무제한 유지 가능 |
| **손익분기점 (Break-even)** | 1회 Write + 1회 Read = 1.35x vs 2.0x (**2번째 호출부터 이득**) | 1회 Write + 2회 Read = 2.2x vs 3.0x (**3번째 호출부터 이득**) | 1회성 단발 프롬프트에 캐시를 켜면 오히려 25~100% 손해! |

### 3.2 Cache Breakpoint 평가 순서와 멀티턴 에이전트 패턴

Anthropic API는 항상 다음 순서로 캐시 접두사를 검사합니다:
**`1. tools` → `2. system` → `3. messages`**

```python
response = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=1024,
    tools=static_tools,  # 1순위: 마지막 tool에 cache_control을 두면 tools 전체 캐싱
    system=[
        {
            "type": "text",
            "text": huge_static_system_and_codebase_docs,  # 1,024+ 토큰 이상
            "cache_control": {"type": "ephemeral"},        # 브레이크포인트 1
        }
    ],
    messages=[
        # 이전 대화 이력...
        {"role": "user", "content": [{"type": "text", "text": "1턴 질문", "cache_control": {"type": "ephemeral"}}]},
        {"role": "assistant", "content": "1턴 답변..."},
        # 최신 질문 (동적)
        {"role": "user", "content": "2턴 최신 질문"},
    ],
)
```

> **🎯 실전/시험 함정 (캐시 무효화 3대 주범)**:
> 1. **동적 문자열의 상단 삽입**: `system` 프롬프트 첫 줄에 `현재 시각: 2026-12-22T16:50:12` 또는 `request_id`를 넣으면 매 요청 접두사가 달라져 **하위 모든 캐시 브레이크포인트가 100% 미스(Cache Miss)** 납니다. 동적 변수는 반드시 맨 마지막 `user` 메시지에 두세요.
> 2. **도구 배열 순서 변경**: 매 턴 `tools` 리스트를 Set이나 무작위 순서로 직렬화하면 1순위 `tools` 접두사가 깨져 전체 캐시가 무효화됩니다.
> 3. **최소 토큰 임계치 미달**: 모델 티어별 최소 캐시 토큰 수(예: Sonnet/Opus 1,024~2,048+ 토큰, Haiku 4,096 토큰 등) 미만 블록에 `cache_control`을 걸면 캐시가 생성되지 않습니다.

### 3.3 Token Counting API (`messages.count_tokens`)

프로덕션에서 컨텍스트 초과(`prompt is too long`)를 미리 막고 비용을 예측하려면 문자 수 추측(`len(text)/4`) 대신 공식 무료 카운팅 API를 호출합니다.
```python
count = client.messages.count_tokens(
    model="claude-sonnet-4-20250514",
    tools=tools,
    system=system_prompt,
    messages=messages,
)
print(f"정확한 입력 토큰: {count.input_tokens}")
```

---

## 4. Extended Thinking · Multimodal · Native Citations & Files API

### 4.1 Extended Thinking과 `signature` 보존 규약

Extended Thinking은 Claude가 최종 답변이나 도구 호출을 내놓기 전, 내부적으로 깊게 사고·가설 검증·백트래킹을 수행하는 추론 모드입니다.

* **필수 제약 조건**:
  1. `budget_tokens`는 최소 **1,024 토큰** 이상이어야 하며, 반드시 **`max_tokens > budget_tokens`** 여야 합니다(예: `budget_tokens=8000`, `max_tokens=16000`).
  2. Extended Thinking 활성화 시 `temperature`, `top_k`, `forced tool_choice(any/specific)` 등 일부 샘플링·강제 파라미터는 사용할 수 없습니다.
  3. **Interleaved Thinking**: 에이전트가 도구를 한 번 호출하고 결과를 받은 뒤, 다음 행동 전 다시 `thinking` 블록으로 결과를 반추하며 추론하는 고성능 에이전트 패턴입니다.
  4. **암호화 `signature` 보존 필수**: Tool Use 루프에서 Claude가 `thinking` 또는 `redacted_thinking` 블록을 반환하면, 다음 턴 `assistant` 메시지에 해당 블록과 **`signature` 필드를 한 글자도 수정·삭제하지 않고 원형 그대로** 다시 돌려보내야 합니다.

```python
# 올바른 Extended Thinking + Tool Use 이력 보존
resp = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=16000,
    thinking={"type": "enabled", "budget_tokens": 8000},
    tools=tools,
    messages=messages,
)
# resp.content 에는 [ThinkingBlock(thinking=..., signature="..."), ToolUseBlock(...)] 가 순서대로 들어있음
# 절대 thinking 블록을 필터링해 버리지 말고 통째로 append!
messages.append({"role": "assistant", "content": resp.content})
```

### 4.2 Native Citations API (`citations: {"enabled": true}`)

RAG나 문서 QA에서 Claude가 어떤 문장의 어느 페이지·어느 글자 범위에서 근거를 가져왔는지 100% 신뢰할 수 있는 메타데이터로 받고 싶을 때 사용합니다.
* `user` 메시지 내 `document` 블록에 `"citations": {"enabled": true}`를 켜면, 응답 텍스트 블록들이 `citations` 배열(`cited_text`, `document_index`, `start_char_index`/`start_page_number` 등)을 포함해 반환됩니다.
* 프롬프트로 직접 인용문을 복사하게 하는 것보다 **출력 토큰이 적게 들고 인용 문구 왜곡(Misquotation)이 발생하지 않는** 결정적 이점이 있습니다.

### 4.3 Native PDF, Vision & Files API

* **Native PDF 처리**: `type: "document"` 블록으로 PDF(Base64, URL, 또는 `file_id`)를 전달하면 Claude가 텍스트 추출기(OCR)에 의존하지 않고 **페이지별 텍스트 + 차트/표/다이어그램 시각 정보**를 동시에 이해합니다.
* **이미지 최적화**: 이미지 장변이 `1568px`을 초과하면 API가 내부적으로 축소하므로, 클라이언트가 전송 전 **장변 1568px 이하(총 약 1,600 토큰 이내)** 로 리사이징하면 대역폭과 TTFT를 크게 절감할 수 있습니다.
* **Files API**: 동일 대용량 PDF·이미지를 여러 세션이나 반복 호출에서 재사용할 때 매번 수 MB Base64로 전송하지 않고 `client.beta.files.upload()`로 1회 업로드 후 `file_id`만 참조해 네트워크 오버헤드를 제거합니다.


---

## 5. 심층 실전 랩: Prompt Caching + Extended Thinking + Citations 통합 아키텍처

엔터프라이즈 법률/기술 문서 분석기에서 **Prompt Caching(90% 절감)**, **Extended Thinking(고난도 추론 + Signature 보존)**, **Native Citations(정밀 출처)** 를 한꺼번에 결합할 때 반드시 지켜야 하는 API 패턴입니다.

```python
import anthropic

client = anthropic.Anthropic()

def analyze_contract_with_thinking(contract_pdf_b64: str, question: str, tools: list):
    # 1) 캐시 평가 순서: tools -> system -> messages
    #    가장 크고 변하지 않는 PDF 문서 블록을 첫 번째 user 메시지 상단에 두고 cache_control 지정
    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "document",
                    "source": {
                        "type": "base64",
                        "media_type": "application/pdf",
                        "data": contract_pdf_b64,
                    },
                    "title": "Enterprise_MSA_2026.pdf",
                    "citations": {"enabled": True},
                    "cache_control": {"type": "ephemeral"},  # 5분 TTL (장기 세션이면 {"type": "ephemeral", "ttl": "1h"})
                },
                {
                    "type": "text",
                    "text": question,  # 동적 질문은 캐시 브레이크포인트 뒤쪽에 배치!
                },
            ],
        }
    ]

    while True:
        resp = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=16000,
            thinking={"type": "enabled", "budget_tokens": 6000},  # max_tokens > budget_tokens 필수!
            tools=tools,
            tool_choice={"type": "auto"},  # Thinking 활성화 시 any/specific 강제 불가 -> auto 사용
            messages=messages,
        )

        # 캐시 hit/miss 모니터링
        usage = resp.usage
        print(
            f"[Usage] input={usage.input_tokens}, "
            f"cache_write={getattr(usage, 'cache_creation_input_tokens', 0)}, "
            f"cache_read={getattr(usage, 'cache_read_input_tokens', 0)}, "
            f"output={usage.output_tokens}"
        )

        # Thinking 블록과 signature를 변형 없이 그대로 assistant 이력에 저장
        messages.append({"role": "assistant", "content": resp.content})

        if resp.stop_reason != "tool_use":
            # Native Citations 추출 예시
            for block in resp.content:
                if block.type == "text":
                    print("답변:", block.text)
                    for cite in getattr(block, "citations", []) or []:
                        print(f"  ↳ 출처 p.{getattr(cite, 'start_page_number', '?')}: {cite.cited_text}")
            return resp

        # Parallel Tool Use 처리
        tool_results = []
        for block in resp.content:
            if block.type == "tool_use":
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": execute_tool_safely(block.name, block.input),
                })
        messages.append({"role": "user", "content": tool_results})
```

### 5.1 Prompt Caching TTL 손익분기 & 비용 시뮬레이션

100K 토큰의 사내 규정집에 대해 분당 또는 시간당 질의가 들어올 때의 비용 비교입니다 (기본 입력 단가를 `1.0x` 로 정규화).

| 호출 패턴 | 캐시 미사용 (1.0x) | 5분 TTL (`Write 1.25x / Read 0.1x`) | 1시간 TTL (`Write 2.0x / Read 0.1x`) | 최적 선택 |
| :--- | :---: | :---: | :---: | :--- |
| **단발 1회 호출 후 종료** | `1.00x` | `1.25x` (+25% 손해) | `2.00x` (+100% 손해) | **캐시 끄기** |
| **3분 내 10턴 에이전트 루프** | `10.00x` | `1.25 + 9×0.1 = 2.15x` (**78.5% 절감**) | `2.00 + 9×0.1 = 2.90x` | **5분 TTL** (최고 ROI) |
| **20분 간격으로 하루 6회 질의** | `6.00x` | 매번 만료 → `6×1.25 = 7.50x` (손해!) | `2.00 + 5×0.1 = 2.50x` (**58.3% 절감**) | **1시간 TTL** |

---

## 6. Domain 2 고빈도 실전/시험 오답 패턴 6선

1. **"`max_tokens`를 4,096으로 두고 `budget_tokens`를 4,096으로 설정한다" → ❌ 오답**: `max_tokens`는 Thinking 토큰과 최종 텍스트 출력 토큰의 합산 상한이므로 반드시 `max_tokens > budget_tokens` 여야 API가 수락합니다.
2. **"Extended Thinking이 켜진 상태에서 `tool_choice: {"type": "tool", "name": "extract"}` 로 특정 도구를 강제한다" → ❌ 오답**: Thinking 모드에서는 도구 강제(`any` 또는 특정 `tool`)가 허용되지 않으므로 `auto` 또는 `none`을 써야 합니다.
3. **"Parallel Tool Use로 3개 도구가 호출됐을 때 각각의 결과를 3개의 `user` 메시지로 따로 보낸다" → ❌ 오답**: `assistant` 턴의 모든 `tool_use`에 대한 `tool_result`는 **단일 `user` 메시지의 `content` 배열** 안에 모두 함께 담아 전송해야 합니다.
4. **"대규모 사내 배치 처리 비용을 줄이려고 Message Batches API를 실시간 웹 채팅 API 뒤에 연결한다" → ❌ 오답**: Batches API는 50% 할인을 주지만 비동기(최대 24시간 SLA)이므로 실시간 응답이 필요한 동기 채팅에는 부적합합니다.
5. **"토큰 예산을 체크하기 위해 `len(prompt_text) // 4` 공식을 프로덕션 게이트로 사용한다" → ❌ 오답**: 한국어, 소스코드, JSON, PDF, 이미지, 도구 정의는 문자당 토큰 비율이 크게 다르므로 무료 공식 API인 `client.messages.count_tokens()`를 호출해야 합니다.
6. **"도구 실행 시 예외가 나면 `tool_result`를 생략하고 에러 로그만 출력한 뒤 다음 질문을 보낸다" → ❌ 오답**: `tool_use_id`에 대응하는 `tool_result`가 없으면 즉시 400 Bad Request가 발생하므로 반드시 `"is_error": True` 플래그와 에러 원인을 담아 회신해야 합니다.
