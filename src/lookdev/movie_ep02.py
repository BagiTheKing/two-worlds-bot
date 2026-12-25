"""The movie, chapter 2 ("The Plan"), in the new look and in 16:9.

It picks up on Episode 1 v10's last frame (movie_ep01_v10: the 3D rift and its eye, the same camera, the
same dusk light and glow): the eye narrows, shuts, the rift snaps shut, the day comes back; then the two of
them in v10's own framings (its two-shot, its close-up on Steve), where v10 leaves them; the same meadow
plant for plant, the same floating oak, its chunks where they fell: Steve's plan (a portal home, built block by block on the
place sounds), the Noob and the button. v5 (the creator's corrections, story/movie/fixes_2026-11-23.md):
the zombies come through close and scary (a hand through the swirl, a head, red eyes; one locks on Steve
and lunges); the cube that kills the Noob seen leaving the portal, in slow motion, his parts flying clear
of the tree; the button seen driving the portal before Plan B; a slow-motion swing and the button
shattering close; the suck, the last zombie clinging to the frame; then the dragon: its shadow over the
meadow, the dive, the clinging zombie snatched, the circle, "Whoa! Is that a dragon?...", "Yes.", its
roar, "Into the portal. Now!", the run and the jump, the dragon diving in after them. Sound and timing:
episodes/movie_ep02_the_plan.json (the v5 sound preview passed review, movie/ep02_v5).

    python src/lookdev/movie_ep02.py TIMELINE VOICE TEX_DIR ASSETS OUT_DIR [--times 1.0,5.0] [--res 720]
"""
import argparse
import json
import math
import os
import random

import numpy as np
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import movie_ep00 as M                                                # noqa: E402
import movie_ep01 as E1                                               # noqa: E402
import movie_ep01_v10 as T                                            # noqa: E402  chapter 1 as the creator has it
from ep10_entrance import FPS, back_out, lerp, ss                    # noqa: E402
from kit.timeref import spread                                        # noqa: E402

B = M.B
STEVE0 = E1.STEVE2                         # where chapter 1 leaves Steve
NOOB0 = T.LAND                             # and the Noob (where v10's uppercut hop lands him)
V10_END = 48.0                             # chapter 1 v10's length: our t = 0 is its t = 48
V10B = {}


def _v10_beats():
    if not V10B:
        tl = json.load(open(os.path.join(HERE, "..", "..", "movie", "ep01_v10", "timeline.json")))
        V10B.update({k: tuple(v) for k, v in tl["beats"].items()})
        V10B["_tl"] = tl
    return V10B


class InV10:
    """Chapter 1 v10's beats in the shared table for a moment (its functions read them by name)."""
    def __enter__(self):
        self.saved = dict(B)
        B.clear()
        B.update(_v10_beats())

    def __exit__(self, *a):
        B.clear()
        B.update(self.saved)
PORTAL = Vector((-3.8, 3.8, 0.0))          # the portal's foot (its frame 6 wide, 8 tall, facing -y)
PW, PH = 6, 8
BUILD_AT = Vector((-0.2, 2.2, 0.0))        # where Steve builds from: just right of the frame, placing to his left
STEVE_REST = Vector((1.75, -0.45, 0.0))    # afterwards he goes to lean by the oak
PILLAR = Vector((0.5, -0.5, 0.0))          # the button's stone (a block: x 0..1, y -1..0)
NOOB_BTN = Vector((1.75, -0.05, 0.0))      # the Noob at the button: just off the stone (x 0.5..1.5), his right hand over it
PAD = Vector((2.6, -3.0, 0.0))             # the respawn pad
STEVE_DONT = Vector((-0.6, 1.0, 0.0))      # Steve after his two steps back
STEVE_DODGE = Vector((-1.6, -1.6, 0.0))    # where the chaos pushes him
STEVE_SMASH = Vector((-0.05, -0.1, 0.0))  # Steve at the button (west of it, facing +x)
STEVE_TIRED = Vector((-0.9, -1.9, 0.0))    # after it, he staggers back a few steps (clear of the Noob's way to the portal)
NOOB_PORTAL = Vector((0.0, 2.6, 0.0))      # "Hi!": at the portal's right edge, so a camera sees his face and the portal
MIRROR_CAM = Vector((-3.0, 0.0, 0.0))      # "Hi!": front-left of him, seeing into the portal
WAVED_CAM = Vector((0.0, -2.2, 0.0))       # "It waved back": close on him, the portal (and the figure) behind
NOOB_WATCH = Vector((1.9, -0.6, 0.0))
BUILD_CAM = Vector((-0.6, -5.0, 0.0))      # the build's camera (the frame, Steve at its end, the button, the Noob)      # where the Noob watches the building from     # the Noob in front of the dark portal, at its right
ZOMBIES = [  # (out of the portal at x, where it goes after stepping out, where the chaos takes it)
    (-4.4, Vector((-4.8, 0.6, 0)), Vector((-4.7, -0.5, 0))),     # the first: the hand through the swirl
    (-3.0, Vector((-3.0, 1.7, 0)), Vector((-3.4, -3.4, 0))),     # the eager one: locks on Steve, lunges
    (-2.2, Vector((-2.0, -0.4, 0)), Vector((-5.0, -2.4, 0))),
    (-4.1, Vector((-5.2, 2.2, 0)), None),                        # pulled through on the button's flashes
    (-2.7, Vector((-2.3, 2.6, 0)), None),                        # ... the last one: it clings to the frame
]
ZH = 2.35                                  # tall (the creator: "tall, hunched, ragged skin, glowing red eyes")
STEVE_BACKED = Vector((0.45, 2.2, 0.0))   # where Steve backs off to from the lunge
NOOB_NEAR = Vector((-0.27, -0.64, 0.0))    # beside Steve as they face the dragon (north-east of him), not in his line    # the Noob comes over to Steve after the suck
DRAGON_SCALE = 1.6                          # the creator: massive (wings folded near the oak and into the portal)
STEVE_D = Vector((-2.4, -6.6, 0.0))         # they back well away from the dragon, straight back from the portal (west of
NOOB_D = Vector((-1.2, -5.7, 0.0))          # the oak: nothing between them and the top of the portal)


def b(name, i=0):
    return B[name][i]


def gp(E, v):
    return Vector((v.x, v.y, E.ground(v.x, v.y)))


# ------------------------------------------------------------------ the build
def build(tl, tex_dir, assets, res, samples):
    # the clearings keep their first coordinates: the plants come from one random sequence, and moving one
    # clearing reshuffles the grass in every shot (already-rendered shots are reused)
    clear = [(STEVE0.x, STEVE0.y, 1.3), (NOOB0.x, NOOB0.y, 1.2), (BUILD_AT.x, BUILD_AT.y, 1.4),
             (PILLAR.x + 0.5, PILLAR.y + 0.5, 1.2), (1.2, -0.05, 1.0), (PAD.x, PAD.y, 1.6),
             (STEVE_DONT.x, STEVE_DONT.y, 1.2), (STEVE_DODGE.x, STEVE_DODGE.y, 1.4), (-1.9, 2.4, 1.4),
             (-3.8, 3.8, 3.6), (-3.8, 1.8, 2.6), (-5.0, 0.4, 1.2), (-2.8, -0.4, 1.2), (-0.2, 1.0, 1.2),
             (-3.6, -1.2, 1.2), (-1.0, -2.4, 1.2), (0.6, -2.0, 1.0), (1.0, 0.75, 1.2), (0.1, 0.05, 1.3),
             (2.0, -6.5, 2.4), (-1.0, -7.5, 2.4), (4.0, -4.5, 1.6), (-6.0, -2.0, 1.6), (3.0, 1.8, 1.4), (-0.6, -3.6, 1.6),
             (-6.8, -1.4, 1.8), (-5.6, -0.8, 1.6), (-7.2, -3.4, 2.0), (-4.6, -0.2, 1.6), (0.8, 1.2, 1.4),
             (NOOB_WATCH.x, NOOB_WATCH.y, 1.0), (-5.0, -2.6, 1.6), (-4.2, -5.2, 1.6), (-4.6, -2.0, 1.4), (-0.3, 2.9, 1.0), (-1.4, -4.4, 1.6), (-0.6, -5.0, 1.6), (-0.9, -4.6, 1.4), (STEVE_REST.x, STEVE_REST.y, 1.0), (STEVE_TIRED.x, STEVE_TIRED.y, 1.2), (0.2, 3.0, 1.2), (-0.3, -4.7, 1.6), (1.2, 5.2, 1.4), (-4.4, 1.8, 1.4), (-3.6, -5.4, 1.6), (3.4, -1.0, 1.2), (-0.8, -6.6, 1.6), (-3.2, 2.0, 1.2), (3.6, -1.4, 1.2), (0.2, -1.6, 1.2)]
    # chapter 1's meadow plant for plant (its clearings, so the same random sequence), then our own clearings
    # taken out of it whole plant by whole plant
    E = M.build_forest(tl, tex_dir, assets, res, samples, drop_trees=[(M.NEAR_OAK[0], M.NEAR_OAK[1])], clear=E1.CLEAR)
    _clear_more(E, clear)
    E.tl = tl
    E.tex_dir = tex_dir
    E.noob0 = gp(E, T.NOOB0)
    E.talk = gp(E, T.TALK)
    E.hit = gp(E, T.HIT)
    E.land = gp(E, T.LAND)
    E.stop = gp(E, T.STEVE_PATH[-1])
    E1._oak(E, assets)                      # the same oak; its lowest log is gone (the tree floats)
    E.log_mat = E.log0.data.materials[0] if E.log0.data.materials else None
    E.log0.hide_render = True
    E1._decal(E, assets)
    E.shell.hide_render = True
    T._chunks(E)                            # the burst's chunks, where they fell
    T._rift(E)                              # chapter 1 v10's rift and eye
    T._lights(E)                            # its magenta light and violet fill
    E.rift.location, E.rift.scale = E.rift_at, (1, 1, 1)
    bpy.context.view_layer.update()
    E.core0 = E.eye3d.matrix_world.translation.copy()      # the eye's core (8B's camera aims at it)
    E.sun0 = E.W.sun.data.energy
    E.key0 = (E.key.data.energy, tuple(E.key.data.color))
    from props import sprite_item, hold
    pk = sprite_item("iron_pickaxe", os.path.join(assets, "mcprep", "resourcepacks", "mcprep_default", "assets",
                                                  "minecraft", "textures", "item"), px=0.072)
    hold(E.S.arm, pk, "sr", up=25, face=60, collection=[E.S.rig])
    E.P.root.location = (0, 0, -500)
    _portal(E, assets)
    _button(E, assets)
    _pad(E, assets)
    _junk(E, assets)
    _zombies(E, assets)
    _burst(E)
    _dragon(E, assets)
    _finish_materials(E)
    _ripple(E)
    E.sc.render.motion_blur_shutter = 0.28                 # fast props stay readable
    E.mats_sky = {}
    return E


def _clear_more(E, spots):
    """Our clearings: every plant (a connected piece of the plants mesh) with a face inside one goes."""
    import bmesh
    ob = E.W.plants
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    mw = ob.matrix_world
    bm.faces.ensure_lookup_table()
    seen, kill = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        isl, st = [], [f]
        seen.add(f.index)
        while st:
            g = st.pop()
            isl.append(g)
            for v in g.verts:
                for h in v.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        st.append(h)
        hit = False
        for g in isl:
            c = mw @ g.calc_center_median()
            if any(math.hypot(c.x - x, c.y - y) < r for x, y, r in spots):
                hit = True
                break
        if hit:
            kill.extend(isl)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def _blockmat(name, assets, tex, rough=0.6, spec=0.3):
    from world import material
    B_ = os.path.join(assets, "mcprep", "resourcepacks", "mcprep_default", "assets", "minecraft", "textures", "block")
    return bpy.data.materials.get(name) or material(name, os.path.join(B_, tex), rough=rough, spec=spec)


def _cube(E, name, size, mat, col=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (size, size, size) if not isinstance(size, tuple) else size
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.cube_project(cube_size=1.0 / (size if not isinstance(size, tuple) else max(size)))
    bpy.ops.object.mode_set(mode="OBJECT")
    if mat is not None:
        ob.data.materials.append(mat)
    ob.location = (0, 0, -300)
    return ob


def _uv_full(ob):
    """Every face shows the whole texture (a block's face)."""
    me = ob.data
    uv = me.uv_layers[0]
    for p_ in me.polygons:
        for k, li in enumerate(p_.loop_indices):
            uv.data[li].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[k % 4]


def _portal(E, assets):
    """The portal Steve builds: the finale's portal (portal.py) as a 6x8 obsidian frame. Its blocks arrive
    one by one on the place sounds; its membrane flashes, swirls, goes dark, and lets the figure be seen."""
    from portal import build_portal
    E.PP = build_portal(E.sc, assets, at=tuple(gp(E, PORTAL)), w=PW, h=PH, name="plan_portal")
    # the order Steve places them: the bottom row from his end (right to left), the left side up, the top
    # (left to right), the right side down: he walks one way, then back, never doubling back
    cells = [(i, 0) for i in range(PW - 1, -1, -1)] + [(0, j) for j in range(1, PH)] + [(i, PH - 1) for i in range(1, PW)] + \
            [(PW - 1, j) for j in range(PH - 2, 0, -1)]
    home = {tuple(round(v, 3) for v in ob["home"]): ob for ob in E.PP.blocks}
    E.portal_order = [home[(round(i - PW / 2 + 0.5, 3), 0.0, round(j + 0.5, 3))] for i, j in cells]
    # the membrane: see-through when dark (the figure is behind it); a value node drives it
    m = E.PP.membrane.data.materials[0]
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    bsdf = nt.nodes["Principled BSDF"]
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    see = nt.nodes.new("ShaderNodeValue")
    see.name = "see"
    see.outputs[0].default_value = 0.0
    nt.links.new(see.outputs[0], mx.inputs[0])
    nt.links.new(bsdf.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    E.portal_see = see
    # its colour dims when it goes dark (the surface itself, not only its glow)
    src = bsdf.inputs["Base Color"].links[0].from_socket
    dim = nt.nodes.new("ShaderNodeMix")
    dim.data_type = "RGBA"
    dim.blend_type = "MULTIPLY"
    dim.inputs[0].default_value = 1.0
    nt.links.new(src, dim.inputs[6])
    dim.inputs[7].default_value = (1, 1, 1, 1)
    nt.links.new(dim.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(dim.outputs[2], bsdf.inputs["Emission Color"])
    E.portal_dim = dim
    E.portal_power = nt.nodes[m["power"]]
    E.portal_flow = nt.nodes[m["flow"]]
    # the flash: a white sheet in the opening
    bpy.ops.mesh.primitive_plane_add(size=1)
    fl = bpy.context.active_object
    fl.name = "portal_flash"
    fm = bpy.data.materials.new("portal_flash")
    fm.use_nodes = True
    fnt = fm.node_tree
    for n_ in list(fnt.nodes):
        fnt.nodes.remove(n_)
    em = fnt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1, 0.96, 1, 1)
    em.inputs["Strength"].default_value = 12.0
    fo = fnt.nodes.new("ShaderNodeOutputMaterial")
    fnt.links.new(em.outputs[0], fo.inputs["Surface"])
    fl.data.materials.append(fm)
    fl.parent = E.PP.root
    fl.location = (0, -0.05, PH / 2)
    fl.rotation_euler = (math.radians(90), 0, 0)
    fl.scale = (PW - 2, PH - 2, 1)
    fl.visible_shadow = False
    E.portal_flash = fl
    E.portal_flash_em = em
    # the room behind the dark surface: a deep purple tunnel, seen only through the opening
    # (its walls face inward; seen from outside they are see-through)
    import bmesh
    bm = bmesh.new()
    x0, x1, z0, z1, d = -PW / 2 + 1, PW / 2 - 1, 1.0, PH - 1.0, 6.0
    vs = [bm.verts.new(v) for v in [(x0, 0.6, z0), (x1, 0.6, z0), (x1, 0.6, z1), (x0, 0.6, z1),
                                    (x0, d, z0), (x1, d, z0), (x1, d, z1), (x0, d, z1)]]
    for f in ((0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (4, 7, 6, 5)):
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.normal_flip()                                        # inward
    me = bpy.data.meshes.new("portal_room")
    bm.to_mesh(me)
    room = bpy.data.objects.new("portal_room", me)
    E.sc.collection.objects.link(room)
    room.parent = E.PP.root
    rm = bpy.data.materials.new("portal_room")
    rm.use_nodes = True
    rnt = rm.node_tree
    for n_ in list(rnt.nodes):
        rnt.nodes.remove(n_)
    geo = rnt.nodes.new("ShaderNodeNewGeometry")
    emr = rnt.nodes.new("ShaderNodeEmission")
    emr.inputs["Color"].default_value = (0.16, 0.03, 0.26, 1)
    emr.inputs["Strength"].default_value = 1.4
    trr = rnt.nodes.new("ShaderNodeBsdfTransparent")
    mxr = rnt.nodes.new("ShaderNodeMixShader")
    ro = rnt.nodes.new("ShaderNodeOutputMaterial")
    rnt.links.new(geo.outputs["Backfacing"], mxr.inputs[0])
    rnt.links.new(emr.outputs[0], mxr.inputs[1])
    rnt.links.new(trr.outputs[0], mxr.inputs[2])
    rnt.links.new(mxr.outputs[0], ro.inputs["Surface"])
    room.data.materials.append(rm)
    room.visible_shadow = False
    room.visible_diffuse = False
    E.portal_room = room
    bl = bpy.data.objects.new("portal_room_light", bpy.data.lights.new("portal_room_light", "AREA"))
    E.sc.collection.objects.link(bl)
    bl.data.size = 3.0
    bl.data.color = (0.9, 0.35, 1.0)
    bl.data.energy = 0.0
    bl.parent = E.PP.root
    bl.location = (0, 5.5, PH / 2)
    bl.rotation_euler = (math.radians(90), 0, 0)                 # shining toward -y, at the figure's back
    bl.visible_camera = False
    bl.visible_glossy = False
    E.portal_room_light = bl


def _button(E, assets):
    st = _blockmat("w_stone_bricks", assets, "stone_bricks.png")
    E.pillar = _cube(E, "button_pillar", 1.0, st)
    _uv_full(E.pillar)
    red = bpy.data.materials.new("button_red")
    red.use_nodes = True
    bs = red.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.75, 0.03, 0.02, 1)
    bs.inputs["Roughness"].default_value = 0.25
    bs.inputs["Emission Color"].default_value = (1.0, 0.05, 0.03, 1)
    bs.inputs["Emission Strength"].default_value = 0.25
    E.button = _cube(E, "button", (0.42, 0.42, 0.16), red)
    E.button_shards = []
    rnd = random.Random(5)
    for k in range(9):
        s = rnd.uniform(0.07, 0.14)
        ob = _cube(E, f"button_shard_{k}", s, red)
        a = rnd.uniform(0, 2 * math.pi)
        v = Vector((math.cos(a) * rnd.uniform(1.2, 2.6), math.sin(a) * rnd.uniform(1.2, 2.6), rnd.uniform(2.0, 4.0)))
        E.button_shards.append((ob, v, Vector((rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-9, 9))), s))
    E.puffs = []                                   # a small dust puff where each block lands
    pm = bpy.data.materials.new("puff")
    pm.use_nodes = True
    pb = pm.node_tree.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.8, 0.8, 0.78, 1)
    pb.inputs["Roughness"].default_value = 1.0
    pb.inputs["Alpha"].default_value = 0.6
    for k in range(8):
        E.puffs.append(_cube(E, f"puff_{k}", 0.09, pm))
    bl = bpy.data.objects.new("button_light", bpy.data.lights.new("button_light", "POINT"))
    E.sc.collection.objects.link(bl)
    bl.data.color = (1.0, 0.08, 0.04)
    bl.data.energy = 0.0
    bl.data.shadow_soft_size = 0.2
    bl.location = (0, 0, -300)
    E.button_light = bl


def _pad(E, assets):
    """The respawn pad: a ring of stone with a glowing cyan rim, flat on the grass."""
    st = _blockmat("w_smooth_stone", assets, "smooth_stone.png")
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.85, depth=0.12)
    pad = bpy.context.active_object
    pad.name = "respawn_pad"
    pad.data.materials.append(st)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.82, minor_radius=0.045, major_segments=32, minor_segments=8)
    rim = bpy.context.active_object
    rim.name = "respawn_rim"
    rmat = bpy.data.materials.new("pad_rim")
    rmat.use_nodes = True
    nt = rmat.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.1, 0.9, 1.0, 1)
    bs.inputs["Emission Color"].default_value = (0.1, 0.9, 1.0, 1)
    bs.inputs["Emission Strength"].default_value = 4.0
    rim.data.materials.append(rmat)
    rim.parent = pad
    rim.location = (0, 0, 0.065)
    E.pad = pad
    E.pad_glow = bs
    E.pad_at = gp(E, PAD) + Vector((0, 0, 0.06))
    pad.location = (0, 0, -300)
    lt = bpy.data.objects.new("pad_light", bpy.data.lights.new("pad_light", "POINT"))
    E.sc.collection.objects.link(lt)
    lt.data.color = (0.2, 0.9, 1.0)
    lt.data.energy = 0.0
    lt.data.shadow_soft_size = 0.5
    lt.parent = pad
    lt.location = (0, 0, 0.4)
    E.pad_light = lt
    # where it comes from: a cyan spark shot out of the portal as it opens, and the beam it lands in
    sm = bpy.data.materials.new("pad_spark")
    sm.use_nodes = True
    snt = sm.node_tree
    for n_ in list(snt.nodes):
        snt.nodes.remove(n_)
    se = snt.nodes.new("ShaderNodeEmission")
    se.inputs["Color"].default_value = (0.3, 0.95, 1.0, 1)
    se.inputs["Strength"].default_value = 30.0
    so = snt.nodes.new("ShaderNodeOutputMaterial")
    snt.links.new(se.outputs[0], so.inputs["Surface"])
    E.spark = _cube(E, "pad_spark", 0.16, sm)
    E.spark.visible_shadow = False
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.8, depth=1.0)
    beam = bpy.context.active_object
    beam.name = "pad_beam"
    bm_ = bpy.data.materials.new("pad_beam")
    bm_.use_nodes = True
    bnt = bm_.node_tree
    for n_ in list(bnt.nodes):
        bnt.nodes.remove(n_)
    be = bnt.nodes.new("ShaderNodeEmission")
    be.inputs["Color"].default_value = (0.3, 0.95, 1.0, 1)
    bt = bnt.nodes.new("ShaderNodeBsdfTransparent")
    bmx = bnt.nodes.new("ShaderNodeMixShader")
    bo = bnt.nodes.new("ShaderNodeOutputMaterial")
    bnt.links.new(bt.outputs[0], bmx.inputs[1])
    bnt.links.new(be.outputs[0], bmx.inputs[2])
    bnt.links.new(bmx.outputs[0], bo.inputs["Surface"])
    beam.data.materials.append(bm_)
    beam.visible_shadow = False
    beam.location = (0, 0, -300)
    lw = bnt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    mul = bnt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    val = bnt.nodes.new("ShaderNodeValue")
    bnt.links.new(lw.outputs["Facing"], mul.inputs[0])
    bnt.links.new(val.outputs[0], mul.inputs[1])
    bnt.links.new(mul.outputs[0], bmx.inputs[0])
    be.inputs["Color"].default_value = (0.75, 0.97, 1.0, 1)
    E.beam_val = val
    E.beam, E.beam_mix, E.beam_em = beam, bmx, be


