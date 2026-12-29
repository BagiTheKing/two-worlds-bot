"""Episode 2, 24.42-27.72 s: the red block really falls on the Noob, and he really comes apart.

The portal holds the block, straining half out of the swirl, then spits it out: one free arc at 9.81 m/s2 in real time,
a constant sideways speed and a constant spin, fastest as it hits. The Noob sees it, his smile goes, he steps away, leans
off, ducks and throws his arms up. Nothing reacts before the contact (R.cube_hit_at()). Then his six parts come apart
whole, each on its own arc at 9.81 m/s2 (with one bounce where it fits) into the film's own picture at the end of the shot.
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
FLIGHT = 0.75                               # the block's time in the air (longer: a higher lob, into the oak's leaves)
SPIN = 6.0                                  # rad/s, tumbling forward
TILT = 10.0                                 # its flat face meets him leaning back by this much
SHOWS = 24.544                              # it starts to push out of the swirl
STAND = Vector((1.70, -0.36))              # his step: square between the stone (x < 1.5) and the trunk (x > 2), so that
YAW = -90.0                                 # he can stay near the middle of the picture; head and chest south of the trunk
SINK_HEAD, SINK_CHEST = 0.20, 0.14          # the duck (studs): his head between his shoulders, his chest down on his hips
LEG, HIP_W = 0.769, 0.1923                  # his leg, and its hip from the middle (= half its thickness)
UP = Vector((0, 0, 1))
# How many frames at the end of the shot 'hit' stay the film's own. 1: the frame at 27.708 s is exactly the old picture, and
# the parts are thrown so that they arrive in it, turning the way the film turns them (class Fall); the next frame is the
# respawn's shot. Not 2: the film swings his head and arms round his turning torso, about 0.35 m a frame, so between two
# film pictures they would leave their arcs in one step.
KEEP = 1
JOIN = 0.25                                 # s: over the last six frames each fall bends into the film's own motion there


def clock(t):
    return t - R.b("hit_slow") + SLOW0


def film_frame():
    """The first frame after the moment that is the film's own again."""
    return math.ceil(R.b("respawn") * R.FPS) - KEEP


def on(E, t):
    """Half a frame early, so that the motion blur of the film's own frame is the film's too."""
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


def _box(half, r):
    """Half the height of a (rounded) box when it is turned by m."""
    return lambda m: sum(abs(m[2][i]) * (half[i] - r) for i in range(3)) + r


def _round(k):
    """The same for his head: a cylinder with round edges."""
    return lambda m: 0.3 * k * (math.sqrt(max(0.0, 1 - m[2][2] ** 2)) + abs(m[2][2]) + 1)


class Fall:
    """One rigid thing let go at dt = 0: its middle on its own arc at 9.81 m/s2 and a constant spin, so thrown that at
    dt = span it is exactly where the film has it (c1, q1). Of the two ways round to q1 it takes the one nearer to `spin`,
    the film's own turning there (rad/s, world). On the way it bounces once on the grass if a bounce that keeps
    at most 0.6 of its speed gets it there; else it is one free arc. It never goes deeper into the grass than its two ends.
    In the last JOIN seconds it eases into the film's own speed (`drift`, m/s) and turning there: no kink at the join."""

    def __init__(self, c0, q0, c1, q1, spin, drift, span, ext, ground, bounce=True):
        self.c0, self.q0, self.span, self.ext = Vector(c0), q0.copy(), span, ext
        c1 = Vector(c1)
        d = q1 @ q0.inverted()
        if d.w < 0:
            d.negate()
        self.axis, self.angle = d.to_axis_angle()
        self.angle = min((self.angle, self.angle - 2 * math.pi), key=lambda a: (self.axis * (a / span) - spin).length)
        self.floor = (ground(self.c0.x, self.c0.y), ground(c1.x, c1.y))
        self.floor = (min(self.floor[0], self.c0.z - ext(q0.to_matrix())), min(self.floor[1], c1.z - ext(q1.to_matrix())))
        self.v = (c1 - self.c0) / span + Vector((0, 0, 0.5 * G * span))
        self.land, best = None, 0.6
        for i in range(35, 96) if bounce else ():
            land = span * i / 100
            left, rest = span - land, self._low(land)
            down = 0.5 * G * land - (rest - self.c0.z) / land                 # its speed as it lands, and as it leaves again
            up = (c1.z - rest) / left + 0.5 * G * left
            if down > 0 and 0 <= up < best * down:
                best, self.land, self.rest, self.up = up / down, land, rest, up
                way = (c1 - self.c0) / (land + 0.6 * left)                    # the grass takes some of its sideways speed
                self.v = Vector((way.x, way.y, G * land - down))
        self.dv = drift - (self._free(span)[0] - self._free(span - 0.002)[0]) / 0.002
        self.dw = spin - self.axis * (self.angle / span)

    def _q(self, dt):
        return Quaternion(self.axis, self.angle * dt / self.span) @ self.q0

    def _low(self, dt):
        return lerp(self.floor[0], self.floor[1], dt / self.span) + self.ext(self._q(dt).to_matrix())

    def at(self, dt):
        dt = min(dt, self.span)
        p, q = self._free(dt)
        u = 1 - (self.span - dt) / JOIN
        if u <= 0:
            return p, q
        w = u * u * (dt - self.span)                                         # 0 at both ends; its slope at the join is 1
        p = p + self.dv * w
        q = Quaternion(self.dw, self.dw.length * w) @ q
        p.z = max(p.z, lerp(self.floor[0], self.floor[1], dt / self.span) + self.ext(q.to_matrix()))
        return p, q

    def _free(self, dt):
        if self.land is None or dt < self.land:
            p = self.c0 + self.v * dt - UP * (0.5 * G * dt * dt)
        else:
            u = dt - self.land
            p = self.c0 + self.v * (self.land + 0.6 * u)
            p.z = self.rest + self.up * u - 0.5 * G * u * u
        p.z = max(p.z, self._low(dt))
        return p, self._q(dt)


