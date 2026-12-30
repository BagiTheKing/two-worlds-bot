"""Episode 2, the dragon's look, second pass (the person at 50.38-52.17 s: "bad dragon design find a better reference").

This film's block dragon, lean and well jointed: a boxy skull with a long square snout, raised nostrils and a separate,
shallow jaw on a hinge plate, two grey horns, one row of mid-grey plates from neck to tail (pointed at the tail's end),
solid block legs with broad paws, wings with a thick grey arm, light fingers and a whole, almost black skin. It takes the place of the
look in fix_ep02_0504_5b41.py, of which only the check (report) is still used.

    LOOK.redress(E.D)          # once, right after build_dragon(): the old boxes go, the new blocks hang on the pivots

Only shapes and surfaces. Every pivot (root, body, neck, head, jaw, tail, wing, tip, legs) keeps its name, parent and
place, so the flight, the poses, the bite point, the feet on the bar and the cameras are untouched. Nothing here
depends on the time. Measures are the game model's pixels (y down, -z forward; 1 px = 0.1 m in the film). A side's
parts are written for the left one ('l', which lies at -x) and mirrored by sx = -1 for the right.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import fix_ep02_0504_5b41 as _first
from dragon import PX, mc

R = None                                         # the chapter's module (set by it), for report()
# the material slots of every solid part (EDGE: bevels and the jaw's hinge plate; PLATE: the back's plates and the horns)
HIDE, BELLY, EDGE, BONE, FINGER, PLATE = range(6)
EPS = 0.1                                        # no block's end is thinner than this (px)

# the trunk in the body's space: z, width, top y, bottom y (deep shoulders, a full waist and belly)
TRUNK = [(-18, 12, 2, 15), (-12, 20, 0, 22), (0, 22, -1, 26), (12, 22, 0, 26), (24, 20, 0, 24), (34, 20, 0, 22),
         (42, 16, 1, 17), (50, 10, 1, 11)]
# how far the flanks' top edge lies below the back's ridge (z, px): more behind the wings, so the plates show from below
FLANK = [(-18, 1.8), (-12, 2.5), (0, 2.5), (12, 3.0), (24, 4.2), (34, 4.2), (42, 3.2), (50, 2.0)]
RIDGE = 0.42                                     # the ridge's width, of the trunk's
# the snout in the head's space, and the jaw in its own: z, centre y, width, height. The mouth is shallow, so what it
# holds shows above and below it; the lips lie where they always did
SNOUT = [(-9.0, 0.6, 12.0, 7.0), (-17.0, 1.3, 10.6, 5.4), (-24.0, 1.3, 9.6, 5.2)]
JAW = [(4.0, 2.0, 10.4, 4.0), (-6.0, 1.6, 9.6, 3.1), (-5.5, 1.5, 9.2, 2.8), (-16.0, 1.2, 8.2, 2.3)]
HAND_CUT, ARM_CUT = 0.22, (-52.0, 10.0)


def _mix(a, b, u):
    return a + (b - a) * u


def _along(rows, z, i):
    """Column i of rows (sorted by their first column, either way) at z."""
    rows = sorted(rows)
    z = max(rows[0][0], min(rows[-1][0], z))
    for a, b in zip(rows, rows[1:]):
        if z <= b[0]:
            return _mix(a[i], b[i], (z - a[0]) / (b[0] - a[0]))
    return rows[-1][i]


def _trunk(z):
    """(half width, top y, bottom y) of the trunk at body z."""
    return _along(TRUNK, z, 1) / 2, _along(TRUNK, z, 2), _along(TRUNK, z, 3)


# ------------------------------------------------------------------ the surfaces
def _lin(rgb):
    return tuple(((v / 255 + 0.055) / 1.055) ** 2.4 for v in rgb) + (1.0,)


def _hide():
    """Near-black charcoal in blocky patches, 2 px ones with 1 px ones in them (fixed to each part: they never swim)."""
    m = bpy.data.materials.get("dragon_hide")
    if m:
        return m
    m = bpy.data.materials.new("dragon_hide")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    co = nt.nodes.new("ShaderNodeTexCoord")
    off = nt.nodes.new("ShaderNodeVectorMath")
    off.operation = "ADD"
    off.inputs[1].default_value = (0.37 * PX,) * 3           # no face lies on a cell's border
    nt.links.new(co.outputs["Object"], off.inputs[0])

    def cells(px):
        sn = nt.nodes.new("ShaderNodeVectorMath")
        sn.operation = "SNAP"
        sn.inputs[1].default_value = (px * PX,) * 3
        wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
        wn.noise_dimensions = "3D"
        nt.links.new(off.outputs[0], sn.inputs[0])
        nt.links.new(sn.outputs[0], wn.inputs["Vector"])
        return wn.outputs["Value"]

    big = nt.nodes.new("ShaderNodeMath")
    big.operation = "MULTIPLY"
    big.inputs[1].default_value = 0.65
    nt.links.new(cells(2), big.inputs[0])
    both = nt.nodes.new("ShaderNodeMath")
    both.operation = "MULTIPLY_ADD"
    both.inputs[1].default_value = 0.35
    nt.links.new(cells(1), both.inputs[0])
    nt.links.new(big.outputs[0], both.inputs[2])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = _lin((10, 11, 17))                # bluer than it should look: the sun is warm
    mx.inputs[7].default_value = _lin((32, 33, 48))
    nt.links.new(both.outputs[0], mx.inputs[0])
    nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.7
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = 0.12
    return m


def _flat(name, rgb, emission=0.0):
    from world import flat
    return bpy.data.materials.get(name) or flat(name, rgb, rough=0.65, emission=emission, spec=0.15)


# ------------------------------------------------------------------ the blocks
def _ring(c, size, d, axis):
    """The four corners of a block's end. axis x/y/z: the end lies square to that axis; 'p': square to the block itself.
    size: (z, y) for x, (x, z) for y, (x, y) for z, (across, up) for p."""
    w, h = max(size[0], EPS) / 2, max(size[1], EPS) / 2
    if axis == "x":
        u, v = Vector((0, 0, 1)), Vector((0, 1, 0))
    elif axis == "y":
        u, v = Vector((1, 0, 0)), Vector((0, 0, 1))
    elif axis == "z":
        u, v = Vector((1, 0, 0)), Vector((0, 1, 0))
    else:
        a = d.normalized()
        u = a.cross(Vector((0, 1, 0))).normalized()
        v = u.cross(a)
    return [c - u * w - v * h, c + u * w - v * h, c + u * w + v * h, c - u * w + v * h]


class _Maker:
    """Hangs meshes on the dragon's pivots."""

    def __init__(self, D):
        self.D = D
        self.col = D.root.users_collection[0]
        self.solid_mats = [_hide(), _flat("dragon_belly", (30, 30, 42)), _flat("dragon_edge", (44, 44, 58)),
                           # (a trace of their own light: the greys stay apart from the hide in the shade too)
                           _flat("dragon_bone", (158, 156, 168), emission=0.06),
                           _flat("dragon_finger", (186, 184, 194), emission=0.06),
                           _flat("dragon_plate", (164, 162, 174), emission=0.06)]
        self.membrane = _flat("dragon_membrane", (12, 11, 17))
        self.tooth = _flat("dragon_tooth", (176, 170, 157))
        self.claw = _flat("dragon_claw", (112, 100, 132))
        self.mouth = _flat("dragon_mouth", (132, 8, 92), emission=0.3)          # flesh with a faint glow of its own
        self.eye = _flat("dragon_eye", (232, 60, 255), emission=2.4)

    def mesh(self, key, parent, verts, faces, slots, mats, loose=()):
        me = bpy.data.meshes.new(f"{self.D.name}_{key}")
        me.from_pydata([tuple(mc(v)) for v in list(verts) + list(loose)], [], faces)
        for m in mats:
            me.materials.append(m)
        for p, s in zip(me.polygons, slots):
            p.material_index = s
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        me.update()
        ob = bpy.data.objects.new(f"{self.D.name}_{key}", me)
        self.col.objects.link(ob)
        ob.parent = parent
        ob["dragon"] = True
        return ob

    def solid(self, key, parent, blocks, mats=None, sx=1, bevel=0.5, clamp=None, loose=(), edge=EDGE):
        """blocks: (centre 0, (w0, h0), centre 1, (w1, h1), slot[, axis]); tapered six-sided blocks (the axis is the
        block's own longest direction if not given).
        bevel: the worn edge in px (0: sharp); edge: its material slot (-1: the block's own).
        clamp: ((x, y, z) min, max) nothing leaves."""
        verts, faces, slots = [], [], []
        for bk in blocks:
            c0, s0, c1, s1, slot = bk[:5]
            c0, c1 = Vector(c0), Vector(c1)
            d = c1 - c0
            axis = bk[5] if len(bk) > 5 else "xyz"[max(range(3), key=lambda i: abs(d[i]))]
            i = len(verts)
            verts += _ring(c0, s0, d, axis) + _ring(c1, s1, d, axis)
            faces += [(i, i + 1, i + 2, i + 3), (i + 4, i + 7, i + 6, i + 5)]
            faces += [(i + k, i + 4 + k, i + 4 + (k + 1) % 4, i + (k + 1) % 4) for k in range(4)]
            slots += [slot] * 6
        if clamp:
            lo, hi = clamp
            verts = [Vector([max(lo[k], min(hi[k], v[k])) for k in range(3)]) for v in verts]
        verts = [(v[0] * sx, v[1], v[2]) for v in verts]
        ob = self.mesh(key, parent, verts, faces, slots, mats or self.solid_mats, loose)
        if bevel:
            bv = ob.modifiers.new("bevel", "BEVEL")
            bv.width = bevel * PX
            bv.segments = 1
            bv.limit_method = "ANGLE"
            bv.angle_limit = math.radians(30)
            bv.material = edge
        return ob

    def spines(self, key, parent, rows):
        """Upright grey plates, 2 px thick. rows: (z, the back's y there, height, base length, pointedness 0..1)."""
        bl = [((0, y + 1.4, z), (2.0, d), (0, y - h, z + _mix(0.15, 0.5, p) * h),
               (_mix(1.6, 0.5, p), _mix(0.65 * d, 0.6, p)), PLATE, "y") for z, y, h, d, p in rows]
        return self.solid(key, parent, bl, bevel=0.15, edge=PLATE)

    def sheet(self, key, parent, sx, poly, xs, zs, y_at):
        """A wing's skin: 2 px cells, half a pixel thick, inside an outline."""
        nx, nz = int((xs[1] - xs[0]) / 2), int((zs[1] - zs[0]) / 2)
        keep = {(i, j) for i in range(nx) for j in range(nz) if _inside(poly, xs[0] + 2 * i + 1, zs[0] + 2 * j + 1)}
        verts, faces, at = [], [], {}

        def v(i, j, low):
            if (i, j, low) not in at:
                x, z = xs[0] + 2 * i, zs[0] + 2 * j
                at[(i, j, low)] = len(verts)
                verts.append((x * sx, y_at(x, z) + (0.25 if low else -0.25), z))
            return at[(i, j, low)]

        for i, j in sorted(keep):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            faces.append([v(a, c, 0) for a, c in q])
            faces.append([v(a, c, 1) for a, c in reversed(q)])
            for (a, c), (a2, c2), nb in zip(q, q[1:] + q[:1], ((i, j - 1), (i + 1, j), (i, j + 1), (i - 1, j))):
                if nb not in keep:
                    faces.append([v(a, c, 0), v(a, c, 1), v(a2, c2, 1), v(a2, c2, 0)])
        return self.mesh(key, parent, verts, faces, [0] * len(faces), [self.membrane]), verts


