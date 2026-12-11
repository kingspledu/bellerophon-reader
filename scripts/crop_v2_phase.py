import json
from pathlib import Path
from PIL import Image

ASIDE_OUT = Path(r"C:\Users\고보민\.aside\u\0\sessions\2026-12-11_zX7WhY05zjzJjXXF\out\raw_v2")
ROOT = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\bellerophon-reader")
ILLUST_DIR = ROOT / "illustrations"
DATA_DIR = ROOT / "data"

def is_white_row(px, y, x0, x1, thresh=238):
    step = max(1, (x1 - x0) // 120)
    white = sum(1 for x in range(x0, x1, step) if all(c >= thresh for c in px[x, y][:3]))
    return (white / max(1, len(range(x0, x1, step)))) > 0.90

def is_white_col(px, x, y0, y1, thresh=238):
    step = max(1, (y1 - y0) // 120)
    white = sum(1 for y in range(y0, y1, step) if all(c >= thresh for c in px[x, y][:3]))
    return (white / max(1, len(range(y0, y1, step)))) > 0.90

def trim_white_edges(im, inset=3):
    w, h = im.size
    px = im.load()
    x0, y0, x1, y1 = 0, 0, w, h
    while x0 < x1 - 10 and is_white_col(px, x0, y0, y1): x0 += 1
    while x1 > x0 + 10 and is_white_col(px, x1 - 1, y0, y1): x1 -= 1
    while y0 < y1 - 10 and is_white_row(px, y0, x0, x1): y0 += 1
    while y1 > y0 + 10 and is_white_row(px, y1 - 1, x0, x1): y1 -= 1
    return im.crop((min(x0 + inset, x1 - 1), min(y0 + inset, y1 - 1), max(x1 - inset, x0 + 1), max(y1 - inset, y0 + 1)))

def split_2x2_right_margin_v2(im):
    w, h = im.size
    px = im.load()
    gx1 = int(w * 0.89)
    while gx1 > int(w * 0.65) and is_white_col(px, gx1 - 1, int(h * 0.08), int(h * 0.92)):
        gx1 -= 1
    gx0 = 0
    while gx0 < int(w * 0.15) and is_white_col(px, gx0, int(h * 0.08), int(h * 0.92)):
        gx0 += 1
    gy0 = 0
    while gy0 < int(h * 0.15) and is_white_row(px, gy0, gx0, gx1):
        gy0 += 1
    gy1 = h
    while gy1 > int(h * 0.85) and is_white_row(px, gy1 - 1, gx0, gx1):
        gy1 -= 1

    grid = im.crop((gx0, gy0, gx1, gy1))
    gw, gh = grid.size
    gpx = grid.load()
    vx = [x for x in range(int(gw * 0.43), int(gw * 0.57)) if is_white_col(gpx, x, 5, gh - 5)]
    hy = [y for y in range(int(gh * 0.43), int(gh * 0.57)) if is_white_row(gpx, y, 5, gw - 5)]
    sx = (vx[0] + vx[-1]) // 2 if vx else gw // 2
    sy = (hy[0] + hy[-1]) // 2 if hy else gh // 2

    boxes = [(0, 0, sx, sy), (sx, 0, gw, sy), (0, sy, sx, gh), (sx, sy, gw, gh)]
    return [trim_white_edges(grid.crop(b), inset=3) for b in boxes], (gx1 / w * 100.0)

meta = json.loads((DATA_DIR / "scenes_prompts_v2.json").read_text(encoding="utf-8"))
newly_cropped = 0
for sheet in meta["sheets_2x2"]:
    sid = sheet["sheet_id"]
    raw_p = ASIDE_OUT / f"{sid}.png"
    if not raw_p.exists():
        continue
    # Skip if all 4 target PNGs already exist
    if all((ILLUST_DIR / f"{sc}.png").exists() for sc in sheet["scene_ids"]):
        continue
    im = Image.open(raw_p).convert("RGB")
    panels, pct = split_2x2_right_margin_v2(im)
    for sc_id, p_im in zip(sheet["scene_ids"], panels):
        p_im.save(ILLUST_DIR / f"{sc_id}.png", "PNG", optimize=True)
        newly_cropped += 1
    print(f"Cropped {sid} (grid {pct:.1f}%) -> {', '.join(sheet['scene_ids'])}")

# Rebuild manifest strictly from existing PNG files
manifest = {}
for sc in meta["scenes"]:
    if (ILLUST_DIR / f"{sc['scene_id']}.png").exists():
        manifest[sc["scene_id"]] = True

(DATA_DIR / "illustrations_manifest.js").write_text(
    f"window.GENERATED_SCENES = {json.dumps(manifest, ensure_ascii=False)};\n",
    encoding="utf-8",
)
print(f"Newly cropped: {newly_cropped} | Total ready scenes: {len(manifest)} / {meta['total_scenes']}")
