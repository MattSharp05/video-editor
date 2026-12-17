"""Gecko mix. Run: .venv/py311/bin/python projects/sci-gecko-grip/film/sound/mix.py  (from the repo root)
Grip has one sound all film long: a soft two-note 'tick' (grip). Letting go is the same tick falling."""
import os
import sys

P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(P, "../../lab/blender-science-run"))
from mixlib import Mix, noise, np, pop, rumble, SR, env   # noqa: E402

m = Mix(P)
c, w = m.cuts, m.w


def chime(f0, f1, dur=.5, seed=1):
    """A soft struck tone, two partials, f0 gliding to f1."""
    t = np.arange(int(dur * SR)) / SR
    f = f1 + (f0 - f1) * np.exp(-t / .04)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(ph) + .35 * np.sin(2.01 * ph) * np.exp(-t / .06)) * np.exp(-t / (dur * .28)) * env(len(t), .004, .1)
    return np.stack([x, x], 1) / np.abs(x).max() * .6


def grip(at, word, gain=-15, what="grip lights"):
    m.sfx(at, ("synth-grip", chime(520, 780)), gain, hi=3000, word=word, what=what)


def loose(at, word, gain=-15, what="grip goes dark"):
    m.sfx(at, ("synth-loose", chime(760, 430, .4)), gain, hi=2600, word=word, what=what)


def air(at, dur, gain, seed, lo=300, hi=2400, word=None, what="", a=.3):
    m.sfx(at, (f"synth-air-{seed}", noise(dur, seed, lo, hi, dur * a, dur * .5)), gain, hi=None, word=word, what=what)


def patter(at, dur, n, gain, seed, f=900, word=None, what="", acc=1.0):
    """Many tiny taps: tips landing or letting go."""
    rg = np.random.default_rng(seed)
    x = np.zeros((int((dur + .15) * SR), 2))
    for i in range(n):
        k = int(dur * rg.random() ** acc * SR)
        p = pop(seed + i, f * rg.uniform(.7, 1.5), .05) * rg.uniform(.25, 1)
        pan = rg.uniform(-.5, .5)
        x[k:k + len(p)] += p * (1 - max(0, pan), 1 + min(0, pan))
    x /= np.abs(x).max()
    m.sfx(at, (f"synth-patter-{seed}", x * .6), gain, hi=4200, word=word, what=what)


# evening garden behind the window shots: very low air
for a, b, s in (("s01", "s03", 1), ("s04", "s05", 2), ("s12", "s13", 3), ("s23", "s24", 4)):
    m.sfx(c[a], (f"synth-dusk-{s}", noise(c[b] - c[a], 60 + s, 200, 1500, .15, .25)), -33, hi=None, bed=True, what="dusk air")
m.sfx(c["s26"], ("synth-dusk-5", noise(m.dur - c["s26"], 65, 200, 1500, .15, .4)), -33, hi=None, bed=True, what="dusk air")
# hook
m.sfx(w("hold") - .05, "ship-creak", -21, hi=1500, dur=1.0, word="hold", what="the toe takes the weight")
loose(w("let"), "let", -17, "the toe starts to curl")
# two wrong answers
m.sfx(w("not") - .02, ("synth-no-1", pop(5, 120, .22)), -8, hi=1400, word="not", what="red cross lands")
m.sfx(w("not", 2) + .05, ("synth-cup", pop(6, 190, .18)), -11, hi=1600, what="cup sticks")
m.sfx(w("suction") + .10, ("synth-no-2", pop(7, 120, .22)), -8, hi=1400, word="suction", what="red cross lands")
air(w("away") - .25, 1.1, -19, 71, 500, 3600, "away", "air rushes out of the jar", .2)
m.sfx(w("foot", 2) - .25, ("synth-cup-off", pop(8, 260, .14)), -11, hi=2200, word="foot", what="cup pops off")
m.sfx(w("foot", 2) + .42, ("synth-cup-lands", pop(9, 110, .2)), -13, hi=1200, word="foot", what="cup lands")
grip(w("holds"), "holds")
# the dive
m.sfx(c["s07"] + .35, "whoosh-deep", -17, hi=1800, what="the dive")
air(c["s07"] + .5, 3.2, -24, 72, 250, 1900, None, "rush past the ridges", .6)
patter(w("packed"), .9, 34, -23, 100, 1100, "packed", "hairs spring past")
air(w("splits") - .25, 1.3, -24, 73, 400, 2600, "splits", "rise along the hair")
patter(w("hundreds"), 1.2, 60, -22, 200, 1500, "hundreds", "branches open")
patter(w("incredibly") - .6, 1.3, 70, -20, 300, 800, "incredibly", "tips land on the glass")
grip(w("glass", 1) + .05, "glass", -17)
# the pull
m.sfx(w("pull") - .05, ("synth-snap", pop(12, 210, .2)), -9, hi=2200, word="pull", what="the two sides snap closer")
grip(w("pull"), "pull", -18)
grip(w("tiny", 3), "tiny", -20, "one tip alone")
for i in range(4):
    m.sfx(w("four") - .05 + i * .1, (f"synth-grip-{i}", chime(440 * 1.19 ** i, 660 * 1.19 ** i)), -17, hi=3200, word="four" if i == 0 else None, what=f"foot {i + 1} lights")
# press, slide
m.sfx(w("pressing"), ("synth-press", pop(14, 95, .25)), -10, hi=900, word="pressing", what="hair pushed at the glass")
loose(w("enough"), "enough", -18, "few tips hold")
air(w("slide") - .1, .9, -21, 74, 350, 2200, "slide", "the slide", .4)
m.sfx(w("ten") - .05, ("synth-swell", rumble(1.6, 15, 90, .9, .5)), -13, hi=900, word="ten", what="the wave of light")
patter(w("ten") - .1, 1.6, 120, -20, 400, 1000, "ten", "thousands light up", .8)
grip(w("grip"), "grip", -13)
# letting go
m.sfx(w("ever", 2), "ship-creak", -20, hi=1500, dur=.9, what="it tugs")
air(w("tilt"), 1.6, -27, 75, 300, 1500, None, "the hair tilts", .5)
patter(w("peel") - .2, .9, 60, -18, 500, 1300, "peel", "tips let go one by one")
loose(w("away", 2), "away", -15)
for i in range(7):
    m.sfx(w("tilts") + i * .27, (f"synth-row-{i}", chime(700 - 45 * i, 420 - 25 * i, .25)), -20, hi=2400, what=f"row {i + 1} goes dark")
# teflon
m.sfx(w("slip") - .55, ("synth-skid", noise(1.1, 81, 500, 1900, .08, .5)), -19, hi=None, word="slip", what="feet skid")
for i, d in enumerate((.18, 1.08)):
    m.sfx(w("teflon") + d, (f"synth-skid-{i}", noise(.5, 82 + i, 500, 1800, .06, .25)), -23, hi=None, word="teflon" if i == 0 else None, what="feet lose ground")
m.sfx(c["s22"] + .56, ("synth-no-3", pop(16, 120, .22)), -9, hi=1400, what="red cross lands")
# the switch
m.sfx(w("switch") - .03, "relay-click", -19, hi=2400, word="switch", what="switch")
air(w("slide", 2) - .05, .9, -22, 76, 350, 2200, None, "the slide again", .4)
grip(w("grips"), "grips", -12)
loose(w("lets"), "lets", -13)
grip(c["s26"] + .62, None, -14, "the hand plants again")
m.render()
