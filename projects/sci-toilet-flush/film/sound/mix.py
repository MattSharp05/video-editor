"""Toilet flush mix. Run: .venv/py311/bin/python projects/sci-toilet-flush/film/sound/mix.py  (from the repo root)

Effects: synthesized here (fixed seeds) or the CC0 set (sfx-29..61). Music: Floating Cities, Kevin MacLeod, CC BY 4.0.
Levels were set by measurement, not by listening. Timings follow scenes.py (each shot's word cue and flush clock).
"""
import os
import random
import sys

P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(P, "../../lab/blender-science-run"))
from mixlib import Mix, noise, np, pop, rumble, SR, env, filt   # noqa: E402

m = Mix(P)
c, w = m.cuts, m.w


def rush(dur, seed, lo=250, hi=3200, a=.25, r=.6, wob=3.0):
    """Running water: band noise with a slow churn."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    x = filt(rng.normal(0, 1, (n, 2)), lo, hi)
    churn = .75 + .25 * np.sin(2 * np.pi * wob * t + rng.uniform(0, 6)) * np.sin(2 * np.pi * .7 * wob * t)
    x *= (churn * env(n, a, r))[:, None]
    return x / np.abs(x).max() * .5


def trickle(dur, seed, rate=18):
    """A thin stream: many tiny bright drips over a soft hiss."""
    n = int(dur * SR)
    rng = np.random.default_rng(seed)
    x = filt(rng.normal(0, 1, (n, 2)), 1500, 6500) * .25
    for k in range(int(dur * rate)):
        i = int(rng.uniform(0, n - 4000))
        f = rng.uniform(900, 2200)
        tt = np.arange(3000) / SR
        x[i:i + 3000] += (np.sin(2 * np.pi * f * (1 + 2.5 * tt) * tt) * np.exp(-tt / .012))[:, None] * rng.uniform(.3, .8)
    x *= env(n, .1, .3)[:, None]
    return x / np.abs(x).max() * .5


def blub(seed, f=160, dur=.22):
    """One gurgle: a low bubble whose pitch rises as it pops."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    ff = f * (1 + 2.2 * (t / dur) ** 1.5)
    x = np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t / (dur * .45)) * env(n, .005, .04)
    x = x + .15 * filt(rng.normal(0, 1, n), 200, 1500) * np.exp(-t / .05)
    return np.stack([x, x], 1) / np.abs(x).max() * .5


def gurgle(dur, seed, n_blubs=9):
    out = np.zeros((int(dur * SR) + SR, 2))
    r = random.Random(seed)
    for k in range(n_blubs):
        at = int(r.uniform(0, dur) * SR)
        b = blub(seed * 10 + k, r.uniform(110, 220), r.uniform(.14, .28))
        out[at:at + len(b)] += b * r.uniform(.5, 1.0)
    return out / np.abs(out).max() * .5


