"""A seven-element phone lens, traced with Snell's law (no Blender needed). Units: mm. The optical axis is z; the sensor
face is z = 0 and light travels toward -z. The prescription is ours (Apple publishes none): seven plastic elements with
'gull-wing' edges like phone lenses, tuned here so the stack focuses an object 300 mm away onto the sensor.
Each element: (z of front vertex, thickness, front curvature, back curvature, front A4, back A4, clear radius, outer radius, index)."""
import math

N_PLASTIC = (1.544, 1.661)              # the two plastics phone lenses alternate (low and high index)
import json, os
ELEMENTS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lens.json"))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lens.json")) else [  # zf,   t,    c1,     c2,     a1,     a2,   clear, outer, n
    (6.05, .95,  .330,  -.020,  .000,  .000,  1.95, 2.15, 0),
    (5.00, .32,  .090,   .260,  .000,  .000,  1.85, 2.25, 1),
    (4.52, .48,  .020,  -.050,  .000,  .000,  1.90, 2.45, 0),
    (3.88, .42, -.120,  -.240,  .000,  .000,  2.05, 2.70, 1),
    (3.28, .70, -.100,  -.390,  .000,  .000,  2.35, 3.05, 0),
    (2.40, .55,  .250,   .330,  -.010, -.008, 2.95, 3.55, 1),
    (1.68, .50,  .160,   .420,  -.012, -.015, 3.55, 4.05, 0),
]
IR_FILTER = (.95, .21)                  # z of its top, thickness: a flat glass plate (F35)
COVER = (7.35, .30)                     # sapphire cover (F34)


def sag(c, a4, r):
    x = 1 - c * c * r * r
    return (c * r * r / (1 + math.sqrt(max(1e-9, x)))) + a4 * r ** 4


def surfaces(shift=0.0):
    """Refracting surfaces top to bottom: (z(r) function, index after)."""
    out = []
    for zf, t, c1, c2, a1, a2, cl, ro, ni in ELEMENTS:
        n = N_PLASTIC[ni]
        out.append((lambda r, zf=zf, c1=c1, a1=a1: zf + shift - sag(c1, a1, r), n))
        out.append((lambda r, zb=zf - t, c2=c2, a2=a2: zb + shift - sag(c2, a2, r), 1.0))
    return out


def trace(y0, z0, dy, dz, shift=0.0):
    """A ray in the y-z plane from (y0, z0) going (dy, dz). Returns the points where it meets each surface, ending at z = 0."""
    L = math.hypot(dy, dz); dy, dz = dy / L, dz / L
    pts, n0 = [(y0, z0)], 1.0
    for f, n1 in surfaces(shift):
        lo, hi = 0.0, 40.0                                         # first crossing below the start point
        g = lambda t: (z0 + t * dz) - f(y0 + t * dy)
        if g(lo) < 0:
            return pts, False
        for _ in range(60):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if g(m) > 0 else (lo, m)
        t = (lo + hi) / 2; y0, z0 = y0 + t * dy, z0 + t * dz
        e = 1e-4; s = (f(y0 + e) - f(y0 - e)) / (2 * e)              # slope dz/dr of the surface
        nx, nz = -s, 1.0; k = math.hypot(nx, nz); nx, nz = nx / k, nz / k
        if dy * nx + dz * nz > 0: nx, nz = -nx, -nz
        ci = -(dy * nx + dz * nz); r = n0 / n1; st = 1 - r * r * (1 - ci * ci)
        if st < 0: return pts, False
        dy, dz = r * dy + (r * ci - math.sqrt(st)) * nx, r * dz + (r * ci - math.sqrt(st)) * nz
        pts.append((y0, z0)); n0 = n1
    t = -z0 / dz
    pts.append((y0 + t * dy, 0.0))
    return pts, True


def bundle(h, D=300.0, n=5, pupil=1.75, shift=0.0, ztop=9.0):
    """Rays from an object point at height h, D mm in front of the cover, filling the front lens's opening."""
    zo = COVER[0] + D
    rays = []
    for i in range(n):
        yp = -pupil + 2 * pupil * i / (n - 1)                       # aim at points across the front lens
        dy, dz = yp - h, ELEMENTS[0][0] - zo
        t = (ztop - zo) / dz
        rays.append(trace(h + t * dy, ztop, dy, dz, shift))
    return rays


def spot(h, D=300.0, shift=0.0):
    ys = [r[0][-1][0] for r in bundle(h, D, 9, shift=shift) if r[1]]
    return sum(ys) / len(ys), max(ys) - min(ys)


if __name__ == "__main__":
    for D in (300.0, 1e6):
        for h in (0.0, -.38 * D if D < 1e5 else 0):
            print(D, h, [round(v, 4) for v in spot(h, D)])
    for s in (-.3, -.2, -.1, 0, .1):
        print('shift', s, [round(v, 4) for v in spot(0, 300.0, s)], [round(v, 3) for v in spot(-110, 300.0, s)])
