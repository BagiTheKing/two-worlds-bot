"""The movie, chapter 1, v10: "The Noob Who Punched a Tree" re-staged as cinema (16:9).

The creator's v10 spec, shot by shot: story/movie/ep01_v10_plan.md. The timing comes from the
v10 sound (movie/ep01_v10/timeline.json); nothing here holds a v7 time. The meadow, the oak and
the cast are chapter 0's (movie_ep00.build_forest) and chapter 1's (movie_ep01: the oak, its
breaking stages); this file adds the new staging, acting and cameras, the chips and chunks, the
gravity going wrong (petals and chips drifting up, the sun dimming), and the 3D rift with its eye.

  1 the arc from chapter 0's last frame: he steps up to the oak   2A the hero push-in: "One punch."
  2B the whip-pan: the haymaker, the thunk, the leaf   3 Steve arrives: "You need a tool."
  4 the reverse: "I'm a Roblox player."   5A the hooks   5B Steve, chips bouncing off him
  5C the uppercut, the hit-stop, the burst   6A the floating trunk: "Why is it floating?"
  6B Steve: "That's normal."   7 the gravity slips   8A the rift tears open   8B the eye

    python src/lookdev/movie_ep01_v10.py TIMELINE VOICE TEX ASSETS OUT [--shard k/n] [--res 1080]
        [--samples 32] [--times 0.5,3.6]
"""
import argparse
import json
import math
import os
import random
import sys

import bpy
import bmesh
from mathutils import Euler, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import movie_ep00 as M                                                # noqa: E402
import movie_ep01 as V                                                # noqa: E402
from ep10_entrance import FPS, lerp, ss                              # noqa: E402

B = M.B
b = V.b
_keys, _n, _yawto, _wrap = V._keys, V._n, V._yawto, V._wrap

NOOB0 = V.NOOB0                              # where chapter 0 leaves him
TALK = Vector((0.75, -0.25, 0.0))            # two steps on: where he sizes the oak up (and spots Steve)
HIT = Vector((1.28, 0.5, 0.0))               # one lunge on: where he punches (west of the trunk, centred on it, facing +x)
LAND = Vector((0.82, -0.05, 0.0))            # where the uppercut's hop lands him, back from the stump
STEVE_PATH = [M.STEVE_FAR, V.STEVE_AT, V.STEVE2]   # chapter 0 leaves Steve far off; he walks to the tree
STEVE_GO, STEVE_STOP_T = 0.9, 11.0            # he sets off; he stops (his last step is the sound's 10.86)
RIM = (1.0, 0.027, 0.913)                     # #FF2EF5 (linear)
HIT_STOP = 2.0 / FPS                          # the uppercut's hit-stop: 2 frames, then the burst
HEAD0 = Vector((0.083, -1.33, 1.769))         # his head at t=0 (chapter 0's last frame), over the ground
FIST_UP = 70.0                                # the uppercut's arm at the contact: the fist on the bottom log's bark


# ------------------------------------------------------------------ times from the sound
def hits():
    tl = B["_tl"]
    return [h for h in tl["impacts"] if b("turbo") <= h < b("turbo", 1)]


def t_burst():
    return b("final_hit") + HIT_STOP


def shot_list():
    return [("s1", 0.0), ("s2a", b("spot_steve")), ("s2b", b("one_punch") - 0.18), ("s3", b("steve_arrives")),
            ("s4", b("noob_turns")), ("s5a", b("turbo")), ("s5b", b("turbo") + 2.0), ("s5c", b("uppercut")),
            ("s6a", b("wait_timber")), ("s6b", b("steve_normal") - 0.18), ("s7", b("gravity")),
            ("s8a", b("rift")), ("s8b", b("steve_not"))]


def sss(a, c, x):
    """Smootherstep: an ease that starts and stops with no jerk (a camera's move out of a held frame)."""
    u = min(1.0, max(0.0, (x - a) / (c - a)))
    return u * u * u * (u * (6 * u - 15) + 10)


def which(t):
    bs = shot_list()
    for k, (n, t0) in enumerate(bs):
        t1 = bs[k + 1][1] if k + 1 < len(bs) else 1e9
        if t < t1:
            return n, t0, t1
    return bs[-1][0], bs[-1][1], 1e9


def ydir(yaw):
    """The ground direction a yaw faces (yaw 0 faces -y, 90 faces +x)."""
    a = math.radians(yaw)
    return Vector((math.sin(a), -math.cos(a), 0.0))


def flat(v):
    return Vector((v.x, v.y, 0.0))


def on_ground(E, p):
    return Vector((p.x, p.y, E.ground(p.x, p.y)))


# ------------------------------------------------------------------ Steve's walk
def _steve_len():
    return sum((c - a).length for a, c in zip(STEVE_PATH, STEVE_PATH[1:]))


def _speed(t):
    return ss(STEVE_GO, STEVE_GO + 0.7, t) * (1.0 - ss(STEVE_STOP_T - 0.45, STEVE_STOP_T, t))


_DIST = {}


def steve_dist(t):
    """How far he has walked by t (the speed eases in and out; the whole path by STEVE_STOP_T)."""
    if not _DIST:
        n = 2000
        dt = (STEVE_STOP_T - STEVE_GO) / n
        acc, tab = 0.0, []
        for i in range(n + 1):
            tab.append(acc)
            acc += _speed(STEVE_GO + (i + 0.5) * dt) * dt
        _DIST.update({"tab": tab, "dt": dt, "total": acc})
    if t <= STEVE_GO:
        return 0.0
    if t >= STEVE_STOP_T:
        return _steve_len()
    i = (t - STEVE_GO) / _DIST["dt"]
    k = int(i)
    tab = _DIST["tab"]
    v = tab[k] + (tab[min(k + 1, len(tab) - 1)] - tab[k]) * (i - k)
    return v / _DIST["total"] * _steve_len()


def steve_at(E, t):
    d = steve_dist(t)
    for a, c in zip(STEVE_PATH, STEVE_PATH[1:]):
        L = (c - a).length
        if d <= L:
            p = a.lerp(c, d / L)
            return on_ground(E, p), _yawto(a, c)
        d -= L
    a, c = STEVE_PATH[-2], STEVE_PATH[-1]
    return on_ground(E, c), _yawto(a, c)


# ------------------------------------------------------------------ the build
def build(tl, tex_dir, assets, res, samples):
    E = M.build_forest(tl, tex_dir, assets, res, samples, drop_trees=[(M.NEAR_OAK[0], M.NEAR_OAK[1])], clear=V.CLEAR)
    E.tl = tl
    g = E.ground
    E.noob0 = on_ground(E, NOOB0)
    E.talk = on_ground(E, TALK)
    E.hit = on_ground(E, HIT)
    E.land = on_ground(E, LAND)
    E.stop = on_ground(E, STEVE_PATH[-1])
    V._oak(E, assets)
    V._decal(E, assets)
    E.log_mat = E.log0.data.materials[0] if E.log0.data.materials else None
    _chips(E)
    _chunks(E)
    _leaf(E)
    _rift(E)
    _drift(E, assets)
    _branches(E)
    _lights(E)
    from props import sprite_item, hold
    pk = sprite_item("iron_pickaxe", os.path.join(assets, "mcprep", "resourcepacks", "mcprep_default", "assets",
                                                  "minecraft", "textures", "item"), px=0.072)
    hold(E.S.arm, pk, "sr", up=25, face=60, collection=[E.S.rig])
    E.pick = pk
    E.P.root.location = (0, 0, -500)                   # the portal: closed since chapter 0
    E.sun0 = E.W.sun.data.energy
    E.key0 = (E.key.data.energy, tuple(E.key.data.color))
    return E


def _cube(name, size, mat=None, color=None, emit=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (size, size, size)
    if mat is None and color is not None:
        mat = bpy.data.materials.new(name + "_m")
        mat.use_nodes = True
        bs = mat.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Roughness"].default_value = 0.8
        if emit:
            bs.inputs["Emission Color"].default_value = (*color, 1)
            bs.inputs["Emission Strength"].default_value = emit
    if mat is not None:
        ob.data.materials.append(mat)
    ob.location = (0, 0, -300)
    return ob


def _chips(E):
    """Wood chips knocked off the bark: one or two a hit; three of them fly at Steve (shot 5B) and bounce
    off his shoulder. They land and lie in the grass until the gravity slips (shot 7) and lifts them."""
    rng = random.Random(41)
    E.chips = []
    light = bpy.data.materials.new("chip_wood")              # fresh wood under the bark: lighter than his skin
    light.use_nodes = True
    lb = light.node_tree.nodes["Principled BSDF"]
    lb.inputs["Base Color"].default_value = (0.78, 0.58, 0.32, 1)
    lb.inputs["Roughness"].default_value = 0.8
    contact = E.tree_foot + Vector((-0.5, -0.15, 0.75))
    hs = hits()
    steve_k = {hs.index(h) for h in hs if h >= b("turbo") + 2.15}
    steve_k = sorted(steve_k)[::3][:3]
    for k, h in enumerate(hs):
        for j in range(1 if k % 2 else 2):
            at_steve = (j == 0 and k in steve_k)
            ob = _cube(f"chip_{k}_{j}", rng.uniform(0.11, 0.13) if at_steve else rng.uniform(0.06, 0.1),
                       light if (at_steve or j == 1) else E.log_mat)
            p0 = contact + Vector((0, rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.1)))
            c = {"ob": ob, "t0": h + 0.02, "p0": p0, "steve": at_steve, "s": ob.scale.x,
                 "w": Vector((rng.uniform(-14, 14), rng.uniform(-14, 14), rng.uniform(-14, 14))),
                 "rise": (rng.uniform(0.0, 1.6), rng.uniform(0.35, 0.8), rng.uniform(0, 6.3))}
            if at_steve:                      # at Steve's free (right) shoulder, 0.32 s away; it bounces off
                sp, _ = steve_at(E, c["t0"])
                yaw = _yawto(sp, E.tree_foot) + 8                  # as he stands in the turbo (steve())
                # the top-front of the shoulder, just outside it (its top is 1.465 m up, 0.4 m out)
                tgt = sp + Vector((0, 0, 1.465 + 0.07)) - ydir(yaw + 90) * 0.42 + ydir(yaw) * 0.12
                T = 0.32
                c["v"] = (tgt - p0 - Vector((0, 0, -0.5 * 9.81 * T * T))) / T
                c["t_hit"], c["tgt"] = c["t0"] + T, tgt
                c["v2"] = Vector((-c["v"].x * 0.1, -c["v"].y * 0.1, 1.0)) - ydir(yaw + 90) * 1.3 + ydir(yaw) * 0.25   # off, away from his head
                # the first bounce (v10's render) crossed his head; from shot 5C on (where it is already lying in the
                # grass, or out of frame) the chip keeps that path, so those frames stay as rendered
                c["v2_5c"] = Vector((-c["v"].x * 0.15, -c["v"].y * 0.15, 0.8)) + ydir(yaw + 60) * 0.9
            else:                             # out to the sides and back, past him
                a = math.radians(rng.uniform(100, 160) if (k + j) % 2 else rng.uniform(200, 260))
                sp_ = rng.uniform(1.6, 3.2)
                c["v"] = Vector((math.cos(a) * sp_, math.sin(a) * sp_, rng.uniform(1.2, 3.0)))
            E.chips.append(c)


def _chunks(E):
    """The burst: the log's chunks (tumbling, landing, rolling a little) and the one block that drops,
    small, spinning and bobbing over the grass (a Minecraft drop)."""
    rng = random.Random(5)
    E.chunks = []
    for k in range(9):
        s = rng.uniform(0.16, 0.3)
        ob = _cube(f"log_chunk_{k}", s, E.log_mat)
        a = math.radians(rng.uniform(-110, 110))            # east, north, south: away from the Noob (west)
        sp = rng.uniform(1.4, 3.0)
        v = Vector((math.cos(a) * sp, math.sin(a) * sp, rng.uniform(2.2, 4.0)))
        o = Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(0.2, 0.8)))
        w = Vector((rng.uniform(-10, 10), rng.uniform(-10, 10), rng.uniform(-10, 10)))
        E.chunks.append((ob, o, v, w, s, rng.uniform(0, 6.3)))
    E.drop = _cube("log_drop", 0.25, E.log_mat)


