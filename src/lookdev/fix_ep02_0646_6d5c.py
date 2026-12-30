"""Episode 2, 64.63-67.56 s (the shots 'run' and 'jump'): they run for their lives, and leap.

Steve drops, drives off, passes in front of the Noob and leads; the Noob jerks round and stumbles into his stiff-legged run a
metre behind. Long steps with both feet off the grass between them, the opposite arm and leg together, the hips heavy on every
contact. The camera is low and close, races beside them and swings round to the portal; then, behind them, it rushes after the
leap. One short burst of sparks once both are gone.

Only while `on` is true, from cut to cut. The film's own path (run_path, _run_jump) stays as it is: the recorded gait and the
later shots use it. Everything is a pure function of the time; the times below are the chapter's seconds (`clock`).

For the sound: STEPS holds every real contact, (time, who): one soft step each, the Noob's softer than Steve's.
"""
import math
import random

from mathutils import Matrix, Vector

import fix_ep02_0215_64ef as FIX
import fix_ep02_0368_108f as DASH
import fix_ep02_0385_c917 as SWING
from ep10_entrance import lerp, ss

R = None                                    # the movie_ep02 module (it sets this when it has loaded)

T0 = 64.613                                 # the beat 'run', which the times below are written against
kf, _sp = FIX.kf, DASH._sp
S_OFF, N_OFF = 66.863, 66.983               # the take-offs (the film's)
AIR = 0.55                                  # how long the leap is (the film's)
GONE = 0.55                                 # this far behind the swirl nothing of them is left in front of it

S_HITS = [(64.90, "sl"), (65.17, "sr"), (65.43, "sl"), (65.69, "sr"), (65.95, "sl"), (66.21, "sr"), (66.47, "sl"), (66.73, "sr")]
N_HITS = [(65.04, "sl"), (65.30, "sr"), (65.56, "sl"), (65.82, "sr"), (66.08, "sl"), (66.34, "sr"), (66.60, "sl"), (66.85, "sr")]
STEPS = sorted([(c, "steve") for c, _ in S_HITS] + [(c, "noob") for c, _ in N_HITS])


def clock(t):
    return t - R.b("run") + T0


def on(E, t):
    return R.b("run") <= t < R.b("dive_after") - 0.15 and not getattr(E, "film", False) and not getattr(E, "gait_recording", False)


# ------------------------------------------------------------------ the paths: metres along a straight line to the take-off
S_A, S_B, S_FAR = Vector((-2.4, -6.6)), Vector((-4.2, 2.0)), Vector((-4.4, 5.4))
N_A, N_B, N_FAR = Vector((-1.2, -5.7)), Vector((-3.0, 1.9)), Vector((-3.0, 5.4))
S_WAY = [(64.613, 0.0), (64.75, 0.10), (65.0, 0.78), (65.25, 1.85), (65.5, 3.0), (66.0, 5.15), (66.5, 7.25), (S_OFF, 8.79), (67.2, 10.3)]
# (the Noob's body goes first, out of Steve's way: that also keeps his face clear of Steve's in the lens)
N_WAY = [(64.84, 0.0), (65.0, 0.26), (65.25, 0.52), (65.5, 0.92), (66.0, 2.8), (66.5, 5.1), (N_OFF, 7.81), (67.3, 9.3)]
S_YAW0 = FIX._yaw2(Vector((-3.8, 3.8)) - S_A)                                    # the film's: at the portal
S_YAW, S_YAW2 = FIX._yaw2(S_B - S_A), FIX._yaw2(S_FAR - S_B)
N_YAW, N_YAW2 = FIX._yaw2(N_B - N_A), -180.0


def s_run(c):
    return S_A + (S_B - S_A).normalized() * _sp(c, S_WAY)


def n_run(c):
    d = (N_B - N_A).normalized()
    shy = 0.14 * ss(64.84, 65.06, c) * (1 - ss(65.30, 65.80, c))                 # a little aside, to his right, as Steve storms past
    return N_A + d * _sp(c, N_WAY) + Vector((d.y, -d.x)) * shy


def _place(c, run, off, far):
    """(where on the ground, how high) of someone running, then leaping: the film's arc from his own take-off spot."""
    if c < off:
        return run(c), 0.0
    u = min(1.0, (c - off) / AIR)
    return run(off).lerp(far, u), 1.5 * math.sin(math.pi * u * 0.85) + 0.3 * u


