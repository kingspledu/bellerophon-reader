import json
import os
import re
from pathlib import Path

SRC_MD = Path(r"C:\Users\고보민\Downloads\bellerophon.md")
ROOT = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\bellerophon-reader")
DATA_DIR = ROOT / "data"
for sub in [
    "data",
    "characters/sheets_individual",
    "characters/height_sheets",
    "backgrounds/sheets",
    "illustrations",
    "scripts",
]:
    (ROOT / sub).mkdir(parents=True, exist_ok=True)

raw = SRC_MD.read_text(encoding="utf-8")

# ---------------------------------------------------------------------------
# 1. Parse Chapters 1..11 + Appendices from bellerophon.md
# ---------------------------------------------------------------------------
chapter_matches = list(re.finditer(r"^## (\d+)\.\s+(.+)$", raw, re.MULTILINE))
chapters = []
for i, m in enumerate(chapter_matches):
    ch_num = int(m.group(1))
    ch_title = m.group(2).strip()
    start = m.end()
    if i + 1 < len(chapter_matches):
        end = chapter_matches[i + 1].start()
    else:
        sep = raw.find("\n---", start)
        end = sep if sep != -1 else len(raw)
    body = raw[start:end].strip()
    paras = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    chapters.append({"num": ch_num, "title": ch_title, "paras": paras})

assert len(chapters) == 11, f"Expected 11 chapters, got {len(chapters)}"

# Parse Let's Talk! table
talk_sec = raw.split("## Let's Talk!", 1)[1].split("## Words to Remember", 1)[0]
talk_items = []
for line in talk_sec.splitlines():
    m = re.match(r"^\|\s*(\d+)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|$", line.strip())
    if m:
        talk_items.append({
            "no": int(m.group(1)),
            "question": m.group(2).strip(),
            "sample_answer": m.group(3).strip(),
        })
assert len(talk_items) == 15, f"Expected 15 talk items, got {len(talk_items)}"

# Parse Words to Remember table
words_sec = raw.split("## Words to Remember", 1)[1].split("## Remember the Lesson", 1)[0]
key_words = []
for line in words_sec.splitlines():
    m = re.match(r"^\|\s*([a-zA-Z]+)\s*\|\s*(.+?)\s*\|$", line.strip())
    if m and m.group(1).lower() != "word":
        key_words.append({
            "word": m.group(1).strip().lower(),
            "easy_meaning": m.group(2).strip(),
        })
assert len(key_words) == 12, f"Expected 12 key words, got {len(key_words)}"

# Parse Remember the Lesson
lesson_sec = raw.split("## Remember the Lesson", 1)[1].strip()
lessons = [
    re.sub(r"^\*\*|\*\*$", "", line.strip())
    for line in lesson_sec.splitlines()
    if line.strip()
]
assert len(lessons) == 5, f"Expected 5 lessons, got {len(lessons)}"

def md_to_html(text: str) -> str:
    # Convert **bold** and *italic*
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    return s

def strip_md(text: str) -> str:
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    s = re.sub(r"\*(.+?)\*", r"\1", s)
    return s

# ---------------------------------------------------------------------------
# 2. Build BOOK_DATA (11 chapters = 11 pages)
# ---------------------------------------------------------------------------
book_pages = []
poems_toc = []
for ch in chapters:
    pnum = ch["num"]
    full_title = f"{pnum}. {ch['title']}"
    poems_toc.append({"printed_page": pnum, "title": full_title})
    stanzas = []
    # Title stanza
    stanzas.append([{
        "plain": full_title,
        "html": full_title,
        "indent": 0,
        "is_opening": True,
    }])
    for para in ch["paras"]:
        stanzas.append([{
            "plain": strip_md(para),
            "html": md_to_html(para),
            "indent": 0,
            "is_opening": False,
        }])
    book_pages.append({
        "pdf_page": pnum,
        "printed_page": pnum,
        "section_title": full_title,
        "stanzas": stanzas,
        "notes": "",
    })

book_data = {
    "title": "Bellerophon and the Flying Horse",
    "subtitle": "Be Brave, Be Kind, and Never Be Too Proud",
    "reading_level": "Lexile 250L / AR 2.0",
    "language": "American English (New York)",
    "source_file": "bellerophon.md",
    "total_pages": 11,
    "printed_page_range": [1, 11],
    "swapped_scans_corrected": 0,
    "poems": poems_toc,
    "pages": book_pages,
}

# ---------------------------------------------------------------------------
# 3. Character & Creature Consistency Bible (Photorealistic PG Mythological Film)
# ---------------------------------------------------------------------------
STYLE_BASE = (
    "Photorealistic 35mm Kodak film photography, epic family-friendly live-action mythological film still "
    "(PG Narnia and Harry Potter tone, natural daylight, authentic ancient Mediterranean textures, "
    "real skin and woven linen fabrics, cinematic yet child-safe)"
)

CHAR_SHEET_RULES = (
    "Photorealistic 35mm Kodak film studio character turnaround sheet on a clean neutral mid-gray studio backdrop, "
    "soft even diffused studio lighting. 16:9 widescreen editorial layout. "
    "Left side (42% width): large sharp chest-up front-facing or slight 3/4 portrait. "
    "Right side: one smaller upper-body side profile view, one full-body front standing view from head to sandals, "
    "and one full-body back standing view from head to sandals (unclipped feet, simple calm expression on full-body views). "
    "Strict identical face, hair, build, clothing, and footwear across all views. "
    "NO text, NO labels, NO names, NO borders, NO frames, NO color swatches, NO watermarks, NO expression grid."
)

CREATURE_SHEET_RULES = (
    "Photorealistic 35mm Kodak film studio creature turnaround sheet on a clean neutral mid-gray studio backdrop, "
    "soft even diffused studio lighting, PG family-friendly live-action fantasy film aesthetic (Narnia style, dramatic yet child-safe, not gory). "
    "16:9 widescreen editorial layout. "
    "Left side (40% width): large sharp head-and-shoulders 3/4 portrait. "
    "Right side: full-body side profile view and full-body front 3/4 stance from head to hooves/paws with no cropping. "
    "Strict identical anatomy, fur/feathers/scales, proportions, and colors across all views. "
    "NO text, NO labels, NO borders, NO frames, NO watermarks."
)

