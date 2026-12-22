# Domain 2: Embeddings, Vector Stores & Grounded RAG (25%)

> **핵심 목표**: Google & Kaggle 5-Day Gen AI Intensive Day 2 백서를 중심으로 **Gemini Embeddings (`gemini-embedding-001` / `task_type` / Matryoshka MRL)**, **Vertex AI Vector Search (ScaNN) vs Cloud SQL/AlloyDB `pgvector` vs Vertex AI Search**, **Grounding with Google Search**, **Hybrid Retrieval (Dense + BM25 + RRF + Reranker)**, **Multimodal & Agentic RAG**, 그리고 **RAG Triad 정량 평가**까지 검색 증강 생성(RAG)의 모든 엔지니어링 트레이드오프를 마스터합니다.

---

## 1. 임베딩(Embeddings) 아키텍처 & Matryoshka(MRL) 최적화

**임베딩(Embedding)** 은 텍스트, 이미지, 오디오 등의 고차원 비정형 데이터를 의미적 유사성이 기하학적 거리(코사인 유사도, 내적, L2 거리)로 보존되는 밀집 수치 벡터(Dense Vector) 공간으로 투영하는 표현 학습 기술입니다.

### 1.1 비대칭 검색을 위한 `task_type` 분리 설계

RAG에서 사용자가 입력하는 짧은 질문(`"환불 기한이 며칠인가요?"`)과 지식 베이스에 저장된 긴 문서 청크(`"제5조 전자상거래 청약철회 규정... 배송 완료 후 7일 이내..."`)는 길이와 문체, 정보 밀도가 완전히 다릅니다.

Google Gemini Embedding API(`gemini-embedding-001` 등)는 이 비대칭성을 해결하기 위해 **`task_type`** 파라미터를 제공합니다:

| `task_type` 값 | 적용 대상 | 내부 최적화 목적 |
| :--- | :--- | :--- |
| **`RETRIEVAL_DOCUMENT`** | 벡터 DB에 색인(Index)할 문서 청크 (+ `title` 필드) | 검색 질의가 찾아오기 좋은 포괄적 의미 공간에 문서 배치 |
| **`RETRIEVAL_QUERY`** | 사용자의 실시간 검색 질의(Query) | 긴 문서 청크와 정렬되도록 짧은 질문 벡터를 비대칭 매핑 |
| **`SEMANTIC_SIMILARITY`** | 두 문장의 유사도 비교 (Semantic Cache 등) | 대칭적 의미 거리 측정 최적화 |
| **`CLASSIFICATION` / `CLUSTERING`** | 지도 분류 피처 생성 / 비지도 군집화 | 클래스 분리 경계 및 군집 응집도 극대화 |
| **`CODE_RETRIEVAL_QUERY`** | 자연어 질의로 소스 코드 스니펫 검색 | 자연어 의도와 프로그래밍 코드 구문 간 교차 정렬 |

### 1.2 Matryoshka Representation Learning (MRL) 차원 압축 & L2 정규화

고차원 임베딩(예: 3,072차원 float32 = 벡터 1개당 12KB)을 수천만 건 메모리에 상주시키면 HNSW/ScaNN 인덱스 RAM 비용과 검색 지연이 급격히 불어납니다. **Matryoshka(러시아 인형) 학습**이 적용된 Gemini 임베딩은 **가장 중요한 의미 정보를 앞쪽 차원(Prefix Dimensions)에 집중**시키므로, `output_dimensionality`를 `768` 또는 `512`로 줄여도 검색 정확도(NDCG) 손실은 1~2% 내외로 억제하면서 스토리지와 메모리 비용을 **4~6배 절감**할 수 있습니다.

#### [실전 Lab 1] `google-genai` SDK로 비대칭 MRL 임베딩 생성 & L2 정규화

