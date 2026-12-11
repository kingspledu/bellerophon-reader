import json
import re
import shutil
from pathlib import Path

SRC_MD = Path(r"C:\Users\고보민\Downloads\bellerophon.md")
ROOT = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\bellerophon-reader")
DATA_DIR = ROOT / "data"
ILLUST_DIR = ROOT / "illustrations"
BACKUP_DIR = Path(r"C:\Users\고보민\.gemini\antigravity\brain\6c3a1d66-b0cb-4f63-880e-0edefed65cfc\scratch\illust_v1_backup")
ASIDE_PROMPTS = Path(r"C:\Users\고보민\.aside\u\0\sessions\2026-12-11_zX7WhY05zjzJjXXF\prompts")

# 1. Backup original 48 illustrations once (idempotent)
if not BACKUP_DIR.exists():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    for f in sorted(ILLUST_DIR.glob("s*.png")):
        shutil.copy2(f, BACKUP_DIR / f.name)
    print(f"Backed up {len(list(BACKUP_DIR.glob('*.png')))} v1 illustrations to {BACKUP_DIR}")

# 2. Load existing Character & Background Bibles + old 48-scene mapping
char_bible = json.loads((DATA_DIR / "characters.json").read_text(encoding="utf-8"))
bg_bible = json.loads((DATA_DIR / "backgrounds.json").read_text(encoding="utf-8"))
old_prompts = json.loads((DATA_DIR / "scenes_prompts.json").read_text(encoding="utf-8"))
old_scenes_by_page = json.loads(
    (DATA_DIR / "scenes_data.js").read_text(encoding="utf-8").split("=", 1)[1].strip().rstrip(";")
)

CHAR_MAP = {c["id"]: c["prompt"] for c in char_bible["characters"]}
BG_MAP = {b["id"]: b["token"] for b in bg_bible["backgrounds"]}
OLD_META = {s["scene_id"]: s for s in old_prompts["scenes"]}

STYLE_BASE = (
    "Photorealistic 35mm Kodak film photography, epic family-friendly live-action mythological film still "
    "(PG Narnia and Harry Potter tone, natural daylight, authentic ancient Mediterranean textures, "
    "real skin and woven linen fabrics, cinematic yet child-safe)"
)

def md_to_html(text: str) -> str:
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    return s

def strip_md(text: str) -> str:
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    s = re.sub(r"\*(.+?)\*", r"\1", s)
    return s

def split_sentences_rhythmic(para_raw: str):
    """Split a paragraph into individual sentences, preserving rhythmic multi-exclamations and the bold motto."""
    clean = strip_md(para_raw).strip()
    # Keep rhythmic chants / bold motto as 1 visual beat
    if clean == "Flap! Flap! Flap!":
        return [(clean, md_to_html(para_raw).strip())]
    if para_raw.strip().startswith("**Be brave.") and para_raw.strip().endswith("**"):
        return [(clean, md_to_html(para_raw).strip())]
    # Keep "“Wow!” he cried. “I can fly!”" -> split into 2 sentences
    parts = re.findall(r'.+?(?:[.!?][\u201d"]?(?=\s+[A-Z\u201c"]|$))', clean)
    if not parts:
        parts = [clean]
    out = []
    for p in parts:
        pt = p.strip()
        if pt:
            out.append((pt, pt))
    return out

# 3. Choose cinematic camera framing tailored to each sentence (never repeating previous framing)
CAMERA_CATALOG = [
    ("wide", "Sweeping 24mm extreme wide establishing shot with grand architectural or landscape scale"),
    ("low", "Dramatic 28mm low-angle hero perspective looking upward against the sky"),
    ("ots", "Cinematic 50mm over-the-shoulder (OTS) medium shot framing the interpersonal tension"),
    ("ecu", "Tactile 85mm extreme close-up (ECU) insert shot highlighting key visual details with creamy bokeh"),
    ("portrait", "Intimate 85mm shallow-depth-of-field emotional close-up portrait capturing subtle facial expression"),
    ("aerial", "Breathtaking high-angle aerial tracking shot looking down across the landscape"),
    ("backlight", "Poetic 35mm golden-hour backlit silhouette and rim-lit wide composition"),
    ("two_shot", "Balanced 40mm cinematic two-shot framed naturally through stone columns or foliage"),
    ("dutch", "Kinetic 32mm dynamic tracking shot with subtle tilt conveying motion and urgency"),
]

