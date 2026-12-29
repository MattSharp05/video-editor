"""Video 4, one shot in Blender: a bedroom at night opens into a film studio and closes again.
Everything that moves is a function of time in pose(t); nothing is keyframed, so any frame can be rendered alone.
  python scene.py --assets DIR --out DIR --times 1.2,4,6.5 [--pct 50] [--samples 48]     stills
  python scene.py --assets DIR --out DIR --range 0:120 --fps 30                          frames
Units are metres. The bed runs along y with its foot at the camera."""
import warnings; warnings.filterwarnings("ignore")
import argparse, bpy, math, os, random, sys, time
from mathutils import Vector, Euler, noise
A = argparse.ArgumentParser(); A.add_argument("--assets", required=True); A.add_argument("--out", required=True); A.add_argument("--times", default=""); A.add_argument("--range", default="")
A.add_argument("--fps", type=float, default=30); A.add_argument("--pct", type=int, default=100); A.add_argument("--samples", type=int, default=32); A = A.parse_args()
H = os.path.dirname(os.path.abspath(__file__)); random.seed(7); R = math.radians
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; D = bpy.data

# ---------- timeline: 80 BPM, a beat is 0.75 s. Every change lands on a beat ----------
LAMP, DARK, RISE, FALL, SET, CLOSE, NAME, CTA, END = 3.0, 6.0, 7.5, 10.5, 14.25, 18.0, 19.5, 24.0, 27.75
def ss(t, a, d): k = min(1, max(0, (t - a) / d)); return k * k * (3 - 2 * k)
mix = lambda a, b, k: a + (b - a) * k

# ---------- materials ----------
def mat(name, col=(.5, .5, .5), rough=.6, metal=0, tex=None, scale=1, nor=1, tint=None, emit=None, power=0, sheen=0, coat=0):
    m = D.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Coat Weight"].default_value = coat
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = power
    if tex:
        co, mp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3; l.new(co.outputs["Object"], mp.inputs[0])
        def im(f, data):
            i = n.new("ShaderNodeTexImage"); i.image = D.images.load(f"{A.assets}/t/{tex}/{f}.jpg", check_existing=True); i.projection = "BOX"; i.projection_blend = .25; l.new(mp.outputs[0], i.inputs[0])
            if data: i.image.colorspace_settings.name = "Non-Color"
            return i
        c = im("d", False).outputs[0]
        if tint:  # keep the cloth's or wall's pattern, change its colour
            bw, mx = n.new("ShaderNodeRGBToBW"), n.new("ShaderNodeMix"); mx.data_type = "RGBA"; l.new(c, bw.inputs[0]); r = n.new("ShaderNodeMapRange"); r.inputs[1].default_value = .1; r.inputs[2].default_value = .7; l.new(bw.outputs[0], r.inputs[0])
            l.new(r.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*[x * .45 for x in tint], 1); mx.inputs[7].default_value = (*tint, 1); c = mx.outputs[2]
        l.new(c, b.inputs["Base Color"]); l.new(im("r", True).outputs[0], b.inputs["Roughness"])
        nm = n.new("ShaderNodeNormalMap"); nm.inputs[0].default_value = nor; l.new(im("n", True).outputs[0], nm.inputs[1]); l.new(nm.outputs[0], b.inputs["Normal"])
    return m
def glow(name, col, power): m = D.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); e, o = n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial"); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = power; m.node_tree.links.new(e.outputs[0], o.inputs[0]); m["e"] = 1; return m
def power(m, v): next(x for x in m.node_tree.nodes if x.type == "EMISSION").inputs[1].default_value = v
WALL = mat("wall", tex="painted_plaster_wall", scale=.55, nor=.7, tint=(.16, .25, .50)); FLOOR = mat("floor", tex="wood_floor_worn", scale=.45); CEIL = mat("ceil", (.30, .36, .52), .9)
DUVET = mat("duvet", tex="rough_linen", scale=2.2, nor=.8, tint=(.045, .095, .33)); SHEET = mat("sheet", tex="cotton_jersey", scale=2.5, nor=.5, tint=(.80, .80, .84), sheen=.2)
CONC = mat("concrete", tex="smooth_concrete_floor", scale=.16, tint=(.10, .13, .20)); PLY = mat("ply", tex="wood_floor_worn", scale=.9, tint=(.50, .36, .22)); WHITE = mat("white", (.72, .74, .80), .45); WOOD = mat("wood", tex="wood_floor_worn", scale=1.4, tint=(.36, .20, .10))
BLACK = mat("black", (.012, .014, .02), .38, .3); STEEL = mat("steel", (.35, .37, .42), .3, 1); SHADE = mat("shade", (.05, .11, .42), .32, 0, coat=.5); INNER = mat("inner", (.95, .9, .8), .5, emit=(1, .62, .28), power=1.6); CANVAS = mat("canvas", (.03, .06, .22), .85)

