"""Episode 2, 38.54-39.84 s (the shot 'swing'): Steve smashes the button.

One chain of quick actions, never a held pose: his left foot snaps back (down at 38.80) and he sinks onto it (38.96), he
rises with the right knee while the left fist shoots up over his hair, the stomp (39.31) drops him and wrings him round, then hips,
chest and arm go one after the other and the fist lands on the button at 39.75 and presses it down, he folds over the stone from the
hips; the back foot, pushed off, trails after him. The camera creeps in and rises with the arm, tipped down to both feet, then
rushes in and sinks with the blow.

Only while `on` is true, from cut to cut; the button breaks where the film breaks it (smash_at). The zombies, the Noob, the
sound and the recorded gait keep the film's own state. Everything is a pure function of the time.
"""
import math

from mathutils import Matrix, Quaternion, Vector

import fix_ep02_0215_64ef as FIX
import fix_ep02_0285_998d as LIFE
import fix_ep02_0368_108f as DASH
from ep10_entrance import lerp, ss

R = None                                    # the movie_ep02 module (it sets this when it has loaded)

T0 = 38.539                                 # the beat 'swing', which the times below are written against
HIT = 39.749                                # the fist is on the button (the picture at 39.75 shows it there)
YAW = 76.0                                  # the film's 90 and the idle's -14
kf, _rush, _sp = FIX.kf, LIFE._rush, DASH._sp
NAMES = ("fwd", "out", "elbow", "twist")


def clock(t):
    return t - R.b("swing") + T0


def on(E, t):
    return R.b("swing") <= t < R.smash_at() and not getattr(E, "film", False) and not getattr(E, "gait_recording", False)


def _join(c, before, after, w):
    """The movement up to the blow and the one from the contact on, joined by the blow itself."""
    x, y = _sp(c, before), _sp(c, after)
    return tuple(lerp(i, j, w) for i, j in zip(x, y)) if isinstance(x, tuple) else lerp(x, y, w)


# ------------------------------------------------------------------ the button
TOP = 1.16                                  # its top over the grass
BTN = Vector((0.96, 0.0))                # where across it the fist lands
NEAR, FAR = 0.79, 1.21                      # its edges, along his way


def _down(c):
    x = min(1.0, max(0.0, (c - 39.75) / 0.04))
    return 0.06 * (1 - (1 - x) ** 2)


def press(E, t):
    """How far the button is down (portal() takes it off its height)."""
    return _down(clock(t)) if on(E, t) else 0.0


# ------------------------------------------------------------------ the body, channel by channel
# hips, then chest, then arm: each one faster and faster into the contact
def _w_hips(c):
    return _rush(c, 39.34, 39.70, 1.5)


def _w_chest(c):
    return _rush(c, 39.47, 39.74, 1.6)


def _w_arm(c):
    return _rush(c, 39.58, HIT, 2.0)


# the four beats of the wind-up: 38.96 sunk deepest over the back foot, the fist cocked low; 39.12-39.25 he rises with the knee,
# opens his chest, the fist shoots up; 39.33-39.37 the stomp: hips and chest drop, the torso wrings round; from there the hips go
HIPS_X_A = [(T0, -0.05), (38.80, -0.42), (38.96, -0.66), (39.12, -0.60), (39.25, -0.50), (39.33, -0.42), (39.42, -0.40)]
HIPS_X_Z = [(39.70, 0.0), (39.80, 0.01), (39.839, 0.005)]         # ... and E.swing_shift, which the arm needs to reach the middle
HIPS_Y = -0.05                              # a little to his right in the blow: his head beside the arm, not in it
HIPS = [(T0, 0.0873), (38.66, 0.10), (38.80, 0.24), (38.96, 0.32), (39.12, 0.08), (39.24, 0.10), (39.34, 0.29), (39.48, 0.18),
        (39.64, 0.13), (HIT, 0.09), (39.80, 0.12), (39.839, 0.115)]
