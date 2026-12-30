"""Episode 2, 38.54-39.84 s (the shot 'swing'): Steve smashes the button.

One chain of quick actions, never a held pose: his left foot snaps back and takes his weight (down at 38.79), the left fist goes
up behind his head, the right knee comes up and stomps (39.29), then hips, chest and arm go one after the other and the fist
lands on the button at 39.75 and presses it down. The camera creeps in and rises with the arm, then rushes in and sinks with it.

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
BTN = Vector((1.0, 0.04))                   # where across it the fist lands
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
    return _rush(c, 39.40, 39.66, 1.5)


def _w_chest(c):
    return _rush(c, 39.47, 39.74, 1.6)


def _w_arm(c):
    return _rush(c, 39.58, HIT, 2.0)


HIPS_X_A = [(T0, -0.05), (38.85, -0.16), (39.08, -0.15), (39.29, -0.12), (39.42, -0.13)]
HIPS_X_Z = [(39.66, 0.045), (39.80, 0.06), (39.839, 0.055)]
# how far down: onto the back leg, up with the knee, into the stomp, up into the blow, down through it
HIPS = [(T0, 0.0873), (38.67, 0.075), (38.86, 0.155), (39.08, 0.10), (39.27, 0.105), (39.36, 0.16), (39.50, 0.13), (39.64, 0.08),
        (39.75, 0.10), (39.80, 0.128), (39.839, 0.12)]
CHEST_A = [(T0, -10), (38.67, -7), (38.86, -14), (39.08, -11), (39.28, -15), (39.35, -13), (39.47, -17)]
CHEST_Z = [(HIT, 24), (39.80, 31), (39.839, 29)]
TWIST_A = [(T0, -10), (38.86, 14), (39.08, 12), (39.29, 18), (39.47, 20)]                               # + his left shoulder back
TWIST_Z = [(39.74, -12), (39.80, -14), (39.839, -13)]
SIDE_A = [(T0, 0), (38.86, -3), (39.08, -2), (39.47, -4)]                                               # + is to his right
SIDE_Z = [(HIT, 8), (39.80, 9), (39.839, 8)]
#         fwd, out, elbow, twist. His left arm: up behind his head, cocked further, lagging as the chest leaves;
#         where it lands is solved (_land)
LEFT = [(T0, (150, 8, 35, -8)), (38.66, (161, 13, 26, -4)), (38.80, (170, 16, 27, 0)), (39.06, (173, 16, 33, 0)), (39.29, (179, 16, 37, 0)),
        (39.38, (176, 15, 36, 0)), (39.52, (187, 15, 43, 0)), (39.62, (190, 14, 45, 0))]
#         his right arm: reaching for the button, ripped back past the stone's corner
RIGHT_A = [(T0, (25, 15, 40, -8)), (38.70, (48, 16, 30, -6)), (38.86, (66, 16, 16, 0)), (39.08, (60, 16, 24, 0)), (39.29, (68, 16, 14, 0)),
           (39.44, (64, 20, 18, 0)), (39.56, (64, 30, 20, 0))]
RIGHT_Z = [(39.70, (-30, 28, 38, 0)), (39.79, (-36, 26, 44, 0)), (39.839, (-33, 26, 41, 0))]
TURN = [(T0, 0.15), (38.80, 0.2), (39.47, 0.2), (39.75, 0.3)]     # how much of the way to the button his head turns; the eyes do the rest


# ------------------------------------------------------------------ the feet
#      lift, down, how high, how late it peaks
STEP_L = (38.545, 38.79, 0.12, 0.9)
STEP_R = (38.95, 39.29, 0.26, 1.25)         # the knee up, then the stomp
BACK, FRONT = Vector((-0.36, 0.06)), Vector((0.18, -0.26))
HEEL, TOE = 22.0, 0.13                      # the back heel comes up over the toe, which stays


def _feet(E, c):
    """{foot: (where, how high in metres, its yaw, its pitch, side)}"""
    out = {}
    for key, s, step, to, yaw1 in (("foot_sr", 1, STEP_L, BACK, 100.0), ("foot_sl", -1, STEP_R, FRONT, 82.0)):
        a, d, high, late = step
        spot, yaw0 = E.swing_feet[key]
        u = min(1.0, max(0.0, (c - a) / (d - a)))
        up = math.sin(math.pi * u ** late) if 0 < u < 1 else 0.0
        z, pitch = high * up, lerp(-24, 14, u) * up
        if s > 0:
            w = ss(39.50, 39.73, c)
            z += TOE * math.sin(math.radians(HEEL * w))
            pitch -= HEEL * w
        out[key] = (spot.lerp(to, u * u * (3 - 2 * u)), z, lerp(yaw0, yaw1, u * u * (3 - 2 * u)), pitch, s)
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
def _xy(c):
    return Vector((_join(c, HIPS_X_A, HIPS_X_Z, _w_hips(c)), R.STEVE_SMASH.y))


def _chest(c):
    w = _w_chest(c)
    return _join(c, CHEST_A, CHEST_Z, w), _join(c, TWIST_A, TWIST_Z, w), _join(c, SIDE_A, SIDE_Z, w)


def _frame(pz):
    """The chest's turn from the way his body faces, as pose.py makes it."""
    return FIX._rot(FIX.Z, pz["chest_twist"]) @ FIX._rot(FIX.Y, -pz["chest_side"]) @ FIX._rot(FIX.X, pz["chest_lean"])


