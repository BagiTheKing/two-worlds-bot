"""The gate's ruin, lower: two separate short stumps (2.25 m and 1.75 m from their foot at z 1) with uneven block tops, and
between them, where the 1 m sill stood, a thin ragged bed of obsidian with loose cubes.

    prepare()                # once, before REST.build(): the heap, the fires and what stands, for the low ruin
    build(E, emit)           # once, after REST.build(): the standing cuts, the pieces that fly, the cracks; all hidden
    settle(E, pose)          # every broken frame, before RUIN.place(): RUIN's three pieces on the sill come down on the bed
    place(E, dt, te, pose)   # every frame, last: dt seconds after the ram, or None for the whole gate (all of it hidden);
                             # te the same, but locked with the dragon in the freeze (the smoke)

It comes on top of fix_ep03_0034_8e49 (RUIN: the burst, whose paths stay) and fix_ep03_0383_3877 (REST: heap, fires, smoke),
and it overrules what REST's own notes say about the sill (z 2) and the stumps' heights. Everything is a closed form of dt;
the throws are found once from a fixed seed, so every machine finds the same ones.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Euler, Vector

import fix_ep03_0034_8e49 as RUIN
import fix_ep03_0383_3877 as REST

SEED = 430
GONE = (1, 2, 3, 4, 12, 13, 18)                              # portal.py's blocks that break too; the sill's ends 0 and 5 stay whole
FRONT, BACK = 4.1, 5.1                                       # the gate's faces (y)
BED = 1.25                                                   # the top of the bed: the heap lies on it
DROP = 2.0 - BED - 0.002                                     # how much lower RUIN's three pieces come to rest
GONE_BY = 2.6                                                # by then every piece has fallen out of sight

ROWS = (4.225, 4.475, 4.725, 4.975)
# what stands above the blocks 0 and 5: (centre, size), in the world
LEFT = tuple(((x, y, 2.25), 0.5) for x in (-2.75, -2.25) for y in (4.35, 4.85)) \
    + (((-2.75, 4.85, 2.75), 0.5), ((-2.875, 4.975, 3.125), 0.25)) \
    + tuple(((x, y, 2.625), 0.25) for x in (-2.875, -2.625, -2.125) for y in ROWS[:2])       # (the outer four carry the fire)
RIGHT = tuple(((x, y, 2.25), 0.5) for x in (2.25, 2.75) for y in (4.35, 4.85)) \
    + tuple(((x, 4.975, 2.625), 0.25) for x in (2.375, 2.625, 2.875))
# a second layer on the bed, against the stumps (on the right only in front: RUIN's big cube lies behind it)
STEPS = tuple(((-1.875, y, 1.375), 0.25) for y in ROWS[1:]) + (((1.875, ROWS[0], 1.375), 0.25),)
# the bed from left to right, one letter for each 0.25 m: F full, H its lower half gone, L its upper half gone, - broken
# through. So its lower edge is stepped, and each side hangs on its own stump
COLUMNS = "FHHFFHFL-FFHHFHF"

# the heap: x, y, bottom z, size, yaw in degrees, the one it lies on (none). One group on the left, one on the right round
# RUIN's two big cubes, the middle open
HEAP = ((-1.50, 4.66, BED, 0.375, 8, None), (-1.47, 4.27, BED, 0.3125, -5, None), (-1.10, 4.215, BED, 0.1875, 4, None),
        (-1.05, 4.88, BED, 0.25, 22, None), (-0.74, 4.40, BED, 0.25, -28, None), (-0.64, 4.82, BED, 0.375, 17, None),
        (1.24, 4.235, BED, 0.1875, 28, None), (0.95, 4.94, BED, 0.25, 15, None),
        (-0.42, 4.50, BED, 0.1875, 20, None), (0.52, 4.93, BED, 0.25, -10, None), (1.54, 4.27, BED, 0.25, -20, None))
# the right fire is narrow, on the outer edge, and leans out: beside Steve's hair in 'hide_line', not out of it
FIRES = ((Vector((-2.74, 4.4, 2.75)), 0.5, 0.4, 1.0, 0.0), (Vector((2.91, 4.25, 2.5)), 0.18, 0.3, 0.7, 0.3))

# the smoke: how high it rises (below the dragon's jaw and the Noob's hand in the last hold) and how far it leans back; the
# first pair the dragon never touches is taken
SMOKE = tuple((rise, lean) for rise in (1.1, 0.9, 0.7) for lean in (0.2, 0.35, 0.5, 0.8))
SMOKE_N, SMOKE_LIFE = 8, 2.4
OUT = 1.2                                                    # its drift to +x, in parts of its fire's lean

FINE = 64                                                    # a crack is 1/64 m wide
HI = 92                                                      # the highest crack cell above z 1 (all faces are full up to z 2.5)
GLOW = ((32, 1.6), (64, 0.8), (FINE * 2, 0.3))               # up to this cell: how strong

_show = RUIN._show


class Part:
    pass


def prepare():
    """REST reads these when it builds and places."""
    REST.TOPS = ()
    REST.HEAP = HEAP
    REST.FIRES = FIRES
    solid = [((-2.5, 4.6, 1.5), 1.0), ((2.5, 4.6, 1.5), 1.0), *LEFT, *RIGHT, *STEPS]
    solid += [((x, 4.6, BED - 0.5), 1.0) for x in (-1.5, -0.5, 0.5, 1.5)]       # the bed, as if it had no gaps
    solid.append(((-1.1, 4.5, BED + 0.125), 0.18))            # the core of RUIN's small cube there: no chunk falls through it
    REST.STANDS = tuple((Vector(c), s / 2) for c, s in solid)
    REST._cracks = lambda *a: ([], [])                       # (build() makes them)
    REST.COLUMNS = SMOKE                                     # (REST finds the pair; the smoke itself is made and moved here)
    REST._in_smoke = _in_smoke


def _in_smoke(q, tilt, fire, rise, lean):
    """Which points (from the fire's base) are in the smoke: _puff()'s path, wider toward the top."""
    up = (q[:, 2] - REST.SMOKE_AT * fire) / rise
    ph = (np.sqrt(0.3025 + 1.8 * np.clip(up, 0, 1)) - 0.55) / 0.9
    wide = 0.12 + 0.13 * ph + REST.GAP
    return (np.abs(q[:, 0] - tilt * (REST.SMOKE_AT + OUT * ph * ph)) < wide) & (np.abs(q[:, 1] - lean * ph * ph) < wide) \
        & (up > -0.1) & (up < 1 + REST.GAP / rise)


# ------------------------------------------------------------------ the build
def _cut(src, c, size, cache):
    """RUIN._cut for a box: a part of a block's own mesh, centred at c in the block, each face with the texture it had."""
    key = (src.materials[0].name, tuple(round(v, 4) for v in (*c, *size)))
    if key in cache:
        return cache[key]
    me = src.copy()
    me.name = f"low_{len(cache)}"
    old, new = src.uv_layers[0].data, me.uv_layers[0].data

    def small(co):
        return Vector([co[i] * size[i] for i in range(3)])
    for p in src.polygons:
        li = list(p.loop_indices)
        v = [src.vertices[src.loops[i].vertex_index].co for i in li]
        t = [Vector(old[i].uv) for i in li]
        e1, e3, d1, d3 = v[1] - v[0], v[3] - v[0], t[1] - t[0], t[3] - t[0]
        for i, co in zip(li, v):
            q = c + small(co) - v[0]
            new[i].uv = t[0] + d1 * (q.dot(e1) / e1.dot(e1)) + d3 * (q.dot(e3) / e3.dot(e3))
    for vo, vn in zip(src.vertices, me.vertices):
        vn.co = small(vo.co)
    me.update()
    cache[key] = me
    return me


def _block(at):
    """The number of the block a point of the frame lies in (the sill and the two pillars)."""
    i, j = int(math.floor(at[0] + 3)), int(math.floor(at[2] - 1))
    return i if j == 0 else (11 if i == 0 else 17) + j


def _covered(x, y):
    """How much of a bed cell (0..1) lies under the loose cubes."""
    lie = [(h[0], h[1], h[3], h[4]) for h in HEAP]
    lie += [(r[0], r[1], 0.25 if key[2] else 0.5, r[4]) for key, r in RUIN.REST.items() if r[2] == RUIN.SILL]
    n = 0
    for i in range(10):
        for j in range(10):
            px, py = x + (i - 4.5) * 0.025, y + (j - 4.5) * 0.025
            for cx, cy, s, yaw in lie:
                a = math.radians(yaw)
                dx, dy = px - cx, py - cy
                if max(abs(dx * math.cos(a) + dy * math.sin(a)), abs(dy * math.cos(a) - dx * math.sin(a))) < s / 2:
                    n += 1
                    break
    return n / 100


def _bed():
    """The bed's standing parts: (centre, size). Of the front and the rear row only what carries a loose cube is left."""
    out = []
    for i, kind in enumerate(COLUMNS):
        x = -1.875 + 0.25 * i
        for y in ROWS:
            loaded = _covered(x, y) > 0.06
            if not (loaded or i in (0, 15) or (y in ROWS[1:3] and kind in "FH") or (y == ROWS[2] and kind == "L")):
                continue
            if kind == "H":
                out.append(((x, y, 1.1875), (0.25, 0.25, 0.125)))
            elif kind == "L" and not loaded:
                out.append(((x, y, 1.0625), (0.25, 0.25, 0.125)))
            else:
                out.append(((x, y, 1.125), 0.25))
    return tuple(out)


def _walk(rnd, u, v, lo, left, way):
    """One crack going down in steps on the fine grid, from (u, v): its cells in order."""
    cells = []
    while left > 0 and v >= lo:
        for _ in range(rnd.randint(5, 13)):
            cells.append((u, v))
            v -= 1
            left -= 1
            if v < lo:
                break
        if rnd.random() < 0.35:
            way = -way
        for _ in range(rnd.randint(2, 7)):
            if not 3 <= u + way <= FINE - 4:
                way = -way
            u += way
            cells.append((u, v + 1))
    return cells


def _cracks(rnd, base, side):
    """[(verts, faces)] of one stump's cracks, for each step of GLOW: on each face a line from half way up down to the foot,
    with a fork, and short ones and specks round the foot; only on the front and the outer face one short line at the top."""
    x0, y0, z0 = base.x + side * 2.5 - 0.5, base.y - 0.5, base.z
    faces = (("x", x0 - 0.01 if side < 0 else x0 + 1.01, 6, 2 if side < 0 else 1, True), ("y", y0 - 0.01, 6, 1, True),
             ("y", y0 + 1.01, 6, 1, False),
             ("x", x0 + 1.01 if side < 0 else x0 - 0.01, 36, 1, False))                     # (the inner one above the rubble)
    out = [([], []) for _ in GLOW]
    for axis, at, lo, lines, top in faces:
        cells = set()
        for n in range(lines):
            u = int((n + 0.5) * FINE / lines) + rnd.randint(-8, 8)
            line = _walk(rnd, u, rnd.randint(56, 70), lo, 60, rnd.choice((-1, 1)))
            cells.update(line)
            k = int(len(line) * rnd.uniform(0.35, 0.5))
            cells.update(_walk(rnd, *line[k], lo, 22, 1 if line[k][0] < FINE / 2 else -1))
        for a, b in ((6, 18), (26, 38), (46, 58)):
            cells.update(_walk(rnd, rnd.randint(a, b), lo + rnd.randint(12, 24), lo, rnd.randint(10, 20), rnd.choice((-1, 1))))
        if top:
            cells.update(_walk(rnd, rnd.randint(16, 48), HI, lo, rnd.randint(10, 15), rnd.choice((-1, 1))))
        for _ in range(6):                                   # the specks, two cells wide
            u, v = rnd.randint(3, FINE - 5), lo + rnd.randint(0, 30)
            cells.update(((u, v), (u + 1, v), (u, v + 1), (u + 1, v + 1)))
        for u, v in sorted(cells):
            verts, quads = out[next(i for i, (to, _) in enumerate(GLOW) if v < to)]
            n = len(verts)
            for a, c in ((u, v), (u + 1, v), (u + 1, v + 1), (u, v + 1)):
                z = z0 + c / FINE
                verts.append((at, y0 + a / FINE, z) if axis == "x" else (x0 + a / FINE, at, z))
            quads.append((n, n + 1, n + 2, n + 3))
    return out


def _smoke(E, G, L):
    """REST's smoke cubes give way to these: grey, small, thinning out (moved by _puff())."""
    from world import flat
    for p in G.smoke:
        bpy.data.objects.remove(p.ob)
    G.smoke = []
    rnd = random.Random(SEED + 2)
    me = REST._mesh("gate_smoke_grey", *REST.CUBE, flat("gate_smoke_grey", (112, 110, 115), rough=1.0, spec=0.0))
    L.smoke = []
    for i in range(len(FIRES)):
        for n in range(SMOKE_N):
            p = Part()
            p.ob = REST._lightless(RUIN._object(E, f"low_smoke_{i}_{n}", me))
            p.i, p.s = i, rnd.uniform(0.18, 0.23)
            p.x = (1 if n % 2 else -1) * rnd.uniform(0.6, 1.0)           # to one side and the other in turn
            p.y = rnd.choice((-1, 1)) * rnd.uniform(0.3, 1.0)
            p.off = (n + rnd.uniform(0.0, 0.25)) / SMOKE_N
            L.smoke.append(p)


def _puff(p, te, high):
    """A smoke cube at te: small out of the flame's tip, faster and further apart as it rises, gone at the top."""
    fire, rise, lean = high
    ph = (te / SMOKE_LIFE + p.off) % 1.0
    size = p.s * (0.6 + 0.4 * RUIN._ss(0.0, 0.4, ph)) * RUIN._ss(0.0, 0.08, ph) * (1 - RUIN._ss(0.45, 1.0, ph))
    if te - ph * SMOKE_LIFE < REST.SMOKE_FROM:               # born before the fire was there
        size = 0.0
    at, *_, tilt = FIRES[p.i]
    part = 0.02 + 0.13 * ph
    return at + Vector((tilt * (REST.SMOKE_AT + OUT * ph * ph) + p.x * part, lean * ph * ph + p.y * part,
                        REST.SMOKE_AT * fire + rise * (0.55 * ph + 0.45 * ph * ph))), size


def build(E, emit):
    PP, G = E.PP, E.gate_ruin
    base = Vector(PP.root.location)
    cache = {}
    L = E.gate_low = Part()
    L.settled = L.solved = False
    L.stand, L.fly = [], []

    def cut(name, at, size):
        k = _block(at)
        c = Vector(at) - base - Vector(PP.blocks[k]["home"])
        return RUIN._object(E, name, _cut(PP.blocks[k].data, c, size, cache))

    stands = [(at, s if isinstance(s, tuple) else (s, s, s)) for at, s in (*LEFT, *RIGHT, *STEPS, *_bed())]
    for n, (at, s) in enumerate(stands):
        ob = cut(f"low_stand_{n}", at, s)
        ob.location = at
        ob.scale = (0.998,) * 3                              # (never in one plane with the pieces that fly off there)
        L.stand.append(ob)
    L.boxes = [(Vector(c), Vector(s) / 2) for c, s in stands] + [(Vector((x, 4.6, 1.5)), Vector((0.5,) * 3)) for x in (-2.5, 2.5)]

    # everything else of the blocks that go, in half cubes; round a standing part in slabs, quarter cubes and halves of them
    def stands_at(x, y, z):
        return any(abs(x - c[0]) < s[0] / 2 and abs(y - c[1]) < s[1] / 2 and abs(z - c[2]) < s[2] / 2 for c, s in stands)

    def free(q):
        """Which halves of a quarter cube go: (lower, upper)."""
        return not stands_at(q[0], q[1], q[2] - 0.0625), not stands_at(q[0], q[1], q[2] + 0.0625)

    def loose(at, size, under=False):
        p = Part()
        p.ob = cut(f"low_fly_{len(L.fly)}", at, size)
        p.under = under                                      # (below a standing part: it can only drop)
        p.home, p.half, p.big = Vector(at), Vector(size) / 2, max(size)
        p.v, p.w, p.delay, p.turn = Vector(), Vector(), 0.0, 0.0
        L.fly.append(p)

    octants = [(k, o) for k in GONE for o in ((x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1))]
    octants += list(RUIN.STAY.items())                       # the two halves that stood on the old, higher stumps
    for k, o in octants:
        c = base + Vector(PP.blocks[k]["home"]) + Vector(o) * 0.25
        layers = [[(c.x + x, c.y + y, c.z + z) for x in (-0.125, 0.125) for y in (-0.125, 0.125)] for z in (-0.125, 0.125)]
        whole = [all(free(q) == (True, True) for q in layer) for layer in layers]
        if all(whole):
            loose(tuple(c), (0.5, 0.5, 0.5))
            continue
        for layer, slab in zip(layers, whole):
            if slab:
                loose((c.x, c.y, layer[0][2]), (0.5, 0.5, 0.25))
                continue
            for x, y, z in layer:
                low, high = free((x, y, z))
                if low and high:
                    loose((x, y, z), (0.25, 0.25, 0.25))
                elif low:
                    loose((x, y, z - 0.0625), (0.25, 0.25, 0.125), under=True)
                elif high:
                    loose((x, y, z + 0.0625), (0.25, 0.25, 0.125))

    # the cracks: strongest near the foot
    for ob in G.cracks:
        bpy.data.objects.remove(ob)
    G.cracks = []                                            # (REST.place() shows and hides them)
    rnd = random.Random(SEED)
    glow = [REST._glow(emit, f"gate_crack_{n}", (0.22, 0.03, 0.75), strength) for n, (_, strength) in enumerate(GLOW)]
    L.crack_mixes = [mix for _, mix in glow]
    for name, side in (("l", -1), ("r", 1)):
        for n, (verts, quads) in enumerate(_cracks(rnd, base, side)):
            name_ = f"gate_crack_{n}_{name}"
            ob = REST._lightless(RUIN._object(E, name_, REST._mesh(name_, verts, quads, glow[n][0])))
            ob.location = (0, 0, 0)
            G.cracks.append(ob)
    _smoke(E, G, L)


# ------------------------------------------------------------------ the throws
def _at(p, u):
    return p.home + p.v * u + Vector((0, 0, -RUIN.G2 * u * u))


def _draw(p, k, rnd):
    """The k-th try for a piece. Neighbours get nearly the same speed, the upper and the leading ones a little more and a
    little sooner, so they part and do not cross. It turns only once it is off the ruin's edge."""
    x, y, z = p.home
    r = rnd.random
    if p.under:                                              # the bed's lower halves: straight down, turning once below it
        p.delay = 0.03 + 0.03 * r()
        p.v = Vector((0, (0.1 + 0.3 * r()) * (1 if y > 4.6 else -1), -0.3 - 0.4 * r()))
        p.w = Vector((math.copysign(rnd.uniform(1.5, 3.0), -p.v.y), 0, 0))
        p.turn = 0.22
        return
    if abs(x) < 2:                                           # the sill: hopped off its front or its back edge
        layer = 0 if z < 1.25 else 1 if z < 1.5 else 2
        p.delay = (0.03, 0.015, 0.0)[layer] + 0.008 * r()
        vz = (1.2, 1.91, 2.6)[layer] + 0.02 * r()            # (the layers part before they tip)
        if x > 1.7 and layer == 1:                           # (behind the standing cube: all to the back, the rear one ahead)
            vy = 1.95 + 0.3 * (y - 4.475) + 0.03 * r()
        elif y < 4.6:                                        # (no faster: it falls down the gap before the pad)
            vy = -(1.33 + (0.02 if layer < 2 else 0.0) + 0.3 * (4.35 - y) + 0.03 * r())
        else:
            vy = 1.45 + 0.05 * (z - 1) + 0.3 * (y - 4.85) + 0.1 * r()
        p.v = Vector((0, vy, vz))
        edge = "y"
    else:                                                    # the pillars: out to the side, or off the back
        side, ax = (1 if x > 0 else -1), abs(x)
        m = 1 - (k % 20) / 19                                # the later tries go straighter
        edge = "x" if (ax > 2.5) == (k < 20) else "y"
        p.delay = max(0.0, 0.02 - 0.012 * (z - 2)) + 0.012 * (3 - ax if edge == "x" else BACK - y)
        if edge == "x":
            p.v = Vector((side * min(5.0, 2.6 + 1.6 * (ax - 2) + 0.25 * (z - 2) + 0.5 * r()), 1.5 * m * r(),
                          min(2.0, 1.6 + 0.25 * (z - 2) + 0.2 * r())))
        else:
            p.v = Vector((side * 0.8 * m * r(), 2.75 + 0.6 * (y - 4.6) + 0.2 * r(), 2.0 + 0.1 * max(0.0, z - 2.5) + 0.1 * r()))
    if edge == "x":
        p.turn = (3 - abs(x) + p.half.x) / abs(p.v.x)
    else:
        p.turn = ((BACK - y if p.v.y > 0 else y - FRONT) + p.half.y) / abs(p.v.y)
    roll, more = rnd.uniform(2.0, 3.4), [rnd.uniform(-1.2, 1.2) for _ in range(2)]       # it tips over the edge it leaves
    if edge == "x":
        p.w = Vector((more[0], math.copysign(roll, p.v.x), more[1]))
    elif abs(x) < 2:                                         # (only forward: side by side, they never turn into each other)
        p.w = Vector((math.copysign(roll, -p.v.y), 0, 0))
    else:
        p.w = Vector((math.copysign(roll, -p.v.y), more[0], more[1]))


def _way(p):
    """[(time after the ram, centre, half sizes with the turn's reach)] until it is far below."""
    out = []
    for n in range(1, 52):
        dt = 0.025 * n
        u = max(0.0, dt - p.delay)
        a = [math.sin(min(math.pi / 2, abs(w) * max(0.0, u - p.turn))) for w in p.w]
        h = p.half                                           # (a turn about one axis swaps the reach along the other two)
        out.append((dt, _at(p, u), Vector((h.x + h.y * a[2] + h.z * a[1], h.y + h.x * a[2] + h.z * a[0],
                                           h.z + h.x * a[1] + h.y * a[0]))))
    return out


def _overlap(a, ha, b, hb, tol):
    return all(abs(a[i] - b[i]) < ha[i] + hb[i] - tol for i in range(3))


def _solve(E, pose):
    L = E.gate_low
    rnd = random.Random(SEED + 1)
    dragon = [(dt, RUIN._dragon_boxes(E, dt, pose)) for dt in RUIN.TIMES]
    stands = L.boxes
    placed = {-1: [], 0: [], 1: []}                          # the pieces already thrown: left pillar, sill, right pillar
    touch = 0

    def cost(p, others):
        hits, way = {}, _way(p)

        def add(what, n):
            hits[what] = hits.get(what, 0) + n
        for n, (dt, q, h) in enumerate(way):
            if q.z > 0.3 and any(_overlap(q, h, c, hc, 0.015) for c, hc in stands):
                add("A STANDING PART", 6)
            if any(RUIN._in(b, q, 0.6 * p.big) for b in RUIN.SOLID):
                add("THE SET", 6)
            if n < 22:                                       # (0.55 s: then they are below the bed, or far apart)
                for o in others:
                    if _overlap(q, h, o[n][1], o[n][2], 0.05):
                        add("another piece", 1)
        for dt, boxes in dragon:
            if dt > p.delay and RUIN._touches(boxes, _at(p, dt - p.delay), 0.55 * p.big):
                add("THE DRAGON", 3)
        return sum(hits.values()), hits, way

    for p in sorted(L.fly, key=lambda q: (-q.home.z, -abs(q.home.x), -q.home.y)):
        others = placed[0 if abs(p.home.x) < 2 else 1 if p.home.x > 0 else -1]
        best = None
        for k in range(40):
            _draw(p, k, rnd)
            n, hits, way = cost(p, others)
            if best is None or n < best[0]:
                best = (n, hits, way, p.v, p.w, p.delay, p.turn)
            if n == 0:
                break
        _, hits, way, p.v, p.w, p.delay, p.turn = best
        others.append(way)
        if hits:
            touch += 1
            print("GATE LOW", p.ob.name, "from (%.2f, %.2f, %.2f)" % tuple(p.home), "TOUCHES",
                  ", ".join(f"{a} ({c})" for a, c in hits.items()), flush=True)
    print("GATE LOW", len(L.fly), "pieces thrown,", touch, "touching", flush=True)
    L.solved = True


# ------------------------------------------------------------------ one frame
def settle(E, pose):
    """RUIN's three pieces that came to rest on the sill fall on, in the same time, to the bed. Once."""
    L = E.gate_low
    if L.settled:
        return
    if not E.ruin_solved:
        RUIN._solve(E, pose)
    for p in E.ruin:
        if p.rest and p.rest[2] == RUIN.SILL:
            p.spot.z -= DROP
            p.at.z -= DROP
            p.v.z -= DROP / p.T
    L.settled = True


def place(E, dt, te, pose):
    L = E.gate_low
    if dt is None:
        for ob in L.stand + [p.ob for p in L.fly + L.smoke]:
            _show(ob, False)
        return
    for ob in L.stand:
        _show(ob, True)
    for p in E.ruin:                                         # (these fly now: their copies are in L.fly)
        if p.stay:
            _show(p.ob, False)
    for mix in L.crack_mixes:
        mix.inputs[0].default_value = RUIN._ss(0.0, 0.25, dt)
    for p in L.smoke:                                        # (REST.place() has found the heights)
        REST._pixel(p.ob, *_puff(p, te, E.gate_ruin.heights[p.i]))
    if dt > GONE_BY:
        for p in L.fly:
            _show(p.ob, False)
        return
    if not L.solved:
        _solve(E, pose)
    for p in L.fly:
        u = max(0.0, dt - p.delay)
        loc = _at(p, u)
        p.ob.location = loc
        p.ob.rotation_euler = Euler(p.w * max(0.0, u - p.turn), "XYZ")
        _show(p.ob, loc.z > -20)
