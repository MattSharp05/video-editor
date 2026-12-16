"""Keyboard mix. Run: .venv/py311/bin/python projects/sci-bluetooth-keyboard/film/sound/mix.py  (from the repo root)"""
import os
import sys

P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(P, "../../lab/blender-science-run"))
from mixlib import Mix, noise, np, pop, rumble, SR, env, filt   # noqa: E402

m = Mix(P)
c, w = m.cuts, m.w


def thock(seed, f=165, up=False):
    """A deep key press: plate thump, plastic tick."""
    n = int(.16 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-t / .01))) / SR) * np.exp(-t / (.016 if up else .030))
    tick = filt(np.random.default_rng(seed).normal(0, 1, n), 900, 2600) * np.exp(-t / .006)
    x = (x * (.5 if up else 1) + .45 * tick / np.abs(tick).max()) * env(n, .001, .04)
    return np.stack([x, x], 1) / np.abs(x).max() * .7


def note(f, dur=.45, seed=0):
    """The signal's sound: a soft round pluck. Higher step = the message has got further."""
    t = np.arange(int(dur * SR)) / SR
    x = (np.sin(2 * np.pi * f * t) + .28 * np.sin(4 * np.pi * f * t) * np.exp(-9 * t)) * np.exp(-7 * t) * env(len(t), .006, .15)
    return np.stack([x, x], 1) * .5


def wiggle(dur):
    """Heard along with the picture: a low tone that beats slowly, quickly for the one, then slowly again."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = np.interp(t / dur, [0, .38, .46, .80, .88, 1], [150, 150, 250, 250, 150, 150])
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .12, .3)
    return np.stack([x, x], 1) * .4


key = lambda at, s, g=-8, f=165, word=None, up=False, what="key": m.sfx(at, (f"synth-key-{s}", thock(s, f, up)), g, hi=2800, word=word, what=what)
sig = lambda at, f, g=-15, word=None, what="signal": m.sfx(at, (f"synth-note-{f}", note(f)), g, hi=2600, word=word, what=what)
air = lambda at, d, s, g=-21, lo=160, hi=1300, what="wave washes over": m.sfx(at, (f"synth-air-{s}", noise(d, s, lo, hi, d * .35, d * .6)), g, hi=None, bed=True, what=what)

# hook
key(w("press") + .27, 1, -5, 150, None, what="A goes down")
key(c["s02"] + .10, 2, -12, 230, up=True, what="A springs back")
sig(w("leaves") - .05, 392, -14, "leaves", "spark drops")
air(c["s03"], 1.9, 31, -17, 120, 1000, "the cut sweeps through")
# the switch and the grid
m.sfx(c["s06"] + .10, "tile-clicks", -22, hi=2200, dur=1.1, bed=True, what="caps lift off")
sig(w("wire") - .05, 440, -15, "wire", "grid lights")
key(w("down") + .28, 3, -6, 145, None, what="push down")
m.sfx(w("joins") + .02, "electric-spark-crackle", -20, hi=2600, dur=.5, word="joins", what="contacts meet")
sig(w("joins") + .03, 494, -15, "joins", "signal starts")
air(c["s10"], 1.0, 32, -17, 250, 1800, "racing along the copper")
sig(w("spot", 2), 523, -14, "spot", "the wire answers")
sig(w("number"), 587, -12, "number", "the four lights up")
# the gap, the radio
air(c["s15"], 1.1, 33, -19, 200, 1500, "dive to the radio")
sig(w("radio"), 659, -15, "radio", "antenna lights")
d = c["s18"] - c["s17"]
m.sfx(c["s17"], ("synth-wiggle", wiggle(d)), -21, hi=900, bed=True, what="slow, quick, slow")
# waves
air(c["s18"], 2.6, 34, -18)
air(c["s19"] - .1, 1.7, 35, -15, 110, 1100)
air(c["s20"], 3.6, 36, -20, 100, 800, "the room fills")
# label, scramble, code
m.sfx(w("label"), "pop-soft", -18, hi=2400, word="label", what="the label grows")
m.sfx(w("scrambled"), "card-riffle", -20, hi=2400, dur=.6, word="scrambled", what="digits swap")
m.sfx(w("secret") - .02, "tile-clicks", -21, hi=2400, dur=.7, word="secret", what="tiles turn true")
sig(c["s25"] + .9, 587, -14, None, "the four is back")
sig(w("checks"), 698, -15, "checks", "the row lights")
key(w("types", 1) + .08, 4, -8, 165, what="A lands")
# France
key(w("q", 1) + .02, 5, -8, 150, "q", what="Q clicks home")
m.sfx(w("french", 1) - .05, "card-riffle", -18, hi=2400, dur=.8, word="french", what="the list flips")
key(w("q", 2), 6, -8, 165, "q", what="Q lands")
# lost and resent
m.sfx(w("lost") - .05, "impact-deep", -19, hi=700, dur=.8, word="lost", what="message knocked apart")
air(c["s32"] + .35, 1.2, 37, -18, 200, 1500, "sent again")
key(c["s33"] - .28, 7, -11, 165, what="A lands")
# the end: five keys, five letters, up the scale
T = c["s34"] - c["s33"]
for i, f in enumerate((392, 440, 494, 523, 587)):
    key(c["s33"] + .22 + i * (T - .62) / 4, 10 + i, -9, 150 + 6 * i, what="typing")
t0, t1 = w("turns") - .15, w("letters") + .10
for i, f in enumerate((392, 440, 494, 587, 784)):
    sig(t0 + i * (t1 - t0) / 4, f, -13 + (i == 4) * 2, None, "number becomes letter")
m.render()
