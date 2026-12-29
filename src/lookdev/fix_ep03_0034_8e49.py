"""The dragon rams the gate: the beam and the upper sides break into obsidian cubes, the purple surface tears and dies.

    build(E, emit)          # once, after the gate is built: every piece, hidden (no beats read here: Episode 4 builds too)
    place(E, dt, pose)      # every frame: dt seconds after the blow, or None for the whole gate (all pieces hidden)

Everything is a closed form of dt. The paths are chosen once, at the first broken frame, from one fixed seed: a path that
would meet the characters, the set, the camera or the passing dragon, or crowd its open wings in the picture, is drawn again (pose(dt) poses the dragon; portal()
runs before dragon() in apply(), so the frame's own pose follows). Every machine finds the same paths.
"""
import math
import random

import bpy
from mathutils import Euler, Vector

BROKEN = (6, 7, 8, 9, 10, 11, 14, 15, 16, 17, 19, 20, 21, 22, 23)   # portal.py's block numbers; the others stay
WHOLE = (6, 11, 16, 22)                                    # these fly as whole blocks
QUARTERED = (8, 9, 15, 21, 23)                              # one half of these is broken up again
QUARTER_OF = (1, -1, 1)                                    # which half
STAY = {14: (-1, 1, -1), 19: (1, -1, -1)}                    # a half left standing on each stump: a jagged edge
SILL, PAD = 2.0, 0.0                                       # the tops they come to rest on

# the ones that come to rest: (block, which half, quarter?) -> (x, y, surface, flight time, turn in degrees)
# (halves at least 0.72 apart, so no turn makes them overlap)
REST = {
    # the sill: two against each other by the right stump, a small one alone on the left
    (19, (-1, 1, 1), False): (1.45, 4.73, SILL, 0.90, 28),
    (20, (-1, -1, 1), False): (0.75, 4.47, SILL, 0.80, -40),
    (15, QUARTER_OF, True): (-1.1, 4.5, SILL, 1.00, 33),
    # the pad: a huddle at its left corner, a big and a small one in the middle, three on the right
    (14, (-1, -1, 1), False): (-2.45, 1.5, PAD, 1.00, 25),
    (15, (1, -1, -1), False): (-1.85, 2.1, PAD, 1.05, -38),
    (8, QUARTER_OF, True): (-2.55, 2.15, PAD, 1.50, 50),
    (7, (1, -1, -1), False): (-0.35, 1.45, PAD, 1.45, -17),
    (10, (-1, -1, -1), False): (1.2, 2.15, PAD, 1.40, 40),
    (21, (-1, -1, -1), False): (1.75, 1.6, PAD, 1.05, 12),
    (21, QUARTER_OF, True): (0.35, 2.1, PAD, 1.05, 52),
    (20, (1, -1, -1), False): (2.6, 2.1, PAD, 1.00, -30),
}

# what no piece may fly through (x0, x1, y0, y1, z0, z1)
SOLID = [(-3, 3, -2.5, 2.5, -1.2, 0), (-10, -4, -2.5, 3.5, -1.2, 0), (-10, -4, 2.3, 3.5, 0, 1.1),      # pad, terrace, ledge
         (-9.6, -4.5, 2.35, 3.45, 1.1, 3.5),                                                          # the crystals
         (3.9, 5.3, -1.9, -0.5, -0.4, 0.2), (6.3, 9.7, -2.7, 0.7, -0.3, 0.6),                         # stepping stone, checkpoint
         (9.2, 9.4, 0.2, 1.5, 0.5, 3.4),                                                              # its flag
         (11.5, 18.5, 3.5, 10.5, -0.6, 3.0), (11.8, 18.1, -6.2, -4.8, -0.7, 1.4),                      # spinner, kill steps
         (8.5, 11.5, -6.5, -3.5, 6.4, 7.2),                                                           # the first stage ahead
         (-1.9, 0.0, -1.3, 0.6, 0, 2.4), (0.0, 2.3, -1.9, 0.0, 0, 3.7)]                                # Steve, the Noob
