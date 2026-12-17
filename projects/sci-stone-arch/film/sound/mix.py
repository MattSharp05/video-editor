"""Stone arch mix. Run: .venv/py311/bin/python projects/sci-stone-arch/film/sound/mix.py  (from the repo root)
Stone sounds are synthesized; the collapses take their hit times and strengths from the bakes (impacts.json)."""
import json
import os
import sys

P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.insert(0, os.path.join(P, "../../lab/blender-science-run"))
from mixlib import Mix, noise, np, pop, rumble, filt, SR, env   # noqa: E402

m = Mix(P)
c, w = m.cuts, m.w
IMP = json.load(open(f"{P}/film/sound/impacts.json"))


def norm(x, k=.7):
    return x / np.abs(x).max() * k


def knock(seed=1, f=190, dur=.22, grit=.5):
    """Stone on stone: two dull, quickly dying tones and a short scrape of grit."""
    n = int(dur * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed)
    x = sum(a * np.sin(2 * np.pi * f * k * t + r.uniform(0, 6)) * np.exp(-t / d) for k, a, d in ((1, 1, .045), (1.83, .6, .026), (3.1, .35, .013), (.52, .7, .06)))
    g = filt(r.normal(0, 1, (n, 2)), 400, 3200) * np.exp(-t / .03)[:, None]
    return norm(np.stack([x, x], 1) + grit * norm(g, 1)) * env(n, .0012, .05)[:, None]


def slam(seed=1, f=58, dur=.9, grit=.7):
    n = int(dur * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed)
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * np.exp(-t / .03))) / SR) * np.exp(-t / .16)
    g = filt(r.normal(0, 1, (n, 2)), 120, 2600) * (np.exp(-t / .05) + .22 * np.exp(-t / .28))[:, None]
    k = knock(seed + 9, 120, .25, .3); y = np.stack([x, x], 1) + grit * norm(g, 1); y[:len(k)] += k
    return norm(y) * env(n, .0015, .3)[:, None]


def scrape(dur, seed, lo=220, hi=1500):
    n = int(dur * SR); r = np.random.default_rng(seed)
    a = np.interp(np.arange(n), np.linspace(0, n, int(dur * 34) + 2), r.uniform(.35, 1, int(dur * 34) + 2))
    return norm(filt(r.normal(0, 1, (n, 2)), lo, hi) * a[:, None], .5) * env(n, .06, .15)[:, None]


def collapse(hits, warp, dur, seed):
    """One sound made of every landing: warp(bake second) -> shot second."""
    out = np.zeros((int(dur * SR), 2)); r = np.random.default_rng(seed)
    for k, (ts, v, x) in enumerate(hits):
        at = warp(ts)
        if at is None or at >= dur - .05: continue
        s = slam(seed + k, r.uniform(48, 74), .8, .8) * (v / 9) * r.uniform(.8, 1.1); i = int(at * SR); s = s[:len(out) - i]
        pan = np.clip(x / 5, -.4, .4); out[i:i + len(s)] += s * np.array([1 - max(0, pan), 1 + min(0, pan)])
    n = len(out); t = np.arange(n) / SR; t0 = min(warp(h[0]) for h in hits if warp(h[0]) is not None)
    dust = filt(r.normal(0, 1, (n, 2)), 300, 2600) * (np.clip((t - t0) / .05, 0, 1) * np.exp(-np.maximum(0, t - t0) / .7))[:, None]
    return norm(np.tanh(out * 1.3) + .10 * norm(dust, 1), .8)


def warp(*keys):
    def f(s):
        for (t0, a), (t1, b) in zip(keys, keys[1:]):
            if a <= s <= b: return t0 + (t1 - t0) * (s - a) / (b - a)
        return None
    return f


def chime(f, dur=.9):
    t = np.arange(int(dur * SR)) / SR
    x = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / d) for k, a, d in ((1, 1, .28), (2.01, .35, .16), (2.99, .12, .09)))
    return norm(np.stack([x, x], 1), .5) * env(len(t), .006, .3)[:, None]


NOTE = [294, 330, 370, 440, 494, 587, 659]            # D major pentatonic-ish, climbing as the squeeze travels

