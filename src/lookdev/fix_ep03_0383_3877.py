"""The gate's ruin, from the ram to the chapter's last frame: uneven broken tops, thin glowing cracks, a low heap of
obsidian on the sill, and on each stump a small block fire with a thin column of block smoke.

    build(E, emit)                       # once, after RUIN.build(): everything hidden (no beats read: Episode 4 builds too)
    place(E, dt, te, pose, passes)       # every frame, after RUIN.place(): dt seconds after the ram (None: the whole gate,
                                         # all of this hidden); te the same, but locked with the dragon in the freeze
    report(E, t0, t1, dragon, wall)      # prints whether a pad cube is touched between t0 and t1 (changes nothing)

It comes on top of fix_ep03_0034_8e49 (RUIN), whose pieces and random numbers are not touched. Everything is a closed form
of dt and te. The chunks' falls and the height of fire and smoke are found once, from a fixed seed and the film's own
dragon, so every machine finds the same ones.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

import fix_ep03_0034_8e49 as RUIN
import fix_ep03_0263_50b0 as PAD

SEED = 383

# the broken tops: (block, centre in the block), 0.25 m cuts
TOPS = ((14, (-0.375, -0.375, -0.375)), (14, (0.375, 0.375, -0.375)), (19, (-0.375, 0.375, -0.375)), (19, (0.375, 0.375, -0.375)))

# the heap on the sill: x, y, bottom z, size, yaw in degrees, the one it lies on. Close to a stump there is room to fall
# clear of its top edge.
HEAP = ((-1.52, 4.80, 2.0, 0.5, 3, None), (-1.62, 4.32, 2.0, 0.375, -4, None), (1.76, 4.25, 2.0, 0.25, 3, None),
        (-0.98, 4.90, 2.0, 0.375, -3, None), (-0.55, 4.40, 2.0, 0.25, 8, None), (-0.10, 4.85, 2.0, 0.25, -6, None),
        (0.20, 4.35, 2.0, 0.25, 5, None), (0.95, 4.96, 2.0, 0.25, 2, None),
        (-1.54, 4.80, 2.5, 0.25, 9, 0), (-1.62, 4.32, 2.375, 0.25, 7, 1))
LAST = 1.35                                                  # by then all of it lies still
STEP = 1 / 40

# what stands (all cubes): centre, half size
STANDS = tuple((Vector((-2.5, 4.6, z)), 0.5) for z in (1.5, 2.5, 3.5)) + tuple((Vector((2.5, 4.6, z)), 0.5) for z in (1.5, 2.5)) \
    + ((Vector((-2.75, 4.85, 4.25)), 0.25), (Vector((2.75, 4.35, 3.25)), 0.25), (Vector((-2.875, 4.225, 4.125)), 0.125),
       (Vector((-2.125, 4.975, 4.125)), 0.125), (Vector((2.125, 4.975, 3.125)), 0.125), (Vector((2.875, 4.975, 3.125)), 0.125))

FIRES = ((Vector((-2.4, 4.4, 4.0)), 0.6, 0.4), (Vector((2.75, 4.35, 3.5)), 0.45, 0.45))      # base, width, depth
FIRE_H, FIRE_LIFE = 0.9, 0.7
SMOKE_N, SMOKE_LIFE, SMOKE_RISE, SMOKE_DRIFT, SMOKE_FROM = 9, 2.4, 1.7, 0.5, 0.9
GAP = 0.15                                                   # how far the dragon stays from fire and smoke

# colour, strength, how many, sizes, how much of the fire's height they climb
FLAMES = (("core", (1.0, 0.62, 0.12), 1.6, 4, (0.17, 0.24), 0.55),
          ("mid", (1.0, 0.25, 0.03), 1.4, 6, (0.14, 0.22), 0.80),
          ("tip", (0.90, 0.09, 0.015), 1.2, 4, (0.10, 0.16), 1.0))

CUBE = ([(x, y, z) for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (-0.5, 0.5)],
        [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])

_ss, _show = RUIN._ss, RUIN._show


class Part:
    pass


# ------------------------------------------------------------------ the build
def _mesh(name, verts, faces, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    return me


def _lightless(ob):
    """Seen, but it lights nothing and throws no shadow: the day stays as it is."""
    for k in ("visible_diffuse", "visible_glossy", "visible_shadow"):
        setattr(ob, k, False)
    return ob


def _glow(emit, name, rgb, strength):
    m, mix, _ = emit(name, rgb, strength)
    if hasattr(getattr(m, "cycles", None), "emission_sampling"):
        m.cycles.emission_sampling = "NONE"                  # (no lamp: it need not be sampled as one)
    return m, mix


def _walk(rnd, cells, u, v, lo, left, fork):
    """One crack going down in steps on the pixel grid, from (u, v); it may fork once in a while."""
    way = rnd.choice((-1, 1))
    while left > 0 and v >= lo:
        for _ in range(rnd.randint(1, 4)):
            cells.add((u, v))
            v -= 1
            left -= 1
            if v < lo:
                break
        if fork and rnd.random() < 0.3:
            _walk(rnd, cells, u, v, lo, left * 0.45, False)
        if rnd.random() < 0.25:
            way = -way
        for _ in range(rnd.randint(1, 2)):
            if not 1 <= u + way <= 14:
                way = -way
            u += way
            cells.add((u, v + 1))


def _cracks(rnd, base, side, hi):
    """(verts, faces) of the cracks on one stump: pixel squares a hair in front of its faces."""
    x0, y0, z0 = base.x + side * 2.5 - 0.5, base.y - 0.5, base.z
    faces = (("x", x0 - 0.01 if side < 0 else x0 + 1.01, 2, 3), ("y", y0 - 0.01, 2, 3), ("y", y0 + 1.01, 2, 2),
             ("x", x0 + 1.01 if side < 0 else x0 - 0.01, 17, 2))          # outer, front, back, inner (above the sill only)
    verts, quads = [], []
    for axis, at, lo, lines in faces:
        cells = set()
        for n in range(lines):
            u = min(14, max(1, int(2 + (n + 0.5) * 12 / lines) + rnd.randint(-1, 1)))
            v = hi if n == 0 else rnd.randint((lo + hi) // 2, hi)
            _walk(rnd, cells, u, v, lo, rnd.uniform(0.5, 0.8) * (hi - lo), True)
        for _ in range(rnd.randint(4, 6)):
            cells.add((rnd.randint(1, 14), rnd.randint(lo, hi)))
        for u, v in sorted(cells):
            n = len(verts)
            for a, c in ((u, v), (u + 1, v), (u + 1, v + 1), (u, v + 1)):
                z = z0 + c / 16
                verts.append((at, y0 + a / 16, z) if axis == "x" else (x0 + a / 16, at, z))
            quads.append((n, n + 1, n + 2, n + 3))
    return verts, quads


def build(E, emit):
    from world import flat
    PP = E.PP
    base = Vector(PP.root.location)
    rnd = random.Random(SEED)
    cache = {}
    G = E.gate_ruin = Part()
    G.solved = False
    G.heights = None

    G.tops = []
    for n, (k, c) in enumerate(TOPS):
        ob = RUIN._object(E, f"gate_top_{n}", RUIN._cut(PP.blocks[k].data, Vector(c), 0.25, cache))
        ob.location = base + Vector(PP.blocks[k]["home"]) + Vector(c) - Vector((0, 0, 0.0025))
        ob.scale = (0.98,) * 3                               # (never in one plane with the pieces that fly off there)
        G.tops.append(ob)

    G.cracks = []
    m, G.crack_mix = _glow(emit, "gate_crack", (0.5, 0.12, 1.0), 2.0)
    for name, side, hi in (("l", -1, 46), ("r", 1, 30)):
        ob = _lightless(RUIN._object(E, f"gate_crack_{name}", _mesh(f"gate_crack_{name}", *_cracks(rnd, base, side, hi), m)))
        ob.location = (0, 0, 0)
        G.cracks.append(ob)

    G.heap = []
    for n, (x, y, z, s, yaw, on) in enumerate(HEAP):
        c = Part()
        room = 0.5 - s / 2
        cut = Vector([round(rnd.uniform(-room, room) * 16) / 16 for _ in range(3)])
        c.ob = RUIN._object(E, f"gate_heap_{n}", RUIN._cut(PP.blocks[15 if x < 0 else 20].data, cut, s, cache))
        c.s, c.side, c.on = s, -1 if x < 0 else 1, on
        c.spot = Vector((x, y, z + s / 2))
        # one quarter turn, down flat on a face; beside a stump it turns in a plane along the stump's inner side
        turn = math.radians(rnd.choice((-90, 90)))
        c.w = Vector((turn, 0, math.radians(yaw)) if abs(x) > 1.2 else (0, turn, math.radians(yaw)))
        c.home, c.v, c.T = c.spot.copy(), Vector(), 0.0
        G.heap.append(c)

    G.fire, G.smoke = [], []
    looks = [(_mesh(f"gate_fire_{f[0]}", *CUBE, _glow(emit, f"gate_fire_{f[0]}", f[1], f[2])[0]), *f[3:]) for f in FLAMES]
    puff = _mesh("gate_smoke", *CUBE, flat("gate_smoke", (55, 52, 58), rough=1.0, spec=0.0))
    for i, (at, wide, deep) in enumerate(FIRES):
        for me, count, sizes, climb in looks:
            for n in range(count):
                p = Part()
                p.ob = _lightless(RUIN._object(E, f"gate_fire_{i}_{len(G.fire)}", me))
                p.i, p.s, p.climb = i, rnd.uniform(*sizes), climb
                p.x = rnd.uniform(-1, 1) * (wide / 2 - p.s / 2 - 0.03)
                p.y = rnd.uniform(-1, 1) * (deep / 2 - p.s / 2)
                p.off = (n + rnd.uniform(0.0, 0.6)) / count
                G.fire.append(p)
        for n in range(SMOKE_N):
            p = Part()
            p.ob = _lightless(RUIN._object(E, f"gate_smoke_{i}_{n}", puff))
            p.i, p.s = i, rnd.uniform(0.20, 0.30)
            p.x, p.y = rnd.uniform(-0.06, 0.06), rnd.uniform(-0.05, 0.05)
            p.off = (n + rnd.uniform(0.0, 0.5)) / SMOKE_N
            p.turn = rnd.uniform(0, 6.28)
            G.smoke.append(p)


# ------------------------------------------------------------------ the heap's falls
def _at(c, dt):
    """A chunk's place and turn, dt after the ram: thrown, falling, then still (heavy: no bounce)."""
    if dt >= c.T:
        return c.spot, c.w
    return c.home + c.v * dt + Vector((0, 0, -RUIN.G2 * dt * dt)), c.w * (dt / c.T)


