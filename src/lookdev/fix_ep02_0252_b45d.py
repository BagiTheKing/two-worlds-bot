"""Episode 2, 24.42-27.72 s: the red block really falls on the Noob, and he really comes apart.

The portal holds the block, straining half out of the swirl, then spits it out: one free arc at 9.81 m/s2 in real time,
a constant sideways speed and a constant spin, fastest as it hits. The Noob sees it, his smile goes, he steps away, leans
off, ducks and throws his arms up. Nothing reacts before the contact (R.cube_hit_at()). Then his six parts come apart
whole: torso, head and arms each on their own arc at 9.81 m/s2, one low bounce, still; the legs tip over. Only while `on` is true; the film's own state stays
in movie_ep02 (E.film, and the camera of 'hit_slow', which keeps hanging on the film's head and block).

Everything is a pure function of the time: no stepped simulation. Times below are the chapter's seconds (`clock`).
"""
import math

from mathutils import Matrix, Quaternion, Vector

import fix_ep02_0215_64ef as FIX
from ep10_entrance import lerp, ss

R = None                                    # the movie_ep02 module (it sets this when it has loaded)

SLOW0 = 25.224                              # the beat 'hit_slow', which the times below are written against
G = 9.81
FLIGHT = 0.75                               # the block's time in the air (longer: a higher lob, into the oak's leaves)
SPIN = 6.0                                  # rad/s, tumbling forward
TILT = 10.0                                 # its flat face meets him leaning back by this much
SHOWS = 24.544                              # it starts to push out of the swirl
STAND = Vector((1.70, -0.36))              # his step: square between the stone (x < 1.5) and the trunk (x > 2), so that
YAW = -90.0                                 # he can stay near the middle of the picture; head and chest south of the trunk
SINK_HEAD, SINK_CHEST = 0.20, 0.14          # the duck (studs): his head between his shoulders, his chest down on his hips
LEG, HIP_W = 0.769, 0.1923                  # his leg, and its hip from the middle (= half its thickness)
UP = Vector((0, 0, 1))
# How many frames at the end of the shot 'hit' stay the film's own. 1: the frame at 27.708 s is exactly the old picture (its
# parts hang in the air there, so it is a jump of one frame before the cut at 27.724 s). 0: the parts lie still up to the cut.
KEEP = 1


def clock(t):
    return t - R.b("hit_slow") + SLOW0


def on(E, t):
    """Half a frame early, so that the motion blur of the film's own frame is the film's too."""
    end = min(R.b("respawn"), (math.ceil(R.b("respawn") * R.FPS) - KEEP - 0.5) / R.FPS)
    return R.b("hit_see") <= t < end and not getattr(E, "film", False)


# ------------------------------------------------------------------ the block
#         how far behind the swirl's surface its middle is: it shoves, slips back, shoves again
PUSH = [(SHOWS, 0.42), (24.70, 0.26), (24.77, 0.29), (24.90, 0.10), (24.97, 0.14), (25.04, 0.03), (25.13, 0.06), (25.21, 0.01),
        (25.40, 0.03), (25.60, 0.0)]


def cube_at(E, t):
    """(place, rotation) of the block up to the contact; None while it is still behind the swirl."""
    c, pl = clock(t), E.hit_plan
    if c < SHOWS:
        return None
    dt = t - (R.cube_hit_at() - FLIGHT)
    if dt >= 0:
        return R.T._ballistic(pl["p0"], pl["v"], dt), Quaternion(pl["axis"], SPIN * (dt - FLIGHT)) @ pl["q1"]
    strain = 1 - ss(25.7, 26.0, c)
    p = pl["p0"] + Vector((0, FIX.kf(c, PUSH) + 0.008 * strain * math.sin(61 * c), 0))
    return p, Quaternion(pl["axis"], -SPIN * FLIGHT + 0.03 * strain * math.sin(47 * c)) @ pl["q1"]


def cube(E, t):
    """The real block (after the camera's film block has been read)."""
    dt = t - R.cube_hit_at()
    at = E.hit_plan["block"].at(dt) if dt >= 0 else cube_at(E, t)
    if at is None:
        E.hit_cube.location = (0, 0, -300)
        return
    E.hit_cube.location = at[0]
    E.hit_cube.rotation_euler = at[1].to_euler()


