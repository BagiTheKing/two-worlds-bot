"""Episode 2, 21.54-26.58 s: the lunge again, so that we fear for Steve.

Zombie 1 steps, crouches, holds, springs low and lands heavily just short of Steve, then staggers on after him;
zombie 2 keeps its own ground behind it; Steve flinches as the leap starts, stumbles back and nearly falls; the camera
is low and close and backs away with him. Only while `fixing` is true (the shots lock, lunge, fear and hit_see): the
rest of the chapter, and everything recorded for the gait, keeps the film's own state (E.film).

Everything is a pure function of the time. The feet are placed one step at a time (a planted foot has one spot on the
grass and the leg is solved to it), so nothing slides however slowly or unevenly the bodies move; the film's recorded
gait is not touched. Times below are the chapter's seconds (`clock`).
"""
import math

from mathutils import Matrix, Quaternion, Vector

from ep10_entrance import lerp, ss

R = None                                    # the movie_ep02 module (it sets this when it has loaded)

L0 = 21.524                                 # the beat 'lunge', which the times below are written against
CUT = 22.124                                # lock -> lunge
LEAP, LAND = 22.624, 22.944
Z1_A = Vector((-3.0, 1.7))                  # zombie 1: where the film has it
Z1_C = Vector((-3.05, 1.12))                # ... its crouch
Z1_D = Vector((-2.24, 1.15))                # ... its landing
Z1_F = Vector((-1.63, 1.30))                # ... where it ends up, reaching at Steve
Z2_STOP = Vector((-2.35, 2.76))             # zombie 2: stopped by the portal
Z2_END = Vector((-2.25, 1.92))              # ... and coming on towards us, seen at the left of zombie 1
S_END = Vector((0.34, 1.56))               # Steve backs to here (the film has him elsewhere again once he is out of frame)
HIP = 0.88125                               # a zombie's leg (12 px at 2.35 m)
HIP_W = 0.1469                              # its hip from the middle, and half its leg's thickness
CAM_A, CAM_B = Vector((-0.75, -2.15)), Vector((-0.70, -1.82))    # the camera: far enough east to see zombie 1's face, west
#                                             of the button's stone so that never hides Steve


# ------------------------------------------------------------------ when
def clock(t):
    return t - R.b("lunge") + L0


def fixing(E, t):
    return R.b("lunge") <= t < R.b("hit_slow") and not getattr(E, "film", False)


def steve_on(E, t):
    return fixing(E, t) and t >= R.b("lunge") + 0.6


def film_state(E, k, t):
    """The zombie as the film has it."""
    was = getattr(E, "film", False)
    E.film = True
    try:
        return R.zombie_state(E, k, t)
    finally:
        E.film = was


# ------------------------------------------------------------------ small helpers
def kf(c, keys):
    """Eased through (time, value) keys, held outside; a value is a number or a tuple."""
    if c <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, z) in zip(keys, keys[1:]):
        if c < t1:
            u = ss(t0, t1, c)
            return tuple(lerp(x, y, u) for x, y in zip(a, z)) if isinstance(a, tuple) else lerp(a, z, u)
    return keys[-1][1]


def _yaw2(d):
    return math.degrees(math.atan2(d.x, -d.y))


def _axes(yaw):
    """(forward, his left) on the ground for a yaw."""
    a = math.radians(yaw)
    return Vector((math.sin(a), -math.cos(a))), Vector((math.cos(a), math.sin(a)))


def _rot(axis, deg):
    return Quaternion(Vector(axis), math.radians(deg))


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def _aim_head(rp, twist, side, chest, turn, pitch, tilt):
    """The head's angles on a leaning chest for a head that is turned, pitched and tilted like this in the open (turning
    a head about the axis of a chest bent far forward would only roll it): {head_turn, head_tilt, head_nod}."""
    body = _rot(X, rp) @ _rot(Z, twist) @ _rot(Y, -side) @ _rot(X, chest)
    e = (body.inverted() @ _rot(Z, turn) @ _rot(Y, -tilt) @ _rot(X, pitch)).to_euler("XYZ")
    return {"head_turn": math.degrees(e.z), "head_tilt": -math.degrees(e.y), "head_nod": math.degrees(e.x)}


def _spot(path, yawf, tref, ahead, side, wide):
    f, l_ = _axes(yawf(tref))
    return path(tref) + f * ahead + l_ * (side * wide)


