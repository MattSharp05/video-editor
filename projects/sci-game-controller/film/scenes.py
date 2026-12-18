"""How a game controller feels your thumb and shakes back: 22 shots, cut on the voice (shots.json from cuts.json).
Units, axes and colours: kit.py (1 unit = 1 cm). Parts: controller.py; hands: hands.py; room, TV and game: world.py.
Colour language all film: PINK = the thumb's message (and the player's car), ORANGE = the game's message back (and the blocks it crashes into)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *   # noqa: F401,F403,E402
from world import B, N, M, math_, cam, orbit, Vector, shared_value   # noqa: E402
import hands   # noqa: E402

HANDS = os.environ.get("NOHANDS") is None
TILT = (.35, 0, 0)                     # the controller held in front of you, top turned up towards your eyes
HIT1, HIT2 = 1.98, 31.73              # the two crashes, seconds into the film (the word "crash")


def shot(name, samples=24):
    def deco(fn):
        def run(S):
            State.cut = State.wash = None
            S.T0 = rowstart(name)
            S.after_engine = [lambda s, e: setattr(s.cycles, "transparent_max_bounces", 64)]
            fn(S)
        B.SHOTS[name] = (run, "cycles", samples)
        return fn
    return deco


_ROWS = {}


def rowstart(name):
    if not _ROWS:
        import json
        here = os.path.dirname(os.path.abspath(__file__))
        for r in json.load(open(os.path.join(here, "shots.json")))["shots"]:
            _ROWS[r["id"]] = r["start"] / 30
    return _ROWS.get(name, 0)


def rumble(T, t0, t1, amp=.22, f=11.0, seed=0, fade=.35):
    """Offset of a shaking body at film time T: starts at t0, dies away by t1. Several frequencies, so it never looks like a spring."""
    if T < t0 or T > t1 + fade:
        return Vector((0, 0, 0))
    e = B.out(T, t0, t0 + .06, 2) * (1 - B.smooth(T, t1 - fade, t1 + fade * .5))
    p = seed * 1.7
    return Vector((sin(2 * pi * f * T + p) * .8 + sin(2 * pi * f * 1.37 * T + 2 + p) * .35,
                   sin(2 * pi * f * .83 * T + 1 + p) * .45,
                   sin(2 * pi * f * 1.19 * T + 4 + p) * .55)) * amp * e


THUMB_UP = -1.1      # lifts the IK targets so the thumb pad, not the bone tip, meets the cap (measured)


def held(S, move=None, clear=None, inside=False, spinL=None, spinR=None, stick=None, rot=None, hands_on=HANDS, thumb_follow=True):
    """The controller in two hands. move(t) -> offset. The left thumb tip follows a point on the stick's cap by IK (it tips with
    the stick), the right thumb rests on the face buttons; THUMB_UP lifts the tip target so the pad, not the bone, meets the cap
    (measured by contact.py)."""
    P = Pad(S, clear=clear, inside=inside, spinL=spinL, spinR=spinR, stick=stick, move=move, rot=rot or (lambda t: TILT))
    H = {}
    if hands_on:
        piv = Vector((STICK_L[0], STICK_L[1], PIV))
        tip = Vector((.15, -.25, CAP - PIV + THUMB_UP))

        def thumbL(t):
            q = tilt_q(*stick(t))[0] if (stick and thumb_follow) else tilt_q(0, 0)[0]
            return tuple(piv + q @ tip)
        H = hands.both(S, P, thumbL=thumbL, thumbR=lambda t: (FACE[0] - .1, FACE[1] - .3, 1.85 + THUMB_UP))
    return P, H


def room_set(S, crash=None, car_u=None, lamp=1.0, game_k=1.0):
    """Room, TV, the game. crash: seconds into the shot when the car hits the wall; car_u(t) -> 0..1 along the road."""
    room(lamp)
    tv()
    game_world(game_k)
    car = toy_car()
    if car_u:
        drive(S, car, lambda t: car_path(car_u(t)))
    else:
        p, h = car_path(1.0)
        car.location, car.rotation_euler = tuple(p), (0, 0, h)
    block_wall(S, crash)
    return car


def car_to_wall(hit, u0=.55, speed=.24, back=.05):
    """u along the road: reaches the wall (1.0) at `hit`, then bounces back a little and stops."""
    def u(t):
        if t <= hit:
            return max(0, 1 - (hit - t) * speed)
        return 1 - back * B.out(t, hit, hit + .35, 2)
    return u


def room_light(k=1.0):
    light((0, 70, 0), 120, key=.9 * k, fill=1.0 * k, rim=.8 * k, az=-30)
    B.area("Bounce", (0, -60, -40), (0, 0, 0), 26000 * k, 80, (1, .9, .8)).visible_camera = False


def pad_world(P, p):
    """A point in the held controller's space -> world, using TILT (the root's offset ignored)."""
    from mathutils import Euler
    return Euler(TILT).to_matrix() @ Vector(p)


def over_shoulder(S, k0=0.0, k1=0.0, aim=None, lens=40, fstop=None, focus=None, win=0.0):
    """The player's view: from behind and above the hands, the TV beyond. k moves the camera in (0 far .. 1 close)."""
    def f(t):
        k = B.lerp(k0, k1, B.smooth(t, 0, S.dur))
        loc = Vector((3, -40, 24)).lerp(Vector((1.5, -22, 14)), k)
        tg = Vector((0, 60, 9)).lerp(Vector((0, 20, 2)), k) if aim is None else Vector(aim(t))
        return loc, tg
    return cam(S, f, lens, fstop, focus, win=win)


