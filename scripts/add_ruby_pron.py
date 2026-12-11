import json
import re
from pathlib import Path

ROOT = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\bellerophon-reader")
DATA_DIR = ROOT / "data"
SRC_MD = Path(r"C:\Users\고보민\Downloads\bellerophon.md")

# 1. Update vocab_data.js with missing proper nouns + tricky phonics words + ruby flags
raw_md = SRC_MD.read_text(encoding="utf-8")
ch_matches = list(re.finditer(r"^## (\d+)\.\s+(.+)$", raw_md, re.MULTILINE))
word_pages = {}
for i, m in enumerate(ch_matches):
    ch_num = int(m.group(1))
    s = m.end()
    e = ch_matches[i + 1].start() if i + 1 < len(ch_matches) else raw_md.find("\n---", s)
    body = raw_md[s:e]
    for w in re.findall(r"[A-Za-z]+", body):
        word_pages.setdefault(w.lower(), set()).add(ch_num)

vpath = DATA_DIR / "vocab_data.js"
vdata = json.loads(vpath.read_text(encoding="utf-8").split("=", 1)[1].strip().rstrip(";"))
vdict = vdata["dict"]

# Add missing proper nouns & silent-letter / tricky words
NEW_WORDS = [
    ("glaucus", "", "n.", "PN", "GLAW-kus", "글라우코스", "Bellerophon's father, a king of Corinth."),
    ("sisyphus", "", "n.", "PN", "SIS-ih-fus", "시시포스", "Bellerophon's grandfather, a famous king of Corinth."),
    ("daughter", "", "n.", "L1", "DAW-ter", "딸", "A female child of parents."),
    ("fought", "fight", "v.", "L1", "FAWT", "싸웠다", "Past tense of fight; battled against something."),
    ("thought", "think", "v.", "L1", "THAWT", "생각했다", "Past tense of think; had an idea in your mind."),
    ("through", "", "prep.", "L1", "THROO", "~을 통과하여", "In one side and out the other side."),
    ("knew", "know", "v.", "L1", "NOO", "알았다", "Past tense of know; understood or was sure of."),
    ("mountains", "mountain", "n.", "L1", "MOWN-tinz", "산들", "Very high rocky hills rising into the sky."),
    ("people", "", "n.", "L1", "PEE-pul", "사람들", "Men, women, and children."),
]

for (w, lemma, pos, level, pron, ko, en) in NEW_WORDS:
    if w not in vdict:
        vdict[w] = {
            "w": w,
            "display": w.capitalize() if level == "PN" else w,
            "lemma": lemma,
            "pos": pos,
            "level": level,
            "pron": pron,
            "ko": ko,
            "en": en,
            "pages": sorted(word_pages.get(w, set())),
        }

# Standardize stressed uppercase + lowercase + hyphen respelling for all 40 selected Ruby words
RUBY_PRONS = {
    # 18 Proper Nouns
    "bellerophon": "beh-LAIR-uh-fon",
    "pegasus": "PEG-uh-sus",
    "chimera": "ky-MEER-uh",
    "athena": "uh-THEE-nuh",
    "zeus": "ZOOS",
    "poseidon": "poh-SY-dun",
    "glaucus": "GLAW-kus",
    "sisyphus": "SIS-ih-fus",
    "corinth": "KOR-inth",
    "proetus": "PREE-tus",
    "iobates": "eye-OB-uh-teez",
    "lycia": "LISH-ee-uh",
    "perseus": "PUR-see-us",
    "medusa": "meh-DOO-suh",
    "peirene": "py-REE-nee",
    "olympus": "oh-LIM-pus",
    "solymi": "SOL-ih-my",
    "amazons": "AM-uh-zonz",
    # 22+ Tricky / Silent-letter / Multi-syllable Words (incl. plural forms)
    "daughter": "DAW-ter",
    "fought": "FAWT",
    "thought": "THAWT",
    "through": "THROO",
    "climbed": "KLYMD",
    "knew": "NOO",
    "beautiful": "BYOO-tih-ful",
    "special": "SPESH-ul",
    "bridle": "BRY-dul",
    "people": "PEE-pul",
    "mountains": "MOWN-tinz",
    "worried": "WUR-eed",
    "afraid": "uh-FRAYD",
    "believed": "bih-LEEVD",
    "adventure": "ad-VEN-cher",
    "adventures": "ad-VEN-cherz",
    "terrible": "TAIR-uh-bul",
    "dangerous": "DAYN-jer-us",
    "defeated": "dih-FEE-tid",
    "wonderful": "WUN-der-ful",
    "famous": "FAY-mus",
    "goddess": "GOD-is",
    "wisdom": "WIZ-dum",
}

for k, entry in vdict.items():
    if k in RUBY_PRONS:
        entry["pron"] = RUBY_PRONS[k]
        entry["ruby"] = True
    else:
        entry["ruby"] = False

# Recalculate stats
levels = {}
for v in vdict.values():
    levels[v["level"]] = levels.get(v["level"], 0) + 1
vdata["stats"] = {
    "total_words": len(vdict),
    "total_phrases": 0,
    "with_pron": sum(1 for v in vdict.values() if v.get("pron")),
    "ruby_words": sum(1 for v in vdict.values() if v.get("ruby")),
    "levels": levels,
}
vpath.write_text(f"window.VOCAB_DATA = {json.dumps(vdata, ensure_ascii=False, indent=2)};\n", encoding="utf-8")

