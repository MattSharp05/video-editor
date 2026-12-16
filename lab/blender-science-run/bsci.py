"""Shared Blender helpers for the science run (Blender 5.3, headless, scripted scenes).

A film's film/scenes.py imports this, registers one builder per shot and calls main():

    @shot("s03")
    def s03(S): ...            # S: start/end/frames/dur, S.cue("word") = seconds into the shot

    Blender -b --factory-startup -P film/scenes.py -- --shot s03 [--frames 0,30,60|all]
        [--engine eevee|cycles] [--samples N] [--scale 100] [--out DIR] [--save]

Animation is written as functions of seconds and sampled to keyframes (track), so motion blur and
subframes work, and a new voice take only changes shots.json. Frames already on disk are skipped with --resume.
Units: every film states its own (1 unit = what) in its scenes.py.
"""
import argparse
import json
import math
import os
import random
import sys
import time

import bpy
from mathutils import Vector

FPS = 30
W, H = 1080, 1920
SHOTS = {}
BOUNCES = (8, 3, 4, 8, 1)    # total, diffuse, glossy, transmission, volume: a film can raise them
CACHE = {}          # per-scene shared datablocks; emptied by reset()


def shot(name, engine="eevee", samples=None):
    def deco(fn):
        SHOTS[name] = (fn, engine, samples)
        return fn
    return deco


class Shot:
    def __init__(self, row):
        self.id = row["id"]
        self.n = row["frames"]
        self.dur = self.n / FPS
        self.words = row.get("words", [])

    def cue(self, word, nth=1, default=None):
        """Seconds into the shot at which `word` starts (punctuation ignored)."""
        k = 0
        for w in self.words:
            if "".join(c for c in w["w"].lower() if c.isalnum()) == word.lower():
                k += 1
                if k == nth:
                    return w["t"]
        if default is not None:
            return default
        raise KeyError(f"{self.id}: word {word!r} not in {[w['w'] for w in self.words]}")


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(t, a, b):
    """0 -> 1 between a and b seconds, smootherstep."""
    x = clamp((t - a) / max(1e-6, b - a))
    return x * x * x * (x * (6 * x - 15) + 10)


def out(t, a, b, p=3):
    """Fast start, soft landing."""
    return 1 - (1 - clamp((t - a) / max(1e-6, b - a))) ** p


def lerp(a, b, k):
    if isinstance(a, (tuple, list, Vector)):
        return tuple(x + (y - x) * k for x, y in zip(a, b))
    return a + (b - a) * k


# ---------- scene ----------
def reset():
    CACHE.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = W, H
    s.render.fps = FPS
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("World")
    s.world = w
    w.use_nodes = True
    return s


def world(color, strength=1.0, top=None):
    """Flat world colour, or a vertical gradient color -> top. Lights reflections too."""
    nt = bpy.context.scene.world.node_tree
    bg = nt.nodes["Background"]
    bg.inputs["Strength"].default_value = strength
    if top is None:
        bg.inputs["Color"].default_value = (*color, 1)
        return bg
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.35
    mr.inputs["From Max"].default_value = 0.6
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*color, 1)
    mix.inputs["B"].default_value = (*top, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bg.inputs["Color"])
    return bg


def link(ob):
    if ob.name not in bpy.context.scene.collection.all_objects:
        bpy.context.scene.collection.objects.link(ob)
    return ob


