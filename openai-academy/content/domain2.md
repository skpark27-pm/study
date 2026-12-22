# Domain 2: Applied AI Workflows & Responses API (25%)

> **핵심 목표**: OpenAI Developer Platform의 차세대 핵심 인터페이스인 **Responses API**, 호스티드 내장 도구(`web_search`, `file_search`, `code_interpreter`, `computer_use`), `strict: true` **Function Calling**, **Prompt Caching**(1,024+ 프리픽스 50% 절감), **Batch API**(24시간 비동기 50% 절감), **Realtime API**(WebRTC/WebSocket 초저지연 음성), 그리고 **Prompt Chaining / Parallel Fan-Out / Evaluator-Optimizer** 워크플로우 설계 패턴을 완벽히 정복합니다.

---

## 1. Responses API 아키텍처와 상태 관리(Stateful Workflows)

### 1.1 Chat Completions API vs Responses API: 왜 전환하는가?

오랫동안 표준이었던 **Chat Completions API**(`/v1/chat/completions`)는 무상태(Stateless) 텍스트·도구 교환에는 간결했지만, 현대적인 멀티스텝 에이전트 워크플로우에서는 매 턴마다 전체 대화 배열을 다시 직렬화해 보내야 하고, 검색/코드 실행/파일 검색 도구를 개발자가 일일이 외부 호스팅해야 하며, 추론 모델의 중간 추론 상태(`reasoning` items)를 이어받기 어렵다는 한계가 있었습니다.

**Responses API (`/v1/responses`)** 는 Chat Completions의 단순성과 과거 Assistants API의 내장 도구·상태 관리 장점을 하나로 통합한 OpenAI의 최신 표준 API입니다.

| 비교 항목 | Chat Completions API (`/v1/chat/completions`) | Responses API (`/v1/responses`) |
| :--- | :--- | :--- |
| **핵심 설계 철학** | 무상태(Stateless) 메시지 배열 기반 단일 턴/수동 루프 | **에이전틱 워크플로우 통합 표면** (단일 호출 내 다중 도구·추론·출력 아이템 생성) |
| **대화 상태 관리** | 클라이언트가 전체 `messages[]`를 매 턴 재전송 | `previous_response_id` 또는 Conversations 리소스로 서버 측 상태 체이닝 지원 (또는 수동 관리 선택 가능) |
| **호스티드 내장 도구** | 미지원 (모든 도구를 개발자가 직접 구현·호스팅) | **`web_search` · `file_search` · `code_interpreter` · `computer_use`** 네이티브 지원 |
| **구조화 출력 파라미터** | `response_format={"type": "json_schema", ...}` | `text={"format": ...}` 및 `client.responses.parse(text_format=...)` |
| **스트리밍 모델** | 원시 텍스트 청크(`choices[0].delta`) 파싱 | **시맨틱 이벤트 스트리밍** (`response.output_text.delta`, `response.web_search_call.completed` 등) |
| **적합 선택 기준** | 멀티 LLM 프로바이더 추상화 래퍼 유지, 단순 단일 턴 텍스트 생성 | **신규 OpenAI API 워크플로우, 내장 RAG/웹검색, 추론 모델 멀티턴, Agents SDK 백엔드** |

### 1.2 `previous_response_id` 서버 상태 체이닝과 `store=False`(ZDR) 트레이드오프

Responses API에서는 직전 응답의 ID(`resp_...`)만 `previous_response_id`로 넘기면, 서버가 이전 대화 이력·도구 호출 결과·추론 아이템(Reasoning Items)을 자동으로 연결해 다음 턴을 처리합니다.

```python
from openai import OpenAI

client = OpenAI()

# 1턴: 초기 질의 및 서버 상태 저장 (기본값 store=True)
turn1 = client.responses.create(
    model="gpt-4o",
    instructions="당신은 클라우드 비용 최적화 전문가입니다.",
    input="AWS NAT Gateway 데이터 전송 비용이 폭증할 때 1차 원인 2가지만 알려주세요.",
)

# 2턴: 전체 대화 배열을 재전송하지 않고 previous_response_id만 전달!
turn2 = client.responses.create(
    model="gpt-4o",
    previous_response_id=turn1.id,
    input="방금 말한 두 번째 원인에 대해 S3 Gateway Endpoint로 해결하는 CLI 예시를 보여주세요.",
)
print(turn2.output_text)
```