# how far his back leans in all, and how much of that he bends at the hips (the rig's chest only bends in the middle of the back:
# without the hips he stands upright behind a nodding chest)
# in the blow no further than his left shoulder stays above the button: the arm has to come down onto it
CHEST_A = [(T0, -10), (38.66, -5), (38.80, -2), (38.96, 8), (39.12, -18), (39.25, -24), (39.35, 4), (39.47, -14)]
CHEST_Z = [(HIT, 24), (39.80, 29), (39.839, 28)]
HINGE_A = [(T0, 0), (38.96, 4), (39.12, -6), (39.25, -8), (39.35, 3), (39.47, -5)]
HINGE_Z = [(HIT, 12), (39.80, 14), (39.839, 13.5)]
TWIST_A = [(T0, -10), (38.82, 10), (38.96, 14), (39.12, 11), (39.25, 14), (39.35, 30), (39.47, 27)]     # + his left shoulder back
TWIST_Z = [(39.74, -27), (39.80, -30), (39.839, -29)]                                                   # his shoulder far into the blow
SIDE_A = [(T0, 0), (38.82, 5), (38.96, 2), (39.12, 10), (39.25, 15), (39.35, 20), (39.47, 19)]          # + is to his right: out from
SIDE_Z = [(HIT, 14), (39.80, 15), (39.839, 15)]                                                        # under the raised arm
LIFT = [(38.96, 0.0), (39.12, 0.08), (39.25, 0.14), (39.33, 0.17), (39.50, 0.17), (39.68, 0.12), (39.74, 0.12)]    # his left shoulder pulled up, metres
#         fwd, out, elbow, twist. His left arm: cocked beside his head, then up and out to the right of the picture until the whole
#         fist is over his hair and clear of it (straight up it would be behind his head: the chest is turned away); lagging as the
#         chest leaves; where it lands is solved (_land)
LEFT = [(T0, (150, 8, 35, -8)), (38.80, (144, 18, 48, -2)), (38.96, (138, 24, 60, 0)), (39.12, (150, 26, 28, 0)), (39.25, (150, 28, 12, 0)),
        (39.34, (146, 29, 6, 0)), (39.47, (142, 29, 6, 0)), (39.62, (166, 22, 12, 0))]
#         his right arm: low, reaching for the button; ripped back past the stone's corner, far behind him at the contact
RIGHT_A = [(T0, (25, 15, 40, -8)), (38.70, (34, 17, 24, -6)), (38.96, (52, 18, 14, 0)), (39.12, (40, 20, 12, 0)), (39.25, (34, 20, 10, 0)),
           (39.37, (52, 22, 10, 0)), (39.46, (42, 26, 12, 0)), (39.56, (38, 33, 14, 0))]
RIGHT_Z = [(39.70, (-40, 28, 16, 0)), (39.79, (-45, 26, 18, 0)), (39.839, (-42, 26, 16, 0))]
# how much of the way to the button his head turns and bows; the eyes do the rest. In the blow his face stays in line with his
# chest and tips away to his right: turned to the button, its cheek would be in the forearm that comes past it
TURN = [(T0, 0.15), (38.80, 0.2), (39.47, 0.2), (39.74, -0.25)]
AWAY = [(39.50, 0.0), (39.74, 9.0)]
BOW = [(T0, 0.75), (39.47, 0.75), (39.75, 1.25)]


# ------------------------------------------------------------------ the feet
#      lift, down, how high, how late it peaks
STEP_L = (38.545, 38.80, 0.12, 0.9)
STEP_R = (38.98, 39.31, 0.44, 1.3)          # the knee up, then the stomp
BACK, FRONT = Vector((-0.88, -0.04)), Vector((0.10, -0.16))     # far apart across the picture: grass between his legs
HEEL, TOE = 22.0, 0.13                      # the back heel comes up over the toe, which stays ...
PUSH = (39.40, 39.74)                      # ... until he has pushed off it: from here that foot trails after him, off the grass
TRAIL = Vector((-0.25, 0.02))


def _feet(E, c):
    """{foot: (where, how high in metres, its yaw, its pitch, side)}"""
    out = {}
    for key, s, step, to, yaw1 in (("foot_sr", 1, STEP_L, BACK, 100.0), ("foot_sl", -1, STEP_R, FRONT, 82.0)):
        a, d, high, late = step
        spot, yaw0 = E.swing_feet[key]
        u = min(1.0, max(0.0, (c - a) / (d - a)))
        up = math.sin(math.pi * u ** late) if 0 < u < 1 else 0.0
        z, pitch = high * up, lerp(-24, 14, u) * up
        pos = spot.lerp(to, u * u * (3 - 2 * u))
        if s > 0:
            w = ss(PUSH[0] - 0.08, PUSH[0], c)
            v = min(1.0, max(0.0, (c - PUSH[0]) / (PUSH[1] - PUSH[0])))
            z += TOE * math.sin(math.radians(HEEL * w)) + 0.07 * v
            pitch -= HEEL * w + 14 * v
            pos = pos.lerp(TRAIL, v ** 1.2)
        out[key] = (pos, z, lerp(yaw0, yaw1, u * u * (3 - 2 * u)), pitch, s)
    return out


