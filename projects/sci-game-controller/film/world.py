"""The room, the TV and the toy-car game inside it, signal lights, the glowing number. 1 unit = 1 cm; x right, y away from the player, z up.

The game is a real little 3D world built behind the TV's screen opening, so the camera can look and even fly into it."""
from stage import *   # noqa: F401,F403
from stage import B, N, M, math_, cam, orbit, Vector, shared_value   # noqa: F401

TV = Vector((0, 190, 30))           # centre of the screen
SW, SH = 104, 58.5                  # screen size
DEEP = 100                          # how far the game world runs back behind the screen
ROOM = ((.02, .40, .46), (.30, .74, .72))     # teal floor, pale aqua wall
GAME_SKY, GAME_FAR = (.10, .45, 1.0), (.55, .85, 1.0)
GRASS = (.10, .62, .05)
ROAD = (.48, .40, .78)
GLASS_Z = 0.0


# ---------- room ----------
def room(lamp=1.0):
    """A bright teal room: floor and wall as one sweep, a low coral cabinet with the TV on it."""
    studio(ROOM, z=-62, horizon=TV.y + DEEP + 12, k=1.0)
    cab = slab("Cabinet", 150, 42, -62, -10, plastic("CabM", (.85, .12, .07), .45), 3, 1.2, (0, TV.y + 4, 0))
    for sx in (-1, 1):
        slab("Door", 70, 1, -56, -16, plastic("DoorM", (.95, .20, .10), .40), 2, .8, (sx * 36, TV.y - 17.4, 0))
        o = B.prim("cylinder", "Knob", M("KnobM", GOLD, .25, metal=1.0), (sx * 4, TV.y - 18.4, -36), radius=1.4, depth=2.5, vertices=32)
        o.rotation_euler = (pi / 2, 0, 0)
    # a plant and a lamp at the sides, out of focus, to say "living room"
    pot = B.prim("cylinder", "Pot", plastic("PotM", (.95, .55, .05), .5), (96, TV.y - 10, -48), radius=10, depth=28, vertices=48)
    B.bevel(pot, 1.2, 3)
    lm = M("LeafM", (.05, .45, .05), .5, sheen=.3)
    r = random.Random(4)
    for i in range(14):
        a, e = r.uniform(0, 2 * pi), r.uniform(.35, 1.1)
        L = r.uniform(26, 44)
        p0 = Vector((96, TV.y - 10, -34))
        tip = p0 + Vector((cos(a) * cos(e), sin(a) * cos(e) * .6, sin(e))) * L
        tube("Leaf", [tuple(p0), tuple(p0.lerp(tip, .5) + Vector((0, 0, 4))), tuple(tip)], [1.2, 3.4, .5], lm, 8)
    return cab