characters = [
    {
        "id": "bellerophon",
        "name": "Bellerophon",
        "koreanName": "벨레로폰",
        "role": "주인공 · 고린토스의 젊은 영웅",
        "group": "hero",
        "groupLabel": "주인공 & 동료",
        "heightCm": 178,
        "isCreature": False,
        "sheet": "characters/sheets_individual/bellerophon.png",
        "pages": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
        "evidence": "Ch 1: 'young man named Bellerophon... strong and brave. He loved to ride horses.' / Ch 6: golden bridle / Ch 7: spear / Ch 9–10: 오만해진 영웅에서 추락 후 다친 방랑자로 변화",
        "visual": "20세 지중해계 청년(178cm). 따뜻한 올리브 피부, 어깨 길이의 짙은 밤색 웨이브 머리, 진지하고 선한 헤이즐 눈. 크림·테라코타 고대 그리스 린넨 키톤, 가죽 허리띠와 손목 보호대, 남색 여행 망토, 끈 달린 갈색 가죽 샌들.",
        "prompt": (
            "Bellerophon, a 20-year-old Mediterranean Greek young man (178cm, athletic slender build), "
            "warm olive skin, shoulder-length wavy dark chestnut hair, earnest hazel-brown eyes, "
            "wearing a woven cream linen ancient Greek chiton tunic with terracotta geometric trim, "
            "a worn brown leather belt and leather bracers, a deep indigo travel cloak clasped with bronze, "
            "and laced brown leather Greek sandals"
        ),
        "sheet_prompt": (
            f"{CHAR_SHEET_RULES} Subject: Bellerophon, a 20-year-old Mediterranean Greek young hero (178cm, athletic slender build), "
            "warm olive skin, shoulder-length wavy dark chestnut hair, earnest kind hazel-brown eyes, clean-shaven. "
            "Wearing a woven cream linen ancient Greek chiton tunic with subtle terracotta woven border, worn brown leather belt, "
            "brown leather forearm bracers, a deep indigo wool travel cloak fastened at one shoulder with a bronze clasp, "
            "and laced brown leather Greek sandals."
        ),
    },
    {
        "id": "pegasus",
        "name": "Pegasus",
        "koreanName": "페가수스",
        "role": "날개 달린 신화 속 백마 · 영웅의 친구",
        "group": "hero",
        "groupLabel": "주인공 & 동료",
        "heightCm": 165,
        "isCreature": True,
        "sheet": "characters/sheets_individual/pegasus.png",
        "pages": [5, 6, 7, 8, 9, 10, 11],
        "evidence": "Ch 5: 'He had two big, beautiful wings. He could run across the land. He could also fly high in the sky.' / Ch 6: golden bridle",
        "visual": "순백의 아라비안-안달루시안 준마(어깨높이 165cm, 날개폭 460cm). 은백색 갈기와 꼬리, 맑고 온화한 짙은 갈색 눈, 자연스럽고 웅장한 두 장의 흰 깃털 날개. 비행 장면에서는 아테나가 준 황금 굴레 착용.",
        "prompt": (
            "Pegasus, a majestic pure-white Arabian-Andalusian winged stallion (165cm at shoulder, 460cm wingspan), "
            "luminous silky white coat, flowing silver-white mane and tail, gentle intelligent dark eyes, "
            "two grand anatomically believable pure-white feathered eagle-like wings"
        ),
        "sheet_prompt": (
            f"{CREATURE_SHEET_RULES} Subject: Pegasus, a majestic pure-white Arabian-Andalusian stallion with two grand "
            "anatomically believable pure-white feathered wings emerging naturally from his shoulders. Luminous silky white coat, "
            "flowing silver-white mane and tail, kind intelligent dark brown eyes, graceful muscular horse legs and natural pale hooves. "
            "Include a close-up portrait of his noble head and neck on the left, a full-body side view with wings folded gracefully, "
            "and a full-body 3/4 view with his magnificent white feathered wings spread wide."
        ),
    },
    {
        "id": "king_proetus",
        "name": "King Proetus",
        "koreanName": "프로이토스 왕",
        "role": "티린스의 왕 · 비밀 편지를 보낸 왕",
        "group": "royalty",
        "groupLabel": "왕실 인물",
        "heightCm": 182,
        "isCreature": False,
        "sheet": "characters/sheets_individual/king_proetus.png",
        "pages": [2, 3],
        "evidence": "Ch 2: 'king named Proetus... believed her. He was very angry' / Ch 3: 'had a secret plan. He wrote a letter and closed it.'",
        "visual": "45세 지중해계 국왕(182cm). 단정한 회색빛이 섞인 검은 머리와 짧은 수염, 엄격한 눈썹. 상아색 린넨 튜닉 위에 진홍색·금실 테두리 히마티온 망토, 단조 청동-금 왕관, 가죽 샌들.",
        "prompt": (
            "King Proetus, a dignified 45-year-old Mediterranean ancient Greek king (182cm, broad-shouldered build), "
            "neat dark graying hair and short trimmed beard, stern furrowed brow, wearing an ivory linen tunic draped "
            "with a deep crimson-and-gold-trimmed wool himation mantle, a hammered bronze-gold royal diadem, and brown leather sandals"
        ),
        "sheet_prompt": (
            f"{CHAR_SHEET_RULES} Subject: King Proetus, a dignified 45-year-old ancient Mediterranean Greek king (182cm, sturdy regal build), "
            "neat dark hair with subtle gray at the temples, short well-kept beard, stern thoughtful expression. "
            "Wearing an ivory woven linen tunic beneath a draped deep crimson ancient Greek himation cloak with gold woven border, "
            "a simple hammered bronze-gold royal diadem on his brow, and dark brown leather Greek sandals."
        ),
    },
    {
        "id": "queen_proetus",
        "name": "Queen of Proetus",
        "koreanName": "프로이토스 왕비",
        "role": "프로이토스 왕의 왕비",
        "group": "royalty",
        "groupLabel": "왕실 인물",
        "heightCm": 166,
        "isCreature": False,
        "sheet": "characters/sheets_individual/queen_proetus.png",
        "pages": [2],
        "evidence": "Ch 2: 'the queen liked Bellerophon very much... got very mad... went to the king and told him a big lie.'",
        "visual": "35세 지중해계 왕비(166cm). 금 머리핀으로 우아하게 올린 짙은 웨이브 머리, 날카롭고 또렷한 검은 눈. 자주빛 플럼·금실 주름 페플로스 드레스, 절제된 금 장신구, 가죽 샌들.",
        "prompt": (
            "Queen of Proetus, an elegant 35-year-old ancient Mediterranean Greek queen (166cm, slender regal posture), "
            "dark wavy hair styled in an ornate braided Greek updo with golden pins, sharp expressive dark eyes, "
            "wearing a flowing royal plum-purple pleated ancient Greek peplos gown with gold trim and golden sandals"
        ),
        "sheet_prompt": (
            f"{CHAR_SHEET_RULES} Subject: Queen of Proetus, an elegant 35-year-old ancient Mediterranean Greek queen (166cm, graceful regal build), "
            "olive skin, dark wavy hair braided into a classical Greek updo secured with delicate gold hairpins, sharp dark eyes. "
            "Wearing a flowing royal plum-purple pleated ancient Greek peplos gown belted with braided gold cord, small gold earrings, "
            "and delicate brown-and-gold leather Greek sandals."
        ),
    },
    {
        "id": "king_iobates",
        "name": "King Iobates",
        "koreanName": "이오바테스 왕",
        "role": "리키아의 왕 · 시험을 내린 왕",
        "group": "royalty",
        "groupLabel": "왕실 인물",
        "heightCm": 176,
        "isCreature": False,
        "sheet": "characters/sheets_individual/king_iobates.png",
        "pages": [3, 4, 8],
        "evidence": "Ch 3: 'King Iobates... lives in a land called Lycia... welcomed him' / Ch 4: 'You must fight the Chimera' / Ch 8: 'I was wrong about you'",
        "visual": "58세 노련한 지중해-아나톨리아 국왕(176cm). 은빛이 도는 풍성한 수염과 백발, 깊고 인자하면서도 신중한 눈빛. 황토색 금빛·짙은 녹색 리키아 왕실 예복과 소박한 금관.",
        "prompt": (
            "King Iobates of Lycia, a wise 58-year-old weathered Mediterranean elder king (176cm), "
            "silver-white receding hair and full neatly groomed silver-gray beard, deep thoughtful eyes, "
            "wearing a rich ochre-gold and forest-green ancient Lycian royal robe with geometric woven trim, "
            "a modest hammered gold circlet, and leather sandals"
        ),
        "sheet_prompt": (
            f"{CHAR_SHEET_RULES} Subject: King Iobates of Lycia, a wise weathered 58-year-old ancient Mediterranean elder king (176cm, dignified build), "
            "warm tanned olive skin, silver-white hair and full neatly groomed silver-gray beard, kind yet shrewd dark eyes. "
            "Wearing a layered ochre-gold linen tunic and forest-green woven royal mantle with embroidered geometric borders, "
            "a simple hammered gold circlet, and worn brown leather sandals."
        ),
    },
    {
        "id": "athena",
        "name": "Athena",
        "koreanName": "아테나 여신",
        "role": "지혜의 여신 · 황금 굴레를 준 조력자",
        "group": "gods",
        "groupLabel": "올림포스의 신들",
        "heightCm": 175,
        "isCreature": False,
        "sheet": "characters/sheets_individual/athena.png",
        "pages": [6, 9, 11],
        "evidence": "Ch 6: 'Athena was the goddess of wisdom. She was very wise... came to him in a dream. She gave him a golden bridle.'",
        "visual": "20대 후반의 고귀한 지혜의 여신(175cm). 맑은 회청색 눈, 이마 위로 살짝 젖혀 쓴 코린트식 청동-금 투구 아래로 흐르는 짙은 웨이브 머리. 상아색 주름 키톤과 은은한 금빛 아이기스 흉갑.",
        "prompt": (
            "Athena, the serene Greek goddess of wisdom (175cm, graceful noble stature), calm luminous gray-blue eyes, "
            "long dark wavy hair flowing beneath a pushed-back Corinthian bronze-and-gold helmet, "
            "wearing a flowing ivory pleated ancient Greek chiton with a softly gleaming golden breastplate mantle and leather sandals"
        ),
        "sheet_prompt": (
            f"{CHAR_SHEET_RULES} Subject: Athena, the serene ancient Greek goddess of wisdom in her late 20s (175cm, tall graceful build), "
            "clear olive skin, calm intelligent gray-blue eyes, long dark wavy hair cascading beneath a pushed-back classical Corinthian "
            "bronze-and-gold helmet. Wearing a flowing ivory pleated Greek chiton dress with a subtle embossed golden chest mantle, "
            "and slender golden-brown laced sandals."
        ),
    },
    {
        "id": "zeus",
        "name": "Zeus",
        "koreanName": "제우스",
        "role": "올림포스 신들의 왕",
        "group": "gods",
        "groupLabel": "올림포스의 신들",
        "heightCm": 192,
        "isCreature": False,
        "sheet": "characters/sheets_individual/zeus.png",
        "pages": [9, 10],
        "evidence": "Ch 9: 'Zeus, the king of the gods, was not happy. Bellerophon had gone too far.' / Ch 10: 'Zeus sent a little fly'",
        "visual": "50대 중반의 압도적 위엄을 지닌 신들의 왕(192cm). 풍성한 은백색 웨이브 머리와 장엄한 수염, 맑고 강렬한 하늘빛 눈. 한쪽 어깨에 걸친 순백·금실 올림포스 대망토와 가죽 샌들.",
        "prompt": (
            "Zeus, the towering king of the Greek gods (192cm, powerful regal physique), thick wavy silver-white hair "
            "and majestic full silver beard, piercing sky-blue eyes, wearing a grand draped pure-white ancient Greek mantle "
            "with woven gold borders over one shoulder and classic leather sandals"
        ),
        "sheet_prompt": (
            f"{CHAR_SHEET_RULES} Subject: Zeus, the commanding king of the ancient Greek gods in his mid-50s (192cm, tall powerful build), "
            "thick wavy silver-white hair and majestic full silver beard, piercing bright sky-blue eyes, calm solemn majesty. "
            "Wearing a grand draped pure-white linen tunic and heavy white-and-gold-bordered ancient Greek himation mantle, "
            "gold wrist cuffs, and classic brown leather sandals."
        ),
    },
    {
        "id": "chimera",
        "name": "The Chimera",
        "koreanName": "키메라",
        "role": "불을 뿜는 신화 속 괴물 (PG 실사)",
        "group": "monster",
        "groupLabel": "신화 속 괴물",
        "heightCm": 210,
        "isCreature": True,
        "sheet": "characters/sheets_individual/chimera.png",
        "pages": [4, 7, 11],
        "evidence": "Ch 4: 'head of a lion, the head of a goat, and a snake for a tail. It had sharp teeth and strong legs. Worst of all, it could shoot fire from its mouth!'",
        "visual": "어깨높이 210cm의 웅장한 가족영화(PG)급 실사 괴물. 황갈색 근육질 사자 몸체와 갈기 달린 사자 머리, 등 위쪽에 솟은 굽은 뿔 산양 머리, 청동빛 녹색 비늘의 굵은 뱀 꼬리(고어하지 않고 판타지 영화 수준).",
        "prompt": (
            "The Chimera, an imposing PG family-friendly live-action mythological beast (Narnia fantasy film style, dramatic not gory, 210cm tall), "
            "muscular tawny lion body with a fierce golden-brown maned lion head, a curved-horn mountain goat head rising cleanly from its upper back, "
            "and a thick bronze-green scaled serpent tail, warm amber fire glow inside its lion mouth"
        ),
        "sheet_prompt": (
            f"{CREATURE_SHEET_RULES} Subject: The Chimera, an imposing yet PG family-friendly live-action mythological creature "
            "(Narnia / Harry Potter fantasy film quality, dramatic and awe-inspiring, NOT gory or horrifying). "
            "Muscular tawny lion body with strong paws and a majestic dark-gold maned lion head, a dark-brown curved-horn mountain goat head "
            "rising seamlessly from its upper back, and a thick bronze-green scaled serpent as its tail. "
            "Left side: dramatic 3/4 portrait of the lion and goat heads; right side: full-body side profile and full-body front 3/4 stance."
        ),
    },
    {
        "id": "modern_kid",
        "name": "Mia (Young Reader)",
        "koreanName": "현대 어린이 (Ch 11)",
        "role": "Ch 11 교훈 파트의 현대 어린이 화자",
        "group": "modern",
        "groupLabel": "Ch 11 현대 일상",
        "heightCm": 135,
        "isCreature": False,
        "sheet": "characters/sheets_individual/modern_kid.png",
        "pages": [11],
        "evidence": "Ch 11: 'Maybe you win a race. Maybe you get a good grade at school. Maybe you learn to swim, ride a bike, or play a new game.'",
        "visual": "9세 밝은 초등학생 어린이(135cm). 따뜻한 미소, 포니테일로 묶은 짙은 갈색 머리. 노랑·네이비 스트라이프 면 티셔츠, 데님 반바지, 편안한 흰색 운동화.",
        "prompt": (
            "Mia, a cheerful 9-year-old elementary school child (135cm, slender active build), warm friendly smile, "
            "dark brown hair in a neat casual ponytail, wearing a bright sunny-yellow and navy striped cotton t-shirt, "
            "comfortable denim shorts, and worn white canvas sneakers"
        ),
        "sheet_prompt": (
            f"{CHAR_SHEET_RULES} Subject: Mia, a cheerful 9-year-old elementary school girl (135cm, natural kid build), "
            "warm friendly expression, dark brown hair tied in a neat ponytail, wearing a bright yellow-and-navy striped cotton t-shirt, "
            "classic blue denim shorts, white crew socks, and clean white canvas sneakers."
        ),
    },
]

