"""The rest of finale 4/5, on the leap's own story clock v: it picks up on the very frame the leap ends.

0 -2.50 the opening: out of the purple that 3/5 ends on, a light deep in the void; Null bursts, and his pieces come up past us, the block with them

J 20.95 falling, close: he looks at the block, and up: "Now I can bring everything back to normal."
K 25.35 from the side: he presses the block into his own chest; it goes in, and everything is dark
L 28.00 the light comes out of HIM: cracks of gold, then all of him; it runs up the walls of the void
M 30.60 Steve at the edge as it comes up out of the abyss
N 32.20 the world comes back, block by block, behind the light
O 38.60 the ledge in the morning: the dock flies back together; Steve lowers his arm, sees the sky, and looks down
P 41.60 far below, the void is still open, closing like an eye; and the Noob, his light gone, is falling into it

leap.py hands every picture before 0 and from V0 on to this file."""
import math
import random

import bpy
from mathutils import Matrix, Quaternion, Vector

import leap as B
from leap import Z, lie, lin, mix, shake, ss

V0, VK, VL, VM, VN, VO, VP, END = 20.95, 25.35, 28.0, 30.6, 32.2, 38.6, 41.6, 45.0
SAY = {"noob_normal": 21.75}
SAY_END = 24.70
IN0, IN1 = VK + 0.55, VK + 1.75                              # the block goes into him
BURST = VL + 0.45                                            # the light
AXIS = Vector((-2.4, -28.0, 0.0))                            # the middle of the well


PRE = 2.5
BLOW = -1.62                                                 # Null, blown apart down there
DEEP = Vector((-2.4, -28.0, -50.0))
WATCH = Vector((-2.4, -28.0, -19.0))                         # where we hang, looking down


def shot(v):
    if v < 0:
        return "0"
    return "JKLMNOP"[sum(v >= x - 1e-6 for x in (VK, VL, VM, VN, VO, VP))]


CUTS = [V0, VK, VM, VN, VO, VP]                              # (K runs on into L: one shot)


# ------------------------------------------------------------------ him
def body(v):
    """His chest, the way his head points, the way his front points."""
    k = shot(v)
    if k == "J":
        d = v - V0
        r = 0.20 * math.sin(d * 1.25 + 0.3)
        c = AXIS + Vector((0.12 * math.sin(d * 1.9), 0.10 * math.sin(d * 1.5 + 1), 1.0 - 8.5 * d))
        return c, Vector((-0.80 + r, -0.55 - r, 0.42 + 0.08 * math.sin(d * 1.7))), Vector((0.30, -0.10, 0.95))
    d = v - VK                                               # K and L, one fall: the light stops him, and throws him open
    o = ss(BURST - 0.02, BURST + 0.36, v)
    db = max(0.0, v - BURST)
    c = AXIS + Vector((0, 0, -4.0 - 7.0 * (min(v, BURST) - VK) - 7.0 * 0.30 * (1 - math.exp(-db / 0.30))))
    curl = ss(IN0, IN1, v)
    e = ss(IN1, BURST, v)
    return c, Vector((-0.62 - 0.10 * o, 0.0, 0.78 - 0.14 * curl - 0.30 * o)), Vector((mix(0.78, 0.70, e), 0.0, mix(0.62, 0.70, e) + 0.3 * o))


HOLD = -6.0                                                  # his palms just meet the sides of the block


def noob_pose(v):
    k = shot(v)
    fl, sw = math.sin(v * 7.1), math.sin(v * 2.1)
    legs = lambda a, b, w: {"leg_sl": {"fwd": a + w * math.sin(v * 5.0), "out": 7}, "leg_sr": {"fwd": b - w * math.sin(v * 5.0 + 0.5), "out": 7}}
    if k == "J":
        up = ss(21.35, 21.75, v)                             # from the block, up
        nod = 26 - 24 * up + 5 * math.sin(math.pi * lin(23.0, 23.5, v)) + 6 * math.sin(math.pi * lin(24.0, 24.5, v)) + 0.8 * fl + 12 * ss(24.85, 25.25, v)
        return {"chest_lean": 5 + 2 * sw, "head_nod": nod, "head_turn": 6 * sw - 4, "head_tilt": 5 + 3 * math.sin(v * 1.3),
                "arm_sl": {"fwd": 58 + 2 * sw, "out": HOLD}, "arm_sr": {"fwd": 58 + 2 * sw, "out": HOLD}, **legs(30, 6, 13)}
    p = ss(IN0 - 0.25, IN1, v)                               # drawn back a little, then pressed home
    back = math.sin(math.pi * lin(VK + 0.1, IN0 + 0.1, v))
    after = ss(IN1 - 0.05, IN1 + 0.75, v)
    push = 1.1 * math.sin((v - IN0) * 8.0) * ss(IN0, IN0 + 0.25, v) * (1 - ss(IN1 - 0.3, IN1 + 0.1, v))      # the strain of it: slow
    o = ss(BURST - 0.05, BURST + 0.34, v)
    a = 58 - 5 * back + 3 * p - 10 * after
    pull = 2.0 * math.sin((v - BURST) * 6.0) * o             # the light pulls at his arms
    leg = lambda f0, ph: {"fwd": mix(f0 + 5 * math.sin(v * 3.2 + ph) * (1 - o), -14 if ph else -24, o), "out": mix(7, 17, o)}
    return {"chest_lean": mix(3 + 11 * p - 6 * after + 0.5 * push, -20, o), "head_nod": mix(14 - 7 * back - 3 * p - 5 * after, -12, o), "head_turn": 0, "head_tilt": 4 * after * (1 - o),
            "arm_sl": {"fwd": mix(a + push, 12, o), "out": mix(HOLD - 4 * after, 84, o) + pull}, "arm_sr": {"fwd": mix(a + push, 12, o), "out": mix(HOLD - 4 * after, 84, o) - pull}, "leg_sl": leg(mix(28, 20, p), 0.0), "leg_sr": leg(mix(8, 14, p), 0.5)}


def noob_face(v):
    k = shot(v)
    kind = {"both_to": 0.12, "both_ti": -0.08, "both_tm": 0.05, "both_ps": 1.0, "both_h": 1.7, "both_px": 0.0, "both_py": 0.0, "both_open": 1.0, "m_arch": -0.34, "m_o": 0.0, "m_w": 1.6}
    if k == "J":
        kind["both_py"] = mix(-0.5, 0.05, ss(21.3, 21.6, v)) - 0.5 * ss(24.8, 25.1, v)
        kind["m_arch"] = mix(-0.16, -0.38, ss(21.3, 21.8, v))
        for tb in (21.28, 24.82):
            if 0 <= v - tb < 0.125:
                kind["both_open"] = 0.05
        return kind
    if k == "K":                                             # shut tight on the push, then at peace
        p = ss(IN0 - 0.1, IN0 + 0.15, v)
        q = ss(IN1, IN1 + 0.4, v)
        kind.update({"both_open": 1.0 - 0.98 * p if p < 0.9 else 0.0, "both_to": 0.12 - 0.30 * p * (1 - q), "both_ti": -0.08 + 0.30 * p * (1 - q), "m_arch": mix(mix(-0.2, -0.12, p), -0.34, q), "m_w": mix(1.6, 1.9, q)})
        return kind
    o = ss(BURST + 0.02, BURST + 0.2, v)
    kind.update({"both_ti": -0.08, "both_open": 0.0 if v < BURST + 0.03 else 1.0, "both_h": 1.9, "both_ps": 1.1, "m_arch": mix(-0.34, 0.1, o), "m_o": 0.75 * o, "m_w": mix(1.9, 1.5, o)})
    return kind


