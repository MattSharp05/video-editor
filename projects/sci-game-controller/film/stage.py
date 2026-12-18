"""Bright sets and light for the controller film."""
from controller import *   # noqa: F401,F403
from kit import *   # noqa: F401,F403
from kit import B, N, M, math_, cam, orbit, Vector, shared_value   # noqa: F401

AQUA = ((.03, .44, .50), (.22, .70, .70))             # outside: floor colour, sky colour
INNER = ((.36, .20, .72), (.62, .46, .90))            # in among the parts: lilac
WARM = ((.30, .18, .66), (.70, .58, .95))             # the motors: lilac, so the copper weight stands out


def studio(col=AQUA, z=-2.35, k=1.0, floor=True, horizon=26):
    """A seamless paper sweep: one colour on the floor that lifts to a paler one behind."""
    lo, hi = col
    B.world(tuple(.35 + .6 * c for c in hi), .55 * k)
    if not floor:
        return
    m = B.mat("Sweep", lo, .62, spec=.25)
    nt = m.node_tree
    tc, sp, mr, mx = N(nt, "NewGeometry"), N(nt, "SeparateXYZ"), N(nt, "MapRange"), N(nt, "Mix", data_type="RGBA")
    nt.links.new(tc.outputs["Position"], sp.inputs[0])
    nt.links.new(math_(nt, "ADD", sp.outputs["Y"], math_(nt, "MULTIPLY", sp.outputs["Z"], 1.2)), mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -6, horizon * 1.6
    mx.inputs["A"].default_value, mx.inputs["B"].default_value = (*lo, 1), (*hi, 1)
    nt.links.new(mr.outputs[0], mx.inputs["Factor"]); nt.links.new(mx.outputs["Result"], B.bsdf(m).inputs["Base Color"])
    w, r, vs, fs = 220, 22, [], []
    P = [(-90, z), (horizon, z)] + [(horizon + r * sin(a), z + r * (1 - cos(a))) for a in [pi / 2 * i / 16 for i in range(1, 17)]] + [(horizon + r, z + 160)]
    for y, zz in P:
        vs += [(-w, y, zz), (w, y, zz)]
    fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)]
    return B.mesh("Sweep", vs, fs, m)


def light(target=(0, 0, 0), r=20, key=1.0, fill=1.0, rim=1.0, az=-40, warm=(1, .93, .82), cool=(.86, .93, 1.0)):
    """Big soft key from the front left and above, pale fill, a long rim from behind; bright and open."""
    t, q = Vector(target), r * r
    d = lambda a, e: orbit((0, 0, 0), 1, a, e)
    a = B.area("Key", t + d(az, 52) * r, t, 13 * key * q, r * .50, warm)
    b = B.area("Fill", t + d(48, 26) * r, t, 2.6 * fill * q, r * .9, cool)
    c = B.area("Rim", t + d(160, 36) * r, t, 12 * rim * q, r * .16, (1, 1, 1), size_y=r * .9)
    for o in (a, b, c):
        o.visible_camera = False
    return a, b, c
