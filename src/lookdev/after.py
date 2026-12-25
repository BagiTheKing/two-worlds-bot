"""Finale 5/5, after the rescue (rescue.py): the same world, the same clock. w = v - 45: the seconds of 5/5.

L 25.60 he sits up in the grass: "...So. I'm back?"; Steve, on his knees: "You jumped off a cliff."
M 31.30 his face: "...Technically, a bridge."
N 34.20 Steve laughs, and pulls him in; a quack
O 36.20 the duck, out of the grass: "MY DUCK!"
P 38.80 Patch, back in the air: "We did it, guys."
Q 42.00 the two of them at the end of the dock, from behind, the whole world in front of them: "What do you think happens to Null..."
R 44.70 from in front: "...in the void?"  "What do you think happens to anyone in the void?"
S 51.00 down from their feet to the place where it closed: a crack, still glowing; into it
U 56.00 the dark: two eyes; his pieces come back to him: "All I wanted was to fix this world."
V 62.10 all of him, over us: "I'll be back."
W 65.10 his face: "And next time, I'll finish it."; the grin; and he comes for us

leap.py hands every picture from v = 70.6 on to this file."""
import math
import random

import bpy
from mathutils import Quaternion, Vector

import leap as B
import leap_light as Q
import rescue as R
from leap import Z, keys, lin, mix, shake, ss

V0 = 45.0
WL, WM, WN, WO, WP, WQ, WR, WS, WU, WV, WW, BLACK, END = 25.60, 31.30, 34.20, 36.20, 38.80, 41.80, 42.90, 51.00, 56.00, 62.10, 65.10, 70.45, 71.00
STARTS = (WM, WN, WO, WP, WQ, WR, WS, WU, WV, WW)
CUTS = [V0 + x for x in (WL,) + STARTS]
SAY = {"noob_back": 26.70, "steve_jumped": 29.10, "noob_bridge": 31.85, "noob_duck": 36.75, "patch_did": 39.70, "steve_null": 43.00, "noob_void": 47.10,
       "null_fix": 57.50, "null_back": 62.75, "null_finish": 65.80}
LEN = {"noob_back": 2.48, "steve_jumped": 2.05, "noob_bridge": 2.02, "noob_duck": 1.44, "patch_did": 1.33, "steve_null": 3.24, "noob_void": 2.68, "null_fix": 3.8, "null_back": 2.17, "null_finish": 3.73}
DARK = "UVW"
DECK = R.DECK
SEAT = DECK + Vector((0.42, 0, 0))                           # where he sits up
QUACK, SCOOP = 35.55, 37.50
TUFT = Vector((0.25, -1.75, 0))                              # the tall grass the duck comes out of
EDGE_S, EDGE_N = Vector((3.62, -26.03, 11.0)), Vector((3.62, -27.13, 11.0))     # the two of them at the end of the dock
LAIR = Q.DEEP + Vector((0, 0, 9.0))                          # where he was blown apart
KN = 0.62                                                    # his size there
SP = 0.483                                                   # the Noob's scale


def shot(v):
    return "LMNOPQRSUVW"[sum(v - V0 >= x - 1e-6 for x in STARTS)]


def said(name, w):
    """0..1..0: while the line is spoken."""
    a = SAY[name]
    return ss(a - 0.05, a + 0.15, w) * (1 - ss(a + LEN[name] - 0.1, a + LEN[name] + 0.2, w))


def mouth(E, who, v):
    m = getattr(E, "mouth", {}).get(who, {}).get(int(round((v + B.T0) * 24)))
    return min(1.0, m.get("m_o", 0) * 1.5) if m else 0.0


def blink(w, *at):
    return any(0 <= w - b < 0.12 for b in at)