# ------------------------------------------------------------------ the lens
LEDGE = Vector((4.42, -26.35, 11.0))                         # Steve at the brink, as in the leap's shot H
GROUND = -46.0                                               # the restored world, far below the ledge
EYE = Vector((-9.3, -30.45, GROUND))                         # the void, still open in the middle of it


def ember(v):
    """The light in him, from the block going in to the burst: it never goes out, and it grows once."""
    return ss(IN0 + 0.35, IN1, v) * (0.55 + 0.03 * math.sin(v * 5.0)) + 0.45 * ss(IN1, BURST, v)


def thrown(v):
    """The block, up out of the blast, close by the lens and gone over us."""
    s = max(0.0, v - BLOW - 0.06)
    return DEEP + Vector((1.25 * s ** 0.8, -0.85 * s ** 0.7, 23.6 * s - 1.0 * s * s))


def camera_at(v):
    k = shot(v)
    if k == "0":
        q = math.exp(-max(0, v - BLOW - 0.10) / 0.35) * (v > BLOW + 0.10)
        loc = WATCH + shake(v, 0.01 + 0.10 * q, 19.0)
        return {"loc": loc, "look": loc + Vector((0.10, -0.06, -1)), "lens": 24, "fstop": 11.0, "focus": 9.0, "up": Vector((math.sin(0.25 * v), math.cos(0.25 * v), 0))}
    if k in "JKL":
        c, h, f = body(v)
        h, f = h.normalized(), f.normalized()
        f = (f - h * f.dot(h)).normalized()
        s = h.cross(f)
    if k == "J":                                             # over him, falling with him: his face, the block, the dark coming up under them
        u = ss(V0, VK, v)
        loc = c + f * mix(3.0, 2.75, u) + s * mix(-1.2, 0.35, u) + h * mix(0.75, 0.70, u) + shake(v, 0.012, 5.0)
        up = h * 0.86 + s * mix(0.55, 0.20, u) + s * 0.06 * math.sin(v * 1.3)
        return {"loc": loc, "look": c + h * mix(0.16, 0.20, u) + f * 0.25, "lens": 30, "fstop": 3.2, "focus": (c + h * 0.7 + f * 0.3 - loc).length, "up": up}
    if k in "KL":                                            # from his side, round and under his bowed face as it goes dark; the light throws us back and up the well
        a, e = ss(VK, IN1, v), ss(IN1 - 0.25, BURST - 0.05, v)
        at = Vector((-1.75, 2.35, 1.05)).lerp(Vector((-1.30, 2.00, 0.62)), a).lerp(Vector((-0.62, 1.78, -0.12)), e)       # (across, before, above)
        d = max(0.0, v - BURST)
        out = s * at.x + f * at.y + h * at.z
        dr = out.normalized().lerp(Vector((0.16, -0.10, 1)).normalized(), ss(0.25, 1.5, d)).normalized()
        r = out.length + 1.6 * (1 - math.exp(-d / 0.18)) + 24.0 * ss(0.45, 2.6, d) ** 1.15
        loc = c + dr * r + shake(v, 0.004 + 0.008 * (IN0 < v < IN1 + 0.05) + 0.09 * math.exp(-d / 0.5) * (d > 0), 17.0 if d <= 0 else 19.0)
        look = c + f * mix(0.45, 0.10, max(a * 0.5, e)) + h * mix(0.15, 0.42, e)
        return {"loc": loc, "look": look.lerp(c + h * 0.25 * math.exp(-d), ss(0, 0.5, d)), "lens": 28, "fstop": mix(3.5, 8.0, ss(0, 0.3, d)), "focus": (c + h * 0.45 + f * 0.25 - loc).length, "up": h + s * (mix(-0.25, 0.05, max(a, e)) + 0.35 * ss(0.3, 2.0, d))}
    if k == "M":
        s = lin(VM, VN, v)
        p = LEDGE + Vector((-0.45, 0, 1.45))
        loc = p + Vector((mix(-2.15, -1.8, s), mix(-1.15, -0.95, s), mix(-0.95, -0.6, s))) + shake(v, 0.012 + 0.05 * s, 13.0)
        return {"loc": loc, "look": p + Vector((0, 0.05, 0.05)), "lens": 25, "roll": mix(4, -3, s), "fstop": 4.0, "focus": (p - loc).length}
    if k == "N":
        s = lin(VN, VO, v)
        e = ss(0, 1, 0.12 + 0.88 * s)
        c = B.E_.clear_pt
        a = math.radians(mix(236, 263, e))
        rad = mix(9.0, 56.0, e ** 1.2)
        loc = c + Vector((math.cos(a) * rad, math.sin(a) * rad, mix(3.4, 38.0, e ** 1.3)))
        return {"loc": loc, "look": c + Vector((mix(0, 6, e), mix(4, 66, e), mix(3.0, 22.0, e))), "lens": mix(26, 24, e), "fstop": 11}
    if k == "O":
        s = ss(VO, VP, v)
        p = LEDGE + Vector((-0.2, 0, 1.45))
        loc = p + Vector((mix(-6.4, -2.35, s ** 0.8), mix(-3.4, -1.0, s ** 0.8), mix(-1.9, -0.30, s))) + shake(v, 0.012, 2.0)
        return {"loc": loc, "look": p + Vector((0, 0.10, mix(-0.55, 0.0, s))), "lens": mix(24, 30, s), "roll": mix(-5, 0, s), "fstop": 4.5, "focus": (p - loc).length}
    s = lin(VP, END, v)                                      # P: past his shoulder, straight down
    loc = Vector((3.05, -26.9, 14.2)) + Vector((mix(0.0, -1.1, ss(0, 1, s)), 0, mix(0, -0.9, ss(0, 1, s)))) + shake(v, 0.010, 1.7)
    return {"loc": loc, "look": loc + (EYE - loc) * 0.2 + Vector((mix(0.55, 0.0, ss(0, 1, s)), 0.2, 0)), "lens": mix(25, 44, ss(0, 1, s)), "fstop": 11.0, "focus": 30.0, "up": Vector((-0.55, 0.8, 0.0))}


# ------------------------------------------------------------------ the stage
def fallen(v):
    """P: his chest, going down to the eye and into it."""
    s = v - VP
    return Vector((-2.75, -28.6, -13.0)).lerp(EYE + Z * -12.0, 0.17 * s + 0.030 * s * s)