def tv(glow_k=1.0):
    """A cream TV: rounded bezel round an opening the game world sits behind, thin glass with a faint shine, a foot."""
    x0, z0 = SW / 2, SH / 2
    bez = M("BezelM", (.86, .84, .80), .32, coat=.4)
    o = slab("Bezel", SW + 7, SH + 7, -3, 3, bez, 3.4, 1.0)            # built flat, stood up below
    cut = slab("Hole", SW, SH, -9, 9, None, 1.0, .01)
    mod = o.modifiers.new("Hole", "BOOLEAN"); mod.object, mod.operation, mod.solver = cut, "DIFFERENCE", "EXACT"
    cut.hide_render = cut.hide_viewport = True
    for q in (o, cut):
        q.rotation_euler = (pi / 2, 0, 0); q.location = (0, TV.y + 1.4, TV.z)
    wall = slab("BezelIn", SW + .4, SH + .4, -2.6, 2.6, M("BezelInM", (.08, .08, .10), .4), 1.1, .05)
    wall.rotation_euler, wall.location = (pi / 2, 0, 0), (0, TV.y + 1.4, TV.z)
    wm = wall.modifiers.new("Hole", "BOOLEAN"); wm.object, wm.operation, wm.solver = cut, "DIFFERENCE", "EXACT"
    cut2 = slab("Hole2", SW - .3, SH - .3, -9, 9, None, .9, .01); cut2.hide_render = cut2.hide_viewport = True
    cut2.rotation_euler, cut2.location = (pi / 2, 0, 0), (0, TV.y + 1.4, TV.z)
    wm.object = cut2
    # glass: a whisper of reflection, nothing that hides the game
    g = B.mat("Glass", (1, 1, 1), .06, spec=.5)
    nt = g.node_tree
    out_n = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tr, gl, lw, mx = N(nt, "BsdfTransparent"), N(nt, "BsdfGlossy"), N(nt, "LayerWeight"), N(nt, "MixShader")
    gl.inputs["Roughness"].default_value = .04
    lw.inputs["Blend"].default_value = .06
    nt.links.new(lw.outputs["Fresnel"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out_n.inputs["Surface"])
    B.mesh("Screen", [(-x0, TV.y - .8, TV.z - z0), (x0, TV.y - .8, TV.z - z0), (x0, TV.y - .8, TV.z + z0), (-x0, TV.y - .8, TV.z + z0)], [(0, 1, 2, 3)], g)
    # foot
    slab("Neck", 10, 4, -10, TV.z - z0 - 3, bez, 1.5, .6, (0, TV.y + 1, 0))
    slab("Foot", 44, 18, -10, -7.5, bez, 3, 1, (0, TV.y + 2, 0))
    led = slab("Led", 1.6, .4, TV.z - z0 - 2.2, TV.z - z0 - 1.6, glow("LedM", (.2, 1, .3), 6), .2, .1, (SW / 2 - 4, TV.y - 2, 0))
    return o


# ---------- the game ----------
G0 = Vector((0, TV.y + 4, TV.z - SH / 2 + 3))       # game floor, front middle (before the tilt)
GTILT = math.radians(17)                             # the game's ground leans back so the track faces the player, like a game camera looking down
BEND = [(-34, 4), (-20, 11), (-6, 23), (2, 40), (6, 58)]     # road centre line (x, y from G0), front left to the wall
WALL = Vector((6, 67.64, 0))                           # the wall of orange blocks across the road's end (from G0)
GAME = {}


def gw(p):
    """A point of the flat game world -> where it is once the game's ground is tilted."""
    from mathutils import Matrix
    return G0 + Matrix.Rotation(GTILT, 3, "X") @ (Vector(p) - G0)


def in_game(o):
    """Parent an object built in flat game coordinates to the tilted game."""
    from mathutils import Matrix
    E = GAME.get("E")
    if E is None:
        E = GAME["E"] = B.empty("Game", tuple(G0))
        E.rotation_euler = (GTILT, 0, 0)
    o.parent = E
    o.matrix_parent_inverse = Matrix.Translation(-G0)
    return o


def tunnel(sky):
    """The box behind the screen: open at the front, sky inside, room-coloured outside (seen only from the side)."""
    x0, x1, z0, z1, y0, y1 = -SW / 2 - .5, SW / 2 + .5, TV.z - SH / 2 - .5, TV.z + SH / 2 + .5, TV.y + 1, TV.y + 1 + DEEP
    V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    F = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5), (3, 2, 6, 7)]
    c = Vector((0, (y0 + y1) / 2, (z0 + z1) / 2))
    out = []
    for f in F:
        P = [Vector(V[i]) for i in f]
        n = (P[1] - P[0]).cross(P[2] - P[0])
        mid = sum(P, Vector()) / 4
        out.append(f if n.dot(c - mid) > 0 else f[::-1])          # normals point in
    return B.mesh("Tunnel", V, out, sky, False)


