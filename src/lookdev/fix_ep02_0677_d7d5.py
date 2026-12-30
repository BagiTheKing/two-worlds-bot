"""Episode 2, 67.71-69.01 s (the shot 'swirl'): the dragon jams in the portal and forces it open.

Head and neck plunge in; the half-folded wing arms hit both posts and the frame leans back, shuddering (68.17-68.29 s); one
heave in two uneven jolts drives the posts out and throws the top up into a rough block arch (68.29-68.58 s); the whole body
goes through and the chapter ends on the wide open swirl.

Only while `on` is true, and nothing differs from the film before 67.713 s. `portal` puts everything back at every other time
(blocks, swirl, light, wing scale, hidden parts), before the dragon is posed. Everything is a pure function of the time; what
is measured (leaves, the root's place at the contact) is measured once, in build(). Times are the chapter's seconds (`clock`).
"""
import math
import random

import numpy as np
from mathutils import Vector

import fix_ep02_0215_64ef as FIX
import fix_ep02_0368_108f as DASH
from ep10_entrance import lerp, ss

R = None                                    # the movie_ep02 module (it sets this when it has loaded)

T0 = 67.713                                 # the beat 'dive_after', which the times below are written against
HIT = 68.17
kf, _sp = FIX.kf, DASH._sp

# ------------------------------------------------------------------ the opening
WIDE, HIGH = 7.2, 7.8                       # the opened inside: its width at the foot, its height above the sill
ROUND, BOW = 0.55, 0.07                     # how round the arch's corners are, how far the posts bow out
OPEN = [(68.29, 0.0), (68.42, 0.40), (68.46, 0.42), (68.58, 1.06), (68.70, 1.0)]
LEAN = [(68.165, 0.0), (68.22, 4.0), (68.29, 3.4), (68.36, 3.8), (68.46, 1.6), (68.62, 0.0)]    # degrees, away from us
CRACK = 0.035                               # metres between two blocks in the jam
GROW = 0.8                                  # how far the swirl reaches under the blocks

# ------------------------------------------------------------------ the dragon
#        time, metres after the contact
SURGE = [(67.83, -11.5), (67.92, -8.8), (68.0, -6.1), (68.08, -3.1), (68.15, -0.55), (HIT, 0.0), (68.23, 0.18), (68.29, 0.28),
         (68.36, 0.95), (68.42, 1.9), (68.46, 2.25), (68.52, 3.5), (68.58, 5.0), (68.70, 9.1), (68.82, 12.8), (68.92, 15.8), (69.12, 21.5)]
SIDE = [(67.86, -3.70), (67.95, -3.8), (69.12, -3.8)]
HEIGHT = [(67.92, 5.9), (68.08, 5.1), (HIT, 4.9), (68.58, 4.8), (69.12, 4.8)]
PITCH = 6.0
A_HIT = 76.0                                # degrees the wing arms are swept back as they hit (90: straight back)
SWEEP = [(68.29, A_HIT), (68.52, 85.0)]
ROLL = [(68.29, -20.0), (68.50, 4.0)]       # the arms droop into the jam, and lift over the thighs
HAND = [(68.29, 22.0), (68.55, 9.0)]        # the hand's bend, on from the arm
HAND_UP = [(68.29, 12.0), (68.50, -2.0)]
TILT = 50.0                                 # the skins lean up over the back, like a roof
CHORD = [(68.29, 0.50), (68.55, 0.40)]      # the fingers closed: how deep the skins still are
LEGS = (75.0, 5.0, 85.0, 80.0, 5.0, 85.0)   # trailing straight back
# the arm's leading edge as it lies then: metres out from the hinge, metres ahead of the arm's line (the claw at the wrist)
EDGE = ((0.0, 0.30), (0.85, 0.37), (2.2, 0.24), (2.6, 0.27), (2.82, 0.27), (3.15, 0.15), (4.3, 0.27), (5.5, 0.37), (5.6, 0.50), (5.86, 0.62),
        (5.95, 0.30), (6.2, 0.25), (11.2, 0.10))
_S = np.arange(0.0, 11.2, 0.02)
_F = np.interp(_S, [e[0] for e in EDGE], [e[1] for e in EDGE])