```python
import numpy as np
from google import genai
from google.genai import types

client = genai.Client()

def embed_documents(texts: list[str], titles: list[str], dim: int = 768) -> np.ndarray:
    res = client.models.embed_content(
        model="gemini-embedding-001",
        contents=texts,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=dim,
            # Vertex/문서 색인 시 제목 컨텍스트가 있다면 title 결합 권장
        ),
    )
    vecs = np.array([e.values for e in res.embeddings], dtype=np.float32)
    # 핵심: 3072 -> 768 등 차원 축소(MRL) 시 반드시 Unit L2 Normalization 재적용!
    norms = np.linalg.norm(vecs, axis=1, keepdims=True)
    return vecs / np.clip(norms, 1e-12, None)

def embed_query(query: str, dim: int = 768) -> np.ndarray:
    res = client.models.embed_content(
        model="gemini-embedding-001",
        contents=query,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=dim,
        ),
    )
    vec = np.array(res.embeddings[0].values, dtype=np.float32)
    return vec / np.clip(np.linalg.norm(vec), 1e-12, None)

doc_matrix = embed_documents(
    ["전자상거래법에 따라 단순 변심 환불은 수령 후 7일 이내 가능합니다."],
    ["환불 정책"],
)
q_vec = embed_query("주문 취소 및 반품 가능 기한")
print("Cosine Similarity:", float(doc_matrix[0] @ q_vec))
```

> **🎯 실전/시험 함정 (차원 축소 후 L2 정규화 누락)**:
> 3,072차원 전체 벡터는 단위 길이(Norm = 1.0)로 정규화되어 나오지만, `output_dimensionality=768`로 잘라낸 벡터는 길이가 1.0이 아닙니다. 내적(Dot Product) 기반 벡터 DB에 넣기 전 L2 정규화를 생략하면 벡터 크기 편향 때문에 유사도 순위가 왜곡됩니다.

### 1.3 `multimodalembedding@001` vs VLM 캡셔닝 RAG

* **`multimodalembedding@001` (1408차원 공유 공간)**: 텍스트·이미지·비디오 세그먼트를 동일한 벡터 공간에 사상합니다. 패션 상품 이미지 유사 검색, 로고/디자인 탐색, 비디오 장면 검색처럼 **시각적 외형 자체**가 검색 키일 때 최적입니다.
* **VLM 기반 텍스트 변환 RAG**: 재무제표 스캔 PDF, 복잡한 설계 스펙 표의 특정 수치(`"2025년 Q3 영업이익률은?"`)를 찾아야 할 때는 이미지 벡터 1개에 의존하면 정밀한 수치 매칭이 어렵습니다. **Gemini 멀티모달로 표와 차트를 구조화된 마크다운/설명 텍스트로 추출**한 뒤 텍스트 임베딩 + 하이브리드 검색을 태우는 것이 훨씬 정확합니다.

---

## 2. Vector Stores & Google 검색/그라운딩 엔진 선택 매트릭스

RAG 시스템을 구축할 때 "무조건 전용 벡터 DB부터 띄우자"는 접근은 소규모 PoC에서는 과잉 비용을, 엔터프라이즈 권한 체계에서는 동기화 악몽을 초래합니다.