# 2. Update index.html: add [독음] toggle button in topbar-right & update vocab count
idx_path = ROOT / "index.html"
idx_html = idx_path.read_text(encoding="utf-8")
if 'id="btnPron"' not in idx_html:
    pron_btn = """      <button class="icon-btn active" id="btnPron" title="고유명사·난독 어휘 독음(루비) 표시 토글" aria-label="독음 표시 토글">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <path d="M12 6v12" />
          <path d="M5 10h14" />
          <path d="M7 18h10" />
        </svg>
        <span class="btn-label">독음</span>
      </button>

"""
    idx_html = idx_html.replace('      <button class="icon-btn active" id="btnVocab"', pron_btn + '      <button class="icon-btn active" id="btnVocab"')
idx_html = idx_html.replace("82개", f"{len(vdict)}개")
idx_path.write_text(idx_html, encoding="utf-8")

# Update vocabulary.html badge count too
for hp in [ROOT / "characters.html", ROOT / "backgrounds.html", ROOT / "vocabulary.html", ROOT / "activities.html"]:
    t = hp.read_text(encoding="utf-8")
    t = t.replace("단어장 (82)", f"단어장 ({len(vdict)})").replace("총 82개", f"총 {len(vdict)}개")
    hp.write_text(t, encoding="utf-8")

# 3. Update styles.css: crisp proportional Ruby phonetic styling + hide-pron toggle
css_path = ROOT / "styles.css"
css = css_path.read_text(encoding="utf-8")
if ".pron-ruby" not in css:
    ruby_css = """
/* === Ruby Phonetic Pronunciation Guides (Uppercase Stress + Hyphens) === */
.pron-ruby {
  ruby-position: over;
  ruby-align: center;
  display: inline-ruby;
}
.pron-rt {
  font-family: var(--font-ui);
  font-size: 0.40em;
  font-weight: 600;
  letter-spacing: 0.015em;
  color: var(--accent);
  line-height: 1.1;
  padding: 0 2px;
  user-select: none;
  -webkit-user-select: none;
  white-space: nowrap;
}
[data-theme="night"] .pron-rt {
  color: #F0C95A;
}
body.hide-pron .pron-rt {
  display: none !important;
}
.verse-line:has(.pron-rt) {
  line-height: calc(var(--reader-line-height) + 0.32);
}
body.hide-pron .verse-line:has(.pron-rt) {
  line-height: var(--reader-line-height);
}
"""
    css_path.write_text(css + "\n" + ruby_css, encoding="utf-8")

# 4. Update app.js: state.showPron (default true), btnPron toggle, and Ruby rendering in annotateLineHtml
app_path = ROOT / "app.js"
app_js = app_path.read_text(encoding="utf-8")

if "showPron:" not in app_js:
    app_js = app_js.replace(
        "showVocab: true,",
        "showVocab: true,\n    showPron: true,"
    )
    app_js = app_js.replace(
        "if (Array.isArray(saved.bookmarks)) state.bookmarks = saved.bookmarks;",
        "if (typeof saved.showPron === 'boolean') state.showPron = saved.showPron;\n    if (Array.isArray(saved.bookmarks)) state.bookmarks = saved.bookmarks;"
    )
    app_js = app_js.replace(
        "bookmarks: state.bookmarks",
        "showPron: state.showPron,\n        bookmarks: state.bookmarks"
    )
    app_js = app_js.replace(
        "btnVocab: document.getElementById('btnVocab'),",
        "btnPron: document.getElementById('btnPron'),\n    btnVocab: document.getElementById('btnVocab'),"
    )
    app_js = app_js.replace(
        "return `<span class=\"vocab-word\" data-v=\"${norm}\" data-lvl=\"${entry.level}\">${raw}</span>`;",
        "if (entry.ruby && entry.pron) {\n"
        "          return `<span class=\"vocab-word has-ruby\" data-v=\"${norm}\" data-lvl=\"${entry.level}\"><ruby class=\"pron-ruby\">${raw}<rt class=\"pron-rt\">${escapeHtml(entry.pron)}</rt></ruby></span>`;\n"
        "        }\n"
        "        return `<span class=\"vocab-word\" data-v=\"${norm}\" data-lvl=\"${entry.level}\">${raw}</span>`;"
    )
    # Apply hide-pron class & wire btnPron click inside applySettings / event listeners
    app_js = app_js.replace(
        "document.body.classList.toggle('hide-vocab', !state.showVocab);",
        "document.body.classList.toggle('hide-vocab', !state.showVocab);\n"
        "    document.body.classList.toggle('hide-pron', !state.showPron);\n"
        "    if (el.btnPron) el.btnPron.classList.toggle('active', state.showPron);"
    )
    app_js = app_js.replace(
        "el.btnVocab.addEventListener('click', () => {",
        "if (el.btnPron) el.btnPron.addEventListener('click', () => {\n"
        "    state.showPron = !state.showPron;\n"
        "    document.body.classList.toggle('hide-pron', !state.showPron);\n"
        "    el.btnPron.classList.toggle('active', state.showPron);\n"
        "    saveState();\n"
        "    showToast(state.showPron ? '독음(루비) 표시 켜짐' : '독음(루비) 표시 꺼짐');\n"
        "  });\n\n"
        "  el.btnVocab.addEventListener('click', () => {"
    )
    app_path.write_text(app_js, encoding="utf-8")

print(f"SUCCESS! Total vocab: {len(vdict)} | Ruby phonetic words: {vdata['stats']['ruby_words']}")
