"""Sets round the lock: the yellow door and its frame, the bolt and its arm, the wall of other keys, the garden. Units: lock.py."""
from lock import *   # noqa: F401,F403
from lock import B, M, N, box, prism, carve, lathe, circ, slab, tube

YELLOW, PURPLE, PINK = hexc("#FFC21A"), hexc("#8A35FF"), hexc("#FF4FA3")
DX0, DX1 = -.02, 9.0                     # door front and back
EDGE = -9.6                             # door's free edge (y); right-hand side seen from outside
BX, ARM = 7.0, 3.54                     # depth of the bolt, arm length: a quarter turn moves the bolt 2 * ARM * sin 45 = 5.0
THROW = 2 * ARM * sin(pi / 4)


def look():
    """Bright, true colours: the neutral transform keeps a toy red red (AgX turns it pink)."""
    s = bpy.context.scene
    s.view_settings.view_transform, s.view_settings.look = "Khronos PBR Neutral", "None"
    s.view_settings.exposure = 0


def wood(name, color, rough=.42):
    return M(name, color, rough, .07, brushed=((3, 3, .22), 3.2, .22), coat=.25)


class Door:
    """Door slab with a round hole for the lock, rose, frame with the bolt's hole, wall. cut: x plane; everything in front of it is gone."""

    def __init__(self, S, cut=None, frame=True, rose=True, panels=True, half=None, wall=True, hole=True, back=False, live=None):
        self.root = R_ = B.empty("DoorR", (0, 0, 0))
        ym, ycut = wood("DoorM", YELLOW), M("DoorCut", hexc("#FFE3A3"), .55, .03, brushed=((3, 3, .22), 4, .25))
        x0 = DX0
        d = box("Door", x0, DX1, EDGE, 30, -60, 34, ym)
        cs = [prism("H1", shell_outline(bw=.86, r=2.06, top=BTOP + .08), "x", .12, LP + .02, ycut), prism("H1b", circ(1.75, 96), "x", -1, DX1 + 1, ycut)] if hole else []
        if hole:
            cs.append(box("H2", BX - 1.75, BX + 1.75, EDGE - 1, 2, -2.55, 2.55, ycut))
            cs.append(box("H3", BX - 1.2, BX + 1.2, -6.4, 5.6, -4.6, 2.55, ycut))
        if cut is not None:
            cs.append(box("H4", *((-5, cut) if not back else (cut, 25)), EDGE - 5, 40, -70, 50, ycut))
        if half is not None:
            cs.append(box("H5", -5, 20, -99, half, -70, 50, ycut))
        carve(d, cs, [live(ycut)] if live else ())
        for c in cs:
            bpy.data.objects.remove(c)
        d.parent = R_
        self.door = d
        if panels and cut is None:
            for z0, z1 in ((7.5, 29), (-50, -7.5)):                       # raised panels
                for k, (g, dx) in enumerate(((0, .28), (1.1, .12), (2.0, .42))):
                    y0, y1 = EDGE + 5.5 + g, 26 - g
                    if half is not None:
                        y0 = max(y0, half)
                    p = slab("Pan", y1 - y0, z1 - z0 - 2 * g, 0, dx, ym, .5, .12)
                    p.rotation_euler = Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0))).to_euler()
                    p.location = (x0, (y0 + y1) / 2, (z0 + z1) / 2)
                    p.parent = R_
        st = mats()["steel"]
        if rose and (cut is None or back):
            rl = live
            pr = [(1.62, .0), (1.62, -.42), (1.70, -.52), (2.1, -.60), (2.55, -.52), (2.95, -.28), (3.12, -.10), (3.16, .0)]
            r_ = lathe("Rose", pr + [(1.62, 0)], st, 128, "x")       # closed, so a cut through it is solid (open profile showed a dark hollow)
            if half is not None:
                c = box("RC", -9, 19, -9, half, -9, 9, M("RoseCut", hexc("#E6ECF6"), .4, .02)); r_2 = lathe("Rose", pr + [(1.62, 0)], st, 128, "x")
                bpy.data.objects.remove(r_); r_ = r_2; carve(r_, [c]); bpy.data.objects.remove(c)
            if rl:
                carve(r_, [], [rl(M("RoseCut", hexc("#E6ECF6"), .4, .02))])
            r_.parent = R_
        if frame:
            wm = wood("FrameM", hexc("#FFFFFF"), .4)
            wc = M("FrameCut", hexc("#CFE2FA"), .55, .03, brushed=((3, 3, .22), 4, .25))
            y1 = EDGE - .35
            fr = box("Frame", -.6, DX1 + 1, y1 - 9, y1, -60, 60, wm)
            cs = [box("SH", BX - 1.6, BX + 1.6, y1 - 6.2, y1 + 1, -2.45, 2.45, wc)]
            if cut is not None:
                cs.append(box("H4", *((-5, cut) if not back else (cut, 25)), -99, 40, -70, 70, wc))
            carve(fr, cs, [live(wc)] if live else ())
            for c in cs:
                bpy.data.objects.remove(c)
            sp = slab("Strike", 5.6, 9.6, 0, .14, st, .5, .05)                # strike plate, with its hole
            h = box("SpH", -1.62, 1.62, -2.47, 2.47, -1, 1, st)
            carve(sp, [h]); bpy.data.objects.remove(h)
            if cut is not None:
                h = box("SpC", *((-9, cut - BX) if not back else (cut - BX, 9)), -9, 9, -1, 1, st); carve(sp, [h]); bpy.data.objects.remove(h)
            sp.rotation_euler = (-pi / 2, 0, 0)
            sp.location = (BX, y1 + .01, 0)
            self.frame = fr
        if wall:
            w = box("Wall", 2.5, 6, EDGE - 60, EDGE - 9.3, -60, 60, M("WallM", hexc("#FF8E72"), .7, .05, grain=(6, .25)))
            self.wall = w


