"""Look development stills. Blender -b --factory-startup -P look.py -- --shot NAME --shots look.json"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *   # noqa
E = float(os.environ.get("LOOK_E", "0"))


def scene(S, e, cut=None):
    if cut is not None:
        State.cut, sock = shared_value("Cut", cut)
    bathroom()
    toilet_body()
    tank_body()
    seat()
    ef = lambda t: e + t
    TankParts(S, lambda t: FL.handle(ef(t)), lambda t: FL.flap(ef(t)), lambda t: FL.tank(ef(t)))
    tank_water(S, lambda t: FL.tank(ef(t)))
    bowl_water(S, lambda t: FL.bowl(ef(t)))
    trap_water(S, ef)
    rim_streams(S, ef)


@shot("wide", 24)
def a(S):
    scene(S, E)
    lights((0, 0, 45), 160)
    cam(S, lambda t: (orbit((0, -2, 42), 230, -32, 14), (0, -2, 42)), 40)


@shot("cut", 24)
def b(S):
    scene(S, E, cut=0.0)
    lights((0, 0, 45), 160)
    cam(S, lambda t: (orbit((0, 0, 40), 210, -88, 6), (0, 0, 40)), 40)


@shot("tank", 24)
def c(S):
    scene(S, E, cut=0.0)
    lights((0, 27, 60), 80)
    cam(S, lambda t: (orbit((0, 27, 60), 80, -70, 18), (-4, 27, 58)), 40)


@shot("trap", 24)
def d(S):
    scene(S, E, cut=0.0)
    lights((0, 5, 22), 80)
    cam(S, lambda t: (orbit((0, 2, 24), 95, -90, 4), (0, 2, 24)), 40)


B.main(os.path.dirname(os.path.abspath(__file__)))