# ------------------------------------------------------------------ the Noob before the hit
OPEN = {"both_to": 0.0, "both_tm": 0.0, "both_ti": 0.0, "both_bm": 0.0, "both_w": 0.95, "both_h": 1.65, "both_ps": 1.0,
        "both_px": 0.0, "both_py": 0.0, "m_o": 0.0, "m_w": 1.85, "m_up": 0.7, "m_r": 0.3, "m_vee": 0.0, "m_arch": -0.36,
        "m_tu": 0.0, "m_tl": 0.0}
#            out, fwd (raised past level, + fwd leans an arm back and - leans it forward)
# his right arm is flung wide, under the block's path; his left one up and back past his head: from the west it stays beside
# his face, from the south ('hit') it is behind it, so his face, his chest and the block are open to both cameras
ARM_SL = [(25.70, (80, 25)), (26.04, (74, 4)), (26.22, (58, 0)), (26.46, (104, -8)), (26.57, (95, -11))]
# (221: up over his head and on back, to about 40 degrees above level: seen from the south it rises to the right of his head
# and crosses only its lower back; higher, it would cover his face there, lower, it does not read as raised in the close-up)
ARM_SR = [(25.70, (40, 70)), (26.05, (24, 40)), (26.20, (20, 24)), (26.50, (-8, 227)), (26.60, (-6, 221))]
LEAN = [(25.50, 0), (25.72, 3), (26.05, 0), (26.24, 5), (26.50, -9), (26.62, -8)]
SIDE = [(25.70, 0), (26.05, 0), (26.24, 3), (26.50, -16), (26.62, -13)]                  # - is to his left: off its line
GAZE = [(25.48, (0.0, 0.0)), (25.57, (-0.9, 1.0)), (25.68, (-0.9, 1.0)), (25.92, (-0.3, 0.5)), (26.30, (-0.3, 0.6)),
        (26.50, (-0.55, 0.9))]


def _film_yaw(E):
    p = R.gp(E, R.NOOB_BTN)
    yp = R._yaw(R.gp(E, R.PORTAL) - p)
    return yp + R._wrap(R._yaw(Vector((1.6, -8.6, 0)) - p) - yp) * 0.45


def _feet(c, y0):
    """His left foot goes first, then the right one follows: planted before and after."""
    f0, l0 = FIX._axes(y0)
    f1, l1 = FIX._axes(YAW)
    a = R.NOOB_BTN.to_2d()
    return {"leg_sr": (1, FIX._foot([a + l0 * HIP_W, STAND + f1 * 0.04 + l1 * (HIP_W + 0.21)], [(25.70, 25.87)], c, 0.05)),
            "leg_sl": (-1, FIX._foot([a - l0 * HIP_W, STAND - f1 * 0.22 - l1 * (HIP_W + 0.02)], [(25.89, 26.06)], c, 0.05))}


def _legs(p, yaw, feet):
    """The stiff legs to their spots on the grass: (angles, how far the root goes up or down for them)."""
    f, l_ = FIX._axes(yaw)
    out, num, den, bobs, lift = {}, 0.0, 0.0, [], 0.0
    for key, (side, (foot, up, w)) in feet.items():
        rel = foot - p
        o = math.asin(R._clamp((rel.dot(l_) * side - HIP_W) / LEG, -0.6, 0.6))
        a = math.asin(R._clamp(rel.dot(f) / (LEG * math.cos(o)), -0.6, 0.6))
        bob = LEG * (math.cos(o) * math.cos(a) - 1) + max(0.0, HIP_W * (math.sin(abs(a)) + math.sin(abs(o))) - 0.04)
        out[key] = {"fwd": math.degrees(a), "out": math.degrees(o)}
        bobs.append(bob)
        num, den, lift = num + w * bob, den + w, max(lift, up)
    return out, (num / den if den > 1e-6 else sum(bobs) / 2) + 0.04 * lift


def _face(c):
    from ep09_new import NF
    happy = {**OPEN, **NF["happy"], "both_h": 1.8, "m_o": 0.5, "both_bm": 0.3}                # the film's
    worried = {**OPEN, **NF["worried"], "m_o": 0.12, "m_w": 1.3}
    scared = {**OPEN, **NF["scared"], "both_w": 0.95, "both_h": 1.95, "both_to": -0.3, "both_ti": 0.25, "m_o": 0.72}
    face = R.mix_face(R.mix_face(happy, worried, ss(25.58, 25.76, c)), scared, ss(26.11, 26.27, c))
    face["both_px"], face["both_py"] = FIX.kf(c, GAZE)
    return face


