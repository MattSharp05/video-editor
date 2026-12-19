"""How a toilet flushes: 24 shots. Units, colours and models: parts.py (1 unit = 1 cm).

    Blender -b --factory-startup -P scenes.py -- --shot s05 [--frames all] [--scale 100] [--resume]

Every motion is a function of seconds into the shot, cued by spoken words (S.cue), so a new take only changes shots.json.
The flush itself runs on one clock, Flush (parts.py), in "event seconds" e: each shot maps its own seconds to e, so a shot
shows the stage its line names, in the real order. The refill is shown sped up.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *   # noqa: F401,F403,E402

HERE = os.path.dirname(os.path.abspath(__file__))
REST = -1.0                                   # an event time before the flush: everything at rest
BOWL_C = (0, -9.0, W_LEVEL)                   # middle of the bowl's water at rest


def const(v):
    return lambda t: v


def build(S, et=const(REST), eb=None, cut=None, axis="X", tank_front=None, rim=True, outflow=False, refill=False,
          liner=None, swirl=None, seat_on=None, tank_parts=True):
    """The whole bathroom and toilet. et: shot seconds -> event time for the tank side; eb: for the bowl side (default et).
    cut: None, a number, or fn(t) (cut-away plane, axis X or Y). tank_front: cut the tank's front off at this y (tank shots)."""
    eb = eb or et
    if seat_on is None:          # a still cut leaves the raised seat as a grey slab over the section: leave it out
        seat_on = cut is None or callable(cut)
    State.axis = axis
    if cut is not None:
        g, sock = shared_value("Cut", cut if not callable(cut) else cut(0))
        State.cut = g
        if callable(cut):
            B.track(sock, "default_value", cut, S)
    bathroom()
    toilet_body()
    tank_body()
    if seat_on:
        seat()
    tp = None
    if tank_parts:
        tp = TankParts(S, lambda t: FL.handle(et(t)), lambda t: FL.flap(et(t)), lambda t: FL.tank(et(t)), clip_parts=(axis == "X" and cut is not None))
    tank_water(S, lambda t: FL.tank(et(t)), y0=tank_front)
    if swirl:
        bowl_water(S, lambda t: FL.bowl(eb(t)), swirl_water_mat(S, swirl))
    else:
        bowl_water(S, lambda t: FL.bowl(eb(t)))
    trap_water(S, eb)
    if rim:
        rim_streams(S, et)
    if outflow:
        tank_outflow(S, et)
    if refill and tp:
        refill_flow(S, et, tp)
    if liner is not None:
        trap_liner(S, liner)
    return tp


def spin_of(eb, k=1.0):
    """Swirl on the bowl's water: (phase, strength) while the bowl drains."""
    return lambda t: (-9.0 * t, k * .9 * (ss(eb(t), FL.E_RISE[0], FL.E_RISE[1]) * (1 - ss(eb(t), FL.E_AIR[0] - .7, FL.E_AIR[0]))))      # gone before the bowl is down to its last puddle


def section_lights(target, r, key=1.0):
    k, f, m = lights(target, r, key=key, fill=1.3, rim=.8)
    return k, f, m


def ease_cam(a, b, t0, t1):
    """Camera key (pos, target, lens) eased from a to b."""
    return lambda t: tuple(B.lerp(x, y, B.smooth(t, t0, t1)) for x, y in zip(a, b))


def camfn(path):
    def f(t):
        p, q, l = path(t)
        return (p, q, l)
    return f


# ====================================================================================================================
# 1  A cup of water won't flush a toilet. But dump a bucket in fast, and the toilet flushes!
# ====================================================================================================================
LAND = Vector((1.5, -12.0, W_LEVEL))          # where the cup's and bucket's water lands


