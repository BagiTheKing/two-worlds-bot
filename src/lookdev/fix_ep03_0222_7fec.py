"""The dragon's new look for the whole chapter: stepped, overlapping voxel plates (obsidian and charcoal, dark purple
in the gaps, real lighter-grey edge blocks), a wedge head with brow, jaw, teeth and two thick horns, bat wings with
elbow, wrist, claw, finger bones and a scalloped membrane, and jointed legs with separate claws.

    dress(D)                                    # once, right after build_dragon(): swaps the old boxes for the new blocks
    pose_wrist(D, flap, amp, glide, fold)       # every frame, after pose_dragon() and the fold

Every old joint keeps its name and its place; only D.wrist is new. Each joint carries ONE mesh (the wings two: bone and
skin) with ONE material slot, so the glitch's swap to the checker still covers everything.
Units: the game model's pixels (x, y down, z back), turned into ours as dragon.mc() does.
"""
import math

import bpy

from dragon import PX, mc

OBSIDIAN = (0.018, 0.015, 0.026)
CHARCOAL = (0.045, 0.042, 0.055)
PURPLE = (0.10, 0.035, 0.20)
EDGE = (0.125, 0.12, 0.15)
HORN = (0.26, 0.25, 0.28)
HORN_DARK = (0.19, 0.18, 0.21)
HORN_TIP = (0.215, 0.205, 0.235)
FINGER = (0.085, 0.08, 0.10)
MEMBRANE = (0.055, 0.03, 0.06)
HEM = (0.085, 0.04, 0.105)
TOOTH = (0.46, 0.43, 0.38)
BLACK = (0.004, 0.003, 0.006)
EYE_GLOW = (0.27, 0.015, 1.0)

FACES = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))


def _h(*k):
    """A fixed number 0..1 for these whole numbers (no random state)."""
    n = 17
    for v in k:
        n = (n * 1103515245 + int(v) * 12345 + 6789) & 0x7FFFFFFF
        n ^= n >> 13
    return (n % 10007) / 10007.0


# ------------------------------------------------------------------ blocks
class Blocks(list):
    """(low corner, high corner, colour, glow, tilt) in model pixels. tilt: None, or (y, z, cos, sin): the block is
    measured from that point and turned about the x axis there (the horns)."""

    def add(self, lo, hi, col, glow=None, flat=False, tilt=None):
        k = 1.0 if glow or flat else 0.88 + 0.24 * _h(len(self), 5)
        self.append((tuple(lo), tuple(hi), tuple(c * k for c in col), glow or (0.0, 0.0, 0.0), tilt))

    def both(self, lo, hi, col, glow=None, flat=False, tilt=None):
        """The block and its mirror image across x = 0."""
        self.add(lo, hi, col, glow, flat, tilt)
        self.add((-hi[0], lo[1], lo[2]), (-lo[0], hi[1], hi[2]), col, glow, flat, tilt)


