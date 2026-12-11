import re
from pathlib import Path

REF_DIR = Path(r"C:\Users\고보민\.gemini\antigravity\brain\6c3a1d66-b0cb-4f63-880e-0edefed65cfc\scratch\ref_reader")
ROOT = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\bellerophon-reader")

# ---------------------------------------------------------------------------
# 1. Adapt styles.css (add KEY badge + clean prose paragraph spacing + Aegean gold/blue accent)
# ---------------------------------------------------------------------------
styles = (REF_DIR / "styles.css").read_text(encoding="utf-8")
extra_css = """
/* === Bellerophon Reader Custom Extensions === */
.lvl-KEY {
  background: rgba(182, 138, 30, 0.22);
  color: #8A6108;
  border: 1px solid rgba(182, 138, 30, 0.45);
  font-weight: 700;
}
[data-theme="night"] .lvl-KEY {
  background: rgba(226, 185, 77, 0.22);
  color: #F8D97A;
  border-color: rgba(226, 185, 77, 0.45);
}
.verse-line.opening-line {
  font-family: 'Cormorant Garamond', var(--font-serif);
  font-size: 1.38em;
  font-weight: 700;
  letter-spacing: 0.01em;
  color: var(--accent);
  margin-bottom: 0.55em;
}
.scene-text .verse-line:not(.opening-line) {
  margin-bottom: 0.52em;
}
.spread-verse .verse-line:not(.opening-line) {
  margin-bottom: 0.58em;
}
.page-badge-sub {
  font-size: 0.78rem;
  color: var(--text-muted);
  margin-left: 8px;
}
"""
(ROOT / "styles.css").write_text(styles + "\n" + extra_css, encoding="utf-8")

# ---------------------------------------------------------------------------
# 2. Adapt app.js (storage key, LEVEL_LABELS with KEY, guard removed scan UI, Ch 1-11 text)
# ---------------------------------------------------------------------------
app_js = (REF_DIR / "app.js").read_text(encoding="utf-8")
app_js = app_js.replace("'lemon_trees_reader_v1'", "'bellerophon_reader_v1'")
app_js = app_js.replace(
    "const LEVEL_LABELS = { L1: 'L1 기초', L2: 'L2 핵심', L3: 'L3 심화', ES: '스페인어', PN: '고유명사' };",
    "const LEVEL_LABELS = { KEY: 'Words to Remember', L1: 'L1 기초', L2: 'L2 핵심', L3: 'L3 심화', PN: '신화 고유명사' };"
)
app_js = app_js.replace(
    "검색어를 입력하면 1–101페이지 전체에서 원문을 찾습니다.",
    "검색어를 입력하면 Chapter 1–11 전체에서 원문을 찾습니다."
)
# Guard optional scan elements safely
app_js = app_js.replace(
    "el.scanBadge.classList.remove('hidden');",
    "if (el.scanBadge) el.scanBadge.classList.remove('hidden');"
)
app_js = app_js.replace(
    "el.scanBadge.textContent = `스캔 순서 보정 · PDF p.${page.pdf_page}`;",
    "if (el.scanBadge) el.scanBadge.textContent = '';"
)
app_js = app_js.replace(
    "el.scanBadge.classList.add('hidden');",
    "if (el.scanBadge) el.scanBadge.classList.add('hidden');"
)
app_js = app_js.replace(
    "el.scanSheet.classList.remove('hidden');",
    "if (el.scanSheet) el.scanSheet.classList.remove('hidden');"
)
app_js = app_js.replace(
    "el.btnCompare.classList.add('active');",
    "if (el.btnCompare) el.btnCompare.classList.add('active');"
)
app_js = app_js.replace(
    "el.scanImgLabel.textContent = `원본 스캔 (PDF p.${page.pdf_page} → 인쇄 p.${page.printed_page})`;",
    "if (el.scanImgLabel) el.scanImgLabel.textContent = '';"
)
app_js = app_js.replace(
    "el.scanImg.src = getScanImagePath(page.pdf_page);",
    "if (el.scanImg) el.scanImg.src = '';"
)
app_js = app_js.replace(
    "el.scanSheet.classList.add('hidden');",
    "if (el.scanSheet) el.scanSheet.classList.add('hidden');"
)
app_js = app_js.replace(
    "el.btnCompare.classList.remove('active');",
    "if (el.btnCompare) el.btnCompare.classList.remove('active');"
)
app_js = app_js.replace(
    "el.btnCompare.classList.toggle('hidden', mode !== 'page');",
    "if (el.btnCompare) el.btnCompare.classList.toggle('hidden', mode !== 'page');"
)
app_js = app_js.replace(
    "el.toggleScanBadge.checked = state.showScanBadge;",
    "if (el.toggleScanBadge) el.toggleScanBadge.checked = state.showScanBadge;"
)
app_js = app_js.replace(
    "el.btnCompare.addEventListener('click', () => {",
    "if (el.btnCompare) el.btnCompare.addEventListener('click', () => {"
)
app_js = app_js.replace(
    "el.btnCloseScan.addEventListener('click', () => {",
    "if (el.btnCloseScan) el.btnCloseScan.addEventListener('click', () => {"
)
app_js = app_js.replace(
    "el.toggleScanBadge.addEventListener('change', e => {",
    "if (el.toggleScanBadge) el.toggleScanBadge.addEventListener('change', e => {"
)
(ROOT / "app.js").write_text(app_js, encoding="utf-8")

