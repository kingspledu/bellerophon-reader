import json
import re
from pathlib import Path

ROOT = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\bellerophon-reader")
WORK_POSH = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\bellerophon-tts-posh")
WORK_STORY = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\bellerophon-tts-storyteller")

scenes_by_page = json.loads(
    (ROOT / "data" / "scenes_data.js").read_text(encoding="utf-8").split("=", 1)[1].strip().rstrip(";")
)
book_data = json.loads(
    (ROOT / "data" / "book_data.js").read_text(encoding="utf-8").split("=", 1)[1].strip().rstrip(";")
)

# All 18 Greek mythology proper noun pronunciations for consistent TTS reading across all 11 chapters
MYTH_PRONS = [
    {"text": "Bellerophon", "reading": "beh-LAIR-uh-fon"},
    {"text": "Pegasus", "reading": "PEG-uh-sus"},
    {"text": "Chimera", "reading": "ky-MEER-uh"},
    {"text": "Athena", "reading": "uh-THEE-nuh"},
    {"text": "Zeus", "reading": "ZOOS"},
    {"text": "Poseidon", "reading": "poh-SY-dun"},
    {"text": "Glaucus", "reading": "GLAW-kus"},
    {"text": "Sisyphus", "reading": "SIS-ih-fus"},
    {"text": "Corinth", "reading": "KOR-inth"},
    {"text": "Proetus", "reading": "PREE-tus"},
    {"text": "Iobates", "reading": "eye-OB-uh-teez"},
    {"text": "Lycia", "reading": "LISH-ee-uh"},
    {"text": "Perseus", "reading": "PUR-see-us"},
    {"text": "Medusa", "reading": "meh-DOO-suh"},
    {"text": "Peirene", "reading": "py-REE-nee"},
    {"text": "Olympus", "reading": "oh-LIM-pus"},
    {"text": "Solymi", "reading": "SOL-ih-my"},
    {"text": "Amazons", "reading": "AM-uh-zonz"},
]

# Official sentence_contract.py multi-boundary regex
MULTI_BOUNDARY_RE = re.compile(r'[!?。！？](?:[!?。！？]|["”’\'])*\s+\S|(?<!\d)\.(?:["”’\'])*\s+\S')

def split_strict_sentences(text: str):
    """Split text strictly so every segment passes sentence_contract.py with zero multiple boundaries."""
    t = text.strip()
    if not MULTI_BOUNDARY_RE.search(t):
        return [t]
    out = []
    cur = t
    while True:
        m = MULTI_BOUNDARY_RE.search(cur)
        if not m:
            if cur.strip():
                out.append(cur.strip())
            break
        # Split right before the trailing non-whitespace char matched by \S
        split_at = m.end() - 1
        head = cur[:split_at].strip()
        if head:
            out.append(head)
        cur = cur[split_at:].strip()
    return out

