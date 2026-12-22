# 🤖 Domain 2: 생성형 AI & Foundry Agent Service (30–35%)

> **`AI-103` 최다 출제 영역 (30–35%) · Microsoft Foundry, Azure OpenAI PTU, Responses API, 그리고 MCP 기반 엔터프라이즈 에이전트 설계**  
> 공식 참조: [Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview) · [Responses API](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/responses) · [PTU Concepts](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/provisioned-throughput) · [Agent Evaluators](https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/agent-evaluators)

---

## 1. Microsoft Foundry & Foundry Agent Service 아키텍처

<figure class="textbook-figure">
  <img src="./assets/images/02_microsoft_foundry_agents.svg" alt="Microsoft Foundry 통합 아키텍처 및 Foundry Agent Service" />
  <figcaption><strong>[그림 2]</strong> Microsoft Foundry 리소스·프로젝트 계층, Model Catalog, Foundry Agent Service(Toolboxes · MCP 서버 · Teams 원클릭 게시), 그리고 GenAIOps 평가 파이프라인</figcaption>
</figure>

### 1.1 Azure OpenAI 4대 배포 유형 & 용량 모델 선택 공식

| 배포 유형 | 과금 방식 | 데이터 처리 경계 | 실무 선택 기준 |
| :--- | :--- | :--- | :--- |
| **Global Standard** | 토큰 종량제 (PayGo) | 전 세계 최적 Azure 리전 자동 라우팅 *(저장 데이터는 리소스 리전 유지)* | **가장 높은 기본 TPM 한도와 가용성** (엄격한 단일 리전 처리 규정이 없을 때 기본 추천) |
| **Data Zone Standard** | 토큰 종량제 (PayGo) | 지정 권역(**EU** 또는 **US**) 내부로 처리 제한 | GDPR(EU) 등 권역 데이터 주권 준수 + 단일 리전보다 높은 용량 |
| **Regional Standard** | 토큰 종량제 (PayGo) | 단일 Azure 리전 엄격 고정 | 금융·공공 등 최상위 단일 국가/리전 데이터 처리 규정 |
| **Provisioned (PTU)** *(Global/Data Zone/Regional)* | **전용 처리량 유닛(PTU)** 예약 (시간제 · 1개월/1년 Reservation) | SKU에 따라 Global / Data Zone / Regional 선택 | **24/7 고밀도 프로덕션의 예측 가능한 초저지연 SLA 보장** & 대량 호출 시 단가 절감 |

### 1.2 Responses API vs 레거시 Assistants API & Prompt Flow 전환

- **Responses API (현행 표준)**: 기존 Chat Completions의 단순성과 상태 관리(Stateful Conversation), 네이티브 도구 호출(File Search, Code Interpreter, Function Calling, Web Search)을 단일 API로 통합했습니다 ([Docs](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/responses)).
- **Assistants API & Prompt Flow 생애주기 주의**: 기존 Assistants API는 Responses API / Foundry Agent Service로 대체되고 있으며, Classic **Prompt Flow** 역시 2027년 4월 은퇴 예정으로 **Microsoft Agent Framework / Foundry Agent Service** 전환이 공식 권장됩니다.

---

## 2. Foundry Agent Service & 멀티 에이전트 오케스트레이션

1. **상태 저장 스레드 & 세션 격리**: 서버 관리형 **Thread**와 **Run**이 대화 이력을 유지하며, 스레드별 `tool_resources`로 `file_ids`·`vector_store_ids`를 사용자 세션 단위로 안전하게 격리합니다.
2. **내장 Toolboxes**:
   - **Code Interpreter**: microVM 샌드박스에서 Python 코드를 실행해 CSV 데이터 분석·수학 계산·차트 파일 생성.
   - **File Search**: 업로드 문서를 관리형 벡터 스토어로 즉시 RAG 검색.
   - **Grounding with Bing Search**: 실시간 최신 웹 검색 + URL 출처 반환 *(주의: Bing Grounding은 표준 DPA 외부의 별도 Microsoft-as-Controller 약관 적용)*.
   - **MCP (Model Context Protocol) 서버 / OpenAPI / Logic Apps**: 사내 ERP·CRM·DB 도구를 표준 인터페이스로 연결.
3. **Connected Agents (멀티 에이전트)**: 오케스트레이터 에이전트가 전문 하위 에이전트(조사·코드·승인)에게 작업을 위임하며, 각 에이전트에 최소 권한 Entra ID와 Content Safety를 적용합니다.

---

## 3. Foundry Evaluation & AI Red Teaming (GenAIOps)

- **일반 품질 평가자 (General-Purpose Evaluators)**: Groundedness(출처 근거성 1~5), Relevance(질문 관련성), Coherence(논리 일관성), Fluency(유창성).
- **에이전트 전용 평가자 (Agent Evaluators)**: **Task Adherence(지시 준수)**, **Tool Call Accuracy(도구 호출 정확도)**, Intent Resolution(의도 해결률).
- **AI Red Teaming & 안전 평가**: 자동 공격 시뮬레이터로 Direct/Indirect XPIA 탈옥, 유해성, 저작권 보호 자료 유출률을 배포 전 CI/CD 파이프라인에서 자동 검증합니다.


---

