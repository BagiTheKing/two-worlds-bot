"""Finale 5/5, the rescue, version 4 (story/movie/finale5_v4.md): built from the creator's own Short. It picks up on the very frame
finale4/5 ends (leap_light.py), in the same world, on the same clock. w = v - 45: the seconds of 5/5.

A  0.00 Patch, big, from below: "I will not allow this."
B  2.70 over the edge with him
C  4.40 the upgrade: from under him, the shrinking ring of day behind him; the arms come out piece by piece; he drops at us
D  8.20 the catch, one hand; the arm goes taut; the Noob swings from lying to hanging; the fall stops
E 10.80 from below, in front: his face, the Noob asleep, and far above the day that is closing
F 12.60 from down in the shaft: past us, to the hole; blocks lock along its rim
G 13.90 looking down into it: they race up at us, the blocks close round them
K 15.30 in the grass: out; the Noob sticks; one pull; free; and the last block slams shut under his shoes
H 17.70 up the cliff with them; Steve hangs from the dock by one hand; it slips; the other hand takes him
I 20.90 Steve's face, held by the hair
J 22.30 one in each hand, out between the two worlds
T 24.90 down on the grass, where it closed; the hands let go, the arms fold away; the Noob opens his eyes

No camera noise anywhere: the lens is carried by whoever it follows. Movement runs through its keys (flow), never stops at them.
leap.py hands every picture from v = 45 on to this file."""
import math
import random

import bpy
from mathutils import Quaternion, Vector

import leap as B
import leap_light as Q
from leap import Z, keys, lie, lin, mix, ss

V0 = 45.0
WB, WC, WD, WE, WF, WG, WK, WH, WI, WJ, WT, END = 2.70, 4.40, 8.20, 10.80, 12.60, 13.90, 15.30, 17.70, 20.90, 22.30, 24.90, 28.20
STARTS = (WB, WC, WD, WE, WF, WG, WK, WH, WI, WJ, WT)
CUTS = [V0 + x for x in (0.0,) + STARTS]
SAY = {"patch_allow": 0.60}
TIP, UNFOLD, UNFOLD_L, SWOOP, CATCH, TAUT, OUT_AT, SHUT = 2.30, 4.75, 2.40, 7.74, 9.30, 9.56, 15.34, 16.35
STUCK, FREE = 15.55, 16.08                                   # the Noob wedged in the last gap
VOID, DAY = "CDE", "ABFGKHIJT"
AX, EYE, LEDGE = Q.AXIS, Q.EYE, Q.LEDGE
DECK = Vector((7.10, -27.10, 11.0))
RH = 5.4                                                     # how wide the hole still is in the ground as F begins (metres)
GONE = Vector((0, 0, -400))
PLANK = 2.92                                                 # he has the plank
SLIP, GRAB = 19.52, 19.74                                    # Steve's hand comes off the plank; Patch has him by the hair
TOUCH, LET_S, LET_N, FOLD, WAKE = 25.75, 26.55, 27.05, 27.10, 27.30
LAND = EYE + Vector((0.0, -2.2, 0.0))                        # where they come down, and where they stay to the end
EDGE = Vector((2.96, -26.35, 11.03))                         # the plank he hangs from


def shot(v):
    return "ABCDEFGKHIJT"[sum(v - V0 >= x - 1e-6 for x in STARTS)]


def flow(u, ks):
    """Through [(u, value)] in one movement: the speed runs on through every key (values floats or vectors)."""
    if u <= ks[0][0]:
        return ks[0][1]
    if u >= ks[-1][0]:
        return ks[-1][1]
    i = max(j for j in range(len(ks) - 1) if ks[j][0] <= u)

    def slope(j):
        a, b = max(0, j - 1), min(len(ks) - 1, j + 1)
        return (ks[b][1] - ks[a][1]) * (1.0 / (ks[b][0] - ks[a][0]))
    (a, va), (b, vb) = ks[i], ks[i + 1]
    d = b - a
    s = (u - a) / d
    return va * (2 * s ** 3 - 3 * s * s + 1) + slope(i) * (d * (s ** 3 - 2 * s * s + s)) + vb * (3 * s * s - 2 * s ** 3) + slope(i + 1) * (d * (s ** 3 - s * s))


# ------------------------------------------------------------------ the ring of day, seen from inside
def day(w):
    """Its radius: it goes in small steps, a block at a time."""
    r = flow(w, [(4.4, 6.4), (8.2, 4.9), (10.8, 3.5), (12.6, 2.6)])
    return math.ceil(r * 6) / 6


def eye_r(w):
    return keys(w, [(0.0, Q.R1), (2.7, 8.3), (4.4, 4.4)])


# ------------------------------------------------------------------ where they are
def limp(w):
    """The Noob's chest, falling free in the void."""
    s = w - WC
    return AX + Vector((0.22 * math.sin(0.9 * s), 0.18 * math.sin(0.7 * s + 1), -14.0 - 4.6 * s))


HANG = [(CATCH, Vector((0.92, -0.10, -0.62))), (TAUT, Vector((0.92, -0.10, -0.92))), (10.2, Vector((0.84, -0.14, -1.00))), (WE, Vector((0.76, -0.18, -1.04))), (11.6, Vector((0.68, -0.20, -1.06))), (WF, Vector((0.58, -0.10, -1.08)))]
AT_CATCH = Vector((-1.05, 0.10, 1.10))                       # Patch from the Noob's chest as the hand closes
OFFC = [(WC, Vector((0.35, -0.1, 9.0))), (6.0, Vector((0.10, -0.15, 7.2))), (SWOOP, Vector((-0.1, -0.2, 5.6))), (WD, Vector((-0.15, -0.2, 5.2)))]
OFFD = [(WD - 0.3, Vector((-2.9, 0.75, 6.8))), (WD + 0.1, Vector((-2.2, 0.50, 3.5))), (8.8, Vector((-1.6, 0.30, 2.2))), (CATCH, AT_CATCH)]
SPEED = [(CATCH, -7.6), (TAUT, -7.9), (9.95, -4.6), (10.45, -1.2), (11.0, 1.6), (11.8, 6.0), (WF, 11.0)]


def _path():
    """How deep he is from the catch on: the weight takes him down, the fall dies, and he climbs."""
    z, out, n = limp(CATCH).z + AT_CATCH.z, [], 240
    for i in range(int((WF - CATCH + 0.5) * n)):
        out.append(z)
        z += flow(CATCH + (i + 0.5) / n, SPEED) / n
    return out


PATH = _path()


def along(table, s, n=240):
    x = max(0.0, min(len(table) - 1.001, s * n))
    i = int(x)
    return table[i] + (table[i + 1] - table[i]) * (x - i)


UPF = [(WF, -16.6), (12.9, -13.2), (13.3, -9.6), (WG, -5.4)]          # seen from below: past us and away, into the light
UPZ = [(WF, -17.6), (13.0, -14.2), (13.4, -11.0), (WG, -7.6), (14.6, -4.3), (15.1, -1.6), (OUT_AT, 0.3), (15.48, 1.10), (15.58, 1.34), (15.76, 1.33), (15.86, 1.45), (15.94, 1.42), (16.06, 1.54), (16.2, 2.35), (SHUT, 3.35), (16.6, 4.05), (16.85, 4.75), (17.15, 7.2), (WH, 14.5)]


def over_edge(w):
    a = Vector((2.35, -25.45, 12.15)) + Z * 0.05 * math.sin(w * 3)
    s = max(0.0, w - TIP)
    k = ss(0.1, 1.7, s)
    return Vector((mix(a.x - 1.1 * ss(0, 0.5, s), EYE.x, k), mix(a.y - 0.6 * ss(0, 0.5, s), EYE.y, k), a.z - 2.2 * s - 11.0 * s * s))


def rz(h):
    return Quaternion((0, 0, 1), math.radians(h))


HP = [(WH, Vector((-9.3, -30.45, -30.0))), (18.2, Vector((-5.2, -29.3, -17.5))), (18.7, Vector((-0.8, -28.0, -4.2))), (19.15, Vector((1.55, -27.35, 7.0))), (19.45, Vector((2.18, -27.25, 10.75))), (GRAB, Vector((2.36, -27.25, 11.0))),
      (19.95, Vector((2.38, -27.25, 10.88))), (20.4, Vector((2.36, -27.25, 11.10))), (WJ, Vector((2.30, -27.25, 11.16)))]
JP = [(WJ, Vector((-2.1, -29.5, 9.2))), (22.9, Vector((-2.5, -37.5, 6.6))), (23.6, Vector((-3.2, -47.5, 1.6))), (24.3, Vector((-3.9, -57.5, -4.8))), (WT, Vector((-4.3, -66.0, -11.0)))]
TP = [(WT, 5.8), (25.3, 3.55), (TOUCH, 2.28), (26.2, 2.18), (LET_N, 2.20), (27.7, 2.42), (END + 0.4, 2.50)]


def carried(w):
    """Patch, from the climb to the grass."""
    if w < WJ:
        return flow(w, HP)
    if w < WT:
        return flow(w, JP)
    return LAND + Vector((0.0, 0.75 * ss(LET_N, 28.1, w), flow(w, TP) + 0.03 * math.sin(2.4 * w) * ss(27.2, 28.0, w)))


