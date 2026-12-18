"""How an iPhone camera catches a picture: 22 shots. Parts and colours: models.py. Units: mm."""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "../../../lab/blender-science-run"))
from models import *   # noqa: F401,F403,E402
from models import B, O, N, bmesh, revolve, glass, math_, YELLOW, GRASS, dense, Vector, Matrix, Module, Rays, phone, tripod, garden, duck, glow, image_mat, light, studio, cam, orbit, text, finger, slab, tube   # noqa: E402

from math import sin, cos, pi   # noqa: E402

TILT = math.radians(18)                     # the phone leans forward so its camera looks down at the duck
DUCK_AT = Vector((0, 330, 0))
PHONE_AT = Vector((0, 0, 112))               # centre of the phone, held by the tripod
EXTRA = {}


def shot(name, samples=24, engine="cycles"):
    def deco(fn):
        def run(S):
            bpy.context.scene.view_settings.look = "AgX - Punchy"
            S.after_engine = [lambda s, e: (setattr(s.cycles, "transparent_max_bounces", 64),
                                            setattr(s.cycles, "transmission_bounces", 24),
                                            setattr(s.cycles, "glossy_bounces", 8),
                                            setattr(s.cycles, "max_bounces", 32))]
            fn(S)
        B.SHOTS[name] = (run, engine, samples)
        return fn
    return deco


def down_up(t, a, b, c=None, d=None):
    v = B.smooth(t, a, b)
    return v if c is None else v * (1 - B.out(t, c, d, 2))


def tex(name):
    return os.path.join(HERE, "tex", name)


# ---------- the garden set ----------
def phone_matrix():
    """Phone local -> world: standing in portrait, screen toward -y, tilted forward by TILT."""
    return Matrix.Translation(PHONE_AT) @ Matrix.Rotation(pi / 2 - TILT, 4, "X")


def main_lens_world():
    W, H, T = 71.5, 147.5, 7.85
    bx, by = W / 2 - 19.5, H / 2 - 19.5
    p = phone_matrix() @ Vector((bx + 8.2, by + 8.0, -T / 2 - 3.6))
    d = (phone_matrix().to_3x3() @ Vector((0, 0, -1))).normalized()
    return p, d


def garden_set(S, screen=None, duck_rot=0.0, rig=True):
    garden(S, (0, 150, 0))
    d = duck(DUCK_AT, 92.0, duck_rot)
    R = None
    if rig:
        R = phone(S, screen)
        R.matrix_world = phone_matrix()
        cm = B.mat("ClampM", (.10, .55, .95), .35, coat=.3)
        T = 7.85
        bar = slab("ClampBar", 84, 16, -4, 4, cm, 3, 1)
        bar.matrix_world = phone_matrix() @ Matrix.Translation((0, -20, -T / 2 - 4.2))
        for sx in (-1, 1):
            jaw = slab("Jaw", 5, 16, -T / 2 - 8, T / 2 + 1.6, cm, 1.5, .8)
            jaw.matrix_world = phone_matrix() @ Matrix.Translation((sx * (71.5 / 2 + 2.6), -20, 0))
            lip = slab("Lip", 7, 16, 0, 1.6, cm, .7, .5)
            lip.matrix_world = phone_matrix() @ Matrix.Translation((sx * (71.5 / 2 - .4), -20, T / 2))
        knob = (phone_matrix() @ Vector((0, -20, -T / 2 - 8.2)))
        tp = tripod(h=62)
        tp.location = (0, knob.y + 6, 0)
        tube("TripodPost", [(0, knob.y + 6, 56), (0, knob.y + 6, knob.z - 10), knob], 3.2, cm, 16)
    return d, R


def screen_mat(name="ScreenM", k=1.4):
    return image_mat(name, tex("screen.png"), k)


@shot("photo", 128)
def photo(S):
    """The picture the phone takes: rendered from the main lens, used on the phone's screen and on the chip."""
    garden_set(S, rig=False)
    p, d = main_lens_world()
    B.camera(lambda t: (p, DUCK_AT + Vector((0, 0, 44)), 46), S)
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = 1440, 1920


@shot("s01", 24)
def s01(S):
    """Garden: behind the purple phone on its tripod; the screen shows the duck; a finger taps the shutter."""
    garden_set(S, screen_mat())
    tap = S.cue("photos", default=1.6) - .25
    # shutter button on the screen (local), in world
    W, H, T = 71.5, 147.5, 7.85
    btn = phone_matrix() @ Vector((0, -H / 2 + 21, T / 2 + .2))
    nrm = (phone_matrix().to_3x3() @ Vector((0, 0, 1))).normalized()

    def tip(t):
        press = B.smooth(t, tap - .55, tap) * (1 - B.smooth(t, tap + .12, tap + .5))
        return btn + nrm * (30 * (1 - press) + .3) + Vector((26, -4, -14)) * (1 - press)
    f = finger(S, tip)
    f.scale = (11, 11, 11)
    f.rotation_euler = (pi / 2 - TILT, 0, math.radians(28))
    flash = B.prim("plane", "Flash", glow("FlashM", (1, 1, 1), 6, clip=False))
    flash.matrix_world = phone_matrix() @ Matrix.Translation((0, 0, T / 2 + .05)) @ Matrix.Diagonal((33, 71, 1, 1))
    B.visible(flash, lambda t: tap + .02 < t < tap + .14, S)
    cam(S, lambda t: (PHONE_AT + Vector((-70 + 26 * B.smooth(t, 0, S.dur), -260 + 50 * B.smooth(t, 0, S.dur), 30)),
                      PHONE_AT + Vector((0, 120, -40)), 30), 30, 2.8, lambda t: PHONE_AT + Vector((0, 0, 0)), wout=-.5)


