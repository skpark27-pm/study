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