def pick_camera(sentence: str, ch_num: int, prev_cam: str, idx: int):
    sl = sentence.lower()
    candidates = []
    if any(k in sl for k in ["letter", "closed it", "opened the letter", "message inside", "golden bridle", "put the golden bridle", "spear", "sharp teeth", "bite!", "little fly", "patted"]):
        candidates = ["ecu", "portrait", "ots"]
    elif any(k in sl for k in ["flew", "fly", "sky", "clouds", "above", "below them", "higher", "down, down", "fell", "stars", "night sky", "wings", "flap"]):
        candidates = ["aerial", "low", "dutch", "wide"]
    elif any(k in sl for k in ["roar", "fire", "monster", "chimera", "attacked", "fight", "mount olympus", "zeus", "greatest hero"]):
        candidates = ["low", "dutch", "wide", "backlight"]
    elif any(k in sl for k in ["said", "asked", "cried", "told him", "called", "believed", "angry", "wrong", "welcomed", "marry", "thank you"]):
        candidates = ["ots", "two_shot", "portrait"]
    elif any(k in sl for k in ["corinth", "city", "hills", "trees", "towns", "spring", "peirene", "home", "family", "walking from place"]):
        candidates = ["wide", "backlight", "aerial"]
    elif any(k in sl for k in ["felt", "sad", "worried", "happy", "proud", "dream", "asleep", "forgot", "heart", "afraid", "alone", "mistake", "humble"]):
        candidates = ["portrait", "backlight", "ecu"]
    else:
        candidates = ["two_shot", "wide", "portrait", "low", "backlight"]

    # Pick first candidate that doesn't equal prev_cam
    for c in candidates:
        if c != prev_cam:
            return c, dict(CAMERA_CATALOG)[c]
    # Fallback cycle
    c = CAMERA_CATALOG[(idx + 2) % len(CAMERA_CATALOG)][0]
    if c == prev_cam:
        c = CAMERA_CATALOG[(idx + 3) % len(CAMERA_CATALOG)][0]
    return c, dict(CAMERA_CATALOG)[c]

def detect_chars_for_sentence(sentence: str, ch_num: int, fallback_chars: list):
    sl = sentence.lower()
    found = []
    if any(k in sl for k in ["bellerophon", "young man", "hero", "rider", "he ", "his ", "him", "i ", "my "]):
        if ch_num != 11 or any(k in sl for k in ["bellerophon", "he ", "his ", "him"]):
            found.append("bellerophon")
    if any(k in sl for k in ["pegasus", "flying horse", "winged", "horse", "wings", "flap"]):
        found.append("pegasus")
    if any(k in sl for k in ["chimera", "monster", "lion", "goat", "snake", "fire", "roar"]):
        found.append("chimera")
    if any(k in sl for k in ["proetus"]):
        found.append("king_proetus")
    if any(k in sl for k in ["queen", "she ", "her "]) and ch_num == 2:
        found.append("queen_proetus")
    if any(k in sl for k in ["iobates", "lycia"]) or ("king" in sl and ch_num in (3, 4, 8)):
        if "king_iobates" not in found and ch_num in (3, 4, 8):
            found.append("king_iobates")
    if "king" in sl and ch_num == 2 and "king_proetus" not in found:
        found.append("king_proetus")
    if any(k in sl for k in ["athena", "goddess", "wisdom", "bridle"]):
        if ch_num in (6, 9, 11) and ("athena" in sl or "goddess" in sl or "dream" in sl or "gave him" in sl):
            found.append("athena")
    if any(k in sl for k in ["zeus", "king of the gods"]):
        found.append("zeus")
    if ch_num == 11 and any(k in sl for k in ["you", "race", "grade", "school", "swim", "bike", "game", "mom", "dad", "teacher", "friend", "winner", "heart", "we "]):
        found = ["modern_kid"]
    if not found:
        found = list(fallback_chars)
    # Deduplicate preserving order
    return list(dict.fromkeys(found))