def _junk(E, assets):
    """What the portal pours out: pink blocks (smaller than the world's), and a red-and-white barrier pole."""
    pink = _blockmat("w_pink_wool", assets, "pink_wool.png", rough=0.9, spec=0.1)
    rnd = random.Random(12)
    E.cubes = []
    n = 12
    launch = spread(b("pour_out") + 1.1, b("hit_see") + 0.4, n)
    for k in range(n):
        s = rnd.uniform(0.32, 0.5)
        ob = _cube(E, f"junk_{k}", s, pink)
        _uv_full(ob)
        land = Vector((rnd.uniform(-6.0, 3.2), rnd.uniform(-4.5, 2.2), 0))
        if (land - Vector((1.2, -0.05, 0.0))).length < 1.0 or (land - PAD).length < 1.2 or (land - PILLAR).length < 1.0:
            land += Vector((0.0, -1.3, 0))
        E.cubes.append({"ob": ob, "s": s, "t0": launch[k], "land": land, "spin": Vector((rnd.uniform(-7, 7), rnd.uniform(-7, 7), rnd.uniform(-4, 4))),
                        "sx": rnd.uniform(-1.6, 1.6), "sz": rnd.uniform(2.0, 5.5), "T": rnd.uniform(0.7, 1.0)})
    # what hits the Noob: a Roblox brick from his world (studded, red plastic)
    rb = bpy.data.materials.new("roblox_brick")
    rb.use_nodes = True
    rbs = rb.node_tree.nodes["Principled BSDF"]
    rbs.inputs["Base Color"].default_value = (0.62, 0.04, 0.03, 1)
    rbs.inputs["Roughness"].default_value = 0.45
    if "Specular IOR Level" in rbs.inputs:
        rbs.inputs["Specular IOR Level"].default_value = 0.35
    hit = _cube(E, "junk_hit", (0.5, 0.5, 0.3), rb)
    bv = hit.modifiers.new("bevel", "BEVEL")
    bv.width = 0.02
    bv.segments = 2
    for i_, (sx_, sy_) in enumerate(((-0.12, -0.12), (0.12, -0.12), (-0.12, 0.12), (0.12, 0.12))):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.075, depth=0.07, vertices=20)
        st_ = bpy.context.active_object
        st_.name = f"junk_hit_stud_{i_}"
        st_.data.materials.append(rb)
        st_.parent = hit
        st_.location = (sx_, sy_, 0.18)
    E.hit_cube = hit
    # the barrier pole: red and white bands
    bpy.ops.mesh.primitive_cube_add(size=1)
    pole = bpy.context.active_object
    pole.name = "barrier_pole"
    pole.scale = (0.14, 0.14, 2.2)
    bpy.ops.object.transform_apply(scale=True)
    pm = bpy.data.materials.new("barrier")
    pm.use_nodes = True
    nt = pm.node_tree
    bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 2.5
    fr = nt.nodes.new("ShaderNodeMath")
    fr.operation = "FRACT"
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (0.85, 0.04, 0.03, 1)
    mix.inputs[7].default_value = (0.92, 0.92, 0.9, 1)
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mul.inputs[0])
    nt.links.new(mul.outputs[0], fr.inputs[0])
    nt.links.new(fr.outputs[0], gt.inputs[0])
    nt.links.new(gt.outputs[0], mix.inputs[0])
    nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.4
    pole.data.materials.append(pm)
    pole.location = (0, 0, -300)
    E.pole = pole


def _zombies(E, assets):
    from mob import build_mob, skin_path, scary_skin
    sk, gl = scary_skin(skin_path(assets), os.path.join(E.tex_dir, "zombie_scary"))
    E.Z = [build_mob(E.sc, f"zombie_{k}", sk, height=ZH, glow_png=gl, glow=8.0) for k in range(len(ZOMBIES))]
    for Z in E.Z:
        Z.root.location = (0, 0, -300)


def _finish_materials(E):
    """Matching the world (the creator, 2026-11-25): the pedestal's stone crisp (pixel sampling, a bump), the button
    matte with a fine bump (not plastic), the Noob matte like Steve (no glossy patches), the dragon darker and scalier."""
    def bump(m, strength, src=None):
        nt = m.node_tree
        bs = nt.nodes.get("Principled BSDF")
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = strength
        if src is None:
            nz = nt.nodes.new("ShaderNodeTexNoise")
            nz.inputs["Scale"].default_value = 60.0
            src = nz.outputs["Fac"]
        nt.links.new(src, bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    for m in E.pillar.data.materials:
        for nd in m.node_tree.nodes:
            if nd.type == "TEX_IMAGE":
                nd.interpolation = "Closest"
                bump(m, 0.2, nd.outputs["Color"])
                break
        bs = m.node_tree.nodes.get("Principled BSDF")
        if bs:
            bs.inputs["Roughness"].default_value = 0.85
    m = E.button.data.materials[0]
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.5
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = 0.25
    bump(m, 0.15)
    seen = set()
    for ob in E.N.root.children_recursive:
        for m in (getattr(ob.data, "materials", None) or []) if ob.type == "MESH" else []:
            if m is None or m.name in seen or not m.use_nodes:
                continue
            seen.add(m.name)
            bs = m.node_tree.nodes.get("Principled BSDF")
            if bs is None:
                continue
            nt_ = m.node_tree
            for ln in list(nt_.links):                 # the pixel finish's per-cell roughness/bump: off (no square shine)
                if ln.to_node == bs and ln.to_socket.name in ("Roughness", "Normal", "Coat Weight", "Specular IOR Level"):
                    nt_.links.remove(ln)
            bs.inputs["Roughness"].default_value = 0.62
            if "Coat Weight" in bs.inputs:
                bs.inputs["Coat Weight"].default_value = 0.0
            if "Specular IOR Level" in bs.inputs:
                bs.inputs["Specular IOR Level"].default_value = 0.25
    for ob in E.N.root.children_recursive:
        if ob.type == "MESH" and "head" in ob.data.name.lower():
            ss_ = ob.modifiers.new("subsurf", "SUBSURF")
            ss_.levels = ss_.render_levels = 2
            wn = ob.modifiers.new("wnormal", "WEIGHTED_NORMAL")
            wn.keep_sharp = True
    for mod_ in [E.button.modifiers.new("bevel", "BEVEL")]:
        mod_.width = 0.025
        mod_.segments = 3
    dm = bpy.data.materials.get("dragon_skin")
    if dm:
        for nd in dm.node_tree.nodes:
            if nd.type == "MIX" and nd.blend_type == "SCREEN":
                nd.inputs[0].default_value = 0.025           # its own dark charcoal scales, high contrast
        bs = dm.node_tree.nodes["Principled BSDF"]
        bs.inputs["Roughness"].default_value = 0.5
        if "Specular IOR Level" in bs.inputs:
            bs.inputs["Specular IOR Level"].default_value = 0.7   # the scales catch the sun (not clay)


def _ripple(E):
    """A bright violet ring spreading on the portal's surface where the dragon's snout goes in."""
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.06, major_segments=48, minor_segments=8)
    ob = bpy.context.active_object
    ob.name = "portal_ripple"
    m = bpy.data.materials.new("portal_ripple")
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.85, 0.45, 1.0, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    ob.data.materials.append(m)
    ob.visible_shadow = False
    ob.location = (0, 0, -300)
    E.ripple, E.ripple_em, E.ripple_mix = ob, em, mx


def _dragon(E, assets):
    from dragon import build_dragon, mc
    E.D = build_dragon(E.sc, assets, scale=DRAGON_SCALE)
    E.D.root.location = (0, 0, -400)
    bpy.ops.mesh.primitive_cube_add(size=1)
    mo = bpy.context.active_object
    mo.name = "dragon_mouth_inside"
    mm = bpy.data.materials.new("dragon_mouth")
    mm.use_nodes = True
    mb = mm.node_tree.nodes["Principled BSDF"]
    mb.inputs["Base Color"].default_value = (0.12, 0.01, 0.02, 1)
    mb.inputs["Roughness"].default_value = 0.6
    mo.data.materials.append(mm)
    mo.parent = E.D.head
    mo.location = mc((0, 4.0, -15))
    mo.scale = (10 / 16, 13 / 16, 2.2 / 16)


def _burst(E):
    """The Noob bursting: his own parts fly; a small dark cube hangs a moment in the middle (Null's cell)."""
    N = E.N
    E.burst_parts = {"torso": N.torso, "neck": N.neck, "arm_sl": N.arms["sl"], "arm_sr": N.arms["sr"],
                     "leg_sl": N.legs["sl"], "leg_sr": N.legs["sr"]}
    E.burst_home = {k: (Vector(o.location), o.rotation_mode, tuple(o.rotation_quaternion)) for k, o in E.burst_parts.items()}
    rnd = random.Random(3)
    # world velocities (m/s): away from the portal, the way the cube was going, and away from the oak (its trunk
    # is at the Noob's back right): nothing flies into the tree
    d = (NOOB_BTN - PORTAL)
    a0 = math.atan2(d.y, d.x)
    E.burst_v = {}
    for k_, name in enumerate(E.burst_parts):
        a = a0 + math.radians(rnd.uniform(-50, 12))
        sp = rnd.uniform(2.2, 3.4)
        E.burst_v[name] = Vector((math.cos(a) * sp, math.sin(a) * sp, rnd.uniform(1.6, 2.8)))
    E.burst_v["neck"] = Vector((math.cos(a0) * 1.6, math.sin(a0) * 1.6, 3.2))
    dm = bpy.data.materials.new("dark_cell")
    dm.use_nodes = True
    bs = dm.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.01, 0.005, 0.015, 1)
    bs.inputs["Roughness"].default_value = 0.3
    bs.inputs["Emission Color"].default_value = (0.6, 0.0, 0.5, 1)
    bs.inputs["Emission Strength"].default_value = 0.35
    bs.inputs["Emission Strength"].default_value = 1.4
    E.dark_cube = _cube(E, "dark_cell", 0.22, dm)


# ------------------------------------------------------------------ the shots
SHOTS = [("eye", "eye"), ("lookup", "look_up"), ("rule", "steve_rule"), ("build", "steve_plan"),
         ("this", "noob_this"), ("dont", "steve_dont"), ("press", "press"), ("open", "portal_open"),
         ("hand", "pour_hand"),                    # close on the swirl: a hand, a head, red eyes
         ("rise", "pour_out"),                     # low: it steps out, towering
         ("cheer", ("pour_out", 1.3)),             # the Noob cheering, two more stepping out behind him
         ("lock", "lunge"),                        # close: the eager one turns its head to Steve, its eyes flare
         ("lunge", ("lunge", 0.6)),                # side on, low: the lunge, Steve recoiling
         ("fear", "steve_back"),                   # over its shoulder: Steve backing off, terrified
         ("hit_see", "hit_see"),                   # the cube leaving the portal at the Noob, who doesn't see it
         ("hit_slow", "hit_slow"),                 # slow motion, close on the Noob: the cube coming
         ("hit", "hit"),                           # the impact; his parts fly clear of the tree
         ("respawn", "respawn"), ("chaos", "chaos"),
         ("cause", "notice"),                      # the button flashes, the portal pulses, one more stumbles out
         ("realize", ("notice", 1.0)),             # Steve's face, lit red by the next flash: he gets it
         ("planb", ("notice", 1.9)), ("dash", "dash"),
         ("windup", "windup"), ("swing", "swing"), ("shatter", ("smash", 0.1)),
         ("suck", "suck"), ("cling", ("suck", 1.8)), ("quiet", "quiet"), ("never", "steve_never"),
         ("shadow", "sky_roar"), ("dive", "dive"), ("catch", "catch"), ("circle", "circle"),
         ("whoa", "noob_dragon"), ("toss", ("noob_dragon", 2.45)), ("dragons_too", ("noob_dragon", 3.0)),
         ("yes", "steve_yes"), ("roar", "dragon_turn"), ("go", "steve_go"), ("run", "run"), ("jump", "jump"),
         ("swirl", ("dive_after", -0.15))]


def shot_bounds():
    out = []
    for name, ref in SHOTS:
        out.append((name, b(ref) if isinstance(ref, str) else b(ref[0]) + ref[1]))
    return out


def which(t):
    bs = shot_bounds()
    for k, (name, t0) in enumerate(bs):
        t1 = bs[k + 1][1] if k + 1 < len(bs) else 1e9
        if t < t1:
            return name, t0, t1
    return bs[-1][0], bs[-1][1], 1e9


def _build_spot(E, t):
    """Where Steve stands as he builds: by the button for its stone and the button, then along the frame's foot,
    just right of the block he is placing (he walks with the work)."""
    pt = place_times()
    # he reaches (Minecraft reach): he stays by the frame's right half and drifts toward the block he places,
    # at a walk (the spot is averaged over a second: no dash from one end of the frame to the other)
    xs = [BUILD_AT.x, BUILD_AT.x] + [_clamp(Vector(ob["home"]).x + Vector(E.PP.root.location).x + 1.4, -2.4, BUILD_AT.x)
                                      for ob in E.portal_order]
    xs = xs[:len(pt)]
    x = float(np.mean([np.interp(t + dt, pt, xs) for dt in np.linspace(-0.5, 0.5, 21)]))
    return Vector((x, BUILD_AT.y, 0.0))


def place_times():
    return spread(b("steve_plan"), b("build") + 2.3, 26)


def z_out(k):
    """When zombie k comes through (its front at the surface)."""
    return [b("pour_hand") + 0.15, b("pour_out") + 0.2, b("pour_out") + 1.05, b("notice") + 0.3, b("notice") + 1.4][k]


def button_flashes():
    """The button is stuck: it blinks, and every blink the portal pulses and pulls something through."""
    return [z_out(k) - 0.1 for k in range(len(ZOMBIES))] + [b("hit_see") + 0.05]


def smash_at():
    return b("smash") + 0.1


def cube_hit_at():
    return b("hit") + 0.04


# ------------------------------------------------------------------ per frame
DAY = {"glow": (255, 240, 220), "power": 30.0, "horizon": (220, 232, 250), "mid": (140, 186, 250), "zenith": (52, 120, 236),
       "fill": 1.1, "fill_col": (186, 206, 240)}
DUSK = {"glow": (236, 190, 230), "power": 8.0, "horizon": (200, 150, 200), "mid": (110, 90, 170), "zenith": (44, 34, 96),
        "fill": 0.8, "fill_col": (176, 150, 220)}


COLD = {"glow": (214, 206, 246), "power": 9.0, "horizon": (176, 172, 220), "mid": (110, 120, 200),
        "zenith": (42, 56, 150), "fill": 0.55, "fill_col": (160, 150, 236)}          # chapter 1 v10's looks
RIFT = {"glow": (236, 190, 236), "power": 8.0, "horizon": (196, 150, 206), "mid": (104, 84, 168),
        "zenith": (40, 30, 92), "fill": 0.5, "fill_col": (176, 150, 220)}


def snap_at():
    """The rift snaps shut."""
    return b("eye") + 2.1


def light(E, t):
    """Chapter 1 v10's light at its last frame (cold, the tear's magenta, the violet fill), held while the eye
    watches; the magenta goes out with the rift and the day comes back as they lower their eyes (v10's own
    mix, run backwards)."""
    from world import set_sky
    snap = snap_at()
    dk2 = 1.0 - ss(snap - 0.1, snap + 0.35, t)
    dk = 1.0 - ss(snap + 0.1, b("steve_rule") + 0.3, t)
    look = M.mix_look(M.mix_look(DAY, COLD, dk), RIFT, dk2)
    set_sky(E.W, look)
    # the dragon's shadow passing over them dims the sun a moment (it is between them and the sun)
    sh = math.exp(-((t - (b("sky_roar") + 0.55)) / 0.16) ** 2)
    _shadow_caster(E, t)
    E.sc.view_settings.exposure = lerp(lerp(-0.05, -0.38, dk), -0.45, dk2)
    E.W.sun.data.energy = E.sun0 * (1.0 - 0.45 * dk) * (1.0 - 0.35 * dk2) * (1 - 0.25 * sh)
    E.fill.data.energy = 0.8 * dk + 0.2 * dk2
    for nm, e0 in (("cloud", 0.85), ("cloud_under", 0.6)):
        mt = bpy.data.materials.get(nm)
        if mt is None:
            continue
        bs = mt.node_tree.nodes.get("Principled BSDF")
        if nm not in E.mats_sky:
            E.mats_sky[nm] = tuple(bs.inputs["Base Color"].default_value)[:3]
        u = max(0.6 * dk, dk2)
        col = tuple(lerp(c0, c1, u) for c0, c1 in zip(E.mats_sky[nm], (0.42, 0.36, 0.7)))
        bs.inputs["Base Color"].default_value = (*col, 1)
        bs.inputs["Emission Color"].default_value = (*col, 1)
        bs.inputs["Emission Strength"].default_value = e0 * (1 - 0.3 * dk - 0.3 * dk2)
    E.key.data.energy = E.key0[0] * (1 - 0.4 * dk) * (1 - 0.3 * sh)
    E.key.data.color = tuple(lerp(c0, c1, dk) for c0, c1 in zip(E.key0[1], (0.8, 0.8, 1.0)))
    E.rift_light.data.energy = 1.1 * dk2 * (1 + 0.15 * math.sin((t + V10_END) * 19))


def opening(E, t):
    """The rift and its eye go on from v10's last frame: it narrows on them, shuts, the rift snaps shut
    (the opening run backwards: a stutter, a slit, gone). The burst's chunks lie where they fell; the drop bobs."""
    snap = snap_at()
    tv = V10_END + t
    with InV10():
        tb = T.t_burst()
        if t < snap + 0.1:
            T.rift(E, tv)
    if t >= snap + 0.1:
        E.rift.location = (0, 0, -500)
        E.rift.scale = (1e-3, 1e-3, 1e-3)
        for ob, _ in E.obby:
            ob.hide_render = True
    else:
        lid = (1 - 0.35 * ss(0.3, 0.8, t)) * (1 - ss(snap - 0.62, snap - 0.42, t))
        for ob, up in E.lids:
            x = ob.rotation_euler[0]
            ob.rotation_euler = (x * lid, 0, 0)
        c = ss(snap - 0.3, snap + 0.04, t)
        u = 1.0 - c
        u = max(0.0, u + 0.07 * math.sin(u * 38) * (1 - u))
        E.rift.scale = (0.25 + 0.75 * u, max(0.02, u), 1.0)
    # the chunks: as chapter 1 leaves them (the small ones went up into the tear with the gravity)
    dt = V10_END - tb
    for ob, o, v, w, s_, ph in E.chunks:
        if s_ < 0.22:
            ob.location = (0, 0, -300)
            continue
        p0 = E.tree_foot + Vector((0, 0, 0.5)) + o
        p = T._ballistic(p0, v, dt)
        floor = E.ground(p.x, p.y) + s_ / 2
        tl_ = T._land_time(p0, v, floor)
        land = T._ballistic(p0, v, tl_)
        ob.location = (land.x + v.x * 0.18 * 0.35, land.y + v.y * 0.18 * 0.35, floor)
        ob.rotation_euler = tuple(w * tl_ + Vector((0, 0, 0.7)))
    base = E.tree_foot + Vector((-0.1, -0.2, 0))
    z0 = E.ground(base.x, base.y) + 0.3
    E.drop.location = (base.x, base.y, z0 + 0.4 + 0.07 * math.sin(2 * math.pi * 0.5 * (tv - tb)))
    E.drop.rotation_euler = (0, 0, 1.6 * (tv - tb))


def _pulse(t, times, w=0.12):
    return sum(math.exp(-((t - x) / w) ** 2) for x in times)


def portal(E, t):
    pt = place_times()
    P = E.PP
    for k, ob in enumerate(E.portal_order):
        h = Vector(ob["home"])
        if t < pt[k + 2]:
            ob.location = h + Vector((0, 0, -200))
            ob.scale = (1, 1, 1)
            continue
        u = ss(pt[k + 2], pt[k + 2] + 0.12, t)
        ob.location = h + Vector((0, 0, 0.12 * (1 - u)))
        s = 0.7 + 0.3 * u + 0.06 * math.sin(math.pi * u)
        ob.scale = (s, s, s)
    # the membrane: off until the press; the flash, the swirl; a pulse on every blink of the button; white and
    # pulling in the suck; it stays open after (calmer), flaring as they jump through and as the dragon dives in
    on = b("portal_open")
    vis = on <= t
    P.membrane.hide_render = not vis
    pulses = _pulse(t, [x + 0.1 for x in button_flashes()], 0.14)
    r0 = b("dive_after") + 0.1
    end_flash = 1.0 if r0 <= t < r0 + 0.25 else 0.0                    # 6 frames, violet-white
    E.portal_flash_em.inputs["Color"].default_value = (0.86, 0.72, 1.0, 1) if end_flash else (1, 0.96, 1, 1)
    flash = end_flash + math.exp(-((t - on - 0.08) / 0.12) ** 2) + 0.8 * math.exp(-((t - b("suck") - 0.05) / 0.15) ** 2) \
        + 0.0
    E.portal_flash.hide_render = flash < 0.02
    E.portal_flash_em.inputs["Strength"].default_value = 14.0 * min(1.0, flash)
    swirl = ss(on, on + 0.3, t)
    calm = ss(b("suck") + 1.6, b("suck", 1), t)
    E.portal_power.inputs[2].default_value = (0.42 + 0.6 * math.exp(-((t - on - 0.3) / 0.4) ** 2) + 1.4 * pulses) * swirl * (1 - 0.35 * calm) \
        + 1.5 * ss(b("suck"), b("suck") + 0.2, t) * (1 - ss(b("suck") + 1.2, b("suck") + 1.8, t)) \
        + 0.6 * _pulse(t, [b("jump") + 0.35, b("jump") + 0.5], 0.1) + 1.2 * ss(b("dive_after", 1) - 0.35, b("dive_after", 1), t)
    E.portal_flow.inputs[1].default_value = (0.13 * t, 0.37 * t * (1 + 2 * (1 - calm)) * (1 + 3 * ss(b("suck"), b("suck") + 0.3, t) * (1 - calm)), 0)
    E.portal_dim.inputs[7].default_value = (1, 1, 1, 1)
    see = 0.55 * ss(b("pour_hand") - 0.1, b("pour_hand") + 0.4, t) * (1 - ss(b("pour_out") + 1.8, b("pour_out") + 2.3, t)) \
        + 0.45 * ss(z_out(3) - 0.7, z_out(3) - 0.4, t) * (1 - ss(z_out(4) + 0.6, z_out(4) + 1.0, t))
    E.portal_see.outputs[0].default_value = see
    P.light.data.energy = 600 * swirl * (1 + 1.2 * pulses) * (1 if vis else 0) + 3000 * min(1.0, flash)
    E.portal_room.hide_render = see < 0.01
    E.portal_room_light.data.energy = 140.0 * min(1.0, see * 2)
    # the button, its stone, and the smash
    pt_pillar, pt_button = pt[0], pt[1]
    pg = gp(E, PILLAR + Vector((0.5, 0.5, 0)))
    if t < pt_pillar:
        E.pillar.location = (0, 0, -300)
    else:
        u = ss(pt_pillar, pt_pillar + 0.12, t)
        E.pillar.location = pg + Vector((0, 0, 0.5 + 0.12 * (1 - u)))
    top = pg + Vector((0, 0, 1.0))
    sm = smash_at()
    press = ss(b("press") - 0.03, b("press") + 0.03, t) * (1 - ss(b("press") + 0.3, b("press") + 0.45, t))
    bsb = E.button.data.materials[0].node_tree.nodes["Principled BSDF"]
    blink = _pulse(t, button_flashes(), 0.08) * (1 if t < sm else 0)
    bsb.inputs["Emission Strength"].default_value = 0.25 + 4.0 * math.exp(-((t - b("press") - 0.05) / 0.12) ** 2) + 18.0 * blink
    E.button_light.data.energy = 220.0 * blink
    E.button_light.location = top + Vector((0, 0, 0.35))
    if t < pt_button or t >= sm:
        E.button.location = (0, 0, -300)
    else:
        u = ss(pt_button, pt_button + 0.12, t)
        E.button.location = top + Vector((0, 0, 0.08 - 0.1 * press + 0.1 * (1 - u)))
    for ob, v, w, s in E.button_shards:
        if t < sm:
            ob.location = (0, 0, -300)
            continue
        dt = t - sm
        dt = 0.45 * dt if dt < 0.6 else 0.27 + (dt - 0.6)                # the shatter in slow motion, then real time
        p = top + Vector((0, 0, 0.1)) + v * dt + Vector((0, 0, -4.9 * dt * dt))
        p.z = max(p.z, E.ground(p.x, p.y) + s / 2)
        ob.location = p
        ob.rotation_euler = tuple(w * min(dt, 0.8))
    for k, ob in enumerate(E.puffs):
        ob.location = (0, 0, -300)
    alive_ = [(k, x) for k, x in enumerate(pt) if 0 <= t - x < 0.35]
    for slot, (k, x) in enumerate(alive_[:4]):
        dt = t - x
        if k >= 2:
            h = E.portal_order[k - 2].matrix_world.translation
        elif k == 0:
            h = pg + Vector((0, 0, 0.5))
        else:
            h = top
        for j in range(2):
            ob = E.puffs[(slot * 2 + j) % len(E.puffs)]
            a = 2.4 * j + k
            ob.location = h + Vector((math.cos(a) * (0.45 + 0.8 * dt), -0.55 - 0.3 * dt, -0.35 + 0.9 * dt))
            s = 1.2 * (1 - dt / 0.35) + 0.2
            ob.scale = (s, s, s)


def pad(E, t):
    a = b("portal_open") + 0.7
    s0 = a - 0.38
    if s0 <= t < a + 0.02:
        u = (t - s0) / 0.38
        m_ = portal_mouth(E)
        E.spark.location = m_.lerp(E.pad_at, u) + Vector((0, 0, 2.2 * math.sin(math.pi * u)))
        E.spark.rotation_euler = (u * 9, u * 6, 0)
    else:
        E.spark.location = (0, 0, -300)
    bk = ss(a - 0.02, a + 0.05, t) * (1 - ss(a + 0.15, a + 0.48, t))      # fades out over 8 frames
    if bk > 0.01:
        E.beam.location = E.pad_at + Vector((0, 0, 1.6))
        E.beam.scale = (0.3 + 0.2 * ss(a, a + 0.3, t), 0.3 + 0.2 * ss(a, a + 0.3, t), 2.2)
        E.beam_val.outputs[0].default_value = 0.9 * bk          # additive, edge-lit, no solid cylinder
        E.beam_em.inputs["Strength"].default_value = 4.0
    else:
        E.beam.location = (0, 0, -300)
    if t < a:
        E.pad.location = (0, 0, -300)
        E.pad_light.data.energy = 0
        return
    u = ss(a, a + 0.25, t)
    E.pad.location = E.pad_at
    s = 0.2 + 0.8 * u + 0.12 * math.sin(math.pi * u)
    E.pad.scale = (s, s, 1)
    glow = 1.0 + 3.0 * math.exp(-((t - b("respawn") - 0.05) / 0.25) ** 2)
    E.pad_glow.inputs["Emission Strength"].default_value = 4.0 * glow
    E.pad_light.data.energy = 30 * glow * u


