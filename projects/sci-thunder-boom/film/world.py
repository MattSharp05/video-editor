"""The storm diorama. A toy valley at dusk under one thundercloud; 1 unit = about 4 m for the house and trees.
The cloud is far lower than a real one (a real bolt is miles long); the long-bolt shots say so by pulling back.

Colour language: white-violet = lightning, orange = heated air, pale blue beads = cool air,
gold = the pressure wave that becomes the sound. Z up, the camera looks along +Y.

Flash safety: the bolt never flickers. It is lit at frame 0 of a shot or comes up once and fades slowly,
so no second of film holds more than one flash.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Quaternion, Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../lab/blender-science-run"))
import bsci as B  # noqa: E402

sin, cos, pi = math.sin, math.cos, math.pi
VIOLET, HOT, AIR, GOLD = (.62, .60, 1.0), (1.0, .33, .0), (.04, .17, .55), (1.0, .50, .03)
HIT = (1.55, 1.2)                       # where the bolt meets the ground (x, y)
CLOUD_Z = 7.4


# ---------- node helpers ----------
def nodes(m):
    return m.node_tree.nodes.new, m.node_tree.links.new


def out_node(m):
    return next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL")


def math_(m, op, a, b=None, clamp=False):
    N, L = nodes(m)
    n = N("ShaderNodeMath")
    n.operation, n.use_clamp = op, clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            L(v, n.inputs[i])
    return n.outputs[0]


def step_(m, v, lo, hi, a=0.0, b=1.0):
    N, L = nodes(m)
    n = N("ShaderNodeMapRange")
    n.interpolation_type = "SMOOTHSTEP"
    L(v, n.inputs["Value"])
    for k, q in (("From Min", lo), ("From Max", hi), ("To Min", a), ("To Max", b)):
        if isinstance(q, (int, float)):
            n.inputs[k].default_value = q
        else:
            L(q, n.inputs[k])
    return n.outputs[0]


def mix_(m, f, a, b):
    N, L = nodes(m)
    n = N("ShaderNodeMix")
    n.data_type = "RGBA"
    for k, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, (int, float)):
            n.inputs[k].default_value = v
        elif isinstance(v, tuple):
            n.inputs[k].default_value = (*v[:3], 1)
        else:
            L(v, n.inputs[k])
    return n.outputs[2]


def value(m, S=None, fn=None, v=0.0):
    """A number in a material, optionally animated by fn(t)."""
    n = m.node_tree.nodes.new("ShaderNodeValue")
    n.outputs[0].default_value = v
    if fn:
        B.track(n.outputs[0], "default_value", fn, S)
    return n.outputs[0]


# ---------- land ----------
def ground(x, y):
    n = noise.noise(Vector((x * .22, y * .22, 3.1))) * .75 + noise.noise(Vector((x * .7, y * .7, 9.4))) * .16
    flat = B.smooth(math.hypot(x + 1.7, y - .4), .9, 2.6)           # the house stands on a level patch
    far = B.smooth(y, 5, 13) * (1.2 + 1.3 * noise.noise(Vector((x * .13, 2.2, 5))))
    return n * flat * .8 + far


def grass_mat():
    m = B.mat("Grass", (.030, .085, .050), .85, noise=(.9, (.055, .13, .055), .9), bump=(9, .5), spec=.2)
    return m


def land(size=26, n=190):
    vs, fs = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n * 2 - 1, j / n
            x, y = u * size * (.45 + .55 * v), -15 + v * (size + 12)
            vs.append((x, y, ground(x, y)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            fs.append((a, a + 1, a + n + 2, a + n + 1))
    return B.mesh("Land", vs, fs, grass_mat())


def pine_mesh():
    if "pine" in B.CACHE:
        return B.CACHE["pine"]
    r = random.Random(5)
    vs, fs, mi = [], [], []
    for k in range(8):
        a = k / 8 * 2 * pi
        vs += [(.055 * cos(a), .055 * sin(a), -.05), (.035 * cos(a), .035 * sin(a), .5)]
    for k in range(8):
        fs.append((2 * k, 2 * ((k + 1) % 8), 2 * ((k + 1) % 8) + 1, 2 * k + 1))
        mi.append(1)
    for tier in range(7):
        z0, R, hh, n = .20 + tier * .24, .46 * (1 - tier / 7.7), .44, 24
        b = len(vs)
        vs.append((0, 0, z0 + hh))
        for j in range(n):
            a = 2 * pi * j / n + tier
            q = R * (1.0 if j % 2 else .7) * r.uniform(.88, 1.1)
            vs.append((q * cos(a), q * sin(a), z0 - (.05 if j % 2 else -.04)))
        for j in range(n):
            fs.append((b, b + 1 + j, b + 1 + (j + 1) % n))
            mi.append(0)
    me = bpy.data.meshes.new("Pine")
    me.from_pydata(vs, [], fs)
    me.materials.append(B.mat("Needles", (.020, .080, .055), .75, noise=(5, (.045, .15, .075), .8)))
    me.materials.append(B.mat("Trunk", (.13, .07, .04), .8))
    me.polygons.foreach_set("material_index", mi)
    me.update()
    B.CACHE["pine"] = me
    return me


def pines(S, n=95, seed=2, push=None, near=2.6):
    """push(t, distance from the strike) -> lean in radians away from the strike."""
    r = random.Random(seed)
    for i in range(n):
        for _ in range(80):
            x, y = r.uniform(-11, 11), r.uniform(1.0, 13)
            if math.hypot(x + 1.7, y - .4) > 2.5 and math.hypot(x - HIT[0], y - HIT[1]) > near and abs(x) < 2.5 + y * .9:
                break
        s = r.uniform(.6, 1.15)
        o = B.link(bpy.data.objects.new("Pine", pine_mesh()))
        o.location, o.scale = (x, y, ground(x, y) - .03), (s, s, s * r.uniform(.9, 1.2))
        o.rotation_euler = (0, 0, r.uniform(0, 6))
        if push and math.hypot(x - HIT[0], y - HIT[1]) < 8:
            d = Vector((x - HIT[0], y - HIT[1], 0))
            ax = Vector((-d.y, d.x, 0)).normalized()
            o.rotation_mode = "QUATERNION"
            base = Quaternion((0, 0, 1), r.uniform(0, 6))
            B.track(o, "rotation_quaternion", lambda t, ax=ax, q=d.length, base=base: Quaternion(ax, push(t, q)) @ base, S)


def box(name, m, at, size, bev=.02, parent=None):
    o = B.prim("cube", name, m, at, size=1, smooth_shade=False)
    o.scale = size
    bpy.ops.object.transform_apply(location=False, scale=True, rotation=False)
    B.bevel(o, bev, 3)
    if parent:
        o.parent = parent
    return o


def house(S, loc=(-1.7, .4), warm=1.0, spin=None, rattle=None, scale=1.0):
    """A toy farmhouse: two lit windows, red door, chimney, and a gold rooster weathervane that the wave spins."""
    root = B.empty("House", (loc[0], loc[1], ground(*loc) - .03))
    root.scale = (scale,) * 3
    wall = B.mat("WallH", (.62, .56, .46), .7, noise=(3, (.52, .46, .38), .6))
    roof = B.mat("Roof", (.30, .055, .045), .6, bump=(14, .5))
    trim = B.mat("Trim", (.78, .76, .70), .55)
    door = B.mat("Door", (.09, .22, .30), .5)
    W, D, H = 1.5, 1.2, .95
    box("Walls", wall, (0, 0, H / 2), (W, D, H), .02, root)
    rh, ov = .72, .16                       # the roof: a gable along x
    vs = []
    for x in (-W / 2 - ov, W / 2 + ov):
        vs += [(x, -D / 2 - ov, H - .06), (x, D / 2 + ov, H - .06), (x, 0, H + rh)]
    ro = B.mesh("RoofO", vs, [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (2, 1, 4, 5), (1, 0, 3, 4)], roof, False)
    B.bevel(ro, .03, 3)
    ro.parent = root
    box("Chim", B.mat("Brick", (.33, .13, .09), .8, bump=(10, .6)), (.42, .18, H + .62), (.2, .2, .6), .015, root)
    glow = B.emission("Window", (1.0, .55, .18), 5.5 * warm)
    for x in (-.42, .42):
        g = box("Glass", glow, (x, -D / 2 - .005, .56), (.30, .03, .34), .005, root)
        fr = [box("Fr", trim, (x + dx, -D / 2 - .03, .56 + dz), sz, .006, root)
              for dx, dz, sz in ((0, .19, (.40, .05, .045)), (0, -.19, (.42, .07, .05)), (-.17, 0, (.045, .05, .40)),
                                 (.17, 0, (.045, .05, .40)), (0, 0, (.025, .045, .36)), (0, 0, (.32, .045, .025)))]
        if rattle:
            for o in [g] + fr:
                z0, x0 = o.location.z, o.location.x
                B.track(o, "location", lambda t, o=o, z0=z0, x0=x0: (x0 + .012 * rattle(t) * sin(t * 70), o.location.y, z0 + .010 * rattle(t) * sin(t * 83 + 1)), S)
    box("DoorO", door, (0, -D / 2 - .02, .30), (.28, .05, .60), .01, root)
    box("Step", trim, (0, -D / 2 - .13, .04), (.42, .22, .08), .01, root)
    b = B.prim("uv_sphere", "Knob", B.mat("Brass", (.9, .6, .2), .25, metal=1), (.09, -D / 2 - .06, .30), radius=.018)
    b.parent = root
    l = B.point("WinL", (0, -D / 2 - .45, .5), 16 * warm, .25, (1, .6, .25))
    l.parent = root
    vane(S, root, (-.28, 0, H + rh - .03), spin)
    return root


def vane(S, root, at, spin=None, k=1.0):
    """The rooster weathervane: pole, N-S arms, an arrow and a flat rooster, all touching."""
    gold = B.mat("VaneM", (1.0, .62, .18), .28, metal=1, emit=(1, .55, .12), emit_strength=.12)
    e = B.empty("Vane", at)
    e.parent = root
    e.scale = (k,) * 3

    def add(o, p=e):
        o.parent = p
        return o
    add(B.prim("cylinder", "Pole", gold, (0, 0, .22), radius=.014, depth=.5, vertices=16))
    for a in (0, pi / 2):
        o = add(B.prim("cylinder", "Arm", gold, (0, 0, .18), radius=.009, depth=.30, vertices=12))
        o.rotation_euler = (pi / 2, 0, a)
    h = B.empty("Head", (0, 0, .46))
    h.parent = e
    o = add(B.prim("cylinder", "Shaft", gold, (0, 0, 0), radius=.011, depth=.46, vertices=12), h)
    o.rotation_euler = (0, pi / 2, 0)
    tip = add(B.prim("cone", "Tip", gold, (.25, 0, 0), radius1=.045, radius2=0, depth=.10, vertices=20), h)
    tip.rotation_euler = (0, pi / 2, 0)
    P = [(-.17, .17), (-.21, .28), (-.15, .34), (-.10, .27), (-.07, .17), (.02, .15), (.06, .24), (.055, .31), (.085, .30), (.095, .335),
         (.12, .305), (.145, .315), (.14, .27), (.175, .245), (.14, .235), (.13, .20), (.12, .10), (.06, .035), (.02, .03), (.02, -.005), (-.02, -.005), (-.02, .03), (-.09, .07)]
    n = len(P)
    vs = [(x, y, z) for y in (-.012, .012) for x, z in P]
    fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    r = B.mesh("Rooster", vs, fs, gold, False)
    r.parent = h
    B.track(h, "rotation_euler", lambda t: (0, 0, (spin(t) if spin else 0) - .35), S)
    return e


# ---------- the cloud ----------
def cloud_mat(S, glow=None, at=(0, 0, 0), reach=2.4, base=(.30, .34, .46), tint=VIOLET, name="CloudM", ns=.8):
    """Soft storm cloud. glow(t): light from inside, strongest near `at` (world space), seen through the cloud's thickness."""
    m = B.mat(name, base, .95, spec=.05, bump=(1.6, .5))
    N, L = nodes(m)
    b = B.bsdf(m)
    g = N("ShaderNodeNewGeometry")
    sx = N("ShaderNodeSeparateXYZ")
    L(g.outputs["Normal"], sx.inputs[0])
    # darker, bluer belly; paler top
    L(mix_(m, step_(m, sx.outputs[2], -.7, .8), tuple(.42 * c for c in base), tuple(min(1, 1.35 * c) for c in base)), b.inputs["Base Color"])
    if glow:
        d = N("ShaderNodeVectorMath")
        d.operation = "DISTANCE"
        L(g.outputs["Position"], d.inputs[0])
        d.inputs[1].default_value = at
        nz = N("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = ns, 4
        L(g.outputs["Position"], nz.inputs["Vector"])
        fall = math_(m, "POWER", step_(m, d.outputs["Value"], 0, reach, 1, 0), 1.6)
        patch = step_(m, nz.outputs[0], .30, .68, .45, 1.05)
        e = math_(m, "MULTIPLY", math_(m, "MULTIPLY", fall, patch), value(m, S, glow))
        b.inputs["Emission Color"].default_value = (*tint, 1)
        L(e, b.inputs["Emission Strength"])
    return m


def cloud(S, mat, centre=(0, 2.2, CLOUD_Z + .9), size=(5.2, 2.8, 1.25), n=60, seed=4, voxel=.11, name="Cloud", drift=.06, k=1.0, bumps=((1.15, .55), (.42, .20)), rr=(.62, .75)):
    """One body: balls fused by a voxel remesh, then roughened. Flat belly, heaped top."""
    r = random.Random(seed)
    vs, fs = [], []
    import bmesh
    bm = bmesh.new()
    for i in range(n):
        a, q = r.uniform(0, 2 * pi), math.sqrt(r.random())
        x, y = q * cos(a), q * sin(a)
        h = 1 - q * q
        rad = (rr[0] + rr[1] * h) * r.uniform(.75, 1.15)
        z = r.uniform(-.15, 1.0) * h * 1.5
        mt = __import__("mathutils").Matrix.Translation((x * size[0], y * size[1], z * size[2]))
        g = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=rad)
        for v in g["verts"]:
            c = v.co.copy()
            if z < .3 and c.z < 0:
                c.z *= .6
            v.co = mt @ c
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = B.link(bpy.data.objects.new(name, me))
    ob.location, ob.scale = centre, (k, k, k * .8)
    me.materials.append(mat)
    rm = ob.modifiers.new("Re", "REMESH")
    rm.mode, rm.voxel_size, rm.use_smooth_shade = "VOXEL", voxel, True
    for k, (sc, st) in enumerate(bumps):
        tx = bpy.data.textures.new(f"{name}T{k}", "CLOUDS")
        tx.noise_scale, tx.noise_depth = sc, 3
        dm = ob.modifiers.new(f"D{k}", "DISPLACE")
        dm.texture, dm.strength, dm.mid_level, dm.texture_coords = tx, st, .45, "LOCAL"
    sm = ob.modifiers.new("Sm", "SMOOTH")
    sm.factor, sm.iterations = .5, 2
    if drift:
        B.track(ob, "location", lambda t: (centre[0] + drift * t, centre[1], centre[2]), S)
    return ob