def _inside(poly, x, z):
    c = False
    for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
        if (z0 > z) != (z1 > z) and x < (x1 - x0) * (z - z0) / (z1 - z0) + x0:
            c = not c
    return c


def _scallop(a, c, b, n=15):
    """The skin's hanging edge between two finger tips: one clean curve, drawn in towards c."""
    return [tuple((1 - u) ** 2 * a[i] + 2 * u * (1 - u) * c[i] + u * u * b[i] for i in range(2))
            for u in (k / n for k in range(n + 1))]


# ------------------------------------------------------------------ the dragon
def redress(D):
    """The old boxes off, the new body on: one design for the whole chapter."""
    for ob in [o for o in D.root.children_recursive if o.type == "MESH"]:
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    mk = _Maker(D)
    D.mat = mk.solid_mats[HIDE]
    _body(mk, D)
    _neck(mk, D)
    _head(mk, D)
    _tail(mk, D)
    for side, sx in (("l", 1), ("r", -1)):
        _wing(mk, D, side, sx)
        _legs(mk, D, side, sx)


def _body(mk, D):
    body = D.parts["body"]
    bl = []
    for a, b in zip(TRUNK, TRUNK[1:]):           # each block's back edge laps over the next one, half a pixel
        # its flanks stop a step below the back and a narrow ridge goes on top: the plates show past it from below
        sa, sb = (_along(FLANK, s[0], 1) for s in (a, b))
        bl.append(((0, (a[2] + sa + a[3]) / 2, a[0]), (a[1] - 1, a[3] - a[2] - sa - 1),
                   (0, (b[2] + sb + b[3]) / 2, b[0] + 0.7), (b[1], b[3] - b[2] - sb), HIDE))
        bl.append(((0, a[2] + 0.5 + sa / 2 + 0.7, a[0] + 0.1), (a[1] * RIDGE - 0.6, sa + 1.4),
                   (0, b[2] + sb / 2 + 0.7, b[0] + 0.6), (b[1] * RIDGE, sb + 1.4), HIDE))
    mk.solid("trunk", body, bl)
    plates = []
    for s in (-1, 1):
        for z0, z1, yc, h in ((-13, -4, 9.0, 13.0), (-7, 2, 8.5, 12.0), (-1, 8, 8.0, 10.5)):       # shoulder plates
            plates.append(((s * (_trunk(z0)[0] - 0.4), yc, z0), (1.8, h - 2.5),
                           (s * (_trunk(z1)[0] + 0.6), yc, z1), (1.8, h), HIDE))
        # the shoulder knob, stepped, round the wing's hinge at (12, 1, -6): the arm turns inside it
        plates.append(((s * 6.5, 2.0, -6.0), (8.4, 6.0), (s * 11.8, 1.8, -6.0), (6.8, 5.4), HIDE, "x"))
        plates.append(((s * 11.3, 1.7, -6.0), (5.6, 4.6), (s * 14.0, 1.6, -6.0), (4.0, 3.4), HIDE, "x"))
        for z in (11.0, 14.8, 18.6, 22.4):                                                      # ribs
            h0, top, _ = _trunk(z)
            z2 = z + 2.6
            h1, _, bot = _trunk(z2)
            plates.append(((s * (h0 - 0.1), top + _along(FLANK, z, 1) + 0.9, z), (1.8, 2.8), (s * (h1 - 0.1), bot - 2.5, z2), (1.8, 2.0),
                           HIDE, "y"))
    for z0, z1 in ((-14, -5), (-6.5, 2.5), (1, 10), (8.5, 17.5), (16, 25)):                        # belly plates
        a, b = _trunk(z0), _trunk(z1)
        plates.append(((0, a[2] - 0.7, z0), (a[0] * 1.15, 1.8), (0, b[2] + 0.4, z1), (b[0] * 1.3, 1.8), BELLY))
    mk.solid("plates", body, plates, bevel=0.25)
    mk.spines("spines_body", body, [(z, _trunk(z)[1] + 0.1, 5.0, 5.5, 0.0) for z in (-14 + 9.5 * k for k in range(7))])
    # a skin from the flank out past the wing's hinge: no slit beside the waist
    web = []
    for s in (-1, 1):
        zs = (-4, 2, 6, 10, 14, 18)
        for z0, z1 in zip(zs, zs[1:]):
            e = []
            for z in (z0, z1):
                a = _trunk(z)[0] * RIDGE - 1.0                    # from inside the ridge
                o = 14.0 if z <= 14 else _trunk(z)[0] + 0.5
                e.append(((s * (a + o) / 2, 1.7, z), (o - a, 0.5)))
            web.append((e[0][0], e[0][1], e[1][0], e[1][1], 0))
    mk.solid("web", body, web, mats=[mk.membrane], bevel=0)