def detect_bg_for_sentence(sentence: str, ch_num: int, fallback_bg: str):
    sl = sentence.lower()
    if ch_num == 11:
        if any(k in sl for k in ["bellerophon", "athena", "pegasus", "chimera", "monster", "bridle"]):
            return "peirene_spring"
        return "modern_school_park"
    if any(k in sl for k in ["night sky", "stars", "clear night"]):
        return "night_sky_pegasus"
    if any(k in sl for k in ["olympus", "clouds", "higher and higher", "home of the gods"]):
        return "mount_olympus_clouds"
    if any(k in sl for k in ["peirene", "spring", "cool water", "asleep", "dream"]):
        return "peirene_spring"
    if any(k in sl for k in ["chimera", "fire", "burned", "roar", "hills and rivers", "solymi", "amazons"]):
        return "chimera_badlands"
    return fallback_bg

# 4. Walk old 48 scenes in exact book order and expand each into 1-sentence scenes!
#    Keep the existing v1 image on the strongest anchor sentence of each old scene!
new_scenes_by_page = {}
all_new_scenes = []
manifest = {}

# Clear illustrations/ and repopulate mapped v1 images cleanly
for f in ILLUST_DIR.glob("s*.png"):
    f.unlink()

prev_cam = ""
global_idx = 0

for p_str in sorted(old_scenes_by_page.keys(), key=lambda x: int(x)):
    ch_num = int(p_str)
    old_list = old_scenes_by_page[p_str]
    chapter_first_scene_done = False

    for old_sc in old_list:
        old_sid = old_sc["scene_id"]
        old_meta = OLD_META[old_sid]
        title_line = None
        para_sentences = []

        for ln in old_sc["lines"]:
            if ln.get("is_opening"):
                title_line = ln
            else:
                # Recover bold markdown if present in html
                raw_txt = ln["html"].replace("<strong>", "**").replace("</strong>", "**").replace("<em>", "*").replace("</em>", "*")
                para_sentences.extend(split_sentences_rhythmic(raw_txt))

        assert len(para_sentences) >= 1, f"Empty sentences in {old_sid}"

        # Pick anchor sentence (middle or first visual action sentence) to keep existing v1 illustration
        anchor_pos = len(para_sentences) // 2 if len(para_sentences) > 2 else 0

        for s_i, (plain_s, html_s) in enumerate(para_sentences):
            global_idx += 1
            new_sid = f"s{global_idx:03d}"
            lines = []
            if title_line is not None and not chapter_first_scene_done:
                lines.append(title_line)
                chapter_first_scene_done = True
            lines.append({
                "plain": plain_s,
                "html": html_s,
                "indent": 0,
                "is_opening": False,
            })

            keep_existing = (s_i == anchor_pos)
            cids = detect_chars_for_sentence(plain_s, ch_num, old_meta["characters"])
            bg_id = detect_bg_for_sentence(plain_s, ch_num, old_meta["background"])
            cam_key, cam_desc = pick_camera(plain_s, ch_num, prev_cam, global_idx)
            prev_cam = cam_key

            char_tokens = "; ".join(CHAR_MAP[cid] for cid in cids)
            bg_token = BG_MAP[bg_id]

            # Sentence-faithful cinematic visual prompt
            panel_prompt = (
                f"{cam_desc}. Live-action film frame illustrating the exact story beat: \"{plain_s}\" "
                f"Characters: {char_tokens}. Setting: {bg_token}."
            )

            scene_obj = {
                "scene_id": new_sid,
                "page": ch_num,
                "is_stanza_start": True,
                "is_stanza_end": True,
                "image_path": f"illustrations/{new_sid}.png",
                "lines": lines,
            }
            new_scenes_by_page.setdefault(p_str, []).append(scene_obj)

            if keep_existing:
                src_v1 = BACKUP_DIR / f"{old_sid}.png"
                dst_new = ILLUST_DIR / f"{new_sid}.png"
                shutil.copy2(src_v1, dst_new)
                manifest[new_sid] = True

            all_new_scenes.append({
                "scene_id": new_sid,
                "page": ch_num,
                "keep_existing": keep_existing,
                "from_v1": old_sid if keep_existing else None,
                "camera": cam_key,
                "characters": cids,
                "background": bg_id,
                "sentence": plain_s,
                "panel_prompt": panel_prompt,
            })

