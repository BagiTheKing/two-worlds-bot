"""Finale 5/5, the rescue: it picks up on the very frame finale4/5 ends (leap_light.py), in the same world, on the same clock.
w = v - 45: the seconds of 5/5.

A  0.00 Patch over the edge, Steve beside him: he looks down at the void closing, and up: "I will not allow this."
B  2.60 straight down behind him, through the ring as it closes
C  4.50 inside, from under the Noob: limp, falling at us; the daylight above him shrinks; one small blue star comes down out of it
D  7.20 beside them: the arms unfold, he reaches: he misses him by a hand; the Noob rolls away into the dark
E  9.40 the lunge; the claws close on the back of his shirt; the jerk; it still drags them down; almost no light left
F 11.90 the climb, straight at us, the dark coming up under them
G 14.20 from below: a slit of day, and they go for it
H 15.30 outside, over the ring: they burst out of it as it slams shut, and up into the sun
I 17.30 behind Steve on the ledge: nothing; then they come up in front of him, and come down on the planks
J 19.60 the Noob on his back in the grass, Steve on his knees beside him: is he...?
K 22.40 his face; his eyes open

leap.py hands every picture from v = 45 on to this file."""
import math
import random

import bpy
from mathutils import Quaternion, Vector

import leap as B
import leap_light as Q
from leap import Z, keys, lie, lin, mix, shake, ss

V0 = 45.0
WB, WC, WD, WE, WF, WG, WH, WI, WJ, WK, END = 2.60, 4.50, 7.20, 9.40, 11.90, 14.20, 15.30, 17.30, 19.60, 22.40, 25.60
CUTS = [V0 + x for x in (0.0, WB, WC, WD, WE, WF, WG, WH, WI, WJ, WK)]
SAY = {"patch_allow": 0.60}
TIP, MISS, CATCH, SHUT, TAUT = 2.30, 8.62, 9.95, 15.95, 10.30             # he tips over; the claw closes on air; on the shirt; the void is shut
VOID, OUT = "CDEFG", "ABHIJK"
AX = Q.AXIS
EYE = Q.EYE
LEDGE = Q.LEDGE
DECK = Vector((7.10, -27.10, 11.0))                          # where the Noob comes down
GRIP = Vector((0.0, -0.36, -1.02))                           # the shirt in Patch's claws, in his own frame (each claw 0.26 to its side)


def shot(v):
    w = v - V0
    return "ABCDEFGHIJK"[sum(w >= x - 1e-6 for x in (WB, WC, WD, WE, WF, WG, WH, WI, WJ, WK))]


# ------------------------------------------------------------------ the ring of day
def day(w):
    """Its radius, seen from inside."""
    return keys(w, [(4.4, 6.0), (7.2, 4.6), (9.4, 3.3), (11.9, 2.3), (14.2, 1.7), (15.3, 1.15)])


def eye_r(w):
    """And from outside (in metres)."""
    return keys(w, [(0.0, Q.R1), (2.6, 8.3), (4.5, 4.4)]) if w < WC else mix(3.4, 0.0, ss(WH + 0.12, SHUT, w) ** 1.5)


# ------------------------------------------------------------------ where they are
def limp(w):
    """The Noob's chest, falling free in the void."""
    s = w - WC
    return AX + Vector((0.25 * math.sin(0.9 * s), 0.20 * math.sin(0.7 * s + 1), -13.0 - 4.6 * s))


ROLL = [(WC, 0.0), (WD, 0.55), (MISS, 0.95), (WE, 1.9), (CATCH, 2.2)]


def noob_q(w):
    """Face down, limp, turning over slowly; the miss sets him rolling."""
    k = keys(w, ROLL)
    if w < WD:                                               # seen from below: his face to us
        return lie((math.cos(0.4 + k), math.sin(0.4 + k), 0.10), (0.12 * math.sin(w * 1.3), -0.22, -1))
    tilt = 0.25 * math.sin(w * 2.0)
    return lie((-math.cos(0.5 * (k - 0.55)), math.sin(0.5 * (k - 0.55)) * 0.5, 0.18 + tilt * 0.4), (0.0, -0.75, -0.75))


def patch_q(w):
    if w < WC:
        d = ss(TIP - 0.10, TIP + 0.38, w)
        look = Vector((-0.92, -0.38, mix(0.0, -0.28, ss(0.1, 0.45, w) * (1 - ss(0.62, 0.85, w)))))
        wind = -0.22 * math.sin(math.pi * lin(TIP - 0.42, TIP + 0.02, w))
        a = lie(Vector((0, 0, 1)) + look * wind, look)
        return a.slerp(lie((-0.45, -0.1, -0.75), (-0.62, 0.0, -0.78)), d)
    p, c = patch_p(w), limp(w)
    if w < CATCH + 0.6:
        f = (c - p).normalized()
        dive = lie(Vector((0.55, -0.35, 0.35)) if w > WD else (0.3, -1, 0.1), f)
        return dive.slerp(hang_q(w), ss(CATCH + 0.02, CATCH + 0.50, w))
    return hang_q(w)


def hang_q(w):
    """Upright, his face to the lens side (-y), hauling."""
    s = w - CATCH
    if w >= WI:
        a = ss(18.55, 19.25, w)                              # over the planks, tilted by the weight, spent
        return lie((-0.18 + 0.30 * a, 0.0, 1), (0.95, -0.35 - 0.2 * a, -0.15))
    if w >= WH:
        return lie((0.10, -0.12, 1), (0.25, -1, 0.10))
    shiver = 0.05 * math.sin(w * 37) * (w > CATCH) * (1 - ss(12.0, 13.2, w))
    return lie((0.12 * math.sin(s * 2.4) * math.exp(-max(0, s) / 1.4) + shiver, 0.10, 1), (0.05, -1, mix(-0.28, 0.12, ss(11.7, 12.3, w))))


