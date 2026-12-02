# 📖 Microsoft Azure AI 대백과 용어사전 (`AI-900` · `AI-103` / `AI-102`)

> **Microsoft Foundry · Azure OpenAI · Azure AI Search · Content Safety · Azure AI Services 60+ 핵심 용어 총정리**  
> 상단 검색창에서 키워드(`Foundry`, `PTU`, `MCP`, `XPIA`, `Prompt Shields`, `Semantic Ranker`, `CLU`, `Layout`, `Limited Access`, `Disconnected` 등)를 입력해 즉시 필터링하세요.

---

## 제1장. Microsoft Foundry & Azure OpenAI

### 1.1 Microsoft Foundry (구 Azure AI Foundry)
- **정의**: [Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/what-is-foundry)는 모델 카탈로그(Azure OpenAI, Llama, Mistral, Phi), 에이전트, 평가(Evaluation), 보안·거버넌스를 단일 통합 리소스(**Foundry Resource → Projects**)로 통합한 Microsoft의 엔터프라이즈 AI 플랫폼입니다.
- **RBAC 역할**: `Foundry Owner`, `Foundry User`, `Foundry Project Manager`.

### 1.2 Foundry Agent Service & MCP (Model Context Protocol)
- **정의**: [Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)는 선언적 프롬프트 에이전트와 코드 호스팅 에이전트를 안전하게 실행·확장하는 관리형 런타임입니다.
- **Toolboxes**: Bing 웹 검색, File Search, microVM 격리 Code Interpreter, 그리고 **MCP(Model Context Protocol) 서버** 연동을 통해 사내 API/DB 도구를 표준 방식으로 호출하고 Teams/M365로 원클릭 배포합니다.

### 1.3 Azure OpenAI 배포 유형 (Standard · Global Standard · Data Zone · PTU)
- **Standard / Global Standard**: 토큰 종량제(Pay-As-You-Go). Global Standard는 전 세계 Azure 인프라로 자동 라우팅해 높은 처리량 확보.
- **Data Zone Standard / PTU**: 데이터 처리 경계를 특정 권역(예: EU 또는 US) 내부로 엄격히 제한해 데이터 주권 준수.
- **PTU (Provisioned Throughput Units)**: 전용 모델 처리량 유닛을 사전 예약해 **일관된 초저지연 SLA와 대량 트래픽 단가 절감**을 보장 ([Docs](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/provisioned-throughput)).

### 1.4 Azure API Management (AI Gateway)
- Azure OpenAI 앞단에 배치해 **부서/앱별 분당 토큰 한도(TPM) 제한**, 멀티 리전 백엔드 로드 밸런싱, Redis 시맨틱 캐싱, 그리고 **PTU 초과 시 PayGo로 자동 우회(Spillover)**를 구현하는 엔터프라이즈 AI 게이트웨이 패턴입니다.

---

## 제2장. Azure AI Search & 엔터프라이즈 RAG

### 2.1 Index · Indexer · Skillset (AI Enrichment)
- **Index**: 검색 가능한 역색인(BM25) + 벡터(HNSW) + 필터 메타데이터 저장소.
- **Indexer**: Blob Storage, OneLake, SharePoint, Cosmos DB에서 문서를 자동 크롤링·증분 동기화.
- **Skillset**: Document Cracking 후 OCR, Key Phrase, PII 마스킹, **Split Skill(청킹)**, **Azure OpenAI Embedding Skill**, Custom Web API Skill을 파이프라인으로 자동 실행.

### 2.2 Integrated Vectorization & Hybrid Search + Semantic Ranker (L2)
- **Integrated Vectorization**: 인덱싱 시점 청킹·임베딩과 질의 시점 질문 임베딩을 Azure AI Search가 자동 처리.
- **Hybrid Search (RRF)**: 키워드(BM25) 검색과 벡터 검색을 동시에 수행해 RRF(Reciprocal Rank Fusion)로 병합.
- **Semantic Ranker (L2 Reranking)**: 1차 검색 상위 결과를 Microsoft의 심층 언어 모델로 문맥 재정렬해 RAG 정확도를 극대화.