def _ruin_at(p, dt):
    """Where RUIN.place() has one of its pieces."""
    u = max(0.0, dt - p.delay)
    if p.rest and u >= p.T:
        k = min(1.0, (u - p.T) / RUIN.HOP_T)
        return p.at + p.hop * k + Vector((0, 0, 4 * RUIN.HOP_H * k * (1 - k))), p.w
    return RUIN._fly(p, u), p.w * (u / p.T if p.rest else u)


def _box(at, half):
    return at[0], Euler(at[1], "XYZ").to_matrix(), half


def _throw(c, rnd, G):
    """One try: out of the broken pillar, at rest on its spot after T."""
    low = (4.5 if c.side < 0 else 3.5) + c.s / 2 + 0.03
    side = 0.5 - c.s / 2 - 0.03
    c.home = Vector((c.side * (2.0 + c.s / 2 + rnd.uniform(0.02, 0.10)), 4.6 + rnd.uniform(-side, side), rnd.uniform(low, 7.2)))
    c.T = rnd.uniform(0.6, 1.0) if c.on is None else rnd.uniform(G.heap[c.on].T + 0.08, LAST - 0.05)
    d = c.spot - c.home
    c.v = Vector((d.x / c.T, d.y / c.T, (d.z + RUIN.G2 * c.T * c.T) / c.T))


