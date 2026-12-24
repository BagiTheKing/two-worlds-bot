"""The leap (finale 4/5): the published Short's plot, on the film's set, with its own story clock v (seconds).

Null has been blown to pieces and the pieces fly everywhere. One of them holds the Noob's own face.
A  0.00 behind that block (always seen from outside: third person): over the obby among the other pieces, between the pillars,
        through a loose slab that kicks it up into the sky; the Noob and Steve small on the ledge ahead
B  4.00 the Noob watches it: "Steve, remember... I am a Roblox player."
C  8.45 Steve: "DON'T- We can find another way!"
D 11.10 behind the block again: over the top of its arc and down towards the void; far below him, the Noob breaks into a run
E 12.30 low at the Noob's heels: he plants, leaps, and the dock goes under him
F 14.30 behind the block: he comes flying up at it, both arms out
G 14.90 in profile: he has it, and holds it (no explosion)
H 16.60 Steve at the broken edge: "NOOB!"
I 18.10 the Noob falls away into the abyss with it
The block is thrown at nobody and hits nobody: it is falling into the void, and he goes out after it.

Shots D-G and I play the leap on its own clock u (see `clock`). `install(F)` puts the sequence in place of the chapter's own staging: every picture
is then F.render_frames at t = T0 + v."""
import math
import random

import bpy
from mathutils import Matrix, Quaternion, Vector

T0, END = 17.0, 20.95
VB, VC, VD, VE, VF, VG, VH, VI = 4.0, 8.45, 11.1, 12.3, 14.3, 14.9, 16.6, 18.1      # the cuts, on the story clock
CUTS = [T0 + x for x in (VB, VC, VD, VE, VF, VG, VH, VI)]
SHIFT, SHIFT_I = 9.75, 10.95                                 # story clock - leap clock
SAY = {"noob_remember": 4.75, "noob_player": 6.40, "steve_dont": 8.65, "steve_noob": 16.68}
OFF, CUT_C, HIT, GRAB, TIP, END_U = 3.3, 4.55, 5.15, 5.4, 6.95, 10.0                 # on the leap clock
HUB = Vector((-3.4, -27.3, 13.55))                          # the middle of his chest as he takes it


def shot(v):
    return "ABCDEFGHI"[sum(v >= x - 1e-6 for x in (VB, VC, VD, VE, VF, VG, VH, VI))]


def clock(v):
    return v - (SHIFT_I if v >= VI - 1e-6 else SHIFT)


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


SMASH = 2.6                                                  # (story clock) the block goes through the slab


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
RS = 1.78                                                    # he is off after it
RUN0, EDGE = 6.35, 3.30


def run_x(u):
    return RUN0 - (RUN0 - EDGE) * lin(RS, PLANT, u) ** 1.45


def gait(u):
    """The angle of his run, turned by the ground he covers: his feet never skate."""
    return math.pi * (RUN0 - run_x(u)) / 1.02


