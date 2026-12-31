"""Episode 2, 26.88-27.71 s: the red block knocks the Noob apart, and everything really falls.

fix_ep02_0252_b45d (HIT) brings the block to him and holds his brace; up to the contact (R.cube_hit_at(), 26.864 s) nothing
here changes a picture. From the contact on this module replaces HIT's arcs, which were thrown up so as to end in the old
slow-motion picture. Now six parts, the block and the dark cube each get one knock along the block's way and then only
9.81 m/s2 in real time: a free flight with a steady spin (Fall), one low hop, a tip onto a face, friction, rest. The legs are
not thrown: they topple over their own lowest edge (Topple). Our last picture is 27.667 s; from 27.708 s on (the last one
before the cut, HIT.KEEP = 1) every picture is the film's own.

No stepped simulation while rendering: the paths are solved once, in ready(), from the exact pose of the contact and from
fixed seeds. Many knocks are drawn, each is held against the stone, the trunk, the log chunks and the other parts, and the
best set is kept. A path is then a pure function of the time.
"""
import math
import random

from mathutils import Matrix, Quaternion, Vector

import fix_ep02_0252_b45d as HIT
from ep10_entrance import ss

R = None                                    # the movie_ep02 module (it sets this when it has loaded)

SEED = 9269
G = 9.81
UP = Vector((0, 0, 1))
DOWN = Vector((0, 0, -1))
GRIP = 0.6                                  # friction on the grass
FINE = 240                                  # steps per second in the solved tables
END = 0.81                                  # from the contact to our last picture (27.667 s) and its blur
CHECK = [i / 48 for i in range(39)] + [END]
FREE = 0.25                                 # what is joined at the contact has this long to come apart

ATTEMPTS = 10
ORDER = ("torso", "leg_sr", "leg_sl", "neck", "arm_sr", "block", "arm_sl", "dark")
TRIES = {"torso": 12, "leg_sr": 40, "leg_sl": 60, "neck": 220, "arm_sr": 140, "block": 140, "arm_sl": 100, "dark": 80}
# the knocks: turned from the block's way towards +x (degrees), m/s sideways, m/s up, rad/s, what the hop leaves of the fall,
# how much it also turns about the upright (the block meets him left of his middle, which twists his head round to us)
KNOCK = {"torso": ((15, 48), (1.2, 1.9), (0.2, 0.7), (2.2, 3.9), (0.05, 0.10), (0.0, 0.3)),
         "neck": ((10, 45), (2.4, 3.4), (0.3, 0.9), (3.2, 8.0), (0.20, 0.20), (0.4, 4.0)),
         "arm_sr": ((20, 52), (0.9, 1.8), (0.0, 0.6), (3.0, 7.0), (0.12, 0.18), (-0.3, 0.3)),
         "arm_sl": ((-50, 10), (0.4, 1.1), (0.0, 0.3), (2.6, 5.0), (0.12, 0.18), (-0.3, 0.3))}
# which way a leg falls (degrees), rad/s. The near one: his hips are kicked from under his chest as that tips back, which
# takes its top along to the west, onto the free grass before the stone, broadside to us
TOPPLE = {"leg_sr": ((-180, -100), (3.0, 4.6)), "leg_sl": ((0, 43), (3.4, 4.8))}
# where each would lie best in the picture. From about x 2.9 to 3.6 the film's hovering log chunk is in front: all but the
# head stay left of it, the head goes past it
IDEAL = {"torso": (2.4, -0.65), "neck": (3.8, -0.95), "arm_sr": (2.4, -1.15), "arm_sl": (1.8, -0.3), "leg_sr": (1.1, -0.9),
         "leg_sl": (2.5, 0.1), "block": (1.55, -1.25), "dark": (1.75, -0.7)}
WEIGH = 60                                  # an overlap of 1 m in one checked moment
FAULT = 20.0                                # on top, once: it is inside something, never gets over its edge, or lies off its floor
MORE = 20                                   # so many further seeds while the best set still has such a fault


# ------------------------------------------------------------------ the shapes (metres, about their middle)
class Shape:
    """A box with rounded edges (half sizes, radius) and the faces it can come to rest on."""

    def __init__(self, half, r, faces):
        self.h, self.r, self.flat = Vector(half), r, [Vector(f) for f in faces]
        self.i = Vector([v - r for v in half])
        self.far = self.i.length + r
        x, y, z = half
        self.pts = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]                  # its outline

    def reach(self, x, y, z):
        """How far it reaches along a unit direction of its own space."""
        return abs(x) * self.i.x + abs(y) * self.i.y + abs(z) * self.i.z + self.r

    def point(self, x, y, z):
        """The point that reaches farthest along it (the middle of an edge or a face that lies square to it)."""
        return Vector([0.0 if abs(n) < 1e-4 else math.copysign(i, n) for n, i in zip((x, y, z), self.i)]) + self.r * Vector((x, y, z))

    def inertia(self, a):
        """Per kilogram, about an axis through its middle."""
        x, y, z = (v * v for v in self.h)
        return (a.x * a.x * (y + z) + a.y * a.y * (x + z) + a.z * a.z * (x + y)) / 3

    def faces(self, q):
        return self.flat