# ---------- 1: the hook ----------
@shot("s01")
def s01(S):
    """Two hands hold the yellow controller in front of the TV; the pink car hits the orange blocks and the controller shakes."""
    hit = S.cue("crash")
    room_set(S, hit, car_to_wall(hit))
    held(S, move=lambda t: tuple(rumble(S.T0 + t, HIT1, HIT1 + 1.9, .45)))
    room_light()
    over_shoulder(S, .22, .42, fstop=5.6, focus=lambda t: (0, 120 if t < hit + .2 else 0, 10 if t < hit + .2 else 0))


@shot("s02")
def s02(S):
    """Close on the controller as its shaking dies away; the blocks lie still on the TV behind."""
    room_set(S, -5, None)
    held(S, move=lambda t: tuple(rumble(S.T0 + t, HIT1, HIT1 + 1.9, .45)))
    room_light()
    c = Vector((0, -1.5, 1))
    cam(S, lambda t: (orbit(c, 30 - 6 * B.smooth(t, 0, S.dur), -14 + 6 * t, 30), c + Vector((0, 8, 2))), 45, 4.0, focus=lambda t: c)


# ---------- 2: the thumb ----------
@shot("s03")
def s03(S):
    """The thumb tips the stick; a pink glow wakes under it and the shell turns see-through as the camera sinks in."""
    t0, msg = S.cue("starts") - .15, S.cue("message")
    g, sock = shared_value("Clear", 0)
    B.track(sock, "default_value", lambda t: B.smooth(t, msg + .2, S.dur + .1), S)
    stick = lambda t: (0, .85 * B.smooth(t, t0, t0 + .35))
    room_set(S, -5, None, game_k=.8)
    P, H = held(S, clear=g, inside=True, stick=stick)
    l = B.point("StickGlow", (STICK_L[0], STICK_L[1], -.2), 0, .6, PINK); l.parent = P.root
    B.track(l.data, "energy", lambda t: 3.0 * B.smooth(t, msg - .1, msg + .3), S)
    room_light()
    c0 = pad_world(P, (STICK_L[0], STICK_L[1], 1.6))
    c1 = pad_world(P, (STICK_L[0], STICK_L[1], 1.0))
    cam(S, lambda t: (orbit(c0.lerp(c1, B.smooth(t, 1.0, S.dur + .3)), 17 - 4 * B.smooth(t, 0, S.dur + .3), -24 + 8 * t, 46 - 10 * B.smooth(t, 1.0, S.dur + .3)),
                      c0.lerp(c1, B.smooth(t, 1.0, S.dur + .3))), 50, 4.5)