def _brace(E, t, film=None):
    """(place, yaw, pose, face) from 'hit_slow' to the contact, out of the film's own pose."""
    c = clock(t)
    y0 = _film_yaw(E)
    p = R.NOOB_BTN.to_2d().lerp(STAND, ss(25.68, 26.05, c))
    yaw = lerp(y0, YAW, ss(25.72, 26.06, c))
    root = Vector((p.x, p.y, E.ground(p.x, p.y)))
    duck = ss(26.27, 26.56, c)
    shiver = ss(26.30, 26.46, c)
    sl, sr = FIX.kf(c, ARM_SL), FIX.kf(c, ARM_SR)
    pz = {"arm_sl": {"out": sl[0], "fwd": sl[1] + 2.0 * shiver * math.sin(53 * c)},
          "arm_sr": {"out": sr[0], "fwd": sr[1] + 2.0 * shiver * math.sin(49 * c + 1)},
          "chest_lean": FIX.kf(c, LEAN), "chest_side": FIX.kf(c, SIDE) + 0.4 * shiver * math.sin(57 * c)}
    turn, nod = -18.0, -1.0                                               # his head goes back with his chest, half turned from it
    if duck < 1:
        at = cube_at(E, t)[0]                                                # his face follows the block
        turn = lerp(R._head_to(yaw, root, at, 62), turn, duck)
        nod = lerp(0.9 * R._nod_to(root, at, 1.7), nod, duck)
    pz.update(head_turn=turn, head_nod=nod, head_tilt=5 * duck)
    if film is not None:
        w, wh = ss(25.50, 25.78, c), ss(25.62, 25.90, c)                     # the eyes, then the head, then the rest
        head = {k: lerp(film.get(k, 0.0), pz[k], wh) for k in ("head_turn", "head_nod", "head_tilt")}
        pz = R.mix_pose(film, pz, w)
        pz.update(head)
    pz["head_turn"] += 1.0 * shiver * math.sin(51 * c + 2)
    legs, bob = _legs(p, yaw, _feet(c, y0))
    pz.update(legs)
    return root + Vector((0, 0, bob)), yaw, pz, _face(c)


def _set(E, t, film=None, face=None):
    p, yaw, pz, f = _brace(E, t, film)
    f = face or f
    R.M.set_noob(E, p, yaw, R.life(E, "noob", R.alive(pz, t, 7), f, t, 7), f, t)
    duck = ss(26.27, 26.52, clock(t))
    E.N.neck.location.z -= SINK_HEAD * duck
    E.N.torso.location.z -= SINK_CHEST * duck


def noob(E, t, pz):
    """'hit_slow': the film's Noob is posed; the camera reads him and the film's block; then the real ones."""
    R.bpy.context.view_layer.update()
    E.hit_view = (R.M.P6._head(E.N.face).copy(), R._fwd(E.N.root), E.hit_cube.matrix_world.translation.copy())
    R._burst_reset(E)
    _set(E, t, film=pz)


# ------------------------------------------------------------------ what falls
def _basis(z, front):
    """The rotation that points a part's own up along z and its front (-y) along `front`."""
    z = Vector(z).normalized()
    y = -Vector(front)
    y = (y - z * y.dot(z)).normalized()
    return Matrix((y.cross(z), y, z)).transposed().to_quaternion()


def _flat(az):
    return Vector((math.cos(math.radians(az)), math.sin(math.radians(az)), 0))


def _box(half, r):
    """Half the height of a (rounded) box when it is turned by m."""
    return lambda m: sum(abs(m[2][i]) * (half[i] - r) for i in range(3)) + r


def _round(k):
    """The same for his head: a cylinder with round edges."""
    return lambda m: 0.3 * k * (math.sqrt(max(0.0, 1 - m[2][2] ** 2)) + abs(m[2][2]) + 1)