def _neck(mk, D):
    """Five blocks, each one's thinner front end inside the next one's wider back end: a step at every joint."""
    def size(k):
        return _mix(11.0, 8.0, k / 5), _mix(13.0, 9.0, k / 5)
    for i, p in enumerate(D.neck):
        (w0, h0), (w1, h1) = size(i), size(i + 1)
        back, front = (6.0 if i == 0 else 1.0), (-11.0 if i < 4 else -7.0)
        c0, c1 = 0.2 * h0, 0.2 * h1                              # low flanks and a narrow ridge, as on the back
        mk.solid(f"neck_block_{i}", p, [
            ((0, c0 / 2, back), (w0 + 0.6, h0 + 0.6 - c0), (0, c1 / 2, front), (w1 - 1.2, h1 - 1.2 - c1), HIDE),
            ((0, (c0 + 0.7 - h0 - 0.6) / 2, back - 0.1), (w0 * 0.5, c0 + 0.7),
             (0, (c1 + 0.7 - h1 + 1.2) / 2, front + 0.1), (w1 * 0.5 - 0.6, c1 + 0.7), HIDE)],
                 bevel=0.15, edge=HIDE)                          # the step is the joint's only mark: no light edge
        small = [((0, h0 / 2 + 0.3, 0.6), (w0 * 0.62, 1.5), (0, h1 / 2 - 0.5, front + 0.8), (w1 * 0.5, 1.5), BELLY)]
        if i < 4:                                                # (the skull covers the last one)
            for s in (-1, 1):
                small.append(((s * (w0 / 2 + 0.3), -0.4, 0.4), (1.4, h0 * 0.52), (s * (w1 / 2 - 0.2), -0.4, -8.0),
                              (1.2, h0 * 0.32), HIDE))
            top = -_mix(h0 + 0.6, h1 - 1.2, (back + 4.0) / (back - front)) / 2
            mk.spines(f"spines_neck_{i}", p, [(-4.0, top + 0.05, _mix(5.0, 4.5, i / 3), 4.8, 0.0)])
        mk.solid(f"neck_plates_{i}", p, small, bevel=0.15, edge=-1)