def _legs(E, c, p):
    """(how far the hips are down, the legs' own need for it, {foot: its place under the hip})"""
    f, l_ = FIX._axes(YAW)
    k_ = R.STEVE_FOOT
    need, feet = -9.0, {}
    for key, (pos, up, fyaw, pitch, s) in _feet(E, c).items():
        rel = pos - p
        x, y = rel.dot(l_) - s * 0.125, -rel.dot(f)
        need = max(need, 0.75 - math.sqrt(max(0.1, 0.745 ** 2 - x * x - y * y)) - up)     # his legs always reach the grass
        feet[key] = {"x": x * k_, "y": y * k_, "z": up * k_, "yaw": R._clamp(R._wrap(fyaw - YAW), -35, 35), "pitch": pitch}
    return _sp(c, HIPS), need, feet


# ------------------------------------------------------------------ Steve
def _xy(E, c):
    w = _w_hips(c)
    return Vector((_join(c, HIPS_X_A, HIPS_X_Z, w) + E.swing_shift * w, R.STEVE_SMASH.y + HIPS_Y * w))


def _tip(E, c):
    """How far he bends forward at the hips (0 if the rig does not let him: then his chest does it all)."""
    return _join(c, HINGE_A, HINGE_Z, _rush(c, 39.42, 39.74, 1.5)) if E.swing_hinge else 0.0


def _chest(E, c):
    w = _w_chest(c)
    return _join(c, CHEST_A, CHEST_Z, w) - _tip(E, c), _join(c, TWIST_A, TWIST_Z, w), _join(c, SIDE_A, SIDE_Z, w)


def _bend(E, tip, lift, drop):
    """What pose.py has no word for, on top of the pose it has just made: the hips bent `tip` degrees forward over the legs (the
    hip joints and the feet stay where they are), and the left shoulder pulled up by `lift` metres. pose.py's reset takes both
    away again before the next pose."""
    from pose import ARM, _apply, _upd
    rig = E.S.arm
    if tip:
        q = FIX._rot(FIX.X, tip)
        _apply(rig, "Lower_body", q)
        _upd()
        pb = rig.pose.bones["Lower_body"]
        r = Vector((pb.head.x, 0.0, 0.75 * R.STEVE_FOOT - drop)) - pb.head
        pb.location = pb.location + pb.bone.matrix_local.to_3x3().inverted() @ (r - q @ r)
    if lift and E.swing_lifts:
        pb = rig.pose.bones[ARM["sr"][0]]
        pb.location = pb.bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, lift * R.STEVE_FOOT))
    _upd()


def after(E, t, pz):
    """Once M.set_steve has posed him."""
    c = clock(t)
    _bend(E, _tip(E, c), _sp(c, LIFT), pz["hips_drop"])
    w = _w_arm(c)
    if w > 0:                                   # the forearm turned, from the shoulder, to exactly where _land has it on the button
        from pose import ARM, _upd
        rig, (fwd, out, elbow, twist) = E.S.arm, (pz["arm_sr"][n] for n in NAMES)
        want = FIX._rot(FIX.X, _tip(E, c)) @ _frame(pz) @ FIX._rot(FIX.Z, -twist) @ FIX._rot(FIX.X, -fwd) @ FIX._rot(FIX.Y, -out) \
            @ FIX._rot(FIX.X, -elbow)
        real = (rig.matrix_world @ rig.pose.bones[ARM["sr"][1]].matrix @ E.swing_elbow.inverted()).to_quaternion()
        q = want @ real.inverted()
        if q.w < 0:
            q.negate()
        pb = rig.pose.bones[ARM["sr"][0]]
        m0 = (rig.matrix_world @ pb.matrix).to_quaternion()
        pb.rotation_quaternion = pb.rotation_quaternion @ m0.inverted() @ Quaternion((1, 0, 0, 0)).slerp(q, w) @ m0
        _upd()


def _frame(pz):
    """The chest's turn from the way his body faces, as pose.py makes it."""
    return FIX._rot(FIX.Z, pz["chest_twist"]) @ FIX._rot(FIX.Y, -pz["chest_side"]) @ FIX._rot(FIX.X, pz["chest_lean"])