def s_yaw(c):
    return kf(c, [(64.64, S_YAW0), (64.80, S_YAW), (S_OFF, S_YAW), (67.0, S_YAW2)])


def n_yaw(E, c):
    y0 = E.run_start[0]
    y1 = y0 + R._wrap(N_YAW - y0)                                                # the short way: round past the lens
    return kf(c, [(64.90, y0), (65.12, y1), (N_OFF, y1), (67.10, y1 + R._wrap(N_YAW2 - y1))])


# ------------------------------------------------------------------ Steve's feet
WIDE = 0.11
#        lift,  down,  how far ahead of him (as he is when it comes down), how high
# (a planted foot is left further behind his hips than it lands ahead of them: he falls forward into every step)
S_SL = [(64.70, 64.90, 0.24, 0.20), (65.08, 65.43, 0.32, 0.27), (65.60, 65.95, 0.31, 0.30), (66.12, 66.47, 0.31, 0.28),
        (66.64, 66.99, 0.34, 0.32)]                                              # the last one never lands: his knee in the leap
S_SR = [(64.87, 65.17, 0.33, 0.25), (65.34, 65.69, 0.31, 0.28), (65.86, 66.21, 0.31, 0.30), (66.38, 66.73, 0.32, 0.27)]
FLIGHT = [(65.08, 65.17), (65.34, 65.43), (65.60, 65.69), (65.86, 65.95), (66.12, 66.21), (66.38, 66.47), (66.64, 66.73)]
FLY = 0.115                                 # how high each of these carries both his feet, on top of the step itself
PEEL, HEEL, TOE = 0.05, 22.0, 0.13         # the heel comes up over the toe just before the lift


def _axis(yaw):
    return FIX._axes(yaw)


def _step(c, start, steps, s, off):
    """(where, how high, its pitch) of one of his feet: on its spot in the grass, or on the way to the next one."""
    def rolled(w):
        return TOE * math.sin(math.radians(HEEL * w)), -HEEL * w
    f, l_ = _axis(S_YAW)
    spot = start
    for a, d, ahead, high in steps:
        if c < a:
            return (spot, *rolled(ss(a - PEEL, a, c)))
        nxt = s_run(d) + f * ahead + l_ * (s * WIDE)
        if c < d:
            u = (c - a) / (d - a)
            x = min(1.0, u / 0.93)
            up = math.sin(math.pi * u ** 0.8)
            fly = sum(FLY * 4 * v * (1 - v) for f0, f1 in FLIGHT for v in ((c - f0) / (f1 - f0),) if 0 < v < 1)
            z, pitch = rolled(1 - ss(0.0, 0.25, u))
            return spot.lerp(nxt, x * x * (3 - 2 * x)), high * up + fly + z, lerp(-36, 14, u) * up + pitch
        spot = nxt
    return (spot, *rolled(ss(off - PEEL, off, c)))


def _s_feet(c, p, yaw):
    """({foot: its place under the hip, in metres}, how far the hips must be down for his legs to reach)"""
    f0, l0 = _axis(S_YAW0)
    f, l_ = _axis(yaw)
    out, need = {}, -9.0
    # (they start where the idle stance of the shot before has them)
    for key, s, start, steps, turn in (("foot_sl", -1, S_A + f0 * 0.05 - l0 * 0.22, S_SL, -16), ("foot_sr", 1, S_A - f0 * 0.07 + l0 * 0.22, S_SR, 18)):
        pos, up, pitch = _step(c, start, steps, s, S_OFF)
        rel = pos - p
        x, y = rel.dot(l_) - s * 0.125, -rel.dot(f)
        need = max(need, 0.75 - math.sqrt(max(0.1, 0.745 ** 2 - x * x - y * y)) - up)
        fyaw = kf(c, [(steps[0][0], S_YAW0 + turn), (steps[0][1], S_YAW)])       # a planted foot keeps its heading
        out[key] = {"x": x, "y": y, "z": up, "yaw": R._clamp(R._wrap(fyaw - yaw), -35, 35), "pitch": pitch}
    return out, need