| 솔루션 | 내부 알고리즘 / 강점 | 최적 규모 & 워크로드 | 운영 오버헤드 & 주의점 |
| :--- | :--- | :--- | :--- |
| **Vertex AI Search** (RAG Engine) | 완전 관리형 파싱·청킹·하이브리드·인용(Citation)·Grounding 점수 | 최소 운영 인력으로 사내 Drive/GCS/웹 문서 기반 **신속한 턴키 엔터프라이즈 RAG** 구축 | 커스텀 그래프 순회나 극도로 특수한 토크나이저 제어는 제한됨 |
| **Vertex AI Vector Search** | Google **ScaNN** 양자화/트리 파티셔닝, 스트리밍 인덱스 갱신, 메타데이터 `restricts` | **수천만~수십억 벡터**, QPS 수천 건의 **한 자릿수 ms 초저지연** 전용 ANN 서빙 | Dedicated 노드 상시 과금 발생 → 10만 건 미만 소규모에는 과잉 투자 |
| **AlloyDB / Cloud SQL `pgvector`** | PostgreSQL + **`scann` 인덱스**, ACID 트랜잭션, **SQL `JOIN` + RBAC 행 필터링** | 기존 RDB를 쓰는 SaaS에서 **테넌트 권한(`tenant_id`)·실시간 삭제 정합성**이 필수인 하이브리드 RAG | 수십억 건 초고QPS 워크로드는 DB CPU/메모리 경합으로 전용 Vector Search 분리 권장 |
| **Grounding with Google Search** | 실시간 Google Search 인덱스 연결 + `grounding_metadata` 웹 출처 URL 반환 | 학습 기준일 이후 최신 뉴스·주가·법령 개정 등 **공개 웹 실시간 사실 검증** | **사내 비공개 데이터 검색 불가** (기밀 질의 시 데이터 외부 검색 노출 주의) |

#### [실전 Lab 2] Grounding with Google Search + 출처 메타데이터 추출

```python
from google import genai
from google.genai import types

client = genai.Client()

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Google Agent Development Kit(ADK)과 A2A 프로토콜의 최신 릴리스 핵심 기능을 요약해 주세요.",
    config=types.GenerateContentConfig(
        # 실시간 공개 웹 검색 도구를 모델에 직접 연결
        tools=[types.Tool(google_search=types.GoogleSearch())],
        temperature=0.2,
    ),
)

print(response.text)

# 신뢰성 검증: 모델이 실제로 검색한 쿼리와 인용 웹 출처 추출
gm = response.candidates[0].grounding_metadata
if gm:
    print("실행된 웹 검색어:", gm.web_search_queries)
    for chunk in (gm.grounding_chunks or []):
        if chunk.web:
            print(f" - [{chunk.web.title}] {chunk.web.uri}")
```

---

## 3. 고품질 Retrieval 엔지니어링: Chunking · Hybrid · Reranking

단순히 문서를 500자씩 잘라 벡터 DB에 넣고 코사인 Top-5를 뽑는 **Naive RAG**는 프로덕션에서 50~60% 수준의 정확도에 머무르기 쉽습니다. 실전 정확도를 90%+로 끌어올리는 4대 핵심 기법은 다음과 같습니다.

### 3.1 Layout-Aware Parsing & Parent-Child (Small-to-Big) Chunking

1. **레이아웃 보존 파싱**: 2단 컬럼 PDF나 병합 셀이 있는 재무 표를 `pypdf` 평문 추출기로 읽으면 좌측 문장과 우측 문장이 한 줄로 합쳐져 의미가 파괴됩니다. **Document AI Layout Parser** 또는 **Gemini 멀티모달 페이지 마크다운 변환**을 거쳐 표와 제목 계층(`#`, `##`)을 먼저 복원하세요.
2. **Contextual Header 주입 & Parent-Child (Small-to-Big)**:
   * 모든 하위 청크(Child, 예: 256 토큰) 앞에 `[문서명: 2026 인사규정 > 제4장 출장비 > 해외 체재비]` 계층 컨텍스트를 선행 부착해 임베딩합니다.
   * 벡터 검색은 정밀한 **Child 청크**로 매칭하되, LLM 프롬프트에는 해당 Child가 속한 온전한 **Parent 섹션(예: 1,000~1,500 토큰)** 을 꺼내어 전달함으로써 문맥 절단 문제를 근본적으로 해결합니다.

### 3.2 Hybrid Retrieval (Dense + Sparse BM25 + RRF) & 2단계 Cross-Encoder Reranking