OFFS = [(WC, Vector((0.7, -0.3, 13.6))), (WD, Vector((0.9, -0.2, 4.6))), (8.30, Vector((0.80, -0.10, 2.55))), (MISS, Vector((0.62, -0.10, 2.22))), (9.12, Vector((0.75, 0.1, 3.05))), (9.62, Vector((0.05, 0.36, 1.70))), (CATCH, Vector((-0.18, 0.42, 1.16)))]
Z1 = limp(CATCH).z + 1.16
LOW = Z1 - 3.3


def dive_eye(w):
    """B: the lens, going over the edge after him."""
    return Vector((1.25, -26.75, 14.6)).lerp(Vector((-5.2, -28.9, -24.0)), lin(WB, WC, w) ** 1.9)


def patch_p(w):
    if w < WC:
        a = Vector((2.35, -25.45, 12.15)) + Z * 0.05 * math.sin(w * 3) + Vector((-0.35, -0.05, 0.12)) * ss(0.7, 2.0, w)
        a += Vector((0.16, 0.05, 0.16)) * math.sin(math.pi * lin(TIP - 0.42, TIP + 0.02, w))
        s = max(0.0, w - TIP)
        z = -2.2 * s - 11.0 * s * s                          # (the ground is 57 m under the ledge)
        k = ss(0.1, 1.7, s)
        p = Vector((mix(a.x - 1.1 * ss(0, 0.5, s), EYE.x, k), mix(a.y - 0.6 * ss(0, 0.5, s), EYE.y, k), a.z + z))
        if w >= WB:                                          # straight down into it, as we see it from over him
            e = dive_eye(w)
            u = lin(e.z, EYE.z, p.z)
            on = e.lerp(EYE, u) + Vector((0.9, 0.35, 0)) * (1 - u) * (1 + 0.4 * math.sin(3 * s))
            p.x, p.y = on.x, on.y
        return p
    if w < CATCH:
        return limp(w) + keys(w, OFFS)
    s = w - CATCH
    x, y = limp(CATCH).x - 0.18, limp(CATCH).y + 0.42
    if w < WH:
        z = Z1 - 4.6 * 0.75 * (1 - math.exp(-s / 0.75)) + 0.10 * (1 - math.exp(-s / 0.75))
        u = max(0.0, w - 11.75)
        z += 5.0 * u ** 1.72
        k = ss(12.0, 14.2, w)
        wob = (1 - k) * 0.10
        return Vector((mix(x, AX.x, k) + wob * math.sin(w * 9), mix(y, AX.y, k), z))
    if w < WI:                                               # out of the ring, up past us
        s = w - WH
        return EYE + Vector((0.5 * s, 0.8 * s, -3.6 + 17.5 * s - 3.6 * s * s))
    up = lin(WI + 0.35, 18.55, w)
    e = 1 - (1 - up) ** 2.4
    a = Vector((1.2, -27.15, 3.0)).lerp(Vector((1.9, -27.15, 14.9)), e)
    d = ss(18.35, 19.35, w)
    p = a.lerp(Vector((DECK.x - 0.2, DECK.y, 13.55)), d) + Z * 0.6 * math.sin(math.pi * d)
    g = ss(19.30, 19.95, w)                                  # he lets go, and comes down himself, spent
    return p.lerp(DECK + Vector((1.55, 0.95, 0.34)), g) + Z * 0.22 * math.exp(-max(0, w - 19.95) / 0.12) * (w > 19.95) * abs(math.sin((w - 19.95) * 16))


