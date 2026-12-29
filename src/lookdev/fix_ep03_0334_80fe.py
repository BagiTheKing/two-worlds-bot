"""The dragon's wings, back and waist, on top of the voxel look of fix_ep03_0222_7fec (for the whole chapter): a dark
leathery skin that sags between thick, tapering, knuckled fingers, deeper scallops, an arm that thins from the shoulder
to the wrist, a back spike row that is taller in the middle, and hips that bend a little at the waist.

    refine(D)                                   # once, right after dress(D): swaps those meshes, adds the hips
    pose_wings(D, flap, amp, glide, fold)       # every frame, in place of pose_wrist()

No old joint moves; only D.parts["spine"] is new, and it carries nothing but the hips' plates. Head, neck, tail, legs,
forearm and hand stay as they are. Units: the game model's pixels (x, y down, z back).
"""
import math

import bpy

import fix_ep03_0222_7fec as L
from dragon import mc

MEMBRANE = (0.036, 0.017, 0.026)
HEM = (0.060, 0.028, 0.055)
FINGER = (0.115, 0.108, 0.135)
SAG = 5.0                                                        # the deepest the skin hangs between two bones
WAIST = (0, 11, 29)                                              # where the hips turn, in the body's own pixels

# what the skin is stretched over, seen from above: (out, back) from the shoulder, front end and rear end
BONES = (((0, 0), (0, 56)), ((53, 4), (30, 55)), ((54.5, 4), (54.5, 54)), ((78.8, 3), (78.8, 46)),
         ((82.5, 3), (89, 40)), ((82, 3), (98, 31)), ((112, 0), (112, 6)))
# the membrane's rear edge: a point at each finger's end
RIM = ((0, 56), (30, 55), (56, 54), (80, 46), (89, 40), (98, 31), (112, 6))


def _smooth(a, b, x):
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


# ------------------------------------------------------------------ the wings
def _bay(U, z):
    """Between which two bones this point of the skin lies: (the place between them 0..1, how far they are apart)."""
    xs = []
    for (u0, z0), (u1, z1) in BONES:
        f = min(1.0, max(0.0, (z - z0) / (z1 - z0)))
        xs.append(u0 + (u1 - u0) * f)
    xs.sort()
    U = min(xs[-1], max(xs[0], U))
    for a, b in zip(xs, xs[1:]):
        if U <= b:
            return ((U - a) / (b - a) if b - a > 1e-6 else 0.0), b - a
    return 0.0, 0.0


def _droop(U, z):
    """How far the wing hangs below its flat plane there, U px from the shoulder and z back. One field for all three
    joints, so they meet. Nothing at the leading edge, nor close to the body (the thighs, and Steve under it)."""
    f, wide = _bay(U, z)
    hang = 2.5 * (z / 56.0) ** 2 + min(SAG, 0.15 * wide) * math.sin(math.pi * f) * _smooth(2, 14, z)
    return _smooth(12, 30, U) * hang


def _chord(U):
    U = min(112.0, max(0.0, U))
    for (u0, c0), (u1, c1) in zip(RIM, RIM[1:]):
        if U <= u1:
            f = (U - u0) / (u1 - u0)
            return 2.0 * round((c0 + (c1 - c0) * f - 0.36 * (u1 - u0) * math.sin(math.pi * f)) / 2.0)
    return 6.0


def _skin(start, end, base, y, wedge=0.0, inward=0.0):
    """One joint's membrane in blocks of 4 x 4 px, each as low as the skin hangs there. Arguments as in the old one."""
    B = L.Blocks()

    def piece(u, v, z0, z1, half, col):
        d = [_droop(base + a, z) for a in (u, v) for z in (z0, z1)]
        lo, hi = min(d), max(d)
        # each block reaches just past the top of its lower neighbour: no slit, and the fingers stay proud of it below
        B.add((u, y + lo - half, z0), (v, y + max(lo + half, hi - half + 0.2), z1), col)

    u = start - inward
    while u < end - 1e-6:
        v = min(u + 4.0, end)
        if u < start < v:
            v = start
        mid = (u + v) / 2
        z0 = 1.0 + max(0.0, start - mid) * wedge
        z1 = _chord(base + mid) - (0.8 if mid < start else 0.0)
        hem = z1 - 1.6
        if z0 < hem:
            cuts = [z0] + [4.0 * k for k in range(1, 15) if z0 + 1.0 <= 4.0 * k <= hem - 1.0] + [hem]
            for a, b in zip(cuts, cuts[1:]):
                f, _ = _bay(base + mid, (a + b) / 2)
                k = 0.65 + 0.55 * math.sin(math.pi * f)          # darkest beside the bones
                piece(u, v, a, b, 0.5, tuple(c * k for c in MEMBRANE))
            piece(u, v, hem, z1, 0.6, HEM)
        u = v
    return B


