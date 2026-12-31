"""Episode 2, 39.84-40.74 s (the shot 'shatter'): the button bursts under Steve's fist, at true speed.

It goes straight on from the swing (fix_ep02_0385_c917, SWING): the fist crashes through the button onto the bare stone, the
nine red pieces are out of the picture in a third of a second, he folds over his arm, then shoves himself up off the stone while
the portal answers behind him. The camera is shaken by the blow, rushes in on his face and rises with him; it never stands.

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
PIN = 39.87                                 # from here the fist stays on one spot of the stone
LET, UP = 40.28, 40.69                      # his weight comes off the arm; he stands
RISE, OFF = 40.36, 40.42                    # his back starts to come up; only then the hand leaves the stone
YAW = SWING.YAW                             # the film's 90 and the idle's -14
_sp, _rot, X, Y, Z, NAMES = DASH._sp, FIX._rot, FIX.X, FIX.Y, FIX.Z, SWING.NAMES


def clock(t):
    return t - R.b("smash") + T0


def on(E, t):
    return R.smash_at() <= t < R.b("suck") and not getattr(E, "film", False) and not getattr(E, "gait_recording", False) \
        and not getattr(E, "shat_off", False)                                    # (only _outside switches it off, to compare)


def _q():
    """(the last moment of the swing, the same on SWING's clock)"""
    q = R.smash_at() - 1e-4
    return q, SWING.clock(q)


def _rise(c):
    return ss(RISE, UP, c)


# ------------------------------------------------------------------ the pieces
#      where it starts (metres from the button's centre, degrees: 0 = +x, 90 = +y), which way it flies, sideways m/s, up m/s; the
#      smallest piece first. In the picture they stay apart: two past the stone's near edge at the left, two up through the gap
#      between his head and the pickaxe, one up to the right of the pickaxe, one flat out to the right, three low past the right
#      edge, each at its own height. None towards Steve (180), the lens (-64 to -69) or the oak's trunk (x > 2, 0 < y < 1)
WAYS = [(0.25, -97, -97, 4.6, 0.4), (0.25, -114, -116, 5.0, 1.2), (0.25, 115, 140, 3.4, 8.6), (0.29, 128, 128, 4.0, 10.2),
        (0.25, -38, -38, 3.8, 0.5), (0.40, -14, -14, 3.2, 6.2), (0.25, -22, -22, 4.8, 1.3), (0.36, -30, -4, 5.5, 3.2),
        (0.25, 50, 50, 4.6, 2.3)]
OVER = 0.08                                 # over the stone


def shards(E, t):
    dt = max(0.0, t - R.smash_at())
    film = 0.0 if dt < 0.084 else 0.45 * dt if dt < 0.6 else 0.27 + (dt - 0.6)    # the film's own slow clock (portal), for `rest`
    E.shat_rest = []
    for ob, p0, v, w, land in E.shat_bits:
        d = min(dt, land)
        ob.location = R.T._ballistic(p0, v, d)
        ob.rotation_euler = tuple(1.5 * w * d)
        E.shat_rest.append((ob, tuple(w * min(film, 0.8))))


def rest(E):
    """Outside the shot: the pieces turned as the film would have left them. Before the button breaks the film only hides them
    under the ground and never sets their turn, and they glow: a turn left over from here would change the light's noise in a
    picture before the shot that is rendered after one of these."""
    for ob, turn in getattr(E, "shat_rest", []):
        ob.rotation_euler = turn
    E.shat_rest = []


def _build_shards(E):
    mid = R.gp(E, R.PILLAR + Vector((0.5, 0.5, 0))) + Vector((0, 0, 1.0 + OVER))
    E.shat_bits, E.shat_rest = [], []

    def flat_way(deg):
        return Vector((math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0))
    for (ob, _, w, s), (far, at_, way, side, up) in zip(sorted(E.button_shards, key=lambda x: x[3]), WAYS):
        p0, v, land = mid + flat_way(at_) * far, flat_way(way) * side + Vector((0, 0, up)), 0.5
        for _ in range(4):
            at = R.T._ballistic(p0, v, land)
            land = R.T._land_time(p0, v, E.ground(at.x, at.y) + s / 2)
        E.shat_bits.append((ob, p0, v, w, land))


# ------------------------------------------------------------------ the body, on top of where the swing leaves it
# three different outlines: thrown on after the fist (39.94), knocked back up by the stone (40.05), his weight sinking onto the arm
# (40.21 and on, until he lets go)
LEAN = [(GO, 0.0), (39.94, 9.0), (40.05, -2.0), (40.21, 7.0), (LET, 7.5)]
WHIP = [(GO, 0.0), (39.95, 7.0), (40.05, -5.0), (40.21, 6.0), (LET, 6.5), (OFF, 0.0)]   # his head goes further, and comes up first
LAG = 0.02
HIPS = [(GO, 0.0), (39.94, 0.06), (40.05, -0.02), (40.21, 0.045), (LET, 0.05)]  # deeper than the swing's last, metres
TWIST = [(GO, 0.0), (39.94, -3.0), (40.06, 0.0), (40.25, 6.0)]                  # his right shoulder comes through late ...
FREE = [(GO, 0.0), (39.95, -5.0), (40.10, 26.0), (40.25, 42.0)]                 # ... and the arm on it, from far behind him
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


def _lean(E, c):
    """LEAN, as much of it as his chest has room for in front of the stone (measured in build)."""
    v = _sp(c, LEAN)
    return v * (E.shat_lean if v > 0 else E.shat_back)


def _folded(E, c, dx):
    """(place, pose) of him bent over the stone, moved dx along x"""
    p, _, pz, _ = SWING.steve(E, _q()[0])
    p = p + Vector((dx, 0, 0))
    lean, twist = _lean(E, c), _sp(c, TWIST) * E.shat_lean
    pz["chest_lean"] += lean
    pz["chest_side"] += 0.3 * max(0.0, lean)                                     # his head goes down beside the arm, not into it
    pz["chest_twist"] += twist
    pz["head_nod"] += _lean(E, c - LAG) - lean + _sp(c, WHIP)
    pz["head_turn"] -= twist                                                     # his face stays where it was
    pz["arm_sl"]["fwd"] += _sp(c, FREE)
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


def _bend(E, c, drop, push):
    """SWING._bend, and his left shoulder pushed forward on the chest by `push` metres."""
    from pose import ARM, _upd
    SWING._bend(E, *_bent(E, c), drop)
    if push and E.swing_lifts:
        pb = E.S.arm.pose.bones[ARM["sr"][0]]
        pb.location = pb.location + pb.bone.matrix_local.to_3x3().inverted() @ Vector((0, -push * R.STEVE_FOOT, 0))
        _upd()


def _shoulder(E, c, p, pz, push=0.0):
    """Where his left shoulder really is in this pose, in the world (as SWING._shoulder)."""
    from ep09_new import flat, unflat
    from pose import ARM, pose
    sp = flat(E.lib["idle (Benly 2.2)"])
    sp.update(flat(pz))
    pose(E.S.arm, unflat(sp))
    _bend(E, c, pz["hips_drop"], push)
    return p + _rot(Z, YAW) @ (E.S.arm.matrix_world @ E.S.arm.pose.bones[ARM["sr"][0]].head) * E.S.holder.scale.x


def _pinned(E, t):
    """How far he has to be moved for his fist to stay on its one spot of the stone, however he leans."""
    c = min(clock(t), LET)
    if c <= GO:
        return 0.0
    t, dx = R.b("smash") + c - T0, 0.0
    for _ in range(2):
        p, pz = _folded(E, c, dx)
        pz = _live(E, pz, t)
        dx += E.shat_x - _land(E, c, _shoulder(E, c, p, pz), _rot(Z, YAW) @ _body(pz, _bent(E, c)[0]))[1]
    return dx * min(1.0, (c - GO) / (PIN - GO))


def _hold(E, c, p, pz):
    """How far his left shoulder stays forward for the fist to keep its spot while his back already comes up (pz: alive)."""
    G, push = _rot(Z, YAW) @ _body(pz, _bent(E, c)[0]), 0.0
    for _ in range(5):
        push = R._clamp(push + (E.shat_x - _land(E, c, _shoulder(E, c, p, pz, push), G)[1]) / 0.85, -0.02, 0.10)
    return push


def _face(c, face):
    from ep09_new import SF
    from faceplate import EYE_DEFAULTS, MOUTH_DEFAULTS
    base = {**MOUTH_DEFAULTS, **{f"both_{k}": v for k, v in EYE_DEFAULTS.items()}}
    base.update({k: 0.0 for k in (*face, *SF["stunned"]) if k.startswith("bb_")})
    return R.mix_face({**base, **face}, {**base, **SF["stunned"]}, ss(40.50, 40.72, c))


def steve(E, t):
    """(place, yaw, pose, face)"""
    c = clock(t)
    p, pz = _posed(E, t)
    if c <= LET:
        E.shat_push = 0.0                                                        # (finish and after use it, in the same picture)
    elif c < OFF:
        E.shat_push = _hold(E, c, p, _live(E, pz, t))
    else:
        E.shat_push = E.shat_push0 * (1 - ss(OFF, 40.60, c))
    return p, YAW, pz, _face(c, SWING.steve(E, _q()[0])[3])


def _posed(E, t):
    """(place, pose): bent over the stone, then up to where the film has him"""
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
    return p, pz


# ------------------------------------------------------------------ his left arm: the fist on the stone, then off it
NEAR, FAR = 0.5, 1.5                        # the stone's edges, along his way
#         the fist's way back once it is off, in the world: drawn low over the stone by the body, only a few centimetres up, until it
#         is behind the edge. How much of the way to x = BACK, metres to his left, metres up
BACK = 0.36
AWAY = [(OFF, (0.0, 0.0, 0.0)), (40.46, (0.07, 0.01, 0.03)), (40.50, (0.26, 0.04, 0.05)), (40.542, (0.52, 0.10, 0.055)),
        (40.583, (0.80, 0.17, 0.045)), (40.625, (1.0, 0.24, 0.02))]
SINK = (40.58, 40.73)                       # ... and from there down to his side:
HANG = (8, 10, 10, 82)                      # the wide shot's arm (forward, out, elbow, which way his chest faces there)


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


# where the pickaxe points (his left, his back, up): as the swing leaves it, then a little forward as the hand sinks, over the stone
TOOL = [(OFF, tuple(SWING.TOOL_Z)), (40.56, (0.38, -0.18, 0.88)), (40.739, (0.28, -0.52, 0.80))]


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


def _fist(E, elbow):
    """The middle of his fist from the shoulder, the upper arm hanging and the elbow bent (rig units)."""
    (s, e, _), (lo, hi) = E.corner_arms["sr"], E.swing_fist
    mid = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + 0.5 * (hi.y - lo.y)))
    return e - s + _rot(X, -elbow) @ (mid - e)


