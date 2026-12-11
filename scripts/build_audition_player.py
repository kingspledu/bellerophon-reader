import json
import shutil
from pathlib import Path

ROOT = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\bellerophon-reader")
AUD = ROOT / "audition"
AUDIO_DIR = AUD / "audio"

# Preserve previous canvas copy page at canvas-copy.html
if (AUD / "index.html").exists() and not (AUD / "canvas-copy.html").exists():
    shutil.copy2(AUD / "index.html", AUD / "canvas-copy.html")

c01_idx = json.loads((AUDIO_DIR / "c01" / "BEL_AUD_C01_V01_MP3_INDEX.json").read_text(encoding="utf-8"))
c02_idx = json.loads((AUDIO_DIR / "c02" / "BEL_AUD_C02_V01_MP3_INDEX.json").read_text(encoding="utf-8"))

LINE_LABELS = [
    "L1 · Ch.1 도입 (Bellerophon 발음)",
    "L2 · Ch.4 긴장 (키메라 화염)",
    "L3 · Ch.6 리듬 (Up, up, up)",
    "L4 · Ch.1 대사↔서술 전환",
    "L5 · Ch.11 따뜻한 교훈 마무리",
]

def group_by_candidate(idx_data, folder_rel):
    by_voice = {}
    order = []
    for seg in idx_data["segments"]:
        v = seg["voice"]
        if v not in by_voice:
            by_voice[v] = {
                "voice": v,
                "speaker": seg["speaker"],
                "clips": []
            }
            order.append(v)
        c_idx = len(by_voice[v]["clips"])
        by_voice[v]["clips"].append({
            "idx": c_idx,
            "label": LINE_LABELS[c_idx] if c_idx < len(LINE_LABELS) else f"L{c_idx+1}",
            "text": seg["text"],
            "src": f"{folder_rel}/{seg['filename']}",
        })
    return [by_voice[v] for v in order]

editions_payload = [
    {
        "key": "posh",
        "title": "Edition A · 영국 귀족 갱스터 포쉬 (The Gentlemen 스타일)",
        "subtitle": "실제 생성 완료 · 15개 192kbps MP3 (Charon · Orus · Algieba)",
        "candidates": group_by_candidate(c01_idx, "audio/c01"),
    },
    {
        "key": "storyteller",
        "title": "Edition B · 미국 흑인 스토리텔러 (African American Storyteller)",
        "subtitle": "실제 생성 완료 · 15개 192kbps MP3 (Alnilam · Umbriel · Sadachbia)",
        "candidates": group_by_candidate(c02_idx, "audio/c02"),
    },
]

