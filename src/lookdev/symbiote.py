"""What is left of Null, alive: black, wet, pulling itself along (like Venom's cell). A pure function of the time it is given."""
import math
import random

import bpy
from mathutils import Matrix, Quaternion, Vector

Z = Vector((0, 0, 1))


def ss(a, b, x):
    x = max(0.0, min(1.0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def _mat(kind="goo_wet"):
    """Black and wet, a magenta light under its skin where it turns away from us; "goo_check": the cube of him it was."""
    m = bpy.data.materials.get(kind)
    if m:
        return m
    m = bpy.data.materials.new(kind)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    for k, v in (("Base Color", (0.0015, 0.0008, 0.0025, 1)), ("Roughness", 0.24), ("Coat Weight", 0.45), ("Coat Roughness", 0.05), ("Specular IOR Level", 0.32), ("Emission Color", (1.0, 0.02, 0.72, 1))):
        if k in p.inputs:
            p.inputs[k].default_value = v
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation, mul.name = "MULTIPLY", "goo_power"
    lw, pw = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMath")
    lw.inputs["Blend"].default_value = 0.35
    pw.operation = "POWER"
    pw.inputs[1].default_value = 2.5
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    out = mul
    if kind == "goo_check":
        co, ch = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeTexChecker")
        co.attribute_name = "rest"
        ch.inputs["Scale"].default_value = 4.0
        ch.inputs["Color1"].default_value, ch.inputs["Color2"].default_value = (1, 1, 1, 1), (0, 0, 0, 1)
        off = nt.nodes.new("ShaderNodeVectorMath")
        off.inputs[1].default_value = (0.001, 0.001, 0.001)
        nt.links.new(co.outputs["Vector"], off.inputs[0])
        nt.links.new(off.outputs[0], ch.inputs["Vector"])
        nt.links.new(ch.outputs["Fac"], mul.inputs[0])
        rim, out = nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath")      # the magenta edge comes up on the cube too
        rim.operation, rim.name = "MULTIPLY", "goo_rim"
        nt.links.new(pw.outputs[0], rim.inputs[0])
        nt.links.new(mul.outputs[0], out.inputs[0])
        nt.links.new(rim.outputs[0], out.inputs[1])
    else:
        nt.links.new(pw.outputs[0], mul.inputs[0])
    nt.links.new(out.outputs[0], p.inputs["Emission Strength"])
    return m


def _power(v, kind="goo_wet", node="goo_power"):
    _mat(kind).node_tree.nodes[node].inputs[1].default_value = v


def _flat(name, col, power):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value = (*col, 1)
        p.inputs["Emission Color"].default_value = (*col, 1)
        p.inputs["Emission Strength"].default_value = power
    return m


def goo(E, name, res):
    """The metaball object `name`, emptied."""
    ob = bpy.data.objects.get(name)
    if ob is None:
        mb = bpy.data.metaballs.new(name)
        ob = bpy.data.objects.new(name, mb)
        ob.data.materials.append(_mat())
        E.sc.collection.objects.link(ob)
    ob.data.resolution = ob.data.render_resolution = res
    ob.data.threshold = 0.35
    ob.data.elements.clear()
    ob.cycles.use_motion_blur = False                        # (its mesh is another one in every picture: blurred, it tears into sheets)
    ob.hide_render = False
    return ob


def ball(ob, p, r):
    if r <= 1e-4:
        return
    e = ob.data.elements.new(type="BALL")
    e.co, e.radius, e.stiffness = p, r * 1.75, 2.0


def strand(ob, a, b, c, r0, r1, n=14, thin=0.55):
    """A pulled thread from a over b to c; thinnest in its middle."""
    for i in range(n + 1):
        t = i / n
        p = a.lerp(b, t).lerp(b.lerp(c, t), t)
        ball(ob, p, (r0 + (r1 - r0) * t) * (1 - thin * math.sin(math.pi * t)))


def hide(*names):
    for n in names:
        for ob in bpy.data.objects:
            if ob.name.startswith(n):
                ob.hide_render = True


def _box(E, name, mat, bevel=0.0):
    ob = bpy.data.objects.get(name)
    if ob is None:
        me = bpy.data.meshes.new(name)
        a = 0.5
        vs = [(x * a, y * a, z * a) for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        me.from_pydata(vs, [], [(4, 5, 6, 7), (3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        ob.rotation_mode = "QUATERNION"
        if bevel:
            b = ob.modifiers.new("b", "BEVEL")
            b.width, b.segments = bevel, 2
        E.sc.collection.objects.link(ob)
    ob.hide_render = False
    return ob


def _slump(E, name, half, n=44):
    """A cube of n x n little squares a side, every point free: it can sag."""
    ob = bpy.data.objects.get(name)
    if ob is None:
        ids, vs, fs = {}, [], []

        def at(q):
            k = tuple(round(x * n) for x in q)
            if k not in ids:
                ids[k] = len(vs)
                vs.append(tuple(x - 0.5 for x in q))
            return ids[k]
        for ax in range(3):
            for side in (0.0, 1.0):
                for i in range(n):
                    for j in range(n):
                        c = []
                        for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                            q = [0, 0, 0]
                            q[ax], q[(ax + 1) % 3], q[(ax + 2) % 3] = side, a / n, b / n
                            c.append(at(q))
                        fs.append(tuple(c if side else c[::-1]))
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(x * 2 * half for x in v) for v in vs], [], fs)
        me.materials.append(_mat("goo_check"))
        me.polygons.foreach_set("use_smooth", [True] * len(fs))
        a = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", [x for v in vs for x in v])
        ob = bpy.data.objects.new(name, me)
        ob.rotation_mode = "QUATERNION"
        E.sc.collection.objects.link(ob)
    ob.hide_render = False
    return ob


def _skin(balls, o, d, far=0.30, n=60):
    """How far out the skin of these balls is from o along each direction d (the metaballs' own sum, solved by hand)."""
    import numpy as np
    c = np.array([tuple(b.co) for b in balls], np.float32) - o
    k = 1.0 / np.array([b.radius for b in balls], np.float32) ** 2
    st = np.array([b.stiffness for b in balls], np.float32)

    def field(s):                                            # s: one distance for each direction
        f = np.zeros(len(d), np.float32)
        for i in range(len(c)):
            q = d * s[:, None] - c[i]
            f += st[i] * np.clip(1 - (q * q).sum(1) * k[i], 0, None) ** 3
        return f - 0.6
    out = np.zeros(len(d), np.float32)
    for s in np.linspace(0, far, n):                         # the last place that is still inside it
        out = np.where(field(np.full(len(d), s, np.float32)) > 0, s, out)
    a, b = out, out + far / (n - 1)
    for _ in range(6):
        m = (a + b) / 2
        i = field(m) > 0
        a, b = np.where(i, m, a), np.where(i, b, m)
    return (a + b) / 2


def _sag(ob, half, t, m, grow=0.0, balls=None, mid=None):
    """Its points at m (0 a cube, 1 a low wet heap): the top corners go first, then the sides run out over the grass.
    Then (grow 0..1) the heap's own skin rises into the shape of these balls: what it becomes is never put in its place."""
    import numpy as np
    me = ob.data
    q = np.empty(len(me.vertices) * 3, np.float32)
    me.attributes["rest"].data.foreach_get("vector", q)
    q = q.reshape(-1, 3)
    d = q / np.linalg.norm(q, axis=1, keepdims=True)
    th = np.arctan2(d[:, 1], d[:, 0])
    corner = np.linalg.norm(q, axis=1) / 0.866               # 1 at a corner
    local = np.clip(m * 1.55 - 0.55 * (1 - np.clip((corner - 0.58) / 0.42, 0, 1) * np.clip((q[:, 2] + 0.5) / 0.5, 0, 1) ** 0.5), 0, 1)
    local = (local * local * (3 - 2 * local))[:, None]
    run = R0 * (1.02 + 0.12 * np.sin(3 * th + 0.7) + 0.08 * np.sin(5 * th + 2.1) + 0.03 * np.sin(7 * th + t * 7))
    h = np.clip((d[:, 2] + 0.577) / 1.577, 0, 1)             # a dome: widest where it lies on the grass
    out = np.where(d[:, 2] < -0.577, np.hypot(d[:, 0], d[:, 1]) / 0.8167, np.sqrt(1 - h ** 1.7)) * run
    heap = np.stack([np.cos(th) * out, np.sin(th) * out, h * R0 * 0.80 * (1 + 0.05 * np.sin(4 * th + t * 9)) - half], 1)
    p = q * 2 * half * (1 - local) + heap * local
    p[:, 2] += -0.010 * np.sin(np.pi * local[:, 0]) * (1 + np.sin(6 * th)) * np.clip((q[:, 2] + 0.5) / 0.3, 0, 1)                       # (it runs down the sides)
    p[:, 2] = np.maximum(p[:, 2], -half)
    if grow > 0:                                             # (mid: a point in its middle, in the heap's own axes; the balls are in the world's)
        rot = np.array(ob.rotation_quaternion.to_matrix(), np.float32)
        base = np.array(ob.location, np.float32)
        o = np.array(mid, np.float32)
        wp = p @ rot.T + base
        dd = wp - o
        ln = np.linalg.norm(dd, axis=1, keepdims=True)
        dd /= np.maximum(ln, 1e-6)
        to = o + dd * _skin(balls, o, dd)[:, None]
        wp = wp * (1 - grow) + to * grow
        p = (wp - base) @ rot
    me.vertices.foreach_set("co", p.astype(np.float32).ravel())
    me.update()


# ------------------------------------------------------------------ the cell in the grass
#   t: 0 a broken cube of him lies there | 0.30 it shivers and goes black | 0.40-0.95 it sags into one wet heap | 0.78-1.18 the heap lumps up, alive | 1.18 it reaches out and pulls itself along | 2.1 two eyes open on us
R0 = 0.115
EYE_OUT = 0.075
SWAP = 1.18


def cell_at(at, way, t):
    """Where its middle is: it moves in two pulls."""
    side = Vector((-way.y, way.x, 0))
    return at + way * (0.16 * ss(1.40, 1.72, t) + 0.17 * ss(1.86, 2.12, t)) + side * 0.02 * math.sin(t * 3)


def cell(E, at, way, t, eye):
    """`at`: where it lies on the grass; `way`: where it is going; eye: the lens (its eyes turn to it)."""
    r = random.Random(5)
    ob = goo(E, "goo_cell", 0.0055)
    c = cell_at(at, way, t)
    side = Vector((-way.y, way.x, 0))
    look = (eye - c).normalized()
    fl = Vector((look.x, look.y, 0)).normalized()
    soft = 1.0
    live = t >= SWAP                                         # until then the heap itself takes its shape
    alive = ss(0.28, 0.42, t)
    # the cube, shaking, sinking into what it turns into
    half = 0.085
    cube = _slump(E, "goo_cube", half)
    cube.hide_render = live
    ob.hide_render = not live
    j = alive * (1 - ss(0.40, 0.75, t))
    cube.location = c + Z * (half + 0.002) + Vector((math.sin(t * 71), math.cos(t * 83), 0)) * 0.0022 * j
    cube.rotation_quaternion = Quaternion((0, 0, 1), 0.5 + 0.03 * math.sin(t * 60) * j)
    # its body: a heap of balls that never rests
    pull = ss(1.16, 1.38, t) * (1 - ss(1.45, 1.72, t)) + ss(1.70, 1.86, t) * (1 - ss(1.92, 2.12, t))
    up = ss(1.98, 2.34, t)                                     # it lifts itself, to look
    if t > 0.7:
        ball(ob, c + Z * R0 * (0.34 + 0.05 * math.sin(t * 6)) * soft + (Z * 0.075 + fl * 0.035) * up, R0 * 0.50 * soft)
        for i in range(34):                                  # small ones all round it: a puddle with a back, never two balls
            a, q = 2.399963 * i + r.uniform(-0.3, 0.3), ((i + 0.5) / 34) ** 0.55
            ph, sp = r.uniform(0, 6), r.uniform(5, 9)
            wob = 1 + 0.13 * math.sin(t * sp + ph)
            d = (way * math.cos(a) * (1 + 0.35 * pull) + side * math.sin(a)) * R0 * 1.15 * q * wob * (1 - 0.28 * up)
            h = R0 * (0.10 + 0.62 * (1 - q) ** 0.8) * (0.85 + 0.15 * math.sin(t * sp * 0.8 + ph)) + up * 0.10 * (1 - q)
            ball(ob, c + (d + Z * h) * soft + fl * 0.045 * up * (1 - q), R0 * r.uniform(0.20, 0.31) * (1.1 - 0.35 * q) * soft)
        if not live:
            _sag(cube, half, t, ss(0.38, 0.96, t), ss(0.78, SWAP, t), list(ob.data.elements), c + Z * 0.012)
        for i in range(11):                                  # what stands on its back, feeling the air
            a, ph, tall = r.uniform(0, 2 * math.pi), r.uniform(0, 6), r.uniform(0.05, 0.13)
            d = (way * math.cos(a) + side * math.sin(a))
            g = ss(1.18 + 0.05 * i, 1.56 + 0.05 * i, t) * (0.75 + 0.25 * math.sin(t * 9 + ph))
            b = c + d * R0 * 0.62 + Z * (0.05 + 0.05 * up)
            sway = side * 0.03 * math.sin(t * 6 + ph) + way * 0.03 * math.cos(t * 5 + ph)
            strand(ob, b, b + d * 0.035 + Z * tall * 0.6 * g, b + d * 0.05 + Z * tall * g + sway, 0.020 * soft * min(1, 3 * g), 0.0075 * soft * min(1, 3 * g), n=14, thin=0.1)
    else:
        _sag(cube, half, t, ss(0.38, 0.96, t))
    # threads: out, down, hold, pull
    for i in range(9):
        a = r.uniform(-1.0, 1.0) if i < 5 else r.uniform(1.3, 5.0)
        t0 = (1.18 + 0.05 * i if i < 5 else 1.18 + 0.09 * (i - 5)) + r.uniform(0, 0.05)
        far = r.uniform(0.24, 0.36) if i < 5 else r.uniform(0.13, 0.2)
        d = way * math.cos(a) + side * math.sin(a)
        for rnd, gap in enumerate((0.0, 0.55)):
            g = ss(t0 + gap, t0 + gap + 0.24, t)
            off = ss(t0 + gap + 0.48, t0 + gap + 0.80, t) if rnd == 0 else 0.0
            if g <= 0 or off >= 1:
                continue
            root = cell_at(at, way, min(t, t0 + gap))        # it holds on to the grass where it touched it
            tip = root + d * far * (0.18 + 0.82 * g) + Z * 0.012
            tip = tip.lerp(c, off)
            mid = (c + tip) / 2 + Z * (0.12 * (1 - g) + 0.055 + 0.012 * math.sin(t * 14 + i))
            strand(ob, c + Z * 0.05 + d * 0.05, mid, tip, 0.027 * min(1, 3 * g), 0.013 * (1 - 0.25 * off) * min(1, 3 * g), n=34, thin=0.5)
            for q in range(4):                               # fingers, where it grips
                b = a + (q - 1.5) * 0.55
                e = tip + (way * math.cos(b) + side * math.sin(b)) * 0.05 * ss(t0 + gap + 0.10, t0 + gap + 0.24, t) * (1 - off)
                strand(ob, tip, (tip + e) / 2 + Z * 0.006, e, 0.010 * min(1, 3 * g), 0.0070 * min(1, 3 * g), n=9, thin=0.1)
    # two eyes: Null's
    sd = Vector((-fl.y, fl.x, 0))
    op = ss(2.10, 2.24, t) * (1 - ss(2.68, 2.86, t))      # open; never a blink; shut as we go in
    grow = 1 + 0.16 * ss(2.24, 2.75, t)
    white = _flat("goo_eye", (1.0, 0.96, 1.0), 5.0)
    for i, x in enumerate((-1, 1)):                          # they stand in its skin, always as far out: what is under them can heave
        o = _box(E, f"goo_eye_{i}", white)
        o.hide_render = op <= 0.02
        o.visible_glossy = False                             # (no white plates mirrored beside them)
        if len(o.data.materials) < 2:                        # only their fronts are lit
            o.data.materials.append(_mat())
            for f in o.data.polygons:
                f.material_index = 0 if f.normal.y > 0.5 else 1
        o.location = c + Z * (0.022 + 0.075 * up) + fl * (0.045 * up + EYE_OUT - 0.020) + sd * 0.029 * x
        o.rotation_quaternion = Quaternion(fl, math.radians(-13) * x) @ fl.to_track_quat("Y", "Z")
        o.scale = (0.0135 * grow, 0.040, 0.050 * op * grow)
    edge = (0.10 + 0.55 * (1 - ss(1.3, 2.0, t)) * (0.5 + 0.5 * math.sin(t * 7.5))) * ss(0.62, 1.12, t)
    _power(edge)
    _power(edge, "goo_check", "goo_rim")
    _power(0.15 * (1 - ss(0.30, 0.74, t)), "goo_check")
    return c


# ------------------------------------------------------------------ what hangs from his head, where his body was
def neck(E, frame, size, t, reach=1.0):
    """frame: the matrix of the bottom of his head (z down along the neck is -Z); size: metres of its radius."""
    r = random.Random(9)
    ob = goo(E, "goo_neck", size * 0.032)
    q = frame.to_quaternion()
    o = frame.translation
    for i in range(34):                                      # the torn edge
        a, d = r.uniform(0, 2 * math.pi), size * 0.70 * r.uniform(0, 1) ** 0.5
        ball(ob, o + q @ Vector((math.cos(a) * d, math.sin(a) * d, r.uniform(-0.05, 0.03) * size)), size * r.uniform(0.06, 0.13))
    for i in range(26):                                      # threads of him, none like the next: most are short
        a, d = r.uniform(0, 2 * math.pi), size * 0.72 * r.uniform(0.1, 1) ** 0.5
        ph, L = r.uniform(0, 6), size * (0.14 + 1.25 * r.uniform(0, 1) ** 3.2) * reach
        top = o + q @ Vector((math.cos(a) * d, math.sin(a) * d, 0))
        sway = Vector((math.sin(t * 1.3 + ph), math.cos(t * 1.1 + ph), 0)) * L
        mid = top - Z * L * 0.5 + sway * 0.05
        tip = top - Z * L * (1 + 0.08 * math.sin(t * 2 + ph)) + sway * 0.16
        strand(ob, top, mid, tip, size * r.uniform(0.045, 0.085), size * 0.016, n=22, thin=0.4)
        if i % 4 == 0:                                       # a drop that has let go
            f = (t * 0.22 + ph) % 1.0
            ball(ob, tip - Z * size * 1.5 * f * f, size * 0.045 * (1 - f))
    _power(0.9 + 0.3 * math.sin(t * 2.2))
    return ob