def _head_spot(E, c, up):
    """The point of him that is `up` metres over the grass when he stands straight: the smooth planned path of his head."""
    chest, twist, side = _chest(E, c)
    q = _xy(E, c)
    v = _frame({"chest_lean": chest, "chest_twist": twist, "chest_side": side}) @ Vector((0, 0, up - E.swing_pivot))
    v = FIX._rot(FIX.Z, YAW) @ FIX._rot(FIX.X, _tip(E, c)) @ (v + Vector((0, 0, E.swing_pivot - 0.75)))
    return Vector((q.x, q.y, E.swing_z + 0.75 - _sp(c, HIPS))) + v


def steve(E, t):
    """(place, yaw, pose, face)"""
    from ep09_new import SF
    from faceplate import MOUTH_DEFAULTS
    from mouths import MOUTHS
    c = clock(t)
    q = _xy(E, c)
    p = Vector((q.x, q.y, E.swing_z))
    chest, twist, side = _chest(E, c)
    pz = {"root_yaw": 0, "chest_lean": chest, "chest_side": side, "chest_twist": twist, "arm_sr": dict(zip(NAMES, _sp(c, LEFT))),
          "arm_sl": dict(zip(NAMES, _join(c, RIGHT_A, RIGHT_Z, _rush(c, 39.45, 39.70, 1.4))))}
    # his head comes from the film's first pose (straight on his chest) to the button; his eyes stay locked on it
    eyes, tgt = _head_spot(E, c, 1.70), DASH._button(E)
    want, down = R._head_to(YAW, eyes, tgt), R._nod_to(eyes, tgt, 0.0)
    turn, pitch = want * _sp(c, TURN), down * _sp(c, BOW)
    look_down = -0.03 * (down - pitch) - 0.5 * ss(39.55, 39.75, c)               # we see his face from below: lower than the sum says
    aim, w = FIX._aim_head(_tip(E, c), twist, side, chest, turn, pitch, 0.15 * side + _sp(c, AWAY)), ss(T0, T0 + 0.15, c)
    pz.update({k: v * w for k, v in aim.items()})
    drop, need, feet = _legs(E, c, q)
    pz.update(feet)
    pz["hips_drop"] = max(drop, need) * R.STEVE_FOOT
    grit = ss(39.46, 39.65, c)
    face = dict(SF["flat"])
    face.update({"bb_tilt": lerp(0.6, 0.85, grit), "bb_raise": -0.18, "both_to": -0.1, "both_tm": -0.1, "m_arch": 0.15,      # the film's
                 "both_px": R._clamp(0.0145 * (want - turn), -0.72, 0.72), "both_py": R._clamp(look_down, -0.42, 0.0)})
    for k, v in MOUTHS["clenched teeth"].items():
        face[k] = lerp(face.get(k, MOUTH_DEFAULTS[k]), v, grit)
    return p, YAW, pz, face


# ------------------------------------------------------------------ the fist on the button
OUT = 5.0                                   # his arm as it lands: straight, sloping down to the fist


def _land(E, c, S, G):
    """(his left arm's (fwd, out, elbow, twist) with the underside of the fist on the button, how far along his way the middle of
    the fist lands), from the shoulder S and the turn G of the chest, both in the world. The arm keeps its length."""
    (s, e, _), k = E.corner_arms["sr"], E.S.holder.scale.x
    lo, hi = E.swing_fist
    a, top = e - s, E.swing_z + TOP - _down(c)
    elbow = 0.0                                 # straight down from the shoulder to the fist: his elbow does not bend backwards
    bend, out = FIX._rot(FIX.X, -elbow), FIX._rot(FIX.Y, -OUT)

    def hang(q):
        return a + bend @ (q - e)
    r = out @ hang(Vector(((lo.x + hi.x) / 2, hi.y, lo.z + 0.5 * (hi.y - lo.y))))                     # the middle of its underside
    rad, alpha, reach = math.hypot(r.y, r.z), math.atan2(-r.y, -r.z), r.length * k
    z = top
    fwd = twist = go = 0.0
    for _ in range(6):
        dy, dz = BTN.y - S.y, z - S.z
        go = math.sqrt(max(0.01, reach * reach - dy * dy - dz * dz))
        v = G.inverted() @ Vector((go, dy, dz)) / k
        whole = math.acos(R._clamp(-v.z / rad, -1.0, 1.0))
        fwd = math.degrees(whole - alpha)
        twist = -R._wrap(math.degrees(math.atan2(v.y, v.x) - math.atan2(-rad * math.sin(whole), r.x)))
        # the lowest it comes over the button, all along the forearm, must be the button's top: no gap, and not inside it
        sh, low = G @ FIX._rot(FIX.Z, -twist) @ FIX._rot(FIX.X, -fwd) @ out, []
        for x in (lo.x, hi.x):
            up_, tip = (S + (sh @ hang(Vector((x, hi.y, h)))) * k for h in (e.z, lo.z))
            low += [_over(up_, tip, edge) for edge in (NEAR, FAR)]
        z += R._clamp(top - min(low), -0.08, 0.08)
    return (fwd, OUT, elbow, twist), S.x + go