def ripple(E, t):
    """The ring spreading where the dragon's snout goes into the swirl."""
    r0 = b("dive_after") + 0.1
    if r0 <= t:
        u_ = min(1.0, (t - r0) / 0.6)
        hd = dragon_head(E) if E.D.root.location.z > -100 else gp(E, PORTAL) + Vector((0, 0, 4))
        E.ripple.location = Vector((hd.x, PORTAL.y - 0.42, hd.z))
        E.ripple.rotation_euler = (math.radians(90), 0, 0)
        E.ripple.scale = (0.4 + 2.4 * u_,) * 3
        E.ripple_em.inputs["Strength"].default_value = 18.0 * (1 - u_) ** 1.5
        E.ripple_mix.inputs["Fac"].default_value = (1 - u_) ** 0.7   # fades to clear, never to a black ring
    else:
        E.ripple.location = (0, 0, -300)


def portal_mouth(E):
    return gp(E, PORTAL) + Vector((0, -0.4, PH / 2))


def junk(E, t):
    mouth = portal_mouth(E)
    g = 9.81
    sk0, sk1 = b("suck") + 0.4, b("suck") + 2.0
    for k, c in enumerate(E.cubes):
        ob = c["ob"]
        if True:                                     # gone (the creator, 2026-11-25: unclear props)
            ob.location = (0, 0, -300)
            continue
        if t < c["t0"]:
            ob.location = (0, 0, -300)
            continue
        p0 = mouth + Vector((c["sx"] * 0.6, 0, (c["sz"] - 3.5) * 0.4))
        land = gp(E, c["land"]) + Vector((0, 0, c["s"] / 2))
        T = c["T"]
        v = (land - p0) / T + Vector((0, 0, 0.5 * g * T))
        dt = t - c["t0"]
        if dt < T:
            p = p0 + v * dt + Vector((0, 0, -0.5 * g * dt * dt))
            rot = c["spin"] * dt
        else:
            u = dt - T
            hop = max(0.0, 1.6 * u - 0.5 * g * u * u)
            p = land + Vector((0, 0, hop))
            rot = c["spin"] * T
        ts = lerp(sk0, sk1, k / len(E.cubes))
        if t >= ts:
            u = min(1.0, (t - ts) / 0.55)
            p = p.lerp(mouth + Vector((0, 0.6, 0)), u ** 2.2)
            rot = rot + c["spin"] * 2 * u
            s = max(0.0, 1 - ss(0.75, 1.0, u))
            ob.scale = (s, s, s)
        else:
            ob.scale = (1, 1, 1)
        ob.location = p
        ob.rotation_euler = tuple(rot)
    pole = E.pole
    t0 = b("pour_out") + 1.9
    if True:
        pole.location = (0, 0, -300)
        return
    if t < t0:
        pole.location = (0, 0, -300)
    else:
        land = gp(E, Vector((-1.8, -2.4, 0))) + Vector((0, 0, 0.08))
        T = 0.9
        dt = t - t0
        if dt < T:
            v = (land - mouth) / T + Vector((0, 0, 0.5 * g * T))
            p = mouth + v * dt + Vector((0, 0, -0.5 * g * dt * dt))
            rot = (math.radians(90) + 7.0 * dt, 0.0, 0.6 + 2.0 * dt)
        else:
            roll = min(0.6, dt - T)
            p = land + Vector((0.5 * roll - 0.4 * roll * roll, 0, 0))
            rot = (math.radians(90), 2.2 * roll, 0.6 + 2.0 * T)
        ts = b("suck") + 0.3
        if t >= ts:
            u = min(1.0, (t - ts) / 0.6)
            p = p.lerp(mouth + Vector((0, 0.6, 0)), u ** 2)
            rot = (rot[0] + 8 * u, rot[1], rot[2] + 5 * u)
            s = max(0.0, 1 - ss(0.75, 1.0, u))
            pole.scale = (s, s, s)
        else:
            pole.scale = (1, 1, 1)
        pole.location = p
        pole.rotation_euler = rot


def _yaw(d):
    return math.degrees(math.atan2(d.x, -d.y))


def _wrap(a):
    return (a + 180.0) % 360.0 - 180.0


def _rel(a):
    """An angle difference in -270..90: one fixed way round for things behind (no flip at 180)."""
    return ((a + 270.0) % 360.0) - 270.0


def _clamp(x, a, b_):
    return max(a, min(b_, x))


# ------------------------------------------------------------------ Steve's path (for whoever looks at him)
def lunge_dir():
    d = STEVE_DONT - ZOMBIES[1][1]
    return Vector((d.x, d.y, 0)).normalized()


def lunge_end():
    return STEVE_DONT - lunge_dir() * 1.8


def steve_spot(E, t):
    if t < b("lunge") + 0.6:
        return gp(E, STEVE_DONT)
    if t < b("steve_back"):
        u = 0.04 * ss(22.25, 22.40, t) + 0.66 * back_out(ss(22.56, 22.92, t), 1.1)
        return gp(E, STEVE_DONT.lerp(STEVE_BACKED, u))
    if t < b("chaos"):
        # he throws himself back as it leaps (most of the way at once), then keeps backing off, slowly
        u = 0.7 * ss(b("lunge") + 0.65, b("lunge") + 1.15, t) + 0.3 * ss(b("lunge") + 1.6, b("steve_back", 1), t)
        return gp(E, STEVE_DONT.lerp(STEVE_BACKED, u))
    if t < b("dash"):
        return gp(E, STEVE_BACKED.lerp(STEVE_DODGE, ss(b("chaos"), b("chaos") + 1.8, t)))
    if t < b("smash") + 0.6:
        return gp(E, STEVE_DODGE.lerp(STEVE_SMASH, ss(b("dash"), b("dash", 1), t)))
    if t < b("run"):
        return gp(E, STEVE_SMASH.lerp(STEVE_TIRED, ss(b("quiet") - 0.1, b("quiet") + 0.9, t)))
    return Vector(E.S.holder.location)


# ------------------------------------------------------------------ the zombies
def _personas():
    from mob import Persona
    return [Persona(1.3, speed=0.85, limp=0.6, tilt=8, reach=84, droop=0.35),     # the slow one, dragging a leg
            Persona(4.1, speed=1.15, limp=0.0, tilt=-5, reach=94, droop=0.0),     # the eager one (goes for Steve)
            Persona(7.7, speed=0.8, limp=0.3, tilt=13, reach=78, droop=0.7),      # head lolling, one arm low
            Persona(2.6, speed=0.95, limp=0.4, tilt=-10, reach=88, droop=0.2),
            Persona(5.9, speed=1.0, limp=0.2, tilt=6, reach=90, droop=0.4)]


STRIDE = 1.65                               # one walk cycle covers what the legs reach (feet planted, no sliding)
HUNCH = 16                                   # the movie's zombies stoop: hunched, heads thrust forward


def _cruise(u, a=0.2):
    """0..1 along a walk that speeds up, keeps a steady pace, and slows down (no instant start or stop)."""
    u = max(0.0, min(1.0, u))
    vm = 1.0 / (1.0 - a)
    if u < a:
        return 0.5 * vm * u * u / a
    if u > 1 - a:
        return 1.0 - 0.5 * vm * (1 - u) ** 2 / a
    return vm * (u - a / 2)


_Z2_SPLINES = {}


def _z2_film_pos(E, t):
    """Exact film position of zombie 2 (seamless curve entry at 21.54 and Noob's gaze in hit_slow)."""
    per = _personas()[2]
    x_out, after, _ = ZOMBIES[2]
    t0 = z_out(2)
    t_front = t0 + 1.0
    front = gp(E, Vector((x_out, PORTAL.y - 0.8, 0)))
    a = gp(E, after)
    v = 0.95 * per.speed
    d1 = (a - front).length
    t_arr = t_front + d1 / v
    if t < t_arr:
        return front.lerp(a, _cruise((t - t_front) / (t_arr - t_front)))
    return a


def _hermite_build(pts, tangs, scales, n_sub=80):
    """Arc-length lookup table for a C1 multi-segment 2D cubic Hermite spline."""
    segs = []
    cum = [0.0]
    samples = []
    for i in range(len(pts) - 1):
        p0, p1 = Vector((pts[i][0], pts[i][1])), Vector((pts[i + 1][0], pts[i + 1][1]))
        c0, c1 = scales[i]
        m0 = Vector((tangs[i][0], tangs[i][1])).normalized() * c0
        m1 = Vector((tangs[i + 1][0], tangs[i + 1][1])).normalized() * c1
        segs.append((p0, p1, m0, m1))
        prev = p0
        for j in range(1, n_sub + 1):
            u = j / n_sub
            u2, u3 = u * u, u * u * u
            q = (2 * u3 - 3 * u2 + 1) * p0 + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * p1 + (u3 - u2) * m1
            cum.append(cum[-1] + (q - prev).length)
            samples.append((i, u))
            prev = q
    return segs, cum, samples


def _hermite_eval(table, s):
    """Evaluate (2D pos, 2D unit tangent) at arc length s in [0, L]."""
    segs, cum, samples = table
    L = cum[-1]
    s = _clamp(s, 0.0, L)
    if s <= 0.0:
        p0, p1, m0, m1 = segs[0]
        return p0.copy(), m0.normalized()
    if s >= L:
        p0, p1, m0, m1 = segs[-1]
        return p1.copy(), m1.normalized()
    lo, hi = 0, len(cum) - 1
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if cum[mid] <= s:
            lo = mid
        else:
            hi = mid
    seg_i, u1 = samples[lo]
    n_sub = len(samples) // len(segs)
    u0 = u1 - 1.0 / n_sub
    ds = cum[hi] - cum[lo]
    f = (s - cum[lo]) / ds if ds > 1e-12 else 0.0
    u = u0 + (u1 - u0) * f
    p0, p1, m0, m1 = segs[seg_i]
    u2, u3 = u * u, u * u * u
    pos = (2 * u3 - 3 * u2 + 1) * p0 + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * p1 + (u3 - u2) * m1
    dp = (6 * u2 - 6 * u) * p0 + (3 * u2 - 4 * u + 1) * m0 + (-6 * u2 + 6 * u) * p1 + (3 * u2 - 2 * u) * m1
    return pos, dp.normalized()


def _z2_state(E, st, t):
    """Pure-time flanking route for zombie 2 over 21.54..26.20: clears Z1 and the portal right column,
    flanks cleanly on screen-left in fear, walks SSW in hit_see, and returns off-screen to a(-2.0, -0.4)."""
    per = _personas()[2]
    x_out, after, _ = ZOMBIES[2]
    t0 = z_out(2)
    t_front = t0 + 1.0
    front = gp(E, Vector((x_out, PORTAL.y - 0.8, 0)))
    a = gp(E, after)
    v = 0.95 * per.speed
    d1 = (a - front).length
    t_arr = t_front + d1 / v
    u_2154 = (21.54 - t_front) / (t_arr - t_front)
    w0 = front.lerp(a, _cruise(u_2154))
    du_dt = (1.25 * u_2154 / 0.2 if u_2154 < 0.2 else (1.25 * (1.0 - u_2154) / 0.2 if u_2154 > 0.8 else 1.25)) / (t_arr - t_front)
    v_2154 = d1 * du_dt
    t_film = Vector((a.x - front.x, a.y - front.y)).normalized()
    ph_2154 = (21.54 - t0) * v / STRIDE
    hx, hy = -0.26, 3.16
    key = (round(w0.x, 4), round(w0.y, 4), round(a.x, 4), round(a.y, 4), hx, hy)
    if key not in _Z2_SPLINES:
        sp_a = _hermite_build(
            [(w0.x, w0.y), (-1.82, 2.65), (-1.10, 2.64), (hx, hy)],
            [(t_film.x, t_film.y), (0.98, -0.15), (0.995, 0.10), (0.65, 0.76)],
            [(0.32, 0.38), (0.65, 0.65), (0.95, 0.70)],
        )
        sp_bc = _hermite_build(
            [(hx, hy), (-0.54, 2.40), (-0.58, 1.30), (a.x, a.y)],
            [(-0.28, -0.76), (-0.08, -0.99), (-0.45, -0.89), (-1.42, -1.70)],
            [(0.72, 0.72), (1.02, 1.02), (1.95, 1.95)],
        )
        _Z2_SPLINES[key] = (sp_a, sp_bc, sp_bc[1][80])
    sp_a, sp_bc, L_B = _Z2_SPLINES[key]
    p_h = gp(E, Vector((hx, hy, 0.0)))
    if t < 23.60:
        L_A = sp_a[1][-1]
        T1 = 22.80 - 21.54
        T2 = 23.60 - 22.80
        v_mid = 0.85
        s_mid = min(0.75 * L_A, 0.5 * (v_2154 + v_mid) * T1)
        if t < 22.80:
            dt = t - 21.54
            s = v_2154 * dt + 0.5 * (v_mid - v_2154) * dt * dt / T1
        else:
            u2 = (t - 22.80) / T2
            L_rem = max(1e-4, L_A - s_mid)
            v1 = v_mid * T2 / L_rem
            s = s_mid + L_rem * ((v1 - 2.0) * u2 ** 3 + (3.0 - 2.0 * v1) * u2 ** 2 + v1 * u2)
        pos, tan = _hermite_eval(sp_a, s)
        st["p"] = gp(E, Vector((pos.x, pos.y, 0.0)))
        st["yaw"] = _yaw(tan)
        st["phase"] = lerp(ph_2154, 2.0, s / L_A)
        return st
    if t < 24.42:
        y_arr = _yaw(Vector((0.65, 0.76)))
        y_st = _yaw(steve_spot(E, t) - p_h)
        st["p"] = p_h
        st["phase"] = None
        st["yaw"] = y_arr + _wrap(y_st - y_arr) * ss(23.60, 24.02, t)
        return st
    if t < 26.00:
        L_BC = sp_bc[1][-1]
        T_B = 25.22 - 24.42
        T_C = 26.00 - 25.22
        L_C = L_BC - L_B
        if t < 25.22:
            u1 = (t - 24.42) / T_B
            s = L_B * (u1 * u1 * (2.0 - u1))
        else:
            u2 = (t - 25.22) / T_C
            v1 = (L_B / T_B) * T_C / L_C
            s = L_B + L_C * ((v1 - 2.0) * u2 ** 3 + (3.0 - 2.0 * v1) * u2 ** 2 + v1 * u2)
        pos, tan = _hermite_eval(sp_bc, s)
        st["p"] = gp(E, Vector((pos.x, pos.y, 0.0)))
        y_tan = _yaw(tan)
        y_hold_end = _yaw(steve_spot(E, 24.42) - p_h)
        st["yaw"] = y_tan + _wrap(y_hold_end - y_tan) * (1.0 - ss(24.42, 24.62, t))
        st["phase"] = 2.5 * (s / L_BC)
        return st
    y_end = _yaw(Vector((-1.42, -1.70)))
    y_path = _yaw(a - front)
    y_st = _yaw(steve_spot(E, t) - a)
    y_film = y_path + _wrap(y_st - y_path) * ss(t_arr, t_arr + 0.9, t)
    st["p"] = a
    st["phase"] = None
    st["yaw"] = y_end + _wrap(y_film - y_end) * ss(26.00, 26.20, t)
    return st


def zombie_state(E, k, t):
    """Where zombie k is and what it is doing: p, yaw, phase (None standing), arms_up, lean, look, lunge, lift
    (the suck), flail, glow, and 'cling' (the last one, held on the frame)."""
    per = _personas()[k]
    x_out, after, chaos_to = ZOMBIES[k]
    t0 = z_out(k)
    slow = 2.6 if k == 0 else 1.0                 # the first creeps through: the hand, then the head
    if t < t0 - 0.6:
        return None
    door = gp(E, Vector((x_out, PORTAL.y + (2.0 if k == 0 else 1.3), 0)))
    front = gp(E, Vector((x_out, PORTAL.y - 0.8, 0)))
    a = gp(E, after)
    steve_p = steve_spot(E, t)
    v = 0.95 * per.speed
    st = {"arms_up": 1.0, "lean": HUNCH, "lunge": 0.0, "lift": 0.0, "flail": 0.0, "look": steve_p + Vector((0, 0, 1.6)),
          "glow": 3.0 + 0.8 * math.sin(t * 3.1 + k)}
    # 1. through the surface: slow, its arms out ahead of it
    t_front = t0 + slow
    if t < t_front:
        u = _clamp((t - t0 + 0.6) / (t_front - t0 + 0.6), 0.0, 1.0)
        u = u ** 1.7 if k == 0 else ss(0.0, 1.0, u)
        st["p"] = door.lerp(front, u)
        st["phase"] = max(0.0, t - t0) * 0.55 * v / STRIDE
        st["yaw"] = _yaw(front - door)
        st["look"] = st["p"] + Vector((0, -3.0, 1.2))
        if k == 0:                                  # the head comes up as it comes through; its eyes find us
            st["glow"] = 4.0 + 3.0 * ss(t0 + 1.4, t0 + 1.8, t)        # its eyes first, glowing in the swirl
        return st
    # 2. out: to its place
    d1 = (a - front).length
    t_arr = t_front + d1 / v
    sk = b("suck") + 0.45 + 0.35 * min(k, 3)
    if k == 1 and t >= b("lunge") + 0.6 and t < b("chaos"):
        return _lunge_state(E, st, a, t)
    if k == 2 and 21.54 <= t < 26.20:
        return _z2_state(E, st, t)
    if t < t_arr:
        u = _cruise((t - t_front) / (t_arr - t_front))
        st["p"] = front.lerp(a, u)
        st["phase"] = (t - t0) * v / STRIDE
        y_in = _yaw(front - door)
        st["yaw"] = y_in + _wrap(_yaw(a - front) - y_in) * ss(t_front - 0.1, t_front + 0.5, t)
        return st
    if k == 1 and b("lunge") <= t < b("lunge") + 0.6:
        # the lock: its head turns to Steve, then its shoulders; its eyes flare
        st["p"] = a
        st["phase"] = None
        y_path, y_st = _yaw(a - front), _yaw(steve_p - a)
        st["yaw"] = y_path + _wrap(y_st - y_path) * ss(b("lunge") + 0.1, b("lunge") + 0.55, t)
        st["glow"] = 3.5 + 7.0 * ss(b("lunge") + 0.2, b("lunge") + 0.4, t)
        st["lean"] = HUNCH + 4 * ss(b("lunge") + 0.3, b("lunge") + 0.6, t)
        return st
    # 3. arrived
    if k == 1 and t >= b("chaos"):
        a = gp(E, lunge_end())
    if chaos_to is None:
        if k == 4 and t >= b("suck") + 0.2:
            return _cling_state(E, st, a, t)
        if t >= sk - 0.5:
            return _suck_state(E, st, a, t, sk)
        st["p"] = a
        st["phase"] = None
        y_path, y_st = _yaw(a - front), _yaw(steve_p - a)
        st["yaw"] = y_path + _wrap(y_st - y_path) * ss(t_arr, t_arr + 0.9, t)
        return st
    c0 = b("chaos") + 0.25 * k
    if t < c0:
        st["p"] = a
        st["phase"] = None
        y_path, y_st = _yaw(a - front), _yaw(steve_p - a)
        st["yaw"] = y_path + _wrap(y_st - y_path) * ss(t_arr, t_arr + 0.9, t)
        return st
    c = gp(E, chaos_to)
    d2 = (c - a).length
    t2 = c0 + d2 / v * 1.15
    if t < sk - 0.5:
        if t < t2:
            st["p"] = a.lerp(c, _cruise((t - c0) / (t2 - c0)))
            st["phase"] = (d1 + (t - c0) * v) / STRIDE
            y_was = _yaw(a - front) + _wrap(_yaw(steve_spot(E, c0) - a) - _yaw(a - front)) * ss(t_arr, t_arr + 0.9, c0)
            st["yaw"] = y_was + _wrap(_yaw(c - a) - y_was) * ss(c0 - 0.15, c0 + 0.45, t)
        else:
            st["p"] = c
            st["phase"] = None
            st["yaw"] = _yaw(c - a) + _wrap(_yaw(steve_p - c) - _yaw(c - a)) * ss(t2, t2 + 0.7, t)
        if k == 1:
            l0 = b("chaos") + 1.3
            wind = math.exp(-((t - l0) / 0.12) ** 2)
            st["lean"] -= 8 * wind
            st["lunge"] = ss(l0 + 0.08, l0 + 0.28, t) * (1 - ss(l0 + 0.55, l0 + 1.0, t))
        return st
    p_stop = c if t >= t2 else a.lerp(c, _cruise(min(1.0, (sk - 0.5 - c0) / max(1e-3, t2 - c0))))
    return _suck_state(E, st, p_stop, t, sk)


def _lunge_state(E, st, a, t):
    """The eager one goes for Steve: one heavy lurching step, a deep gather, an explosive chest-led lunge with
    planted feet and clamping arms, momentum recovery, and smooth blend back into the film pose by 23.64."""
    l0 = b("lunge") + 0.6
    leap = l0 + 0.5
    land = leap + 0.32
    e = gp(E, lunge_end())
    if t < 23.64:
        s_step = 0.25 / max(1e-6, (e - a).length)
        u_l = _clamp((t - 22.56) / (22.74 - 22.56), 0.0, 1.0)
        s_path = s_step * ss(l0, 22.40, t) + (1.0 - s_step) * (1.0 - (1.0 - u_l) ** 3)
        st["p"] = a.lerp(e, s_path)
        st["phase"] = None
        new_lean = 20.0 - 4.0 * ss(22.34, 22.54, t) + 6.0 * ss(22.56, 22.72, t) - 6.0 * ss(22.80, 23.08, t)
        c_step = 6.0 * ss(l0, 22.38, t)
        c_gath = lerp(c_step, -14.0, ss(22.38, 22.54, t))
        c_lunge = c_gath + 42.0 * back_out(_clamp((t - 22.56) / 0.28, 0.0, 1.0), 1.9)
        chest_add = lerp(c_lunge, 6.0, ss(22.84, 23.12, t))
        a_base = 20.0 * ss(l0, 22.40, t) + 4.0 * ss(22.40, 22.54, t) + 6.0 * (1.0 - (1.0 - u_l) ** 3)
        a_r = a_base * (1.0 - ss(22.82, 23.08, t))
        a_l = -a_base * (1.0 - ss(22.86, 23.08, t))
        wf = lerp(75.0, 88.0, ss(l0, 22.38, t))
        wf = lerp(wf, 34.0, ss(22.38, 22.54, t))
        wf = lerp(wf, 94.0, 1.0 - (1.0 - _clamp((t - 22.56) / 0.14, 0.0, 1.0)) ** 3)
        wf = lerp(wf, 70.0, ss(22.84, 23.12, t))
        ao = lerp(5.0, 20.0, ss(22.36, 22.56, t))
        ao = lerp(ao, -15.0, ss(22.65, 22.72, t))
        ao = lerp(ao, 6.0, ss(22.84, 23.10, t))
        y_ea = _yaw(e - a)
        new_yaw = y_ea + _wrap(_yaw(steve_spot(E, t) - st["p"]) - y_ea) * ss(22.80, 23.944, t)
        new_glow = lerp(10.5, 9.0, ss(l0, 22.38, t)) + 3.0 * ss(22.40, 22.56, t) * (1.0 - ss(22.60, 22.82, t))
        mix = ss(23.40, 23.64, t)
        old_lunge = 1.0 - ss(land, land + 0.7, t)
        old_lean = HUNCH + 22 * (1 - ss(land, land + 0.6, t)) + 6 * math.exp(-((t - land - 0.1) / 0.1) ** 2)
        old_yaw = y_ea + _wrap(_yaw(steve_spot(E, t) - e) - y_ea) * ss(land + 0.2, land + 1.0, t)
        st["lean"] = lerp(new_lean, old_lean, mix)
        st["lunge"] = lerp(0.0, old_lunge, mix)
        st["yaw"] = new_yaw + _wrap(old_yaw - new_yaw) * mix
        st["glow"] = lerp(new_glow, 9.0, mix)
        rp_rad = math.radians(4.0 + st["lean"] + 10.0 * st["lunge"])
        st["lunge_w"] = 1.0 - mix
        st["legs"] = (a_r, a_l)
        st["hip"] = L_HIP["Z"] * (max(math.cos(math.radians(a_r)), math.cos(math.radians(a_l))) - math.cos(rp_rad))
        st["chest_add"] = chest_add
        st["arms"] = (wf, ao)
        return st
    mid = a.lerp(e, 0.45)
    gather = HUNCH + 6 - 10 * math.exp(-((min(t, leap) - leap + 0.06) / 0.08) ** 2)     # it gathers itself
    w = ss(leap - 0.05, leap + 0.12, t)                                              # then throws itself (no snap)
    if t < leap:
        u = ss(l0, leap, t)
        st["p"] = a.lerp(mid, u)
        st["phase"] = (t - l0) * 2.4
        st["lean"] = lerp(gather, HUNCH + 22, w)
        st["lunge"] = w
    elif t < land:
        u = (t - leap) / (land - leap)
        st["p"] = mid.lerp(e, u) + Vector((0, 0, 0.45 * math.sin(math.pi * u)))
        st["phase"] = None
        st["lunge"] = w
        st["lean"] = lerp(gather, HUNCH + 22, w)
    else:
        st["p"] = e
        st["phase"] = (t - land) * 1.2 if t < land + 0.5 else None
        st["lunge"] = 1.0 - ss(land, land + 0.7, t)
        st["lean"] = HUNCH + 22 * (1 - ss(land, land + 0.6, t)) + 6 * math.exp(-((t - land - 0.1) / 0.1) ** 2)
    st["yaw"] = _yaw(e - a) + _wrap(_yaw(steve_spot(E, t) - st["p"]) - _yaw(e - a)) * ss(land + 0.2, land + 1.0, t)
    st["glow"] = 9.0
    return st


