"""How a wind-up watch keeps time: the shots. Units and colours: parts.py; the watch: world.py; ticking: motion.py.
Blender -b --factory-startup -P scenes.py -- --shot s05 [--frames ...]

Every fork and last-gear angle comes from escapement.run (contact), sampled in real seconds; slow motion is a
time warp of that one simulation (WARP), never hand-set keys. Gears above the last one follow it by their ratios."""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *       # noqa: F401,F403,E402
from parts import shared_value, HAIR_Z, HERE   # noqa: E402
from motion import Esc, real, ticking, AMP, HZ   # noqa: E402
import escapement as X    # noqa: E402

FRONT = (0, pi, 0)        # the watch turned over: dial up
FPS = 30
ROWS = {}
try:
    ROWS = {r["id"]: r for r in json.load(open(os.path.join(HERE, "shots.json")))["shots"]}
except FileNotFoundError:
    pass


def start(S):
    """Film time (s) at which this shot starts."""
    return ROWS[S.id]["start"] / FPS if S.id in ROWS else 0.0


def shot(name, samples=24):
    def deco(fn):
        def run(S):
            State.push = {}
            S.after_engine = [after]
            fn(S)
        B.SHOTS[name] = (run, "cycles", samples)
        return fn
    return deco


def after(s, engine):
    s.cycles.transparent_max_bounces = 32
    s.view_settings.look = "AgX - Medium High Contrast"


# ---------- helpers ----------
from scenes_time import pchip, tau14   # noqa: E402


def push(who, pt, fn, S):
    """The push as orange light over one part: fn(t) = radius of the glowing front from pt (world x, y). Call before the part is built."""
    g, sock = shared_value("push:" + who, -1.0)
    State.push[who] = ((pt[0], pt[1]), g)
    B.track(sock, "default_value", fn, S)


def front(t0, v=14.0):
    return lambda t: (t - t0) * v if t > t0 else -1.0


def flash(times, r=.6, life=.35):
    """A small glow (radius r) round the push point at each time: marks a touch without tinting the whole part."""
    ts = sorted(times)

    def f(t):
        past = [x for x in ts if x <= t]
        if not past or t - past[-1] > life:
            return -1.0
        return r * min(1.0, (t - past[-1]) / .06)
    return f


def pulses(times, v=10.0, life=.9):
    """A fresh front at every time in times (one per beat)."""
    ts = sorted(times)

    def f(t):
        past = [x for x in ts if x <= t]
        if not past or t - past[-1] > life:
            return -1.0
        return (t - past[-1]) * v
    return f


def capped(w, f, S, cap=38.0):
    """Turn every gear by f(t) (last-gear degrees) but never more than cap degrees a frame: past that, motion blur
    makes a disc anyway, and keys further apart would blur the wrong way."""
    for k, o in w.items():
        prev, acc, tab = None, 0.0, {}
        for fr in range(-1, S.n + 2):
            a = -f(fr / FPS) * RATIO[k]
            if prev is not None:
                acc += max(-cap, min(cap, a - prev))
            else:
                acc = a
            prev = a
            tab[fr] = acc
        B.track(o, "rotation_euler", lambda t, tab=tab: rad(tab[round(t * FPS)]), S, index=2)


# the one simulation the slow-motion shots share: coarse for the whole stretch, fine round the beat they slow down
_SIM = {}


def sim():
    if not _SIM:
        c = real(0, 1.2)
        f = Esc(ticking(), .04, .115, dt=1e-5, th0=c.gear(.04))
        _SIM["c"], _SIM["f"] = c, f
    return _SIM["c"], _SIM["f"]


def at(tau):
    """(beta, phi, th) at real time tau."""
    c, f = sim()
    e = f if .04 <= tau <= .115 else c
    return c.beta(tau), e.phi(tau), e.gear(tau)


# film time -> real time for s08-s10 (the beat from tau .0933: the pin meets the fork; .0967 the jewel slips off the tooth;
# .0967-.1056 the tooth pushes; .1058 the other jewel catches it; next catch at .3058, back at true speed)
# The tooth's last 2.5 degrees run into s10 and stop dead on "catches" (29.74 = tau .1056, where the gear stops):
# with the stop at .1059 the gear had already stopped at 29.1, so the catch showed no movement (round-2 viewer).
WARP = pchip([20.27, 21.84, 23.21, 25.23, 28.15, 29.74, 31.0, 32.66, 33.30],
             [.0433, .0935, .0967, .0990, .1030, .1056, .1062, .3058, .9458])