# ---------- shape helpers ----------
def add(name, me, m=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False):
    o = D.objects.new(name, me); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.parent = parent
    if m: me.materials.clear(); me.materials.append(m)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o
def empty(name, loc=(0, 0, 0), parent=None): o = D.objects.new(name, None); sc.collection.objects.link(o); o.location = loc; o.parent = parent; return o
def box(name, size, loc, m, parent=None, rot=(0, 0, 0), bev=.006):
    x, y, z = [s / 2 for s in size]; me = D.meshes.new(name); me.from_pydata([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    o = add(name, me, m, parent, loc, rot)
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = min(bev, min(size) * .4); b.segments = 3
    return o
def lathe(name, prof, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), n=48, thick=0):
    v = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in prof for i in range(n)]
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    me = D.meshes.new(name); me.from_pydata(v, [], f); o = add(name, me, m, parent, loc, rot, True)
    if thick: s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = thick
    return o
def rod(name, a, b, r, m, parent=None):
    a, b = Vector(a), Vector(b); d = b - a; o = lathe(name, [(0, 0), (r, 0), (r, d.length), (0, d.length)], m, parent, a, n=14); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); return o
def light(name, kind, loc, col, w, parent=None, size=.1, rot=(0, 0, 0), spot=None, size_y=None):
    L = D.lights.new(name, kind); L.color = col; L.energy = w
    if kind == "AREA": L.size = size; L.shape = "RECTANGLE" if size_y else "SQUARE"; L.size_y = size_y or size
    else: L.shadow_soft_size = size
    if spot: L.spot_size = R(spot); L.spot_blend = .6
    o = D.objects.new(name, L); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.parent = parent; o.visible_camera = False; return o
def aim(o, at): o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(at) - o.location).to_track_quat("-Z", "Y")
def model(i, loc, rz=0, scale=1, parent=None):
    old = set(D.objects); bpy.ops.import_scene.gltf(filepath=f"{A.assets}/m/{i}/{i}.gltf"); new = [o for o in D.objects if o not in old]; e = empty(i, loc, parent); e.rotation_euler.z = R(rz); e.scale = (scale,) * 3
    for o in new:
        if o.parent is None: o.parent = e
    return e
WARM, MOON = (1, .66, .34), (.30, .48, 1)

# ---------- the studio (always there, dark, behind the walls) ----------
f = box("stage", (60, 60, .1), (0, 10, -.19), CONC, bev=0)
SX, SY, SH_ = 1.75, 2.55, 2.75        # room: half width, back wall y, height
# ---------- the room: three walls hinged at the floor, a ceiling that flies up ----------
box("roomfloor", (2 * SX + .1, 5.6, .14), (0, -.2, -.07), FLOOR, bev=0)
hB, hL, hR, hC = empty("hingeB", (0, SY, 0)), empty("hingeL", (-SX, 0, 0)), empty("hingeR", (SX, 0, 0)), empty("lid", (0, 0, SH_))
box("wallB", (2 * SX, .08, SH_), (0, .04, SH_ / 2), WALL, hB); box("wallL", (.08, 5.6, SH_), (-.04, -.25, SH_ / 2), WALL, hL); box("wallR", (.08, 5.6, SH_), (.04, -.25, SH_ / 2), WALL, hR); box("ceiling", (2 * SX, 5.6, .06), (0, -.25, .03), CEIL, hC)
for i in range(6): box("studB", (.05, .09, SH_), (-SX + .05 + i * .68, .125, SH_ / 2), PLY, hB)      # the backs are bare timber, like scenery
for h, s in ((hL, -1), (hR, 1)):
    for i in range(8): box("stud", (.09, .05, SH_), (s * .125, -2.9 + i * .74, SH_ / 2), PLY, h)
    box("skirt", (.02, 5.6, .11), (-s * .01, -.25, .055), WHITE, h)
