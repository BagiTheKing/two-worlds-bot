"""Finale 5/5, after the rescue (rescue.py): the same world, the same clock. w = v - 45: the seconds of 5/5. Built from the creator's
own Short (story/movie/finale5_v4.md): they stand face to face where they came down, and Null answers from under their feet.

L 28.20 the Noob, close: "...So. I'm back?"
M 31.20 Steve, close: "You jumped off a cliff."
N 33.95 the Noob: "...Technically, a bridge."; a quack
O 37.00 the duck, out of the tall grass, big in front of us; he runs to it: "MY DUCK!"
P 41.70 Patch, close: "We did it, guys."
R 44.10 the four of them in the grass: "What do you think happens to Null... in the void?"
S 50.00 the same shot: over his answer the lens leaves them and goes down, through the grass, the earth, the stone, into the dark
U 53.00 two eyes; his pieces come back to him: "All I wanted was to fix this world."
V 59.10 all of him, over us: "I'll be back."
W 62.10 his face: "And next time, I'll finish it."; the grin; and he comes for us

No camera noise. Null's own shots (U V W) keep a clock of their own: the film's + NO.
leap.py hands every picture from rescue.END on to this file."""
import math
import random

import bpy
from mathutils import Quaternion, Vector

import leap as B
import leap_light as Q
import rescue as R
from leap import Z, keys, lin, mix, ss
from rescue import flow

V0 = 45.0
WL, WM, WN, WO, WP, WR, WS, WU, WV, WW, BLACK, END = 28.20, 31.20, 33.95, 37.00, 41.70, 44.10, 50.00, 53.00, 59.10, 62.10, 67.45, 68.00
STARTS = (WM, WN, WO, WP, WR, WS, WU, WV, WW)
CUTS = [V0 + x for x in (WL,) + STARTS]
SAY = {"noob_back": 28.60, "steve_jumped": 31.55, "noob_bridge": 34.35, "noob_duck": 38.75, "patch_did": 42.15, "steve_null": 44.75, "noob_void": 48.85,
       "null_fix": 54.50, "null_back": 59.75, "null_finish": 62.80}
LEN = {"noob_back": 2.48, "steve_jumped": 2.05, "noob_bridge": 2.02, "noob_duck": 1.44, "patch_did": 1.33, "steve_null": 3.24, "noob_void": 2.68, "null_fix": 3.8, "null_back": 2.17, "null_finish": 3.73}
NO = 3.0                                                     # Null's clock: the film's + this
NU, NV, NW = WU + NO, WV + NO, WW + NO
DARK = "UVW"
LAND = R.LAND
AT_S, AT_N = LAND + Vector((-1.20, 0, 0)), LAND + Vector((0.84, 0, 0))
SIT_S, SIT_N = LAND + Vector((-0.66, -1.0, 0)), LAND + Vector((0.56, -1.0, 0))
QUACK, TURN, RUN0, RUN1, SCOOP, INARMS = 36.45, 37.05, 37.55, 38.35, 38.72, 39.16
DUCK0, DUCK1 = LAND + Vector((2.75, -2.55, 0)), LAND + Vector((0.60, -2.02, 0))      # out of the tall grass, and where he meets it
NEXT = LAND + Vector((0.60, -1.12, 0))
TUFT = LAND + Vector((2.85, -2.45, 0))
WELL = LAND + Vector((0.0, -3.0, 0.0))                       # where the lens goes through the ground
LAIR = Q.DEEP + Vector((0, 0, 9.0))                          # where he was blown apart
KN = 0.62                                                    # his size there
SP = 0.483                                                   # the Noob's scale


def shot(v):
    return "LMNOPRSUVW"[sum(v - V0 >= x - 1e-6 for x in STARTS)]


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
def lens_r(w):
    u = ss(WR, WS + 0.6, w)
    return LAND + Vector((mix(0.30, 0.04, u), mix(-4.75, -4.20, u), mix(0.92, 0.98, u)))


def down(w):
    """S: from the four of them to the grass, through it, and down: where, and how far the look has turned (0 level, 90 straight down)."""
    p = flow(w, [(WS - 0.4, lens_r(WS - 0.4)), (WS, lens_r(WS)), (50.65, LAND + Vector((0.03, -3.62, 0.88))), (51.15, WELL + Z * 0.22), (51.42, WELL - Z * 2.2), (51.9, WELL - Z * 10.5), (52.5, WELL - Z * 27.0), (WU, WELL - Z * 46.0)])
    return p, flow(w, [(WS - 0.2, 0.0), (WS, 0.6), (50.55, 34.0), (51.05, 82.0), (51.3, 90.0), (WU, 90.0)])