# ------------------------------------------------------------------ the lens
def camera_at(v):
    w, k = v - V0, shot(v)
    p = patch_p(w)
    if k == "A":                                             # from over the drop: his face, Steve's behind it; in on "NOT"
        u = ss(0.0, 2.2, w)
        loc = Vector((-0.55, -27.05, 11.55)).lerp(Vector((0.62, -26.45, 11.92)), u) + shake(w, 0.008, 2.0)
        return {"loc": loc, "look": p.lerp(Vector((3.3, -25.9, 12.2)), mix(0.40, 0.10, u)) - Z * 0.03, "lens": 32, "roll": mix(-4, 2, u), "fstop": 3.2, "focus": (p - loc).length}
    if k == "B":                                             # over the edge after him
        s = w - WB
        loc = dive_eye(w) + shake(w, 0.03 + 0.05 * s, 11.0)
        return {"loc": loc, "look": loc.lerp(EYE, 0.3) if s > 0.5 else loc + (EYE - loc) * mix(1.0, 0.3, s / 0.5), "lens": mix(26, 21, ss(0.2, 1.6, s)), "fstop": 9.0, "focus": 12.0, "up": Vector((-0.55 + 0.5 * s, 0.8, 0.0))}
    c = limp(w)
    if k == "C":                                             # under him, falling with him, looking up the well
        u = lin(WC, WD, w)
        loc = c + Vector((mix(0.9, -0.5, u), mix(-1.5, -1.1, u), mix(-3.6, -2.7, u))) + shake(w, 0.014, 6.0)
        return {"loc": loc, "look": c + Vector((mix(0.1, 0.35, u), 0.0, mix(1.0, 1.6, u))), "lens": 23, "fstop": 6.0, "focus": (c - loc).length, "up": Vector((0.35 * math.sin(w), 1, 0.2))}
    if k == "D":
        u = lin(WD, WE, w)
        m = c.lerp(p, 0.5)
        loc = c + Vector((mix(-0.9, 0.7, u), mix(-4.6, -3.7, u), mix(-0.6, 0.5, ss(0, 1, u)))) + shake(w, 0.02, 8.0)
        return {"loc": loc, "look": c.lerp(m, mix(0.92, 0.80, ss(8.6, 9.2, w))) - Z * 0.1, "lens": mix(19, 23, ss(7.3, 8.5, w)), "roll": mix(-9, 8, u), "fstop": 5.0, "focus": (c - loc).length}
    if k == "E":                                             # close: we sink past them as he takes the weight
        s = w - CATCH
        m = c + Z * 0.62 if s < 0 else (c + Z * 0.62).lerp(p - Z * 1.05, ss(0, 0.42, s))
        jolt = 0.12 * math.exp(-max(0, s) / 0.18) * (s >= 0)
        u = ss(WE, WF, w)                                    # (from under him: his face, and the claws coming down behind it out of the day)
        loc = m + Vector((mix(-2.5, -1.7, u), mix(-2.6, -3.0, u), mix(-1.5, -0.75, u))) + shake(w, 0.012 + jolt, 21.0)
        return {"loc": loc, "look": m, "lens": 24, "roll": mix(-10, 3, u), "fstop": 4.0, "focus": (m - loc).length}
    if k == "F":                                             # ahead of them, flying up backwards
        u = lin(WF, WG, w)
        d = mix(3.0, 3.9, ss(0, 0.8, u))
        a = mix(0.42, -0.40, u)
        loc = p + Vector((math.sin(a) * d, -math.cos(a) * d, mix(0.2, 2.3, ss(0, 0.8, u)))) + shake(w, 0.035, 17.0)
        return {"loc": loc, "look": p + Vector((0, 0, -0.80)), "lens": mix(27, 23, u), "roll": mix(6, -7, u), "fstop": 5.0, "focus": (p - Z - loc).length}
    if k == "G":                                             # under them, looking up: they fly from us to the slit
        u = lin(WG, WH, w)
        loc = p + Vector((mix(0.9, 0.3, u), mix(-1.2, -0.5, u), mix(-4.2, -6.5, u))) + shake(w, 0.05, 19.0)
        return {"loc": loc, "look": Vector((AX.x, AX.y, 0)).lerp(p, 0.35), "lens": 24, "fstop": 8.0, "focus": 5.0, "up": Vector((0.3, 1, 0))}
    if k == "H":                                             # outside, over the ring; then up after them
        up = 0.42 * ss(15.45, 15.9, w) + 0.58 * ss(16.08, 16.7, w)      # (both in the picture until it has shut)
        jolt = 0.16 * math.exp(-max(0, w - SHUT) / 0.25) * (w >= SHUT)
        loc = EYE + Vector((7.4, -8.2, 5.2)) + shake(w, 0.012 + jolt, 19.0)
        tgt = (EYE - Z * 0.5).lerp(p, up)
        return {"loc": loc, "look": loc + ((tgt - loc).normalized()) * 5, "lens": mix(21, 40, ss(16.15, 17.2, w)), "fstop": 14.0, "focus": 12.0}
    if k == "I":
        u = ss(WI, WJ, w)
        loc = Vector((8.35, -28.55, 12.15)).lerp(Vector((8.75, -28.95, 12.45)), u) + shake(w, 0.010 + 0.05 * math.exp(-max(0, w - 19.35) / 0.2) * (w > 19.35), 7.0)
        a = Vector((3.4, -26.7, 12.15))
        return {"loc": loc, "look": a.lerp(Vector((4.4, -27.0, 12.7)), ss(17.8, 18.6, w)).lerp(DECK + Z * 1.25, ss(18.95, 19.5, w)), "lens": 25, "fstop": 5.6, "focus": (Vector((4.2, -26.6, 12)) - loc).length}
    if k == "J":                                             # from over them, coming down: is he...?
        u = ss(WJ, WK, w)
        loc = DECK + Vector((mix(0.75, 0.45, u), mix(-1.95, -1.60, u), mix(1.10, 0.98, u))) + shake(w, 0.006, 1.5)
        return {"loc": loc, "look": DECK + Vector((-0.42, 0.55, mix(0.86, 0.92, u))), "lens": mix(25, 29, u), "fstop": 5.0, "focus": (DECK + Vector((-0.55, 0.8, 1.2)) - loc).length}
    u = ss(WK, END, w)                                       # K: over him, his face; his eyes open
    h = DECK + Vector((-0.45, 0.06, 0.50))                    # (measured: where his head lies)
    loc = h + Vector((mix(0.42, 0.30, u), mix(-0.62, -0.50, u), mix(1.55, 1.35, u))) + shake(w, 0.006, 1.3)
    return {"loc": loc, "look": h + Vector((0.14, -0.06, 0.0)), "lens": 38, "fstop": 2.8, "focus": (h + Z * 0.25 - loc).length, "up": Vector((-1, 0.35, 0.2))}


# ------------------------------------------------------------------ the stage
def noob_pose(w):
    s, c_ = math.sin(w * 3.1), math.sin(w * 2.3 + 1)
    if w < CATCH + 0.30:                                     # limp: the wind has his arms and legs
        g = 0.0 if w < WD else 0.5 * math.sin(w * 1.7)
        free = {"chest_lean": -10 + 3 * s, "head_nod": -14 + 4 * c_, "head_tilt": 8 * s, "arm_sl": {"fwd": -28 + 9 * s, "out": 62 + 8 * c_}, "arm_sr": {"fwd": -20 - 9 * c_, "out": 50 + 7 * s},
                "leg_sl": {"fwd": -18 + 10 * s, "out": 14}, "leg_sr": {"fwd": -30 - 9 * c_, "out": 10}}
        if w <= CATCH + 0.05:                                # (two pictures of nothing as the claws close; then the whip)
            return free
        got, u = caught(w), ss(CATCH + 0.05, CATCH + 0.30, w)
        return {q: ({j: mix(x.get(j, 0), got[q].get(j, 0), u) for j in x} if isinstance(x, dict) else mix(x, got[q], u)) for q, x in free.items()}
    return caught(w) if w < WH + 5 else {}


def caught(w):
    s, c_ = math.sin(w * 3.1), math.sin(w * 2.3 + 1)
    if w < WH + 5:
        e = w - CATCH                                        # the jerk: his limbs go on down, whip up, and hang
        wh = math.exp(-e / 0.55) * math.cos(e * 7.5)
        fl = ss(12.0, 13.0, w) * 5
        lift = 26 * (1 - ss(0, 0.5, e))
        if w >= WI:
            fl = 3.0
        return {"chest_lean": 6 - 16 * wh, "head_nod": 24 + 30 * wh, "head_tilt": 9, "arm_sl": {"fwd": 10 + 52 * wh + fl * s, "out": 13 + lift}, "arm_sr": {"fwd": 2 + 44 * wh - fl * c_, "out": 11 + lift},
                "leg_sl": {"fwd": 10 + 48 * wh + fl * s, "out": 5}, "leg_sr": {"fwd": -8 + 40 * wh - fl * c_, "out": 5}}
    return {}