# ------------------------------------------------------------------ the lens
def camera_at(v):
    w, k = v - V0, shot(v)
    h = SEAT + Vector((0.05, 0, 1.24))                       # his head, sitting
    if k == "L":                                             # low, past his feet: him, and Steve behind his shoulder
        u = ss(WL, WM, w)
        loc = DECK + Vector((mix(2.75, 2.45, u), mix(-2.35, -2.05, u), mix(0.85, 1.05, u))) + shake(w, 0.006, 1.4)
        tgt = DECK + Vector((0.22, 0.50, mix(0.75, 1.18, ss(25.8, 26.7, w))))
        return {"loc": loc, "look": tgt, "lens": mix(30, 33, u), "fstop": 4.0, "focus": (h - loc).length}
    if k == "M":
        u = ss(WM, WN, w)
        loc = h + Vector((mix(1.75, 1.50, u), mix(-0.90, -0.72, u), -0.02)) + shake(w, 0.005, 1.3)
        return {"loc": loc, "look": h + Vector((0, 0.20, 0.03)), "lens": 35, "fstop": 2.6, "focus": (h - loc).length, "roll": mix(0, 2.5, ss(33.0, 33.6, w))}
    if k == "N":
        u = ss(WN, WO, w)
        loc = h + Vector((mix(2.1, 1.75, u), mix(-1.55, -1.35, u), 0.12)) + shake(w, 0.006, 1.5)
        return {"loc": loc, "look": h + Vector((-0.05, 0.40, 0.02)), "lens": 32, "fstop": 3.6, "focus": (h - loc).length}
    if k == "O":                                             # on the ground, behind the duck; it goes up into his arms, and we with it
        u = ss(37.3, 38.3, w)
        loc = DECK + Vector((3.45, -1.75, 0.50)).lerp(Vector((2.65, -1.35, 0.95)), u) + shake(w, 0.007, 1.7)
        return {"loc": loc, "look": DECK + Vector((0.9, -0.45, 0.55)).lerp(Vector((0.5, 0.35, 1.08)), u), "lens": 28, "fstop": 5.0, "focus": mix((duck_walk(min(w, SCOOP)) - loc).length, (h - loc).length, u)}
    if k == "P":                                             # the three of them, Patch coming up beside them
        u, p = ss(WP, WQ, w), patch_p(w)
        loc = DECK + Vector((mix(3.45, 3.15, u), mix(-0.10, 0.10, u), 1.42)) + shake(w, 0.006, 1.6)
        return {"loc": loc, "look": DECK + Vector((0.75, 1.02, 1.20)), "lens": 30, "fstop": 3.2, "focus": (p - loc).length}
    if k == "Q":                                             # behind them, going out over their heads
        u = ss(WQ, WR, w)
        loc = Vector((mix(2.15, 1.95, u), mix(-30.1, -29.8, u), 12.40)) + shake(w, 0.006, 1.0)
        return {"loc": loc, "look": Vector((2.95, -26.6, 11.95)), "lens": 27, "fstop": 7.0, "focus": (EDGE_S + Z - loc).length}
    if k == "R":                                             # out over the drop, their faces
        u = ss(WR, WS, w)
        loc = Vector((mix(0.55, 0.95, u), mix(-27.73, -27.33, u), mix(12.15, 12.10, u))) + shake(w, 0.006, 1.0)
        return {"loc": loc, "look": Vector((3.6, mix(-26.48, -26.63, u), mix(12.05, 12.12, u))), "lens": 31, "fstop": 3.6, "focus": (EDGE_N + Z - loc).length}
    if k == "S":
        u = lin(WS, WU, w)
        a, b = Vector((2.65, -27.33, 10.75)), CRACK + Vector((0.5, -0.7, 3.4))
        e = ss(0.04, 0.62, u) ** 1.15
        loc = a.lerp(b, e).lerp(CRACK + Z * 0.35, ss(0.80, 0.99, u) ** 2.2) + shake(w, 0.006 + 0.05 * math.sin(math.pi * e) + 0.03 * beat(w), 6.0)
        look = Vector((-2.0, -28.4, 4.0)).lerp(CRACK, ss(0.0, 0.16, u))
        return {"loc": loc, "look": look, "lens": mix(26, 32, e), "fstop": 8.0, "focus": max(0.4, (CRACK - loc).length), "up": Vector((-1, -0.25, 0.35))}
    hd = head_c(w)
    if k == "U":
        u = ss(WU, WV, w)
        loc = hd + Vector((mix(0.9, 0.2, u), -mix(9.4, 6.0, u), mix(-0.7, -0.5, u))) + shake(w, 0.02, 2.2)
        return {"loc": loc, "look": hd + Vector((0, 0, mix(-0.9, -0.25, u))), "lens": 34, "fstop": 6.0, "focus": (hd - loc).length}
    if k == "V":                                             # from under his hand
        u = ss(WV, WW, w)
        loc = LAIR + Vector((mix(-3.4, -2.6, u), mix(-8.4, -7.4, u), mix(-0.9, -0.6, u))) + shake(w, 0.02, 2.4)
        return {"loc": loc, "look": LAIR + Vector((0.1, -1.4, 5.75)), "lens": 21, "roll": mix(-6, -3, u), "fstop": 8.0, "focus": 9.0}
    u = ss(WW, 69.5, w)
    g = max(0.0, w - LUNGE)
    loc = LAIR + Vector((mix(-0.5, 0.1, u), -mix(6.6, 5.2, u), 5.5)) + shake(w, 0.015 + 0.10 * min(1, g * 3), 3.0 + 14 * (g > 0))
    return {"loc": loc, "look": hd + Vector((0, 0, 0.05)), "lens": mix(38, 24, ss(0, 0.35, g)), "fstop": 7.0, "focus": max(0.6, (hd - loc).length - 0.8), "roll": 3 * math.sin(1.1 * w)}


# ------------------------------------------------------------------ the three of them
CRACK = Q.EYE + Vector((1.5, -0.9, 0.05))                    # (clear of the bush)


def beat(w):
    """The heart in the crack."""
    return sum(math.exp(-(w - b) / 0.22) for b in (53.55, 53.87, 54.65, 54.97, 55.5, 55.72) if w >= b)


