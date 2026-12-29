"""Video 5 in Blender: two apartment windows in the rain. One camera moves between them; every change follows the voice.
Everything that moves is a function of time in pose(t); nothing is keyframed, so any frame can be rendered alone.
  python scene.py --assets DIR --out DIR --times 1.2,4,6.5 [--pct 50] [--samples 16]     stills
  python scene.py --assets DIR --out DIR --range 0:120 --fps 30                          frames
Times come from src/timeline.json (written by ../vo/assemble.py); the script's planned times are used until it exists.
Metres. The wall's face is y = 0, the street is -y, the rooms are +y. THEM is centred on z = 2.2, YOU on z = 0."""
import warnings; warnings.filterwarnings("ignore")
import argparse, json, os, random, sys, time
P = argparse.ArgumentParser(); P.add_argument("--assets", required=True); P.add_argument("--out", required=True); P.add_argument("--times", default=""); P.add_argument("--range", default="")
P.add_argument("--fps", type=float, default=30); P.add_argument("--pct", type=int, default=100); P.add_argument("--samples", type=int, default=16); P = P.parse_args()
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from kit import *; from mathutils import noise; setup(P.assets); random.seed(5)

# ---------- timeline ----------
E = dict(role=.12, nocall=3.4, running=5.4, sides=8.2, deadline=11.6, warm=13, that=15, building=17.4, ready=23.4, cta=26.4, total=30.0)
if os.path.exists(f"{H}/src/timeline.json"):
    j = json.load(open(f"{H}/src/timeline.json")); E = {k: (v["at"] if isinstance(v, dict) else v) for k, v in j.items()}
LAMP = E["that"] + .35; RUN, SIDES = E["running"] + .1, E["sides"] - .35; DAYS, DAYE = E["building"] + .3, E["ready"] - .3; BUZZ = E["sides"] + .75; CALL = E["ready"] + 1.0

# ---------- materials ----------
BRICK = mat("brick", tex="painted_brick", scale=.5, nor=1.3, tint=(.085, .15, .40)); STONE = mat("stone", tex="painted_plaster_wall", scale=.9, nor=.8, tint=(.30, .36, .56)); WHITE = mat("white", (.70, .73, .80), .4, coat=.2)
WALL = mat("wall", tex="painted_plaster_wall", scale=.6, nor=.5, tint=(.20, .30, .60)); FLOOR = mat("floor", tex="wood_floor_worn", scale=.5); WOOD = mat("wood", tex="wood_floor_worn", scale=1.1, tint=(.50, .29, .15)); LINEN = mat("linen", tex="rough_linen", scale=2.4, nor=.6, tint=(.50, .56, .74), sheen=.2)
BLACK = mat("black", (.012, .014, .02), .3, .2, coat=.4); STEEL = mat("steel", (.35, .37, .42), .3, 1); PAPER = mat("paper", (.80, .80, .77), .8); INK = mat("ink", (.02, .04, .14), .8); NAVY = mat("navy", (.03, .07, .30), .5)
for m in (BRICK, STONE):                                             # one pattern across every piece of the wall: use world position
    n, l = m.node_tree.nodes, m.node_tree.links; g = n.new("ShaderNodeNewGeometry"); mp = next(x for x in n if x.type == "MAPPING"); l.new(g.outputs["Position"], mp.inputs[0])

# ---------- the wall ----------
ROW, WW, WH, GAP = 2.2, 2.0, 1.5, 2.9
for cx in (-1, 0, 1):
    for r in (-1, 0, 1, 2):
        z0 = r * ROW - ROW + WH / 2; box("spandrel", (WW + .002, .26, ROW - WH), (cx * GAP, .13, z0 + (ROW - WH) / 2), BRICK, bev=0)
