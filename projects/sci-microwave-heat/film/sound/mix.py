"""Microwave mix. Run: .venv/py311/bin/python projects/sci-microwave-heat/film/sound/mix.py  (from the repo root)

Effects: synthesized here (fixed seeds) or the CC0 set (sfx-29..61). Music: Floating Cities, Kevin MacLeod, CC BY 4.0.
Levels were set by measurement, not by listening.
"""
import os
import random
import sys

P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(P, "../../lab/blender-science-run"))
from mixlib import Mix, noise, np, pop, rumble, SR, env, filt   # noqa: E402

m = Mix(P)
c, w = m.cuts, m.w


def hum(dur, seed, f=120, a=.6, r=.6):
    """An oven running: mains hum with a few harmonics and a soft fan."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.4 for k in (1, 2, 3, 4))
    fan = filt(np.random.default_rng(seed).normal(0, 1, n), 200, 1600)
    x = x / np.abs(x).max() * .5 + fan / np.abs(fan).max() * .35
    x = np.stack([x, x], 1) * env(n, a, r)[:, None]
    return x / np.abs(x).max() * .5


def whirr(dur, seed, f0=260, f1=420, rate=6.0):
    """Electrons racing round: a spinning tone, pitch rising as it starts."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (1 - np.exp(-t / .5))
    ph = np.cumsum(f) / SR
    x = (np.sin(2 * np.pi * ph) + .35 * np.sin(4 * np.pi * ph)) * (.65 + .35 * np.sin(2 * np.pi * rate * t))
    x += .2 * filt(np.random.default_rng(seed).normal(0, 1, n), 1500, 5000)
    x = np.stack([x, x * .9], 1) * env(n, .15, .4)[:, None]
    return x / np.abs(x).max() * .5


def swish(dur, seed, up=True):
    """The push swinging: a short filtered sweep, up or down."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.random.default_rng(seed).normal(0, 1, n)
    lo, hi = (400, 2600) if up else (2600, 400)
    k = t / dur
    fc = lo * (hi / lo) ** k
    y = np.zeros(n)
    st = 512
    for i in range(0, n, st):          # a moving band, block by block
        f = fc[min(n - 1, i + st // 2)]
        y[i:i + st] = filt(x[i:i + st * 2], f * .6, f * 1.6)[:len(y[i:i + st])]
    y *= np.sin(np.pi * k) ** 1.5
    return np.stack([y, y], 1) / np.abs(y).max() * .5


def beep(dur=.16, f=1850):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) * env(n, .004, .03)
    return np.stack([x, x], 1) * .45


def tone(dur, f, seed):
    """A soft glassy ping (a wave meeting metal)."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t / .25) * env(n, .002, .05)
    return np.stack([x, x], 1) * .45


# the oven running: under every oven shot
for a, b, s in (("s01", "s13", 1), ("s20", "s22", 2)):
    d = c[b] - c[a]
    m.sfx(c[a], (f"synth-hum-{s}", hum(d, s)), -30 if s == 1 else -32, hi=None, bed=True, what="oven runs")
# hook: the soup stirs; it steams on 'shaking'
m.sfx(.3, "bubbles-burst", -29, hi=1800, dur=2.0, bed=True, what="soup simmers")
m.sfx(w("shaking") - .1, ("synth-steam-1", noise(1.8, 3, 900, 3800, .1, 1.0)), -24, hi=None, word="shaking", what="steam lifts")
# the slice opens the oven
m.sfx(c["s03"] + .1, "whoosh-deep", -18, hi=2500, dur=1.6, what="cut sweeps through")
m.sfx(w("tube") - .02, "relay-click", -18, hi=3000, word="tube", what="tube appears")
# electrons start, whirl, pass the gaps
d = c["s08"] - (w("tiny") - .2)
m.sfx(w("tiny") - .2, ("synth-whirr", whirr(d, 7)), -23, hi=5000, word="tiny", bed=True, what="electrons whirl")
r = random.Random(3)
for k in range(5):
    m.sfx(w("gaps") + k * .19, (f"synth-ping-{k}", tone(.35, 1500 + 90 * k, k)), -27 + r.uniform(-1, 1), hi=None, word="gaps" if k == 0 else None, what="gap glows")
m.sfx(w("making") - .05, "whoosh-fast", -19, hi=3500, word="making", what="waves leave")
# bounce off the walls
for k, (word, nth) in enumerate((("bounce", 1), ("walls", 1))):
    m.sfx(w(word, nth), (f"synth-ting-{k}", tone(.5, 1180 + 140 * k, 10 + k)), -20, hi=None, word=word, what="wave meets metal")