```
[사용자 질의]
   ├──▶ 1-A. Dense Vector Search (의미·동의어 검색) ── Top 50 ─┐
   │                                                           ▼
   └──▶ 1-B. Sparse BM25 / Keyword (에러코드·품번 정확 일치) ──▶ [RRF 순위 융합 (Top 50)]
                                                                       │
                                                                       ▼
                                                        2. Cross-Encoder Reranker
                                                        (Vertex AI Ranking API)
                                                                       │
                                                                       ▼ Top 5 정밀 근거
                                                           [Gemini 생성 + 인용]
```

* **왜 Hybrid가 필수인가?**: Dense 임베딩은 `"서버 연결 시간 초과"`와 `"네트워크 타임아웃"`은 잘 잇지만, **`ERR_GW_504_X9`** 나 **`SKU-2026-B7`** 같은 정확한 식별자 문자열 검색에는 취약합니다. 반대로 BM25만 쓰면 동의어를 못 잡습니다.
* **왜 RRF(Reciprocal Rank Fusion)를 쓰는가?**: Dense 코사인 유사도(0.72~0.89)와 BM25 점수(4.5~28.1)는 분포 스케일이 완전히 달라 단순 덧셈이 불가능합니다. 순위 역수 합산 공식인 RRF를 쓰면 별도 가중치 튜닝 없이 안정적으로 융합됩니다:
  $$\text{RRF}(d) = \sum_{r \in \{ \text{Dense}, \text{Sparse} \}} \frac{1}{k + \text{rank}_r(d)} \quad (k = 60)$$
* **2단계 Cross-Encoder Reranker**: 1단계 Bi-Encoder는 질문과 문서를 따로 임베딩하므로 단어 간 미세한 상호작용을 놓칩니다. 1단계에서 Top-50을 추린 뒤 **Vertex AI Ranking API (`semantic-ranker-default-004`)** 같은 Cross-Encoder로 질문-문서 쌍을 직접 교차 채점해 Top-5만 LLM에 넘기면 **Lost-in-the-Middle 현상과 토큰 비용을 동시에 줄이면서 Precision@5를 극대화**할 수 있습니다.

---

## 4. Query Transformation · Agentic RAG · Long Context vs RAG 경계

### 4.1 Query Decomposition · HyDE · Corrective RAG (CRAG)

* **Query Decomposition**: `"Google Cloud Run과 Vertex AI Agent Engine의 콜드 스타트, 가격, 세션 관리 차이를 비교해줘"` 같은 복합 질문은 1개 벡터로 검색하면 세 주제가 희석됩니다. LLM이 질문을 3개의 독립 하위 질의로 분해해 병렬 검색 후 통합합니다.
* **HyDE (Hypothetical Document Embeddings)**: 사용자가 비전문 용어로 질문할 때, LLM이 먼저 가설적 정답 문서 단락을 1개 생성한 뒤 그 **가설 문서를 `RETRIEVAL_DOCUMENT` 공간과 유사한 문체로 임베딩**해 실제 문서를 찾습니다. (주의: 모델이 아예 모르는 사내 신규 프로젝트 코드명에는 환각 가설이 역효과를 낼 수 있음).
* **Corrective RAG (CRAG)**: 검색된 Top-5 청크를 LLM 생성기에 넣기 전 경량 평가자가 관련성 점수(Relevant / Ambiguous / Incorrect)를 판별합니다. 관련 청크가 없으면 억지로 답을 지어내지 않고 **질의를 재작성(Query Rewrite)해 재검색**하거나, 허용된 경우 **Google Search Grounding**으로 폴백하거나, `"사내 문서에서 근거를 찾을 수 없습니다"`로 안전하게 거절합니다.

### 4.2 Semantic Caching (임베딩 기반 초저지연 응답 캐시)