def _foot(plants, steps, c, ramp=0.10):
    """One foot: plants[i] until steps[i] = (lift, down) takes it to plants[i + 1].
    Returns (where, how high 0..1, how much of the weight it carries)."""
    down = -9.0
    for i, (a, d) in enumerate(steps):
        if c < a:
            return plants[i], 0.0, ss(0.0, ramp, c - down) * ss(0.0, ramp, a - c)
        if c < d:
            u = (c - a) / (d - a)
            return plants[i].lerp(plants[i + 1], u * u * (3 - 2 * u)), math.sin(math.pi * u), 0.0
        down = d
    return plants[-1], 0.0, ss(0.0, ramp, c - down)


# ------------------------------------------------------------------ the paths
def steve_xy(c):
    """Frozen; thrown back as the leap starts; then three uneven pushes, never forward again."""
    x = min(1.0, max(0.0, (c - 22.64) / 0.48))
    u = 0.64 * ss(0.0, 1.0, x ** 0.9) + 0.12 * ss(23.12, 23.46, c) + 0.11 * ss(23.56, 23.92, c) + 0.13 * ss(24.02, 24.42, c)
    return R.STEVE_DONT.to_2d().lerp(S_END, u)


def z1_xy(c):
    if c < 22.30:
        return Z1_A.lerp(Z1_C, ss(21.64, 22.20, c))
    f = (R.STEVE_DONT.to_2d() - Z1_C).normalized()
    if c < 22.56:
        return Z1_C - f * (0.06 * ss(22.30, 22.50, c))                       # the weight goes back ...
    if c < LAND:
        return (Z1_C - f * 0.06).lerp(Z1_D, ((c - 22.56) / (LAND - 22.56)) ** 1.35)      # ... and throws itself
    g = (Z1_F - Z1_D).normalized()
    p = Z1_D + g * (0.08 * (1 - math.exp(-(c - LAND) / 0.05)))               # carried on over its feet
    w = 0.40 * ss(23.04, 23.44, c) + 0.30 * ss(23.46, 23.92, c) + 0.30 * ss(23.96, 24.42, c)
    return p.lerp(Z1_F, w)


def z1_yaw(c):
    y = 25.0 * ss(21.60, 21.90, c)                                           # along its step
    return y + R._wrap(_yaw2(steve_xy(c) - z1_xy(c)) - y) * ss(22.08, 22.38, c)


def _z2_start(E):
    """(place, speed, yaw) of zombie 2 in the film as the shot begins."""
    t0 = R.b("lunge")
    a, z = film_state(E, 2, t0), film_state(E, 2, t0 + 0.02)
    return a["p"].to_2d(), (z["p"] - a["p"]).to_2d() / 0.02, a["yaw"]


def z2_path(E):
    p0, v, y0 = _z2_start(E)
    rest = p0 + v * 0.15                                                     # where easing to a stop in 0.3 s leaves it

    def path(c):
        s = min(max(c - L0, 0.0), 0.3)
        p = p0 + v * (s - s * s / 0.6) + (Z2_STOP - rest) * ss(21.56, 22.36, c)
        w = 0.30 * ss(23.04, 23.40, c) + 0.25 * ss(23.46, 23.78, c) + 0.25 * ss(23.84, 24.14, c) + 0.20 * ss(24.20, 24.50, c)
        # out from the portal first, then on after him: beside zombie 1 in the picture, never behind its head
        wx = 0.5 * ss(23.84, 24.14, c) + 0.5 * ss(24.20, 24.50, c)
        p = p + Vector(((Z2_END.x - Z2_STOP.x) * wx, (Z2_END.y - Z2_STOP.y) * w))
        # its weight goes from one foot to the other: never a statue
        return p + Vector((0.77, 0.64)) * (0.045 * math.sin((c - 22.1) * 2 * math.pi / 1.7) * ss(22.1, 22.35, c))

    def yawf(c):
        # at Steve; coming on, its body is turned a little to us, the way it walks (its head stays on him)
        return y0 + R._wrap(_yaw2(steve_xy(c) - path(c)) - y0) * ss(21.62, 22.10, c) - 20 * ss(23.10, 23.60, c)
    return path, yawf


# ------------------------------------------------------------------ the zombies' feet
AHEAD = {1: 0.50, -1: -0.28}                # zombie 1 lands with its feet well under it (left, right)