# 5. Group all NEW (non-existing) scenes into 2x2 sheets with right 14% pure white watermark margin
to_generate = [s for s in all_new_scenes if not s["keep_existing"]]
sheets_v2 = []
for i in range(0, len(to_generate), 4):
    chunk = to_generate[i:i + 4]
    sheet_num = i // 4 + 1
    sheet_id = f"c_sheet_{sheet_num:02d}"
    # Pad last chunk if < 4 so 2x2 grid always stays clean 4-panel
    padded = list(chunk)
    while len(padded) < 4:
        padded.append(chunk[-1])
    p1, p2, p3, p4 = padded
    prompt_2x2 = (
        f"A 16:9 widescreen 2x2 four-panel cinematic film storyboard sheet on a pure solid white (#FFFFFF) canvas. "
        f"CRITICAL LAYOUT RULE: Place the 2x2 grid ONLY in the left 86% of the 16:9 image, separated by crisp thin white dividing lines. "
        f"Leave the entire rightmost 14% of the 16:9 image as completely empty solid pure white (#FFFFFF) blank margin space with nothing drawn in it. "
        f"Style for all 4 panels: {STYLE_BASE}. Emphasize varied cinematic camera framing, dramatic lighting, and realistic depth of field. "
        f"NO text, NO letters, NO captions, NO speech bubbles, NO borders, NO panel numbers.\n"
        f"- Panel 1 (Top-Left): {p1['panel_prompt']}\n"
        f"- Panel 2 (Top-Right): {p2['panel_prompt']}\n"
        f"- Panel 3 (Bottom-Left): {p3['panel_prompt']}\n"
        f"- Panel 4 (Bottom-Right): {p4['panel_prompt']}"
    )
    sheets_v2.append({
        "sheet_id": sheet_id,
        "scene_ids": [c["scene_id"] for c in chunk],
        "prompt": prompt_2x2,
    })

# 6. Save updated scenes_data.js, illustrations_manifest.js, scenes_prompts_v2.json, and update index.html counters
(DATA_DIR / "scenes_data.js").write_text(
    f"window.SCENES_BY_PAGE = {json.dumps(new_scenes_by_page, ensure_ascii=False, indent=2)};\n",
    encoding="utf-8",
)
(DATA_DIR / "illustrations_manifest.js").write_text(
    f"window.GENERATED_SCENES = {json.dumps(manifest, ensure_ascii=False)};\n",
    encoding="utf-8",
)
prompts_v2_payload = {
    "total_scenes": len(all_new_scenes),
    "preserved_v1": len(manifest),
    "to_generate_scenes": len(to_generate),
    "total_sheets_2x2": len(sheets_v2),
    "scenes": all_new_scenes,
    "sheets_2x2": sheets_v2,
}
(DATA_DIR / "scenes_prompts_v2.json").write_text(
    json.dumps(prompts_v2_payload, ensure_ascii=False, indent=2), encoding="utf-8"
)
ASIDE_PROMPTS.mkdir(parents=True, exist_ok=True)
shutil.copy2(DATA_DIR / "scenes_prompts_v2.json", ASIDE_PROMPTS / "scenes_prompts_v2.json")

# Update index.html total scene references (48 -> total_scenes)
idx_path = ROOT / "index.html"
idx_html = idx_path.read_text(encoding="utf-8")
N = len(all_new_scenes)
idx_html = re.sub(r"48 Photorealistic Scenes", f"{N} Cinematic Photorealistic Scenes", idx_html)
idx_html = re.sub(r"Scene 1 / \d+", f"Scene 1 / {N}", idx_html)
idx_html = re.sub(r'id="spreadInput" min="1" max="\d+"', f'id="spreadInput" min="1" max="{N}"', idx_html)
idx_html = re.sub(r'id="spreadSlider" min="1" max="\d+"', f'id="spreadSlider" min="1" max="{N}"', idx_html)
idx_html = re.sub(r'<span class="page-total">/ \d+</span>\s*\n\s*<input type="range" id="spreadSlider"',
                  f'<span class="page-total">/ {N}</span>\n          <input type="range" id="spreadSlider"', idx_html)
idx_path.write_text(idx_html, encoding="utf-8")

print("UPGRADE SHOTLIST READY!")
print(f"  Total 1-sentence scenes : {len(all_new_scenes)}")
print(f"  Preserved v1 scenes     : {len(manifest)}")
print(f"  New cinematic scenes    : {len(to_generate)}")
print(f"  New 2x2 sheets to gen   : {len(sheets_v2)}")
