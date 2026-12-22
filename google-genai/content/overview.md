# Google Gen AI & ADK Intensive 마스터 가이드 (Gemini · Kaggle 5-Day · Multi-Agent)

> **Google 공식 무료 생성형 AI & AI 에이전트 커리큘럼(Kaggle 5-Day Gen AI Intensive · Kaggle 5-Day AI Agents Intensive · Google Cloud Skills Boost Generative AI Learning Path · Gemini API & `google-genai` SDK · Google ADK)** 을 하나의 실전 아키텍처 체계로 통합 정리한 심층 교재 및 **2,000문항 고난도 무중복 CBT**입니다.

<figure class="textbook-figure">
  <img src="images/01_google_genai_5day_roadmap.svg" alt="Google Gen AI & Agents Intensive 5-Day Architecture Roadmap" />
  <figcaption><strong>[그림 1]</strong> Google &amp; Kaggle 5-Day Gen AI · AI Agents 커리큘럼 4대 도메인 통합 아키텍처 로드맵</figcaption>
</figure>

---

## 1. 커리큘럼 개요 및 학습 철학

구글의 **5-Day Gen AI Intensive**와 **5-Day AI Agents Intensive**, 그리고 **Google Cloud Skills Boost Generative AI Path**는 단순 프롬프트 요령을 넘어 **프로덕션 수준의 Gemini 멀티모달 시스템과 자율 멀티에이전트 아키텍처**를 설계·평가·보안·배포하는 풀스택 엔지니어링 역량을 다룹니다.

본 포털은 기존 5일 집중 과정의 핵심 백서(Whitepaper)와 코드랩을 **4대 핵심 엔지니어링 도메인(각 25% · 500문항, 총 2,000문항)** 으로 재구성하여, AI 엔지니어·MLOps 엔지니어·AI PM이 실무 설계 트레이드오프를 즉시 판단할 수 있도록 구성했습니다.

| 구분 | Google Gen AI & ADK Intensive (본 트랙) | 실무 적용 및 검증 핵심 포인트 |
| :--- | :--- | :--- |
| **학습 체계** | **4대 통합 도메인 (D1·D2·D3·D4 각 25%)** | 프롬프트/캐싱 → RAG/Grounding → ADK 멀티에이전트 → 튜닝/평가/보안/배포 |
| **공식 평가 기준** | **60문항 · 90분** (75% 이상 Mastery) | 유사 패턴 비교, 비용(FinOps)·지연(Latency)·보안(Model Armor) 트레이드오프 |
| **핵심 SDK & 런타임** | **`google-genai` 통합 SDK · `google-adk` · `vertexai`** | AI Studio 빠른 실험 → Vertex AI 엔터프라이즈(Agent Engine / Cloud Run / GKE) |
| **핵심 프로토콜** | **MCP (`MCPToolset`) · A2A (`Agent2Agent`)** | Agent↔Tool 표준화(MCP) 및 이기종 Agent↔Agent 수평 협업(A2A) |

---

## 2. 4대 핵심 도메인 학습 로드맵

### Domain 1: Foundational Models, Gemini Multimodal & Prompt Engineering (25% · 500문항)
* **Kaggle Day 1 백서 & Gemini API 핵심**: 트랜스포머 어텐션/추론 메커니즘과 **Gemini 네이티브 멀티모달리티**(텍스트·이미지·오디오·비디오·PDF 단일 컨텍스트 통합 처리).
* **추론 제어 & 구조화 출력**: `ThinkingConfig`(`thinking_budget` / `thinking_level` / `include_thoughts`), **Structured Output**(`response_mime_type="application/json"` + Pydantic `response_schema` 기반 Constrained Decoding), Enum 분류 및 `reasoning-before-label` 필드 설계.
* **컨텍스트 경제학 & SDK**: **1M+ Long Context Window** 활용 경계, **Explicit Context Caching**(`client.caches.create` + TTL) vs **Implicit Prefix Caching**(정적 프리픽스 고정 설계), **Gemini Batch API**(50% 비용 절감), 통합 `google-genai` Python SDK(AI Studio ↔ Vertex AI 이식성).