def warped(S):
    t0 = start(S)
    return (lambda t: at(WARP(t0 + t))[0], lambda t: at(WARP(t0 + t))[1], lambda t: at(WARP(t0 + t))[2])


def front_watch(S, sec=None, minute=None, hour=None, glass=True, strap_on=True):
    """The watch dial up (world = dial coordinates). Returns the root, the dial and the hands."""
    W = B.empty("Front")
    W.rotation_euler = FRONT
    case(W)
    if strap_on:
        strap(W)
    winding(W)
    D, H = dial(W, S, sec or (lambda t: 0.0), minute or (lambda t: 60.0), hour or (lambda t: 302.0), glass)
    return W, D, H


def bright_room():
    """Front shots: a warm yellow room, so the cream strap and orange hand stand out."""
    sky((1.0, .62, .26), (1.0, .90, .70), .62)
    room((1.0, .52, .16), color2=(1.0, .70, .26))


def caseback(S, lift):
    """Steel case back with a brushed face; lift(t) = (dz, dy, tilt degrees)."""
    C = B.empty("Back")
    lathe("BackR", [(0, 7.0), (15.9, 7.0), (16.4, 7.25), (16.4, 8.0), (15.6, 8.6), (11.0, 8.9), (0, 8.95)], M("steel"), 200, parent=C, closed=False)
    flat("BackF", [circle(11.4, 160)], 8.9, 9.0, M("brushed"), .02, 2, parent=C)
    for i in range(6):
        q = v2(15.0, 30 + 60 * i)
        o = B.prim("cube", "Notch", M("steel"), (q.x, q.y, 7.9))
        o.scale = (.8, .35, .35); o.rotation_euler = (0, 0, rad(30 + 60 * i)); o.parent = C
    B.track(C, "location", lambda t: lift(t)[0], S, index=2)
    B.track(C, "location", lambda t: lift(t)[1], S, index=1)
    B.track(C, "rotation_euler", lambda t: rad(lift(t)[2]), S, index=0)
    return C


# pallet middle, roller pin, and how the last gear sits when a jewel holds it
PM = E + v2(X.R * math.cos(rad(30)), LINE)
PIN = BAL + v2(X.RHO, LINE + 180)


def lock_th(ph):
    return X.settle(ph, -7.0 if ph > 0 else 5.0)


def beats(e, t0, t1, slow=1.0):
    """Shot times at which the last gear is caught (a tick), from the simulation."""
    out = []
    ts = np.arange(t0, t1, 1e-3)
    th = np.array([e.gear(x) for x in ts])
    v = np.gradient(th, ts)
    for i in range(1, len(ts)):
        if v[i - 1] > 50 and v[i] <= 50:
            out.append((ts[i] - t0) * slow)
    return out


# ---------- shots ----------
@shot("s01", 28)
def s01(S):
    """'This watch hand stops five times a second.' Low and close across the dial: the orange hand steps along its ring."""
    bright_room()
    e = real(0, S.dur + .5)
    front_watch(S, sec=lambda t: e.gear(t) / 10 + 214.0, minute=lambda t: 50.0, hour=lambda t: 304.0)
    light((0, -7, 2), 26, .9)
    c = Vector((0, -7.0, 1.8))
    cam(S, lambda t: (orbit(c, 19, 10, 26), c + Vector((0, .6, 0))), 58, 2.4,      # held still: the only motion is the hand's stops
        focus=lambda t: c)


@shot("s02", 28)
def s02(S):
    """'Those stops help the watch keep time.' The dial, hands and plate lift away; the camera falls to the violet gear jerking."""
    bright_room()
    e = real(0, S.dur + .5, phase=.9)
    W, D, H = front_watch(S, sec=lambda t: e.gear(t) / 10 + 220.0, minute=lambda t: 50.0, hour=lambda t: 304.0)
    w = Watch(S, e.gear, e.beta, e.phi, plate=False, winder=False)
    w.root.parent = W
    pg = B.empty("PlateGroup"); pg.parent = w.root
    make_plate(pg)
    up = lambda t, a: 46 * B.smooth(t, a, a + 1.05) ** 1.6
    B.track(D, "location", lambda t: -.5 * up(t, .12), S, index=2)       # W is turned over: -z here is up in the world
    B.track(D, "location", lambda t: 1.5 * up(t, .12), S, index=1)       # mostly up the frame, so it slides out rather than over the lens
    B.track(pg, "location", lambda t: -.5 * up(t, .14), S, index=2)
    B.track(pg, "location", lambda t: 1.4 * up(t, .14), S, index=1)
    light((0, -4, 1), 30, .95)
    b = Vector((-E.x, E.y, -2.2))                                      # the last gear, seen from the dial side
    light(b, 12, .45, fill=.6, rimk=.3)                                # fill the gears the lifting dial leaves in shadow
    a = Vector((0, -7.0, 1.8))
    k = lambda t: B.smooth(t, .25, S.dur - .1)
    cam(S, lambda t: (orbit(a.lerp(b, k(t)), 17 - 4 * k(t), 12 - 40 * k(t), 26 + 34 * k(t)), a.lerp(b, k(t))), 58, 2.6,
        focus=lambda t: a.lerp(b, k(t)))