def _drift(E, assets):
    """What the gravity lifts in shot 7: cherry petals fallen in the grass round the two, the chips and
    a few small chunks; in shot 8A grass blocks far off are pulled up toward the tear."""
    rng = random.Random(77)
    pm = bpy.data.materials.new("petal")
    pm.use_nodes = True
    bs = pm.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (1.0, 0.52, 0.68, 1)
    bs.inputs["Roughness"].default_value = 0.6
    if "Subsurface Weight" in bs.inputs:
        bs.inputs["Subsurface Weight"].default_value = 0.0
    bs.inputs["Emission Color"].default_value = (1.0, 0.45, 0.62, 1)
    bs.inputs["Emission Strength"].default_value = 0.25
    E.petals = []
    cen = [E.land, E.stop, 0.5 * (E.land + E.stop)]
    for k in range(40):
        bpy.ops.mesh.primitive_plane_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"petal_{k}"
        ob.scale = (rng.uniform(0.05, 0.075), rng.uniform(0.035, 0.05), 1)
        ob.data.materials.append(pm)
        c = cen[k % 3]
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.3, 2.6)
        p = Vector((c.x + math.cos(a) * r, c.y + math.sin(a) * r, 0))
        p.z = E.ground(p.x, p.y) + 0.02
        E.petals.append({"ob": ob, "p0": p, "rise": (rng.uniform(0.0, 1.8), rng.uniform(0.3, 0.75), rng.uniform(0, 6.3)),
                         "rot0": (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(0, 6.3))})
        ob.location = (0, 0, -300)
    # grass blocks torn up toward the tear: out across the meadow below it, so 8A (looking up from the grass)
    # sees them rise into frame and 8B sees them go in
    gm = None
    try:
        from world import material
        T = getattr(E, "textures", None)
        if T is None:
            from world import bake_textures
            T = E.textures = bake_textures(assets)
        gm = material("torn_grass", T["grass_side"])
    except Exception as ex:                                      # noqa: BLE001
        print("torn grass: plain colour", ex)
    E.blocks = []
    c8 = _cam8a(E)[0]
    fwd = flat(E.rift_at - c8).normalized()
    side = Vector((-fwd.y, fwd.x, 0))
    for k in range(9):
        ob = _cube(f"torn_block_{k}", 1.0, gm, color=None if gm else (0.32, 0.55, 0.2))
        r = rng.uniform(9, 22)
        p = c8 + fwd * r + side * rng.uniform(-0.45, 0.45) * r
        p.z = E.ground(p.x, p.y) + 0.5
        E.blocks.append({"ob": ob, "p0": p, "t0": b("rift") + 0.3 + 0.22 * k + rng.uniform(0, 0.15),
                         "acc": rng.uniform(2.2, 3.6),
                         "w": Vector((rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5)))})


def _cam8a(E):
    """8A's camera: low in the meadow looking up at the tear (also where the branches are hung)."""
    loc = Vector((-1.2, -4.6, E.ground(-1.2, -4.6) + 0.45))
    return loc, E.tree_foot + V.CRACK


def _branches(E):
    """8A: dark cherry branches over the camera, at the top corners of the frame, clear of the tear; blossom
    clusters at their tips. Seen against the sky they are silhouettes. Only 8A sees them."""
    rng = random.Random(23)
    bark = bpy.data.materials.new("branch_bark")
    bark.use_nodes = True
    bb = bark.node_tree.nodes["Principled BSDF"]
    bb.inputs["Base Color"].default_value = (0.006, 0.004, 0.004, 1)
    bb.inputs["Roughness"].default_value = 1.0
    bb.inputs["Specular IOR Level"].default_value = 0.0
    bl = bpy.data.materials.new("branch_blossom")
    bl.use_nodes = True
    bb = bl.node_tree.nodes["Principled BSDF"]
    bb.inputs["Base Color"].default_value = (0.05, 0.01, 0.025, 1)          # blossoms against the light: dark plum
    bb.inputs["Roughness"].default_value = 1.0
    bb.inputs["Specular IOR Level"].default_value = 0.0
    loc, tgt = _cam8a(E)
    f = (tgt + Vector((0, 0, -7.0)) - loc).normalized()
    r = f.cross(Vector((0, 0, 1))).normalized()
    u = r.cross(f).normalized()
    tx, ty = 18.0 / 22.0, 10.125 / 22.0

    def at(sx, sy, d):
        return loc + f * d + r * (sx * d * tx) + u * (sy * d * ty)
    E.branches = []
    for (a, c_, d) in (((-1.25, 1.15), (-0.5, 0.62), 2.6), ((1.3, 1.2), (0.62, 0.7), 3.0), ((-1.3, 0.2), (-0.78, 0.5), 3.4)):
        pts = [at(lerp(a[0], c_[0], k / 5) + rng.uniform(-0.04, 0.04), lerp(a[1], c_[1], k / 5) + rng.uniform(-0.05, 0.05), d)
               for k in range(6)]
        for k in range(5):
            p0, p1 = pts[k], pts[k + 1]
            ob = _cube(f"branch_{len(E.branches)}", 1.0, bark)
            v = p1 - p0
            ob.scale = (0.07 * (1 - 0.12 * k), 0.07 * (1 - 0.12 * k), v.length * 1.08)
            ob.rotation_mode = "QUATERNION"
            ob.rotation_quaternion = v.to_track_quat("Z", "Y")
            ob.location = (p0 + p1) / 2
            E.branches.append(ob)
            if k >= 2:
                for _ in range(2):
                    q = p1 + Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(-0.15, 0.15)))
                    cl = _cube(f"blossom_{len(E.branches)}", rng.uniform(0.16, 0.3), bl)
                    cl.location = q
                    cl.rotation_euler = (rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0, 1))
                    E.branches.append(cl)
    for ob in E.branches:
        ob.visible_shadow = False
        ob.hide_render = True


def _leaf(E):
    """The one leaf that drops onto his head after the one punch."""
    bpy.ops.mesh.primitive_plane_add(size=1)
    ob = bpy.context.active_object
    ob.name = "the_leaf"
    ob.scale = (0.34, 0.23, 1)
    m = bpy.data.materials.new("leaf_m")
    m.use_nodes = True
    lb = m.node_tree.nodes["Principled BSDF"]
    lb.inputs["Base Color"].default_value = (0.55, 0.9, 0.1, 1)
    lb.inputs["Roughness"].default_value = 0.55
    lb.inputs["Emission Color"].default_value = (0.55, 0.9, 0.1, 1)
    lb.inputs["Emission Strength"].default_value = 0.6
    ob.data.materials.append(m)
    ob.location = (0, 0, -300)
    E.leaf = ob