def _z1_feet(c):
    rest = {s: _spot(z1_xy, z1_yaw, L0, 0.0, s, 0.193) for s in (1, -1)}
    #         lift   down   placed under the body as it is at .., this far ahead
    left = [(21.62, 21.84, 22.02, 0.12), (22.22, 22.40, 22.50, 0.80), (LEAP, LAND, LAND, AHEAD[1]),
            (23.28, 23.46, 23.62, 0.24), (23.82, 24.00, 24.16, 0.24), (24.32, 24.46, 24.60, 0.40)]
    right = [(21.90, 22.10, 22.50, -0.40), (22.60, 22.955, LAND, AHEAD[-1]),
             (23.04, 23.22, 23.38, 0.12), (23.54, 23.72, 23.90, 0.12), (24.08, 24.24, 24.50, -0.02)]
    out = {}
    for key, s, st in (("leg_l", 1, left), ("leg_r", -1, right)):
        pl = [rest[s]] + [_spot(z1_xy, z1_yaw, r, a, s, 0.18) for _, _, r, a in st]
        out[key] = _foot(pl, [(a, d) for a, d, _, _ in st], c)
    return out


def _z2_feet(E, path, yawf, c):
    """It is caught in the middle of a step: that foot comes down, the other joins it, turned to Steve."""
    t0 = R.b("lunge")
    pz, _, _ = film_pose(E, 2, t0)
    rp = pz["root_pitch"]
    f, l_ = _axes(yawf(L0))
    start = {}
    for key, s in (("leg_l", 1), ("leg_r", -1)):
        d = HIP * (math.sin(math.radians(rp)) + math.sin(math.radians(pz[key]["fwd"] - rp)))
        start[key] = path(L0) + f * d + l_ * (s * 0.193)
    phase = R._gait_at(E, "Z2", t0)[0]
    first = "leg_r" if math.floor(phase) % 2 == 0 else "leg_l"               # the foot in the air
    a_ = [(L0, 21.74, 21.90, 0.10), (21.98, 22.14, 22.50, 0.16),
          (23.02, 23.28, 23.54, 0.10), (23.80, 24.04, 24.40, 0.14)]
    b_ = [(21.78, 21.94, 22.50, 0.0), (23.42, 23.66, 23.90, 0.10), (24.18, 24.42, 24.70, 0.0)]
    out = {}
    for key, s in (("leg_l", 1), ("leg_r", -1)):
        st = a_ if key == first else b_
        pl = [start[key]] + [_spot(path, yawf, r, a, s, 0.19) for _, _, r, a in st]
        out[key] = _foot(pl, [(a, d) for a, d, _, _ in st], c)
    return out


def _leg(p, yaw, rp, foot, side):
    """The stiff leg from the hip to its spot on the grass: (fwd, out, how far the root goes up or down for it)."""
    f, l_ = _axes(yaw)
    rel = foot - p
    th = math.radians(rp)
    o = math.asin(R._clamp((rel.dot(l_) * side - HIP_W) / HIP, -0.5, 0.5))
    h = HIP * math.cos(o)
    a = math.asin(R._clamp((rel.dot(f) - HIP * math.sin(th)) / h, -0.9, 0.9))
    hip = h * math.cos(a) + max(0.0, HIP_W * math.sin(abs(a)) - 0.04)        # on the sole's edge, a little in the grass
    return math.degrees(a) + rp, math.degrees(o), hip - HIP * math.cos(th)


def _stand(p, yaw, rp, feet):
    """Both legs on their spots; the root rides on whichever foot carries the weight."""
    legs, num, den, bobs = {}, 0.0, 0.0, []
    for key, s in (("leg_l", 1), ("leg_r", -1)):
        foot, _, w = feet[key]
        fwd, out, bob = _leg(p, yaw, rp, foot, s)
        legs[key] = {"fwd": fwd, "out": out}
        bobs.append(bob)
        num += w * bob
        den += w
    return legs, (num / den if den > 1e-6 else sum(bobs) / 2)


# ------------------------------------------------------------------ the zombies
def zombie_state(E, k, t):
    c = clock(t)
    if k == 1:
        p, yaw = z1_xy(c), z1_yaw(c)
        glow = film_state(E, 1, t)["glow"] if c < CUT else 9.0
    else:
        path, yawf = z2_path(E)
        p, yaw = path(c), yawf(c)
        glow = film_state(E, 2, t)["glow"]
    sp = steve_xy(c)
    return {"p": Vector((p.x, p.y, E.ground(p.x, p.y))), "yaw": yaw, "phase": None, "arms_up": 1.0, "lean": R.HUNCH,
            "lunge": 0.0, "lift": 0.0, "flail": 0.0, "glow": glow, "fix": True,
            "look": Vector((sp.x, sp.y, E.ground(sp.x, sp.y) + 1.6))}