# the leap: his right knee driven forward, the left leg long behind him
S_LEAP = {"foot_sl": {"x": 0.0, "y": -0.42, "z": 0.42, "yaw": 0, "pitch": 6}, "foot_sr": {"x": 0.0, "y": 0.50, "z": 0.24, "yaw": 0, "pitch": -42}}


# ------------------------------------------------------------------ Steve's body
def _per_step(first, hits, right, left, last):
    """Keys that swing between two values, one per contact (his right foot's, his left foot's)."""
    return first + [(c, right if foot == "sl" else left) for c, foot in hits] + last


def _s_hips():
    """How far his hips are down: deepest just after each contact, thrown up as he pushes off."""
    k = [(64.613, 0.09), (64.72, 0.25), (64.80, 0.20), (64.87, 0.12), (64.90, 0.13), (64.96, 0.21), (65.08, 0.09), (65.125, -0.04)]
    for (c, _), (off, _) in zip(S_HITS[1:-1], FLIGHT[1:]):
        k += [(c, 0.12), (c + 0.055, 0.225), (off, 0.10), (off + 0.045, -0.05)]
    return k + [(66.73, 0.14), (66.79, 0.31), (66.83, 0.18), (S_OFF, 0.04)]


def _s_lean(start, down, drive, end):
    """Forward from the first push on; furthest as he drives off."""
    k = list(start)
    for (c, _), (off, _) in zip(S_HITS[1:-1], FLIGHT[1:]):
        k += [(c, down), (off, drive)]
    return k + end


S_HIPS = _s_hips()
# the whole of him from the hip joints up, pelvis and all (pose.py bends only his back, half-way up: that does not read) ...
S_TIP = _s_lean([(64.613, 0), (64.70, 6), (64.80, 18), (64.90, 24), (64.96, 22), (65.08, 27)], 22, 28,
                [(66.73, 21), (66.80, 28), (S_OFF, 20), (67.0, 12), (67.25, 16)])
# ... and his back on top of it: 44 degrees together as he lands, 52 as he drives off
S_CHEST = _s_lean([(64.613, -4), (64.70, 8), (64.80, 18), (64.90, 23), (64.96, 22), (65.08, 24)], 22, 24,
                  [(66.73, 21), (66.80, 25), (S_OFF, 21), (67.0, 16), (67.25, 18)])
S_TWIST = _per_step([(64.613, 12), (64.78, 2)], S_HITS, -9, 9, [(S_OFF, -2), (66.97, -11), (67.25, -9)])       # + his right shoulder forward
# fwd, out, elbow, twist in the leaning chest's frame: each arm goes with the other side's foot
# the pickaxe arm: turned out to his left as he starts (beside him in the lens, not across him); then always bent, the fist from
# beside his ribs to well ahead of his chest and never behind him, the pickaxe pointing forward and up. The free arm swings full
# (at the cut it is still raised to the portal, as the shot before leaves it: bent, the fist at his shoulder's height, the head up
# beside his face; it drops into the wind-up. From 65.12 to 65.31, as the lens comes round from his front to his side, the fist is
# low and out beside his left hip, the pickaxe down along the outside of his thigh; then it swings to the carry)
S_PICK = _per_step([(64.613, (62, 4, 36, 31)), (64.69, (38, 16, 50, -10)), (64.80, (32, 34, 62, -60)), (64.90, (50, 32, 65, -58)),
                    (65.0, (50, 31, 67, -53)), (65.12, (23, 38, 56, -8)), (65.31, (26, 37, 55, -8))], S_HITS[2:],
                   (88, 18, 45, 0), (35, 20, 85, -6), [(S_OFF, (72, 16, 50, 0)), (66.97, (107, 13, 12, 0)), (67.25, (110, 11, 8, 0))])
# (close to his body until he is past the Noob)
S_FREE = _per_step([(64.613, (8, 6, 14, -8)), (64.74, (12, 5, 40, 0)), (64.90, (-28, 3, 44, 0)), (65.17, (84, 5, 74, 0))], S_HITS[2:],
                   (-32, 13, 40, 0), (86, 12, 72, 0),
                   [(S_OFF, (8, 10, 40, 0)), (66.98, (-50, 6, 22, 0)), (67.25, (-54, 6, 18, 0))])
