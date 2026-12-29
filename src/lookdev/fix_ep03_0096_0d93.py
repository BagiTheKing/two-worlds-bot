"""The dragon's last touches, on top of fix_ep03_0222_7fec (L: voxel armour) and fix_ep03_0334_80fe (R: leather wings),
for the whole chapter: a wing skin that hangs well below the arm (so it is seen from behind and from the side too), belly
plates with grey rims and purple gaps, taller light-tipped spikes on back and tail, real tail fins, toes and claws apart,
and slightly clearer charcoal, purple and edge greys.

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
HANG = 21.0                                                      # how deep the skin hangs behind the arm, at its lowest
BELLY_RIM = (0.24, 0.23, 0.275)                                  # these two on the belly only: it lies in the shade
BELLY_GAP = (0.20, 0.07, 0.40)
CLAW = (0.42, 0.405, 0.44)

# a tail fin in four steps: from, to (parts of its reach), front, back, half as thick as
FIN = ((0.0, 0.36, -5.0, 5.0, 1.10), (0.31, 0.66, -2.5, 8.0, 0.95), (0.61, 0.90, 1.5, 10.5, 0.80), (0.85, 1.0, 5.5, 11.8, 0.70))
# the tail's segments with fins: reach to the sides, up, down; size along the tail, thickness
FINS = {7: (6.5, 7.0, 4.0, 0.60, 0.80), 9: (9.0, 8.0, 5.5, 0.85, 0.90), 11: (13.0, 9.5, 6.0, 1.0, 1.0)}


@contextlib.contextmanager
def _look():
    """The new colours and the deeper hang, only while the parts are built: L and R are left as they were."""
    droop = R._droop

    def hanging(U, z):
        """One field for all three joints, as the old one. From behind and below one looks along the wing, some 10 degrees
        to it: a skin that sinks evenly toward the rear is seen edge-on, however low its rear edge. So it drops at once
        behind the arm, like a curtain, and rises again toward the rear edge (which stays clear of the pad on the
        downstroke). Nothing at the leading edge or by the body, hardly any at the tip (it passes the players), a little
        less at the elbow: two bays, and no gap when it bends."""
        curtain = R._smooth(3, 26, z) * (1 - 0.55 * R._smooth(26, 54, z))
        span = R._smooth(16, 48, U) * (1 - 0.9 * R._smooth(68, 90, U))
        elbow = 1 - 0.25 * (1 - R._smooth(0, 10, abs(U - 56)))
        return droop(U, z) + HANG * curtain * span * elbow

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
def _skins():
    """R._skins() with the forearm's and the hand's skin reaching further under their neighbour, close behind the arm too:
    that is where it hangs deepest now, and would open when the wing bends."""
    arm = R._skins()[0]
    fore = R._skin(0, 24, 56, 0.5, wedge=1.9, inward=15)
    R._finger(fore, 56, R.FINGERS[2], 0.5)
    hand = R._skin(0, 32, 80, 1.0, wedge=2.8, inward=9)
    R._finger(hand, 80, R.FINGERS[4], 1.0)
    R._finger(hand, 80, R.FINGERS[3], 1.15)
    return arm, fore, hand


def _spike(B, y, z, h, w, d=6.5):
    """An upright stepped spike, its foot at y, with a big light tip: it reads from far away."""
    for k, (f0, f1, s, col) in enumerate(((-0.10, 0.40, 1.0, L.CHARCOAL), (0.34, 0.66, 0.74, L.OBSIDIAN), (0.60, 1.0, 0.5, L.HORN))):
        zc = z + 0.1 * d * k
        B.add((-w * s / 2, y - h * f1, zc - d * s / 2), (w * s / 2, y - h * f0, zc + d * s / 2), col, flat=True)


def _belly(B, z0, z1, low):
    """Big plates along the belly from z0 to z1, lowest at low: each steps down to a light grey rim at its rear, and a
    wide gap shows the purple strip above."""
    gap = 1.5
    n = max(1, int(round((z1 - z0 + gap) / 9.5)))
    d = (z1 - z0 + gap) / n
    B.add((-7.3, low - 2.8, z0 + 0.4), (7.3, low - 1.75, z1 - 0.4), BELLY_GAP, flat=True)
    for k in range(n):
        a = z0 + k * d
        e = a + d - gap
        B.add((-6.8, low - 2.6, a), (6.8, low - 1.15, a + 0.5 * (e - a)), L.OBSIDIAN)
        B.add((-7.4, low - 2.4, a + 0.4 * (e - a)), (7.4, low - 0.25, e - 0.1), L.CHARCOAL)
        B.add((-7.6, low - 2.3, e - 1.6), (7.6, low, e), BELLY_RIM, flat=True)


def _body():
    """(front, hips) as R._body() builds them, with the light-tipped spikes from behind the wings on (the first one, by
    the rider, stays) and the belly plates."""
    front, hips = R._body()
    del front[-6:]                                               # its spikes at z 12 and 21, three blocks each
    for z, h in ((12, 10), (21, 9.8)):
        _spike(front, 0.8, z, h, 3.8)
    core = hips.pop()
    del hips[-9:]                                                # the three spikes on the hips
    for z, h in ((30, 9.6), (38, 9.4), (46, 9.2)):
        _spike(hips, 0.8 if z < 43 else -0.6, z, h, 3.8)
    hips.append(core)
    _belly(front, -14, 9, 28.8)                                  # chest
    _belly(front, 11, 28, 24.2)                                  # waist
    _belly(hips, 30, 47, 26.2)
    return front, hips


def _fin(put, root, reach, size, thick):
    """One fin, reach px out from root: its steps, each with a grey rear rim.
    put(from, to, half thickness, front, back, colour)."""
    for k, (f0, f1, z0, z1, half) in enumerate(FIN):
        a, c = root + f0 * reach, root + f1 * reach
        z0, z1, half = z0 * size, z1 * size, half * thick
        put(a, c, half, z0, z1, (L.CHARCOAL, L.OBSIDIAN, L.CHARCOAL, L.HORN)[k])
        if k < 3:                                                # (the tip is light already)
            put(a - 0.05, c + 0.05, half + 0.12, z1 - 1.2 * size, z1 + 0.05, L.EDGE)


def _tail(i):
    B = L.Blocks()
    hw = 7.0 - 5.0 * i / 11.0
    top = min(5.0, hw)
    L.clad(B, (-hw, -top, -5), (hw, hw, 5), ring=5.2 if i % 3 == 1 else 10, tile=5.5, inset=-1.2 if i < 11 else 0.4, seed=i + 40)
    if i not in FINS:                                            # (there the upright fin carries the row on)
        _spike(B, -top + 0.6, 0, 9.0 - 3.5 * i / 11.0, 3.8 - 0.1 * i, d=6.0)
    if i in (3, 5):                                              # small side thorns, as before
        B.both((hw - 0.6, -1, 0), (hw + 1.2, 1, 3.4), L.CHARCOAL)
        B.both((hw + 0.2, -0.6, 2.2), (hw + 2.0, 0.6, 5.0), L.HORN_DARK)
    if i == 11:                                                  # the tip: three blocks in the middle of its fins
        for z, y, w, col in ((2.6, 0.3, 3.6, L.HORN_DARK), (5.6, 0.7, 2.6, L.HORN_DARK), (8.2, 1.2, 1.5, L.HORN)):
            B.add((-w / 2, y - w / 2, z), (w / 2, y + w / 2, z + 3.6), col, flat=True)
    if i in FINS:                                                # fins to both sides, up and down
        out, up, down, size, thick = FINS[i]
        root = hw - 0.5
        _fin(lambda a, c, half, z0, z1, col: B.both((a, -half, z0), (c, half, z1), col, flat=True), root, out, size, thick)
        _fin(lambda a, c, half, z0, z1, col: B.add((-half, -c, z0), (half, -a, z1), col, flat=True), root, up, size, thick)
        _fin(lambda a, c, half, z0, z1, col: B.add((-half, a, z0), (half, c, z1), col, flat=True), root, down, size, thick)
    return B


def _ffoot():
    """The front foot in its old bounds: a short palm, three thin dark toes with air between them, long light claws."""
    B = L.Blocks()
    L.clad(B, (-4, 0, -3), (4, 4, 4), ring=5.8, tile=4, seed=74)
    L.cap(B, (-4, 0, -3), (4, 4, 4), 2, -1, tile=4)
    L.cap(B, (-4, 0, -3), (4, 4, 4), 2, 1, tile=4)
    for x in (-3.1, 0.0, 3.1):
        for w, y0, y1, z0, z1, col in ((1.6, 0.5, 3.7, -7.8, -2.0, L.CHARCOAL), (1.4, 1.0, 3.1, -11.2, -7.4, CLAW),
                                       (1.1, 2.0, 3.95, -12.0, -10.2, CLAW)):
            B.add((x - w / 2, y0, z0), (x + w / 2, y1, z1), col, flat=True)
    return B


def _rfoot():
    """The hind foot, the same way."""
    B = L.Blocks()
    L.clad(B, (-9, 0, -6), (9, 6, 4), ring=8.5, tile=6, seed=85)
    L.cap(B, (-9, 0, -6), (9, 6, 4), 2, -1)
    L.cap(B, (-9, 0, -6), (9, 6, 4), 2, 1)
    for x in (-7.0, 0.0, 7.0):
        for w, y0, y1, z0, z1, col in ((3.2, 0.8, 5.6, -13.2, -4.5, L.CHARCOAL), (2.7, 1.5, 4.8, -18.6, -12.8, CLAW),
                                       (2.1, 3.2, 5.9, -20.0, -17.2, CLAW)):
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
        arm, skins = R._arm(), _skins()
        legs = L._fleg()[:2] + (_ffoot(),) + L._rleg()[:2] + (_rfoot(),)
        for side in ("l", "r"):
            flip = side == "l"                                   # the parts named 'l' lie at -x
            for pivot, B in ((D.wing[side], arm), (D.tip[side], fore), (D.wrist[side], hand)):
                swap(pivot, B, flip, but=D.skins[side])
            for ob, B in zip(D.skins[side], skins):
                R._swap(ob, B, flip, D.mat)
            for p, B in zip(D.legs[side], legs):
                swap(p, B, flip)
