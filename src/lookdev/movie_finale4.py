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
    return lerp(lerp(1.0, SLOW, ss(T["push"] + 0.42, T["push"] + 0.95, t)), 0.1, ss(T["catch"] + 0.5, T["s7"] + 0.5, t))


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


def noob_path(E, tt):
    """His centre (root) at story time tt after the push: out (-x) to the chasm's centre, ballistic up and down."""
    p0 = E.launch
    return p0 + Vector((-out_dist(tt), -0.15 * min(tt, 1.0), V_UP * tt - 0.5 * G * tt * tt))


def noob_vel(tt):
    return Vector((-V_OUT, -0.15, V_UP - G * tt))


# ------------------------------------------------------------------ the build
def build(tl, tex_dir, assets, res, samples):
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
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, -900))
        ob = bpy.context.active_object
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
           "particles": False}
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
    z_terr = m_("SUBTRACT", Z, m_("MULTIPLY", lift, m_("SUBTRACT", 1.0, f)))
    z_veg = m_("MULTIPLY", Z, f)
    vw = gi.outputs["veg"]
    z_new = m_("ADD", m_("MULTIPLY", z_terr, m_("SUBTRACT", 1.0, vw)), m_("MULTIPLY", z_veg, vw))
    com = nd.new("ShaderNodeCombineXYZ")
    L(X, com.inputs[0])
    L(Y, com.inputs[1])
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
    L(cap.outputs["prog"], st.inputs["Value"])
    dg = nd.new("GeometryNodeDeleteGeometry")
    dg.domain = "FACE"
    L(st.outputs[0], dg.inputs["Geometry"])
    L(cap.outputs["gone"], dg.inputs["Selection"])
    L(dg.outputs[0], go.inputs[0])
    ids = {it.name: it.identifier for it in g.interface.items_tree if it.item_type == "SOCKET" and it.in_out == "INPUT"}
    W.vfx = []
    for ob, veg in ((W.terrain, 0), (W.logs, 1), (W.leaves, 1), (W.far, 0), (W.plants, 1)):
        md = ob.modifiers.new("restore_fx", "NODES")
        md.node_group = g
        W.vfx.append((ob, md, veg))
    W.vfx_ids = ids
    # the rim: every material of the rising world glows gold where its block is still rising (restore_f < 1)
    done = set()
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
            mr = nt.nodes.new("ShaderNodeMapRange")              # 0.004..0.97 rising: rim 4.0 -> 0 as it settles
            mr.clamp = True
            mr.inputs["From Min"].default_value = 0.5
            mr.inputs["From Max"].default_value = 0.985
            mr.inputs["To Min"].default_value = 4.0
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
            b.inputs["Emission Color"].default_value = hexc("#FFE6A8")
            nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])


def void_fx_set(W, R, Wd, cx, cy):
    for ob, md, veg in W.vfx:
        ins = md.properties.inputs if hasattr(md, "properties") else None
        for k, v in (("R", R), ("Wd", Wd), ("Cx", cx), ("Cy", cy), ("veg", veg)):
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
        bpy.ops.mesh.primitive_plane_add(size=0.09, location=(0, 0, -900))
        ob = bpy.context.active_object
        ob.name = f"petal_{i}"
        ob.data.materials.append(m)
        ob.visible_shadow = False
        E.petals.append((ob, Vector((rng.uniform(-9, 9), rng.uniform(-9, 9), rng.uniform(0.3, 5.5))),
                         rng.uniform(0, 6.28), rng.uniform(0.35, 0.8), rng.uniform(0.2, 0.45)))