# the pickaxe tipped forward in his fist: further at the cut (inside the picture) and while it hangs beside his thigh
S_TILT = [(64.613, 80), (64.69, 88), (64.80, 66), (65.0, 66), (65.12, 100), (65.31, 100), (65.50, 66), (66.73, 66), (67.0, 54)]
# his head (+ is his left, the lens): part of the way to us until his last foot is down, so that his fear stays in the picture;
# it goes to the portal as he drives off
S_TURN = [(64.613, 32), (65.0, 27), (65.25, 25), (65.5, 27), (66.42, 31), (66.75, 32), (66.92, 2), (67.1, 0)]
S_NOD = [(64.613, 0), (65.0, -4), (66.3, -5), (66.85, -11), (67.1, -6)]


def _grip(E, c):
    """The handle turned in his left fist (FIX.grip has just put it back into the film's grip)."""
    fist = Matrix.Translation(E.pick_home[0])
    tip = FIX._rot(FIX.X, _sp(c, S_TILT)).to_matrix().to_4x4()
    E.pick.matrix_basis = fist @ tip @ fist.inverted() @ E.pick.matrix_basis


def _tip(E, c):
    return _sp(c, S_TIP) if getattr(E, "swing_hinge", False) else 0.0            # (a rig that cannot: then his back does it all)


def after(E, t, pz):
    """Once M.set_steve has posed him: tipped forward over his legs (his hip joints and his feet stay where they are)."""
    SWING._bend(E, _tip(E, clock(t)), 0.0, pz["hips_drop"])


def steve(E, t):
    """(place, yaw, pose, face)"""
    from ep09_new import SF
    c = clock(t)
    q, up = _place(c, s_run, S_OFF, S_FAR)
    yaw = s_yaw(c)
    _grip(E, c)
    tip, twist = _tip(E, c), _sp(c, S_TWIST)
    chest = _sp(c, S_CHEST) + _sp(c, S_TIP) - tip
    turn = _sp(c, S_TURN)
    pz = {"root_yaw": kf(c, [(64.613, -14), (64.76, 0)]), "chest_lean": chest, "chest_side": 0, "chest_twist": twist,
          "arm_sl": dict(zip(DASH.NAMES, _sp(c, S_FREE))), "arm_sr": dict(zip(DASH.NAMES, _sp(c, S_PICK)))}
    pz.update(FIX._aim_head(tip, twist, 0, chest, turn, _sp(c, S_NOD), 0))
    if c < S_OFF:
        feet, need = _s_feet(c, q, yaw)
        drop = max(_sp(c, S_HIPS), need)
    else:
        w = ss(S_OFF, S_OFF + 0.12, c)
        feet, need = _s_feet(S_OFF, s_run(S_OFF), S_YAW)
        feet = {key: R.mix_pose(feet[key], S_LEAP[key], w) for key in feet}
        drop = lerp(max(S_HIPS[-1][1], need), 0.0, w)
    k_ = R.STEVE_FOOT
    for key, x in feet.items():
        pz[key] = dict(x, x=x["x"] * k_, y=x["y"] * k_, z=x["z"] * k_)
    pz["hips_drop"] = drop * k_
    face = dict(SF["scared"])                                                    # (the mouth this far open: life() never blinks him)
    face.update({"both_to": 0.36, "both_tm": 0.40, "both_ti": 0.36, "both_ps": 0.6, "bb_raise": 0.5, "bb_tilt": -0.85,
                 "m_o": 0.64, "m_arch": 0.2, "both_px": R._clamp(-0.012 * turn, -0.3, 0.3)})
    if q.y > R.PORTAL.y + GONE:
        return Vector((0, 0, -300)), yaw, pz, face
    return Vector((q.x, q.y, E.ground(q.x, q.y) + up)), yaw, pz, face


# ------------------------------------------------------------------ the Noob
HIP, HIP_W = 0.769, 0.192                   # his leg (2 studs at 2 m), and its hip from the middle, which is half its thickness
#        lift,  down,  how far ahead of him
N_SL = [(64.90, 65.04, 0.12), (65.21, 65.56, 0.34), (65.73, 66.08, 0.36), (66.25, 66.60, 0.36), (66.77, 67.12, 0.36)]
N_SR = [(65.05, 65.30, 0.26), (65.47, 65.82, 0.36), (65.99, 66.34, 0.36), (66.51, 66.85, 0.36)]
#        both feet off the grass, and how high that carries him
N_FLY = [(65.21, 65.30, 0.03), (65.47, 65.56, 0.05), (65.73, 65.82, 0.06), (65.99, 66.08, 0.06), (66.25, 66.34, 0.06), (66.51, 66.60, 0.06),
         (66.77, 66.85, 0.05)]