def empty(name="Empty", loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    ob.location = loc
    return link(ob)


def mesh(name, verts, faces, mat=None, smooth_shade=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if smooth_shade:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    if mat:
        me.materials.append(mat)
    return link(ob)


def prim(kind, name, mat=None, loc=(0, 0, 0), smooth_shade=True, **kw):
    getattr(bpy.ops.mesh, f"primitive_{kind}_add")(location=loc, **kw)
    ob = bpy.context.object
    ob.name = name
    if smooth_shade:
        for p in ob.data.polygons:
            p.use_smooth = True
    if mat:
        ob.data.materials.append(mat)
    return ob


def bevel(ob, width, segments=4, angle=30):
    m = ob.modifiers.new("Bevel", "BEVEL")
    m.width, m.segments = width, segments
    m.limit_method, m.angle_limit = "ANGLE", math.radians(angle)
    return m


def subsurf(ob, levels=2):
    m = ob.modifiers.new("Subsurf", "SUBSURF")
    m.levels = m.render_levels = levels
    return m


# ---------- materials ----------
def mat(name, color=(0.8, 0.8, 0.8), rough=0.5, *, metal=0.0, coat=0.0, sss=0.0, sss_radius=(1, 0.5, 0.25),
        sss_scale=0.05, trans=0.0, ior=1.45, emit=None, emit_strength=0.0, alpha=1.0, noise=None, bump=None,
        spec=0.5, sheen=0.0, fast_sss=False):
    """Principled. noise=(scale, color2, amount) mottles the colour; bump=(scale, strength) adds relief."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    for k, v in (("Roughness", rough), ("Metallic", metal), ("Coat Weight", coat), ("Coat Roughness", 0.12),
                 ("Subsurface Weight", sss), ("Subsurface Radius", sss_radius), ("Subsurface Scale", sss_scale),
                 ("Transmission Weight", trans), ("IOR", ior), ("Alpha", alpha), ("Specular IOR Level", spec),
                 ("Sheen Weight", sheen)):
        b.inputs[k].default_value = v
    if fast_sss:
        b.subsurface_method = "BURLEY"
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    if noise or bump:
        tc = nt.nodes.new("ShaderNodeTexCoord")
    if noise:
        sc, c2, amt = noise
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = sc
        n.inputs["Detail"].default_value = 6
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.35, 0.65
        mr.inputs["To Max"].default_value = amt
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["A"].default_value, mx.inputs["B"].default_value = (*color, 1), (*c2, 1)
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        nt.links.new(n.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], mx.inputs["Factor"])
        nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    if bump:
        sc, st = bump
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = sc
        n.inputs["Detail"].default_value = 8
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = st
        bp.inputs["Distance"].default_value = 0.02
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def bsdf(m):
    return m.node_tree.nodes["Principled BSDF"]


def emission(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    return m


def volume(name, color=(1, 1, 1), density=1.0, noise_scale=3.0, lo=0.45, hi=0.7, aniso=0.2, radial=None,
           emit=None, emit_strength=0.0):
    """Noisy volume for a mesh domain. radial=(r0, r1): fades from full at r0 to none at r1 (object space).
    Returns (material, {"mapping": node, "density": node}) so a shot can drift the noise and raise the density."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = noise_scale, 5
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = lo, hi
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = density
    L(tc.outputs["Object"], mp.inputs["Vector"])
    L(mp.outputs["Vector"], n.inputs["Vector"])
    L(n.outputs["Fac"], mr.inputs["Value"])
    src = mr.outputs["Result"]
    if radial:
        ln = nt.nodes.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        rr = nt.nodes.new("ShaderNodeMapRange")
        rr.inputs["From Min"].default_value, rr.inputs["From Max"].default_value = radial
        rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = 1, 0
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "MULTIPLY"
        L(tc.outputs["Object"], ln.inputs[0])
        L(ln.outputs["Value"], rr.inputs["Value"])
        L(rr.outputs["Result"], mm.inputs[0])
        L(src, mm.inputs[1])
        src = mm.outputs[0]
    L(src, mul.inputs[0])
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (*color, 1)
    v.inputs["Anisotropy"].default_value = aniso
    if emit:
        v.inputs["Emission Color"].default_value = (*emit, 1)
        v.inputs["Emission Strength"].default_value = emit_strength
    L(mul.outputs[0], v.inputs["Density"])
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    L(v.outputs[0], o.inputs["Volume"])
    return m, {"mapping": mp, "density": mul, "volume": v}


# ---------- lights and camera ----------
def area(name, loc, target, power, size, color=(1, 1, 1), size_y=None):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.color, d.shape = power, color, "RECTANGLE"
    d.size, d.size_y = size, size_y or size
    ob = link(bpy.data.objects.new(name, d))
    ob.location = loc
    aim(ob, target)
    return ob


def point(name, loc, power, radius=0.1, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, "POINT")
    d.energy, d.color, d.shadow_soft_size = power, color, radius
    ob = link(bpy.data.objects.new(name, d))
    ob.location = loc
    return ob


def sun(name, direction, strength, angle=1.0, color=(1, 1, 1)):
    """direction: the way the light travels."""
    d = bpy.data.lights.new(name, "SUN")
    d.energy, d.color, d.angle = strength, color, math.radians(angle)
    ob = link(bpy.data.objects.new(name, d))
    ob.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    return ob


def aim(ob, target):
    v = Vector(target) - Vector(ob.location)
    ob.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()


def three_point(target=(0, 0, 0), r=4.0, power=1.0, warm=(1.0, 0.86, 0.68), cool=(0.62, 0.78, 1.0),
                rim=(1.0, 0.97, 0.92)):
    """The kit's light: warm key front-left and above, cool fill right, narrow rim behind. Power scales with r^2."""
    t = Vector(target)
    k = power * r * r
    return (area("Key", t + Vector((-0.62, -0.62, 0.75)) * r, t, 42 * k, r * 0.45, warm),
            area("Fill", t + Vector((0.85, -0.55, 0.2)) * r, t, 10 * k, r * 0.7, cool),
            area("Rim", t + Vector((0.45, 0.85, 0.55)) * r, t, 48 * k, r * 0.08, rim, size_y=r * 0.7))


def camera(fn, S, lens=50, fstop=None, focus=None, shake=0.0, seed=3):
    """fn(t) -> (location, target) or (location, target, lens[, roll degrees]). focus: None = target, or fn(t) -> point."""
    cd = bpy.data.cameras.new("Cam")
    cd.lens, cd.sensor_width, cd.sensor_fit = lens, 36, "VERTICAL"
    cd.sensor_height = 36
    cd.clip_start, cd.clip_end = 0.01, 5000
    cam = link(bpy.data.objects.new("Cam", cd))
    cam.rotation_mode = "QUATERNION"
    bpy.context.scene.camera = cam
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
    prev = None
    for f in range(-1, S.n + 2):
        t = f / FPS
        r = fn(t)
        loc, tgt = Vector(r[0]), Vector(r[1])
        if shake:
            loc += Vector(math.sin(t * k + seed * i) for i, k in enumerate((5.1, 6.3, 7.7))) * shake
        q = (tgt - loc).to_track_quat("-Z", "Y")
        if len(r) > 3:
            from mathutils import Quaternion
            q = q @ Quaternion((0, 0, 1), math.radians(r[3]))
        if prev and prev.dot(q) < 0:
            q.negate()
        prev = q.copy()
        cam.location, cam.rotation_quaternion = loc, q
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        if len(r) > 2 and r[2]:
            cd.lens = r[2]
            cd.keyframe_insert("lens", frame=f)
        if fstop:
            p = Vector(focus(t)) if focus else tgt
            cd.dof.focus_distance = max(0.02, (p - loc).length)
            cd.dof.keyframe_insert("focus_distance", frame=f)
    return cam


def track(owner, path, fn, S, step=1, index=-1):
    """Sample fn(t) onto owner.path at every frame. owner: object, light data, node socket, shape key, modifier..."""
    for f in range(-1, S.n + 2, step):
        v = fn(f / FPS)
        if index >= 0:
            getattr(owner, path)[index] = v
        else:
            setattr(owner, path, v)
        owner.keyframe_insert(path, index=index, frame=f)


def visible(ob, fn, S):
    """fn(t) -> bool, switched on frames (no interpolation)."""
    last = None
    for f in range(-1, S.n + 2):
        v = bool(fn(f / FPS))
        if v != last:
            ob.hide_render = not v
            ob.keyframe_insert("hide_render", frame=f)
            last = v


# ---------- engines ----------
def setup_eevee(s, samples):
    s.render.engine = "BLENDER_EEVEE"
    e = s.eevee
    e.taa_render_samples = samples or 48
    e.use_shadows = True
    e.use_raytracing = True
    for k, v in (("volumetric_tile_size", "4"), ("volumetric_samples", 96), ("use_volumetric_shadows", True)):
        if hasattr(e, k):
            setattr(e, k, v)


def setup_cycles(s, samples):
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "METAL"
    p.refresh_devices()
    for d in p.devices:
        d.use = d.type == "METAL"
    if not any(d.use for d in p.devices):
        raise RuntimeError("no Metal GPU")
    c = s.cycles
    c.device, c.samples, c.seed = "GPU", samples or 64, 7
    c.use_adaptive_sampling, c.adaptive_threshold = True, 0.05
    c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
    if hasattr(c, "denoising_use_gpu"):
        c.denoising_use_gpu = True
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.volume_bounces = BOUNCES
    c.transparent_max_bounces = 16
    c.sample_clamp_indirect = 6
    s.render.use_persistent_data = True


# ---------- run ----------
def main(here):
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--shot", required=True)
    p.add_argument("--frames", default="mid")
    p.add_argument("--engine")
    p.add_argument("--samples", type=int)
    p.add_argument("--scale", type=int, default=100)
    p.add_argument("--out")
    p.add_argument("--shots", default=os.path.join(here, "shots.json"))
    p.add_argument("--no-blur", action="store_true")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--save", action="store_true")
    a = p.parse_args(argv)
    rows = {r["id"]: r for r in json.load(open(a.shots))["shots"]}
    ids = list(SHOTS) if a.shot == "all" else a.shot.split(",")
    base = a.out or os.path.join(here, "out", "frames")
    for sid in ids:
        fn, engine, samples = SHOTS[sid]
        engine = a.engine or engine
        S = Shot(rows[sid])
        random.seed(sid)
        t0 = time.perf_counter()
        s = reset()
        s.frame_start, s.frame_end = 0, S.n - 1
        s.render.use_motion_blur = not a.no_blur
        s.render.motion_blur_shutter = 0.5
        try:
            fn(S)
        except Exception:
            import traceback
            print('[bsci] Error in', sid, traceback.format_exc().replace('\n', ' / '), flush=True)
            if len(ids) == 1:
                sys.exit(1)
            continue
        s.render.resolution_percentage = a.scale
        (setup_eevee if engine == "eevee" else setup_cycles)(s, a.samples or samples)
        for hook in getattr(S, "after_engine", []):
            hook(s, engine)
        out_dir = os.path.join(base, sid)
        os.makedirs(out_dir, exist_ok=True)
        if a.save:
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "scene.blend"))
        build = time.perf_counter() - t0
        n = S.n
        frames = {"all": range(n), "mid": [n // 2], "key": [0, n // 2, n - 1],
                  "five": [round(k * (n - 1) / 4) for k in range(5)]}.get(a.frames)
        if frames is None:
            frames = [int(x) for x in a.frames.split(",")]
        times = []
        for f in frames:
            path = os.path.join(out_dir, f"{f:04d}.png")
            if a.resume and os.path.exists(path) and os.path.getsize(path) > 1000:
                continue
            s.frame_set(f)
            s.render.filepath = path
            t = time.perf_counter()
            bpy.ops.render.render(write_still=True)
            times.append(time.perf_counter() - t)
        if times:
            rep = {"shot": sid, "engine": engine, "samples": a.samples or samples, "scale": a.scale,
                   "frames": len(times), "build_s": round(build, 1), "first_s": round(times[0], 2),
                   "s_per_frame": round(sum(times[1:] or times) / len(times[1:] or times), 2),
                   "total_s": round(sum(times) + build, 1)}
            with open(os.path.join(base, "timing.jsonl"), "a") as fh:
                fh.write(json.dumps(rep) + "\n")
            print("[bsci]", json.dumps(rep), flush=True)