### Domain 2: Embeddings, Vector Stores & Grounded RAG (25% · 500문항)
* **임베딩 & 차원 최적화**: `gemini-embedding-001` 비대칭 `task_type`(`RETRIEVAL_DOCUMENT` vs `RETRIEVAL_QUERY`), **Matryoshka Representation Learning(MRL)** 기반 `output_dimensionality` 압축 및 L2 정규화, `multimodalembedding@001` 공유 시각-텍스트 공간.
* **벡터 엔진 & 하이브리드 검색**: **Vertex AI Vector Search**(ScaNN 10억+ 벡터 초저지연) vs **Cloud SQL / AlloyDB `pgvector`**(ACID 트랜잭션·SQL 조인·RBAC) vs **Semantic Cache**, Dense + Sparse(BM25) + **RRF(Reciprocal Rank Fusion)** + Cross-Encoder **Vertex AI Ranking API**.
* **그라운딩 & 고급 RAG**: **Grounding with Google Search**(`types.Tool(google_search=...)`), **Vertex AI Search** 완전 관리형 RAG, Contextual Chunking / Parent-Child(Small-to-Big), **Query Decomposition · HyDE · Corrective RAG(CRAG)**, **RAG Triad**(Context Relevance · Groundedness · Answer Relevance).

### Domain 3: Google Agent Development Kit (ADK) & Multi-Agent Workflows (25% · 500문항)
* **Kaggle Day 3 & 5-Day AI Agents Intensive 핵심**: Think-Act-Observe ReAct 루프와 Google 공식 코드 우선(Code-First) 프레임워크 **Google ADK(`google-adk`)**.
* **에이전트 & 도구 패턴**: `LlmAgent`(`Agent`), Python Type Hint + Google Docstring 기반 `FunctionTool` 및 `ToolContext`, **`AgentTool`(제어권 유지·결과 회수)** vs **`sub_agents` Transfer(제어권 이양)**, 비가역 작업 **Human-in-the-Loop(HITL)** 승인 게이트.
* **결정론적 워크플로우 & 상태 관리**: `SequentialAgent`(`output_key` 파이프라인), `ParallelAgent`(Fan-out/Fan-in ·Race Condition 회피), `LoopAgent`(`max_iterations` + `escalate=True` Evaluator-Optimizer), Router/Dispatcher. **Session State Prefix**(`none` / `user:` / `app:` / `temp:`), `MemoryService`(Vertex AI Memory Bank), `ArtifactService`, **Lifecycle Callbacks**(`before_model_callback` / `before_tool_callback`).
* **표준 프로토콜**: **MCP(`MCPToolset`)** 를 통한 N+M 도구 표준화 및 **A2A(Agent2Agent Protocol)** `AgentCard` 기반 조직 간 에이전트 협업, Context Compaction.

### Domain 4: Domain Adaptation, GenAI MLOps & Production-Ready AI (25% · 500문항)
* **Kaggle Day 4 & 5(도메인 특화 & GenAI MLOps)**: **Prompt → RAG → SFT(LoRA/PEFT) → Model Distillation(Teacher Pro → Student Flash)** 의사결정 트리, `Gemma` 오픈 웨이트 모델 자체 호스팅, DPO/RLHF 정렬과 Catastrophic Forgetting 방지.
* **정량 평가 & 관측성**: Vibe Check를 대체하는 **Vertex AI GenAI Evaluation(`EvalTask`)** LLM-as-a-Judge(Position/Verbosity Bias 완화), **Agent Trajectory Evaluation**(Exact/In-Order Match, Precision/Recall), **OpenTelemetry** Cloud Trace Span 계측, Golden Dataset CI/CD 게이트.
* **AI 보안 & 프로덕션 서빙**: **Google Cloud Model Armor**(AI Firewall — 직접/간접 프롬프트 인젝션·탈옥·악성 URL 차단 + Sensitive Data Protection PII 마스킹), Confused Deputy 방어, **VPC Service Controls(VPC-SC) · CMEK · Zero Data Retention**, **Vertex AI Agent Engine** vs **Cloud Run**(SSE · `min-instances` · ALB Service Extensions) vs **GKE vLLM/JetStream**, **Provisioned Throughput** vs 종량제 + 429 Exponential Backoff.

---

## 3. 실전 아키텍처 설계 황금률 6원칙