def heading(w):
    """0: he faces -y (us); -90: out from the dock."""
    return flow(w, [(WH, 0.0), (18.2, -14.0), (18.8, -58.0), (19.4, -88.0), (WJ, -90.0)]) if w < WJ else 0.0


def carry(side, w):
    """The hand from his middle, in the frame of his heading."""
    if side == "r":
        a = flow(w, [(WH, Vector((0.58, -0.10, -1.08))), (18.6, Vector((0.62, -0.10, -1.05))), (19.4, Vector((1.10, 0.0, -0.72))), (20.2, Vector((1.20, 0.0, -0.58)))])
        return a if w < WT else Vector((1.20, -0.05, -0.58))
    return Vector((-1.12, 0.28, -0.52)) if w < WJ else Vector((-1.20, -0.05, -0.50))


def patch_p(w):
    if w >= WH:
        return carried(w)
    if w < WC:
        return over_edge(w)
    if w < WD:
        p = limp(w) + flow(w, OFFC)
        s = max(0.0, w - SWOOP)                              # he drops at us, and past
        return p + (lens_c(w) + Vector((0.55, 0.0, -0.35)) - p).normalized() * (13.0 * s * s) if s else p
    if w < CATCH:
        return limp(w) + flow(w, OFFD)
    if w < WF:
        s = w - CATCH
        q = limp(CATCH) + AT_CATCH
        k = ss(10.4, WF, w)
        e = w - TAUT                                         # (the arm runs out: it pulls him down, once, and lets him back)
        dip = 0.34 * math.exp(-e / 0.28) * math.sin(e * 6.5) if e > 0 else 0.0
        return Vector((mix(q.x, AX.x, k) + 0.5 * dip, mix(q.y, AX.y, k), along(PATH, s) - dip))
    return EYE + Vector((0.0, 0.0, flow(w, UPF if w < WG else UPZ)))


TURN = [(WC, lie((0.10, -0.86, 0.5), (0, -0.5, -0.86))), (6.4, lie((-0.05, -0.82, 0.57), (0.03, -0.57, -0.82))), (7.55, lie((0.0, -0.77, 0.64), (0.0, -0.64, -0.77))), (8.0, lie((0.0, -0.9, 0.4), (0.1, -0.4, -0.9)))]
TURN2 = [(WD, lie((0.35, -0.25, 0.85), (0.50, -0.60, -0.62))), (9.1, lie((0.28, -0.15, 0.93), (0.50, -0.75, -0.42))), (9.62, lie((0.50, 0.0, 0.86), (0.25, -0.95, -0.20))), (10.2, lie((0.14, 0.0, 1), (0.08, -1, -0.05))),
         (10.75, lie((0.16, 0.25, 0.95), (0.0, -0.95, 0.25))), (11.5, lie((0.0, 0.70, 0.70), (0, -0.70, 0.70))), (WF, lie((0.0, 0.75, 0.66), (0, -0.66, 0.75))), (15.2, lie((0.0, 0.55, 0.83), (0, -0.83, 0.55))), (15.7, lie((0.06, 0.1, 1), (0.14, -1, 0.1)))]


def patch_q(w):
    if w >= WH:
        up = flow(w, [(WH, 14.0), (18.9, 10.0), (19.5, -4.0), (20.2, 3.0)]) if w < WJ else 13.0 + 2 * math.sin(1.9 * w) if w < WT else flow(w, [(WT, 8.0), (TOUCH, 2.0), (26.4, 0.0)])
        roll = 5.0 * math.sin((w - WJ) * 1.5) if WJ <= w < WT else -9.0 * math.sin(math.pi * lin(GRAB, 20.35, w))
        return rz(heading(w)) @ Quaternion((0, 1, 0), math.radians(roll)) @ Quaternion((1, 0, 0), math.radians(up))
    if w < WC:
        look = Vector((-0.92, -0.38, mix(0.0, -0.28, ss(0.1, 0.45, w) * (1 - ss(0.62, 0.85, w)))))
        return lie(Vector((0, 0, 1)), look).slerp(lie((-0.45, -0.1, -0.75), (-0.62, 0.0, -0.78)), ss(TIP - 0.10, TIP + 0.38, w))
    return keys(w, TURN if w < WD else TURN2)


# ------------------------------------------------------------------ the lens
def lens_c(w):
    """C: under him, in front, falling with him; slowly round and closer."""
    u = lin(WC, WD, w)
    a, e, r = math.radians(mix(-30, 16, ss(0, 1, u))), math.radians(mix(64, 50, u)), mix(2.30, 1.95, ss(0, 0.8, u))
    return limp(w) + flow(w, OFFC) + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), -math.sin(e))) * r


def _follow():
    """D: the lens hangs from them by a soft spring: it falls with them, and is a moment late when they stop."""
    n, om = 240, 9.0
    at = lambda w: limp(w) + Vector((-0.45, 0, 0.55)) if w < CATCH else patch_p(w) + Vector((0.42, 0, -1.02))
    ks = lambda w: at(w).lerp(at(max(w, CATCH + 0.01)), ss(CATCH - 0.5, CATCH, w)) if w < CATCH else at(w)
    x = ks(WD)
    vel = (ks(WD + 0.01) - ks(WD)) * 100
    x = x - vel * (2 / om)
    out = []
    for i in range(int((WE - WD + 0.1) * n)):
        out.append(x.copy())
        w = WD + i / n
        vel += ((ks(w) - x) * om * om - vel * 2 * om) / n
        x = x + vel / n
    lag = (ks(WD) - out[0])
    return [p + lag for p in out]                            # (as they fall it sits right on them)


FOLLOW = _follow()


def camera_at(v):
    w, k = v - V0, shot(v)
    p = patch_p(w)
    if k == "A":
        u = ss(0.0, 2.6, w)
        loc = Vector((0.55, -26.35, 11.62)).lerp(Vector((0.95, -26.12, 11.70)), u)
        return {"loc": loc, "look": p + Vector((0.1, 0.1, 0.0)), "lens": 32, "fstop": 2.8, "focus": (p - loc).length}
    if k == "B":                                             # out over the drop: Steve comes off the ledge and has the plank, Patch goes past him; then we let go too, and after him
        go = ss(3.08, 3.76, w)
        a, near = Vector((-1.75, -27.75, 14.3)), p + Vector((0.36, 0.22, 2.7))
        at = Vector((1.75, -26.65, 9.9)).lerp(Vector((1.55, -26.65, 9.5)), ss(2.7, 3.1, w))
        loc = a.lerp(near, go)
        look = (at - a).normalized().lerp((p.lerp(EYE, 0.12) - near).normalized(), ss(3.10, 3.62, w))
        return {"loc": loc, "look": loc + look.normalized() * 3, "lens": 24, "fstop": 9.0, "focus": 3.5, "up": Vector((-0.6, 0.8, 0.0)) * ss(3.10, 3.65, w) + Vector((0.0, 0.62, 0.78)) * (1 - ss(3.10, 3.65, w))}
    if k == "C":
        loc = lens_c(w)
        return {"loc": loc, "look": limp(w) + flow(w, OFFC) + Vector((0, 0, -0.02)), "lens": 25, "fstop": 5.0, "focus": (p - loc).length if w < SWOOP else 2.0}
    if k == "D":
        u = ss(WD, WE, w)
        m = along([a.x for a in FOLLOW], w - WD), along([a.y for a in FOLLOW], w - WD), along([a.z for a in FOLLOW], w - WD)
        m = Vector(m)
        loc = m + Vector((mix(1.25, -0.55, u), mix(-5.0, -5.5, u), mix(-0.75, -0.25, u)))
        return {"loc": loc, "look": m, "lens": 27, "roll": mix(-5, 2, u), "fstop": 5.6, "focus": (m - loc).length}
    if k == "E":
        u = ss(WE, WF, w)
        m = p + Vector((0.25, -0.1, -0.62))
        loc = m + Vector((mix(0.95, 0.30, u), mix(-3.0, -2.6, u), mix(-1.55, -1.75, u)))
        return {"loc": loc, "look": m + Vector((0.0, 0.0, mix(0.50, 0.75, u))), "lens": 20, "roll": mix(5, -2, u), "fstop": 5.6, "focus": (m - loc).length}
    if k == "F":
        u = lin(WF, WG, w)
        loc = EYE + Vector((0.25, 1.75, -13.6 + 1.0 * u))
        look = (EYE + Z * 0.5).lerp(p, 0.42 * (1 - 0.7 * ss(0.30, 1.0, u)))
        return {"loc": loc, "look": look, "lens": 22, "fstop": 9.0, "focus": 7.0, "up": Vector((0.12, 1, 0))}
    if k == "G":
        u = lin(WG, WK, w)
        loc = EYE + Vector((mix(0.9, 0.4, u), mix(-3.0, -2.2, u), mix(4.4, 4.1, u)))
        return {"loc": loc, "look": EYE + Vector((0.0, 0.15, mix(-2.6, -0.4, u ** 1.5))), "lens": 24, "roll": mix(-6, 0, ss(0, 1, u)), "fstop": 7.0, "focus": 6.0}
    if k == "K":
        u = ss(WK, 16.8, w)
        loc = EYE + Vector((mix(2.2, 2.15, u), mix(-5.35, -5.85, u), mix(1.55, 1.35, u)))
        up = flow(w, [(WK, 0.60), (15.5, 0.95), (FREE, 1.15), (SHUT, 1.95), (16.8, 2.45), (17.05, 3.6), (17.3, 5.8), (WH, 11.0)])
        return {"loc": loc, "look": EYE + Vector((0, 0, up)), "lens": 24, "fstop": 7.0, "focus": 6.0}
    if k == "H":                                             # up with them, coming round in front of him as he turns to the dock
        a = math.radians(flow(w, [(WH, -8.0), (18.3, 14.0), (19.0, 56.0), (19.6, 74.0), (WI, 80.0)]))
        rr = flow(w, [(WH, 5.0), (18.8, 5.6), (19.5, 5.3), (WI, 4.7)])
        m = p + rz(heading(w)) @ Vector((-0.12, 0, flow(w, [(WH, -0.75), (19.0, -0.35), (19.6, -0.55), (WI, -0.72)])))
        loc = m + Vector((-math.sin(a) * rr, -math.cos(a) * rr, flow(w, [(WH, -1.3), (18.8, -1.1), (19.6, -0.35), (WI, 0.05)])))
        return {"loc": loc, "look": m, "lens": 25, "roll": flow(w, [(WH, -4.0), (19.0, 3.0), (WI, 0.0)]), "fstop": 6.3, "focus": rr}
    if k == "I":
        u, h = ss(WI, WJ, w), Vector((2.62, -26.14, 10.44))
        loc = h + Vector((mix(-1.42, -1.28, u), mix(-0.50, -0.42, u), -0.06))
        return {"loc": loc, "look": h + Vector((0, -0.07, 0.06)), "lens": 32, "fstop": 3.2, "focus": (h - loc).length - 0.15}
    if k == "J":                                             # before them, going backwards, the two worlds behind them
        u = lin(WJ, WT, w)
        m = p + Vector((0, 0, -0.72))
        loc = m + Vector((mix(-1.0, 1.1, ss(0, 1, u)), -mix(5.6, 4.7, u), mix(0.5, 1.25, ss(0, 1, u))))
        return {"loc": loc, "look": m + Vector((0, 0, mix(0.30, 0.05, u))), "lens": 23, "roll": mix(-4, 4, ss(0, 1, u)), "fstop": 9.0, "focus": 5.0}
    u = ss(WT, END, w)                                       # T: low in the grass, and still
    loc = LAND + Vector((mix(0.35, 0.10, u), mix(-6.3, -5.5, u), mix(1.05, 1.22, u)))
    return {"loc": loc, "look": LAND + Vector((0.0, 0.0, flow(w, [(WT, 2.55), (TOUCH, 1.42), (27.0, 1.32), (END, 1.32)]))), "lens": 26, "fstop": 6.3, "focus": 5.6}