def _head_spot(E, c, up):
    """A point `up` metres over his waist along his back: the smooth planned path of his head."""
    chest, twist, side = _chest(c)
    q = _xy(c)
    v = FIX._rot(FIX.Z, YAW) @ _frame({"chest_lean": chest, "chest_twist": twist, "chest_side": side}) @ Vector((0, 0, up))
    return Vector((q.x, q.y, E.swing_z + 0.75 - _sp(c, HIPS))) + v


def steve(E, t):
    """(place, yaw, pose, face)"""
    from ep09_new import SF
    from faceplate import MOUTH_DEFAULTS
    from mouths import MOUTHS
    c = clock(t)
    q = _xy(c)
    p = Vector((q.x, q.y, E.swing_z))
    chest, twist, side = _chest(c)
    pz = {"root_yaw": 0, "chest_lean": chest, "chest_side": side, "chest_twist": twist, "arm_sr": dict(zip(NAMES, _sp(c, LEFT))),
          "arm_sl": dict(zip(NAMES, _join(c, RIGHT_A, RIGHT_Z, _rush(c, 39.45, 39.70, 1.4))))}
    # his head comes from the film's first pose (straight on his chest) to the button; his eyes stay locked on it
    eyes, tgt = _head_spot(E, c, 0.95), DASH._button(E)
    want, down = R._head_to(YAW, eyes, tgt), R._nod_to(eyes, tgt, 0.0)
    turn, pitch = want * _sp(c, TURN), 0.8 * down
    aim, w = FIX._aim_head(0, twist, side, chest, turn, pitch, 0.4 * side), ss(T0, T0 + 0.15, c)
    pz.update({k: v * w for k, v in aim.items()})
    drop, need, feet = _legs(E, c, q)
    pz.update(feet)
    pz["hips_drop"] = max(drop, need) * R.STEVE_FOOT
    grit = ss(39.46, 39.65, c)
    face = dict(SF["flat"])
    face.update({"bb_tilt": lerp(0.6, 0.85, grit), "bb_raise": -0.18, "both_to": -0.1, "both_tm": -0.1, "m_arch": 0.15,      # the film's
                 "both_px": R._clamp(0.0145 * (want - turn), -0.55, 0.55), "both_py": R._clamp(-0.0145 * (down - pitch), -0.25, 0.0)})
    for k, v in MOUTHS["clenched teeth"].items():
        face[k] = lerp(face.get(k, MOUTH_DEFAULTS[k]), v, grit)
    return p, YAW, pz, face


# ------------------------------------------------------------------ the fist on the button
OUT, ELBOW = 5.0, 2.0                      # his arm as it lands: nearly straight


