"""Episode 2, 39.84-40.74 s (the shot 'shatter'): the button bursts under Steve's fist, at true speed.

It goes straight on from the swing (fix_ep02_0385_c917, SWING): the fist crashes through the button onto the bare stone, the
nine red pieces are out of the picture in a third of a second, he folds over his arm, then shoves himself up off the stone while
the portal answers behind him. The camera is knocked back by the blow, drives in on his face and rises with him; it never stands.

Only while `on` is true, from cut to cut: from the beat 'suck' on everything is the film's again, the pieces too. The zombies,
the portal, the sound and the recorded gait keep the film's own state. Everything is a pure function of the time.
"""
import math

from mathutils import Matrix, Quaternion, Vector

import fix_ep02_0215_64ef as FIX
import fix_ep02_0368_108f as DASH
import fix_ep02_0385_c917 as SWING
from ep10_entrance import lerp, ss

R = None                                    # the movie_ep02 module (it sets this when it has loaded)

T0 = 39.739                                 # the beat 'smash', which the times below are written against
GO = 39.839                                 # the button breaks (smash_at): the first moment of the shot
PIN = 39.875                                # from here the fist stays on one spot of the stone
LET, UP = 40.28, 40.70                      # he shoves himself up
YAW = SWING.YAW                             # the film's 90 and the idle's -14
_sp, _rot, X, Y, Z, NAMES = DASH._sp, FIX._rot, FIX.X, FIX.Y, FIX.Z, SWING.NAMES


def clock(t):
    return t - R.b("smash") + T0


def on(E, t):
    return R.smash_at() <= t < R.b("suck") and not getattr(E, "film", False) and not getattr(E, "gait_recording", False)


def _q():
    """(the last moment of the swing, the same on SWING's clock)"""
    q = R.smash_at() - 1e-4
    return q, SWING.clock(q)


def _rise(c):
    return ss(LET, UP, c)


def _let(c):
    return ss(LET, 40.42, c)                                                     # the hand leaves before the body


# ------------------------------------------------------------------ the pieces
#      which way (degrees, 0 = +x, 90 = +y), sideways m/s, up m/s; the smallest piece first. The low ones go past the stone's edges,
#      the high ones out of the top. None towards Steve (180), the lens (-64 to -69) or the oak's trunk (x > 2, y > 0)
WAYS = [(-100, 4.6, 0.6), (-112, 5.0, 0.7), (86, 2.0, 7.4), (-12, 1.5, 5.6), (-33, 4.8, 1.2), (106, 2.0, 7.9), (62, 5.0, 0.8),
        (-38, 1.3, 6.0), (-22, 4.2, 1.7)]
START, OVER = 0.25, 0.08                    # from the button's centre: outside the fist; and over the stone


def shards(E, t):
    dt = max(0.0, t - R.smash_at())
    for ob, p0, v, w, land in E.shat_bits:
        d = min(dt, land)
        ob.location = R.T._ballistic(p0, v, d)
        ob.rotation_euler = tuple(1.5 * w * d)


def _build_shards(E):
    mid = R.gp(E, R.PILLAR + Vector((0.5, 0.5, 0))) + Vector((0, 0, 1.0 + OVER))
    E.shat_bits = []
    for (ob, _, w, s), (way, side, up) in zip(sorted(E.button_shards, key=lambda x: x[3]), WAYS):
        a = math.radians(way)
        d = Vector((math.cos(a), math.sin(a), 0))
        p0, v, land = mid + d * START, d * side + Vector((0, 0, up)), 0.5
        for _ in range(4):
            at = R.T._ballistic(p0, v, land)
            land = R.T._land_time(p0, v, E.ground(at.x, at.y) + s / 2)
        E.shat_bits.append((ob, p0, v, w, land))


