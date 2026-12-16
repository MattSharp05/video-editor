"""Geyser mix. Run from the repo root: .venv/py311/bin/python projects/sci-geyser-blast/film/sound/mix.py
Only CC0 library sounds (the .flac set, sfx-29..61) and sounds synthesized here; placed by word and cut, levels by measurement."""
import os
import random
import sys

P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(P, "../../lab/blender-science-run"))
from mixlib import Mix, noise, np, pop, rumble, SR, env   # noqa: E402

m = Mix(P)
c, w = m.cuts, m.w


def roar(a, b, gain, seed, rise=.05, fall=.12, what="the column roars"):
    """Falling water and steam: low body plus airy hiss."""
    d = b - a
    x = noise(d, seed, 90, 900, rise, fall) * 1.0 + noise(d, seed + 1, 1200, 5200, rise, fall) * .40
    m.sfx(a, (f"synth-roar-{seed}", x), gain, hi=None, bed=True, what=what)


def hiss(at, dur, gain, seed, word=None, what="steam"):
    m.sfx(at, (f"synth-steam-{seed}", noise(dur, seed, 900, 3800, .04, dur * .7)), gain, hi=None, word=word, what=what)


def thud(at, f, gain, word=None, what="", seed=1):
    m.sfx(at, (f"synth-thud-{seed}", pop(seed, f, .22)), gain, hi=900, word=word, what=what)


def blips(a, b, n, seed, gain, what):
    """Little bubbles: short rising sine chirps."""
    r = random.Random(seed)
    for i in range(n):
        f, d = r.uniform(380, 900), r.uniform(.04, .08)
        t = np.arange(int(d * SR)) / SR
        x = np.sin(2 * np.pi * np.cumsum(f * (1 + 6 * t)) / SR) * env(len(t), .004, d * .7)
        m.put(a + (b - a) * (i + r.random()) / n, np.stack([x, x], 1) * .4, gain + r.uniform(-5, 2), r.uniform(-.4, .4))
    m.cues.append({"t": round(a, 3), "src": f"synth-bubbles x{n}", "gain": gain, "note": what, "bed": True})


# hook: in the middle of the blast, then under it
roar(0, c["s02"] + .05, -13, 1, .01)
m.sfx(c["s02"], "underwater-deep", -20, hi=900, dur=c["s04"] - c["s02"], bed=True, what="inside the pipe")
m.sfx(c["s02"] + .1, ("synth-rumble-1", rumble(c["s04"] - c["s02"] - .1, 11, 62, 2.4, .2)), -15, hi=None, bed=True, what="held-in strain")
# the wrong guesses
for a, b, wd, f, s in ((.28, .92, None, 190, 2), (1.15, 1.78, None, 85, 3)):
    thud(c["s04"] + a, f, -7 if s == 3 else -10, wd, "a guess lands on the vent", s)
    m.sfx(c["s04"] + b, ("synth-blow-%d" % s, pop(s + 10, 150, .25)), -9, hi=3000, what="blown off")
    hiss(c["s04"] + b, .5, -20, 20 + s, None, "puff")
# opening the ground
m.sfx(w("under") - .15, "ship-creak", -18, hi=1500, dur=1.0, word="under", what="the block slides open")
m.sfx(w("narrow") - .2, "whoosh-deep", -20, hi=1400, dur=1.2, word="narrow", what="dive down the pipe")
m.sfx(w("hot", 4) - .25 if w("hot", 4) < 20 else w("rocks") - .25, ("synth-heat", rumble(1.3, 12, 55, .4, .5)), -10, hi=None, word="rocks", what="the rock glows")
# weight
for i, t in enumerate((c["s08"] + .22, c["s08"] + .62, c["s08"] + 1.02, w("heavy"))):
    thud(t, 100 - 8 * i, -8 + i * .6, "heavy" if i == 3 else None, "a block of water lands", 30 + i)
for i, t in enumerate((w("bubbles") - .35, w("like"), w("on"))):
    thud(t, 170 - 18 * i, -9, None, "a book lands on the balloon", 40 + i)
# hotter than boiling
d = c["s11"] - c["s10"]
m.sfx(c["s10"], ("synth-strain-2", rumble(d, 13, 60, d * .9, .05)), -14, hi=None, bed=True, what="heat climbs")
m.sfx(w("boiling"), "glass-ting", -22, hi=4000, word="boiling", what="past the mark")
thud(w("boil", 2) - .08, 120, -9, "boil", "the bubble is squashed flat", 50)
m.sfx(c["s12"] + .55, "water-plunge", -21, hi=1800, dur=1.0, what="the probe drops in")
m.sfx(w("degrees") - .30, ("synth-low-hit", pop(52, 90, .3)), -10, hi=900, word="degrees", what="the number lands")
# the hush, then the trigger
m.sfx(w("off") - .05, "pop-soft", -14, hi=3000, word="off", what="one bubble pops")
blips(c["s14"], c["s15"], 16, 3, -20, "bubbles climb")
m.sfx(w("push") - .05, "bubbles-burst", -14, hi=2600, word="push", what="water slops over")
hiss(w("push"), 1.2, -18, 24, "push", "first splash")
thud(w("less") - .05, 150, -12, "less", "a book slides off", 60)
m.sfx(w("less") + .05, "whoosh-fast", -21, hi=2200, word="less", what="the balloon swells")
thud(w("less") + .62, 130, -14, None, "another slides off", 61)
# boiling runs down
blips(c["s17"] + .9, c["s19"], 46, 5, -19, "boiling spreads")
d = c["s19"] - w("turns")
m.sfx(w("turns"), ("synth-boil", noise(d, 14, 250, 1600, d * .9, .05)), -15, hi=None, bed=True, what="the boil grows")
# one drop to a cloud
hiss(w("needs") + .05, 1.2, -17, 25, "needs", "the drop flashes")
m.sfx(w("hundreds") - .03, ("synth-lid", pop(8, 160, .3)), -8, hi=3000, word="hundreds", what="the lid bursts off")
hiss(w("hundreds"), 1.9, -17, 26, "hundreds", "the cloud swells")
# launch
m.sfx(w("up", 1) - .50, ("synth-rumble-3", rumble(.5, 15, 60, .45, .05)), -10, hi=None, bed=True, what="it comes")
m.sfx(w("up", 1) - .03, "impact-deep", -9, hi=450, dur=1.4, word="up", what="the launch")
roar(w("up", 1) - .02, c["s23"] + .4, -15, 30, .25, .4, "the column roars")
thud(w("feet") - .25, 110, -11, "feet", "the pole tops out", 70)
roar(c["s23"] + .1, c["s24"] + .9, -18, 34, .3, 2.2, "it dies away")
# refill, reheat
m.sfx(c["s25"] + .1, "bubbles-burst", -22, hi=1400, dur=1.3, what="water trickles in")
m.sfx(w("heats") - .1, ("synth-heat-2", rumble(1.2, 16, 55, .4, .4)), -11, hi=None, word="heats", what="the rock glows again")
thud(w("down", 4) if w("down", 4) > 55 else w("down", 3), 95, -9, "down", "the weight lands", 80)
m.sfx(w("little") - .05, "bubbles-burst", -15, hi=2600, word="little", what="a little spills")
m.sfx(w("out", 2), "impact-deep", -10, hi=450, dur=1.0, word="out", what="it goes")
roar(w("out", 2) + .02, m.dur, -13, 40, .15, .02, "and back to the blast")
m.render()