def _suck_state(E, st, p_stop, t, sk):
    away = p_stop - gp(E, PORTAL)
    away = Vector((away.x, away.y, 0)).normalized()
    drag = ss(sk - 0.5, sk, t)
    st["p"] = p_stop - away * 0.5 * drag ** 2
    st["phase"] = (t - sk) * 2.2 if t < sk else None
    turn = ss(sk - 0.5, sk - 0.15, t)                       # it turns to fight the pull (not a snap)
    y0 = st.get("yaw", _yaw(steve_spot(E, t) - p_stop))
    st["yaw"] = y0 + _wrap(_yaw(away) - y0) * turn
    st["lean"] = 16 * drag
    st["flail"] = ss(sk - 0.4, sk, t)
    st["lift"] = ss(sk, sk + 0.9, t) if t >= sk else 0.0
    st["arms_up"] = 1.0
    return st


LINTEL_Z = PH - 1.0                         # the underside of the portal's top bar


def cling_grip(E):
    """Where the last zombie's hands hold on: the front edge of the portal's top bar, over the middle."""
    return gp(E, Vector((PORTAL.x + 0.15, PORTAL.y - 0.55, 0))) + Vector((0, 0, LINTEL_Z))


def cling_angle(t):
    """How far the hanging zombie's body is swung back into the swirl (degrees from hanging straight down): the
    pull holds it out almost flat; when the pull stops it swings down, overshoots, and settles, dangling."""
    s0, s_end = b("suck") + 0.2, b("suck", 1)
    catch_ = s0 + 1.35
    if t < catch_:
        return 0.0
    if t < s_end:
        return 24.0 + 5 * math.sin(t * 11) + 4 * math.sin(t * 7.3)
    dt = t - s_end
    return 24.0 * math.exp(-dt / 0.55) * math.cos(dt * 2 * math.pi / 1.5) + 3.5 * math.sin(t * 1.9)


def _cling_state(E, st, p0, t):
    """The last one: dragged back over the grass digging in; torn off its feet and flung up into the opening, it
    catches the portal's top bar with both hands and hangs on, swung back into the swirl, legs pulled in; when the
    pull stops it drops to hang from the bar, kicking, until the dragon takes it."""
    s0 = b("suck") + 0.2
    if t < b("catch") - 0.02:
        if t < s0 + 0.6:
            drag = ss(s0, s0 + 0.6, t)
            st["p"] = p0.lerp(gp(E, Vector((p0.x, PORTAL.y - 1.4, 0))), drag ** 1.6)
            st["phase"] = None
            st["yaw"] = _yaw(Vector((0, -1, 0)))
            st["lean"] = 22
            st["flail"] = 0.6
            return st
        st["cling"] = 1.0
        st["glow"] = 5.0 + 2 * math.sin(t * 9)
        st["p"] = p0
        st["phase"] = None
        st["yaw"] = 0.0
        return st
    st["held"] = True                              # in the dragon's jaws
    st["glow"] = 5.0
    return st


SILL = 1.0                                   # the portal's foot is a block high ...
SILL_EDGE = 0.60                             # ... and ends this far in front of the swirl (with half a leg)
FALL = 0.30


def _through(k, t):
    """How far zombie k's feet are out in front of the swirl's plane while it comes through (as in zombie_state)."""
    t0 = z_out(k)
    slow = 2.6 if k == 0 else 1.0
    u = _clamp((t - t0 + 0.6) / (slow + 0.6), 0.0, 1.0)
    u = u ** 1.7 if k == 0 else ss(0.0, 1.0, u)
    return lerp(-2.0 if k == 0 else -1.3, 0.8, u)


APART = (-0.36, -0.13, -0.36)                # in that shot: clear of the frame's right side and of each other's arms


def _rising(k, t):
    return k < 3 and b("pour_out") <= t < b("pour_out") + 1.3 - 1e-6


def _edge_at(k):
    """When zombie k's feet reach the edge of the frame's foot."""
    a, z = z_out(k) - 0.6, z_out(k) + 2.6
    for _ in range(24):
        m = 0.5 * (a + z)
        a, z = (m, z) if _through(k, m) < SILL_EDGE else (a, m)
    return a


def _over_sill(k, t, p, pz):
    """In the wide shot of them coming out ("rise") they walk ON the frame's foot, not through it, and step down off its
    edge: tipping over it, a short heavy drop, the knees giving. Only that shot: before and after it nothing changes."""
    if not _rising(k, t):
        return p
    s = t - _edge_at(k)
    sgn = 1 if k % 2 else -1                 # which leg goes first
    tip = ss(-0.34, 0.0, s) * (1 - ss(FALL - 0.05, FALL + 0.06, s))
    air = ss(-0.07, 0.17, s) * (1 - ss(FALL - 0.02, FALL + 0.05, s))
    hit = ss(FALL - 0.03, FALL + 0.05, s) * (1 - 0.7 * ss(FALL + 0.08, FALL + 0.42, s))
    pz["chest_lean"] = pz.get("chest_lean", 0) + 9 * tip - 6 * air + 20 * hit
    pz["head_nod"] = pz.get("head_nod", 0) + 5 * tip - 14 * air + 4 * hit
    pz["root_roll"] = pz.get("root_roll", 0) + sgn * 3.0 * tip
    for key, d in (("arm_r", 1), ("arm_l", -1)):
        f = pz.get(key, {})
        near = (k, key) in ((0, "arm_l"), (1, "arm_r"), (2, "arm_l"), (2, "arm_r"))      # beside another one, or the frame
        pz[key] = dict(f, fwd=f.get("fwd", 0) + (34 + 6 * d * sgn) * air - (34 + 8 * d * sgn) * hit,
                       out=min(f.get("out", 0), 1.0) if near else f.get("out", 0) + 13 * air + 5 * hit)
    w = ss(0.0, 0.09, s)
    if w > 0:                                # off the edge: the legs leave the walk, reach for the ground, take the weight
        rp = pz.get("root_pitch", 0.0)
        for key, d in (("leg_r", 1), ("leg_l", -1)):
            f = pz.get(key, {})
            pz[key] = dict(f, fwd=lerp(f.get("fwd", rp), rp + (14 if d == sgn else 2) * (1 - 0.3 * hit), w), out=lerp(f.get("out", 3), 3 + 5 * air + 5 * hit, w))
    fall = _clamp(s / FALL, 0.0, 1.0)
    return p + Vector((APART[k], (0.15 if k == 2 else 0.0) - 0.16 * ss(0.0, FALL * 0.6, s), SILL * (1 - fall * fall)))


def zombies(E, t):
    from mob import pose_mob, zombie_pose
    pers = _personas()
    mouth = portal_mouth(E)
    for k, Z in enumerate(E.Z):
        st = zombie_state(E, k, t)
        if st is None:
            Z.root.location = (0, 0, -300)
            if Z.eye_light:
                Z.eye_light.data.energy = 0.0
            continue
        Z.glow.outputs[0].default_value = st["glow"]
        if Z.eye_light:
            Z.eye_light.data.energy = 0.5 * st["glow"] / 3.0
        if st.get("held"):
            _held_zombie(E, Z, pers[k], t)
            continue
        if st.get("cling", 0) > 0:
            _cling_pose(E, Z, pers[k], t, st)
            continue
        p, yaw = st["p"], st["yaw"]
        lk = st["look"] - (p + Vector((0, 0, 1.6)))
        look = max(-55.0, min(55.0, _wrap(_yaw(lk) - yaw)))
        if _rising(k, t):                    # one even walk through the shot, and the head comes round only once it is down
            t_f = z_out(k) + (2.6 if k == 0 else 1.0)
            if t >= t_f:
                if st["phase"] is not None:
                    st["phase"] *= 0.55
                if k == 0:
                    st["glow"] = lerp(7.0, st["glow"], ss(t_f, t_f + 0.4, t))
                    Z.glow.outputs[0].default_value = st["glow"]
                    if Z.eye_light:
                        Z.eye_light.data.energy = 0.5 * st["glow"] / 3.0
            look *= ss(_edge_at(k) + FALL + 0.03, _edge_at(k) + FALL + 0.60, t)
        pz, bob = zombie_pose(pers[k], t, st["phase"], st["arms_up"], st["lean"], look, st["lunge"], st["flail"])
        pz["root_yaw"] = yaw
        pz["head_nod"] = pz.get("head_nod", 0) - 0.8 * st["lean"]          # hunched, but its face up: it looks at you
        if k == 1 and st.get("lunge_w", 0.0) > 0.0:
            lw = st["lunge_w"]
            ca = st["chest_add"]
            pz["chest_lean"] = pz.get("chest_lean", 0.0) + ca * lw
            pz["head_nod"] = pz.get("head_nod", 0.0) - 0.85 * ca * lw
            rp = pz["root_pitch"]
            a_r, a_l = st["legs"]
            for key, ang in (("leg_r", a_r), ("leg_l", a_l)):
                f0 = pz.get(key, {})
                pz[key] = dict(f0, fwd=lerp(f0.get("fwd", 0.0), ang + rp, lw))
            base_pitch = rp + pz["chest_lean"]
            wf, ao = st["arms"]
            for key in ("arm_r", "arm_l"):
                f0 = pz.get(key, {})
                pz[key] = dict(f0, fwd=lerp(f0.get("fwd", 0.0), wf + base_pitch, lw),
                               out=lerp(f0.get("out", 0.0), ao, lw))
            bob += st["hip"] * lw
        if st["phase"] is not None and st["lift"] <= 0:
            # planted feet (the gait): the legs from the distance walked, the hips riding up and down over them
            pz["root_roll"] *= 0.35
            bob = gait_rigid(E, f"Z{k}", t, pz, ("leg_l", "leg_r"), pitch=pz["root_pitch"])
        p = _over_sill(k, t, p, pz)
        s = 1.0
        if st["lift"] > 0:
            u = st["lift"]
            p = p.lerp(mouth + Vector((0, 0.6, -1.0)), u ** 1.8) + Vector((0, 0, 1.3 * math.sin(math.pi * min(1.0, u * 1.15)) * (1 - u)))
            pz["root_yaw"] = yaw + 400 * u ** 1.6
            pz["root_pitch"] = lerp(pz.get("root_pitch", 0.0), -30.0, ss(0.0, 0.3, u)) - 140 * u ** 1.4   # no snap
            s = max(0.0, 1 - ss(0.82, 1.0, u))
        pose_mob(Z, pz)
        Z.root.location = p + Vector((0, 0, bob))
        Z.root.scale = (s * ZH / 2.0,) * 3


def _cling_pose(E, Z, per, t, st):
    """Flung up to the bar, then hanging from it by both hands: swung back into the swirl while the pull lasts,
    then dangling straight down, kicking, its head up (its eyes on them; up at the sky when the roar comes)."""
    from mob import pose_mob
    g = cling_grip(E)
    s0 = b("suck") + 0.2
    catch_ = s0 + 1.35
    if t < catch_:
        # in the air: torn off the ground, tumbling up toward the opening, arms flung up to grab
        u = ss(s0 + 0.6, catch_, t)
        start = gp(E, Vector((PORTAL.x + 0.6, PORTAL.y - 1.6, 0))) + Vector((0, 0, 2.6))
        hands = start.lerp(g, u) + Vector((0, 0, 1.6 * math.sin(math.pi * u)))
        ang = lerp(-25.0, 24.0, u) + 25 * math.sin(math.pi * u)
        fl = 1.0 - u
        arm_f = 150 + 30 * u + 25 * fl * math.sin(t * 13)
    else:
        hands = g
        ang = cling_angle(t)
        fl = 0.0
        arm_f = 180.0 - 0.4 * ang
    kick = 1.0 if t < b("suck", 1) else 0.55 + 0.45 * ss(b("dive") - 0.2, b("dive") + 0.4, t)
    look_up = ss(b("sky_roar") + 0.2, b("sky_roar") + 0.7, t)
    pz = {"root_yaw": 0.0, "root_pitch": ang, "root_roll": 3 * math.sin(t * 5.1),
          "chest_lean": -6, "head_nod": -25 - 0.5 * ang + 6 * math.sin(t * 4.3) - 30 * look_up,
          "head_turn": 14 * math.sin(t * 1.7) * (1 - look_up), "head_tilt": per.tilt,
          "arm_r": {"fwd": arm_f + 4 * math.sin(t * 9), "out": 10}, "arm_l": {"fwd": arm_f + 4 * math.sin(t * 8 + 1), "out": 10},
          "leg_r": {"fwd": 28 * kick * math.sin(t * 9.5), "out": 6}, "leg_l": {"fwd": -28 * kick * math.sin(t * 9.5 + 0.8), "out": 6}}
    if fl > 0:
        pz["leg_r"]["fwd"] += 40 * fl * math.sin(t * 12)
        pz["leg_l"]["fwd"] -= 40 * fl * math.sin(t * 12 + 0.6)
    pose_mob(Z, pz)
    Z.root.scale = (ZH / 2.0,) * 3
    Z.root.location = (0, 0, 0)
    bpy.context.view_layer.update()
    # its hands are where it holds on; the body hangs from them
    hr = Z.boxes["arm_r"].matrix_world @ Vector((0, 0, -6 * (1.0 / 16.0)))
    hl = Z.boxes["arm_l"].matrix_world @ Vector((0, 0, -6 * (1.0 / 16.0)))
    hc = (hr + hl) / 2
    Z.root.location = hands - hc


def _cling_root_at_grab(E, Z, per):
    """Where the clinging one's root was the moment before the jaws closed (computed once, from time alone)."""
    if getattr(E, "cling_root_grab", None) is None:
        tg = b("catch") - 0.02
        _cling_pose(E, Z, per, tg, {"cling": 1.0})
        E.cling_root_grab = Vector(Z.root.location)
    return E.cling_root_grab


def _toss_from(E, toss, t):
    """Where the jaws were when it let go (the dragon posed at that moment once, then put back)."""
    if getattr(E, "toss_tip", None) is None:
        dragon(E, toss)
        bpy.context.view_layer.update()
        E.toss_tip = E.D.head.matrix_world @ Vector((0, -1.25, -0.1))
        dragon(E, t)
        bpy.context.view_layer.update()
    return E.toss_tip


def _held_zombie(E, Z, per, t):
    """In the dragon's jaws, across them by its middle, kicking; shaken on the bar; gone at the bite."""
    from mob import pose_mob
    if t >= poof_at():
        Z.root.location = (0, 0, -300)
        return
    g_grab = _cling_root_at_grab(E, Z, per)          # first: it poses the zombie itself
    D = E.D
    tip = (D.head.matrix_world @ Vector((0, -1.25, -0.4)))
    pz = {"root_yaw": math.degrees(D.root.rotation_euler.z) + 90, "root_pitch": 8, "root_roll": 10 * math.sin(t * 6),
          "chest_lean": 25, "head_nod": -30 + 20 * math.sin(t * 8), "head_turn": 25 * math.sin(t * 5),
          "arm_r": {"fwd": 120 + 50 * math.sin(t * 13), "out": 40}, "arm_l": {"fwd": 120 + 50 * math.sin(t * 11 + 1), "out": 40},
          "leg_r": {"fwd": 40 * math.sin(t * 12), "out": 12}, "leg_l": {"fwd": -40 * math.sin(t * 12 + 0.7), "out": 12}}
    pose_mob(Z, pz)
    Z.root.scale = (ZH / 2.0,) * 3
    Z.root.location = (0, 0, 0)
    bpy.context.view_layer.update()
    mid = Z.pivots["body"].matrix_world.translation
    held = tip - mid
    k = ss(b("catch") - 0.02, b("catch") + 0.12, t)
    Z.root.location = g_grab.lerp(held, k)


# ------------------------------------------------------------------ the dragon
PERCH = Vector((-7.4, PORTAL.y - 0.4, PH + 6.45))   # its root while it sits on the portal's top bar, facing west
PERCH_YAW = -80.0                               # (its head out past the frame's left side, clear of the oak)
BAR_Z = float(PH)


def launch_at():
    return b("steve_go") + 0.45


def poof_at():
    return b("circle") + 0.8


def _dragon_keys():
    """(time, root position) for its flight. Out of the sky in a long heavy glide, low along the portal's face to
    snatch the hanging one, up onto the top bar (it sits there: see PERCH), then off it with a great downstroke,
    up and round behind them over the meadow, and down after them into the portal."""
    T = b
    c, L = T("catch"), launch_at()
    return [
        (T("dive") - 0.4, Vector((-46, 24, 40))),
        (T("dive"), Vector((-40, 19, 34))),
        (T("dive") + 0.8, Vector((-29, 8, 20))),
        (c - 0.4, Vector((-15.5, 2.4, 9.0))),
        (c, Vector((-11.6, 2.8, 7.4))),                   # the snatch (the jaws pinned to it, see dragon())
        (c + 0.4, Vector((-6.5, 2.2, 10.0))),            # hauled up with great beats, swinging round
        (c + 0.8, Vector((-2.4, 1.2, 13.6))),
        (c + 1.15, Vector((-3.4, 4.4, 15.8))),
        (c + 1.5, PERCH + Vector((0, 0, 0.3))),
        (c + 1.8, PERCH),
        (L, PERCH),
        (L + 0.45, PERCH + Vector((-3.0, -0.6, 3.4))),
        (L + 1.2, Vector((-17.0, -2.0, 21.0))),
        (T("run"), Vector((-15.0, -13.0, 22.0))),
        (T("run") + 1.0, Vector((-5.0, -20.0, 17.5))),
        (T("jump"), Vector((1.5, -15.0, 12.5))),
        (T("dive_after"), Vector((-3.4, -7.0, 7.0))),
        (T("dive_after") + 0.8, Vector((-3.8, -1.6, 4.9))),
        (T("dive_after", 1), Vector((-3.8, 1.2, 4.1))),
        (T("dive_after", 1) + 1.0, Vector((-3.8, 4.5, 4.0))),
    ]


def _cr(p0, p1, p2, p3, u):
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)


def _dragon_pos(E, t):
    K = _dragon_keys()
    if t <= K[0][0]:
        return K[0][1].copy()
    for i in range(len(K) - 1):
        if K[i][0] <= t < K[i + 1][0]:
            u = (t - K[i][0]) / (K[i + 1][0] - K[i][0])
            p0 = K[max(0, i - 1)][1]
            p3 = K[min(len(K) - 1, i + 2)][1]
            return _cr(p0, K[i][1], K[i + 1][1], p3, u)
    return K[-1][1].copy()


def _sky_look(E, p, t):
    """Where they look up to: the sound in the sky first, then the dragon itself, blended (no snap)."""
    ph = p + Vector((-1.5, 5, 10)).lerp(Vector((-2, 2, 11)), ss(b("sky_roar") + 0.3, b("sky_roar") + 1.0, t))
    if E.D.root.location.z < -100:
        return ph                                    # they follow the roar and the shadow across the sky
    dh = dragon_head(E)
    hd = Vector(((dh - p).x, (dh - p).y, 0)).length
    if t < b("dive"):
        # as it goes right over them they follow where it is going (heads tilt back and turn), never a flip
        ahead = _dragon_pos(E, t + 0.7) + Vector((0, 0, 0.5))
        dh = ahead.lerp(dh, ss(3.0, 8.0, hd))
    return ph.lerp(dh, ss(b("sky_roar") + 0.05, b("sky_roar") + 0.6, t))


