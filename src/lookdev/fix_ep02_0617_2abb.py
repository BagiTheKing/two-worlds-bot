"""Episode 2, 61.65-62.65 s (the shot 'roar'): the dragon spots them, slams its wings once, shoves off the portal bar,
and dives at the camera with its eyes locked on us and teeth bared in a small snarl.

Only while `on` is true (dragon_turn <= t < steve_go); frames up to 61.625 and from 62.667 keep the film's exact
state, and the recorded gait (E.film / E.gait_recording) is untouched. Pure functions of time only (what is measured,
is measured once, in _ensure_init).
"""
import math

from mathutils import Euler, Matrix, Quaternion, Vector

from ep10_entrance import lerp, ss

R = None                                    # the movie_ep02 module (set by it when loaded)

T0 = 61.653                                 # the beat 'dragon_turn', which the keys below are written against

YAW = [(62.00, -80.0), (62.10, -72.0), (62.60, -15.0)]
PITCH = [(T0, -11.0), (61.90, 6.0), (62.10, -4.0), (62.50, 38.0)]
FLAP = [(T0, 0.62), (61.87, 0.75), (61.95, 0.78), (62.17, 1.22), (62.45, 1.50), (62.65, 1.62)]
LEGS = [(T0, 0.0), (61.90, 0.2), (62.08, 0.0), (62.24, 0.3)]          # a short trail after the shove, then TUCK
NECK_PITCH = [(T0, -29.0), (61.87, 32.0), (62.50, 10.0)]
JAW = [(61.80, 0.0), (61.92, 0.08), (62.25, 0.06)]    # bared teeth, not the bright palate
TAIL_PITCH = [(T0, -25.0), (62.65, -10.0)]
TAIL_LAG = 0.035                            # seconds each tail segment runs behind the one before it
CROUCH = 2.0                                # metres the root sinks over its planted hind feet (the legs fold)
PUSHED = 1.1                                # what is left of that when the legs have shoved it up, at take-off
AMP = 1.6
NOSE_DOWN = 9.0                             # degrees the snout points under the lens: both eyes show over it
# the legs folded in the dive (degrees: upper, shin, foot): knees forward, shins back against them, hind feet trailing
TUCK_FRONT = (-60.0, 120.0, -20.0)
TUCK_HIND = (-55.0, 125.0, 70.0)
# where the head is in the picture during the dive: time, x and y (-1..1 from the centre, before the camera follows),
# distance along the view (m). The root keys are worked out from these.
DIVE = [(62.30, -0.24, 0.30, 12.0), (62.48, -0.25, 0.20, 8.2), (62.653, -0.27, 0.15, 3.75)]


def clock(t):
    return t - R.b("dragon_turn") + T0


def film_t(c):
    return c - T0 + R.b("dragon_turn")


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


def _update():
    R.bpy.context.view_layer.update()


def _air(c):
    return ss(62.02, 62.14, c)


def _look_w(c):
    """0 the film's head .. 1 locked on us."""
    return ss(61.68, 61.87, c)


def _bank(c):
    yr = (_kf(c + 0.02, YAW) - _kf(c - 0.02, YAW)) / 0.04
    return R._clamp(-0.22 * yr, -25.0, 25.0) * _air(c)


# ------------------------------------------------------------------ the root's path
def _sink(c):
    """How far the root is below its perched height: down into the crouch, then shoved up, faster and faster."""
    if c <= 61.93:
        return CROUCH * ss(T0, 61.90, c)
    u = min(1.0, (c - 61.93) / (62.02 - 61.93))
    return lerp(CROUCH, PUSHED, u * u)


def _root_pos(E, c):
    if c <= 62.02:
        return Vector((R.PERCH.x, R.PERCH.y, E.swoop_z0 - _sink(c)))
    K = E.swoop_keys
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


