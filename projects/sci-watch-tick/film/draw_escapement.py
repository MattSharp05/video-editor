"""Flat check drawing of the escapement: draw_escapement.py OUT.png phi,th phi,th ..."""
import sys
from PIL import Image, ImageDraw
from escapement import *
out, *st = sys.argv[1:]
W = 620
im = Image.new("RGB", (W * len(st), W), "white"); g = ImageDraw.Draw(im)
for i, s in enumerate(st):
    ph, th = map(float, s.split(","))
    S = 150; f = lambda p: (W * i + W / 2 + p[0] * S, W - 40 - (p[1] - .9) * S)
    for k in range(N):
        for pc in TOOTH:
            g.polygon([f(rot(p, -(th + 24 * k))) for p in pc], outline="black", fill="#f6c")
    for j in (ENTRY, EXIT):
        g.polygon([f(p) for p in placed(j, ph)], outline="black", fill="#e33")
    x, y = f(P); g.ellipse((x - 5, y - 5, x + 5, y + 5), fill="blue"); g.text((W * i + 5, 5), f"phi {ph} th {th:.2f} ov {hit(ph, th):.3f}", fill="black")
im.save(out)