# ---------- the bolt ----------
def zigzag(a, b, seed, rough=.16, depth=7):
    """A broken line from a to b by midpoint displacement."""
    r = random.Random(seed)
    P = [Vector(a), Vector(b)]
    amp = (P[1] - P[0]).length * rough
    for _ in range(depth):
        Q = [P[0]]
        for p, q in zip(P, P[1:]):
            d = (q - p).normalized()
            side = d.orthogonal()
            side = Quaternion(d, r.uniform(0, 2 * pi)) @ side
            side.y *= .55
            Q += [(p + q) / 2 + side * amp * r.uniform(.25, 1), q]
        P, amp = Q, amp * .52
    return P


def tube(paths, name, m, sides=8, grow=None):
    """paths: [(points, r0, r1)] -> one mesh of tapered tubes."""
    vs, fs = [], []
    for P, r0, r1 in paths:
        n = len(P)
        base = len(vs)
        for i, p in enumerate(P):
            d = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized()
            u = d.cross(Vector((0, 1, .01))).normalized()
            w = d.cross(u)
            rr = r0 + (r1 - r0) * i / (n - 1)
            vs += [p + (u * cos(k / sides * 2 * pi) + w * sin(k / sides * 2 * pi)) * rr for k in range(sides)]
        for i in range(n - 1):
            for k in range(sides):
                A, C = base + i * sides + k, base + i * sides + (k + 1) % sides
                fs.append((A, C, C + sides, A + sides))
    ob = B.mesh(name, vs, fs, m)
    ob.visible_shadow = False
    return ob


