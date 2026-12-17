"""Look development stills: Blender -b --factory-startup -P look.py -- --shot NAME --shots look.json"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *

@B.shot("closed", "cycles", 24)
def a(S):
    studio(); Pad(S, stick=lambda t: (-.8, .3)); light((0, 0, 0), 26)
    cam(S, lambda t: (orbit((0, -.3, 0), 34, 12, 48), (0, -.3, 0)), 60)

@B.shot("clear", "cycles", 24)
def a2(S):
    g, s = shared_value("Clear", .55)
    studio(); Pad(S, clear=g, inside=True, spinL=lambda t: .5); light((0, 0, 0), 26)
    cam(S, lambda t: (orbit((0, -.3, 0), 34, 12, 48), (0, -.3, 0)), 60)

@B.shot("module", "cycles", 24)
def b(S):
    studio(INNER); main_board(); s = Stick(S, STICK_L, lambda t: (.8, .35), cover=False, cut=True); light((STICK_L[0], STICK_L[1], 1), 7)
    c = (STICK_L[0], STICK_L[1], .75)
    cam(S, lambda t: (orbit(c, 7.5, 24, 22), c), 60)

@B.shot("slider", "cycles", 24)
def c(S):
    studio(INNER); main_board(); s = Stick(S, STICK_L, lambda t: (.45, 0), cover=False, cut=True); light((STICK_L[0], STICK_L[1], 1), 7)
    c = (STICK_L[0], STICK_L[1]-.9, .75)
    cam(S, lambda t: (orbit(c, 3.4, 14, 10), c), 60)

@B.shot("button", "cycles", 24)
def d(S):
    studio(INNER); main_board(); b = Button(S, BTNS[3], lambda t: 0, pads=False, lift=lambda t: 1.2); light((BTNS[3][0], BTNS[3][1], 0), 7)
    c = (BTNS[3][0], BTNS[3][1], .6)
    cam(S, lambda t: (orbit(c, 6, 14, 24), c), 60)

@B.shot("motor", "cycles", 24)
def e(S):
    studio(WARM); Motor(S, (-1.2, .5, 0), lambda t: .12, True); Motor(S, (1.3, .5, 0), lambda t: .6, False); light((0, 0, 0), 9)
    c = (0, 0, 0)
    cam(S, lambda t: (orbit(c, 10, 28, 18), c), 60)

@B.shot("board", "cycles", 24)
def f(S):
    studio(INNER); main_board(); Stick(S, STICK_L, None); Stick(S, STICK_R, None); light((0, 0, 0), 20)
    cam(S, lambda t: (orbit((0, .5, 0), 24, 0, 60), (0, .5, 0)), 60)
@B.shot("hands", "cycles", 24)
def h(S):
    from hands import both
    studio(); P = Pad(S, stick=lambda t: (-.6, .3)); both(S, P, thumbL=lambda t: (STICK_L[0]-.5, STICK_L[1], 2.45), thumbR=lambda t: (FACE[0]+.2, FACE[1]-.7, 2.1)); light((0, 0, 0), 26)
    v = {0: (0, 62, 30), 1: (0, 12, 34), 2: (50, 35, 34), 3: (180, 30, 34), 4:(0,-50,34)}[S.view]
    cam(S, lambda t: (orbit((0, -2, 0), v[2]*1.4, v[0], v[1]), (0, -2, 0)), 60)
for i in range(5):
    def mk(i):
        def g(S): S.view = i; h(S)
        return g
    B.SHOTS[f"hands{i}"] = (mk(i), "cycles", 12)

B.main(os.path.dirname(os.path.abspath(__file__)))
