"""Blender Studio's CC0 realistic hand (Human Base Meshes 1.4.1) -> assets/hand.blend: centimetres, 19 bones, weights.
Blender -b --factory-startup --disable-autoexec -P make_hand.py -- human_base_meshes_bundle.blend"""
import os
import sys

import bpy
from mathutils import Vector

src = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(src) as (a, b):
    b.objects = ['Hand  - Realistic']
o = b.objects[0]
C = bpy.context
C.scene.collection.objects.link(o)
o.name = "Hand"
for m in list(o.modifiers):
    C.view_layer.objects.active = o
    m.levels = m.render_levels = m.total_levels
    bpy.ops.object.modifier_apply(modifier=m.name)
for v in o.data.vertices:
    v.co *= 100
J = {"hand": [(.3, 0, 1.5), (.9, .1, -4.5)],
     "thumb": [(2.3, .9, -1.8), (5.9, 1.9, -6.6), (7.75, 2.35, -9.6), (8.85, 2.35, -11.9)],
     "index": [(3.4, .2, -5.0), (3.85, -.1, -9.6), (4.5, -.1, -14.1), (5.1, .5, -16.7), (5.35, 1.3, -19.1)],
     "middle": [(1.2, .1, -5.0), (1.1, -.2, -10.0), (1.5, -.3, -14.9), (1.8, .5, -17.8), (1.8, 1.5, -20.5)],
     "ring": [(-.6, .2, -5.0), (-1.0, .0, -9.6), (-1.35, .15, -14.2), (-1.3, 1.15, -17.1), (-1.2, 2.1, -19.6)],
     "pinky": [(-2.2, .4, -4.8), (-3.3, .6, -8.8), (-4.45, 1.2, -13.2), (-4.9, 1.8, -15.4), (-5.0, 2.1, -17.2)]}
ar = bpy.data.armatures.new("HandRig")
A = bpy.data.objects.new("HandRig", ar)
C.scene.collection.objects.link(A)
C.view_layer.objects.active = A
bpy.ops.object.mode_set(mode="EDIT")
h = ar.edit_bones.new("hand"); h.head, h.tail = J["hand"]
w = ar.edit_bones.new("wrist"); w.head, w.tail = (.4, -.4, 8.2), (.3, 0, 1.5); h.parent = w
for f, pts in J.items():
    if f == "hand":
        continue
    prev = h
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        e = ar.edit_bones.new(f"{f}{i}"); e.head, e.tail = p, q
        e.parent = prev; prev = e
bpy.ops.object.mode_set(mode="OBJECT")
o.select_set(True); A.select_set(True); C.view_layer.objects.active = A
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
print("HAND", len(o.data.vertices), [g.name for g in o.vertex_groups], sum(1 for v in o.data.vertices if not v.groups), "unweighted")
bpy.data.libraries.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets/hand.blend"), {o, A}, compress=True)
