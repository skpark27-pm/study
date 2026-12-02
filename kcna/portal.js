/**
 * Kubernetes & Cloud Native Certification (CKA & KCNA) 통합 포털 스크립트
 */

// 문서 매핑 정보 (CKA & KCNA)
const DOC_KEYS = {
  // CKA
  overview: 'exam_guide',
  glossary: 'glossary',
  domain1: 'domain1',
  domain2: 'domain2',
  domain3: 'domain3',
  domain4: 'domain4',
  domain5: 'domain5',
  kubectl_cheat: 'kubectl_cheat',
  // KCNA
  kcna_overview: 'kcna_guide',
  kcna_glossary: 'kcna_glossary',
  kcna_domain1: 'kcna_domain1',
  kcna_domain2: 'kcna_domain2',
  kcna_domain3: 'kcna_domain3',
  kcna_domain4: 'kcna_domain4',
  kcna_domain5: 'kcna_domain5'
};

const docCache = {};
let activeTrack = 'cka'; // 'cka' or 'kcna'
let activeTab = 'overview';
const hostname = window.location.hostname || '';
const isStaticHost = !['localhost', '127.0.0.1', ''].includes(hostname);
const isGitHubPages = hostname.includes('github.io');
const ASSET_VER = '20261202_1420';

document.addEventListener('DOMContentLoaded', () => {
  initServerStatus();
  initTrackSwitching();
  initTabNavigation();
  initGlossarySearch();
  initLightboxDialog();

  // 초기 트랙 및 탭 감지 (URL param -> hash -> localStorage 순)
  const urlParams = new URLSearchParams(window.location.search);
  const paramTrack = urlParams.get('track');
  const rawHash = (window.location.hash || '').replace('#', '').trim().toLowerCase();
  const savedTrack = localStorage.getItem('k8s_cert_track');

  let initialTrack = 'cka';
  let initialTab = null;

  if (rawHash === 'kcna' || paramTrack === 'kcna' || (!rawHash && savedTrack === 'kcna')) {
    initialTrack = 'kcna';
    initialTab = 'kcna_overview'; // KCNA 기본값: 개요 & 전략
  } else if (rawHash === 'cka' || paramTrack === 'cka' || (!rawHash && savedTrack === 'cka')) {
    initialTrack = 'cka';
    initialTab = 'overview'; // CKA 기본값: 개요 & 로드맵
  } else if (rawHash && document.getElementById(`tab-${rawHash}`)) {
    // 특정 서브 탭 해시 (예: #domain1, #cbt, #kcna_domain2 등)
    if (rawHash.startsWith('kcna_')) {
      initialTrack = 'kcna';
      initialTab = rawHash;
    } else {
      initialTrack = 'cka';
      initialTab = rawHash;
    }
  } else {
    initialTrack = 'cka';
    initialTab = 'overview';
  }

  // 초기 트랙 및 탭 적용
  switchCertTrack(initialTrack, false, initialTab);

  // 해시 변경 감지 (뒤로가기/앞으로가기 또는 외부 딥링크 - 유효한 탭/트랙 해시만 처리)
  window.addEventListener('hashchange', () => {
    const currentHash = (window.location.hash || '').replace('#', '').trim().toLowerCase();
    if (currentHash === 'kcna') {
      switchCertTrack('kcna', false, 'kcna_overview');
    } else if (currentHash === 'cka') {
      switchCertTrack('cka', false, 'overview');
    } else if (currentHash && document.getElementById(`tab-${currentHash}`)) {
      if (currentHash.startsWith('kcna_')) {
        if (activeTrack !== 'kcna') {
          switchCertTrack('kcna', false, currentHash);
        } else {
          switchTab(currentHash, false);
        }
      } else {
        if (activeTrack !== 'cka') {
          switchCertTrack('cka', false, currentHash);
        } else {
          switchTab(currentHash, false);
        }
      }
    }
  });
});

/**
 * 1. 서버 상태 감지 및 인디케이터 표시
 */