def _solve(E, pose):
    G = E.gate_ruin
    rnd = random.Random(SEED + 1)
    steps = [k * STEP for k in range(int(LAST / STEP) + 1)]
    dragon = [(0.14 + 0.04 * k, RUIN._dragon_boxes(E, 0.14 + 0.04 * k, pose)) for k in range(30)]
    stands = [(c, Matrix.Identity(3), h) for c, h in STANDS]
    pieces = []                                              # the burst's own, near the sill, at each step
    for dt in steps:
        now = []
        for p in E.ruin:
            if p.stay or dt <= 0.2:                          # (they all start from the same blocks)
                continue
            at = _ruin_at(p, dt)
            if abs(at[0].x) < 3.2 and 3.5 < at[0].y < 5.7 and 1.5 < at[0].z < 8:
                now.append((_box(at, p.s / 2), 3 if p.rest and p.rest[2] == RUIN.SILL else 1))
        pieces.append(now)
    placed = []                                              # the chunks already thrown: their box at each step

    def cost(c, most):
        """What it goes through, the stumps first; it stops counting at most."""
        way = [_box(_at(c, dt), c.s / 2) for dt in steps]
        n = 6 * sum(1 for q in way for s in stands if not PAD._apart(q, s, -0.005))
        if n >= most:
            return n, way
        for k, q in enumerate(way):
            n += 3 * sum(1 for o in placed if not PAD._apart(q, o[k], -0.01))
            n += sum(w for o, w in pieces[k] if not PAD._apart(q, o, -0.005))
            if n >= most:
                return n, way
        for dt, boxes in dragon:
            if dt < c.T and RUIN._touches(boxes, _at(c, dt)[0], 0.55 * c.s):
                n += 3
        return n, way

    for i, c in enumerate(G.heap):
        best = None
        for _ in range(240):
            _throw(c, rnd, G)
            if not -3.0 <= c.v.z <= 2.4:
                continue
            n, way = cost(c, best[0] if best else 10 ** 9)
            if best is None or n < best[0]:
                best = (n, c.home.copy(), c.v.copy(), c.T, way)
            if n == 0:
                break
        _, c.home, c.v, c.T, way = best
        placed.append(way)
        print("GATE HEAP", i, "falls %.2f s" % c.T, "clear" if best[0] == 0 else "TOUCHES (%d)" % best[0], flush=True)
    lie = [(f"heap {i}", _box((c.spot, c.w), c.s / 2)) for i, c in enumerate(G.heap)]
    lie += [(p.ob.name, _box((p.spot, p.w), p.s / 2)) for p in E.ruin if p.rest and p.rest[2] == RUIN.SILL]
    for i, (na, qa) in enumerate(lie):
        for nb, qb in lie[i + 1:]:
            if not PAD._apart(qa, qb, -0.002):
                print("GATE HEAP", na, "LIES IN", nb, flush=True)
    G.solved = True


