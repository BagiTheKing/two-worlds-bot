"""Episode 2, 61.65-62.65 s (the shot 'roar'): the dragon spots them, slams its wings once, shoves off the portal bar,
and dives at the camera with its eyes locked on us and teeth bared in a small snarl.

Only while `on` is true (dragon_turn <= t < steve_go); frames up to 61.625 and from 62.667 keep the film's exact
state, and the recorded gait (E.film / E.gait_recording) is untouched. Pure functions of time only.
"""
import math

from mathutils import Euler, Matrix, Quaternion, Vector

from ep10_entrance import lerp, ss

R = None                                    # the movie_ep02 module (set by it when loaded)

T0 = 61.653                                 # the beat 'dragon_turn', which the keys below are written against

YAW = [(62.00, -80.0), (62.10, -72.0), (62.60, -15.0)]
PITCH = [(T0, -11.0), (61.90, 6.0), (62.10, -4.0), (62.50, 38.0)]
FLAP = [(T0, 0.62), (61.87, 0.75), (61.95, 0.78), (62.17, 1.22), (62.45, 1.50), (62.65, 1.62)]
LEGS = [(T0, 0.0), (61.90, 0.2), (62.08, 0.0), (62.42, 0.85)]
NECK_PITCH = [(T0, -29.0), (61.87, 32.0), (62.50, 10.0)]
JAW = [(61.80, 0.0), (61.92, 0.16), (62.25, 0.22)]    # a narrow gap: teeth, not the bright palate
TAIL_PITCH = [(T0, -25.0), (62.65, -10.0)]
TAIL_LAG = 0.035                            # seconds each tail segment runs behind the one before it
CROUCH = 2.0                                # metres the root sinks over its planted hind feet (the legs fold)
PUSHED = 1.1                                # what is left of that when the legs have shoved it up, at take-off


def clock(t):
    return t - R.b("dragon_turn") + T0


def on(E, t):
    return (R.b("dragon_turn") <= t < R.b("steve_go")
            and not getattr(E, "film", False)
            and not getattr(E, "gait_recording", False))


def _kf(c, keys):
    if c <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, z) in zip(keys, keys[1:]):
        if c < t1:
            return lerp(a, z, ss(t0, t1, c))
    return keys[-1][1]


def _air(c):
    return ss(62.02, 62.14, c)


def _bank(c):
    yr = (_kf(c + 0.02, YAW) - _kf(c - 0.02, YAW)) / 0.04
    return R._clamp(-0.22 * yr, -25.0, 25.0) * _air(c)


def _sink(c):
    """How far the root is below its perched height: down into the crouch, then shoved up, faster and faster."""
    if c <= 61.93:
        return CROUCH * ss(T0, 61.90, c)
    u = min(1.0, (c - 61.93) / (62.02 - 61.93))
    return lerp(CROUCH, PUSHED, u * u)


def _root_keys(E):
    return [
        (62.02, Vector((R.PERCH.x, R.PERCH.y, E.swoop_z0 - PUSHED))),
        (62.14, Vector((-7.4, 3.1, 16.7))),
        (62.30, Vector((-7.2, 1.9, 15.3))),
        (62.48, Vector((-6.9, 0.8, 13.2))),
        (62.653, Vector((-6.4, -0.8, 10.45))),
    ]


def _root_pos(E, c):
    if c <= 62.02:
        return Vector((R.PERCH.x, R.PERCH.y, E.swoop_z0 - _sink(c)))
    K = _root_keys(E)
    if c >= K[-1][0]:
        return K[-1][1].copy()
    for i in range(len(K) - 1):
        if K[i][0] <= c < K[i + 1][0]:
            u = (c - K[i][0]) / (K[i + 1][0] - K[i][0])
            p0 = K[max(0, i - 1)][1]
            # past the last key the path runs straight on, so the dive never slows before the cut
            p3 = K[i + 2][1] if i + 2 < len(K) else K[-1][1] * 2 - K[-2][1]
            return R._cr(p0, K[i][1], K[i + 1][1], p3, u)
    return K[-1][1].copy()


