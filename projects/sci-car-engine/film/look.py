"""Look development stills. Blender -b --factory-startup -P look.py -- --shot NAME --shots look.json"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *   # noqa
C = float(os.environ.get("LOOK_C", "60"))
K = float(os.environ.get("LOOK_K", ".25"))


@B.shot("cut", "cycles", 24)
def a(S):
    studio()
    State.cut, sock = shared_value("Cut", 0.0)
    Engine(S, lambda t: C + 90 * t)
    floor_disc()
    lights((0, 0, 14), 70, key=K, fill=K * 1.6, rim=K)
    cam(S, lambda t: (orbit((0, 0, 13), 78, -18, 8), (0, 0, 13)), 40)


@B.shot("whole", "cycles", 24)
def b(S):
    studio()
    Engine(S, lambda t: C + 90 * t, crank_front=True)
    floor_disc()
    lights((0, 0, 14), 70, key=K, fill=K * 1.6, rim=K)
    cam(S, lambda t: (orbit((0, 0, 13), 78, -35, 14), (0, 0, 13)), 40)


B.main(os.path.dirname(os.path.abspath(__file__)))
