"""strip.py OUT W COLS SHOT a:b:step ... : consecutive full-size frames on one sheet (contact and pop checks)."""
import glob, sys
from PIL import Image, ImageDraw
o, w, c = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
fs = []
for s, r in zip(sys.argv[4::2], sys.argv[5::2]):
    a, b, k = map(int, r.split(":"))
    fs += [(s, i) for i in range(a, b, k)]
h = w * 16 // 9
S = Image.new("RGB", (c * w, -(-len(fs) // c) * h))
for n, (s, i) in enumerate(fs):
    im = Image.open(f"out/frames/{s}/{i:04d}.png").convert("RGB").resize((w, h), Image.LANCZOS)
    ImageDraw.Draw(im).text((4, 4), f"{s} {i}", fill="white")
    S.paste(im, (n % c * w, n // c * h))
S.save(o, quality=88)