> **🎯 실전/시험 핵심 함정 (`store=False` / Zero Data Retention)**: 금융·의료 등 엄격한 규제 때문에 **Zero Data Retention(ZDR)** 또는 `store=False` 옵션을 켠 환경에서는 OpenAI 서버가 응답 페이로드를 저장하지 않으므로 **`previous_response_id` 체이닝이 작동하지 않습니다(404/조회 불가)**. ZDR 환경에서는 반드시 클라이언트/애플리케이션 측 DB에서 대화 이력을 관리해 `input` 리스트로 전달하고, 추론 모델 연속 호출 시에는 암호화된 추론 아이템(`encrypted_content`)을 클라이언트가 함께 왕복시켜야 합니다.

### 1.3 시맨틱 스트리밍(Semantic SSE Streaming) 패턴

추론 모델(`o3`)이나 `web_search`를 결합한 호출은 최종 완료까지 5~15초가 걸릴 수 있습니다. `stream=True`를 켜고 이벤트 타입(`event.type`)별로 분기하면 사용자에게 실시간 진행 상태("웹 검색 중..." → 실시간 토큰 스트리밍)를 제공해 체감 대기 시간을 크게 낮출 수 있습니다.

```python
stream = client.responses.create(
    model="gpt-4o",
    tools=[{"type": "web_search"}],
    input="2026년 기준 OpenAI Prompt Caching 최소 토큰 조건을 공식 문서에서 확인해 요약해줘.",
    stream=True,
)

for event in stream:
    if event.type == "response.web_search_call.in_progress":
        print("\n[상태] 웹 검색 실행 중...", flush=True)
    elif event.type == "response.output_text.delta":
        print(event.delta, end="", flush=True)
    elif event.type == "response.completed":
        print(f"\n\n[완료] 총 토큰: {event.response.usage.total_tokens}")
```

---

## 2. Function Calling · Built-in Tools & RAG 파이프라인

Responses API의 가장 강력한 무기는 **개발자가 직접 호스팅하는 Custom Function Calling** 과 **OpenAI가 관리·실행하는 Built-in Tools** 를 하나의 `tools` 배열 안에서 매끄럽게 혼합할 수 있다는 점입니다.

### 2.1 호스티드 Built-in Tools 4대장 정밀 비교

| Built-in Tool | 실행 주체 | 핵심 기능 및 강점 | 절대 피해야 할 오용(Anti-Pattern) |
| :--- | :--- | :--- | :--- |
| **`web_search`** | OpenAI 호스티드 | 실시간 공개 인터넷 검색, `allowed_domains` 도메인 화이트리스트, 사용자 지역(`user_location`) 설정, 자동 URL 출처 인용(Annotations) | **사내 비공개 인트라넷/DB 문서 조회를 기대하고 사용** (공개 웹만 검색 가능) |
| **`file_search`** | OpenAI 호스티드 | Vector Store 업로드 문서를 자동 청킹·임베딩·시맨틱+키워드 하이브리드 검색하고 파일 인용(File Citations) 반환 | **초단위 실시간 변하는 재고/주가 수치나 SQL 조인 집계**를 파일 재업로드로 해결하려 함 |
| **`code_interpreter`** | OpenAI 샌드박스 | 격리된 컨테이너에서 Python 코드를 실행해 정밀 수치 계산, CSV/Excel 데이터 분석, Matplotlib 차트/파일 생성 | **외부 인터넷 API 호출이나 영구 프로덕션 DB 접근** 용도로 기대 (샌드박스는 네트워크 격리) |
| **`computer_use`** | 모델-앱 루프 | 화면 스크린샷을 읽고 마우스 클릭·키보드 입력·스크롤 좌표를 생성해 공식 API가 없는 레거시 GUI/브라우저 조작 | **깔끔한 REST/GraphQL API가 이미 존재하는 현대 서비스**에 느리고 취약한 GUI 클릭 자동화 남용 |

