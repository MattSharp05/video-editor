"""Look development stills: kernel, cutaway, burst stages."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kernel import *

def stage(S, r=3.2, p=1.0):
    B.world((.018,.05,.075), 1.0, (.05,.16,.22))
    B.three_point((0,0,0), r, p*.45)

@B.shot("kernel", "cycles", 48)
def a(S):
    stage(S); shell("K", hull_mat())
    B.camera(lambda t: ((.9,-3.0,.5),(0,0,0)), S, 60)

@B.shot("cut", "cycles", 48)
def b(S):
    stage(S); h=hull_mat()
    shell("K", h, 0, math.pi); section("Hull", h, 0, HULL); section("St", starch_mat(), HULL, None)
    B.camera(lambda t: ((.7,-3.0,.4),(0,0,0)), S, 60)

@B.shot("burst", "cycles", 48)
def c(S):
    stage(S); g=lambda t: t
    lay = flake_layout(4); foam("F", lay, foam_mat(), g, S); ride(shards(hull_mat()), lay, g, S)
    B.camera(lambda t: ((.9,-4.4,.6),(0,0,.1)), S, 60)

B.main(os.path.dirname(os.path.abspath(__file__)))
