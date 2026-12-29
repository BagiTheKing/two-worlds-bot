"""Episode 2, 24.42-27.72 s: the red block really falls on the Noob, and he really comes apart.

The portal holds the block, straining half out of the swirl, then spits it out: one free arc at 9.81 m/s2 in real time,
a constant sideways speed and a constant spin, fastest as it hits. The Noob sees it, his smile goes, he steps away, leans
off, ducks and throws his arms up. Nothing reacts before the contact (R.cube_hit_at()). Then his six parts come apart
whole, each thrown on by the hit and then left to 9.81 m/s2, one small bounce, friction and rest on the grass (class Fall).
Only while `on` is true, up to the cut to the respawn; the film's own state stays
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
# Where it leaves the swirl (from the portal's foot) and how long it flies. Low and to the right, thrown up and over (its top
# is about 2.5 m, far under the leaves): so it comes down flat enough to be in the close-up from about 26.6 s to the cut.
RELEASE = Vector((1.55, 0.0, 1.60))
FLIGHT = 0.86
ASIDE = 0.18                                # it comes in this far to his left of his neck: past his raised right arm
SPIN = 6.0                                  # rad/s, tumbling forward
TILT = 10.0                                 # its flat face meets him leaning back by this much
SHOWS = 24.544                              # it starts to push out of the swirl
STAND = Vector((1.70, -0.54))              # his step: square between the stone (x < 1.5) and the trunk (x > 2, y > 0), so
YAW = -90.0                                 # that both arms go up beside his head clear of the bark, and stay in the picture
SINK_HEAD, SINK_CHEST = 0.20, 0.14          # the duck (studs): his head between his shoulders, his chest down on his hips
LEG, HIP_W = 0.769, 0.1923                  # his leg, and its hip from the middle (= half its thickness)
UP = Vector((0, 0, 1))


def clock(t):
    return t - R.b("hit_slow") + SLOW0


def on(E, t):
    """Up to the cut to the respawn: no picture of the film's old break-up is kept."""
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
# both arms straight up, one on each side of his head, his face and upper chest open between them. His right one (at the left
# of the close-up) goes up sideways, past the stone and the trunk, and stands almost upright; his left one goes up in front,
# tipped a little forward, so that from the south ('hit') it does not hide his whole face
ARM_SL = [(25.70, (80, 25)), (26.04, (74, 4)), (26.22, (76, 0)), (26.45, (172, -13)), (26.56, (169, -13))]
ARM_SR = [(25.70, (40, 70)), (26.05, (24, 40)), (26.18, (20, 24)), (26.46, (-8, 158)), (26.57, (-8, 152))]
LEAN = [(25.50, 0), (25.72, 3), (26.05, 0), (26.24, 5), (26.50, -7), (26.62, -6)]        # (more: his shoulder is in the trunk)
SIDE = [(25.70, 0), (26.05, 0), (26.24, 3), (26.50, -10), (26.62, -8)]                   # - is to his left: off its line
GAZE = [(25.48, (0.0, 0.0)), (25.57, (-0.9, 0.8)), (25.68, (-0.9, 0.8)), (25.92, (-0.4, 0.6)), (26.30, (-0.4, 0.6)),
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
    return {"leg_sr": (1, FIX._foot([a + l0 * HIP_W, STAND + f1 * 0.04 + l1 * (HIP_W + 0.13)], [(25.70, 25.87)], c, 0.05)),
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


def _box(half, r):
    """Half the height of a (rounded) box when it is turned by m."""
    return lambda m: sum(abs(m[2][i]) * (half[i] - r) for i in range(3)) + r


def _round(k):
    """The same for his head: a cylinder with round edges."""
    return lambda m: 0.3 * k * (math.sqrt(max(0.0, 1 - m[2][2] ** 2)) + abs(m[2][2]) + 1)


def _lie(q, rests):
    """q tipped over the shortest way onto the nearest of its stable sides: `rests` are the directions of the part's own
    space that may point down (None: his round head, anywhere round its side)."""
    down = -UP
    d = q.inverted() @ down
    if rests is None:
        side = Vector((d.x, d.y, 0))
        side = side.normalized() if side.length > 1e-3 else Vector((0, 1, 0))
    else:
        side = max((Vector(r) for r in rests), key=lambda r: r.dot(d))
    return (q @ side).rotation_difference(down) @ q


class Fall:
    """One rigid thing let go at dt = 0 with nothing but its start speed `v` and its spin (rad/s, world): its middle on its
    own arc at 9.81 m/s2 and a constant spin until it touches the grass; one small bounce, also at 9.81 m/s2, in which it
    tips onto its nearest stable side; then it slides to a stop by friction and lies still."""
    AFTER, SLIDE, FRICTION = 0.35, 0.4, 9.0      # what the grass leaves of its sideways speed, twice; and m/s2 to the stop

    def __init__(self, c0, q0, v, spin, bounce, half, ext, rests, ground):
        self.c0, self.q0, self.v, self.half, self.ext = Vector(c0), q0.copy(), Vector(v), half, ext
        spin = Vector(spin)
        self.rate, self.axis = spin.length, spin.normalized()
        self.ground = ground(self.c0.x, self.c0.y)                           # (the grass is flat all round here)
        self.sunk = min(0.0, self.c0.z - ext(q0.to_matrix()) - self.ground)  # a foot a little in the grass comes out of it
        t = 0.05
        while t < 2.0 and not (self.v.z < G * t and self._arc(t).z <= self._low(t)):
            t += 0.002
        self.land = t
        self.q_land = self._q(t)
        self.touch = self._arc(t)
        self.touch.z = self._low(t)
        self.up = bounce * (G * t - self.v.z)
        self.q_end = _lie(Quaternion(self.axis, self.rate * self.up / G) @ self.q_land, rests)
        if self.q_land.dot(self.q_end) < 0:
            self.q_end.negate()
        self.z_end = self.ground + ext(self.q_end.to_matrix())
        self.hop = max(0.04, (self.up + math.sqrt(max(0.0, self.up ** 2 + 2 * G * (self.touch.z - self.z_end)))) / G)
        flat = Vector((self.v.x, self.v.y, 0))
        self.flat, self.slide = flat * self.AFTER, flat * (self.AFTER * self.SLIDE)
        self.stop = self.slide.length / self.FRICTION
        self.boxes = [self.box(d) for d in CHECK]

    def _q(self, dt):
        return Quaternion(self.axis, self.rate * dt) @ self.q0

    def _arc(self, dt):
        return self.c0 + self.v * dt - UP * (0.5 * G * dt * dt)

    def _low(self, dt):
        return self.ground + self.sunk * max(0.0, 1 - dt / 0.1) + self.ext(self._q(dt).to_matrix())

    def at(self, dt):
        if dt < self.land:
            p = self._arc(dt)
            p.z = max(p.z, self._low(dt))
            return p, self._q(dt)
        u = min(dt - self.land, self.hop)
        q = self.q_land.slerp(self.q_end, u / self.hop)
        p = self.touch + self.flat * u
        p.z = max(self.touch.z + self.up * u - 0.5 * G * u * u, self.ground + self.ext(q.to_matrix()))
        w = min(dt - self.land - self.hop, self.stop)
        if w > 0:
            p += self.slide * (w - 0.5 * w * w / self.stop)
            p.z = self.z_end
        return p, q

    def box(self, dt):
        c, q = self.at(dt)
        return c, [q @ Vector(a) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], self.half


# ------------------------------------------------------------------ keeping them apart
CHECK = [i / 48 for i in range(1, 40)]           # when the falls are held against each other and the set (s after the contact)
CLEAR = 0.03                                     # m


def _solid(ob):
    """A thing of the set as a box: (middle, axes, half sizes)."""
    lo, hi = Vector(ob.bound_box[0]), Vector(ob.bound_box[6])
    mw = ob.matrix_world
    q, s = mw.to_quaternion(), mw.to_scale()
    return (mw @ ((lo + hi) / 2), [q @ Vector(a) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1))],
            [abs((hi[i] - lo[i]) * s[i]) / 2 for i in range(3)])