```python
# Built-in Tools 조합 실전 예시: 사내 Vector Store + 허용 도메인 웹 검색 동시 활용
response = client.responses.create(
    model="gpt-4o",
    tools=[
        {
            "type": "file_search",
            "vector_store_ids": ["vs_enterprise_policies_001"],
            "max_num_results": 5,
        },
        {
            "type": "web_search",
            "filters": {"allowed_domains": ["platform.openai.com", "academy.openai.com"]},
        },
    ],
    input="사내 보안 가이드라인(file_search)과 최신 OpenAI API 정책(web_search)을 비교해 체크리스트를 만들어 주세요.",
)
print(response.output_text)
```

### 2.2 Custom Function Calling (`strict: true` & `call_id` 실행 루프)

사내 주문 데이터베이스 조회, 결제 취소 요청, Jira 티켓 생성처럼 외부 시스템과 상호작용해야 할 때는 Custom Function Tool을 정의합니다.

**핵심 실행 메커니즘 4단계**:
1. 애플리케이션이 `tools=[{"type": "function", "name": ..., "parameters": ..., "strict": True}]`를 모델에 전달합니다.
2. 모델은 함수를 **직접 실행하지 않고**, 호출이 필요한 함수명과 인자 JSON이 담긴 `function_call` 아이템(고유 `call_id` 포함)을 반환합니다.
3. 애플리케이션 백엔드 코드가 권한·파라미터를 검증한 뒤 실제 DB/API를 실행합니다.
4. 실행 결과를 `{"type": "function_call_output", "call_id": item.call_id, "output": json.dumps(result)}` 형태로 다시 API에 전달해 최종 자연어(또는 구조화) 응답을 생성합니다.

```python
import json
from openai import OpenAI

client = OpenAI()

tools = [
    {
        "type": "function",
        "name": "get_order_status",
        "description": "주문 ID로 현재 배송 상태와 환불 가능 여부를 조회합니다.",
        "strict": True,  # 파라미터 스키마 100% 강제
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "ORD-로 시작하는 10자리 주문 번호"},
                "include_tracking": {"type": "boolean"},
            },
            "required": ["order_id", "include_tracking"],
            "additionalProperties": False,
        },
    }
]


def handle_order_query(user_query: str) -> str:
    resp = client.responses.create(
        model="gpt-4o",
        tools=tools,
        input=[{"role": "user", "content": user_query}],
    )

    tool_outputs = []
    for item in resp.output:
        if item.type == "function_call" and item.name == "get_order_status":
            args = json.loads(item.arguments)
            # 실제 사내 DB/API 호출 시뮬레이션
            db_result = {
                "order_id": args["order_id"],
                "status": "DELIVERED",
                "eligible_for_return": True,
            }
            tool_outputs.append(
                {
                    "type": "function_call_output",
                    "call_id": item.call_id,
                    "output": json.dumps(db_result, ensure_ascii=False),
                }
            )

    if tool_outputs:
        final_resp = client.responses.create(
            model="gpt-4o",
            previous_response_id=resp.id,
            tools=tools,
            input=tool_outputs,
        )
        return final_resp.output_text

    return resp.output_text
```

> **🎯 실전/시험 함정**: 모델이 `function_call` 인자로 채운 값(예: `order_id`, `user_id`)을 검증 없이 그대로 DB 쿼리에 넣으면 **IDOR(부적절한 직접 객체 참조)** 보안 취약점이 발생합니다. 로그인한 사용자의 `session_user_id`는 절대 모델 도구 인자로 받지 말고 서버 세션에서 직접 강제 주입해 소유권을 검증하세요!

---

## 3. 대규모 비용·지연 FinOps 최적화: Prompt Caching · Batch API · Routing

AI 프로덕션 서비스가 파일럿에서 수십만 사용자 규모로 확장될 때 가장 먼저 부딪히는 병목은 **토큰 비용(Unit Economics)** 과 **Rate Limit(RPM/TPM)** 입니다.