def soft(P, k=10):
    """The same line with its sharp corners eased, so a wide glow follows it without pinching."""
    for _ in range(k):
        P = [P[0]] + [(a + b * 2 + c) / 4 for a, b, c in zip(P, P[1:], P[2:])] + [P[-1]]
    return P


def halo_mat(name, color, S, fn, power=3.0):
    """A soft glow skin: adds light, brightest where the skin faces the camera, gone at its rim."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    N, L = nodes(m)
    lw, e, tr, ad, o = N("ShaderNodeLayerWeight"), N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeAddShader"), N("ShaderNodeOutputMaterial")
    lw.inputs["Blend"].default_value = .5
    k = math_(m, "POWER", math_(m, "SUBTRACT", 1, lw.outputs["Facing"]), power)
    e.inputs["Color"].default_value = (*color, 1)
    L(math_(m, "MULTIPLY", k, value(m, S, fn)), e.inputs["Strength"])
    L(tr.outputs[0], ad.inputs[0])
    L(e.outputs[0], ad.inputs[1])
    L(ad.outputs[0], o.inputs["Surface"])
    return m


class Bolt:
    """The strike. power(t): brightness 0..1. Lights the land with a row of lamps along its path."""

    def __init__(self, S, power, a=None, b=None, seed=11, r=.045, branches=7, lamp=1.0, strength=34, rough=.11, name="Bolt", halo=1.0, color=VIOLET):
        a = a or (.35, 2.3, CLOUD_Z + 1.5)
        b = b or (*HIT, ground(*HIT) - .02)
        self.P = P = zigzag(a, b, seed, rough)
        rnd = random.Random(seed + 1)
        L_ = (P[-1] - P[0]).length
        paths = [(P, r, r * .75)]
        self.kids = []
        for i in range(branches):
            k = int(len(P) * rnd.uniform(.12, .78))
            d = (P[-1] - P[0]).normalized()
            side = Vector((rnd.choice((-1, 1)) * rnd.uniform(.5, 1.1), rnd.uniform(-.3, .3), 0))
            e = P[k] + (d + side).normalized() * L_ * rnd.uniform(.12, .30)
            q = zigzag(P[k], e, seed * 31 + i, .14, 5)
            paths.append((q, r * .45, r * .08))
            self.kids.append(q)
            if rnd.random() < .6:
                j = len(q) // 2
                e2 = q[j] + (d - side * .6).normalized() * L_ * .09
                paths.append((zigzag(q[j], e2, seed * 57 + i, .14, 4), r * .25, r * .05))
        core = B.emission(name + "Core", (.90, .90, 1.0), 1)
        em = next(n for n in core.node_tree.nodes if n.type == "EMISSION")
        B.track(em.inputs["Strength"], "default_value", lambda t: strength * power(t), S)
        self.core = tube(paths, name, core)
        B.visible(self.core, lambda t: power(t) > .004, S)
        self.halos = []
        if halo:
            for k, (w, g, pw) in enumerate(((2.8, 1.4, 2.2), (8, .16, 2.6))):
                sm = [(X if k == 0 else soft(X), a0 * w, b0 * w) for X, a0, b0 in (paths if k == 0 else paths[:1])]
                h = tube(sm, f"{name}H{k}", halo_mat(f"{name}HM{k}", color, S, lambda t, g=g: g * halo * power(t), pw), 14)
                for at in ("visible_diffuse", "visible_glossy"):
                    setattr(h, at, False)
                B.visible(h, lambda t: power(t) > .004, S)
                self.halos.append(h)
        if lamp:
            for i in range(5):
                p = P[int((i + .5) / 5 * (len(P) - 1))]
                l = B.point(f"{name}L{i}", p, 0, .35, (.72, .74, 1.0))
                l.visible_glossy = False
                B.track(l.data, "energy", lambda t: 260 * lamp * power(t), S)


def strike(t, at, rise=.10, hold=.15, fall=1.1, floor=0.0):
    """One safe flash: up once, a slow fall, no flicker."""
    if t < at:
        return 0.0
    return max(floor, B.smooth(t, at, at + rise) * (1 - (1 - floor) * B.smooth(t, at + rise + hold, at + rise + hold + fall)))


# ---------- air beads, rain and the blast ----------
def air_mat(name="Air", cool=AIR, hot=HOT, crush=GOLD, emit=.12):
    """A bead of air: blue when cool, orange when hot, gold while it is squeezed (read per bead)."""
    m = B.mat(name, cool, .35, coat=.3)
    N, L = nodes(m)
    b = B.bsdf(m)
    ah, ac = N("ShaderNodeAttribute"), N("ShaderNodeAttribute")
    ah.attribute_type = ac.attribute_type = "INSTANCER"
    ah.attribute_name, ac.attribute_name = "heat", "crush"
    col = mix_(m, step_(m, ah.outputs["Fac"], .30, .60), mix_(m, step_(m, ac.outputs["Fac"], .22, .42), cool, crush), hot)
    L(col, b.inputs["Base Color"])
    L(col, b.inputs["Emission Color"])
    glow = math_(m, "ADD", math_(m, "MULTIPLY", step_(m, ah.outputs["Fac"], .3, .9), .24), math_(m, "MULTIPLY", step_(m, ac.outputs["Fac"], .22, .6), .13))
    L(math_(m, "ADD", glow, emit), b.inputs["Emission Strength"])
    return m


def beads(S, pts, axis, rad, m, R=None, heat=None, fall=None, box_h=9.0, floor=0.0, pulse=None, squeeze=.30, thick=.55, stretch=0.0,
          calm=0.0, name="Beads", sub=2, jitter=.0, grow=None, shadow=False, spread_heat=.5, core=0.0, swell=0.0, lift=0.0):
    """Points shoved outward from `axis` (one axis point per bead) by a blast front at radius R(t).

    Closed form, so any frame renders alone: a bead the front has passed sits between squeeze*... and the front
    (swept up like snow before a plough), and drifts back by `calm`(t) 0..1. pulse(t) = (radius, push, width): a weak
    travelling squeeze that lets every bead return, which is what a sound wave does. fall(t): units fallen so far."""
    n = len(pts)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in pts], [], [])
    r = random.Random(len(pts))
    for nm, ty, dat in (("ax", "FLOAT_VECTOR", axis), ("rad", "FLOAT", rad), ("ph", "FLOAT", [r.uniform(0, 6.28) for _ in pts])):
        at = me.attributes.new(nm, ty, "POINT")
        if ty == "FLOAT":
            at.data.foreach_set("value", dat)
        else:
            at.data.foreach_set("vector", [c for q in dat for c in q])
    ob = B.link(bpy.data.objects.new(name, me))
    ob.visible_shadow = shadow
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    I = ng.interface.new_socket
    I("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    socks = {k: I(k, in_out="INPUT", socket_type="NodeSocketFloat") for k in ("T", "R", "Heat", "Fall", "Calm", "PR", "PA", "PW", "Grow", "Spread")}
    I("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes.new, ng.links.new
    gi, go = N("NodeGroupInput"), N("NodeGroupOutput")
    G = gi.outputs

    def M(op, *a, clamp=False):
        q = N("ShaderNodeMath")
        q.operation, q.use_clamp = op, clamp
        for i, v in enumerate(a):
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                L(v, q.inputs[i])
        return q.outputs[0]

    def V(op, a, b=None, s=None):
        q = N("ShaderNodeVectorMath")
        q.operation = op
        L(a, q.inputs[0])
        if b is not None:
            L(b, q.inputs[1])
        if s is not None:
            if isinstance(s, (int, float)):
                q.inputs["Scale"].default_value = s
            else:
                L(s, q.inputs["Scale"])
        return q.outputs["Value"] if op == "LENGTH" else q.outputs[0]

    def A(nm, ty="FLOAT"):
        q = N("GeometryNodeInputNamedAttribute")
        q.data_type = ty
        q.inputs["Name"].default_value = nm
        return next(o for o in q.outputs if o.enabled)

    def XYZ(z):
        q = N("ShaderNodeCombineXYZ")
        L(z, q.inputs[2])
        return q.outputs[0]
    P = N("GeometryNodeInputPosition").outputs[0]
    d = V("SUBTRACT", P, A("ax", "FLOAT_VECTOR"))
    r0 = M("MAXIMUM", V("LENGTH", d), .0001)
    u = V("NORMALIZE", d)
    Rr = G["R"]
    inside = M("LESS_THAN", r0, Rr)
    # swept: radius r0 in [0, R] lands in [(1 - squeeze) R, R], the innermost beads staying a little behind
    q = M("DIVIDE", r0, M("MAXIMUM", Rr, .0001), clamp=True)
    swept = M("MULTIPLY", Rr, M("ADD", 1 - squeeze, M("MULTIPLY", M("POWER", q, .8), squeeze)))
    far = M("MINIMUM", swept, M("ADD", r0, thick * 4.0))
    if core:                                  # the heated beads spread to fill the space they opened
        isc = M("LESS_THAN", r0, core)
        fill = M("MAXIMUM", r0, M("MULTIPLY", M("MULTIPLY", M("DIVIDE", r0, core), Rr), 1 - squeeze))
        far = M("ADD", M("MULTIPLY", isc, fill), M("MULTIPLY", M("SUBTRACT", 1, isc), far))
    shift = M("MULTIPLY", M("MULTIPLY", M("SUBTRACT", far, r0), inside), M("SUBTRACT", 1, G["Calm"]))
    # a passing pulse: out and back
    x = M("DIVIDE", M("SUBTRACT", r0, G["PR"]), M("MAXIMUM", G["PW"], .001))
    bell = M("EXPONENT", M("MULTIPLY", M("MULTIPLY", x, x), -1))
    dr = M("ADD", shift, M("MULTIPLY", M("MULTIPLY", bell, G["PA"]), M("MULTIPLY", x, -1)))
    wob = M("MULTIPLY", M("SINE", M("ADD", M("MULTIPLY", G["T"], 2.1), A("ph"))), jitter)
    pos = V("ADD", V("ADD", P, V("SCALE", u, s=dr)), V("SCALE", u, s=wob))
    sx = N("ShaderNodeSeparateXYZ")
    L(pos, sx.inputs[0])
    z = M("ADD", M("FLOORED_MODULO", M("SUBTRACT", M("SUBTRACT", sx.outputs[2], G["Fall"]), floor), box_h), floor)
    cx = N("ShaderNodeCombineXYZ")
    L(sx.outputs[0], cx.inputs[0]); L(sx.outputs[1], cx.inputs[1]); L(z if fall else sx.outputs[2], cx.inputs[2])
    # how squeezed and how hot each bead is
    back = M("SUBTRACT", Rr, M("ADD", r0, dr))
    crush = M("MULTIPLY", M("MULTIPLY", inside, M("SUBTRACT", 1, M("DIVIDE", back, M("MAXIMUM", M("MULTIPLY", Rr, squeeze), .05), clamp=True))), M("SUBTRACT", 1, G["Calm"]))
    crush = M("ADD", crush, M("MULTIPLY", bell, M("GREATER_THAN", G["PA"], .0001)), clamp=True)
    hot = M("MULTIPLY", G["Heat"], M("SUBTRACT", 1, M("DIVIDE", r0, G["Spread"]), clamp=True), clamp=True)
    if lift:                                  # squeezed beads heap up into a wall
        L(M("ADD", sx.outputs[2], M("MULTIPLY", M("MULTIPLY", crush, M("MULTIPLY", M("MULTIPLY", M("SUBTRACT", Rr, .55, clamp=True), M("DIVIDE", M("SUBTRACT", Rr, r0), .9, clamp=True)), lift)), M("POWER", M("DIVIDE", A("ph"), 6.28), 2.2))), cx.inputs[2])
    sp = N("GeometryNodeSetPosition")
    st = None
    geo = G["Geometry"]
    for nm, v in (("heat", hot), ("crush", crush)):
        st = N("GeometryNodeStoreNamedAttribute")
        st.data_type, st.domain = "FLOAT", "POINT"
        st.inputs["Name"].default_value = nm
        L(geo, st.inputs["Geometry"])
        L(v, next(i for i in st.inputs if i.name == "Value" and i.enabled))
        geo = st.outputs[0]
    L(geo, sp.inputs["Geometry"])
    L(cx.outputs[0], sp.inputs["Position"])
    m2p = N("GeometryNodeMeshToPoints")
    L(sp.outputs[0], m2p.inputs["Mesh"])
    ico = N("GeometryNodeMeshIcoSphere")
    ico.inputs["Radius"].default_value, ico.inputs["Subdivisions"].default_value = 1, sub
    ss, sm = N("GeometryNodeSetShadeSmooth"), N("GeometryNodeSetMaterial")
    L(ico.outputs[0], ss.inputs[0]); L(ss.outputs[0], sm.inputs[0])
    sm.inputs["Material"].default_value = m
    rd = M("MULTIPLY", A("rad"), G["Grow"])
    rd = M("MULTIPLY", rd, M("SUBTRACT", 1, M("MULTIPLY", crush, .20)))      # squeezed beads need room to stay separate
    if swell:
        rd = M("MULTIPLY", rd, M("ADD", 1, M("MULTIPLY", hot, swell)))
    sc = N("ShaderNodeCombineXYZ")
    L(rd, sc.inputs[0]); L(rd, sc.inputs[1]); L(M("MULTIPLY", rd, 1 + stretch), sc.inputs[2])
    iop = N("GeometryNodeInstanceOnPoints")
    L(m2p.outputs[0], iop.inputs["Points"]); L(sm.outputs[0], iop.inputs["Instance"]); L(sc.outputs[0], iop.inputs["Scale"])
    L(iop.outputs[0], go.inputs[0])
    md = ob.modifiers.new(name, "NODES")
    md.node_group = ng
    pl = pulse or (lambda t: (0, 0, 1))
    fns = {"T": lambda t: t, "R": R or (lambda t: 0.0), "Heat": heat or (lambda t: 0.0), "Fall": fall or (lambda t: 0.0),
           "Calm": calm if callable(calm) else (lambda t: calm), "PR": lambda t: pl(t)[0], "PA": lambda t: pl(t)[1], "PW": lambda t: pl(t)[2],
           "Grow": grow or (lambda t: 1.0), "Spread": spread_heat if callable(spread_heat) else (lambda t: spread_heat)}
    for k, f in fns.items():
        B.track(getattr(md.properties.inputs, socks[k].identifier), "value", f, S)
    return ob


def at_height(P, z):
    """The point of the bolt path P nearest height z."""
    return min(P, key=lambda p: abs(p.z - z))


def rain(S, P=None, n=2600, seed=3, x=(-7, 7), y=(-4, 8), h=9.0, R=None, speed=.35, size=(.010, .017), stretch=3.5, squeeze=.35, calm=0.0, light=.5, name="Rain", sub=1):
    """Raindrops, nearly still in slow motion (speed = units a second); the blast throws them outward."""
    r = random.Random(seed)
    pts = [Vector((r.uniform(*x), r.uniform(*y), r.uniform(0, h))) for _ in range(n)]
    P = P or [Vector((*HIT, k * .1)) for k in range(90)]
    ax = []
    for p in pts:
        a = at_height(P, p.z)
        ax.append((a.x, a.y, p.z))
    m = B.mat(name + "M", (.62, .76, 1), .08, coat=1, emit=(.60, .74, 1), emit_strength=light)
    return beads(S, pts, ax, [r.uniform(*size) for _ in pts], m, R=R, fall=lambda t: speed * t, box_h=h, stretch=stretch, squeeze=squeeze,
                 calm=calm, name=name, sub=sub)


def shell_mat(name, color, S, fn, edge=3.0, fill=.0):
    """The pressure wave: a clear skin that shows where you look along it (its rim)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    N, L = nodes(m)
    lw, e, tr, ad, o = N("ShaderNodeLayerWeight"), N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeAddShader"), N("ShaderNodeOutputMaterial")
    lw.inputs["Blend"].default_value = .5
    k = math_(m, "ADD", math_(m, "POWER", lw.outputs["Facing"], edge), fill)
    e.inputs["Color"].default_value = (*color, 1)
    L(math_(m, "MULTIPLY", k, value(m, S, fn)), e.inputs["Strength"])
    L(tr.outputs[0], ad.inputs[0]); L(e.outputs[0], ad.inputs[1]); L(ad.outputs[0], o.inputs["Surface"])
    return m