@shot("s02", 32)
def s02(S):
    """Whip in: the chip alone on a bright sweep, holding a gray, upside-down duck. Hook: it can't see color."""
    studio()
    m = Module(S, parts=("chip", "flex"), image=image_mat("ChipGray", tex("chip_gray.png"), 1.1))
    light((0, 0, 0), 40)
    cam(S, lambda t: (orbit((0, 0, 0), 24 - 3 * B.smooth(t, 0, S.dur), 270 + 10 - 14 * B.smooth(t, 0, S.dur), 58), (.6, 0, -.6), 40), 40, 4.0, win=.6)


# ---------- the exploded module ----------
def layer_gap(name):
    return {"flex": -10, "chip": -6, "ir": -2.5, "base": 0, "magnets": 3, "coil": 7, "barrel": 12, "spring": 17, "can": 21, "cover": 27}[name]


@shot("s03", 24)
def s03(S):
    """SHOWPIECE 1, the exploded camera: the parts drift apart in a stack; each lights up as it is named."""
    studio((.36, .66, 1.0), (1.0, .70, .50))
    cues = {"cover": S.cue("cover"), "lenses": S.cue("lenses"), "motor": S.cue("motor"), "chip": S.cue("chip")}

    def hl(t, nm):
        a = cues.get(nm)
        return 0 if a is None else down_up(t, a - .1, a + .15, a + .9, a + 1.4)
    k = lambda t: B.out(t, 0, 2.2, 3)
    m = Module(S, explode=lambda t, nm: layer_gap(nm) * k(t), shift=lambda t: 0, glow_part=hl,
               glow_coil=lambda t: hl(t, "motor"), can=False)
    light((0, 0, 5), 70, key=1.0)
    cam(S, lambda t: (orbit((0, 0, 12), 74 - 8 * B.smooth(t, 0, S.dur), 30 + 24 * B.smooth(t, 0, S.dur), 18), (0, 0, 11), 50), 50, 8)


# ---------- optics ----------
SHARP, BLUR = -.12, .30                        # lens-stack offsets (mm): in focus, and too far from the chip
HEAD, GRASS_H = 50.0, -40.0                    # object heights (mm, at 300 mm) of the duck's head and the grass below it
SRC = [(HEAD, YELLOW, "Head"), (GRASS_H, GRASS, "Grass")]


def beam_mat(name, color, k=6.0):
    """Glowing light that exists only behind its head: `u` (0..1 along the tube) < head. Returns (material, head socket)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    at, hv = N(nt, "Attribute"), N(nt, "Value")
    at.attribute_name = "u"
    hv.outputs[0].default_value = 0
    on = math_(nt, "LESS_THAN", at.outputs["Fac"], hv.outputs[0])
    e, tr, mx, o = N(nt, "Emission"), N(nt, "BsdfTransparent"), N(nt, "MixShader"), N(nt, "OutputMaterial")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = k
    nt.links.new(on, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs["Surface"])
    return m, hv.outputs[0]


def die_mat(S, sharp, blur, blur_fn=lambda t: 0.0, k_fn=lambda t: 1.0, name="DieImg"):
    """The chip's face: silvery silicon carrying a glowing picture; blur_fn mixes in the blurred picture, k_fn its brightness."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (.03, .03, .05, 1)
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = 0, .3
    b.inputs["Coat Weight"].default_value = .3
    a, c = N(nt, "TexImage"), N(nt, "TexImage")
    a.image = bpy.data.images.load(tex(sharp), check_existing=True)
    c.image = bpy.data.images.load(tex(blur), check_existing=True)
    mx = N(nt, "Mix", data_type="RGBA")
    nt.links.new(a.outputs["Color"], mx.inputs["A"]); nt.links.new(c.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], b.inputs["Emission Color"])
    B.track(mx.inputs["Factor"], "default_value", blur_fn, S)
    B.track(b.inputs["Emission Strength"], "default_value", k_fn, S)
    return m


def lens_glow(S, mod, fn):
    """fn(t, i) -> 0..1: lights lens i (0 = top) aqua, to count them."""
    for i, ob in enumerate(mod.lenses):
        b = B.bsdf(ob.active_material)
        b.inputs["Emission Color"].default_value = (.35, 1.0, .9, 1)
        B.track(b.inputs["Emission Strength"], "default_value", lambda t, i=i: .45 * fn(t, i), S)


@shot("s04", 24)
def s04(S):
    """Garden from above and behind: light streams from the duck (yellow from its head, green from the grass) into the camera."""
    garden_set(S, screen_mat())
    lens, d = main_lens_world()
    pts = {"Head": DUCK_AT + Vector((0, -30, 72)), "Grass": DUCK_AT + Vector((-10, -70, 6))}
    for nm, col in (("Head", YELLOW), ("Grass", GRASS)):
        m, head = beam_mat("Beam" + nm, col, 8)
        B.track(head, "default_value", lambda t, nm=nm: 1.02 * B.out(t, .15 + (.25 if nm == "Grass" else 0), 1.5, 2), S)
        for i in range(5):
            a = 2 * pi * i / 5
            end = lens + Vector((2.6 * cos(a), 0, 2.6 * sin(a)))
            tube("Beam" + nm, dense([pts[nm], end], 6), 1.1, m, 8)
    cam(S, lambda t: (Vector((-400 + 30 * B.smooth(t, 0, S.dur), -40, 250 - 20 * B.smooth(t, 0, S.dur))), Vector((10, 160, 80)), 28), 28, 4.0, lambda t: Vector((0, 160, 90)))


