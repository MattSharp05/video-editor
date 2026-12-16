"""sheet.py OUT.jpg FRAMES_DIR shots.json [--cols N]: one row per shot cell of its rendered stills, labelled."""
import json, sys, glob, os
from PIL import Image, ImageDraw, ImageFont
out, d, sj = sys.argv[1:4]; only = sys.argv[4].split(",") if len(sys.argv) > 4 else None
W = 190; H = round(W * 16 / 9); tiles = []
f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 12)
for r in json.load(open(sj))["shots"]:
    if only and r["id"] not in only: continue
    for p in sorted(glob.glob(f"{d}/{r['id']}/*.png")):
        n = int(os.path.basename(p)[:4])
        im = Image.open(p).convert("RGB").resize((W, H)); g = ImageDraw.Draw(im)
        g.rectangle((0, 0, 92, 15), fill="black"); g.text((3, 1), f"{r['id']} {(r['start']+n)/30:.2f}s", font=f, fill="white")
        tiles.append(im)
c = 12 if len(tiles) > 30 else 9; rows = (len(tiles) + c - 1) // c
s = Image.new("RGB", (c * W, rows * H))
for i, t in enumerate(tiles): s.paste(t, (i % c * W, i // c * H))
s.save(out, quality=88); print(len(tiles), s.size)