def camera_at(v):
    w, k = v - V0, shot(v)
    if k in "LN":                                            # he has Steve before him; we stand at Steve's elbow
        u = ss(WL, WM, w) if k == "L" else ss(WN, WO, w)
        a, b = ((-1.55, -0.98, 1.70), (-1.38, -0.86, 1.68)) if k == "L" else ((-1.36, -0.84, 1.68), (-1.24, -0.80, 1.66))
        h = AT_N + Vector((-0.30, 0, 1.66))
        loc = AT_N + Vector(a).lerp(Vector(b), u)
        return {"loc": loc, "look": AT_N + Vector((-0.02, 0.06, 1.62)), "lens": 33, "fstop": 2.6, "focus": (h - loc).length}
    if k == "M":
        u = ss(WM, WN, w)
        h = AT_S + Vector((0.26, 0, 1.72))
        loc = AT_S + Vector((mix(1.52, 1.34, u), mix(-0.92, -0.80, u), 1.74))
        return {"loc": loc, "look": AT_S + Vector((0.02, 0.05, 1.68)), "lens": 34, "fstop": 2.6, "focus": (h - loc).length}
    if k == "O":                                             # down in the grass with the duck; and up with it into his arms
        u = ss(38.65, 39.7, w)
        loc = LAND + Vector((mix(-0.35, -0.55, u), mix(-3.95, -4.15, u), mix(0.34, 1.02, u)))
        look = LAND + flow(w, [(WO, Vector((1.05, -1.6, 0.72))), (38.1, Vector((0.72, -1.5, 0.66))), (39.5, Vector((0.40, -1.1, 1.52))), (40.3, Vector((0.38, -1.1, 1.50))), (41.0, Vector((0.32, -1.1, 1.24))), (WP, Vector((0.30, -1.1, 1.22)))])
        return {"loc": loc, "look": look, "lens": 25, "fstop": 5.0, "focus": (duck_walk(w).lerp(NEXT + Z * 1.2, u) - loc).length}
    if k == "P":
        u, p = ss(WP, WR, w), patch_p(w)
        loc = LAND + Vector((mix(-0.02, -0.08, u), mix(-1.05, -0.88, u), mix(2.22, 2.26, u)))
        return {"loc": loc, "look": p + Vector((0.0, 0, -0.05)), "lens": 30, "fstop": 3.2, "focus": (p - loc).length - 0.2}
    if k == "R":
        return {"loc": lens_r(w), "look": LAND + Vector((0.0, -1.0, 1.07)), "lens": 28, "fstop": 5.0, "focus": 3.4}
    if k == "S":
        p, a = down(w)
        d0 = (LAND + Vector((0.0, -1.0, 1.07)) - lens_r(w)).normalized()
        e = math.radians(a)
        d = Vector((d0.x * math.cos(e), d0.y * math.cos(e), d0.z * math.cos(e) - math.sin(e))).normalized()
        up = (Vector((0, math.sin(e), math.cos(e)))).normalized()
        turn = Quaternion(d, math.radians(28 * ss(51.4, WU, w)))
        return {"loc": p, "look": p + d * 3.0, "lens": 28 - 5 * ss(51.0, 52.0, w), "fstop": mix(5.0, 11.0, ss(WS, 51.0, w)), "focus": mix(3.4, 2.0, ss(WS, 51.0, w)), "up": turn @ up}
    w += NO
    hd = head_c(w)
    if k == "U":                                             # out of the dark, nearer and nearer
        u = ss(NU, NV + 0.6, w)
        loc = hd + Vector((mix(0.9, 0.1, u), -mix(10.5, 5.6, u), mix(-0.7, -0.45, u)))
        return {"loc": loc, "look": hd + Vector((0, 0, mix(-0.9, -0.2, u))), "lens": 34, "fstop": 6.0, "focus": (hd - loc).length}
    if k == "V":                                             # from under his hand
        u = ss(NV, NW, w)
        loc = LAIR + Vector((mix(-3.4, -2.5, u), mix(-8.4, -7.2, u), mix(-0.9, -0.55, u)))
        return {"loc": loc, "look": LAIR + Vector((0.1, -1.4, 5.75)), "lens": 21, "roll": mix(-6, -3, u), "fstop": 8.0, "focus": 9.0}
    u = ss(NW, 69.5, w)
    g = max(0.0, w - LUNGE)
    loc = LAIR + Vector((mix(-0.5, 0.05, u), -mix(6.6, 4.9, u), 5.5))
    return {"loc": loc, "look": hd + Vector((0, 0, 0.05)), "lens": mix(38, 24, ss(0, 0.35, g)), "fstop": 7.0, "focus": max(0.6, (hd - loc).length - 0.8), "roll": 3 * math.sin(0.9 * w)}