async function initServerStatus() {
  const statusBox = document.getElementById('server-status-box');
  const statusDot = statusBox ? statusBox.querySelector('.status-indicator-dot') : null;
  const statusText = document.getElementById('server-status-text');

  if (isStaticHost) {
    if (statusDot) statusDot.className = 'status-indicator-dot online';
    if (statusText) {
      if (isGitHubPages) {
        statusText.textContent = 'GitHub Pages 온라인 (1,510문항)';
      } else if (hostname.includes('askpapa.net') || hostname.includes('pages.dev')) {
        statusText.textContent = 'Cloudflare CDN 온라인 (1,510문항)';
      } else {
        statusText.textContent = '정적 웹 포털 온라인 (1,510문항)';
      }
    }
    return;
  }

  try {
    const res = await fetch('/api/status', { cache: 'no-cache' });
    if (res.ok) {
      const data = await res.json();
      if (statusDot) statusDot.className = 'status-indicator-dot online';
      if (statusText) statusText.textContent = `로컬 서버 온라인 (${data.total_questions || 1510}문항)`;
    } else {
      throw new Error('Server returned non-200');
    }
  } catch (err) {
    if (statusDot) statusDot.className = 'status-indicator-dot';
    if (statusText) statusText.textContent = '정적 파일 모드 (Offline)';
  }
}

/**
 * 2. 자격증 트랙 전환 제어 (CKA vs KCNA)
 */
function initTrackSwitching() {
  const btnCka = document.getElementById('track-cka-btn');
  const btnKcna = document.getElementById('track-kcna-btn');

  if (btnCka) {
    btnCka.onclick = (e) => {
      e.preventDefault();
      switchCertTrack('cka', true, 'overview');
    };
  }

  if (btnKcna) {
    btnKcna.onclick = (e) => {
      e.preventDefault();
      switchCertTrack('kcna', true, 'kcna_overview');
    };
  }
}

/**
 * 전역 트랙 전환 함수 (상단 탭 누를 시 항상 default '개요 & 로드맵' 선택)
 */
