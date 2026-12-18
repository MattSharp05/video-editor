"""tile.py OUT.jpg CELL_W COLS img...: plain contact sheet"""
import sys
from PIL import Image, ImageDraw
o, w, c, *f = sys.argv[1:]; w, c = int(w), int(c); h = round(w * 16 / 9)
im = Image.new("RGB", (w * min(c, len(f)), h * -(-len(f) // c)))
for i, p in enumerate(f):
    q = Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS); ImageDraw.Draw(q).text((4, 3), "/".join(p.split("/")[-2:])[:-4], fill="black")
    im.paste(q, (i % c * w, i // c * h))
im.save(o, quality=90)