# ---------- 3: the two arms ----------
def module_set(S, push, lift=None, light_r=7, cover=False, cut=False, sensors=True):
    studio(INNER)
    main_board()
    st = Stick(S, STICK_L, push, cover=cover, cut=cut, lift=lift, sensors=sensors)
    light((STICK_L[0], STICK_L[1], 1), light_r)
    return st


def glow_arm(S, st, which, on):
    """Light the arm being talked about: a soft point light of its colour inside the frame."""
    col = LIME if which == "A" else CYAN
    l = B.point("ArmGlow" + which, (STICK_L[0] + (.0 if which == "A" else -.9), STICK_L[1] + (-.9 if which == "A" else 0), .7), 0, .3, col)
    B.track(l.data, "energy", lambda t: 7 * on(t), S)


@shot("s04", 28)
def s04(S):
    """SHOWPIECE: under the stick. The cap lifts away; one push turns both arms, lime and cyan."""
    turns = S.cue("turns")
    push = lambda t: (.75 * B.smooth(t, turns - .2, turns + .35), .75 * B.smooth(t, turns - .2, turns + .35))
    module_set(S, push, lift=lambda t: 2.6 * B.smooth(t, 0, .9), sensors=False)
    c = Vector((STICK_L[0], STICK_L[1], .45))
    cz = lambda t: c + Vector((0, 0, 1.4 * (1 - B.smooth(t, .3, 1.4))))
    cam(S, lambda t: (orbit(cz(t), 10.5 - 2.5 * B.smooth(t, .3, S.dur), -32 + 14 * t, 40 - 4 * t), cz(t)), 50, 5.6)


@shot("s05", 28)
def s05(S):
    """Left and right: the lime arm swings with the shaft."""
    a, b = S.cue("left"), S.cue("right")
    x = lambda t: -.9 * B.smooth(t, a - .25, a + .15) + 1.8 * B.smooth(t, b - .3, b + .15) - .9 * B.smooth(t, S.dur - .2, S.dur + .4)
    st = module_set(S, lambda t: (x(t), 0), lift=lambda t: 2.6, sensors=False)
    glow_arm(S, st, "A", lambda t: 1)
    c = Vector((STICK_L[0], STICK_L[1], .25))
    cam(S, lambda t: (orbit(c, 6.4, -8 + 4 * t, 40), c), 50, 5.6)


@shot("s06", 28)
def s06(S):
    """Up and down: the cyan arm rocks with the shaft."""
    a, b = S.cue("up"), S.cue("down")
    y = lambda t: .9 * B.smooth(t, a - .25, a + .12) - 1.8 * B.smooth(t, b - .25, b + .12) + .9 * B.smooth(t, S.dur - .15, S.dur + .5)
    st = module_set(S, lambda t: (0, y(t)), lift=lambda t: 2.6, sensors=False)
    glow_arm(S, st, "B", lambda t: 1)
    c = Vector((STICK_L[0], STICK_L[1], .25))
    cam(S, lambda t: (orbit(c, 6.4, 62 + 6 * t, 40), c), 50, 5.6)


# ---------- 4: the sliding finger ----------
@shot("s07", 28)
def s07(S):
    """The sensor beside the stick: a gold finger, turned by the lime arm, sweeps along a dark curved strip."""
    sl = S.cue("slides")
    x = lambda t: .95 * sin(2 * pi * max(0, t - sl + .3) / 2.2) * B.smooth(t, sl - .3, sl + .3)
    module_set(S, lambda t: (x(t), 0), lift=lambda t: 2.6)
    c0 = Vector((STICK_L[0], STICK_L[1] - .7, .45))
    c1 = Vector((STICK_L[0], STICK_L[1] - .96, .55))
    k = lambda t: B.smooth(t, .3, S.dur)
    cam(S, lambda t: (orbit(c0.lerp(c1, k(t)), B.lerp(6.6, 3.0, k(t)), -14 + 10 * k(t), B.lerp(22, 8, k(t))), c0.lerp(c1, k(t))), 50, 5.6, win=.06)