def shell(S, P, R, bright, color=GOLD, edge=4.0, fill=.006, name="Shell", sides=96, smooth=7, z0=None, z1=None, wobble=.025):
    """The blast front around the whole bolt: a tube whose radius is R(t) (a shape key)."""
    Q = [p.copy() for p in P[::4]] + [P[-1].copy()]
    for _ in range(smooth):
        Q = [Q[0]] + [(a + b * 2 + c) / 4 for a, b, c in zip(Q, Q[1:], Q[2:])] + [Q[-1]]
    if z0 is not None:
        Q = [q for q in Q if z0 <= q.z <= z1]
    vs, out, fs = [], [], []
    for i, p in enumerate(Q):
        for k in range(sides):
            a = 2 * pi * k / sides
            d = Vector((cos(a), sin(a), 0))
            g = 1 + wobble * noise.noise(Vector((cos(a) * 1.3, sin(a) * 1.3, p.z * .5)))
            vs.append(p + d * .001)
            out.append(p + d * g)
    for i in range(len(Q) - 1):
        for k in range(sides):
            A, C = i * sides + k, i * sides + (k + 1) % sides
            fs.append((A, A + sides, C + sides, C))
    ob = B.mesh(name, vs, fs, shell_mat(name + "M", color, S, bright, edge, fill))
    ob.shape_key_add(name="Basis")
    sk = ob.shape_key_add(name="Out")
    for v, c in zip(sk.data, out):
        v.co = c
    sk.slider_max = 10
    B.track(sk, "value", R, S)
    for at in ("visible_shadow", "visible_diffuse", "visible_glossy"):
        setattr(ob, at, False)
    return ob