class Head(Shape):
    """The classic head: an upright drum with round shoulders. It rests on either end, or anywhere on its side."""

    def __init__(self, k):
        super().__init__((0.6 * k,) * 3, 0.3 * k, [(0, 0, 1), (0, 0, -1)])
        self.d = 0.3 * k
        self.far = self.d * math.sqrt(2) + self.r
        ring = [(math.cos(a), math.sin(a)) for a in (math.pi * i / 6 for i in range(12))]
        self.pts = [(r * k * x, r * k * y, z * k) for r, z in ((0.6, 0.3), (0.6, -0.3), (0.4, 0.58), (0.4, -0.58)) for x, y in ring]

    def reach(self, x, y, z):
        return self.d * (math.hypot(x, y) + abs(z)) + self.r

    def point(self, x, y, z):
        s = math.hypot(x, y)
        p = Vector((self.d * x / s, self.d * y / s, 0)) if s > 1e-4 else Vector((0, 0, 0))
        if abs(z) > 1e-4:
            p.z = math.copysign(self.d, z)
        return p + self.r * Vector((x, y, z))

    def faces(self, q):
        d = q.inverted() @ DOWN
        side = Vector((d.x, d.y, 0))
        return self.flat + [side.normalized() if side.length > 1e-3 else Vector((0, 1, 0))]


class Brick(Shape):
    """The red block with its four studs."""

    def __init__(self):
        super().__init__((0.25, 0.25, 0.15), 0.02, [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1)])

    def _stud(self, x, y, z):
        return 0.12 * (abs(x) + abs(y)) + 0.075 * math.hypot(x, y) + 0.215 * z

    def reach(self, x, y, z):
        return max(super().reach(x, y, z), self._stud(x, y, z))

    def point(self, x, y, z):
        if self._stud(x, y, z) <= super().reach(x, y, z):
            return super().point(x, y, z)
        s = max(1e-6, math.hypot(x, y))
        return Vector((math.copysign(0.12, x) + 0.075 * x / s, math.copysign(0.12, y) + 0.075 * y / s, 0.215))


SIDES = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)]


def _shapes(k):
    limb = Shape((0.5 * k, 0.5 * k, k), 0.07 * k, SIDES)
    return {"torso": Shape((k, 0.5 * k, k), 0.07 * k, [(0, 1, 0), (0, -1, 0)]), "neck": Head(k), "arm_sl": limb, "arm_sr": limb,
            "leg_sl": limb, "leg_sr": limb, "block": Brick(), "dark": Shape((0.11,) * 3, 0.0, SIDES + [(0, 0, 1), (0, 0, -1)])}


def _turn(axis, a, q):
    return Quaternion(axis, a) @ q


def _low(shape, q):
    """How far below its middle it reaches when it is turned like this."""
    r = q.to_matrix()[2]
    return shape.reach(-r[0], -r[1], -r[2])


# ------------------------------------------------------------------ one path
def _first(gap, t0, t1, step):
    """The first moment from t0 on at which `gap` is closed."""
    t = t0
    while t < t1 and gap(t) > 0:
        t += step
    if t <= t0:
        return t0
    a, c = t - step, t
    for _ in range(18):
        m = 0.5 * (a + c)
        if gap(m) > 0:
            a = m
        else:
            c = m
    return c


def _rest_turn(shape, q, spin):
    """(axis, angle) of the turn that brings a face flat onto the grass: the smallest one that goes on with the spin."""
    s = Vector((spin.x, spin.y, 0))
    s = s.normalized() if s.length > 1e-4 else Vector((1, 0, 0))
    best = None
    for n in shape.faces(q):
        w = q @ n
        ax = w.cross(DOWN)
        size = ax.length
        ang = math.atan2(size, w.dot(DOWN))
        ax = ax / size if size > 1e-5 else s.copy()
        score = ang + 1.2 * (1 - ax.dot(s)) * min(1.0, ang / 0.3)
        if best is None or score < best[0]:
            best = (score, ax, ang)
    return best[1], best[2]


