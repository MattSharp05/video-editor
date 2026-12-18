"""Watch mix. Run: .venv/py311/bin/python projects/sci-watch-tick/film/sound/mix.py  (from the repo root)

Every effect is synthesized here (no library files). Every tick sits on a catch the escapement simulation gives for that
shot (same phases as scenes.py), so what is heard is what the picture does. Nothing here was listened to."""
import math
import os
import sys

P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path[:0] = [os.path.join(P, "../../lab/blender-science-run"), os.path.join(P, "film")]
from mixlib import Mix, noise, np, rumble, SR, env, filt   # noqa: E402
from motion import Esc, real, HZ   # noqa: E402

m = Mix(P)
c, w = m.cuts, m.w
end = {k: (list(c.values()) + [m.dur])[i + 1] for i, k in enumerate(c)}


def beats(e, t0, t1, slow=1.0):
    ts = np.arange(t0, t1, 1e-3)
    th = np.array([e.gear(x) for x in ts])
    v = np.gradient(th, ts)
    return [(ts[i] - t0) * slow for i in range(1, len(ts)) if v[i - 1] > 50 >= v[i]]


def tick(seed, f=3400, dur=.05, body=1.0):
    """A watch tick: a hard bright click with a short metal ring."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    click = filt(np.random.default_rng(seed).normal(0, 1, n), 1800, 9000) * np.exp(-t / .0016)
    ring = (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.51 * t)) * np.exp(-t / .010) * .35 * body
    x = (click / np.abs(click).max() + ring) * env(n, .0003, .01)
    return np.stack([x, x], 1) / np.abs(x).max() * .7


def tock(seed, f=520, dur=.6):
    """The same catch slowed down: a deep metal knock with a long ring."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    k = filt(np.random.default_rng(seed).normal(0, 1, n), 200, 2400) * np.exp(-t / .012)
    ring = (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / .08)) * np.exp(-t / .22)
    x = (k / np.abs(k).max() * .8 + ring) * env(n, .001, .2)
    return np.stack([x, x], 1) / np.abs(x).max() * .7


def note(f, dur=.5):
    """The push's sound: a soft round pluck; it climbs as the push gets further along."""
    t = np.arange(int(dur * SR)) / SR
    x = (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t) * np.exp(-9 * t)) * np.exp(-6 * t) * env(len(t), .008, .15)
    return np.stack([x, x], 1) * .5


