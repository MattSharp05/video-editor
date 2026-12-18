"""Textures made from the rendered duck photo (out/frames/photo/0000.png): python make_tex.py"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageOps
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, "tex"); os.makedirs(T, exist_ok=True)
p = Image.open(os.path.join(H, "out/frames/photo/0000.png")).convert("RGB")
p.save(f"{T}/photo.png")
# phone screen: full-bleed viewfinder with a white shutter button and a zoom pill (no brand marks)
W, Hh = 1080, 2282
sc = p.resize((round(p.width * Hh / p.height), Hh), Image.LANCZOS)
x0 = (sc.width - W) // 2
sc = sc.crop((x0, 0, x0 + W, Hh))
d = ImageDraw.Draw(sc, "RGBA")
cx, cy = W // 2, round(Hh * (1 - .134))
d.ellipse((cx - 124, cy - 124, cx + 124, cy + 124), outline=(255, 255, 255, 255), width=16)
d.ellipse((cx - 98, cy - 98, cx + 98, cy + 98), fill=(255, 255, 255, 255))
d.rounded_rectangle((cx - 70, cy - 330, cx + 70, cy - 250), 40, fill=(30, 30, 40, 150))
d.ellipse((cx - 30, cy - 320, cx + 30, cy - 260), fill=(255, 214, 10, 255))
sc.save(f"{T}/screen.png")
# the finished photo filling the screen, no buttons (the last shot)
ph = p.resize((round(p.width * Hh / p.height), Hh), Image.LANCZOS)
ph.crop((x0, 0, x0 + W, Hh)).save(f"{T}/screen_photo.png")
# the chip sees the picture upside down (rotated so the duck's head is at -x on the die) and, without windows, in gray
c = p.rotate(90, expand=True)
c.save(f"{T}/chip_color.png")
g = ImageOps.grayscale(c).convert("RGB")
g = ImageOps.autocontrast(g, cutoff=1)
g.save(f"{T}/chip_gray.png")
g.filter(ImageFilter.GaussianBlur(38)).save(f"{T}/chip_gray_blur.png")
c.filter(ImageFilter.GaussianBlur(38)).save(f"{T}/chip_color_blur.png")
print("ok", sc.size, c.size)
# the bucket field: one cell per bucket over the duck's part of the chip picture (chip orientation), 28 x 24
import json
import numpy as np
a = np.asarray(c, dtype=np.float32) / 255.0
NX, NY = 28, 24
u0, u1, v0, v1 = .27, .73, .24, .76                   # x along the die (u), y across it (v, image rows go down = -y)
cells = []
for j in range(NY):
    row = []
    for i in range(NX):
        x0, x1 = int((u0 + (u1 - u0) * i / NX) * a.shape[1]), int((u0 + (u1 - u0) * (i + 1) / NX) * a.shape[1])
        yb = 1 - (v0 + (v1 - v0) * (j + 1) / NY); yt = 1 - (v0 + (v1 - v0) * j / NY)
        r0, r1 = int(yb * a.shape[0]), int(yt * a.shape[0])
        m = a[r0:r1, x0:x1].reshape(-1, 3).mean(0)
        row.append([round(float(x), 4) for x in m])
    cells.append(row)
json.dump({"nx": NX, "ny": NY, "uv": [u0, u1, v0, v1], "rgb": cells}, open(f"{T}/grid.json", "w"))
print("grid", NX, NY)