box("top", (12, .26, 5), (0, .13, 2 * ROW + WH / 2 - ROW + (ROW - WH) + 2.5), BRICK, bev=0)
for x in (-1.5, 1.5): box("pier", (GAP - WW, .26, 9.0), (x * GAP / 1.5 / 2, .13, -.85), BRICK, bev=0)
for x in (-1, 1): box("pierO", (4, .26, 9.0), (x * (GAP + WW / 2 + 2), .13, -.85), BRICK, bev=0)
box("cornice", (12, .20, .12), (0, -.06, 3.60), STONE, bev=.02); box("cornice2", (12, .12, .07), (0, -.03, 3.50), STONE, bev=.015)
rod("pipe", (1.46, -.07, -4), (1.46, -.07, 3.5), .045, NAVY)
for z in (-1.1, 1.1, 3.2): lathe("clip", [(.045, -.03), (.06, -.03), (.06, .03), (.045, .03)], STEEL, None, (1.46, -.07, z))
def window(cx, cz):
    """Stone sill and lintel, and a white frame with one bar across the top third."""
    box("sill", (WW + .22, .30, .09), (cx, -.03, cz - WH / 2 - .03), STONE, bev=.012); box("lintel", (WW + .22, .12, .32), (cx, .02, cz + WH / 2 + .16), STONE, bev=.012)
    for x in (-1, 1): box("side", (.06, .10, WH), (cx + x * (WW / 2 - .03), .15, cz), WHITE)
    for z in (-WH / 2 + .03, WH / 2 - .03): box("rail", (WW, .10, .06), (cx, .15, cz + z), WHITE)
    box("bar", (WW, .06, .04), (cx, .15, cz + .40), WHITE); box("barv", (.03, .05, .35), (cx, .15, cz + .57), WHITE)
OTHERS = []
for cx in (-1, 0, 1):
    for r in (-1, 0, 1):
        if cx == 0 and r >= 0: continue
        window(cx * GAP, r * ROW); g = glow(f"pane{cx}{r}", (1, .62, .32) if (cx, r) in ((-1, 0), (1, 1)) else (.10, .17, .42), .1); OTHERS.append((g, (cx, r) in ((-1, 0), (1, 1))))
        me = D.meshes.new("blind"); N = 60; me.from_pydata([(WW * (i / N - .5), .035 * math.sin(i * .9) + .01 * math.sin(i * 2.3), z) for z in (-WH / 2, WH / 2) for i in range(N + 1)], [], [(i, i + 1, N + 2 + i, N + 1 + i) for i in range(N)]); add("blind", me, LINEN, None, (cx * GAP, .26, r * ROW), smooth=True)
        box("pane", (WW, .01, WH), (cx * GAP, .45, r * ROW), g, bev=0)

# ---------- a room ----------
def page_mesh(name, w, h, img, em=0):
    """A sheet hung from its top edge (origin), facing the street. Returns the object and its rest rows, for curling."""
    n = 14; me = D.meshes.new(name); me.from_pydata([(w * (i / 4 - .5), 0, -h * j / n) for j in range(n + 1) for i in range(5)], [], [(j * 5 + i, (j + 1) * 5 + i, (j + 1) * 5 + i + 1, j * 5 + i + 1) for j in range(n) for i in range(4)])
    uv = me.uv_layers.new(); [setattr(uv.data[l.index], "uv", (me.vertices[l.vertex_index].co.x / w + .5, 1 + me.vertices[l.vertex_index].co.z / h)) for l in me.loops]
    m = D.materials.new(name); m.use_nodes = True; nn, l = m.node_tree.nodes, m.node_tree.links; b = nn["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; i = nn.new("ShaderNodeTexImage"); i.image = D.images.load(f"{H}/tex/{img}.png", check_existing=True); g, x = nn.new("ShaderNodeNewGeometry"), nn.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[7].default_value = (.80, .80, .77, 1); l.new(g.outputs["Backfacing"], x.inputs[0]); l.new(i.outputs[0], x.inputs[6]); l.new(x.outputs[2], b.inputs["Base Color"])   # the back of a sheet is blank
    if em: l.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0
    return add(name, me, m, smooth=True)
def screen(img, parent):
    m = D.materials.new(img); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); i, e, o = n.new("ShaderNodeTexImage"), n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial"); i.image = D.images.load(f"{H}/tex/{img}.png", check_existing=True); l.new(i.outputs[0], e.inputs[0]); l.new(e.outputs[0], o.inputs[0]); e.inputs[1].default_value = 1.6
    w, h = .122, .244; me = D.meshes.new(img); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[k], "uv", c) for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; return add(img, me, m, parent, (0, -.0085, 0)), e