# ------------------------------------------------------------------ fire and smoke stay clear of the dragon
def _sweep(E, passes, pose):
    """The corners of the dragon's blocks round the stumps while it passes, 24 times a second."""
    def co(verts):
        a = np.empty(3 * len(verts))
        verts.foreach_get("co", a)
        return a.reshape(-1, 3)

    parts = []
    for ob in E.D.meshes:
        keys = ob.data.shape_keys
        taut = keys.key_blocks.get("taut") if keys else None
        base = co(ob.data.vertices)
        parts.append((ob, base, taut, co(taut.data) - base if taut else None))
    out = [np.empty((0, 3))]
    for a, z in passes:
        for n in range(int(round((z - a) * 24)) + 1):
            pose(a + n / 24)
            for ob, base, taut, more in parts:
                m = np.array(ob.matrix_world)
                p = (base + more * taut.value if taut else base) @ m[:3, :3].T + m[:3, 3]
                out.append(p[(np.abs(p[:, 0]) < 3.8) & (p[:, 1] > 3.4) & (p[:, 1] < 6.0) & (p[:, 2] > 0.9) & (p[:, 2] < 8.0)])
    return np.concatenate(out)


def _heights(E, passes, pose):
    """(fire height, smoke rise) for each stump, one pair for the whole chapter: as planned, or as much lower as the
    dragon's passes and its frozen pose ask for."""
    pts = _sweep(E, passes, pose)
    out = []
    for name, (at, wide, deep) in zip(("left", "right"), FIRES):
        over = pts[(np.abs(pts[:, 0] - at.x) < wide / 2 + GAP) & (pts[:, 1] > at.y - deep / 2 - GAP)
                   & (pts[:, 1] < at.y + deep / 2 + SMOKE_DRIFT + GAP) & (pts[:, 2] > at.z)]
        room = float(over[:, 2].min()) - GAP - at.z if len(over) else 9.0
        fire = min(FIRE_H, max(0.5, (room - 0.65) / 0.78))
        rise = min(SMOKE_RISE, max(0.5, room - 0.15 - 0.78 * fire))
        out.append((fire, rise))
        print("GATE FIRE", name, "%.2f high, smoke rises %.2f" % (fire, rise),
              "clear" if 0.78 * fire + rise + 0.15 <= room + 1e-6 else "THE DRAGON TOUCHES IT (room %.2f)" % room, flush=True)
    for c, h in STANDS:
        if len(pts) and bool((np.abs(pts - np.array(c)) < h - 0.01).all(axis=1).any()):
            print("GATE STUMP at", tuple(round(v, 2) for v in c), "THE DRAGON GOES THROUGH IT", flush=True)
    return out