height_sheets = [
    {
        "id": "height_humans_gods",
        "title": "인간 · 신 · 현대 어린이 통합 키 비교 라인업 (좌→우 내림차순)",
        "path": "characters/height_sheets/height_humans_gods.png",
        "lineup": "Zeus (192cm) → King Proetus (182cm) → Bellerophon (178cm) → King Iobates (176cm) → Athena (175cm) → Queen of Proetus (166cm) → Mia (135cm)",
        "prompt": (
            "Photorealistic 35mm Kodak film studio full-body height comparison lineup on a clean neutral mid-gray studio backdrop "
            "with very faint thin horizontal height reference lines (NO numbers, NO text, NO labels, NO watermarks). "
            "16:9 widescreen composition. All 7 characters standing straight facing forward on the exact same horizontal floor line, "
            "head to feet completely unclipped, arranged strictly from tallest on the far left to shortest on the far right: "
            "1) Far left: Zeus (192cm, towering silver-bearded god in white-and-gold ancient Greek mantle), "
            "2) King Proetus (182cm, 45yo bearded Greek king in ivory tunic and crimson cloak with bronze diadem), "
            "3) Bellerophon (178cm, 20yo wavy dark-haired Greek youth in cream chiton, indigo travel cloak, leather sandals), "
            "4) King Iobates (176cm, 58yo silver-bearded Lycian king in ochre-gold and forest-green royal robe), "
            "5) Athena (175cm, Greek goddess in ivory pleated chiton, golden chest mantle, pushed-back Corinthian helmet), "
            "6) Queen of Proetus (166cm, dark-haired Greek queen in royal plum pleated peplos gown), "
            "7) Far right: Mia (135cm, 9yo modern elementary girl in yellow-navy striped t-shirt, denim shorts, white sneakers). "
            "Soft even studio lighting, accurate relative human heights."
        ),
    },
    {
        "id": "height_creatures_scale",
        "title": "영웅 vs 신화 크리처 체격 비교 라인업 (키메라 · 벨레로폰 · 페가수스)",
        "path": "characters/height_sheets/height_creatures_scale.png",
        "lineup": "The Chimera (어깨 210cm) → Bellerophon (178cm 기준) → Pegasus (어깨 165cm / 날개폭 460cm)",
        "prompt": (
            "Photorealistic 35mm Kodak film studio full-body scale comparison lineup on a clean neutral mid-gray studio backdrop "
            "with very faint thin horizontal height reference lines (NO numbers, NO text, NO labels, NO watermarks). "
            "16:9 widescreen composition, PG family-friendly live-action fantasy film style (Narnia aesthetic). "
            "Three figures standing calmly on the exact same horizontal floor line from head to feet/hooves/paws unclipped: "
            "Left: The Chimera (210cm tall at shoulder, muscular tawny lion body and maned lion head, curved-horn goat head on back, bronze-green serpent tail). "
            "Center: Bellerophon (178cm human scale reference, 20yo wavy dark-haired Greek youth in cream linen chiton, indigo travel cloak, leather sandals). "
            "Right: Pegasus (165cm at shoulder, majestic pure-white Arabian stallion with folded grand white feathered wings, standing slightly 3/4). "
            "Soft even studio lighting, accurate realistic scale."
        ),
    },
]

