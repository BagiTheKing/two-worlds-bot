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
S_WAY = [(64.613, 0.0), (64.75, 0.10), (65.0, 0.75), (65.25, 1.72), (65.5, 2.80), (66.0, 4.95), (66.5, 7.15), (S_OFF, 8.79), (67.2, 10.3)]
N_WAY = [(64.95, 0.0), (65.25, 0.25), (65.5, 0.85), (66.0, 2.95), (66.5, 5.3), (N_OFF, 7.81), (67.3, 9.3)]
S_YAW0 = FIX._yaw2(Vector((-3.8, 3.8)) - S_A)                                    # the film's: at the portal
S_YAW, S_YAW2 = FIX._yaw2(S_B - S_A), FIX._yaw2(S_FAR - S_B)
N_YAW, N_YAW2 = FIX._yaw2(N_B - N_A), -180.0


def s_run(c):
    return S_A + (S_B - S_A).normalized() * _sp(c, S_WAY)


def n_run(c):
    return N_A + (N_B - N_A).normalized() * _sp(c, N_WAY)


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
S_SL = [(64.70, 64.90, 0.24, 0.20), (65.08, 65.43, 0.34, 0.27), (65.60, 65.95, 0.34, 0.30), (66.12, 66.47, 0.34, 0.28),
        (66.64, 66.99, 0.34, 0.32)]                                              # the last one never lands: his knee in the leap
S_SR = [(64.87, 65.17, 0.30, 0.25), (65.34, 65.69, 0.34, 0.28), (65.86, 66.21, 0.34, 0.30), (66.38, 66.73, 0.34, 0.27)]
FLIGHT = [(65.08, 65.17), (65.34, 65.43), (65.60, 65.69), (65.86, 65.95), (66.12, 66.21), (66.38, 66.47), (66.64, 66.73)]
PEEL, HEEL, TOE = 0.05, 22.0, 0.13          # the heel comes up over the toe just before the lift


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
            fly = sum(0.05 * 4 * v * (1 - v) for f0, f1 in FLIGHT for v in ((c - f0) / (f1 - f0),) if 0 < v < 1)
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
    k = [(64.613, 0.09), (64.72, 0.25), (64.80, 0.20), (64.87, 0.12), (64.90, 0.13), (64.96, 0.21), (65.08, 0.07), (65.125, -0.01)]
    for (c, _), (off, _) in zip(S_HITS[1:-1], FLIGHT[1:]):
        k += [(c, 0.12), (c + 0.055, 0.225), (off, 0.065), (off + 0.045, -0.02)]
    return k + [(66.73, 0.14), (66.79, 0.31), (66.83, 0.18), (S_OFF, 0.04)]


def _s_chest():
    """Forward from the first push on; furthest as he drives off."""
    k = [(64.613, -4), (64.70, 14), (64.80, 31), (64.90, 36), (64.96, 34), (65.08, 38)]
    for (c, _), (off, _) in zip(S_HITS[1:-1], FLIGHT[1:]):
        k += [(c, 32), (off, 38)]
    return k + [(66.73, 31), (66.80, 39), (S_OFF, 31), (67.0, 20), (67.25, 27)]


S_HIPS, S_CHEST = _s_hips(), _s_chest()
S_TWIST = _per_step([(64.613, 12), (64.78, 2)], S_HITS, -9, 9, [(S_OFF, -2), (66.97, -11), (67.25, -9)])       # + his right shoulder forward
# fwd, out, elbow, twist in the leaning chest's frame: each arm goes with the other side's foot
# the pickaxe arm comes down at once from the pointing: low, wide of his face in the lens
S_PICK = _per_step([(64.613, (62, 22, 10, -6)), (64.76, (46, 22, 30, 0))], S_HITS, (60, 20, 45, 0), (-42, 20, 38, 0),
                   [(S_OFF, (48, 16, 36, 0)), (66.97, (112, 13, 12, 0)), (67.25, (118, 11, 8, 0))])
S_FREE = _per_step([(64.613, (8, 6, 14, -8)), (64.74, (14, 12, 40, 0))], S_HITS, (-46, 13, 34, 0), (72, 12, 54, 0),
                   [(S_OFF, (4, 10, 40, 0)), (66.98, (-58, 6, 22, 0)), (67.25, (-62, 6, 18, 0))])
