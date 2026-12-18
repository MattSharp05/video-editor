"""Sound for the controller film: voice, Floating Cities (Kevin MacLeod, CC BY 4.0), CC0 effects (sfx-29..61) and synthesized ones.
Run from the worktree root: .venv/py311/bin/python projects/sci-game-controller/film/sound/mix.py
Nothing here was listened to: placement comes from the shot times and the words; levels from measurement."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../../lab/blender-science-run"))
from mixlib import Mix, SR, env, filt, noise, pop, rumble   # noqa: E402

P = os.path.abspath(os.path.join(HERE, "../.."))
m = Mix(P)
C = m.cuts


def tone(dur, f0, f1=None, seed=0, am=None, amd=0.0, harm=(1, .35, .15), a=.02, r=.1):
    """A motor's hum: a few harmonics gliding f0 -> f1, optionally pulsing at `am` Hz (the weight going round)."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = np.linspace(f0, f1 or f0, n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(h * np.sin(ph * (i + 1)) for i, h in enumerate(harm))
    if am:
        fa = am if np.isscalar(am) else np.linspace(am[0], am[1], n)
        x *= 1 - amd + amd * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(np.full(n, fa) if np.isscalar(fa) else fa) / SR))
    x = x + .15 * filt(np.random.default_rng(seed).normal(0, 1, n), 200, 2500)
    x *= env(n, a, r)
    return np.stack([x, x], 1) / np.abs(x).max() * .6


def ticks(times, seed=3, f=1800):
    """Soft digital ticks for the counting number."""
    out = []
    for i, t0 in enumerate(times):
        n = int(.03 * SR)
        t = np.arange(n) / SR
        x = np.sin(2 * np.pi * (f + 90 * i) * t) * np.exp(-t / .006)
        out.append((t0, np.stack([x, x], 1) * .5))
    return out


def clatter(seed, n=12, spread=.7):
    """Toy blocks tumbling: a run of small hollow knocks."""
    r = np.random.default_rng(seed)
    L = int((spread + .3) * SR)
    x = np.zeros((L, 2))
    for k in range(n):
        at = int(abs(r.normal(0, spread / 2.5)) * SR)
        p = pop(seed + k, r.uniform(330, 620), .10)
        x[at:at + len(p)] += p[:L - at] * r.uniform(.35, 1.0) * np.array([r.uniform(.6, 1), r.uniform(.6, 1)])
    return x / np.abs(x).max() * .7


# 1: the crash and the shake
hit1 = m.w("crash")
m.sfx(hit1, "impact-deep", -9, hi=2500, word="crash", what="the toy car hits the blocks (on the TV)")
m.sfx(hit1 + .03, ("block clatter", clatter(1)), -10, hi=6000, what="orange blocks tumble")
m.sfx(hit1 + .02, "phone-vibrate-wood", -8, hi=4000, dur=1.9, what="the controller shakes in the hands")
m.sfx(hit1 + .02, ("rumble motor", tone(1.9, 95, 80, 1, am=11, amd=.5)), -16, hi=1500, what="rumble motors under the shake")

# 2: the thumb, the see-through shell
m.sfx(m.w("starts") - .1, "relay-click", -20, hi=5000, word="starts", what="the stick tips")
m.sfx(m.w("message"), "glass-ting", -22, hi=7000, word="message", what="pink glow wakes under the stick")
m.sfx(m.w("message") + .25, "whoosh-fast", -21, hi=6000, what="the shell turns see-through")

# 3: the arms
m.sfx(C["s04"] + .05, "servo-arm", -24, hi=5000, dur=.9, what="the cap lifts away")
m.sfx(m.w("turns"), "tile-clicks", -24, hi=6000, dur=.4, word="turns", what="both arms turn")
m.sfx(m.w("left"), ("arm tick", pop(5, 900, .06)), -24, hi=8000, word="left", what="lime arm swings")
m.sfx(m.w("right"), ("arm tick", pop(6, 950, .06)), -24, hi=8000, word="right", what="lime arm swings back")
m.sfx(m.w("up"), ("arm tick", pop(7, 820, .06)), -24, hi=8000, word="up", what="cyan arm rocks")
m.sfx(m.w("down"), ("arm tick", pop(8, 760, .06)), -24, hi=8000, word="down", what="cyan arm rocks back")

