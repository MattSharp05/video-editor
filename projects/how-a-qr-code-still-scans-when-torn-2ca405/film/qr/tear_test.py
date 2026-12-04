# Check the film's damage on the real code: paint the torn/smudged/logo areas white or black at 20 px/module with a
# 4-module quiet zone, then decode with OpenCV. Prints the damaged codewords (of 44) and whether it still decodes.
import json, sys, numpy as np, cv2
from PIL import Image, ImageDraw
d = json.load(open('qr.json')); N = d['size']; S = 20; Q = 4
def render(polys_white=(), polys_black=(), rot=0):
    W = (N + 2 * Q) * S; im = Image.new('L', (W, W), 255); dr = ImageDraw.Draw(im)
    for r in range(N):
        for c in range(N):
            if d['dark'][r][c]: dr.rectangle([(c + Q) * S, (r + Q) * S, (c + Q + 1) * S - 1, (r + Q + 1) * S - 1], fill=0)
    for p in polys_white: dr.polygon([((x + Q) * S, (y + Q) * S) for x, y in p], fill=255)
    for p in polys_black: dr.polygon([((x + Q) * S, (y + Q) * S) for x, y in p], fill=0)
    return np.array(im.rotate(rot, expand=True, fillcolor=255))
def hit(polys):
    m = Image.new('L', (N * 10, N * 10), 0); dr = ImageDraw.Draw(m)
    for p in polys: dr.polygon([(x * 10, y * 10) for x, y in p], fill=1)
    a = np.array(m); cws = set(); mods = 0
    for r in range(N):
        for c in range(N):
            if a[r * 10 + 5, c * 10 + 5]:
                mods += 1
                if d['cw'][r][c] >= 0: cws.add(d['cw'][r][c])
    return mods, sorted(cws)
def dec(img):
    s, *_ = cv2.QRCodeDetector().detectAndDecode(cv2.cvtColor(img, cv2.COLOR_GRAY2BGR))
    if s: return s
    try:
        s, *_ = cv2.QRCodeDetectorAruco().detectAndDecode(cv2.cvtColor(img, cv2.COLOR_GRAY2BGR))
    except Exception: pass
    return s
if __name__ == '__main__':
    cases = json.load(open(sys.argv[1]))
    for name, cs in cases.items():
        polys = cs.get('white', []) + cs.get('black', [])
        mods, cws = hit(polys)
        img = render(cs.get('white', []), cs.get('black', []), cs.get('rot', 0))
        cv2.imwrite(f'/tmp/qr/{name}.png', img)
        print(f'{name:10s} modules {mods:3d}/625 ({mods/625:.0%}) codewords {len(cws):2d}/44 ({len(cws)/44:.0%}) -> {dec(img)!r}')
