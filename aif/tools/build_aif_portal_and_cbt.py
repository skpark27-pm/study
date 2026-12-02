#!/usr/bin/env python3
"""Build /aif portal (inline selectable SVGs + PDF book export) and 150-question AIF-C01 CBT."""
import json
import os
import random
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDY_ROOT = os.path.dirname(ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from aif_cbt_bank import ALL_DOMAINS

VER = "20261202_1635"

def build_docs_bundle():
    doc_map = {
        "overview": "00_OVERVIEW.md",
        "glossary": "01_GLOSSARY.md",
        "domain1": "02_DOMAIN_1_AI_ML_FUNDAMENTALS.md",
        "domain2": "03_DOMAIN_2_GENAI_FUNDAMENTALS.md",
        "domain3": "04_DOMAIN_3_FM_APPLICATIONS.md",
        "domain4": "05_DOMAIN_4_RESPONSIBLE_AI.md",
        "domain5": "06_DOMAIN_5_SECURITY_GOVERNANCE.md",
    }
    docs = {}
    for key, fname in doc_map.items():
        with open(os.path.join(ROOT, "docs", fname), "r", encoding="utf-8") as f:
            docs[key] = f.read()
    out_js = os.path.join(ROOT, "portal-docs-data.js")
    with open(out_js, "w", encoding="utf-8") as f:
        f.write("// Auto-generated static markdown bundle for /aif\n")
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
    rng = random.Random(20261203)
    letters = ["A", "B", "C", "D"]

    for d_idx, (dkey, dname, items) in enumerate(ALL_DOMAINS, start=1):
        q_list = []
        for idx, (sub_topic, stem, opts, ans_idx, explanation) in enumerate(items, start=1):
            qid = f"AIF-D{d_idx}-{idx:03d}"
            indexed = list(enumerate(opts))
            rng.shuffle(indexed)
            new_opts = [text for _, text in indexed]
            new_ans = next(i for i, (orig_i, _) in enumerate(indexed) if orig_i == ans_idx)
            ans_dist[new_ans] += 1
            q_list.append({
                "id": qid,
                "domain_key": dkey,
                "domain": dname,
                "sub_topic": sub_topic,
                "question_kr": stem,
                "options": [f"{letters[i]}. {txt}" for i, txt in enumerate(new_opts)],
                "answer_index": new_ans,
                "answer_letter": letters[new_ans],
                "explanation": explanation,
                "key_concept": sub_topic,
            })
        exam_data[dkey] = q_list
        with open(os.path.join(q_dir, f"{dkey}.json"), "w", encoding="utf-8") as f:
            json.dump(q_list, f, ensure_ascii=False, indent=2)

    out_js = os.path.join(cbt_dir, "questions-data.js")
    with open(out_js, "w", encoding="utf-8") as f:
        f.write("// Auto-generated 150-question AWS AIF-C01 scenario CBT bank\n")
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
  <title>Generative AI &amp; ML Deep-Dive Portal (AWS AIF-C01)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="portal.css?v={VER}">
  <style>
    :root {{ --k8s-blue: #7c3aed; --k8s-blue-hover: #6d28d9; --k8s-blue-light: #f5f3ff; }}
    .portal-header {{ background: linear-gradient(135deg, #0f172a 0%, #3b0764 100%); border-bottom: 3px solid #a855f7; }}
    .badge-k8s {{ background-color: #7c3aed; box-shadow: 0 2px 6px rgba(124, 58, 237, 0.45); }}
    .highlight-cbt {{ background: linear-gradient(135deg, #7c3aed 0%, #5b21b6 100%); }}
    .search-banner {{ background: linear-gradient(135deg, #0f172a 0%, #3b0764 100%); border-bottom: 3px solid #a855f7; }}
    .nav-tab.active {{ color: #6d28d9; border-bottom-color: #7c3aed; }}
  </style>
  <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
</head>
<body>
  <div class="portal-header-wrapper">
    <header class="portal-header">
      <div class="header-left">
        <a href="../" class="badge-k8s" style="text-decoration: none;" title="study.askpapa.net 메인 허브로 이동">← STUDY HUB</a>
        <div class="title-group">
          <h1 id="portal-title">Generative AI &amp; ML Deep-Dive (AWS AIF-C01)</h1>
          <span class="portal-subtitle" id="portal-subtitle">생성형 AI 원리 · RAG vs 파인튜닝 · LLM 평가(Evals) · 책임 있는 AI &amp; 보안 심층 교재 + 150문항 CBT</span>
        </div>
      </div>
      <div class="header-right">
        <div id="server-status-box" class="server-status-box">
          <span class="status-indicator-dot online"></span>
          <span id="server-status-text">Cloudflare CDN 온라인 (150문항)</span>
        </div>
        <button type="button" id="print-textbook-btn" class="btn-print-book" onclick="printFullTextbook()" title="전체 생성형 AI 교재를 한 권의 PDF로 인쇄/저장합니다">
          <span>🖨️ 전체 교재 PDF</span>
        </button>
        <button class="nav-tab-btn highlight-cbt" data-tab="cbt" onclick="switchTab('cbt')">
          <span>💻 실전 시나리오 CBT</span>
        </button>
      </div>
    </header>

    <nav class="portal-nav" aria-label="생성형 AI 학습 탭">
      <div class="nav-container">
        <button class="nav-tab active" data-tab="overview" onclick="switchTab('overview')"><span class="tab-icon">🧭</span> 학습 개요 &amp; 로드맵</button>
        <button class="nav-tab" data-tab="glossary" onclick="switchTab('glossary')"><span class="tab-icon">📖</span> 대백과 용어사전</button>
        <button class="nav-tab" data-tab="domain1" onclick="switchTab('domain1')"><span class="tab-icon">🧠</span> D1: AI·ML 기초 (20%)</button>
        <button class="nav-tab" data-tab="domain2" onclick="switchTab('domain2')"><span class="tab-icon">✨</span> D2: 생성형 AI (24%)</button>
        <button class="nav-tab" data-tab="domain3" onclick="switchTab('domain3')"><span class="tab-icon">🚀</span> D3: FM 응용·RAG (28%)</button>
        <button class="nav-tab" data-tab="domain4" onclick="switchTab('domain4')"><span class="tab-icon">⚖️</span> D4: 책임 있는 AI (14%)</button>
        <button class="nav-tab" data-tab="domain5" onclick="switchTab('domain5')"><span class="tab-icon">🛡️</span> D5: 보안·거버넌스 (14%)</button>
        <button class="nav-tab" data-tab="cbt" onclick="switchTab('cbt')"><span class="tab-icon">💻</span> 실전 CBT</button>
      </div>
    </nav>
  </div>

  <main class="portal-content">
    <section id="tab-overview" class="tab-panel active"><div class="content-wrapper"><div id="overview-content" class="markdown-body textbook-body"></div></div></section>
    <section id="tab-glossary" class="tab-panel">
      <div class="content-wrapper">
        <div class="search-banner">
          <h2>📖 생성형 AI · ML &amp; AWS AIF-C01 대백과 용어사전</h2>
          <p>6개 챕터 · 70+ 핵심 개념 &amp; AWS AI 서비스 총정리 · 텍스트 선택 가능 SVG 도해 8종</p>
          <div class="search-input-box">
            <label for="glossary-search" class="visually-hidden">용어사전 검색</label>
            <span class="search-icon" aria-hidden="true">🔍</span>
            <input type="text" id="glossary-search" placeholder="키워드 검색 (예: RAG, LoRA, Temperature, ROUGE, Clarify, Guardrails, Automated Reasoning, A2I, Textract)...">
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
    <section id="tab-domain5" class="tab-panel"><div class="content-wrapper"><div id="domain5-content" class="markdown-body textbook-body"></div></div></section>

    <section id="tab-cbt" class="tab-panel cbt-panel">
      <div class="cbt-wrapper">
        <div class="cbt-toolbar">
          <div class="cbt-toolbar-info">
            <h2 id="cbt-toolbar-title">AWS Certified AI Practitioner (AIF-C01) 실전 시나리오 CBT</h2>
            <p id="cbt-toolbar-desc">5대 도메인 150문항 무중복 풀 · 65문항 90분 공식 모의고사(70% / 700점 합격) · 즉시 해설</p>
          </div>
          <a id="cbt-fullscreen-link" href="./cbt-app/index.html?v={VER}" target="_blank" class="btn-outline">↗ 새 창에서 크게 보기</a>
        </div>
        <iframe id="cbt-iframe" class="cbt-iframe" src="./cbt-app/index.html?v={VER}" title="AWS AIF-C01 CBT Simulator" allow="clipboard-read; clipboard-write"></iframe>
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

    # Adapt saa/portal.js cleanly for 5 domains
    with open(os.path.join(STUDY_ROOT, "saa", "portal.js"), "r", encoding="utf-8") as f:
        pjs = f.read()
    pjs = pjs.replace(
        "const DOC_KEYS = ['overview', 'glossary', 'domain1', 'domain2', 'domain3', 'domain4'];",
        "const DOC_KEYS = ['overview', 'glossary', 'domain1', 'domain2', 'domain3', 'domain4', 'domain5'];"
    ).replace(
        "const order = ['overview', 'domain1', 'domain2', 'domain3', 'domain4', 'glossary'];",
        "const order = ['overview', 'domain1', 'domain2', 'domain3', 'domain4', 'domain5', 'glossary'];"
    ).replace(
        "AWS 클라우드 아키텍처 심층 학습 완전 정복 교재",
        "생성형 AI & ML 심층 학습 완전 정복 교재 (AWS AIF-C01)"
    ).replace(
        "Zero-Trust 보안 · Multi-AZ/DR · 고성능 AI 인프라(Bedrock/Valkey/FSx) · 클라우드 FinOps &amp; AWS SAA-C03",
        "AI/ML 기초 · Transformer 추론 · RAG vs 파인튜닝 · LLM 평가(Evals) · 책임 있는 AI · Guardrails &amp; 보안"
    ).replace(
        "4대 핵심 설계 도메인 + 70+ 대백과 용어사전 + 8종 아키텍처 도해",
        "5대 핵심 도메인 + 70+ 대백과 용어사전 + 8종 인라인 SVG 도해"
    ).replace("study.askpapa.net/saa", "study.askpapa.net/aif")
    with open(os.path.join(ROOT, "portal.js"), "w", encoding="utf-8") as f:
        f.write(pjs)

    # CBT HTML
    cbt_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AWS AIF-C01 Generative AI CBT Simulator</title>
  <link rel="stylesheet" href="style.css?v={VER}">
  <style>
    :root {{ --k8s-blue: #7c3aed; --k8s-blue-hover: #6d28d9; --k8s-blue-light: #f5f3ff; }}
    .k8s-badge {{ background-color: #7c3aed; }}
    .btn-primary {{ background: linear-gradient(135deg, #7c3aed 0%, #5b21b6 100%); }}
  </style>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
</head>
<body>
  <header class="app-header">
    <div class="logo-area">
      <span class="k8s-badge">AWS AIF-C01 · GEN AI</span>
      <h1 class="exam-title">Generative AI &amp; AIF-C01 CBT</h1>
      <span class="sub-title">RAG · Fine-Tuning · Evals · Responsible AI · Guardrails Simulator</span>
    </div>
    <div class="header-controls">
      <div id="timer-box" class="timer-box hidden"><span class="timer-icon">⏱️</span><span id="time-display">00:00</span></div>
      <a href="../" target="_top" class="btn btn-secondary" style="text-decoration:none;display:inline-flex;align-items:center;gap:0.35rem;color:#1e293b;font-weight:600;"><span>🏠</span><span>학습 포털</span></a>
      <button id="mode-toggle-btn" class="btn btn-secondary"><span id="mode-icon">💡</span><span id="mode-label">학습 모드</span></button>
    </div>
  </header>

  <div class="main-container">
    <section id="start-screen" class="view-panel active">
      <div class="welcome-card">
        <h2>🤖 생성형 AI &amp; AWS AIF-C01 실전 시나리오 CBT</h2>
        <p class="welcome-desc">AWS Certified AI Practitioner (AIF-C01 v1.4) 5대 도메인 150개 100% 무중복 실무 시나리오로 RAG, 파인튜닝, LLM 평가, 책임 있는 AI, Guardrails 보안을 완벽히 검증합니다.</p>
        <div class="mode-selection-grid">
          <div class="card selection-card">
            <h3>1. 학습 범위 선택 (150문항 100% 무중복 풀)</h3>
            <div class="select-group">
              <label><input type="radio" name="examSet" value="mock_random" checked> <strong>🎲 종합 실전 랜덤 모의고사</strong>
                <p class="mode-desc">AIF-C01 공식 비중(20 / 24 / 28 / 14 / 14%) 균등 추출</p>
              </label>
              <label><input type="radio" name="examSet" value="domain1"> <strong>🧠 D1: AI &amp; ML 기초</strong> (30문항 풀)</label>
              <label><input type="radio" name="examSet" value="domain2"> <strong>✨ D2: 생성형 AI 기초 &amp; AWS 스택</strong> (30문항 풀)</label>
              <label><input type="radio" name="examSet" value="domain3"> <strong>🚀 D3: FM 응용 · RAG · 파인튜닝 · Evals</strong> (30문항 풀)</label>
              <label><input type="radio" name="examSet" value="domain4"> <strong>⚖️ D4: 책임 있는 AI &amp; Clarify/A2I</strong> (30문항 풀)</label>
              <label><input type="radio" name="examSet" value="domain5"> <strong>🛡️ D5: AI 보안 · Guardrails · 거버넌스</strong> (30문항 풀)</label>
            </div>
          </div>
          <div class="card selection-card">
            <h3>2. 출제 문항 수 &amp; 진행 모드</h3>
            <div class="select-group">
              <label><input type="radio" name="examCount" value="20" checked> <strong>20문항 빠른 집중</strong> (30분)</label>
              <label><input type="radio" name="examCount" value="30"> <strong>30문항 도메인 정복</strong> (45분)</label>
              <label><input type="radio" name="examCount" value="65"> <strong>65문항 AIF-C01 실전 모의고사</strong> (공식 90분 · 700점 합격)</label>
            </div>
            <hr style="margin:0.9rem 0;border:none;border-top:1px solid #e2e8f0;">
            <div class="select-group">
              <label><input type="radio" name="examMode" value="study" checked> <strong>💡 학습 모드 (추천)</strong> — 즉시 정답·해설 확인</label>
              <label><input type="radio" name="examMode" value="exam"> <strong>⏱️ 실전 시험 모드</strong> — 타이머 카운트다운, 종료 후 일괄 채점</label>
            </div>
          </div>
        </div>
        <button id="start-btn" class="btn btn-primary btn-lg" style="width:100%;margin-top:1.5rem;padding:1rem;font-size:1.05rem;">🚀 시나리오 CBT 시작하기</button>
      </div>
    </section>

    <section id="exam-screen" class="view-panel">
      <div class="exam-layout">
        <div class="question-pane">
          <div class="question-header">
            <div class="badges">
              <span id="q-index-badge" class="badge badge-primary">Q1 / 20</span>
              <span id="q-domain-badge" class="badge badge-domain">Domain</span>
              <span id="q-subtopic-badge" class="badge badge-subtopic">Topic</span>
            </div>
            <div class="q-actions"><button id="toggle-flag-btn" class="btn btn-sm btn-outline">🚩 검토 표시</button></div>
          </div>
          <div class="question-body">
            <div id="q-text-kr" class="question-text-en" style="font-size:1.06rem;line-height:1.7;"></div>
            <div id="options-list" class="options-list"></div>
          </div>
          <div id="feedback-box" class="feedback-box hidden">
            <div id="feedback-header" class="feedback-header"></div>
            <div id="feedback-concept" class="feedback-concept"></div>
            <div id="feedback-text" class="feedback-text"></div>
          </div>
          <div class="question-footer">
            <button id="prev-btn" class="btn btn-secondary">← 이전 문제</button>
            <div class="footer-center"><button id="check-ans-btn" class="btn btn-primary">정답 확인</button></div>
            <button id="next-btn" class="btn btn-secondary">다음 문제 →</button>
          </div>
        </div>
        <aside class="sidebar-pane">
          <div class="sidebar-card">
            <h3>문제 탐색기</h3>
            <div id="nav-grid" class="nav-grid"></div>
            <div class="legend">
              <span><i class="dot answered"></i> 풀이 완료</span>
              <span><i class="dot flagged"></i> 검토 표시</span>
              <span><i class="dot current"></i> 현재 문제</span>
            </div>
            <button id="finish-btn" class="btn btn-danger" style="width:100%;margin-top:1rem;">시험 종료 및 채점</button>
          </div>
        </aside>
      </div>
    </section>

    <section id="result-screen" class="view-panel">
      <div class="result-card">
        <div id="result-status-banner" class="result-banner"></div>
        <div class="score-summary">
          <div class="score-big">
            <span id="result-score-pct">0%</span>
            <small id="result-score-detail">0 / 0 정답 (합격 기준 70% · 700/1000점)</small>
          </div>
        </div>
        <div id="domain-breakdown" class="domain-breakdown"></div>
        <div class="result-actions">
          <button id="review-wrong-btn" class="btn btn-primary">🔍 오답만 다시 풀기</button>
          <button id="restart-btn" class="btn btn-secondary">🔄 새 모의고사 시작</button>
        </div>
      </div>
    </section>
  </div>

  <script src="questions-data.js?v={VER}"></script>
  <script src="app.js?v={VER}"></script>
</body>
</html>
"""
    with open(os.path.join(cbt_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(cbt_html)

    # Adapt saa/cbt-app/app.js for 5 domains (20/24/28/14/14%, 70% passing, 90 min for 65Q)
    with open(os.path.join(STUDY_ROOT, "saa", "cbt-app", "app.js"), "r", encoding="utf-8") as f:
        ajs = f.read()
    ajs = ajs.replace("this.passingPct = 72;", "this.passingPct = 70;") \
             .replace("{ domain1: 0.30, domain2: 0.26, domain3: 0.24, domain4: 0.20 }",
                      "{ domain1: 0.20, domain2: 0.24, domain3: 0.28, domain4: 0.14, domain5: 0.14 }") \
             .replace("this.secondsLeft = this.questions.length * 120;", "this.secondsLeft = Math.round(this.questions.length * 83);") \
             .replace("720점", "700점") \
             .replace("SAA-C03 합격 기준 ${this.passingPct}% · 720/1,000점", "AIF-C01 합격 기준 ${this.passingPct}% · 700/1,000점")
    with open(os.path.join(cbt_dir, "app.js"), "w", encoding="utf-8") as f:
        f.write(ajs)
    print("OK /aif portal & CBT app generated")

if __name__ == "__main__":
    build_docs_bundle()
    build_cbt_data()
    build_portal_files()