# ---------------------------------------------------------------------------
# 3. Write index.html (Full Landscape Reader UX + Topbar Navigation, NO scan compare)
# ---------------------------------------------------------------------------
index_html = """<!DOCTYPE html>
<html lang="en" data-theme="paper">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Bellerophon and the Flying Horse — Illustrated Reader</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,400;1,600&family=EB+Garamond:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&family=Inter:wght@400;500;600&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="styles.css" />
</head>
<body>
  <!-- Top Progress Bar -->
  <div class="progress-track" aria-hidden="true">
    <div class="progress-fill" id="progressFill"></div>
  </div>

  <!-- Floating Fullscreen Menu Toggle (visible only in fullscreen) -->
  <button class="fs-menu-fab hidden" id="btnFsMenu" title="메뉴 펼치기 / 접기" aria-label="전체화면 메뉴 토글">
    <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <line x1="3" y1="6" x2="21" y2="6" />
      <line x1="3" y1="12" x2="21" y2="12" />
      <line x1="3" y1="18" x2="21" y2="18" />
    </svg>
    <span id="fsMenuLabel">메뉴</span>
  </button>

  <!-- Header -->
  <header class="topbar" id="topbar">
    <div class="topbar-left">
      <button class="icon-btn" id="btnToc" title="목차 (Chapters 1–11)" aria-label="목차 열기">
        <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <line x1="3" y1="6" x2="21" y2="6" />
          <line x1="3" y1="12" x2="16" y2="12" />
          <line x1="3" y1="18" x2="19" y2="18" />
        </svg>
        <span class="btn-label">목차</span>
      </button>
      <button class="icon-btn" id="btnSearch" title="원문 검색 (Search)" aria-label="원문 검색 열기">
        <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="11" cy="11" r="7" />
          <line x1="20" y1="20" x2="16.2" y2="16.2" />
        </svg>
        <span class="btn-label">검색</span>
      </button>
      <a class="icon-btn" href="characters.html" title="캐릭터·크리처 일관성 시트 (9종 실사 + 키 비교)" style="text-decoration:none;">
        <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
          <circle cx="9" cy="7" r="4" />
          <path d="M23 21v-2a4 4 0 0 0-3-3.87" />
          <path d="M16 3.13a4 4 0 0 1 0 7.75" />
        </svg>
        <span class="btn-label">캐릭터</span>
      </a>
      <a class="icon-btn" href="backgrounds.html" title="배경 일관성 시트 (8대 로케이션)" style="text-decoration:none;">
        <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <rect x="3" y="3" width="18" height="18" rx="2" />
          <circle cx="8.5" cy="8.5" r="1.5" />
          <polyline points="21 15 16 10 5 21" />
        </svg>
        <span class="btn-label">배경</span>
      </a>
      <a class="icon-btn" href="vocabulary.html" title="단어장 (Words to Remember + 핵심 어휘 82개)" style="text-decoration:none;">
        <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" />
          <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" />
        </svg>
        <span class="btn-label">단어장</span>
      </a>
      <a class="icon-btn" href="activities.html" title="말하기 활동 (Let's Talk! 15문답 & 교훈)" style="text-decoration:none;">
        <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
        </svg>
        <span class="btn-label">말하기 활동</span>
      </a>
    </div>

    <div class="topbar-center">
      <div class="book-brand" id="bookBrand" title="첫 챕터로 이동">
        <span class="lemon-dot" aria-hidden="true">🪽</span>
        <span class="brand-title">Bellerophon &amp; Pegasus</span>
        <span class="brand-range">Ch. 1–11 · 250L</span>
      </div>
    </div>

    <div class="topbar-right">
      <div class="mode-switch" role="group" aria-label="읽기 모드">
        <button class="mode-btn active" id="modePage" data-mode="page" title="한 챕터씩 보기">페이지</button>
        <button class="mode-btn" id="modeSpread" data-mode="spread" title="가로모드 (좌: 실사 삽화 / 우: 원문)">가로모드</button>
        <button class="mode-btn" id="modeScroll" data-mode="scroll" title="전체 연속 스크롤 보기">스크롤</button>
      </div>

      <button class="icon-btn" id="btnFullscreen" title="전체화면 가로모드 전환" aria-label="전체화면 모드 토글">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <polyline points="15 3 21 3 21 9" />
          <polyline points="9 21 3 21 3 15" />
          <line x1="21" y1="3" x2="14" y2="10" />
          <line x1="3" y1="21" x2="10" y2="14" />
        </svg>
        <span class="btn-label" id="fullscreenLabel">전체화면</span>
      </button>

      <button class="icon-btn active" id="btnIllust" title="장면 삽화 표시 토글" aria-label="삽화 표시 토글">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <rect x="3" y="3" width="18" height="18" rx="2" />
          <circle cx="8.5" cy="8.5" r="1.5" />
          <polyline points="21 15 16 10 5 21" />
        </svg>
        <span class="btn-label">삽화</span>
      </button>

      <button class="icon-btn active" id="btnVocab" title="본문 단어 밑줄·클릭 뜻풀이 토글" aria-label="단어 도움 토글">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z" />
          <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z" />
        </svg>
        <span class="btn-label">단어 도움</span>
      </button>

      <button class="icon-btn" id="btnSettings" title="글꼴 및 테마 설정" aria-label="설정 열기">
        <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <path d="M4 7V4h16v3" />
          <path d="M9 20h6" />
          <path d="M12 4v16" />
        </svg>
        <span class="btn-label">보기 설정</span>
      </button>
    </div>
  </header>

  <!-- Sidebar Drawer (TOC & Bookmarks) -->
  <div class="drawer-backdrop" id="drawerBackdrop"></div>
  <aside class="drawer" id="tocDrawer" aria-label="목차 및 북마크">
    <div class="drawer-header">
      <div class="drawer-tabs">
        <button class="drawer-tab active" data-tab="toc" id="tabToc">목차 <span class="count-pill" id="tocCount">11</span></button>
        <button class="drawer-tab" data-tab="bookmarks" id="tabBookmarks">북마크 <span class="count-pill" id="bookmarkCount">0</span></button>
      </div>
      <button class="icon-btn close-btn" id="closeToc" aria-label="닫기">&times;</button>
    </div>
    <div class="drawer-filter" id="tocFilterWrap">
      <input type="text" id="tocFilter" placeholder="챕터 제목 또는 번호 필터..." autocomplete="off" />
    </div>
    <div class="drawer-body" id="tocList"></div>
    <div class="drawer-body hidden" id="bookmarkList"></div>
    <div class="drawer-footer">
      <div class="meta-note">
        Lexile 250L / AR 2.0 · American English · 11 Chapters · 48 Photorealistic Scenes
      </div>
    </div>
  </aside>

  <!-- Search Modal -->
  <div class="modal-backdrop" id="searchModal">
    <div class="modal-card" role="dialog" aria-modal="true" aria-label="원문 검색">
      <div class="modal-header">
        <div class="search-input-wrap">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="11" cy="11" r="7" />
            <line x1="20" y1="20" x2="16.2" y2="16.2" />
          </svg>
          <input type="text" id="searchInput" placeholder="영어 원문 검색 (예: Pegasus, Chimera, bridle, proud)..." autocomplete="off" />
          <button class="clear-search hidden" id="clearSearch" aria-label="검색어 지우기">&times;</button>
        </div>
        <button class="icon-btn close-btn" id="closeSearch" aria-label="검색 닫기">&times;</button>
      </div>
      <div class="search-meta" id="searchMeta">검색어를 입력하면 Chapter 1–11 전체에서 원문을 찾습니다.</div>
      <div class="search-results" id="searchResults"></div>
    </div>
  </div>

  <!-- Settings Popover -->
  <div class="settings-popover hidden" id="settingsPopover" role="dialog" aria-label="보기 설정">
    <div class="setting-group">
      <label class="setting-label">배경 테마</label>
      <div class="theme-pills">
        <button class="theme-pill" data-theme-val="paper"><span class="swatch swatch-paper"></span>페이퍼</button>
        <button class="theme-pill" data-theme-val="sepia"><span class="swatch swatch-sepia"></span>세피아</button>
        <button class="theme-pill" data-theme-val="night"><span class="swatch swatch-night"></span>다크</button>
      </div>
    </div>

    <div class="setting-group">
      <label class="setting-label">글자 크기 <span id="fontSizeVal">16pt</span></label>
      <div class="stepper">
        <button id="fontDec" aria-label="글자 작게">A-</button>
        <input type="range" id="fontRange" min="12" max="70" step="1" value="16" />
        <button id="fontInc" aria-label="글자 크게">A+</button>
      </div>
    </div>

    <div class="setting-group">
      <label class="setting-label">줄 간격 <span id="lineHeightVal">1.65</span></label>
      <div class="stepper">
        <button id="lhDec" aria-label="줄 간격 좁게">-</button>
        <input type="range" id="lhRange" min="1.35" max="2.1" step="0.05" value="1.65" />
        <button id="lhInc" aria-label="줄 간격 넓게">+</button>
      </div>
    </div>

    <div class="setting-group">
      <label class="setting-label">단어카드 크기 <span id="vocabScaleVal">1.0×</span></label>
      <div class="stepper">
        <button id="vsDec" aria-label="단어카드 작게">-</button>
        <input type="range" id="vsRange" min="0.8" max="8.0" step="0.2" value="1.0" />
        <button id="vsInc" aria-label="단어카드 크게">+</button>
      </div>
    </div>
  </div>

  <!-- Main Reader Workspace -->
  <main class="reader-main" id="readerMain">
    <!-- Single Page (Chapter) View -->
    <section class="page-stage" id="pageStage">
      <div class="book-spread" id="bookSpread">
        <article class="book-sheet" id="bookSheet" aria-live="polite">
          <div class="sheet-toolbar">
            <div class="sheet-meta-left">
              <span class="page-badge" id="pageBadge">Ch. 1</span>
              <span class="page-badge-sub">Be Brave, Be Kind, and Never Be Too Proud</span>
            </div>
            <div class="sheet-meta-right">
              <button class="mini-btn" id="btnBookmark" title="이 챕터 북마크">
                <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z" />
                </svg>
              </button>
              <button class="mini-btn" id="btnCopy" title="이 챕터 원문 복사">
                <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="9" y="9" width="13" height="13" rx="2" />
                  <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" />
                </svg>
              </button>
            </div>
          </div>

          <div class="verse-container" id="verseContainer"></div>

          <footer class="sheet-folio" id="sheetFolio">1</footer>
        </article>
      </div>

      <!-- Page Navigation Bar -->
      <nav class="page-nav" aria-label="챕터 이동">
        <button class="nav-btn" id="btnPrev" aria-label="이전 챕터">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="15 18 9 12 15 6" />
          </svg>
          <span>이전</span>
        </button>

        <div class="page-jumper">
          <input type="number" id="pageInput" min="1" max="11" value="1" aria-label="챕터 번호 입력" />
          <span class="page-total">/ 11</span>
          <input type="range" id="pageSlider" min="1" max="11" value="1" aria-label="챕터 슬라이더" />
        </div>

        <button class="nav-btn" id="btnNext" aria-label="다음 챕터">
          <span>다음</span>
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="9 18 15 12 9 6" />
          </svg>
        </button>
      </nav>
    </section>

    <!-- Landscape Picture-Book Spread View -->
    <section class="spread-stage hidden" id="spreadStage" aria-label="가로모드 그림책 보기">
      <div class="spread-shell">
        <button class="spread-arrow spread-arrow-left" id="spreadPrev" aria-label="이전 장면" title="이전 장면 (←)">
          <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="15 18 9 12 15 6" />
          </svg>
        </button>

        <div class="spread-book" id="spreadBook">
          <div class="spread-left">
            <div class="spread-img-frame">
              <img id="spreadImg" alt="장면 실사 삽화" />
            </div>
            <div class="spread-left-meta">
              <span class="spread-section-name" id="spreadSection"></span>
              <span class="spread-scene-counter" id="spreadCounter">Scene 1 / 48</span>
            </div>
          </div>

          <div class="spread-spine" aria-hidden="true"></div>

          <div class="spread-right">
            <div class="spread-right-head">
              <span class="page-badge" id="spreadPageBadge">Ch. 1</span>
              <div class="sheet-meta-right">
                <button class="mini-btn" id="spreadBookmark" title="이 챕터 북마크">
                  <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z" />
                  </svg>
                </button>
                <button class="mini-btn" id="spreadCopy" title="이 장면 원문 복사">
                  <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                    <rect x="9" y="9" width="13" height="13" rx="2" />
                    <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" />
                  </svg>
                </button>
              </div>
            </div>

            <div class="spread-verse-wrap">
              <div class="verse-container spread-verse" id="spreadVerse"></div>
            </div>

            <div class="spread-right-foot">
              <span class="spread-foot-hint">단어를 클릭하면 영영 뜻풀이와 한국어 뜻·발음이 표시됩니다</span>
              <div class="spread-folio" id="spreadFolio">1</div>
            </div>
          </div>
        </div>

        <button class="spread-arrow spread-arrow-right" id="spreadNext" aria-label="다음 장면" title="다음 장면 (→ / Space)">
          <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="9 18 15 12 9 6" />
          </svg>
        </button>
      </div>

      <nav class="spread-nav" aria-label="장면 이동">
        <div class="spread-nav-left">
          <span class="spread-hint">← / → 또는 Space로 넘기기 · 좌측 삽화 핀치줌·더블클릭 확대</span>
        </div>
        <div class="page-jumper">
          <span class="page-total">Scene</span>
          <input type="number" id="spreadInput" min="1" max="48" value="1" aria-label="장면 번호 입력" />
          <span class="page-total">/ 48</span>
          <input type="range" id="spreadSlider" min="1" max="48" value="1" aria-label="장면 슬라이더" />
        </div>
      </nav>
    </section>

    <!-- Continuous Scroll View -->
    <section class="scroll-stage hidden" id="scrollStage" aria-label="연속 스크롤 읽기"></section>
  </main>

  <!-- Floating Word Definition Tooltip -->
  <div class="vocab-popover hidden" id="vocabPopover" role="dialog" aria-label="단어 뜻풀이"></div>

  <!-- Toast Notification -->
  <div class="toast" id="toast" role="status" aria-live="polite"></div>

  <script src="data/book_data.js"></script>
  <script src="data/scenes_data.js"></script>
  <script src="data/illustrations_manifest.js"></script>
  <script src="data/vocab_data.js"></script>
  <script src="app.js"></script>
</body>
</html>
"""
(ROOT / "index.html").write_text(index_html, encoding="utf-8")