# ------------------------------------------------------------------ per frame
def apply(E, t, shot=None):
    shot = shot or which(t)[0]
    F3, P7 = E.F3, E.P7
    world = shot in ("S8", "S9")
    P7.set_world(E, False)
    E.I.void.hide_render = True
    E.sc.world = E.morning_world if world else E.island_world
    E.I.sun.hide_render = world
    E.W.sun.hide_render = not world
    E.key.hide_render = world
    abyss = shot in ("S1", "S5", "S6", "S7") or shot == "S4"
    E.fog.hide_render = not abyss
    dens = 0.010
    if shot == "S1":                                        # out of 3/5's last mist: thick, clearing as we rise
        dens = lerp(0.058, 0.012, ss(0.0, 3.5, t))
    if shot == "S7":
        dens = lerp(0.012, 0.03, ss(T["s7"], T["s8"], t))
    E.fog_mat.inputs["Density"].default_value = dens
    E.sc.cycles.blur_glossy = 0.0
    cast(E, t, shot)
    cell(E, t, shot)
    restore(E, t, shot)
    look = camera(E, t, shot)
    bpy.context.view_layer.update()
    if not world:                                           # the key rides with the camera (as parts 7-9 did)
        cl = E.cam.matrix_world.translation
        fwd = E.cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
        E.key.location = cl + Vector((0.4, 0.0, 1.2))
        E.key.rotation_euler = (cl + fwd * 5.0 - E.key.location).to_track_quat("-Z", "Y").to_euler()
    return look


# ---- Steve
def steve_pose(E, t, shot):
    from pose import pose
    from ep09_new import flat, unflat
    S = E.S
    sp = flat(E.lib["idle (Benly 2.2)"])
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
        reach = ss(T["s5"] + 0.35, T["s5"] + 0.9, t)
        pz = {"chest_lean": -8 * d, "head_nod": -38 * d + 10 * reach, "head_turn": 0,
              "arm_sl": {"fwd": lerp(62, 112, reach), "out": lerp(14, -2, reach), "elbow": 13},   # down over the edge
              "arm_sr": {"fwd": lerp(30, 58, d), "out": 22 * d, "elbow": lerp(18, 50, d)},       # braced on the planks
              "leg_sl": {"fwd": -4 * d}, "leg_sr": {"fwd": 4 * d}}
        yaw = -90.0
        p = POS["S"] + Vector((lerp(0.0, 0.6, d), -0.25 * d, 0.16 * d))
    for k, v in flat(pz).items():
        sp[k] = v
    pose(S.arm, unflat(sp))
    S.holder.rotation_mode = "QUATERNION"
    S.holder.rotation_quaternion = Quaternion((0, 0, 1), math.radians(yaw)) @ Quaternion((1, 0, 0), math.radians(lean))
    S.holder.location = p + Vector((0, nz, 0))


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
    for tb in (1.9, 4.6, T["s2"] + 1.1, T["s3"] + 0.05, T["s4"] + 1.0, T["s9"] + 2.3, T["s9"] + 3.7):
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
                pz[side] = {"fwd": lerp(pz[side]["fwd"], 62, hold), "out": lerp(pz[side]["out"], -11, hold)}
            pz["head_nod"] = lerp(pz["head_nod"], 16, hold)
        # his body: pitched forward along the arc, then turning onto his back after the catch
        back = ss(T["catch"] + 0.4, T["s7"] + 0.6, t)
        drift = 4 * math.sin(t * 0.5)
        pitch = lerp(lerp(0, 28, c), -72 + drift, back)
        if t >= T["s7"]:                                     # the upward wind lifts his arms a little
            lift = 6 + 3 * math.sin(t * 1.1)
            for side in ("arm_sl", "arm_sr"):
                pz[side]["fwd"] = pz[side]["fwd"] + lift
        q = Quaternion((0, 0, 1), math.radians(yaw + 12 * back)) @ Quaternion((1, 0, 0), math.radians(-pitch))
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
    # ---- Steve
    if world:
        steve_world(E, t)
    else:
        steve_pose(E, t, shot)
    steve_face(E, steve_face_at(E, t), E.mouth.get("steve", {}).get(f_render))
    # ---- the Noob
    if world:
        N.root.location = Vector((5, 0, -500))
    else:
        loc, q, pz, hold, yaw = noob_state(E, t)
        pz["root_yaw"] = yaw
        pose_noob(N, pz)
        if q is not None:
            N.root.rotation_mode = "QUATERNION"
            N.root.rotation_quaternion = q
        else:
            N.root.rotation_mode = "XYZ"
        N.root.location = loc
        face = noob_face_at(E, t)
        for kk in ("both_bo", "both_bm", "both_bi"):         # clean ovals (no lower-lid V)
            face[kk] = 0.0
        ts = ss(T["s2"] + 1.4, T["s2"] + 2.0, t) * (1 - ss(T["noob_player_end"] + 0.4, T["s3"] + 0.4, t))
        if T["s4"] <= t < T["push"]:
            ts = ss(T["s4"], T["s4"] + 0.35, t) * (1 - ss(T["s4"] + 0.75, T["s4"] + 1.0, t))
        if ts > 0:                                           # his eyes go to Steve first (then the head follows)
            face["both_px"] = -1.3 * ts                     # (+ is the face image's right: his left)
        noob_face(E, face, E.mouth.get("noob", {}).get(f_render))
    # ---- Patch: beside Steve's shoulder until the light; zips down by his face on the dive; with him after
    vals = dict(PD)
    vals.update({"open": 1.0, "sad": 0.25, "squint": 0.0, "wide": 0.0, "smile": 0.0, "scan": 0.0})
    hs = P6._head(S.face, S.holder)
    if world:
        loc = hs + Vector((-0.2, 0.75, 0.25)) + Vector((0, 0, 0.04 * math.sin(t * 2.6)))
        vals.update({"open": 0.62, "sad": 0.55})
        yaw_p = math.radians(-60)
    else:
        loc = POS["S"] + Vector((-0.45, 0.95, 1.55)) + Vector((0, 0, 0.05 * math.sin(t * 3.0)))
        if t >= T["s3"]:
            vals.update({"wide": ss(T["s3"] + 0.1, T["s3"] + 0.4, t)})
        if T["push"] - 0.2 <= t < T["s5"]:                   # silent disbelief: the eye flickers
            vals["open"] = 0.55 + 0.45 * (math.sin(t * 31.0) > -0.3)
            vals["wide"] = 1.0
        if t >= T["s5"]:                                     # down beside his face, eye flickering wildly
            z = ss(T["s5"] + 0.1, T["s5"] + 0.55, t)
            loc = loc.lerp(hs + Vector((-0.35, 0.55, 0.25)), z)
            vals["open"] = 0.4 + 0.6 * (math.sin(t * 47.0) > -0.2)
            vals["wide"] = 1.0
        d = Vector((-1.0, -0.15, -0.35 if t >= T["s4"] else -0.2))
        yaw_p = math.atan2(d.x, -d.y)
    Pt.root.location = loc
    Pt.root.rotation_euler = (math.radians(-6), 0, yaw_p)
    for o in Pt.col.objects:
        o.hide_render = False
    Pt.beam.hide_render = True
    set_patch(Pt, vals)
    for side in ("l", "r"):
        Pt.fins[side].rotation_euler = (math.radians(14 * math.sin(t * 12.0)), 0, 0)
    E.patch_at = loc


