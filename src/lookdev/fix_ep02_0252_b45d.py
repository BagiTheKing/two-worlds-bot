"""Episode 2, 24.42-27.72 s: the red block really falls on the Noob, and he really comes apart.

The portal holds the block, straining half out of the swirl, then spits it out: one free arc at 9.81 m/s2 in real time,
a constant sideways speed and a constant spin, fastest as it hits. The Noob sees it, his smile goes, he steps away, leans
off, ducks and throws his arms up. Nothing reacts before the contact (R.cube_hit_at()). Then his six parts come apart
whole, each thrown on by the hit and then left to 9.81 m/s2: one small bounce, friction, and it lies still on the grass
(class Fall) until the cut to the respawn.
Only while `on` is true; the film's own state stays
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
# is about 2.5 m, far under the leaves): so it comes down flat enough to be in the close-up from about 26.58 s to the cut.
RELEASE = Vector((1.55, 0.0, 1.40))
FLIGHT = 0.90
ABOVE = 0.05                                # its middle meets him this far above his neck: half on his face, half on his chest
ASIDE = 0.18                                # it comes in this far to his left of his neck: past his raised right arm
SPIN = 6.0                                  # rad/s, tumbling forward
TILT = 10.0                                 # its flat face meets him leaning back by this much
SHOWS = 24.544                              # it starts to push out of the swirl
STAND = Vector((1.70, -0.54))              # his step: square between the stone (x < 1.5) and the trunk (x > 2, y > 0), so
YAW = -90.0                                 # that both arms go up beside his head clear of the bark, and stay in the picture
SINK_HEAD, SINK_CHEST = 0.0, 0.40           # the duck (studs): chest, arms and head go down together, his head stays on top
LEG, HIP_W = 0.769, 0.1923                  # his leg, and its hip from the middle (= half its thickness)
UP = Vector((0, 0, 1))


def clock(t):
    return t - R.b("hit_slow") + SLOW0


# None of the shot 'hit' is the film's own any more (its break-up was the thing that was wrong): the respawn's shot is next.
KEEP = 0


def film_frame():
    """The first frame after the moment that is the film's own again."""
    return math.ceil(R.b("respawn") * R.FPS) - KEEP


def on(E, t):
    """Half a frame early at the end, so that the motion blur of the film's own frame is the film's too."""
    end = min(R.b("respawn"), (film_frame() - 0.5) / R.FPS)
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


class Fall:
    """One rigid thing let go at dt = 0 with only a speed v and a spin (rad/s) about `axis`: a free arc at 9.81 m/s2 until it
    meets the grass (t1), one small bounce in which it drops onto its nearest flat side (t2; `flat`: the sides it can lie
    on, as its own axes), then friction, and it lies still (t3)."""

    def __init__(self, c0, q0, v, axis, rate, half, ext, flat, ground):
        self.c0, self.q0, self.v = Vector(c0), q0.copy(), Vector(v)
        self.axis, self.rate, self.half, self.ext, self.ground = Vector(axis), rate, half, ext, ground
        # his feet stand a little in the grass at the contact: they come out of it, they don't jump out
        self.sunk = min(0.0, self.c0.z - ext(q0.to_matrix()) - ground(self.c0.x, self.c0.y))
        self.t1 = 0.0
        while self.t1 < REST:
            self.t1 += 1 / 960
            p = self._free(self.t1)
            if self.v.z < G * self.t1 and p.z <= self._floor(p, self._spun(self.t1)):
                break
        self.touch, self.q1 = self._free(self.t1), self._spun(self.t1)
        self.touch.z = self._floor(self.touch, self.q1)
        # the side it falls onto: the one nearest to where its spin is taking it
        q = self._spun(self.t1 + 0.05)
        up = max((q @ Vector([s * (i == j) for j in range(3)]) for i in flat for s in (1, -1)), key=lambda a: a.z)
        self.q2 = up.rotation_difference(UP) @ q
        if self.q1.dot(self.q2) < 0:
            self.q2.negate()
        self.up = min(BOUNCE * (G * self.t1 - self.v.z), 0.5 * G * max(0.0, REST - 0.12 - self.t1))
        drop = max(0.0, ext(self.q1.to_matrix()) - ext(self.q2.to_matrix()))
        self.t2 = self.t1 + max(0.04, (self.up + math.sqrt(self.up ** 2 + 2 * G * drop)) / G)
        self.v2 = Vector((self.v.x, self.v.y, 0)) * 0.5                       # what each knock on the grass leaves of its speed
        self.v3 = self.v2 * 0.6
        self.t3 = min(self.t2 + self.v3.length / (GRIP * G), max(REST, self.t2 + 0.05))

    def _free(self, dt):
        return self.c0 + self.v * dt - UP * (0.5 * G * dt * dt)

    def _spun(self, dt):
        return Quaternion(self.axis, self.rate * dt) @ self.q0

    def _floor(self, p, q):
        return self.ground(p.x, p.y) + self.ext(q.to_matrix())

    def at(self, dt):
        if dt < self.t1:
            p, q = self._free(dt), self._spun(dt)
        else:
            u, slide = min(dt, self.t2) - self.t1, self.t3 - self.t2
            s = min(max(0.0, dt - self.t2), slide)
            p = self.touch + self.v2 * u + UP * (self.up * u - 0.5 * G * u * u)
            if slide > 1e-6:
                p += self.v3 * (s - s * s / (2 * slide))
            q = self.q1.slerp(self.q2, u / (self.t2 - self.t1))
        low = self._floor(p, q) + self.sunk * max(0.0, 1 - dt / 0.1)
        p.z = low if dt >= self.t2 else max(p.z, low)
        return p, q

    def box(self, dt):
        c, q = self.at(dt)
        return c, [q @ Vector(a) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], self.half