class Bolt:
    """The sliding bolt, its slotted tail and the arm that drives it. ang(t): the plug's turn in degrees, 0 (locked) to 90 (open)."""

    def __init__(self, S, ang, parent=None, key_end=True):
        pm = M("BoltM", PURPLE, .24, .10, metal=.35, coat=.6)
        mt = mats()
        b = B.empty("BoltR")
        self.root = b
        if parent:
            b.parent = parent
        body = slab("BoltB", 2.7, 4.4, -13.85, -8.2, pm, .38, .22)          # drawn back, its front sits .6 inside the door edge (fresh viewer 3)       # local z = y
        rot = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
        body.matrix_local = rot.to_4x4()
        tail = prism("BoltT", [(-8.5, -4.15), (-1.55, -4.15), (-1.55, -2.05), (-6.6, -2.05), (-7.2, -1.4), (-7.2, 1.6), (-8.5, 1.6)], "x", BX - .28, BX + .28, pm)
        sl = box("Slot", BX - 2, BX + 2, -2.5 - .36, -2.5 + .36, -3.54 - .37, -2.12, pm)
        carve(tail, [sl]); bpy.data.objects.remove(sl)
        body.location = (BX, 0, 0)
        for o in (body, tail):
            o.parent = b
        self.shift = lambda t: THROW / 2 - ARM * cos(math.radians(45 + ang(t)))      # exact: the pin's y
        B.track(b, "location", lambda t: (0, self.shift(t), 0), S)
        # bar, hub and arm
        self.arm = a = B.empty("ArmR")
        if parent:
            a.parent = parent
        pk = M("BarM", PINK, .26, .06, metal=.3, coat=.6)
        bar = slab("Bar", .34, 1.3, LP - .3, BX + .9, pk, .12, .05)
        bar.rotation_euler = (pi / 2, 0, pi / 2)
        hub = lathe("Hub", [(0, 6.05), (.75, 6.05), (.8, 6.1), (.8, 6.62), (.75, 6.67), (0, 6.67)], pk, 96, "x")   # small, so the gold plug end shows round it (fresh viewer 2)
        ar = prism("Arm", [(-.78, 0), (.78, 0), (.50, -ARM)] + [(.50 * cos(k), -ARM - .50 * sin(k)) for k in [pi * i / 12 for i in range(1, 12)]] + [(-.50, -ARM)], "x", 6.1, 6.62, pk)
        pin = lathe("ArmP", [(0, 6.5), (.33, 6.5), (.33, 7.42), (.28, 7.47), (0, 7.47)], mt["steel"], 64, "x")
        pin.location = (0, 0, -ARM)
        for o in (bar, hub, ar, pin):
            o.parent = a
        B.track(a, "rotation_euler", lambda t: (math.radians(ang(t) - 45), 0, 0), S)