def _land(E, c, S, G):
    """His left arm's (fwd, out, elbow, twist) with the underside of the fist on the button, from the shoulder S and the turn G
    of the chest, both in the world. The arm keeps its length; it lands as far across the button as it reaches."""
    (s, e, _), k = E.corner_arms["sr"], E.S.holder.scale.x
    lo, hi = E.swing_fist
    a, bend, out = e - s, FIX._rot(FIX.X, -ELBOW), FIX._rot(FIX.Y, -OUT)

    def hang(q):
        return a + bend @ (q - e)
    r = out @ hang(Vector(((lo.x + hi.x) / 2, hi.y, lo.z + 0.5 * (hi.y - lo.y))))                     # the middle of its underside
    rad, alpha, reach = math.hypot(r.y, r.z), math.atan2(-r.y, -r.z), r.length * k
    top = E.swing_z + TOP - _down(c)
    z = top
    fwd = twist = 0.0
    for _ in range(6):
        dy, dz = BTN.y - S.y, z - S.z
        v = G.inverted() @ Vector((math.sqrt(max(0.01, reach * reach - dy * dy - dz * dz)), dy, dz)) / k
        whole = math.acos(R._clamp(-v.z / rad, -1.0, 1.0))
        fwd = math.degrees(whole - alpha)
        twist = -R._wrap(math.degrees(math.atan2(v.y, v.x) - math.atan2(-rad * math.sin(whole), r.x)))
        # the lowest it comes over the button, all along the forearm, must be the button's top: no gap, and not inside it
        sh, low = G @ FIX._rot(FIX.Z, -twist) @ FIX._rot(FIX.X, -fwd) @ out, []
        for x in (lo.x, hi.x):
            up_, tip = (S + (sh @ hang(Vector((x, hi.y, h)))) * k for h in (e.z, lo.z))
            low += [_over(up_, tip, edge) for edge in (NEAR, FAR)]
        z += R._clamp(top - min(low), -0.08, 0.08)
    return fwd, OUT, ELBOW, twist


def _over(a, tip, x):
    """The height of the line from a to tip where it passes x (its tip, if it does not get that far)."""
    d = tip.x - a.x
    return a.z + (tip.z - a.z) * (R._clamp((x - a.x) / d, 0.0, 1.0) if d > 1e-3 else 1.0)


# where the pickaxe points and which way its flat side faces, from the way his body faces (his left, his back, up): out behind his
# left shoulder, then away to his left, so that its head stays clear of his face and its butt of the button
TOOL_A, TOOL_Z = [(38.80, (0.60, 0.65, 0.45)), (39.29, (0.65, 0.70, 0.30))], Vector((0.95, -0.10, 0.27))
FLAT_A, FLAT_Z = Vector((0.27, 0.37, -0.89)), Vector((0.0, 0.80, -0.60))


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
    E.pick.matrix_basis = fist @ q.to_matrix().to_4x4() @ fist.inverted() @ E.pick.matrix_basis


def finish(E, t, p, yaw, pz, face):
    """After alive() and life(): the arm brought down onto the button from where the chest really is, the pickaxe turned in the
    fist, and no blink in the middle of the blow."""
    c = clock(t)
    F, w = _frame(pz), _w_arm(c)
    if w > 0:
        from ep09_new import flat, unflat
        from pose import ARM, pose
        sp = flat(E.lib["idle (Benly 2.2)"])
        sp.update(flat(pz))
        pose(E.S.arm, unflat(sp))
        turn = FIX._rot(FIX.Z, yaw)
        S = p + turn @ (E.S.arm.matrix_world @ E.S.arm.pose.bones[ARM["sr"][0]].head) * E.S.holder.scale.x
        pz["arm_sr"] = {n: lerp(pz["arm_sr"][n], v, w) for n, v in zip(NAMES, _land(E, c, S, turn @ F))}
    _grip(E, c, pz["arm_sr"], F)
    face.update({"both_to": -0.1, "both_tm": -0.1, "both_ti": -0.3})