def steve_world(E, t):
    """Shot 9 (and hidden in shot 8): alone in the clearing, lowering the arm he shielded his eyes with, looking round."""
    from pose import pose
    from ep09_new import flat, unflat
    S = E.S
    sp = flat(E.lib["idle (Benly 2.2)"])
    u = ss(T["s9"] + 0.3, T["s9"] + 1.8, t)
    look = math.sin(math.pi * ss(T["s9"] + 1.6, T["end"] - 0.3, t))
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
    if t >= T["push"]:
        u = ss(T["push"], T["catch"], t)
        chest_meet = E.meet_chest
        p = p.lerp(chest_meet, u)
    return p


def cell(E, t, shot):
    N = E.N
    world = shot in ("S8", "S9")
    hide = world
    E.cell.hide_render = E.cell_head.hide_render = hide
    E.cell_glow.hide_render = hide
    if hide:
        E.star.hide_render = True
        for ob, *_ in E.static:
            ob.hide_render = True
        return
    bpy.context.view_layer.update()
    tq = N.torso.matrix_world.to_quaternion()
    chest = N.torso.matrix_world @ Vector((0, 0, 1.15))
    front = tq @ Vector((0, -1, 0))
    held = chest + front * CUBE_IN_FRONT
    att = ss(T["catch"] - 2 / FPS, T["catch"], t)            # the Child Of: 0 -> 1 on the catch frame
    p = cube_center(E, t).lerp(held, att) if att > 0 else cube_center(E, t)
    E.cell.location = p
    spin = Quaternion((0, 0, 1), 0.35 * math.sin(t * 0.5)) @ Quaternion((1, 0, 0), 0.12 * math.sin(t * 0.8))
    q = spin.slerp(tq, att) if att > 0 else spin
    E.cell.rotation_quaternion = q
    E.cell_head.location = p
    hy = q                                                   # the head inside faces out (its face is seen)
    E.cell_head.rotation_quaternion = hy
    # the head's face: softly sad; it closes its eyes on the embrace
    from faceplate import NOOB_EYES, NOOB_EYE_DEFAULTS, NOOB_MOUTH
    f = E.cell_face
    shut = ss(T["catch"] + 0.4, T["catch"] + 1.4, t)
    for e in NOOB_EYES:
        for k, v in NOOB_EYE_DEFAULTS.items():
            f[f"{e}_{k}"] = v
        f[f"{e}_h"] = 1.55
        f[f"{e}_ti"] = lerp(-0.3, 0.15, shut)
        f[f"{e}_open"] = 1.0 - shut
    for k, v in NOOB_MOUTH.items():
        f[k] = v
    f["m_o"] = 0.0
    f["m_w"] = 1.5
    f["m_arch"] = lerp(0.12, -0.35, shut)
    # its light: a crystal heartbeat pulse; the white-out over the last 36 frames of shot 7
    beat = 0.0
    for tb in (0.6, 2.2, 3.8, 5.4, T["s2"] + 1.2, T["catch"]):
        s = t - tb
        if 0 <= s < 0.8:
            beat = max(beat, math.exp(-s / 0.18) + 0.7 * math.exp(-max(0, s - 0.29) / 0.18) * (s > 0.29))
    w0 = T["s8"] - 36 / FPS
    wo = ss(w0, T["s8"], t)
    energy = 5.0 + 4.0 * beat
    if t >= w0:                                              # 5 W -> 80 W -> 2,500 W, exponential
        energy = 5.0 * (500.0 ** wo)
    E.cell_glow.data.energy = energy
    E.cell_glow.location = p
    E.cell_em.inputs["Strength"].default_value = 2.6 + 1.6 * beat + 40 * wo ** 3
    r = 0.02 + 2.8 * wo ** 3
    E.star.location = p
    E.star.scale = (r, r, r)
    E.star.hide_render = wo < 0.25
    # the magenta static: only while it hovers alone (shots 1-3)
    on = 1 - ss(T["s4"], T["push"], t)
    for ob, ph, ox, oy, sz, sp_ in E.static:
        k = ((t * sp_ * 0.5 + ph) % 1.0)
        vis = on > 0.02 and (math.sin(t * 23 + ph * 40) > -0.2)
        ob.hide_render = not vis
        ob.location = p + Vector((ox, oy, 0.25 + 2.4 * k))
        s_ = sz * (1 - k) * on
        ob.scale = (s_, s_, s_)
        ob.rotation_euler = (math.pi / 2, 0, ph * 6)
    E.wo = wo