# 4: the finger and the strip
m.sfx(m.w("slides"), ("finger scrape", noise(2.6, 11, 1800, 6000, .3, .6)), -30, hi=7000, word="slides", what="gold finger slides on the strip")
m.sfx(C["s08"], "electrical-hum", -28, hi=2000, dur=2.4, what="electricity in the strip")
lot, little = m.w("lot"), m.w("little")
m.sfx(lot - .5, ("level up", tone(.6, 300, 600, 12, harm=(1, .2))), -27, hi=4000, word="lot", what="the finger brightens")
m.sfx(little - .45, ("level down", tone(.55, 520, 240, 13, harm=(1, .2))), -28, hi=4000, word="little", what="the finger dims")

# 5: the chip and the number
chip, num, game = m.w("chip"), m.w("number"), m.w("game", 3)
m.sfx(C["s10"] + .1, "whoosh-fast", -24, hi=6000, what="pink light races over the board")
for t0, x in ticks([chip + .6 + i * (num + .45 - chip - .6) / 10 for i in range(10)]):
    m.sfx(t0, ("count tick", x), -26, hi=9000, what="the number counts up")
m.sfx(game - .15, "sonar-ping", -22, hi=6000, word="game", what="rings leave the radio")

# 6: the message reaches the game; the crash; the message back
m.sfx(C["s11"] + .2, "whoosh-fast", -21, hi=6000, what="pink lights fly to the TV")
hit2 = m.w("crash", 3)
m.sfx(hit2 + .1, "impact-deep", -8, hi=2500, word="crash", what="the car smashes into the blocks")
m.sfx(hit2 + .13, ("block clatter", clatter(2)), -9, hi=6000, what="blocks fly")
m.sfx(m.w("sends") - .25, "whoosh-deep", -18, hi=4000, word="sends", what="orange lights fly back to the handles")

# 7: the motor
mot = m.w("motor")
m.sfx(mot - .2, ("motor wakes", tone(3.0, 40, 75, 21, am=(1, 4), amd=.5, a=.4, r=.4)), -20, hi=1500, word="motor", what="right motor wakes and spins up")
m.sfx(C["s15"], ("motor spin", tone(1.8, 75, 85, 22, am=2.6, amd=.5)), -21, hi=1500, what="weight spinning")
for k in range(3):                                    # s16 turns .42 a second from .10: a soft thump each half turn
    m.sfx(C["s16"] + (k / 2 + .5 - .10) / .42, ("tug", rumble(.35, 30 + k, 55, .02, .25)), -18, hi=400, what="a tug as the heavy side goes round")
m.sfx(m.w("feel"), "phone-vibrate-wood", -10, hi=4000, dur=2.4, word="feel", what="the whole controller shakes")
m.sfx(m.w("feel"), ("fast spin", tone(2.4, 90, 160, 23, am=12, amd=.6, a=.6)), -18, hi=1500, what="weights speed up")
m.sfx(C["s18"], ("slow rumble", tone(2.5, 42, 44, 24, am=2.3, amd=.8, harm=(1, .5, .25))), -12, lo=30, hi=600, what="big weight: slow rumble")
m.sfx(C["s19"], ("quick buzz", tone(2.2, 150, 152, 25, am=9.5, amd=.5, harm=(1, .5, .3, .2))), -20, hi=3000, what="small weight: quick buzz")

# 8: other parts
m.sfx(C["s20"] + .5, "whoosh-deep", -24, hi=4000, what="the motor slides out")
m.sfx(m.w("parts") - .1, "whoosh-fast", -24, hi=6000, word="parts", what="the flat buzzer slides in")
for k in range(9):
    m.sfx(m.w("parts") + .55 + k / 6.4, ("bar click", pop(40 + k, 700, .05)), -26, hi=8000, what="the bar slides back and forth")

# 9: the payoff
m.sfx(m.w("push", 2) - .05, "relay-click", -20, hi=5000, word="push", what="the stick tips")
m.sfx(m.w("goes", 4) - .1, "whoosh-fast", -22, hi=6000, what="pink lights run to the TV")
last = m.w("message", 5)
m.sfx(last - .25, "impact-deep", -13, hi=2500, what="the car crashes again")
m.sfx(last - .22, ("block clatter", clatter(3)), -14, hi=6000, what="blocks fly")
back = m.w("back", 2)
m.sfx(back - .3, "whoosh-deep", -20, hi=4000, word="back", what="orange comes back")
m.sfx(back - .2, "phone-vibrate-wood", -10, hi=4000, dur=m.w("shake") + .55 - (back - .2), what="the controller shakes in the hands")
m.render()