class Fall:
    """One rigid thing let go at dt = 0: its middle on its own arc at 9.81 m/s2 and a constant spin; one low bounce; a
    short slide to `end`, tipping on to its resting side. Its lowest point never goes under the grass."""

    def __init__(self, c0, q0, q1, vz, end, turn, e, ext, floor):
        self.c0, self.q0, self.vz, self.turn, self.ext, self.floor = Vector(c0), q0.copy(), vz, turn, ext, floor
        d = q1 @ q0.inverted()
        if d.w < 0:
            d.negate()
        self.axis, self.angle = d.to_axis_angle()
        lo = 0.12
        while self._gap(lo + 0.004) > 0 and lo < 2:
            lo += 0.004
        hi = lo + 0.004
        for _ in range(20):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if self._gap(mid) > 0 else (lo, mid)
        self.land = hi
        self.up = abs(vz - G * hi) * e
        self.stop = 2 * self.up / G + 0.06
        self.v = (Vector(end) - self.c0.to_2d()) / (hi + 0.2 * self.stop)      # 0.4 of its speed is left, and dies out

    def _q(self, dt):
        return Quaternion(self.axis, self.angle * min(1.0, dt / self.turn)) @ self.q0

    def _low(self, dt):
        return self.floor + self.ext(self._q(dt).to_matrix())

    def _gap(self, dt):
        return self.c0.z + self.vz * dt - 0.5 * G * dt * dt - self._low(dt)

    def at(self, dt):
        if dt < self.land:
            xy, z = self.c0.to_2d() + self.v * dt, self._low(dt) + max(0.0, self._gap(dt))
        else:
            u = dt - self.land
            s = min(u, self.stop)
            xy = self.c0.to_2d() + self.v * (self.land + 0.4 * (s - s * s / (2 * self.stop)))
            z = self._low(dt) + max(0.0, self.up * u - 0.5 * G * u * u)
        return Vector((xy.x, xy.y, z)), self._q(dt)


class Topple:
    """A leg left standing on the grass: nudged, it tips over, faster and faster, and lies where it falls."""

    def __init__(self, c0, q0, q1, wait, end, turn, ext, floor):
        self.c0, self.q0, self.wait, self.turn, self.ext, self.floor = Vector(c0), q0.copy(), wait, turn, ext, floor
        d = q1 @ q0.inverted()
        if d.w < 0:
            d.negate()
        self.axis, self.angle = d.to_axis_angle()
        self.way = Vector(end) - self.c0.to_2d()
        self.sunk = self.c0.z - floor - ext(q0.to_matrix())                  # the sole's edge, a little in the grass

    def at(self, dt):
        u = min(1.0, max(0.0, dt - self.wait) / self.turn)
        q = Quaternion(self.axis, self.angle * 0.5 * (u + u * u)) @ self.q0
        w = min(1.0, max(0.0, dt - self.wait) / (self.turn + 0.15))           # it slides on a little once it is down
        xy = self.c0.to_2d() + self.way * (2 * w - w * w)
        s = max(0.0, dt - self.wait - self.turn)
        z = self.floor + self.ext(q.to_matrix()) + self.sunk * (1 - u) + max(0.0, 0.45 * s - 0.5 * G * s * s)
        return Vector((xy.x, xy.y, z)), q


# his parts: the middle of each in its joint's own space (studs)
MIDDLE = {"torso": Vector((0, 0, 1.0)), "neck": Vector((0, 0, 0.6)), "arm_sl": Vector((0, 0, -0.55)), "arm_sr": Vector((0, 0, -0.55)),
          "leg_sl": Vector((0, 0, -1.0)), "leg_sr": Vector((0, 0, -1.0))}
#         up at first (m/s), where it ends up, how it lies there (its up, its front), seconds to turn over, bounce
# the block throws torso (low, fast) and head (high) far on, past the log chunk that floats in front of the 'hit' camera; the
# torso passes under the head and lies turned behind it, so nothing is in front of his face; his
# arms are knocked aside: one behind the stone, between it and the trunk, the other in front of the stone. All of them end
# where that camera sees the grass under them (y > -1.2), each its own way round, one after the other
PARTS = {"torso": (0.3, (4.26, -0.64), (_flat(-17), UP), 0.48, 0.20),
         "neck": (1.3, (3.73, -1.14), (_flat(-23), _flat(-113) * 0.94 + UP * 0.34), 0.74, 0.09),
         "arm_sl": (0.2, (1.80, 0.95), (_flat(-72), _flat(198)), 0.62, 0.18),
         "arm_sr": (-0.3, (0.90, -1.04), (_flat(184), -UP), 0.44, 0.20)}
# his legs have nothing on top of them any more: one is swept along and falls backwards, the other falls sideways
#         seconds before it tips, where it ends up, how it lies there, seconds to tip over
LEGS = {"leg_sl": (0.05, (2.55, -0.02), (_flat(28), UP), 0.36),
        "leg_sr": (0.12, (1.77, -0.45), (_flat(97), _flat(187)), 0.34)}     # (its foot off the falling arm's way)
BLOCK_END = (2.43, -0.88)                   # most of its speed is gone; it goes on the same way, past the corner of the stone
DARK_END = (2.08, -1.12)


