"""Episode 2, 24.42-27.72 s: the portal does not spit out one lonely brick, it spills an unstopped mess from both worlds.

43 pieces, half small Minecraft blocks, half studded plastic, gush out of the swirl in uneven clumps, over and between the
zombies: free arcs at 9.81 m/s2, one to three shrinking bounces, a short slide, rest. None of them touches anybody; the only
one that reaches the Noob is the film's red brick (fix_ep02_0252_b45d), which shoves out of the swirl amid them.

Everything is a pure function of the time. The paths are planned once, at the first apply(), from fixed seeds and from pure
functions of the time only, so every shard plans the same ones. A path that comes too close to somebody or something is drawn
again. Before 24.42 and from 27.72 s on the pieces do not exist (z = -300): the rest of the chapter stays the film's.
"""
import math
import random

from mathutils import Quaternion, Vector

import fix_ep02_0215_64ef as FIX
import fix_ep02_0252_b45d as HIT
from ep10_entrance import ss

R = None                                    # the movie_ep02 module (it sets this when it has loaded)

# the red brick comes last, amid the mess: when it shows, and how far behind the swirl's surface its middle is (movie_ep02
# hands both to HIT). It must show before 'hit_slow' begins: the Noob's brace looks at it from there on
BRICK_SHOWS = 25.02
BRICK_PUSH = [(BRICK_SHOWS, 0.42), (25.10, 0.20), (25.14, 0.23), (25.21, 0.08), (25.60, 0.0)]

SEED = 9731
G = 9.81
UP = Vector((0, 0, 1))
STEP = 0.02                                 # how finely the paths are checked (s)

# when each piece is let go, after b('hit_see'): a gush, then uneven clumps
LAUNCH = [0.020, 0.024, 0.027, 0.040, 0.046, 0.050, 0.052, 0.075, 0.079, 0.083, 0.087, 0.110, 0.114, 0.135, 0.148, 0.156,
          0.175, 0.183, 0.230, 0.239, 0.244, 0.330, 0.338, 0.349, 0.440, 0.452, 0.585, 0.598,
          0.660, 0.672, 0.790, 0.995, 1.010, 1.023, 1.330, 1.345, 1.700, 1.860,
          0.280, 0.290, 0.460, 0.600, 0.800]                                    # the late ones of the close-up (LATE)
# where it goes: C past the Noob at the left of the close-up, S past him at its right, R the grass right of the portal,
# L the last ones, seen at the left of 'hit'; all the others M, in front of the portal
KIND = {0: "C", 4: "C", 8: "C", 11: "C", 5: "S", 13: "S", 2: "R", 7: "R", 10: "R", 16: "R", 18: "R", 20: "R", 36: "L", 37: "L",
        38: "C", 39: "C", 40: "S", 41: "S", 42: "C"}
# when those of the close-up are seen in it (film seconds)
SEEN = {0: 25.333, 4: 25.417, 8: 25.375, 11: 25.458, 5: 25.333, 13: 25.458,
        38: 25.59, 39: 25.65, 40: 25.80, 41: 25.99, 42: 26.11}
# the mess goes on in the close-up: planned after all the others, whose paths stay as they are; down again by 26.6 s
LATE = {38: "Bright orange", 39: "cobble", 40: "Bright blue", 41: "planks", 42: "Institutional white"}
INSTEAD = {"S": "C", "C": "M", "R": "M", "L": "M"}                      # no free path of that kind: this kind
TRIES = {"C": 5000, "S": 3000, "R": 4000, "L": 2000, "M": 2500}

PITCH = 0.13                                # from stud to stud
#         studs along x and y, height ("round": one stud on a cylinder)
PLASTIC = [("2x2", (2, 2), 0.16), ("plate", (2, 3), 0.06), ("round", None, 0.13), ("1x2", (1, 2), 0.16), ("2x3", (2, 3), 0.16),
           ("plate", (2, 2), 0.06), ("round", None, 0.10)]
COLORS = ["Bright blue", "Bright yellow", "Bright orange", "Lime green", "Institutional white", "Medium stone grey"]
BLOCKS = ["grass", "planks", "dirt", "cobble"]