@shot("s05", 32)
def s05(S):
    """SHOWPIECE 2, the seven-lens cutaway: the barrel cut in half, light from the duck bending at every lens surface."""
    studio((.36, .66, 1.0), (.75, .92, 1.0))
    seven = S.cue("seven", default=.04)
    mod = Module(S, half=True, shift=lambda t: SHARP, image=die_mat(S, "chip_color.png", "chip_color_blur.png", k_fn=lambda t: 1.05 * B.smooth(t, .9, 1.6)), can=False)
    lens_glow(S, mod, lambda t, i: down_up(t, seven + .07 * i, seven + .07 * i + .12, seven + .07 * i + .35, seven + .07 * i + .6))
    Rays(S, None, SRC, shift=lambda t: SHARP, grow=lambda t: B.out(t, .1, 1.4, 2), n=5, r=.05)
    light((0, 0, 4), 40, key=.8)
    cam(S, lambda t: (orbit((0, 0, 4.3), 30 - 4 * B.smooth(t, 0, S.dur), 12 + 10 * B.smooth(t, 0, S.dur), 12), (0, 0, 4.3), 50), 50, 11)


@shot("s06", 32)
def s06(S):
    """The rays cross and land on the chip: the camera tilts down the cutaway to the chip, where the tiny picture glows."""
    studio((.36, .66, 1.0), (.75, .92, 1.0))
    mod = Module(S, half=True, shift=lambda t: SHARP, image=die_mat(S, "chip_color.png", "chip_color_blur.png", k_fn=lambda t: 1.05), can=False)
    Rays(S, None, SRC, shift=lambda t: SHARP, n=5, r=.04)
    light((0, 0, 2), 40, key=.8)
    k = lambda t: B.smooth(t, 0, S.dur)
    cam(S, lambda t: (orbit((0, 0, 1.6 - 1.2 * k(t)), 20 - 8 * k(t), -12 - 14 * k(t), 16 + 30 * k(t)), (0, 0, 1.6 - 1.6 * k(t)), 50), 50, 8)


@shot("s07", 32)
def s07(S):
    """Over the chip: the duck's picture glows on it upside down (head toward the bottom of the frame)."""
    studio()
    Module(S, parts=("chip", "flex"), image=die_mat(S, "chip_color.png", "chip_color_blur.png", k_fn=lambda t: 1.05))
    light((0, 0, 0), 40)
    cam(S, lambda t: (orbit((0, 0, 0), 17 - 2.5 * B.smooth(t, 0, S.dur), 270, 70), (.3, 0, -.2), 40), 40, 5.6)


@shot("s08", 32)
def s08(S):
    """The picture goes blurry."""
    studio()
    Module(S, parts=("chip", "flex"), image=die_mat(S, "chip_color.png", "chip_color_blur.png", blur_fn=lambda t: B.smooth(t, .15, 1.0), k_fn=lambda t: 1.05))
    light((0, 0, 0), 40)
    cam(S, lambda t: (orbit((0, 0, 0), 14.5 - 1.5 * B.smooth(t, 0, S.dur), 270 + 8 * B.smooth(t, 0, S.dur), 70), (.3, 0, -.2), 40), 40, 5.6)


@shot("s09", 24)
def s09(S):
    """Pull back from the blurry picture to the cut-open camera: the motor (copper coil, pink magnets) round the lenses."""
    studio((.36, .66, 1.0), (1.0, .70, .50))
    mot = S.cue("motor", default=.1)
    mod = Module(S, half=True, shift=lambda t: BLUR, image=die_mat(S, "chip_color.png", "chip_color_blur.png", blur_fn=lambda t: 1, k_fn=lambda t: 1.05), can=False,
                 glow_part=lambda t, nm: down_up(t, mot, mot + .25, mot + 1.1, mot + 1.5) if nm == "motor" else 0, glow_coil=lambda t: down_up(t, mot, mot + .25, mot + 1.1, mot + 1.5))
    light((0, 0, 4), 50)
    k = lambda t: B.out(t, 0, S.dur, 3)
    cam(S, lambda t: (orbit((0, 0, 1 + 3 * k(t)), 12 + 26 * k(t), -70 + 50 * k(t), 60 - 44 * k(t)), (0, 0, 3.6 * k(t)), 50), 50, 9)


def field_lines(S, mod, fn):
    """Pink magnetic push: glowing arcs from each magnet into the coil, brightening with fn(t)."""
    m, v = beam_mat("FieldM", (1.0, .35, .7), 4)
    B.track(v, "default_value", lambda t: 1.02 * fn(t), S)
    for ang in (0, pi / 2, pi):
        for z in (2.9, 3.9, 4.9):
            pts = []
            for i in range(13):
                u = i / 12
                r = 5.30 + .55 * (1 - u)
                pts.append((r * cos(ang + (u - .5) * .5) , r * sin(ang + (u - .5) * .5), z + .25 * sin(pi * u)))
            o = tube("Field", pts, .035, m, 6)
            o.parent = mod.L["magnets"]