def clock(t):
    return t - R.b("dive_after") + T0


def on(E, t):
    return t >= R.b("dive_after") - 0.15 and not getattr(E, "film", False) and not getattr(E, "gait_recording", False)


def _open(c):
    return kf(c, OPEN)


def _jam(c):
    """The frame cracked but still its old size."""
    return ss(68.165, 68.20, c) * (1 - min(1.0, max(0.0, _open(c))))


# ------------------------------------------------------------------ the frame's shape
def _full(u, v, wl, wr):
    """The opened inside: u -1..1 across, v 0..1 up, in the portal's own space (x, z)."""
    x = (0.5 * (wl + wr) * u + 0.5 * (wr - wl) * u * u) * ((1 - ROUND) + ROUND * np.sqrt(np.maximum(0.0, 1 - v * v / 2)))
    z = HIGH * v * ((1 - ROUND) + ROUND * np.sqrt(np.maximum(0.0, 1 - u * u / 2)))
    return x * (1 + BOW * 4 * v * (1 - v)), 1.0 + z


def _arch(wl, wr):
    """Where the 24 blocks stand in the opened frame: {home: (x, z, turn in degrees)}."""
    n = 600
    k = np.linspace(0, 1, n)
    one = np.ones(n)
    u = np.concatenate([-one, 2 * k[1:] - 1, one[1:]])
    v = np.concatenate([k, one[1:], 1 - k[1:]])
    x, z = _full(u, v, wl, wr)
    dx, dz = np.gradient(x), np.gradient(z)
    for _ in range(60):                                                          # (soft corners for the direction only)
        dx[1:-1], dz[1:-1] = (dx[:-2] + dx[1:-1] + dx[2:]) / 3, (dz[:-2] + dz[1:-1] + dz[2:]) / 3
    ln = np.hypot(dx, dz)
    x, z = x - 0.5 * dz / ln, z + 0.5 * dx / ln                                  # half a block out from the opening
    s = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(x), np.diff(z)))])
    homes = [(-2.5, 1.5 + j) for j in range(6)] + [(-2.5 + i, 7.5) for i in range(6)] + [(2.5, 6.5 - j) for j in range(6)]
    out = {}
    for h, at in zip(homes, np.linspace(0.55, s[-1] - 0.55, len(homes))):
        a = math.degrees(math.atan2(np.interp(at, s, dx), np.interp(at, s, dz)))
        a = (a + 45) % 90 - 45                                                   # a cube looks the same every quarter turn
        out[h] = (float(np.interp(at, s, x)), float(np.interp(at, s, z)), R._clamp(a, -12, 12))
    lo, hi = -wl - 0.5, wr + 0.5
    for i in range(6):
        out[(-2.5 + i, 0.5)] = (lerp(lo, hi, i / 5), 0.5, 0.0)
    return out


def _half(c, side, z):
    """How far the inside of a post is from the middle at a height above the ground (side 1: the right one, -1: the left)."""
    k = _open(c)
    v = R._clamp((z - 1.0) / HIGH, 0.0, 1.0)
    x, _ = _full(np.array([float(side)]), np.array([v]), *R_open)
    return (1 - k) * 2.0 + k * abs(float(x[0])) + 2.5 * CRACK * _jam(c) - 0.12 * min(1.0, 3 * k)


R_open = [WIDE / 2, WIDE / 2]               # the left and the right half (build() measures them against the leaves)


# ------------------------------------------------------------------ what grows beside the portal
def _leaf_cells(E):
    """The leaf and log cells round the portal, as whole numbers."""
    cells = set()
    for ob in [E.W.leaves, E.W.logs] + list(E.upper[:2]):
        me = ob.data
        n = len(me.polygons)
        if not n:
            continue
        c, d = np.empty(3 * n, np.float32), np.empty(3 * n, np.float32)
        me.polygons.foreach_get("center", c)
        me.polygons.foreach_get("normal", d)
        m = np.array(ob.matrix_world)
        p = (c - 0.5 * d).reshape(n, 3) @ m[:3, :3].T + m[:3, 3]
        near = (np.abs(p[:, 0] + 3.8) < 11) & (p[:, 1] > -9) & (p[:, 1] < 6) & (p[:, 2] < 14)
        cells.update(map(tuple, np.floor(p[near]).astype(int).tolist()))
    return cells


