"""The dragon's last touches, on top of fix_ep03_0222_7fec (L: voxel armour) and fix_ep03_0334_80fe (R: leather wings),
for the whole chapter: a wing skin that hangs well below the arm (so it is seen from behind and from the side too), belly
plates with grey rims and purple gaps, taller tail spikes, real tail fins, toes and claws apart, and slightly clearer
charcoal, purple and edge greys.

    finish(D)                                   # once, right after refine(D), before the list of its meshes is made

No joint, object or material is added, moved or renamed: every mesh is only swapped for a new one, so the glitch's checker
covers all of it. The gate's flying pieces choose their paths round the dragon's old outline (ruin_box), so they stay as
they were. Units: the game model's pixels (x, y down, z back).
"""
import contextlib

from mathutils import Vector

import fix_ep03_0034_8e49 as RUIN
import fix_ep03_0222_7fec as L
import fix_ep03_0334_80fe as R

CHARCOAL = (0.058, 0.054, 0.070)
PURPLE = (0.13, 0.045, 0.26)
EDGE = (0.16, 0.153, 0.19)
HEM = (0.085, 0.042, 0.080)
HANG = 15.5                                                      # how much lower the wing's rear edge hangs (below 13 the arm hides it)

# a tail fin in four steps: from, to (out from the tail's middle), front, back, half as thick as
FIN = ((1.5, 5.5, -3.0, 4.5, 0.70), (5.0, 9.0, 0.0, 7.5, 0.60), (8.5, 12.0, 4.0, 10.0, 0.50), (11.5, 13.0, 7.5, 11.8, 0.45))


@contextlib.contextmanager
def _look():
    """The new colours and the deeper hang, only while the parts are built: L and R are left as they were."""
    droop = R._droop

    def hanging(U, z):
        """One field for all three joints, as the old one: nothing at the leading edge or by the body, less at the tip."""
        return droop(U, z) + HANG * (z / 56.0) ** 2 * R._smooth(16, 46, U) * (1 - 0.45 * R._smooth(76, 104, U))

    new = ((L, "CHARCOAL", CHARCOAL), (L, "PURPLE", PURPLE), (L, "EDGE", EDGE),
           (R, "KNUCKLE", EDGE), (R, "HEM", HEM), (R, "_droop", hanging))
    old = [(m, k, getattr(m, k)) for m, k, _ in new]
    try:
        for m, k, v in new:
            setattr(m, k, v)
        yield
    finally:
        for m, k, v in old:
            setattr(m, k, v)


# ------------------------------------------------------------------ the gate's pieces keep their paths
def _keep_outline(D):
    """Remember each mesh's bounds as they are now."""
    for ob in D.root.children_recursive:
        if ob.type == "MESH":
            co = [v.co for v in ob.data.vertices]
            ob["ruin_box"] = [min(c[i] for c in co) for i in range(3)] + [max(c[i] for c in co) for i in range(3)]


def _dragon_boxes(E, dt, pose):
    """RUIN._dragon_boxes(), with the remembered bounds where a mesh has them."""
    pose(dt)
    out = []
    for ob in E.D.meshes:
        m = ob.matrix_world.copy()
        q = ob.get("ruin_box")
        if q is None:
            c = [Vector(v) for v in ob.bound_box]
        else:
            c = [Vector((x, y, z)) for x in (q[0], q[3]) for y in (q[1], q[4]) for z in (q[2], q[5])]
        w = [m @ v for v in c]
        lo, hi = [min(v[i] for v in w) for i in range(3)], [max(v[i] for v in w) for i in range(3)]
        l, h = [min(v[i] for v in c) for i in range(3)], [max(v[i] for v in c) for i in range(3)]
        out.append((lo, hi, m, m.inverted_safe(), l, h))
    return out


# ------------------------------------------------------------------ the parts
def _belly(B, z0, z1, low):
    """Plates along the belly from z0 to z1, lowest at low: each steps down to a grey rim at its rear, and a gap shows
    the purple strip above."""
    gap = 0.7
    n = max(1, int(round((z1 - z0 + gap) / (5.5 + gap))))
    d = (z1 - z0 + gap) / n
    B.add((-6.6, low - 1.9, z0 + 0.4), (6.6, low - 0.7, z1 - 0.4), L.PURPLE, flat=True)
    for k in range(n):
        a = z0 + k * d
        e = a + d - gap
        col = L.OBSIDIAN if k % 2 else L.CHARCOAL
        B.add((-6.5, low - 1.6, a), (6.5, low - 0.42, a + 0.55 * d), col)
        B.add((-7.0, low - 1.3, a + 0.45 * d), (7.0, low - 0.1, e - 0.1), col)
        B.add((-7.1, low - 1.2, e - 1.0), (7.1, low, e), L.EDGE, flat=True)


def _body():
    """(front, hips) as R._body() builds them, the last back spike taller, the belly plates appended."""
    front, hips = R._body()
    whole = L.Blocks(front + hips)                               # (a block's shade hangs on its number in the whole list)
    del whole[-4:]                                               # the last spike's three blocks, and the core after them
    L.spike(whole, 0, -0.6, 46, 6.5, w=3.4, d=6.5)
    hips[-4:-1] = whole[-3:]
    _belly(front, -14, 9, 27.8)                                  # chest
    _belly(front, 11, 28, 23.2)                                  # waist
    _belly(hips, 30, 47, 25.2)
    return front, hips


