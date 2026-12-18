"""Look development stills. Blender -b --factory-startup -P look.py -- --shot NAME --shots look.json"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *   # noqa


@shot("wide", 32)
def a(S):
    kitchen()
    mw = Microwave(S)
    bowl((PLATE[0], PLATE[1], PLATE[2]))
    lights((0, 0, 15), 70)
    cam(S, lambda t: (orbit((0, 0, 15), 120, -18, 12), (0, 0, 15)), 40)


@shot("inside", 32)
def b(S):
    kitchen()
    mw = Microwave(S, door_on=False)
    bowl((PLATE[0], PLATE[1], PLATE[2]))
    lights((-7, 0, 10), 40, key=.6)
    cam(S, lambda t: ((-2, -26, 9), (-7, 0, 7)), 30, 4)


@shot("cut", 32)
def c(S):
    State.cut, sock = shared_value("Cut", -2.0)
    kitchen()
    mw = Microwave(S)
    bowl((PLATE[0], PLATE[1], PLATE[2]))
    lights((0, 0, 15), 70)
    cam(S, lambda t: (orbit((0, 0, 15), 110, -12, 14), (0, 0, 15)), 40)


@shot("tube", 32)
def d(S):
    kitchen()
    Tube((0, 0, 10))
    lights((0, 0, 10), 25)
    cam(S, lambda t: (orbit((0, 0, 10), 30, 30, 20), (0, 0, 10)), 50)


@shot("core", 48)
def e(S):
    State.cut, sock = shared_value("Cut", -.02)
    B.world((.95, .55, .40), .6, (1.0, .75, .55))
    Core(S, lambda t: 2.0 * t)
    lights((0, 0, 0), 9, key=.7, fill=1.2)
    cam(S, lambda t: (orbit((0, 0, 0), 7.5, 16, 14), (0, 0, 0)), 50, 5.6)


B.main(os.path.dirname(os.path.abspath(__file__)))
