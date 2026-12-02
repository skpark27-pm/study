#!/usr/bin/env python3
"""
Reusable Portal, Inline-Selectable SVG, Textbook, and 2,000-Q Psychometric CBT Factory
for study.askpapa.net.
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psychometric_cbt_engine import generate_2000_questions, save_track_cbt

REPO = "/Users/sungkyu/Study/study"
TEMPLATE_TRACK = os.path.join(REPO, "sap")


def esc(s):
    return html.escape(str(s), quote=True)


def make_architecture_svg(title, subtitle, accent, accent_light, columns):
    """
    Generate a crisp 960x460 text-selectable SVG diagram with 3 or 4 columns of nodes.
    columns: list of (col_title, col_badge, [(node_title, node_desc), ...])
    """
    n = len(columns)
    assert n in (3, 4), "columns must be 3 or 4"
    w, h = 960, 460
    pad = 24
    gap = 16
    col_w = (w - pad * 2 - gap * (n - 1)) / n

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}">',
        "  <defs>",
        f'    <linearGradient id="hdr" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#0f172a"/><stop offset="100%" stop-color="{accent}"/></linearGradient>',
        "  </defs>",
        f'  <rect x="0" y="0" width="{w}" height="{h}" rx="14" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.5"/>',
        f'  <rect x="0" y="0" width="{w}" height="74" rx="14" fill="url(#hdr)"/>',
        f'  <rect x="0" y="54" width="{w}" height="20" fill="url(#hdr)"/>',
        f'  <text x="28" y="34" font-family="Inter, Noto Sans KR, sans-serif" font-size="20" font-weight="800" fill="#ffffff">{esc(title)}</text>',
        f'  <text x="28" y="58" font-family="Inter, Noto Sans KR, sans-serif" font-size="12.5" font-weight="500" fill="#cbd5e1">{esc(subtitle)}</text>',
    ]

    for idx, (ctitle, cbadge, nodes) in enumerate(columns):
        x = pad + idx * (col_w + gap)
        y = 92
        ch = h - y - 22
        parts.append(f'  <rect x="{x:.1f}" y="{y}" width="{col_w:.1f}" height="{ch}" rx="12" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.2"/>')
        parts.append(f'  <rect x="{x:.1f}" y="{y}" width="{col_w:.1f}" height="42" rx="12" fill="{accent_light}"/>')
        parts.append(f'  <rect x="{x:.1f}" y="{y+30}" width="{col_w:.1f}" height="12" fill="{accent_light}"/>')
        parts.append(f'  <text x="{x+14:.1f}" y="{y+20}" font-family="Inter, Noto Sans KR, sans-serif" font-size="10.5" font-weight="800" fill="{accent}">{esc(cbadge)}</text>')
        parts.append(f'  <text x="{x+14:.1f}" y="{y+36}" font-family="Inter, Noto Sans KR, sans-serif" font-size="13.5" font-weight="800" fill="#0f172a">{esc(ctitle)}</text>')

        ny = y + 54
        nh = (ch - 66 - (len(nodes) - 1) * 10) / max(len(nodes), 1)
        for ntitle, ndesc in nodes:
            parts.append(f'  <rect x="{x+12:.1f}" y="{ny:.1f}" width="{col_w-24:.1f}" height="{nh:.1f}" rx="8" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1"/>')
            parts.append(f'  <rect x="{x+12:.1f}" y="{ny:.1f}" width="4" height="{nh:.1f}" rx="2" fill="{accent}"/>')
            parts.append(f'  <text x="{x+24:.1f}" y="{ny+22:.1f}" font-family="Inter, Noto Sans KR, sans-serif" font-size="12.5" font-weight="700" fill="#0f172a">{esc(ntitle)}</text>')
            parts.append(f'  <text x="{x+24:.1f}" y="{ny+41:.1f}" font-family="Inter, Noto Sans KR, sans-serif" font-size="11" font-weight="500" fill="#475569">{esc(ndesc)}</text>')
            ny += nh + 10

        if idx < n - 1:
            ax = x + col_w + 3
            ay = y + ch / 2
            parts.append(f'  <text x="{ax:.1f}" y="{ay:.1f}" font-family="Inter, sans-serif" font-size="16" font-weight="800" fill="{accent}">→</text>')

    parts.append("</svg>")
    xml_str = "\n".join(parts)
    assert "&amp;amp;" not in xml_str, "Double-escaped entity detected in SVG!"
    return xml_str


def build_complete_track(cfg, ver="20261202_1900"):
    """
    cfg dict keys:
      slug, prefix, title, short_title, subtitle, badge_text,
      accent, accent_dark, accent_light, grad_end,
      passing_pct, passing_label, official_count, official_min,
      domains: list of (dkey, tab_icon, tab_label, weight_pct, weight_count, domain_name, clusters)
      svgs: list of (filename, title, subtitle, columns)
      overview_md: str
      domain_mds: dict {dkey: md_str}
      glossary_md: str
      glossary_placeholder: str
      seed: int
    """
    slug = cfg["slug"]
    track_root = os.path.join(REPO, slug)
    img_dir = os.path.join(track_root, "images")
    content_dir = os.path.join(track_root, "content")
    cbt_dir = os.path.join(track_root, "cbt-app")
    os.makedirs(img_dir, exist_ok=True)
    os.makedirs(content_dir, exist_ok=True)
    os.makedirs(cbt_dir, exist_ok=True)

    # 1. Copy shared portal.css, portal.js, cbt-app/style.css from /sap
    shutil.copy2(os.path.join(TEMPLATE_TRACK, "portal.css"), os.path.join(track_root, "portal.css"))
    shutil.copy2(os.path.join(TEMPLATE_TRACK, "portal.js"), os.path.join(track_root, "portal.js"))
    shutil.copy2(os.path.join(TEMPLATE_TRACK, "cbt-app", "style.css"), os.path.join(cbt_dir, "style.css"))

    # Adapt cbt-app/app.js with track-specific weights & passingPct
    app_js = open(os.path.join(TEMPLATE_TRACK, "cbt-app", "app.js"), encoding="utf-8").read()
    weights_obj = ", ".join(f"{d[0]}: {d[3]/100:.2f}" for d in cfg["domains"])
    app_js = re.sub(r"this\.passingPct\s*=\s*\d+;", f"this.passingPct = {cfg['passing_pct']};", app_js)
    app_js = re.sub(r"const weights\s*=\s*\{[^}]+\};", f"const weights = {{ {weights_obj} }};", app_js)
    with open(os.path.join(cbt_dir, "app.js"), "w", encoding="utf-8") as f:
        f.write(app_js)

    # 2. Generate inline-selectable SVGs
    for fname, stitle, ssub, cols in cfg["svgs"]:
        svg_xml = make_architecture_svg(stitle, ssub, cfg["accent"], cfg["accent_light"], cols)
        with open(os.path.join(img_dir, fname), "w", encoding="utf-8") as f:
            f.write(svg_xml)

    # 3. Write markdown docs & portal-docs-data.js
    docs_map = {
        "overview": cfg["overview_md"],
        "glossary": cfg["glossary_md"],
    }
    for dkey, md_text in cfg["domain_mds"].items():
        docs_map[dkey] = md_text

    for k, md_text in docs_map.items():
        with open(os.path.join(content_dir, f"{k}.md"), "w", encoding="utf-8") as f:
            f.write(md_text)

    with open(os.path.join(track_root, "portal-docs-data.js"), "w", encoding="utf-8") as f:
        f.write(f"// Auto-generated textbook docs for {cfg['title']}\n")
        f.write("window.PORTAL_DOCS = ")
        json.dump(docs_map, f, ensure_ascii=False)
        f.write(";\n")

    # 4. Generate portal index.html
    nav_tabs = [
        '<button class="nav-tab active" data-tab="overview" onclick="switchTab(\'overview\')"><span class="tab-icon">🧭</span> 학습 개요 &amp; 로드맵</button>',
        '<button class="nav-tab" data-tab="glossary" onclick="switchTab(\'glossary\')"><span class="tab-icon">📖</span> 대백과 용어사전</button>',
    ]
    domain_panels = []
    for dkey, icon, tlabel, wpct, _, _, _ in cfg["domains"]:
        nav_tabs.append(
            f'<button class="nav-tab" data-tab="{dkey}" onclick="switchTab(\'{dkey}\')"><span class="tab-icon">{icon}</span> {esc(tlabel)} ({wpct}%)</button>'
        )
        domain_panels.append(
            f'    <section id="tab-{dkey}" class="tab-panel"><div class="content-wrapper"><div id="{dkey}-content" class="markdown-body textbook-body"></div></div></section>'
        )
    nav_tabs.append('<button class="nav-tab" data-tab="cbt" onclick="switchTab(\'cbt\')"><span class="tab-icon">💻</span> 실전 CBT (2,000문항)</button>')

    portal_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(cfg['title'])} | Askpapa Study Hub</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="portal.css?v={ver}">
  <style>
    :root {{ --k8s-blue: {cfg['accent']}; --k8s-blue-hover: {cfg['accent_dark']}; --k8s-blue-light: {cfg['accent_light']}; }}
    .portal-header {{ background: linear-gradient(135deg, #0f172a 0%, {cfg['grad_end']} 100%); border-bottom: 3px solid {cfg['accent']}; }}
    .badge-k8s {{ background-color: {cfg['accent']}; box-shadow: 0 2px 6px rgba(15, 23, 42, 0.35); }}
    .highlight-cbt {{ background: linear-gradient(135deg, {cfg['accent']} 0%, {cfg['accent_dark']} 100%); }}
    .search-banner {{ background: linear-gradient(135deg, #0f172a 0%, {cfg['grad_end']} 100%); border-bottom: 3px solid {cfg['accent']}; }}
    .nav-tab.active {{ color: {cfg['accent_dark']}; border-bottom-color: {cfg['accent']}; }}
  </style>
  <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
</head>
<body>
  <div class="portal-header-wrapper">
    <header class="portal-header">
      <div class="header-left">
        <a href="../" class="badge-k8s" style="text-decoration: none;" title="study.askpapa.net 메인 허브로 이동">← STUDY HUB</a>
        <div class="title-group">
          <h1 id="portal-title">{esc(cfg['title'])}</h1>
          <span class="portal-subtitle" id="portal-subtitle">{esc(cfg['subtitle'])}</span>
        </div>
      </div>
      <div class="header-right">
        <div id="server-status-box" class="server-status-box"><span class="status-indicator-dot online"></span><span id="server-status-text">Cloudflare CDN 온라인 (2,000문항)</span></div>
        <button type="button" id="print-textbook-btn" class="btn-print-book" onclick="printFullTextbook()"><span>🖨️ 전체 교재 PDF</span></button>
        <button class="nav-tab-btn highlight-cbt" data-tab="cbt" onclick="switchTab('cbt')"><span>💻 실전 시나리오 CBT</span></button>
      </div>
    </header>
    <nav class="portal-nav" aria-label="{esc(cfg['short_title'])} 학습 탭">
      <div class="nav-container">
        {'\n        '.join(nav_tabs)}
      </div>
    </nav>
  </div>

  <main class="portal-content">
    <section id="tab-overview" class="tab-panel active"><div class="content-wrapper"><div id="overview-content" class="markdown-body textbook-body"></div></div></section>
    <section id="tab-glossary" class="tab-panel">
      <div class="content-wrapper">
        <div class="search-banner">
          <h2>📖 {esc(cfg['short_title'])} 대백과 용어사전</h2>
          <p>{esc(cfg['subtitle'])}</p>
          <div class="search-input-box">
            <label for="glossary-search" class="visually-hidden">용어사전 검색</label>
            <span class="search-icon" aria-hidden="true">🔍</span>
            <input type="text" id="glossary-search" placeholder="{esc(cfg['glossary_placeholder'])}">
            <button type="button" id="glossary-clear-btn" class="clear-btn" aria-label="검색어 지우기">✕</button>
          </div>
          <div id="glossary-search-status" class="search-status-bar" aria-live="polite"></div>
        </div>
        <div id="glossary-content" class="markdown-body textbook-body"></div>
      </div>
    </section>
{'\n'.join(domain_panels)}
    <section id="tab-cbt" class="tab-panel cbt-panel">
      <div class="cbt-wrapper">
        <div class="cbt-toolbar">
          <div class="cbt-toolbar-info">
            <h2 id="cbt-toolbar-title">{esc(cfg['title'])} 실전 CBT</h2>
            <p id="cbt-toolbar-desc">2,000문항 100% 무중복 고난도 풀 · {cfg['official_count']}문항 {cfg['official_min']}분 공식 모의고사({esc(cfg['passing_label'])}) · 즉시 해설</p>
          </div>
          <a id="cbt-fullscreen-link" href="./cbt-app/index.html?v={ver}" target="_blank" class="btn-outline">↗ 새 창에서 크게 보기</a>
        </div>
        <iframe id="cbt-iframe" class="cbt-iframe" src="./cbt-app/index.html?v={ver}" title="{esc(cfg['short_title'])} CBT Simulator" allow="clipboard-read; clipboard-write"></iframe>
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
  <script src="portal-docs-data.js?v={ver}"></script>
  <script src="portal.js?v={ver}"></script>
</body>
</html>
"""
    with open(os.path.join(track_root, "index.html"), "w", encoding="utf-8") as f:
        f.write(portal_html)

    # 5. Generate cbt-app/index.html
    domain_radios = []
    weight_desc = " / ".join(f"{d[2]} {d[3]}%" for d in cfg["domains"])
    for dkey, icon, tlabel, wpct, wcnt, _, _ in cfg["domains"]:
        domain_radios.append(
            f'<label><input type="radio" name="examSet" value="{dkey}"> <strong>{icon} {esc(tlabel)}</strong> ({wcnt}문항 고난도 풀)</label>'
        )

    cbt_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(cfg['short_title'])} CBT Simulator</title>
  <link rel="stylesheet" href="style.css?v={ver}">
  <style>
    :root {{ --k8s-blue: {cfg['accent']}; --k8s-blue-hover: {cfg['accent_dark']}; --k8s-blue-light: {cfg['accent_light']}; }}
    .k8s-badge {{ background-color: {cfg['accent']}; }}
    .btn-primary {{ background: linear-gradient(135deg, {cfg['accent']} 0%, {cfg['accent_dark']} 100%); }}
  </style>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