# ---------------------------------------------------------------------------
# 4. Core Background 4-View Sheets (8 Locations)
# ---------------------------------------------------------------------------
BG_SHEET_RULES = (
    "Photorealistic 35mm Kodak film location reference sheet, 16:9 widescreen 2x2 four-view architectural and landscape study "
    "(Top-Left: wide establishing view, Top-Right: mid-ground key area, Bottom-Left: close atmospheric detail, Bottom-Right: golden-hour lighting study). "
    "Thin clean white dividing lines between the 4 views. Authentic ancient Mediterranean / real-world photography, natural sunlight, "
    "NO people, NO text, NO labels, NO borders, NO watermarks."
)

backgrounds = [
    {
        "id": "corinth_coast",
        "name": "Ancient Corinth & Aegean Sea",
        "koreanName": "고대 코린트 해안 도시",
        "pages": [1],
        "sheet": "backgrounds/sheets/corinth_coast.png",
        "desc": "푸른 에게해가 내려다보이는 언덕 위 석회암 신전·올리브 나무·하얀 항구 마을.",
        "token": "sunlit ancient Greek coastal city of Corinth overlooking the sparkling turquoise Aegean Sea, limestone columns, olive groves, terracotta roofs, warm Mediterranean sunlight",
        "sheet_prompt": f"{BG_SHEET_RULES} Location: Sunlit ancient Greek coastal city of Corinth perched above the sparkling turquoise Aegean Sea, weathered limestone Doric temple columns, olive trees, terracotta-roofed stone houses, and stone harbor paths under clear Mediterranean sunlight.",
    },
    {
        "id": "proetus_palace",
        "name": "Palace of King Proetus",
        "koreanName": "프로이토스 왕의 궁전",
        "pages": [2, 3],
        "sheet": "backgrounds/sheets/proetus_palace.png",
        "desc": "붉은 벽화와 석조 기둥이 늘어선 고대 티린스 궁전의 안뜰과 접견실.",
        "token": "ancient Greek stone palace courtyard and columned hall of King Proetus, warm ochre limestone walls, terracotta fresco borders, draped linen curtains, sunlit marble floor",
        "sheet_prompt": f"{BG_SHEET_RULES} Location: Ancient Greek stone palace of King Proetus in Tiryns, sunlit marble courtyard with fluted limestone columns, warm ochre stucco walls with terracotta geometric fresco borders, woven linen curtains, and bronze braziers.",
    },
    {
        "id": "lycia_palace",
        "name": "Palace of King Iobates in Lycia",
        "koreanName": "리키아 이오바테스 왕의 궁전",
        "pages": [3, 4, 8],
        "sheet": "backgrounds/sheets/lycia_palace.png",
        "desc": "산악 지대와 사이프러스 나무가 어우러진 고대 리키아 왕궁 테라스와 연회장.",
        "token": "ancient Anatolian-Greek stone palace of King Iobates in Lycia with open mountain-view terrace, cedar beams, carved limestone arches, cypress trees, warm golden sunlight",
        "sheet_prompt": f"{BG_SHEET_RULES} Location: Ancient Lycian hilltop stone palace of King Iobates overlooking rugged Anatolian mountains and cypress trees, carved limestone colonnades, warm cedar ceiling beams, woven tapestries, and sunlit banquet terrace.",
    },
    {
        "id": "peirene_spring",
        "name": "Spring of Peirene",
        "koreanName": "페이레네 샘",
        "pages": [5, 6],
        "sheet": "backgrounds/sheets/peirene_spring.png",
        "desc": "이끼 낀 고대 석조 아치 아래로 맑은 샘물이 고이는 평화로운 올리브 숲속 샘.",
        "token": "serene ancient Greek natural limestone spring of Peirene shaded by olive and laurel trees, crystal-clear turquoise pool rippling over pale stones, dappled morning sunlight",
        "sheet_prompt": f"{BG_SHEET_RULES} Location: The sacred ancient Greek Spring of Peirene, crystal-clear turquoise spring water flowing from weathered mossy limestone rocks into a shallow stone basin, shaded by silvery olive and laurel trees, wildflowers, dappled morning sunlight.",
    },
    {
        "id": "chimera_badlands",
        "name": "Scorched Hills & Lycian Sky",
        "koreanName": "키메라의 불탄 황무지와 하늘",
        "pages": [4, 7],
        "sheet": "backgrounds/sheets/chimera_badlands.png",
        "desc": "키메라의 불꽃에 그을린 바위 협곡과 연기가 피어오르는 리키아의 넓은 하늘.",
        "token": "dramatic rocky Lycian valley and scorched dry hills beneath a vast sunlit sky with wispy smoke plumes, rugged limestone crags, golden dry grass, epic Mediterranean mountain horizon",
        "sheet_prompt": f"{BG_SHEET_RULES} Location: Dramatic rocky Lycian valley and scorched hills beneath a vast epic Mediterranean sky, rugged limestone crags, dry golden grass with charred stone patches, faint distant wisps of smoke, dramatic afternoon sunlight.",
    },
    {
        "id": "mount_olympus_clouds",
        "name": "High Clouds & Mount Olympus",
        "koreanName": "구름 위 하늘과 올림포스 산",
        "pages": [9, 10],
        "sheet": "backgrounds/sheets/mount_olympus_clouds.png",
        "desc": "눈 덮인 올림포스 정상 위로 펼쳐진 웅장한 운해와 황금빛 천상의 빛줄기.",
        "token": "towering snow-dusted peaks of Mount Olympus rising above a vast sunlit sea of billowing white clouds, golden sunbeams piercing deep azure sky, awe-inspiring celestial atmosphere",
        "sheet_prompt": f"{BG_SHEET_RULES} Location: Towering snow-dusted limestone peaks of Mount Olympus rising majestically above a vast sea of billowing white clouds, radiant golden sunbeams piercing deep azure sky, luminous marble temple silhouette on the highest ridge.",
    },
    {
        "id": "night_sky_pegasus",
        "name": "Starry Night Sky & Pegasus Constellation",
        "koreanName": "밤하늘과 페가수스 별자리",
        "pages": [10],
        "sheet": "backgrounds/sheets/night_sky_pegasus.png",
        "desc": "고대 그리스 해안 언덕 너머로 은하수와 페가수스 별자리가 반짝이는 맑은 밤하늘.",
        "token": "crystal-clear deep indigo Mediterranean night sky brimming with crisp glowing stars and the faint Milky Way above dark olive-tree hills, serene stargazing atmosphere",
        "sheet_prompt": f"{BG_SHEET_RULES} Location: Crystal-clear deep indigo Mediterranean night sky sparkling with thousands of crisp stars and a delicate Milky Way band above dark silhouetted Greek olive hills and calm moonlit sea, peaceful nocturnal beauty.",
    },
    {
        "id": "modern_school_park",
        "name": "Sunny Modern School & Park",
        "koreanName": "현대 초등학교와 공원 (Ch 11)",
        "pages": [11],
        "sheet": "backgrounds/sheets/modern_school_park.png",
        "desc": "햇살 가득한 현대 초등학교 운동장·교실·자전거 타는 동네 공원.",
        "token": "bright sunny modern neighborhood park, elementary school running track, cheerful sunlit classroom, and leafy bike path in warm natural afternoon light",
        "sheet_prompt": f"{BG_SHEET_RULES} Location: Bright sunny modern American neighborhood and elementary school grounds—a grassy school running field, a warm sunlit elementary classroom with wooden desks, a leafy suburban park bike path, and a cozy family porch in golden afternoon light.",
    },
]

