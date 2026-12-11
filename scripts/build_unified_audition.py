import hashlib
import json
from pathlib import Path

ROOT = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\bellerophon-reader")
AUD_DIR = ROOT / "audition"
AUD_DIR.mkdir(parents=True, exist_ok=True)

AUDITION_DATA = {
    "model": "gemini-2.5-flash-preview-tts",
    "lines": [
        {
            "id": "L1",
            "label": "Ch.1 도입 · 고유명사",
            "text": "Long ago, there was a young man named Bellerophon.",
            "direction": "Open a classic Greek myth with warmth and poise. Pronounce Bellerophon clearly as beh-LAIR-uh-fon. Crisp final consonant, unhurried storybook pace."
        },
        {
            "id": "L2",
            "label": "Ch.4 긴장 · 키메라 화염",
            "text": "Worst of all, it could shoot fire from its mouth!",
            "direction": "Build playful, child-safe dramatic suspense. Crisp micro-pause after Worst of all, bright assertive emphasis on shoot fire, crisp clear ending."
        },
        {
            "id": "L3",
            "label": "Ch.6 리듬 · 첫 비행",
            "text": "Up, up, up they went!",
            "direction": "Joyful upward lift on Pegasus. Step pitch subtly higher on each successive up, peaking brightly on went without shouting."
        },
        {
            "id": "L4",
            "label": "Ch.1 대사↔서술 전환",
            "text": "\u201cOne day, I want to be a great hero,\u201d he said.",
            "direction": "Shift smoothly from bright youthful determination inside the quote to warm, composed narrator framing on he said."
        },
        {
            "id": "L5",
            "label": "Ch.11 따뜻한 교훈 마무리",
            "text": "You just need a brave and kind heart.",
            "direction": "Warm, reassuring direct encouragement to a young child listener. Gentle weight on brave and kind, landing softly and clearly on heart."
        }
    ],
    "editions": [
        {
            "key": "posh",
            "title": "Edition A · 영국 귀족 갱스터 포쉬 (The Gentlemen 스타일)",
            "subtitle": "Refined Southern British RP · poised aristocratic swagger · dry wit · Lexile 250L child-clear diction",
            "accentPrompt": "Speak in a refined posh Southern British Received Pronunciation (RP) accent with poised aristocratic swagger and subtle dry wit. Keep every consonant crisp and clear for Lexile 250L young learners. Never drift into General American English or Cockney. Pronounce Bellerophon as beh-LAIR-uh-fon. Read ONLY the exact printed sentence without reading instructions or adding sighs/laughs.",
            "candidates": [
                {"id": "posh_charon", "voice": "Charon", "tag": "Informative", "desc": "차분하고 지적인 기품의 정통 영국 귀족 스토리텔러"},
                {"id": "posh_orus", "voice": "Orus", "tag": "Firm", "desc": "단단하고 묵직한 권위감의 영국 귀족 보스 스타일"},
                {"id": "posh_algieba", "voice": "Algieba", "tag": "Smooth", "desc": "매끄럽고 여유로운 드라이 위트 신사 스타일"}
            ]
        },
        {
            "key": "storyteller",
            "title": "Edition B · 미국 흑인 스토리텔러 (African American Storyteller)",
            "subtitle": "Warm rhythmic African American oral storytelling cadence · soulful resonance · Lexile 250L child-clear diction",
            "accentPrompt": "Speak in a warm, resonant African American English (AAE) oral storytelling accent with rich musical rhythm, soulful warmth, and crystal-clear diction for Lexile 250L young learners. Keep authentic warmth without caricature or altering the exact printed words. Pronounce Bellerophon as beh-LAIR-uh-fon. Read ONLY the exact printed sentence without reading instructions or adding sighs/laughs.",
            "candidates": [
                {"id": "story_alnilam", "voice": "Alnilam", "tag": "Firm", "desc": "깊고 든든한 울림의 정통 스토리텔러"},
                {"id": "story_umbriel", "voice": "Umbriel", "tag": "Easy-going", "desc": "느긋하고 정감 어린 구전 동화 스토리텔러"},
                {"id": "story_sadachbia", "voice": "Sadachbia", "tag": "Lively", "desc": "리듬감과 생동감이 살아 있는 스토리텔러"}
            ]
        }
    ]
}

