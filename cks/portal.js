/**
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
  // SVG 삽화를 텍스트 선택 가능한 인라인 <svg>로 임베딩
  hydrateInlineSelectableSvgs(container);

  // Lightbox hook on non-SVG textbook figures
  container.querySelectorAll('figure.textbook-figure img').forEach(img => {
    if (/\.svg(\?.*)?$/i.test(img.getAttribute('src') || '')) return;
    img.style.cursor = 'zoom-in';
    img.addEventListener('click', () => {
      const cap = img.closest('figure')?.querySelector('figcaption')?.textContent || img.alt || '';
      openLightbox(img.getAttribute('src'), cap);
    });
  });
  enhanceTextbookUX(container, tabId);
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
  const docKeys = Object.keys(window.PORTAL_DOCS);
  const domains = docKeys.filter(k => k !== 'overview' && k !== 'glossary').sort();
  const order = [
    ...(window.PORTAL_DOCS.overview ? ['overview'] : []),
    ...domains,
    ...(window.PORTAL_DOCS.glossary ? ['glossary'] : []),
  ];
  const titleEl = document.getElementById('portal-title');
  const subEl = document.getElementById('portal-subtitle');
  const bookTitle = titleEl ? titleEl.textContent.trim() : document.title;
  const bookSub = subEl ? subEl.textContent.trim() : '';
  const cover = `
    <div class="print-cover-page">
      <div class="print-cover-badge">STUDY.ASKPAPA.NET · COMPLETE TEXTBOOK EDITION</div>
      <h1>${bookTitle}</h1>
      <p class="print-cover-sub">${bookSub}</p>
      <div class="print-cover-meta">
        <span>전체 도메인 심층 교재 + 대백과 용어사전 + 인라인 아키텍처 도해</span>
        <span>발행처: study.askpapa.net${window.location.pathname}</span>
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

/**
 * SVG 이미지를 인라인 <svg> DOM 태그로 임베딩하여 텍스트 드래그·복사·검색(Ctrl+F) 지원
 */
const _inlineSvgCache = new Map();
let _inlineSvgUid = 0;

function scopeSvgIds(svgMarkup, prefix) {
  const ids = new Set();
  svgMarkup.replace(/\bid="([^"]+)"/g, (_, id) => { ids.add(id); return ''; });
  let scoped = svgMarkup;
  ids.forEach(id => {
    const safe = id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const next = `${prefix}_${id}`;
    scoped = scoped
      .replace(new RegExp(`\\bid="${safe}"`, 'g'), `id="${next}"`)
      .replace(new RegExp(`url\\(#${safe}\\)`, 'g'), `url(#${next})`)
      .replace(new RegExp(`(xlink:href|href)="#${safe}"`, 'g'), `$1="#${next}"`);
  });
  return scoped;
}

async function hydrateInlineSelectableSvgs(container) {
  const imgs = Array.from(container.querySelectorAll('figure.textbook-figure img'))
    .filter(img => /\.svg(\?.*)?$/i.test(img.getAttribute('src') || ''));

  await Promise.all(imgs.map(async (img) => {
    const src = img.getAttribute('src');
    const alt = img.getAttribute('alt') || '아키텍처 도해';
    const fig = img.closest('figure');
    const caption = fig?.querySelector('figcaption')?.textContent || alt;
    if (!src || img.dataset.svgHydrated) return;
    img.dataset.svgHydrated = '1';

    try {
      let raw = _inlineSvgCache.get(src);
      if (!raw) {
        const res = await fetch(src);
        if (!res.ok) return;
        raw = await res.text();
        _inlineSvgCache.set(src, raw);
      }
      const prefix = `isvg_${++_inlineSvgUid}`;
      const scoped = scopeSvgIds(raw.replace(/<\?xml[\s\S]*?\?>/i, '').trim(), prefix);

      const wrapper = document.createElement('div');
      wrapper.className = 'inline-svg-wrapper';
      wrapper.innerHTML = scoped;

      const svgEl = wrapper.querySelector('svg');
      if (!svgEl) return;
      svgEl.removeAttribute('width');
      svgEl.removeAttribute('height');
      svgEl.setAttribute('role', 'img');
      if (!svgEl.getAttribute('aria-label')) svgEl.setAttribute('aria-label', alt);

      const zoomBtn = document.createElement('button');
      zoomBtn.type = 'button';
      zoomBtn.className = 'inline-svg-zoom-btn';
      zoomBtn.setAttribute('aria-label', `${alt} 크게 보기`);
      zoomBtn.textContent = '🔍 확대';
      zoomBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        if (typeof openLightbox === 'function') {
          if (openLightbox.length >= 3) openLightbox(src, alt, caption);
          else openLightbox(src, caption);
        }
      });
      wrapper.insertBefore(zoomBtn, wrapper.firstChild);

      const host = img.closest('.figure-zoom-btn') || img;
      host.replaceWith(wrapper);
    } catch (err) {
      console.warn('Inline SVG hydrate skipped:', src, err);
    }
  }));
}