### 3.1 Prompt Caching: 1,024+ 토큰 정적 Prefix 설계법

OpenAI의 **Prompt Caching**은 별도 유료 옵션을 켤 필요 없이 지원 모델에서 자동으로 작동하며, 반복되는 긴 프롬프트 접두사(Prefix)의 Key-Value(KV) 어텐션 상태를 캐싱해 **캐시 적중 입력 토큰 비용을 50% 이상 절감**하고 **Time-to-First-Token(TTFT) 지연시간을 대폭 단축**합니다.

* **동작 임계치**: 프롬프트 앞부분(Prefix)이 **최소 1,024 토큰 이상** 일치할 때 활성화되며, 이후 **128 토큰 단위**로 캐시 적중이 확장됩니다.
* **캐시 적중률 0%를 만드는 최악의 실수 (Cache Busting)**:
  ```python
  # [안티패턴] 가변 변수를 시스템 프롬프트 맨 앞에 배치 → 매 요청마다 Prefix가 달라져 캐시 0% 적중!
  bad_instructions = f"현재 시각: {datetime.now().isoformat()}\n사용자: {user_name}\n" + LONG_5000_TOKEN_RULES

  # [정석 패턴] 100% 정적인 규칙·도구 스키마·Few-Shot 예시를 맨 앞에 고정, 가변 데이터는 맨 뒤 user 메시지로!
  good_instructions = LONG_5000_TOKEN_RULES  # 정적 접두사 → 100% Prompt Caching 적중!
  good_user_input = f"현재 시각: {datetime.now().isoformat()}\n사용자: {user_name}\n질문: {query}"
  ```
* 확인 방법: API 응답의 `response.usage.input_tokens_details.cached_tokens` 값으로 실제 캐시 적중 토큰 수를 모니터링할 수 있습니다.

### 3.2 Batch API (`/v1/batches`): 비동기 대량 50% 할인

사용자가 브라우저 앞에서 실시간으로 응답을 기다리지 않는 백오피스 파이프라인에는 동기 API 대신 **Batch API**를 사용하는 것이 아키텍처의 정석입니다.

| 비교 항목 | 동기 API (`/v1/responses`) | Batch API (`/v1/batches`) |
| :--- | :--- | :--- |
| **토큰 단가** | 100% 표준 단가 | **50% 할인 (입력·출력 모두 절반 가격)** |
| **완료 SLA** | 밀리초 ~ 수초 실시간 | **24시간 이내 비동기 완료** (대부분 수십 분~수 시간 내 완료) |
| **Rate Limit 풀** | 실시간 API용 RPM/TPM 풀 소비 (429 충돌 위험) | **별도의 훨씬 거대한 배치 전용 대기열 풀(Enqueued Token Pool)** 사용 |
| **최적 유스케이스** | 실시간 챗봇, UI 코파일럿, 음성 에이전트 | 야간 리뷰 10만 건 감성 분류, 문서 대량 임베딩, 오프라인 Eval 대량 실행, 합성 데이터 생성 |

```python
# Batch API 3단계 표준 워크플로우 (JSONL 업로드 → 배치 생성 → 상태 폴링 & 결과 다운로드)
# 1) tasks.jsonl 각 줄 형식:
# {"custom_id": "req-001", "method": "POST", "url": "/v1/responses", "body": {"model": "gpt-4o-mini", "input": "..."}}

batch_file = client.files.create(file=open("tasks.jsonl", "rb"), purpose="batch")
batch_job = client.batches.create(
    input_file_id=batch_file.id,
    endpoint="/v1/responses",
    completion_window="24h",
    metadata={"pipeline": "nightly_ticket_classification"},
)
print("Batch ID:", batch_job.id, "Status:", batch_job.status)
```

### 3.3 Model Cascading Router & Rate Limit 복원력