def _aim(F, v, r, out):
    """The upper arm's turn in the world that brings r onto v (as long as r), the arm `out` from the frame F."""
    v, r = F.inverted() @ v, _rot(Y, -out) @ r
    rad = math.hypot(r.y, r.z)
    whole = math.acos(R._clamp(-v.z / rad, -1.0, 1.0))
    way = math.atan2(v.y, v.x) - math.atan2(-rad * math.sin(whole), r.x)
    return F @ _rot(Z, math.degrees(way)) @ _rot(X, -math.degrees(whole - math.atan2(-r.y, -r.z))) @ _rot(Y, -out)


def _arm(E, c, p, pz):
    """(his left arm's angles, his shoulder in the world, the upper arm's turn in the world)"""
    G, S, k = _rot(Z, YAW) @ _body(pz, _bent(E, c)[0]), _shoulder(E, c, p, pz, E.shat_push), E.S.holder.scale.x
    if c <= OFF:
        arm, _ = _land(E, c, S, G)
        return arm, S, G @ _turn(arm)
    # off the stone: the fist on its way, the elbow bent as much as that takes
    go, left, up = _sp(c, AWAY)
    more = E.shat_hang * math.sin(math.pi * min(1.0, (c - OFF) / 0.30))
    at = Vector((lerp(E.shat_fist0.x, BACK, go) - more, E.shat_fist0.y + left, E.shat_fist0.z + up + more))
    fwd, out, elbow, way = HANG
    side = S + (_rot(Z, way) @ _rot(X, -fwd) @ _rot(Y, -out) @ _fist(E, elbow)) * k
    v = (at.lerp(side, ss(*SINK, c)) - S) / k
    a, z = 0.0, 140.0
    if v.length < _fist(E, 0.0).length:
        for _ in range(30):
            m = (a + z) / 2
            a, z = (m, z) if _fist(E, m).length > v.length else (a, m)
    r = _fist(E, a)
    v = v * (r.length / v.length)                                                # out of reach: the straight arm draws it along
    q = _aim(G, v, r, SWING.OUT).slerp(_aim(_rot(Z, way), v, r, out), ss(OFF, 40.62, c))     # (both hold the fist on its way)
    e = (G.inverted() @ q).to_euler("YXZ")
    return (-math.degrees(e.x), -math.degrees(e.y), a, -math.degrees(e.z)), S, q


