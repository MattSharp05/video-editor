"""Blender helpers from video 4's scene.py: materials, simple shapes, lights and model loading. setup(assets) first."""
import bpy, math
from mathutils import Vector
R = math.radians
class A: assets = ""
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; D = bpy.data
def setup(assets): A.assets = assets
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