def blue(e):                                                         # the free lamp is orange: turn its paint to the brand's blue
    for o in e.children_recursive:
        for m in getattr(o.data, "materials", []) or []:
            b = m.node_tree.nodes.get("Principled BSDF"); s = b and b.inputs["Base Color"]
            if s and s.links and "light" not in m.name:
                q = m.node_tree.nodes.new("ShaderNodeHueSaturation"); src = s.links[0].from_socket; q.inputs["Hue"].default_value = .125; q.inputs["Value"].default_value = .62; m.node_tree.links.new(src, q.inputs["Color"]); m.node_tree.links.new(q.outputs[0], s)
DT, PW, PH = -.53, .365, .511                                        # desk top below the window's centre; page size
def room(name, z, img):
    e = empty(name, (0, 0, z)); q = dict(e=e)
    box("floor", (2.7, 2.2, .04), (0, 1.36, -1.05), FLOOR, e, bev=0); box("ceil", (2.7, 2.2, .04), (0, 1.36, .98), WHITE, e, bev=0); box("back", (2.7, .05, 2.1), (0, 2.1, 0), WALL, e, bev=0)
    for x in (-1, 1): box("wside", (.05, 2.0, 2.1), (x * 1.36, 1.2, 0), WALL, e, bev=0)
    for s in (-1, 1):                                                # curtains, gathered at the sides
        N = 40; me = D.meshes.new("curtain"); me.from_pydata([(s * (.82 + .24 * i / N + .03 * (1 - k)), .035 * math.sin(i * 1.05 + s), mix(-.70, .74, k)) for k in (0, .5, 1) for i in range(N + 1)], [], [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in (0, 1) for i in range(N)]); add("curtain", me, LINEN, e, (0, .27, 0), smooth=True)
    box("desk", (1.86, .62, .045), (0, .64, DT - .0225), WOOD, e, bev=.008)
    for x in (-.86, .86): box("leg", (.05, .5, .5), (x, .64, DT - .29), WOOD, e)
    model("dining_chair_02", (-.15, 1.28, -1.03), 180, 1, e); model("potted_plant_02", (-1.0, 1.72, -1.03), 40, 1.15, e)
    box("shelf", (1.0, .20, .03), (.70, 1.98, .02), WOOD, e); x = .26
    for i in range(13): w, h = random.uniform(.025, .05), random.uniform(.17, .25); box("bk", (w, .14, h), (x + w / 2, 1.98, .035 + h / 2), D.materials.get(f"b{i % 4}") or mat(f"b{i % 4}", ((.05, .12, .45), (.62, .64, .70), (.12, .25, .68), (.03, .05, .16))[i % 4], .6), e, (0, 0, 0), .003); x += w + .003
    lp = model("desk_lamp_arm_01", (.80, .60, DT), 90, 1, e); blue(lp); q["bulb"] = glow(name + "bulb", (1, .74, .44), 0)
    for o in lp.children_recursive:
        for s in getattr(o, "material_slots", []):
            if "light" in s.material.name: s.material = q["bulb"]
    q["spot"] = light("spot", "SPOT", (.52, .58, DT + .64), (1, .68, .37), 0, e, .05, spot=125); q["spot"].rotation_euler = (R(-8), R(38), 0) ; q["room"] = light("room", "POINT", (.35, 1.05, .45), (1, .66, .36), 0, e, .25); q["back"] = light("backl", "AREA", (0, .5, .70), (1, .70, .42), 0, e, 1.0, (R(35), 0, 0))
    # the script on a little stand: one sheet stays, one turns
    st = empty("stand", (-.10, .50, DT + PH * math.cos(R(18)) + .025), e); st.rotation_euler = (R(-18), 0, 0); box("board", (PW + .03, .012, PH + .02), (0, .012, -PH / 2), WOOD, st, bev=.004); box("lip", (PW + .03, .05, .014), (0, -.012, -PH - .004), WOOD, st, bev=.003)
    q["still"] = page_mesh(name + "still", PW, PH, img, 1); q["turn"] = page_mesh(name + "turn", PW, PH, img); q["still"].parent = q["turn"].parent = st; q["still"].location.y = .003; q["turn"].location.y = -.002; q["leaf"] = [v.co.copy() for v in q["turn"].data.vertices]
    prop = rod("prop", (-.10, .52, DT + PH * .72), (-.10, .80, DT), .010, WOOD, e)
    # the finished pile
    q["pile"] = []
    for i in range(9):
        o = box("script", (.25, .335, .027), (-.56 + .012 * math.sin(i * 2.7), .60 + .012 * math.cos(i * 1.9), DT + .0145 + i * .0275), PAPER, e, (0, 0, R(9 * math.sin(i * 2.1 + 1))), .003); [box("ed", (.252, .002, .0012), (0, -.168, -.007 + .005 * k), INK, o, bev=0) for k in range(4)]; box("ttl", (.13, .05, .001), (0, .05, .0142), INK, o, bev=0); q["pile"].append(o)
    # the phone on its stand
    ph = empty("phone", (.33, .47, DT + .145), e); ph.rotation_euler = (R(-16), 0, R(6)); box("body", (.136, .014, .262), (0, 0, 0), BLACK, ph, bev=.006); box("foot", (.11, .10, .012), (.33, .49, DT + .006), STEEL, e, bev=.004); box("footb", (.05, .012, .13), (.33, .505, DT + .065), STEEL, e, (R(-16), 0, 0), .003)
    q["ph"] = ph; q["sides"], _ = screen("sides", ph); q["call"], _ = screen("call", ph); q["pl"] = light("pl", "AREA", (0, -.03, 0), (.42, .60, 1), 0, ph, .12, (R(-90), 0, 0), size_y=.24)
    lathe("mug", [(0, 0), (.036, 0), (.04, .01), (.04, .095), (.034, .095), (.034, .02), (0, .02)], NAVY, e, (.56, .42, DT));
    q["pins"] = []
    for i in range(8):
        o = box("pin", (.21, .004, .29), (-.98 + (i % 4) * .29 + .03 * math.sin(i * 3), 2.07, .30 - .36 * (i // 4) + .03 * math.cos(i * 2)), PAPER, e, (0, R(5 * math.sin(i * 1.7)), 0), 0); [box("ln", (.14 - .04 * (k % 3 == 2), .002, .008), (-.01, -.004, .09 - k * .032), INK, o, bev=0) for k in range(6)]; q["pins"].append(o)
    return q
window(0, ROW); window(0, 0); TH, YO = room("them", ROW, "them"), room("you", 0, "you")
F = D.fonts.load(f"{H}/tex/archivo800.ttf")
def label(s, z):
    c = D.curves.new(s, "FONT"); c.body = s; c.font = F; c.size = .30; c.extrude = .014; c.bevel_depth = .002; c.align_x = "CENTER"; c.align_y = "CENTER"; c.space_character = 1.08; m = mat(s, (.85, .88, .95), .4, emit=(.80, .87, 1), power=.3); c.materials.append(m); o = D.objects.new(s, c); sc.collection.objects.link(o); o.location = (0, -.052, z); o.rotation_euler = (R(90), 0, 0); return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
LT, LY = label("THEM", ROW + WH / 2 + .16), label("YOU", WH / 2 + .16)

# ---------- outside light and rain ----------
W = D.worlds.new("w"); sc.world = W; W.use_nodes = True; BG = W.node_tree.nodes["Background"]
moon = light("moon", "AREA", (-5, -7, 8), (.32, .50, 1), 0, size=3); aim(moon, (0, 0, 1)); sunL = D.lights.new("sun", "SUN"); sunL.angle = R(2); sun = D.objects.new("sun", sunL); sc.collection.objects.link(sun); street = light("street", "AREA", (3.2, -2.6, -4.2), (1, .62, .34), 0, size=1); aim(street, (0, 0, 0))
RN = 420; RP = [(random.uniform(-3.2, 3.2), -random.uniform(.35, 3.2), random.uniform(0, 9), random.uniform(6.2, 7.6), random.uniform(.16, .30)) for _ in range(RN)]; rm = D.meshes.new("rain"); rm.from_pydata([(0, 0, 0)] * RN * 3, [], [(i * 3, i * 3 + 1, i * 3 + 2) for i in range(RN)]); RG = glow("raing", (.55, .70, 1), .5); rain = add("rain", rm, RG); rain.visible_shadow = rain.visible_diffuse = rain.visible_glossy = False

# ---------- camera: level, with the lens shifted down, so the walls stay upright and the desk tops show ----------
cam = D.cameras.new("cam"); co = D.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36; cam.lens = 50; cam.clip_start = .02; co.rotation_euler = (R(90), 0, 0)
#        start,               x,   z,             frame height, how far above it looks from
SHOTS = [(-9, 0, 1.60, 7.7, 3.0), (E["nocall"] - .45, .10, ROW - .20, 1.95, .75), (E["running"] - .25, 0, ROW + .20, 4.3, 1.5), (E["sides"] - .45, 0, 1.60, 7.6, 3.0), (E["that"] - .35, .06, -.20, 1.95, .75), (E["building"] - .2, 0, .20, 4.3, 1.5), (E["ready"] - .45, 0, 1.58, 7.4, 3.0), (E["cta"] - .45, 0, -.12, 5.6, 2.1)]
def camera(t):
    v = list(SHOTS[0][1:])
    for i, s in enumerate(SHOTS[1:]):
        k = min(1, max(0, (t - s[0]) / 1.15)); k = k ** 3 * (k * (6 * k - 15) + 10); v = [mix(a, b, k) for a, b in zip(v, s[1:])]
    last = max(s[0] for s in SHOTS if s[0] <= t); v[2] *= 1 - .008 * (t - max(0, last)) * ss(t, last + .6, .8)              # a slow push while it rests
    x, z, h, e = v; d = h * cam.lens / 36; co.location = (x, -d, z + e); cam.shift_y = -e / h

# ---------- everything that moves ----------
def dawn(t):
    """Daylight 0..1 and how far across the sky the sun is, for the two stretches where days pass."""
    for a, b, n in ((RUN, SIDES - .1, 1), (DAYS, DAYE, 3)):
        if a < t < b: k = (t - a) / (b - a) * n; return math.sin(math.pi * (k % 1)) ** 2, k % 1, k
    return 0, .5, (0 if t <= RUN else 1) if t < DAYS else 3
def turn(q, t, on, off, every):
    k = ((t - on) % every) / every if on <= t < off else 0; k = min(1, k / .62); c = q["turn"].data
    for v, r in zip(c.vertices, q["leaf"]):
        w = -r.z / PH; y = z = 0; n = 8
        for i in range(n):
            s = w * (i + .5) / n; a = R(188) * ss(k * 1.5 - s * .5, 0, 1); y -= math.sin(a) * w * PH / n; z -= math.cos(a) * w * PH / n
        v.co = (r.x, y, z)
    c.update(); q["turn"].hide_render = k >= .995
def lamp(q, k): power(q["bulb"], 16 * k); q["spot"].data.energy = 44 * k; q["room"].data.energy = 34 * k; q["back"].data.energy = 14 * k
def phone(q, t, on, off, call=None):
    a = ss(t, on, .12) * (1 - ss(t, off, .5)); c = ss(t, call, .12) if call else 0; q["sides"].hide_render = a < .5 or c >= .5; q["call"].hide_render = c < .5; q["pl"].data.energy = 1.5 * max(a, c)
    bz = 0
    for s in ([on, on + .75] + ([call + i * .9 for i in range(8)] if call else [])):
        if s <= t < s + .45: bz = 1
    f = round(t * 30); q["ph"].rotation_euler = (R(-16), R(1.5) * bz * (1 if f % 2 else -1), R(6)); q["ph"].location.x = .33 + .003 * bz * (1 if f // 2 % 2 else -1)
def pose(t):
    camera(t); d, across, n = dawn(t); wet = 1 - ss(t, DAYS, 1.0)
    BG.inputs[0].default_value = (*[mix(a, b, d) for a, b in zip((.04, .08, .24), (.50, .68, 1))], 1); BG.inputs[1].default_value = mix(.10, .55, d); moon.data.energy = 420 * (1 - d); street.data.energy = 60 * (1 - d)
    sunL.energy = 3.4 * d; sunL.color = (1, mix(.62, .86, d), mix(.32, .66, d)); sun.rotation_euler = (R(52), 0, R(mix(-60, 60, across)))
    # them: lit from the start, brighter when they are warmed up, resting at the end
    lamp(TH, (1 + 1.1 * ss(t, E["warm"], .7) * (1 - ss(t, E["that"], 1))) * mix(1, .16, ss(t, E["ready"] - .6, .9))); turn(TH, t, .5, E["that"], 1.25)
    for i, o in enumerate(TH["pile"]): s = ss(t, RUN + .25 + (i - 3) * (SIDES - RUN - .5) / 5, .22) if i >= 3 else 1; o.scale = (max(.001, s),) * 3 if s < .02 else (1, 1, 1); o.location.z = DT + .0145 + i * .0275 + .16 * (1 - s)
    phone(TH, t, BUZZ, E["building"])
    # you: dark until the lamp clicks on, then it stays on
    lamp(YO, (1 + .25 * math.exp(-max(0, t - LAMP) * 5)) * (t >= LAMP) * mix(1, 1.5, ss(t, E["ready"] - .6, .9))); turn(YO, t, DAYS, E["ready"] + 20, 1.25)
    for i, o in enumerate(YO["pile"]): s = ss(t, DAYS + .35 + i * (DAYE - DAYS - .6) / 9, .22); o.scale = (.001,) * 3 if s < .02 else (1, 1, 1); o.location.z = DT + .0145 + i * .0275 + .16 * (1 - s)
    for i, o in enumerate(YO["pins"]): o.scale = (max(.001, ss(t, DAYS + .6 + i * (DAYE - DAYS - 1) / 8, .25)),) * 3
    YO["still"].hide_render = t < LAMP; YO["turn"].hide_render |= t < LAMP                 # no script on your stand until you get to work
    phone(YO, t, BUZZ, E["that"] + .2, CALL); YO["still"].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .22 * ss(t, LAMP, .15)
    LT.default_value = mix(1.1, .25, ss(t, E["ready"] - .6, .9)); LY.default_value = mix(.55, 1.4, ss(t, LAMP, .2))
    for g, lit in OTHERS: power(g, (.9 if lit else .12) * mix(1, .1, ss(t, E["ready"] - 1, .8)))
    V = []
    for x, y, z0, v, L in RP: z = 5.6 - (z0 + v * t) % 9; w = .0035 * wet; L *= wet; V += [x - w, y, z, x + w, y, z, x + .02, y, z + L]
    rm.vertices.foreach_set("co", V); rm.update(); rain.hide_render = wet < .02; power(RG, mix(.55, 1.6, d))

# ---------- render ----------
r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, P.pct; c = sc.cycles; c.samples = P.samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; r.use_persistent_data = True
sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.exposure = .1; r.image_settings.file_format = "PNG"; os.makedirs(P.out, exist_ok=True)
if P.times: jobs = [(f"t{float(x):05.2f}", float(x)) for x in P.times.split(",")]
else: a, z = map(int, P.range.split(":")); jobs = [(f"f{i:04d}", i / P.fps) for i in range(a, z)]
for nm, t in jobs:
    p = f"{P.out}/{nm}.png"
    if os.path.exists(p) and not P.times: continue
    s = time.time(); pose(t); r.filepath = p; bpy.ops.render.render(write_still=True); print(nm, f"{time.time() - s:.1f} s", flush=True)