@shot("s08", 28)
def s08(S):
    """Macro along the strip: it glows pink, faint at one end and bright at the other; electricity runs in at the bright end."""
    module_set(S, lambda t: (0, 0), lift=lambda t: 2.6, light_r=4)
    y = STICK_L[1] - .96
    a = lambda t: B.lerp(-.40, .45, B.smooth(t, 0, S.dur))
    c = lambda t: Vector((STICK_L[0] + sin(a(t)) * .64, y, PIV + cos(a(t)) * .64))
    cam(S, lambda t: (c(t) + Vector((.35, -2.3, .55)), c(t)), 60, 4.0)


@shot("s09", 28)
def s09(S):
    """The finger slides to the bright end and lights up, then back to the faint end and dims; its wire follows."""
    lot, little = S.cue("lot"), S.cue("little")
    x = lambda t: 1.0 * B.smooth(t, lot - .55, lot + .05) - 2.0 * B.smooth(t, little - .45, little + .05)
    module_set(S, lambda t: (x(t), 0), lift=lambda t: 2.6, light_r=5)
    c = Vector((STICK_L[0], STICK_L[1] - .96, .42))
    cam(S, lambda t: (c + Vector((.25 - .3 * t / S.dur, -4.0, .7)), c), 55, 5.0)


# ---------- 5: the chip and the number ----------
@shot("s10", 32)
def s10(S):
    """SHOWPIECE: pink light races over the violet board into the chip; a pink number climbs 128 -> 255 and leaves as rings from the radio."""
    chip, num, game = S.cue("chip"), S.cue("number"), S.cue("game")
    studio(INNER)
    main_board()
    st = Stick(S, STICK_L, lambda t: (0, .9), cover=False)
    st2 = Stick(S, STICK_R, None, cover=False, cap=False)
    pts = [(STICK_L[0], STICK_L[1] - 1.75, BZ + .03)] + [(x, y, BZ + .03) for x, y in LANE_L[1:]] + [(-.5, .75, BZ + .03)]
    m, head = pulse_mat("LaneM", PINK, 16, .45, .0, (.95, .62, .20), .25)
    tube("Lane", dense(rounded(pts, .3, 6), .05), .055, m, 10)
    B.track(head, "default_value", lambda t: B.lerp(-.05, 1.6, B.smooth(t, .15, chip + .1)), S)
    cm = glow("ChipGlow", PINK, 0)
    o = slab("ChipLit", 1.0, 1.0, BZ + .17, BZ + .175, cm, .05, .002, (0, .75, 0))
    B.track(next(n for n in cm.node_tree.nodes if n.type == "EMISSION").inputs["Strength"], "default_value",
            lambda t: 6 * B.smooth(t, chip - .05, chip + .2) * (1 - .6 * B.smooth(t, game, game + .4)), S)
    vals = [128, 117, 104, 92, 80, 69, 58, 47, 37, 30]     # counts down: the finger has just slid to 'a little'
    t1 = num + .45
    on = lambda t: B.out(t, chip + .5, chip + .8, 2) * (1 - B.smooth(t, game + .1, game + .45))
    cn = counter(S, vals, (0, .75, BZ + .7), .7, chip + .6, t1, rot=(pi / 2 - .5, 0, 0), k=3.2, on=on)
    B.track(cn, "location", lambda t: (0, .75 + 1.6 * B.smooth(t, game - .1, game + .45), BZ + 1.3 + .4 * B.smooth(t, chip + .5, chip + .9) + 1.2 * B.smooth(t, game - .1, game + .45)), S)
    rings(S, (0, 2.45, BZ + .35), game - .15, PINK, n=3, every=.22, grow=3.2, life=.9, axis=(0, 0, 1), k=7, thick=.05)
    light((0, .9, 0), 10)
    c = lambda t: Vector((-2.0, 0.4, BZ)).lerp(Vector((0, 1.0, BZ + .5)), B.smooth(t, 0, chip + .4))
    cam(S, lambda t: (orbit(c(t), 8.6 - 1.4 * B.smooth(t, 0, S.dur), -10 + 4 * t, 46 + 3 * t), c(t)), 50, 5.0, win=.05)