def _shadow_caster(E, t):
    """The dragon's shadow sweeping over the meadow as it passes over them: a dark shape seen by nothing but the
    sun, carried across the ground along its flight, high between them and the sun."""
    if not hasattr(E, "shade"):
        bpy.ops.mesh.primitive_plane_add(size=1)
        ob = bpy.context.active_object
        ob.name = "dragon_shadow"
        ob.scale = (7.0, 12.0, 1)
        for k in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
            if hasattr(ob, k):
                setattr(ob, k, False)
        E.shade = ob
    ob = E.shade
    a, c = b("sky_roar") + 0.1, b("sky_roar") + 1.0
    if not (a <= t <= c):
        ob.location = (0, 0, -400)
        return
    to_sun = (E.W.sun.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    mid = (gp(E, STEVE_TIRED) + gp(E, NOOB_NEAR)) / 2
    fl = Vector((-0.7, 0.7, 0)).normalized()
    u = (t - a) / (c - a)
    ob.location = mid + to_sun * (8.0 / max(0.3, to_sun.z)) + fl * lerp(-14, 14, u)
    ob.rotation_euler = (0, 0, math.atan2(fl.y, fl.x) - math.pi / 2)


def dragon_head(E):
    return E.D.head.matrix_world.translation


def chars_mid(E):
    return (Vector(E.S.holder.location) + Vector(E.N.root.location)) / 2 + Vector((0, 0, 1.4))


def _perch_w(t):
    """0 in flight .. 1 sitting on the portal."""
    c, L = b("catch"), launch_at()
    return ss(c + 1.2, c + 1.75, t) * (1 - ss(L - 0.05, L + 0.35, t))


def _wing_rate(t):
    """Wingbeats per second: slow, heavy beats coming down out of the sky; big fast ones hauling the zombie up and
    launching; nothing while it sits."""
    c, L = b("catch"), launch_at()
    r = 0.55
    r += 0.45 * ss(c - 0.5, c - 0.1, t) * (1 - ss(c + 1.1, c + 1.4, t))
    r += 0.5 * ss(L - 0.2, L, t) * (1 - ss(L + 1.6, L + 2.4, t))
    return r


def _flap(t):
    """The wing phase (cycles), integrated from the rate (so the beat speeds up and slows without a jump)."""
    t0 = b("dive") - 0.5
    if t <= t0:
        return 0.0
    n = max(1, int((t - t0) / 0.02))
    h = (t - t0) / n
    return sum(_wing_rate(t0 + (i + 0.5) * h) for i in range(n)) * h


def dragon_mood(t):
    """The perched dragon's attention and acts, as weights: shake (worrying the zombie), rear (the roar)."""
    c = b("circle")
    shake = ss(c - 0.1, c + 0.15, t) * (1 - ss(poof_at() - 0.05, poof_at() + 0.05, t))
    rt = b("dragon_turn")
    rear = ss(rt - 0.35, rt + 0.15, t) * (1 - ss(b("dragon_turn", 1) - 0.1, launch_at() - 0.15, t))
    return shake, rear


def _feet_low(D):
    zs = []
    for side in ("l", "r"):
        f, ft, ff, r, rt, rf = D.legs[side]
        for ob in (ff, rf):
            for o in [ob] + list(ob.children_recursive):
                if o.type == "MESH":
                    zs += [(o.matrix_world @ Vector(cc)).z for cc in o.bound_box]
    return min(zs) if zs else 0.0


def dragon(E, t):
    from dragon import pose_dragon
    D = E.D
    if t < b("dive") - 0.4 or t > b("dive_after", 1) + 0.1:      # unseen until it comes down out of the sky
        D.root.location = (0, 0, -400)
        bpy.context.view_layer.update()
        return
    c, L = b("catch"), launch_at()
    pw = _perch_w(t)
    shake, rear = dragon_mood(t)
    p = _dragon_pos(E, t)
    v = (_dragon_pos(E, t + 0.05) - _dragon_pos(E, t - 0.05)) / 0.1
    hv = Vector((v.x, v.y, 0))
    yaw_v = _yaw(hv) if hv.length > 0.8 else PERCH_YAW
    if not hasattr(E, "_dyaw_prev"):
        E._dyaw_prev = {}
    # its heading: along its flight; on the bar, along the bar
    yaw = yaw_v + _wrap(PERCH_YAW - yaw_v) * pw
    ahead = _dragon_pos(E, t + 0.15) - p
    yaw_rate = _wrap(_yaw(Vector((ahead.x, ahead.y, 0))) - yaw_v) / 0.15 if hv.length > 0.8 and ahead.length > 0.1 else 0.0
    yaw_rate *= 1 - pw
    pitch_v = _clamp(math.degrees(math.atan2(-v.z, max(2.0, hv.length))) * 0.7, -25, 25)
    # on the bar: crouched forward over its front feet, the head low (a gargoyle); rearing up for the roar
    pitch_p = lerp(20.0, -18.0, rear)
    pitch = lerp(pitch_v, pitch_p, pw)
    bank = _clamp(-yaw_rate * 0.3, -35, 35) * (1 - pw)
    # wings: a long still glide down; slow heavy beats; great beats hauling up and launching; folded on the bar,
    # spread wide when it rears (no beat)
    glide = ss(b("dive") - 0.4, b("dive"), t) * (1 - ss(b("dive") + 1.0, c - 0.5, t))
    glide = max(glide, ss(b("dive_after") - 0.2, b("dive_after") + 0.3, t))
    glide = max(glide, pw)
    amp = 1.25 + 0.25 * ss(L - 0.1, L + 0.2, t) * (1 - ss(L + 1.2, L + 2.0, t))
    # the jaw
    jaw = 0.85 * ss(c - 0.45, c - 0.15, t) * (1 - ss(c - 0.02, c + 0.06, t)) \
        + 0.2 * ss(c + 0.06, c + 0.15, t) * (1 - ss(poof_at() - 0.15, poof_at() - 0.05, t)) \
        + 0.7 * ss(poof_at() - 0.25, poof_at() - 0.1, t) * (1 - ss(poof_at() - 0.04, poof_at(), t)) \
        + 1.0 * ss(b("dragon_turn") + 0.0, b("dragon_turn") + 0.2, t) * (1 - ss(b("dragon_turn", 1) - 0.1, b("dragon_turn", 1) + 0.2, t)) \
        + 0.8 * ss(b("dive_after") - 0.2, b("dive_after") + 0.1, t) * (1 - ss(b("dive_after") + 0.9, b("dive_after") + 1.1, t))
    # the head: down at the hanging one for the snatch; on them while it sits (slow, heavy looks, a tilt now
    # and then); thrust at them for the roar
    hd_guess = p + Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0)) * 5.5
    to = chars_mid(E) - hd_guess
    to_h = Vector((to.x, to.y, 0))
    rel = _wrap(_yaw(to_h) - yaw) if to_h.length > 0.1 else 0.0
    watch = ss(poof_at() + 0.2, poof_at() + 1.2, t) * (1 - ss(L - 0.1, L + 0.5, t))
    watch = max(watch, 0.6 * ss(b("run") - 0.3, b("run") + 0.3, t) * (1 - ss(b("jump"), b("jump") + 0.4, t)))
    el = math.degrees(math.atan2(-to.z, max(1.0, to_h.length)))
    look_tilt = 6 * math.sin(t * 0.7) + 4 * math.sin(t * 1.9 + 1)
    neck_yaw = _clamp(rel, -115, 115) * watch * 0.65 + 28 * shake * math.sin(t * 2 * math.pi * 2.6)
    head_yaw = _clamp(rel, -115, 115) * watch * 0.35 - 18 * shake * math.sin(t * 2 * math.pi * 2.6 + 0.6) + look_tilt * watch
    snatch = ss(c - 0.5, c - 0.05, t) * (1 - ss(c + 0.3, c + 0.9, t))
    neck_pitch = 55 * snatch + _clamp(el - pitch, -40, 50) * watch * 0.55 - 35 * rear * (1 - ss(b("dragon_turn") + 0.05, b("dragon_turn") + 0.35, t)) \
        + 25 * rear * ss(b("dragon_turn") + 0.05, b("dragon_turn") + 0.35, t)
    head_pitch = 25 * snatch + _clamp(el - pitch, -40, 50) * watch * 0.35 + 6 * math.sin(t * 1.3) * pw
    # legs: hanging, reaching, as it comes in to the snatch and to land; tucked in flight
    legs = 1.0 - ss(c - 0.6, c - 0.2, t) * 0.6 - 0.4 * ss(c + 0.7, c + 1.2, t)
    legs = _clamp(legs + ss(L + 0.2, L + 0.9, t), 0.0, 1.0)
    legs = legs * (1 - pw)
    tail_yaw = 25 * math.sin(t * 0.55) * pw
    heave = pose_dragon(D, t, flap=_flap(t), amp=amp, glide=glide, neck_pitch=neck_pitch, neck_yaw=neck_yaw,
                        head_pitch=head_pitch, head_yaw=head_yaw, jaw=min(1.0, jaw), legs=legs, turn=yaw_rate,
                        tail_pitch=-25 * pw, tail_yaw=tail_yaw)
    # the wings: folded along its sides while it sits (they settle with a shrug now and then); spread wide to rear
    fold = pw * (1 - rear) * (1 - 0.15 * ss(0.85, 1.0, math.sin(t * 0.9 + 1.0)))
    fold = max(fold, ss(b("dive_after") + 0.3, b("dive_after") + 0.8, t))
    spread = pw * rear
    for side, sx in (("l", 1), ("r", -1)):
        e = D.wing[side].rotation_euler
        D.wing[side].rotation_euler = (e.x, e.y + math.radians(sx * (35 * spread - 25 * fold)), e.z + math.radians(-sx * 78 * fold))
        e = D.tip[side].rotation_euler
        D.tip[side].rotation_euler = (e.x, e.y - math.radians(sx * 20 * fold), e.z + math.radians(-sx * 80 * fold))
    plunge = ss(b("dive_after") - 0.3, b("dive_after") + 0.2, t)
    if plunge > 0:                                   # straight through the opening
        for sg in list(D.neck) + [D.head]:
            e_ = sg.rotation_euler
            sg.rotation_euler = (e_.x * (1 - 0.6 * plunge), e_.y, e_.z * (1 - plunge))
    D.root.location = p + Vector((0, 0, heave * (1 - pw)))
    D.root.rotation_euler = (math.radians(pitch), math.radians(bank), math.radians(yaw))
    E._dyaw = yaw
    bpy.context.view_layer.update()
    # on the bar: its feet on the bar, whatever its pose (the roar rocks it back on its haunches)
    if pw > 0:
        dz = BAR_Z - _feet_low(D)
        D.root.location = D.root.location + Vector((0, 0, dz * pw))
        bpy.context.view_layer.update()
    # the snatch: its jaws close on the hanging one, wherever the flight path put the head
    w = ss(c - 0.35, c - 0.02, t) * (1 - ss(c + 0.1, c + 0.45, t))
    if w > 0:
        want = cling_grip(E) + Vector((0, -0.35, -1.25))
        tip = D.head.matrix_world @ Vector((0, -1.25, -0.1))
        D.root.location = D.root.location + (want - tip) * w
        bpy.context.view_layer.update()


def poof(E, t):
    """The bite: the zombie goes in a puff of white smoke (blocky, the game's own), from the jaws."""
    if not hasattr(E, "poofs"):
        pm = bpy.data.materials.new("poof")
        pm.use_nodes = True
        pb = pm.node_tree.nodes["Principled BSDF"]
        pb.inputs["Base Color"].default_value = (0.92, 0.92, 0.9, 1)
        pb.inputs["Roughness"].default_value = 1.0
        pb.inputs["Alpha"].default_value = 0.85
        rnd = random.Random(11)
        E.poofs = []
        for k in range(16):
            ob = _cube(E, f"poof_{k}", 0.6, pm)
            a = rnd.uniform(0, 2 * math.pi)
            el = rnd.uniform(-0.4, 1.0)
            d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
            E.poofs.append((ob, d, rnd.uniform(1.2, 2.6), rnd.uniform(0.7, 1.3)))
    t0 = poof_at()
    dt = t - t0
    if not (0 <= dt < 1.1) or E.D.root.location.z < -100:
        for ob, *_ in E.poofs:
            ob.location = (0, 0, -300)
        return
    if getattr(E, "poof_c", None) is None:
        dragon(E, t0)
        E.poof_c = E.D.head.matrix_world @ Vector((0, -1.25, -0.4))
        dragon(E, t)
    for ob, d, sp, sz in E.poofs:
        r = sp * (1 - math.exp(-dt * 4.0))
        ob.location = E.poof_c + d * r + Vector((0, 0, 0.6 * dt))
        k = sz * (0.4 + 1.4 * ss(0.0, 0.12, dt)) * (1 - ss(0.45, 1.1, dt))
        ob.scale = (k, k, k)


# ------------------------------------------------------------------ the cast
def alive(pz, t, seed):
    """Never a statue: breathing, and a head that drifts a little, added on top of every pose."""
    def n(f, sd):
        return math.sin(t * f + sd) * 0.6 + math.sin(t * f * 2.31 + sd * 1.7) * 0.3 + math.sin(t * f * 4.07 + sd * 2.9) * 0.1
    pz = dict(pz)
    pz["chest_lean"] = pz.get("chest_lean", 0) + 1.6 * math.sin(t * 2 * math.pi / 3.1 + seed)
    pz["head_tilt"] = pz.get("head_tilt", 0) + 3.0 * n(0.6, seed + 1)
    pz["head_turn"] = pz.get("head_turn", 0) + 3.0 * n(0.5, seed + 2)
    pz["head_nod"] = pz.get("head_nod", 0) + 1.5 * n(0.7, seed + 3)
    return pz


def life(E, who, pz, face, t, seed):
    """Bodies never frozen in dialogue (the creator, 2026-11-25): a slow drift in the chest and head, and blinks."""
    pz = dict(pz)
    def n(f, sd):
        return math.sin(t * f + sd) * 0.6 + math.sin(t * f * 2.31 + sd * 1.7) * 0.3 + math.sin(t * f * 4.07 + sd * 2.9) * 0.1
    pz["chest_lean"] = pz.get("chest_lean", 0) + 1.2 * n(0.9, seed + 11)
    pz["head_nod"] = pz.get("head_nod", 0) + 1.5 * n(1.1, seed + 12)
    pz["head_tilt"] = pz.get("head_tilt", 0) + 1.5 * n(0.8, seed + 13)
    # no per-syllable head or shoulder moves: chapter 1's bodies only breathe and sway, slowly, while they talk
    # (a snap on each stressed syllable read as a glitch)
    # blinks: every few seconds, never in a scream
    per = 3.1 + 0.6 * math.sin(seed)
    ph = (t + seed * 0.37) % per
    bl = math.exp(-((ph - 0.06) / 0.045) ** 2)
    if bl > 0.05 and face.get("m_o", 0) < 0.6:
        if who == "steve":
            for k in ("both_to", "both_tm", "both_ti"):
                face[k] = lerp(face.get(k, 0.0), -1.0, bl)
        else:
            face["both_h"] = lerp(face.get("both_h", 1.6), 0.15, bl)
    return pz


def v10_pose(E, who, t):
    """Chapter 1 v10's pose for Steve ("S") or the Noob ("N") at its t = 48 + t (its last frame, going on)."""
    from ep09_new import NF, SF
    cap = {}
    name = "set_steve" if who == "S" else "set_noob"
    real = getattr(M, name)

    def grab(E_, loc, yaw, pz, face, t_, *a, **k):
        cap.update(loc=loc, yaw=yaw, pz=pz, face=face)
    setattr(M, name, grab)
    try:
        with InV10():
            if who == "S":
                T.steve(E, V10_END + t, SF)
            else:
                T.noob(E, V10_END + t, NF)
    finally:
        setattr(M, name, real)
    return cap


def mix_pose(a, c, w):
    """Pose dicts blended (a missing angle is 0: the rest pose)."""
    out = {}
    for k in set(a) | set(c):
        x, y = a.get(k), c.get(k)
        if isinstance(x, dict) or isinstance(y, dict):
            out[k] = mix_pose(x or {}, y or {}, w)
        elif isinstance(x or 0.0, (int, float)) and isinstance(y or 0.0, (int, float)):
            out[k] = lerp(x or 0.0, y or 0.0, w)
        else:
            out[k] = y if w > 0.5 else x
    return out


def mix_face(a, c, w):
    out = dict(a)
    for k, y in c.items():
        x = a.get(k, y)
        out[k] = lerp(x, y, w) if isinstance(y, (int, float)) and isinstance(x, (int, float)) else (y if w > 0.5 else x)
    for k in a:
        if k not in c:
            out[k] = a[k]
    return out


def _build_face(E, p, k, k1, f):
    """(yaw, aim yaw, aim elevation) as he places block k, his eyes going on to k1 (f: how far). The aim is
    blended as angles from where he stands (a point slid from the button to the frame passes through him); his
    body is turned a third of the way to the camera, blended as directions (an angle blend flips sides when the
    block is straight behind him from the camera)."""
    def aim(q):
        dq = q - p
        return (math.degrees(math.atan2(dq.x, -dq.y)),
                math.degrees(math.atan2(dq.z - 1.6, max(0.5, Vector((dq.x, dq.y, 0)).length))))
    (ty0, el0), (ty1, el1) = aim(_build_target(E, k)), aim(_build_target(E, k1))
    ty = ty0 + _rel(ty1 - ty0) * f
    cy = math.degrees(math.atan2(BUILD_CAM.x - p.x, -(BUILD_CAM.y - p.y)))
    fv = T.ydir(ty) * 0.65 + T.ydir(cy) * 0.35
    return math.degrees(math.atan2(fv.x, -fv.y)), ty, lerp(el0, el1, f)


def _build_target(E, k):
    if k >= 2:
        return Vector(E.portal_order[k - 2]["home"]) + Vector(E.PP.root.location)
    return gp(E, PILLAR + Vector((0.5, 0.5, 0)))


def steve_place_pose(E, t, pz):
    pt = place_times()
    k = max([i for i, x in enumerate(pt) if x <= t + 0.08] or [0])
    jab = math.exp(-((t - pt[k] + 0.03) / 0.07) ** 2) if b("steve_plan") - 0.1 <= t <= pt[-1] + 0.25 else 0.0
    pz["arm_sr"] = {"fwd": 55 + 35 * jab, "out": 12, "elbow": 40 - 30 * jab}
    return k


def _walk(pz, t, t0, rate, amp=0.3, lift=0.25):
    """The feet now come from the gait (planted, from the distance walked: see GAIT below); this only returns the
    stride's phase angle for the arms to swing against."""
    return math.pi * CUR_PHASE.get("S", 0.0)


# ------------------------------------------------------------------ the gait: feet planted, from the distance walked
# Every walk and run is driven by how far the body has actually gone along the way it faces (recorded once from the
# scene, frame by frame: movie/ep02_v8/gait.json), never by a clock: a planted foot moves back under the body at
# exactly the body's speed, so it stays put on the grass whether the body speeds up, slows down, backs off or stops.
# Rigid block legs (the Noob, the zombies) pivot at the hip: the stance leg's angle is asin(offset / leg length) and
# the hips rise and fall with it (an inverted pendulum, the way a stiff-legged walk really moves).
GAIT_FILE = os.path.join(HERE, "..", "..", "movie", "ep02_v9", "gait.json")
L_HIP = {"N": 0.769, "Z": 0.881}                 # hip height above the sole (measured on the rigs)
STEVE_FOOT = 1.0 / 0.97                          # Steve's foot controls: rig units per metre (measured)
GAIT_DT = 1.0 / 48
CUR_PHASE = {}
_GAIT = {}


def _step_len(who, v):
    v = abs(v)
    if who == "S":
        return 0.62 + 0.6 * ss(1.8, 4.8, v)     # a walk's step, a run's stride (quick, short: legs this short)
    if who == "N":
        return 0.5 + 0.42 * ss(1.8, 3.6, v)
    return 0.5                                   # the zombies' short, dragging steps


def _gait_load(E):
    if _GAIT:
        return _GAIT
    data = None
    if os.path.exists(GAIT_FILE):
        try:
            data = json.load(open(GAIT_FILE))
            if data.get("beats") != {k: list(v) for k, v in B.items() if k in data.get("beats", {})} \
                    or data.get("version") != GAIT_VERSION:
                print("gait.json is stale: recording the paths again")
                data = None
        except Exception:
            data = None
    if data is None:
        data = gait_record(E)
    for who, rows in data["tracks"].items():
        prog, ph, xs, live = [0.0], [0.0], [], []
        for i, r in enumerate(rows):
            live.append(r is not None)
        for i in range(1, len(rows)):
            a, c = rows[i - 1], rows[i]
            if a is None or c is None or abs(c[2] - a[2]) > 0.25:       # hidden, or a jump off the ground
                prog.append(prog[-1])
                ph.append(ph[-1])
                continue
            yw = math.radians(c[3])
            along = (c[0] - a[0]) * math.sin(yw) - (c[1] - a[1]) * math.cos(yw)
            dv = math.copysign(math.hypot(c[0] - a[0], c[1] - a[1]), along)   # steps for the whole move
            prog.append(prog[-1] + dv)
            v = dv / GAIT_DT
            ph.append(ph[-1] + dv / _step_len(who[0], v))
        _GAIT[who] = (prog, ph, live)
    return _GAIT


def _gait_at(E, who, t):
    """(phase in steps, speed m/s along the facing, step length) at time t."""
    prog, ph, live = _gait_load(E)[who]
    x = t / GAIT_DT
    i = int(max(0, min(len(prog) - 2, math.floor(x))))
    f = max(0.0, min(1.0, x - i))
    phase = ph[i] + (ph[i + 1] - ph[i]) * f
    j0, j1 = max(0, i - 2), min(len(prog) - 1, i + 3)
    v = (prog[j1] - prog[j0]) / ((j1 - j0) * GAIT_DT)
    return phase, v, _step_len(who[0], v)


def _gait_w(v):
    return ss(0.08, 0.35, abs(v))


def _rigid_legs(phase, s, L, pitch=0.0):
    """Leg angles (degrees, + forward) for a stiff-legged walk and the root's drop (m) that keeps the stance foot on
    the ground: (stance_is_first_leg, stance_fwd, swing_fwd, drop)."""
    n = math.floor(phase)
    fr = phase - n
    half = s / 2
    x = (fr - 0.5) * s                            # how far the hip is past the planted foot
    a_st = math.asin(max(-0.95, min(0.95, x / L)))
    a_max = math.asin(max(-0.95, min(0.95, half / L)))
    sw = fr * fr * (3 - 2 * fr)
    swing = -a_max + 2 * a_max * sw
    drop = L * (math.cos(a_st) - math.cos(math.radians(pitch)))
    return n % 2 == 0, math.degrees(-a_st) + pitch, math.degrees(swing) + pitch, drop


def gait_steve(E, t, p, pz):
    """Steve's feet: each foot planted while the body passes over it, then swung forward. Walking, one foot is
    always down; running, each foot is down for less of the stride (a moment with both off the ground), so the
    planted foot never has to reach farther than his legs do."""
    phase, v, s = _gait_at(E, "S", t)
    CUR_PHASE["S"] = phase
    w = _gait_w(v)
    if w <= 0.0:
        return p
    d = lerp(0.5, 0.3, ss(2.2, 4.5, abs(v)))      # the part of a two-step cycle each foot is down
    run = ss(2.4, 4.0, abs(v))
    lift = 0.12 + 0.2 * ss(1.8, 3.6, abs(v))
    out = []
    for off in (0.0, 0.5):
        q = (phase / 2.0 + off) % 1.0
        if q < d:
            y = (q / d - 0.5) * 2 * s * d
            z = 0.0
        else:
            r = (q - d) / (1 - d)
            sm = r * r * (3 - 2 * r)
            y = s * d - 2 * s * d * sm
            z = lift * math.sin(math.pi * r)
        out.append({"y": y * STEVE_FOOT, "z": z})
    for key, g in (("foot_sl", out[0]), ("foot_sr", out[1])):
        f0 = pz.get(key, {})
        pz[key] = dict(f0, y=lerp(f0.get("y", 0.0), g["y"], w), z=lerp(f0.get("z", 0.0), g["z"], w))
    fr = phase % 1.0
    bob = (-0.03 * (2 * fr - 1) ** 2 * (1 - run) + 0.06 * run * math.sin(math.pi * fr)) * w
    return p + Vector((0, 0, bob))


def gait_rigid(E, who, t, pz, keys, pitch=0.0):
    """The Noob's or a zombie's legs from the gait; returns the root's drop (m)."""
    phase, v, s = _gait_at(E, who, t)
    w = _gait_w(v)
    if w <= 0.0:
        return 0.0
    first, a_st, a_sw, drop = _rigid_legs(phase, s, L_HIP[who[0]], pitch)
    k1, k2 = keys
    for key, ang in ((k1, a_st if first else a_sw), (k2, a_sw if first else a_st)):
        f0 = pz.get(key, {})
        pz[key] = dict(f0, fwd=lerp(f0.get("fwd", pitch), ang, w))
    return drop * w


GAIT_VERSION = 11


def _gait_noob(E, t, p, pz):
    if getattr(E, "gait_recording", False):
        return p
    return p + Vector((0, 0, gait_rigid(E, "N", t, pz, ("leg_sl", "leg_sr"))))


def gait_record(E):
    """Every character's path, frame by frame (positions only: the rigs are not posed), saved to GAIT_FILE."""
    rec = {}
    real_s, real_n = M.set_steve, M.set_noob
    saved_d = (E.D.root.location.copy(), tuple(E.D.root.rotation_euler))
    saved_s = E.S.holder.location.copy()
    saved_n = (E.N.root.location.copy(), tuple(E.N.root.scale))

    def fake_s(E_, loc, yaw, *a, **k):
        rec["S"] = (Vector(loc), yaw)

    def fake_n(E_, loc, yaw, *a, **k):
        if k.get("N") in (None, E.N):
            rec["N"] = (Vector(loc), yaw)
    M.set_steve, M.set_noob = fake_s, fake_n
    E.gait_recording = True
    tracks = {"S": [], "N": [], **{f"Z{k}": [] for k in range(len(E.Z))}}
    n = int(round(E.tl["length"] / GAIT_DT)) + 2
    try:
        for i in range(n):
            t = i * GAIT_DT
            rec.clear()
            if b("sky_roar") - 0.5 <= t <= b("run"):
                dragon(E, t)
                bpy.context.view_layer.update()
            steve(E, t)
            noob(E, t)
            for who in ("S", "N"):
                r = rec.get(who)
                hidden = r is None or r[0].z < -100
                tracks[who].append(None if hidden else [r[0].x, r[0].y, r[0].z, r[1]])
            for k in range(len(E.Z)):
                st = zombie_state(E, k, t)
                ok = st is not None and "p" in st and st.get("phase") is not None and st.get("lift", 0) <= 0
                tracks[f"Z{k}"].append([st["p"].x, st["p"].y, st["p"].z, st["yaw"]] if ok else None)
    finally:
        M.set_steve, M.set_noob = real_s, real_n
        E.gait_recording = False
        E.D.root.location, E.D.root.rotation_euler = saved_d
        E.S.holder.location = saved_s
        E.N.root.location, E.N.root.scale = saved_n
        bpy.context.view_layer.update()
    data = {"version": GAIT_VERSION, "beats": {k: list(v) for k, v in B.items()}, "dt": GAIT_DT, "tracks": tracks}
    try:
        os.makedirs(os.path.dirname(GAIT_FILE), exist_ok=True)
        json.dump(data, open(GAIT_FILE, "w"))
    except OSError:
        pass
    return data


def _head_to(yaw, p, tgt, lim=60.0):
    d = tgt - p
    return _clamp(_wrap(_yaw(d) - yaw), -lim, lim)


def _nod_to(p, tgt, h=1.6):
    d = tgt - (p + Vector((0, 0, h)))
    return -math.degrees(math.atan2(d.z, max(0.3, Vector((d.x, d.y, 0)).length)))


def run_path(E, who):
    """Their run to the portal and the leap through it: (start, the take-off spot, the far side)."""
    if who == "steve":
        a, b_ = STEVE_D, Vector((-4.2, 2.0, 0))
    else:
        a, b_ = NOOB_D, Vector((-2.1, 2.2, 0))
    return gp(E, a), gp(E, b_), gp(E, Vector((b_.x, PORTAL.y + 1.6, 0)))


def _run_jump(E, t, who, pz):
    """Running to the portal and diving through: returns (position, yaw, hidden)."""
    a, tk, far = run_path(E, who)
    lag = 0.0 if who == "steve" else 0.12
    r0, r1 = b("run") + lag, b("jump") + 0.05 + lag
    if t < r1:
        u = ss(r0, r1, t) if who else 0
        u = (t - r0) / (r1 - r0) if t > r0 else 0.0
        u = u * u * (1.6 - 0.6 * u) if u < 1 else 1.0
        p = a.lerp(tk, min(1.0, u))
        return p, _yaw(tk - a), False, max(0.0, t - r0)
    dt = t - r1
    T = 0.55
    u = min(1.0, dt / T)
    p = tk.lerp(far, u) + Vector((0, 0, 1.5 * math.sin(math.pi * u * 0.85) + 0.3 * u))
    return p, _yaw(far - tk), p.y > PORTAL.y + 0.35, None