# ---------------------------------------------------------------------------
# Shared Subpage Theme/Header Helper CSS
# ---------------------------------------------------------------------------
SUBPAGE_BASE_CSS = """
  :root {
    --font-serif: 'Cormorant Garamond', 'EB Garamond', Georgia, serif;
    --font-ui: 'Inter', -apple-system, BlinkMacSystemFont, 'Malgun Gothic', sans-serif;
    --bg: #F3EFE6; --card: #FCF9F2; --top: rgba(252,249,242,0.94);
    --text: #221E18; --muted: #6D6559; --accent: #B68A1E; --accent-soft: rgba(182,138,30,0.14);
    --border: rgba(45,38,28,0.12); --shadow: 0 10px 28px rgba(34,28,18,0.07);
  }
  [data-theme="sepia"] {
    --bg: #E8DCC5; --card: #F3E9D6; --top: rgba(243,233,214,0.94);
    --text: #2F2417; --muted: #6C5840; --accent: #9E6E1E; --border: rgba(65,45,22,0.15);
  }
  [data-theme="night"] {
    --bg: #121417; --card: #1A1D21; --top: rgba(24,27,32,0.94);
    --text: #E7E1D6; --muted: #A39D92; --accent: #E2B94D; --accent-soft: rgba(226,185,77,0.16);
    --border: rgba(255,250,240,0.11); --shadow: 0 12px 34px rgba(0,0,0,0.45);
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--text); font-family: var(--font-ui); line-height: 1.55; }
  .sub-top {
    position: sticky; top: 0; z-index: 50; background: var(--top); backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--border); padding: 10px 20px;
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  }
  .sub-nav { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .nav-pill {
    text-decoration: none; color: var(--text); font-size: 0.86rem; font-weight: 500;
    padding: 6px 12px; border-radius: 999px; border: 1px solid transparent; transition: all 0.16s ease;
  }
  .nav-pill:hover { background: var(--accent-soft); }
  .nav-pill.active { background: var(--accent); color: #fff; font-weight: 600; }
  .theme-switch { display: flex; gap: 4px; }
  .theme-btn {
    border: 1px solid var(--border); background: var(--card); color: var(--text);
    padding: 5px 10px; border-radius: 8px; cursor: pointer; font-size: 0.8rem;
  }
  .theme-btn.active { border-color: var(--accent); background: var(--accent-soft); font-weight: 600; }
  .wrap { max-width: 1240px; margin: 0 auto; padding: 26px 20px 64px; }
  .hero { margin-bottom: 22px; }
  .hero h1 { font-family: var(--font-serif); font-size: clamp(1.75rem, 3vw, 2.4rem); margin: 0 0 6px; }
  .hero p { margin: 0; color: var(--muted); font-size: 0.95rem; }
  .tabs { display: flex; gap: 8px; flex-wrap: wrap; margin: 18px 0; }
  .tab-btn {
    border: 1px solid var(--border); background: var(--card); color: var(--text);
    padding: 8px 16px; border-radius: 999px; cursor: pointer; font-size: 0.88rem; font-weight: 500;
  }
  .tab-btn.active { background: var(--accent); color: #fff; border-color: var(--accent); }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 20px; }
  .card {
    background: var(--card); border: 1px solid var(--border); border-radius: 16px;
    overflow: hidden; box-shadow: var(--shadow); display: flex; flex-direction: column;
  }
  .card-img-wrap { aspect-ratio: 16 / 9; background: #202327; overflow: hidden; cursor: zoom-in; }
  .card-img-wrap img { width: 100%; height: 100%; object-fit: cover; display: block; transition: transform 0.25s ease; }
  .card-img-wrap:hover img { transform: scale(1.02); }
  .card-body { padding: 16px 18px 18px; display: flex; flex-direction: column; gap: 8px; flex: 1; }
  .card-title { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; }
  .card-title h3 { margin: 0; font-size: 1.12rem; }
  .badge { font-size: 0.76rem; padding: 3px 9px; border-radius: 999px; background: var(--accent-soft); color: var(--accent); font-weight: 600; }
  .meta-line { font-size: 0.86rem; color: var(--muted); }
  .evidence { font-size: 0.82rem; color: var(--muted); border-left: 3px solid var(--accent); padding-left: 10px; }
  .page-links { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 2px; }
  .page-chip {
    text-decoration: none; font-size: 0.76rem; padding: 3px 8px; border-radius: 6px;
    border: 1px solid var(--border); color: var(--text); background: var(--bg);
  }
  .page-chip:hover { border-color: var(--accent); color: var(--accent); }
  .copy-btn {
    margin-top: auto; align-self: flex-start; border: 1px solid var(--border); background: var(--bg);
    color: var(--text); padding: 6px 12px; border-radius: 8px; cursor: pointer; font-size: 0.8rem; font-weight: 500;
  }
  .copy-btn:hover { border-color: var(--accent); color: var(--accent); }
  .lightbox {
    position: fixed; inset: 0; background: rgba(0,0,0,0.88); z-index: 200;
    display: none; align-items: center; justify-content: center; padding: 20px; cursor: zoom-out;
  }
  .lightbox.open { display: flex; }
  .lightbox img { max-width: 96vw; max-height: 92vh; border-radius: 10px; box-shadow: 0 20px 60px rgba(0,0,0,0.6); }
  .toast {
    position: fixed; bottom: 22px; left: 50%; transform: translateX(-50%) translateY(20px);
    background: #221E18; color: #fff; padding: 9px 18px; border-radius: 999px; font-size: 0.86rem;
    opacity: 0; pointer-events: none; transition: all 0.2s ease; z-index: 300;
  }
  .toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }
"""

