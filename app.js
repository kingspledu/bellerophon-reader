(() => {
  'use strict';

  const BOOK = window.BOOK_DATA;
  if (!BOOK || !Array.isArray(BOOK.pages)) {
    document.body.innerHTML = '<p style="padding:2rem;font-family:sans-serif;">book_data.js를 불러오지 못했습니다.</p>';
    return;
  }

  const TOTAL = BOOK.pages.length;
  const STORAGE_KEY = 'bellerophon_reader_v1';

  // Map printed_page -> index
  const pageByPrinted = new Map();
  BOOK.pages.forEach((p, idx) => pageByPrinted.set(p.printed_page, idx));

  // Build flat ALL_SCENES list (378 scenes in exact printed book order) for Landscape Spread Mode
  const ALL_SCENES = [];
  const firstSceneOfPage = new Map();
  if (window.SCENES_BY_PAGE) {
    let secTitle = '';
    BOOK.pages.forEach(page => {
      if (page.section_title) secTitle = page.section_title;
      const pScenes = window.SCENES_BY_PAGE[String(page.printed_page)] || [];
      pScenes.forEach(sc => {
        const idx = ALL_SCENES.length;
        if (!firstSceneOfPage.has(page.printed_page)) {
          firstSceneOfPage.set(page.printed_page, idx);
        }
        ALL_SCENES.push({
          ...sc,
          index: idx,
          printed_page: page.printed_page,
          section_title: secTitle
        });
      });
    });
  }
  const TOTAL_SCENES = ALL_SCENES.length;

  // State
  const state = {
    currentPage: 1, // printed_page (1..101)
    currentScene: 0, // 0..TOTAL_SCENES-1
    mode: 'page',   // 'page' | 'spread' | 'scroll'
    comparing: false,
    showIllustrations: true,
    showVocab: true,
    showPron: true,
    pageVocabOpen: true,
    theme: 'paper',
    fontSize: 16,
    lineHeight: 1.65,
    vocabScale: 1.0,
    showScanBadge: true,
    bookmarks: [],
    scrollRendered: false
  };

  // Load saved state
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}');
    if (saved.currentPage >= 1 && saved.currentPage <= TOTAL) state.currentPage = saved.currentPage;
    if (typeof saved.currentScene === 'number' && saved.currentScene >= 0 && saved.currentScene < TOTAL_SCENES) state.currentScene = saved.currentScene;
    if (['page', 'spread', 'scroll'].includes(saved.mode)) state.mode = saved.mode;
    if (['paper', 'sepia', 'night'].includes(saved.theme)) state.theme = saved.theme;
    if (saved.fontSize >= 12 && saved.fontSize <= 70) state.fontSize = saved.fontSize;
    if (saved.lineHeight >= 1.35 && saved.lineHeight <= 2.1) state.lineHeight = saved.lineHeight;
    if (saved.vocabScale >= 0.8 && saved.vocabScale <= 8.0) state.vocabScale = saved.vocabScale;
    if (typeof saved.showScanBadge === 'boolean') state.showScanBadge = saved.showScanBadge;
    if (typeof saved.showPron === 'boolean') state.showPron = saved.showPron;
    if (Array.isArray(saved.bookmarks)) state.bookmarks = saved.bookmarks;
  } catch (_) {}

  // Support deep link hash like index.html#page=100
  const hashMatch = window.location.hash.match(/page=(\d+)/);
  if (hashMatch) {
    const hp = Number(hashMatch[1]);
    if (hp >= 1 && hp <= TOTAL) state.currentPage = hp;
  }

  function saveState() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({
        currentPage: state.currentPage,
        currentScene: state.currentScene,
        mode: state.mode,
        theme: state.theme,
        fontSize: state.fontSize,
        lineHeight: state.lineHeight,
        vocabScale: state.vocabScale,
        showScanBadge: state.showScanBadge,
        showPron: state.showPron,
        bookmarks: state.bookmarks
      }));
    } catch (_) {}
  }

  // DOM Elements
  const el = {
    progressFill: document.getElementById('progressFill'),
    bookBrand: document.getElementById('bookBrand'),
    btnToc: document.getElementById('btnToc'),
    btnSearch: document.getElementById('btnSearch'),
    btnIllust: document.getElementById('btnIllust'),
    btnPron: document.getElementById('btnPron'),
    btnVocab: document.getElementById('btnVocab'),
    btnCompare: document.getElementById('btnCompare'),
    vocabPopover: document.getElementById('vocabPopover'),
    pageVocabSection: document.getElementById('pageVocabSection'),
    pageVocabTitle: document.getElementById('pageVocabTitle'),
    pageVocabCount: document.getElementById('pageVocabCount'),
    pageVocabGrid: document.getElementById('pageVocabGrid'),
    togglePageVocab: document.getElementById('togglePageVocab'),
    btnSettings: document.getElementById('btnSettings'),
    modePage: document.getElementById('modePage'),
    modeSpread: document.getElementById('modeSpread'),
    modeScroll: document.getElementById('modeScroll'),

    spreadStage: document.getElementById('spreadStage'),
    spreadBook: document.getElementById('spreadBook'),
    spreadImg: document.getElementById('spreadImg'),
    spreadSection: document.getElementById('spreadSection'),
    spreadCounter: document.getElementById('spreadCounter'),
    spreadPageBadge: document.getElementById('spreadPageBadge'),
    spreadBookmark: document.getElementById('spreadBookmark'),
    spreadCopy: document.getElementById('spreadCopy'),
    spreadVerse: document.getElementById('spreadVerse'),
    spreadVocabChips: document.getElementById('spreadVocabChips'),
    spreadFolio: document.getElementById('spreadFolio'),
    spreadPrev: document.getElementById('spreadPrev'),
    spreadNext: document.getElementById('spreadNext'),
    spreadInput: document.getElementById('spreadInput'),
    spreadSlider: document.getElementById('spreadSlider'),
    btnFullscreen: document.getElementById('btnFullscreen'),
    fullscreenLabel: document.getElementById('fullscreenLabel'),
    btnFsMenu: document.getElementById('btnFsMenu'),
    fsMenuLabel: document.getElementById('fsMenuLabel'),

    drawerBackdrop: document.getElementById('drawerBackdrop'),
    tocDrawer: document.getElementById('tocDrawer'),
    closeToc: document.getElementById('closeToc'),
    tabToc: document.getElementById('tabToc'),
    tabBookmarks: document.getElementById('tabBookmarks'),
    tocCount: document.getElementById('tocCount'),
    bookmarkCount: document.getElementById('bookmarkCount'),
    tocFilterWrap: document.getElementById('tocFilterWrap'),
    tocFilter: document.getElementById('tocFilter'),
    tocList: document.getElementById('tocList'),
    bookmarkList: document.getElementById('bookmarkList'),

    searchModal: document.getElementById('searchModal'),
    searchInput: document.getElementById('searchInput'),
    clearSearch: document.getElementById('clearSearch'),
    closeSearch: document.getElementById('closeSearch'),
    searchMeta: document.getElementById('searchMeta'),
    searchResults: document.getElementById('searchResults'),

    settingsPopover: document.getElementById('settingsPopover'),
    fontRange: document.getElementById('fontRange'),
    fontSizeVal: document.getElementById('fontSizeVal'),
    fontDec: document.getElementById('fontDec'),
    fontInc: document.getElementById('fontInc'),
    lhRange: document.getElementById('lhRange'),
    lineHeightVal: document.getElementById('lineHeightVal'),
    lhDec: document.getElementById('lhDec'),
    lhInc: document.getElementById('lhInc'),
    vsRange: document.getElementById('vsRange'),
    vocabScaleVal: document.getElementById('vocabScaleVal'),
    vsDec: document.getElementById('vsDec'),
    vsInc: document.getElementById('vsInc'),
    toggleScanBadge: document.getElementById('toggleScanBadge'),

    pageStage: document.getElementById('pageStage'),
    scrollStage: document.getElementById('scrollStage'),
    bookSpread: document.getElementById('bookSpread'),
    pageBadge: document.getElementById('pageBadge'),
    scanBadge: document.getElementById('scanBadge'),
    btnBookmark: document.getElementById('btnBookmark'),
    btnCopy: document.getElementById('btnCopy'),
    verseContainer: document.getElementById('verseContainer'),
    sheetFolio: document.getElementById('sheetFolio'),

    scanSheet: document.getElementById('scanSheet'),
    scanImgLabel: document.getElementById('scanImgLabel'),
    scanImg: document.getElementById('scanImg'),
    btnCloseScan: document.getElementById('btnCloseScan'),

    btnPrev: document.getElementById('btnPrev'),
    btnNext: document.getElementById('btnNext'),
    pageInput: document.getElementById('pageInput'),
    pageSlider: document.getElementById('pageSlider'),
    toast: document.getElementById('toast')
  };

  // Toast helper
  let toastTimer = null;
  function showToast(msg) {
    el.toast.textContent = msg;
    el.toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.toast.classList.remove('show'), 2100);
  }

  // Safe HTML-preserving inline vocabulary annotator
  const VOCAB = window.VOCAB_DATA || null;
  const VOCAB_DICT = VOCAB ? VOCAB.dict : {};
  const WORD_TOKEN_RE = /([A-Za-zÁÉÍÓÚÑáéíóúñüÜ]+(?:['’-][A-Za-zÁÉÍÓÚÑáéíóúñüÜ]+)*)/g;
  const LEVEL_LABELS = { KEY: 'Words to Remember', L1: 'L1 기초', L2: 'L2 핵심', L3: 'L3 심화', PN: '신화 고유명사' };

  function annotateLineHtml(htmlStr) {
    if (!VOCAB) return htmlStr;
    // Split on HTML tags and entities so we only wrap plain text words
    return htmlStr.split(/(<[^>]+>|&[a-zA-Z0-9#]+;)/g).map(part => {
      if (!part || part.startsWith('<') || (part.startsWith('&') && part.endsWith(';'))) return part;
      return part.replace(WORD_TOKEN_RE, (raw) => {
        let norm = raw.toLowerCase().replace(/’/g, "'");
        if (norm.endsWith("'s") && VOCAB_DICT[norm.slice(0, -2)]) {
          norm = norm.slice(0, -2);
        }
        const entry = VOCAB_DICT[norm];
        if (!entry) return raw;
        if (entry.ruby && entry.pron) {
          return `<span class="vocab-word has-ruby" data-v="${norm}" data-lvl="${entry.level}"><ruby class="pron-ruby">${raw}<rt class="pron-rt">${escapeHtml(entry.pron)}</rt></ruby></span>`;
        }
        return `<span class="vocab-word" data-v="${norm}" data-lvl="${entry.level}">${raw}</span>`;
      });
    }).join('');
  }

  // Render verse HTML for a page object (Illustration -> Scene Verse Text)
  function renderLinesHtml(linesArr) {
    return linesArr.map(line => {
      const classes = ['verse-line'];
      if (line.is_opening) classes.push('is-opening');
      if (line.is_heading) classes.push('is-heading');
      if (line.spaced) classes.push('is-spaced');
      if (line.align === 'center') classes.push('align-center');
      if (line.align === 'right') classes.push('align-right');
      const indentVal = typeof line.indent === 'number' ? line.indent : 0;
      const styleAttr = indentVal > 0 ? ` style="--indent:${indentVal}"` : '';
      const annotated = line.spaced ? line.html : annotateLineHtml(line.html);
      return `<span class="${classes.join(' ')}"${styleAttr}>${annotated}</span>`;
    }).join('');
  }

  function renderPageVocab(printedPage) {
    if (!VOCAB || !el.pageVocabSection) return;
    const keys = (VOCAB.byPage && VOCAB.byPage[String(printedPage)]) || [];
    const pagePhrases = (VOCAB.phrases || []).filter(ph => ph.pages.includes(printedPage));
    const total = keys.length + pagePhrases.length;

    el.pageVocabTitle.textContent = `Page ${printedPage} 단어 정리`;
    el.pageVocabCount.textContent = total;
    el.pageVocabSection.classList.toggle('hidden', !state.showVocab || total === 0);

    if (!state.pageVocabOpen) {
      el.pageVocabGrid.classList.add('hidden');
      el.togglePageVocab.textContent = '펼치기';
      return;
    }
    el.pageVocabGrid.classList.remove('hidden');
    el.togglePageVocab.textContent = '접기';

    const phraseCards = pagePhrases.map(ph => `
      <div class="pv-card">
        <div class="pv-head">
          <span class="pv-word">${escapeHtml(ph.phrase)}</span>
          <span class="lvl-badge lvl-${ph.level}">${LEVEL_LABELS[ph.level] || ph.level}</span>
        </div>
        ${ph.pron ? `<div class="pv-pron">[${escapeHtml(ph.pron)}]</div>` : ''}
        <div class="pv-ko">${escapeHtml(ph.ko)}</div>
        <div class="pv-en">${escapeHtml(ph.en)}</div>
      </div>
    `).join('');

    const wordCards = keys.map(k => {
      const v = VOCAB_DICT[k];
      if (!v) return '';
      const lemmaTxt = v.lemma ? ` <span class="vp-lemma">(${escapeHtml(v.lemma)})</span>` : '';
      return `
        <div class="pv-card">
          <div class="pv-head">
            <span class="pv-word">${escapeHtml(v.display)}${lemmaTxt}</span>
            <span class="lvl-badge lvl-${v.level}">${LEVEL_LABELS[v.level] || v.level}</span>
          </div>
          ${v.pron ? `<div class="pv-pron">[${escapeHtml(v.pron)}]</div>` : ''}
          <div class="pv-ko">${escapeHtml(v.ko)}</div>
          <div class="pv-en">${escapeHtml(v.en)}</div>
        </div>
      `;
    }).join('');

    el.pageVocabGrid.innerHTML = phraseCards + wordCards;
  }

  let activeWordEl = null;
  function hideVocabPopover() {
    if (el.vocabPopover) el.vocabPopover.classList.add('hidden');
    if (activeWordEl) {
      activeWordEl.classList.remove('active-word');
      activeWordEl = null;
    }
  }

  function showVocabPopover(targetEl, key) {
    const v = VOCAB_DICT[key];
    if (!v || !el.vocabPopover) return;
    if (activeWordEl) activeWordEl.classList.remove('active-word');
    activeWordEl = targetEl;
    activeWordEl.classList.add('active-word');

    const lemmaPart = v.lemma ? `<span class="vp-lemma">원형: ${escapeHtml(v.lemma)}</span>` : '';
    const pronPart = v.pron ? `<div class="vp-pron">[${escapeHtml(v.pron)}]</div>` : '';
    el.vocabPopover.innerHTML = `
      <div class="vp-top">
        <div class="vp-word-group">
          <span class="vp-word">${escapeHtml(v.display)}</span>
          <span class="vp-pos">${escapeHtml(v.pos)}</span>
          ${lemmaPart}
        </div>
        <span class="lvl-badge lvl-${v.level}">${LEVEL_LABELS[v.level] || v.level}</span>
      </div>
      ${pronPart}
      <p class="vp-ko">${escapeHtml(v.ko)}</p>
      <p class="vp-en">${escapeHtml(v.en)}</p>
    `;
    el.vocabPopover.classList.remove('hidden');

    const rect = targetEl.getBoundingClientRect();
    const popRect = el.vocabPopover.getBoundingClientRect();
    let top = rect.bottom + 8;
    if (top + popRect.height > window.innerHeight - 12) {
      top = Math.max(12, rect.top - popRect.height - 8);
    }
    let left = rect.left + (rect.width / 2) - (popRect.width / 2);
    left = Math.max(12, Math.min(window.innerWidth - popRect.width - 12, left));
    el.vocabPopover.style.top = `${top}px`;
    el.vocabPopover.style.left = `${left}px`;
  }

  function buildVerseHTML(page) {
    const scenesByPage = window.SCENES_BY_PAGE;
    const genMap = window.GENERATED_SCENES || {};
    const pageScenes = scenesByPage && scenesByPage[String(page.printed_page)];

    if (pageScenes && pageScenes.length) {
      return pageScenes.map(sc => {
        const hasImg = state.showIllustrations && !!genMap[sc.scene_id];
        const fig = hasImg
          ? `<figure class="scene-figure"><img src="${sc.image_path}" alt="Scene ${sc.scene_id}" loading="lazy" /></figure>`
          : '';
        const contClass = (!sc.is_stanza_start && !hasImg) ? ' stanza-cont' : '';
        return `<div class="scene-block${contClass}" data-scene-id="${sc.scene_id}">${fig}<div class="scene-text">${renderLinesHtml(sc.lines)}</div></div>`;
      }).join('');
    }

    return page.stanzas.map(stanza => `<div class="stanza">${renderLinesHtml(stanza)}</div>`).join('');
  }

  // Plain text of a page for copy
  function getPagePlainText(page) {
    return page.stanzas
      .map(stanza => stanza.map(line => {
        const spaces = line.indent ? ' '.repeat(Math.round(line.indent * 2)) : '';
        return spaces + line.plain;
      }).join('\n'))
      .join('\n\n');
  }

  // Find current section title for a given printed page
  function getSectionForPage(printedPage) {
    let current = '';
    for (const poem of BOOK.poems) {
      if (poem.printed_page <= printedPage) current = poem.title;
      else break;
    }
    return current;
  }

  // Scan image relative path
  function getScanImagePath(pdfPage) {
    return `pages_img/sea if lemon trees 001 to 100-p${pdfPage}-1.png`;
  }

  // Render single page view
  function renderCurrentPage() {
    const idx = pageByPrinted.get(state.currentPage) ?? 0;
    const page = BOOK.pages[idx];

    el.pageBadge.textContent = `Page ${page.printed_page}`;
    el.verseContainer.innerHTML = buildVerseHTML(page);

    // Folio left on even pages, right on odd pages (authentic book layout)
    el.sheetFolio.textContent = page.printed_page;
    el.sheetFolio.className = 'sheet-folio ' + (page.printed_page % 2 === 1 ? 'folio-right' : 'folio-left');

    // Scan order correction badge
    if (state.showScanBadge && page.pdf_page !== page.printed_page) {
      if (el.scanBadge) el.scanBadge.textContent = '';
      if (el.scanBadge) el.scanBadge.classList.remove('hidden');
    } else {
      if (el.scanBadge) el.scanBadge.classList.add('hidden');
    }

    // Compare scan panel
    if (state.comparing) {
      if (el.scanSheet) el.scanSheet.classList.remove('hidden');
      el.bookSpread.classList.add('comparing');
      if (el.btnCompare) el.btnCompare.classList.add('active');
      if (el.scanImgLabel) el.scanImgLabel.textContent = '';
      if (el.scanImg) el.scanImg.src = '';
    } else {
      if (el.scanSheet) el.scanSheet.classList.add('hidden');
      el.bookSpread.classList.remove('comparing');
      if (el.btnCompare) el.btnCompare.classList.remove('active');
    }

    // Bookmark button state
    const isBm = state.bookmarks.includes(page.printed_page);
    el.btnBookmark.classList.toggle('bookmarked', isBm);

    // Navigation controls
    el.btnPrev.disabled = state.currentPage <= 1;
    el.btnNext.disabled = state.currentPage >= TOTAL;
    el.pageInput.value = state.currentPage;
    el.pageSlider.value = state.currentPage;

    // Progress bar
    const pct = (state.currentPage / TOTAL) * 100;
    el.progressFill.style.width = `${pct}%`;

    // Render current page vocabulary list
    renderPageVocab(page.printed_page);
    hideVocabPopover();

    // Highlight active TOC item
    updateTocActive();
    saveState();
  }

  // Render full scroll view (lazy once)
  function renderScrollView() {
    if (state.scrollRendered) return;
    const frag = document.createDocumentFragment();
    BOOK.pages.forEach(page => {
      const card = document.createElement('article');
      card.className = 'scroll-page-card';
      card.id = `scroll-p-${page.printed_page}`;
      card.dataset.page = page.printed_page;

      const scanNote = (page.pdf_page !== page.printed_page)
        ? `<span class="scan-corrected-badge scroll-scan-badge${state.showScanBadge ? '' : ' hidden'}">PDF p.${page.pdf_page}</span>`
        : '';

      card.innerHTML = `
        <div class="sheet-toolbar">
          <div class="sheet-meta-left">
            <span class="page-badge">Page ${page.printed_page}</span>
            ${scanNote}
          </div>
          <div class="sheet-meta-right">
            <button class="mini-btn scroll-open-page" data-page="${page.printed_page}" title="페이지 모드로 열기">
              <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/>
                <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>
              </svg>
            </button>
          </div>
        </div>
        <div class="verse-container">${buildVerseHTML(page)}</div>
        <footer class="sheet-folio ${page.printed_page % 2 === 1 ? 'folio-right' : 'folio-left'}">${page.printed_page}</footer>
      `;
      frag.appendChild(card);
    });
    el.scrollStage.appendChild(frag);
    state.scrollRendered = true;

    // Click to switch to page view at that page
    el.scrollStage.addEventListener('click', (e) => {
      const btn = e.target.closest('.scroll-open-page');
      if (!btn) return;
      const p = Number(btn.dataset.page);
      state.currentPage = p;
      setMode('page');
    });
  }

  // Render Landscape Picture-Book Spread Mode (1 scene = left image + right verse)
  function extractSceneVocabKeys(linesArr) {
    if (!VOCAB) return [];
    const seen = [];
    const set = new Set();
    linesArr.forEach(line => {
      const matches = (line.plain || '').match(WORD_TOKEN_RE) || [];
      matches.forEach(raw => {
        let norm = raw.toLowerCase().replace(/’/g, "'");
        if (norm.endsWith("'s") && VOCAB_DICT[norm.slice(0, -2)]) norm = norm.slice(0, -2);
        if (VOCAB_DICT[norm] && !set.has(norm)) {
          set.add(norm);
          seen.push(norm);
        }
      });
    });
    // Prioritize ES, PN, L3, L2, then L1 for compact chips
    const prio = { ES: 0, PN: 1, L3: 2, L2: 3, L1: 4 };
    return seen.sort((a, b) => (prio[VOCAB_DICT[a].level] ?? 9) - (prio[VOCAB_DICT[b].level] ?? 9));
  }

  function renderSpreadScene(direction = 0) {
    if (!TOTAL_SCENES) return;
    const idx = Math.max(0, Math.min(TOTAL_SCENES - 1, state.currentScene));
    state.currentScene = idx;
    const sc = ALL_SCENES[idx];
    state.currentPage = sc.printed_page;

    // Trigger page-turn animation
    if (direction !== 0 && el.spreadBook) {
      el.spreadBook.classList.remove('flip-next', 'flip-prev');
      void el.spreadBook.offsetWidth;
      el.spreadBook.classList.add(direction > 0 ? 'flip-next' : 'flip-prev');
    }

    el.spreadImg.src = sc.image_path;
    el.spreadImg.alt = `Page ${sc.printed_page} · Scene ${idx + 1}`;
    if (typeof resetSpreadImgZoom === 'function') resetSpreadImgZoom();
    el.spreadSection.textContent = sc.section_title || `Page ${sc.printed_page}`;
    el.spreadCounter.textContent = `Scene ${idx + 1} / ${TOTAL_SCENES}`;
    el.spreadPageBadge.textContent = `Page ${sc.printed_page}`;
    el.spreadFolio.textContent = sc.printed_page;
    el.spreadVerse.innerHTML = renderLinesHtml(sc.lines);
    // Reset right text panel scroll to top on scene change
    const verseWrap = el.spreadVerse.parentElement;
    if (verseWrap) verseWrap.scrollTop = 0;

    el.spreadBookmark.classList.toggle('bookmarked', state.bookmarks.includes(sc.printed_page));
    el.spreadPrev.disabled = idx <= 0;
    el.spreadNext.disabled = idx >= TOTAL_SCENES - 1;
    el.spreadInput.value = idx + 1;
    el.spreadSlider.value = idx + 1;
    el.spreadInput.max = TOTAL_SCENES;
    el.spreadSlider.max = TOTAL_SCENES;

    const pct = ((idx + 1) / TOTAL_SCENES) * 100;
    el.progressFill.style.width = `${pct}%`;

    hideVocabPopover();
    updateTocActive();
    saveState();
  }

  function goToScene(oneBasedNum, direction = 0) {
    const idx = Math.max(0, Math.min(TOTAL_SCENES - 1, (Number(oneBasedNum) || 1) - 1));
    const prev = state.currentScene;
    state.currentScene = idx;
    renderSpreadScene(direction || (idx > prev ? 1 : (idx < prev ? -1 : 0)));
  }
  window.READER_GO_TO_SCENE = (n) => goToScene(n, 1);
  window.READER_GO_TO_PAGE = (p) => { if (typeof goToPage === 'function') goToPage(p); };

  // Switch reading mode
  function setMode(mode) {
    const prevMode = state.mode;
    state.mode = mode;
    el.modePage.classList.toggle('active', mode === 'page');
    if (el.modeSpread) el.modeSpread.classList.toggle('active', mode === 'spread');
    el.modeScroll.classList.toggle('active', mode === 'scroll');
    document.body.classList.toggle('spread-mode', mode === 'spread');

    el.pageStage.classList.toggle('hidden', mode !== 'page');
    if (el.spreadStage) el.spreadStage.classList.toggle('hidden', mode !== 'spread');
    el.scrollStage.classList.toggle('hidden', mode !== 'scroll');
    if (el.btnCompare) el.btnCompare.classList.toggle('hidden', mode !== 'page');
    if (el.btnIllust) el.btnIllust.classList.toggle('hidden', mode === 'spread');

    if (mode === 'page') {
      if (typeof setFullscreenState === 'function' && isImmersiveFs) setFullscreenState(false);
      renderCurrentPage();
      window.scrollTo({ top: 0, behavior: 'instant' });
    } else if (mode === 'spread') {
      // Sync to current page's first scene when entering spread mode from page/scroll
      if (prevMode !== 'spread' && firstSceneOfPage.has(state.currentPage)) {
        const curSc = ALL_SCENES[state.currentScene];
        if (!curSc || curSc.printed_page !== state.currentPage) {
          state.currentScene = firstSceneOfPage.get(state.currentPage);
        }
      }
      renderSpreadScene(0);
      window.scrollTo({ top: 0, behavior: 'instant' });
    } else {
      if (typeof setFullscreenState === 'function' && isImmersiveFs) setFullscreenState(false);
      renderScrollView();
      const target = document.getElementById(`scroll-p-${state.currentPage}`);
      if (target) target.scrollIntoView({ behavior: 'instant' });
    }
    saveState();
  }

  function goToPage(pageNum, smoothScroll = false) {
    const clamped = Math.max(1, Math.min(TOTAL, Number(pageNum) || 1));
    state.currentPage = clamped;
    if (state.mode === 'page') {
      renderCurrentPage();
      window.scrollTo({ top: 0, behavior: smoothScroll ? 'smooth' : 'instant' });
    } else if (state.mode === 'spread') {
      if (firstSceneOfPage.has(clamped)) {
        state.currentScene = firstSceneOfPage.get(clamped);
      }
      renderSpreadScene(0);
    } else {
      if (typeof setFullscreenState === 'function' && isImmersiveFs) setFullscreenState(false);
      renderScrollView();
      const target = document.getElementById(`scroll-p-${clamped}`);
      if (target) target.scrollIntoView({ behavior: smoothScroll ? 'smooth' : 'instant' });
      saveState();
    }
  }

  // Theme & Typography
  function applyVisualSettings() {
    document.documentElement.setAttribute('data-theme', state.theme);
    document.documentElement.style.setProperty('--reader-font-size', `${state.fontSize}pt`);
    document.documentElement.style.setProperty('--reader-line-height', String(state.lineHeight));
    document.documentElement.style.setProperty('--vocab-scale', String(state.vocabScale));

    el.fontRange.value = state.fontSize;
    el.fontSizeVal.textContent = `${state.fontSize}pt`;
    el.lhRange.value = state.lineHeight;
    el.lineHeightVal.textContent = state.lineHeight.toFixed(2);
    if (el.vsRange) el.vsRange.value = state.vocabScale;
    if (el.vocabScaleVal) el.vocabScaleVal.textContent = `${state.vocabScale.toFixed(1)}×`;
    if (el.toggleScanBadge) el.toggleScanBadge.checked = state.showScanBadge;

    document.querySelectorAll('.theme-pill').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.themeVal === state.theme);
    });

    // Update scroll scan badges if already rendered
    document.querySelectorAll('.scroll-scan-badge').forEach(b => {
      b.classList.toggle('hidden', !state.showScanBadge);
    });

    renderCurrentPage();
  }

  // TOC & Bookmarks
  function renderToc(filterText = '') {
    const q = filterText.trim().toLowerCase();
    const items = BOOK.poems.filter(poem => {
      if (!q) return true;
      return poem.title.toLowerCase().includes(q) || String(poem.printed_page).includes(q);
    });

    el.tocCount.textContent = BOOK.poems.length;

    if (!items.length) {
      el.tocList.innerHTML = '<div class="empty-state">일치하는 목차 항목이 없습니다.</div>';
      return;
    }

    el.tocList.innerHTML = items.map(poem => `
      <button class="toc-item" data-page="${poem.printed_page}">
        <span class="toc-title">${poem.title}</span>
        <span class="toc-page">p. ${poem.printed_page}</span>
      </button>
    `).join('');

    updateTocActive();
  }

  function updateTocActive() {
    let activePage = 1;
    for (const poem of BOOK.poems) {
      if (poem.printed_page <= state.currentPage) activePage = poem.printed_page;
      else break;
    }
    el.tocList.querySelectorAll('.toc-item').forEach(item => {
      item.classList.toggle('current', Number(item.dataset.page) === activePage);
    });
  }

  function renderBookmarks() {
    el.bookmarkCount.textContent = state.bookmarks.length;
    if (!state.bookmarks.length) {
      el.bookmarkList.innerHTML = '<div class="empty-state">저장된 북마크가 없습니다.<br/>페이지 우측 상단의 북마크 아이콘을 눌러 저장하세요.</div>';
      return;
    }
    const sorted = [...state.bookmarks].sort((a, b) => a - b);
    el.bookmarkList.innerHTML = sorted.map(p => {
      const sec = getSectionForPage(p) || `Page ${p}`;
      return `
        <button class="toc-item" data-page="${p}">
          <span class="toc-title">${sec}</span>
          <span class="toc-page">p. ${p}</span>
        </button>
      `;
    }).join('');
  }

  function openDrawer(tab = 'toc') {
    el.drawerBackdrop.classList.add('open');
    el.tocDrawer.classList.add('open');
    switchDrawerTab(tab);
  }

  function closeDrawer() {
    el.drawerBackdrop.classList.remove('open');
    el.tocDrawer.classList.remove('open');
  }

  function switchDrawerTab(tab) {
    const isToc = tab === 'toc';
    el.tabToc.classList.toggle('active', isToc);
    el.tabBookmarks.classList.toggle('active', !isToc);
    el.tocFilterWrap.classList.toggle('hidden', !isToc);
    el.tocList.classList.toggle('hidden', !isToc);
    el.bookmarkList.classList.toggle('hidden', isToc);
    if (!isToc) renderBookmarks();
  }

  // Search
  function escapeHtml(str) {
    return str.replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));
  }

  function normalizeForSearch(str) {
    return str.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  }

  function runSearch(query) {
    const raw = query.trim();
    el.clearSearch.classList.toggle('hidden', !raw);
    if (!raw) {
      el.searchMeta.textContent = '검색어를 입력하면 Chapter 1–11 전체에서 원문을 찾습니다.';
      el.searchResults.innerHTML = '';
      return;
    }

    const normQ = normalizeForSearch(raw);
    const hits = [];

    for (const page of BOOK.pages) {
      const matchedLines = [];
      for (const stanza of page.stanzas) {
        for (const line of stanza) {
          if (normalizeForSearch(line.plain).includes(normQ)) {
            matchedLines.push(line.plain);
          }
        }
      }
      if (matchedLines.length) {
        hits.push({
          printed_page: page.printed_page,
          section: getSectionForPage(page.printed_page),
          lines: matchedLines.slice(0, 3)
        });
      }
    }

    el.searchMeta.textContent = `총 ${hits.length}개 페이지에서 검색되었습니다.`;

    if (!hits.length) {
      el.searchResults.innerHTML = '<div class="empty-state">검색 결과가 없습니다.</div>';
      return;
    }

    const safeRegex = new RegExp(`(${raw.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi');
    el.searchResults.innerHTML = hits.map(hit => {
      const snippet = hit.lines
        .map(l => escapeHtml(l).replace(safeRegex, '<mark>$1</mark>'))
        .join('<br/>');
      return `
        <button class="search-hit" data-page="${hit.printed_page}">
          <div class="search-hit-head">
            <span class="search-hit-page">Page ${hit.printed_page}</span>
            <span class="search-hit-section">${escapeHtml(hit.section)}</span>
          </div>
          <div class="search-hit-snippet">${snippet}</div>
        </button>
      `;
    }).join('');
  }

  function openSearch() {
    el.searchModal.classList.add('open');
    setTimeout(() => el.searchInput.focus(), 50);
  }

  function closeSearch() {
    el.searchModal.classList.remove('open');
  }

  // Event Listeners
  el.bookBrand.addEventListener('click', () => goToPage(1, true));
  el.btnToc.addEventListener('click', () => openDrawer('toc'));
  el.closeToc.addEventListener('click', closeDrawer);
  el.drawerBackdrop.addEventListener('click', closeDrawer);
  el.tabToc.addEventListener('click', () => switchDrawerTab('toc'));
  el.tabBookmarks.addEventListener('click', () => switchDrawerTab('bookmarks'));
  el.tocFilter.addEventListener('input', e => renderToc(e.target.value));

  [el.tocList, el.bookmarkList].forEach(container => {
    container.addEventListener('click', e => {
      const item = e.target.closest('.toc-item');
      if (!item) return;
      goToPage(Number(item.dataset.page), false);
      closeDrawer();
    });
  });

  el.btnSearch.addEventListener('click', openSearch);
  el.closeSearch.addEventListener('click', closeSearch);
  el.searchModal.addEventListener('click', e => {
    if (e.target === el.searchModal) closeSearch();
  });
  el.searchInput.addEventListener('input', e => runSearch(e.target.value));
  el.clearSearch.addEventListener('click', () => {
    el.searchInput.value = '';
    runSearch('');
    el.searchInput.focus();
  });
  el.searchResults.addEventListener('click', e => {
    const hit = e.target.closest('.search-hit');
    if (!hit) return;
    goToPage(Number(hit.dataset.page), false);
    closeSearch();
  });

  el.modePage.addEventListener('click', () => setMode('page'));
  if (el.modeSpread) el.modeSpread.addEventListener('click', () => setMode('spread'));
  el.modeScroll.addEventListener('click', () => setMode('scroll'));

  // Spread Mode controls (prev/next/slider/input/bookmark/copy/fullscreen/swipe)
  if (el.spreadPrev) {
    el.spreadPrev.addEventListener('click', () => {
      if (state.currentScene > 0) {
        state.currentScene -= 1;
        renderSpreadScene(-1);
      }
    });
  }
  if (el.spreadNext) {
    el.spreadNext.addEventListener('click', () => {
      if (state.currentScene < TOTAL_SCENES - 1) {
        state.currentScene += 1;
        renderSpreadScene(1);
      }
    });
  }
  if (el.spreadSlider) {
    el.spreadSlider.addEventListener('input', e => {
      const idx = Number(e.target.value) - 1;
      const dir = idx > state.currentScene ? 1 : -1;
      state.currentScene = idx;
      renderSpreadScene(dir);
    });
  }
  if (el.spreadInput) {
    el.spreadInput.addEventListener('change', e => {
      const idx = Math.max(0, Math.min(TOTAL_SCENES - 1, (Number(e.target.value) || 1) - 1));
      const dir = idx > state.currentScene ? 1 : -1;
      state.currentScene = idx;
      renderSpreadScene(dir);
    });
  }
  if (el.spreadBookmark) {
    el.spreadBookmark.addEventListener('click', () => {
      const p = state.currentPage;
      const idx = state.bookmarks.indexOf(p);
      if (idx === -1) {
        state.bookmarks.push(p);
        showToast(`Page ${p} 북마크에 저장했습니다.`);
      } else {
        state.bookmarks.splice(idx, 1);
        showToast(`Page ${p} 북마크를 해제했습니다.`);
      }
      renderBookmarks();
      renderSpreadScene(0);
    });
  }
  if (el.spreadCopy) {
    el.spreadCopy.addEventListener('click', async () => {
      const sc = ALL_SCENES[state.currentScene];
      if (!sc) return;
      const text = sc.lines.map(l => l.plain).join('\n');
      try {
        await navigator.clipboard.writeText(text);
        showToast(`Scene ${state.currentScene + 1} 원문을 복사했습니다.`);
      } catch (_) {
        showToast('클립보드 복사에 실패했습니다.');
      }
    });
  }
  let isImmersiveFs = false;
  function setFullscreenState(active) {
    isImmersiveFs = active;
    document.body.classList.toggle('is-fullscreen', active);
    if (!active) {
      document.body.classList.remove('fs-menu-open');
    }
    if (el.btnFsMenu) {
      el.btnFsMenu.classList.toggle('hidden', !active);
    }
    if (el.fsMenuLabel) el.fsMenuLabel.textContent = '메뉴';
    if (el.btnFullscreen) {
      el.btnFullscreen.classList.toggle('active', active);
    }
    if (el.fullscreenLabel) {
      el.fullscreenLabel.textContent = active ? '전체화면 종료' : '전체화면';
    }
  }

  if (el.btnFullscreen) {
    el.btnFullscreen.addEventListener('click', () => {
      if (!isImmersiveFs) {
        if (state.mode !== 'spread') setMode('spread');
        setFullscreenState(true);
        document.documentElement.requestFullscreen?.({ navigationUI: 'hide' }).catch(() => {});
      } else {
        setFullscreenState(false);
        if (document.fullscreenElement) {
          document.exitFullscreen?.().catch(() => {});
        }
      }
    });
  }

  // Keep immersive fullscreen layout active even if a downward touch-scroll exits native browser fullscreen.
  // Only explicit "전체화면 종료" button or Esc exits immersive fullscreen.
  document.addEventListener('fullscreenchange', () => {
    // Intentionally do not auto-exit isImmersiveFs on accidental swipe-down exit.
  });

  if (el.btnFsMenu) {
    el.btnFsMenu.addEventListener('click', e => {
      e.stopPropagation();
      const open = document.body.classList.toggle('fs-menu-open');
      if (el.fsMenuLabel) el.fsMenuLabel.textContent = open ? '접기' : '메뉴';
    });
  }
  // Pinch-to-zoom, pan, trackpad pinch (Ctrl+wheel), and double-tap zoom for Spread Illustration
  let imgScale = 1;
  let imgTx = 0;
  let imgTy = 0;
  let zoomBadgeEl = null;

  function applySpreadImgZoom() {
    if (!el.spreadImg) return;
    if (imgScale <= 1.01) {
      imgScale = 1;
      imgTx = 0;
      imgTy = 0;
    } else {
      const rect = el.spreadImg.parentElement.getBoundingClientRect();
      const maxX = (rect.width * (imgScale - 1)) / 2;
      const maxY = (rect.height * (imgScale - 1)) / 2;
      imgTx = Math.max(-maxX, Math.min(maxX, imgTx));
      imgTy = Math.max(-maxY, Math.min(maxY, imgTy));
    }
    el.spreadImg.style.transform = `translate3d(${imgTx}px, ${imgTy}px, 0) scale(${imgScale})`;
    el.spreadImg.style.cursor = imgScale > 1 ? 'grab' : 'zoom-in';
    if (zoomBadgeEl) {
      if (imgScale > 1.02) {
        zoomBadgeEl.textContent = `${imgScale.toFixed(1)}× · 초기화`;
        zoomBadgeEl.classList.remove('hidden');
      } else {
        zoomBadgeEl.classList.add('hidden');
      }
    }
  }

  function resetSpreadImgZoom() {
    imgScale = 1;
    imgTx = 0;
    imgTy = 0;
    applySpreadImgZoom();
  }

  if (el.spreadImg && el.spreadImg.parentElement) {
    const frame = el.spreadImg.parentElement;
    zoomBadgeEl = document.createElement('button');
    zoomBadgeEl.className = 'img-zoom-badge hidden';
    zoomBadgeEl.title = '원래 크기로 돌아가기';
    zoomBadgeEl.addEventListener('click', e => {
      e.stopPropagation();
      resetSpreadImgZoom();
    });
    frame.appendChild(zoomBadgeEl);

    let pinchStartDist = 0;
    let pinchStartScale = 1;
    let panStartX = 0;
    let panStartY = 0;
    let panOriginTx = 0;
    let panOriginTy = 0;
    let isPanning = false;
    let lastTapTime = 0;

    function getTouchDist(t1, t2) {
      return Math.hypot(t2.clientX - t1.clientX, t2.clientY - t1.clientY);
    }

    frame.addEventListener('touchstart', e => {
      if (e.touches.length === 2) {
        e.preventDefault();
        isPanning = false;
        pinchStartDist = getTouchDist(e.touches[0], e.touches[1]);
        pinchStartScale = imgScale;
      } else if (e.touches.length === 1) {
        const now = Date.now();
        if (now - lastTapTime < 280) {
          e.preventDefault();
          imgScale = imgScale > 1.05 ? 1 : 2.2;
          if (imgScale === 1) { imgTx = 0; imgTy = 0; }
          applySpreadImgZoom();
          lastTapTime = 0;
          return;
        }
        lastTapTime = now;
        if (imgScale > 1) {
          isPanning = true;
          panStartX = e.touches[0].clientX;
          panStartY = e.touches[0].clientY;
          panOriginTx = imgTx;
          panOriginTy = imgTy;
        }
      }
    }, { passive: false });

    frame.addEventListener('touchmove', e => {
      if (e.touches.length === 2 && pinchStartDist > 0) {
        e.preventDefault();
        const dist = getTouchDist(e.touches[0], e.touches[1]);
        imgScale = Math.max(1, Math.min(4, pinchStartScale * (dist / pinchStartDist)));
        applySpreadImgZoom();
      } else if (e.touches.length === 1 && isPanning && imgScale > 1) {
        e.preventDefault();
        imgTx = panOriginTx + (e.touches[0].clientX - panStartX);
        imgTy = panOriginTy + (e.touches[0].clientY - panStartY);
        applySpreadImgZoom();
      }
    }, { passive: false });

    frame.addEventListener('touchend', e => {
      if (e.touches.length < 2) pinchStartDist = 0;
      if (e.touches.length === 0) isPanning = false;
    }, { passive: true });

    // Laptop trackpad pinch (Ctrl+wheel) & double-click zoom
    frame.addEventListener('wheel', e => {
      if (!e.ctrlKey && !e.metaKey) return;
      e.preventDefault();
      const delta = e.deltaY < 0 ? 1.12 : 0.89;
      imgScale = Math.max(1, Math.min(4, imgScale * delta));
      applySpreadImgZoom();
    }, { passive: false });

    frame.addEventListener('dblclick', e => {
      e.preventDefault();
      imgScale = imgScale > 1.05 ? 1 : 2.2;
      if (imgScale === 1) { imgTx = 0; imgTy = 0; }
      applySpreadImgZoom();
    });

    // Mouse drag pan when zoomed on desktop
    let mouseDown = false;
    frame.addEventListener('mousedown', e => {
      if (imgScale <= 1) return;
      mouseDown = true;
      panStartX = e.clientX;
      panStartY = e.clientY;
      panOriginTx = imgTx;
      panOriginTy = imgTy;
      el.spreadImg.style.cursor = 'grabbing';
    });
    window.addEventListener('mousemove', e => {
      if (!mouseDown) return;
      imgTx = panOriginTx + (e.clientX - panStartX);
      imgTy = panOriginTy + (e.clientY - panStartY);
      applySpreadImgZoom();
    });
    window.addEventListener('mouseup', () => {
      if (!mouseDown) return;
      mouseDown = false;
      el.spreadImg.style.cursor = imgScale > 1 ? 'grab' : 'zoom-in';
    });
  }

  if (el.spreadBook) {
    let touchStartX = 0;
    let touchStartY = 0;
    el.spreadBook.addEventListener('touchstart', e => {
      if (e.touches.length !== 1 || imgScale > 1) return;
      touchStartX = e.changedTouches[0].clientX;
      touchStartY = e.changedTouches[0].clientY;
    }, { passive: true });
    el.spreadBook.addEventListener('touchend', e => {
      if (imgScale > 1 || e.touches.length > 0) return;
      const dx = e.changedTouches[0].clientX - touchStartX;
      const dy = e.changedTouches[0].clientY - touchStartY;
      // Only trigger horizontal page flip when swipe is clearly horizontal (not vertical text scrolling)
      if (Math.abs(dx) < 60 || Math.abs(dx) < Math.abs(dy) * 1.8) return;
      if (dx < 0 && state.currentScene < TOTAL_SCENES - 1) {
        state.currentScene += 1;
        renderSpreadScene(1);
      } else if (dx > 0 && state.currentScene > 0) {
        state.currentScene -= 1;
        renderSpreadScene(-1);
      }
    }, { passive: true });
  }

  if (el.btnIllust) {
    el.btnIllust.addEventListener('click', () => {
      state.showIllustrations = !state.showIllustrations;
      el.btnIllust.classList.toggle('active', state.showIllustrations);
      state.scrollRendered = false;
      el.scrollStage.innerHTML = '';
      if (state.mode === 'page') renderCurrentPage();
      else setMode('scroll');
      showToast(state.showIllustrations ? '장면 삽화를 표시합니다.' : '원문만 표시합니다.');
    });
  }

  function applyVocabMode() {
    document.body.classList.toggle('vocab-on', state.showVocab);
    if (el.btnVocab) el.btnVocab.classList.toggle('active', state.showVocab);
    if (!state.showVocab) hideVocabPopover();
    renderPageVocab(state.currentPage);
    if (state.mode === 'spread') renderSpreadScene(0);
  }

  if (el.btnVocab) {
    if (el.btnPron) el.btnPron.addEventListener('click', () => {
    state.showPron = !state.showPron;
    document.body.classList.toggle('hide-pron', !state.showPron);
    el.btnPron.classList.toggle('active', state.showPron);
    saveState();
    showToast(state.showPron ? '독음(루비) 표시 켜짐' : '독음(루비) 표시 꺼짐');
  });

  el.btnVocab.addEventListener('click', () => {
      state.showVocab = !state.showVocab;
      applyVocabMode();
      showToast(state.showVocab ? '단어 도움(클릭 뜻풀이·발음)을 켰습니다.' : '단어 도움을 껐습니다.');
    });
  }

  if (el.togglePageVocab) {
    el.togglePageVocab.addEventListener('click', () => {
      state.pageVocabOpen = !state.pageVocabOpen;
      renderPageVocab(state.currentPage);
    });
  }

  // Click on any highlighted vocab word in page or scroll view
  document.addEventListener('click', e => {
    const vw = e.target.closest('.vocab-word');
    if (vw && state.showVocab) {
      e.stopPropagation();
      showVocabPopover(vw, vw.dataset.v);
      return;
    }
    if (el.vocabPopover && !el.vocabPopover.contains(e.target)) {
      hideVocabPopover();
    }
  });

  if (el.btnCompare) el.btnCompare.addEventListener('click', () => {
    state.comparing = !state.comparing;
    renderCurrentPage();
  });
  if (el.btnCloseScan) el.btnCloseScan.addEventListener('click', () => {
    state.comparing = false;
    renderCurrentPage();
  });

  el.btnSettings.addEventListener('click', e => {
    e.stopPropagation();
    el.settingsPopover.classList.toggle('hidden');
  });
  document.addEventListener('click', e => {
    if (!el.settingsPopover.contains(e.target) && !el.btnSettings.contains(e.target)) {
      el.settingsPopover.classList.add('hidden');
    }
  });

  document.querySelectorAll('.theme-pill').forEach(btn => {
    btn.addEventListener('click', () => {
      state.theme = btn.dataset.themeVal;
      applyVisualSettings();
    });
  });

  el.fontRange.addEventListener('input', e => {
    state.fontSize = Number(e.target.value);
    applyVisualSettings();
  });
  el.fontDec.addEventListener('click', () => {
    state.fontSize = Math.max(12, state.fontSize - 2);
    applyVisualSettings();
  });
  el.fontInc.addEventListener('click', () => {
    state.fontSize = Math.min(70, state.fontSize + 2);
    applyVisualSettings();
  });

  el.lhRange.addEventListener('input', e => {
    state.lineHeight = Number(e.target.value);
    applyVisualSettings();
  });
  el.lhDec.addEventListener('click', () => {
    state.lineHeight = Math.max(1.35, +(state.lineHeight - 0.05).toFixed(2));
    applyVisualSettings();
  });
  el.lhInc.addEventListener('click', () => {
    state.lineHeight = Math.min(2.1, +(state.lineHeight + 0.05).toFixed(2));
    applyVisualSettings();
  });

  if (el.vsRange) {
    el.vsRange.addEventListener('input', e => {
      state.vocabScale = Number(e.target.value);
      applyVisualSettings();
    });
  }
  if (el.vsDec) {
    el.vsDec.addEventListener('click', () => {
      state.vocabScale = Math.max(0.8, +(state.vocabScale - 0.2).toFixed(1));
      applyVisualSettings();
    });
  }
  if (el.vsInc) {
    el.vsInc.addEventListener('click', () => {
      state.vocabScale = Math.min(8.0, +(state.vocabScale + 0.2).toFixed(1));
      applyVisualSettings();
    });
  }

  if (el.toggleScanBadge) el.toggleScanBadge.addEventListener('change', e => {
    state.showScanBadge = e.target.checked;
    applyVisualSettings();
  });

  el.btnPrev.addEventListener('click', () => goToPage(state.currentPage - 1));
  el.btnNext.addEventListener('click', () => goToPage(state.currentPage + 1));
  el.pageSlider.addEventListener('input', e => goToPage(Number(e.target.value)));
  el.pageInput.addEventListener('change', e => goToPage(Number(e.target.value)));

  el.btnBookmark.addEventListener('click', () => {
    const p = state.currentPage;
    const idx = state.bookmarks.indexOf(p);
    if (idx === -1) {
      state.bookmarks.push(p);
      showToast(`Page ${p} 북마크에 저장했습니다.`);
    } else {
      state.bookmarks.splice(idx, 1);
      showToast(`Page ${p} 북마크를 해제했습니다.`);
    }
    renderBookmarks();
    renderCurrentPage();
  });

  el.btnCopy.addEventListener('click', async () => {
    const idx = pageByPrinted.get(state.currentPage) ?? 0;
    const text = getPagePlainText(BOOK.pages[idx]);
    try {
      await navigator.clipboard.writeText(text);
      showToast(`Page ${state.currentPage} 원문을 복사했습니다.`);
    } catch (_) {
      showToast('클립보드 복사에 실패했습니다.');
    }
  });

  // Keyboard shortcuts
  document.addEventListener('keydown', e => {
    const tag = (e.target.tagName || '').toLowerCase();
    const isInput = tag === 'input' || tag === 'textarea';

    if (e.key === 'Escape') {
      closeSearch();
      closeDrawer();
      hideVocabPopover();
      el.settingsPopover.classList.add('hidden');
      if (document.body.classList.contains('fs-menu-open')) {
        document.body.classList.remove('fs-menu-open');
        if (el.fsMenuLabel) el.fsMenuLabel.textContent = '메뉴';
      } else if (typeof setFullscreenState === 'function' && isImmersiveFs) {
        setFullscreenState(false);
      }
      return;
    }

    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      openSearch();
      return;
    }

    if (isInput) return;

    if (state.mode === 'page') {
      if (e.key === 'ArrowRight' || e.key === 'PageDown') {
        e.preventDefault();
        goToPage(state.currentPage + 1);
      } else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {
        e.preventDefault();
        goToPage(state.currentPage - 1);
      }
    } else if (state.mode === 'spread') {
      if (e.key === 'ArrowRight' || e.key === 'PageDown' || e.key === ' ') {
        e.preventDefault();
        if (state.currentScene < TOTAL_SCENES - 1) {
          state.currentScene += 1;
          renderSpreadScene(1);
        }
      } else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {
        e.preventDefault();
        if (state.currentScene > 0) {
          state.currentScene -= 1;
          renderSpreadScene(-1);
        }
      }
    }
  });

  // Update progress bar on scroll mode
  window.addEventListener('scroll', () => {
    if (state.mode !== 'scroll') return;
    const scrollTop = window.scrollY;
    const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    el.progressFill.style.width = `${Math.min(100, (scrollTop / maxScroll) * 100)}%`;
  }, { passive: true });

  // Initial boot
  renderToc();
  renderBookmarks();
  applyVisualSettings();
  applyVocabMode();
  setMode(state.mode);
})();