@shot("s03", 28)
def s03(S):
    """'There is no battery.' From the back: the steel case back lifts away from a movement with no battery, only gears."""
    sky(); room()
    e = real(0, S.dur + .5, phase=1.7)
    Watch(S, e.gear, e.beta, e.phi)
    cs = B.empty("Case")
    case(cs)
    strap(cs)                                                          # lying face down: the strap curls up towards us
    q = lambda t: B.smooth(t, .1, 1.1)
    caseback(S, lambda t: (30 * q(t) ** 1.5, 16 * q(t) ** 2, -14 * q(t)))
    light((0, 0, 3), 36)
    c = Vector((.5, 0, 3))
    cam(S, lambda t: (orbit(c, 128 - 40 * B.smooth(t, 0, S.dur), 4 + 6 * B.smooth(t, 0, S.dur), 52), c), 70)


@shot("s04", 28)
def s04(S):
    """'You wind a long spring, and it tries to unwind.' The crown turns; the orange spring coils tight in its open drum."""
    sky(); room()
    t_w0, t_w1 = .15, 1.95
    k = lambda t: .30 + .58 * B.smooth(t, t_w0, t_w1)
    tu = S.cue("tries", default=2.0)
    push("barrel", BAR, front(tu - .1, 9.0), S)
    e = real(0, S.dur + .5, phase=2.3)
    w = Watch(S, e.gear, e.beta, e.phi, wind=.30, windfn=k)
    turns = 3.4
    arb = lambda t: -360 * turns * (k(t) - .30)                         # the arbor winds the spring's inner end
    spin(w.arb, arb, S)
    cwd, stem = w.winder
    spin(cwd, lambda t: -arb(t) * 42 / 28, S)
    spin(stem, lambda t: arb(t) * 42 / 12, S, axis=0)
    light((*BAR, 2), 24)
    c0 = Vector((-12.0, 3.6, 2.4)); c1 = Vector((BAR.x, BAR.y, 1.8))
    m = lambda t: B.smooth(t, .2, S.dur)
    cam(S, lambda t: (orbit(c0.lerp(c1, m(t)), 38 - 6 * m(t), -62 + 22 * m(t), 40 + 14 * m(t)), c0.lerp(c1, m(t))), 60, 3.5,
        focus=lambda t: c0.lerp(c1, m(t)))


def train_push(S, cues, v=13.0):
    """The orange push runs from the spring through the gears in order, one front per word in cues."""
    parts_ = [("barrel", BAR), ("centre", O), ("third", T), ("fourth", F), ("esc", E)]
    for (who, pt), t0 in zip(parts_, cues):
        push(who, pt, front(t0, v), S)


@shot("s05", 28)
def s05(S):
    """'The spring turns gear after gear,' The push runs as orange light from the spring along the train to the violet gear."""
    sky(); room()
    cu = [S.cue("spring") - .05, S.cue("turns") + .05, S.cue("gear") + .05, S.cue("after") + .05, S.cue("gear", 2) + .05]
    train_push(S, cu)
    e = real(0, S.dur + .5, phase=3.1)
    Watch(S, e.gear, e.beta, e.phi)
    light((0, 0, 2), 34)
    a = Vector((-1.5, 3.0, 2)); b = Vector((2.0, -4.5, 2))
    m = lambda t: B.smooth(t, 0, S.dur)
    cam(S, lambda t: (orbit(a.lerp(b, m(t)), 62, -18 + 14 * m(t), 52), a.lerp(b, m(t))), 70, 5, focus=lambda t: a.lerp(b, m(t)))


