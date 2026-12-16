"""The popcorn kernel, its cutaway and its burst. 1 unit = about 8 mm (a kernel is 1 unit tall).

Kernel axis is +Z (wide dome up, tip cap down); the cutaway faces -Y (towards the camera).
"""
import math
import os
import random
import sys

import bpy
import bmesh
from mathutils import Vector, noise, Quaternion

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../lab/blender-science-run"))
import bsci as B

KNOTS = [(0, 0), (.02, .07), (.09, .118), (.2, .2), (.38, .335), (.56, .412), (.72, .415), (.86, .335), (.95, .2), (1, 0)]
DEPTH = .74     # y squash
HULL = .034     # drawn thicker than life so it reads on a phone (real: about 0.1 mm of 8 mm)


def radius(v):
    """Catmull-Rom on r squared: it falls to 0 in a straight line at both ends, so tip and crown are round with no ring."""
    v = min(1, max(0, v))
    K = [(x, y * y) for x, y in KNOTS]
    i = next(i for i in range(len(K) - 1) if v <= K[i + 1][0])
    h = K[i + 1][0] - K[i][0]

    def slope(j):
        a, b = K[max(0, j - 1)], K[min(len(K) - 1, j + 1)]
        return (b[1] - a[1]) / (b[0] - a[0]) * h
    k = (v - K[i][0]) / h
    q = (2*k**3 - 3*k*k + 1) * K[i][1] + (k**3 - 2*k*k + k) * slope(i) + (3*k*k - 2*k**3) * K[i + 1][1] + (k**3 - k*k) * slope(i + 1)
    return math.sqrt(max(0, q))


def surf(v, a, inset=0.0):
    """Surface point at height v (0 tip - 1 dome), angle a (0 = +X, 90 deg = +Y back), pulled in by inset."""
    v = .5 - .5 * math.cos(math.pi * v)
    r = max(0, radius(v) - inset)
    z = (v - .5) * (1 - 2.0 * inset)
    n = noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, v * 2.2 + 4))) * .035
    r *= 1 + n
    z -= .008 * math.exp(-(r / .2) ** 2) * (1 if v > .8 else 0)     # small dent on the crown
    return Vector((r * math.cos(a), r * math.sin(a) * DEPTH, z))


NV, NA = 96, 144


def shell(name, material, a0=0.0, a1=2 * math.pi, inset=0.0, nv=NV, na=NA):
    closed = abs(a1 - a0 - 2 * math.pi) < 1e-6
    cols = na if closed else na // 2 + 1
    den = na if closed else na // 2
    vs = [surf(i / nv, a0 + (a1 - a0) * j / den, inset) for i in range(nv + 1) for j in range(cols)]
    fs = []
    for i in range(nv):
        for j in range(cols if closed else cols - 1):
            k = (j + 1) % cols
            fs.append((i * cols + j, i * cols + k, (i + 1) * cols + k, (i + 1) * cols + j))
    return B.mesh(name, vs, fs, material)


def section(name, material, inset0, inset1, y=0.0, nv=NV):
    """Flat ring on the cut plane between two insets (inset1 None = filled)."""
    def outline(ins):
        left = [surf(i / nv, math.pi, ins) for i in range(nv + 1)]
        right = [surf(i / nv, 0, ins) for i in range(nv, -1, -1)]
        return [Vector((p.x, y, p.z)) for p in right + left]
    o = outline(inset0)
    n = len(o)
    if inset1 is None:
        c = Vector((0, y, .05))
        return B.mesh(name, o + [c], [(i, (i + 1) % n, n) for i in range(n)], material, False)
    q = outline(inset1)
    return B.mesh(name, o + q, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], material, False)


# ---------- materials ----------
def hull_mat(name="Hull", trans=.0):
    m = B.mat(name, (.62, .17, .008), .22, coat=.9, sss=.25, sss_radius=(1, .35, .05), sss_scale=.08,
              noise=(3.2, (.85, .34, .025), .9), trans=trans, ior=1.45)
    # pale tip cap: mix towards cream below z = -0.38
    nt = m.node_tree
    b = B.bsdf(m)
    src = b.inputs["Base Color"].links[0].from_socket
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -.36, -.46
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs["B"].default_value = (.86, .66, .36, 1)
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(src, mx.inputs["A"])
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    return m


