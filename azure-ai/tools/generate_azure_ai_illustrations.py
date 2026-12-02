#!/usr/bin/env python3
"""Generate 6 publication-grade bilingual SVG illustrations for /azure-ai (AI-900 & AI-102/AI-103)."""
import os
import re
import xml.etree.ElementTree as ET

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "images")
os.makedirs(OUT_DIR, exist_ok=True)

FONT = "Inter, 'Noto Sans KR', -apple-system, BlinkMacSystemFont, sans-serif"

DEFS = f"""
  <defs>
    <linearGradient id="hdrGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#0369a1"/>
    </linearGradient>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/>
    </marker>
    <marker id="arrowBlue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0284c7"/>
    </marker>
    <filter id="shadow" x="-5%" y="-5%" width="110%" height="115%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0f172a" flood-opacity="0.08"/>
    </filter>
  </defs>
  <style>
    text {{ font-family: {FONT}; }}
    .title {{ font-size: 20px; font-weight: 800; fill: #ffffff; }}
    .subtitle {{ font-size: 12px; font-weight: 500; fill: #bae6fd; }}
    .badge {{ font-size: 11px; font-weight: 800; fill: #38bdf8; letter-spacing: 0.06em; }}
    .sec-hdr {{ font-size: 12.5px; font-weight: 800; fill: #1e293b; }}
    .foot {{ font-size: 10.5px; fill: #64748b; }}
  </style>
"""

def esc(s):
    return re.sub(r'&(?!amp;|lt;|gt;|quot;|apos;|#)', '&amp;', s)

def wrap_svg(w, h, badge, title, subtitle, body):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
{DEFS}
  <rect width="{w}" height="{h}" rx="14" fill="#f8fafc"/>
  <rect width="{w}" height="82" rx="14" fill="url(#hdrGrad)"/>
  <rect y="68" width="{w}" height="14" fill="url(#hdrGrad)"/>
  <text x="28" y="25" class="badge">{esc(badge)}</text>
  <text x="28" y="50" class="title">{esc(title)}</text>
  <text x="28" y="70" class="subtitle">{esc(subtitle)}</text>
{esc(body)}
  <text x="28" y="{h - 14}" class="foot">study.askpapa.net/azure-ai · Microsoft Azure AI (AI-900 &amp; AI-103/AI-102) Architecture Reference</text>
</svg>
"""

def svg_01():
    domains = [
        ("D1 · 25–30%", "계획 · 보안 · 관리", "Microsoft Foundry 구조", "Entra ID · Private Link", "Content Safety · 비용", "#0284c7"),
        ("D2 · 30–35%", "생성형 AI & 에이전트", "Azure OpenAI · PTU", "Foundry Agent · MCP", "Prompt Flow · Evals", "#7c3aed"),
        ("D3 · 10–15%", "컴퓨터 비전", "AI Vision 4.0 · OCR", "Custom Vision 분류/탐지", "Face API 제한적 접근", "#059669"),
        ("D4 · 10–15%", "텍스트 · 음성 · NLP", "AI Language · CLU/CQA", "AI Speech STT/TTS", "AI Translator 다국어", "#d97706"),
        ("D5 · 10–15%", "지식 마이닝 · 추출", "Azure AI Search RAG", "Hybrid + Semantic L2", "Document Intelligence", "#dc2626"),
    ]
    cards = []
    for i, (pct, t, l1, l2, l3, col) in enumerate(domains):
        x = 28 + i * 211
        cards.append(f"""
  <g filter="url(#shadow)">
    <rect x="{x}" y="118" width="199" height="218" rx="10" fill="#ffffff" stroke="{col}" stroke-width="2"/>
    <rect x="{x}" y="118" width="199" height="36" rx="10" fill="{col}"/>
    <rect x="{x}" y="144" width="199" height="10" fill="{col}"/>
    <text x="{x+99}" y="141" text-anchor="middle" font-size="12" font-weight="800" fill="#ffffff">{pct}</text>
    <text x="{x+99}" y="178" text-anchor="middle" font-size="13" font-weight="800" fill="#0f172a">{t}</text>
    <line x1="{x+16}" y1="192" x2="{x+183}" y2="192" stroke="#e2e8f0"/>
    <text x="{x+14}" y="218" font-size="10.6" font-weight="600" fill="#334155">• {l1}</text>
    <text x="{x+14}" y="246" font-size="10.6" font-weight="600" fill="#334155">• {l2}</text>
    <text x="{x+14}" y="274" font-size="10.6" font-weight="700" fill="{col}">• {l3}</text>
    <rect x="{x+14}" y="294" width="171" height="28" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>
    <text x="{x+99}" y="312" text-anchor="middle" font-size="9.8" font-weight="700" fill="#475569">AI-103(2026) · AI-900 연계</text>
  </g>""")
    body = f"""
  <text x="28" y="106" class="sec-hdr">🗺️ Microsoft Azure AI 5대 핵심 설계 영역 (2026 최신 AI-103 후속 커리큘럼 & AI-900 통합)</text>
  {''.join(cards)}
  <rect x="28" y="356" width="1044" height="148" rx="12" fill="#ffffff" stroke="#0284c7" stroke-width="1.8" filter="url(#shadow)"/>
  <text x="48" y="384" font-size="12.8" font-weight="800" fill="#0369a1">📢 2026년 Microsoft Azure AI 자격증 핵심 변화 (AI-102 → AI-103 세대교체)</text>
  <rect x="48" y="400" width="490" height="86" rx="8" fill="#f0f9ff" stroke="#7dd3fc"/>
  <text x="64" y="424" font-size="11.5" font-weight="800" fill="#0369a1">AI-900: Azure AI Fundamentals (현행 유지 · 영구 유효)</text>
  <text x="64" y="445" font-size="10.2" fill="#334155">• 45분 · 700점 합격 · $99 · 만료 없음 (비개발자·AI PM 입문)</text>
  <text x="64" y="465" font-size="10.2" fill="#334155">• AI 워크로드 · ML 기초 · 비전 · NLP · 생성형 AI(20–25%)</text>

  <rect x="556" y="400" width="498" height="86" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="572" y="424" font-size="11.5" font-weight="800" fill="#5b21b6">AI-103: Developing AI Apps & Agents (AI-102 후속 · 오픈북!)</text>
  <text x="572" y="445" font-size="10.2" fill="#334155">• 2026.06.30 AI-102 은퇴 → AI-103으로 통합 (생성형 AI+에이전트 35%)</text>
  <text x="572" y="465" font-size="10.2" font-weight="700" fill="#6d28d9">• 100~120분 · 700점 · $165 · 시험 중 Microsoft Learn 오픈북 열람 가능</text>