@shot("s06", 24)
def s06(S):
    """'so fast it would run down in moments.' With nothing to stop it, the spring flings open and the gears blur."""
    sky(); room()
    for who, pt in (("barrel", BAR), ("centre", O), ("third", T), ("fourth", F), ("esc", E)):
        push(who, pt, lambda t: 40.0, S)
    turns = 3.4
    k = lambda t: .86 - .74 * B.smooth(t, .05, S.dur - .15) ** 1.3
    drum = lambda t: 360 * turns * (.86 - k(t))                          # clockwise degrees the drum has turned
    w = Watch(S, None, None, None, wind=.86, windfn=k, bal=False, fk=False, cock=False)
    capped(w.w, lambda t: drum(t) * 4800, S, cap=14.0)
    light((0, 0, 2), 34)
    c = Vector((0, 0, 2))
    cam(S, lambda t: (orbit(c, 70 - 8 * B.smooth(t, 0, S.dur), 30 - 10 * B.smooth(t, 0, S.dur), 46), c), 66, 5)


@shot("s07", 28)
def s07(S):
    """'So a tiny fork catches a tooth, and every gear stops.' The fork drops in, a red jewel catches a tooth, and the
    whole train stands still, glowing with the push it holds back."""
    sky(); room()
    tc = S.cue("catches", default=1.3) + .1
    for who, pt in (("barrel", BAR), ("centre", O), ("third", T), ("fourth", F), ("esc", E)):
        push(who, pt, lambda t: 40.0, S)
    push("fork", PM, front(tc, 6.0), S)
    ph = X.BANK
    thl = lock_th(ph)
    spd = 900.0                                                       # last-gear degrees a second before the catch
    th = lambda t: thl - spd * (tc - t) if t < tc else thl
    w = Watch(S, th, None, lambda t: ph, wind=.8, bal=False, cock=False, bridges=False)
    capped({k: v for k, v in w.w.items() if k != "esc"}, lambda t: th(t) * 60, S, cap=14.0)   # the train above races faster than its ratio: blur
    z0 = w.fork.location.z
    B.track(w.fork, "location", lambda t: z0 + 7.0 * (1 - B.smooth(t, tc - 1.0, tc)) ** 2, S, index=2)
    light((0, 0, 2), 30)
    a, b = Vector((*PM, 2.3)), Vector((0.5, -1, 2))
    m = lambda t: B.smooth(t, tc + .5, S.dur - .2)
    cam(S, lambda t: (orbit(a.lerp(b, m(t)), 14 + 58 * m(t), -40 + 18 * m(t), 38 + 14 * m(t)), a.lerp(b, m(t))), 62, 3.5,
        focus=lambda t: a.lerp(b, m(t)))


@shot("s08", 32)
def s08(S):
    """'Then a swinging wheel bumps the fork and frees the gears.' Slow motion: the red pin under the blue wheel meets the
    fork, the fork turns, and the jewel slides off the tooth."""
    sky(); room()
    beta, phi, th = warped(S)
    Watch(S, th, beta, phi, cock=False, bridges=False, hide=("CentreW", "CentreH"))
    light((*P, 3), 16)
    c0 = Vector((*(E.lerp(BAL, .55)), 3.0)); c1 = Vector((*PM, 2.4))
    m = lambda t: B.smooth(t, S.cue("fork", default=2.2) - .2, S.dur)
    cam(S, lambda t: (orbit(c0.lerp(c1, m(t)), 25 - 11 * m(t), -38 - 18 * m(t), 52 - 22 * m(t)), c0.lerp(c1, m(t))), 62, 4.0,
        focus=lambda t: c0.lerp(c1, m(t)))


@shot("s09", 32)
def s09(S):
    """'That tooth kicks the fork, and the kick keeps the wheel swinging.' The freed tooth pushes the jewel; the push runs
    as orange light up the fork and into the blue wheel."""
    sky(); room()
    beta, phi, th = warped(S)
    tk = S.cue("kicks", default=.8)
    push("esc", E, lambda t: 40.0, S)
    push("fork", PM, front(tk, 4.5), S)
    push("bal", PIN, front(tk + 1.0, 4.0), S)
    Watch(S, th, beta, phi, cock=False, bridges=False, hide=("CentreW", "CentreH"))
    light((*P, 3), 18)
    a = Vector((*PM, 2.4)); b = Vector((*(P + v2(1.8, LINE)), 3.2))
    m = lambda t: B.smooth(t, tk + .4, S.dur)
    cam(S, lambda t: (orbit(a.lerp(b, m(t)), 9 + 15 * m(t), -70 + 10 * m(t), 34 + 16 * m(t)), a.lerp(b, m(t))), 62, 3.2,
        focus=lambda t: a.lerp(b, m(t)))