# ------------------------------------------------------------------ the three of them
def noob(n, w, k):
    x, pi = math.sin, math.pi
    br = x(w * 1.9)
    f = {"both_h": 1.6, "both_ps": 1.0, "both_open": 1.0, "both_to": -0.10, "both_ti": 0.05, "both_tm": 0.0, "both_px": 0.0, "both_py": 0.0, "m_arch": -0.10, "m_w": 1.5, "m_o": 0.0}
    n["quat"], n["yaw"], n["loc"] = None, -84.0, AT_N.copy()
    if k in "LMN":                                           # his hands; Steve; and what he did
        hands = ss(28.35, 28.7, w) * (1 - ss(29.45, 29.85, w))
        shrug = ss(29.75, 30.05, w) * (1 - ss(30.75, 31.2, w))
        bs = SAY["noob_bridge"]
        point = ss(bs - 0.12, bs + 0.28, w) * (1 - ss(bs + 1.9, bs + 2.25, w))
        sly = ss(bs + 0.95, bs + 1.25, w) * (1 - ss(QUACK, QUACK + 0.2, w))
        q = ss(QUACK + 0.02, QUACK + 0.22, w)
        n["pose"] = {"chest_lean": 1.2 * br + 4 * hands - 4 * shrug - 3 * point, "head_nod": 20 * hands - 4 * shrug - 5 * point + 9 * q, "head_tilt": 7 * shrug + 9 * sly, "head_turn": -46 * q,
                     "arm_sl": {"fwd": 5 + 62 * hands + 34 * shrug, "out": 8 - 4 * hands + 26 * shrug}, "arm_sr": {"fwd": 5 + 62 * hands + 34 * shrug + 112 * point + 4 * x((w - bs) * 6) * point, "out": 8 - 4 * hands + 26 * shrug + 6 * point},
                     "leg_sl": {"fwd": 2, "out": 2}, "leg_sr": {"fwd": -2, "out": 2}}
        daze = 1 - ss(29.0, 29.9, w)
        f.update({"both_open": mix(1.0, 0.72, daze), "both_h": mix(1.6, 1.85, q), "both_to": -0.10 - 0.12 * daze, "both_py": -0.6 * hands - 0.3 * q, "both_px": 0.7 * q, "m_arch": mix(mix(-0.04, 0.10, daze), -0.55, sly), "m_w": mix(1.45, 2.0, sly), "m_o": 0.10 * q})
        if blink(w, 28.30, 29.62, 31.0, 32.6, 34.2, QUACK) or (sly > 0.6 and w < bs + 2.0):
            f["both_open"] = 0.0
    elif k in "OP":
        t = ss(TURN, TURN + 0.42, w)
        run = lin(RUN0, RUN1, w)
        go = ss(0, 0.15, run) * (1 - ss(0.86, 1, run))
        n["loc"] = AT_N.lerp(NEXT, ss(0, 1, run) * 0.5 + run * 0.5) + Z * 0.05 * abs(x(w * 15.5)) * go
        n["yaw"] = mix(-84.0, 4.0, t) - 10 * ss(41.0, 41.8, w)
        bend = ss(RUN1 - 0.08, SCOOP - 0.04, w) * (1 - ss(SCOOP + 0.04, INARMS + 0.12, w))
        hold = ss(SCOOP, SCOOP + 0.12, w)
        high = ss(39.05, 39.45, w) * (1 - ss(40.25, 40.7, w))            # up, for everyone to see
        hug = ss(40.35, 40.8, w)
        st_ = x(w * 15.5) * go
        gasp = ss(TURN, TURN + 0.2, w) * (1 - go) * (1 - ss(RUN1 - 0.1, RUN1, w))
        n["pose"] = {"chest_lean": 8 * go + 58 * bend - 8 * high + 3 * hug + br, "hips_drop": 0.42 * bend, "head_nod": 14 * bend - 6 * high + 16 * hug, "head_tilt": 10 * hug, "chest_side": 5 * x((w - 40.4) * 5.2) * hug * (1 - ss(41.6, 42.2, w)),
                     "arm_sl": {"fwd": 5 + 48 * gasp - 34 * st_ + 62 * bend + (62 + 100 * high) * hold * (1 - bend), "out": 8 + 14 * gasp - 16 * max(hold, bend)},
                     "arm_sr": {"fwd": 5 + 48 * gasp + 34 * st_ + 62 * bend + (62 + 100 * high) * hold * (1 - bend), "out": 8 + 14 * gasp - 16 * max(hold, bend)},
                     "leg_sl": {"fwd": 40 * st_ + 26 * bend, "out": 3}, "leg_sr": {"fwd": -40 * st_ - 10 * bend, "out": 3}}
        joy = ss(TURN, TURN + 0.3, w)
        f.update({"both_h": mix(1.95, 1.65, ss(39.5, 40.2, w)), "m_arch": mix(-0.1, -0.62, joy), "m_w": 2.0, "m_o": 0.35 * joy * (1 - ss(40.2, 40.6, w)), "both_to": 0.0, "both_py": -0.4 * (1 - t) + 0.25 * high})
        if blink(w, 37.02) or hug * (1 - ss(41.4, 41.6, w)) > 0.5:
            f["both_open"] = 0.0
        if k == "P":                                         # up at Patch
            n["pose"].update({"head_nod": -14, "head_turn": 40})
    else:                                                    # in the grass, the duck in his lap
        n["yaw"], n["loc"] = 4.0, SIT_N.copy()
        a, e = SAY["noob_void"], SAY["steve_null"] + LEN["steve_null"]
        to_s = ss(45.3, 45.9, w) * (1 - ss(e + 0.15, e + 0.75, w))
        dn = ss(e + 0.35, e + 0.95, w)                       # the smile goes; he looks at the grass between his feet, and into it
        n["pose"] = {"hips_drop": 1.5, "leg_sl": {"fwd": 87, "out": 8}, "leg_sr": {"fwd": 85, "out": 9}, "chest_lean": 2 + 1.3 * br + 5 * dn, "head_nod": 2 + 17 * dn, "head_turn": 34 * to_s, "head_tilt": 5 * to_s,
                     "arm_sl": {"fwd": 54 + 2 * br, "out": -13}, "arm_sr": {"fwd": 54 + 2 * br, "out": -13}}
        f.update({"m_arch": mix(-0.42, 0.06, dn), "m_w": mix(1.8, 1.3, dn), "both_px": -0.6 * to_s, "both_py": -0.55 * dn, "both_open": 0.0 if blink(w, 44.9, 46.4, e + 0.45, 50.1) else mix(1.0, 0.85, dn)})
    n["face"].update(f)


