"""The movie's FINALE 5/5 (16:9): parts 13-14 (Patch's rescue, "...So. I'm back?", the duck, "We did it, guys.", the
question, Null in the void) re-staged on the creator's 8-shot blueprint of 2026-12-02
(story/movie/finale5_blueprint_2026-12-02.md), on the chapter sound (movie/finale5, tools/movie_finale5_join.py).
Shot list: story/movie/finale5_shots.md.

One scene: 4/5's (movie_finale4.build: the island, 3/5's characters and heads, the restored world), now in the
morning sun, with the restored world lying under the island (turned 180 deg, lowered: WORLD5) so its cherry grove is
under the chasm where the Noob fell and its open clearing is out in front of the island's rim:
  - Steve hanging from the stub's planks (the seam with 4/5), Patch beside the ledge;
  - the Noob falling, unconscious, glowing faintly; Patch's arms transforming out of him (part 13's rig), the right
    claw on the back of the Noob's collar, Steve holding the left wrist; both swinging like pendulums; the landing;
  - the meadow: the reunion, the duck (0.40 m), the hill at golden hour;
  - the crane down through the grass into the void; Null's head (the checker in object space, his face drawing
    redrawn every frame: the frown's pixels opening on each syllable, the flip into the smile), the void's cubes kept
    off his face;
  - black, then the end credits (drawn, not rendered).
Times before 0 are 4/5's last shot (the seam: src/lookdev/movie_finale5_seam.py).

    python src/lookdev/movie_finale5.py TIMELINE VOICE TEX ASSETS OUT [--shard k/n] [--res 1080] [--samples 32]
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
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
from ep10_entrance import FPS, lerp, ss                          # noqa: E402

# the chapter's clock (the creator's blueprint); align() reads the timeline's beats
T = {"seam": -4.9, "seam_b": -2.8, "s1": 0.0, "patch_allow": 0.6, "patch_allow_end": 2.47, "s2": 3.0, "s2b": 4.3,
     "s2_catch": 6.5, "s3": 9.0, "s3b": 10.6, "s3_land": 13.8, "s4": 15.0, "noob_back": 16.2, "noob_back_end": 18.68,
     "steve_jumped": 19.6, "steve_jumped_end": 21.65, "noob_bridge": 22.4, "noob_bridge_end": 24.42, "s5": 25.0,
     "s5_hug": 27.0, "noob_duck": 28.0, "noob_duck_end": 29.44, "patch_did": 30.6, "patch_did_end": 31.93,
     "s6": 33.0, "steve_null": 35.5, "steve_null_end": 38.74, "noob_void": 39.6, "noob_void_end": 42.28, "s7": 43.0,
     "s8": 47.0, "null_fix": 49.0, "null_fix_end": 52.8, "null_back": 54.0, "null_back_end": 56.17,
     "null_finish": 57.2, "null_finish_end": 60.93, "s8_flip": 61.5, "credits": 62.0, "end": 75.0, "length": 75.4}

DECK = 11.0                                   # the stub's planks (top)
EDGE_X = 3.0                                  # the stub's splintered edge (its face toward the chasm)
STUB_Y = -26.55                               # Steve's hands on the planks (the stub is y -28..-25)
FALL = Vector((-0.85, -27.9))                 # the Noob's fall line (the chasm's centre, 4/5)
GROVE = (-27.0, -30.0)                        # the restored world's big cherry grove (its own coordinates)
WORLD5 = Vector((FALL.x + GROVE[0], FALL.y + GROVE[1], -44.0))   # where its origin goes (turned 180 deg about z)
CLEAR_L = Vector((0.0, -12.0))                # the world's open clearing (its own coordinates)
VOID_AT = Vector((0.0, 0.0, -2600.0))
CATCH_Z = -29.0                               # the Noob's root at the catch (clear above the canopy, top ~ -35)
SUN = (205.0, 28.0)                           # the morning sun from -y (the island's shadow falls away behind it)
SUN_GOLD = (125.0, 24.0)                      # shot 6: golden hour (a time cut), low over the valley they look at
LOOK_AZ = 55.0                                # on the hill they look at the lake (degrees from +y toward +x)
HILL = Vector((-21.5, -103.6))                # the bare top of the big hill south of the meadow, 26 m over the valley


def lin(c):
    return (*(((v / 255 + 0.055) / 1.055) ** 2.4 for v in c), 1)


def hexc(h):
    h = h.lstrip("#")
    return lin(tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)))


def wrap(d):
    return (d + 180.0) % 360.0 - 180.0


def rz(deg):
    return Matrix.Rotation(math.radians(deg), 3, "Z")


def bez(p0, p1, p2, p3, u):
    v = 1 - u
    return p0 * v ** 3 + p1 * 3 * v * v * u + p2 * 3 * v * u * u + p3 * u ** 3


def yaw_to(w):
    """The yaw (deg) that turns a rig facing -y (Patch's screen, Steve and the Noob at yaw 0) toward w."""
    return math.degrees(math.atan2(w.x, -w.y))


# ------------------------------------------------------------------ shots
def shots():
    return [("S0A", T["seam_b"]), ("S0B", T["s1"]), ("S1", T["s2"]), ("S2A", T["s2b"]), ("S2B", T["s3"]),
            ("S3A", T["s3b"]), ("S3B", T["s3c"]), ("S3C", T["s4"]), ("S4", T["s5"]), ("S5A", T["s5_hug"]),
            ("S5B", T["s5c"]), ("S5C", T["s6"]),
            ("S6A", T["s6b"]), ("S6B", T["s6c"]), ("S6C", T["s7"]), ("S7", T["s8"]), ("S8", T["credits"]), ("CR", 1e9)]


def which(t):
    t0 = -99.0
    for name, t1 in shots():
        if t < t1:
            return name, t0, t1
        t0 = t1
    return "CR", t0, 1e9


def cut_key(t):
    """The shot a time belongs to, down to shot 4's own cuts (4A/4B/4A)."""
    name = which(t)[0]
    return (name, s4_part(t)) if name == "S4" else (name, "")


def s4_part(t):
    """Shot 4's cuts: 4A on the Noob, 4B on Steve, 4A again."""
    if t < T["steve_jumped"] - 0.45:
        return "4A"
    if t < T["noob_bridge"] - 0.35:
        return "4B"
    return "4A2"


# ------------------------------------------------------------------ the Noob's fall (before the catch)
def fall_speed(t):
    return lerp(1.5, 4.5, ss(0.5, 3.0, t))


def _fall_dist(a, b, n=200):
    if b <= a:
        return 0.0
    xs = np.linspace(a, b, n)
    return float(np.trapezoid([fall_speed(x) for x in xs], xs))


def noob_fall_pos(t):
    """His root while he falls (world), from the catch's height back up the integral of his speed."""
    z = CATCH_Z + _fall_dist(t, T["s2_catch"]) if t <= T["s2_catch"] else CATCH_Z - _fall_dist(T["s2_catch"], t)
    return Vector((FALL.x + 0.05 * math.sin(t * 0.4), FALL.y + 0.04 * math.sin(t * 0.3), z))


def fall_quat(t):
    """Falling on his back, tilted (50 deg back from upright, his front up toward the ledge), turning slowly."""
    yaw = 20 + 4 * t
    w = ss(3.0, 4.6, t)                                       # (from shot 2 on: the air turns and rocks him, limp)
    yaw += w * (22 * math.sin((t - 6.5) * 0.9) + 14)
    return Quaternion((0, 0, 1), math.radians(yaw)) @ \
        Quaternion((1, 0, 0), math.radians(-50 + 3 * math.sin(t * 0.7) + w * 9 * math.sin(t * 2.1))) @ \
        Quaternion((0, 1, 0), math.radians(w * 12 * math.sin(t * 1.5 + 0.6)))


def fall_pose(t):
    """Limp in the wind: his arms and legs pushed up and fluttering."""
    w = ss(3.0, 4.6, t)
    p = json.loads(json.dumps(FALL_N))
    p["arm_sl"] = {"fwd": 28 + w * (34 + 12 * math.sin(t * 6.3)), "out": 22 + w * 10 * math.sin(t * 4.1)}
    p["arm_sr"] = {"fwd": 34 + w * (22 + 12 * math.sin(t * 5.7 + 1.3)), "out": 18 + w * 10 * math.sin(t * 4.7 + 2.0)}
    p["leg_sl"] = {"fwd": 16 + w * 13 * math.sin(t * 5.1), "out": 4 + 4 * w}
    p["leg_sr"] = {"fwd": 4 + w * (10 + 13 * math.sin(t * 5.1 + 2.2)), "out": 4 + 4 * w}
    p["head_nod"] = -14 - w * 6 * math.sin(t * 3.0)
    p["head_tilt"] = w * 10 * math.sin(t * 1.9)
    return p


FALL_N = {"chest_lean": -4, "head_nod": -14, "arm_sl": {"fwd": 28, "out": 22}, "arm_sr": {"fwd": 34, "out": 18},
          "leg_sl": {"fwd": 16, "out": 4}, "leg_sr": {"fwd": 4, "out": 4}}


# ------------------------------------------------------------------ the build
def build(tl, tex_dir, assets, res, samples):
    import movie_finale4 as F4
    E = F4.build(tl, tex_dir, assets, res, samples)
    E.F4 = F4
    sc = E.sc
    sc.cycles.transparent_max_bounces = 32       # the blueprint's leaf-fringe fix (stacked leaf cards ran out)
    # 4/5's own things hidden for good
    for ob in (E.cell, E.cell_head, E.cell_glow, E.star, E.wave_ring):
        ob.hide_render = True
    for lst in ("static", "motes"):
        for ob, *_ in getattr(E, lst):
            ob.hide_render = True
    E.fog.hide_render = True
    _place_world(E)
    import ep10_p13_patch as P13
    E.P13 = P13
    P13._arms(E)
    _noob_glow(E)
    _exhaust(E)
    _duck(E)
    _flowers(E)
    _key6(E)
    _crack(E)
    _void(E)
    E._prep = False
    return E


def _place_world(E):
    """The restored world under the island: turned 180 deg about z and moved so its cherry grove is under the
    chasm (WORLD5); whole (the restore band at full radius); the morning sky, the sun from -y."""
    from world import set_sun
    F4 = E.F4
    q = Matrix.Rotation(math.pi, 4, "Z")
    for o in E.world_objs:
        rel = o.location - F4.WORLD_AT
        o.matrix_world = Matrix.Translation(WORLD5) @ q @ Matrix.Translation(rel) @ o.matrix_basis.to_3x3().to_4x4() \
            if False else o.matrix_world
        o.location = WORLD5 + Vector((-rel.x, -rel.y, rel.z))
        o.rotation_euler.z = o.rotation_euler.z + math.pi
    F4.void_fx_set(E.W, 1e5, 4.0, 0.0, 0.0)
    set_sun(E.W, SUN[0], SUN[1], 5.5, (1.0, 0.88, 0.7))
    E.W.sun.hide_render = False
    E.I.sun.hide_render = True
    E.key.hide_render = True
    E.sc.world = E.morning_world
    if hasattr(E.W, "water"):
        E.W.water.hide_render = False
    if hasattr(E.W, "clouds"):
        E.W.clouds.hide_render = False


def world_pt(lx, ly):
    """The restored world's own (x, y) -> world (x, y)."""
    return Vector((WORLD5.x - lx, WORLD5.y - ly))


def hill(x, y, z=0.0):
    """An offset on the hill in their own frame: +y is where they look (the lake), +x their right."""
    return rz(-LOOK_AZ) @ Vector((x, y, z))


def _open_view(E):
    """Shot 6's hilltop with its view open: copies of the leaves, trunks and plants without the bushes round the three of
    them and without the trees that stand taller than the lens's view down to the valley. Only seen in shots 6 and 7."""
    if getattr(E, "_view", None):
        return
    c, zc = E.hill, E.hill.z
    E._view = []
    for nm, near in (("leaves", 5.0), ("logs", 5.0), ("plants", 2.1)):
        ob = getattr(E.W, nm, None) or next((o for o in E.world_objs if o.name == nm), None)
        if ob is None or ob.type != "MESH":
            continue
        me = ob.data
        n = len(me.polygons)
        ce = np.empty(n * 3, np.float32)
        me.polygons.foreach_get("center", ce)
        M = np.array(ob.matrix_world)
        p = ce.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        a, wx, wy = math.radians(LOOK_AZ), p[:, 0] - c.x, p[:, 1] - c.y
        dx, dy = wx * math.cos(a) - wy * math.sin(a), wx * math.sin(a) + wy * math.cos(a)
        kill = np.hypot(dx, dy) < near
        if nm in ("leaves", "logs"):                           # (their cut insides are black from up here)
            kill |= (dy > 0) & (np.hypot(dx, dy) < 11.0)
        if nm != "plants":
            col = np.floor(p[:, 0]).astype(int) * 4096 + np.floor(p[:, 1]).astype(int)
            fwd = dy + 7.0                                     # from the wide shot's lens, 7 m behind them
            over = (np.abs(dx) < 0.95 * fwd + 2) & (dy > 0) & (dy < 75) & (p[:, 2] > zc + 1.9 - 0.21 * fwd)
            kill |= np.isin(col, np.unique(col[over]))
        else:
            kill |= (np.abs(dx) < 2.6) & (dy > 0) & (dy < 6.5)   # (the front lens looks through here)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(kill)[0]], context="FACES")
        m2 = bpy.data.meshes.new(nm + "_view")
        bm.to_mesh(m2)
        bm.free()
        for mt in me.materials:
            m2.materials.append(mt)
        o2 = ob.copy()
        o2.data = m2
        o2.name = nm + "_view"
        E.sc.collection.objects.link(o2)
        E._view.append((ob, o2))
        print("VIEW", nm, "faces out", int(kill.sum()), "of", n, flush=True)


def open_view(E, on):
    if on:
        _open_view(E)
    for ob, o2 in getattr(E, "_view", None) or []:
        ob.hide_render, o2.hide_render = on, not on


def _emit_mat(name, col, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = col
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m, em


def _noob_glow(E):
    L = bpy.data.lights.new("noob_glow5", "POINT")
    L.color = (1.0, 0.86, 0.6)
    L.shadow_soft_size = 0.6
    E.nglow = bpy.data.objects.new("noob_glow5", L)
    E.nglow.visible_glossy = False
    E.sc.collection.objects.link(E.nglow)


def _exhaust(E):
    """The thruster's exhaust: small crisp blue glowing bits streaming out of the vents under Patch."""
    m, E.exh_em = _emit_mat("patch_exhaust", hexc("#5FD8FF"), 12.0)
    rng = random.Random(31)
    E.exhaust = []
    for i in range(40):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -900))
        ob = bpy.context.active_object
        ob.name = f"exhaust_{i}"
        ob.data.materials.append(m)
        ob.visible_shadow = False
        E.exhaust.append((ob, rng.uniform(0, 1), rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12),
                          rng.uniform(0.012, 0.03), rng.uniform(0.8, 1.3)))


def _duck(E):
    """Episode 5's duck (the obby kit's drawing), in Roblox plastic, 0.40 m long (the blueprint)."""
    from kit.obby import DUCK
    from roblox import make_part, plastic_material
    col = bpy.data.collections.new("duck5")
    E.sc.collection.children.link(col)
    # the plastic without its studs: half-hidden under the wings they drew a second sleeping face on its back
    mat = plastic_material().copy()
    mat.name = "duck5_plastic"
    for n_ in mat.node_tree.nodes:
        if n_.type == "BSDF_PRINCIPLED":
            for ln_ in list(n_.inputs["Normal"].links) + list(n_.inputs["Base Color"].links):
                mat.node_tree.links.remove(ln_)
            oi = mat.node_tree.nodes.new("ShaderNodeObjectInfo")
            mat.node_tree.links.new(oi.outputs["Color"], n_.inputs["Base Color"])
    names = {"yellow": "Bright yellow", "orange": "Bright orange", "black": "Really black"}
    E.duck = bpy.data.objects.new("duck5_root", None)
    col.objects.link(E.duck)
    xs, ys, zs = [], [], []
    for size, at, c in DUCK:
        for s_, a_, L_ in ((size[0], at[0], xs), (size[1], at[1], ys), (size[2], at[2], zs)):
            L_ += [a_ - s_ / 2, a_ + s_ / 2]
    length = max(max(xs) - min(xs), max(ys) - min(ys))
    k = 0.16                                   # the published 0.2, ~20% smaller (the blueprint)
    E.duck_len_axis = "x" if (max(xs) - min(xs)) >= (max(ys) - min(ys)) else "y"
    E.duck_h = (max(zs) - min(zs)) * k
    E.duck_z0 = -min(zs) * k
    E.duck_parts = []
    for i, (size, at, c) in enumerate(DUCK):
        ob = make_part(col, f"duck5_{i}", tuple(v * k for v in size), names.get(c, "Bright yellow"), mat)
        ob.location = tuple(v * k for v in at)
        if c == "yellow":
            ob.color = lin((252, 198, 24))
        ob.parent = E.duck
        E.duck_parts.append(ob)
    E.duck.rotation_mode = "QUATERNION"
    E.duck.location = (0, 0, -900)
    print("DUCK", E.duck_len_axis, "k", round(k, 3), "h", round(E.duck_h, 3), flush=True)


