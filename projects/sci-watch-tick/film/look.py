"""Look development stills: Blender -b --factory-startup -P look.py -- --shot NAME --shots look.json"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *

def sim():
    r = X.run(lambda t: 60 * math.cos(math.pi * t), [0, .01])[0]
    return r

@B.shot("move", "cycles", 48)
def a(S):
    sky(); room()
    ph, th = sim()
    Watch(S, lambda t: th, lambda t: 60., lambda t: ph)
    light()
    c = (0, 0, 1.5)
    cam(S, lambda t: (orbit(c, 92, 8, 62), c), 70)

@B.shot("esc", "cycles", 48)
def b(S):
    sky(); room()
    ph, th = sim()
    Watch(S, lambda t: th, lambda t: 60., lambda t: ph, cock=False)
    light((*P, 2), 18)
    c = (P.x + .3, P.y + .2, 2.4)
    cam(S, lambda t: (orbit(c, 24, -14, 50), c), 70)

@B.shot("dial", "cycles", 48)
def d(S):
    sky(); room()
    W = B.empty("W"); W.rotation_euler = (0, pi, 0); W.location = (0, 0, 0)
    case(W); strap(W); dial(W, S, lambda t: 200., lambda t: 50., lambda t: 304.); w = winding(W)
    light((0, 0, 2), 45)
    c = (0, 0, 2)
    cam(S, lambda t: (orbit(c, 115, 14, 58), c), 70)

@B.shot("barrel", "cycles", 48)
def e(S):
    sky(); room()
    Watch(S, wind=.15)
    light((*BAR, 2), 20)
    c = (*BAR, 1.6)
    cam(S, lambda t: (orbit(c, 34, 10, 50), c), 70)

@B.shot("fork", "cycles", 48)
def ff(S):
    sky(); room()
    ph, th = sim()
    Watch(S, lambda t: th, lambda t: 60., lambda t: ph, cock=False, bridges=False)
    light((*P, 2), 14)
    c = (P.x + .1, P.y + .1, 2.4)
    cam(S, lambda t: (orbit(c, 15, LINE - 90 + 6, 62), c), 70)
B.main(os.path.dirname(os.path.abspath(__file__)))