def noob_face(w):
    f = {"both_to": 0.05, "both_ti": 0.0, "both_tm": 0.0, "both_ps": 1.0, "both_h": 1.7, "both_px": 0.0, "both_py": 0.0, "both_open": 0.0, "m_arch": 0.10, "m_o": 0.0, "m_w": 1.2}
    if w >= WK:
        o = float(w >= 23.15)                               # (never half open: the lids then slant like a scowl)
        if 23.38 < w < 23.5 or 24.3 < w < 24.42:
            o = 0.0
        f.update({"both_open": o, "both_px": 0.9 * ss(23.8, 24.0, w), "both_to": mix(-0.22, 0.0, ss(23.7, 24.3, w)), "both_ti": mix(0.24, 0.0, ss(23.7, 24.3, w)), "m_arch": mix(0.02, -0.30, ss(23.9, 24.5, w)), "m_w": mix(1.2, 1.5, ss(23.9, 24.5, w))})
    return f


LYING = lie((-1, 0.04, 0.06), (0.05, -0.10, 1))


def steve(st, w):
    s = st["steve"]
    p = s.setdefault("pose", {})
    p.clear()
    k = shot(w + V0)
    y = math.sin(w * 9) * 0.5 + math.sin(w * 13.7) * 0.5
    f = {"both_ps": 1.3, "both_to": -0.25, "both_ti": 0.28, "both_tm": 0.12, "both_px": 0.0, "both_h": 1.6, "both_open": 1.0, "bb_raise": 1.6, "bb_tilt": -1.0, "bb_arch": 0.5, "m_o": 0.35, "m_w": 1.5, "m_arch": 0.45}
    s["lean"], s["roll"], s["yaw"] = 0.0, 0.0, -90
    s["loc"] = LEDGE + Vector((-0.95, 0.35, 0))
    brink = {"root_yaw": 0, "hips_drop": 0.35, "chest_lean": 50, "head_nod": 6, "head_turn": 0, "arm_sr": {"fwd": 102 + 2 * y, "out": 8, "elbow": 6}, "arm_sl": {"fwd": -10, "out": 26, "elbow": 20}, "leg_sl": {"fwd": 46, "knee": 50}, "leg_sr": {"fwd": -20, "knee": 20}}
    if k in "AB":                                            # he looks up from the drop to Patch
        a = ss(0.75, 1.15, w)
        back = ss(TIP, TIP + 0.4, w)
        p.update(brink)
        p.update({"chest_lean": 50 - 16 * a + 14 * back, "head_nod": 6 - 20 * a + 26 * back, "head_turn": 30 * a * (1 - back), "arm_sr": {"fwd": 102 - 40 * a + 2 * y, "out": 8, "elbow": 6 + 30 * a}})
        f.update({"both_px": 0.8 * a * (1 - back), "m_o": 0.35 - 0.15 * a})
    elif k == "I":                                           # on his knees at the edge; the gust; he comes up off them, arms out for him
        a = ss(17.85, 18.15, w)
        r = ss(18.45, 19.15, w)
        s["loc"] = (LEDGE + Vector((-0.85, 0.35, 0))).lerp(Vector((6.30, -25.42, 11)), ss(18.35, 19.62, w))
        s["yaw"] = -90 + 118 * ss(18.30, 18.95, w)           # (he turns with them as they pass over, on this side: his face to us; and runs)
        run = 34 * math.sin((w - 18.4) * 15) * ss(18.45, 18.7, w) * (1 - ss(19.35, 19.58, w))
        p.update({"root_yaw": 0, "hips_drop": mix(0.42, 0.06, ss(17.85, 18.4, w)), "chest_lean": mix(44, -16, a) + 20 * r, "head_nod": mix(20, -24, a) + 20 * r, "head_turn": 0,
                  "arm_sr": {"fwd": mix(30, 92, a) - 30 * r, "out": mix(20, 34, a) - 26 * r, "elbow": mix(30, 40, a) - 28 * r}, "arm_sl": {"fwd": mix(30, 84, a) - 28 * r, "out": mix(20, 36, a) - 30 * r, "elbow": mix(30, 46, a) - 32 * r},
                  "leg_sl": {"fwd": mix(50, 22, a) * (1 - r) + run, "knee": mix(60, 10, a) * (1 - r) + max(0, -run)}, "leg_sr": {"fwd": mix(-18, -26, a) * (1 - r) - run, "knee": mix(70, 20, a) * (1 - r) + max(0, run)}})
        f.update({"m_o": 0.3 + 0.3 * a})
    elif k in "JK":                                          # down beside him
        d = ss(WJ - 0.1, WJ + 0.45, w)
        sh = 9 * math.sin((w - 20.4) * 13) * ss(20.4, 20.5, w) * (1 - ss(21.25, 21.45, w))      # shakes him
        s["loc"] = DECK + Vector((-0.55, mix(1.6, 1.12, d), 0))
        s["yaw"] = 28 * (1 - d)
        p.update({"root_yaw": 0, "hips_drop": 0.62 * d, "chest_lean": 24 * d + 0.5 * sh, "head_nod": 2 * d + 6 * ss(21.4, 21.9, w), "head_turn": 12, "arm_sr": {"fwd": 62 + sh, "out": 6, "elbow": 10}, "arm_sl": {"fwd": 56 + sh, "out": 4, "elbow": 12},
                  "leg_sl": {"fwd": 14 * d, "knee": 104 * d, "out": 8}, "leg_sr": {"fwd": 4 * d, "knee": 94 * d, "out": 8}})
        f.update({"m_o": 0.42 - 0.3 * ss(21.4, 21.9, w), "both_py": -0.75, "both_px": -0.2, "bb_raise": 1.9, "bb_tilt": -1.6, "m_arch": 0.7})
    s["face"].update(f)


