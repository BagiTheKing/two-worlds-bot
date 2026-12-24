"""The leap (finale 4/5, redone after the creator's own clip): one sequence on the film's set, with its own clock u.

A 0.0  the block's own view, hurtling at the Noob and Steve, and into the Noob's arms: too hard to hold
B 1.7  behind him: it knocks him back, drops on the dock, cracks it and springs up and out over the void; he sprints after it, plants, leaps
C 4.55 the block's view again, coming down out of the sky into his hands
D 5.15 in profile: he has it, and holds it (no explosion: the creator found it confusing)
E 6.95 (same shot) over his shoulder and straight down into the abyss
The block only ever does what a thrown thing does: two bounces, two arcs. If he doesn't leap, it is gone.

`install(F)` puts it in place of the chapter's own staging: every picture is then F.render_frames at t = T0 + u."""
import math
import random

import bpy
from mathutils import Matrix, Quaternion, Vector

T0, END = 17.0, 10.0
CUT_B, DECK, OFF, CUT_C, HIT, GRAB, TIP = 1.7, 2.6, 3.3, 4.55, 5.15, 5.4, 6.95      # DECK: it strikes the dock
CUTS = [T0 + CUT_B, T0 + CUT_C, T0 + HIT]
HUB = Vector((-3.4, -27.3, 13.55))                          # the middle of his chest when it hits him
UP = 1.45                                                    # his chest above his feet
SIDE = -1.0                                                  # the turn of his head that brings his face to the +y side
FAR = Vector((-17.0, -4.0, -3.0))
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def ss(a, b, x):
    x = min(1.0, max(0.0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def lin(a, b, x):
    return min(1.0, max(0.0, (x - a) / (b - a)))


def mix(a, b, k):
    return a + (b - a) * k


SMASH = 0.62


def lie(head, front):
    z = Vector(head).normalized()
    f = Vector(front)
    f = (f - z * f.dot(z)).normalized()
    return Matrix(((-f).cross(z), -f, z)).transposed().to_quaternion()


def keys(u, ks):
    """Ease through [(u, value)], values floats, vectors or quaternions."""
    if u <= ks[0][0]:
        return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if u < b:
            k = ss(a, b, u)
            return va.slerp(vb, k) if isinstance(va, Quaternion) else mix(va, vb, k)
    return ks[-1][1]


def shake(u, amp, f=9.0, seed=0.0):
    return Vector([amp * (math.sin(u * f * a + seed + p) + 0.5 * math.sin(u * f * 2.3 * a + p * 3)) for a, p in ((1.0, 0.3), (1.17, 2.1), (0.91, 4.4))])


# ------------------------------------------------------------------ where he is
PLANT = 3.10                                                 # both the last step and the crouch before he goes
BONK, RS = 1.68, 2.05                                        # it slams into him; he is off after it
RUN0, EDGE = 6.35, 3.30


def run_x(u):
    return RUN0 - (RUN0 - EDGE) * lin(RS, PLANT, u) ** 1.45


def gait(u):
    """The angle of his run, turned by the ground he covers: his feet never skate."""
    return math.pi * (RUN0 - run_x(u)) / 1.02


def chest(u):
    """The middle of his chest."""
    if u < BONK:                                             # he gives ground, braced for it
        return Vector((mix(4.7, 5.7, ss(0.25, 1.25, u)), -27.3, 11.0 + UP - 0.10 * ss(1.0, 1.5, u)))
    if u < RS:                                               # and it throws him back
        d = u - BONK
        return Vector((mix(5.7, RUN0, 1 - math.exp(-d / 0.09)), mix(-27.3, -26.9, ss(BONK, DECK, u)), 11.0 + UP - 0.10 * math.exp(-d / 0.1) - 0.16 * math.sin(math.pi * lin(0.05, 0.42, d))))
    crouch = ss(PLANT - 0.12, PLANT + 0.06, u) * (1 - ss(PLANT + 0.08, OFF + 0.05, u))
    if u < OFF:
        s = lin(PLANT, OFF, u)
        return Vector((run_x(u) - 0.42 * s * s, mix(-27.3, -26.9, ss(BONK, DECK, u)), 11.0 + UP + 0.13 * abs(math.sin(gait(u))) * (1 - ss(PLANT - 0.1, PLANT, u)) - 0.30 * crouch + 0.10 * s ** 3))
    if u < HIT:                                              # up and out, the world slowing round him
        s = lin(OFF, HIT, u)
        e = 1 - (1 - s) ** 1.15
        z = 11.0 + UP + 0.10
        return Vector((mix(EDGE - 0.42, HUB.x, e), mix(-26.9, HUB.y, e), z + (HUB.z - z) * e + 1.0 * math.sin(math.pi * min(1, s ** 0.85)) - 0.30 * crouch))
    d = u - HIT                                              # its weight carries him back, then the fall takes him
    p = HUB + X * 1.0 * (1 - math.exp(-d / 0.38)) - Z * (2.9 * d ** 1.75)
    if u > TIP - 0.5:
        g = u - (TIP - 0.5)
        p = p + Vector((-0.35 * ss(0, 1.5, g), -0.5 * ss(0, 2, g), -0.30 * g ** 2.0 - 0.75 * max(0, g - 0.7) ** 2.2))
    return p


Q_RUN = lie((-0.22, 0, 0.97), (-1, 0, -0.22))
TURNS = [(BONK, lie((0, 0, 1), (-1, -0.03, 0))), (BONK + 0.10, lie((0.34, 0.06, 0.94), (-0.94, 0.0, 0.34))), (RS - 0.02, lie((0.06, 0, 1), (-1, 0, 0.06))), (RS + 0.25, Q_RUN), (PLANT - 0.12, Q_RUN), (PLANT + 0.06, lie((-0.42, 0, 0.90), (-0.90, 0, -0.42))), (OFF + 0.12, lie((-0.16, 0.03, 0.98), (-0.98, 0, -0.16))),
         (OFF + 0.65, lie((0.10, 0.10, 1), (-1, 0.10, 0.10))), (HIT, lie((-0.34, 0.0, 0.94), (-0.94, 0.12, -0.34))),
         (HIT + 0.36, lie((0.15, -0.04, 0.98), (-0.93, 0.36, 0.15))), (GRAB + 0.75, lie((0.10, -0.10, 1.0), (-0.95, 0.42, 0.06))), (TIP - 0.1, lie((-0.42, 0.10, 0.90), (-0.90, 0.35, -0.42)))]


def tumble(u):
    """Down the well, seen from above: his back to us, his head up the picture, rolling with the weight in his arms."""
    d = u - TIP
    a = 0.42 + 0.36 * math.sin(d * 2.1 - 0.7) + 0.10 * math.sin(d * 5.3)       # the roll, in the picture
    n = 0.42 + 0.16 * math.sin(d * 2.9 + 0.4)                                  # how far his head comes up at us
    up, right = Vector((-0.756, -0.655, 0)), Vector((-0.655, 0.756, 0))
    return lie(up * math.cos(a) + right * math.sin(a) + Z * n, right * (0.95 + 0.25 * math.sin(d * 1.7)) - up * 0.25 - Z * 0.75)   # half turned, so what he holds is seen


def turn(u):
    if u < TIP - 0.1:
        return keys(u, TURNS)
    return TURNS[-1][1].slerp(tumble(u), ss(TIP - 0.1, TIP + 0.75, u))


def pose(u):
    if u < BONK:                                             # braced, stepping back, and both arms out for it
        b, r = ss(0.2, 0.45, u), ss(1.0, 1.5, u)
        s = math.sin(2 * math.pi * 1.6 * u) * b * (1 - r)
        return {"hips_drop": 0.22 - 0.1 * b, "chest_lean": 16 - 6 * b + 4 * r, "head_nod": -12, "arm_sl": {"fwd": mix(-20 - 14 * s, 84, r), "out": 14}, "arm_sr": {"fwd": mix(26 + 14 * s, 80, r), "out": 14},
                "leg_sl": {"fwd": 22 * (1 - b) + 24 * s + 24 * r}, "leg_sr": {"fwd": -24 * (1 - b) - 24 * s - 24 * r}}
    if u < RS + 0.25:                                        # it bursts through his hands: arms thrown wide, one leg back to save himself
        k = ss(RS - 0.08, RS + 0.25, u)
        h = ss(BONK, BONK + 0.09, u)
        s = math.sin(gait(u))
        up_ = lambda a, b, c: mix(mix(a, b, h), c, k)
        return {"hips_drop": 0.0, "chest_lean": up_(14, -16, 12), "chest_twist": 7 * s * k, "head_nod": up_(-12, -26, -10), "arm_sl": {"fwd": up_(84, 118, -34 * s), "out": up_(14, 50, 5)}, "arm_sr": {"fwd": up_(80, 96, 34 * s), "out": up_(14, 58, 5)},
                "leg_sl": {"fwd": up_(24, 34, 44 * s)}, "leg_sr": {"fwd": up_(-24, -34, -44 * s)}}
    fl = math.sin(u * 7.0)
    arm = lambda ks: {"fwd": keys(u, [(a, b) for a, b, _ in ks]), "out": keys(u, [(a, c) for a, _, c in ks])}
    if u < PLANT - 0.12:
        w = gait(u)
        s = math.sin(w)
        return {"hips_drop": 0.0, "chest_lean": 12, "chest_twist": 7 * s, "head_nod": -10, "arm_sl": {"fwd": -34 * s, "out": 5}, "arm_sr": {"fwd": 34 * s, "out": 5},
                "leg_sl": {"fwd": 44 * s}, "leg_sr": {"fwd": -44 * s}}
    P = PLANT - 0.12
    s0 = math.sin(gait(P))
    kick = lambda k: 44 * math.sin(2 * math.pi * 0.95 * (u - OFF - 0.12) + k) * (1 - ss(HIT - 0.45, HIT - 0.1, u))        # still running, on air
    air = ss(OFF + 0.05, OFF + 0.35, u) * (u < HIT)
    ll = keys(u, [(P, 44 * s0), (PLANT + 0.04, 50), (OFF + 0.04, -46), (OFF + 0.35, -30)]) * (1 - air) + (kick(-1.2) + 16 * ss(HIT - 0.45, HIT, u)) * air
    rl = keys(u, [(P, -44 * s0), (PLANT + 0.04, -40), (OFF + 0.04, 58), (OFF + 0.35, 40)]) * (1 - air) + (kick(1.94) - 26 * ss(HIT - 0.45, HIT, u)) * air
    if u >= HIT:                                             # thrown forward by the blow, then loose in the air
        loose = ss(HIT + 0.4, HIT + 0.9, u)
        sw = math.sin(u * 5.2)
        ll = keys(u, [(HIT, 16), (HIT + 0.26, 58), (GRAB + 0.7, 26), (TIP, 8), (TIP + 0.6, 24), (END, 18)]) + (13 + 9 * ss(TIP, TIP + 0.8, u)) * sw * loose
        rl = keys(u, [(HIT, -26), (HIT + 0.30, 42), (GRAB + 0.7, 4), (TIP, -8), (TIP + 0.6, -16), (END, -20)]) - (13 + 9 * ss(TIP, TIP + 0.8, u)) * math.sin(u * 5.2 + 0.5) * loose
    return {"hips_drop": 0.0, "chest_lean": keys(u, [(P, 12), (PLANT + 0.05, 30), (OFF + 0.1, -10), (OFF + 0.6, -4), (HIT - 0.15, 2), (HIT + 0.2, 18), (GRAB + 0.5, 13), (TIP, 8), (END, 4)]),
            "head_nod": keys(u, [(P, -10), (PLANT + 0.05, -26), (OFF + 0.3, -28), (CUT_C, -34), (HIT - 0.1, -12), (GRAB, 12), (GRAB + 0.5, 18), (TIP + 0.4, 2), (END, -6)]) + 3 * fl * (u > TIP),
            "head_turn": SIDE * keys(u, [(HIT, 6), (GRAB + 0.3, 34), (TIP - 0.4, 34), (TIP, 22), (END, 0)]), "head_tilt": keys(u, [(HIT, 0), (GRAB + 0.3, 8), (TIP, 0)]),
            # both arms thrown back in the crouch, flung up with the leap, treading the air, then out for it; they give under the blow, and fold it in
            "arm_sl": arm([(P, -34 * s0, 5), (PLANT + 0.05, -58, 12), (OFF + 0.12, 142, 14), (OFF + 0.55, 84, 34), (OFF + 0.95, 132, 26), (HIT - 0.50, 138, 22), (HIT - 0.10, 96, 13), (HIT + 0.05, 88, 6), (HIT + 0.24, 50, -2), (GRAB + 0.3, 57, -8), (TIP, 57, -9), (END, 60, -9)]),
            "arm_sr": arm([(P, 34 * s0, 5), (PLANT + 0.05, -58, 12), (OFF + 0.12, 150, 14), (OFF + 0.50, 128, 28), (OFF + 0.90, 92, 36), (HIT - 0.48, 130, 24), (HIT - 0.10, 95, 13), (HIT + 0.05, 86, 6), (HIT + 0.26, 49, -2), (GRAB + 0.33, 56, -8), (TIP, 56, -9), (END, 58, -9)]),
            "leg_sl": {"fwd": ll, "out": 6}, "leg_sr": {"fwd": rl, "out": 6}}


def face(u):
    will = {"both_to": 0.05, "both_ti": -0.85, "both_tm": -0.40, "both_ps": 1.0, "both_h": 1.6, "both_px": 0.0, "m_arch": 0.18, "m_o": 0.0, "m_w": 1.5}
    if u >= HIT:                                          # his: jaw set
        will.update({"both_ti": -1.05, "both_h": 1.45, "both_open": 1.0, "m_o": 0.0, "m_arch": 0.30, "m_w": 1.6})
    return will


# ------------------------------------------------------------------ where the block is
def _arc(p, q, t0, t1, g, u):
    """Thrown from p at t0, at q at t1: nothing but gravity on the way."""
    T, d = t1 - t0, u - t0
    v = (Vector(q) - Vector(p) + Z * 0.5 * g * T * T) / T
    return Vector(p) + v * d - Z * 0.5 * g * d * d


AT_HIM, AT_DECK = Vector((4.55, -27.45, 13.05)), Vector((3.35, -27.95 + 0.35, 11.50))


def block(u):
    if u < BONK:
        return Vector((-60, -80, -40))                       # we are the block
    if u < DECK:                                             # off him, on to the dock
        return _arc(AT_HIM, AT_DECK, BONK, DECK, 9.8, u)
    if u < HIT:                                              # and up, out over the void (the world slowing round it)
        return _arc(AT_DECK, HUB + X * -1.30 - Z * 0.12, DECK, HIT, 6.0, u)
    c, q = chest(u), turn(u)
    f, h = q @ Vector((0, -1, 0)), q @ Z
    d = u - HIT                                              # it drives in, his arms give, and he has it
    gap = 0.98 + 0.34 * math.exp(-d / 0.13) - 0.05 * math.sin(math.pi * lin(0.12, 0.6, d))
    p = c + f * gap + h * (-0.05 - 0.10 * math.exp(-d / 0.2) - 0.24 * math.sin(math.pi * lin(0.0, 0.75, d)) ** 1.0)
    return p + (HUB + X * -1.30 - Z * 0.12 - (HUB + (turn(HIT) @ Vector((0, -1, 0))) * 1.32 + (turn(HIT) @ Z) * -0.15)) * math.exp(-d / 0.10)


def spin(u):
    if u < HIT:
        return Quaternion((0.3, 1, 0.45), u * 9.0)
    return Quaternion((0.3, 1, 0.45), HIT * 9.0 + 9.0 * 0.17 * (1 - math.exp(-(u - HIT) / 0.17)))        # his hands stop it


# ------------------------------------------------------------------ the camera
def camera_at(u):
    c = chest(u)
    if u < CUT_B:                                            # the block's eyes: tumbling in over the chasm
        s = u / CUT_B
        k = 0.74 * s + 0.26 * s ** 3
        a, b = Vector((-19.0, -33.5, 17.5)), Vector((4.50, -27.35, 13.0))
        hit = math.exp(-max(0, u - SMASH) / 0.16) * (u >= SMASH)
        loc = a.lerp(b, k) + Vector((0, 0, 1.2 * math.sin(math.pi * k))) + shake(u, 0.05 + 0.05 * s + 0.16 * hit, 9 + 8 * hit)
        look = Vector((3.4, -27.0, 12.1)).lerp(c + Vector((0, 0, 0.55)), ss(0.7, 1.3, u))
        return {"loc": loc, "look": look, "lens": mix(26, 17, ss(0.6, 1.5, u)), "roll": mix(34, -9, ss(0, 1.35, u)) + 16 * hit * math.sin((u - SMASH) * 26), "fstop": 8.0, "focus": max(1.0, (c - loc).length)}
    if u < CUT_C:                                            # low behind him: past his shoulder as it knocks him back, at his heels, off the edge with him, looking up after it
        o = ss(OFF - 0.05, CUT_C + 0.1, u)
        w = 1 - ss(DECK + 0.06, OFF - 0.02, u)
        up_ = ss(OFF - 0.02, OFF + 0.55, u)
        lag = 0.45 * math.sin(math.pi * lin(OFF - 0.1, OFF + 0.8, u))
        low = 0.42 * math.sin(math.pi * lin(OFF - 0.05, OFF + 1.0, u)) + 0.25 * up_
        loc = c + Vector((mix(3.0, 3.3, o) + lag + 0.25 * w, mix(0.10, 1.9, o) - 1.35 * w, mix(-0.72, -0.45, o) + 0.95 * w - low))
        hit = math.exp(-(u - BONK) / 0.12) + 0.8 * math.exp(-max(0, u - DECK) / 0.10) * (u >= DECK)
        loc += shake(u, 0.045 * (1 - o) + 0.012 + 0.10 * hit, 11.0) + Z * 0.05 * math.sin(2 * gait(u)) * (1 - o)
        look = c + Vector((mix(-1.6, -2.4, o), mix(0.0, -0.25, o) - 0.35 * w, mix(0.10, 0.45, o) + 1.35 * up_))
        return {"loc": loc, "look": look, "lens": mix(18, 19, o), "roll": 3.0 * math.sin(gait(u)) * (1 - o) - 7 * o, "fstop": 5.6, "focus": (c - loc).length}
    if u < HIT:                                              # the block's eyes again: down out of the sky, into his hands
        s = lin(CUT_C, HIT, u)
        head = c + Vector((0, 0, 0.75))
        loc = block(u) + shake(u, 0.04 * s, 15.0)
        return {"loc": loc, "look": head + Vector((0, 0, mix(-0.7, -0.28, s))), "lens": mix(20, 17, s), "roll": mix(-30, 7, ss(0, 1, s)), "fstop": 8.0, "focus": max(0.8, (head - loc).length)}
    d = u - HIT                                              # square to him as he takes it, and closer; over the shoulder; down
    o = ss(TIP - 0.35, TIP + 1.0, u)
    at = c.lerp(block(u), 0.42 * (1 - o) + 0.12 * o)
    side = Vector((-0.10, 1.0, 0.0)).lerp(Vector((-0.50, 0.90, -0.10)), ss(HIT, GRAB, u)).normalized()
    dist = keys(u, [(HIT, 4.6), (GRAB + 0.8, 3.6), (TIP, 3.4)])
    p0 = at + side * dist
    fall = max(0.0, u - TIP)
    p1 = c + Vector((0.9, 1.3, 3.3)) + Z * (0.9 * fall ** 1.5 + 0.95 * max(0, fall - 0.9) ** 2.2) # he drops away from us
    loc = p0.lerp(p1, o)
    kick = 0.07 * math.exp(-d / 0.16)
    loc += shake(u, 0.012 + kick, 21.0)
    up = (Z * (1 - o) + Vector((-0.75, -0.65, 0)) * o).normalized()
    if d < 2:
        up = (up + X * 0.10 * math.exp(-d / 0.5) * math.cos(d * 9)).normalized()
    return {"loc": loc, "look": at, "lens": mix(keys(u, [(HIT, 26), (GRAB, 32), (TIP, 32)]), 22, o), "fstop": 4.0, "focus": (c - loc).length, "up": up}


SLAB_GO = (camera_at(SMASH)["loc"] - camera_at(SMASH - 0.3)["loc"]).normalized()     # the way we fly
_x = SLAB_GO.cross(Z).normalized()
_n = (Quaternion(_x, math.radians(38)) @ _x.cross(SLAB_GO)).normalized()                # its top, tipped 13 degrees up into our way
if _n.dot(SLAB_GO) > 0:
    _n = (Quaternion(_x, math.radians(-38)) @ _x.cross(SLAB_GO)).normalized()
SLAB_Q = Matrix((_x, _n.cross(_x), _n)).transposed().to_quaternion()
PIERCE = Vector((0.1, 0.1, 0))                               # it goes through near the far end: a loose chunk, coming up at us
SLAB = camera_at(SMASH)["loc"] + SLAB_GO * 0.25 - SLAB_Q @ PIERCE


# ------------------------------------------------------------------ the actors, as the chapter's staging wants them
def stage(st, t, h):
    u = t - T0
    c, q = chest(u), turn(u)
    n = st["noob"]
    n["quat"], n["yaw"] = q, 0.0
    n["loc"] = c - q @ Vector((0, 0, UP))
    n["pose"] = pose(u)
    n["face"].update(face(u))
    s, sp = st["steve"], st["steve"]["pose"]
    fear = {"both_ps": 1.35, "both_to": -0.25, "both_ti": 0.25, "both_tm": 0.12, "both_px": 0.0, "both_h": 1.6, "bb_raise": 1.6, "bb_tilt": -1.0, "bb_arch": 0.5, "m_o": 1.0, "m_w": 1.5, "m_arch": 0.45}
    s["face"].update(fear)
    s["lean"], s["roll"] = 0.0, 0.0
    sp.clear()
    if u < CUT_B:
        k = ss(0.15, 0.6, u)
        s["loc"], s["yaw"] = Vector((4.30 + 0.25 * k, -25.75 + 0.15 * k, 11.0)), -92
        sp.update({"root_yaw": 0, "hips_drop": 0.08, "chest_lean": -16 * k + 2 * math.sin(u * 14), "head_nod": -4, "head_tilt": -6, "head_turn": 4,
                   "arm_sr": {"fwd": 30 + 66 * k, "out": 24, "elbow": 40}, "arm_sl": {"fwd": 30 + 74 * k, "out": 12, "elbow": 62}, "leg_sr": {"fwd": -18 * k}})
    else:                                                    # his arms come down, he turns, and reaches as he goes by: one step too late
        a = 1 - ss(CUT_B, CUT_B + 0.55, u)
        k = ss(PLANT - 0.40, PLANT + 0.15, u)
        w = ss(OFF + 0.45, CUT_C - 0.05, u)                  # the edge goes: he staggers back from it
        s["loc"] = Vector((4.55 + 0.75 * w, mix(-25.42, -25.6, a), 11.0))        # (clear of the fence behind him)
        s["yaw"] = mix(mix(-20, -92, a), -78, ss(PLANT - 0.40, PLANT + 0.2, u))
        sp.update({"root_yaw": 0, "hips_drop": 0.10, "chest_lean": -12 * a + 6 + 16 * k - 26 * w, "head_nod": -4 - 6 * w, "head_turn": 10 * (1 - k),
                   "arm_sr": {"fwd": mix(mix(22, 88, k), 74, a), "out": 12 + 24 * w, "elbow": 8 + 32 * a}, "arm_sl": {"fwd": mix(mix(14, 60, k), 80, a), "out": 18 + 20 * w, "elbow": 26 + 30 * a},
                   "leg_sl": {"fwd": 26 * k - 40 * w}, "leg_sr": {"fwd": -20 * k + 36 * w}})
    p = st["patch"]
    p["loc"] = Vector((4.6, -24.4, 13.4)) + Z * 0.06 * math.sin(u * 5)
    p["yaw"], p["hide"], p["by_face"] = -100, u >= HIT, 0
    p["eye"].update({"open": 1.0, "wide": 1.0})
    cu = st["cube"]
    b = block(u)
    held = ss(HIT + 0.10, HIT + 0.62, u)
    cu.update({"loc": b, "quat": spin(u), "held": held, "front": 0.50, "up": 0.98, "static": 0.0, "shut": 1.0, "glow": 1.0})
    fx = st["fx"]
    fx.update({"fog": 0.006, "motes": False, "debris": 0.0, "key": 0.35, "shutter": 0.5})
    glow = 1.0
    L = []
    if u < CUT_B:
        e = c + Vector((0, 0.6, 0.3))
        L = [{"loc": Vector((-13, -28, 14.5)), "to": e, "energy": 420, "color": "#FFB0EA", "size": 1.6},
             {"loc": camera_at(u)["loc"] + Vector((0.2, -2.2, -1.4)), "to": e, "energy": mix(3, 150, ss(0.6, 1.35, u)) * (1 - 0.62 * ss(1.25, 1.6, u)), "color": "#FFE9CF", "size": 0.9},
             {"loc": e + Vector((2.4, 1.4, 3.0)), "to": e, "energy": 260, "color": "#8FA8FF", "size": 1.4}]
    elif u < HIT and u >= CUT_C:
        L = [{"loc": camera_at(u)["loc"] + Vector((0.1, 0, -0.5)), "to": c, "energy": mix(70, 40, lin(CUT_C, HIT, u)), "color": "#FFE3B8", "size": 0.9},
             {"loc": c + Vector((2.6, 1.0, 1.4)), "to": c, "energy": 170, "color": "#8FA8FF", "size": 1.4},
             {"loc": c + Vector((1.2, -2.4, 0.8)), "to": c, "energy": 120, "color": "#FF5FE0", "size": 1.0}]
    else:
        near = math.exp(-max(0, (b - c).length - 1.0) / 2.2)
        L = [{"loc": b + (c - b).normalized() * 0.55, "to": c + Z * 0.2, "energy": mix(42, 20, held) * near * glow, "color": "#FFD9A0", "size": 0.8},   # its light on him
             {"loc": c + Vector((1.4, -2.6, 2.4)), "to": c, "energy": 330, "color": "#7C8CFF", "size": 1.4},                                 # a cold rim from behind
             {"loc": c + Vector((2.2, 2.4, 0.9)), "to": c, "energy": 60, "color": "#C9A8FF", "size": 2.0},
             {"loc": b + Vector((0, 1.0, 0.8)), "to": c + Z * 0.9, "energy": (7 + 3 * ss(GRAB - 0.3, GRAB + 0.4, u)) * near * (u >= HIT), "color": "#FFD9A0", "size": 0.8}]
    st["lamps"] = L


def camera(st, t, h):
    return camera_at(t - T0)


# ------------------------------------------------------------------ sparks, the shock ring, lightning, planks, clouds
def _emit(name, col, k, alpha=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, e = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value, e.inputs["Strength"].default_value = (*col, 1), k
    nt.links.new(e.outputs[0], o.inputs[0])
    return m, e


def _ob(E, name, me, mat):
    ob = bpy.data.objects.new(name, me)
    if mat is not None and not me.materials:
        me.materials.append(mat)
    E.sc.collection.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    ob.hide_render = True
    ob.visible_shadow = False
    return ob


def _cube(name):
    me = bpy.data.meshes.new(name)
    v = [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    return me


def build(E):
    if hasattr(E, "leap"):
        for ob in E.leap["all"]:
            bpy.data.objects.remove(ob, do_unlink=True)
    r = random.Random(7)
    L = E.leap = {"all": []}
    mg, _ = _emit("leap_magenta", (1.0, 0.03, 0.42), 2.6)
    wh, _ = _emit("leap_hot", (1.0, 0.30, 0.62), 4.0)
    ma, mb = _cube("leap_spark"), _cube("leap_spark_hot")
    ma.materials.append(mg)
    mb.materials.append(wh)

    def many(n, tag):
        obs = [_ob(E, f"{tag}_{i}", mb if r.random() < 0.3 else ma, None) for i in range(n)]
        L["all"] += obs
        return obs
    unit = lambda: Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
    L["trail"] = [(ob, i / 150, unit(), r.uniform(0.35, 0.95), r.uniform(0.03, 0.10)) for i, ob in enumerate(many(150, "leap_trail"))]
    L["wake"] = [(ob, r.random(), unit(), r.uniform(0.5, 1.2), r.uniform(0.012, 0.034)) for ob in many(50, "leap_wake")]
    L["arcs"] = []
    for i in range(6):
        cu = bpy.data.curves.new(f"leap_arc_{i}", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.007, 1
        sp = cu.splines.new("POLY")
        sp.points.add(9)
        cu.materials.append(mg if i % 3 else wh)
        ob = _ob(E, cu.name, cu, None)
        L["arcs"].append(ob)
        L["all"].append(ob)
    # the block white-hot: a burning skin over the cell, which cools once he has it and shows who is inside
    hot = bpy.data.materials.new("leap_core")
    hot.use_nodes = True
    nt = hot.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    out, mx, tr, em, lw, rp = N("ShaderNodeOutputMaterial"), N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeEmission"), N("ShaderNodeLayerWeight"), N("ShaderNodeValToRGB")
    lw.inputs[0].default_value = 0.4
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (1.0, 0.86, 0.60, 1), (1.0, 0.50, 0.20, 1)
    em.inputs["Strength"].default_value = 1.12
    nt.links.new(lw.outputs["Facing"], rp.inputs[0])
    nt.links.new(rp.outputs[0], em.inputs["Color"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    cm = _cube("leap_core")
    cm.materials.append(hot)
    core = _ob(E, "leap_core", cm, None)
    dim = max(E.cell.dimensions)
    core.scale = (dim * 1.015,) * 3
    bv = core.modifiers.new("b", "BEVEL")
    bv.width, bv.segments = 0.06, 3
    L["core"], L["core_k"] = core, mx.inputs[0]
    L["all"].append(core)
    # planks torn up under his feet
    wood = next((x for x in bpy.data.objects["old_bridge_stub"].data.materials if x), None) or bpy.data.objects["old_bridge"].data.materials[0]
    pm = _cube("leap_plank")
    pm.materials.append(bpy.data.materials.get("leap_wood") or _wood())
    dock_build(E, random.Random(11))
    L["planks"] = []
    for i in range(20):
        ob = _ob(E, f"leap_plank_{i}", pm, None)
        ob.visible_shadow = True
        L["all"].append(ob)
        x = r.uniform(3.0, 4.0)
        L["planks"].append((ob, Vector((x, -26.9 + r.choice((-1, 1)) * r.uniform(0.2, 1.1), 11.05)), Vector((r.uniform(-1.6, 1.0), r.choice((-1, 1)) * r.uniform(0.5, 2.2), r.uniform(2.0, 5.0))),
                            unit(), r.uniform(3, 11), Vector((r.uniform(.16, .5), r.uniform(.06, .13), r.uniform(.03, .06)))))
    yl = bpy.data.materials.new("leap_brick")
    yl.use_nodes = True
    b = yl.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.90, 0.52, 0.05, 1), 0.35
    bm = _cube("leap_brick")
    bm.materials.append(yl)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.5, depth=1.0)
    so = bpy.context.object
    st = so.data
    st.name = "leap_stud"
    st.materials.append(yl)
    bpy.data.objects.remove(so)
    L["slab"] = []
    n, w_ = 4, 5
    for i in range(n):
        for j in range(w_):
            ob, sd = _ob(E, f"leap_brick_{i}_{j}", bm, None), _ob(E, f"leap_stud_{i}_{j}", st, None)
            for o in (ob, sd):
                o.visible_shadow = True
                L["all"].append(o)
            q = Vector(((i - n // 2) * 0.62, (j - w_ // 2) * 0.62, 0))
            w = q - PIERCE                                   # blown forward and outward, clear of our path
            out = SLAB_Q @ (Vector((w.x, w.y, 0)) if w.length > 0.4 else Vector((r.choice((-1, 1)), r.uniform(-1, 1), 0)))
            out = (out - SLAB_GO * out.dot(SLAB_GO) + unit() * 0.25 + Z * r.uniform(-.4, .4)).normalized()
            near = math.exp(-w.length / 1.3)
            L["slab"].append((ob, sd, q, SLAB_GO * (17 * near + 1) + out * (9 * near + 2.0), unit(), r.uniform(3, 11), w.length))
    clouds(E, r)
    # the other world hangs far off across the void: nowhere to land. And his run is clear of tall grass.
    if not hasattr(E, "leap_set"):
        E.leap_set = [(o, o.location.copy()) for o in bpy.data.objects if o.name.startswith("rbx_") and o.parent is None]
    if not hasattr(E, "leap_mown"):
        E.leap_mown = True
        import bmesh
        o = bpy.data.objects["island_plants"]
        bm_ = bmesh.new()
        bm_.from_mesh(o.data)
        gone = [f for f in bm_.faces if 3.6 < f.calc_center_median().x < 13.2 and -30.2 < f.calc_center_median().y < -25.5]
        print("LEAP set", len(E.leap_set), "grass faces", len(gone), "of", len(bm_.faces), flush=True)
        bmesh.ops.delete(bm_, geom=gone, context="FACES")
        bm_.to_mesh(o.data)
        bm_.free()
    for o, p in E.leap_set:
        o.location = p + FAR


def dock_build(E, r):
    """The stub of the old bridge, in pieces: boards and posts, standing exactly where the whole one stands."""
    stub = bpy.data.objects["old_bridge_stub"]
    plank, log = stub.data.materials[0], stub.data.materials[1]

    def piece(name, sc, mat, u0, v0):
        me = bpy.data.meshes.new(name)
        V = [(x * sc[0], y * sc[1], z * sc[2]) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]
        me.from_pydata(V, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        uv = me.uv_layers.new(name="UVMap")
        for p in me.polygons:
            ax = max(range(3), key=lambda i: abs(p.normal[i]))
            a, b = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[ax]
            for li in p.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = ((co[a] + sc[a] / 2 + u0[a]) % 1.0001, (co[b] + sc[b] / 2 + u0[b]) % 1.0001)
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        E.sc.collection.objects.link(ob)
        ob.rotation_mode = "QUATERNION"
        ob.hide_render = True
        E.leap["all"].append(ob)
        return ob
    out = []
    for yi in range(3):
        for zi in range(4):
            wood = zi >= 2
            nx, ny, nz = (2, 1, 4) if wood else (2, 2, 1)
            sc = (1 / nx, 1 / ny, 1 / nz)
            for a in range(nx):
                for b in range(ny):
                    for c in range(nz):
                        o0 = (a * sc[0], b * sc[1], c * sc[2])
                        home = Vector((3 + o0[0] + sc[0] / 2, -28 + yi + o0[1] + sc[1] / 2, 7 + zi + o0[2] + sc[2] / 2))
                        ob = piece(f"leap_dock_{len(out)}", sc, plank if wood else log, o0, None)
                        out.append((ob, home, 0.34 * (11 - home.z) / 4 + 0.10 * abs(home.y + 26.9) / 1.5 + r.uniform(0, 0.10),     # it goes from under his feet down
                                    Vector((r.uniform(-1.9, -0.1), r.uniform(-1.1, 1.1), r.uniform(-0.4, 1.5) * (home.z > 9.5))), Vector((r.gauss(0, .5), r.gauss(0, 1), r.gauss(0, .5))).normalized(), r.uniform(1.0, 4.5)))
    posts = [bpy.data.objects[n] for n in ("post_3_-1", "post_3_1")]
    if not hasattr(E, "leap_posts"):
        E.leap_posts = [(o, o.matrix_world.copy()) for o in posts]
    E.leap["dock"] = out


def dock(E, u):
    """Whole until he drives off it; then it is gone, into the void."""
    gone = u >= DECK                                         # (cracked where it struck, still standing)
    crack = lin(DECK, DECK + 0.05, u)
    bpy.data.objects["old_bridge_stub"].hide_render = gone
    for ob, home, late, v, ax, w in E.leap["dock"]:
        ob.hide_render = not gone or u > TIP
        e = max(0.0, u - PLANT - 0.10 - late)
        e = e if u < CUT_C else (CUT_C - PLANT - 0.10 - late) + 0.8 * (u - CUT_C)
        near = math.exp(-((home - AT_DECK).length / 0.9) ** 2) * crack
        ob.location = home + v * e - Z * 3.4 * e * e - Z * 0.10 * near
        ob.rotation_quaternion = Quaternion(ax, w * e + 0.10 * near * (1 if w > 2.7 else -1))
    for i, (o, m) in enumerate(E.leap_posts):
        e = max(0.0, u - PLANT - 0.16 - 0.08 * i)
        o.matrix_world = Matrix.Translation(Vector((-1.0, (i * 2 - 1) * 0.5, 0.6)) * e - Z * 3.4 * e * e) @ m @ Matrix.Rotation((1.7 + i) * e, 4, "Y") if e > 0 else m


def _wood():
    m = bpy.data.materials.new("leap_wood")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.30, 0.15, 0.065, 1), 0.8
    return m


def clouds(E, r):
    """The abyss: a well of storm cloud, puff on puff, darker the deeper it goes."""
    import numpy as np
    m = bpy.data.materials.new("leap_cloud")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.075, 0.035, 0.17, 1), 1.0
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (0.10, 0.03, 0.30, 1), 0.07
    lw, pw, sb = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath")   # soft at the rim
    lw.inputs[0].default_value, pw.operation, sb.operation = 0.5, "POWER", "SUBTRACT"
    pw.inputs[1].default_value, sb.inputs[0].default_value = 2.2, 1.0
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    nt.links.new(pw.outputs[0], sb.inputs[1])
    nt.links.new(sb.outputs[0], b.inputs["Alpha"])
    ms = []
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0)
    o = bpy.context.object
    bv = np.array([v.co[:] for v in o.data.vertices])
    bf = np.array([p.vertices[:] for p in o.data.polygons])
    bpy.data.objects.remove(o)
    for k in range(5):                                       # a cumulus: big lumps, and small lumps budding off them
        V, Fc, at, big = [], [], 0, []
        for i in range(74):
            if i < 12:
                a, d = r.uniform(0, 6.283), r.uniform(0, 0.75) ** 0.7
                c, q = Vector((math.cos(a) * d, math.sin(a) * d, r.uniform(-.25, .3))), r.uniform(.30, .52)
                big.append((c, q))
            else:
                c0, q0 = r.choice(big)
                n = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0.25, 1))).normalized()
                c, q = c0 + n * q0 * 0.95, q0 * r.uniform(.22, .52)
            V.append(bv * q + np.array(c))
            Fc.append(bf + at)
            at += len(bv)
        me = bpy.data.meshes.new(f"leap_cloud_{k}")
        me.from_pydata(np.concatenate(V).tolist(), [], np.concatenate(Fc).tolist())
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.materials.append(m)
        ms.append(me)
    E.leap["clouds"] = []
    for i in range(230):
        dep = i / 230
        z = 4.5 - 78 * dep + r.uniform(-1.5, 1.5)
        a = i * 2.39996 + r.uniform(-.3, .3)
        rad = mix(11.5, 9.0, dep) + r.uniform(-0.6, 3.2)
        s = r.uniform(2.2, 4.6)
        ob = bpy.data.objects.new(f"leap_cloud_{i}", ms[i % 5])
        E.sc.collection.objects.link(ob)
        ob.location = Vector((-2.4 + math.cos(a) * rad, -28.0 + math.sin(a) * rad, z))
        ob.rotation_euler = (r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6))
        ob.scale = (s, s, s * r.uniform(.6, .9))
        E.leap["clouds"].append(ob)
        E.leap["all"].append(ob)
    for i in range(90):                                      # and the storm standing round them, far off
        a = math.radians(r.uniform(125, 330))
        d = r.uniform(24, 60)
        s = r.uniform(4.5, 11.0) * d / 40
        ob = bpy.data.objects.new(f"leap_bank_{i}", ms[i % 5])
        E.sc.collection.objects.link(ob)
        ob.location = Vector((math.cos(a) * d, -28.0 + math.sin(a) * d, r.uniform(-14, 9) * d / 45 + 3 - 5 * (i % 3 == 0)))
        ob.rotation_euler = (r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6))
        ob.scale = (s * 1.4, s * 1.4, s * .8)
        E.leap["clouds"].append(ob)
        E.leap["all"].append(ob)
    rock = bpy.data.materials.get("leap_rock") or bpy.data.materials.new("leap_rock")
    rock.use_nodes = True
    rock.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.035, 0.025, 0.05, 1)
    rm = _cube("leap_rock")
    rm.materials.append(rock)
    E.leap["rocks"] = []
    for i in range(70):                                      # broken blocks of both worlds, hanging in the void
        ob = _ob(E, f"leap_rock_{i}", rm if i % 3 else bpy.data.meshes["leap_plank"], None)
        ob.visible_shadow = True
        p = Vector((r.uniform(-9, 2.4), r.uniform(-52, -33.5), r.uniform(3, 20)))
        E.leap["rocks"].append((ob, p, Vector((r.gauss(0, 1), r.gauss(0, 1), 1)).normalized(), r.uniform(0.2, 0.9), r.uniform(0.12, 0.7)))
        E.leap["all"].append(ob)
    E.leap["well"] = []
    for i in range(7):                                       # lights down the well, colder and dimmer with depth
        ld = bpy.data.lights.new(f"leap_well_{i}", "POINT")
        ld.energy, ld.color, ld.shadow_soft_size = 5200 * 0.60 ** i, ((0.42, 0.28, 1.0) if i % 3 else (0.95, 0.25, 0.85)), 0.8
        ob = bpy.data.objects.new(ld.name, ld)
        ob.location = Vector((-2.4 + 6.5 * math.cos(i * 2.1), -28 + 6.5 * math.sin(i * 2.1), 0 - 9.5 * i))
        ob.visible_camera = False
        E.sc.collection.objects.link(ob)
        E.leap["well"].append(ob)
        E.leap["all"].append(ob)