"""
    return wrap_svg(1100, 535, "FIGURE 01 · MICROSOFT AZURE AI ROADMAP",
                    "Microsoft Azure AI 심층 학습 지도 (AI-900 · AI-103/AI-102 & Microsoft Foundry)",
                    "엔터프라이즈 Azure OpenAI · Foundry Agent Service · AI Search · Responsible AI 통합 커리큘럼", body)

def svg_02():
    body = """
  <rect x="28" y="102" width="1044" height="232" rx="12" fill="#ffffff" stroke="#0284c7" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="102" width="1044" height="32" rx="12" fill="#0284c7"/>
  <rect x="28" y="124" width="1044" height="10" fill="#0284c7"/>
  <text x="44" y="123" font-size="12.5" font-weight="800" fill="#fff">🏗️ 1. Microsoft Foundry (구 Azure AI Foundry) 통합 리소스 계층</text>

  <rect x="46" y="148" width="242" height="168" rx="8" fill="#f0f9ff" stroke="#7dd3fc"/>
  <text x="60" y="170" font-size="12" font-weight="800" fill="#0369a1">Foundry Resource</text>
  <text x="60" y="192" font-size="10.2" fill="#334155">• 통합 최상위 Azure AI 리소스</text>
  <text x="60" y="210" font-size="10.2" fill="#334155">• 기존 Hub+OpenAI 분리 단순화</text>
  <text x="60" y="228" font-size="10.2" fill="#334155">• Entra ID · VNet · CMK 중앙 적용</text>
  <text x="60" y="250" font-size="10" font-weight="700" fill="#0284c7">RBAC: Foundry Owner / User /</text>
  <text x="60" y="268" font-size="10" font-weight="700" fill="#0284c7">Foundry Project Manager</text>
  <text x="60" y="294" font-size="9.5" fill="#475569">프로젝트 단위 격리·비용 추적</text>

  <line x1="288" y1="232" x2="318" y2="232" stroke="#0284c7" stroke-width="2" marker-end="url(#arrowBlue)"/>

  <rect x="322" y="148" width="234" height="168" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="336" y="170" font-size="12" font-weight="800" fill="#5b21b6">Model Catalog & Deploy</text>
  <text x="336" y="192" font-size="10.2" fill="#334155">• Azure OpenAI (GPT-4o / o-시리즈)</text>
  <text x="336" y="210" font-size="10.2" fill="#334155">• Meta Llama · Mistral · Phi-4</text>
  <text x="336" y="228" font-size="10.2" fill="#334155">• Pay-As-You-Go vs PTU 예약</text>
  <text x="336" y="250" font-size="10.2" fill="#334155">• Global Standard / Data Zone</text>
  <text x="336" y="274" font-size="10" font-weight="700" fill="#6d28d9">• Fine-Tuning & Model Distillation</text>
  <text x="336" y="294" font-size="9.5" fill="#475569">단일 Foundry SDK로 모델 교체</text>

  <line x1="556" y1="232" x2="586" y2="232" stroke="#0284c7" stroke-width="2" marker-end="url(#arrowBlue)"/>

  <rect x="590" y="148" width="464" height="168" rx="8" fill="#ecfdf5" stroke="#34d399"/>
  <text x="606" y="170" font-size="12" font-weight="800" fill="#065f46">🤖 Foundry Agent Service (엔터프라이즈 에이전트 런타임)</text>
  <text x="606" y="192" font-size="10.3" fill="#334155">• <tspan font-weight="800">Toolboxes:</tspan> Bing 웹 검색 · File Search · Code Interpreter(microVM 격리)</text>
  <text x="606" y="212" font-size="10.3" fill="#334155">• <tspan font-weight="800" fill="#059669">MCP (Model Context Protocol) 서버:</tspan> 사내 API/DB/SaaS 표준 도구 연결</text>
  <text x="606" y="232" font-size="10.3" fill="#334155">• <tspan font-weight="800">멀티 에이전트 오케스트레이션:</tspan> Semantic Kernel / AutoGen / Agent SDK</text>
  <text x="606" y="252" font-size="10.3" fill="#334155">• <tspan font-weight="800">원클릭 배포:</tspan> Microsoft Teams · Microsoft 365 Copilot 채널 즉시 게시</text>
  <text x="606" y="274" font-size="10.3" fill="#334155">• <tspan font-weight="800">관측성(Tracing):</tspan> OpenTelemetry + Application Insights로 도구 호출 추적</text>
  <text x="606" y="296" font-size="9.8" font-weight="700" fill="#047857">★ Entra ID 사용자 권한 위임(On-Behalf-Of)으로 안전한 사내 액션 실행</text>

  <!-- Bottom: Prompt Flow & Evaluation -->
  <rect x="28" y="352" width="1044" height="162" rx="12" fill="#0f172a"/>
  <text x="48" y="380" font-size="12.5" font-weight="800" fill="#38bdf8">📊 2. Foundry Evaluation & GenAIOps (품질 · 안전성 · 회귀 자동 검증)</text>
  <rect x="48" y="396" width="322" height="100" rx="8" fill="#1e293b" stroke="#334155"/>
  <text x="64" y="418" font-size="11.5" font-weight="800" fill="#fbbf24">AI-Assisted 품질 평가 지표</text>
  <text x="64" y="438" font-size="10.2" fill="#e2e8f0">• Groundedness (출처 근거성 1~5)</text>
  <text x="64" y="456" font-size="10.2" fill="#e2e8f0">• Relevance (질문 관련성)</text>
  <text x="64" y="474" font-size="10.2" fill="#e2e8f0">• Coherence & Fluency (논리·유창성)</text>

  <rect x="388" y="396" width="322" height="100" rx="8" fill="#1e293b" stroke="#334155"/>
  <text x="404" y="418" font-size="11.5" font-weight="800" fill="#f87171">AI Red Teaming & 안전 평가</text>
  <text x="404" y="438" font-size="10.2" fill="#e2e8f0">• 공격 시뮬레이터(Direct/Indirect XPIA)</text>
  <text x="404" y="456" font-size="10.2" fill="#e2e8f0">• 유해성(Hate/Violence/Self-Harm)</text>
  <text x="404" y="474" font-size="10.2" fill="#e2e8f0">• 저작권 보호 자료 유출률(Protected)</text>

  <rect x="728" y="396" width="324" height="100" rx="8" fill="#1e293b" stroke="#334155"/>
  <text x="744" y="418" font-size="11.5" font-weight="800" fill="#34d399">Azure OpenAI PTU vs Standard</text>
  <text x="744" y="438" font-size="10.2" fill="#e2e8f0">• Standard / Global Standard: 토큰 종량제</text>
  <text x="744" y="456" font-size="10.2" fill="#e2e8f0">• Data Zone: EU/US 데이터 경계 보장</text>
  <text x="744" y="474" font-size="10.2" fill="#e2e8f0">• PTU: 전용 처리량·예측 가능한 지연 SLA</text>