@shot("s01", 24)
def s01(S):
    """Hook: high over the open bowl, a coral cup already pouring a thin stream. Ripples; the level stays put."""
    build(S)
    c = cup()
    lip = Vector((-9.0, -25.0, 56.0))
    c.location = lip
    B.track(c, "rotation_euler", lambda t: (0, math.radians(100 + 8 * B.smooth(t, 0, 2.5)), math.radians(-35)), S)
    on = lambda t: 1.0 - B.smooth(t, S.dur - .55, S.dur - .1)
    p0 = lip + Vector((2.2, 1.6, -.4))
    v0, dt = pour_to(p0, LAND)
    st = pour_stream("CupStream", S, p0, v0, lambda t: (B.smooth(t, S.dur - .5, S.dur) * 1.02, 1.02, .6), .42, .30, dt=dt)
    ripples("CupRip", S, (LAND.x, LAND.y, W_LEVEL + .05), on, 4, 7.0)
    splash("CupDrop", S, (LAND.x, LAND.y, W_LEVEL), lambda t: (t, on(t)), 8, 2, .22, 4, 34)
    section_lights((0, -10, 30), 110)
    cam(S, lambda t: (orbit((0, -14, 36), 112 - 8 * t / S.dur, -16, 36), (-1, -14, 37), 40), fstop=5.0)


@shot("s02", 24)
def s02(S):
    """'But dump a bucket in fast': a lime bucket swings in and dumps; the bowl rises, swirls and empties."""
    td = S.cue("dump")
    e0 = lambda t: 0.62 + (t - td - .25) * 1.18             # the bowl side of the flush, started by the bucket
    eb = lambda t: e0(t) if t > td + .25 else REST
    build(S, et=const(REST), eb=eb, rim=False, swirl=spin_of(eb))
    bk = bucket()
    piv = Vector((12.0, -16.0, 66.0))
    tip = lambda t: B.out(t, td - .1, td + .45, 2)
    B.track(bk, "location", lambda t: tuple(piv + Vector((10 * (1 - B.smooth(t, 0, td)), 0, 4 * (1 - B.smooth(t, 0, td))))), S)
    B.track(bk, "rotation_euler", lambda t: (0, math.radians(-20 - 75 * tip(t)), math.radians(-10)), S)
    flow = lambda t: B.smooth(t, td + .15, td + .35) * (1 - B.smooth(t, td + 1.0, td + 1.4))
    from mathutils import Euler
    R = Euler((0, math.radians(-95), math.radians(-10))).to_matrix()
    p0 = min((piv + R @ Vector((14.3 * math.cos(a), 14.3 * math.sin(a), 0)) for a in [k * math.pi / 36 for k in range(72)]), key=lambda v: v.z)
    v0, dt = pour_to(p0, LAND + Vector((-2, 0, 0)))
    pour_stream("BucketStream", S, p0, v0,
                lambda t: (B.smooth(t, td + 1.0, td + 1.4) * 1.02, 1.02 * B.smooth(t, td + .12, td + .3), 1.0), 2.4, 3.6, dt=dt)
    splash("BucketDrop", S, (LAND.x - 2, LAND.y, W_LEVEL + 2), lambda t: (t, flow(t)), 30, 4, .45, 10, 70)
    ripples("BucketRip", S, (LAND.x - 2, LAND.y, W_LEVEL + 1.0), flow, 4, 10.0)
    section_lights((0, -10, 30), 110)
    cam(S, lambda t: (orbit((10, -14, 42), 124 + 10 * t / S.dur, -10 - 6 * t / S.dur, 30), (10, -14, 42), 40), fstop=5.0)      # even move: an ease-out froze the last half second


# ====================================================================================================================
# 2  Behind the bowl, a bent pipe holds water up to a hump.
# ====================================================================================================================
@shot("s03", 24)
def s03(S):
    """Showpiece 'the slice': the cut sweeps through the toilet in place while the camera swings to the side."""
    cutf = lambda t: B.lerp(-30.0, 0.0, B.smooth(t, .1, 1.55))
    build(S, cut=cutf)
    section_lights((0, 0, 35), 170)
    p0, p1 = orbit((0, -2, 38), 205, -42, 14), orbit((0, 2, 32), 175, -84, 8)
    cam(S, lambda t: (B.lerp(p0, p1, B.smooth(t, 0, S.dur + .4)), B.lerp((0, -2, 38), (0, 2, 32), B.smooth(t, 0, S.dur)), 40))


@shot("s04", 24)
def s04(S):
    """Push to the bent pipe in section; it glows orange on 'bent', the water sits level with its hump."""
    tb = S.cue("bent")
    build(S, cut=0.0, liner=lambda t: 2.6 * B.smooth(t, tb - .1, tb + .35) * (1 - .45 * B.smooth(t, S.dur - .9, S.dur)))
    section_lights((0, 6, 24), 90)
    a, b = orbit((0, 4, 24), 130, -88, 6), orbit((0, 7, 25), 78, -92, 3)
    cam(S, lambda t: (B.lerp(a, b, B.smooth(t, 0, S.dur + .3)), B.lerp((0, 3, 24), (0, 7, 25), B.smooth(t, 0, S.dur)), 40))


