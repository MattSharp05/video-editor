"""The lever escapement as real 2D geometry: what the last gear may do is worked out from contact, never keyed by hand.

Units mm, seen from the back of the watch (the gear turns clockwise). Local frame: escape wheel centre at (0, 0),
pallet arbor at (0, C), balance centre at (0, C + D). Angles in degrees; CCW positive. Wheel angle th: CLOCKWISE positive.
phi > 0: the entry (left) jewel is down in the teeth.  beta: balance angle (0 = roller jewel in the middle of the fork).
No bpy here, so it can be tested on its own:  python3 escapement.py
"""
import math

import numpy as np

R = 2.6                                  # radius of the teeth's front tips
N = 15
C = R / math.cos(math.radians(30))
RHO, D = .85, .85 * 5.74                 # roller jewel radius, pallet arbor to balance staff
LOCK = 3.0                               # fork angle where a jewel's corner reaches the tip circle
BANK = 5.0                               # fork angle at the stops
BETA_E = 25.0                            # the fork is moved only while |beta| is under this
rad = math.radians


def rot(p, a):
    c, s = math.cos(rad(a)), math.sin(rad(a))
    return np.array([p[0] * c - p[1] * s, p[0] * s + p[1] * c])


def about(p, q, a):
    return rot(np.asarray(p, float) - q, a) + q


P = np.array([0.0, C])
pol = lambda r, a: np.array([r * math.sin(rad(a)), r * math.cos(rad(a))])     # a: clockwise from straight up

# one tooth pointing straight up (front tip at angle 0), as two convex pieces; the wheel turns clockwise
HEEL = 1.0235
TOOTH = [np.array([pol(R, 0), pol(R * .935, -1.9), pol(R * .955, -6.6), pol(R * HEEL, -4.7)]),                       # club
         np.array([pol(R * .945, -1.9), pol(R * .74, -7.8), pol(R * .74, -11.8), pol(R * .965, -6.0)])]             # leaning stem


def jewel(side):
    """Corners of a pallet jewel in the fork's own frame (phi = 0): front corner, let-off corner, back, front back."""
    s = 1 if side == "entry" else -1
    at = -30 * s
    w = 6.0
    a, pa = pol(R, at), LOCK * s                             # front corner, on the tip circle when phi = LOCK * s
    b, pb = pol(R, at + w), (LOCK - 5.0) * s                 # let-off corner, on it when the fork has moved 5 degrees
    a, b = about(a, P, -pa), about(b, P, -pb)
    f = about(a + pol(1, at + 12), P, 0) - a                 # the jewel's length leans 12 degrees: the tooth pulls it in ("draw")
    f = rot(f, -pa)
    L = .95
    return np.array([a, b, b + f * (L - float(np.dot(b - a, f))), a + f * L])


ENTRY, EXIT = jewel("entry"), jewel("exit")


def placed(poly, phi):
    return np.array([about(p, P, phi) for p in poly])


def depth(a, b):
    """Penetration depth of two convex polygons (negative: the gap along the best separating axis)."""
    best = 1e9
    for q in (a, b):
        for i in range(len(q)):
            e = q[(i + 1) % len(q)] - q[i]
            n = np.array([-e[1], e[0]]) / math.hypot(*e)
            pa, pb = a @ n, b @ n
            best = min(best, min(pa.max() - pb.min(), pb.max() - pa.min()))
    return best


def hit(phi, th):
    """Deepest overlap of any tooth with either jewel."""
    j = [placed(ENTRY, phi), placed(EXIT, phi)]
    worst = -1e9
    for k in range(N):
        a = (th + k * 24 + 180) % 360 - 180
        if abs(abs(a) - 33) < 16:
            for piece in TOOTH:
                t = np.array([rot(p, -a) for p in piece])
                worst = max(worst, depth(t, j[0] if a < 0 else j[1]))
    return worst


def fork(beta):
    b = beta                             # no wrap: real swings pass 180 degrees (amplitude 250), never a full turn
    if abs(b) >= BETA_E:
        return -math.copysign(BANK, b)
    return -math.degrees(math.atan2(RHO * math.sin(rad(b)), D - RHO * math.cos(rad(b))))


def run(beta, ts, th0=None, vmax=3000.0, eps=2e-4):
    """Wheel angle over times ts. beta(t) -> balance angle. vmax: fastest the free gear may turn (deg per second of film)."""
    ph = fork(beta(ts[0]))
    if th0 is None:                      # rest against whichever jewel is down
        th0 = settle(ph, -7.0 if ph > 0 else 5.0)
    th, out = th0, []
    last = ts[0]
    for t in ts:
        ph = fork(beta(t))
        room = vmax * max(0, t - last)
        last = t
        if hit(ph, th) > eps:            # a jewel sliding off its tooth turns the gear back a hair (real: "recoil")
            for _ in range(400):
                th -= .01
                if hit(ph, th) <= eps:
                    break
        else:
            step = .05
            while room > 0:
                d = min(step, room)
                if hit(ph, th + d) > eps:
                    if step < .002:
                        break
                    step /= 4
                    continue
                th += d
                room -= d
        out.append((ph, th))
    return out


def settle(ph, th):
    while hit(ph, th) > 2e-4:
        th -= .05
    while hit(ph, th + .01) <= 2e-4:
        th += .01
    return th


if __name__ == "__main__":
    ts = np.linspace(0, 2, 1201)
    b = lambda t: 60 * math.cos(math.pi * t)          # slow: two beats
    r = run(b, ts)
    prev = None
    for t, (ph, th) in list(zip(ts, r))[::20]:
        print(f"t {t:.2f} beta {b(t):6.1f} fork {ph:5.2f} gear {th:7.2f} overlap {hit(ph, th):.4f}")
    print("gear per swing pair", r[-1][1] - r[0][1], "max overlap", max(hit(*x) for x in r[::7]))