def film_pose(E, k, t):
    """The film's own pose of a walking or standing zombie (as zombies() makes it): (pose, bob, place)."""
    from mob import zombie_pose
    st = film_state(E, k, t)
    p, yaw = st["p"], st["yaw"]
    look = R._clamp(R._wrap(R._yaw(st["look"] - (p + Vector((0, 0, 1.6)))) - yaw), -55.0, 55.0)
    pz, bob = zombie_pose(R._personas()[k], t, st["phase"], st["arms_up"], st["lean"], look, st["lunge"], st["flail"])
    pz["root_yaw"] = yaw
    pz["head_nod"] = pz.get("head_nod", 0) - 0.8 * st["lean"]
    if st["phase"] is not None:
        pz["root_roll"] *= 0.35
        bob = R.gait_rigid(E, f"Z{k}", t, pz, ("leg_l", "leg_r"), pitch=pz["root_pitch"])
    return pz, bob, p


Z1_RP = 9.0
# bent at the hips, not tipped: in the air the chest is pitched far more than the legs; it folds over them as they take the
# weight, then rears up again: after him upright, dropping onto each step and rising out of it
Z1_CHEST = [(21.60, 14), (22.10, 16), (22.45, 38), (22.57, 43), (22.72, 48), (22.90, 52), (22.98, 60), (23.11, 61),
            (23.38, 30), (23.52, 25), (23.74, 33), (23.92, 23), (24.10, 33), (24.29, 24), (24.46, 32), (24.62, 28)]
# the arms sag late, after the landing; from there on _z1_pose holds them level at him
Z1_ARM = [(21.60, 70), (21.85, 35), (22.12, 0), (22.45, -32), (22.57, -38), (22.71, 100), (22.80, 124), (23.00, 126),
          (23.15, 108)]
# the shoulders' swing as it staggers: + the arm on our side grabs, - the far one (uneven; at 23.74 just short of the pickaxe)
Z1_SWING = [(23.10, 0.0), (23.40, -1.0), (23.74, 0.1), (24.00, -0.3), (24.11, 0.3), (24.29, -1.0), (24.50, 0.7), (24.68, 0.0)]


def _z1_pose(c, yaw, p):
    from mob import _n
    go = ss(23.05, 23.25, c) * (1 - ss(24.38, 24.70, c))                     # staggering
    st = ss(24.38, 24.80, c)                                                 # standing, swaying, still grabbing
    lat = math.sin(2 * math.pi * (c - 23.04) / 0.53)
    hold = ss(22.36, 22.46, c) * (1 - ss(22.56, 22.62, c))
    chest = kf(c, Z1_CHEST) + 0.9 * hold * math.sin(50 * c) + 3 * st * math.sin(2.6 * c)
    grab = ss(23.15, 23.40, c)
    swing = kf(c, Z1_SWING) + 0.8 * ss(24.68, 24.90, c) * math.sin(5.0 * (c - 24.68))
    arm = kf(c, Z1_ARM)
    back = ss(22.12, 22.45, c) * (1 - ss(22.57, 22.70, c))
    tw = 10 * swing                                                          # that shoulder comes forward with its arm
    side = 5 * swing + 2 * st * math.sin(1.7 * c + 0.6)
    level = Z1_RP + chest                                                    # what an arm needs to hang straight down
    want = R._wrap(_yaw2(steve_xy(c) - p) - yaw)
    # its face comes round a little to us: at Steve still, but its eyes are seen
    to_us = R._wrap(_yaw2(_cam_xy(c) - p) - yaw - want)
    turn = R._clamp(want, -62, 62) + 0.30 * to_us * ss(22.14, 22.40, c) * (1 - ss(24.36, 24.60, c))
    turn -= 34 * ss(21.70, 21.92, c) * (1 - ss(22.10, 22.34, c))             # before the cut too: its eyes stay in the picture
    short = 10 * ss(24.02, 24.29, c) * (1 - ss(24.42, 24.70, c))             # our side's hand stays clear of his fist
    spread = ss(22.62, 22.76, c)
    pz = {"root_pitch": Z1_RP, "root_roll": 2.5 * go * lat, "chest_lean": chest, "chest_twist": tw, "chest_side": side,
          # both arms seen: the far one higher, the one on our side lower (his face is never behind it), and apart
          # after the landing they are held nearly level at his chest, however the back moves; one grabs, then the other
          "arm_r": {"fwd": lerp(arm - 12 * spread, level + 68 - short + 12 * swing + 3 * math.sin(5.2 * c), grab),
                    "out": 6 + 8 * back + 3 * spread, "twist": 0},
          "arm_l": {"fwd": lerp(arm + 22 * spread, level + 86 - 12 * swing + 3 * math.sin(4.4 * c + 1.8), grab),
                    "out": 6 + 8 * back + 16 * spread, "twist": 0}}
    pz.update(_aim_head(Z1_RP, tw, side, chest, turn + 0.6 * hold * math.sin(43 * c),
                        kf(c, [(22.80, -3), (22.98, 6), (23.38, 0)]),
                        -4 + 4 * _n(c, 0.9, 2.0) + 5 * swing))
    return pz