# ====================================================================================================================
# 3  Push the handle, and a little chain lifts a red flap.
# ====================================================================================================================
@shot("s05", 24)
def s05(S):
    """Outside, close on the chrome handle: it goes down on 'Push'."""
    tp_ = S.cue("push")
    et = lambda t: (t - tp_ - .15)
    build(S, et=et)
    hx, hy, hz = HANDLE
    arrow("PushArrow", [Vector((hx - 6.2, hy - 4.2, hz + 7.5)), Vector((hx - 6.6, hy - 4.2, hz + 2.6))], .45, (1.0, 1.0, 1.0), S,
          lambda t: B.smooth(t, tp_ - .1, tp_ + .1) * (1 - B.smooth(t, tp_ + .7, tp_ + .9)), 4.0)
    section_lights((hx, hy, hz), 50)
    cam(S, lambda t: (B.lerp((hx - 26, hy - 44, hz + 10), (hx - 20, hy - 36, hz + 7), B.smooth(t, 0, S.dur)), (hx - 3, hy, hz - 1), 40), fstop=5.6)


@shot("s06", 24)
def s06(S):
    """Showpiece 'inside the tank': the front wall cut away; the arm rises, the gold chain pulls tight and lifts the red flap."""
    tl = S.cue("lifts")
    et = lambda t: t - tl + .25
    build(S, et=et, cut=19.4, axis="Y", tank_front=19.4, seat_on=False)
    section_lights((-3, 27, 58), 75)
    cam(S, lambda t: (B.lerp((22, -36, 86), (20, -29, 80), B.smooth(t, 0, S.dur)), (-3, 27, 61), 40))      # from the right, so the chain hangs clear of the overflow pipe


# ====================================================================================================================
# 4  The flap floats up, so the tank water rushes into the bowl.
# ====================================================================================================================
@shot("s07", 24)
def s07(S):
    """Macro at the flush valve: the flap floats on up, the water spins down into the hole."""
    et = lambda t: .28 + t * .45
    build(S, et=et, cut=19.4, axis="Y", tank_front=19.4, seat_on=False)
    vortex("Vortex", S, (VALVE[0], VALVE[1], 44.8), et)
    section_lights((0, 27, 47), 40, key=1.1)
    cam(S, lambda t: (B.lerp((15, 24, 53), (13, 25, 52), B.smooth(t, 0, S.dur)), (0, 28.5, 48.0), 32), fstop=4.0)


@shot("s08", 24)
def s08(S):
    """Showpiece 'rim rain' in section: water down the passage, round the rim, out of every hole and down the bowl."""
    et = lambda t: .45 + t * .28          # ends before the water crosses the hump: s09 shows that
    build(S, et=et, cut=0.0, outflow=True, swirl=spin_of(et, .6))
    section_lights((0, -6, 34), 100)
    cam(S, lambda t: (B.lerp(orbit((0, -6, 33), 118, -70, 24), orbit((0, -8, 31), 98, -62, 30), B.smooth(t, 0, S.dur)), (0, -7, 30), 40))


# ====================================================================================================================
# 5  The rush fills the bent pipe, all the way over the hump.
# ====================================================================================================================
@shot("s09", 24)
def s09(S):
    """Section, side on: the bowl rises, the water runs over the hump and fills the far side."""
    th = S.cue("over")
    et = lambda t: .6 + (t / th) * (FL.E_CREST[1] - .55)
    build(S, et=et, cut=0.0, outflow=True, swirl=spin_of(et, .5))
    section_lights((0, 4, 24), 100)
    cam(S, lambda t: (B.lerp(orbit((0, 0, 24), 118, -90, 6), orbit((0, 6, 22), 102, -94, 4), B.smooth(t, 0, S.dur)), B.lerp((0, -1, 24), (0, 6, 22), B.smooth(t, 0, S.dur)), 40))