def noob(n, w, k):
    br = math.sin(w * 1.9)
    x = math.sin
    sit = {"hips_drop": 1.5, "leg_sl": {"fwd": 88, "out": 7}, "leg_sr": {"fwd": 84, "out": 9}}
    f = {"both_h": 1.6, "both_ps": 1.0, "both_open": 1.0, "both_to": -0.10, "both_ti": 0.05, "both_tm": 0.0, "both_px": 0.0, "both_py": 0.0, "m_arch": -0.18, "m_w": 1.5, "m_o": 0.0}
    n["quat"], n["yaw"], n["loc"] = None, 90.0, SEAT.copy()
    if k in "LMNOP":
        up = ss(25.75, 26.55, w)
        look_s = ss(27.7, 28.1, w) if w < WN else 1 - ss(35.55, 35.85, w)       # at his hands; at Steve; at the quack
        hands = ss(26.35, 26.75, w) * (1 - ss(27.7, 28.1, w))
        shrug = ss(28.0, 28.25, w) * (1 - ss(28.8, 29.2, w))
        point = ss(31.75, 32.15, w) * (1 - ss(33.75, 34.15, w))
        hug = ss(34.45, 34.95, w) * (1 - ss(36.3, 36.6, w))
        seen = ss(35.55, 35.85, w)
        bend = 0.35 * ss(37.1, 37.4, w) * (1 - ss(37.9, 38.3, w))
        hold = ss(37.98, 38.28, w)                           # his arms close round it
        wide = ss(37.10, 37.42, w) * (1 - hold)              # he opens his arm to it, out to the side, clear of its way
        reach = ss(36.7, 37.0, w) * (1 - max(hold, wide))
        lean = mix(-84, 4, up) - 5 * math.sin(math.pi * lin(26.35, 26.8, w)) + 1.4 * br + 30 * bend + 5 * reach
        pz = dict(sit, chest_lean=lean, head_nod=mix(-4, 6, up) + 20 * hands + 14 * bend + 9 * hold * (1 - bend) - 4 * point,
                  head_turn=-44 * look_s * up * (1 - 0.55 * point) - 14 * seen * (1 - hold), head_tilt=8 * shrug + 9 * ss(32.7, 33.0, w) * (1 - ss(34.1, 34.4, w)) - 14 * hug * (1 - seen))
        for a, s in (("arm_sl", 1), ("arm_sr", -1)):
            fwd = mix(6, 14, up) + 46 * hands + 5 * x(w * 3 + s) * hands + 28 * shrug + 34 * hug + 70 * reach + 52 * hold
            out = mix(34, 14, up) - 12 * hands + 24 * shrug - 20 * hug + 14 * reach - 30 * ss(38.12, 38.42, w) + 10 * bend
            pz[a] = {"fwd": mix(fwd, 4 if s < 0 else 44, wide), "out": mix(out, 76 if s < 0 else 12, wide)}
        pz["arm_sr"] = {"fwd": mix(pz["arm_sr"]["fwd"], 34 + 4 * x((w - 32) * 7), point), "out": mix(pz["arm_sr"]["out"], 26, point)}
        if hold > 0:                                         # a squeeze, side to side
            pz["chest_side"] = 6 * x((w - SCOOP) * 6.5) * ss(38.1, 38.4, w) * (1 - ss(40.0, 41.0, w))
        pz["chest_side"] = pz.get("chest_side", 0) + 16 * ss(36.75, 37.3, w) * (1 - ss(37.75, 38.15, w))
        n["pose"] = pz
        daze = 1 - ss(27.2, 27.9, w)
        joy = ss(36.45, 36.7, w)
        cheek = ss(32.75, 33.0, w) * (1 - ss(34.7, 35.2, w))
        f.update({"both_to": mix(-0.10, -0.22, daze), "m_arch": mix(mix(-0.22, 0.02, daze), -0.6, max(joy, cheek)), "m_w": mix(mix(1.6, 1.4, daze), 2.0, max(joy, cheek)), "m_o": 0.3 * joy * (1 - ss(38.6, 39.0, w)),
                  "both_px": 0.75 * look_s * (1 - hands) - 0.7 * seen * (1 - hold), "both_py": -0.5 * hands - 0.5 * hold, "both_h": mix(1.6, 1.9, seen * (1 - hold))})
        f["both_open"] = 0.0 if blink(w, 26.3, 27.55, 30.2, 32.2, 35.3) else 1.0 - cheek * (w < WN + 0.2) * 1.0
        if hug * (1 - seen) > 0.5 or 38.0 < w < 39.3 or (w >= WP and w > 40.9):
            f["both_open"] = 0.0
    else:                                                    # at the end of the dock, his feet over the edge
        n["yaw"], n["loc"] = -90.0, EDGE_N.copy()
        nv, ne = SAY["noob_void"], SAY["noob_void"] + LEN["noob_void"]
        to_s = ss(45.2, 45.7, w) * (1 - ss(46.5, 47.0, w))
        dn = ss(46.4, 46.9, w) * (1 - ss(nv + 0.9, nv + 1.6, w))
        sag = ss(ne - 0.2, ne + 0.8, w)
        n["pose"] = {"hips_drop": 1.5, "leg_sl": {"fwd": 28 + 9 * x(w * 2.1), "out": 3}, "leg_sr": {"fwd": 26 - 9 * x(w * 2.1 + 0.6), "out": 3},
                     "chest_lean": 5 + 1.3 * br + 5 * sag, "head_nod": 17 * dn - 3 * (1 - dn) + 7 * sag, "head_turn": 34 * to_s, "head_tilt": 4 * ss(nv, nv + 1, w),
                     "arm_sl": {"fwd": 54 + 2 * br, "out": -13}, "arm_sr": {"fwd": 54 + 2 * br, "out": -13}}
        f.update({"both_to": -0.18, "m_arch": mix(-0.14, 0.02, ss(45.5, 46.5, w)), "m_w": 1.35, "both_px": -0.6 * to_s, "both_py": -0.4 * dn, "both_open": 0.0 if blink(w, 45.0, 46.45, 48.9, 50.4) else 0.95})
    n["face"].update(f)