THEME_SYNC_JS = """
  const STORAGE_KEY = 'bellerophon_reader_v1';
  function getSavedState() { try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}'); } catch { return {}; } }
  function applyTheme(t) {
    document.documentElement.setAttribute('data-theme', t);
    document.querySelectorAll('.theme-btn').forEach(b => b.classList.toggle('active', b.dataset.t === t));
    const s = getSavedState(); s.theme = t;
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(s)); } catch {}
  }
  applyTheme(getSavedState().theme || 'paper');
  document.querySelectorAll('.theme-btn').forEach(b => b.addEventListener('click', () => applyTheme(b.dataset.t)));
  function showToast(msg) {
    const t = document.getElementById('toast');
    t.textContent = msg; t.classList.add('show');
    setTimeout(() => t.classList.remove('show'), 2200);
  }
  function openLightbox(src) {
    const lb = document.getElementById('lightbox');
    document.getElementById('lbImg').src = src;
    lb.classList.add('open');
  }
  const lb = document.getElementById('lightbox');
  if (lb) lb.addEventListener('click', () => lb.classList.remove('open'));
"""

def sub_header(active_page: str) -> str:
    links = [
        ("index.html", "📖 본문 리더"),
        ("characters.html", "캐릭터 (9)"),
        ("backgrounds.html", "배경 (8)"),
        ("vocabulary.html", "단어장 (82)"),
        ("activities.html", "말하기 활동"),
    ]
    nav_html = "\n".join(
        f'<a class="nav-pill{" active" if href == active_page else ""}" href="{href}">{label}</a>'
        for href, label in links
    )
    return f"""
  <header class="sub-top">
    <nav class="sub-nav">{nav_html}</nav>
    <div class="theme-switch">
      <button class="theme-btn" data-t="paper">페이퍼</button>
      <button class="theme-btn" data-t="sepia">세피아</button>
      <button class="theme-btn" data-t="night">다크</button>
    </div>
  </header>"""

