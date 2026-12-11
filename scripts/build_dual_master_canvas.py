import hashlib
import json
from pathlib import Path

ROOT = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\bellerophon-reader")
HUB = ROOT / "tts-hub"
POSH_JSON = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\bellerophon-tts-posh\tts-book.json")
STORY_JSON = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\bellerophon-tts-storyteller\tts-book.json")

posh_book = json.loads(POSH_JSON.read_text(encoding="utf-8"))
story_book = json.loads(STORY_JSON.read_text(encoding="utf-8"))

# Deduplicate shared 11 chapters (266 exact sentences + compact acting cues + exact text_sha256)
shared_chapters = []
for ch in posh_book["chapters"]:
    segs = []
    for idx, s in enumerate(ch["segments"]):
        d = s["performance"]["design"]
        segs.append({
            "o": idx,
            "sc": s["scene_id"],
            "sid": s["sentence_id"],
            "pid": s["paragraph_id"],
            "k": s["kind"],
            "t": s["text"],
            "h": hashlib.sha256(s["text"].encode("utf-8")).hexdigest(),
            "p": s["performance"]["sentence_persona"],
            "pr": d["prosody"],
            "pv": d["pivot"],
        })
    shared_chapters.append({
        "n": ch["number"],
        "title": ch["title"],
        "segs": segs,
    })

def edition_cfg(book, key, label):
    actor = book["cast"]["storyteller"]
    sp = actor["speech_profile"]
    return {
        "key": key,
        "label": label,
        "prefix": book["prefix"],
        "rev": book["revision"],
        "voice": actor["voice"],
        "speaker": actor["name"],
        "persona": actor["persona"],
        "lang": sp["language"],
        "accent": sp["accent"],
        "intonation": sp["intonation"],
        "pace": sp["pace_baseline"],
        "avoid": sp["avoid"],
    }

myth_prons = posh_book["cast"]["storyteller"]["speech_profile"]["pronunciation"]

PAYLOAD = {
    "model": "gemini-2.5-flash-preview-tts",
    "prons": myth_prons,
    "editions": [
        edition_cfg(posh_book, "posh", "Edition A · 영국 포쉬 (Charon)"),
        edition_cfg(story_book, "storyteller", "Edition B · 미국 흑인 스토리텔러 (Sadachbia)"),
    ],
    "chapters": shared_chapters,
}