def ring(S, at, R, bright, color=GOLD, width=.05, name="Ring", n=160, hug=True, power=1.6):
    """A flat gold ring running over the land: the wave's foot. It hugs the ground."""
    vs, outk, fs = [], [], []
    ob = None
    keys = [B.clamp(k / 8) for k in range(9)]
    RM = max(R(f / B.FPS) for f in range(S.n + 1))
    prof = [(-1.0, 0.0), (-.5, .5), (0, 1.0), (.5, .5), (1.0, 0.0)]

    def co(rad):
        res = []
        for w, hh in prof:
            for k in range(n):
                a = 2 * pi * k / n
                q = max(.001, rad + w * width * min(1, rad / .3 + .2))
                x, y = at[0] + q * cos(a), at[1] + q * sin(a)
                z = (ground(x, y) if hug else at[2]) + .015 + hh * width * .55
                res.append((x, y, z))
        return res
    vs = co(0)
    for i in range(len(prof) - 1):
        for k in range(n):
            A, C = i * n + k, i * n + (k + 1) % n
            fs.append((A, A + n, C + n, C))
    ob = B.mesh(name, vs, fs, halo_mat(name + "M", color, S, bright, power))
    ob.shape_key_add(name="Basis")
    ks = []
    for j, q in enumerate(keys[1:], 1):
        sk = ob.shape_key_add(name=f"K{j}")
        for v, c in zip(sk.data, co(RM * q)):
            v.co = c
        ks.append(sk)
    for j, sk in enumerate(ks, 1):
        B.track(sk, "value", lambda t, j=j: max(0, 1 - abs(R(t) / max(1e-6, RM) * 8 - j)), S)
    for a in ("visible_shadow", "visible_glossy"):
        setattr(ob, a, False)
    return ob


