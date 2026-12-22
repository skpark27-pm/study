/**
 * AI Governance & Regulation Deep-Dive Portal (IAPP AIGP) Script
 */

const DOC_KEYS = ['overview', 'glossary', 'domain1', 'domain2', 'domain3', 'domain4'];
let activeTab = 'overview';

document.addEventListener('DOMContentLoaded', () => {
  initLightboxDialog();
  initGlossarySearch();

  const rawHash = (window.location.hash || '').replace('#', '').trim().toLowerCase();
  const initialTab = (rawHash && document.getElementById(`tab-${rawHash}`)) ? rawHash : 'overview';
  switchTab(initialTab, false);

  window.addEventListener('hashchange', () => {
    const h = (window.location.hash || '').replace('#', '').trim().toLowerCase();
    if (h && document.getElementById(`tab-${h}`)) {
      switchTab(h, false);
    }
  });
});

window.switchTab = function(tabId, updateHistory = true) {
  activeTab = tabId;
  document.querySelectorAll('.nav-tab').forEach(t => {
    t.classList.toggle('active', t.getAttribute('data-tab') === tabId);
  });
  document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
  const targetPanel = document.getElementById(`tab-${tabId}`);
  if (targetPanel) targetPanel.classList.add('active');

  if (updateHistory && history.replaceState) {
    history.replaceState(null, '', `#${tabId}`);
  }

  if (tabId !== 'cbt') {
    loadTabContent(tabId);
  }
  window.scrollTo({ top: 0, behavior: 'smooth' });
};

function loadTabContent(tabId) {
  if (!DOC_KEYS.includes(tabId)) return;
  const contentEl = document.getElementById(`${tabId}-content`);
  if (!contentEl || contentEl.dataset.loadedKey === tabId) return;

  const md = (window.PORTAL_DOCS && window.PORTAL_DOCS[tabId]) || '';
  if (!md) {
    contentEl.innerHTML = '<p style="color:#dc2626;padding:2rem;">문서를 불러오지 못했습니다.</p>';
    return;
  }

  contentEl.innerHTML = (typeof marked !== 'undefined') ? marked.parse(md) : `<pre>${md}</pre>`;
  contentEl.dataset.loadedKey = tabId;
  enhanceRenderedDoc(contentEl, tabId);
}

function enhanceRenderedDoc(contentEl, tabId) {
  contentEl.querySelectorAll('table').forEach(table => {
    table.querySelectorAll('thead th').forEach(th => {
      if (!th.getAttribute('scope')) th.setAttribute('scope', 'col');
    });
    if (!table.parentElement.classList.contains('table-wrapper')) {
      const wrapper = document.createElement('div');
      wrapper.className = 'table-wrapper';
      wrapper.setAttribute('tabindex', '0');
      wrapper.setAttribute('role', 'region');
      wrapper.setAttribute('aria-label', '참고 데이터 표');
      table.parentNode.insertBefore(wrapper, table);
      wrapper.appendChild(table);
    }
  });

  contentEl.querySelectorAll('blockquote').forEach(bq => {
    const txt = bq.textContent || '';
    if (txt.includes('함정') || txt.includes('주의') || txt.includes('오답')) {
      bq.classList.add('trap-callout');
    }
  });

  enhanceTextbookUX(container, tabId);
  if (tabId === 'glossary') {
    structureTextbookChapters(contentEl);
  }

  hydrateInlineSelectableSvgs(contentEl);

  contentEl.querySelectorAll('.textbook-figure').forEach(fig => {
    const img = fig.querySelector('img');
    const caption = fig.querySelector('figcaption');
    if (!img || /\.svg(\?.*)?$/i.test(img.getAttribute('src') || '')) return;
    if (!img.parentElement.classList.contains('figure-zoom-btn')) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'figure-zoom-btn';
      btn.setAttribute('aria-label', `${img.alt || '아키텍처 삽화'} 크게 보기`);

      const hint = document.createElement('span');
      hint.className = 'figure-zoom-hint';
      hint.setAttribute('aria-hidden', 'true');
      hint.textContent = '🔍 클릭하여 확대 보기';

      img.parentNode.insertBefore(btn, img);
      btn.appendChild(img);
      btn.appendChild(hint);
      btn.addEventListener('click', () => {
        openLightbox(img.getAttribute('src'), img.getAttribute('alt') || '', caption ? caption.textContent : '');
      });
    }
  });

  contentEl.querySelectorAll('.textbook-toc a[href^="#"]').forEach(link => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      const targetId = link.getAttribute('href').slice(1);
      const targetEl = contentEl.querySelector(`[id="${targetId}"]`) || document.getElementById(targetId);
      if (targetEl) targetEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });

  enhanceTextbookUX(container, tabId);
  if (tabId === 'glossary') {
    const inp = document.getElementById('glossary-search');
    filterGlossary('glossary-content', (inp ? inp.value : '').toLowerCase().trim(), 'glossary-search-status');
  }
}