def steve(E, t):
    from ep09_new import SF
    face = dict(SF["flat"])
    pz = {"arm_sr": {"fwd": 25, "out": 12, "elbow": 35}, "arm_sl": {"fwd": 10, "out": 8, "elbow": 20}}
    pt = place_times()
    E.S.holder.hide_render = False
    for ob in E.S.holder.children_recursive:
        ob.hide_render = False
    if t < b("steve_plan"):
        # as v10 leaves him (looking up at the tear, the pickaxe by his thigh), until the day comes back; then he
        # lowers his eyes and turns to the Noob: "New rule."
        p = gp(E, STEVE0)
        yaw = E1._yawto(p, E.land) - 8
        pz["arm_sr"] = dict(T.THIGH)
        face = dict(SF["flat"])
        face.update({"bb_raise": -0.2, "m_arch": 0.08})
    elif t < b("build") + 2.4:
        u = ss(b("steve_plan"), b("steve_plan") + 1.3, t)
        p = gp(E, STEVE0.lerp(_build_spot(E, t), u))
        k = steve_place_pose(E, t, pz)
        # his eyes travel from the block he places to the next (no snap to each new block)
        ptk = place_times()
        k1 = min(k + 1, len(ptk) - 1)
        f = 0.0 if k1 == k else _clamp((t + 0.08 - ptk[k]) / (ptk[k1] - ptk[k]), 0.0, 1.0)
        f = 0.5 * f + 0.5 * f * f * (3 - 2 * f)
        yaw, ty, el = _build_face(E, p, k, k1, f)
        pt_all = place_times()
        jab = math.exp(-((t - pt_all[k] + 0.03) / 0.07) ** 2) if b("steve_plan") - 0.1 <= t <= pt_all[-1] + 0.25 else 0.0
        pz["arm_sr"] = {"fwd": 55 + 0.9 * max(0.0, el) + 30 * jab, "out": 12, "elbow": 35 - 30 * jab}
        sp = (_build_spot(E, t + 0.05) - _build_spot(E, t - 0.05)).length / 0.1
        if sp > 0.4 and u >= 1:
            _walk(pz, t, b("steve_plan"), 1.7, 0.28, 0.2)
        pz["head_turn"] = max(-50.0, min(50.0, _wrap(ty - yaw)))
        w0 = ss(b("steve_plan"), b("steve_plan") + 0.8, t)            # from "New rule." (turned to the Noob)
        y0 = E1._yawto(gp(E, STEVE0), E.land) - 8
        yaw = y0 + _rel(yaw - y0) * w0                              # he turns round to the frame the same way
        pz["head_turn"] *= w0
        pt_ = ss(7.6, 7.95, t) * (1 - ss(8.95, 9.5, t))
        if pt_ > 0:
            bd = gp(E, PILLAR + Vector((0.5, 0.5, 0))) - p
            by = math.degrees(math.atan2(bd.x, -bd.y))
            pz["arm_sl"] = {"fwd": 80 * pt_, "out": 10 + 0.6 * max(-60.0, min(60.0, _rel(by - yaw))) * pt_, "elbow": 8}
            ny = math.degrees(math.atan2(gp(E, NOOB_WATCH).x - p.x, -(gp(E, NOOB_WATCH).y - p.y)))
            pz["head_turn"] = lerp(pz["head_turn"], max(-60.0, min(60.0, _rel(ny - yaw))), pt_)
            face = dict(SF["flat"])
            face.update({"bb_tilt": 0.3, "bb_raise": -0.05})
        if 0 < u < 1:
            _walk(pz, t, b("steve_plan"), 1.6)
        # he looks up at the block he places (blended with the pointing, no switch)
        pz["head_nod"] = lerp(-0.9 * _clamp(el, -10, 50) * w0, -6.0, pt_)
        pz["chest_lean"] = -0.25 * _clamp(el, 0, 50) * (1 - pt_)
        pz["chest_side"] = 4 * math.sin((t - b("steve_plan")) * 2.4) * (1 - pt_)   # his weight shifts as he works
    elif t < b("steve_dont"):
        u = ss(b("build") + 2.4, b("build") + 2.9, t)
        p = gp(E, _build_spot(E, b("build") + 2.4).lerp(STEVE_DONT, u))
        d = gp(E, PORTAL) - p
        yaw = math.degrees(math.atan2(d.x, -d.y))
        n_ = len(place_times()) - 1                                 # from how the build left him (no snap)
        y_b, ty_b, el_b = _build_face(E, gp(E, _build_spot(E, b("build") + 2.4)), n_, n_, 0.0)
        yaw = y_b + _wrap(yaw - y_b) * ss(b("build") + 2.4, b("build") + 2.9, t)
        w_ = ss(b("build") + 2.4, b("build") + 2.8, t)
        pz["head_nod"] = lerp(-0.9 * _clamp(el_b, -10, 50), -14 * u, w_)
        pz["head_turn"] = max(-50.0, min(50.0, _wrap(ty_b - y_b))) * (1 - w_)
        face = dict(SF["smug"])
        pz["arm_sl"] = {"fwd": 5, "out": 30, "elbow": 80}
    elif t < b("portal_open"):
        p = gp(E, STEVE_DONT)
        d = gp(E, NOOB_BTN) - p
        yn = math.degrees(math.atan2(d.x, -d.y))
        dpt = gp(E, PORTAL) - p
        yp_ = math.degrees(math.atan2(dpt.x, -dpt.y))                # the startle: the short way round, 0.4 s
        yaw = yp_ + _wrap(yn - yp_) * ss(b("steve_dont") - 0.15, b("steve_dont") + 0.25, t)
        k = ss(b("steve_dont") - 0.02, b("steve_dont") + 0.18, t)
        pz["arm_sl"] = {"fwd": 75 * k, "out": 18, "elbow": 28}
        pz["chest_lean"] = 8 * k
        face = dict(SF["scared"])
        if t >= b("press"):
            face = dict(SF["stunned"])
    elif t < b("pour_hand"):
        # the portal opens: shock, his arms come down slowly
        p = gp(E, STEVE_DONT)
        yaw = _yaw(gp(E, PORTAL) - p)
        pz["arm_sl"] = {"fwd": 30, "out": 25, "elbow": 40}
        pz["arm_sr"] = {"fwd": 30, "out": 25, "elbow": 40}
        pz["chest_lean"] = -6
        face = dict(SF["stunned"])
    elif t < b("chaos"):
        # frozen, afraid of a false move; the hand; the lock; the lunge: he throws himself back; terrified
        p = steve_spot(E, t)
        z1 = zombie_state(E, 1, t)
        z0 = zombie_state(E, 0, t)
        watch = (z1["p"] if (z1 and t >= b("pour_out") + 0.9) else (z0["p"] if z0 else gp(E, PORTAL))) + Vector((0, 0, 1.8))
        y_watch = _yaw(watch - p)
        lunge_t = b("lunge") + 1.0
        rec = ss(lunge_t - 0.25, lunge_t + 0.05, t) * (1 - 0.7 * ss(lunge_t + 0.5, lunge_t + 1.2, t))   # the recoil, then guard
        backing = ss(b("lunge") + 0.8, b("lunge") + 1.3, t) * (1 - ss(b("lunge") + 1.4, b("lunge") + 1.6, t)) \
            + ss(b("lunge") + 1.6, b("lunge") + 1.7, t) * (1 - ss(b("steve_back", 1) - 0.2, b("steve_back", 1), t))
        yaw = y_watch
        pz["head_turn"] = 0.0
        pz["head_nod"] = _nod_to(p, watch) * 0.5
        creep = ss(b("pour_hand"), b("pour_out"), t)
        pz["arm_sl"] = {"fwd": 30 + 50 * rec, "out": 25 + 15 * rec, "elbow": 40 + 40 * rec}
        pz["arm_sr"] = {"fwd": 18 + 8 * rec, "out": 32 + 12 * rec, "elbow": 25}      # the pickaxe held low, out to his side
        pz["chest_lean"] = -6 - 3 * creep - 14 * rec * (1 - 0.5 * ss(lunge_t + 0.8, lunge_t + 1.6, t))
        pz["chest_twist"] = -10 * rec
        if backing > 0.05:
            _walk(pz, t, b("lunge") + 0.8, 2.4 if t < b("lunge") + 1.5 else 1.2, 0.32 * backing, 0.2 * backing)
        if b("hit") <= t:
            pz["arm_sl"]["fwd"] += 40 * (1 - ss(b("hit") + 0.4, b("hit") + 0.9, t))
        face = dict(SF["scared"])
        face.update({"both_ps": 0.6})
        if t < b("pour_out"):
            face = dict(SF["stunned"])
        w_pose = ss(22.15, 22.35, t) * (1.0 - ss(24.42, 24.80, t))
        if w_pose > 0.0:
            from ep09_new import flat, unflat
            sp_base = flat(E.lib["idle (Benly 2.2)"])
            sp_base.update(flat(pz))
            film_pz = unflat(sp_base)
            w_br = ss(22.35, 22.56, t)
            r_snap = back_out(_clamp((t - 22.56) / 0.20, 0.0, 1.0), 1.7)
            w_rc = ss(22.56, 22.70, t)
            w_gd = ss(22.76, 22.95, t)
            nod0 = _nod_to(p, watch) * 0.5
            ch_lean = lerp(-8.0 - 14.0 * r_snap, -6.0, w_gd)
            ch_twist = lerp(lerp(-6.0, -14.0, w_rc), -10.0, w_gd)
            h_nod = lerp(lerp(nod0, -12.0, w_rc), nod0, w_gd)
            h_drop = lerp(lerp(0.11, 0.16, ss(22.56, 22.72, t)), 0.14, w_gd)
            sr_fwd = lerp(lerp(lerp(18.0, 22.0, w_br), 24.0, w_rc), 19.0, w_gd)
            sr_elb = lerp(lerp(lerp(30.0, 36.0, w_br), 42.0, w_rc), 32.0, w_gd)
            sr_out = lerp(lerp(lerp(-4.0, -6.0, w_br), -8.0, w_rc), -6.0, w_gd)
            sr_tw = lerp(lerp(lerp(26.0, 34.0, w_br), 42.0, w_rc), 38.0, w_gd)
            sl_fwd = lerp(lerp(lerp(36.0, 44.0, w_br), 72.0, w_rc), 44.0, w_gd)
            sl_out = lerp(lerp(lerp(14.0, 12.0, w_br), 18.0, w_rc), 8.0, w_gd)
            sl_elb = lerp(lerp(lerp(54.0, 64.0, w_br), 48.0, w_rc), 76.0, w_gd)
            sl_tw = lerp(lerp(lerp(8.0, 16.0, w_br), 10.0, w_rc), 22.0, w_gd)
            new_pz = {
                "root_yaw": 0.0,
                "chest_lean": ch_lean,
                "chest_twist": ch_twist,
                "head_turn": 0.0,
                "head_tilt": 0.0,
                "head_nod": h_nod,
                "hips_drop": h_drop,
                "arm_sr": {"fwd": sr_fwd, "elbow": sr_elb, "out": sr_out, "twist": sr_tw},
                "arm_sl": {"fwd": sl_fwd, "out": sl_out, "elbow": sl_elb, "twist": sl_tw},
                "foot_sl": {"x": -0.08, "y": 0.0, "z": 0.0, "yaw": -8.0},
                "foot_sr": {"x": 0.08, "y": 0.0, "z": 0.0, "yaw": 8.0},
            }
            pz = mix_pose(film_pz, new_pz, w_pose)
            face.setdefault("bb_squeeze", 0.0)
            new_face = dict(SF["scared"])
            new_face.update({
                "both_to": 0.45, "both_tm": 0.50, "both_ti": 0.45, "both_ps": 0.45,
                "bb_raise": 0.6, "bb_squeeze": 0.4,
                "m_o": lerp(0.75, 0.62, ss(22.90, 23.30, t)),
            })
            face = mix_face(face, new_face, w_pose)
    elif t < b("notice"):
        # the chaos: pushed back, flinging his arms, dodging
        u = ss(b("chaos"), b("chaos") + 1.8, t)
        p = gp(E, STEVE_BACKED.lerp(STEVE_DODGE, u))
        zs = zombie_state(E, 1, t)
        dz = (zs["p"] if zs else gp(E, PORTAL)) - p
        yaw = _yaw(dz)
        fl = math.sin((t - b("chaos")) * 5.0)
        pz["arm_sl"] = {"fwd": 60 + 30 * fl, "out": 40, "elbow": 30}
        pz["arm_sr"] = {"fwd": 60 - 30 * fl, "out": 40, "elbow": 30}
        pz["chest_lean"] = -8
        if 0 < u < 1:
            _walk(pz, t, b("chaos"), 2.0)
        face = dict(SF["scared"])
    elif t < b("dash"):
        # he sees it: the button blinks, the portal pulses, one more comes through. Twice. His eyes go from one to
        # the other; his face hardens. "Plan B!": the pickaxe goes up on "B"
        p = gp(E, STEVE_DODGE)
        btn = gp(E, PILLAR + Vector((0.5, 0.5, 0))) + Vector((0, 0, 1.1))
        prt = gp(E, PORTAL) + Vector((0, 0, 3.0))
        y_b, y_p = _yaw(btn - p), _yaw(prt - p)
        yaw = y_b + _wrap(y_p - y_b) * 0.5
        f1, f2 = button_flashes()[3], button_flashes()[4]
        to_p = ss(f1 + 0.15, f1 + 0.4, t) - ss(f2 - 0.3, f2 - 0.05, t) + ss(f2 + 0.15, f2 + 0.4, t) - ss(f2 + 0.6, f2 + 0.85, t)
        tgt = btn.lerp(prt, _clamp(to_p, 0, 1))
        pz["head_turn"] = _head_to(yaw, p, tgt)
        pz["head_nod"] = _nod_to(p, tgt) * 0.6
        face = dict(SF["scared"]) if t < f2 + 0.6 else dict(SF["flat"])
        if t >= f2 + 0.6:
            hard = ss(f2 + 0.6, f2 + 1.0, t)
            face.update({"bb_tilt": 0.55 * hard, "bb_raise": -0.15 * hard, "both_to": -0.15, "both_tm": -0.15, "m_arch": 0.1})
            yaw = lerp(yaw, _yaw(btn - p) - 30, ss(f2 + 0.6, f2 + 1.1, t))
            pz["head_turn"] = lerp(pz["head_turn"], 0.0, ss(f2 + 0.6, f2 + 1.1, t))
        k = ss(b("steve_planb") + 0.45, b("steve_planb") + 0.75, t)
        pz["arm_sr"] = {"fwd": lerp(30, 85, k), "out": lerp(15, 20, k), "elbow": lerp(40, 0, k)}
        pz["arm_sl"] = {"fwd": 20, "out": 15, "elbow": 60}
    elif t < b("smash") + 0.6:
        # the dash; the wind-up (the pickaxe high, leaning back); the swing in slow motion; the hit
        u = ss(b("dash"), b("dash", 1), t)
        p = gp(E, STEVE_DODGE.lerp(STEVE_SMASH, u))
        d = gp(E, STEVE_SMASH) - gp(E, STEVE_DODGE)
        yaw = lerp(_yaw(d), 90.0, ss(b("dash", 1) - 0.3, b("dash", 1), t))
        H = smash_at()
        if t < b("dash", 1) - 0.1:
            ph = _walk(pz, t, b("dash"), 2.6, 0.45, 0.3)
            pz["chest_lean"] = 14
            pz["arm_sl"] = {"fwd": -40 * math.sin(ph), "out": 10, "elbow": 60}
            pz["arm_sr"] = {"fwd": 45, "out": 16, "elbow": 70}
        else:
            # the wind-up, in one continuous slow-motion movement: up in front, then back over his shoulder, the
            # torso twisting away, the front foot lifting (full coil 5 frames before the strike); the strike in 3 frames;
            # the hit-stop (apply) holds 2 frames on contact; then he recovers
            up = ss(b("windup") - 0.05, b("windup", 1), t)
            coil = ss(b("swing"), H - 0.21, t)
            down = ss(H - 0.125, H, t)
            rec = ss(H + 0.09, H + 0.6, t)
            arm = lerp(45, 150, up) + 52 * coil
            pz["arm_sr"] = {"fwd": lerp(arm, 70, down) + 30 * rec, "out": 8 + 6 * coil,
                            "elbow": lerp(lerp(70, 35, up) + 15 * coil, 0, down) + 30 * rec}
            pz["arm_sl"] = {"fwd": lerp(25 + 20 * coil, 50, down), "out": 15, "elbow": 40}
            pz["chest_lean"] = lerp(lerp(-2, -10, up) - 8 * coil, 24, down) - 12 * rec
            pz["chest_twist"] = lerp(-10 * up - 22 * coil, 10, down) * (1 - rec)
            pz["head_nod"] = lerp(-6 * coil, 14, down) * (1 - rec)
            pz["foot_sl"] = {"y": -0.2 * coil * (1 - down), "z": 0.16 * coil * (1 - down)}
        face = dict(SF["flat"])
        face.update({"bb_tilt": 0.6, "bb_raise": -0.18, "both_to": -0.1, "both_tm": -0.1, "m_arch": 0.15})
    elif t < b("sky_roar"):
        # the suck, the quiet: he staggers back, straightens, breathes out; "...Never again."
        st_ = ss(b("quiet") - 0.1, b("quiet") + 0.9, t)
        p = gp(E, STEVE_SMASH.lerp(STEVE_TIRED, st_))
        if 0 < st_ < 1:
            _walk(pz, t, b("quiet") - 0.1, 1.4, 0.22, 0.16)
        yp = _yaw(gp(E, PORTAL) - p)
        yaw = lerp(90.0, yp + 25, ss(b("suck") + 0.1, b("suck") + 0.8, t))
        yaw = lerp(yaw, 10.0, ss(b("quiet") + 0.2, b("quiet") + 1.0, t))
        breath = math.sin(max(0.0, t - b("quiet")) * 2 * math.pi / 2.2)
        pz["chest_lean"] = 2.5 + 2 * breath
        pz["arm_sr"] = {"fwd": 8, "out": 10, "elbow": 10}
        pz["arm_sl"] = {"fwd": 5, "out": 8, "elbow": 10}
        pz["head_nod"] = 8 * ss(b("quiet"), b("quiet") + 0.8, t)
        face = dict(SF["flat"])
        face.update({"both_to": -0.5, "both_tm": -0.55, "both_ti": -0.45})
        if b("steve_never", 1) + 0.15 <= t:
            k = ss(b("steve_never", 1) + 0.15, b("steve_never", 1) + 0.55, t)
            pz["head_turn"] = 18 * k
            pz["head_nod"] = 8 - 14 * k
            face = dict(SF["flat"])
        if b("suck") <= t < b("quiet"):
            face = dict(SF["stunned"])
    elif t < b("run"):
        # the dragon: the shadow, the dive, the snatch, the circle; the Noob's question; "Yes."; the roar;
        # "Into the portal. Now!"
        bk = ss(b("sky_roar") + 1.0, b("catch") + 0.7, t)
        p = gp(E, STEVE_TIRED.lerp(STEVE_D, bk))
        if 0.02 < bk < 0.98:
            _walk(pz, t, b("dive"), 1.8, 0.25, 0.15)
        dh = _sky_look(E, p, t)
        y_d = _yaw(dh - p)
        # his body turns to it (head first, then shoulders and hips: the head leads by a few frames)
        yaw = _yaw(Vector((-0.6, 1.0, 0))) + _wrap(y_d - _yaw(Vector((-0.6, 1.0, 0)))) * (0.55 + 0.4 * ss(b("circle"), b("circle") + 1.2, t))
        # backing away: his back to where he is going (his head stays on it)
        y_back = _yaw(STEVE_TIRED - STEVE_D)
        wb = ss(b("sky_roar") + 0.8, b("sky_roar") + 1.3, t) * (1 - ss(b("catch") + 0.4, b("catch") + 1.2, t))
        yaw = yaw + _wrap(y_back - yaw) * 0.85 * wb
        pz["head_turn"] = _head_to(yaw, p, dh, 65)
        pz["head_nod"] = _nod_to(p, dh) * 0.7
        face = dict(SF["stunned"])
        if t >= b("dive") + 0.6:
            face = dict(SF["scared"])
        if b("circle") + 1.0 <= t < b("dragon_turn"):
            face = dict(SF["flat"])                              # deadpan, watching it
        if b("noob_dragon") + 3.2 <= t < b("dragon_turn"):       # "...dragons too?": he looks at the Noob; "Yes."
            n_ = Vector(E.N.root.location) + Vector((0, 0, 1.3))
            k = ss(b("noob_dragon") + 3.2, b("noob_dragon") + 3.7, t)
            pz["head_turn"] = lerp(pz["head_turn"], _head_to(yaw, p, n_, 25), k)
            pz["head_nod"] = lerp(pz["head_nod"], 4.0, k)
            face = dict(SF["flat"])
            face.update({"both_to": -0.45, "both_tm": -0.5, "both_ti": -0.4})
        if t >= b("dragon_turn"):
            face = dict(SF["scared"])
            pz["chest_lean"] = -8 * ss(b("dragon_turn") + 0.1, b("dragon_turn") + 0.3, t)
        if t >= b("steve_go") - 0.1:
            # urgent: he turns to the Noob (head, then body), his left arm flung out at the portal beside them
            # three-quarter to us (away from the portal, toward the Noob), his left arm flung back at the portal
            k = ss(b("steve_go") - 0.1, b("steve_go") + 0.3, t)
            n_ = Vector(E.N.root.location) + Vector((0, 0, 1.3))
            # he turns his torso to the portal and points straight at it; his head back to the Noob as he shouts
            prt = gp(E, PORTAL) + Vector((0, 0, 3.0))
            y_p = _yaw(Vector(((prt - p).x, (prt - p).y, 0)))
            yaw = yaw + _wrap(y_p - yaw) * ss(b("steve_go") - 0.1, b("steve_go") + 0.35, t)
            pz["head_turn"] = lerp(pz["head_turn"], _head_to(yaw, p, n_, 40), 0.35 * k * (1 - ss(b("steve_go") + 0.9, b("steve_go") + 1.3, t)))
            pz["head_nod"] = lerp(pz["head_nod"], 2.0, k)
            pz["head_tilt"] = 0.0
            pz["arm_sr"] = {"fwd": 86 * k, "out": 6, "elbow": 6}          # the pickaxe hand, on the camera's side
            pz["arm_sl"] = {"fwd": 8, "out": 6, "elbow": 14}
            pz["chest_twist"] = 12 * k
            face = dict(SF["scared"])
            face.update({"bb_tilt": 0.45, "bb_raise": -0.05, "m_o": 0.3})
        else:
            pz["arm_sr"] = {"fwd": 6, "out": 5, "elbow": 10}
    else:
        p, yaw, hidden, rt = _run_jump(E, t, "steve", pz)
        if hidden:
            E.S.holder.location = (0, 0, -300)
            return
        if rt is not None:
            ph = _walk(pz, t, b("run") - 0.1, 2.7, 0.5, 0.32)
            pz["chest_lean"] = 18
            pz["arm_sl"] = {"fwd": -45 * math.sin(ph), "out": 12, "elbow": 70}
            pz["arm_sr"] = {"fwd": 45 * math.sin(ph) + 20, "out": 15, "elbow": 70}
        else:
            pz["chest_lean"] = 35
            pz["arm_sl"] = {"fwd": 160, "out": 10, "elbow": 5}
            pz["arm_sr"] = {"fwd": 160, "out": 10, "elbow": 5}
            pz["foot_sl"] = {"y": 0.3, "z": 0.2}
            pz["foot_sr"] = {"y": 0.45, "z": 0.3}
        face = dict(SF["scared"])
    p_ground_z = p.z
    if not getattr(E, "gait_recording", False):
        p = gait_steve(E, t, p, pz)
        w_feet = ss(22.15, 22.35, t) * (1.0 - ss(22.98, 23.12, t))
        if w_feet > 0.0:
            u_dir = STEVE_BACKED - STEVE_DONT
            u_dir = Vector((u_dir.x, u_dir.y, 0.0)).normalized()
            u0 = _clamp((t - 22.25) / 0.15, 0.0, 1.0)
            u1 = _clamp((t - 22.54) / 0.08, 0.0, 1.0)
            u2 = _clamp((t - 22.62) / 0.10, 0.0, 1.0)
            u3 = _clamp((t - 22.72) / 0.16, 0.0, 1.0)
            s_sl = 0.064 * ss(0.0, 1.0, u0) + (0.68 - 0.064) * ss(0.0, 1.0, u1) + (1.14 - 0.68) * ss(0.0, 1.0, u3)
            s_sr = 1.08 * ss(0.0, 1.0, u2)
            z_sl = 0.05 * math.sin(math.pi * u0) + 0.15 * math.sin(math.pi * u1) + 0.15 * math.sin(math.pi * u3)
            z_sr = 0.15 * math.sin(math.pi * u2)
            yw = math.radians(yaw)
            cy, sy = math.cos(yw), math.sin(yw)
            lat = Vector((cy, sy, 0.0)) * (0.10 / STEVE_FOOT)
            base0 = Vector((STEVE_DONT.x, STEVE_DONT.y, 0.0))
            p_xy = Vector((p.x, p.y, 0.0))
            for key, s_f, z_f, sgn in (("foot_sl", s_sl, z_sl, -1.0), ("foot_sr", s_sr, z_sr, 1.0)):
                fw = base0 + u_dir * s_f + lat * sgn
                d = fw - p_xy
                lx = (d.x * cy + d.y * sy) * STEVE_FOOT
                ly = (-d.x * sy + d.y * cy) * STEVE_FOOT
                f0 = pz.get(key, {})
                pz[key] = dict(f0, x=lerp(f0.get("x", 0.0), lx, w_feet),
                               y=lerp(f0.get("y", 0.0), ly, w_feet),
                               z=lerp(f0.get("z", 0.0), z_f, w_feet))
            p = Vector((p.x, p.y, lerp(p.z, p_ground_z, w_feet)))
    pz = life(E, "steve", alive(pz, t, 21), face, t, 21)
    w = ss(b("look_up") + 0.05, b("look_up") + 0.65, t)
    if w < 1:                                                     # from v10's last pose
        v_ = v10_pose(E, "S", t)
        yaw = v_["yaw"] + _wrap(yaw - v_["yaw"]) * w
        pz = mix_pose(v_["pz"], pz, w)
        face = mix_face(v_["face"], face, w)
    M.set_steve(E, p, yaw, pz, face, t)