def _solve_keys(E, target):
    """The dive's root keys, so that the head is where DIVE says at each of them (no posing: pure sums)."""
    K = [[62.02, Vector((R.PERCH.x, R.PERCH.y, E.swoop_z0 - PUSHED))],
         [62.14, Vector((-7.4, 3.1, 16.9))],
         [62.30, Vector((-8.2, 0.9, 15.7))],
         [62.48, Vector((-7.7, 0.0, 12.8))],
         [62.653, Vector((-5.9, -1.1, 9.2))]]
    loc, look = _view(E, target)
    f = (look - loc).normalized()
    r = f.cross(Vector((0, 0, 1))).normalized()
    u = r.cross(f)
    half = 18.0 / 20.0                                  # 20 mm on a 36 mm film
    for k, (c, x, y, dist) in enumerate(DIVE):
        want = loc + (f + r * (x * half) + u * (y * half * 9 / 16)) * dist
        for _ in range(8):
            p = K[k + 2][1]
            _, _, hp = _neck_chain(E, _root_matrix(E, p, c), film_t(c), c, target)
            K[k + 2][1] = p + (want - hp)
    return [tuple(x) for x in K]


# ------------------------------------------------------------------ the legs and the wings against the portal
def _in_portal(p, m):
    """Is a point inside the portal's block (frame and swirl), grown by m?"""
    return (abs(p.x - R.PORTAL.x) < R.PW / 2 + m and abs(p.y - R.PORTAL.y) < 0.5 + m and p.z < R.BAR_Z + m)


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
        _update()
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
    _update()


def _foot_points(D):
    for side in ("l", "r"):
        for foot in (D.legs[side][2], D.legs[side][5]):
            for o in foot.children_recursive:
                if o.type == "MESH":
                    for v in o.data.vertices:
                        yield o.matrix_world @ v.co


def _tuck_legs(E, c):
    """In the air: all four legs fold up under the body; sooner than planned if a foot would meet the portal."""
    D = E.D
    joints = []
    for side in ("l", "r"):
        for ob, a in zip(D.legs[side], TUCK_FRONT + TUCK_HIND):
            joints.append((ob, ob.rotation_euler.x, math.radians(a)))
    u = ss(62.16, 62.40, c)
    while True:
        for ob, a0, a1 in joints:
            e = ob.rotation_euler
            ob.rotation_euler = (lerp(a0, a1, u), e.y, e.z)
        _update()
        if u >= 1.0 or not any(_in_portal(p, -0.02) for p in _foot_points(D)):
            return
        u = min(1.0, u + 0.1)


def _measure_wings(E, target):
    """Both wings against the portal through the slam and the dive. For each side: how far (degrees) it has to swing
    forward, away from the portal, to stay clear of it, and from when to when."""
    D = E.D
    poses = []
    for k in range(32):
        c = 62.00 + k / 48.0
        _pose_at(E, film_t(c), c, _root_pos(E, c), target)
        poses.append((c, D.parts["body"].matrix_world.copy(),
                      {s: (D.wing[s].rotation_euler.copy(), D.tip[s].matrix_basis.copy()) for s in ("l", "r")}))
    out = {}
    for side, sx in (("l", 1), ("r", -1)):
        hinge = Matrix.Translation(D.wing[side].location)
        arm, hand = ([o.matrix_basis @ v.co for o in piv.children if o.type == "MESH" for v in list(o.data.vertices)[::2]]
                     for piv in (D.wing[side], D.tip[side]))

        def hits(deg):
            bad = []
            for c, body, wings in poses:
                e, tip = wings[side]
                mw = body @ hinge @ Euler((e.x, e.y, e.z + math.radians(sx * deg)), "XYZ").to_matrix().to_4x4()
                mt = mw @ tip
                if any(_in_portal(mw @ v, 0.15) for v in arm) or any(_in_portal(mt @ v, 0.15) for v in hand):
                    bad.append(c)
            return bad

        first = hits(0)
        if not first:
            out[side] = (0.0, 0.0, 0.0)
            continue
        best, left = 0, first
        for deg in range(4, 45, 4):
            bad = hits(deg)
            if len(bad) < len(left):
                best, left = deg, bad
            if not bad:
                break
        out[side] = (float(best), first[0], first[-1])
        print(f"SWOOP wing {side}: meets the portal {first[0]:.2f}-{first[-1]:.2f}, swung forward {best} deg, "
              f"still meeting it in {len(left)} of {len(poses)} samples", flush=True)
    return out


def _clear_wings(E, c):
    for side, sx in (("l", 1), ("r", -1)):
        deg, c0, c1 = E.swoop_wings[side]
        if deg:
            k = ss(c0 - 0.07, c0, c) * (1 - ss(c1, c1 + 0.07, c))
            e = E.D.wing[side].rotation_euler
            E.D.wing[side].rotation_euler = (e.x, e.y, e.z + math.radians(sx * deg * k))