def steve(E, s, w, k):
    p = s.setdefault("pose", {})
    p.clear()
    br = math.sin(w * 1.75 + 1)
    x = math.sin
    s["lean"], s["roll"] = 0.0, 0.0
    f = {"both_ps": 1.1, "both_to": -0.05, "both_ti": 0.05, "both_tm": 0.0, "both_px": 0.0, "both_py": 0.0, "both_h": 1.55, "both_open": 1.0, "bb_raise": 0.7, "bb_tilt": -0.7, "bb_arch": 0.3, "m_o": 0.0, "m_w": 1.8, "m_arch": -0.10}
    if k in "LMNOP":
        sj, se = SAY["steve_jumped"], SAY["steve_jumped"] + LEN["steve_jumped"]
        back = ss(26.0, 26.45, w)                            # he starts back as he sits up
        t_ = ss(sj, sj + 0.25, w) * (1 - ss(se - 0.1, se + 0.35, w))
        pt = ss(sj + 0.95, sj + 1.25, w) * (1 - ss(se, se + 0.4, w))      # back at the cliff
        hit = math.exp(-((w - sj - 0.5) / 0.12) ** 2) + math.exp(-((w - sj - 1.5) / 0.12) ** 2)
        hug = ss(34.30, 34.85, w) * (1 - ss(36.25, 36.8, w))
        laugh = ss(33.9, 34.3, w) * (1 - ss(39.0, 39.6, w))
        ha = max(0.0, x(w * 13)) * laugh * (0.6 if hug > 0.5 else 1)
        s["loc"] = DECK + Vector((mix(0.30, 0.42, hug), mix(1.36, 1.02, hug), 0))
        s["yaw"] = mix(18, 0, hug)
        p.update({"root_yaw": 0, "hips_drop": 0.62 - 0.05 * back, "chest_lean": mix(20, 4, back) + 10 * hug + 2.2 * ha + 1.2 * br + 3 * hit, "head_nod": mix(16, 8, back) + 4 * hit - 5 * ha + 8 * hug,
                  "head_turn": 8 + 7 * x((w - sj) * 7.5) * t_ * (1 - pt) + 22 * pt, "head_tilt": 10 * hug,
                  "arm_sr": {"fwd": mix(mix(40, 14, back), 52, t_) + 34 * hug, "out": 10 + 18 * t_ - 6 * hug, "elbow": mix(16, 62, t_) - 40 * hug},
                  "arm_sl": {"fwd": mix(mix(mix(36, 12, back), 52, t_), 24, pt) + 34 * hug, "out": 10 + 18 * t_ + 44 * pt - 6 * hug, "elbow": mix(18, 60, t_) - 30 * pt - 40 * hug},
                  "leg_sl": {"fwd": 14, "knee": 104, "out": 8}, "leg_sr": {"fwd": 4, "knee": 94, "out": 8}})
        relief = ss(26.5, 27.6, w)
        f.update({"both_to": mix(-0.3, 0.05, relief) + 0.2 * laugh, "bb_raise": mix(1.4, 0.6, relief), "bb_tilt": mix(-1.0, -0.5, relief), "m_arch": mix(0.35, -0.28, relief) - 0.32 * laugh, "m_w": 1.9, "m_o": 0.25 * laugh + 0.45 * ha,
                  "both_ti": 0.15 * laugh, "both_px": 0.25 - 0.4 * ss(36.0, 36.4, w)})
        if blink(w, 26.1, 28.9, 30.3, 33.2, 37.2, 40.6) or 34.9 < w < 35.6:
            f["both_open"] = 0.05
    else:
        s["loc"], s["yaw"] = EDGE_S.copy(), -90
        a, b = SAY["steve_null"], SAY["steve_null"] + LEN["steve_null"]
        lk = ss(a + 1.9, a + 2.6, w) * (1 - ss(49.8, 50.6, w))
        p.update({"root_yaw": 0, "hips_drop": 0.93, "chest_lean": -8 + 1.1 * br, "head_nod": 2 + 4 * ss(a, a + 0.6, w) * (1 - ss(a + 1.6, a + 2.2, w)), "head_turn": -8 * (1 - lk) - 34 * lk, "head_tilt": 3 * lk,
                  "arm_sl": {"fwd": -28, "out": 14, "elbow": 4}, "arm_sr": {"fwd": -28, "out": 14, "elbow": 4},
                  "leg_sl": {"fwd": 78, "knee": 58 + 7 * x(w * 1.8), "out": 4}, "leg_sr": {"fwd": 76, "knee": 60 - 7 * x(w * 1.8 + 0.8), "out": 5}})
        f.update({"bb_raise": 0.3, "bb_tilt": -0.35, "m_arch": 0.04, "m_w": 1.7, "both_px": 0.7 * lk})
        if blink(w, 43.6, 45.6, 47.6, 49.7):
            f["both_open"] = 0.05
    s["face"].update(f)


def patch_p(w):
    low = DECK + Vector((1.35, 1.80, 0.34))
    bob = Z * 0.045 * math.sin(w * 2.6)
    if w < WP:
        return low                                           # (out of the way of what we look at: he is resting in the grass)
    if w < WQ:                                               # up into the air again from where he lay, not quite steady
        return low.lerp(DECK + Vector((1.30, 1.90, 1.50)), ss(WP, 39.75, w)) + bob * ss(39, 40, w) + Vector((0.05, 0.02, 0)) * math.sin(w * 7) * ss(WP, 39, w) * (1 - ss(39.2, 40.2, w))
    return Vector((3.75, -25.35, 12.75)) + bob


def patch_q(w):
    if w < WP:
        return Quaternion((0, 0, 1), math.radians(-60)) @ Quaternion((1, 0, 0), math.radians(8))
    if w < WQ:                                               # a wobble; to us; a last look over at them
        yw = mix(-60, 44, ss(WP + 0.15, 39.45, w)) - 38 * ss(40.95, 41.4, w)
        return Quaternion((0, 0, 1), math.radians(yw)) @ Quaternion((0, 1, 0), math.radians(12 * math.sin(w * 5) * (1 - ss(39.2, 40, w)) + 7 * said("patch_did", w))) @ Quaternion((1, 0, 0), math.radians(-4))
    return Quaternion((0, 0, 1), math.radians(-90 + 20 * ss(46.8, 47.4, w))) @ Quaternion((1, 0, 0), math.radians(4))


def duck_walk(w):
    u = lin(36.25, 37.45, w)
    return DECK + (TUFT + Vector((-0.80, -0.45, 0))).lerp(Vector((1.12, -0.98, 0)), u)