def _gap(a, z):
    """How far two boxes are apart (below 0: how deep they are in each other)."""
    d = z[0] - a[0]
    far = d.length - Vector(a[2]).length - Vector(z[2]).length
    if far > CLEAR:
        return far
    best = -9.0
    for n in a[1] + z[1] + [p.cross(q) for p in a[1] for q in z[1]]:
        if n.length < 1e-3:
            continue
        n = n.normalized()
        best = max(best, abs(n.dot(d)) - sum(h * abs(n.dot(x)) for bx in (a, z) for h, x in zip(bx[2], bx[1])))
    return best


# The push of the hit: heading (degrees from +x; the block itself comes in at about -50, straight at the camera beyond him, so
# they are thrown to the right of that: on along its travel, away from the portal, past the lens), speed (m/s; the head and
# the chest get the most), up (m/s), spin (rad/s, world), how much of its fall a bounce gives back. The block hits him high:
# chest and head tip over backwards, the legs are left behind and topple the other way, the arms go over to either side. The
# right arm drops between the stone and the trunk. The block gives him most of its speed and falls on just past the stone.
#          heading, speed, up, spin, bounce
THROW = {"block": (-50, 2.0, 0.4, None, 0.15),
         "torso": (-4, 3.1, 0.4, (0, 2.2, 0), 0.20),
         "neck": (5, 4.6, 0.3, (0, 2.0, 1.2), 0.10),
         "leg_sl": (4, 1.7, 1.1, (0, -3.7, 0), 0.25),
         "leg_sr": (4, 1.9, 1.25, (0, -4.9, 0), 0.25),
         "arm_sr": (-9, 2.0, 0.0, (0, -2.4, 0), 0.14),
         "arm_sl": (-88, 0.5, 0.0, (-2.9, 0, 0), 0.12)}