def _z2_pose(c, yaw, p):
    from mob import _n
    go = ss(23.0, 23.2, c) * (1 - ss(24.42, 24.70, c))
    lat = math.sin(2 * math.pi * (c - 23.02) / 0.78)
    sw = math.sin((c - 22.1) * 2 * math.pi / 1.7) * ss(21.95, 22.35, c)
    chest = 5 + 1.5 * math.sin(2.1 * c) + 9 * go * max(0.0, lat)             # upright, dropping heavily onto each step
    want = R._wrap(_yaw2(steve_xy(c) - p) - yaw)
    tw = 4 * sw + 5 * go * lat
    return {"root_pitch": 3.0, "root_roll": 2.0 * sw + 2.5 * go * lat, "chest_lean": chest, "chest_twist": tw, "chest_side": 4 * sw,
            **_aim_head(3.0, tw, 4 * sw, chest, R._clamp(want, -60, 60), 0, 9 + 4 * _n(c, 0.7, 5.0)),
            "arm_r": {"fwd": 21 + 4 * _n(c, 1.2, 1.0) - 4 * go * lat, "out": 4, "twist": 0},
            "arm_l": {"fwd": 33 + 4 * _n(c, 1.1, 4.0) + 3 * go * lat, "out": 5, "twist": 0}}


def pose_zombie(E, Z, k, t, st):
    from mob import pose_mob
    c = clock(t)
    film, film_bob, film_p = film_pose(E, k, t) if c < 22.2 else (None, 0.0, None)
    scale = (R.ZH / 2.0,) * 3
    if k == 1 and c < CUT:                          # the 'lock' camera is hung on its head: it keeps the film's
        pose_mob(Z, film)
        Z.root.location = film_p + Vector((0, 0, film_bob))
        Z.root.scale = scale
        R.bpy.context.view_layer.update()
        E.film_z1_head = R._zhead(E, 1).copy()
    p, yaw = st["p"].to_2d(), st["yaw"]
    if k == 1:
        pz, w, wl = _z1_pose(c, yaw, p), ss(21.56, 21.86, c), ss(21.56, 21.66, c)
        feet = _z1_feet(c)
    else:
        path, yawf = z2_path(E)
        pz, w, wl = _z2_pose(c, yaw, p), ss(21.53, 21.96, c), ss(21.53, 21.66, c)
        feet = _z2_feet(E, path, yawf, c)
    if film is not None:
        legs0 = {key: film[key] for key in ("leg_l", "leg_r")}
        pz = R.mix_pose({key: v for key, v in film.items() if key not in legs0}, pz, w)
    legs, bob = _stand(p, yaw, pz["root_pitch"], feet)
    if k == 1 and LEAP <= c < LAND:
        # off the ground: from the height it pushed off at to the height it lands at, over a low arc
        def at(x):
            return _stand(z1_xy(x), z1_yaw(x), Z1_RP, _z1_feet(x))[1]
        u = (c - LEAP) / (LAND - LEAP)
        bob = lerp(at(LEAP - 1e-3), at(LAND + 1e-3), u) + 0.12 * 4 * u * (1 - u)
    if film is not None:
        legs = {key: R.mix_pose(legs0[key], legs[key], wl) for key in legs}
        bob = lerp(film_bob, bob, wl)
    pz.update(legs)
    pz["root_yaw"] = yaw
    pose_mob(Z, pz)
    Z.root.location = st["p"] + Vector((0, 0, bob))
    Z.root.scale = scale


# ------------------------------------------------------------------ the grass it kicks up
#        foot, from its spot,    speed (m/s),          size, late, spin
BITS = [(1, (0.10, 0.12), (0.9, 0.75, 1.9), 1.0, 0.000, (9, 4, 2)),
        (1, (0.16, -0.10), (1.3, -0.5, 1.4), 0.7, 0.012, (-6, 11, 3)),
        (1, (-0.06, -0.16), (0.2, -1.2, 2.1), 1.2, 0.022, (5, -8, 7)),
        (-1, (-0.14, -0.08), (-1.1, -0.7, 1.6), 0.8, 0.008, (-10, 3, -5)),
        (-1, (0.03, -0.17), (0.5, -0.95, 1.2), 1.1, 0.030, (7, 7, -4)),
        (-1, (-0.10, 0.13), (-0.6, 0.9, 2.3), 0.6, 0.018, (4, -12, 6))]


def build_bits(E):
    mat = R.bpy.data.materials.get("w_grass_top")
    E.grass_bits = [R._cube(E, f"lunge_grass_{i}", 0.05, mat) for i in range(len(BITS))]