def steve(E, s, w, k):
    p = s.setdefault("pose", {})
    p.clear()
    x = math.sin
    br = x(w * 1.75 + 1)
    s["lean"], s["roll"], s["loc"], s["yaw"] = 0.0, 0.0, AT_S.copy(), 84.0
    f = {"both_ps": 1.0, "both_to": -0.05, "both_ti": 0.0, "both_tm": 0.0, "both_px": 0.0, "both_py": 0.0, "both_h": 1.55, "both_open": 1.0, "bb_raise": 0.5, "bb_tilt": -0.5, "bb_arch": 0.2, "m_o": 0.0, "m_w": 1.7, "m_arch": 0.12}
    if k in "LMN":                                           # flat: he has no words left but these
        a = SAY["steve_jumped"]
        t_ = ss(a - 0.05, a + 0.25, w) * (1 - ss(a + 1.75, a + 2.2, w))
        pt = ss(a + 0.95, a + 1.2, w) * (1 - ss(a + 1.9, a + 2.3, w))       # back up there, with his thumb
        hit = math.exp(-((w - a - 0.35) / 0.13) ** 2) + math.exp(-((w - a - 1.35) / 0.13) ** 2)
        stare = ss(a + 2.05, a + 2.3, w)
        p.update({"root_yaw": 0, "hips_drop": 0.0, "chest_lean": 3 + 1.1 * br + 3 * hit, "head_nod": 3 + 5 * hit, "head_turn": 5 * x((w - a) * 5.2) * t_ * (1 - pt), "head_tilt": 5 * stare,
                  "arm_sr": {"fwd": 8 + 44 * t_ * (1 - pt), "out": 9 + 16 * t_, "elbow": 14 + 48 * t_}, "arm_sl": {"fwd": 8 + 44 * t_ + 60 * pt, "out": 9 + 16 * t_ + 16 * pt, "elbow": 14 + 48 * t_ + 34 * pt}, "leg_sl": {"fwd": 3}, "leg_sr": {"fwd": -3}})
        f.update({"bb_raise": 0.55 - 0.5 * stare, "bb_tilt": -0.75 + 0.55 * stare, "m_arch": 0.24 - 0.06 * stare, "both_open": 1.0 - 0.28 * stare})
        if blink(w, 28.9, 31.4, a + 2.12, 35.0):
            f["both_open"] = 0.05
    elif k in "OP":
        t = ss(37.1, 37.7, w)
        up = float(k == "P")
        smile = ss(39.7, 40.3, w)
        s["yaw"] = mix(84.0, 44.0, t)
        shake_ = x((w - 38.9) * 6.0) * ss(38.9, 39.2, w) * (1 - ss(39.9, 40.3, w))
        p.update({"root_yaw": 0, "hips_drop": 0.0, "chest_lean": 3 + br - 3 * smile, "head_nod": 14 * t * (1 - ss(38.7, 39.2, w)) - 16 * up, "head_turn": 8 * shake_ - 26 * up, "head_tilt": 5 * smile,
                  "arm_sr": {"fwd": 8, "out": 9, "elbow": 16}, "arm_sl": {"fwd": 8, "out": 9, "elbow": 16}, "leg_sl": {"fwd": 3}, "leg_sr": {"fwd": -3}})
        f.update({"m_arch": mix(0.10, -0.42, smile), "m_w": mix(1.6, 2.0, smile), "bb_raise": mix(0.2, 0.7, smile), "bb_tilt": -0.35, "both_open": 1 - 0.3 * abs(shake_) - 0.15 * smile, "both_py": 0.35 * up})
        if blink(w, 37.5, 39.0, 41.0, 43.2):
            f["both_open"] = 0.05
    else:
        s["loc"], s["yaw"] = SIT_S.copy(), -3
        a, b = SAY["steve_null"], SAY["steve_null"] + LEN["steve_null"]
        lk = ss(a + 1.95, a + 2.6, w) * (1 - ss(b + 0.9, b + 1.6, w))
        far = 1 - lk
        p.update({"root_yaw": 0, "hips_drop": 0.90, "chest_lean": -7 + 1.1 * br, "head_nod": -3 * far + 5 * ss(b + 1.0, b + 1.7, w), "head_turn": -36 * lk + 5 * far, "head_tilt": 3 * lk,
                  "arm_sl": {"fwd": -30, "out": 16, "elbow": 4}, "arm_sr": {"fwd": -30, "out": 16, "elbow": 4}, "foot_sl": {"y": -0.62}, "foot_sr": {"x": 0.16, "y": -0.57}})        # (knees up, his shoes flat on the grass: turned up, this rig crushes them)
        f.update({"bb_raise": 0.45, "bb_tilt": -0.55, "m_arch": 0.10, "m_w": 1.6, "both_px": 0.6 * lk, "both_py": 0.2 * far - 0.5 * ss(b + 1.0, b + 1.7, w)})
        if blink(w, 45.6, 47.2, 49.3):
            f["both_open"] = 0.05
    s["face"].update(f)


