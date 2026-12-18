"""The movie, chapter 8: "Steve Was Hiding Something", in the new look, in 16:9 (story/movie/ep08_shots.md).

Built in the finale's own forest clearing (ep10_entrance's world: the same seed, trees, plants and portal place), so
the last shot ends on the finale's portal, light and grade and hard-cuts into ep10_part1_null_entrance.
The light moves with the story: golden sunset (sun 12 degrees) at the landing, deep twilight blue by the
forgiveness, and on the ignition the finale's storm light and the portal's violet, from behind them.

v2 (the creator's notes on preview v1), shot by shot:
  1A wide from the clearing's open side (the far peaks): out of Ep7's cyan warp flash; Steve lands on his feet; the
     Noob flops and pushes himself up (feet on the grass)
  1B Steve at the arch: four hanging vine clusters, he pulls the two middle ones aside by hand (they stay hanging)
  1C the Noob front three-quarter, shocked, Patch clear of him: "You had a PORTAL?!"
  2  the memory (cool, desaturated): 2A the last block, from beside the frame (his face); 2B the flint and steel
     and the flare, in profile; 2C his face in the violet; 2D over his shoulder: the hazy obby glimpse, the static;
     2E his face again
  3A the Noob, hurt   3B Steve's confession (clear of the Noob's shoulder)   4A the Noob forgives
  4B/5A one front two-shot, Steve left, the Noob right, Patch up left: the pat, the half-smile, then the portal
     ignites behind them (violet rim, no front blast) and they turn their heads to it, nobody swaps sides
  5B the blazing portal, the three small in the lower right   5C Steve's face in the violet: "...I didn't do that."
  5D the portal close (the finale's first framing): the fracture rips across the plasma; hard cut to the finale

Every frame is a function of time alone (shards start anywhere); the dissolves into and out of the memory render
both sides and blend them.

    python src/lookdev/movie_ep08.py TIMELINE VOICE TEX ASSETS OUT [--shard k/n] [--res 1080] [--samples 32]
        [--times 0.5,3.6] [--list]
"""
import argparse
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import ep10_entrance as EN                                           # noqa: E402
import ep10_p6_fall as P6                                            # noqa: E402
import movie_ep00 as M                                               # noqa: E402
from ep10_entrance import FPS, PORTAL_AT, lerp, ss                   # noqa: E402
import movie_ep08_open as O                                          # noqa: E402

B = M.B                                    # the timeline's beats: name -> (start, end)


def b(name, i=0):
    return B[name][i]


# ------------------------------------------------------------------ the light
SUNSET = {"glow": (255, 200, 140), "power": 8.5, "horizon": (255, 180, 118), "mid": (226, 160, 150), "zenith": (84, 92, 150),
          "fill": 1.3, "fill_col": (255, 210, 170)}
TWILIGHT = {"glow": (130, 120, 180), "power": 6.0, "horizon": (66, 70, 122), "mid": (28, 34, 78), "zenith": (7, 11, 26),
            "fill": 0.42, "fill_col": (112, 132, 206)}
STORM = {"glow": (214, 196, 255), "power": 6.0, "horizon": (176, 96, 180), "mid": (84, 52, 132), "zenith": (22, 14, 48),
         "fill": 0.32, "fill_col": (150, 120, 210)}          # ep10_entrance's sky on its frame 1
MEMORY = {"glow": (190, 205, 235), "power": 8.0, "horizon": (150, 168, 205), "mid": (86, 108, 160), "zenith": (30, 42, 84),
          "fill": 0.7, "fill_col": (160, 180, 230)}
SUN_COL = (1.0, 0.745, 0.52)              # #FFBE85
SUN_KEYS = [(0.0, 12.0), (24.3, 7.0), (38.0, 2.0), (43.0, -1.0), (48.8, -4.0)]
VIOLET = (0.5, 0.3, 1.0)                  # the portal's light on them: violet, never hot pink