# ------------------------------------------------------------------ Null
LUNGE = 69.72


def null_at(w):
    """His root, his lean, his turn."""
    p = LAIR + Z * 0.12 * math.sin(w * 0.9)
    g = max(0.0, w - LUNGE)
    if w >= WW:
        p = p + Vector((0, -mix(0, 0.5, ss(WW, LUNGE, w)) + 0.35 * math.sin(math.pi * lin(LUNGE - 0.28, LUNGE + 0.05, w)) - 11.0 * g ** 1.7, -0.25 * g))
    lean = {"U": 12, "V": 22, "W": 8}[shot(w + V0)] + 26 * ss(0, 0.4, g)
    return p, lean


def head_c(w):
    p, lean = null_at(w)
    a = math.radians(lean)
    h = 12.4 * KN
    return p + Vector((0, -math.sin(a) * h - 0.35, math.cos(a) * h))


def stage(st, t, h):
    v = t - B.T0
    w, k = v - V0, shot(v)
    n, s, p = st["noob"], st["steve"], st["patch"]
    noob(n, w, k if k not in DARK else "R")
    steve(None, s, w, k if k not in DARK else "R")
    p["by_face"], p["hide"] = 0, k in DARK
    p["loc"], p["pitch"], p["roll"], p["yaw"] = patch_p(w), 0, 0, 0
    e = p["eye"]
    rest = 1 - ss(38.6, 39.3, w)
    e.update({"open": 0.75 - 0.25 * rest, "wide": 0.0, "sad": 0.0, "squint": 0.0, "smile": ss(39.55, 39.8, w) * (1 - ss(42, 42.5, w)), "look_y": 0.0})
    if k in "QRS":
        e.update({"open": 0.9, "sad": 0.45 * ss(45.5, 46.5, w)})
    if k in DARK:
        n["loc"] = s["loc"] = R.GONE
    st["cube"].update({"loc": R.GONE, "held": 0.0, "static": 0.0, "shut": 1.0, "glow": 0.0, "quat": Quaternion(), "head_quat": None})
    st["fx"].update({"fog": 0.012 if k in DARK else 0.006, "motes": False, "debris": 0.0, "key": 0.05 if k in DARK else 0.35, "shutter": 0.45 if k in "SW" else 0.3})
    L = []
    warm = "#FFF0DC"
    if k in "LMNOP":
        g = SEAT + Vector((0, 0.3, 1.2))
        L = [{"loc": g + Vector((2.6, -2.4, 1.5)), "to": g, "energy": 85, "color": warm, "size": 2.0}, {"loc": g + Vector((-2.2, -1.0, 1.8)), "to": g, "energy": 40, "color": "#CFE4FF", "size": 1.6}]
    elif k == "R":
        g = Vector((3.8, -27.0, 12.1))
        L = [{"loc": g + Vector((-3.6, 2.4, 2.0)), "to": g, "energy": 80, "color": warm, "size": 2.6}]
    st["lamps"] = L
    wd, lk = st["world"], st["look"]
    if k not in DARK:
        wd.update({"R": 1e5, "band": 4.0, "done": True})
        lk.update({"clean": True})
    if k == "S":
        lk["dark"] = ss(WU - 0.16, WU - 0.02, w)
    if k in DARK:
        lk["dark"] = 1 - ss(WU, WU + 0.5, w) if w < WU + 0.6 else ss(69.84, 69.95, w)           # (his mouth closes over us: dark, and the roar goes on in it to BLACK)


# ------------------------------------------------------------------ what this file brings: the duck, the crack, Null
def tufts(E, L):
    """Tall grass of this world's own, by the fence: the duck comes out of it (it stands there from the first)."""
    import numpy as np
    src = E.W.plants.data
    n = len(src.vertices)
    co = np.empty(n * 3, np.float32)
    src.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    cell = np.floor(co[:, :2]).astype(int)
    key = (cell[:, 0] + 500) * 1000 + cell[:, 1] + 500
    order = np.argsort(key)
    best = None
    for m in np.split(order, np.nonzero(np.diff(key[order]))[0] + 1):
        z = co[m, 2]
        h, s = z.max() - z.min(), np.ptp(co[m, :2], axis=0).min()
        if 0.7 < h < 1.05 and s > 0.6 and (best is None or len(m) > best[0]):
            best = (len(m), key[m[0]], co[m].min(0), co[m].max(0))
    print("TUFT", best, flush=True)
    if best is None:
        return
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(src)
    keep = key == best[1]
    bmesh.ops.delete(bm, geom=[v for v, k in zip(bm.verts, keep) if not k], context="VERTS")
    bmesh.ops.translate(bm, verts=bm.verts, vec=(-(best[2][0] + best[3][0]) / 2, -(best[2][1] + best[3][1]) / 2, -best[2][2]))
    me = bpy.data.meshes.new("duck_tuft")
    bm.to_mesh(me)
    bm.free()
    for m in src.materials:
        me.materials.append(m)
    for i, (x, y, a, s) in enumerate(((0.10, -0.42, 0.3, 1.0), (-0.42, 0.10, 1.9, 0.9), (0.52, -0.55, 2.6, 0.85), (-0.55, -0.60, 4.0, 1.05))):
        ob = bpy.data.objects.new(f"duck_tuft_{i}", me)
        ob.location, ob.rotation_euler, ob.scale = DECK + TUFT + Vector((x, y, 0)), (0, 0, a), (s, s, s)
        E.sc.collection.objects.link(ob)
        L["tufts"].append(ob)
        L["all"].append(ob)