# the door's sheet
m.sfx(w("holes") - .03, "glass-ting", -22, hi=5000, word="holes", what="tiny holes")
hit = c["s10"] + 1.12 + .35
m.sfx(hit, ("synth-thud-1", pop(21, 140, .22)), -12, hi=1200, what="wave meets the sheet")
m.sfx(hit + .02, ("synth-ting-2", tone(.6, 980, 12)), -20, hi=None, what="and turns back")
m.sfx(w("inside") - .05, "padlock-close", -21, hi=2500, word="inside", what="kept inside")
# into the soup
m.sfx(c["s12"] + 1.2, "underwater-deep", -20, hi=1500, dur=1.5, what="dive into the soup")
m.sfx(c["s13"], ("synth-soup", noise(c["s20"] - c["s13"], 31, 150, 900, .4, .6)), -33, hi=None, bed=True, what="inside the soup")
# the push swings: one swish per swing
T = w("other") - w("one", 1)
for k, at in enumerate((w("one", 1), w("other"))):
    m.sfx(at - .1, (f"synth-swish-{k}", swish(.5, 40 + k, k == 0)), -16, hi=None, word=("one", "other")[k], what="push swings")
t = c["s14"] - .85 + .95
k = 0
while t < c["s15"] - .1:
    m.put(t - .08, swish(.3, 50 + k, k % 2 == 0), -21 - 2 * (k > 2))
    t += .95
    k += 1
m.cues.append({"t": round(c["s14"] + .1, 3), "src": f"synth-swish x{k}", "gain": -21, "note": "push keeps swinging", "bed": True})
m.sfx(w("plus") - .02, ("synth-plink-1", tone(.3, 1600, 60)), -25, hi=None, word="plus", what="plus end lights")
m.sfx(w("minus") - .02, ("synth-plink-2", tone(.3, 700, 61)), -23, hi=None, word="minus", what="minus end lights")
for k, word in enumerate(("tugs", "opposite")):
    m.sfx(w(word) - .05, (f"synth-swish-t{k}", swish(.5, 70 + k, k == 0)), -17, hi=None, word=word, what="tug")
t, k = c["s17"] + .05, 0
while t < c["s18"]:
    m.put(t, swish(.35, 80 + k, k % 2 == 0), -21)
    t += .95
    k += 1
m.cues.append({"t": round(c["s17"] + .05, 3), "src": f"synth-swish x{k}", "gain": -21, "note": "bits twist back and forth", "bed": True})
# bumps, then heat
r = random.Random(9)
for k in range(10):
    at = w("bump") - .05 + r.uniform(0, 1.3)
    m.put(at, pop(90 + k, r.uniform(380, 620), .08), r.uniform(-26, -20), r.uniform(-.5, .5))
m.cues.append({"t": round(w("bump") - .05, 3), "src": "synth-knock x10", "gain": -23, "note": "bits bump", "word": "bump"})
for k in range(16):
    at = c["s19"] + r.uniform(0, c["s20"] - c["s19"])
    m.put(at, pop(110 + k, r.uniform(420, 700), .07), r.uniform(-28, -22), r.uniform(-.6, .6))
m.cues.append({"t": round(c["s19"], 3), "src": "synth-knock x16", "gain": -25, "note": "bits jostle", "bed": True})
m.sfx(w("heat") - .45, ("synth-warm", rumble(1.6, 12, 82, .45, .9)), -15, hi=None, word="heat", what="heat swells")
m.sfx(w("heat") - .1, ("synth-sizzle", noise(1.5, 13, 1800, 6000, .2, .9)), -27, hi=None, word="heat", what="sizzle")
# one inch; heat creeps in
m.sfx(w("inch") - .05, "relay-click", -20, hi=3000, word="inch", what="ruler snaps")
m.sfx(w("middle") - .2, ("synth-creep", rumble(2.8, 14, 70, 1.0, 1.0)), -22, hi=None, word="middle", bed=True, what="heat creeps in")
# done: the beep, the door, the steam
for k in range(3):
    m.sfx(c["s22"] - .62 + k * .2, (f"synth-beep-{k}", beep()), -24, hi=None, what="oven beeps")
op = w("shaking", 3) - .2
m.sfx(op, "padlock-open", -18, hi=3000, word="shaking", what="door latch")
m.sfx(op + .1, "ship-creak", -27, hi=1800, dur=.8, what="door swings")
m.sfx(op + .25, ("synth-steam-2", noise(m.dur - op - .25, 5, 900, 3800, .2, .8)), -22, hi=None, what="steam rolls out")
FX_UP = 4.0          # the whole effects bus, dB (measured -36 LUFS before; the popcorn film's sat at -29)
m.fx *= 10 ** (FX_UP / 20)
m.cues.append({"t": 0.0, "src": "bus", "gain": FX_UP, "note": "every effect above raised by this much", "bed": True})
m.render()