def key_interp(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return lerp(v0, v1, ss(t0, t1, t))
    return keys[-1][1]


# ------------------------------------------------------------------ places (metres; the portal at (0, 5), facing -y)
LAND_S = (-1.3, 2.0)
LAND_N = (1.0, 2.5)
VINE_S = (0.0, 3.85)                      # Steve before the opening, pulling the vines
NOOB_SEE = (2.3, 2.5)                     # the Noob, come up behind him: "You had a PORTAL?!"
STEVE_T = (-0.8, 2.3)                     # the talk, ~2.7 m in front of the frame
NOOB_T = (0.75, 2.05)
PATCH_T = Vector((-2.0, 2.7, 2.2))        # up at Steve's right (screen left) for the talk
PATCH_BACK = Vector((-1.75, 2.45, 2.75))   # startled back by the ignition (still in the two-shot)
PAST_S = (2.15, 3.9)                      # past-Steve setting the last block (the right column's middle)
PAST_FLINT = (0.3, 3.88)                  # leaning over the sill with the flint and steel (v3c: back off the frame)
STRIKES = (0.78, 1.06, 1.36)               # the flint's strikes after b("flint"); the third catches (the flare)
PAST_BACK = (0.35, 2.75)
LAST_BLOCK = 11                           # v4: P.blocks index: right column, low (x 1.5, z 1.5): at his chest, in reach
VINE_X = (-0.75, -0.27, 0.25, 0.73)       # four clusters hanging in the opening
VINE_EDGE = (-0.78, -0.6, 0.6, 0.78)      # where they end up (the middle two pulled aside)
VINE_Y = 4.62
NOOB_FWD = (0.45, 3.2)
PAT_STEVE_YAW = 28.0                      # v3e: 3/4 to the camera (55 put his face edge-on), his head to the Noob
STEVE_WARM = {"both_bm": 0.22, "m_arch": -0.34, "m_tilt": 0.16, "bb_raise": 0.12, "both_to": 0.06}   # "Kinda is"
PAT_NOOB_YAW = -48.0


def yaw_to(a, c):
    """The facing (degrees) of someone at a looking at c (0 = facing -y, the rigs' convention)."""
    return math.degrees(math.atan2(c[0] - a[0], -(c[1] - a[1])))


class Ep:
    pass


# ------------------------------------------------------------------ the build
def _cubes(name, centers, size, mat, col):
    """One mesh of axis-aligned cubes (each face mapped to the whole texture)."""
    verts, faces, uvs = [], [], []
    h = size / 2
    corners = [(-h, -h, -h), (h, -h, -h), (h, h, -h), (-h, h, -h), (-h, -h, h), (h, -h, h), (h, h, h), (-h, h, h)]
    quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    for c in centers:
        s = c[3] if len(c) > 3 else 1.0
        base = len(verts)
        verts += [(c[0] + x * s, c[1] + y * s, c[2] + z * s) for x, y, z in corners]
        for q in quads:
            faces.append(tuple(base + i for i in q))
            uvs += [(0, 0), (1, 0), (1, 1), (0, 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new(name="uv")
    uv.data.foreach_set("uv", [v for p in uvs for v in p])
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def _emit(name, rgb, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    lin = tuple(((v / 255 + 0.055) / 1.055) ** 2.4 for v in rgb)
    bs.inputs["Base Color"].default_value = (*lin, 1)
    bs.inputs["Emission Color"].default_value = (*lin, 1)
    bs.inputs["Emission Strength"].default_value = strength
    return m


def _plain(name, rgb, metal=0.0, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*(((v / 255 + 0.055) / 1.055) ** 2.4 for v in rgb), 1)
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Roughness"].default_value = rough
    return m


def _vines(E, assets):
    """Steve's old portal, overgrown: four vine clusters hanging in the opening from the lintel (each its own
    object, pivoting at its top), and moss/leaf clusters and strands on the frame (they stay until the ignition)."""
    from world import material
    col = bpy.data.collections.new("overgrowth")
    E.sc.collection.children.link(col)
    leaves = bpy.data.materials["w_oak_leaves"]
    BK = os.path.join(assets, "mcprep", "resourcepacks", "mcprep_default", "assets", "minecraft", "textures", "block")
    moss = material("e8_moss", os.path.join(BK, "moss_block.png"), rough=0.9)
    rnd = random.Random(8)
    P0 = PORTAL_AT
    O.build_vines(E, col, leaves)
    O.build_puffs(E, col, leaves)
    lumps = [(-1.6, 4.85, 0.9), (-0.6, 4.95, 0.7), (0.5, 4.9, 0.8), (1.55, 4.8, 0.95), (-1.85, 3.2, 0.6), (1.9, 1.5, 0.42)]
    E.moss = []
    for n_, (x, z, r) in enumerate(lumps):
        mc, lc = [], []
        for _ in range(int(40 * r)):
            v = Vector((rnd.gauss(0, r * 0.45), rnd.gauss(0, 0.22), rnd.gauss(0, r * 0.3)))
            if v.length > r:
                continue
            (mc if rnd.random() < 0.45 else lc).append((v.x, v.y, v.z, rnd.uniform(0.8, 1.2)))
        for nm, cells, sz, mt in (("moss", mc, 0.24, moss), ("leaves", lc, 0.17, leaves)):
            if cells:
                ob = _cubes(f"frame_{nm}_{n_}", cells, sz, mt, col)
                ob.location = (P0.x + x, P0.y - 0.45, z)
                E.moss.append(ob)
    for n_, x in enumerate((-1.75, -1.35, 1.3, 1.7)):
        n = rnd.randint(10, 22) if x < 0 else rnd.randint(6, 9)        # the right ones short: clear of the Noob's close-up
        cells = [(rnd.uniform(-0.03, 0.03), 0, -0.14 * j, rnd.uniform(0.8, 1.1)) for j in range(n)]
        ob = _cubes(f"frame_strand_{n_}", cells, 0.17, leaves, col)
        ob.location = (P0.x + x, P0.y - 0.56, 4.9)
        E.moss.append(ob)


def _glimpse(E):
    """A hazy picture of the obby through the first portal's swirl (the memory): colourful floating blocks."""
    from PIL import Image, ImageFilter
    rnd = random.Random(3)
    w, h = 80, 120
    im = Image.new("RGB", (w, h))
    px = im.load()
    for y in range(h):
        for x in range(w):
            px[x, y] = (int(lerp(90, 175, y / h)), int(lerp(165, 225, y / h)), 255)
    cols = [(255, 70, 70), (255, 210, 40), (60, 220, 90), (60, 140, 255), (255, 120, 220), (255, 150, 40)]
    for _ in range(14):
        cx, cy, bw = rnd.randint(2, w - 16), rnd.randint(14, h - 10), rnd.randint(8, 16)
        c = rnd.choice(cols)
        for y in range(cy, min(h, cy + 6)):
            for x in range(cx, min(w, cx + bw)):
                px[x, y] = tuple(int(v * (0.8 if y > cy + 3 else 1.0)) for v in c)
    im = im.filter(ImageFilter.GaussianBlur(1.2))                     # hazy, a memory of a picture
    path = os.path.join(bpy.app.tempdir or "/tmp", "e8_obby.png")
    im.save(path)
    m = bpy.data.materials.new("e8_glimpse")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    tex.extension = "EXTEND"
    nt.links.new(mp.outputs[0], tex.inputs["Vector"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.1
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs["Fac"].default_value = 0.0
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    m["fac"] = mx.name
    m["map"] = mp.name
    bpy.ops.mesh.primitive_plane_add(size=1)
    ob = bpy.context.active_object
    ob.name = "glimpse"
    ob.scale = (1.9, 2.9, 1)
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.location = PORTAL_AT + Vector((0, -0.05, 2.5))
    ob.data.materials.append(m)
    ob.visible_shadow = False
    E.glimpse, E.glimpse_mat = ob, m


def _flint_steel(col):
    """Flint and steel, held: an iron C-ring and a dark flint chunk (one object, origin at the grip)."""
    iron = _plain("e8_iron", (190, 190, 196), metal=0.9, rough=0.35)
    flint = _plain("e8_flint", (52, 50, 56), rough=0.6)
    s = 0.07
    ring = [(-1, 0, 2), (0, 0, 3), (1, 0, 3), (2, 0, 2), (2, 0, 1), (-1, 0, 1)]
    a = _cubes("flint_iron", [(x * s, y * s, z * s) for x, y, z in ring], s, iron, col)
    c = _cubes("flint_stone", [(0.0, 0.0, 0.0), (s, 0, 0), (0, 0, s)], s * 1.1, flint, col)
    c.parent = a
    c.location = (0.0, 0.0, 0.5 * s)
    return a


def build(tl, tex_dir, assets, res, samples):
    from world import build_world, add_world_fx, fx_set
    from portal import build_portal
    from stage import build_steve, build_noob_char, char_light
    import movie_ep04 as E4
    E = Ep()
    E.tl = tl
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    E.sc = sc
    # exactly ep10_entrance.build's world (the finale's clearing): the same random sequence, the same trees
    cfg = {"seed": 7, "sun": (71, 12), "flat_box": [-22, 22, -40, 8], "plant_clear_box": [-3.4, 3.4, 2.0, 6.5],
           "keep_clear": [(0, -14, 8), (0, 16, 5), (0, 24, 5), (15, -0.5, 8), (8, 1, 6)] + EN.EXTRA_KEEP,
           "feature_trees": [(-6, 13, "big_oak"), (5, 17, "oak"), (-9, 19, "oak"), (9, 18, "big_oak"), (-4, 22, "birch"),
                             (4, 23, "oak"), (-11, 9, "oak"), (-7, 27, "oak"), (8, 28, "oak")] + EN.EXTRA_FEATURES,
           "clear_plants": [(0.0, 3.6, 2.4), (16.5, 0.6, 4.0), (10.0, 1.5, 3.0), (0.6, 0.6, 2.9)] + EN.EXTRA_CLEAR,
           "particle_box": (-9, 9, 9.0, 24, 0.3, 7.0)}
    E.W = W = build_world(sc, assets, cfg)
    add_world_fx(W)
    fx_set(W, R=1e5, Wd=100.0, Cx=0.0, Cy=0.0, D=0.0, Nx=0.0, Ny=60.0, Dz=-1.0)
    E.ground = lambda x, y: W.layout.height(x, y)
    E.P = P = build_portal(sc, assets, at=PORTAL_AT)
    P.light.data.energy = 0.0
    # the portal's light in front of the frame's plane: it lights what stands before it, never the frame's own
    # inner faces (v1's white border); the obsidian takes only the plasma's own glow
    P.light.location = (0, -0.75, 2.5)
    P.light.data.size, P.light.data.size_y = 1.8, 2.8
    m = P.membrane.data.materials[0]
    E.flow = m.node_tree.nodes[m["flow"]]
    E.power = m.node_tree.nodes[m["power"]]
    E.S = build_steve(sc)
    E.N = build_noob_char(sc)
    E.lib = json.load(open(os.path.join(HERE, "poses_lib.json")))
    E4._patch(E)
    _vines(E, assets)
    _glimpse(E)
    col = bpy.data.collections.new("e8_fx")
    sc.collection.children.link(col)
    spark = _emit("e8_spark", (255, 200, 120), 40.0)
    E.sparks = [_cubes(f"spark_{i}", [(0, 0, 0)], 0.025, spark, col) for i in range(16)]
    hot = _emit("e8_hot", (255, 150, 255), 30.0)
    E.csparks = [_cubes(f"cspark_{i}", [(0, 0, 0)], 0.03, hot, col) for i in range(24)]
    static = _emit("e8_static", (40, 8, 70), 1.2)
    rnd = random.Random(5)
    ring = []
    for i in range(48):                                    # just inside the opening's edge (x -0.9..0.9, z 1.1..3.9)
        u = i / 48 * 9.2
        x, z = (-0.9 + u, 1.1) if u < 1.8 else (0.9, 1.1 + (u - 1.8)) if u < 4.6 else \
            (0.9 - (u - 4.6), 3.9) if u < 6.4 else (-0.9, 3.9 - (u - 6.4))
        ring.append((x, z, rnd.uniform(0, 6.28)))
    E.ring = [(_cubes(f"static_{i}", [(0, 0, 0)], 0.045, static, col), x, z, ph) for i, (x, z, ph) in enumerate(ring)]
    _crack(E, col)
    E.flint = _flint_steel(col)
    E.key = char_light(sc, "char_key", (2, -3, 3), 260, (1.0, 0.82, 0.62), cone=50, size=1.2)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.dof.use_dof = True
    cam.data.sensor_width = 36
    cam.data.clip_end = 3000
    E.cam = cam
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.render.resolution_x = res * 16 // 9
    sc.render.resolution_y = res
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.45
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = -0.1
    sc.render.fps = FPS
    sc.render.compositor_device = "CPU"
    from ep09_new import _mist_output
    _mist_output(sc)
    return E


def _crack(E, col):
    """The fracture: a jagged 3D line of thin glowing shards (a white-hot core in a magenta sheath) running both
    ways from a point on the plasma, with three forks. Each shard is its own object (grown from the origin)."""
    rnd = random.Random(21)
    core = _emit("e8_crack_core", (255, 225, 255), 60.0)
    sheath = _emit("e8_crack_glow", (255, 50, 210), 14.0)
    origin = Vector((0.15, 0.0, 2.75))                        # in the membrane's local frame (x across, z up)
    paths = []
    for sx in (-1, 1):                                        # the two arms of the main fracture
        p, d, pts = origin.copy(), Vector((sx, 0, rnd.uniform(-0.35, 0.35))).normalized(), [origin.copy()]
        while -0.93 < p.x < 0.93 and 1.1 < p.z < 3.9:
            ang = rnd.uniform(-0.75, 0.75)
            dd = Vector((d.x * math.cos(ang) - d.z * math.sin(ang), 0, d.x * math.sin(ang) + d.z * math.cos(ang)))
            dd.z += -0.15 * sx                                # it falls away a little, like a tear
            dd.normalize()
            p = p + dd * rnd.uniform(0.09, 0.2)
            pts.append(p.copy())
        paths.append((pts, 0.0))
    for k in range(3):                                         # forks off the main arms
        src = paths[k % 2][0]
        i0 = rnd.randint(2, max(3, len(src) - 3))
        p, pts = src[i0].copy(), [src[i0].copy()]
        d = Vector((rnd.uniform(-0.4, 0.4), 0, rnd.choice((-1, 1)))).normalized()
        for _ in range(rnd.randint(3, 5)):
            ang = rnd.uniform(-0.6, 0.6)
            d = Vector((d.x * math.cos(ang) - d.z * math.sin(ang), 0, d.x * math.sin(ang) + d.z * math.cos(ang)))
            p = p + d * rnd.uniform(0.07, 0.14)
            if not (-0.93 < p.x < 0.93 and 1.1 < p.z < 3.9):
                break
            pts.append(p.copy())
        dist0 = sum((src[j + 1] - src[j]).length for j in range(i0))
        paths.append((pts, dist0))
    E.crack = []                                               # (core, sheath, mid, angle, length, width, dist)
    for pts, d0 in paths:
        dist = d0
        for j in range(len(pts) - 1):
            a, c = pts[j], pts[j + 1]
            seg = c - a
            ln = seg.length
            ang = math.atan2(seg.z, seg.x)
            w = max(0.012, 0.03 * (1 - dist / 2.2)) * (0.7 if d0 > 0 else 1.0)
            ob1 = _cubes(f"crack_core_{len(E.crack)}", [(0, 0, 0)], 1.0, core, col)
            ob2 = _cubes(f"crack_glow_{len(E.crack)}", [(0, 0, 0)], 1.0, sheath, col)
            for o in (ob1, ob2):
                o.visible_shadow = False
            E.crack.append((ob1, ob2, (a + c) / 2, ang, ln, w, dist))
            dist += ln
    E.crack_origin = origin


def G(E, x, y):
    return Vector((x, y, E.ground(x, y)))


def _steve_arm(S, side, u):
    """A point on Steve's arm: 0 = the shoulder, 1 = the hand."""
    from pose import ARM
    m = S.holder.matrix_world @ S.arm.matrix_world
    sh = m @ S.arm.pose.bones[ARM[side][0]].head
    return sh.lerp(P6._steve_hand(S, side), u)


def prepare(E):
    """Measured once per shard (time-independent): the pat. The Noob stands at Steve's left, a little toward the
    camera; his hand lands on the outside of Steve's left sleeve, in front of him (never behind his neck)."""
    piv = E.N.arms["sl"]                                  # the Noob's arm length (as ep10_p6_fall._measure)
    zs = []
    for ch in piv.children_recursive:
        if ch.type == "MESH":
            mm = piv.matrix_world.inverted() @ ch.matrix_world
            zs += [(mm @ Vector(c)).z for c in ch.bound_box]
    E.N.arm_len = -min(zs) * 0.93 if zs else 1.6
    O.prepare_open(E)
    s_loc = G(E, *STEVE_T)
    steve_pat_pose(E, s_loc, b("pat") + 0.6)
    bpy.context.view_layer.update()
    f = Vector((math.sin(math.radians(PAT_STEVE_YAW)), -math.cos(math.radians(PAT_STEVE_YAW)), 0))
    left = Vector((-f.y, f.x, 0))
    # "sr" is the rig's L.arm (his left); the target is the outside of the upper sleeve, a little in front of it
    target = _steve_arm(E.S, "sr", 0.3) + left * 0.12 + f * 0.1
    E.pat_target = target
    best = None
    for gap in (1.15, 1.05, 0.95, 0.88):
        n_xy = Vector(STEVE_T) + Vector((left.x, left.y)) * gap + Vector((f.x, f.y)) * 0.5
        n_loc = G(E, n_xy.x, n_xy.y)
        for side in ("sr", "sl"):
            for fwd in range(30, 151, 6):
                for out in range(-70, 71, 6):
                    M.set_noob(E, n_loc, PAT_NOOB_YAW, {"arm_" + side: {"fwd": fwd, "out": out}}, {}, 0.0)
                    bpy.context.view_layer.update()
                    h = P6._noob_hand(E.N, side)
                    d = (h - target).length + 2.0 * max(0.0, -(h - target).dot(f) - 0.03)   # never behind him
                    if best is None or d < best[0]:
                        best = (d, side, fwd, out, n_xy.x, n_xy.y)
        if best[0] < 0.08:
            break
    E.pat = best[1:4]
    E.pat_at = (best[4], best[5])
    print("pat:", best, flush=True)


# ------------------------------------------------------------------ shots
def shots():
    return O.open_shots() + [("noob_hurt", b("back")), ("steve", b("guilt")), ("noob_smile", b("think")), ("two", b("step")),
            ("blaze", b("ignite") + 1.2), ("wide", b("reveal")), ("steve_close", b("steve_didnt")), ("crack", b("dread"))]


def past_shots():
    # v3: after the flare, back to the first preview's one held side angle (his profile, the portal at the right,
    # the glimpse and the static on it), then his face to land the feeling
    return [("place", b("dissolve")), ("flint", b("flint") + 0.12), ("side", b("flare") + 0.3),
            ("face2", b("patch_started", 1) - 0.5)]


def which(t, table=None):
    table = table or shots()
    cur = table[0]
    for s in table:
        if t >= s[1]:
            cur = s
    return cur[0]


def layer_at(t):
    return "past" if b("dissolve") <= t < b("back", 1) else "present"


# ------------------------------------------------------------------ helpers
def walk(ph, k=1.0, steve=True):
    sw = math.sin(ph)
    if steve:
        return {"arm_sl": {"fwd": -26 * sw * k, "out": 6}, "arm_sr": {"fwd": 26 * sw * k, "out": 6},
                "foot_sl": {"y": -0.3 * sw * k, "z": max(0.0, 0.18 * math.sin(ph + 1.2)) * k},
                "foot_sr": {"y": 0.3 * sw * k, "z": max(0.0, 0.18 * math.sin(ph + 1.2 + math.pi)) * k}, "chest_lean": 4 * k}
    return {"arm_sl": {"fwd": -30 * sw * k, "out": 6}, "arm_sr": {"fwd": 30 * sw * k, "out": 6},
            "leg_sl": {"fwd": 32 * sw * k}, "leg_sr": {"fwd": -32 * sw * k}}


def move(E, a, c, t0, t1, t, speed=2.6):
    """Along a -> c between t0 and t1 (eased): position, facing, walk phase weight."""
    u = ss(t0, t1, t)
    p = (lerp(a[0], c[0], u), lerp(a[1], c[1], u))
    k = 1.0 if t0 < t < t1 else 0.0
    k *= min(1.0, (t - t0) / 0.2, (t1 - t) / 0.2) if t0 < t < t1 else 0.0
    return G(E, *p), yaw_to(a, c), (t - t0) * speed * 2 * math.pi, k


def mixf(a, c, u):
    keys = set(a) | set(c)
    return {k: lerp(a.get(k, 0.0), c.get(k, 0.0), u) for k in keys}


def merge(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            if isinstance(v, dict):
                out[k] = dict(out.get(k, {}), **v)
            else:
                out[k] = v
    return out


def blink(t, period=3.3, phase=0.0):
    ph = (t + phase) % period
    return math.exp(-((ph - 0.08) / 0.045) ** 2)


def breath(t, k=1.0, ph=0.0):
    return k * (1.2 * math.sin(2 * math.pi * t / 3.1 + ph) + 0.5 * math.sin(2 * math.pi * t / 1.37 + 1 + ph))


RELAX = {"arm_sl": {"out": 5, "elbow": 14, "fwd": 4}, "arm_sr": {"out": 5, "elbow": 14, "fwd": 4}}   # not the idle's A-pose
NOOB_REST = {"arm_sl": {"out": 4, "fwd": 4}, "arm_sr": {"out": 4, "fwd": 4}}

NOOB_WORRIED = {"both_to": -0.4, "both_ti": 0.15, "both_h": 1.75, "m_arch": 0.2}
NOOB_HURT = {"both_to": -0.5, "both_ti": 0.3, "both_tm": -0.15, "both_h": 1.7, "m_arch": 0.26, "both_py": -0.05}
NOOB_CROOKED = {"both_bm": 0.1, "both_h": 1.8, "m_arch": -0.62, "m_tilt": 0.12}         # stays a smile while talking
NOOB_GRIN = {"both_bm": 0.06, "m_arch": -0.6}                                            # warm, the eyes open
NOOB_SHOCK = {"both_w": 1.12, "both_h": 1.95, "both_ps": 0.8, "m_o": 0.6, "m_w": 1.2, "m_up": 0.92, "m_r": 0.9,
              "m_vee": 0.3, "m_arch": 0.1}
NOOB_DAZED = {"both_to": -0.2, "both_h": 1.7, "m_arch": 0.05, "m_tilt": 0.15}
STEVE_FLAT = {"both_to": -0.25, "both_tm": -0.3, "both_ti": -0.2, "m_arch": 0.06}
STEVE_GUILT = {"both_to": -0.3, "both_ti": 0.12, "bb_tilt": -0.55, "bb_raise": 0.12, "m_arch": 0.16, "both_py": -0.35}
STEVE_HALF = {"both_bm": 0.15, "m_arch": -0.12, "m_tilt": 0.12, "bb_raise": 0.05}
STEVE_DREAD = {"both_to": 0.25, "both_tm": 0.3, "both_ti": 0.25, "both_ps": 0.8, "bb_tilt": -0.5, "bb_raise": 0.3,
               "m_arch": 0.1}
STEVE_AWE = {"both_to": 0.15, "both_tm": 0.2, "both_ti": 0.15, "both_py": 0.2, "bb_raise": 0.25, "m_arch": 0.02}


def talking(E, who, t):
    mo = E.mouth.get(who, {}).get(int(round(t * FPS)))
    return bool(mo) and mo.get("m_o", 0) > 0.05


# ------------------------------------------------------------------ the present
def steve_now(E, t):
    face = dict(STEVE_FLAT)
    if t < b("dissolve", 1):                                      # v3: the opening (movie_ep08_open)
        loc, yaw, pz, face = O.steve_open(E, t)
        E.steve_loc = loc
        return M.set_steve(E, loc, yaw, pz, face, t)
    land = b("tumble") + 0.45                                     # feet on the grass
    if t < land:                                                  # falling out of the warp, feet first
        u = ss(0.0, land, t)
        p = G(E, *LAND_S) + Vector((0.3 * (1 - u), -0.5 * (1 - u), 2.4 * (1 - u * u)))
        pz = merge(RELAX, {"chest_lean": 10, "arm_sl": {"out": 55, "fwd": 25}, "arm_sr": {"out": 50, "fwd": 35},
                           "foot_sl": {"y": -0.15}, "foot_sr": {"y": 0.2, "z": 0.15}})
        return M.set_steve(E, p, 15, pz, {"both_to": 0.2, "both_tm": 0.25, "bb_raise": 0.3}, t)
    if t < b("walk"):                                             # the landing absorbed, straight up, a look round
        dip = math.sin(math.pi * ss(land, land + 0.4, t)) if t < land + 0.4 else 0.0
        look = 35 * math.sin((t - land) * 1.6) * ss(land + 0.6, land + 1.1, t)
        pz = merge(RELAX, {"hips_drop": 0.32 * dip, "chest_lean": 14 * dip, "arm_sl": {"out": 5 + 20 * dip},
                           "arm_sr": {"out": 5 + 20 * dip}, "head_turn": look, "head_nod": -3})
        yaw = lerp(15, yaw_to(LAND_S, VINE_S), ss(b("walk") - 0.5, b("walk"), t))
        return M.set_steve(E, G(E, *LAND_S), yaw, pz, face, t)
    if t < b("vines"):                                            # straight to the archway
        p, y, ph, k = move(E, LAND_S, VINE_S, b("walk"), b("vines") - 0.05, t, speed=1.9)
        return M.set_steve(E, p, y, merge(RELAX, walk(ph, k)), face, t)
    if t < b("dissolve", 1):                                      # the two middle clusters pulled aside by hand
        pz = merge(RELAX, vine_pull(t))
        g = ss(b("noob_portal") + 0.2, b("noob_portal") + 0.8, t)           # he glances back at the Noob
        pz.update({"head_turn": pz.get("head_turn", 0) - 55 * g, "chest_twist": pz.get("chest_twist", 0) - 12 * g})
        face = mixf(STEVE_FLAT, STEVE_GUILT, g)
        return M.set_steve(E, G(E, *VINE_S), 180, pz, face, t)
    return steve_talk(E, t)


def vine_pull(t):
    """Steve's arms through the pull: left hand into the left-middle cluster, a sweep to the left; then the right
    hand, a sweep to the right. Facing +y his left hand is on the -x side; the rig calls it "sr" (L.arm)."""
    v0 = b("vines")
    pa, pb = (v0 + 0.2, v0 + 1.1), (v0 + 1.25, v0 + 2.15)
    pz = {}
    reach_a = ss(v0, pa[0], t) * (1 - ss(pa[1], pa[1] + 0.35, t))
    sweep_a = ss(*pa, t)
    reach_b = ss(pa[1] + 0.05, pb[0], t) * (1 - ss(pb[1], pb[1] + 0.4, t))
    sweep_b = ss(*pb, t)
    pz["arm_sr"] = {"fwd": 82 * reach_a, "out": 8 + 42 * sweep_a * reach_a, "elbow": 20 * reach_a}
    pz["arm_sl"] = {"fwd": 82 * reach_b, "out": 8 + 42 * sweep_b * reach_b, "elbow": 20 * reach_b}
    pz["chest_twist"] = 16 * sweep_a * reach_a - 16 * sweep_b * reach_b
    pz["chest_lean"] = 6 * max(reach_a, reach_b)
    pz["head_turn"] = 12 * sweep_a * reach_a - 12 * sweep_b * reach_b
    return pz


def steve_pat_pose(E, loc, t, yaw=PAT_STEVE_YAW):
    """Steve through the step and the pat: upright, three-quarter between the camera and the Noob, his head to
    the Noob, a reluctant half-smile."""
    sm = ss(b("steve_same") - 0.3, b("steve_same") + 0.4, t)
    warm = ss(b("noob_kinda") + 0.35, b("noob_kinda") + 0.95, t)             # v3e: "Kinda is." lands: a real smile
    turn = ss(b("step"), b("step") + 1.0, t)
    look_hand = ss(b("pat") + 0.2, b("pat") + 0.5, t) * (1 - ss(b("pat", 1) - 0.4, b("pat", 1), t))
    # v3e: alive: the weight drifting foot to foot, a breath out as the hand lands on his sleeve, a small shrug of
    # the head on "That's not the same", the nod and the smile on "Kinda is"
    sway = math.sin(t * 0.85) * (1 - 0.5 * look_hand)
    sigh = math.exp(-((t - (b("pat") + 0.5)) / 0.35) ** 2)
    shrug = math.exp(-((t - (b("steve_same") + 0.45)) / 0.22) ** 2)
    nod = math.exp(-((t - (b("noob_kinda") + 0.8)) / 0.18) ** 2)
    pz = merge(RELAX, {"chest_lean": breath(t) + 3 * sigh - 2 * shrug, "chest_side": 2.2 * sway,
                       "head_turn": 26 * turn + 8 * look_hand - 6 * shrug, "head_nod": 5 * look_hand + 4 * sigh + 7 * nod,
                       "head_tilt": -4 * sm + 6 * shrug - 5 * warm + 1.5 * sway, "hips_drop": 0.03,
                       "arm_sl": {"out": 5 + 6 * shrug}, "arm_sr": {"out": 5 + 6 * shrug}})
    face = mixf(mixf(STEVE_FLAT, STEVE_HALF, sm), STEVE_WARM, warm)
    face["both_py"] = -0.05 - 0.1 * sigh
    face["both_px"] = 0.35 * turn                                            # eyes on the Noob
    if blink(t, 3.6, 1.1) > 0.3:
        face["both_open"] = max(0.05, 1 - blink(t, 3.6, 1.1))
    return M.set_steve(E, loc, yaw, pz, face, t)


def steve_talk(E, t):
    """After the memory: Steve facing the Noob; the confession; the half-smile; the pat; the turn to the portal."""
    br = breath(t)
    yaw = yaw_to(STEVE_T, NOOB_T)
    face = dict(STEVE_GUILT)
    pz = merge(RELAX, {"chest_lean": br})
    sc0 = b("steve_cost")
    your_side = sc0 + 2.62
    if t < b("guilt"):                                            # hearing it
        face["both_py"] = -0.1
        pz["head_nod"] = 4 + 1.5 * math.sin(t * 1.3)
    elif t < b("think"):
        lift = ss(your_side - 0.05, your_side + 0.3, t)
        nod = lerp(9, -3, lift)                                                   # head down, up to him on "Your side"
        py = lerp(-0.45, 0.12, lift)
        dip = ss(sc0 + 4.0, sc0 + 4.5, t)                                         # dipping on "...what it would cost"
        nod, py = lerp(nod, 8, dip), lerp(py, -0.35, dip)
        ex = ss(b("guilt") + 0.6, b("guilt") + 1.0, t) * (1 - ss(b("guilt") + 1.2, b("guilt") + 1.8, t))   # an exhale
        away = ss(b("guilt") + 1.3, b("guilt") + 1.8, t) * (1 - lift)             # can't hold his eyes: looks off
        away = max(away, 0.7 * dip * (1 - ss(b("weight") + 0.6, b("weight") + 1.3, t)))
        dart = 0.12 * math.sin(t * 2.3) * math.sin(t * 0.9 + 1)                   # the eyes never quite still
        pz.update({"head_nod": nod + 1.5 * math.sin(t * 1.1), "chest_lean": br + 4 * ex,
                   "head_turn": -16 * away + 2 * math.sin(t * 0.8), "head_tilt": 4 * math.sin(t * 0.7) - 3 * away})
        face["both_py"] = py
        face["both_px"] = -0.3 * away + dart + 0.15 * lift * (1 - dip)
        if talking(E, "steve", t):                                # the guilt in the eyes; the mouth free for the words
            face["m_arch"] = 0.04
        if your_side - 0.2 <= t < your_side - 0.075:            # the 3-frame blink before "Your side"
            face["both_open"] = 0.05
        elif t > b("guilt") + 0.4 and blink(t, 4.1) > 0.5 and abs(t - your_side) > 0.4:
            face["both_open"] = max(0.05, 1 - blink(t, 4.1))
        sb = math.exp(-((t - (b("guilt") + 0.9)) / 0.12) ** 2)                    # the slow blink at the start
        face["both_open"] = min(face.get("both_open", 1.0), max(0.05, 1 - sb))
    elif t < b("step"):
        u = ss(b("think"), b("noob_blocks", 1), t)
        face = mixf(STEVE_GUILT, STEVE_FLAT, u)
        face["both_py"] = -0.05
        pz["head_nod"] = 4 * (1 - u)
        if blink(t, 3.6, 1.1) > 0.3:
            face["both_open"] = max(0.05, 1 - blink(t, 3.6, 1.1))
    else:
        if t < b("ignite"):
            steve_pat_pose(E, G(E, *STEVE_T), t, lerp(yaw, PAT_STEVE_YAW, ss(b("step"), b("step") + 1.0, t)))
            return
        # v3e: the glow behind them: a flinch, a freeze; the head, the shoulders, then the whole body round to the
        # portal (cut to the reverse on the turn); facing it, breathing hard and shallow. One continuous motion.
        ig = b("ignite")
        k1 = ss(ig + 0.45, ig + 1.2, t)
        k2 = ss(ig + 0.8, ig + 1.8, t)
        k3 = ss(ig + 1.2, ig + 1.75, t)                           # the body whips round after the cut, the head first
        fl = math.exp(-((t - (ig + 0.12)) / 0.1) ** 2)
        yaw = lerp(PAT_STEVE_YAW, 166, k3)
        pant = (1.6 * math.sin(t * 9) + 2) * ss(ig + 1.6, b("reveal"), t)
        pz = merge(RELAX, {"chest_lean": breath(t) - 5 * fl + pant, "hips_drop": 0.03 * (1 - k3),
                           "head_turn": lerp(26, 58, k1) * (1 - k3), "chest_twist": 25 * k2 * (1 - k3),
                           "head_nod": -6 * fl - 4 * k1 * (1 - k3) - 3 * k3, "head_tilt": -4 * (1 - k1),
                           "arm_sl": {"out": 5 + 4 * k3 + 6 * fl}, "arm_sr": {"out": 5 + 4 * k3 + 6 * fl}})
        face = mixf(mixf(STEVE_HALF, STEVE_WARM, 1.0), STEVE_DREAD, ss(ig + 0.1, ig + 0.5, t))
        face["both_open"] = 1.0
    M.set_steve(E, G(E, *STEVE_T), yaw, pz, face, t)


def noob_now(E, t):
    if t < b("dissolve", 1):                                      # v3: the opening (movie_ep08_open)
        loc, yaw, pz, face, rx = O.noob_open(E, t)
        M.set_noob(E, loc, yaw, pz, face, t)
        E.N.root.rotation_euler = (math.radians(rx), 0, math.radians(yaw))
        if getattr(E, "n_seat", None) is not None:                # v3e: lying and getting up, his lowest point on the grass
            bpy.context.view_layer.update()
            mz = min((ob.matrix_world @ Vector(c)).z for ob in E.n_meshes if not ob.hide_render for c in ob.bound_box)
            E.N.root.location.z += E.n_seat - mz
        return
    land = b("tumble") + 0.65
    flop_up = (b("rise") + 0.15, b("rise") + 0.15 + 11 / FPS)   # the push-up stand: 11 frames
    if t < land:                                                  # falling, arms flung
        u = ss(0.0, land, t)
        p = G(E, *LAND_N) + Vector((-0.3 * (1 - u), -0.3 * (1 - u), 2.7 * (1 - u * u)))
        pz = {"arm_sl": {"out": 140, "fwd": 20}, "arm_sr": {"out": 130, "fwd": 30}, "leg_sl": {"fwd": 25}, "leg_sr": {"fwd": -15}}
        M.set_noob(E, p, -20, pz, NOOB_SHOCK, t)
        E.N.root.rotation_euler = (math.radians(70 * u * u), 0, math.radians(-20))
        return
    if t < flop_up[1]:                                            # face-down on the grass, then up in one push
        u = ss(*flop_up, t)
        bounce = 0.06 * math.exp(-(t - land) / 0.12) * abs(math.sin((t - land) * 25))
        rx = lerp(88, 0, u)
        pz = {"arm_sl": {"fwd": lerp(165, 35, u), "out": lerp(25, 10, u)}, "arm_sr": {"fwd": lerp(160, 35, u), "out": lerp(25, 10, u)},
              "leg_sl": {"fwd": 0}, "leg_sr": {"fwd": 0}}
        M.set_noob(E, G(E, *LAND_N), -20, pz, NOOB_DAZED, t)
        lift = 0.24 * math.sin(math.radians(rx)) + bounce             # the body's front clear of the ground
        E.N.root.location = G(E, *LAND_N) + Vector((0, 0, lift))
        E.N.root.rotation_euler = (math.radians(rx), 0, math.radians(-20))          # pitched about his own feet
        return
    if t < b("vines") + 1.4:                                      # up: a head shake, watching Steve
        sh = 12 * math.sin((t - flop_up[1]) * 18) * math.exp(-(t - flop_up[1]) / 0.35)
        look = yaw_to(LAND_N, VINE_S if t > b("walk") else LAND_S)
        y = lerp(-20, look, ss(flop_up[1] + 0.5, flop_up[1] + 1.1, t))
        pz = merge(NOOB_REST, {"head_turn": sh, "chest_lean": 2 * math.sin(t * 2)})
        M.set_noob(E, G(E, *LAND_N), y, pz, NOOB_DAZED if t < flop_up[1] + 0.8 else NOOB_WORRIED, t)
        return
    if t < b("dissolve", 1):                                      # come up beside the frame; then the shock
        a0 = b("vines") + 1.4
        p, y, ph, k = move(E, LAND_N, NOOB_SEE, a0, b("noob_portal") - 0.45, t, speed=3.0)
        pz = merge(NOOB_REST, walk(ph, k, steve=False))
        face = NOOB_WORRIED
        if t >= b("noob_portal") - 0.5:
            y = yaw_to(NOOB_SEE, (0.0, 4.6))
            j = ss(b("noob_portal") - 0.45, b("noob_portal") - 0.3, t)            # the jolt as he takes it in
            pt = ss(b("noob_portal") + 0.1, b("noob_portal") + 0.35, t) * (1 - ss(b("noob_portal", 1), b("stare", 1), t))
            pz = {"arm_sl": {"fwd": 18 * j + 10 * pt, "out": 14 * j}, "arm_sr": {"fwd": 18 * j + 10 * pt, "out": 14 * j},
                  "head_nod": -5 * j, "chest_lean": -6 * j + 2 * math.sin(t * 3)}
            face = NOOB_SHOCK
        M.set_noob(E, p, y, pz, face, t)
        return
    # the talk
    yaw = yaw_to(NOOB_T, STEVE_T)
    pz, face = dict(NOOB_REST), dict(NOOB_HURT)
    loc = G(E, *NOOB_T)
    if t < b("think"):                                           # hurt: the shoulders drop, the head tilts
        d = ss(b("hurt"), b("hurt") + 0.6, t)
        pz = merge(NOOB_REST, {"chest_lean": 5 * d + 0.8 * breath(t, 1, 1.0), "head_nod": 7 * d + 2 * math.sin(t * 0.9),
                               "head_tilt": -6 * ss(b("noob_fault") + 0.4, b("noob_fault") + 1.4, t) + 2 * math.sin(t * 0.6),
                               "chest_side": 3 * d, "arm_sl": {"out": 4 - 3 * d}, "arm_sr": {"out": 4 - 3 * d}})
        face = mixf(NOOB_WORRIED, NOOB_HURT, d)
    elif t < b("step"):                                          # the worry melts into a crooked smile, a tilt
        u = ss(b("think") + 0.3, b("noob_blocks") + 0.3, t)
        face = mixf(NOOB_HURT, NOOB_CROOKED, u)
        pz = merge(NOOB_REST, {"chest_lean": 5 * (1 - u) + 0.8 * breath(t, 1, 1.0), "head_nod": 7 * (1 - u),
                               "head_tilt": 9 * ss(b("noob_blocks"), b("noob_blocks") + 0.5, t) + 2 * math.sin(t * 0.8)})
    else:                                                       # stepping beside him; the pat; the grin
        at = getattr(E, "pat_at", NOOB_T)
        p, _, ph, k = move(E, NOOB_T, at, b("step") + 0.2, b("step", 1) - 0.1, t, speed=2.0)
        loc = p
        yaw = lerp(yaw, PAT_NOOB_YAW, ss(b("step") + 0.2, b("step", 1), t))
        pz = merge(NOOB_REST, walk(ph, k * 0.7, steve=False), {"chest_lean": 0.8 * breath(t, 1, 1.0)})
        face = dict(NOOB_CROOKED)
        if E.pat is not None and b("pat") <= t < b("pat", 1):
            side, fwd, out = E.pat
            up = ss(b("pat") + 0.05, b("pat") + 0.35, t)
            down = ss(b("pat") + 0.77, b("pat") + 1.1, t)                         # ~10 frames on the sleeve, then down
            tap = 4.0 * math.sin((t - b("pat") - 0.35) * 2 * math.pi * 2.6) * (1 - down) * up
            a = up * (1 - down)
            pz["arm_" + side] = {"fwd": fwd * a + tap * a + 4 * (1 - a), "out": out * a + 4 * (1 - a)}
        if t >= b("noob_kinda") - 0.2:
            face = mixf(NOOB_CROOKED, NOOB_GRIN, ss(b("noob_kinda") - 0.2, b("noob_kinda") + 0.2, t))
        if t >= b("ignite"):                                     # v3e: a flinch, frozen, then turning to the light
            ig = b("ignite")
            k1 = ss(ig + 0.5, ig + 1.2, t)
            k3 = ss(ig + 1.2, ig + 1.75, t)
            fl = math.exp(-((t - (ig + 0.12)) / 0.1) ** 2)
            yaw = lerp(PAT_NOOB_YAW, -150, k3) + lerp(0, -22, ss(b("reveal"), b("reveal") + 0.6, t))
            pz = merge(NOOB_REST, {"head_turn": -68 * k1 * (1 - k3), "chest_twist": -24 * k1 * (1 - k3),
                                   "chest_lean": -6 * fl + 1.2 * math.sin(t * 8) * ss(ig + 1.6, b("reveal"), t),
                                   "head_nod": -5 * fl, "arm_sl": {"out": 4 + 10 * fl}, "arm_sr": {"out": 4 + 10 * fl}})
            face = mixf(NOOB_GRIN, NOOB_SHOCK, ss(ig + 0.1, ig + 0.45, t))
            face["both_open"] = 1.0
            # drawn a slow step toward it (the one who touches weird blocks), out of Steve's close-up
            p, _, ph, kw = move(E, at, NOOB_FWD, ig + 1.4, b("reveal") + 0.3, t, speed=1.6)
            loc = p
            pz = merge(pz, walk(ph, kw * 0.5, steve=False))
    if t < b("ignite") and blink(t, 3.0, 0.4) > 0.3:
        face = dict(face)
        face["both_open"] = max(0.05, 1 - blink(t, 3.0, 0.4))
    M.set_noob(E, loc, yaw, pz, face, t)


def noob_see_cam(E):
    """1C: front three-quarter on the Noob at NOOB_SEE looking at the arch (his eyes just past the lens)."""
    head = G(E, *NOOB_SEE) + Vector((0, 0, 1.72))
    d = (Vector((0.0, 4.6, head.z)) - head)
    d.z = 0
    d.normalize()
    r = d.copy()
    r.rotate(Euler((0, 0, math.radians(30))))                      # just off his eyeline (clear of the frame)
    return head + r * 2.0 + Vector((0, 0, -0.08)), head + Vector((0, 0, -0.1))


def patch_now(E, t, hidden=False):
    from patch import set_patch
    PA = E.PA
    if hidden:
        PA.root.location = (0, 0, -300)
        PA.glow.data.energy = 0.0
        return
    land = G(E, 0.1, 1.2) + Vector((0, 0, 2.3))
    side = G(E, 3.15, 1.95) + Vector((0, 0, 1.85))                   # beside the Noob's head, in open air
    face_cam = 0.5                                                 # how much of him turns to the front (3/4)
    if t < b("dissolve", 1):                                      # v3: the opening (movie_ep08_open)
        p, tgt = O.patch_open(E, t)
        if t < b("tumble") + 0.9:
            u = ss(0.0, b("tumble") + 0.9, t)
            wob = 24 * math.exp(-u * 3) * math.sin(t * 14)
            PA.root.location = p
            PA.root.rotation_euler = (math.radians(wob), math.radians(-wob * 0.7), math.radians(20 + 260 * (1 - u)))
        else:
            PA.root.location = p
            y1 = yaw_to((p.x, p.y), (tgt.x, tgt.y))
            dy = ((0.0 - y1 + 180) % 360) - 180
            PA.root.rotation_euler = (math.radians(-6), 0, math.radians(y1 + dy * 0.35))
    elif t < b("tumble") + 1.0:                                   # wobbling out of the warp, steadying
        u = ss(0.0, b("tumble") + 1.0, t)
        p = land + Vector((0, 0, 1.4 * (1 - u)))
        wob = 22 * math.exp(-u * 3) * math.sin(t * 14)
        PA.root.location = p
        PA.root.rotation_euler = (math.radians(wob), math.radians(-wob * 0.7), math.radians(20 + 200 * (1 - u)))
    else:
        if t < b("back", 1):
            p = land.lerp(side, ss(b("walk"), b("walk") + 2.5, t))
            tgt = G(E, *VINE_S) + Vector((0, 0, 1.8)) if t > b("vines") else G(E, *LAND_N) + Vector((0, 0, 1.0))
            if t >= b("noob_portal") - 0.6:
                tgt = G(E, 0.0, 4.6) + Vector((0, 0, 2.4))
        else:
            p = PATCH_T.lerp(PATCH_BACK, ss(b("ignite") + 0.1, b("ignite") + 0.9, t))
            p = p + Vector((0, 0, E.ground(p.x, p.y)))
            who = "steve" if (b("steve_cost") <= t < b("think")) or b("steve_same") <= t < b("steve_same", 1) else "noob"
            tgt = G(E, *(STEVE_T if who == "steve" else NOOB_T)) + Vector((0, 0, 1.6))
            if t >= b("ignite") + 0.3:
                tgt = PORTAL_AT + Vector((0, 0, 2.5))
                face_cam = 0.5 * (1 - ss(b("ignite") + 0.3, b("ignite") + 1.5, t))
        p = p + Vector((0, 0, 0.05 * math.sin(t * 2.3) + 0.02 * math.sin(t * 5.1 + 1)))
        PA.root.location = p
        y1 = yaw_to((p.x, p.y), (tgt.x, tgt.y))
        dy = ((0.0 - y1 + 180) % 360) - 180                            # toward facing the front cameras
        PA.root.rotation_euler = (math.radians(-6), 0, math.radians(y1 + dy * face_cam))
    vals = {"open": max(0.05, 1 - blink(t, 2.8, 0.9)), "look_x": 0.0, "look_y": 0.0, "squint": 0.0, "wide": 0.0,
            "glitch": 0.0, "scan": 0.0, "smile": 0.0, "sad": 0.0}
    if t >= b("ignite") + 0.2:
        vals["wide"] = ss(b("ignite") + 0.2, b("ignite") + 0.5, t)
        vals["open"] = 1.0
    elif b("back", 1) <= t:
        vals["sad"] = 0.25 * (1 - ss(b("noob_blocks"), b("steve_same"), t))
        vals["smile"] = 0.3 * ss(b("noob_kinda"), b("warm"), t)
    elif b("noob_portal") - 0.5 <= t:
        vals["wide"] = 0.6
    set_patch(PA, vals)
    PA.glow.data.energy = 10.0


def overgrowth(E, t, past):
    ig = b("ignite")
    burn = 0.0 if past else ss(ig + 0.05, ig + 0.9, t)          # the plasma burns the overgrowth off the frame
    for i, o in enumerate(E.moss):
        o.hide_render = past or burn >= 0.999
        k = max(1e-3, 1 - ss(0.1 * (i % 4) / 4, 0.75 + 0.25 * (i % 3) / 3, burn))
        o.scale = (k, k, k)
    O.vines_now(E, t, past, burn)


def portal(E, t, past):
    P = E.P
    for k, ob in enumerate(P.blocks):
        ob.location = Vector(ob["home"])
        ob.scale = (1, 1, 1)
        ob.hide_render = False
    mem = P.membrane
    E.flow.inputs[1].default_value = (0.05 * t, 0.03 * t, 0.0)
    E.glimpse.hide_render = True
    E.glimpse_mat.node_tree.nodes[E.glimpse_mat["fac"]].inputs["Fac"].default_value = 0.0
    for ob, *_ in E.ring:
        ob.location = (0, 0, -400)
    for c1, c2, *_ in E.crack:
        c1.location = c2.location = (0, 0, -400)
    for ob in E.csparks:
        ob.location = (0, 0, -400)
    P.light.data.color = VIOLET
    if past:
        blk = P.blocks[LAST_BLOCK]
        p0 = b("place")
        snap = p0 + 0.58                                                   # v4: the block leaves his hand
        seat = p0 + 0.9                                                    # ...and seats (the sound's thunk)
        hand = getattr(E, "hand_now", None)
        home = Vector(blk["home"])
        if t < snap and hand is not None:                                  # held: small, as items are held
            blk.location = P.root.matrix_world.inverted() @ hand
            blk.scale = (0.32,) * 3
            blk.hide_render = False
        elif t < seat + 0.12 and hand is not None:                         # pushed from his hand into the gap,
            u = O.sss(snap, seat, t)                                       # growing as it goes; a little bump
            hl = P.root.matrix_world.inverted() @ hand
            blk.location = hl.lerp(home, u)
            bump = 0.07 * math.sin(math.pi * ss(seat, seat + 0.12, t))
            blk.scale = (lerp(0.32, 1.0, u) * (1 + bump),) * 3
            blk.hide_render = False
        else:
            blk.location = home
            blk.scale = (1.0,) * 3
        fl = b("flare")
        k = ss(fl, fl + 0.25, t)
        mem.hide_render = k <= 0
        surge = math.exp(-max(0.0, t - fl - 0.15) / 0.5) if t >= fl else 0.0
        E.power.inputs[2].default_value = 0.42 + 2.2 * surge
        face_shot = which(t, past_shots()) in ("face", "face2")
        P.light.data.energy = (110 if face_shot else 260) * k * (1 + 0.6 * surge)
        g0 = b("steve_first") + 0.7                                         # the hazy glimpse of the obby, ~3 s
        g = ss(g0, g0 + 0.6, t) * (1 - ss(g0 + 2.4, g0 + 3.1, t))
        g *= 0.75 + 0.25 * math.sin(t * 9.0) * math.sin(t * 3.7 + 1)        # shimmering in the swirl
        E.glimpse.hide_render = g < 0.01
        E.glimpse_mat.node_tree.nodes[E.glimpse_mat["fac"]].inputs["Fac"].default_value = 0.3 * g
        mp = E.glimpse_mat.node_tree.nodes[E.glimpse_mat["map"]]
        mp.inputs["Location"].default_value = (0.03 * math.sin(t * 1.7), 0.06 * (t - g0) * 0.2, 0)
        st = ss(g0 + 2.2, g0 + 3.0, t)                                       # then dark static ripples the edges
        if st > 0:
            for i, (ob, x, z, ph) in enumerate(E.ring):
                j = 0.03 * math.sin(t * 23 + ph * 7)
                on = math.sin(t * 17 + ph * 5) > -0.1
                ob.location = PORTAL_AT + Vector((x + j, -0.05, z + 0.03 * math.sin(t * 19 + ph)))
                ob.scale = (st * (1.3 if on else 0.4),) * 3
        return
    ig = b("ignite")
    k = ss(ig, ig + 0.4, t)
    mem.hide_render = k <= 0
    E.power.inputs[2].default_value = 0.42 + 0.9 * math.exp(-max(0.0, t - ig) / 0.6) * (t >= ig)
    full = ss(b("reveal") - 0.1, b("reveal") + 0.8, t)
    shot = which(t)
    soft = {"two": 0.55, "blaze": 0.34, "wide": 0.2, "steve_close": 0.14, "crack": 0.6}.get(shot, 0.6)
    P.light.data.energy = 900 * k * lerp(0.6, 1.0, full) * soft
    P.light.data.color = tuple(lerp(x, y, full) for x, y in zip(VIOLET, (0.5, 0.28, 1.0))) if shot == "crack" else \
        ((0.25, 0.35, 1.0) if shot == "steve_close" else (0.36, 0.34, 1.0) if shot in ("blaze", "wide") else VIOLET)   # never pink
    c0 = b("crack") + 0.1
    if t >= c0:                                                             # the fracture rips across
        grow = 1.6 * ss(c0, c0 + 0.4, t) ** 0.7 * 1.4
        pulse = 1 + 0.35 * math.exp(-(t - c0) / 0.25) + 0.12 * math.sin(t * 31)
        for c1, c2, mid, ang, ln, w, dist in E.crack:
            if dist > grow:
                continue
            frac = min(1.0, (grow - dist) / max(ln, 1e-3))
            p = PORTAL_AT + Vector((mid.x, -0.06, mid.z))
            for ob, wk, dy in ((c1, 1.0, -0.02), (c2, 1.8, 0.0)):
                ob.location = p + Vector((0, dy, 0))
                ob.rotation_euler = (0, -ang, 0)
                ob.scale = (ln * frac * 1.04, 0.03 * wk, w * wk * pulse)
        E.power.inputs[2].default_value += 0.3 * math.exp(-(t - c0) / 0.35)  # the plasma flinches around it
        rnd = random.Random(33)
        o = PORTAL_AT + Vector((E.crack_origin.x, -0.08, E.crack_origin.z))
        for i, ob in enumerate(E.csparks):
            dt = t - c0 - 0.04 * (i % 6)
            v = Vector((rnd.uniform(-2.2, 2.2), rnd.uniform(-1.6, -0.3), rnd.uniform(-1.0, 2.0)))
            if 0 <= dt < 0.6:
                ob.location = o + v * dt + Vector((0, 0, -4.9 * dt * dt))
                ob.scale = ((1 - dt / 0.6) * 1.2 + 0.1,) * 3


def light(E, t, past):
    from world import set_sky, set_sun
    W = E.W
    W.clouds.hide_render = True
    # v3: the dusk talk was too dark on a phone (brightness ~27/255): a half stop up as the light falls, eased in
    # after the memory, easing back for the ignition (the blaze carries the light then)
    bpy.context.scene.view_settings.exposure = -0.1 + (0.0 if past else
        0.9 * ss(b("back", 1), b("back", 1) + 4.0, t) * (1 - 0.75 * ss(b("ignite"), b("reveal", 1), t)))   # v3c: +0.35
    if past:
        set_sky(W, MEMORY)
        set_sun(W, 71, 9, 2.2, (0.72, 0.8, 1.0))
        E.key.data.energy = 170
        E.key.data.color = (0.75, 0.85, 1.0)
        return
    tw = ss(0.0, b("step"), t)
    look = M.mix_look(SUNSET, TWILIGHT, tw)
    ig = b("ignite")
    sk = ss(ig, b("reveal", 1), t)
    if sk > 0:
        look = M.mix_look(look, STORM, sk)
    set_sky(W, look)
    el = key_interp(SUN_KEYS, t)
    en = 6.6 * max(0.0, min(1.0, el / 6.0)) + 0.15
    col = tuple(lerp(c, w, ss(0, b("step"), t)) for c, w in zip(SUN_COL, (0.62, 0.7, 1.0)))
    if sk > 0:                                                    # ending on ep10_entrance's sun (71, 16, 1.5 violet)
        el, en = lerp(el, 16, sk), lerp(en, 1.5, sk)
        col = tuple(lerp(c, w, sk) for c, w in zip(col, (0.8, 0.66, 1.0)))
    set_sun(W, 71, el, en, col)
    # the character key: warm golden fill in the sunset, cool in the dusk; on the ignition it gives way to the
    # portal's light behind them (a faint cool fill stays, so their faces never go black)
    E.key.data.energy = lerp(460, 360, tw) * lerp(1.0, 0.45, ss(ig - 0.1, ig + 0.6, t))   # v3c: a brighter dusk key
    E.key.data.color = tuple(lerp(c, w, tw) for c, w in zip((1.0, 0.84, 0.64), (0.62, 0.7, 1.0)))


def past_steve(E, t):
    """Before he met them: the last block, the flint and steel, the flare, stepping back; still breathing, his
    weight moving, a hand rising toward it."""
    p0, fl0, fa = b("place"), b("flint"), b("flare")
    blk_home = E.P.root.matrix_world @ Vector(E.P.blocks[LAST_BLOCK]["home"])
    face_pt = blk_home + Vector((0, -0.5, 0))                       # the block's front face
    E.flint.location = (0, 0, -400)
    if t < fl0 - 0.45:
        y = yaw_to(PAST_S, (face_pt.x, face_pt.y))
        lift = 0.55 + 0.45 * ss(p0 + 0.05, p0 + 0.45, t)            # v3c: in his hand from the first frame, brought up
        reach = ss(p0 + 0.3, p0 + 0.62, t) * (1 - ss(p0 + 1.0, p0 + 1.4, t))
        look = ss(p0 + 0.2, p0 + 0.6, t)                            # his eyes go from the block in his hand to its gap
        pz = merge(RELAX, {"arm_sr": {"fwd": lerp(lerp(10, 55, lift), 78, reach), "out": 4, "elbow": lerp(70, 10, reach) * lift},
                           "chest_lean": 6 * reach + breath(t), "head_nod": lerp(12, -10, look) + 3 * reach,
                           "head_turn": lerp(-10, 0, look),
                           "foot_sr": {"y": 0.22 * reach}})
        face = dict(STEVE_AWE)                                      # v4: alert, the eyes open: the last block
        face.update({"both_py": lerp(-0.12, 0.15, look), "both_px": lerp(-0.2, 0.1, look), "both_to": 0.3, "both_tm": 0.25})
        face["both_open"] = blink(t, p0 + 1.25, 0.07)
        M.set_steve(E, G(E, *PAST_S), y, pz, face, t)
        bpy.context.view_layer.update()
        E.hand_now = P6._steve_hand(E.S, "sr")
        return
    if t < fa + 0.05:                                             # to the opening's foot; leaning over the sill
        p, y, ph, k = move(E, PAST_S, PAST_FLINT, fl0 - 0.45, fl0 + 0.3, t, speed=2.2)   # v3e: on his way at the cut
        lean = ss(fl0 + 0.4, fl0 + 0.7, t)
        wind = strike = 0.0
        for st in STRIKES:                                          # wind up, the strike down across the steel
            wind += math.exp(-((t - (fl0 + st - 0.09)) / 0.06) ** 2)
            strike += math.exp(-((t - (fl0 + st)) / 0.04) ** 2)
        pz = merge(RELAX, walk(ph, k), {"chest_lean": 16 * lean + breath(t), "head_nod": 9 * lean - 2 * strike,
                                        "head_tilt": 4 * lean,
                                        "arm_sr": {"fwd": 56 * lean + 16 * wind - 12 * strike, "out": 2 - 6 * strike,
                                                   "elbow": 28 * lean + 14 * wind},
                                        "arm_sl": {"fwd": 50 * lean, "out": -6 * lean, "elbow": 30 * lean}})
        y_pl = yaw_to(PAST_S, (face_pt.x, face_pt.y))                 # v3e: from facing the block he set...
        y = y_pl + O.wrap(y - y_pl) * ss(fl0 - 0.45, fl0 - 0.3, t)
        y = y + O.wrap(180 - y) * ss(fl0 + 0.05, fl0 + 0.4, t)       # ...the short way round (never his back)
        reach = ss(p0 + 0.3, p0 + 0.62, t) * (1 - ss(p0 + 1.0, p0 + 1.4, t))   # the placing arm, still coming down
        ca = 1 - ss(fl0 - 0.45, fl0 - 0.1, t)
        pz["arm_sr"]["fwd"] = lerp(pz["arm_sr"]["fwd"], lerp(55, 78, reach), ca)
        pz["arm_sr"]["elbow"] = lerp(pz["arm_sr"]["elbow"], lerp(70, 10, reach), ca)
        pz["head_nod"] = lerp(pz["head_nod"], -10 + 3 * reach, ca)
        face = mixf(STEVE_FLAT, {"both_to": 0.05, "both_tm": -0.2, "m_w": 0.9, "m_arch": 0.12}, 0.7 * lean)
        face["both_py"] = -0.3 * lean
        face["both_open"] = 1 - 0.5 * max(math.exp(-((t - (fl0 + st)) / 0.05) ** 2) for st in STRIKES)
        M.set_steve(E, p, y, pz, face, t)
        bpy.context.view_layer.update()
        h = P6._steve_hand(E.S, "sr")
        E.flint.location = h
        E.flint.rotation_euler = (math.radians(-30), 0, math.radians(180))
        E.hand_now = h
        return
    u = ss(fa + 0.15, fa + 1.3, t)                                # stepping back in quiet awe
    p = G(E, lerp(PAST_FLINT[0], PAST_BACK[0], u), lerp(PAST_FLINT[1], PAST_BACK[1], u))
    ph = (t - fa) * 1.8 * 2 * math.pi
    k = 1.0 if fa + 0.15 < t < fa + 1.3 else 0.0
    lean = 0.62 * (1 - ss(fa, fa + 0.22, t))                     # the flare: he recoils past upright, then settles
    lean -= 10 / 26 * math.sin(math.pi * ss(fa + 0.05, fa + 0.75, t))
    hand = ss(b("steve_first") + 0.6, b("steve_first") + 1.6, t) * (1 - ss(b("patch_started"), b("awe"), t))
    shift = ss(b("steve_first") + 2.2, b("steve_first") + 3.2, t)                 # half a step in, drawn to it
    p = p + Vector((0, 0.18 * shift, 0))
    pz = merge(RELAX, walk(-ph, 0.6 * k), {"chest_lean": 26 * lean + breath(t, 1.3), "head_nod": lerp(-8, 18, max(0.0, lean)),
                                           "head_tilt": 6 * ss(fa + 1.5, fa + 2.5, t) * math.sin(t * 0.5 + 1),
                                           "arm_sr": {"fwd": 34 * hand, "elbow": 25 * hand},
                                           "foot_sl": {"y": 0.12 * shift}})
    face = mixf(STEVE_FLAT, STEVE_AWE, ss(fa, fa + 0.4, t))
    if blink(t, 3.4, 0.3) > 0.3:
        face["both_open"] = max(0.05, 1 - blink(t, 3.4, 0.3))
    M.set_steve(E, p, 180 + 6 * math.sin(t * 0.4), pz, face, t)


def sparks(E, t):
    rnd = random.Random(9)
    s0s = [b("flint") + st for st in STRIKES]
    h = getattr(E, "hand_now", None)
    origin = (h + Vector((0, 0.05, -0.05))) if h is not None else PORTAL_AT + Vector((0.3, -0.45, 1.05))
    for i, ob in enumerate(E.sparks):
        s0 = s0s[i % 3]
        v = Vector((rnd.uniform(-1.2, 1.2), rnd.uniform(0.2, 1.4), rnd.uniform(0.4, 1.9)))   # out over the sill
        dt = t - s0
        if 0 <= dt < 0.45 and t < b("flare"):
            ob.location = origin + v * dt + Vector((0, 0, -4.9 * dt * dt))
            ob.scale = ((1 - dt / 0.45) + 0.2,) * 3
        else:
            ob.location = (0, 0, -400)


# ------------------------------------------------------------------ cameras
def _head(E, who):
    bpy.context.view_layer.update()
    return P6._head(E.S.face, E.S.holder) if who == "steve" else P6._head(E.N.face)


def _face_dir(E):
    """Where Steve's face points (flat): the face mesh's -y, through the head and body."""
    bpy.context.view_layer.update()
    m = (E.S.holder.matrix_world @ E.S.face.matrix_world).to_3x3()
    n = m @ Vector((0, -1, 0))
    n.z = 0
    return n.normalized()


def _over(E, who, other, dist, side_deg, lens, fstop, dz=-0.05):
    """A close shot on `who`, from the front (the side away from the portal), `side_deg` off his line to `other`."""
    h, o = _head(E, who), _head(E, other)
    d = Vector((o.x - h.x, o.y - h.y, 0)).normalized()
    best = None
    for s in (1, -1):
        r = d.copy()
        r.rotate(Euler((0, 0, math.radians(s * side_deg))))
        loc = h + r * dist + Vector((0, 0, dz))
        if best is None or loc.y < best.y:
            best = loc
    return best, h + Vector((0, 0, -0.12)), lens, fstop, (h - best).length


def camera(E, t, shot, layer):
    from ep10_p2_omg import handheld
    if layer == "past":
        ps = which(t, past_shots())
        if ps == "place":                                        # from beside the frame: his face, the block popping in
            u = ss(b("dissolve"), b("flint"), t)
            g0 = G(E, *PAST_S)                                        # beside the frame, behind its plane
            # v4: from the column's face beside the gap: his face over the block, the block pushed into the
            # gap in one readable move
            loc = G(E, -0.45, 2.55) + Vector((0.1 * u, 0.12 * u, 2.05))      # front left of the frame: the column whole,
            look = G(E, 1.6, 4.35) + Vector((0, 0, 1.75))                 # the gap in it at his chest, his face over it
            lens = 30
            lens, fs, fd, sh = lens, 6.0, None, 0.04
        elif ps == "flint":                                      # in profile: the strike, the sparks, the flare
            u = ss(b("flint") - 0.1, b("flare"), t)                       # v3c: from behind the frame, through the
            loc = G(E, 0.55, 7.6) + Vector((-0.2 * u, -0.45 * u, 1.3))       # opening, low: his face over the sill,
            look = G(E, 0.3, 3.9) + Vector((0, 0, 1.25 + 0.08 * u))         # both hands, the sparks toward us
            lens, fs, fd, sh = 30, 5.0, None, 0.03
        elif ps == "side":                                       # beside the frame: his profile, the portal at the right
            u = ss(b("flare") + 0.3, b("patch_started", 1) - 0.5, t)        # v3e: cut once he has recoiled
            loc = G(E, 3.6, 2.5) + Vector((-0.45 * u, 0.15 * u, 2.1))         # v5: back to v3f's (the portal whole, the obby glimpse)
            look = G(E, -0.2, 3.7) + Vector((0, 0, 2.05))
            lens, fs, fd, sh = 26, 5.0, None, 0.03
        elif ps == "face2":                                      # his face in the violet, the portal behind the lens
            h = _head(E, "steve")
            u = ss(b("patch_started", 1) - 0.5, b("back", 1), t)
            loc = h + Vector((-0.75, 1.5 - 0.15 * u, 0.0))             # in the opening: the membrane behind the lens
            look = h + Vector((0, 0, 0.12))                              # (_head is his neck: the whole head in frame)
            lens, fs, fd, sh = 40, 2.8, None, 0.03
        elif ps in ("face", "face2"):                            # his face in the violet, the portal behind the lens
            h = _head(E, "steve")
            u = ss(b("steve_first"), b("steve_first") + 1.4, t) if ps == "face" else ss(b("patch_started", 1), b("back", 1), t)
            loc = h + Vector((0.45, 1.35 - 0.2 * u, -0.1))
            look = h + Vector((0, 0, -0.1))
            lens, fs, fd, sh = 55, 2.4, None, 0.035
        else:                                                    # over his shoulder: the glimpse in the swirl
            u = ss(b("steve_first") + 1.4, b("patch_started", 1), t)
            h = _head(E, "steve")
            loc = h + Vector((-0.75 + 0.15 * u, -1.8 + 0.35 * u, 0.15))
            look = PORTAL_AT + Vector((0, 0, 2.45))
            lens, fs, fd, sh = 36, 3.5, None, 0.03
    elif shot in ("arrive", "push", "spot", "walk", "vines", "vines_in", "noob_see", "stare"):
        if shot in ("noob_see", "push"):
            E.noob_head = _head(E, "noob")
        if shot == "spot":
            E.steve_head = _head(E, "steve")
        loc, look, lens, fs, fd, sh, kick = O.cam_open(E, t, shot)
    elif shot == "land":                                          # from the open side of the clearing: the far peaks
        u = ss(0.0, b("walk"), t)
        loc = G(E, 7.2, -0.6) + Vector((-0.5 * u, 0.4 * u, 2.6 - 0.3 * u))
        look = G(E, -0.2, 3.0) + Vector((0, 0, 2.0))
        lens, fs, fd, sh = 24, 9.0, None, 0.05
    elif shot == "vines":                                         # front-left of the arch: Steve's hands in the vines
        u = ss(b("walk"), b("noob_portal") - 0.4, t)        # from inside the dark opening: the vines part on his face
        loc = G(E, 0.35, 6.3) + Vector((-0.1 * u, -0.35 * u, 2.0))
        look = G(E, 0.0, 3.2) + Vector((0, 0, 1.75))
        lens, fs, fd, sh = 28, 5.6, 2.6, 0.04
    elif shot == "noob_see":
        loc, look = noob_see_cam(E)
        u = ss(b("noob_portal") - 0.4, b("dissolve", 1), t)
        loc = loc + (look - loc).normalized() * 0.3 * u               # a slow creep in
        lens, fs, fd, sh = 40, 2.8, None, 0.05
    elif shot in ("noob_hurt", "noob_smile"):
        loc, look, lens, fs, fd = _over(E, "noob", "steve", 2.3, 40, 50, 2.8)
        u = ss(b("back", 1), b("guilt"), t) if shot == "noob_hurt" else ss(b("think"), b("step"), t)
        loc = loc + (look - loc).normalized() * 0.25 * u
        sh = 0.05
    elif shot == "steve":                                         # wider round him: the Noob's shoulder out of frame
        loc, look, lens, fs, fd = _over(E, "steve", "noob", 2.7, 50, 45, 2.4, dz=-0.12)
        look = look + Vector((0, 0, 0.26))                             # v3c: eye level, nearer his eyeline: the face, not the hair
        rt = (look - loc).cross(Vector((0, 0, 1))).normalized()
        look = look - rt * 0.16                                        # panned off the Noob (at screen right)
        u = ss(b("guilt"), b("think"), t)
        loc = loc + (look - loc).normalized() * 0.25 * u               # a slow creep in
        sh = 0.04
    elif shot == "two":                                           # one front two-shot: the pat, then the glow behind
        u = ss(b("step"), b("ignite"), t)
        v = ss(b("ignite") + 0.05, b("ignite") + 1.2, t)              # v3e: pulled back and up as it ignites: the whole
        loc = G(E, -0.05, -1.6) + Vector((0.0, 0.55 * u - 1.3 * v, 1.65 + 0.45 * v))   # blazing frame behind them,
        look = G(E, -0.05, 2.4) + Vector((0, 0, 1.75 + 0.6 * v))                     # their faces lit from behind
        lens, fs, fd, sh = lerp(34, 30, v), 4.5, None, 0.035 + 0.35 * math.exp(-((t - b("ignite")) / 0.12) ** 2)
    elif shot == "blaze":                                         # v3c: beside the frame, the light behind the lens:
        u = ss(b("ignite") + 1.2, b("reveal"), t)                    # v4: the reverse, cut on their turn, from in front of
        hn, hs = _head(E, "noob"), _head(E, "steve")                  # the membrane's right half: both faces in its light,
        mid = hn.lerp(hs, 0.45)                                       # held between them as the Noob steps in (never
        loc = G(E, 0.7, 4.32) + Vector((-0.1 * u, -0.05 * u, 1.5))    # the corner, never under the meter)
        look = Vector((mid.x, mid.y, mid.z + 0.05))
        lens, fs, fd, sh = 24, 4.0, None, 0.035
    elif shot == "wide":                                          # v4: the Noob drawn toward it: his face, close, from
        u = ss(b("reveal"), b("steve_didnt"), t)                     # his left front (a new angle and size after the
        h = _head(E, "noob") + Vector((0, 0, 0.12))                     # reverse: no jump cut), the same side of the line
        loc = h + Vector((1.25 - 0.1 * u, 1.25 - 0.1 * u, 0.02))
        look = h + Vector((0.0, 0.0, -0.16))
        lens, fs, fd, sh = 45, 2.8, (h - loc).length, 0.03
    elif shot == "steve_close":                                   # his face in the violet, the portal behind the lens
        h = _head(E, "steve")
        u = ss(b("steve_didnt"), b("dread"), t)
        a = math.radians(166 + 28)                                      # v3e: from his facing (yaw 166), on his left:
        n = Vector((math.sin(a), -math.cos(a), 0))                        # never across the Noob (he steps in on his right)
        loc = h + n * (1.95 - 0.15 * u) + Vector((0, 0, 0.08))         # (further would be inside the frame)
        rt = (h - loc).cross(Vector((0, 0, 1))).normalized()          # v3c: panned off the Noob (screen left), longer lens:
        look = h + Vector((0, 0, 0.02)) + rt * 0.12                    # no yellow shoulder at the edge
        lens, fs, fd, sh = 56, 2.2, (h - loc).length, 0.03
    else:                                                         # 5D: the finale's first framing: the membrane close
        u = ss(b("dread"), b("crack", 1), t)
        loc = PORTAL_AT + Vector((-1.3 - 0.2 * (1 - u), -1.8 - 0.15 * (1 - u), 2.2))   # past them, the membrane close
        look = PORTAL_AT + Vector((0.1, 0.0, 2.45))
        lens, fs, fd, sh = 30, 2.8, None, 0.03 + 0.12 * math.exp(-((t - b("crack") - 0.1) / 0.1) ** 2) * (t > b("crack"))
    fd = fd if fd is not None else (look - loc).length
    y1, p1, r1 = handheld(t, sh)
    if layer != "past" and shot in ("arrive",):
        p1 += kick
        r1 += 0.5 * kick
    from mathutils import Quaternion
    E.cam.location = loc
    E.cam.rotation_mode = "QUATERNION"
    E.cam.rotation_quaternion = P6.look_quat(look - loc) @ Quaternion((0, 1, 0), math.radians(y1)) \
        @ Quaternion((1, 0, 0), math.radians(p1)) @ Quaternion((0, 0, 1), math.radians(r1))
    E.cam.data.lens = lens
    E.cam.data.clip_start = {"wide": 0.8, "crack": 0.4}.get(shot, 0.1)   # no grass blade against the lens
    E.cam.data.dof.use_dof = True
    E.cam.data.dof.focus_distance = fd
    E.cam.data.dof.aperture_fstop = fs
    if layer == "past":
        E.key.location = loc + Vector((-1.0, 0.0, 2.0))
    elif shot in ("wide", "crack"):
        E.key.location = Vector((0, 0, -50))
    else:
        E.key.location = loc + Vector((1.2, -0.4, 1.8))
    E.key.rotation_euler = (look - E.key.location).to_track_quat("-Z", "Y").to_euler()


# ------------------------------------------------------------------ a frame
def apply(E, t, layer=None):
    layer = layer or layer_at(t)
    shot = which(t)
    past = layer == "past"
    light(E, t, past)
    portal(E, t, past)
    if past:
        M.set_noob(E, Vector((0, 0, -500)), 0, {}, {}, t)
        patch_now(E, t, hidden=True)
        past_steve(E, t)
        sparks(E, t)
        portal(E, t, past)                                        # the block follows this frame's hand
        overgrowth(E, t, past)
    else:
        E.flint.location = (0, 0, -400)
        for ob in E.sparks:
            ob.location = (0, 0, -400)
        steve_now(E, t)
        bpy.context.view_layer.update()
        E.hands = {s: P6._steve_hand(E.S, s) for s in ("sl", "sr")}
        overgrowth(E, t, past)
        noob_now(E, t)
        patch_now(E, t)
        O.puffs_now(E, t, past)
    camera(E, t, "past" if past else shot, layer)
    E.flash = 1 - ss(0.0, b("wash", 1), t)                        # out of Ep7's cyan-white warp
    E.grade = ("past", 0, 0) if past else (("end", 0, 1) if shot == "crack" else
                                           ("now", 1 - ss(0.0, b("step"), t),
                                            0.45 if shot == "steve_close" else ss(b("ignite"), b("reveal", 1), t)))


def _clean_mist(mist_path, dst):
    """v3: the depth pass's anti-aliased edges against the sky hold in-between values that read as 'very far', so
    the haze lit every silhouette against the sky with a white outline. Each non-sky pixel takes the nearest depth
    around it (3x3) before the haze sees it; the sky is left as it is."""
    from PIL import Image
    if not mist_path or not os.path.exists(mist_path):
        return mist_path
    im = Image.open(mist_path)
    d = np.asarray(im)
    if d.ndim == 3:
        d = d[..., 0]
    top = 65535.0 if d.max() > 255 else 255.0
    x = d.astype(np.float32)
    p = np.pad(x, 2, mode="edge")                                 # v3e: 5x5 (the treetops' dotted fringe was wider)
    h, w = x.shape
    m = np.min(np.stack([p[i:i + h, j:j + w] for i in range(5) for j in range(5)]), axis=0)
    sky = x > 0.995 * top
    out = np.where(sky, x, m)
    Image.fromarray(out.astype(np.uint16) if top > 255 else out.astype(np.uint8)).save(dst)
    return dst


def finish(path, mist_path, grade, flash=0.0):
    from PIL import Image, ImageEnhance
    from ep09_new import finish as f9
    kind, g, s = grade
    clean = _clean_mist(mist_path, path[:-4] + "_mistclean.png")
    mist_path = clean
    if kind == "end":
        EN.finish(path, mist_path)
    else:
        f9(path, mist_path, {"g": g, "s": s})
    if clean and clean.endswith("_mistclean.png") and os.path.exists(clean):
        os.remove(clean)
    if kind == "past":                                            # the memory: cool, hazy, desaturated
        im = Image.open(path).convert("RGB")
        im = ImageEnhance.Color(im).enhance(0.45)
        a = np.asarray(im, np.float32) / 255.0
        a = a * np.array([0.86, 0.95, 1.1]) * 0.9 + np.array([0.05, 0.07, 0.11])
        Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(path)
    if flash > 0.001:                                             # Ep7's warp: cyan-white, fading onto the grass
        a = np.asarray(Image.open(path).convert("RGB"), np.float32) / 255.0
        k = flash ** 1.5
        a = a * (1 - k) + np.array([0.72, 0.97, 1.0]) * k
        Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(path)


# ------------------------------------------------------------------ render
def _render_one(E, f, t, layer, dst, mist_dir):
    sc = E.sc
    E.frame_t = t
    E.layer = layer
    sc.frame_set(f)
    apply(E, t, layer)
    sc.render.filepath = dst
    bpy.ops.render.render(write_still=True)
    cand = sorted((os.path.join(mist_dir, x) for x in os.listdir(mist_dir)), key=os.path.getmtime)
    finish(dst, cand[-1] if cand else "", E.grade, E.flash)
    for x in cand:
        os.remove(x)


def _render(E, frames, out):
    from PIL import Image
    sc = E.sc
    mist_dir = os.path.join(out, "_mist")
    os.makedirs(mist_dir, exist_ok=True)
    of = sc.compositing_node_group.nodes[sc["mist_node"]]
    of.directory = mist_dir + os.sep
    of.file_name = "m"
    bpy.app.handlers.frame_change_pre.clear()

    def handler(scene, depsgraph=None):
        apply(E, M._no_cross(E, (scene.frame_current + scene.frame_subframe - 1) / FPS), getattr(E, "layer", None))

    bpy.app.handlers.frame_change_pre.append(handler)
    d0, d1 = b("dissolve"), b("dissolve", 1)
    r0, r1 = b("back"), b("back", 1)
    for f in frames:
        dst = os.path.join(out, f"{f:04d}.png")
        if os.path.exists(dst) and not E.force:
            continue
        t = (f - 1) / FPS
        if d0 <= t < d1 or r0 <= t < r1:                          # a dissolve: both sides, blended
            a = ss(d0, d1, t) if t < d1 else 1 - ss(r0, r1, t)
            tmp = os.path.join(out, f"_now_{f:04d}.png")
            _render_one(E, f, t, "present", tmp, mist_dir)
            _render_one(E, f, t, "past", dst, mist_dir)
            im = Image.blend(Image.open(tmp).convert("RGB"), Image.open(dst).convert("RGB"), a)
            im.save(dst)
            os.remove(tmp)
        else:
            _render_one(E, f, t, None, dst, mist_dir)
        E.layer = None
        print("FRAME", f, flush=True)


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
    ap.add_argument("--every", type=int, default=1, help="every n-th frame only (a quick motion preview)")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    tl = json.load(open(a.timeline))
    B.update({k: tuple(v) for k, v in tl["beats"].items()})
    n_frames = int(round(tl["length"] * FPS))
    if a.list:
        print(json.dumps({"frames": list(range(1, n_frames + 1)), "count": n_frames}))
        return
    if a.times:
        frames = [int(round(float(x) * FPS)) + 1 for x in a.times.split(",")]
    else:
        frames = list(range(1, n_frames + 1, a.every))
        k, n = (int(x) for x in a.shard.split("/"))
        frames = frames[k::n] if a.every > 1 else frames[k * ((len(frames) + n - 1) // n):(k + 1) * ((len(frames) + n - 1) // n)]
    out = os.path.abspath(a.out_dir)
    os.makedirs(out, exist_ok=True)
    E = build(tl, a.tex_dir, a.assets, a.res, a.samples)
    E.force = bool(a.times)
    E.mouth = {}
    E.pat = None
    if not os.path.exists(a.voice):
        alt = os.path.join(os.path.dirname(a.voice), "audio.wav")
        a.voice = alt if os.path.exists(alt) else a.voice
    if os.path.exists(a.voice):
        from ep09_new import _lipsync
        mouth_tl = dict(tl, lines=[ln for ln in tl["lines"] if not ln.get("vo")])
        E.mouth = _lipsync(mouth_tl, a.voice)
    prepare(E)
    E.cuts = sorted(set(t0 for _, t0 in shots() if t0 > 0) | set(t0 for _, t0 in past_shots()[1:]))
    _render(E, frames, out)


if __name__ == "__main__":
    main()
