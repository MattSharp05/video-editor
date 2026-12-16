"""Seeded Mantaflow bake of the eruption's steam column, kept as VDB frames.

Blender -b --factory-startup -P film/sim.py -- [--res 176] [--frames 330] [--out film/out/sim/column]
Frame 1 is just before the launch; the jet climbs to about frame 45, pulses until 250 and dies by 330.
1 unit = 10 m: the column tops out about 4.5 units up, an Old Faithful-sized eruption.
"""
import argparse
import json
import math
import os
import random
import sys
import time

import bpy

BREEZE = -.5

p = argparse.ArgumentParser()
p.add_argument("--kind", default="column", choices=("column", "puff"))      # puff: one drop turning to steam
p.add_argument("--res", type=int, default=200)
p.add_argument("--frames", type=int, default=330)
p.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "sim", "column"))
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.frame_start, s.frame_end, s.render.fps = 1, a.frames, 30

PUFF = a.kind == "puff"
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 1.5 if PUFF else 4.0))
dom = bpy.context.object
dom.scale = (3.6, 3.0, 3.0) if PUFF else (6.0, 3.8, 8.0)
bpy.ops.object.transform_apply(location=False, scale=True)
m = dom.modifiers.new("Fluid", "FLUID")
m.fluid_type = "DOMAIN"
d = m.domain_settings
d.domain_type, d.resolution_max, d.use_noise = "GAS", a.res, False
d.cache_type, d.cache_directory = "ALL", a.out
d.cache_frame_start, d.cache_frame_end, d.cache_data_format = 1, a.frames, "OPENVDB"
d.use_dissolve_smoke, d.dissolve_speed, d.use_dissolve_smoke_log = True, 46, True
d.vorticity, d.alpha, d.beta = .25, .6, 1.0
d.use_adaptive_timesteps, d.timesteps_max, d.cfl_condition = True, 8, 4
# a breeze toward +x: tilt gravity, so the buoyant steam leans. (A wind force field, even at strength 0.2, stopped the jet dead.)
d.gravity = (0, 0, -1.2) if PUFF else (-BREEZE, 0, -2.0)
for side in ("front", "back", "left", "right", "top"):
    setattr(d, f"use_collision_border_{side}", False)

r = random.Random(11)
env = lambda f: max(0, min(1, (f - 3) / 22)) ** 1.3 * (1 - max(0, min(1, (f - 235) / 70)))
# a main jet and two thinner ones that lean, so the column breaks into fingers
for i, (rad, lean, v0) in enumerate(((.12, (0, 0), 18), (.085, (1.0, .3), 15), (.085, (-.9, -.4), 14)) if not PUFF else ()):
    bpy.ops.mesh.primitive_cylinder_add(radius=rad, depth=.22, location=(.05 * lean[0], .05 * lean[1], .16))
    q = bpy.context.object.modifiers.new("Fluid", "FLUID")
    q.fluid_type = "FLOW"
    q = q.flow_settings
    q.flow_type, q.flow_behavior, q.density, q.temperature, q.use_initial_velocity, q.subframes = "SMOKE", "INFLOW", 1.6, 1.3, True, 3
    for f in range(1, a.frames + 1, 3):
        e = env(f)
        pulse = .70 + .30 * max(0, math.sin(f * (.21 + .05 * i) + i * 2)) + .12 * r.uniform(-1, 1)
        q.velocity_coord = (lean[0] + r.uniform(-1, 1), lean[1] + r.uniform(-1, 1), v0 * max(.04, e) * pulse)
        q.density = 1.6 * min(1, e * 2.5)
        q.keyframe_insert("velocity_coord", frame=f)
        q.keyframe_insert("density", frame=f)
if PUFF:                                    # a small hot ball that pushes outward hard, then stops
    d.dissolve_speed, d.vorticity = 130, .35
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=.14, location=(0, 0, .18))
    q = bpy.context.object.modifiers.new("Fluid", "FLUID")
    q.fluid_type = "FLOW"
    q = q.flow_settings
    q.flow_type, q.flow_behavior, q.density, q.temperature, q.use_initial_velocity, q.subframes = "SMOKE", "INFLOW", 1.5, 1.0, True, 3
    for f, v, on in ((1, 4.0, True), (12, 7.0, True), (30, 16.0, True), (60, 12.0, True), (61, 0, False)):
        q.velocity_normal, q.use_inflow = v, on
        q.keyframe_insert("velocity_normal", frame=f)
        q.keyframe_insert("use_inflow", frame=f)
bpy.context.view_layer.objects.active = dom
t = time.perf_counter()
print("[sim]", bpy.ops.fluid.bake_all())
dt = time.perf_counter() - t
size = sum(os.path.getsize(os.path.join(w, f)) for w, _, fs in os.walk(a.out) for f in fs) / 1e6
rep = {"sim": a.kind, "res": a.res, "frames": a.frames, "bake_s": round(dt, 1), "cache_mb": round(size)}
json.dump(rep, open(os.path.join(a.out, "bake.json"), "w"))
print("[sim]", json.dumps(rep), flush=True)