# ------------------------------------------------------------------ the camera's place, the neck and the head
def _held_cam_pos(E):
    mid = (R.gp(E, R.STEVE_D) + R.gp(E, R.NOOB_D)) / 2
    return _view_from(E, mid)


def _view_from(E, mid):
    d = E.roar_dh - (mid + Vector((0, 0, 1.4)))
    dh0 = Vector((d.x, d.y, 0)).normalized()
    return mid + dh0 * 1.6 + Vector((0, 0, 1.0))


def _view(E, loc):
    """The film's own camera of this shot: its place and what it looks at."""
    return loc, Vector((-6.5, R.PORTAL.y, 11.0)).lerp(E.roar_dh, 0.5)


def _neck_yaw(p, yaw, target, c):
    hd_guess = p + Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0)) * 5.5
    to = target - hd_guess
    to_h = Vector((to.x, to.y, 0))
    rel = R._wrap(R._yaw(to_h) - yaw) if to_h.length > 0.1 else 0.0
    # on the bar the neck takes a little more of the turn, so the head can face us squarely
    share = 0.65 + 0.07 * _look_w(c) * (1 - ss(62.10, 62.45, c))
    return share * R._clamp(rel, -115.0, 115.0)


def _root_matrix(E, p, c):
    """The root's world matrix at a place on its path (as _pose_at sets it, without the planting)."""
    heave = 0.55 * AMP * math.cos(2 * math.pi * _kf(c, FLAP)) * 0.1
    rot = Euler((math.radians(_kf(c, PITCH)), math.radians(_bank(c)), math.radians(_kf(c, YAW))), "XYZ")
    return (Matrix.Translation(p + Vector((0, 0, heave * _air(c)))) @ rot.to_matrix().to_4x4()
            @ Matrix.Scale(E.D.root.scale[0], 4))


def _aim(hp, target, c):
    """The head's whole world rotation: the snout at us, the skull upright in the picture but for a small lean into
    the turn (12.5 degrees at most)."""
    v = (target - hp).normalized()
    y = -v
    z = (Vector((0, 0, 1)) - v * v.z).normalized()
    q = Matrix((y.cross(z), y, z)).transposed().to_quaternion()
    q = Quaternion(v, math.radians(0.5 * _bank(c))) @ q
    return q @ Quaternion((1, 0, 0), math.radians(NOSE_DOWN))


def _neck_chain(E, M, t, c, target):
    """The neck's five local rotations, the last one's world rotation, and the head's place, for a root matrix M.
    On the bar it is the pose's own neck; in the air every joint takes an even share of the way from the chest's
    rotation to the head's, so neither the turn nor the roll is left to one joint."""
    D = E.D
    ph = 2 * math.pi * _kf(c, FLAP)
    npitch = _kf(c, NECK_PITCH)
    nyaw = _neck_yaw(M.translation, _kf(c, YAW), target, c)
    fk = []
    for i in range(5):
        wave = 3.5 * AMP * math.sin(ph - 0.6 - 0.5 * i)
        sway = 3.0 * math.sin(t * 0.9 - 0.5 * i)
        fk.append(Euler((math.radians(npitch / 5 + wave), 0, math.radians(nyaw / 5 + sway)), "XYZ").to_quaternion())
    q_root = M.to_quaternion()

    def walk(qs):
        m, q = M.copy(), q_root.copy()
        for seg, q_ in zip(D.neck, qs):
            m = m @ Matrix.Translation(seg.location) @ q_.to_matrix().to_4x4()
            q = q @ q_
        return q, m @ D.head.location

    qs = fk
    q_end, hp = walk(qs)
    a = ss(62.04, 62.24, c)
    if a > 0:
        for _ in range(5):                               # (where it looks depends on where it is)
            q_head = _aim(hp, target, c)
            qs, par = [], q_root.copy()
            for i in range(5):
                want = q_root.slerp(q_head, (i + 1) / 6)
                q_ = fk[i].slerp(par.inverted() @ want, a)
                qs.append(q_)
                par = par @ q_
            q_end, hp = walk(qs)
    return qs, q_end, hp