def steve(st, v):
    k = shot(v)
    s = st["steve"]
    p = s.setdefault("pose", {})
    f = {"both_ps": 1.35, "both_to": -0.25, "both_ti": 0.25, "both_tm": 0.12, "both_px": 0.0, "both_h": 1.6, "both_open": 1.0, "bb_raise": 1.6, "bb_tilt": -1.0, "bb_arch": 0.5, "m_o": 0.35, "m_w": 1.5, "m_arch": 0.45}
    s["lean"], s["roll"] = 0.0, 0.0
    p.clear()
    y = math.sin(v * 9) * 0.5 + math.sin(v * 13.7) * 0.5
    s["loc"], s["yaw"] = LEDGE.copy(), -90
    if k == "M":                                             # it comes up at him: his face lights, then he has to shield it
        a = ss(VM + 0.55, VM + 0.95, v)
        f.update({"both_open": 1 - 0.75 * a, "m_o": mix(0.5, 0.2, a), "bb_raise": mix(1.7, -0.3, a)})
        p.update({"root_yaw": 0, "hips_drop": 0.20, "chest_lean": 26 - 34 * a + 1.5 * y, "head_nod": -8 + 8 * a, "head_turn": 10 * a, "arm_sr": {"fwd": mix(40, 128, a) + 2 * y, "out": mix(24, -14, a), "elbow": mix(20, 80, a)}, "arm_sl": {"fwd": mix(60, 30, a), "out": 24, "elbow": 40},
                  "leg_sl": {"fwd": 40 - 12 * a, "knee": 40}, "leg_sr": {"fwd": -26 - 6 * a, "knee": 20}})
    elif k == "O":                                           # the arm comes down; the sky; then he remembers, and looks down
        a = ss(VO + 0.35, VO + 1.0, v)
        g = ss(VO + 1.75, VO + 2.40, v)
        joy = a * (1 - g)
        f.update({"both_open": mix(0.3, 1.0, a), "m_o": 0.30 * joy + 0.35 * g, "m_arch": mix(0.1, -0.25, joy) if g < 0.5 else 0.45, "bb_raise": 0.6 + 0.7 * joy + 1.0 * g, "bb_tilt": -1.0 * g, "both_ti": 0.25 * g, "both_to": -0.25 * g, "both_ps": mix(1.0, 1.3, g), "both_h": mix(1.25, 1.6, g)})
        s["loc"] = LEDGE + Vector((0.15 - 0.12 * g, 0, 0))
        p.update({"root_yaw": 0, "hips_drop": 0.10 + 0.12 * g, "chest_lean": -8 * (1 - a) - 4 * joy + 28 * g, "head_nod": -16 * joy + 14 * g, "head_turn": 24 * math.sin(math.pi * lin(VO + 0.9, VO + 1.8, v)), "arm_sr": {"fwd": mix(128, 14, a) + 50 * g, "out": mix(-14, 12, a) + 14 * g, "elbow": mix(80, 16, a)}, "arm_sl": {"fwd": 26 - 14 * a + 20 * g, "out": 20, "elbow": 26},
                  "leg_sl": {"fwd": 14 + 24 * g, "knee": 36 * g}, "leg_sr": {"fwd": -12 - 12 * g, "knee": 16 * g}})
    elif k == "P":
        r = ss(VP + 0.15, VP + 0.6, v)
        s["loc"] = LEDGE + Vector((-0.95, 0.35, 0))
        p.update({"root_yaw": 0, "hips_drop": 0.35, "chest_lean": 46 + 4 * r, "head_nod": 6, "head_turn": 0, "arm_sr": {"fwd": 40 + 62 * r + 2 * y, "out": 8, "elbow": 6}, "arm_sl": {"fwd": -10, "out": 26, "elbow": 20}, "leg_sl": {"fwd": 46, "knee": 50}, "leg_sr": {"fwd": -20, "knee": 20}})
    s["face"].update(f)


GONE = Vector((0, 0, -400))


def stage(st, t, h):
    v = t - B.T0
    k = shot(v)
    n = st["noob"]
    n["yaw"] = 0.0
    n["face"].update(noob_face(min(v, VM - 0.01)))
    n["quat"], n["pose"], c = Quaternion(), {}, GONE
    if k in "JKL":
        c, h_, f_ = body(v)
        n["quat"], n["pose"] = lie(h_, f_), noob_pose(v)
    elif k == "P":                                           # burnt out: limp, turning over, the way Null went
        c = fallen(v)
        a = 0.5 + 0.75 * (v - VP)
        n["quat"] = lie(Vector((math.cos(a), math.sin(a), 0.35)), Vector((0.2 * math.sin(a), 0.2, 1)))
        w = math.sin(v * 3.1)
        n["pose"] = {"chest_lean": -14, "head_nod": -22, "arm_sl": {"fwd": 26 + 8 * w, "out": 58 + 8 * w}, "arm_sr": {"fwd": 34 - 8 * w, "out": 48}, "leg_sl": {"fwd": 22 + 9 * w, "out": 14}, "leg_sr": {"fwd": 6 - 9 * w, "out": 14}}
    n["loc"] = c - n["quat"] @ Vector((0, 0, B.UP))
    steve(st, v)
    p = st["patch"]
    p["by_face"], p["hide"] = 0, k in "0JKLN"
    p["loc"], p["yaw"] = Vector((5.2, -24.75, 13.85)) + Z * 0.05 * math.sin(v * 9), -100
    if k == "O":
        p["loc"] = Vector((5.0, -24.55, 13.7)) + Z * 0.05 * math.sin(v * 3)
        p["pitch"] = 26 * ss(VO + 1.9, VO + 2.3, v)
    if k == "P":
        p["loc"] = Vector((2.6, -25.2, 11.7)) + Z * 0.04 * math.sin(v * 3)
        p["pitch"] = 40
    p["eye"].update({"open": 1.0, "wide": 1.0 if k in "MP" or v > VO + 1.9 else 0.0, "sad": 0.0, "smile": 0.0})
    cu = st["cube"]
    go = ss(IN0, IN1, v)
    cu.update({"loc": GONE, "quat": Quaternion((0.3, 1, 0.45), 1.2), "held": 1.0 if k in "JK" else 0.0, "front": 0.50, "up": 0.98, "static": 0.0, "shut": 1.0, "glow": 1.0, "head_quat": None})
    if k in "JK":
        q = n["quat"]
        cam = camera_at(v)["loc"]
        cu["turn"] = Quaternion((1, 0, 0), -0.30 + 0.30 * go) @ Quaternion((0, 0, 1), 0.10 * (1 - go))
        cu["shut"] = 1 - ss(20.9, 21.25, v) * (1 - ss(24.6, 24.9, v)) if k == "J" else 1.0      # he opens his eyes with him, and closes them
        cu["head_quat"] = q @ Quaternion((1, 0, 0), -0.25) if k == "K" else (lie(q @ Z, (cam - c).normalized())).slerp(q, 0.25)
        cu["front"] = mix(0.565, 0.61, math.sin(math.pi * lin(VK + 0.1, IN0, v))) if v < IN0 else mix(0.565, -0.10, go)      # whole, until his chest has closed over it
        cu["glow"] = 1.0 + 1.5 * go * (1 - ss(IN1, IN1 + 0.3, v))
    if k == "0":
        b = thrown(v)
        cu["loc"], cu["quat"] = b, Quaternion((0.3, 1, 0.45), 3.4 * v)
        cu["head_quat"] = lie((0.25, 0.97, 0), WATCH - b) @ Quaternion((0, 0, 1), 0.5 * math.sin(v * 3))
        cu["shut"] = 0.0
    fx = st["fx"]
    fx.update({"fog": 0.006, "motes": False, "debris": 0.0, "key": 0.35, "shutter": 0.5 if k in "0JKLP" else 0.35})
    L = []
    if k in "JKL":
        q = n["quat"]
        f_, h_ = q @ Vector((0, -1, 0)), q @ Z
        w = ss(BURST - 0.05, BURST + 0.3, v)
        dark = 1 - 0.30 * ss(IN1 - 0.25, BURST, v)           # the light only moves into him: it never drops
        L = [{"loc": c + f_ * 1.45 + h_ * 0.35, "to": c + h_ * 0.85, "energy": 46 * dark * (1 - w), "color": "#FFD9A0", "size": 0.7},
             {"loc": c + Vector((-1.8, 1.9, 1.6)), "to": c + h_ * 0.4, "energy": 150 * mix(0.45, 1, dark) * (1 - w), "color": "#7C74FF", "size": 1.2},
             {"loc": c + Vector((1.9, -2.2, -1.2)), "to": c, "energy": 80 * mix(0.35, 1, dark) * (1 - w), "color": "#FF4FC8", "size": 1.2},
             {"loc": c + f_ * 0.75 - h_ * 0.05, "to": c + h_ * 0.75, "energy": 11 * ember(v) * (1 - w), "color": "#FFC06A", "size": 0.35}]      # what glows in his chest, on his face
    elif k == "0":
        b = thrown(v)
        L = [{"loc": b + (WATCH - b).normalized() * 1.5 + Vector((0.5, 0.5, 0)), "to": b, "energy": 26 * (v > BLOW), "color": "#FFE3B8", "size": 0.9}]
    elif k == "M":
        g = LEDGE + Vector((-0.4, 0, 1.4))
        w = lin(VM - 0.1, VN, v) ** 1.6
        L = [{"loc": g + Vector((-3.0, -0.6, -3.2)), "to": g, "energy": 60 + 800 * w, "color": "#FFD48A", "size": 2.2},
             {"loc": g + Vector((-2.2, 1.3, 0.9)), "to": g, "energy": 62, "color": "#FFDDBE", "size": 1.3},
             {"loc": g + Vector((1.7, -1.3, 1.6)), "to": g, "energy": 190 * (1 - w), "color": "#7C9CFF", "size": 1.1},
             {"loc": g + Vector((-5, -3, -4)), "to": g + Vector((3, 2, 2)), "energy": 4200 * w, "color": "#FFC565", "size": 3.0}]
    elif k == "O":
        g = LEDGE + Vector((-0.3, 0, 1.5))
        L = [{"loc": g + Vector((-2.6, -1.2, 0.6)), "to": g, "energy": 55, "color": "#FFF0DC", "size": 1.6}]
    elif k == "P":                                           # the last of the day on him, less the deeper he is
        dk = 1 - ss(16.0, -(GROUND - 2), -c.z)
        L = [{"loc": c + Vector((2.0, 0.5, 3.6)), "to": c, "energy": mix(16, 190, dk), "color": "#FFF0DC", "size": 2.0},
             {"loc": c + Vector((-1.5, -0.8, -3.0)), "to": c, "energy": mix(120, 60, dk), "color": "#7A3CFF", "size": 2.0}]
    st["lamps"] = L
    lk = st["look"]
    if k == "0":                                             # 3/5's last mist, and out of it
        lk["unsink"] = 1.0 - ss(-PRE + 0.25, BLOW + 0.10, v)
    if k == "L":
        lk["white"] = ss(VM - 0.28, VM - 0.02, v) * 0.55
    if k == "M":
        lk["white"] = max(0.55 * (1 - ss(VM, VM + 0.30, v)), ss(VN - 0.40, VN - 0.02, v))
    wd = st["world"]
    if k == "N":
        s = v - VN
        R = 9.0 + 15.0 * s + 2.1 * s ** 2.45
        band = 6.0 + 0.10 * R
        wd.update({"R": R, "band": band, "done": False, "ring": False, "lag": 0.9 * band})      # the ground first; what grows on it comes after
        lk.update({"from_white": 1 - ss(0, 1.0, s), "clean": True})
    if k in "OP":
        wd.update({"R": 1e5, "band": 4.0, "done": True})
        lk.update({"clean": True})


