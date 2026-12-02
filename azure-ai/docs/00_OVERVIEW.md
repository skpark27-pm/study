# 🔷 Microsoft Azure AI 심층 학습 가이드 개요 (`AI-900` · `AI-103` / `AI-102` 커리큘럼 로드맵)

> **글로벌 대기업과 Microsoft 365/Copilot 생태계의 표준인 Microsoft Foundry(구 Azure AI Foundry), Azure OpenAI, Azure AI Search 하이브리드 RAG, Foundry Agent Service(MCP), 그리고 Content Safety를 실무 깊이로 마스터하기 위한 단행본 교재 개요**  
> **4대 핵심 영역 심층 교재** · **텍스트 선택 가능 인라인 SVG 도해 6종** · **실전 RAG/Entra ID/Content Safety 가이드** · **120문항 시나리오 CBT** · **하단 AI-900 & AI-103(AI-102 후속) 공식 자격증 안내**

---

## 1. 왜 Microsoft Azure AI 아키텍처를 공부해야 하는가?

국내외 대기업·금융·제조·공공기관의 상당수는 이미 **Microsoft Entra ID(구 Azure AD)와 Microsoft 365** 기반 위에 업무 인프라를 운영하고 있습니다. 따라서 엔터프라이즈 AI 도입 회의에서는 AWS Bedrock과 더불어 **Microsoft Foundry & Azure OpenAI**가 가장 빈번하게 채택됩니다.

1. **2026년 최신 플랫폼 진화 반영**: 기존 `Azure AI Foundry`가 **Microsoft Foundry**로 통합 개편되었으며, `AI-102` 시험 역시 **2026년 6월 30일 은퇴 후 `AI-103: Developing AI Apps and Agents on Azure`**로 세대교체되었습니다. 본 교재는 2026년 최신 공식 Microsoft Learn 문서를 기반으로 **Microsoft Foundry, Foundry Agent Service(MCP 지원), Prompt Shields(XPIA), Azure AI Search Semantic Ranker**를 완벽히 반영합니다.
2. **엔터프라이즈 AI의 4대 핵심 축**:
   - **Keyless 제로트러스트 보안**: API 키 전면 비활성화(`disableLocalAuth`) + **Entra ID Managed Identity** + **Private Link** + **CMK**
   - **최강 엔터프라이즈 RAG**: **Azure AI Search**의 `Integrated Vectorization` + `Hybrid(BM25+Vector)` + `Semantic Ranker(L2)` + `ACL 보안 트리밍`
   - **실전 에이전트 플랫폼**: **Foundry Agent Service**의 Toolboxes(Code Interpreter microVM, File Search, Bing, **MCP 서버**) + Teams/M365 원클릭 배포
   - **규제 대응 안전장치**: **Azure AI Content Safety** (4대 유해 필터 + Direct/Indirect XPIA **Prompt Shields** + **Groundedness Detection** + **Protected Material**)
3. **원클릭 전체 교재 PDF & 텍스트 선택 도해**: 우측 상단 **`🖨️ 전체 교재 PDF`** 버튼으로 단행본 PDF를 저장할 수 있으며, 모든 도해 내 텍스트는 마우스로 바로 드래그·복사·검색할 수 있습니다.

<figure class="textbook-figure">
  <img src="./assets/images/01_azure_ai_curriculum_map.svg" alt="Microsoft Azure AI 5대 핵심 설계 영역 및 AI-900/AI-103 로드맵" />
  <figcaption><strong>[그림 1]</strong> 2026년 최신 Microsoft Azure AI(AI-103 후속 커리큘럼 &amp; AI-900) 5대 핵심 영역 및 Microsoft Foundry 플랫폼 개편 요약</figcaption>
</figure>

---

## 2. 4대 핵심 학습 영역 커리큘럼 지도 (Master Curriculum Map)