def _tip(shape, q0, axis, turn, w):
    """It tips over the point it stands on, which does not slide: [(angle, how far its middle has gone in x, in y)] every
    1/FINE s, and whether it would really have got over its balance point. Its weight brakes it up to there and pulls it on
    from there, so the angle grows faster and faster until the face is flat."""
    rows, phi, x, y, stuck = [(0.0, 0.0, 0.0)], 0.0, 0.0, 0.0, False
    while phi < turn - 1e-6 and len(rows) < 1.5 * FINE:
        m = _turn(axis, phi, q0).to_matrix()
        r = m[2]
        p = m @ shape.point(-r[0], -r[1], -r[2])                             # from its middle to where it touches
        rise = -axis.cross(p).z                                              # how fast its middle goes up as it turns
        w -= G * rise / (shape.inertia(m.transposed() @ axis) + p.length_squared - p.dot(axis) ** 2) / FINE
        if w < 0.8:
            stuck = stuck or (rise > 0 and turn - phi > 0.15)
            w = 0.8
        a = min(turn, phi + w / FINE)
        p2 = Quaternion(axis, a - phi) @ p
        x, y, phi = x + p.x - p2.x, y + p.y - p2.y, a
        rows.append((phi, x, y))
    return rows, stuck


class Fall:
    """One rigid thing let go at the contact with a speed and a spin. at(dt) -> (place, rotation)."""

    off = 0.0

    def __init__(self, shape, start, v, axis, rate, floor, hop):
        self.shape, self.floor = shape, floor
        self.c0, self.q0 = start[0].copy(), start[1].copy()
        self.v, self.axis, self.rate = Vector(v), axis.normalized(), rate

        def gap(t):
            c, q = self._fly(t)
            return c.z - floor - _low(shape, q)
        self.T1 = _first(gap, 1 / 120, 1.5, 1 / 120)
        # one low hop, already turning towards the face it will lie on
        self.c1, self.q1 = self._fly(self.T1)
        low1 = _low(shape, self.q1)
        self.c1.z = floor + low1
        up = hop * max(0.0, G * self.T1 - v.z)
        self.v1 = Vector((0.5 * v.x, 0.5 * v.y, up))
        self.axis2, turn = _rest_turn(shape, self.q1, self.axis)
        low2 = _low(shape, _turn(self.axis2, turn, self.q1))
        long_ = (up + math.sqrt(up * up + 2 * G * max(0.0, low1 - low2))) / G
        self.rate2 = min(0.85 * rate, 0.9 * turn / max(long_, 1e-3))

        def gap2(t):
            return low1 + up * t - 0.5 * G * t * t - _low(shape, _turn(self.axis2, self.rate2 * t, self.q1))
        self.T2 = 0.0 if gap2(1 / FINE) <= 0 else _first(gap2, 1 / FINE, 0.6, 1 / FINE)
        # then it stands on an edge and tips
        part = self.rate2 * self.T2
        self.c2 = self.c1 + self.v1 * self.T2
        self.q2 = _turn(self.axis2, part, self.q1)
        self._settle(max(0.0, turn - part), self.rate2 if self.T2 > 0 else 0.6 * rate, Vector((self.v1.x, self.v1.y)))

    def _settle(self, turn, w, v):
        self.rows, self.stuck = _tip(self.shape, self.q2, self.axis2, turn, w)
        if len(self.rows) > 1:                                               # it goes on at the speed it comes in with
            v = v - Vector((self.rows[1][1], self.rows[1][2])) * FINE
        self.v2, self.brake = v, GRIP * G
        self.Ts = v.length / self.brake
        self.t_flat = self.T1 + self.T2 + (len(self.rows) - 1) / FINE
        self.t_rest = max(self.t_flat, self.T1 + self.T2 + self.Ts)

    def _fly(self, dt):
        return self.c0 + self.v * dt + Vector((0, 0, -0.5 * G * dt * dt)), _turn(self.axis, self.rate * dt, self.q0)

    def _lie(self, u):
        x = min(u * FINE, len(self.rows) - 1.0)
        i = min(int(x), max(0, len(self.rows) - 2))
        a, c = self.rows[i], self.rows[min(i + 1, len(self.rows) - 1)]
        f = x - i
        q = _turn(self.axis2, a[0] + (c[0] - a[0]) * f, self.q2)
        s = min(u, self.Ts)
        go = self.v2 * (s - 0.5 * s * s / self.Ts) if self.Ts > 1e-6 else Vector((0, 0))
        return Vector((self.c2.x + a[1] + (c[1] - a[1]) * f + go.x, self.c2.y + a[2] + (c[2] - a[2]) * f + go.y,
                       self.floor + _low(self.shape, q) + self.off * (1 - ss(0.0, FREE, u)))), q

    def at(self, dt):
        if dt <= 0:
            return self.c0.copy(), self.q0.copy()
        if dt < self.T1:
            return self._fly(dt)
        u = dt - self.T1
        if u < self.T2:
            return self.c1 + self.v1 * u + Vector((0, 0, -0.5 * G * u * u)), _turn(self.axis2, self.rate2 * u, self.q1)
        return self._lie(u - self.T2)

    def phase(self, dt):
        if dt < self.T1:
            return "falls"
        if dt < self.T1 + self.T2:
            return "hops"
        return "tips" if dt < self.t_flat else "slides" if dt < self.t_rest else "lies"