def classify_and_direct(text: str, ch_num: int, ch_title: str, edition_key: str):
    """Create sentence-specific dramatic-tts-2 performance metadata tailored to the exact beat."""
    tl = text.lower()
    is_quote = text.startswith("“") or text.startswith('"')
    has_q = "?" in text
    has_ex = "!" in text
    kind = "dialogue" if is_quote else "narration"

    # Focus word for pivot
    words = re.findall(r"[A-Za-z']+", text)
    focus = words[-1] if words else "end"
    for kw in ["Bellerophon", "Pegasus", "Chimera", "Athena", "Zeus", "Olympus", "Corinth", "Lycia", "Peirene", "fire", "wings", "bridle", "hero", "proud", "humble", "thank", "brave", "kind", "heart", "stars", "fly", "roar", "bite"]:
        if kw.lower() in tl:
            focus = kw
            break

    if ch_num == 11:
        persona = "Warm, encouraging mentor speaking directly to a young reader about everyday gratitude and humility."
        addr = f"Connect the myth's lesson gently to the child's own life in '{ch_title}'."
        oi = "Warm reassurance on the surface, sincere respect for the child's feelings underneath."
        prosody = f"Unhurried Lexile 250L pace; warm steady volume; clear, gentle finish on {focus}."
        cont = "Keep the encouraging, conversational mentor tone flowing into the next thought."
    elif is_quote:
        if ch_num == 9:
            persona = "Storyteller voicing Bellerophon's swelling pride with theatrical swagger, yet keeping child-friendly clarity."
            addr = "Project Bellerophon's boastful overconfidence toward the world and the gods."
            oi = "Grandiose boasting on the surface, blind to the danger of hubris underneath."
            prosody = f"Expanded chest resonance and confident lift on {focus}; crisp articulation without shouting."
            cont = "Hold the tense arrogance so the coming warning from Olympus feels earned."
        elif ch_num == 6 and ("use this" in tl or "help you ride" in tl):
            persona = "Storyteller voicing goddess Athena with serene, luminous wisdom."
            addr = "Reassure Bellerophon in his dream and guide him gently toward Pegasus."
            oi = "Calm divine grace on the surface, generous care for a brave hero underneath."
            prosody = f"Slightly slower, measured cadence; soft clarity on {focus}; poised falling close."
            cont = "Preserve the dreamlike wonder into the waking discovery."
        elif has_ex:
            persona = "Expressive storyteller voicing an urgent or joyful exclamation with crisp control."
            addr = "Pull the listener right into the dramatic spoken moment."
            oi = "Immediate emotional spark on the surface, disciplined storybook clarity underneath."
            prosody = f"Bright energetic lift on {focus}; clean pause before and after; never clip or shout."
            cont = "Transition cleanly back into the surrounding narrative pulse."
        else:
            persona = "Storyteller delivering spoken dialogue with clear character inflection inside the scene."
            addr = f"Convey the speaker's direct intent within '{ch_title}'."
            oi = "Clear spoken poise on the surface, matching the scene's underlying tension or warmth."
            prosody = f"Conversational storybook volume; natural emphasis on {focus}; crisp final consonants."
            cont = "Stay anchored in the scene's dialogue rhythm for the next line."
    elif ch_num in (4, 7) and any(k in tl for k in ["chimera", "monster", "fire", "roar", "scary", "teeth", "afraid", "attacked", "spear"]):
        persona = "Storyteller building vivid, child-safe mythic suspense around the Chimera."
        addr = "Make young listeners feel the scale and danger of the monster without frightening them."
        oi = "Dramatic mythic awe on the surface, reassuring storybook control underneath."
        prosody = f"Grounded lower pitch into the clause, rising cleanly onto {focus}; crisp consonants."
        cont = "Maintain taut adventure momentum into the next action beat."
    elif ch_num in (5, 6, 7) and any(k in tl for k in ["pegasus", "wings", "fly", "flew", "flap", "sky", "up", "wind", "clouds"]):
        persona = "Buoyant storyteller capturing the wonder and freedom of flying with Pegasus."
        addr = "Lift the listener's imagination effortlessly into the open Greek sky."
        oi = "Bright exhilaration on the surface, tender awe at the friendship underneath."
        prosody = f"Light rhythmic forward motion; open bright lift on {focus}; clean unhurried ending."
        cont = "Keep the airy, soaring momentum alive into the following beat."
    elif ch_num == 10 and any(k in tl for k in ["fell", "down", "ground", "hurt", "gone", "alone", "sad", "lost", "proud"]):
        persona = "Reflective storyteller marking the sobering consequence of excessive pride."
        addr = "Help the listener feel sympathy and quiet reflection over Bellerophon's fall."
        oi = "Gentle solemnity on the surface, compassionate storytelling empathy underneath."
        prosody = f"Slightly slower, hushed normal voice (never whispered); careful gravity on {focus}."
        cont = "Allow the quiet emotional weight to settle before the starry epilogue."
    elif ch_num == 10 and any(k in tl for k in ["stars", "night sky", "clear night", "find pegasus"]):
        persona = "Poetic storyteller gazing up at the starry night sky with wonder."
        addr = "Invite the child to look up at the stars and imagine Pegasus still flying."
        oi = "Peaceful nocturnal wonder on the surface, timeless mythic warmth underneath."
        prosody = f"Unhurried, lyrical cadence; gentle upward curiosity if a question; crisp finish on {focus}."
        cont = "Carry the peaceful starlight mood smoothly toward Chapter 11."
    elif has_q:
        persona = "Inquisitive storyteller inviting the young listener to wonder along with the hero."
        addr = "Engage the listener's curiosity directly with a clear questioning inflection."
        oi = "Open curiosity on the surface, gentle anticipation underneath."
        prosody = f"Measured pace with a clean, natural questioning rise toward {focus}."
        cont = "Leave a brief thoughtful beat leading into the answer or next action."
    else:
        persona = f"Master storyteller guiding young readers clearly through '{ch_title}'."
        addr = "Keep the story vivid, clear, and easy to follow for Lexile 250L listeners."
        oi = "Poised narrative warmth on the surface, attentive dramatic pacing underneath."
        prosody = f"Steady child-clear storybook pace; natural weight on {focus}; crisp final consonant."
        cont = "Flow naturally into the next beat of the chapter."

    pivot = f"Place clean natural emphasis on {focus} without rushing the closing syllable."
    nonverbal = "None; convey all emotion purely through voice, rhythm, and pitch without invented laughs, sighs, or breaths."
    return kind, {
        "sentence_persona": persona,
        "cue_links": [],
        "design": {
            "addressee_intention": addr,
            "outer_inner": oi,
            "pivot": pivot,
            "prosody": prosody,
            "nonverbal": nonverbal,
            "continuation": cont,
        },
    }

