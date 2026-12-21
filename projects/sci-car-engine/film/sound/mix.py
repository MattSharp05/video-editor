"""Car engine mix. Run: .venv/py311/bin/python projects/sci-car-engine/film/sound/mix.py  (from the repo root)

Effects: synthesized here (fixed seeds) or the CC0 set (sfx-29..61). Music: Floating Cities, Kevin MacLeod, CC BY 4.0.
Levels were set by measurement, not by listening. Timings follow scenes.py (each shot's word cue and crank clock)."""
import os
import sys

P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(P, "../../lab/blender-science-run"))
from mixlib import Mix, noise, np, pop, rumble, SR, env, filt   # noqa: E402

m = Mix(P)
c, w = m.cuts, m.w


def stereo(x):
    return np.stack([x, x], 1) / (np.abs(x).max() + 1e-9) * .5


def putt(dur, rate, seed, f=74):
    """An engine idling: one soft low thump per firing, each a little different."""
    n = int(dur * SR)
    x, rng, t = np.zeros(n + SR), np.random.default_rng(seed), 0.0
    k = int(.16 * SR)
    tt = np.arange(k) / SR
    while t < dur:
        ff = f * rng.uniform(.94, 1.06)
        b = np.sin(2 * np.pi * np.cumsum(ff * (1 + 1.3 * np.exp(-tt / .012))) / SR) * np.exp(-tt / .04)
        b += .35 * filt(rng.normal(0, 1, k), 180, 900) * np.exp(-tt / .025)
        i = int(t * SR)
        x[i:i + k] += b * rng.uniform(.8, 1)
        t += 1 / rate
    return stereo(x[:n] * env(n, .08, .15))


def whump(dur=1.0, seed=2, f=62):
    """Fuel catching: a soft low bloom with a breath of flame over it."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + .8 * np.exp(-t / .05))) / SR) * np.exp(-t / .22) * np.minimum(1, t / .015)
    x += .5 * filt(rng.normal(0, 1, n), 200, 1400) * np.exp(-t / .3) * np.minimum(1, t / .05)
    return stereo(x * env(n, .002, .2))


def mesh(dur, rate, seed):
    """Gear teeth meshing: small wooden ticks at an even rate."""
    n = int(dur * SR)
    x, rng = np.zeros(n + SR), np.random.default_rng(seed)
    k = int(.03 * SR)
    tt = np.arange(k) / SR
    for j in range(int(dur * rate)):
        i = int(j / rate * SR)
        x[i:i + k] += np.sin(2 * np.pi * rng.uniform(820, 980) * tt) * np.exp(-tt / .006) * rng.uniform(.7, 1)
    return stereo(x[:n] * env(n, .05, .1))


def road(dur, seed):
    return noise(dur, seed, 90, 700, .15, .3)


# hook: the car on the road, engine putting (four pistons at 430 degrees a second = 2.4 firings a second in the picture)
m.sfx(0, ("synth-road-1", road(c["s03"], 1)), -35, hi=None, bed=True, what="tyres on the road")
m.sfx(0, ("synth-engine-1", putt(c["s03"], 9.6, 2)), -27, hi=None, bed=True, what="engine idles")
m.sfx(c["s02"] - .1, "whoosh-fast", -24, hi=3500, what="cut down to the wheel")
# piston and slice
m.sfx(c["s03"] + .1, "vault-clank", -25, hi=2600, dur=.5, what="metal plug")
m.sfx(c["s04"], "whoosh-deep", -18, hi=2500, dur=1.4, what="cut sweeps through")
# in: door, air
m.sfx(w("opens") - .05, "relay-click", -17, hi=3500, word="opens", what="first door opens")
m.sfx(w("falling") - .1, ("synth-air", noise(2.0, 5, 500, 3800, .5, .5)), -22, hi=None, word="falling", what="air and fuel rush in")
m.sfx(w("shuts") - .04, ("synth-thunk", pop(21, 140, .2)), -15, hi=1600, word="shuts", what="door shuts")
m.sfx(w("squeezes") - .2, ("synth-squeeze", rumble(1.0, 8, 88, .7, .15)), -20, hi=None, word="squeezes", what="squeeze")
# spark, burn, push
m.sfx(w("spark") - .02, "electric-spark-crackle", -17, hi=6000, dur=.75, word="spark", what="spark jumps")
m.sfx(w("burns") - .1, ("synth-whump", whump(1.4, 3)), -14, hi=None, word="burns", what="fuel catches")
m.sfx(c["s11"], ("synth-fire", noise(c["s12"] - c["s11"], 9, 120, 900, .4, .3)), -25, hi=None, bed=True, what="fire rumbles")
m.sfx(w("shoves") - .02, "impact-deep", -12, hi=2200, dur=1.4, word="shoves", what="the push")
# out
m.sfx(w("opens", 2) - .05, "relay-click", -17, hi=3500, word="opens", what="second door opens")
m.sfx(w("rising", 2), ("synth-puff", noise(2.3, 11, 250, 1800, .5, .7)), -22, hi=None, what="burned gas goes out")
# a straight push can't spin a wheel: soft thuds on the tyre at each press (1.4 presses a second from s16)
for k in range(3):
    m.sfx(c["s16"] + (k + .5) / 1.4, (f"synth-thud-{k}", pop(30 + k, 95, .2)), -17, hi=900, what="arm presses the tyre (on the picture)")
# arm and crank
m.sfx(w("joins") + .4, "vault-clank", -20, hi=3000, dur=.6, what="pin slides home (on the picture)")
m.sfx(w("crank") - .1, "servo-arm", -26, hi=2500, dur=1.0, word="crank", what="crank turns")
m.sfx(w("turns") - .05, "whoosh-fast", -21, hi=3000, word="turns", what="push swings the crank")
m.sfx(c["s21"], ("synth-gears", mesh(c["s22"] - c["s21"], 9, 13)), -24, hi=None, bed=True, what="teeth mesh")
m.sfx(c["s22"], ("synth-road-2", road(c["s23"] - c["s22"], 14)), -31, hi=None, bed=True, what="road")
m.sfx(c["s22"], ("synth-engine-2", putt(c["s23"] - c["s22"], 9.6, 15)), -23, hi=None, bed=True, what="engine")
# four in a row: the firing thumps the picture shows, then ten a second
m.sfx(c["s23"], ("synth-engine-3", putt(c["s24"] - c["s23"], 420 / 180, 16, 66)), -17, hi=None, bed=True, what="four fires in turn")
m.sfx(c["s24"], ("synth-engine-4", putt(c["s25"] - c["s24"], 10, 17, 72)), -17, hi=None, bed=True, what="ten a second")
# payoff
m.sfx(w("burning") - .05, ("synth-whump-2", whump(1.3, 18)), -16, hi=None, word="burning", what="fuel burns")
m.sfx(w("pushes", 2) - .02, "impact-deep", -16, hi=2000, dur=1.2, what="push")
m.sfx(c["s26"], ("synth-road-3", road(m.dur - c["s26"], 19)), -30, hi=None, bed=True, what="road")
m.sfx(c["s26"], ("synth-engine-5", putt(m.dur - c["s26"], 9.6, 20)), -21, hi=None, bed=True, what="engine drives away")
m.render(gap=13.0)      # 11 let the music mask "wheels" and "bike" for speech recognition