/* === Auto Textbook UX Enhancements (TOC, Reading Stats, Code Copy, Table Scroll) === */
function enhanceTextbookUX(container, tabId) {
  if (!container || container.dataset.uxEnhanced === tabId) return;
  container.dataset.uxEnhanced = tabId;

  // 1. Wrap tables in responsive horizontal scroll wrapper
  container.querySelectorAll('table').forEach(tbl => {
    if (tbl.parentElement && tbl.parentElement.classList.contains('table-scroll-wrap')) return;
    const wrap = document.createElement('div');
    wrap.className = 'table-scroll-wrap';
    tbl.parentNode.insertBefore(wrap, tbl);
    wrap.appendChild(tbl);
  });

  // 2. Add one-click copy button to code blocks
  container.querySelectorAll('pre').forEach(pre => {
    if (pre.querySelector('.code-copy-btn')) return;
    pre.style.position = 'relative';
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'code-copy-btn';
    btn.textContent = '📋 복사';
    btn.addEventListener('click', () => {
      const code = pre.querySelector('code')?.innerText || pre.innerText;
      navigator.clipboard?.writeText(code).then(() => {
        btn.textContent = '✅ 복사됨';
        setTimeout(() => { btn.textContent = '📋 복사'; }, 1500);
      });
    });
    pre.appendChild(btn);
  });

  // 3. Inject Reading Stats + Auto Chapter TOC chips
  const h1 = container.querySelector('h1');
  const h2s = Array.from(container.querySelectorAll('h2'));
  const h3Count = container.querySelectorAll('h3').length;
  const textLen = (container.innerText || '').replace(/\s+/g, '').length;
  const readMins = Math.max(1, Math.round(textLen / 450));

  if (h1 && !container.querySelector('.chapter-meta-bar')) {
    const meta = document.createElement('div');
    meta.className = 'chapter-meta-bar';
    meta.innerHTML = `
      <span class="meta-pill">📚 약 ${textLen.toLocaleString()}자</span>
      <span class="meta-pill">⏱️ 예상 학습 ${readMins}분</span>
      <span class="meta-pill">📑 ${h2s.length}개 섹션 · ${h3Count}개 세부 항목</span>
      <button type="button" class="meta-cbt-btn" onclick="switchTab('cbt')">💻 실전 CBT 바로가기 →</button>
    `;
    h1.insertAdjacentElement('afterend', meta);

    if (h2s.length >= 2) {
      const toc = document.createElement('nav');
      toc.className = 'auto-chapter-toc';
      toc.setAttribute('aria-label', '챕터 목차');
      const title = document.createElement('div');
      title.className = 'auto-toc-title';
      title.textContent = '🧭 이 챕터 바로가기';
      toc.appendChild(title);
      const chips = document.createElement('div');
      chips.className = 'auto-toc-chips';
      h2s.forEach((h2, i) => {
        const id = `${tabId}-sec-${i + 1}`;
        h2.id = id;
        const a = document.createElement('a');
        a.href = `#${id}`;
        a.className = 'auto-toc-chip';
        a.textContent = h2.textContent.trim();
        a.addEventListener('click', (e) => {
          e.preventDefault();
          h2.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
        chips.appendChild(a);
      });
      toc.appendChild(chips);
      meta.insertAdjacentElement('afterend', toc);
    }
  }
}