def build(E, L):
    L["tufts"] = []
    tufts(E, L)
    import importlib
    import numpy as np
    if not hasattr(E, "duck"):
        F5 = importlib.import_module("movie_finale5")
        F5._duck(E)
    if not hasattr(E, "null_face"):
        import ep10_entrance as EN
        m, E.null_face = EN._face_material()
        E.null_power = m.node_tree.nodes[m["power"]].inputs[1]
        X = E.X
        X.head.data.materials.clear()
        X.head.data.materials.append(m)
    # the crack: jagged, black in the middle, violet and pink along its edges
    r = random.Random(11)
    hot, L["crack_e"] = B._emit("crack_hot", (0.95, 0.10, 0.85), 5.0)
    core, _ = B._emit("crack_core", (0.02, 0.0, 0.05), 0.4)
    vs, fs, mt = [], [], []

    def branch(p, a, n, wd):
        for i in range(n):
            ln = r.uniform(0.25, 0.5)
            q = p + Vector((math.cos(a), math.sin(a), 0)) * ln
            w2 = wd * (1 - (i + 1) / n) + 0.006
            nrm = Vector((-math.sin(a), math.cos(a), 0))
            p0, p = p, p - Vector((math.cos(a), math.sin(a), 0)) * wd * 0.8          # (into the piece before: no gap where it bends)
            for z, g, mi in ((0.0, 0.05, 1), (0.012, -0.012, 0)):
                j = len(vs)
                vs.extend([tuple(p - nrm * (wd + g) + Z * z), tuple(p + nrm * (wd + g) + Z * z), tuple(q + nrm * (w2 + g) + Z * z), tuple(q - nrm * (w2 + g) + Z * z)])
                fs.append((j, j + 1, j + 2, j + 3))
                mt.append(mi)
            if n > 3 and r.random() < 0.45:
                branch(q, a + r.choice((-1, 1)) * r.uniform(0.6, 1.1), n - i - 2, w2 * 0.6)
            p, wd, a = q, w2, a + r.uniform(-0.55, 0.55)
    for a in (0.2, 2.2, 3.6, 5.0):
        branch(Vector((0, 0, 0)), a, 8, 0.07)
    me = bpy.data.meshes.new("void_crack")
    me.from_pydata(vs, [], fs)
    me.materials.append(hot); me.materials.append(core)
    me.polygons.foreach_set("material_index", np.array(mt, np.int32))
    ob = L["crack"] = bpy.data.objects.new("void_crack", me)
    ob.visible_shadow = False
    E.sc.collection.objects.link(ob)
    L["all"].append(ob)

    def lamp(name, kind, col, size):
        ld = bpy.data.lights.new(name, kind)
        ld.color = col
        if kind == "AREA":
            ld.size = size
        else:
            ld.shadow_soft_size = size
        o = bpy.data.objects.new(name, ld)
        o.visible_camera = False
        E.sc.collection.objects.link(o)
        L["all"].append(o)
        return o
    L["crack_l"] = lamp("crack_light", "POINT", (0.9, 0.15, 0.9), 0.3)
    L["null_l"] = [(lamp("null_pink", "AREA", (1.0, 0.25, 0.85), 4.0), Vector((-5.5, 3.5, 7.5)), 4200), (lamp("null_cyan", "AREA", (0.35, 0.65, 1.0), 4.0), Vector((5.5, 3.0, 6.0)), 2600), (lamp("null_low", "AREA", (0.6, 0.2, 1.0), 3.0), Vector((0.5, -4.5, -2.0)), 260)]
    # his pieces, on their way back to him
    body = bpy.data.materials.get("null_body") or bpy.data.materials.get("leap_null")
    q = B._cube("null_back")
    q.materials.append(body)
    pm, _ = B._emit("null_back_pink", (1.0, 0.08, 0.85), 3.0)
    q2 = B._cube("null_back_pink")
    q2.materials.append(pm)
    L["null_bits"] = []
    for i in range(170):
        o = B._ob(E, f"null_back_{i}", q2 if i % 4 == 0 else q, None)
        d = Vector((r.gauss(0, 1), r.gauss(0, 0.8) - 0.3, r.gauss(0, 1))).normalized()
        L["null_bits"].append((o, d, r.uniform(4.0, 12.0), r.uniform(0.0, 6.0), r.uniform(0.05, 0.26), Vector((r.uniform(-1.6, 1.6), r.uniform(-0.3, 0.3), r.uniform(1.5, 6.6)))))
        L["all"].append(o)


def quiet(E):
    L = E.leap
    for ob in L["tufts"]:
        ob.hide_render = E.sc.frame_current < (B.T0 + 60) * 24
    L["crack"].hide_render = L["crack_l"].hide_render = True
    for it in L["null_bits"]:
        it[0].hide_render = True
    for it in L["null_l"]:
        it[0].hide_render = True
    for ch in E.duck_parts:
        ch.hide_render = True
    for ob in L["well"]:
        if "e0" in ob.data:
            ob.data.energy = ob.data["e0"]
    if "null_faces" in L:
        L["null_faces"][0].default_value = L["null_faces"][1]
    if E.X.root.location.z > -2000:
        E.X.root.location, E.X.root.scale = (0, 0, -3000.0), (0.001,) * 3


def before(E, v):
    Q.place_world(E, True)
    E.cell.scale, E.cell_head.scale = E.light_own[0] * 1.0, E.light_own[1] * 1.0


