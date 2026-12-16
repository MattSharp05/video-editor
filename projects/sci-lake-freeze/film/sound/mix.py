"""Lake mix. Run: .venv/py311/bin/python projects/sci-lake-freeze/film/sound/mix.py  (from the repo root)"""
import os
import sys

P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(P, "../../lab/blender-science-run"))
from mixlib import Mix, noise, np, pop, rumble, SR, env, filt   # noqa: E402

m = Mix(P)
c, w = m.cuts, m.w
WH = 4 / 30                                     # a whoosh starts four frames before its cut


def gust(dur, seed, lo=180, hi=1100, a=.15, r=.35):
    """Wind: band noise that swells and leans."""
    x = noise(dur, seed, lo, hi, a, r)
    t = np.arange(len(x)) / SR
    return x * (.65 + .35 * np.sin(2 * np.pi * .9 * t + seed))[:, None]


def glide(f0, f1, dur, curve=1.0):
    """A soft round tone sliding from f0 to f1: a drop sinking or rising."""
    t = np.arange(int(dur * SR)) / SR
    f = f0 + (f1 - f0) * (t / dur) ** curve
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + .25 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    x *= env(len(t), .03, dur * .5)
    return np.stack([x, x], 1) * .4


def crackle(dur, seed, rate=70, grow=1.5, lo=1200, hi=5200):
    """Ice: thousands of tiny ticks that get denser."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    x = np.zeros((n, 2))
    for _ in range(int(rate * dur)):
        i = int(n * r.random() ** (1 / grow))
        k = min(n - i, int(.012 * SR))
        if k > 10:
            g = r.random() ** 3
            tick = r.normal(0, 1, k) * np.exp(-np.arange(k) / (SR * r.uniform(.0006, .003))) * g
            x[i:i + k] += tick[:, None] * np.array([1 - r.random() * .5, 1 - r.random() * .5])
    x = filt(x, lo, hi)
    return x / np.abs(x).max() * .5


def tink(f, dur=.35):
    t = np.arange(int(dur * SR)) / SR
    x = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 14), (2.76, .4, 26), (5.4, .15, 45)))
    x *= env(len(t), .001, .05)
    return np.stack([x, x], 1) / np.abs(x).max() * .5


# hook: storm above, hush below
m.sfx(0, ("synth-wind-1", gust(c["s02"] + .15, 1, 200, 1500, .01, .2)), -13, hi=None, bed=True, what="wind over the ice")
m.sfx(c["s02"] - .05, "water-plunge", -19, hi=1500, dur=1.1, word="but", what="under the ice")
m.sfx(c["s02"], ("synth-under-1", noise(c["s04"] - c["s02"], 2, 60, 320, .3, .3)), -17, hi=None, bed=True, what="underwater hush")
d = w("freeze") - c["s03"] + .1
m.sfx(c["s03"], ("synth-frost-1", crackle(d, 3, 150, 2.2)), -13, hi=None, bed=True, what="frost races down")
m.sfx(w("freeze") + .08, ("synth-tink-1", tink(1500)), -19, hi=4000, word="freeze", what="it stops at the fish's nose")
# the cut
m.sfx(w("slice") - .02, "blade-slice", -17, hi=4200, word="slice", what="one clean cut")
m.sfx(w("open"), "impact-deep", -17, hi=500, dur=1.0, word="open", what="half the lake slides off")
# fall
m.sfx(c["s06"], ("synth-wind-2", gust(c["s08"] - c["s06"], 4, 200, 1400, .4, .4)), -16, hi=None, bed=True, what="cold air")
m.sfx(w("chills") + .35, ("synth-glide-1", glide(520, 190, .9)), -17, hi=None, word="chills", what="our drop cools and sinks")
m.sfx(w("sinks") - .05, "bubbles-burst", -22, hi=1800, dur=1.2, word="sinks", what="many drops sink")
m.sfx(w("odd") - .55, ("synth-glide-2", glide(210, 560, .9, .8)), -16, hi=None, word="odd", what="one drifts back up")
# seesaw
m.sfx(w("thirtynine"), ("synth-thud-1", pop(30, 110, .24)), -7, hi=1100, word="thirtynine", what="the 39 degree drop lands")
m.sfx(w("heavy") - .1, "ship-creak", -20, hi=1500, dur=.9, word="heavy", what="its end settles")
m.sfx(c["s13"] + .05, ("synth-wind-3", gust(1.6, 5, 250, 1500, .2, .5)), -17, hi=None, bed=True, what="colder air on one drop")
m.sfx(w("lighter") - .15, ("synth-glide-3", glide(300, 470, .6)), -18, hi=None, word="lighter", what="its end lifts")
m.sfx(c["s15"], ("synth-frost-2", crackle(c["s16"] - c["s15"], 6, 220, 1.1)), -11, hi=None, bed=True, what="ice knits over the water")
# molecules and glasses
m.sfx(w("apart") - .55, "tile-clicks", -19, hi=3000, dur=.6, word="apart", what="rings click together")
m.sfx(w("apart") - .05, ("synth-glide-4", glide(150, 230, .6)), -15, hi=None, word="apart", what="the sheet swells")
m.sfx(w("lighter", 2) + .05, "water-plunge", -20, hi=2400, dur=.7, word="lighter", what="the ice cube bobs up")
m.sfx(w("lighter", 2) + .32, ("synth-tink-2", tink(1900)), -20, hi=4200, what="ice on glass")
m.sfx(c["s19"] + .50, ("synth-thud-2", pop(31, 240, .14)), -14, hi=1500, what="second glass slides in")
m.sfx(w("sinks", 2) - .12, "water-plunge", -19, hi=1700, dur=.6, word="sinks", what="oil cube drops in")
m.sfx(w("sinks", 2) + .42, ("synth-tink-3", tink(760)), -13, hi=2600, word="sinks", what="it clunks on the bottom")
# the lid
m.sfx(w("lid") - .62, ("synth-slide", rumble(.62, 12, 80, .35, .05)), -13, hi=None, bed=True, what="ice slides across")
m.sfx(w("lid"), ("synth-thud-3", pop(32, 95, .28)), -6, hi=900, word="lid", what="the lid closes")
m.sfx(c["s22"], ("synth-under-2", noise(c["s25"] - c["s22"], 7, 60, 300, .4, .5)), -17, hi=None, bed=True, what="quiet water")
# what if
m.sfx(c["s25"] - WH, "whoosh-deep", -17, hi=1600, dur=1.1, word="what", what="into the other world")
m.sfx(c["s25"], ("synth-rumble-1", rumble(c["s27"] - c["s25"], 13, 52, 1.2, .2)), -16, hi=None, bed=True, what="uneasy drone")
m.sfx(c["s26"], ("synth-frost-3", crackle(c["s27"] - c["s26"], 8, 160, 1.6)), -14, hi=None, bed=True, what="ice climbs")
m.sfx(w("up") - .02, "impact-deep", -16, hi=420, dur=1.0, word="up", what="nowhere left to swim")
m.sfx(w("solid") + .1, ("synth-thud-4", pop(33, 120, .22)), -9, hi=1000, word="solid", what="ice meets mud")
# home
m.sfx(w("floating") - .05, "water-plunge", -23, hi=1300, dur=.8, word="floating", what="the lid bobs")
m.sfx(c["s30"], ("synth-under-3", noise(m.dur - c["s30"], 9, 70, 420, .2, .6)), -18, hi=None, bed=True, what="water again")
m.sfx(w("helps"), ("synth-frost-4", crackle(.7, 10, 60, .6, 600, 3600)), -15, hi=None, word="helps", what="the ceiling breaks up")
for i, f in enumerate((880, 1109, 1319)):
    x = tink(f, .7)
    m.put(w("spring") + .02 + .09 * i, x, -21)
m.cues.append({"t": round(w("spring") + .02, 3), "src": "synth-chime x3", "gain": -21, "note": "sun comes in", "word": "spring"})
m.render()