def _mats(E):
    """Every joint's world matrix, from the pose just set (no waiting for the scene to update)."""
    N = E.N

    def local(o):
        return Matrix.Translation(o.location) @ o.rotation_quaternion.to_matrix().to_4x4()
    root = Matrix.Translation(N.root.location) @ Matrix.Rotation(N.root.rotation_euler.z, 4, "Z") @ Matrix.Scale(E.noob_scale0, 4)
    m = {"pelvis": root @ Matrix.Translation(N.pelvis.location)}
    for name, o in E.burst_parts.items():                                    # the torso comes first
        m[name] = m["pelvis" if name == "torso" or name.startswith("leg") else "torso"] @ local(o)
    return m


def _skin(m):
    """Points on the surface of his torso, arms and head: [(is it an arm, point)]."""
    out = []
    g = [i / 5 - 1 for i in range(11)]
    for name, half in (("torso", (1, 0.5, 1)), ("arm_sl", (0.5, 0.5, 1)), ("arm_sr", (0.5, 0.5, 1))):
        for q in ((x, y, z) for x in g for y in g for z in g):
            if max(abs(v) for v in q) > 0.99:
                out.append((name != "torso", m[name] @ (MIDDLE[name] + Vector([q[i] * half[i] for i in range(3)]))))
    from noob import _classic_r
    for j in range(13):
        z = 1.2 * j / 12
        for i in range(24):
            a = 2 * math.pi * i / 24
            out.append((False, m["neck"] @ Vector((_classic_r(z) * math.cos(a), _classic_r(z) * math.sin(a), z))))
    return out


def ready(E):
    """Before the Noob is posed: the flight and the falls, worked out once from the pose of the contact."""
    R.bpy.context.view_layer.update()                                        # the film's block is read where it is now
    if hasattr(E, "hit_plan"):
        return
    t1 = R.cube_hit_at()
    R._burst_reset(E)
    _set(E, t1)
    m = _mats(E)
    # the flight, planned back from the contact: flat face first, on his face and upper chest
    neck = m["neck"].translation
    p0 = R.gp(E, R.PORTAL) + Vector((0, 0, R.PH / 2))
    way = Vector((neck.x - p0.x, neck.y - p0.y, 0)).normalized()
    across = UP.cross(way)
    th = math.radians(TILT)
    q1 = _basis(-way * math.cos(th) + UP * math.sin(th), way)
    inv, skin = q1.inverted().to_matrix(), _skin(m)

    def touches(d):
        c = neck - way * d + Vector((0, 0, 0.12))
        for arm, x in skin:
            if arm and d > 0.62:
                continue
            q = inv @ (x - c)
            if abs(q.x) < 0.25 and abs(q.y) < 0.25 and abs(q.z) < 0.15:
                return True
        return False
    d = 0.80
    while d > 0.30 and not touches(d):
        d -= 0.005
    p1 = neck - way * (d + 0.005) + Vector((0, 0, 0.12))
    v = (p1 - p0) / FLIGHT + Vector((0, 0, 0.5 * G * FLIGHT))
    pl = {"p0": p0, "v": v, "axis": across, "q1": q1, "pelvis": m["pelvis"]}
    # the falls
    k = E.noob_scale0
    limb = _box((0.5 * k, 0.5 * k, k), 0.07 * k)
    pl["parts"] = {}
    for name, (vz, end, lie, turn, e) in PARTS.items():
        ext = _round(k) if name == "neck" else _box((k, 0.5 * k, k), 0.07 * k) if name == "torso" else limb
        pl["parts"][name] = Fall(m[name] @ MIDDLE[name], m[name].to_quaternion(), _basis(*lie), vz, end, turn, e, ext, E.ground(*end))
    for name, (wait, end, lie, turn) in LEGS.items():
        pl["parts"][name] = Topple(m[name] @ MIDDLE[name], m[name].to_quaternion(), _basis(*lie), wait, end, turn, limb, E.ground(*end))
    pl["block"] = Fall(p1, q1, _basis(UP, way), 1.3, BLOCK_END, 0.72, 0.12, _box((0.25, 0.25, 0.15), 0.02), E.ground(*BLOCK_END))
    q0 = Quaternion(UP, math.radians(35))
    pl["dark"] = Fall(m["torso"] @ MIDDLE["torso"], q0, q0 @ Quaternion((0, 1, 0), math.pi / 2), 0.2, DARK_END, 0.55, 0.2,
                      _box((0.11, 0.11, 0.11), 0.0), E.ground(*DARK_END))
    E.hit_plan = pl