def _flowers(E):
    """Shot 5A: a clump of block flowers (poppies, dandelions, cornflowers, oxeye daisies) the duck waddles out from
    behind; placed in setup_after_prepare, between the low lens and the duck's start."""
    rnd = random.Random(55)
    col = bpy.data.collections.new("flowers5")
    E.sc.collection.children.link(col)

    def mat(name, c, rough=0.7):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = hexc(c)
        b.inputs["Roughness"].default_value = rough
        return m
    stem = mat("flower5_stem", "#3E8E2A")
    heads = [mat("flower5_poppy", "#D8262A"), mat("flower5_dand", "#F4D21F"), mat("flower5_corn", "#4A6BE0"),
             mat("flower5_daisy", "#F2F2EC")]
    E.flowers = bpy.data.objects.new("flowers5_root", None)
    col.objects.link(E.flowers)
    E.flower_parts = []

    def box(name, size, at, m):
        me = bpy.data.meshes.new(name)
        sx, sy, sz = (v / 2 for v in size)
        vs = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        me.from_pydata(vs, [], fs)
        me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        col.objects.link(ob)
        ob.location = at
        ob.parent = E.flowers
        E.flower_parts.append(ob)
        return ob
    for i in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        r = 0.55 * math.sqrt(rnd.random())
        x, y = r * math.cos(a), r * math.sin(a) * 0.6
        h = rnd.uniform(0.34, 0.52)
        box(f"flower5_s{i}", (0.035, 0.035, h), (x, y, h / 2), stem)
        box(f"flower5_l{i}", (0.16, 0.03, 0.05), (x + 0.05, y, h * 0.4), stem).rotation_euler = (0, 0, rnd.uniform(0, 3))
        hd = rnd.uniform(0.09, 0.13)
        box(f"flower5_h{i}", (hd, hd, hd * 0.8), (x, y, h + hd * 0.35), heads[i % 4]).rotation_euler = \
            (0, 0, rnd.uniform(0, 1.5))
    E.flowers.location = (0, 0, -900)


def _key6(E):
    """Shot 6's golden key: a big soft warm area light from the low sun's side (+x, the lens side), on their faces
    (the hill's slope and the trees shade them from the sun itself)."""
    L = bpy.data.lights.new("key6", "AREA")
    L.shape = "DISK"
    L.size = 4.0
    L.color = (1.0, 0.72, 0.45)
    L.energy = 0.0
    E.key6 = bpy.data.objects.new("key6", L)
    E.key6.visible_glossy = False
    E.sc.collection.objects.link(E.key6)


def key6(E, t, shot):
    """The soft key: the low sun's bounce on the hill; on the meadow a warm fill on the face the lens is on."""
    import ep10_p6_fall as P6
    L, W = E.key6, 0.0
    # the other island's edge hung into the climb's and the flight's frames, close to the lens: out of those two shots
    if not hasattr(E, "rbx_edge"):
        E.rbx_edge = [o for o in E.sc.objects if o.name.startswith("rbx_") and not o.hide_render and not o.name.startswith("rbx_obby_")]
        print("EDGE", sorted({o.name.rsplit("_", 1)[0] for o in E.rbx_edge}), flush=True)
    for o in E.rbx_edge:
        o.hide_render = shot in ("S3A", "S3B")
    if shot in ("S6B", "S6C", "S7"):
        to, off = 0.5 * (E.sit_s + E.sit_n) + Vector((0, 0, 0.9)), hill(5.0, 2.6, 2.4)
        W = 620.0 * (1 - ss(T["s7"] + 1.0, T["s7"] + 2.4, t))
    elif shot == "S4" and s4_part(t) == "4B":
        to, off, W = P6._head(E.S.face, E.S.holder), Vector((1.2, -3.0, 1.2)), 210.0
    elif shot == "S4":
        to, off, W = P6._head(E.N.face), Vector((-2.4, -2.6, 1.2)), 110.0
    elif shot == "S5A":
        to, off, W = E.duck.location.copy(), Vector((-1.6, -2.6, 1.8)), 190.0
    elif shot in ("S5B", "S5C"):
        to, off, W = 0.5 * (E.spot_s + E.spot_n) + Vector((0, 0, 1.5)), Vector((-0.6, -5.0, 1.6)), 420.0
    elif shot == "S3B":                                       # the valley's light back up on them, from the lens's side
        to, off, W = E.Pt.root.location + Vector((0, 0, -1.0)), rz(s3b_swing(t)) @ Vector((-2.6, -4.6, 2.0)), 420.0
    elif shot == "S3C":
        to, off, W = E.clear + Vector((0, 0, 1.6)), Vector((lerp(0.8, 3.4, ss(E.t_land, E.t_land + 0.5, t)), -5.4, 1.8)), 900.0    # (round to his face as he turns)
    elif shot == "S3A":                                       # (the Noob was dull against the bright sky)
        to, off, W = E.Pt.root.location + Vector((0, 0, -0.9)), Vector((-3.0, 3.4, -1.0)), 260.0
    elif shot == "S1":
        to, off, W = E.Pt.root.location.copy(), Vector((-2.4, -2.0, 1.8)), 90.0
    L.data.energy = W
    L.data.size = 4.0 if shot in ("S6B", "S6C", "S7") else 2.2
    if W:
        L.location = to + off
        L.rotation_euler = (-off).to_track_quat("-Z", "Y").to_euler()


def _crack(E):
    """Shot 7: a hairline magenta-black pixel crack in the grass, under one cherry petal."""
    import bmesh
    m, E.crack_em = _emit_mat("grass_crack", hexc("#FF2BD6"), 6.0)
    # a tear in the grass, centred on its own origin: the void's violet inside, glowing jagged pixel edges
    mv, _ = _emit_mat("grass_crack_void", (0.0137, 0.0028, 0.0331, 1), 1.0)
    bm = bmesh.new()
    rng = random.Random(5)
    n, mid, hw = 14, [], []
    for i in range(n + 1):
        x = -0.35 + 0.7 * i / n
        mid.append((x, rng.choice((-0.014, 0.0, 0.014)) * (1 - abs(x) / 0.5)))
        hw.append(0.034 * max(0.0, 1 - (x / 0.36) ** 2) ** 0.8 * rng.uniform(0.8, 1.15))
    for i in range(n):
        x0, x1, y, h = mid[i][0], mid[i + 1][0], 0.5 * (mid[i][1] + mid[i + 1][1]), 0.5 * (hw[i] + hw[i + 1])
        for ya, yb, mi, z in ((y - h, y + h, 1, 0.0), (y - h - 0.007, y - h, 0, 0.001), (y + h, y + h + 0.007, 0, 0.001)):
            f = bm.faces.new([bm.verts.new((x0, ya, z)), bm.verts.new((x1, ya, z)), bm.verts.new((x1, yb, z)),
                              bm.verts.new((x0, yb, z))])
            f.material_index = mi
    me = bpy.data.meshes.new("grass_crack")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    me.materials.append(mv)
    E.crack5 = bpy.data.objects.new("grass_crack", me)
    E.sc.collection.objects.link(E.crack5)
    E.crack5.location = (0, 0, -900)
    E.crack5.visible_shadow = False
    bpy.ops.mesh.primitive_plane_add(size=0.1, location=(0, 0, -900))
    E.crack_petal = bpy.context.active_object
    E.crack_petal.name = "crack_petal"
    E.crack_petal.data.materials.append(bpy.data.materials["petal"])


def _void(E):
    """The void (far under everything): its world, a violet fog in the grade, the drifting cubes, the rim lights,
    magenta cracks flickering behind his eyes."""
    rng = random.Random(14)
    w = bpy.data.worlds.new("void_world5")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.014, 0.004, 0.028, 1)
    bg.inputs["Strength"].default_value = 1.0
    w.mist_settings.start = 15.0
    w.mist_settings.depth = 45.0
    E.void_world = w
    bm_ = bpy.data.materials.new("void_bit5")
    bm_.use_nodes = True
    b = bm_.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.02, 0.01, 0.03, 1)
    b.inputs["Roughness"].default_value = 0.6
    pm = bpy.data.materials.new("void_pink5")
    pm.use_nodes = True
    b2 = pm.node_tree.nodes["Principled BSDF"]
    b2.inputs["Base Color"].default_value = (0.9, 0.05, 0.85, 1)
    b2.inputs["Emission Color"].default_value = (1.0, 0.1, 0.9, 1)
    b2.inputs["Emission Strength"].default_value = 2.5
    E.void_bits = []
    for i in range(150):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -900))
        ob = bpy.context.active_object
        ob.name = f"void_bit5_{i}"
        ob.data.materials.append(pm if i % 4 == 0 else bm_)
        ob.visible_shadow = False
        d = Vector((rng.uniform(-1, 1), rng.uniform(-0.6, 1.0), rng.uniform(-1, 1))).normalized()
        E.void_bits.append((ob, rng.uniform(0.12, 0.5), d, rng.uniform(9.0, 42.0), rng.uniform(0, 6.28),
                            Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))))
    for nm, en, col in (("void_rim5", 9000.0, (1.0, 0.2, 0.85)), ("void_fill5", 2400.0, (0.35, 0.6, 1.0))):
        L = bpy.data.lights.new(nm, "POINT")
        L.energy, L.color, L.shadow_soft_size = en, col, 2.5
        ob = bpy.data.objects.new(nm, L)
        ob.visible_camera = False
        ob.visible_glossy = False
        E.sc.collection.objects.link(ob)
        setattr(E, nm, ob)
    # the cracks: thin jagged magenta bolts just behind his head at eye height, out past its outline
    m, E.bolt_em = _emit_mat("void_bolt", hexc("#FF3BD4"), 0.0)
    import bmesh
    E.bolts = []
    for k in range(6):
        bm = bmesh.new()
        x, z = 0.0, 0.0
        side = -1 if k % 2 else 1
        pts = [(x, z)]
        for i in range(9):
            x += side * rng.uniform(0.25, 0.55)
            z += rng.uniform(-0.35, 0.35)
            pts.append((x, z))
        for a, c in zip(pts[:-1], pts[1:]):
            w_ = 0.03
            v = [bm.verts.new((a[0], 0, a[1] - w_)), bm.verts.new((c[0], 0, c[1] - w_)),
                 bm.verts.new((c[0], 0, c[1] + w_)), bm.verts.new((a[0], 0, a[1] + w_))]
            bm.faces.new(v)
        me = bpy.data.meshes.new(f"void_bolt_{k}")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m)
        ob = bpy.data.objects.new(f"void_bolt_{k}", me)
        E.sc.collection.objects.link(ob)
        ob.visible_shadow = False
        ob.location = (0, 0, -900)
        E.bolts.append((ob, side, rng.uniform(-0.25, 0.35), rng.uniform(0, 6.28)))


# ------------------------------------------------------------------ measured once per shard
HANG_S = {"chest_lean": -3, "head_nod": 0, "arm_sl": {"fwd": 172, "out": 9, "elbow": 14},
          "arm_sr": {"fwd": 172, "out": 9, "elbow": 14}, "leg_sl": {"fwd": 4}, "leg_sr": {"fwd": -3}}
CARRY_S = {"chest_lean": 2, "head_nod": 4, "arm_sl": {"fwd": 160, "out": 30, "elbow": 25},   # up and out: the claw
           # beside his head, never on it
           "arm_sr": {"fwd": 10, "out": 14, "elbow": 18}, "leg_sl": {"fwd": 8}, "leg_sr": {"fwd": -6}}
STAND_S = {"chest_lean": 2, "head_nod": 2, "arm_sl": {"fwd": 6, "out": 12, "elbow": 14},
           "arm_sr": {"fwd": 6, "out": 12, "elbow": 16}}
HANG_N = {"chest_lean": 2, "head_nod": 8, "arm_sl": {"fwd": -8, "out": 10}, "arm_sr": {"fwd": -8, "out": 10},
          "leg_sl": {"fwd": 6}, "leg_sr": {"fwd": -4}}
STAND_N = {"chest_lean": 3, "head_nod": 6, "arm_sl": {"fwd": 4, "out": 7}, "arm_sr": {"fwd": 4, "out": 7}}
CL_R = Vector((0.98, 0.04, -0.62))            # Patch's right claw, carrying (his own frame, at heading)
CL_L0 = Vector((-0.98, 0.04, -0.5))           # his left wrist (z set in prepare: both feet land together)
CATCH_OFF = Vector((0.8, 0.1, 1.0))           # at the catch: Patch under the Noob's back, the right claw reaching up
CATCH_SETTLE = 0.6                            # ...then into the carry (CL_R) as the Noob swings down to hang


def steve_set(E, pz, loc, q):
    from pose import pose
    from ep09_new import flat, unflat
    S = E.S
    sp = flat(E.lib["idle (Benly 2.2)"])
    sp["root_yaw"] = 0
    sp["chest_twist"] = 0
    sp["head_turn"] = 0
    sp["head_tilt"] = 0
    sp["hips_drop"] = 0.0
    for k, v in flat(pz).items():
        sp[k] = v
    pose(S.arm, unflat(sp))
    S.holder.rotation_mode = "QUATERNION"
    S.holder.rotation_quaternion = q
    S.holder.location = loc


def noob_set(E, pz, loc, q):
    from noob import pose_noob
    N = E.N
    p = dict(pz)
    p["root_yaw"] = 0
    pose_noob(N, p)
    N.root.rotation_mode = "QUATERNION"
    N.root.rotation_quaternion = q
    N.root.location = loc


def _local(ob_m, p):
    return ob_m.inverted() @ p


def prepare(E):
    """Measured once per shard: Steve's hands in his hang and carry poses, the back of the Noob's collar, the
    landing spot (open grass, no leaves within 2.5 m), the duck's path, the hill, the void head's size."""
    if E._prep:
        return
    E._prep = True
    if not hasattr(E, "key6"):                                 # (a scene built before the light existed)
        _key6(E)
    import ep10_p6_fall as P6
    if not hasattr(E, "lib"):
        E.lib = json.load(open(os.path.join(HERE, "poses_lib.json")))
    S, N = E.S, E.N
    ident = Quaternion()
    # Steve: his hands (the midpoint) in the hang, his right hand in the carry, from his feet
    steve_set(E, HANG_S, Vector((0, 0, 0)), ident)
    bpy.context.view_layer.update()
    E.hang_hands = 0.5 * (P6._steve_hand(S, "sl") + P6._steve_hand(S, "sr"))
    steve_set(E, CARRY_S, Vector((0, 0, 0)), ident)
    bpy.context.view_layer.update()
    E.carry_hand = P6._steve_hand(S, "sl").copy()
    E.steve_head_h = P6._head(S.face, S.holder).z
    # the Noob: the back of his collar (the top of his torso, at its back), in his root's frame, hanging
    noob_set(E, HANG_N, Vector((0, 0, 0)), ident)
    bpy.context.view_layer.update()
    tm = N.torso.matrix_world
    zs, ys = [], []
    for ch in N.torso.children_recursive:
        if ch.type != "MESH" or ch.name.startswith(N.neck.name) or ch.parent in N.arms.values():
            continue
        if any(ch in a.children_recursive or ch is a for a in list(N.arms.values()) + list(N.legs.values()) + [N.neck]):
            continue
        inv = tm.inverted()
        for v in ch.bound_box:
            p = inv @ (ch.matrix_world @ Vector(v))
            zs.append(p.z)
            ys.append(p.y)
    top = max(zs) if zs else 2.0
    back = max(ys) if ys else 0.5
    # (low on the collar, at the back surface: the claw reads on his upper back, under his head, never on it)
    E.collar = tm @ Vector((0.0, back * 0.98, top - 0.2 * (top - min(zs) if zs else 1.0)))
    E.collar = E.collar.copy()
    print("PREPARE collar", tuple(round(v, 3) for v in E.collar), "steve hang", tuple(round(v, 2) for v in E.hang_hands),
          "carry hand", tuple(round(v, 2) for v in E.carry_hand), flush=True)
    # both feet down together: the left wrist's height set from the two measured drops
    E.cl_r = CL_R.copy()
    E.cl_l = Vector((CL_L0.x, CL_L0.y, CL_R.z + E.collar.z - E.carry_hand.z))
    # the ground: the landing clearing (open grass, no leaves within 2.5 m)
    dg = bpy.context.evaluated_depsgraph_get()

    world_names = {o.name for o in (E.W.terrain, E.W.leaves, E.W.logs)}

    def ground(x, y):
        """The restored world's ground (terrain, leaves, logs) under (x, y): anything else (the hidden fog volume,
        the island, the characters, the duck) is passed through."""
        z0 = -14.0
        for _ in range(12):
            hit, p, nrm, idx, ob, mx = E.sc.ray_cast(dg, Vector((x, y, z0)), Vector((0, 0, -1)))
            if not hit:
                return None, ""
            if ob is not None and ob.name in world_names:
                return p.z, ob.name
            z0 = p.z - 0.01
        return None, ""

    E.ground = ground
    c0 = world_pt(CLEAR_L.x, CLEAR_L.y)
    best = None
    for dx in (0, 2, -2, 4, -4, 6, -6):
        for dy in (0, -2, 2, -4, 4, -6, 6):
            x, y = c0.x + dx, c0.y + dy
            z, nm = ground(x, y)
            if z is None or nm != E.W.terrain.name:
                continue
            ok = True
            for ox, oy in ((2.5, 0), (-2.5, 0), (0, 2.5), (0, -2.5), (1.8, 1.8), (-1.8, -1.8), (1.8, -1.8),
                           (-1.8, 1.8), (3.2, 0), (-3.2, 0)):
                z2, n2 = ground(x + ox, y + oy)
                if z2 is None or n2 != E.W.terrain.name or abs(z2 - z) > 0.3:
                    ok = False
                    break
            if ok:
                best = Vector((x, y, z))
                break
        if best is not None:
            break
    E.clear = best if best is not None else Vector((c0.x, c0.y, WORLD5.z))
    # the reunion: Steve and the Noob 1.4 m apart along x (Steve at -x: the left of a camera looking +y at them)
    E.spot_s = E.clear + Vector((-1.0, 0.0, 0.0))            # 2.0 m centre to centre: 1.4 m clear between them
    E.spot_n = E.clear + Vector((1.0, 0.0, 0.0))
    # where they land: 2 x 0.98 m apart (the claws), centred on the clearing, facing +y (the island)
    E.land_s = E.clear + Vector((-0.98, 0.0, 0.0))
    E.land_n = E.clear + Vector((0.98, 0.0, 0.0))
    # the hill for shot 6: the bare top of the big hill, looking back over the valley (+y): the meadow, the lake, the
    # island in the sky
    z, nm = ground(HILL.x, HILL.y)
    E.hill = Vector((HILL.x, HILL.y, z if z is not None else -20.0))
    print("PREPARE clear", tuple(round(v, 2) for v in E.clear), "hill", tuple(round(v, 2) for v in E.hill),
          "cl_l", tuple(round(v, 3) for v in E.cl_l), flush=True)
    # where his hands come down to the duck (crouching), the duck's start (behind flowers, out at +x -y)
    noob_set(E, PICKUP_N, E.spot_n, Quaternion((0, 0, 1), math.radians(NOOB_YAW_FACE + CHEAT + 50.0)))
    bpy.context.view_layer.update()
    m = 0.5 * (P6._noob_hand(N, "sl") + P6._noob_hand(N, "sr"))
    E.pick = Vector((m.x, m.y, E.spot_n.z))
    E.pick_dz = m.z - E.spot_n.z
    E.duck0 = E.spot_n + Vector((2.6, -2.2, 0.0))
    z, nm = ground(E.duck0.x, E.duck0.y)
    if z is not None:
        E.duck0.z = z
    # the void head
    void_place(E, T["s8"] + 5.0)
    bpy.context.view_layer.update()
    X = E.X
    bb = [X.head.matrix_world @ Vector(v) for v in X.head.bound_box]
    E.null_c = sum(bb, Vector()) / 8
    E.null_r = max((v - E.null_c).length for v in bb) * 0.62
    print("PREPARE null head", tuple(round(v, 1) for v in E.null_c), "r", round(E.null_r, 2), flush=True)
    void_hide(E)
    # the obby's obstacle parts gone (the blueprint: "delete the giant lime-yellow slab"; they stood in the climb's
    # and the orbit's frames beside the chasm): the island's own floor and underside stay
    for ob in E.sc.objects:
        if ob.name.startswith("rbx_obby_"):
            ob.hide_render = True