# air under the meadow by day; a still room under the test
m.sfx(0, ("synth-breeze", noise(c["s10"], 61, 180, 1100, .5, .8)), -34, hi=None, bed=True, what="breeze")
m.sfx(c["s18"], "server-room", -33, hi=1200, dur=c["s27"] - c["s18"], bed=True, what="the test room")
# hook: gaps shut from the feet up
for k in range(7):
    m.sfx(.28 + k * .245, (f"synth-knock-{k}", knock(k + 1, 150 + 14 * k, .2)), -17 + .5 * k, hi=2600, what="a gap shuts", bed=k not in (3, 6))
m.sfx(w("glue") + .24, ("synth-lock", knock(20, 135, .3, .4)), -10, hi=2400, what="the last gap shuts")
m.sfx(w("top") - .05, "relay-click", -14, hi=2600, word="top", what="spotlight on")
m.sfx(w("no", 2), "pop-soft", -13, hi=2200, word="no", what="the others vanish")
m.sfx(w("alone"), ("synth-drop", slam(3, 62)), -6, hi=2600, word="alone", what="the lone stone lands")
m.sfx(c["s04"] + .02, ("synth-rank", sum(np.pad(knock(40 + k, 170 + 9 * k, .18), ((int(.07 * k * SR), int((.07 * (12 - k)) * SR)), (0, 0))) for k in range(13))), -15, hi=2600, what="thirteen stones land")
m.sfx(w("wedge") - .08, ("synth-turn", scrape(.45, 5)), -18, hi=2000, what="they turn")
for wd in ("wide", "narrow"):
    m.sfx(w(wd) - .02, (f"synth-chalk-{wd}", scrape(.28, 7 + len(wd), 900, 3800)), -20, hi=None, word=wd, what="a chalk line")
m.sfx(w("pulls") + .72, ("synth-through", slam(6, 70, .6)), -11, hi=2200, what="the straight block hits the ground")
m.sfx(w("jams") - .01, ("synth-jam", knock(22, 110, .35, .7)), -4, hi=2600, word="jams", what="the wedge jams")
m.sfx(w("pushes"), ("synth-squish", pop(31, 95, .3)), -9, hi=900, word="pushes", what="jelly bulges")
m.sfx(w("push"), ("synth-squish-2", pop(32, 125, .3)), -9, hi=1000, word="push", what="jelly pushes back")
m.sfx(c["s09"] + .02, ("synth-hard", knock(24, 170)), -15, hi=2600, what="stone again")
m.sfx(w("squeeze", 1) - .03, ("synth-glow", chime(NOTE[0], 1.2)), -14, hi=3000, word="squeeze", what="the squeeze lights up")
# the squeeze travels
for k in range(5):
    m.sfx(c["s10"] + .12 + k * .50, (f"synth-pass-{k}", chime(NOTE[k], .8)), -19, hi=2800, bed=k % 2 == 1, what="joint by joint")