# ------------------------------------------------------------------ the body, on top of where the swing leaves it
LEAN = [(GO, 0.0), (39.90, 5.0), (40.02, 2.0), (40.25, 3.0)]                    # thrown on after the fist, a small rebound, his weight
WHIP = [(GO, 0.0), (39.93, 3.0), (40.05, 0.0), (40.25, 1.5)]                    # his head goes a little further
LAG = 0.03
HIPS = [(GO, 0.0), (39.90, 0.03), (40.02, 0.005), (40.25, 0.02)]                # deeper than the swing's last, metres
DOWN = 40.00                                # the back foot is flat on the grass
STEP = (40.42, 40.64, 0.05)                 # the front foot's one small step: lift, down, how high


def _feet(E, c):
    """{foot: (where, how high in metres, its yaw, its pitch, side)}"""
    last = SWING._feet(E, _q()[1])
    pos, z, yaw, pitch, s = last["foot_sr"]
    spot, fyaw = E.shat_feet["foot_sr"]
    u = min(1.0, max(0.0, (c - GO) / (DOWN - GO)))
    w, tip = u * u * (3 - 2 * u), pitch * (1 - u)
    air = z - SWING.TOE * math.sin(math.radians(abs(pitch)))
    out = {"foot_sr": (pos.lerp(spot, w), SWING.TOE * math.sin(math.radians(abs(tip))) + air * (1 - u * u), lerp(yaw, fyaw, w), tip, s)}
    pos, z, yaw, pitch, s = last["foot_sl"]
    spot, fyaw = E.shat_feet["foot_sl"]
    u = min(1.0, max(0.0, (c - STEP[0]) / (STEP[1] - STEP[0])))
    w, up = u * u * (3 - 2 * u), math.sin(math.pi * u)
    out["foot_sl"] = (pos.lerp(spot, w), z * (1 - w) + STEP[2] * up, lerp(yaw, fyaw, w), lerp(-10, 8, u) * up, s)
    return out


def _legs(E, c, p):
    """(the legs' own need for the hips to be down, metres; {foot: its place under the hip}), as SWING._legs"""
    f, l_ = FIX._axes(YAW)
    k_ = R.STEVE_FOOT
    need, feet = -9.0, {}
    for key, (pos, up, fyaw, pitch, s) in _feet(E, c).items():
        rel = pos - p.to_2d()
        x, y = rel.dot(l_) - s * 0.125, -rel.dot(f)
        need = max(need, 0.75 - math.sqrt(max(0.1, 0.745 ** 2 - x * x - y * y)) - up)     # his legs always reach the grass
        feet[key] = {"x": x * k_, "y": y * k_, "z": up * k_, "yaw": R._clamp(R._wrap(fyaw - YAW), -35, 35), "pitch": pitch}
    return need, feet


def _folded(E, c, dx):
    """(place, pose) of him bent over the stone, moved dx along x"""
    p, _, pz, _ = SWING.steve(E, _q()[0])
    p = p + Vector((dx, 0, 0))
    lean = _sp(c, LEAN) * E.shat_lean
    pz["chest_lean"] += lean
    pz["head_nod"] += _sp(c - LAG, LEAN) * E.shat_lean - lean + _sp(c, WHIP)
    need, feet = _legs(E, c, p)
    pz.update(feet)
    pz["hips_drop"] = max(pz["hips_drop"] + _sp(c, HIPS) * R.STEVE_FOOT, need * R.STEVE_FOOT)
    return p, pz


def _live(E, pz, t):
    """The breathing and swaying steve() adds afterwards."""
    return R.life(E, "steve", R.alive(pz, t, 21), {}, t, 21)


def _bent(E, c):
    """(how far he bends at the hips, how far his left shoulder is pulled up): the swing's, let go as he rises"""
    cq, w = _q()[1], 1 - _rise(c)
    return SWING._tip(E, cq) * w, _sp(cq, SWING.LIFT) * w


def _body(pz, tip):
    """The chest's turn from the way he faces."""
    return _rot(X, tip) @ SWING._frame(pz)