# ------------------------------------------------------------------ Patch
def allow_beats(t):
    """"I will NOT allow this." in his body: (drawn back on "I will", the punch of NOT, leaning over the drop on
    "allow this", the wind-up before the dive), 0..1 each; the times are the take's own stresses."""
    return (ss(0.72, 0.95, t) * (1 - ss(1.2, 1.32, t)), ss(1.22, 1.34, t) * (1 - ss(1.58, 1.78, t)),
            ss(1.70, 1.95, t) * (1 - ss(2.0, 2.2, t)), ss(1.98, 2.18, t) * (1 - ss(2.22, 2.42, t)))


def patch_path(E, t):
    """(centre, heading deg, pitch deg) of Patch: beside the ledge; the bank and the dive; falling with the Noob while
    he transforms; the swoop and the catch; the pull-out and the climb past the ledge (Steve grabs on); out over the
    meadow and down; set down; hovering with them."""
    P0 = Vector((1.75, -25.35, DECK + 0.75))
    H0 = yaw_to(Vector((0.35, 0.94, 0)))                     # 3/4 to shot 1's lens (it looks out at the sky)
    if t >= 0:                                               # from the cut: he faces the chasm and the Noob below
        H0 = yaw_to(Vector((-0.62, -0.78, 0))) - 14
    # (pitch: + tips his screen DOWN. v2 had the dive's signs the other way round: he fell looking at the sky)
    if t < 2.45:
        b = Vector((0.0, 0.0, 0.06 * math.sin(t * 2.8)))
        if t < 0:
            return P0 + b, H0, -4.0
        back, no, lean, wind = allow_beats(t)
        go = 1 - ss(2.2, 2.45, t)                            # (all of it gone by the dive's first frame)
        f_ = Vector((-0.62, -0.78, 0.0))                      # toward the drop
        b = b + (f_ * (-0.10 * back + 0.17 * no + 0.10 * lean - 0.08 * wind) + Vector((0, 0, 0.05 * back - 0.08 * no + 0.16 * wind))) * go
        shake = 8.0 * no * math.sin((t - 1.28) * 2 * math.pi * 3.0)      # a hard "no" on NOT
        return P0 + b, H0 + (-8 * ss(0.4, 1.4, t) + shake) * go, lerp(6.0, 12.0, ss(0.0, 1.0, t)) + lerp(0, 40, ss(2.1, 2.45, t)) \
            + (-7 * back + 11 * no + 6 * lean - 10 * wind) * go
    tu, tw, tc = T["s2b"] + 0.1, T["s2b"] + 1.3, T["s2_catch"]
    nf = noob_fall_pos
    side = Vector((1.5, -1.3, 1.3))
    A = nf(tu) + side
    hf = yaw_to(Vector((-side.x, -side.y, 0)))                # facing him (a 3/4 from the tracking camera)
    if t < tu:
        u = ss(2.45, tu, t) * 0.65 + 0.35 * (t - 2.45) / (tu - 2.45)
        p = bez(P0, P0 + Vector((-0.6, -0.6, -2.5)), A + Vector((0.4, -0.2, 6.0)), A, min(1.0, u))
        return p, H0 + wrap(hf - H0) * ss(2.45, 3.4, t), lerp(lerp(52, 64, ss(2.45, 2.8, t)), 22, ss(3.5, tu, t))
    C = E.catch_pc
    if t < tw:                                                # falling with him while the arms unfold
        wob = Vector((0.04 * math.sin(t * 2.3), 0.04 * math.sin(t * 1.7), 0))
        return nf(t) + side + wob * ss(tu, tu + 0.4, t), hf, 22.0
    if t < tc:                                                # the swoop: down past him and up under his back
        B = nf(tw) + side
        u = (t - tw) / (tc - tw)
        # (from his +x side round under him to his back at -x: well below his body and feet, never through him)
        p = bez(B, B + Vector((0.2, -1.6, -2.2)), C + Vector((-0.4, -1.6, -1.9)), C, u)
        return p, hf + wrap(E.h_catch - hf) * ss(tw, tc, t), lerp(22, -8, ss(0.0, 1.0, u))
    # the climb: pulling out of the dive above the canopy, out from the cliff, up past the ledge
    G = E.grab_pc
    tg = E.t_grab
    if t < tg:
        u = ss(tc, tg, t)
        p = bez(C, C + Vector((-1.2, -2.4, 1.0)), G + Vector((-1.9, -0.6, -6.0)), G, u)
        pit = lerp(-8.0, 0.0, ss(tc, tc + 0.4, t)) + lerp(0, 8, math.sin(math.pi * u))   # (the dive's -8 eased out)
        return p, E.h_catch + wrap(E.h_grab - E.h_catch) * ss(tg - 1.35, tg - 0.15, t), pit
    L = E.land_pc
    tl_ = E.t_land
    if t < tl_:
        u = ss(tg + 0.05, tl_, t)
        p = bez(G, G + Vector((-1.2, -6.0, 3.0)), L + Vector((6.0, 10.0, 16.0)), L, u)
        h = -180.0 + 180.0 * ss(tg + 0.1, tg + 1.7, t)             # (a wide turn through -90 world, their faces to the
                                                               # lens, the Noob passing on Steve's far side)
        return p, h, 6.0 * math.sin(math.pi * u)
    # set down; up a little once he lets go; then hovering by them (between them, above)
    up = ss(tl_ + 0.2, tl_ + 1.0, t)
    p = L + Vector((0, 0, 0.55 * up))
    if t < T["s4"]:                                          # drifting to his hover (it used to snap there at +1.0)
        p = p.lerp(patch_hover(E, t)[0], ss(tl_ + 0.4, tl_ + 1.0, t))
    return p, E.h_land, 0.0


def s3b_swing(t):
    """How far round (degrees) the front lens still is from its final side, during the turn after the grab."""
    return -86.0 * (1 - ss(T["s3b"] - 0.15, T["s3b"] + 1.35, t))


def carry_pt(E, t, side):
    pc, h, pit = patch_path(E, t)
    if side == "r":
        tc = T["s2_catch"]
        off = CATCH_OFF.lerp(E.cl_r, ss(tc, tc + CATCH_SETTLE, t))
        return pc + rz(h) @ off
    # (the left claw comes up while they sink, so Steve's feet meet the grass with the Noob's; measured in plan)
    return pc + rz(h) @ E.cl_l + Vector((0, 0, getattr(E, "l_up", 0.0) * ss(E.t_land - 1.4, E.t_land - 0.1, t)))


# ------------------------------------------------------------------ the characters per frame
NOOB_YAW_FACE = -90.0          # facing -x (toward Steve) on the meadow
CHEAT = 22.0                   # on the meadow both turned that much toward the lens and the sun (-y): faces lit
STEVE_YAW_FACE = 90.0          # facing +x (toward the Noob)
PICKUP_N = {"hips_drop": 0.72, "chest_lean": 55, "head_nod": -2, "arm_sl": {"fwd": 60, "out": -9},
            "arm_sr": {"fwd": 60, "out": -9}, "leg_sl": {"fwd": 46}, "leg_sr": {"fwd": -14}}


def plan(E):
    """The times and positions that depend on measurements (once, after prepare)."""
    if getattr(E, "_planned", False):
        return
    E._planned = True
    tc = T["s2_catch"]
    # the catch: Patch's right claw at the back of his collar, Patch behind/below him
    E.h_catch = yaw_to(Vector((-0.3, -1.0, 0)))
    # (in his falling pose: the claw closes on his collar where it is, his body swings down to hang from it after)
    root = noob_fall_pos(tc)
    collar_w = root + fall_quat(tc) @ E.collar
    E.catch_pc = collar_w - rz(E.h_catch) @ CATCH_OFF
    # the grab: Steve's right hand up off the ledge to Patch's left wrist (Patch over the chasm, 1.4 m out)
    E.t_grab = 9.9
    E.h_grab = 180.0                                          # his screen to +y: the left claw toward +x (Steve)
    import ep10_p6_fall as P6
    steve_hang(E, E.t_grab)                                   # his right hand where the reach ends (up and out)
    bpy.context.view_layer.update()
    hand_up = P6._steve_hand(E.S, "sl").copy()
    E.steve_grab_hand = hand_up
    E.grab_pc = hand_up - rz(E.h_grab) @ E.cl_l
    # the landing: both feet on the grass together (the root of each at the ground)
    E.h_land = 0.0                                            # his screen to -y (the camera side): left claw to -x
    E.t_land = T["s3_land"]
    qn = Quaternion((0, 0, 1), math.radians(E.h_land))      # (hanging straight: the swing is damped out by then)
    # Patch so the right claw (at +x when heading 0... rz(0) keeps x) holds the Noob's collar over his landing spot
    E.land_pc = (E.land_n + qn @ E.collar) - rz(E.h_land) @ E.cl_r
    # where Steve's feet really come down (hanging from the claw): the hop on the grass starts there
    E.l_up = 0.0
    steve_carried(E, E.t_land - 1e-4)
    E.l_up = E.land_s.z - E.S.holder.location.z
    print("PLAN left claw up", round(E.l_up, 3), flush=True)
    steve_carried(E, E.t_land - 1e-4)
    E.touch_s = E.S.holder.location.copy()
    print("PLAN catch", tuple(round(v, 2) for v in E.catch_pc), "grab", tuple(round(v, 2) for v in E.grab_pc),
          "land", tuple(round(v, 2) for v in E.land_pc), flush=True)


def noob_q_hang(E, t):
    """His body hanging from the collar: upright, facing the way Patch faces, with the catch's whip and a damped
    pendulum (+-12 deg about his side axis) and a little twist."""
    tc = T["s2_catch"]
    pc, h, pit = patch_path(E, t) if getattr(E, "_planned", False) and t > tc else (None, E.h_catch if hasattr(E, "h_catch") else 0.0, 0.0)
    s = max(0.0, t - tc)
    swing = 0.0
    if t > tc:
        swing = 26.0 * math.exp(-s * 1.6) * math.cos(s * 4.6) + 12.0 * math.exp(-s * 0.35) * math.sin(s * 2.9 + 0.6)
        swing *= 1 - ss(T["s3_land"] - 0.7, T["s3_land"], t)
    return Quaternion((0, 0, 1), math.radians(h + noob_turn(E, t))) @ Quaternion((1, 0, 0), math.radians(swing))


def noob_turn(E, t):
    """His yaw from Patch's heading while carried: his back to Patch (+90: Patch behind him, the claw on his upper
    back, seen side-on by the tracking cameras); hanging from the collar he swivels round to Patch's facing (0) as the
    lens comes round to the front, a little past it while the lens is still at their side (his face never leaves it),
    so he touches down facing the way he hung (then turns to Steve over 10 frames)."""
    a = ss(T["s3b"] - 0.1, T["s3b"] + 0.55, t)
    return 38.0 * (1 - a) - 20.0 * a * (1 - ss(T["s3b"] + 0.75, T["s3b"] + 1.75, t))


def cast(E, t, shot):
    """Steve, the Noob, Patch and the duck at t."""
    from patch import DEFAULTS as PD, set_patch
    from movie_finale2 import steve_face
    F4 = E.F4
    S, N, Pt = E.S, E.N, E.Pt
    P13 = E.P13
    f_render = int(round(t * FPS))
    tc, tg, tl_ = T["s2_catch"], E.t_grab, E.t_land
    # ---- Patch
    pc, H, pit = patch_path(E, t)
    hover = None
    if t >= tl_ + 1.0:
        hover = patch_hover(E, t)
        pc, H = hover
        pit = 0.0
    Pt.root.location = pc
    Pt.root.rotation_mode = "XYZ"
    Pt.root.rotation_euler = (math.radians(pit), 0, math.radians(H))
    for o in Pt.col.objects:
        o.hide_render = shot in ("S8", "CR")
    Pt.beam.hide_render = True
    k_arm = ss(T["s2b"] + 0.1, T["s2b"] + 1.3, t) * (1 - ss(tl_ + 0.35, tl_ + 1.1, t))
    if t > tl_ + 1.1:
        k_arm = 0.0
    vals = dict(PD)
    resolve = ss(0.15, 0.55, t) * (1 - ss(tc + 0.8, tc + 2.0, t))
    vals.update({"open": 1.0, "squint": 0.0, "visor": resolve, "wide": 0.0, "sad": 0.0, "smile": 0.0, "scan": 0.0})
    if t < 0.15:                                              # 4/5's end: his eye dimmed, worried
        vals.update({"sad": 0.4, "open": 0.8})
    if T["s5_hug"] + 1.0 <= t < T["s6"] + 2.6:                # the proud ^ (30-33), softening on the question
        vals["smile"] = ss(T["patch_did"] - 0.6, T["patch_did"] - 0.1, t) * (1 - ss(T["s6"] + 2.0, T["s6"] + 2.6, t))
    if t >= T["s6"] + 2.6:
        vals.update({"sad": 0.15, "open": 0.9})
    if T["s3_land"] <= t < T["s4"] + 0.5:                     # tired, relieved
        vals.update({"open": 0.75})
    _, no, lean, _ = allow_beats(t) if 0 <= t < 2.45 else (0, 0, 0, 0)
    vals["squint"] = max(vals["squint"], 0.55 * no + 0.25 * lean)            # the bar narrows and burns on NOT
    set_patch(Pt, vals)
    F4.patch_dim(E, 1.0 + 0.9 * no + 0.3 * lean)
    damp = 1 - ss(T["s2b"] - 0.2, T["s2b"] + 0.15, t) * (1 - ss(tl_ + 1.0, tl_ + 1.4, t))
    for side in ("l", "r"):
        Pt.fins[side].rotation_euler = (math.radians(14 * math.sin(t * 12.0) * damp), 0, 0)
    bpy.context.view_layer.update()
    m = Pt.root.matrix_world.copy()
    mi = m.inverted()
    # ---- the Noob
    if shot in ("S8", "CR"):
        N.root.location = Vector((5, 0, -500))
    elif t < tc:
        noob_set(E, fall_pose(t), noob_fall_pos(t), fall_quat(t))
        bpy.context.view_layer.update()
        tgt = P13.REST["r"]
        if t >= tc - 0.9:                                     # reaching for the back of his collar
            cw = noob_fall_pos(t) + fall_quat(t) @ E.collar      # (as planned: E.collar is already at his scale)
            tgt = P13.REST["r"].lerp(mi @ cw, ss(tc - 0.9, tc, t))
        P13.chain(E, "r", m, *P13.ik(P13.SHOULDER["r"], tgt, P13.OUTV["r"]), k_arm, grip=ss(tc - 0.12, tc, t))
    elif t < tl_:
        whip = ss(tc, tc + 6 / FPS, t)                         # 6 frames: his body swung upright under the claw
        q_fall = fall_quat(tc)
        qh = noob_q_hang(E, t)
        q = q_fall.slerp(qh, whip)
        pz = F4_mix(fall_pose(tc), noob_carry_pose(t), ss(tc, tc + 0.5, t))
        pz = F4_mix(pz, STAND_N, ss(tl_ - 0.6, tl_, t))
        claw = carry_pt(E, t, "r")
        root = claw - q @ E.collar
        if t > tl_ - 1.5:
            root = Vector((root.x, root.y, max(root.z, E.land_n.z)))
        noob_set(E, pz, root, q)
        bpy.context.view_layer.update()
        P13.chain(E, "r", m, *P13.ik(P13.SHOULDER["r"], mi @ claw, P13.OUTV["r"]), k_arm, grip=1.0)
    else:
        noob_meadow(E, t, shot)
        bpy.context.view_layer.update()
        claw0 = mi @ carry_pt(E, tl_, "r")
        P13.chain(E, "r", m, *P13.ik(P13.SHOULDER["r"], claw0.lerp(P13.REST["r"], ss(tl_ + 0.1, tl_ + 0.6, t)),
                                    P13.OUTV["r"]), k_arm, grip=1 - ss(tl_ - 0.05, tl_ + 0.2, t), sparks=False)
    # his glow: faint, fading after the catch
    E.nglow.location = N.root.matrix_world @ Vector((0, 0, 3.0))
    E.nglow.data.energy = 0.0 if shot in ("S7", "S8", "CR") else 160.0 * (1 - ss(tc - 0.5, tc + 1.5, t))
    noob_face_at(E, t, f_render)
    # ---- Steve
    if shot in ("S8", "CR"):
        S.holder.location = Vector((0, 0, -500))
    elif t < tg:
        steve_hang(E, t)
        tgt = P13.REST["l"]
        if t >= tg - 0.9:
            tgt = P13.REST["l"].lerp(mi @ E.steve_grab_hand, ss(tg - 0.9, tg - 0.05, t))
        P13.chain(E, "l", m, *P13.ik(P13.SHOULDER["l"], tgt, P13.OUTV["l"]), k_arm, grip=ss(tg - 0.1, tg, t))
    elif t < tl_:
        steve_carried(E, t)
        P13.chain(E, "l", m, *P13.ik(P13.SHOULDER["l"], mi @ carry_pt(E, t, "l"), P13.OUTV["l"]), k_arm, grip=1.0)
    else:
        steve_meadow(E, t, shot)
        claw0 = mi @ carry_pt(E, tl_, "l")
        P13.chain(E, "l", m, *P13.ik(P13.SHOULDER["l"], claw0.lerp(P13.REST["l"], ss(tl_ + 0.1, tl_ + 0.6, t)),
                                    P13.OUTV["l"]), k_arm, grip=1 - ss(tl_ - 0.05, tl_ + 0.2, t), sparks=False)
    steve_face(E, steve_face_at(E, t), E.mouth.get("steve", {}).get(f_render))
    exhaust(E, t, shot)
    duck(E, t, shot)


