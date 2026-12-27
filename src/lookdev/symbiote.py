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
    if kind == "goo_check":
        co, ch = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexChecker")
        ch.inputs["Scale"].default_value = 4.0
        ch.inputs["Color1"].default_value, ch.inputs["Color2"].default_value = (1, 1, 1, 1), (0, 0, 0, 1)
        off = nt.nodes.new("ShaderNodeVectorMath")
        off.inputs[1].default_value = (0.001, 0.001, 0.001)
        nt.links.new(co.outputs["Object"], off.inputs[0])
        nt.links.new(off.outputs[0], ch.inputs["Vector"])
        nt.links.new(ch.outputs["Fac"], mul.inputs[0])
    else:
        lw, pw = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMath")
        lw.inputs["Blend"].default_value = 0.35
        pw.operation = "POWER"
        pw.inputs[1].default_value = 2.5
        nt.links.new(lw.outputs["Facing"], pw.inputs[0])
        nt.links.new(pw.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], p.inputs["Emission Strength"])
    return m


def _power(v, kind="goo_wet"):
    _mat(kind).node_tree.nodes["goo_power"].inputs[1].default_value = v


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


# ------------------------------------------------------------------ the cell in the grass
#   t: 0 a broken cube of him lies there | 0.45 it shivers | 0.8 it goes soft | 1.1 it reaches out and pulls itself along | 2.0 two eyes open on us
R0 = 0.115


def cell_at(at, way, t):
    """Where its middle is: it moves in two pulls."""
    side = Vector((-way.y, way.x, 0))
    return at + way * (0.16 * ss(1.30, 1.55, t) + 0.17 * ss(1.80, 2.0, t)) + side * 0.02 * math.sin(t * 3)