def grass(E, t):
    on = fixing(E, t) and clock(t) >= CUT
    for ob, (side, off, v, size, late, spin) in zip(E.grass_bits, BITS):
        if not on:
            ob.location = (0, 0, -300)
            continue
        foot = _spot(z1_xy, z1_yaw, LAND, AHEAD[side], side, 0.18)
        x, y = foot.x + off[0], foot.y + off[1]
        dt = max(0.0, clock(t) - LAND - late)
        dt = min(dt, 0.55)
        p = R.T._ballistic(Vector((x, y, E.ground(x, y) - 0.05)), Vector(v), dt)
        p.z = max(p.z, E.ground(x, y) - 0.07)
        ob.location = p
        ob.scale = (size,) * 3
        ob.rotation_euler = tuple(s * dt for s in spin)


# ------------------------------------------------------------------ Steve
def _smooth(path, c):
    n = 13
    return sum((path(c - 0.3 + 0.6 * i / (n - 1)) for i in range(n)), Vector((0.0, 0.0))) / n


def _cam_xy(c):
    """The camera on the ground: still for the crouch, then one unbroken glide the way he backs."""
    return CAM_A.lerp(CAM_B, ss(22.55, 24.30, c))


def _steve_dirs(c):
    """(the way to zombie 1, how far round from there the camera is)"""
    p = steve_xy(c)
    y = _yaw2(z1_xy(c) - p)
    return y, R._wrap(_yaw2(_cam_xy(c) - p) - y)


def steve_yaw(c):
    y, to_cam = _steve_dirs(c)
    return y + 0.36 * to_cam


def _steve_feet(c):
    rest = {-1: _spot(steve_xy, steve_yaw, 22.3, 0.08, -1, 0.20), 1: _spot(steve_xy, steve_yaw, 22.3, -0.10, 1, 0.20)}
    #        lift    down    under him at, ahead, how wide: quick, uneven, one caught short before he nearly falls
    right = [(22.655, 22.84, 22.94, -0.18, 0.30), (23.06, 23.18, 23.25, -0.12, 0.22), (23.33, 23.42, 23.55, 0.10, 0.34),
             (23.68, 23.88, 24.06, -0.10, 0.30), (24.26, 24.42, 24.60, 0.05, 0.30)]
    left = [(22.88, 23.04, 23.12, -0.22, 0.26), (23.20, 23.31, 23.39, -0.06, 0.30), (23.47, 23.66, 23.80, -0.34, 0.32),
            (24.00, 24.20, 24.45, -0.24, 0.27)]
    out = {}
    for key, s, st in (("foot_sl", -1, right), ("foot_sr", 1, left)):
        steps = [(x[0], x[1]) for x in st]
        pl = [rest[s]] + [_spot(steve_xy, steve_yaw, r, a, s, w) for _, _, r, a, w in st]
        pos, up, _ = _foot(pl, steps, c)
        turn = [(22.3, steve_yaw(22.3))]                         # a planted foot keeps its heading too
        for lift, down, r, _, _ in st:
            turn += [(lift, turn[-1][1]), (down, steve_yaw(r))]
        out[key] = (pos, up, kf(c, turn) + s * 12, s)
    return out


S_CHEST = [(CUT, -8), (22.50, -5), (22.62, -5), (22.79, -32), (22.98, -31), (23.16, -26), (23.30, -24), (23.45, -38),
           (23.60, -25), (23.76, -30), (23.95, -12), (24.11, -25), (24.29, -14), (24.42, -15)]
S_HIPS = [(CUT, 0.04), (22.60, 0.07), (22.79, 0.21), (22.98, 0.24), (23.14, 0.18), (23.30, 0.18), (23.45, 0.34), (23.64, 0.22),
          (23.76, 0.22), (23.95, 0.16), (24.12, 0.30), (24.29, 0.32), (24.42, 0.27)]
# - is to his left: away from the zombies
S_SIDE = [(CUT, 0), (22.62, 0), (22.80, -10), (23.05, -8), (23.25, 3), (23.45, -18), (23.60, -11), (23.76, -16), (24.00, 5),
          (24.13, 8), (24.29, 3), (24.42, 0)]