고객센터 FAQ처럼 상위 20%의 유사 질문이 전체 트래픽의 70%를 차지하는 환경에서는 LLM과 RAG 전체를 매번 돌리는 대신 앞단에 **Semantic Cache**를 둡니다.
* 사용자 질의 임베딩(`SEMANTIC_SIMILARITY`)이 캐시 내 기존 검증 질의와 **코사인 유사도 `>= 0.94`** 를 넘으면 즉시 캐시된 검증 답변을 10ms 내에 반환합니다.
* **치명적 함정**: `"내 이번 달 결제 내역 알려줘"` 같은 개인화 질의나 실시간 변동 데이터는 반드시 캐시 키에서 사용자/세션 스코프를 격리하거나 바이패스해야 타인의 개인정보가 캐시를 통해 유출되지 않습니다.

---

## 5. RAG Triad 정량 평가 & 장애 원인 분해

RAG 서비스의 답변 품질이 떨어졌을 때, 무작정 시스템 프롬프트만 고치는 것은 절반 이상의 원인을 놓치는 행위입니다. **RAG Triad** 프레임워크로 검색(Retrieval)과 생성(Generation)을 분리 계측해야 합니다.

| RAG Triad 축 | 측정 대상 | 실패 시 증상 | 근본 원인 및 해결책 |
| :--- | :--- | :--- | :--- |
| **1. Context Relevance** (`Recall / Precision@K`) | 질문 ↔ 검색된 컨텍스트 | 정답이 담긴 문서 자체가 Top-K에 안 들어옴 | 청킹 크기 재설계, `task_type` 분리, Hybrid(BM25)+RRF, Cross-Encoder Reranker 도입 |
| **2. Groundedness** (Faithfulness) | 검색된 컨텍스트 ↔ 최종 답변 | 컨텍스트에 없는 수치/규정을 모델이 자의적으로 날조(환각) | 프롬프트 지시 강화(`"근거 없으면 모른다고 답할 것"`), CRAG 관련성 게이트, **Vertex AI Eval** 감시 |
| **3. Answer Relevance** | 최초 사용자 질문 ↔ 최종 답변 | 근거에 충실하지만 정작 질문자가 묻지 않은 엉뚱한 내용 요약 | Query Decomposition 적용, 동문서답 프롬프트 개선 |

---

## 6. Domain 2 실전 함정 요약

> **🎯 시험 & 프로덕션 최빈출 함정 4선**:
> 1. **RBAC 멀티테넌시 유출**: 전사 문서를 단일 벡터 인덱스에 메타데이터 필터 없이 넣거나 필터링 전 Top-K를 먼저 자른 뒤 사후 필터링하면, 권한 없는 문서 때문에 정작 내 권한 문서가 Top-K에서 밀려나 0건이 반환됩니다(**Pre-filtering 필수**!).
> 2. **사내 기밀 질의에 Google Search Grounding 오용**: 비공개 사내 인사 규정 검색에 `google_search` 도구를 연결하면 검색되지도 않을뿐더러 질의 키워드가 외부 웹 검색으로 노출됩니다.
> 3. **Long Context vs RAG 이분법 함정**: 두 기술은 배타적이 아닙니다. **Hybrid RAG + Reranker**로 10만 건 중 관련 문서 10개를 골라낸 뒤, 해당 문서 **전문을 Gemini 1M Long Context에 통째로 넣어** 전역 맥락을 종합하는 결합 패턴이 최강입니다.
> 4. **단일 지표 맹신**: `Precision@5`만 높이고 `Recall`이 낮으면 필요한 복합 근거가 누락되고, 반대로 `Top-50`을 다 넣으면 `Lost-in-the-Middle`과 토큰 비용 폭발이 발생합니다.

---

## 7. AlloyDB / Cloud SQL `pgvector` + Hybrid RRF + Reranker 실전 Lab

엔터프라이즈 멀티테넌트 SaaS에서 가장 실용적이고 안전한 RAG 패턴은 PostgreSQL(`pgvector`)의 **ACID 권한 필터링(Pre-filtering)** 과 **BM25 전문 검색(`tsvector`)**, 그리고 **Google Vertex AI Ranking API** 를 결합한 하이브리드 파이프라인입니다.