def game_world(k=1.0):
    """A sunny toy track seen on the TV: blue sky, green ground leaning back, a lilac road with white edges round a bend, hills and trees."""
    GAME.clear()
    sky = B.mat("GameSky", GAME_SKY, .9)
    nt = sky.node_tree
    tc, sp, mr, mx = N(nt, "TexCoord"), N(nt, "SeparateXYZ"), N(nt, "MapRange"), N(nt, "Mix", data_type="RGBA")
    nt.links.new(tc.outputs["Object"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = TV.z - SH / 2, TV.z + SH / 2
    mx.inputs["A"].default_value, mx.inputs["B"].default_value = (*GAME_FAR, 1), (*GAME_SKY, 1)
    nt.links.new(mr.outputs[0], mx.inputs["Factor"])
    e = N(nt, "Emission"); nt.links.new(mx.outputs["Result"], e.inputs["Color"]); e.inputs["Strength"].default_value = 1.0 * k
    wall = N(nt, "BsdfDiffuse"); wall.inputs["Color"].default_value = (*ROOM[1], 1)
    geo, mix = N(nt, "NewGeometry"), N(nt, "MixShader")
    nt.links.new(geo.outputs["Backfacing"], mix.inputs[0]); nt.links.new(e.outputs[0], mix.inputs[1]); nt.links.new(wall.outputs[0], mix.inputs[2])
    out_n = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    nt.links.new(mix.outputs[0], out_n.inputs["Surface"])
    tunnel(sky)
    W2 = SW / 2 + 1
    gm = M("Grass", GRASS, .8, noise=(.08, (.30, .75, .05), .6), bump=(.5, .2))
    in_game(slab("Ground", W2 * 2, DEEP + 8, G0.z - 6, G0.z, gm, .1, .05, (0, G0.y + DEEP / 2 - 4, 0)))
    hm = M("Hill", (.05, .50, .12), .8)
    for x, r, sz in ((-46, 26, .55), (-6, 20, .45), (36, 30, .6)):
        o = B.prim("uv_sphere", "Hill", hm, (x, G0.y + DEEP - 10, G0.z), radius=r, segments=48, ring_count=24)
        o.scale = (1, .5, sz)
        in_game(o)
    rm = M("Road", ROAD, .6)
    em = M("Edge", (.95, .95, .95), .4)
    P = [G0 + Vector((x, y, 0)) for x, y in BEND]
    pts = dense(rounded([tuple(p) for p in P], 14, 10), 1.5)
    in_game(road_strip("Road", pts, 13, G0.z + .05, G0.z + .5, rm))
    for s in (-1, 1):
        in_game(road_strip("RoadE", pts, 1.2, G0.z + .05, G0.z + .7, em, off=s * 7.1))
    tr = random.Random(9)
    tm, lm = M("Trunk", (.30, .10, .03), .7), M("Crown", (.12, .70, .10), .55)
    n = 0
    while n < 11:
        x, y = tr.uniform(-W2 + 8, W2 - 8), tr.uniform(14, DEEP - 16)
        if min((Vector((x, y)) - Vector(b)).length for b in BEND) < 16 or (Vector((x, y)) - WALL.xy).length < 20:
            continue
        n += 1
        sc = tr.uniform(.8, 1.3)
        in_game(B.prim("cylinder", "Trunk", tm, (G0.x + x, G0.y + y, G0.z + 3 * sc), radius=1.2 * sc, depth=6 * sc, vertices=16))
        in_game(B.prim("uv_sphere", "Crown", lm, (G0.x + x, G0.y + y, G0.z + 9 * sc), radius=5 * sc, segments=24, ring_count=14))
    a = B.area("GameKey", tuple(gw(G0 + Vector((-20, 30, 70)))), tuple(gw(G0 + Vector((0, 45, 0)))), 30000 * k, 70, (1, .96, .88))
    a.visible_camera = False
    return pts


def road_strip(name, pts, w, z0, z1, mat, off=0.0):
    vs, fs = [], []
    P = [Vector(p) for p in pts]
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
        d = (b - a); d.z = 0; d.normalize()
        n = Vector((-d.y, d.x, 0))
        c = p + n * off
        for s in (-1, 1):
            vs.append(tuple(c + n * s * w / 2 + Vector((0, 0, z1 - p.z))))
    for i in range(len(P) - 1):
        fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    return B.mesh(name, vs, fs, mat, False)


def toy_car(name="Car", color=PINK):
    """A chunky toy car, 14 long, nose along +y: rounded body, cabin with pale windows, four black wheels."""
    R = in_game(B.empty(name))
    body = slab("Body", 7.4, 14, 1.2, 4.2, M("CarM", color, .30, coat=.6), 2.0, .8)
    cab = slab("Cabin", 6.2, 7, 4.0, 7.0, M("CarM", color, .30, coat=.6), 2.0, .8, (0, -1.2, 0))
    wm = M("Win", (.70, .90, 1.0), .08, coat=1.0)
    win = [slab("Win", 5.6, .3, 4.6, 6.4, wm, .4, .1, (0, 2.35, 0)), slab("WinR", 5.6, .3, 4.6, 6.4, M("WinRM", (.10, .20, .45), .1, coat=1.0), .4, .1, (0, -4.75, 0))]
    for sx in (-1, 1):                                 # red tail lights: this end is the back
        win.append(slab("Tail", 1.4, .4, 2.6, 3.4, glow("TailM", (1, .05, .03), 5), .2, .05, (sx * 2.4, -7.0, 0)))
    for sx in (-1, 1):
        win.append(slab("WinS", .3, 5.4, 4.6, 6.4, wm, .1, .05, (sx * 3.12, -1.2, 0)))
        win.append(slab("Lamp", 1.4, .4, 2.6, 3.4, glow("CarLamp", (1, .95, .7), 4), .2, .05, (sx * 2.4, 7.0, 0)))
    tm, hm = M("Tyre", (.03, .03, .04), .7), M("Hub", (.9, .9, .95), .25, metal=1.0)
    wheels = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            W = B.empty("Wheel", (sx * 3.6, sy * 4.4, 1.9)); W.parent = R
            t = B.prim("cylinder", "Tyre", tm, radius=1.9, depth=1.6, vertices=32); t.rotation_euler = (0, pi / 2, 0); t.parent = W
            B.bevel(t, .4, 3)
            h = B.prim("cylinder", "Hub", hm, (sx * .5, 0, 0), radius=1.0, depth=.9, vertices=24); h.rotation_euler = (0, pi / 2, 0); h.parent = W
            wheels.append(W)
    for o in [body, cab] + win:
        o.parent = R
    return R


BLOCKS = [(i, j) for j in range(3) for i in range(-2, 2 - (j % 2) + 1) if not (j == 2 and abs(i + .5 * (j % 2)) > 1.2)]


def block_wall(S, hit=None, push=Vector((0, 1, 0)), seed=3):
    """Orange toy blocks stacked in a wall; at `hit` they burst away from the car and tumble to rest on the ground."""
    r = random.Random(seed)
    s = 5.0
    out = []
    mats = [M("BlockA", ORANGE, .38, coat=.5), M("BlockB", (1.0, .42, .02), .38, coat=.5)]
    base = G0 + WALL
    for n, (i, j) in enumerate(BLOCKS):
        p0 = base + Vector(((i + .5 * (j % 2)) * s * 1.02, 0, s / 2 + j * s * 1.01))
        o = in_game(slab("Block", s, s, -s / 2, s / 2, mats[n % 2], .7, .3))
        if hit is None:
            o.location = p0
            continue
        v = Vector((r.uniform(-1, 1) * 22 + (p0.x - base.x) * 4, r.uniform(18, 40), r.uniform(14, 34) + j * 6))
        w = Vector((r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(-6, 6)))
        land = r.uniform(.55, .85)

        def pos(t, p0=p0, v=v, land=land):
            u = B.clamp(t - hit, 0, land)
            p = p0 + v * u + Vector((0, 0, -490 * u * u / 2))
            p.z = max(p.z, G0.z + s / 2)
            return tuple(p)

        def rot(t, w=w, land=land):
            u = B.clamp(t - hit, 0, land)
            return tuple(w * u)
        B.track(o, "location", pos, S)
        B.track(o, "rotation_euler", rot, S)
        out.append(o)
    return out


def car_path(u):
    """Point and heading on the road, u 0..1 from the front left to the wall."""
    P = [G0 + Vector((x, y, 0)) for x, y in BEND]
    pts = [Vector(p) for p in dense(rounded([tuple(p) for p in P], 14, 10), 1.5)]
    L = [(b - a).length for a, b in zip(pts, pts[1:])]
    d = B.clamp(u) * sum(L)
    for a, b, q in zip(pts, pts[1:], L):
        if d <= q:
            return a.lerp(b, d / q), math.atan2(-(b - a).x, (b - a).y)
        d -= q
    a, b = pts[-2], pts[-1]
    return b, math.atan2(-(b - a).x, (b - a).y)


def drive(S, car, path, hit=None):
    """path(t) -> (point, heading). At `hit` the car stops dead and bounces back a little."""
    def loc(t):
        p, h = path(t)
        return tuple(p + Vector((0, 0, .05)))
    B.track(car, "location", loc, S)
    B.track(car, "rotation_euler", lambda t: (0, 0, path(t)[1]), S)


# ---------- signals ----------
def spark(S, name, path, color=PINK, size=.5, power=40, k=30, on=None, tail=8, gap=.016):
    """A bright grain with its own light and a fading tail. path(t) -> position."""
    R = B.empty(name)
    B.track(R, "location", path, S)
    o = B.prim("uv_sphere", name + "S", glow("Spark" + name, color, k * .22, clip=False), radius=size, segments=24, ring_count=16)
    l = B.point(name + "L", (0, 0, 0), power, size * 2, color)
    l.data.use_shadow = False
    o.parent = l.parent = R
    for i in range(1, tail + 1):
        q = B.prim("uv_sphere", f"{name}T{i}", glow(f"SparkT{name}{i}", color, k * .20 * .78 ** i, clip=False), radius=size * .88 ** i, segments=16, ring_count=10)
        B.track(q, "location", lambda t, i=i: tuple(path(t - gap * i)), S)
        B.track(q, "scale", lambda t, i=i: (max(.001, on(t - gap * i) if on else 1),) * 3, S)
    if on:
        B.track(o, "scale", lambda t: (max(.001, on(t)),) * 3, S)
        B.track(l.data, "energy", lambda t: power * on(t), S)
    return R


def fly(a, b, u, lift):
    a, b = Vector(a), Vector(b)
    return a.lerp(b, u) + Vector((0, 0, lift * 4 * u * (1 - u)))


def rings(S, at, t0, color=PINK, n=3, every=.28, grow=10, life=1.0, axis=(0, 0, 1), k=8, thick=.12):
    """Rings that spread from `at` and fade: the message leaving by radio."""
    for i in range(n):
        o = B.prim("torus", "Ring", glow(f"RingM{i}{color}", color, k), at, major_radius=1, minor_radius=thick, major_segments=96, minor_segments=10)
        o.rotation_euler = Vector(axis).to_track_quat("Z", "Y").to_euler()
        ts = t0 + i * every

        def sc(t, ts=ts):
            u = (t - ts) / life
            if u <= 0 or u >= 1:
                return (.001,) * 3
            r = .3 + grow * B.out(u, 0, 1, 2)
            return (r, r, r * (1 - u) + .001)
        B.track(o, "scale", sc, S)


def glyph_mat(color, k):
    key = f"M:Gly{color}{k}"
    if key not in B.CACHE:
        m = B.emission("Gly", color, k)
        nt = m.node_tree
        e = next(n for n in nt.nodes if n.type == "EMISSION")
        tc, sx = N(nt, "TexCoord"), N(nt, "SeparateXYZ")
        nt.links.new(tc.outputs["Normal"], sx.inputs[0])
        f = math_(nt, "POWER", math_(nt, "ABSOLUTE", sx.outputs["Z"]), 3)
        nt.links.new(math_(nt, "ADD", math_(nt, "MULTIPLY", f, k * .80), k * .20), e.inputs["Strength"])
        B.CACHE[key] = m
    return B.CACHE[key]


def glyph(name, s, size, loc, rot=(pi / 2, 0, 0), k=3.0, color=PINK, depth=None):
    """A thick glowing number standing upright, facing -y."""
    o = text(name, s, glyph_mat(color, k * .55), size, loc, rot, depth=depth or size * .12)
    B.bevel(o, size * .02, 3)
    return o


def counter(S, values, at, size, t0, t1, rot=(pi / 2, 0, 0), k=3.0, parent=None, on=None):
    """A number that counts through `values` between t0 and t1 (one glyph object per value, switched on its frames)."""
    n = len(values)
    R = B.empty("Counter", at); R.parent = parent
    R.rotation_euler = rot
    for i, v in enumerate(values):
        g = glyph(f"N{v}", str(v), size, (0, 0, 0), (0, 0, 0), k)
        g.parent = R
        lo = t0 + (t1 - t0) * i / n if i else -99
        hi = t0 + (t1 - t0) * (i + 1) / n if i < n - 1 else 99
        B.visible(g, lambda t, lo=lo, hi=hi: lo <= t < hi and (on is None or on(t) > .01), S)
    if on:
        B.track(R, "scale", lambda t: (max(.001, on(t)),) * 3, S)
    return R