# ------------------------------------------------------------------ keeping them apart
CHECK = [i / 48 for i in range(1, 41)]          # when the falls are held against each other and the set (s after the contact)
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


# What the hit gives each part: heading (degrees from +x; the block comes in at about -50, on towards the camera, so they go
# to the right of that: away from the portal and past the lens), speed along the ground, speed up (m/s; the block comes down
# on him, his legs are knocked out from under him) and spin (rad/s, tumbling forward along the heading). The head and the
# chest get the most; the block has given him most of its own.
#          heading, speed, up, spin
THROW = {"block": (-50, 1.6, -0.5, 2.8),
         "torso": (4, 3.6, -0.6, 3.6),
         "neck": (2, 4.8, -1.3, 3.4),
         "leg_sl": (-6, 1.2, 1.3, 4.9),
         "leg_sr": (0, 1.6, 1.3, 4.1),
         "arm_sr": (-2, 1.6, -0.8, 4.4),
         "arm_sl": (2, 1.4, -0.8, 2.6)}
REST = 0.72                                      # everything lies still this long after the contact (27.58 s)
BOUNCE, GRIP = 0.16, 0.7                         # how much of its fall a bounce gives back; the friction of the grass
NEAREST, FARTHEST = -1.3, 4.65                   # nothing comes to rest nearer to the lens (y) or out of the picture (x)


def _throw(name, c0, q0, shape, others, solids, ground):
    """The fall nearest to the push of the hit that keeps clear of the set, of the lens and of those already thrown."""
    head, speed, up, spin = THROW[name]
    best = None
    for turn, k in [(d, k) for d in (0, -8, 8, -16, 16, -24, 24) for k in (1.0, 0.85, 1.15, 0.7, 1.3)]:
        a = math.radians(head + turn)
        way = Vector((math.cos(a), math.sin(a), 0))
        fall = Fall(c0, q0, way * (speed * k) + UP * up, UP.cross(way), spin, *shape, ground)
        end = fall.at(fall.t3)[0]
        cost = 0.02 * abs(turn) + 0.8 * abs(k - 1) + 3 * max(0.0, NEAREST - end.y) + 3 * max(0.0, end.x - FARTHEST)
        fall.boxes = []
        for dt in CHECK:
            if best is not None and cost >= best[0]:
                break
            here = fall.box(dt)
            fall.boxes.append(here)
            near = list(solids)
            if dt > 0.15:                                                    # (they start from the same joints)
                near += [o.boxes[len(fall.boxes) - 1] for o in others]
            cost += 4 * sum(max(0.0, CLEAR - _gap(here, n)) for n in near)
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
        c = aim - way * d + UP * ABOVE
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
    p1 = aim - way * (d + 0.005) + UP * ABOVE
    v = (p1 - p0) / FLIGHT + Vector((0, 0, 0.5 * G * FLIGHT))
    pl = {"p0": p0, "v": v, "axis": across, "q1": q1, "pelvis": m["pelvis"]}
    # the falls: each from its place at the contact, with what the hit gives it. (half sizes, how high it lies, on which sides)
    k = E.noob_scale0
    limb = ((0.5 * k, 0.5 * k, k), _box((0.5 * k, 0.5 * k, k), 0.07 * k), (0, 1))
    shapes = {"block": ((0.25, 0.25, 0.15), _box((0.25, 0.25, 0.15), 0.02), (2,)),
              "torso": ((k, 0.5 * k, k), _box((k, 0.5 * k, k), 0.07 * k), (1,)),
              "neck": ((0.6 * k,) * 3, _round(k), (0, 1, 2))}
    set_ = [E.pillar, E.button, E.pad, E.upper[0]] + [c[0] for c in E.chunks]
    solids = [_solid(o) for o in set_ if o.matrix_world.translation.z > -100]
    # the log that bobs and turns under the oak: all the room it takes, so that every render process finds the same falls
    solids.append((E.tree_foot + Vector((-0.1, -0.2, 0.7)), [Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))],
                   [0.18, 0.18, 0.2]))
    falls = {}
    for name in THROW:                                                       # the block first: the others keep out of its way
        c0, q0 = (p1, q1) if name == "block" else (m[name] @ MIDDLE[name], m[name].to_quaternion())
        falls[name] = _throw(name, c0, q0, shapes.get(name, limb), list(falls.values()), solids, E.ground)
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
    E.dark_cube.location = (0, 0, -300)                                      # never seen in the hit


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
