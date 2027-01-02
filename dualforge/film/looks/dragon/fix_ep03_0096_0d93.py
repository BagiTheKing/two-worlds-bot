"""The dragon's last touches, on top of fix_ep03_0222_7fec (L: voxel armour) and fix_ep03_0334_80fe (R: leather wings),
for the whole chapter: a wing skin that hangs well below the arm (so it is seen from behind and from the side too), belly
plates with grey rims and purple gaps, taller light-tipped spikes on back and tail, real tail fins, toes and claws apart,
and slightly clearer charcoal, purple and edge greys.

    finish(D)                                   # once, right after refine(D), before the list of its meshes is made
    pose_skins(D, glide)                        # every frame, after pose_wings(): spread for a glide, the skin is drawn tight

No joint, object or material is added, moved or renamed: every mesh is only swapped for a new one, so the glitch's checker
covers all of it. The gate's flying pieces choose their paths round the dragon's old outline (ruin_box), so they stay as
they were. Units: the game model's pixels (x, y down, z back).
"""
import contextlib
import math

import bpy
from mathutils import Vector

try:
    import fix_ep03_0034_8e49 as RUIN              # the broken gate: only Episode 3 has it
except ImportError:
    RUIN = None
import fix_ep03_0222_7fec as L
import fix_ep03_0334_80fe as R

CHARCOAL = (0.058, 0.054, 0.070)
PURPLE = (0.13, 0.045, 0.26)
EDGE = (0.16, 0.153, 0.19)
MEMBRANE = (0.120, 0.052, 0.070)                                 # brown-violet, clearly lighter than the arm, also in the shade
HEM = (0.175, 0.085, 0.120)
HANG = 21.0                                                      # how deep the skin hangs behind the upper arm, at its lowest
HANG_OUT = 28.0                                                  # and behind the forearm and the hand (these pass beside the pad)
BELLY_RIM = (0.24, 0.23, 0.275)                                  # these two on the belly only: it lies in the shade
BELLY_GAP = (0.20, 0.07, 0.40)
CLAW = (0.62, 0.59, 0.53)                                        # bone

# a tail fin in four steps: from, to (parts of its reach), front, back, half as thick as
FIN = ((0.0, 0.36, -5.0, 5.0, 1.10), (0.31, 0.66, -2.5, 8.0, 0.95), (0.61, 0.90, 1.5, 10.5, 0.80), (0.85, 1.0, 5.5, 11.8, 0.70))
# the tail's segments with fins: reach to the sides, up, down; size along the tail, thickness
FINS = {7: (8.0, 10.0, 7.0, 0.75, 0.90), 9: (11.0, 12.0, 8.5, 0.92, 1.0), 11: (13.0, 11.0, 8.0, 1.0, 1.0)}
NO_SPIKE = (7, 8, 9, 10, 11)                                     # the fins' own segments and those between: clear sky round each fin

OLD_DROOP = R._droop


# ------------------------------------------------------------------ how the skin hangs: one field for all three joints
def _curtain(U, z):
    """From behind and below one looks along the wing, some 10 degrees to it: a skin that sinks evenly toward the rear is
    seen edge-on, however low its rear edge. So it drops at once behind the arm and rises again toward the rear edge.
    0..1; nothing at the leading edge or by the body; nearer to the arm on the hand, where the wing is narrow."""
    low = 26 - 10 * R._smooth(76, 108, U)
    return R._smooth(3, low, z) * (1 - 0.55 * R._smooth(low, low + 28, z)) * R._smooth(16, 48, U)


def _slack(U, z):
    """While it flaps: deep at the finger bones, higher between them, falling away fast beside each bone, so the lower edge
    shows sharp points (elbow, wrist, hand) and bays."""
    f, wide = R._bay(U, z)
    bays = 1 - 0.42 * min(1.0, wide / 16.0) * max(0.0, math.sin(math.pi * f)) ** 0.7
    elbow = 1 - 0.15 * (1 - R._smooth(0, 8, abs(U - 56)))        # (no gap there when it bends)
    tip = 1 - 0.55 * R._smooth(90, 111, U)
    deep = HANG + (HANG_OUT - HANG) * R._smooth(54, 68, U)
    return 2.5 * (z / 56.0) ** 2 * R._smooth(12, 30, U) + deep * _curtain(U, z) * bays * elbow * tip


def _taut(U, z):
    """Spread for a glide: drawn nearly flat outside the elbow (there it passes over the freed players), some slack left
    on the upper arm."""
    return OLD_DROOP(U, z) * (1 - 0.7 * R._smooth(52, 66, U)) + 0.6 * HANG * _curtain(U, z) * (1 - R._smooth(38, 52, U))