def _tail(mk, D):
    def size(k):
        return _mix(10.0, 3.2, k / 11)
    for i, p in enumerate(D.tail):
        if i == 11:                                              # the end: a flat grey blade
            mk.solid("tail_blade", p, [((0, 0, -4), (3.2, 3.2), (0, 0, 0.5), (7.0, 1.6), PLATE),
                                       ((0, 0, 0.5), (7.0, 1.6), (0, 0, 5), (0.6, 0.6), PLATE)], bevel=0.12)
            continue
        a, b = size(i), size(i + 1)
        back = -8.0 if i == 0 else -1.0
        a, b = a - 0.5, b + 0.3
        ca, cb = 0.22 * a, 0.22 * b                              # low flanks and a narrow ridge, as on the back
        mk.solid(f"tail_block_{i}", p, [
            ((0, ca / 2, back), (a, a - ca), (0, cb / 2, 11.0), (b, b - cb), HIDE),
            ((0, (ca + 0.5 - a) / 2, back + 0.1), (max(2.2, a * 0.5), ca + 0.5),
             (0, (cb + 0.5 - b) / 2, 10.9), (max(2.2, b * 0.5), cb + 0.5), HIDE)], bevel=0.15, edge=HIDE)
        mk.spines(f"spines_tail_{i}", p, [(4.5, -_mix(a, b, (4.5 - back) / (11.0 - back)) / 2 + 0.05,
                                           _mix(5.0, 6.0, i / 10), 5.4, i / 10)])