def noob(E, t):
    from ep09_new import NF
    _burst_reset(E)
    face = dict(NF["happy"])
    pz = {"arm_sl": {"out": 8}, "arm_sr": {"out": 8}}
    if t < b("steve_plan"):
        p = gp(E, NOOB0)
        s_ = gp(E, STEVE0) - p
        ys = math.degrees(math.atan2(s_.x, -s_.y))
        yaw = ys
        w = ss(b("steve_rule") + 0.4, b("steve_rule", 1) + 0.4, t)
        if w > 0:
            p = gp(E, NOOB0.lerp(NOOB_WATCH, w))
            dd = NOOB_WATCH - NOOB0
            yaw = lerp(math.degrees(math.atan2(dd.x, -dd.y)), -25.0, ss(b("steve_rule", 1), b("steve_rule", 1) + 0.5, t))
        face = dict(NF["worried"]) if t < b("steve_rule") else dict(NF["neutral"])
    elif t < b("noob_this"):
        w0, w1 = b("build") + 0.6, b("build") + 2.6
        u = ss(w0, w1, t)
        p = gp(E, NOOB_WATCH.lerp(NOOB_BTN, u))
        d = gp(E, PORTAL) - p
        yaw = math.degrees(math.atan2(d.x, -d.y))
        if t >= w0:
            dd = NOOB_BTN - NOOB_WATCH
            yaw = lerp(math.degrees(math.atan2(dd.x, -dd.y)), -90.0, ss(w1 - 0.4, w1, t))
            if t < w1:
                ph = (t - w0) * 1.25 * 2 * math.pi
                sw = math.sin(ph)
                pz.update({"arm_sl": {"fwd": -24 * sw}, "arm_sr": {"fwd": 24 * sw}, "leg_sl": {"fwd": 26 * sw},
                           "leg_sr": {"fwd": -26 * sw}})
                p += Vector((0, 0, 0.03 * abs(sw)))
        pz["head_nod"] = -10
        face = dict(NF["awe"]) if t < w0 else dict(NF["happy"])
        look_btn = ss(7.9, 8.2, t) * (1 - ss(w0 - 0.2, w0, t))
        if look_btn > 0:
            bd = gp(E, PILLAR + Vector((0.5, 0.5, 0))) - p
            pz["head_turn"] = max(-60.0, min(60.0, _wrap(math.degrees(math.atan2(bd.x, -bd.y)) - yaw))) * look_btn
            pz["head_nod"] = -10 + 12 * look_btn
            face = dict(NF["happy"])
            face.update({"both_h": 1.5 + 0.3 * look_btn, "both_bm": 0.35})
    elif t < b("portal_open"):
        p = gp(E, NOOB_BTN)
        yaw = -90.0 + 25 * (1 - ss(b("steve_dont"), b("steve_dont") + 0.2, t))
        hover = ss(b("noob_this"), b("noob_this") + 0.3, t)
        up = ss(b("press") - 0.3, b("press") - 0.08, t)
        down = ss(b("press") - 0.06, b("press") + 0.02, t)
        bounce = math.exp(-((t - b("press") - 0.12) / 0.06) ** 2)
        pz["arm_sr"] = {"fwd": 75 * hover + 28 * up * (1 - down) - 14 * down + 6 * bounce, "out": -4}
        pz["chest_lean"] = 8 * down * (1 - ss(b("press") + 0.2, b("press") + 0.45, t))
        pz["head_turn"] = 28 * (1 - ss(b("steve_dont"), b("steve_dont") + 0.25, t))
        face = dict(NF["happy"])
        face.update({"both_h": 1.6})
    elif t < b("hit"):
        # the portal opens: he cheers; each zombie that steps out gets a delighted point and a hop; then the cube
        # he never sees (slow motion: his head comes round too late, his eyes going wide)
        p = gp(E, NOOB_BTN)
        d = gp(E, PORTAL) - p
        yp = _yaw(d)
        cy = _yaw(Vector((1.6, -8.6, 0)) - p)
        yaw = lerp(-90.0, yp + _wrap(cy - yp) * 0.45, ss(b("portal_open"), b("portal_open") + 0.4, t))
        k = ss(b("portal_open") + 0.25, b("portal_open") + 0.5, t)
        bounce = abs(math.sin((t - b("portal_open")) * 7.0)) * (1 - ss(b("portal_open") + 1.2, b("portal_open") + 1.6, t))
        pz = {"arm_sl": {"out": 40 + 120 * k, "fwd": 10}, "arm_sr": {"out": 40 + 120 * k, "fwd": 10}, "chest_lean": -6 * k}
        p = p + Vector((0, 0, 0.1 * bounce * k))
        face = dict(NF["happy"])
        if t >= b("pour_hand"):
            zs = [zombie_state(E, i, t) for i in range(3)]
            near = [z_ for z_ in zs if z_ is not None]
            hop = sum(math.exp(-((t - (z_out(i) + 0.9)) / 0.12) ** 2) for i in range(3))
            slow = ss(b("hit_slow"), b("hit_slow", 1), t)
            spd = 1.0 - 0.8 * ss(b("hit_slow"), b("hit_slow") + 0.1, t)            # slow motion
            tt = t if t < b("hit_slow") else b("hit_slow") + (t - b("hit_slow")) * 0.2
            pz = {"arm_sl": {"out": 60 + 25 * math.sin(tt * 5.0), "fwd": 25}, "arm_sr": {"out": 40, "fwd": 70 + 20 * hop},
                  "head_nod": -4, "chest_lean": -4 * hop}
            if near:
                zp = near[-1]["p"]
                if 21.54 <= t < 26.20:
                    zp = _z2_film_pos(E, t)
                zd = zp - p
                pz["head_turn"] = _clamp(_wrap(_yaw(zd) - yaw), -60, 60)
            if t >= b("hit_slow"):
                cube = E.hit_cube.matrix_world.translation
                pz["head_turn"] = lerp(pz.get("head_turn", 0), _head_to(yaw, p, cube, 75), ss(b("hit_slow") + 0.4, b("hit_slow", 1), t) * 0.8)
            p = p + Vector((0, 0, 0.12 * hop))
            face = dict(NF["happy"])
            face.update({"both_h": 1.8, "m_o": 0.5, "both_bm": 0.3})
            if t >= b("hit_slow") + 0.5:
                sh = ss(b("hit_slow") + 0.5, b("hit_slow", 1), t)
                face = dict(NF["shock"]) if sh > 0.5 else dict(NF["awe"])
            _ = spd, slow
    elif t < b("respawn"):
        p = gp(E, NOOB_BTN)
        yaw = _yaw(gp(E, PORTAL) - p)
        face = dict(NF["shock"])
        pz = {"arm_sl": {"out": 70, "fwd": 20}, "arm_sr": {"out": 70, "fwd": 20}}
        M.set_noob(E, _gait_noob(E, t, p, pz), yaw, life(E, "noob", alive(pz, t, 7), face, t, 7), face, t)
        _burst_apply(E, 0.6 * (t - cube_hit_at()))
        return
    elif t < b("quiet") + 0.3:
        # the respawn on the pad: pops up, cheers; watches the chaos from there; ducks in the suck
        p = E.pad_at.copy()
        dt = t - b("respawn")
        pop = ss(0.0, 0.15, dt)
        s = 0.4 + 0.6 * pop + 0.12 * math.sin(math.pi * min(1.0, dt / 0.25))
        d = gp(E, PORTAL) - p
        yaw = lerp(-15.0, _yaw(d), ss(b("noob_fine", 1), b("noob_fine", 1) + 0.6, t))
        k = ss(b("noob_fine"), b("noob_fine") + 0.3, t) * (1 - ss(b("noob_fine", 1) + 0.2, b("noob_fine", 1) + 0.7, t))
        pz = {"arm_sl": {"out": 12 + 15 * k, "fwd": 14 + 140 * k}, "arm_sr": {"out": 16 + 15 * k, "fwd": -4 + 145 * k}, "chest_lean": -5 * k,
              "chest_side": 4, "head_turn": 18 * math.sin((dt - 0.3) * 14) * ss(0.3, 0.4, dt) * (1 - ss(0.7, 1.1, dt))}
        face = dict(NF["happy"])
        face.update({"both_ps": 1.1, "keep_smile": True, "both_h": 1.85})
        if t >= b("noob_fine", 1) + 0.5:
            cy = _yaw(Vector((1.6, -8.6, 0)) - p)
            yaw = lerp(yaw, yaw + _wrap(cy - yaw) * 0.5, ss(b("noob_fine", 1), b("noob_fine", 1) + 0.6, t))
            zs = [zombie_state(E, i, t) for i in range(len(ZOMBIES))]
            near = [z_ for z_ in zs if z_ is not None and "p" in z_]
            hd = 0.0
            if near:
                zn = min(near, key=lambda z_: (z_["p"] - p).length)
                hd = _clamp(_wrap(_yaw(zn["p"] - p) - yaw), -65, 65)
            cheer = max(0.0, math.sin((t - b("chaos")) * 2.6)) * ss(b("chaos"), b("chaos") + 0.3, t) * (1 - ss(b("notice"), b("notice") + 0.3, t))
            flinch = math.exp(-((t - (b("chaos") + 1.45)) / 0.15) ** 2)
            duck = ss(b("suck") + 0.1, b("suck") + 0.5, t) * (1 - ss(b("suck", 1) - 0.4, b("suck", 1) + 0.3, t))
            pull = ss(b("suck"), b("suck") + 0.2, t) * (1 - duck)
            sway = math.sin(t * 1.7)
            cheer2 = max(0.0, math.sin((t - b("chaos")) * 2.6 - 0.9)) * ss(b("chaos"), b("chaos") + 0.3, t) * (1 - ss(b("notice"), b("notice") + 0.3, t))
            pz = {"arm_sl": {"out": 12 + 4 * sway + 18 * cheer + 40 * pull * math.sin(t * 13), "fwd": 14 + 140 * cheer + 150 * duck},
                  "arm_sr": {"out": 16 - 4 * sway + 10 * cheer2 + 40 * pull * math.sin(t * 11 + 1), "fwd": -4 + 120 * cheer2 + 40 * flinch + 150 * duck},
                  "chest_side": 3 * sway,
                  "chest_lean": -6 * cheer + 10 * flinch + 25 * duck - 10 * pull, "head_turn": hd * (1 - duck),
                  "head_nod": 20 * duck}
            face = dict(NF["happy"]) if cheer > 0.3 else dict(NF["awe"])
            if flinch > 0.3:
                face = dict(NF["shock"])
            if duck > 0.2:
                face = dict(NF["scared"])
            if t >= b("suck", 1):
                face = dict(NF["neutral"])
        M.set_noob(E, _gait_noob(E, t, p, pz), yaw, life(E, "noob", alive(pz, t, 7), face, t, 7), face, t)
        sc = E.noob_scale0 * s
        uq = (dt - 0.12) / 0.33
        sq = 1 + 0.12 * math.cos(math.pi * 2.0 * uq) * (1 - uq) if 0 <= uq <= 1 else 1.0   # 1.12, 0.92, 1.0
        E.N.root.scale = (sc / math.sqrt(sq), sc / math.sqrt(sq), sc * sq)
        return
    elif t < b("sky_roar"):
        # he trots over to Steve, a little dazed
        u = ss(b("quiet") + 0.3, b("steve_never", 1) + 0.2, t)
        p = E.pad_at.lerp(gp(E, NOOB_NEAR), u)
        p.z = E.ground(p.x, p.y)
        d = gp(E, NOOB_NEAR) - E.pad_at
        s_ = gp(E, STEVE_TIRED) - p
        yaw = lerp(_yaw(d), _yaw(s_), ss(b("steve_never", 1) - 0.2, b("steve_never", 1) + 0.4, t))
        if 0 < u < 1:
            ph = (t - b("quiet") - 0.3) * 1.5 * 2 * math.pi
            sw = math.sin(ph)
            pz.update({"arm_sl": {"fwd": -22 * sw}, "arm_sr": {"fwd": 22 * sw}, "leg_sl": {"fwd": 24 * sw},
                       "leg_sr": {"fwd": -24 * sw}})
            p += Vector((0, 0, 0.03 * abs(sw)))
        face = dict(NF["neutral"])
    elif t < b("run") + 0.02:
        # the dragon: he looks up at the shadow; awe; delight; "Whoa! Is that a dragon? Does your world have dragons
        # too?" (pointing up at it, then turning to Steve); the roar: scared
        bk = ss(b("sky_roar") + 1.1, b("catch") + 0.8, t)
        p = gp(E, NOOB_NEAR.lerp(NOOB_D, bk))
        if 0.02 < bk < 0.98:
            sw_ = math.sin((t - b("dive")) * 1.9 * 2 * math.pi)
            pz.update({"leg_sl": {"fwd": 22 * sw_}, "leg_sr": {"fwd": -22 * sw_}})
        dh = _sky_look(E, p, t)
        st_ = Vector(E.S.holder.location) + Vector((0, 0, 1.6))
        yaw = _yaw(dh - p) * 1.0
        yaw = _yaw(Vector((-0.6, 1.0, 0))) + _wrap(_yaw(dh - p) - _yaw(Vector((-0.6, 1.0, 0)))) * (0.6 + 0.35 * ss(b("circle"), b("circle") + 1.2, t))
        y_back = _yaw(NOOB_NEAR - NOOB_D)
        wb = ss(b("sky_roar") + 0.9, b("sky_roar") + 1.4, t) * (1 - ss(b("catch") + 0.5, b("catch") + 1.3, t))
        yaw = yaw + _wrap(y_back - yaw) * 0.85 * wb
        pz["head_turn"] = _head_to(yaw, p, dh, 70)
        pz["head_nod"] = _nod_to(p, dh, 1.2) * 0.8
        face = dict(NF["confused"]) if t < b("dive") + 0.4 else dict(NF["awe"])
        if b("catch") + 0.3 <= t < b("dragon_turn"):
            face = dict(NF["happy"])
            face.update({"both_h": 1.95, "keep_smile": True})
        point = ss(b("noob_dragon") + 0.3, b("noob_dragon") + 0.6, t) * (1 - ss(b("noob_dragon") + 2.8, b("noob_dragon") + 3.2, t))
        if point > 0:
            pz["arm_sr"] = {"out": 12, "fwd": 10 + 125 * point}
            pz["chest_lean"] = -5 * point
            pz["root_pitch"] = 0
        hop = math.exp(-((t - (b("noob_dragon") + 0.6)) / 0.1) ** 2)
        p = p + Vector((0, 0, 0.12 * hop))
        to_s = ss(b("noob_dragon", 1) - 0.5, b("noob_dragon", 1), t) * (1 - ss(b("dragon_turn") - 0.1, b("dragon_turn") + 0.15, t))
        if to_s > 0:
            g_ = to_s * (1 - ss(b("noob_dragon", 1) - 0.3, b("noob_dragon", 1) + 0.2, t))
            pz["arm_sl"] = {"out": 25 + 15 * g_, "fwd": 20 + 55 * g_ + 15 * g_ * math.sin((t - b("noob_dragon")) * 5.0)}
            pz["arm_sr"] = {"out": 8, "fwd": 10}
            yaw = yaw + _wrap(_yaw(st_ - p) - yaw) * 0.12 * to_s       # his body stays to the dragon; his head turns
            pz["head_turn"] = lerp(pz["head_turn"], _head_to(yaw, p, st_, 25), to_s)
            pz["head_nod"] = lerp(pz["head_nod"], 0.0, to_s)
            pz["arm_sl"] = {"out": 10 + 20 * to_s, "fwd": 20 * to_s}
        if t >= b("dragon_turn"):
            face = dict(NF["scared"])
            pz["chest_lean"] = 12 * ss(b("dragon_turn") + 0.05, b("dragon_turn") + 0.25, t)
            pz["arm_sl"] = {"out": 14, "fwd": 55}
            pz["arm_sr"] = {"out": 16, "fwd": 18}
        if t >= b("steve_go") + 0.3:
            k = ss(b("steve_go") + 0.3, b("steve_go") + 0.7, t)
            pz["head_turn"] = lerp(pz["head_turn"], _head_to(yaw, p, st_, 70), k)
            face = dict(NF["scared"])
    else:
        p, yaw, hidden, rt = _run_jump(E, t, "noob", pz)
        if hidden:
            E.N.root.location = (0, 0, -300)
            return
        if rt is not None:
            ph = (t - b("run")) * 2.9 * 2 * math.pi
            sw = math.sin(ph)
            pz.update({"arm_sl": {"fwd": -50 * sw, "out": 15}, "arm_sr": {"fwd": 50 * sw, "out": 15}, "leg_sl": {"fwd": 40 * sw},
                       "leg_sr": {"fwd": -40 * sw}, "chest_lean": 12})
            p = p + Vector((0, 0, 0.06 * abs(sw)))
        else:
            pz.update({"arm_sl": {"fwd": 170, "out": 10}, "arm_sr": {"fwd": 170, "out": 10}, "chest_lean": 30,
                       "leg_sl": {"fwd": -30}, "leg_sr": {"fwd": -20}})
        face = dict(NF["scared"])
    p = _gait_noob(E, t, p, pz)
    pz = life(E, "noob", alive(pz, t, 7), face, t, 7)
    w = ss(b("look_up") + 0.15, b("look_up") + 0.75, t)
    if w < 1:                                                     # from v10's last pose
        v_ = v10_pose(E, "N", t)
        yaw = v_["yaw"] + _wrap(yaw - v_["yaw"]) * w
        pz = mix_pose(v_["pz"], pz, w)
        face = mix_face(v_["face"], face, w)
    M.set_noob(E, p, yaw, pz, face, t)


def _burst_reset(E):
    if not hasattr(E, "noob_scale0"):
        E.noob_scale0 = E.N.root.scale[0]
    E.N.root.scale = (E.noob_scale0,) * 3
    for k, o in E.burst_parts.items():
        loc, mode, q = E.burst_home[k]
        o.location = loc
        o.rotation_quaternion = Quaternion(q)
    E.dark_cube.location = (0, 0, -300)
    E.N.root.hide_render = False
    for ob in E.N.root.children_recursive:
        ob.hide_render = False


def _burst_apply(E, dt):
    """His parts fly (world velocities, so they go where they are aimed: away from the oak), spinning; a puff of
    nothing: they are gone before they land (the respawn)."""
    if dt < 0:
        return
    bpy.context.view_layer.update()
    for name, o in E.burst_parts.items():
        loc, mode, q = E.burst_home[name]
        par = o.parent.matrix_world if o.parent else Matrix()
        inv = par.inverted().to_3x3()
        w = E.burst_v[name]
        dw = Vector((w.x * dt, w.y * dt, w.z * dt - 0.5 * 9.81 * dt * dt))
        o.location = loc + inv @ dw
        o.rotation_quaternion = Quaternion(q) @ Quaternion(Vector((1, 0.4, 0.2)).normalized(), 9.0 * dt * (1 if name < "n" else -1))
    hide = dt > 0.55
    for ob in E.N.root.children_recursive:
        ob.hide_render = hide
    c = Vector(E.N.root.location) + Vector((0, 0, 1.2))
    if dt < 0.75:
        toward = Vector((0.76, -0.64, 0)) * 0.35 * ss(0.0, 0.2, dt)
        E.dark_cube.location = c + toward + Vector((0, 0, 0.1 * dt - 0.4 * dt * dt))
        E.dark_cube.rotation_euler = (dt * 2, dt * 3.5, dt * 1.5)
        s = min(1.0, dt / 0.06) * (1 - ss(0.55, 0.75, dt))
        E.dark_cube.scale = (s, s, s)


def cube_u(t):
    """How far along its flight the killing cube is (0 at the portal's mouth, 1 at the Noob's head): real speed
    out of the portal, then the slow motion, then the hit."""
    a = b("hit_see") + 0.12
    if t < a:
        return None
    if t < b("hit_slow"):
        return 0.62 * (t - a) / (b("hit_slow") - a)
    if t < b("hit"):
        return 0.62 + 0.34 * (t - b("hit_slow")) / (b("hit") - b("hit_slow"))
    return min(1.0, 0.96 + (t - b("hit")) / 0.04 * 0.04)


def _cube_drop(t):
    """Fix window only: the cube eases down onto the film's own 26.58 s picture (pure function of t)."""
    if 25.22 <= t < 26.58:
        return 0.2 * ss(25.5, 26.58, t)
    return 0.0


def hit_cube(E, t):
    ob = E.hit_cube
    u = cube_u(t)
    t1 = cube_hit_at()
    if u is None or t >= t1 + 0.9:
        ob.location = (0, 0, -300)
        return
    mouth = portal_mouth(E)
    tgt = gp(E, NOOB_BTN) + Vector((0, 0, 1.3))
    tgt = tgt + (mouth - tgt).normalized() * 0.45            # it stops on his face, it doesn't go into it
    if t < t1:
        ob.location = mouth.lerp(tgt, u) + Vector((0, 0, 1.2 * math.sin(math.pi * u) - _cube_drop(t)))
        ob.rotation_euler = (u * 7, u * 4, 0)
    else:
        dt = 0.6 * (t - t1)
        land = tgt + Vector((1.0, -0.6, 0))
        land.z = E.ground(land.x, land.y) + 0.21
        p = tgt + Vector((-1.2 * dt, 0.9 * dt, 2.0 * dt - 4.9 * dt * dt))
        p.z = max(p.z, land.z)
        ob.location = p
        ob.rotation_euler = (7 + dt * 5, 4, 0)


def apply(E, t):
    from ep09_new import NF, SF  # noqa: F401
    name, t0, t1 = which(t)
    tc = t
    if smash_at() <= t < smash_at() + 0.084:
        t = smash_at()
    light(E, t)
    opening(E, t)
    portal(E, t)
    pad(E, t)
    junk(E, t)
    hit_cube(E, t)
    dragon(E, t)
    poof(E, t)
    ripple(E, t)
    zombies(E, t)
    steve(E, t)
    noob(E, t)
    camera(E, tc, name, t0, t1)