"""
    return wrap_svg(1100, 540, "FIGURE 02 · MICROSOFT FOUNDRY & AGENT SERVICE",
                    "Microsoft Foundry 통합 아키텍처 & Foundry Agent Service (MCP · Toolboxes · Evals)",
                    "Foundry Resource/Projects, Model Catalog, MCP 도구 연동 에이전트 및 GenAIOps 평가 파이프라인", body)

def svg_03():
    body = """
  <!-- Ingestion Pipeline -->
  <rect x="28" y="100" width="1044" height="186" rx="12" fill="#ffffff" stroke="#0284c7" stroke-width="2" filter="url(#shadow)"/>
  <text x="46" y="126" class="sec-hdr">📥 1. Azure AI Search 인덱싱 파이프라인 (Integrated Vectorization & AI Enrichment Skillsets)</text>

  <rect x="46" y="144" width="174" height="122" rx="8" fill="#f0f9ff" stroke="#7dd3fc"/>
  <text x="133" y="168" text-anchor="middle" font-size="12" font-weight="800" fill="#0369a1">Data Sources</text>
  <text x="133" y="190" text-anchor="middle" font-size="10" fill="#334155">Azure Blob Storage</text>
  <text x="133" y="208" text-anchor="middle" font-size="10" fill="#334155">OneLake · SharePoint</text>
  <text x="133" y="226" text-anchor="middle" font-size="10" fill="#334155">Cosmos DB · Azure SQL</text>
  <text x="133" y="250" text-anchor="middle" font-size="9.5" font-weight="700" fill="#0284c7">PDF · DOCX · 이미지</text>
  <line x1="220" y1="205" x2="250" y2="205" stroke="#0284c7" stroke-width="2" marker-end="url(#arrowBlue)"/>

  <rect x="254" y="144" width="234" height="122" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="371" y="168" text-anchor="middle" font-size="12" font-weight="800" fill="#5b21b6">Indexer & Skillsets</text>
  <text x="371" y="190" text-anchor="middle" font-size="10" fill="#334155">• Document Cracking (텍스트 추출)</text>
  <text x="371" y="208" text-anchor="middle" font-size="10" fill="#334155">• OCR · Key Phrase · PII 마스킹</text>
  <text x="371" y="226" text-anchor="middle" font-size="10" fill="#334155">• Split Skill(청킹) + Embedding Skill</text>
  <text x="371" y="250" text-anchor="middle" font-size="9.5" font-weight="700" fill="#6d28d9">• Custom Web API Skill 확장 가능</text>
  <line x1="488" y1="205" x2="518" y2="205" stroke="#0284c7" stroke-width="2" marker-end="url(#arrowBlue)"/>

  <rect x="522" y="144" width="248" height="122" rx="8" fill="#ecfdf5" stroke="#34d399"/>
  <text x="646" y="168" text-anchor="middle" font-size="12" font-weight="800" fill="#065f46">Search Index (HNSW)</text>
  <text x="646" y="190" text-anchor="middle" font-size="10" fill="#334155">• 역색인(BM25 키워드) + 벡터 필드</text>
  <text x="646" y="208" text-anchor="middle" font-size="10" fill="#334155">• 필터 가능한 메타데이터(ACL 그룹)</text>
  <text x="646" y="226" text-anchor="middle" font-size="10" fill="#334155">• 증분 인덱싱 & Knowledge Store</text>
  <text x="646" y="250" text-anchor="middle" font-size="9.5" font-weight="700" fill="#047857">★ 문서 수준 보안 트리밍(ACL Filter)</text>
  <line x1="770" y1="205" x2="800" y2="205" stroke="#0284c7" stroke-width="2" marker-end="url(#arrowBlue)"/>

  <rect x="804" y="144" width="250" height="122" rx="8" fill="#0f172a"/>
  <text x="929" y="168" text-anchor="middle" font-size="12" font-weight="800" fill="#fbbf24">Hybrid + Semantic L2</text>
  <text x="929" y="190" text-anchor="middle" font-size="10" fill="#e2e8f0">1단계: Keyword(BM25) + Vector</text>
  <text x="929" y="208" text-anchor="middle" font-size="10" fill="#e2e8f0">       RRF(상호 순위 융합) 병합</text>
  <text x="929" y="226" text-anchor="middle" font-size="10" fill="#38bdf8">2단계: Semantic Ranker (L2 재정렬)</text>
  <text x="929" y="250" text-anchor="middle" font-size="9.5" font-weight="700" fill="#34d399">→ 최고 정확도 상위 청크만 LLM 전달</text>

  <!-- Bottom: Query Flow -->
  <rect x="28" y="304" width="1044" height="210" rx="12" fill="#ffffff" stroke="#7c3aed" stroke-width="2" filter="url(#shadow)"/>
  <text x="46" y="330" class="sec-hdr">⚡ 2. 엔터프라이즈 RAG 질의 흐름 (Azure OpenAI On Your Data + Content Safety + ACL)</text>

  <rect x="46" y="348" width="230" height="146" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="60" y="370" font-size="11.5" font-weight="800" fill="#b91c1c">① 입력 보안 & 인증</text>
  <text x="60" y="392" font-size="10.2" fill="#334155">• Entra ID 사용자 토큰 검증</text>
  <text x="60" y="410" font-size="10.2" fill="#334155">• Prompt Shields(직접 탈옥 차단)</text>
  <text x="60" y="428" font-size="10.2" fill="#334155">• 사용자 소속 보안 그룹 ID 추출</text>
  <text x="60" y="454" font-size="10" font-weight="700" fill="#dc2626">→ 인가되지 않은 부서 문서 차단</text>

  <line x1="276" y1="421" x2="306" y2="421" stroke="#475569" stroke-width="2" marker-end="url(#arrow)"/>

  <rect x="310" y="348" width="246" height="146" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="324" y="370" font-size="11.5" font-weight="800" fill="#1d4ed8">② Hybrid + Semantic 검색</text>
  <text x="324" y="392" font-size="10.2" fill="#334155">• Integrated Vectorization으로</text>
  <text x="324" y="410" font-size="10.2" fill="#334155">  질문 자동 임베딩 + BM25 동시 검색</text>
  <text x="324" y="428" font-size="10.2" fill="#334155">• OData `$filter`로 ACL 필터링</text>
  <text x="324" y="454" font-size="10" font-weight="700" fill="#1d4ed8">→ Semantic Ranker L2 최상위 추출</text>

  <line x1="556" y1="421" x2="586" y2="421" stroke="#475569" stroke-width="2" marker-end="url(#arrow)"/>

  <rect x="590" y="348" width="230" height="146" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="604" y="370" font-size="11.5" font-weight="800" fill="#5b21b6">③ Azure OpenAI 생성</text>
  <text x="604" y="392" font-size="10.2" fill="#334155">• 검색 청크 + 시스템 프롬프트 결합</text>
  <text x="604" y="410" font-size="10.2" fill="#334155">• 문서 공격 XPIA Prompt Shield</text>
  <text x="604" y="428" font-size="10.2" fill="#334155">• Private Endpoint 사설 호출</text>
  <text x="604" y="454" font-size="10" font-weight="700" fill="#6d28d9">→ 출처(Citation) 포함 답변 생성</text>

  <line x1="820" y1="421" x2="850" y2="421" stroke="#475569" stroke-width="2" marker-end="url(#arrow)"/>

  <rect x="854" y="348" width="200" height="146" rx="8" fill="#ecfdf5" stroke="#34d399"/>
  <text x="868" y="370" font-size="11.5" font-weight="800" fill="#065f46">④ 출력 검증 & 반환</text>
  <text x="868" y="392" font-size="10.2" fill="#334155">• Groundedness Detection</text>
  <text x="868" y="410" font-size="10.2" fill="#334155">  (환각 여부 실시간 검증)</text>
  <text x="868" y="428" font-size="10.2" fill="#334155">• Protected Material 검사</text>
  <text x="868" y="454" font-size="10" font-weight="700" fill="#059669">→ 안전한 근거 답변 반환</text>