# ------------------------------------------------------------------ the camera
#      in and up with the arm, then a rush in and down with the fist
CAM = [(T0, (2.10, -2.90, 1.30)), (38.90, (2.08, -2.66, 1.40)), (39.29, (2.00, -2.34, 1.44)), (39.58, (1.88, -1.92, 1.38)),
       (39.77, (1.72, -1.50, 1.22)), (39.839, (1.71, -1.47, 1.21))]
LOOK = [(38.90, (0.44, -0.05, 1.55)), (39.29, (0.42, -0.05, 1.52)), (39.58, (0.52, -0.04, 1.46)), (39.77, (0.74, -0.03, 1.26)),
        (39.839, (0.75, -0.03, 1.25))]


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
        return (_cam_at(E, c) + Vector((0.6, 0.0, 1.6)) - _head_spot(E, c, 1.0)).length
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
    E.swing_elbow = (rig.matrix_world @ rig.pose.bones[ARM["sr"][1]].matrix).copy()
    elbow, fist = E.corner_arms["sr"][1], E.corner_arms["sr"][2]
    ob = bpy.data.objects["L.Steve_arm"].evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ob.to_mesh()
    pts = [q for q in (ob.matrix_world @ v.co for v in me.vertices) if q.z < elbow.z - 0.15]
    ob.to_mesh_clear()
    if not pts:                                                                  # a plain 4 x 4 pixel arm round the fist
        pts = [fist + Vector((x, y, -0.15)) for x in (-0.2, 0.2) for y in (-0.2, 0.2)]
    E.swing_fist = tuple(Vector([fn(q[i] for q in pts) for i in range(3)]) for fn in (min, max))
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


# ------------------------------------------------------------------ checking (no render)
def report(E, near=0.05):
    """Every frame of the shot (EP2_SWINGCHECK=1 with the usual command line): what of him or the pickaxe is closer than `near`
    metres to the stone or the button, the pickaxe against his head and body (negative: inside), his soles and where his feet are,
    where the legs' reach takes over from HIPS, and the fist's underside over the button's top."""
    from pose import ARM, FOOT
    bpy = R.bpy
    print("SWING starts from feet", {k: (tuple(round(x, 3) for x in p), round(y, 1)) for k, (p, y) in E.swing_feet.items()},
          "aim", tuple(round(x, 3) for x in E.swing_look), "fist", [tuple(round(x, 3) for x in v) for v in E.swing_fist], flush=True)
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
        close = []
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
            for what in (E.pick.name, "L.Steve_arm", "R.steve_arm") if name == "Head_NoDeform" else (E.pick.name,):
                best = min(max(max(lo[j] - q[j], q[j] - hi[j]) for j in range(3)) for q in (inv @ v for v in pts[what])) * k
                if best < near:
                    close.append((round(best, 3), what, name))
        # the fist from the real elbow bone, not from the sum in _land
        lo, hi = E.swing_fist
        m = rig @ bones[ARM["sr"][1]].matrix @ E.swing_elbow.inverted()
        ends = [[m @ Vector((x, hi.y, z)) for z in (E.corner_arms["sr"][1].z, lo.z)] for x in (lo.x, hi.x)]
        gap = min(_over(a, tip, x) for a, tip in ends for x in (NEAR, FAR)) - (E.button.location.z + 0.08)
        tip = (ends[0][1] + ends[1][1]) / 2
        right, left = (min((v.z for v in pts.get(n, [])), default=99.0) - E.swing_z for n in ("R.leg", "L.Leg"))
        at = {sd: tuple(round(x, 3) for x in (rig @ bones[n].head).to_2d()) for sd, n in FOOT.items()}
        c = clock(t)
        drop, need, _ = _legs(E, c, _xy(c))
        print(f"SWING {t:.3f} soles right {right:+.3f} left {left:+.3f} feet", at, f"fist tip ({tip.x:.2f}, {tip.y:.2f}, {tip.z - E.swing_z:.2f})",
              f"over the button {gap:+.3f}" if c >= HIT else "", f"REACH +{need - drop:.3f}" if need > drop else "", close, flush=True)