def _shoulder(E, c, p, yaw, pz):
    """Where his left shoulder really is in this pose, in the world."""
    from ep09_new import flat, unflat
    from pose import ARM, pose
    sp = flat(E.lib["idle (Benly 2.2)"])
    sp.update(flat(pz))
    pose(E.S.arm, unflat(sp))
    _bend(E, _tip(E, c), _sp(c, LIFT), pz["hips_drop"])
    return p +FIX._rot(FIX.Z, yaw) @ (E.S.arm.matrix_world @ E.S.arm.pose.bones[ARM["sr"][0]].head) * E.S.holder.scale.x


def _over(a, tip, x):
    """The height of the line from a to tip where it passes x (its tip, if it does not get that far)."""
    d = tip.x - a.x
    return a.z + (tip.z - a.z) * (R._clamp((x - a.x) / d, 0.0, 1.0) if d > 1e-3 else 1.0)


# where the pickaxe points and which way its flat side faces, from the way his body faces (his left, his back, up): out behind his
# left shoulder, then upright beyond the fist, its head whole and flat side on to us, as the film's next picture (39.88) has it
TOOL_A, TOOL_Z = [(38.80, (0.60, 0.65, 0.45)), (39.29, (0.62, 0.62, 0.48))], Vector((0.35, -0.05, 0.90))
FLAT_A, FLAT_Z = Vector((0.27, 0.37, -0.89)), Vector((0.77, 0.64, -0.10))
BUTT = 0.12                                 # in the blow the handle slips through his hand until only this much is behind its grip
#                                             (rig units; the fist is 0.4 thick): the end of it is inside the fist


def _grip(E, c, arm, F):
    """The handle turned in his left fist (FIX.grip has just put it back into the film's grip)."""
    fwd, out, elbow, twist = (arm[n] for n in NAMES)
    a = FIX._rot(FIX.Z, -twist) @ FIX._rot(FIX.X, -fwd) @ FIX._rot(FIX.Y, -out) @ FIX._rot(FIX.X, -elbow)

    def frame(d, n):
        d = Vector(d).normalized()
        n = (Vector(n) - d * d.dot(Vector(n))).normalized()
        return Matrix((d, n, d.cross(n))).transposed()
    w = _w_arm(c)
    back = F.inverted()
    want = frame(back @ Vector(_sp(c, TOOL_A)).normalized().lerp(TOOL_Z, w), back @ FLAT_A.lerp(FLAT_Z, w))
    d0 = Vector((0.0, -math.cos(math.radians(25)), math.sin(math.radians(25))))  # as props.hold leaves it: up=25, face=60
    n0 = Quaternion(d0, math.radians(-60)) @ Vector((-1, 0, 0))
    q = (a.to_matrix().transposed() @ want @ frame(d0, n0).transposed()).to_quaternion()
    if q.w < 0:
        q.negate()
    q = Quaternion((1, 0, 0, 0)).slerp(q, ss(T0, 38.84, c))
    fist = Matrix.Translation(E.pick_home[0])
    slip = Matrix.Translation((q @ d0) * (max(0.0, E.swing_butt - BUTT) * w))
    E.pick.matrix_basis = fist @ slip @ q.to_matrix().to_4x4() @ fist.inverted() @ E.pick.matrix_basis


