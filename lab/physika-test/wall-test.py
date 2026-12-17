"""Extra to the Physika trial: one concrete wall, hit by an iron ball, with chips and dust on.
The tower-split example has neither, so this is the shot that shows them.
  Blender -b --python-exit-code 1 -P lab/physika-test/wall-test.py -- OUT_DIR
Saves OUT_DIR/wall.blend, result.json and frames/0001.png.. (960x540). Ball reaches the wall at frame 13."""
import json, math, sys, time
from pathlib import Path
import bpy
import physika as v

out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
out.mkdir(parents=True, exist_ok=False)
FRAMES = 72
bpy.ops.wm.read_homefile(use_empty=True)
s = bpy.context.scene
s.render.fps, s.frame_start, s.frame_end = 24, 1, FRAMES


def material(name, color, rough, metal=0.0, bump=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if bump:
        noise, b = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
        noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 18, 8
        b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = bump, 0.02
        l.new(noise.outputs[0], b.inputs["Height"])
        l.new(b.outputs[0], p.inputs["Normal"])
    return m


bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.25))
floor = bpy.context.object
floor.name, floor.scale = "Floor", (60, 60, 0.5)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.ops.rigidbody.object_add(type="PASSIVE")
floor.rigid_body.collision_shape, floor.rigid_body.friction = "BOX", 0.8
floor.data.materials.append(material("Ground", (0.23, 0.2, 0.17), 0.9, bump=0.5))

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, segments=64, ring_count=32, location=(0.3, -5, 1.1))
ball = bpy.context.object
ball.name = "Ball"
bpy.ops.object.shade_smooth()
bpy.ops.rigidbody.object_add()
ball.rigid_body.kinematic, ball.rigid_body.mass, ball.rigid_body.collision_shape = True, 1400, "SPHERE"
for f in range(1, FRAMES + 1):   # 9 m/s, easing to a stop well past the wall
    y = -0.5 + 9 * (f - 13) / 24
    if y > 2:
        y = 2 + 2.5 * (1 - math.exp(-(y - 2) / 2.5))
    ball.location.y = y
    ball.keyframe_insert("location", frame=f)
ball.data.materials.append(material("Iron", (0.05, 0.05, 0.055), 0.35, metal=1))

bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 1.2))
wall = bpy.context.object
wall.name, wall.scale = "Wall", (5, 0.3, 2.4)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
wall.data.materials.append(material("Concrete", (0.46, 0.44, 0.41), 0.85, bump=0.35))

v.fracture(wall, material="concrete", count=350, seed=4, detail=3)
v.debris(wall)
v.smoke(wall, voxel=0.06)
w = s.rigidbody_world
w.substeps_per_frame, w.solver_iterations, w.point_cache.frame_end = 10, 20, FRAMES

bpy.ops.object.light_add(type="SUN", rotation=(math.radians(52), 0, math.radians(-38)))
bpy.context.object.data.energy, bpy.context.object.data.angle = 4, 0.02
s.world = bpy.data.worlds.new("Sky")
s.world.use_nodes = True
s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.62, 0.8, 1)
s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
bpy.ops.object.camera_add(location=(4.6, -7.2, 1.9))
cam = s.camera = bpy.context.object
target = bpy.data.objects.new("Aim", None)
s.collection.objects.link(target)
target.location = (0, 0.3, 1.0)
c = cam.constraints.new("TRACK_TO")
c.target, c.track_axis, c.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"
cam.data.lens = 35

blend = str(out / "wall.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
t = time.perf_counter()
report = v.bake()
seconds = time.perf_counter() - t
bpy.ops.wm.save_as_mainfile(filepath=blend)
(out / "result.json").write_text(json.dumps(dict(seconds=seconds, report=report), indent=1, default=str))
print("BAKE", seconds, {k: report[k] for k in ("breaks", "timings") if k in report}, flush=True)

r = s.render
r.engine, s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "CYCLES", "CPU", 48, True
r.resolution_x, r.resolution_y, r.resolution_percentage = 960, 540, 100
r.use_motion_blur, r.motion_blur_shutter = True, 0.5
s.view_settings.view_transform = "AgX"
r.image_settings.file_format = "PNG"
t = time.perf_counter()
r.filepath = str(out / "frames" / "####")
bpy.ops.render.render(animation=True)
print("RENDER", time.perf_counter() - t, flush=True)