box("skirtB", (2 * SX, .02, .11), (0, -.01, .055), WHITE, hB)
# door in the back wall, with the hall light under it
DX = 1.08; box("door", (.82, .045, 2.0), (DX, -.03, 1.018), WHITE, hB)
for x in (-1, 1): box("jamb", (.07, .06, 2.1), (DX + x * .45, -.03, 1.05), WHITE, hB)
box("head", (.97, .06, .08), (DX, -.03, 2.09), WHITE, hB)
for z, h in ((.55, .62), (1.42, .82)): box("panel", (.56, .02, h), (DX, -.058, z), WHITE, hB, bev=.009)
lathe("knob", [(0, .055), (.022, .05), (.03, .03), (.018, .012), (.014, 0)], STEEL, hB, (DX - .33, -.055, 1.0), (R(90), 0, 0)); GAP = glow("gap", (1, .72, .40), 20); box("gapstrip", (.8, .02, .016), (DX, -.03, .009), GAP, hB, bev=0)
gapL = light("gapL", "AREA", (DX, SY - .1, .03), (1, .72, .40), 7, size=.78, size_y=.03, rot=(R(-78), 0, 0))
# window on the left wall: moonlight
wy = .95; GLASS = glow("night", (.10, .19, .55), .9); box("glass", (.02, .9, 1.15), (.005, wy, 1.6), GLASS, hL, bev=0)
for y, z, a, b in ((-.47, 0, .06, 1.27), (.47, 0, .06, 1.27), (0, -.6, 1.0, .06), (0, .6, 1.0, .06), (0, 0, .03, 1.15), (0, 0, .9, .03)): box("frame", (.06, a, b), (.03, wy + y, 1.6 + z), WHITE, hL)
moon = light("moon", "AREA", (-SX + .12, wy, 1.6), MOON, 14, size=.85, size_y=1.1, rot=(0, R(-90), 0))
# pinned pages on the back wall
for i, (x, z, r) in enumerate(((-.62, 1.62, 3), (-.28, 1.74, -4), (-.45, 1.28, -2), (.10, 1.52, 5), (-.98, 1.45, -5))): box("pin", (.21, .003, .29), (x, -.006, z), mat(f"pin{i}", (.78, .79, .84), .8), hB, (0, R(r), 0), 0); [box("ln", (.13 - .03 * (k % 3 == 2), .001, .007), (x - .01, -.009, z + .09 - k * .03), CANVAS, hB, (0, R(r), 0), 0) for k in range(6)]

# ---------- the bed ----------
bx = -.12; bed = empty("bed", (bx, 1.05, 0))
box("matt", (1.3, 2.0, .24), (0, 0, .42), SHEET, bed, bev=.07); box("base", (1.36, 2.06, .10), (0, 0, .26), WOOD, bed, bev=.012); box("headboard", (1.4, .06, .72), (0, 1.05, .64), WOOD, bed, bev=.02); box("foot", (1.4, .05, .30), (0, -1.045, .30), WOOD, bed, bev=.02)
for x in (-.64, .64):
    for y in (-1.0, 1.0): box("leg", (.07, .07, .24), (x, y, .12), WOOD, bed)
