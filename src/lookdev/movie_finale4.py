"""The movie's FINALE 4/5 (16:9): parts 10-12 (the last cell, "I am a Roblox player.", the leap, "NOOB!", "Now I can
bring everything back to normal.", the world restored) re-staged on the creator's 9-shot blueprint of 2026-12-01
(story/movie/finale4_blueprint_2026-12-01.md), on the chapter sound (movie/finale4, tools/movie_finale4_join.py).
Shot list: story/movie/finale4_shots.md.

One scene: 3/5's (movie_finale3.build: the island at twilight, the sky's one gradient, the abyss fog, the matte heads),
Null gone (fallen into the abyss at the end of 3/5), with
  - the three of them at the splintered edge of the stub where 3/5 left them (Patch beside Steve's shoulder);
  - the last cell: ONE glass cube (0.55 m) with the Noob's own head inside it (his face, softly sad, at peace on the
    embrace), a warm point light in it (not seen in glossy rays: no white blob on the head), faint magenta static
    rising off it; it rises out of the abyss where Null fell and hovers a jump away;
  - the leap: a nod, 4 frames of crouch, the push, outward linear and a real ballistic height (g = 9.81), the world
    easing into slow motion as he clears the ledge (no hang: he never stops moving);
  - Steve's dive: flat on his stomach on the planks, his right arm straight down over the edge;
  - the catch: the cube attached in front of his chest from the catch frame on, his arms forward and in, hands on its
    outer bars; the fall on his back into the abyss fog; the light growing from the cube into a white-out;
  - the world restored (the upgrade episode's world, part 12's rising wave) far below everything: a bright morning sky,
    the rising band rimmed in emissive gold (no open block side ever seen black), no vignette; Steve alone in the
    clearing with Patch, ~150 cherry petals drifting.

    python src/lookdev/movie_finale4.py TIMELINE VOICE TEX ASSETS OUT [--shard k/n] [--res 1080] [--samples 32]
        [--times 0.4,2.6] [--list]
"""
import argparse
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import prims                                                    # noqa: E402
from ep10_entrance import FPS, lerp, ss                          # noqa: E402

G = 9.81
# the chapter's clock (the creator's blueprint); align() reads the timeline's beats
T = {"s1": 0.0, "s2": 6.0, "noob_remember": 8.0, "noob_remember_end": 9.42, "noob_player": 9.82,
     "noob_player_end": 11.49, "s3": 12.5, "steve_dont": 12.9, "steve_dont_end": 15.37, "s4": 16.5, "push": 17.75,
     "s5": 20.5, "steve_noob": 21.0, "steve_noob_end": 22.68, "s6": 24.0, "catch": 25.6, "s7": 28.5,
     "noob_normal": 29.4, "noob_normal_end": 32.5, "smile": 33.0, "s8": 36.5, "s9": 47.5, "end": 52.0,
     "length": 52.4}

# where they stand: 3/5's shot 12 (walked up to the splintered edge), facing the abyss at -x
POS = {"S": Vector((3.3, -26.7, 11.0)), "N": Vector((3.65, -27.75, 11.0))}
CUBE = 0.55                                  # the cell's size (m): it fits between his arms
CUBE_IN_FRONT = 0.32                         # its centre in front of his chest (m)
WORLD_AT = Vector((0.0, 0.0, -1500.0))       # the world that comes back: its own place, far under everything
CLEAR = Vector((0.0, -12.0, 0.0))            # the clearing (where the portal stood), relative to WORLD_AT
SLOW = 0.22                                  # the world's speed once he has cleared the ledge
CANYON_X = -0.85                             # the chasm's centre line at the bridge (island.chasm(-27))


def lin(c):
    return (*(((v / 255 + 0.055) / 1.055) ** 2.4 for v in c), 1)


def hexc(h):
    h = h.lstrip("#")
    return lin(tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)))


# ------------------------------------------------------------------ shots
def shots():
    return [("S1", T["s2"]), ("S2", T["s3"]), ("S3", T["s4"]), ("S4", T["s5"]), ("S5", T["s6"]), ("S6", T["s7"]),
            ("S7", T["s8"]), ("S8", T["s9"]), ("S9", 1e9)]


def which(t):
    t0 = -1.0
    for name, t1 in shots():
        if t < t1:
            return name, t0, t1
        t0 = t1
    return "S9", t0, 1e9


# ------------------------------------------------------------------ the leap's clock and path
def rate(t):
    """The world's speed: real time through the push, easing into slow motion as he clears the ledge, slower still
    once he holds the cell (the serene fall)."""
    r = lerp(1.0, SLOW, ss(T["push"] + 0.42, T["push"] + 0.95, t))
    r = lerp(r, 0.12, ss(T["s5"] + 1.0, T["s6"] + 0.3, t))   # he glides the last metres to the cube
    return lerp(r, 0.1, ss(T["catch"] + 0.5, T["s7"] + 0.5, t))


def tau(t, n=120):
    """Story seconds since the push (the integral of rate)."""
    if t <= T["push"]:
        return 0.0
    a, b = T["push"], min(t, T["push"] + 0.95)
    xs = np.linspace(a, b, n)
    v = np.trapezoid([rate(x) for x in xs], xs) if b > a else 0.0
    if t > b:
        xs = np.linspace(b, t, max(2, int((t - b) * 12)))
        v += np.trapezoid([rate(x) for x in xs], xs)
    return float(v)


V_OUT = 4.5 / (20 / FPS)                    # outward: 4.5 m clear in frames 5-24 (linear)
V_UP = math.sqrt(2 * G * 0.85)              # up: a +0.85 m peak


def out_dist(tt):
    """Outward: linear (4.5 m over frames 5-24's pace), then gliding to a stop over the chasm's centre (the chasm is
    only ~10 m wide: he falls down its middle, never into the far wall)."""
    total = E_LAUNCH_X[0] - CANYON_X
    a = 0.6
    if tt <= a:
        return V_OUT * tt
    k = (total - V_OUT * a) / V_OUT
    return V_OUT * a + V_OUT * k * (1 - math.exp(-(tt - a) / k))


E_LAUNCH_X = [3.65]


def _on_back():
    """Falling backward (tipped back from facing -x): his head toward +x and a little low, his front (torso -y) up,
    turned 25 deg toward -y (the camera's side)."""
    from mathutils import Matrix
    head = Vector((math.cos(math.radians(14)), 0.0, -math.sin(math.radians(14))))
    up = Vector((0.0, -math.sin(math.radians(25)), math.cos(math.radians(25))))
    front = (up - head * up.dot(head)).normalized()
    side = (-front).cross(head).normalized()                 # torso x = y_axis x z_axis, with y = -front, z = head
    return Matrix((side, -front, head)).transposed().to_quaternion()


ON_BACK = None


def noob_path(E, tt):
    """His centre (root) at story time tt after the push: out (-x) to the chasm's centre, ballistic up and down."""
    p0 = E.launch
    return p0 + Vector((-out_dist(tt), -0.15 * min(tt, 1.0), V_UP * tt - 0.5 * G * tt * tt))


def noob_vel(tt):
    return Vector((-V_OUT, -0.15, V_UP - G * tt))


# ------------------------------------------------------------------ the build
def build(tl, tex_dir, assets, res, samples):
    global ON_BACK
    ON_BACK = _on_back()
    import movie_finale3 as F3
    E = F3.build(tl, tex_dir, assets, res, samples)
    E.F3 = F3
    sc = E.sc
    # Null is gone (3/5: his head sank into the abyss); everything of 3/5's effects hidden
    E.X.root.location = (0, 0, -3000.0)
    E.X.root.scale = (0.001,) * 3
    E.X.glow.hide_render = True
    for nm in ("cone", "sheet", "scan_line", "scan_light", "tear2", "tear_glint2", "shock", "crack"):
        ob = getattr(E, nm, None)
        if ob is not None and hasattr(ob, "hide_render"):
            ob.hide_render = True
    for lst in ("debris", "swarm"):
        for it in getattr(E, lst, []) or []:
            ob = it[0] if isinstance(it, (tuple, list)) else it
            if hasattr(ob, "hide_render"):
                ob.hide_render = True
    flash = getattr(E, "flash", None)
    if flash is not None and hasattr(flash, "hide_render"):
        flash.hide_render = True
    _cell(E)
    _static(E)
    _restored_world(E, assets)
    _petals(E)
    _motes(E)
    _smooth_heads(E)
    _head_fix(E)
    # where he launches from: his standing spot at the edge
    E.launch = POS["N"].copy()
    # the cube: hovering a jump away, out and a little below (shots 1-3), drifting to where his arc meets it
    E.hover = Vector((CANYON_X, POS["N"].y - 0.25, POS["N"].z - 3.0))
    tc = tau(T["catch"])
    E.catch_tau = tc
    E.meet = noob_path(E, tc)                    # his root at the catch; the cube meets his chest there
    return E