GONE = Vector((0, 0, -400))


def noob_at(w):
    """His chest, his turn and his pose, as long as nothing holds him."""
    if w < WC:                                               # (4/5's fall goes on, down in the hole)
        v = V0 + w
        a = 0.5 + 0.75 * (v - Q.VP)
        x = math.sin(v * 3.1)
        far = Q.fallen(Q.END).lerp(EYE - Z * 24, 0.55 * (1 - math.exp(-w / 1.6)))
        return far, lie(Vector((math.cos(a), math.sin(a), 0.35)), Vector((0.2 * math.sin(a), 0.2, 1))), {"chest_lean": -14, "head_nod": -22, "arm_sl": {"fwd": 26 + 8 * x, "out": 58 + 8 * x}, "arm_sr": {"fwd": 34 - 8 * x, "out": 48}, "leg_sl": {"fwd": 22 + 9 * x, "out": 14}, "leg_sr": {"fwd": 6 - 9 * x, "out": 14}}
    if w < CATCH:
        return limp(w), noob_q(w), noob_pose(w)
    if w < TAUT:                                             # the claws are on him, and he falls on to the end of Patch's arms (effects takes him there)
        s = w - CATCH
        return limp(w), noob_q(CATCH).slerp(lie((-0.9 * (0.55 * math.exp(-s / 1.1) * math.cos(s * 4.4) + 0.06 * math.sin(w * 6)), 0.18, 1), (0.10, -1, 0.10)), ss(0.05, 0.50, s)), noob_pose(w)
    if w < WI:                                               # hanging: the swing dies down; the climb presses him straight
        s = w - CATCH
        sw = 0.55 * math.exp(-s / 1.1) * math.cos(s * 4.4) + 0.06 * math.sin(w * 6)
        hang = lie((-0.9 * sw, 0.18, 1), (0.10, -1, 0.10))
        return None, noob_q(CATCH).slerp(hang, ss(0.05, 0.50, s)), noob_pose(w)
    if w < 19.38:
        sw = 0.16 * math.sin(w * 4) + 0.35 * ss(18.5, 19.1, w)
        return None, lie((sw, 0.12, 1), (0.92, -0.45, 0.1)), noob_pose(w)
    d = ss(19.38, 19.66, w)                                  # dropped: heels, seat, back, and he lies there
    hang = lie((0.45, 0.12, 1), (0.92, -0.45, 0.1))
    q = hang.slerp(LYING, d)
    c = (DECK + Vector((-0.2, 0, 1.25))).lerp(DECK + Z * 0.36, d ** 1.4) + Z * 0.05 * math.sin(math.pi * lin(19.66, 19.8, w))
    br = 0.8 * math.sin(w * 2.2)
    roll = 17 * math.sin((w - 20.4) * 13 - 0.5) * ss(20.4, 20.5, w) * (1 - ss(21.25, 21.45, w))
    tn = 16 * ss(23.75, 24.05, w)
    return c, q, {"chest_lean": 6 * (1 - d) + br, "head_nod": 24 * (1 - d) - 4 * d, "head_turn": -10 * d + 0.6 * roll + tn, "head_tilt": 5, "arm_sl": {"fwd": mix(10, -4, d), "out": mix(12, 34, d)}, "arm_sr": {"fwd": mix(2, -4, d), "out": mix(12, 46, d)},
                  "leg_sl": {"fwd": mix(10, 2, d), "out": 9}, "leg_sr": {"fwd": mix(-8, 5, d), "out": 12}}


def held(w):
    return CATCH - 0.08 <= w < 19.38


def stage(st, t, h):
    v = t - B.T0
    w, k = v - V0, shot(v)
    n = st["noob"]
    c, q, pz = noob_at(w)
    if c is None:
        c = patch_p(w) + patch_q(w) @ GRIP - Z * 0.8         # (the exact place is measured in effects)
    n["yaw"], n["quat"], n["pose"] = 0.0, q, pz
    n["loc"] = c - q @ Vector((0, 0, B.UP))
    n["face"].update(noob_face(w))
    steve(st, w)
    p = st["patch"]
    p["by_face"], p["hide"] = 0, False
    p["loc"], p["pitch"], p["roll"], p["yaw"] = patch_p(w), 0, 0, 0
    e = p["eye"]
    e.update({"open": 1.0, "wide": 0.0, "sad": 0.0, "smile": 0.0, "squint": 0.0})
    if k == "A":                                             # fright, a look down, and then he has made up his mind
        r = ss(0.62, 0.95, w)
        e.update({"wide": 1 - r, "squint": 1.0 * r, "open": 1 - 0.22 * r})
    elif k in "BCD":
        e.update({"squint": 0.9, "open": 0.8} if not MISS < w < 9.2 else {"wide": 1.0})
    elif k in "EFGH":
        e.update({"squint": 1.0, "open": 0.75})
    elif k in "IJK":
        e.update({"sad": 0.8 * ss(19.3, 19.8, w), "open": 0.85})
    cu = st["cube"]
    cu.update({"loc": GONE, "held": 0.0, "static": 0.0, "shut": 1.0, "glow": 0.0, "quat": Quaternion(), "head_quat": None})
    fx = st["fx"]
    fx.update({"fog": 0.006, "motes": False, "debris": 0.0, "key": 0.25 if k in VOID else 0.35, "shutter": 0.45 if k in "BCDEFGH" else 0.3})
    L = []
    if k == "A":
        g = patch_p(w)
        L = [{"loc": g + Vector((-2.2, -1.6, 0.9)), "to": g, "energy": 60, "color": "#FFF0DC", "size": 1.4},
             {"loc": g + Vector((-1.6, -0.6, -2.2)), "to": g + Vector((0.6, 0, 0)), "energy": 75, "color": "#A24DFF", "size": 1.4}]
    elif k in VOID:
        g = limp(w) if w < CATCH else patch_p(w) - Z * 1.0
        R = day(w)
        dk = ss(9.6, 11.6, w) * (1 - ss(13.6, 15.2, w))
        L = [{"loc": g + Vector((0.5, 0.9, 4.2)), "to": g, "energy": 13 * R * R * (1 - 0.5 * dk) + 30 * ss(14.0, 15.3, w), "color": "#CFE4FF", "size": 1.6},                      # what day is left
             {"loc": g + Vector((-2.4, -1.4, -1.8)), "to": g, "energy": mix(95, 30, dk), "color": "#8A4DFF", "size": 1.8},
             {"loc": g + Vector((2.6, -1.2, 0.2)), "to": g, "energy": mix(46, 16, dk), "color": "#FF4FC8", "size": 1.4},
             {"loc": g + Vector((-0.6, -3.0, 1.2)), "to": g, "energy": mix(30, 20, dk), "color": "#9FB4FF", "size": 1.8}]
        if w > WD:                                           # his own light on him: at the end the only one
            pp, f = patch_p(w), patch_q(w) @ Vector((0, -1, 0))
            L.append({"loc": pp + f * 0.45 - Z * 0.1, "to": pp + f * 0.8 - Z * 1.0, "energy": 9 + 9 * dk, "color": "#6FE6FF", "size": 0.5})
    elif k == "I":
        g = Vector((4.6, -26.8, 12.3))
        L = [{"loc": g + Vector((3.2, -1.6, 1.0)), "to": g, "energy": 90, "color": "#FFF0DC", "size": 2.0}]
    elif k in "JK":
        L = [{"loc": DECK + Vector((-2.2, -2.2, 2.4)), "to": DECK + Vector((-0.8, 0.2, 0.7)), "energy": 70, "color": "#FFF0DC", "size": 1.8}]
    st["lamps"] = L
    wd, lk = st["world"], st["look"]
    if k in OUT:
        wd.update({"R": 1e5, "band": 4.0, "done": True})
        lk.update({"clean": True})
    if k == "B":
        lk["dark"] = ss(WC - 0.25, WC - 0.03, w)
    if k == "C":
        lk["dark"] = 1 - ss(WC, WC + 0.35, w)
    if k == "G":
        lk["white"] = ss(WH - 0.16, WH - 0.02, w) * 0.85
    if k == "H":
        lk["from_white"] = 0.6 * (1 - ss(WH, WH + 0.22, w))