HEADS = ["#FF7A1A", "#FF4FA3", "#8A35FF", "#1E63FF", "#FFC21A", "#12A99B", "#FF2E3E", "#A8E61D"]


def key_wall(S, y=11, z0=-12, z1=16, x0=-12, x1=18, board="#2FB7E8", seed=4, step=(4.4, 8.2)):
    """Rows of other people's keys on hooks, for a soft background. Sways a little."""
    bd = box("Board", x0 - 20, x1 + 20, y + 1.2, y + 2, z0 - 30, z1 + 30, M("BoardM", hexc(board), .6, 0, grain=(5, .2)))
    r = random.Random(seed)
    variants = []
    for i, h in enumerate(HEADS):
        m = M("Hd" + h, hexc(h), .32, .06, coat=.4)
        k = Key([r.randint(0, 5) for _ in XP], name=f"WK{i}")
        k.head.data.materials.clear(); k.head.data.materials.append(m)
        variants.append([(o.data, o.matrix_local.copy(), [(md.type, md.width, md.segments) for md in o.modifiers]) for o in k.parts])
        for o in k.parts:
            bpy.data.objects.remove(o)
    z, row = z0, 0
    while z < z1:
        x = x0 + (row % 2) * step[0] / 2
        while x < x1:
            R_ = B.empty("WKr", (x, y, z + 3.6))
            for me, mx, _ in r.choice(variants):
                o = B.link(bpy.data.objects.new("wk", me)); o.parent = R_; o.matrix_local = Matrix.Translation((3.62, 0, .2)) @ mx
            a0, ph, sp = r.uniform(-.06, .06), r.uniform(0, 6), r.uniform(1.2, 2.0)
            B.track(R_, "rotation_euler", lambda t, a0=a0, ph=ph, sp=sp: (0, pi / 2 + a0 + .07 * sin(sp * t + ph), 0), S, step=3)
            hk = B.prim("cylinder", "Hook", mats()["steel"], (x, y + .3, z + 4.0), radius=.12, depth=2.2, vertices=20); hk.rotation_euler = (pi / 2, 0, 0)
            x += step[0]
        z += step[1]; row += 1
    return bd


def sky(top="#4DB8FF", low="#E9F8FF", strength=1.0):
    B.world(hexc(low), strength, hexc(top))


def daylight(direction=(.55, .35, -.75), k=3.2):
    """Sun from the upper left behind the camera."""
    return B.sun("Sun", direction, k, 2.5, (1, .95, .86))


def paper(S, n, x, y, z, w, d, th, mat=None):
    """n sheets with slightly lifted corners."""
    obs = []
    for i in range(n):
        m = M(f"Paper{i % 2}", hexc("#FFFFFF" if i % 2 == 0 else "#DDE9FF"), .75, 0)
        o = slab(f"Pap{i}", w, d, 0, th * .86, m, .02, th * .2)
        o.location = (x + .03 * ((i * 7) % 3 - 1), y, z + i * th)
        obs.append(o)
    return obs


def slicer(S, fn, color=MINT, k=7, x0=-6, x1=12, z0=-9, z1=11, sheet=True):
    """Removes everything nearer than y = fn(t). Returns cutter(material) -> a moving box whose cut faces take that material."""
    def cutter(mat):
        c = box("Slicer", -60, 60, -80, 0, -80, 80, mat)
        B.track(c, "location", lambda t: (0, fn(t), 0), S)
        return c
    if sheet:
        sh = box("Sheet", x0, x1, -.012, .012, z0, z1, glow("SheetG", color, k))
        sh.visible_shadow = False
        B.track(sh, "location", lambda t: (0, fn(t) - .03, 0), S)
    return cutter