def slide(dur, f0, f1):
    """A soft falling or rising tone (the float riding the water)."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .05, .2)
    return np.stack([x, x], 1) * .4


r = random.Random(5)
# the bathroom: a faint room tone under everything
m.sfx(0.0, ("synth-room", noise(m.dur, 1, 120, 900, .5, 1.0)), -40, hi=None, bed=True, what="quiet bathroom")
# hook: the cup trickles in; then the bucket lands, the bowl swirls and gurgles empty
m.sfx(.25, ("synth-trickle-1", trickle(2.6, 2)), -27, hi=None, bed=True, what="cup pours")
land = w("dump") + .35
m.sfx(land, "water-plunge", -15, hi=5000, what="bucket water lands (on the picture: the stream reaches the bowl)")
m.sfx(land + .25, ("synth-rush-1", rush(2.6, 3, 200, 2600)), -21, hi=None, bed=True, what="bowl swirls")
m.sfx(c["s03"] - .3, ("synth-gurgle-1", gurgle(.7, 4, 6)), -18, hi=None, what="bowl gurgles empty")
# the slice; the bent pipe glows
m.sfx(c["s03"] + .1, "whoosh-deep", -18, hi=2500, dur=1.6, what="cut sweeps through")
m.sfx(w("bent") - .02, "glass-ting", -26, hi=6000, word="bent", what="bent pipe lights")
# push, chain, flap
m.sfx(w("push") - .02, "vault-clank", -22, hi=2500, dur=.5, word="push", what="handle goes down")
m.sfx(w("lifts") - .3, "rope-or-cable-winch", -25, hi=4000, dur=.6, what="chain pulls tight (on the picture)")
m.sfx(w("flap") - .02, "pop-soft", -20, hi=None, word="flap", what="flap comes up")
# the rush: tank to bowl, rim rain, the pipe fills
t0 = w("floats")
m.sfx(t0, ("synth-rush-2", rush(c["s12"] - t0, 6, 220, 3000, .5, .8)), -21, hi=None, word="floats", bed=True, what="tank water rushes")
m.sfx(c["s08"], ("synth-rain", noise(c["s09"] - c["s08"], 7, 2200, 7500, .2, .4)), -27, hi=None, bed=True, what="rim holes rain")
m.sfx(w("over") - .1, "whoosh-fast", -21, hi=3500, word="over", what="over the hump")
# the pull
m.sfx(w("falling") - .05, "whoosh-deep", -19, hi=2000, dur=1.8, word="falling", what="the pull starts")
m.sfx(c["s10"], ("synth-pull", rumble(c["s12"] - c["s10"], 8, 60, .6, .8)), -20, hi=None, bed=True, what="water falls down the far side")
m.sfx(c["s11"], "underwater-deep", -26, hi=1500, dur=1.8, what="bowl spins away")
# the gurgle
m.sfx(w("air") - .1, ("synth-gurgle-2", gurgle(1.9, 9, 11)), -14, hi=None, word="air", what="air gurgles in")
m.sfx(w("air"), "bubbles-burst", -22, hi=4000, dur=1.6, word="air", what="bubbles")
# flap closes, float sinks
m.sfx(w("closes") - .02, ("synth-thunk", pop(21, 130, .22)), -14, hi=1500, word="closes", what="flap drops shut")
m.sfx(w("sinks") - .5, ("synth-sink", slide(.9, 520, 300)), -30, hi=None, what="float sinks (a slide under the line)")
# water on: the valve clicks, the refill hisses until 'off'
on, off = w("on"), w("off")
m.sfx(on - .02, "relay-click", -18, hi=3500, word="on", what="valve opens")
m.sfx(on, ("synth-hiss", noise(off - on, 11, 1200, 6000, .15, .05)), -27, hi=None, word="on", bed=True, what="refill hisses")
m.sfx(on + .2, ("synth-fill", rush(off - on - .2, 12, 300, 2200, .4, .05, 1.4)), -27, hi=None, bed=True, what="tank fills")
m.sfx(c["s19"], ("synth-trickle-2", trickle(c["s20"] - c["s19"], 13, 26)), -26, hi=None, bed=True, what="refill tube pours")
m.sfx(w("rises") - .4, ("synth-rise", slide(.9, 300, 520)), -30, hi=None, what="float rises (a slide under the line)")
m.sfx(off - .02, "relay-click", -16, hi=3500, word="off", what="valve shuts")
# the cup again: only a trickle
m.sfx(c["s21"] + .3, ("synth-trickle-3", trickle(c["s23"] - c["s21"] - .5, 14)), -26, hi=None, bed=True, what="cup trickles over")
# payoff: a real flush, from the handle to the gurgle
h = w("bucket", 2) - .2
m.sfx(h, "vault-clank", -22, hi=2500, dur=.5, what="handle goes down (on the picture, s23)")
m.sfx(h + .3, ("synth-rush-3", rush(m.dur - h - .3, 15, 200, 3000, .6, 1.2)), -19, hi=None, bed=True, what="the flush")
m.sfx(m.dur - .9, ("synth-gurgle-3", gurgle(.8, 16, 6)), -20, hi=None, what="last gurgle")
FX_UP = 3.0
m.fx *= 10 ** (FX_UP / 20)
m.cues.append({"t": 0.0, "src": "bus", "gain": FX_UP, "note": "every effect above raised by this much", "bed": True})
m.render()
