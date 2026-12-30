"""Episode 2, the dragon's look (the person at 50.38-52.17 s: "weird looking dragon, not scary, big legs, should be
better designed"): a lean, predatory block dragon on the very same joints.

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

from dragon import PX, mc

R = None                                         # the chapter's module (set by it), for report()
HIDE, BELLY, EDGE, BONE, FINGER = 0, 1, 2, 3, 4  # the material slots of every solid part
EPS = 0.1                                        # no block's end is thinner than this (px)

# the trunk in the body's space: z, width, top y, bottom y (a deep chest, a narrow waist)
TRUNK = [(-18, 12, 2, 15), (-12, 20, 0, 21), (0, 22, -1, 24), (12, 19, 0, 22), (24, 12, 1, 15), (34, 15, 0, 15),
         (42, 13, 1, 14), (50, 10, 1, 11)]


def _mix(a, b, u):
    return a + (b - a) * u


def _trunk(z):
    """(half width, top y, bottom y) of the trunk at body z."""
    z = max(TRUNK[0][0], min(TRUNK[-1][0], z))
    for a, b in zip(TRUNK, TRUNK[1:]):
        if z <= b[0]:
            u = (z - a[0]) / (b[0] - a[0])
            return _mix(a[1], b[1], u) / 2, _mix(a[2], b[2], u), _mix(a[3], b[3], u)
    return TRUNK[-1][1] / 2, TRUNK[-1][2], TRUNK[-1][3]


# ------------------------------------------------------------------ the surfaces
def _lin(rgb):
    return tuple(((v / 255 + 0.055) / 1.055) ** 2.4 for v in rgb) + (1.0,)


def _hide():
    """Charcoal in blocky 2 px patches (fixed to each part, so they never swim)."""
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
    sn = nt.nodes.new("ShaderNodeVectorMath")
    sn.operation = "SNAP"
    sn.inputs[1].default_value = (2 * PX,) * 3
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "3D"
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = _lin((13, 14, 23))                # bluer than it should look: the sun is warm
    mx.inputs[7].default_value = _lin((26, 27, 43))
    nt.links.new(co.outputs["Object"], off.inputs[0])
    nt.links.new(off.outputs[0], sn.inputs[0])
    nt.links.new(sn.outputs[0], wn.inputs["Vector"])
    nt.links.new(wn.outputs["Value"], mx.inputs[0])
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
    """The four corners of a block's end. axis x/y/z: the end lies square to that axis (chosen by the block's own
    direction if None); 'p': square to the block itself. size is (x or z, y or z)."""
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
        self.solid_mats = [_hide(), _flat("dragon_belly", (38, 38, 56)), _flat("dragon_edge", (84, 82, 108)),
                           _flat("dragon_bone", (56, 54, 76)), _flat("dragon_finger", (112, 109, 140))]
        self.membrane = _flat("dragon_membrane", (18, 14, 28))
        self.tooth = _flat("dragon_tooth", (222, 213, 198))
        self.claw = _flat("dragon_claw", (140, 132, 148))
        self.mouth = _flat("dragon_mouth", (132, 8, 92), emission=0.3)          # flesh with a faint glow of its own
        self.eye = _flat("dragon_eye", (255, 40, 230), emission=1.6)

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

    def solid(self, key, parent, blocks, mats=None, sx=1, bevel=0.5, clamp=None, loose=()):
        """blocks: (centre 0, (w0, h0), centre 1, (w1, h1), slot[, axis]); tapered six-sided blocks.
        bevel: the worn, lighter edge in px (0: sharp). clamp: ((x, y, z) min, max) nothing leaves."""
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
            bv.material = EDGE
        return ob

    def spines(self, key, parent, rows):
        """Thin blades leaning back. rows: (z, the back's y there, height, base length)."""
        bl = [((0, y + 0.9, z), (1.5, d), (0, y - h, z + 0.55 * h), (0.5, 0.6), BONE, "y") for z, y, h, d in rows]
        return self.solid(key, parent, bl, bevel=0.15)

    def sheet(self, key, parent, sx, poly, holes, xs, zs, y_at):
        """A wing's skin: 2 px cells, half a pixel thick, inside an outline and round its holes."""
        nx, nz = int((xs[1] - xs[0]) / 2), int((zs[1] - zs[0]) / 2)
        keep = set()
        for i in range(nx):
            for j in range(nz):
                x, z = xs[0] + 2 * i + 1, zs[0] + 2 * j + 1
                if _inside(poly, x, z) and all(math.hypot(x - hx, z - hz) > r for hx, hz, r in holes):
                    keep.add((i, j))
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
    """The skin's hanging edge between two finger tips, a little torn (fixed notches, never random)."""
    torn = (0.0, 0.035, 0.0, 0.05, 0.015, 0.0, 0.045, 0.01)
    out = []
    for k in range(n + 1):
        u = k / n
        p = [(1 - u) ** 2 * a[i] + 2 * u * (1 - u) * c[i] + u * u * b[i] for i in range(2)]
        cut = 1 - (torn[k % 8] if 0 < k < n else 0.0)
        out.append((p[0] * cut, p[1] * cut))
    return out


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
        # its flanks stop a step below the back and a narrow ridge goes on top: the blades show past it from below
        sa, sb = (min(2.5, 0.14 * (s[3] - s[2])) for s in (a, b))
        bl.append(((0, (a[2] + sa + a[3]) / 2, a[0]), (a[1] - 1, a[3] - a[2] - sa - 1),
                   (0, (b[2] + sb + b[3]) / 2, b[0] + 0.7), (b[1], b[3] - b[2] - sb), HIDE))
        bl.append(((0, a[2] + 0.5 + sa / 2 + 0.7, a[0] + 0.1), (a[1] * 0.55 - 0.6, sa + 1.4),
                   (0, b[2] + sb / 2 + 0.7, b[0] + 0.6), (b[1] * 0.55, sb + 1.4), HIDE))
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
            plates.append(((s * (h0 - 0.1), top + 3.5, z), (1.8, 2.8), (s * (h1 - 0.1), bot - 2.5, z2), (1.8, 2.0),
                           HIDE, "y"))
    for z0, z1 in ((-14, -5), (-6.5, 2.5), (1, 10), (8.5, 17.5), (16, 25)):                        # belly plates
        a, b = _trunk(z0), _trunk(z1)
        plates.append(((0, a[2] - 0.7, z0), (a[0] * 1.15, 1.8), (0, b[2] + 0.4, z1), (b[0] * 1.3, 1.8), BELLY))
    mk.solid("plates", body, plates, bevel=0.25)
    rows = []
    for k in range(14):
        z = -16 + 5 * k
        h = _mix(7.0, 9.0, max(0.0, min(1.0, (z + 16) / 10))) if z < 4 else _mix(9.0, 6.0, (z - 4) / 45)
        rows.append((z, _trunk(z)[1] + 0.4, h, 4.4))
    mk.spines("spines_body", body, rows)
    # a skin from the flank out past the wing's hinge: no slit beside the waist
    web = []
    for s in (-1, 1):
        zs = (-4, 2, 6, 10, 14, 18)
        for z0, z1 in zip(zs, zs[1:]):
            e = []
            for z in (z0, z1):
                a = _trunk(z)[0] * 0.55 - 1.0                     # from inside the ridge
                o = 14.0 if z <= 14 else _trunk(z)[0] + 0.5
                e.append(((s * (a + o) / 2, 1.7, z), (o - a, 0.5)))
            web.append((e[0][0], e[0][1], e[1][0], e[1][1], 0))
    mk.solid("web", body, web, mats=[mk.membrane], bevel=0)


def _neck(mk, D):
    def size(k):
        return _mix(11.0, 8.0, k / 5), _mix(13.0, 9.0, k / 5)
    for i, p in enumerate(D.neck):
        (w0, h0), (w1, h1) = size(i), size(i + 1)
        back, front = (6.0 if i == 0 else 1.0), (-11.0 if i < 4 else -7.0)
        mk.solid(f"neck_block_{i}", p, [((0, 0, back), (w0 + 0.3, h0 + 0.3), (0, 0, front), (w1 - 0.5, h1 - 0.5), HIDE)])
        small = [((0, h0 / 2 + 0.3, 0.6), (w0 * 0.62, 1.5), (0, h1 / 2 - 0.5, front + 0.8), (w1 * 0.5, 1.5), BELLY)]
        if i < 4:
            for s in (-1, 1):
                small.append(((s * (w0 / 2 + 0.3), -1.2, 0.4), (1.4, h0 * 0.52), (s * (w1 / 2 - 0.2), -1.0, -8.0),
                              (1.2, h0 * 0.32), HIDE))
            mk.spines(f"spines_neck_{i}", p, [(z, -_mix(h0, h1, -z / 10) / 2 + 0.2, _mix(7.0, 5.0, (i - z / 10) / 4), 4.4)
                                             for z in (-3.0, -8.0)])
        mk.solid(f"neck_plates_{i}", p, small, bevel=0.2)


def _tail(mk, D):
    def size(k):
        return _mix(10.0, 1.5, k / 11)
    for i, p in enumerate(D.tail):
        if i == 11:                                              # the end: a flat pointed blade
            mk.solid("tail_blade", p, [((0, 0, -5), (1.6, 1.6), (0, 0, -1), (6.0, 1.1), BELLY),
                                       ((0, 0, -1), (6.0, 1.1), (0, 0, 5), (0.4, 0.4), BELLY)], bevel=0.12)
            mk.spines("spines_tail_11", p, [(-0.6, -0.2, 1.7, 2.2)])
            continue
        a, b = size(i), size(i + 1)
        mk.solid(f"tail_block_{i}", p, [((0, 0, -8.0 if i == 0 else -1.0), (a - 0.5,) * 2, (0, 0, 11.0), (b + 0.3,) * 2,
                                         HIDE)], bevel=min(0.5, 0.1 * a))
        mk.spines(f"spines_tail_{i}", p, [(z, -_mix(a - 0.4, b + 0.2, (z + 1) / 12) / 2, _mix(6.0, 2.0, (i + z / 10) / 11),
                                           _mix(4.2, 2.8, i / 11)) for z in (2.5, 7.5)])


def _tooth(x, y, z, ln, k):
    """A fang of two blocks: a slim base, then a long needle leaning back. ln: its length down (- up); k: thickness."""
    ym = y + 0.45 * ln
    return [((x, y, z), (0.8 * k, 1.25 * k), (x, ym, z + 0.12), (0.62 * k, 0.85 * k), 0, "y"),
            ((x, ym, z + 0.12), (0.5 * k, 0.68 * k), (x, y + ln, z + 0.6), (0.1, 0.1), 0, "y")]


def _head(mk, D):
    head, jaw = D.head, D.jaw
    mk.solid("skull", head, [
        ((0, -1.0, 6.0), (10.0, 8.6), (0, -1.5, -0.6), (13.4, 10.8), HIDE),
        ((0, -1.4, 0.0), (12.8, 10.2), (0, -1.3, -6.2), (14.0, 10.4), HIDE),
        ((0, -1.3, -5.6), (13.6, 9.6), (0, 0.0, -12.0), (8.0, 6.4), HIDE),                  # the cheeks, slanting in
        ((0, 0.5, -11.0), (8.2, 5.0), (0, 1.0, -18.4), (6.6, 4.0), HIDE),                   # the muzzle
        ((0, 1.15, -18.0), (6.1, 3.7), (0, 1.5, -24.0), (5.0, 3.0), HIDE)], bevel=0.4)
    small, eyes, teeth, low = [], [], [], []
    for s in (-1, 1):
        # the brow: a heavy slab down to the nose, lying on the eye's straight upper edge
        small.append(((s * 6.6, -7.75, -3.2), (3.8, 3.6), (s * 3.4, -3.85, -11.6), (3.6, 2.9), BELLY))
        small.append(((s * 6.5, 1.0, 2.0), (1.6, 3.4), (s * 6.9, 0.9, -5.4), (1.5, 4.6), HIDE))      # the jaw's corner
        small.append(((s * 1.5, 0.1, -20.2), (1.5, 1.4), (s * 1.4, 0.2, -23.0), (1.3, 1.0), HIDE))   # a nostril
        small.append(((s * 5.8, -1.0, 1.6), (2.4, 2.6), (s * 9.3, -2.6, 9.0), (0.4, 0.4), EDGE))     # two spikes
        small.append(((s * 5.2, 2.2, 1.6), (2.1, 2.2), (s * 8.4, 3.2, 7.4), (0.4, 0.4), EDGE))
        # the eye: a long wedge, sharp at the nose, highest near its back end, its upper edge one straight slant
        eyes.append(((s * 4.3, -2.0, -12.3), (0.3, 0.2), (s * 6.2, -3.3, -7.4), (0.8, 2.0), 0))
        eyes.append(((s * 6.2, -3.3, -7.4), (0.8, 2.0), (s * 7.2, -4.9, -5.7), (0.3, 0.2), 0))
        # the teeth stand on the lip's outside, dark jaw behind them; the front ones are the fangs
        for z, ln, k in ((-23.5, 4.0, 1.75), (-20.6, 2.2, 0.95), (-18.0, 3.4, 1.2), (-15.4, 2.0, 0.95), (-12.9, 2.6, 1.0)):
            teeth += _tooth(s * (_mix(4.0, 2.5, max(0.0, -12 - z) / 12) - 0.05), 2.4, z, ln + 0.6, k)
        for z, ln, k in ((-15.2, 2.4, 1.5), (-12.3, 1.8, 0.95), (-9.5, 2.1, 0.95), (-6.7, 1.7, 0.95)):
            low += _tooth(s * (_mix(2.8, 1.3, (-4 - z) / 12) - 0.1), 0.6, z, -(ln + 0.6), k)
        mk.solid(f"horn_{'l' if s < 0 else 'r'}", head, [
            ((s * 4.0, -6.0, 1.0), (4.0, 4.0), (s * 6.0, -11.0, 9.0), (3.3, 3.3), BELLY),
            ((s * 5.9, -10.7, 8.5), (2.9, 2.9), (s * 7.0, -15.0, 18.0), (2.2, 2.2), BONE),
            ((s * 6.95, -14.8, 17.5), (1.8, 1.8), (s * 6.5, -17.0, 26.0), (0.3, 0.3), EDGE)], bevel=0.2)
    mk.solid("head_plates", head, small, bevel=0.25)
    mk.solid("eyes", head, eyes, mats=[mk.eye], bevel=0)
    mk.solid("teeth_up", head, teeth, mats=[mk.tooth], bevel=0)
    # the palate across the whole muzzle, and the throat: a wedge of flesh that lies inside the shut jaw and fills the
    # back of the mouth as it opens
    mk.solid("palate", head, [((0, 3.5, -6.2), (8.4, 0.9), (0, 3.2, -10.4), (7.3, 0.6), 0),
                              ((0, 3.15, -10.2), (7.3, 0.6), (0, 3.15, -23.5), (4.4, 0.6), 0),
                              ((0, 4.9, -7.0), (5.0, 4.2), (0, 4.0, -15.0), (3.2, 2.0), 0)], mats=[mk.mouth], bevel=0)
    mk.spines("spines_head", head, [(4.0, -5.6, 5.0, 4.2), (-1.0, -6.5, 4.4, 4.0), (-5.4, -6.1, 3.0, 3.4)])
    mk.solid("jaw_block", jaw, [
        ((0, 2.0, 4.0), (9.4, 4.0), (0, 2.0, -4.6), (6.0, 3.9), HIDE),
        ((0, 1.9, -4.0), (5.6, 3.7), (0, 1.55, -11.0), (4.2, 3.0), HIDE),
        ((0, 1.5, -10.5), (3.9, 2.9), (0, 1.3, -16.0), (2.6, 2.4), HIDE)], bevel=0.3)
    mk.solid("teeth_low", jaw, low, mats=[mk.tooth], bevel=0)
    mk.solid("tongue", jaw, [((0, 0.0, 2.0), (6.0, 0.6), (0, 0.0, -15.5), (2.2, 0.6), 0),
                             ((0, -0.5, -2.0), (2.8, 1.2), (0, -0.9, -9.5), (2.2, 1.0), 0),
                             ((0, -0.9, -9.5), (2.2, 1.0), (0, -1.4, -14.6), (0.8, 0.5), 0)], mats=[mk.mouth], bevel=0)


def _wing(mk, D, side, sx):
    w, tp = D.wing[side], D.tip[side]
    f1, f2, f3 = (-55.0, 2.5), (-38.0, 36.0), (0.0, 57.0)        # the finger tips (from the wrist)
    # slim, bent at the elbow (back and down): folded it is a limb along the flank, below the back, not a plank on it
    mk.solid(f"arm_{side}", w, [
        ((1.5, 0.6, 0.0), (4.2, 3.8), (-6.5, 0.7, 0.9), (6.6, 5.6), HIDE),    # (it ends in the body's shoulder knob)
        ((-6.0, 0.7, 0.8), (5.8, 4.9), (-13.0, 0.9, 1.8), (5.6, 4.8), HIDE),
        ((-12.5, 0.9, 1.8), (5.0, 4.3), (-28.0, 1.3, 3.5), (4.4, 3.8), BONE),
        ((-25.4, 1.3, 3.2), (4.8, 4.2), (-28.2, 1.3, 3.5), (6.8, 5.8), BONE),                # the elbow's knot
        ((-28.2, 1.3, 3.5), (6.8, 5.8), (-31.2, 1.2, 3.2), (4.6, 4.0), BONE),
        ((-30.0, 1.2, 3.3), (4.2, 3.6), (-43.0, 0.6, 1.8), (3.9, 3.4), BONE),
        ((-42.5, 0.6, 1.8), (3.5, 3.0), (-57.2, 0.2, 0.0), (4.0, 3.6), BONE)], sx=sx, bevel=0.4)
    mk.solid(f"wrist_claw_{side}", w, [
        ((-55.4, -0.3, 0.0), (3.6, 3.4), (-56.6, -1.8, -5.0), (2.5, 2.4), 0, "z"),
        ((-56.6, -1.8, -5.0), (2.5, 2.4), (-58.6, -0.2, -9.2), (0.2, 0.2), 0, "z")], mats=[mk.claw], sx=sx, bevel=0)
    fingers = []
    for pts in (((1.0, 0.0), (-20.0, -0.6), (-39.0, 0.3), f1), ((0.0, 0.0), (-14.5, 11.5), (-28.0, 24.5), f2),
                ((0.0, -1.0), (-0.3, 20.0), (-0.3, 39.0), f3)):
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            t0, t1 = (3.0, 2.3, 1.7)[k], (2.6, 2.0, 1.0)[k]
            # centred on the skin and higher than wide: a ridge on both of its sides
            fingers.append(((a[0], 0.6, a[1]), (t0, t0 + 0.6), (b[0], 0.6, b[1]), (t1, t1 + 0.6), FINGER, "p"))
    mk.solid(f"fingers_{side}", tp, fingers, sx=sx, bevel=0.2)
    # the hand's skin: hung between the three fingers, a touch lower (never in one plane with the arm's when folded)
    ang = math.degrees(math.atan2(f2[1], -f2[0]))

    def sag_tip(x, z):
        th = max(0.0, min(90.0, math.degrees(math.atan2(z, -x)))) if (x or z) else 0.0
        u = th / ang if th < ang else (th - ang) / (90 - ang)
        return 0.6 + 1.4 * math.sin(math.pi * u) * min(1.0, math.hypot(x, z) / 40)

    def ctl(a, b, k=0.12):                       # deep: little skin hangs across the legs when the hand is folded
        return (a[0] + b[0]) / 2 * k, (a[1] + b[1]) / 2 * k
    # (its front row reaches under the first finger)
    poly = [(0.0, 0.0), (-40.0, 0.2)] + _scallop(f1, ctl(f1, f2), f2) + _scallop(f2, ctl(f2, f3), f3)[1:]
    mk.sheet(f"skin_tip_{side}", tp, sx, poly, [(-17.0, 7.0, 2.0), (-6.0, 17.0, 2.0)], (-56, 0), (0, 58), sag_tip)

    # the arm's skin: shallow at the body, deep at the third finger
    def sag_arm(x, z):
        return 1.8 * math.sin(math.pi * max(0.0, -x) / 56) * max(0.0, min(1.0, z / 25))
    poly = [(2.0, 1.0), (2.0, 20.0)] + _scallop((0.0, 20.0), (-36.0, 12.0), (-56.0, 57.0)) + [(-56.0, 1.0), (-28.0, 3.0)]
    ob, verts = mk.sheet(f"skin_arm_{side}", w, sx, poly, [(-19.0, 12.0, 2.0), (-41.0, 21.0, 2.3)], (-56, 2), (1, 59),
                         sag_arm)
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
        ym, zm = y1 - th * 0.62, _mix(tz1, cz1, 0.45)
        cl.append(((x * 1.2, y1 - th * 0.42, tz1 + 0.8), (cw, cw * 1.3), (x * 1.3, ym, zm), (cw * 0.8, cw * 1.1), 0, "z"))
        cl.append(((x * 1.3, ym, zm), (cw * 0.8, cw * 1.1), (x * 1.4, y1 - 0.12, cz1 + 0.05), (0.2, 0.2), 0, "z"))
    mk.solid(f"{key}_paw", parent, bl, sx=sx, bevel=0.3, clamp=clamp)
    corners = [(x, y, z) for x in (-x1, x1) for y in (0.0, y1) for z in (z0, z1)]
    mk.solid(f"{key}_claws", parent, cl, mats=[mk.claw], sx=sx, bevel=0, clamp=clamp, loose=corners)


def _legs(mk, D, side, sx):
    f, ft, ff, r, rt, rf = D.legs[side]
    # in front: slim; behind: a haunch, then slim. Each starts inside the lean body and ends on the same joint
    mk.solid(f"fleg_upper_{side}", f, [((2.0, -5.0, 0.0), (6.0, 8.0), (1.1, 8.5, -0.4), (5.2, 6.8), HIDE, "y"),
                                       ((1.2, 7.8, -0.4), (4.7, 6.2), (0.0, 21.2, -1.0), (4.0, 5.0), HIDE, "y")], sx=sx, bevel=0.4)
    mk.solid(f"fleg_shin_{side}", ft, [((0, -1.6, 0), (4.2, 5.0), (0, 11.5, 0.3), (3.8, 4.2), HIDE, "y"),
                                       ((0, 11.0, 0.3), (3.4, 3.7), (0, 24.0, 0), (3.0, 3.0), HIDE, "y")], sx=sx, bevel=0.35)
    _foot(mk, f"ffoot_{side}", ff, sx, ((4.0, 4.0), (-12.0, 4.0)), 1.8,
          [((0, 2.0, 2.2), (3.8, 3.6), (0, 2.1, -3.6), (5.0, 3.5), HIDE, "z")],
          ((-3.0, -7.4, 1.4, 2.5), (-12.0, 1.0)),
          ((0, 1.7, 1.4), (1.6, 1.6), (0, 3.88, 3.8), (0.2, 0.2), 0, "z"))
    mk.solid(f"rleg_thigh_{side}", r, [((6.0, -5.0, 1.0), (9.0, 13.0), (4.6, 6.0, 0.0), (9.0, 14.0), HIDE, "y"),
                                       ((4.6, 5.4, 0.0), (8.2, 13.0), (2.4, 19.5, -2.2), (6.8, 9.4), HIDE, "y"),
                                       ((2.5, 18.8, -2.1), (6.2, 8.7), (0.0, 33.6, -4.0), (5.0, 6.0), HIDE, "y")], sx=sx)
    mk.solid(f"rleg_shin_{side}", rt, [((0, -2.0, -0.2), (5.2, 7.0), (0, 14.5, 1.9), (4.4, 5.6), HIDE, "y"),
                                       ((0, 14.0, 1.8), (3.9, 5.0), (0, 32.4, 4.1), (3.0, 4.0), HIDE, "y")], sx=sx, bevel=0.4)
    _foot(mk, f"rfoot_{side}", rf, sx, ((9.0, 6.0), (-20.0, 4.0)), 2.5,
          [((0, 3.0, 2.0), (5.0, 5.4), (0, 3.2, -6.0), (7.0, 5.2), HIDE, "z")],
          ((-5.2, -12.4, 1.9, 3.7), (-20.0, 1.5)),
          ((0, 2.6, 1.0), (2.1, 2.2), (0, 5.88, 3.8), (0.2, 0.2), 0, "z"))


# ------------------------------------------------------------------ the check (no render): EP2_DRAGONCHECK=1
def _old_boxes(D):
    """The old dragon's boxes (dragon.py) as (joint, lowest corner, highest corner) in each joint's own space. They
    hang on the same joints, so old and new are compared in one run, in the very same pose."""
    P = D.parts
    out = [(P["body"], (-12, 0, -16, 24, 24, 64))] + [(P["body"], (-1, -6, z, 2, 6, 12)) for z in (-10, 10, 30)]
    for p in list(D.neck) + list(D.tail):
        out += [(p, (-5, -5, -5, 10, 10, 10)), (p, (-1, -9, -3, 2, 4, 6))]
    out += [(D.head, q) for q in ((-6, -1, -24, 12, 5, 16), (-8, -8, -10, 16, 16, 16), (-5, -12, -4, 2, 4, 6),
                                  (3, -12, -4, 2, 4, 6), (-5, -3, -22, 2, 2, 4), (3, -3, -22, 2, 2, 4))]
    out.append((D.jaw, (-6, 0, -16, 12, 4, 16)))
    for side, sx in (("l", 1), ("r", -1)):
        x = -56 if sx > 0 else 0
        out += [(D.wing[side], (x, -4, -4, 56, 8, 8)), (D.wing[side], (x, 0, 2, 56, 0, 56)),
                (D.tip[side], (x, -2, -2, 56, 4, 4)), (D.tip[side], (x, 0, 2, 56, 0, 56))]
        out += list(zip(D.legs[side], ((-4, -4, -4, 8, 24, 8), (-3, -1, -3, 6, 24, 6), (-4, 0, -12, 8, 4, 16),
                                       (-8, -4, -8, 16, 32, 16), (-6, -2, 0, 12, 32, 12), (-9, 0, -20, 18, 6, 24))))
    boxes = []
    for p, (x, y, z, w, h, d) in out:
        a, c = mc((x, y, z)), mc((x + w, y + h, z + d))
        boxes.append((p, [min(a[i], c[i]) for i in range(3)], [max(a[i], c[i]) for i in range(3)]))
    return boxes


def report(E):
    """The old dragon against the new one: the lowest foot point (it sets the root on the bar), the zombie's distance
    from the bite point, and every contact by time and kind."""
    import numpy as np
    D, b = E.D, R.b
    old = _old_boxes(D)
    feet = [q for q in old if q[0] in [leg for s in ("l", "r") for leg in (D.legs[s][2], D.legs[s][5])]]
    oaks = [o for o in bpy.data.objects if o.type == "MESH" and ("oak" in o.name.lower() or "tree" in o.name.lower())
            and o.location.z > -100]
    oak = [tuple(o.matrix_world @ v.co) for o in oaks for v in list(o.data.vertices)[::3]]

    def corners(q):
        p, lo, hi = q
        return [p.matrix_world @ Vector((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]

    def touches(boxes, pts):
        a = np.array(pts, float).reshape(-1, 3)
        a = np.hstack([a, np.ones((len(a), 1))])
        for p, lo, hi in boxes:
            q = (a @ np.array(p.matrix_world.inverted()).T)[:, :3]
            if len(q) and ((q > np.array(lo)) & (q < np.array(hi))).all(axis=1).any():
                return p.name
        return None

    t, end, kinds, worst = b("dive"), b("dive_after", 1), {"old": {}, "new": {}}, 0.0
    times = sorted({round(t + 0.1 * k, 4) for k in range(int((end - t) / 0.1) + 1)}
                   | {f / 24 for f in (1205, 1221, 1243, 1266, 1367, 1487, 1626, 1635)})
    for t in times:
        R.apply(E, t)
        bpy.context.view_layer.update()
        if D.root.location.z < -100:
            continue
        new = []
        for o in D.root.children_recursive:
            if o.type == "MESH":
                cs = [tuple(c) for c in o.bound_box]
                new.append((o, [min(c[i] for c in cs) for i in range(3)], [max(c[i] for c in cs) for i in range(3)]))
        lo_old, lo_new = min(c.z for q in feet for c in corners(q)), R._feet_low(D)
        worst = max(worst, abs(lo_old - lo_new))
        note = ""
        if b("catch") + 0.12 <= t < R.poof_at():
            tip = D.head.matrix_world @ Vector((0, -1.25, -0.4))
            note = f" zombie to bite point {(E.Z[-1].pivots['body'].matrix_world.translation - tip).length:.3f} m"
        up = D.head.matrix_world.to_3x3() @ Vector((0, 0, 1))
        print(f"DRAGON {t:.3f} feet old {lo_old:.4f} new {lo_new:.4f} head up {up.normalized().z:+.2f}{note}")
        probes = {"oak": oak, "portal": [tuple(Vector(q.matrix_world.translation) + Vector((dx, 0, dz)))
                                         for q in E.portal_order for dx in (-0.4, 0.4) for dz in (-0.4, 0.4)]}
        probes["camera"] = [tuple(Vector(E.cam.location) + Vector((dx, dy, dz)))
                            for dx in (-0.3, 0.3) for dy in (-0.3, 0.3) for dz in (-0.3, 0.3)]
        for who, root in (("steve", E.S.holder), ("noob", E.N.root)):
            probes[who] = [tuple(Vector(root.location) + Vector((dx, dy, dz)))
                           for dx in (-0.3, 0.3) for dy in (-0.3, 0.3) for dz in (0.2, 1.0, 1.8)]
        for name, boxes in (("old", old), ("new", new)):
            for k, pts in probes.items():
                hit = touches(boxes, pts)
                if hit:
                    kinds[name][(round(t, 3), k)] = hit
            low = min(c.z for q in boxes for c in corners(q))
            if low < -0.05:
                kinds[name][(round(t, 3), "ground")] = f"{low:.2f}"
    fresh = sorted(set(kinds["new"]) - set(kinds["old"]))
    print(f"DRAGON feet differ by at most {worst:.5f} m; contacts old {len(kinds['old'])}, new {len(kinds['new'])}, "
          f"only in the new one {len(fresh)}")
    for k in fresh:
        print("DRAGON NEW CONTACT", k, kinds["new"][k])