def _n_foot(plants, steps, c):
    """(where one of his feet is, how much of the weight it carries). The swing is quick and early: the leg whips past the
    other one (at 66.396 between two pictures, not in one) and is thrown out ahead before it comes down."""
    down = -9.0
    for i, (a, d, _) in enumerate(steps):
        if c < a:
            return plants[i], ss(0.0, 0.06, c - down) * ss(0.0, 0.06, a - c)
        if c < d:
            return plants[i].lerp(plants[i + 1], ss(0.015, 0.835, (c - a) / (d - a))), 0.0
        down = d
    return plants[-1], ss(0.0, 0.06, c - down)


def _n_legs(E, c):
    """(his stiff legs, each from the hip to its spot, how far the root goes up or down on the one that carries him)"""
    p, yaw = n_run(c), n_yaw(E, c)
    f, l_ = _axis(yaw)
    fr, lr = _axis(N_YAW)
    l0 = _axis(E.run_start[0])[1]
    legs, num, den, bobs = {}, 0.0, 0.0, []
    for key, s, steps in (("leg_sl", -1, N_SL), ("leg_sr", 1, N_SR)):
        plants = [N_A + l0 * (s * HIP_W)] + [n_run(d) + fr * a + lr * (s * HIP_W) for _, d, a in steps]
        foot, w = _n_foot(plants, steps, c)
        rel = foot - p
        o = math.asin(R._clamp((rel.dot(l_) * s - HIP_W) / HIP, -0.5, 0.5))
        h = HIP * math.cos(o)
        a = math.asin(R._clamp(rel.dot(f) / h, -0.9, 0.9))
        bob = h * math.cos(a) + max(0.0, HIP_W * math.sin(abs(a)) - 0.015) - HIP  # on the sole's edge
        legs[key] = {"fwd": math.degrees(a), "out": math.degrees(o)}
        bobs.append(bob)
        num += w * bob
        den += w
    return legs, (num / den if den > 1e-6 else sum(bobs) / 2)


def _n_stand(E, c):
    legs, bob = _n_legs(E, c)
    for a, d, high in N_FLY:
        if a <= c < d:
            v = (c - a) / (d - a)
            bob = lerp(_n_legs(E, a - 1e-4)[1], _n_legs(E, d + 1e-4)[1], v) + high * 4 * v * (1 - v)
    return legs, bob


N_LEAP = {"leg_sl": {"fwd": 50, "out": 3}, "leg_sr": {"fwd": -42, "out": 3}}


def _n_chest():
    k = [(64.613, 7), (64.70, -10), (64.80, -8), (64.92, 1), (65.06, 19), (65.21, 31)]       # he flinches back; then thrown forward
    for (c, _), (off, _, _) in zip(N_HITS[1:-1], N_FLY[1:]):
        k += [(c, 28), (off, 33)]
    return k + [(66.85, 27), (66.93, 33), (67.06, 17), (67.30, 24)]


N_CHEST = _n_chest()
N_TWIST = _per_step([(64.613, 0), (64.90, 0)], N_HITS, -7, 7, [(N_OFF, 2), (67.1, 0)])
# (fwd, out). As he turns his arms are pulled in: Steve goes by just then. In the leap both are thrown forward, inside the frame
# (in the flinch both fly up and apart, no higher than his chest; in the run the left one, on the lens's side, stays close to
# him and low, so that it never hides his chin)
N_ARM_L = [(64.613, (18, 18)), (64.70, (34, 46)), (64.84, (30, 40)), (64.95, (18, 12)), (65.04, (10, 2)), (65.18, (-12, 2)), (65.30, (-28, 9))] \
    + [(c, (54, 9) if foot == "sl" else (-28, 9)) for c, foot in N_HITS[2:]] + [(66.93, (0, 9)), (N_OFF, (42, 9)), (67.07, (84, 7)), (67.3, (88, 7))]
