import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
@B.shot("front", "cycles", 32)
def a(S):
    look(); sky(); daylight()
    Door(S); L = Lock(S, Key(RIGHT), lambda t: 2.5, cut=None)
    c = (0, -1.2, .2)
    cam(S, lambda t: (Vector((-19, -11, 6)), c), 50, .2)
@B.shot("bolt", "cycles", 32)
def b(S):
    look(); sky("#FF9BC8", "#FFE0EE"); 
    lights((7, -4, 0), 22, az=125)
    an = lambda t: 90 * t / S.dur
    Door(S, cut=5.72, wall=False, back=True); Bolt(S, an)
    L = Lock(S, Key(RIGHT), lambda t: 0, an, cut=None)
    c = (7, -4.6, -.6)
    cam(S, lambda t: (Vector((33, 6, 8)), c), 50)
@B.shot("wall", "cycles", 32)
def d(S):
    look(); studio("#BFEFFF", "#5CC8FF"); lights()
    key_wall(S); L = Lock(S, Key(RIGHT), lambda t: 1.3); L.line()
    c = (2.0, 0, 1.0)
    cam(S, lambda t: (orbit(c, 15, -22, 12), c), 50, .05)
@B.shot("inside", "cycles", 32)
def e(S):
    look(); sky(strength=1.5); daylight(k=6)
    L = Lock(S, Key(RIGHT), lambda t: 5.6 - 4.4 * t / S.dur, cut=None)
    B.point("In", (3.2, 0, -.9), 2.0, .1, (1, .85, .6)); B.point("In", (5.0, 0, .3), 1.0, .05, (1, .85, .6))
    cam(S, lambda t: (Vector((5.05, 0.02, -.15)), (0, 0, .02)), 17, shift=0)
@B.shot("slice", "cycles", 24)
def f(S):
    look(); sky(); daylight()
    sl = slicer(S, lambda t: -12 + 12 * t / S.dur, sheet=False)
    Door(S, live=sl); L = Lock(S, Key(RIGHT), lambda t: 0, cut=sl)
    c = (3, 0, .5)
    cam(S, lambda t: (orbit(c, 36, -40 + 35 * t / S.dur, 12), c), 50)
if __name__ == "__main__": B.main(os.path.dirname(os.path.abspath(__file__)))
