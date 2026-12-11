(() => {
  'use strict';

  const ED_KEY = 'bellerophon_audio_edition_v1';
  const SPEED_KEY = 'bellerophon_audio_speed_v1';
  const WORD_RE = /[A-Za-z0-9]+(?:['’][A-Za-z0-9]+)*/g;

  let editions = [];
  let catalogs = {}; // key -> catalog.json
  let timingCache = {}; // `${edKey}_${ch}` -> timing.json
  let currentEdition = localStorage.getItem(ED_KEY) || 'posh';
  let currentChapter = 1;
  let currentTiming = null;
  let segIdx = 0;
  let isPlaying = false;
  let followScroll = true;
  let speed = parseFloat(localStorage.getItem(SPEED_KEY) || '1.0') || 1.0;

  const audio = new Audio();
  audio.preload = 'auto';
  const preloadAudio = new Audio();
  preloadAudio.preload = 'auto';

  let rafId = null;
  let barEl = null;
  let internalNavigating = false;

  function fmtTime(sec) {
    if (!Number.isFinite(sec) || sec < 0) sec = 0;
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${m}:${String(s).padStart(2, '0')}`;
  }

  function detectActiveChapter() {
    const pageInput = document.getElementById('pageInput');
    const spreadBadge = document.getElementById('spreadPageBadge');
    const spreadStage = document.getElementById('spreadStage');
    if (spreadStage && !spreadStage.classList.contains('hidden') && spreadBadge) {
      const m = spreadBadge.textContent.match(/(\d+)/);
      if (m) return Number(m[1]);
    }
    if (pageInput && pageInput.value) return Number(pageInput.value) || 1;
    return 1;
  }

  // Wrap ONLY non-<rt> English word text nodes into <span class="audio-word" data-widx="...">
  // Never rely on a stale dataset flag because #spreadVerse innerHTML is replaced on every scene!
  function prepareRubySafeWordSpans(containerEl) {
    if (!containerEl) return;
    if (containerEl.querySelector('.audio-word')) return;
    let widx = 0;
    function walk(node) {
      if (node.nodeType === Node.ELEMENT_NODE) {
        if (node.tagName === 'RT' || node.tagName === 'RP') return; // STRICT Ruby exclusion!
        if (node.classList && node.classList.contains('audio-word')) return;
        const children = Array.from(node.childNodes);
        for (const ch of children) walk(ch);
      } else if (node.nodeType === Node.TEXT_NODE) {
        const text = node.nodeValue || '';
        if (!WORD_RE.test(text)) return;
        WORD_RE.lastIndex = 0;
        const frag = document.createDocumentFragment();
        let last = 0;
        let m;
        while ((m = WORD_RE.exec(text)) !== null) {
          if (m.index > last) frag.appendChild(document.createTextNode(text.slice(last, m.index)));
          const sp = document.createElement('span');
          sp.className = 'audio-word';
          sp.dataset.widx = String(widx++);
          sp.textContent = m[0];
          frag.appendChild(sp);
          last = m.index + m[0].length;
        }
        if (last < text.length) frag.appendChild(document.createTextNode(text.slice(last)));
        node.parentNode.replaceChild(frag, node);
      }
    }
    const lines = Array.from(containerEl.querySelectorAll('.verse-line:not(.is-opening)'));
    lines.forEach(ln => walk(ln));
  }

  function clearHighlights() {
    document.querySelectorAll('.audio-word.is-spoken, .audio-word.is-past').forEach(el => {
      el.classList.remove('is-spoken', 'is-past');
    });
    document.querySelectorAll('.is-audio-active').forEach(el => el.classList.remove('is-audio-active'));
  }

  function ensureVisible(targetEl) {
    if (!followScroll || !targetEl) return;
    const rect = targetEl.getBoundingClientRect();
    const topBar = document.getElementById('topbar');
    const safeTop = (topBar ? topBar.getBoundingClientRect().bottom : 56) + 16;
    const safeBottom = (barEl ? barEl.getBoundingClientRect().top : window.innerHeight - 80) - 16;
    if (rect.top >= safeTop && rect.bottom <= safeBottom) return;

    const spreadWrap = targetEl.closest('.spread-verse-wrap');
    if (spreadWrap) {
      const wr = spreadWrap.getBoundingClientRect();
      spreadWrap.scrollTop += (rect.top - wr.top) - wr.height * 0.30;
    } else {
      window.scrollBy({ top: rect.top - (safeTop + (safeBottom - safeTop) * 0.25), behavior: 'smooth' });
    }
  }

  function syncLandscapeScene(sceneId) {
    if (!sceneId) return;
    const spreadStage = document.getElementById('spreadStage');
    if (!spreadStage || spreadStage.classList.contains('hidden')) return;
    const m = sceneId.match(/s(\d+)/i);
    if (!m) return;
    const targetSceneNum = Number(m[1]);
    const spreadInput = document.getElementById('spreadInput');
    if (spreadInput && Number(spreadInput.value) === targetSceneNum) return;
    internalNavigating = true;
    try {
      if (typeof window.READER_GO_TO_SCENE === 'function') {
        window.READER_GO_TO_SCENE(targetSceneNum);
      } else if (spreadInput) {
        spreadInput.value = String(targetSceneNum);
        spreadInput.dispatchEvent(new Event('change', { bubbles: true }));
      }
    } finally {
      setTimeout(() => { internalNavigating = false; }, 150);
    }
  }

  function findSceneContainer(sceneId) {
    const spreadStage = document.getElementById('spreadStage');
    if (spreadStage && !spreadStage.classList.contains('hidden')) {
      return document.getElementById('spreadVerse');
    }
    const scrollStage = document.getElementById('scrollStage');
    const scope = (scrollStage && !scrollStage.classList.contains('hidden')) ? scrollStage : document.getElementById('pageStage') || document;
    const byAttr = scope.querySelector(`.scene-block[data-scene-id="${sceneId}"]`);
    if (byAttr) return byAttr.querySelector('.scene-text') || byAttr;
    const img = scope.querySelector(`img[src*="${sceneId}.png"]`);
    if (img) {
      const blk = img.closest('.scene-block');
      if (blk) return blk.querySelector('.scene-text') || blk;
    }
    return null;
  }

  function getSegSceneId(seg) {
    if (!seg) return '';
    if (seg.scene_id) return seg.scene_id.toLowerCase();
    const m = (seg.src || '').match(/_(s\d{3})_/i);
    return m ? m[1].toLowerCase() : '';
  }

  function computeWordOffsetForSegment(seg, timing) {
    const mySc = getSegSceneId(seg);
    let off = 0;
    for (const s of timing.segments) {
      if (s.order === seg.order) break;
      if (getSegSceneId(s) === mySc) off += (s.words ? s.words.length : 0);
    }
    return off;
  }

  function updateHighlightTick() {
    if (!currentTiming || !currentTiming.segments[segIdx]) return;
    const seg = currentTiming.segments[segIdx];
    const t = audio.currentTime;

    // Paragraph-boundary browser cut
    if (isPlaying && seg.trim_end && t >= seg.trim_end - 0.015) {
      advanceSegment();
      return;
    }

    // Update scrubber
    const chTime = seg.offset + Math.max(0, t - seg.trim_start);
    const scrub = document.getElementById('abScrub');
    const timeEl = document.getElementById('abTime');
    if (scrub && currentTiming.duration > 0) {
      scrub.value = String(Math.min(1000, Math.round((chTime / currentTiming.duration) * 1000)));
    }
    if (timeEl) timeEl.textContent = `${fmtTime(chTime)} / ${fmtTime(currentTiming.duration)}`;

    // Always keep Landscape Spread Mode synced to the currently spoken scene!
    const segScId = getSegSceneId(seg);
    if (isPlaying && segScId) {
      syncLandscapeScene(segScId);
    }

    // Highlight active word (grounded-only; null falls back to scene highlight)
    const container = findSceneContainer(segScId);
    clearHighlights();
    if (container) {
      prepareRubySafeWordSpans(container);
      const blk = container.closest('.scene-block');
      if (blk) blk.classList.add('is-audio-active');

      const baseOff = computeWordOffsetForSegment(seg, currentTiming);
      const grounded = (seg.words || []).filter(w => w.start !== null && w.end !== null);
      let activeWordIdx = -1;
      for (let gi = 0; gi < grounded.length; gi++) {
        const w = grounded[gi];
        const nextStart = (gi + 1 < grounded.length) ? grounded[gi + 1].start : (w.end + 0.35);
        if (t >= w.start - 0.04 && t < Math.max(w.end + 0.08, nextStart - 0.04)) {
          activeWordIdx = baseOff + w.word;
          break;
        }
      }
      if (activeWordIdx >= 0) {
        container.querySelectorAll('.audio-word').forEach(el => {
          const wi = Number(el.dataset.widx);
          if (wi >= baseOff && wi < activeWordIdx) el.classList.add('is-past');
        });
        const wEl = container.querySelector(`.audio-word[data-widx="${activeWordIdx}"]`);
        if (wEl) {
          wEl.classList.add('is-spoken');
          ensureVisible(wEl);
        }
      } else {
        const firstLine = container.querySelector('.verse-line:not(.is-opening)');
        if (firstLine) {
          firstLine.classList.add('is-audio-active');
          ensureVisible(firstLine);
        }
      }
    }

    if (isPlaying) rafId = requestAnimationFrame(updateHighlightTick);
  }

  function preloadNext(idx) {
    if (!currentTiming || !currentTiming.segments[idx + 1]) return;
    preloadAudio.src = currentTiming.segments[idx + 1].src;
  }

  async function playSegment(idx) {
    if (!currentTiming || !currentTiming.segments[idx]) {
      stopPlayback();
      return;
    }
    segIdx = idx;
    const seg = currentTiming.segments[segIdx];
    syncLandscapeScene(getSegSceneId(seg));
    audio.src = seg.src;
    audio.playbackRate = speed;
    audio.currentTime = seg.trim_start || 0;
    preloadNext(segIdx);
    updateMediaSession(seg);

    try {
      await audio.play();
      isPlaying = true;
      updatePlayBtn();
      cancelAnimationFrame(rafId);
      rafId = requestAnimationFrame(updateHighlightTick);
    } catch (err) {
      isPlaying = false;
      updatePlayBtn();
    }
  }

  async function advanceSegment() {
    if (!currentTiming) return;
    if (segIdx + 1 < currentTiming.segments.length) {
      playSegment(segIdx + 1);
      return;
    }
    // Auto-advance to next chapter if audio exists for current edition!
    const nextCh = currentChapter + 1;
    const nextTiming = await loadTiming(currentEdition, nextCh);
    if (nextTiming && nextTiming.segments && nextTiming.segments.length > 0) {
      internalNavigating = true;
      currentChapter = nextCh;
      currentTiming = nextTiming;
      const spreadStage = document.getElementById('spreadStage');
      if (spreadStage && !spreadStage.classList.contains('hidden')) {
        syncLandscapeScene(getSegSceneId(nextTiming.segments[0]));
      } else if (typeof window.READER_GO_TO_PAGE === 'function') {
        window.READER_GO_TO_PAGE(nextCh);
      }
      setTimeout(() => { internalNavigating = false; }, 180);
      const metaEl = document.getElementById('abMeta');
      if (metaEl) metaEl.textContent = `Ch.${nextCh} · ${nextTiming.segments.length}클립`;
      playSegment(0);
    } else {
      stopPlayback();
    }
  }

  function stopPlayback() {
    isPlaying = false;
    audio.pause();
    cancelAnimationFrame(rafId);
    clearHighlights();
    updatePlayBtn();
  }

  function updatePlayBtn() {
    const btn = document.getElementById('abPlay');
    if (btn) btn.textContent = isPlaying ? '⏸ 일시정지' : '▶ 듣기';
  }

  function updateMediaSession(seg) {
    if (!('mediaSession' in navigator)) return;
    const edObj = editions.find(e => e.key === currentEdition);
    navigator.mediaSession.metadata = new MediaMetadata({
      title: `Ch.${currentChapter} — Bellerophon and the Flying Horse`,
      artist: edObj ? edObj.label : 'Bellerophon Audiobook',
      album: 'Bellerophon Dual-Edition Illustrated Reader',
    });
    navigator.mediaSession.setActionHandler('play', () => togglePlay());
    navigator.mediaSession.setActionHandler('pause', () => togglePlay());
    navigator.mediaSession.setActionHandler('previoustrack', () => playSegment(Math.max(0, segIdx - 1)));
    navigator.mediaSession.setActionHandler('nexttrack', () => advanceSegment());
  }

  async function loadTiming(edKey, chNum) {
    const cacheKey = `${edKey}_${chNum}`;
    if (timingCache[cacheKey]) return timingCache[cacheKey];
    const cat = catalogs[edKey];
    const chMeta = cat && cat.chapters && cat.chapters[String(chNum)];
    if (!chMeta) return null;
    const resp = await fetch(chMeta.timing_url, { cache: 'no-cache' });
    if (!resp.ok) return null;
    const data = await resp.json();
    timingCache[cacheKey] = data;
    return data;
  }

  async function syncChapterAudio(autoPlay = false) {
    const chNum = detectActiveChapter();
    currentChapter = chNum;
    const timing = await loadTiming(currentEdition, chNum);
    const playBtn = document.getElementById('abPlay');
    const metaEl = document.getElementById('abMeta');
    const timeEl = document.getElementById('abTime');

    // Update edition buttons enabled/active state
    document.querySelectorAll('.ab-ed-btn').forEach(b => {
      const k = b.dataset.ed;
      const hasCh = !!(catalogs[k] && catalogs[k].chapters && catalogs[k].chapters[String(chNum)]);
      b.classList.toggle('active', k === currentEdition);
      b.disabled = !hasCh;
      b.title = hasCh ? `Ch.${chNum} 재생 가능` : `Ch.${chNum} 음원 준비 중`;
    });

    if (!timing) {
      // Fallback to another edition that has this chapter if available
      const alt = editions.find(e => catalogs[e.key]?.chapters?.[String(chNum)]);
      if (alt && alt.key !== currentEdition) {
        currentEdition = alt.key;
        return syncChapterAudio(autoPlay);
      }
      currentTiming = null;
      if (playBtn) playBtn.disabled = true;
      if (metaEl) metaEl.textContent = `Ch.${chNum} 음원 준비 중`;
      if (timeEl) timeEl.textContent = '--:-- / --:--';
      return;
    }

    currentTiming = timing;
    segIdx = 0;
    if (playBtn) playBtn.disabled = false;
    if (metaEl) metaEl.textContent = `Ch.${chNum} · ${timing.segments.length}클립`;
    if (timeEl) timeEl.textContent = `0:00 / ${fmtTime(timing.duration)}`;
    if (autoPlay) playSegment(0);
  }

  function togglePlay() {
    if (!currentTiming) return;
    if (isPlaying) {
      isPlaying = false;
      audio.pause();
      cancelAnimationFrame(rafId);
      updatePlayBtn();
    } else if (audio.src && audio.currentTime > 0 && audio.currentTime < (currentTiming.segments[segIdx]?.trim_end || 999)) {
      audio.playbackRate = speed;
      audio.play().then(() => {
        isPlaying = true;
        updatePlayBtn();
        rafId = requestAnimationFrame(updateHighlightTick);
      });
    } else {
      // In Landscape Spread Mode, start from the currently visible scene if it belongs to this chapter
      const spreadStage = document.getElementById('spreadStage');
      const spreadInput = document.getElementById('spreadInput');
      if (spreadStage && !spreadStage.classList.contains('hidden') && spreadInput) {
        const curSceneId = `s${String(Number(spreadInput.value) || 1).padStart(3, '0')}`;
        const matchIdx = currentTiming.segments.findIndex(s => getSegSceneId(s) === curSceneId);
        if (matchIdx >= 0) segIdx = matchIdx;
      }
      playSegment(segIdx);
    }
  }

  async function downloadOffline() {
    const btn = document.getElementById('abOffline');
    if (!('caches' in window)) return alert('이 브라우저는 오프라인 캐시를 지원하지 않습니다.');
    btn.disabled = true;
    btn.textContent = '저장 중...';
    try {
      if ('serviceWorker' in navigator) {
        await navigator.serviceWorker.register('sw.js').catch(() => {});
      }
      const resp = await fetch('offline-manifest.json', { cache: 'no-store' });
      const manifest = await resp.json();
      const cache = await caches.open('bellerophon-offline-v1');
      let done = 0;
      for (const f of manifest.files) {
        await cache.add(f.path);
        done++;
        btn.textContent = `저장 ${Math.round(done / manifest.files.length * 100)}%`;
      }
      btn.textContent = `✓ 오프라인 완료 (${(manifest.total_bytes / 1024 / 1024).toFixed(1)}MB)`;
    } catch (e) {
      btn.textContent = '⬇ 오프라인 저장';
      alert('오프라인 저장 중 오류: ' + e.message);
    } finally {
      btn.disabled = false;
    }
  }

  function mountBar() {
    barEl = document.createElement('div');
    barEl.className = 'ab-bar';
    barEl.id = 'audiobookBar';
    barEl.innerHTML = `
      <div class="ab-ed-group" id="abEdGroup">
        ${editions.map(e => `<button class="ab-ed-btn" data-ed="${e.key}">${e.short}</button>`).join('')}
      </div>
      <button class="ab-btn ab-play" id="abPlay" disabled>▶ 듣기</button>
      <button class="ab-btn" id="abPrev" title="이전 문장">⏮</button>
      <button class="ab-btn" id="abNext" title="다음 문장">⏭</button>
      <div class="ab-scrub-wrap">
        <input type="range" class="ab-scrub" id="abScrub" min="0" max="1000" value="0" aria-label="오디오 탐색" />
        <span class="ab-time" id="abTime">0:00 / 0:00</span>
      </div>
      <span class="ab-meta" id="abMeta"></span>
      <button class="ab-btn" id="abSpeed" title="재생 속도">${speed}×</button>
      <button class="ab-btn active" id="abFollow" title="자동 스크롤 따라가기">따라가기</button>
      <button class="ab-btn" id="abOffline" title="현재 공개된 오디오북 오프라인 저장">⬇ 오프라인</button>
    `;
    document.body.appendChild(barEl);
    document.body.classList.add('has-audio-bar');

    document.getElementById('abPlay').addEventListener('click', togglePlay);
    document.getElementById('abPrev').addEventListener('click', () => {
      if (currentTiming) playSegment(Math.max(0, segIdx - 1));
    });
    document.getElementById('abNext').addEventListener('click', () => advanceSegment());

    document.getElementById('abSpeed').addEventListener('click', () => {
      const steps = [0.75, 0.9, 1.0, 1.15, 1.25];
      speed = steps[(steps.indexOf(speed) + 1) % steps.length];
      localStorage.setItem(SPEED_KEY, String(speed));
      audio.playbackRate = speed;
      document.getElementById('abSpeed').textContent = `${speed}×`;
    });

    document.getElementById('abFollow').addEventListener('click', (e) => {
      followScroll = !followScroll;
      e.currentTarget.classList.toggle('active', followScroll);
    });

    document.getElementById('abOffline').addEventListener('click', downloadOffline);

    document.getElementById('abScrub').addEventListener('input', (e) => {
      if (!currentTiming) return;
      const targetSec = (Number(e.target.value) / 1000) * currentTiming.duration;
      const idx = currentTiming.segments.findIndex(s => targetSec >= s.offset && targetSec <= s.offset + s.duration);
      if (idx >= 0) {
        const s = currentTiming.segments[idx];
        const wasPlaying = isPlaying;
        segIdx = idx;
        audio.src = s.src;
        audio.playbackRate = speed;
        audio.currentTime = s.trim_start + Math.max(0, targetSec - s.offset);
        if (wasPlaying) audio.play().catch(() => {});
      }
    });

    document.querySelectorAll('.ab-ed-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const nextEd = btn.dataset.ed;
        if (nextEd === currentEdition) return;
        const wasPlaying = isPlaying;
        stopPlayback();
        currentEdition = nextEd;
        localStorage.setItem(ED_KEY, nextEd);
        syncChapterAudio(wasPlaying);
      });
    });

    audio.addEventListener('ended', advanceSegment);

    // Click any sentence (.scene-block or .verse-line) to play directly from that sentence!
    // Keeps .vocab-word clicks free for dictionary popover when vocab help is enabled.
    document.addEventListener('click', async (e) => {
      if (e.target.closest('#audiobookBar, .topbar, .vocab-popover, .drawer, .modal-card, .settings-popover, button, a')) return;
      const vocabHit = e.target.closest('.vocab-word');
      if (vocabHit && !document.body.classList.contains('hide-vocab')) return;

      const sceneBlock = e.target.closest('.scene-block[data-scene-id]');
      let targetSceneId = sceneBlock ? sceneBlock.dataset.sceneId : null;
      let targetChapter = currentChapter;

      if (!targetSceneId && e.target.closest('#spreadVerse')) {
        const spIn = document.getElementById('spreadInput');
        if (spIn) targetSceneId = `s${String(Number(spIn.value) || 1).padStart(3, '0')}`;
      }
      if (!targetSceneId) return;

      // In Scroll mode, determine which chapter owns this scene_id
      const pageEl = sceneBlock ? sceneBlock.closest('[data-page]') : null;
      if (pageEl && pageEl.dataset.page) targetChapter = Number(pageEl.dataset.page) || currentChapter;

      const timing = await loadTiming(currentEdition, targetChapter);
      if (!timing || !timing.segments) return;
      const matchIdx = timing.segments.findIndex(s => getSegSceneId(s) === targetSceneId);
      if (matchIdx < 0) return;

      currentChapter = targetChapter;
      currentTiming = timing;
      const metaEl = document.getElementById('abMeta');
      if (metaEl) metaEl.textContent = `Ch.${targetChapter} · ${timing.segments.length}클립`;
      playSegment(matchIdx);
    });

    // Observe chapter navigation changes cleanly
    const watchIds = ['pageBadge', 'spreadPageBadge'];
    const mo = new MutationObserver(() => {
      if (internalNavigating) return;
      const ch = detectActiveChapter();
      if (ch !== currentChapter) {
        stopPlayback();
        syncChapterAudio(false);
      }
    });
    watchIds.forEach(id => {
      const node = document.getElementById(id);
      if (node) mo.observe(node, { childList: true, characterData: true, subtree: true });
    });
  }

  async function init() {
    try {
      const r = await fetch('audio/editions.json', { cache: 'no-cache' });
      if (!r.ok) return;
      const d = await r.json();
      editions = d.editions || [];
      if (!editions.length) return;
      for (const e of editions) {
        const cr = await fetch(e.catalog_url, { cache: 'no-cache' });
        if (cr.ok) catalogs[e.key] = await cr.json();
      }
      if (!editions.some(e => e.key === currentEdition)) currentEdition = editions[0].key;
      mountBar();
      await syncChapterAudio(false);
    } catch (_) {}
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