# ---- the world restored
def restore(E, t, shot):
    world = shot in ("S8", "S9")
    W = E.W
    s = max(0.0, t - T["s8"])
    u = s / 6.5
    R = 7.0 + 300.0 * u ** 1.6 if u < 1 else 1e5
    if not world:
        R = 0.0
    void_fx_set(W, R, 4.0 + 0.1 * min(R, 400), WORLD_AT.x + CLEAR.x, WORLD_AT.y + CLEAR.y)
    E.wave_ring.hide_render = not world or u >= 1
    if not E.wave_ring.hide_render:
        E.wave_ring.scale = (R, R, 1.0)
        E.wave_ring.location = E.clear_pt + Vector((0, 0, 1.2))
    if hasattr(W, "water"):
        W.water.hide_render = not world or R < 60
    if hasattr(W, "clouds"):
        W.clouds.hide_render = not world
    for ob, p0, ph, sw, fall in E.petals:                   # shot 9's petals drifting across the clearing
        if shot != "S9":
            ob.hide_render = True
            continue
        ob.hide_render = False
        x = p0.x + 0.6 * t + 0.4 * math.sin(t * sw + ph)
        x = (x + 9) % 18 - 9
        z = p0.z - fall * (t - T["s9"]) + 0.15 * math.sin(t * 1.7 + ph)
        z = z % 5.5 + 0.2
        ob.location = E.clear_pt + Vector((x, p0.y, z))
        ob.rotation_euler = (t * sw * 2 + ph, t * sw * 1.3, ph)