1. **가장 가볍고 결정론적인 해법부터 적용하라 (Prompt → Caching/RAG → Workflow → SFT)**: 최신 지식이 필요하면 파인튜닝(SFT)이 아니라 **RAG / Grounding**을 쓰고, 정해진 순서 파이프라인에는 `LlmAgent` 자유 판단 대신 **`SequentialAgent` / `ParallelAgent`** 를 사용하세요.
2. **토큰 비용과 TTFT를 아키텍처 1급 지표로 다뤄라**: 모든 요청에 Pro 모델을 쓰지 말고 **Flash-Lite / Flash / Pro 티어 라우팅**, 정적 프리픽스 고정(**Implicit Caching**), 대형 고정 컨텍스트 재사용(**Explicit Caching**), 비동기 대량 처리(**Batch API**)를 결합하세요.
3. **자유 텍스트 파싱 대신 Constrained Decoding(`response_schema`)을 강제하라**: 프로덕션 파이프라인에서 LLM 출력이 JSON으로 깨지는 것을 막으려면 프롬프트 부탁이 아니라 `response_mime_type='application/json'`과 Pydantic `response_schema`를 쓰세요.
4. **에이전트 간 위임의 제어권 방향을 구분하라**: 부모가 결과를 받아 계속 종합해야 하면 **`AgentTool`**, 하위 전문가에게 대화 주도권을 완전히 넘겨야 하면 **`sub_agents` Transfer**를 선택하세요.
5. **보안은 프롬프트 문구가 아니라 코드·인프라 계층에서 강제하라**: "비밀을 말하지 마라"는 지시문 대신 **ADK `before_model_callback` / `before_tool_callback`**, **Model Armor + SDP**, 사용자 위임 최소 권한(OAuth/IAM), **VPC-SC + CMEK**로 방어하세요.
6. **Vibe Check 대신 Trajectory + Golden Dataset `EvalTask`로 배포 게이트를 세워라**: 에이전트 업데이트 전 도구 호출 경로(Trajectory)와 근거성(Groundedness)을 자동 평가하고 모델 버전을 고정(Pinning)하세요.

---

## 4. 공식 무료 학습 코스 & 1차 문서 레퍼런스

| 학습 플랫폼 / 문서 | 공식 링크 (Primary Free Resources) | 핵심 학습 내용 및 활용법 |
| :--- | :--- | :--- |
| **Kaggle 5-Day Gen AI Intensive** | [Kaggle 5-Day Gen AI Intensive Course with Google ↗](https://www.kaggle.com/learn-guide/5-day-genai) | Google 연구진 백서 + Gemini API 코드랩 (Day 1~5: 프롬프트·임베딩/RAG·에이전트·SFT·MLOps) |
| **Kaggle 5-Day AI Agents Intensive** | [Kaggle 5-Day AI Agents Intensive Course with Google ↗](https://www.kaggle.com/learn-guide/5-day-agents) | Google ADK 기반 멀티에이전트 아키텍처, MCP/A2A, 세션·메모리, Trajectory 평가 & 배포 |
| **Google Cloud Skills Boost** | [Google Cloud Generative AI Learning Path ↗](https://www.cloudskillsboost.google/paths/118) | 무료 온디맨드 과정·실습 랩(Vertex AI Studio, Gemini, Vector Search, Responsible AI, MLOps) |
| **Gemini API 공식 문서** | [Google AI for Developers — Gemini API Docs ↗](https://ai.google.dev/gemini-api/docs) | `google-genai` 통합 Python SDK, Structured Output, Thinking Mode, Context Caching, Grounding |
| **Google ADK 공식 문서** | [Agent Development Kit (ADK) Documentation ↗](https://google.github.io/adk-docs/) | `LlmAgent`, Workflow Agents, `MCPToolset`, A2A, Session/Memory/Artifact, Agent Engine 배포 |
| **Vertex AI GenAI & Model Armor** | [Google Cloud Vertex AI Generative AI Docs ↗](https://cloud.google.com/vertex-ai/generative-ai/docs) | Vertex AI Evaluation(`EvalTask`), Vector Search, Model Armor, VPC-SC, Agent Engine 프로덕션 가이드 |