def whirr(dur, f0, f1, seed=3):
    """Gears racing: a buzz that climbs, with grit."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (t / dur) ** 1.5
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * .25 + np.sin(ph * 2) * .3 + filt(np.random.default_rng(seed).normal(0, 1, n), 600, 5000) * .15
    x = filt(x, 80, 4000) * env(n, .15, .25)
    return np.stack([x, x], 1) / np.abs(x).max() * .6


ticks = lambda times, at0, g, f=3400, seed=0, what="tick": [m.sfx(at0 + x, (f"synth-tick-{f}", tick(seed + i % 3, f)), g, hi=None, what=what, bed=True)   # the watch's own running sound: a bed, not one-shot effects
                                                            for i, x in enumerate(times) if at0 + x < m.dur]
air = lambda at, d, s, g, lo=160, hi=1400, what="": m.sfx(at, (f"synth-air-{s}", noise(d, s, lo, hi, d * .3, d * .6)), g, hi=None, bed=True, what=what)

# true-speed shots: same phases as scenes.py
for sid, ph, g in (("s01", 0.0, -9), ("s02", .9, -13), ("s03", 1.7, -18), ("s04", 2.3, -20), ("s05", 3.1, -20), ("s16", 2.0, -19), ("s17", .6, -14)):
    d = end[sid] - c[sid]
    e = real(0, d + .5, phase=ph)
    ticks(beats(e, 0, d), c[sid], g, what=f"{sid} catch")

# hook and the dial lifting
air(c["s02"] + .05, 1.6, 41, -16, 140, 1200, "dial and plate lift away")
air(c["s03"] + .05, 1.3, 42, -19, 120, 900, "case back lifts")
# winding: one ratchet click per tooth (42 teeth, 3.4 turns of spring for k 0 -> 1)
k = lambda t: .30 + .58 * min(1, max(0, (t - .15) / 1.8)) ** 1.0
teeth = [i / (42 * 3.4) for i in range(1, int(.58 * 42 * 3.4))]
tt = np.linspace(.15, 1.95, 2000)
kk = np.array([.30 + .58 * (3 * u * u - 2 * u ** 3) for u in np.clip((tt - .15) / 1.8, 0, 1)])
cl = [float(np.interp(.30 + q, kk, tt)) for q in teeth]
for i, x in enumerate(cl[::2]):
    m.sfx(c["s04"] + x, (f"synth-click-{i % 3}", tick(20 + i % 3, 2600, .03, .4)), -21, hi=6000, what="ratchet click", bed=True)
m.sfx(w("unwind") - .1, ("synth-strain", whirr(.8, 60, 75, 5)), -24, hi=900, bed=True, what="the spring strains")
# the push along the train
for i, (word, nth) in enumerate((("spring", 2), ("turns", 1), ("gear", 1), ("after", 1), ("gear", 2))):
    m.sfx(w(word, nth) + .02, (f"synth-note-{i}", note(392 * 2 ** (i * 2 / 12))), -15, hi=2600, word=word, what="push reaches the next gear")
# runaway, then the catch
m.sfx(c["s06"], ("synth-whirr", whirr(end["s06"] - c["s06"] + 1.45, 90, 520)), -15, hi=4000, bed=True, what="gears race")
tc = w("catches", 1) + .1
m.sfx(tc, ("synth-catch", tock(30, 700, .9)), -9, hi=None, word="catches", what="the jewel catches a tooth: all stop")
# slow motion beat (WARP in scenes.py): bump, slip, kick, catch, then true speed
m.sfx(w("bumps"), ("synth-bump", tock(31, 260, .5)), -15, hi=1500, word="bumps", what="pin meets fork")
air(w("frees") - .1, 1.2, 43, -20, 300, 2500, "jewel slides off the tooth")
m.sfx(w("kicks") + .02, ("synth-kick", tock(32, 330, .7)), -13, hi=2000, word="kicks", what="tooth kicks the fork")
air(w("kick") + .3, 2.0, 44, -22, 200, 1200, "push runs into the wheel")
m.sfx(29.74, ("synth-catch2", tock(33, 560, 1.0)), -9, hi=None, word="catches", what="other jewel catches, slowed")
ticks([0, .2, .4], 32.66, -9, what="tick, true speed")
# slowed shots: ticks pitched down with the picture
for sid, slow, ph in (("s11", 5.0, .3), ("s12", 5.0, 1.1)):
    d = end[sid] - c[sid]
    e = real(0, d / slow + .5, phase=ph)
    for x in beats(e, 0, d / slow + .1, slow):
        m.sfx(c[sid] + x, (f"synth-slowtick-{sid}", tock(34, 900, .5)), -17 if sid == "s11" else -22, hi=None, what=f"{sid} catch, slowed")
d = end["s13"] - c["s13"]
A = lambda tau: 290 - 140 * min(1, max(0, tau * 3 / d)) ** 2 * (3 - 2 * min(1, max(0, tau * 3 / d)))
e13 = Esc(lambda tau: A(tau) * math.cos(2 * math.pi * HZ * tau + .4), -.2, d / 3 + .3)
for x in beats(e13, 0, d / 3 + .1, 3.0):
    m.sfx(c["s13"] + x, ("synth-beat", tock(35, 1100, .35)), -15, hi=None, what="steady beat")
# a minute in four seconds: one tick per step of the hand
from scenes_time import tau14   # noqa: E402
steps, last = [], 0
for f in range(int((end["s14"] - c["s14"]) * SR / 480)):
    t = f * 480 / SR
    n = math.floor(5 * min(60.0, tau14(t)) + 1e-6)
    if n != last:
        steps.append(t); last = n
dense = [s for i, s in enumerate(steps) if i < 6 or i % 3 == 0]
ticks(dense, c["s14"], -17, 3600, 50, "hand steps")
# a day spins by
m.sfx(c["s15"] + .3, ("synth-day", whirr(3.3, 140, 300, 9)), -23, hi=2500, bed=True, what="a day spins by")
m.sfx(c["s15"] + 3.65, ("synth-land", tock(36, 880, .6)), -17, hi=None, what="hands land, five seconds apart")
# the push again, the beat
for i, k_ in enumerate(range(5)):
    m.sfx(c["s16"] + w("spring", 3) - c["s16"] + .05 + .22 * i, (f"synth-note-{i}", note(392 * 2 ** (i * 2 / 12))), -18, hi=2600, bed=True, what="push runs along (a quick run, heard as one sweep)")
m.render()