@contextlib.contextmanager
def _look():
    """The new colours, only while the parts are built: L and R are left as they were."""
    new = ((L, "CHARCOAL", CHARCOAL), (L, "PURPLE", PURPLE), (L, "EDGE", EDGE), (R, "KNUCKLE", EDGE),
           (R, "MEMBRANE", MEMBRANE), (R, "HEM", HEM))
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
def _finger(B, base, line, y, droop):
    """R._finger(), but each step reaches from above the highest to below the lowest skin beside it: where the skin drops
    steeply the bone is as deep as the drop, and stays a little proud of it on both sides from its root to its point. It
    is narrow: seen from behind the bones stand in front of the skin, and wide ones hid it like a wall."""
    (u0, za), (u1, zc), _ = line
    n = max(2, int(math.ceil(math.hypot(u1 - u0, zc - za) / 2.6)))

    def bone(f, d, wider, thicker, col):
        U, z = R._out(line, f), za + (zc - za) * f
        side = abs(R._out(line, f + 0.5 / n) - R._out(line, f - 0.5 / n))      # how far this step moves sideways
        w = 3.0 - 1.2 * f + side * 0.6 + wider
        th = 1.3 - 0.4 * f + thicker
        skin = [droop(U + a, max(0.0, z + c)) for a in (-w / 2, w / 2) for c in (-3.0, 0.0, 3.0)]
        u = U - base
        B.add((u - w / 2, y + min(skin) - th, z - d), (u + w / 2, y + max(skin) + th, z + d), col, flat=True)

    for k in range(n):
        bone((k + 0.5) / n, 0.5 * (zc - za) / n + 0.3, 0.0, 0.12 * (k % 2), R.FINGER)
    for f in (4.2 / (zc - za), 0.5):
        bone(f, 1.5, 1.2, 0.5, R.KNUCKLE)
    u, m = u1 - base, y + droop(u1, zc)
    B.add((u - 0.9, m - 1.3, zc - 0.6), (u + 0.9, m + 1.5, zc + 2.2), L.HORN)


def _skins(droop):
    """R._skins() on this field, the forearm's and the hand's skin reaching further under their neighbour, close behind
    the arm too: that is where it hangs deepest, and would open when the wing bends. The blocks are the same in number
    and order for every field."""
    old = R._droop
    R._droop = droop                                             # (R._skin() looks it up by this name)
    try:
        arm = R._skin(-4, 56, 0, 0.0)
        fore = R._skin(0, 24, 56, 0.5, wedge=1.8, inward=15)
        hand = R._skin(0, 32, 80, 1.0, wedge=2.4, inward=10)
    finally:
        R._droop = old
    for B, base, line, y in ((arm, 0, 0, 0.0), (arm, 0, 1, 0.15), (fore, 56, 2, 0.5), (hand, 80, 4, 1.0), (hand, 80, 3, 1.15)):
        _finger(B, base, R.FINGERS[line], y, droop)
    return arm, fore, hand


def _put_skin(ob, slack, taut, flip, mat):
    """The hanging skin, and as a shape key the same blocks drawn tight."""
    R._swap(ob, slack, flip, mat)
    ob.shape_key_add(name="Basis", from_mix=False)
    key = ob.shape_key_add(name="taut", from_mix=False)
    me = L._mesh("taut_tmp", taut, flip)
    co = [0.0] * (3 * len(me.vertices))
    me.vertices.foreach_get("co", co)
    key.data.foreach_set("co", co)
    key.value = 0.0
    bpy.data.meshes.remove(me)


def pose_skins(D, glide):
    """How tight the wings' skins are, only from the pose: hanging while they beat, tight when held out for a glide."""
    v = min(1.0, max(0.0, glide))
    for side in ("l", "r"):
        for ob in D.skins[side]:
            key = ob.data.shape_keys.key_blocks["taut"]
            if abs(key.value - v) > 1e-5:                        # (each write makes Blender rebuild the mesh)
                key.value = v


def _spike(B, y, z, h, w, d=6.5):
    """An upright stepped spike, its foot at y, with a big light tip: it reads from far away."""
    for k, (f0, f1, s, col) in enumerate(((-0.10, 0.40, 1.0, L.CHARCOAL), (0.34, 0.66, 0.74, L.OBSIDIAN), (0.60, 1.0, 0.5, L.HORN))):
        zc = z + 0.1 * d * k
        B.add((-w * s / 2, y - h * f1, zc - d * s / 2), (w * s / 2, y - h * f0, zc + d * s / 2), col, flat=True)


