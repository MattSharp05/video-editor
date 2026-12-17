"""strip.py OUT COLS WIDTH img...: plain contact strip."""
import sys
from PIL import Image
out, cols, w, fs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
h = w * 16 // 9
s = Image.new("RGB", (w * cols, h * ((len(fs) - 1) // cols + 1)))
for i, f in enumerate(fs): s.paste(Image.open(f).convert("RGB").resize((w, h)), (w * (i % cols), h * (i // cols)))
s.save(out, quality=90)