# ====================================================================================================================
# 6  Then the water falling down the other side pulls the bowl empty.
# ====================================================================================================================
def pull_arrows(S, on):
    P = [Vector(p) for p in trap_pts(.8)]
    up = [p + Vector((-3.2, 0, 0)) for p in P if p.y < 9.5 and p.z > 14][::1]
    dn = [p + Vector((-3.2, 0, 0)) for p in P if p.y > 12.6 and 5 < p.z < 27]
    arrow("ArrowDown", dn, .38, (1.0, .95, .80), S, on, 3.0)
    arrow("ArrowUp", up, .38, (1.0, .95, .80), S, lambda t: on(t - .25), 3.0)


@shot("s10", 24)
def s10(S):
    """Showpiece 'the pull': the full pipe in section, streaks racing down the far side, white arrows, the bowl dropping."""
    et = lambda t: 1.95 + t * .62
    build(S, et=et, cut=0.0, outflow=True, swirl=spin_of(et))
    pull_arrows(S, lambda t: B.smooth(t, .3, .6))
    section_lights((0, 6, 22), 80)
    cam(S, lambda t: (B.lerp(orbit((0, 9, 20), 82, -96, 10), orbit((0, 5, 22), 96, -86, 6), B.smooth(t, 0, S.dur)), B.lerp((0, 10, 19), (0, 3, 22), B.smooth(t, 0, S.dur)), 40))


@shot("s11", 24)
def s11(S):
    """From above: the bowl's water spins and drops away."""
    et = lambda t: 2.4 + t * .62          # ends while the water still spins; s12 shows the bowl reaching its last puddle
    build(S, et=et, swirl=spin_of(et, 1.2))
    section_lights((0, -10, 25), 90)
    cam(S, lambda t: (orbit((0, -9, 22), 80 - 6 * t, -8, 72), (0, -9.5, 20), 40))


# ====================================================================================================================
# 7  When the bowl gets low, air sneaks in and stops the pulling.
# ====================================================================================================================
INLET = Vector((0, -4.5, 13.0))


@shot("s12", 24)
def s12(S):
    """Section on the bowl's bottom: the level falls to the pipe's mouth."""
    et = lambda t: 3.7 + t * .38
    build(S, et=et, cut=0.0, swirl=spin_of(et))
    section_lights((0, -4, 18), 70)
    cam(S, lambda t: (orbit((0, -4, 18), 78 - 6 * B.smooth(t, 0, S.dur), -86, 8), (0, -3, 18), 40))


@shot("s13", 24)
def s13(S):
    """Close on the pipe's mouth: air bubbles pour in and up over the hump; the water column falls away. 'GURGLE!'"""
    ta = S.cue("air")
    et = lambda t: FL.E_AIR[0] + (t - ta + .15) * .62
    build(S, et=et, cut=0.0)
    path = [Vector((-1.0, p.y, p.z)) for p in trap_pts(.6)]
    bubbles("Air", S, path, lambda t: (et(t) - FL.E_AIR[0]) / (FL.E_AIR[1] - FL.E_AIR[0]) * 1.4 if et(t) > FL.E_AIR[0] else -1, 22, 7, (.5, 1.5))
    section_lights((0, 4, 20), 70)
    cam(S, lambda t: (B.lerp(orbit((0, 0, 17), 62, -92, 6), orbit((0, 4, 20), 74, -90, 6), B.smooth(t, 0, S.dur)), B.lerp((0, -1, 16), (0, 5, 20), B.smooth(t, 0, S.dur)), 40))


# ====================================================================================================================
# 8  As the tank empties, the flap closes and a yellow float sinks.
# ====================================================================================================================
@shot("s14", 24)
def s14(S):
    """Inside the tank: the water drains low, the flap drops onto its seat."""
    tc = S.cue("closes")
    et = lambda t: FL.E_SHUT[0] - (tc - .4 - t) * .75          # the flap is shut as "closes" is said
    build(S, et=et, cut=19.4, axis="Y", tank_front=19.4, seat_on=False)
    vortex("Vortex", S, (VALVE[0], VALVE[1], 44.8), et)
    section_lights((-4, 27, 52), 70)
    cam(S, lambda t: (B.lerp((18, -34, 66), (16, -25, 60), B.smooth(t, 0, S.dur)), (-3, 27, 50), 40))


@shot("s15", 24)
def s15(S):
    """Close on the yellow float riding down its purple post with the water."""
    ts = S.cue("sinks")
    et = lambda t: .85 + t * 1.0
    build(S, et=et, cut=19.4, axis="Y", tank_front=19.4, seat_on=False)
    fx, fy = FILL
    section_lights((fx, fy, 58), 45)
    cam(S, lambda t: (B.lerp((fx + 14, -14, 66), (fx + 12, -10, 60), B.smooth(t, 0, S.dur)), (fx, fy, 57 - 4 * B.smooth(t, 0, S.dur)), 40))


