"""The scanned tokay (DigitalLife3D, CC BY-NC 4.0) posed by our own forward kinematics.

World: glass is the plane y = 0, the gecko is on the -y side, the room (camera) on +y, z is up. The scan is scaled x10
(body about 6.5 units). Any limb can take its pose from any moment of the scanned climb; roots are placed per shot.
"""
import math
import os

import bpy
from mathutils import Matrix, Quaternion, Vector

import bsci as B

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "out/assets/climb/m.glb")
K = 10.0
GOLD = (1.0, .62, .12)
SUF = "_rig.Tokay"
LIMB = {"HR": "shoulder.R", "HL": "shoulder.L", "FR": "thigh.R", "FL": "thigh.L"}
PEEL = 28
TOES = {"HR": ["front.R_toe_1", "front.R_toe_1.001", "front.R_toe_1.002", "front.R_toe_1.003", "right_front_toe_5.001"],
        "HL": ["front.L_toe_1", "front.L_toe_1.002", "front.L_toe_1.004", "front.L_toe_1.006", "front.L_toe_1.008"],
        "FR": ["back.R_toe_1", "back.R_toe_1.002", "back.R_toe_1.004", "back.R_toe_1.006", "back.R_toe_1.008"],
        "FL": ["back.L_toe_1", "back.L_toe_1.002", "back.L_toe_1.004", "back.L_toe_1.006", "back.L_toe_1.008"]}