m.sfx(c["s11"], ("synth-run", noise(.9, 25, 200, 1800, .6, .25)), -18, hi=None, bed=True, what="it runs down both sides")
m.sfx(w("sides") + .04, ("synth-feet", chime(NOTE[0] / 2, 1.2)), -13, hi=2000, word="sides", what="it reaches the feet")
# the end blocks
m.sfx(w("ends") + .02, "pop-soft", -13, hi=2000, word="ends", what="blocks turn to cardboard")
m.sfx(w("pushes", 2) - .05, ("synth-skid", scrape(1.35, 9, 160, 1100)), -13, hi=None, bed=True, what="boxes skid apart")
m.sfx(c["s14"] + .24, ("synth-heavy", slam(8, 50, 1.2, .8)), -3, hi=2600, what="heavy blocks land")
# a missing stone
m.sfx(c["s15"], "rope-or-cable-winch", -22, hi=2400, dur=1.5, bed=True, what="the plunger swings in")
m.sfx(w("missing"), ("synth-gone", pop(34, 260, .2)), -13, hi=2400, word="missing", what="a stone becomes an outline")
m.sfx(w("can't") + .04, ("synth-blocked", knock(26, 92, .3, .2)), -9, hi=1400, word="can't", what="the glow stops at the gap")
m.sfx(w("gap", 1) - .02, ("synth-dark", rumble(.8, 27, 60, .02, .6)), -16, hi=None, word="gap", what="it goes out")
m.sfx(c["s18"] - .133, "whoosh-deep", -12, hi=2200, what="through the gap")
m.sfx(w("computer") + .12, ("synth-lock-2", knock(28, 135, .3, .4)), -11, hi=2400, what="the test arch shuts")
# side stone
m.sfx(w("pulled", 1) - .28, "rubber-stamp", -18, hi=1600, what="the plunger grips")
m.sfx(w("pulled", 1) - .02, ("synth-slide-out", scrape(.5, 11)), -10, hi=2400, word="pulled", what="the side stone slides out")
wp = warp((0, .64), (w("crash") - c["s20"], 1.60), (c["s21"] - c["s20"], 2.02))
m.sfx(c["s20"], ("synth-crash", np.concatenate([collapse(IMP["side"], wp, c["s21"] - c["s20"] + .9, 70)])), -1, hi=5200, what="the collapse, every landing from the bake", bed=True)
m.sfx(w("crash") - .01, ("synth-crash-hit", slam(12, 46, 1.4, .9)), -2, hi=4200, word="crash", what="the first big hit")
# top stone
r = slam(13, 60, .75)[::-1]
m.sfx(c["s21"] + .02, ("synth-rewind", r * env(len(r), .2, .02)[:, None]), -14, hi=2600, what="the crash runs backwards")
m.sfx(w("it", 4) if len([x for x in m.words if x["w"].lower().strip(".,") == "it"]) > 3 else c["s21"] + .9, ("synth-whole", knock(29, 135, .3)), -13, hi=2400, bed=True, what="whole again")
m.sfx(w("pulled", 2) - .02, ("synth-slide-out-2", scrape(.8, 12, 180, 1200)), -11, hi=2000, word="pulled", what="the top stone slides out")
m.sfx(c["s23"], ("synth-strain", rumble(w("gap", 2) - c["s23"], 14, 52, 2.8, .04)), -14, hi=None, bed=True, what="the halves lean, slowly")
m.sfx(w("gap", 2) - .06, ("synth-touch", slam(15, 66, .7, .5)), -5, hi=2400, what="the halves meet")
m.sfx(w("held") - .02, ("synth-held", chime(NOTE[0], 1.3)), -12, hi=3000, word="held", what="the squeeze is back")
# thinner
m.sfx(c["s25"] + .05, "tile-clicks", -17, hi=2600, dur=.8, what="two arches shut")
m.sfx(w("work") - .02, ("synth-slide-out-3", scrape(.6, 16)), -13, hi=2200, word="work", what="both top stones slide out")
wp = warp((0, .40), (w("thinner") - .1 - c["s26"], .86), (w("fell") - c["s26"], 1.66), (c["s27"] - c["s26"], 2.25))
m.sfx(c["s26"], ("synth-crash-2", collapse(IMP["thin"], wp, c["s27"] - c["s26"] + .7, 90)), -3, hi=4600, what="the thin arch falls, from the bake", bed=True)
m.sfx(w("fell") - .01, ("synth-fell", slam(17, 52, 1.1)), -5, hi=3600, word="fell", what="the first big hit")
# the answer
m.sfx(c["s27"] - .133, "whoosh-deep", -15, hi=2000, what="out to the row of arches")
for k in range(4):
    m.sfx(w("squeezes") - .05 + .09 * k, (f"synth-wave-{k}", pop(50 + k, 100 + 14 * k, .24)), -13 - k, hi=1000, bed=k > 0, what="a wave of squeeze")
m.sfx(w("stones", 1) + .04, ("synth-hard-2", knock(33, 150, .3)), -13, hi=2600, what="stone again")
m.sfx(w("blocks", 2) - .03, ("synth-last", chime(NOTE[0] / 2, 1.8)), -11, hi=2400, word="blocks", what="the blocks hold")
m.render(music_in=20.0)