def starch_mat(name="Starch"):
    """Cut face of the starchy middle: creamy, grainy, light goes into it."""
    return B.mat(name, (.98, .78, .42), .55, sss=.6, sss_radius=(1, .6, .3), sss_scale=.05,
                 noise=(26, (.92, .62, .25), .55), bump=(60, .25), fast_sss=True)


def foam_mat(name="Foam"):
    """Cream, with butter-yellow in the creases (Cycles 'pointiness')."""
    m = B.mat(name, (.88, .80, .62), .6, sss=.8, sss_radius=(1, .65, .32), sss_scale=.06, bump=(30, .35), fast_sss=True)
    nt = m.node_tree
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .40, .53
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs["A"].default_value, mx.inputs["B"].default_value = (.72, .42, .10, 1), (.90, .82, .64, 1)
    nt.links.new(geo.outputs["Pointiness"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], B.bsdf(m).inputs["Base Color"])
    return m


# ---------- foam flake (geometry nodes: points -> volume -> mesh) ----------
def flake_layout(seed, lobes=34, spread=1.0, first=(0, -.35, 1)):
    """Targets for the starch lobes: wings of overlapping puffs like a 'butterfly' flake, each big puff carrying
    small ones. About twice the kernel's width when grown (F14). `first`: the side that tears open first."""
    r = random.Random(seed)
    first = Vector(first).normalized()
    wings = []
    for i in range(7):
        a = i / 7 * 2 * math.pi + r.uniform(-.3, .3)
        e = r.uniform(-.5, .95)
        wings.append((Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e) * .85, math.sin(e))), r.uniform(.5, .74)))
    out = [(Vector((0, 0, .02)), .30, 0.0, Vector((0, 0, 1)))]

    def add(p, rad, extra=0.0):
        d = p.normalized()
        lag = .32 * (1 - d.dot(first)) / 2 + .22 * min(1, p.length) + extra + r.uniform(0, .06)
        out.append((p, rad, lag, d))
    for i in range(lobes):
        d, ln = wings[i % len(wings)]
        k = r.uniform(.3, 1.0)
        p = (d * ln * k + Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))) * .11) * spread
        rad = r.uniform(.13, .235) * spread
        add(p, rad)
        for _ in range(3):
            q = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
            add(p + (q + p.normalized() * .5) * rad * .85, rad * r.uniform(.35, .55), .07)
    # bridge every lobe that touches nothing back to the body, so no crumb floats loose
    todo, done = out[1:], out[:1]
    while todo:
        gap, x, y = min((((x[0] - y[0]).length - .78 * (x[1] + y[1]), x, y) for x in todo for y in done), key=lambda q: q[0])
        todo = [q for q in todo if q is not x]
        done.append(x)
        if gap > 0:
            m = x[0].lerp(y[0], .5)
            b = (m, max(.1, (x[0] - y[0]).length * .42), (x[2] + y[2]) / 2, m.normalized())
            done.append(b)
    return done


def grow(g, lag):
    """The same easing as the node tree in foam()."""
    x = min(1, max(0, (g * 1.5 - lag) / .75))
    return 1 - (1 - x) ** 3


def flake_reach(layout, g, d):
    """Distance from the centre to the foam's surface along unit vector d at growth g (farthest lobe hit)."""
    best = 0
    for p, rad, lag, _ in layout:
        e = grow(g, lag)
        c, q = p * (.07 + .93 * e), rad * (.14 + .86 * e)
        b = c.dot(d)
        disc = b * b - c.length_squared + q * q
        if disc > 0 and b + math.sqrt(disc) > best:
            best = b + math.sqrt(disc)
    return best