1. **Model Tiering & Cascading**: 전체 트래픽을 단일 고가 모델로 보내지 마세요.
   - Tier 1 (`GPT-4o-mini`): 의도 분류, 스팸 필터링, 단순 FAQ 처리 (전체 트래픽의 70~80% 소화)
   - Tier 2 (`GPT-4o`): 일반 멀티모달·도구 호출·고객 응대
   - Tier 3 (`o3` / `o4-mini`): Tier 1/2 신뢰도가 낮거나 복합 논리·코드·법무 심사가 필요한 난제 에스컬레이션
2. **TPM 선점유 & Exponential Backoff + Jitter**:
   - OpenAI Rate Limiter는 요청 도착 시 `입력 토큰 + max_output_tokens` 추정치만큼 TPM 버킷을 먼저 차감합니다. 따라서 200토큰짜리 JSON 추출 요청에 습관적으로 `max_output_tokens=16384`를 지정하면 실제 사용량보다 훨씬 빨리 HTTP 429 한도에 부딪힙니다.
   - 429 에러 재시도 시 고정 대기(`time.sleep(1)`)는 모든 워커가 동시에 다시 몰리는 **Thundering Herd**를 일으키므로 반드시 **지수 백오프 + 랜덤 지터(Random Jitter)** 를 적용하세요.

---

## 4. Realtime API · 멀티모달 & 고급 워크플로우 패턴

### 4.1 Realtime API: 초저지연 Speech-to-Speech 음성 아키텍처

전통적인 음성 AI 파이프라인은 `Whisper(STT) → GPT-4o(LLM) → TTS` 3단계를 직렬로 거치면서 최소 2~4초의 부자연스러운 침묵이 발생하고, 사용자가 말하는 도중 끼어드는(Barge-in) 처리가 까다로웠습니다.

**OpenAI Realtime API**는 단일 모델이 오디오 입력을 직접 이해하고 오디오 출력을 직접 스트리밍하는 **Speech-to-Speech** 아키텍처를 **WebRTC** 또는 **WebSocket**으로 제공합니다.

| 연결 프로토콜 | 권장 사용처 | 인증 및 보안 주의사항 |
| :--- | :--- | :--- |
| **WebRTC** | **브라우저 · 모바일 클라이언트 직접 연결** (초저지연 UDP 기반 미디어 스트리밍, 에코 캔슬링/VAD 내장) | 클라이언트에 영구 `OPENAI_API_KEY`를 절대 배포하지 말고, **자체 백엔드에서 단기 수명 Ephemeral Client Secret을 발급**받아 클라이언트에 전달해야 함 |
| **WebSocket** | **서버-대-서버(Server-to-Server)** 연동 (예: Twilio/SIP 전화망 게이트웨이 백엔드 중계) | 서버 환경변수의 표준 API 키로 백엔드 간 보안 연결 유지 |

### 4.2 Vision 멀티모달 토큰 최적화 (`detail: "low"` vs `"high"`)

이미지 입력 시 `detail` 파라미터는 정확도와 토큰 비용을 직접 제어합니다.
- **`detail: "low"`**: 이미지를 512×512 저해상도로 축소해 **고정된 소량 토큰(모델별 약 85토큰 수준)** 만 소비합니다. 아이콘 판별, 상품 카테고리 대분류, NSFW 필터링처럼 세밀한 글자를 읽을 필요가 없을 때 최적으로, 비용과 지연을 수 배 절감합니다.
- **`detail: "high"`**: 저해상도 전체 뷰 + 고해상도 512×512 타일 분할 크롭(Tile Crops)을 함께 입력합니다. 영수증 숫자 판독, 복잡한 대시보드 차트 수치 해석, PDF 스캔 OCR처럼 미세 텍스트가 중요할 때 사용합니다.

### 4.3 3대 에이전틱 워크플로우 오케스트레이션 패턴

OpenAI 및 Anthropic 실무 가이드에서 검증된 비-자율(Deterministic) 워크플로우 핵심 3패턴입니다.

1. **Prompt Chaining (직렬 게이트 파이프라인)**:
   - 작업 A → `[코드/정규식 게이트 검증]` → 작업 B → `[형식 검증]` → 작업 C
   - 예: 강의 개요 작성 → 핵심 개념 누락 여부 코드 검증 → 상세 교재 본문 확장 → 한국어 검수.