"""
    return wrap_svg(1100, 540, "FIGURE 03 · AZURE OPENAI + AI SEARCH RAG",
                    "Azure OpenAI & Azure AI Search 엔터프라이즈 하이브리드 RAG 아키텍처",
                    "Skillsets · Integrated Vectorization · Hybrid(BM25+Vector) · Semantic Ranker L2 · ACL 보안 트리밍", body)

def svg_04():
    services = [
        ("👁️ Azure AI Vision", "컴퓨터 비전 & OCR",
         "• Image Analysis 4.0: 캡션·태그·객체·스마트 크롭",
         "• Read API (OCR): 인쇄/손글씨 고속 텍스트 추출",
         "• Custom Vision: 소량 이미지로 분류/객체 탐지 학습",
         "• Face API: 식별/인증은 Limited Access 승인 필수!", "#0284c7"),
        ("💬 Azure AI Language", "자연어 처리 (NLP)",
         "• 사전 구축: 감성 분석 · 핵심 구문 · 개체명(NER) · PII",
         "• CLU (Conversational LU): 의도(Intent)·엔티티 대화 모델",
         "• Custom Question Answering: FAQ 지식 베이스 챗봇",
         "• Orchestration Workflow: CLU + CQA 통합 라우팅", "#7c3aed"),
        ("🎙️ Azure AI Speech", "음성 인식 · 합성 · 번역",
         "• Speech-to-Text (STT): 실시간/배치 + 화자 분리",
         "• Text-to-Speech (TTS): 신경망 자연 음성(SSML 제어)",
         "• Custom Neural Voice: 브랜드 전용 음성(Limited Access)",
         "• Speech Translation: 실시간 다국어 음성 동시 통역", "#059669"),
        ("📄 Document Intelligence", "지능형 문서 추출 (구 Form Rec.)",
         "• Prebuilt Models: 영수증·송장·신분증·세금양식 즉시 추출",
         "• Layout Model: 마크다운·표(Table)·선택 마크 구조화",
         "• Custom Template / Neural: 사내 고유 양식 커스텀 학습",
         "• Composed Model: 최대 100개 커스텀 모델 자동 분류", "#d97706"),
    ]
    cards = []
    for i, (t, sub, b1, b2, b3, b4, col) in enumerate(services):
        c = i % 2
        r = i // 2
        x = 28 + c * 528
        y = 104 + r * 206
        cards.append(f"""
  <g filter="url(#shadow)">
    <rect x="{x}" y="{y}" width="516" height="190" rx="12" fill="#ffffff" stroke="{col}" stroke-width="2"/>
    <rect x="{x}" y="{y}" width="516" height="36" rx="12" fill="{col}"/>
    <rect x="{x}" y="{y+26}" width="516" height="10" fill="{col}"/>
    <text x="{x+18}" y="{y+24}" font-size="13" font-weight="800" fill="#ffffff">{t}  —  {sub}</text>
    <text x="{x+18}" y="{y+64}" font-size="10.8" font-weight="600" fill="#1e293b">{b1}</text>
    <text x="{x+18}" y="{y+92}" font-size="10.8" font-weight="600" fill="#1e293b">{b2}</text>
    <text x="{x+18}" y="{y+120}" font-size="10.8" font-weight="600" fill="#1e293b">{b3}</text>
    <text x="{x+18}" y="{y+150}" font-size="10.6" font-weight="700" fill="{col}">{b4}</text>
  </g>""")
    body = f"""
  {''.join(cards)}
  <rect x="28" y="518" width="1044" height="40" rx="8" fill="#0f172a"/>
  <text x="48" y="543" font-size="11" font-weight="700" fill="#38bdf8">🌐 + Azure AI Translator: 실시간 텍스트·문서(서식 유지 Document Translation) 번역 · Custom Translator 도메인 용어집 지원</text>