def patch_p(w):
    bob = Z * 0.035 * math.sin(w * 2.4)
    if w < WP:
        return LAND + Vector((-0.16 * ss(WL, 37.5, w), 0.75, 2.50)) + bob
    if w < WR:
        return LAND + Vector((-0.20, 0.42, 2.40)) + bob
    return LAND + Vector((-0.02, -0.42, 2.10)) + bob * 0.8


def patch_q(w):
    if w < WO:
        yw, pt = 24 * ss(29.0, 29.5, w) - 50 * ss(31.6, 32.1, w) + 50 * ss(34.3, 34.8, w), 6
    elif w < WP:
        yw, pt = 20, 10
    elif w < WR:                                             # to one, to the other, to both
        yw, pt = -24 + 44 * ss(42.35, 42.8, w) - 34 * ss(43.2, 43.6, w), 7
    else:
        yw, pt = -12 * ss(45.0, 45.6, w) + 26 * ss(48.6, 49.2, w), 8
    nod = 7 * said("patch_did", w) * math.sin((w - SAY["patch_did"]) * 8)
    return Quaternion((0, 0, 1), math.radians(yw)) @ Quaternion((0, 1, 0), math.radians(4 * math.sin(w * 1.7) + nod)) @ Quaternion((1, 0, 0), math.radians(pt))