# ------------------------------------------------------------------ the light in him, the void's eye
def build(E, L):
    """Added to the leap's own things (E.leap): made anew with them."""
    gold = bpy.data.materials.new("light_cracks")            # cracks of light over him, spreading from his chest
    gold.use_nodes = True
    nt = gold.node_tree
    nt.nodes.clear()
    N, K = nt.nodes.new, nt.links.new

    def op(kind, a, b=None, c=None):
        n = N("ShaderNodeMath")
        n.operation = kind
        for i, x in enumerate((a, b, c)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                K(x, n.inputs[i])
        return n.outputs[0]
    L["light_k"] = {}
    val = lambda name, x: L["light_k"].setdefault(name, N("ShaderNodeValue")).outputs[0]
    tc = N("ShaderNodeTexCoord")
    vo = N("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 1.5
    K(tc.outputs["Object"], vo.inputs["Vector"])
    geo, cen, dist = N("ShaderNodeNewGeometry"), N("ShaderNodeCombineXYZ"), N("ShaderNodeVectorMath")
    dist.operation = "DISTANCE"
    for i, a in enumerate("xyz"):
        K(val(a, 0), cen.inputs[i])
    K(geo.outputs["Position"], dist.inputs[0])
    K(cen.outputs[0], dist.inputs[1])
    near = op("SUBTRACT", val("r", 0), dist.outputs["Value"])
    grow = op("MINIMUM", op("MAXIMUM", op("MULTIPLY", near, 2.2), 0.0), 1.0)
    wide = op("MULTIPLY", val("w", 0), grow)
    line = op("LESS_THAN", vo.outputs[0], wide)
    out, mx, tr, em = N("ShaderNodeOutputMaterial"), N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.62, 0.20, 1)
    K(val("e", 0), em.inputs["Strength"])
    K(line, mx.inputs[0])
    K(tr.outputs[0], mx.inputs[1])
    K(em.outputs[0], mx.inputs[2])
    K(mx.outputs[0], out.inputs[0])
    L["shell"] = []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("noob_") and o.name.endswith("_mesh") and o.parent is not None and o.visible_get:
            if o.name == "noob_head_mesh" or o.name.split(".")[0] != o.name:
                continue
            me = o.data.copy()
            me.materials.clear()
            me.materials.append(gold)
            sh = bpy.data.objects.new("light_" + o.name, me)
            E.sc.collection.objects.link(sh)
            sh.parent, sh.matrix_parent_inverse = o.parent, o.matrix_parent_inverse.copy()
            sh.location, sh.rotation_mode, sh.scale = o.location, o.rotation_mode, [s * 1.012 for s in o.scale]
            sh.visible_shadow, sh.hide_render = False, True
            L["shell"].append(sh)
            L["all"].append(sh)
    L["sun_in_him"] = []
    for i in range(2):
        ld = bpy.data.lights.new(f"light_in_him_{i}", "POINT")
        ld.color, ld.shadow_soft_size = (1.0, 0.66, 0.28), 0.4
        g = bpy.data.objects.new(ld.name, ld)
        g.visible_camera = False
        g.hide_render = True
        E.sc.collection.objects.link(g)
        L["sun_in_him"].append(g)
        L["all"].append(g)
    ld = bpy.data.lights.new("null_burst", "POINT")
    ld.color, ld.shadow_soft_size = (1.0, 0.06, 0.62), 1.2
    g = L["burst"] = bpy.data.objects.new("null_burst", ld)
    g.visible_camera = False
    g.location = DEEP
    E.sc.collection.objects.link(g)
    L["all"].append(g)
    L["gold"], _ = B._emit("light_gold", (1.0, 0.58, 0.16), 5.0)
    gm = B._cube("light_spark")
    gm.materials.append(L["gold"])
    r = random.Random(3)
    L["sparks"] = []
    for i in range(170):
        ob = B._ob(E, f"light_spark_{i}", gm, None)
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        L["sparks"].append((ob, d, r.uniform(5, 20), r.uniform(0.02, 0.07), r.uniform(0, 0.5)))
        L["all"].append(ob)
    E.light_ground = [getattr(E.W, n) for n in ("terrain", "logs", "leaves", "far", "plants")]
    hole_build(E, L)
    if not hasattr(E, "light_own"):
        E.light_own = (E.cell.scale.copy(), E.cell_head.scale.copy(), [(o, o.location.copy(), o.rotation_euler.z) for o in E.world_objs])


# ------------------------------------------------------------------ the void, still open in the ground of the world below
def hole_build(E, L):
    """A real hole, cut block by block out of the ground: what stands at its edge burns, its walls go down into the dark, and
    the storm still turns inside."""
    wm = bpy.data.materials.new("void_wall")
    wm.use_nodes = True
    nt = wm.node_tree
    nt.nodes.clear()
    N, K = nt.nodes.new, nt.links.new

    def op_(N, K, kind, a, b=None):
        n = N("ShaderNodeMath")
        n.operation = kind
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            elif x is not None:
                K(x, n.inputs[i])
        return n.outputs[0]
    op = lambda *a: op_(N, K, *a)
    geo, sp = N("ShaderNodeNewGeometry"), N("ShaderNodeSeparateXYZ")
    inn = N("ShaderNodeVectorMath")
    inn.operation = "MULTIPLY_ADD"                           # a little into the wall: whole blocks
    K(geo.outputs["Normal"], inn.inputs[0]); inn.inputs[1].default_value = (-0.3,) * 3; K(geo.outputs["Position"], inn.inputs[2])
    K(inn.outputs[0], sp.inputs[0])
    fl = [op("FLOOR", op("ADD", sp.outputs[i], 0.0005)) for i in range(3)]
    cb, wn = N("ShaderNodeCombineXYZ"), N("ShaderNodeTexWhiteNoise")
    for i in range(3):
        K(fl[i], cb.inputs[i])
    K(cb.outputs[0], wn.inputs["Vector"])
    deep = op("SUBTRACT", GROUND - 0.5, fl[2])               # blocks under the grass
    ramp = N("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (1.0, 0.40, 0.08, 1)
    e[1].position, e[1].color = 1.0, (0.0, 0.0, 0.0, 1)
    for p_, c_ in ((0.07, (0.80, 0.16, 0.26, 1)), (0.16, (0.30, 0.04, 0.42, 1)), (0.36, (0.07, 0.012, 0.16, 1)), (0.7, (0.012, 0.003, 0.03, 1))):
        e.new(p_).color = c_
    K(op("DIVIDE", op("ADD", deep, op("MULTIPLY", wn.outputs["Value"], 1.3)), 18.0), ramp.inputs[0])
    out, b = N("ShaderNodeOutputMaterial"), N("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.03, 0.018, 0.05, 1), 0.95
    K(ramp.outputs[0], b.inputs["Emission Color"])
    K(op("ADD", 0.55, op("MULTIPLY", wn.outputs["Value"], 0.5)), b.inputs["Emission Strength"])
    K(b.outputs[0], out.inputs[0])
    # the cut
    g = bpy.data.node_groups.new("void_hole", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    for nme in ("Hx", "Hy", "Hr", "clear", "walls", "burn"):
        g.interface.new_socket(nme, in_out="INPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, K = g.nodes.new, g.links.new
    m = lambda *a: op_(N, K, *a)
    gi, go = N("NodeGroupInput"), N("NodeGroupOutput")
    nd = N("ShaderNodeVectorMath")
    nd.operation = "MULTIPLY_ADD"
    K(N("GeometryNodeInputNormal").outputs[0], nd.inputs[0]); nd.inputs[1].default_value = (-0.2,) * 3; K(N("GeometryNodeInputPosition").outputs[0], nd.inputs[2])
    sp = N("ShaderNodeSeparateXYZ")
    K(nd.outputs[0], sp.inputs[0])
    bx, by = (m("ADD", m("FLOOR", sp.outputs[i]), 0.5) for i in (0, 1))
    dx, dy = m("SUBTRACT", bx, gi.outputs["Hx"]), m("SUBTRACT", by, gi.outputs["Hy"])
    cb, wn = N("ShaderNodeCombineXYZ"), N("ShaderNodeTexWhiteNoise")
    K(bx, cb.inputs[0]); K(by, cb.inputs[1]); K(cb.outputs[0], wn.inputs["Vector"])
    d = m("SQRT", m("ADD", m("MULTIPLY", dx, dx), m("MULTIPLY", dy, dy)))
    wob = m("ADD", 1.0, m("MULTIPLY", m("SINE", m("MULTIPLY", m("ARCTAN2", dy, dx), 3.0)), 0.07))
    rr = m("SUBTRACT", m("ADD", m("DIVIDE", d, wob), m("MULTIPLY", wn.outputs["Value"], 1.6)), gi.outputs["Hr"])      # metres outside the edge
    st = N("GeometryNodeStoreNamedAttribute")
    st.data_type, st.domain = "FLOAT", "FACE"
    st.inputs["Name"].default_value = "hole_d"
    K(gi.outputs["Geometry"], st.inputs["Geometry"]); K(m("SUBTRACT", rr, gi.outputs["clear"]), st.inputs["Value"])

    def hd():
        a = N("GeometryNodeInputNamedAttribute")
        a.data_type = "FLOAT"
        a.inputs["Name"].default_value = "hole_d"
        return a.outputs["Attribute"]

    def cut(src, sel):
        q = N("GeometryNodeDeleteGeometry")
        q.domain = "FACE"
        K(src, q.inputs["Geometry"]); K(sel, q.inputs["Selection"])
        return q.outputs[0]
    left = cut(st.outputs[0], m("LESS_THAN", hd(), 0.0))
    burn = N("GeometryNodeStoreNamedAttribute")              # the blocks at the edge glow (the rising world's own gold)
    burn.data_type, burn.domain = "FLOAT", "FACE"
    burn.inputs["Name"].default_value = "restore_f"
    K(left, burn.inputs["Geometry"]); K(m("MULTIPLY", m("LESS_THAN", hd(), 2.6), m("MULTIPLY", gi.outputs["walls"], gi.outputs["burn"])), burn.inputs["Selection"])
    K(m("ADD", 0.70, m("MULTIPLY", 0.105, m("MAXIMUM", hd(), 0.0))), burn.inputs["Value"])
    near = cut(left, m("GREATER_THAN", hd(), 5.0))           # its walls: the edge itself, drawn down
    mg = N("GeometryNodeMergeByDistance")
    mg.inputs["Distance"].default_value = 0.004
    K(near, mg.inputs["Geometry"])
    ex = N("GeometryNodeExtrudeMesh")
    try:
        ex.mode = "EDGES"
    except Exception:
        ex.inputs["Mode"].default_value = "Edges"
    K(mg.outputs[0], ex.inputs["Mesh"])
    lone = m("COMPARE", N("GeometryNodeInputMeshEdgeNeighbors").outputs[0], 1.0)
    lone.node.inputs[2].default_value = 0.1
    K(m("MULTIPLY", lone, m("LESS_THAN", hd(), 2.7)), ex.inputs["Selection"])
    dn = N("ShaderNodeCombineXYZ")                           # (left alone, that input means the normal)
    dn.inputs[2].default_value = -1.0
    K(dn.outputs[0], ex.inputs["Offset"])
    ex.inputs["Offset Scale"].default_value = 26.0
    only = N("GeometryNodeDeleteGeometry")
    only.domain = "FACE"
    no = N("FunctionNodeBooleanMath")
    no.operation = "NOT"
    K(ex.outputs["Side"], no.inputs[0])
    K(ex.outputs["Mesh"], only.inputs["Geometry"]); K(no.outputs[0], only.inputs["Selection"])
    sm = N("GeometryNodeSetMaterial")
    sm.inputs["Material"].default_value = wm
    K(only.outputs[0], sm.inputs["Geometry"])
    j, sw = N("GeometryNodeJoinGeometry"), N("GeometryNodeSwitch")
    sw.input_type = "GEOMETRY"
    K(gi.outputs["walls"], sw.inputs[0]); K(sm.outputs[0], sw.inputs[2])
    K(burn.outputs[0], j.inputs[0]); K(sw.outputs[0], j.inputs[0]); K(j.outputs[0], go.inputs[0])
    L["hole_ids"] = {it.name: it.identifier for it in g.interface.items_tree if it.item_type == "SOCKET" and it.in_out == "INPUT"}
    L["hole"], L["hole_now"] = [], None
    for nme, clear, walls in (("terrain", 0.0, 1.0), ("far", 0.0, 0.0), ("plants", 1.4, 0.0), ("logs", None, 0.0), ("leaves", None, 0.0)):
        ob = getattr(E.W, nme)
        for old in [q for q in ob.modifiers if q.name.startswith("void_hole")]:
            ob.modifiers.remove(old)
        md = ob.modifiers.new("void_hole", "NODES")
        md.node_group = g
        md.show_render = md.show_viewport = False
        L["hole"].append((ob, md, clear, walls))
    # what is in it: the leap's own storm, turning; and nothing under that
    r = random.Random(11)
    ms = [bpy.data.meshes[f"leap_cloud_{i}"] if f"leap_cloud_{i}" in bpy.data.meshes else E.leap["clouds"][i].data for i in range(5)]
    ms = [E.leap["clouds"][i].data for i in range(5)]
    L["storm"] = []
    for i in range(110):
        dep = (i / 110) ** 1.15
        ob = bpy.data.objects.new(f"void_storm_{i}", ms[i % 5])
        E.sc.collection.objects.link(ob)
        ob.rotation_euler = (r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6))
        L["storm"].append((ob, i * 2.39996 + r.uniform(-.3, .3), mix(0.90, 0.70, dep) + r.uniform(-0.04, 0.14), -8.5 - 44 * dep, r.uniform(0.17, 0.31), r.uniform(.6, .9)))
        ob.hide_render = True
        L["all"].append(ob)
    bm = bpy.data.materials.new("void_floor")
    bm.use_nodes = True
    b = bm.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Specular IOR Level"].default_value = (0, 0, 0, 1), 0.0
    me = bpy.data.meshes.new("void_floor")
    me.from_pydata([(-160, -160, 0), (160, -160, 0), (160, 160, 0), (-160, 160, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(bm)
    ob = L["void_floor"] = bpy.data.objects.new("void_floor", me)
    ob.location = EYE - Z * 62
    ob.hide_render = True
    E.sc.collection.objects.link(ob)
    L["all"].append(ob)
    L["void_lamps"] = []
    for i, (z, e_, c_) in enumerate(((-7.0, 1500, (0.55, 0.22, 1.0)), (-17.0, 2600, (0.95, 0.22, 0.80)), (-30.0, 1500, (0.30, 0.20, 1.0)))):
        ld = bpy.data.lights.new(f"void_lamp_{i}", "POINT")
        ld.color, ld.shadow_soft_size = c_, 1.5
        ob = bpy.data.objects.new(ld.name, ld)
        ob.visible_camera = False
        ob.hide_render = True
        E.sc.collection.objects.link(ob)
        L["void_lamps"].append((ob, z, e_))
        L["all"].append(ob)
    not_him = bpy.data.collections.get("not_him")            # (they light the walls and the storm, never him: he falls right past them)
    if not_him is None:
        not_him = bpy.data.collections.new("not_him")
        for o in bpy.data.objects:
            if o.type == "MESH" and o.name.startswith("noob_"):
                not_him.objects.link(o)
        for q in not_him.collection_objects:
            q.light_linking.link_state = "EXCLUDE"
    for ob, *_ in L["void_lamps"]:
        ob.light_linking.receiver_collection = not_him
    him = bpy.data.collections.get("him_only") or bpy.data.collections.new("him_only")
    for o in not_him.objects:
        if o.name not in him.objects:
            him.objects.link(o)
    sd = E.W.sun.data.copy()                                 # his own sun, in the hole: the edge, cut anew every picture, would flicker over him
    sd.name = "his_sun"
    ob = L["his_sun"] = bpy.data.objects.new("his_sun", sd)
    ob.matrix_world = E.W.sun.matrix_world.copy()
    ob.hide_render = True
    E.sc.collection.objects.link(ob)
    L["all"].append(ob)
    ob.light_linking.receiver_collection = ob.light_linking.blocker_collection = him


def his_sun(E, power):
    """In the hole he has the sun to himself: power 1 at the brim, 0 in the deep; None: the world's own sun lights him."""
    ob, sun = E.leap["his_sun"], E.W.sun
    ob.hide_render = power is None or power <= 0
    want = None if power is None else bpy.data.collections["not_him"]
    if sun.light_linking.receiver_collection != want:
        sun.light_linking.receiver_collection = want
    if not ob.hide_render:
        ob.rotation_euler, ob.data.color = sun.rotation_euler, sun.data.color
        ob.data.energy = sun.data.energy * power


def wall_top(dark):
    """The top of the hole's walls: burning, or (seen from the meadow as the blocks come home) only the dark."""
    for wm in bpy.data.materials:
        if wm.name.startswith("void_wall"):
            ramp = next(n for n in wm.node_tree.nodes if n.type == "VALTORGB").color_ramp.elements
            for i, c in enumerate(((0.16, 0.02, 0.26, 1), (0.22, 0.025, 0.34, 1)) if dark else ((1.0, 0.40, 0.08, 1), (0.80, 0.16, 0.26, 1))):
                ramp[i].color = c


def hole(E, r, v, shut=False, burn=1.0):
    """The void open in the ground, r metres wide from its middle to its edge; None: this picture has none of it."""
    L = E.leap
    on = r is not None and r > 0.25
    for ob, *_ in L["storm"] + L["void_lamps"]:
        ob.hide_render = not on
    L["void_floor"].hide_render = not on
    if on:
        for ob, a, rad, z, sc, flat in L["storm"]:
            a = a + 0.22 * v * (1.0 + 0.5 * rad)
            ob.location = EYE + Vector((math.cos(a) * rad * r, math.sin(a) * rad * r, z * (0.35 + 0.65 * min(1.0, r / 14))))
            k = sc * r * (1.0 + 0.5 * min(1.0, -z / 40))
            ob.scale = (k, k, k * flat)
        for i, (ob, z, e_) in enumerate(L["void_lamps"]):
            ob.location = EYE + Vector((0.45 * r * math.cos(i * 2.1 + v * 0.5), 0.45 * r * math.sin(i * 2.1 + v * 0.5), z * (0.35 + 0.65 * min(1.0, r / 14))))
            ob.data.energy = e_ * (r / 14) ** 2 * (1 + 0.12 * math.sin(v * 7 + i))
    now = round(r, 3) + 1000 * (burn < 0.5) if on else ("shut" if shut else None)
    if now == L["hole_now"] or (E.sc.frame_subframe > 1e-4 and on and L["hole_now"] is not None):       # (cut once a picture: cut anew inside the shutter, the ground smears across it)
        return
    L["hole_now"] = now
    for ob, md, clear, walls in L["hole"]:
        on = r is not None and r > 0.25 or shut and clear is None         # (closed again: the trees it took stay gone)
        md.show_render = md.show_viewport = on
        ob.cycles.use_deform_motion = not (on and v >= VP - 1.0)      # (the ground is still by then, and its cut has a new shape every picture: blurred, one shape smears into the next)
        if on:
            vals = {"Hx": UNDER.x - EYE.x, "Hy": UNDER.y - EYE.y, "Hr": r if clear is not None and r else 0.0, "clear": clear if clear is not None else R0 + 3.0, "walls": walls, "burn": burn}
            ins = md.properties.inputs if hasattr(md, "properties") else None
            for k, x in vals.items():
                if ins is not None:
                    getattr(ins, L["hole_ids"][k]).value = float(x)
                else:
                    md[L["hole_ids"][k]] = float(x)
        ob.update_tag()


R0, R1 = 19.0, 9.5                                           # how wide it still is as P begins, and as it ends
UNDER = Vector((EYE.x, EYE.y - 17.5, GROUND))                        # where the restored world lies under the ledge


def place_world(E, under):
    if getattr(E, "light_under", None) == under:
        return
    E.light_under = under
    for o, p, a in E.light_own[2]:
        rel = p - E.F4_AT
        o.location = UNDER + Vector((-rel.x, -rel.y, rel.z)) if under else p
        o.rotation_euler.z = a + (math.pi if under else 0.0)


def before(E, v):
    """Ahead of the chapter's own staging, for every picture: what this file changes and the leap must find as it left it."""
    place_world(E, v >= VO - 1e-6)
    go = ss(IN0, IN1, v) if VK <= v < VL else 0.0
    E.cell.scale, E.cell_head.scale = E.light_own[0] * 1.0, E.light_own[1] * mix(1.0, 0.8, go)


def effects(E, t):
    v, L = t - B.T0, E.leap
    k = shot(v)
    eye = E.cam.matrix_world.translation
    for key in ("trail", "wake", "planks", "rocks"):
        for it in L[key]:
            it[0].hide_render = True
    for ob in L["arcs"] + [L["core"]]:
        ob.hide_render = True
    for it in L["piece_a"]:
        it[0].hide_render = True
    well = k in "0JKL"
    for ob in L["clouds"] + L["well"]:
        ob.hide_render = not well or (ob.type == "MESH" and (ob.location - eye).length < (3.4 if k == "0" else 2.0) * max(ob.scale))
    in_him = E.N.torso.matrix_world @ Vector((0, 0, 1.0))
    gone = k not in "0JK" or v > IN1 - 0.02 or v < BLOW
    for ob in (E.cell, E.cell_head, E.cell_glow):
        ob.hide_render = gone
    # the dock: gone, until the world is put back
    if k == "O":
        mend(E, v)
    elif k == "P":
        B.dock(E, B.PLANT - 0.5)
    else:
        B.dock(E, B.HIT + 2)
    if k in "JKL" and v < BURST:                             # the air going up past him
        c = body(v)[0]
        for i, (ob, ph, d, life, w) in enumerate(L["trail"][:110]):
            a, q = ph * 6.283 * 7, 1.5 + 5.5 * ((i * 0.618) % 1.0)
            rel = ((i * 0.37 + v * (0.85 + 0.5 * ph)) % 1.0) * 18 - 9
            p = c + Vector((math.cos(a) * q, math.sin(a) * q, rel))
            ray = c - eye
            at = max(0.0, (p - eye).dot(ray) / ray.length_squared)
            B._streak(ob, p, Z * 14, 0.20 * w, 22)
            ob.hide_render = (p - eye).length < 1.8 or (at < 1.1 and (p - eye - ray * at).length < 0.85)
    glass(E, k in "OP")
    pieces(E, v, eye)
    L["burst"].hide_render = k != "0"
    if k == "0":
        e = v - BLOW
        L["burst"].data.energy = 26000 * ss(-0.6, 0.0, e) ** 3 + 420000 * math.exp(-max(0, e) / 0.35) * (e >= 0)
        for i, (ob, ph, d, life, w) in enumerate(L["trail"]):                       # sparks of it, with the pieces
            s = e - 0.03 - 0.25 * ph
            ob.hide_render = s < 0
            if s >= 0:
                p = DEEP + Vector((d.x * 6.5 * s, d.y * 6.5 * s, (18 + 26 * abs(d.z)) * s - 3 * s * s))
                B._streak(ob, p, Vector((d.x * 6.5, d.y * 6.5, 18 + 26 * abs(d.z))), 0.8 * w, 12)
                if (p - eye).length < 2.2:
                    ob.hide_render = True
    # the light in him
    lit = 0.0
    if k in "KL":
        lit = 0.42 * ember(v) + ss(BURST - 0.03, BURST + 0.12, v)
    for sh in L["shell"]:
        sh.hide_render = lit <= 0.01
    K_ = L["light_k"]
    for i, a in enumerate("xyz"):
        K_[a].outputs[0].default_value = in_him[i]
    K_["r"].outputs[0].default_value = 0.22 + 0.62 * ember(v) + 2.2 * ss(BURST - 0.02, BURST + 0.18, v)
    K_["w"].outputs[0].default_value = 0.014 + (0.014 * ember(v) + 0.05 * ss(BURST, BURST + 0.5, v) + 0.5 * ss(BURST + 0.7, BURST + 1.3, v)) * (k in "KL")
    K_["e"].outputs[0].default_value = 3.0 + 9.0 * lit
    d = max(0.0, v - BURST)
    for i, g in enumerate(L["sun_in_him"]):
        g.hide_render = lit <= 0.01 or k != "L"
        g.location = in_him + Z * (2.2 if i else -2.0)
        g.data.energy = 60 * ss(0, 0.1, d) + 9000 * ss(0, 0.6, d) + 30000 * max(0, d - 0.4) ** 2
    for ob, dr, sp, w, late in L["sparks"]:
        e = v - BURST - late * 0.6
        ob.hide_render = k != "L" or e < 0
        if not ob.hide_render:
            p = in_him + dr * (0.8 + sp * (1 - math.exp(-e / 0.7)))
            B._streak(ob, p, dr, 0.42 * w * math.exp(-e / 1.2), 2 + 26 * math.exp(-e / 0.5))
            if (p - eye).length < 2.0:
                ob.hide_render = True
    # morning
    if k in "OP":
        E.sc.world = E.morning_world
        E.W.sun.hide_render, E.I.sun.hide_render, E.key.hide_render, E.fog.hide_render = False, True, True, True
        for nm in ("water", "clouds"):
            if hasattr(E.W, nm):
                getattr(E.W, nm).hide_render = False
    for ob in E.light_ground:                                # (from low on the ledge its far cliffs only glare white between the trees)
        ob.hide_render = k == "O"
    hole(E, mix(R0, R1, lin(VP, END, v)) if k == "P" else None, v)
    his_sun(E, mix(1.0, 0.30, ss(43.2, END, v)) if k == "P" else None)


def quiet(E):
    """Nothing of this file's day in the pictures of the others."""
    glass(E, False)
    if E.leap["hole_now"] is not None:
        hole(E, None, 0.0)
    his_sun(E, None)


def glass(E, day):
    """Patch's screen by day: his eye, not the sky in it."""
    if getattr(E, "glass_day", None) == day:
        return
    E.glass_day = day
    b = E.Pt.screen.data.materials[0].node_tree.nodes["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value, b.inputs["Roughness"].default_value, b.inputs["Emission Strength"].default_value = (0.12, 0.45, 4.0) if day else (0.7, 0.12, 2.2)


def mend(E, v):
    """The dock comes back: from the cliff outward and from the bottom up, each board turning in from below and settling in its place."""
    L = E.leap
    done = VO + 1.70
    bpy.data.objects["old_bridge_stub"].hide_render = v < done
    for i, (ob, home, late, dr, ax, w) in enumerate(L["dock"]):
        o = 0.60 * (home.z - 7) / 4 + 0.22 * abs(home.y + 26.5) / 1.5 + 0.18 * ((i * 0.618) % 1.0)
        t0 = VO - 0.60 + 1.15 * o
        p = lin(t0, t0 + 0.80, v)
        ob.hide_render = p <= 0.0 or v >= done
        e = (1 - p) ** 2.2
        ob.location = home + Vector((-1.2 + 0.5 * dr.x, (home.y + 26.5) * 0.9 + 0.5 * dr.y, -5.5)) * e + Z * 0.05 * math.sin(math.pi * lin(0.72, 1.0, p))
        ob.rotation_quaternion = Quaternion(ax, 1.7 * w * e)
    for i, (o, m) in enumerate(E.leap_posts):                # the posts last
        p = lin(VO + 0.45 + 0.12 * i, VO + 1.55 + 0.12 * i, v)
        e = 1 - ss(0, 1, p) if p < 1 else 0.0
        o.hide_render = p <= 0.0
        o.matrix_world = Matrix.Translation(Vector((-1.0, (i * 2 - 1) * 1.6, -5.0)) * e + Z * 0.05 * math.sin(math.pi * lin(0.72, 1.0, p))) @ m @ Matrix.Rotation(2.4 * e, 4, "Y")


def pieces(E, v, eye):
    """What is left of Null: round him in the void; the light takes them."""
    k = shot(v)
    for ob, x, y, ph, sp, ax, w, size in E.leap["piece_r"]:
        ob.hide_render = True
        if k in "NOP" or size > 0.62 or w > 4.6:
            continue
        if k == "M":
            continue
        if k == "0":                                         # thrown up out of the deep
            s = v - BLOW - 0.02 - 0.45 * ((x * 5.3) % 1.0) ** 2
            if s < 0:
                continue
            a, q = ph * 6.283, 1.0 + 8.0 * ((x * 7.7) % 1.0)
            p = DEEP + Vector((math.cos(a) * q * s ** 0.8, math.sin(a) * q * s ** 0.8, (17 + 20 * ((y * 3.7) % 1.0)) * s - 3.0 * s * s))
            b = thrown(v)
            if (p - eye).length < 2.2 + 2 * size or p.z > eye.z or (p - b).length < 1.3 + size:
                continue
            ray = b - eye                                    # nothing across the block
            at = max(0.0, (p - eye).dot(ray) / ray.length_squared)
            if at < 1.0 and (p - eye - ray * at).length < 0.9 * at + size:
                continue
            ob.hide_render = False
            ob.location, ob.rotation_quaternion = p, Quaternion(ax, 2.2 * w * s + ph * 6)
            continue
        c = body(v)[0]
        a, d = ph * 6.283, 3.4 + 6.0 * ((x * 7.7) % 1.0)
        rel = ((x * 3.1) % 1.0) * 24 - 13 + (sp - 1.0) * 7 * (v - V0)
        if k == "L":                                         # thrown back by it, and burnt away
            e = max(0.0, v - BURST - 0.02 * d)
            d += 7 * (1 - math.exp(-e / 0.6))
            f = 1 - ss(0.25, 0.9, e)
        else:
            f = 1.0
        p = Vector((AXIS.x + math.cos(a) * d, AXIS.y + math.sin(a) * d, c.z + rel))
        ray = c - eye
        at = max(0.0, (p - eye).dot(ray) / ray.length_squared)
        if f < 0.03 or (p - eye).length < 2.6 + 2 * size or (at < 1.1 and (p - eye - ray * at).length < 1.0 + size + 0.6 * at):
            continue
        ob.hide_render = False
        ob.location = p
        ob.rotation_quaternion = Quaternion(ax, w * v + ph * 6)


def glow(E, path, v):
    """The light in the air: round the block, and the beams that come out of him."""
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    from PIL import Image
    k = shot(v)
    if k not in "0JKLM":
        return
    a = np.asarray(Image.open(path).convert("RGB"), np.float32) / 255
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if k == "M":                                             # up from under the frame, over everything
        s = lin(VM - 0.1, VN, v) ** 1.5
        cx, cy = 0.30 * w, 1.25 * h
        r, th = np.hypot(xx - cx, yy - cy) / h, np.arctan2(yy - cy, xx - cx)
        beam = 0.55 + 0.45 * np.sin(th * 23 + v * 2.2) * np.sin(th * 41 - v * 3.1)
        g = np.exp(-r / (0.35 + 0.9 * s)) * (0.5 + 0.8 * beam) * 1.25 * s
    else:
        p = world_to_camera_view(E.sc, E.cam, DEEP if k == "0" else E.cell.location if k in "JK" and v < IN1 - 0.02 else E.N.torso.matrix_world @ Vector((0, 0, 1.0)))
        if p.z <= 0.2:
            return
        cx, cy, R = p.x * w, (1 - p.y) * h, E.cam.data.lens / 36 * w / p.z
        r, th = np.hypot(xx - cx, yy - cy) / R, np.arctan2(yy - cy, xx - cx)
        if k == "0":
            e = v - BLOW
            q = 0.55 * ss(-0.65, 0.0, e) ** 2 + 1.5 * math.exp(-max(0, e) / 0.16) * (e >= 0) + 0.45 * math.exp(-max(0, e) / 0.7) * (e >= 0)
            r = r / (0.7 + 5.5 * ss(-0.6, 0.12, e))
            g = q * (np.exp(-r ** 2) + 0.6 * np.exp(-r / 1.6))
        elif k == "J" or v < IN1:
            q = 0.30 + 0.16 * ss(IN0, IN1 - 0.1, v)
            g = q * (0.8 * np.exp(-(r / 0.9) ** 2) + 0.5 * np.exp(-r / 1.2))
        else:
            d = max(0.0, v - BURST)
            on = ss(BURST - 0.02, BURST + 0.12, v)
            beam = np.zeros_like(r)
            for f, sp, ph in ((5, 0.35, 0.0), (9, -0.5, 1.7), (14, 0.7, 0.6)):
                beam += np.clip(np.sin(th * f + sp * v * 2 + ph), 0, 1) ** 7
            reach = 1.2 + 9 * d
            g = on * (1.4 * np.exp(-(r / (0.30 + 0.62 * ss(0.35, 1.4, d))) ** 2) + 0.75 * beam * np.exp(-r / reach) * np.clip(r / 0.5, 0, 1) + (0.30 + 0.25 * ss(0.8, 1.8, d)) * np.exp(-r / (1.5 + 5 * d)))
            z = ss(IN1, BURST, v)                            # (the block's own glow, now his: it only ever grows)
            g += (1 - on) * ((0.46 + 0.04 * z) * (mix(0.8, 0.45, z) * np.exp(-(r / mix(0.9, 0.7, z)) ** 2) + 0.5 * np.exp(-r / 1.2)) + 0.45 * z * np.exp(-(r / 0.42) ** 2))
    col = np.array([1.0, 0.80, 0.46] if k != "0" else [1.0, 0.36, 0.86], np.float32)
    g = np.clip(g, 0, 2)[..., None]
    a = 1 - (1 - a) * (1 - np.clip(g * col, 0, 1))
    a = a + np.clip(g - 1, 0, 1) * (1 - a)
    Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(path)