def duvet(nx=230, ny=250):
    """A thick cover, thrown back unevenly: sharp branching creases from ridged noise, hanging over both sides of the mattress."""
    ridge = lambda x, y, z, k: (1 - min(1, abs(noise.noise(Vector((x, y, z)))) * 2.6)) ** k
    V = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            s, w = (i / nx - .5) * 2.05, j / ny; ytop = .36 + .16 * math.sin(s * 2.1 + .6) + .03 * math.sin(s * 9); y = mix(-1.16, ytop, w)
            wx, wy = .28 * noise.noise(Vector((s * 1.3, y * 1.3, 3))), .28 * noise.noise(Vector((s * 1.3, y * 1.3, 8)))
            h = .062 * ridge(s * 1.5 + wx, y * 1.1 + wy + s * .5, 1.7, 2.2) + .024 * ridge(s * 3.4 + wx * 2, y * 2.8 + wy * 2, 4.2, 2) + .009 * ridge(s * 8, y * 7 + wx * 4, 9.1, 1.5) + .05 * noise.noise(Vector((s * 1.1, y * 1.4, 6)))
            roll = max(0, 1 - (1 - w) / .09); h += .055 * math.exp(-((1 - w) / .07 - .9) ** 2) - .10 * roll ** 3         # the turned-back edge
            a = abs(s) - .60; sg = 1 if s > 0 else -1; rr = .085
            if a <= 0: x, z = s, .575 + h
            else:
                th = min(a / rr, math.pi / 2); down = max(0, a - rr * math.pi / 2); x = sg * (.60 + rr * math.sin(th) + (.025 * math.sin(y * 11 + 2 * s) + .02 * h / .06) * min(1, down * 8) + h * math.sin(th)); z = .575 - rr * (1 - math.cos(th)) - down + h * math.cos(th)
            if y < -.98: k = (-.98 - y); z -= 2.2 * k * k / .18 + .3 * k
            V.append((x, y, z))
    me = D.meshes.new("duvet"); me.from_pydata(V, [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]); return me
du = add("duvet", duvet(), DUVET, bed, smooth=True); q = du.modifiers.new("s", "SOLIDIFY"); q.thickness = .02; q.offset = -1
q = du.modifiers.new("ss", "SUBSURF"); q.levels = q.render_levels = 1
for x, y, rz, tilt in ((-.22, .74, 6, 24), (.27, .70, -10, 30)):     # two pillows, dented
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32); o = bpy.context.object; o.name = "pillow"; me = o.data
    for v in me.vertices:
        c = v.co; sg = lambda a, e: math.copysign(abs(a) ** e, a); X, Y = sg(c.x, .55), sg(c.y, .55); e = 1 - .72 * max(abs(X), abs(Y)) ** 5
        v.co = (X * .33, Y * .22, c.z * .10 * e * (1 - .35 * math.exp(-(X * X + Y * Y) * 5)) + .012 * noise.noise(Vector((X * 3, Y * 3, x))))
    o.parent = bed; o.location = (x, y, .66); o.rotation_euler = (R(tilt), 0, R(rz)); me.materials.append(SHEET); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))

# ---------- furniture ----------
ns = model("painted_wooden_nightstand", (-1.08, 2.15, 0)); bpy.context.view_layer.update()
def top(e): return max((o.matrix_world @ Vector(c)).z for o in e.children_recursive if o.type == "MESH" for c in o.bound_box)
tz = top(ns); model("alarm_clock_01", (-.98, 2.05, tz), 20); model("potted_plant_04", (-1.2, 2.2, tz), 0)
for i, (c, w) in enumerate((((.05, .12, .45), .2), ((.55, .57, .62), .19), ((.10, .22, .62), .17), ((.45, .13, .10), .18))): box("book", (w, .26, .032), (.80, 1.72, .018 + i * .034), mat(f"bk{i}", c, .55), None, (0, 0, R(20 + 11 * math.sin(i * 2.3))), .003)