def _choose_sides(cells):
    """The opened width, shared between left and right so that the fewest leaves are where the blocks go."""
    def bad(wl, wr):
        n = 0
        for x, z, _ in _arch(wl, wr).values():
            for i, j, k in cells:
                if (abs(i + 0.5 - x - R.PORTAL.x) < 0.95 and abs(j + 0.5 - R.PORTAL.y) < 0.95 and abs(k + 0.5 - z) < 0.95):
                    n += 1
        return n
    best = None
    for k in range(7):
        wl = 3.0 + 0.2 * k
        cost = 3 * bad(wl, WIDE - wl) + abs(wl - WIDE / 2)
        if best is None or cost < best[0] - 1e-6:
            best = (cost, wl)
    return best[1], WIDE - best[1]


CAM_Y, CAM_H, LOOK_H = -5.8, 1.3, 4.4


def _choose_cam(E, cells, target):
    """How far right the camera may end: the first place from which the leaves leave the arch free."""
    pts = [Vector((R.PORTAL.x + x, R.PORTAL.y - 0.55, z)) for x, z, _ in target.values()]
    best = None
    for k in range(8):
        x = -0.6 - 0.2 * k
        cam = R._g(E, x, CAM_Y, CAM_H)
        hid = 0
        for p in pts:
            for i in range(1, 100):
                q = cam.lerp(p, i / 100)
                if (math.floor(q.x), math.floor(q.y), math.floor(q.z)) in cells:
                    hid += 1
                    break
        if best is None or hid < best[0]:
            best = (hid, x)
        if hid <= 1:
            break
    return best[1], best[0]


# ------------------------------------------------------------------ the wings on the posts
def _hinge_back():
    a = math.radians(PITCH)
    return 0.2 * math.cos(a) + 0.5 * math.sin(a)                                 # the hinge behind the root, along the ground


def _reach(a, roll, y, front):
    """How far out from the middle the wing's leading edge is, between the frame's front and back, for a root at y."""
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    s = _S * math.cos(math.radians(roll))
    at = y - (_hinge_back() + s * sa - _F * ca)
    inside = (at > front - 0.02) & (at < front + 1.02)
    return float((1.2 + s * ca + _F * sa)[inside].max()) if inside.any() else 0.0


def _front(c):
    """The frame's front face at the height of the arms (it leans)."""
    return R.PORTAL.y - 0.5 + 3.9 * math.sin(math.radians(kf(c, LEAN)))


def _swept(c, side, y):
    """The arm's sweep: as planned, or as far back as the post forces it, so that it lies on the post and never in it."""
    a, roll, w, front = kf(c, SWEEP), kf(c, ROLL), _half(c, side, 3.9), _front(c)
    if _reach(a, roll, y, front) <= w:
        return a
    lo = hi = a
    while hi < 92.0 and _reach(hi, roll, y, front) > w:
        lo, hi = hi, hi + 0.5
    for _ in range(8):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _reach(mid, roll, y, front) > w else (lo, mid)
    return hi


def _contact():
    """The root's y at which both arms meet the posts' front corners."""
    lo, hi = 3.4, 9.0
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if _reach(A_HIT, ROLL[0][1], mid, R.PORTAL.y - 0.5) > 2.0 else (mid, hi)
    return lo


# ------------------------------------------------------------------ the dragon
def _root(E, c):
    return Vector((_sp(c, E.bst_x), _sp(c, E.bst_y), _sp(c, E.bst_z)))


def _rad(*a):
    return tuple(math.radians(x) for x in a)