window.switchCertTrack = function(track, shouldUpdateHistory = true, targetTab = null) {
  activeTrack = track === 'kcna' ? 'kcna' : 'cka';
  localStorage.setItem('k8s_cert_track', activeTrack);

  const btnCka = document.getElementById('track-cka-btn');
  const btnKcna = document.getElementById('track-kcna-btn');
  const navCka = document.getElementById('nav-cka');
  const navKcna = document.getElementById('nav-kcna');
  const portalTitle = document.getElementById('portal-title');
  const portalSubtitle = document.getElementById('portal-subtitle');
  const cbtIframe = document.getElementById('cbt-iframe');
  const cbtQuickBtnLabel = document.getElementById('cbt-quick-btn-label');
  const cbtFullscreenLink = document.getElementById('cbt-fullscreen-link');
  const cbtToolbarTitle = document.getElementById('cbt-toolbar-title');
  const cbtToolbarDesc = document.getElementById('cbt-toolbar-desc');

  if (activeTrack === 'kcna') {
    // 버튼 상태
    if (btnCka) btnCka.classList.remove('active');
    if (btnKcna) btnKcna.classList.add('active', 'kcna-active');

    // 네비게이션 표시
    if (navCka) navCka.style.display = 'none';
    if (navKcna) navKcna.style.display = 'block';

    // 헤더 타이틀 갱신
    if (portalTitle) portalTitle.textContent = 'KCNA Cloud Native Associate Certification';
    if (portalSubtitle) portalSubtitle.textContent = 'CNCF 공식 필기 가이드 (5대 영역 심층 학습 & 260문항 CBT)';
    if (cbtQuickBtnLabel) cbtQuickBtnLabel.textContent = '💻 KCNA 실전 CBT (260문항)';

    if (cbtToolbarTitle) cbtToolbarTitle.textContent = 'KCNA 클라우드 네이티브 어소시에이트 실전 CBT 시뮬레이터';
    if (cbtToolbarDesc) cbtToolbarDesc.textContent = 'CNCF 공식 출제 기준 260문항 풀 · 90분 타이머 · 75% 합격 기준 · 실시간 한/영 번역 및 개념 해설';
    if (cbtFullscreenLink) cbtFullscreenLink.href = `./cbt-app/index.html?track=kcna&v=${ASSET_VER}`;

    // 상단 탭 클릭 시 default는 무조건 'KCNA 시험 안내 & 전략'(kcna_overview)
    const nextTab = targetTab || 'kcna_overview';
    switchTab(nextTab, shouldUpdateHistory);
  } else {
    // CKA 트랙
    if (btnCka) btnCka.classList.add('active');
    if (btnKcna) btnKcna.classList.remove('active', 'kcna-active');

    // 네비게이션 표시
    if (navCka) navCka.style.display = 'block';
    if (navKcna) navKcna.style.display = 'none';

    // 헤더 타이틀 갱신
    if (portalTitle) portalTitle.textContent = 'Kubernetes Administrator (CKA) Certification';
    if (portalSubtitle) portalSubtitle.textContent = 'Linux Foundation & CNCF 공식 실기 대비 (1,250문항 CBT & 5대 도메인 심층 가이드)';
    if (cbtQuickBtnLabel) cbtQuickBtnLabel.textContent = '💻 CKA 실전 CBT (1,250문항)';

    if (cbtToolbarTitle) cbtToolbarTitle.textContent = 'CKA 쿠버네티스 공인 관리자 실전 CBT 시뮬레이터';
    if (cbtToolbarDesc) cbtToolbarDesc.textContent = '5대 도메인 1,250문항 풀 · 120분 타이머 · 66% 합격 기준 · 실기 시나리오 중심 무작위 추출';
    if (cbtFullscreenLink) cbtFullscreenLink.href = `./cbt-app/index.html?track=cka&v=${ASSET_VER}`;

    // 상단 탭 클릭 시 default는 무조건 'CKA 개요 & 로드맵'(overview)
    const nextTab = targetTab || 'overview';
    switchTab(nextTab, shouldUpdateHistory);
  }

  // CBT Iframe src 동기화
  if (cbtIframe && activeTab !== 'cbt') {
    cbtIframe.src = `./cbt-app/index.html?track=${activeTrack}&v=${ASSET_VER}`;
  }
};

/**
 * 3. 서브 탭 네비게이션 제어
 */
function initTabNavigation() {
  const tabs = document.querySelectorAll('.nav-tab, .nav-tab-btn');

  tabs.forEach(tab => {
    tab.addEventListener('click', (e) => {
      const targetTab = tab.getAttribute('data-tab');
      if (!targetTab) return;

      switchTab(targetTab, true);
    });
  });
}

window.switchTab = function(tabId, updateHistory = true) {
  activeTab = tabId;

  // 탭 버튼 스타일 갱신
  document.querySelectorAll('.nav-tab').forEach(t => {
    t.classList.toggle('active', t.getAttribute('data-tab') === tabId);
  });

  // 탭 패널 표시 갱신
  document.querySelectorAll('.tab-panel').forEach(p => {
    p.classList.remove('active');
  });

  const targetPanel = document.getElementById(`tab-${tabId}`);
  if (targetPanel) {
    targetPanel.classList.add('active');
  }

  // URL 해시 동기화
  if (updateHistory && history.replaceState) {
    if (tabId === 'overview' && activeTrack === 'cka') {
      history.replaceState(null, '', '#cka');
    } else if (tabId === 'kcna_overview' && activeTrack === 'kcna') {
      history.replaceState(null, '', '#kcna');
    } else {
      history.replaceState(null, '', `#${tabId}`);
    }
  }

  // 콘텐츠 로드 (CBT 탭 제외)
  if (tabId !== 'cbt') {
    loadCurrentTabContent(tabId);
  } else {
    // CBT iframe 동기화
    const cbtIframe = document.getElementById('cbt-iframe');
    if (cbtIframe) {
      const expectedSrc = `./cbt-app/index.html?track=${activeTrack}&v=${ASSET_VER}`;
      if (!cbtIframe.src || !cbtIframe.src.includes(`track=${activeTrack}`)) {
        cbtIframe.src = expectedSrc;
      }
    }
  }

  // 윈도우 스크롤 상단 이동
  window.scrollTo({ top: 0, behavior: 'smooth' });
};