def _fin(put, size=1.0, reach=1.0, root=1.5, thick=1.0):
    """The fin's steps, each with a grey rear rim. put(from, to, half thickness, front, back, colour)."""
    for k, (u0, u1, z0, z1, half) in enumerate(FIN):
        a, c = root + (u0 - 1.5) * reach, root + (u1 - 1.5) * reach
        z0, z1, half = z0 * size, z1 * size, half * thick
        put(a, c, half, z0, z1, (L.CHARCOAL, L.OBSIDIAN, L.CHARCOAL, L.HORN)[k])
        if k < 3:                                                # (the tip is light already)
            put(a - 0.05, c + 0.05, half + 0.12, z1 - 0.8 * size, z1 + 0.05, L.EDGE)


def _tail(i):
    B = L.Blocks()
    hw = 7.0 - 5.0 * i / 11.0
    top = min(5.0, hw)
    L.clad(B, (-hw, -top, -5), (hw, hw, 5), ring=5.2 if i % 3 == 1 else 10, tile=5.5, inset=-1.2 if i < 11 else 0.4, seed=i + 40)
    L.spike(B, 0, -top + 0.6, 0, 6.5 - 3.0 * i / 11.0, w=max(1.8, 3.2 - 0.12 * i), d=5.0)

    def sides(a, c, half, z0, z1, col):
        B.both((a, -half, z0), (c, half, z1), col, flat=True)

    if i in (3, 6):                                              # small side thorns, as before
        B.both((hw - 0.6, -1, 0), (hw + 1.2, 1, 3.4), L.CHARCOAL)
        B.both((hw + 0.2, -0.6, 2.2), (hw + 2.0, 0.6, 5.0), L.HORN_DARK)
    if i == 9:                                                   # a first, small pair of fins
        _fin(sides, size=0.5, reach=0.5, root=hw - 0.5, thick=0.8)
    if i == 11:                                                  # the tip: three blocks in the middle, fins to all four sides
        for z, y, w, col in ((2.6, 0.3, 3.6, L.HORN_DARK), (5.6, 0.7, 2.6, L.HORN_DARK), (8.2, 1.2, 1.5, L.HORN)):
            B.add((-w / 2, y - w / 2, z), (w / 2, y + w / 2, z + 3.6), col, flat=True)
        _fin(sides)
        _fin(lambda a, c, half, z0, z1, col: B.add((-half, -c, z0), (half, -a, z1), col, flat=True), reach=8.5 / 11.5)
        _fin(lambda a, c, half, z0, z1, col: B.add((-half, a, z0), (half, c, z1), col, flat=True), reach=4.5 / 11.5)
    return B


def _ffoot():
    """The front foot in its old bounds: a shorter palm, three toes with air between them, hooked claws."""
    B = L.Blocks()
    L.clad(B, (-4, 0, -5), (4, 4, 4), ring=5.8, tile=4, seed=74)
    L.cap(B, (-4, 0, -5), (4, 4, 4), 2, -1, tile=4)
    L.cap(B, (-4, 0, -5), (4, 4, 4), 2, 1, tile=4)
    for x in (-2.9, 0.0, 2.9):
        for w, y0, y1, z0, z1, col in ((1.7, 0.5, 3.7, -8.2, -4.0, L.CHARCOAL), (1.4, 0.9, 3.0, -10.2, -7.9, L.HORN_DARK),
                                       (1.2, 1.3, 3.1, -11.6, -9.9, L.HORN), (0.9, 2.3, 3.95, -12.0, -10.9, L.HORN)):
            B.add((x - w / 2, y0, z0), (x + w / 2, y1, z1), col, flat=True)
    return B


def _rfoot():
    """The hind foot, the same way."""
    B = L.Blocks()
    L.clad(B, (-9, 0, -9), (9, 6, 4), ring=8.5, tile=6, seed=85)
    L.cap(B, (-9, 0, -9), (9, 6, 4), 2, -1)
    L.cap(B, (-9, 0, -9), (9, 6, 4), 2, 1)
    for x in (-6.4, 0.0, 6.4):
        for w, y0, y1, z0, z1, col in ((3.8, 0.8, 5.6, -13.6, -7.5, L.CHARCOAL), (3.1, 1.4, 4.6, -16.9, -13.2, L.HORN_DARK),
                                       (2.4, 1.9, 4.7, -19.2, -16.5, L.HORN), (1.9, 3.5, 5.9, -20.0, -18.1, L.HORN)):
            B.add((x - w / 2, y0, z0), (x + w / 2, y1, z1), col, flat=True)
    return B


# ------------------------------------------------------------------ putting it on
def finish(D):
    _keep_outline(D)
    RUIN._dragon_boxes = _dragon_boxes                           # (_solve() looks it up by this name)

    def swap(pivot, B, flip=False, but=()):
        ob = next(o for o in pivot.children if o.type == "MESH" and o not in but)
        R._swap(ob, B, flip, D.mat)

    with _look():
        front, hips = _body()
        swap(D.parts["body"], front)
        swap(D.parts["spine"], hips)
        for i, p in enumerate(D.neck):                           # neck, head, jaw and the wings' bones: the same blocks,
            swap(p, L._neck(i))                                  # only in the new colours
        swap(D.head, L._head())
        swap(D.jaw, L._jaw())
        for i, p in enumerate(D.tail):
            swap(p, _tail(i))
        _, _, fore, _, hand, _ = L._wing_parts()
        arm, skins = R._arm(), R._skins()
        legs = L._fleg()[:2] + (_ffoot(),) + L._rleg()[:2] + (_rfoot(),)
        for side in ("l", "r"):
            flip = side == "l"                                   # the parts named 'l' lie at -x
            for pivot, B in ((D.wing[side], arm), (D.tip[side], fore), (D.wrist[side], hand)):
                swap(pivot, B, flip, but=D.skins[side])
            for ob, B in zip(D.skins[side], skins):
                R._swap(ob, B, flip, D.mat)
            for p, B in zip(D.legs[side], legs):
                swap(p, B, flip)