def _emit_mat(name, color, strength, alpha_from_v=False, hot=None):
    """An emission material; with alpha_from_v the strip fades out across its width (uv v: 0 inner, 1 outer),
    from a hot core colour at the inner edge."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    if not alpha_from_v:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
        return m
    uv = nt.nodes.new("ShaderNodeUVMap")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs[0], sep.inputs[0])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    nt.links.new(sep.outputs[1], pw.inputs[0])
    pw.inputs[1].default_value = 0.6
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(pw.outputs[0], inv.inputs[1])
    if hot is not None:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        cr = nt.nodes.new("ShaderNodeMath")
        cr.operation = "POWER"
        nt.links.new(sep.outputs[1], cr.inputs[0])
        cr.inputs[1].default_value = 0.12                       # the hot core: only a thin line at the inner edge
        nt.links.new(cr.outputs[0], mix.inputs["Factor"])
        mix.inputs["A"].default_value = (*hot, 1)
        mix.inputs["B"].default_value = (*color, 1)
        nt.links.new(mix.outputs["Result"], em.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(inv.outputs[0], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def _static_mat(E, name, strength, depth_from_v=True):
    """The tear's cavity: dark violet walls (#0A0314) with the missing-texture checker flickering through
    static faintly on them (about 35%), only deep in (uv v: 0 at the rim, 1 at the back)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = 9.0
    ch.inputs["Color1"].default_value = (*RIM, 1)
    ch.inputs["Color2"].default_value = (0.004, 0.0, 0.008, 1)
    nt.links.new(tc.outputs["UV"], ch.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 60.0
    nz.inputs["Detail"].default_value = 0.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    if not hasattr(E, "static_w"):
        E.static_w = []
    vw = nt.nodes.new("ShaderNodeValue")
    E.static_w.append(vw)
    nt.links.new(vw.outputs[0], nz.inputs["W"])
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 0.35
    ramp.inputs["From Max"].default_value = 0.65
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 0.75
    nt.links.new(ch.outputs["Color"], mul.inputs["A"])
    nt.links.new(ramp.outputs["Result"], mul.inputs["B"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    st = nt.nodes.new("ShaderNodeMath")                  # 0.35 x strength x depth^2: nothing at the rim
    st.operation = "MULTIPLY"
    if depth_from_v:
        sq = nt.nodes.new("ShaderNodeMath")
        sq.operation = "POWER"
        nt.links.new(sep.outputs[1], sq.inputs[0])
        sq.inputs[1].default_value = 2.0
        nt.links.new(sq.outputs[0], st.inputs[0])
    else:
        st.inputs[0].default_value = 1.0
    st.inputs[1].default_value = 0.35 * strength
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(mul.outputs["Result"], em.inputs["Color"])
    nt.links.new(st.outputs[0], em.inputs["Strength"])
    wall = nt.nodes.new("ShaderNodeBsdfPrincipled")
    wall.inputs["Base Color"].default_value = (0.003, 0.001, 0.007, 1)
    wall.inputs["Roughness"].default_value = 0.9
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(wall.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


def _eye_mat():
    """The eye, drawn on a sphere in its own coordinates (+z looks out): a pale sclera, a glowing magenta
    iris with streaks, a black vertical slit pupil (its width a value set per frame)."""
    m = bpy.data.materials.new("rift_eye")
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])

    def math_(op, a, c=None):
        n_ = nt.nodes.new("ShaderNodeMath")
        n_.operation = op
        for i, x in enumerate((a, c)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n_.inputs[i].default_value = x
            else:
                nt.links.new(x, n_.inputs[i])
        return n_.outputs[0]

    x, y, z = sep.outputs[0], sep.outputs[1], sep.outputs[2]
    r = math_("SQRT", math_("ADD", math_("MULTIPLY", x, x), math_("MULTIPLY", y, y)))
    front = math_("GREATER_THAN", z, 0.0)
    iris = math_("MULTIPLY", math_("LESS_THAN", r, 0.47), front)
    slit = nt.nodes.new("ShaderNodeValue")
    slit.name = "slit"
    slit.outputs[0].default_value = 0.09
    pup = math_("MULTIPLY", math_("LESS_THAN", math_("ABSOLUTE", x), slit.outputs[0]),
                math_("MULTIPLY", math_("LESS_THAN", r, 0.44), front))
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ring = math_("MULTIPLY", r, 2.1)
    iris_col = nt.nodes.new("ShaderNodeMix")
    iris_col.data_type = "RGBA"
    nt.links.new(ring, iris_col.inputs["Factor"])
    iris_col.inputs["A"].default_value = (1.0, 0.55, 0.98, 1)
    iris_col.inputs["B"].default_value = (*RIM, 1)
    sc = nt.nodes.new("ShaderNodeMix")
    sc.data_type = "RGBA"
    nt.links.new(nz.outputs["Fac"], sc.inputs["Factor"])
    sc.inputs["A"].default_value = (0.78, 0.72, 0.86, 1)
    sc.inputs["B"].default_value = (0.55, 0.42, 0.66, 1)
    c1 = nt.nodes.new("ShaderNodeMix")
    c1.data_type = "RGBA"
    nt.links.new(iris, c1.inputs["Factor"])
    nt.links.new(sc.outputs["Result"], c1.inputs["A"])
    nt.links.new(iris_col.outputs["Result"], c1.inputs["B"])
    c2 = nt.nodes.new("ShaderNodeMix")
    c2.data_type = "RGBA"
    nt.links.new(pup, c2.inputs["Factor"])
    nt.links.new(c1.outputs["Result"], c2.inputs["A"])
    c2.inputs["B"].default_value = (0.0, 0.0, 0.0, 1)
    strength = math_("MULTIPLY", math_("ADD", math_("MULTIPLY", iris, 5.0), 0.9), math_("SUBTRACT", 1.0, pup))
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(c2.outputs["Result"], em.inputs["Color"])
    nt.links.new(strength, em.inputs["Strength"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m, slit


def _mesh(name, verts, faces, uvs=None, mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if uvs is not None:
        lay = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li, vi in zip(poly.loop_indices, poly.vertices):
                lay.data[li].uv = uvs[vi]
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat is not None:
        me.materials.append(mat)
    return ob


def _rift(E):
    """The tear: a jagged rim glowing #FF2EF5 (with cracks running out from it), a dark tunnel going back
    into the sky with the missing-texture checker flickering through static on its walls, obby platforms
    in silhouette deep inside, and the eye in its throat. Built round a root that faces the meadow; it
    opens by scaling the root."""
    rng = random.Random(9)
    E.rift_at = E.tree_foot + V.CRACK
    root = bpy.data.objects.new("rift_root", None)
    E.sc.collection.objects.link(root)
    mid = 0.5 * (E.land + E.stop) + Vector((0, 0, 1.6))
    n = (mid - E.rift_at).normalized()
    root.location = E.rift_at
    root.rotation_mode = "QUATERNION"
    root.rotation_quaternion = n.to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), math.radians(-12))
    E.rift = root
    N = 56
    rx, ry = 12.0, 6.5
    outline = []
    for i in range(N):
        a = 2 * math.pi * i / N
        j = 1.0 + (0.22 if i % 2 else -0.08) * rng.uniform(0.4, 1.0) + 0.06 * math.sin(a * 5 + 1.3)
        sx = 1.0 + 0.25 * math.cos(a) ** 3                      # torn wider at one end
        outline.append((rx * math.cos(a) * j * sx, ry * math.sin(a) * j * (0.75 + 0.25 * abs(math.cos(a)))))
    # the rim: a strip from the hole's edge (hot, a little recessed) out to a jagged glow
    rim_v, rim_f, rim_uv = [], [], []
    for i, (x, y) in enumerate(outline):
        L = math.hypot(x, y)
        w = rng.uniform(0.5, 1.8) * (1.6 if i % 7 == 0 else 1.0)
        rim_v.append((x * 0.985, y * 0.985, -0.6))
        rim_v.append((x * (1 + w / L), y * (1 + w / L), 0.25))
        rim_uv += [(i / N, 0.0), (i / N, 1.0)]
    for i in range(N):
        a0, a1 = 2 * i, 2 * ((i + 1) % N)
        rim_f.append((a0, a1, a1 + 1, a0 + 1))
    rim_m = _emit_mat("rift_rim", RIM, 6.0, alpha_from_v=True, hot=(1.0, 0.62, 1.0))
    rim = _mesh("rift_rim", rim_v, rim_f, rim_uv, rim_m)
    rim.parent = root
    # cracks running out across the sky from the rim
    cv, cf, cuv = [], [], []
    for k in range(9):
        i = rng.randrange(N)
        x, y = outline[i]
        L = math.hypot(x, y)
        d = Vector((x / L, y / L, 0))
        side = Vector((-d.y, d.x, 0))
        base = Vector((x, y, 0.2))
        ln = rng.uniform(3.0, 7.5)
        kink = base + d * ln * 0.5 + side * rng.uniform(-1.2, 1.2)
        tip = base + d * ln + side * rng.uniform(-2, 2)
        w = rng.uniform(0.25, 0.5)
        o = len(cv)
        cv += [tuple(base - side * w), tuple(base + side * w), tuple(kink + side * w * 0.4), tuple(kink - side * w * 0.4), tuple(tip)]
        cuv += [(0, 0), (1, 0), (1, 0.55), (0, 0.55), (0.5, 1.0)]
        cf += [(o, o + 1, o + 2, o + 3), (o + 3, o + 2, o + 4)]
    cr = _mesh("rift_cracks", cv, cf, cuv, _emit_mat("rift_crack", RIM, 4.0, alpha_from_v=True, hot=(1.0, 0.7, 1.0)))
    cr.parent = root
    # the tunnel: rings going back and narrowing; the back cap
    rings = [(1.0, 0.0), (0.84, -4.0), (0.63, -10.0), (0.45, -18.0), (0.32, -27.0)]
    tv, tf, tuv = [], [], []
    for k, (s, d) in enumerate(rings):
        for i, (x, y) in enumerate(outline):
            tv.append((x * s * 0.985, y * s * 0.985, d - 0.6))
            tuv.append(((i / N) * 6.0, k / (len(rings) - 1)))
    for k in range(len(rings) - 1):
        for i in range(N):
            a0, a1 = k * N + i, k * N + (i + 1) % N
            tf.append((a0, a1, a1 + N, a0 + N))
    tun = _mesh("rift_tunnel", tv, tf, tuv, _static_mat(E, "rift_walls", 2.4))
    tun.parent = root
    s, d = rings[-1]
    cap_v = [(x * s, y * s, d - 0.7) for x, y in outline] + [(0, 0, d - 1.2)]
    cap_f = [(i, (i + 1) % N, N) for i in range(N)]
    cap_uv = [(0.5 + 0.5 * x / rx, 0.5 + 0.5 * y / rx) for x, y in outline] + [(0.5, 0.5)]
    cap = _mesh("rift_back", cap_v, cap_f, cap_uv, _static_mat(E, "rift_back_m", 2.4, depth_from_v=False))
    cap.parent = root
    # obby platforms deep in: small, tilted, upside down, glowing softly in Roblox colours (they flicker)
    E.obby = []
    cols = [(1.0, 0.12, 0.08), (0.1, 0.4, 1.0), (0.15, 0.95, 0.2), (1.0, 0.8, 0.08), (0.1, 0.4, 1.0), (1.0, 0.12, 0.08)]
    spots = [(-0.55, 0.32), (0.5, -0.36), (-0.3, -0.42), (0.62, 0.28), (0.05, 0.46), (-0.66, -0.1)]
    for k in range(6):
        dz = (-13.0, -16.0, -19.0, -21.0, -23.0, -15.0)[k]
        sc_ = lerp(0.84, 0.34, (-dz - 4) / 23)
        x = spots[k][0] * rx * sc_
        y = spots[k][1] * ry * sc_ * 1.6
        ob = _cube(f"obby_{k}", 1.0, color=cols[k], emit=1.6)
        kind = k % 3
        ob.scale = ((1.6, 0.25, 1.2), (0.35, 1.6, 0.35), (1.0, 0.22, 1.0))[kind]
        ob.parent = root
        ob.location = (x, y, dz)
        ob.rotation_euler = (rng.uniform(-0.5, 0.5) + (math.pi if k % 2 else 0.0), rng.uniform(-0.4, 0.4), rng.uniform(-0.6, 0.6))
        E.obby.append((ob, rng.randrange(1000)))
    # the eye, in the tunnel's throat, closed until it opens
    em, slit = _eye_mat()
    E.eye_slit = slit
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0)
    eye = bpy.context.active_object
    eye.name = "rift_eye"
    eye.data.materials.append(em)
    bpy.ops.object.shade_smooth()
    eye.parent = root
    eye.location = (0, 0, -9.0)
    eye.scale = (3.4, 3.4, 3.4)
    eye.rotation_mode = "QUATERNION"
    E.eye3d = eye
    lid_m = bpy.data.materials.new("rift_lid")
    lid_m.use_nodes = True
    lb = lid_m.node_tree.nodes["Principled BSDF"]
    lb.inputs["Base Color"].default_value = (0.03, 0.0, 0.05, 1)
    lb.inputs["Roughness"].default_value = 0.5
    lb.inputs["Emission Color"].default_value = (*RIM, 1)
    lb.inputs["Emission Strength"].default_value = 0.08
    E.lids = []
    for up in (True, False):
        verts, faces = [], []
        nu, nv = 24, 10
        for i in range(nu + 1):
            a = math.pi * i / nu                                   # across, side to side
            for j in range(nv + 1):
                e = (math.pi / 2) * j / nv                         # from the front (0, the lid's edge) to the top
                vx = math.cos(a)
                py_ = math.sin(a) * math.sin(e)
                pz_ = math.sin(a) * math.cos(e)
                verts.append((vx * 1.07, (py_ if up else -py_) * 1.07, pz_ * 1.07))
        for i in range(nu):
            for j in range(nv):
                a0 = i * (nv + 1) + j
                faces.append((a0, a0 + nv + 1, a0 + nv + 2, a0 + 1))
        lid = _mesh("rift_lid_up" if up else "rift_lid_dn", verts, faces, None, lid_m)
        lid.parent = eye
        lid.rotation_mode = "XYZ"
        E.lids.append((lid, up))
    for ob in [rim, cr, tun, cap, eye] + [o for o, _ in E.obby] + [l_ for l_, _ in E.lids]:
        ob.visible_shadow = False
    root.scale = (1e-3, 1e-3, 1e-3)


def _lights(E):
    """The tear's light on them (magenta, from the sky) and the cool violet fill as the day goes wrong."""
    def sun(name, col):
        lt = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
        E.sc.collection.objects.link(lt)
        lt.data.color = col
        lt.data.energy = 0.0
        return lt
    E.rift_light = sun("rift_light", (1.0, 0.25, 0.9))
    E.rift_light.rotation_euler = (-V.CRACK).to_track_quat("-Z", "Y").to_euler()
    E.fill = sun("violet_fill", (0.62, 0.52, 1.0))
    E.fill.rotation_euler = Vector((0.4, 1.0, -0.6)).to_track_quat("-Z", "Y").to_euler()
    E.fill.data.angle = math.radians(20)


# ------------------------------------------------------------------ per frame
def apply(E, t):
    from ep09_new import NF, SF
    name, t0, t1 = which(t)
    ta = t
    if b("final_hit") <= t < t_burst():
        ta = b("final_hit")                                  # the hit-stop: everything holds 2 frames
    light(E, t)
    tree(E, t)
    noob(E, ta, NF)
    steve(E, ta, SF)
    bpy.context.view_layer.update()
    bits(E, t)
    drift(E, t)
    rift(E, t)
    for ob in getattr(E, "branches", []):
        ob.hide_render = name != "s8a"
    camera(E, t, name, t0, t1)


def light(E, t):
    """The day, until the gravity slips: a shadow passes, the sun drops 45% and goes cold, a violet fill;
    darker still as the tear opens."""
    from world import set_sky
    dk = ss(b("gravity") + 0.1, b("gravity") + 1.1, t)
    dk2 = ss(b("rift"), b("rift") + 1.2, t)
    day = {"glow": (255, 240, 220), "power": 30.0, "horizon": (220, 232, 250), "mid": (140, 186, 250),
           "zenith": (52, 120, 236), "fill": 1.1, "fill_col": (186, 206, 240)}
    cold = {"glow": (214, 206, 246), "power": 9.0, "horizon": (176, 172, 220), "mid": (110, 120, 200),
            "zenith": (42, 56, 150), "fill": 0.55, "fill_col": (160, 150, 236)}
    rift_ = {"glow": (236, 190, 236), "power": 8.0, "horizon": (196, 150, 206), "mid": (104, 84, 168),
             "zenith": (40, 30, 92), "fill": 0.5, "fill_col": (176, 150, 220)}
    look = M.mix_look(M.mix_look(day, cold, dk), rift_, dk2)
    set_sky(E.W, look)
    E.sc.view_settings.exposure = lerp(lerp(-0.05, -0.38, dk), -0.45, dk2)
    E.W.sun.data.energy = E.sun0 * (1.0 - 0.45 * dk) * (1.0 - 0.35 * dk2)
    E.fill.data.energy = 0.8 * dk + 0.2 * dk2
    for nm, e0 in (("cloud", 0.85), ("cloud_under", 0.6)):
        mt = bpy.data.materials.get(nm)
        if mt is None:
            continue
        bs = mt.node_tree.nodes.get("Principled BSDF")
        if not hasattr(E, "cloud0"):
            E.cloud0 = {}
        if nm not in E.cloud0:
            E.cloud0[nm] = tuple(bs.inputs["Base Color"].default_value)[:3]
        u = max(0.6 * dk, dk2)
        col = tuple(lerp(c0, c1, u) for c0, c1 in zip(E.cloud0[nm], (0.42, 0.36, 0.7)))
        bs.inputs["Base Color"].default_value = (*col, 1)
        bs.inputs["Emission Color"].default_value = (*col, 1)
        bs.inputs["Emission Strength"].default_value = e0 * (1 - 0.3 * dk - 0.3 * dk2)
    E.key.data.energy = E.key0[0] * (1 - 0.4 * dk)
    E.key.data.color = tuple(lerp(c0, c1, dk) for c0, c1 in zip(E.key0[1], (0.8, 0.8, 1.0)))
    E.rift_light.data.energy = 1.1 * ss(b("rift") + 0.1, b("rift") + 1.0, t) * (1 + 0.15 * math.sin(t * 19))


def tree(E, t):
    """The lowest log: whole until the burst; the breaking stages climb with the turbo hits (none for the
    one punch: it does nothing); the last stage on the uppercut's 2 frames."""
    tb = t_burst()
    broken = t >= tb
    E.log0.hide_render = broken
    hs = hits()
    if b("turbo") <= t < b("final_hit"):
        k = sum(1 for h in hs if h <= t)
        E.shell.hide_render = k == 0
        E.shell.data.materials[0] = E.stages[min(8, int(round(8 * k / max(1, len(hs)))))]
    elif b("final_hit") <= t < tb:
        E.shell.hide_render = False
        E.shell.data.materials[0] = E.stages[9]
    else:
        E.shell.hide_render = True


# ------------------------------------------------------------------ the Noob
def _walk_legs(pz, ph, amp, arms=True):
    sw = math.sin(ph) * amp
    pz["leg_sl"] = {"fwd": 30 * sw}
    pz["leg_sr"] = {"fwd": -30 * sw}
    if arms:
        pz.setdefault("arm_sl", {})["fwd"] = pz.get("arm_sl", {}).get("fwd", 0) - 26 * sw
        pz.setdefault("arm_sr", {})["fwd"] = pz.get("arm_sr", {}).get("fwd", 0) + 26 * sw
    return 0.04 * abs(math.sin(ph)) * amp


def _blink(t, at, d=0.07):
    return 1.0 - 0.95 * math.exp(-((t - at) / d) ** 2)


def noob(E, t, NF):
    """The Noob, every beat acted: human timing, no dead holds, his face to the camera."""
    face = dict(NF["happy"])
    yaw_tree = _yawto(E.talk, E.tree_foot)
    yaw_hit = 90.0
    sp, _ = steve_at(E, t)
    if t < b("spot_steve"):
        # shot 1: as chapter 0 left him ("Whoa. Where am I?"); two steps up to the oak, looking round;
        # he looks up the trunk; "Okay. A tree." - a nod; he taps his chin, sizing it up
        w0, w1 = 0.3, 1.2
        s_ = ss(w0, w1, t)
        p = E.noob0.lerp(E.talk, s_)
        p.z = E.ground(p.x, p.y)
        walk_yaw = _yawto(E.noob0, E.talk)
        yaw = _keys(t, [(0.35, 0.0), (0.9, walk_yaw - 62), (1.4, yaw_tree - 75)])      # 3/4 to us; the head leads the turn
        amp = ss(0.28, 0.42, t) * (1 - ss(1.02, 1.25, t))
        ph = math.pi / 2 + math.pi * (t - 0.55) / 0.43                  # his feet land on the sound's steps
        wonder = ss(0.2, 0.9, t) * (1 - ss(1.4, 1.8, t))
        up = ss(1.35, 1.9, t)                                            # up the trunk
        okay = math.exp(-((t - 2.55) / 0.12) ** 2)
        think = ss(2.95, 3.25, t) * (1 - ss(4.55, 4.85, t))
        tap = think * max(0.0, math.sin((t - 3.3) * 2 * math.pi * 2.2)) * (t > 3.3) * (t < 4.4)
        n_in = ss(0.0, 0.5, t)                                           # chapter 0's last pose at t=0
        pz = {"head_turn": _keys(t, [(0.0, -7.4), (0.2, -7.4), (0.55, 24), (0.95, 2), (1.2, 10), (1.5, 26), (3.0, 30), (4.0, 20), (4.8, 8)]) + 3 * _n(t, 0.9, 1) * n_in,
              "head_nod": -22 * up + 10 * okay + 6 * think + 2 * _n(t, 1.1, 2) * n_in,
              "head_tilt": 6 * _n(t, 0.8, 3) * n_in + 10 * think,
              "chest_twist": _keys(t, [(0.3, 0), (0.75, 8), (1.2, -6), (1.6, 0)]),
              "chest_lean": -4 * up + 2 * math.sin(t * 2.3) + 3 * okay,
              "arm_sl": {"out": 10 + 14 * wonder, "fwd": 12 + 8 * wonder},
              "arm_sr": {"out": 10 + 14 * wonder - 36 * think, "fwd": 12 + 8 * wonder + 86 * think + 7 * tap, "twist": 20 * think}}
        bob = _walk_legs(pz, ph, amp)
        face = dict(NF["awe"]) if t < 1.6 else dict(NF["happy"])
        if t >= 1.6:
            face.update({"both_bm": 0.3, "m_arch": -0.45, "both_py": 0.25 * up * (1 - think)})
        if think > 0:
            face.update({"eL_to": -0.35 * think, "eR_to": -0.1 * think, "m_tilt": 0.14 * think, "m_arch": -0.2})
        face["both_open"] = _blink(t, 2.2) * _blink(t, 4.1)
        M.set_noob(E, p + Vector((0, 0, bob)), yaw, pz, face, t)
        E.noob_pos = p
        return
    if t < b("one_punch"):
        # shot 2A: he spots Steve coming; chest puffed, three-quarters to him; cracks his knuckles;
        # "One punch." (the fist up) "Watch this." (a thumb back at the tree, chin up);
        # the wind-up: a full twist back, and a lunge into the haymaker
        yaw_st = _yawto(E.talk, sp)
        u = t - b("spot_steve")
        turn = ss(0.0, 0.35, u)
        cock = ss(b("wind_up") + 0.0, b("wind_up") + 0.18, t)
        lunge = ss(b("one_punch") - 0.33, b("one_punch") - 0.02, t)
        to_tree = ss(b("noob_tree_b") + 1.35, b("wind_up") + 0.05, t)          # "...this." - round to the trunk
        body_yaw = lerp(yaw_tree - 75, -40.0, turn)                            # 3/4 to us, facing left (Steve's way)
        body_yaw = lerp(body_yaw, yaw_hit - 10, to_tree)
        body_yaw = lerp(body_yaw, yaw_hit + 20, cock)
        body_yaw = lerp(body_yaw, yaw_hit, lunge)
        knuck = ss(0.05, 0.15, u) * (1 - ss(0.38, 0.55, u))
        crack = math.exp(-((t - (b("spot_steve") + 0.12)) / 0.04) ** 2)
        puff = ss(0.2, 0.6, u) * (1 - cock)
        one = ss(b("noob_tree_b") + 0.05, b("noob_tree_b") + 0.25, t) * (1 - ss(b("noob_tree_b") + 0.75, b("noob_tree_b") + 0.95, t))
        watch = ss(b("noob_tree_b") + 1.0, b("noob_tree_b") + 1.2, t) * (1 - cock)
        haymaker = lunge
        pz = {"head_turn": -14 * turn * (1 - to_tree) - 8 * watch + 4 * _n(t, 1.3, 4) - 15 * cock * (1 - lunge),
              "head_nod": -6 * puff - 5 * watch + 4 * crack + 4 * haymaker,
              "head_tilt": 7 * watch + 3 * _n(t, 0.9, 5),
              "chest_twist": 6 * turn * (1 - cock) + 38 * cock * (1 - lunge) - 14 * haymaker,
              "chest_lean": -9 * puff - 4 * watch + 8 * haymaker,
              "arm_sl": {"fwd": 12 + 58 * knuck + 70 * one * (1 - knuck) * (1 - cock) - 52 * cock * (1 - lunge) + 54 * haymaker,
                         "out": 10 - 38 * knuck + 6 * one + 28 * cock * (1 - lunge) - 14 * haymaker},
              "arm_sr": {"fwd": 12 + 58 * knuck + 4 * crack * 10 + 28 * watch * (1 - cock) + 20 * cock,
                         "out": 10 - 38 * knuck + 40 * watch * (1 - cock), "twist": 40 * watch * (1 - cock)}}
        if lunge > 0:
            ph = math.pi * lunge
            pz["leg_sl"] = {"fwd": 34 * math.sin(ph)}
            pz["leg_sr"] = {"fwd": -26 * math.sin(ph)}
        p = E.talk.lerp(E.hit, lunge)
        p.z = E.ground(p.x, p.y)
        face = dict(NF["happy"])
        face.update({"both_bm": 0.35 + 0.15 * watch, "m_arch": -0.6 - 0.1 * watch, "m_o": 0.0,
                     "eL_to": -0.4 * watch - 0.1 * puff, "eL_tm": -0.4 * watch, "m_tilt": 0.12 * watch})
        if cock > 0:
            face = dict(NF["shout"])
            face["m_o"] = 0.35 + 0.4 * lunge
        face["both_open"] = _blink(t, b("spot_steve") + 0.02, 0.05) * _blink(t, 6.35)
        M.set_noob(E, p + Vector((0, 0, 0.05 * puff * 0 + 0.03 * crack)), body_yaw, pz, face, t)
        E.noob_pos = p
        return
    if t < b("steve_arrives"):
        # shot 2B: the fist on the bark; 0.8 s of stillness (waiting for it to fall); a leaf lands on his head;
        # then it hurts: the wince, the fist shaken, a hop
        u = t - b("one_punch")
        still = 1 - ss(0.75, 0.95, u)
        hurt = ss(0.8, 0.95, u)
        shake = hurt * (1 - ss(1.45, 1.6, u))
        hop = max(0.0, math.sin((u - 0.95) * 2 * math.pi * 2.2)) * shake
        pz = {"arm_sl": {"fwd": 66 * still + (40 + 22 * math.sin(u * 44)) * hurt * (1 - still) + 10 * (1 - shake) * hurt,
                         "out": -8 * still + 22 * hurt},
              "arm_sr": {"fwd": 18 + 30 * shake, "out": 10 - 12 * shake},
              "chest_twist": -12 * still + 14 * hurt, "chest_lean": 8 * still - 4 * hurt,
              "head_nod": 4 * still - 12 * ss(0.05, 0.3, u) * still + 6 * hurt,
              "head_turn": -8 * hurt + 3 * _n(t, 2.0, 6),
              "head_tilt": -10 * hurt * math.sin(u * 9)}
        face = dict(NF["happy"]) if u < 0.82 else dict(NF["worried"])
        squeeze = 1.0
        if u < 0.82:
            face.update({"both_py": 0.35 * ss(0.05, 0.3, u), "m_arch": -0.2})
        else:                                                     # the wince: eyes squeezed, mouth pulled
            face.update({"both_to": 0.45, "both_tm": 0.4, "m_vee": 0.5, "m_o": 0.35, "m_arch": 0.5})
            squeeze = 0.35 + 0.3 * ss(1.4, 1.7, u)
        face["both_open"] = squeeze * _blink(t, b("one_punch") + 0.36, 0.05)
        M.set_noob(E, E.hit + Vector((0, 0, 0.1 * hop)), yaw_hit - 62 * hurt, pz, face, t)       # the wince turned to us
        E.noob_pos = E.hit
        return
    yaw_st = _yawto(E.hit, E.stop)
    if t < b("noob_roblox"):
        # shot 3 / 4: Steve walks up; he turns to him, rubbing it off; at noob_turns he squares up with a step
        u = t - b("steve_arrives")
        tw = ss(0.1, 0.6, u)
        sq = ss(b("noob_turns") - 0.1, b("noob_turns") + 0.25, t)
        yaw = lerp(lerp(yaw_hit - 30, yaw_st - 40, tw), yaw_st, sq)
        step = math.sin(math.pi * ss(b("noob_turns") - 0.15, b("noob_turns") + 0.15, t))
        pz = {"head_turn": 30 * tw * (1 - sq) + 4 * _n(t, 0.8, 7), "chest_twist": 12 * tw * (1 - sq),
              "head_tilt": 6 * _n(t, 0.6, 8) + 8 * ss(12.0, 12.4, t) * (1 - sq),
              "head_nod": 3 * _n(t, 0.7, 9),
              "arm_sl": {"fwd": 6 + 4 * math.sin(t * 3), "out": 5}, "arm_sr": {"fwd": -2, "out": 5},
              "leg_sl": {"fwd": 18 * step}, "chest_lean": 2 * math.sin(t * 2)}
        face = dict(NF["neutral"])
        face.update({"eL_to": -0.25, "eR_to": -0.25, "m_tilt": 0.1})
        face["both_open"] = _blink(t, 10.6) * _blink(t, 12.9)
        M.set_noob(E, E.hit + Vector((0, 0, 0.02 * step)), yaw, pz, face, t)
        E.noob_pos = E.hit
        return
    if t < b("turbo"):
        # shot 4: "I don't need tools." (a hand on his hip, his thumb at his own chest)
        # "I'm a Roblox player." (he points back at the tree, chin up, a bounce); then back to the trunk
        L0, L1 = b("noob_roblox"), b("noob_roblox", 1)
        mid = L0 + 0.47 * (L1 - L0)
        hip = ss(L0 - 0.1, L0 + 0.2, t) * (1 - ss(L1 + 0.05, L1 + 0.3, t))
        thumb = ss(L0 + 0.05, L0 + 0.3, t) * (1 - ss(mid - 0.1, mid + 0.15, t))
        tap = thumb * max(0.0, math.sin((t - L0 - 0.3) * 2 * math.pi * 2.0))
        point = ss(mid + 0.05, mid + 0.3, t) * (1 - ss(L1 + 0.05, L1 + 0.42, t))
        bounce = math.exp(-((t - (mid + 0.75)) / 0.1) ** 2)
        no = ss(L0 + 0.3, L0 + 0.45, t) * (1 - ss(L0 + 0.95, L0 + 1.1, t))
        back = ss(L1 + 0.1, b("turbo") - 0.05, t)
        # still three-quarters to Steve (from this side a turn to the trunk swings his face through the lens):
        # the fists come up, a nod, "game on"; he turns to the trunk over the cut to 5A
        yaw = yaw_st
        game = math.exp(-((t - (L1 + 0.35)) / 0.12) ** 2)
        pz = {"head_turn": 14 * no * math.sin((t - L0 - 0.3) * 2 * math.pi * 2.4) + 4 * _n(t, 1.3, 10) - 18 * point * 0.4,
              "head_nod": -7 * point - 4 * thumb + 4 * bounce + 8 * game,
              "head_tilt": 8 * point + 5 * back,
              "chest_twist": 18 * point, "chest_lean": -8 * (thumb + point) - 3 * bounce,
              "arm_sr": {"out": lerp(12, 28, hip), "fwd": lerp(14, -14, hip), "twist": 30 * hip},
              "arm_sl": {"fwd": 14 + 24 * thumb + 7 * tap - 25 * point, "out": 10 - 80 * thumb + 92 * point,
                         "twist": -25 * thumb}}                       # the thumb: down and across, on his shirt
        if back > 0:                                            # the fists come up, ready (eased out of the point)
            kb = ss(L1 + 0.08, L1 + 0.45, t)
            sh = math.sin((t - L1) * 30) * kb
            for side, sg in (("arm_sl", 1), ("arm_sr", -1)):
                a0 = pz[side]
                pz[side] = {"fwd": lerp(a0.get("fwd", 0), 64 + 4 * sg * sh, kb), "out": lerp(a0.get("out", 0), 12, kb),
                            "twist": lerp(a0.get("twist", 0), 0, kb)}
            pz["chest_lean"] = pz["chest_lean"] + 6 * kb
        face = dict(NF["happy"])
        face.update({"both_bm": 0.3 + 0.25 * point, "m_arch": -0.5 - 0.1 * point, "eL_to": -0.3 * thumb, "eR_to": -0.3 * thumb})
        if back > 0.3:                                          # game on: a determined grin, not the flat mouth
            face = dict(NF["happy"])
            face.update({"both_bm": 0.45, "m_arch": -0.6, "m_o": 0.15})
        face["both_open"] = _blink(t, b("noob_turns") + 0.12)
        M.set_noob(E, E.hit + Vector((0, 0, 0.06 * bounce)), yaw, pz, face, t)
        E.noob_pos = E.hit
        return
    if t < b("uppercut"):
        # the turbo: alternating hooks, each its own; the body rocks into each, the other fist up in guard;
        # leaning in more as it goes, faster
        hs = hits()
        guard = ss(b("turbo") - 0.05, b("turbo") + 0.15, t)
        prog = ss(b("turbo"), b("turbo", 1), t)
        pz = {"head_tilt": 5 * _n(t, 2.1, 11), "head_turn": 6 * _n(t, 1.7, 12) - 10,
              "leg_sl": {"fwd": 16 * guard}, "leg_sr": {"fwd": -10 * guard}}
        twist, ext_all = 0.0, 0.0
        for side, sgn, par in (("arm_sl", 1, 0), ("arm_sr", -1, 1)):
            mine = [h for i, h in enumerate(hs) if i % 2 == par and h >= t - 0.15]
            uu = t - mine[0] if mine else 1.0                        # this arm's current or next hook
            rr = random.Random(200 + int(round((t - uu) * 100)))
            ext = math.exp(-(uu / 0.06) ** 2)
            out = _keys(uu, [(-0.14, 2), (-0.07, 38), (0.0, -6 + rr.uniform(-4, 4)), (0.15, 2)])
            fwd = _keys(uu, [(-0.14, 48), (-0.07, 46), (0.0, 64 + rr.uniform(-4, 4)), (0.15, 48)])
            pz[side] = {"fwd": fwd * guard, "out": out * guard}
            twist += sgn * (-18 * ext + 8 * math.exp(-((uu + 0.07) / 0.05) ** 2))
            ext_all = max(ext_all, ext)
            if par == 1 and abs(uu) < 0.12:
                pz["leg_sr"] = {"fwd": -10 + 8 * math.sin(math.pi * ss(-0.05, 0.12, uu))}
        pz["chest_twist"] = twist * guard
        pz["chest_lean"] = (10 + 8 * prog + 4 * ext_all) * guard
        pz["head_nod"] = 4 * ext_all + 4 * prog
        ext = ext_all
        face = dict(NF["shout"])
        face["m_o"] = 0.55 + 0.35 * ext
        M.set_noob(E, E.hit + Vector((-0.04 * (1 - ext), 0, -0.02 * guard)), yaw_hit - 12 + 4 * _n(t, 1.1, 13), pz, face, t)
        E.noob_pos = E.hit
        return
    if t < b("wait_timber"):
        # the uppercut: down into a crouch, the fist low and back; the swing (the whoosh) up into the log;
        # the hit-stop holds it; the burst; his hop back off it; he lands clean; a fist pump
        tf = b("final_hit")
        crouch = ss(b("uppercut") + 0.05, b("uppercut") + 0.6, t) * (1 - ss(tf + 0.01, tf + 0.3, t))
        swing = ss(tf - 0.38, tf, t)
        after = ss(tf, tf + 0.25, t)
        land = tf + 0.55
        air = ss(tf + 0.05, land - 0.05, t) * (1 - ss(land - 0.05, land, t))
        jump = max(0.0, math.sin(math.pi * min(1.0, max(0.0, (t - tf - 0.05) / (land - tf - 0.05))))) if tf + 0.05 < t < land else 0.0
        squash = math.exp(-((t - land - 0.04) / 0.06) ** 2)
        pump = ss(land + 0.15, land + 0.3, t) * (1 - ss(land + 0.95, land + 1.15, t))
        pumps = max(0.0, math.sin((t - land - 0.25) * 2 * math.pi * 2.4)) * pump
        step = ss(b("uppercut") + 0.3, tf - 0.1, t)                            # a step in, under the log
        p = (E.hit + Vector((0.08 * step, 0.0, 0.0))).lerp(E.land, ss(tf + 0.05, land, t))
        p.z = E.ground(p.x, p.y) + 0.3 * jump
        pz = {"hips_drop": 0.36 * crouch + 0.08 * squash,
              "leg_sl": {"fwd": 34 * crouch + 12 * air}, "leg_sr": {"fwd": -30 * crouch - 8 * air},
              "chest_lean": 22 * crouch - 14 * swing * (1 - after) - 6 * after + 8 * squash,
              "chest_twist": 26 * crouch * (1 - swing) + 12 * swing * (1 - after) - 6 * after,
              "arm_sl": {"fwd": _keys(t, [(b("uppercut") + 0.05, 30), (b("uppercut") + 0.6, -45), (tf - 0.38, -45), (tf, FIST_UP),
                                          (tf + 0.25, 150), (land - 0.05, 40), (land + 0.3, 14)]),
                         "out": 6 + 10 * crouch - 34 * swing * (1 - after)},
              "arm_sr": {"fwd": 20 + 10 * crouch - 10 * air + 145 * pump + 16 * pumps, "out": 18 + 30 * air - 20 * pump},
              "head_nod": 10 * crouch - 18 * after * (1 - pump) - 10 * pump, "head_tilt": 5 * _n(t, 1.4, 14),
              "head_turn": -10 * pump}
        face = dict(NF["shout"])
        face["m_o"] = 0.4 + 0.5 * swing
        if t >= land:
            face = dict(NF["happy"])
            face.update({"both_bm": 0.45, "m_arch": -0.65, "m_o": 0.35 * pump})
        yaw = lerp(yaw_hit, 25.0, ss(land - 0.1, land + 0.45, t))                # the pump: turned to us
        yaw = lerp(yaw, _yawto(E.land, E.tree_foot) - 50, ss(land + 0.95, b("wait_timber") + 0.1, t))
        M.set_noob(E, p, yaw, pz, face, t)
        E.noob_pos = p
        return
    # shot 6A on: the tree doesn't fall. Fists down, looking up for it... a beat... he crouches to peek
    # under the gap, squinting ("...Why is it floating?"); then to Steve; then the gravity slips
    yaw_f = _yawto(E.land, E.tree_foot)
    yaw_s = _yawto(E.land, E.stop)
    wt = b("wait_timber")
    look_up = ss(wt, wt + 0.35, t) * (1 - ss(wt + 1.25, wt + 1.5, t))
    peek = ss(wt + 1.3, wt + 1.75, t) * (1 - ss(b("noob_float", 1) + 0.2, b("noob_float", 1) + 0.6, t))
    to_steve = ss(b("steve_normal") - 0.1, b("steve_normal") + 0.5, t) * (1 - ss(b("steve_normal", 1) + 0.6, b("steve_normal", 1) + 1.0, t))
    to_steve_b = ss(b("steve_normal") + 0.05, b("steve_normal") + 0.65, t) * (1 - ss(b("steve_normal", 1) + 0.6, b("steve_normal", 1) + 1.0, t))
    g0 = b("gravity")
    shadow = ss(g0 + 0.1, g0 + 0.6, t)
    pre = ss(g0 - 0.9, g0 - 0.2, t)                                     # during 6B: turned 3/4 for shot 7
    lift = ss(g0 + 1.8, g0 + 3.2, t)
    yaw_r = _yawto(E.land, E.rift_at)
    up_r = ss(g0 + 3.0, g0 + 4.5, t)
    yaw = lerp(lerp(yaw_f - 50, yaw_f - 60, peek), yaw_r - 38, pre)         # 3/4 to 6A's camera, then shot 7's
    rel_s = _wrap(yaw_s - yaw)
    pz = {"head_nod": -24 * look_up + 12 * peek - 18 * shadow * (1 - lift) - 26 * lift - 8 * up_r + 3 * _n(t, 0.7, 15),
          "head_tilt": 22 * peek + 5 * _n(t, 0.6, 16),
          "head_turn": 0.7 * rel_s * to_steve - 10 * (1 - pre) * (1 - to_steve) - 6 * peek
                       + max(-18.0, min(18.0, 0.5 * rel_s)) * pre * (1 - to_steve) * (1 - up_r) + 14 * up_r + 6 * _n(t, 0.5, 17),
          "chest_twist": 0.25 * rel_s * to_steve_b,
          "chest_lean": 24 * peek - 4 * look_up - 6 * lift + 1.5 * math.sin(t * 2.1),
          "hips_drop": 0.1 * peek,
          "leg_sl": {"fwd": 20 * peek}, "leg_sr": {"fwd": -16 * peek},
          "arm_sl": {"fwd": 8 + 22 * peek + 6 * pre + 46 * lift, "out": 8 - 8 * pre - 22 * lift, "twist": 15 * lift},
          "arm_sr": {"fwd": 6 + 18 * peek + 3 * pre + 4 * math.sin(t * 1.7) * shadow, "out": 5 - 4 * pre},
          "chest_side": 3 * shadow}
    face = dict(NF["neutral"])
    face.update({"both_py": 0.35 * look_up})
    if peek > 0.3:
        face = dict(NF["confused"])
        face.update({"eL_to": -0.55, "eL_tm": -0.5, "eR_to": 0.12, "m_o": 0.42, "m_w": 1.0, "m_r": 0.9})
    if t >= g0 + 0.1:
        face = dict(NF["awe"]) if t < g0 + 3.6 else dict(NF["worried"])
        face["both_py"] = 0.3 + 0.2 * lift
    face["both_open"] = _blink(t, wt + 1.2) * _blink(t, b("steve_normal") + 0.95) * _blink(t, g0 + 0.7)
    M.set_noob(E, E.land, yaw, pz, face, t)
    E.noob_pos = E.land


# ------------------------------------------------------------------ Steve
SHOULDER = {"fwd": 28, "out": 34, "elbow": 128}           # the pickaxe resting on his left shoulder
THIGH = {"fwd": 6, "out": 10, "elbow": 14}                 # the pickaxe hanging by his thigh


def _arm(a, c, u):
    return {k: lerp(a[k], c[k], u) for k in a}


def steve(E, t, SF):
    """Steve: walking in from where chapter 0 left him; deadpan, amused, never a statue; the pickaxe on his
    shoulder (clear of his face) until the sky goes wrong, then down by his thigh."""
    sp, walk_yaw = steve_at(E, t)
    noob_p = getattr(E, "noob_pos", E.hit)
    yaw_n = _yawto(sp, noob_p)
    breath = math.sin(t * 2 * math.pi / 3.2)
    face = dict(SF["flat"])
    pick = dict(SHOULDER)
    pz = {"chest_lean": 1.5 * breath, "head_tilt": 3 * _n(t, 0.5, 21), "head_turn": 3 * _n(t, 0.6, 22),
          "arm_sl": {"fwd": 6, "out": 10, "elbow": 16}}
    if t < STEVE_STOP_T:
        # the walk: from chapter 0's pose (yaw -40, looking on) he sets off; his last four steps on the sound
        mv = ss(STEVE_GO - 0.05, STEVE_GO + 0.35, t) * (1 - ss(STEVE_STOP_T - 0.3, STEVE_STOP_T, t))
        ph = 1.94 + math.pi * (t - (b("steve_arrives") + 0.1)) / 0.42
        sw = math.sin(ph) * mv
        yaw = lerp(-40.0, walk_yaw, ss(STEVE_GO - 0.3, STEVE_GO + 0.4, t))
        yaw = lerp(yaw, yaw_n, ss(STEVE_STOP_T - 0.6, STEVE_STOP_T, t))
        look = max(-45.0, min(45.0, _wrap(yaw_n - yaw)))
        pz.update({"foot_sl": {"y": -0.32 * sw, "z": max(0.0, 0.2 * math.sin(ph + 1.2)) * mv},
                   "foot_sr": {"y": 0.32 * sw, "z": max(0.0, 0.2 * math.sin(ph + 1.2 + math.pi)) * mv},
                   "arm_sl": {"fwd": 18 * sw + 6, "out": 9, "elbow": 22},
                   "chest_twist": -5 * sw, "chest_lean": 3 * mv,
                   "head_turn": lerp(10.0, look * 0.8, ss(0.3, 0.9, t)), "head_nod": 3 * abs(sw)})
        pick = _arm(SHOULDER, {"fwd": 22, "out": 34, "elbow": 128}, 0.5 + 0.5 * sw) if mv > 0 else dict(SHOULDER)
        pick = _arm(THIGH, pick, ss(STEVE_GO + 0.1, STEVE_GO + 0.7, t))
        face = dict(SF["neutral"]) if t < 1.0 else dict(SF["flat"])
        if t > b("one_punch") + 0.6:
            face["bL_raise"] = 0.3 * ss(b("one_punch") + 0.6, b("one_punch") + 0.9, t)
        face["both_open"] = _blink(t, 6.2) * _blink(t, 9.9)
        M.set_steve(E, sp + Vector((0, 0, 0.022 * abs(sw))), yaw, dict(pz, arm_sr=pick), face, t)
        return
    yaw = yaw_n
    if t < b("noob_turns"):
        # shot 3: weight on one hip; a blink; the amused tilt; "It's a tree. You need a tool." - a small
        # nod on each phrase, the pickaxe lifted a little off his shoulder on "tool"
        L0, L1 = b("steve_tool"), b("steve_tool", 1)
        tool = math.exp(-((t - (L1 - 0.4)) / 0.16) ** 2)
        k_st = ss(STEVE_STOP_T - 0.05, STEVE_STOP_T + 0.5, t)        # out of the walk's last pose, no pop
        pz.update({"head_turn": 3 * _n(t, 0.6, 22) * k_st, "chest_side": 4.0 * ss(11.0, 11.4, t),
                   "hips_drop": 0.09 * (1 - k_st), "chest_twist": 6.0 * k_st,          # the walk ran on idle's
                   "foot_sl": {"y": -0.05 * k_st, "z": 0.0}, "foot_sr": {"y": 0.07 * k_st, "z": 0.0},
                   "head_tilt": 9 * ss(L0 - 0.35, L0 - 0.05, t) + 3 * lerp(_n(t, 0.5, 21), _n(t, 0.5, 23), k_st),
                   "head_nod": 4 * math.exp(-((t - (L0 + 0.35)) / 0.12) ** 2) + 5 * math.exp(-((t - (L1 - 0.45)) / 0.12) ** 2),
                   "arm_sl": {"fwd": lerp(6, 5, k_st), "out": lerp(9, 30, k_st), "elbow": lerp(22, 80, k_st)}})
        pick = _arm(SHOULDER, {"fwd": 40, "out": 30, "elbow": 112}, tool)
        pick["fwd"] = lerp(25.0, pick["fwd"], k_st)                   # the walk's last arm swing
        face = dict(SF["smug"])
        face["bL_raise"] = 0.25 + 0.15 * tool
        face["both_open"] = _blink(t, L0 - 0.2) * _blink(t, L1 + 0.5)
    elif t < b("turbo"):
        # shot 4: listening, a hand on his hip; one brow up on "Roblox player"; a slow head shake
        L0, L1 = b("noob_roblox"), b("noob_roblox", 1)
        mid = L0 + 0.47 * (L1 - L0)
        pz.update({"arm_sl": {"fwd": 5, "out": 30, "elbow": 80}, "chest_side": 4.0,
                   "head_turn": 6 * math.sin((t - mid - 0.6) * 2 * math.pi * 1.0) * ss(mid + 0.5, mid + 0.7, t) * (1 - ss(L1 + 0.2, L1 + 0.5, t))})
        face = dict(SF["flat"])
        face["bL_raise"] = 0.45 * ss(mid + 0.2, mid + 0.5, t)
        face["both_open"] = _blink(t, L0 + 0.8)
        yaw = lerp(yaw_n, _yawto(sp, E.tree_foot), 0.3 * ss(L1, L1 + 0.5, t))
    elif t < t_burst() - 0.05:
        # the turbo: unimpressed; a flinch and a blink at each hit; chips off his shoulder
        hs = hits()
        fl = sum(math.exp(-((t - h - 0.02) / 0.05) ** 2) for h in hs)
        ping = sum(math.exp(-((t - c["t_hit"]) / 0.05) ** 2) for c in E.chips if c.get("t_hit"))
        pz.update({"arm_sl": {"fwd": 5, "out": 30, "elbow": 80}, "chest_side": 3.0,
                   "head_nod": 3 * fl + 4 * ping, "head_turn": -10 * ping, "chest_lean": -2 * fl - 3 * ping})
        pick = _arm(SHOULDER, {"fwd": 34, "out": 40, "elbow": 128}, min(1.0, ping))
        face = dict(SF["flat"])
        face["both_open"] = max(0.08, 1.0 - 0.9 * min(1.0, ping) - 0.5 * min(1.0, fl))
        yaw = _yawto(sp, E.tree_foot) + 8
    else:
        u = t - t_burst()
        jerk = ss(0.0, 0.08, u) * (1 - ss(0.3, 0.7, u))
        yaw_t = _yawto(sp, E.tree_foot)
        to_n = ss(b("steve_normal") - 0.45, b("steve_normal") - 0.15, t) * (1 - ss(b("steve_normal", 1) + 0.7, b("steve_normal", 1) + 1.1, t))
        shrug = math.exp(-((t - (b("steve_normal") - 0.08)) / 0.14) ** 2)
        g0 = b("gravity")
        down = ss(b("steve_normal", 1) + 1.1, b("steve_normal", 1) + 1.7, t)     # the pickaxe off his shoulder
        hard = ss(g0 + 0.3, g0 + 0.9, t)
        up_r = ss(g0 + 3.0, g0 + 4.6, t)
        yaw_r = _yawto(sp, E.rift_at)
        yaw = lerp(lerp(yaw_t, yaw_n, to_n), yaw_r + 40, 0.5 * hard + 0.5 * up_r)
        float_up = ss(b("wait_timber") + 0.3, b("wait_timber") + 0.8, t) * (1 - to_n)
        pz.update({"chest_lean": -9 * jerk + 1.5 * breath, "head_nod": -6 * jerk - 22 * float_up * (1 - hard) - 14 * hard - 22 * up_r,
                   "arm_sl": {"fwd": 8 + 14 * jerk + 6 * shrug, "out": 12 + 18 * shrug, "elbow": 22 + 24 * jerk + 30 * shrug},
                   "chest_side": -5 * shrug, "head_tilt": 6 * shrug + 3 * _n(t, 0.5, 24)})
        pick = _arm(SHOULDER, THIGH, down)
        face = dict(SF["stunned"]) if u < 1.0 else dict(SF["flat"])
        if hard > 0:
            face = dict(SF["flat"])
            face.update({"bb_raise": -0.25 * hard, "both_to": -0.1, "m_arch": 0.12 * hard})
        if up_r > 0.2:
            face = dict(SF["worried"])
        face["both_open"] = _blink(t, b("steve_normal") - 0.25, 0.06) * _blink(t, b("steve_normal", 1) + 0.55) * _blink(t, g0 + 1.6)
    M.set_steve(E, sp, yaw, dict(pz, arm_sr=pick), face, t)


# ------------------------------------------------------------------ the bits and pieces
def _ballistic(p0, v, dt, g=9.81):
    return p0 + v * dt + Vector((0, 0, -0.5 * g * dt * dt))


def _land_time(p0, v, floor, g=9.81):
    c = p0.z - floor
    return (v.z + math.sqrt(max(0.0, v.z ** 2 + 2 * g * c))) / g


def _rise(E, p_rest, rise, t, s=1.0):
    """The gravity slipping: a shudder in the grass, then a slow drift up, swirling, faster as it goes."""
    g0 = b("gravity")
    d, acc, ph = rise
    shud = ss(g0 + 1.0, g0 + 1.5, t)
    ts = g0 + 2.0 + d
    p = Vector(p_rest)
    p += Vector((0.012 * math.sin(t * 61 + ph), 0.012 * math.cos(t * 53 + ph), 0.01 * abs(math.sin(t * 47 + ph)))) * shud * s
    if t > ts:
        u = t - ts
        h = 0.18 * u + 0.5 * acc * u * u
        r = min(1.0, h / 3.0) * 0.6
        p += Vector((r * math.sin(u * 1.4 + ph), r * math.cos(u * 1.1 + ph), h))
        if t > b("rift"):                                    # pulled toward the tear
            w = t - b("rift")
            p += (E.rift_at - p).normalized() * 0.5 * 1.6 * w * w
    return p, max(0.0, t - ts)


def bits(E, t):
    tb = t_burst()
    hold = b("final_hit") <= t < tb
    # the chips
    for c in E.chips:
        ob = c["ob"]
        if t < c["t0"]:
            ob.location = (0, 0, -300)
            continue
        dt = t - c["t0"]
        if hold:
            dt = b("final_hit") - c["t0"]
        if c["steve"] and dt > 0.32:
            p0, v, dt = c["tgt"], (c["v2"] if t < b("uppercut") else c["v2_5c"]), dt - 0.32
        else:
            p0, v = c["p0"], c["v"]
        p = _ballistic(p0, v, dt)
        floor = E.ground(p.x, p.y) + c["s"] / 2
        if p.z < floor:
            tl_ = _land_time(p0, v, floor)
            p = _ballistic(p0, v, tl_)
            p.z = floor
            ob.rotation_euler = tuple(c["w"] * tl_)
            rest = p
            if t > b("gravity"):
                p, _ = _rise(E, rest, c["rise"], t)
        else:
            ob.rotation_euler = tuple(c["w"] * dt)
        ob.location = p
    # the chunks
    for ob, o, v, w, s, ph in E.chunks:
        if t < tb:
            ob.location = (0, 0, -300)
            continue
        dt = t - tb
        p0 = E.tree_foot + Vector((0, 0, 0.5)) + o
        p = _ballistic(p0, v, dt)
        floor = E.ground(p.x, p.y) + s / 2
        if p.z < floor:
            tl_ = _land_time(p0, v, floor)
            land = _ballistic(p0, v, tl_)
            u = dt - tl_
            hop = max(0.0, 1.0 * u - 0.5 * 9.81 * u * u)
            roll = min(u, 0.35)
            p = Vector((land.x + v.x * 0.18 * roll, land.y + v.y * 0.18 * roll, floor + hop))
            ob.rotation_euler = tuple(w * tl_ + Vector((0, 0, 2.0 * roll)))
            if t > b("gravity") and s < 0.22:
                p, _ = _rise(E, p, (0.8, 0.25, ph), t, s=1.5)
        else:
            ob.rotation_euler = tuple(w * dt)
        ob.location = p
    # the drop: pops out, lands, bobs and spins
    if t < tb:
        E.drop.location = (0, 0, -300)
    else:
        dt = t - tb
        base = E.tree_foot + Vector((-0.1, -0.2, 0))
        z0 = E.ground(base.x, base.y) + 0.3
        pop = max(0.0, 2.4 * dt - 0.5 * 9.81 * dt * dt)
        bob = 0.07 * math.sin(2 * math.pi * 0.5 * (t - tb)) * ss(0.5, 0.8, dt)
        E.drop.location = (base.x, base.y, z0 + 0.4 + pop + bob)
        E.drop.rotation_euler = (0, 0, 1.6 * (t - tb))
    # the leaf: shaken on the punch, lets go (the rustle), floats down lazily (0.5 s, swaying), lands on his head
    # tilted toward the camera; shaken off as he shakes his fist
    op = b("one_punch")
    t_go, t_in, t_on, t_off = op + 0.12, op + 0.3, op + 0.82, op + 1.15     # 2B's frame top is ~0.6 m over his
    # head: the leaf drops out of the canopy unseen, then drifts in at the top and down onto him (0.5 s, swinging)
    if not (op + 0.02 <= t < b("steve_arrives") + 0.3):
        E.leaf.location = (0, 0, -300)
    else:
        E.leaf.rotation_mode = "QUATERNION"
        head = M.P6._head(E.N.face)
        cam = Vector((1.55, -2.45, E.ground(1.55, -2.45) + 1.5))         # 2B's camera
        dc = flat(cam - head).normalized()
        top = head + Vector((0.0, 0.0, 0.27)) + dc * 0.2                      # on the front of his crown
        rest_q = (Vector((0, 0, 1)).lerp(dc, 0.85)).to_track_quat("Z", "Y")  # tilted to the camera: it reads
        start = Vector((E.hit.x + 0.3, E.hit.y + 0.05, E.hit.z + 2.8))
        if t < t_go:
            p = start + Vector((0.03 * math.sin(t * 40), 0.02 * math.cos(t * 37), 0))
            E.leaf.rotation_quaternion = Euler((0.25 * math.sin(t * 31), 0.2, 0.4)).to_quaternion()
        elif t < t_on:
            sd = Vector((-dc.y, dc.x, 0.0))                                # across the frame
            entry = top + Vector((0.0, 0.0, 0.42)) + sd * 0.6        # in at the frame's top corner
            if t < t_in:                                                   # out of the canopy, above the frame
                u = (t - t_go) / (t_in - t_go)
                p = start.lerp(entry, u * u * (3 - 2 * u))
                w = 1.0
            else:                                                          # the lazy fall: a swing each way
                u = (t - t_in) / (t_on - t_in)
                w = 1 - u
                zf = 1 - (1 - u) ** 1.4                                    # it slows as it settles
                p = top + Vector((0.0, 0.0, 0.42 * (1 - zf))) + sd * (0.6 * (1 - zf) + 0.16 * math.sin(2 * math.pi * 1.1 * u) * w)
            E.leaf.rotation_quaternion = rest_q.slerp(Euler((0.7 * math.sin(t * 11), 0.5 * math.cos(t * 8), 0.3 * t)).to_quaternion(), w)
        elif t < t_off:
            p = top
            E.leaf.rotation_quaternion = rest_q
        else:
            u = t - t_off
            p = top + Vector((0.3 * u, -0.2 * u, -0.5 * 9.81 * 0.25 * u * u))
            p.z = max(p.z, E.ground(p.x, p.y) + 0.02)
            E.leaf.rotation_quaternion = rest_q @ Euler((0.4 * math.sin(t * 8), 0.3, u * 4)).to_quaternion()
        E.leaf.location = p


def drift(E, t):
    for pt in E.petals:
        ob = pt["ob"]
        if t < b("wait_timber"):
            ob.location = (0, 0, -300)                         # in the grass from shot 6A on
            continue
        p, u = _rise(E, pt["p0"], pt["rise"], t)
        ob.location = p
        r0 = pt["rot0"]
        ob.rotation_euler = (r0[0] + 1.3 * u * math.sin(r0[2]), r0[1] + 1.1 * u, r0[2] + 0.9 * u)
    for bl in E.blocks:
        ob = bl["ob"]
        if t < bl["t0"]:
            ob.location = (0, 0, -300) if t < b("gravity") else bl["p0"]
            continue
        u = t - bl["t0"]
        d = (E.rift_at - bl["p0"]).normalized()
        shud = Vector((0.03 * math.sin(t * 57 + bl["acc"]), 0.03 * math.cos(t * 49), 0)) * (u < 0.25)
        p = bl["p0"] + d * 0.5 * bl["acc"] * u * u + Vector((0, 0, 1.2 * u)) + shud
        ob.location = p if (p - E.rift_at).length > 14.0 else Vector((0, 0, -300))     # gone into the tear
        ob.rotation_euler = tuple(bl["w"] * u)


def rift(E, t):
    """The tear opens (from a slit, with a stutter), the static crawls, the platforms flicker; the eye
    opens in it, looks round, finds them, narrows, blinks; it is still watching as chapter 2 begins."""
    for v in getattr(E, "static_w", []):
        v.outputs[0].default_value = (int(t * FPS) % 997) * 0.37
    r0 = b("rift")
    if t < r0:
        E.rift.scale = (1e-3, 1e-3, 1e-3)
        E.rift.location = (0, 0, -500)
        return
    E.rift.location = E.rift_at
    u = ss(r0 + 0.05, r0 + 1.6, t)
    u = min(1.0, u + 0.07 * math.sin(u * 38) * (1 - u))
    E.rift.scale = (0.25 + 0.75 * u, max(0.02, u), 1.0)
    f = int(t * FPS)
    for ob, seed in E.obby:
        ob.hide_render = ((f // 2 + seed) % 5 == 0) or t < r0 + 1.0
    # the eye
    te = b("eye") + 0.17
    eye = E.eye3d
    opn = ss(te, te + 0.3, t) * (1 - 0.9 * math.exp(-((t - te - 0.15) / 0.04) ** 2))
    blink = math.exp(-((t - (te + 1.9)) / 0.06) ** 2)
    narrow = 0.25 * ss(te + 1.2, te + 1.5, t)
    o = max(0.0, opn * (1 - narrow) * (1 - 0.97 * blink))
    for lid, up in E.lids:
        ang = math.radians(78 if up else 44) * o
        lid.rotation_euler = ((-ang if up else ang), 0, 0)
    # where it looks: round, then at them (the camera in 8B is where they stand)
    tx = _keys(t - te, [(0.0, 0.0), (0.35, -0.5), (0.7, 0.45), (1.05, 0.0)])
    ty = _keys(t - te, [(0.0, 0.0), (0.35, 0.15), (0.7, -0.1), (1.05, 0.0)])
    look = Quaternion((0, 1, 0), tx * 0.6) @ Quaternion((1, 0, 0), -ty * 0.6)
    drift_ = Quaternion((0, 1, 0), 0.03 * math.sin(t * 0.9)) @ Quaternion((1, 0, 0), 0.02 * math.sin(t * 1.3))
    eye.rotation_quaternion = look @ drift_
    E.eye_slit.outputs[0].default_value = lerp(0.11, 0.06, ss(te + 1.1, te + 1.4, t))


# ------------------------------------------------------------------ the camera
def camera(E, t, shot, t0, t1):
    from ep10_p2_omg import handheld
    bpy.context.view_layer.update()
    loc, look, lens, fstop, shake, key = _cam(E, t, shot, t0, t1)
    y1, p1, r1 = handheld(t, shake)
    tb = t_burst()
    if tb <= t < tb + 6.0 / FPS:                               # the burst: a 6-frame shake
        k = 1.0 - (t - tb) / (6.0 / FPS)
        rr = random.Random(int(t * FPS))
        y1 += 1.6 * k * rr.uniform(-1, 1)
        p1 += 1.6 * k * rr.uniform(-1, 1)
        r1 += 0.8 * k * rr.uniform(-1, 1)
    E.cam.location = loc
    E.cam.rotation_mode = "QUATERNION"
    E.cam.rotation_quaternion = M.P6.look_quat(look - loc) @ Quaternion((0, 1, 0), math.radians(y1)) \
        @ Quaternion((1, 0, 0), math.radians(p1)) @ Quaternion((0, 0, 1), math.radians(r1))
    E.cam.data.lens = lens
    E.cam.data.dof.use_dof = fstop < 30
    E.cam.data.dof.focus_distance = (E.focus - loc).length if getattr(E, "focus", None) is not None else (look - loc).length
    E.cam.data.dof.aperture_fstop = fstop
    E.key.data.energy *= key
    E.key.location = loc + Vector((0.6, 0.0, 1.6))
    E.key.rotation_euler = (look - E.key.location).to_track_quat("-Z", "Y").to_euler()


def _cam(E, t, shot, t0, t1):
    """(location, look-at, lens mm, f-stop, handheld, key-light gain); E.focus: what is sharp."""
    hn = M.P6._head(E.N.face)
    hs = M.P6._head(E.S.face, E.S.holder)
    tf = E.tree_foot
    E.focus = None

    def at(x, y, h):
        return Vector((x, y, E.ground(x, y) + h))

    if shot == "s1":
        # from chapter 0's last frame, a 28 -> 35 mm arc round to his front-right as he steps up to the oak:
        # him left of centre, the trunk right, Steve far off coming across the meadow
        ep0 = at(0.9, -2.6, 1.2)
        k = sss(0.3, 2.5, t)
        end = at(0.25, -4.75, 1.2) + Vector((0.08, 0.3, 0.0)) * ss(2.4, 5.0, t)
        a0 = math.atan2(ep0.y - E.talk.y, ep0.x - E.talk.x)
        a1 = math.atan2(end.y - E.talk.y, end.x - E.talk.x)
        r = lerp((flat(ep0) - flat(E.talk)).length, (flat(end) - flat(E.talk)).length, k)
        a = lerp(a0, a1, k)
        loc = Vector((E.talk.x + r * math.cos(a), E.talk.y + r * math.sin(a), lerp(ep0.z, end.z, k)))
        frame = Vector((-0.1, 5.2, E.ground(0.25, -4.75) + 2.4))        # puts him right of centre, Steve left
        # the view turns by its direction on a gentle ease (a moving look-at point swung it fast at the start)
        kd = sss(0.35, 2.6, t)
        d0 = (HEAD0 + Vector((0, 0, E.ground(HEAD0.x, HEAD0.y) - 0.2)) - loc).normalized()   # chapter 0's last view
        d1 = (frame - loc).normalized()
        p0 = HEAD0 + Vector((0, 0, E.ground(HEAD0.x, HEAD0.y) - 0.2))
        look = loc + d0.slerp(d1, kd) * lerp((p0 - loc).length, (frame - loc).length, kd)   # exactly the old ends
        E.focus = hn
        return loc, look, lerp(28, 35, k), lerp(3.5, 4.0, k), lerp(0.12, 0.05, k), lerp(1.6, 1.3, k)
    if shot == "s2a":
        # the hero: low, 50 mm, pushing in; three-quarters on him (he plays to Steve, not to us), the oak behind
        d = ydir(0.0)                                   # from the south: Steve on the hill at the left
        u = ss(t0, t1, t)
        back = ss(b("wind_up") - 0.1, b("wind_up") + 0.25, t)              # eases back for the wind-up: his head in
        loc = E.talk + d * (lerp(3.6, 3.0, u) + 0.9 * back) + Vector((0, 0, 0.6 + 0.15 * back))
        look = E.talk + Vector((-0.3, 0, 1.3))
        if t > b("wind_up"):
            look = look.lerp(E.hit + Vector((0, 0, 1.45)), ss(b("wind_up"), b("one_punch"), t))
        E.focus = hn
        return loc, look, 50, 3.2, 0.05, 1.5
    if shot == "s2b":
        # the whip-pan with the fist into the bark (24 mm), from his front-right; it stops dead on the hit
        c = E.hit.lerp(tf, 0.45) + Vector((0, 0, 1.15))
        loc = at(1.55, -2.45, 1.5)
        w = 1.0 - ss(t0, b("one_punch"), t)
        look = c + Vector((-1.4 * w * w, -0.4 * w * w, 0.2 * w))
        sh = 0.05 + 0.5 * math.exp(-((t - b("one_punch") - 0.02) / 0.05) ** 2)
        E.focus = hn
        return loc, look, 24, 4.0, sh, 1.9
    if shot == "s3":
        # over the Noob's shoulder (just its edge, soft): Steve walking in, stopping, deadpan
        d = flat(E.stop - E.hit).normalized()
        side = Vector((d.y, -d.x, 0))
        loc = E.hit - d * 1.4 - side * 1.9 + Vector((0, 0, 1.75))         # his shoulder a strip at the right, clear of Steve
        look = E.stop + Vector((0, 0, 1.2))
        if t < STEVE_STOP_T:
            sp, _ = steve_at(E, t)
            look = look.lerp(sp + Vector((0, 0, 1.2)), 1 - ss(STEVE_STOP_T - 0.8, STEVE_STOP_T, t))
        E.focus = hs
        return loc, look, 45, 2.8, 0.04, 1.2
    if shot == "s4":
        # the reverse, over Steve's shoulder (its edge): the Noob facing us, the oak at his side
        d = flat(E.hit - E.stop).normalized()
        side = Vector((-d.y, d.x, 0))
        loc = E.stop + d * 0.1 + side * 1.45 + Vector((0, 0, 1.55))
        look = E.hit + Vector((0, 0, 1.2)) - side * 0.25
        E.focus = hn
        return loc, look, 35, 2.8, 0.04, 1.3
    if shot == "s5a":
        # low on the trunk, his front-right: the hooks landing, the cracks spreading, his face at the left
        u = ss(t0, t1, t)
        loc = at(1.95, -3.4, 1.35) + Vector((0.0, 0.3, -0.05)) * u
        look = E.hit.lerp(tf, 0.6) + Vector((0, 0, 1.15))
        E.focus = tf + Vector((-0.5, -0.3, 0.8))
        return loc, look, 45, 4.0, 0.1 + 0.12 * (1 - ss(t0, t0 + 0.3, t)), 1.8
    if shot == "s5b":
        # Steve, 50 mm: unimpressed; the chips come in from the right and bounce off his shoulder
        d = ydir(_yawto(E.stop, E.hit) - 18)
        loc = E.stop + d * 2.9 + Vector((0, 0, 1.5))
        look = hs + Vector((0, 0, -0.38))
        E.focus = hs
        return loc, look, 50, 2.8, 0.05, 1.2
    if shot == "s5c":
        # 28 mm, low, a fast push-in: the uppercut, the burst, the landing, the tree hanging there
        u = ss(t0, b("final_hit"), t)
        v = ss(t_burst() + 0.05, b("final_hit") + 0.75, t)
        loc = at(1.95, -3.9, 0.6).lerp(at(1.75, -2.85, 0.75), u * u)
        loc = loc.lerp(at(0.3, -3.4, 0.9), v)
        look = E.hit.lerp(tf, 0.45) + Vector((0, 0, 0.95 + 0.5 * ss(b("final_hit") - 0.1, t_burst() + 0.3, t)))
        look = look.lerp(E.land.lerp(tf, 0.4) + Vector((0, 0, 1.5)), v)
        E.focus = (E.hit + Vector((0, 0, 1.0))).lerp(E.land + Vector((0, 0, 1.6)), v)
        return loc, look, 26, 4.5, 0.06, 1.8
    if shot == "s6a":
        # front three-quarter, 35 mm: his face at the left, the floating trunk (its gap) at the right
        loc = E.land + ydir(-15) * 3.6                    # low, south of him: him left, the trunk and its gap
        loc.z = E.ground(loc.x, loc.y) + 0.5              # right; Steve just out of frame, left
        look = (E.land + Vector((0, 0, 1.85))).lerp(tf + Vector((0, 0, 1.6)), 0.5) + Vector((0, 0, 0.1))
        E.focus = hn
        return loc, look, 38, 4.5, 0.04, 1.5
    if shot == "s6b":
        # Steve close, 55 mm: the shrug, the blink, "That's normal."
        d = ydir(_yawto(E.stop, E.land) - 22)
        loc = E.stop + d * 2.9 + Vector((0, 0, 1.55))
        look = hs + Vector((0, 0, -0.3))
        E.focus = hs
        return loc, look, 55, 2.8, 0.04, 1.3
    if shot == "s7":
        # the two-shot, 45 mm, a slow 5% dolly in: from the side the tear will be on, the two at the same
        # distance, their faces turning up toward us
        mid = 0.5 * (E.land + E.stop)
        d = flat(E.rift_at - mid).normalized()
        u = ss(t0, t1, t)
        loc = mid + d * lerp(6.4, 6.08, u)
        loc.z = E.ground(loc.x, loc.y) + 1.15
        look = mid.lerp(E.land, 0.18) + Vector((0, 0, 1.45))
        E.focus = E.land + Vector((0, 0, 1.6))
        return loc, look, 45, 5.6, 0.04, 1.3
    if shot == "s8a":
        # 22 mm, low in the meadow, up at the sky: the tear opens high in the clouds
        loc, _ = _cam8a(E)
        look = E.rift_at + Vector((0, 0, -9.0 + 4.0 * ss(t0, t1, t)))
        E.focus = E.rift_at
        return loc, look, 22, 1.4, 0.05 + 0.25 * math.exp(-((t - b("rift") - 0.2) / 0.2) ** 2), 1.0
    if shot == "s8b":
        # 50 mm, from where they stand, a slow push in on the core; the eye opens; the last 1.5 s held
        # (a dolly, not a zoom: the camera travels toward the core so the rim, the tunnel and the eye part)
        mid = 0.5 * (E.land + E.stop) + Vector((-1.0, -0.5, 1.7))      # beside them, clear of the leaves
        u = ss(t0, b("eye", 1) - 1.5, t)
        core = E.eye3d.matrix_world.translation
        d = (core - mid).normalized()
        sd = d.cross(Vector((0, 0, 1))).normalized()
        loc = mid + d * 13.0 * u + sd * 1.8 * u
        look = E.rift_at + (core - E.rift_at) * u
        return loc, look, lerp(50, 56, u), 64.0, 0.03 * (1 - u) + 0.015, 1.0
    return Vector((0, -8, 3)), Vector((0, 0, 1)), 30, 64.0, 0.0, 1.0


# ------------------------------------------------------------------ the finish: the tear's glow
def finish(E):
    """After the render: the tear's magenta bloom, and its light shafts - rays of its glow streaming out
    from the core across the sky (a radial blur of the bright magenta, as film god-rays are made)."""
    def f(path, mist_path):
        M.finish_forest(path, mist_path)
        if E.frame_t < b("rift"):
            return
        import numpy as np
        from PIL import Image, ImageChops, ImageFilter
        im = Image.open(path).convert("RGB")
        r, g, b_ = im.split()
        hot = ImageChops.subtract(ImageChops.add(r, b_, scale=2.0), g)        # magenta-ish and bright
        hot = hot.point(lambda v: max(0, v - 120) * 2)
        glow = Image.merge("RGB", (hot, hot.point(lambda v: int(v * 0.2)), hot.point(lambda v: int(v * 0.9))))
        w, h = im.size
        glow = glow.filter(ImageFilter.GaussianBlur(w / 90)).point(lambda v: int(v * 0.55))
        im = ImageChops.add(im, glow)
        k_open = ss(b("rift") + 0.4, b("rift") + 1.8, E.frame_t)
        a = np.asarray(im, np.float32)
        rr, gg, bb = a[..., 0], a[..., 1], a[..., 2]
        rim = np.clip(((rr + bb) / 2 - gg - 70) * 2.5, 0, 255) * (rr > 170)     # the saturated rim only
        if k_open > 0 and (rim > 40).sum() > 50:
            ys, xs = np.nonzero(rim > 40)
            cx, cy = xs.mean(), ys.mean()
            src = Image.fromarray(rim.astype(np.uint8)).filter(ImageFilter.GaussianBlur(w / 300))
            n, step, dec = 20, 0.06, 0.9
            acc = np.zeros((h, w), np.float32)
            for k in range(1, n + 1):
                sc_ = 1.0 + step * k                                       # outward from the core
                t_ = src.transform((w, h), Image.AFFINE, (1 / sc_, 0, cx - cx / sc_, 0, 1 / sc_, cy - cy / sc_),
                                   resample=Image.BILINEAR)
                acc += np.asarray(t_, np.float32) * (dec ** k)
            acc *= 0.7 * k_open / (sum(dec ** k for k in range(1, n + 1)) / 4)
            a = a.copy()
            a[..., 0] += acc
            a[..., 1] += acc * 0.3
            a[..., 2] += acc * 0.92
            im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        im.save(path)
    return f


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
    B["_tl"] = tl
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
    E.cuts = sorted(t0 for _, t0 in shot_list()) + [b("final_hit"), t_burst()]
    E.frame_t = 0.0
    M._render(E, frames, out, apply, finish(E))


if __name__ == "__main__":
    main()
