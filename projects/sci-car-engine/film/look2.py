import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *   # noqa
K = .25
def L(t, r, k=K): return lights(t, r, key=k, fill=k * 1.6, rim=k)
@B.shot("car", "cycles", 16)
def a(S):
    outdoors(S)
    Car(S, lambda t: 60 * t, lambda t: 200 + 300 * t, fire=True)
    cam(S, lambda t: (orbit((0, 0, 48), 330, -24, 7), (0, 0, 48)), 40)
@B.shot("xray", "cycles", 16)
def a2(S):
    outdoors(S)
    Car(S, lambda t: 60 * t, lambda t: 200 + 300 * t, drive=True, open_hood=False, xray=lambda t: 1.0)
    cam(S, lambda t: (orbit((0, 0, 48), 330, -30, 24), (0, 0, 40)), 40)
@B.shot("ped", "cycles", 16)
def p(S):
    studio(); floor_disc(-60)
    Pedals(S, lambda t: 60 + 200 * t)
    L((0, 0, 0), 90)
    cam(S, lambda t: (orbit((0, 0, 6), 95, -14, 8), (0, 0, 6)), 40)
@B.shot("gear", "cycles", 16)
def g(S):
    studio(); floor_disc(-30)
    a = gear("A", 14, 1.0, 3.2); b = gear("B", 26, 1.0, 3.2, M("G2", (1.0, .45, .02), .24, metal=.35, coat=.6, clip=False))
    b.location = (20, 0, 0)
    B.track(a, "rotation_euler", lambda t: (0, pi / 2 + t, 0), S)
    B.track(b, "rotation_euler", lambda t: (0, -pi / 2 + pi / 26 - t * 14 / 26, 0), S)
    L((8, 0, 0), 60)
    cam(S, lambda t: (orbit((9, 0, 0), 50, -25, 15), (9, 0, 0)), 40)
@B.shot("fire", "cycles", 16)
def f(S):
    studio(); State.cut, _ = shared_value("Cut", 0.0)
    ca = lambda t: 430
    Engine(S, ca); Fire(S, ca, lambda t: 20)
    L((0, 0, 20), 60)
    cam(S, lambda t: (orbit((0, 0, 18), 45, -12, 8), (0, 0, 18)), 40)
@B.shot("gas", "cycles", 16)
def f2(S):
    studio(); State.cut, _ = shared_value("Cut", 0.0)
    ca = lambda t: 100 + t
    Engine(S, ca); Gas(S, ca)
    L((0, 0, 20), 60)
    cam(S, lambda t: (orbit((-2, 0, 20), 50, -12, 8), (-2, 0, 20)), 40)
@B.shot("smoke", "cycles", 16)
def f3(S):
    studio(); State.cut, _ = shared_value("Cut", 0.0)
    ca = lambda t: 640 + t
    Engine(S, ca); Smoke(S, ca)
    L((0, 0, 20), 60)
    cam(S, lambda t: (orbit((2, 0, 20), 50, -12, 8), (2, 0, 20)), 40)
@B.shot("wheel", "cycles", 16)
def w(S):
    studio(); floor_disc(-26)
    wheel("W")
    arrow("Ar", [(0, -12, 50), (0, -12, 32)], 1.4, (1, 1, 1))
    L((0, 0, 0), 90)
    cam(S, lambda t: (orbit((0, 0, 8), 110, -25, 10), (0, 0, 8)), 40)
B.main(os.path.dirname(os.path.abspath(__file__)))
