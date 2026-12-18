"""Two hands on the controller. The mesh is Blender Studio's CC0 hand, rigged by make_hand.py; poses are angles in degrees, checked by eye and by contact()."""
from controller import *   # noqa: F401,F403
from controller import B, M, Vector, Matrix, Quaternion, solid
import kit

HAND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets/hand.blend")


def R_(axis, deg):
    return Matrix.Rotation(math.radians(deg), 3, axis)


# flex = curl towards the palm (about x), spread = sideways (about y), per joint from the knuckle out
HOLD = {"index": [(38, 6), (52, 0), (30, 0)], "middle": [(62, 2), (70, 0), (38, 0)], "ring": [(66, -2), (72, 0), (40, 0)], "pinky": [(68, -6), (70, 0), (42, 0)]}


class Hand:
    """side 'R' or 'L' (mirrored). grip: matrix of the hand in the controller's space. The thumb tip follows `thumb(t)` (controller space) by IK."""

    def __init__(self, S, side="R", parent=None, pose=None, loc=None, rot=None, thumb=None, pole=None, skin=None, scale=1.0):
        with bpy.data.libraries.load(HAND) as (a, b):
            b.objects = ["Hand", "HandRig"]
        self.mesh, self.rig = b.objects
        for o in b.objects:
            B.link(o)
        s = 1 if side == "R" else -1
        E = self.root = B.empty("HandE" + side)
        E.parent = parent
        E.scale = (s, 1, 1)
        G = B.empty("HandG"); G.parent = E
        G.location = loc
        G.rotation_mode, G.rotation_quaternion = "QUATERNION", rot
        G.scale = (scale,) * 3
        self.rig.parent = G
        sk = skin or M("HandSkin", (.62, .27, .145), .46, sss=.45, sss_radius=(1, .32, .16), sss_scale=.25, fast_sss=True, noise=(.45, (.66, .20, .115), .55), bump=(9, .10), coat=.06)
        self.mesh.data.materials.clear(); self.mesh.data.materials.append(sk)
        B.subsurf(self.mesh, 1)
        for p in self.mesh.data.polygons:
            p.use_smooth = True
        pb = self.rig.pose.bones
        for f, js in {**HOLD, **(pose or {})}.items():
            for i, (fl, sp) in enumerate(js):
                n = f"{f}{i + 1}" if f != "thumb" else f"{f}{i}"
                rest = pb[n].bone.matrix_local.to_3x3()
                r = R_("X", fl) @ R_("Y", sp) if f != "thumb" else R_("Z", fl) @ R_("X", sp)
                pb[n].rotation_mode = "QUATERNION"
                pb[n].rotation_quaternion = (rest.inverted() @ r @ rest).to_quaternion()
        if thumb:
            T = self.target = B.empty("ThumbT"); T.parent = E
            B.track(T, "location", lambda t: (s * thumb(t)[0], thumb(t)[1], thumb(t)[2]), S)
            c = pb["thumb2"].constraints.new("IK")
            c.target, c.chain_count, c.iterations = T, 3, 200


def hand_frame(fingers, palm):
    """Rotation that points the hand's fingers along `fingers` and its palm along `palm` (controller space, right hand)."""
    f = Vector(fingers).normalized()
    p = Vector(palm); p = (p - f * p.dot(f)).normalized()
    x = f.cross(p)                                       # thumb side
    m = Matrix((x, p, -f)).transposed()
    return m.to_quaternion()


GRIP = {"loc": [10.633, -7.688, -3.061], "rot": [1.342, -0.452, 0.743], "k": 0.3, "ki": 0.602, "spread": 1.457, "thumb": [24.4, 51.321, 10.12], "scale": 0.88, "kring": 0.65}          # hopt.py on the deformed mesh (the first search scored an uncurled hand), ring curl eased to clear the wall


def grip_pose(g):
    """Finger angles for a grip found by hopt.py: k curls the three outer fingers, ki the index, spread scales the side angles."""
    P = {f: [(fl * (g.get("ki", 1) if f == "index" else g.get("k", 1) * (g.get("kring", 1) if f == "ring" else 1)), sp * g.get("spread", 1)) for fl, sp in js] for f, js in HOLD.items()}   # kring: the ring finger alone, checked with the deformed mesh
    if "thumb" in g:
        P["thumb"] = [(g["thumb"][0], 10), (g["thumb"][1], 0), (g["thumb"][2], 0)]
    return P


def grip_rot(g):
    if "rot" in g:
        from mathutils import Euler
        return Euler(g["rot"]).to_quaternion()
    return hand_frame(g["fingers"], g["palm"])


def both(S, pad, thumbL=None, thumbR=None, only=None, grip=None):
    """Right and left hands round the handles of `pad` (the left one mirrored); thumbs posed by the grip, or following thumbX(t) by IK."""
    g = grip or GRIP
    out = {}
    for side in only or "RL":
        th = thumbR if side == "R" else thumbL
        out[side] = Hand(S, side, pad.root, grip_pose(g), g["loc"], grip_rot(g), th, scale=g.get("scale", 1.0))
    return out