# ------------------------------------------------------------------ the camera
def camera(E, t, shot, t0, t1):
    from ep10_p2_omg import handheld
    bpy.context.view_layer.update()
    loc, look, lens, fstop, focus, shake = _cam(E, t, shot, t0, t1)
    if os.environ.get("EP2_CAM"):                    # a fixed look-around camera, for checking the action
        v = [float(x) for x in os.environ["EP2_CAM"].split(",")]
        loc, look, lens, fstop, focus, shake = Vector(v[0:3]), Vector(v[3:6]), v[6], 64.0, None, 0.0
    y1, p1, r1 = handheld(t + V10_END if shot == "eye" else t, shake)     # the eye: v10's own shake, carried on
    E.cam.location = loc
    E.cam.rotation_mode = "QUATERNION"
    E.cam.rotation_quaternion = M.P6.look_quat(look - loc) @ Quaternion((0, 1, 0), math.radians(y1)) \
        @ Quaternion((1, 0, 0), math.radians(p1)) @ Quaternion((0, 0, 1), math.radians(r1))
    E.cam.data.lens = lens
    E.cam.data.dof.use_dof = fstop < 30
    E.cam.data.dof.focus_distance = (look - loc).length if focus is None else focus
    E.cam.data.dof.aperture_fstop = fstop
    E.key.location = loc + Vector((0.6, 0.0, 1.6))
    E.key.rotation_euler = (look - E.key.location).to_track_quat("-Z", "Y").to_euler()
    if shot in ("hit_see", "hit_slow", "hit", "lock", "lunge", "fear", "cheer", "rise", "hand") or t >= b("suck", 1):
        # by the portal its violet would light their faces head-on: a violet rim, the faces in their own colours
        E.PP.light.data.energy *= 0.12 if t >= b("suck", 1) else 0.35
        E.key.data.energy *= 1.3
    if shot in ("shadow", "circle", "toss", "dive"):
        # the camera looks up at the sky: aim the key at the two of them, not at the sky
        tgt = chars_mid(E)
        E.key.location = loc + (tgt - loc) * 0.35 + Vector((0.4, 0, 1.2))
        E.key.rotation_euler = (tgt - E.key.location).to_track_quat("-Z", "Y").to_euler()
    if shot in ("windup", "swing", "dragons_too", "yes"):
        E.key.data.energy *= 1.6
    if not hasattr(E, "fill_cam"):
        fl = bpy.data.objects.new("fill_cam", bpy.data.lights.new("fill_cam", "AREA"))
        E.sc.collection.objects.link(fl)
        fl.data.size = 2.0
        fl.data.color = (1.0, 0.97, 0.94)
        fl.visible_camera = False
        fl.visible_glossy = False
        E.fill_cam = fl
    on = t >= b("suck", 1)
    E.fill_cam.data.energy = 90.0 if on else 0.0
    E.fill_cam.location = loc + (look - loc).normalized() * 0.5 + Vector((0, 0, 0.8))
    E.fill_cam.rotation_euler = (look - E.fill_cam.location).to_track_quat("-Z", "Y").to_euler()


def _wide(E, t, t0, t1, lens=20):
    c = Vector((-1.2, 0.6, E.ground(-1.2, 0.6) + 2.6))
    loc = Vector((1.6, -8.6, E.ground(1.6, -8.6) + 1.3))
    return loc, c, lens


def _g(E, x, y, h):
    return Vector((x, y, E.ground(x, y) + h))


def _fwd(ob):
    f = ob.matrix_world.to_3x3() @ Vector((0, -1, 0))
    f = Vector((f.x, f.y, 0))
    return f.normalized() if f.length > 1e-6 else Vector((0, -1, 0))


def _front_of(head, f, dist, side=0.0, up=0.0):
    sd = Vector((-f.y, f.x, 0))
    return head + f * dist + sd * side + Vector((0, 0, up))


def _zhead(E, k):
    Z = E.Z[k]
    return Z.boxes["head"].matrix_world.translation


def _cam(E, t, shot, t0, t1):
    """(location, look-at, lens mm, f-stop, focus or None, handheld)"""
    u = ss(t0, t1, t) if t1 < 1e8 else 0.0
    if shot == "eye":
        # chapter 1 v10's last frame, held: its camera (shot 8B's dolly at its end, 56 mm on the eye's core), its
        # shake; one jolt as the rift snaps shut
        mid = 0.5 * (E.land + E.stop) + Vector((-1.0, -0.5, 1.7))
        core = E.core0
        d = (core - mid).normalized()
        sd = d.cross(Vector((0, 0, 1))).normalized()
        loc = mid + d * 13.0 + sd * 1.8
        snap = snap_at()
        return loc, core.copy(), 56.0, 64.0, None, 0.015 + 0.45 * math.exp(-((t - snap - 0.03) / 0.08) ** 2)
    if shot == "lookup":
        # v10's shot 7 two-shot (45 mm, from the side the tear was on, the two at the same distance), at the
        # framing it ended on: their faces still turned up to it; the day comes back on them, they look down
        mid = 0.5 * (E.land + E.stop)
        d = T.flat(E.rift_at - mid).normalized()
        loc = mid + d * 6.08
        loc.z = E.ground(loc.x, loc.y) + 1.15
        look = mid.lerp(E.land, 0.18) + Vector((0, 0, 1.45))
        return loc, look, 45, 5.6, ((E.land + Vector((0, 0, 1.6))) - loc).length, 0.04
    if shot == "rule":
        # "New rule." - v10's "That's normal." close-up (shot 6B): Steve close, 55 mm, turned to the Noob
        hs = M.P6._head(E.S.face, E.S.holder)
        dd = T.ydir(E1._yawto(E.stop, E.land) - 22)
        loc = E.stop + dd * 2.9 + Vector((0, 0, 1.55))
        return loc, hs + Vector((0, 0, -0.3)), 55, 2.8, (hs - loc).length, 0.04
    if shot == "build":
        loc = gp(E, BUILD_CAM) + Vector((0, 0, 1.2)) + Vector((-0.3, 0.4, 0)) * u
        c = _g(E, -1.2, 2.2, 2.6)
        return loc, c, 20, 64.0, None, 0.04
    if shot == "this":
        hn = M.P6._head(E.N.face)
        c = hn.lerp(gp(E, PILLAR + Vector((0.5, 0.5, 0))) + Vector((0, 0, 1.0)), 0.45)
        loc = Vector((-0.2, -2.0, c.z - 0.35))
        return loc, c, 28, 3.2, None, 0.05
    if shot == "dont":
        hs = M.P6._head(E.S.face, E.S.holder)
        loc = gp(E, STEVE_DONT) + Vector((0.6, -2.8, 1.35))
        return loc, hs + Vector((0.3, -0.3, -0.45)), 30, 3.2, None, 0.08
    if shot == "press":
        top = gp(E, PILLAR + Vector((0.5, 0.5, 0))) + Vector((0, 0, 1.08))
        loc = top + Vector((-0.9, -1.7, 0.2))
        jolt = 0.1 + 0.9 * math.exp(-((t - b("press") - 0.03) / 0.05) ** 2)
        return loc, top + Vector((0.1, 0.0, 0.18)), 40, 5.0, None, jolt
    if shot == "open":
        loc, c, lens = _wide(E, t, t0, t1)
        loc = loc + Vector((0.0, 0.5, 0.0)) * u
        return loc, c, lens, 64.0, None, 0.06 + 0.6 * math.exp(-((t - b("portal_open") - 0.08) / 0.15) ** 2)
    if shot in ("chaos", "suck"):
        loc, c, lens = _wide(E, t, t0, t1)
        return loc, c, lens, 64.0, None, 0.25 if shot == "chaos" else 0.3
    # ---- the pour
    x0 = ZOMBIES[0][0]
    if shot == "hand":
        # low and close on the swirl where the first one comes through; a slow push in; its head rising into frame
        mem = _g(E, x0, PORTAL.y - 0.05, 0)
        loc = mem + Vector((0.9, -3.4 + 0.7 * u, 1.05))
        look = mem + Vector((0.05, 0, 1.75 + 0.25 * ss(t0 + 0.6, t0 + 1.4, t)))
        return loc, look, 32, 4.5, None, 0.05
    if shot == "rise":
        # medium, a little low, steady: it steps out of the swirl, the frame around it, towering over the grass
        z = zombie_state(E, 0, t)["p"]
        loc = _g(E, -2.2, -3.6, 1.1) + Vector((0.25 * u, 0.3 * u, 0))
        look = Vector((z.x, z.y, 0)).lerp(gp(E, PORTAL), 0.3) + Vector((0, 0, E.ground(z.x, z.y) + 1.9))
        return loc, look, 26, 64.0, None, 0.03
    if shot == "cheer":
        # the Noob in front, cheering at the right; two more coming out of the swirl behind him at the left
        # behind the zombies coming out: Steve facing them, frozen, and the Noob cheering beyond him
        loc = _g(E, -4.3, 0.2, 1.55)
        return loc, _g(E, 0.4, 0.5, 1.45), 24, 64.0, None, 0.05
    if shot == "lock":
        # medium, from Steve's side: the eager one's head comes round to him, its eyes flare; Steve in the edge
        h = _zhead(E, 1)
        s_ = M.P6._head(E.S.face, E.S.holder)
        d = Vector(((s_ - h).x, (s_ - h).y, 0)).normalized()
        side = Vector((-d.y, d.x, 0))
        if side.y > 0:
            side = -side
        loc = h.lerp(s_, 0.35) + side * 4.6 + Vector((0, 0, -0.3))
        return loc, h.lerp(s_, 0.3) + Vector((0, 0, -0.35)), 30, 8.0, None, 0.03
    if shot == "lunge":
        # side on and low: it lunges in from the left, arms up; Steve throwing himself back at the right
        a = gp(E, lunge_end())
        e = gp(E, STEVE_DONT.lerp(STEVE_BACKED, 0.7))
        mid = a.lerp(e, 0.5)
        d = (e - a)
        d = Vector((d.x, d.y, 0)).normalized()
        side = Vector((d.y, -d.x, 0))
        if side.y > 0:
            side = -side
        loc = mid + side * 6.8 + Vector((0, 0, 1.7)) - d * 0.25 * u
        return loc, mid + Vector((0, 0, 1.2)), 26, 64.0, None, 0.1 + 0.5 * math.exp(-((t - b("lunge") - 1.1) / 0.1) ** 2)
    if shot == "fear":
        # over the zombie's shoulder, loose: Steve backing off, terrified; its arm and shoulder in the near edge
        # anchored where it landed (not on its moving head: the camera never passes through it)
        h = gp(E, lunge_end()) + Vector((0, 0, 2.1))
        s_ = M.P6._head(E.S.face, E.S.holder)
        d = (gp(E, STEVE_BACKED) - gp(E, lunge_end()))
        d = Vector((d.x, d.y, 0)).normalized()
        side = Vector((-d.y, d.x, 0))
        loc = h - d * 2.4 + side * 2.2 + Vector((0, 0, -0.05))
        return loc, s_ + Vector((0, 0, -0.35)), 30, 4.0, (s_ - loc).length, 0.04
    # ---- the hit
    if shot == "hit_see":
        # side on: the swirl at the left spitting the cube; the Noob cheering at the right, turned away from it
        a, n = portal_mouth(E), gp(E, NOOB_BTN) + Vector((0, 0, 1.3))
        mid = a.lerp(n, 0.55)
        d = (n - a)
        d = Vector((d.x, d.y, 0)).normalized()
        side = Vector((d.y, -d.x, 0))
        loc = mid + side * 7.5 + Vector((0, 0, -1.6))
        loc.z = max(loc.z, E.ground(loc.x, loc.y) + 1.2)
        return loc, mid + Vector((0, 0, 0.6)), 24, 64.0, None, 0.06
    if shot == "hit_slow":
        # slow motion, close on the Noob: the cube coming in at the top left; his head comes round too late
        hn = M.P6._head(E.N.face)
        f = _fwd(E.N.root)
        loc = _front_of(hn, f, 2.3, -1.1, -0.15)
        cube = E.hit_cube.matrix_world.translation + Vector((0, 0, _cube_drop(t)))   # camera aims as the film does
        look = hn.lerp(cube, 0.3 * ss(t0, t1, t)) if cube.z > -100 else hn
        return loc, look, 30, 3.0, (hn - loc).length, 0.03
    if shot == "hit":
        # the impact, a step wider: his parts flying toward us and to the right, the oak clear behind them
        n = gp(E, NOOB_BTN)
        loc = n + Vector((0.7, -3.9, 1.2))
        return loc, n + Vector((0.7, 0, 1.15)), 24, 64.0, None, 0.08 + 0.6 * math.exp(-((t - cube_hit_at() - 0.05) / 0.1) ** 2)
    if shot == "respawn":
        pd = E.pad_at
        loc = pd + Vector((-1.0, -3.6, 0.6))
        return loc, pd + Vector((0.1, 0, 1.1)), 26, 4.0, None, 0.05
    # ---- cause and effect
    if shot == "cause":
        # wide: the button at the right blinks red; the portal at the left pulses and one more stumbles out
        # the button close in front, the portal straight behind it: it blinks, the portal pulses, one more comes
        btn = gp(E, PILLAR + Vector((0.5, 0.5, 0))) + Vector((0, 0, 1.1))
        prt = gp(E, PORTAL) + Vector((0, 0, 2.6))
        loc = _g(E, 3.3, -2.0, 1.35) + Vector((-0.3, 0.25, 0)) * u
        return loc, btn.lerp(prt, 0.35), 30, 64.0, None, 0.03
    if shot == "realize":
        # Steve's face, close: the next blink lights it red; his eyes go to the button, to the portal
        hs = M.P6._head(E.S.face, E.S.holder)
        loc = _front_of(hs, _fwd(E.S.holder), 1.5, 0.3, -0.05)
        return loc, hs + Vector((0.0, 0, -0.06)), 40, 2.8, None, 0.04
    if shot == "planb":
        hs = M.P6._head(E.S.face, E.S.holder)
        loc = gp(E, STEVE_DODGE) + Vector((2.0, -1.0, 1.45))
        return loc, hs + Vector((-0.3, 0.4, -0.25)), 30, 3.2, None, 0.12
    if shot == "dash":
        s_ = Vector(E.S.holder.location)
        loc = _g(E, 0.8, -4.6, 1.3)                          # the front-yard side, as the wind-up and the smash
        return loc, s_ + Vector((0.0, 0, 1.2)), 24, 64.0, None, 0.15
    # ---- the smash
    top = gp(E, PILLAR + Vector((0.5, 0.5, 0))) + Vector((0, 0, 1.05))
    if shot == "windup":
        loc = _g(E, 0.2, -3.6, 1.0)
        return loc, _g(E, 0.15, -0.55, 1.75), 24, 64.0, None, 0.06
    if shot == "swing":
        # slow motion, low by the button: the pickaxe coming down at us, his face behind it, set
        # the front-yard side, wide enough for the whole swing: the wind-up over his shoulder, the strike on the button
        loc = top + Vector((1.1, -2.9, 0.25))
        hs = M.P6._head(E.S.face, E.S.holder)
        return loc, top.lerp(hs, 0.45) + Vector((0, 0, 0.2)), 24, 64.0, None, 0.03 + 0.9 * math.exp(-((t - smash_at() - 0.04) / 0.1) ** 2)
    if shot == "shatter":
        # the button, close: the hit, the shards, the portal behind turning inside out
        loc = top + Vector((0.45, -1.15, 0.22))
        return loc, top + Vector((-0.1, 0.1, 0.12)), 40, 4.0, None, 0.08 + 1.1 * math.exp(-((t - smash_at() - 0.04) / 0.12) ** 2)
    if shot == "cling":
        # from below and in front, medium: the last one hanging from the top of the portal by its hands, its body
        # dragged back into the swirl, kicking, eyes on us
        g = cling_grip(E)
        loc = Vector((g.x + 1.8, g.y - 5.6, E.ground(g.x + 1.8, g.y - 5.6) + 3.2))
        return loc, g + Vector((-0.1, 0.3, -1.4)), 30, 64.0, None, 0.05
    if shot == "quiet":
        c = _g(E, -2.0, 1.8, 2.2)
        loc = _g(E, -0.8, -6.6, 1.0)
        return loc, c, 24, 64.0, None, 0.03
    if shot == "never":
        hs = M.P6._head(E.S.face, E.S.holder)
        loc = gp(E, STEVE_TIRED) + Vector((0.6, -2.8, 1.45))
        return loc, hs + Vector((-0.6, 0, -0.35)), 30, 3.2, None, 0.04
    # ---- the dragon
    s_l, n_l = Vector(E.S.holder.location), Vector(E.N.root.location)
    mid = (s_l + n_l) / 2 if s_l.z > -100 and n_l.z > -100 else (gp(E, STEVE_D) + gp(E, NOOB_D)) / 2
    mid.z = E.ground(mid.x, mid.y)
    dp = Vector(E.D.root.location)
    if shot == "shadow":
        # low in front of them: the two of them, the sky above; something huge crosses it, its shadow over them
        # from by the portal, low, back at them: their faces; it comes over from behind us, its shadow on them
        s0, n0 = gp(E, STEVE_TIRED), gp(E, NOOB_NEAR)
        ln = Vector(((n0 - s0).x, (n0 - s0).y, 0)).normalized()
        sd = Vector((-ln.y, ln.x, 0))
        if sd.x > 0:
            sd = -sd
        loc = mid + sd * 4.2 + Vector((0, 0, 0.45))
        return loc, mid - sd * 2.0 + Vector((0, 0, 3.2)), 16, 64.0, None, 0.05 + 0.25 * math.exp(-((t - b("sky_roar") - 0.55) / 0.2) ** 2)
    if shot == "dive":
        # low, in front of them: they back toward us, looking up; over the trees it comes down out of the sky
        loc = _g(E, -1.0, -10.8, 1.2)
        look = _g(E, -4.5, 3.0, 6.5)
        return loc, look, 20, 64.0, None, 0.03
    if shot == "catch":
        # wide and low from the left of the portal: it comes in low along the frame; the jaws close on the hanging
        # one; it hauls itself up onto the top of the portal and settles there, huge
        loc = _g(E, -7.4, -11.6, 2.3)
        look = _g(E, -4.6, 3.5, 0) + Vector((0, 0, 6.5 + 3.0 * ss(t0 + 0.5, t0 + 1.5, t)))
        return loc, look, 20, 64.0, None, 0.03 + 0.12 * math.exp(-((t - b("catch")) / 0.08) ** 2)
    if shot == "circle":
        # from the grass in front of the portal, looking up: it sits on the top bar, shakes the zombie, and bites
        loc = _g(E, -3.6, -11.5, 2.6)
        look = Vector((-8.6, PORTAL.y, 11.2))
        return loc, look, 28, 64.0, None, 0.03 + 0.12 * math.exp(-((t - poof_at()) / 0.1) ** 2)
    if shot == "whoa":
        # the Noob, close, from in front of him: delighted, looking up at it
        # anchored to where the dragon is as the shot starts (not to his turning body: no jump when he points)
        hn = M.P6._head(E.N.face)
        h0 = gp(E, NOOB_D) + Vector((0, 0, hn.z - E.ground(NOOB_D.x, NOOB_D.y)))
        dd = _dragon_pos(E, t0) - h0
        f = Vector((dd.x, dd.y, 0)).normalized()
        sdn = Vector((-f.y, f.x, 0))
        if sdn.dot(gp(E, STEVE_D) - h0) > 0:
            sdn = -sdn
        loc = h0 + f * 2.4 + sdn * 0.7 + Vector((0, 0, -0.35))
        return loc, hn + Vector((0, 0, -0.1)), 30, 4.0, None, 0.03
    if shot == "toss":
        # behind them, wide: the two of them small in the grass, the dragon on top of the portal looking down
        loc = mid + Vector((0.6, -4.6, 1.6)) + Vector((-0.3, 0.5, 0)) * u
        return loc, Vector((-6.0, PORTAL.y, 9.0)), 22, 64.0, None, 0.02
    if shot == "dragons_too":
        # the two of them, from in front: the Noob turning to Steve; Steve deadpan
        s0, n0 = gp(E, STEVE_D), gp(E, NOOB_D)
        ln = Vector(((n0 - s0).x, (n0 - s0).y, 0)).normalized()
        dd = _dragon_pos(E, t0) - mid
        f = Vector((dd.x, dd.y, 0)).normalized()
        loc = mid + f * (3.9 - 0.6 * u) + Vector((0, 0, 1.2))
        return loc, mid + Vector((0, 0, 1.25)), 28, 4.0, None, 0.03
    if shot == "yes":
        hs = M.P6._head(E.S.face, E.S.holder)
        s0, n0 = gp(E, STEVE_D), gp(E, NOOB_D)
        to_n = Vector(((n0 - s0).x, (n0 - s0).y, 0)).normalized()
        dd = _dragon_pos(E, t0) - s0
        f = Vector((dd.x, dd.y, 0)).normalized()
        sd = Vector((-f.y, f.x, 0))
        if sd.dot(to_n) > 0:
            sd = -sd
        h0 = s0 + Vector((0, 0, hs.z - s0.z))
        loc = h0 + (f * 0.6 + sd * 0.8).normalized() * 2.6 + Vector((0, 0, -0.1))
        return loc, hs + Vector((0, 0, -0.2)), 32, 4.0, None, 0.03
    if shot == "roar":
        # from just in front of them, low, looking up: it rears on the portal, wings open, and roars down at us
        dh = dragon_head(E)
        d = dh - (mid + Vector((0, 0, 1.4)))
        dh0 = Vector((d.x, d.y, 0)).normalized()
        loc = mid + dh0 * 1.6 + Vector((0, 0, 1.0))
        look = Vector((-6.5, PORTAL.y, 11.0)).lerp(dh, 0.5)
        return loc, look, 20, 64.0, None, 0.04 + 0.45 * ss(b("dragon_turn") + 0.05, b("dragon_turn") + 0.25, t) * (1 - ss(b("dragon_turn", 1) - 0.2, b("dragon_turn", 1), t))
    if shot == "go":
        # side on, from the open side (away from the Noob): Steve's pickaxe arm points straight at the portal
        s0 = Vector(E.S.holder.location)
        s0.z = E.ground(s0.x, s0.y)
        to_p = gp(E, PORTAL) - s0
        to_p = Vector((to_p.x, to_p.y, 0)).normalized()
        sd = Vector((-to_p.y, to_p.x, 0))
        if sd.dot(Vector(E.N.root.location) - s0) > 0:
            sd = -sd
        loc = s0 + sd * 5.6 + to_p * 1.0 + Vector((0, 0, 2.1))
        return loc, s0 + to_p * 2.4 + Vector((0, 0, 1.8)), 17, 64.0, None, 0.08
    if shot == "run":
        # tracking beside them as they sprint for the portal; the dragon coming round behind them in the sky
        s_ = Vector(E.S.holder.location)
        n_ = Vector(E.N.root.location)
        c = (s_ + n_) / 2 if n_.z > -100 and s_.z > -100 else s_
        a, tk, _ = run_path(E, "steve")
        d = Vector(((tk - a).x, (tk - a).y, 0)).normalized()
        side = Vector((d.y, -d.x, 0))
        if side.x > 0:
            side = -side
        loc = c + side * 4.4 - d * 0.6 + Vector((0, 0, 1.3))
        loc.z = max(loc.z, E.ground(loc.x, loc.y) + 1.0)
        return loc, c + Vector((0, 0, 1.1)) + d * 0.6, 26, 64.0, None, 0.06
    if shot == "jump":
        # behind them, three-quarter: they dive into the swirl; the dragon comes down behind them
        _, tk1, _ = run_path(E, "steve")
        _, tk2, _ = run_path(E, "noob")
        tk = (tk1 + tk2) / 2
        away = Vector(((tk - gp(E, PORTAL)).x, (tk - gp(E, PORTAL)).y, 0)).normalized()
        sd = Vector((-away.y, away.x, 0))
        loc = tk + away * 3.6 + sd * 1.6 + Vector((0, 0, 1.6))
        return loc, gp(E, PORTAL) + Vector((0, 0, 2.2)), 24, 64.0, None, 0.12
    if shot == "dive_after":
        # from the frame's side, low: the dragon coming at the portal, at us
        loc = _g(E, -7.0, -0.6, 0.55)                        # low, close: it towers as it comes at the portal
        return loc, dp if dp.z > -100 else _g(E, 0, -2, 4), 18, 64.0, None, 0.12 + 0.3 * u
    if shot == "swirl":
        # close on the swirl: its snout plunges in; the flash
        # same side as the jump shot (clear of the oak), closer and tighter
        _, tk1, _ = run_path(E, "steve")
        _, tk2, _ = run_path(E, "noob")
        tk = (tk1 + tk2) / 2
        away = Vector(((tk - gp(E, PORTAL)).x, (tk - gp(E, PORTAL)).y, 0)).normalized()
        sd = Vector((-away.y, away.x, 0))
        loc = tk + away * 4.2 + sd * 1.6 + Vector((0, 0, 1.4))
        return loc, gp(E, PORTAL) + Vector((0, 0, 2.6)), 20, 64.0, None, 0.15 + 0.4 * u
    return Vector((0, -8, 3)), Vector((0, 0, 1)), 30, 64.0, None, 0.0


# ------------------------------------------------------------------ main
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
    a = ap.parse_args()
    tl = json.load(open(a.timeline))
    B.update({k: tuple(v) for k, v in tl["beats"].items()})
    n_frames = int(round(tl["length"] * FPS)) + 1
    if a.times:
        frames = [int(round(float(x) * FPS)) + 1 for x in a.times.split(",")]
    else:
        frames = list(range(1, n_frames + 1))
        k, n = (int(x) for x in a.shard.split("/"))
        per = (len(frames) + n - 1) // n
        frames = frames[k * per:(k + 1) * per]
    out = os.path.abspath(a.out_dir)
    os.makedirs(out, exist_ok=True)
    E = build(tl, a.tex_dir, a.assets, a.res, a.samples)
    E.force = bool(a.times)
    E.mouth = {}
    voice = a.voice if os.path.exists(a.voice) else os.path.join(os.path.dirname(a.voice), "audio.wav")
    if os.path.exists(voice):
        from ep09_new import _lipsync
        E.mouth = _lipsync(tl, voice)
    E.cuts = sorted(t0 for _, t0 in shot_bounds()) + [cube_hit_at(), smash_at()]
    M._render(E, frames, out, apply, M.finish_forest)


if __name__ == "__main__":
    main()