S_TILT = [(64.613, 74), (65.15, 74), (65.40, 58), (66.73, 58), (67.0, 50)]       # the pickaxe tipped forward in his fist
S_TURN = [(64.613, 26), (65.15, 22), (65.42, 9), (66.3, 6), (66.75, 2)]          # his head: to the lens first (+ is his left)
S_NOD = [(64.613, 0), (65.0, -4), (66.3, -5), (66.85, -11), (67.1, -6)]


def _grip(E, c):
    """The handle turned in his left fist (FIX.grip has just put it back into the film's grip)."""
    fist = Matrix.Translation(E.pick_home[0])
    tip = FIX._rot(FIX.X, _sp(c, S_TILT)).to_matrix().to_4x4()
    E.pick.matrix_basis = fist @ tip @ fist.inverted() @ E.pick.matrix_basis


def steve(E, t):
    """(place, yaw, pose, face)"""
    from ep09_new import SF
    c = clock(t)
    q, up = _place(c, s_run, S_OFF, S_FAR)
    yaw = s_yaw(c)
    _grip(E, c)
    chest, twist = _sp(c, S_CHEST), _sp(c, S_TWIST)
    turn = _sp(c, S_TURN)
    pz = {"root_yaw": kf(c, [(64.613, -14), (64.76, 0)]), "chest_lean": chest, "chest_side": 0, "chest_twist": twist,
          "arm_sl": dict(zip(DASH.NAMES, _sp(c, S_FREE))), "arm_sr": dict(zip(DASH.NAMES, _sp(c, S_PICK)))}
    pz.update(FIX._aim_head(0, twist, 0, chest, turn, _sp(c, S_NOD), 0))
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
N_SL = [(64.90, 65.04, 0.12), (65.21, 65.56, 0.36), (65.73, 66.08, 0.38), (66.25, 66.60, 0.38), (66.77, 67.12, 0.38)]
N_SR = [(65.05, 65.30, 0.28), (65.47, 65.82, 0.38), (65.99, 66.34, 0.38), (66.51, 66.85, 0.38)]
#        both feet off the grass, and how high that carries him
N_FLY = [(65.21, 65.30, 0.03), (65.47, 65.56, 0.05), (65.73, 65.82, 0.06), (65.99, 66.08, 0.06), (66.25, 66.34, 0.06), (66.51, 66.60, 0.06),
         (66.77, 66.85, 0.05)]


def _n_legs(E, c):
    """(his stiff legs, each from the hip to its spot, how far the root goes up or down on the one that carries him)"""
    p, yaw = n_run(c), n_yaw(E, c)
    f, l_ = _axis(yaw)
    fr, lr = _axis(N_YAW)
    l0 = _axis(E.run_start[0])[1]
    legs, num, den, bobs = {}, 0.0, 0.0, []
    for key, s, steps in (("leg_sl", -1, N_SL), ("leg_sr", 1, N_SR)):
        plants = [N_A + l0 * (s * HIP_W)] + [n_run(d) + fr * a + lr * (s * HIP_W) for _, d, a in steps]
        foot, _, w = FIX._foot(plants, [(a, d) for a, d, _ in steps], c, 0.06)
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
    k = [(64.613, 12), (64.84, 9), (64.93, 5), (65.06, 19), (65.21, 27)]         # stiff; a jerk back; thrown forward
    for (c, _), (off, _, _) in zip(N_HITS[1:-1], N_FLY[1:]):
        k += [(c, 24), (off, 28)]
    return k + [(66.85, 23), (66.93, 29), (67.06, 17), (67.30, 24)]


N_CHEST = _n_chest()
N_TWIST = _per_step([(64.613, 0), (64.90, 0)], N_HITS, -7, 7, [(N_OFF, 2), (67.1, 0)])
# (fwd, out). As he turns his arms are pulled in: Steve goes by just then. In the leap both are thrown forward, inside the frame
N_ARM_L = [(64.613, (18, 16)), (64.90, (20, 14)), (65.04, (12, 8)), (65.30, (-50, 18))] \
    + [(c, (60, 20) if foot == "sl" else (-52, 20)) for c, foot in N_HITS[2:]] + [(66.93, (-8, 12)), (N_OFF, (42, 9)), (67.07, (84, 7)), (67.3, (88, 7))]
