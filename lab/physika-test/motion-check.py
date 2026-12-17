"""Measure a tower-split bake: Blender -b OUT/scene.blend -P motion-check.py
Prints movement before the hit, frame-to-frame movement at the end, and pieces sunk into the floor."""
import bpy, numpy as np
s = bpy.context.scene
objs = [o for o in s.rigidbody_world.collection.all_objects if o.rigid_body.type == "ACTIVE" and not o.rigid_body.kinematic]
corners = [np.array([v.co[:] for v in o.data.vertices]) for o in objs]
pos = []
for f in range(1, s.frame_end + 1):
    s.frame_set(f)
    m = np.array([o.matrix_world for o in objs], np.float64)
    pos.append(m[:, :3, 3].copy())
    if f in (1, 20, s.frame_end):
        low = np.array([(c @ r[:3, :3].T + r[:3, 3])[:, 2].min() for c, r in zip(corners, m)])
        print(f"CHECK frame {f}: lowest corner {low.min():.3f} m; pieces >5 cm into floor {(low < -.05).sum()}, >50 cm {(low < -.5).sum()}")
p = np.array(pos)
d = np.linalg.norm(p[19] - p[0], axis=1)
print(f"CHECK moved by frame 20: median {np.median(d)*1000:.1f} mm, max {d.max()*1000:.1f} mm")
v = np.linalg.norm(np.diff(p[-25:], axis=0), axis=2) * 1000
for a, b in ((0, 12), (12, 24)):
    w = v[a:b]
    print(f"CHECK mm per frame, frames {120+a}-{120+b}: median {np.median(w):.2f}, 95% {np.percentile(w,95):.2f}, max {w.max():.1f}; pieces moving >2 mm {100*(np.median(w,axis=0)>2).mean():.1f}%")
dv = np.diff(p[-13:], axis=0)
flip = ((dv[1:] * dv[:-1]).sum(2) < 0) & (np.linalg.norm(dv[1:], axis=2) > .005) & (np.linalg.norm(dv[:-1], axis=2) > .005)
print(f"CHECK pieces reversing direction at >5 mm/frame at least 3 times in the last 12 frames: {(flip.sum(0) >= 3).sum()} of {len(objs)}")