def finish(E, t, p, yaw, pz, face):
    """After alive() and life(): the arm brought down onto the button from where the chest really is, the pickaxe turned in the
    fist, and no blink in the middle of the blow."""
    c = clock(t)
    F, w = FIX._rot(FIX.X, _tip(E, c)) @ _frame(pz), _w_arm(c)
    if w > 0:
        arm, _ = _land(E, c, _shoulder(E, c, p, yaw, pz), FIX._rot(FIX.Z, yaw) @ F)
        pz["arm_sr"] = {n: lerp(pz["arm_sr"][n], v, w) for n, v in zip(NAMES, arm)}
    _grip(E, c, pz["arm_sr"], F)
    face.update({"both_to": -0.1, "both_tm": -0.1, "both_ti": -0.3})


# ------------------------------------------------------------------ the camera
#      in and up with the arm, then a rush in and down with the fist
CAM = [(T0, (2.10, -2.90, 1.30)), (38.94, (2.09, -2.80, 1.45)), (39.32, (2.06, -2.66, 1.56)), (39.58, (1.90, -2.02, 1.46)),
       (39.77, (1.78, -1.66, 1.32)), (39.839, (1.77, -1.63, 1.31))]             # just over the button's top: we see the fist on it
# tipping down as it rises: both feet and the raised fist are in the picture for the step and the stomp
LOOK = [(38.90, (0.32, -0.05, 1.10)), (39.32, (0.26, -0.06, 1.16)), (39.58, (0.48, -0.05, 1.36)), (39.77, (0.78, -0.05, 1.36)),
        (39.839, (0.79, -0.05, 1.35))]


def _cam_at(E, c):
    return Vector(_sp(c, CAM)) + Vector((0, 0, E.swing_base))


def cam(E, t):
    """(location, look-at, lens mm, f-stop, focus, handheld), as movie_ep02._cam returns them"""
    c = clock(t)
    look = Vector(_sp(c, [(T0, tuple(E.swing_look))] + LOOK)) + Vector((0, 0, E.swing_base))
    look.z -= 0.03 * math.exp(-((c - 39.775) / 0.03) ** 2)                       # the one small dip
    return _cam_at(E, c), look, 24, 64.0, None, lerp(0.03, 0.05, ss(39.40, 39.70, c))


def lights(E, t):
    """The key hangs on the camera: eased down as it comes close, so that his face keeps the light it starts with."""
    def dist(c):
        return (_cam_at(E, c) + Vector((0.6, 0.0, 1.6)) - _head_spot(E, c, 1.75)).length
    E.key.data.energy *= (dist(clock(t)) / dist(T0)) ** 2


# ------------------------------------------------------------------ what the film has as the shot begins
FILM = {"chest_lean": -10, "chest_twist": -10, "head_nod": 0, "arm_sr": {"fwd": 150, "out": 8, "elbow": 35},
        "arm_sl": {"fwd": 25, "out": 15, "elbow": 40}, "foot_sl": {"y": 0, "z": 0}}      # over the idle, at yaw 90