def _over_stone(E, c, arm, S, q):
    """How far his forearm and the pickaxe's handle are from the stone, metres (negative: inside)."""
    (s, e, fist), k, (lo, hi) = E.corner_arms["sr"], E.S.holder.scale.x, E.swing_fist
    pts = [(Vector((x, y, lerp(lo.z, e.z, j / 12))), 0.0) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for j in range(13)]
    pts = [(S + (q @ (e - s + _rot(X, -arm[2]) @ (v - e))) * k, r) for v, r in pts + [(fist, 0.04)]]
    tool = _rot(Z, YAW) @ Vector(_sp(c, TOOL)).normalized() * k
    pts += [(pts[-1][0] + tool * (0.1 * j), 0.04) for j in range(-1, 13)]
    mid = R.PILLAR + Vector((0.5, 0.5, 0))
    return min(max(abs(v.x - mid.x) - 0.5, abs(v.y - mid.y) - 0.5, v.z - E.swing_base - 1.0) - r for v, r in pts)


def finish(E, t, p, yaw, pz, face):
    """After alive() and life(): the arm from where the chest really is, the pickaxe in the fist, and no blink."""
    c = clock(t)
    arm, _, _ = _arm(E, c, p, pz)
    pz["arm_sr"] = dict(zip(NAMES, arm))
    _grip(E, c, arm, _body(pz, _bent(E, c)[0]))
    f = ss(40.50, 40.72, c)
    face.update({"both_to": lerp(-0.1, 0.25, f), "both_tm": lerp(-0.1, 0.3, f), "both_ti": lerp(-0.3, 0.25, f)})


