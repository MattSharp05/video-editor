"""Lock mix. Run from the repo root: .venv/py311/bin/python projects/sci-door-lock/film/sound/mix.py
Effects: CC0 set (sfx-29..61) and sounds synthesized here with fixed seeds. Times come from words.json and shots.json."""
import os
import sys

P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(P, "../../lab/blender-science-run"))
from mixlib import Mix, noise, np, pop, SR, env, filt   # noqa: E402

m = Mix(P)
c, w = m.cuts, m.w


def tick(seed, f=2300, dur=.05):
    """A small brass pin tick: a bright ping that dies in a few milliseconds."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.51 * t)) * np.exp(-t / .006)
    x += .4 * filt(np.random.default_rng(seed).normal(0, 1, n), 2500, 7000) * np.exp(-t / .002)
    x *= env(n, .0005, .01)
    return np.stack([x, x], 1) / np.abs(x).max() * .6


def boing(seed, f=180, dur=.35):
    """The spring: a pitch that wobbles and settles."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    fr = f * (1 + .25 * np.sin(2 * np.pi * 14 * t) * np.exp(-t / .1))
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / .09) * env(n, .002, .05)
    return np.stack([x, x], 1) * .6


def chime(f, dur=.5):
    t = np.arange(int(dur * SR)) / SR
    x = (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) * np.exp(-8 * t)) * np.exp(-6 * t) * env(len(t), .004, .12)
    return np.stack([x, x], 1) * .5


def buzz(dur=.3):
    """'Wrong': a low, short, flat buzz."""
    t = np.arange(int(dur * SR)) / SR
    x = np.sign(np.sin(2 * np.pi * 110 * t)) * .4 + np.sin(2 * np.pi * 116 * t) * .4
    x = filt(np.stack([x, x], 1), None, 1400) * env(len(t), .005, .1)[:, None]
    return x / np.abs(x).max() * .5


def run(parts):
    """Several small sounds as one cue: [(offset s, stereo array, dB)] -> one array (keeps one-shot density low)."""
    n = int((max(o for o, _, _ in parts) + max(len(x) for _, x, _ in parts) / SR + .05) * SR)
    y = np.zeros((n, 2))
    for o, x, g in parts:
        i = int(o * SR)
        y[i:i + len(x)] += x * 10 ** (g / 20)
    return y / max(1e-9, np.abs(y).max()) * .7


pin = lambda at, s, g=-20, f=2300, what="pin tick": m.sfx(at, (f"synth-tick-{s}", tick(s, f)), g, hi=8000, what=what)
air = lambda at, d, s, g=-22, lo=300, hi=3000, what="slide": m.sfx(at, (f"synth-air-{s}", noise(d, s, lo, hi, d * .3, d * .5)), g, hi=None, bed=True, what=what)
note = lambda at, f, g=-17, word=None, what="the line lights": m.sfx(at, (f"synth-chime-{f}", chime(f)), g, hi=5000, word=word, what=what)

# 1 hook: the key slides home
air(0.0, 1.7, 1, -21, 1500, 6000, "key slides into the keyhole")
m.sfx(1.68, "relay-click", -15, hi=6000, what="key home")
note(w("knows") + .02, 784, -19, "knows", "a bright ting on knows")
# 2 the slice
m.sfx(c["s03"] - .13, "whoosh-deep", -17, hi=4000, dur=1.6, what="light frame sweeps")
m.sfx(c["s03"] + 1.0, "blade-slice", -16, hi=7000, what="the cut")
# 3 the plug
m.sfx(w("gold") - .05, "pop-soft", -16, hi=5000, word="gold", what="plug glows")
m.sfx(c["s05"] - .13, "whoosh-fast", -19, hi=5000, what="plug slides out")
m.sfx(c["s06"] - .25, "relay-click", -18, hi=5000, what="plug back in")
# 4 pins fly in, springs settle
t6 = c["s06"] + .05                     # the pins that land after the cut (fly_in(-.6, .1, d=.35, blue_after=.2)): red 4-5, blue 2-5
parts = [(.1 * i, tick(10 + i, 2100 + 60 * i), 0) for i in range(2)] + [(.1 * i + .03, tick(20 + i, 1700 + 50 * i), 0) for i in range(4)]
m.sfx(t6, ("synth-pins-land", run(parts)), -18, hi=8000, what="the last pins land, red then blue")
m.sfx(w("red") - .2, ("synth-boing-1", boing(1)), -14, hi=3000, word="red", what="the spring pushes")
# 5 blocked
for k, d in enumerate((.5, 1.2)):
    m.sfx(c["s08"] + d, "relay-click", -16, hi=4000, what=f"plug jams {k + 1}")
m.sfx(w("block") - .05, "rubber-stamp", -18, hi=4000, word="block", what="the pins block the line")
# 6 the key rides in: a tick each time a pin drops off a bump
T = np.arange(0, c["s12"] - .3 - c["s10"] - .2, .23)
m.sfx(c["s10"] + .2, ("synth-pin-ride", run([(o, tick(40 + i, 1900 + 140 * (i % 5)), -2 * (i % 2)) for i, o in enumerate(T)])), -22, hi=8000, bed=True, what="pins ride the bumps (texture)")
air(c["s10"], c["s12"] - c["s10"], 2, -26, 2000, 7000, "key blade slides")
# 7 the line: one rising note per pin
m.sfx(w("push") - .1, ("synth-line-up", run([(.16 * i, chime(f), 0) for i, f in enumerate((523, 587, 659, 784, 880))])), -17, hi=5000, what="each gap meets the line, rising")
# 8 it turns
m.sfx(w("turns", 2) - .1, "padlock-open", -13, hi=6000, what="plug turns")
# 9 bar and bolt
m.sfx(c["s16"] + 1.2, "servo-arm", -24, hi=4000, dur=1.2, what="bar turns the arm")
m.sfx(c["s17"] + 1.1, "relay-click", -14, hi=4000, what="bolt back (turn ends T17+1.15)")
# 10-11 wrong keys
air(c["s18"], 1.9, 3, -22, 1500, 6000, "wrong key slides in")
m.sfx(c["s19"] + 1.35, "relay-click", -17, hi=5000, what="wrong key home")
m.sfx(w("stays") - .02, ("synth-buzz-1", buzz()), -19, hi=1500, word="stays", what="blue pin stuck")
m.sfx(w("pokes") - .02, ("synth-buzz-2", buzz()), -19, hi=1500, word="pokes", what="red pin pokes")
m.sfx(w("can't") - .22, "relay-click", -15, hi=4000, what="jam 1")
m.sfx(w("can't") + .48, "relay-click", -16, hi=4000, what="jam 2")
# 12 four sheets
m.sfx(c["s24"] + .15, ("synth-sheets", run([(.2 * i, pop(60 + i, 520 + 40 * i, .1), i) for i in range(4)])), -20, hi=5000, what="four sheets land")
# 13 the stranger's key
m.sfx(c["s25"] - .13, "whoosh-fast", -20, hi=5000, what="second key slides in")
m.sfx(c["s25"] + .85, "glass-ting", -21, hi=6000, dur=1.2, what="the bumps match")
m.sfx(c["s26"] + 1.0, "padlock-open", -15, hi=6000, what="the stranger's key turns it")
# 14 payoff: the key turns, the door swings open
t0 = w("feels") - .3
m.sfx(t0 + .35, "padlock-open", -12, hi=6000, what="key turns, bolt back")
m.sfx(t0 + .95, "ship-creak", -22, hi=3000, dur=1.8, what="door swings open")
m.render()