## 5. 실전 Foundry Agent Service · Tool Calling · MCP 통합 패턴

```python
# Azure OpenAI Function Calling + Structured Outputs(json_schema) 실전 패턴
from openai import AzureOpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

token_provider = get_bearer_token_provider(DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default")
client = AzureOpenAI(azure_endpoint="https://my-foundry.openai.azure.com/", azure_ad_token_provider=token_provider, api_version="2025-03-01-preview")

tools = [{
    "type": "function",
    "function": {
        "name": "get_order_status",
        "description": "주문 번호로 실시간 배송 상태를 조회합니다.",
        "parameters": {
            "type": "object",
            "properties": {"order_id": {"type": "string"}},
            "required": ["order_id"],
            "additionalProperties": False
        },
        "strict": True
    }
}]
```

### 멀티 에이전트 오케스트레이션 3대 패턴
1. **Sequential Pipeline**: Triage Agent → Policy Check Agent → Drafting Agent (순차 검증).
2. **Router / Handoff Pattern**: 범용 프론트 에이전트가 사용자 의도에 따라 HR/IT/재무 전문 에이전트로 대화 컨텍스트를 인계.
3. **Human-in-the-Loop (HITL) Approval**: 환불 실행·DB 수정 같은 고위험 Tool 호출 직전 에이전트를 일시 정지하고 사용자/관리자 승인을 대기.


---

## 6. Foundry Agent Service · Responses API · MCP 통합 실전 Python SDK Lab

Microsoft Foundry의 에이전트 아키텍처는 **상태 저장 스레드(Thread) + 내장 툴박스(Code Interpreter, File Search, Bing Grounding) + 외부 MCP/OpenAPI 연결** 을 단일 거버넌스 경계 안에서 실행합니다.

### 6.1 Responses API & Structured Outputs + Built-in Tools 패턴

```python
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import AzureOpenAI
import json

token_provider = get_bearer_token_provider(
    DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
)
client = AzureOpenAI(
    azure_endpoint="https://corp-foundry-prod.openai.azure.com/",
    azure_ad_token_provider=token_provider,
    api_version="2025-03-01-preview",
)

# 1. Responses API: 대화 상태(previous_response_id) + Code Interpreter + 엄격한 JSON Schema 강제
resp = client.responses.create(
    model="gpt-4o-prod",
    instructions="당신은 사내 재무 분석 에이전트입니다. 수치 계산은 반드시 code_interpreter로 검증하세요.",
    input="2026년 월별 클라우드 비용 [120, 135, 128, 162, 175]의 평균과 전월 대비 최대 증가율을 계산해줘.",
    tools=[{"type": "code_interpreter", "container": {"type": "auto"}}],
    text={
        "format": {
            "type": "json_schema",
            "name": "cost_analysis",
            "strict": True,
            "schema": {
                "type": "object",
                "properties": {
                    "mean_cost": {"type": "number"},
                    "max_mom_growth_pct": {"type": "number"},
                    "summary_kr": {"type": "string"},
                },
                "required": ["mean_cost", "max_mom_growth_pct", "summary_kr"],
                "additionalProperties": False,
            },
        }
    },
)
print(json.loads(resp.output_text))
```

### 6.2 Foundry Agent Service + MCP 서버 연결 및 Connected Agents 위임 구조

1. **MCP (Model Context Protocol) 연결**:
   - 사내 ERP/Jira/GitHub MCP 서버 URL(`https://mcp.corp.internal/sse`)과 Entra ID OAuth 토큰 또는 Project Connection을 등록하면, 에이전트가 동적으로 MCP 도구 목록(`tools/list`)을 발견하고 호출(`tools/call`)합니다.
2. **Connected Agents (다중 에이전트 위임)**:
   - `TriageAgent` 가 고객 문의를 분석한 뒤, 환불 정책 검증은 `PolicyRAGAgent`(AI Search 연결)에게, 실제 환불 트랜잭션 준비는 `BillingMCPAgent`(Step-Up HITL 승인 포함)에게 위임합니다.
   - **핵심 보안 규칙**: 오케스트레이터와 하위 에이전트는 각각 **최소 권한 Toolset** 만 보유해야 하며, 인젝션 공격이 한 에이전트에서 발생해도 타 에이전트의 고위험 도구를 무단 실행하지 못하도록 **결정론적 정책 게이트** 를 둡니다.

---

## 7. 모델 커스터마이징 & Foundry 배포 유형 정밀 트레이드오프

### 7.1 Prompt Engineering vs RAG vs SFT vs DPO vs RFT 선택 공식