def after(E, t, pz):
    """Once M.set_steve has posed him (as SWING.after): the hips, the shoulder, and the forearm exactly where finish has it."""
    from pose import ARM, _upd
    tip, _ = _bent(E, clock(t))
    _bend(E, clock(t), pz["hips_drop"], E.shat_push)
    rig, arm = E.S.arm, tuple(pz["arm_sr"][n] for n in NAMES)
    want = _body(pz, tip) @ _turn(arm) @ _rot(X, -arm[2])
    real = (rig.matrix_world @ rig.pose.bones[ARM["sr"][1]].matrix @ E.swing_elbow.inverted()).to_quaternion()
    q = want @ real.inverted()
    pb = rig.pose.bones[ARM["sr"][0]]
    m0 = (rig.matrix_world @ pb.matrix).to_quaternion()
    pb.rotation_quaternion = pb.rotation_quaternion @ m0.inverted() @ q @ m0
    _upd()


# ------------------------------------------------------------------ the camera
#      shaken by the blow, in on his face and the broken place, up and back with him, still moving at the cut
#      (it is lowest at 40.16, closest at 40.31: one direction always runs on while another turns)
#      it starts where the swing's camera ends (SWING.CAM, SWING.LOOK), is knocked back 4 cm by the hit, then drives in
CAM = [(GO, (1.77, -1.63, 1.31)), (39.92, (1.79, -1.665, 1.315)), (40.04, (1.64, -1.56, 1.23)), (40.16, (1.52, -1.32, 1.195)),
       (40.25, (1.455, -1.235, 1.205)), (40.31, (1.44, -1.18, 1.24)), (40.37, (1.475, -1.20, 1.29)), (40.46, (1.57, -1.34, 1.36)),
       (40.60, (1.72, -1.62, 1.44)), (40.739, (1.86, -1.84, 1.50)), (40.90, (2.00, -2.06, 1.59))]