# ====================================================================================================================
# 9  The low float switches the water on, so the tank refills.
# ====================================================================================================================
@shot("s16", 24)
def s16(S):
    """The fill valve: its cap lever tips down, fresh water spurts from its foot into the tank."""
    et = lambda t: 3.2 + t * 1.6
    build(S, et=et, cut=19.4, axis="Y", tank_front=19.4, seat_on=False, refill=True)
    fx, fy = FILL
    section_lights((fx, fy, 58), 55)
    cam(S, lambda t: (B.lerp((fx - 6, -22, 74), (fx - 4, -18, 66), B.smooth(t, 0, S.dur)), (fx + 2, fy, 58 - 6 * B.smooth(t, .4, S.dur)), 40))


@shot("s17", 24)
def s17(S):
    """Wider inside the tank: the water climbs, the float with it (sped up)."""
    et = lambda t: 8.0 + t * 7.0
    build(S, et=et, cut=19.4, axis="Y", tank_front=19.4, seat_on=False, refill=True)
    section_lights((-3, 27, 58), 80)
    cam(S, lambda t: ((-6, -46, 70 - 2 * t), (-3, 27, 59), 40))


# ====================================================================================================================
# 10  A thin tube refills the bowl too.
# ====================================================================================================================
@shot("s18", 24)
def s18(S):
    """Close on the teal refill tube pouring into the overflow pipe."""
    et = lambda t: 12.0 + t * 3
    build(S, et=et, cut=19.4, axis="Y", tank_front=19.4, seat_on=False, refill=True)
    section_lights((-3, OVER[1], 72), 35)
    cam(S, lambda t: (B.lerp((-13, 6, 77.5), (-11, 9, 77), B.smooth(t, 0, S.dur)), (-1.5, OVER[1], 73.2), 45), fstop=5.0)


@shot("s19", 24)
def s19(S):
    """'A thin tube refills the bowl too': close on the teal tube at the overflow pipe's mouth, then follow the water down the pipe into the bowl, which rises back to the hump (sped up)."""
    et = lambda t: 5.4 + t * 6.0          # the bowl starts low and refills to the hump in the shot
    build(S, et=et, cut=0.0, refill=True)
    section_lights((0, 6, 34), 120)
    # starts on the refill tube at the overflow pipe's mouth, follows the water down to the bowl
    k = lambda t: B.smooth(t, .35, S.dur - .2)
    tgt = lambda t: Vector((0, OVER[1] - 2, 71)).lerp(Vector((0, 6, 36)), k(t))
    arrow("DownArrow", [Vector((2.9, OVER[1] - 1.0, 69)), Vector((2.9, OVER[1] - 1.0, 49))], .45, (1.0, 1.0, 1.0), S,
          lambda t: B.smooth(t, .25, .9) * (1 - B.smooth(t, S.dur - .5, S.dur - .2)), 4.0)
    cam(S, lambda t: (orbit(tgt(t), 50 + 100 * k(t), -40 - 32 * k(t), 46 - 38 * k(t)), tuple(tgt(t)), 40))


# ====================================================================================================================
# 11  Then the float rises and switches the water off.
# ====================================================================================================================
@shot("s20", 24)
def s20(S):
    """The float climbs back up; at 'off' the cap lever closes and the spurts stop."""
    to = S.cue("off")
    et = lambda t: FL.E_REFILL[1] - (to - t) * 6.0
    build(S, et=et, cut=19.4, axis="Y", tank_front=19.4, seat_on=False, refill=True)
    fx, fy = FILL
    section_lights((fx, fy, 66), 55)
    cam(S, lambda t: (B.lerp((fx + 4, -26, 70), (fx + 2, -20, 76), B.smooth(t, 0, S.dur)), (fx + 1, fy, 66 + 4 * B.smooth(t, 0, S.dur)), 40))