# ------------------------------------------------------------------ what this file brings: the ring of day, the jets, the shock of the shutting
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
    rad = op("SQRT", op("ADD", op("MULTIPLY", bx, bx), op("MULTIPLY", by, by)))
    ang = op("ARCTAN2", by, bx)
    rr = op("SUBTRACT", op("ADD", rad, op("ADD", op("MULTIPLY", wn.outputs["Value"], 0.55), op("MULTIPLY", op("SINE", op("MULTIPLY", ang, 3.0)), 0.18))), R)    # metres outside the edge
    sky = mixc(op("GREATER_THAN", cl.outputs[0], 0.54), (0.16, 0.42, 1.0, 1), (0.92, 0.96, 1.0, 1))
    gold, dark = (1.0, 0.42, 0.06, 1), (0.05, 0.012, 0.13, 1)
    violet = (0.42, 0.06, 0.62, 1)
    col = mixc(op("GREATER_THAN", rr, 0.0), sky, mixc(op("GREATER_THAN", rr, 0.55), gold, mixc(op("GREATER_THAN", rr, 1.25), violet, mixc(op("GREATER_THAN", rr, 2.2), (0.12, 0.02, 0.28, 1), dark))))
    st_ = op("ADD", 0.10, op("ADD", op("MULTIPLY", op("LESS_THAN", rr, 0.0), 1.9), op("MULTIPLY", op("LESS_THAN", rr, 1.25), 0.9)))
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
    jm, L["jet_e"] = B._emit("rescue_jet", (0.10, 0.62, 1.0), 9.0)
    gm, _ = B._emit("rescue_gold", (1.0, 0.55, 0.14), 4.0)
    dm, _ = B._emit("rescue_dust", (0.55, 0.35, 1.0), 0.8)
    r = random.Random(23)
    unit = lambda: Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()

    def many(n, tag, mat):
        q = B._cube(tag)
        q.materials.append(mat)
        obs = [B._ob(E, f"{tag}_{i}", q, None) for i in range(n)]
        L["all"].extend(obs)
        return obs
    L["jets"] = [(o, r.random(), unit(), r.uniform(0.6, 1.3), r.uniform(0.03, 0.075)) for o in many(90, "rescue_jet", jm)]
    L["shock"] = [(o, r.uniform(0, 6.283), r.uniform(7, 20), r.uniform(0.5, 6.0), r.uniform(0.06, 0.26)) for o in many(130, "rescue_gold", gm)]
    L["rush"] = [(o, r.uniform(0, 6.283), r.uniform(1.7, 7.0), r.random(), r.uniform(0.010, 0.026)) for o in many(120, "rescue_dust", dm)]
    ld = bpy.data.lights.new("rescue_jet_light", "POINT")
    ld.color, ld.shadow_soft_size = (0.25, 0.75, 1.0), 0.25
    g = L["jet_light"] = bpy.data.objects.new("rescue_jet_light", ld)
    g.visible_camera = False
    E.sc.collection.objects.link(g)
    L["all"].append(g)


OWN = ("jets", "shock", "rush")


def quiet(E):
    """Nothing of this file in the pictures of the others."""
    import ep10_p13_patch as P13
    L = E.leap
    for key in OWN:
        for it in L[key]:
            it[0].hide_render = True
    L["day"].hide_render = L["jet_light"].hide_render = True
    for side in ("l", "r"):
        P13.arm_hide(E, side, True)
        E.Pt.fins[side].scale = (1, 1, 1)
    E.Pt.root.rotation_mode = "XYZ"


def before(E, v):
    Q.place_world(E, True)
    E.cell.scale, E.cell_head.scale = E.light_own[0] * 1.0, E.light_own[1] * 1.0