class Topple(Fall):
    """A leg: knocked off balance, it turns about its lowest edge, which stays where it is on the grass."""

    def __init__(self, shape, start, way, rate, floor):
        self.shape, self.floor = shape, floor
        self.c0, self.q0 = start[0].copy(), start[1].copy()
        self.T1 = self.T2 = 0.0
        self.c2, self.q2 = self.c0, self.q0
        self.off = self.c0.z - floor - _low(shape, self.q0)                  # (his pose has them a hair off the grass)
        best = None
        for n in shape.flat:                                                 # the side that looks most that way
            w = self.q0 @ n
            turn = (way - math.atan2(w.y, w.x) + math.pi) % (2 * math.pi) - math.pi
            if best is None or abs(turn) < abs(best[0]):
                best = (turn, w)
        turn, w = best
        ax = w.cross(DOWN)
        flat = Quaternion(UP, turn) @ Quaternion(ax.normalized(), math.atan2(ax.length, w.dot(DOWN)))
        if flat.w < 0:
            flat.negate()
        self.axis2, angle = flat.to_axis_angle()
        self.axis, self.rate = self.axis2, rate
        self._settle(angle, rate, Vector((0, 0)))
        self.v2, self.Ts, self.t_rest = Vector((0, 0)), 0.0, self.t_flat


# ------------------------------------------------------------------ what is in the way
def _state(c, q):
    m = q.to_matrix()
    return (c, *(Vector((m[0][i], m[1][i], m[2][i])) for i in range(3)))


def _depth(sa, a, sb, z):
    """How deep two of them are in each other (0: apart)."""
    d = z[0] - a[0]
    best = 9.0
    axes = [d.normalized() if d.length > 1e-5 else UP, *a[1:], *z[1:]]
    axes += [c.normalized() for c in (u.cross(v) for u in a[1:] for v in z[1:]) if c.length > 1e-3]
    for n in axes:
        s = d.dot(n)
        if s < 0:
            n, s = -n, -s
        x = sa.reach(n.dot(a[1]), n.dot(a[2]), n.dot(a[3])) + sb.reach(-n.dot(z[1]), -n.dot(z[2]), -n.dot(z[3])) - s
        if x <= 0:
            return 0.0
        best = min(best, x)
    return best


# ------------------------------------------------------------------ outlines in the picture (convex, counter-clockwise)
def _hull(pts):
    pts = sorted(set(pts))

    def side(ps):
        out = []
        for p in ps:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) <= (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]):
                out.pop()
            out.append(p)
        return out[:-1]
    return side(pts) + side(pts[::-1])


def _area(poly):
    return 0.5 * sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(poly, poly[1:] + poly[:1]))


def _shared(poly, other):
    """The area two outlines have in common."""
    for a, c in zip(other, other[1:] + other[:1]):
        ex, ey = c[0] - a[0], c[1] - a[1]
        out = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            dp, dq = (ex * (v[1] - a[1]) - ey * (v[0] - a[0]) for v in (p, q))
            if dp >= 0:
                out.append(p)
            if (dp >= 0) != (dq >= 0):
                f = dp / (dp - dq)
                out.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))
        poly = out
        if len(poly) < 3:
            return 0.0
    return _area(poly)


FRAME = [(-0.97, -0.97), (0.97, -0.97), (0.97, 0.97), (-0.97, 0.97)]