STUMPS = [(-3, -2, 4.1, 5.1, 1, 4.5), (2, 3, 4.1, 5.1, 1, 3.5), (-3, 3, 4.1, 5.1, 1, 2)]
CAMERA = Vector((-4.6, -8.2, 1.2))
SHOULDERS = Vector((0.0, 4.6, 7.7))                         # where they hit the gate
G2 = 4.9
HOP_T, HOP_H = 0.28, 0.1
TIMES = [0.14 + 0.04 * k for k in range(23)]                 # when the dragon is checked
OPEN = (0.56, 0.92)                                         # while its wings are open over them: clear sky round it
# the picture then (the camera's aim at 4.33 s; it hardly pans in this time)
AHEAD = (Vector((1.5, -0.4, 3.75)) - CAMERA).normalized()
RIGHT = Vector((AHEAD.y, -AHEAD.x, 0)).normalized()
UP = RIGHT.cross(AHEAD)
SPREAD = (0.65, 0.69, 0.73, 0.8)                            # when the flying pieces are kept apart in the picture
PEOPLE = ((-0.10, 0.15, -0.42, -0.08), (-0.28, -0.08, -0.42, -0.15))     # the Noob (arms up) and Steve in it: x0, x1, y0, y1


def _ss(a, b, x):
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


class Piece:
    pass


def _cut(src, c, s, cache):
    """A cube of size s cut out of a block's own mesh, centred at c in the block: each face shows the very part of the
    texture that was there, so nothing changes at the instant it breaks."""
    key = (src.materials[0].name, tuple(round(v, 4) for v in c), s)
    if key in cache:
        return cache[key]
    me = src.copy()
    me.name = f"ruin_{len(cache)}"
    old, new = src.uv_layers[0].data, me.uv_layers[0].data
    for p in src.polygons:
        li = list(p.loop_indices)
        v = [src.vertices[src.loops[i].vertex_index].co for i in li]
        t = [Vector(old[i].uv) for i in li]
        e1, e3, d1, d3 = v[1] - v[0], v[3] - v[0], t[1] - t[0], t[3] - t[0]
        for i, co in zip(li, v):
            q = c + co * s - v[0]
            new[i].uv = t[0] + d1 * (q.dot(e1) / e1.dot(e1)) + d3 * (q.dot(e3) / e3.dot(e3))
    for vo, vn in zip(src.vertices, me.vertices):
        vn.co = vo.co * s
    me.update()
    cache[key] = me
    return me


def _object(E, name, me):
    ob = bpy.data.objects.new(name, me)
    E.PP.col.objects.link(ob)
    ob.rotation_mode = "XYZ"
    ob.location = (0, 0, -300)
    ob.hide_render = True
    return ob