/**
 * 4. 마크다운 문서 로드 및 렌더링
 */
async function loadCurrentTabContent(tabId) {
  const docKey = DOC_KEYS[tabId];
  if (!docKey) return;

  const contentEl = document.getElementById(`${tabId}-content`);
  if (!contentEl) return;

  // 이미 동일 키로 렌더링 완료된 경우 DOM 및 이벤트 보존
  if (contentEl.dataset.loadedKey === docKey) {
    return;
  }

  let markdownText = '';

  // 1순위: 정적 번들링 객체가 있는 경우 즉시 번들에서 로드 (지연 0ms)
  if (window.PORTAL_DOCS && window.PORTAL_DOCS[docKey]) {
    markdownText = window.PORTAL_DOCS[docKey];
  }

  // 2순위: 번들에 없고 로컬 백엔드 서버인 경우 API 조회
  if (!markdownText && !isStaticHost) {
    contentEl.innerHTML = '<div style="text-align: center; padding: 2rem; color: #64748b;">📖 문서를 불러오는 중입니다...</div>';
    try {
      const res = await fetch(`/api/docs?key=${docKey}`);
      if (res.ok) {
        const data = await res.json();
        markdownText = data.content;
      }
    } catch (err) {
      console.warn('Backend /api/docs fetch failed:', err);
    }
  }

  if (markdownText) {
    const html = docCache[docKey] || renderMarkdown(markdownText);
    docCache[docKey] = html;
    contentEl.innerHTML = html;
    contentEl.dataset.loadedKey = docKey;
    enhanceRenderedDoc(contentEl, tabId);
  } else {
    contentEl.innerHTML = `
      <div style="color: #ef4444; padding: 3rem; text-align: center; background: #fee2e2; border-radius: 8px;">
        <h3>⚠️ 문서를 불러오지 못했습니다.</h3>
        <p>요청한 문서 키: <code>${escapeHtml(docKey)}</code></p>
        <button onclick="delete docCache['${docKey}']; delete document.getElementById('${tabId}-content').dataset.loadedKey; loadCurrentTabContent('${tabId}');" style="padding: 0.5rem 1rem; margin-top: 1rem; border-radius: 4px; border: 1px solid #ef4444; background: white; cursor: pointer;">다시 시도</button>
      </div>
    `;
  }
}

/**
 * 렌더링된 문서 후처리:
 * 1) 반응형 테이블 래퍼 적용 (accessible scroll region + scope="col")
 * 2) 용어사전 교재 탭: 챕터(.glossary-chapter) & 개별 개념 카드(.glossary-entry) 구조화
 * 3) 교재 삽화(<figure.textbook-figure>) 클릭 확대 라이트박스 바인딩
 * 4) 교재 내 목차 앵커(#ch1 등) 스무스 스크롤 연결
 */