# ---------------------------------------------------------------------------
# 4. Write characters.html (Individual Sheets + Height/Scale Lineups + cm Bar Chart)
# ---------------------------------------------------------------------------
characters_html = f"""<!DOCTYPE html>
<html lang="ko" data-theme="paper">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>캐릭터·크리처 일관성 시트 — Bellerophon and the Flying Horse</title>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>
  {SUBPAGE_BASE_CSS}
  .scale-chart {{ background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 20px; margin-top: 22px; box-shadow: var(--shadow); }}
  .scale-row {{ display: grid; grid-template-columns: 160px 1fr 70px; align-items: center; gap: 12px; margin: 10px 0; font-size: 0.88rem; }}
  .bar-track {{ height: 14px; background: var(--bg); border-radius: 999px; overflow: hidden; }}
  .bar-fill {{ height: 100%; background: linear-gradient(90deg, var(--accent), #D8A73B); border-radius: 999px; }}
  .hidden {{ display: none !important; }}
  </style>
</head>
<body>
  {sub_header("characters.html")}
  <main class="wrap">
    <section class="hero">
      <h1>캐릭터 · 크리처 일관성 시트 (실사 고정)</h1>
      <p>35mm Kodak 가족용 판타지 실사 톤(PG)으로 고정된 9개체 단독 턴어라운드 시트 및 2종 신장·체격 비교 라인업입니다. 이미지를 클릭하면 고해상도로 확대됩니다.</p>
    </section>

    <div class="tabs">
      <button class="tab-btn active" id="viewIndividual">인물·크리처 시트 (9)</button>
      <button class="tab-btn" id="viewHeight">키 · 체격 비교 시트 (2)</button>
    </div>

    <div id="individualSection">
      <div class="tabs" id="groupFilters"></div>
      <div class="grid" id="charGrid"></div>
    </div>

    <div id="heightSection" class="hidden">
      <div class="grid" id="heightGrid" style="grid-template-columns: repeat(auto-fill, minmax(480px, 1fr));"></div>
      <div class="scale-chart" id="scaleChart"></div>
    </div>
  </main>

  <div class="lightbox" id="lightbox"><img id="lbImg" alt="확대 보기" /></div>
  <div class="toast" id="toast"></div>

  <script src="data/characters_data.js"></script>
  <script>
  {THEME_SYNC_JS}
  const DATA = window.CHARACTERS_DATA;
  let currentGroup = 'all';

  const groups = [
    {{ id: 'all', label: '전체 (' + DATA.characters.length + ')' }},
    {{ id: 'hero', label: '주인공 & 동료' }},
    {{ id: 'royalty', label: '왕실 인물' }},
    {{ id: 'gods', label: '올림포스의 신들' }},
    {{ id: 'monster', label: '신화 속 괴물' }},
    {{ id: 'modern', label: 'Ch 11 현대 일상' }}
  ];

  function renderFilters() {{
    const wrap = document.getElementById('groupFilters');
    wrap.innerHTML = groups.map(g =>
      `<button class="tab-btn ${{currentGroup === g.id ? 'active' : ''}}" data-g="${{g.id}}">${{g.label}}</button>`
    ).join('');
    wrap.querySelectorAll('button').forEach(b => b.addEventListener('click', () => {{
      currentGroup = b.dataset.g;
      renderFilters();
      renderChars();
    }}));
  }}

  function renderChars() {{
    const list = currentGroup === 'all' ? DATA.characters : DATA.characters.filter(c => c.group === currentGroup);
    document.getElementById('charGrid').innerHTML = list.map(c => `
      <article class="card">
        <div class="card-img-wrap" onclick="openLightbox('${{c.sheet}}')">
          <img src="${{c.sheet}}" alt="${{c.name}} turnaround sheet" loading="lazy" />
        </div>
        <div class="card-body">
          <div class="card-title">
            <h3>${{c.name}} <span style="font-weight:400;color:var(--muted);font-size:0.9rem;">${{c.koreanName}}</span></h3>
            <span class="badge">${{c.isCreature ? '어깨 ' + c.heightCm + 'cm' : c.heightCm + 'cm'}}</span>
          </div>
          <div class="meta-line"><strong>${{c.role}}</strong> · ${{c.groupLabel}}</div>
          <div class="meta-line">${{c.visual}}</div>
          <div class="evidence">${{c.evidence}}</div>
          <div class="page-links">
            ${{c.pages.map(p => `<a class="page-chip" href="index.html#page=${{p}}">Ch.${{p}}</a>`).join('')}}
          </div>
          <button class="copy-btn" data-prompt="${{encodeURIComponent(c.prompt)}}">영문 일관성 프롬프트 복사</button>
        </div>
      </article>
    `).join('');
    document.querySelectorAll('.copy-btn').forEach(btn => btn.addEventListener('click', () => {{
      navigator.clipboard.writeText(decodeURIComponent(btn.dataset.prompt));
      showToast('영문 일관성 토큰이 복사되었습니다.');
    }}));
  }}

  function renderHeights() {{
    document.getElementById('heightGrid').innerHTML = DATA.heightSheets.map(h => `
      <article class="card">
        <div class="card-img-wrap" onclick="openLightbox('${{h.path}}')">
          <img src="${{h.path}}" alt="${{h.title}}" loading="lazy" />
        </div>
        <div class="card-body">
          <h3 style="margin:0;">${{h.title}}</h3>
          <div class="meta-line">${{h.lineup}}</div>
        </div>
      </article>
    `).join('');

    const sorted = [...DATA.characters].sort((a, b) => b.heightCm - a.heightCm);
    const maxCm = sorted[0].heightCm;
    document.getElementById('scaleChart').innerHTML =
      '<h3 style="margin:0 0 12px;">신장 · 어깨높이 비교 스케일 (cm)</h3>' +
      sorted.map(c => `
        <div class="scale-row">
          <div><strong>${{c.name}}</strong> <span style="color:var(--muted);font-size:0.78rem;">${{c.isCreature ? '(어깨)' : ''}}</span></div>
          <div class="bar-track"><div class="bar-fill" style="width:${{Math.round(c.heightCm / maxCm * 100)}}%"></div></div>
          <div style="text-align:right;font-weight:600;">${{c.heightCm}} cm</div>
        </div>
      `).join('');
  }}

  document.getElementById('viewIndividual').addEventListener('click', () => {{
    document.getElementById('viewIndividual').classList.add('active');
    document.getElementById('viewHeight').classList.remove('active');
    document.getElementById('individualSection').classList.remove('hidden');
    document.getElementById('heightSection').classList.add('hidden');
  }});
  document.getElementById('viewHeight').addEventListener('click', () => {{
    document.getElementById('viewHeight').classList.add('active');
    document.getElementById('viewIndividual').classList.remove('active');
    document.getElementById('heightSection').classList.remove('hidden');
    document.getElementById('individualSection').classList.add('hidden');
  }});

  renderFilters();
  renderChars();
  renderHeights();
  </script>
</body>
</html>
"""
(ROOT / "characters.html").write_text(characters_html, encoding="utf-8")