#### [실전 Lab 3] PostgreSQL `pgvector` + BM25 RRF 융합 + Vertex AI Reranker 구현

```python
import os
from typing import Any
from google import genai
from google.genai import types
from google.cloud import discoveryengine_v1 as discoveryengine

client = genai.Client()

def reciprocal_rank_fusion(
    dense_ids: list[str],
    sparse_ids: list[str],
    k: int = 60,
    top_n: int = 30,
) -> list[str]:
    """서로 다른 점수 스케일의 Dense/Sparse 결과를 순위 역수 합산(RRF)으로 안전하게 융합."""
    scores: dict[str, float] = {}
    for rank, doc_id in enumerate(dense_ids, start=1):
        scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    for rank, doc_id in enumerate(sparse_ids, start=1):
        scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [doc_id for doc_id, _ in ranked[:top_n]]

def rerank_with_vertex_ai(
    project_id: str,
    query: str,
    candidates: list[dict[str, Any]],
    top_k: int = 5,
) -> list[dict[str, Any]]:
    """2단계 Cross-Encoder(Vertex AI Ranking API)로 Top-30 후보를 Top-5 정밀 근거로 재정렬."""
    rank_client = discoveryengine.RankServiceClient()
    ranking_config = (
        f"projects/{project_id}/locations/global/rankingConfigs/default_ranking_config"
    )
    records = [
        discoveryengine.RankingRecord(
            id=str(doc["id"]),
            title=doc.get("title", ""),
            content=doc["content"],
        )
        for doc in candidates
    ]
    req = discoveryengine.RankRequest(
        ranking_config=ranking_config,
        model="semantic-ranker-default@latest",
        top_n=top_k,
        query=query,
        records=records,
    )
    resp = rank_client.rank(request=req)
    doc_map = {str(d["id"]): d for d in candidates}
    return [
        {**doc_map[r.id], "rerank_score": r.score}
        for r in resp.records
        if r.id in doc_map
    ]
```

> **🎯 실전/시험 포인트 (`pgvector` Pre-filtering SQL 설계)**:
> SQL에서 `WHERE tenant_id = %s AND security_level <= %s ORDER BY embedding <=> %s::vector LIMIT 30` 형태로 작성할 때, `pgvector` HNSW나 `scann` 인덱스의 **Iterative Scan** 옵션을 활성화해야 필터 조건이 좁은 테넌트에서도 `LIMIT 30` 건수를 채울 때까지 안전하게 인덱스를 계속 탐색해 **빈 결과 반환 사고**를 막을 수 있습니다.

---

## 8. Multimodal PDF 파싱 파이프라인 · Semantic Cache 격리 · 6대 RAG 장애 RCA

### 8.1 표·차트 보존 Multimodal PDF → Parent-Child 청킹 패턴

```python
from google import genai
from google.genai import types

client = genai.Client()

def parse_complex_pdf_to_structured_markdown(pdf_path: str) -> str:
    """다단 편집과 병합 표가 많은 PDF를 Gemini 네이티브 멀티모달로 구조화 마크다운 추출."""
    pdf_file = client.files.upload(file=pdf_path)
    res = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[
            pdf_file,
            """
            이 PDF의 모든 페이지를 읽기 순서대로 마크다운으로 변환하라.
            1) 표(Table)는 행·열 정렬이 깨지지 않는 표준 Markdown Table로 복원하고 병합 셀 값을 명시하라.
            2) 차트/그래프는 축 단위와 핵심 추세 수치를 [차트 요약: ...] 블록으로 서술하라.
            3) 섹션 계층(#, ##, ###)을 정확히 유지하라.
            """,
        ],
        config=types.GenerateContentConfig(temperature=0.0),
    )
    return res.text
```

