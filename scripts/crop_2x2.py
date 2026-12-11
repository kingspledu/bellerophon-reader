import json
import shutil
from pathlib import Path
from PIL import Image

ASIDE_OUT = Path(r"C:\Users\고보민\.aside\u\0\sessions\2026-12-11_zX7WhY05zjzJjXXF\out")
ROOT = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\bellerophon-reader")
ILLUST_DIR = ROOT / "illustrations"
DATA_DIR = ROOT / "data"

# 1. Copy character, height, and background sheets
copied = 0
for rel_dir in ["characters/sheets_individual", "characters/height_sheets", "backgrounds/sheets"]:
    src_dir = ASIDE_OUT / rel_dir
    dst_dir = ROOT / rel_dir
    dst_dir.mkdir(parents=True, exist_ok=True)
    for f in sorted(src_dir.glob("*.png")):
        shutil.copy2(f, dst_dir / f.name)
        copied += 1
print(f"Copied {copied} bible sheets into {ROOT}")

# 2. Pillow 89% reverse-scan watermark removal & 2x2 precise auto-crop
def is_white_row(px, y, x0, x1, thresh=238):
    step = max(1, (x1 - x0) // 120)
    white = sum(1 for x in range(x0, x1, step) if all(c >= thresh for c in px[x, y][:3]))
    total = len(range(x0, x1, step))
    return (white / max(1, total)) > 0.90

def is_white_col(px, x, y0, y1, thresh=238):
    step = max(1, (y1 - y0) // 120)
    white = sum(1 for y in range(y0, y1, step) if all(c >= thresh for c in px[x, y][:3]))
    total = len(range(y0, y1, step))
    return (white / max(1, total)) > 0.90

def trim_white_edges(im, inset=3):
    w, h = im.size
    px = im.load()
    x0, y0, x1, y1 = 0, 0, w, h
    while x0 < x1 - 10 and is_white_col(px, x0, y0, y1):
        x0 += 1
    while x1 > x0 + 10 and is_white_col(px, x1 - 1, y0, y1):
        x1 -= 1
    while y0 < y1 - 10 and is_white_row(px, y0, x0, x1):
        y0 += 1
    while y1 > y0 + 10 and is_white_row(px, y1 - 1, x0, x1):
        y1 -= 1
    return im.crop((min(x0 + inset, x1 - 1), min(y0 + inset, y1 - 1), max(x1 - inset, x0 + 1), max(y1 - inset, y0 + 1)))

def split_2x2_right_margin_v2(im):
    w, h = im.size
    px = im.load()
    # v2 rule: start reverse-scan from 89% width to fully cut right 14% watermark margin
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
    panels = [trim_white_edges(grid.crop(b), inset=3) for b in boxes]
    return panels, (gx0, gy0, gx1, gy1, sx, sy, w, h)

prompts_meta = json.loads((DATA_DIR / "scenes_prompts.json").read_text(encoding="utf-8"))
ILLUST_DIR.mkdir(parents=True, exist_ok=True)
manifest = {}

for sheet in prompts_meta["sheets_2x2"]:
    sid = sheet["sheet_id"]
    raw_path = ASIDE_OUT / "raw_2x2" / f"{sid}.png"
    assert raw_path.exists(), f"Missing {raw_path}"
    im = Image.open(raw_path).convert("RGB")
    panels, meta = split_2x2_right_margin_v2(im)
    gx0, gy0, gx1, gy1, sx, sy, w, h = meta
    sizes = []
    for scene_id, p_im in zip(sheet["scene_ids"], panels):
        out_p = ILLUST_DIR / f"{scene_id}.png"
        p_im.save(out_p, "PNG", optimize=True)
        manifest[scene_id] = True
        sizes.append(f"{scene_id}:{p_im.size[0]}x{p_im.size[1]}")
    print(f"{sid} ({w}x{h}) grid=[{gx0}..{gx1}, {gy0}..{gy1}] ({gx1/w*100:.1f}%) -> " + ", ".join(sizes))

manifest_js = f"window.GENERATED_SCENES = {json.dumps(manifest, ensure_ascii=False)};\n"
(DATA_DIR / "illustrations_manifest.js").write_text(manifest_js, encoding="utf-8")
print(f"Updated illustrations_manifest.js with {len(manifest)} scenes!")
