#!/usr/bin/env python3
"""Build /gcp-pca portal (inline selectable SVGs + PDF book export) and 100-question PCA CBT."""
import json
import os
import random
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDY_ROOT = os.path.dirname(ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gcp_cbt_bank import ALL_DOMAINS

VER = "20261202_1655"

def build_docs_bundle():
    doc_map = {
        "overview": "00_OVERVIEW.md",
        "glossary": "01_GLOSSARY.md",
        "domain1": "02_DOMAIN_1_ARCH_NETWORK.md",
        "domain2": "03_DOMAIN_2_COMPUTE_DATA.md",
        "domain3": "04_DOMAIN_3_SECURITY_OPS.md",
        "domain4": "05_DOMAIN_4_VERTEX_AI_CASES.md",
    }
    docs = {}
    for key, fname in doc_map.items():
        with open(os.path.join(ROOT, "docs", fname), "r", encoding="utf-8") as f:
            docs[key] = f.read()
    out_js = os.path.join(ROOT, "portal-docs-data.js")
    with open(out_js, "w", encoding="utf-8") as f:
        f.write("// Auto-generated static markdown bundle for /gcp-pca\n")
        f.write("window.PORTAL_DOCS = ")
        json.dump(docs, f, ensure_ascii=False)
        f.write(";\n")
    print(f"OK portal-docs-data.js ({os.path.getsize(out_js):,} bytes, {len(docs)} docs)")

def build_cbt_data():
    q_dir = os.path.join(ROOT, "questions")
    cbt_dir = os.path.join(ROOT, "cbt-app")
    os.makedirs(q_dir, exist_ok=True)
    os.makedirs(cbt_dir, exist_ok=True)

    exam_data = {}
    ans_dist = [0, 0, 0, 0]
    rng = random.Random(20261205)
    letters = ["A", "B", "C", "D"]

    for d_idx, (dkey, dname, items) in enumerate(ALL_DOMAINS, start=1):
        q_list = []
        for idx, (sub_topic, stem, opts, ans_idx, explanation) in enumerate(items, start=1):
            qid = f"GCP-D{d_idx}-{idx:03d}"
            indexed = list(enumerate(opts))
            rng.shuffle(indexed)
            new_opts = [text for _, text in indexed]
            new_ans = next(i for i, (orig_i, _) in enumerate(indexed) if orig_i == ans_idx)
            ans_dist[new_ans] += 1
            q_list.append({
                "id": qid, "domain_key": dkey, "domain": dname, "sub_topic": sub_topic,
                "question_kr": stem,
                "options": [f"{letters[i]}. {txt}" for i, txt in enumerate(new_opts)],
                "answer_index": new_ans, "answer_letter": letters[new_ans],
                "explanation": explanation, "key_concept": sub_topic,
            })
        exam_data[dkey] = q_list
        with open(os.path.join(q_dir, f"{dkey}.json"), "w", encoding="utf-8") as f:
            json.dump(q_list, f, ensure_ascii=False, indent=2)

    out_js = os.path.join(cbt_dir, "questions-data.js")
    with open(out_js, "w", encoding="utf-8") as f:
        f.write("// Auto-generated 100-question Google Cloud PCA scenario CBT bank\n")
        f.write("window.EXAM_DATA = ")
        json.dump(exam_data, f, ensure_ascii=False)
        f.write(";\n")
    print(f"OK cbt-app/questions-data.js ({os.path.getsize(out_js):,} bytes), answer dist A/B/C/D = {ans_dist}")

def build_portal_files():
    cbt_dir = os.path.join(ROOT, "cbt-app")
    os.makedirs(cbt_dir, exist_ok=True)
    shutil.copyfile(os.path.join(STUDY_ROOT, "saa", "portal.css"), os.path.join(ROOT, "portal.css"))
    shutil.copyfile(os.path.join(STUDY_ROOT, "saa", "cbt-app", "style.css"), os.path.join(cbt_dir, "style.css"))

    index_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Google Cloud Architecture Deep-Dive Portal (GCP PCA)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="portal.css?v={VER}">
  <style>
    :root {{ --k8s-blue: #059669; --k8s-blue-hover: #047857; --k8s-blue-light: #ecfdf5; }}
    .portal-header {{ background: linear-gradient(135deg, #0f172a 0%, #065f46 100%); border-bottom: 3px solid #34d399; }}
    .badge-k8s {{ background-color: #059669; box-shadow: 0 2px 6px rgba(5, 150, 105, 0.45); }}
    .highlight-cbt {{ background: linear-gradient(135deg, #059669 0%, #047857 100%); }}
    .search-banner {{ background: linear-gradient(135deg, #0f172a 0%, #065f46 100%); border-bottom: 3px solid #34d399; }}
    .nav-tab.active {{ color: #047857; border-bottom-color: #059669; }}
  </style>
  <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
</head>
<body>
  <div class="portal-header-wrapper">
    <header class="portal-header">
      <div class="header-left">
        <a href="../" class="badge-k8s" style="text-decoration: none;" title="study.askpapa.net 메인 허브로 이동">← STUDY HUB</a>
        <div class="title-group">
          <h1 id="portal-title">Google Cloud Architecture Deep-Dive (GCP PCA)</h1>
          <span class="portal-subtitle" id="portal-subtitle">글로벌 VPC · Cloud Spanner · BigQuery ML · Vertex AI · 2026 공식 사례 4종 심층 교재 &amp; 100문항 CBT</span>
        </div>
      </div>
      <div class="header-right">
        <div id="server-status-box" class="server-status-box"><span class="status-indicator-dot online"></span><span id="server-status-text">Cloudflare CDN 온라인 (100문항)</span></div>
        <button type="button" id="print-textbook-btn" class="btn-print-book" onclick="printFullTextbook()"><span>🖨️ 전체 교재 PDF</span></button>
        <button class="nav-tab-btn highlight-cbt" data-tab="cbt" onclick="switchTab('cbt')"><span>💻 실전 시나리오 CBT</span></button>
      </div>
    </header>
    <nav class="portal-nav" aria-label="GCP PCA 학습 탭">
      <div class="nav-container">
        <button class="nav-tab active" data-tab="overview" onclick="switchTab('overview')"><span class="tab-icon">🧭</span> 학습 개요 &amp; 매핑</button>
        <button class="nav-tab" data-tab="glossary" onclick="switchTab('glossary')"><span class="tab-icon">📖</span> 대백과 용어사전</button>
        <button class="nav-tab" data-tab="domain1" onclick="switchTab('domain1')"><span class="tab-icon">🌐</span> D1: 글로벌 VPC·하이브리드</button>
        <button class="nav-tab" data-tab="domain2" onclick="switchTab('domain2')"><span class="tab-icon">⚡</span> D2: 컴퓨트·DB·스토리지</button>
        <button class="nav-tab" data-tab="domain3" onclick="switchTab('domain3')"><span class="tab-icon">🛡️</span> D3: 보안·SRE·FinOps</button>
        <button class="nav-tab" data-tab="domain4" onclick="switchTab('domain4')"><span class="tab-icon">🧠</span> D4: Vertex AI·사례 4종</button>
        <button class="nav-tab" data-tab="cbt" onclick="switchTab('cbt')"><span class="tab-icon">💻</span> 실전 CBT (100문항)</button>
      </div>
    </nav>
  </div>

  <main class="portal-content">
    <section id="tab-overview" class="tab-panel active"><div class="content-wrapper"><div id="overview-content" class="markdown-body textbook-body"></div></div></section>
    <section id="tab-glossary" class="tab-panel">
      <div class="content-wrapper">
        <div class="search-banner">
          <h2>📖 Google Cloud 아키텍처 대백과 용어사전 (GCP PCA)</h2>
          <p>Global VPC · VPC-SC · Spanner · AlloyDB · Bigtable · BigQuery · Vertex AI 50+ 핵심 개념 · 인라인 SVG 6종</p>
          <div class="search-input-box">
            <label for="glossary-search" class="visually-hidden">용어사전 검색</label>
            <span class="search-icon" aria-hidden="true">🔍</span>
            <input type="text" id="glossary-search" placeholder="키워드 검색 (예: Spanner, AlloyDB, Bigtable, Shared VPC, VPC-SC, Cloud Run, Vertex AI, Dataflow, CUD)...">
            <button type="button" id="glossary-clear-btn" class="clear-btn" aria-label="검색어 지우기">✕</button>
          </div>
          <div id="glossary-search-status" class="search-status-bar" aria-live="polite"></div>
        </div>
        <div id="glossary-content" class="markdown-body textbook-body"></div>
      </div>
    </section>
    <section id="tab-domain1" class="tab-panel"><div class="content-wrapper"><div id="domain1-content" class="markdown-body textbook-body"></div></div></section>
    <section id="tab-domain2" class="tab-panel"><div class="content-wrapper"><div id="domain2-content" class="markdown-body textbook-body"></div></div></section>
    <section id="tab-domain3" class="tab-panel"><div class="content-wrapper"><div id="domain3-content" class="markdown-body textbook-body"></div></div></section>
    <section id="tab-domain4" class="tab-panel"><div class="content-wrapper"><div id="domain4-content" class="markdown-body textbook-body"></div></div></section>
    <section id="tab-cbt" class="tab-panel cbt-panel">
      <div class="cbt-wrapper">
        <div class="cbt-toolbar">
          <div class="cbt-toolbar-info">
            <h2 id="cbt-toolbar-title">Google Cloud Professional Cloud Architect (PCA) 실전 CBT</h2>
            <p id="cbt-toolbar-desc">4대 영역 100문항 무중복 풀 · 50문항 120분 공식 모의고사 · 2026 사례 연구 4종 반영</p>
          </div>
          <a id="cbt-fullscreen-link" href="./cbt-app/index.html?v={VER}" target="_blank" class="btn-outline">↗ 새 창에서 크게 보기</a>
        </div>
        <iframe id="cbt-iframe" class="cbt-iframe" src="./cbt-app/index.html?v={VER}" title="Google Cloud PCA CBT Simulator" allow="clipboard-read; clipboard-write"></iframe>
      </div>
    </section>
  </main>

  <div id="print-book-root" class="print-book-root" aria-hidden="true"></div>
  <div id="image-lightbox" class="lightbox-overlay" role="dialog" aria-modal="true" aria-label="아키텍처 도해 확대 보기" hidden>
    <div class="lightbox-dialog">
      <button type="button" id="lightbox-close" class="lightbox-close" aria-label="닫기">✕</button>
      <img id="lightbox-img" src="" alt="확대된 아키텍처 도해" />
      <p id="lightbox-caption" class="lightbox-caption"></p>
    </div>
  </div>
  <script src="portal-docs-data.js?v={VER}"></script>
  <script src="portal.js?v={VER}"></script>
</body>
</html>
"""
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_html)

    with open(os.path.join(STUDY_ROOT, "saa", "portal.js"), "r", encoding="utf-8") as f:
        pjs = f.read()
    pjs = pjs.replace(
        "AWS 클라우드 아키텍처 심층 학습 완전 정복 교재",
        "Google Cloud 아키텍처 심층 학습 완전 정복 교재 (GCP PCA)"
    ).replace(
        "Zero-Trust 보안 · Multi-AZ/DR · 고성능 AI 인프라(Bedrock/Valkey/FSx) · 클라우드 FinOps &amp; AWS SAA-C03",
        "Global VPC · Cloud Spanner · BigQuery ML · Vertex AI · VPC-SC · 2026 공식 사례 4종"
    ).replace(
        "4대 핵심 설계 도메인 + 70+ 대백과 용어사전 + 8종 아키텍처 도해",
        "4대 핵심 설계 도메인 + 50+ 대백과 용어사전 + 6종 인라인 SVG 도해"
    ).replace("study.askpapa.net/saa", "study.askpapa.net/gcp-pca")
    with open(os.path.join(ROOT, "portal.js"), "w", encoding="utf-8") as f:
        f.write(pjs)

    with open(os.path.join(STUDY_ROOT, "azure-ai", "cbt-app", "index.html"), "r", encoding="utf-8") as f:
        chtml = f.read()
    chtml = chtml.replace("Microsoft Azure AI (AI-900 &amp; AI-103/102) CBT Simulator", "Google Cloud PCA CBT Simulator") \
                 .replace("#0284c7", "#059669").replace("#0369a1", "#047857").replace("#f0f9ff", "#ecfdf5") \
                 .replace("AZURE AI · AI-900 / AI-103", "GOOGLE CLOUD · PCA") \
                 .replace("Microsoft Azure AI CBT", "Google Cloud PCA CBT") \
                 .replace("Microsoft Foundry · Azure OpenAI · AI Search RAG · Content Safety", "Global VPC · Spanner · BigQuery · Vertex AI · 2026 Case Studies") \
                 .replace("🔷 Microsoft Azure AI (`AI-900` &amp; `AI-103` / `AI-102`) 실전 시나리오 CBT", "🟢 Google Cloud Professional Cloud Architect (PCA) 실전 시나리오 CBT") \
                 .replace("2026년 최신 Microsoft Foundry, Azure OpenAI(PTU/Responses API), Foundry Agent(MCP), Azure AI Search Hybrid+Semantic RAG, Content Safety(Prompt Shields XPIA)까지 120개 무중복 실전 시나리오로 마스터합니다.",
                          "Global VPC, Cloud Spanner(99.999%), BigQuery ML, Vertex AI(Gemini/TPU), VPC-SC 및 2026 최신 공식 사례 연구 4종(Altostrat·Cymbal·EHR·KnightMotives)을 100개 무중복 시나리오로 마스터합니다.") \
                 .replace("120문항 100% 무중복 풀", "100문항 100% 무중복 풀") \
                 .replace("AI-103 최신 비중(계획·보안 28% / GenAI·에이전트 32% / 비전·NLP 22% / RAG·안전 18%) 균등 추출", "PCA 4대 핵심 영역 균등(25%씩) 추출") \
                 .replace("🔐 D1: 계획 · Foundry 보안 · 운영</strong> (30문항 풀)", "🌐 D1: 리소스 계층 · 글로벌 VPC &amp; 하이브리드</strong> (25문항 풀)") \
                 .replace("🤖 D2: 생성형 AI &amp; Foundry Agent</strong> (30문항 풀)", "⚡ D2: 컴퓨트 · DB(Spanner/Bigtable) &amp; 스토리지</strong> (25문항 풀)") \
                 .replace("👁️ D3: 비전 · NLP · 음성 · 번역</strong> (30문항 풀)", "🛡️ D3: 보안(VPC-SC) · SRE 관측성 &amp; FinOps</strong> (25문항 풀)") \
                 .replace("🔍 D4: AI Search RAG · 문서 · Content Safety</strong> (30문항 풀)", "🧠 D4: Vertex AI · 데이터 &amp; 2026 사례 4종</strong> (25문항 풀)") \
                 .replace("30문항 도메인 정복</strong> (60분)", "25문항 도메인 정복</strong> (50분)") \
                 .replace('value="30"', 'value="25"') \
                 .replace("50문항 AI-103 실전 모의고사</strong> (100분 · 700점 합격)", "50문항 PCA 실전 모의고사</strong> (120분 · 70% 통과)") \
                 .replace("20261202_1645", VER)
    with open(os.path.join(cbt_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(chtml)

    with open(os.path.join(STUDY_ROOT, "azure-ai", "cbt-app", "app.js"), "r", encoding="utf-8") as f:
        ajs = f.read()
    ajs = ajs.replace("{ domain1: 0.28, domain2: 0.32, domain3: 0.22, domain4: 0.18 }",
                      "{ domain1: 0.25, domain2: 0.25, domain3: 0.25, domain4: 0.25 }") \
             .replace("Azure AI 합격 기준", "GCP PCA 기준")
    with open(os.path.join(cbt_dir, "app.js"), "w", encoding="utf-8") as f:
        f.write(ajs)
    print("OK /gcp-pca portal & CBT app generated")

if __name__ == "__main__":
    build_docs_bundle()
    build_cbt_data()
    build_portal_files()