def _tooth(x, y, z, end):
    """One short blunt block from y to end."""
    return ((x, y, z), (1.2, 1.3), (x, end, z), (0.9, 1.0), 0, "y")


def _head(mk, D):
    head, jaw = D.head, D.jaw
    (z0, y0, w0, h0), (z1, y1, w1, h1), (z2, y2, w2, h2) = SNOUT
    mk.solid("skull", head, [
        ((0, -1.5, 6.0), (12.0, 12.0), (0, -1.5, 0.5), (15.0, 13.0), HIDE),
        ((0, -1.5, 1.0), (14.4, 12.4), (0, -1.5, -9.5), (15.0, 13.0), HIDE),
        ((0, y0, z0), (w0, h0), (0, y1, z1), (w1, h1), HIDE),                               # the snout, in two steps
        ((0, y1, z1 + 0.5), (w1 - 0.3, h1 - 0.2), (0, y2, z2), (w2, h2), HIDE)], bevel=0.4)
    small, eyes, teeth, low, horns = [], [], [], [], []
    for s in (-1, 1):
        # the brow: a heavy slab that stands out over the eye, to the front and to the side
        small.append(((s * 6.0, -6.0, -3.0), (4.2, 2.6), (s * 5.4, -5.4, -11.0), (5.4, 2.0), BELLY))
        small.append(((s * 3.0, -2.0, -19.0), (2.2, 2.2), (s * 3.0, -2.0, -23.0), (2.2, 2.2), HIDE))      # a nostril
        # the hinge plate, proud of the skull's side and the jaw's and a tone lighter, and its pin on the jaw's joint
        small.append(((s * 6.9, 4.0, -4.5), (3.8, 5.0), (s * 6.9, 4.0, -10.0), (3.8, 5.0), EDGE))
        small.append(((s * 8.4, 4.0, -8.0), (2.0, 2.0), (s * 9.3, 4.0, -8.0), (1.8, 1.8), BONE, "x"))
        # the eye: a small bar wrapped round the skull's front corner
        eyes.append(((s * 4.2, -3.0, -9.7), (0.8, 1.4), (s * 7.7, -3.6, -9.7), (0.8, 2.0), 0, "x"))
        eyes.append(((s * 7.55, -3.6, -10.1), (0.5, 2.0), (s * 7.55, -3.9, -6.4), (0.5, 1.4), 0, "z"))
        # the teeth: the upper ones stand on the lip's outside, clear of the jaw; the lower ones inside the shut mouth
        for z, ln in ((-23.2, 2.6), (-21.1, 1.6), (-19.0, 1.6), (-16.9, 1.6), (-14.8, 1.6)):
            teeth.append(_tooth(s * (_along(SNOUT, z, 2) / 2 + 0.1), 3.2, z, 3.2 + ln))
        for z in (-15.2, -13.1, -11.0, -8.9):
            low.append(_tooth(s * (_along(JAW[2:], z, 2) / 2 - 0.6), 0.4, z, 0.4 - 1.6))
        horns.append(((s * 5.0, -6.8, 3.0), (3.8, 4.4), (s * 6.2, -12.8, 4.0), (3.3, 3.8), PLATE, "y"))
        horns.append(((s * 6.15, -12.5, 3.95), (2.9, 3.4), (s * 7.0, -17.8, 5.4), (1.9, 2.1), PLATE, "y"))
    mk.solid("horns", head, horns, bevel=0.2, edge=PLATE)
    mk.spines("spines_head", head, [(2.6, -7.75, 3.5, 4.2, 0.0)])     # the fifth neck block's plate: the skull covers it
    mk.solid("head_plates", head, small, bevel=0.25)
    mk.solid("eyes", head, eyes, mats=[mk.eye], bevel=0)
    mk.solid("teeth_up", head, teeth, mats=[mk.tooth], bevel=0)
    # the palate across the whole snout, and the throat: a wedge of flesh that lies inside the shut jaw and fills the
    # back of the mouth as it opens
    mk.solid("palate", head, [((0, 3.95, -9.0), (8.6, 0.6), (0, 3.95, -23.5), (w2 - 2.0, 0.6), 0),
                              ((0, 4.9, -7.0), (8.0, 4.2), (0, 4.2, -15.0), (5.0, 2.0), 0)], mats=[mk.mouth], bevel=0)
    mk.solid("jaw_block", jaw, [((0, a[1], a[0]), a[2:], (0, b[1], b[0]), b[2:], HIDE)
                                for a, b in (JAW[:2], JAW[2:])], bevel=0.3)
    mk.solid("teeth_low", jaw, low, mats=[mk.tooth], bevel=0)
    mk.solid("tongue", jaw, [((0, 0.0, 2.0), (6.0, 0.6), (0, 0.0, -15.5), (4.0, 0.6), 0),
                             ((0, -0.5, -2.0), (3.6, 1.2), (0, -0.9, -9.5), (3.0, 1.0), 0),
                             ((0, -0.9, -9.5), (3.0, 1.0), (0, -1.2, -14.6), (1.8, 0.6), 0)], mats=[mk.mouth], bevel=0)


