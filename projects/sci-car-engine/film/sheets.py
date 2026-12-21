"""sheets.py MP4 OUTDIR [fps=2] [cols=8] [width=230] [start end]: timestamped contact sheets, 24 tiles a sheet."""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
mp4, out = sys.argv[1:3]
fps = float(sys.argv[3]) if len(sys.argv) > 3 else 2
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 8
W = int(sys.argv[5]) if len(sys.argv) > 5 else 230
a = float(sys.argv[6]) if len(sys.argv) > 6 else 0
b = float(sys.argv[7]) if len(sys.argv) > 7 else 1e9
H = round(W * 16 / 9)
os.makedirs(out, exist_ok=True)
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(min(b - a, 999)), "-i", mp4, "-vf", f"fps={fps}:round=down,scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
n = cols * 3
for s in range(0, len(F), n):
    im = Image.new("RGB", (cols * W, 3 * H))
    for i, x in enumerate(F[s:s + n]):
        t = Image.fromarray(x); d = ImageDraw.Draw(t)
        d.rectangle((0, 0, 58, 17), fill="black"); d.text((3, 1), f"{a + (s + i) / fps:.2f}s", font=f, fill="white")
        im.paste(t, (i % cols * W, i // cols * H))
    im.save(f"{out}/sheet_{s // n:02d}.jpg", quality=88)
print(len(F), "frames")