# ---------- glow ----------
def bloom(S, size=.5, strength=.5, threshold=1.5):
    """Lens glow from the real light values, before AgX (compositor Fog Glow)."""
    s = bpy.context.scene
    ng = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
    s.compositing_node_group = ng
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N, L = ng.nodes.new, ng.links.new
    rl, gl, go = N("CompositorNodeRLayers"), N("CompositorNodeGlare"), N("NodeGroupOutput")
    gl.inputs["Type"].default_value = "Bloom"
    for k, v in (("Threshold", threshold), ("Strength", strength), ("Size", size), ("Smoothness", .6)):
        gl.inputs[k].default_value = v
    L(rl.outputs["Image"], gl.inputs["Image"])
    L(gl.outputs["Image"], go.inputs[0])
    s.render.use_compositing = True


# ---------- weather light ----------
def dusk(S, power=1.0, moon=1.0):
    """Blue storm dusk with a warm strip at the horizon; a cool key from front left so the land always reads."""
    B.world((.16, .14, .17), .55 * power, (.018, .040, .095))
    B.sun("Moon", (.55, .72, -.75), 1.15 * moon, 6, (.62, .76, 1.0))
    r = B.area("Rim", (-6, 13, 7), (0, 2, 1), 900 * moon, 2.0, (1, .60, .32), 9)
    r.visible_glossy = False


UP = -.07


def cam(S, fn, lens=50, fstop=None, focus=None, win=0.0, wout=0.0, shift=UP, shake=0.0):
    """B.camera plus the kit's whips: win / wout = radians swept in the first / last 0.11 s."""
    def f(t):
        r = fn(t)
        loc, tgt = Vector(r[0]), Vector(r[1])
        a = 0
        if win:
            a += .4 * win * (1 - B.out(t, 0, .13, 2))
        if wout:
            k = B.clamp((t - (S.dur - .11)) / .11)
            a += .4 * wout * k * k
        v = Quaternion((0, 0, 1), a) @ (tgt - loc)
        return (loc, loc + v) + tuple(r[2:])
    c = B.camera(f, S, lens, fstop, focus, shake)
    c.data.shift_y = shift
    return c


def orbit(c, r, a, el):
    """Point at radius r, azimuth a degrees (0 = in front, -y), elevation el degrees around c."""
    a, el = math.radians(a), math.radians(el)
    return (c[0] + r * sin(a) * cos(el), c[1] - r * cos(a) * cos(el), c[2] + r * sin(el))


# ---------- the meadow: 1 unit = 1 m, so the bolt can be truly inches wide ----------
def meadow_z(x, y):
    return noise.noise(Vector((x * .25, y * .25, 1.7))) * .28 + noise.noise(Vector((x * .9, y * .9, 4.2))) * .05 + .10 * B.smooth(y, 4, 16) * (y - 4) * .3 \
        - .16 * math.exp(-((x + .75) ** 2 / .75 + (y - .35) ** 2 / .30))          # a dip that holds the puddle


def blades(n, zf, area, seed=1, h=(.09, .24), w=.008, mat_=None, clear=None, name="Blades", dense=2.0):
    """One mesh of bent grass blades, denser toward the camera. area = (x0, x1, y0, y1)."""
    import numpy as np
    r = np.random.default_rng(seed)
    x = r.uniform(area[0], area[1], n)
    y = area[2] + (area[3] - area[2]) * r.random(n) ** dense
    keep = np.ones(n, bool)
    if clear:
        keep = np.array([not clear(a, b) for a, b in zip(x, y)])
    x, y = x[keep], y[keep]
    n = len(x)
    z = np.array([zf(a, b) for a, b in zip(x, y)]) - .01
    clump = np.array([noise.noise(Vector((a * 1.7, b * 1.7, 7))) for a, b in zip(x, y)])
    H = r.uniform(*h, n) * (1 + .7 * clump)
    a = r.uniform(0, 2 * np.pi, n)
    bend = r.uniform(.15, .75, n) * H
    ba = r.normal(.6, 1.0, n)
    ww = w * r.uniform(.7, 1.4, n)
    V = []
    for k, (s, wk) in enumerate(((0, 1), (.4, .85), (.75, .5), (1, 0))):
        cx, cy, cz = x + np.cos(ba) * bend * s ** 2, y + np.sin(ba) * bend * s ** 2, z + H * s * (1 - .12 * s)
        if wk:
            V.append(np.stack([cx - np.cos(a) * ww * wk, cy - np.sin(a) * ww * wk, cz], 1))
            V.append(np.stack([cx + np.cos(a) * ww * wk, cy + np.sin(a) * ww * wk, cz], 1))
        else:
            V.append(np.stack([cx, cy, cz], 1))
    co = np.stack(V, 1).reshape(-1, 3)
    b = np.arange(n)[:, None] * 7
    quads = np.concatenate([b + np.array([[0, 1, 3, 2]]), b + np.array([[2, 3, 5, 4]])])
    tris = b + np.array([[4, 5, 6]])
    me = bpy.data.meshes.new(name)
    loops = np.concatenate([quads.ravel(), tris.ravel()])
    me.vertices.add(len(co)); me.loops.add(len(loops)); me.polygons.add(len(quads) + len(tris))
    me.vertices.foreach_set("co", co.ravel())
    me.loops.foreach_set("vertex_index", loops)
    st = np.concatenate([np.arange(len(quads)) * 4, len(quads) * 4 + np.arange(len(tris)) * 3])
    me.polygons.foreach_set("loop_start", st)
    me.polygons.foreach_set("use_smooth", np.ones(len(st), bool))
    me.update(calc_edges=True)
    if mat_ is None:
        mat_ = B.mat(name + "M", (.045, .135, .045), .38, noise=(1.4, (.11, .19, .05), .9), spec=.5)
        B.bsdf(mat_).inputs["Transmission Weight"].default_value = 0
    me.materials.append(mat_)
    return B.link(bpy.data.objects.new(name, me))


def post(m, x, y, zf, h=1.15, r=.055, lean=(0, 0)):
    o = B.prim("cylinder", "Post", m, (x, y, zf(x, y) + h / 2 - .1), radius=r, depth=h, vertices=28)
    o.rotation_euler = (lean[0], lean[1], x * 3)
    B.bevel(o, .012, 3)
    return o


def wood():
    m = B.mat("Wood", (.20, .125, .075), .62, bump=(30, .9), noise=(9, (.095, .06, .04), .9), spec=.4)
    nt = m.node_tree                                   # stretch the grain along the post
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 1, .10)
    for l in list(tc.outputs["Object"].links):
        to = l.to_socket
        nt.links.remove(l)
        nt.links.new(mp.outputs[0], to)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    return m


def fence(zf, y=.55, xs=(-2.9, -1.55, .42, 1.9, 3.4)):
    m = wood()
    for i, x in enumerate(xs):
        post(m, x, y + .04 * sin(x * 4), zf, 1.2 + .08 * sin(i * 5), .062, (.03 * sin(i * 3), .05 * sin(i * 7)))
    for a, b in zip(xs, xs[1:]):
        for hh in (.42, .78):
            p, q = Vector((a, y - .06, zf(a, y) + hh)), Vector((b, y - .06, zf(b, y) + hh - .03))
            o = B.prim("cylinder", "Rail", m, (p + q) / 2, radius=.034, depth=(q - p).length + .16, vertices=20)
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = (q - p).to_track_quat("Z", "Y")
            B.bevel(o, .01, 2)


MHIT = (.06, .62)