# ---------- 6: the message reaches the game ----------
@shot("s11")
def s11(S):
    """The pink message flies from the controller to the TV; the pink car steers round the bend. One way only."""
    t0 = .2
    room_set(S, None, lambda t: .05 + .45 * B.smooth(t, 1.0, S.dur + .4), game_k=1.0)
    P, H = held(S, stick=lambda t: (.0, .9))
    a = pad_world(P, (0, 2.6, .4))
    b = TV + Vector((-14, -2, -10))
    for i in range(3):
        d = i * .32
        spark(S, f"P{i}", lambda t, d=d: tuple(fly(a, b, B.smooth(t, t0 + d, t0 + d + 1.15), 30)), PINK, 2.4, 1500, 30,
              on=lambda t, d=d: B.out(t, t0 + d, t0 + d + .1) * (1 - B.smooth(t, t0 + d + 1.05, t0 + d + 1.2)), tail=10, gap=.03)
    room_light()
    k = lambda t: B.smooth(t, .5, S.dur)
    cam(S, lambda t: (Vector((3, -40, 24)).lerp(Vector((0, 15, 28)), k(t)), Vector((0, 60, 9)).lerp(TV, k(t))), 40, 8, focus=lambda t: Vector((0, 60, 10)).lerp(TV, k(t)))


@shot("s12")
def s12(S):
    """Inside the game: the pink car rounds the bend and smashes into the orange blocks."""
    hit = S.cue("crash") + .1
    room_set(S, hit, car_to_wall(hit, .45, .30), game_k=1.0)
    room_light(.6)
    w = G0 + WALL
    c = lambda t: gw(Vector((w.x - 6, w.y - 16, w.z + 2)).lerp(Vector((w.x, w.y - 4, w.z + 3)), B.smooth(t, 0, S.dur)))
    cam(S, lambda t: (gw(Vector((w.x - 22 + 6 * t, w.y - 56 + 8 * t, w.z + 26 - 3 * t))), c(t)), 36, 6, focus=lambda t: gw(w + Vector((0, -8, 3))))


@shot("s13")
def s13(S):
    """Two orange lights leave the TV and fly back into the controller's handles."""
    t0 = S.cue("sends") - .25
    room_set(S, HIT2 - S.T0, None)
    P, H = held(S)
    for i, s in enumerate((-1, 1)):
        a = TV + Vector((s * 6, -3, 0))
        b = pad_world(P, (s * 5.6, -1.5, .2))
        spark(S, f"O{i}", lambda t, a=a, b=b, i=i: tuple(fly(a, b, B.smooth(t, t0 + .1 * i, t0 + 1.2 + .1 * i), 5)), ORANGE, 1.3, 700, 30,
              on=lambda t, i=i: B.out(t, t0 + .1 * i, t0 + .1 * i + .1) * (1 - B.smooth(t, t0 + 1.15 + .1 * i, t0 + 1.3 + .1 * i)), tail=10, gap=.03)
    room_light()
    over_shoulder(S, -.15, .25, fstop=8, focus=lambda t: Vector((0, 120, 10)).lerp(Vector((0, 0, 0)), B.smooth(t, t0 + .4, t0 + 1.2)))


# ---------- 7: the motor and its lopsided weight ----------
def handle_set(S, spinL=None, spinR=None, move=None, k=1.0, inside=True):
    studio(WARM)
    P = Pad(S, inside=inside, spinL=spinL, spinR=spinR, move=move, rot=lambda t: TILT, top=False)     # top shell lifted away: the motors in the yellow handle tray
    for o in light((0, -1, 0), 26, key=k):
        o.visible_glossy = o.name == "Fill"
    return P