def _foot_anchors(D, pitch):
    """Where each hind ankle stands (world) and how its foot is tilted (radians), in the perched pose."""
    out = {}
    base = math.radians(pitch) + D.parts["body"].rotation_euler.x
    for side in ("l", "r"):
        r, rt, rf = D.legs[side][3:]
        out[side] = (rf.matrix_world.translation.copy(),
                     base + r.rotation_euler.x + rt.rotation_euler.x + rf.rotation_euler.x)
    return out


def _plant_legs(E, pitch, w):
    """Hip, knee and ankle bent so the hind feet stay where they stand on the bar while the body moves over them
    (rotations only); w 1 planted .. 0 the pose's own legs."""
    D = E.D
    upd = R.bpy.context.view_layer.update
    # never further from its feet than the legs can reach
    s = D.root.scale[0]
    over = 0.0
    for side, (ankle, _) in E.swoop_feet.items():
        r, rt, rf = D.legs[side][3:]
        d = ankle - r.matrix_world.translation
        reach = 0.995 * s * (math.hypot(rt.location.y, rt.location.z) + math.hypot(rf.location.y, rf.location.z))
        over = max(over, -d.z - math.sqrt(max(0.0, reach * reach - d.x * d.x - d.y * d.y)))
    if over > 0.0:
        D.root.location = D.root.location + Vector((0, 0, -over * w))
        upd()
    body = D.parts["body"]
    inv = body.matrix_world.inverted()
    base = math.radians(pitch) + body.rotation_euler.x

    def wrap(a):
        return (a + math.pi) % (2 * math.pi) - math.pi

    for side, (ankle, tilt) in E.swoop_feet.items():
        r, rt, rf = D.legs[side][3:]
        d = inv @ ankle - r.location
        l1, l2 = math.hypot(rt.location.y, rt.location.z), math.hypot(rf.location.y, rf.location.z)
        n = R._clamp(math.hypot(d.y, d.z), abs(l1 - l2) + 1e-4, l1 + l2 - 1e-4)
        to = math.atan2(d.z, d.y)
        hip = math.acos(R._clamp((l1 * l1 + n * n - l2 * l2) / (2 * l1 * n), -1.0, 1.0))
        th = to - hip                                    # the knee forward, as in the perched pose
        sh = math.atan2(n * math.sin(to) - l1 * math.sin(th), n * math.cos(to) - l1 * math.cos(th))
        a1 = wrap(th - math.atan2(rt.location.z, rt.location.y))
        a2 = wrap(sh - math.atan2(rf.location.z, rf.location.y) - a1)
        a3 = wrap(tilt - base - a1 - a2)
        for ob, a in ((r, a1), (rt, a2), (rf, a3)):
            e = ob.rotation_euler
            ob.rotation_euler = (lerp(e.x, a, w), e.y, e.z)
    upd()


def _held_cam_pos(E):
    mid = (R.gp(E, R.STEVE_D) + R.gp(E, R.NOOB_D)) / 2
    d = E.roar_dh - (mid + Vector((0, 0, 1.4)))
    dh0 = Vector((d.x, d.y, 0)).normalized()
    return mid + dh0 * 1.6 + Vector((0, 0, 1.0))


def _neck_yaw(p, yaw, target, c):
    hd_guess = p + Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0)) * 5.5
    to = target - hd_guess
    to_h = Vector((to.x, to.y, 0))
    rel = R._wrap(R._yaw(to_h) - yaw) if to_h.length > 0.1 else 0.0
    # on the bar the neck takes a little more of the turn, so the head can face us squarely
    share = 0.65 + 0.07 * ss(61.68, 61.87, c) * (1 - ss(62.10, 62.45, c))
    return share * R._clamp(rel, -115.0, 115.0)