이렇게 변환된 마크다운 문서는 `#` / `##` 헤더 기준으로 **Parent 섹션**을 저장하고, 그 내부를 문단 단위로 나눈 **Child 청크** 맨 앞에 `[문서: ... > 섹션: ...]` 헤더를 붙여 임베딩하면 검색 정밀도와 문맥 완전성이 모두 극대화됩니다.

### 8.2 Domain 2 프로덕션 RAG 장애 RCA 6대 사례

| 장애 증상 | 근본 원인 (RCA) | 정석 해결책 |
| :--- | :--- | :--- |
| **1. 에러 코드(`ERR_504`) 검색 0건/오답** | Dense 임베딩만 사용해 희소 고유 문자열 매칭 실패 | **Hybrid Retrieval (Dense + BM25)** + **RRF 융합** 도입. |
| **2. 특정 소수 부서 문서가 검색 결과에 전혀 안 뜸** | Top-20 벡터 검색 후 애플리케이션에서 권한 필터링(**Post-filtering**) 수행 | 벡터 인덱스 내부 **Pre-filtering(`restricts` / `pgvector` Iterative Scan)** 전환. |
| **3. LLM이 참고 문서에 없는 허위 조항 날조** | 검색 관련성 점수 확인 없이 무조건 생성 프롬프트에 밀어 넣음 | **Corrective RAG(CRAG)** 관련성 게이트 + **Vertex AI Eval Groundedness** 검증. |
| **4. 챗봇 Semantic Cache에서 타인 정보 노출** | 개인화 질의까지 전역 임베딩 유사도 캐시에 저장 | 개인화/실시간 엔티티 포함 질의는 캐시 우회 또는 **`user_id`/`tenant_id` 네임스페이스 격리**. |
| **5. 재무제표 표 질문 시 엉뚱한 숫자 답변** | `pypdf` 평문 추출로 다단·병합 표 열 정렬 파괴 | **Document AI Layout Parser** 또는 **Gemini VLM 마크다운 변환** 파이프라인 적용. |
| **6. Top-30을 넣었더니 오히려 Top-5 때보다 정확도 하락** | **Lost-in-the-Middle** 현상 및 노이즈 청크 과다 유입 | **Cross-Encoder Reranker(Vertex AI Ranking API)** 로 Top-5 정밀 압축 후 투입. |

---

## 9. Vertex AI Vector Search Streaming Index & Multimodal RAG 실전 Lab

대규모 엔터프라이즈 환경에서 실시간으로 문서가 추가·수정·삭제될 때 인덱스 전체를 매일 밤 다시 빌드하는 Batch Update 방식은 정보 반영 지연(Staleness)을 유발합니다. **Vertex AI Vector Search Streaming Update** 와 **Semantic Cache PII 격리** 패턴으로 최신성과 보안을 동시에 확보해야 합니다.

### 9.1 Vertex AI Vector Search Streaming Upsert & `restricts` Pre-filtering

```python
from google.cloud import aiplatform

# Vertex AI Vector Search Index에 실시간 단건 벡터 업서트 및 메타데이터 restricts 설정
my_index = aiplatform.MatchingEngineIndex(
    index_name="projects/my-genai-prod/locations/us-central1/indexes/1234567890"
)

# 핵심: 검색 시 Post-filtering 대신 restricts 기반 Pre-filtering이 가능하도록
# tenant_id와 access_tier를 인덱스 메타데이터로 함께 색인!
datapoints = [
    {
        "datapoint_id": "policy-kr-2026-041",
        "feature_vector": [0.012, -0.044, 0.089],  # 실제 운영에서는 MRL 768차원 L2 정규화 벡터
        "restricts": [
            {"namespace": "tenant_id", "allow_list": ["acme-corp"]},
            {"namespace": "department", "allow_list": ["finance", "legal"]},
        ],
    }
]

# 스트리밍 인덱스 업데이트: 수 초 내 실시간 검색 결과에 반영됨
my_index.upsert_datapoints(datapoints=datapoints)
```