def F4_mix(a, b, k):
    import ep10_p6_fall as P6
    return P6._mix(a, b, k)


def noob_carry_pose(t):
    """Hanging from the collar: arms and legs trailing back in the wind, swinging, alive (not a plank)."""
    s = t - T["s2_catch"]
    w = 1 - ss(T["s3_land"] - 1.5, T["s3_land"] - 0.4, t)
    out = 1 - ss(T["s3"] + 0.1, T["s3"] + 1.0, t)              # still asleep: his head and arms hang; then he stirs
    return {"chest_lean": 6 + 8 * out + 4 * math.sin(s * 2.2), "head_nod": 8 + 24 * out + 6 * math.sin(s * 1.7),
            "head_tilt": 10 * out * math.sin(s * 1.9 + 0.5),
            "arm_sl": {"fwd": -20 * w + 34 * out + 14 * math.sin(s * 3.1), "out": 10 + 5 * math.sin(s * 2.3)},
            "arm_sr": {"fwd": -16 * w + 30 * out + 14 * math.sin(s * 3.1 + 1.0), "out": 10 + 5 * math.sin(s * 2.1 + 0.4)},
            "leg_sl": {"fwd": -18 * w + 18 * math.sin(s * 2.6), "out": 6},
            "leg_sr": {"fwd": -10 * w + 18 * math.sin(s * 2.6 + 1.9), "out": 6}}


def steve_hang(E, t):
    """Hanging from the stub's planks by both hands, his front 0.25 m off its face, facing +x; looking down over his
    shoulder at the Noob in horror; legs scrabbling; then his right hand up to Patch's wrist."""
    br = math.sin(2 * math.pi * t / 1.4)
    look = 1.0
    pz = json.loads(json.dumps(HANG_S))
    pz["head_turn"] = -58 * look + 4 * math.sin(t * 1.3)
    pz["head_nod"] = 34 - 30 * ss(T["s2"] + 0.4, T["s2"] + 1.4, t) * (1 - ss(T["s3"] - 0.6, T["s3"], t))
    pz["chest_lean"] = -3 + 1.5 * br
    pz["leg_sl"] = {"fwd": 10 + 12 * math.sin(t * 3.3), "out": 4}
    pz["leg_sr"] = {"fwd": -4 + 12 * math.sin(t * 3.3 + 2.0), "out": 4}
    tg = E.t_grab
    reach = ss(tg - 0.7, tg - 0.1, t)
    if reach > 0:                                             # his right hand off the planks, up to the wrist
        pz["arm_sl"] = {"fwd": lerp(172, 160, reach), "out": lerp(9, 30, reach), "elbow": lerp(14, 25, reach)}
        pz["head_turn"] = lerp(pz["head_turn"], -20, reach)
        pz["head_nod"] = lerp(pz["head_nod"], -25, reach)
    q = Quaternion((0, 0, 1), math.radians(STEVE_YAW_FACE + 0))
    hands = Vector((EDGE_X - 0.05, STUB_Y, DECK + 0.04))
    loc = hands - q @ E.hang_hands
    loc = loc + Vector((-0.18, 0, 0))                          # his front a little off the face
    steve_set(E, pz, loc, q)


def steve_carried(E, t):
    """Holding Patch's left wrist with his right hand (elbow bent ~25 deg), his left arm down; dangling, swinging."""
    tg, tl_ = E.t_grab, E.t_land
    s = t - tg
    pz = json.loads(json.dumps(CARRY_S))
    pz["leg_sl"] = {"fwd": 10 + 16 * math.sin(s * 2.4) * (1 - ss(tl_ - 0.9, tl_ - 0.2, t)), "out": 5}
    pz["leg_sr"] = {"fwd": -6 + 16 * math.sin(s * 2.4 + 1.7) * (1 - ss(tl_ - 0.9, tl_ - 0.2, t)), "out": 5}
    pz["arm_sr"] = {"fwd": 10 + 14 * math.sin(s * 2.0), "out": 14 + 6 * math.sin(s * 1.6), "elbow": 18}
    pz["head_nod"] = 4 - 10 * ss(tl_ - 1.2, tl_, t)
    pz["head_turn"] = 12 * math.sin(s * 0.9)
    pz = F4_mix(pz, STAND_S, ss(tl_ - 0.5, tl_, t))
    if t > tl_ - 0.5:
        pz["arm_sl"] = {"fwd": lerp(168, 150, ss(tl_ - 0.5, tl_, t)), "out": 8, "elbow": 25}
    pc, h, pit = patch_path(E, t)
    swing = 20.0 * math.exp(-s * 1.4) * math.cos(s * 4.2) + 10.0 * math.exp(-s * 0.4) * math.sin(s * 2.7 + 1.0)
    swing *= 1 - ss(tl_ - 0.7, tl_, t)
    # (he hangs by one hand: from facing the ledge, +90, he comes round the same way as Patch, a little behind him)
    hs_ = -270.0 + 270.0 * ss(tg + 0.05, tg + 1.75, t)
    q = Quaternion((0, 0, 1), math.radians(hs_)) @ Quaternion((1, 0, 0), math.radians(swing))
    hand = carry_pt(E, t, "l")
    loc = hand - q @ E.carry_hand
    lift = ss(tg, tg + 0.35, t)
    if lift < 1:
        qh = Quaternion((0, 0, 1), math.radians(STEVE_YAW_FACE))
        hang_loc = Vector((EDGE_X - 0.05, STUB_Y, DECK + 0.04)) - qh @ E.hang_hands + Vector((-0.18, 0, 0))
        loc = hang_loc.lerp(loc, lift)
        q = qh.slerp(q, lift)
        pz = F4_mix(dict(HANG_S, arm_sl={"fwd": 160, "out": 30, "elbow": 25}), pz, lift)
    steve_set(E, pz, loc, q)
    import ep10_p6_fall as P6
    for _ in range(2):                                        # his hand in the claw on every frame, whatever the pose does
        bpy.context.view_layer.update()
        loc = loc + (hand - P6._steve_hand(E.S, "sl"))
        steve_set(E, pz, loc, q)
    if t > tl_ - 0.35 and os.environ.get("F5_DEBUG"):
        print("LAND steve z", round(loc.z - E.land_s.z, 3), "t", round(t, 3), flush=True)


def steve_meadow(E, t, shot):
    """On the grass: landing, turning to the Noob over 10 frames; the reunion; the duck; sitting on the hill."""
    tl_ = E.t_land
    br = math.sin(2 * math.pi * t / 3.4)
    if t < T["s4"]:
        # down where he landed, the facing he had (the release keyed), then turning to the Noob over 10 frames
        h0 = E.h_land
        turn = ss(tl_ + 0.04, tl_ + 0.04 + 10 / FPS, t)
        yaw = h0 + wrap(STEVE_YAW_FACE - CHEAT - h0) * turn
        pant = math.sin(2 * math.pi * t / 0.8)
        absorb = math.exp(-((t - (tl_ + 0.1)) / 0.22) ** 2)
        pz = F4_mix(dict(STAND_S, chest_lean=8 + 3 * pant, head_nod=10), STAND_S, ss(tl_ + 0.5, T["s4"], t))
        pz["hips_drop"] = 0.14 * absorb
        loc = E.touch_s.lerp(E.land_s, ss(tl_ + 0.04, tl_ + 0.04 + 10 / FPS, t))
        k = ss(tl_, tl_ + 0.4, t)                             # his right arm comes down from Patch's wrist
        pz["arm_sl"] = {"fwd": lerp(150, pz["arm_sl"]["fwd"], k), "out": lerp(8, pz["arm_sl"]["out"], k), "elbow": lerp(25, pz["arm_sl"]["elbow"], k)}
        soft = ss(tl_, tl_ + 0.14, t)
        pz["chest_lean"], pz["head_nod"] = lerp(2, pz["chest_lean"], soft), lerp(2, pz["head_nod"], soft)
        loc.z += 0.07 * math.sin(math.pi * min(1.0, max(0.0, (t - tl_ - 0.04) * FPS / 10)))    # a little hop round: no foot swivels on the grass
        steve_set(E, pz, loc, Quaternion((0, 0, 1), math.radians(yaw)))
        return
    if t < T["s6"]:
        pz = json.loads(json.dumps(STAND_S))
        pz["chest_lean"] = 2 + 1.3 * br
        # 4B: a shaky laugh-sigh (shoulders), then "You JUMPED off a CLIFF.": a head shake, both hands up at it, a thumb
        # over his shoulder at the cliff
        sj, se = T["steve_jumped"], T["steve_jumped_end"]
        if sj - 0.8 <= t < T["noob_bridge"]:
            sigh = math.exp(-((t - (sj - 0.25)) / 0.22) ** 2)
            up_ = ss(sj + 0.05, sj + 0.45, t) * (1 - ss(se - 0.15, se + 0.5, t))         # hands up: "what were you..."
            pt = ss(sj + 1.0, sj + 1.35, t) * (1 - ss(se + 0.1, se + 0.6, t))              # back at the cliff
            talk = ss(sj, sj + 0.2, t) * (1 - ss(se, se + 0.3, t))
            hit = math.exp(-((t - sj - 0.5) / 0.13) ** 2) + math.exp(-((t - sj - 1.55) / 0.13) ** 2)
            pz["arm_sr"] = {"fwd": lerp(6, lerp(46, 30, pt), up_), "out": lerp(12, lerp(26, 62, pt), up_),
                            "elbow": lerp(16, lerp(78, 62, pt), up_)}
            pz["arm_sl"] = {"fwd": lerp(pz["arm_sl"]["fwd"], 44, up_ * (1 - 0.7 * pt)), "out": lerp(pz["arm_sl"]["out"], 24, up_ * (1 - 0.7 * pt)),
                            "elbow": lerp(pz["arm_sl"]["elbow"], 74, up_ * (1 - 0.7 * pt))}
            pz["chest_lean"] += 6 * sigh + 4 * talk * (1 - pt) + 3 * hit
            pz["head_nod"] = 2 - 7 * sigh + 5 * hit
            pz["head_turn"] = 9 * math.sin((t - sj) * 7.5) * ss(sj + 0.1, sj + 0.3, t) * (1 - ss(sj + 0.9, sj + 1.2, t)) - 9 * pt
            pz["head_tilt"] = 6 * pt + 2 * math.sin(t * 2.1)
        if t >= T["s5"]:                                      # watching the duck, then laughing
            laugh = ss(T["noob_duck"] + 0.2, T["noob_duck"] + 0.6, t)
            pz["head_nod"] = 8 * (1 - laugh) - 6 * laugh + 3 * laugh * math.sin(t * 9.0) * (t < T["patch_did"])
            pz["chest_lean"] = 2 + 3 * laugh * math.sin(t * 9.0) * (t < T["patch_did"])
            pz["head_turn"] = 10 * (1 - laugh)
        open_ = ss(T["s5_hug"] - 0.3, T["s5_hug"] + 0.4, t)
        steve_set(E, pz, E.spot_s, Quaternion((0, 0, 1), math.radians(STEVE_YAW_FACE - CHEAT - 35 * open_)))
        return
    # shot 6: sitting on the hill (a time cut), leaning back on his hands; looking at the valley, then at them
    sit_pose = {"hips_drop": 0.93, "chest_lean": -14, "arm_sl": {"fwd": -30, "out": 16, "elbow": 4},
                "arm_sr": {"fwd": -30, "out": 16, "elbow": 4},
                "leg_sl": {"fwd": 78, "out": 4}, "leg_sr": {"fwd": 66, "out": 6}}   # legs out in front: sitting
    lk = ss(T["steve_null"] - 0.05, T["steve_null"] + 0.75, t)   # on his question he turns to the Noob (at -x, his left)
    sit_pose["head_turn"] = 14 - 24 * ss(T["s6"] + 0.3, T["s6"] + 1.8, t) + 46 * lk    # (slowly along the valley first)
    sit_pose["head_nod"] = lerp(-6, 4, lk) + 1.2 * br
    sit_pose["chest_lean"] = -10 + 1.0 * br
    steve_set(E, sit_pose, E.sit_s, Quaternion((0, 0, 1), math.radians(SIT_YAW - 14)))   # cheated to the lens


S6C_HEAD = Vector((0.22, 0.13, 1.30))                       # his head over his seat, as he looks up
S6A_CAM = ((3.4, 3.6, 0.9), (-0.7, 0.0, 0.95), 28)      # the hill's first view: lens, target, mm
SIT_YAW = 180.0 - LOOK_AZ       # sitting on the hill, facing the lake