| 기법 | 학습/준비 데이터 | 비용 & 소요 시간 | 적합 시나리오 | 부적합 시나리오 (오답 주의!) |
| :--- | :--- | :---: | :--- | :--- |
| **Prompt Engineering + Few-Shot** | 프롬프트 지시문 + 예시 3~5개 | **최저** (분 단위) | 출력 형식 제어, 기본 역할 부여, 빠른 프로토타이핑 | 수천 페이지 사내 문서 검색, 최신 실시간 정보 |
| **RAG (Azure AI Search)** | 비정형 문서(PDF, SharePoint, DB) | **낮음~중간** | **최신 사내 정책, 변경 잦은 재고/매뉴얼, 출처(Citation) 인용, 환각 억제** | 모델의 문체나 특수 코드 문법 자체를 바꾸려 할 때 |
| **SFT (Supervised Fine-Tuning)** | `(prompt, ideal_response)` JSONL 100~10,000+건 | **중~높음** | 고유 브랜드 어조(Tone), 엄격한 특수 포맷, 도메인 분류 정확도 향상 | **매일 바뀌는 사실/지식 주입 용도 (금지!)** |
| **DPO (Direct Preference Opt.)** | `(prompt, preferred, rejected)` 선호 쌍 | **중~높음** | SFT 이후 응답 품질 정렬, 과도한 거절 완화, 간결성/안전성 미세 조정 | 새로운 사실 지식 추가 |
| **RFT (Reinforcement Fine-Tuning)** | 입력 + **Grader(자동 채점 보상 함수)** | **높음** | 추론 모델(`o4-mini` 등)의 법률·수학·코드 검증 등 다단계 추론 역량 극대화 | 단순 스타일/어조 변경 |

### 7.2 Foundry Model Catalog 호스팅 옵션 비교 (`Azure OpenAI` vs `MaaS` vs `Managed Compute`)

- **Azure OpenAI (Standard / Data Zone / PTU)**: GPT-4o, o3, o4-mini, Embeddings. Microsoft가 인프라를 완전 관리하며 엔터프라이즈 SLA·CCC·Content Safety가 기본 통합됩니다.
- **Serverless API (MaaS — Pay-As-You-Token)**: Llama 3.3, Mistral Large, Cohere Command/Embed 등 파트너 모델을 GPU VM 관리 없이 API 엔드포인트로 즉시 소비합니다.
- **Managed Compute (전용 GPU VM)**: 오픈웨이트 모델의 **가중치 직접 제어, 커스텀 LoRA 어댑터 병합, VNet 완전 폐쇄망 내 자체 GPU(NC/ND 시리즈) 호스팅** 이 필수일 때 선택합니다.

---

## 8. Foundry Evaluation & AI Red Teaming CI/CD 자동화 파이프라인

프롬프트나 검색기(Retriever)를 수정한 뒤 감으로 배포하면 프로덕션 품질 회귀가 발생합니다. **Foundry Evaluation SDK (`azure-ai-evaluation`)** 를 GitHub Actions / Azure DevOps CI/CD에 연결해 자동 게이트를 구축합니다.

```python
from azure.ai.evaluation import (
    evaluate,
    GroundednessEvaluator,
    RelevanceEvaluator,
    ToolCallAccuracyEvaluator,
    TaskAdherenceEvaluator,
)
from azure.identity import DefaultAzureCredential

# 심판(Judge) 모델 설정 — Keyless Entra ID 사용
model_config = {
    "azure_endpoint": "https://corp-foundry-prod.openai.azure.com/",
    "azure_deployment": "gpt-4o-judge",
    "api_version": "2025-03-01-preview",
}

# RAG 품질 + 에이전트 도구 호출 정확도를 단일 배치로 자동 평가
result = evaluate(
    data="eval_golden_dataset.jsonl",
    evaluators={
        "groundedness": GroundednessEvaluator(model_config=model_config),
        "relevance": RelevanceEvaluator(model_config=model_config),
        "tool_accuracy": ToolCallAccuracyEvaluator(model_config=model_config),
        "task_adherence": TaskAdherenceEvaluator(model_config=model_config),
    },
    azure_ai_project="https://corp-foundry-prod.services.ai.azure.com/api/projects/support-agent",
)

# CI/CD 릴리스 게이트: 임계치 미달 시 배포 파이프라인 실패 처리
metrics = result["metrics"]
assert metrics["groundedness.groundedness"] >= 4.2, "Groundedness 미달 — 배포 차단!"
assert metrics["tool_accuracy.tool_call_accuracy"] >= 0.95, "도구 호출 정확도 미달!"
```

> **Observability (OpenTelemetry Tracing)**: Foundry Tracing을 켜면 `Agent Run → LLM Span → Tool Call Span → AI Search Span` 전체가 OpenTelemetry 표준으로 **Application Insights** 에 기록되어, 어느 단계에서 토큰과 지연시간(TTFT)이 병목인지 즉각 파악할 수 있습니다.

---

## 9. Domain 2 트러블슈팅 플레이북 & AI-103/AI-900 시험 함정

### 9.1 생성형 AI & 에이전트 트러블슈팅 플레이북