@shot("s10", 32)
def s10(S):
    """SHOWPIECE 3, the voice-coil motor: gold power runs up the flex into the copper coil, the coil glows, the pink magnets
    push back, and the whole lens stack rides on its spring."""
    studio((.36, .66, 1.0), (1.0, .70, .50))
    pw, mg = S.cue("power", default=.9), S.cue("magnets", default=2.3)
    on = lambda t: B.smooth(t, pw - .1, pw + .3)
    mod = Module(S, half=True, shift=lambda t: BLUR + (SHARP - BLUR) * B.smooth(t, mg - .1, S.dur + 1.2) * .45, can=False, cover=False,
                 image=die_mat(S, "chip_color.png", "chip_color_blur.png", blur_fn=lambda t: 1, k_fn=lambda t: 1.05), glow_coil=on)
    field_lines(S, mod, lambda t: B.smooth(t, mg - .4, mg))
    # power: gold beads running along a trace on the flex and up a lead into the coil
    m, head = beam_mat("PowerM", (1.0, .78, .2), 9)
    path = [(4.0, -14, -1.1), (4.0, -7.4, -1.1), (5.6, -5.6, -.9), (5.6, -5.0, 1.2), (5.05, 0.6, 2.4)]
    tube("Lead", dense(path, .2), .05, m, 8)
    B.track(head, "default_value", lambda t: 1.02 * B.smooth(t, pw - .5, pw + .15), S)
    light((0, 0, 4), 45)
    k = lambda t: B.smooth(t, 0, S.dur)
    cam(S, lambda t: (Vector((4.3, 0, 3.8)) + orbit((0, 0, 0), 12 - 2.5 * k(t), 25 - 15 * k(t), 18 - 6 * k(t)), Vector((4.0, 0, 3.6)), 50), 50, 6, lambda t: (4.9, 0, 3.8))


@shot("s11", 32)
def s11(S):
    """Side cutaway with rays: the lens stack slides, and the rays' meeting point moves down onto the chip."""
    studio((.36, .66, 1.0), (.75, .92, 1.0))
    sh = lambda t: BLUR + (SHARP - BLUR) * (.45 + .55 * B.smooth(t, .1, 1.7))
    mod = Module(S, half=True, shift=sh, can=False, glow_coil=lambda t: 1 - .6 * B.smooth(t, 1.4, 2.2),
                 image=die_mat(S, "chip_color.png", "chip_color_blur.png", blur_fn=lambda t: 1 - B.smooth(t, .4, 1.9), k_fn=lambda t: 1.05))
    Rays(S, None, SRC, shift=sh, n=5, r=.035)
    light((0, 0, 2), 40, key=.8)
    cam(S, lambda t: (orbit((0, 0, 1.3), 13.5, -14 + 8 * B.smooth(t, 0, S.dur), 8), (0, 0, 1.3), 50), 50, 9)


@shot("s12", 32)
def s12(S):
    """The duck snaps sharp on the chip."""
    studio()
    sharp = S.cue("sharp", default=.8)
    Module(S, parts=("chip", "flex"), image=die_mat(S, "chip_color.png", "chip_color_blur.png", blur_fn=lambda t: 1 - B.out(t, .05, sharp + .1, 3), k_fn=lambda t: 1.05))
    light((0, 0, 0), 40)
    cam(S, lambda t: (orbit((0, 0, 0), 15.5 - 2 * B.smooth(t, 0, S.dur), 270, 72), (.3, 0, -.2), 40), 40, 5.6)


# ---------- the bucket field (pitch 1 = one bucket; the chip's picture sampled in tex/grid.json) ----------
G = None
CUP_H, FLOOR = .72, 0.0
RED_AT = (9, 13)                                   # the red-window bucket the story follows (column, row): in the duck's head


def grid():
    global G
    if G is None:
        G = json.load(open(tex("grid.json")))
        for row in G["rgb"]:
            for c in row:
                c.append(.2126 * c[0] + .7152 * c[1] + .0722 * c[2])
    return G