def _shoulder(E, c, p, pz):
    """Where his left shoulder really is in this pose, in the world (as SWING._shoulder)."""
    from ep09_new import flat, unflat
    from pose import ARM, pose
    sp = flat(E.lib["idle (Benly 2.2)"])
    sp.update(flat(pz))
    pose(E.S.arm, unflat(sp))
    SWING._bend(E, *_bent(E, c), pz["hips_drop"])
    return p + _rot(Z, YAW) @ (E.S.arm.matrix_world @ E.S.arm.pose.bones[ARM["sr"][0]].head) * E.S.holder.scale.x


def _pinned(E, t):
    """How far he has to be moved for his fist to stay on its one spot of the stone, however he leans."""
    c = min(clock(t), LET)
    if c <= PIN:
        return 0.0
    t, dx = R.b("smash") + c - T0, 0.0
    for _ in range(2):
        p, pz = _folded(E, c, dx)
        pz = _live(E, pz, t)
        dx += E.shat_x - _land(E, c, _shoulder(E, c, p, pz), _rot(Z, YAW) @ _body(pz, _bent(E, c)[0]))[1]
    return dx


def _face(c, face):
    from ep09_new import SF
    from faceplate import EYE_DEFAULTS, MOUTH_DEFAULTS
    base = {**MOUTH_DEFAULTS, **{f"both_{k}": v for k, v in EYE_DEFAULTS.items()}}
    base.update({k: 0.0 for k in (*face, *SF["stunned"]) if k.startswith("bb_")})
    return R.mix_face({**base, **face}, {**base, **SF["stunned"]}, ss(40.50, 40.72, c))


def steve(E, t):
    """(place, yaw, pose, face)"""
    c = clock(t)
    r = _rise(c)
    p, pz = _folded(E, c, _pinned(E, t))
    if r > 0:
        p = p.lerp(R.gp(E, R.STEVE_SMASH), r)
        arm, drop = pz["arm_sr"], pz["hips_drop"]
        pz = R.mix_pose({k: v for k, v in pz.items() if k not in ("arm_sr", "foot_sl", "foot_sr")}, E.shat_film, r)
        need, feet = _legs(E, c, p)
        pz.update(feet)
        pz["arm_sr"], pz["hips_drop"] = arm, max(lerp(drop, E.shat_film["hips_drop"], r), need * R.STEVE_FOOT)
    return p, YAW, pz, _face(c, SWING.steve(E, _q()[0])[3])


# ------------------------------------------------------------------ his left arm: the fist on the stone, then off it
NEAR, FAR = 0.5, 1.5                        # the stone's edges, along his way
#         the hand's way back, in the world: how far his upper arm is up from hanging, out, the elbow's bend, which way it points.
#         Nearly straight it lifts off the stone; as he straightens up it folds and comes back over the edge; only then it sinks
HANG = [(40.34, (74, 5, 8, 77)), (40.42, (72, 5, 18, 78)), (40.50, (66, 6, 42, 79)), (40.583, (58, 6, 66, 80)), (40.625, (45, 8, 86, 80)),
        (40.667, (26, 9, 96, 80)), (40.708, (12, 10, 62, 80)), (40.739, (10, 10, 46, 80))]


def _top(E, c):
    """What the fist rests on: from the pressed button's top through it, onto the stone."""
    return lerp(E.swing_z + SWING.TOP - SWING._down(_q()[1]), E.swing_base + 1.0, min(1.0, max(0.0, (c - GO) / 0.03)))