2. **Parallelization (Fan-Out / Gather)**:
   - **Sectioning**: 20페이지 계약서의 각 조항을 서로 독립적인 비동기 태스크로 동시에 LLM에 던진 뒤 결과를 취합해 총 지연시간을 1/10로 단축.
   - **Voting**: 보안 취약점 탐지처럼 치명적 누락을 막기 위해 동일 입력을 3개 프롬프트 관점으로 병렬 검사한 뒤 다수결/합집합 집계.
3. **Evaluator-Optimizer Loop (생성기-비평가 반복 개선)**:
   - Generator가 초안을 작성하면 Evaluator 모델(또는 테스트 실행기)이 명시적 루브릭으로 결함을 피드백하고, 통과 기준을 넘거나 `max_iterations=3`에 도달할 때까지 수정 루프를 돌립니다.

---

## 5. 심층 실전 랩: Production Resilience, Prompt Caching 계산 & Hybrid RAG 아키텍처

### 5.1 Prompt Caching 토큰 배치 최적화 실전 예시

Prompt Caching의 효과를 극대화하려면 **정적(Static) 블록을 앞쪽에, 반정적(Semi-Static) 컨텍스트를 중간에, 동적(Dynamic) 사용자 질의를 맨 뒤에** 배치하는 계층적 프롬프트 레이아웃을 설계해야 합니다.

```
[0 ~ 1,500 토큰: 100% 정적]   developer instructions + 도구 JSON 스키마(tools[]) + 공통 Few-Shot 예시
        │  ──▶ 전 사용자 공유 캐시 적중! (입력 단가 50%+ 절감)
[1,500 ~ 4,000 토큰: 세션 정적] 사내 기본 정책 PDF / 프로젝트 공통 코드베이스 컨텍스트
        │  ──▶ 동일 세션/동일 테넌트 연속 턴 캐시 적중!
[4,000 ~ 4,500 토큰: 매 턴 가변] 현재 시각, 사용자 ID, 이번 턴 질문, 실시간 DB 조회 결과
           ──▶ 이 부분만 신규 토큰 단가로 과금!
```

* **주의할 흔한 함정**: `tools` 배열의 함수 순서가 매 요청마다 무작위로 바뀌거나(예: Python `set` 순회로 도구 목록 직렬화), `json.dumps()` 키 정렬이 흔들리면 Prefix 바이트가 달라져 캐시가 매번 미스(Miss) 납니다. 반드시 `tools` 배열과 JSON 스키마 직렬화 순서를 결정론적으로 고정(`sort_keys=True` 등)하세요.

### 5.2 Exponential Backoff + Jitter 및 Circuit Breaker Python 구현

고트래픽 워크플로우에서 HTTP 429 (`RateLimitError`)나 일시적 5xx 오류를 방어하기 위한 표준 복원력 래퍼 패턴입니다.

```python
import random
import time
from openai import OpenAI, RateLimitError, APIConnectionError, InternalServerError

client = OpenAI()


def call_responses_with_backoff(payload: dict, max_retries: int = 5):
    base_delay = 1.0
    for attempt in range(max_retries):
        try:
            # max_output_tokens를 실제 필요량(예: 1200)에 맞춰 설정하여 TPM 선점유 낭비 방지
            return client.responses.create(**payload)
        except (RateLimitError, APIConnectionError, InternalServerError) as err:
            if attempt == max_retries - 1:
                raise RuntimeError(f"OpenAI API 최대 재시도({max_retries}회) 초과: {err}") from err
            # Exponential Backoff + Full Jitter (Thundering Herd 방지)
            exp_cap = min(32.0, base_delay * (2 ** attempt))
            sleep_sec = random.uniform(0.5 * exp_cap, exp_cap)
            time.sleep(sleep_sec)
```

### 5.3 관리형 `file_search` vs 자체 커스텀 하이브리드 RAG 선택 기준

OpenAI `file_search` (Vector Stores)는 매우 강력하지만, 모든 RAG 아키텍처를 대체하는 것은 아닙니다. 요구사항에 따라 명확히 구분해 선택하세요.