# ---------------------------------------------------------------------------
# 5. Write backgrounds.html (8 4-view location sheets)
# ---------------------------------------------------------------------------
backgrounds_html = f"""<!DOCTYPE html>
<html lang="ko" data-theme="paper">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>배경 일관성 시트 — Bellerophon and the Flying Horse</title>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>{SUBPAGE_BASE_CSS}</style>
</head>
<body>
  {sub_header("backgrounds.html")}
  <main class="wrap">
    <section class="hero">
      <h1>배경 일관성 시트 (8대 핵심 로케이션)</h1>
      <p>고대 코린트 해안부터 리키아 왕궁, 페이레네 샘, 올림포스 구름, Ch 11 현대 학교·공원까지 4뷰 실사 로케이션 레퍼런스입니다.</p>
    </section>
    <div class="grid" id="bgGrid"></div>
  </main>
  <div class="lightbox" id="lightbox"><img id="lbImg" alt="확대 보기" /></div>
  <div class="toast" id="toast"></div>

  <script src="data/backgrounds_data.js"></script>
  <script>
  {THEME_SYNC_JS}
  const BGS = window.BACKGROUNDS_DATA.backgrounds;
  document.getElementById('bgGrid').innerHTML = BGS.map(b => `
    <article class="card">
      <div class="card-img-wrap" onclick="openLightbox('${{b.sheet}}')">
        <img src="${{b.sheet}}" alt="${{b.name}} 4-view sheet" loading="lazy" />
      </div>
      <div class="card-body">
        <div class="card-title">
          <h3>${{b.koreanName}}</h3>
          <span class="badge">${{b.name}}</span>
        </div>
        <div class="meta-line">${{b.desc}}</div>
        <div class="page-links">
          ${{b.pages.map(p => `<a class="page-chip" href="index.html#page=${{p}}">Ch.${{p}}</a>`).join('')}}
        </div>
        <button class="copy-btn" data-prompt="${{encodeURIComponent(b.token)}}">영문 배경 토큰 복사</button>
      </div>
    </article>
  `).join('');
  document.querySelectorAll('.copy-btn').forEach(btn => btn.addEventListener('click', () => {{
    navigator.clipboard.writeText(decodeURIComponent(btn.dataset.prompt));
    showToast('영문 배경 토큰이 복사되었습니다.');
  }}));
  </script>
</body>
</html>
"""
(ROOT / "backgrounds.html").write_text(backgrounds_html, encoding="utf-8")