def dragon(E, t):
    """At the end of movie_ep02.dragon(): the film's pose is set; from the first moment of the dive it becomes this one."""
    c = clock(t)
    if not on(E, t) or c <= T0:
        return
    D = E.D
    film = R._dragon_pos(E, t)
    e = D.root.rotation_euler
    pitch, bank, yaw = (math.degrees(x) for x in e)
    w, wp = ss(T0, 67.90, c), ss(T0, 68.0, c)
    p = _root(E, c) + (Vector(D.root.location) - film)                           # (the film's small heave, which dies away)
    D.root.location = p
    D.root.rotation_euler = _rad(lerp(pitch, PITCH, wp), bank * (1 - w), yaw + R._wrap(180.0 - yaw) * w)
    # the wings come in, half folded
    w = ss(67.74, 68.0, c)
    chord = lerp(1.0, kf(c, CHORD), w)
    for side, sx, post in (("l", 1, 1), ("r", -1, -1)):                          # (its left wing is at the right post)
        a = _swept(c, post, p.y) if c > 68.05 else A_HIT
        for piv, goal in ((D.wing[side], _rad(TILT, sx * kf(c, ROLL), -sx * a)),
                          (D.tip[side], _rad(0, sx * kf(c, HAND_UP), -sx * kf(c, HAND)))):
            piv.rotation_euler = tuple(lerp(x, z, w) for x, z in zip(piv.rotation_euler, goal))
        D.tip[side].scale = (1, chord, 1)
        E.bst_skin[side].scale = (1, chord, 1)
    # the legs trail straight back
    w = ss(67.73, 68.05, c)
    for side in ("l", "r"):
        for ob, a in zip(D.legs[side], LEGS):
            ob.rotation_euler = (lerp(ob.rotation_euler.x, math.radians(a), w), 0, 0)
    # the tail is pulled straight, and whips once as it goes in
    w, whip = ss(68.28, 68.56, c), ss(68.44, 68.64, c)
    for i, seg in enumerate(D.tail):
        e = seg.rotation_euler
        a = math.radians(4.0 * whip * math.sin(2 * math.pi * 2.4 * (c - 68.44) - 0.55 * i))
        seg.rotation_euler = (e.x, e.y, e.z * (1 - 0.85 * w) + a)
    R.bpy.context.view_layer.update()


def _gone(E):
    """Whatever is wholly behind the swirl is out of this world."""
    far = {}
    for ob in E.bst_parts:
        far[ob.name] = min((ob.matrix_world @ Vector(q)).y for q in ob.bound_box) > R.PORTAL.y + 0.1
    for side in ("l", "r"):                                                      # (the arm's skin is hooked to the hand)
        skin = E.bst_skin[side].name
        far[skin] = far[skin] and far[f"{E.D.name}_fingers_{side}"]
    for ob in E.bst_parts:
        ob.hide_render = far[ob.name]


# ------------------------------------------------------------------ the frame, the swirl and its light
def _frame(E, c):
    k, jam = _open(c), _jam(c)
    E.PP.root.rotation_euler = (-math.radians(kf(c, LEAN) + 0.35 * jam * math.sin(2 * math.pi * 19 * (c - HIT))), 0, 0)
    settle = math.exp(-((c - 68.58) / 0.14)) if c >= 68.58 else 0.0
    for ob, (hx, hz), (x, z, turn), (jx, jy, jz, ja, ph) in E.bst_blocks:
        m = min(1.0, max(0.0, k))
        shake = 0.012 * jam * math.sin(2 * math.pi * 17 * (c - HIT) + ph)
        ob.location = (lerp(hx, x, k) + jam * CRACK * hx + math.copysign(abs(shake), hx) + 0.05 * jx * m,
                       0.03 * jam * abs(jy) + 0.07 * jy * m,
                       lerp(hz, z, k) + jam * CRACK * max(0.0, hz - 0.5) + (0.04 * jz * m if hz > 1 else 0.0))
        ob.rotation_euler = (0, math.radians(k * (turn + 3.0 * ja * (1 if hz > 1 else 0.4)) + 0.5 * jam * ja
                                             + 2.5 * settle * math.sin(2 * math.pi * 6 * (c - 68.58) + ph) * (hz > 1)), 0)