def window_color(i, j):
    """Quad pattern: 2x2 blocks of one colour, the blocks in a G R / B G checker (twice as many green)."""
    bi, bj = (i // 2) % 2, (j // 2) % 2
    return {(0, 0): "G", (1, 0): "R", (0, 1): "B", (1, 1): "G"}[(bi, bj)]


WIN = {"R": (1.0, .05, .03), "G": (.10, 1.0, .12), "B": (.10, .25, 1.0)}


def lum(i, j):
    return grid()["rgb"][j][i][3]


def cell_xy(i, j):
    g = grid()
    return (i - (g["nx"] - 1) / 2, j - (g["ny"] - 1) / 2)


def fill_mat(mode):
    """Emission colour = mix(gold, gray of the object's colour, the object's colour) by two scene-wide factors.
    mode: dict with sockets 'gray' and 'color' (0..1) the shot tracks."""
    m = bpy.data.materials.new("FillM")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    oi = N(nt, "ObjectInfo")
    bw = N(nt, "RGBToBW")
    nt.links.new(oi.outputs["Color"], bw.inputs[0])
    gray = N(nt, "CombineColor")
    for k in ("Red", "Green", "Blue"):
        nt.links.new(bw.outputs[0], gray.inputs[k])
    m1, m2 = N(nt, "Mix", data_type="RGBA"), N(nt, "Mix", data_type="RGBA")
    m1.inputs["A"].default_value = (1.0, .50, .04, 1)
    nt.links.new(gray.outputs[0], m1.inputs["B"])
    nt.links.new(m1.outputs["Result"], m2.inputs["A"])
    nt.links.new(oi.outputs["Color"], m2.inputs["B"])
    e, o = N(nt, "Emission"), N(nt, "OutputMaterial")
    nt.links.new(m2.outputs["Result"], e.inputs["Color"])
    e.inputs["Strength"].default_value = 1.6
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    cv = N(nt, "Value")
    own = math_(nt, "SUBTRACT", 1.0, oi.outputs["Alpha"])          # an object colour with alpha 0 always shows its own colour
    nt.links.new(math_(nt, "MAXIMUM", cv.outputs[0], own), m2.inputs["Factor"])
    mode["gray"], mode["color"], mode["k"] = m1.inputs["Factor"], cv.outputs[0], e.inputs["Strength"]
    return m


class Field:
    """Lilac silicon floor, white bucket cups, a glowing fill in each (height = brightness x fill(t)), optional coloured
    windows with microlens domes. Parent empty `root` sets the scale (pitch)."""

    def __init__(self, S, pitch=1.0, loc=(0, 0, 0), fill=lambda t: 1.0, gray=lambda t: 0.0, color=lambda t: 0.0,
                 windows=None, span=None, k=lambda t: 1.6, tiles=None):
        self.S = S
        g = grid()
        self.root = B.empty("Field", loc)
        self.root.scale = (pitch,) * 3
        nx, ny = g["nx"], g["ny"]
        span = span or (0, nx, 0, ny)
        self.span = span
        w = (nx + 2) * 1.0, (ny + 2) * 1.0
        fl = slab("Silicon", nx + 1.2, ny + 1.2, -1.2, 0, B.mat("SiM", (.30, .14, .78), .35, coat=.3, noise=(3, (.42, .22, .92), .4)), .3, .1)
        fl.parent = self.root
        cup_m = B.mat("CupM", (.86, .86, .96), .3, coat=.5, emit=(1, 1, 1), emit_strength=.12)
        prof = [(.30, .06), (.36, .06), (.40, CUP_H), (.42, CUP_H + .04), (.34, CUP_H + .04), (.30, CUP_H - .02), (.27, .10), (.001, .10), (.001, .0), (.30, .0)]
        cup = revolve("Cup", [(.001, 0), (.36, 0), (.40, CUP_H), (.43, CUP_H + .035), (.35, CUP_H + .035), (.31, CUP_H - .02), (.25, .12), (.001, .12)], cup_m, False, 32)
        cup.parent = self.root
        cup.hide_render = True
        cup.location = (0, 0, -100)
        self.mode = {}
        fm = fill_mat(self.mode)
        B.track(self.mode["gray"], "default_value", gray, S)
        B.track(self.mode["color"], "default_value", color, S)
        B.track(self.mode["k"], "default_value", k, S)
        disc = revolve("Fill", [(.001, 0), (.26, 0), (.30, 1.0), (.001, 1.0)], fm, False, 32)
        disc.hide_render = True
        disc.location = (0, 0, -100)
        self.fills = B.empty("Fills")
        self.fills.parent = self.root
        self.fills.location = (0, 0, .12)
        B.track(self.fills, "scale", lambda t: (1, 1, max(.002, fill(t))), S)
        self.cells, self.tiles = {}, {}
        if tiles:
            tile_src = slab("Tile", .97, .97, 0, .06, fm, .06, .02)
            tile_src.hide_render = True
            tile_src.location = (0, 0, -100)
        for j in range(span[2], span[3]):
            for i in range(span[0], span[1]):
                x, y = cell_xy(i, j)
                c = cup.copy(); c.data = cup.data; B.link(c); c.parent = self.root; c.location = (x, y, 0); c.hide_render = False
                f = disc.copy(); f.data = disc.data; B.link(f); f.parent = self.fills
                L = lum(i, j)
                f.location = (x, y, 0)
                f.scale = (1, 1, max(.02, .55 * L))
                f.hide_render = False
                rgb = g["rgb"][j][i]
                f.color = (min(1, rgb[0] * 1.15), min(1, rgb[1] * 1.15), min(1, rgb[2] * 1.15), 1)
                self.cells[(i, j)] = (c, f)
                if tiles:
                    tl = tile_src.copy(); tl.data = tile_src.data; B.link(tl); tl.parent = self.root; tl.hide_render = False
                    tl.color = f.color
                    d = .04 * ((i * 7 + j * 5) % 9)
                    B.track(tl, "location", lambda t, x=x, y=y, d=d: (x, y, CUP_H + .08 + 3 * (1 - B.out(t - d, 0, 1, 2) if False else 0)), S, step=30)
                    B.track(tl, "scale", lambda t, d=d: (max(.001, tiles(t - d)),) * 2 + (1,), S, step=2)
                    self.tiles[(i, j)] = tl
        self.windows = {}
        if windows:
            self.add_windows(windows)

    def add_windows(self, drop):
        """drop(t, i, j, colour) -> height above the cup (0 = seated)."""
        ms = {k: B.mat("Win" + k, v, .08, trans=.85, ior=1.5, emit=v, emit_strength=.55, coat=.4) for k, v in WIN.items()}
        dome_m = glass("Microlens", (.95, 1.0, 1.0), 1.5, .02)
        tile = slab("WinTile", .94, .94, 0, .12, ms["R"], .08, .03)
        tile.hide_render = True
        dome = B.prim("uv_sphere", "Dome", dome_m, (0, 0, -100), radius=.44, segments=32, ring_count=16)
        dome.scale = (1, 1, .55)
        dome.hide_render = True
        bm = bmesh.new(); bm.from_mesh(dome.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.001], context="VERTS")
        bm.to_mesh(dome.data); bm.free()
        for (i, j), (c, f) in self.cells.items():
            k = window_color(i, j)
            R = B.empty("Win"); R.parent = self.root
            x, y = cell_xy(i, j)
            B.track(R, "location", lambda t, i=i, j=j, k=k, x=x, y=y: (x, y, CUP_H + .04 + drop(t, i, j, k)), self.S, step=2)
            tl = tile.copy(); tl.data = tile.data.copy() if False else tile.data; B.link(tl); tl.parent = R; tl.location = (0, 0, 0); tl.hide_render = False
            tl.material_slots[0].link = "OBJECT"; tl.material_slots[0].material = ms[k]
            dm = dome.copy(); dm.data = dome.data; B.link(dm); dm.parent = R; dm.location = (0, 0, .12); dm.hide_render = False
            self.windows[(i, j)] = R