def _streak(ob, p, v, w, stretch):
    ob.hide_render = False
    ob.location = p
    ob.rotation_quaternion = v.to_track_quat("Z", "Y") if v.length > 1e-4 else Quaternion()
    ob.scale = (w, w, max(w, w * stretch))


def effects(E, t):
    u, L = t - T0, E.leap
    seen = CUT_B <= u
    dock(E, u)
    for ob, ph, d, life, w in L["trail"]:                    # shed by the block as it flies
        on = False
        if DECK < u < CUT_C and ph < 0.30:                   # (a few: it flies, it doesn't burn)                            # (none at the catch: it read as an explosion)
            k = (u / life + ph * 7.13) % 1.0
            born = u - k * life
            if DECK < born < HIT + 0.15:
                p = block(min(born, HIT)) + d * (0.25 + 0.45 * k)
                on = True
                _streak(ob, p, (block(born) - block(born - 0.04)) + d * 0.1, w * (1 - k) * 0.45, 7)
        if not on:
            ob.hide_render = True
    eye = E.cam.matrix_world.translation
    for ob, ph, dv, life, w in L["wake"]:                    # shed all the way down, hanging in the air above him
        k = (u / life + ph) % 1.0
        born = u - k * life
        ob.hide_render = not (TIP + 0.1 < born and u < END + 1)
        if not ob.hide_render:
            _streak(ob, block(born) + dv * (0.75 + 0.7 * k), Z + dv * 0.15, w * (1 - k) ** 0.5, 4)
    for ob, *_ in L["wake"]:
        if not ob.hide_render and (ob.location - eye).length < (max(2.2, (chest(u) - eye).length - 0.2) if u < TIP + 0.8 else 2.2):
            ob.hide_render = True                            # (never a blurred blob on the lens, or across his face)
    # lightning crawling over the block, thrown into a new shape every other frame
    b = block(u)
    near = (OFF + 0.5 < u < CUT_C)
    r = random.Random(int(u * 12 + 1e-6) * 13 + 5)
    for i, ob in enumerate(L["arcs"]):
        ob.hide_render = not near or r.random() < 0.18
        if ob.hide_render:
            continue
        a = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        c = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        R = r.uniform(0.62, 1.0)
        ob.location = b
        for j, pt in enumerate(ob.data.splines[0].points):
            s = j / 9
            q = (a * (1 - s) + c * s).normalized() * mix(0.55, R, s)
            q += Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * 0.13
            pt.co = (*q, 1)
    at, tilt = SLAB, SLAB_Q
    for ob, sd, q, v, ax, w, far in L["slab"]:                    # a loose piece of the other world, in the block's way
        ob.hide_render = sd.hide_render = u >= CUT_B
        if u >= CUT_B:
            continue
        e = max(0.0, u - SMASH + 0.10 - far * 0.03)
        p = at + tilt @ q + v * e - Z * 1.5 * e * e
        rot = Quaternion(ax, w * e) @ tilt
        ob.location, ob.rotation_quaternion, ob.scale = p, rot, (0.615, 0.615, 0.26)
        sd.location, sd.rotation_quaternion, sd.scale = p + rot @ (Z * 0.17), rot, (0.38, 0.38, 0.10)
    core = L["core"]
    k = 1 - 0.80 * ss(GRAB + 0.5, TIP + 0.3, u)
    us = u < CUT_B or CUT_C <= u < HIT                       # (we are the block)
    core.hide_render = us or k <= 0.001
    core.location, core.rotation_quaternion = E.cell.location, E.cell.rotation_quaternion
    L["core_k"].default_value = k
    for ob in (E.cell, E.cell_head):
        ob.hide_render = us or k > 0.98
    if us:
        E.cell_glow.hide_render = True
    for ob, p, v, ax, w, sc in L["planks"]:                  # each breaks loose as his feet pass it
        early = int(ob.name.split("_")[-1].split(".")[0]) % 3 == 0             # some fly where it strikes, the rest as the dock goes
        if early:
            p, v = AT_DECK + Vector((sc.x - 0.33, (sc.y - 0.095) * 9, -0.40)), v * 0.75
        e = (u - DECK if early else u - PLANT - 0.03 - 0.25 * (p.x - 3.0)) * (1.0 if u < CUT_C else 0.7) if u < CUT_C else -1
        ob.hide_render = e < 0
        if e >= 0:
            ob.location = p + v * e - Z * 3.2 * e * e
            ob.rotation_quaternion = Quaternion(ax, w * e)
            ob.scale = sc
    for ob, p, ax, w, sc in L["rocks"]:
        ob.hide_render = not seen
        ob.location = p + Z * 0.25 * u
        ob.rotation_quaternion = Quaternion(ax, w * u + p.x)
        ob.scale = (sc, sc * 0.7, sc * 0.5)
    for ob in L["clouds"] + L["well"]:
        ob.hide_render = not seen


