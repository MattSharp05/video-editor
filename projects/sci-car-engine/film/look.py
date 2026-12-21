"""Look development stills. Blender -b --factory-startup -P look.py -- --shot NAME --shots look.json"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *   # noqa
C = float(os.environ.get("LOOK_C", "100"))


@B.shot("cut", "cycles", 24)
def a(S):
    studio()
    State.axis = "Y"
    State.cut, sock = shared_value("Cut", 0.0)
    Engine(S, lambda t: C + 90 * t)
    floor_disc()
    lights((0, 0, 14), 70)
    cam(S, lambda t: (orbit((0, 0, 13), 95, -18, 8), (0, 0, 13)), 40)


@B.shot("whole", "cycles", 24)
def b(S):
    studio()
    Engine(S, lambda t: C + 90 * t)
    floor_disc()
    lights((0, 0, 14), 70)
    cam(S, lambda t: (orbit((0, 0, 13), 95, -35, 14), (0, 0, 13)), 40)


B.main(os.path.dirname(os.path.abspath(__file__)))
