"""iPhone camera mix: CC0 effects (sfx-38..60) and synthesized tones, music and voice.
Run from the repo root: .venv/py311/bin/python projects/sci-iphone-camera/film/sound/mix.py"""
import os
import random
import sys

P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(P, "../../lab/blender-science-run"))
from mixlib import Mix, noise, np, SR, env, filt   # noqa: E402

m = Mix(P)
c, w = m.cuts, m.w


def note(f, dur=.45, decay=7.0):
    """A soft round pluck (the film's 'this part' sound); higher = further along the light's path."""
    t = np.arange(int(dur * SR)) / SR
    x = (np.sin(2 * np.pi * f * t) + .28 * np.sin(4 * np.pi * f * t) * np.exp(-9 * t)) * np.exp(-decay * t) * env(len(t), .006, min(.15, dur * .5))
    return np.stack([x, x], 1) * .5


def glide(f0, f1, dur, wob=0.0):
    """A tone sliding from f0 to f1 (wob: a slow wobble for the blur)."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = np.interp(t, [0, dur], [f0, f1]) * (1 + wob * np.sin(2 * np.pi * 5 * t))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .03, dur * .5)
    return np.stack([x, x], 1) * .4


def sweep(dur, seed, lo, hi):
    """Filtered air that opens up: light streaming, a scan passing."""
    return noise(dur, seed, lo, hi, dur * .3, dur * .5)


def seq(parts):
    """Several notes as ONE sound (qa counts one-shots: a run of plucks is one gesture, not seven events)."""
    n = max(int((o + len(x) / SR) * SR) for o, x, _ in parts) + 1
    y = np.zeros((n, 2))
    for o, x, g in parts:
        i = int(o * SR); y[i:i + len(x)] += x * 10 ** (g / 20)
    return y


pl = lambda at, f, g=-16, word=None, what="", d=.45: m.sfx(at, (f"synth-note-{f}", note(f, d)), g, hi=3000, word=word, what=what)
fx = lambda at, name, g, **k: m.sfx(at, name, g, **k)

# s01-s02: the tap and the whip inside
tap = w("photos") - .25
fx(tap - .02, "screen-tap", -16, hi=4000, word="color", what="finger taps the shutter (on 'color', 0.25 s before 'photos')")
fx(tap + .02, "dslr-shutter", -15, hi=6000, what="the phone takes the picture")
fx(c["s02"] - .12, "whoosh-fast", -15, hi=5000, what="whip inside the phone")
m.sfx(c["s02"] + .3, ("synth-glide-gray", glide(330, 196, 1.4)), -22, hi=1500, what="gray duck: no colour")
# s03: the exploded camera; each part plucks as it lights
fx(c["s03"] + .05, "whoosh-deep", -20, hi=2500, bed=True, what="the camera drifts apart")
for i, (wd, f) in enumerate((("cover", 523), ("lenses", 587), ("motor", 659), ("chip", 784))):
    pl(w(wd) - .03, f, -15, wd, f"{wd} lights")
# s04-s06: light streams in, seven lenses, the picture lands
m.sfx(c["s04"] + .1, ("synth-air-1", sweep(1.8, 1, 500, 4000)), -21, hi=None, bed=True, what="light streams from the duck")
m.sfx(w("seven"), ("synth-run-seven", seq([(.07 * i, note(f, .3), 0) for i, f in enumerate((523, 587, 659, 698, 784, 880, 988))])),
      -21, hi=3000, word="seven", what="lens counts (one run of seven plucks)")
pl(w("picture") - .05, 784, -15, "picture", "the picture glows on the chip")
m.sfx(w("upside") - .02, ("synth-glide-flip", glide(660, 330, .55)), -18, hi=2500, word="upside", what="upside down")
# s08-s12: blur, the motor, sharp
m.sfx(c["s08"] + .1, ("synth-glide-blur", glide(392, 370, 1.6, .02)), -21, hi=1500, what="the picture goes blurry")
fx(w("motor", 2) - .05, "servo-arm", -22, hi=4000, dur=.6, word="motor", what="motor named")
fx(w("power") - .05, "electric-zap", -22, hi=5000, dur=.4, word="power", what="power into the coil")
fx(c["s10"] + .9, "electrical-hum", -27, hi=2000, dur=3.6, bed=True, what="coil hums")
m.sfx(w("magnets") - .05, ("synth-glide-push", glide(147, 220, .6)), -18, hi=1200, word="magnets", what="the magnets push")
fx(w("moves", 2) - .25, "servo-arm", -20, hi=4000, dur=.8, word="stack", what="the lens stack slides (starts on 'stack', done by 'moves')")
fx(w("sharp") - .02, "glass-ting", -15, hi=7000, word="sharp", what="the duck snaps sharp")
# s13-s16: the buckets
fx(c["s13"] + .2, "whoosh-deep", -17, hi=3000, what="dive into the chip")
pl(w("buckets") - .03, 659, -17, "buckets", "the bucket field")
rnd = random.Random(4)                              # the photon times of s14, drawn the same way scenes.py draws them
near = [(i, j) for j in range(4, 24) for i in range(0, 20) if 4 <= i < 16 and 6 <= j < 18]
dur14 = c["s15"] - c["s14"]
plinks = []
for n in range(130):
    rnd.choice(near); t0 = rnd.uniform(0, dur14 - .7)
    for q in range(2):
        rnd.uniform(0, 2 * np.pi)
    if n % 4 == 0:
        plinks.append((t0 + .35, note((1318, 1568, 1760)[n % 3], .12, 30), 0))
m.sfx(c["s14"], ("synth-plink-rain", seq(plinks)), -31, hi=6000, bed=True, what="light knocks bits loose (a rain of plinks, one texture)")
m.sfx(c["s15"] + .2, ("synth-air-scan", sweep(c["s16"] - c["s15"] - .2, 2, 1200, 6000)), -26, hi=None, bed=True, what="the scan reads the buckets")
fx(c["s16"] + .2, "tile-clicks", -22, hi=5000, dur=1.0, bed=True, what="numbers pop up")
m.sfx(w("no") - .05, ("synth-glide-nocolour", glide(392, 262, .8)), -19, hi=2000, word="no", what="numbers turn gray")
# s17-s20: the windows
for wd, f in (("red", 523), ("green", 659), ("blue", 784)):
    pl(w(wd) - .05, f, -19, wd, f"{wd} windows")
m.sfx(c["s18"] + .2, ("synth-air-rgb", sweep(1.3, 3, 800, 5000)), -24, hi=None, bed=True, what="light falls on the red window")
m.sfx(c["s18"] + 1.45, ("synth-red-in", seq([(0, note(523), 0), (.1, note(1046), -8)])), -16, hi=3000, what="red goes in, green and blue bounce")
fx(w("red", 4) - .1, "pop-soft", -17, hi=5000, word=None, what="the number glows red")
gs = w("guesses")
for k_, (wd, f) in enumerate((("green", 659), ("blue", 784))):
    m.sfx(gs + .15 + .8 * k_, (f"synth-glide-lend-{f}", glide(f * .75, f, .7)), -19, hi=3000, what=f"neighbours lend {wd}")
m.sfx(gs + 1.85, ("synth-chord-true", seq([(.1 * i, note(f), 0) for i, f in enumerate((523, 659, 784, 1046))])), -17, hi=3000, what="the red bucket takes its true colour")
# s21-s23: the payoff
fx(c["s21"] + .05, "whoosh-fast", -21, hi=5000, what="the windows lift away")
fx(c["s22"] + .3, "tile-clicks", -20, hi=5000, dur=.5, what="the windows land again")
m.sfx(c["s21"] + .1, ("synth-air-up", sweep(2.4, 4, 300, 3000)), -24, hi=None, bed=True, what="rise over the colour picture")
m.sfx(w("colors") - .1, ("synth-chord-colors", seq([(.1 * i, note(f), 0) for i, f in enumerate((523, 659, 784))])), -15, hi=3000, word="colors", what="the phone shows the colour duck")
m.render()
