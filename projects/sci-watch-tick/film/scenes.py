"""How a wind-up watch keeps time: the shots. Units and colours: parts.py; the watch: world.py; ticking: motion.py.
Blender -b --factory-startup -P scenes.py -- --shot s05 [--frames ...]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *       # noqa: F401,F403,E402
from motion import Esc, real, ticking, AMP, HZ   # noqa: E402

FRONT = (0, pi, 0)        # the watch turned over: dial up


def shot(name, samples=24):
    def deco(fn):
        def run(S):
            State.push = {}
            S.after_engine = [after]
            fn(S)
        B.SHOTS[name] = (run, "cycles", samples)
        return fn
    return deco


def after(s, engine):
    s.cycles.transparent_max_bounces = 32
    s.view_settings.look = "AgX - Medium High Contrast"


def front_watch(S, e=None, strap_on=True, sec=None, minute=None, hour=None, glass=True, inside=False):
    """The watch dial up. Returns the root (turned over) and the hands."""
    W = B.empty("Front")
    W.rotation_euler = FRONT
    case(W)
    if strap_on:
        strap(W)
    wd = winding(W)
    sec = sec or ((lambda t: e.gear(t) / 10) if e else (lambda t: 0))
    D, H = dial(W, S, sec, minute or (lambda t: 60.0), hour or (lambda t: 302.0), glass)
    return W, D, H


# ---------- tests ----------
@shot("t_esc", 32)
def t_esc(S):
    """Escapement at true speed, close."""
    sky(); room()
    e = real(0, S.dur)
    Watch(S, e.gear, e.beta, e.phi, cock=False)
    light((*P, 2.4), 16)
    c = (P.x - .4, P.y - .5, 2.4)
    cam(S, lambda t: (orbit(c, 13, LINE - 90 - 28, 36), c), 62, 4, focus=lambda t: c)


@shot("t_low", 32)
def t_low(S):
    """Under the swinging wheel: pin, fork, last gear."""
    sky(); room()
    e = real(0, S.dur)
    Watch(S, e.gear, e.beta, e.phi, cock=False)
    light((*P, 2.4), 16)
    c = Vector((*(P + v2(1.6, LINE)), 2.5))
    cam(S, lambda t: (orbit(c, 10, LINE + 90 + 15, 14), c), 55, 5, focus=lambda t: c)


B.main(os.path.dirname(os.path.abspath(__file__)))