def thrust(w):
    """How hard the jets burn."""
    return keys(w, [(TIP - 0.45, 0.10), (TIP + 0.1, 1.0), (8.2, 0.8), (MISS, 0.3), (9.12, 0.35), (9.4, 1.3), (CATCH, 1.0), (10.3, 1.5), (11.7, 1.7), (12.3, 2.3), (17.2, 2.0), (18.6, 1.0), (19.3, 0.45), (19.9, 0.0)]) if w > TIP - 0.45 else 0.06


def collar(E):
    """The back of his shirt at the shoulders, on his body as it is posed now."""
    if not hasattr(E, "shirt"):
        zs, ys = [], []
        N, tm = E.N, E.N.torso.matrix_world.inverted()
        limbs = list(N.arms.values()) + list(N.legs.values()) + [N.neck]
        for ch in N.torso.children_recursive:
            if ch.type != "MESH" or any(ch is a or ch in a.children_recursive for a in limbs) or ch.name.startswith(("light_", "leap", "cell")):
                continue
            for b in ch.bound_box:
                p = tm @ (ch.matrix_world @ Vector(b))
                zs.append(p.z); ys.append(p.y)
        E.shirt = Vector((0, max(ys) * 0.98, max(zs) - 0.14 * (max(zs) - min(zs))))
        print("RESCUE shirt", tuple(round(x, 3) for x in E.shirt), "body z", round(min(zs), 2), round(max(zs), 2), flush=True)
    return E.N.torso.matrix_world @ E.shirt


def hand_up(E):
    """The end of the arm the wind holds highest."""
    best = None
    for a in E.N.arms.values():
        for ch in [a] + list(a.children_recursive):
            if ch.type == "MESH" and not ch.hide_render and not ch.name.startswith(("light_", "leap", "cell")):
                c = [ch.matrix_world @ Vector(b) for b in ch.bound_box]
                top = sorted(c, key=lambda p: -p.z)[:4]
                p = sum(top, Vector()) / 4
                if best is None or p.z > best.z:
                    best = p
    return best