| 아키텍처 기준 | 관리형 `file_search` (Vector Stores) | 자체 커스텀 RAG (`Function Calling` + 외부 Vector DB) |
| :--- | :--- | :--- |
| **구축 속도 & 운영 부담** | **수 분 내 구축**, 청킹/임베딩/하이브리드 인덱스 완전 관리형 | 자체 임베딩 파이프라인·DB 클러스터·동기화 워커 구축 필요 |
| **문서 수 & 파일 크기** | 표준 사내 매뉴얼·PDF·지식베이스 수천~수만 건 즉시 대응 | 수천만~수억 청크 초거대 말뭉치, 커스텀 샤딩 최적화 |
| **세밀한 권한 제어 (ACL)** | Vector Store 단위 또는 기본 파일 메타데이터 필터링 | **문서·문단 단위 동적 RBAC/ABAC 조인(Postgres RLS 등)** 필수 시 |
| **검색 알고리즘 튜닝** | OpenAI 최적화 하이브리드 검색 + 자동 리랭킹 내장 | 도메인 특화 Cross-Encoder 리랭커, GraphRAG, 커스텀 BM25 가중치 튜닝 |
| **데이터 주권 / 온프레미스** | OpenAI 호스티드 Vector Store 저장 (ZDR 제약 확인 필수) | 사내 VPC/온프레미스 DB에 벡터와 원문 완전 격리 보관 가능 |

### 5.4 Realtime API 보안 세션 발급 흐름 (WebRTC Ephemeral Key)

모바일/웹 음성 AI 앱에서 초저지연 Realtime API를 안전하게 연결하는 표준 시퀀스입니다.
1. **클라이언트 → 자체 백엔드**: 로그인 인증 쿠키/JWT와 함께 음성 세션 시작 요청 (`POST /api/realtime/session`).
2. **자체 백엔드 → OpenAI API**: 서버의 영구 `OPENAI_API_KEY`를 사용해 OpenAI에 단기 수명 **Ephemeral Client Secret** (`ek_...`, 유효시간 약 1분)과 세션 기본 지침(`instructions`, 허용 `tools`)을 고정 발급 요청.
3. **자체 백엔드 → 클라이언트**: 발급받은 단기 `ek_...` 토큰만 브라우저/앱으로 전달.
4. **클라이언트 ↔ OpenAI Realtime WebRTC**: 브라우저는 `ek_...` 토큰으로 OpenAI WebRTC 엔드포인트와 직접 UDP 미디어 스트림을 연결해 백엔드 중계 지연 없이 밀리초 단위 양방향 음성 대화를 수행.

---

## 6. 엔드투엔드 비동기 Fan-Out / Gather 워크플로우 & TCO 산정 랩

실전 프로덕션에서는 여러 독립 문서를 병렬(Parallel Fan-Out)로 분석하면서 동시에 **Prompt Caching**, **Structured Outputs**, **Semaphore 동시성 제어**를 결합해야 지연시간과 429 Rate Limit을 모두 통제할 수 있습니다.

### 6.1 `AsyncOpenAI` + Semaphore 기반 Fan-Out / Gather 코드 랩

```python
import asyncio
from pydantic import BaseModel
from openai import AsyncOpenAI

aclient = AsyncOpenAI()

# 1,024 토큰 이상 정적 규칙을 최상단에 고정해 모든 병렬 워커가 Prompt Caching을 공유!
STATIC_COMPLIANCE_POLICY = (
    "당신은 글로벌 SaaS 계약서 위험 조항 분석기입니다. "
    "아래 사내 법무 표준 체크리스트 50개 항목을 기준으로 각 조항을 심사하세요...\n"
    + ("- [표준 조항 검토 기준]\n" * 120)
)


class ClauseRisk(BaseModel):
    clause_title: str
    risk_level: str  # HIGH, MEDIUM, LOW
    summary: str


async def analyze_single_section(sem: asyncio.Semaphore, idx: int, section_text: str) -> dict:
    async with sem:  # 동시성 상한 제한으로 429 TPM/RPM 스파이크 방어
        resp = await aclient.responses.parse(
            model="gpt-4o-mini",
            temperature=0.0,
            max_output_tokens=600,  # TPM 선점유 최소화를 위해 적정 상한 지정
            instructions=STATIC_COMPLIANCE_POLICY,
            input=f"<section index='{idx}'>\n{section_text}\n</section>",
            text_format=ClauseRisk,
        )
        cached = getattr(resp.usage.input_tokens_details, "cached_tokens", 0)
        return {"index": idx, "risk": resp.output_parsed.model_dump(), "cached_tokens": cached}


async def analyze_contract_parallel(sections: list[str]) -> list[dict]:
    sem = asyncio.Semaphore(10)  # 최대 10개 동시 요청
    tasks = [analyze_single_section(sem, i, sec) for i, sec in enumerate(sections)]
    return await asyncio.gather(*tasks)
```