def _finger(B, base, a, c, y):
    """A finger bone from a to c (out, back), following the skin down: thick at the root, thin at the end, a knuckle at
    the root and halfway, a small claw past the rear edge."""
    n = max(2, int(math.ceil((c[1] - a[1]) / 2.6)))
    slope = abs(c[0] - a[0]) / n

    def bone(f, d, wider, thicker, col):
        u, z = a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f
        w = 4.4 - 2.4 * f + slope * 0.7 + wider
        th = 2.6 - 1.4 * f + thicker
        m = y + _droop(base + u, z)
        B.add((u - w / 2, m - th, z - d), (u + w / 2, m + th + 0.7, z + d), col, flat=True)   # (0.7: proud of the sag beside it)

    for k in range(n):
        bone((k + 0.5) / n, 0.5 * (c[1] - a[1]) / n + 0.3, 0.0, 0.12 * (k % 2), FINGER)
    for f in (0.0, 0.5):
        bone(f, 1.5, 1.2, 0.5, L.CHARCOAL)
    m = y + _droop(base + c[0], c[1])
    B.add((c[0] - 1.0, m - 0.9, c[1] - 0.6), (c[0] + 1.0, m + 1.3, c[1] + 2.2), L.HORN)


def _arm():
    """The upper arm, thinner in three steps: thicker than it was up, down and to the rear, never ahead."""
    B = L.Blocks()
    L.clad(B, (-3, -6.2, -5), (18, 6.2, 6.6), axis=0, ring=9.7, tile=9, seed=60)
    L.clad(B, (16, -5.1, -4.8), (37, 5.1, 5.4), axis=0, ring=9.7, tile=8, seed=65)
    L.clad(B, (35, -4.1, -4.1), (54, 4.1, 4.1), axis=0, ring=10, tile=8, seed=61)
    return B


def _skins():
    """The three joints' membranes with their fingers: arm, forearm, hand."""
    arm = _skin(-4, 56, 0, 0.0)
    _finger(arm, 0, (53, 4), (30, 55), 0.0)
    _finger(arm, 0, (54.5, 4), (54.5, 54), 0.15)
    fore = _skin(0, 24, 56, 0.5, wedge=3.7, inward=14)
    _finger(fore, 56, (22.8, 3), (22.8, 46), 0.5)
    hand = _skin(0, 32, 80, 1.0, wedge=3.7, inward=8)
    _finger(hand, 80, (2, 3), (18, 31), 1.0)
    _finger(hand, 80, (2.5, 3), (9, 40), 1.15)                   # (a hair lower: their roots share one place)
    return arm, fore, hand