# ------------------------------------------------------------------ the Noob
def swing(w):
    """From lying (about 85 degrees) to hanging: a weight on the end of an arm."""
    s = w - (CATCH + 0.06)
    if s <= 0:
        return math.radians(85)
    return math.radians(85) * math.exp(-s / 0.75) * math.cos(4.3 * s) + math.radians(3) * math.sin(w * 2.1) * ss(0.8, 1.6, s)


def noob_q(w):
    if w < CATCH:
        r = 1.25 * (w - CATCH)                               # turning over, slowly
        return lie((-1, 0.10 + 0.55 * math.sin(r), 0.10 + 0.22 * (w - CATCH)), (0.0, -0.45 + 0.5 * math.sin(r), -0.9))
    a, s = swing(w), w - CATCH
    f = Vector((0.0, -0.45, -0.9)).lerp(Vector((0.12, -1.0, 0.05)), ss(0.05, 0.75, s))
    return lie((-math.sin(a), 0.10 * (1 - ss(0, 0.8, s)) + 0.04, math.cos(a)), f)


def free_pose(w):
    s, c = math.sin(w * 5.2), math.sin(w * 4.1 + 1)          # the wind has his arms and legs
    return {"chest_lean": -10 + 4 * s, "head_nod": -12 + 7 * c, "head_tilt": 9 * s, "arm_sl": {"fwd": -30 + 15 * s, "out": 58 + 12 * c}, "arm_sr": {"fwd": -24 - 15 * c, "out": 48 + 11 * s},
            "leg_sl": {"fwd": -20 + 14 * s, "out": 12}, "leg_sr": {"fwd": -30 - 13 * c, "out": 9}}


def hung_pose(w):
    e = w - TAUT                                             # his limbs go on, whip up, and come to hang
    wh = math.exp(-max(0, e) / 0.5) * math.cos(e * 6.0)
    s, c = math.sin(w * 2.6), math.sin(w * 2.1 + 1)
    return {"chest_lean": 4 - 12 * wh, "head_nod": 22 + 24 * wh, "head_tilt": 9, "arm_sl": {"fwd": 8 + 46 * wh + 3 * s, "out": 10 + 8 * wh}, "arm_sr": {"fwd": 176, "out": 2},
            "leg_sl": {"fwd": 9 + 40 * wh + 4 * s, "out": 4}, "leg_sr": {"fwd": -6 + 34 * wh - 4 * c, "out": 4}}


def blend(a, b, u):
    return {q: ({j: mix(x.get(j, 0), b[q].get(j, 0), u) for j in x} if isinstance(x, dict) else mix(x, b[q], u)) for q, x in a.items()}


def carried_pose(w):
    """Out cold, hanging by the wrist; then his feet find the ground, and he sags, and stands."""
    s, c = math.sin(w * 2.6), math.sin(w * 2.1 + 1)
    air = 1.0 if w < WT else 1 - ss(25.2, TOUCH, w)
    jv = 1.0 if WJ <= w < WT else 0.0
    p = {"chest_lean": 3 - 5 * jv, "head_nod": 24 + 3 * s - 8 * jv, "head_tilt": 9, "arm_sl": {"fwd": 8 - 22 * jv + 3 * s, "out": 9 + 10 * jv}, "arm_sr": {"fwd": 176, "out": 2}, "leg_sl": {"fwd": 7 - 20 * jv + 5 * s, "out": 3}, "leg_sr": {"fwd": -6 - 12 * jv - 5 * c, "out": 3}}
    if w < WT:
        return p
    sag = math.sin(math.pi * lin(TOUCH, 26.75, w)) ** 1.0
    up = ss(WAKE, WAKE + 0.5, w)
    free = ss(LET_N, LET_N + 0.45, w)
    side = ss(27.35, 28.05, w)
    p.update({"chest_lean": 3 * air + 11 * sag * (1 - up) + 7 * (1 - up) * (1 - air), "head_nod": mix(24, 4, up) + 8 * sag, "head_tilt": 9 * (1 - up), "head_turn": 10 * side, "hips_drop": 0.10 * sag,
              "arm_sl": {"fwd": 8 + 6 * sag, "out": 9}, "arm_sr": {"fwd": mix(176, 9, free), "out": mix(2, 10, math.sin(math.pi * free) * 2 + free)}, "leg_sl": {"fwd": mix(3, 12 + 5 * s, air), "out": 3}, "leg_sr": {"fwd": mix(-3, -8 - 5 * c, air), "out": 3}})
    return p


def noob_pose(w):
    p = free_pose(w)
    if w >= WH:
        return carried_pose(w)
    if w >= WC:                                              # (one arm drifts up past his head)
        p["arm_sr"] = {q: mix(p["arm_sr"][q], x, ss(WD - 0.9, WD + 0.5, w)) for q, x in (("fwd", 158 + 8 * math.sin(w * 4.1)), ("out", 6))}
    if w < CATCH:
        return p
    p = blend(p, hung_pose(w), ss(CATCH, TAUT + 0.16, w))
    if w >= WF:                                              # drawn up through the hole: arms close, legs together
        kick = ss(FREE, FREE + 0.1, w) * math.exp(-max(0, w - FREE - 0.1) / 0.35)
        p.update({"head_nod": 22 - 30 * kick, "arm_sl": {"fwd": 6, "out": 2}, "leg_sl": {"fwd": 6 + 14 * kick, "out": 1}, "leg_sr": {"fwd": -5 - 10 * kick, "out": 1}})
    return p


ASLEEP = {"both_to": 0.05, "both_ti": 0.0, "both_tm": 0.0, "both_ps": 1.0, "both_h": 1.7, "both_px": 0.0, "both_py": 0.0, "both_open": 0.0, "m_arch": 0.10, "m_o": 0.0, "m_w": 1.2}


def feet(p, on=1.0):
    """His rig takes places for the feet, not angles for the legs: the same swing, said its way."""
    for q in ("sl", "sr"):
        g = p.pop("leg_" + q, None)
        if g:
            a, b = math.radians(g.get("fwd", 0)), math.radians(g.get("fwd", 0) - g.get("knee", 0))
            p["foot_" + q] = {"x": (-1 if q == "sl" else 1) * 0.10 * on, "y": -0.6 * (math.sin(a) + math.sin(b)) * on, "z": 0.6 * (2 - math.cos(a) - math.cos(b)) * on, "pitch": -math.degrees(b) * 0.8 * on}