N_ARM_R = [(64.613, (32, 26)), (64.70, (16, 58)), (64.84, (13, 52)), (64.96, (14, 14)), (65.05, (-20, 12)), (65.30, (60, 18))] \
    + [(c, (-46, 18) if foot == "sl" else (62, 18)) for c, foot in N_HITS[2:]] + [(N_OFF, (80, 20)), (67.08, (120, 24)), (67.3, (124, 24))]


def noob(E, t):
    """(place, yaw, pose, face)"""
    from ep09_new import NF
    c = clock(t)
    q, up = _place(c, n_run, N_OFF, N_FAR)
    yaw = n_yaw(E, c)
    stiff = 1 - ss(64.86, 64.94, c)                                              # frozen with fright, trembling
    chest, twist = _sp(c, N_CHEST) + 0.9 * stiff * math.sin(46 * c), _sp(c, N_TWIST)
    (lf, lo), (rf, ro) = _sp(c, N_ARM_L), _sp(c, N_ARM_R)
    pz = {"chest_lean": chest, "chest_side": 0, "chest_twist": twist,
          "arm_sr": {"fwd": lf + 1.6 * stiff * math.sin(41 * c), "out": lo}, "arm_sl": {"fwd": rf + 1.6 * stiff * math.sin(43 * c + 1), "out": ro}}
    # his head is first: from between Steve and us (his eyes on Steve) round past the lens, his body after it; in the run it
    # stays a little to us, and goes to the portal with the last steps
    see = E.run_start[0] + E.run_start[1] - 32
    head = kf(c, [(64.76, see), (64.91, -116), (65.08, -132), (65.30, -143), (66.45, -145), (66.75, -160), (66.90, -164), (67.10, -178)])
    pz.update(FIX._aim_head(0, twist, 0, chest, R._clamp(R._wrap(head - yaw), -70, 70), kf(c, [(64.613, -4), (65.3, -5), (66.8, -9), (67.1, -5)]), 0))
    if c < N_OFF:
        legs, bob = _n_stand(E, c)
    else:
        w = ss(N_OFF, N_OFF + 0.12, c)
        legs, bob = _n_legs(E, N_OFF)
        legs = {key: R.mix_pose(legs[key], N_LEAP[key], w) for key in legs}
        bob *= 1 - w
    pz.update(legs)
    face = dict(NF["scared"])                                                    # (m_o 0.62: no blink)
    face.update({"m_o": 0.62, "m_arch": 0.52, "m_w": 1.8, "both_h": 1.95, "both_to": -0.2, "both_ti": 0.1,
                 "both_px": 0.25 * (1 - ss(64.76, 64.90, c))})
    if q.y > R.PORTAL.y + GONE:
        return Vector((0, 0, -300)), yaw, pz, face
    return Vector((q.x, q.y, E.ground(q.x, q.y) + up + bob)), yaw, pz, face


def _film_start(E):
    """(yaw, head_turn) of the Noob in the film as the shot begins: he faces the dragon in the sky, his head to Steve. (Done
    once, in the build: the dragon is posed for it, and put away again.)"""
    t, p = R.b("run"), R.gp(E, R.NOOB_D)
    keep = E.S.holder.location.copy(), E.N.root.location.copy()
    E.S.holder.location, E.N.root.location = R.gp(E, R.STEVE_D), p
    R.dragon(E, t)
    y0 = R._yaw(Vector((-0.6, 1.0, 0)))
    yaw = y0 + R._wrap(R._yaw(R._sky_look(E, p, t) - p) - y0) * 0.95
    turn = R._head_to(yaw, p, R.gp(E, R.STEVE_D), 70)
    E.D.root.location = (0, 0, -400)
    E.S.holder.location, E.N.root.location = keep
    R.bpy.context.view_layer.update()
    return yaw, turn