"""
    return wrap_svg(1100, 580, "FIGURE 04 · AZURE AI SERVICES PORTFOLIO",
                    "Azure AI 핵심 관리형 서비스 포트폴리오 (Vision · Language · Speech · Document Intelligence)",
                    "AI-900 및 AI-103/AI-102 핵심 시나리오 매핑: OCR vs Document Intelligence, CLU vs CQA, Limited Access 정책", body)

def svg_05():
    p6 = [
        ("1. 공정성 (Fairness)", "모든 사용자 집단 동등 대우", "#2563eb"),
        ("2. 신뢰성 & 안전성", "안정적·안전한 동작 검증", "#dc2626"),
        ("3. 개인정보 & 보안", "데이터 프라이버시·보안 준수", "#0f766e"),
        ("4. 포용성 (Inclusiveness)", "장애·언어 장벽 없는 접근성", "#059669"),
        ("5. 투명성 (Transparency)", "AI 작동 방식·한계 명확 공개", "#d97706"),
        ("6. 책임성 (Accountability)", "인간·조직의 최종 거버넌스", "#7c3aed"),
    ]
    p_svg = []
    for i, (t, d, col) in enumerate(p6):
        x = 28 + i * 176
        p_svg.append(f"""
  <rect x="{x}" y="114" width="166" height="84" rx="10" fill="#ffffff" stroke="{col}" stroke-width="2" filter="url(#shadow)"/>
  <rect x="{x}" y="114" width="166" height="28" rx="10" fill="{col}"/>
  <rect x="{x}" y="132" width="166" height="10" fill="{col}"/>
  <text x="{x+83}" y="133" text-anchor="middle" font-size="10.8" font-weight="800" fill="#fff">{t}</text>
  <text x="{x+83}" y="170" text-anchor="middle" font-size="10.2" font-weight="600" fill="#334155">{d}</text>""")

    body = f"""
  <text x="28" y="102" class="sec-hdr">⚖️ 1. Microsoft Responsible AI 6대 핵심 원칙 (AI-900 & AI-103 필수 기본기)</text>
  {''.join(p_svg)}

  <rect x="28" y="218" width="1044" height="302" rx="12" fill="#ffffff" stroke="#dc2626" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="218" width="1044" height="32" rx="12" fill="#dc2626"/>
  <rect x="28" y="240" width="1044" height="10" fill="#dc2626"/>
  <text x="44" y="239" font-size="12.5" font-weight="800" fill="#fff">🛡️ 2. Azure AI Content Safety — 4대 핵심 방어 레이어 (Pay-As-You-Go & PTU 모두 지원)</text>

  <rect x="46" y="266" width="244" height="236" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="60" y="290" font-size="12" font-weight="800" fill="#b91c1c">① 4대 유해 콘텐츠 필터</text>
  <text x="60" y="314" font-size="10.5" fill="#334155">• Hate (혐오)</text>
  <text x="60" y="334" font-size="10.5" fill="#334155">• Sexual (성적)</text>
  <text x="60" y="354" font-size="10.5" fill="#334155">• Violence (폭력)</text>
  <text x="60" y="374" font-size="10.5" fill="#334155">• Self-Harm (자해)</text>
  <rect x="60" y="394" width="216" height="90" rx="6" fill="#ffffff" stroke="#fecaca"/>
  <text x="72" y="416" font-size="10" font-weight="700" fill="#991b1b">심각도 4단계(0, 2, 4, 6):</text>
  <text x="72" y="436" font-size="9.8" fill="#334155">Safe(0) · Low(2) · Med(4) · High(6)</text>
  <text x="72" y="456" font-size="9.8" fill="#475569">텍스트·이미지 멀티모달 지원</text>
  <text x="72" y="474" font-size="9.8" font-weight="700" fill="#dc2626">+ Custom Blocklists(금지어)</text>

  <rect x="304" y="266" width="244" height="236" rx="8" fill="#fff7ed" stroke="#fdba74"/>
  <text x="318" y="290" font-size="12" font-weight="800" fill="#c2410c">② Prompt Shields (핵심!)</text>
  <text x="318" y="316" font-size="10.5" font-weight="700" fill="#9a3412">• User Prompt Attacks (직접):</text>
  <text x="318" y="334" font-size="10" fill="#334155">  탈옥·시스템 프롬프트 덮어쓰기</text>
  <text x="318" y="362" font-size="10.5" font-weight="700" fill="#9a3412">• Document Attacks (간접 XPIA):</text>
  <text x="318" y="380" font-size="10" fill="#334155">  외부 RAG 문서·이메일·웹페이지에</text>
  <text x="318" y="396" font-size="10" fill="#334155">  숨겨진 Cross-Prompt 인젝션 탐지</text>
  <rect x="318" y="418" width="216" height="66" rx="6" fill="#ffffff" stroke="#fed7aa"/>
  <text x="330" y="440" font-size="9.8" font-weight="700" fill="#c2410c">★ 에이전트·RAG 환경의</text>
  <text x="330" y="458" font-size="9.8" fill="#334155">간접 인젝션(XPIA) 방어 필수!</text>

  <rect x="562" y="266" width="244" height="236" rx="8" fill="#ecfdf5" stroke="#6ee7b7"/>
  <text x="576" y="290" font-size="12" font-weight="800" fill="#065f46">③ Groundedness Detection</text>
  <text x="576" y="316" font-size="10.5" fill="#334155">• RAG/요약 응답이 제공된 원본</text>
  <text x="576" y="334" font-size="10.5" fill="#334155">  문서에 근거하는지 실시간 검증</text>
  <text x="576" y="362" font-size="10.5" font-weight="700" fill="#047857">• Detect & Correction 모드:</text>
  <text x="576" y="380" font-size="10" fill="#334155">  근거 없는 문장(Ungrounded)을</text>
  <text x="576" y="396" font-size="10" fill="#334155">  자동 탐지하거나 교정(Correction)</text>
  <rect x="576" y="418" width="216" height="66" rx="6" fill="#ffffff" stroke="#a7f3d0"/>
  <text x="588" y="440" font-size="9.8" font-weight="700" fill="#065f46">★ 금융·의료·법무 RAG 환각</text>
  <text x="588" y="458" font-size="9.8" fill="#334155">차단의 핵심 안전장치</text>

  <rect x="820" y="266" width="234" height="236" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="834" y="290" font-size="12" font-weight="800" fill="#1d4ed8">④ Protected Material</text>
  <text x="834" y="316" font-size="10.5" fill="#334155">• 저작권 보호 텍스트(노래 가사,</text>
  <text x="834" y="334" font-size="10.5" fill="#334155">  기사) 및 오픈소스 코드 무단 복제</text>
  <text x="834" y="352" font-size="10.5" fill="#334155">  출력 자동 탐지·차단</text>
  <rect x="834" y="382" width="206" height="102" rx="6" fill="#ffffff" stroke="#bfdbfe"/>
  <text x="846" y="404" font-size="10" font-weight="800" fill="#1e40af">Microsoft Customer</text>
  <text x="846" y="422" font-size="10" font-weight="800" fill="#1e40af">Copyright Commitment</text>
  <text x="846" y="444" font-size="9.5" fill="#334155">내장 가드레일·콘텐츠 필터 유지 시</text>
  <text x="846" y="462" font-size="9.5" fill="#334155">상업 고객 저작권 소송 면책 지원</text>
