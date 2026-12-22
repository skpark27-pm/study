# 🔍 Domain 4: Azure AI Search RAG · 문서 추출 & Responsible AI (15–20%)

> **엔터프라이즈 RAG의 정확도와 안전성은 LLM이 아니라 "검색 파이프라인(Hybrid + Semantic L2 + ACL)"과 "Content Safety(Prompt Shields)"에서 결정된다**  
> 공식 참조: [Azure AI Search Hybrid](https://learn.microsoft.com/en-us/azure/search/hybrid-search-overview) · [Security Trimming](https://learn.microsoft.com/en-us/azure/search/search-security-trimming-for-azure-search) · [Document Intelligence](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/overview) · [Prompt Shields](https://learn.microsoft.com/en-us/azure/ai-services/content-safety/concepts/jailbreak-detection)

---

## 1. Azure AI Search 하이브리드 RAG & ACL 보안 트리밍

<figure class="textbook-figure">
  <img src="./assets/images/03_azure_openai_rag_search.svg" alt="Azure OpenAI 및 Azure AI Search 엔터프라이즈 하이브리드 RAG 아키텍처" />
  <figcaption><strong>[그림 3]</strong> Indexer · Skillsets · Integrated Vectorization 인덱싱 파이프라인과 Pre-Filter ACL → Hybrid(BM25+Vector RRF) → Semantic Ranker L2 질의 흐름</figcaption>
</figure>

### 1.1 최고의 검색 품질을 만드는 4단계 Retrieval 파이프라인 (시험·실무 정석!)

1. **Pre-Filtering (`$filter` ACL 보안 트리밍)**: 인덱스에 Entra ID `allowedGroups`/`allowedUsers` 필드를 `filterable=true`로 저장하고, 검색 시 OData `$filter`를 **가장 먼저 적용**해 권한 없는 문서가 점수 계산이나 LLM 컨텍스트에 아예 진입하지 못하도록 차단합니다.
2. **Parallel Hybrid Retrieval (L1)**: **BM25 전문 키워드 검색**(제품 코드·고유명사 강점)과 **HNSW 벡터 검색**(의미 유사도 강점)을 동시에 실행합니다.
3. **Reciprocal Rank Fusion (RRF)**: 키워드 검색 결과와 벡터 검색 결과의 순위를 수동 가중치 튜닝 없이 단일 후보 목록으로 균형 병합합니다.
4. **Semantic Ranker (L2 Reranking)**: Microsoft Bing 기반 심층 언어 모델이 1차 후보 상위 50개를 문맥 관련성 기준으로 재정렬하고, 핵심 요약 캡션(Semantic Captions)과 답변을 추출합니다.

### 1.2 Document Intelligence × RAG 결합 패턴
- 복잡한 다단 PDF·표(Table)·체크박스를 단순 텍스트 파서로 쪼개면 표 구조가 깨져 RAG 정확도가 급락합니다.
- **실무 정석**: **Azure AI Document Intelligence `prebuilt-layout` 모델**로 문서를 **Markdown 포맷(표·제목 계층 보존)**으로 변환한 뒤, Azure AI Search의 **Integrated Vectorization(Split Skill + Azure OpenAI Embedding Skill)**으로 인덱싱합니다.
- 송장(`prebuilt-invoice`), 영수증(`prebuilt-receipt`), 신분증(`prebuilt-idDocument`)은 학습 없이 사전 구축 모델로 즉시 추출하며, 사내 특수 양식은 최소 5개 샘플로 Custom Extraction(Template/Neural) 모델을 학습합니다.

---

## 2. Microsoft Responsible AI 6대 원칙 & Azure AI Content Safety

<figure class="textbook-figure">
  <img src="./assets/images/05_azure_responsible_ai_safety.svg" alt="Microsoft Responsible AI 6대 원칙 및 Azure AI Content Safety" />
  <figcaption><strong>[그림 5]</strong> Microsoft Responsible AI 6대 원칙과 Azure AI Content Safety 4대 방어(유해 필터 · Direct/Indirect XPIA Prompt Shields · Groundedness · Protected Material)</figcaption>
</figure>

### 2.1 Azure AI Content Safety 4대 방어 요약 (AI-103 최빈출!)

| 방어 기능 | 방어 대상 | 실무 핵심 포인트 |
| :--- | :--- | :--- |
| **1. 4대 유해 콘텐츠 필터** | Hate · Sexual · Violence · Self-Harm | 심각도 0/2/4/6 임계치 세밀 조정 + 텍스트/이미지 멀티모달 + Custom Blocklists |
| **2. Prompt Shields** | **직접 탈옥(User Prompt Attack)** + **간접 문서 공격(Document Attack / XPIA)** | 외부 RAG 문서·이메일·웹페이지에 숨겨진 프롬프트 인젝션(XPIA)을 실시간 차단 |
| **3. Groundedness Detection** | RAG·요약 환각(Hallucination) | 응답이 제공된 출처 문서에 근거하는지 탐지하고 필요 시 **자동 교정(Correction)** |
| **4. Protected Material** | 저작권 텍스트(가사·기사) & 오픈소스 코드 복제 | Microsoft Customer Copyright Commitment(저작권 면책) 요건 충족의 핵심 필터 |


---

## 5. 실전 Microsoft Foundry SDK · Azure AI Search Hybrid Query & Content Safety Lab

```python
from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizableTextQuery, QueryType

# Keyless 인증(Entra ID Managed Identity)으로 Azure AI Search Hybrid + Semantic Reranker 호출
search_client = SearchClient(
    endpoint="https://corp-ai-search.search.windows.net",
    index_name="enterprise-kb-index",
    credential=DefaultAzureCredential()
)

results = search_client.search(
    search_text="연차 이월 규정 2026", # 1. BM25 키워드 검색
    vector_queries=[
        VectorizableTextQuery(
            text="연차 이월 규정 2026", # 2. Integrated Vectorization 자동 임베딩
            k_nearest_neighbors=50,
            fields="content_vector"
        )
    ],
    filter="allowed_groups/any(g: g eq 'hr-staff-oid')", # 3. Document-Level ACL Security Trimming
    query_type=QueryType.SEMANTIC,                       # 4. L2 Semantic Ranker 재정렬
    semantic_configuration_name="kb-semantic-config",
    top=5
)
```

### Azure AI 보안 & 거버넌스 4중 방어선 (Defense in Depth)
1. **네트워크 계층**: `PublicNetworkAccess = Disabled` + **Private Endpoint** + Managed VNet.
2. **인증 계층**: `disableLocalAuth = true` (API 키 완전 비활성화) + **Entra ID Managed Identity** (`Cognitive Services OpenAI User`).
3. **입출력 가드레일**: **Azure AI Content Safety** (4대 유해 카테고리) + **Prompt Shields** (UPIA 직접 탈옥 + **XPIA** RAG 문서 간접 인젝션 차단) + **Groundedness Detection**.
4. **감사 & 데이터 거버넌스**: **Microsoft Purview DSPM for AI** + **Application Insights OpenTelemetry Tracing** + **Customer-Managed Keys (CMK)**.


---

## 6. 실전 Microsoft Azure AI Evaluation · Observability · 비용/토큰 최적화 심화

### 6.1 Foundry Evaluation 지표 5종 & 자동화 파이프라인
| 평가 지표 | 측정 대상 | 권장 임계치 & 개선 방법 |
| :--- | :--- | :--- |
| **Groundedness (근거성)** | 답변이 RAG 검색 컨텍스트에 실제 존재하는 내용인지 여부 (환각 측정) | 4.0+/5.0 (미달 시 **Semantic Ranker** 활성화 및 청킹 크기 조정) |
| **Relevance (관련성)** | 답변이 사용자 질문 의도에 직접 답했는지 여부 | 4.0+/5.0 (시스템 프롬프트 지시 구체화) |
| **Retrieval Score** | 검색된 Top-K 문서가 질문 답변에 필요한 정보를 포함했는지 여부 | 미달 시 **Hybrid Search (BM25 + Vector)** 적용 |
| **Coherence / Fluency** | 문장의 논리적 일관성과 자연스러움 | — |
| **Attack Success Rate (ASR)** | AI Red Teaming 시뮬레이션에서 탈옥/XPIA 공격이 성공한 비율 | **0% 목표** (**Prompt Shields** 강도 상향) |

### 6.2 Prompt Caching & Reasoning Token 비용 관리
- Azure OpenAI는 **1,024토큰 이상의 공통 프리픽스(시스템 프롬프트 + Few-shot 예시)** 에 대해 자동 **Prompt Caching (50% 입력 토큰 할인)** 을 제공합니다. 따라서 정적 지시문은 항상 메시지 배열의 **가장 앞(System Prompt)** 에 배치하고, 동적 사용자 질문/날짜는 맨 뒤에 두어야 캐시 히트율이 극대화됩니다!


---

## 5. 실전 Microsoft Foundry Prompt Flow · RAG 청킹 & Document Intelligence 심화

### 5.1 Azure AI Document Intelligence 모델 선택 매트릭스
| 모델 유형 | 지원 문서 | 출력 결과 | 시험 선택 기준 |
| :--- | :--- | :--- | :--- |
| **Read** | 일반 스캔 PDF, 이미지 | 텍스트 라인, 단어, 언어 감지 | 단순 대량 OCR 텍스트 추출만 필요할 때 |
| **Layout** | 다단 PDF, 보고서, 표 포함 문서 | 텍스트 + **표(Tables) + 선택 마크 + 마크다운 구조** | **RAG 파이프라인용 문서 파싱(Chunking) 표준!** |
| **Prebuilt** | 영수증, 송장(Invoice), 신분증(ID), 명함, W-2 | 사전 학습된 표준 키-값 필드 자동 추출 | 별도 라벨링 없이 즉시 영수증/송장 처리 시 |
| **Custom Extraction / Classification** | 사내 고유 양식(보험 청구서, 선하증권 등) | 5~10장 샘플 라벨링으로 커스텀 필드 추출 | Prebuilt에 없는 기업 고유 서식 처리 시 |