# ------------------------------------------------------------------ the hit
def hit(E, t):
    """'hit': the brace goes on unchanged up to the contact; from there every part is on its own."""
    from ep09_new import NF
    dt = t - R.cube_hit_at()
    if dt < 0:
        _set(E, t)
        return
    t1 = R.cube_hit_at()
    _set(E, t1, face=R.mix_face(_face(clock(t1)), {**OPEN, **NF["shock"], "both_to": -0.3, "both_ti": 0.25}, ss(0.0, 0.08, dt)))
    pl, k = E.hit_plan, E.noob_scale0
    world = {"pelvis": pl["pelvis"]}
    for name, o in E.burst_parts.items():
        c, q = pl["parts"][name].at(dt)
        world[name] = Matrix.Translation(c) @ q.to_matrix().to_4x4() @ Matrix.Scale(k, 4) @ Matrix.Translation(-MIDDLE[name])
        up = "pelvis" if name == "torso" or name.startswith("leg") else "torso"
        loc = world[up].inverted() @ world[name]                             # so nothing inherits the torso's fall
        o.location = loc.translation
        o.rotation_quaternion = loc.to_quaternion()
    c, q = pl["dark"].at(dt)                                                 # the small dark cube that was inside him
    E.dark_cube.location, E.dark_cube.rotation_euler, E.dark_cube.scale = c, q.to_euler(), (1, 1, 1)


# ------------------------------------------------------------------ checking (no render)
def report(E, near=0.06):
    """Every frame of the action (EP2_HITCHECK=1 with the usual command line): the block's place, how much its fall speeds
    up from frame to frame (9.81 / 24 = 0.409 m/s in free flight), and what is closer than `near` to what (0 = touching
    or inside). His own parts and the block are only held against each other after the contact."""
    from mathutils.bvhtree import BVHTree

    def shape(ob):
        me, mw = ob.data, ob.matrix_world
        vs = [mw @ v.co for v in me.vertices]
        return vs, BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in me.polygons])

    def apart(a, z):
        if a[1].overlap(z[1]):
            return 0.0
        best = 9.0
        for (vs, _), (_, tree) in ((a, z), (z, a)):
            if len(vs) > 3000:                                               # the oak: only his points against it
                continue
            for v in vs:
                hit_ = tree.find_nearest(v, best)
                if hit_[0] is not None:
                    best = min(best, hit_[3])
        return best
    body = {n: next(c for c in o.children if c.type == "MESH" and not c.name.endswith("_face")) for n, o in E.burst_parts.items()}
    body.update(block=E.hit_cube, dark=E.dark_cube)
    scene = {"stone": E.pillar, "button": E.button, "pad": E.pad, "trunk": E.upper[0], "leaves": E.upper[1], "drop": E.drop,
             **{f"chunk{i}": c[0] for i, c in enumerate(E.chunks)}}
    t1, last, speed = R.cube_hit_at(), None, None
    for f in range(math.ceil((t1 - FLIGHT) * R.FPS), math.ceil(R.b("respawn") * R.FPS)):
        t = f / R.FPS
        if not on(E, t):                                                     # the film's own frame (KEEP)
            break
        E.frame_t = t
        R.apply(E, t)
        R.bpy.context.view_layer.update()
        p = E.hit_cube.matrix_world.translation.copy()
        now = None if last is None else (p.z - last.z) * R.FPS
        gain = None if now is None or speed is None else speed - now
        last, speed = p, now
        here = {n: shape(o) for n, o in body.items() if o.matrix_world.translation.z > -100}
        around = {n: shape(o) for n, o in scene.items() if o.matrix_world.translation.z > -100}
        close = []
        names = list(here)
        for i, n in enumerate(names):
            low = min(v.z for v in here[n][0]) - E.ground(p.x, p.y)
            if low < -0.03 and t >= t1:
                close.append(f"{n} {low:.2f} under the grass")
            others = dict(around)
            if t >= t1:
                others.update({m: here[m] for m in names[i + 1:]})
            elif n != "block":
                others["block"] = here["block"]
            for m, s in others.items():
                x = apart(here[n], s)
                if x < near:
                    close.append(f"{n}-{m} {x:.2f}")
        print(f"HIT {t:.3f} block ({p.x:.3f}, {p.y:.3f}, {p.z:.3f})", "" if gain is None else f"fall +{gain:.3f} m/s", "; ".join(close),
              flush=True)