def contact_glow(m, shader_out, eps, strength, color=GOLD, level=None, mask=None):
    """Adds gold light to a material where the surface is within eps of the glass (world y > -eps). Returns the level node."""
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    geo, sep = N("ShaderNodeNewGeometry"), N("ShaderNodeSeparateXYZ")
    L(geo.outputs["Position"], sep.inputs[0])
    mr = N("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -eps, -eps * .25
    L(sep.outputs["Y"], mr.inputs["Value"])
    lv = N("ShaderNodeValue")
    lv.outputs[0].default_value = strength
    mul = N("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    L(mr.outputs["Result"], mul.inputs[0]), L(lv.outputs[0], mul.inputs[1])
    src = mul.outputs[0]
    if mask is not None:
        mu = N("ShaderNodeMath")
        mu.operation = "MULTIPLY"
        L(src, mu.inputs[0]), L(mask, mu.inputs[1])
        src = mu.outputs[0]
    em, add = N("ShaderNodeEmission"), N("ShaderNodeAddShader")
    em.inputs["Color"].default_value = (*color, 1)
    L(src, em.inputs["Strength"])
    L(shader_out, add.inputs[0]), L(em.outputs[0], add.inputs[1])
    o = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    L(add.outputs[0], o.inputs["Surface"])
    return lv.outputs[0]


LIVE = []


class Gecko:
    def __init__(self, glow=0.0, eps=.05):
        LIVE[:] = [self]
        before = set(bpy.data.objects)
        sc = bpy.context.scene
        bpy.ops.import_scene.gltf(filepath=SRC)
        new = [o for o in bpy.data.objects if o not in before]
        self.mesh = next(o for o in new if o.type == "MESH" and o.name.startswith("mesh.Tokay"))
        self.rig = next(o for o in new if o.type == "ARMATURE")
        rw = self.rig.matrix_world.copy()
        self.W0 = Matrix.Scale(K, 4) @ rw                       # armature space -> our world, before placing
        self.bones = [b for b in self.rig.data.bones]
        self.name = {b.name.replace(SUF, ""): b for b in self.bones}
        self.rest = {b.name: (b.parent.matrix_local.inverted() @ b.matrix_local if b.parent else b.matrix_local.copy()) for b in self.bones}
        self.base = []                                          # basis matrices at every source frame
        for f in range(0, 104):
            sc.frame_set(max(2, f))
            self.base.append({p.name: p.matrix_basis.copy() for p in self.rig.pose.bones})
        self.rig.animation_data_clear()
        self.rig.parent = None
        for o in new:
            if o not in (self.mesh, self.rig):
                o.hide_render = True
                if o.type == "MESH":
                    bpy.data.objects.remove(o)
        mw = self.mesh.matrix_world.copy()
        self.mesh.parent = None
        self.mesh.matrix_world = Matrix()
        import bmesh                                           # the glTF splits vertices at texture seams: weld them
        bm = bmesh.new()
        bm.from_mesh(self.mesh.data)
        n0 = len(bm.verts)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=max(self.mesh.dimensions) * 1e-5)
        print(">> weld", n0, len(bm.verts))
        bm.to_mesh(self.mesh.data)
        bm.free()
        if self.mesh.data.has_custom_normals:
            with bpy.context.temp_override(object=self.mesh, active_object=self.mesh):
                bpy.ops.mesh.customdata_custom_splitnormals_clear()
        self.mesh.data.polygons.foreach_set("use_smooth", [True] * len(self.mesh.data.polygons))
        for md in self.mesh.modifiers:
            if md.type == "ARMATURE":
                md.object = self.rig
        self.mesh.parent = self.rig
        self.mesh.matrix_parent_inverse = Matrix()
        self.mesh.matrix_basis = Matrix()
        sub = B.subsurf(self.mesh, 2)
        self.order = []
        def walk(b):
            self.order.append(b)
            for c in b.children:
                walk(c)
        for b in self.bones:
            if not b.parent:
                walk(b)
        at = self.mesh.data.attributes.new("pad", "FLOAT", "POINT")       # 1 on the toes, 0 elsewhere
        toe = {i for i, v in enumerate(self.mesh.vertex_groups) if "toe" in v.name}
        for v in self.mesh.data.vertices:
            at.data[v.index].value = sum(q.weight for q in v.groups if q.group in toe)
        self.material(glow, eps)

    def crop(self, root):
        """Keep only the part of the skin that follows `root` and its children (the cut is always out of frame)."""
        import bmesh
        names = set(self.under(root))
        ids = {i for i, v in enumerate(self.mesh.vertex_groups) if v.name in names}
        bad = [v.index for v in self.mesh.data.vertices if sum(q.weight for q in v.groups if q.group in ids) < .25]
        bm = bmesh.new()
        bm.from_mesh(self.mesh.data)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[i] for i in bad], context="VERTS")
        bm.to_mesh(self.mesh.data)
        bm.free()

    def material(self, glow, eps):
        m = self.mesh.data.materials[0]
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Roughness"].default_value = .42
        b.inputs["Specular IOR Level"].default_value = .45
        b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = .18, .3
        b.inputs["Subsurface Weight"].default_value = .18
        b.inputs["Subsurface Radius"].default_value = (1, .45, .3)
        b.inputs["Subsurface Scale"].default_value = .06
        b.subsurface_method = "BURLEY"
        nt = m.node_tree                                        # richer spots: the scan is a little washed out
        lk = next((l for l in nt.links if l.to_socket == b.inputs["Base Color"]), None)
        if lk:
            src = lk.from_socket
            hs = nt.nodes.new("ShaderNodeHueSaturation")
            hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = 1.35, .86
            nt.links.new(src, hs.inputs["Color"]), nt.links.new(hs.outputs[0], b.inputs["Base Color"])
        self.mat, self.bsdf = m, b
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "pad"
        bw, mr, mu = nt.nodes.new("ShaderNodeRGBToBW"), nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMath")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .02, .22      # the ridges stay readable
        mr.inputs["To Min"].default_value = .25
        mu.operation = "MULTIPLY"
        nt.links.new(src, bw.inputs[0]), nt.links.new(bw.outputs[0], mr.inputs["Value"])
        nt.links.new(mr.outputs[0], mu.inputs[0]), nt.links.new(at.outputs["Fac"], mu.inputs[1])
        self.glow = contact_glow(m, b.outputs[0], eps, glow, mask=mu.outputs[0])

    # ---------- poses ----------
    def source(self, f):
        f = B.clamp(f, 0, 103)
        i = min(int(f), 102)
        k = f - i
        A, C = self.base[i], self.base[i + 1]
        return {n: A[n].lerp(C[n], k) for n in A} if k > 1e-4 else dict(A)

    def under(self, root):
        out, st = [], [self.name[root]]
        while st:
            b = st.pop()
            out.append(b.name)
            st += list(b.children)
        return out

    def mix(self, body, **limb):
        """body frame plus per-limb source frames: mix(24, HL=12, FR=40)."""
        P = self.source(body)
        for k, f in limb.items():
            Q = self.source(f)
            for n in self.under(LIMB[k]):
                P[n] = Q[n]
        return P

    def toes(self, P, limb, f, only=None, skip=()):
        """Take the toes of a limb from another source frame (0 flat .. curled)."""
        Q = self.source(f)
        for i, r in enumerate(TOES[limb]):
            if i in skip or (only is not None and i not in only):
                continue
            for n in self.under(r):
                P[n] = Q[n]
        return P

    def turn(self, P, bone, axis, deg):
        n = self.name[bone].name
        P[n] = P[n] @ Matrix.Rotation(math.radians(deg), 4, axis)

    def fk(self, P):
        M = {}
        for b in self.order:
            r = self.rest[b.name] @ P[b.name]
            M[b.name] = M[b.parent.name] @ r if b.parent else r
        return M

    def at(self, M, bone, root=None, tail=False):
        b = self.name[bone]
        p = M[b.name] @ (Vector((0, b.length, 0)) if tail else Vector())
        return (root or Matrix()) @ self.W0 @ p

    def skin(self, P, pick=None):
        """Posed skin points in our world before the root transform (numpy-free linear blend on the base mesh)."""
        M = self.fk(P)
        D = {b.name: M[b.name] @ b.matrix_local.inverted() for b in self.bones}
        vg = [g.name for g in self.mesh.vertex_groups]
        out = []
        for v in self.mesh.data.vertices:
            gs = [(vg[g.group], g.weight) for g in v.groups if g.weight > 0]
            if pick and sum(w for n, w in gs if n in pick) < .6:
                continue
            s = sum(w for _, w in gs) or 1
            p, q = Vector(), Vector()
            for n, w in gs:
                p += (D[n] @ v.co) * (w / s)
                q += (D[n].to_3x3() @ v.normal) * (w / s)
            out.append((self.W0 @ p, (self.W0.to_3x3() @ q).normalized()))
        return out

    def animate(self, S, pose, root, step=1):
        """pose(t) -> basis dict; root(t) -> 4x4 in our world."""
        pb = self.rig.pose.bones
        for p in pb:
            p.rotation_mode = "QUATERNION"
        self.rig.rotation_mode = "QUATERNION"
        prev = {}
        for f in range(-1, S.n + 2, step):
            t = f / B.FPS
            P = pose(t)
            for n, m in P.items():
                lo, q, sc = m.decompose()
                if n in prev and prev[n].dot(q) < 0:
                    q.negate()
                prev[n] = q.copy()
                p = pb[n]
                p.location, p.rotation_quaternion, p.scale = lo, q, sc
                p.keyframe_insert("location", frame=f), p.keyframe_insert("rotation_quaternion", frame=f)
            lo, q, sc = (root(t) @ self.W0).decompose()
            if "root" in prev and prev["root"].dot(q) < 0:
                q.negate()
            prev["root"] = q.copy()
            r = self.rig
            r.location, r.rotation_quaternion, r.scale = lo, q, sc
            r.keyframe_insert("location", frame=f), r.keyframe_insert("rotation_quaternion", frame=f)
        r.scale = sc

    def spin(self, P, bone, Q):
        """Turn a bone about its own head by a world rotation Q (3x3 or quaternion), children follow."""
        b = self.name[bone]
        M = self.fk(P)
        W = self.W0.to_quaternion()
        q = (W.inverted() @ (Q if isinstance(Q, Quaternion) else Q.to_quaternion()) @ W)
        m = M[b.name]
        new = Matrix.Translation(m.translation) @ q.to_matrix().to_4x4() @ Matrix.Translation(-m.translation) @ m
        par = M[b.parent.name] @ self.rest[b.name] if b.parent else self.rest[b.name]
        P[b.name] = par.inverted() @ new

    def aim(self, P, bone, child, d, k=1.0):
        """Swing `bone` so the line from its head to `child`'s head points along the world direction d (k: how far)."""
        M = self.fk(P)
        v = self.at(M, child) - self.at(M, bone)
        q = v.rotation_difference(Vector(d))
        self.spin(P, bone, Quaternion().slerp(q, k))

    # ---------- the one-toe hang ----------
    def hang_pose(self, toe=1, reach=1.0, flail=0.0, curl=0.0):
        """Right hand up and planted by one toe; the other toes bent back, the other limbs dangling. flail: -1..1 wriggle."""
        P = self.mix(24, HL=34, FR=34, FL=12)
        self.toes(P, "HR", 15, skip=(toe,))
        for i, r in enumerate(TOES["HR"]):
            if i != toe:                                                                       # plainly off the glass
                self.spin(P, r, Matrix.Rotation(math.radians(PEEL), 3, "X"))
        P[self.name["upper_arm.R"].name] = P[self.name["upper_arm.R"].name] @ Matrix.Scale(1.42, 4)      # stretched by the weight
        for b, d in (("spine.002", -6), ("spine.003", -10), ("head.001", -30)):               # head leans off the arm
            self.spin(P, b, Matrix.Rotation(math.radians(d), 3, "Y"))
        self.aim(P, "shoulder.R", "upper_arm.R", (.62, .12, .78), .9)
        self.aim(P, "upper_arm.R", "forearm.R", (.30, .10, .95), reach)
        self.aim(P, "forearm.R", TOES["HR"][toe], (.20, .10, .98), reach)
        self.aim(P, "upper_arm.L", "hand.L", (-.75, -.02, -.62 + .25 * flail), .85)
        self.aim(P, "hand.L", "front.L_toe_1.004", (-.55, .25, -.75 + .3 * flail), .8)
        self.aim(P, "shin.L", "foot.L", (-.62, .05, -.75 - .2 * flail), .8)
        self.aim(P, "shin.R", "foot.R", (.75, .05, -.6 + .25 * flail), .8)
        # the palm: pad of the planted toe flat against the glass, pointing straight up
        names = set(self.under(TOES["HR"][toe]))
        for _ in range(4):
            phi = self.hang_tilt(P, toe)
            pts = self.skin(P, pick=names)
            n = sum((n for _, n in self._pad(pts)), Vector()).normalized()
            self.spin(P, "forearm.R", n.rotation_difference(Vector((0, 1, 0))))
            M = self.fk(P)
            tip = sorted(pts, key=lambda q: -(q[0] - self.at(M, TOES["HR"][toe])).length)[:6]
            v = sum((p for p, _ in tip), Vector()) / 6 - self.at(M, TOES["HR"][toe])
            self.spin(P, "forearm.R", Matrix.Rotation(-math.atan2(v.x, v.z) - phi, 3, "Y"))
        phi = self.hang_tilt(P, toe)
        for i, (b, c) in enumerate((("Tail", "Tail.001"), ("Tail.001", "Tail.002"), ("Tail.002", "Tail.003"))):
            d = -phi + math.radians((-4, 3, 10)[i] + 10 * flail * i)                                    # plumb, with a lazy tip
            self.aim(P, b, c, (-math.sin(d), -.02 + .02 * i, -math.cos(d)), .85)
        if curl:
            self.spin(P, TOES["HR"][toe], Matrix.Rotation(math.radians(curl), 3, "X"))
        return P

    def _pad(self, pts):
        """The sole side of a toe: points whose normal is within 60 degrees of the mean sole direction."""
        pts = list(pts)
        side = Vector((0, 1, 0))
        for _ in range(3):
            sel = [(p, n) for p, n in pts if n.dot(side) > .5]
            side = sum((n for _, n in sel), Vector()).normalized()
        return sel

    def hang_tilt(self, P, toe=1):
        """Roll of the whole animal (about y) that puts its weight straight below the planted toe."""
        M = self.fk(P)
        a = self.at(M, TOES["HR"][toe])
        c = (self.at(M, "spine.001") + self.at(M, "spine.002") * 2 + self.at(M, "spine")) / 4 - a
        return math.atan2(c.x, -c.z)

    def hang_root(self, P, toe=1):
        """Root that puts that pad on the glass at the origin. Returns (root, contact pivot before the root)."""
        names = set(self.under(TOES["HR"][toe]))
        R = Matrix.Rotation(self.hang_tilt(P, toe), 4, "Y")
        pad = [(R @ p, R.to_3x3() @ n) for p, n in self._pad(self.skin(P, pick=names))]
        a = sum((p for p, _ in pad), Vector()) / len(pad)
        ys = sorted((p.y for p, _ in pad), reverse=True)
        return Matrix.Translation((-a.x, -ys[len(ys) // 5] + .004, -a.z)) @ R, a