| 장애 / 이상 현상 | 원인 분석 | 점검 방법 | 해결 조치 |
| :--- | :--- | :--- | :--- |
| **에이전트가 외부 API를 호출하지 않고 인자 JSON만 텍스트로 출력** | `tools` 스키마 미전달 또는 애플리케이션 측 Tool Loop 미구현 | API `finish_reason` 확인 (`tool_calls` 여부) | 클라이언트 코드에서 `tool_calls` 수신 후 실제 함수 실행 → `tool` 역할 메시지로 결과 재전송 (또는 Foundry Agent Service 사용) |
| **Structured Outputs 사용 시 가끔 예상치 못한 필드 추가됨** | `strict: true` 또는 `additionalProperties: false` 누락 | `response_format` JSON 스키마 검증 | `"strict": true` 와 `"additionalProperties": false`, 모든 필드 `"required"` 명시 |
| **재무/통계 질문에서 LLM이 매번 미묘하게 틀린 합계 계산** | LLM이 Python 실행 없이 토큰 예측으로 암산함 | Agent Trace에서 `code_interpreter` 호출 여부 확인 | **Code Interpreter** 도구 활성화 및 `"계산은 반드시 코드 인터프리터로 실행하라"` 지시 추가 |
| **Fine-Tuning 완료 후 모델 추론 호출 시 예상보다 높은 시간당 고정 비용 발생** | Azure OpenAI Fine-tuned 모델은 별도 호스팅 시간당 과금 발생 | Deployment SKU 확인 (Standard vs Developer tier) | 개발/테스트용은 자동 유휴 종료되는 **Developer Tier** 사용, 프로덕션 트래픽이 적다면 **RAG / Prompt Engineering** 으로 회귀 검토 |
| **Bing Grounding 사용 후 보안팀이 DPA 위반 경고 발행** | Bing Grounding 쿼리가 표준 Azure DPA 경계 외부로 전송됨 | Agent Tool 설정 및 입력 필터 점검 | 기밀 사내 데이터 질의에는 Bing Grounding 비활성화, **Azure AI Search(사내 데이터)** 와 엄격히 분리 |

### 9.2 AI-103 / AI-900 Domain 2 시험 최빈출 함정

1. **함정 1 — "Azure OpenAI Function Calling을 쓰면 Microsoft 서버가 우리 사내 REST API를 직접 호출해 준다"**:
   - **거짓입니다!** Chat Completions/Responses Function Calling은 **호출할 함수명과 JSON 인자만 반환**합니다. 실제 실행 주체는 내 애플리케이션(또는 서버 관리형 Foundry Agent/MCP 런타임)입니다.
2. **함정 2 — "매주 개정되는 제품 가격표를 모델에 반영하기 위해 SFT(Supervised Fine-Tuning)를 수행한다"**:
   - 최신 사실 지식과 출처 인용은 무조건 **RAG (Azure AI Search)** 입니다. Fine-Tuning은 어조·스타일·포맷 학습용입니다.
3. **함정 3 — "에이전트가 지시를 따랐는지(Task Adherence)와 올바른 도구를 골랐는지(Tool Call Accuracy) 측정할 때 GroundednessEvaluator만 실행한다"**:
   - RAG 텍스트 근거성은 **Groundedness**, 에이전트 도구 선택·계획 검증은 전용 **Agent Evaluators (`ToolCallAccuracy`, `TaskAdherence`, `IntentResolution`)** 를 써야 합니다.
4. **함정 4 — "신규 엔터프라이즈 멀티 에이전트 프로젝트를 Classic Prompt Flow로 신규 설계한다"**:
   - Classic Prompt Flow는 은퇴 예정(2027년 4월)이므로 신규 설계의 정답은 **Microsoft Foundry Agent Service / Responses API / Microsoft Agent Framework** 입니다.
5. **함정 5 — "Reasoning 모델(`o3`/`o4-mini`)에서 `temperature` 를 높게 올리면 수학 추론이 더 정확해진다"**:
   - Reasoning 모델은 내부 추론 토큰(CoT)으로 답을 도출하며, 일반적으로 **`temperature` 등 샘플링 파라미터 수동 변경이 제한되거나 기본값 유지가 권장** 됩니다.


---

## 10. 실전 엔드투엔드 케이스 스터디: MCP 기반 사내 IT/HR 멀티 에이전트 서비스

### 10.1 시나리오 요구사항
- **비즈니스 목표**: 임직원이 Microsoft Teams에서 단일 봇에게 ① 연차 규정 문의(HR 문서), ② 휴가 신청 및 Jira 티켓 생성(사내 API), ③ 첨부된 Excel 경비 내역 이상치 분석 및 차트 생성을 한 번에 요청할 수 있어야 함.
- **거버넌스 & 품질 요건**: ① 실제 DB 쓰기/티켓 수정 직전에는 반드시 사용자의 확인(Step-Up Approval)을 거칠 것, ② 배포 전 모든 에이전트 도구 호출 정확도와 탈옥 방어율을 CI/CD에서 자동 검증할 것.

### 10.2 Foundry Agent Service 레퍼런스 아키텍처

| 계층 | 채택 컴포넌트 | 동작 흐름 & 보안 설계 |
| :--- | :--- | :--- |
| **1. 채널 & 인터페이스** | **Microsoft 365 Copilot / Teams** + **Azure AI Bot Service** | 사내 Teams에서 단일 창구로 접속, Entra ID SSO 토큰을 에이전트 세션에 전달 |
| **2. 오케스트레이터** | **Foundry Agent Service** (`Responses API` + `Connected Agents`) | `RouterAgent` 가 의도를 판별해 `HR_RAG_Agent` / `IT_MCP_Agent` / `Finance_Analyst_Agent` 로 위임 |
| **3. 도구 연결 (Toolboxes)** | **File Search / AI Search** + **MCP Server (Jira/HRIS)** + **Sandbox Code Interpreter** | Excel 수치 계산·그래프 생성은 LLM 암산 대신 **microVM Code Interpreter** 실행; 사내 API는 표준 MCP 인터페이스로 연결 |
| **4. 실행 안전 & 승인** | **HITL Approval Gate** + **On-behalf-of (OBO) Entra ID** | `GET` 조회 도구는 자동 실행하되 `POST/DELETE`(휴가 확정·티켓 생성) Tool 호출 직전 에이전트가 멈추고 사용자 확인 카드 반환 |
| **5. GenAIOps & Evals** | **Foundry Evaluation SDK** + **AI Red Teaming Agent** + **OpenTelemetry** | 릴리스 전 `ToolCallAccuracy >= 0.95`, `TaskAdherence >= 4.3`, `ASR == 0%` 통과 후 **Application Insights** 로 트레이싱 |

