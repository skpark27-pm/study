#!/usr/bin/env python3
"""Build /saa portal, PDF-book export, docs bundle, and 200-question SAA-C03 CBT."""
import json
import os
import random
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDY_ROOT = os.path.dirname(ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from saa_cbt_bank import ALL_DOMAINS

VER = "20261202_1610"

def build_docs_bundle():
    doc_map = {
        "overview": "00_OVERVIEW.md",
        "glossary": "01_GLOSSARY.md",
        "domain1": "02_DOMAIN_1_SECURITY.md",
        "domain2": "03_DOMAIN_2_RESILIENCE.md",
        "domain3": "04_DOMAIN_3_PERFORMANCE.md",
        "domain4": "05_DOMAIN_4_FINOPS.md",
    }
    docs = {}
    for key, fname in doc_map.items():
        path = os.path.join(ROOT, "docs", fname)
        with open(path, "r", encoding="utf-8") as f:
            docs[key] = f.read()
    out_js = os.path.join(ROOT, "portal-docs-data.js")
    with open(out_js, "w", encoding="utf-8") as f:
        f.write("// Auto-generated static markdown bundle for /saa\n")
        f.write("window.PORTAL_DOCS = ")
        json.dump(docs, f, ensure_ascii=False)
        f.write(";\n")
    total_chars = sum(len(v) for v in docs.values())
    print(f"OK portal-docs-data.js ({os.path.getsize(out_js):,} bytes, {total_chars:,} chars across {len(docs)} docs)")

def build_cbt_data():
    q_dir = os.path.join(ROOT, "questions")
    cbt_dir = os.path.join(ROOT, "cbt-app")
    os.makedirs(q_dir, exist_ok=True)
    os.makedirs(cbt_dir, exist_ok=True)

    exam_data = {}
    ans_dist = [0, 0, 0, 0]
    rng = random.Random(20261202)
    letters = ["A", "B", "C", "D"]

    for d_idx, (dkey, dname, items) in enumerate(ALL_DOMAINS, start=1):
        q_list = []
        for idx, (sub_topic, stem, opts, ans_idx, explanation) in enumerate(items, start=1):
            qid = f"SAA-D{d_idx}-{idx:03d}"
            # Shuffle options deterministically so A/B/C/D are evenly distributed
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
                "question_en": f"[{sub_topic}] {stem}",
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
        f.write("// Auto-generated 200-question SAA-C03 scenario CBT bank\n")
        f.write("window.EXAM_DATA = ")
        json.dump(exam_data, f, ensure_ascii=False)
        f.write(";\n")
    print(f"OK cbt-app/questions-data.js ({os.path.getsize(out_js):,} bytes), answer dist A/B/C/D = {ans_dist}")

def build_portal_files():
    cbt_dir = os.path.join(ROOT, "cbt-app")
    os.makedirs(cbt_dir, exist_ok=True)
    # Reuse kcna/portal.css (includes full A4 @media print book styles + lightbox zoom)
    src_css = os.path.join(STUDY_ROOT, "kcna", "portal.css")
    dst_css = os.path.join(ROOT, "portal.css")
    shutil.copyfile(src_css, dst_css)

    # Reuse aigp/cbt-app/style.css
    src_cbt_css = os.path.join(STUDY_ROOT, "aigp", "cbt-app", "style.css")
    dst_cbt_css = os.path.join(ROOT, "cbt-app", "style.css")
    shutil.copyfile(src_cbt_css, dst_cbt_css)

    # Write /saa/index.html
    index_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Cloud Architecture Deep-Dive Portal (AWS SAA-C03)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="portal.css?v={VER}">
  <style>
    :root {{ --k8s-blue: #ea580c; --k8s-blue-hover: #c2410c; --k8s-blue-light: #fff7ed; }}
    .portal-header {{ background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%); border-bottom: 3px solid #ff9900; }}
    .badge-k8s {{ background-color: #ea580c; box-shadow: 0 2px 6px rgba(234, 88, 12, 0.45); }}
    .highlight-cbt {{ background: linear-gradient(135deg, #ea580c 0%, #c2410c 100%); }}
    .search-banner {{ background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%); border-bottom: 3px solid #ff9900; }}
    .nav-tab.active {{ color: #c2410c; border-bottom-color: #ea580c; }}
  </style>
  <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
</head>
<body>
  <div class="portal-header-wrapper">
    <header class="portal-header">
      <div class="header-left">
        <a href="../" class="badge-k8s" style="text-decoration: none;" title="study.askpapa.net 메인 허브로 이동">← STUDY HUB</a>
        <div class="title-group">
          <h1 id="portal-title">Cloud Architecture Deep-Dive (AWS SAA-C03)</h1>
          <span class="portal-subtitle" id="portal-subtitle">AI PM &amp; 아키텍트를 위한 제로트러스트 보안 · 고가용성(DR) · 고성능 AI 인프라 · FinOps 심층 교재 &amp; 200문항 CBT</span>
        </div>
      </div>
      <div class="header-right">
        <div id="server-status-box" class="server-status-box">
          <span class="status-indicator-dot online"></span>
          <span id="server-status-text">Cloudflare CDN 온라인 (200문항)</span>
        </div>
        <button type="button" id="print-textbook-btn" class="btn-print-book" onclick="printFullTextbook()" title="전체 클라우드 아키텍처 교재를 한 권의 PDF로 인쇄/저장합니다">
          <span>🖨️ 전체 교재 PDF</span>
        </button>
        <button class="nav-tab-btn highlight-cbt" data-tab="cbt" onclick="switchTab('cbt')">
          <span>💻 실전 시나리오 CBT</span>
        </button>
      </div>
    </header>

    <nav class="portal-nav" aria-label="클라우드 아키텍처 학습 탭">
      <div class="nav-container">
        <button class="nav-tab active" data-tab="overview" onclick="switchTab('overview')">
          <span class="tab-icon">🧭</span> 학습 개요 &amp; 로드맵
        </button>
        <button class="nav-tab" data-tab="glossary" onclick="switchTab('glossary')">
          <span class="tab-icon">📖</span> 대백과 용어사전
        </button>
        <button class="nav-tab" data-tab="domain1" onclick="switchTab('domain1')">
          <span class="tab-icon">🛡️</span> D1: 보안 아키텍처 (30%)
        </button>
        <button class="nav-tab" data-tab="domain2" onclick="switchTab('domain2')">
          <span class="tab-icon">🔄</span> D2: 복원력 &amp; DR (26%)
        </button>
        <button class="nav-tab" data-tab="domain3" onclick="switchTab('domain3')">
          <span class="tab-icon">⚡</span> D3: 고성능 &amp; AI (24%)
        </button>
        <button class="nav-tab" data-tab="domain4" onclick="switchTab('domain4')">
          <span class="tab-icon">💰</span> D4: 비용 &amp; FinOps (20%)
        </button>
        <button class="nav-tab" data-tab="cbt" onclick="switchTab('cbt')">
          <span class="tab-icon">💻</span> 실전 CBT (200문항)
        </button>
      </div>
    </nav>
  </div>

  <main class="portal-content">
    <section id="tab-overview" class="tab-panel active">
      <div class="content-wrapper">
        <div id="overview-content" class="markdown-body textbook-body"></div>
      </div>
    </section>

    <section id="tab-glossary" class="tab-panel">
      <div class="content-wrapper">
        <div class="search-banner">
          <h2>📖 AWS 클라우드 아키텍처 대백과 용어사전</h2>
          <p>6개 챕터 · 70+ 핵심 서비스·아키텍처 패턴 총정리 · 8종 SVG 삽화 연동</p>
          <div class="search-input-box">
            <label for="glossary-search" class="visually-hidden">AWS 클라우드 아키텍처 용어사전 검색</label>
            <span class="search-icon" aria-hidden="true">🔍</span>
            <input type="text" id="glossary-search" placeholder="키워드 검색 (예: SCP, OAC, KMS, NAT, Gateway Endpoint, Pilot Light, Aurora, Bedrock, Valkey, Spot)...">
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
            <h2 id="cbt-toolbar-title">AWS SAA-C03 &amp; 클라우드 아키텍처 실전 시나리오 CBT</h2>
            <p id="cbt-toolbar-desc">4대 도메인 200문항 무중복 풀 · 65문항 130분 실전 모의고사(72% 합격) · 즉시 해설</p>
          </div>
          <a id="cbt-fullscreen-link" href="./cbt-app/index.html?v={VER}" target="_blank" class="btn-outline">↗ 새 창에서 크게 보기</a>
        </div>
        <iframe id="cbt-iframe" class="cbt-iframe" src="./cbt-app/index.html?v={VER}" title="AWS SAA-C03 CBT Simulator" allow="clipboard-read; clipboard-write"></iframe>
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

    # Write /saa/portal.js
    portal_js = """/**
 * Cloud Architecture Deep-Dive Portal (AWS SAA-C03)
 */
const DOC_KEYS = ['overview', 'glossary', 'domain1', 'domain2', 'domain3', 'domain4'];
const docCache = {};
let activeTab = 'overview';

document.addEventListener('DOMContentLoaded', () => {
  initGlossarySearch();
  initImageLightbox();

  const hash = (window.location.hash || '').replace('#', '').toLowerCase();
  const validTabs = [...DOC_KEYS, 'cbt'];
  switchTab(validTabs.includes(hash) ? hash : 'overview', false);
});

window.switchTab = function(tabId, updateHistory = true) {
  activeTab = tabId;
  document.querySelectorAll('.nav-tab').forEach(t => {
    t.classList.toggle('active', t.getAttribute('data-tab') === tabId);
  });
  document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
  const panel = document.getElementById(`tab-${tabId}`);
  if (panel) panel.classList.add('active');

  if (updateHistory && history.replaceState) {
    history.replaceState(null, '', `#${tabId}`);
  }
  if (tabId !== 'cbt') loadTabDoc(tabId);
  window.scrollTo({ top: 0, behavior: 'smooth' });
};

function renderMarkdown(md) {
  if (window.marked && typeof window.marked.parse === 'function') {
    window.marked.setOptions({ gfm: true, breaks: false });
    return window.marked.parse(md);
  }
  return `<pre>${md}</pre>`;
}

function loadTabDoc(tabId) {
  const el = document.getElementById(`${tabId}-content`);
  if (!el || el.dataset.loadedKey === tabId) return;
  const md = window.PORTAL_DOCS && window.PORTAL_DOCS[tabId];
  if (!md) {
    el.innerHTML = '<p style="color:#dc2626;padding:2rem;text-align:center;">문서를 불러올 수 없습니다.</p>';
    return;
  }
  const html = docCache[tabId] || renderMarkdown(md);
  docCache[tabId] = html;
  el.innerHTML = html;
  el.dataset.loadedKey = tabId;
  enhanceDoc(el, tabId);
}

function enhanceDoc(container, tabId) {
  // Open external links in new tab
  container.querySelectorAll('a[href^="http"]').forEach(a => {
    a.setAttribute('target', '_blank');
    a.setAttribute('rel', 'noopener noreferrer');
  });
  // Lightbox hook on textbook figures
  container.querySelectorAll('figure.textbook-figure img').forEach(img => {
    img.style.cursor = 'zoom-in';
    img.addEventListener('click', () => {
      const cap = img.closest('figure')?.querySelector('figcaption')?.textContent || img.alt || '';
      openLightbox(img.getAttribute('src'), cap);
    });
  });
  if (tabId === 'glossary') {
    updateGlossaryCount(container);
  }
}

function initGlossarySearch() {
  const input = document.getElementById('glossary-search');
  const clearBtn = document.getElementById('glossary-clear-btn');
  if (!input) return;

  const filterGlossary = () => {
    const q = input.value.trim().toLowerCase();
    const container = document.getElementById('glossary-content');
    const status = document.getElementById('glossary-search-status');
    if (!container) return;

    const nodes = Array.from(container.children);
    let currentSection = [];
    const sections = [];
    nodes.forEach(node => {
      if (node.tagName === 'H3') {
        if (currentSection.length) sections.push(currentSection);
        currentSection = [node];
      } else if (node.tagName === 'H2' || node.tagName === 'HR') {
        if (currentSection.length) sections.push(currentSection);
        currentSection = [];
        node.style.display = q ? 'none' : '';
      } else if (currentSection.length) {
        currentSection.push(node);
      }
    });
    if (currentSection.length) sections.push(currentSection);

    let visible = 0;
    sections.forEach(group => {
      const text = group.map(n => n.textContent || '').join(' ').toLowerCase();
      const match = !q || text.includes(q);
      group.forEach(n => { n.style.display = match ? '' : 'none'; });
      if (match) visible++;
    });

    if (status) {
      status.textContent = q
        ? `검색 결과: ${visible} / ${sections.length}개 항목 일치 ("${input.value.trim()}")`
        : `전체 ${sections.length}개 핵심 아키텍처 항목 표시 중`;
    }
  };

  input.addEventListener('input', filterGlossary);
  if (clearBtn) {
    clearBtn.addEventListener('click', () => {
      input.value = '';
      filterGlossary();
      input.focus();
    });
  }
}

function updateGlossaryCount(container) {
  const status = document.getElementById('glossary-search-status');
  const count = container.querySelectorAll('h3').length;
  if (status) status.textContent = `전체 ${count}개 핵심 아키텍처 항목 표시 중`;
}

function initImageLightbox() {
  const overlay = document.getElementById('image-lightbox');
  const closeBtn = document.getElementById('lightbox-close');
  if (!overlay) return;
  const close = () => { overlay.hidden = true; document.body.style.overflow = ''; };
  if (closeBtn) closeBtn.addEventListener('click', close);
  overlay.addEventListener('click', (e) => { if (e.target === overlay) close(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !overlay.hidden) close(); });
}

function openLightbox(src, caption) {
  const overlay = document.getElementById('image-lightbox');
  const img = document.getElementById('lightbox-img');
  const cap = document.getElementById('lightbox-caption');
  if (!overlay || !img) return;
  img.src = src;
  if (cap) cap.textContent = caption;
  overlay.hidden = false;
  document.body.style.overflow = 'hidden';
}

window.printFullTextbook = function() {
  const root = document.getElementById('print-book-root');
  if (!root || !window.PORTAL_DOCS) {
    window.print();
    return;
  }
  const order = ['overview', 'domain1', 'domain2', 'domain3', 'domain4', 'glossary'];
  const cover = `
    <div class="print-cover-page">
      <div class="print-cover-badge">STUDY.ASKPAPA.NET · COMPLETE TEXTBOOK EDITION</div>
      <h1>AWS 클라우드 아키텍처 심층 학습 완전 정복 교재</h1>
      <p class="print-cover-sub">Zero-Trust 보안 · Multi-AZ/DR · 고성능 AI 인프라(Bedrock/Valkey/FSx) · 클라우드 FinOps &amp; AWS SAA-C03</p>
      <div class="print-cover-meta">
        <span>4대 핵심 설계 도메인 + 70+ 대백과 용어사전 + 8종 아키텍처 도해</span>
        <span>발행처: study.askpapa.net/saa</span>
      </div>
    </div>`;

  const chapters = order.map(k => {
    const md = window.PORTAL_DOCS[k] || '';
    return `<article class="print-chapter markdown-body textbook-body">${renderMarkdown(md)}</article>`;
  }).join('');

  root.innerHTML = cover + chapters;
  root.setAttribute('aria-hidden', 'false');
  document.body.classList.add('printing-full-book');

  setTimeout(() => {
    window.print();
    setTimeout(() => {
      document.body.classList.remove('printing-full-book');
      root.setAttribute('aria-hidden', 'true');
      root.innerHTML = '';
    }, 500);
  }, 250);
};
"""
    with open(os.path.join(ROOT, "portal.js"), "w", encoding="utf-8") as f:
        f.write(portal_js)

    # Write /saa/cbt-app/index.html
    cbt_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AWS SAA-C03 &amp; Cloud Architecture CBT Simulator</title>
  <link rel="stylesheet" href="style.css?v={VER}">
  <style>
    :root {{ --k8s-blue: #ea580c; --k8s-blue-hover: #c2410c; --k8s-blue-light: #fff7ed; }}
    .k8s-badge {{ background-color: #ea580c; }}
    .btn-primary {{ background: linear-gradient(135deg, #ea580c 0%, #c2410c 100%); }}
  </style>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
</head>
<body>
  <header class="app-header">
    <div class="logo-area">
      <span class="k8s-badge">AWS SAA-C03 · CLOUD ARCH</span>
      <h1 class="exam-title">Cloud Architecture &amp; SAA-C03 CBT</h1>
      <span class="sub-title">Zero-Trust · HA/DR · GenAI Infra · FinOps Scenario Simulator</span>
    </div>
    <div class="header-controls">
      <div id="timer-box" class="timer-box hidden">
        <span class="timer-icon">⏱️</span>
        <span id="time-display">00:00</span>
      </div>
      <a href="../" target="_top" class="btn btn-secondary" style="text-decoration: none; display: inline-flex; align-items: center; gap: 0.35rem; color: #1e293b; font-weight: 600;">
        <span>🏠</span><span>학습 포털</span>
      </a>
      <button id="mode-toggle-btn" class="btn btn-secondary">
        <span id="mode-icon">💡</span><span id="mode-label">학습 모드</span>
      </button>
    </div>
  </header>

  <div class="main-container">
    <section id="start-screen" class="view-panel active">
      <div class="welcome-card">
        <h2>☁️ 클라우드 아키텍처 &amp; AWS SAA-C03 실전 시나리오 CBT</h2>
        <p class="welcome-desc">
          실무 아키텍트와 AI PM이 마주치는 제로트러스트 보안, Multi-AZ/DR, 고성능 스토리지·AI 인프라(Bedrock/Valkey/FSx), 그리고 FinOps 비용 함정을 200개의 100% 무중복 실전 시나리오로 마스터합니다.
        </p>

        <div class="mode-selection-grid">
          <div class="card selection-card">
            <h3>1. 학습 범위 선택 (200문항 100% 무중복 풀)</h3>
            <div class="select-group">
              <label><input type="radio" name="examSet" value="mock_random" checked> <strong>🎲 종합 실전 랜덤 모의고사</strong>
                <p class="mode-desc">SAA-C03 공식 비중(보안 30% / 복원력 26% / 고성능 24% / FinOps 20%) 균등 추출</p>
              </label>
              <label><input type="radio" name="examSet" value="domain1"> <strong>🛡️ D1: 제로트러스트 보안 아키텍처</strong> (50문항 풀)</label>
              <label><input type="radio" name="examSet" value="domain2"> <strong>🔄 D2: 복원력 · 고가용성(HA) &amp; DR</strong> (50문항 풀)</label>
              <label><input type="radio" name="examSet" value="domain3"> <strong>⚡ D3: 고성능 컴퓨트 · 스토리지 · AI</strong> (50문항 풀)</label>
              <label><input type="radio" name="examSet" value="domain4"> <strong>💰 D4: 비용 최적화 &amp; 클라우드 FinOps</strong> (50문항 풀)</label>
            </div>
          </div>

          <div class="card selection-card">
            <h3>2. 출제 문항 수 &amp; 진행 모드</h3>
            <div class="select-group">
              <label><input type="radio" name="examCount" value="20" checked> <strong>20문항 빠른 집중</strong> (핵심 시나리오 20선 · 40분)</label>
              <label><input type="radio" name="examCount" value="40"> <strong>40문항 심화 점검</strong> (40개 유형 무중복 · 80분)</label>
              <label><input type="radio" name="examCount" value="65"> <strong>65문항 SAA-C03 실전 모의고사</strong> (공식 시험 동일 · 130분 · 72% 합격)</label>
            </div>
            <hr style="margin: 0.9rem 0; border: none; border-top: 1px solid #e2e8f0;">
            <div class="select-group">
              <label><input type="radio" name="examMode" value="study" checked> <strong>💡 학습 모드 (추천)</strong> — 즉시 정답·아키텍처 해설 확인</label>
              <label><input type="radio" name="examMode" value="exam"> <strong>⏱️ 실전 시험 모드</strong> — 타이머 카운트다운, 종료 후 일괄 채점</label>
            </div>
          </div>
        </div>

        <button id="start-btn" class="btn btn-primary btn-lg" style="width:100%; margin-top:1.5rem; padding:1rem; font-size:1.05rem;">
          🚀 시나리오 CBT 시작하기
        </button>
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
            <div class="q-actions">
              <button id="toggle-flag-btn" class="btn btn-sm btn-outline">🚩 검토 표시</button>
            </div>
          </div>

          <div class="question-body">
            <div id="q-text-kr" class="question-text-en" style="font-size:1.06rem; line-height:1.7;"></div>
            <div id="options-list" class="options-list"></div>
          </div>

          <div id="feedback-box" class="feedback-box hidden">
            <div id="feedback-header" class="feedback-header"></div>
            <div id="feedback-concept" class="feedback-concept"></div>
            <div id="feedback-text" class="feedback-text"></div>
          </div>

          <div class="question-footer">
            <button id="prev-btn" class="btn btn-secondary">← 이전 문제</button>
            <div class="footer-center">
              <button id="check-ans-btn" class="btn btn-primary">정답 확인</button>
            </div>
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
            <button id="finish-btn" class="btn btn-danger" style="width:100%; margin-top:1rem;">시험 종료 및 채점</button>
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
            <small id="result-score-detail">0 / 0 정답 (합격 기준 72% · 720/1000점)</small>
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

    # Write /saa/cbt-app/app.js
    cbt_js = """/**
 * AWS SAA-C03 & Cloud Architecture CBT Simulator
 * - Zero duplicate questions (sub_topic round-robin sampling)
 * - Official SAA-C03 weights: D1 30%, D2 26%, D3 24%, D4 20% | Pass 72%
 */
class SaaCBTSimulator {
  constructor() {
    this.questions = [];
    this.currentIndex = 0;
    this.userAnswers = {};
    this.flagged = new Set();
    this.checked = new Set();
    this.mode = 'study';
    this.timerInterval = null;
    this.secondsLeft = 0;
    this.passingPct = 72;

    this.bindDOM();
    this.bindEvents();
  }

  bindDOM() {
    this.startScreen = document.getElementById('start-screen');
    this.examScreen = document.getElementById('exam-screen');
    this.resultScreen = document.getElementById('result-screen');
    this.timerBox = document.getElementById('timer-box');
    this.timeDisplay = document.getElementById('time-display');
    this.modeToggleBtn = document.getElementById('mode-toggle-btn');
    this.modeIcon = document.getElementById('mode-icon');
    this.modeLabel = document.getElementById('mode-label');

    this.qIndexBadge = document.getElementById('q-index-badge');
    this.qDomainBadge = document.getElementById('q-domain-badge');
    this.qSubtopicBadge = document.getElementById('q-subtopic-badge');
    this.qTextKr = document.getElementById('q-text-kr');
    this.optionsList = document.getElementById('options-list');
    this.feedbackBox = document.getElementById('feedback-box');
    this.feedbackHeader = document.getElementById('feedback-header');
    this.feedbackConcept = document.getElementById('feedback-concept');
    this.feedbackText = document.getElementById('feedback-text');
    this.navGrid = document.getElementById('nav-grid');
  }

  bindEvents() {
    document.getElementById('start-btn').addEventListener('click', () => this.startExam());
    document.getElementById('prev-btn').addEventListener('click', () => this.goTo(this.currentIndex - 1));
    document.getElementById('next-btn').addEventListener('click', () => this.goTo(this.currentIndex + 1));
    document.getElementById('check-ans-btn').addEventListener('click', () => this.checkCurrent());
    document.getElementById('finish-btn').addEventListener('click', () => this.finishExam());
    document.getElementById('toggle-flag-btn').addEventListener('click', () => {
      const q = this.questions[this.currentIndex];
      if (!q) return;
      if (this.flagged.has(q.id)) this.flagged.delete(q.id); else this.flagged.add(q.id);
      this.renderNavGrid();
    });
    document.getElementById('review-wrong-btn').addEventListener('click', () => this.startWrongReview());
    document.getElementById('restart-btn').addEventListener('click', () => this.showStart());
    this.modeToggleBtn.addEventListener('click', () => {
      this.mode = this.mode === 'study' ? 'exam' : 'study';
      this.updateModeUI();
      this.renderQuestion();
    });
  }

  shuffle(arr) {
    const a = [...arr];
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  sampleBySubtopic(pool, count) {
    const buckets = new Map();
    this.shuffle(pool).forEach(q => {
      const k = q.sub_topic || q.id;
      if (!buckets.has(k)) buckets.set(k, []);
      buckets.get(k).push(q);
    });
    const keys = this.shuffle(Array.from(buckets.keys()));
    const picked = [];
    let round = 0;
    while (picked.length < count) {
      let added = false;
      for (const k of keys) {
        const list = buckets.get(k);
        if (round < list.length) {
          picked.push(list[round]);
          added = true;
          if (picked.length >= count) break;
        }
      }
      if (!added) break;
      round++;
    }
    return picked;
  }

  startExam() {
    const setVal = document.querySelector('input[name="examSet"]:checked').value;
    const countVal = parseInt(document.querySelector('input[name="examCount"]:checked').value, 10);
    this.mode = document.querySelector('input[name="examMode"]:checked').value;

    const data = window.EXAM_DATA || {};
    let selected = [];
    if (setVal === 'mock_random') {
      const weights = { domain1: 0.30, domain2: 0.26, domain3: 0.24, domain4: 0.20 };
      let remaining = countVal;
      const keys = Object.keys(weights);
      keys.forEach((dk, idx) => {
        const take = idx === keys.length - 1 ? remaining : Math.round(countVal * weights[dk]);
        remaining -= take;
        selected.push(...this.sampleBySubtopic(data[dk] || [], Math.max(0, take)));
      });
      selected = this.shuffle(selected);
    } else {
      const pool = data[setVal] || [];
      selected = this.sampleBySubtopic(pool, Math.min(countVal, pool.length));
    }

    this.questions = selected;
    this.currentIndex = 0;
    this.userAnswers = {};
    this.flagged.clear();
    this.checked.clear();
    this.secondsLeft = this.questions.length * 120; // 2 min per question (65Q = 130 min)

    this.updateModeUI();
    this.showView('exam');
    this.startTimer();
    this.renderQuestion();
    this.renderNavGrid();
  }

  updateModeUI() {
    this.modeIcon.textContent = this.mode === 'study' ? '💡' : '⏱️';
    this.modeLabel.textContent = this.mode === 'study' ? '학습 모드' : '실전 모드';
  }

  showView(name) {
    this.startScreen.classList.toggle('active', name === 'start');
    this.examScreen.classList.toggle('active', name === 'exam');
    this.resultScreen.classList.toggle('active', name === 'result');
    this.timerBox.classList.toggle('hidden', name !== 'exam');
  }

  showStart() {
    clearInterval(this.timerInterval);
    this.showView('start');
  }

  startTimer() {
    clearInterval(this.timerInterval);
    const render = () => {
      const m = Math.floor(this.secondsLeft / 60);
      const s = this.secondsLeft % 60;
      this.timeDisplay.textContent = `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
    };
    render();
    this.timerInterval = setInterval(() => {
      if (this.secondsLeft > 0) {
        this.secondsLeft--;
        render();
      } else {
        clearInterval(this.timerInterval);
        this.finishExam();
      }
    }, 1000);
  }

  renderQuestion() {
    const q = this.questions[this.currentIndex];
    if (!q) return;

    this.qIndexBadge.textContent = `Q${this.currentIndex + 1} / ${this.questions.length}`;
    this.qDomainBadge.textContent = q.domain;
    this.qSubtopicBadge.textContent = q.sub_topic;
    this.qTextKr.textContent = q.question_kr;

    const chosen = this.userAnswers[q.id];
    const showFeedback = this.mode === 'study' && (this.checked.has(q.id) || chosen !== undefined);

    this.optionsList.innerHTML = '';
    q.options.forEach((opt, idx) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'option-btn';
      btn.textContent = opt;
      if (chosen === idx) btn.classList.add('selected');
      if (showFeedback) {
        if (idx === q.answer_index) btn.classList.add('correct');
        else if (chosen === idx) btn.classList.add('wrong');
      }
      btn.addEventListener('click', () => {
        this.userAnswers[q.id] = idx;
        if (this.mode === 'study') this.checked.add(q.id);
        this.renderQuestion();
        this.renderNavGrid();
      });
      this.optionsList.appendChild(btn);
    });

    if (showFeedback) {
      const ok = chosen === q.answer_index;
      this.feedbackBox.classList.remove('hidden', 'correct', 'wrong');
      this.feedbackBox.classList.add(ok ? 'correct' : 'wrong');
      this.feedbackHeader.textContent = ok
        ? `✅ 정답입니다! (${q.answer_letter})`
        : `❌ 오답입니다. 정답은 ${q.answer_letter} 입니다.`;
      this.feedbackConcept.textContent = `핵심 아키텍처 개념: ${q.key_concept}`;
      this.feedbackText.textContent = q.explanation;
    } else {
      this.feedbackBox.classList.add('hidden');
    }

    document.getElementById('prev-btn').disabled = this.currentIndex === 0;
    document.getElementById('next-btn').disabled = this.currentIndex === this.questions.length - 1;
    document.getElementById('check-ans-btn').style.display = this.mode === 'study' ? 'inline-flex' : 'none';
  }

  checkCurrent() {
    const q = this.questions[this.currentIndex];
    if (!q) return;
    this.checked.add(q.id);
    this.renderQuestion();
  }

  goTo(idx) {
    if (idx < 0 || idx >= this.questions.length) return;
    this.currentIndex = idx;
    this.renderQuestion();
    this.renderNavGrid();
  }

  renderNavGrid() {
    this.navGrid.innerHTML = '';
    this.questions.forEach((q, idx) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'nav-item';
      b.textContent = idx + 1;
      if (idx === this.currentIndex) b.classList.add('current');
      if (this.userAnswers[q.id] !== undefined) b.classList.add('answered');
      if (this.flagged.has(q.id)) b.classList.add('flagged');
      b.addEventListener('click', () => this.goTo(idx));
      this.navGrid.appendChild(b);
    });
  }

  finishExam() {
    clearInterval(this.timerInterval);
    let correct = 0;
    const byDomain = {};
    this.questions.forEach(q => {
      if (!byDomain[q.domain]) byDomain[q.domain] = { total: 0, ok: 0 };
      byDomain[q.domain].total++;
      if (this.userAnswers[q.id] === q.answer_index) {
        correct++;
        byDomain[q.domain].ok++;
      }
    });

    const pct = this.questions.length ? Math.round((correct / this.questions.length) * 100) : 0;
    const passed = pct >= this.passingPct;
    const scaled = Math.round(100 + pct * 9);

    const banner = document.getElementById('result-status-banner');
    banner.className = `result-banner ${passed ? 'pass' : 'fail'}`;
    banner.textContent = passed
      ? `🎉 합격 기준 통과! (환산 ${scaled} / 1,000점)`
      : `📘 보완 학습 권장 (환산 ${scaled} / 1,000점 · 합격 기준 720점)`;

    document.getElementById('result-score-pct').textContent = `${pct}%`;
    document.getElementById('result-score-detail').textContent =
      `${correct} / ${this.questions.length} 정답 (SAA-C03 합격 기준 ${this.passingPct}% · 720/1,000점)`;

    const bd = document.getElementById('domain-breakdown');
    bd.innerHTML = '<h3>영역별 성취도 분석</h3>' + Object.entries(byDomain).map(([d, st]) => {
      const dp = Math.round((st.ok / st.total) * 100);
      return `<div class="bd-row"><span>${d}</span><strong>${st.ok} / ${st.total} (${dp}%)</strong></div>`;
    }).join('');

    const wrongCount = this.questions.length - correct;
    const reviewBtn = document.getElementById('review-wrong-btn');
    reviewBtn.style.display = wrongCount > 0 ? 'inline-flex' : 'none';
    reviewBtn.textContent = `🔍 오답 ${wrongCount}문항 다시 풀기`;

    this.showView('result');
  }

  startWrongReview() {
    const wrong = this.questions.filter(q => this.userAnswers[q.id] !== q.answer_index);
    if (!wrong.length) return;
    this.questions = wrong;
    this.currentIndex = 0;
    this.userAnswers = {};
    this.checked.clear();
    this.flagged.clear();
    this.mode = 'study';
    this.updateModeUI();
    this.showView('exam');
    this.renderQuestion();
    this.renderNavGrid();
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.saaCbt = new SaaCBTSimulator();
});
"""
    with open(os.path.join(cbt_dir, "app.js"), "w", encoding="utf-8") as f:
        f.write(cbt_js)

    print("OK portal files (index.html, portal.css, portal.js) and cbt-app files generated")

def main():
    build_docs_bundle()
    build_cbt_data()
    build_portal_files()

if __name__ == "__main__":
    main()