class Around:
    """What stands there, the camera, and how everything is placed at the contact."""

    def __init__(self, E, pl):
        self.ground, self.floor = E.ground, E.ground(HIT.STAND.x, HIT.STAND.y)
        self.shapes = _shapes(E.noob_scale0)
        self.start = {n: (c.copy(), q.normalized()) for n, (c, q) in {**pl["parts"], "block": pl["block"], "dark": pl["dark"]}.items()}
        self.first = {n: _state(*s) for n, s in self.start.items()}
        u = pl["v"] - UP * (G * HIT.FLIGHT)
        self.speed, self.way = u.length, math.atan2(u.y, u.x)                # the block's, as it strikes
        self.cam = R.gp(E, R.NOOB_BTN) + Vector((0.7, -3.9, 1.2))
        self.still, none = [], Quaternion()

        def box(name, c, half, q=none):
            self.still.append((name, Shape(half, 0.0, SIDES), _state(Vector(c), q)))
        stone = R.gp(E, R.PILLAR + Vector((0.5, 0.5, 0)))
        box("stone", stone + Vector((0, 0, 0.5)), (0.5, 0.5, 0.5))
        box("button", stone + Vector((0, 0, 1.08)), (0.21, 0.21, 0.08))
        vs = [E.upper[0].matrix_world @ v.co for v in E.upper[0].data.vertices]
        lo, hi = (Vector([f(v[i] for v in vs) for i in range(3)]) for f in (min, max))
        box("trunk", (lo + hi) / 2, (hi - lo) / 2)
        d = E.tree_foot + Vector((-0.1, -0.2, 0))
        box("drop", (d.x, d.y, E.ground(d.x, d.y) + 0.7), (0.177, 0.177, 0.195))               # wherever it bobs and turns
        for i, ch in enumerate(E.chunks):
            if ch[0].location.z > -100:
                box(f"chunk{i}", ch[0].location, (ch[4] / 2,) * 3, ch[0].rotation_euler.to_quaternion())
        # the chunks before the action hide what is behind them: (how deep, outline)
        self.front = [(self.see(s[0])[2], self.outline(sh, s)) for n, sh, s in self.still
                      if n.startswith("chunk") and 0.5 < self.see(s[0])[2] < 2.9]

    def outline(self, shape, s):
        return _hull([self.see(s[0] + s[1] * x + s[2] * y + s[3] * z)[:2] for x, y, z in shape.pts])

    def hidden(self, shape, s):
        """How much of it (0..1) is behind a chunk."""
        mine, deep = self.outline(shape, s), self.see(s[0])[2]
        return min(1.0, sum(_shared(mine, o) for d, o in self.front if d < deep) / max(1e-6, _area(mine)))

    def see(self, p):
        """Where it is in the picture of 'hit': x and y -1..1, and how deep."""
        d = p - self.cam
        return d.x / (0.75 * d.y), (d.z / d.y + 0.0128) / 0.4219, d.y


# ------------------------------------------------------------------ the choice
def _draw(A, name, rnd, done):
    """One try: a knock, and the whole path that follows from it."""
    shape, start = A.shapes[name], A.start[name]
    if name in TOPPLE:
        (a0, a1), (w0, w1) = TOPPLE[name]
        return Topple(shape, start, math.radians(rnd.uniform(a0, a1)), rnd.uniform(w0, w1), A.floor)
    if name == "block":                                                      # slowed right down, it drops off our side of the stone
        a, up = math.radians(rnd.uniform(-105, -55)), rnd.uniform(0.6, 1.0)
        side = rnd.uniform(0.40, 0.85) * math.sqrt((0.35 * A.speed) ** 2 - up * up)
        rate, hop, twist = rnd.uniform(2.5, 7.0), rnd.uniform(0.10, 0.16), rnd.uniform(-0.3, 0.3)
    elif name == "dark":                                                     # left behind by the chest that held it
        t = done["torso"].v
        a, side = A.way + math.radians(rnd.uniform(-60, 60)), rnd.uniform(0.1, 0.5) * math.hypot(t.x, t.y)
        up, rate, hop, twist = t.z * rnd.uniform(0.3, 1.0), rnd.uniform(3.0, 7.0), 0.15, rnd.uniform(-0.4, 0.4)
    else:
        a, side, up, rate, hop, twist = (rnd.uniform(*x) for x in KNOCK[name])
        a = A.way + math.radians(a)
    push = Vector((math.cos(a), math.sin(a), 0))
    axis = UP.cross(push) + Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), twist))
    return Fall(shape, start, push * side + UP * up, axis, rate, A.floor, hop)