### 10.3 AI-103 / AI-900 Domain 2 실전 자가 점검 (Self-Check)

- [ ] **Chat Completions**, 레거시 **Assistants API**, 현행 표준 **Responses API / Foundry Agent Service** 의 차이를 설명할 수 있는가?
- [ ] **Code Interpreter(수치/차트 실행)**, **File Search(관리형 벡터)**, **Bing Grounding(웹 검색, 별도 DPA 주의)**, **MCP 서버** 의 용도를 정확히 매칭할 수 있는가?
- [ ] **Prompt → RAG → SFT → DPO → RFT** 각 기법의 학습 데이터 형식과 금지 유스케이스를 구분할 수 있는가?
- [ ] **Groundedness / Relevance** 와 **ToolCallAccuracy / TaskAdherence / IntentResolution** 평가 지표를 시나리오별로 선택할 수 있는가?


### 10.4 Foundry Agent & Model Deployment 운영 CLI 검증 스니펫

```bash
# 1. Azure OpenAI 모델 배포 목록, SKU(GlobalStandard/DataZone/ProvisionedManaged), TPM 용량 조회
az cognitiveservices account deployment list \
  --name corp-foundry-prod \
  --resource-group rg-ai-prod \
  --query "[].{Name:name,Model:properties.model.name,Version:properties.model.version,SKU:sku.name,Capacity:sku.capacity}" \
  --output table

# 2. 데이터 주권(EU) 준수 Data Zone Standard 배포 생성 예시
az cognitiveservices account deployment create \
  --name corp-foundry-prod \
  --resource-group rg-ai-prod \
  --deployment-name gpt-4o-eu-prod \
  --model-name gpt-4o \
  --model-version "2024-11-20" \
  --model-format OpenAI \
  --sku-name "DataZoneStandard" \
  --sku-capacity 150
```

> **버전 생애주기 관리 팁**: 프로덕션 모델 배포 시 `versionUpgradeOption: "OnceCurrentVersionExpired"` 또는 `"NoAutoUpgrade"` 를 명시하고, 모델 버전 업그레이드 전 반드시 **Foundry Evaluation SDK** 로 200개 골든 테스트셋의 `Groundedness` / `ToolCallAccuracy` 회귀를 검증한 뒤 블루/그린 배포 전환을 수행하세요.

---

## 11. Foundry Agent Service 심화 Python SDK Lab (`Code Interpreter` · `File Search` · `OpenAPI` · `Functions` · `MCP`)

Foundry Agent Service(`azure-ai-agents` / `azure-ai-projects`)는 단일 에이전트 런타임 위에서 내장 도구(Built-in Tools)와 사내 연동 도구(Action Tools)를 조합해 복잡한 업무를 자율 수행합니다. 특히 **Standard Setup(BYO Cosmos DB + AI Search + Storage + VNet)** 환경에서는 모든 스레드 상태와 파일이 고객 테넌트 내에 안전하게 영속화됩니다.

### 11.1 Foundry Agent Service 6대 도구(Tooling) 비교 매트릭스

| 도구 유형 | 실행 환경 / 프로토콜 | 주요 용도 | 아키텍처 및 시험 주의점 |
| :--- | :--- | :--- | :--- |
| **Code Interpreter** | 격리된 일회용 **microVM** Python 샌드박스 | CSV/Excel 정밀 분석, 수학 연산, Matplotlib 차트 생성 | 호스트 VNet과 단절됨; LLM 암산 대신 **정확한 수치 계산** 에 필수 |
| **File Search** | Foundry 관리형 Vector Store (청킹+임베딩) | 에이전트에 직접 첨부된 소규모 매뉴얼/PDF 즉석 RAG | **수십만 건 엔터프라이즈 문서·ACL 보안** 은 Azure AI Search 도구 사용 |
| **Bing Grounding** | Microsoft Bing Search API 연동 | 최신 주가·뉴스·법령 실시간 검색 + URL 인용 | **Azure DPA 및 EU Data Boundary 외부** 동작 — 쿼리 내 PII 유입 금지 |
| **OpenAPI 3.0 Spec Tool** | OpenAPI YAML/JSON 명세 기반 REST 직접 호출 | 사내 CRM/ERP REST API를 래퍼 코드 없이 연결 | `operationId` 와 파라미터 `description` 품질이 호출 정확도를 좌우 |
| **Azure Functions Tool** | Azure Storage Queue(입력/출력 큐) 비동기 트리거 | 장기 실행 백엔드 로직, 사내 VNet DB 트랜잭션 | 동기 HTTP 타임아웃 회피; 서버리스 Python/C# 코드 재사용 |
| **Logic Apps / MCP Tool** | Logic Apps 1,000+ 커넥터 / JSON-RPC **MCP 서버** | SAP·ServiceNow·Teams 워크플로 / 표준화 사내 도구 공유 | 여러 에이전트·IDE·M365 간 도구 스키마 재사용 시 **MCP** 최우선 |