def build(E, emit):
    PP = E.PP
    rnd = random.Random(8349)
    base = Vector(PP.root.location)
    cache = {}
    E.ruin, E.ruin_tiles, E.ruin_sparks = [], [], []
    E.ruin_solved = False

    def add(k, c, s, rest=None, stay=False):
        src = PP.blocks[k].data
        p = Piece()
        p.ob = _object(E, f"ruin_{k}_{len(E.ruin)}", src if s == 1.0 else _cut(src, c, s, cache))
        p.s, p.k, p.rest, p.stay = s, k, rest, stay
        p.home = base + Vector(PP.blocks[k]["home"]) + c
        # one blow: they let go almost together, the far ones a hair later
        p.far = (p.home - SHOULDERS).length
        p.delay = 0.004 * p.far + rnd.uniform(0.0, 0.012)
        p.v, p.w = Vector(), Vector()
        E.ruin.append(p)

    octants = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    for k in BROKEN:
        if k in WHOLE:
            add(k, Vector(), 1.0)
            continue
        for o in octants:
            c = Vector(o) * 0.25
            if k in QUARTERED and o == QUARTER_OF:
                for n, q in enumerate(octants):
                    add(k, c + Vector(q) * 0.125, 0.25, rest=REST.get((k, o, True)) if n == 0 else None)
            else:
                add(k, c, 0.5, rest=REST.get((k, o, False)), stay=STAY.get(k) == o)

    # the purple surface in 24 tiles, exactly over the opening
    mat = PP.membrane.data.materials[0]
    for i in range(4):
        for j in range(6):
            me = bpy.data.meshes.new(f"tear_{i}_{j}")
            me.from_pydata([(-0.5, 0, -0.5), (0.5, 0, -0.5), (0.5, 0, 0.5), (-0.5, 0, 0.5)], [], [(0, 1, 2, 3)])
            uv = me.uv_layers.new(name="uv")
            for n, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
                uv.data[n].uv = (i + u, j + v)
            me.materials.append(mat)
            ob = _object(E, f"tear_{i}_{j}", me)
            ob.visible_shadow = False
            x, z = i - 1.5, j - 2.5
            E.ruin_tiles.append((ob, base + Vector((x, 0, z + 4.0)),
                                 Vector((1.8 * x + rnd.uniform(-1.5, 1.5), rnd.uniform(-9, -4), 1.2 * z + rnd.uniform(-1.5, 2.5))),
                                 Vector([rnd.uniform(-10, 10) for _ in range(3)])))
    em = emit("tear_spark", (0.5, 0.12, 1.0), 5.0)[0]
    sm = bpy.data.meshes.new("tear_spark")
    h = 0.045
    sm.from_pydata([(x * h, y * h, z * h) for x, y, z in octants], [],
                   [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    sm.materials.append(em)
    for n in range(12):
        ob = _object(E, f"tear_spark_{n}", sm)
        ob.visible_shadow = False
        x = rnd.uniform(-1.9, 1.9)
        E.ruin_sparks.append((ob, base + Vector((x, -0.1, rnd.uniform(1.6, 6.6))),
                              Vector((1.6 * x + rnd.uniform(-1, 1), rnd.uniform(-7, -3), rnd.uniform(0, 4))), rnd.uniform(0.24, 0.35)))


# ------------------------------------------------------------------ the paths
def _fly(p, u):
    """Where a loose piece is u seconds after it let go."""
    return p.home + p.v * u + Vector((0, 0, -G2 * u * u))


def _land(p, T):
    """Set a resting piece's throw: down at p.at after T, one small hop on to its spot."""
    x, y, top = p.rest[:3]
    p.spot = Vector((x, y, top + p.s / 2))
    d = Vector((x - p.home.x, y - p.home.y, 0))
    p.hop = d.normalized() * (0.1 if top == PAD else 0.05)
    p.at = p.spot - p.hop
    p.T = T
    a = p.at - p.home
    p.v = Vector((a.x / T, a.y / T, (a.z + G2 * T * T) / T))


def _in(box, p, r):
    return box[0] - r < p.x < box[1] + r and box[2] - r < p.y < box[3] + r and box[4] - r < p.z < box[5] + r


def _blocked(p):
    r = 0.6 * p.s
    for n in range(3, 100):
        u = 0.03 * n
        q = _fly(p, u)
        if q.z < -2.5:
            return False
        if (q - CAMERA).length < 2.0 + p.s:
            return True
        if any(_in(b, q, r) for b in SOLID) or (u > 0.25 and any(_in(b, q, r) for b in STUMPS)):
            return True
    return False


def _dragon_boxes(E, dt, pose):
    pose(dt)
    out = []
    for ob in E.D.meshes:
        m = ob.matrix_world.copy()
        c = [Vector(v) for v in ob.bound_box]
        w = [m @ v for v in c]
        lo, hi = [min(v[i] for v in w) for i in range(3)], [max(v[i] for v in w) for i in range(3)]
        l, h = [min(v[i] for v in c) for i in range(3)], [max(v[i] for v in c) for i in range(3)]
        out.append((lo, hi, m, m.inverted_safe(), l, h))
    return out


def _touches(boxes, q, r):
    for lo, hi, m, inv, l, h in boxes:
        if q.x < lo[0] - r or q.x > hi[0] + r or q.y < lo[1] - r or q.y > hi[1] + r or q.z < lo[2] - r or q.z > hi[2] + r:
            continue
        a = inv @ q
        near = m @ Vector([min(max(a[i], l[i]), h[i]) for i in range(3)])
        if (near - q).length < r:
            return True
    return False


def _hits(p, dragon, most):
    """At how many of the checked moments the piece is in the dragon (it stops counting at most)."""
    n = 0
    for dt, boxes in dragon:
        u = dt - p.delay
        if u <= 0 or (p.rest and u >= p.T):
            continue
        if _touches(boxes, _fly(p, u), 0.55 * p.s):
            n += 1
            if n >= most:
                break
    return n


def _screen(q):
    """Where a point is in the picture (the frame is x -1..1, y -0.56..0.56) and how deep; None behind the lens."""
    d = q - CAMERA
    z = d.dot(AHEAD)
    return (d.dot(RIGHT) / z, d.dot(UP) / z, z) if z > 0.3 else None


def _outline(boxes):
    """The dragon in the picture, a rectangle round each of its parts."""
    out = []
    for _, _, m, _, l, h in boxes:
        c = [_screen(m @ Vector((x, y, z))) for x in (l[0], h[0]) for y in (l[1], h[1]) for z in (l[2], h[2])]
        c = [v for v in c if v]
        if c:
            out.append((min(v[0] for v in c), max(v[0] for v in c), min(v[1] for v in c), max(v[1] for v in c)))
    return out


def _crowds(p, outlines):
    """At how many moments the piece is seen on or close round the open dragon."""
    n = 0
    for dt, rects in outlines:
        u = dt - p.delay
        if p.rest and u >= p.T:
            continue
        s = _screen(_fly(p, u))
        if s is None or abs(s[0]) > 1.05 or abs(s[1]) > 0.62:
            continue
        r = 0.04 + 0.7 * p.s / s[2]
        n += any(x0 - r < s[0] < x1 + r and y0 - r < s[1] < y1 + r for x0, x1, y0, y1 in rects)
    return n


def _seen(p):
    """Where the flying piece is in the picture at each SPREAD moment, and its radius there (None: down, or outside)."""
    out = []
    for dt in SPREAD:
        u = max(0.0, dt - p.delay)
        s = None if p.rest and u >= p.T else _screen(_fly(p, u))
        out.append((s[0], s[1], 0.7 * p.s / s[2]) if s and abs(s[0]) < 1.05 and abs(s[1]) < 0.62 else None)
    return out


def _bunches(p, placed):
    """How often the piece is seen against one already placed, or against the Noob or Steve (that counts three times)."""
    n = 0
    for i, a in enumerate(_seen(p)):
        if a is None:
            continue
        x, y, r = a
        n += 3 * any(x0 - r - 0.03 < x < x1 + r + 0.03 and y0 - r - 0.03 < y < y1 + r + 0.03 for x0, x1, y0, y1 in PEOPLE)
        n += sum(1 for o in placed if o[i] and math.hypot(x - o[i][0], y - o[i][1]) < r + o[i][2] + 0.03)
    return n


def _solve(E, pose):
    rnd = random.Random(3460)
    placed = []
    dragon = [(dt, _dragon_boxes(E, dt, pose)) for dt in TIMES]
    outlines = [(dt, _outline(boxes)) for dt, boxes in dragon if OPEN[0] < dt < OPEN[1]]
    for p in sorted(E.ruin, key=lambda q: q.rest is None):      # the ones that come to rest first: the others keep clear of them
        if p.stay:
            continue
        if p.rest:
            best = None
            for f in (1.0, 0.93, 0.86, 0.8, 0.74, 1.05, 1.1, 1.16):     # sooner down, below the open wings, if that is clearer
                _land(p, p.rest[3] * f)
                if best is not None and p.v.z < -4.5:
                    continue
                n = 3 * _hits(p, dragon, 99) + _crowds(p, outlines) + 2 * _bunches(p, placed)
                if best is None or n < best[0]:
                    best = (n, p.T)
            _land(p, best[1])
            placed.append(_seen(p))
            p.w = Vector((math.radians(rnd.choice((-270, -180, 180, 270))), math.radians(rnd.choice((-180, -90, 90, 180))),
                          math.radians(p.rest[4])))                  # it comes down flat on a face
            continue
        side = 1 if p.home.x > 0 else -1
        beam = p.home.z > 8.0
        near = 1 - min(1.0, p.far / 4.5)                    # the closer to the shoulders, the harder it is thrown
        best = None
        for k in range(200):
            sp = (6.5 + 5.5 * near) * rnd.uniform(0.6, 1.5)
            if side < 0 and rnd.random() < 0.35:              # on the left some go down behind the terrace
                vx, vy = sp, rnd.uniform(0.0, 2.0)
            else:                                           # out and toward the camera, each its own way
                a = math.radians(rnd.uniform(15, 70))
                vx, vy = sp * math.cos(a), -sp * math.sin(a)
            # up only where that leaves the sky round the open dragon clear; else out to the side or down
            p.v = Vector((side * max(1.5, vx), vy, rnd.uniform(-5.0, 5.0) if beam else rnd.uniform(-4.5, 4.0)))
            n = _crowds(p, outlines) + 2 * _bunches(p, placed)
            if (best and n >= best[0]) or _blocked(p):
                continue
            n += 3 * _hits(p, dragon, 99)                       # (through the dragon is worse than in front of it)
            if best is None or n < best[0]:
                best = (n, p.v.copy())
            if n == 0:
                break
        p.v = best[1] if best else Vector((side * rnd.uniform(4, 8), rnd.uniform(0.5, 2.0), rnd.uniform(0, 4)))
        p.w = Vector([rnd.choice((-1, 1)) * rnd.uniform(2.5, 10.0) for _ in range(3)])
        placed.append(_seen(p))
    E.ruin_solved = True


# ------------------------------------------------------------------ one frame
def _show(ob, on):
    if ob.hide_render == on:
        ob.hide_render = not on


def place(E, dt, pose):
    if dt is None:
        for p in E.ruin:
            _show(p.ob, False)
        for ob, *_ in E.ruin_tiles + E.ruin_sparks:
            _show(ob, False)
        return
    if not E.ruin_solved:
        _solve(E, pose)
    for p in E.ruin:
        u = 0.0 if p.stay else max(0.0, dt - p.delay)
        if p.rest and u >= p.T:
            k = min(1.0, (u - p.T) / HOP_T)
            loc = p.at + p.hop * k + Vector((0, 0, 4 * HOP_H * k * (1 - k)))
            rot = p.w
        elif p.rest:
            loc, rot = _fly(p, u), p.w * (u / p.T)
        else:
            loc, rot = _fly(p, u), p.w * u
        p.ob.location = loc
        p.ob.rotation_euler = Euler(rot, "XYZ")
        _show(p.ob, loc.z > -20)
    for ob, c, v, w in E.ruin_tiles:
        ob.location = c + v * dt
        ob.rotation_euler = Euler(w * dt, "XYZ")
        s = max(1e-3, 1 - _ss(0.0, 0.25, dt))
        ob.scale = (s, s, s)
        _show(ob, dt < 0.3)
    for ob, c, v, life in E.ruin_sparks:
        ob.location = c + v * dt + Vector((0, 0, -G2 * dt * dt))
        ob.rotation_euler = (9 * dt, 7 * dt, 0)
        s = max(1e-3, _ss(0.0, 0.03, dt) * (1 - _ss(0.5 * life, life, dt)))
        ob.scale = (s, s, s)
        _show(ob, dt < 0.38)