def noob_meadow(E, t, shot):
    tl_ = E.t_land
    br = math.sin(2 * math.pi * t / 3.1 + 0.7)
    if t < T["s4"]:
        h0 = E.h_land
        turn = ss(tl_ + 0.04, tl_ + 0.04 + 10 / FPS, t)
        yaw = h0 + wrap(NOOB_YAW_FACE + CHEAT - h0) * turn
        absorb = math.exp(-((t - (tl_ + 0.12)) / 0.22) ** 2)   # knees and hips take the touchdown
        pz = F4_mix(dict(STAND_N, chest_lean=10, head_nod=14), STAND_N, ss(tl_ + 0.5, T["s4"], t))
        pz["hips_drop"] = 0.16 * absorb
        soft = ss(tl_, tl_ + 0.14, t)
        pz["chest_lean"], pz["head_nod"] = lerp(3, pz["chest_lean"] + 8 * absorb, soft), lerp(6, pz["head_nod"], soft)
        loc = E.land_n.copy()
        loc.z += 0.07 * math.sin(math.pi * min(1.0, max(0.0, (t - tl_ - 0.04) * FPS / 10)))    # a little hop round: no foot swivels on the grass
        noob_set(E, pz, loc, Quaternion((0, 0, 1), math.radians(yaw)))
        return
    if t < T["s6"]:
        pz = json.loads(json.dumps(STAND_N))
        pz["chest_lean"] = 3 + 1.5 * br
        # 4A: he looks down at his hands, pats his chest twice, looks up at Steve. Every arm move is one eased curve
        # (the right arm used to drop in a single frame at "...So.")
        nb = T["noob_back"]
        if t < T["s5"]:
            hands = ss(T["s4"] + 0.2, T["s4"] + 0.65, t) * (1 - ss(nb - 0.1, nb + 0.3, t))
            body = ss(nb - 0.05, nb + 0.3, t) * (1 - ss(nb + 1.0, nb + 1.4, t))
            pat = math.exp(-((t - nb - 0.46) / 0.09) ** 2) + math.exp(-((t - nb - 0.84) / 0.09) ** 2)
            for a_, ph in (("arm_sl", 0.0), ("arm_sr", 1.1)):
                pz[a_] = {"fwd": lerp(4, 60, hands) + 5 * math.sin(t * 2.6 + ph) * hands + 10 * body,
                          "out": lerp(7, 4, hands) + body * (19 - 19 * min(1.0, pat))}
            dn = ss(T["s4"] + 0.1, T["s4"] + 0.5, t) * (1 - ss(nb + 0.95, nb + 1.4, t))
            pz["head_nod"] = lerp(2, 30, dn) + 5 * pat
            pz["chest_lean"] += 3 * pat
            pz["hips_drop"] = 0.035 * min(1.0, pat)
            # "I'm back?": a small bounce, both arms open in a shrug, his head cocked at it
            sh = ss(nb + 1.45, nb + 1.75, t) * (1 - ss(nb + 2.5, nb + 3.0, t))
            for a_ in ("arm_sl", "arm_sr"):
                pz[a_] = {"fwd": lerp(pz[a_]["fwd"], 30, sh), "out": lerp(pz[a_]["out"], 30, sh)}
            pz["head_tilt"] = 7 * sh + 2.0 * math.sin(t * 1.9)
            pz["head_nod"] -= 5 * math.exp(-((t - nb - 1.75) / 0.14) ** 2)
            # "...Technically," one arm up to make the point, his eyes on Steve; "a bridge": the cheeky tilt and a rock
            br_, be_ = T["noob_bridge"], T["noob_bridge_end"]
            pt = ss(br_ - 0.25, br_ + 0.4, t) * (1 - ss(be_ - 0.55, be_ + 0.25, t))
            pz["arm_sl"] = {"fwd": lerp(pz["arm_sl"]["fwd"], 152 + 7 * math.sin((t - br_) * 7.0), pt), "out": lerp(pz["arm_sl"]["out"], 16, pt)}
            tilt = ss(br_ + 0.9, br_ + 1.3, t) * (1 - ss(T["s5"] - 0.3, T["s5"] + 0.2, t))
            lean = ss(br_ - 0.2, br_ + 0.3, t) * (1 - ss(be_ + 0.1, be_ + 0.6, t))
            pz["head_tilt"] += -5 * lean * (1 - tilt) + (14 + 3.5 * math.sin((t - br_) * 5.2)) * tilt
            pz["head_nod"] += -4 * tilt + 3.5 * lean * math.sin((t - br_) * 6.4) * (t < be_)
            pz["chest_lean"] += 5 * lean
            pz["chest_side"] = 3.0 * tilt * math.sin((t - br_) * 5.2)
        # the duck: eyes on it; he crouches, scoops it up, hugs it
        nd = T["noob_duck"]
        if t >= T["s5"]:
            pz["head_nod"] = 14
            pz["head_turn"] = 26 * (1 - ss(nd - 1.0, nd - 0.6, t))
            bend = ss(nd - 1.0, nd - 0.35, t) * (1 - ss(nd - 0.1, nd + 0.55, t))
            hug = ss(nd - 0.1, nd + 0.6, t)
            hold = {"chest_lean": 4 - 3 * hug, "head_nod": 14 - 18 * hug,
                    "arm_sl": {"fwd": lerp(6, 40, hug), "out": lerp(8, -17, hug)},     # both arms in under it:
                    "arm_sr": {"fwd": lerp(6, 40, hug), "out": lerp(8, -17, hug)}}     # cradled, not glued
            pz = F4_mix(F4_mix(pz, hold, ss(nd - 0.6, nd, t)), PICKUP_N, bend)
            opn = ss(nd - 0.9, nd - 0.5, t) * (1 - ss(nd - 0.32, nd - 0.1, t))      # hands open round it, then close on it
            pz["arm_sl"]["out"] += 14 * opn
            pz["arm_sr"]["out"] += 14 * opn
            pz["hips_drop"] = pz.get("hips_drop", 0) + 0.05 * math.exp(-((t - nd - 0.42) / 0.12) ** 2)   # his weight comes back up, and settles
            if hug > 0.5:                                     # a squeeze (a little rock side to side; from nothing)
                pz["chest_side"] = 5 * ss(nd + 0.25, nd + 1.0, t) * math.sin((t - nd) * 6.0) * (1 - ss(T["patch_did"], T["patch_did"] + 0.5, t))
        open_ = ss(T["s5_hug"] - 0.3, T["s5_hug"] + 0.4, t)
        noob_set(E, pz, E.spot_n, Quaternion((0, 0, 1), math.radians(NOOB_YAW_FACE + CHEAT + 50 * open_)))
        return
    # shot 6: sitting beside Steve, the duck on his lap; looking at his hands, then the horizon
    hold = {"arm_sl": {"fwd": 52, "out": -12}, "arm_sr": {"fwd": 52, "out": -12}}
    down = ss(T["steve_null"] + 1.6, T["steve_null"] + 2.4, t) * (1 - ss(T["noob_void"] - 0.6, T["noob_void"], t))
    sit_n = {"hips_drop": 1.0, "chest_lean": 6 + 1.0 * br, "head_nod": lerp(-2, 22, down), "head_turn": -30 * lk_n(t),
             "leg_sl": {"fwd": 80}, "leg_sr": {"fwd": 80}, **hold}
    # on the hill he watches the duck, then looks up at the view (one slow move)
    sit_n["head_nod"] += 16 * (1 - ss(T["s6"] + 0.7, T["s6"] + 1.9, t))
    # his answer: down at the duck in his arms, then up to the horizon as he says it; a breath in, his shoulders drop
    nv, ne = T["noob_void"], T["noob_void_end"]
    if t >= nv - 0.5:
        dk = ss(nv - 0.5, nv, t) * (1 - ss(nv + 1.0, nv + 1.9, t))
        sag = ss(ne - 0.5, ne + 0.5, t)
        breath = math.sin(math.pi * min(1.0, max(0.0, (t - nv + 0.35) / 0.9)))
        sit_n["head_nod"] += 17 * dk - 4 * ss(nv + 1.0, nv + 1.9, t) + 6 * sag
        sit_n["head_tilt"] = 5 * ss(nv + 0.2, nv + 1.2, t) - 9 * ss(nv + 1.5, nv + 2.6, t)
        sit_n["head_turn"] += 12 * ss(nv + 1.0, nv + 1.9, t)
        sit_n["chest_lean"] += -5 * breath + 8 * sag
        sit_n["chest_side"] = 2.5 * math.sin((t - nv) * 1.7)
        for a_ in ("arm_sl", "arm_sr"):
            sit_n[a_] = {"fwd": 52 + 6 * breath - 5 * sag, "out": -12}
    noob_set(E, sit_n, E.sit_n, Quaternion((0, 0, 1), math.radians(SIT_YAW)))


def lk_n(t):
    """The Noob looking at Steve while Steve asks (then at his hands, then away)."""
    return ss(T["steve_null"] - 0.3, T["steve_null"] + 0.3, t) * (1 - ss(T["steve_null"] + 1.4, T["steve_null"] + 2.0, t))


def steve_face_at(E, t):
    import ep10_p6_fall as P6
    rest = {"both_to": 0.0, "both_tm": 0.0, "both_ti": 0.0, "both_ps": 0.75, "both_bm": 0.0, "bb_tilt": 0.0,
            "bb_squeeze": 0.0, "bb_raise": 0.0, "bb_arch": 0.0, "m_arch": 0.06, "m_tilt": 0.0, "m_w": 1.9, "m_o": 0.0}
    horror = {**rest, "both_to": -0.4, "both_tm": -0.4, "both_ti": -0.35, "both_ps": 0.35, "bb_tilt": -1.0,
              "bb_raise": 1.25, "bb_arch": 0.5, "m_arch": 0.4, "m_w": 1.5, "m_o": 0.35}
    relief = {**rest, "both_to": 0.1, "both_tm": 0.05, "both_ti": 0.05, "both_ps": 0.75, "bb_tilt": -0.4,
              "bb_raise": 0.5, "m_arch": -0.25, "m_w": 1.9, "m_o": 0.2}
    exasp = {**rest, "both_to": -0.15, "both_tm": -0.1, "both_ps": 0.72, "bb_tilt": -0.75, "bb_raise": 0.6, "bb_arch": 0.25,
             "m_arch": -0.32, "m_w": 1.9}                     # brows up (inner ends up), a crooked relieved smile
    laugh = {**rest, "both_to": 0.3, "both_tm": 0.3, "both_ti": 0.25, "both_ps": 0.8, "bb_tilt": -0.35,
             "bb_raise": 0.35, "m_arch": -0.6, "m_w": 2.05, "m_o": 0.25}
    calm = {**rest, "both_to": 0.15, "both_tm": 0.12, "both_ti": 0.1, "both_ps": 0.8, "bb_tilt": -0.2,
            "bb_raise": 0.1, "m_arch": -0.3, "m_w": 1.9}
    thought = {**rest, "both_to": 0.0, "both_ps": 0.75, "bb_tilt": 0.15, "bb_raise": 0.2, "bb_squeeze": 0.1,
               "m_arch": 0.02, "m_w": 1.75}
    f = dict(horror)
    f = P6._mixf(f, relief, ss(E.t_grab + 0.2, E.t_grab + 1.0, t))
    if t >= T["s4"]:
        f = P6._mixf(relief, exasp, ss(T["steve_jumped"] - 0.9, T["steve_jumped"] - 0.3, t))
        if t >= T["noob_bridge"]:
            f = P6._mixf(exasp, calm, ss(T["noob_bridge_end"], T["s5"], t))
        if t >= T["s5"]:
            f = P6._mixf(calm, laugh, ss(T["noob_duck"] + 0.2, T["noob_duck"] + 0.6, t))
            if t < T["patch_did"] + 0.4:                      # a real laugh: ha, ha, ha (his mouth and his lids with it)
                ha = max(0.0, math.sin((t - T["noob_duck"]) * 13.0)) * ss(T["noob_duck"] + 0.5, T["noob_duck"] + 0.8, t) * (1 - ss(T["patch_did"] - 0.2, T["patch_did"] + 0.4, t))
                f["m_o"] = f.get("m_o", 0.0) + 0.45 * ha
                f["both_ti"] = f.get("both_ti", 0.0) + 0.15 * ha
        if t >= T["s6"]:
            f = P6._mixf(calm, thought, ss(T["s6"] + 1.8, T["steve_null"], t))
            lk = ss(T["steve_null"] + 0.0, T["steve_null"] + 0.35, t)    # his eyes: the valley, then the Noob (never the lens)
            f["both_px"] = lerp(-0.55 if t >= T["s6b"] else 0.4, 0.85, lk)    # (each set-up: past the lens, at the valley)
            f["both_py"] = -0.05 * lk
    for tb in (-3.6, -1.2, 1.9, 4.6, E.t_grab + 1.4, T["s3_land"] + 0.6, T["s4"] + 1.2, T["steve_jumped"] - 0.2,
               T["steve_jumped"] + 0.95, T["steve_jumped_end"] + 0.1, T["noob_bridge"] + 1.3, T["s5"] + 1.0, T["patch_did"] + 1.1,
               T["s6"] + 1.3, T["s6"] + 2.75, T["steve_null_end"] + 1.0, T["noob_void"] + 1.4):
        if 0 <= t - tb < 3 / FPS:
            f["both_open"] = 0.05
    return f


def noob_face_at(E, t, f_render):
    """Asleep (eyes closed) while he falls; waking dazed in the carry; relieved; the bewildered half-smile, the
    cheeky ^ ^ grin; joy at the duck; quiet at the question. The mouth a soft smile while he talks (4/5's
    noob_face: no down-curved key)."""
    import ep10_p6_fall as P6
    from ep09_new import NF
    asleep = {"both_open": 0.0, "both_h": 1.5, "m_arch": -0.3, "m_w": 1.5, "m_o": 0.0}
    daze = {"both_h": 1.5, "both_ps": 0.95, "both_open": 0.95, "both_to": -0.2, "both_ti": 0.05, "m_arch": -0.05, "m_w": 1.45, "m_o": 0.1}
    relief = {"both_h": 1.55, "both_ps": 1.0, "both_open": 1.0, "both_to": 0.15, "both_tm": 0.1, "m_arch": -0.35,
              "m_w": 1.75, "m_o": 0.15}
    half = {"both_h": 1.6, "both_ps": 1.0, "both_open": 1.0, "both_to": -0.08, "both_ti": 0.08, "m_arch": -0.28, "m_w": 1.6}
    cheeky = {"both_h": 1.5, "both_ps": 1.0, "both_open": 0.0, "both_to": 0.35, "m_arch": -0.6, "m_w": 1.95}
    joy = dict(NF["happy"])
    joy.update({"both_ps": 1.0, "m_arch": -0.6})
    quiet = {"both_h": 1.55, "both_ps": 1.0, "both_open": 0.95, "both_to": -0.22, "both_tm": -0.06, "both_ti": 0.1,
             "m_arch": -0.04, "m_w": 1.3}
    f = dict(asleep)
    f = P6._mixf(f, daze, ss(T["s3"] + 0.2, T["s3"] + 1.0, t))
    f = P6._mixf(f, relief, ss(T["s3"] + 2.3, T["s3"] + 3.3, t))
    if t >= T["s4"]:
        f = P6._mixf(daze, half, ss(T["noob_back"] + 1.0, T["noob_back"] + 1.6, t))
        if t >= T["noob_bridge"] - 0.4:
            f = P6._mixf(half, cheeky, ss(T["noob_bridge"] + 0.95, T["noob_bridge"] + 1.2, t))    # ^ ^ on "a bridge"
        if t >= T["s5"]:
            f = P6._mixf(half, joy, ss(T["noob_duck"] - 0.9, T["noob_duck"] - 0.5, t))
        if t >= T["s6"]:
            f = P6._mixf(joy, quiet, ss(T["steve_null"] + 0.6, T["steve_null"] + 2.0, t))
    for kk in ("both_bo", "both_bm", "both_bi"):
        f[kk] = 0.0
    if T["s4"] <= t:
        for tb in (T["s4"] + 0.9, T["noob_back"] + 1.3, T["noob_back"] + 2.3, T["noob_bridge"] + 0.3, T["s5"] + 0.6, T["s6"] + 1.0,
                   T["noob_void_end"] + 0.25):
            if 0 <= t - tb < 3 / FPS and f.get("both_open", 1.0) > 0.5:
                f["both_open"] = 0.06
    if T["s4"] + 0.2 <= t < T["noob_back"] + 0.9:             # down at his own hands: real, whole
        f["both_py"] = -0.55
    if T["s5"] <= t < T["noob_duck"] - 0.5:                   # eyes on the duck
        f["both_px"] = 0.9
    if T["noob_void"] - 0.6 <= t < T["s7"]:                   # the question: solemn, soft (no smile, no frown)
        noob_face_quiet(E, f, E.mouth.get("noob", {}).get(f_render))
        return
    E.F4.noob_face(E, f, E.mouth.get("noob", {}).get(f_render))   # (4/5's mouth: never the frown shape)


def noob_face_quiet(E, face, mouth):
    """4/5's noob_face with the talking mouth kept small and level: a quiet, solemn delivery."""
    from faceplate import set_face, NOOB_EYES, NOOB_EYE_DEFAULTS, MOUTH_DEFAULTS, NOOB_MOUTH
    from ep09_new import talk
    from movie_finale2 import face_dict
    fn = face_dict(NOOB_EYE_DEFAULTS, NOOB_EYES, face, (MOUTH_DEFAULTS, NOOB_MOUTH))
    talk(fn, mouth)
    fn["m_arch"] = -0.09
    fn["m_up"] = min(fn.get("m_up", 0.7), 0.4)
    fn["m_r"] = max(fn.get("m_r", 0.3), 0.55)
    fn["m_w"] = min(fn.get("m_w", 1.5), 1.15)
    fn["m_o"] = 0.6 * fn.get("m_o", 0.0)
    fn["m_vee"] = 0.0
    set_face(E.N.face, fn)


def patch_hover(E, t):
    """After the landing: hovering between them, a little above; the proud float forward for "We did it"; above
    right on the hill."""
    if t < T["s6"]:
        c = 0.5 * (E.spot_s + E.spot_n) + Vector((0.0, 0.55, 2.05))
        fwd = ss(T["patch_did"] - 0.7, T["patch_did"] - 0.1, t)
        if t >= T["s4"]:                                      # (over the close-ups' frames; down again for the hug)
            c.z += 0.75 * (1 - ss(T["s5"] + 0.6, T["s5_hug"] - 0.1, t))
        c = c + Vector((0, -0.35 * fwd, 0.05 * math.sin(t * 2.6) + 0.06 * fwd * math.sin(t * 5.0)))
        return c, 0.0
    c = 0.5 * (E.sit_s + E.sit_n) + \
        hill(-1.5, -0.5, 2.0 + 0.5 * (T["s6c"] <= t < T["s7"])) + Vector((0, 0, 0.05 * math.sin(t * 2.2)))
    return c, SIT_YAW - 25.0