function enhanceRenderedDoc(contentEl, tabId) {
  // 1. 반응형 데이터 표 래핑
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

  // 2. 교재 시험 함정 Callout 강조
  contentEl.querySelectorAll('blockquote').forEach(bq => {
    const txt = bq.textContent || '';
    if (txt.includes('시험 함정') || txt.includes('주의') || txt.includes('오답')) {
      bq.classList.add('trap-callout');
    }
  });

  // 3. 용어사전 교재 전용: 챕터 및 개별 개념 카드 구조화
  if (tabId === 'glossary' || tabId === 'kcna_glossary') {
    structureTextbookChapters(contentEl);
  }

  // 4. SVG 삽화를 텍스트 선택 가능한 인라인 <svg>로 임베딩 (+ 비-SVG 이미지 라이트박스)
  hydrateInlineSelectableSvgs(contentEl);

  contentEl.querySelectorAll('.textbook-figure').forEach(fig => {
    const img = fig.querySelector('img');
    const caption = fig.querySelector('figcaption');
    if (!img || /\.svg(\?.*)?$/i.test(img.getAttribute('src') || '')) return;
    if (!img.getAttribute('loading')) img.setAttribute('loading', 'lazy');

    if (!img.parentElement.classList.contains('figure-zoom-btn')) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'figure-zoom-btn';
      btn.setAttribute('aria-label', `${img.alt || '아키텍처 삽화'} 크게 보기`);

      const zoomHint = document.createElement('span');
      zoomHint.className = 'figure-zoom-hint';
      zoomHint.setAttribute('aria-hidden', 'true');
      zoomHint.textContent = '🔍 클릭하여 확대 보기';

      img.parentNode.insertBefore(btn, img);
      btn.appendChild(img);
      btn.appendChild(zoomHint);

      btn.addEventListener('click', () => {
        openLightbox(img.getAttribute('src'), img.getAttribute('alt') || '', caption ? caption.textContent : '');
      });
    }
  });

  // 5. 교재 목차 내부 앵커 스크롤 (해시 라우터 간섭 방지)
  contentEl.querySelectorAll('.textbook-toc a[href^="#"]').forEach(link => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      const targetId = link.getAttribute('href').slice(1);
      const targetEl = contentEl.querySelector(`[id="${targetId}"]`) || document.getElementById(targetId);
      if (targetEl) {
        targetEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  });

  // 초기 검색 카운트 상태 갱신
  if (tabId === 'glossary') {
    const inp = document.getElementById('glossary-search');
    filterGlossary('glossary-content', (inp ? inp.value : '').toLowerCase().trim(), 'glossary-search-status');
  } else if (tabId === 'kcna_glossary') {
    const inp = document.getElementById('kcna-glossary-search');
    filterGlossary('kcna_glossary-content', (inp ? inp.value : '').toLowerCase().trim(), 'kcna-glossary-search-status');
  }
}

/**
 * Markdown H2(챕터)와 H3(개별 개념)를 시맨틱 카드 구조로 래핑
 */