# ------------------------------------------------------------------ the camera
#       place (x, y, height), what it looks at (x, y, height). The first and the last key lie outside the shot: it is already
#       moving at the cut, and does not brake for the next. In front of them (a gap between their heads until 65.05); it gives
#       way to the side as Steve comes by, races along beside his face, lets him pull past and swings, slowly from 66.1 on, to the
#       portal. The leaf bush by the portal begins at x -6, y 1: it stays more than 10 degrees outside the left edge
CAM = [(64.40, (-4.42, -4.75, 0.6, -1.75, -6.50, 1.0)), (64.613, (-4.55, -4.5, 0.6, -1.87, -6.24, 1.0)),
       (65.0, (-4.8, -3.95, 0.6, -2.06, -5.60, 1.0)), (65.1, (-4.95, -3.7, 0.6, -2.07, -5.10, 1.0)),
       (65.25, (-5.2, -3.4, 0.6, -2.17, -4.44, 1.0)), (65.36, (-5.5, -3.2, 0.6, -2.37, -3.87, 1.0)),
       (65.5, (-5.8, -2.85, 0.6, -2.62, -3.18, 1.0)), (65.7, (-5.97, -2.05, 0.6, -2.77, -2.22, 1.0)),
       (66.0, (-6.2, -0.95, 0.6, -3.00, -0.89, 1.04)), (66.2, (-6.42, -0.47, 0.6, -3.24, -0.14, 1.10)),
       (66.42, (-6.5, -0.10, 0.6, -3.37, 0.565, 1.13)), (66.6, (-6.35, 0.03, 0.62, -3.36, 1.18, 1.13)),
       (66.75, (-6.12, 0.10, 0.65, -3.32, 1.65, 1.12)), (66.95, (-5.9, 0.20, 0.7, -3.30, 2.17, 1.12))]
# after the cut, behind them and between their lines: it rushes after them, and gives a little as they vanish
CAM_J = [(66.70, (-2.58, -1.98, 0.68)), (66.813, (-2.6, -1.7, 0.70)), (67.10, (-2.67, -1.02, 0.77)), (67.34, (-2.7, -0.8, 0.80)),
         (67.46, (-2.7, -0.87, 0.79)), (67.65, (-2.69, -0.84, 0.79))]


def _jolt(c):
    """The small knocks of Steve's feet, felt more as it comes close behind him."""
    return sum((0.012 + 0.028 * ss(65.9, 66.7, h)) * math.exp(-((c - h - 0.03) / 0.028) ** 2) for h, _ in S_HITS)


def cam(E, t, shot):
    """(location, look-at, lens mm, f-stop, focus, handheld), as movie_ep02._cam returns them"""
    c = clock(t)
    if shot == "jump":
        x, y, h = _sp(c, CAM_J)
        return R._g(E, x, y, h), R._g(E, -3.7, 3.8, 1.6), 24, 64.0, None, 0.25
    x, y, h, lx, ly, lh = _sp(c, CAM)
    return R._g(E, x, y, h), R._g(E, lx, ly, lh - _jolt(c)), 22, 64.0, None, 0.25


def lights(E, t):
    """At the very end of camera(): the portal's violet grows on their fronts, and the lamps at the lens, which is much closer
    to them than the film's was, are eased down (their faces stay as bright as the film has them). All back before the cut."""
    c = clock(t)
    back = 1 - ss(67.34, 67.49, c)
    k = ss(66.1, 66.8, c) * back                                                 # (a glow on their fronts: the skin keeps its colour)
    near = lerp(1.0, 0.55 if t < R.b("jump") else 0.75, back)
    E.PP.light.data.energy *= lerp(1.0, 450.0 / 72.0, k)
    E.fill_cam.data.energy *= near * lerp(1.0, 0.65, k)
    E.key.data.energy *= near * lerp(1.0, 0.85, k)


# ------------------------------------------------------------------ the sparks
DRIFT, BURST, POP, OUT = 16, 24, 67.345, 67.495


def _path_plants(E):
    """The plants for these two shots: a copy without the few that stand in their way or right between Steve's feet and the lens
    (one tuft stands a foot's breadth from his line: he would run through it, and it hides his feet from any side). The film's own
    mesh is not touched, it only gives way while `on`."""
    src = E.W.plants
    ob = src.copy()
    ob.data = src.data.copy()
    ob.name = "plants_run"
    E.sc.collection.objects.link(ob)
    ob.hide_render = True
    me, mw = ob.data, src.matrix_world
    lines = [(a, (b_ - a).normalized(), (b_ - a).length, west) for a, b_, west in ((S_A, S_B, 0.8), (N_A, N_B, 0.5))]
    gone = set()
    for face in me.polygons:
        m = mw @ (sum((me.vertices[i].co for i in face.vertices), Vector()) / len(face.vertices))
        for a, d, length, west in lines:
            r = Vector((m.x, m.y)) - a
            along, side = r.dot(d), r.dot(Vector((-d.y, d.x)))                   # + is west, the lens's side
            if 0.2 < along < length and -0.5 < side < west:
                gone.update(face.vertices)
    for i in gone:
        me.vertices[i].co.z -= 50.0
    me.update()
    E.run_plants = ob