def exhaust(E, t, shot):
    """The vents flare from the bank (2.3 s) through the dive and the climb; a small puff after the landing."""
    on = ss(2.25, 2.5, t) * (1 - ss(E.t_land + 0.2, E.t_land + 0.6, t))
    puff = math.exp(-((t - (E.t_land + 1.2)) / 0.25) ** 2)
    level = max(on, 0.6 * puff)
    if shot in ("S7", "S8", "CR"):
        level = 0.0
    m = E.Pt.root.matrix_world
    down = m.to_3x3() @ Vector((0, 0, -1))
    vent = m @ Vector((0, 0, -0.24))
    E.exh_em.inputs["Strength"].default_value = 12.0
    for ob, ph, ox, oy, sz, sp_ in E.exhaust:
        k = (ph + t * 3.2 * sp_) % 1.0
        ob.hide_render = level < 0.02
        if ob.hide_render:
            continue
        side = m.to_3x3() @ Vector((ox, oy, 0))
        ob.location = vent + side * (1 + 0.8 * k) + down * (0.05 + 0.9 * k * level)
        s_ = sz * (1 - k) * level
        ob.scale = (s_, s_, s_ * 1.6)
    # the vent's own glow up with the thrust
    for o in E.Pt.col.objects:
        if o.name.endswith("_vent") and o.data and o.data.materials:
            b = o.data.materials[0].node_tree.nodes.get("Principled BSDF")
            if b is not None:
                b.inputs["Emission Strength"].default_value = 6.0 + 22.0 * level


def duck(E, t, shot):
    """Out from behind the flowers, waddling up to him; scooped up; hugged to his chest, beak up and away; on his lap."""
    import ep10_p6_fall as P6
    N = E.N
    vis = T["s5"] - 0.3 <= t and shot not in ("S8", "CR")
    E.duck.hide_render = not vis
    for ch in E.duck_parts:
        ch.hide_render = not vis
    if not vis:
        E.duck.location = (0, 0, -900)
        return
    nd = T["noob_duck"]
    grab = nd - 0.1
    d0, d1 = E.duck0, E.pick
    dv = (d1 - d0)
    dv.z = 0
    dv = dv.normalized()
    yaw_walk = math.atan2(dv.y, dv.x) + (0.0 if E.duck_len_axis == "x" else math.pi / 2)
    if t < grab:
        u = ss(T["s5"] + 0.35, nd - 0.55, t)                  # hidden behind the flowers first, then out
        wad = math.sin(t * 13.0) * (1 - ss(0.95, 1.0, u)) * (u > 0) * (u < 1)
        p = d0.lerp(d1, u)
        # (the meadow is level here: its height from the two measured ends; a ray per frame could land a block low)
        z, nm = None, ""
        p.z = lerp(E.duck0.z, E.spot_n.z, u) + E.duck_z0 + 0.02 * abs(wad)
        E.duck.location = p
        E.duck.rotation_quaternion = Quaternion((0, 0, 1), yaw_walk) @ Quaternion((1, 0, 0), math.radians(6 * wad))
        if os.environ.get("F5_DEBUG"):
            print("DUCK at", tuple(round(v, 2) for v in p), "ground", z, nm, flush=True)
        return
    if t < T["s6"]:
        bpy.context.view_layer.update()
        tq = N.torso.matrix_world.to_quaternion()
        chest = N.torso.matrix_world @ Vector((0, 0, 1.0))
        front = tq @ Vector((0, -1, 0))
        hl, hr = P6._noob_hand(N, "sl"), P6._noob_hand(N, "sr")
        # resting on his forearms where his hands meet, a little out from his chest (never inside it)
        held = 0.5 * (hl + hr) + Vector((0, 0, E.duck_h * 0.70)) + front * 0.13
        lift = ss(grab, nd + 0.75, t)
        # it goes up WITH his hands: its place between them at the grab eases into its place on his forearms
        stood = Vector((d1.x, d1.y, E.spot_n.z + E.duck_z0))
        off0 = stood - Vector((d1.x, d1.y, E.spot_n.z + E.pick_dz))    # (his hands at the grab, measured in prepare)
        p = 0.5 * (hl + hr) + off0.lerp(held - 0.5 * (hl + hr), ss(grab + 0.1, nd + 0.7, t))
        E.duck.location = p
        fyaw = math.atan2(front.y, front.x)
        qd = Quaternion((0, 0, 1), fyaw - 1.0 + (0.0 if E.duck_len_axis == "x" else math.pi / 2)) @ \
            Quaternion((1, 0, 0), math.radians(-12 * lift))      # beak the way it walked, a little to us: we see its face
        E.duck.rotation_quaternion = Quaternion((0, 0, 1), yaw_walk).slerp(qd, lift)
        return
    # on his lap on the hill
    bpy.context.view_layer.update()
    tq = N.torso.matrix_world.to_quaternion()
    front = tq @ Vector((0, -1, 0))
    lap = N.torso.matrix_world @ Vector((0, 0, 0.35)) + Vector(front.x, ) if False else \
        N.pelvis.matrix_world.translation + front * 0.42 + Vector((0, 0, 0.1))
    E.duck.location = lap
    fyaw = math.atan2(front.y, front.x)
    E.duck.rotation_quaternion = Quaternion((0, 0, 1), fyaw + 0.3 + (0.0 if E.duck_len_axis == "x" else math.pi / 2))


# ------------------------------------------------------------------ the void and Null
def void_place(E, t):
    X = E.X
    X.root.location = VOID_AT
    X.root.scale = (1.0,) * 3
    X.root.rotation_euler = (math.radians(6), 0, math.radians(0.8 * math.sin(t * 0.3)))
    for ob in X.root.children_recursive:
        if ob.type == "MESH" and ob is not X.head:
            ob.hide_render = True
    X.head.hide_render = False
    for o in (getattr(X, "orbit", None), getattr(X, "orbit2", None)):
        if o is not None:
            for ch in o.children_recursive:
                ch.hide_render = True
    E.X.glow.hide_render = True


def void_hide(E):
    for ob, *_ in E.void_bits:
        ob.hide_render = True
    for ob, *_ in E.bolts:
        ob.hide_render = True
    E.void_rim5.data.energy = 0.0
    E.void_fill5.data.energy = 0.0
    E.X.root.location = (0, 0, -3000.0)
    E.X.root.scale = (0.001,) * 3


# his face, drawn on the head's own front projection (the "null_smile" image: 31 x 38, 2 x 2 pixel cells)
EYES = ["..##....##..", "..##....##..", "..##....##..", "..##....##.."]
SMILE_WIDE = [".##########.", ".#~~~~~~~~#.", ".##~~~~~~##.", "..########..", "...######..."]


def null_face_px(state, rnd):
    """The drawing as a 38 x 31 mask: state = ("frown", open 0..1, shift -1..1) / ("glitch", k) / ("smile",)."""
    px = np.zeros((38, 31), np.float32)

    def cell(r, c, v=1.0):
        if 0 <= r < 14 and 0 <= c < 14:
            px[9 + 2 * r:11 + 2 * r, 3 + 2 * c:5 + 2 * c] = v

    kind = state[0]
    if kind == "glitch":
        for r, row in enumerate(EYES):
            for c, ch in enumerate(row):
                if ch == "#":
                    cell(r + rnd.choice((0, 0, 1)), c + rnd.choice((-1, 0, 1)))
        for _ in range(26):
            cell(rnd.randrange(4, 11), rnd.randrange(0, 12))
        for _ in range(3):                                   # torn rows
            r = rnd.randrange(9, 38)
            px[r] = np.roll(px[r], rnd.randrange(-6, 7))
        return px
    for r, row in enumerate(EYES):
        for c, ch in enumerate(row):
            if ch == "#":
                cell(r, c)
    if kind == "smile":
        for r, row in enumerate(SMILE_WIDE):
            for c, ch in enumerate(row):
                if ch == "#":
                    cell(6 + r, c)
        return px
    o, sh = state[1], int(state[2])
    # the frown: an arch, its corners down; open: a lower edge drops away from it (the mouth's dark inside between)
    top = [(5, c) for c in range(3, 9)] + [(6, 2), (6, 9), (7, 1), (7, 10), (8, 1), (8, 10)]
    for r, c in top:
        cell(r, c + sh)
    rows = int(round(2 * o))
    if rows > 0:
        for c in range(3, 9):
            cell(6 + rows, c + sh)
        for r in range(6, 6 + rows):
            cell(r, 2 + sh)
            cell(r, 9 + sh)
    return px


def null_face(E, t):
    """Per frame: the face redrawn (stepped: the mouth's opening follows the voice's envelope, quantised, and
    shudders a pixel sideways on stressed syllables), the face's glow flickering 2.5-5; the flip into the smile."""
    from null import null_smile
    m = bpy.data.materials["null_head"]
    nt = m.node_tree
    st = next(n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and n.image.name.startswith("null_smile"))
    im = st.image
    f = int(round(t * FPS))
    rnd = random.Random(f * 7919)
    flip = T["s8_flip"]                                       # the smile from the flip beat: 12 frames to the cut
    if t >= flip - 1e-6:
        state = ("smile",)
    elif t >= flip - 2 / FPS - 1e-6:                          # the 2 glitch frames just before it
        state = ("glitch", 1.0)
    else:
        env = 0.0
        mo = E.mouth.get("null", {}).get(f)
        if mo:
            env = min(1.0, mo.get("m_o", 0.0) * 1.6)
        step = round(env * 2) / 2                             # stepped (constant) opening
        sh = 0
        if env > 0.45 and f % 3 == 0:
            sh = rnd.choice((-1, 1))
        state = ("frown", step, sh)
    px = null_face_px(state, rnd)
    rgba = np.zeros((38, 31, 4), np.float32)
    rgba[..., :3] = px[..., None]                             # (all three: red alone mixed in at 21%, the checker through his eyes)
    rgba[..., 3] = 1.0
    im.pixels.foreach_set(rgba[::-1].ravel())
    im.update()
    on = ss(T["s8"] + 0.3, T["s8"] + 1.8, t)
    null_smile(on)
    up = m.get("upset")
    if up and up in nt.nodes:
        nt.nodes[up].inputs[0].default_value = 0.0
    es = None
    for n in nt.nodes:
        if n.type == "MATH" and n.operation == "MULTIPLY_ADD":
            es = n
    talking = any(T[k] <= t < T[k + "_end"] + 0.1 for k in ("null_fix", "null_back", "null_finish"))
    fl = 1.0
    if talking:
        fl = 0.55 + 0.45 * (rnd.random() > 0.35)
    if state[0] != "frown":
        fl = 1.3
    if es is not None:
        es.inputs[1].default_value = lerp(0.9, 2.2, fl)       # the face's whites
        es.inputs[2].default_value = 0.16 * ss(T["s8"] + 1.1, T["s8"] + 2.6, t) + (0.5 if state[0] != "frown" else 0.10 * max(0.0, fl - 0.5) * (t > T["null_fix"]))   # the checker barely glows: the side lights shape it
    return state


def void(E, t):
    void_place(E, t)
    X = E.X
    bpy.context.view_layer.update()
    hc, R = E.null_c, E.null_r
    cam = E.cam.matrix_world.translation if hasattr(E, "cam") else hc + Vector((0, -30, 0))
    ax = (hc - cam).normalized()
    state = null_face(E, t)
    # the cubes: drifting in depth, kept out of a sphere 1.35 R round his head and out of the lens-to-head cylinder
    for i, (ob, s, d, r0, ph, w) in enumerate(E.void_bits):
        p = hc + d * r0 + Vector((math.sin(t * 0.21 + ph), math.cos(t * 0.17 + ph), 0.5 * math.sin(t * 0.13 + ph))) * 2.2
        v = p - hc
        if v.length < 1.35 * R + s:
            p = hc + v.normalized() * (1.35 * R + s)
        rel = p - cam
        along = rel.dot(ax)
        if 0 < along < (hc - cam).length + R:
            perp = rel - ax * along
            lim = 1.25 * R + s
            if perp.length < lim:
                pn = perp.normalized() if perp.length > 1e-4 else Vector((1, 0, 0))
                p = cam + ax * along + pn * lim
        if i in (3, 11, 17, 29, 37):                           # close to the lens, out of focus: depth
            sx = -1 if i % 4 == 3 else 1
            v_ = (t * 0.05 + ph / 6.28) % 1.0
            p = cam + ax * (3.2 + 0.35 * (i % 5)) + Vector((sx * (1.35 + 0.1 * (i % 7)), 0, lerp(-1.3, 1.3, v_)))
        ob.location = p
        ob.rotation_euler = tuple(w * (t * 0.6 + ph))
        ob.scale = (s, s, s)
        ob.hide_render = False
    E.void_rim5.location = hc + Vector((-9.0, 1.5, 6.0))       # raking round him from behind on the left; a cold graze
    E.void_fill5.location = hc + Vector((9.5, -3.5, -5.0))     # low on the right: the middle of his face falls to dark
    rise = ss(T["s8"] + 1.1, T["s8"] + 2.6, t)                # his eyes first, alone in the dark; then the head round them
    E.void_rim5.data.energy = 7500.0 * rise
    E.void_fill5.data.energy = 1500.0 * rise
    # the cracks behind his eyes: flickering on stepped frames while he speaks (and on the flip)
    talking = any(T[k] <= t < T[k + "_end"] for k in ("null_fix", "null_back", "null_finish")) or t >= T["s8_flip"] - 2 / FPS
    f = int(round(t * FPS))
    rnd = random.Random(f * 31 + 5)
    mh = X.head.matrix_world
    eye = hc + Vector((0, 0, R * 0.25))
    for ob, side, dz, ph in E.bolts:
        lit = talking and rnd.random() < 0.45
        ob.hide_render = not lit
        ob.location = eye + Vector((side * R * 0.55, R * 0.35, R * dz * 0.6))
        ob.rotation_euler = (0, rnd.uniform(-0.4, 0.4), 0)
        z_ = R * rnd.uniform(0.2, 0.42)
        ob.scale = (z_, 1, z_ * rnd.uniform(0.7, 1.2))
    E.bolt_em.inputs["Strength"].default_value = rnd.choice((0.7, 1.3, 2.4, 3.6))     # never the same twice
    return state


# ------------------------------------------------------------------ per frame
def apply(E, t, shot=None):
    shot = shot or which(t)[0]
    prepare(E)
    plan(E)
    inside = shot == "S8"
    vm = E.void_world.mist_settings                          # (linear: an edge blends exactly)
    vm.start, vm.depth, vm.falloff = 15.0, 45.0, "LINEAR"
    E.sc.world = E.void_world if inside else E.morning_world
    E.W.sun.hide_render = inside
    E.I.void.hide_render = True
    E.fog.hide_render = True
    E.sc.cycles.blur_glossy = 0.0
    from world import set_sun
    if shot in ("S6A", "S6B", "S6C", "S7"):
        set_sun(E.W, SUN_GOLD[0], SUN_GOLD[1], 6.2, (1.0, 0.74, 0.45))
    else:
        set_sun(E.W, SUN[0], SUN[1], 5.5, (1.0, 0.88, 0.7))
    open_view(E, shot in ("S6A", "S6B", "S6C", "S7"))
    cast(E, t, shot)
    if inside:
        void(E, t)
    else:
        void_hide(E)
    crack(E, t, shot)
    flowers(E, t, shot)
    key6(E, t, shot)
    look = camera(E, t, shot)
    bpy.context.view_layer.update()
    petals(E, t, shot)
    ms = E.morning_world.mist_settings
    if not hasattr(E, "_mist0"):
        E._mist0 = (ms.start, ms.depth, ms.falloff)
    ms.start, ms.depth, ms.falloff = (12.0, 230.0, "LINEAR") if look.get("air") else E._mist0
    return look


def petals(E, t, shot):
    """Cherry petals drifting: round Patch at the ledge (shots 0-1), over the meadow (3B-6)."""
    if shot in ("S0A", "S0B", "S1"):
        c = Vector((1.5, -25.5, DECK + 0.2))
        span = 5.0
    elif shot in ("S3C", "S4", "S5A", "S5B", "S5C", "S6A", "S6B", "S6C", "S7"):
        c = E.clear if shot in ("S3C", "S4", "S5A", "S5B", "S5C") else 0.5 * (E.sit_s + E.sit_n)
        span = 9.0
    elif shot in ("S2A", "S2B"):                              # torn off the grove: rushing up past them as they fall
        c, tc = E.N.root.location + Vector((0.6, -0.8, 1.0)), T["s2_catch"]
        for i, (ob, p0, ph, sw, fall) in enumerate(E.petals):
            ob.hide_render = False
            z = (p0.z * 3.1 + (7.0 + 3.0 * (i % 3)) * (min(t, tc) + 0.25 * max(0.0, t - tc)) + ph) % 9.0 - 4.5
            ob.location = c + Vector((p0.x * 0.42 + 0.1 * math.sin(t * sw + ph), p0.y * 0.42, z))
            ob.rotation_euler = (t * sw * 5 + ph, t * sw * 4, ph)
            if (ob.location - E.cam.location).length < 1.6:
                ob.hide_render = True
        return
    else:
        for ob, *_ in E.petals:
            ob.hide_render = True
        return
    for i, (ob, p0, ph, sw, fall) in enumerate(E.petals):
        if shot in ("S0A", "S0B", "S1") and i % 2:
            ob.hide_render = True
            continue
        ob.hide_render = False
        x = p0.x * span / 9 + 0.6 * t + 0.4 * math.sin(t * sw + ph)
        x = (x + span) % (2 * span) - span
        z = p0.z - fall * t + 0.15 * math.sin(t * 1.7 + ph)
        z = z % 5.5 - (0.6 if shot in ("S0A", "S0B", "S1") else -0.2)
        ob.location = c + Vector((x, p0.y * span / 9, z))
        ob.rotation_euler = (t * sw * 2 + ph, t * sw * 1.3, ph)
        if (ob.location - E.cam.location).length < (3.0 if E.cam.data.lens > 45 else 2.5):
            ob.hide_render = True