def _pose_at(E, t, c, p, target, anchored=True):
    from dragon import pose_dragon
    D = E.D
    yaw = _kf(c, YAW)
    pitch = _kf(c, PITCH)
    air = _air(c)
    bank = _bank(c)
    flap = _kf(c, FLAP)
    legs = _kf(c, LEGS)
    npitch = _kf(c, NECK_PITCH)
    nyaw = _neck_yaw(p, yaw, target, c)
    jaw =_kf(c, JAW)
    tpitch = _kf(c, TAIL_PITCH)
    # film's head pose for the initial blend (at 61.68 -> 61.87)
    hd_guess = p + Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0)) * 5.5
    to = R.chars_mid(E) - hd_guess
    to_h = Vector((to.x, to.y, 0))
    rel = R._wrap(R._yaw(to_h) - yaw) if to_h.length > 0.1 else 0.0
    el = math.degrees(math.atan2(-to.z, max(1.0, to_h.length)))
    look_tilt = 6 * math.sin(t * 0.7) + 4 * math.sin(t * 1.9 + 1)
    hp_film = R._clamp(el - pitch, -40, 50) * 0.35 + 6 * math.sin(t * 1.3)
    hy_film = R._clamp(rel, -115, 115) * 0.35 + look_tilt
    heave = pose_dragon(D, t, flap=flap, amp=1.6, glide=0.0, neck_pitch=npitch, neck_yaw=nyaw,
                        head_pitch=hp_film, head_yaw=hy_film, jaw=jaw, legs=legs, turn=0.0,
                        tail_pitch=tpitch, tail_yaw=0.0)
    D.root.location = p + Vector((0, 0, heave * air))
    D.root.rotation_euler = (math.radians(pitch), math.radians(bank), math.radians(yaw))
    E._dyaw = yaw
    R.bpy.context.view_layer.update()
    if not anchored:                         # the perched pose itself: set down on the bar
        D.root.location = D.root.location + Vector((0, 0, R.BAR_Z - R._feet_low(D)))
        R.bpy.context.view_layer.update()
    elif air < 1.0:
        _plant_legs(E, pitch, 1.0 - air)
        if air > 0.0:
            dz = R.BAR_Z - R._feet_low(D)
            D.root.location = D.root.location + Vector((0, 0, max(0.0, dz) * (1.0 - air)))
            R.bpy.context.view_layer.update()
    return heave, flap, npitch, nyaw


def _ensure_init(E):
    if hasattr(E, "roar_dh"):
        return
    s_loc = Vector(E.S.holder.location)
    n_loc = Vector(E.N.root.location)
    E.S.holder.location = R.gp(E, R.STEVE_D)
    E.N.root.location = R.gp(E, R.NOOB_D)
    was = getattr(E, "film", False)
    E.film = True
    try:
        R.dragon(E, R.b("dragon_turn") + (62.10 - T0))
        E.roar_dh = R.dragon_head(E).copy()
    finally:
        E.film = was
    target = _held_cam_pos(E)
    _pose_at(E, R.b("dragon_turn"), T0, R.PERCH.copy(), target, anchored=False)
    E.swoop_z0 = E.D.root.location.z
    E.swoop_feet = _foot_anchors(E.D, _kf(T0, PITCH))
    E.S.holder.location = s_loc
    E.N.root.location = n_loc