def cell(E, at, way, t, eye):
    """`at`: where it lies on the grass; `way`: where it is going; eye: the lens (its eyes turn to it)."""
    r = random.Random(5)
    ob = goo(E, "goo_cell", 0.0055)
    c = cell_at(at, way, t)
    side = Vector((-way.y, way.x, 0))
    look = (eye - c).normalized()
    fl = Vector((look.x, look.y, 0)).normalized()
    soft = ss(0.62, 1.05, t)
    alive = ss(0.40, 0.55, t)
    # the cube, shaking, sinking into what it turns into
    cube = _box(E, "goo_cube", _mat("goo_check"), 0.004)
    s = 0.17 * (1 - soft)
    cube.hide_render = s < 0.012
    j = alive * (1 - soft)
    cube.scale = (s * (1 + 0.5 * soft), s * (1 + 0.5 * soft), s)
    cube.location = c + Z * (0.17 * 0.5 * (1 - soft) + 0.012) + Vector((math.sin(t * 71), math.cos(t * 83), 0)) * 0.0035 * j
    cube.rotation_quaternion = Quaternion((0, 0, 1), 0.5 + 0.05 * math.sin(t * 60) * j) @ Quaternion((1, 0, 0), 0.10)
    # its body: a heap of balls that never rests
    pull = ss(1.05, 1.25, t) * (1 - ss(1.32, 1.55, t)) + ss(1.58, 1.76, t) * (1 - ss(1.82, 2.0, t))
    up = ss(2.0, 2.3, t)                                     # it lifts itself, to look
    if soft > 0.02:
        ball(ob, c + Z * R0 * (0.34 + 0.05 * math.sin(t * 6)) * soft + (Z * 0.075 + fl * 0.035) * up, R0 * 0.50 * soft)
        for i in range(34):                                  # small ones all round it: a puddle with a back, never two balls
            a, q = 2.399963 * i + r.uniform(-0.3, 0.3), ((i + 0.5) / 34) ** 0.55
            ph, sp = r.uniform(0, 6), r.uniform(5, 9)
            wob = 1 + 0.13 * math.sin(t * sp + ph)
            d = (way * math.cos(a) * (1 + 0.35 * pull) + side * math.sin(a)) * R0 * 1.15 * q * wob * (1 - 0.28 * up)
            h = R0 * (0.10 + 0.62 * (1 - q) ** 0.8) * (0.85 + 0.15 * math.sin(t * sp * 0.8 + ph)) + up * 0.10 * (1 - q)
            ball(ob, c + (d + Z * h) * soft + fl * 0.045 * up * (1 - q), R0 * r.uniform(0.20, 0.31) * (1.1 - 0.35 * q) * soft)
        for i in range(11):                                  # what stands on its back, feeling the air
            a, ph, tall = r.uniform(0, 2 * math.pi), r.uniform(0, 6), r.uniform(0.05, 0.13)
            d = (way * math.cos(a) + side * math.sin(a))
            g = ss(1.0 + 0.05 * i, 1.35 + 0.05 * i, t) * (0.75 + 0.25 * math.sin(t * 9 + ph))
            b = c + d * R0 * 0.62 + Z * (0.05 + 0.05 * up)
            sway = side * 0.03 * math.sin(t * 6 + ph) + way * 0.03 * math.cos(t * 5 + ph)
            strand(ob, b, b + d * 0.035 + Z * tall * 0.6 * g, b + d * 0.05 + Z * tall * g + sway, 0.020 * soft, 0.0045 * soft, n=8, thin=0.2)
    # threads: out, down, hold, pull
    for i in range(9):
        a = r.uniform(-1.0, 1.0) if i < 5 else r.uniform(1.3, 5.0)
        t0 = (1.02 + 0.07 * i if i < 5 else 0.85 + 0.12 * (i - 5)) + r.uniform(0, 0.05)
        far = r.uniform(0.24, 0.36) if i < 5 else r.uniform(0.13, 0.2)
        d = way * math.cos(a) + side * math.sin(a)
        for rnd, gap in enumerate((0.0, 0.55)):
            g = ss(t0 + gap, t0 + gap + 0.16, t)
            off = ss(t0 + gap + 0.52, t0 + gap + 0.66, t) if rnd == 0 else 0.0
            if g <= 0 or off >= 1:
                continue
            root = cell_at(at, way, min(t, t0 + gap))        # it holds on to the grass where it touched it
            tip = root + d * far * (0.3 + 0.7 * g) * (1 - 0.0 * off) + Z * 0.012
            tip = tip.lerp(c, off)
            mid = (c + tip) / 2 + Z * (0.12 * (1 - g) + 0.055 + 0.012 * math.sin(t * 14 + i))
            strand(ob, c + Z * 0.05 + d * 0.05, mid, tip, 0.027, 0.013 * (1 - 0.5 * off), n=34, thin=0.5)
            for q in range(4):                               # fingers, where it grips
                b = a + (q - 1.5) * 0.55
                e = tip + (way * math.cos(b) + side * math.sin(b)) * 0.05 * ss(t0 + gap + 0.10, t0 + gap + 0.24, t) * (1 - off)
                strand(ob, tip, (tip + e) / 2 + Z * 0.006, e, 0.009, 0.005, n=5, thin=0.2)
    # two eyes: Null's
    sd = Vector((-fl.y, fl.x, 0))
    op = ss(2.12, 2.20, t) * (1 - (0.95 if 2.40 < t < 2.46 else 0)) * (1 - ss(2.66, 2.74, t))
    white = _flat("goo_eye", (1.0, 0.96, 1.0), 5.0)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for i, x in enumerate((-1, 1)):
        o = _box(E, f"goo_eye_{i}", white)
        o.hide_render = op <= 0.02
        if o.hide_render:
            continue
        a = c + Z * 0.110 + fl * 0.045 + sd * 0.029 * x
        hit, loc, *_ = E.sc.ray_cast(dg, a + fl * 0.30, -fl, distance=0.45)
        p = loc if hit and (loc - a).length < 0.2 else a + fl * 0.09
        o.location = p + fl * 0.001
        o.rotation_quaternion = Quaternion(fl, math.radians(-13) * x) @ fl.to_track_quat("Y", "Z")
        o.scale = (0.0135, 0.010, 0.050 * op)
    _power(0.10 + 0.9 * alive * (1 - ss(1.3, 2.0, t)) * max(0.0, math.sin(t * 7.5)) ** 2)
    _power(0.20 * (1 - soft) * (1 if not alive or r.random() < 2 and math.sin(t * 90) > -0.3 else 0.1), "goo_check")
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