def _judge(A, name, path, placed, best):
    """(how bad, its places at CHECK), or None if it is no better than `best`. A fault loses to any path without one."""
    shape = path.shape
    rest, q = path.at(END)
    x, y = IDEAL[name]
    # it must get over its edge by itself, and the grass where it lands and lies must be as high as its path was solved for
    path.fault = path.stuck or any(abs(A.ground(p.x, p.y) - path.floor) > 0.005 for p in (path.c2, rest))
    bad = 0.2 * math.hypot(rest.x - x, rest.y - y) + FAULT * path.fault
    left = {"block": 1.0, "dark": 1.3, "leg_sr": 0.9}.get(name, 1.6)
    bad += 10 * (max(0.0, left - rest.x) + max(0.0, rest.x - 4.1) + max(0.0, -1.8 - rest.y) + max(0.0, rest.y - 0.6))
    bad += 10 * max(0.0, math.hypot(rest.x - 2.1, rest.y + 0.7) + 0.8 * shape.far - 2.2)       # spill pieces may lie beyond
    if name in TOPPLE:
        bad += 4 * max(0.0, path.t_flat - 0.50)
    elif name == "torso":
        bad += 10 * max(0.0, path.T1 - 0.47) + 12 * max(0.0, path.t_rest - 0.76)
    else:
        bad += 12 * max(0.0, path.T1 - 0.68) + (12 if name == "block" else 3) * max(0.0, path.t_rest - 0.81)
    # the last picture: its whole outline in it, and clear of the outlines of the others
    s = _state(rest, q)
    mine, deep = A.outline(shape, s), A.see(rest)[2]
    size = max(1e-6, _area(mine))
    bad += 6 * max(0.0, 0.95 - _shared(mine, FRAME) / size)
    if bad >= best:
        return None
    for n, sh, tr in placed:
        o = A.outline(sh, tr[-1])
        both = _shared(mine, o)
        lost = both / (size if A.see(tr[-1][0])[2] < deep else max(1e-6, _area(o)))        # of the one behind
        bad += (0.8 if name == "dark" else 2.0) * max(0.0, lost - 0.10)
    if bad >= best:
        return None
    track = [_state(*path.at(dt)) for dt in CHECK]
    down = path.t_flat if name in TOPPLE else path.T1
    late = [s for s, dt in zip(track, CHECK) if dt >= min(down, END)]        # from the grass to the cut
    seen = late[::4] + late[-1:]                                             # (the last picture counts double)
    bad += 4 * sum(A.hidden(shape, s) for s in seen) / len(seen)
    if name == "neck":                                                       # his hurt face, towards us
        away = [max(0.0, 0.65 + s[2].dot((A.cam - s[0]).normalized())) for s in late]
        bad += 5 * sum(away) / len(away) + 5 * away[-1]
    around = [(n, sh, st, None, 0.0) for n, sh, st in A.still]
    around += [(n, sh, None, tr, _depth(shape, A.first[name], sh, A.first[n])) for n, sh, tr in placed]
    inside = name == "dark"                                                  # still hidden in his chest
    for i, dt in enumerate(CHECK):
        if bad >= best:
            return None
        s = track[i]
        for n, sh, st, tr, d0 in around:
            o = st or tr[i]
            near = (s[0] - o[0]).length_squared < (shape.far + sh.far) ** 2
            d = _depth(shape, s, sh, o) if near else 0.0
            if inside and n == "torso":
                inside = d > 0
                continue
            over = d - (d0 + 0.02 if tr is not None and dt <= FREE else 0.003)
            if d > 0 and over > 0:
                bad += WEIGH * over + FAULT * (not path.fault)
                path.fault = True
    bad += 2.0 * inside
    return (bad, track) if bad < best else None


def _plan(E, pl):
    A = Around(E, pl)
    kept = None
    for k in range(ATTEMPTS + MORE):
        if k >= ATTEMPTS and not any(p.fault for p in kept[1].values()):
            break
        rnd = random.Random(SEED * 100 + k)
        total, done, placed, cost = 0.0, {}, [], {}
        for name in ORDER:
            best = None
            for _ in range(TRIES[name]):
                path = _draw(A, name, rnd, done)
                v = _judge(A, name, path, placed, best[0] if best else 1e9)
                if v is not None:
                    best = (v[0], path, v[1])
            total, cost[name], done[name] = total + best[0], best[0], best[1]
            placed.append((name, A.shapes[name], best[2]))
            if kept is not None and total >= kept[0]:
                break
        else:
            kept = (total, done, cost, k)
    pl["parts"] = {n: kept[1][n] for n in pl["parts"]}
    pl["block"], pl["dark"], pl["around"], pl["cost"] = kept[1]["block"], kept[1]["dark"], A, kept[2]
    print(f"FALL plan {kept[3]}: " + ", ".join(f"{n} {c:.2f}" for n, c in kept[2].items()) + "; faults: "
          + (", ".join(n for n, p in kept[1].items() if p.fault) or "none"), flush=True)


# ------------------------------------------------------------------ in the place of HIT's own
_ready, _report = HIT.ready, HIT.report