CHAR_MAP = {c["id"]: c["prompt"] for c in characters}
BG_MAP = {b["id"]: b["token"] for b in backgrounds}

# ---------------------------------------------------------------------------
# 5. Scene Split (48 scenes = 12 exact 2x2 sheets)
#    Each entry: (chapter_num, para_indices, chars_ids, bg_id, action_prompt)
# ---------------------------------------------------------------------------
# Let's verify paragraph counts per chapter first:
# We'll map every single paragraph in Ch 1..11 without dropping a single line!
SCENE_SPECS = [
    # Ch 1 (8 paras: 0..7) -> 4 scenes
    (1, [0, 1], ["bellerophon"], "corinth_coast",
     "Wide establishing shot of Bellerophon standing proudly on a sunlit limestone terrace overlooking the sparkling coastal city of Corinth and the turquoise Aegean Sea."),
    (1, [2], ["bellerophon"], "corinth_coast",
     "Bellerophon smiling joyfully as he rides a lively brown horse along a scenic sunlit coastal meadow path near Corinth, sea breeze in his hair."),
    (1, [3, 4, 5], ["bellerophon"], "corinth_coast",
     "Medium shot of young Bellerophon looking out toward the distant mountains with hopeful determination, speaking aloud his dream of becoming a great hero who helps people."),
    (1, [6], ["bellerophon"], "corinth_coast",
     "Bellerophon walking down a dusty olive-lined road away from Corinth toward the horizon as soft dramatic clouds gather in the distance, hinting at coming challenges."),

    # Ch 2 (10 paras: 0..9) -> 4 scenes
    (2, [0, 1], ["bellerophon", "king_proetus"], "proetus_palace",
     "Warm sunlit palace courtyard where King Proetus welcomes Bellerophon with open arms beside a modest wooden table set with bread, olives, and fruit."),
    (2, [2, 3], ["bellerophon", "queen_proetus"], "proetus_palace",
     "In a columned stone corridor of the palace, the Queen of Proetus looks fondly toward Bellerophon, while Bellerophon politely turns away with a respectful, uncomfortable expression."),
    (2, [4, 5, 6], ["queen_proetus", "king_proetus"], "proetus_palace",
     "Inside the palace hall, the angry Queen of Proetus leans forward dramatically telling a false accusation to King Proetus, who listens with a shocked, darkening brow."),
    (2, [7, 8, 9], ["bellerophon", "king_proetus"], "proetus_palace",
     "King Proetus glares angrily from his stone throne while Bellerophon stands quietly across the sunlit hall looking confused and hurt by the unfair accusation."),

    # Ch 3 (13 paras: 0..12) -> 4 scenes
    (3, [0, 1, 2], ["king_proetus"], "proetus_palace",
     "Close-medium shot of King Proetus alone at a wooden palace desk, writing a secret message on folded parchment and sealing it with red wax."),
    (3, [3, 4, 5], ["king_proetus", "bellerophon"], "proetus_palace",
     "King Proetus hands the wax-sealed folded letter to trusting Bellerophon in the columned hall; Bellerophon accepts it politely with a helpful nod."),
    (3, [6, 7, 8], ["bellerophon", "king_iobates"], "lycia_palace",
     "Bellerophon journeys across green hills and arrives at the grand stone palace of Lycia, where elderly King Iobates warmly welcomes him to a friendly feast."),
    (3, [9, 10, 11, 12], ["king_iobates", "bellerophon"], "lycia_palace",
     "King Iobates breaks the wax seal and reads the shocking letter with wide, alarmed eyes in the foreground, while innocent Bellerophon chats peacefully in the sunlit background."),

    # Ch 4 (14 paras: 0..13) -> 4 scenes
    (4, [0, 1, 2, 3], ["king_iobates", "bellerophon"], "lycia_palace",
     "On the mountain-view terrace of the Lycian palace, King Iobates points toward distant smoky hills as he assigns Bellerophon the dangerous mission to fight the Chimera."),
    (4, [4, 5, 6, 7], ["chimera"], "chimera_badlands",
     "Dramatic PG live-action wide shot of the Chimera standing on a rocky crag—lion head, mountain goat head on its back, serpent tail—breathing a bright arc of golden fire into the sky."),
    (4, [8, 9], ["chimera"], "chimera_badlands",
     "Frightened ancient Greek villagers and strong men watching nervously from their stone doorways as a distant glow and smoke rise from the hills beyond their village."),
    (4, [10, 11, 12, 13, 14], ["bellerophon"], "lycia_palace",
     "Bellerophon sitting thoughtfully on a stone wall at dusk, chin resting in his hand, looking worried yet determined as he realizes he needs a special friend to help him."),

    # Ch 5 (15 paras: 0..14) -> 4 scenes
    (5, [0, 1, 2, 3, 4], ["pegasus"], "peirene_spring",
     "Breathtaking sunlit shot of pure-white Pegasus galloping across a sunlit Greek meadow and lifting effortlessly into the bright blue sky with his grand white feathered wings."),
    (5, [5, 6, 7, 8], ["bellerophon", "pegasus"], "peirene_spring",
     "Bellerophon hiding gently behind an olive tree near a sunlit clearing, gazing in pure awe and wonder as magnificent winged Pegasus stands peacefully nearby."),
    (5, [9, 10, 11, 12], ["bellerophon", "pegasus"], "peirene_spring",
     "Bellerophon reaches out a gentle hand walking slowly toward Pegasus, but the startled white winged horse spreads his wide wings and soars up into the sky."),
    (5, [13, 14], ["bellerophon"], "peirene_spring",
     "Bellerophon sitting on a mossy rock beside the quiet clearing looking sad yet resilient, gazing up at the bright empty sky with quiet determination not to give up."),

    # Ch 6 (21 paras: 0..20) -> 5 scenes
    (6, [0, 1, 2, 3, 4, 5], ["bellerophon", "athena"], "peirene_spring",
     "Soft dreamlike golden-lit scene: Bellerophon sleeps peacefully beneath an olive tree while luminous goddess Athena appears gently in his dream, offering a gleaming golden bridle."),
    (6, [6, 7, 8], ["bellerophon"], "peirene_spring",
     "Morning sunlight: Bellerophon wakes up with a joyful, amazed expression, holding the real gleaming braided golden bridle resting in his hands."),
    (6, [9, 10, 11, 12], ["bellerophon", "pegasus"], "peirene_spring",
     "At the crystal-clear Spring of Peirene shaded by olive trees, Bellerophon approaches calmly in a soft posture as Pegasus drinks cool water, gently slipping the golden bridle over Pegasus."),
    (6, [13, 14, 15, 16, 17], ["bellerophon", "pegasus"], "peirene_spring",
     "Pegasus stands calm and trusting as Bellerophon climbs onto his back; Pegasus spreads his enormous white feathered wings and launches upward with a mighty flap."),
    (6, [18, 19, 20, 21], ["bellerophon", "pegasus"], "corinth_coast",
     "Exhilarating aerial shot: Bellerophon laughing with joy in the wind atop flying Pegasus high above tiny green trees, hills, and sunlit coastal houses far below."),

    # Ch 7 (22 paras: 0..21) -> 5 scenes
    (7, [0, 1, 2, 3], ["bellerophon", "pegasus", "chimera"], "chimera_badlands",
     "Bellerophon riding Pegasus high over rugged Lycian hills and rivers, spotting the giant Chimera prowling in the rocky valley far below."),
    (7, [4, 5, 6, 7, 8], ["bellerophon", "pegasus", "chimera"], "chimera_badlands",
     "Dynamic PG action shot: the Chimera roars and shoots a bright plume of golden fire skyward while agile Pegasus banks swiftly upward, keeping Bellerophon safely above the flames."),
    (7, [9, 10, 11, 12], ["bellerophon", "pegasus", "chimera"], "chimera_badlands",
     "Bellerophon grips tightly with his wooden-shafted bronze spear as Pegasus swoops bravely downward from the bright sun toward the tiring Chimera below."),
    (7, [13, 14, 15, 16], ["bellerophon", "pegasus"], "chimera_badlands",
     "Heroic teamwork: Bellerophon and Pegasus soar triumphantly above the clearing smoke as the defeated Chimera retreats and collapses in the distant dusty valley (child-safe, no gore)."),
    (7, [17, 18, 19, 20, 21, 22], ["bellerophon", "pegasus"], "lycia_palace",
     "Joyful sunlit celebration outside a Greek village: smiling villagers cheer and wave from their homes while Bellerophon warmly pats Pegasus's neck with gratitude."),

    # Ch 8 (16 paras: 0..15) -> 4 scenes
    (8, [0, 1, 2, 3, 4], ["bellerophon", "king_iobates"], "lycia_palace",
     "Bellerophon returns safely to the Lycian palace courtyard; King Iobates stands up in total astonishment, eyes wide in disbelief that Bellerophon survived."),
    (8, [5, 6, 7, 8, 9], ["bellerophon", "pegasus"], "chimera_badlands",
     "Montage-like epic wide shot of Bellerophon and Pegasus soaring swiftly over rocky mountain passes and sunlit plains, outmaneuvering distant ancient warriors below (PG non-violent adventure tone)."),
    (8, [10, 11, 12], ["king_iobates", "bellerophon"], "lycia_palace",
     "In the sunlit palace hall of Lycia, humble King Iobates places a respectful hand on Bellerophon's shoulder, gesturing warmly toward his smiling daughter and the sunlit kingdom beyond."),
    (8, [13, 14, 15, 16], ["bellerophon", "pegasus"], "lycia_palace",
     "Peaceful golden-hour scene at a lovely Greek stone villa garden: Bellerophon smiling warmly beside his family with loyal Pegasus standing affectionately near the olive trees."),

    # Ch 9 (21 paras: 0..20) -> 4 scenes
    (9, [0, 1, 2, 3, 4], ["bellerophon"], "lycia_palace",
     "Years later, slightly more mature Bellerophon in finer gold-trimmed cloak walks through a cheering Greek plaza where admiring townspeople applaud him; a proud smirk begins to form on his face."),
    (9, [5, 6, 7, 8, 9], ["bellerophon"], "lycia_palace",
     "Bellerophon stands boastfully on a high marble balcony with hands on his hips and chin raised arrogantly, ignoring the distant temple of Athena and Pegasus waiting quietly below."),
    (9, [10, 11, 12, 13, 14, 15], ["bellerophon", "pegasus"], "mount_olympus_clouds",
     "Bellerophon points ambitiously up toward the distant cloud-wreathed summit of Mount Olympus and climbs onto hesitant Pegasus, urging the winged horse skyward."),
    (9, [16, 17, 18, 19, 20, 21], ["bellerophon", "pegasus", "zeus"], "mount_olympus_clouds",
     "High above a vast sea of clouds near Mount Olympus, Bellerophon and Pegasus fly higher and higher while majestic bearded Zeus looks down from the sunlit cloud peaks with a stern, displeased gaze."),

    # Ch 10 (24 paras: 0..23) -> 5 scenes
    (10, [0, 1, 2, 3, 4], ["bellerophon", "pegasus"], "mount_olympus_clouds",
     "High among bright sunlit clouds, a tiny glowing golden gadfly darts near Pegasus's flank; startled Pegasus bucks sharply and spreads his wings in surprise as Bellerophon loses his grip."),
    (10, [5, 6, 7, 8, 9, 10], ["bellerophon", "pegasus"], "mount_olympus_clouds",
     "Dramatic child-safe wide shot: Bellerophon tumbles downward through soft white clouds above green mountains while Pegasus flies upward away into the distant golden sky."),
    (10, [11, 12, 13, 14, 15], ["bellerophon"], "chimera_badlands",
     "On a quiet grassy meadow below the mountains, bruised and dusty Bellerophon sits up weakly on the ground, reaching one hand toward the empty sky where Pegasus has vanished."),
    (10, [16, 17, 18, 19], ["bellerophon"], "corinth_coast",
     "Somber golden-hour wide shot: older, humble Bellerophon walking slowly and alone with a wooden walking staff along a quiet dusty country road, reflecting sadly on his lost pride."),
    (10, [20, 21, 22, 23, 24], ["pegasus"], "night_sky_pegasus",
     "Magical serene Mediterranean night sky above dark olive hills: thousands of crisp stars twinkle brightly, forming a delicate glowing constellation outline of winged Pegasus soaring across the cosmos."),

    # Ch 11 (28 paras: 0..27) -> 5 scenes (Modern everyday photorealistic kid scenes!)
    (11, [0, 1, 2, 3, 4, 5, 6], ["bellerophon", "pegasus", "athena"], "peirene_spring",
     "Warm sunlit mythic reflection scene: Bellerophon standing humbly beside Pegasus with the golden bridle gleaming gently, remembering the kindness of Athena and his loyal friend."),
    (11, [7, 8, 9, 10, 11, 12, 13, 14], ["modern_kid"], "modern_school_park",
     "Joyful modern 35mm sunlit photograph: Mia (9yo girl in yellow-navy striped t-shirt and denim shorts) beaming proudly as she crosses a grassy elementary school finish line and rides a bicycle along a sunny park path."),
    (11, [15, 16, 17, 18, 19], ["modern_kid"], "modern_school_park",
     "Heartwarming modern sunlit photograph: Mia smiling gratefully and saying thank you while her smiling parents, a kind elementary teacher, and a cheering school friend encourage her at a sunny park picnic bench."),
    (11, [20, 21, 22, 23, 24, 25], ["modern_kid"], "modern_school_park",
     "Warm candid modern photograph on a sunny school playground: Mia offering a helping hand to pull up a classmate and sharing a friendly high-five with classmates, showing kindness and teamwork."),
    (11, [26, 27, 28], ["modern_kid"], "modern_school_park",
     "Inspiring golden-hour portrait in a sunny neighborhood park: Mia looking happily up toward soft glowing afternoon clouds with a brave, kind smile, subtle winged cloud shape drifting in the warm blue sky."),
]