# ------------------------------------------------------------------ the pieces
def _plastic(name):
    from roblox import BRICK, lin
    m = R.bpy.data.materials.get("spill_" + name)
    if m:
        return m
    m = R.bpy.data.materials.new("spill_" + name)
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*lin(BRICK[name]), 1)
    bs.inputs["Roughness"].default_value = 0.45                          # as the film's red brick
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = 0.35
    return m


def _ring(d, z):
    return [Vector((d / 2 * math.cos(a), d / 2 * math.sin(a), z)) for a in (2 * math.pi * i / 12 for i in range(12))]


def _box(x, y, z):
    return [Vector((a * x / 2, b_ * y / 2, c * z / 2)) for a in (-1, 1) for b_ in (-1, 1) for c in (-1, 1)]


def _brick(E, k, kind, color):
    from roblox import make_part
    _, studs, h = kind
    mat, col = _plastic(color), E.sc.collection
    top, sd = 0.03, 0.6 * PITCH
    if studs is None:
        ob = make_part(col, f"spill_{k}", (0.20, 0.20, h), color, mat, shape="cyl")
        at, sd, pts = [(0.0, 0.0)], 0.11, _ring(0.20, -h / 2) + _ring(0.20, h / 2)
    else:
        nx, ny = studs
        ob = make_part(col, f"spill_{k}", (nx * PITCH, ny * PITCH, h), color, mat)
        at = [((i - (nx - 1) / 2) * PITCH, (j - (ny - 1) / 2) * PITCH) for i in range(nx) for j in range(ny)]
        pts = _box(nx * PITCH, ny * PITCH, h)
    for i, (x, y) in enumerate(at):
        st = make_part(col, f"spill_{k}_stud_{i}", (sd, sd, top + 0.02), color, mat, shape="cyl")
        st.parent = ob
        st.location = (x, y, h / 2 + top / 2 - 0.01)
        pts += [p + Vector((x, y, 0)) for p in _ring(sd, h / 2 + top)]
    return ob, pts


def _block(E, k, what, s):
    from props import block_item
    if what == "grass":
        get = R.bpy.data.materials.get
        ob = block_item({"top": get("w_grass_top"), "default": get("w_grass_side"), "bottom": get("w_dirt")}, size=s,
                        name=f"spill_{k}")
        E.sc.collection.objects.link(ob)
        me = ob.data                                                      # its green edge at the top of every side
        uv = me.uv_layers[0]
        for p in me.polygons:
            if abs(p.normal.z) > 0.5:
                continue
            across = UP.cross(p.normal)
            for li in p.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = (1.0 if co.dot(across) > 0 else 0.0, 1.0 if co.z > 0 else 0.0)
    else:
        mat = {"dirt": lambda: R.bpy.data.materials.get("w_dirt"),
               "planks": lambda: R._blockmat("w_oak_planks", E.spill_assets, "oak_planks.png", rough=0.8, spec=0.25),
               "cobble": lambda: R._blockmat("w_cobblestone", E.spill_assets, "cobblestone.png", rough=0.85, spec=0.25)}[what]()
        ob = R._cube(E, f"spill_{k}", s, mat)
        R._uv_full(ob)
    return ob, _box(s, s, s)