def steve_up(s, w, k):
    """Steve, from the plank to the grass."""
    x = math.sin
    f = {"both_ps": 0.8, "both_to": -0.3, "both_ti": -0.25, "both_tm": -0.1, "both_px": 0.0, "both_py": 0.0, "both_h": 1.75, "both_open": 1.0, "bb_raise": 1.4, "bb_tilt": -1.0, "bb_arch": 0.5, "m_o": 0.35, "m_w": 1.5, "m_arch": 0.4}
    s["yaw"], s["lean"], s["roll"] = heading(w), 0.0, 0.0
    kick = 1 - 0.55 * ss(GRAB, 20.4, w)
    a, b = x(w * 5.3), x(w * 5.3 + 2.2)
    hang = ss(SLIP, GRAB, w)
    if k == "B":                                             # (just caught: his legs swing on)
        kick = 1.0 + 1.2 * math.exp(-max(0.0, w - PLANK) / 0.35)
    p = {"root_yaw": 0, "hips_drop": 0.0, "chest_lean": -2 + 3 * a * kick, "head_nod": mix(16, -6, hang), "head_turn": mix(-22, 0, hang), "head_tilt": 5 * a * kick,
         "arm_sr": {"fwd": mix(186, 150, hang), "out": mix(3, 10, hang), "elbow": mix(4, 34, hang)}, "arm_sl": {"fwd": mix(64, 30, hang) + 14 * b * kick, "out": 22 + 10 * a * kick, "elbow": 26},
         "leg_sl": {"fwd": 14 + 24 * a * kick, "knee": 26 + 18 * b * kick, "out": 4}, "leg_sr": {"fwd": 6 - 24 * a * kick, "knee": 30 - 18 * b * kick, "out": 4}}
    if w >= SLIP - 0.02 and w < GRAB:
        p["arm_sr"] = {"fwd": 186 + 14 * hang, "out": 8, "elbow": 4}
        f.update({"m_o": 0.7, "both_h": 1.95})
    elif GRAB <= w < GRAB + 0.3:                             # (his own arm comes down as the other one takes him)
        b_ = ss(GRAB, GRAB + 0.3, w)
        p["arm_sr"] = {"fwd": mix(200, 150, b_), "out": mix(8, 10, b_), "elbow": mix(4, 34, b_)}
    if k == "I":                                             # up at the hand in his hair; then at the one beside him, asleep; then nothing left to say
        up, over = 1 - ss(21.32, 21.46, w), ss(21.32, 21.46, w)
        f.update({"both_py": 0.75 * up, "both_px": 0.80 * over, "m_o": 0.22 * up, "m_arch": 0.34, "m_w": 1.55, "bb_raise": mix(1.3, 0.5, over), "bb_tilt": mix(-1.0, -0.7, over), "both_ti": -0.1, "both_to": -0.2, "both_h": mix(1.75, 1.5, over)})
        if 0 <= w - 21.90 < 0.13 or 0 <= w - 21.28 < 0.09:
            f["both_open"] = 0.05
        p["head_turn"] = -7 * over
    if k == "J":
        s["lean"] = 14.0 + 2 * x(1.6 * w + 1)
        f.update({"m_o": 0.18 + 0.1 * x(3 * w), "both_py": -0.5, "bb_raise": 1.1, "m_arch": 0.35})
        p.update({"head_nod": 12, "leg_sl": {"fwd": -16 + 14 * a, "knee": 34 + 10 * b, "out": 4}, "leg_sr": {"fwd": -4 - 14 * a, "knee": 26 - 10 * b, "out": 4}})
        if 0 <= w - 23.4 < 0.13:
            f["both_open"] = 0.05
    if k == "T":
        g = ss(25.45, TOUCH, w)
        sag = x(math.pi * lin(TOUCH, 26.35, w))
        free = ss(LET_S, LET_S + 0.35, w)
        to = ss(26.75, 27.4, w)
        s["yaw"], s["lean"] = 68 * to, 5.0 * (1 - g)
        rub, up_ = ss(26.70, 27.0, w), 1 - ss(27.42, 27.88, w)           # (his hand goes to his hair, where the other one was; and down)
        p = {"root_yaw": 0, "hips_drop": 0.24 * sag, "chest_lean": 12 * sag + 5 * to, "head_nod": 4 + 12 * sag, "head_turn": -14 * to, "head_tilt": 0,
             "arm_sr": {"fwd": mix(10, 150 + 8 * rub, up_), "out": 10, "elbow": mix(14, 34 + 38 * rub, up_)}, "arm_sl": {"fwd": 26 + 26 * sag - 14 * free, "out": 14 + 14 * sag, "elbow": 22},
             "leg_sl": {"fwd": mix(16 + 14 * a, 4 + 24 * sag, g), "knee": mix(24, 38 * sag, g), "out": 4}, "leg_sr": {"fwd": mix(4 - 14 * a, -3 + 20 * sag, g), "knee": mix(24, 36 * sag, g), "out": 4}}
        f.update({"m_o": 0.12 * (1 - to), "m_arch": 0.2, "bb_raise": 0.9, "bb_tilt": -0.8, "both_px": 0.4 * to, "both_h": 1.6})
        if 0 <= w - 26.0 < 0.13 or 0 <= w - 27.5 < 0.13:
            f["both_open"] = 0.05
    feet(p, 1.0 if k != "T" else 1 - ss(25.3, TOUCH, w))
    s["pose"].clear()
    s["pose"].update(p)
    s["face"].update(f)
    s["loc"] = EDGE + Vector((-0.3, 0, -2.3)) if w < GRAB else patch_p(w) + Vector((0, 0, -2.6))      # (the exact place is measured in effects)


def held(w):
    return w >= CATCH - 0.04