def report(E, t0, t1, dragon, wall):
    """Once: is a pad cube, where clear() laid it, touched by a kicked cobblestone or the dragon between t0 and t1?"""
    if hasattr(E.gate_ruin, "reported"):
        return
    E.gate_ruin.reported = True
    stones, pts = PAD._cobbles(E, t0, t1, wall), PAD._dragon_points(E, t0, t1, dragon)
    for p in E.ruin:
        if p.rest and p.rest[2] == RUIN.PAD:
            box = (p.spot + E.ruin_aside[p.ob.name], Euler(p.w, "XYZ").to_matrix(), p.s / 2)
            hit = [n for n, bad in (("A COBBLESTONE", any(not PAD._apart(box, s, 0.0) for s in stones)),
                                    ("THE DRAGON", PAD._in_dragon(box, pts))) if bad]
            if hit:
                print("BANK: RUIN CUBE", p.ob.name, "TOUCHED BY", " AND ".join(hit), flush=True)


# ------------------------------------------------------------------ one frame
def _pixel(ob, loc, size):
    on = size > 2e-3
    if on:
        ob.location = loc
        ob.scale = (size,) * 3
    _show(ob, on)


def place(E, dt, te, pose, passes=()):
    G = E.gate_ruin
    if dt is None:
        for ob in G.tops + G.cracks + [p.ob for p in G.heap + G.fire + G.smoke]:
            _show(ob, False)
        return
    if dt < LAST and not G.solved:                           # (later all lie on their spots, whatever the way there)
        _solve(E, pose)
    if G.heights is None:
        G.heights = _heights(E, passes, pose)
    for ob in G.tops + G.cracks:
        _show(ob, True)
    G.crack_mix.inputs[0].default_value = _ss(0.0, 0.25, dt)
    for c in G.heap:
        loc, rot = _at(c, dt) if dt < LAST else (c.spot, c.w)
        c.ob.location = loc
        c.ob.rotation_euler = Euler(rot, "XYZ")
        _show(c.ob, True)

    grow = _ss(0.7, 1.4, te)
    for p in G.fire:
        ph = (te / FIRE_LIFE + p.off) % 1.0
        size = p.s * grow * _ss(0.0, 0.22, ph) * (1 - _ss(0.6, 1.0, ph))
        high = G.heights[p.i][0] * p.climb * (0.4 + 0.6 * grow)
        sway = 0.03 * math.sin(2 * math.pi * (ph + 3 * p.off))
        thin = 1 - 0.5 * ph                                  # narrower toward the top
        _pixel(p.ob, FIRES[p.i][0] + Vector((p.x * thin + sway, p.y * thin, size / 2 + (high - p.s / 2) * ph)), size)
    for p in G.smoke:
        ph = (te / SMOKE_LIFE + p.off) % 1.0
        fire, rise = G.heights[p.i]
        size = p.s * (0.6 + 0.4 * ph) * _ss(0.0, 0.15, ph) * (1 - _ss(0.7, 1.0, ph))
        if te - ph * SMOKE_LIFE < SMOKE_FROM:                # born before the fire was there
            size = 0.0
        sway = 0.05 * math.sin(2 * math.pi * ph + p.turn)
        _pixel(p.ob, FIRES[p.i][0] + Vector((p.x + sway, p.y + SMOKE_DRIFT * ph, 0.78 * fire + rise * ph)), size)
