#!/usr/bin/env python3
"""Upgrade /azure-ai and /gcp-pca to 2,000 unique high-difficulty questions each."""
import os
import sys

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
STUDY_ROOT = os.path.dirname(TOOLS_DIR)
sys.path.insert(0, TOOLS_DIR)

from psychometric_cbt_engine import generate_2000_questions, save_track_cbt

def mk(name, option, best_for, constraint, limit, diff):
    return {"name": name, "option": option, "best_for": best_for, "constraint": constraint, "limit": limit, "diff": diff}

# =========================
# 3. Microsoft Azure AI (2,000 Q)
# =========================
AZURE_AI_DOMAINS = [
    ("domain1", "Domain 1: 계획 · Microsoft Foundry 보안 · 운영 (28%)", 560, [
        ("Identity, RBAC & Keyless Auth", [
            mk("Entra ID Managed Identity + disableLocalAuth", "리소스/Azure Policy에서 `disableLocalAuth = true`를 강제하고 Entra ID Managed Identity와 최소 권한 RBAC(`Cognitive Services OpenAI User`)을 적용한다",
               "정적 API 키 유출 위험 원천 제거 및 호출 주체별 정밀 감사 추적", "SDK `DefaultAzureCredential` 기반 로컬↔운영 무변경 인증",
               "Entra ID를 전혀 지원하지 않는 구형 서드파티 앱에서는 Key Vault 보관 키를 병행해야 하는", "API 키(만료 없음·주체 미식별) 대비 프로덕션 Azure AI 보안의 필수 표준입니다."),
            mk("Azure Key Vault + Soft Delete & Purge Protection", "불가피한 레거시 API 키와 Customer-Managed Keys(CMK)를 Soft Delete 및 Purge Protection이 활성화된 Azure Key Vault에 보관한다",
               "키 영구 삭제 대참사 방지 및 앱 코드/설정 파일에서 정적 비밀 완전 분리", "CMK 로테이션·접근 철회의 고객 직접 통제",
               "Entra ID를 지원하는 최신 앱에서는 키 자체를 없애는 Keyless 인증보다 한 단계 아래인", "Soft Delete와 Purge Protection은 Azure CMK 구성의 필수 전제 조건입니다."),
            mk("Multi-Service vs Single-Service Resource", "단일 청구·엔드포인트 통합에는 Multi-Service(`Azure AI Services`)를, 무료 F0 티어·팀별 최소 권한 격리에는 Single-Service 리소스를 선택한다",
               "조직 거버넌스 요구(통합 편의성 vs Blast Radius 격리·독립 쿼터)에 맞는 리소스 경계 설계", "불필요한 과다 권한 공유 차단",
               "Multi-Service는 하나의 키/역할이 묶인 모든 AI 서비스에 접근하므로 엄격한 최소 권한 격리에 불리한", "관리 편의성(Multi)과 보안 격리·F0 티어(Single)의 트레이드오프를 정확히 구분합니다."),
            mk("Microsoft Foundry Resource → Projects RBAC", "통합 Microsoft Foundry 리소스 아래 프로젝트 단위로 격리하고 `Foundry Owner`, `Foundry User`, `Foundry Project Manager` 역할을 분리한다",
               "2026 최신 Microsoft Foundry 계층에서 네트워크·보안 정책은 상위 공유하되 앱·데이터·실험만 팀별 격리", "기존 Hub+OpenAI 분리 구조의 운영 복잡도 대폭 축소",
               "전 직원에게 Subscription Owner를 주면 프로젝트 간 보안 경계가 무너지는", "리소스 관리와 프로젝트 개발 권한을 분리하는 최신 Foundry 거버넌스 표준입니다."),
        ]),
        ("Private Network, Containers & AI Gateway", [
            mk("Azure Private Link (Private Endpoint + Private DNS)", "Public Network Access를 Deny하고 Private Endpoint와 `privatelink.cognitiveservices.azure.com` Private DNS Zone을 구성한다",
               "Azure OpenAI·AI Search 트래픽을 공용 인터넷에서 100% 차단하고 VNet 사설 백본으로 격리", "Trusted Microsoft Services 예외로 방화벽 내 인덱서 통신 유지",
               "인터넷 연결이 완전히 끊긴 국방 폐쇄망 온프레미스 로컬 실행에는 Disconnected Containers가 필요한", "단순 IP 방화벽보다 근본적인 사설 IP 격리를 제공합니다."),
            mk("Connected Containers (Edge/On-Prem)", "Vision·Language·Speech·Document Intelligence Docker 컨테이너를 온프레미스/AKS에 배포해 데이터는 로컬 처리하고 과금 미터링만 Azure로 전송한다",
               "환자/금융 원본 데이터가 사내 네트워크 밖으로 절대 나가지 않으면서 Azure 종량제 과금 유지", "로컬 초저지연 처리 및 데이터 주권 준수",
               "인터넷이 100% 차단된 Air-Gapped 폐쇄망에서는 과금 미터링 전송이 불가한", "클라우드 API 호출과 완전 오프라인 컨테이너 사이의 실용적 하이브리드 해법입니다."),
            mk("Disconnected Containers (Air-Gapped)", "Commitment Tier 사전 약정과 Microsoft 승인을 거쳐 오프라인 라이선스 파일 기반으로 Disconnected Containers를 배포한다",
               "군사·원자력·금융 완전 폐쇄망(인터넷 연결 0)에서 Azure AI 컨테이너 모델 단독 실행", "외부 통신 0 및 로컬 사용량 로그 기반 정산",
               "일반 개발·소규모 PoC에서는 사전 승인과 Commitment Tier 약정 비용이 과도한", "Connected Containers가 요구하는 주기적 Azure 미터링 통신조차 불가능한 환경 전용입니다."),
            mk("Azure API Management (APIM) AI Gateway", "Azure OpenAI 앞단에 APIM AI Gateway를 두고 `azure-openai-token-limit` 정책, 멀티 리전 로드 밸런싱, PTU→PayGo Spillover를 구성한다",
               "10+ 부서가 공유하는 Azure OpenAI의 TPM 공정 분배, 429 스로틀링 우회, Redis 시맨틱 캐싱 통합", "OpenTelemetry + Application Insights로 토큰·지연 엔드투엔드 관측",
               "단일 소규모 팀의 단순 테스트 호출에는 직접 호출보다 초기 구성 단계가 추가되는", "대규모 엔터프라이즈 Azure OpenAI 운영에서 429 장애와 비용 폭주를 막는 핵심 패턴입니다."),
        ]),
    ]),
    ("domain2", "Domain 2: 생성형 AI & Foundry Agent Service (32%)", 640, [
        ("Azure OpenAI Deployment Types & APIs", [
            mk("Global Standard Deployment", "전 세계 최적 Azure 인프라로 추론을 자동 라우팅하는 Global Standard(토큰 종량제) 배포를 선택한다",
               "엄격한 단일 국가 처리 규정이 없을 때 가장 높은 기본 TPM 한도와 글로벌 가용성 확보", "저장 데이터는 리소스 리전에 유지하며 최대 탄력성 확보",
               "EU GDPR처럼 추론 처리 자체가 특정 권역(EU/US) 밖으로 나가면 안 되는 규제에는 Data Zone이 필요한", "Regional Standard 대비 훨씬 높은 TPM 쿼터와 429 내성을 제공합니다."),
            mk("Data Zone Standard / PTU", "추론 데이터 처리 경계를 EU 또는 US 권역 내부로 엄격히 제한하는 Data Zone Standard/PTU 배포를 선택한다",
               "유럽/미국 데이터 주권 법규를 준수하면서도 단일 리전보다 높은 처리량과 복원력 동시 확보", "권역 내 컴플라이언스와 확장성 균형",
               "단일 국가 내 특정 단일 리전 고정만 허용하는 초엄격 금융 규제에는 Regional SKU가 필요한", "Global Standard의 규제 리스크와 Regional Standard의 용량 한계를 절충한 표준입니다."),
            mk("Provisioned Throughput Units (PTU)", "전용 모델 처리량 유닛(PTU)을 시간제 또는 1개월/1년 Azure Reservation으로 예약 배포한다",
               "24/7 고밀도 프로덕션 서비스에서 429 스로틀링 없는 예측 가능한 초저지연 SLA와 대량 단가 절감 보장", "APIM Spillover와 결합 시 피크 초과분만 PayGo 우회",
               "트래픽이 간헐적이거나 초기 MVP 단계에서는 유휴 PTU 고정비가 낭비되는", "Pay-As-You-Go(Standard)로 보장할 수 없는 전용 용량과 일관된 P99 지연을 제공합니다."),
            mk("Responses API + Structured Outputs + Batch API", "상태 관리와 도구 호출을 통합한 Responses API, `strict: true` JSON 스키마(Structured Outputs), 비실시간 50% 절감 Global Batch API를 조합한다",
               "레거시 Assistants API 대체, 하위 코드 JSON 파싱 실패 0%, 야간 대량 배치 50% 비용 절감", "단일 표준 API로 채팅·도구·구조화 출력 통합",
               "Batch API는 24시간 비동기 SLA이므로 실시간 사용자 채팅에는 `stream: true` SSE가 필요한", "2026년 최신 Azure OpenAI 개발 표준 API 조합입니다."),
        ]),
        ("Foundry Agent Service, MCP & GenAIOps", [
            mk("Foundry Agent Service + MCP Toolboxes", "Foundry Agent Service에 MCP(Model Context Protocol) 서버, File Search, Bing Grounding을 연결하고 Microsoft Teams/M365로 원클릭 게시한다",
               "벤더 종속 커스텀 코드 없이 사내 ERP/DB 도구를 표준 MCP로 연결하고 세션별 `tool_resources` 격리 유지", "Entra ID On-Behalf-Of(OBO) 위임으로 사용자 권한 범위 내 안전 실행",
               "Grounding with Bing은 표준 DPA 외부의 별도 Microsoft-as-Controller 약관이 적용됨을 유의해야 하는", "2027년 은퇴 예정인 Classic Prompt Flow를 대체하는 Microsoft 공식 에이전트 런타임입니다."),
            mk("Agent Code Interpreter (microVM Sandbox)", "격리된 microVM 샌드박스 Python 런타임인 Code Interpreter 도구를 에이전트에 활성화한다",
               "업로드된 10MB CSV/Excel 재무 데이터를 Python 코드로 정확히 집계·통계 계산하고 PNG 차트 파일 생성", "LLM 암산 환각 제거 및 안전한 샌드박스 격리 실행",
               "실시간 최신 웹 뉴스 검색이나 사내 외부 REST API 호출은 Bing Grounding/MCP 도구가 담당하는", "LLM이 취약한 정밀 수학·데이터프레임 연산을 실제 코드 실행으로 해결합니다."),
            mk("Connected Agents (Multi-Agent Orchestration)", "주 오케스트레이터 에이전트가 재무·법무·코드 전문 하위 에이전트에 작업을 위임하는 Connected Agents 패턴을 구성한다",
               "단일 에이전트에 30개 도구를 몰아넣는 혼란을 해소하고 하위 에이전트별 최소 권한 Entra ID와 Content Safety 적용", "복잡한 엔터프라이즈 멀티스텝 업무의 정확도·통제력 극대화",
               "단순 1회성 FAQ 답변에는 단일 RAG 호출보다 지연과 토큰 비용이 증가할 수 있는", "역할 분리와 최소 권한 보안 격리를 동시에 달성하는 멀티 에이전트 표준입니다."),
            mk("Foundry Evaluation (General + Agent Evaluators) & Red Teaming", "Groundedness·Relevance 일반 평가자와 `Tool Call Accuracy`·`Task Adherence` 에이전트 평가자, AI Red Teaming 시뮬레이터를 CI/CD에 통합한다",
               "프롬프트·모델 변경 시 품질 회귀와 Direct/Indirect XPIA 보안 취약점을 배포 전 자동 차단", "GenAIOps 정량 품질 게이트 확립",
               "단순 BLEU/ROUGE만으로는 에이전트의 도구 선택 정확도나 탈옥 내성을 측정할 수 없는", "에이전트 전용 평가 지표와 자동 레드티밍을 결합한 2026 GenAIOps 표준입니다."),
        ]),
    ]),
    ("domain3", "Domain 3: 컴퓨터 비전 · NLP · 음성 & 번역 (22%)", 440, [
        ("Azure AI Vision & Limited Access", [
            mk("Azure AI Vision Image Analysis 4.0 & Read OCR", "단일 REST 호출로 Dense Captions, 태그, 객체 탐지, Smart Cropping, Read OCR을 수행한다",
               "간판·스크린샷 같은 가벼운 비문서 이미지의 고속 텍스트 추출과 자동 배너 크롭·상세 캡션 생성", "단일 통합 API로 멀티 비전 기능 처리",
               "다중 페이지 PDF의 복잡한 표(Table)와 양식(Key-Value) 구조 추출에는 Document Intelligence가 권장되는", "가벼운 이미지 비전·OCR의 표준이며 2028년 은퇴 로드맵도 함께 관리합니다."),
            mk("Custom Vision (Compact Domain Edge)", "소량 레이블 이미지로 커스텀 분류/객체 탐지 모델을 학습하되 엣지·모바일 내보내기(ONNX/CoreML/Docker) 시 Compact 도메인을 선택한다",
               "제조 공정 불량품 좌표 탐지 및 인터넷 불안정 공장 엣지 카메라의 실시간 로컬 추론", "경량 모델 내보내기 및 최소 학습 데이터 요구",
               "General 도메인으로 학습하면 ONNX/모바일 엣지 내보내기가 불가능한", "사전학습 Image Analysis가 인식하지 못하는 사내 특화 불량·상품 식별에 최적입니다."),
            mk("Azure AI Face API (Limited Access)", "기본 얼굴 검출(Detection)을 넘어 식별(Identification)·인증(Verification)·Liveness 도입 시 Microsoft Limited Access 사전 승인을 취득한다",
               "출입 통제·생체 본인 인증에서 Responsible AI 정책과 법적 요건을 준수하며 안전하게 얼굴 인식 구현", "F0 무료 티어 불가 · 미국 경찰 기관 사용 엄격 금지",
               "사전 Limited Access 승인 없이 API 키만으로는 식별/인증/Liveness 엔드포인트 호출이 차단되는", "단순 경계 상자 검출과 고위험 신원 식별 간의 규제 경계를 정확히 이해해야 합니다."),
            mk("Azure AI Video Indexer & Spatial Analysis", "동영상 자막·화자·장면·감정 타임라인 인덱싱은 Video Indexer, 오프라인 매장 CCTV 입장 인원·대기열 실시간 분석은 Spatial Analysis를 선택한다",
               "미디어 아카이브 자동 메타데이터 생성(Video Indexer) 및 리테일 엣지 공간 분석(Spatial Analysis)", "오디오+비디오 멀티모달 자동 분석",
               "정적 단일 이미지 OCR이나 문서 표 추출 용도로는 Vision Read/Document Intelligence가 적합한", "동영상 아카이브 인덱싱과 실시간 CCTV 공간 분석의 역할을 명확히 구분합니다."),
        ]),
        ("Azure AI Language, Speech & Translator", [
            mk("CLU + Custom Question Answering + Orchestration", "대화 의도/엔티티 추출은 CLU, FAQ 지식 베이스는 CQA로 구축하고 단일 진입점에서 Orchestration Workflow로 통합 라우팅한다",
               "구 LUIS 대체 · 액션형 업무 봇(CLU)과 규정 질의응답(CQA)을 단일 엔드포인트에서 깔끔하게 통합", "멀티턴 후속 프롬프트 및 고정밀 NLU 제어",
               "개방형 창작이나 방대한 비정형 PDF 추론에는 Azure OpenAI + AI Search RAG가 더 유연한", "결정론적 의도 분류(CLU)와 FAQ(CQA)를 결합하는 Azure NLP 핵심 패턴입니다."),
            mk("Sentiment + Opinion Mining & Custom NER & PII", "속성별 의견 마이닝(Opinion Mining), 도메인 고유 개체명(Custom NER), 텍스트 PII 자동 마스킹, 의료 전용 Text Analytics for Health를 적용한다",
               "고객 리뷰 세부 속성별 불만 파악, 제약/의료 기록 ICD-10 매핑 및 개인정보 비식별화", "100+ 언어 지원 및 사전 구축/커스텀 유연 확장",
               "음성 오디오 파일 직접 변환은 Azure AI Speech STT를 선행해야 하는", "단순 전체 문장 감성을 넘어 속성 단위 Opinion Mining과 의료/PII 특화 분석을 제공합니다."),
            mk("Azure AI Speech (STT Diarization · Custom Speech · SSML · CNV)", "화자 분리 STT, 소음/전문용어 적응 Custom Speech, 억양/감정 제어 SSML TTS, 그리고 Limited Access 승인 기반 Custom Neural Voice(CNV)를 활용한다",
               "콜센터 녹취 화자 분리, 물류 창고 소음 환경 인식률 개선, 브랜드 전용 신경망 음성 제작", "Speech Translation으로 실시간 다국어 동시 통역 지원",
               "Custom Neural Voice는 딥페이크 방지를 위해 Limited Access 승인·성우 동의 녹음·워터마킹이 필수인", "음성 인식·합성·번역·발음 평가까지 아우르는 오디오 AI 표준입니다."),
            mk("Azure AI Translator (Document Translation & Custom Translator)", "PDF/Word/Excel/PPT의 원본 레이아웃·서식을 유지하는 Document Translation과 사내 용어집 특화 Custom Translator를 적용한다",
               "100페이지 기술 매뉴얼의 표·차트 서식을 깨뜨리지 않고 10개 언어로 일괄 고품질 번역", "Blob Storage 배치 및 동기 문서 번역 지원",
               "단순 Text Translation API에 평문만 넘기면 원본 Office/PDF 서식이 전부 소실되는", "서식 유지 문서 번역과 도메인 용어집 학습이 엔터프라이즈 번역의 핵심입니다."),
        ]),
    ]),
    ("domain4", "Domain 4: AI Search RAG · 문서 추출 & Content Safety (18%)", 360, [
        ("Azure AI Search & Document Intelligence", [
            mk("Hybrid Search (BM25 + Vector RRF) + Semantic Ranker L2", "OData Pre-Filter 후 BM25 키워드+HNSW 벡터 병렬 검색을 RRF로 융합하고 Microsoft Bing 기반 Semantic Ranker(L2)로 상위 50개를 재정렬한다",
               "고유 제품 코드와 자연어 의미 질문을 모두 놓치지 않는 엔터프라이즈 최고 정확도 RAG 검색", "Semantic Captions/Answers 추출 요약 동시 반환",
               "순수 벡터 검색만 사용하면 정확한 에러 코드·모델명 매칭 재현율이 떨어지는", "Microsoft 공식 최강 RAG Retrieval 4단계 파이프라인의 핵심입니다."),
            mk("Integrated Vectorization & Custom Web API Skill", "Azure AI Search 내부에서 Document Cracking → Split Skill → Azure OpenAI Embedding Skill → Index Projections 및 쿼리 시 자동 벡터화를 네이티브 실행한다",
               "외부 청킹·임베딩 배치 서버 운영 없이 증분 인덱싱(Change Tracking)과 Custom Web API Skill(Azure Functions) 확장 달성", "Scalar/Binary Quantization으로 벡터 메모리 75~96% 절감",
               "OData `$filter`나 카테고리 집계에 쓸 필드는 반드시 `filterable: true` / `facetable: true`를 명시해야 하는", "인덱싱과 쿼리 벡터화를 단일 관리형 파이프라인으로 통합합니다."),
            mk("Document-Level ACL Security Trimming (Pre-Filter)", "인덱스 `allowedGroups`/`allowedUsers` 필드를 `filterable=true`로 저장하고 질의 시 Entra ID 그룹 기반 OData `$filter`를 Pre-Filter로 강제한다",
               "BM25/벡터 점수 계산과 LLM 컨텍스트 주입 이전에 비인가 부서 문서를 원천 차단", "멀티테넌트·전사 RAG의 데이터 유출 사고 예방",
               "LLM 응답 생성 후 후처리로만 숨기면 이미 프롬프트 컨텍스트에 기밀이 노출되는 위험이 남는", "Pre-Filter 동작 원리가 Azure AI Search 보안 트리밍의 핵심입니다."),
            mk("Document Intelligence (Layout Markdown · Prebuilt · Composed)", "RAG용 PDF 표·제목 추출은 `prebuilt-layout`(Markdown 출력), 송장/영수증/신분증은 Prebuilt, 다중 커스텀 양식 자동 분류는 Composed Model을 쓴다",
               "복잡한 재무제표 표 구조 손실 없이 Markdown 청킹 품질 극대화 및 최소 5개 샘플로 Custom Neural/Template 학습", "Custom Classification으로 묶음 PDF 자동 분할·분류",
               "가벼운 간판·스크린샷 텍스트만 읽을 때는 Vision Read OCR이 더 경량·저렴한", "Document Intelligence Layout Markdown + Azure AI Search 조합이 엔터프라이즈 PDF RAG 표준입니다."),
        ]),
        ("Microsoft Responsible AI & Content Safety", [
            mk("Prompt Shields (User Prompt + Indirect Document XPIA)", "Azure AI Content Safety Prompt Shields로 직접 탈옥(User Prompt Attacks)과 외부 RAG 문서·이메일 속 간접 인젝션(Document Attacks / XPIA)을 실시간 차단한다",
               "에이전트·RAG 파이프라인에서 제3자 문서에 숨겨진 악성 지시로 인한 세션 탈취 방어", "Pay-As-You-Go 및 PTU 배포 모두 실시간 통합 지원",
               "단순 금지어 목록(Custom Blocklists)이나 4대 유해 필터만으로는 교묘한 간접 인젝션(XPIA)을 못 막는", "2026 에이전트 보안에서 가장 중요해진 XPIA 방어의 핵심 도구입니다."),
            mk("Groundedness Detection & Correction", "RAG·요약 응답 문장이 제공된 출처 문서에 사실적으로 근거하는지 실시간 판별하고 근거 없는 환각 문장을 탐지·자동 교정(Correction)한다",
               "금융·의료·법무 RAG 챗봇의 허위 사실 생성(Ungrounded Output) 실시간 차단", "신뢰성·안전성(Reliability & Safety) 원칙의 기술적 구현",
               "저작권 보호 텍스트·코드 복제 여부 판별은 Protected Material Detection이 담당하는", "사후 오프라인 평가(Evaluator)를 넘어 실시간 온라인 응답에서 환각을 차단합니다."),
            mk("Protected Material Detection & Copyright Commitment", "저작권 보호 텍스트(가사·기사) 및 오픈소스 코드 무단 복제를 탐지하는 Protected Material 필터와 기본 가드레일을 유지한다",
               "생성형 AI 저작권 분쟁 리스크 완화 및 Microsoft Customer Copyright Commitment(상업 고객 저작권 면책) 요건 충족", "법무·IP 거버넌스 필수 안전장치",
               "내장 콘텐츠 필터와 가드레일을 임의로 비활성화하면 저작권 면책 보호 대상에서 제외되는", "AI PM이 법무팀과 협의할 때 반드시 챙겨야 하는 상업적 IP 보호 조건입니다."),
            mk("4 Harm Categories (0/2/4/6) & Microsoft 6 Responsible AI Principles", "Hate·Sexual·Violence·Self-Harm 4대 유해 카테고리 심각도(0/2/4/6)와 Custom Blocklists를 도메인에 맞게 조정하고 Microsoft 6대 원칙 + Transparency Note를 준수한다",
               "공정성·신뢰성/안전성·개인정보/보안·포용성·투명성·책임성 6대 원칙의 전사 일관 적용", "어린이/교육용(Low=2 엄격 차단) 등 서비스별 맞춤 임계치",
               "임계치를 무조건 가장 엄격하게 잠그면 정상 업무 질의까지 과잉 차단될 수 있는", "기술 필터와 조직 거버넌스(6대 원칙·Transparency Note)를 통합합니다."),
        ]),
    ]),
]