### 2.3 Document-Level ACL Security Trimming
- 원본 문서의 Entra ID 사용자/그룹 권한 메타데이터를 인덱스에 저장하고, 검색 시 `$filter`로 요청자가 접근 권한이 있는 문서만 반환하는 엔터프라이즈 필수 보안 패턴.

---

## 제3장. Azure AI Services (Vision · Language · Speech · Document)

### 3.1 Azure AI Vision & Face API Limited Access
- **Image Analysis 4.0**: 단일 REST 호출로 캡션, 태그, 객체/사람 탐지, 스마트 크롭, OCR(Read) 제공.
- **Custom Vision**: 소량 레이블 이미지로 커스텀 분류·객체 탐지 학습.
- **Face API Limited Access**: 기본 얼굴 검출(Detection)은 개방되나, **식별(Identification)·인증(Verification)·Liveness**는 Microsoft의 **Limited Access** 사전 승인 필수 (미국 경찰 기관 사용 금지).

### 3.2 Azure AI Language (NER · Sentiment · CLU · CQA · PII)
- **NER / Sentiment / PII**: 개체명 인식, 감성 분석·의견 마이닝, 개인정보 탐지·마스킹.
- **CLU (Conversational Language Understanding)**: LUIS 후속. 발화에서 사용자 **의도(Intent)**와 **엔티티(Entity)** 추출.
- **Custom Question Answering (CQA)**: FAQ·매뉴얼에서 구조화된 Q&A 지식 베이스 구축.

### 3.3 Azure AI Speech & Translator
- **Speech (STT/TTS/CNV)**: 실시간/배치 음성 인식(화자 분리), 신경망 음성 합성(SSML 제어), 브랜드 전용 **Custom Neural Voice(Limited Access 필수)**.
- **Translator**: 100+ 언어 실시간 텍스트 번역 + 원본 서식을 유지하는 **Document Translation** + 용어집 특화 **Custom Translator**.

### 3.4 Azure AI Document Intelligence (구 Form Recognizer)
- **Prebuilt Models**: 송장(`prebuilt-invoice`), 영수증(`prebuilt-receipt`), 신분증(`prebuilt-idDocument`) 즉시 추출.
- **Layout Model (`prebuilt-layout`)**: 표(Table)·체크박스·제목 구조를 **Markdown 포맷**으로 출력해 RAG 청킹 품질을 극대화.
- **Custom Models**: 최소 5개 샘플로 사내 전용 양식 학습(Template/Neural) + Composed Model.

---

## 제4장. Responsible AI · Content Safety · 제로트러스트 보안

### 4.1 Microsoft Responsible AI 6대 원칙
- **Fairness(공정성)** · **Reliability & Safety(신뢰성·안전성)** · **Privacy & Security(개인정보·보안)** · **Inclusiveness(포용성)** · **Transparency(투명성)** · **Accountability(책임성)**.

### 4.2 Azure AI Content Safety 4대 방어
- **4대 유해 카테고리**: Hate, Sexual, Violence, Self-Harm (심각도 0/2/4/6 + Custom Blocklists).
- **Prompt Shields**: **User Prompt Attacks**(직접 탈옥) + **Document Attacks(간접 XPIA — 외부 RAG 문서 속 숨겨진 명령)** 실시간 탐지.
- **Groundedness Detection**: RAG/요약 응답의 출처 근거성 검증 + 자동 교정(Correction).
- **Protected Material Detection**: 저작권 보호 텍스트·오픈소스 코드 복제 탐지.

### 4.3 Entra ID Keyless · Private Link · Connected/Disconnected Containers
- **Entra ID RBAC + `disableLocalAuth`**: 정적 API 키 전면 차단, Managed Identity 기반 OAuth 2.0 토큰 인증.
- **Multi-Service vs Single-Service**: 통합 청구·엔드포인트(Multi) vs 최소 권한·격리·F0 무료 티어(Single).
- **Connected vs Disconnected Containers**: 데이터는 온프레미스 로컬 처리 + 과금만 Azure 전송(Connected) vs 군사·금융 폐쇄망 완전 오프라인 실행(Disconnected, Commitment Tier 사전 승인).