# ---------- the lamp: hangs over the bed, and grows into a film light ----------
LX, LY = .12, .95; hook = empty("hook", (LX, LY, SH_)); drop = 1.27
cord = rod("cord", (0, 0, 7), (0, 0, -drop + .1), .006, BLACK, hook); lamp = empty("lamp", (0, 0, -drop), hook)
shade = lathe("shade", [(.018, .13), (.03, .12), (.035, .075), (.07, .06), (.15, .01), (.19, -.06), (.195, -.075)], SHADE, lamp, thick=.004); lathe("shadein", [(.03, .07), (.066, .052), (.145, .004), (.184, -.06)], INNER, lamp)
BULB = glow("bulb", (1, .72, .42), 60); lathe("bulbm", [(0, .035), (.02, .02), (.033, -.012), (.022, -.04), (0, -.048)], BULB, lamp); bulbL = light("bulbL", "SPOT", (0, 0, -.03), WARM, 190, lamp, .035, spot=132); bulbU = light("bulbU", "POINT", (0, 0, -.10), WARM, 9, lamp, .05)
def fresnel(name, parent, s=1, m=BLACK):  # a theatre-style film light pointing down its own -z
    e = empty(name, parent=parent); e.scale = (s,) * 3; lathe("can", [(0, .20), (.10, .20), (.13, .17), (.14, .05), (.15, .0), (.15, -.03), (.135, -.03)], m, e); g = glow(name + "G", (1, .80, .55), 0); lathe("lens", [(0, -.018), (.07, -.022), (.134, -.012)], g, e)
    for i in range(4):
        h = empty("bd", (.15 * math.cos(i * math.pi / 2), .15 * math.sin(i * math.pi / 2), -.03), e); h.rotation_euler = (0, R(-32), 0) if False else (0, 0, i * math.pi / 2); w = .26 if i % 2 else .22; box("door", (.004, w, .20), (.045, 0, -.095), m, h, (0, R(-25), 0), .001)
    for x in (-1, 1): box("yoke", (.012, .03, .24), (x * .165, 0, .13), STEEL, e)
    box("yokeT", (.34, .03, .012), (0, 0, .25), STEEL, e); return e, g
big, bigG = fresnel("big", hook, 1.7); big.location = (0, .1, -drop + .12); big.rotation_euler.x = R(-38)