@shot("s14")
def s14(S):
    """Inside the see-through right handle: the orange light runs up the wires and the motor wakes."""
    msg, motor = S.cue("message"), S.cue("motor")
    P = handle_set(S, spinR=runup(4.0, motor - .2, None, .9), spinL=runup(2.2, motor - .2, None, .9))
    a = pad_world(P, (MOTOR["R"][0] - .2, MOTOR["R"][1] + 1.8, 2.5)) + Vector((0, 0, 8))      # straight down onto the motor, not across the buttons
    b = pad_world(P, (MOTOR["R"][0] - .2, MOTOR["R"][1] + 1.8, MOTOR["R"][2] + .4))
    spark(S, "OR", lambda t: tuple(fly(a, b, B.smooth(t, -.4, msg + .45), 2)), ORANGE, .22, 8, 30,
          on=lambda t: 1 - B.smooth(t, msg + .4, msg + .55), tail=8, gap=.02)
    l = B.point("MotorL", tuple(b), 0, .4, ORANGE)
    B.track(l.data, "energy", lambda t: 4 * B.smooth(t, msg + .35, msg + .5) * (1 - .5 * B.smooth(t, msg + .5, motor + .5)), S)
    c = pad_world(P, (MOTOR["R"][0] - .2, MOTOR["R"][1] + 1.0, MOTOR["R"][2]))
    k = lambda t: B.smooth(t, .1, msg + .6)
    cam(S, lambda t: (orbit(c.lerp(pad_world(P, (2.5, 0, 0)), 1 - k(t)), 24 - 17.5 * k(t), 20 - 4 * t, 58 - 4 * t), c.lerp(pad_world(P, (2.5, 0, 0)), 1 - k(t))), 50, 5.6)     # where we are first: the open controller, then into the right handle


@shot("s15", 28)
def s15(S):
    """SHOWPIECE: the copper half-moon weight, spinning on the motor's shaft."""
    studio(WARM)
    m = Motor(S, (0, 0, 0), runup(2.6, -1.5), True)
    light((0, -1.2, 0), 8)
    c = Vector((0, -.9, 0))
    cam(S, lambda t: (orbit(c, 6.4 - .8 * B.smooth(t, 0, S.dur), 34 - 6 * t, 20), c), 50, 5.6)


def heavy_dir(turns):
    a = 2 * pi * turns
    return Vector((sin(a), 0, -cos(a)))


@shot("s16", 28)
def s16(S):
    """End on: each time the heavy side swings round it drags the handle with it (an arrow shows the pull); the handle traces a small circle."""
    sp = lambda t: .42 * t + .10
    studio(WARM)
    R = B.empty("Handle")
    B.track(R, "location", lambda t: tuple(heavy_dir(sp(t)) * .5), S)
    P = Pad(S, inside=True, spinR=sp, rot=lambda t: (.0, 0, 0), top=False)
    P.root.parent = R
    am = glow("PullM", ORANGE, 1.4)
    A = B.empty("Arrow"); A.parent = R
    A.location = Vector(MOTOR["R"]) + Vector((0, -1.6, 3.4))      # the pull arrow floats above the tray rim, pointing where the heavy side is
    B.track(A, "rotation_euler", lambda t: (0, -2 * pi * sp(t), 0), S)
    shaft = tube("ArrowS", [(0, 0, -.25), (0, 0, -1.6)], .24, am, 12); shaft.parent = A
    tip = B.prim("cone", "ArrowT", am, (0, 0, -2.05), radius1=.6, radius2=0, depth=.9, vertices=24); tip.rotation_euler = (pi, 0, 0); tip.parent = A
    B.track(A, "scale", lambda t: (max(.001, B.smooth(t, -.2, .25)),) * 3, S)
    for o in light((MOTOR["R"][0], MOTOR["R"][1], 0), 14):
        o.visible_glossy = o.name == "Fill"
    c = Vector(MOTOR["R"]) + Vector((0, -.6, 2.3))        # between the motor's end and the arrow above it, the arrow's whole sweep in frame
    cam(S, lambda t: (c + Vector((-.3, -14.5, 4.6)), c), 45, 8)