### 6.2 아키텍처 선택에 따른 월간 TCO(총소유비용) 절감 레버 정리

동일한 하루 10만 건 문서 분류 워크플로우라도 API와 아키텍처 선택에 따라 월간 비용과 지연이 **최대 10배 이상** 차이 납니다.

| 최적화 레버 | 적용 전 안티패턴 | 최적화 적용 후 정석 | 기대 효과 (비용 / 지연) |
| :--- | :--- | :--- | :--- |
| **1. 모델 티어링** | 전량 `o3` / `GPT-4o` 호출 | `GPT-4o-mini` 1차 처리 + 난제만 `o4-mini` 라우팅 | **단가 65~80% 절감** · 응답 속도 3배 향상 |
| **2. Prompt Caching** | 시스템 프롬프트 선두에 `{timestamp}` 삽입 | 1,024+ 토큰 정적 규칙을 최상단에 고정 | **입력 단가 50%+ 추가 절감** · TTFT 단축 |
| **3. Batch API** | 실시간 대기 없는 야간 분석을 동기 API로 호출 | `/v1/batches` JSONL 비동기 일괄 제출 | **입력/출력 모두 50% 할인** · 429 격리 |
| **4. Vision `detail`** | 단순 상품 분류 이미지에 `detail="high"` 지정 | 단순 분류는 `detail="low"`, OCR만 `high` | **이미지 입력 토큰 70~85% 절감** |

---

## 7. Domain 2 실전 시험 대비 함정 요약 (Top 5)

1. **"ZDR(`store=False`) 보안 정책을 켜고 `previous_response_id`로 서버 대화 상태를 이어갔다"** → 서버에 이전 응답이 저장되지 않으므로 체이닝이 실패합니다. ZDR 환경에서는 클라이언트가 대화 이력을 관리해 넘겨야 합니다.
2. **"시스템 프롬프트 첫 줄에 `요청 시각: {now}`를 넣고 Prompt Caching 50% 할인을 기대했다"** → 매 호출마다 Prefix가 달라져 **Prompt Caching 적중률 0%** 가 됩니다. 정적 내용(1,024+ 토큰)을 반드시 맨 앞에 고정하세요.
3. **"야간 배치 10만 건 문서를 동기 `/v1/responses` 병렬 스레드 500개로 돌리다 429 장애가 났다"** → 실시간 응답이 필요 없는 대량 처리는 **Batch API (`/v1/batches`)** 를 써야 50% 비용 절감과 별도 대용량 큐를 확보할 수 있습니다.
4. **"실시간 브라우저 음성 상담 앱에서 React 프론트엔드에 `OPENAI_API_KEY`를 넣어 WebRTC를 연결했다"** → 심각한 키 탈취 보안 사고입니다. 백엔드에서 **단기 수명 Ephemeral Token**을 발급받아 WebRTC에 전달해야 합니다.
5. **"사내 실시간 재고 수량(초단위 변경)을 AI에게 물어보기 위해 매 1시간마다 CSV를 Vector Store에 재업로드하고 `file_search`를 썼다"** → 실시간 정형 DB 조회는 `file_search`(비정형 문서 RAG)가 아니라 **`strict: true` Function Calling**으로 실시간 API/DB를 조회해야 정합성이 맞습니다.