# ---------- film lights and set gear ----------
def beam(e, g, L, r1, col):  # soft visible light in the air: a cone that fades along its length
    m = D.materials.new(g.name + "B"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); o, a, tr, em, tc, sp, mr, lw, mu = [n.new(x) for x in ("ShaderNodeOutputMaterial", "ShaderNodeAddShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeLayerWeight", "ShaderNodeMath")]
    l.new(tc.outputs["Object"], sp.inputs[0]); l.new(sp.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = -L; mr.inputs[2].default_value = 0; mr.interpolation_type = "SMOOTHSTEP"; iv = n.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; l.new(lw.outputs[1], iv.inputs[1]); pw = n.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6; l.new(iv.outputs[0], pw.inputs[0]); mu.operation = "MULTIPLY"; l.new(mr.outputs[0], mu.inputs[0]); l.new(pw.outputs[0], mu.inputs[1])
    k = n.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.name = "K"; k.inputs[1].default_value = 0; l.new(mu.outputs[0], k.inputs[0]); em.inputs[0].default_value = (*col, 1); l.new(k.outputs[0], em.inputs[1]); l.new(em.outputs[0], a.inputs[0]); l.new(tr.outputs[0], a.inputs[1]); l.new(a.outputs[0], o.inputs[0])
    c = lathe("beam", [(.13, -.03), (r1, -L)], m, e); c.visible_shadow = False; c.visible_diffuse = c.visible_glossy = False; return m
LIGHTS = []
def rig(pos, at, on, col=(1, .82, .60), w=900, stand=True, s=1.25, L=2.6):
    e, g = fresnel(f"F{len(LIGHTS)}", None, s); e.location = pos; aim(e, at); b = beam(e, g, L, .13 + .22 * L, col); sp = light("Fs", "SPOT", (0, 0, -.06), col, 0, e, .10, spot=42)
    if stand:
        x, y, z = pos; rod("pole", (x, y, 0.35), (x, y, z), .022, STEEL); rod("pole2", (x, y, 0.35), (x, y, z * .55), .032, BLACK)
        for a in range(3): a = a * 2.094 + x; rod("tri", (x, y, z * .30), (x + .6 * math.cos(a), y + .6 * math.sin(a), -.12), .016, BLACK)
    else: rod("hang", pos, (pos[0], pos[1], 6.6), .02, BLACK)
    LIGHTS.append((on, g, b, sp, w))
T0 = 11.25   # one more light each beat, from the middle outwards
C2 = (.50, .66, 1)
rig((-1.8, 6.0, 2.05), (bx, .7, .6), T0); rig((2.0, 6.3, 2.25), (bx, .7, .6), T0 + .75); rig((-.95, 8.0, 6.1), (bx, 1, .5), T0 + 1.5, stand=False, L=4); rig((1.05, 8.0, 6.1), (bx, 1, .5), T0 + 1.5, stand=False, L=4)
rig((-3.2, 9.0, 3.3), (0, 2, .5), T0 + 2.25, C2, 1100, L=4); rig((3.3, 9.2, 3.5), (0, 2, .5), T0 + 2.25, C2, 1100, L=4); rig((0, 12.5, 3.4), (0, 2, .4), T0 + 3, C2, 1100, L=5)
for y in (5.2, 7.85, 11.5):            # trusses overhead
    for dz, dy in ((0, 0), (.3, 0), (0, .3), (.3, .3)): rod("truss", (-9, y + dy, 6.6 + dz), (9, y + dy, 6.6 + dz), .025, STEEL)
    for i in range(36): rod("web", (-9 + i * .5, y, 6.6 + .3 * (i % 2)), (-8.5 + i * .5, y, 6.6 + .3 * ((i + 1) % 2)), .012, STEEL)
wash = [light("wash", "AREA", (x, 13.2, .3), (.16, .32, 1), 0, size=5, size_y=.6, rot=(R(118), 0, 0)) for x in (-4.5, 0, 4.5)]
FAR = []
for i, (x, y, z) in enumerate(((-1.9, 11.4, 6.5), (2.0, 11.4, 6.5), (-3.6, 11.4, 6.5), (3.7, 11.4, 6.5), (-2.3, 13.5, 4.6), (2.4, 13.5, 4.7), (-4.6, 13.5, 2.9), (4.7, 13.5, 3.0))):   # small, far away: they only glow
    e, g = fresnel(f"far{i}", None, 1.15); e.location = (x, y, z); aim(e, (0, 0, 1)); FAR.append((g, 12.75 + .1875 * i)); rod("fp", (x, y, z), (x, y, 6.6 if z > 5 else -.1), .02, BLACK)
box("farwall", (60, .1, 14), (0, 16, 7), mat("far", (.03, .06, .19), .9), bev=0)
def camera_rig(x, y, rz):
    e = empty("camrig", (x, y, -.12)); e.rotation_euler.z = R(rz)
    for a in range(3): a = a * 2.094 + .5; rod("leg", (0, 0, 1.15), (.55 * math.cos(a), .55 * math.sin(a), 0), .022, BLACK, e)
    box("body", (.17, .36, .22), (0, 0, 1.38), BLACK, e, bev=.02); lathe("lensc", [(0, .26), (.05, .26), (.062, .25), (.062, .08), (.05, .0)], BLACK, e, (0, -.17, 1.38), (R(90), 0, 0)); box("matte", (.22, .05, .17), (0, -.44, 1.38), BLACK, e, bev=.01); lathe("mag", [(0, 0), (.12, 0), (.12, .09), (0, .09)], BLACK, e, (-.045, .02, 1.60), (0, R(90), 0)); lathe("mag2", [(0, 0), (.12, 0), (.12, .09), (0, .09)], BLACK, e, (-.045, .24, 1.58), (0, R(90), 0))
    REC = glow("rec", (1, .06, .03), 0); lathe("recd", [(0, 0), (.012, 0)], REC, e, (-.09, -.10, 1.42), (0, R(-90), 0)); return REC
REC = camera_rig(1.15, 5.9, -14)
def chair(x, y, rz):
    e = empty("dchair", (x, y, -.13)); e.rotation_euler.z = R(rz)
    for s in (-1, 1): rod("a", (-.25, s * .22, 0), (.25, s * .22, .62), .016, WOOD, e); rod("b", (.25, s * .22, 0), (-.25, s * .22, .62), .016, WOOD, e); rod("c", (s * .27, .2, .62), (s * .27, .2, 1.1), .016, WOOD, e); box("arm", (.05, .5, .025), (s * .27, 0, .84), WOOD, e)
    box("seat", (.52, .42, .012), (0, 0, .62), CANVAS, e); box("back", (.56, .012, .20), (0, .2, 1.0), CANVAS, e)
chair(-1.05, 6.0, 18)

# ---------- the page ----------
PW, PH = .27, .378; N = 24; me = D.meshes.new("page"); me.from_pydata([(PW * (i / N - .5), 0, PH * (j / N - .5)) for j in range(N + 1) for i in range(N + 1)], [], [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(N) for i in range(N)])
uv = me.uv_layers.new(); [setattr(uv.data[l.index], "uv", (me.vertices[l.vertex_index].co.x / PW + .5, me.vertices[l.vertex_index].co.z / PH + .5)) for l in me.loops]
PG = D.materials.new("page"); PG.use_nodes = True; n, l = PG.node_tree.nodes, PG.node_tree.links; b = n["Principled BSDF"]; b.inputs["Roughness"].default_value = .75
i1, i2 = n.new("ShaderNodeTexImage"), n.new("ShaderNodeTexImage"); i1.image = D.images.load(f"{H}/tex/page.png"); i2.image = D.images.load(f"{H}/tex/page_glow.png"); i2.image.colorspace_settings.name = "Non-Color"; l.new(i1.outputs[0], b.inputs["Base Color"])
gk = n.new("ShaderNodeMath"); gk.operation = "MULTIPLY"; l.new(i2.outputs[0], gk.inputs[0]); b.inputs["Emission Color"].default_value = (1, .70, .0, 1); l.new(gk.outputs[0], b.inputs["Emission Strength"]); pk = n.new("ShaderNodeMath"); pk.operation = "ADD"; pk.inputs[1].default_value = 0; 
page = add("page", me, PG, smooth=True); base = [v.co.copy() for v in me.vertices]; q = page.modifiers.new("s", "SOLIDIFY"); q.thickness = .0012
lineL = light("lineL", "AREA", (0, -.03, .02), (1, .76, .16), 0, page, .20, (R(-90), 0, 0), size_y=.05); lineB = light("lineB", "POINT", (0, .10, 0), (1, .62, .18), 0, page, .08)
key = light("key", "AREA", (-.55, -.75, 1.75), (1, .80, .56), 0, size=.5); aim(key, (0, .16, 1.1)); only = D.collections.new("only"); only.objects.link(page); key.light_linking.receiver_collection = only
fill = light("fill", "AREA", (.5, -2.2, 2.3), (.40, .52, 1), 2.5, size=1.6); aim(fill, (0, .6, .6))

# ---------- camera: one slow move forward ----------
cam = D.cameras.new("cam"); co = D.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36; cam.lens = 24; cam.dof.use_dof = True; cam.dof.aperture_fstop = 5.6
W = D.worlds.new("w"); sc.world = W; W.use_nodes = True; BG = W.node_tree.nodes["Background"]; BG.inputs[0].default_value = (.05, .09, .25, 1)
REST = Vector((bx + .10, .52, .0))
def pose(t):
    op = ss(t, FALL, 1.5); shut = ss(t, CLOSE, 1.5); o = op * (1 - shut)                       # 0 room, 1 studio
    shake = ss(t, RISE + 1.5, 1.2) * (1 - op) * R(.55) * math.sin(t * 31)
    fall = lambda a, d: R(90) * (lambda k: k * k * (1.02 - .02 * k))(min(1, max(0, (t - FALL - a) / d))) * (1 - ss(t, CLOSE + .1, 1.4))
    hB.rotation_euler.x = -fall(.0, 1.1) + shake; hL.rotation_euler.y = -fall(.25, 1.1) + shake; hR.rotation_euler.y = fall(.4, 1.1) - shake; hC.location.z = SH_ + 6 * o ** 1.5
    sway = R(7) * math.sin((t - LAMP) * 2 * math.pi / 3) * ss(t, LAMP - .2, .5) * mix(1, .35, ss(t, DARK, 2)) * (1 - .8 * o) + R(.8) * math.sin(t * 1.4)
    hook.rotation_euler = (sway * .35, sway, 0); g = ss(t, FALL + .2, .75) * (1 - ss(t, CLOSE + .5, .8)); lamp.scale = (max(.001, 1 - g),) * 3; big.scale = (max(.001, .85 * g),) * 3; hook.location.z = SH_ + .62 * g; cord.scale.z = max(.001, 1 - g)
    power(BULB, 60 * (1 - g)); bulbL.data.energy = mix(190, 170, g) * mix(1, .42, ss(t, RISE + .3, 1) * (1 - ss(t, FALL, 1))); power(bigG, 9 * g)
    hall = 1 - ss(t, DARK + .75, .1); hall *= 1 if t < DARK + .75 else 0; power(GAP, 20 * hall); gapL.data.energy = 7 * hall
    moon.data.energy = 14 * (1 - o); power(GLASS, .9 * (1 - o))
    for on, gm, bm, sp, w in LIGHTS:
        k = (ss(t, on, .10) * (1 + .5 * math.exp(-max(0, t - on) * 6))) * (1 - ss(t, CLOSE - .3, .9)); power(gm, 14 * k); bm.node_tree.nodes["K"].inputs[1].default_value = .13 * k; sp.data.energy = w * k
    for i, (gm, on) in enumerate(FAR): power(gm, 10 * ss(t, on, .1) * (1 - ss(t, CLOSE - .3, .9)))
    for x in wash: x.data.energy = 330 * o
    power(REC, 30 * o); BG.inputs[1].default_value = mix(.045, .16, o)
    # the page: lies on the duvet, then stands and turns to us
    up = ss(t, RISE, 1.5); draft = (1 - up) * (.55 + .45 * math.sin(t * 2.3 + 1)); gl = ss(t, RISE + .9, .9)
    for v, c in zip(me.vertices, base):
        u, w = c.x / PW + .5, c.z / PH + .5; k = max(0, u + (1 - w) - 1.15) / .85; v.co = (c.x, -.075 * draft * k ** 2 - (1 - up) * .012 * math.sin(u * 5 + 1) - up * .012 * math.cos((u - .5) * 3), c.z)
    me.update(); page.location = Vector((mix(REST.x, .0, up), mix(REST.y, .16, up), mix(REST_Z, 1.10, up) + up * .012 * math.sin(t * 1.7))); page.rotation_euler = (mix(R(-62), R(-10), up), R(2) * math.sin(t * 1.1) * up, mix(R(-9), 0, up) + R(5) * math.sin(t * .9) * up)
    bk = ss(t, NAME - .75, 1.2)                                                            # steps back to leave room for the name
    page.location = page.location.lerp(Vector((0, .56, 1.17)), bk)
    gk.inputs[1].default_value = mix(.10, 1.7, gl) * (1 + .06 * math.sin(t * 5)); lineL.data.energy = 3.5 * gl; lineB.data.energy = 26 * gl; key.data.energy = 16 * ss(t, RISE - .1, .7)
    k = t / END; co.location = (0, mix(-.68, -.56, k), 1.31); co.rotation_euler = (R(80), 0, 0); cam.dof.focus_distance = max(.3, page.location.y - co.location.y)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
dm = du.evaluated_get(dg); tops = [(dm.matrix_world @ v.co) for v in dm.data.vertices]; near = [v.z for v in tops if abs(v.x - REST.x) < .11 and abs(v.y - REST.y) < .13]
REST_Z = max(near) + .055; print("duvet under the page", len(near), "points, top", round(max(near), 3))

# ---------- render ----------
r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, A.pct; c = sc.cycles; c.samples = A.samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transparent_max_bounces = 24; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; r.use_persistent_data = True
sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.exposure = .1; r.image_settings.file_format = "PNG"; os.makedirs(A.out, exist_ok=True)
if A.times: jobs = [(f"t{float(x):05.2f}", float(x)) for x in A.times.split(",")]
else: a, z = map(int, A.range.split(":")); jobs = [(f"f{i:04d}", i / A.fps) for i in range(a, z)]
for nm, t in jobs:
    p = f"{A.out}/{nm}.png"
    if os.path.exists(p) and not A.times: continue
    s = time.time(); pose(t); r.filepath = p; bpy.ops.render.render(write_still=True); print(nm, f"{time.time() - s:.1f} s", flush=True)