@shot("s17")
def s17(S):
    """The weights speed up; the whole controller blurs into a shake in your hands."""
    feel = S.cue("feel")
    sp = runup(16, -.5, None, 1.0)
    g, sock = shared_value("Clear", 1)
    room_set(S, -50, None, game_k=.8)
    P, H = held(S, clear=g, inside=True, spinL=lambda t: .8 * sp(t), spinR=sp, move=lambda t: tuple(rumble(t, .1, 9, .30 * B.smooth(t, .1, 1.2) + .001, 12, 3)))
    room_light()
    c = Vector((0, -2.5, 0))
    cam(S, lambda t: (orbit(c, 36 + 6 * B.smooth(t, 0, S.dur), -10 + 4 * t, 38), c + Vector((0, 4, 1))), 45, 5.0, focus=lambda t: c)


@shot("s18", 28)
def s18(S):
    """The big weight in the left handle: slow, deep swings, and the handle rumbles with it."""
    sp = lambda t: 2.3 * t + .3
    P = handle_set(S, spinL=sp, spinR=lambda t: 0, move=lambda t: tuple(heavy_dir(sp(t)) * .30))
    c = pad_world(P, Vector(MOTOR["L"]) + Vector((.2, .4, 0)))
    cam(S, lambda t: (orbit(c, 7.2, -18 + 3 * t, 42), c), 50, 5.6)


@shot("s19", 28)
def s19(S):
    """The small weight in the right handle whirls: quick, light buzzing."""
    sp = lambda t: 9.5 * t
    P = handle_set(S, spinL=lambda t: 0, spinR=sp, move=lambda t: tuple(heavy_dir(sp(t)) * .07))
    c = pad_world(P, Vector(MOTOR["R"]) + Vector((-.2, .4, 0)))
    cam(S, lambda t: (orbit(c, 7.2, 18 - 3 * t, 42), c), 50, 5.6)


# ---------- 8: other parts ----------
@shot("s20", 28)
def s20(S):
    """The spinning motor slides out of the handle; a flat buzzer whose bar slides back and forth takes its place."""
    out_t, in_t = .5, S.cue("parts") - .1
    studio(WARM)
    P = Pad(S, inside=False, rot=lambda t: TILT, top=False)
    main_board(P.root)
    mpos = pad_world(None, MOTOR["R"])
    m = Motor(S, (0, 0, 0), runup(5, -1, out_t - .3, .4, .3), False, None, .20, .16)
    B.track(m.root, "location", lambda t: tuple(mpos + Vector((7 * B.smooth(t, out_t, out_t + 1.3), 0, 3 * B.smooth(t, out_t, out_t + 1.3)))), S)
    lra = linear_buzzer(S, lambda t: B.smooth(t, in_t + .4, in_t + .6) * sin(2 * pi * 3.2 * (t - in_t)))
    B.track(lra, "location", lambda t: tuple(mpos + Vector((-7 * (1 - B.smooth(t, in_t - 1.0, in_t + .3)), 0, 2.4 * (1 - B.smooth(t, in_t - 1.0, in_t + .3))))), S)
    light((mpos.x, mpos.y, 0), 16)
    c = mpos + Vector((.8, 0, .8))
    cam(S, lambda t: (orbit(c, 12 - 2 * B.smooth(t, 0, S.dur), 34 - 3 * t, 34), c), 50, 5.6)