def duck(E, w, k):
    vis = 36.0 <= w < WU
    for ob in E.leap["tufts"]:
        ob.hide_render = k in DARK
    for ch in E.duck_parts:
        ch.hide_render = not vis
    if not vis:
        return
    N = E.N
    turn0 = 0.0 if E.duck_len_axis == "x" else math.pi / 2
    walk = duck_walk(w)
    d = duck_walk(37.45) - duck_walk(36.25)
    yaw = math.atan2(d.y, d.x) + turn0
    step = math.sin(w * 15) * (36.25 < w < 37.45)
    ground = walk + Z * (E.duck_z0 + 0.02 * abs(step))
    q0 = Quaternion((0, 0, 1), yaw) @ Quaternion((1, 0, 0), math.radians(8 * step))
    tq = N.torso.matrix_world.to_quaternion()
    front = tq @ Vector((0, -1, 0))
    hold = N.torso.matrix_world @ Vector((0, -0.98, 0.62))
    if k in "QRS":
        hold = N.torso.matrix_world @ Vector((0, -0.95, 0.42))
    qh = Quaternion((0, 0, 1), math.atan2(front.y, front.x) - (0.9 if k in "NOP" else -0.5) + turn0) @ Quaternion((1, 0, 0), math.radians(-8))
    a = lin(SCOOP, 37.98, w)                                 # a hop: up beside his leg, over it, down in his lap
    p = ground.lerp(hold, ss(0.12, 0.95, a))
    p.z = mix(ground.z, hold.z, ss(0, 0.55, a)) + 0.34 * math.sin(math.pi * a) - 0.07 * math.sin(math.pi * lin(SCOOP - 0.12, SCOOP + 0.02, w))
    E.duck.location = p
    E.duck.rotation_quaternion = q0.slerp(qh, ss(0.1, 0.95, a)) @ Quaternion((1, 0, 0), math.radians(-16 * math.sin(2 * math.pi * a)))