### 11.2 Python SDK 실전 Lab: OpenAPI Tool + Code Interpreter + MCP 연결 에이전트

```python
# pip install azure-ai-projects azure-ai-agents azure-identity
import json, os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.agents.models import (
    CodeInterpreterTool,
    OpenApiTool,
    OpenApiAnonymousAuthDetails,
    McpTool,
    ListSortOrder,
)

project_client = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)

# 1. 사내 환율/주문 조회 REST API용 OpenAPI 3.0 스펙 로드
with open("specs/internal_orders_openapi.json", "r", encoding="utf-8") as f:
    openapi_spec = json.load(f)

openapi_tool = OpenApiTool(
    name="internal_orders_api",
    spec=openapi_spec,
    description="사내 주문 및 환불 상태를 조회하는 REST API 도구",
    auth=OpenApiAnonymousAuthDetails(),  # 프로덕션은 ManagedIdentity 또는 Connection Auth 권장
)

# 2. MicroVM 격리 Python Code Interpreter + 원격 MCP 서버 도구 정의
code_interpreter = CodeInterpreterTool()
mcp_tool = McpTool(
    server_label="jira_corp_mcp",
    server_url="https://mcp-jira.corp.internal/sse",
    allowed_tools=["search_issues", "create_ticket"],  # 최소 권한 도구 화이트리스트
)

with project_client:
    agents_client = project_client.agents

    # 3. 복합 도구를 장착한 Foundry Agent 생성
    agent = agents_client.create_agent(
        model="gpt-4o-prod",
        name="finops-order-analyst",
        instructions=(
            "당신은 주문 데이터 분석 에이전트입니다. 수치 계산과 차트는 반드시 "
            "Code Interpreter로 실행하고, 주문 조회는 OpenAPI 도구를 사용하세요."
        ),
        tools=[
            *code_interpreter.definitions,
            *openapi_tool.definitions,
            *mcp_tool.definitions,
        ],
        tool_resources=code_interpreter.resources,
    )

    # 4. Thread 생성 → 메시지 추가 → Run 실행 및 완료 대기
    thread = agents_client.threads.create()
    agents_client.messages.create(
        thread_id=thread.id,
        role="user",
        content="최근 3개월 환불 금액 합계를 계산하고 Jira에 주간 리포트 티켓 초안을 만들어줘.",
    )
    run = agents_client.runs.create_and_process(thread_id=thread.id, agent_id=agent.id)
    print(f"Run status: {run.status}, Usage: {run.usage}")

    # 5. 최종 응답 및 생성된 차트 이미지(file_id) 확인
    for msg in agents_client.messages.list(thread_id=thread.id, order=ListSortOrder.ASCENDING):
        if msg.role == "assistant" and msg.text_messages:
            print("Assistant:", msg.text_messages[-1].text.value)
```

> **Azure Functions Tool 보안 패턴**: 에이전트가 사내 프라이빗 DB에 직접 연결해야 할 때는 에이전트에 DB 비밀번호를 주는 대신 **Azure Functions Tool(Input Queue → Function Execution → Output Queue)** 패턴을 사용하세요. Azure Function은 사내 VNet 내부에서 Managed Identity로 SQL/Cosmos DB에 안전하게 접근하고 결과만 큐로 반환합니다.

---

## 12. Responses API vs Assistants API vs 멀티 에이전트 오케스트레이션 결정 매트릭스

### 12.1 API 세대 비교: Chat Completions vs Assistants API vs Responses API

| 비교 항목 | **Chat Completions API** | **Assistants API (레거시)** | **Responses API (차세대 표준)** |
| :--- | :--- | :--- | :--- |
| **상태 관리** | 완전 무상태(Stateless) — 매번 전체 메시지 배열 전송 | 서버 측 `Thread` / `Message` / `Run` / `VectorStore` | 경량 체인(`previous_response_id`) 또는 무상태 선택 가능 |
| **호출 구조** | 단일 동기/스트리밍 POST | `create_run` 후 상태 Polling 반복(복잡·지연) | **단일 응답 루프** 안에서 내장 도구 자동 실행 후 결과 반환 |
| **내장 도구** | 커스텀 `tools` (Function Calling JSON만 반환) | `file_search`, `code_interpreter` | `file_search`, `code_interpreter`, `web_search`, **MCP**, Reasoning 요약 |
| **권장 사용처** | 단순 1회성 번역·요약·구조화 JSON 추출 | 기존 레거시 유지보수 (신규 개발 비권장) | **신규 멀티턴 챗봇·도구 호출 백엔드·Reasoning 모델 앱** |