def halo(E, path, u):
    """The light in the air round the block."""
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    from PIL import Image
    if u < CUT_B or CUT_C <= u < HIT:
        return
    E.sc.render.resolution_percentage = 100
    p = world_to_camera_view(E.sc, E.cam, E.cell.location)
    if p.z <= 0.3 or not (-0.3 < p.x < 1.3 and -0.3 < p.y < 1.3):
        return
    a = np.asarray(Image.open(path).convert("RGB"), np.float32) / 255
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot(xx - p.x * w, yy - (1 - p.y) * h)
    R = max(0.012 * w, 0.62 * E.cam.data.lens / 36 * w / p.z)       # half the block's own width in the picture
    k = 1 - 0.65 * ss(GRAB + 0.5, TIP + 0.6, u)
    if u < CUT_C:                                            # behind him, its light doesn't shine through him
        eye = E.cam.matrix_world.translation
        ray = (E.cell.location - eye).normalized()
        k *= min(ss(0.45, 0.95, (q - eye - ray * (q - eye).dot(ray)).length) for q in (chest(u) + Z * h_ for h_ in (-0.9, -0.3, 0.3, 0.8)))
    g = 0.34 * np.exp(-(d / (R * 1.5)) ** 2)[..., None] * np.array([1.0, 0.80, 0.55], np.float32)
    g = g + 0.42 * np.exp(-d / (R * 1.9))[..., None] * np.array([1.0, 0.28, 0.62], np.float32)
    a = 1 - (1 - a) * (1 - np.clip(g * k, 0, 1))
    Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(path)