# =========================
# 4. Google Cloud PCA (2,000 Q)
# =========================
GCP_PCA_DOMAINS = [
    ("domain1", "Domain 1: 리소스 계층 · 글로벌 VPC & 하이브리드 (25%)", 500, [
        ("Resource Hierarchy, Global VPC & Shared VPC", [
            mk("Global VPC (단일 글로벌 네트워크)", "전 세계 리전을 단일 VPC로 묶고 리전별 서브넷만 생성해 리전 간 별도 Peering 없이 사설 IP로 자동 통신한다",
               "미국·유럽·아시아 워크로드 간 글로벌 사설 라우팅 단순화 및 AWS 대비 리전 Peering 운영 제거", "서브넷만 리전 단위, VPC 자체는 글로벌 리소스",
               "서로 다른 두 조직의 독립 VPC 간 사설 통신에는 VPC Peering 또는 Private Service Connect가 필요한", "GCP 네트워킹이 AWS 리전 VPC와 근본적으로 다른 제1차별점입니다."),
            mk("Shared VPC (Host + Service Projects)", "중앙 네트워크 팀이 Host Project에서 VPC·서브넷·방화벽·Interconnect를 소유하고, 각 개발팀 Service Project가 워크로드만 부착한다",
               "동일 조직 내 수십 개 서비스 팀의 네트워크 보안 중앙 통제와 프로젝트별 과금·쿼터 격리 동시 달성", "네트워크 관리자와 앱 개발자 권한의 깔끔한 분리",
               "서로 다른 별개 GCP Organization 간에는 Shared VPC를 구성할 수 없는", "조직 내 대규모 멀티 프로젝트 환경의 네트워크 표준 패턴입니다."),
            mk("Private Service Connect (PSC) vs VPC Peering", "서로 다른 조직이거나 CIDR 대역이 중복(Overlap)될 때 VPC Peering 대신 Private Service Connect(PSC)로 서비스 엔드포인트만 단방향 사설 연결한다",
               "M&A 자회사·외부 SaaS와 IP 충돌 걱정 없이 안전하게 사설 API 통신 (AWS PrivateLink 대응)", "비전이적 Peering 한계 및 CIDR 충돌 완벽 우회",
               "단순 동일 조직 내 여러 프로젝트의 중앙 서브넷 공유에는 Shared VPC가 더 표준인", "VPC Peering의 비전이성 및 CIDR 중복 불가 제약을 깔끔히 해결합니다."),
            mk("Organization → Folders → Projects & Org Policy", "다계층 Folders로 사업부·환경을 나누어 하향식 IAM 상속을 설계하고, Organization Policy로 외부 IP 금지·리전 제한을 강제한다",
               "하위 프로젝트에서 철회할 수 없는 상위 IAM Allow 사고를 예방하고 전사 보안 가드레일 강제", "Project 단위 과금·쿼터·API 격리 유지",
               "Organization Policy는 리소스 설정 제약을 거는 가드레일이지 개별 사용자 IAM 역할 부여 수단은 아닌", "GCP IAM의 하향식 누적 상속 규칙과 Org Policy 가드레일의 정확한 조합입니다."),
        ]),
        ("Global Edge LB, Armor & Hybrid Connectivity", [
            mk("Global External ALB (Anycast + CDN + Cloud Armor)", "단일 글로벌 Anycast IP를 제공하는 Global External Application Load Balancer에 Cloud CDN과 Cloud Armor(WAF/DDoS)를 결합한다",
               "전 세계 사용자를 최단 Google 엣지로 인입하고 리전 장애 시 1초 내 타 리전 NEG로 자동 페일오버", "Premium Tier 글로벌 백본(Cold Potato Routing) 활용",
               "Standard Network Tier에서는 글로벌 Anycast 로드 밸런싱을 사용할 수 없는", "단일 IP로 멀티 리전 페일오버+CDN+WAF를 통합하는 GCP 엣지 최강 무기입니다."),
            mk("Dedicated Interconnect vs Partner Interconnect", "코로케이션 물리 직결(10/100 Gbps)은 Dedicated Interconnect, 코로케이션 없이 통신사 경유(50Mbps~50Gbps)는 Partner Interconnect를 선택한다",
               "온프레미스 대규모 하이브리드 데이터의 일관된 초저지연 사설 회선 확보 (이중화 시 99.99% SLA)", "Cloud Router BGP 동적 라우팅으로 무중단 우회",
               "기본 전용선은 IPsec 암호화가 미포함이므로 전송 암호화 규제 시 HA VPN over Interconnect 또는 MACsec이 필요한", "코로케이션 보유 여부와 대역폭 규모에 따른 명확한 선택 기준입니다."),
            mk("HA VPN (99.99% SLA IPsec)", "공용 인터넷 위에서 이중 인터페이스와 Cloud Router BGP 동적 라우팅 기반 HA VPN을 구성한다",
               "코로케이션 없이 빠른 구축, 기본 IPsec 전송 암호화, 그리고 99.99% 가용성 SLA 확보", "Interconnect 구축 전 브리지 또는 자동 페일오버 백업 회선",
               "100 Gbps급 초고대역폭 저지연 전용선이 필수인 환경에는 Dedicated Interconnect가 필요한", "Classic VPN과 달리 99.99% SLA와 이중화 BGP를 기본 보장합니다."),
            mk("Private Google Access vs Cloud NAT vs IAP", "프라이빗 VM의 Google API 접근은 Private Google Access, 외부 인터넷 아웃바운드는 Cloud NAT, VPN 없는 제로트러스트 SSH/HTTPS 접속은 IAP를 적용한다",
               "외부 퍼블릭 IP 0개인 프라이빗 워크로드의 Google API 통신·패치 다운로드·원격 접속 완벽 분리", "Bastion Host와 전통 VPN 제거(BeyondCorp)",
               "Private Google Access만 켜서는 외부 서드파티 인터넷 API 호출이 불가능한", "프라이빗 VM 운영 시 가장 자주 혼동되는 3가지 네트워킹 도구의 정확한 역할 분리입니다."),
        ]),
    ]),
    ("domain2", "Domain 2: 컴퓨트 · DB(Spanner/Bigtable) & 스토리지 (25%)", 500, [
        ("Compute Selection Matrix", [
            mk("Cloud Run (Scale-to-Zero Serverless Containers)", "상태 비저장 도커 컨테이너 API를 Cloud Run에 배포해 클러스터 관리 없이 요청 0일 때 Scale-to-Zero(비용 $0) 및 필요 시 GPU 추론까지 실행한다",
               "마이크로서비스·웹 API·간헐적 경량 LLM 추론의 최소 운영 부담과 유휴 비용 $0 달성", "Eventarc 이벤트 통합 및 빠른 리비전 트래픽 분할",
               "복잡한 DaemonSet·StatefulSet·커스텀 커널이나 대규모 멀티노드 TPU 학습에는 GKE가 필요한", "운영 오버헤드 최소와 컨테이너 이식성을 동시에 잡는 GCP 1순위 컴퓨트입니다."),
            mk("GKE Autopilot vs GKE Standard", "노드·보안·스케일링 완전 관리와 Pod 단위 과금은 GKE Autopilot, 특수 커널·노드풀·대규모 GPU/TPU 미세 제어는 GKE Standard를 선택한다",
               "Kubernetes 표준 생태계(Helm/Argo CD/Gateway API)를 활용하되 운영 부담과 제어권 균형 최적화", "Autopilot의 기본 보안 강화 및 유휴 노드 비용 제거",
               "GKE Autopilot은 호스트 OS 커널 파라미터 수정이나 특권(Privileged) 데몬셋에 제약이 있는", "Autopilot(운영 최소)과 Standard(노드 완전 제어)의 선택 기준이 PCA 핵심입니다."),
            mk("Cloud Run functions (FaaS)", "GCS 파일 업로드나 Pub/Sub 이벤트에 반응하는 단순 경량 글루 코드를 Cloud Run functions(구 Cloud Functions)로 실행한다",
               "도커 파일 관리조차 불필요한 단일 목적 이벤트 드리븐 자동화 함수", "완전 서버리스 호출당 과금",
               "장시간 대용량 스트리밍 ETL 파이프라인에는 Cloud Dataflow가 적합한", "단순 이벤트 트리거 경량 코드에 특화된 FaaS입니다."),
            mk("Compute Engine (GCE) + Regional MIG + Live Migration", "레거시 모놀리스·특수 OS 앱을 Regional Managed Instance Group(다중 존 자동 복구·오토스케일링)에 배치하고 기본 무중단 Live Migration을 활용한다",
               "호스트 유지보수 시 다운타임 없는 VM 운영과 커스텀 vCPU/RAM 조합 최적화", "Lift & Shift 이관 및 상태 저장 레거시 호환",
               "컨테이너화된 상태 비저장 현대 웹 앱에는 Cloud Run이나 GKE Autopilot보다 OS 패치 부담이 큰", "GCE만의 고유 강점(Live Migration·커스텀 머신 타입)과 MIG 고가용성 조합입니다."),
        ]),
        ("Database & Storage Selection Matrix", [
            mk("Cloud Spanner (99.999% Global ACID)", "TrueTime 기반 글로벌 수평 확장 관계형 DB인 Cloud Spanner(멀티/듀얼 리전)를 UUIDv4/비트 반전 키로 설계한다",
               "전 세계 동시 쓰기, 강한 외부 일관성(ACID), 무제한 수평 확장 및 99.999% 가용성 SLA 동시 요구", "금융 원장·Cymbal Retail 글로벌 재고의 유일한 정답",
               "순차 증가 정수/타임스탬프를 기본 키 선두에 두면 스플릿 핫스팟이 발생하는", "Cloud SQL(단일 리전·수직 확장 한계)과 Bigtable(비관계형)을 압도하는 글로벌 ACID DB입니다."),
            mk("AlloyDB for PostgreSQL (HTAP 99.99%)", "표준 PostgreSQL 100% 호환에 4배 고속 트랜잭션·100배 분석 가속·`pgvector`를 제공하는 AlloyDB for PostgreSQL을 선택한다",
               "기존 PostgreSQL 앱의 코드 변경 없이 초고성능 HTAP(트랜잭션+실시간 분석) 및 99.99% SLA 확보", "Cloud SQL 대비 압도적 처리량과 AI 벡터 검색 통합",
               "전 세계 멀티 리전 Active-Active 99.999% 강한 일관성 SQL에는 Cloud Spanner가 필요한", "Cloud SQL과 Cloud Spanner 사이의 고성능 엔터프라이즈 PostgreSQL 포지션입니다."),
            mk("Cloud Bigtable (IoT/Telemetry <10ms)", "HBase 호환 와이드컬럼 NoSQL인 Cloud Bigtable을 고카디널리티 접두사 Row Key로 설계한다",
               "KnightMotives 커넥티드카·IoT·금융 시계열의 페타바이트급 초저지연(<10ms) 대량 쓰기/조회", "노드 추가만으로 선형 처리량 확장",
               "복합 다중 테이블 SQL JOIN이나 모바일 오프라인 동기화에는 BigQuery/Firestore가 적합한", "단순 타임스탬프 선두 Row Key 핫스팟을 피하는 설계가 실무·시험 핵심입니다."),
            mk("Firestore vs BigQuery vs Cloud Storage (Archive ms)", "모바일 실시간/오프라인 동기화는 Firestore, 페타바이트 SQL 분석은 BigQuery(파티셔닝+클러스터링), 장기 객체 보관은 GCS Archive(ms 즉시 조회·Autoclass)를 선택한다",
               "모바일 문서 앱·서버리스 DWH·초저가 즉시 조회 객체 스토리지의 완벽한 적재적소 매핑", "AWS Glacier와 달리 GCS Archive도 밀리초 즉시 응답",
               "BigQuery는 고빈도 단건 OLTP 행 업데이트 용도가 아니며 GCS Archive는 365일 미만 조기 삭제 수수료가 있는", "GCP 데이터/스토리지 3대 핵심 서비스의 경계와 특성을 정확히 구분합니다."),
        ]),
    ]),
    ("domain3", "Domain 3: 보안(VPC-SC) · SRE 관측성 & FinOps (25%)", 500, [
        ("Zero-Trust Security & Supply Chain", [
            mk("VPC Service Controls (VPC-SC)", "BigQuery·Cloud Storage·Vertex AI 등 관리형 API 주변에 VPC Service Controls 보안 경계(Perimeter)를 설정한다",
               "IAM 자격 증명이 탈취되거나 악의적 내부자가 외부 프로젝트로 데이터를 복사하려는 반출(Exfiltration) 원천 차단", "EHR Healthcare HIPAA 규제 대응의 핵심 방어선",
               "웹 애플리케이션 앞단의 L7 SQLi/DDoS 공격 차단은 Cloud Armor가 별도 담당하는", "IAM만으로는 막지 못하는 '합법적 자격 증명 악용 데이터 반출'을 API 경계에서 봉쇄합니다."),
            mk("Workload Identity Federation & GKE Workload Identity", "외부 CI(GitHub Actions/AWS)는 Workload Identity Federation으로, GKE 파드는 GKE Workload Identity로 OIDC 단기 토큰 인증을 구성한다",
               "유출 사고의 주범인 장기 Service Account JSON 키 파일 전면 제거 및 파드 단위 최소 권한 강제", "Service Account Impersonation으로 로컬 개발자 키도 제거",
               "JSON 키를 Secret/ConfigMap에 저장하는 레거시 방식은 키 로테이션과 유출 감사에 치명적인", "GCP 제로트러스트 ID 관리의 절대 표준입니다."),
            mk("Binary Authorization + Artifact Analysis + Confidential Computing", "서명 검증 컨테이너만 GKE에 허용하는 Binary Authorization과 사용 중 메모리(RAM)까지 암호화하는 Confidential Computing을 적용한다",
               "소프트웨어 공급망 변조 차단 및 금융·의료 사용 중 데이터(Data in Use) 하드웨어 암호화 보호", "Cloud EKM으로 외부 HSM 키 통제까지 확장 가능",
               "실시간 LLM 프롬프트 인젝션 방어는 Model Armor가 별도 담당하는", "빌드·배포(Binary Auth)와 런타임 메모리(Confidential VM/GKE)까지 빈틈없이 보호합니다."),
            mk("Model Armor + Sensitive Data Protection + Security Command Center", "LLM 프롬프트 방어(Model Armor), 데이터 적재 전 PII 비식별화(Sensitive Data Protection), 조직 전체 위협·태세 관제(SCC)를 통합한다",
               "생성형 AI 보안, 개인정보 보호, 멀티 프로젝트 CSPM/CNAPP 취약점 중앙 통제", "HIPAA/PCI-DSS/CIS 규정 준수 자동 모니터링",
               "개별 VM 방화벽 규칙이나 BGP 라우팅 제어 자체를 대체하지는 않는", "데이터·AI·클라우드 인프라 전 영역을 아우르는 GCP 보안 3종 세트입니다."),
        ]),
        ("SRE Observability, Release & FinOps", [
            mk("Cloud Logging (Log Router) + Monitoring (SLO/Error Budget)", "Admin Activity 감사 로그(400일 무료)를 Log Router로 GCS/BigQuery에 분기하고, Cloud Monitoring에서 SLI/SLO와 Error Budget 소진율(Burn Rate)을 관리한다",
               "오류 예산 소진 시 신규 배포 동결·안정성 집중이라는 Google SRE 운영 거버넌스 구현", "BigQuery 기반 Log Analytics로 고속 SQL 보안 조사",
               "Data Access 감사 로그는 대량이라 기본 비활성화되어 있으므로 규제 요건 시 명시적 활성화가 필요한", "로그 보관 비용 최적화와 SRE 신뢰성 공학을 동시에 달성합니다."),
            mk("Cloud Trace + Cloud Profiler + Cloud Deploy (Canary)", "분산 요청 지연은 Cloud Trace, 운영 CPU/힙 병목은 Cloud Profiler로 분석하고 Cloud Deploy로 카나리(5%→25%→100%) 자동 롤백 배포를 수행한다",
               "마이크로서비스 성능 병목 정밀 진단과 무중단 점진적 릴리스·안전한 자동 롤백", "Cloud Emulators로 로컬 무료 테스트 및 Gemini Cloud Assist RCA 가속",
               "단순 메트릭 임계치 알람 자체는 Cloud Monitoring Alerting이 담당하는", "관측성(Trace/Profiler)과 안전한 딜리버리(Cloud Deploy)의 완성형 조합입니다."),
            mk("Committed Use Discounts (CUDs — 최대 70%↓)", "Active Assist Right-Sizing 후 상시 베이스라인에 1/3년 Resource-based 또는 Flexible Spend-based CUD를 적용한다",
               "GCE·GKE Autopilot·Cloud Run·Cloud SQL·AlloyDB 전반의 상시 컴퓨트 비용 최대 70% 절감", "유연한 Spend-based CUD로 서비스 진화 대응",
               "중단 허용 배치에 쓰는 Spot VMs와는 CUD 할인을 중복 적용할 수 없는", "AWS Savings Plans에 대응하는 GCP 핵심 베이스라인 절감 레버입니다."),
            mk("Spot VMs (최대 91%↓) + Billing Export to BigQuery", "체크포인트가 구현된 배치·렌더링·ML 학습은 Spot VMs(최대 91%↓)로 돌리고, 상세 청구서를 BigQuery로 내보내 라벨(Labels)별 원가를 분석한다",
               "배치 컴퓨트 비용 극한 절감 및 조직 전체 단위 경제성(Unit Economics) 대시보드 구축", "예산 알림 + Active Assist 유휴 자원 정리 연계",
               "Spot VMs는 30초 회수 통지로 언제든 선점될 수 있어 상태 저장 실시간 DB에는 불가한", "최대 91% 할인(Spot)과 투명한 원가 귀속(BigQuery Billing Export) 조합입니다."),
        ]),
    ]),
    ("domain4", "Domain 4: Vertex AI · 데이터 & 2026 사례 4종 (25%)", 500, [
        ("Data & AI Platform Differentiators", [
            mk("Pub/Sub → Cloud Dataflow (Apache Beam) → BigQuery/Bigtable", "글로벌 이벤트 수집(Pub/Sub) 후 서버리스 Apache Beam(Dataflow, Event-Time Windowing)으로 스트림·배치 통합 변환해 BigQuery와 Bigtable에 적재한다",
               "지연 도착 데이터(Late Data) 정밀 집계, KnightMotives 커넥티드카 텔레메트리 및 실시간 매출 분석", "Ordering Key·Dead-Letter Topic으로 순서와 장애 격리 보장",
               "기존 온프레미스 Hadoop/Spark 잡을 최소 수정으로 Lift & Shift할 때는 Cloud Dataproc이 더 빠른", "GCP 데이터 엔지니어링의 황금 표준 스트리밍 파이프라인입니다."),
            mk("BigQuery ML & BigQuery Omni & BI Engine", "데이터 이동 없는 SQL 기반 ML(BigQuery ML), AWS/Azure 데이터 직접 SQL 쿼리(BigQuery Omni), 서브 초 BI 가속(BI Engine + Looker)을 조합한다",
               "SQL 분석팀의 즉각적 예측/Gemini 추론, 멀티클라우드 Egress 비용 $0 분석 및 전사 LookML 지표 통일", "Dataplex로 데이터 품질·계보(Lineage) 중앙 거버넌스",
               "초저지연(<10ms) 단건 모바일 문서 동기화에는 Firestore가 적합한", "데이터 복사 없이 분석·ML·멀티클라우드를 해결하는 BigQuery 생태계의 핵심입니다."),
            mk("Vertex AI (Model Garden · Agent Builder · Vector Search · Feature Store)", "Model Garden(Gemini/Claude/Llama), Agent Builder(Google Search Grounding), ScaNN 기반 Vector Search, BigQuery 연동 Feature Store를 통합한다",
               "엔터프라이즈 RAG·대화형 에이전트 구축, 수십억 벡터 ms 검색, 학습-추론 피처 일관성 및 Model Monitoring(Skew/Drift)", "Vertex AI Pipelines로 MLOps 서버리스 자동화",
               "극단적 커스텀 대규모 분산 FM 사전학습 인프라 제어에는 GKE AI Hypercomputer가 필요한", "구글 클라우드 통합 AI 플랫폼의 엔드투엔드 표준 스택입니다."),
            mk("GKE AI Hypercomputer (GPUs/TPUs + Kueue + GCS FUSE)", "GKE에 Cloud TPU 슬라이스/NVIDIA GPU, Kueue·KubeRay 잡 스케줄러, Cloud Storage FUSE 병렬 캐시를 결합한다",
               "대규모 파운데이션 모델 분산 학습 및 초고처리량 커스텀 서빙 최적화", "스토리지 복사 없이 GCS 대용량 학습 데이터 고속 스트리밍",
               "단순 API 기반 Gemini 호출에는 Vertex AI 엔드포인트가 훨씬 간편하고 저렴한", "대규모 AI 모델 자체 학습·서빙에서 GCP만의 Cloud TPU 강점을 극대화합니다."),
        ]),
        ("2026 PCA 4 Official Case Studies", [
            mk("Altostrat Media 청사진", "GKE 현대화 + Global External ALB/Cloud CDN/Cloud Armor + Cloud Storage 미디어 파이프라인 + Vertex AI(Gemini/Agent Builder) 추천·분석을 구성한다",
               "글로벌 대용량 영상 스트리밍 전달, 엣지 캐싱·보안 및 GenAI 기반 콘텐츠 메타데이터 분석·개인화 추천", "Altostrat Media 공식 사례 연구 핵심 요구 충족",
               "HIPAA 의료 규제 중심의 EHR Healthcare나 커넥티드카 시계열 중심의 KnightMotives와는 초점이 다른", "2026 신규 사례 연구 Altostrat Media의 정석 아키텍처입니다."),
            mk("Cymbal Retail 청사진", "Interconnect + Shared VPC 하이브리드 연결 위에 Cloud Spanner(강한 일관성 재고) + Pub/Sub→Dataflow→BigQuery(실시간 POS 분석) + Cloud Run을 배치한다",
               "온프레미스 매장 POS와 클라우드 간 옴니채널 실시간 재고 일관성 및 전국 매출 분석 현대화", "Cymbal Retail 공식 사례 연구 핵심 요구 충족",
               "단일 리전 Cloud SQL만으로는 글로벌/전국 대규모 동시 POS 쓰기 확장에 한계가 있는", "2026 신규 사례 연구 Cymbal Retail의 정석 아키텍처입니다."),
            mk("EHR Healthcare 청사진", "HIPAA BAA + VPC Service Controls + CMEK + Sensitive Data Protection + Multi-Region DB DR + GKE + Cloud Audit Logs를 구성한다",
               "전자의무기록(EMR)의 엄격한 HIPAA 개인정보 보호, 데이터 반출 원천 차단 및 재해 복구 현대화", "EHR Healthcare 공식 사례 연구 핵심 요구 충족",
               "VPC-SC와 CMEK 없이 단순 IAM만으로는 의료 데이터 반출 감사 기준을 충족하기 어려운", "유지된 핵심 의료 사례 연구 EHR Healthcare의 정석 아키텍처입니다."),
            mk("KnightMotives Automotive 청사진", "하이브리드 연결 + Pub/Sub(차량 이벤트) → Cloud Dataflow(실시간 변환) → Cloud Bigtable(<10ms 시계열) + BigQuery/Vertex AI(예측 정비 AI)를 구성한다",
               "수백만 대 커넥티드카 실시간 텔레메트리 무손실 수집 및 차량 부품 고장 예측 정비 AI 구현", "KnightMotives Automotive 공식 사례 연구 핵심 요구 충족",
               "관계형 Cloud SQL에 초당 수십만 건 차량 센서 시계열을 직접 쓰면 쓰기 병목으로 마비되는", "2026 신규 사례 연구 KnightMotives Automotive의 정석 아키텍처입니다."),
        ]),
    ]),
]

def main():
    az_data, az_dist = generate_2000_questions("AZAI", AZURE_AI_DOMAINS, seed=20261213)
    save_track_cbt(os.path.join(STUDY_ROOT, "azure-ai"), az_data, "Microsoft Azure AI", ver="20261202_1820")
    print("  Azure AI answer dist A/B/C/D:", az_dist)

    gcp_data, gcp_dist = generate_2000_questions("GCP", GCP_PCA_DOMAINS, seed=20261214)
    save_track_cbt(os.path.join(STUDY_ROOT, "gcp-pca"), gcp_data, "Google Cloud PCA", ver="20261202_1820")
    print("  GCP PCA answer dist A/B/C/D:", gcp_dist)

if __name__ == "__main__":
    main()