function structureTextbookChapters(contentEl) {
  const children = Array.from(contentEl.children);
  const fragment = document.createDocumentFragment();

  let currentChapter = null;
  let currentEntry = null;
  let pendingAnchorId = null;

  const flushEntry = () => {
    if (currentEntry) {
      if (currentChapter) {
        currentChapter.appendChild(currentEntry);
      } else {
        fragment.appendChild(currentEntry);
      }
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

    // 챕터 직전 빈 앵커(<p><a id="ch1"></a></p> 또는 <a id="ch1">) 처리
    if (tag === 'P' && node.children.length === 1 && node.children[0].tagName === 'A' && node.children[0].id && !node.textContent.trim()) {
      pendingAnchorId = node.children[0].id;
      return;
    }
    if (tag === 'A' && node.id && !node.textContent.trim()) {
      pendingAnchorId = node.id;
      return;
    }

    if (tag === 'HR' && !currentEntry) {
      // 챕터 경계 구분선은 생략하고 깔끔한 챕터 섹션 여백 사용
      return;
    }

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
      // H3 뒤에 이어지는 <figure>, <table>, <hr>은 엔트리 경계를 끊는 경우가 있으므로 분기
      if (tag === 'HR' || node.classList.contains('textbook-figure')) {
        flushEntry();
        if (currentChapter) currentChapter.appendChild(node);
        else fragment.appendChild(node);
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

/**
 * 네이티브 <dialog> 삽화 라이트박스 초기화 및 제어
 */
function initLightboxDialog() {
  const dialog = document.getElementById('lightbox-dialog');
  const closeBtn = document.getElementById('lightbox-close-btn');
  if (!dialog) return;

  if (closeBtn) {
    closeBtn.addEventListener('click', () => dialog.close());
  }

  // Backdrop 클릭 시 닫기 (Light dismiss)
  dialog.addEventListener('click', (e) => {
    if (e.target === dialog) {
      dialog.close();
    }
  });
}

function openLightbox(src, alt, captionText) {
  const dialog = document.getElementById('lightbox-dialog');
  const img = document.getElementById('lightbox-img');
  const caption = document.getElementById('lightbox-caption');
  if (!dialog || !img) return;

  img.src = src;
  img.alt = alt;
  if (caption) caption.textContent = captionText || alt;
  if (typeof dialog.showModal === 'function') {
    dialog.showModal();
  }
}

/**
 * marked 라이브러리를 사용한 마크다운 파싱
 */
function renderMarkdown(md) {
  if (typeof marked !== 'undefined') {
    return marked.parse(md);
  }
  return `<pre style="white-space: pre-wrap; font-family: monospace; padding: 1.5rem; background: #f8fafc; border-radius: 8px;">${escapeHtml(md)}</pre>`;
}

function escapeHtml(str) {
  if (!str) return '';
  return str.replace(/[&<>'"]/g, tag => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    "'": '&#39;',
    '"': '&quot;'
  }[tag] || tag));
}

/**
 * 5. 용어사전 검색 필터링 기능 (CKA & KCNA)
 */
function initGlossarySearch() {
  // CKA 용어사전 검색
  const ckaInput = document.getElementById('glossary-search');
  const ckaClear = document.getElementById('glossary-clear-btn');
  if (ckaInput) {
    ckaInput.addEventListener('input', (e) => {
      filterGlossary('glossary-content', e.target.value.toLowerCase().trim(), 'glossary-search-status');
    });
    if (ckaClear) {
      ckaClear.addEventListener('click', () => {
        ckaInput.value = '';
        filterGlossary('glossary-content', '', 'glossary-search-status');
        ckaInput.focus();
      });
    }
  }

  // KCNA 용어사전 검색
  const kcnaInput = document.getElementById('kcna-glossary-search');
  const kcnaClear = document.getElementById('kcna-glossary-clear-btn');
  if (kcnaInput) {
    kcnaInput.addEventListener('input', (e) => {
      filterGlossary('kcna_glossary-content', e.target.value.toLowerCase().trim(), 'kcna-glossary-search-status');
    });
    if (kcnaClear) {
      kcnaClear.addEventListener('click', () => {
        kcnaInput.value = '';
        filterGlossary('kcna_glossary-content', '', 'kcna-glossary-search-status');
        kcnaInput.focus();
      });
    }
  }
}

function filterGlossary(containerId, query, statusId) {
  const glossaryEl = document.getElementById(containerId);
  if (!glossaryEl) return;

  let matchedEntries = 0;
  let totalEntries = 0;
  let matchedRows = 0;
  let totalRows = 0;

  // 1. 개념 섹션 카드(.glossary-entry) 단위 필터링
  const entries = glossaryEl.querySelectorAll('.glossary-entry');
  entries.forEach(entry => {
    totalEntries++;
    const text = entry.textContent.toLowerCase();
    const isMatch = !query || text.includes(query);
    entry.style.display = isMatch ? '' : 'none';
    if (isMatch) matchedEntries++;
  });

  // 2. 요약 비교표(tbody tr) 단위 필터링
  const wrappers = glossaryEl.querySelectorAll('.table-wrapper');
  wrappers.forEach(wrapper => {
    const rows = wrapper.querySelectorAll('tbody tr');
    let visibleInTable = 0;
    rows.forEach(row => {
      totalRows++;
      const text = row.textContent.toLowerCase();
      const isMatch = !query || text.includes(query);
      row.style.display = isMatch ? '' : 'none';
      if (isMatch) {
        matchedRows++;
        visibleInTable++;
      }
    });
    wrapper.style.display = (rows.length === 0 || visibleInTable > 0) ? '' : 'none';
  });

  // 3. 빈 챕터 및 삽화 정리 (검색어 입력 시)
  const chapters = glossaryEl.querySelectorAll('.glossary-chapter');
  chapters.forEach(chap => {
    const hasVisibleEntry = Array.from(chap.querySelectorAll('.glossary-entry')).some(el => el.style.display !== 'none');
    const hasVisibleTable = Array.from(chap.querySelectorAll('.table-wrapper')).some(el => el.style.display !== 'none');
    const figEls = chap.querySelectorAll('.textbook-figure');
    figEls.forEach(fig => {
      const figMatch = !query || fig.textContent.toLowerCase().includes(query);
      fig.style.display = (!query || figMatch || hasVisibleEntry) ? '' : 'none';
    });
    const hasVisibleFig = Array.from(figEls).some(el => el.style.display !== 'none');
    chap.style.display = (!query || hasVisibleEntry || hasVisibleTable || hasVisibleFig) ? '' : 'none';
  });

  // 4. 검색 결과 라이브 상태 표시
  if (statusId) {
    const statusEl = document.getElementById(statusId);
    if (statusEl) {
      if (!query) {
        statusEl.textContent = `총 ${totalEntries}개 심층 개념 섹션 · ${totalRows}개 요약 비교 항목 전체 표시 중`;
      } else {
        const totalFound = matchedEntries + matchedRows;
        statusEl.textContent = totalFound > 0
          ? `🔎 "${query}" 검색 결과: 심층 개념 ${matchedEntries}개 · 요약 항목 ${matchedRows}개 일치`
          : `⚠️ "${query}"에 일치하는 용어가 없습니다. 영문 약어(예: etcd, RBAC, CRI) 또는 한글 키워드로 검색해보세요.`;
      }
    }
  }
}

/**
 * 6. 전체 교재 합본 PDF 인쇄 (현재 트랙 CKA / KCNA 전체 문서 통합 렌더링)
 */
window.printFullTextbook = function() {
  const printRoot = document.getElementById('print-book-root');
  if (!printRoot || !window.PORTAL_DOCS) {
    window.print();
    return;
  }

  const isKcna = activeTrack === 'kcna';
  const keys = isKcna
    ? ['kcna_guide', 'kcna_domain1', 'kcna_domain2', 'kcna_domain3', 'kcna_domain4', 'kcna_domain5', 'kcna_glossary']
    : ['exam_guide', 'domain1', 'domain2', 'domain3', 'domain4', 'domain5', 'kubectl_cheat', 'glossary'];

  const bookTitle = isKcna
    ? 'KCNA 클라우드 네이티브 & 쿠버네티스 완전 정복 통합 교재'
    : 'CKA 쿠버네티스 공인 관리자 완전 정복 통합 교재';
  const bookSub = isKcna
    ? 'CNCF 공식 5대 영역 심층 교재 · 실전 YAML/PromQL/GitOps 랩 · 아키텍처 삽화 & 대백과 용어사전'
    : 'Linux Foundation & CNCF 5대 도메인 심층 교재 · 실전 CLI 치트시트 · 아키텍처 삽화 & 대백과 용어사전';

  let html = `
    <section class="print-cover-page">
      <p style="font-size:1rem;font-weight:800;color:#326ce5;letter-spacing:0.08em;">STUDY.ASKPAPA.NET · MASTER TEXTBOOK EDITION</p>
      <h1 style="font-size:2.4rem;margin:1rem 0;border:none;padding:0;">${bookTitle}</h1>
      <p style="font-size:1.15rem;color:#334155;margin-bottom:2rem;">${bookSub}</p>
      <hr style="margin:1.5rem 0;border:none;border-top:2px solid #cbd5e1;">
      <p style="font-size:0.95rem;color:#475569;">포함 챕터 수: ${keys.length}개 공식 마스터 문서 | 출처: https://study.askpapa.net/kcna/</p>
    </section>
  `;

  keys.forEach((key) => {
    const md = window.PORTAL_DOCS[key];
    if (!md) return;
    html += `<article class="print-chapter-break">${renderMarkdown(md)}</article>`;
  });

  printRoot.innerHTML = html;
  printRoot.querySelectorAll('img').forEach(img => img.removeAttribute('loading'));
  setTimeout(() => window.print(), 250);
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