"""
    return wrap_svg(1100, 545, "FIGURE 05 · MICROSOFT RESPONSIBLE AI & CONTENT SAFETY",
                    "Microsoft Responsible AI 6대 원칙 & Azure AI Content Safety (Prompt Shields · Groundedness)",
                    "4대 유해 필터, 직접/간접(XPIA) Prompt Shields, 환각 탐지 및 저작권 보호 자료 필터 구조", body)

def svg_06():
    body = """
  <rect x="28" y="102" width="514" height="206" rx="12" fill="#ffffff" stroke="#0284c7" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="102" width="514" height="32" rx="12" fill="#0284c7"/>
  <rect x="28" y="124" width="514" height="10" fill="#0284c7"/>
  <text x="44" y="123" font-size="12" font-weight="800" fill="#fff">🔐 1. 제로트러스트 인증 & 네트워크 격리 (Keyless Architecture)</text>
  <text x="46" y="158" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#0369a1">• Microsoft Entra ID + Managed Identity:</tspan> 정적 API 키 전면 비활성화(DisableLocalAuth)</text>
  <text x="46" y="184" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#0369a1">• Azure Key Vault:</tspan> 레거시 키가 불가피할 때만 HSM 보관 + 자동 로테이션</text>
  <text x="46" y="210" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#0369a1">• Azure Private Link (Private Endpoint):</tspan> VNet 사설 IP 할당, 공용 인터넷 차단</text>
  <text x="46" y="236" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#0369a1">• Customer-Managed Keys (CMK):</tspan> Key Vault 키로 Fine-Tuning·데이터 저장 암호화</text>
  <text x="46" y="264" font-size="10.5" font-weight="700" fill="#059669">★ Azure OpenAI 프라이버시: 고객 프롬프트·완료 응답은 OpenAI 모델 학습에 미사용!</text>
  <text x="46" y="286" font-size="10" fill="#475569">  (남용 모니터링 기본 30일 보관 → 엔터프라이즈 승인 시 Modified Abuse Monitoring 옵트아웃 가능)</text>

  <rect x="558" y="102" width="514" height="206" rx="12" fill="#ffffff" stroke="#7c3aed" stroke-width="2" filter="url(#shadow)"/>
  <rect x="558" y="102" width="514" height="32" rx="12" fill="#7c3aed"/>
  <rect x="558" y="124" width="514" height="10" fill="#7c3aed"/>
  <text x="574" y="123" font-size="12" font-weight="800" fill="#fff">📦 2. Multi-Service vs Single-Service & 엣지 컨테이너 배포</text>
  <text x="576" y="158" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#5b21b6">• Multi-Service Resource:</tspan> 단일 엔드포인트·키·통합 청구서 (Vision+Language+Speech)</text>
  <text x="576" y="184" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#5b21b6">• Single-Service Resource:</tspan> 무료 티어(F0) 사용 또는 서비스별 독립 과금·키 분리 필요 시</text>
  <text x="576" y="214" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#0d9488">• Connected Containers (Docker/AKS):</tspan> 데이터는 온프레미스 처리, 과금 미터링만 Azure 전송</text>
  <text x="576" y="240" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#dc2626">• Disconnected Containers (Air-Gapped):</tspan> 군사·금융 폐쇄망 완전 오프라인 실행 (사전 승인)</text>
  <text x="576" y="274" font-size="10.2" font-weight="700" fill="#6d28d9">★ 데이터 주권·초저지연 요건 시 Azure AI Docker 컨테이너로 온프레미스/엣지 실행!</text>

  <!-- Bottom: Monitoring & FinOps -->
  <rect x="28" y="326" width="1044" height="162" rx="12" fill="#0f172a"/>
  <text x="48" y="354" font-size="12.5" font-weight="800" fill="#fbbf24">📊 3. Azure AI 운영 관측성 · 진단 로깅 · FinOps 비용 통제</text>
  <rect x="48" y="370" width="322" height="98" rx="8" fill="#1e293b" stroke="#334155"/>
  <text x="64" y="394" font-size="11.5" font-weight="800" fill="#38bdf8">Azure Monitor & Diagnostic Settings</text>
  <text x="64" y="416" font-size="10.2" fill="#e2e8f0">• 토큰 사용량·429 스로틀링·지연 메트릭</text>
  <text x="64" y="434" font-size="10.2" fill="#e2e8f0">• Log Analytics / Storage / Event Hubs 전송</text>
  <text x="64" y="452" font-size="10.2" fill="#94a3b8">• 임계치 초과 시 Action Group 자동 경보</text>

  <rect x="388" y="370" width="322" height="98" rx="8" fill="#1e293b" stroke="#334155"/>
  <text x="404" y="394" font-size="11.5" font-weight="800" fill="#34d399">Azure API Management (AI Gateway)</text>
  <text x="404" y="416" font-size="10.2" fill="#e2e8f0">• 부서/앱별 분당 토큰 한도(TPM) 제한</text>
  <text x="404" y="434" font-size="10.2" fill="#e2e8f0">• 멀티 리전 Azure OpenAI 로드 밸런싱</text>
  <text x="404" y="452" font-size="10.2" fill="#94a3b8">• Redis 시맨틱 캐싱 + PTU→PayGo Spillover</text>

  <rect x="728" y="370" width="324" height="98" rx="8" fill="#1e293b" stroke="#334155"/>
  <text x="744" y="394" font-size="11.5" font-weight="800" fill="#f472b6">Microsoft Cost Management</text>
  <text x="744" y="416" font-size="10.2" fill="#e2e8f0">• PTU 예약(1개월/1년)으로 대량 트래픽 절감</text>
  <text x="744" y="434" font-size="10.2" fill="#e2e8f0">• 리소스 태그 기반 부서별 Chargeback</text>
  <text x="744" y="452" font-size="10.2" fill="#94a3b8">• 예산 알림 및 비정상 스파이크 탐지</text>
"""
    return wrap_svg(1100, 515, "FIGURE 06 · ENTERPRISE AZURE AI SECURITY & OPS",
                    "엔터프라이즈 Azure AI 제로트러스트 보안 · 컨테이너 배포 & AI Gateway 운영",
                    "Entra ID Keyless 인증, Private Link, CMK, Connected/Disconnected 컨테이너, APIM AI Gateway", body)

FILES = {
    "01_azure_ai_curriculum_map.svg": svg_01,
    "02_microsoft_foundry_agents.svg": svg_02,
    "03_azure_openai_rag_search.svg": svg_03,
    "04_azure_ai_services_portfolio.svg": svg_04,
    "05_azure_responsible_ai_safety.svg": svg_05,
    "06_azure_ai_enterprise_security.svg": svg_06,
}

def main():
    for fname, fn in FILES.items():
        xml_str = fn()
        ET.fromstring(xml_str)
        assert "&amp;amp;" not in xml_str, f"Double-escaped entity in {fname}"
        path = os.path.join(OUT_DIR, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write(xml_str)
        print(f"OK {fname} ({len(xml_str):,} bytes)")

if __name__ == "__main__":
    main()
