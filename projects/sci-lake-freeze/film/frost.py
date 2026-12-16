"""Ice growing: crystals that branch across the water (geometry nodes), and toy water molecules that lock into ice."""
import heapq

from lake import *   # noqa: F401,F403
from lake import new_mat


# ---------- crystal growth ----------
def tree(nx, ny, step, seeds, seed=0, jitter=.10, rough=2.2):
    """Shortest paths from the seeds over a triangular grid with random edge costs: branches keep the 60 degree
    angles of real ice. Returns points, parent links, arrival cost, and how much crystal hangs off each point."""
    r = random.Random(seed)
    P = []
    for j in range(ny):
        for i in range(nx):
            P.append(((i + .5 * (j % 2) - nx / 2) * step + r.gauss(0, jitter) * step, (j - ny / 2) * step * .866 + r.gauss(0, jitter) * step))
    idx = lambda i, j: j * nx + i
    nb = [[] for _ in P]
    for j in range(ny):
        for i in range(nx):
            o = j % 2
            for di, dj in ((1, 0), (o, 1), (o - 1, 1)):
                a, b = i + di, j + dj
                if 0 <= a < nx and 0 <= b < ny:
                    c = step * (1 + rough * r.random() ** 2)
                    nb[idx(i, j)].append((idx(a, b), c))
                    nb[idx(a, b)].append((idx(i, j), c))
    cost, par, hp = [1e9] * len(P), [-1] * len(P), []
    for (x, y, t0) in seeds:
        k = min(range(len(P)), key=lambda q: (P[q][0] - x) ** 2 + (P[q][1] - y) ** 2)
        cost[k] = t0
        heapq.heappush(hp, (t0, k))
    order = []
    while hp:
        c, k = heapq.heappop(hp)
        if c > cost[k]:
            continue
        order.append(k)
        for q, w in nb[k]:
            if c + w < cost[q]:
                cost[q], par[q] = c + w, k
                heapq.heappush(hp, (c + w, q))
    load = [1.0] * len(P)
    for k in reversed(order):
        if par[k] >= 0:
            load[par[k]] += load[k]
    return P, par, cost, load