@shot("s10", 32)
def s10(S):
    """'The fork catches the gear again, and you hear a tick.' The other jewel catches the next tooth; then back to true speed."""
    sky(); room()
    beta, phi, th = warped(S)
    t0 = start(S)
    tc = 29.74 - t0
    cp = loc2world(X.ENTRY[0])                                          # where the tooth meets the jewel
    push("esc", cp, flash([tc], .7, .45), S)
    push("fork", cp, flash([tc], .9, .45), S)
    Watch(S, th, beta, phi, cock=False, bridges=False, hide=("CentreW", "CentreH"))
    light((*P, 3), 18)
    a = Vector((*PM, 2.4)); b = Vector((*(E.lerp(P, .5)), 2.6))
    m = lambda t: B.smooth(t, 2.0, S.dur)
    cam(S, lambda t: (orbit(a.lerp(b, m(t)), 8 + 10 * m(t), -88 + 20 * m(t), 40 + 10 * m(t)), a.lerp(b, m(t))), 62, 3.0,
        focus=lambda t: a.lerp(b, m(t)))


@shot("s11", 28)
def s11(S):
    """'Each swing lets the gears move one small step.' A fifth of true speed: each swing, the violet gear jumps one step."""
    sky(); room()
    slow = 5.0
    e = real(0, S.dur / slow + .5, phase=.3)
    tick = beats(e, 0, S.dur / slow + .1, slow)
    push("fork", PM, flash(tick, 1.4, .3), S)
    Watch(S, lambda t: e.gear(t / slow), lambda t: e.beta(t / slow), lambda t: e.phi(t / slow), cock=False, bridges=False)
    light((*P, 3), 26)
    c = Vector((*(E.lerp(BAL, .45)), 2.6))
    cam(S, lambda t: (orbit(c, 30 - 4 * B.smooth(t, 0, S.dur), -50 + 8 * B.smooth(t, 0, S.dur), 50), c), 62, 4.5)


@shot("s12", 32)
def s12(S):
    """'A hair-thin spring pulls the wheel back,' Over the blue wheel: the hair-thin spring opens and closes with every swing."""
    sky(); room()
    slow = 5.0
    e = real(0, S.dur / slow + .5, phase=1.1)
    Watch(S, lambda t: e.gear(t / slow), lambda t: e.beta(t / slow), lambda t: e.phi(t / slow), cock=False)
    light((*BAL, 5), 16)
    c = Vector((*BAL, HAIR_Z))
    cam(S, lambda t: (orbit(c, 21 - 4 * B.smooth(t, 0, S.dur), 30 + 25 * B.smooth(t, 0, S.dur), 58), c), 60, 3.5)


@shot("s13", 28)
def s13(S):
    """'so the swings keep a steady beat.' Big swings shrink to small ones, yet the ticks stay evenly spaced (orange pulses)."""
    sky(); room()
    slow = 3.0
    A = lambda tau: 290 - 140 * B.smooth(tau * slow, 0, S.dur)
    bfn = lambda tau: A(tau) * math.cos(2 * math.pi * HZ * tau + .4)
    e = Esc(bfn, -.2, S.dur / slow + .3, key=("s13",))
    tick = beats(e, 0, S.dur / slow + .1, slow)
    push("fork", PM, flash(tick, 1.4, .3), S)
    Watch(S, lambda t: e.gear(t / slow), lambda t: bfn(t / slow), lambda t: e.phi(t / slow), cock=False)
    light((*P, 3), 26)
    c = Vector((*(E.lerp(BAL, .6)), 3.0))
    cam(S, lambda t: (orbit(c, 36, -20, 66), c), 62, 5)


@shot("s14", 28)
def s14(S):
    """'Three hundred ticks move the orange hand around in one minute.' Dial up: the orange hand steps, then a minute
    runs by in four seconds and the hand comes round once."""
    bright_room()
    tau = tau14
    sec = lambda t: 1.2 * math.floor(5 * min(60.0, tau(t)) + 1e-6)
    front_watch(S, sec=sec, minute=lambda t: 52.0 + 6 * min(60.0, tau(t)) / 60, hour=lambda t: 304.0)
    light((0, -4, 2), 34, .9)
    a = Vector((0, -7.0, 1.8)); b = Vector((0, -2.5, 1.8))
    m = lambda t: B.smooth(t, .3, S.dur)
    cam(S, lambda t: (orbit(a.lerp(b, m(t)), 19 + 24 * m(t), 0, 62 - 6 * m(t)), a.lerp(b, m(t))), 58, 4.0, focus=lambda t: a.lerp(b, m(t)))


