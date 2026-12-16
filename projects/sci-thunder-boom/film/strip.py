"""strip.py OUT.png COLS img...: plain contact strip."""
import sys
from PIL import Image
out, cols, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = [Image.open(f).convert("RGB") for f in fs]
w, h = ims[0].size
s = Image.new("RGB", (w * min(cols, len(ims)), h * ((len(ims) - 1) // cols + 1)))
for i, m in enumerate(ims):
    s.paste(m.resize((w, h)), (w * (i % cols), h * (i // cols)))
s.save(out)