```python
# Responses API 실전 패턴: previous_response_id로 Polling 없이 멀티턴 + Structured Output 유지
from openai import AzureOpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

token_provider = get_bearer_token_provider(DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default")
client = AzureOpenAI(
    azure_endpoint="https://foundry-corp-prod.openai.azure.com/",
    azure_ad_token_provider=token_provider,
    api_version="2025-03-01-preview",
)

r1 = client.responses.create(
    model="gpt-4o-prod",
    input="사내 클라우드 비용 절감 3대 원칙을 정의해줘.",
    store=True,
)
# 2턴: 전체 대화 히스토리를 다시 보내지 않고 previous_response_id만 연결
r2 = client.responses.create(
    model="gpt-4o-prod",
    previous_response_id=r1.id,
    input="위 원칙을 기반으로 JSON 체크리스트를 만들어줘.",
    text={
        "format": {
            "type": "json_schema",
            "name": "finops_checklist",
            "strict": True,
            "schema": {
                "type": "object",
                "properties": {"items": {"type": "array", "items": {"type": "string"}}},
                "required": ["items"],
                "additionalProperties": False,
            },
        }
    },
)
print(r2.output_text)
```

### 12.2 멀티 에이전트 오케스트레이션 프레임워크 선택: Foundry Connected Agents vs Semantic Kernel / AutoGen

| 아키텍처 패턴 | 핵심 특징 | 적합한 워크로드 |
| :--- | :--- | :--- |
| **Foundry Connected Agents (관리형)** | 코드 오케스트레이션 루프 없이 메인 에이전트에 `ConnectedAgentTool` 로 전문 에이전트들을 선언 연결 | Triage(분류) → HR/IT/재무 전문 에이전트 위임, M365/Teams 빠른 게시 |
| **Semantic Kernel / Microsoft Agent Framework** | C#/Python/Java 엔터프라이즈 DI·플러그인·메모리·Sequential/Concurrent/Group Chat 그래프 제어 | 복잡한 결정론적 상태 머신, 기존 .NET/Spring 마이크로서비스 통합 |
| **AutoGen / LangGraph** | 비동기 에이전트 간 다자간 토론, Human-in-the-Loop 중단점(Interrupt) 및 상태 체크포인트 | 심층 리서치, 코드 생성-리뷰-테스트 자기 수정(Reflection) 루프 |

---

## 13. Fine-Tuning (SFT · DPO · RFT) · Model Distillation · Prompt Flow vs Code-First 트레이드오프

### 13.1 Fine-Tuning 3대 기법(SFT vs DPO vs RFT) 데이터셋 구조 및 비용/품질 비교

1. **SFT (Supervised Fine-Tuning)**:
   - **데이터셋 포맷**: `{"messages": [{"role": "system", ...}, {"role": "user", ...}, {"role": "assistant", ...}]}` 형식의 JSONL (최소 수백~수천 건).
   - **과금 구조**: ① 학습 시간당 컴퓨팅 요금 + ② 배포된 커스텀 모델의 **시간당 호스팅 요금(Hosting Fee)** + ③ 추론 토큰 요금. (주의: 호출이 없어도 배포를 삭제하지 않으면 호스팅 요금이 매시간 부과됨! 간헐적 작업은 **Global Standard / Developer Tier** 또는 Serverless 사용 검토).
2. **DPO (Direct Preference Optimization)**:
   - **데이터셋 포맷**: 동일 `input` 에 대해 사람이 선호하는 **`preferred_output`** 과 거부된 **`non_preferred_output`** 쌍을 제공해 어조·안전성·간결함 정렬(Alignment)을 미세 조정합니다.
3. **RFT (Reinforcement Fine-Tuning)**:
   - **적용 모델**: `o4-mini` 등 Reasoning 모델 전용. 정답 문자열을 외우게 하는 대신 **Grader(채점 함수: python/model/string check)** 가 에이전트의 추론 결과에 보상(Reward)을 주어 수학·의료 진단·복잡한 코드 검증 추론 능력을 끌어올립니다.
4. **Model Distillation (교사 → 학생 모델 증류)**:
   - `o3` 또는 `gpt-4o` (Teacher)가 생성하고 Foundry Evaluation이 검증한 고품질 입출력 로그를 수집해 `gpt-4o-mini` (Student)에 SFT 학습을 수행함으로써 추론 단가를 최대 90% 절감하고 TTFT를 3배 이상 단축합니다.

### 13.2 Classic Prompt Flow DAG vs Code-First 에이전트 아키텍처 전환 기준

| 비교 항목 | **Prompt Flow (DAG YAML)** | **Code-First (Foundry Agent Service + Responses API + LangGraph/SK)** |
| :--- | :--- | :--- |
| **워크플로 표현** | 고정된 노드 간 순차/분기 DAG (`flow.dag.yaml`) | 동적 반복 루프(ReAct / Tool Calling / Reflection) 및 네이티브 Python/C# |
| **상태 및 도구 확장** | 커스텀 Python 노드마다 수동 작성 | **MCP 서버**, OpenAPI, Code Interpreter, Connected Agents 기본 제공 |
| **테스트 및 CI/CD** | Prompt Flow Batch Run | **`azure-ai-evaluation` (`evaluate()`) + Pytest + OpenTelemetry** |
| **권장 전략** | 기존 레거시 플로우 유지보수 | **모든 신규 생성형 AI 및 에이전트 프로젝트의 2026 표준** |

---

## 14. 실전 장애 대응 플레이북 & AI-103 / AI-900 Domain 2 고난도 시험 함정