# tipped up as his head comes up again and we are closest: air over his hair, the fist and the stone still in the picture
LOOK = [(GO, (0.79, -0.05, 1.35)), (39.96, (0.78, -0.045, 1.38)), (40.05, (0.76, -0.04, 1.41)),
        (40.20, (0.725, -0.03, 1.42)), (40.31, (0.68, -0.025, 1.44)), (40.46, (0.55, 0.0, 1.49)), (40.739, (0.42, 0.0, 1.58)), (40.90, (0.35, 0.0, 1.65))]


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
    """_measure poses the rig: afterwards every bone is put back as it was found, so nothing before the shot can notice it."""
    bones = E.S.arm.pose.bones
    was = [(pb, pb.rotation_mode, pb.location.copy(), pb.rotation_quaternion.copy()) for pb in bones]
    _measure(E)
    for pb, mode, loc, turn in was:
        pb.rotation_mode = mode
        pb.location, pb.rotation_quaternion = loc, turn
    R.bpy.context.view_layer.update()


def _measure(E):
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

    def room(*times):
        return min(at(c, _pinned(E, R.b("smash") + c - T0))[1] for c in times)
    # the fist comes straight down through the button: its spot on the stone is where it lands before he folds any further
    E.shat_lean = E.shat_back = E.shat_hang = E.shat_push = 0.0
    E.shat_x = at(PIN, 0.0)[0]
    least = min(0.015, room(39.94, 40.05, 40.21) - 1e-3)
    steps = (1.0, 0.85, 0.7, 0.55, 0.4, 0.25, 0.0)
    for E.shat_lean in steps:
        if room(39.90, 39.94, 40.21, 40.27) >= least:
            break
    for E.shat_back in steps:
        if room(40.02, 40.05, 40.09) >= least:
            break
    E.shat_room = room(39.90, 39.94, 40.05, 40.21, 40.27)
    # the moment the hand leaves the stone: how far the shoulder is forward, and where the middle of the fist is
    t = R.b("smash") + OFF - T0
    p, pz = _posed(E, t)
    pz = _live(E, pz, t)
    E.shat_push = E.shat_push0 = _hold(E, OFF, p, pz)
    S, G = _shoulder(E, OFF, p, pz, E.shat_push0), _rot(Z, YAW) @ _body(pz, _bent(E, OFF)[0])
    arm, x = _land(E, OFF, S, G)
    E.shat_slip = x - E.shat_x
    E.shat_fist0 = S + (G @ _turn(arm) @ _fist(E, 0.0)) * k

    def free(i):
        """How far the arm and the handle are from the stone in the picture i, on his way up."""
        t = i / R.FPS
        c = clock(t)
        p, _, pz, _ = steve(E, t)
        return _over_stone(E, c, *_arm(E, c, p, _live(E, pz, t)))
    pictures = range(math.ceil((R.b("smash") + OFF + 0.02 - T0) * R.FPS), math.ceil(R.b("suck") * R.FPS))
    for E.shat_hang in (0.0, 0.02, 0.04, 0.06, 0.08):                            # metres higher and nearer, if it needs it to clear the edge
        E.shat_free = min(free(i) for i in pictures)
        if E.shat_free >= 0.012:
            break