def build(E):
    bpy = R.bpy
    _path_plants(E)
    m = bpy.data.materials.new("run_spark")
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.62, 0.2, 1.0, 1)
    em.inputs["Strength"].default_value = 9.0
    o_ = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], o_.inputs["Surface"])
    try:
        m.cycles.emission_sampling = "NONE"                                      # seen, but no lamps: no other second changes
    except (AttributeError, TypeError):
        pass
    rnd = random.Random(646)
    E.run_sparks = []
    for i in range(DRIFT + BURST):
        size = rnd.uniform(0.05, 0.085) if i < DRIFT else rnd.uniform(0.045, 0.085)
        ob = R._cube(E, f"run_spark_{i}", size, m)
        ob.visible_shadow = False
        ob.hide_render = True
        spin = Vector((rnd.uniform(-8, 8), rnd.uniform(-8, 8), rnd.uniform(-8, 8)))
        if i < DRIFT:
            # into the open grass in front of the frame, always beyond the two of them from the lens: to the left and to the right
            # of where they leap, and, only until he comes there, between the two
            at = [(rnd.uniform(-5.7, -5.0), rnd.uniform(1.0, 3.2)), (rnd.uniform(-1.9, -1.1), rnd.uniform(0.9, 3.2)),
                  (rnd.uniform(-4.9, -2.3), rnd.uniform(1.8, 3.6))][i % 3]
            p0 = Vector((at[0], R.PORTAL.y - 0.56, at[1]))
            v = Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-1.0, -0.45), rnd.uniform(-0.4, 0.15)))
            when = 66.0 + (0.022 if i % 3 == 2 else 0.05) * i + rnd.uniform(0.0, 0.03)
            life = rnd.uniform(0.4, 0.5) if i % 3 == 2 else rnd.uniform(0.5, 0.7)
        else:
            a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.6, 2.6)
            p0 = Vector((-3.6 + 0.35 * math.cos(a), R.PORTAL.y - 0.04, 2.3 + 0.45 * math.sin(a)))
            v = Vector((math.cos(a) * r, rnd.uniform(-3.2, -1.2), math.sin(a) * r + 0.7))
            when, life = POP, rnd.uniform(0.13, OUT - POP)
        E.run_sparks.append((ob, p0, v, when, life, spin, i >= DRIFT))
    E.run_key_glossy = E.key.visible_glossy
    E.run_start = _film_start(E)


def sparks(E, t):
    live, c = on(E, t), clock(t)
    E.run_plants.hide_render = not live
    # the lamp at the lens mirrors itself in the wet swirl, low on its right, from where the camera of the leap stands: a white
    # glow. There it lights them, but is not mirrored; at every other time it is as the film has it
    E.key.visible_glossy = False if live and t >= R.b("jump") else E.run_key_glossy
    if live:
        E.W.plants.hide_render = True                                            # (LIFE.scenery shows it again at every other time)
    for ob, p0, v, when, life, spin, falls in E.run_sparks:
        ob.hide_render = not live
        if not live:
            ob.location = (0, 0, -300)
            ob.scale = (1, 1, 1)
            continue
        dt = min(max(0.0, c - when), life)                                       # before and after: nothing, on its own spot (no streak)
        p = p0 + v * dt
        if falls:
            p.z -= 0.5 * 9.81 * dt * dt
        p.z += E.ground(p0.x, p0.y)
        ob.location = p
        ob.rotation_euler = tuple(s * dt for s in spin)
        k = ss(0.0, 0.03 if falls else 0.12, dt) * (1 - ss(0.45 * life, life, dt))
        ob.scale = (max(k, 1e-4),) * 3