def flowers(E, t, shot):
    vis = shot in ("S3C", "S4", "S5A", "S5B", "S5C")
    for ob in E.flower_parts:
        ob.hide_render = not vis


def crack(E, t, shot):
    on = shot == "S7"
    E.crack5.hide_render = not on
    E.crack_petal.hide_render = not on
    if not on:
        E.crack5.location = (0, 0, -900)
        E.crack_petal.location = (0, 0, -900)
        return
    p = E.crack_at
    E.crack5.location = p + Vector((0, 0, 0.012))
    E.crack5.rotation_euler = (0, 0, 0.6)
    op = ss(T["s8"] - 2.3, T["s8"] - 0.9, t)                  # a hairline the one petal hides, tearing open under the lens
    E.crack5.scale = (lerp(0.17, 1.15, op), lerp(0.10, 2.6, op ** 1.3), 1.0)
    # the petal lies on the crack, hiding most of it; it lifts off in the breeze as the lens comes down to it
    lift = ss(T["s8"] - 2.0, T["s8"] - 0.9, t)
    E.crack_petal.location = p + Vector((0.03 + 0.5 * lift, 0.02 + 0.3 * lift, 0.02 + 0.005 * math.sin(t * 3) + 0.4 * lift))
    E.crack_petal.rotation_euler = (0.15, 0.1, 1.1)
    E.crack_em.inputs["Strength"].default_value = 4.0 + 3.0 * (math.sin(t * 17.0) > 0.4)


# ------------------------------------------------------------------ cameras
def camera(E, t, shot):
    from movie_finale2 import set_cam
    from ep10_p2_omg import handheld
    import ep10_p6_fall as P6
    bpy.context.view_layer.update()
    S, N, Pt = E.S, E.N, E.Pt
    hs = P6._head(S.face, S.holder)
    hn = P6._head(N.face)
    pc = Pt.root.location.copy()
    name, t0, t1 = which(t)
    u = ss(t0, t1, t) if t1 < 1e8 else 0.0
    look = {"shot": shot}
    E.sc.render.motion_blur_shutter = 0.3
    if abs(t - (T["s2_catch"] + 0.1)) < 0.25:                 # the 6-frame whip: a short shutter (no yellow smear)
        E.sc.render.motion_blur_shutter = 0.1
    E.cam.data.clip_start = 0.02
    E.cam.data.clip_end = 6000
    E.cam.data.dof.use_dof = True
    if shot == "S0A":                                          # 28 mm: up the stub's cliff to Steve hanging
        k = ss(T["seam"], T["seam_b"], t)
        tgt = Vector((EDGE_X - 0.3, STUB_Y, DECK - 1.0))
        loc = tgt + Vector((-6.5 + 0.8 * k, -7.5 + 1.5 * k, lerp(-9.0, -1.2, k ** 0.9)))
        set_cam(E, loc, tgt + Vector((0, 0, lerp(-2.5, 0.0, k))), 28, 8.0, (tgt - loc).length,
                yaw=handheld(t, 0.04)[0])
        look["clean"] = True
        return look
    if shot == "S0B":                                          # 35 mm high over his shoulder: straight down at the Noob
        k = ss(T["seam_b"], T["s1"], t)
        nr = noob_fall_pos(t)
        loc = Vector((EDGE_X - 0.35, STUB_Y - 1.7, DECK + 3.4)) + Vector((-0.1 * k, 0.15 * k, -0.2 * k))
        feet = Vector((EDGE_X - 0.35, STUB_Y, DECK - 2.0))
        tgt = feet.lerp(nr, 0.5)
        set_cam(E, loc, tgt, 35, 11.0, (hs - loc).length, yaw=handheld(t, 0.05)[0], pitch=handheld(t, 0.05)[1])
        look["clean"] = True
        return look
    if shot == "S1":                                           # 36 mm: Patch over the drop, Steve behind him
        # from over the drop: Patch, and behind him the splintered ledge with Steve hanging from it; pushing in on him
        p0, k = Vector((1.75, -25.35, DECK + 0.75)), ss(0.0, 2.3, t)
        loc = Vector((-1.35, -28.5, DECK + 0.1)).lerp(p0 + Vector((-1.35, -1.55, -0.18)), 0.2 + 0.5 * k)
        tgt = (p0 + Vector((0.55, -0.35, -0.3))).lerp(pc + Vector((0, 0, 0.02)), k)
        if t > 2.3:                                            # he banks away down: the lens follows a little
            tgt = tgt.lerp(pc + Vector((0, 0, -0.2)), ss(2.3, 3.0, t))
        y1, p1, r1 = handheld(t, 0.05)
        set_cam(E, loc, tgt, 36, 2.8, (pc - loc).length, yaw=y1, pitch=p1)
        look["clean"] = True
        return look
    if shot == "S2A":                                          # 28 mm high follow-cam: past Steve, down into the valley
        k = ss(T["s2"], T["s2b"], t)
        # it opens over the ledge with Steve clinging in the frame as Patch dives straight past him, then follows
        follow = pc + Vector((1.2 - 0.3 * k, 1.9 - 0.5 * k, 2.4 - 0.3 * k))
        anchor = Vector((EDGE_X - 1.3, STUB_Y + 2.5, DECK + 2.3))
        g = ss(T["s2"] + 0.45, T["s2b"] - 0.1, t)
        loc = anchor.lerp(follow, g)
        tgt = pc.lerp(hs, 0.35).lerp(pc.lerp(hn, 0.08 + 0.12 * k), g)
        set_cam(E, loc, tgt, lerp(28, 31, k), 9.0, (pc - loc).length, yaw=handheld(t * 1.6, 0.2)[0], pitch=handheld(t * 1.6, 0.2)[1])
        look["clean"] = True
        return look
    if shot == "S2B":                                          # 35 mm side-tracking beside them
        mid = pc.lerp(N.root.location + Vector((0, 0, 1.2)), 0.5 if t < T["s2_catch"] else 0.62)
        k = ss(T["s2b"], T["s3"], t)
        sw = 1 - ss(T["s2b"], T["s2_catch"] - 0.4, t)            # the lens comes round and down with them: a chase
        side = rz(-19 + 62 * sw - 14 * ss(T["s2_catch"] + 0.4, T["s3"], t)) @ Vector((0.0, -1.0, 0.0))
        tc, hit = T["s2_catch"], math.exp(-max(0.0, t - T["s2_catch"]) * 3.0) * (t >= T["s2_catch"])
        loc = mid + side * (lerp(4.3, 6.4, k) + 2.0 * ss(tc - 1.0, tc - 0.6, t) * (1 - ss(tc - 0.3, tc + 0.05, t)) - 0.7 * ss(tc - 0.3, tc, t) * (1 - ss(tc + 0.9, tc + 2.0, t))) \
            + Vector((0, 0, lerp(1.3 + 1.9 * sw, -0.9, ss(tc - 0.6, tc + 1.4, t))))
        y1, p1, r1 = handheld(t * 2.2, 0.35 * (1 - ss(tc + 0.4, tc + 1.4, t)) + 0.05)   # the air shakes the lens
        set_cam(E, loc, mid, 32, 4.0, (mid - loc).length, yaw=y1, pitch=p1 + 1.6 * hit * math.sin(t * 40.0),
                roll=r1 + 3.0 * math.sin(t * 0.9))
        E.sc.render.motion_blur_shutter = max(E.sc.render.motion_blur_shutter, 0.45 if t < tc - 0.2 else 0.1)
        look["clean"] = True
        return look
    if shot == "S3A":                                          # 32 mm low at the stub: Patch rockets up past it
        k = ss(T["s3"], T["s3"] + 1.9, t)
        loc = Vector((EDGE_X - 4.9, STUB_Y + 4.6, DECK - 5.8))        # beside the stub, low: they rise past it and
        follow = ss(E.t_grab + 0.2, T["s3"] + 1.7, t)                 # fly away out of the chasm's mouth (-y)
        tgt = Vector((EDGE_X - 0.6, STUB_Y, DECK - 1.2)).lerp(pc + Vector((0, 0, -0.6)), lerp(0.45, 0.9, follow))
        set_cam(E, loc, tgt, 32, 8.0, (tgt - loc).length, yaw=handheld(t, 0.05)[0])
        look["clean"] = True
        return look
    if shot == "S3B":                                          # 30 mm in front of them, flying backwards: their faces,
        k = ss(T["s3b"], T["s3c"] + 0.3, t)                    # the chasm and the islands falling away behind
        c = pc + Vector((0, 0, -0.95))
        # (it swings round with their turn: Steve stays on the left, the Noob on the right, from the cut before to the landing)
        loc = c + rz(s3b_swing(t)) @ Vector((-2.3 + 1.7 * k, -5.7 + 0.5 * k, 0.4 - 0.6 * k))
        set_cam(E, loc, c + Vector((0.05, 0, -0.42)), 30, 5.6, (c - loc).length, yaw=handheld(t * 1.4, 0.12)[0],
                pitch=handheld(t * 1.4, 0.12)[1], roll=2.0 * math.sin(t * 1.1))
        look["clean"] = look["air"] = True
        look.update({"sun_at": (1.15, -0.25), "sun_k": 0.30, "sun_gain": 1.04})
        return look
    if shot == "S3C":                                          # 30 mm from the grass: they come down out of the sky
        c = E.clear + Vector((0, 0, 1.15))
        k = ss(T["s3c"], T["s3_land"], t)
        loc = E.clear + Vector((1.9, -6.6 + 0.5 * ss(T["s3_land"], T["s4"], t), 0.62))
        tgt = c.lerp(pc + Vector((0, 0, -0.9)), 1 - ss(T["s3_land"] - 0.9, T["s3_land"] + 0.2, t))
        set_cam(E, loc, tgt, lerp(30, 34, k), 5.6, (tgt - loc).length, yaw=handheld(t, 0.05)[0], pitch=handheld(t, 0.05)[1])
        look["clean"] = True
        return look
    if shot == "S4":
        part = s4_part(t)
        if part in ("4A", "4A2"):                              # 55 mm on the Noob, Steve's shoulder soft at the edge
            loc = hn + Vector((-1.9, -1.55, -0.05))
            low = 1 - ss(T["noob_back"] - 0.2, T["noob_back"] + 1.2, t) if part == "4A" else 0.0
            tgt = hn + Vector((0.12, 0.0, -0.12 - 0.10 * low))
            set_cam(E, loc, tgt, lerp(52, 42, low), 2.4, (hn - loc).length, yaw=handheld(t, 0.04)[0], pitch=handheld(t, 0.04)[1])
        else:                                                  # 55 mm on Steve
            loc = hs + Vector((1.55, -2.05, -0.05))
            tgt = hs + Vector((-0.05, 0.12, -0.15))
            set_cam(E, loc, tgt, 55, 2.4, (hs - loc).length, yaw=handheld(t, 0.04)[0], pitch=handheld(t, 0.04)[1])
        look["clean"] = True
        return look
    if shot == "S5A":                                          # 35 mm low in the grass: the duck comes out
        dk = E.duck.location.copy()
        loc = E.duck0 + Vector((-1.6, -2.2, 0.0))
        gz, _ = E.ground(loc.x, loc.y)                        # the lens 0.32 m over the grass under it, never in it
        loc.z = max(gz if gz is not None else loc.z, E.duck0.z) + 0.32
        tgt = dk.lerp(E.spot_n + Vector((0, 0, 1.0)), 0.14) + Vector((0, 0, 0.12))
        set_cam(E, loc, tgt, 40, 3.2, (dk - loc).length, yaw=handheld(t, 0.03)[0])
        look["clean"] = True
        return look
    if shot == "S5B":                                          # 45 mm: he scoops it up; his whole joy
        c = E.spot_n + Vector((0.0, 0.0, 1.35))
        loc = c + Vector((-0.65, -3.9 + 0.35 * u, -0.05))
        set_cam(E, loc, c + Vector((-0.68, 0, lerp(-0.47, -0.12, ss(T["noob_duck"] + 0.1, T["noob_duck"] + 0.9, t)))), 33, 2.8,
                (hn - loc).length, yaw=handheld(t, 0.04)[0], pitch=handheld(t, 0.04)[1])
        look["clean"] = True
        return look
    if shot == "S5C":                                          # 34 mm three-shot: Steve left, the Noob centre-right
        m0 = 0.5 * (E.spot_s + E.spot_n) + Vector((0.15, 0, 1.25))
        loc = m0 + Vector((0.2, -5.0 + 0.9 * u, 0.1))
        set_cam(E, loc, m0 + Vector((0.12, 0, 0.12)), 34, 4.0, (m0 - loc).length, yaw=handheld(t, 0.03)[0])
        look["clean"] = True
        return look
    if shot == "S6A":                                          # 28 mm, three-quarter front: their faces in the gold light
        m0 = 0.5 * (E.sit_s + E.sit_n)
        loc = m0 + hill(*S6A_CAM[0]) + hill(-0.35 * u, -0.1 * u, 0.12 * u)
        set_cam(E, loc, m0 + hill(*S6A_CAM[1]), S6A_CAM[2], 8.0, (m0 - loc).length, yaw=handheld(t, 0.02)[0])
        look["clean"] = look["golden"] = look["air"] = True    # (the low sun is off to their right)
        look.update({"sun_at": (1.0, -0.2), "sun_k": 0.70, "sun_gain": 1.07})
        return look
    if shot == "S6B":                                          # 38 mm two-shot, the low sun on their faces
        m0 = 0.5 * (E.sit_s + E.sit_n) + Vector((0, 0, 0.75))
        loc = m0 + hill(1.2 - 0.25 * u, 4.6 - 0.5 * u, -0.05)
        set_cam(E, loc, m0 + hill(-0.1, 0, 0.35), 38, 3.2, (m0 - loc).length, yaw=handheld(t, 0.02)[0])
        look["clean"] = look["golden"] = look["air"] = True    # (the same evening as the wide)
        look.update({"sun_at": (1.0, -0.2), "sun_k": 0.70, "sun_gain": 1.05})
        return look
    if shot == "S6C":                                          # 50 mm on the Noob, Steve listening behind him
        if os.environ.get("F5_DEBUG"):
            print("S6C head", round(t, 2), [round(v, 3) for v in (hn - E.sit_n)], flush=True)
        h0 = E.sit_n + S6C_HEAD                                # (a fixed point: following his head dipped onto the duck)
        loc = h0 + hill(-0.75, 2.5 - 0.15 * u, 0.02)
        set_cam(E, loc, h0 + hill(0.5, 0, -0.35), 33, 2.4, (hn - loc).length, yaw=handheld(t, 0.02)[0])
        look["clean"] = look["golden"] = look["air"] = True
        look.update({"sun_at": (1.0, -0.2), "sun_k": 0.70, "sun_gain": 1.05})
        return look
    if shot == "S7":                                           # the crane down by them, into the crack, the void
        p = E.crack_at
        trio = 0.5 * (E.sit_s + E.sit_n) + Vector((0, 0, 0.8))
        k = ss(T["s7"], T["s8"] - 0.7, t)
        tilt = ss(T["s7"] + 0.2, T["s7"] + 2.0, t)
        start = p + hill(0.85, 3.0, 1.1)                  # in front of them (the S6 side), at their eye level
        end = p + hill(0.0, 0.012, 0.055)                    # just over the petal, looking straight down
        loc = start.lerp(end, k ** 1.25)
        tgt = trio.lerp(p + Vector((0.0, 0.0, -0.02)), tilt)
        lens = lerp(35, 40, k)
        set_cam(E, loc, tgt, lens, 6.0, max(0.05, (p - loc).length), yaw=handheld(t, 0.012)[0])
        look["descend"] = ss(T["s8"] - 1.2, T["s8"] - 0.7, t)
        look["clean"] = True
        look["golden"] = True
        ev = 1 - ss(T["s7"] + 0.5, T["s7"] + 1.5, t)           # (the evening air, until only the grass is in frame)
        if ev > 0:
            look["air"] = True
            look.update({"sun_at": (1.0, -0.2), "sun_k": 0.70 * ev, "sun_gain": 1 + 0.05 * ev})
        return look
    if shot == "S8":                                           # 45 mm dead-centred slow push-in on Null's head
        hc = E.null_c
        k = ss(T["s8"], T["s8_flip"], t)
        d = lerp(17.0, 11.6, k ** 0.85)
        loc = hc + Vector((0.0, -d, 0.6 + 0.4 * (1 - k)))
        set_cam(E, loc, hc + Vector((0, 0, -0.12)), 45, 8.0, d, yaw=handheld(t, 0.012)[0])
        look["void"] = True
        look["emerge"] = 1 - ss(T["s8"], T["s8"] + 1.3, t)
        return look
    look["black"] = True
    return look