| 영역 | 핵심 학습 주제 | 실무·AI PM 의사결정 포인트 | AI-103 / AI-900 연계 |
| :--- | :--- | :--- | :---: |
| **Domain 1. 계획 · Foundry 보안 · 운영** | Microsoft Foundry 리소스·프로젝트 계층, Entra ID RBAC(`disableLocalAuth`), Private Link, Key Vault, CMK, Multi-Service vs Single-Service, Connected/Disconnected 컨테이너, APIM AI Gateway & PTU | 폐쇄망 컨테이너 배포, API 키 제거, 부서별 TPM 쿼터·비용 통제 | **25–30%** |
| **Domain 2. 생성형 AI & 에이전트** | Azure OpenAI(Standard / Global Standard / Data Zone / **PTU**), **Foundry Agent Service**(Toolboxes · **MCP 서버** · Code Interpreter microVM · Teams 게시), Evaluation & AI Red Teaming | PTU vs PayGo 손익분기, MCP 기반 에이전트 도구 설계, Evals 품질 게이트 | **30–35%** *(최다)* |
| **Domain 3. 비전 · NLP · 음성 · 번역** | Azure AI Vision 4.0(OCR Read · Custom Vision · Face Limited Access), AI Language(NER · 감성 · **CLU** · **CQA** · PII), AI Speech(STT/TTS/CNV Limited Access), AI Translator(Document Translation) | OCR vs Document Intelligence 선택, Limited Access 규제 승인 | **20–30%** |
| **Domain 4. RAG · 문서 추출 & Responsible AI** | **Azure AI Search**(Indexer · Skillsets · Integrated Vectorization · Hybrid + **Semantic Ranker L2** · ACL), **Document Intelligence**(Prebuilt · Layout Markdown · Custom), Microsoft Responsible AI 6대 원칙 & **Content Safety(Prompt Shields XPIA · Groundedness · Protected Material)** | RAG 환각·간접 인젝션(XPIA) 방어, PDF 표→Markdown 청킹 파이프라인 | **15–20%** |

---

## 3. (선택 목표) Microsoft Azure AI 공식 자격증 안내 (`AI-900` & `AI-103` / `AI-102`)

| 항목 | **AI-900** (Azure AI Fundamentals) | **AI-103** (Azure AI Apps & Agents Dev, *AI-102 후속*) |
| :--- | :--- | :--- |
| **난이도 / 대상** | 입문 (비개발자 · AI PM · 기획자 추천) | 실무 중급 (AI 엔지니어 · 테크 PM · 아키텍트) |
| **시험 시간 / 합격점** | **45분** (좌석 65분) · **700 / 1,000점** | **100~120분** (좌석 120~140분) · **700 / 1,000점** |
| **응시료 / 갱신** | **\$99 USD** · **만료 없음 (영구 유효)** | **\$165 USD** · **매년 무료 온라인 갱신(Microsoft Learn)** |
| **오픈북 정책** | 미지원 | **지원 (Open-Book)** — 시험 화면 내 `learn.microsoft.com` 공식 문서 실시간 검색 가능 *(추가 시간 없음)* |
| **공식 안내 링크** | [AI-900 공식 페이지](https://learn.microsoft.com/en-us/credentials/certifications/exams/ai-900/) · [스터디 가이드](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-900) | [AI-103 공식 페이지](https://learn.microsoft.com/en-us/credentials/certifications/azure-ai-apps-and-agents-developer-associate/) · [AI-103 스터디 가이드](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-103) · [오픈북 안내](https://learn.microsoft.com/en-us/credentials/support/exam-duration-exam-experience) |

> **💡 AI-103 오픈북 시험 핵심 전략**: 역할 기반 Azure 시험(`AI-103`)은 시험 중 Microsoft Learn 문서를 열람할 수 있지만 **추가 시간이 주어지지 않습니다.** 따라서 본 교재로 아키텍처 원리와 서비스 매핑을 완벽히 익히고, 오픈북은 세밀한 SDK 파라미터·REST 경로 확인 용도로만 1~2분 내로 활용하는 것이 합격 비결입니다.