assert len(SCENE_SPECS) == 48, f"Expected 48 scenes, got {len(SCENE_SPECS)}"

# Verify every paragraph in every chapter is covered exactly once
for ch in chapters:
    covered = []
    for (cnum, pidxs, _, _, _) in SCENE_SPECS:
        if cnum == ch["num"]:
            covered.extend(pidxs)
    expected = list(range(len(ch["paras"])))
    assert covered == expected, f"Ch {ch['num']} mismatch: covered={covered} vs expected={expected}"

scenes_by_page = {}
all_scenes = []
for idx, (cnum, pidxs, cids, bg_id, action) in enumerate(SCENE_SPECS, start=1):
    sid = f"s{idx:03d}"
    ch = chapters[cnum - 1]
    lines = []
    # Include chapter title on first scene of each chapter
    if pidxs[0] == 0:
        title_str = f"{cnum}. {ch['title']}"
        lines.append({
            "plain": title_str,
            "html": title_str,
            "indent": 0,
            "is_opening": True,
        })
    for pi in pidxs:
        para = ch["paras"][pi]
        lines.append({
            "plain": strip_md(para),
            "html": md_to_html(para),
            "indent": 0,
            "is_opening": False,
        })

    # Build triple-consistency scene prompt
    char_tokens = "; ".join(CHAR_MAP[cid] for cid in cids)
    bg_token = BG_MAP[bg_id]
    full_panel_prompt = f"{action} Characters: {char_tokens}. Setting: {bg_token}."

    scene_obj = {
        "scene_id": sid,
        "page": cnum,
        "is_stanza_start": True,
        "is_stanza_end": True,
        "image_path": f"illustrations/{sid}.png",
        "lines": lines,
    }
    scenes_by_page.setdefault(str(cnum), []).append(scene_obj)
    all_scenes.append({
        "scene_id": sid,
        "page": cnum,
        "characters": cids,
        "background": bg_id,
        "panel_prompt": full_panel_prompt,
        "text_preview": " ".join(l["plain"] for l in lines)[:140],
    })