# ------------------------------------------------------------------ checking (no render)
def _state(E, t):
    """{what: numbers} of the whole scene at t: every object, light and lens, Steve's real shape and his face."""
    bpy = R.bpy
    E.frame_t = t
    R.apply(E, t)
    bpy.context.view_layer.update()
    out = {"exposure": [E.sc.view_settings.exposure], "lens": [E.cam.data.lens]}
    for ob in E.sc.objects:
        out[ob.name] = [x for row in ob.matrix_world for x in row] + [float(ob.hide_render)]
        if ob.type == "LIGHT":
            out[ob.name].append(ob.data.energy)
    out["his face"] = [float(v) for _, v in sorted(E.S.face.items()) if isinstance(v, (int, float))]
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in E.S.rig.all_objects:
        if ob.type == "MESH" and not ob.hide_render:
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
            out[ob.name + " (shape)"] = [x for v in me.vertices for x in v.co]
            ev.to_mesh_clear()
    return out


def _outside(E):
    """The last picture before the shot and the first one after it, both ends of their motion blur too, each set up right after a
    picture of the shot: with this shot switched off (the film with the swing's own fix) and with it. They must be the same."""
    inside = (math.ceil(R.b("suck") * R.FPS) - 1) / R.FPS
    before, after_ = (math.ceil(R.smash_at() * R.FPS) - 1) / R.FPS, math.ceil(R.b("suck") * R.FPS) / R.FPS
    blur = 0.5 * E.sc.render.motion_blur_shutter / R.FPS
    for t in (before - blur, before, min(before + blur, R.smash_at() - 1e-4), max(after_ - blur, R.b("suck")), after_, after_ + blur):
        seen = []
        for E.shat_off in (True, False):
            _state(E, inside)
            seen.append(_state(E, t))
        film, ours = seen
        off = {k: 9.0 if len(film.get(k, ())) != len(ours.get(k, ())) else max((abs(a - b_) for a, b_ in zip(film[k], ours[k])), default=0.0)
               for k in film.keys() | ours.keys()}
        off = sorted(((v, k) for k, v in off.items() if v > 1e-5), reverse=True)
        print(f"SHATTER outside {t:.4f}", "SAME as without this shot" if not off else f"DIFFERENT {off[:8]}",
              f"swing's fix {'on' if SWING.on(E, t) else 'off'}, camera", tuple(round(x, 3) for x in E.cam.location), flush=True)


def report(E, near=0.04):
    """Every picture of the shot (EP2_SHATCHECK=1 with the usual command line): what of him or the pickaxe is closer than `near`
    metres to the stone (negative: inside), the arms and the pickaxe against his head, the fist on the stone, his soles, his face
    in the picture, and every piece: in the picture or not, how close to him and to the lens, and what its way runs into."""
    from bpy_extras.object_utils import world_to_camera_view
    from pose import ARM, FOOT
    bpy = R.bpy
    _outside(E)
    print("SHATTER film feet", {k: (tuple(round(x, 3) for x in p), round(y, 1)) for k, (p, y) in E.shat_feet.items()},
          f"fist at x {E.shat_x:.3f}, lean x{E.shat_lean} back x{E.shat_back}, chest {E.shat_room:.3f} from the edge,",
          f"hand +{E.shat_hang:.2f} m, {E.shat_free:.3f} clear of the stone on its way back, shoulder {E.shat_push0:.3f} forward and the fist",
          f"{E.shat_slip:+.3f} off its spot as it leaves", flush=True)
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