function structureTextbookChapters(contentEl) {
  const children = Array.from(contentEl.children);
  const fragment = document.createDocumentFragment();
  let currentChapter = null;
  let currentEntry = null;
  let pendingAnchorId = null;

  const flushEntry = () => {
    if (currentEntry) {
      (currentChapter || fragment).appendChild(currentEntry);
      currentEntry = null;
    }
  };
  const flushChapter = () => {
    flushEntry();
    if (currentChapter) {
      fragment.appendChild(currentChapter);
      currentChapter = null;
    }
  };

  children.forEach(node => {
    const tag = node.tagName;
    if (tag === 'P' && node.children.length === 1 && node.children[0].tagName === 'A' && node.children[0].id && !node.textContent.trim()) {
      pendingAnchorId = node.children[0].id;
      return;
    }
    if (tag === 'A' && node.id && !node.textContent.trim()) {
      pendingAnchorId = node.id;
      return;
    }
    if (tag === 'HR' && !currentEntry) return;
    if (tag === 'H2') {
      flushChapter();
      currentChapter = document.createElement('section');
      currentChapter.className = 'glossary-chapter';
      if (pendingAnchorId) {
        currentChapter.id = pendingAnchorId;
        pendingAnchorId = null;
      }
      currentChapter.appendChild(node);
      return;
    }
    if (tag === 'H3') {
      flushEntry();
      currentEntry = document.createElement('article');
      currentEntry.className = 'glossary-entry';
      currentEntry.appendChild(node);
      return;
    }
    if (currentEntry) {
      if (tag === 'HR' || node.classList.contains('textbook-figure')) {
        flushEntry();
        (currentChapter || fragment).appendChild(node);
      } else {
        currentEntry.appendChild(node);
      }
    } else if (currentChapter) {
      currentChapter.appendChild(node);
    } else {
      fragment.appendChild(node);
    }
  });

  flushChapter();
  contentEl.innerHTML = '';
  contentEl.appendChild(fragment);
}

function initLightboxDialog() {
  const dialog = document.getElementById('lightbox-dialog');
  const closeBtn = document.getElementById('lightbox-close-btn');
  if (!dialog) return;
  if (closeBtn) closeBtn.addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', (e) => { if (e.target === dialog) dialog.close(); });
}

function openLightbox(src, alt, captionText) {
  const dialog = document.getElementById('lightbox-dialog');
  const img = document.getElementById('lightbox-img');
  const caption = document.getElementById('lightbox-caption');
  if (!dialog || !img) return;
  img.src = src;
  img.alt = alt;
  if (caption) caption.textContent = captionText || alt;
  if (typeof dialog.showModal === 'function') dialog.showModal();
}

function initGlossarySearch() {
  const input = document.getElementById('glossary-search');
  const clearBtn = document.getElementById('glossary-clear-btn');
  if (!input) return;
  input.addEventListener('input', (e) => {
    filterGlossary('glossary-content', e.target.value.toLowerCase().trim(), 'glossary-search-status');
  });
  if (clearBtn) {
    clearBtn.addEventListener('click', () => {
      input.value = '';
      filterGlossary('glossary-content', '', 'glossary-search-status');
      input.focus();
    });
  }
}

function filterGlossary(containerId, query, statusId) {
  const glossaryEl = document.getElementById(containerId);
  if (!glossaryEl) return;

  let matchedEntries = 0, totalEntries = 0;
  glossaryEl.querySelectorAll('.glossary-entry').forEach(entry => {
    totalEntries++;
    const isMatch = !query || entry.textContent.toLowerCase().includes(query);
    entry.style.display = isMatch ? '' : 'none';
    if (isMatch) matchedEntries++;
  });

  glossaryEl.querySelectorAll('.glossary-chapter').forEach(chap => {
    const hasEntry = Array.from(chap.querySelectorAll('.glossary-entry')).some(el => el.style.display !== 'none');
    chap.style.display = (!query || hasEntry) ? '' : 'none';
  });

  const statusEl = document.getElementById(statusId);
  if (statusEl) {
    statusEl.textContent = !query
      ? `총 ${totalEntries}개 심층 개념 섹션 전체 표시 중`
      : (matchedEntries > 0
          ? `🔎 "${query}" 검색 결과: ${matchedEntries}개 개념 섹션 일치`
          : `⚠️ "${query}"에 일치하는 용어가 없습니다.`);
  }
}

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
