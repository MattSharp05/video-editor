"""Look development stills."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *

def base(S):
    dusk(S); land(); pines(S); house(S)

@B.shot("wide", "cycles", 16)
def a(S):
    base(S)
    p = lambda t: 1.0
    cloud(S, cloud_mat(S, lambda t: 3.0, (.35, 1.0, CLOUD_Z + .6)))
    Bolt(S, p); bloom(S)
    cam(S, lambda t: ((0, -15.5, 2.2), (0, 1, 4.2)), 42)

@B.shot("house", "cycles", 16)
def b(S):
    base(S)
    cam(S, lambda t: ((-.2, -5.2, 1.5), (-1.5, .3, 1.0)), 50)
    bloom(S)

@B.shot("bolt", "cycles", 16)
def c(S):
    base(S); Bolt(S, lambda t: 1.0); bloom(S)
    cloud(S, cloud_mat(S, lambda t: 3.0, (.35, 1.0, CLOUD_Z + .6)))
    cam(S, lambda t: ((2.4, -5.0, 1.2), (1.1, 1.2, 2.4)), 35)

@B.shot("shock", "cycles", 16)
def d(S):
    base(S); p=lambda t:1.0
    bo=Bolt(S,p,r=.035); bloom(S)
    cloud(S, cloud_mat(S, lambda t: 3.0, (.35, 1.0, CLOUD_Z + .6)))
    R=lambda t: 2.2*t
    shell(S,bo.P,R,lambda t:1.6); rain(S,bo.P,R=R); ring(S,HIT,R,lambda t:2.0)
    cam(S, lambda t: ((1.0, -10.5, 1.6), (.7, 1.2, 3.0)), 40)

@B.shot("beads", "cycles", 16)
def e(S):
    B.world((.010,.018,.045),1.0,(.03,.055,.12)); B.three_point((0,0,0),6,.42)
    P=zigzag((.1,0,3.2),(-.1,0,-3.2),5,.06)
    r=random.Random(1); pts=[]
    n=19
    for i in range(n):
        for j in range(2):
            for k in range(30):
                pts.append(Vector(((i-n//2)*.27+r.uniform(-.05,.05),(j)*.27+r.uniform(-.05,.05)-.1,(k-15)*.27+r.uniform(-.05,.05))))
    ax=[(at_height(P,p.z).x,0,p.z) for p in pts]
    tube([(P,.05,.05)],"C",B.emission("CM",(.9,.9,1),12)); bloom(S)
    R=lambda t: 1.2*t
    beads(S,pts,ax,[.095]*len(pts),air_mat(),R=R,heat=lambda t:1.0,squeeze=.35)
    cam(S, lambda t: ((0, -9, .4), (0, 0, 0)), 50)

B.main(os.path.dirname(os.path.abspath(__file__)))