def _no_film_end(E):
    """HIT.ready wants to know where its arcs end; ours end nowhere in particular. His joints go home, as it expects."""
    R._burst_reset(E)
    return dict.fromkeys([*E.burst_parts, "block", "dark"])


def ready(E):
    """HIT's flight and brace as they are; then what falls, once, from the very pose of the contact."""
    new = not hasattr(E, "hit_plan")
    _ready(E)
    if new:
        _plan(E, E.hit_plan)


def hit(E, t):
    """'hit': HIT's brace up to the contact; from there every part is on its own, up to our last picture."""
    from ep09_new import NF
    t1 = R.cube_hit_at()
    dt = t - t1
    if dt < 0:
        HIT._set(E, t)
        return
    pl, k = E.hit_plan, E.noob_scale0
    hurt = {**HIT.OPEN, **NF["shock"], "both_to": -0.3, "both_ti": 0.25}
    HIT._set(E, t1, face=R.mix_face(HIT._face(HIT.clock(t1)), hurt, ss(0.0, 0.08, dt)))
    world = {"pelvis": pl["pelvis"]}
    for name, o in E.burst_parts.items():                                    # the torso comes first
        c, q = pl["parts"][name].at(dt)
        world[name] = Matrix.Translation(c) @ q.to_matrix().to_4x4() @ Matrix.Scale(k, 4) @ Matrix.Translation(-HIT.MIDDLE[name])
        up = "pelvis" if name == "torso" or name.startswith("leg") else "torso"
        loc = world[up].inverted() @ world[name]                             # so nothing inherits the torso's fall
        o.location = loc.translation
        o.rotation_quaternion = loc.to_quaternion()
    c, q = pl["dark"].at(dt)
    E.dark_cube.location, E.dark_cube.rotation_euler = c, q.to_euler()
    E.dark_cube.scale = (1, 1, 1)


def install():
    """movie_ep02 calls this once everything has loaded. HIT.KEEP = 1: the picture at 27.708 s stays exactly the film's own;
    ours end with 27.667 s. (0 would make that last picture before the cut ours as well.)"""
    HIT.KEEP = 1
    HIT.Arc = lambda start, end, T: start                                    # HIT.ready then only hands us the starts
    HIT._film_end, HIT.ready, HIT.hit, HIT.report = _no_film_end, ready, hit, report


# ------------------------------------------------------------------ checking (no render)
def _handover(E, n=4):
    """The film's first pictures after ours, once coming from our last picture (27.667 s) and once from the film's own: every object
    must stand in the same place, and be shown or hidden alike. What differs: [text]; [] = nothing of ours is left over."""
    first, on = HIT.film_frame(), HIT.on

    def run():
        out = []
        for f in range(first - 1, first + n):
            E.frame_t = f / R.FPS
            R.apply(E, E.frame_t)
            R.bpy.context.view_layer.update()
            if f >= first:                                                   # (what is parked far below is out of sight)
                out.append({o.name: (o.matrix_world.copy(), o.hide_render) for o in R.bpy.context.scene.objects
                            if o.matrix_world.translation.z > -100})
        return out
    ours = run()
    try:
        HIT.on = lambda E_, t: False
        film = run()
    finally:
        HIT.on = on
    bad = []
    for i, (a, c) in enumerate(zip(ours, film)):
        for name in sorted(a.keys() | c.keys()):
            x, y = a.get(name), c.get(name)
            if x is None or y is None or x[1] != y[1] or max(abs(x[0][r][k] - y[0][r][k]) for r in range(4) for k in range(4)) > 1e-4:
                bad.append(f"{(first + i) / R.FPS:.3f} {name}")
    print(f"FALL handover: ours up to {(first - 1) / R.FPS:.3f}, the cut {R.b('respawn'):.3f}, the film's own from {first / R.FPS:.3f}; "
          f"{n} pictures after ours, objects that differ from the film: {len(bad)}", "; ".join(bad), flush=True)
    return bad