def stage(st, t, h):
    v = t - B.T0
    w, k = v - V0, shot(v)
    n = st["noob"]
    if w < WC:
        a = 0.5 + 0.75 * (v - Q.VP)
        c, q, pz = Q.fallen(Q.END).lerp(EYE - Z * 24, 0.55 * (1 - math.exp(-w / 1.6))), lie(Vector((math.cos(a), math.sin(a), 0.35)), Vector((0.2 * math.sin(a), 0.2, 1))), free_pose(w)
    else:
        q, pz = noob_q(w), noob_pose(w)
        c = limp(w) if w < CATCH + 0.22 else patch_p(w) + Vector((0.4, -0.3, -1.6))         # (the exact place is measured in effects)
    if w >= WH:
        trail = {"H": 6.0 * math.exp(-(w - WH) / 0.8), "I": 0.0, "J": -17.0 - 3 * math.sin(1.7 * w), "T": -5.0 * (1 - ss(WT, 25.5, w))}[k]
        turn = -68 * ss(27.25, 28.1, w) if k == "T" else 0.0           # to Steve
        sway = 7 * math.sin(2.2 * (w - GRAB)) * math.exp(-max(0, w - GRAB) / 1.2) * (w > GRAB)
        q = rz(heading(w) + turn) @ Quaternion((0, 1, 0), math.radians(sway)) @ Quaternion((1, 0, 0), math.radians(trail))
        c = patch_p(w) + Vector((0, 0, -2))
    n["yaw"], n["quat"], n["pose"] = 0.0, q, pz
    n["loc"] = c - q @ Vector((0, 0, B.UP))
    n["face"].update(ASLEEP)
    if w >= WAKE - 0.05:                                     # one blink, another; and he is there
        o = ss(WAKE, WAKE + 0.16, w) * (1 - (0 <= w - WAKE - 0.28 < 0.10))
        n["face"].update({"both_open": 0.55 * o + 0.4 * ss(27.7, 28.0, w), "both_h": 1.6, "both_to": -0.2, "m_arch": -0.02})
    s = st["steve"]
    s["loc"] = LEDGE + Vector((-0.95, 0.35, 0))
    s["yaw"], s["lean"], s["roll"] = -90, 0.0, 0.0
    s.setdefault("pose", {}).clear()
    s["pose"].update({"root_yaw": 0, "hips_drop": 0.35, "chest_lean": 48, "head_nod": 6, "head_turn": 0, "arm_sr": {"fwd": 100, "out": 8, "elbow": 6}, "arm_sl": {"fwd": -10, "out": 26, "elbow": 20}, "leg_sl": {"fwd": 46, "knee": 50}, "leg_sr": {"fwd": -20, "knee": 20}})
    if WB <= w < WC:                                         # and his hand finds the plank
        steve_up(s, w, "B")
        s["yaw"] = -90.0
    elif w < WC:                                             # he throws himself after him: too far
        g = lin(2.12, 2.80, w)
        s["loc"] = s["loc"] + Vector((-0.75 * g, 0, -1.5 * g ** 2.4))
        s["lean"] = 34 * g ** 1.5
        s["pose"].update({"arm_sl": {"fwd": -10 + 130 * ss(0.15, 0.7, g), "out": 26, "elbow": 20}, "leg_sr": {"fwd": -20 - 40 * g, "knee": 20 + 30 * g}})
    if w >= WH:
        steve_up(s, w, k)
    p = st["patch"]
    p["by_face"], p["hide"] = 0, False
    p["loc"], p["pitch"], p["roll"], p["yaw"] = patch_p(w), 0, 0, 0
    e = p["eye"]
    e.update({"open": 1.0, "wide": 0.0, "sad": 0.0, "smile": 0.0, "squint": 0.0})
    fl = flash(w)
    if k == "A":
        r = ss(0.62, 0.95, w)
        e.update({"wide": 1 - r, "squint": 0.8 * r})
    elif k in "BC":
        e.update({"squint": 0.55 * (1 - fl), "wide": 0.8 * fl})
    elif k == "D":                                           # narrowed on him; the weight; and he holds it
        j = ss(TAUT - 0.05, TAUT + 0.05, w) * (1 - ss(9.85, 10.05, w))
        e.update({"squint": 0.75 * (1 - j), "wide": j})
    elif k == "E":
        j = 1 - ss(11.25, 11.5, w)                           # he sees how little is left; then he goes for it
        e.update({"wide": 0.8 * j, "squint": 0.8 * (1 - j)})
    elif k in "HIJT":
        j = ss(SLIP - 0.1, SLIP, w) * (1 - ss(20.0, 20.2, w))
        e.update({"squint": 0.7 * (1 - ss(GRAB, 20.1, w)) * (1 - j), "wide": 0.9 * j, "smile": 0.0})
    elif k in "FGK":
        j = ss(STUCK, STUCK + 0.08, w) * (1 - ss(15.70, 15.76, w))          # he looks at the hand that will not come; and pulls
        e.update({"squint": 0.8 * (1 - j) * (1 - ss(SHUT + 0.1, SHUT + 0.4, w)), "wide": 0.8 * j})
    st["cube"].update({"loc": GONE, "held": 0.0, "static": 0.0, "shut": 1.0, "glow": 0.0, "quat": Quaternion(), "head_quat": None})
    st["fx"].update({"fog": 0.006, "motes": False, "debris": 0.0, "key": 0.25 if k in VOID else 0.35, "shutter": 0.35})
    L = []
    g = patch_p(w)
    if k == "A":
        L = [{"loc": g + Vector((-2.2, -1.6, 0.9)), "to": g, "energy": 60, "color": "#FFF0DC", "size": 1.4}]
    elif k == "B":
        c = EDGE - Z * 1.6
        L = [{"loc": c + Vector((-3.4, -2.2, 1.6)), "to": c, "energy": 120, "color": "#FFF0DC", "size": 2.0}]
    elif k == "C":                                           # the day behind him, a soft front light from under, violet from the side
        eye = lens_c(w)
        L = [{"loc": g + Vector((0.4, 1.5, 3.6)), "to": g, "energy": 200, "color": "#CFE4FF", "size": 1.6},
             {"loc": eye + Vector((-1.2, 0.0, 0.5)), "to": g, "energy": 42, "color": "#FFF1E2", "size": 1.4},
             {"loc": g + Vector((2.6, -0.4, -0.8)), "to": g, "energy": 70, "color": "#A24DFF", "size": 1.4}]
    elif k == "D":
        g = limp(w).lerp(patch_p(w) + Vector((0.4, 0, -1.0)), ss(CATCH - 0.3, CATCH + 0.2, w))
        L = [{"loc": g + Vector((-0.8, 1.2, 4.4)), "to": g, "energy": 260, "color": "#CFE4FF", "size": 1.6},
             {"loc": g + Vector((-2.8, -2.8, 1.0)), "to": g, "energy": 230, "color": "#FFEBD6", "size": 2.0},
             {"loc": g + Vector((3.0, -0.6, -1.4)), "to": g, "energy": 110, "color": "#A24DFF", "size": 1.8}]
    elif k == "E":
        c = g + Vector((0.3, 0, -0.8))
        L = [{"loc": c + Vector((0.6, 2.2, 3.6)), "to": c, "energy": 330, "color": "#CFE4FF", "size": 1.4},
             {"loc": c + Vector((-1.9, -2.8, -0.6)), "to": c, "energy": 190, "color": "#FFEBD6", "size": 2.0},
             {"loc": c + Vector((2.8, -0.6, -1.4)), "to": c, "energy": 120, "color": "#A24DFF", "size": 1.8}]
    elif k == "F":
        L = [{"loc": g + Vector((1.2, 2.6, -2.2)), "to": g - Z * 0.6, "energy": 70, "color": "#D9CCFF", "size": 1.6}]
    elif k == "G":
        L = [{"loc": EYE + Vector((0.3, -0.6, 4.4)), "to": g - Z * 0.4, "energy": 95, "color": "#FFF4E6", "size": 1.8}]
    elif k == "K":
        L = [{"loc": g + Vector((1.6, -3.2, 0.2)), "to": g - Z, "energy": 70, "color": "#FFF0DC", "size": 2.0}]
    elif k in "HJ":
        c, f = g + Vector((0, 0, -0.8)), rz(heading(w)) @ Vector((0, -1, 0))
        L = [{"loc": c + f * 3.6 + Z * 1.4 + f.cross(Z) * 1.8, "to": c, "energy": 150, "color": "#FFF0DC", "size": 2.4}]
    elif k == "I":
        c = Vector((2.62, -26.14, 10.44))
        L = [{"loc": c + Vector((-2.0, 0.9, 0.7)), "to": c, "energy": 46, "color": "#FFF0DC", "size": 1.4}]
    elif k == "T":
        c = LAND + Z * 1.4
        L = [{"loc": c + Vector((-2.6, -4.2, 2.0)), "to": c, "energy": 170, "color": "#FFF0DC", "size": 2.6}, {"loc": c + Vector((3.0, 2.6, 2.6)), "to": c, "energy": 120, "color": "#FFE2B0", "size": 1.8}]
    st["lamps"] = L
    wd, lk = st["world"], st["look"]
    if k in DAY:
        wd.update({"R": 1e5, "band": 4.0, "done": True})
        lk.update({"clean": True})
    if k == "B":
        lk["dark"] = ss(WC - 0.25, WC - 0.03, w)
    if k == "C":
        lk["dark"] = 1 - ss(WC, WC + 0.35, w)