# ---------------------------------------------------------------------------
# 6. Write vocabulary.html (Words to Remember + Expanded 82 Words)
# ---------------------------------------------------------------------------
vocabulary_html = f"""<!DOCTYPE html>
<html lang="ko" data-theme="paper">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>단어장 — Bellerophon and the Flying Horse</title>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>
  {SUBPAGE_BASE_CSS}
  .search-bar {{ display: flex; gap: 10px; flex-wrap: wrap; margin: 16px 0; }}
  .search-bar input {{
    flex: 1; min-width: 220px; padding: 10px 14px; border-radius: 10px;
    border: 1px solid var(--border); background: var(--card); color: var(--text); font-size: 0.94rem;
  }}
  .v-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 14px; }}
  .v-card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 14px;
    padding: 15px 16px; box-shadow: var(--shadow); display: flex; flex-direction: column; gap: 6px;
  }}
  .v-card.is-key {{ border-color: var(--accent); }}
  .v-head {{ display: flex; align-items: baseline; justify-content: space-between; gap: 8px; }}
  .v-word {{ font-size: 1.18rem; font-weight: 700; }}
  .v-pron {{ font-size: 0.8rem; color: var(--muted); }}
  .v-ko {{ font-size: 0.96rem; font-weight: 600; color: var(--accent); }}
  .v-en {{ font-size: 0.86rem; color: var(--muted); }}
  </style>
</head>
<body>
  {sub_header("vocabulary.html")}
  <main class="wrap">
    <section class="hero">
      <h1>단어장 · Words to Remember &amp; 핵심 어휘</h1>
      <p>원문의 <strong>Words to Remember 12단어</strong>와 본문 주요 초등 어휘·신화 고유명사 총 82개를 영영 Easy Meaning · 한국어 뜻 · 발음과 함께 정리했습니다.</p>
    </section>

    <div class="search-bar">
      <input type="text" id="vSearch" placeholder="영어 단어 또는 한국어 뜻 검색..." autocomplete="off" />
    </div>
    <div class="tabs" id="vFilters"></div>
    <div class="v-grid" id="vGrid"></div>
  </main>
  <div class="toast" id="toast"></div>

  <script src="data/vocab_data.js"></script>
  <script>
  {THEME_SYNC_JS}
  const ALL = Object.values(window.VOCAB_DATA.dict);
  const ORDER = {{ KEY: 0, PN: 1, L2: 2, L1: 3 }};
  ALL.sort((a, b) => (ORDER[a.level] ?? 9) - (ORDER[b.level] ?? 9) || a.w.localeCompare(b.w));

  const LABELS = {{ all: '전체', KEY: 'Words to Remember', PN: '신화 고유명사', L2: 'L2 핵심', L1: 'L1 기초' }};
  let curLvl = 'all';

  function renderFilters() {{
    const keys = ['all', 'KEY', 'PN', 'L2', 'L1'];
    document.getElementById('vFilters').innerHTML = keys.map(k => {{
      const cnt = k === 'all' ? ALL.length : ALL.filter(x => x.level === k).length;
      return `<button class="tab-btn ${{curLvl === k ? 'active' : ''}}" data-l="${{k}}">${{LABELS[k]}} (${{cnt}})</button>`;
    }}).join('');
    document.querySelectorAll('#vFilters button').forEach(b => b.addEventListener('click', () => {{
      curLvl = b.dataset.l;
      renderFilters();
      renderList();
    }}));
  }}

  function renderList() {{
    const q = document.getElementById('vSearch').value.trim().toLowerCase();
    const list = ALL.filter(v => {{
      if (curLvl !== 'all' && v.level !== curLvl) return false;
      if (!q) return true;
      return v.w.includes(q) || v.ko.toLowerCase().includes(q) || v.en.toLowerCase().includes(q);
    }});
    document.getElementById('vGrid').innerHTML = list.map(v => `
      <article class="v-card ${{v.level === 'KEY' ? 'is-key' : ''}}">
        <div class="v-head">
          <div><span class="v-word">${{v.display}}</span> <span class="v-pron">${{v.pos}} ${{v.pron ? '[' + v.pron + ']' : ''}}</span></div>
          <span class="badge">${{LABELS[v.level] || v.level}}</span>
        </div>
        <div class="v-ko">${{v.ko}}</div>
        <div class="v-en">${{v.en}}</div>
        <div class="page-links">
          ${{(v.pages || []).map(p => `<a class="page-chip" href="index.html#page=${{p}}">Ch.${{p}}</a>`).join('')}}
        </div>
      </article>
    `).join('');
  }}

  document.getElementById('vSearch').addEventListener('input', renderList);
  renderFilters();
  renderList();
  </script>
</body>
</html>
"""
(ROOT / "vocabulary.html").write_text(vocabulary_html, encoding="utf-8")