def clad(B, lo, hi, axis=2, ring=9.0, tile=8.0, skip=(), inset=1.0, seed=0):
    """A limb of armour filling lo..hi: a purple core, and round it rings of plates, each stepping up toward its rear end
    (along +axis) and lapping unevenly over the next ring. The rings' lengths and the plates' heights vary; about a third
    of the plates, mostly along the top and the outer corners, carry a grey edge block. Nothing reaches outside lo..hi."""
    a, b_ = [i for i in range(3) if i != axis]
    c = axis
    t = min(1.8, 0.3 * min(hi[a] - lo[a], hi[b_] - lo[b_]))      # how deep the core lies under the plates
    f = t / 1.8
    cl, ch = [v + t for v in lo], [v - t for v in hi]
    cl[c], ch[c] = lo[c] + inset, hi[c] - inset
    B.add(cl, ch, PURPLE)
    n = max(1, int(round((hi[c] - lo[c]) / ring)))
    d0 = (hi[c] - lo[c]) / n
    ends = [lo[c]] + [lo[c] + d0 * (k + 0.44 * (_h(k, n, seed, 3) - 0.5)) for k in range(1, n)] + [hi[c]]
    for k in range(n):
        c0, c1 = ends[k], ends[k + 1]
        dc = c1 - c0
        for s, (span, face, sg) in enumerate(((a, b_, -1), (a, b_, 1), (b_, a, -1), (b_, a, 1))):
            if (face, sg) in skip:
                continue
            s0, s1 = lo[span], hi[span]
            if span == b_:
                s0, s1 = s0 + 0.7 * f, s1 - 0.7 * f
            m = max(1, int(round((s1 - s0) / tile)))
            w = (s1 - s0) / m
            cuts = [s0 + w * j for j in range(m + 1)]
            if (k + seed) % 2 and (m > 1 or w > 6.0):            # like bricks: every other ring half a plate further
                cuts = [s0] + [s0 + w * (j + 0.5) for j in range(m)] + [s1]
            last = len(cuts) - 2
            for j in range(last + 1):
                wide = _h(seed, k, s, j, 53) < 0.3                               # a wider gap: more of the purple core shows
                gap = 0.85 if wide else 0.38
                p = cuts[j] + (gap if j else 0.25) * f
                q = cuts[j + 1] - (gap if j < last else 0.25) * f
                r = _h(len(B), k, s, j, seed)
                jit = (0.25 * _h(j, k, s + 7, seed) + (0.3 if _h(seed, s, j, k, 11) < 0.4 else 0.0)) * f     # some lie lower
                col = OBSIDIAN if r < 0.45 else CHARCOAL                          # plates are dark; purple is only the core
                lap = _h(j, s, k, seed, 23)
                rear = c1 - 0.9 + (2.0 if k < n - 1 else 0.7) * lap               # how far it laps over the next ring
                if wide:
                    rear = c1 - 1.5
                step = 0.42 + 0.22 * _h(k, j, s, seed, 31)
                rows = [(c0 + 0.15, c0 + (step + 0.08) * dc, 0.95 * f + jit, col),
                        (min(c0 + step * dc, rear - 1.8), rear, 0.45 * f + jit, col)]
                rim = (face == 1 and sg < 0) or j in (0, last)                    # the top, or an outer corner
                if _h(s, seed, k, j, 41) < (0.42 if rim else 0.10):
                    rows.append((rear - 1.0, rear + 0.05, 0.3 * jit, EDGE))
                for z0, z1, depth, cc in rows:
                    l, h = [0.0] * 3, [0.0] * 3
                    l[span], h[span], l[c], h[c] = p, q, z0, z1
                    if sg < 0:
                        l[face], h[face] = lo[face] + depth, lo[face] + t + 0.4
                    else:
                        l[face], h[face] = hi[face] - t - 0.4, hi[face] - depth
                    B.add(l, h, cc)


def cap(B, lo, hi, axis, sg, tile=5.0):
    """Plates over one end of a clad limb (axis, sg: which end)."""
    a, b_ = [i for i in range(3) if i != axis]
    na = max(1, int(round((hi[a] - lo[a]) / tile)))
    nb = max(1, int(round((hi[b_] - lo[b_]) / tile)))
    wa, wb = (hi[a] - lo[a] - 1.6) / na, (hi[b_] - lo[b_] - 1.6) / nb
    for i in range(na):
        for j in range(nb):
            l, h = [0.0] * 3, [0.0] * 3
            l[a], h[a] = lo[a] + 0.8 + i * wa + 0.35, lo[a] + 0.8 + (i + 1) * wa - 0.35
            l[b_], h[b_] = lo[b_] + 0.8 + j * wb + 0.35, lo[b_] + 0.8 + (j + 1) * wb - 0.35
            d = 0.1 + 0.55 * _h(i, j, len(B))
            if sg < 0:
                l[axis], h[axis] = lo[axis] + d, lo[axis] + 2.0
            else:
                l[axis], h[axis] = hi[axis] - 2.0, hi[axis] - d
            B.add(l, h, CHARCOAL if _h(i, j, len(B), 9) > 0.45 else OBSIDIAN)


def spike(B, x, y, z, h, w=3.0, d=6.0):
    """An upright stepped spike: its foot at y, h high, leaning a little back; the tip is grey."""
    for k, (f0, f1, s, col) in enumerate(((-0.12, 0.42, 1.0, CHARCOAL), (0.36, 0.74, 0.66, OBSIDIAN), (0.68, 1.0, 0.36, HORN))):
        zc = z + 0.12 * d * k
        B.add((x - w * s / 2, y - h * f1, zc - d * s / 2), (x + w * s / 2, y - h * f0, zc + d * s / 2), col)