def duck_walk(w):
    return DUCK0.lerp(DUCK1, lin(36.95, 38.30, w))


# ------------------------------------------------------------------ Null
LUNGE = 69.72


def null_at(w):
    """His root, his lean, his turn."""
    p = LAIR + Z * 0.12 * math.sin(w * 0.9)
    g = max(0.0, w - LUNGE)
    if w >= NW:
        p = p + Vector((0, -mix(0, 0.5, ss(NW, LUNGE, w)) + 0.35 * math.sin(math.pi * lin(LUNGE - 0.28, LUNGE + 0.05, w)) - 11.0 * g ** 1.7, -0.25 * g))
    lean = {"U": 12, "V": 22, "W": 8}["UVW"[(w >= NV - 1e-6) + (w >= NW - 1e-6)]] + 26 * ss(0, 0.4, g)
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
    e.update({"open": 0.9, "wide": 0.0, "sad": 0.0, "squint": 0.0, "smile": ss(38.8, 39.1, w), "look_y": 0.0})
    if k in "RS":
        e.update({"smile": 1 - ss(46.6, 47.0, w), "sad": 0.5 * ss(48.6, 49.2, w)})
    if k in DARK:
        n["loc"] = s["loc"] = R.GONE
    st["cube"].update({"loc": R.GONE, "held": 0.0, "static": 0.0, "shut": 1.0, "glow": 0.0, "quat": Quaternion(), "head_quat": None})
    st["fx"].update({"fog": 0.012 if k in DARK else 0.006, "motes": False, "debris": 0.0, "key": 0.05 if k in DARK else 0.35, "shutter": 0.5 if k in "SW" else 0.3})
    L = []
    warm = "#FFF0DC"
    if k in "LMN":                                           # the sun side, a little stronger than it is; and a rim off the hill
        g, sx = (AT_S, 1) if k == "M" else (AT_N, -1)
        g = g + Z * 1.6
        L = [{"loc": g + Vector((2.3 * sx, -1.9, 1.0)), "to": g, "energy": 62, "color": warm, "size": 1.8}, {"loc": g + Vector((-1.6 * sx, 1.7, 1.5)), "to": g, "energy": 26 if k == "M" else 60, "color": "#FFE2B0", "size": 1.2}]
    elif k == "O":
        g = LAND + Vector((0.4, -1.3, 0.9))
        L = [{"loc": g + Vector((-2.6, -3.4, 1.8)), "to": g, "energy": 150, "color": warm, "size": 2.4}, {"loc": g + Vector((2.6, 3.0, 2.6)), "to": g, "energy": 110, "color": "#FFE2B0", "size": 1.8}]
    elif k == "P":
        g = patch_p(w)
        L = [{"loc": g + Vector((-1.9, -2.2, 0.9)), "to": g, "energy": 48, "color": warm, "size": 1.6}]
    elif k in "RS" and camera_at(v)["loc"].z > LAND.z + 0.05:
        g = LAND + Vector((0, -1.0, 1.1))
        L = [{"loc": g + Vector((-2.4, -3.4, 1.5)), "to": g, "energy": 120, "color": warm, "size": 2.4}, {"loc": g + Vector((2.4, 2.8, 2.2)), "to": g, "energy": 110, "color": "#FFE2B0", "size": 1.8}]
    elif k == "S":                                           # inside the ground: our own light, going out; and a violet one, coming up
        c = camera_at(v)["loc"]
        d = WELL.z - c.z
        L = [{"loc": Vector((c.x, c.y, min(c.z + 0.8, WELL.z - 0.12))), "to": c - Z * 4, "energy": 85 * (1 - ss(4.0, 24.0, d)), "color": "#FFE6C8", "size": 1.2}, {"loc": c - Z * 13.0, "to": c, "energy": 900 * ss(5.0, 22.0, d) * (1 - ss(30, 44, d)), "color": "#A22BFF", "size": 2.0}]
    st["lamps"] = L
    wd, lk = st["world"], st["look"]
    if k not in DARK:
        wd.update({"R": 1e5, "band": 4.0, "done": True})
        lk.update({"clean": True})
    if k == "S":
        lk["dark"] = max(ss(WU - 0.50, WU - 0.05, w), 0.72 * ss(50.98, 51.2, w) if camera_at(v)["loc"].z >= WELL.z + 0.02 else 0.0)        # (our own shadow on the grass, as we go into it)
    if k in DARK:
        lk["dark"] = 1 - ss(WU, WU + 0.5, w) if w < WU + 0.6 else ss(69.84, 69.95, w + NO)           # (his mouth closes over us: dark, and the roar goes on in it to BLACK)


