"""Thunder mix. Run: .venv/py311/bin/python projects/sci-thunder-boom/film/sound/mix.py  (from the repo root)
Thunder is synthesized: no free recording with clear rights was at hand. Rain is filtered noise."""
import os
import sys

P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(P, "../../lab/blender-science-run"))
from mixlib import Mix, noise, np, pop, rumble, filt, SR, env   # noqa: E402

m = Mix(P)
c, w = m.cuts, m.w


def norm(x, k=.7):
    return x / np.abs(x).max() * k


def thunder(dur, seed, crack=1.0, lo=40, hi=520, rolls=6, a=.004):
    """Claps of low noise: an optional sharp crack, then overlapping softer booms that fade and darken."""
    n = int(dur * SR)
    r = np.random.default_rng(seed)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    if crack:
        e = np.exp(-t / .035) + .45 * np.exp(-np.maximum(0, t - .05) / .05) * (t > .05) + .3 * np.exp(-np.maximum(0, t - .11) / .07) * (t > .11)
        out += crack * norm(filt(r.normal(0, 1, (n, 2)), 180, 4200) * e[:, None])
    for i in range(rolls):
        at = 0 if i == 0 else r.uniform(.08, .62) * dur
        q = np.maximum(0, t - at)
        e = (1 - np.exp(-q / (.012 if i == 0 and crack else .09))) * np.exp(-q / r.uniform(.22, .55)) * (t >= at)
        out += r.uniform(.5, 1) * (1 - .5 * at / dur) * norm(filt(r.normal(0, 1, (n, 2)), lo, hi * (1 - .55 * at / dur))) * e[:, None]
    return norm(out) * env(n, a, dur * .35)[:, None]


def boom(dur=1.3, seed=9, f=62):
    t = np.arange(int(dur * SR)) / SR
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-t / .05))) / SR) * np.exp(-t / .32)
    x = np.stack([x, x], 1) + .55 * thunder(dur, seed, .5, 60, 700, 3)
    return norm(x) * env(len(t), .002, .5)[:, None]


# rain under every outdoor shot
for k, (a, b) in enumerate((("s01", "s05"), ("s14", "s22"), ("s24", None))):
    d = (c[b] if b else m.dur) - c[a]
    m.sfx(c[a], (f"synth-rain-{k}", noise(d, 60 + k, 500, 4200, .25, .4)), -27, hi=None, bed=True, what="rain")
# hook: the strike is heard at frame 0, the boom reaches the house on "miles"
m.sfx(0, ("synth-strike", thunder(1.9, 3, 1.0)), -9, hi=5000, bed=True, what="the strike at frame 0")
m.sfx(c["s01"] + .1, "electrical-hum", -26, hi=2600, dur=2.8, bed=True, what="the bolt hums")
m.sfx(c["s02"] - .12, "whoosh-fast", -20, hi=2400, what="whip to the valley")
m.sfx(w("hear"), ("synth-far-1", rumble(1.1, 71, 60, .9, .15)), -14, hi=None, bed=True, what="the wave crosses the valley")
m.sfx(c["s03"] - .30, ("synth-far-boom", thunder(1.5, 5, 0, 45, 300, 4)), -11, hi=900, what="it reaches the house")
m.sfx(w("bumping") + .10, "pop-soft", -17, hi=1500, word="bumping", what="soft clouds touch")
m.sfx(w("together"), "rubber-stamp", -14, hi=1800, word="together", what="red cross")
m.sfx(w("beads") - .1, "bubbles-burst", -19, hi=2600, word="beads", dur=.9, what="beads appear")
m.sfx(w("path") - .55, ("synth-heat", noise(1.0, 22, 160, 2200, .5, .3)), -14, hi=None, what="the path heats")
for k in range(5):
    m.sfx(c["s06"] + .50 + k * .52, (f"synth-tick-{k}", pop(80 + k, 260 + 60 * k, .12)), -13, hi=1800, what="a sun is added")