def _swirl(E, c):
    """The membrane follows the frame, reaches under its blocks, and glows round the body."""
    x0, z0 = E.bst_co[:, 0], E.bst_co[:, 2]
    u, v = x0 / 2, (z0 - 1) / 6
    k = _open(c)
    co = E.bst_co.copy()
    fx, fz = E.bst_full
    g = GROW * ss(68.165, 68.19, c)
    a, top, low = np.clip((np.abs(u) - 0.9) / 0.1, 0, 1), np.clip((v - 0.93) / 0.07, 0, 1), np.clip((0.05 - v) / 0.05, 0, 1)
    n = np.sqrt(1 + a * np.maximum(top, low))
    co[:, 0] = (1 - k) * x0 + k * fx + g * a * np.sign(u) / n
    co[:, 2] = (1 - k) * z0 + k * fz + g * (top - 1.2 * low) / n
    me = E.PP.membrane.data
    me.vertices.foreach_set("co", co.astype(np.float32).ravel())
    near = 0.6 * ss(68.17, 68.30, c) * (1 - ss(68.84, 68.98, c))
    me.attributes["stretch"].data.foreach_set(
        "value", (near * np.exp(-(co[:, 0] / 2.2) ** 2 - ((co[:, 2] - 3.7) / 1.9) ** 2)).astype(np.float32))
    me.update()
    E.bst_dirty = True
    L = E.PP.light
    wl, wr = R_open
    L.data.size, L.data.size_y = lerp(E.bst_light[0], wl + wr, k), lerp(E.bst_light[1], HIGH, k)
    L.location = E.bst_light[2] + Vector((k * (wr - wl) / 2, 0, k * (HIGH - 6) / 2))
    # faster: the extra way it has drifted, added up from the hit on (no jump)
    a, z = 68.17, 68.35
    q = R._clamp((c - a) / (z - a), 0.0, 1.0)
    way = (z - a) * (q ** 3 - q ** 4 / 2) + max(0.0, c - z)
    f = E.portal_flow.inputs[1].default_value
    E.portal_flow.inputs[1].default_value = (f[0] + 0.35 * way, f[1] + 1.2 * way, f[2])


def portal(E, t):
    """Right after movie_ep02.portal(), at every time of the chapter: the film's frame, unless the dragon is in it."""
    c = clock(t)
    live = on(E, t) and c > T0
    for side in ("l", "r"):
        E.D.tip[side].scale = (1, 1, 1)
        E.bst_skin[side].scale = (1, 1, 1)
    for ob in E.bst_parts:
        ob.hide_render = False
    _pieces(E, c, live and c > HIT - 0.03)
    if live and c > 68.165:
        _frame(E, c)
        _swirl(E, c)
        return
    E.PP.root.rotation_euler = (0, 0, 0)
    for ob in E.PP.blocks:
        ob.rotation_euler = (0, 0, 0)
    if E.bst_dirty:
        me = E.PP.membrane.data
        me.vertices.foreach_set("co", E.bst_co.astype(np.float32).ravel())
        me.attributes["stretch"].data.foreach_set("value", E.bst_stretch)
        me.update()
        L = E.PP.light
        L.data.size, L.data.size_y, L.location = E.bst_light
        E.bst_dirty = False


def finish(E, t):
    """After camera(): the parts that are through, and the violet flaring a little on the hit and on each jolt."""
    c = clock(t)
    if not on(E, t) or c <= T0:
        return
    _gone(E)
    flare = 0.6 * R._pulse(c, [68.19], 0.05) + 0.7 * R._pulse(c, [68.37], 0.05) + R._pulse(c, [68.53], 0.06)
    flare *= ss(68.14, 68.18, c)
    E.portal_power.inputs[2].default_value += 0.38 * flare
    E.PP.light.data.energy += 220.0 * flare


# ------------------------------------------------------------------ the camera
PULL = [(68.25, 0.0), (68.31, 0.03), (68.42, 0.30), (68.56, 0.74), (68.68, 0.95), (68.80, 1.0), (69.2, 1.02)]
SHAKE = [(68.155, 0.0), (68.18, 1.2), (68.28, 0.45), (68.36, 1.0), (68.46, 0.5), (68.52, 1.2), (68.64, 0.5), (68.80, 0.15)]