def null(E, w, k, v):
    import ep10_entrance as EN
    X, L = E.X, E.leap
    p, lean = null_at(w)
    X.root.location, X.root.scale = p, (KN,) * 3
    X.root.rotation_euler = (math.radians(lean), 0, math.radians(3 * math.sin(w * 0.7)))
    for ob in X.root.children_recursive:
        if ob.type == "MESH":
            ob.hide_render = False
    X.glow.hide_render = True
    bm = bpy.data.materials["null_body"]                     # everyone he had taken is free: no faces glow in him any more
    pw = bm.node_tree.nodes[bm["face_power"]].inputs[1]
    if "null_faces" not in L:
        L["null_faces"] = (pw, pw.default_value)
    pw.default_value = 0.0
    for o in (getattr(X, "orbit", None), getattr(X, "orbit2", None)):
        if o is not None:
            for ch in o.children_recursive:
                ch.hide_render = True
    g = max(0.0, w - LUNGE)
    sp = max(said(n_, w) for n_ in ("null_fix", "null_back", "null_finish"))
    twitch = random.Random(int(w * 12) * 31)
    jerk = sum(s_ * (ss(b, b + 0.09, w)) for b, s_ in ((59.35, 1.0), (61.45, -1.5), (64.1, 1.2), (66.95, -1.2), (68.95, 0.8)))      # his head snaps over, and stays there
    X.neck.rotation_euler = (math.radians(mix(16, 4, ss(56.8, 57.6, w)) if k == "U" else 8 - 16 * ss(0, 0.3, g)), math.radians((-11 + 15 * jerk) * (1 - ss(0, 0.25, g))), math.radians(6 * math.sin(w * 0.8) + 5 * jerk))
    up = 0.25 * ss(62.4, 64.6, w) if k == "V" else 0.0     # his arm comes up beside him, whole again, never across his face
    grab = ss(LUNGE - 0.05, LUNGE + 0.28, w)
    for side, s in (("sl", 1), ("sr", -1)):
        one = up if side == "sl" else 0.0
        X.arms[side].rotation_euler = (math.radians(mix(-14, -24, one) - 92 * grab + 3 * math.sin(w * 1.1 + s)), math.radians(s * (mix(10, 58, one) + 6 * grab)), 0)
        X.forearms[side].rotation_euler = (math.radians(mix(-12, -72, one) + 20 * grab), 0, 0)
    sm = ss(69.0, 69.35, w)
    mo = mouth(E, "null", v)
    eyes = 1.0 if not blink(w, 59.3) else 0.2
    if w < 57.62:                                            # two eyes, that blink twice; then the grin, drawn from the middle out
        import numpy as np
        on = w >= 56.55 and not 56.86 <= w < 56.96 and not 57.12 <= w < 57.20
        EN.draw_face(E.null_face, smile=1.0, open_=0.36, wide=0.45, eyes=1.0 if on else 0.0)
        px = np.empty((EN.FH, EN.FW, 4), np.float32)
        E.null_face.pixels.foreach_get(px.ravel())
        far = np.abs(np.arange(EN.FW) - EN.FW // 2) > 14 * lin(57.36, 57.60, w) - 1
        px[::-1][18:, far, :2] = 0
        E.null_face.pixels.foreach_set(px.ravel())
        E.null_face.update()
    elif abs(w - 59.40) < 0.05 or abs(w - 61.50) < 0.05 or abs(w - 66.99) < 0.05:      # two eyes; the grin; a tear as his head snaps
        import numpy as np
        from movie_finale5 import null_face_px
        rnd = random.Random(int(w * 24) * 7919)
        px = null_face_px(("glitch", 1.0), rnd)
        rgba = np.zeros((EN.FH, EN.FW, 4), np.float32)
        rgba[..., 0], rgba[..., 3] = px[:EN.FH, :EN.FW], 1
        E.null_face.pixels.foreach_set(rgba[::-1].ravel())
        E.null_face.update()
    else:
        talk = min(1.0, 1.25 * mo)
        EN.draw_face(E.null_face, smile=1.0, open_=min(1.0, max(0.36 + 0.42 * talk, 0.75 * sm + 0.25 * grab)), wide=0.45 + 0.55 * max(sm, 0.4 * talk), eyes=eyes)
    E.null_power.default_value = (mix(0.16, 0.62, ss(56.9, 58.6, w)) * ss(56.30, 56.55, w)) * (0.86 + 0.28 * mo + 0.4 * sm)
    lit = ss(57.1, 59.2, w) * {"U": 1.0, "V": 1.9, "W": 1.0}[k]
    for ob, rel, en in L["null_l"]:
        ob.hide_render = False
        ob.location = LAIR + rel
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = (LAIR + Z * 4.2 - ob.location).to_track_quat("-Z", "Y")
        ob.data.energy = en * lit
    eye = E.cam.matrix_world.translation
    for i, (ob, d, r0, ph, sz, home) in enumerate(L["null_bits"]):
        s = lin(56.6 + ph, 58.4 + ph, w)                     # each goes home in its own time: he is put together piece by piece
        ob.hide_render = s >= 1.0
        if ob.hide_render:
            continue
        a = X.root.matrix_world @ home
        e = s ** 2.2
        q = a + d * r0 * (1 - e) + Vector((math.sin(w * 0.8 + ph), math.cos(w * 0.7 + ph), math.sin(w * 0.6 + 2 * ph))) * 0.35 * (1 - e)
        ob.location = q
        ob.rotation_quaternion = Quaternion(d, 1.4 * w + ph)
        ob.scale = (sz * (1 - 0.6 * e),) * 3
        ob.hide_render = (q - eye).length < 2.6


def effects(E, t):
    import ep10_p13_patch as P13
    v, L = t - B.T0, E.leap
    w, k = v - V0, shot(v)
    Q.effects(E, B.T0 + (Q.END - 0.01 if k not in DARK else Q.VK - 0.01))
    for it in L["piece_r"]:
        it[0].hide_render = True
    for ob in (E.cell, E.cell_head, E.cell_glow):
        ob.hide_render = True
    Q.glass(E, True)
    root = E.Pt.root
    root.rotation_mode = "QUATERNION"
    root.rotation_quaternion, root.location = patch_q(w), patch_p(w)
    bpy.context.view_layer.update()
    m = root.matrix_world.copy()
    for side in ("r", "l"):
        P13.chain(E, side, m, *P13.rest_pose(side), 0.0)
    if k in DARK:
        eye = E.cam.matrix_world.translation
        hd = head_c(w)
        for ob in L["clouds"]:
            ray = hd - eye
            at = (ob.location - eye).dot(ray) / ray.length_squared
            ob.hide_render = (ob.location - eye).length < 2.2 * max(ob.scale) or (0 < at < 1.25 and (ob.location - eye - ray * at).length < 3.4 + max(ob.scale)) or ob.name.startswith("leap_bank") or (ob.location - LAIR).length < 24
        for ob in (E.W.sun, E.I.sun, E.key, E.fog):
            ob.hide_render = True
        dim = 0.008 + 0.018 * ss(57.0, 59.5, w)              # (the black he had behind him the first time)
        for i, ob in enumerate(L["well"]):
            if "e0" not in ob.data:
                ob.data["e0"] = ob.data.energy
            ob.data.energy = ob.data["e0"] * dim
        null(E, w, k, v)
        return
    Q.hole(E, None, v, shut=True)
    for ob in E.light_ground:
        ob.hide_render = False
    duck(E, w, k)
    on = k == "S"
    L["crack"].hide_render = L["crack_l"].hide_render = not on
    if on:
        b = beat(w)
        L["crack"].location, L["crack"].scale = CRACK, (1 + 0.25 * ss(54.5, 55.9, w),) * 3
        L["crack_e"].inputs["Strength"].default_value = 1.6 + 4.5 * b
        L["crack_l"].location, L["crack_l"].data.energy = CRACK + Z * 0.6, 14 + 90 * b


def glow(E, path, v):
    """The glow round what shines in the dark; the fades."""
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    from PIL import Image
    w, k = v - V0, shot(v)
    a = np.asarray(Image.open(path).convert("RGB"), np.float32) / 255
    h, W = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:W].astype(np.float32)

    def halo(p, size, amp, col):
        nonlocal a
        q = world_to_camera_view(E.sc, E.cam, p)
        if q.z < 0.2:
            return
        r = np.hypot(xx - q.x * W, yy - (1 - q.y) * h) / (E.cam.data.lens / 36 * W / q.z * size)
        a = 1 - (1 - a) * (1 - np.clip((amp * np.exp(-r * r))[..., None] * np.array(col, np.float32), 0, 1))
    if k == "S":
        halo(CRACK, 1.5, 0.10 + 0.32 * beat(w), (0.95, 0.25, 0.95))
    if k in DARK:
        q = world_to_camera_view(E.sc, E.cam, head_c(w) - Z * (1.6 if k == "V" else 0.6))
        rr = np.hypot(xx - q.x * W, yy - (1 - q.y) * h) / (E.cam.data.lens / 36 * W / max(0.3, q.z))
        a = a * (1 - (1 - 0.12 * ss(57.0, 60.0, w)) * (1 - np.exp(-(rr / (4.6 if k == "V" else 3.0)) ** 2)))[..., None]     # the dark round him
        halo(head_c(w), 2.2, 0.15 * ss(57.0, 58.6, w) * (1 + 0.8 * mouth(E, "null", v)), (0.95, 0.12, 0.90))
    dk = E.st["look"].get("dark") or 0
    if dk:
        a = a * (1 - dk)
    Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(path)
