"""Popcorn mix. Run: .venv/py311/bin/python projects/sci-popcorn-pop/film/sound/mix.py  (from the repo root)"""
import os
import random
import sys

P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(P, "../../lab/blender-science-run"))
from mixlib import Mix, noise, np, pop, rumble, SR, env   # noqa: E402

m = Mix(P)
c, w = m.cuts, m.w


def hiss(at, dur, gain, seed, word=None, what="steam"):
    m.sfx(at, (f"synth-steam-{seed}", noise(dur, seed, 900, 3600, .04, dur * .7)), gain, hi=None, word=word, what=what)


def knock(at, f, gain, word, what):
    m.sfx(at, (f"synth-knock-{f}", pop(f, f, .12)), gain, hi=1800, word=word, what=what)


def wobble(dur=.8):
    t = np.arange(int(dur * SR)) / SR
    f = 150 + 45 * np.sin(2 * np.pi * 5.5 * t) * np.exp(-2 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-3.5 * t) * env(len(t), .01, .2)
    return np.stack([x, x], 1) * .5


# pan on the stove under the kitchen shots
for a, b, s in (("s01", "s04", 1), ("s08", "s09", 2), ("s20", "s22", 3), ("s24", "s25", 4)):
    d = c[b] - c[a]
    m.sfx(c[a], (f"synth-sizzle-{s}", noise(d, 40 + s, 1400, 5200, .05, .25)), -27, hi=None, bed=True, what="pan sizzle")
d = m.dur - c["s28"]
m.sfx(c["s28"], ("synth-sizzle-5", noise(d, 45, 1400, 5200, .05, .4)), -25, hi=None, bed=True, what="pan sizzle")
# hook
m.sfx(c["s02"] + .2, ("synth-rumble-1", rumble(1.5, 11, 66, 1.2, .1)), -15, hi=None, bed=True, what="strain builds")
m.sfx(w("blow") - .12, ("synth-pop-big", pop(2, 170, .25)), -5, hi=3500, word="blow", what="the hook pop")
m.sfx(w("blow") - .10, "impact-deep", -13, hi=400, word="blow", dur=1.2, what="weight under the pop")
m.sfx(w("popcorn", 2), ("synth-pop-1", pop(4, 260)), -14, word="popcorn", what="one pops behind")
m.sfx(c["s03"] + 1.04, ("synth-pop-2", pop(5, 300)), -15, word="water", what="one pops behind")
# the cutaway opens
m.sfx(w("kernel") + .02, "ship-creak", -17, hi=1600, dur=.9, word="kernel", what="shell hinges open")
knock(w("hard"), 420, -9, "hard", "hammer on the shell")
knock(w("tight"), 460, -9, "tight", "hammer on the shell")
m.sfx(w("water", 3) - .08, "bubbles-burst", -22, hi=2200, word="water", what="water lights up")
# heat
m.sfx(w("heat") - .25, ("synth-gas", noise(.7, 21, 120, 1400, .03, .5)), -13, hi=None, word="heat", what="gas catches")
hiss(w("turns") + .1, 1.1, -19, 22, "turns", "drop flashes to steam")
for k, word, nth in ((0, "pushes", 1), (1, "shell", 2)):
    m.sfx(w(word, nth), (f"synth-thud-{k}", pop(30 + k, 105, .22)), -8, hi=900, word=word, what="steam hits the wall")
m.sfx(c["s13"] + .1, "tile-clicks", -27, hi=2400, dur=2.2, bed=True, what="lid rattles")
m.sfx(w("holds"), "vault-clank", -20, hi=1500, word="holds", what="the lock holds")
m.sfx(w("like") + .0, ("synth-wobble", wobble()), -13, hi=1200, word="like", what="jelly wobble") if w("like") > c["s14"] else m.sfx(w("like", 2), ("synth-wobble", wobble()), -13, hi=1200, word="like", what="jelly wobble")
m.sfx(w("heat", 2), ("synth-thud-2", pop(33, 100, .22)), -8, hi=900, word="heat", what="step up")
m.sfx(w("push"), ("synth-thud-3", pop(34, 112, .22)), -7, hi=900, word="push", what="step up")
# strain to the rip
d = w("rips") - c["s16"] - .02
m.sfx(c["s16"], ("synth-rumble-2", rumble(d, 12, 58, d * .95, .05)), -10, hi=None, bed=True, what="strain climbs to the rip")
m.sfx(w("rips") - .04, ("synth-pop-rip", pop(6, 150, .3)), -4, hi=3500, word="rips", what="the shell rips")
m.sfx(w("rips") - .02, "impact-deep", -12, hi=400, word="rips", dur=1.4, what="weight under the rip")
hiss(w("rips") + .06, 1.4, -17, 23, "rips", "steam jets out")
m.sfx(c["s19"] + .1, "bubbles-burst", -18, hi=2400, what="bubbles swell")
m.sfx(w("kicks"), ("synth-kick", pop(35, 120, .2)), -7, hi=1200, word="kicks", what="leg hits the pan")
m.sfx(w("jumps") - .25, "whoosh-deep", -17, hi=1500, dur=1.1, word="jumps", what="it sails up")
hiss(c["s22"], 1.2, -19, 24, None, "steam escapes")
knock(w("firm") + .05, 380, -11, "firm", "hammer on firm foam")
knock(w("firm") + .45, 360, -14, None, "hammer on firm foam")
for i, word in enumerate(("water",)):
    m.sfx(w("trapped"), (f"synth-thud-{5 + i}", pop(36 + i, 100, .22)), -10, hi=900, word="trapped", what="push from inside")
m.sfx(c["s27"] + .72, "padlock-close", -19, hi=2000, what="the shell shuts")
d = c["s28"] - c["s27"] - .8
m.sfx(c["s27"] + .9, ("synth-rumble-3", rumble(d, 13, 60, d * .9, .05)), -12, hi=None, bed=True, what="strain")
r = random.Random(14)
t0 = w("does", 2) - .35
for i in range(26):
    at = t0 + (0 if i == 0 else r.uniform(0, 1) * 1.45)
    if at < m.dur - .2:
        x = ("synth-popcorn", pop(50 + i, r.uniform(180, 340)))
        g = -7 if i == 0 else r.uniform(-19, -11)
        m.put(at, x[1], g, r.uniform(-.5, .5))
m.cues.append({"at": round(t0, 3), "src": "synth-popcorn x26", "gain": -12, "what": "the whole pan goes", "word": "does", "bed": True})
m.render()