N_ARM_R = [(64.613, (55, 14)), (64.88, (58, 14)), (64.97, (18, 12)), (65.05, (-20, 12)), (65.30, (58, 20))] \
    + [(c, (-52, 20) if foot == "sl" else (60, 20)) for c, foot in N_HITS[2:]] + [(N_OFF, (80, 20)), (67.08, (120, 24)), (67.3, (124, 24))]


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
    # his head is first: from Steve round past the lens to the portal, his body after it
    see = E.run_start[0] + E.run_start[1]
    head = kf(c, [(64.76, see), (64.91, -112), (65.08, -140), (65.30, -147), (65.55, -160), (66.90, -163), (67.10, -178)])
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
    face.update({"m_o": 0.62, "m_arch": 0.36, "both_h": 1.9})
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
#       place (x, y, height), what it looks at (x, y; 1 m up). The first and the last key lie outside the shot: it is already
#       moving at the cut, and does not brake for the next
CAM = [(64.40, (-4.75, -4.72, 0.6, -1.97, -6.25)), (64.613, (-4.9, -4.6, 0.6, -2.05, -6.05)), (65.0, (-5.2, -4.45, 0.6, -2.19, -5.54)),
       (65.25, (-5.5, -4.2, 0.6, -2.37, -4.87)), (65.5, (-5.8, -3.6, 0.6, -2.61, -3.88)), (66.0, (-6.1, -2.1, 0.6, -2.94, -1.60)),
       (66.5, (-6.0, -0.95, 0.6, -3.10, 0.40)), (66.813, (-5.9, -0.3, 0.7, -3.45, 1.76)), (67.05, (-5.8, 0.2, 0.7, -3.65, 2.6))]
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
    x, y, h, lx, ly = _sp(c, CAM)
    return R._g(E, x, y, h), R._g(E, lx, ly, 1.0 - _jolt(c)), 22, 64.0, None, 0.25


def lights(E, t):
    """At the very end of camera(): the portal's violet grows on their fronts, and the lamps at the lens, which is much closer
    to them than the film's was, are eased down (their faces stay as bright as the film has them). All back before the cut."""
    c = clock(t)
    back = 1 - ss(67.36, 67.54, c)
    k = ss(65.8, 66.8, c) * back
    near = lerp(1.0, 0.55 if t < R.b("jump") else 0.75, back)
    E.PP.light.data.energy *= lerp(1.0, 300.0 / 72.0, k)
    E.fill_cam.data.energy *= near * lerp(1.0, 0.6, k)
    E.key.data.energy *= near


# ------------------------------------------------------------------ the sparks
DRIFT, BURST, POP, OUT = 14, 24, 67.345, 67.535


def build(E):
    bpy = R.bpy
    m = bpy.data.materials.new("run_spark")
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.55, 0.12, 1.0, 1)
    em.inputs["Strength"].default_value = 7.0
    o_ = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], o_.inputs["Surface"])
    try:
        m.cycles.emission_sampling = "NONE"                                      # seen, but no lamps: no other second changes
    except (AttributeError, TypeError):
        pass
    rnd = random.Random(646)
    E.run_sparks = []
    for i in range(DRIFT + BURST):
        size = rnd.uniform(0.035, 0.06) if i < DRIFT else rnd.uniform(0.045, 0.085)
        ob = R._cube(E, f"run_spark_{i}", size, m)
        ob.visible_shadow = False
        ob.hide_render = True
        spin = Vector((rnd.uniform(-8, 8), rnd.uniform(-8, 8), rnd.uniform(-8, 8)))
        if i < DRIFT:
            # off the frame's inner edges, clear of where they go through
            at = [(rnd.uniform(-5.8, -5.4), rnd.uniform(1.4, 5.5)), (rnd.uniform(-2.0, -1.7), rnd.uniform(3.2, 5.8)),
                  (rnd.uniform(-5.4, -2.2), rnd.uniform(5.2, 6.6))][i % 3]
            p0 = Vector((at[0], R.PORTAL.y - 0.56, at[1]))
            v = Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.75, -0.35), rnd.uniform(-0.45, 0.1)))
            when, life = 66.0 + 0.055 * i + rnd.uniform(0.0, 0.03), rnd.uniform(0.5, 0.75)
        else:
            a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.6, 2.6)
            p0 = Vector((-3.6 + 0.35 * math.cos(a), R.PORTAL.y - 0.04, 2.3 + 0.45 * math.sin(a)))
            v = Vector((math.cos(a) * r, rnd.uniform(-3.2, -1.2), math.sin(a) * r + 0.7))
            when, life = POP, rnd.uniform(0.13, OUT - POP)
        E.run_sparks.append((ob, p0, v, when, life, spin, i >= DRIFT))
    E.run_start = _film_start(E)


def sparks(E, t):
    live, c = on(E, t), clock(t)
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