def effects(E, t):
    import ep10_p13_patch as P13
    v, L = t - B.T0, E.leap
    w, k = v - V0, shot(v)
    eye = E.cam.matrix_world.translation
    # the set: as the shots before left it, outside or in the well
    Q.effects(E, B.T0 + (Q.END - 0.01 if k in OUT else Q.VK - 0.01))
    for it in L["piece_r"]:
        it[0].hide_render = True
    for ob in (E.cell, E.cell_head, E.cell_glow):
        ob.hide_render = True
    if k in OUT:
        Q.glass(E, True)
        Q.hole(E, eye_r(w) if k in "ABH" and not (k == "H" and w > SHUT) else None, v, shut=True)
        Q.his_sun(E, mix(0.30, 0.06, ss(0, 4.2, w)) if k in "AB" else None)
        for ob in E.light_ground + L.get("tufts", []):
            ob.hide_render = False
    else:
        for ob in L["clouds"]:
            ob.hide_render = (ob.location - eye).length < 1.9 * max(ob.scale) or ob.name.startswith("leap_bank")
    L["day"].hide_render = k not in VOID
    L["day_k"].outputs[0].default_value = day(w)
    # Patch: his turn, and the arms
    root = E.Pt.root
    root.rotation_mode = "QUATERNION"
    root.rotation_quaternion = patch_q(w)
    root.location = patch_p(w)
    bpy.context.view_layer.update()
    m = root.matrix_world.copy()
    inv = m.inverted()
    if held(w):                                              # he hangs exactly from the claws
        a = ss(CATCH - 0.03, TAUT, w)                        # (from where he is to the end of the arms, never in one picture)
        E.N.root.location = E.N.root.location + (m @ GRIP - collar(E)) * a
        bpy.context.view_layer.update()
    k_arm = ss(6.7, 8.2, w) * (1 - ss(19.75, 20.60, w))
    if w < WC:
        k_arm = 0.0
    sh = collar(E)
    right = (E.N.torso.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
    for side, sx in (("r", 1.0), ("l", -1.0)):
        if k_arm <= 0.0:
            P13.chain(E, side, m, *P13.rest_pose(side), 0.0)
            continue
        near = inv @ (sh + right * 0.27) if (inv @ (sh + right * 0.27)).x * sx > (inv @ (sh - right * 0.27)).x * sx else inv @ (sh - right * 0.27)
        rest = P13.REST[side]
        fwd = Vector((0.16 * sx, -0.95, -0.25))
        reach = ss(7.75, 8.4, w) if side == "r" else ss(9.15, 9.6, w)
        tgt = rest.lerp(fwd, ss(7.6, 8.2, w)).lerp(near, reach)
        if side == "r" and w < 9.6:                          # the swipe: for his hand, and short of it: open air between the two
            hd = inv @ hand_up(E)
            gap = keys(w, [(7.75, 1.1), (8.35, 0.62), (MISS, 0.20), (8.80, 0.34), (9.2, 0.9)])
            tgt = rest.lerp(fwd, ss(7.6, 8.2, w)).lerp(hd - hd.normalized() * gap, reach).lerp(near, ss(9.3, 9.6, w))
        if w > 19.38:
            tgt = near.lerp(rest, ss(19.38, 19.95, w))
        grip = max(ss(MISS - 0.06, MISS + 0.02, w) * (1 - ss(8.95, 9.15, w)) if side == "r" else 0.0, ss(CATCH - 0.06, CATCH + 0.02, w) * (1 - ss(19.32, 19.42, w)))
        P13.chain(E, side, m, *P13.ik(P13.SHOULDER[side], tgt, P13.OUTV[side]), k_arm, grip=grip, sparks=w < 9)
    # the jets
    q = m.to_3x3()
    w0, w1 = (x if shot(V0 + x) == k else w for x in (w - 0.02, w + 0.02))       # (never across a cut: the jets would turn round for one picture)
    vel = (patch_p(w1) - patch_p(w0)) / max(1e-4, w1 - w0)
    base = (q @ Vector((0, 0, -1))).normalized()
    down = base.copy()
    if WC - 2.3 < w < TAUT:                                  # diving, they stream back up behind him
        base = (base * 0.25 - vel.normalized()).normalized() if vel.length > 0.5 else base
    if held(w):                                              # with him under it the jet is two, out to the sides and past him
        flip = ss(CATCH - 0.08, CATCH + 0.22, w)
        rt = (q @ Vector((1, 0, 0))).normalized()
        up_ = ((base if w < TAUT else -down) * (1 - flip) - down * flip).normalized()
        rt = (rt - up_ * rt.dot(up_)).normalized()
        base = up_ * (1 - 2 * flip)
    lev = thrust(w)
    vent = m @ Vector((0, 0, -0.25))
    if WC - 2.3 < w < CATCH - 0.08:
        vent = m.translation + base * 0.30
    elif held(w) and flip < 1:
        vent = (m.translation + up_ * 0.30).lerp(vent, flip)
    for ob, ph, d, sp, sz in L["jets"]:
        x = (ph + w * 3.4 * sp) % 1.0
        ob.hide_render = lev < 0.03
        if ob.hide_render:
            continue
        bs, vt = base, vent
        if held(w):
            sd = 1 if ph > 0.5 else -1
            th = math.radians(140) * flip                    # (they swing round through the sides, one each way)
            bs, vt = up_ * math.cos(th) + rt * sd * math.sin(th), vent + rt * 0.20 * sd * flip
        p = vt + d * (0.05 + 0.16 * x * lev) + bs * (0.04 + 1.7 * x * lev)
        B._streak(ob, p, bs, sz * (1 - x) ** 0.7 * min(1, 0.4 + 0.5 * lev), 2.0 + 2.5 * lev)
        if (p - eye).length < 0.9:
            ob.hide_render = True
    L["jet_light"].hide_render = lev < 0.03
    L["jet_light"].location = vent + base * 0.35
    L["jet_light"].data.energy = 34 * lev * (1.0 if k in VOID else 0.5) * (1 + 0.12 * math.sin(w * 53))
    # the well rushing by
    c = limp(w) if w < CATCH else patch_p(w)
    for ob, a, d, ph, sz in L["rush"]:
        ob.hide_render = k not in "CDEFG"
        if ob.hide_render:
            continue
        z = (ph * 26 - c.z * 1.7) % 26 - 13
        p = Vector((AX.x + math.cos(a) * d, AX.y + math.sin(a) * d, c.z + z))
        vz = 4.6 if w < CATCH else abs(vel.z)
        B._streak(ob, p, Z, sz, 3 + 2.2 * vz)
        ray = c - eye
        at = (p - eye).dot(ray) / ray.length_squared
        if (p - eye).length < 1.6 or (0 < at < 1.05 and (p - eye - ray * at).length < 1.1):
            ob.hide_render = True
    # it slams shut
    e = w - SHUT
    for ob, a, sp, up, sz in L["shock"]:
        ob.hide_render = k != "H" or not 0 <= e < 1.5
        if ob.hide_render:
            continue
        d = 0.5 + sp * 0.55 * (1 - math.exp(-e / 0.45))
        ob.location = EYE + Vector((math.cos(a) * d, math.sin(a) * d, 1.4 + up * e - 3.6 * e * e))
        ob.scale = (sz * max(0.01, 1 - e / 1.5),) * 3
        ob.rotation_quaternion = Quaternion((math.cos(a), math.sin(a), 0.4), 7 * e + a)


def glow(E, path, v):
    """The light in the air: the day coming down the well, his jets, the dark closing in; the flash as it shuts."""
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
    if k in "CDEFG":
        z = at(E.leap["day"].location)
        if z:                                                # shafts of it, down past them
            cx, cy, R = z
            r, th = np.hypot(xx - cx, yy - cy) / h, np.arctan2(yy - cy, xx - cx)
            beam = np.zeros_like(r)
            for f, sp, ph in ((7, 0.3, 0.0), (12, -0.4, 1.7), (19, 0.5, 0.6)):
                beam += np.clip(np.sin(th * f + sp * w + ph), 0, 1) ** 5
            open_ = (day(w) / 6.0) ** 0.8
            size = max(0.03, day(w) * R / h)
            add(0.55 * open_ * np.exp(-r / (0.10 + 1.0 * size)) + 0.22 * open_ * beam * np.exp(-r / 0.8) * np.clip(r / size, 0, 1), (0.62, 0.80, 1.0))
    if thrust(w) > 0.05:
        z = at(E.leap["jet_light"].location)
        if z:
            r = np.hypot(xx - z[0], yy - z[1]) / z[2]
            add((0.34 if k in VOID else 0.16) * min(2.0, thrust(w)) * (np.exp(-(r / 0.45) ** 2) + 0.35 * np.exp(-r / 0.8)), (0.35, 0.80, 1.0))
    if k == "F":                                             # the dark comes up after them
        s = ss(WF, WG - 0.3, w)
        edge = h * (1.12 - 0.30 * math.sin(math.pi * min(1, s * 1.1))) + h * 0.03 * np.sin(xx / W * 17 + w * 5) + h * 0.02 * np.sin(xx / W * 41 - w * 8)
        d = np.clip((yy - edge) / (0.22 * h) + 0.5, 0, 1)[..., None]
        a = a * (1 - 0.93 * d) + d * 0.93 * np.array([0.035, 0.0, 0.07], np.float32)
    if k == "H" and w >= SHUT - 0.02:
        z = at(EYE)
        if z:
            e = w - SHUT
            r = np.hypot(xx - z[0], (yy - z[1]) * 1.7) / z[2]
            add(1.5 * math.exp(-max(0, e) / 0.10) * np.exp(-(r / 2.2) ** 2) + 0.8 * math.exp(-max(0, e) / 0.3) * np.exp(-((r - 16 * max(0, e)) / 0.8) ** 2), (1.0, 0.78, 0.42))
    if E.st["look"].get("dark"):
        a = a * (1 - E.st["look"]["dark"])
    Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(path)
