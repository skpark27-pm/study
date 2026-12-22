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