def build(E, assets):
    """Only the objects, hidden. Its own random generators: nothing else in the chapter is drawn differently."""
    E.spill_assets = assets
    E.spill = []
    n_block = n_brick = 0
    for k in range(len(LAUNCH)):
        rnd = random.Random(SEED * 100 + k)
        near = KIND.get(k) in ("C", "S")
        # both worlds in every clump, never strictly in turn
        if k in LATE:
            what, flat = LATE[k], Quaternion()
            ob, pts = _block(E, k, what, 0.24) if what in BLOCKS else _brick(E, k, PLASTIC[0], what)
        elif (k + (k // 5)) % 2 == 0:
            what = BLOCKS[(n_block + n_block // 4) % 4]
            ob, pts = _block(E, k, what, rnd.uniform(0.18, 0.22) if near else rnd.uniform(0.20, 0.34))
            flat = Quaternion()
            n_block += 1
        else:
            kind = PLASTIC[n_brick % len(PLASTIC)]
            if near and kind[1] == (2, 3):
                kind = PLASTIC[0]
            what = f"{kind[0]} {COLORS[(n_brick + n_brick // 6) % len(COLORS)]}"
            ob, pts = _brick(E, k, kind, COLORS[(n_brick + n_brick // 6) % len(COLORS)])
            flat = Quaternion((1, 0, 0), math.pi / 2) if kind[2] > 0.15 and rnd.random() < 0.35 else Quaternion()    # on its side
            n_brick += 1
        ob.rotation_mode = "QUATERNION"
        ob.location = (0, 0, -300)
        E.spill.append({"ob": ob, "pts": pts, "r": max(p.length for p in pts), "what": what, "late": k in LATE,
                        "flat": Quaternion(UP, rnd.uniform(0, 2 * math.pi)) @ flat, "path": None, "t0": None})


# ------------------------------------------------------------------ one path
def _low(q, pts):
    """How far below its middle the piece reaches when it is turned like this."""
    m = Vector(q.to_matrix()[2])
    return -min(m.dot(p) for p in pts)


class Path:
    """A free arc, one to three smaller ones, a short slide: all of it known from the start speed and the spin."""

    def __init__(self, pc, p, v, floor, rnd, soft=False):
        self.flat, self.phases, self.ok = pc["flat"], [], False
        pts = pc["pts"]
        up = rnd.uniform(0.22, 0.30) if soft else rnd.uniform(0.27, 0.38)     # what a bounce leaves of the speed up ...
        on = rnd.uniform(0.25, 0.35) if soft else rnd.uniform(0.42, 0.55)     # ... and along the grass
        ahead = UP.cross(Vector((v.x, v.y, 0)))
        if ahead.length < 1e-3:
            return
        self.axis = (ahead.normalized() + Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(-0.5, 0.5)))).normalized()
        s = math.sqrt(max(0.0, v.z ** 2 + 2 * G * (p.z - floor - 0.12)))
        hops = [max(0.35, up * s)]
        while len(hops) < 3 and hops[-1] * up > 0.30:
            hops.append(hops[-1] * up)
        spin = rnd.uniform(5.0, 11.0)
        turns = [spin * (v.z + s) / G] + [spin * 0.55 ** (i + 1) * max(0.06, 2 * h / G) for i, h in enumerate(hops)]
        left, t = sum(turns), 0.0
        for i, a in enumerate(turns):
            after = left - a if i < len(turns) - 1 else 0.0
            z = floor + _low(self._q(after), pts)
            d = v.z ** 2 + 2 * G * (p.z - z)
            if d < 0:
                return
            T = (v.z + math.sqrt(d)) / G
            if T < 0.02:
                return
            self.phases.append((t, T, p.copy(), v.copy(), left, left - after))
            hit = G * T - v.z
            p = p + v * T
            p.z = z
            v = Vector((v.x * on, v.y * on, up * hit))
            t, left = t + T, after
        self.down, self.t1, self.p1 = self.phases[0][1], t, p
        flat = Vector((v.x, v.y, 0))
        go = min(0.30, 0.30 * flat.length)                                    # the slide starts as fast as it comes in
        self.slide = flat.normalized() * go if go > 1e-4 else Vector((0, 0, 0))
        self.Ts = 2 * go / flat.length if go > 1e-4 else 0.0
        self.rest, self.t_rest, self.ok = p + self.slide, t + self.Ts, True

    def _q(self, left):
        return Quaternion(self.axis, -left) @ self.flat

    def at(self, dt):
        """(place, rotation, is it off the grass) `dt` seconds after it is let go."""
        if dt < self.t1:
            for t, T, p, v, left, a in self.phases:
                if dt < t + T:
                    x = max(0.0, dt - t)
                    return R.T._ballistic(p, v, x), self._q(left - a * x / T), True
        u = min(1.0, (dt - self.t1) / self.Ts) if self.Ts > 0 else 1.0
        return self.p1 + self.slide * (1 - (1 - u) ** 2), self.flat.copy(), False


# ------------------------------------------------------------------ what is in the way
def _view(loc, look, lens):
    """The picture of a camera: p -> (x, y, how deep), x and y -1..1 across the picture."""
    f = (look - loc).normalized()
    r = f.cross(UP).normalized()
    u = r.cross(f)
    w = 18.0 / lens
    h = w * 9 / 16

    def see(p):
        d = p - loc
        z = d.dot(f)
        if z < 0.05:
            return 9.0, 9.0, z
        return d.dot(r) / (z * w), d.dot(u) / (z * h), z

    def point(x, y, z):
        return loc + f * z + r * (x * z * w) + u * (y * z * h)
    see.loc, see.point = loc, point
    return see


class Around:
    """Everybody and everything the pieces must keep clear of, at every checked moment."""

    def __init__(self, E):
        from mathutils.bvhtree import BVHTree
        b = R.b
        self.E, self.t0, self.t1 = E, b("hit_see"), b("respawn")
        self.floor = E.ground(-2.0, 1.0)
        n = int((self.t1 - self.t0) / STEP)
        self.times = [self.t0 + i * STEP for i in range(n + 1)]
        self.z, self.s = [], []
        for t in self.times:
            row = []
            for k in range(3):
                st = R.zombie_state(E, k, t)
                if st is not None and "p" in st:
                    a = st["p"].to_2d()
                    row.append((a, a + FIX._axes(st["yaw"])[0] * 1.45))
            self.z.append(row)
            self.s.append(R.steve_spot(E, t).to_2d())
        # the cameras of the three shots, as movie_ep02._cam has them
        noob = R.gp(E, R.NOOB_BTN)
        a, m = R.portal_mouth(E), noob + Vector((0, 0, 1.3))
        mid = a.lerp(m, 0.55)
        d = Vector(((m - a).x, (m - a).y, 0)).normalized()
        loc = mid + Vector((d.y, -d.x, 0)) * 7.5 + Vector((0, 0, -1.6))
        loc.z = max(loc.z, E.ground(loc.x, loc.y) + 1.2)
        self.see = _view(loc, mid + Vector((0, 0, 0.6)), 24)
        head = noob + Vector((0, 0, 1.66))
        f = FIX._axes(HIT._film_yaw(E))[0].to_3d()
        self.slow = _view(R._front_of(head, f, 2.3, -1.1, -0.15), head, 30)
        self.hit = noob + Vector((0.7, -3.9, 1.2))
        # the red brick
        self.brick0 = R.gp(E, R.PORTAL) + HIT.RELEASE
        end = Vector((1.25, -0.45, self.floor + 1.55))
        self.brick_v = (end - self.brick0) / HIT.FLIGHT + UP * (0.5 * G * HIT.FLIGHT)
        # what stands or hangs still
        self.stone = R.PILLAR.to_2d() + Vector((0.5, 0.5))                   # its middle, as portal() puts it
        self.oak = []
        for ob in E.upper[:2]:
            vs = [ob.matrix_world @ v.co for v in ob.data.vertices]
            self.oak.append(BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in ob.data.polygons]))
        self.bits = [(Vector(c[0].location), c[4] * 0.87) for c in E.chunks if c[4] >= 0.22]
        base = E.tree_foot + Vector((-0.1, -0.2, 0))
        self.bits.append((Vector((base.x, base.y, E.ground(base.x, base.y) + 0.7)), 0.30))       # the drop, wherever it bobs
        self.paths, self.rests = [], []

    def brick(self, t):
        if HIT.clock(t) < HIT.SHOWS or t > R.cube_hit_at():
            return None
        return R.T._ballistic(self.brick0, self.brick_v, max(0.0, t - (R.cube_hit_at() - HIT.FLIGHT)))

    def frame(self, p, r):
        P, w, h = R.PORTAL, R.PW / 2, R.PH
        x, z = p.x - P.x, p.z - self.floor
        if not (P.y - 0.5 - r < p.y < P.y + 0.5 + r) or abs(x) > w + r or z > h + r:
            return False
        return not (abs(x) <= w - 1 - r and 1 + r <= z <= h - 1 - r)

    def body(self, i, p, r, late=False):
        """Steve, the zombies with their arms held out, the Noob."""
        a, z = p.to_2d(), p.z - self.floor
        if z - r < 2.1 and (a - self.s[i]).length < 0.55 + r:
            return True
        if z - r < 2.5:
            for q0, q1 in self.z[i]:
                if (a - q0).length < 0.55 + r:
                    return True
                d = q1 - q0
                u = min(1.0, max(0.0, (a - q0).dot(d) / d.length_squared))
                if z + r > 0.75 and (a - q0 - d * u).length < 0.62 + r:
                    return True
        t = self.times[i]
        if t >= R.b("hit"):                                                  # his parts fly here
            return (a - Vector((2.1, -0.7))).length < 2.3
        n = R.NOOB_BTN.to_2d().lerp(HIT.STAND, ss(25.68, 26.05, HIT.clock(t)))
        return z - r < (2.25 if late and HIT.clock(t) < 26.2 else 2.6) and (a - n).length < 1.25 + r

    def thing(self, p, r, moving):
        z = p.z - self.floor
        S, P = self.stone, R.PAD
        d = Vector((max(0.0, abs(p.x - S.x) - 0.5), max(0.0, abs(p.y - S.y) - 0.5), max(0.0, z - 1.17)))
        if d.length < r + 0.05:
            return True
        if z - r < 0.16 and math.hypot(p.x - P.x, p.y - P.y) < 0.90 + r:
            return True
        if any((p - c).length < s + r + 0.03 for c, s in self.bits):
            return True
        if moving and p.x > -3.0:
            return any(tree.find_nearest(p, r + 0.05)[0] is not None for tree in self.oak)
        return False

    def lens(self, t, p, r, air, late=False):
        """Too near a camera, or in front of the Noob's face in his close-up."""
        if t < R.b("hit_slow"):
            return (p - self.see.loc).length < 1.2 + r
        if t >= R.b("hit"):
            return (p - self.hit).length < 0.7 + r
        if (p - self.slow.loc).length < 0.7 + r:
            return True
        x, y, z = self.slow(p)
        if abs(y) > 1.1 or z <= 0:
            return False
        if late:                                                             # never before him; off the air when the red brick comes
            return (z < 2.8 and -0.85 < x < 1.1) or (air and HIT.clock(t) > 26.58 and abs(x) < 1.1 and p.z - self.floor > r + 0.03)
        return (z < 2.8 and abs(x) < 0.35) or (air and HIT.clock(t) > 26.2 and abs(x) < 0.60)

    def seen_from_portal_side(self, p, r):
        """In 'hit_see': in the picture, and not behind a zombie, Steve, the stone or the Noob."""
        x, y, z = self.see(p)
        if abs(x) > 0.95 or y < -0.97 or y > 0.95:
            return False
        i = int(0.72 / STEP)
        who = [(q0, 0.45) for q0, _ in self.z[i]] + [(self.s[i], 0.38), (self.stone, 0.62), (R.NOOB_BTN.to_2d(), 0.60)]
        for q, w in who:
            bx, _, bz = self.see(Vector((q.x, q.y, self.floor + 1.0)))
            if bz < z and abs(bx - x) < w / (bz * 0.75):
                return False
        return True

    def free(self, pc, path, t0, gap):
        """{moment: place} if nothing is in the way of this path from its launch to the end, else None."""
        r, track = pc["r"], {}
        if any((path.rest - q).length < gap for q in self.rests):
            return None
        still = None
        for i, t in enumerate(self.times):
            if t < t0:
                continue
            p, q, air = path.at(t - t0)
            moving = t - t0 < path.t_rest
            if self.body(i, p, r, pc["late"]) or self.lens(t, p, r, air, pc["late"]):
                return None
            if moving or still is None:
                if self.frame(p, r) or self.thing(p, r, moving):
                    return None
                if air and p.z - _low(q, pc["pts"]) < self.floor - 0.03:
                    return None
                still = None if moving else True
            c = self.brick(t)
            if c is not None and p.y < R.PORTAL.y and (p - c).length < 0.65 + r:
                return None
            track[i] = p
        for r2, other in self.paths:
            for i, p in track.items():
                o = other.get(i)
                if o is not None and p.y < 3.8 and o.y < 3.8 and (p - o).length < 0.85 * (r + r2):
                    return None
        return track


# ------------------------------------------------------------------ the plan
def _draw(A, pc, k, kind, t0, rnd):
    """One try: a path of this kind, or None."""
    P, r, w = R.PORTAL, pc["r"], R.PW / 2 - 1
    lo, hi = P.x - w + r + 0.01, P.x + w - r - 0.01                       # inside the opening
    if kind == "C":
        hi = lo + 0.7                                                     # only from there past the frame and past Steve
    elif kind == "R":
        hi = lo + 2.4
    y0 = P.y + r + (rnd.uniform(0.02, 0.05) if kind in "CR" else rnd.uniform(0.02, 0.25))            # wholly behind the swirl
    p0 = Vector((rnd.uniform(lo, hi), y0, A.floor + rnd.uniform(1.0 + r + 0.05, 5.4)))
    if kind in "CS":
        # through a point of the close-up at a moment of it, then on to the grass
        if kind == "C":
            y = (-0.35, 0.20) if SEEN.get(k, 0) > 26 else (-0.28, 0.75)       # the last one low: it is soon down
            at = A.slow.point(rnd.uniform(-0.93, -0.72), rnd.uniform(*y), rnd.uniform(3.0, 4.6))
        else:
            z = (3.0, 4.6) if pc["late"] else (2.2, 4.2)                      # behind him
            at = A.slow.point(rnd.uniform(0.50, 0.93), rnd.uniform(-0.10, 0.60), rnd.uniform(*z))
        T = R.b("hit_slow") + SEEN.get(k, 25.40) - HIT.SLOW0 - t0
    else:
        x, y = {"R": ((-1.3, 0.7), (2.1, 3.05)), "L": ((-1.9, 0.2), (0.1, 2.9)), "M": ((-6.2, -1.1), (-2.2, 2.7))}[kind]
        at = Vector((rnd.uniform(*x), rnd.uniform(*y), A.floor + 0.8 * r))
        T = rnd.uniform(*{"R": (0.46, 0.68), "L": (0.60, 0.80), "M": (0.55, 1.05)}[kind])
    v = (at - p0) / T + UP * (0.5 * G * T)
    if v.z < -0.8 or v.z > 6.5:
        return None                                                       # it gushes out, it does not drop down
    path = Path(pc, p0, v, A.floor, rnd, soft=kind in "CSR")
    if not path.ok or path.rest.x > (9.0 if kind in "CS" else 6.9) or path.rest.x < -6.6 or path.rest.y < -4.0:
        return None
    if kind in "CS" and path.down < T:
        return None
    if kind == "R":
        p = path.at(R.b("hit_see") + 0.726 - t0)[0]
        if t0 < R.b("hit_see") + 0.2 and (p.z - A.floor > 0.8 or p.x < P.x + w + 0.8 or not A.seen_from_portal_side(p, r)):
            return None                                                   # seen low right of the portal at 25.15
    return path


def plan(E):
    was, E.film = getattr(E, "film", False), False
    try:
        R.bpy.context.view_layer.update()
        A = Around(E)
        order = sorted(range(len(LAUNCH)), key=lambda k: (k in LATE, "CSRLM".index(KIND.get(k, "M")), k))      # the hardest first
        for k in order:
            pc = E.spill[k]
            t0 = R.b("hit_see") + LAUNCH[k]
            rnd = random.Random(SEED + 7919 * (k + 1))
            kind, found = KIND.get(k, "M"), None
            while kind and found is None:
                n = TRIES[kind]
                for i in range(n):
                    path = _draw(A, pc, k, kind, t0, rnd)
                    if path is None:
                        continue
                    track = A.free(pc, path, t0, 0.45 if i < 0.6 * n else 0.34)
                    if track is not None:
                        found = path
                        break
                else:
                    kind = INSTEAD.get(kind)
            pc["kind"], pc["t0"], pc["path"] = kind, t0, found            # (no free path at all: it stays hidden)
            if found is not None:
                A.paths.append((pc["r"], track))
                A.rests.append(found.rest)
    finally:
        E.film = was
    E.spill_around = A


# ------------------------------------------------------------------ every frame
def on(E, t):
    return R.b("hit_see") <= t < R.b("respawn") and not getattr(E, "film", False)


def apply(E, t):
    if not on(E, t):
        for pc in E.spill:
            pc["ob"].location = (0, 0, -300)
        return
    if not hasattr(E, "spill_around"):
        plan(E)
    for pc in E.spill:
        ob, path = pc["ob"], pc["path"]
        if path is None:
            ob.location = (0, 0, -300)
        elif t < pc["t0"]:
            # inside the block under the swirl: no shadow, and the way up from there is behind the swirl
            ob.location = (path.phases[0][2].x, R.PORTAL.y, E.ground(R.PORTAL.x, R.PORTAL.y) + 0.5)
            ob.rotation_quaternion = path.at(0.0)[1]
        else:
            ob.location, ob.rotation_quaternion = path.at(t - pc["t0"])[:2]


# ------------------------------------------------------------------ checking (no render)
def report(E):
    """EP2_HITCHECK=1: the plan, then every frame with the real meshes: what a piece touches, what sinks or hovers."""
    from mathutils.bvhtree import BVHTree
    bpy = R.bpy

    def tree(obs, dg=None, by=None):
        vs, fs = [], []
        for o in obs:
            ev = o.evaluated_get(dg) if dg else o
            me = ev.to_mesh() if dg else o.data
            m = (by @ ev.matrix_world) if by is not None else o.matrix_world
            n = len(vs)
            vs += [m @ v.co for v in me.vertices]
            fs += [tuple(i + n for i in p.vertices) for p in me.polygons]
            if dg:
                ev.to_mesh_clear()
        return vs, BVHTree.FromPolygons(vs, fs)
    if not hasattr(E, "spill_around"):
        E.frame_t = R.b("hit_see")
        R.apply(E, E.frame_t)
    A = E.spill_around
    for k, pc in enumerate(E.spill):
        p = pc["path"]
        if p is None:
            print(f"SPILL {k} {pc['what']}: NO FREE PATH, hidden", flush=True)
        else:
            print(f"SPILL {k} {pc['what']} {KIND.get(k, 'M')}->{pc['kind']} out {HIT.clock(pc['t0']):.3f} down "
                  f"{HIT.clock(pc['t0'] + p.down):.3f} rest {HIT.clock(pc['t0'] + p.t_rest):.3f} at ({p.rest.x:.2f}, {p.rest.y:.2f})",
                  flush=True)
    still = {"stone": E.pillar, "button": E.button, "pad": E.pad, "trunk": E.upper[0], "leaves": E.upper[1], "drop": E.drop,
             **{f"chunk{i}": c[0] for i, c in enumerate(E.chunks)}}
    noob = {n: [c for c in o.children if c.type == "MESH"] for n, o in E.burst_parts.items()}
    bad = 0
    for f in range(math.ceil(R.b("hit_see") * R.FPS), math.ceil(R.b("respawn") * R.FPS)):
        t = f / R.FPS
        E.frame_t = t
        R.apply(E, t)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        others = {n: tree([o])[1] for n, o in still.items() if o.matrix_world.translation.z > -100}
        others["frame"] = tree(E.PP.blocks)[1]
        others["Steve"] = tree([o for o in E.S.rig.all_objects if o.type == "MESH" and not o.hide_render], dg, E.S.holder.matrix_world)[1]
        for k in range(3):
            others[f"zombie{k}"] = tree(list(E.Z[k].boxes.values()))[1]
        for n, obs in noob.items():
            others["Noob " + n] = tree(obs)[1]
        if E.hit_cube.location.z > -100:
            others["red brick"] = tree([E.hit_cube] + list(E.hit_cube.children))[1]
        air = low = seen = 0
        said = []
        see = A.see if t < R.b("hit_slow") else (A.slow if t < R.b("hit") else None)
        for k, pc in enumerate(E.spill):
            if pc["path"] is None or t < pc["t0"]:
                continue
            vs, tr = tree([pc["ob"]] + list(pc["ob"].children))
            p, _, fly = pc["path"].at(t - pc["t0"])
            z = min(v.z for v in vs) - A.floor
            if p.y < R.PORTAL.y:
                air, low = air + fly, low + (not fly)
                if see is not None:
                    x, y, d = see(p)
                    seen += d > 0 and abs(x) < 1 and abs(y) < 1
            if z < -0.04 or (not fly and z > 0.04):
                said.append(f"{k} {'sinks' if z < 0 else 'hovers'} {z:.2f}")
            said += [f"{k} touches {n}" for n, o in others.items() if tr.overlap(o)]
        bad += len(said)
        print(f"SPILL {t:.3f} flying {air} on the grass {low} in the picture {seen}", "; ".join(said), flush=True)
    print(f"SPILL touches, sinks and hovers: {bad}", flush=True)