def report(E):
    """EP2_HITCHECK=1: HIT's own check, then every picture after the contact from the real meshes: what each part does, how
    much its fall speeds up from picture to picture (0.409 m/s within one flight), its lowest point over the grass under it,
    what is inside what, and how near the nearest spill piece is."""
    from mathutils.bvhtree import BVHTree
    _report(E)

    def shape(obs):
        vs, fs = [], []
        for o in obs:
            n = len(vs)
            vs += [o.matrix_world @ v.co for v in o.data.vertices]
            fs += [tuple(i + n for i in p.vertices) for p in o.data.polygons]
        return vs, BVHTree.FromPolygons(vs, fs)
    pl, t1 = E.hit_plan, R.cube_hit_at()
    paths = {**pl["parts"], "block": pl["block"], "dark": pl["dark"]}
    body = {n: [c for c in o.children if c.type == "MESH" and not c.name.endswith("_face")] for n, o in E.burst_parts.items()}
    body.update(block=[E.hit_cube, *E.hit_cube.children], dark=[E.dark_cube])
    still = {"stone": E.pillar, "button": E.button, "pad": E.pad, "trunk": E.upper[0], "leaves": E.upper[1], "drop": E.drop,
             **{f"chunk{i}": c[0] for i, c in enumerate(E.chunks) if c[0].location.z > -100}}
    for n, p in paths.items():
        e = p.at(END)[0]
        what = f"topples {p.rate:.1f} rad/s" if n in TOPPLE else f"v ({p.v.x:.2f}, {p.v.y:.2f}, {p.v.z:.2f}) {p.rate:.1f} rad/s"
        print(f"FALL {n}: {what}, down {p.T1:.3f}, hop {p.T2:.3f}, flat {p.t_flat:.3f}, rest {p.t_rest:.3f} at ({e.x:.2f}, {e.y:.2f})"
              f"{' STUCK' if p.stuck else ''} cost {pl['cost'][n]:.2f}", flush=True)
    past, wrong = {n: [] for n in paths}, []
    for f in range(math.ceil(t1 * R.FPS), HIT.film_frame()):                 # (from there on it is the film's own)
        t = f / R.FPS
        dt = t - t1
        E.frame_t = t
        R.apply(E, t)
        R.bpy.context.view_layer.update()
        here = {n: shape(obs) for n, obs in body.items()}
        around = {n: shape([o]) for n, o in still.items()}
        said, inside, names = [], [], list(here)
        for i, n in enumerate(names):
            vs, tr = here[n]
            path, ph = paths[n], paths[n].phase(dt)
            mid = E.burst_parts[n].matrix_world @ HIT.MIDDLE[n] if n in E.burst_parts else body[n][0].matrix_world.translation.copy()
            past[n].append((ph, mid.z))
            last = past[n][-3:]
            low = min(vs, key=lambda v: v.z)
            text = f"{n} {ph} z {mid.z:.2f} low {low.z - E.ground(low.x, low.y):+.3f}"
            if len(last) == 3 and len({a for a, _ in last}) == 1 and ph in ("falls", "hops"):
                gain = (2 * last[1][1] - last[0][1] - last[2][1]) * R.FPS
                text += f" fall +{gain:.3f}"
                if abs(gain - G / R.FPS) > 0.005:
                    wrong.append(f"{t:.3f} {n} fall +{gain:.3f}")
            h = low.z - E.ground(low.x, low.y)
            if dt > FREE and (h < -0.005 or (ph in ("tips", "slides", "lies") and h > 0.02)):
                wrong.append(f"{t:.3f} {n} {'sinks' if h < 0 else 'hovers'} {h:+.3f}")
            if n in TOPPLE:
                text += f" turned {math.degrees(path.rows[min(len(path.rows) - 1, int(dt * FINE))][0]):.0f}"
            far = min(((pc["ob"].matrix_world.translation - mid).length - pc["r"] - path.shape.far for pc in E.spill
                       if pc["path"] is not None and t >= pc["t0"]), default=9.0)
            said.append(text + (f" spill {far:.2f}" if far < 0.3 else ""))
            hits = [m for m, s in {**around, **{m: here[m] for m in names[i + 1:]}}.items() if tr.overlap(s[1])]
            inside += [f"{n}-{m}" for m in hits]
            wrong += [f"{t:.3f} {n} in {m}" for m in hits if m in around or dt > FREE]
        print(f"FALL {t:.3f} (+{dt:.3f})", "; ".join(said), "| INSIDE:", ", ".join(inside) or "nothing", flush=True)
    end = (HIT.film_frame() - 1) / R.FPS - t1                                # our last picture
    A, e = pl["around"], paths["neck"].at(end)
    face = -(e[1] @ Vector((0, 1, 0))).dot((A.cam - e[0]).normalized())
    print(f"FALL last picture: his face {face:+.2f} (1 = straight at us); in the frame / behind a chunk: " + ", ".join(
        f"{n} {_shared(o, FRAME) / _area(o):.0%}/{A.hidden(p.shape, s):.0%}" for n, p in paths.items()
        for s in [_state(*p.at(end))] for o in [A.outline(p.shape, s)]), flush=True)
    print(f"FALL faults after the first {FREE} s: {len(wrong)}", "; ".join(wrong), flush=True)
    _handover(E)