# ------------------------------------------------------------------ what this file brings
def build(E, L):
    import ep10_p13_patch as P13
    if not hasattr(E, "arms"):
        P13._arms(E)
    m = bpy.data.materials.new("rescue_day")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, K = nt.nodes.new, nt.links.new

    def op(kind, a, b=None):
        n = N("ShaderNodeMath")
        n.operation = kind
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            elif x is not None:
                K(x, n.inputs[i])
        return n.outputs[0]

    def mixc(f, a, b):
        n = N("ShaderNodeMix")
        n.data_type = "RGBA"
        K(f, n.inputs[0])
        for i, x in ((6, a), (7, b)):
            if isinstance(x, tuple):
                n.inputs[i].default_value = x
            else:
                K(x, n.inputs[i])
        return n.outputs[2]
    L["day_k"] = N("ShaderNodeValue")
    R = L["day_k"].outputs[0]
    tc, sp = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ")
    K(tc.outputs["Object"], sp.inputs[0])
    bx, by = (op("MULTIPLY", op("ADD", op("FLOOR", op("MULTIPLY", sp.outputs[i], 2.0)), 0.5), 0.5) for i in (0, 1))
    cb, wn, cl = N("ShaderNodeCombineXYZ"), N("ShaderNodeTexWhiteNoise"), N("ShaderNodeTexNoise")
    K(bx, cb.inputs[0]); K(by, cb.inputs[1])
    K(cb.outputs[0], wn.inputs["Vector"]); K(cb.outputs[0], cl.inputs["Vector"])
    cl.inputs["Scale"].default_value = 0.45
    cl2 = N("ShaderNodeTexNoise")
    K(cb.outputs[0], cl2.inputs["Vector"])
    cl2.inputs["Scale"].default_value = 0.30
    L["day_real"] = N("ShaderNodeValue")                     # 0: the ring as he fell through it; 1: the opening as F shows it
    real = L["day_real"].outputs[0]
    rnd = op("SQRT", op("ADD", op("MULTIPLY", bx, bx), op("MULTIPLY", by, by)))
    sqr = op("MAXIMUM", op("ABSOLUTE", op("MULTIPLY", bx, 1.12)), op("ABSOLUTE", by))
    rad = op("ADD", op("MULTIPLY", rnd, op("SUBTRACT", 1.0, real)), op("MULTIPLY", op("ADD", op("MULTIPLY", sqr, 0.85), op("MULTIPLY", rnd, 0.22)), real))
    ang = op("ARCTAN2", by, bx)
    rr = op("SUBTRACT", op("ADD", rad, op("ADD", op("MULTIPLY", wn.outputs["Value"], 0.55), op("MULTIPLY", op("SINE", op("MULTIPLY", ang, 3.0)), 0.18))), R)    # metres outside the edge
    sky = mixc(op("GREATER_THAN", cl.outputs[0], 0.60), (0.13, 0.38, 0.95, 1), (0.92, 0.96, 1.0, 1))
    gold, dark = (1.0, 0.42, 0.06, 1), (0.05, 0.012, 0.13, 1)
    violet = (0.42, 0.06, 0.62, 1)
    sky = mixc(real, sky, mixc(op("GREATER_THAN", cl2.outputs[0], 0.60), (0.15, 0.42, 0.95, 1), (0.75, 0.82, 0.90, 1)))
    gold = mixc(real, gold, (0.20, 0.045, 0.05, 1))
    violet = mixc(real, violet, (0.62, 0.12, 0.36, 1))
    col = mixc(op("GREATER_THAN", rr, 0.0), sky, mixc(op("GREATER_THAN", rr, 0.55), gold, mixc(op("GREATER_THAN", rr, 1.25), violet, mixc(op("GREATER_THAN", rr, 2.2), (0.12, 0.02, 0.28, 1), dark))))
    st_ = op("ADD", 0.10, op("ADD", op("MULTIPLY", op("LESS_THAN", rr, 0.0), 0.15), op("MULTIPLY", op("LESS_THAN", rr, 1.25), 0.9)))
    out, em = N("ShaderNodeOutputMaterial"), N("ShaderNodeEmission")
    K(col, em.inputs["Color"]); K(st_, em.inputs["Strength"]); K(em.outputs[0], out.inputs[0])
    me = bpy.data.meshes.new("rescue_day")
    s = 26.0
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    ob = L["day"] = bpy.data.objects.new("rescue_day", me)
    ob.location = (AX.x, AX.y, 1.0)
    ob.visible_shadow = False
    E.sc.collection.objects.link(ob)
    L["all"].append(ob)
    jm, L["jet_e"] = B._emit("rescue_jet", (0.10, 0.62, 1.0), 7.0)
    dm, _ = B._emit("rescue_dust", (0.55, 0.35, 1.0), 0.8)
    r = random.Random(23)
    soil = {n: next(m for m in E.W.terrain.data.materials if m and m.name.startswith(n)) for n in ("w_grass_top", "w_grass_side", "w_dirt")}

    def many(n, tag, mat):
        q = B._cube(tag)
        q.materials.append(mat)
        obs = [B._ob(E, f"{tag}_{i}", q, None) for i in range(n)]
        L["all"].extend(obs)
        return obs
    L["jets"] = [(o, i / 34, r.uniform(0, 6.283), r.uniform(0.75, 1.25)) for i, o in enumerate(many(34, "rescue_jet", jm))]
    L["crumbs"] = [(o, r.uniform(0, 6.283), r.uniform(0.6, 2.6), r.uniform(1.4, 4.2), r.uniform(0.05, 0.15)) for o in many(200, "rescue_crumb", soil["w_dirt"])]
    L["rush"] = [(o, r.uniform(0, 6.283), r.uniform(2.2, 8.0), r.random(), r.uniform(0.010, 0.022)) for o in many(110, "rescue_dust", dm)]
    # a block of the ground: its top at 0
    me = bpy.data.meshes.new("rescue_block")
    a, z0 = 0.499, -1.0
    P = [(-a, -a, z0), (a, -a, z0), (a, a, z0), (-a, a, z0), (-a, -a, 0), (a, -a, 0), (a, a, 0), (-a, a, 0)]
    me.from_pydata(P, [], [(4, 5, 6, 7), (3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    for q in ("w_grass_top", "w_dirt", "w_grass_side"):
        me.materials.append(soil[q])
    uv = me.uv_layers.new(name="UVMap")
    for f in me.polygons:
        f.material_index = (0, 1, 2, 2, 2, 2)[f.index]
        for l, c in zip(f.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[l].uv = c
    at = me.attributes.new("restore_f", "FLOAT", "FACE")
    for i in range(6):
        at.data[i].value = 1.0
    L["lid"] = [B._ob(E, f"rescue_block_{i}", me, None) for i in range(130)]
    L["all"].extend(L["lid"])
    ld = bpy.data.lights.new("rescue_jet_light", "POINT")
    ld.color, ld.shadow_soft_size = (0.25, 0.75, 1.0), 0.25
    g = L["jet_light"] = bpy.data.objects.new("rescue_jet_light", ld)
    g.visible_camera = False
    E.sc.collection.objects.link(g)
    L["all"].append(g)


def quiet(E):
    """Nothing of this file in the pictures of the others."""
    import ep10_p13_patch as P13
    L = E.leap
    for key in ("jets", "crumbs", "rush"):
        for it in L[key]:
            it[0].hide_render = True
    for ob in L["lid"]:
        ob.hide_render = True
    L["day"].hide_render = L["jet_light"].hide_render = True
    for side in ("l", "r"):
        P13.arm_hide(E, side, True)
        E.Pt.fins[side].scale = (1, 1, 1)
    E.Pt.root.rotation_mode = "XYZ"


def before(E, v):
    Q.place_world(E, True)
    E.cell.scale, E.cell_head.scale = E.light_own[0] * 1.0, E.light_own[1] * 1.0


# ------------------------------------------------------------------ the arms
def unfold(w):
    return lin(UNFOLD, UNFOLD + UNFOLD_L, w)


def flash(w):
    return math.sin(math.pi * lin(0.90, 1.0, unfold(w)))


THICK = {"s0": 1.45, "s1": 1.45, "s2": 1.45, "f0": 1.5, "f1": 1.5, "hand": 1.3, "socket": 1.15}


def arm(E, side, m, target, k, grip, sparks=True, high=0.0):
    """One arm to `target` (his own frame). Stouter than in the Short: they have to carry a man.
    high: how far the elbow is held up over the arm (a hand that swings past its own side would flip it over)."""
    import ep10_p13_patch as P13
    El, H = P13.ik(P13.SHOULDER[side], target, P13.OUTV[side].lerp(Vector((0, 0, 1)), high))
    P13.chain(E, side, m, El, H, k, grip=grip, sparks=sparks)
    if k <= 0:
        return
    A = E.arms[side]
    for q, f in THICK.items():
        s = A[q].scale
        A[q].scale = (s[0] * f, s[1] * f, s[2] * (f if q == "hand" else 1.0))
    for j in A["j"]:
        j.scale = [x * 1.4 for x in j.scale]
    for j in A["fingers"]:
        j.scale = (j.scale[0] * 1.35, j.scale[1] * 1.35, j.scale[2] * 1.25)


def reach(target, side):
    """No further than the arm is long."""
    import ep10_p13_patch as P13
    s = P13.SHOULDER[side]
    d = target - s
    return s + d.normalized() * min(d.length, 2 * P13.SEG * 0.985)


def thrust(w):
    """How hard he burns: on the dive, and with all he has against the weight."""
    if w < TIP:
        return 0.05
    return flow(w, [(TIP, 0.5), (2.7, 1.0), (WC, 0.35), (SWOOP, 0.35), (WD, 0.8), (9.2, 0.5), (TAUT, 0.9), (9.9, 1.8), (10.6, 1.35), (11.3, 1.5), (WF, 2.0), (STUCK, 1.4), (15.75, 2.3), (SHUT, 1.8), (WH, 1.6), (19.3, 1.1), (GRAB, 0.9), (20.0, 1.8), (WI, 1.2), (WJ, 1.5), (WT, 1.4), (TOUCH, 0.9), (26.6, 0.35), (27.5, 0.12)])


def wrist(E, h=0.0):
    """The end of his raised arm, on his body as it is posed now: that is where the hand closes."""
    A = E.N.arms["sr"]
    if not hasattr(E, "wrist"):
        inv, P = A.matrix_world.inverted(), []
        for ch in [A] + list(A.children_recursive):
            if ch.type == "MESH" and not ch.name.startswith(("light_", "leap", "cell")):
                P += [inv @ (ch.matrix_world @ Vector(b)) for b in ch.bound_box]
        lo, hi = (Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max))
        E.wrist = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + 0.17 * (hi.z - lo.z)))
        print("RESCUE arm", [round(x, 2) for x in (*lo, *hi)], flush=True)
    return A.matrix_world @ E.wrist + rz(h) @ Vector((-0.03, -0.29, 0.0))         # (every lens is on that side: the hand lies round it in full view; turned with him, or it lets go when he faces out)


# The blocks the hole takes at RH, measured once on the cut ground, from the rim in; the two in the middle last of all.
CELLS = [(4.5, -3), (3.5, -4), (2.5, 4), (3.5, -3), (-1.5, 4), (-0.5, 4), (-3.5, -3), (-4.5, -2), (3.5, 3), (-4.5, 1), (0.5, 4), (4.5, -2), (-0.5, -4), (-4.5,
         -1), (1.5, 3), (3.5, 0), (3.5, 1), (0.5, -3), (-2.5, -3), (-4.5, 0), (2.5, -3), (-3.5, -2), (2.5, 3), (3.5, 2), (4.5, -1), (-3.5, 2), (-2.5, 3), (3.5,
         -2), (0.5, 3), (-3.5, 1), (1.5, -3), (-1.5, -3), (3.5, -1), (-1.5, 3), (-0.5, 3), (-2.5, 2), (-0.5, -3), (-3.5, 0), (-3.5, -1), (2.5, -2), (2.5, 2),
         (-2.5, -2), (-1.5, 2), (1.5, 2), (-2.5, 1), (0.5, 2), (-1.5, -2), (2.5, 1), (-2.5, -1), (-0.5, 2), (-0.5, -2), (1.5, -2), (2.5, -1), (2.5, 0), (0.5,
         -2), (-2.5, 0), (-1.5, -1), (1.5, 1), (-1.5, 1), (1.5, -1), (-1.5, 0), (-0.5, 1), (0.5, 1), (1.5, 0), (-0.5, -1), (0.5, -1), (0.5, 0), (-0.5, 0)]


def locks():
    """When each comes back: faster and faster; the six round him while he sticks; and the two under his shoes."""
    n = len(CELLS) - 8
    return ([(q, mix(12.30, 15.26, (i / (n - 1)) ** 0.95)) for i, q in enumerate(CELLS[:n])]
            + [(q, 15.36 + 0.115 * i) for i, q in enumerate(CELLS[n:-2])] + [(CELLS[-2], SHUT - 0.10), (CELLS[-1], SHUT)])


LOCKS = locks()


def rise(s, last=False):
    """A block from the dark up into its place (s: seconds from its lock): fast, a hard stop, a hand too high, and down."""
    if last:                                                 # (the two under his shoes: seen coming, and they slam)
        return -5.0 * (-s / 0.42) if s < 0 else 0.30 * math.exp(-s / 0.07) * abs(math.cos(s * 26))
    if s < 0:
        return -5.0 * (-s / 0.26)
    return 0.09 * math.exp(-s / 0.05) * math.cos(s * 30)


def hair(E):
    """The top of Steve's head, a little back: where the hand has him."""
    S = E.S
    b = S.arm.pose.bones["Head"]
    M = S.holder.matrix_world @ S.arm.matrix_world
    a, z = M @ b.head, M @ b.tail
    return a + (z - a).normalized() * 0.50


def matt(E):
    """His hair keeps its colour at a flat angle (the lamp behind him burned its top white)."""
    if hasattr(E, "matt"):
        return
    E.matt = [m for m in bpy.data.materials if m.use_nodes and "hair" in m.name.lower()]
    print("HAIR", [m.name for m in E.matt], flush=True)
    for m in E.matt:
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Specular IOR Level"].default_value, n.inputs["Roughness"].default_value = 0.0, 1.0


def steve_at(E, w, m, inv):
    """He hangs from the plank by his hand; then from Patch's by the hair; then he stands."""
    import ep10_p6_fall as P6
    S = E.S
    if w < GRAB:
        d = EDGE - P6._steve_hand(S, "sr")
        if w < WC:                                           # he comes down past the edge; the hand holds; the weight, once
            e = w - PLANK
            d = d + (Vector((0.10, 0, 1.0)) * (0.75 * (-e / (PLANK - WB)) ** 1.3) if e < 0 else Z * -0.10 * math.exp(-e / 0.16) * math.sin(e * 17))
        if w >= SLIP:
            if "steve_slip" not in E.leap:
                E.leap["steve_slip"] = None
            d = d - Z * 4.9 * (w - SLIP) ** 2
        S.holder.location = S.holder.location + d
    elif w < TOUCH or w < WT:
        at = m @ reach(inv @ (m.translation + rz(heading(w)) @ carry("l", w)), "l")
        e = w - GRAB                                         # he goes on falling into the hand; the arm runs out, gives, and has him
        at = at + (Vector((0.085, 0.155, 0.40)) * (1 - e / 0.20) ** 1.1 if e < 0.20 else Z * -0.12 * math.exp(-(e - 0.20) / 0.16) * math.sin((e - 0.20) * 15) if w < WI else Vector())
        S.holder.location = S.holder.location + (at - hair(E))
        if w >= WT:
            S.holder.location = (LAND.x - 1.20, LAND.y, max(LAND.z, S.holder.location.z))
    else:
        S.holder.location = (LAND.x - 1.20, LAND.y, LAND.z)
    bpy.context.view_layer.update()


def effects(E, t):
    import ep10_p13_patch as P13
    v, L = t - B.T0, E.leap
    w, k = v - V0, shot(v)
    matt(E)
    eye = E.cam.matrix_world.translation
    Q.effects(E, B.T0 + (Q.END - 0.01 if k in DAY else Q.VK - 0.01))        # the set, as the shots before left it: outside, or in the well
    for it in L["piece_r"]:
        it[0].hide_render = True
    for ob in (E.cell, E.cell_head, E.cell_glow):
        ob.hide_render = True
    if k in DAY:
        Q.glass(E, True)
        shut = w > SHUT + 0.10
        Q.hole(E, eye_r(w) if k in "AB" else RH if k in "FGK" and not shut else None, v, shut=True, burn=float(k in "AB"))
        Q.wall_top(k in "KT")
        Q.his_sun(E, mix(0.30, 0.06, ss(0, 4.2, w)) if k in "AB" else None)
        for ob in E.light_ground + L.get("tufts", []):
            ob.hide_render = False
        for ob, *_ in L["storm"]:
            if k in "FGK" and ((ob.location - eye).length < 3.2 or (ob.location - EYE).xy.length < 1.6):
                ob.hide_render = True
    else:
        for ob in L["clouds"]:
            ob.hide_render = (ob.location - eye).length < 1.9 * max(ob.scale) or ob.name.startswith("leap_bank")
            if k == "E" and not ob.hide_render:              # nothing between us and the last of the day
                ray = Vector((AX.x, AX.y + 17.0, 1.0)) - eye
                x = max(0.0, min(1.0, (ob.location - eye).dot(ray) / ray.length_squared))
                ob.hide_render = (ob.location - eye - ray * x).length < 1.5 * max(ob.scale) + 11.0 * x
    L["day"].hide_render = k not in VOID
    L["day"].location = (AX.x, AX.y + (17.0 if k == "E" else 0.0), 1.0)        # (E looks up past them: it stands behind them there)
    L["day_k"].outputs[0].default_value = day(w) if k != "E" else math.ceil(mix(5.6, 3.3, lin(WE, WF, w)) * 4) / 4
    L["day"].scale = (2, 2, 1) if k == "E" else (1, 1, 1)    # (its blocks a metre wide, as the real ones)
    L["day_real"].outputs[0].default_value = float(k == "E")
    # the earth closes
    if k in "FGK":
        C = LOCKS
        for ob, (q, at) in zip(L["lid"], C):
            s, last = w - at, at > SHUT - 0.2
            ob.hide_render = s < (-0.42 if last else -0.26)
            if not ob.hide_render:
                ob.location = EYE + Vector((q[0], q[1], rise(s, last) - 0.002))
                ob.rotation_quaternion = Quaternion()
                ob.scale = (1, 1, 1)
        if k in "GK":
            for i, (ob, a, sp, up, sz) in enumerate(L["crumbs"]):               # what each one throws up
                j = len(C) - 1 - (i // 3) if i < 130 else len(C) - 1 - i % 2
                q, at = C[j]
                e = w - at
                f = 1.0 if i < 130 else 2.1
                ob.hide_render = not 0 <= e < 0.9
                if ob.hide_render:
                    continue
                z = up * 0.75 * f ** 0.5 * e - 4.9 * e * e
                ob.location = EYE + Vector((q[0] + math.cos(a) * (0.5 + sp * f * e * 0.8), q[1] + math.sin(a) * (0.5 + sp * f * e * 0.8), max(z, 0.02) + 0.03))
                ob.scale = (sz * 0.8 * (1 - ss(0.6, 0.9, e)),) * 3
                ob.rotation_quaternion = Quaternion((math.cos(a), math.sin(a), 0.4), (6 * e if z > 0.02 else 0) + a)
    # Patch
    root = E.Pt.root
    root.rotation_mode = "QUATERNION"
    root.rotation_quaternion, root.location = patch_q(w), patch_p(w)
    bpy.context.view_layer.update()
    m = root.matrix_world.copy()
    inv = m.inverted()
    hold, hd = None, heading(w) if w >= WH else 0.0
    if held(w):                                              # the Noob hangs exactly from the hand
        hold = m @ reach(inv @ (m.translation + (flow(w, HANG) if w < WH else rz(heading(w)) @ carry("r", w))), "r")
        a = ss(CATCH - 0.04, CATCH + 0.20, w)
        E.N.root.location = E.N.root.location + (hold - wrist(E, hd)) * a
        if w >= WT:                                          # his feet find the grass, and he stays where he stands
            E.N.root.location = (LAND.x + 0.84, LAND.y, max(LAND.z, E.N.root.location.z) if w < TOUCH else LAND.z)
        bpy.context.view_layer.update()
    if w >= WH or k == "B":
        steve_at(E, w, m, inv)
    ka = unfold(w) if w >= WC else 0.0
    E.joint_mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4.0 + 22.0 * flash(w)
    if ka <= 0:
        for side in ("l", "r"):
            arm(E, side, m, P13.REST[side], 0.0, 0.0)
    else:
        test = math.sin(math.pi * lin(7.28, 7.66, w))
        for side, sx in (("r", 1.0), ("l", -1.0)):
            wide = Vector((0.98 * sx, -0.42, -0.30 + 0.05 * math.sin(w * 2.0 + sx)))
            tgt = P13.REST[side].lerp(wide, ss(0.45, 0.95, ka))
            tgt = tgt.lerp(Vector((0.42 * sx, -0.95, -0.35)), ss(SWOOP - 0.05, SWOOP + 0.35, w))
            grip = 0.85 * test
            if side == "r" and w >= WD:
                s = inv @ wrist(E)
                tgt = Vector((0.55, -0.80, -0.35)).lerp(reach(s, "r"), ss(8.55, CATCH, w))
                grip = 1.0 * ss(CATCH - 0.07, CATCH + 0.02, w)
            if side == "l" and w >= WD:                      # the other one: out for balance, then up to the light
                up = inv @ (m.translation + Vector((-0.30, -0.42, 1.05)))
                tgt = flow(w, [(WD, Vector((-0.75, -0.65, -0.1))), (CATCH, Vector((-0.95, -0.35, 0.15))), (9.75, Vector((-0.92, -0.10, 0.62))), (10.5, Vector((-0.95, -0.25, 0.25)))]).lerp(up, ss(10.95, 11.55, w))
                tgt = tgt.lerp(Vector((-0.92, -0.3, 0.15)), ss(OUT_AT + 0.02, OUT_AT + 0.2, w))
                two = inv @ (wrist(E) + Vector((-0.17, 0.14, 0.12)))              # stuck: he takes him with the other one too, and pulls
                tgt = tgt.lerp(reach(two, "l"), ss(15.58, 15.72, w) * (1 - ss(16.65, 16.95, w)))
            if w >= WH:
                wide = Vector((0.80 * sx, -0.45, 0.30))
                if side == "r":
                    on = 1 - ss(LET_N, LET_N + 0.4, w)
                    tgt, grip = wide.lerp(inv @ wrist(E, hd), on), on
                else:
                    on = ss(SLIP - 0.12, GRAB, w) * (1 - ss(LET_S, LET_S + 0.4, w))
                    tgt, grip = (Vector((-0.80, -0.5, -0.25)).lerp(Vector((-0.92, -0.25, 0.42)), ss(18.75, 19.2, w)) if w < GRAB else wide).lerp(inv @ hair(E), on), ss(GRAB - 0.05, GRAB + 0.02, w) * (1 - ss(LET_S, LET_S + 0.15, w))
                if w >= FOLD:
                    tgt = tgt.lerp(P13.REST[side], ss(FOLD + 0.2, FOLD + 0.9, w))
                    if w >= FOLD + 1.0:
                        P13.chain(E, side, m, *P13.rest_pose(side), 0.0)
                        continue
                    ka = min(ka, 1 - lin(FOLD + 0.15, FOLD + 1.0, w))
            arm(E, side, m, reach(tgt, side), ka, grip, w < UNFOLD + UNFOLD_L, high=ss(18.6, 19.2, w) * (1 - ss(19.5, 19.66, w)) if side == "l" else 0.0)      # (their clock stops with the arms: left on, the last ones hang there)
    # the flame: one, short, under him, and away from whoever hangs there
    lev = thrust(w)
    down = (m.to_3x3() @ Vector((0, 0, -1))).normalized()
    if w >= WH:
        down = (rz(heading(w)) @ Vector((0, 0.55, -0.85))).normalized()
    elif w >= WD:                                            # (diving, it is behind him; then it turns under him and brakes)
        dive = (down * 0.3 + Vector((-0.45, 0.25, 0.85))).normalized()
        down = down.lerp(Vector((-0.42, 0.72, -0.55)), ss(CATCH, 9.7, w)).normalized()
        u = ss(CATCH - 0.06, TAUT + 0.02, w)
        if u < 1:
            down = dive.lerp(Vector((-0.9, 0.5, 0.1)), min(1, 2 * u)).lerp(down, max(0, 2 * u - 1)).normalized()
    vent = m.translation + down * 0.23
    sd = down.orthogonal().normalized()
    for ob, ph, a, sp in L["jets"]:
        x = (ph + w * 2.6 * sp) % 1.0
        ob.hide_render = lev < 0.1
        if ob.hide_render:
            continue
        rr = 0.085 * (1 - x) ** 0.8
        p = vent + (Quaternion(down, a + 2 * w) @ sd) * rr + down * (0.42 * min(lev, 1.0 if CATCH < w < 16.8 else 2.0) * x)
        ob.location, ob.rotation_quaternion = p, root.rotation_quaternion
        ob.scale = (0.085 * (1 - x) ** 0.7 * min(1.15, 0.55 + 0.4 * lev),) * 3
    L["jet_light"].hide_render = lev < 0.1
    L["jet_light"].location = vent + down * 0.25
    L["jet_light"].data.energy = 26 * lev * (1.0 if k in VOID else 0.6 if k == "F" else 1.6 if k == "G" else 0.05 if k == "B" else 0.5 if vent.z > EYE.z else 0.0)
    # the well rushing by
    c = limp(w) if w < CATCH else patch_p(w)
    vz = abs((patch_p(w).z - patch_p(w - 0.02).z) / 0.02) if w > CATCH + 0.02 else 4.6 if w < WD else 8.0      # (looking back: ahead may be past a cut)
    for ob, a, d, ph, sz in L["rush"]:
        ob.hide_render = k not in VOID
        if ob.hide_render:
            continue
        z = (ph * 26 - c.z * 1.7) % 26 - 13
        p = Vector((AX.x + math.cos(a) * d, AX.y + math.sin(a) * d, c.z + z))
        B._streak(ob, p, Z, sz, 3 + 2.0 * vz)
        ray = c - eye
        at = (p - eye).dot(ray) / ray.length_squared
        if (p - eye).length < 2.0 or (0 < at < 1.05 and (p - eye - ray * at).length < 1.3):
            ob.hide_render = True


def glow(E, path, v):
    """The light in the air: the day coming down the well, his flame, the dark closing in."""
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    from PIL import Image
    w, k = v - V0, shot(v)
    a = np.asarray(Image.open(path).convert("RGB"), np.float32) / 255
    h, W = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:W].astype(np.float32)

    def at(p):
        q = world_to_camera_view(E.sc, E.cam, p)
        return (q.x * W, (1 - q.y) * h, E.cam.data.lens / 36 * W / q.z) if q.z > 0.2 else None

    def add(g, col):
        nonlocal a
        a = 1 - (1 - a) * (1 - np.clip(g[..., None] * np.array(col, np.float32), 0, 1))
    z = at(E.leap["day"].location if k in VOID else EYE)
    if k in "CDF" and z:                                     # shafts of it, down past them
        cx, cy, R = z
        r, th = np.hypot(xx - cx, yy - cy) / h, np.arctan2(yy - cy, xx - cx)
        beam = np.zeros_like(r)
        for f, sp, ph in ((7, 0.3, 0.0), (12, -0.4, 1.7), (19, 0.5, 0.6)):
            beam += np.clip(np.sin(th * f + sp * w + ph), 0, 1) ** 5
        if k == "F":
            beam *= 0.35
        size = max(0.03, (day(w) if k in VOID else 2.4) * R / h)
        add(0.42 * np.exp(-r / (0.10 + 0.9 * size)) + 0.20 * beam * np.exp(-r / 0.8) * np.clip(r / size, 0, 1), (0.62, 0.80, 1.0))
    if thrust(w) > 0.1 and not (k == "K" and patch_p(w).z < EYE.z + 0.45):
        z = at(E.leap["jet_light"].location)
        if z:
            r = np.hypot(xx - z[0], yy - z[1]) / z[2]
            add((0.30 if k in VOID else 0.05 if k in "FB" else 0.16) * min(1.8, thrust(w)) * np.exp(-(r / 0.32) ** 2) + 0.05 * thrust(w) * np.exp(-r / 0.7), (0.35, 0.80, 1.0))
    if k == "K" and w < FREE:                                # his light, coming up out of the gap before he does
        z = at(EYE + Z * 0.2)
        if z:
            r = np.hypot((xx - z[0]), (yy - z[1]) * 0.8) / z[2]
            add(0.20 * (1 - ss(OUT_AT, STUCK, w)) * np.exp(-(r / 0.75) ** 2), (0.45, 0.85, 1.0))
    if k == "E":                                             # the dark comes up after them
        s = ss(WE + 0.3, WF, w)
        edge = h * (1.24 - 0.24 * s) + h * 0.03 * np.sin(xx / W * 17 + w * 3) + h * 0.02 * np.sin(xx / W * 41 - w * 4)
        d = np.clip((yy - edge) / (0.26 * h) + 0.5, 0, 1)[..., None]
        a = a * (1 - 0.94 * d) + d * 0.94 * np.array([0.030, 0.0, 0.06], np.float32)
    if E.st["look"].get("dark"):
        a = a * (1 - E.st["look"]["dark"])
    Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(path)