def _land(E, c, S, G):
    """SWING._land, with the stone's edges and height: (his left arm's angles, where along x the middle of the fist is)."""
    (s, e, _), k = E.corner_arms["sr"], E.S.holder.scale.x
    lo, hi = E.swing_fist
    a, top, out = e - s, _top(E, c), _rot(Y, -SWING.OUT)
    r = out @ (a + Vector(((lo.x + hi.x) / 2, hi.y, lo.z + 0.5 * (hi.y - lo.y))) - e)
    rad, alpha, reach = math.hypot(r.y, r.z), math.atan2(-r.y, -r.z), r.length * k
    z, fwd, twist, go = top, 0.0, 0.0, 0.0
    for _ in range(6):
        dy, dz = SWING.BTN.y - S.y, z - S.z
        go = math.sqrt(max(0.01, reach * reach - dy * dy - dz * dz))
        v = G.inverted() @ Vector((go, dy, dz)) / k
        whole = math.acos(R._clamp(-v.z / rad, -1.0, 1.0))
        fwd = math.degrees(whole - alpha)
        twist = -R._wrap(math.degrees(math.atan2(v.y, v.x) - math.atan2(-rad * math.sin(whole), r.x)))
        sh, low = G @ _rot(Z, -twist) @ _rot(X, -fwd) @ out, []
        for x in (lo.x, hi.x):
            up_, tip = (S + (sh @ (a + Vector((x, hi.y, h)) - e)) * k for h in (e.z, lo.z))
            low += [SWING._over(up_, tip, edge) for edge in (NEAR, FAR)]
        z += R._clamp(top - min(low), -0.08, 0.08)
    return (fwd, SWING.OUT, 0.0, twist), S.x + go


def _turn(arm):
    """The upper arm's turn on the chest, as pose.py makes it."""
    fwd, out, _, twist = arm
    return _rot(Z, -twist) @ _rot(X, -fwd) @ _rot(Y, -out)


# where the pickaxe points (his left, his back, up): as the swing leaves it, then forward and out, away from his face, until the end
TOOL = [(LET, tuple(SWING.TOOL_Z)), (40.50, (0.42, -0.35, 0.84)), (40.739, (0.30, -0.50, 0.81))]


def _grip(E, c, arm, F):
    """SWING._grip as the blow leaves it: the handle turned in his fist to where TOOL points."""
    a = _turn(arm) @ _rot(X, -arm[2])

    def frame(d, n):
        d = Vector(d).normalized()
        n = (Vector(n) - d * d.dot(Vector(n))).normalized()
        return Matrix((d, n, d.cross(n))).transposed()
    back = F.inverted()
    want = frame(back @ Vector(_sp(c, TOOL)), back @ SWING.FLAT_Z)
    d0 = Vector((0.0, -math.cos(math.radians(25)), math.sin(math.radians(25))))  # as props.hold leaves it: up=25, face=60
    n0 = Quaternion(d0, math.radians(-60)) @ Vector((-1, 0, 0))
    q = (a.to_matrix().transposed() @ want @ frame(d0, n0).transposed()).to_quaternion()
    fist = Matrix.Translation(E.pick_home[0])
    slip = Matrix.Translation((q @ d0) * max(0.0, E.swing_butt - SWING.BUTT))
    E.pick.matrix_basis = fist @ slip @ q.to_matrix().to_4x4() @ fist.inverted() @ E.pick.matrix_basis


def finish(E, t, p, yaw, pz, face):
    """After alive() and life(): the arm from where the chest really is, the pickaxe in the fist, and no blink."""
    c = clock(t)
    F, ra = _body(pz, _bent(E, c)[0]), _let(c)
    G, arm = _rot(Z, yaw) @ F, None
    if ra < 1:
        arm, _ = _land(E, c, _shoulder(E, c, p, pz), G)
    if ra > 0:
        up, out, elbow, way = _sp(c, HANG)
        q = _rot(Z, way) @ _rot(X, -up) @ _rot(Y, -out)
        if arm:
            q, elbow = (G @ _turn(arm)).slerp(q, ra), lerp(arm[2], elbow, ra)
        e = (G.inverted() @ q).to_euler("YXZ")
        arm = (-math.degrees(e.x), -math.degrees(e.y), elbow, -math.degrees(e.z))
    pz["arm_sr"] = dict(zip(NAMES, arm))
    _grip(E, c, arm, F)
    f = ss(40.50, 40.72, c)
    face.update({"both_to": lerp(-0.1, 0.25, f), "both_tm": lerp(-0.1, 0.3, f), "both_ti": lerp(-0.3, 0.25, f)})