# ------------------------------------------------------------------ the look
CREDITS = [("TWO WORLDS, ONE GLITCH", "title"), ("", "gap"), ("a fan animation", "small"), ("", "gap"),
           ("STEVE", "head"), ("THE NOOB", "head"), ("PATCH", "head"), ("NULL", "head"), ("", "gap"),
           ("Voices: AI (Gemini), directed by @GLITCHBOUND2469", "small"),
           ("Animated in Blender", "small"), ("Steve rig: EpicPiggy_1401356 (BlendSwap, CC-BY), reworked", "small"),
           ("Block textures: the MCprep default pack", "small"), ("", "gap"),
           ("Minecraft and Roblox are trademarks of their owners.", "tiny"),
           ("This fan film is not affiliated with or endorsed by them.", "tiny"), ("", "gap"),
           ("Thank you for watching.", "small"), ("@GLITCHBOUND2469", "head")]


def credits_frame(path, t, w, h):
    from PIL import Image, ImageDraw, ImageFont
    sys.path.insert(0, os.path.join(HERE, ".."))
    import assemble as A
    im = Image.new("RGB", (w, h), (0, 0, 0))
    if t >= T["credits"] + 1.0:
        d = ImageDraw.Draw(im)
        sc_ = h / 1080
        fonts = {"title": ImageFont.truetype(A.FONT, int(86 * sc_)), "head": ImageFont.truetype(A.FONT, int(54 * sc_)),
                 "small": ImageFont.truetype(A.FONT, int(36 * sc_)), "tiny": ImageFont.truetype(A.FONT, int(28 * sc_))}
        step = {"title": 120, "head": 78, "small": 58, "tiny": 44, "gap": 60}
        total = sum(step[k] for _, k in CREDITS) * sc_
        dur = T["end"] - (T["credits"] + 1.0) - 1.2
        k = min(1.0, (t - T["credits"] - 1.0) / dur)
        y = h + 20 * sc_ - k * (total + h * 0.62)
        for text, kind in CREDITS:
            if kind != "gap" and -100 < y < h + 100:
                f = fonts[kind]
                tw = d.textlength(text, font=f)
                col = (255, 255, 255) if kind in ("title", "head") else (200, 200, 210)
                d.text(((w - tw) / 2, y), text, font=f, fill=col)
            y += step[kind] * sc_
        fade = min(1.0, (t - T["credits"] - 1.0) / 0.6, max(0.0, (T["end"] + 0.4 - t) / 0.8))
        if fade < 1:
            im = Image.eval(im, lambda v, f_=fade: int(v * f_))
    im.save(path)


def sun_air(im, mist_path, look, t):
    """The far air lit by the low sun: warm haze that thickens toward it, and soft shafts fanning from it, both only as
    strong as the distance (the mist pass), so nothing near is veiled. look["sun_at"]: where the sun is in the picture
    (0..1 from the left / the top; outside the frame here), look["sun_k"]: how much."""
    from PIL import Image
    if not (mist_path and os.path.exists(mist_path)):
        return im
    d = np.asarray(Image.open(mist_path).resize(im.size, Image.BILINEAR), np.float32)
    d = d[..., 0] if d.ndim == 3 else d
    d = np.clip(d / (65535.0 if d.max() > 255 else 255.0), 0, 1)
    a = np.asarray(im, np.float32) / 255.0 * look.get("sun_gain", 1.0)
    h, w = d.shape
    sx, sy = look["sun_at"]
    x, y = np.meshgrid((np.arange(w) + 0.5) / w - sx, ((np.arange(h) + 0.5) / h - sy) * h / w)
    r_ = np.sqrt(x * x + y * y)
    near = np.exp(-r_ / 0.75)                                  # nearer the sun: brighter, more golden
    col = np.array((1.0, 0.86, 0.62), np.float32) * near[..., None] + np.array((0.86, 0.80, 0.80), np.float32) * (1 - near[..., None])
    k = np.clip(look["sun_k"] * d * (0.55 + 1.1 * near), 0, 0.82)[..., None]
    a = a * (1 - k) + col * k
    th = np.arctan2(y, x)
    ray = 0.5 + 0.28 * np.sin(23 * th + 0.25 * t) + 0.22 * np.sin(41 * th - 0.18 * t + 1.3)
    ray = np.clip((ray - 0.45) / 0.55, 0, 1) ** 1.5 * np.exp(-r_ / 0.6) * np.sqrt(d)
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - 0.42 * ray[..., None] * np.array((1.0, 0.84, 0.55), np.float32))
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def air(im, mist_path, most):
    """The far air glows (golden hour), the valley in layers. The mist pass itself is the amount (apply() sets its start
    and depth for these shots), so an edge between near and far blends exactly: no pale rings round the grass."""
    from PIL import Image
    if not (mist_path and os.path.exists(mist_path)):
        return im
    d = np.asarray(Image.open(mist_path).resize(im.size, Image.BILINEAR), np.float32)
    d = d[..., 0] if d.ndim == 3 else d
    d = d / (65535.0 if d.max() > 255 else 255.0)
    a = np.asarray(im, np.float32) / 255.0
    yy = np.linspace(0, 1, a.shape[0])[:, None, None]
    col = np.array((186, 186, 226), np.float32) / 255 * (1 - yy) + np.array((255, 214, 178), np.float32) / 255 * yy
    k = (most * d)[..., None]
    return Image.fromarray((np.clip(a * (1 - k) + col * k, 0, 1) * 255).astype(np.uint8))


def abyss(im, mist_path, look):
    """The void's fog: far pieces sink into violet; a slow glow hangs behind his head (his shape stands against it); the
    corners close in."""
    from PIL import Image
    a = np.asarray(im, np.float32) / 255.0
    h, w = a.shape[:2]
    d = np.ones((h, w), np.float32)
    if mist_path and os.path.exists(mist_path):
        d = np.asarray(Image.open(mist_path).resize(im.size, Image.BILINEAR), np.float32)
        d = d[..., 0] if d.ndim == 3 else d
        d = d / (65535.0 if d.max() > 255 else 255.0)
    x, y = np.meshgrid((np.arange(w) + 0.5) / w - 0.5, (np.arange(h) + 0.5) / h - 0.48)
    r2 = (x * w / h) ** 2 + (y * 1.05) ** 2
    t = look.get("t", 0.0)
    swirl = 0.5 + 0.5 * np.sin(7 * x + 3.1 * np.sin(5 * y + 0.35 * t) + 0.4 * t) * np.cos(6 * y - 2.2 * np.sin(4 * x - 0.3 * t))
    glow = np.exp(-r2 / 0.30) * (0.72 + 0.28 * swirl) + 0.10 * swirl
    fog = np.array((0.36, 0.075, 0.55), np.float32) * glow[..., None]
    k = (0.85 * d)[..., None]
    a = a * (1 - k) + (fog + np.array((0.035, 0.012, 0.06), np.float32)) * k
    a *= (1 - 0.62 * np.clip((r2 - 0.28) / 0.75, 0, 1))[..., None]
    rng = np.random.default_rng(int(t * 24) + 1)              # (a breath of grain: the fog never bands)
    a += rng.normal(0, 0.006, a.shape).astype(np.float32) * k
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


_FALL = None


def fall_bits(a, t):
    """Falling through the crack: broken violet pixels rush past the lens out of the dark, and slow to a drift as Null's
    eyes light (the picture as 0..1 floats in, the same out). It fills what was 2 s of flat purple."""
    from PIL import Image, ImageDraw
    global _FALL
    t0, t1 = T["s8"] - 1.15, T["s8"] + 2.1
    amt = ss(t0, t0 + 0.45, t) * (1 - ss(T["s8"] + 1.2, t1, t))
    if amt < 0.004:
        return a
    if _FALL is None:
        rnd = random.Random(515)
        _FALL = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(0.10, 1.0) ** 0.7, rnd.random(), rnd.uniform(0.004, 0.012),
                  rnd.choice(((0.62, 0.16, 0.95), (0.95, 0.25, 0.95), (0.35, 0.10, 0.62), (0.22, 0.07, 0.42)))) for _ in range(110)]

    def travelled(x):                                          # the fall's speed eased out (its integral)
        n, tot = 24, 0.0
        for i in range(n):
            u = t0 + (x - t0) * (i + 0.5) / n
            tot += lerp(0.95, 0.07, ss(T["s8"] - 0.5, T["s8"] + 1.3, u)) * (x - t0) / n
        return tot
    h, w = a.shape[:2]
    out = np.zeros((h, w, 3), np.float32)
    subs = 12
    clear = 1 - ss(T["s8"] - 0.1, T["s8"] + 0.6, t)            # none crosses his face once he is there
    for j in range(subs):                                      # (half a frame of shutter, as streaks)
        go = travelled(t + 0.5 * j / subs / FPS)
        im = Image.new("RGB", (w, h))
        d = ImageDraw.Draw(im)
        for ang, rad, ph, sz, col in _FALL:
            z = 1.0 - (ph + go) % 1.0                         # 1 far .. 0 at the lens
            if z < 0.05:
                continue
            q = 0.16 * rad / z
            x, y = w * 0.5 + math.cos(ang) * q * w, h * 0.5 + math.sin(ang) * q * w
            s_ = sz * 0.28 / z * w
            lit = min(1.0, (1 - z) * 2.2) * min(1.0, (z - 0.05) * 8)
            if ((x / w - 0.5) / 0.20) ** 2 + ((y / h - 0.5) / 0.43) ** 2 < 1:
                lit *= clear
            c = tuple(int(255 * v * lit) for v in col)
            d.rectangle((x - s_, y - s_, x + s_, y + s_), fill=c)
        out += np.asarray(im, np.float32) / 255.0 / subs
    return 1 - (1 - a) * (1 - 0.8 * amt * out)


def finish(E, path, mist_path, look, t):
    from PIL import Image
    F3 = E.F4.F3 if hasattr(E.F4, "F3") else None
    shot = look.get("shot")
    look["t"] = t
    if os.environ.get("F5_RAW"):
        return
    if mist_path and os.path.exists(mist_path) and F3 is not None and not look.get("air") and not look.get("void"):
        F3.smooth_mist(mist_path)
    import grade as G
    import assemble
    im = Image.open(path).convert("RGB")
    assemble.W, assemble.H = im.size
    if look.get("void"):
        im = abyss(im, mist_path, look)
        assemble.grade(im, {"saturation": 1.1, "glow": 0.55, "threshold": 0.7, "tint": [1.02, 0.94, 1.06]}, 0, 0, None)
    elif look.get("golden"):
        if look.get("air"):
            im = sun_air(im, mist_path, look, t)
        assemble.grade(im, {"saturation": 1.14, "glow": 0.5, "threshold": 0.76, "tint": [1.08, 1.0, 0.87]}, 0, 0, None)
    else:                                                      # the reborn world: no haze, no vignette
        if look.get("air"):
            im = sun_air(im, mist_path, look, t)
        assemble.grade(im, {"saturation": 1.1, "glow": 0.42, "threshold": 0.8, "tint": [1.02, 1.0, 0.98]}, 0, 0, None)
    a = np.asarray(im, np.float32) / 255.0
    void_col = np.array([0.12, 0.035, 0.2], np.float32)       # dark purple, visibly violet (not black)
    if look.get("descend"):                                    # into the dark purple emptiness
        k = look["descend"]
        a = a * (1 - k) + void_col[None, None, :] * k
    if look.get("emerge") is not None and look.get("void"):    # out of the blackness
        k = look["emerge"]
        a = a * (1 - k) + void_col[None, None, :] * k
    if shot in ("S7", "S8"):
        a = fall_bits(np.clip(a, 0, 1), t)
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(path)


# ------------------------------------------------------------------ main
def align(tl):
    b = tl.get("beats", {})
    for k in ("s1", "s2", "s2_catch", "s3", "s3_land", "s4", "s5", "s5_hug", "s6", "s7", "s8", "s8_flip", "credits",
              "end"):
        if k in b:
            T[k] = b[k][0]
    for ln in tl.get("lines", []):
        n = ln["name"]
        if n in T:
            T[n] = ln["start"]
            T[n + "_end"] = ln["end"]
    if b:
        T["length"] = tl["length"]
    T["s2b"] = T["s2"] + 1.3
    T["s6b"] = T["s6"] + 2.2                     # the view first, then their faces
    T["s6c"] = T["steve_null_end"] + 0.35        # his answer: closer
    T["s3c"] = T["s3"] + 3.8                    # over the valley from behind them; then from the grass as they land
    T["s5c"] = T["patch_did"] - 0.75             # the hug close; then all three
    T["s3b"] = T["s3"] + 1.7                     # 3A: the grab, Steve round to the lens; cut before the Noob passes behind him


def setup_after_prepare(E):
    """The hill spots and the crack (from measurements)."""
    E.sit_s = E.hill + hill(0.8, 0.0)              # 1.6 m apart: his arms and the duck clear of Steve
    E.sit_n = E.hill + hill(-0.8, 0.05)
    for nm in ("sit_s", "sit_n"):
        p = getattr(E, nm)
        z, _ = E.ground(p.x, p.y)
        if z is not None:
            p.z = z
    # his legs down on the grass: they floated above it (the lowest point of his sitting pose, measured)
    E.t_land = getattr(E, "t_land", T["s3_land"])
    noob_meadow(E, T["s6"] + 2.6, "S6B")
    bpy.context.view_layer.update()
    zs = [(o.matrix_world @ Vector(v)).z for o in E.N.root.children_recursive if o.type == "MESH" and not o.hide_render
          for v in o.bound_box]
    gap = min(zs) - E.sit_n.z if zs else 0.0
    print("SIT noob gap", round(gap, 3), flush=True)
    E.sit_n.z -= min(0.6, max(-0.3, gap)) + 0.02
    # the flowers: between shot 5A's low lens and the duck's start, the duck hidden behind them at 25.0
    cam5a = E.duck0 + Vector((-1.6, -2.2, 0.0))
    fl = E.duck0 + (cam5a - E.duck0).normalized() * 0.55
    z, _ = E.ground(fl.x, fl.y)
    E.flowers.location = Vector((fl.x, fl.y, z if z is not None else E.duck0.z))
    E.crack_at = 0.5 * (E.sit_s + E.sit_n) + hill(0.0, 1.4)
    z, _ = E.ground(E.crack_at.x, E.crack_at.y)
    if z is not None:
        E.crack_at.z = z


def open_scene(tl, a):
    E = build(tl, a.tex_dir, a.assets, a.res, a.samples)
    E.mouth = {}
    if os.path.exists(a.voice):
        from ep09_new import _lipsync
        E.mouth = _lipsync(tl, a.voice)
    if not hasattr(E, "lib"):
        E.lib = json.load(open(os.path.join(HERE, "poses_lib.json")))
    prepare(E)
    setup_after_prepare(E)
    plan(E)
    return E


def render_frames(E, out, items):
    """items: [(frame number written, chapter time t)]."""
    sc = E.sc
    os.makedirs(out, exist_ok=True)
    mist_dir = os.path.join(out, "_mist")
    os.makedirs(mist_dir, exist_ok=True)
    of = sc.compositing_node_group.nodes[sc["mist_node"]]
    of.directory = mist_dir + os.sep
    of.file_name = "m"
    clock = {"off": 0.0, "t": 0.0}

    def handler(scene, depsgraph=None):
        ts = (scene.frame_current + scene.frame_subframe - 1) / FPS + clock["off"]
        if cut_key(ts) != cut_key(clock["t"]):            # the shutter never reaches across a cut
            ts = clock["t"]
        apply(E, ts)

    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.frame_change_pre.append(handler)
    for f, t in items:
        dst = os.path.join(out, f"{f:04d}.png")
        shot = which(t)[0]
        if shot == "CR" or t >= T["credits"]:
            credits_frame(dst, t, sc.render.resolution_x, sc.render.resolution_y)
            print("FRAME", f, "CR", flush=True)
            continue
        clock["off"] = t - (f - 1) / FPS
        clock["t"] = t
        sc.frame_set(f)
        look = dict(apply(E, t))
        sc.render.filepath = dst
        bpy.ops.render.render(write_still=True)
        cand = sorted((os.path.join(mist_dir, x) for x in os.listdir(mist_dir)), key=os.path.getmtime)
        finish(E, dst, cand[-1] if cand else "", look, t)
        for x in cand:
            if os.path.exists(x):
                os.remove(x)
        print("FRAME", f, shot, flush=True)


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
        items = [(f, float(x)) for f, x in zip(frames, a.times.split(","))]
    else:
        frames = list(range(1, n_frames + 1))
        k, n = (int(x) for x in a.shard.split("/"))
        per = (len(frames) + n - 1) // n
        frames = frames[k * per:(k + 1) * per]
        out = os.path.abspath(a.out_dir)
        frames = [f for f in frames if not os.path.exists(os.path.join(out, f"{f:04d}.png"))]
        items = [(f, (f - 1) / FPS) for f in frames]
    if items and all(t >= T["credits"] for _, t in items):
        # credits only: no scene needed
        from PIL import Image  # noqa: F401
        os.makedirs(a.out_dir, exist_ok=True)
        w, h = a.res * 16 // 9, a.res
        for f, t in items:
            credits_frame(os.path.join(os.path.abspath(a.out_dir), f"{f:04d}.png"), t, w, h)
        return
    E = open_scene(tl, a)
    render_frames(E, os.path.abspath(a.out_dir), items)


if __name__ == "__main__":
    main()
