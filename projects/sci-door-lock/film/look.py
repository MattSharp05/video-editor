import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lock import *
def setup():
    s = bpy.context.scene
    s.view_settings.view_transform, s.view_settings.look = os.environ.get("VT", "AgX"), os.environ.get("LK", "AgX - Medium High Contrast")
@B.shot("side", "cycles", 32)
def a(S):
    setup(); studio(); lights()
    k = Key(RIGHT); L = Lock(S, k, lambda t: 0); L.line()
    c = (2.2, 0, 1.2)
    cam(S, lambda t: (orbit(c, 17, -14, 12), c), 50)
@B.shot("nokey", "cycles", 32)
def b(S):
    setup(); studio("#BFE9FF", "#7FC8FF"); lights()
    L = Lock(S); L.line()
    c = (2.5, 0, 1.6)
    cam(S, lambda t: (orbit(c, 13, 16, 14), c), 50)
@B.shot("end", "cycles", 32)
def d(S):
    setup(); studio("#FFE08A", "#FFB84D"); lights((2.5, 0, 1.2), 12, az=-120)
    k = Key(RIGHT); L = Lock(S, k, lambda t: 0, lambda t: 50 * t / S.dur, cut=("x", 2))
    c = (2.5, 0, 1.3)
    cam(S, lambda t: (Vector(c) + Vector((-11, -2.5, 2.2)), c), 50)
@B.shot("turn", "cycles", 32)
def e(S):
    setup(); studio(); lights()
    k = Key(RIGHT); L = Lock(S, k, lambda t: 0, lambda t: 60 * t / S.dur)
    c = (2.2, 0, 1.2)
    cam(S, lambda t: (orbit(c, 17, -20, 16), c), 50)
if __name__ == "__main__": B.main(os.path.dirname(os.path.abspath(__file__)))