m.sfx(w("millionths") - .02, "clock-tick", -13, hi=2600, dur=.35, word="millionths", what="one tick")
m.sfx(w("millionths") + .05, ("synth-heat-2", noise(.7, 23, 160, 2600, .08, .4)), -13, hi=None, what="all hot at once")
# squeeze to the burst
m.sfx(w("needs"), "rope-or-cable-winch", -23, hi=1500, dur=1.0, word="needs", what="it swells")
d = w("bursts") - c["s09"] - .08
m.sfx(c["s09"], ("synth-strain", rumble(d, 12, 56, d * .95, .03)), -10, hi=None, bed=True, what="strain climbs to the burst")
for k in range(2):
    m.sfx(w("pushes") + k * .38, (f"synth-push-{k}", pop(30 + k, 105, .22)), -9, hi=900, word="pushes", what="push outward")
m.sfx(w("bursts") - .05, ("synth-burst", thunder(2.4, 8, 1.0, 45, 700, 5)), -3, hi=5200, word="bursts", what="the burst")
m.sfx(w("bursts") - .05, "impact-deep", -11, hi=400, dur=1.3, word="bursts", what="weight under the burst")
m.sfx(w("slamming"), ("synth-slam", pop(40, 88, .3)), -7, hi=900, word="slamming", what="the wall lands")
for k, (x, n) in enumerate((("squeezes", 1), ("next", 1), ("next", 2))):
    m.sfx(w(x, n), (f"synth-pass-{k}", pop(42 + k, 130 - 8 * k, .2)), -9 - k, hi=1000, word=x, what="passed along")
m.sfx(w("shock") - .12, ("synth-shock", thunder(2.1, 14, .8)), -6, hi=4200, word="shock", what="the shock wave leaves")
m.sfx(w("shock") - .1, "whoosh-deep", -15, hi=1500, dur=1.4, word="shock", what="it runs out")
m.sfx(w("weakens") - .2, ("synth-fade", thunder(1.7, 15, 0, 45, 260, 5)), -14, hi=500, word="weakens", what="it softens")
m.sfx(w("boom", 1), ("synth-boom", boom()), -3, hi=2400, word="boom", what="Boom")
m.sfx(w("boom", 1) + .03, "tile-clicks", -23, hi=2600, dur=.8, what="windows rattle")
# the rumble
m.sfx(w("rumble", 1) - .25, ("synth-roll", thunder(2.4, 17, 0, 42, 280, 9)), -10, hi=700, word="rumble", what="it rumbles on")
m.sfx(w("rumble", 1) - .2, "glass-ting", -27, hi=3000, dur=.6, what="the cup trembles")
for k in range(5):
    m.sfx(w("every") + .02 + .10 * k, (f"synth-bit-{k}", pop(90 + k, 120 - 9 * k, .24)), -11, hi=900, what="each part booms")
for k, (dt, g, hi) in enumerate(((.32, -7, 1600), (.85, -10, 900), (1.72, -13, 500))):
    m.sfx(c["s19"] + dt, (f"synth-arrive-{k}", boom(.9, 20 + k, 70 - 7 * k)), g, hi=hi, what="a boom arrives")
m.sfx(w("crack") - .02, ("synth-crack", thunder(1.0, 31, 1.6, 70, 900, 2)), -4, hi=6000, word="crack", what="CRACK")
m.sfx(w("booms", 3) - .25, ("synth-blend", thunder(2.0, 33, 0, 42, 260, 10)), -8, hi=600, what="a long soft rumble")
# slow heat: almost nothing happens
d = c["s24"] - c["s22"]
m.sfx(c["s22"], ("synth-candle", noise(d, 44, 200, 1200, .4, .5)), -30, hi=None, bed=True, what="the candle")
# the answer
d = w("bursts", 2) - w("thin")
m.sfx(w("thin"), ("synth-strain-2", rumble(d, 13, 58, d * .95, .03)), -12, hi=None, bed=True, what="heat climbs")
m.sfx(w("bursts", 2) - .04, ("synth-burst-2", thunder(3.0, 35, 1.0, 45, 700, 7)), -3, hi=5200, word="bursts", what="the burst")
m.sfx(w("bursts", 2) - .04, "impact-deep", -11, hi=400, dur=1.4, word="bursts", what="weight under the burst")
m.sfx(w("miles", 3) + .1, ("synth-last", thunder(1.6, 37, 0, 42, 300, 6)), -9, hi=800, word="miles", what="it reaches the house")
m.render()