# at 23.75 he reels, thrown open; by 24.29 his knees have given and he shrinks behind the pickaxe, his shoulder turned
S_TWIST = [(22.62, 0), (22.78, -8), (23.0, -8), (23.3, 0), (23.66, -6), (23.80, -6), (24.05, 8), (24.28, 24), (24.42, 20)]
#          fwd, out, elbow, twist: his left arm with the pickaxe, low at his side until he flinches, then up to his chest
S_PICK = [(CUT, (8, 28, 12, -4)), (22.40, (2, 20, 8, 0)), (22.62, (2, 20, 8, 0)), (22.79, (12, 3, 28, 16)), (22.95, (8, 3, 24, 14)),
          (23.28, (8, 4, 24, 14)), (23.45, (10, 14, 18, 8)), (23.66, (8, 9, 25, 15)), (24.42, (8, 8, 26, 16))]
#          where the pickaxe points (his left, his back, up) and which way its flat side faces, in his chest's own frame:
#          the handle turns in his fist, so its head lies across his chest, always under his chin
S_TOOL = [(22.40, (0.15, -0.93, -0.12)), (22.62, (0.15, -0.93, -0.12)), (22.80, (-0.76, 0.0, 0.65)), (22.96, (-0.78, 0.0, 0.58)),
          (23.28, (-0.78, 0.0, 0.58)), (23.45, (-0.84, 0.0, 0.46)), (23.70, (-0.71, 0.0, 0.70))]
S_FLAT = [(22.62, (-0.7, 0.0, 0.7)), (22.80, (-0.2, 0.95, 0.1))]
#          his right arm: pulled in out of reach; flung up for balance as he nearly goes over
S_FREE = [(CUT, (30, 25, 40, -4)), (22.62, (28, 22, 50, 0)), (22.78, (-8, 24, 124, 0)), (23.0, (-6, 22, 122, 0)),
          (23.26, (0, 26, 112, 0)), (23.44, (145, 50, 20, 0)), (23.58, (132, 58, 34, 0)), (23.76, (146, 52, 26, 0)),
          (23.97, (-6, 18, 122, 0)), (24.29, (-8, 9, 124, 8)), (24.42, (-8, 9, 124, 8))]


def keep_pick(E, pk):
    E.pick = pk
    E.pick_home = (pk.location.copy(), pk.rotation_euler.copy(), pk.scale.copy())


def grip(E, t):
    """The pickaxe in his fist: the film's grip, except here, where it turns in the fist to where S_TOOL points."""
    pk = E.pick
    pk.location, pk.rotation_euler, pk.scale = E.pick_home
    if not steve_on(E, t):
        return
    c = clock(t)
    fwd, out, elbow, twist = kf(c, S_PICK)
    arm = _rot(Z, -twist) @ _rot(X, -fwd) @ _rot(Y, -out) @ _rot(X, -elbow)           # pose.py's arm, on his left side

    def frame(d, n):
        d = Vector(d).normalized()
        n = (Vector(n) - d * d.dot(Vector(n))).normalized()
        return Matrix((d, n, d.cross(n))).transposed()
    # as props.hold leaves it with the arm hanging: up=25, face=60
    d0 = Vector((0.0, -math.cos(math.radians(25)), math.sin(math.radians(25))))
    n0 = Quaternion(d0, math.radians(-60)) @ Vector((-1, 0, 0))
    want = arm.to_matrix().transposed() @ frame(kf(c, S_TOOL), kf(c, S_FLAT))
    q = (want @ frame(d0, n0).transposed()).to_quaternion()
    if q.w < 0:
        q.negate()
    q = Quaternion((1, 0, 0, 0)).slerp(q, ss(CUT, 22.40, c))
    fist = Matrix.Translation(E.pick_home[0])
    pk.matrix_basis = fist @ q.to_matrix().to_4x4() @ fist.inverted() @ pk.matrix_basis