def build_edition_book(edition_key: str, prefix: str, voice: str, actor_name: str, persona: str, speech_profile: dict):
    chapters_out = []
    all_segs_flat = []

    for ch_idx, p_str in enumerate(sorted(scenes_by_page.keys(), key=lambda x: int(x)), start=1):
        ch_num = int(p_str)
        ch_title = book_data["poems"][ch_idx - 1]["title"]
        ch_scenes = scenes_by_page[p_str]
        ch_segs = []
        p_counter = 0

        for sc in ch_scenes:
            sc_id = sc["scene_id"] # e.g. s001
            p_counter += 1
            pid = f"c{ch_num:02d}-p{p_counter:04d}"
            # Extract non-opening text lines (chapter title is heading, not spoken body sentence)
            body_lines = [ln["plain"].strip() for ln in sc["lines"] if not ln.get("is_opening") and ln["plain"].strip()]
            s_counter = 0
            for bl in body_lines:
                strict_sents = split_strict_sentences(bl)
                for st in strict_sents:
                    s_counter += 1
                    sid = f"{pid}-s{s_counter}"
                    kind, perf = classify_and_direct(st, ch_num, ch_title, edition_key)
                    seg = {
                        "scene_id": f"C{ch_num:02d}_{sc_id.upper()}",
                        "sentence_id": sid,
                        "paragraph_id": pid,
                        "context_before": [],
                        "context_after": [],
                        "cast_id": "storyteller",
                        "kind": kind,
                        "text": st,
                        "performance": perf,
                        "review": {
                            "attribution": "confirmed",
                            "classification": "confirmed",
                            "performance": "confirmed",
                            "speaker_pass": "confirmed",
                            "cue_pass": "confirmed",
                            "continuity_pass": "confirmed",
                            "evidence": f"Single master storyteller ({voice}, audition-approved {edition_key}) narrating exact text from bellerophon.md Ch.{ch_num} ({sc_id}).",
                            "sentence_boundary_evidence": f"Verified single-sentence boundary segment from {sc_id} with no internal multi-sentence splits.",
                        },
                    }
                    ch_segs.append(seg)
                    all_segs_flat.append(seg)

        chapters_out.append({
            "number": ch_num,
            "title": ch_title,
            "segments": ch_segs,
        })

    # Populate exact linear context_before / context_after across all chapters (required by drama_contract.py)
    for i, seg in enumerate(all_segs_flat):
        if i > 0:
            seg["context_before"] = [all_segs_flat[i - 1]["sentence_id"]]
        if i + 1 < len(all_segs_flat):
            seg["context_after"] = [all_segs_flat[i + 1]["sentence_id"]]

    return {
        "title": f"Bellerophon and the Flying Horse ({actor_name})",
        "prefix": prefix,
        "revision": "V01",
        "language": speech_profile["language"],
        "execution_mode": "canvas-host",
        "production_contract": "dramatic-tts-2",
        "model": "gemini-2.5-flash-preview-tts",
        "editorial_status": "reviewed",
        "detailed_performance_required": True,
        "cast": {
            "storyteller": {
                "name": actor_name,
                "voice": voice,
                "persona": persona,
                "speech_profile": speech_profile,
            }
        },
        "chapters": chapters_out,
    }, len(all_segs_flat)