### 14.1 에이전트·모델 커스터마이징 장애 진단 테이블

| 장애/이슈 현상 | 근본 원인 | 진단 방법 | 해결 조치 |
| :--- | :--- | :--- | :--- |
| **에이전트가 Tool을 40개 붙였더니 엉뚱한 함수를 호출하거나 파라미터 누락** | 단일 컨텍스트에 과도한 Tool JSON Schema가 들어가 Attention 분산 | OpenTelemetry `execute_tool` Span의 실패율 및 인자 스키마 점검 | 도메인별 **Connected Agents(하위 에이전트 3~5개)** 로 분리하고 각 에이전트당 도구 5~8개 이하 유지 |
| **SFT 파인튜닝 모델을 배포했는데 1주일 뒤 예상치 못한 고정 비용이 크게 청구됨** | Fine-tuned Dedicated 배포는 토큰 호출이 0건이어도 **시간당 호스팅 요금** 발생 | Azure Cost Management의 `Fine-tuned Model Hosting` 미터 확인 | 트래픽이 없는 개발/야간 환경은 배포를 삭제(모델 레지스트리엔 보존)하거나 Serverless/Developer 호스팅 전환 |
| **에이전트가 사내 메일 본문을 요약하다가 갑자기 외부 주소로 기밀을 메일 발송 시도** | 메일 본문 속 간접 인젝션(XPIA)에 의해 도구 호출이 탈취됨 | Content Safety `Prompt Shields` 및 `Task Adherence` 로그 확인 | 입력 문서에 **Prompt Shields(XPIA)** 활성화 + 도구 실행 전 **Task Adherence / HITL 승인** 강제 |
| **Reasoning 모델(`o3` / `o4-mini`)에 `temperature=0.0` 을 전달하자 400 Bad Request 발생** | Reasoning 모델 시리즈는 `temperature`, `top_p` 대신 `reasoning_effort` (`low`/`medium`/`high`) 사용 | HTTP 400 응답의 `Unsupported parameter` 메시지 확인 | 파라미터에서 `temperature` 제거하고 `reasoning_effort` 로 추론 깊이 제어 |

### 14.2 AI-103 / AI-900 Domain 2 고난도 실전 함정 (추가 6선)

1. **함정 6 — "매주 바뀌는 제품 가격표와 재고 수량을 LLM이 정확히 답하게 하려고 SFT Fine-Tuning을 수행한다"**:
   - Fine-Tuning은 **출력 포맷·어조·도메인 스타일** 을 학습시킬 뿐 실시간 사실 지식 주입용이 아닙니다. 최신 가격·재고는 반드시 **RAG(Azure AI Search)** 또는 **Function/OpenAPI/MCP 실시간 도구 호출** 이 정답입니다.
2. **함정 7 — "에이전트가 Python으로 복잡한 복리 이자 계산과 PDF 차트를 만들 때 LLM 시스템 프롬프트에 '정확히 계산하라'고 지시한다"**:
   - LLM 텍스트 생성만으로는 다자리 수 산술 오차가 반드시 발생합니다. 정확한 계산·데이터 가공·파일 생성은 **Sandbox Code Interpreter (microVM)** 를 활성화해야 합니다.
3. **함정 8 — "EU 데이터 주권이 엄격한 프로젝트에서 에이전트에 `Bing Grounding` 도구를 켜고 고객 이름을 포함한 검색을 수행한다"**:
   - `Bing Grounding` 은 **Azure DPA 및 EU Data Boundary 외부** 에서 실행되므로, PII나 기밀 정보가 검색 쿼리로 나가면 규제 위반입니다. 사내 폐쇄 검색은 **Azure AI Search** 를 쓰고, Bing 사용 시 쿼리에서 PII를 제거해야 합니다.
4. **함정 9 — "Structured Outputs (`json_schema`, `strict: true`)을 쓰면 모델이 만들어내는 JSON 값의 사실 여부(환각)도 100% 보장된다"**:
   - `json_schema` 는 **구문/타입/필수 키 구조(Syntax & Schema)** 만 100% 보장할 뿐, 필드 안에 채워진 값의 사실적 정확성(Groundedness)을 보장하지는 않습니다. 사실 검증은 RAG + Groundedness Detection으로 별도 처리해야 합니다.
5. **함정 10 — "멀티 에이전트 시스템에서 AI Red Teaming 시뮬레이션을 돌렸더니 `Groundedness` 점수가 4.8점이 나왔으므로 탈옥 공격에도 안전하다"**:
   - `Groundedness` 는 정상 질의의 문맥 충실도 지표일 뿐 보안 방어율이 아닙니다. 탈옥·간접 인젝션 방어는 **AI Red Teaming Agent (`Attack Success Rate, ASR`)** 와 **IndirectAttackEvaluator** 로 별도 검증해야 합니다.
6. **함정 11 — "신규 에이전트 프로젝트를 시작할 때 Microsoft Learn 최신 가이드에 맞춰 레거시 Assistants API의 Thread Polling 루프를 구현한다"**:
   - 신규 구현에서는 다중 Polling이 필요 없고 내장 도구·Reasoning·상태 체인을 단일 API로 통합한 **Responses API** 또는 **Foundry Agent Service** 가 표준입니다.