# ------------------------------------------------------------------ what this file brings: the duck, the way down, Null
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
        ob.location, ob.rotation_euler, ob.scale = TUFT + Vector((x, y, 0)), (0, 0, a), (s, s, s)
        E.sc.collection.objects.link(ob)
        L["tufts"].append(ob)
        L["all"].append(ob)


def well(E, L):
    """The way down (S): what the world is made of under the grass, thinning out into nothing."""
    r = random.Random(29)
    mats = {q: next(m for m in E.W.terrain.data.materials if m and m.name.startswith(q)) for q in ("w_dirt", "w_stone", "w_andesite")}
    black = bpy.data.materials.new("well_black")
    black.use_nodes = True
    nt = black.node_tree
    nt.nodes.clear()
    o, em = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.006, 0.0, 0.014, 1)
    nt.links.new(em.outputs[0], o.inputs[0])
    vs, fs, mt = [], [], []
    names = list(mats)

    def block(i, j, d, m):
        n, a = len(vs), 0.499
        vs.extend((i + x, j + y, -d + z) for z in (-1, 0) for x, y in ((-a, -a), (a, -a), (a, a), (-a, a)))
        for f in ((4, 5, 6, 7), (3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            fs.append(tuple(n + q for q in f))
            mt.append(m)
    ring = [(i, j) for i in range(-3, 4) for j in range(-3, 4) if max(abs(i), abs(j)) >= 2]
    for d in range(0, 40):
        keep = 1.0 if d < 15 else max(0.0, 1 - (d - 15) / 22) ** 1.4
        for i, j in ring:
            inner = max(abs(i), abs(j)) == 2
            if d and inner and r.random() < 0.42 or r.random() > keep:         # (rough walls: one row or two)
                continue
            m = 0 if d < 4 + (r.random() < 0.4) else 2 if r.random() < 0.22 else 1
            block(i, j, d, m)
        if 2 < d < 34 and r.random() < 0.34:                 # a ledge, now and then
            i, j = r.choice(((1, 1), (-1, 1), (1, -1), (-1, -1)))
            block(i, j, d, 0 if d < 4 else 1)
    me = bpy.data.meshes.new("the_way_down")
    me.from_pydata(vs, [], fs)
    for q in names:
        me.materials.append(mats[q])
    me.polygons.foreach_set("material_index", mt)
    uv = me.uv_layers.new(name="UVMap")
    for f in me.polygons:
        for l, c in zip(f.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[l].uv = c
    at = me.attributes.new("restore_f", "FLOAT", "FACE")
    at.data.foreach_set("value", [1.0] * len(me.polygons))
    n, h = 24, 9.0
    P = [(h * math.cos(2 * math.pi * i / n), h * math.sin(2 * math.pi * i / n), z) for z in (0.03, -75.0) for i in range(n)]
    mb = bpy.data.meshes.new("the_dark_round_it")
    mb.from_pydata(P, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n)), tuple(range(n))])
    mb.materials.append(black)
    L["well_down"] = []
    for x in (me, mb):
        ob = bpy.data.objects.new(x.name, x)
        ob.location = WELL
        ob.visible_shadow = x is me
        E.sc.collection.objects.link(ob)
        L["well_down"].append(ob)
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
    r = random.Random(11)
    well(E, L)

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
        ob.hide_render = E.sc.frame_current < (B.T0 + V0 + R.WJ) * 24
    for ob in L["well_down"]:
        ob.hide_render = True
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
    vis = 36.3 <= w < WU
    for ob in E.leap["tufts"]:
        ob.hide_render = k in DARK
    for ch in E.duck_parts:
        ch.hide_render = not vis
    if not vis:
        return
    N = E.N
    turn0 = 0.0 if E.duck_len_axis == "x" else math.pi / 2
    d = DUCK1 - DUCK0
    go = 36.55 < w < 38.25
    step = math.sin(w * 13) * go
    ground = duck_walk(w) + Z * (E.duck_z0 + 0.03 * abs(step))
    yaw = math.atan2(d.y, d.x) + turn0 - math.radians(48) * ss(38.2, 38.5, w)        # (it looks up at us as he comes)
    q0 = Quaternion((0, 0, 1), yaw) @ Quaternion((1, 0, 0), math.radians(9 * step))
    front = N.torso.matrix_world.to_quaternion() @ Vector((0, -1, 0))
    high = ss(39.05, 39.45, w) * (1 - ss(40.25, 40.7, w))
    hug = ss(40.35, 40.8, w)
    hold = N.torso.matrix_world @ (Vector((0, -0.95, 0.42)) if k in "RS" else Vector((0, -1.12 + 0.50 * high + 0.14 * hug, 0.42 + 2.75 * high)))
    qh = Quaternion((0, 0, 1), math.atan2(front.y, front.x) - (-0.35 if k in "RS" else 0.75) + turn0) @ Quaternion((1, 0, 0), math.radians(-6))
    a = lin(SCOOP, INARMS, w)
    E.duck.location = ground.lerp(hold, ss(0, 1, a))
    E.duck.rotation_quaternion = q0.slerp(qh, ss(0.1, 0.95, a))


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
    sp = max(said(n_, w - NO) for n_ in ("null_fix", "null_back", "null_finish"))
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
    R.matt(E)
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
        hd = head_c(w + NO)
        for ob in L["clouds"]:
            ray = hd - eye
            at = (ob.location - eye).dot(ray) / ray.length_squared
            ob.hide_render = (ob.location - eye).length < 2.2 * max(ob.scale) or (0 < at < 1.25 and (ob.location - eye - ray * at).length < 3.4 + max(ob.scale)) or ob.name.startswith("leap_bank") or (ob.location - LAIR).length < 24
        for ob in (E.W.sun, E.I.sun, E.key, E.fog):
            ob.hide_render = True
        dim = 0.008 + 0.018 * ss(57.0, 59.5, w + NO)         # (the black he had behind him the first time)
        for i, ob in enumerate(L["well"]):
            if "e0" not in ob.data:
                ob.data["e0"] = ob.data.energy
            ob.data.energy = ob.data["e0"] * dim
        null(E, w + NO, k, v)
        return
    Q.hole(E, None, v, shut=True)
    for ob in E.light_ground:
        ob.hide_render = False
    duck(E, w, k)
    under = k == "S" and E.cam.matrix_world.translation.z < WELL.z + 0.02
    for ob in L["well_down"]:
        ob.hide_render = not under
    for ob in (E.W.sun, E.I.sun, E.W.terrain):               # (the meadow's own blocks are solid: the way down is cut through them)
        if under:
            ob.hide_render = True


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
    if k == "S":                                             # the depth takes the light
        d = WELL.z - camera_at(v)["loc"].z
        if d > 0:
            r = np.hypot(xx - W / 2, yy - h / 2) / h
            a = a * (1 - (0.55 + 0.45 * ss(8, 40, d)) * np.exp(-(r / (0.16 + 0.10 * ss(2, 20, d))) ** 2))[..., None]
    if k in DARK:
        w += NO
        q = world_to_camera_view(E.sc, E.cam, head_c(w) - Z * (1.6 if k == "V" else 0.6))
        rr = np.hypot(xx - q.x * W, yy - (1 - q.y) * h) / (E.cam.data.lens / 36 * W / max(0.3, q.z))
        a = a * (1 - (1 - 0.12 * ss(57.0, 60.0, w)) * (1 - np.exp(-(rr / (4.6 if k == "V" else 3.0)) ** 2)))[..., None]     # the dark round him
        halo(head_c(w), 2.2, 0.15 * ss(57.0, 58.6, w) * (1 + 0.8 * mouth(E, "null", v)), (0.95, 0.12, 0.90))
    dk = E.st["look"].get("dark") or 0
    if dk:
        a = a * (1 - dk)
    Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(path)
