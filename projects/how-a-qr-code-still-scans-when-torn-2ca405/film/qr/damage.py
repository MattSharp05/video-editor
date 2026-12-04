# The film's damage shapes in module coordinates (0..25), written to ../src/damage.json, then decoded on the real code
# by tear_test.py: every shape the film says "still scans" must decode, and the corner tear must not.
import json, random, math
random.seed(7)
def jag(pts, step=0.9, amp=0.35, closed_edges=None):
    # subdivide each edge and jitter it perpendicular: a paper-tear edge; edges flagged False stay straight (off-card)
    out = []
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]; out.append(a)
        if closed_edges and not closed_edges[i]: continue
        L = math.dist(a, b); k = max(1, int(L / step))
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        for j in range(1, k):
            t = j / k; r = random.uniform(-amp, amp)
            out.append((round(a[0] + (b[0] - a[0]) * t + nx * r, 2), round(a[1] + (b[1] - a[1]) * t + ny * r, 2)))
    return [list(p) for p in out]
E = 27.5  # beyond the card edge
tear = jag([(E, 8.6), (21, 9.4), (19.2, 12), (17.6, 15.5), (17.3, 18), (18.5, 21), (18, 24.2), (E, 24.2)],
           closed_edges=[True] * 6 + [False, False])
corner = jag([(-2.5, -2.5), (8.6, -2.5), (8.3, 3.5), (7.6, 8.4), (-2.5, 8.8)], closed_edges=[False, True, True, False, False])
blob = lambda cx, cy, r, n=18: [[round(cx + r * (1 + random.uniform(-0.18, 0.18)) * math.cos(2 * math.pi * i / n), 2),
                                 round(cy + r * (1 + random.uniform(-0.18, 0.18)) * math.sin(2 * math.pi * i / n), 2)] for i in range(n)]
smudge = blob(11.5, 11.8, 3.1)
logo = [[9.5, 9.5], [15.5, 9.5], [15.5, 15.5], [9.5, 15.5]]
# the final "beating": a smaller bite, a small smudge and a sticker together
bite = jag([(E, 10.5), (21.5, 11), (20.2, 14), (21, 17.2), (E, 17.6)], closed_edges=[True, True, True, True, False])
smudge2 = blob(4.2, 14.2, 1.7)
sticker = [[11, 18.5], [14.5, 18.5], [14.5, 22], [11, 22]]
D = {'tear': tear, 'corner': corner, 'smudge': smudge, 'logo': logo, 'bite': bite, 'smudge2': smudge2, 'sticker': sticker}
json.dump(D, open('../src/damage.json', 'w'))
json.dump({'clean': {}, 'rot30': {'rot': 30}, 'rot180': {'rot': 180},
           'tear': {'white': [tear]}, 'smudge': {'black': [smudge]}, 'logo': {'white': [logo]},
           'corner': {'white': [corner]}, 'beating': {'white': [bite, sticker], 'black': [smudge2]},
           'beating180': {'white': [bite, sticker], 'black': [smudge2], 'rot': 180}}, open('cases.json', 'w'))