def _throw(name, c0, q0, spin, shape, others, solids, ground):
    """The fall nearest to THROW[name] that stays clear of the set and of those already thrown."""
    head, speed, up, own, bounce = THROW[name]
    best = None
    for turn in (0, 4, -4, 8, -8, 12, -12):
        for k in (1.0, 0.92, 1.08, 0.84, 1.16):
            a = math.radians(head + turn)
            fall = Fall(c0, q0, (math.cos(a) * speed * k, math.sin(a) * speed * k, up), own or spin, bounce, *shape, ground)
            cost = 0.0005 * abs(turn) + 0.02 * abs(k - 1)
            for i, dt in enumerate(CHECK):
                near = list(solids)
                if dt > 0.15:                                                # (they start from the same joints)
                    near += [o.boxes[i] for o in others]
                cost += sum(max(0.0, CLEAR - _gap(fall.boxes[i], n)) for n in near)
            if best is None or cost < best[0]:
                best = (cost, fall)
    return best[1]


# his parts: the middle of each in its joint's own space (studs)
MIDDLE = {"torso": Vector((0, 0, 1.0)), "neck": Vector((0, 0, 0.6)), "arm_sl": Vector((0, 0, -0.55)), "arm_sr": Vector((0, 0, -0.55)),
          "leg_sl": Vector((0, 0, -1.0)), "leg_sr": Vector((0, 0, -1.0))}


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
    p0 = R.gp(E, R.PORTAL) + RELEASE
    way = Vector((neck.x - p0.x, neck.y - p0.y, 0)).normalized()
    aim = neck - UP.cross(way) * ASIDE
    way = Vector((aim.x - p0.x, aim.y - p0.y, 0)).normalized()
    across = UP.cross(way)
    th = math.radians(TILT)
    q1 = _basis(-way * math.cos(th) + UP * math.sin(th), way)
    inv, skin = q1.inverted().to_matrix(), _skin(m)

    def touches(d):
        c = aim - way * d + Vector((0, 0, 0.12))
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
    p1 = aim - way * (d + 0.005) + Vector((0, 0, 0.12))
    v = (p1 - p0) / FLIGHT + Vector((0, 0, 0.5 * G * FLIGHT))
    pl = {"p0": p0, "v": v, "axis": across, "q1": q1, "pelvis": m["pelvis"]}
    # the falls: each from its place at the contact, with the push of the hit
    k = E.noob_scale0
    sides, faces = [(1, 0, 0), (-1, 0, 0)], [(0, 1, 0), (0, -1, 0)]
    limb = ((0.5 * k, 0.5 * k, k), _box((0.5 * k, 0.5 * k, k), 0.07 * k), sides + faces)
    shapes = {"block": ((0.25, 0.25, 0.15), _box((0.25, 0.25, 0.15), 0.02), [(0, 0, -1)]),
              "torso": ((k, 0.5 * k, k), _box((k, 0.5 * k, k), 0.07 * k), faces),
              "neck": ((0.6 * k,) * 3, _round(k), None)}
    set_ = [E.pillar, E.button, E.pad, E.upper[0]] + [c[0] for c in E.chunks]
    solids = [_solid(o) for o in set_ if o.matrix_world.translation.z > -100]
    # the log that bobs and turns under the oak: all the room it takes, so that every render process finds the same falls
    solids.append((E.tree_foot + Vector((-0.1, -0.2, 0.7)), [Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))],
                   [0.18, 0.18, 0.2]))
    falls = {}
    for name in THROW:                                                       # the block first: the others keep out of its way
        c0, q0 = (p1, q1) if name == "block" else (m[name] @ MIDDLE[name], m[name].to_quaternion())
        falls[name] = _throw(name, c0, q0, across * 2.2, shapes.get(name, limb), list(falls.values()), solids, E.ground)
    pl["block"], pl["parts"] = falls.pop("block"), falls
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
    pl, k = E.hit_plan, E.noob_scale0
    hurt = {**OPEN, **NF["shock"], "both_to": -0.3, "both_ti": 0.25}
    _set(E, t1, face=R.mix_face(_face(clock(t1)), hurt, ss(0.0, 0.08, dt)))
    world = {"pelvis": pl["pelvis"]}
    for name, o in E.burst_parts.items():
        c, q = pl["parts"][name].at(dt)
        world[name] = Matrix.Translation(c) @ q.to_matrix().to_4x4() @ Matrix.Scale(k, 4) @ Matrix.Translation(-MIDDLE[name])
        up = "pelvis" if name == "torso" or name.startswith("leg") else "torso"
        loc = world[up].inverted() @ world[name]                             # so nothing inherits the torso's fall
        o.location = loc.translation
        o.rotation_quaternion = loc.to_quaternion()
    E.dark_cube.location = (0, 0, -300)                                      # only he and the block are seen here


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