def field_light(r=30, warm=1.0):
    light((0, 0, 0), r, key=1.0, fill=1.2, rim=.8)


@shot("s13", 32)
def s13(S):
    """SHOWPIECE 4, the dive: from the whole chip down into its face, where a field of tiny buckets waits."""
    studio()
    Module(S, parts=("chip", "flex"), image=die_mat(S, "chip_color.png", "chip_color_blur.png", k_fn=lambda t: 1.05 * (1 - B.smooth(t, .9, 1.8))))
    g = grid()
    u0, u1, v0, v1 = g["uv"]
    pitch = 9.8 * (u1 - u0) / g["nx"]
    cx = -4.9 + 9.8 * (u0 + u1) / 2
    cy = -3.7 + 7.4 * (1 - (v0 + v1) / 2)
    F = Field(S, pitch, (cx, cy, -.012), fill=lambda t: .12)
    F.root.scale = (pitch, pitch, pitch * .5)
    B.track(F.root, "scale", lambda t: (pitch, pitch, pitch * (.05 + .95 * B.smooth(t, .8, 1.9))), S)
    light((0, 0, 0), 40)
    k = lambda t: B.smooth(t, 0, S.dur - .2)
    d = lambda t: 24 * (.75 / 24) ** k(t)
    tgt = Vector((cx - pitch * 4, cy, 0))
    cam(S, lambda t: (tgt + orbit((0, 0, 0), d(t) * 1.0, 270 + 10 * k(t), 72 - 34 * k(t)), tgt + Vector((0, 0, -pitch * .2)), 40), 40, None)


@shot("s14", 32)
def s14(S):
    """Light (yellow streaks) falls into the buckets and knocks gold bits of electricity loose; the fills rise."""
    studio((.42, .70, 1.0), (1.0, .78, .90))
    F = Field(S, 1.0, (0, 0, 0), fill=lambda t: .12 + .88 * B.smooth(t, .3, S.dur - .3), span=(0, 20, 4, 24))
    cue = S.cue("each", default=2.6)
    rnd = random.Random(4)
    pm = glow("PhotonM", (1.0, .95, .55), 12, clip=False)
    em = glow("ElecM", (1.0, .45, .03), 4, clip=False)
    near = [(i, j) for (i, j) in F.cells if 4 <= i < 16 and 6 <= j < 18]
    for n in range(130):
        i, j = rnd.choice(near)
        x, y = cell_xy(i, j)
        t0 = rnd.uniform(0, S.dur - .7)
        ph = B.prim("uv_sphere", "Photon", pm, (0, 0, 0), radius=.07, segments=12, ring_count=8)
        ph.scale = (1, 1, 9)
        B.track(ph, "location", lambda t, x=x, y=y, t0=t0: (x, y, CUP_H + 6 - 6.6 * B.clamp((t - t0) / .35)), S)
        B.visible(ph, lambda t, t0=t0: t0 - .02 < t < t0 + .36, S)
        for q in range(2):
            el = B.prim("uv_sphere", "Bit", em, (0, 0, 0), radius=.10, segments=12, ring_count=8)
            a = rnd.uniform(0, 2 * pi)
            B.track(el, "location", lambda t, x=x, y=y, t0=t0, a=a, q=q: (
                x + .18 * cos(a) * (1 - B.smooth(t, t0 + .4, t0 + .9)),
                y + .18 * sin(a) * (1 - B.smooth(t, t0 + .4, t0 + .9)),
                .2 + .4 * B.out(t, t0 + .35, t0 + .5, 2) - .45 * B.smooth(t, t0 + .5, t0 + .9)), S)
            B.visible(el, lambda t, t0=t0: t0 + .34 < t < t0 + 1.0, S)
    field_light()
    k = lambda t: B.smooth(t, 0, S.dur)
    cam(S, lambda t: (Vector((-2.5 + 2 * k(t), -9.5 + 1.5 * k(t), 7.5 - 1 * k(t))), Vector((0, 1.5, .4)), 32), 32, 2.8, lambda t: (-.5, 0, .4))


@shot("s15", 32)
def s15(S):
    """The phone measures each bucket: a bright scan line sweeps the rows; each fill flashes as it is read."""
    studio((.42, .70, 1.0), (1.0, .78, .90))
    F = Field(S, 1.0)
    g = grid()
    bar = B.prim("cube", "Scan", glow("ScanM", (.55, 1.0, 1.0), 5, clip=False), (0, 0, CUP_H + .15))
    bar.scale = (g["nx"] / 2 + 1, .12, .08)
    y0, y1 = -g["ny"] / 2 - 1, g["ny"] / 2 + 1
    B.track(bar, "location", lambda t: (0, y0 + (y1 - y0) * B.smooth(t, .25, S.dur - .1), CUP_H + .15), S)
    rings = glow("ReadM", (.55, 1.0, 1.0), 4, clip=False)
    for (i, j), (c, f) in F.cells.items():
        if j % 1 == 0 and 6 <= i < 22:
            x, y = cell_xy(i, j)
            ring = revolve("Read", [(.44, CUP_H + .05), (.50, CUP_H + .05), (.50, CUP_H + .09), (.44, CUP_H + .09)], rings, False, 24, smooth=False)
            ring.parent = F.root
            ring.location = (x, y, 0)
            tt = .25 + (S.dur - .35) * (y - y0) / (y1 - y0)
            B.visible(ring, lambda t, tt=tt: tt - .05 < t < tt + .35, S)
    field_light()
    k = lambda t: B.smooth(t, 0, S.dur)
    cam(S, lambda t: (Vector((-6 + 6 * k(t), -21 + 2 * k(t), 17 - 1 * k(t))), Vector((0, -1 + 1.5 * k(t), 0)), 34), 34, None)