@shot("s15", 28)
def s15(S):
    """'Even a good watch can gain or lose several seconds a day.' A whole day spins by; at the end the orange hand stands
    five seconds past a pale ghost hand that kept perfect time."""
    bright_room()
    day = lambda t: 24 * 3600 * B.smooth(t, .3, 3.6) ** 1.2              # seconds of the day gone by
    gain = lambda t: 5.0 * B.smooth(t, .3, 3.6)
    turnsv = lambda t: 360 * 12 * B.smooth(t, .3, 3.6)                   # the seconds hands: 12 quick turns stand for the day (blurred)
    W, D, H = front_watch(S, sec=lambda t: turnsv(t) + 6 * gain(t),
                          minute=lambda t: 52.0 + day(t) / 10.0, hour=lambda t: 304.0 + day(t) / 120.0)
    gm = B.mat("Ghost", (1, 1, 1), .3, emit=(1, 1, 1), emit_strength=.6, alpha=.45)
    g = B.empty("Ghost", (0, -7.0, 0)); g.parent = D
    flat("GhostA", [[(-.10, -1.3), (.10, -1.3), (.085, 3.7), (-.085, 3.7)]], 1.60, 1.70, gm, .03, 2, parent=g)
    B.track(g, "rotation_euler", lambda t: -rad(turnsv(t)), S, index=2)
    light((0, -4, 2), 34, .9)
    c0, c1 = Vector((0, -4.5, 1.8)), Vector((0, -7, 1.8))
    k = lambda t: B.smooth(t, 3.2, S.dur)
    cam(S, lambda t: (orbit(c0.lerp(c1, k(t)), 44 - 22 * k(t), 6, 64), c0.lerp(c1, k(t))), 58, 4.0)


@shot("s16", 28)
def s16(S):
    """'So the spring pushes, and the wheel sets the beat.' The whole movement: the push runs from spring to gear, and the
    blue wheel pulses with every beat."""
    sky(); room()
    cs = S.cue("spring", default=.5)
    train_push(S, [cs + .05 + .22 * i for i in range(5)], 15.0)
    e = real(0, S.dur + .5, phase=2.0)
    tw = S.cue("wheel", default=2.4)
    tick = [x for x in beats(e, 0, S.dur + .1) if x >= tw - .1]
    push("bal", BAL, pulses(tick, 10.0, .45), S)
    push("fork", PM, pulses(tick, 8.0, .45), S)
    Watch(S, e.gear, e.beta, e.phi)
    light((0, 0, 3), 38)
    c = Vector((1.0, -.5, 2.5))
    cam(S, lambda t: (orbit(c, 62 + 14 * B.smooth(t, 0, S.dur), 30 - 16 * B.smooth(t, 0, S.dur), 56), c), 66)


@shot("s17", 28)
def s17(S):
    """'A watch keeps time because its gears keep stopping.' Back on the dial: from the stepping hand out to the whole
    watch, which settles and keeps ticking."""
    bright_room()
    e = real(0, S.dur + .5, phase=.6)
    front_watch(S, sec=lambda t: e.gear(t) / 10 + 300.0, minute=lambda t: 54.0, hour=lambda t: 304.5)
    light((0, -2, 2), 40, .9)
    a = Vector((0, -7.0, 1.8)); b = Vector((1.5, 1.0, 1.5))
    m = lambda t: B.smooth(t, .2, S.dur - 1.3)
    d = lambda t: t / S.dur   # a slow, even drift under the pull-back, so the last second is never a frozen frame
    cam(S, lambda t: (orbit(a.lerp(b, m(t)), 20 + 100 * m(t) + 6 * d(t), 2 + 4 * m(t) + 8 * d(t), 32 + 26 * m(t)), a.lerp(b, m(t))), 60, 4.0,
        focus=lambda t: a.lerp(b, m(t)))


# ---------- tests ----------
@shot("t_esc", 32)
def t_esc(S):
    """Escapement at true speed, close."""
    sky(); room()
    e = real(0, S.dur)
    Watch(S, e.gear, e.beta, e.phi, cock=False)
    light((*P, 2.4), 16)
    c = (P.x - .4, P.y - .5, 2.4)
    cam(S, lambda t: (orbit(c, 13, LINE - 90 - 28, 36), c), 62, 4, focus=lambda t: c)


B.main(os.path.dirname(os.path.abspath(__file__)))