# Build 12 exact 2x2 sheets with right 14% pure white watermark margin
sheets_2x2 = []
for s_idx in range(0, len(all_scenes), 4):
    group = all_scenes[s_idx:s_idx + 4]
    sheet_num = s_idx // 4 + 1
    sheet_id = f"sheet_{sheet_num:02d}"
    p1, p2, p3, p4 = group
    prompt_2x2 = (
        f"A 16:9 widescreen 2x2 four-panel storyboard sheet on a pure solid white (#FFFFFF) canvas. "
        f"CRITICAL LAYOUT RULE: Place the 2x2 grid ONLY in the left 86% of the 16:9 image, separated by crisp thin white dividing lines. "
        f"Leave the entire rightmost 14% of the 16:9 image as completely empty solid pure white (#FFFFFF) blank margin space with nothing drawn in it. "
        f"Style for all 4 panels: {STYLE_BASE}. NO text, NO letters, NO captions, NO speech bubbles, NO borders, NO panel numbers.\n"
        f"- Panel 1 (Top-Left): {p1['panel_prompt']}\n"
        f"- Panel 2 (Top-Right): {p2['panel_prompt']}\n"
        f"- Panel 3 (Bottom-Left): {p3['panel_prompt']}\n"
        f"- Panel 4 (Bottom-Right): {p4['panel_prompt']}"
    )
    sheets_2x2.append({
        "sheet_id": sheet_id,
        "scene_ids": [g["scene_id"] for g in group],
        "prompt": prompt_2x2,
    })

assert len(sheets_2x2) == 12

# ---------------------------------------------------------------------------
# 6. Build Expanded Vocabulary (12 KEY Words + ~78 Core Elementary Story Words)
# ---------------------------------------------------------------------------
# Map word -> pages it appears on (case-insensitive whole word)
word_pages = {}
for ch in chapters:
    text = " ".join(strip_md(p) for p in ch["paras"])
    for w in re.findall(r"[A-Za-z']+", text):
        wl = w.lower().strip("'")
        if wl:
            word_pages.setdefault(wl, set()).add(ch["num"])

# Core 12 Words to Remember (level "KEY") + rich story vocabulary (L1/L2/PN)
VOCAB_ENTRIES = [
    # 12 Words to Remember from bellerophon.md (exact Easy Meanings preserved!)
    ("hero", "", "n.", "KEY", "HEE-roh", "영웅", "A brave person who helps others."),
    ("brave", "", "adj.", "KEY", "brayv", "용감한", "Ready to do something hard or scary."),
    ("lie", "", "n.", "KEY", "ly", "거짓말", "Something someone says that is not true."),
    ("secret", "", "adj./n.", "KEY", "SEE-krit", "비밀의, 비밀", "Something that other people do not know."),
    ("monster", "", "n.", "KEY", "MON-ster", "괴물", "A big, scary creature."),
    ("wing", "", "n.", "KEY", "wing", "날개", "A body part that helps an animal fly."),
    ("wings", "wing", "n.", "KEY", "wingz", "날개들", "Body parts that help an animal fly."),
    ("bridle", "", "n.", "KEY", "BRY-dul", "굴레, 고삐", "Something that helps a rider guide a horse."),
    ("spear", "", "n.", "KEY", "speer", "창", "A long stick with a sharp end."),
    ("proud", "", "adj.", "KEY", "prowd", "자랑스러운, 오만한", "Happy about something you did well (or thinking too highly of yourself)."),
    ("thankful", "", "adj.", "KEY", "THANK-ful", "감사하는", "Happy that someone helped you."),
    ("humble", "", "adj.", "KEY", "HUM-bul", "겸손한", "Not thinking you are better than others."),
    ("adventure", "", "n.", "KEY", "ad-VEN-cher", "모험", "An exciting trip or experience."),
    ("adventures", "adventure", "n.", "KEY", "ad-VEN-cherz", "모험들", "Exciting trips or experiences."),

    # Proper Nouns (Mythology)
    ("bellerophon", "", "n.", "PN", "beh-LAIR-uh-fon", "벨레로폰", "The brave young Greek hero who rode Pegasus."),
    ("pegasus", "", "n.", "PN", "PEG-uh-sus", "페가수스", "The famous white flying horse with big wings."),
    ("chimera", "", "n.", "PN", "ky-MEER-uh", "키메라", "A fire-breathing monster with a lion head, goat head, and snake tail."),
    ("athena", "", "n.", "PN", "uh-THEE-nuh", "아테나", "The wise Greek goddess who gave Bellerophon the golden bridle."),
    ("zeus", "", "n.", "PN", "zoos", "제우스", "The king of the Greek gods on Mount Olympus."),
    ("corinth", "", "n.", "PN", "KOR-inth", "고린토스(코린트)", "A beautiful ancient Greek city near the sea."),
    ("proetus", "", "n.", "PN", "PREE-tus", "프로이토스", "The king who believed a lie and sent Bellerophon away."),
    ("iobates", "", "n.", "PN", "eye-OB-uh-teez", "이오바테스", "The king of Lycia who sent Bellerophon to fight the Chimera."),
    ("lycia", "", "n.", "PN", "LISH-ee-uh", "리키아", "The land ruled by King Iobates."),
    ("peirene", "", "n.", "PN", "py-REE-nee", "페이레네", "The cool spring where Bellerophon found Pegasus."),
    ("olympus", "", "n.", "PN", "oh-LIM-pus", "올림포스", "The high mountain home of the Greek gods."),
    ("poseidon", "", "n.", "PN", "poh-SY-dun", "포세이돈", "The Greek god of the sea."),
    ("perseus", "", "n.", "PN", "PUR-see-us", "페르세우스", "A famous Greek hero who defeated Medusa."),
    ("medusa", "", "n.", "PN", "meh-DOO-suh", "메두사", "A mythical monster defeated by Perseus."),
    ("amazons", "", "n.", "PN", "AM-uh-zonz", "아마존족", "Brave women warriors from Greek myth."),
    ("solymi", "", "n.", "PN", "SOL-ih-my", "솔리미족", "A group of strong warriors Bellerophon had to fight."),

    # Expanded Story Vocabulary (L1 & L2)
    ("beautiful", "", "adj.", "L1", "BYOO-tih-ful", "아름다운", "Very pretty and nice to look at."),
    ("strong", "", "adj.", "L1", "strong", "강한, 튼튼한", "Having great power or strength."),
    ("safe", "", "adj.", "L1", "sayf", "안전한", "Not in danger; protected from harm."),
    ("problems", "problem", "n.", "L1", "PROB-lumz", "문제들, 어려움", "Hard things that need to be solved."),
    ("welcomed", "welcome", "v.", "L1", "WEL-kumd", "환영했다", "Greeted someone in a warm, friendly way."),
    ("trouble", "", "n.", "L1", "TRUB-ul", "곤경, 문제", "A difficult or bad situation."),
    ("believed", "believe", "v.", "L1", "bih-LEEVD", "믿었다", "Thought that something was true."),
    ("angry", "", "adj.", "L1", "ANG-gree", "화난", "Feeling very mad or upset."),
    ("fair", "", "adj.", "L1", "fair", "공정한", "Right and equal for everyone."),
    ("plan", "", "n.", "L1", "plan", "계획", "An idea for how to do something."),
    ("letter", "", "n.", "L1", "LET-er", "편지", "A written message sent to someone."),
    ("trip", "", "n.", "L1", "trip", "여행", "A journey from one place to another."),
    ("terrible", "", "adj.", "L2", "TAIR-uh-bul", "끔찍한, 무서운", "Very bad or scary."),
    ("message", "", "n.", "L1", "MES-ij", "메시지, 전언", "Words sent to tell someone something."),
    ("danger", "", "n.", "L1", "DAYN-jer", "위험", "The chance of getting hurt."),
    ("special", "", "adj.", "L1", "SPESH-ul", "특별한", "Different from usual in a good or important way."),
    ("fight", "", "v.", "L1", "fyt", "싸우다", "To battle against someone or something."),
    ("sharp", "", "adj.", "L1", "sharp", "날카로운", "Having a thin edge or point that can cut."),
    ("burned", "burn", "v.", "L1", "burnd", "태웠다", "Hurt or destroyed with fire."),
    ("afraid", "", "adj.", "L1", "uh-FRAYD", "두려워하는", "Feeling scared."),
    ("worried", "worry", "adj.", "L1", "WUR-eed", "걱정하는", "Thinking about bad things that might happen."),
    ("alone", "", "adv./adj.", "L1", "uh-LOHN", "혼자서", "Without anyone else."),
    ("defeated", "defeat", "v.", "L2", "dih-FEE-tid", "물리쳤다", "Won a fight or battle against someone."),
    ("catch", "", "v.", "L1", "kach", "잡다", "To grab or hold something moving."),
    ("goddess", "", "n.", "L2", "GOD-is", "여신", "A female god in old stories."),
    ("wisdom", "", "n.", "L2", "WIZ-dum", "지혜", "Knowing what is smart and right to do."),
    ("wise", "", "adj.", "L2", "wyz", "지혜로운", "Smart and able to make good choices."),
    ("dream", "", "n.", "L1", "dreem", "꿈", "Pictures and stories in your mind while you sleep."),
    ("golden", "", "adj.", "L1", "GOHL-dun", "황금빛의, 금으로 된", "Made of gold or bright yellow like gold."),
    ("guide", "", "v.", "L2", "gyd", "이끌다, 안내하다", "To show the way or steer."),
    ("spring", "", "n.", "L2", "spring", "샘", "A place where cool water comes up from the ground."),
    ("climbed", "climb", "v.", "L1", "klymd", "올라탔다", "Moved up onto something."),
    ("below", "", "prep.", "L1", "bih-LOH", "~아래에", "Lower down than something else."),
    ("wonderful", "", "adj.", "L1", "WUN-der-ful", "멋진, 훌륭한", "Very good and making you happy."),
    ("scary", "", "adj.", "L1", "SKAIR-ee", "무서운", "Making you feel afraid."),
    ("attacked", "attack", "v.", "L2", "uh-TAKT", "공격했다", "Tried to hurt or fight against something."),
    ("tired", "", "adj.", "L1", "TY-erd", "지친, 피곤한", "Needing to rest after working hard."),
    ("patted", "pat", "v.", "L1", "PAT-id", "쓰다듬었다", "Tapped gently with an open hand to show kindness."),
    ("alive", "", "adj.", "L1", "uh-LYV", "살아 있는", "Living; not dead."),
    ("dangerous", "", "adj.", "L2", "DAYN-jer-us", "위험한", "Able to cause harm or get you hurt."),
    ("marry", "", "v.", "L1", "MAIR-ee", "결혼하다", "To become someone's husband or wife."),
    ("famous", "", "adj.", "L1", "FAY-mus", "유명한", "Known by very many people."),
    ("forgot", "forget", "v.", "L1", "fer-GOT", "잊었다", "Did not remember something."),
    ("clouds", "cloud", "n.", "L1", "klowdz", "구름들", "White or gray puffy shapes floating in the sky."),
    ("bite", "", "v./n.", "L1", "byt", "물다", "To use teeth or a sharp mouth to pinch skin."),
    ("pain", "", "n.", "L1", "payn", "고통, 아픔", "A hurting feeling in your body."),
    ("ground", "", "n.", "L1", "grownd", "땅, 지면", "The solid earth under your feet."),
    ("mistake", "", "n.", "L1", "mih-STAYK", "실수", "Something you do wrong by accident."),
    ("grade", "", "n.", "L1", "grayd", "성적, 점수", "A score or mark you get for school work."),
    ("kind", "", "adj.", "L1", "kynd", "친절한", "Friendly, caring, and nice to others."),
    ("winner", "", "n.", "L1", "WIN-er", "승자, 우승자", "The person who comes in first place."),
    ("heart", "", "n.", "L1", "hart", "마음, 심장", "The part inside you linked to love and feelings."),
]