studio_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Bellerophon Voice Audition Studio — Gemini Canvas Sandbox</title>
  <style>
    :root {{
      --bg: #0F1216; --panel: #171C23; --card: #1E242E; --border: rgba(255,255,255,0.10);
      --text: #ECE8DF; --muted: #9FA6B2; --gold: #E4B956; --gold-soft: rgba(228,185,86,0.16);
      --green: #4ADE80; --green-soft: rgba(74,222,128,0.15); --red: #F87171;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; background: var(--bg); color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Malgun Gothic', sans-serif;
      line-height: 1.5; padding-bottom: 40px;
    }}
    .wrap {{ max-width: 1180px; margin: 0 auto; padding: 22px 18px 40px; }}
    .hero {{
      background: linear-gradient(135deg, #1B222D, #141922);
      border: 1px solid var(--border); border-radius: 18px; padding: 22px 24px; margin-bottom: 20px;
      display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap;
    }}
    .hero h1 {{ margin: 0 0 6px; font-size: 1.45rem; color: var(--gold); }}
    .hero p {{ margin: 0; color: var(--muted); font-size: 0.9rem; }}
    .hero-actions {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    .btn {{
      border: 1px solid var(--border); background: var(--card); color: var(--text);
      padding: 9px 15px; border-radius: 10px; font-size: 0.86rem; font-weight: 600;
      cursor: pointer; transition: all 0.15s ease;
    }}
    .btn:hover:not(:disabled) {{ border-color: var(--gold); color: var(--gold); }}
    .btn:disabled {{ opacity: 0.48; cursor: not-allowed; }}
    .btn-primary {{ background: var(--gold); color: #16120A; border-color: var(--gold); }}
    .btn-primary:hover:not(:disabled) {{ background: #F0C96A; color: #16120A; }}
    .btn-pick.selected {{ background: var(--green-soft); border-color: var(--green); color: var(--green); }}
    .status-bar {{
      background: var(--panel); border: 1px solid var(--border); border-radius: 12px;
      padding: 10px 14px; margin-bottom: 18px; font-size: 0.85rem; color: var(--muted);
      display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
    }}
    .edition-box {{
      background: var(--panel); border: 1px solid var(--border); border-radius: 18px;
      padding: 18px 20px; margin-bottom: 22px;
    }}
    .ed-head {{
      display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; flex-wrap: wrap;
      margin-bottom: 14px; padding-bottom: 12px; border-bottom: 1px solid var(--border);
    }}
    .ed-head h2 {{ margin: 0 0 4px; font-size: 1.18rem; }}
    .ed-head p {{ margin: 0; color: var(--muted); font-size: 0.83rem; }}
    .ed-tuning {{
      display: flex; gap: 10px; flex-wrap: wrap; align-items: center; margin-bottom: 14px;
      background: rgba(255,255,255,0.025); padding: 10px 12px; border-radius: 10px; font-size: 0.82rem;
    }}
    .ed-tuning label {{ display: flex; align-items: center; gap: 6px; color: var(--muted); }}
    .ed-tuning select, .ed-tuning input {{
      background: var(--card); color: var(--text); border: 1px solid var(--border);
      border-radius: 7px; padding: 5px 8px; font-size: 0.82rem;
    }}
    .cand-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(330px, 1fr)); gap: 14px; }}
    .cand-card {{
      background: var(--card); border: 1.5px solid var(--border); border-radius: 14px;
      padding: 14px 15px; display: flex; flex-direction: column; gap: 10px; transition: border-color 0.16s ease;
    }}
    .cand-card.is-picked {{ border-color: var(--green); box-shadow: 0 0 0 1px rgba(74,222,128,0.28); }}
    .cand-top {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 8px; }}
    .cand-name {{ font-size: 1.02rem; font-weight: 700; }}
    .cand-tag {{
      font-size: 0.72rem; padding: 2px 8px; border-radius: 999px;
      background: var(--gold-soft); color: var(--gold); font-weight: 600;
    }}
    .cand-desc {{ font-size: 0.8rem; color: var(--muted); margin-top: 2px; }}
    .cand-btns {{ display: flex; gap: 6px; flex-wrap: wrap; }}
    .cand-btns .btn {{ padding: 6px 10px; font-size: 0.78rem; }}
    .clip-list {{ display: flex; flex-direction: column; gap: 8px; }}
    .clip-row {{
      background: rgba(0,0,0,0.22); border: 1px solid var(--border); border-radius: 10px; padding: 8px 10px;
    }}
    .clip-head {{ display: flex; align-items: center; justify-content: space-between; gap: 6px; margin-bottom: 4px; }}
    .clip-lbl {{ font-size: 0.73rem; color: var(--gold); font-weight: 600; }}
    .clip-txt {{ font-size: 0.84rem; margin-bottom: 6px; color: #F5F2EA; }}
    .clip-ctrl {{ display: flex; align-items: center; gap: 8px; }}
    .clip-ctrl audio {{ height: 30px; flex: 1; min-width: 140px; }}
    .mini-btn {{
      border: 1px solid var(--border); background: var(--panel); color: var(--text);
      padding: 4px 9px; border-radius: 7px; font-size: 0.74rem; cursor: pointer; white-space: nowrap;
    }}
    .mini-btn:hover:not(:disabled) {{ border-color: var(--gold); color: var(--gold); }}
    .clip-err {{ font-size: 0.75rem; color: var(--red); margin-top: 4px; }}

    /* Result Code Export Panel */
    .export-box {{
      background: linear-gradient(135deg, #16221B, #141A21);
      border: 1.5px solid rgba(74,222,128,0.4); border-radius: 18px; padding: 20px 22px; margin-top: 26px;
    }}
    .export-head {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; margin-bottom: 12px; }}
    .export-head h2 {{ margin: 0; font-size: 1.18rem; color: var(--green); }}
    .export-code {{
      width: 100%; min-height: 185px; background: #0B0E12; color: #D8F5E3;
      border: 1px solid var(--border); border-radius: 12px; padding: 14px;
      font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: 0.83rem;
      line-height: 1.5; resize: vertical;
    }}
    .toast {{
      position: fixed; bottom: 20px; left: 50%; transform: translateX(-50%) translateY(20px);
      background: var(--gold); color: #16120A; font-weight: 700; padding: 9px 18px;
      border-radius: 999px; font-size: 0.86rem; opacity: 0; pointer-events: none; transition: all 0.2s ease; z-index: 99;
    }}
    .toast.show {{ opacity: 1; transform: translateX(-50%) translateY(0); }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="hero">
      <div>
        <h1>🪽 Bellerophon Voice Audition Studio (통합 1파일)</h1>
        <p>Gemini Canvas 샌드박스에서 6명 후보(영국 포쉬 3인 · 미국 흑인 스토리텔러 3인)를 바로 생성·비교 청취하고, 고른 결과를 원클릭 코드로 복사해 붙여넣으세요.</p>
      </div>
      <div class="hero-actions">
        <button class="btn btn-primary" id="btnGenAll">▶ 전체 30클립 순차 생성</button>
        <button class="btn" id="btnGenL1All">⚡ 빠른 비교 (6후보 첫 문장만 먼저 생성)</button>
        <button class="btn" id="btnStop" disabled>■ 중지</button>
      </div>
    </header>

    <div class="status-bar">
      <span id="statusText">준비 완료 — 빠른 비교(6클립) 또는 전체 생성(30클립)을 눌러 들어보세요.</span>
      <span id="progressCount">생성 완료: 0 / 30</span>
    </div>

    <div id="editionsRoot"></div>

    <section class="export-box">
      <div class="export-head">
        <div>
          <h2>📋 오디션 확정 결과 코드 (자동 작성 · 채팅창 붙여넣기용)</h2>
          <div style="font-size:0.82rem;color:var(--muted);margin-top:3px;">위에서 에디션 A·B 우승 성우를 선택하면 아래 코드가 실시간 갱신됩니다. 복사해서 그대로 붙여넣어 주세요!</div>
        </div>
        <button class="btn btn-primary" id="btnCopyResult">📋 선택 결과 코드 복사</button>
      </div>
      <textarea class="export-code" id="resultCode" readonly></textarea>
    </section>
  </div>

  <div class="toast" id="toast"></div>

  <script>
    const apiKey = "";
    const DATA = {json.dumps(AUDITION_DATA, ensure_ascii=False)};

    const clipUrls = {{}}; // key: `${{candId}}_${{lineId}}` -> blobUrl
    const picks = {{ posh: 'posh_charon', storyteller: 'story_alnilam' }};
    const tuning = {{
      posh: {{ intensity: 'standard', pace: 'child_clear', note: '' }},
      storyteller: {{ intensity: 'standard', pace: 'child_clear', note: '' }}
    }};
    let stopFlag = false;
    let busy = false;

    function showToast(msg) {{
      const t = document.getElementById('toast');
      t.textContent = msg; t.classList.add('show');
      setTimeout(() => t.classList.remove('show'), 2200);
    }}

    function l16ToFloat32(uint8) {{
      const len = Math.floor(uint8.length / 2);
      const out = new Float32Array(len);
      const dv = new DataView(uint8.buffer, uint8.byteOffset, uint8.byteLength);
      for (let i = 0; i < len; i++) out[i] = dv.getInt16(i * 2, true) / 32768;
      return out;
    }}

    function float32ToWav(floatData, sampleRate) {{
      const buf = new ArrayBuffer(44 + floatData.length * 2);
      const view = new DataView(buf);
      const ws = (o, s) => {{ for (let i = 0; i < s.length; i++) view.setUint8(o + i, s.charCodeAt(i)); }};
      ws(0, 'RIFF'); view.setUint32(4, 36 + floatData.length * 2, true);
      ws(8, 'WAVE'); ws(12, 'fmt '); view.setUint32(16, 16, true);
      view.setUint16(20, 1, true); view.setUint16(22, 1, true);
      view.setUint32(24, sampleRate, true); view.setUint32(28, sampleRate * 2, true);
      view.setUint16(32, 2, true); view.setUint16(34, 16, true);
      ws(36, 'data'); view.setUint32(40, floatData.length * 2, true);
      let off = 44;
      for (let i = 0; i < floatData.length; i++) {{
        const s = Math.max(-1, Math.min(1, floatData[i]));
        view.setInt16(off, s < 0 ? s * 0x8000 : s * 0x7FFF, true);
        off += 2;
      }}
      return new Blob([view], {{ type: 'audio/wav' }});
    }}

    async function generateClip(ed, cand, line) {{
      const key = `${{cand.id}}_${{line.id}}`;
      const btn = document.getElementById(`btn_${{key}}`);
      const errEl = document.getElementById(`err_${{key}}`);
      const audioEl = document.getElementById(`aud_${{key}}`);
      if (btn) {{ btn.disabled = true; btn.textContent = '생성 중...'; }}
      if (errEl) errEl.textContent = '';

      const t = tuning[ed.key];
      const intensityMap = {{
        subtle: 'Keep the accent subtle and understated.',
        standard: 'Use a natural, authentic, well-balanced accent.',
        strong: 'Lean strongly and expressively into the signature accent and swagger while keeping every word intelligible.'
      }};
      const paceMap = {{
        child_clear: 'Unhurried, crystal-clear Lexile 250L child-friendly pace.',
        standard: 'Natural conversational audiobook pace.',
        lively: 'Brisk, energetic cinematic storytelling pace.'
      }};
      const promptText =
        `[STYLE & ACCENT] ${{ed.accentPrompt}} ${{intensityMap[t.intensity]}} ${{paceMap[t.pace]}}\\n` +
        `[CHARACTER] ${{cand.desc}}\\n` +
        `[LINE DIRECTION] ${{line.direction}}\\n` +
        (t.note.trim() ? `[EXTRA NOTE] ${{t.note.trim()}}\\n` : '') +
        `[SPEAK ONLY THIS EXACT TEXT]:\\n${{line.text}}`;

      try {{
        const url = `https://generativelanguage.googleapis.com/v1beta/models/${{encodeURIComponent(DATA.model)}}:generateContent?key=${{apiKey}}`;
        const resp = await fetch(url, {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify({{
            contents: [{{ parts: [{{ text: promptText }}] }}],
            generationConfig: {{
              responseModalities: ['AUDIO'],
              speechConfig: {{ voiceConfig: {{ prebuiltVoiceConfig: {{ voiceName: cand.voice }} }} }}
            }},
            model: DATA.model
          }})
        }});
        if (!resp.ok) {{
          const err = await resp.json().catch(() => ({{}}));
          throw new Error(`HTTP ${{resp.status}}: ${{err.error?.message || '음성 생성 실패'}}`);
        }}
        const data = await resp.json();
        const inlineData = data.candidates?.[0]?.content?.parts?.find(p => p.inlineData)?.inlineData;
        if (!inlineData) throw new Error('음성 데이터가 비어 있습니다. Gemini Canvas 환경에서 실행 중인지 확인하세요.');
        const raw = atob(inlineData.data);
        const bytes = new Uint8Array(raw.length);
        for (let i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
        const rateMatch = (inlineData.mimeType || '').match(/rate=(\d+)/);
        const rate = rateMatch ? parseInt(rateMatch[1], 10) : 24000;
        const wavBlob = float32ToWav(l16ToFloat32(bytes), rate);
        if (clipUrls[key]) URL.revokeObjectURL(clipUrls[key]);
        clipUrls[key] = URL.createObjectURL(wavBlob);
        if (audioEl) {{ audioEl.src = clipUrls[key]; audioEl.style.display = 'block'; }}
        if (btn) btn.textContent = '↻ 재생성';
        updateCount();
        return true;
      }} catch (e) {{
        if (errEl) errEl.textContent = e.message;
        if (btn) btn.textContent = '▶ 재시도';
        return false;
      }} finally {{
        if (btn) btn.disabled = false;
      }}
    }}

    function updateCount() {{
      document.getElementById('progressCount').textContent = `생성 완료: ${{Object.keys(clipUrls).length}} / 30`;
    }}

    function setBusy(state, msg) {{
      busy = state;
      document.getElementById('btnGenAll').disabled = state;
      document.getElementById('btnGenL1All').disabled = state;
      document.getElementById('btnStop').disabled = !state;
      if (msg) document.getElementById('statusText').textContent = msg;
    }}

    async function runBatch(tasks) {{
      if (busy) return;
      stopFlag = false;
      setBusy(true, `순차 생성 시작 (${{tasks.length}}클립)...`);
      let ok = 0;
      for (let i = 0; i < tasks.length; i++) {{
        if (stopFlag) break;
        const {{ ed, cand, line }} = tasks[i];
        document.getElementById('statusText').textContent = `[${{i + 1}}/${{tasks.length}}] ${{cand.voice}} (${{ed.key}}) · ${{line.label}} 생성 중...`;
        const res = await generateClip(ed, cand, line);
        if (res) ok++;
        await new Promise(r => setTimeout(r, 450));
      }}
      setBusy(false, stopFlag ? `중지됨 (${{ok}}개 완료)` : `완료! (${{ok}} / ${{tasks.length}} 클립 생성됨)`);
    }}

    async function playCandidateSeq(candId) {{
      for (const line of DATA.lines) {{
        const a = document.getElementById(`aud_${{candId}}_${{line.id}}`);
        if (!a || !a.src) continue;
        await new Promise(res => {{
          a.onended = res;
          a.onerror = res;
          a.play().catch(res);
        }});
      }}
    }}

    function pickCandidate(edKey, candId) {{
      picks[edKey] = candId;
      document.querySelectorAll(`[data-ed="${{edKey}}"]`).forEach(card => {{
        const isMe = card.dataset.cand === candId;
        card.classList.toggle('is-picked', isMe);
        const pb = card.querySelector('.btn-pick');
        if (pb) {{
          pb.classList.toggle('selected', isMe);
          pb.textContent = isMe ? '✓ 선택됨' : '이 성우 선택';
        }}
      }});
      updateResultCode();
    }}

    function updateResultCode() {{
      const findCand = (edKey, cid) => {{
        const ed = DATA.editions.find(e => e.key === edKey);
        return ed.candidates.find(c => c.id === cid);
      }};
      const pCand = findCand('posh', picks.posh);
      const sCand = findCand('storyteller', picks.storyteller);
      const payload = {{
        project: 'bellerophon-reader',
        audition_status: 'approved',
        editions: {{
          posh_british: {{
            voice: pCand.voice,
            candidate_id: pCand.id,
            accent_intensity: tuning.posh.intensity,
            pace: tuning.posh.pace,
            note: tuning.posh.note.trim() || undefined
          }},
          african_american_storyteller: {{
            voice: sCand.voice,
            candidate_id: sCand.id,
            accent_intensity: tuning.storyteller.intensity,
            pace: tuning.storyteller.pace,
            note: tuning.storyteller.note.trim() || undefined
          }}
        }}
      }};
      const text =
        `[BELLEROPHON AUDITION RESULT]\\n` +
        `에디션 A (영국 포쉬): ${{pCand.voice}} | 강도=${{tuning.posh.intensity}} | 속도=${{tuning.posh.pace}}\\n` +
        `에디션 B (미국 흑인 스토리텔러): ${{sCand.voice}} | 강도=${{tuning.storyteller.intensity}} | 속도=${{tuning.storyteller.pace}}\\n` +
        `\`\`\`json\\n${{JSON.stringify(payload, null, 2)}}\\n\`\`\`\\n` +
        `위 오디션 결과대로 Ch 1~11 전체 듀얼 오디오북 본 제작을 진행해 줘.`;
      document.getElementById('resultCode').value = text;
    }}

    function render() {{
      const root = document.getElementById('editionsRoot');
      root.innerHTML = DATA.editions.map(ed => `
        <section class="edition-box">
          <div class="ed-head">
            <div>
              <h2>${{ed.title}}</h2>
              <p>${{ed.subtitle}}</p>
            </div>
            <button class="btn" onclick="genEdition('${{ed.key}}')">▶ 이 에디션 15클립 생성</button>
          </div>
          <div class="ed-tuning">
            <label>억양 강도:
              <select onchange="setTune('${{ed.key}}','intensity',this.value)">
                <option value="subtle">담백하게</option>
                <option value="standard" selected>표준 (권장)</option>
                <option value="strong">강하게</option>
              </select>
            </label>
            <label>읽기 속도:
              <select onchange="setTune('${{ed.key}}','pace',this.value)">
                <option value="child_clear" selected>어린이 또렷한 속도 (권장)</option>
                <option value="standard">표준 오디오북</option>
                <option value="lively">경쾌하게</option>
              </select>
            </label>
            <label style="flex:1;min-width:180px;">추가 메모:
              <input type="text" style="flex:1;width:100%;" placeholder="예: 조금 더 낮은 저음, 대사 연기 강하게..." oninput="setTune('${{ed.key}}','note',this.value)" />
            </label>
          </div>
          <div class="cand-grid">
            ${{ed.candidates.map(c => `
              <article class="cand-card ${{picks[ed.key] === c.id ? 'is-picked' : ''}}" data-ed="${{ed.key}}" data-cand="${{c.id}}">
                <div class="cand-top">
                  <div>
                    <div class="cand-name">${{c.voice}} <span class="cand-tag">${{c.tag}}</span></div>
                    <div class="cand-desc">${{c.desc}}</div>
                  </div>
                  <button class="btn btn-pick ${{picks[ed.key] === c.id ? 'selected' : ''}}" onclick="pickCandidate('${{ed.key}}','${{c.id}}')">${{picks[ed.key] === c.id ? '✓ 선택됨' : '이 성우 선택'}}</button>
                </div>
                <div class="cand-btns">
                  <button class="btn" onclick="genCand('${{ed.key}}','${{c.id}}')">▶ 5문장 생성</button>
                  <button class="btn" onclick="playCandidateSeq('${{c.id}}')">🔊 5문장 연속 듣기</button>
                </div>
                <div class="clip-list">
                  ${{DATA.lines.map(l => `
                    <div class="clip-row">
                      <div class="clip-head">
                        <span class="clip-lbl">${{l.id}} · ${{l.label}}</span>
                        <button class="mini-btn" id="btn_${{c.id}}_${{l.id}}" onclick="genOne('${{ed.key}}','${{c.id}}','${{l.id}}')">▶ 생성</button>
                      </div>
                      <div class="clip-txt">${{l.text}}</div>
                      <div class="clip-ctrl">
                        <audio id="aud_${{c.id}}_${{l.id}}" controls style="display:none;"></audio>
                      </div>
                      <div class="clip-err" id="err_${{c.id}}_${{l.id}}"></div>
                    </div>
                  `).join('')}}
                </div>
              </article>
            `).join('')}}
          </div>
        </section>
      `).join('');
      updateResultCode();
    }}

    window.setTune = (edKey, field, val) => {{ tuning[edKey][field] = val; updateResultCode(); }};
    window.pickCandidate = pickCandidate;
    window.playCandidateSeq = playCandidateSeq;
    window.genOne = (edKey, candId, lineId) => {{
      const ed = DATA.editions.find(e => e.key === edKey);
      const cand = ed.candidates.find(c => c.id === candId);
      const line = DATA.lines.find(l => l.id === lineId);
      generateClip(ed, cand, line);
    }};
    window.genCand = (edKey, candId) => {{
      const ed = DATA.editions.find(e => e.key === edKey);
      const cand = ed.candidates.find(c => c.id === candId);
      runBatch(DATA.lines.map(line => ({{ ed, cand, line }})));
    }};
    window.genEdition = (edKey) => {{
      const ed = DATA.editions.find(e => e.key === edKey);
      const tasks = [];
      ed.candidates.forEach(cand => DATA.lines.forEach(line => tasks.push({{ ed, cand, line }})));
      runBatch(tasks);
    }};

    document.getElementById('btnGenAll').addEventListener('click', () => {{
      const tasks = [];
      DATA.editions.forEach(ed => ed.candidates.forEach(cand => DATA.lines.forEach(line => tasks.push({{ ed, cand, line }}))));
      runBatch(tasks);
    }});
    document.getElementById('btnGenL1All').addEventListener('click', () => {{
      const tasks = [];
      const line = DATA.lines[0];
      DATA.editions.forEach(ed => ed.candidates.forEach(cand => tasks.push({{ ed, cand, line }})));
      runBatch(tasks);
    }});
    document.getElementById('btnStop').addEventListener('click', () => {{ stopFlag = true; }});
    document.getElementById('btnCopyResult').addEventListener('click', async () => {{
      const txt = document.getElementById('resultCode').value;
      try {{
        await navigator.clipboard.writeText(txt);
        showToast('선택 결과 코드가 복사되었습니다! 채팅창에 붙여넣으세요.');
      }} catch {{
        document.getElementById('resultCode').select();
        document.execCommand('copy');
        showToast('선택 결과 코드가 복사되었습니다!');
      }}
    }});

    render();
  </script>
</body>
</html>
"""

studio_path = AUD_DIR / "BELLEROPHON_AUDITION_STUDIO_CANVAS.html"
studio_path.write_text(studio_html, encoding="utf-8")
studio_bytes = studio_path.read_bytes()
studio_sha = hashlib.sha256(studio_bytes).hexdigest()

# Clean 1-click copy index.html for the unified single HTML
copy_index_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Bellerophon 통합 성우 오디션 — Gemini Canvas 코드 복사</title>
  <style>
    :root {{ --bg:#F3EFE6; --card:#FCF9F2; --text:#221E18; --muted:#6D6559; --accent:#B68A1E; --border:rgba(45,38,28,0.14); }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--bg); color:var(--text); font-family:-apple-system,BlinkMacSystemFont,'Malgun Gothic',sans-serif; padding:28px 18px 60px; }}
    .wrap {{ max-width:860px; margin:0 auto; }}
    .card {{ background:var(--card); border:1px solid var(--border); border-radius:18px; padding:24px 26px; box-shadow:0 12px 32px rgba(34,28,18,0.08); }}
    h1 {{ margin:0 0 8px; font-size:1.5rem; }}
    p {{ margin:0 0 14px; color:var(--muted); line-height:1.6; }}
    .meta {{ background:rgba(182,138,30,0.09); border:1px solid rgba(182,138,30,0.28); border-radius:12px; padding:12px 14px; font-size:0.86rem; margin-bottom:18px; }}
    .actions {{ display:flex; gap:10px; flex-wrap:wrap; margin-bottom:14px; }}
    .btn {{
      border:1px solid var(--border); background:#fff; color:var(--text); padding:11px 18px;
      border-radius:11px; font-size:0.94rem; font-weight:700; cursor:pointer; text-decoration:none; display:inline-flex; align-items:center; gap:6px;
    }}
    .btn-primary {{ background:var(--accent); color:#fff; border-color:var(--accent); }}
    .btn-primary:hover {{ filter:brightness(1.06); }}
    .status {{ font-size:0.86rem; color:var(--accent); font-weight:600; min-height:22px; }}
    textarea {{
      width:100%; height:220px; margin-top:12px; border-radius:12px; border:1px solid var(--border);
      padding:12px; font-family:ui-monospace,Consolas,monospace; font-size:0.78rem; background:#fff; display:none;
    }}
    ol {{ padding-left:20px; color:var(--muted); line-height:1.7; font-size:0.9rem; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="card">
      <h1>🪽 Bellerophon 통합 성우 오디션 스튜디오 (1파일)</h1>
      <p>영국 귀족 갱스터 포쉬(3인: <strong>Charon · Orus · Algieba</strong>) + 미국 흑인 스토리텔러(3인: <strong>Alnilam · Umbriel · Sadachbia</strong>) 총 6후보 × 5문장을 <strong>Gemini Canvas 샌드박스 1개 화면</strong>에서 바로 생성·청취하고, 우승 성우를 고르면 붙여넣기용 결과 코드가 자동 작성됩니다.</p>

      <div class="meta">
        <div><strong>파일명:</strong> BELLEROPHON_AUDITION_STUDIO_CANVAS.html</div>
        <div><strong>크기:</strong> {len(studio_bytes):,} bytes · <strong>SHA-256:</strong> <code>{studio_sha[:16]}…</code></div>
      </div>

      <div class="actions">
        <button class="btn btn-primary" id="btnCopy">📋 통합 오디션 HTML 코드 1클릭 복사</button>
        <button class="btn" id="btnShow">수동 복사 영역 열기</button>
        <a class="btn" href="DRAMA_SCRIPT.html" target="_blank">📄 검수 대본 보기</a>
        <a class="btn" href="../index.html">📖 리더로 돌아가기</a>
      </div>
      <div class="status" id="status"></div>
      <textarea id="manualBox" readonly></textarea>

      <ol>
        <li>위 <strong>[통합 오디션 HTML 코드 1클릭 복사]</strong> 버튼을 누릅니다.</li>
        <li><strong>Gemini Canvas</strong> 코드 편집기에 붙여넣고 실행합니다.</li>
        <li><strong>[⚡ 빠른 비교 (6후보 첫 문장)]</strong> 또는 <strong>[▶ 전체 30클립]</strong>으로 바로 들어본 뒤, 각 에디션의 <strong>[이 성우 선택]</strong>을 클릭합니다.</li>
        <li>하단에 자동 작성된 <strong>[📋 선택 결과 코드 복사]</strong>를 눌러 채팅창에 붙여넣어 주시면 바로 Ch 1~11 본 제작을 시작합니다.</li>
      </ol>
    </div>
  </div>

  <script>
    const TARGET = 'BELLEROPHON_AUDITION_STUDIO_CANVAS.html';
    const EXPECTED_BYTES = {len(studio_bytes)};
    let cachedCode = null;

    async function loadVerifiedHtml() {{
      if (cachedCode) return cachedCode;
      const resp = await fetch(TARGET, {{ cache: 'no-store' }});
      if (!resp.ok) throw new Error('HTTP ' + resp.status);
      const text = await resp.text();
      const bytes = new TextEncoder().encode(text).length;
      if (bytes !== EXPECTED_BYTES) {{
        console.warn('Byte diff (line endings):', bytes, EXPECTED_BYTES);
      }}
      cachedCode = text;
      return text;
    }}

    document.getElementById('btnCopy').addEventListener('click', async () => {{
      const st = document.getElementById('status');
      try {{
        st.textContent = '검증 후 복사 중...';
        const code = await loadVerifiedHtml();
        await navigator.clipboard.writeText(code);
        st.textContent = `✓ 복사 완료! (${{code.length.toLocaleString()}}자) — 이제 Gemini Canvas에 Ctrl+V로 붙여넣어 실행하세요.`;
      }} catch (e) {{
        st.textContent = '클립보드 자동 복사 제한 — 아래 수동 복사 영역에서 Ctrl+A → Ctrl+C 해주세요.';
        const box = document.getElementById('manualBox');
        box.style.display = 'block';
        box.value = await loadVerifiedHtml();
        box.select();
      }}
    }});

    document.getElementById('btnShow').addEventListener('click', async () => {{
      const box = document.getElementById('manualBox');
      box.style.display = box.style.display === 'block' ? 'none' : 'block';
      if (box.style.display === 'block' && !box.value) {{
        box.value = await loadVerifiedHtml();
      }}
    }});
  </script>
</body>
</html>
"""

(AUD_DIR / "index.html").write_text(copy_index_html, encoding="utf-8")
print(f"Built unified Audition Studio HTML: {len(studio_bytes)} bytes, SHA256={studio_sha[:16]}")