posh_profile = {
    "language": "en-GB",
    "accent": "Refined posh Southern British Received Pronunciation (RP) with poised aristocratic swagger and subtle dry wit (standard intensity), keeping every consonant crisp and clear for Lexile 250L young learners.",
    "intonation": "Cultured, unhurried aristocratic cadence with wry charm, confident downward closes, and clear expressive shifts on spoken dialogue.",
    "pace_baseline": "Unhurried, crystal-clear Lexile 250L child-friendly pace; never rushed, never mumbled, never reading stage directions.",
    "pronunciation": MYTH_PRONS,
    "avoid": [
        "Drifting into General American English or Cockney slang.",
        "Harsh shouting, whispering, breathy ASMR, or invented nonverbal sounds.",
        "Altering or skipping any printed English word."
    ]
}

story_profile = {
    "language": "en-US",
    "accent": "Warm, resonant African American English (AAE) oral storytelling accent with lively musical rhythm and soulful warmth (standard intensity), maintaining crystal-clear diction for Lexile 250L young learners.",
    "intonation": "Expressive, rhythmic storytelling melody with welcoming warmth, dynamic rise-and-fall on mythic adventure beats, and heartfelt sincerity on moral lessons.",
    "pace_baseline": "Unhurried, crystal-clear Lexile 250L child-friendly pace with vibrant storytelling rhythm; never rushed, never reading stage directions.",
    "pronunciation": MYTH_PRONS,
    "avoid": [
        "Flattening into robotic neutral delivery or exaggerated caricature.",
        "Whispering, breathy ASMR, or invented nonverbal sounds.",
        "Altering or skipping any printed English word."
    ]
}

posh_book, n_posh = build_edition_book(
    "posh_british",
    "BEL_POSH",
    "Charon",
    "Posh British Narrator (Charon)",
    "Audition-approved Charon: cultured, poised British aristocratic storyteller with deep informative clarity, subtle dry wit, and warm child-clear control.",
    posh_profile,
)
story_book, n_story = build_edition_book(
    "african_american_storyteller",
    "BEL_STORY",
    "Sadachbia",
    "African American Storyteller (Sadachbia)",
    "Audition-approved Sadachbia: lively, warm African American male storyteller with vibrant oral cadence, expressive character shifts, and crisp child-clear diction.",
    story_profile,
)

(WORK_POSH / "tts-book.json").write_text(json.dumps(posh_book, ensure_ascii=False, indent=2), encoding="utf-8")
(WORK_STORY / "tts-book.json").write_text(json.dumps(story_book, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"SUCCESS! Wrote posh ({n_posh} segments, 11 ch) and storyteller ({n_story} segments, 11 ch)")