def cam(E, t, loc, look):
    """The film's camera until the frame gives; then it is shoved back, on its own side, and looks up at the arch."""
    from ep10_p2_omg import rumble
    c = clock(t)
    if c > 68.155:
        u = _sp(c, PULL)
        loc = loc.lerp(R._g(E, E.bst_cam_x, CAM_Y, CAM_H), u)
        look = look.lerp(R.gp(E, R.PORTAL) + Vector((0, 0, LOOK_H)), u)
        y, p, _ = rumble(t, kf(c, SHAKE))
        q = R.M.P6.look_quat(look - loc) @ FIX._rot(FIX.Y, y) @ FIX._rot(FIX.X, p)
        look = loc + (q @ Vector((0, 0, -1))) * (look - loc).length
    return loc, look, 20, 64.0, None, 0.15


# ------------------------------------------------------------------ chips and sparks
def _pieces(E, c, live):
    for ob, p0, v, born, size, spin in E.bst_chips:
        ob.hide_render = not (live and c >= born)
        dt = max(0.0, c - born) if live else 0.0
        floor = E.ground(p0.x, p0.y) + size / 2
        fall = (v.z + math.sqrt(v.z * v.z + 2 * 9.81 * max(0.0, p0.z - floor))) / 9.81
        d = min(dt, fall)
        ob.location = (p0.x + v.x * d, p0.y + v.y * d, max(floor, p0.z + v.z * d - 4.905 * d * d))
        ob.rotation_euler = tuple(s * d / fall for s in spin)                    # (it comes to rest flat on a side)
    for ob, p0, v, born, life, spin in E.bst_sparks:
        ob.hide_render = not (live and born - 0.02 < c < born + life + 0.02)
        dt = min(max(0.0, c - born), life)
        ob.location = p0 + v * dt + Vector((0, 0, -4.905 * dt * dt))
        ob.rotation_euler = tuple(s * dt for s in spin)
        ob.scale = (max(1e-4, ss(0.0, 0.02, dt) * (1 - ss(0.4 * life, life, dt))),) * 3


def _make_pieces(E):
    bpy = R.bpy
    m = bpy.data.materials.new("burst_spark")
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.62, 0.2, 1.0, 1)
    em.inputs["Strength"].default_value = 9.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    try:
        m.cycles.emission_sampling = "NONE"                                      # seen, but no lamps
    except (AttributeError, TypeError):
        pass
    rnd = random.Random(677)
    stone = bpy.data.materials["w_obsidian"]
    base = R.gp(E, R.PORTAL)

    def spot(side, c, z, out_):
        return base + Vector((side * (_half(c, side, z) + out_), -0.62, z))

    E.bst_chips, E.bst_sparks = [], []
    for i in range(8):
        side = 1 if i % 3 else -1                                                # (more at the right post, which we see)
        born = (68.185, 68.195, 68.205, 68.34, 68.35, 68.50, 68.51, 68.52)[i]
        size = rnd.uniform(0.15, 0.35)
        ob = R._cube(E, f"burst_chip_{i}", size, stone)
        ob.hide_render = True
        v = Vector((side * rnd.uniform(0.1, 0.9), rnd.uniform(-2.0, -0.9), rnd.uniform(-1.8, 0.6)))
        spin = tuple(rnd.choice((-1, 1)) * math.pi / 2 * rnd.choice((1, 2)) for _ in range(2)) + (rnd.uniform(-2, 2),)
        E.bst_chips.append((ob, spot(side, born, rnd.uniform(2.2, 4.6), 0.3), v, born, size, spin))
    for i in range(30):
        side = 1 if i % 3 else -1
        born = 68.172 if i < 12 else 68.33 if i < 20 else 68.49
        ob = R._cube(E, f"burst_spark_{i}", rnd.uniform(0.045, 0.085), m)
        ob.visible_shadow = False
        ob.hide_render = True
        v = Vector((-side * rnd.uniform(-1.6, 2.2), rnd.uniform(-3.4, -1.0), rnd.uniform(-2.0, 2.8)))
        spin = tuple(rnd.uniform(-8, 8) for _ in range(3))
        E.bst_sparks.append((ob, spot(side, born, rnd.uniform(3.4, 4.3), 0.02), v, born + rnd.uniform(0, 0.03), rnd.uniform(0.12, 0.22), spin))