# ====================================================================================================================
# 12  A cup is too small to fill the bent pipe. Its water just trickles over.
# ====================================================================================================================
@shot("s21", 24)
def s21(S):
    """Section: the coral cup pours again; the bowl barely moves; the pipe stays mostly empty."""
    build(S, cut=0.0)
    c = cup()
    lip = Vector((4.0, -27.0, 54.0))
    c.location = lip
    B.track(c, "rotation_euler", lambda t: (0, math.radians(100 + 8 * B.smooth(t, 0, S.dur)), math.radians(90)), S)
    p0 = lip + Vector((0, 2.6, -.4))
    v0, dt = pour_to(p0, (2.0, -13.0, W_LEVEL))
    pour_stream("CupStream", S, p0, v0, const((0.0, 1.02, .6)), .42, .30, dt=dt)
    trick = lambda t: B.smooth(t, 1.0, 1.6)
    flow_tube("Trickle", S, [Vector((.9, p.y, p.z - TRAP_R + .55)) for p in trap_pts(.5) if 7 < p.y and p.z > 2],
              .42, lambda t: (0.0, trick(t) * 1.02, .8))
    section_lights((0, -2, 28), 110)
    cam(S, lambda t: (orbit((0, -4, 30), 138 - 6 * t / S.dur, -86, 10), (0, -4, 28), 40))


@shot("s22", 24)
def s22(S):
    """Close on the hump: a thin trickle runs over it and down the far side; the pipe never fills."""
    build(S, cut=0.0, liner=lambda t: .0)
    flow_tube("Trickle", S, [Vector((.9, p.y, p.z - TRAP_R + .55)) for p in trap_pts(.5) if 7 < p.y and p.z > 2],
              .42, lambda t: (B.smooth(t, S.dur - .2, S.dur) * 0.0, 1.02 * B.smooth(t, 0, .6) + .0, .8))
    section_lights((0, 10, 24), 55)
    cam(S, lambda t: (B.lerp(orbit((0, 10, 25), 52, -90, 6), orbit((0, 12, 20), 60, -92, 4), B.smooth(t, 0, S.dur)), B.lerp((0, 10, 25), (0, 13, 19), B.smooth(t, .8, S.dur)), 40))


# ====================================================================================================================
# 13  So your tank is the bucket, and falling water does the pulling!
# ====================================================================================================================
@shot("s23", 24)
def s23(S):
    """Outside, wide: the lime bucket on the floor beside the toilet; the handle goes down and the flush starts."""
    tb = S.cue("bucket")
    et = lambda t: t - tb + .2
    build(S, et=et, swirl=spin_of(et))
    bk = bucket()
    bk.location = (-44, -14, 24)
    # 'tank' and 'bucket': both get the same lime outline, so the eye matches them
    lm = glow("MatchGlow", (.30, 1.0, .05), 2.2, clip=False)
    tk = S.cue("tank")
    ctr = Vector((0, 9.0, 61.0))          # in front of the raised lid, so the outline reads round the tank
    hw, hh = 24.4, 21.6
    rect = tube("TankRing", rounded([ctr + Vector(v) - ctr for v in [(-hw, 0, -hh), (hw, 0, -hh), (hw, 0, hh), (-hw, 0, hh), (-hw, 0, -hh), (hw, 0, -hh)]], 2.5, 6), .8, lm, 10)
    rect.location = ctr
    ring = torus("BucketRing", 15.0, .8, lm, (-44, -14, 24.2))
    pop_in = lambda t0: (lambda t: (max(.001, B.out(t, t0, t0 + .35, 2)),) * 3)
    B.track(rect, "scale", pop_in(tk - .05), S)
    B.track(ring, "scale", pop_in(tb - .05), S)
    section_lights((0, 0, 40), 180)
    cam(S, lambda t: (B.lerp(orbit((-20, -4, 36), 190, -34, 12), orbit((-8, 0, 42), 200, -26, 14), B.smooth(t, 0, S.dur)), (-12, 0, 38), 40))


@shot("s24", 24)
def s24(S):
    """Section, wide: the tank empties into the bowl, water falls down the far side and pulls the bowl empty, then the
    bowl starts to fill again while the camera pulls back."""
    et = lambda t: 1.0 + t * 1.6
    build(S, et=et, cut=0.0, outflow=True, refill=True, swirl=spin_of(et))
    section_lights((0, 4, 36), 150)
    cam(S, lambda t: (B.lerp(orbit((0, 4, 30), 150, -86, 8), orbit((0, 4, 36), 200, -82, 10), B.smooth(t, 0, S.dur)), (0, 4, 34), 40))


B.main(HERE)