def _wing(mk, D, side, sx):
    w, tp = D.wing[side], D.tip[side]
    # the finger tips (from the wrist). Folded, the hand lies across the body: the second finger is just short enough to
    # end inside the far thigh
    f1, f2, f3 = (-55.0, 2.5), (-30.0, 26.0), (0.0, 57.0)
    # thick and grey along the front edge, bent at the elbow (back and down): folded it is a limb along the flank
    mk.solid(f"arm_{side}", w, [
        ((1.5, 0.6, 0.0), (4.6, 4.2), (-8.5, 0.75, 1.1), (6.4, 5.4), BONE),  # (it ends in the body's shoulder knob)
        ((-8.0, 0.75, 1.0), (7.0, 6.0), (-28.0, 1.3, 3.5), (6.6, 5.6), BONE),
        ((-24.6, 1.3, 3.2), (5.4, 4.6), (-28.2, 1.3, 3.5), (7.5, 6.5), BONE),                # the elbow's knot
        ((-28.2, 1.3, 3.5), (7.5, 6.5), (-31.8, 1.2, 3.2), (5.4, 4.6), BONE),
        ((-30.0, 1.2, 3.3), (6.4, 5.4), (-43.0, 0.6, 1.8), (6.1, 5.1), BONE),
        ((-42.5, 0.6, 1.8), (5.6, 4.6), (-57.2, 0.2, 0.0), (6.0, 5.0), BONE)], sx=sx, bevel=0.4)
    mk.solid(f"wrist_claw_{side}", w, [
        ((-55.4, -0.3, 0.0), (3.6, 3.4), (-56.6, -1.8, -5.0), (2.5, 2.4), 0, "z"),
        ((-56.6, -1.8, -5.0), (2.5, 2.4), (-58.6, -0.2, -9.2), (0.6, 0.6), 0, "z")], mats=[mk.claw], sx=sx, bevel=0)
    fingers = []
    for pts, k0 in ((((1.0, 0.0), (-20.0, -0.6), (-39.0, 0.3), f1), 1.25),               # the front edge goes on, thicker
                    (((0.0, 0.0), (-11.5, 8.4), (-22.2, 17.8), f2), 1.0),
                    (((0.0, -1.0), (-0.3, 20.0), (-0.3, 39.0), f3), 1.0)):
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            t0, t1 = (3.4, 2.7, 2.0)[k] * k0, (2.9, 2.2, 1.2)[k] * k0
            # centred on the skin and higher than wide: a ridge on both of its sides
            fingers.append(((a[0], 0.6, a[1]), (t0, t0 + 0.6), (b[0], 0.6, b[1]), (t1, t1 + 0.6), FINGER, "p"))
    mk.solid(f"fingers_{side}", tp, fingers, sx=sx, bevel=0.2)
    # the hand's skin: hung between the three fingers, a touch lower (never in one plane with the arm's when folded)
    ang = math.degrees(math.atan2(f2[1], -f2[0]))

    def sag_tip(x, z):
        th = max(0.0, min(90.0, math.degrees(math.atan2(z, -x)))) if (x or z) else 0.0
        u = th / ang if th < ang else (th - ang) / (90 - ang)
        return 0.6 + 1.4 * math.sin(math.pi * u) * min(1.0, math.hypot(x, z) / 40)

    def ctl(a, b):
        return (a[0] + b[0]) / 2 * HAND_CUT, (a[1] + b[1]) / 2 * HAND_CUT
    # (its front row reaches under the first finger)
    poly = [(0.0, 0.0), (-40.0, 0.2)] + _scallop(f1, ctl(f1, f2), f2) + _scallop(f2, ctl(f2, f3), f3)[1:]
    mk.sheet(f"skin_tip_{side}", tp, sx, poly, (-56, 0), (0, 58), sag_tip)

    # the arm's skin: shallow at the body, deep at the third finger
    def sag_arm(x, z):
        return 1.8 * math.sin(math.pi * max(0.0, -x) / 56) * max(0.0, min(1.0, z / 25))
    poly = [(2.0, 1.0), (2.0, 20.0)] + _scallop((0.0, 20.0), ARM_CUT, (-56.0, 57.0)) + [(-56.0, 1.0), (-28.0, 3.0)]
    ob, verts = mk.sheet(f"skin_arm_{side}", w, sx, poly, (-56, 2), (1, 59), sag_arm)
    # its last three cells go with the third finger (a hook, worked out by Blender from the pose): when the hand sweeps
    # the skin stretches between them, never a gap; the rest stays flat, so the folded wing does not crumple
    vg = ob.vertex_groups.new(name="finger")
    for k, v in enumerate(verts):
        u = max(0.0, min(1.0, (abs(v[0]) - 50) / 6)) if v[0] * sx < 0 else 0.0
        if u > 0:
            vg.add([k], u, "REPLACE")
    hk = ob.modifiers.new("finger", "HOOK")
    hk.object = tp
    hk.vertex_group = "finger"
    hk.falloff_type = "NONE"
    hk.strength = 1.0
    hk.matrix_inverse = Matrix.Translation(-mc((-56 * sx, 0, 0)))


