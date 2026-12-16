"""Look development stills: fish, underwater with caustics and shafts, ice from below, snow and pines."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lake import *   # noqa: F401,F403


@B.shot("fish", "cycles", 48)
def a(S):
    B.world((.02, .07, .10), 1.0, (.06, .22, .30))
    B.three_point((0, 0, 0), 3, .5)
    fish(S, path=lambda t: ((0, 0, 0), .0, 0))
    B.camera(lambda t: ((.5, -2.6, .4), (-.05, 0, 0)), S, 60)


def under(S, z0=-3.2):
    fog = Fog(.13, z0, .2)
    fog.world(1.0)
    bed(S, z0)
    stones(90, ((-6, 6), (-2, 12)), z0, rmax=.8)
    for i in range(16):
        r = random.Random(i)
        x, y = r.uniform(-4, 4), r.uniform(1.5, 8)
        weed(S, x, y, ground_fn(x, y, z0), r.uniform(.9, 2.0), seed=i)
    caustic_lid(S, -.03)
    B.sun("Sun", (.25, .25, -1), 6.0, .6, (1, .96, .86))
    motes(S)
    return fog


@B.shot("under", "cycles", 48)
def b(S):
    fog = under(S)
    fish(S, "F1", lambda t: ((-.6 + .5 * t, 0, -1.9), .15, .05))
    fish(S, "F2", lambda t: ((1.0 + .4 * t, 2.2, -1.2), -.2, .0), phase=2, size=.9)
    ice = B.prim("cube", "IceSlab", ice_mat(), (0, 8, .35), size=1)
    ice.scale = (40, 30, .7)
    shafts(S, 10, 1, (0, 3.5, 0), 8, 4.5)
    fog.all(skip=("Ice",))
    B.camera(lambda t: ((.2, -4.2, -2.2), (.0, 0, -1.35)), S, 32)


@B.shot("snow", "cycles", 48)
def c(S):
    B.world((.35, .55, .80), .8, (.10, .28, .62))
    vs = [(x * .25, y * .25, snow_fn(x * .25, y * .25)) for y in range(-40, 80) for x in range(-50, 51)]
    fs = [(j * 101 + i, j * 101 + i + 1, (j + 1) * 101 + i + 1, (j + 1) * 101 + i) for j in range(119) for i in range(100)]
    B.mesh("SnowG", vs, fs, snow_mat())
    for i in range(14):
        r = random.Random(i + 5)
        x, y = r.uniform(-8, 8), r.uniform(2, 14)
        pine(x, y, snow_fn(x, y) - .1, r.uniform(2.4, 4.4), i)
    B.sun("Sun", (.7, .5, -.45), 4, 1, (1, .80, .58))
    B.camera(lambda t: ((0, -9, 2.2), (0, 2, 1.4)), S, 40)


B.main(os.path.dirname(os.path.abspath(__file__)))