def chest(u):
    """The middle of his chest."""
    if u < RS:
        return Vector((RUN0, -27.3, 11.0 + UP - 0.06 * ss(RS - 0.25, RS, u)))
    crouch = ss(PLANT - 0.12, PLANT + 0.06, u) * (1 - ss(PLANT + 0.08, OFF + 0.05, u))
    if u < OFF:
        s = lin(PLANT, OFF, u)
        return Vector((run_x(u) - 0.42 * s * s, mix(-27.3, -26.9, ss(RS, PLANT, u)), 11.0 + UP + 0.13 * abs(math.sin(gait(u))) * (1 - ss(PLANT - 0.1, PLANT, u)) - 0.30 * crouch + 0.10 * s ** 3))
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
TURNS = [(RS - 0.1, lie((0, 0, 1), (-1, 0, 0))), (RS + 0.25, Q_RUN), (PLANT - 0.12, Q_RUN), (PLANT + 0.06, lie((-0.42, 0, 0.90), (-0.90, 0, -0.42))), (OFF + 0.12, lie((-0.16, 0.03, 0.98), (-0.98, 0, -0.16))),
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
    if u < RS + 0.25:                                        # from standing into the run
        k = ss(RS - 0.05, RS + 0.25, u)
        a = ss(RS - 0.28, RS, u)
        s = math.sin(gait(u))
        up_ = lambda b, c: mix(b, c, k)
        return {"hips_drop": 0.10 * a * (1 - k), "chest_lean": up_(5 + 13 * a, 12), "chest_twist": 7 * s * k, "head_nod": up_(-20, -10), "arm_sl": {"fwd": up_(8 - 30 * a, -34 * s), "out": 7}, "arm_sr": {"fwd": up_(8 + 22 * a, 34 * s), "out": 7},
                "leg_sl": {"fwd": up_(4 + 22 * a, 44 * s)}, "leg_sr": {"fwd": up_(-4 - 20 * a, -44 * s)}}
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
        ll = keys(u, [(HIT, 16), (HIT + 0.26, 58), (GRAB + 0.7, 26), (TIP, 8), (TIP + 0.6, 24), (END_U, 18)]) + (13 + 9 * ss(TIP, TIP + 0.8, u)) * sw * loose
        rl = keys(u, [(HIT, -26), (HIT + 0.30, 42), (GRAB + 0.7, 4), (TIP, -8), (TIP + 0.6, -16), (END_U, -20)]) - (13 + 9 * ss(TIP, TIP + 0.8, u)) * math.sin(u * 5.2 + 0.5) * loose
    return {"hips_drop": 0.0, "chest_lean": keys(u, [(P, 12), (PLANT + 0.05, 30), (OFF + 0.1, -10), (OFF + 0.6, -4), (HIT - 0.15, 2), (HIT + 0.2, 18), (GRAB + 0.5, 13), (TIP, 8), (END_U, 4)]),
            "head_nod": keys(u, [(P, -10), (PLANT + 0.05, -26), (OFF + 0.3, -28), (CUT_C, -34), (HIT - 0.1, -14), (GRAB, 12), (GRAB + 0.5, 18), (TIP + 0.4, 2), (END_U, -6)]) + 3 * fl * (u > TIP),
            "head_turn": SIDE * keys(u, [(HIT, 6), (GRAB + 0.3, 34), (TIP - 0.4, 34), (TIP, 22), (END_U, 0)]), "head_tilt": keys(u, [(HIT, 0), (GRAB + 0.3, 8), (TIP, 0)]),
            # both arms thrown back in the crouch, flung up with the leap, treading the air, then out for it; they give under the blow, and fold it in
            "arm_sl": arm([(P, -34 * s0, 5), (PLANT + 0.05, -58, 12), (OFF + 0.12, 142, 14), (OFF + 0.55, 84, 34), (OFF + 0.95, 132, 26), (HIT - 0.50, 138, 22), (HIT - 0.10, 96, 13), (HIT + 0.05, 88, 6), (HIT + 0.24, 50, -2), (GRAB + 0.3, 57, -8), (TIP, 57, -9), (END_U, 60, -9)]),
            "arm_sr": arm([(P, 34 * s0, 5), (PLANT + 0.05, -58, 12), (OFF + 0.12, 150, 14), (OFF + 0.50, 128, 28), (OFF + 0.90, 92, 36), (HIT - 0.48, 130, 24), (HIT - 0.10, 95, 13), (HIT + 0.05, 86, 6), (HIT + 0.26, 49, -2), (GRAB + 0.33, 56, -8), (TIP, 56, -9), (END_U, 58, -9)]),
            "leg_sl": {"fwd": ll, "out": 6}, "leg_sr": {"fwd": rl, "out": 6}}


def say(v, name, dur):
    a = SAY[name]
    return ss(a - 0.12, a + 0.1, v) * (1 - ss(a + dur, a + dur + 0.25, v))


def standing(v):
    """The Noob before he runs: he follows it across the sky, turns to Steve for his line, and back to it, made up."""
    br = math.sin(2 * math.pi * v / 2.9)
    to = ss(4.55, 4.95, v) * (1 - ss(8.0, 8.4, v))           # to Steve
    k = ss(7.0, 7.4, v)                                      # "...Roblox player": he stands taller
    beat = 5 * math.sin(math.pi * lin(6.45, 6.75, v)) + 6 * math.sin(math.pi * lin(7.0, 7.4, v))
    look = -22 if v < 4.0 else mix(-22, -4, to)
    return {"hips_drop": 0.04, "chest_lean": 4 + 1.5 * br - 5 * k, "chest_twist": -5 * to, "head_nod": look + beat, "head_turn": -25 * to + 4 * math.sin(v * 0.9) * (1 - to), "head_tilt": 5 * to,
            "arm_sl": {"fwd": 5 + 3 * br, "out": 9}, "arm_sr": {"fwd": 5 + 3 * br + 14 * to, "out": 9 + 8 * to}, "leg_sl": {"fwd": 8}, "leg_sr": {"fwd": -8}}


def face(v, u):
    will = {"both_to": 0.05, "both_ti": -0.85, "both_tm": -0.40, "both_ps": 1.0, "both_h": 1.6, "both_px": 0.0, "both_py": 0.0, "both_open": 1.0, "m_arch": 0.18, "m_o": 0.0, "m_w": 1.5}
    if v < VD:
        warm = {"both_to": 0.12, "both_ti": -0.10, "both_tm": 0.05, "both_ps": 1.0, "both_h": 1.7, "both_px": 0.0, "both_py": 0.0, "both_open": 1.0, "m_arch": -0.36, "m_o": 0.0, "m_w": 1.7}
        awe = {"both_to": 0.0, "both_ti": -0.22, "both_tm": -0.05, "both_ps": 1.05, "both_h": 1.85, "both_px": 0.0, "both_py": 0.12, "both_open": 1.0, "m_arch": 0.12, "m_o": 0.0, "m_w": 1.3}
        a, b = ss(4.5, 5.0, v), 0.55 * ss(8.0, 8.35, v)
        out = {q: mix(mix(awe[q], warm[q], a), will[q], b) for q in will}
        for tb in (4.42, 6.22, 7.98):                        # blinks, on the turns of the head
            if 0 <= v - tb < 0.125:
                out["both_open"] = 0.05
        return out
    if u >= HIT:                                             # his: jaw set
        will.update({"both_ti": -1.05, "both_h": 1.45, "m_arch": 0.30, "m_w": 1.6})
    return will


# ------------------------------------------------------------------ where the block is
def _arc(p, q, t0, t1, g, u):
    """Thrown from p at t0, at q at t1: nothing but gravity on the way."""
    T, d = t1 - t0, u - t0
    v = (Vector(q) - Vector(p) + Z * 0.5 * g * T * T) / T
    return Vector(p) + v * d - Z * 0.5 * g * d * d


FLY0, FLY1 = Vector((-44.0, -20.0, 13.2)), Vector((-19.5, -26.2, 14.4))


def flight(v):
    """The block, thrown clear by the blast that broke Null: over the obby, through the slab, up into the sky (story clock)."""
    if v < SMASH:
        return _arc(FLY0, FLY1, 0.0, SMASH, 3.0, v)
    d = v - SMASH
    return FLY1 + Vector((4.4, -0.7, 5.5)) * d - Z * 2.1 * d * d


def block(u):
    """The same block on the leap clock: over the top of its arc, and down past the ledge into the void."""
    if u < HIT:                                              # (the world slows round him as he leaves the ground)
        s = (HIT - u) * 0.55 if u > OFF else (HIT - OFF) * 0.55 + (OFF - u)
        return Vector((HUB.x - 1.30 - 3.0 * s, HUB.y - 0.25 * s, HUB.z - 0.12 + 11.0 * s - 2.5 * s * s))
    c, q = chest(u), turn(u)
    f, h = q @ Vector((0, -1, 0)), q @ Z
    d = u - HIT                                              # it drives in, his arms give, and he has it
    gap = 0.98 + 0.34 * math.exp(-d / 0.13) - 0.05 * math.sin(math.pi * lin(0.12, 0.6, d))
    p = c + f * gap + h * (-0.05 - 0.10 * math.exp(-d / 0.2) - 0.24 * math.sin(math.pi * lin(0.0, 0.75, d)) ** 1.0)
    return p + (HUB + X * -1.30 - Z * 0.12 - (HUB + (turn(HIT) @ Vector((0, -1, 0))) * 1.32 + (turn(HIT) @ Z) * -0.15)) * math.exp(-d / 0.10)


def spin(v):
    a = 2.9 * min(v, SMASH) + 6.0 * (1 - math.exp(-max(0, v - SMASH) / 0.8)) + 2.4 * max(0, v - SMASH)      # the slab sets it spinning
    if v >= VD:
        u = clock(v)
        a = 3.3 * min(u, HIT) + (0.0 if u < HIT else 3.3 * 0.2 * (1 - math.exp(-(u - HIT) / 0.2)))          # his hands stop it
    return Quaternion((0.3, 1, 0.45), a + 0.6)


# ------------------------------------------------------------------ the camera
def chase(v):
    """Where the lens is in shot A: on the block's own path, a little behind it and above; the slab stops the chase."""
    s = (v - 0.02) / SMASH
    d = max(0.0, v - SMASH)
    if d > 0:
        s = 1 + 0.36 * (1 - math.exp(-d / 0.36)) / SMASH
    p = FLY0.lerp(FLY1, s)
    p.z = _arc(FLY0, FLY1, 0.0, SMASH, 3.0, min(v, SMASH) - 0.10).z
    go = (FLY1 - FLY0).normalized()
    side = go.cross(Z).normalized()
    return p - go * mix(2.3, 3.5, ss(0, 1.3, v)) + Z * (mix(0.35, 1.0, ss(0.2, 1.6, v)) + 0.55 * ss(0.1, 1.3, d)) + side * (0.9 * math.sin(v * 1.5 + 0.4) + 0.5 * ss(0.2, 1.3, d))


def head_at(c):
    return c + Z * 0.42


def camera_at(v):
    k = shot(v)
    u = clock(v)
    if k == "A":
        b, loc = flight(v), chase(v)
        hit = math.exp(-max(0, v - SMASH) / 0.15) * (v >= SMASH)
        loc += shake(v, 0.035 + 0.14 * hit, 10 + 6 * hit)
        ledge = Vector((5.6, -26.6, 12.3))
        w = mix(0.10, 0.45, ss(SMASH, 3.7, v))
        look = loc + ((b - loc).normalized() * (1 - w) + (ledge - loc).normalized() * w) * 5
        return {"loc": loc, "look": look, "lens": mix(21, 29, ss(SMASH + 0.1, 3.9, v)), "roll": 9 * math.sin(v * 1.5 + 0.4) * (1 - ss(2.6, 3.6, v)) + 9 * hit * math.sin((v - SMASH) * 26), "fstop": 9.0, "focus": (b - loc).length}
    if k == "B":                                             # close on him, low, drifting in
        h = head_at(chest(u))
        s = ss(VB, VC, v)
        loc = h + Vector((mix(-2.55, -1.85, s), mix(-0.45, 0.62, s), mix(-0.42, -0.14, s))) + shake(v, 0.010, 1.6)
        return {"loc": loc, "look": h + Vector((0, mix(0.06, 0.16, s), mix(-0.02, -0.10, s))), "lens": 38, "roll": mix(-4, 2, s), "fstop": 2.6, "focus": (h - loc).length - 0.25}
    if k == "C":                                             # on Steve, over the Noob's arm; he throws himself into it and the lens gives
        s = ss(VC, VD, v)
        p = Vector((6.05, -25.75, 12.72))
        jolt = math.exp(-max(0, v - SAY["steve_dont"]) / 0.18) * (v >= SAY["steve_dont"])
        loc = p + Vector((mix(-2.15, -1.95, s), mix(-0.95, -0.65, s), -0.12)) + shake(v, 0.014 + 0.03 * jolt, 2.6)
        return {"loc": loc, "look": p + Vector((0, -0.30, -0.10)), "lens": 30, "roll": mix(3, -3, s), "fstop": 2.8, "focus": (p - loc).length - 0.2}
    c = chest(u)
    if k == "D":                                             # behind the block, over the top of its arc
        b = block(u)
        s = lin(VD, VE, v)
        loc = b + Vector((-3.0, mix(-1.45, -1.15, s), mix(0.75, 1.35, s))) + shake(v, 0.03, 8.0)
        look = loc + ((b - loc).normalized() * 0.5 + (c - loc).normalized() * 0.5) * 6
        return {"loc": loc, "look": look, "lens": mix(27, 31, s), "roll": mix(8, -3, s), "fstop": 9.0, "focus": (b - loc).length}
    if k == "E":                                             # low at his heels, off the edge with him, looking up after it
        o = ss(OFF - 0.05, CUT_C + 0.1, u)
        w = 1 - ss(PLANT - 0.35, OFF - 0.02, u)
        up_ = ss(OFF - 0.25, OFF + 0.45, u)
        lag = 0.45 * math.sin(math.pi * lin(OFF - 0.1, OFF + 0.8, u))
        low = 0.42 * math.sin(math.pi * lin(OFF - 0.05, OFF + 1.0, u)) + 0.25 * up_
        loc = c + Vector((mix(3.0, 3.3, o) + lag + 0.15 * w, mix(0.10, 1.9, o) - 1.0 * w, mix(-0.72, -0.45, o) + 0.35 * w - low))
        loc += shake(u, 0.045 * (1 - o) + 0.012, 11.0) + Z * 0.05 * math.sin(2 * gait(u)) * (1 - o)
        look = c + Vector((mix(-1.6, -2.4, o), mix(0.0, -0.25, o) - 0.2 * w, mix(0.55, 0.45, o) + 1.35 * up_))
        return {"loc": loc, "look": look, "lens": mix(18, 19, o), "roll": 3.0 * math.sin(gait(u)) * (1 - o) - 7 * o, "fstop": 5.6, "focus": (c - loc).length}
    if k == "F":                                             # behind the block: he comes up at it
        s = lin(CUT_C, HIT, u)
        b = block(u)
        go = (c - b).normalized()
        sd = go.cross(Z).normalized()
        loc = b - go * mix(2.4, 1.9, s) + Z * mix(0.75, 0.55, s) + sd * mix(1.0, 1.15, s) + shake(u, 0.03 * s, 15.0)
        look = loc + ((b - loc).normalized() * 0.42 + (head_at(c) - loc).normalized() * 0.58) * 4
        return {"loc": loc, "look": look, "lens": 24, "roll": mix(-12, 5, ss(0, 1, s)), "fstop": 8.0, "focus": (b - loc).length + 0.6}
    if k == "H":                                             # under the broken edge, looking up at Steve; and we drop away from him
        s = lin(VH, VI, v)
        p = STEVE_H + Vector((-0.45, 0, 1.45))
        loc = p + Vector((mix(-1.75, -2.5, s ** 2), mix(-0.75, -0.95, s), mix(-0.75, -1.75, s ** 2.2))) + shake(v, 0.018, 3.0)
        return {"loc": loc, "look": p + Vector((0, -0.05, 0.05)), "lens": 25, "roll": mix(-7, 4, s), "fstop": 4.0, "focus": (p - loc).length}
    d = u - HIT                                              # square to him as he takes it, and closer; over the shoulder; down
    o = ss(TIP - 0.35, TIP + 1.0, u) if k == "G" else 1.0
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
    if k == "G":
        up = (up + X * 0.10 * math.exp(-d / 0.5) * math.cos(d * 9)).normalized()
    return {"loc": loc, "look": at, "lens": mix(keys(u, [(HIT, 26), (GRAB, 32), (TIP, 32)]), 22, o), "fstop": 4.0, "focus": (c - loc).length, "up": up}


STEVE_H = Vector((4.42, -26.35, 11.0))                       # Steve at the brink
SLAB_GO = (flight(SMASH) - flight(SMASH - 0.1)).normalized()     # the way it flies
_x = SLAB_GO.cross(Z).normalized()
_n = (Quaternion(_x, math.radians(38)) @ _x.cross(SLAB_GO)).normalized()                # its top, tipped 13 degrees up into our way
if _n.dot(SLAB_GO) > 0:
    _n = (Quaternion(_x, math.radians(-38)) @ _x.cross(SLAB_GO)).normalized()
SLAB_Q = Matrix((_x, _n.cross(_x), _n)).transposed().to_quaternion()
PIERCE = Vector((0.1, 0.1, 0))                               # it goes through near the far end: a loose chunk, coming up at us
SLAB = flight(SMASH) + SLAB_GO * 0.45 - SLAB_Q @ PIERCE


# ------------------------------------------------------------------ the actors, as the chapter's staging wants them
def steve(st, v):
    s, sp = st["steve"], st["steve"]["pose"]
    fear = {"both_ps": 1.35, "both_to": -0.25, "both_ti": 0.25, "both_tm": 0.12, "both_px": 0.0, "both_h": 1.6, "both_open": 1.0, "bb_raise": 1.6, "bb_tilt": -1.0, "bb_arch": 0.5, "m_o": 1.0, "m_w": 1.5, "m_arch": 0.45}
    if v < VE:                                               # (his lines and the lips take over from a closed, frightened mouth)
        fear.update({"m_o": 0.0, "m_arch": 0.35, "both_h": 1.5, "bb_raise": 1.2 if v < VC else 1.5})
    if shot(v) == "H":
        fear.update({"m_o": 0.15})
    s["face"].update(fear)
    s["lean"], s["roll"] = 0.0, 0.0
    sp.clear()
    br = math.sin(v * 2.3)
    u = clock(v)
    if v < VB:                                               # the sky is full of Null: he shrinks from it, an arm coming up
        k = 0.5 + 0.5 * math.sin(v * 1.9)
        s["loc"], s["yaw"] = Vector((6.15, -25.72, 11.0)), -92
        sp.update({"root_yaw": 0, "hips_drop": 0.08, "chest_lean": -8 + 2 * br, "head_nod": -14, "head_turn": 5 * math.sin(v * 1.1), "arm_sr": {"fwd": 40 + 30 * k, "out": 18, "elbow": 60}, "arm_sl": {"fwd": 16, "out": 16, "elbow": 26}, "leg_sr": {"fwd": -14}})
        return
    if v < VC:                                               # behind the Noob's shoulder, he turns to him
        s["loc"], s["yaw"] = Vector((6.15, -25.60, 11.0)), -82
        sp.update({"root_yaw": 0, "hips_drop": 0.06, "chest_lean": 2 * br, "head_nod": 0, "head_turn": -34 * ss(4.7, 5.2, v), "arm_sr": {"fwd": 10, "out": 12, "elbow": 20}, "arm_sl": {"fwd": 10, "out": 12, "elbow": 20}})
        return
    if shot(v) == "H":                                       # on the brink, one arm thrown out after him
        a, y = ss(VH - 0.1, VH + 0.22, v), math.sin(v * 9) * 0.5 + math.sin(v * 13.7) * 0.5
        s["loc"], s["yaw"] = STEVE_H.copy(), -90
        sp.update({"root_yaw": 0, "hips_drop": 0.24, "chest_lean": 30 + 8 * a + 1.5 * y, "head_nod": -8 - 5 * a, "head_turn": -4, "arm_sl": {"fwd": 70 + 52 * a + 3 * y, "out": 12, "elbow": 10}, "arm_sr": {"fwd": -28 * a, "out": 34, "elbow": 34},
                   "leg_sl": {"fwd": 42, "knee": 40}, "leg_sr": {"fwd": -26, "knee": 20}})
        return
    if v < VD:                                               # "DON'T-": round to him, a hand out for his arm, pleading
        a = ss(SAY["steve_dont"] - 0.15, SAY["steve_dont"] + 0.15, v)
        b = ss(9.35, 9.7, v)
        w = math.sin(v * 6.5) * b * (1 - ss(10.8, 11.0, v))
        s["loc"], s["yaw"] = Vector((6.10 - 0.05 * a, -25.55 - 0.12 * a, 11.0)), -76 + 8 * a
        sp.update({"root_yaw": 0, "hips_drop": 0.08, "chest_lean": 3 + 9 * a + 3 * w, "chest_twist": 4 * w, "head_nod": -2 + 5 * w, "head_turn": -12, "head_tilt": 5 * b,
                   "arm_sr": {"fwd": mix(20, 52, a) + 4 * w, "out": mix(14, 44, a), "elbow": 18}, "arm_sl": {"fwd": mix(14, 66, b) - 9 * w, "out": 26, "elbow": 58}, "leg_sr": {"fwd": 20 * a}, "leg_sl": {"fwd": -12 * a}})
        return
    k = ss(PLANT - 0.40, PLANT + 0.15, u)                    # after him, one step too late, his hand closing on nothing
    w = ss(OFF + 0.45, CUT_C - 0.05, u)                      # the edge goes: he staggers back from it
    r = lin(RS + 0.12, PLANT, u) ** 1.3
    st_ = math.sin(math.pi * (1.55 * r) / 0.62) * (1 - ss(PLANT - 0.12, PLANT, u)) * (r > 0)
    s["loc"] = Vector((mix(6.10, 4.62, r) + 0.75 * w, mix(-25.62, -25.6, r), 11.0 + 0.05 * abs(st_)))        # (clear of the fence behind him)
    s["yaw"] = mix(-70, -84, ss(RS, RS + 0.5, u))
    sp.update({"root_yaw": 0, "hips_drop": 0.10, "chest_lean": 8 + 14 * k - 26 * w, "head_nod": -4 - 6 * w, "head_turn": -8 * (1 - k),
               "arm_sr": {"fwd": mix(48 - 30 * st_ * 0.5, 88, k), "out": mix(36, 12, k) + 24 * w, "elbow": 10}, "arm_sl": {"fwd": mix(20 + 30 * st_, 60, k), "out": 18 + 20 * w, "elbow": 30},
               "leg_sl": {"fwd": 36 * st_ + 26 * k - 40 * w}, "leg_sr": {"fwd": -36 * st_ - 20 * k + 36 * w}})


def inside(v, b):
    """The head in the cell: it turns more slowly than its cage, and we see his face."""
    k, u = shot(v), clock(v)
    if k in "BCH":
        return None
    to = (camera_at(v)["loc"] - b).normalized()
    q = lie((0.22 * math.sin(v * 2.3), 0.20 * math.sin(v * 1.7 + 1), 1), to) @ Quaternion((0, 0, 1), 0.55 * math.sin(v * 1.9 + 0.5)) @ Quaternion((1, 0, 0), 0.22 * math.sin(v * 2.6))
    if k in "GI":
        q = q.slerp(turn(u), 0.55 * ss(HIT, GRAB + 0.5, u))
    return q


def stage(st, t, h):
    v = t - T0
    u, k = clock(v), shot(v)
    c, q = chest(u), turn(u)
    n = st["noob"]
    n["quat"], n["yaw"] = q, 0.0
    n["loc"] = c - q @ Vector((0, 0, UP))
    n["pose"] = pose(u)
    if v < VD:
        n["pose"] = standing(v)
    elif u < RS - 0.28:
        n["pose"].update(standing(v))
    n["face"].update(face(v, u))
    steve(st, v)
    p = st["patch"]
    p["loc"] = Vector((6.9, -24.2, 13.5)) + Z * 0.06 * math.sin(v * 5)
    p["yaw"], p["hide"], p["by_face"] = -100, k in "GI", 0
    if k in "EF":
        p["loc"] = Vector((4.6, -24.4, 13.4)) + Z * 0.06 * math.sin(v * 5)
    if k == "H":
        p["loc"] = Vector((5.3, -27.75, 13.25)) + Z * 0.05 * math.sin(v * 9)
        p["yaw"] = -100
    p["eye"].update({"open": 1.0, "wide": 1.0})
    cu = st["cube"]
    b = flight(v) if k == "A" else Vector((0, 0, -400)) if k in "BCH" else block(u)
    held = ss(HIT + 0.10, HIT + 0.62, u) * (k in "GI")
    cu.update({"loc": b, "quat": spin(v), "held": held, "front": 0.50, "up": 0.98, "static": 0.0, "shut": held, "glow": 1.0, "head_quat": inside(v, b)})
    fx = st["fx"]
    fx.update({"fog": 0.006, "motes": False, "debris": 0.0, "key": 0.35, "shutter": 0.5 if k != "A" else 0.4})
    cam = camera_at(v)["loc"]
    hd = head_at(c)
    if k == "A":
        g = Vector((6.2, -26.6, 12.2))
        L = [{"loc": b + (cam - b).normalized() * 1.3 + Z * 0.8, "to": b, "energy": 22, "color": "#FFE3B8", "size": 0.9},
             {"loc": g + Vector((-5, -4, 4)), "to": g, "energy": 520, "color": "#FFD9B8", "size": 2.0},
             {"loc": g + Vector((3.4, 2.4, 3.6)), "to": g, "energy": 260, "color": "#8FA8FF", "size": 1.4}]
    elif k == "B":                                           # the light of the pieces going over, warm and moving, and the night behind him
        f = 1 + 0.22 * math.sin(v * 5.1) + 0.14 * math.sin(v * 8.7 + 1)
        L = [{"loc": hd + Vector((-2.2, -1.5, 1.5)), "to": hd, "energy": 62 * f, "color": "#FFD2A6", "size": 1.3},
             {"loc": hd + Vector((1.7, 1.3, 1.2)), "to": hd, "energy": 150, "color": "#8C7CFF", "size": 1.1},
             {"loc": hd + Vector((0.6, -2.4, 0.2)), "to": hd - Z * 0.3, "energy": 46 * f, "color": "#FF5FD0", "size": 1.0}]
    elif k == "C":
        g = Vector((6.05, -25.75, 12.6))
        L = [{"loc": g + Vector((-2.3, 0.7, 1.4)), "to": g, "energy": 58, "color": "#FFE0C4", "size": 1.3},
             {"loc": g + Vector((1.6, 1.0, 1.5)), "to": g, "energy": 130, "color": "#7C9CFF", "size": 1.1},
             {"loc": Vector((4.6, -28.6, 13.6)), "to": hd, "energy": 60, "color": "#FFD2A6", "size": 1.2}]
    elif k == "H":
        g = STEVE_H + Vector((-0.4, 0, 1.4))
        L = [{"loc": g + Vector((-2.2, 1.3, 0.9)), "to": g, "energy": 62, "color": "#FFDDBE", "size": 1.3},
             {"loc": g + Vector((1.7, -1.3, 1.6)), "to": g, "energy": 190, "color": "#7C9CFF", "size": 1.1},
             {"loc": g + Vector((-1.0, -1.6, -1.8)), "to": g, "energy": 40, "color": "#C05CFF", "size": 1.4}]
    elif k == "D":
        L = [{"loc": b + (cam - b).normalized() * 1.3 + Z * 0.8, "to": b, "energy": 22, "color": "#FFE3B8", "size": 0.9},
             {"loc": c + Vector((-4, -3, 4)), "to": c, "energy": 420, "color": "#FFD9B8", "size": 1.8},
             {"loc": c + Vector((2.6, 1.6, 3.0)), "to": c, "energy": 240, "color": "#8FA8FF", "size": 1.4}]
    elif k == "F":
        L = [{"loc": b + (c - b).normalized() * 0.4 + Z * 0.3, "to": hd, "energy": 40, "color": "#FFE3B8", "size": 0.9},
             {"loc": c + Vector((2.6, 1.0, 1.4)), "to": c, "energy": 170, "color": "#8FA8FF", "size": 1.4},
             {"loc": c + Vector((1.2, -2.4, 0.8)), "to": c, "energy": 110, "color": "#FF5FE0", "size": 1.0},
             {"loc": b + (cam - b).normalized() * 1.2 + Z * 0.6, "to": b, "energy": 14, "color": "#FFE3B8", "size": 0.9}]
    else:
        near = math.exp(-max(0, (b - c).length - 1.0) / 2.2)
        L = [{"loc": b + (c - b).normalized() * 0.55, "to": c + Z * 0.2, "energy": mix(42, 20, held) * near, "color": "#FFD9A0", "size": 0.8},   # its light on him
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
            L["slab"].append((ob, sd, q, SLAB_GO * (6 * near + 1) + out * (8 * near + 2.0), unit(), r.uniform(3, 11), w.length))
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
    bpy.context.view_layer.update()
    pieces(E)


def _null_mat():
    """Null's own stuff: near-black, checkered, its edges and cracks burning magenta."""
    m = bpy.data.materials.new("leap_null")
    m.use_nodes = True
    nt = m.node_tree
    N, K = nt.nodes.new, nt.links.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.35
    tc, sx, ck = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value, ck.inputs["Color1"].default_value, ck.inputs["Color2"].default_value = 4.0, (0.006, 0.004, 0.012, 1), (0.055, 0.022, 0.09, 1)
    K(tc.outputs["Object"], ck.inputs["Vector"])
    K(ck.outputs[0], b.inputs["Base Color"])
    K(tc.outputs["Object"], sx.inputs[0])

    def op(kind, a, c):
        n = N("ShaderNodeMath")
        n.operation = kind
        K(a, n.inputs[0])
        if isinstance(c, float):
            n.inputs[1].default_value = c
        elif c is not None:
            K(c, n.inputs[1])
        return n.outputs[0]
    e = [op("GREATER_THAN", op("ABSOLUTE", sx.outputs[i], None), 0.460) for i in range(3)]
    edge = op("GREATER_THAN", op("ADD", op("ADD", e[0], e[1]), e[2]), 1.5)
    vo = N("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 1.7
    K(tc.outputs["Object"], vo.inputs["Vector"])
    crack = op("LESS_THAN", vo.outputs[0], 0.015)
    b.inputs["Emission Color"].default_value = (1.0, 0.03, 0.50, 1)
    K(op("MULTIPLY", op("MAXIMUM", edge, crack), 1.15), b.inputs["Emission Strength"])
    return m


STEP = 1 / 48
A_FROM = -0.7                                                # the pieces are already on their way as the film cuts in


def pieces(E):
    """What is left of Null. In shot A every piece is really thrown: it falls, bounces off the tiles and the pillars, and tumbles on."""
    import numpy as np
    r = random.Random(21)
    m = bpy.data.materials.get("leap_null") or _null_mat()
    me = _cube("leap_piece")
    me.materials.append(m)
    wire = E.cell.data.copy()                                # and a few of his cells, empty
    wm = E.cell.data.materials[0].copy()
    for n in wm.node_tree.nodes:
        if n.type == "EMISSION":
            n.inputs["Color"].default_value, n.inputs["Strength"].default_value = (0.86, 0.62, 1.0, 1), 0.9
    wire.materials.clear()
    wire.materials.append(wm)
    solid, floor = [], []
    for o, _ in E.leap_set:
        if o.type != "MESH" or o.hide_render:
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo, hi = [min(q[i] for q in bb) for i in range(3)], [max(q[i] for q in bb) for i in range(3)]
        if hi[2] < 11.2:
            floor.append((lo, hi))
        elif lo[2] < 21:
            solid.append((lo, hi))
    S, Fl = np.array(solid), np.array(floor)
    n = int((VB - A_FROM) / STEP) + 4
    path = [flight(max(0.0, A_FROM + i * STEP)) if A_FROM + i * STEP >= 0 else FLY0 + (FLY0 - flight(0.05)) / 0.05 * -(A_FROM + i * STEP) * 1.0 for i in range(n)]
    lens = [chase(max(0.0, A_FROM + i * STEP)) for i in range(n)]
    v0 = (flight(0.05) - FLY0) / 0.05
    E.leap["piece_a"] = []
    tries = 0
    while len(E.leap["piece_a"]) < 120 and tries < 1500:
        tries += 1
        big = r.random()
        size = 0.10 + 0.75 * big ** 3.2
        cell = len(E.leap["piece_a"]) % 11 == 5
        if cell:
            size = r.uniform(0.5, 0.85)
        ahead, a, d = r.uniform(-7, 17), r.uniform(0, 6.283), 1.3 + 8.0 * r.random() ** 0.8
        p = path[0] + v0.normalized() * ahead + Vector((0.24 * math.cos(a) * d, math.cos(a) * d, 0.62 * math.sin(a) * d + 0.6))
        p.z = max(p.z, 11.4 + size)
        w = v0 * r.uniform(0.72, 1.22) + Vector((r.gauss(0, .6), r.gauss(0, 1.1), r.gauss(0.4, 1.8)))
        P, ok, spin_, S0 = [], True, r.uniform(2, 7), size / 2
        turn_, T_ = [], 0.0
        for i in range(n):
            w.z -= 5.0 * STEP
            p = p + w * STEP
            q = np.array(p)
            hits = S[((S[:, 0] - S0 < q) & (S[:, 1] + S0 > q)).all(axis=1)]
            for lo, hi in hits:                              # off the side it came in by
                gap = [min(q[k] - lo[k] + S0, hi[k] + S0 - q[k]) for k in range(3)]
                k = int(np.argmin(gap))
                sgn = 1 if q[k] > (lo[k] + hi[k]) / 2 else -1
                p[k] = (hi[k] + S0) if sgn > 0 else (lo[k] - S0)
                if w[k] * sgn < 0:
                    w[k] *= -0.45
                    spin_ = r.uniform(5, 12)
            under = ((Fl[:, 0, 0] < p.x) & (Fl[:, 1, 0] > p.x) & (Fl[:, 0, 1] < p.y) & (Fl[:, 1, 1] > p.y)).any()
            if under and 9.6 < p.z < 11.0 + S0 * 1.15:
                p.z = 11.0 + S0 * 1.15
                if w.z < 0:
                    w = Vector((w.x * 0.78, w.y * 0.78, -w.z * 0.42))
                    spin_ *= 0.8
            T_ += spin_ * STEP * min(1.0, w.length / 3)
            P.append(p.copy())
            turn_.append(T_)
            vv = A_FROM + i * STEP
            if vv >= 0:                                      # never through the block, nor across the lens's view of it
                if (p - path[i]).length < 1.25 + size:
                    ok = False
                    break
                ray = path[i] - lens[i]
                at = min(1.0, max(0.0, (p - lens[i]).dot(ray) / ray.length_squared))
                if (p - lens[i] - ray * at).length < 0.55 + size * 0.7 + 0.5 * at or (p - lens[i]).length < 1.0 + size:
                    ok = False
                    break
        if not ok:
            continue
        ob = _ob(E, f"leap_piece_a_{len(E.leap['piece_a'])}", wire if cell else me, None)
        ob.visible_shadow = not cell
        k = size / max(E.cell.dimensions) if cell else size
        ob.scale = (k,) * 3 if cell or r.random() < 0.6 else (k, k * r.uniform(.45, 1), k * r.uniform(.3, .8))
        E.leap["all"].append(ob)
        E.leap["piece_a"].append((ob, P, turn_, Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()))
    print("LEAP pieces", len(E.leap["piece_a"]), "of", tries, "solid", len(solid), "tiles", len(floor), flush=True)
    E.leap["piece_r"] = []
    for i in range(150):                                     # and still coming down, all through the rest of it
        size = 0.10 + 0.8 * r.random() ** 2.6
        cell = i % 17 == 3
        ob = _ob(E, f"leap_piece_r_{i}", wire if cell else me, None)
        ob.visible_shadow = not cell
        k = r.uniform(.5, .8) / max(E.cell.dimensions) if cell else size
        ob.scale = (k,) * 3 if cell or r.random() < 0.6 else (k, k * r.uniform(.45, 1), k * r.uniform(.3, .8))
        E.leap["all"].append(ob)
        E.leap["piece_r"].append((ob, r.uniform(-34, 24), r.uniform(-56, -4), r.random(), r.uniform(0.8, 1.25), Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(2, 6), size))


def pieces_at(E, v):
    k = shot(v)
    i = (v - A_FROM) / STEP
    for ob, P, tn, ax in E.leap["piece_a"]:
        ob.hide_render = k != "A"
        if k == "A":
            j = min(len(P) - 2, int(i))
            f = min(1.0, i - j)
            ob.location = P[j].lerp(P[j + 1], f)
            ob.rotation_quaternion = Quaternion(ax, mix(tn[j], tn[j + 1], f))
    cam = camera_at(v)
    eye, u = cam["loc"], clock(v)
    keep = [chest(u)] + ([block(u)] if k in "DEFGI" else []) + ([STEVE_H + Z * 1.2] if k == "H" else [Vector((5.4, -25.6, 12.2))] if k in "BCDEF" else [])
    clk = v if v < VE else VE + (min(v, SHIFT + OFF) - VE) + 0.55 * max(0.0, v - SHIFT - OFF)      # (they slow with the world)
    for ob, x, y, ph, sp, ax, w, size in E.leap["piece_r"]:
        ob.hide_render = True
        if k == "A" and x < -9:                              # (round the block they are the thrown ones)
            continue
        if k == "I":                                         # down the well with him, a little faster or slower than he falls
            if size > 0.62 or w > 4.4:                       # (a few: the dark down there is his)
                continue
            c = chest(u)
            a, d = ph * 6.283, 2.6 + 6.0 * ((x * 7.7) % 1.0)
            rel = ((x * 3.1) % 1.0) * 22 - 15 + (sp - 1.0) * 9 * (u - TIP)
            p = Vector((-2.4 + math.cos(a) * d, -28 + math.sin(a) * d, c.z + rel))
        else:
            s = (clk / 2.6 + ph) % 1.0
            p = Vector((x + 7.0 * s, y - 1.0 * s, 34 - 20 * s * sp - 16 * s * s * sp))
            if k in "BC" and p.x > 3 and size > 0.45:        # (nothing big behind a face)
                continue
            if p.x > 3.6 and p.z < 11 + size * 0.4:          # (into the grass: gone)
                continue
        d = p - eye
        if d.length < 3.2 + 2 * size:
            continue
        bad = False
        for q in keep:
            ray = q - eye
            at = min(1.0, max(0.0, d.dot(ray) / ray.length_squared))
            if (d - ray * at).length < (0.9 + size) * (0.35 + 0.65 * at) + 0.25 or (p - q).length < 1.7 + size:
                bad = True
                break
        if bad:
            continue
        ob.hide_render = False
        ob.location = p
        ob.rotation_quaternion = Quaternion(ax, w * clk + ph * 6)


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
    gone = u >= PLANT                                        # (it gives under both his feet)
    crack = lin(PLANT, PLANT + 0.08, u)
    bpy.data.objects["old_bridge_stub"].hide_render = gone
    for ob, home, late, v, ax, w in E.leap["dock"]:
        ob.hide_render = not gone or u > HIT + 1.65
        e = max(0.0, u - PLANT - 0.10 - late)
        e = e if u < CUT_C else (CUT_C - PLANT - 0.10 - late) + 0.8 * (u - CUT_C)
        near = math.exp(-((home - Vector((3.3, -26.9, 11))).length / 0.9) ** 2) * crack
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
    v, L = t - T0, E.leap
    k_, u = shot(v), clock(v)
    where = flight if k_ == "A" else block
    now = v if k_ == "A" else u
    alone = k_ in "ADEF"                                     # it flies by itself, and we see it
    dock(E, u)
    pieces_at(E, v)
    eye = E.cam.matrix_world.translation
    for ob, ph, d, life, w in L["trail"]:                    # shed by the block as it flies
        on = False
        if alone and ph < 0.34:                              # (a few: it flies, it doesn't burn; none at the catch: it read as an explosion)
            k = (now / life + ph * 7.13) % 1.0
            born = now - k * life
            if born > (0 if k_ == "A" else 1.0):
                p = where(born) + d * (0.25 + 0.45 * k)
                on = True
                _streak(ob, p, (where(born) - where(born - 0.04)) + d * 0.1, w * (1 - k) * 0.30, 9)
                o = p - eye                                  # never across it, never a blur on the lens
                ray = where(now) - eye
                al = o.dot(ray) / ray.length_squared
                if o.length < 2.2 or (al < 1.05 and (o - ray * al).length < 0.72 * max(al, 0.3)):
                    ob.hide_render = True
        if not on:
            ob.hide_render = True
    eye = E.cam.matrix_world.translation
    for ob, ph, dv, life, w in L["wake"]:                    # shed all the way down, hanging in the air above him
        k = (u / life + ph) % 1.0
        born = u - k * life
        ob.hide_render = not (TIP - 0.3 < born and k_ == "I")
        if not ob.hide_render:
            _streak(ob, block(born) + dv * (0.75 + 0.7 * k), Z + dv * 0.15, w * (1 - k) ** 0.5, 4)
    for ob, *_ in L["wake"]:
        if not ob.hide_render and (ob.location - eye).length < (max(2.2, (chest(u) - eye).length - 0.2) if u < TIP + 0.8 else 2.2):
            ob.hide_render = True                            # (never a blurred blob on the lens, or across his face)
    # lightning crawling over the block, thrown into a new shape every other frame
    b = where(now)
    near = alone
    r = random.Random(int(v * 12 + 1e-6) * 13 + 5)
    for i, ob in enumerate(L["arcs"]):
        ob.hide_render = True                                 # (no lightning: scribbles over his face)
        if ob.hide_render:
            continue
        a = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        c = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        R = r.uniform(0.60, 0.72)
        ob.location = b
        for j, pt in enumerate(ob.data.splines[0].points):
            s = j / 9
            q = (a * (1 - s) + c * s).normalized() * mix(0.55, R, s)
            q += Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * 0.13
            pt.co = (*q, 1)
    at, tilt = SLAB, SLAB_Q
    for ob, sd, q, vl, ax, w, far in L["slab"]:                    # a loose piece of the other world, in the block's way
        ob.hide_render = sd.hide_render = k_ != "A"
        if k_ != "A":
            continue
        e = max(0.0, v - SMASH + 0.03 - far * 0.02)
        p = at + tilt @ q + vl * e - Z * 3.2 * e * e
        rot = Quaternion(ax, w * e) @ tilt
        ob.location, ob.rotation_quaternion, ob.scale = p, rot, (0.615, 0.615, 0.26)
        sd.location, sd.rotation_quaternion, sd.scale = p + rot @ (Z * 0.17), rot, (0.38, 0.38, 0.10)
    core = L["core"]
    k = 0.08 + 0.02 * math.sin(v * 9)                        # a glow round it: we see who is inside
    if k_ == "E":                                            # (far off: it has to be the one light in that sky)
        k = 0.32
    if k_ in "GI":
        k *= 1 - 0.85 * ss(GRAB, GRAB + 1.2, u)
    if k_ in "BCH":                                          # (out of our sight)
        k = 0.0
    core.hide_render = k <= 0.001
    core.location, core.rotation_quaternion = E.cell.location, E.cell.rotation_quaternion
    L["core_k"].default_value = k
    if k_ in "BCH":
        E.cell.hide_render = E.cell_head.hide_render = E.cell_glow.hide_render = True
    for ob, p, vl, ax, w, sc in L["planks"]:                 # each breaks loose as his feet pass it
        e = (u - PLANT - 0.03 - 0.25 * (p.x - 3.0)) if k_ in "DE" else (u - PLANT - 0.1) * 0.7 if k_ == "F" else -1
        ob.hide_render = e < 0
        if e >= 0:
            ob.location = p + vl * e - Z * 3.2 * e * e
            ob.rotation_quaternion = Quaternion(ax, w * e)
            ob.scale = sc
    for ob, p, ax, w, sc in L["rocks"]:
        ob.hide_render = True                                # (nothing hangs in the air any more: Null's pieces fall)
        ob.location = p + Z * 0.25 * u
        ob.rotation_quaternion = Quaternion(ax, w * u + p.x)
        ob.scale = (sc, sc * 0.7, sc * 0.5)
    for ob in L["clouds"] + L["well"]:
        ob.hide_render = k_ in "ABC" or (ob.type == "MESH" and (ob.location - eye).length < 2.2 * max(ob.scale) and k_ in "DF")


def halo(E, path, v):
    """The light in the air round the block."""
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    from PIL import Image
    u = clock(v)
    if shot(v) in "BCH":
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
    k = (1.0 if shot(v) == "E" else 0.45) if v < VG else 0.60 - 0.35 * ss(GRAB + 0.2, TIP + 0.4, u)
    if shot(v) == "E":                                       # behind him, its light doesn't shine through him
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
    for q in F.T:                                            # the chapter's own clock stands still: nothing of it plays here
        if q not in ("s1", "length", "end"):
            F.T[q] = 1e5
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


def lips(E, tl, voice):
    """The lines' mouths, on the chapter's frame numbers."""
    import os
    if os.path.exists(voice):
        from ep09_new import _lipsync
        o = int(round(T0 * 24))
        E.mouth = {w: {f + o: m for f, m in fr.items()} for w, fr in _lipsync(tl, voice).items()}
        print("LEAP lips", {w: len(fr) for w, fr in E.mouth.items()}, flush=True)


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
    voice, a.voice = a.voice, ""
    with open(os.path.join(root, "movie", "finale4", "timeline.json")) as f:
        E = F.open_scene(json.load(f), a)
    leap.install(F, E)
    leap.lips(E, tl, voice)
    E.sc.render.use_motion_blur = True
    off = int(round(T0 * 24))
    F.render_frames(E, a.out_dir, [f + off for f in frames])
    for f in frames:
        os.replace(os.path.join(a.out_dir, f"{f + off:04d}.png"), os.path.join(a.out_dir, f"{f:04d}.png"))


if __name__ == "__main__":
    main()