def _foot(mk, key, parent, sx, box, wide, paw, toes, spur):
    """A paw, three toes with a claw each and a heel spur, all inside the old foot's box. The box's own corners stay
    as loose points (they never render): the film sets the feet on the portal's bar by that box."""
    (x1, y1), (z0, z1) = box[0], box[1]
    clamp = ((-x1, 0.0, z0), (x1, y1, z1))
    bl, cl = list(paw), [spur]
    for x in (-wide, 0.0, wide):
        (tz0, tz1, tw, th), (cz1, cw) = toes
        bl.append(((x, y1 - th / 2 - 0.15, tz0), (tw, th), (x * 1.2, y1 - th * 0.36 - 0.1, tz1), (tw * 0.85, th * 0.72), HIDE, "z"))
        ym, zm = y1 - th * 0.5, _mix(tz1, cz1, 0.45)
        cl.append(((x * 1.2, y1 - th * 0.42, tz1 + 0.8), (cw, cw * 1.3), (x * 1.25, ym, zm), (cw * 0.85, cw * 1.1), 0, "z"))
        cl.append(((x * 1.25, ym, zm), (cw * 0.85, cw * 1.1), (x * 1.3, y1 - 0.3, cz1), (0.5, 0.5), 0, "z"))
    mk.solid(f"{key}_paw", parent, bl, sx=sx, bevel=0.3, clamp=clamp)
    corners = [(x, y, z) for x in (-x1, x1) for y in (0.0, y1) for z in (z0, z1)]
    mk.solid(f"{key}_claws", parent, cl, mats=[mk.claw], sx=sx, bevel=0, clamp=clamp, loose=corners)