# ------------------------------------------------------------------ once
def build(E):
    R.bpy.context.view_layer.update()
    D, P = E.D, E.PP
    E.bst_parts = [o for o in D.root.children_recursive if o.type == "MESH"]
    by = {o.name: o for o in E.bst_parts}
    E.bst_skin = {side: by[f"{D.name}_skin_arm_{side}"] for side in ("l", "r")}
    # the frame
    E.bst_cells = _leaf_cells(E)
    R_open[:] = _choose_sides(E.bst_cells)
    target = _arch(*R_open)
    rnd = random.Random(6770)
    E.bst_blocks = []
    for ob in P.blocks:
        x, _, z = ob["home"]
        E.bst_blocks.append((ob, (x, z), target[(round(x, 1), round(z, 1))], tuple(rnd.uniform(-1, 1) for _ in range(4)) + (rnd.uniform(0, 6.28),)))
    # the swirl as the film has it
    me = P.membrane.data
    n = len(me.vertices)
    co, st = np.empty(3 * n, np.float32), np.empty(n, np.float32)
    me.vertices.foreach_get("co", co)
    me.attributes["stretch"].data.foreach_get("value", st)
    E.bst_co, E.bst_stretch, E.bst_dirty = co.reshape(n, 3).astype(np.float64), st, False
    E.bst_full = _full(E.bst_co[:, 0] / 2, (E.bst_co[:, 2] - 1) / 6, *R_open)
    E.bst_light = (P.light.data.size, P.light.data.size_y, Vector(P.light.location))
    # the way: the film's own as the dive begins, then on through the frame
    t0 = R.b("dive_after")
    film = [(T0 + d, R._dragon_pos(E, t0 + d)) for d in (-0.10, -0.05, 0.0, 0.037)]
    E.bst_hit = _contact()
    E.bst_x = [(c, p.x) for c, p in film] + SIDE
    E.bst_y = [(c, p.y) for c, p in film] + [(c, E.bst_hit + d) for c, d in SURGE]
    E.bst_z = [(c, p.z) for c, p in film] + HEIGHT
    E.bst_cam_x, hid = _choose_cam(E, E.bst_cells, target)
    _make_pieces(E)
    print(f"BURST contact at root y {E.bst_hit:.2f}; opens {R_open[0]:.1f} left, {R_open[1]:.1f} right; camera ends at x "
          f"{E.bst_cam_x:.1f} ({hid} of 24 blocks behind leaves)", flush=True)


# ------------------------------------------------------------------ the check (no render): EP2_BURSTCHECK=1
def report(E):
    """Every 1/48 s: how deep each part of the dragon is in a block of the frame, the ground or a leaf, and how near the lens."""
    bpy = R.bpy
    for i in range(int(round(67.58 * 48)), 69 * 48 + 1):
        t = E.frame_t = i / 48
        R.apply(E, t)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        boxes = [(o.name, np.array(o.matrix_world.inverted())) for o in E.PP.blocks]
        lens = np.array(E.cam.matrix_world.translation)
        bad, near, shown = [], (99.0, ""), 0
        for ob in E.bst_parts:
            if ob.hide_render:
                continue
            shown += 1
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
            co = np.empty(3 * len(me.vertices), np.float32)
            me.vertices.foreach_get("co", co)
            m = np.array(ev.matrix_world)
            p = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
            ev.to_mesh_clear()
            near = min(near, (float(np.linalg.norm(p - lens, axis=1).min()), ob.name))
            for name, inv in boxes:
                deep = float((0.5 - np.abs(p @ inv[:3, :3].T + inv[:3, 3]).max(axis=1)).max())
                if deep > 0.02:
                    bad.append((ob.name, name, round(deep, 2)))
            low = float(p[:, 2].min())
            if low < 0.1:
                bad.append((ob.name, "ground", round(low, 2)))
            if any(q in E.bst_cells for q in map(tuple, np.floor(p[p[:, 1] < 4.5]).astype(int).tolist())):
                bad.append((ob.name, "leaves", 0))
        r = E.D.root.location
        print(f"BURST {t:.3f} root ({r.x:.2f}, {r.y:.2f}, {r.z:.2f}) open {_open(clock(t)):.2f} parts {shown} "
              f"lens {near[0]:.2f} {near[1]}", bad, flush=True)