# ------------------------------------------------------------------ cameras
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
    if shot == "S1":                                         # 35 mm crane up out of the abyss to the ledge
        cp = E.cell.location.copy()
        k = ss(0.0, 6.0, t)
        loc = Vector((CANYON_X + 0.6, edge.y - 12.5 + 2.0 * k, lerp(edge.z - 16.0, edge.z + 0.4, k ** 0.9)))   # the chasm's open mouth
        tgt = cp.lerp(edge + Vector((0, 0, 1.0)), 0.25 + 0.3 * k)
        y1, p1, r1 = handheld(t, 0.08)
        set_cam(E, loc, tgt, 35, 5.6, (cp - loc).length, yaw=y1, pitch=p1)
        look_["unsink"] = 1.0 - ss(0.0, 1.4, t)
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
    if shot == "S4":                                         # 28 mm side profile along the edge, tracking him out
        px = N.root.location.x
        loc = Vector((lerp(POS["N"].x + 1.2, px + 1.6, ss(T["push"], T["s5"], t)), POS["N"].y - 7.6, edge.z + 1.6))
        tgt = Vector((lerp(POS["N"].x - 1.8, px - 2.2, ss(T["push"], T["s5"], t)), POS["N"].y,
                      lerp(edge.z + 0.6, N.root.location.z - 0.4, ss(T["push"], T["s5"], t))))
        y1, p1, r1 = handheld(t, 0.06)
        set_cam(E, loc, tgt, 28, 8.0, (hn - loc).length, yaw=y1, pitch=p1)
        return look_
    if shot == "S5":                                         # 35 mm high angle past Steve, level, pitched down 45
        base = POS["S"] + Vector((0.6, -0.1, 0))
        loc = base + Vector((2.3, 0.35, 3.7)) + Vector((-0.12 * u, 0, -0.08 * u))
        fwd = Vector((-1.0, -0.06, 0.0)).normalized()
        tgt = loc + Vector((fwd.x, fwd.y, -1.15)) * 4.0    # ~49 deg down over him and the edge, no roll
        set_cam(E, loc, tgt, 35, 6.0, (hs - loc).length, yaw=handheld(t, 0.05)[0])
        return look_
    if shot == "S6":                                         # 40 mm orbit round him in the air (120 deg)
        c = N.torso.matrix_world @ Vector((0, 0, 1.0))
        a = math.radians(lerp(125, 245, u))                    # round his front (he faces -x), below him
        loc = c + Vector((math.cos(a) * 4.3, math.sin(a) * 4.3, -0.9 + 0.4 * u))
        set_cam(E, loc, c + Vector((0, 0, 0.1)), 40, 4.0, (c - loc).length, yaw=handheld(t, 0.04)[0])
        return look_
    if shot == "S7":                                         # 50 mm MCU tracking down beside him, falling
        c = N.torso.matrix_world @ Vector((0, 0, 1.4))
        up = N.torso.matrix_world.to_quaternion() @ Vector((0, -1, 0))   # his front (he lies on his back: up-ish)
        side = up.cross(Vector((0, 0, 1)))
        if side.length < 0.1:
            side = Vector((0, 1, 0))
        side.normalize()
        head = P6._head(N.face)
        hd = (head - c).normalized()                          # his head at the top of the frame
        loc = c + up * 3.1 + side * 0.9 - hd * 0.3
        tgt = c.lerp(head, 0.4)
        set_cam(E, loc, tgt, 50, 2.8, (tgt - loc).length, yaw=handheld(t, 0.03)[0], up=hd)
        look_["white"] = ss(T["s8"] - 10 / FPS, T["s8"], t)
        look_["bloom"] = E.wo
        return look_
    if shot == "S8":                                         # 24 mm aerial pull-back over the ring
        c = E.clear_pt
        k = ss(T["s8"], T["s9"], t)
        loc = c + Vector((lerp(-4.0, -34.0, k), lerp(-9.0, -78.0, k ** 0.9), lerp(6.0, 48.0, k ** 0.85)))
        tgt = c + Vector((0, lerp(0, 14, k), lerp(0.5, 0.0, k)))
        set_cam(E, loc, tgt, 24, 16.0, None, yaw=handheld(t, 0.03)[0])
        look_["from_white"] = 1.0 - ss(T["s8"], T["s8"] + 1.1, t)
        look_["clean"] = True
        return look_
    # S9: a slow 35 mm descent into the clearing, then the empty grass beside him
    c = E.steve_spot
    k = ss(T["s9"], T["s9"] + 2.6, t)
    loc = c + Vector((lerp(-7.0, -4.2, k), lerp(-16.0, -6.4, k), lerp(9.0, 1.6, k)))
    tgt = c + Vector((0, 0, lerp(0.4, 1.2, k))) + Vector((lerp(0, -0.6, ss(T["end"] - 2.2, T["end"] - 1.2, t)),
                                                        lerp(0, -1.4, ss(T["end"] - 2.2, T["end"] - 1.2, t)), 0))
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
    else:
        import ep10_p4_build as P4
        P4.finish(path, mist_path)
    im = Image.open(path).convert("RGB")
    a = np.asarray(im, np.float32) / 255.0
    if look.get("unsink"):                                   # out of 3/5's last mist (its own colour)
        k = look["unsink"]
        bg = np.array([0.105, 0.05, 0.19], np.float32)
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
    loc, q, pz, hold, yaw = noob_state(E, T["catch"])
    pz["root_yaw"] = yaw
    pose_noob(N, pz)
    N.root.rotation_mode = "QUATERNION"
    N.root.rotation_quaternion = q
    N.root.location = loc
    bpy.context.view_layer.update()
    tq = N.torso.matrix_world.to_quaternion()
    E.meet_chest = N.torso.matrix_world @ Vector((0, 0, 1.15)) + (tq @ Vector((0, -1, 0))) * CUBE_IN_FRONT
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
    E = build(tl, a.tex_dir, a.assets, a.res, a.samples)
    E.null_c = Vector((-14.0, -27.6, 14.0))
    E.patch_at = POS["S"]
    E.wo = 0.0
    E.mouth = {}
    if os.path.exists(a.voice):
        from ep09_new import _lipsync
        E.mouth = _lipsync(tl, a.voice)
    prepare(E)
    sc = E.sc
    out = os.path.abspath(a.out_dir)
    os.makedirs(out, exist_ok=True)
    mist_dir = os.path.join(out, "_mist")
    os.makedirs(mist_dir, exist_ok=True)
    of = sc.compositing_node_group.nodes[sc["mist_node"]]
    of.directory = mist_dir + os.sep
    of.file_name = "m"
    state = {"look": {}}

    def handler(scene, depsgraph=None):
        apply(E, (scene.frame_current + scene.frame_subframe - 1) / FPS)

    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.frame_change_pre.append(handler)
    if a.times:
        frames = [int(round(float(x) * FPS)) + 1 for x in a.times.split(",")]
    else:
        frames = list(range(1, n_frames + 1))
        k, n = (int(x) for x in a.shard.split("/"))
        per = (len(frames) + n - 1) // n
        frames = frames[k * per:(k + 1) * per]
    print("rendering", len(frames), "frames")
    for f in frames:
        dst = os.path.join(out, f"{f:04d}.png")
        if os.path.exists(dst) and not a.times:
            continue
        t = (f - 1) / FPS
        sc.frame_set(f)
        look = dict(apply(E, t))                              # the frame's own look (not a motion-blur sub-frame's)
        sc.render.filepath = dst
        bpy.ops.render.render(write_still=True)
        cand = sorted((os.path.join(mist_dir, x) for x in os.listdir(mist_dir)), key=os.path.getmtime)
        finish(E, dst, cand[-1] if cand else "", look, t)
        for x in cand:
            if os.path.exists(x):
                os.remove(x)
        print("FRAME", f, which(t)[0], flush=True)


if __name__ == "__main__":
    main()