def steve(E, t):
    """(place, yaw, pose, face) from the cut into 'lunge' on."""
    from ep09_new import SF
    c = clock(t)
    p, yaw = steve_xy(c), steve_yaw(c)
    _, to_cam = _steve_dirs(c)
    cower = ss(23.95, 24.42, c)
    glance = ss(23.55, 23.61, c) * (1 - ss(23.78, 23.84, c)) + ss(24.06, 24.11, c) * (1 - ss(24.22, 24.28, c))   # to zombie 2
    chest = kf(c, S_CHEST) + cower * (1.6 * math.sin(6.5 * c) + 0.6 * math.sin(44 * c))
    side = kf(c, S_SIDE)
    twist = kf(c, S_TWIST)
    arm = [dict(zip(("fwd", "out", "elbow", "twist"), kf(c, k))) for k in (S_FREE, S_PICK)]
    pz = {"root_yaw": 0, "chest_lean": chest, "chest_side": side, "chest_twist": twist, "arm_sl": arm[0], "arm_sr": arm[1]}
    # however he is thrown about, his face stays up, between the zombie and us; the eyes go the rest of the way
    pz.update(_aim_head(0, twist, side, chest, 0.19 * to_cam - 7 * glance, 0.15 * chest + 2 * cower, 0.4 * side))
    f, l_ = _axes(yaw)
    k_ = R.STEVE_FOOT
    drop = kf(c, S_HIPS)
    for key, (pos, up, fyaw, s) in _steve_feet(c).items():
        rel = pos - p
        x, y, z = rel.dot(l_) - s * 0.125, -rel.dot(f), 0.25 * up
        drop = max(drop, 0.75 - math.sqrt(max(0.1, 0.745 ** 2 - x * x - y * y)) - z)       # his legs always reach the grass
        pz[key] = {"x": x * k_, "y": y * k_, "z": z * k_, "yaw": R._clamp(R._wrap(fyaw - yaw), -35, 35), "pitch": 10 * up}
    pz["hips_drop"] = drop * k_
    face = dict(SF["scared"])
    see = ss(22.16, 22.50, c)
    shock = ss(22.62, 22.72, c)
    face.update({"both_to": 0.38, "both_tm": 0.42, "both_ti": 0.38,
                 "both_ps": lerp(0.62, 0.5, see), "bb_raise": lerp(0.38, 0.52, see) + 0.12 * shock,
                 "m_o": lerp(lerp(0.26, 0.45, see), 0.66, shock) + 0.03 * cower * math.sin(6.5 * c),
                 "both_px": R._clamp(-0.0080 * to_cam - 0.2 * glance, -0.85, 0.85), "both_py": 0.04})
    return Vector((p.x, p.y, E.ground(p.x, p.y))), yaw, pz, face


# ------------------------------------------------------------------ the camera of 'lunge' and 'fear' (one movement)
def cam(E, t):
    c = clock(t)
    w = ss(22.55, 23.80, c)
    at = _cam_xy(c)
    lk = _smooth(z1_xy, c).lerp(_smooth(steve_xy, c), 0.55)                  # the two of them, their feet in the picture
    loc = R._g(E, at.x, at.y, lerp(1.58, 1.72, w))                           # low, but over zombie 1's back as it lands
    look = R._g(E, lk.x, lk.y, lerp(1.0, 1.22, w))                           # both zombies' heads whole, his feet still in
    hs = R.M.P6._head(E.S.face, E.S.holder)
    shake = lerp(0.08, 0.2, w) + 0.5 * math.exp(-((c - LAND) / 0.1) ** 2)    # the jolt as it lands
    return loc, look, 26, 8.0, (hs - loc).dot((look - loc).normalized()), shake


# ------------------------------------------------------------------ checking (no render)
def clearances(E, near=0.25):
    """After movie_ep02.apply(E, t): how close the bodies are, as [(metres, who, who)] under `near`; negative is inside.
    Points on every surface against the zombies', the portal's and the pickaxe's oriented boxes."""
    bpy = R.bpy
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    boxes = [(f"Z{k}", o.name, o, o.matrix_world.copy()) for k in range(3) for o in E.Z[k].boxes.values()]
    boxes += [("portal", o.name, o, o.matrix_world.copy()) for o in E.PP.blocks]
    pts = []
    for who, name, o, m in boxes:
        if who == "portal":
            continue
        lo, hi = Vector(o.bound_box[0]), Vector(o.bound_box[6])
        g = [i / 6 for i in range(7)]
        pts.append((who, name, [m @ Vector([lerp(lo[i], hi[i], u[i]) for i in range(3)])
                                for u in ((x, y, z) for x in g for y in g for z in g) if any(v in (0.0, 1.0) for v in u)]))
    hold = E.S.holder.matrix_world
    for o in E.S.rig.all_objects:
        if o.type == "MESH" and not o.hide_render:
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            pts.append(("Steve", o.name, [hold @ (ev.matrix_world @ v.co) for v in me.vertices]))
            ev.to_mesh_clear()
    pts.append(("camera", "camera", [Vector(E.cam.location)]))
    out = []
    for who, name, ps in pts:
        for who2, name2, o, m in boxes:
            if who == who2:
                continue
            lo, hi, inv, k = Vector(o.bound_box[0]), Vector(o.bound_box[6]), m.inverted(), m.to_scale().x
            best = 9.0
            for q in ps:
                q = inv @ q
                d = [max(lo[i] - q[i], q[i] - hi[i]) for i in range(3)]
                best = min(best, (max(d) if max(d) < 0 else math.sqrt(sum(max(0.0, v) ** 2 for v in d))) * k)
            if best < near:
                out.append((round(best, 3), f"{who}:{name}", f"{who2}:{name2}"))
    return sorted(out)