def number_mat():
    return B.mat("NumM", (.06, .02, .30), .35, emit=(.20, .08, .70), emit_strength=.6)


@shot("s16", 32)
def s16(S):
    """Numbers rise over the buckets (fuller bucket, bigger number); then the field becomes a gray picture."""
    studio((.42, .70, 1.0), (1.0, .78, .90))
    no = S.cue("no", default=2.8)
    F = Field(S, 1.0, gray=lambda t: B.smooth(t, no - .5, no + .2), tiles=lambda t: B.out(t, no + .2, no + .7, 2))
    nm = number_mat()
    for (i, j), (c, f) in F.cells.items():
        if 5 <= i < 15 and 8 <= j < 20:
            x, y = cell_xy(i, j)
            v = round(255 * lum(i, j))
            o = text("N", str(v), nm, .46, (x, y - .05, 0), (math.radians(60), 0, 0), .06)
            t0 = .2 + .03 * ((i - 5) + (j - 8))
            B.track(o, "location", lambda t, x=x, y=y, t0=t0: (x, y - .05, CUP_H + .25 + .35 * B.out(t, t0, t0 + .4, 2) - 3 * B.smooth(t, no + .3, no + 1.0)), S)
            B.track(o, "scale", lambda t, t0=t0: (max(.001, B.out(t, t0, t0 + .35, 2) * (1 - B.smooth(t, no + .2, no + .7))),) * 3, S)
    field_light()
    k = lambda t: B.smooth(t, 0, S.dur)
    up = lambda t: B.smooth(t, no - .3, S.dur)
    cam(S, lambda t: (Vector((-3.5 + 3.5 * up(t), -8.5 - 6 * up(t), 5.0 + 22 * up(t))), Vector((-3.5 + 3.5 * up(t), 0 - 1 * up(t), .8 - .8 * up(t))), 32), 32, None)


@shot("s17", 32)
def s17(S):
    """SHOWPIECE 5, the colored windows: red, green, then blue glass windows drop onto the buckets, each with a little lens."""
    studio((.42, .70, 1.0), (1.0, .78, .90))
    cues = {"R": S.cue("red", default=1.8), "G": S.cue("green", default=2.6), "B": S.cue("blue", default=3.3)}
    F = Field(S, 1.0, gray=lambda t: 1.0, span=(0, 22, 2, 24))

    def drop(t, i, j, k):
        t0 = cues[k] - .35 + .012 * ((i + j) % 9)
        u = B.clamp((t - t0) / .45)
        h = 9 * (1 - u) ** 2
        if u >= 1:
            h = .25 * abs(sin(min(1, (t - t0 - .45) / .3) * pi)) * (1 - B.clamp((t - t0 - .45) / .3))
        return h
    F.add_windows(drop)
    field_light()
    k = lambda t: B.smooth(t, 0, S.dur)
    cam(S, lambda t: (Vector((-9 + 5 * k(t), -15 + 2 * k(t), 9 - 1 * k(t))), Vector((-.5, 1.5, .6)), 32), 32, 3.5, lambda t: (-2, -1, .6))


def beam(S, name, pts, color, start, dur, r=.06, k=8):
    """A light path that grows from its first point to its last between start and start + dur."""
    m, head = beam_mat(name, color, k)
    tube(name, dense(pts, .08), r, m, 10)
    B.track(head, "default_value", lambda t: 1.02 * B.smooth(t, start, start + dur), S)


def hero_xy():
    return cell_xy(*RED_AT)


@shot("s18", 32)
def s18(S):
    """A red window lets only red light in: red, green and blue light fall together; red goes through into the bucket,
    green and blue bounce off the red glass."""
    studio((.42, .70, 1.0), (1.0, .78, .90))
    F = Field(S, 1.0, gray=lambda t: 1.0, span=(3, 16, 7, 20), windows=lambda t, i, j, k: 0.0)
    x, y = hero_xy()
    top = CUP_H + .16
    for dx, nm, col in ((-.12, "R", (1, .08, .05)), (0, "G", (.1, 1, .15)), (.12, "B", (.15, .3, 1))):
        p0 = Vector((x + dx - 1.6, y, 7.5))
        hit = Vector((x + dx, y, top + .3))
        if nm == "R":
            beam(S, "Ray" + nm, [p0, hit, Vector((x + dx * .5 + .05, y, .25))], col, .2, 1.3)
        else:
            beam(S, "Ray" + nm, [p0, hit, hit + Vector((1.2 + dx * 4, -.6 if nm == "G" else .6, 3.2))], col, .2, 1.5)
    rr = F.cells[RED_AT][1]
    B.track(rr, "color", lambda t: (1, .08 + .9 * (1 - B.smooth(t, .9, 1.4)), .05 + .9 * (1 - B.smooth(t, .9, 1.4)), 0), S)
    F.mode_red = True
    field_light()
    k = lambda t: B.smooth(t, 0, S.dur)
    cam(S, lambda t: (Vector((x - 2.2 + .8 * k(t), y - 6.8 + 1.0 * k(t), 4.2)), Vector((x, y, 1.3)), 35), 35, 4, lambda t: (x, y, 1.0))