# his parts: the middle of each in its joint's own space (studs)
MIDDLE = {"torso": Vector((0, 0, 1.0)), "neck": Vector((0, 0, 0.6)), "arm_sl": Vector((0, 0, -0.55)), "arm_sr": Vector((0, 0, -0.55)),
          "leg_sl": Vector((0, 0, -1.0)), "leg_sr": Vector((0, 0, -1.0))}


def _film_end(E, te):
    """{name: (middle, rotation, spin, drift)} of his parts, the block and the dark cube in the film's own picture at te. The Noob
    is posed again right after this (R.noob); the block is put back here."""
    cube_was = E.hit_cube.location.copy(), E.hit_cube.rotation_euler.copy()

    def pose(t):                                                             # `on` is false from te: the film's own burst
        R.hit_cube(E, t)
        R.noob(E, t)
        R.bpy.context.view_layer.update()
        out = {n: (o.matrix_world @ MIDDLE[n], o.matrix_world.to_quaternion()) for n, o in E.burst_parts.items()}
        for n, o in (("block", E.hit_cube), ("dark", E.dark_cube)):
            out[n] = (o.matrix_world.translation.copy(), o.matrix_world.to_quaternion())
        return out
    step = min(0.01, 0.5 * (R.b("respawn") - te))                            # still inside the shot
    here, soon = pose(te), pose(te + step)
    end = {}
    for n, (c, q) in here.items():
        d = soon[n][1] @ q.inverted()
        if d.w < 0:
            d.negate()
        axis, angle = d.to_axis_angle()
        end[n] = (c, q, axis * (angle / step), (soon[n][0] - c) / step)
    E.hit_cube.location, E.hit_cube.rotation_euler = cube_was
    R._burst_reset(E)
    R.bpy.context.view_layer.update()
    return end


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
    # the falls: each from the contact to its place in the film's next own picture
    k = E.noob_scale0
    te = film_frame() / R.FPS
    end, span = _film_end(E, te), te - t1
    limb = _box((0.5 * k, 0.5 * k, k), 0.07 * k)
    pl["span"], pl["parts"] = span, {}
    for name in E.burst_parts:
        ext = _round(k) if name == "neck" else _box((k, 0.5 * k, k), 0.07 * k) if name == "torso" else limb
        pl["parts"][name] = Fall(m[name] @ MIDDLE[name], m[name].to_quaternion(), *end[name], span, ext, E.ground)
    # (the block goes back over the stone, so it can't bounce on the grass there)
    pl["block"] = Fall(p1, q1, *end["block"], span, _box((0.25, 0.25, 0.15), 0.02), E.ground, bounce=False)
    pl["dark"] = Fall(m["torso"] @ MIDDLE["torso"], Quaternion(UP, math.radians(35)), *end["dark"], span,
                      _box((0.11, 0.11, 0.11), 0.0), E.ground)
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
    shock = {**OPEN, **NF["shock"]}                                          # the film's face, which it has again at the end
    hurt = R.mix_face({**shock, "both_to": -0.3, "both_ti": 0.25}, shock, ss(pl["span"] - 0.3, pl["span"], dt))
    _set(E, t1, face=R.mix_face(_face(clock(t1)), hurt, ss(0.0, 0.08, dt)))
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