def after(E, t, pz):
    """Once M.set_steve has posed him (as SWING.after): the hips, the shoulder, and the forearm exactly where finish has it."""
    from pose import ARM, _upd
    tip, lift = _bent(E, clock(t))
    SWING._bend(E, tip, lift, pz["hips_drop"])
    rig, arm = E.S.arm, tuple(pz["arm_sr"][n] for n in NAMES)
    want = _body(pz, tip) @ _turn(arm) @ _rot(X, -arm[2])
    real = (rig.matrix_world @ rig.pose.bones[ARM["sr"][1]].matrix @ E.swing_elbow.inverted()).to_quaternion()
    q = want @ real.inverted()
    pb = rig.pose.bones[ARM["sr"][0]]
    m0 = (rig.matrix_world @ pb.matrix).to_quaternion()
    pb.rotation_quaternion = pb.rotation_quaternion @ m0.inverted() @ q @ m0
    _upd()


# ------------------------------------------------------------------ the camera
#      from where the swing ends: knocked back, in on his face and the broken place, up and back with him, still moving at the cut
CAM = [(GO, (1.77, -1.63, 1.31)), (39.89, (1.84, -1.74, 1.35)), (40.02, (1.62, -1.42, 1.24)), (40.16, (1.50, -1.31, 1.20)),
       (40.26, (1.53, -1.27, 1.23)), (40.46, (1.62, -1.46, 1.34)), (40.739, (1.86, -1.84, 1.50)), (40.90, (2.00, -2.06, 1.59))]
LOOK = [(GO, (0.79, -0.05, 1.35)), (39.89, (0.80, -0.05, 1.30)), (40.20, (0.72, -0.03, 1.33)), (40.34, (0.65, -0.02, 1.38)),
        (40.46, (0.55, 0.0, 1.47)), (40.739, (0.42, 0.0, 1.58)), (40.90, (0.35, 0.0, 1.65))]


def _cam_at(E, c):
    return Vector(_sp(c, CAM)) + Vector((0, 0, E.swing_base))


def cam(E, t):
    """(location, look-at, lens mm, f-stop, focus, handheld), as movie_ep02._cam returns them"""
    from ep10_p2_omg import rumble
    c = clock(t)
    loc, look = _cam_at(E, c), Vector(_sp(c, LOOK)) + Vector((0, 0, E.swing_base))
    y, p, _ = rumble(t, math.exp(-(c - GO) / 0.06))
    q = R.M.P6.look_quat(look - loc) @ _rot(Y, y) @ _rot(X, p)
    return loc, loc + (q @ Vector((0, 0, -1))) * (look - loc).length, 24, 64.0, None, 0.05


def lights(E, t):
    """The key hangs on the camera: his face keeps the light it has in the swing (its 1.6, eased with the distance)."""
    c, lamp = clock(t), Vector((0.6, 0.0, 1.6))
    head = SWING._head_spot(E, _q()[1], 1.75).lerp(R.gp(E, R.STEVE_SMASH) + Vector((0, 0, 1.75)), _rise(c))
    d0 = (SWING._cam_at(E, SWING.T0) + lamp - SWING._head_spot(E, SWING.T0, 1.75)).length
    E.key.data.energy *= 1.6 * ((_cam_at(E, c) + lamp - head).length / d0) ** 2


