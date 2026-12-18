"""sheet3.py DIR OUT [ids]: three frames per shot (first, middle, last), four shots a row."""
import sys, os, glob, json
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
ids = sys.argv[3].split(",") if len(sys.argv) > 3 else [s["id"] for s in json.load(open(os.path.join(here, "shots.json")))["shots"]]
W, H = 180, 320
cols = 4
rows = (len(ids) + cols - 1) // cols
im = Image.new("RGB", (cols * (3 * W + 8), rows * H), "white")
for k, i in enumerate(ids):
    fs = sorted(glob.glob(f"{d}/{i}/*.png"))
    for j, f in enumerate(fs[:3] if len(fs) <= 3 else [fs[0], fs[len(fs) // 2], fs[-1]]):
        q = Image.open(f).convert("RGB").resize((W, H))
        ImageDraw.Draw(q).text((4, 3), f"{i} {os.path.basename(f)[:4]}", fill="white")
        im.paste(q, ((k % cols) * (3 * W + 8) + j * W, (k // cols) * H))
im.save(out, quality=86)
