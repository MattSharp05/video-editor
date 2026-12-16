"""Look development stills. Blender -b --factory-startup -P look.py -- --shot NAME --shots look.json"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *

@B.shot("keys", "cycles", 48)
def a(S):
    dark_room(); ks = keyboard(S); desk(); bokeh()
    light((AX + 3, AY, 1), 18)
    finger(S, lambda t: (AX, AY + .1, CAP_Z + .80))
    cam(S, lambda t: (orbit((AX + 2.2, AY + .3, 1.2), 13, 24, 30), (AX + 2.2, AY + .3, 1.2)), 60, 4)

@B.shot("wide", "cycles", 32)
def b(S):
    dark_room(); ks = keyboard(S); desk(); bokeh()
    light((0, 0, 1), 40)
    cam(S, lambda t: (orbit((0, 2, 0), 62, 22, 40), (0, 2, 0)), 50)

@B.shot("switch", "cycles", 48)
def c(S):
    State.cut, sock = shared_value("Cut", -.02)
    dark_room(2)
    Switch(S, press=lambda t: t / S.dur)
    k = Key("A", 1, 3, 0, 0); k.press(lambda t: t / S.dur, S)
    for sx in (-1, 1):
        slab("Pl", 1.2, 4, -.16, 0, M("PlateM", (.06, .045, .055), .42, metal=.7), .02, .01, (sx * 1.36, 0, 0))
    slab("Bd", 4, 4, -.66, -.50, board_mat(), .05, .01)
    light((0, 0, .3), 6, key=.8, fill=2)
    cam(S, lambda t: (orbit((0.05, 0, .42), 5.4, 8, 10), (.05, 0, .42)), 60)

@B.shot("board", "cycles", 48)
def d(S):
    dark_room(2)
    slab("Bd", 14, 14, -.16, 0, board_mat(), .05, .01)
    qfp("Main", 1.5, 14, (0, 0, 0), ("KB-04", "2026"))
    Radio(S, (2.6, 2.2, 0), lambda t: .8)
    p = busy_board(3, -5, 5, -4, 5, 60, avoid=[(-1.1, 1.1, -1.1, 1.1), (1.5, 3.7, .6, 3.8)], leds=True)
    traces(p)
    Bits(S, FOUR, .3, loc=(0, -.2, .5))
    light((0, 0, 0), 12)
    cam(S, lambda t: (orbit((1, .8, 0), 12, 15, 42), (1, .8, 0)), 55, 4)
B.main(os.path.dirname(os.path.abspath(__file__)))