# ------------------------------------------------------------------ the material
def _material(old):
    if old is not None and old.get("voxel_look"):
        return old
    m = bpy.data.materials.new("dragon_skin_voxel")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    col = nt.nodes.new("ShaderNodeAttribute")
    col.attribute_name = "vox_col"
    glow = nt.nodes.new("ShaderNodeAttribute")
    glow.attribute_name = "vox_glow"
    # one shade per model pixel, as the game's textures have, so the plates hold up in the close shots
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mul = nt.nodes.new("ShaderNodeVectorMath")
    mul.operation = "MULTIPLY_ADD"
    mul.inputs[1].default_value = (16.0, 16.0, 16.0)
    mul.inputs[2].default_value = (0.0371, 0.0417, 0.0393)
    flo = nt.nodes.new("ShaderNodeVectorMath")
    flo.operation = "FLOOR"
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "3D"
    amp = nt.nodes.new("ShaderNodeMath")
    amp.operation = "MULTIPLY_ADD"
    amp.inputs[1].default_value = 0.26
    amp.inputs[2].default_value = 0.87
    sca = nt.nodes.new("ShaderNodeVectorMath")
    sca.operation = "SCALE"
    nt.links.new(tc.outputs["Object"], mul.inputs[0])
    nt.links.new(mul.outputs["Vector"], flo.inputs[0])
    nt.links.new(flo.outputs["Vector"], wn.inputs["Vector"])
    nt.links.new(wn.outputs["Value"], amp.inputs[0])
    nt.links.new(col.outputs["Color"], sca.inputs[0])
    nt.links.new(amp.outputs["Value"], sca.inputs["Scale"])
    nt.links.new(sca.outputs["Vector"], bs.inputs["Base Color"])
    nt.links.new(glow.outputs["Color"], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 1.55
    bs.inputs["Roughness"].default_value = 0.7
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = 0.25
    m["upgraded"] = True                                         # dragon.upgrade_skin() leaves it alone
    m["voxel_look"] = True
    return m


# ------------------------------------------------------------------ the parts
def _body():
    B = Blocks()
    clad(B, (-12, 0, -16), (12, 24, 12), ring=9.3, tile=8, seed=1)                # shoulders
    cap(B, (-12, 0, -16), (12, 24, 12), 2, -1, tile=7)
    clad(B, (-10.5, 0.4, 10), (10.5, 22, 32), ring=11, tile=7.5, seed=2)           # waist
    clad(B, (-12, 0.2, 29), (12, 24, 48), ring=9.5, tile=8, seed=3)                # hips
    cap(B, (-12, 0.2, 29), (12, 24, 48), 2, 1, tile=7)
    clad(B, (-9.5, -1.4, 43), (9.5, 14.5, 54), ring=11, tile=6.5, seed=4)          # over the tail's root
    clad(B, (-14, 7, -14.5), (14, 27, 10), ring=8.2, tile=8, seed=5)               # the deep chest
    cap(B, (-14, 7, -14.5), (14, 27, 10), 2, -1, tile=7)
    cap(B, (-14, 7, -14.5), (14, 27, 10), 2, 1, tile=7)
    clad(B, (-11, 10, -22), (11, 25.5, -12.5), ring=9.5, tile=7, seed=6)           # the collar under the neck
    cap(B, (-11, 10, -22), (11, 25.5, -12.5), 2, -1, tile=7)
    for lo, hi, col in (((9.5, -1.6, -12), (14.6, 3.2, -5), CHARCOAL), ((9.8, -2.4, -6), (15.4, 4.4, 1.5), OBSIDIAN),
                        ((10.2, -3.0, 0.6), (15.0, 3.8, 1.8), EDGE), ((9.6, -1.2, 1), (14.2, 5.0, 6), CHARCOAL)):
        B.both(lo, hi, col)                                                       # shoulder plates over the wing's root
    for z, h in ((3, 6), (12, 8), (21, 7.5), (30, 7), (38, 6), (46, 5)):
        spike(B, 0, 0.8 if z < 43 else -0.6, z, h, w=3.4, d=6.5)
    return B


def _neck(i):
    B = Blocks()
    hw = 8.0 - 0.5 * i
    # one solid core from top to bottom, reaching 2 px into the segments before and behind it: no gap when the neck bends
    B.add((-3.3, -3.4, -7), (3.3, 6.2 - 0.25 * i, 7), PURPLE)
    B.add((-(hw - 1.7), -0.6, -6.6), (hw - 1.7, 5.9 - 0.25 * i, 6.6), PURPLE)
    clad(B, (-5, -5, -5), (5, 0.5, 5), ring=10, tile=5.5, inset=-0.6, skip=((1, 1),), seed=i)   # above: as narrow as it was
    clad(B, (-hw, -2, -5), (hw, 8 - 0.25 * i, 5), ring=5.2 if i % 2 else 10, tile=5.6, inset=-0.6, skip=((1, -1),), seed=i + 20)
    z = -0.8 + 1.4 * (i % 3)                                                             # the ledge between the two
    B.both((4.5, -1.8, -4.7), (hw - 0.4, -0.5, z), OBSIDIAN)
    B.both((4.5, -2.0, z - 0.4), (hw - 0.3, -0.5, 4.5), CHARCOAL)
    # the spike: a fin in three steps, wholly inside the old one's 2 x 4 x 6 px (the Noob sits and crawls here)
    B.add((-1.0, -6.6, -3), (1.0, -4.4, 3), CHARCOAL)
    B.add((-0.88, -8, -1.1), (0.88, -6.2, 2.9), OBSIDIAN)
    B.add((-0.7, -9, 0.8), (0.7, -7.6, 2.8), HORN_DARK)
    return B


def _tail(i):
    B = Blocks()
    hw = 7.0 - 5.0 * i / 11.0
    top = min(5.0, hw)
    clad(B, (-hw, -top, -5), (hw, hw, 5), ring=5.2 if i % 3 == 1 else 10, tile=5.5, inset=-1.2 if i < 11 else 0.4, seed=i + 40)
    sh = 4.0 - 1.6 * i / 11.0
    spike(B, 0, -top + 0.6, 0, sh + 0.6, w=max(1.4, 2.6 - 0.1 * i), d=5.0)
    if i in (3, 6, 9):                                                                   # small side thorns
        B.both((hw - 0.6, -1, 0), (hw + 1.2, 1, 3.4), CHARCOAL)
        B.both((hw + 0.2, -0.6, 2.2), (hw + 2.0, 0.6, 5.0), HORN_DARK)
    if i == 11:                                                                          # the spiky tip
        for z, y, w, col in ((2.6, 0.3, 3.6, HORN_DARK), (5.6, 0.7, 2.6, HORN_DARK), (8.2, 1.2, 1.5, HORN)):
            B.add((-w / 2, y - w / 2, z), (w / 2, y + w / 2, z + 3.6), col, flat=True)
        for u, y, z, w, col in ((0.7, -0.5, -0.4, 3.2, HORN_DARK), (2.7, -1.7, 1.5, 2.5, HORN_DARK),
                                (4.5, -2.9, 3.5, 1.8, HORN), (5.9, -3.9, 5.5, 1.2, HORN)):      # out and up: read from the side too
            B.both((u, y - w / 2, z), (u + 2.7, y + w / 2, z + 3.2), col, flat=True)
    return B


def _head():
    B = Blocks()
    # the head is built by hand of a few big plates, so its parts read: skull, brow, eye, three snout steps, jaw
    B.add((-6.2, -6.6, -10), (6.2, 5, 5.2), PURPLE)                              # the skull's core, seen in the gaps
    B.both((0.25, -7.0, -11), (6.2, -4.4, -6.0), OBSIDIAN)                       # forehead
    B.both((0.25, -8.0, -5.5), (7.2, -5.0, 0.4), CHARCOAL)                       # crown
    B.both((0.25, -7.4, 1.0), (7.0, -4.6, 6.0), OBSIDIAN)                        # the back of the head
    B.both((5.9, -4.5, -4.0), (7.6, 1.6, 0.4), CHARCOAL)                         # temples
    B.both((5.8, -4.1, 1.0), (7.2, 2.4, 5.8), OBSIDIAN)
    B.both((0.25, -4.1, 4.6), (5.4, 0.6, 6.0), CHARCOAL)
    B.both((0.25, 1.1, 4.4), (5.4, 5.4, 5.8), OBSIDIAN)
    B.both((5.5, 2.0, -7.0), (8.0, 7.7, 2.4), CHARCOAL)                          # cheeks, the jaw's hinge between them
    B.both((5.5, 2.9, 2.0), (7.6, 6.9, 4.6), OBSIDIAN)
    # the eye: a slit in two slanted steps, back in a plain dark hollow between the brow and the cheekbone
    B.add((-6.4, -5.2, -12.6), (6.4, 0.2, -3.6), BLACK)
    B.both((5.8, -3.3, -11.9), (6.95, -0.9, -8.2), BLACK, EYE_GLOW)
    B.both((5.8, -4.3, -8.5), (6.95, -1.9, -5.0), BLACK, EYE_GLOW)
    B.both((5.35, -3.2, -12.95), (6.9, -1.0, -11.7), BLACK, EYE_GLOW)            # round the corner, seen from the front
    B.both((4.8, -0.4, -13.0), (7.5, 2.4, -3.8), OBSIDIAN)                       # cheekbone
    # the brow: one heavy ledge in two steps, a single grey edge along it
    B.both((3.6, -6.1, -14.2), (8.5, -3.7, -8.4), CHARCOAL, flat=True)
    B.both((3.8, -7.5, -9.0), (8.8, -4.7, -2.8), CHARCOAL, flat=True)
    B.both((7.9, -4.5, -14.5), (8.8, -3.6, -8.6), EDGE, flat=True)
    B.both((8.2, -5.5, -8.9), (9.1, -4.6, -3.0), EDGE, flat=True)
    # the snout: three clear steps, each one plate above and one below, a grey edge on each step's front rim
    B.add((-4.5, -4.2, -16.4), (4.5, 3.0, -9), PURPLE)
    for w, y0, ym, z0, z1, ca, cb in ((5.2, -5.0, -0.9, -17.0, -10.0, CHARCOAL, OBSIDIAN),
                                      (4.5, -3.2, 0.3, -21.0, -16.0, OBSIDIAN, CHARCOAL),
                                      (3.9, -1.4, 1.2, -23.9, -20.0, CHARCOAL, OBSIDIAN)):
        B.add((-w, y0, z0), (w, ym, z1), ca, flat=True)
        B.add((-w + 0.25, ym - 0.3, z0 + 0.25), (w - 0.25, 3.35, z1), cb, flat=True)
        B.add((-w - 0.12, y0 - 0.25, z0 - 0.1), (w + 0.12, y0 + 0.65, z0 + 0.9), EDGE, flat=True)
    B.add((-1.3, -6.0, -15.6), (1.3, -4.6, -10.6), OBSIDIAN)                     # one ridge block
    B.both((3.0, -0.4, -23.1), (4.05, 0.7, -21.7), BLACK)                        # nostrils
    # the dark line of the mouth, and the small upper teeth against it, outside the narrower jaw
    B.add((-4.7, 3.1, -16.5), (4.7, 4.25, -5), BLACK)
    B.add((-4.0, 3.1, -20.6), (4.0, 4.2, -16), BLACK)
    B.add((-3.4, 3.1, -23.5), (3.4, 4.15, -20), BLACK)
    for u, z in ((2.95, -23.4), (2.95, -21.6), (3.5, -19.4), (3.5, -17.5), (4.15, -15.2), (4.15, -12.8)):
        B.both((u, 3.2, z), (u + 0.85, 5.5, z + 1.15), TOOTH, flat=True)
    # the horns: steep and short, 4 px thick to 2. Four blocks laid along the horn's own slant, each sleeved deep into the
    # one below, so a step is only the change in thickness (a third of a pixel at front and back) and no saw edge is left.
    # (foot at y -7.4, z -9.6; the tip's highest corner at y -14.5, its rearmost at z -3.9, as before)
    slant = (-7.4, -9.6, 0.80, -0.60)
    for s0, s1, x, w, col in ((-2.5, 3.2, 4.2, 4.0, HORN_DARK), (0.6, 5.0, 4.52, 3.34, HORN_DARK),
                              (2.4, 6.7, 4.84, 2.67, HORN_DARK), (4.2, 8.14, 5.2, 2.0, HORN_TIP)):
        B.both((x - w / 2, -s1, -w / 2), (x + w / 2, -s0, w / 2), col, flat=True, tilt=slant)
    # small spikes behind them
    B.both((2.9, -9.3, -1.4), (5.1, -7.4, 1.8), CHARCOAL)
    B.both((3.4, -10, 0.2), (4.6, -8.9, 2.0), HORN_DARK)
    B.add((-1.1, -9.4, -3.6), (1.1, -7.4, 0.2), OBSIDIAN)
    return B


def _jaw():
    B = Blocks()
    # one plate per step under the snout's three, each narrower than the snout, so the teeth above hang clear of it
    for w, y0, y1, z0, z1, col in ((5.0, 0.4, 4.0, -2.6, 3.4, CHARCOAL), (3.95, 0.55, 3.9, -9.2, -2.0, OBSIDIAN),
                                   (3.3, 0.65, 3.6, -12.9, -8.6, CHARCOAL), (2.75, 0.75, 3.2, -15.7, -12.2, OBSIDIAN)):
        B.add((-w, y0, z0), (w, y1, z1), col, flat=True)
    B.add((-2.2, 0.3, -14.8), (2.2, 1.0, 1), PURPLE)                             # the mouth's floor
    B.add((-2.3, 3.3, -11.8), (2.3, 4.5, -3.4), CHARCOAL)                        # the keel and a chin spike
    B.add((-1.2, 2.9, -14.8), (1.2, 4.7, -12.0), HORN_DARK)
    for u, z in ((1.75, -15.4), (1.75, -13.6), (2.35, -11.4), (2.95, -8.4), (2.95, -6.0)):
        B.both((u, -1.6, z), (u + 0.85, 1.0, z + 1.1), TOOTH, flat=True)
    return B


# the wing, measured outward from the shoulder: where the fingers end at the membrane's rear edge (out, back)
# (56 px of arm, 24 of forearm, 32 of hand: 112, and 12 from the body's middle to the shoulder make the old 124)
RIM = ((0, 56), (30, 55), (56, 54), (80, 46), (98, 31), (112, 6))


def _chord(u):
    u = min(112.0, max(0.0, u))
    for (u0, c0), (u1, c1) in zip(RIM, RIM[1:]):
        if u <= u1:
            f = (u - u0) / (u1 - u0)
            return 2.0 * round((c0 + (c1 - c0) * f - 0.28 * (u1 - u0) * math.sin(math.pi * f)) / 2.0)
    return 6.0


def _skin(start, end, base, y, wedge=0.0, inward=0.0):
    """One joint's membrane in columns of 4 px: start..end from the joint outward, base: the joint's distance from the
    shoulder. inward: how far it reaches back under its neighbour (a wedge, wedge px back per px in)."""
    B = Blocks()
    u = start - inward
    while u < end - 1e-6:
        v = min(u + 4.0, end)
        if u < start < v:
            v = start
        mid = (u + v) / 2
        z0 = 1.0 + (max(0.0, start - mid) * wedge)
        z1 = _chord(base + mid) - (0.8 if mid < start else 0.0)
        hem = z1 - 1.6
        if z0 < hem:
            n = max(1, int(math.ceil((hem - z0) / 8.0)))
            for k in range(n):
                B.add((u, y - 0.5, z0 + (hem - z0) * k / n), (v, y + 0.5, z0 + (hem - z0) * (k + 1) / n), MEMBRANE)
            B.add((u, y - 0.6, hem), (v, y + 0.6, z1), HEM)
        u = v
    return B


def _finger(B, a, c, w0, w1, y):
    """A finger bone in overlapping steps from a to c (out, back), a small claw where the membrane ends."""
    n = max(2, int(math.ceil((c[1] - a[1]) / 2.6)))
    slope = abs(c[0] - a[0]) / n
    for k in range(n):
        f = (k + 0.5) / n
        u, z, w = a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f, w0 + (w1 - w0) * f + slope * 0.7
        d = 0.5 * (c[1] - a[1]) / n + 0.3
        th = 1.7 - 0.6 * f + 0.12 * (k % 2)
        B.add((u - w / 2, y - th, z - d), (u + w / 2, y + th, z + d), FINGER, flat=True)
    B.add((c[0] - w1 / 2, y - 0.9, c[1] - 0.6), (c[0] + w1 / 2, y + 0.9, c[1] + 2.2), HORN)


def _wing_parts():
    """[(which joint, bone blocks, skin blocks)], outward along +x."""
    arm = Blocks()
    clad(arm, (-3, -5, -5), (26, 5, 5), axis=0, ring=9.7, tile=9, seed=60)
    clad(arm, (24, -4.1, -4.1), (54, 4.1, 4.1), axis=0, ring=10, tile=8, seed=61)
    s_arm = _skin(-4, 56, 0, 0.0)
    _finger(s_arm, (53, 4), (30, 55), 3.2, 1.6, 0.0)
    _finger(s_arm, (54.5, 4), (54.5, 54), 3.0, 1.6, 0.0)
    fore = Blocks()
    # the elbow: a plain knob half as thick again as the bones beside it
    fore.add((-4.8, -6.4, -6.4), (4.8, 6.4, 6.4), CHARCOAL, flat=True)
    fore.add((-6.3, -5.0, -5.0), (6.3, 5.0, 5.0), OBSIDIAN, flat=True)
    fore.add((-2.6, -2.8, -7.6), (2.6, 2.8, -6.0), EDGE, flat=True)
    fore.add((-2.0, -2.4, 5.6), (2.0, 2.4, 9.0), HORN_DARK, flat=True)
    clad(fore, (5, -3.3, -3.3), (23, 3.3, 3.3), axis=0, ring=9, tile=7, seed=62)
    s_fore = _skin(0, 24, 56, 0.5, wedge=3.7, inward=14)
    _finger(s_fore, (22.8, 3), (22.8, 46), 2.8, 1.5, 0.5)
    hand = Blocks()
    # the wrist: a plain knob too, and its claw, lying forward and outward along the leading edge, the tip hooked down.
    # It ends 9.2 px ahead: at the lock the near wing points at the camera, and a longer claw came into the edge of the
    # glitch shot alone, its wrist outside the frame.
    hand.add((-3.8, -5.0, -5.0), (3.8, 5.0, 5.0), CHARCOAL, flat=True)
    hand.add((-5.0, -3.9, -3.9), (5.0, 3.9, 3.9), OBSIDIAN, flat=True)
    for x0, x1, y0, y1, z0, z1, col in ((-1.2, 2.3, -2.6, 0.9, -7.2, -3.6, HORN_DARK), (0.8, 3.2, -3.2, -0.6, -8.5, -5.6, HORN_DARK),
                                        (2.2, 3.5, -2.9, 0.3, -9.2, -7.8, HORN)):
        hand.add((x0, y0, z0), (x1, y1, z1), col, flat=True)
    clad(hand, (3, -2.5, -2.5), (21, 2.5, 2.5), axis=0, ring=9, tile=5.5, seed=63)
    clad(hand, (19.6, -1.9, -2), (32, 1.9, 1.4), axis=0, ring=6.2, tile=4, inset=0.4, seed=64)   # the old leading edge, the old span
    cap(hand, (19.6, -1.9, -2), (32, 1.9, 1.4), 0, 1, tile=4)
    s_hand = _skin(0, 32, 80, 1.0, wedge=3.7, inward=8)
    _finger(s_hand, (2, 3), (18, 31), 2.6, 1.4, 1.0)
    return arm, s_arm, fore, s_fore, hand, s_hand


def _fleg():
    f, ft, ff = Blocks(), Blocks(), Blocks()
    clad(f, (-4, -4, -4), (4, 12, 4), axis=1, ring=8, tile=7, seed=70)
    cap(f, (-4, -4, -4), (4, 12, 4), 1, -1, tile=4)
    clad(f, (-3.3, 11, -3.4), (3.3, 20, 3.2), axis=1, ring=9, tile=6, seed=71)
    clad(ft, (-3.8, -2.8, -3.9), (3.8, 3.4, 3.7), axis=1, ring=7, tile=7, seed=72)            # the knee
    ft.add((-1.3, -1.4, -4.9), (1.3, 1.6, -3.2), EDGE)
    clad(ft, (-3, 2, -3), (3, 22.6, 3), axis=1, ring=7.5, tile=6, seed=73)
    clad(ff, (-4, 0, -7.5), (4, 4, 4), ring=5.8, tile=4, seed=74)
    cap(ff, (-4, 0, -7.5), (4, 4, 4), 2, 1, tile=4)
    for x in (-2.7, 0.0, 2.7):
        ff.add((x - 1.1, 0.6, -9.4), (x + 1.1, 3.7, -6.5), CHARCOAL)
        ff.add((x - 0.8, 0.9, -11.0), (x + 0.8, 2.8, -9.0), HORN_DARK)
        ff.add((x - 0.55, 1.9, -12.0), (x + 0.55, 3.95, -10.4), HORN)
    return f, ft, ff


def _rleg():
    r, rt, rf = Blocks(), Blocks(), Blocks()
    clad(r, (-8, -4, -8), (8, 13, 8), axis=1, ring=8.5, tile=8, seed=80)
    cap(r, (-8, -4, -8), (8, 13, 8), 1, -1, tile=7)
    cap(r, (-8, -4, -8), (8, 13, 8), 1, 1, tile=7)
    clad(r, (-6.4, 11, -6.6), (6.4, 28, 6.2), axis=1, ring=8.5, tile=6.4, seed=81)
    clad(r, (-7.2, 21.5, -7.8), (7.2, 28, 2), axis=1, ring=6.5, tile=7, seed=82)              # the knee
    cap(r, (-6.4, 11, -6.6), (6.4, 28, 6.2), 1, 1, tile=6)
    r.add((-1.8, 22.8, -9.0), (1.8, 26.4, -7.2), EDGE)
    clad(rt, (-6, -2, 0), (6, 15, 12), axis=1, ring=8.5, tile=6.5, seed=83)
    cap(rt, (-6, -2, 0), (6, 15, 12), 1, -1, tile=6)
    clad(rt, (-4.7, 13.5, 1), (4.7, 30, 10.4), axis=1, ring=8.2, tile=6.5, seed=84)
    clad(rf, (-9, 0, -13), (9, 6, 4), ring=8.5, tile=6, seed=85)
    cap(rf, (-9, 0, -13), (9, 6, 4), 2, -1)
    cap(rf, (-9, 0, -13), (9, 6, 4), 2, 1)
    for x in (-6.2, 0.0, 6.2):
        rf.add((x - 2.2, 1.0, -16.4), (x + 2.2, 5.6, -12.0), CHARCOAL)
        rf.add((x - 1.6, 1.4, -18.6), (x + 1.6, 4.2, -15.8), HORN_DARK)
        rf.add((x - 1.1, 2.8, -20.0), (x + 1.1, 5.9, -17.8), HORN)
    return r, rt, rf


# ------------------------------------------------------------------ putting it on
def _mesh(name, B, flip):
    verts, faces, cols, glows = [], [], [], []
    for (x0, y0, z0), (x1, y1, z1), col, glow, tilt in B:
        if flip:                                                 # the other side: its ranges mirrored, never a negative scale
            x0, x1 = -x1, -x0
        i = len(verts)
        for x, y, z in ((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1),
                        (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)):
            if tilt is not None:
                oy, oz, c, s = tilt
                y, z = oy + y * c - z * s, oz + y * s + z * c
            verts.append((x * PX, z * PX, -y * PX))
        for f in FACES:
            faces.append(tuple(i + k for k in f))
            cols += (*col, 1.0)
            glows += (*glow, 1.0)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.color_attributes.new("vox_col", "FLOAT_COLOR", "FACE").data.foreach_set("color", cols)
    me.color_attributes.new("vox_glow", "FLOAT_COLOR", "FACE").data.foreach_set("color", glows)
    me.update()
    return me


def dress(D):
    """Swap the old boxes of a dragon from build_dragon() for the new look. Returns the new meshes."""
    cols = list(D.root.users_collection)
    old_mat = D.mat
    for ob in [o for o in D.root.children_recursive if o.type == "MESH"]:
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    D.mat = _material(old_mat)
    if old_mat is not None and old_mat != D.mat and old_mat.users == 0:
        bpy.data.materials.remove(old_mat)
        D.mat.name = "dragon_skin"
    out = []

    def link(ob, parent):
        for c in cols:
            c.objects.link(ob)
        ob.parent = parent
        return ob

    def put(key, parent, B, flip=False):
        me = _mesh(f"{D.name}_{key}", B, flip)
        me.materials.append(D.mat)
        ob = link(bpy.data.objects.new(f"{D.name}_{key}", me), parent)
        ob["dragon"] = True
        out.append(ob)
        return ob

    put("body_plates", D.parts["body"], _body())
    for i, p in enumerate(D.neck):
        put(f"neck_plates_{i}", p, _neck(i))
    put("head_plates", D.head, _head())
    put("jaw_plates", D.jaw, _jaw())
    for i, p in enumerate(D.tail):
        put(f"tail_plates_{i}", p, _tail(i))
    D.wrist, D.skins = {}, {}
    arm, s_arm, fore, s_fore, hand, s_hand = _wing_parts()
    # the wrist sits 24 px out on the 56 px tip: 32 px of hand are left, so the span stays 124
    legs = _fleg() + _rleg()
    for side, sx in (("l", 1), ("r", -1)):
        flip = sx > 0                                            # the parts named 'l' lie at -x
        wr = link(bpy.data.objects.new(f"{D.name}_wrist_{side}", None), D.tip[side])
        wr.location = mc((-24 * sx, 0, 0))
        wr.rotation_mode = "XYZ"
        D.parts[f"wrist_{side}"] = wr
        D.wrist[side] = wr
        put(f"arm_{side}", D.wing[side], arm, flip)
        put(f"forearm_{side}", D.tip[side], fore, flip)
        put(f"hand_{side}", wr, hand, flip)
        D.skins[side] = [put(f"arm_skin_{side}", D.wing[side], s_arm, flip),
                         put(f"forearm_skin_{side}", D.tip[side], s_fore, flip),
                         put(f"hand_skin_{side}", wr, s_hand, flip)]
        for k, (p, B) in enumerate(zip(D.legs[side], legs)):
            put(f"leg_plates_{side}_{k}", p, B, flip)
    return out


def pose_wrist(D, flap, amp, glide, fold):
    """The hands of the wings: they trail and fold on the upstroke, spread on the downstroke, lie flat in a glide and
    back along the flank when the wing is folded (its skin then gathered against the arm). Only from the values given."""
    ph = 2 * math.pi * flap
    beat = (1 - glide) * amp
    up = max(0.0, -math.cos(ph))
    for side, sx in (("l", 1), ("r", -1)):
        roll = -14 * math.sin(ph - 1.8) * beat * sx
        sweep = (-22 * up * beat + 70 * fold) * sx
        D.wrist[side].rotation_euler = (0.0, math.radians(roll), math.radians(sweep))
        for ob in D.skins[side]:
            ob.scale = (1.0, 1.0 - 0.75 * fold, 1.0)