def build(E):
    """Measured on the rig: his left forearm at rest, and the film's feet and aim in its first picture."""
    from ep09_new import flat, unflat
    from pose import ARM, FOOT, pose
    bpy, rig, k = R.bpy, E.S.arm, E.S.holder.scale.x
    smash = R.STEVE_SMASH.to_2d()
    E.swing_z = E.ground(smash.x, smash.y)
    E.swing_base = R.gp(E, R.PILLAR + Vector((0.5, 0.5, 0))).z

    def feet():
        m = rig.matrix_world
        return {"foot_" + sd: ((m @ rig.pose.bones[n].head) * k, (m @ rig.pose.bones[n].matrix).to_quaternion()) for sd, n in FOOT.items()}

    def flatwise(yaw, v):
        f, l_ = FIX._axes(yaw)
        return l_ * v.x - f * v.y
    pose(rig, {})
    ref = feet()
    E.swing_pivot = (rig.matrix_world @ rig.pose.bones["Upper_Body"].head).z * k                       # where his back bends
    E.swing_elbow = (rig.matrix_world @ rig.pose.bones[ARM["sr"][1]].matrix).copy()
    elbow, fist = E.corner_arms["sr"][1], E.corner_arms["sr"][2]
    ob = bpy.data.objects["L.Steve_arm"].evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ob.to_mesh()
    pts = [q for q in (ob.matrix_world @ v.co for v in me.vertices) if q.z < elbow.z - 0.15]
    ob.to_mesh_clear()
    if not pts:                                                                  # a plain 4 x 4 pixel arm round the fist
        pts = [fist + Vector((x, y, -0.15)) for x in (-0.2, 0.2) for y in (-0.2, 0.2)]
    E.swing_fist = tuple(Vector([fn(q[i] for q in pts) for i in range(3)]) for fn in (min, max))
    # does the rig follow _bend? The back must turn with the hips and the feet stay; the elbow must go up with the shoulder
    def where():
        return ((rig.matrix_world @ rig.pose.bones["Upper_Body"].matrix).to_quaternion(), rig.matrix_world @ rig.pose.bones[ARM["sr"][1]].head,
                [rig.matrix_world @ rig.pose.bones[n].head for n in FOOT.values()])
    E.swing_hinge = E.swing_lifts = True
    q0, e0, f0 = where()
    _bend(E, 20.0, 0.0, 0.0)
    q1, _, f1 = where()
    off = (q1 @ q0.inverted()).rotation_difference(FIX._rot(FIX.X, 20.0)).angle
    E.swing_hinge = min(off, 2 * math.pi - off) < math.radians(3) and all((u - v).length < 0.02 for u, v in zip(f0, f1))
    pose(rig, {})
    _bend(E, 0.0, 0.1, 0.0)
    E.swing_lifts = ((where()[1] - e0) * k - Vector((0, 0, 0.1))).length < 0.02
    t = R.b("swing")
    sp = flat(E.lib["idle (Benly 2.2)"])
    sp.update(flat(R.life(E, "steve", R.alive(FILM, t, 21), {}, t, 21)))
    pose(rig, unflat(sp))
    E.swing_feet = {}
    f, l_ = FIX._axes(YAW)
    for key, (h, q) in feet().items():
        s, (h0, q0) = (1 if key == "foot_sr" else -1), ref[key]
        spot = smash + flatwise(90.0, h) - l_ * (h0.x - s * 0.125) + f * h0.y
        E.swing_feet[key] = (spot, 90.0 + math.degrees((q @ q0.inverted()).to_euler().z))
    face = R.M.P6._head(E.S.face) * k
    hs = Vector((*(smash + flatwise(90.0, face)), E.swing_z + face.z - E.swing_base))
    E.swing_look = Vector((1.0, 0.0, 1.05)).lerp(hs, 0.45) + Vector((0, 0, 0.2))                       # as _cam aims the film's shot
    # how much further forward he has to come for the fist to land on the middle of the button, as far as his chest stays clear
    # of the stone's edge and his front knee of its side
    E.swing_shift = 0.0

    def at(c):
        t = R.b("swing") + c - T0
        p, yaw, pz, _ = steve(E, t)
        pz = R.life(E, "steve", R.alive(pz, t, 21), {}, t, 21)
        turn = FIX._rot(FIX.Z, yaw)
        S = _shoulder(E, c, p, yaw, pz)
        waist = p + turn @ (rig.matrix_world @ rig.pose.bones["Upper_Body"].head) * k
        return p, S, waist, turn @ FIX._rot(FIX.X, _tip(E, c)) @ _frame(pz)
    p, S, waist, G = at(HIT)
    _, x = _land(E, HIT, S, G)
    p, S, waist, G = at(39.80)                                                   # folded deepest: the front of his chest where it
    axis, ahead = G @ Vector((0, 0, 1)), -9.0                                    # passes the height of the stone's edge
    for side in (-0.25, 0.25):
        edge = waist + G @ Vector((side, -0.125, 0))
        ahead = max(ahead, (edge + axis * max(0.0, (E.swing_base + 1.0 - edge.z) / axis.z)).x)
    E.swing_room = 0.5 - 0.015 - ahead
    E.swing_shift = min(max(0.0, BTN.x - x), E.swing_room, 0.14 - p.x)           # (the last: his front knee)
    E.swing_butt = -min((v.co.x + v.co.z) / math.sqrt(2) for v in E.pick.data.vertices)