# ------------------------------------------------------------------ the body in two
def _body():
    """(front, hips). Built in the old look's own order in one list, because the plates' shades hang on their number;
    only the spikes' heights are new."""
    B = L.Blocks()
    L.clad(B, (-12, 0, -16), (12, 24, 12), ring=9.3, tile=8, seed=1)               # shoulders
    L.cap(B, (-12, 0, -16), (12, 24, 12), 2, -1, tile=7)
    L.clad(B, (-10.5, 0.4, 10), (10.5, 22, 32), ring=11, tile=7.5, seed=2)          # waist
    h0 = len(B)
    L.clad(B, (-12, 0.2, 29), (12, 24, 48), ring=9.5, tile=8, seed=3)               # hips
    L.cap(B, (-12, 0.2, 29), (12, 24, 48), 2, 1, tile=7)
    L.clad(B, (-9.5, -1.4, 43), (9.5, 14.5, 54), ring=11, tile=6.5, seed=4)         # over the tail's root
    h1 = len(B)
    L.clad(B, (-14, 7, -14.5), (14, 27, 10), ring=8.2, tile=8, seed=5)              # the deep chest
    L.cap(B, (-14, 7, -14.5), (14, 27, 10), 2, -1, tile=7)
    L.cap(B, (-14, 7, -14.5), (14, 27, 10), 2, 1, tile=7)
    L.clad(B, (-11, 10, -22), (11, 25.5, -12.5), ring=9.5, tile=7, seed=6)          # the collar under the neck
    L.cap(B, (-11, 10, -22), (11, 25.5, -12.5), 2, -1, tile=7)
    for lo, hi, col in (((9.5, -1.6, -12), (14.6, 3.2, -5), L.CHARCOAL), ((9.8, -2.4, -6), (15.4, 4.4, 1.5), L.OBSIDIAN),
                        ((10.2, -3.0, 0.6), (15.0, 3.8, 1.8), L.EDGE), ((9.6, -1.2, 1), (14.2, 5.0, 6), L.CHARCOAL)):
        B.both(lo, hi, col)                                                        # shoulder plates over the wing's root
    for z, h in ((3, 6), (12, 10), (21, 9.5)):
        L.spike(B, 0, 0.8, z, h, w=3.4, d=6.5)
    h2 = len(B)
    for z, h in ((30, 8.5), (38, 7), (46, 5)):
        L.spike(B, 0, 0.8 if z < 43 else -0.6, z, h, w=3.4, d=6.5)
    B.add((-8.6, 2.4, 22), (8.6, 20, 32), L.PURPLE)                                # reaches into the waist: no gap in the bend
    return L.Blocks(B[:h0] + B[h1:h2]), L.Blocks(B[h0:h1] + B[h2:])


# ------------------------------------------------------------------ putting it on
def _swap(ob, B, flip, mat):
    """New blocks for an object the old look made; its old mesh goes."""
    old = ob.data
    name = old.name
    me = L._mesh(name + "_new", B, flip)
    me.materials.append(mat)
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
        me.name = name


def refine(D):
    body = D.parts["body"]
    cols = list(D.root.users_collection)

    def link(ob, parent):
        for c in cols:
            c.objects.link(ob)
        ob.parent = parent
        return ob

    front, hips = _body()
    _swap(next(o for o in body.children if o.type == "MESH"), front, False, D.mat)
    spine = link(bpy.data.objects.new(f"{D.name}_spine", None), body)
    spine.location = mc(WAIST)
    spine.rotation_mode = "XYZ"
    D.parts["spine"] = spine
    me = L._mesh(f"{D.name}_hips_plates", hips, False)
    me.materials.append(D.mat)
    ob = link(bpy.data.objects.new(f"{D.name}_hips_plates", me), spine)
    ob.location = -mc(WAIST)
    ob["dragon"] = True

    arm, skins = _arm(), _skins()
    for side in ("l", "r"):
        flip = side == "l"                                       # the parts named 'l' lie at -x
        bone = next(o for o in D.wing[side].children if o.type == "MESH" and o not in D.skins[side])
        _swap(bone, arm, flip, D.mat)
        for ob, B in zip(D.skins[side], skins):
            _swap(ob, B, flip, D.mat)


def pose_wings(D, flap, amp, glide, fold):
    """pose_wrist(), and with it: the folded skin's sag is gathered in too, and the hips stay in line with the tail while
    the chest heaves with the wingbeat. Only from the pose just set."""
    L.pose_wrist(D, flap, amp, glide, fold)
    for side in ("l", "r"):
        for ob in D.skins[side]:
            ob.scale = (1.0, 1.0 - 0.75 * fold, 1.0 - 0.5 * fold)
    most = math.radians(3.0)
    turn = min(most, max(-most, 0.5 * D.tail[0].rotation_euler.z))
    D.parts["spine"].rotation_euler = (-D.parts["body"].rotation_euler.x, 0.0, turn)