### 9.2 Semantic Cache의 테넌트/사용자 격리 설계

```python
import hashlib
import numpy as np

def semantic_cache_lookup(
    query: str,
    tenant_id: str,
    is_personalized: bool,
    embed_fn,
    cache_store,
    threshold: float = 0.94,
):
    """개인화 질의는 캐시를 우회하고, 일반 FAQ만 테넌트 네임스페이스 내부에서 시맨틱 매칭."""
    if is_personalized:
        return None  # "내 주문 배송 위치" 등 개인화 질의는 절대 전역 캐시 공유 금지!

    q_vec = embed_fn(query)
    # 반드시 tenant_id 스코프 내부로 검색을 제한해 A사 FAQ와 B사 FAQ 혼합 유출 차단
    hits = cache_store.search(namespace=f"semcache:{tenant_id}", vector=q_vec, top_k=1)
    if hits and hits[0]["score"] >= threshold:
        return hits[0]["cached_answer"]
    return None
```

### 9.3 Domain 2 RAG 아키텍처 선택 요약표

| 요구사항 패턴 | 1순위 권장 스택 | 피해야 할 오용 선택 |
| :--- | :--- | :--- |
| 최소 운영 인력으로 Drive/Confluence 사내 검색 | **Vertex AI Search** (Managed RAG) | 처음부터 커스텀 파서+Vector Search 수동 구축 |
| PostgreSQL SaaS + 엄격한 SQL RBAC 조인 | **AlloyDB / Cloud SQL `pgvector` (`scann`)** | 별도 외부 벡터 DB 복제 후 비동기 동기화 방치 |
| 수억 건 벡터 + 한 자릿수 ms 초저지연 서빙 | **Vertex AI Vector Search (ScaNN)** | RDB 풀스캔 또는 단일 VM 인메모리 FAISS |
| 최신 웹 뉴스·법령 + 실시간 출처 URL 인용 | **Grounding with Google Search** | 파라미터 기억 의존 또는 사내 기밀 질의 연결 |
| 에러코드·부품명 + 동의어 혼합 정밀 검색 | **Hybrid (Dense + BM25 + RRF) + Reranker** | Dense 임베딩 단일 검색 Top-30 무차별 투입 |

### 9.4 GraphRAG & Agentic Multi-Step Retrieval (지식 그래프 + ADK 결합)

단순 벡터 유사도 청크 검색은 `"부품 A를 공급하는 2차 협력사 중 유럽 규제 인증을 받지 못한 업체 목록은?"` 같은 **다중 홉 관계 추론(Multi-Hop Relational Traversal)** 에 취약합니다. 이때는 지식 그래프(Spanner Graph / Neo4j)로 엔티티 간 관계를 탐색하는 도구와 벡터 시맨틱 검색 도구를 ADK `LlmAgent`에 함께 연결하는 **Agentic Hybrid RAG** 가 정답입니다. 에이전트는 1차 검색 결과가 부족할 때 스스로 검색어를 재작성(Query Rewrite)하거나 그래프 질의 도구를 호출해 누락된 연결 고리를 보완한 뒤 최종 답변을 생성합니다.

### 9.5 Vertex AI Search Grounding API 연동 스니펫

```python
from google import genai
from google.genai import types

client = genai.Client(vertexai=True, project="my-genai-prod", location="global")

# Vertex AI Search Data Store를 Gemini에 직접 Grounding 연결 (Zero-Ops Enterprise RAG)
datastore_path = "projects/my-genai-prod/locations/global/collections/default_collection/dataStores/hr-policy-store"
res = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="해외 출장 시 숙박비 일일 상한액과 영수증 제출 기한을 알려주세요.",
    config=types.GenerateContentConfig(
        tools=[types.Tool(retrieval=types.Retrieval(vertex_ai_search=types.VertexAISearch(datastore=datastore_path)))],
        temperature=0.0,
    ),
)
print(res.text)
```