@shot("s19", 32)
def s19(S):
    """That bucket's number means red: its number rises above it and glows red; the neighbours' numbers in their colours."""
    studio((.42, .70, 1.0), (1.0, .78, .90))
    F = Field(S, 1.0, gray=lambda t: 1.0, span=(3, 16, 7, 20), windows=lambda t, i, j, k: 0.0)
    x, y = hero_xy()
    red = S.cue("red", default=1.4)
    for (i, j) in F.cells:
        if abs(i - RED_AT[0]) <= 2 and abs(j - RED_AT[1]) <= 2:
            cx, cy = cell_xy(i, j)
            hero = (i, j) == RED_AT
            k = window_color(i, j)
            col = WIN[k] if not hero else (1, .1, .06)
            m = glow("Num" + k + ("H" if hero else ""), col, 3.0 if hero else 1.4, clip=False)
            o = text("N", str(round(255 * lum(i, j))), m, .42 if hero else .3, (cx, cy, 0), (math.radians(60), 0, 0), .05)
            t0 = .05 if hero else .35 + .05 * (abs(i - RED_AT[0]) + abs(j - RED_AT[1]))
            B.track(o, "location", lambda t, cx=cx, cy=cy, t0=t0, hero=hero: (cx, cy, CUP_H + .5 + (.5 if hero else .2) * B.out(t, t0, t0 + .4, 2)), S)
            B.track(o, "scale", lambda t, t0=t0: (max(.001, B.out(t, t0, t0 + .35, 2)),) * 3, S)
    hm = F.cells[RED_AT][1]
    hm.color = (1, .08, .05, 0)
    kk = lambda t: B.smooth(t, 0, S.dur)
    field_light()
    cam(S, lambda t: (Vector((x - 1.0, y - 5.6 + .6 * kk(t), 4.0 - .2 * kk(t))), Vector((x, y, 1.4)), 35), 35, 4, lambda t: (x, y, 1.4))


@shot("s20", 32)
def s20(S):
    """Neighbours lend their colours: green and blue arcs from nearby buckets fly into the red bucket, which takes on its
    true colour; then every bucket does the same and the windows lift away."""
    studio((.42, .70, 1.0), (1.0, .78, .90))
    gr, bl, nb = S.cue("green", default=1.6), S.cue("blue", default=2.5), S.cue("nearby", default=3.2)
    lift = lambda t: B.smooth(t, nb + .3, S.dur)
    F = Field(S, 1.0, gray=lambda t: 1.0, color=lambda t: B.smooth(t, nb + .2, nb + .9),
              tiles=lambda t: B.out(t, nb + .8, nb + 1.3, 2),
              windows=lambda t, i, j, k: 30 * B.smooth(t, nb + .3 + .02 * ((i * 7 + j * 3) % 11), nb + 1.0 + .02 * ((i * 7 + j * 3) % 11)))
    x, y = hero_xy()
    hm = F.cells[RED_AT][1]
    g = grid()
    true = g["rgb"][RED_AT[1]][RED_AT[0]]
    B.track(hm, "color", lambda t: tuple(B.lerp(a, b, B.smooth(t, bl + .4, bl + .9)) for a, b in zip((1, .08, .05), (min(1, true[0] * 1.15), min(1, true[1] * 1.15), min(1, true[2] * 1.15)))) + (0,), S)
    for (i, j) in F.cells:
        if abs(i - RED_AT[0]) <= 2 and abs(j - RED_AT[1]) <= 2 and (i, j) != RED_AT:
            k = window_color(i, j)
            if k == "R":
                continue
            cx, cy = cell_xy(i, j)
            a = Vector((cx, cy, CUP_H + .3)); b = Vector((x, y, CUP_H + .3))
            mid = (a + b) / 2 + Vector((0, 0, 1.0 + .2 * (a - b).length))
            pts = [a * (1 - u) ** 2 + mid * 2 * u * (1 - u) + b * u * u for u in [q / 20 for q in range(21)]]
            st = (gr if k == "G" else bl) - .1 + .04 * ((i + j) % 4)
            beam(S, "Lend" + k, pts, WIN[k], st, .55, .045, 6)
    field_light()
    kk = lambda t: B.smooth(t, 0, S.dur)
    up = lambda t: B.smooth(t, nb, S.dur)
    cam(S, lambda t: (Vector((x - 1.2 + 1 * up(t), y - 6.2 - 6 * up(t), 4.6 + 9 * up(t))), Vector((x + 1.5 * up(t), y + 1 * up(t), 1.2 - .6 * up(t))), 35), 35, None)


@shot("s21", 32)
def s21(S):
    """So the chip only measures light: high over the field, every bucket glows its colour and the buckets make the
    duck's picture, upside down, as the camera rises."""
    studio((.42, .70, 1.0), (1.0, .78, .90))
    F = Field(S, 1.0, gray=lambda t: 1.0, color=lambda t: 1.0, k=lambda t: 1.6, tiles=lambda t: 1.0)
    field_light(40)
    k = lambda t: B.smooth(t, 0, S.dur)
    cam(S, lambda t: (Vector((1.5, -14 + 6 * k(t), 22 + 14 * k(t))), Vector((.5, 0, 0)), 40, 90), 40, None)


@shot("s22", 32)
def s22(S):
    """Back in the garden: the phone's screen shows the colour duck, right side up, with the real duck behind it."""
    garden_set(S, screen_mat())
    k = lambda t: B.smooth(t, 0, S.dur)
    cam(S, lambda t: (PHONE_AT + Vector((70 - 30 * k(t), -230 + 40 * k(t), 10 - 10 * k(t))), PHONE_AT + Vector((10, 120, -30)), 32), 32, 3.2, lambda t: PHONE_AT)


if __name__ == "__main__":
    B.main(HERE)