player_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Bellerophon 성우 오디션 심사 페이지 (30 MP3)</title>
  <style>
    :root {{
      --bg: #0F1216; --panel: #171C23; --card: #1E242E; --border: rgba(255,255,255,0.10);
      --text: #ECE8DF; --muted: #9FA6B2; --gold: #E4B956; --gold-soft: rgba(228,185,86,0.16);
      --green: #4ADE80; --green-soft: rgba(74,222,128,0.16);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; background: var(--bg); color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Malgun Gothic', sans-serif;
      line-height: 1.5; padding-bottom: 50px;
    }}
    .wrap {{ max-width: 1180px; margin: 0 auto; padding: 22px 18px 48px; }}
    .hero {{
      background: linear-gradient(135deg, #1B222D, #131820);
      border: 1px solid var(--border); border-radius: 18px; padding: 22px 24px; margin-bottom: 20px;
      display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap;
    }}
    .hero h1 {{ margin: 0 0 6px; font-size: 1.48rem; color: var(--gold); }}
    .hero p {{ margin: 0; color: var(--muted); font-size: 0.9rem; }}
    .top-links {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    .btn {{
      border: 1px solid var(--border); background: var(--card); color: var(--text);
      padding: 8px 14px; border-radius: 10px; font-size: 0.84rem; font-weight: 600;
      cursor: pointer; text-decoration: none; display: inline-flex; align-items: center; gap: 6px;
      transition: all 0.15s ease;
    }}
    .btn:hover {{ border-color: var(--gold); color: var(--gold); }}
    .btn.active, .btn-primary {{ background: var(--gold); color: #16120A; border-color: var(--gold); }}
    .btn-primary:hover {{ filter: brightness(1.07); color: #16120A; }}
    .btn-pick.selected {{ background: var(--green-soft); border-color: var(--green); color: var(--green); }}
    .mode-bar {{
      display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
      margin-bottom: 18px; background: var(--panel); border: 1px solid var(--border);
      border-radius: 12px; padding: 10px 14px;
    }}
    .edition-box {{
      background: var(--panel); border: 1px solid var(--border); border-radius: 18px;
      padding: 18px 20px; margin-bottom: 24px;
    }}
    .ed-head {{
      display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; flex-wrap: wrap;
      padding-bottom: 12px; margin-bottom: 14px; border-bottom: 1px solid var(--border);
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
      padding: 15px; display: flex; flex-direction: column; gap: 10px; transition: border-color 0.16s ease;
    }}
    .cand-card.is-picked {{ border-color: var(--green); box-shadow: 0 0 0 1px rgba(74,222,128,0.28); }}
    .cand-top {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 8px; }}
    .cand-name {{ font-size: 1.08rem; font-weight: 700; color: var(--gold); }}
    .cand-sub {{ font-size: 0.8rem; color: var(--muted); }}
    .clip-row {{
      background: rgba(0,0,0,0.24); border: 1px solid var(--border); border-radius: 10px; padding: 9px 10px;
    }}
    .clip-row.playing {{ border-color: var(--gold); background: rgba(228,185,86,0.09); }}
    .clip-lbl {{ font-size: 0.73rem; color: var(--gold); font-weight: 600; margin-bottom: 2px; }}
    .clip-txt {{ font-size: 0.85rem; margin-bottom: 6px; color: #F5F2EA; }}
    .clip-row audio {{ width: 100%; height: 32px; display: block; }}

    /* Sentence A/B/C Direct Compare View */
    .cmp-list {{ display: flex; flex-direction: column; gap: 12px; }}
    .cmp-card {{
      background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 14px 16px;
    }}
    .cmp-q {{ font-size: 1.02rem; font-weight: 600; margin: 4px 0 10px; color: #fff; }}
    .cmp-cols {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 10px; }}
    .cmp-item {{ background: rgba(0,0,0,0.24); border: 1px solid var(--border); border-radius: 10px; padding: 10px; }}
    .cmp-item.is-picked {{ border-color: var(--green); }}
    .cmp-item-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; font-size: 0.85rem; font-weight: 700; }}
    .cmp-item audio {{ width: 100%; height: 32px; }}

    .export-box {{
      background: linear-gradient(135deg, #16221B, #141A21);
      border: 1.5px solid rgba(74,222,128,0.42); border-radius: 18px; padding: 20px 22px; margin-top: 26px;
    }}
    .export-head {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; margin-bottom: 12px; }}
    .export-head h2 {{ margin: 0; font-size: 1.18rem; color: var(--green); }}
    .export-code {{
      width: 100%; min-height: 195px; background: #0B0E12; color: #D8F5E3;
      border: 1px solid var(--border); border-radius: 12px; padding: 14px;
      font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: 0.83rem; line-height: 1.5;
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
        <h1>🎧 Bellerophon 성우 오디션 심사 페이지 (실제 MP3 30클립)</h1>
        <p>Gemini Canvas에서 생성된 30개 고음질 MP3(192kbps)를 바로 들어보고 우승 성우 2명을 고르세요. 고르면 하단에 채팅창 붙여넣기용 확정 코드가 자동 작성됩니다.</p>
      </div>
      <div class="top-links">
        <a class="btn" href="../index.html">📖 본문 리더</a>
        <a class="btn" href="DRAMA_SCRIPT.html" target="_blank">📄 검수 대본</a>
        <a class="btn" href="canvas-copy.html">📋 Canvas 코드 복사</a>
      </div>
    </header>

    <div class="mode-bar">
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <button class="btn active" id="modeCompare">⚡ 문장별 3인 직비교 (추천)</button>
        <button class="btn" id="modeCandidate">🎙 후보별 5문장 연속 듣기</button>
      </div>
      <span id="nowPlaying" style="font-size:0.84rem;color:var(--muted);">원하는 클립의 ▶ 재생 버튼을 눌러 들어보세요.</span>
    </div>

    <div id="root"></div>

    <section class="export-box">
      <div class="export-head">
        <div>
          <h2>📋 오디션 확정 결과 코드 (자동 작성 · 채팅창 붙여넣기용)</h2>
          <div style="font-size:0.82rem;color:var(--muted);margin-top:3px;">에디션 A·B에서 각각 우승 성우를 선택하고 [선택 결과 코드 복사]를 눌러 채팅창에 붙여넣어 주세요.</div>
        </div>
        <button class="btn btn-primary" id="btnCopyResult">📋 선택 결과 코드 복사</button>
      </div>
      <textarea class="export-code" id="resultCode" readonly></textarea>
    </section>
  </div>

  <div class="toast" id="toast"></div>

  <script>
    const EDITIONS = {json.dumps(editions_payload, ensure_ascii=False)};
    let viewMode = 'compare'; // 'compare' | 'candidate'
    const picks = {{
      posh: EDITIONS[0].candidates[0].voice,
      storyteller: EDITIONS[1].candidates[0].voice
    }};
    const tuning = {{
      posh: {{ intensity: 'standard', pace: 'child_clear', note: '' }},
      storyteller: {{ intensity: 'standard', pace: 'child_clear', note: '' }}
    }};
    let seqStop = false;

    function showToast(msg) {{
      const t = document.getElementById('toast');
      t.textContent = msg; t.classList.add('show');
      setTimeout(() => t.classList.remove('show'), 2200);
    }}

    function stopAllAudioExcept(activeEl) {{
      document.querySelectorAll('audio').forEach(a => {{
        if (a !== activeEl && !a.paused) a.pause();
      }});
      document.querySelectorAll('.clip-row.playing').forEach(r => r.classList.remove('playing'));
    }}

    function wireExclusiveAudio() {{
      document.querySelectorAll('audio').forEach(a => {{
        a.addEventListener('play', () => {{
          stopAllAudioExcept(a);
          const row = a.closest('.clip-row');
          if (row) row.classList.add('playing');
          document.getElementById('nowPlaying').textContent = '재생 중: ' + (a.dataset.title || '');
        }});
      }});
    }}

    async function playSeq(edKey, voice) {{
      seqStop = true;
      await new Promise(r => setTimeout(r, 50));
      seqStop = false;
      const list = Array.from(document.querySelectorAll(`audio[data-ed="${{edKey}}"][data-voice="${{voice}}"]`));
      for (const a of list) {{
        if (seqStop) break;
        a.currentTime = 0;
        await new Promise(res => {{
          const done = () => {{ a.removeEventListener('ended', done); a.removeEventListener('pause', done); res(); }};
          a.addEventListener('ended', done);
          a.play().catch(done);
        }});
        if (seqStop) break;
        await new Promise(r => setTimeout(r, 350));
      }}
    }}

    function pickVoice(edKey, voice) {{
      picks[edKey] = voice;
      render();
      showToast(`${{edKey === 'posh' ? '영국 포쉬' : '미국 흑인 스토리텔러'}} 선택: ${{voice}}`);
    }}

    function setTune(edKey, field, val) {{
      tuning[edKey][field] = val;
      updateResultCode();
    }}

    function updateResultCode() {{
      const payload = {{
        project: 'bellerophon-reader',
        audition_status: 'approved',
        editions: {{
          posh_british: {{
            voice: picks.posh,
            accent_intensity: tuning.posh.intensity,
            pace: tuning.posh.pace,
            note: tuning.posh.note.trim() || undefined
          }},
          african_american_storyteller: {{
            voice: picks.storyteller,
            accent_intensity: tuning.storyteller.intensity,
            pace: tuning.storyteller.pace,
            note: tuning.storyteller.note.trim() || undefined
          }}
        }}
      }};
      document.getElementById('resultCode').value =
        `[BELLEROPHON AUDITION RESULT]\\n` +
        `에디션 A (영국 포쉬): ${{picks.posh}} | 강도=${{tuning.posh.intensity}} | 속도=${{tuning.posh.pace}}\\n` +
        `에디션 B (미국 흑인 스토리텔러): ${{picks.storyteller}} | 강도=${{tuning.storyteller.intensity}} | 속도=${{tuning.storyteller.pace}}\\n` +
        `\`\`\`json\\n${{JSON.stringify(payload, null, 2)}}\\n\`\`\`\\n` +
        `위 오디션 결과대로 Ch 1~11 전체 듀얼 오디오북 본 제작을 진행해 줘.`;
    }}

    function render() {{
      const root = document.getElementById('root');
      root.innerHTML = EDITIONS.map(ed => {{
        const pickBar = `
          <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;">
            ${{ed.candidates.map(c => `
              <button class="btn btn-pick ${{picks[ed.key] === c.voice ? 'selected' : ''}}" onclick="pickVoice('${{ed.key}}','${{c.voice}}')">
                ${{picks[ed.key] === c.voice ? '✓ ' : ''}}${{c.voice}} 선택
              </button>
            `).join('')}}
          </div>`;

        const tuningBar = `
          <div class="ed-tuning">
            <label>본 제작 억양 강도:
              <select onchange="setTune('${{ed.key}}','intensity',this.value)">
                <option value="subtle" ${{tuning[ed.key].intensity==='subtle'?'selected':''}}>담백하게</option>
                <option value="standard" ${{tuning[ed.key].intensity==='standard'?'selected':''}}>표준 (권장)</option>
                <option value="strong" ${{tuning[ed.key].intensity==='strong'?'selected':''}}>강하게</option>
              </select>
            </label>
            <label>읽기 속도:
              <select onchange="setTune('${{ed.key}}','pace',this.value)">
                <option value="child_clear" ${{tuning[ed.key].pace==='child_clear'?'selected':''}}>어린이 또렷한 속도 (권장)</option>
                <option value="standard" ${{tuning[ed.key].pace==='standard'?'selected':''}}>표준 오디오북</option>
                <option value="lively" ${{tuning[ed.key].pace==='lively'?'selected':''}}>경쾌하게</option>
              </select>
            </label>
            <label style="flex:1;min-width:180px;">추가 메모:
              <input type="text" style="flex:1;width:100%;" value="${{tuning[ed.key].note.replace(/"/g,'&quot;')}}" placeholder="예: 영국 발음 더 진하게, 속도 조금 느리게..." oninput="setTune('${{ed.key}}','note',this.value)" />
            </label>
          </div>`;

        let bodyHtml = '';
        if (viewMode === 'compare') {{
          const lineCount = ed.candidates[0].clips.length;
          const rows = [];
          for (let i = 0; i < lineCount; i++) {{
            const sample = ed.candidates[0].clips[i];
            rows.push(`
              <div class="cmp-card">
                <div class="clip-lbl">${{sample.label}}</div>
                <div class="cmp-q">${{sample.text}}</div>
                <div class="cmp-cols">
                  ${{ed.candidates.map(c => {{
                    const cl = c.clips[i];
                    return `
                      <div class="cmp-item ${{picks[ed.key] === c.voice ? 'is-picked' : ''}}">
                        <div class="cmp-item-head">
                          <span>${{c.voice}}</span>
                          <button class="btn btn-pick ${{picks[ed.key] === c.voice ? 'selected' : ''}}" style="padding:3px 9px;font-size:0.74rem;" onclick="pickVoice('${{ed.key}}','${{c.voice}}')">${{picks[ed.key] === c.voice ? '✓ 선택됨' : '선택'}}</button>
                        </div>
                        <audio controls preload="metadata" src="${{cl.src}}" data-ed="${{ed.key}}" data-voice="${{c.voice}}" data-title="${{c.voice}} · ${{cl.label}}"></audio>
                      </div>`;
                  }}).join('')}}
                </div>
              </div>`);
          }}
          bodyHtml = `<div class="cmp-list">${{rows.join('')}}</div>`;
        }} else {{
          bodyHtml = `
            <div class="cand-grid">
              ${{ed.candidates.map(c => `
                <article class="cand-card ${{picks[ed.key] === c.voice ? 'is-picked' : ''}}">
                  <div class="cand-top">
                    <div>
                      <div class="cand-name">${{c.voice}}</div>
                      <div class="cand-sub">${{c.speaker}}</div>
                    </div>
                    <button class="btn btn-pick ${{picks[ed.key] === c.voice ? 'selected' : ''}}" onclick="pickVoice('${{ed.key}}','${{c.voice}}')">${{picks[ed.key] === c.voice ? '✓ 선택됨' : '이 성우 선택'}}</button>
                  </div>
                  <button class="btn" onclick="playSeq('${{ed.key}}','${{c.voice}}')">🔊 5문장 연속 듣기</button>
                  ${{c.clips.map(cl => `
                    <div class="clip-row">
                      <div class="clip-lbl">${{cl.label}}</div>
                      <div class="clip-txt">${{cl.text}}</div>
                      <audio controls preload="metadata" src="${{cl.src}}" data-ed="${{ed.key}}" data-voice="${{c.voice}}" data-title="${{c.voice}} · ${{cl.label}}"></audio>
                    </div>`).join('')}}
                </article>`).join('')}}
            </div>`;
        }}

        return `
          <section class="edition-box">
            <div class="ed-head">
              <div>
                <h2>${{ed.title}}</h2>
                <p>${{ed.subtitle}}</p>
              </div>
              ${{pickBar}}
            </div>
            ${{tuningBar}}
            ${{bodyHtml}}
          </section>`;
      }}).join('');

      wireExclusiveAudio();
      updateResultCode();
    }}

    window.pickVoice = pickVoice;
    window.setTune = setTune;
    window.playSeq = playSeq;

    document.getElementById('modeCompare').addEventListener('click', () => {{
      viewMode = 'compare';
      document.getElementById('modeCompare').classList.add('active');
      document.getElementById('modeCandidate').classList.remove('active');
      render();
    }});
    document.getElementById('modeCandidate').addEventListener('click', () => {{
      viewMode = 'candidate';
      document.getElementById('modeCandidate').classList.add('active');
      document.getElementById('modeCompare').classList.remove('active');
      render();
    }});
    document.getElementById('btnCopyResult').addEventListener('click', async () => {{
      const txt = document.getElementById('resultCode').value;
      try {{
        await navigator.clipboard.writeText(txt);
        showToast('선택 결과 코드가 복사되었습니다! 채팅창에 Ctrl+V 해주세요.');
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

(AUD / "index.html").write_text(player_html, encoding="utf-8")
print("Built live MP3 Audition Judging Webpage at", AUD / "index.html")
