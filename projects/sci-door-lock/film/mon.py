"""mon.py OUT.jpg W img...: tile images side by side."""
import sys
from PIL import Image
o, w = sys.argv[1], int(sys.argv[2]); ims = [Image.open(p).convert("RGB") for p in sys.argv[3:]]
h = round(w * ims[0].height / ims[0].width); c = min(len(ims), max(1, 2000 // w)); r = (len(ims) + c - 1) // c
s = Image.new("RGB", (c * w, r * h))
for i, m in enumerate(ims): s.paste(m.resize((w, h), Image.LANCZOS), (i % c * w, i // c * h))
s.save(o, quality=90)