master_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Bellerophon 22장 전체 통합 TTS 생성기 — 순차 분할 MP3 ZIP</title>
  <style>
    :root {{
      --bg:#0F1216; --panel:#171C23; --card:#1E242E; --border:rgba(255,255,255,0.10);
      --text:#ECE8DF; --muted:#9FA6B2; --gold:#E4B956; --green:#4ADE80; --blue:#60A5FA; --red:#F87171;
    }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--bg); color:var(--text); font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Malgun Gothic',sans-serif; line-height:1.5; padding-bottom:48px; }}
    .wrap {{ max-width:1120px; margin:0 auto; padding:20px 16px 40px; }}
    .hero {{
      background:linear-gradient(135deg,#1B222D,#131820); border:1px solid var(--border);
      border-radius:16px; padding:20px 22px; margin-bottom:16px;
      display:flex; align-items:center; justify-content:space-between; gap:14px; flex-wrap:wrap;
    }}
    .hero h1 {{ margin:0 0 4px; font-size:1.35rem; color:var(--gold); }}
    .hero p {{ margin:0; font-size:0.86rem; color:var(--muted); }}
    .btn {{
      border:1px solid var(--border); background:var(--card); color:var(--text);
      padding:8px 14px; border-radius:9px; font-size:0.84rem; font-weight:700; cursor:pointer;
      text-decoration:none; display:inline-flex; align-items:center; gap:6px;
    }}
    .btn:hover:not(:disabled) {{ border-color:var(--gold); color:var(--gold); }}
    .btn:disabled {{ opacity:0.45; cursor:not-allowed; }}
    .btn-primary {{ background:var(--gold); color:#16120A; border-color:var(--gold); }}
    .btn-primary:hover:not(:disabled) {{ filter:brightness(1.06); color:#16120A; }}
    .btn-dl {{ background:rgba(74,222,128,0.16); border-color:var(--green); color:var(--green); padding:5px 10px; font-size:0.78rem; }}
    .bar {{
      background:var(--panel); border:1px solid var(--border); border-radius:12px;
      padding:12px 15px; margin-bottom:16px; display:flex; flex-direction:column; gap:8px;
    }}
    .bar-row {{ display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; font-size:0.84rem; }}
    .prog-track {{ height:8px; background:#0B0E12; border-radius:999px; overflow:hidden; }}
    .prog-fill {{ height:100%; width:0%; background:linear-gradient(90deg,var(--gold),var(--green)); transition:width 0.25s ease; }}
    .controls {{ display:flex; gap:8px; flex-wrap:wrap; margin-bottom:14px; align-items:center; }}
    .ed-grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(480px, 1fr)); gap:16px; }}
    .ed-box {{ background:var(--panel); border:1px solid var(--border); border-radius:14px; padding:14px 16px; }}
    .ed-head {{ display:flex; align-items:center; justify-content:space-between; gap:8px; padding-bottom:10px; margin-bottom:10px; border-bottom:1px solid var(--border); }}
    .ed-head h2 {{ margin:0; font-size:1.02rem; color:var(--gold); }}
    .ch-row {{
      display:grid; grid-template-columns:22px 1fr auto auto; align-items:center; gap:8px;
      padding:7px 9px; border-radius:9px; border:1px solid var(--border); background:var(--card);
      margin-bottom:7px; font-size:0.82rem;
    }}
    .ch-row.running {{ border-color:var(--blue); background:rgba(96,165,250,0.09); }}
    .ch-row.done {{ border-color:rgba(74,222,128,0.45); }}
    .ch-row.partial {{ border-color:rgba(248,113,113,0.55); }}
    .ch-title {{ font-weight:600; }}
    .ch-st {{ font-size:0.76rem; color:var(--muted); }}
    .log-box {{
      margin-top:16px; background:#0B0E12; border:1px solid var(--border); border-radius:12px;
      padding:10px 12px; max-height:170px; overflow-y:auto; font-family:ui-monospace,Consolas,monospace; font-size:0.76rem; color:#B7C1CF;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="hero">
      <div>
        <h1>🎙 Bellerophon 22장 전체 통합 TTS 생성기 (순차 분할 MP3 ZIP)</h1>
        <p>Edition A (영국 포쉬 · Charon, 11장) + Edition B (미국 흑인 스토리텔러 · Sadachbia, 11장) = 총 532세그먼트. <strong>챕터 완료마다 개별 192kbps MP3 ZIP이 순차 자동 다운로드</strong>됩니다.</p>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <button class="btn btn-primary" id="btnStart">▶ 선택된 장 순차 생성 &amp; ZIP 자동 다운로드</button>
        <button class="btn" id="btnStop" disabled>■ 현재 장 이후 중지</button>
      </div>
    </header>

    <div class="bar">
      <div class="bar-row">
        <strong id="globalStatus">대기 중 — 실행할 챕터를 확인하고 [순차 생성]을 누르세요. (브라우저 다중 다운로드 허용 팝업이 뜨면 "허용" 클릭)</strong>
        <span id="globalCounts">완료 장: 0 / 22 · 완료 클립: 0 / 532</span>
      </div>
      <div class="prog-track"><div class="prog-fill" id="globalProg"></div></div>
    </div>

    <div class="controls">
      <button class="btn" onclick="selectPreset('all')">전체 22장 선택</button>
      <button class="btn" onclick="selectPreset('posh')">Edition A (포쉬 11장)만</button>
      <button class="btn" onclick="selectPreset('storyteller')">Edition B (스토리텔러 11장)만</button>
      <button class="btn" onclick="selectPreset('none')">전체 해제</button>
      <label style="font-size:0.82rem;color:var(--muted);margin-left:auto;display:flex;align-items:center;gap:6px;">
        <input type="checkbox" id="chkAutoDl" checked /> 장 완료 시 ZIP 자동 다운로드 요청
      </label>
    </div>

    <div class="ed-grid" id="edGrid"></div>
    <div class="log-box" id="logBox"></div>
  </div>

  <script>
    const apiKey = "";
    const PAYLOAD = {json.dumps(PAYLOAD, ensure_ascii=False)};

    let stopRequested = false;
    let running = false;
    let lamePromise = null;
    let totalDoneClips = 0;
    let totalDoneChapters = 0;
    const zipUrls = {{}}; // taskKey -> {{ url, name, complete }}

    function log(msg) {{
      const box = document.getElementById('logBox');
      const ts = new Date().toLocaleTimeString();
      box.innerHTML += `<div>[${{ts}}] ${{msg}}</div>`;
      box.scrollTop = box.scrollHeight;
    }}

    function loadLame() {{
      if (globalThis.lamejs?.Mp3Encoder) return Promise.resolve(globalThis.lamejs);
      if (lamePromise) return lamePromise;
      lamePromise = new Promise((resolve, reject) => {{
        const s = document.createElement('script');
        s.src = 'https://cdn.jsdelivr.net/npm/lamejs@1.2.1/lame.min.js';
        const t = setTimeout(() => reject(new Error('lamejs 로드 시간 초과')), 20000);
        s.onload = () => {{ clearTimeout(t); globalThis.lamejs?.Mp3Encoder ? resolve(globalThis.lamejs) : reject(new Error('Mp3Encoder 없음')); }};
        s.onerror = () => {{ clearTimeout(t); reject(new Error('lamejs 스크립트 로드 실패')); }};
        document.head.appendChild(s);
      }});
      return lamePromise;
    }}

    // Pure-JS CRC32 + standard store-mode ZIP builder (no external ZIP CDN needed)
    const CRC_TABLE = (() => {{
      const tbl = new Uint32Array(256);
      for (let i = 0; i < 256; i++) {{
        let c = i;
        for (let k = 0; k < 8; k++) c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
        tbl[i] = c >>> 0;
      }}
      return tbl;
    }})();

    function crc32(bytes) {{
      let c = 0xFFFFFFFF;
      for (let i = 0; i < bytes.length; i++) c = CRC_TABLE[(c ^ bytes[i]) & 0xFF] ^ (c >>> 8);
      return (c ^ 0xFFFFFFFF) >>> 0;
    }}

    function buildStoreZip(entries) {{
      const enc = new TextEncoder();
      const localParts = [];
      const centralParts = [];
      let offset = 0;
      for (const item of entries) {{
        const nameBytes = enc.encode(item.name);
        const data = item.data;
        const crc = crc32(data);
        const lh = new ArrayBuffer(30);
        const lv = new DataView(lh);
        lv.setUint32(0, 0x04034b50, true);
        lv.setUint16(4, 20, true);
        lv.setUint16(6, 0x0800, true); // UTF-8
        lv.setUint16(8, 0, true);      // store
        lv.setUint16(10, 0, true);
        lv.setUint16(12, 0, true);
        lv.setUint32(14, crc, true);
        lv.setUint32(18, data.length, true);
        lv.setUint32(22, data.length, true);
        lv.setUint16(26, nameBytes.length, true);
        lv.setUint16(28, 0, true);
        localParts.push(new Uint8Array(lh), nameBytes, data);

        const ch = new ArrayBuffer(46);
        const cv = new DataView(ch);
        cv.setUint32(0, 0x02014b50, true);
        cv.setUint16(4, 20, true);
        cv.setUint16(6, 20, true);
        cv.setUint16(8, 0x0800, true);
        cv.setUint16(10, 0, true);
        cv.setUint16(12, 0, true);
        cv.setUint16(14, 0, true);
        cv.setUint32(16, crc, true);
        cv.setUint32(20, data.length, true);
        cv.setUint32(24, data.length, true);
        cv.setUint16(28, nameBytes.length, true);
        cv.setUint16(30, 0, true);
        cv.setUint16(32, 0, true);
        cv.setUint16(34, 0, true);
        cv.setUint16(36, 0, true);
        cv.setUint32(38, 0, true);
        cv.setUint32(42, offset, true);
        centralParts.push(new Uint8Array(ch), nameBytes);

        offset += 30 + nameBytes.length + data.length;
      }}
      const centralSize = centralParts.reduce((a, b) => a + b.length, 0);
      const eocd = new ArrayBuffer(22);
      const ev = new DataView(eocd);
      ev.setUint32(0, 0x06054b50, true);
      ev.setUint16(4, 0, true);
      ev.setUint16(6, 0, true);
      ev.setUint16(8, entries.length, true);
      ev.setUint16(10, entries.length, true);
      ev.setUint32(12, centralSize, true);
      ev.setUint32(16, offset, true);
      ev.setUint16(20, 0, true);
      return new Blob([...localParts, ...centralParts, new Uint8Array(eocd)], {{ type: 'application/zip' }});
    }}

    function l16ToInt16(uint8) {{
      const len = Math.floor(uint8.length / 2);
      const out = new Int16Array(len);
      const dv = new DataView(uint8.buffer, uint8.byteOffset, uint8.byteLength);
      for (let i = 0; i < len; i++) out[i] = dv.getInt16(i * 2, true);
      return out;
    }}

    function encodeMonoMp3(int16Samples, sampleRate, lame) {{
      const encoder = new lame.Mp3Encoder(1, sampleRate, 192);
      const chunks = [];
      const block = 1152;
      for (let i = 0; i < int16Samples.length; i += block) {{
        const slice = int16Samples.subarray(i, i + block);
        const buf = encoder.encodeBuffer(slice);
        if (buf.length > 0) chunks.push(new Uint8Array(buf));
      }}
      const tail = encoder.flush();
      if (tail.length > 0) chunks.push(new Uint8Array(tail));
      const total = chunks.reduce((a, b) => a + b.length, 0);
      const merged = new Uint8Array(total);
      let pos = 0;
      for (const c of chunks) {{ merged.set(c, pos); pos += c.length; }}
      return merged;
    }}

    function buildPrompt(ed, seg) {{
      const pronList = PAYLOAD.prons.map(p => `${{p.text}}=${{p.reading}}`).join(', ');
      return (
        `[SPEAKER PROFILE] ${{ed.speaker}} (${{ed.persona}})\\n` +
        `[ACCENT & DELIVERY] ${{ed.accent}} ${{ed.intonation}} ${{ed.pace}}\\n` +
        `[PRONUNCIATION] ${{pronList}}\\n` +
        `[AVOID] ${{ed.avoid.join(' ')}}\\n` +
        `[SEGMENT DIRECTION] ${{seg.p}} ${{seg.pr}} ${{seg.pv}}\\n` +
        `[SPEAK ONLY THIS EXACT TEXT, DO NOT READ DIRECTIONS]:\\n${{seg.t}}`
      );
    }}

    async function generateSegmentMp3(ed, seg, lame) {{
      const url = `https://generativelanguage.googleapis.com/v1beta/models/${{encodeURIComponent(PAYLOAD.model)}}:generateContent?key=${{apiKey}}`;
      const promptText = buildPrompt(ed, seg);
      let lastErr = null;
      for (let attempt = 1; attempt <= 3; attempt++) {{
        try {{
          const resp = await fetch(url, {{
            method: 'POST',
            headers: {{ 'Content-Type': 'application/json' }},
            body: JSON.stringify({{
              contents: [{{ parts: [{{ text: promptText }}] }}],
              generationConfig: {{
                responseModalities: ['AUDIO'],
                speechConfig: {{ voiceConfig: {{ prebuiltVoiceConfig: {{ voiceName: ed.voice }} }} }}
              }},
              model: PAYLOAD.model
            }})
          }});
          if (!resp.ok) {{
            const e = await resp.json().catch(() => ({{}}));
            throw new Error(`HTTP ${{resp.status}}: ${{e.error?.message || 'API 오류'}}`);
          }}
          const data = await resp.json();
          const inlineData = data.candidates?.[0]?.content?.parts?.find(p => p.inlineData)?.inlineData;
          if (!inlineData || !inlineData.data) throw new Error('빈 음성 응답 (Canvas 환경 확인)');
          const raw = atob(inlineData.data);
          const bytes = new Uint8Array(raw.length);
          for (let i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
          const rateMatch = (inlineData.mimeType || '').match(/rate=(\d+)/);
          const rate = rateMatch ? parseInt(rateMatch[1], 10) : 24000;
          const pcm = l16ToInt16(bytes);
          return encodeMonoMp3(pcm, rate, lame);
        }} catch (err) {{
          lastErr = err;
          log(`재시도 ${{attempt}}/3 (${{ed.prefix}} C${{seg.sc}} #${{seg.o}}): ${{err.message}}`);
          await new Promise(r => setTimeout(r, 1200 * attempt));
        }}
      }}
      throw lastErr;
    }}

    function triggerDownload(blobUrl, filename) {{
      const a = document.createElement('a');
      a.href = blobUrl;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
    }}

    async function runChapterTask(ed, ch, lame) {{
      const key = `${{ed.key}}_c${{String(ch.n).padStart(2, '0')}}`;
      const row = document.getElementById('row_' + key);
      const stEl = document.getElementById('st_' + key);
      const dlWrap = document.getElementById('dl_' + key);
      row.classList.remove('done', 'partial');
      row.classList.add('running');

      const chTag = `C${{String(ch.n).padStart(2, '0')}}`;
      const zipEntries = [];
      const indexSegments = [];
      const missing = [];

      for (let i = 0; i < ch.segs.length; i++) {{
        if (stopRequested) break;
        const seg = ch.segs[i];
        const ord = String(seg.o).padStart(4, '0');
        const fname = `${{ed.prefix}}_${{chTag}}_${{ed.rev}}_${{ord}}_${{seg.sc}}_STORYTELLER.mp3`;
        stEl.textContent = `생성 중 ${{i + 1}}/${{ch.segs.length}}...`;
        document.getElementById('globalStatus').textContent = `[${{ed.label}}] Ch.${{ch.n}} (${{i + 1}}/${{ch.segs.length}}) 생성 중...`;

        try {{
          const mp3Bytes = await generateSegmentMp3(ed, seg, lame);
          zipEntries.push({{ name: fname, data: mp3Bytes }});
          indexSegments.push({{
            order: seg.o,
            filename: fname,
            speaker: ed.speaker,
            voice: ed.voice,
            kind: seg.k,
            scene_id: seg.sc,
            sentence_id: seg.sid,
            paragraph_id: seg.pid,
            text: seg.t,
            text_sha256: seg.h,
            bitrate_kbps: 192,
            source: 'dual_master_canvas'
          }});
          totalDoneClips++;
          document.getElementById('globalCounts').textContent = `완료 장: ${{totalDoneChapters}} / 22 · 완료 클립: ${{totalDoneClips}} / 532`;
          document.getElementById('globalProg').style.width = `${{Math.min(100, Math.round(totalDoneClips / 532 * 100))}}%`;
        }} catch (err) {{
          missing.push(fname);
          log(`실패: ${{fname}} — ${{err.message}}`);
        }}
        await new Promise(r => setTimeout(r, 380));
      }}

      const complete = (missing.length === 0 && indexSegments.length === ch.segs.length);
      const indexObj = {{
        schema: 'mp3-zip-index-1',
        prefix: ed.prefix,
        revision: ed.rev,
        edition: ed.key,
        chapter: ch.n,
        complete,
        missing,
        segments: indexSegments,
        audioListeningVerified: false
      }};
      const enc = new TextEncoder();
      const idxName = `${{ed.prefix}}_${{chTag}}_${{ed.rev}}_MP3_INDEX.json`;
      zipEntries.push({{ name: idxName, data: enc.encode(JSON.stringify(indexObj, null, 2)) }});

      // UTF-8 BOM CSV
      const csvLines = ['order,filename,speaker,voice,kind,scene_id,sentence_id,text'];
      indexSegments.forEach(s => {{
        csvLines.push([s.order, s.filename, s.speaker, s.voice, s.kind, s.scene_id, s.sentence_id, '"' + s.text.replace(/"/g, '""') + '"'].join(','));
      }});
      const csvName = `${{ed.prefix}}_${{chTag}}_${{ed.rev}}_MP3_INDEX.csv`;
      zipEntries.push({{ name: csvName, data: enc.encode('\\uFEFF' + csvLines.join('\\n')) }});

      const zipName = `${{ed.prefix}}_${{chTag}}_${{ed.rev}}_${{complete ? 'MP3' : 'PARTIAL_MP3'}}.zip`;
      const zipBlob = buildStoreZip(zipEntries);
      if (zipUrls[key]?.url) URL.revokeObjectURL(zipUrls[key].url);
      const zipUrl = URL.createObjectURL(zipBlob);
      zipUrls[key] = {{ url: zipUrl, name: zipName, complete }};

      row.classList.remove('running');
      row.classList.add(complete ? 'done' : 'partial');
      stEl.textContent = complete ? `완료 (${{indexSegments.length}} MP3 · ${{(zipBlob.size / 1024 / 1024).toFixed(2)}}MB)` : `부분완료 (누락 ${{missing.length}})`;
      dlWrap.innerHTML = `<a class="btn btn-dl" href="${{zipUrl}}" download="${{zipName}}">⬇ ZIP 받기</a>`;

      if (complete) totalDoneChapters++;
      document.getElementById('globalCounts').textContent = `완료 장: ${{totalDoneChapters}} / 22 · 완료 클립: ${{totalDoneClips}} / 532`;

      if (document.getElementById('chkAutoDl').checked && indexSegments.length > 0) {{
        triggerDownload(zipUrl, zipName);
        log(`ZIP 다운로드 요청: ${{zipName}} (${{(zipBlob.size / 1024 / 1024).toFixed(2)}}MB)`);
      }}
    }}

    function renderGrid() {{
      document.getElementById('edGrid').innerHTML = PAYLOAD.editions.map(ed => `
        <section class="ed-box">
          <div class="ed-head">
            <h2>${{ed.label}}</h2>
            <span style="font-size:0.78rem;color:var(--muted);">11장 · 266클립</span>
          </div>
          ${{PAYLOAD.chapters.map(ch => {{
            const key = `${{ed.key}}_c${{String(ch.n).padStart(2, '0')}}`;
            return `
              <div class="ch-row" id="row_${{key}}">
                <input type="checkbox" class="ch-chk" data-ed="${{ed.key}}" data-ch="${{ch.n}}" checked />
                <div>
                  <div class="ch-title">Ch.${{String(ch.n).padStart(2, '0')}} — ${{ch.title}} <span style="color:var(--muted);font-weight:400;">(${{ch.segs.length}}클립)</span></div>
                </div>
                <span class="ch-st" id="st_${{key}}">대기</span>
                <span id="dl_${{key}}"></span>
              </div>`;
          }}).join('')}}
        </section>
      `).join('');
    }}

    window.selectPreset = (mode) => {{
      document.querySelectorAll('.ch-chk').forEach(cb => {{
        cb.checked = mode === 'all' ? true : (mode === 'none' ? false : cb.dataset.ed === mode);
      }});
    }};

    document.getElementById('btnStart').addEventListener('click', async () => {{
      if (running) return;
      const selected = Array.from(document.querySelectorAll('.ch-chk:checked')).map(cb => ({{
        ed: PAYLOAD.editions.find(e => e.key === cb.dataset.ed),
        ch: PAYLOAD.chapters.find(c => c.n === Number(cb.dataset.ch))
      }}));
      if (!selected.length) return alert('실행할 챕터를 1개 이상 선택하세요.');
      running = true;
      stopRequested = false;
      document.getElementById('btnStart').disabled = true;
      document.getElementById('btnStop').disabled = false;
      try {{
        document.getElementById('globalStatus').textContent = 'MP3 인코더(lamejs 192kbps) 로드 중...';
        const lame = await loadLame();
        log(`순차 실행 시작: 총 ${{selected.length}}개 챕터`);
        for (let i = 0; i < selected.length; i++) {{
          if (stopRequested) break;
          await runChapterTask(selected[i].ed, selected[i].ch, lame);
          if (!stopRequested && i + 1 < selected.length) {{
            document.getElementById('globalStatus').textContent = `다음 챕터 준비 중 (브라우저 다운로드 간격 2.5초)...`;
            await new Promise(r => setTimeout(r, 2500));
          }}
        }}
        document.getElementById('globalStatus').textContent = stopRequested ? '사용자 요청으로 중지됨 (완료된 장 ZIP은 언제든 다시 받을 수 있습니다)' : '🎉 선택한 모든 챕터 생성 및 ZIP 분할 다운로드 요청 완료!';
      }} catch (e) {{
        log('치명 오류: ' + e.message);
        document.getElementById('globalStatus').textContent = '오류: ' + e.message;
      }} finally {{
        running = false;
        document.getElementById('btnStart').disabled = false;
        document.getElementById('btnStop').disabled = true;
      }}
    }});

    document.getElementById('btnStop').addEventListener('click', () => {{
      stopRequested = true;
      document.getElementById('btnStop').disabled = true;
      log('중지 요청됨 — 현재 진행 중인 클립 이후 멈춥니다.');
    }});

    renderGrid();
  </script>
</body>
</html>
"""

out_path = HUB / "BEL_DUAL_ALL_22CH_CANVAS.html"
out_path.write_text(master_html, encoding="utf-8")
b = out_path.read_bytes()
sha = hashlib.sha256(b).hexdigest()
print(f"Built {out_path.name}: {len(b):,} bytes (~{len(b)//1024} KB), SHA256={sha[:16]}")

# Update tts-hub/index.html to feature the 1-file 22-chapter sequential ZIP runner right at the top!
hub_idx = HUB / "index.html"
txt = hub_idx.read_text(encoding="utf-8")
featured_banner = f"""
    <section class="card" style="border:1.5px solid var(--gold);margin-bottom:22px;background:linear-gradient(135deg,#221E14,#171C23);">
      <div><span class="badge" style="background:var(--gold);color:#16120A;">★ 추천 · 1파일 22장 전체 통합 + 순차 분할 ZIP 자동 다운로드</span></div>
      <h2 style="font-size:1.3rem;">Edition A(포쉬 11장) + Edition B(스토리텔러 11장) 전체 1회 실행기</h2>
      <div class="meta">
        <div><strong>파일명:</strong> <code>BEL_DUAL_ALL_22CH_CANVAS.html</code> (중복 제거 초경량 <strong>{len(b)//1024} KB</strong> — Gemini Canvas 즉시 붙여넣기 가능)</div>
        <div><strong>동작:</strong> 1챕터 완료 즉시 192kbps MP3 ZIP(<code>BEL_POSH_C01_V01_MP3.zip</code> … <code>BEL_STORY_C11_V01_MP3.zip</code>) 순차 분할 다운로드 + 메모리 자동 해제 + 개별 ZIP 재다운로드 버튼</div>
        <div><strong>크기:</strong> {len(b):,} bytes · <strong>SHA-256:</strong> <code>{sha[:16]}…</code></div>
      </div>
      <div class="actions">
        <button class="btn btn-primary" onclick="copyFile('BEL_DUAL_ALL_22CH_CANVAS.html','stDual22')">📋 22장 전체 통합 HTML 1클릭 복사 (추천)</button>
      </div>
      <div class="status" id="stDual22"></div>
    </section>
"""
if "BEL_DUAL_ALL_22CH_CANVAS.html" not in txt:
    txt = txt.replace('<div class="grid">', featured_banner + '\n    <div class="grid">', 1)
    hub_idx.write_text(txt, encoding="utf-8")
print("Updated tts-hub/index.html with featured 22-chapter 1-click copy card!")
