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
STAND = Vector((1.70, -0.52))               # his step: off the trunk (x > 2, y > 0) and the stone (x < 1.5, y > -0.5)
YAW = -94.0
LEG, HIP_W = 0.769, 0.1923                  # his leg, and its hip from the middle (= half its thickness)
UP = Vector((0, 0, 1))


def clock(t):
    return t - R.b("hit_slow") + SLOW0


def on(E, t):
    return R.b("hit_see") <= t < R.b("respawn") and not getattr(E, "film", False)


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
ARM_SL = [(25.70, (80, 25)), (26.04, (74, 4)), (26.22, (60, 0)), (26.46, (147, -25)), (26.57, (138, -19))]
ARM_SR = [(25.70, (40, 70)), (26.05, (24, 40)), (26.22, (20, 28)), (26.46, (-12, 169)), (26.57, (-9, 159))]
LEAN = [(25.50, 0), (25.72, 3), (26.05, -1), (26.24, 3), (26.50, -5), (26.62, -3)]
SIDE = [(25.70, 0), (26.05, -2), (26.24, 1), (26.50, -11), (26.62, -8)]                  # - is to his left: off its line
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
    return {"leg_sr": (1, FIX._foot([a + l0 * HIP_W, STAND + f1 * 0.15 + l1 * (HIP_W + 0.11)], [(25.70, 25.87)], c, 0.05)),
            "leg_sl": (-1, FIX._foot([a - l0 * HIP_W, STAND - f1 * 0.16 - l1 * (HIP_W + 0.03)], [(25.89, 26.06)], c, 0.05))}


def _legs(p, yaw, feet):
    """The stiff legs to their spots on the grass: (angles, how far the root goes up or down for them)."""
    f, l_ = FIX._axes(yaw)
    out, num, den, bobs, lift = {}, 0.0, 0.0, [], 0.0
    for key, (side, (foot, up, w)) in feet.items():
        rel = foot - p
        o = math.asin(R._clamp((rel.dot(l_) * side - HIP_W) / LEG, -0.6, 0.6))
        a = math.asin(R._clamp(rel.dot(f) / (LEG * math.cos(o)), -0.6, 0.6))
        bob = LEG * (math.cos(o) * math.cos(a) - 1) + max(0.0, HIP_W * math.sin(abs(a)) - 0.04)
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
    turn, nod = -16.0, 6.0                                                   # chin down, half turned from it
    if duck < 1:
        at = cube_at(E, t)[0]                                                # his face follows the block
        turn = lerp(R._head_to(yaw, root, at, 62), turn, duck)
        nod = lerp(0.9 * R._nod_to(root, at, 1.7), nod, duck)
    pz.update(head_turn=turn, head_nod=nod, head_tilt=3 * duck)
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
    E.N.neck.location.z -= 0.12 * ss(26.27, 26.56, clock(t))                 # his head pulled in between his shoulders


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
        xy = self.c0.to_2d() + self.way * (2 * u - u * u)
        s = max(0.0, dt - self.wait - self.turn)
        z = self.floor + self.ext(q.to_matrix()) + self.sunk * (1 - u) + max(0.0, 0.45 * s - 0.5 * G * s * s)
        return Vector((xy.x, xy.y, z)), q


# his parts: the middle of each in its joint's own space (studs)
MIDDLE = {"torso": Vector((0, 0, 1.0)), "neck": Vector((0, 0, 0.6)), "arm_sl": Vector((0, 0, -0.55)), "arm_sr": Vector((0, 0, -0.55)),
          "leg_sl": Vector((0, 0, -1.0)), "leg_sr": Vector((0, 0, -1.0))}
#         up at first (m/s), where it ends up, how it lies there (its up, its front), seconds to turn over, bounce
# the block throws torso and head on the way it was going (turned off the oak); his arms are knocked aside, one into the
# gap between the stone and the trunk
PARTS = {"torso": (0.25, (3.07, -0.88), (_flat(-12), UP), 0.50, 0.20),
         "neck": (0.6, (3.85, -1.18), (_flat(-27), _flat(-117) * 0.94 + UP * 0.34), 0.68, 0.12),
         "arm_sl": (0.0, (1.77, 0.52), (Vector((-0.05, -1, 0)), Vector((-1, 0.05, 0))), 0.62, 0.18),
         "arm_sr": (-0.1, (1.98, -1.52), (_flat(155), -UP), 0.60, 0.18)}
# his legs have nothing on top of them any more: they tip over the same way, once the torso is off them
#         seconds before it tips, where it ends up, how it lies there, seconds to tip over
LEGS = {"leg_sl": (0.09, (1.96, -0.34), (_flat(-20), UP), 0.33),
        "leg_sr": (0.06, (1.87, -0.86), (_flat(-35), UP), 0.31)}
BLOCK_END = (1.12, -1.42)                   # it glances off his chest, clears the corner of the stone and drops in front
DARK_END = (2.43, -0.80)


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
        c = neck - way * d + Vector((0, 0, 0.05))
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
    p1 = neck - way * (d + 0.005) + Vector((0, 0, 0.05))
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
    pl["block"] = Fall(p1, q1, _basis(UP, way), 1.0, BLOCK_END, 0.70, 0.12, _box((0.25, 0.25, 0.15), 0.02), E.ground(*BLOCK_END))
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