</head>
<body>
  <header class="app-header">
    <div class="logo-area">
      <span class="k8s-badge">{esc(cfg['badge_text'])}</span>
      <h1 class="exam-title">{esc(cfg['short_title'])} CBT</h1>
      <span class="sub-title">{esc(cfg['subtitle'])}</span>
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
        <h2>{esc(cfg['title'])} 고난도 실전 CBT</h2>
        <p class="welcome-desc">동일 기술 클러스터 기반 혼동 오답 설계와 중복 0% 2,000문항 풀로 실전 시험을 완벽 대비합니다.</p>
        <div class="mode-selection-grid">
          <div class="card selection-card">
            <h3>1. 학습 범위 선택 (2,000문항 100% 무중복 풀)</h3>
            <div class="select-group">
              <label><input type="radio" name="examSet" value="mock_random" checked> <strong>🎲 종합 실전 랜덤 모의고사</strong>
                <p class="mode-desc">공식 비중({esc(weight_desc)}) 균등 추출</p>
              </label>
              {'\n              '.join(domain_radios)}
            </div>
          </div>
          <div class="card selection-card">
            <h3>2. 출제 문항 수 &amp; 진행 모드</h3>
            <div class="select-group">
              <label><input type="radio" name="examCount" value="20" checked> <strong>20문항 빠른 집중</strong> (30분)</label>
              <label><input type="radio" name="examCount" value="30"> <strong>30문항 도메인 정복</strong> (45분)</label>
              <label><input type="radio" name="examCount" value="{cfg['official_count']}"> <strong>{cfg['official_count']}문항 공식 모의고사</strong> ({cfg['official_min']}분 · {esc(cfg['passing_label'])})</label>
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
            <small id="result-score-detail">0 / 0 정답 (합격 기준 {esc(cfg['passing_label'])})</small>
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

  <script src="questions-data.js?v={ver}"></script>
  <script src="app.js?v={ver}"></script>
</body>
</html>
"""
    with open(os.path.join(cbt_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(cbt_html)

    # 6. Generate 2,000 unique high-difficulty CBT questions
    domains_for_engine = [
        (d[0], d[5], d[4], d[6]) for d in cfg["domains"]
    ]
    exam_data, ans_dist = generate_2000_questions(cfg["prefix"], domains_for_engine, seed=cfg["seed"])
    save_track_cbt(track_root, exam_data, cfg["short_title"], ver=ver)

    # 7. Validate JS bundles with node -c
    for js_rel in ["portal-docs-data.js", "portal.js", os.path.join("cbt-app", "questions-data.js"), os.path.join("cbt-app", "app.js")]:
        res = subprocess.run(["node", "-c", os.path.join(track_root, js_rel)], capture_output=True)
        assert res.returncode == 0, f"node -c failed for {slug}/{js_rel}: {res.stderr.decode()}"

    print(f"  [{slug}] Portal + {len(cfg['svgs'])} SVGs + 2,000 Qs verified (A/B/C/D={ans_dist})")