# ------------------------------------------------------------------ one frame
def _pose_at(E, t, c, p, target, anchored=True):
    from dragon import pose_dragon
    D = E.D
    yaw = _kf(c, YAW)
    pitch = _kf(c, PITCH)
    air = _air(c)
    # film's head pose for the initial blend (at 61.68 -> 61.87)
    hd_guess = p + Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0)) * 5.5
    to = R.chars_mid(E) - hd_guess
    to_h = Vector((to.x, to.y, 0))
    rel = R._wrap(R._yaw(to_h) - yaw) if to_h.length > 0.1 else 0.0
    el = math.degrees(math.atan2(-to.z, max(1.0, to_h.length)))
    look_tilt = 6 * math.sin(t * 0.7) + 4 * math.sin(t * 1.9 + 1)
    hp_film = R._clamp(el - pitch, -40, 50) * 0.35 + 6 * math.sin(t * 1.3)
    hy_film = R._clamp(rel, -115, 115) * 0.35 + look_tilt
    heave = pose_dragon(D, t, flap=_kf(c, FLAP), amp=AMP, glide=0.0, neck_pitch=_kf(c, NECK_PITCH),
                        neck_yaw=_neck_yaw(p, yaw, target, c), head_pitch=hp_film, head_yaw=hy_film,
                        jaw=_kf(c, JAW), legs=_kf(c, LEGS), turn=0.0, tail_pitch=_kf(c, TAIL_PITCH), tail_yaw=0.0)
    D.root.location = p + Vector((0, 0, heave * air))
    D.root.rotation_euler = (math.radians(pitch), math.radians(_bank(c)), math.radians(yaw))
    E._dyaw = yaw
    _update()
    if not anchored:                         # the perched pose itself: set down on the bar
        D.root.location = D.root.location + Vector((0, 0, R.BAR_Z - R._feet_low(D)))
        _update()
    elif air < 1.0:
        _plant_legs(E, pitch, 1.0 - air)
        if air > 0.0:
            dz = R.BAR_Z - R._feet_low(D)
            D.root.location = D.root.location + Vector((0, 0, max(0.0, dz) * (1.0 - air)))
            _update()
    else:
        _tuck_legs(E, c)


def _ensure_init(E):
    if hasattr(E, "swoop_wings"):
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
    E.swoop_keys = _solve_keys(E, target)
    E.swoop_wings = _measure_wings(E, target)
    print("SWOOP root keys:", [(c, tuple(round(x, 2) for x in p)) for c, p in E.swoop_keys], flush=True)
    E.S.holder.location = s_loc
    E.N.root.location = n_loc


def dragon(E, t):
    _ensure_init(E)
    D = E.D
    c = clock(t)
    w = _look_w(c)
    target = _held_cam_pos(E)
    _pose_at(E, t, c, _root_pos(E, c), target)
    _clear_wings(E, c)
    # the jaw holds still in the snarl (the pose's own small wobble would open it onto the palate)
    D.jaw.rotation_euler = (math.radians(32 * _kf(c, JAW) + 2 * math.sin(t * 2.3) * (1 - w)), 0.0, 0.0)
    # tail wave from root to tip
    for i, seg in enumerate(D.tail):
        dy = _kf(c - TAIL_LAG * (i + 1), YAW) - _kf(c - TAIL_LAG * i, YAW)
        dp = _kf(c - TAIL_LAG * (i + 1), PITCH) - _kf(c - TAIL_LAG * i, PITCH)
        e = seg.rotation_euler
        seg.rotation_euler = (e.x + math.radians(dp), e.y, e.z + math.radians(dy))
    # the neck, and the eye lock last
    qs, q_end, hp = _neck_chain(E, D.root.matrix_world, t, c, target)
    for seg, q in zip(D.neck, qs):
        seg.rotation_euler = q.to_euler("XYZ", seg.rotation_euler)
    e0 = D.head.rotation_euler.copy()
    q = e0.to_quaternion().slerp(q_end.inverted() @ _aim(hp, target, c), w)
    D.head.rotation_euler = q.to_euler("XYZ", e0)
    _update()


def cam(E, t, mid):
    from ep10_p2_omg import rumble
    _ensure_init(E)
    c = clock(t)
    loc, base_look = _view(E, _view_from(E, mid))
    c_late = clock(t - 0.05)
    _, _, head_late = _neck_chain(E, _root_matrix(E, _root_pos(E, c_late), c_late), t - 0.05, c_late, loc)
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