def meadow(S, grass=52000, puddle=True, trees=True, fenced=True):
    """Wet grass, a fence, a puddle and dark pines; everything life size."""
    n, size = 170, 40
    vs, fs = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            v = (j / n) ** 1.8
            x, y = (i / n * 2 - 1) * (5 + 34 * v), -5 + v * size
            vs.append((x, y, meadow_z(x, y)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            fs.append((a, a + 1, a + n + 2, a + n + 1))
    B.mesh("Soil", vs, fs, B.mat("SoilM", (.020, .050, .026), .55, noise=(2, (.035, .075, .03), .9), bump=(22, .7)))
    pz = meadow_z(-.75, .35) + .075
    wet = lambda x, y: puddle and meadow_z(x, y) < pz + .012 and math.hypot((x + .75) / 1.2, (y - .35) / .9) < 1
    if grass:
        blades(grass, meadow_z, (-4.6, 4.6, -4.2, 11), clear=lambda x, y: wet(x, y) or math.hypot(x - MHIT[0], y - MHIT[1]) < .05)
    if puddle:
        B.prim("circle", "Puddle", B.mat("PuddleM", (.004, .010, .020), .03, spec=.9, bump=(3, .012)), (-.75, .35, pz), radius=1.25, vertices=64, fill_type="NGON")
    if fenced:
        fence(meadow_z)
    if trees:
        r = random.Random(6)
        for i in range(60):
            x, y = r.uniform(-24, 24), r.uniform(15, 31)
            s = r.uniform(2.6, 4.6)
            o = B.link(bpy.data.objects.new("Pine", pine_mesh()))
            o.location, o.scale, o.rotation_euler = (x, y, meadow_z(x, y) - .1), (s, s, s * r.uniform(.95, 1.25)), (0, 0, r.uniform(0, 6))


def meadow_bolt(S, power=lambda t: 1.0, r=.026, top=15, seed=23, strength=30, lamp=.16, halo=.8, **k):
    """The life-size strike: about 2 inches of hot core beside a 5-inch fence post."""
    return Bolt(S, power, (1.0, 1.6, top), (*MHIT, meadow_z(*MHIT) - .02), seed, r, 8, lamp, strength, .055, halo=halo, **k)


# ---------- the valley: miles of hills seen from the farmhouse ----------
def valley_z(x, y):
    d = math.hypot(x + .9, y)
    near = B.smooth(d, 1.6, 6)
    hills = 1.9 * noise.noise(Vector((x * .085, y * .085, 2.0))) + .5 * noise.noise(Vector((x * .24, y * .24, 8.0)))
    drop = -2.6 * B.smooth(y, 1.5, 12) + 3.5 * B.smooth(y, 38, 70)
    river = -.55 * math.exp(-((y - 19 - 3.2 * sin(x * .14)) / 1.5) ** 2)
    return near * (hills + river) + drop


def haze(m, color=(.030, .048, .085), d0=10, d1=90, top=.85):
    """Distance haze inside the material: depth for almost no render time."""
    N, L = nodes(m)
    o = out_node(m)
    s = o.inputs["Surface"].links[0].from_socket
    cd, e, mx = N("ShaderNodeCameraData"), N("ShaderNodeEmission"), N("ShaderNodeMixShader")
    e.inputs["Color"].default_value = (*color, 1)
    L(step_(m, cd.outputs["View Distance"], d0, d1, 0, top), mx.inputs[0])
    L(s, mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs["Surface"])
    return m


def valley(S, trees=420, lights=44, seed=4, push=None, tk=1.0, clear=None):
    n = 220
    vs, fs = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            v = (j / n) ** 1.6
            x, y = (i / n * 2 - 1) * (9 + 62 * v), -7 + v * 92
            vs.append((x, y, valley_z(x, y)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            fs.append((a, a + 1, a + n + 2, a + n + 1))
    g = haze(B.mat("VGrass", (.030, .090, .050), .8, noise=(.5, (.06, .13, .05), .9), bump=(5, .5), spec=.25))
    B.mesh("Valley", vs, fs, g)
    w = B.prim("plane", "River", haze(B.mat("RiverM", (.01, .03, .06), .08, spec=.9, bump=(2, .04))), (0, 19, -2.95), size=1)
    w.scale = (150, 12, 1)
    r = random.Random(seed)
    pm = pine_mesh()
    if not B.CACHE.get("hz"):
        for m in pm.materials:
            haze(m)
        B.CACHE["hz"] = 1
    for i in range(trees):
        y = 3 + 62 * r.random() ** 1.5
        x = r.uniform(-1, 1) * (3 + y * .62)
        if valley_z(x, y) < -2.75 or math.hypot(x + .9, y) < 3.4 or abs(y - 19 - 3.2 * sin(x * .14)) < 2.4 or noise.noise(Vector((x * .2, y * .2, 3))) < -.12:
            continue
        s = r.uniform(.5, .95) * tk
        o = B.link(bpy.data.objects.new("Pine", pm))
        o.location, o.scale, o.rotation_euler = (x, y, valley_z(x, y) - .03), (s, s, s * r.uniform(.9, 1.25)), (0, 0, r.uniform(0, 6))
    wl = B.emission("FarWin", (1, .55, .2), 7)
    wm = haze(B.mat("FarWall", (.42, .38, .34), .7))
    rm = haze(B.mat("FarRoof", (.26, .06, .05), .7))
    for i in range(lights):                           # farmhouses far away, so the distance has a size
        c = r.choice([(-6, 13), (7, 25), (-9, 30), (4, 34), (12, 15), (-3, 25)])
        x, y = c[0] + r.gauss(0, 1.9), c[1] + r.gauss(0, 1.5)
        if abs(y - 19 - 3.2 * sin(x * .14)) < 2.0 or (clear and math.hypot(x - clear[0], y - clear[1]) < 1.6):
            continue
        z = valley_z(x, y)
        if min(valley_z(x + i, y + j) for i in (-.4, .4) for j in (-.4, .4)) < -2.75:
            continue
        b = box("FH", wm, (x, y, z + .13), (.40, .32, .30), .01)
        ro = B.mesh("FR", [(x - .24, y - .2, z + .27), (x - .24, y + .2, z + .27), (x - .24, y, z + .47), (x + .24, y - .2, z + .27), (x + .24, y + .2, z + .27), (x + .24, y, z + .47)],
                    [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (2, 1, 4, 5)], rm, False)
        for dx in (-.1, .1):
            B.prim("cube", "FW", wl, (x + dx, y - .165, z + .16), size=1).scale = (.08, .02, .09)


def front(S, at, R, bright, zf, color=GOLD, width=.5, height=1.2, name="Front", n=260, power=1.4, arc=None):
    """The wave crossing the land: a soft standing curtain of light that follows the hills. R(t) is its radius."""
    import numpy as np
    K = 14
    RM = max(R(f / B.FPS) for f in range(-1, S.n + 2))
    rows = [(0, 0.0), (0, .25), (0, .6), (0, 1.0)]
    vs, fs, cols = [], [], []
    a0, a1 = arc or (0, 2 * pi)

    def co(rad):
        res = []
        for _, hh in rows:
            for k in range(n + 1):
                a = a0 + (a1 - a0) * k / n
                x, y = at[0] + max(.01, rad) * cos(a), at[1] + max(.01, rad) * sin(a)
                res.append((x, y, zf(x, y) - .05 + hh * height))
        return res
    for i in range(len(rows) - 1):
        for k in range(n):
            A = i * (n + 1) + k
            fs.append((A, A + 1, A + n + 2, A + n + 1))
    m = bpy.data.materials.new(name + "M")
    m.use_nodes = True
    m.node_tree.nodes.clear()
    N, L = nodes(m)
    at_, e, tr, ad, o = N("ShaderNodeAttribute"), N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeAddShader"), N("ShaderNodeOutputMaterial")
    at_.attribute_name = "up"
    e.inputs["Color"].default_value = (*color, 1)
    k_ = math_(m, "POWER", math_(m, "SUBTRACT", 1, at_.outputs["Fac"]), 2.2)
    L(math_(m, "MULTIPLY", k_, value(m, S, bright)), e.inputs["Strength"])
    L(tr.outputs[0], ad.inputs[0]); L(e.outputs[0], ad.inputs[1]); L(ad.outputs[0], o.inputs["Surface"])
    ob = B.mesh(name, co(0), fs, m)
    at2 = ob.data.attributes.new("up", "FLOAT", "POINT")
    at2.data.foreach_set("value", [hh for _, hh in rows for _ in range(n + 1)])
    ob.shape_key_add(name="Basis")
    for j in range(1, K + 1):
        sk = ob.shape_key_add(name=f"K{j}")
        sk.data.foreach_set("co", np.array(co(RM * j / K)).ravel())
        B.track(sk, "value", lambda t, j=j: max(0, 1 - abs(R(t) / max(1e-6, RM) * K - j)), S)
    for a in ("visible_shadow", "visible_glossy"):
        setattr(ob, a, False)
    return ob


# ---------- the close-up of the air ----------
def studio(S, power=1.0):
    """Deep blue storm dark for the enlarged beads, with a clean key and a violet rim."""
    B.world((.030, .045, .085), .8, (.008, .016, .045))
    for l in (B.area("Key", (-4, -5, 6), (0, 0, 0), 640 * power, 2.0, (1, .96, .90)), B.area("RimL", (4, 4.5, 3), (0, 0, 0), 620 * power, 1.2, (.70, .72, 1), 4)):
        l.visible_glossy = False


def field(g, inside, lo, hi, seed=1, jit=.30):
    """Evenly packed points (offset rows, a little jitter) in a box, kept where inside(x, y, z)."""
    r = random.Random(seed)
    P, k, z = [], 0, lo[2]
    while z <= hi[2]:
        y, j = lo[1], 0
        while y <= hi[1]:
            x = lo[0] + (g / 2 if (j + k) % 2 else 0)
            while x <= hi[0]:
                p = Vector((x + r.uniform(-1, 1) * g * jit, y + r.uniform(-1, 1) * g * jit, z + r.uniform(-1, 1) * g * jit))
                if inside(*p):
                    P.append(p)
                x += g
            y += g * .87
            j += 1
        z += g * .82
        k += 1
    return P


def sizes(n, r, seed=2, v=.14):
    q = random.Random(seed)
    return [r * q.uniform(1 - v, 1 + v) for _ in range(n)]


def arrow(m, L_=.6, w=.06, name="Arrow"):
    """A solid arrow along +X from the origin."""
    h = .34 * L_
    P = [(0, -w), (L_ - h, -w), (L_ - h, -w * 2.4), (L_, 0), (L_ - h, w * 2.4), (L_ - h, w), (0, w)]
    n, d = len(P), w * .7
    vs = [(x, y, z) for z in (-d, d) for x, y in P]
    fs = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    o = B.mesh(name, vs, fs, m, False)
    B.bevel(o, w * .25, 3)
    return o


def lathe(prof, m, name, n=96):
    """prof: [(r, z)] spun around Z."""
    vs = [(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), z) for r, z in prof for k in range(n)]
    fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]
    return B.mesh(name, vs, fs, m)


def wire(P, r, m, S=None, grow=None, name="Wire"):
    """A round line through P; grow(t) 0..1 draws it."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, 4, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(P) - 1)
    for q, p in zip(sp.points, P):
        q.co = (*p, 1)
    cu.materials.append(m)
    cu.bevel_factor_mapping_end = "SPLINE"
    o = B.link(bpy.data.objects.new(name, cu))
    if grow:
        B.track(cu, "bevel_factor_end", lambda t: max(.0005, min(1, grow(t))), S)
    for a in ("visible_shadow", "visible_glossy"):
        setattr(o, a, False)
    return o


def crescent(S, src, to, R, bright, half=32, w=.045, name="Cres"):
    """A short curved piece of the wave travelling from src toward `to`."""
    src, d = Vector(src), (Vector(to) - Vector(src)).normalized()
    up = Vector((0, 1, 0)).cross(d).normalized()
    P = [d * cos(math.radians(a)) + up * sin(math.radians(a)) for a in [half * (i / 16 - 1) for i in range(33)]]
    n = len(P)
    sk = []
    o = tube([(P, 1, 1)], name, halo_mat(name + "M", GOLD, S, bright, 1.2), 12)
    me = o.data
    RM = max(R(f / B.FPS) for f in range(S.n + 1))
    rr = [w * (1 - .75 * abs(i / (n - 1) * 2 - 1) ** 2) for i in range(n)]
    off = [(v.co - P[i // 12]) * rr[i // 12] for i, v in enumerate(me.vertices)]
    for i, v in enumerate(me.vertices):
        v.co = off[i]
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="Out")
    k.slider_max = 1
    for i, v in enumerate(k.data):
        v.co = off[i] + P[i // 12] * RM
    o.location = src
    B.track(k, "value", lambda t: B.clamp(R(t) / RM), S)
    o.visible_glossy = False
    return o


def bars(S, cx, y, z, w, f, t0, t1, n=34, top=1.0):
    """The sound as a row of gold bars, left to right, like a voice message: tall = loud."""
    m = B.emission("BarM", (1, .50, .03), 2.2)
    g = w / n
    for i in range(n):
        u = (i + .5) / n
        h = max(g * .55, top * f(u))
        o = B.prim("cube", "Bar", m, (cx - w / 2 + w * u, y, z), size=1, smooth_shade=False)
        o.scale = (g * .55, g * .55, 1)
        bpy.ops.object.transform_apply(location=False, scale=True, rotation=False)
        a = t0 + (t1 - t0) * u
        B.track(o, "scale", lambda t, a=a, h=h: (1, 1, max(.001, h * B.out(t, a, a + .12, 3))), S)
        o.visible_shadow = o.visible_glossy = False


def sparks(S, at, n=46, seed=5, t0=-.5, slow=.30, color=(.80, .80, 1.0), r=(.004, .009), v=(1.1, 3.4)):
    """Droplets and grit thrown up where the bolt lands, in slow motion."""
    q = random.Random(seed)
    m = B.emission("SparkM", color, 9)
    for i in range(n):
        a, el, sp = q.uniform(0, 2 * pi), q.uniform(.5, 1.45), q.uniform(*v)
        vx, vy, vz = sp * cos(el) * cos(a), sp * cos(el) * sin(a), sp * sin(el)
        o = B.prim("uv_sphere", "Sp", m, at, radius=q.uniform(*r), segments=10, ring_count=6)
        o.visible_shadow = False
        B.track(o, "location", lambda t: (at[0] + vx * (t - t0) * slow, at[1] + vy * (t - t0) * slow, at[2] + vz * (t - t0) * slow - 4.9 * ((t - t0) * slow) ** 2), S)