# ------------------------------------------------------------------ checking (no render)
def report(E, near=0.05):
    """Every frame of the shot (EP2_SWINGCHECK=1 with the usual command line): what of him or the pickaxe is closer than `near`
    metres to the stone or the button, the pickaxe against his head and body (negative: inside), his soles and where his feet are,
    where the legs' reach takes over from HIPS, and the fist's underside over the button's top."""
    from pose import ARM, FOOT
    bpy = R.bpy
    print("SWING starts from feet", {k: (tuple(round(x, 3) for x in p), round(y, 1)) for k, (p, y) in E.swing_feet.items()},
          "aim", tuple(round(x, 3) for x in E.swing_look), "fist", [tuple(round(x, 3) for x in v) for v in E.swing_fist], f"his back bends at {E.swing_pivot:.3f}, shift {E.swing_shift:.3f} of {E.swing_room:.3f}",
          f"butt {E.swing_butt:.3f} bends at the hips {E.swing_hinge} lifts the shoulder {E.swing_lifts}", flush=True)
    for i in range(math.ceil(R.b("swing") * R.FPS), math.ceil(R.smash_at() * R.FPS)):
        t = E.frame_t = i / R.FPS
        R.apply(E, t)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        hold, pts = E.S.holder.matrix_world, {}
        rig = hold @ E.S.arm.matrix_world
        bones = E.S.arm.pose.bones
        for o in E.S.rig.all_objects:
            if o.type == "MESH" and not o.hide_render:
                ev = o.evaluated_get(dg)
                me = ev.to_mesh()
                pts[o.name] = [hold @ (ev.matrix_world @ v.co) for v in me.vertices]
                ev.to_mesh_clear()
        close, lo, hi = [], *E.swing_fist
        # his left forearm as a solid, from the real elbow bone: its corners alone would miss a cheek in the middle of it
        m = rig @ bones[ARM["sr"][1]].matrix @ E.swing_elbow.inverted()
        g = [i / 8 for i in range(9)]
        top = E.corner_arms["sr"][1].z
        pts["forearm"] = [m @ Vector((lerp(lo.x, hi.x, a), lerp(lo.y, hi.y, b_), lerp(lo.z, top, d))) for a in g for b_ in g for d in g]
        for who, ob, half in (("stone", E.pillar, (0.5, 0.5, 0.5)), ("button", E.button, (0.21, 0.21, 0.08))):
            inv = ob.matrix_world.inverted()
            for name, vs in pts.items():
                best = min((max(abs(a) - h for a, h in zip(inv @ v, half)) for v in vs), default=9.0)
                if best < near:
                    close.append((round(best, 3), name, who))
        for name, bone in (("Head_NoDeform", "Head"), ("Body", "Upper_Body")):
            m = rig @ bones[bone].matrix
            inv, k = m.inverted(), m.to_scale().x
            box = [inv @ v for v in pts.get(name, [])]
            if not box:
                continue
            lo, hi = ([fn(v[j] for v in box) for j in range(3)] for fn in (min, max))
            for what in (E.pick.name, "forearm", "R.steve_arm") if name == "Head_NoDeform" else (E.pick.name,):
                best = min(max(max(lo[j] - q[j], q[j] - hi[j]) for j in range(3)) for q in (inv @ v for v in pts[what])) * k
                if best < near:
                    close.append((round(best, 3), what, name))
        # the fist from the real elbow bone, not from the sum in _land
        lo, hi = E.swing_fist
        m = rig @ bones[ARM["sr"][1]].matrix @ E.swing_elbow.inverted()
        ends = [[m @ Vector((x, hi.y, z)) for z in (E.corner_arms["sr"][1].z, lo.z)] for x in (lo.x, hi.x)]
        gap = min(_over(a, tip, x) for a, tip in ends for x in (NEAR, FAR)) - (E.button.location.z + 0.08)
        tip = (ends[0][1] + ends[1][1]) / 2
        mid = m @ Vector(((lo.x + hi.x) / 2, hi.y, lo.z + 0.5 * (hi.y - lo.y)))
        under = mid.z - (E.button.location.z + 0.08)
        right, left = (min((v.z for v in pts.get(n, [])), default=99.0) - E.swing_z for n in ("R.leg", "L.Leg"))
        at = {sd: tuple(round(x, 3) for x in (rig @ bones[n].head).to_2d()) for sd, n in FOOT.items()}
        c = clock(t)
        drop, need, _ = _legs(E, c, _xy(E, c))
        print(f"SWING {t:.3f} soles right {right:+.3f} left {left:+.3f} feet", at, f"fist tip ({tip.x:.2f}, {tip.y:.2f}, {tip.z - E.swing_z:.2f})",
              f"on the button: forearm {gap:+.3f}, middle of the fist {under:+.3f} at ({mid.x:.2f}, {mid.y:.2f})" if c >= HIT else "", f"REACH +{need - drop:.3f}" if need > drop else "", close, flush=True)