def install(F, E):
    """The chapter's renderer, playing this sequence instead of its own shots."""
    import sys
    me = sys.modules[__name__]
    if not hasattr(F, "_leap_apply"):
        F._leap_apply, F._leap_finish = F.apply, F.finish
    F.which = lambda t: ("S4", T0, T0 + END)
    F.card = lambda shot: me
    build(E)

    def apply(E_, t, shot=None):
        look = F._leap_apply(E_, t, "S4")
        effects(E_, t)
        bpy.context.view_layer.update()
        return look

    def finish(E_, path, mist, look, t):
        F._leap_finish(E_, path, mist, look, t)
        halo(E_, path, t - T0)
    F.apply, F.finish = apply, finish


def main():
    """The chapter renderer's own command line, so the render workflow can run it as a chapter (timeline: movie/leap)."""
    import argparse
    import json
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    ap = argparse.ArgumentParser()
    for x in ("timeline", "voice", "tex_dir", "assets", "out_dir"):
        ap.add_argument(x)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--res", type=int, default=1080)
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--times")
    a = ap.parse_args()
    import leap
    import movie_finale4 as F
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    with open(os.path.join(root, "movie", "finale4", "timeline.json")) as f:
        F.align(json.load(f))
    with open(a.timeline) as f:
        tl = json.load(f)
    n = int(round(tl["length"] * 24)) + 1
    if a.times:
        frames = [int(round(float(x) * 24)) + 1 for x in a.times.split(",")]
    else:
        k, m = (int(x) for x in a.shard.split("/"))
        frames = list(range(1, n + 1))[k::m]                 # dealt out in turn: every machine gets light and heavy ones
    if not frames:
        return
    a.voice = ""
    with open(os.path.join(root, "movie", "finale4", "timeline.json")) as f:
        E = F.open_scene(json.load(f), a)
    leap.install(F, E)
    E.sc.render.use_motion_blur = True
    off = int(round(T0 * 24))
    F.render_frames(E, a.out_dir, [f + off for f in frames])
    for f in frames:
        os.replace(os.path.join(a.out_dir, f"{f + off:04d}.png"), os.path.join(a.out_dir, f"{f:04d}.png"))


if __name__ == "__main__":
    main()