def _belly(B, z0, z1, low, half, rise):
    """Big plates round the belly from z0 to z1, lowest at low and rise px up both flanks (half: how far out the body's own
    armour reaches): each steps out to a light grey rim at its rear, and a wide gap shows the purple under them."""
    gap = 1.5
    n = max(1, int(round((z1 - z0 + gap) / 9.5)))
    d = (z1 - z0 + gap) / n
    top = low - rise

    def wrap(over, z_a, z_b, col, flat, up=0.0):
        """One layer, over px outside the body's armour (1.8 px of room between it and low): below, and up the flanks."""
        B.add((-half - over, low - 2.8, z_a), (half + over, low - 1.8 + over, z_b), col, flat=flat)
        B.both((half - 1.0, top + up, z_a), (half + over, low - 2.6, z_b), col, flat=flat)

    wrap(0.12, z0 + 0.4, z1 - 0.4, BELLY_GAP, True, up=0.8)
    for k in range(n):
        a = z0 + k * d
        e = a + d - gap
        wrap(0.65, a, a + 0.5 * (e - a), L.OBSIDIAN, False, up=0.6)
        wrap(1.4, a + 0.4 * (e - a), e - 0.1, L.CHARCOAL, False, up=0.2)
        wrap(1.8, e - 1.6, e, BELLY_RIM, True)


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
    _belly(front, -14, 9, 28.8, 14.0, 11.0)                      # chest
    _belly(front, 11, 28, 24.2, 10.5, 12.0)                      # waist
    _belly(hips, 30, 47, 26.2, 12.0, 12.0)
    return front, hips


def _fin(put, root, reach, size, thick):
    """One fin, reach px out from root: its steps, each with a wide light rear rim.
    put(from, to, half thickness, front, back, colour)."""
    for k, (f0, f1, z0, z1, half) in enumerate(FIN):
        a, c = root + f0 * reach, root + f1 * reach
        z0, z1, half = z0 * size, z1 * size, half * thick
        put(a, c, half, z0, z1, (L.CHARCOAL, L.OBSIDIAN, L.CHARCOAL, L.HORN)[k])
        if k < 3:                                                # (the tip is light already)
            put(a - 0.05, c + 0.05, half + 0.12, z1 - 2.2 * size, z1 + 0.05, L.HORN)


def _tail(i):
    B = L.Blocks()
    hw = 7.0 - 5.0 * i / 11.0
    top = min(5.0, hw)
    L.clad(B, (-hw, -top, -5), (hw, hw, 5), ring=5.2 if i % 3 == 1 else 10, tile=5.5, inset=-1.2 if i < 11 else 0.4, seed=i + 40)
    if i not in NO_SPIKE:                                        # (there the upright fins carry the row on)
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
    B.both((0.6, 0.9, -4.6), (2.5, 3.3, -2.0), L.PURPLE, flat=True)          # between the toes
    for x in (-3.1, 0.0, 3.1):
        for w, y0, y1, z0, z1, col in ((1.5, 0.4, 3.6, -6.8, -2.0, L.CHARCOAL), (1.7, 0.7, 3.8, -10.8, -6.0, CLAW),
                                       (1.3, 1.8, 3.95, -12.0, -10.0, CLAW)):
            B.add((x - w / 2, y0, z0), (x + w / 2, y1, z1), col, flat=True)
    return B


def _rfoot():
    """The hind foot, the same way."""
    B = L.Blocks()
    L.clad(B, (-9, 0, -6), (9, 6, 4), ring=8.5, tile=6, seed=85)
    L.cap(B, (-9, 0, -6), (9, 6, 4), 2, -1)
    L.cap(B, (-9, 0, -6), (9, 6, 4), 2, 1)
    B.both((1.4, 1.4, -8.8), (5.6, 4.9, -4.5), L.PURPLE, flat=True)          # between the toes
    for x in (-7.0, 0.0, 7.0):
        for w, y0, y1, z0, z1, col in ((3.2, 0.7, 5.5, -11.6, -4.5, L.CHARCOAL), (3.6, 0.9, 5.7, -18.0, -10.4, CLAW),
                                       (2.6, 2.6, 5.9, -20.0, -16.6, CLAW)):
            B.add((x - w / 2, y0, z0), (x + w / 2, y1, z1), col, flat=True)
    return B


# ------------------------------------------------------------------ putting it on
def finish(D):
    _keep_outline(D)
    if RUIN:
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
        arm, slack, taut = R._arm(), _skins(_slack), _skins(_taut)
        legs = L._fleg()[:2] + (_ffoot(),) + L._rleg()[:2] + (_rfoot(),)
        for side in ("l", "r"):
            flip = side == "l"                                   # the parts named 'l' lie at -x
            for pivot, B in ((D.wing[side], arm), (D.tip[side], fore), (D.wrist[side], hand)):
                swap(pivot, B, flip, but=D.skins[side])
            for ob, B, B1 in zip(D.skins[side], slack, taut):
                _put_skin(ob, B, B1, flip, D.mat)
            for p, B in zip(D.legs[side], legs):
                swap(p, B, flip)