def _legs(mk, D, side, sx):
    f, ft, ff, r, rt, rf = D.legs[side]
    # solid block legs: a strong shoulder in front, a haunch behind. Each starts inside the body and ends on the same
    # joint; a shin is a little narrower than the end it hinges in (no two faces in one plane)
    mk.solid(f"fleg_upper_{side}", f, [((2.4, -5.0, 0.0), (8.6, 12.0), (1.4, 8.5, -0.4), (8.2, 11.0), HIDE, "y"),
                                       ((1.4, 7.8, -0.4), (7.4, 10.0), (0.0, 21.2, -1.0), (6.5, 7.5), HIDE, "y")], sx=sx, bevel=0.4)
    mk.solid(f"fleg_shin_{side}", ft, [((0, -1.6, 0), (5.7, 6.6), (0, 11.5, 0.3), (5.3, 6.0), HIDE, "y"),
                                       ((0, 11.0, 0.3), (4.8, 5.4), (0, 24.0, 0), (5.0, 5.4), HIDE, "y")], sx=sx, bevel=0.35)
    _foot(mk, f"ffoot_{side}", ff, sx, ((4.0, 4.0), (-12.0, 4.0)), 2.6,
          [((0, 2.0, 3.2), (6.8, 3.7), (0, 2.1, -4.2), (7.8, 3.6), HIDE, "z")],
          ((-3.6, -8.4, 2.2, 2.8), (-10.8, 1.1)),
          ((0, 2.4, 2.6), (1.6, 1.6), (0, 3.4, 4.0), (0.7, 0.7), 0, "z"))
    mk.solid(f"rleg_thigh_{side}", r, [((6.8, -6.0, 1.0), (12.0, 19.0), (5.2, 6.0, 0.0), (11.8, 18.6), HIDE, "y"),
                                       ((4.9, 5.4, 0.0), (11.2, 17.4), (2.4, 19.5, -2.2), (10.0, 14.6), HIDE, "y"),
                                       ((2.5, 18.8, -2.1), (9.2, 13.4), (0.0, 33.6, -4.0), (8.0, 10.4), HIDE, "y")], sx=sx)
    mk.solid(f"rleg_shin_{side}", rt, [((0, -2.0, -0.2), (6.8, 8.2), (0, 14.5, 1.9), (6.3, 7.3), HIDE, "y"),
                                       ((0, 14.0, 1.8), (5.6, 6.5), (0, 32.4, 4.1), (5.6, 6.4), HIDE, "y")], sx=sx, bevel=0.4)
    _foot(mk, f"rfoot_{side}", rf, sx, ((9.0, 6.0), (-20.0, 4.0)), 5.2,
          [((0, 3.0, 3.2), (12.0, 5.5), (0, 3.1, -7.0), (14.8, 5.4), HIDE, "z")],
          ((-6.2, -14.4, 4.4, 4.2), (-17.8, 1.8)),
          ((0, 3.2, 2.4), (2.4, 2.4), (0, 4.8, 4.0), (1.0, 1.0), 0, "z"))


# ------------------------------------------------------------------ the check (no render): EP2_DRAGONCHECK=1
def report(E):
    """The game's old boxes against this dragon, in the same poses: feet, bite point, contacts."""
    _first.R = R
    _first.report(E)