def _cell(E):
    import bmesh
    P7 = E.P7
    col = bpy.data.collections.new("last_cell")
    E.sc.collection.children.link(col)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new()
    h = CUBE / 2
    vs = [bm.verts.new((dx * h, dy * h, dz * h)) for dx, dy, dz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                                                                    (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        fc = bm.faces.new([vs[i] for i in f])
        for lp, uv in zip(fc.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lp[uvl].uv = uv
    me = bpy.data.meshes.new("last_cell")
    bm.to_mesh(me)
    bm.free()
    m = P7._cell_material()
    m.name = "last_cell"
    for n in m.node_tree.nodes:
        if n.type == "EMISSION":                  # its edges: a warm golden-white core light now
            n.inputs["Color"].default_value = hexc("#FFE9B8")
            n.inputs["Strength"].default_value = 2.6
            E.cell_em = n
    me.materials.append(m)
    E.cell = bpy.data.objects.new("last_cell", me)
    col.objects.link(E.cell)
    E.cell.rotation_mode = "QUATERNION"
    E.cell_head = bpy.data.objects.new("last_cell_head", None)
    E.cell_head.instance_type = "COLLECTION"
    E.cell_head.instance_collection = E.styles[0]
    E.cell_head.rotation_mode = "QUATERNION"
    k = E.style_scale[0] * CUBE * 0.92
    E.cell_head.scale = (k, k, k)
    col.objects.link(E.cell_head)
    E.cell_face = E.style_faces[0]
    L = bpy.data.lights.new("last_cell_glow", "POINT")
    L.energy = 5.0
    L.color = tuple(hexc("#FFF6D6")[:3])
    L.shadow_soft_size = 0.2
    E.cell_glow = bpy.data.objects.new("last_cell_glow", L)
    col.objects.link(E.cell_glow)
    E.cell_glow.visible_glossy = False             # the head's top never mirrors it (the published white blob)
    E.cell_glow.visible_camera = False
    # the white-out's star: a soft emissive sphere growing from the cube
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=32, ring_count=16, location=(0, 0, -900))
    E.star = bpy.context.active_object
    E.star.name = "cell_star"
    ms = bpy.data.materials.new("cell_star")
    ms.use_nodes = True
    nt = ms.node_tree
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hexc("#FFF6D6")
    em.inputs["Strength"].default_value = 30.0
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    E.star.data.materials.append(ms)
    E.star.visible_shadow = False
    E.star.hide_render = True


def _smooth_heads(E):
    """One smooth head: the crown's rings were spread evenly by height, so its rounding ended in a hard step (a lid) seen
    from above; and the face plate's free edge threw a thin shadow down the side of the head (a crack). The rounding gets
    even rings, and the plate's edges sink into the head, both with the normals of the true shape."""
    import bmesh
    from noob import HEAD_W, HEAD_H, _classic_r
    R, H, rc = HEAD_W / 2, HEAD_H, 0.3
    cap = [rc * (1 - math.cos(math.pi / 2 * i / 14)) for i in range(15)]
    zs = cap + [rc + (H - 2 * rc) * i / 14 for i in range(1, 14)] + [H - z for z in reversed(cap)]
    seg = 72
    heads = [E.N.head_mesh] + [o for o in E.styles[0].all_objects if o.type == "MESH" and o.name.endswith("_head_mesh")]
    bm = bmesh.new()
    rows = [[bm.verts.new((_classic_r(z) * math.cos(2 * math.pi * i / seg), _classic_r(z) * math.sin(2 * math.pi * i / seg), z))
             for i in range(seg)] for z in zs]
    for a, b in zip(rows, rows[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    for f in bm.faces:
        f.smooth = True
    for ob in heads:
        me = bpy.data.meshes.new(ob.data.name + "_smooth")
        bm.to_mesh(me)
        for m in ob.data.materials:
            me.materials.append(m)
        ob.data = me
    bm.free()

    def normal(x, y, z):
        k = (z - (H - rc)) / rc if z > H - rc else (z - rc) / rc if z < rc else 0.0
        k = max(-1.0, min(1.0, k))
        d = math.hypot(x, y) or 1.0
        s = math.sqrt(1 - k * k)
        return (x / d * s, y / d * s, k)
    for me in {o.data for o in (E.N.face, E.style_faces[0])}:
        n = 24                                               # noob._plate's grid: column i across, row j up
        assert len(me.vertices) == (n + 1) ** 2
        nn = []
        for k, v in enumerate(me.vertices):
            i, j = divmod(k, n + 1)
            nn.append(normal(*v.co))
            sink = 0.012 if i in (0, n) else 0.0
            sink = max(sink, 0.02 * max(0, j - 18), 0.02 * max(0, 3 - j))     # above the eyes and under the mouth: under the skin
            if sink:
                v.co = v.co - Vector(nn[-1]) * sink
        me.normals_split_custom_set_from_vertices(nn)
        me.update()
    for o in (E.N.face, E.style_faces[0]):                   # a painted face, not a sheet: it throws no shadow on the head under it
        o.visible_shadow = o.visible_diffuse = False


def _head_fix(E):
    """The blueprint's head fix (4C), v2: the Noob's head and face one smooth matte yellow (the skin-pixel squares
    were still read as blocky shading), the face plate's skin as matte as the head, the eyes' mirror dimmed and
    softened (Roughness 0.08: no sticker reflections of the obby's neon pillars). The live Noob and the cell's head."""
    flat = (0.807, 0.527, 0.021)
    srgb = [1.055 * c ** (1 / 2.4) - 0.055 for c in flat]
    img = bpy.data.images.new("noob_skin_flat", 8, 8)
    img.pixels = [v for _ in range(64) for v in (*srgb, 1.0)]
    heads = [E.N.head_mesh] + [o for o in E.styles[0].all_objects if o.type == "MESH" and "head" in o.name]
    for ob in heads:
        for sl in ob.material_slots:
            m = sl.material
            b = m.node_tree.nodes.get("Principled BSDF") if m and m.node_tree else None
            if b is None:
                continue
            for ln in list(b.inputs["Base Color"].links):
                m.node_tree.links.remove(ln)
            b.inputs["Base Color"].default_value = (*flat, 1)
            b.inputs["Roughness"].default_value = 0.6
            b.inputs["Specular IOR Level"].default_value = 0.25
            if "Coat Weight" in b.inputs:
                b.inputs["Coat Weight"].default_value = 0.0
    faces = [E.N.face, E.style_faces[0]]
    done = set()
    for ob in faces:
        for sl in ob.material_slots:
            m = sl.material
            if not m or not m.node_tree or m.name in done:
                continue
            done.add(m.name)
            nt = m.node_tree
            for n in nt.nodes:
                if n.type == "TEX_IMAGE" and n.image is not None and "_skin" in n.image.name:   # (the live Noob's and the cell head's)
                    n.image = img
                if n.type == "BSDF_GLOSSY":                  # the pupils' mirror: dim, a touch soft
                    n.inputs["Color"].default_value = (0.13, 0.125, 0.15, 1)
                    n.inputs["Roughness"].default_value = 0.08
            b = nt.nodes.get("Principled BSDF")
            if b is None:
                continue
            for nm, a0, a1, b0, b1 in (("Roughness", 0.01, 0.32, 0.08, 0.6), ("Specular IOR Level", 0.5, 1.0, 0.25, 0.45)):
                inp = b.inputs[nm]
                if not inp.is_linked:
                    inp.default_value = b1 if nm == "Roughness" else b0
                    continue
                src = inp.links[0].from_socket
                mr = nt.nodes.new("ShaderNodeMapRange")       # skin -> matte as the head; the eyes stay smooth
                mr.clamp = True
                mr.inputs["From Min"].default_value = a0
                mr.inputs["From Max"].default_value = a1
                mr.inputs["To Min"].default_value = b0 if nm == "Roughness" else b0
                mr.inputs["To Max"].default_value = b1
                if nm == "Specular IOR Level":               # skin (0.5) -> 0.25, eyes (1.0) -> 0.45
                    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.25, 0.45
                nt.links.new(src, mr.inputs["Value"])
                nt.links.new(mr.outputs["Result"], inp)


def _motes(E):
    """Shot 7's upward rush: small dim lilac motes and wisps streaming up past him as he falls (the fall reads)."""
    m = bpy.data.materials.new("fall_mote")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hexc("#B89BE8")
    em.inputs["Strength"].default_value = 1.4
    # a wisp, not a dash of rain: bright in its middle, gone at its ends and sides
    co = nt.nodes.new("ShaderNodeTexCoord")
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHERSTEP"
    for k, v in (("From Min", 0.5), ("From Max", 0.0), ("To Min", 0.0), ("To Max", 0.6)):
        mr.inputs[k].default_value = v
    tr, mx = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(co.outputs["Object"], ln.inputs[0])
    nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    rng = random.Random(9)
    E.motes = []
    for i in range(70):
        ob = prims.plane(1.0, (0, 0, -900))
        ob.name = f"fall_mote_{i}"
        ob.data.materials.append(m)
        ob.visible_shadow = False
        E.motes.append((ob, rng.uniform(-3.2, 3.2), rng.uniform(-3.2, 3.2), rng.uniform(0, 1), rng.uniform(0.012, 0.035),
                        rng.uniform(0.7, 1.3)))


def _static(E):
    """Faint magenta static leaking up off the cell: small flickering glitch squares rising and fading."""
    m = bpy.data.materials.new("cell_static")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hexc("#FF33CC")
    em.inputs["Strength"].default_value = 3.0
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    rng = random.Random(4)
    E.static = []
    for i in range(22):
        ob = prims.plane(1.0, (0, 0, -900))
        ob.name = f"cell_static_{i}"
        ob.data.materials.append(m)
        ob.visible_shadow = False
        E.static.append((ob, rng.uniform(0, 1), rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35),
                         rng.uniform(0.02, 0.06), rng.uniform(0.6, 1.2)))


def _restored_world(E, assets):
    """The world that comes back (part 12's: the upgrade episode's world with its rising wave), far under everything,
    under a bright golden-morning sky."""
    import ep10_p12_normal as P12
    from world import build_world, set_sky, set_sun
    sc = E.sc
    island_world = sc.world
    before = set(bpy.data.objects)
    cfg = {"seed": 7, "sun": (140, 22), "flat_box": [-7, 7, -40, 6], "plant_clear_box": [-4.5, 4.5, -42, 4],
           "particles": False, "near": (-70, 70, -100, 105)}   # (v1: the near terrain's edge at y -40, in shadow,
                                                               # was the black line across the grass)
    E.W = W = build_world(sc, assets, cfg)
    E.world_objs = [o for o in bpy.data.objects if o not in before and o.parent is None]
    for o in E.world_objs:
        o.location = o.location + WORLD_AT
    _void_fx(W)
    E.morning_world = sc.world
    sc.world = island_world
    set_sky(W, {"glow": (255, 228, 196), "power": 7.0, "horizon": (255, 226, 192), "mid": (160, 200, 255),
                "zenith": (125, 184, 255), "fill": 1.15, "fill_col": (190, 212, 245)})
    set_sun(W, 140, 22, 6.0, (1.0, 0.82, 0.58))
    W.sun.hide_render = True
    E.wave_ring = P12._ring(sc)
    E.wave_ring.visible_shadow = False
    rb = E.wave_ring.active_material.node_tree.nodes["Principled BSDF"]
    rb.inputs["Emission Color"].default_value = hexc("#FFC158")
    rb.inputs["Emission Strength"].default_value = 3.0
    E.wave_ring.visible_diffuse = False


def _void_fx(W):
    """Part 12's rising wave (inside R the world stands whole; a band Wd wide rises into place; outside nothing), with
    the band's progress stored on the faces (`restore_f`) so every block still rising glows gold at its rim: no open
    block side is ever seen black (the published 0:28 edge)."""
    g = bpy.data.node_groups.new("restore_fx", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    for nme in ("R", "Wd", "Cx", "Cy", "veg"):
        g.interface.new_socket(nme, in_out="INPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd, L = g.nodes, g.links.new
    gi, go = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")

    def m_(op, a, b=None):
        n = nd.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = float(v)
            else:
                L(v, n.inputs[i])
        return n.outputs[0]
    pos = nd.new("GeometryNodeInputPosition").outputs[0]
    sep = nd.new("ShaderNodeSeparateXYZ")
    L(pos, sep.inputs[0])
    X, Y, Z = sep.outputs[0], sep.outputs[1], sep.outputs[2]
    ta = nd.new("GeometryNodeInputNamedAttribute")
    ta.data_type = "FLOAT"
    ta.inputs["Name"].default_value = "top"
    top = ta.outputs["Attribute"]
    bx = m_("ADD", m_("FLOOR", m_("SUBTRACT", X, 0.001)), 0.5)
    by = m_("ADD", m_("FLOOR", m_("SUBTRACT", Y, 0.001)), 0.5)
    dx = m_("SUBTRACT", bx, gi.outputs["Cx"])
    dy = m_("SUBTRACT", by, gi.outputs["Cy"])
    d = m_("SQRT", m_("ADD", m_("MULTIPLY", dx, dx), m_("MULTIPLY", dy, dy)))
    f = m_("DIVIDE", m_("SUBTRACT", gi.outputs["R"], d), m_("MAXIMUM", gi.outputs["Wd"], 0.01))
    f = m_("MINIMUM", m_("MAXIMUM", f, 0.0), 1.0)
    f = m_("MULTIPLY", m_("MULTIPLY", f, f), m_("SUBTRACT", 3.0, m_("MULTIPLY", f, 2.0)))
    lift = m_("ADD", top, 6.0)
    skirt = m_("MULTIPLY", m_("LESS_THAN", Z, m_("SUBTRACT", top, 0.05)), 9.0)       # a rising block's sides reach further down: never a slot into the dark between two of them
    z_terr = m_("SUBTRACT", Z, m_("MULTIPLY", m_("ADD", lift, skirt), m_("SUBTRACT", 1.0, f)))
    z_veg = m_("SUBTRACT", Z, m_("MULTIPLY", m_("MULTIPLY", gi.outputs["veg"], 14.0), m_("SUBTRACT", 1.0, f)))    # trees come up out of the ground, whole
    vw = m_("GREATER_THAN", gi.outputs["veg"], 0.0)
    z_new = m_("ADD", m_("MULTIPLY", z_terr, m_("SUBTRACT", 1.0, vw)), m_("MULTIPLY", z_veg, vw))
    com = nd.new("ShaderNodeCombineXYZ")
    # a tree still coming up slides inside the ground, its sides in the very plane of the blocks' sides: two faces in one place
    # are black. So it stands 4 mm further in until it has settled
    inn = m_("MULTIPLY", m_("MULTIPLY", vw, m_("LESS_THAN", f, 0.99999)), 0.004)
    L(m_("ADD", X, m_("MULTIPLY", inn, m_("SIGN", dx))), com.inputs[0])
    L(m_("ADD", Y, m_("MULTIPLY", inn, m_("SIGN", dy))), com.inputs[1])
    L(z_new, com.inputs[2])
    cap = nd.new("GeometryNodeCaptureAttribute")
    cap.domain = "FACE"
    L(gi.outputs["Geometry"], cap.inputs["Geometry"])
    try:
        cap.capture_items.new("FLOAT", "gone")
        cap.capture_items.new("FLOAT", "prog")
    except Exception:
        pass
    L(m_("LESS_THAN", f, 0.004), cap.inputs["gone"])            # linked by name (Blender 5's Capture trap)
    L(f, cap.inputs["prog"])
    sp = nd.new("GeometryNodeSetPosition")
    L(cap.outputs["Geometry"], sp.inputs["Geometry"])
    L(com.outputs[0], sp.inputs["Position"])
    st = nd.new("GeometryNodeStoreNamedAttribute")
    st.data_type = "FLOAT"
    st.domain = "FACE"
    st.inputs["Name"].default_value = "restore_f"
    L(sp.outputs[0], st.inputs["Geometry"])
    pr = cap.outputs["prog"]                                 # (what grows only shimmers; the ground burns)
    L(m_("ADD", m_("MULTIPLY", pr, m_("SUBTRACT", 1.0, vw)), m_("MULTIPLY", m_("ADD", 0.93, m_("MULTIPLY", pr, 0.07)), vw)), st.inputs["Value"])
    dg = nd.new("GeometryNodeDeleteGeometry")
    dg.domain = "FACE"
    L(st.outputs[0], dg.inputs["Geometry"])
    L(cap.outputs["gone"], dg.inputs["Selection"])
    L(dg.outputs[0], go.inputs[0])
    ids = {it.name: it.identifier for it in g.interface.items_tree if it.item_type == "SOCKET" and it.in_out == "INPUT"}
    W.vfx = []
    for ob, veg in ((W.terrain, 0), (W.logs, 1), (W.leaves, 1), (W.far, 0), (W.plants, 0.12)):
        md = ob.modifiers.new("restore_fx", "NODES")
        md.node_group = g
        W.vfx.append((ob, md, veg))
    W.vfx_ids = ids
    # the rim: every material of the rising world glows gold where its block is still rising (restore_f < 1)
    done = set()
    W.vfx_soil = []
    for ob, md, veg in W.vfx:
        for slot in ob.material_slots:
            m = slot.material
            if not m or m.name in done or not m.use_nodes:
                continue
            done.add(m.name)
            nt = m.node_tree
            b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b is None or b.inputs["Emission Strength"].is_linked:
                continue
            at = nt.nodes.new("ShaderNodeAttribute")
            at.attribute_type = "GEOMETRY"
            at.attribute_name = "restore_f"
            mr = nt.nodes.new("ShaderNodeMapRange")              # 0.004..0.97 rising: rim 1.5 -> 0 as it settles (4.0 burned to flat white)
            mr.clamp = True
            mr.inputs["From Min"].default_value = 0.5
            mr.inputs["From Max"].default_value = 0.985
            mr.inputs["To Min"].default_value = 1.5
            mr.inputs["To Max"].default_value = 0.0
            nt.links.new(at.outputs["Fac"], mr.inputs["Value"])
            gt = nt.nodes.new("ShaderNodeMath")                  # nothing where the attribute is absent (0 = no data)
            gt.operation = "GREATER_THAN"
            gt.inputs[1].default_value = 0.001
            nt.links.new(at.outputs["Fac"], gt.inputs[0])
            mul = nt.nodes.new("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            nt.links.new(mr.outputs["Result"], mul.inputs[0])
            nt.links.new(gt.outputs[0], mul.inputs[1])
            b.inputs["Emission Color"].default_value = hexc("#FFB748")
            nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
            if veg or not any(k in m.name.lower() for k in ("grass_top", "grass_side", "grass_block", "dirt", "stone", "sand", "gravel")) or "leaves" in m.name.lower():
                continue
            geo = nt.nodes.new("ShaderNodeNewGeometry")          # seen from inside, through a gap between two rising blocks: earth, not black
            use = nt.nodes.new("ShaderNodeValue")
            use.outputs[0].default_value = 0.0
            W.vfx_soil.append(use)
            bk = nt.nodes.new("ShaderNodeMath")
            bk.operation = "MULTIPLY"
            nt.links.new(geo.outputs["Backfacing"], bk.inputs[0])
            nt.links.new(use.outputs[0], bk.inputs[1])
            ce, me_, out = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeMixShader"), next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
            ce.inputs["Color"].default_value = hexc("#5E3F2A")
            ce.inputs["Strength"].default_value = 0.8
            was = out.inputs["Surface"].links[0].from_socket
            nt.links.new(bk.outputs[0], me_.inputs[0])
            nt.links.new(was, me_.inputs[1])
            nt.links.new(ce.outputs[0], me_.inputs[2])
            nt.links.new(me_.outputs[0], out.inputs["Surface"])


def void_fx_set(W, R, Wd, cx, cy, lag=0.0):
    """lag: how far behind the ground the trees and the grass come (m)."""
    now = (float(R), float(Wd), float(cx), float(cy), float(lag))
    if getattr(W, "vfx_now", None) == now:                   # unchanged: the big world is not rebuilt every frame
        return
    W.vfx_now = now
    for n in W.vfx_soil:                                     # (only while the ground rises)
        n.outputs[0].default_value = 1.0 if 0 < R < 1e4 else 0.0
    for ob, md, veg in W.vfx:
        ins = md.properties.inputs if hasattr(md, "properties") else None
        for k, v in (("R", max(0.0, R - lag) if veg else R), ("Wd", Wd), ("Cx", cx), ("Cy", cy), ("veg", veg)):
            ident = W.vfx_ids[k]
            if ins is not None:
                getattr(ins, ident).value = float(v)
            else:
                md[ident] = float(v)
        ob.update_tag()


def _petals(E):
    m = bpy.data.materials.new("petal")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexc("#F6B6D2")
    b.inputs["Roughness"].default_value = 0.7
    try:
        b.inputs["Subsurface Weight"].default_value = 0.0
        b.inputs["Transmission Weight"].default_value = 0.0
    except Exception:
        pass
    b.inputs["Emission Color"].default_value = hexc("#F6B6D2")
    b.inputs["Emission Strength"].default_value = 0.15
    rng = random.Random(21)
    E.petals = []
    for i in range(150):
        ob = prims.plane(0.09, (0, 0, -900))
        ob.name = f"petal_{i}"
        ob.data.materials.append(m)
        ob.visible_shadow = False
        E.petals.append((ob, Vector((rng.uniform(-9, 9), rng.uniform(-9, 9), rng.uniform(0.3, 5.5))),
                         rng.uniform(0, 6.28), rng.uniform(0.35, 0.8), rng.uniform(0.2, 0.45)))


# ------------------------------------------------------------------ per frame
def set_hidden(ob, h):
    """Only when it changes: Blender rebuilds the whole scene's relations on every write of hide_render."""
    if ob.hide_render != bool(h):
        ob.hide_render = bool(h)


def apply(E, t, shot=None):
    shot = shot or which(t)[0]
    F3, P7 = E.F3, E.P7
    world = shot in ("S8", "S9")
    for o in E.soul_lights:                                  # (Null's inner world stays off)
        set_hidden(o, True)
    set_hidden(E.I.void, True)
    w = E.morning_world if world else E.island_world
    if E.sc.world != w:
        E.sc.world = w
    set_hidden(E.I.sun, world)
    set_hidden(E.W.sun, not world)
    set_hidden(E.key, world)
    abyss = shot in ("S1", "S5", "S6", "S7") or shot == "S4"
    set_hidden(E.fog, not abyss)
    dens = 0.010
    if shot == "S1":                                        # out of 3/5's last mist: thick, clearing as we rise
        dens = lerp(0.058, 0.012, ss(0.0, 3.5, t))
    if shot == "S7":
        dens = lerp(0.012, 0.03, ss(T["s7"], T["s8"], t))
    E.sc.cycles.blur_glossy = 0.0
    cast(E, t, shot)
    fx = E.st["fx"]
    E.fog_mat.inputs["Density"].default_value = dens if fx["fog"] is None else fx["fog"]
    # fog in front of a close face speckles the denoiser's colour guide, and it keeps the specks as dirt on the skin
    E.sc.cycles.denoising_input_passes = "RGB" if shot in ("S6", "S7") else "RGB_ALBEDO_NORMAL"
    cell(E, t, shot)
    restore(E, t, shot)
    look = camera(E, t, shot)
    c = card(shot)
    if c is not None and hasattr(c, "camera"):               # the card's own camera, on the measured stage
        from movie_finale2 import set_cam
        set_cam(E, **c.camera(E.st, t, helper(E)))
        E.sc.render.motion_blur_shutter = E.st["fx"]["shutter"]
    bpy.context.view_layer.update()                          # (what follows is measured from where the camera is now)
    look.update(E.st["look"])
    white_xy(E, look)
    lamps(E, E.st["lamps"])
    debris(E, t, fx["debris"])
    motes(E, t, shot)
    bpy.context.view_layer.update()
    if not world:                                           # the key rides with the camera (as parts 7-9 did)
        cl = E.cam.matrix_world.translation
        fwd = E.cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
        E.key.location = cl + Vector((0.4, 0.0, 1.2))
        E.key.rotation_euler = (cl + fwd * 5.0 - E.key.location).to_track_quat("-Z", "Y").to_euler()
        if not hasattr(E, "key_w"):
            E.key_w = E.key.data.energy
        E.key.data.energy = E.key_w * fx["key"]
    return look


def white_xy(E, look):
    """Where the cube is in the picture (the white-out grows from it)."""
    if "glow" in look:
        from bpy_extras.object_utils import world_to_camera_view
        sp = world_to_camera_view(E.sc, E.cam, E.cell.location)
        look["glow_xy"] = (float(sp.x), float(sp.y))


# ---- the shot cards (src/lookdev/f4cards/s1.py ... s8.py): one small file per shot, see f4cards/README.md
CARDS = {}
CARD_DIR = os.environ.get("F4_CARDS", os.path.join(HERE, "f4cards"))


def card(shot):
    if shot not in CARDS:
        p = os.path.join(CARD_DIR, shot.lower() + ".py")
        CARDS[shot] = None
        if os.path.exists(p):
            import importlib.util
            sp = importlib.util.spec_from_file_location("f4card_" + shot, p)
            m = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(m)
            CARDS[shot] = m
    return CARDS[shot]


def segment(t):
    """The shot and which of its camera set-ups t is in (a card may cut inside its shot): the shutter never spans two."""
    s = which(t)[0]
    return s, sum(t >= c - 1e-6 for c in getattr(card(s), "CUTS", ()))


class helper:
    """What a card may ask about the stage: the clock (T), easing, and measured world points."""
    T, POS, FPS, SLOW = T, POS, FPS, SLOW
    ss, lerp = staticmethod(ss), staticmethod(lerp)
    tau, on_back = staticmethod(tau), staticmethod(lambda: ON_BACK.copy())

    def __init__(self, E):
        self.E = E

    def head(self, who):
        """The middle of a face, in the world: 'noob', 'steve', or 'cube' (the head in the cell)."""
        import ep10_p6_fall as P6
        if who == "cube":
            return self.E.cell.location.copy()
        return P6._head(self.E.N.face) if who == "noob" else P6._head(self.E.S.face, self.E.S.holder)

    def face_dir(self, who):
        """The way a face looks (unit vector, world)."""
        o = self.E.N.face if who == "noob" else self.E.S.face
        if not hasattr(self.E, "face_out"):
            self.E.face_out = {}
        if who not in self.E.face_out:                       # the plate's own outward side (each rig hangs it its own way)
            self.E.face_out[who] = sum((p.normal * p.area for p in o.data.polygons), Vector()).normalized()
        m = o.matrix_world if who == "noob" else self.E.S.holder.matrix_world @ o.matrix_world
        return (m.to_3x3() @ self.E.face_out[who]).normalized()

    def chest(self, up=1.15):
        """A point on the Noob's torso axis."""
        return self.E.N.torso.matrix_world @ Vector((0, 0, up))

    def path(self, t):
        """The Noob's root on his leap at chapter time t."""
        return noob_path(self.E, tau(t))

    @staticmethod
    def lie(head, front):
        """The turn that points the top of his head along `head` and his face and chest along `front` (world directions)."""
        from mathutils import Matrix
        z = Vector(head).normalized()
        f = Vector(front)
        f = (f - z * f.dot(z)).normalized()
        return Matrix(((-f).cross(z), -f, z)).transposed().to_quaternion()

    @staticmethod
    def feet_for(centre, quat, up=1.15):
        """Where his feet (loc) must be so that the point `up` metres above them on his axis sits at `centre`."""
        return Vector(centre) - quat @ Vector((0, 0, up))

    @staticmethod
    def handheld(t, amp):
        from ep10_p2_omg import handheld
        return handheld(t, amp)

    @property
    def cube(self):
        return self.E.cell.location.copy()

    @property
    def patch(self):
        return self.E.patch_at.copy()

    @property
    def clear_pt(self):
        return self.E.clear_pt.copy()


def lamps(E, wanted):
    """A card's extra lights: [{'loc', 'to', 'energy', 'color' (hex), 'size'}] (soft area lights), at most 5."""
    if not hasattr(E, "card_lamps"):
        E.card_lamps = []
        for i in range(5):
            L = bpy.data.lights.new(f"card_lamp_{i}", "AREA")
            ob = bpy.data.objects.new(L.name, L)
            E.sc.collection.objects.link(ob)
            ob.visible_camera = ob.visible_glossy = False
            E.card_lamps.append(ob)
    for i, ob in enumerate(E.card_lamps):
        set_hidden(ob, i >= len(wanted))
        if ob.hide_render:
            continue
        w = wanted[i]
        ob.location = Vector(w["loc"])
        ob.rotation_euler = (Vector(w["to"]) - ob.location).to_track_quat("-Z", "Y").to_euler()
        ob.data.energy, ob.data.size = w["energy"], w.get("size", 1.0)
        ob.data.color = hexc(w.get("color", "#FFFFFF"))[:3]


def fall_blocks(E):
    """The debris (made once, before the first frame)."""
    mats = []
    for c in ("#5B4636", "#3E3A4A", "#4F7A35", "#6B5236"):
        m = bpy.data.materials.new("fall_block")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = hexc(c)
        b.inputs["Roughness"].default_value = 0.85
        mats.append(m)
    rng = random.Random(31)
    E.fall_blocks = []
    for i in range(60):
        ob = prims.cube(1.0, (0, 0, -900))
        ob.name = f"fall_block_{i}"
        ob.data.materials.append(mats[i % 4])
        set_hidden(ob, True)
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(3.0, 16.0)
        E.fall_blocks.append((ob, a, r, rng.uniform(0, 1), rng.uniform(0.12, 0.55), rng.uniform(0.6, 1.4)))


def debris(E, t, amount):
    """Broken blocks of the island streaming up past him, near to far (the fall has depth); amount 0..1."""
    c = E.N.torso.matrix_world.translation
    for i, (ob, a, r, ph, sz, sp_) in enumerate(E.fall_blocks):
        set_hidden(ob, i >= amount * len(E.fall_blocks))
        if ob.hide_render:
            continue
        k = (ph + t * 0.16 * sp_) % 1.0
        ob.location = c + Vector((math.cos(a) * r, math.sin(a) * r, -14.0 + 28.0 * k))
        ob.scale = (sz * min(1.0, 8 * k, 8 * (1 - k)),) * 3
        ob.rotation_euler = (t * 0.7 * sp_ + a, t * 0.5 + ph * 6, a * 2)


# ---- Steve
def steve_state(E, t):
    """Where Steve is and what he does at t, before the shot's card has its say."""
    br = math.sin(2 * math.pi * t / 3.6)
    nz = 0.02 * (math.sin(t * 1.7) + 0.6 * math.sin(t * 2.9 + 1.1))
    yaw = -90.0
    lean = 0.0                                               # + forward (onto his face)
    p = POS["S"].copy()
    peer = 1 - ss(T["s2"] - 0.5, T["s2"] + 0.5, t)           # shot 1: peering down over the edge
    to_noob = ss(T["noob_remember"] - 0.4, T["noob_remember"] + 0.3, t)    # he turns to the Noob as he speaks
    pz = {"chest_lean": 2 + 1.2 * br + 12 * peer, "head_nod": 4 + 26 * peer, "head_turn": -28 * to_noob,
          "arm_sl": {"fwd": 6 + 2 * br, "out": 10, "elbow": 12}, "arm_sr": {"fwd": 6 + 2 * br, "out": 10, "elbow": 12}}
    if t >= T["s3"]:                                         # the lunge: a step toward him, his left hand reaching
        lu = ss(T["s3"] + 0.25, T["s3"] + 0.75, t)
        stp = math.sin(math.pi * ss(T["s3"] + 0.25, T["s3"] + 0.75, t))
        pz["chest_lean"] = 2 + 1.2 * br + 10 * lu
        pz["head_turn"] = -34
        pz["head_nod"] = 2
        pz["arm_sr"] = {"fwd": lerp(6, 48, lu), "out": lerp(10, 62, lu), "elbow": lerp(12, 16, lu)}
        pz["leg_sr"] = {"fwd": 26 * stp}
        pz["leg_sl"] = {"fwd": -10 * stp}
        p = p + Vector((0.0, -0.42, 0.0)) * lu
        yaw = -90.0 - 18 * lu
    if t >= T["s5"]:                                         # the dive: flat on his stomach, right arm over the edge
        d = ss(T["s5"] + 0.05, T["s5"] + 0.6, t)
        lean = 90.0 * d
        reach = ss(T["s5"] + 0.3, T["s5"] + 0.8, t)
        # alive: straining after him (the reach pulses), the yell, panting
        strain = math.sin(t * 5.3) * 0.5 + math.sin(t * 8.1 + 0.7) * 0.5
        yell = ss(T["steve_noob"] - 0.1, T["steve_noob"] + 0.15, t) * (1 - ss(T["steve_noob_end"], T["steve_noob_end"] + 0.4, t))
        pant = math.sin(2 * math.pi * t / 0.9)
        pz = {"chest_lean": -6 * d - 6 * yell + 1.5 * pant, "head_nod": lerp(-30, -6, reach) - 12 * yell, "head_turn": 6 * reach,
              # his right arm straight down past the edge (a rigid 13 deg elbow), reaching after him
              "arm_sl": {"fwd": lerp(150, 96, reach) + 4 * strain * reach, "out": lerp(10, -3, reach) + 2 * strain * reach,
                         "elbow": 13},
              # his left hand braced flat on the planks beside his head
              "arm_sr": {"fwd": lerp(40, 70, d), "out": lerp(10, 32, d), "elbow": lerp(18, 72, d)},
              "leg_sl": {"fwd": -4 * d}, "leg_sr": {"fwd": 4 * d, "out": 6 * d}}
        yaw = -90.0
        # shoulders at the splintered edge (x 3.0), the chest on the planks, the head and right arm over the drop
        p = POS["S"] + Vector((lerp(0.0, 1.38, d), -0.12 * d, 0.16 * d))
    return {"loc": p + Vector((0, nz, 0)), "yaw": yaw, "lean": lean, "roll": 0.0, "pose": pz, "face": steve_face_at(E, t)}


def put_steve(E, s):
    from pose import pose
    from ep09_new import flat, unflat
    S = E.S
    sp = flat(E.lib["idle (Benly 2.2)"])
    sp.update(flat(s["pose"]))
    pose(S.arm, unflat(sp))
    S.holder.rotation_mode = "QUATERNION"
    S.holder.rotation_quaternion = s.get("quat") or (
        Quaternion((0, 0, 1), math.radians(s["yaw"])) @ Quaternion((1, 0, 0), math.radians(s["lean"]))
        @ Quaternion((0, 1, 0), math.radians(s.get("roll", 0.0))))
    S.holder.location = Vector(s["loc"])


def steve_face_at(E, t):
    import ep10_p6_fall as P6
    rest = {"both_to": 0.0, "both_tm": 0.0, "both_ti": 0.0, "both_ps": 0.75, "both_bm": 0.0, "bb_tilt": 0.0,
            "bb_squeeze": 0.0, "bb_raise": 0.0, "bb_arch": 0.0, "m_arch": 0.06, "m_tilt": 0.0, "m_w": 1.9, "m_o": 0.0}
    numb = {**rest, "both_to": -0.1, "both_ps": 0.5, "bb_tilt": -0.5, "bb_raise": 0.6, "m_arch": 0.3, "m_w": 1.3}
    panic = {**rest, "both_to": -0.4, "both_tm": -0.4, "both_ti": -0.35, "both_ps": 0.35, "bb_tilt": -1.0,
             "bb_raise": 1.25, "bb_arch": 0.5, "m_arch": 0.4, "m_w": 1.5, "m_o": 0.3}
    stunned = {**rest, "both_to": -0.15, "both_ps": 0.55, "bb_tilt": -0.6, "bb_raise": 0.7, "m_arch": 0.15, "m_w": 1.5,
               "m_o": 0.12}
    f = dict(numb)
    f = P6._mixf(f, panic, ss(T["s3"] - 0.1, T["s3"] + 0.3, t))
    if t >= T["s8"]:
        f = dict(stunned)
    if T["s9"] <= t and t < T["s9"] + 1.4:                   # squinting still against the light, then opening
        f = P6._mixf(dict(f, both_open=0.2), f, ss(T["s9"] + 0.4, T["s9"] + 1.4, t))
    for tb in (1.9, 4.6, T["s2"] + 1.1, T["s4"] + 0.55, T["s9"] + 2.3, T["s9"] + 3.7):
        if 0 <= t - tb < 3 / FPS:
            f["both_open"] = 0.05
    return f


# ---- the Noob
def noob_state(E, t):
    """(root location, root rotation quaternion, pose dict, holding 0..1)."""
    tt = tau(t)
    br = math.sin(2 * math.pi * t / 3.1 + 0.7)
    peer = 1 - ss(T["s2"] - 0.5, T["s2"] + 0.4, t)
    to_steve = ss(T["s2"] + 1.5, T["s2"] + 2.2, t) * (1 - ss(T["noob_player_end"] + 0.4, T["s3"] + 0.4, t))
    nod = 0.0
    if T["s4"] <= t:                                         # one last quiet nod to Steve
        to_steve = ss(T["s4"], T["s4"] + 0.35, t) * (1 - ss(T["s4"] + 0.75, T["s4"] + 1.0, t))
        nod = 9 * math.sin(math.pi * ss(T["s4"] + 0.35, T["s4"] + 0.8, t))
    pz = {"hips_drop": 0.08 + 0.25 * peer, "chest_lean": 4 + 2 * br + 18 * peer,
          "head_nod": 6 + 22 * peer + nod - 6 * ss(T["s2"], T["s2"] + 1.0, t) * (1 - to_steve),
          "head_turn": -42 * to_steve,
          "arm_sl": {"fwd": 6 + 3 * br, "out": 8}, "arm_sr": {"fwd": 6 + 3 * br, "out": 8},
          "leg_sl": {"fwd": 4}, "leg_sr": {"fwd": -2}}
    yaw = -90.0
    loc = POS["N"].copy()
    hold = 0.0
    q = None
    if T["push"] - 4 / FPS <= t < T["push"]:                 # 4 frames of anticipation: down, forward, arms back
        a = ss(T["push"] - 4 / FPS, T["push"], t)
        pz.update({"hips_drop": 0.08 + 0.18 / 0.3846 * a, "chest_lean": 4 + 20 * a, "head_nod": 4 - 8 * a,
                   "head_turn": 0, "arm_sl": {"fwd": -40 * a, "out": 10}, "arm_sr": {"fwd": -40 * a, "out": 10},
                   "leg_sl": {"fwd": 30 * a}, "leg_sr": {"fwd": 30 * a}})
    if t >= T["push"]:
        c = ss(T["push"], T["push"] + 0.12, t)
        loc = noob_path(E, tt)
        # the flight: arms swing forward and up toward the cube, legs trail; then he reaches, then holds
        reach = ss(T["catch"] - 1.6, T["catch"], t)
        hold = ss(T["catch"] - 0.15, T["catch"] + 0.5, t)
        arm = lerp(lerp(-40, 120, c), 95, reach)
        pz = {"hips_drop": 0.0, "chest_lean": lerp(24, 8, c), "head_nod": lerp(-4, 12, reach), "head_turn": 0,
              "arm_sl": {"fwd": arm, "out": lerp(18, 4, reach)}, "arm_sr": {"fwd": arm, "out": lerp(18, 4, reach)},
              "leg_sl": {"fwd": lerp(30, -18, c) + 6 * math.sin(t * 1.3)},
              "leg_sr": {"fwd": lerp(30, 8, c) + 6 * math.sin(t * 1.3 + 1.2)}}
        if hold > 0:                                         # the embrace: arms forward and in round the cube
            for side in ("arm_sl", "arm_sr"):
                # (measured: out -9 sets each arm's inner face 2 cm off the cube's side, no overlap for fwd 30-85)
                pz[side] = {"fwd": lerp(pz[side]["fwd"], 72, hold), "out": lerp(pz[side]["out"], -9, hold)}
            pz["head_nod"] = lerp(pz["head_nod"], 16, hold)
        # his body: pitched forward along the arc, then turning onto his back after the catch
        back = ss(T["catch"] + 0.4, T["s7"] + 0.6, t)
        drift = 4 * math.sin(t * 0.5)
        pitch = lerp(lerp(0, 28, c), -72 + drift, back)
        roll = 0.0
        if t >= T["catch"]:                                  # the upward wind: arms, shoulders, legs drift; he turns
            w = ss(T["catch"] + 0.3, T["s7"] + 0.8, t)
            lift = w * (5 + 4 * math.sin(t * 1.1))
            for side, ph in (("arm_sl", 0.0), ("arm_sr", 1.7)):
                pz[side]["fwd"] = pz[side]["fwd"] + lift + 2.5 * w * math.sin(t * 1.7 + ph)
            pz["head_tilt"] = w * 6 * math.sin(t * 0.8 + 0.4)
            pz["chest_side"] = w * 4 * math.sin(t * 0.6 + 1.1)
            pz["leg_sl"]["fwd"] = pz["leg_sl"]["fwd"] + w * (10 + 8 * math.sin(t * 0.9))
            pz["leg_sr"]["fwd"] = pz["leg_sr"]["fwd"] + w * (4 + 8 * math.sin(t * 0.9 + 2.0))
            pz["leg_sl"]["out"] = w * (6 + 3 * math.sin(t * 0.7))
            pz["leg_sr"]["out"] = w * (6 + 3 * math.sin(t * 0.7 + 1.0))
            roll = w * 10 * math.sin(t * 0.45 + 0.3)
        q_fly = Quaternion((0, 0, 1), math.radians(yaw)) @ Quaternion((1, 0, 0), math.radians(-lerp(0, 28, c)))
        q = q_fly.slerp(ON_BACK, back) @ Quaternion((0, 0, 1), math.radians(roll))
    return loc, q, pz, hold, yaw


def noob_face_at(E, t):
    """Sad and wet watching the cube; a blink; brave and warm turning to Steve; at peace in the fall; the closed-eye
    smile from "normal" on. Every mouth a soft smile (no down-curved frown, ever, while he speaks)."""
    import ep10_p6_fall as P6
    from ep09_new import NF
    sad = dict(NF.get("teary", NF["scared"]))
    sad.update({"both_ti": -0.3, "m_arch": 0.1, "m_w": 1.45})
    brave = {"both_h": 1.6, "both_ps": 0.9, "both_open": 1.0, "both_to": 0.15, "both_tm": 0.1, "both_ti": -0.05,
             "m_arch": -0.38, "m_w": 1.75, "m_o": 0.0}
    calm = {"both_h": 1.5, "both_ps": 1.0, "both_to": 0.35, "both_tm": 0.3, "both_ti": 0.2, "m_arch": -0.45,
            "m_w": 1.9, "m_o": 0.0}
    f = P6._mixf(sad, brave, ss(T["s2"] + 1.8, T["noob_remember"] + 0.6, t))
    if t >= T["s4"]:
        f = dict(brave)
    if t >= T["catch"] - 1.0:
        f = P6._mixf(brave, calm, ss(T["catch"] - 1.0, T["catch"] + 1.0, t))
    close = ss(T["noob_normal_end"] - 0.45, T["smile"], t)  # on "normal": the ^ ^ smile, held
    if close > 0:
        f = dict(calm)
        f["both_open"] = 1.0 - close
        f["m_arch"] = lerp(-0.45, -0.6, close)
    for tb in (T["s2"] + 1.2, T["noob_player_end"] + 0.35, T["s4"] + 0.5, T["catch"] + 1.4, T["s7"] + 0.4):
        if 0 <= t - tb < 3 / FPS and close < 0.1:
            f["both_open"] = 0.06
    return f


def noob_face(E, face, mouth):
    """movie_finale2.noob_face with the mouth kept a soft open smile while talking (the frown snap fixed)."""
    from faceplate import set_face, NOOB_EYES, NOOB_EYE_DEFAULTS, MOUTH_DEFAULTS, NOOB_MOUTH
    from ep09_new import talk
    from movie_finale2 import face_dict
    fn = face_dict(NOOB_EYE_DEFAULTS, NOOB_EYES, face, (MOUTH_DEFAULTS, NOOB_MOUTH))
    talk(fn, mouth)
    if mouth and mouth.get("m_o", 0) > 0.02:
        fn["m_arch"] = min(fn.get("m_arch", 0.0), -0.22)
        fn["m_up"] = min(fn.get("m_up", 0.7), 0.4)
        fn["m_vee"] = 0.0
        fn["m_r"] = max(fn.get("m_r", 0.3), 0.55)
    for e in NOOB_EYES:                                      # shut is shut: under 0.12 the lid's line is drawn, and the eye's last sliver under it
        if fn.get(f"{e}_open", 1.0) < 0.12:
            fn[f"{e}_open"] = 0.0
    set_face(E.N.face, fn)


def cast(E, t, shot):
    from noob import pose_noob
    from patch import DEFAULTS as PD, set_patch
    from movie_finale2 import steve_face
    import ep10_p6_fall as P6
    if not hasattr(E, "lib"):
        E.lib = json.load(open(os.path.join(HERE, "poses_lib.json")))
    S, N, Pt = E.S, E.N, E.Pt
    f_render = int(round(t * FPS))
    world = shot in ("S8", "S9")
    st = E.st = staging(E, t, shot)
    # ---- Steve
    if world:
        steve_world(E, t)
    else:
        put_steve(E, st["steve"])
    steve_face(E, st["steve"]["face"], E.mouth.get("steve", {}).get(f_render))
    # ---- the Noob
    n = st["noob"]
    if world:
        N.root.location = Vector((5, 0, -500))
    else:
        pose_noob(N, {**n["pose"], "root_yaw": n["yaw"]})
        if n["quat"] is not None:
            N.root.rotation_mode = "QUATERNION"
            N.root.rotation_quaternion = n["quat"]
        else:
            N.root.rotation_mode = "XYZ"
        N.root.location = Vector(n["loc"])
        noob_face(E, n["face"], E.mouth.get("noob", {}).get(f_render))
    bpy.context.view_layer.update()                          # (measured where he is now, not a frame ago)
    # ---- Patch: beside Steve's shoulder until the light; zips down by his face on the dive; with him after
    hs = P6._head(S.face, S.holder)
    pt = st["patch"]
    if world:
        pt["loc"] = hs + Vector((-0.2, 0.75, 0.25)) + Vector((0, 0, 0.04 * math.sin(t * 2.6)))
    elif shot == "S5" and pt.get("by_face", 0) > 0:          # down beside his face, his eye turned up to the lens
        z = pt["by_face"]
        pt["loc"] = Vector(pt["loc"]).lerp(hs + Vector((0.1, 0.62, 0.3)), z)
        d = Vector((-1.0, -0.15, -0.35)).lerp((s5_cam(t)[0] - pt["loc"]).normalized(), z)
        pt["yaw"] = math.degrees(math.atan2(d.x, -d.y))
    Pt.root.location = Vector(pt["loc"])
    Pt.root.rotation_euler = (math.radians(pt["pitch"]), math.radians(pt["roll"]), math.radians(pt["yaw"]))
    for o in Pt.col.objects:
        set_hidden(o, pt["hide"])
    set_patch(Pt, {**PD, **pt["eye"]})
    set_hidden(Pt.beam, True)
    patch_dim(E, 0.3 if world else 1.0)                      # his eye dimmed in the restored world
    for side in ("l", "r"):
        Pt.fins[side].rotation_euler = (math.radians(14 * math.sin(t * 12.0)), 0, 0)
    E.patch_at = Vector(pt["loc"])


def staging(E, t, shot):
    """The whole stage at t as plain data: the chapter's own staging, then the shot's card (src/lookdev/f4cards) edits it.
    A card only ever runs inside its own shot, so it cannot move another one."""
    world = shot in ("S8", "S9")
    loc, q, pz, hold, yaw = noob_state(E, t)
    face = noob_face_at(E, t)
    for kk in ("both_bo", "both_bm", "both_bi"):             # clean ovals (no lower-lid V)
        face[kk] = 0.0
    ts = ss(T["s2"] + 1.4, T["s2"] + 2.0, t) * (1 - ss(T["noob_player_end"] + 0.4, T["s3"] + 0.4, t))
    if T["s4"] <= t < T["push"]:
        ts = ss(T["s4"], T["s4"] + 0.35, t) * (1 - ss(T["s4"] + 0.75, T["s4"] + 1.0, t))
    if ts > 0:                                               # his eyes go to Steve first (then the head follows)
        face["both_px"] = -1.3 * ts                          # (+ is the face image's right: his left)
    eye = {"open": 1.0, "sad": 0.25, "squint": 0.0, "wide": 0.0, "smile": 0.0, "scan": 0.0}
    pt = {"loc": POS["S"] + Vector((-0.45, 0.95, 1.55)) + Vector((0, 0, 0.05 * math.sin(t * 3.0))), "pitch": -6.0,
          "roll": 0.0, "eye": eye, "hide": shot in ("S6", "S7")}   # (hidden: far above the fall)
    d = Vector((-1.0, -0.15, -0.35 if t >= T["s4"] else -0.2))
    pt["yaw"] = math.degrees(math.atan2(d.x, -d.y))
    if world:
        eye.update({"open": 0.5, "sad": 0.65})
        pt["yaw"] = -60.0
    else:
        if t >= T["s3"]:
            eye["wide"] = ss(T["s3"] + 0.1, T["s3"] + 0.4, t)
        if T["push"] - 0.2 <= t < T["s5"]:                   # silent disbelief: the eye flickers
            eye["open"] = 0.55 + 0.45 * (math.sin(t * 31.0) > -0.3)
            eye["wide"] = 1.0
        if t >= T["s5"]:                                     # his eye flickering wildly
            pt["by_face"] = ss(T["s5"] + 0.1, T["s5"] + 0.55, t)
            fl = math.sin(t * 47.0) + 0.6 * math.sin(t * 29.0 + 1.3)
            eye["open"] = 0.35 + 0.65 * (fl > -0.3)
            eye["wide"] = 1.0
    st = {"steve": steve_state(E, t) if not world else {"face": steve_face_at(E, t)},
          "noob": {"loc": loc, "quat": q, "yaw": yaw, "pose": pz, "face": face},
          "patch": pt,
          "cube": {"loc": cube_center(E, t), "quat": None, "held": ss(T["catch"] - 2 / FPS, T["catch"], t),
                   "front": CUBE_IN_FRONT, "up": 1.15, "side": 0.0, "turn": None, "shut": ss(T["catch"] + 0.4, T["catch"] + 1.4, t),
                   "head_quat": None, "glow": 1.0, "static": 1 - ss(T["s4"], T["push"], t)},
          "fx": {"fog": None, "motes": shot == "S7" or (shot == "S6" and t > T["catch"]), "debris": 0.0, "key": 1.0,
                 "shutter": 0.3},
          "lamps": [], "world": {}, "look": {}}
    c = card(shot)
    if c is not None and hasattr(c, "stage"):
        c.stage(st, t, helper(E))
    return st


def patch_dim(E, k):
    """Scale Patch's eye/screen glow and hover light (1 = as built)."""
    Pt = E.Pt
    if not hasattr(E, "patch_glow0"):
        E.patch_glow0 = []
        for ob in Pt.col.objects:
            if ob.type == "LIGHT":
                E.patch_glow0.append((ob.data, "energy", ob.data.energy))
            for sl in getattr(ob, "material_slots", []):
                m = sl.material
                if not m or not m.node_tree:
                    continue
                for n in m.node_tree.nodes:
                    if n.type == "EMISSION" and not n.inputs["Strength"].is_linked:
                        E.patch_glow0.append((n.inputs["Strength"], "default_value", n.inputs["Strength"].default_value))
                    if n.type == "BSDF_PRINCIPLED" and not n.inputs["Emission Strength"].is_linked:
                        sk = n.inputs["Emission Strength"]
                        E.patch_glow0.append((sk, "default_value", sk.default_value))
    for obj, attr, v0 in E.patch_glow0:
        setattr(obj, attr, v0 * k)


def steve_world(E, t):
    """Shot 9 (and hidden in shot 8): alone in the clearing, lowering the arm he shielded his eyes with, looking round."""
    from pose import pose
    from ep09_new import flat, unflat
    S = E.S
    sp = flat(E.lib["idle (Benly 2.2)"])
    u = ss(T["s9"] + 0.9, T["s9"] + 2.4, t)                  # the shielding arm held, then slowly lowered
    look = math.sin(math.pi * ss(T["s9"] + 1.9, T["end"] - 0.2, t))
    br = math.sin(2 * math.pi * t / 3.6)
    pz = {"chest_lean": 2 + 1.2 * br, "head_nod": lerp(10, 2, u), "head_turn": 34 * look - 10 * (1 - look) * u,
          "arm_sl": {"fwd": lerp(158, 8, u), "out": lerp(-12, 10, u), "elbow": lerp(110, 14, u)},
          "arm_sr": {"fwd": 6 + 2 * br, "out": 10, "elbow": 12}}
    for k, v in flat(pz).items():
        sp[k] = v
    pose(S.arm, unflat(sp))
    S.holder.rotation_mode = "QUATERNION"
    S.holder.rotation_quaternion = Quaternion((0, 0, 1), math.radians(-30 + 40 * look))   # toward the lens, then round
    S.holder.location = E.steve_spot if t >= T["s9"] else Vector((0, 0, -500))


# ---- the cell
def cube_center(E, t):
    """The cell's centre: up out of the abyss (shot 1), hovering a jump away, drifting to where his arc meets it; from
    the catch on, in front of his chest."""
    if t < T["s1"] + 5.2:
        u = ss(0.0, 5.2, t)
        p = E.hover + Vector((0.6 * (1 - u), 0.0, -22.0 * (1 - u) ** 1.6))
    else:
        p = E.hover.copy()
    p = p + Vector((0.0, 0.08 * math.sin(t * 0.9), 0.1 * math.sin(t * 1.3)))
    if t >= T["push"]:                                       # it sinks to where his fall will meet it, and waits there
        u = ss(T["push"], T["s6"] - 0.2, t)
        # it waits a little out in front of his fall (never through his legs), drifting in as he reaches it
        ahead = 0.75 * (1 - ss(T["catch"] - 0.7, T["catch"] - 0.05, t))
        wait = E.meet_chest + Vector((-ahead, 0.05 * math.sin(t * 0.9), 0.06 * math.sin(t * 1.3)))
        p = p.lerp(wait, u)
    return p


def cell(E, t, shot):
    N = E.N
    world = shot in ("S8", "S9")
    hide = world
    for ob, *_ in getattr(E, "cell_tears", []):              # part 9's black pixel tears still hang on this head
        set_hidden(ob, True)
    set_hidden(E.cell, hide)
    set_hidden(E.cell_head, hide)
    set_hidden(E.cell_glow, hide)
    if hide:
        set_hidden(E.star, True)
        for ob, *_ in E.static:
            set_hidden(ob, True)
        return
    bpy.context.view_layer.update()
    tq = N.torso.matrix_world.to_quaternion()
    chest = N.torso.matrix_world @ Vector((0, 0, 1.15))
    front = tq @ Vector((0, -1, 0))
    cu = E.st["cube"]
    chest = N.torso.matrix_world @ Vector((cu["side"], 0, cu["up"]))
    held = chest + front * cu["front"]
    att = cu["held"]                                         # the Child Of: 0 -> 1 on the catch frame
    p = Vector(cu["loc"]).lerp(held, att)
    E.cell.location = p
    spin = Quaternion((0, 0, 1), 0.35 * math.sin(t * 0.5)) @ Quaternion((1, 0, 0), 0.12 * math.sin(t * 0.8))
    q = spin if cu["quat"] is None else Quaternion(cu["quat"])
    q = q.slerp(tq @ Quaternion(cu["turn"]) if cu["turn"] is not None else tq, att) if att > 0 else q
    E.cell.rotation_quaternion = q
    E.cell_head.location = p
    hy = q if cu["head_quat"] is None else Quaternion(cu["head_quat"])    # the head inside faces out (its face is seen)
    E.cell_head.rotation_quaternion = hy
    # the head's face: softly sad; it closes its eyes on the embrace
    from faceplate import NOOB_EYES, NOOB_EYE_DEFAULTS, NOOB_MOUTH
    f = E.cell_face
    shut = cu["shut"]
    for e in NOOB_EYES:
        for k, v in NOOB_EYE_DEFAULTS.items():
            f[f"{e}_{k}"] = v
        f[f"{e}_h"] = 1.55
        f[f"{e}_ti"] = lerp(-0.3, 0.15, shut)
        f[f"{e}_open"] = 1.0 - shut if shut < 0.88 else 0.0
    for k, v in NOOB_MOUTH.items():
        f[k] = v
    f["m_o"] = 0.0
    f["m_w"] = 1.5
    f["m_arch"] = lerp(0.12, -0.35, shut)
    f.update_tag()                                           # (a renderer that keeps its data sees the change)
    # its light: a crystal heartbeat pulse; the white-out over the last 36 frames of shot 7
    beat = 0.0
    for tb in (0.6, 2.2, 3.8, 5.4, T["s2"] + 1.2, T["catch"]):
        s = t - tb
        if 0 <= s < 0.8:
            beat = max(beat, math.exp(-s / 0.18) + 0.7 * math.exp(-max(0, s - 0.29) / 0.18) * (s > 0.29))
    w0 = T["s8"] - 36 / FPS
    wo = ss(w0, T["s8"], t)
    energy = 6.0 + 22.0 * beat
    if t >= w0:                                              # 5 W -> 80 W -> 2,500 W, exponential
        energy = max(energy * (1 - wo), 5.0 * (500.0 ** wo))
    E.cell_glow.data.energy = energy * cu["glow"]
    E.cell_glow.location = p
    E.cell_em.inputs["Strength"].default_value = 3.2 + 5.0 * beat + 40 * wo ** 3
    set_hidden(E.star, True)                                # (v1's growing sphere read as a flat white disc)
    # the magenta static: only while it hovers alone (shots 1-3)
    on = cu["static"]
    for ob, ph, ox, oy, sz, sp_ in E.static:
        k = ((t * sp_ * 0.5 + ph) % 1.0)
        vis = on > 0.02 and (math.sin(t * 23 + ph * 40) > -0.2)
        set_hidden(ob, not vis)
        ob.location = p + Vector((ox * (1 + 0.6 * k), oy * (1 + 0.6 * k), 0.2 + 3.2 * k))
        s_ = sz * (1 - k) * on * 1.4
        ob.scale = (s_ * 0.45, s_ * 3.2, 1.0)                # a thin streak, long along its rise
        ob.rotation_euler = (math.pi / 2, 0, math.atan2(ox, oy) + math.pi / 2)
    E.wo = wo


def motes(E, t, shot):
    """Dim lilac motes streaming up past him as he falls (the fall reads as falling), facing the lens."""
    if not E.st["fx"]["motes"]:
        for ob, *_ in E.motes:
            set_hidden(ob, True)
        return
    c = E.N.torso.matrix_world @ Vector((0, 0, 1.2))
    cq = E.cam.matrix_world.to_quaternion()
    eye, look = E.cam.matrix_world.translation, cq @ Vector((0, 0, -1))
    near = (c - eye).dot(look) + 0.3
    for ob, ox, oy, ph, sz, sp_ in E.motes:
        k = (ph + t * 0.55 * sp_) % 1.0
        set_hidden(ob, False)
        ob.location = c + Vector((ox, oy, -4.5 + 9.0 * k))
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = cq
        f = math.sin(math.pi * k)                           # fade in and out along the stream
        d = ob.location - eye                                # never across him: nothing between the lens and his body
        along = d.dot(look)
        if along < near and (d - look * along).length < 1.1 * along / near:
            f = 0.0
        f *= min(1.0, max(0.0, (along - 1.4) / 0.6))         # gone before it reaches the lens (one filled a sixth of the picture)
        ob.scale = (sz * f, sz * f * 26.0, 1.0)


# ---- the world restored
def restore(E, t, shot):
    world = shot in ("S8", "S9")
    W = E.W
    s = max(0.0, t - T["s8"])
    u = s / 6.5
    R = 7.0 + 300.0 * u ** 1.6 if u < 1 else 1e5
    if not world:
        R = 0.0
    wd = E.st["world"]
    R = wd.get("R", R)
    done = wd.get("done", u >= 1)
    void_fx_set(W, R, wd.get("band", 4.0 + 0.1 * min(R, 400)), WORLD_AT.x + CLEAR.x, WORLD_AT.y + CLEAR.y, wd.get("lag", 0.0))
    set_hidden(E.wave_ring, not world or done or not wd.get("ring", True))
    if not E.wave_ring.hide_render:
        E.wave_ring.scale = (R, R, 1.0)
        E.wave_ring.location = E.clear_pt + Vector((0, 0, 1.2))
    if hasattr(W, "water"):
        set_hidden(W.water, not world or R < 60)
    if hasattr(W, "clouds"):
        set_hidden(W.clouds, not world)
    for ob, p0, ph, sw, fall in E.petals:                   # shot 9's petals drifting across the clearing
        if shot != "S9":
            set_hidden(ob, True)
            continue
        set_hidden(ob, False)
        x = p0.x + 0.6 * t + 0.4 * math.sin(t * sw + ph)
        x = (x + 9) % 18 - 9
        z = p0.z - fall * (t - T["s9"]) + 0.15 * math.sin(t * 1.7 + ph)
        z = z % 5.5 + 0.2
        ob.location = E.clear_pt + Vector((x, p0.y, z))
        ob.rotation_euler = (t * sw * 2 + ph, t * sw * 1.3, ph)


# ------------------------------------------------------------------ cameras
def s5_cam(t):
    """Shot 5's camera (Patch turns his eye to it): above and to his right, level, pitched ~45 deg down past his
    face and his arm into the chasm, where the Noob falls toward the cube."""
    u = ss(T["s5"], T["s6"], t)
    hd = S5_HEAD[0]                                          # his head when down (measured in prepare)
    loc = hd + Vector((1.15 - 0.2 * u, 2.7 - 0.25 * u, 2.25 - 0.15 * u))
    tgt = hd + Vector((-0.9, -0.35, -1.55 - 0.3 * u))
    return loc, tgt


S5_HEAD = [POS["S"] + Vector((-0.6, 0.0, 0.3))]


def camera(E, t, shot):
    from movie_finale2 import set_cam
    from ep10_p2_omg import handheld
    import ep10_p6_fall as P6
    bpy.context.view_layer.update()
    S, N = E.S, E.N
    hs = P6._head(S.face, S.holder)
    hn = P6._head(N.face)
    name, t0, t1 = which(t)
    u = ss(t0, t1, t) if t1 < 1e8 else ss(t0, T["end"], t)
    look_ = {"shot": shot}
    E.sc.render.motion_blur_shutter = 0.3
    E.cam.data.clip_start = 0.05
    E.cam.data.clip_end = 5000
    E.cam.data.dof.use_dof = True
    edge = POS["S"].lerp(POS["N"], 0.5)
    if shot == "S1":                                         # 35 mm crane rising with the cube out of the abyss
        cp = E.cell.location.copy()
        k = ss(0.0, 6.0, t)
        loc = cp + Vector((-3.4 + 0.3 * k, -1.7 + 0.5 * k, lerp(-0.6, -0.2, k)))   # beside it, a little below
        heads = edge + Vector((0, 0, 1.6))
        w = lerp(0.85, 0.55, ss(1.5, 4.5, t))                  # the cube first, then the three of them beyond it
        dv = ((cp - loc).normalized() * w + (heads - loc).normalized() * (1 - w)).normalized()
        tgt = loc + dv * 4.0
        y1, p1, r1 = handheld(t, 0.08)
        set_cam(E, loc, tgt, 30, 4.0, (cp - loc).length, yaw=y1, pitch=p1)
        look_["unsink"] = 1.0 - ss(0.0, 2.2, t)
        return look_
    if shot == "S2":                                         # 55 mm MCU on the Noob, Steve's shoulder soft left
        loc = hn + Vector((-2.35, 0.55, -0.05)) + Vector((0.08 * u, 0, 0))
        tgt = hn + Vector((0, 0.32, -0.12))
        y1, p1, r1 = handheld(t, 0.07)
        set_cam(E, loc, tgt, 55, 2.4, (hn - loc).length, yaw=y1, pitch=p1)
        return look_
    if shot == "S3":                                         # 50 mm medium on Steve and Patch
        loc = hs + Vector((-3.9, 0.35, -0.3)) + Vector((0.1 * u, -0.25 * u, 0))
        tgt = hs.lerp(E.patch_at, 0.3) + Vector((0, -0.2, -0.35))
        y1, p1, r1 = handheld(t, 0.1 + 0.15 * ss(T["s3"], T["s3"] + 0.6, t))
        set_cam(E, loc, tgt, 50, 2.8, (hs - loc).length, yaw=y1, pitch=p1)
        return look_
    if shot == "S4":                                         # 28 mm low side angle from the chasm's mouth: he arcs
        k = ss(T["push"], T["s5"], t)                        # out over the abyss against the open twilight sky
        nl = N.root.location.copy()
        loc = Vector((0.4, -35.0, 10.0)) + Vector((-0.6 * k, 0.6 * k, -1.0 * k))
        tgt = Vector((3.3, -27.5, 12.2)).lerp(nl + Vector((0, 0, 0.6)), 0.7 * k)   # the lens lags him: he travels
        y1, p1, r1 = handheld(t, 0.06)
        set_cam(E, loc, tgt, 28, 8.0, (hn - loc).length, yaw=y1, pitch=p1)
        return look_
    if shot == "S5":                                         # 35 mm high angle past Steve's face, level, down 45
        loc, tgt = s5_cam(t)
        set_cam(E, loc, tgt, 35, 7.0, (hs - loc).length, yaw=handheld(t, 0.05)[0])
        return look_
    if shot == "S6":                                         # 40 mm orbit round him in the air (120 deg)
        c = N.torso.matrix_world @ Vector((0, 0, 1.0))
        cub = E.cell.location.copy()
        held = ss(T["catch"] - 0.4, T["catch"] + 0.6, t)
        gap = (c - cub).length
        c = c.lerp(cub, 0.5 * (1 - held))                     # him and the cube waiting below him, both in frame
        a = math.radians(lerp(160, 280, u))                    # round his front (he faces -x): 3/4 at the catch
        rad = 4.4                                            # inside the ~10 m chasm (never into its walls): a
        loc = c + Vector((math.cos(a) * rad * 0.8, math.sin(a) * rad, lerp(-1.4, -0.7, u)))   # wider lens while
        lens = lerp(40.0, 24.0, min(1.0, max(0.0, (gap - 1.2) / 3.0)) * (1 - held))        # he is far above it
        set_cam(E, loc, c + Vector((0, 0, 0.1)), lens, 4.0, (c - loc).length, yaw=handheld(t, 0.04)[0])
        return look_
    if shot == "S7":                                         # 50 mm MCU tracking down beside him, falling
        c = N.torso.matrix_world @ Vector((0, 0, 1.4))
        head = P6._head(N.face)
        hd = head - c
        hd.z = 0.0
        hd = hd.normalized() if hd.length > 1e-3 else Vector((-1, 0, 0))   # his body's axis (he lies on his back)
        side = hd.cross(Vector((0, 0, 1))).normalized()       # the side his face is turned to (-y)
        az = lerp(-0.18, 0.12, u)                              # a slow drift round him
        sd = (side * math.cos(az) + hd * math.sin(az)).normalized()
        el = math.radians(lerp(52, 44, u))                   # above his side: his face and the cube read, the
        loc = c + (sd * math.cos(el) + Vector((0, 0, 1)) * math.sin(el)) * 4.3   # horizon level (world up)
        tgt = c.lerp(head, 0.42) + Vector((0, 0, 0.05))
        set_cam(E, loc, tgt, 50, 2.8, (tgt - loc).length, yaw=handheld(t, 0.03)[0])
        look_["white"] = ss(T["s8"] - 10 / FPS, T["s8"], t)
        look_["bloom"] = E.wo
        look_["glow"] = ss(T["s8"] - 1.9, T["s8"], t)
        return look_
    if shot == "S8":                                         # 24 mm aerial pull-back over the ring
        c = E.clear_pt
        k = ss(T["s8"], T["s9"], t)
        loc = c + Vector((lerp(-4.0, -34.0, k), lerp(-9.0, -78.0, k ** 0.9), lerp(6.0, 48.0, k ** 0.85)))
        tgt = c + Vector((lerp(0, 8, k), lerp(0, 62, k), lerp(0.5, 9.0, k)))   # out to the hills, the peaks, the sky
        set_cam(E, loc, tgt, 24, 16.0, None, yaw=handheld(t, 0.03)[0])
        look_["from_white"] = 1.0 - ss(T["s8"], T["s8"] + 1.1, t)
        look_["clean"] = True
        return look_
    # S9: a slow 35 mm descent into the clearing, then the empty grass beside him
    c = E.steve_spot
    k = ss(T["s9"], T["s9"] + 1.9, t)
    loc = c + Vector((lerp(-5.6, -4.0, k), lerp(-11.5, -6.2, k), lerp(5.2, 1.7, k)))
    fwd = Vector((4.0, 6.2, 0.0)).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()       # the grass beside him (where the Noob would stand)
    g = ss(T["length"] - 2.8, T["length"] - 2.0, t)          # the pan, then 2 s held on the empty grass
    tgt = c + Vector((0, 0, lerp(0.6, 1.15, k))) - right * (1.35 * g) + Vector((0, 0, -0.5 * g))
    set_cam(E, loc, tgt, 35, 5.6, (c - loc).length, yaw=handheld(t, 0.03)[0])
    look_["clean"] = True
    return look_


# ------------------------------------------------------------------ the look
def finish(E, path, mist_path, look, t):
    from PIL import Image
    F3 = E.F3
    shot = look.get("shot")
    if os.environ.get("F4_RAW"):
        return
    if mist_path and os.path.exists(mist_path):
        F3.smooth_mist(mist_path)
    import grade as G
    import assemble
    if look.get("clean"):                                    # the reborn world: no haze, no vignette
        im = Image.open(path).convert("RGB")
        assemble.W, assemble.H = im.size
        assemble.grade(im, {"saturation": 1.12, "glow": 0.45, "threshold": 0.78, "tint": [1.02, 1.0, 0.98]}, 0, 0, None)
        im.save(path)
    elif shot in ("S1", "S6", "S7"):
        im = Image.open(path).convert("RGB")
        if mist_path and os.path.exists(mist_path):
            im = G.haze(im, mist_path, None, {"L": 260, "start": 60, "max": 0.12})
        assemble.W, assemble.H = im.size
        assemble.grade(im, {"saturation": 1.15, "glow": 0.5, "threshold": 0.72, "tint": [1.0, 0.97, 1.03]}, 0, 0, None)
        im.save(path)
    else:                                                    # part 4's grade without its mist haze (the
        im = Image.open(path).convert("RGB")                 # haze's hard mist edge ringed the leaves in lilac)
        assemble.W, assemble.H = im.size
        assemble.grade(im, {"saturation": 1.18, "glow": 0.5, "threshold": 0.74, "tint": [1.02, 0.98, 1.02]}, 0, 0, None)
        a = np.asarray(im, np.float32) / 255.0
        h_, w_ = a.shape[:2]
        yy, xx = np.mgrid[0:h_, 0:w_]
        r = np.hypot((xx - w_ / 2) / (w_ / 2), (yy - h_ / 2) / (h_ / 2))
        a *= (1 - 0.25 * np.clip((r - 0.6) / 0.7, 0, 1) ** 1.5)[..., None]
        Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(path)
    im = Image.open(path).convert("RGB")
    a = np.asarray(im, np.float32) / 255.0
    if look.get("unsink"):                                   # out of 3/5's last mist (its own colour)
        k = look["unsink"]
        bg = np.array([0.176, 0.043, 0.314], np.float32)
        a = a * (1 - k) + bg[None, None, :] * k
    if look.get("bloom"):                                    # the light from the cube: a fog glow blooming
        b = look["bloom"]
        im2 = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
        from PIL import ImageFilter
        thr = lerp(1.0, 0.1, b)
        m = np.clip((a.max(axis=2) - thr) / max(1e-3, 1 - thr), 0, 1)[..., None] * a
        glow = np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(radius=max(2, a.shape[1] * 0.04 * (0.4 + b)))), np.float32) / 255.0
        a = 1 - (1 - a) * (1 - glow * (0.6 + 1.4 * b))
        del im2
    if look.get("glow"):                                     # the light from between his hands, spreading over him
        g = look["glow"]
        h_, w_ = a.shape[:2]
        gx, gy = look.get("glow_xy", (0.5, 0.5))
        yy, xx = np.mgrid[0:h_, 0:w_].astype(np.float32)
        r = np.hypot(xx - gx * w_, yy - (1 - gy) * h_) / w_
        R = 0.035 + 1.1 * g ** 1.6
        gl = np.exp(-(r / R) ** 2)[..., None] * (0.25 + 0.9 * g ** 1.3)
        gl = gl + 0.45 * np.exp(-(r / (R * 2.4)) ** 2)[..., None] * g ** 2
        warm = np.array([1.0, 0.95, 0.82], np.float32)
        a = 1 - (1 - a) * (1 - np.clip(gl, 0, 1) * look.get("glow_gain", 1.0) * warm)
    if look.get("white"):                                    # the cream-white fill over the last 10 frames
        w = look["white"]
        a = a + (np.array([1.0, 0.992, 0.96], np.float32) - a) * w
    if look.get("from_white"):
        w = look["from_white"]
        a = a + (np.array([1.0, 0.992, 0.96], np.float32) - a) * w ** 1.3
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(path)


# ------------------------------------------------------------------ main
def align(tl):
    b = tl.get("beats", {})
    m = {"s1": "s1", "s2": "s2", "s3": "s3", "s4": "s4", "s4_push": "push", "s5": "s5", "s6": "s6",
         "s6_catch": "catch", "s7": "s7", "s7_smile": "smile", "s8": "s8", "s9": "s9"}
    for k, v in m.items():
        if k in b:
            T[v] = b[k][0]
    for ln in tl.get("lines", []):
        n = ln["name"]
        if n in ("noob_remember", "noob_player", "steve_dont", "steve_noob", "noob_normal"):
            T[n] = ln["start"]
            T[n + "_end"] = ln["end"]
    if b:
        T["end"] = tl["length"] - 0.4 if "end" in b else tl["length"]
        T["length"] = tl["length"]


def prepare(E):
    """Measured once per shard: where the cube meets his chest, the clearing's ground, Steve's spot."""
    from noob import pose_noob
    N = E.N
    import ep10_p6_fall as P6
    if not hasattr(E, "lib"):
        E.lib = json.load(open(os.path.join(HERE, "poses_lib.json")))
    put_steve(E, steve_state(E, T["s5"] + 1.5))                       # his head when down on the planks (shot 5's camera)
    bpy.context.view_layer.update()
    S5_HEAD[0] = P6._head(E.S.face, E.S.holder).copy()
    print("PREPARE s5 head", tuple(round(v, 2) for v in S5_HEAD[0]), flush=True)
    loc, q, pz, hold, yaw = noob_state(E, T["catch"])
    pz["root_yaw"] = yaw
    pose_noob(N, pz)
    N.root.rotation_mode = "QUATERNION"
    N.root.rotation_quaternion = q
    N.root.location = loc
    bpy.context.view_layer.update()
    tq = N.torso.matrix_world.to_quaternion()
    E.meet_chest = N.torso.matrix_world @ Vector((0, 0, 1.15)) + (tq @ Vector((0, -1, 0))) * CUBE_IN_FRONT
    fall_blocks(E)
    lamps(E, [])
    # the clearing's ground (the world whole)
    void_fx_set(E.W, 1e5, 4.0, WORLD_AT.x + CLEAR.x, WORLD_AT.y + CLEAR.y)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    x0 = WORLD_AT + CLEAR
    hit, p, *_ = E.sc.ray_cast(dg, x0 + Vector((0, 0, 200)), Vector((0, 0, -1)))
    gz = p.z if hit else WORLD_AT.z + 10
    E.clear_pt = Vector((x0.x, x0.y, gz))
    # Steve: on open grass near the clearing's centre (the first spot with no leaves or logs within 2.5 m)
    E.steve_spot = E.clear_pt.copy()
    best = None
    for dx in (0, 2, -2, 4, -4):
        for dy in (0, 2, -2, 4, -4, 6):
            q0 = x0 + Vector((dx, dy, 0))
            hit, p2, nrm, idx, ob, mx = E.sc.ray_cast(dg, q0 + Vector((0, 0, 200)), Vector((0, 0, -1)))
            if not hit or ob is None or ob.name != E.W.terrain.name:
                continue
            ok = True
            for ox, oy in ((2.5, 0), (-2.5, 0), (0, 2.5), (0, -2.5), (1.8, 1.8), (-1.8, -1.8), (1.8, -1.8), (-1.8, 1.8)):
                h2, p3, n3, i3, ob3, m3 = E.sc.ray_cast(dg, q0 + Vector((ox, oy, 200)), Vector((0, 0, -1)))
                if not h2 or ob3 is None or ob3.name != E.W.terrain.name or abs(p3.z - p2.z) > 0.6:
                    ok = False
                    break
            if ok:
                best = p2
                break
        if best is not None:
            break
    if best is not None:
        E.steve_spot = Vector((best.x, best.y, best.z))
    print("PREPARE steve spot", tuple(round(v, 2) for v in E.steve_spot), flush=True)
    print("PREPARE meet", tuple(round(v, 2) for v in E.meet_chest), "ground", round(gz, 2), flush=True)


def open_scene(tl, a):
    E = build(tl, a.tex_dir, a.assets, a.res, a.samples)
    E.null_c = Vector((-14.0, -27.6, 14.0))
    E.patch_at = POS["S"]
    E.wo = 0.0
    E.mouth = {}
    if os.path.exists(a.voice):
        from ep09_new import _lipsync
        E.mouth = _lipsync(tl, a.voice)
    prepare(E)
    return E


def render_frames(E, out, frames, skip_done=False):
    sc = E.sc
    out = os.path.abspath(out)
    mist_dir = os.path.join(out, "_mist")
    os.makedirs(mist_dir, exist_ok=True)
    of = sc.compositing_node_group.nodes[sc["mist_node"]]
    of.directory = mist_dir + os.sep
    of.file_name = "m"
    clock = {"t": 0.0, "at": None, "look": None}

    def handler(scene, depsgraph=None):
        ts = (scene.frame_current + scene.frame_subframe - 1) / FPS
        if segment(ts) != segment(clock["t"]):               # the shutter never reaches across a cut
            ts = clock["t"]
        if ts != clock["at"]:                                # (Blender asks several times for the same instant)
            clock["at"], clock["look"] = ts, dict(apply(E, ts))

    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.frame_change_pre.append(handler)
    for f in frames:
        dst = os.path.join(out, f"{f:04d}.png")
        if skip_done and os.path.exists(dst):
            continue
        clock["t"] = t = (f - 1) / FPS
        clock["at"] = None
        sc.frame_set(f)
        sh = which(t)[0]                                      # the close faces of the fall, small warm lamps in fog: speckled at the draft's count
        sc.cycles.samples = int(E.base_samples * (2.5 if sh in ("S6", "S7") else 1.0))
        look = clock["look"]                                  # the frame's own look (not a motion-blur sub-frame's)
        sc.render.filepath = dst
        bpy.ops.render.render(write_still=True)
        cand = sorted((os.path.join(mist_dir, x) for x in os.listdir(mist_dir)), key=os.path.getmtime)
        finish(E, dst, cand[-1] if cand else "", look, t)
        for x in cand:
            if os.path.exists(x):
                os.remove(x)
        print("FRAME", f, which(t)[0], flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline")
    ap.add_argument("voice")
    ap.add_argument("tex_dir")
    ap.add_argument("assets")
    ap.add_argument("out_dir")
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--res", type=int, default=1080)
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--times")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    tl = json.load(open(a.timeline))
    align(tl)
    n_frames = int(round(T["length"] * FPS)) + 1
    if a.list:
        print(json.dumps({"frames": list(range(1, n_frames + 1)), "count": n_frames}))
        return
    if a.times:
        frames = [int(round(float(x) * FPS)) + 1 for x in a.times.split(",")]
    else:
        frames = list(range(1, n_frames + 1))
        k, n = (int(x) for x in a.shard.split("/"))
        per = (len(frames) + n - 1) // n
        frames = frames[k * per:(k + 1) * per]
    print("rendering", len(frames), "frames")
    render_frames(open_scene(tl, a), a.out_dir, frames, skip_done=not a.times)


if __name__ == "__main__":
    main()
