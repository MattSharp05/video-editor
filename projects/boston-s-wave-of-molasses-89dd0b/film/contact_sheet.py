#!/usr/bin/env python3
"""Contact sheet of review stills with each still's time and caption: python3 contact_sheet.py sheet.jpg stills.json
(stills.json from scripts/stills.mts: [{file, frame, t_s, caption}], files beside it)."""
import json, os, sys
from PIL import Image, ImageDraw
out, meta = sys.argv[1], sys.argv[2]
rows = json.load(open(meta)); base = os.path.dirname(meta)
W, cols, band = 300, 5, 44
w0, h0 = Image.open(os.path.join(base, rows[0]["file"])).size; H = round(W * h0 / w0)
sheet = Image.new("RGB", (cols * W, ((len(rows) + cols - 1) // cols) * (H + band)), "white")
d = ImageDraw.Draw(sheet)
for i, r in enumerate(rows):
    x, y = (i % cols) * W, (i // cols) * (H + band)
    sheet.paste(Image.open(os.path.join(base, r["file"])).convert("RGB").resize((W, H)), (x, y + band))
    d.text((x + 6, y + 4), f'{r["file"]}  {r["t_s"]:.2f}s  f{r["frame"]}', fill="black")
    d.text((x + 6, y + 22), r["caption"][:44], fill=(90, 90, 90))
sheet.save(out, quality=88)
print(out)