vocab_dict = {}
level_counts = {}
for (w, lemma, pos, level, pron, ko, en) in VOCAB_ENTRIES:
    pages = sorted(word_pages.get(w, set()))
    # Include key words even if 'humble' appears in Remember the Lesson
    if not pages and level == "KEY":
        pages = [11]
    vocab_dict[w] = {
        "w": w,
        "display": w.capitalize() if level == "PN" else w,
        "lemma": lemma,
        "pos": pos,
        "level": level,
        "pron": pron,
        "ko": ko,
        "en": en,
        "pages": pages,
    }
    level_counts[level] = level_counts.get(level, 0) + 1

vocab_data = {
    "stats": {
        "total_words": len(vocab_dict),
        "total_phrases": 0,
        "with_pron": sum(1 for v in vocab_dict.values() if v["pron"]),
        "levels": level_counts,
    },
    "dict": vocab_dict,
}

# ---------------------------------------------------------------------------
# 7. Write all JSON & JS data files
# ---------------------------------------------------------------------------
def write_js(path: Path, var_name: str, obj):
    text = f"window.{var_name} = {json.dumps(obj, ensure_ascii=False, indent=2)};\n"
    path.write_text(text, encoding="utf-8")

write_js(DATA_DIR / "book_data.js", "BOOK_DATA", book_data)
write_js(DATA_DIR / "scenes_data.js", "SCENES_BY_PAGE", scenes_by_page)
write_js(DATA_DIR / "vocab_data.js", "VOCAB_DATA", vocab_data)
write_js(DATA_DIR / "illustrations_manifest.js", "GENERATED_SCENES", {})

characters_payload = {
    "era": "Ancient Classical Greece (Corinth & Lycia) + Modern Everyday Classroom (Ch 11)",
    "style": "Photorealistic 35mm Kodak film photography (PG family-friendly live-action mythological film)",
    "heightSheets": height_sheets,
    "heightsCm": {c["id"]: c["heightCm"] for c in characters},
    "characters": characters,
}
write_js(DATA_DIR / "characters_data.js", "CHARACTERS_DATA", characters_payload)
(DATA_DIR / "characters.json").write_text(
    json.dumps(characters_payload, ensure_ascii=False, indent=2), encoding="utf-8"
)

backgrounds_payload = {
    "style": "Photorealistic 35mm Kodak film photography (4-view location reference sheets)",
    "backgrounds": backgrounds,
}
write_js(DATA_DIR / "backgrounds_data.js", "BACKGROUNDS_DATA", backgrounds_payload)
(DATA_DIR / "backgrounds.json").write_text(
    json.dumps(backgrounds_payload, ensure_ascii=False, indent=2), encoding="utf-8"
)

activities_payload = {
    "title": "Let's Talk! & Remember the Lesson",
    "subtitle": "Small Talk Questions for Teachers and Children",
    "talkQuestions": talk_items,
    "keyWords": key_words,
    "lessons": lessons,
}
write_js(DATA_DIR / "activities_data.js", "ACTIVITIES_DATA", activities_payload)

(DATA_DIR / "scenes_prompts.json").write_text(
    json.dumps({"scenes": all_scenes, "sheets_2x2": sheets_2x2}, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

print("SUCCESS!")
print(f"  Chapters/Pages: {len(book_pages)}")
print(f"  Scenes: {len(all_scenes)} ({len(sheets_2x2)} x 2x2 sheets)")
print(f"  Characters/Creatures: {len(characters)} (+ {len(height_sheets)} height sheets)")
print(f"  Backgrounds: {len(backgrounds)}")
print(f"  Vocab entries: {len(vocab_dict)} ({level_counts})")
print(f"  Talk Q&A: {len(talk_items)}, Lessons: {len(lessons)}")