def linear_buzzer(S, x):
    """A flat round case with its front cut away: inside, an orange bar on springs slides back and forth (x(t) -1..1)."""
    R = B.empty("Buzzer")
    R.rotation_euler = TILT
    steel = M("BuzzCan", (.78, .80, .86), .22, metal=1.0)
    floor = slab("BuzzFloor", 3.2, 1.5, -.30, -.22, steel, .45, .03); floor.parent = R          # an open flat tray: you see the bar inside
    for sy in (-1, 1):
        w = slab("BuzzWall", 3.2, .08, -.30, .18, steel, .04, .02, (0, sy * .71, 0)); w.parent = R
    for sx in (-1, 1):
        w = slab("BuzzEnd", .08, 1.5, -.30, .18, steel, .04, .02, (sx * 1.56, 0, 0)); w.parent = R
    bar = B.empty("Bar"); bar.parent = R
    B.track(bar, "location", lambda t: (.45 * x(t), 0, 0), S)
    o = slab("BarM", 1.0, .9, -.20, .16, M("WeightM", COPPER, .24, metal=1.0), .14, .04); o.parent = bar
    sm = M("SpringM", (.85, .85, .9), .18, metal=1.0)
    for s in (-1, 1):
        sp = B.empty("SpringE"); sp.parent = R
        B.track(sp, "scale", lambda t, s=s: (max(.2, (1.02 - s * .45 * x(t)) / 1.02), 1, 1), S)
        sp.location = (s * 1.52, 0, -.02)
        c = coil("Spring", .13, 0, s * 1.02, 7, .03, sm); c.rotation_euler = (0, -pi / 2, 0); c.parent = sp
    return R


# ---------- 9: the payoff ----------
@shot("s21")
def s21(S):
    """Your push goes in: pink lights run from the thumb through the see-through controller and out to the TV as numbers."""
    push = S.cue("push")
    g, sock = shared_value("Clear", 1)
    room_set(S, None, lambda t: .45 + .2 * t / S.dur, game_k=.9)
    stick = lambda t: (0, .85 * B.smooth(t, push - .1, push + .25))
    P, H = held(S, clear=g, inside=True, stick=stick)
    a = pad_world(P, (STICK_L[0], STICK_L[1], 1.0))
    b = pad_world(P, (0, 2.6, .4))
    cc = TV + Vector((-12, -2, -8))
    for i in range(3):
        d = .25 + i * .3
        path = lambda t, d=d: tuple(fly(b, cc, B.smooth(t, d, d + 1.1), 30))
        spark(S, f"P{i}", path, PINK, 1.0, 400, 30, on=lambda t, d=d: B.out(t, d, d + .1) * (1 - B.smooth(t, d + 1.0, d + 1.15)), tail=8, gap=.015)
    room_light()
    over_shoulder(S, .45, .15, fstop=8, focus=lambda t: (0, 0, 0))


@shot("s22", 28)
def s22(S):
    """Orange comes back: the car crashes, the weights spin, the controller shakes in the hands; then everything settles and the shell turns solid."""
    hit = S.cue("message") - .25
    back = S.cue("back")
    g, sock = shared_value("Clear", 1)
    B.track(sock, "default_value", lambda t: 1 - B.smooth(t, S.dur - 1.7, S.dur - .9), S)   # solid for the last .9 s
    room_set(S, hit, car_to_wall(hit, .70, .26))
    end = S.cue("shake") + .45
    sp = runup(14, back - .4, end, .4, .5)
    P, H = held(S, clear=g, inside=True, spinL=lambda t: .8 * sp(t), spinR=sp,
                move=lambda t: tuple(rumble(t, back - .2, end, .26, 11, 5)))
    for i, s in enumerate((-1, 1)):
        a = TV + Vector((s * 6, -3, 0))
        bb = pad_world(P, (s * 5.78, -1.15, 1.6))                     # over the motor, above the shell, clear of the hands
        spark(S, f"O{i}", lambda t, a=a, bb=bb, i=i: tuple(fly(a, bb, B.smooth(t, hit + .15 + .08 * i, back - .15 + .08 * i), 5)), ORANGE, .85, 200, 30,
              on=lambda t, i=i: B.out(t, hit + .15 + .08 * i, hit + .25 + .08 * i) * (1 - B.smooth(t, back - .32 + .08 * i, back - .14 + .08 * i)), tail=14, gap=.012)
    room_light()
    over_shoulder(S, .05, -.12, fstop=8, focus=lambda t: Vector((0, 120, 10)).lerp(Vector((0, 0, 0)), B.smooth(t, hit + .3, back)))


if __name__ == "__main__":
    B.main(os.path.dirname(os.path.abspath(__file__)))