def dragon(E, t):
    _ensure_init(E)
    D = E.D
    c = clock(t)
    target = _held_cam_pos(E)
    p = _root_pos(E, c)
    _pose_at(E, t, c, p, target)
    # tail wave from root to tip
    for i, seg in enumerate(D.tail):
        dy = _kf(c - TAIL_LAG * (i + 1), YAW) - _kf(c - TAIL_LAG * i, YAW)
        dp = _kf(c - TAIL_LAG * (i + 1), PITCH) - _kf(c - TAIL_LAG * i, PITCH)
        e = seg.rotation_euler
        seg.rotation_euler = (e.x + math.radians(dp), e.y, e.z + math.radians(dy))
    # eye lock, last
    e0 = D.head.rotation_euler.copy()
    q = D.neck[4].matrix_world.to_3x3().inverted() @ (target - D.head.matrix_world.translation)
    hy = R._clamp(R._yaw(q), -55.0, 55.0)
    hp = R._clamp(math.degrees(math.atan2(-q.z, math.hypot(q.x, q.y))), -45.0, 50.0)
    w = ss(61.68, 61.87, c)
    D.head.rotation_euler = (lerp(e0.x, math.radians(hp), w), 0.0, lerp(e0.z, math.radians(hy), w))
    R.bpy.context.view_layer.update()


def _head_pos_approx(E, t_late, target):
    """Pure mathutils estimate of the live head position at t_late from the root keys (no re-pose)."""
    c = clock(t_late)
    p = _root_pos(E, c)
    yaw = _kf(c, YAW)
    pitch = _kf(c, PITCH)
    air = _air(c)
    bank = _bank(c)
    flap = _kf(c, FLAP)
    npitch = _kf(c, NECK_PITCH)
    nyaw = _neck_yaw(p, yaw, target, c)
    ph =2 * math.pi * flap
    beat = 1.6
    heave = 0.55 * beat * math.cos(ph) * 0.1
    m = Matrix.Translation(p + Vector((0, 0, heave * air)))
    m = m @ Euler((math.radians(pitch), math.radians(bank), math.radians(yaw)), "XYZ").to_matrix().to_4x4()
    m = m @ Matrix.Translation((0, -1.0, -1.2))
    for i in range(5):
        wave = 3.5 * beat * math.sin(ph - 0.6 - 0.5 * i)
        sway = 3.0 * math.sin(t_late * 0.9 - 0.5 * i)
        m = m @ Euler((math.radians(npitch / 5 + wave), 0, math.radians(nyaw / 5 + sway)), "XYZ").to_matrix().to_4x4()
        m = m @ Matrix.Translation((0, -1.0 if i < 4 else -0.6, 0))
    return m.translation


def cam(E, t, mid):
    from ep10_p2_omg import rumble
    _ensure_init(E)
    c = clock(t)
    dh = E.roar_dh
    d = dh - (mid + Vector((0, 0, 1.4)))
    dh0 = Vector((d.x, d.y, 0)).normalized()
    loc = mid + dh0 * 1.6 + Vector((0, 0, 1.0))
    base_look = Vector((-6.5, R.PORTAL.y, 11.0)).lerp(dh, 0.5)
    head_late = _head_pos_approx(E, t - 0.05, loc)
    v_base = (base_look - loc).normalized()
    v_head = (head_late - loc).normalized()
    ang = v_base.angle(v_head, 0.0)
    if ang > 1e-6:
        frac = min(0.20, math.radians(6.0) / ang)
        q_off = Quaternion((1, 0, 0, 0)).slerp(v_base.rotation_difference(v_head), frac)
        v_aim = q_off @ v_base
    else:
        v_aim = v_base
    dist = (base_look - loc).length
    look = loc + v_aim * dist
    y2, p2, _ = rumble(t, 0.6 * ss(62.48, 62.62, c))
    q_look = R.M.P6.look_quat(look - loc)
    q_rumb = q_look @ Quaternion((0, 1, 0), math.radians(y2)) @ Quaternion((1, 0, 0), math.radians(p2))
    look = loc + (q_rumb @ Vector((0, 0, -1))) * dist
    shake = 0.04 + 0.45 * ss(R.b("dragon_turn") + 0.05, R.b("dragon_turn") + 0.25, t) * (1 - ss(R.b("dragon_turn", 1) - 0.2, R.b("dragon_turn", 1), t))
    return loc, look, 20, 64.0, None, shake