def crystal_group():
    """GN: drop what the front has not reached, turn edges into curves, thicken with age, sweep a flat six-sided bar."""
    g = bpy.data.node_groups.get("IceGrow")
    if g:
        return g
    g = bpy.data.node_groups.new("IceGrow", "GeometryNodeTree")
    I = g.interface.new_socket
    I("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    I("Front", in_out="INPUT", socket_type="NodeSocketFloat")
    I("Width", in_out="INPUT", socket_type="NodeSocketFloat")
    I("Material", in_out="INPUT", socket_type="NodeSocketMaterial")
    I("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = NT(g)
    gi, go = n("NodeGroupInput"), n("NodeGroupOutput")

    def attr(name):
        a = n("GeometryNodeInputNamedAttribute", {"Name": name}, data_type="FLOAT")
        return next(o for o in a.outputs if o.name == "Attribute" and o.enabled)
    age = n.math("SUBTRACT", gi.outputs["Front"], attr("cost"))
    dele = n("GeometryNodeDeleteGeometry", {"Geometry": gi.outputs["Geometry"], "Selection": n("FunctionNodeCompare", {0: age, 1: 0.0}, operation="LESS_THAN").outputs[0]})
    m2c = n("GeometryNodeMeshToCurve", {0: dele.outputs[0]})
    rad = n.math("MULTIPLY", n.math("MULTIPLY", attr("thick"), n.remap(age, 0, .55, .05, 1)), gi.outputs["Width"])
    sr = n("GeometryNodeSetCurveRadius", {"Curve": m2c.outputs[0], "Radius": rad})
    cc = n("GeometryNodeCurvePrimitiveCircle", {"Resolution": 6, "Radius": 1.0})
    sq = n("GeometryNodeTransform", {"Geometry": cc.outputs[0]})
    sq.inputs["Scale"].default_value = (1, .45, 1)
    c2m = n("GeometryNodeCurveToMesh", {"Curve": sr.outputs[0], "Profile Curve": sq.outputs[0], "Fill Caps": True})
    if "Scale" in c2m.inputs:                    # Blender 5: radius is no longer applied by itself
        rd = n("GeometryNodeInputRadius")
        n.link(rd.outputs[0], c2m.inputs["Scale"])
    sm = n("GeometryNodeSetMaterial", {0: c2m.outputs[0], "Material": gi.outputs["Material"]})
    n.link(sm.outputs[0], go.inputs[0])
    return g


def set_gn(md, name, value):
    """Blender 5.3: inputs live on md.properties.inputs.<identifier>.value."""
    ident = next(i.identifier for i in md.node_group.interface.items_tree if i.item_type == "SOCKET" and i.in_out == "INPUT" and i.name == name)
    p = getattr(md.properties.inputs, ident)
    p.value = value
    return p


def crystal_mat(name="Crystal", glow=.25):
    m = B.mat(name, (.80, .94, 1.0), .12, trans=.65, ior=1.31, coat=.6, emit=(.50, .85, 1), emit_strength=glow)
    return m


def crystals(S, front, seeds, nx=90, ny=110, step=.06, width=.028, seed=0, z=0.0, mat_=None, rough=2.2, name="Crystals"):
    """front(t): how far (in path cost, about 1.6x distance) the ice has run. Returns (object, tree)."""
    P, par, cost, load = tree(nx, ny, step, seeds, seed, rough=rough)
    me = bpy.data.meshes.new(name)
    top = max(load)
    me.from_pydata([(x, y, z) for x, y in P], [(k, p) for k, p in enumerate(par) if p >= 0], [])
    for nm, vals in (("cost", cost), ("thick", [max(.10, (l / top) ** .36) for l in load])):
        a = me.attributes.new(nm, "FLOAT", "POINT")
        a.data.foreach_set("value", vals)
    ob = B.link(bpy.data.objects.new(name, me))
    md = ob.modifiers.new("Grow", "NODES")
    md.node_group = crystal_group()
    set_gn(md, "Width", width)
    set_gn(md, "Material", mat_ or crystal_mat())
    B.track(set_gn(md, "Front", 0.0), "value", front, S)
    return ob, (P, par, cost, load)


def skim(S, front, data, nx, ny, mat_, z=0.0, lag=.35, name="Skim"):
    """The sheet that closes behind the crystals: a grid carrying the same arrival cost. mat_(n, age_socket) -> shader."""
    P, _, cost, _ = data
    fs = []
    for j in range(ny - 1):
        o = j % 2
        for i in range(nx - 1):
            a, b, c, d = j * nx + i, j * nx + i + 1, (j + 1) * nx + i, (j + 1) * nx + i + 1
            fs += [(a, b, d), (a, d, c)] if o else [(a, b, c), (b, d, c)]
    m, n = new_mat(name + "M")
    ob = B.mesh(name, [(x, y, z) for x, y in P], fs, m)
    at = ob.data.attributes.new("cost", "FLOAT", "POINT")
    at.data.foreach_set("value", cost)
    c = n("ShaderNodeAttribute", attribute_name="cost").outputs["Fac"]
    v = n("ShaderNodeValue")
    B.track(v.outputs[0], "default_value", lambda t: front(t) - lag, S)
    age = n.math("SUBTRACT", v.outputs[0], c)
    sh = mat_(n, age)
    n("ShaderNodeOutputMaterial", {"Surface": sh})
    return ob


# ---------- molecules ----------
RED, WHT = (.85, .03, .02), (.93, .95, .98)


def molecule_mesh(red=RED):
    """One water molecule as a toy: a red ball with two white ears, 104.5 degrees apart. Lies in the XZ plane."""
    key = f"mol{red}"
    if key in B.CACHE:
        return B.CACHE[key]
    V, F, M = [], [], []
    for (x, z, r, mi) in ((0, 0, .27, 0), (.26 * sin(.912), .26 * cos(.912), .165, 1), (-.26 * sin(.912), .26 * cos(.912), .165, 1)):
        b, na, nr = len(V), 40, 24
        for i in range(nr + 1):
            for j in range(na):
                th, ph = pi * i / nr, 2 * pi * j / na
                V.append((x + r * sin(th) * cos(ph), r * sin(th) * sin(ph), z + r * cos(th)))
        for i in range(nr):
            for j in range(na):
                F.append((b + i * na + j, b + i * na + (j + 1) % na, b + (i + 1) * na + (j + 1) % na, b + (i + 1) * na + j))
                M.append(mi)
    me = bpy.data.meshes.new(key)
    me.from_pydata(V, [], F)
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    me.polygons.foreach_set("material_index", M)
    me.materials.append(B.mat("MolO", red, .25, coat=.7, sss=.1, sss_scale=.05, fast_sss=True))
    me.materials.append(B.mat("MolH", WHT, .28, coat=.6, sss=.1, sss_scale=.05, fast_sss=True))
    B.CACHE[key] = me
    return me


def honeycomb(cols, rows, d=.78):
    """Corners of a sheet of hexagons (side d) in XZ, centred."""
    pts = []
    for j in range(rows):
        for i in range(cols):
            x = i * d * math.sqrt(3) + (j % 2) * d * math.sqrt(3) / 2
            z = j * 1.5 * d
            pts += [(x, z), (x, z + d)]
    cx = sum(p[0] for p in pts) / len(pts)
    cz = sum(p[1] for p in pts) / len(pts)
    return [(x - cx, z - cz) for x, z in pts]


def ice_bonds(i, red=None):
    """Rotation for honeycomb site i: every molecule points one white ear at a neighbour's red ball (the ice rule)."""
    if i % 2 == 0:                                        # lower site: one ear down-right, one toward the viewer
        return Quaternion((0, 1, 0), math.radians(120 + 8)) @ Quaternion((0, 0, 1), math.radians(58))
    return Quaternion((0, 1, 0), math.radians(120))       # upper site: ears down and up-right


def packed(n, d, seed=0, w=3.4):
    """n points jumbled close together, minimum gap d, filling width w from the bottom up (a glass of water)."""
    r = random.Random(seed)
    pts = []
    k = 0
    row = 0
    while k < n:
        m = int(w / d)
        for i in range(m):
            if k >= n:
                break
            pts.append(((i + .5 * (row % 2) - m / 2 + .25) * d + r.gauss(0, .05), row * d * .87 + r.gauss(0, .05)))
            k += 1
        row += 1
    h = max(p[1] for p in pts)
    return [(x, z - h / 2) for x, z in pts]