# ------------------------------------------------------------------ what the film has in the next shot
def build(E):
    """Measured on the rig: where the film has his feet as the next shot begins, the fist's spot on the stone, how far he can lean."""
    from ep09_new import flat, unflat
    from pose import FOOT, pose
    _build_shards(E)
    rig, k, smash = E.S.arm, E.S.holder.scale.x, R.STEVE_SMASH.to_2d()

    def feet():
        m = rig.matrix_world
        return {"foot_" + sd: ((m @ rig.pose.bones[n].head) * k, (m @ rig.pose.bones[n].matrix).to_quaternion()) for sd, n in FOOT.items()}
    pose(rig, {})
    ref = feet()
    sp = flat(E.lib["idle (Benly 2.2)"])
    sp.update(flat({"chest_lean": 2.5, "head_nod": 0.0, "head_turn": 0.0, "head_tilt": 0.0,                 # the film's 'suck' (its
                    "arm_sr": {"fwd": 8, "out": 10, "elbow": 10}, "arm_sl": {"fwd": 5, "out": 8, "elbow": 10}}))    # alive() starts the head at 0)
    pose(rig, unflat(sp))
    (f, l_), (f90, l90) = FIX._axes(YAW), FIX._axes(90.0)
    E.shat_feet = {}
    for key, (h, q) in feet().items():
        s, (h0, q0) = (1 if key == "foot_sr" else -1), ref[key]
        spot = smash + l90 * h.x - f90 * h.y - l_ * (h0.x - s * 0.125) + f * h0.y
        E.shat_feet[key] = (spot, 90.0 + math.degrees((q @ q0.inverted()).to_euler().z))
    E.shat_film = {n: v for n, v in unflat({**sp, "root_yaw": 0.0}).items() if n not in ("arm_sr", "foot_sl", "foot_sr")}

    def at(c, dx):
        """(where the fist lands, how far the front of his chest is from the stone's edge, where it passes its height)"""
        p, pz = _folded(E, c, dx)
        pz = _live(E, pz, R.b("smash") + c - T0)
        G = _rot(Z, YAW) @ _body(pz, _bent(E, c)[0])
        x = _land(E, c, _shoulder(E, c, p, pz), G)[1]
        waist = p + _rot(Z, YAW) @ (rig.matrix_world @ rig.pose.bones["Upper_Body"].head) * k
        axis, ahead = G @ Vector((0, 0, 1)), -9.0
        for side in (-0.25, 0.25):
            edge = waist + G @ Vector((side, -0.125, 0))
            ahead = max(ahead, (edge + axis * max(0.0, (E.swing_base + 1.0 - edge.z) / axis.z)).x)
        return x, NEAR - ahead
    for E.shat_lean in (1.0, 0.8, 0.6, 0.4, 0.2, 0.0):
        E.shat_x = at(PIN, 0.0)[0]
        E.shat_room = min(at(c, _pinned(E, R.b("smash") + c - T0))[1] for c in (PIN, 39.90, 39.94, 40.02, 40.25))
        if E.shat_room >= 0.015:
            break