def ride(pieces, layout, g, S, seed=2, slack=.0):
    """Hull pieces carried outward on the foam, turning a little: they stay stuck to the flake, as in life."""
    r = random.Random(seed)
    for ob, c, n in pieces:
        d, c0 = c.normalized(), c.length
        ax = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        ang = r.uniform(.5, 1.25) * r.choice((-1, 1))
        ob.rotation_mode = "QUATERNION"
        end = max(c0, flake_reach(layout, 9, d) * .97)
        last = [c0]

        def loc(t):
            last[0] = max(c0, flake_reach(layout, g(t), d) * .985 + slack)
            return c * (last[0] / c0)
        B.track(ob, "location", loc, S)
        B.track(ob, "rotation_quaternion",
                lambda t: Quaternion(ax, ang * B.clamp((max(c0, flake_reach(layout, g(t), d)) - c0) / max(.08, end - c0))), S)


def foam(name, layout, material, g, S, voxel=.022, rough=.05):
    """A flake that grows. g(t) -> 0..1+. Points are keyframed objects' data via a mesh with shape-free python bake:
    positions and radii are written per frame into attributes by a geometry-nodes simulation-free setup:
    each lobe stores start/target/delay as attributes and the node tree eases them with one 'Growth' input."""
    n = len(layout)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p, *_ in layout], [], [])
    for key, vals in (("rad", [x[1] for x in layout]), ("delay", [x[2] for x in layout])):
        at = me.attributes.new(key, "FLOAT", "POINT")
        at.data.foreach_set("value", vals)
    ob = B.link(bpy.data.objects.new(name, me))
    ng = bpy.data.node_groups.new(name + "GN", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    sk = ng.interface.new_socket("Growth", in_out="INPUT", socket_type="NodeSocketFloat")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes.new, ng.links.new
    gi, go = N("NodeGroupInput"), N("NodeGroupOutput")

    def math_(op, a, b=None, clampit=False):
        m = N("ShaderNodeMath")
        m.operation, m.use_clamp = op, clampit
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                m.inputs[i].default_value = x
            else:
                L(x, m.inputs[i])
        return m.outputs[0]

    def attr(key):
        a = N("GeometryNodeInputNamedAttribute")
        a.data_type = "FLOAT"
        a.inputs["Name"].default_value = key
        return a.outputs["Attribute"]
    # per-lobe progress: clamp((g*1.5 - delay) / 0.75), eased out
    x = math_("DIVIDE", math_("SUBTRACT", math_("MULTIPLY", gi.outputs["Growth"], 1.5), attr("delay")), .75, True)
    inv = math_("SUBTRACT", 1.0, x)
    e = math_("SUBTRACT", 1.0, math_("MULTIPLY", math_("MULTIPLY", inv, inv), inv))
    pos = N("GeometryNodeInputPosition")
    sc = N("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    L(pos.outputs[0], sc.inputs[0])
    L(math_("ADD", math_("MULTIPLY", e, .93), .07), sc.inputs["Scale"])
    sp = N("GeometryNodeSetPosition")
    L(gi.outputs["Geometry"], sp.inputs["Geometry"])
    L(sc.outputs[0], sp.inputs["Position"])
    m2p = N("GeometryNodeMeshToPoints")
    L(sp.outputs[0], m2p.inputs["Mesh"])
    rad = math_("MULTIPLY", attr("rad"), math_("ADD", math_("MULTIPLY", e, .86), .14))
    L(rad, m2p.inputs["Radius"])
    p2v = N("GeometryNodePointsToVolume")
    try:
        p2v.inputs["Resolution Mode"].default_value = "Size"
    except Exception:
        p2v.resolution_mode = "VOXEL_SIZE"
    L(m2p.outputs[0], p2v.inputs["Points"])
    p2v.inputs["Voxel Size"].default_value = voxel
    L(rad, p2v.inputs["Radius"])
    v2m = N("GeometryNodeVolumeToMesh")
    L(p2v.outputs[0], v2m.inputs["Volume"])
    v2m.inputs["Threshold"].default_value = .1
    # puffy relief: big bubbles, then fine grain, scaled by growth
    nz = N("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 4.2, 4
    vo = N("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 7.5
    vo.feature = "SMOOTH_F1"
    nrm = N("GeometryNodeInputNormal")
    blur = N("GeometryNodeBlurAttribute") if hasattr(bpy.types, "GeometryNodeBlurAttribute") else None
    amt = math_("ADD", math_("MULTIPLY", math_("SUBTRACT", nz.outputs[0], .5), rough * 2.2),
                math_("MULTIPLY", math_("SUBTRACT", .35, vo.outputs["Distance"]), rough * 1.5))
    amt = math_("MULTIPLY", amt, math_("MINIMUM", math_("MULTIPLY", gi.outputs["Growth"], 1.4), 1.0))
    off = N("ShaderNodeVectorMath")
    off.operation = "SCALE"
    L(nrm.outputs[0], off.inputs[0])
    L(amt, off.inputs["Scale"])
    sp2 = N("GeometryNodeSetPosition")
    L(v2m.outputs[0], sp2.inputs["Geometry"])
    L(off.outputs[0], sp2.inputs["Offset"])
    ss = N("GeometryNodeSetShadeSmooth")
    L(sp2.outputs[0], ss.inputs[0])
    sm = N("GeometryNodeSetMaterial")
    sm.inputs["Material"].default_value = material
    L(ss.outputs[0], sm.inputs["Geometry"])
    L(sm.outputs[0], go.inputs[0])
    md = ob.modifiers.new("Foam", "NODES")
    md.node_group = ng
    sock = getattr(md.properties.inputs, sk.identifier)
    if S is None:
        sock.value = float(g)
    else:
        for f in range(-1, S.n + 2):
            sock.value = float(g(f / B.FPS))
            sock.keyframe_insert("value", frame=f)
    return ob


# ---------- hull that tears ----------
def shards(material, seed=5, count=13, thickness=.02):
    """The hull cut into jagged pieces. Returns [(object, centre, normal)], each pivoting on its own centre."""
    r = random.Random(seed)
    seeds = []
    while len(seeds) < count:
        v, a = r.uniform(.08, .95), r.uniform(0, 2 * math.pi)
        p = surf(v, a)
        if all((p - q).length > .2 for q in seeds):
            seeds.append(p)
        elif r.random() < .02:
            seeds.append(p)
    nv, na = NV, NA
    jit = {}

    def gp(i, j):
        """Grid point, jittered so tears don't follow the grid."""
        j %= na
        if (i, j) not in jit:
            k = .42 if 2 < i < nv - 2 else 0
            jit[i, j] = surf((i + r.uniform(-k, k)) / nv, (j + r.uniform(-k, k)) / na * 2 * math.pi)
        return jit[i, j]
    groups = [[] for _ in seeds]
    for i in range(nv):
        for j in range(na):
          q = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))
          for tri in (((q[0], q[1], q[2]), (q[0], q[2], q[3])) if r.random() < .5 else ((q[0], q[1], q[3]), (q[1], q[2], q[3]))):
            c = sum((gp(*x) for x in tri), Vector()) / 3
            w = c + Vector(noise.noise_vector(c * 9)) * .045 + Vector(noise.noise_vector(c * 30 + Vector((3, 1, 7)))) * .014
            groups[min(range(len(seeds)), key=lambda k: (w - seeds[k]).length)].append(tri)
    res = []
    for k, cells in enumerate(groups):
        if not cells:
            continue
        idx, vs, fs = {}, [], []

        def vid(i, j):
            key = (i, j % na)
            if key not in idx:
                idx[key] = len(vs)
                vs.append(gp(i, j))
            return idx[key]
        for tri in cells:
            fs.append([vid(*x) for x in tri])
        c = sum(vs, Vector()) / len(vs)
        ob = B.mesh(f"Shard{k:02d}", [v - c for v in vs], fs, material)
        ob.location = c
        sol = ob.modifiers.new("Solid", "SOLIDIFY")
        sol.thickness, sol.offset = thickness, -1
        nrm = Vector((c.x, c.y / DEPTH ** 2, c.z * .6)).normalized()
        res.append((ob, c, nrm))
    return res
