"""strip.py DIR SHOT FIRST LAST [STEP] OUT [crop x0,y0,x1,y1 as fractions]: consecutive frames side by side."""
import sys
from PIL import Image, ImageDraw
d, sh, a, b, st, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
crop = [float(x) for x in sys.argv[7].split(",")] if len(sys.argv) > 7 else None
fs = list(range(a, b + 1, st))
ims = []
for f in fs:
    q = Image.open(f"{d}/{sh}/{f:04d}.png").convert("RGB")
    if crop:
        W, H = q.size
        q = q.crop((int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H)))
    ImageDraw.Draw(q).text((3, 3), str(f), fill="white")
    ims.append(q)
w, h = ims[0].size
cols = min(len(ims), 8)
S = Image.new("RGB", (w * cols, h * ((len(ims) + cols - 1) // cols)))
for i, q in enumerate(ims):
    S.paste(q, ((i % cols) * w, (i // cols) * h))
S.save(out, quality=88)