# ------------------------------------------------------------------ checking (no render)
def report(E, near=0.04):
    """Every picture of the shot (EP2_SHATCHECK=1 with the usual command line): what of him or the pickaxe is closer than `near`
    metres to the stone (negative: inside), the arms and the pickaxe against his head, the fist on the stone, his soles, his face
    in the picture, and every piece: in the picture or not, how close to him and to the lens, and what its way runs into."""
    from bpy_extras.object_utils import world_to_camera_view
    from pose import ARM, FOOT
    bpy = R.bpy
    print("SHATTER film feet", {k: (tuple(round(x, 3) for x in p), round(y, 1)) for k, (p, y) in E.shat_feet.items()},
          f"fist at x {E.shat_x:.3f}, lean x{E.shat_lean}, chest {E.shat_room:.3f} from the edge", flush=True)
    was = {}
    for i in range(math.ceil(R.smash_at() * R.FPS), math.ceil(R.b("suck") * R.FPS)):
        t = E.frame_t = i / R.FPS
        R.apply(E, t)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        hold, pts = E.S.holder.matrix_world, {}
        rig, bones = hold @ E.S.arm.matrix_world, E.S.arm.pose.bones
        for o in E.S.rig.all_objects:
            if o.type == "MESH" and not o.hide_render:
                ev = o.evaluated_get(dg)
                me = ev.to_mesh()
                pts[o.name] = [hold @ (ev.matrix_world @ v.co) for v in me.vertices]
                ev.to_mesh_clear()
        lo, hi = E.swing_fist
        m = rig @ bones[ARM["sr"][1]].matrix @ E.swing_elbow.inverted()
        g, high = [j / 8 for j in range(9)], E.corner_arms["sr"][1].z
        pts["forearm"] = [m @ Vector((lerp(lo.x, hi.x, a), lerp(lo.y, hi.y, b_), lerp(lo.z, high, d))) for a in g for b_ in g for d in g]
        close, inv = [], E.pillar.matrix_world.inverted()
        for name, vs in pts.items():
            best = min((max(abs(a) - 0.5 for a in inv @ v) for v in vs), default=9.0)
            if best < near:
                close.append((round(best, 3), name, "stone"))
        hm = rig @ bones["Head"].matrix
        hinv, k = hm.inverted(), hm.to_scale().x
        box = [hinv @ v for v in pts.get("Head_NoDeform", [])]
        if box:
            a, z = ([fn(v[j] for v in box) for j in range(3)] for fn in (min, max))
            for what in (E.pick.name, "forearm", "R.steve_arm"):
                best = min((max(max(a[j] - q[j], q[j] - z[j]) for j in range(3)) for q in (hinv @ v for v in pts.get(what, []))), default=9.0) * k
                if best < near:
                    close.append((round(best, 3), what, "head"))
        ends = [[m @ Vector((x, hi.y, h)) for h in (high, lo.z)] for x in (lo.x, hi.x)]
        gap = min(SWING._over(a, tip, x) for a, tip in ends for x in (NEAR, FAR)) - (E.swing_base + 1.0)
        mid = m @ Vector(((lo.x + hi.x) / 2, hi.y, lo.z + 0.5 * (hi.y - lo.y)))
        right, left = (min((v.z for v in pts.get(n, [])), default=99.0) - E.swing_z for n in ("R.leg", "L.Leg"))
        at = {sd: tuple(round(x, 3) for x in (rig @ bones[n].head).to_2d()) for sd, n in FOOT.items()}

        def seen(v):
            return world_to_camera_view(E.sc, E.cam, v)
        head = [seen(v) for v in pts.get("Head_NoDeform", [])] or [seen(mid)]
        frame = [round(fn(v[j] for v in head), 2) for j in (0, 1) for fn in (min, max)]
        print(f"SHATTER {t:.3f} fist over the stone {gap:+.3f} at ({mid.x:.3f}, {mid.y:.3f}, {mid.z - E.swing_base:.3f}) soles right {right:+.3f}",
              f"left {left:+.3f} feet", at, "head in the picture x, y", frame, close, flush=True)
        body = [v for name, vs in pts.items() for v in vs]
        for n, (ob, _, _, _, land) in enumerate(E.shat_bits):
            o = ob.location.copy()
            u = seen(o)
            inside = u.z > 0 and -0.03 < u.x < 1.03 and -0.05 < u.y < 1.05
            into, a = "", was.get(n)
            while a is not None and (o - a).length > 1e-3:                       # what is in its way since the last picture
                hit, where, _, _, thing, _ = E.sc.ray_cast(dg, a, (o - a).normalized(), distance=(o - a).length)
                if not hit:
                    break
                if not thing.name.startswith("button_shard"):
                    into = f"INTO {thing.name}"
                    break
                a = where + (o - a).normalized() * 1e-3
            was[n] = o
            if inside or into:
                print(f"    piece {n}", "in the picture" if inside else "out", f"({u.x:.2f}, {u.y:.2f})", "lying" if t - R.smash_at() >= land else "",
                      f"from him {min((o - v).length for v in body):.2f} from the lens {(o - E.cam.location).length:.2f}", into, flush=True)
