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
FINGER = (0.088, 0.082, 0.104)
KNUCKLE = L.EDGE                                                 # a little lighter than the bone, or it reads as a gap in it
SAG = 5.0                                                        # the deepest the skin hangs between two bones
WAIST = (0, 11, 29)                                              # where the hips turn, in the body's own pixels

# the fingers, seen from above: root and end (out, back) from the shoulder, and how far the middle bows sideways, so that
# each sets off outward or inward and then curves round to the rear. Two from the elbow, three in a fan from the wrist.
FINGERS = (((53, 4), (30, 55), -4.0), ((54.5, 4), (52, 54.5), -2.0),
           ((79.5, 4), (73, 48), -2.0), ((80.5, 4.5), (90, 41), 2.5), ((82.5, 4), (102, 27), 3.0))
# what the skin is stretched over: the flank, the fingers, the wingtip
BONES = (((0, 0), (0, 56), 0.0),) + FINGERS + (((112, 0), (112, 6), 0.0),)
# the membrane's rear edge: a point at each finger's end
RIM = tuple(c for _, c, _ in BONES)


def _smooth(a, b, x):
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


# ------------------------------------------------------------------ the wings
def _out(bone, f):
    """How far out from the shoulder a bone lies at the place f (0 root .. 1 end): its curve."""
    (u0, _), (u1, _), bow = bone
    f = min(1.0, max(0.0, f))
    return u0 + (u1 - u0) * f + bow * math.sin(math.pi * f)


def _bay(U, z):
    """Between which two bones this point of the skin lies: (the place between them 0..1, how far they are apart)."""
    xs = sorted(_out(b, (z - b[0][1]) / (b[1][1] - b[0][1])) for b in BONES)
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
    """The rear edge: cut in between two points by their distance along the edge (so the narrow, steep outer bays are cut
    as deep as the wide ones), falling away fast beside each point, which leaves it sharp."""
    U = min(112.0, max(0.0, U))
    for (u0, c0), (u1, c1) in zip(RIM, RIM[1:]):
        if U <= u1:
            f = (U - u0) / (u1 - u0)
            cut = 0.42 * math.hypot(u1 - u0, c1 - c0) * max(0.0, math.sin(math.pi * f)) ** 0.7
            return max(5.0, float(round(c0 + (c1 - c0) * f - cut)))
    return 6.0


def _skin(start, end, base, y, wedge=0.0, inward=0.0):
    """One joint's membrane in blocks of 4 x 4 px, each as low as the skin hangs there; the rear edge in steps of 2 px, so
    its points come out sharp. Arguments as in the old one."""
    B = L.Blocks()

    def piece(u, v, z0, z1, half, col):
        d = [_droop(base + a, z) for a in (u, v) for z in (z0, z1)]
        lo, hi = min(d), max(d)
        # each block reaches just past the top of its lower neighbour: no slit, and the fingers stay proud of it below
        B.add((u, y + lo - half, z0), (v, y + max(lo + half, hi - half + 0.2), z1), col)

    def leather(u, v, z0, z1):
        f, _ = _bay(base + (u + v) / 2, (z0 + z1) / 2)
        k = 0.65 + 0.55 * math.sin(math.pi * f)                  # darkest beside the bones
        piece(u, v, z0, z1, 0.5, tuple(c * k for c in MEMBRANE))

    def rear(m):
        if m >= start:
            return _chord(base + m)
        # the part under the neighbour never reaches past the joint's own edge: no second point beside the finger's
        return min(_chord(base + m), _chord(base + start)) - 0.8

    u = start - inward
    while u < end - 1e-6:
        v = min(u + 4.0, end)
        if u < start < v:
            v = start
        mid = (u + v) / 2
        z0 = 1.0 + max(0.0, start - mid) * wedge
        halves = [(p, q, rear((p + q) / 2)) for p, q in ((u, mid), (mid, v))]
        low = min(z1 for _, _, z1 in halves) - 1.6               # as far as the whole column reaches
        if z0 < low:
            cuts = [z0] + [4.0 * k for k in range(1, 15) if z0 + 1.0 <= 4.0 * k <= low - 1.0] + [low]
            for a, b in zip(cuts, cuts[1:]):
                leather(u, v, a, b)
        top = max(z0, low)
        for p, q, z1 in halves:
            hem = z1 - 1.6
            if z0 < hem:
                if hem - top > 0.01:
                    leather(p, q, top, hem)
                piece(p, q, hem, z1, 0.6, HEM)
        u = v
    return B


def _finger(B, base, line, y):
    """One of FINGERS, on the joint that lies base px from the shoulder. It follows its curve and the skin down: thick at
    the root, thin at the end, a knuckle where it leaves the joint and one halfway, a small claw past the rear edge."""
    (u0, za), (u1, zc), _ = line
    n = max(2, int(math.ceil(math.hypot(u1 - u0, zc - za) / 2.6)))

    def bone(f, d, wider, thicker, col):
        U, z = _out(line, f), za + (zc - za) * f
        side = abs(_out(line, f + 0.5 / n) - _out(line, f - 0.5 / n))      # how far this step moves sideways
        w = 5.5 - 3.9 * f + side * 0.7 + wider
        th = 2.9 - 1.9 * f + thicker
        u, m = U - base, y + _droop(U, z)
        B.add((u - w / 2, m - th, z - d), (u + w / 2, m + th + 0.7, z + d), col, flat=True)   # (0.7: proud of the sag beside it)

    for k in range(n):
        bone((k + 0.5) / n, 0.5 * (zc - za) / n + 0.3, 0.0, 0.12 * (k % 2), FINGER)
    for f in (4.2 / (zc - za), 0.5):                             # (4.2 px on: at the root itself the joint's knob hides it)
        bone(f, 1.8, 2.4, 1.0, KNUCKLE)
    u, m = u1 - base, y + _droop(u1, zc)
    B.add((u - 0.8, m - 0.9, zc - 0.6), (u + 0.8, m + 1.3, zc + 2.2), L.HORN)


def _arm():
    """The upper arm, thinner in three steps: thicker than it was up, down and to the rear, never ahead."""
    B = L.Blocks()
    L.clad(B, (-3, -7.6, -5), (18, 6.8, 8.6), axis=0, ring=9.7, tile=9, seed=60)   # (less below: the foreleg on the downstroke)
    L.clad(B, (16, -5.5, -4.8), (37, 5.2, 5.8), axis=0, ring=9.7, tile=8, seed=65)
    L.clad(B, (35, -3.9, -4.1), (54, 3.9, 3.6), axis=0, ring=10, tile=8, seed=61)
    return B


def _skins():
    """The three joints' membranes with their fingers: arm, forearm, hand."""
    arm = _skin(-4, 56, 0, 0.0)
    _finger(arm, 0, FINGERS[0], 0.0)
    _finger(arm, 0, FINGERS[1], 0.15)
    fore = _skin(0, 24, 56, 0.5, wedge=3.7, inward=14)
    _finger(fore, 56, FINGERS[2], 0.5)
    hand = _skin(0, 32, 80, 1.0, wedge=3.7, inward=8)
    _finger(hand, 80, FINGERS[4], 1.0)
    _finger(hand, 80, FINGERS[3], 1.15)                          # (a hair lower: their roots share one place)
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