# ---------------------------------------------------------------------------
# 7. Write activities.html (Let's Talk! 15 Interactive Q&A Cards + Remember the Lesson)
# ---------------------------------------------------------------------------
activities_html = f"""<!DOCTYPE html>
<html lang="ko" data-theme="paper">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>말하기 활동 — Let's Talk! &amp; Remember the Lesson</title>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=EB+Garamond:wght@500;600&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>
  {SUBPAGE_BASE_CSS}
  .lesson-banner {{
    background: var(--card); border: 1px solid var(--accent); border-radius: 18px;
    padding: 22px 24px; margin-bottom: 28px; box-shadow: var(--shadow);
  }}
  .lesson-banner h2 {{ font-family: var(--font-serif); margin: 0 0 14px; font-size: 1.55rem; color: var(--accent); }}
  .lesson-list {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; }}
  .lesson-item {{
    background: var(--bg); border: 1px solid var(--border); border-radius: 12px;
    padding: 12px 14px; font-family: 'EB Garamond', Georgia, serif; font-size: 1.12rem; font-weight: 600;
  }}
  .talk-controls {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; margin-bottom: 16px; }}
  .qa-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 14px; }}
  .qa-card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 14px;
    padding: 16px 18px; box-shadow: var(--shadow); cursor: pointer; transition: border-color 0.16s ease, transform 0.16s ease;
  }}
  .qa-card:hover {{ border-color: var(--accent); transform: translateY(-2px); }}
  .qa-num {{ font-size: 0.76rem; font-weight: 700; color: var(--accent); letter-spacing: 0.04em; }}
  .qa-q {{ font-family: 'EB Garamond', Georgia, serif; font-size: 1.24rem; font-weight: 600; margin: 6px 0 10px; }}
  .qa-hint {{ font-size: 0.8rem; color: var(--muted); }}
  .qa-a {{
    margin-top: 10px; padding: 10px 12px; border-radius: 10px;
    background: var(--accent-soft); font-family: 'EB Garamond', Georgia, serif; font-size: 1.12rem;
    display: none;
  }}
  .qa-card.open .qa-a {{ display: block; }}
  .qa-card.open .qa-hint {{ display: none; }}
  </style>
</head>
<body>
  {sub_header("activities.html")}
  <main class="wrap">
    <section class="hero">
      <h1>Let's Talk! &amp; Remember the Lesson</h1>
      <p>교사와 어린이가 함께 이야기 나누는 15개의 스몰토크 질문 카드와 이야기의 5가지 핵심 교훈입니다. 질문 카드를 클릭하면 모범 답안(Sample Answer)이 열립니다.</p>
    </section>

    <section class="lesson-banner">
      <h2>Remember the Lesson</h2>
      <div class="lesson-list" id="lessonList"></div>
    </section>

    <div class="talk-controls">
      <h2 style="font-family:var(--font-serif);margin:0;font-size:1.55rem;">Small Talk Questions (15)</h2>
      <div style="display:flex;gap:8px;">
        <button class="tab-btn" id="btnShowAll">모범답안 전체 보기</button>
        <button class="tab-btn" id="btnHideAll">모범답안 전체 숨기기</button>
      </div>
    </div>
    <div class="qa-grid" id="qaGrid"></div>
  </main>
  <div class="toast" id="toast"></div>

  <script src="data/activities_data.js"></script>
  <script>
  {THEME_SYNC_JS}
  const ACT = window.ACTIVITIES_DATA;
  document.getElementById('lessonList').innerHTML = ACT.lessons.map((l, i) =>
    `<div class="lesson-item">${{i + 1}}. ${{l}}</div>`
  ).join('');

  document.getElementById('qaGrid').innerHTML = ACT.talkQuestions.map(q => `
    <article class="qa-card" onclick="this.classList.toggle('open')">
      <div class="qa-num">QUESTION ${{String(q.no).padStart(2, '0')}}</div>
      <div class="qa-q">${{q.question}}</div>
      <div class="qa-hint">클릭해서 Sample Answer 보기 ▾</div>
      <div class="qa-a"><strong>Sample Answer:</strong> ${{q.sample_answer}}</div>
    </article>
  `).join('');

  document.getElementById('btnShowAll').addEventListener('click', () =>
    document.querySelectorAll('.qa-card').forEach(c => c.classList.add('open'))
  );
  document.getElementById('btnHideAll').addEventListener('click', () =>
    document.querySelectorAll('.qa-card').forEach(c => c.classList.remove('open'))
  );
  </script>
</body>
</html>
"""
(ROOT / "activities.html").write_text(activities_html, encoding="utf-8")

print("Built all 7 web files cleanly in", ROOT)
