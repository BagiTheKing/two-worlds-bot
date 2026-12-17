"""The movie, chapter 4 ("This Block Shouldn't Exist"), v3: the creator's notes of 2026-12-11 on v2, with Episode 1
v10's techniques (a key light that follows the camera, handheld drift, matte materials, breathing and blinks, no
vignette). v2 is movie_ep04.py, kept as it was (Episode 5 still imports it).

v3: a 10-frame glitch shudder before the block tears loose, the dragon back to its dark scales through a glitch
flicker and never sealed in glass; the Noob alive on the neck, landing on top of the spawn pad, a bounce, pushing
himself up over 11 frames; Steve clear of the dragon and its stones; a step-and-poke; a crackling magenta-cyan arc
from the ring's rim; the cube 0.4 m further from the ring; Patch warping in in open air and banking to a hover; the
scan across open air into the cube; every Patch shot re-blocked; the Noob's head matte; no red light on Steve.
Sound and timing: episodes/movie_ep04_v3.json (movie/ep04_v3).

The v2 notes:

The creator's notes (2026-11-26, story/movie/ep04_shots.md): it picks up Episode 3 v3's last frame (the frozen
dragon over the obby's spawn pad, the Noob on its neck, Steve below, the portal flickering, the kicked cobblestones
hanging, REALITY 92%). One last missing-texture shudder: a glitching cube rips out of the dragon's chest and drops
onto the blue terrace, the jolt flings the Noob down after it (a spawn ring lights under him: a new checkpoint);
the glitch crystal that held the frozen players seals the dragon where it hangs. The Noob touches the cube twice:
each time he bursts, respawns, and a tether from the spawn ring feeds the cube, which swells (0.45 -> 0.85 ->
1.45 m) while REALITY drops (92 -> 89 -> 85). Patch squeezes out of the portal, stops between the Noob's fist and
the cube, scans it from the front right; then turns to the Noob: "Wait. I know you." The twist in silence.
Sound and timing: episodes/movie_ep04_the_block.json (movie/ep04).

    python src/lookdev/movie_ep04.py TIMELINE VOICE TEX_DIR ASSETS OUT_DIR [--times 1.0,5.0] [--res 720]
"""
import argparse
import json
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import movie_ep00 as M                                                # noqa: E402
import movie_ep02 as E2                                               # noqa: E402
import movie_ep03 as E3                                               # noqa: E402
from ep10_entrance import FPS, lerp, ss                              # noqa: E402

B = M.B
_yaw, _wrap, _clamp, _cr = E2._yaw, E2._wrap, E2._clamp, E2._cr
life = E2.life
gp = E3.gp
_face_to, _look, _run, _lie = E3._face_to, E3._look, E3._run, E3._lie
EP3_TL = os.path.join(HERE, "..", "..", "movie", "ep03_v3", "timeline.json")

# ------------------------------------------------------------------ the place (Ep3's obby; metres, z up)
RING = Vector((-6.9, 0.2, 0.0))          # the spawn ring on the blue terrace (centre back)
SHIFT = Vector((0.4, 0.0, 0.0))          # v3: the cube 0.4 m further right (away from the ring), the Noob's marks with it
CUBE = Vector((-4.85, -1.55, 0.0)) + SHIFT   # the cube, the terrace's front right corner (it hovers; at its biggest it
SIZES = (0.45, 0.85, 1.45)               # overhangs the terrace's east edge by a hand)
HOVER = 0.15                             # its bottom above the terrace
N_LOOK = Vector((-5.75, -1.0, 0.0)) + SHIFT   # the Noob crouching to it ("A secret block!")
POKE_N = Vector((-5.48, -1.15, 0.0)) + SHIFT  # stepping in to poke
CHOP_N = Vector((-6.08, -1.32, 0.0)) + SHIFT  # the karate chop (it is 0.85 m now)
WIND_N = Vector((-6.75, -1.05, 0.0))     # the third swing, wound up (1.45 m now): an arm's length clear of it
REACT_N = Vector((-6.95, -0.8, 0.0))     # he hops back from Patch
STEVE_CLEAR = Vector((-2.5, -2.25, 0.0))  # Steve's step back out from under the shuddering dragon (clear of the stones)
STEVE_EDGE = Vector((-2.55, -1.0, 0.0))  # Steve at the grey pad's west edge, across the 1 m gap
STEVE_BACK = Vector((-2.1, -1.3, 0.0))   # his half step back when Patch appears
P_FLASH = Vector((-3.35, 0.9, 2.7))      # v3: Patch warps in here, in the open air over the gap between the platforms
P_STOP = Vector((-5.98, -1.2, 1.55))     # between the fist and the cube
P_SCAN = Vector((-3.35, -0.25, 2.05))    # v3: over the gap, north-east of the cube: the scan crosses open air into it,
                                         # away from the Noob (the three of them a triangle)
P_TURN = Vector((-6.1, -2.4, 1.75))      # recognising him, it drifts close to the Noob
P_TWIST = Vector((-6.15, -2.05, 1.8))    # the two-shot: a little closer to the Noob ("From a world that got deleted.")
FLOOR_PAD = 0.12                         # the spawn pad's top with its neon rim: nothing of the Noob goes under it
# the Noob's faces (the creator, 2026-11-27: happy lines need a happy face, an open smile; sad only for "You do?")
JOY = {"both_h": 1.95, "both_w": 1.05, "both_bm": 0.2, "both_py": 0.3, "m_arch": -1.2, "m_w": 2.6, "m_o": 0.55,
       "m_up": 0.6, "m_r": 0.4, "m_vee": 0.0, "_joy": 1}
GRIN = {"both_h": 1.8, "both_bm": 0.3, "m_arch": -0.9, "m_w": 2.3, "m_o": 0.3, "m_up": 0.7, "m_vee": 0.0, "_joy": 1}


def b(name, i=0):
    return B[name][i]


# ------------------------------------------------------------------ the build
def build(tl, tex_dir, assets, res, samples):
    E = E3.build(tl, tex_dir, assets, res, samples)
    E.B4 = {k: tuple(v) for k, v in tl["beats"].items()}
    E.B3 = {k: tuple(v) for k, v in json.load(open(EP3_TL))["beats"].items()}
    E.T3 = json.load(open(EP3_TL))["length"]
    _cube_block(E)
    _ring(E)
    _tether(E)
    _sparks(E)
    _shock(E)
    _patch(E)
    _warp(E)
    _bars(E)
    E.prepped = False
    return E


def _emission(name, rgb, strength, alpha=True):
    return E3._emit_mat(name, rgb, strength)


def _cube_block(E):
    """The glitch block: the missing texture (magenta and black checks, four a face whatever its size) glowing more as
    it grows, a magenta rim, the checks stepping now and then (live corrupted code); a pink light inside."""
    m = bpy.data.materials.new("glitch_block")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Color1"].default_value = (1.0, 0.0, 0.85, 1)
    ck.inputs["Color2"].default_value = (0.01, 0.0, 0.01, 1)
    ck.inputs["Scale"].default_value = 4.0
    nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    rim = nt.nodes.new("ShaderNodeMix")
    rim.data_type = "RGBA"
    rim.blend_type = "ADD"
    nt.links.new(lw.outputs["Fresnel"], rim.inputs[0])
    nt.links.new(ck.outputs["Color"], rim.inputs[6])
    rim.inputs[7].default_value = (1.0, 0.25, 0.9, 1)
    nt.links.new(ck.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(rim.outputs[2], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 0.6
    bs.inputs["Roughness"].default_value = 0.55
    E.blk_emit = bs.inputs["Emission Strength"]
    E.blk_map = mp
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.active_object
    ob.name = "glitch_block"
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width = 0.015
    bv.segments = 2
    ob.data.materials.append(m)
    ob.location = (0, 0, -300)
    E.blk = ob
    L = bpy.data.lights.new("blk_light", "POINT")
    L.color = (1.0, 0.2, 0.85)
    L.shadow_soft_size = 0.3
    lo = bpy.data.objects.new("blk_light", L)
    E.sc.collection.objects.link(lo)
    lo.location = (0, 0, -300)
    E.blk_light = lo


def _ring(E):
    """A round spawn pad (white, a cyan neon ring): it lights when the Noob lands on it, like a checkpoint."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.95, depth=0.06)
    pad = bpy.context.active_object
    pad.name = "spawn_ring_pad"
    pm = bpy.data.materials.new("ring_pad")
    pm.use_nodes = True
    pb = pm.node_tree.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.85, 0.87, 0.9, 1)
    pb.inputs["Roughness"].default_value = 0.5
    pad.data.materials.append(pm)
    pad.location = RING + Vector((0, 0, 0.03))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.82, minor_radius=0.045, major_segments=64, minor_segments=8)
    tor = bpy.context.active_object
    tor.name = "spawn_ring_neon"
    m = bpy.data.materials.new("ring_neon")
    m.use_nodes = True
    nb = m.node_tree.nodes["Principled BSDF"]
    nb.inputs["Base Color"].default_value = (0.1, 0.9, 1.0, 1)
    nb.inputs["Emission Color"].default_value = (0.1, 0.9, 1.0, 1)
    nb.inputs["Emission Strength"].default_value = 0.0
    tor.data.materials.append(m)
    tor.location = RING + Vector((0, 0, 0.07))
    E.ring_emit = nb.inputs["Emission Strength"]
    E.ring_pad, E.ring_neon = pad, tor


TETH_N = 18                                                        # points along each strand of the arc


def _tether(E):
    """v3 (the creator: a crackling magenta-cyan glitch arc, not a solid white pipe): two thin jagged strands of
    light, re-drawn every two frames, magenta and cyan, from the spawn pad's outer rim on the floor into the cube."""
    E.teth = []
    for k, col in enumerate(((1.0, 0.08, 0.8), (0.1, 0.85, 1.0))):
        cu = bpy.data.curves.new(f"tether_{k}", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.012
        cu.bevel_resolution = 1
        sp = cu.splines.new("POLY")
        sp.points.add(TETH_N - 1)
        ob = bpy.data.objects.new(f"tether_{k}", cu)
        E.sc.collection.objects.link(ob)
        m, mx, em = E3._emit_mat(f"tether_{k}", col, 6.0)
        cu.materials.append(m)
        ob.visible_shadow = False
        ob.hide_render = True
        E.teth.append((ob, mx))


def _sparks(E):
    m, mx, em = E3._emit_mat("spark", (1.0, 0.15, 0.85), 12.0)
    rnd = random.Random(21)
    E.sparks = []
    for k in range(22):
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"spark_{k}"
        s = rnd.uniform(0.04, 0.09)
        ob.scale = (s, s, s)
        ob.data.materials.append(m)
        ob.visible_shadow = False
        ob.location = (0, 0, -300)
        v = Vector((rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(-1.0, 3.5)))
        E.sparks.append((ob, v, rnd.uniform(0.35, 0.8)))


def _shock(E):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.03, major_segments=64, minor_segments=6)
    ob = bpy.context.active_object
    ob.name = "shockwave"
    m, mx, em = E3._emit_mat("shock", (1.0, 0.3, 0.9), 8.0)
    ob.data.materials.append(m)
    ob.visible_shadow = False
    ob.location = (0, 0, -300)
    E.shock, E.shock_mix = ob, mx


def _patch(E):
    from patch import build_patch
    E.PA = build_patch(E.sc.collection, size=0.42, name="patch")
    E.PA.root.location = (0, 0, -300)
    L = bpy.data.lights.new("patch_screen", "AREA")              # the screen's glow on what it faces
    L.energy, L.color, L.size = 12.0, (0.1, 0.8, 1.0), 0.3
    lo = bpy.data.objects.new("patch_screen", L)
    E.sc.collection.objects.link(lo)
    lo.parent = E.PA.root
    lo.location = (0, -0.32, 0.0)
    lo.rotation_euler = (math.radians(-90), 0, 0)                # emitting toward -y, away from the screen (it used to
                                                                  # face into the glossy screen and wash the eye out)
    E.PA.glow = lo


def _warp(E):
    """Where Patch squeezes out of the portal: a cyan disc of light on the membrane and pixels rushing in."""
    bpy.ops.mesh.primitive_circle_add(vertices=32, radius=1.0, fill_type="NGON")
    ob = bpy.context.active_object
    ob.name = "warp_disc"
    ob.rotation_euler = (math.radians(90), 0, 0)
    m, mx, em = E3._emit_mat("warp", (0.12, 0.45, 1.0), 4.0)    # v3: a blue glow, soft at its edge (not a white disc)
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 1.6
    k = nt.nodes.new("ShaderNodeMath")
    k.operation = "MULTIPLY"
    nt.links.new(tc.outputs["Object"], gr.inputs["Vector"])
    nt.links.new(gr.outputs["Fac"], pw.inputs[0])
    nt.links.new(pw.outputs[0], k.inputs[1])
    nt.links.new(k.outputs[0], mx.inputs[0])
    ob.data.materials.append(m)
    ob.visible_shadow = False
    ob.location = (0, 0, -300)
    E.warp, E.warp_mix = ob, k                                   # warp() animates k.inputs[0]
    rnd = random.Random(33)
    E.pix = []
    m2, _, _ = E3._emit_mat("warp_pix", (0.15, 0.55, 1.0), 5.0)
    for k in range(14):
        bpy.ops.mesh.primitive_cube_add(size=0.07)
        p = bpy.context.active_object
        p.name = f"warp_pix_{k}"
        p.data.materials.append(m2)
        p.visible_shadow = False
        p.location = (0, 0, -300)
        a = rnd.uniform(0, 2 * math.pi)
        E.pix.append((p, Vector((math.cos(a), 0, math.sin(a))) * rnd.uniform(0.7, 1.6)))


def _bars(E):
    """Patch's scan read-out beside the cube: three small bars of light, flickering."""
    m, mx, em = E3._emit_mat("scan_bars", (0.2, 0.9, 1.0), 6.0)
    E.bars = []
    for k in range(3):
        bpy.ops.mesh.primitive_plane_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"scan_bar_{k}"
        ob.data.materials.append(m)
        ob.visible_shadow = False
        ob.location = (0, 0, -300)
        E.bars.append(ob)


# ------------------------------------------------------------------ Episode 3's last instant
def _use(E, which):
    B.clear()
    B.update(E.B3 if which == 3 else E.B4)


def ep3_world(E, t):
    """Everything as Episode 3 left it (its last instant), the portal and spinners still alive."""
    _use(E, 3)
    T3 = E.T3
    E3.light(E, T3 + t)
    E3.tunnel(E, T3)
    E3.portal(E, T3 + t)
    E3.ahead(E, T3)
    E3.hologram(E, T3)
    E3.dragon(E, T3)
    E3.wall(E, T3)
    E3.crystals(E, T3)
    E3.ledge(E, T3)
    E3.respawn_fx(E, T3)
    E3.players(E, T3)
    _use(E, 4)


def prepare(E):
    """Measured once (every shard): the frozen dragon's pose, the Noob's place on its neck, Ep3's last camera;
    the crystal shell over the dragon."""
    if E.prepped:
        return
    E.prepped = True
    ep3_world(E, 0.0)
    _use(E, 3)
    E3.steve(E, E.T3)
    cap = {}
    set0 = M.set_noob

    def keep(E_, loc, yaw, pz, face, t, **kw):                    # the Noob's pose on the neck (the slide starts there)
        if kw.get("N") is None:
            cap["pz"] = dict(pz)
            cap["face"] = dict(face)
        return set0(E_, loc, yaw, pz, face, t, **kw)
    M.set_noob = keep
    try:
        E3.noob(E, E.T3)
    finally:
        M.set_noob = set0
    E.e3_pz = {k: v for k, v in cap.get("pz", {}).items() if k != "root_yaw"}
    E.e3_face = cap.get("face", {})
    E.noob_scale0 = getattr(E, "noob_scale0", E.N.root.scale[0])
    bpy.context.view_layer.update()
    E.cam_open = E3._neck_side(E, 26, dist=8.5)
    _use(E, 4)
    D = E.D
    E.d_root = Vector(D.root.location)
    E.d_rot = tuple(D.root.rotation_euler)
    E.chest = D.root.matrix_world @ Vector((0, 0, -0.55))
    E.n0 = Vector(E.N.root.location)
    E.n0_rot = tuple(E.N.root.rotation_euler)
    E.burst_scale = {k: tuple(o.scale) for k, o in E.burst_parts.items()}
    E.shell = []                                                   # v3: no crystal shell (the dragon stays its own dark scales)
    _matte_noob(E)
    E.n_meshes = [o for o in E.N.root.children_recursive if o.type == "MESH"]


def _matte_noob(E):
    """v3 (the creator): the Noob's head (and his yellow arms, so they match) a clean solid matte Roblox yellow: no
    pixel grid, no gloss (roughness 0.6, specular 0.25, no coat), smooth shading with weighted normals; the face
    plate's skin flat yellow too."""
    from noob import YELLOW, _lin
    m = bpy.data.materials.new("noob_yellow_matte")
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*_lin(YELLOW), 1)
    bs.inputs["Roughness"].default_value = 0.6
    bs.inputs["Specular IOR Level"].default_value = 0.25
    if "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value = 0.0
    for ob in E.N.root.children_recursive:
        if ob.type != "MESH" or ob == E.N.face:
            continue
        if any(s.material and "yellow" in s.material.name for s in ob.material_slots):
            for s in ob.material_slots:
                s.material = m
            for p in ob.data.polygons:
                p.use_smooth = True
            if "wn" not in ob.modifiers:
                wn = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
                wn.keep_sharp = True
    for img in bpy.data.images:
        if img.name.endswith("_skin") and img.size[0] == 8 and "noob" in img.name.lower():
            c = [v / 255 for v in YELLOW]
            img.pixels = (c + [1.0]) * 64
            img.update()
    # the face plate: its skin matte like the head (it was smooth plastic, 0.32), the eyes still glossy domes
    fm = E.N.face.active_material
    bs = next((n_ for n_ in fm.node_tree.nodes if n_.type == "BSDF_PRINCIPLED"), None) if fm else None

    def retune(inp, base_old, base_new, k_new):
        if not inp.is_linked:
            inp.default_value = base_new
            return
        n_ = inp.links[0].from_node
        if n_.type != "MATH":
            return
        for i_ in n_.inputs[:2]:
            if not i_.is_linked and abs(i_.default_value - base_old) < 1e-3:
                i_.default_value = base_new
            elif i_.is_linked and i_.links[0].from_node.type == "MATH":
                for j_ in i_.links[0].from_node.inputs[:2]:
                    if not j_.is_linked and 0.2 < abs(j_.default_value) < 0.6:
                        j_.default_value = k_new
    if bs is not None:
        retune(bs.inputs["Roughness"], 0.32, 0.6, 0.59)
        retune(bs.inputs["Specular IOR Level"], 0.5, 0.25, 0.75)


# ------------------------------------------------------------------ the shots
SHOTS = [("open", "shudder", 0), ("drop", "tearoff", 0), ("getup", "fall", 0.6), ("secret", "noob_secret", 0),
         ("warn", "lean", 0), ("master", "poke1", 0), ("grew", "stare", 0.45), ("master2", "noob_again", 0),
         ("arrive", "patch_in", 0), ("stop", "patch_stop", 0), ("react", "react", 0), ("cube", "noob_cube", 0),
         ("name", "patch_name", 0), ("scan", "scan", 0), ("feed", "patch_feed", 0), ("helping", "noob_helping", 0),
         ("no", "sigh", 0), ("turn", "turn", 0), ("doyou", "noob_doyou", 0), ("two", "drift", 0),
         ("stunned", "hold", 0), ("glance", "hold", 1.65)]


def shot_bounds():
    return [(name, b(beat) + off) for name, beat, off in SHOTS]


def which(t):
    bs = shot_bounds()
    for i, (name, t0) in enumerate(bs):
        t1 = bs[i + 1][1] if i + 1 < len(bs) else 1e9
        if t < t1:
            return name, t0, t1
    return bs[-1][0], bs[-1][1], 1e9


# ------------------------------------------------------------------ the cube
def _back(u):
    """Ease out with an overshoot (pops slightly past, settles)."""
    u = min(1.0, max(0.0, u))
    c = 2.2
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


def cube_size(t):
    s = SIZES[0]
    for k, rb in ((1, "respawn1"), (2, "respawn2")):
        g = b(rb) + 0.6
        s = lerp(s, SIZES[k], _back((t - g) / 0.3)) if t >= g else s
    return s


def cube_centre(E, t):
    """Ripped out of the chest at the tear-off, a throw down onto the terrace, a bounce, then hovering."""
    s = cube_size(t)
    t0, t1 = b("tearoff") + 0.05, b("fall") + 0.35
    land = CUBE + Vector((0, 0, s / 2))
    if t < t0:
        return None
    if t < t1:
        u = (t - t0) / (t1 - t0)
        a = E.chest
        T = t1 - t0
        vz = (land.z - a.z + 4.9 * T * T) / T
        tt = u * T
        p = a.lerp(land, u)
        p.z = a.z + vz * tt - 4.9 * tt * tt
        return p
    dt = t - t1
    bounce = 0.22 * abs(math.sin(min(dt, 0.45) / 0.45 * math.pi)) * (dt < 0.45)
    rise = HOVER * ss(0.45, 0.9, dt)
    bob = 0.03 * math.sin(t * 2.1) * ss(0.9, 1.4, dt)
    return land + Vector((0, 0, bounce + rise + bob))


def cube(E, t):
    c = cube_centre(E, t)
    if c is None:
        E.blk.location = (0, 0, -300)
        E.blk_light.location = (0, 0, -300)
        return
    s = cube_size(t)
    k = int(round(t * FPS))
    jit = Vector((0, 0, 0))
    glitchy = (k * 7919 % 29) < 3                                # now and then the code stutters
    if glitchy:
        jit = Vector((((k * 31) % 7 - 3) * 0.012, ((k * 17) % 5 - 2) * 0.012, 0))
    E.blk.location = c + jit
    E.blk.scale = (s, s, s)
    spin = 0.0
    if t < b("fall") + 0.35:
        spin = (t - b("tearoff")) * 7.0
    E.blk.rotation_euler = (spin * 0.7, spin, math.radians(18) + 0.15 * math.sin(t * 0.6) + spin * 0.4)
    E.blk_map.inputs["Location"].default_value = (0.25 * (k // 6 % 2) if glitchy else 0.0, 0, 0)
    stage = 0 if t < b("respawn1") + 0.6 else (1 if t < b("respawn2") + 0.6 else 2)
    E.blk_emit.default_value = (0.6, 1.4, 2.5)[stage] * (1.6 if glitchy else 1.0)
    E.blk_light.location = c + Vector((0, 0, 0))
    E.blk_light.data.energy = 22.0 * s ** 2 * (1, 1.3, 1.6)[stage]   # v3: much less pink spill on Steve


def tether(E, t):
    on = None
    for rb, big in (("respawn1", False), ("respawn2", True)):
        if b(rb) + 0.1 <= t < b(rb) + 0.6:
            on = (rb, big)
    if on is None:
        for ob, _ in E.teth:
            ob.hide_render = True
        return
    rb, big = on
    u = (t - b(rb) - 0.1) / 0.5
    c = cube_centre(E, t)
    s = cube_size(t)
    d = Vector((c.x - RING.x, c.y - RING.y, 0)).normalized()
    side = Vector((-d.y, d.x, 0))
    a = RING + d * 0.95 + Vector((0, 0, 0.06))                    # the pad's outer rim, on the floor
    tip = c - d * (s / 2) + Vector((0, 0, -0.1 * s))               # into the cube's near face
    reach = min(1.0, u / 0.35)                                     # it runs from the rim to the cube, then holds
    end = a.lerp(tip, reach)
    k = int(round(t * FPS)) // 2                                   # a new crackle every two frames
    for j, (ob, mx) in enumerate(E.teth):
        r = random.Random(k * 13 + j * 101)
        pts = ob.data.splines[0].points
        for i in range(TETH_N):
            x = i / (TETH_N - 1)
            p = a.lerp(end, x) + Vector((0, 0, (0.35 + 0.15 * big) * math.sin(math.pi * x) * reach))
            if 0 < i < TETH_N - 1:
                jit = 0.07 * math.sin(math.pi * x) + 0.02
                p = p + side * r.uniform(-jit, jit) + Vector((0, 0, r.uniform(-jit, jit) * 0.8))
            pts[i].co = (p.x, p.y, p.z, 1.0)
        ob.data.bevel_depth = (0.016 if big else 0.012) * (0.8 + 0.4 * r.random())
        ob.hide_render = r.random() < 0.12                         # a strand drops out now and then
        mx.inputs[0].default_value = 0.75 + 0.25 * r.random()


def shockwave(E, t):
    for rb in ("respawn1", "respawn2"):
        g = b(rb) + 0.6
        if g <= t < g + 0.4:
            u = (t - g) / 0.4
            E.shock.location = CUBE + Vector((0, 0, 0.1))
            r = 0.6 + 2.6 * u
            E.shock.scale = (r, r, 1)
            E.shock_mix.inputs[0].default_value = 1 - u
            return
    E.shock.location = (0, 0, -300)


def sparks(E, t):
    t0 = b("tearoff") + 0.03
    for ob, v, life_ in E.sparks:
        dt = t - t0
        if 0 <= dt < life_:
            ob.location = E.chest + v * dt + Vector((0, 0, -4.9 * dt * dt))
            ob.hide_render = False
        else:
            ob.location = (0, 0, -300)


def ring(E, t):
    land = b("fall") + 0.85
    flare = math.exp(-((t - land) / 0.15) ** 2) * 6.0
    pulse = sum(math.exp(-((t - (b(r) + 0.05)) / 0.2) ** 2) for r in ("respawn1", "respawn2")) * 5.0
    E.ring_emit.default_value = (2.5 * ss(land, land + 0.2, t) + flare + pulse)


def bars(E, t):
    on = ss(b("scan") + 0.8, b("scan") + 1.0, t) * (1 - ss(b("patch_grows", 1), b("patch_grows", 1) + 0.2, t))
    s = cube_size(t)
    c = cube_centre(E, t) or CUBE
    for k, ob in enumerate(E.bars):
        if on <= 0.01:
            ob.location = (0, 0, -300)
            continue
        st = int(t * 8)                                           # v3: a small read-out standing in front of the cube's
        h = 0.06 + 0.22 * abs(math.sin(st * (1.7 + 0.9 * k) + 2.1 * k))   # south face, the bars stepping like a meter
        ob.location = c + Vector((-s / 2 + 0.18 + 0.11 * k, -s / 2 - 0.12, s / 2 - 0.38 + h / 2))
        ob.scale = (0.07 * on, h, 1.0)
        ob.rotation_euler = (math.radians(90), 0, 0)


# ------------------------------------------------------------------ the dragon
def dragon(E, t):
    """Frozen as Episode 3 left it; one last violent shudder in the missing texture; the cube rips out and it snaps
    back to its dark scales; the glitch crystal grows over it, wingtips first, and seals it."""
    D = E.D
    off, rot, on = dragon_shake(t)
    D.root.location = E.d_root + off
    D.root.rotation_euler = tuple(a + r_ for a, r_ in zip(E.d_rot, rot))
    for ob in D.meshes:
        ob.material_slots[0].material = E.checker if on else D.mat
    bpy.context.view_layer.update()


SHUDDER = 10                                                       # frames of the glitch shudder before the tear-off
CHECKER_ON = (1, 1, 0, 1, 0, 1, 1, 0, 1, 1)                        # its missing-texture frames, glitching on and off
AFTER_ON = (1, 0, 1, 0, 0, 1, 0)                                   # back to the dark scales: a decaying flicker


def dragon_shake(t):
    """v3 (the creator): Episode 3's frozen dragon, dark and still but for a faint tremble; a visible 10-frame
    glitch shudder (the missing texture flickering on and off, the whole body jolting harder each frame) right before
    the block breaks loose; then a short decaying flicker back to its own dark scales, and still. Never glass.
    Returns (location offset, rotation offset (radians), missing texture on)."""
    k = int(round(t * FPS))
    k_tear = int(round((b("tearoff") + 0.05) * FPS))
    k0 = k_tear - SHUDDER
    r = random.Random(k * 31 + 7)
    rv = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.6, 0.6)))
    if k < k0:
        amp = 0.006 * (1 + math.sin(t * 7.0))                      # Ep3's freeze: barely trembling
        flick = k in (int(0.55 * FPS), int(0.55 * FPS) + 1)         # one last 2-frame flicker left from Ep3's glitch
        return rv * amp, (0.0, 0.0, 0.0), flick
    if k < k_tear:
        i = k - k0
        u = (i + 1) / SHUDDER
        amp = 0.04 + 0.16 * u
        a = math.radians(1.2 + 2.6 * u)
        return rv * amp, (r.uniform(-1, 1) * a, r.uniform(-1, 1) * a, r.uniform(-1, 1) * a), bool(CHECKER_ON[i])
    i = k - k_tear
    if i < len(AFTER_ON):
        u = 1 - i / len(AFTER_ON)
        return rv * 0.08 * u, (0.0, 0.0, 0.0), bool(AFTER_ON[i])
    return Vector((0, 0, 0)), (0.0, 0.0, 0.0), False


# ------------------------------------------------------------------ Patch
def _patch_keys():
    """v3: it warps in over the gap (in open air), steadies, banks round north of the cube and settles between the
    fist and the cube; glides north of the cube to scan it from over the gap; after "No." it glides to the Noob,
    arrives and holds still before it speaks; drifts a little closer for the twist."""
    T = b
    return [
        (T("patch_in") + 0.7, P_FLASH),
        (T("patch_in") + 0.95, P_FLASH + Vector((-0.2, -0.05, -0.05))),
        (T("patch_in") + 1.5, Vector((-5.0, 0.05, 2.2))),
        (T("patch_in") + 2.05, P_STOP),
        (T("scan") + 0.05, P_STOP),
        (T("scan") + 0.45, Vector((-4.6, 0.15, 2.3))),
        (T("scan") + 0.9, P_SCAN),
        (T("turn") + 0.15, P_SCAN),
        (T("turn") + 0.45, Vector((-4.6, 0.1, 2.3))),
        (T("turn") + 0.85, P_TURN),
        (T("drift"), P_TURN),
        (T("drift", 1) + 0.1, P_TWIST),
    ]


LINES_P = ("patch_stop", "patch_name", "patch_feed", "patch_grows", "patch_know_a", "patch_know_b", "patch_deleted")


def _speaking(t, who_lines, pre=0.15, post=0.25):
    return any(b(x) - pre <= t < b(x, 1) + post for x in who_lines)


def _speak_k(t, who_lines):
    """0..1, eased in and out around its lines (no snap when it starts or stops talking)."""
    k = 0.0
    for x in who_lines:
        k = max(k, ss(b(x) - 0.4, b(x) - 0.05, t) * (1 - ss(b(x, 1) + 0.1, b(x, 1) + 0.5, t)))
    return k


def _patch_yaw(E, t, p, v, cam):
    """Where Patch faces: along its flight while it banks in; the cube while scanning; Steve on his "No."; else the
    Noob; always cheated toward the shot's camera (more while it talks, eased), so its screen reads three-quarter
    front, never its blank side."""
    N_ = (REACT_N if t >= b("react") else WIND_N) + Vector((0, 0, 1.3))
    scanning = b("scan") + 0.6 <= t < b("patch_feed") - 0.1
    if t < b("patch_in") + 1.9 and v.length > 0.6:
        tgt = p + v
    elif scanning:
        tgt = cube_centre(E, t)
    elif b("sigh") <= t < b("turn"):
        tgt = gp(E, STEVE_BACK) + Vector((0, 0, 1.5))
    elif b("scan") <= t < b("scan") + 0.6 or b("turn") <= t < b("turn") + 0.85:
        tgt = p + v if v.length > 0.6 else N_
    else:
        tgt = N_
    to = tgt - p
    yaw = _yaw(Vector((to.x, to.y, 0)))
    if t >= b("patch_in") + 1.9 and not scanning:
        tc = cam - p
        k = 0.3 + 0.3 * _speak_k(t, LINES_P)
        yaw = yaw + _wrap(_yaw(Vector((tc.x, tc.y, 0))) - yaw) * k
    return yaw


def patch_pos(t):
    K = _patch_keys()
    if t <= K[0][0]:
        return K[0][1].copy()
    for i in range(len(K) - 1):
        if K[i][0] <= t < K[i + 1][0]:
            u = ss(0, 1, (t - K[i][0]) / (K[i + 1][0] - K[i][0]))
            p0 = K[max(0, i - 1)][1]
            p3 = K[min(len(K) - 1, i + 2)][1]
            if (K[i + 1][1] - K[i][1]).length < 1e-3:
                return K[i][1].copy()
            return _cr(p0, K[i][1], K[i + 1][1], p3, u)
    return K[-1][1].copy()


def patch(E, t):
    from patch import set_patch
    P = E.PA
    t_in = b("patch_in") + 0.7                                     # resolved out of the flash
    if t < t_in:
        P.root.location = (0, 0, -300)
        P.glow.data.energy = 0.0
        set_patch(P, {"scan": 0})
        return
    p = patch_pos(t)
    dt = 0.04
    v = (patch_pos(t + dt) - patch_pos(t - dt)) / (2 * dt)
    a = (patch_pos(t + dt) - 2 * p + patch_pos(t - dt)) / (dt * dt)
    bob = 0.05 * math.sin(t * 2.4) + 0.02 * math.sin(t * 5.3 + 1)
    T0 = b("turn")
    if T0 + 0.85 <= t < b("patch_know_a"):                         # recognition: it holds still before it speaks
        bob *= 0.25
    cam = Vector(E.cam_loc_now)
    yaw = _patch_yaw(E, t, p, v, cam)
    # a drone: nose down as it speeds forward, nose up to brake, banking into turns
    fw = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
    side = Vector((-fw.y, fw.x, 0))
    pitch = _clamp(a.dot(fw) * 0.6 + v.dot(fw) * 3.0, -16, 16)
    roll = _clamp(a.dot(side) * 1.1 + v.dot(side) * 2.0, -22, 22)
    if b("scan") + 0.6 <= t < b("patch_feed") - 0.1:              # aiming down into the cube's centre
        c = cube_centre(E, t)
        d = c - p
        aim = math.degrees(math.atan2(-d.z, Vector((d.x, d.y, 0)).length))
        pitch += aim * ss(b("scan") + 0.6, b("scan") + 0.85, t) * (1 - ss(b("patch_feed") - 0.35, b("patch_feed") - 0.1, t))
    rec = T0 + 0.85
    if rec <= t < rec + 0.4:                                       # recognition: a small tip back
        pitch -= 7 * math.sin(math.pi * (t - rec) / 0.4)
    pop = _back((t - t_in) / 0.25) if t < t_in + 0.25 else 1.0    # out of the flash with an overshoot
    P.root.location = p + Vector((0, 0, bob))
    P.root.rotation_euler = (math.radians(pitch), math.radians(roll), math.radians(yaw))
    P.root.scale = (pop, pop, pop)
    flare = 25 * math.exp(-((t - rec - 0.1) / 0.2) ** 2)           # the fins flare on the recognition
    for side_, sx in (("l", -1), ("r", 1)):
        P.fins[side_].rotation_euler = (math.radians(8 * math.sin(t * 9 + sx) + pitch * 0.6 - flare), 0, 0)
    # the eye
    talk = 0.0
    mo = E.mouth.get("patch", {})
    f = int(round(t * FPS))
    if mo.get(f):
        talk = mo[f].get("m_o", 0.0)
    per = 2.8
    ph = (t + 0.9) % per
    blink = math.exp(-((ph - 0.06) / 0.04) ** 2)
    step = (int(t * 2.5) * 7919) % 5                               # the look shifts in small steps, like a reader
    vals = {"open": max(0.05, 1 - blink) * (1 + 0.12 * talk), "look_x": 0.06 * (step - 2), "look_y": 0.0,
            "squint": 0.0, "wide": 0.12 * talk, "glitch": 0.0, "scan": 0.0, "smile": 0.0, "sad": 0.0}
    if t < t_in + 0.5:                                             # just arrived: blinks on, a glance round
        vals["open"] = ss(t_in, t_in + 0.2, t)
        vals["look_x"] = 0.3 * math.sin((t - t_in) * 6)
    if b("patch_stop") <= t < b("patch_stop", 1) + 0.2:           # annoyed
        vals["squint"] = 0.6
    if b("scan") + 0.6 <= t < b("scan") + 0.95:
        vals["squint"] = 0.35                                     # focusing
    if b("scan") + 0.95 <= t < b("scan") + 1.75:                  # the beam only once parked and aimed
        vals["scan"] = 1.0
    if b("patch_feed") - 0.1 <= t < b("patch_grows", 1) + 0.3:     # explaining: the eye pulses with the words, squints on
        vals["wide"] = 0.1 + 0.2 * talk + 0.05 * math.sin(t * 7)  # the stressed ones, the look stepping like a read-out
        vals["squint"] = 0.35 * max(0.0, talk - 0.45) / 0.55
    if T0 <= t < rec:                                             # turning to him: a plain eye, looking
        vals["look_x"] = 0.0
    if rec <= t:                                                  # recognition: the eye dilates, flickers, holds
        u = ss(rec, rec + 0.2, t)
        vals["wide"] = 0.6 * u + 0.15 * talk
        vals["look_x"], vals["look_y"] = 0.0, 0.0
        vals["open"] = max(0.05, 1 - blink) if t > b("patch_know_b", 1) + 0.3 else 1.0 + 0.1 * talk
        flick = (rec + 0.05 <= t < rec + 0.2) or (b("patch_know_b") - 0.02 <= t < b("patch_know_b") + 0.08)
        vals["glitch"] = (0.55 if f % 2 else 0.15) if flick else 0.0
    if b("drift") <= t:                                           # dim and soft, pulsing slowly as it says it
        vals["wide"] = 0.3 + 0.08 * math.sin(t * 3.0)
        vals["sad"] = 0.35
        vals["open"] = max(0.05, 0.85 - blink) * (1 + 0.08 * talk)
    set_patch(P, vals)
    if vals["scan"] > 0.5:                                        # the beam ends in the cube (not through it)
        dist = (cube_centre(E, t) - p).length
        P.beam.scale = (1.0, dist / (3.0 * 0.42 * 3), 1.0)
    dim = (0.45 + 0.1 * math.sin(t * 3.0)) if b("drift") <= t else 1.0
    P.glow.data.energy = 8.0 * dim * pop


def warp(E, t):
    """v3: the blue pixel-warp in open air over the gap: pixels rush in to a point, a flash of a disc of light (always
    facing the camera), Patch resolves out of it; the pixels burst away and fade."""
    t0 = b("patch_in") + 0.1
    u = (t - t0) / 0.6                                             # 0..1: the rush in; the flash at 1 (patch_in + 0.7)
    cam = Vector(E.cam_loc_now)
    if not 0 <= u < 1.6:
        E.warp.location = (0, 0, -300)
        for p, _ in E.pix:
            p.location = (0, 0, -300)
        return
    E.warp.location = P_FLASH
    E.warp.rotation_euler = (cam - P_FLASH).to_track_quat("Z", "Y").to_euler()
    flash = math.exp(-((u - 1.0) / 0.12) ** 2)
    s = 0.15 + 0.35 * min(1.0, u) + 0.6 * flash
    E.warp.scale = (s, s, s)
    E.warp_mix.inputs[0].default_value = min(1.0, 0.25 + 0.75 * flash) * (0.7 if int(t * FPS) % 2 else 1.0) * (1 - ss(1.2, 1.6, u))
    for p, d in E.pix:
        dd = Vector((d.x, d.z * 0.6, d.z))
        if u < 1.0:
            p.location = P_FLASH + dd * (1 - u) ** 1.5 * 1.2
            p.hide_render = False
        else:
            p.location = P_FLASH + dd * 1.6 * (u - 1.0)
            p.hide_render = u > 1.0 + 0.35 * (abs(d.x) + 0.5)


# ------------------------------------------------------------------ the cast: shared helpers
HC = 1.0                                  # the Noob's body centre above his feet (m): he turns about it bouncing up
SLIDE_D = Vector((-0.738, -0.674, 0.0))   # off the neck's west side, toward the terrace (across the neck's line)


def _blend(a, c, k):
    out = {}
    for key in set(a) | set(c):
        va, vc = a.get(key), c.get(key)
        if isinstance(va, dict) or isinstance(vc, dict):
            out[key] = _blend(va or {}, vc or {}, k)
        else:
            out[key] = lerp(va or 0.0, vc or 0.0, k)
    return out


def _stride(pz, t, t0, t1, a, c, amp=24.0, stride=0.5, steve=False):
    """Walk from a to c, eased in and out. The legs swing with the speed (still at the start and the end, never
    held apart); the Noob Roblox style (stiff legs, the arms swinging against them), Steve his own cycle."""
    x = _clamp((t - t0) / max(1e-3, t1 - t0), 0.0, 1.0)
    u = x * x * (3 - 2 * x)
    p = a.lerp(c, u)
    dist = (c - a).length
    k = min(1.0, 6 * x * (1 - x) / 1.5) * min(1.0, dist / 0.6)
    ph = math.pi * dist * u / stride
    if steve:
        pz.update(M.run_cycle(ph, 0.4 * k, True))
        return p
    sw = math.sin(ph)
    pz["leg_sl"] = {"fwd": amp * k * sw}
    pz["leg_sr"] = {"fwd": -amp * k * sw}
    pz["arm_sl"] = {"fwd": -0.9 * amp * k * sw, "out": 8}
    pz["arm_sr"] = {"fwd": 0.9 * amp * k * sw, "out": 8}
    pz["chest_lean"] = pz.get("chest_lean", 0) + 5 * k
    return p + Vector((0, 0, 0.04 * k * abs(sw)))


def _look_mix(yaw, p, a, c, k, h=1.6, lim=70.0):
    t1, n1 = _look(yaw, p, a, h=h, lim=lim)
    t2, n2 = _look(yaw, p, c, h=h, lim=lim)
    return lerp(t1, t2, k), lerp(n1, n2, k)


def _turn_to(y0, y1, k):
    return y0 + _wrap(y1 - y0) * k


def _set_noob(E, loc, yaw, pz, face, t):
    """M.set_noob, keeping a happy face happy while he talks (the voice opens the mouth; the smile stays)."""
    from noob import pose_noob
    from faceplate import set_face, MOUTH_DEFAULTS, NOOB_EYES, NOOB_EYE_DEFAULTS, NOOB_MOUTH
    from ep09_new import talk
    face = dict(face)
    joy = face.pop("_joy", 0)
    N = E.N
    pz = dict(pz)
    pz["root_yaw"] = yaw
    pose_noob(N, pz)
    N.root.location = loc
    fn = {f"{e}_{k}": v for e in NOOB_EYES for k, v in NOOB_EYE_DEFAULTS.items()}
    fn.update(MOUTH_DEFAULTS)
    fn.update(NOOB_MOUTH)
    fn.update(M._face(NOOB_EYES, NOOB_EYE_DEFAULTS, face))
    talk(fn, E.mouth.get("noob", {}).get(int(round(t * FPS))))
    if joy:
        fn["m_arch"] = min(fn["m_arch"], -0.85)
        fn["m_vee"] = 0.0
    set_face(N.face, fn)


def _up(theta, yaw):
    """The body's long axis for a root turned (theta about x, then yaw): pitch 90 lies him face down, head forward."""
    th, y = math.radians(theta), math.radians(yaw)
    v = Vector((0, -math.sin(th), math.cos(th)))
    return Vector((v.x * math.cos(y) - v.y * math.sin(y), v.x * math.sin(y) + v.y * math.cos(y), v.z))


# ------------------------------------------------------------------ the Noob
def _fall_times():
    t_slide = b("tearoff") + 0.25
    land = b("fall") + 0.85
    return t_slide, land


def _land_yaw():
    return _yaw(SLIDE_D)                                          # head first, the way he was flung


def _slide_end(E):
    return E.n0 + SLIDE_D * 0.55 + Vector((0, 0, -0.35))


def _fall_split(E):
    """When the slide ends and the drop starts: the drop is a plain fall (no throw upward), timed to land on the beat."""
    t_slide, land = _fall_times()
    p1 = _slide_end(E)
    vd = 1.2
    dz = p1.z - 0.22
    T = (-vd + math.sqrt(vd * vd + 2 * 9.81 * dz)) / 9.81
    return max(t_slide + 0.25, land - T), vd


def _feet_land():
    y = _land_yaw()
    return RING - Vector((math.sin(math.radians(y)), -math.cos(math.radians(y)), 0)) * HC


def _noob_fall(E, t):
    """Off the neck: he slides down its side clawing at it, slips off and drops (arms windmilling, legs kicking),
    turning only as far as a belly-flop needs; head first, the way he was flung."""
    from mathutils import Euler
    N = E.N
    t_slide, land = _fall_times()
    t_drop, vd = _fall_split(E)
    q0 = Euler(E.n0_rot, "XYZ").to_quaternion()
    q1 = Euler((math.radians(90), 0, math.radians(_land_yaw())), "XYZ").to_quaternion()
    flail = {"arm_sl": {"fwd": 150 + 35 * math.sin(t * 13), "out": 45}, "arm_sr": {"fwd": 130 + 35 * math.sin(t * 13 + 2.2), "out": 55},
             "leg_sl": {"fwd": 25 * math.sin(t * 11)}, "leg_sr": {"fwd": -25 * math.sin(t * 11)}, "head_nod": -15}
    if t < t_drop:                                                 # the slide down the neck's side
        x = (t - t_slide) / (t_drop - t_slide)
        e = x * x
        p = E.n0 + SLIDE_D * 0.55 * e + Vector((0, 0, -0.35 * e))
        pz = _blend(E.e3_pz, flail, ss(0.0, 0.6, x))
        q = q0.slerp(q1, 0.2 * e)
    else:                                                          # the drop
        tau = t - t_drop
        T = land - t_drop
        p1 = _slide_end(E)
        L = _feet_land() + Vector((0, 0, 0.22))
        v1 = SLIDE_D * (2 * 0.55 / (t_drop - t_slide))
        acc = 2 * (Vector((L.x - p1.x, L.y - p1.y, 0)) - v1 * T) / (T * T)
        p = p1 + v1 * tau + acc * (0.5 * tau * tau)
        p.z = p1.z - vd * tau - 4.905 * tau * tau
        pz = flail
        u = tau / T
        q = q0.slerp(q1, 0.2 + 0.8 * (u * u * (3 - 2 * u)))
        if u > 0.75:                                               # bracing for the flop: arms forward
            pz = _blend(flail, {"arm_sl": {"fwd": 170, "out": 30}, "arm_sr": {"fwd": 170, "out": 30}}, ss(0.75, 1.0, u))
    M.set_noob(E, p, 0.0, pz, dict(_nf("shock")), t)
    N.root.rotation_mode = "QUATERNION"
    N.root.rotation_quaternion = q
    if t > land - 0.3:                                             # coming down onto the pad: never into it
        _seat(E, FLOOR_PAD, exact=False)


def _nf(name):
    from ep09_new import NF
    return NF[name]


def _min_z(E):
    bpy.context.view_layer.update()
    return min((ob.matrix_world @ Vector(c)).z for ob in E.n_meshes if not ob.hide_render for c in ob.bound_box)


def _seat(E, floor, exact=True):
    """Puts his lowest point on the floor (exact), or only lifts him out of it (exact=False): never inside the pad."""
    mz = _min_z(E)
    if exact or mz < floor:
        E.N.root.location.z += floor - mz


def _pelvis_at(E, P, th, y):
    """Places the root so that his pelvis is at P, the body pitched th degrees forward (90: face down) at yaw y."""
    from mathutils import Euler
    N = E.N
    N.root.rotation_mode = "XYZ"
    N.root.rotation_euler = (math.radians(th), 0, math.radians(y))
    R = Euler(N.root.rotation_euler, "XYZ").to_matrix()
    N.root.location = P - R @ Vector((0, 0, 2.0 * N.root.scale[2]))


def _get_up(E, t):
    """v3 (the creator: no sinking into the pad, no one-frame stand-up): he lands flat ON the spawn pad (his lowest
    point on its top), a squash and a small bounce, a dazed beat lifting his head; then he pushes himself up over 11
    frames: the hands plant under his shoulders and the chest comes up about his hips (legs flat), then the legs swing
    under him and he rises onto his feet. Returns True while it is running."""
    N = E.N
    _, land = _fall_times()
    dt = t - land
    y = _land_yaw()
    F = _feet_land()
    s0 = E.noob_scale0
    fwd = Vector((math.sin(math.radians(y)), -math.cos(math.radians(y)), 0))
    P0 = F + fwd * (2.0 * s0)                                      # the pelvis, lying
    if dt >= GETUP_END:
        return False
    if dt < 0.55:                                                  # the landing, the bounce, the dazed beat
        lift = 0.1 * math.sin(math.pi * _clamp((dt - 0.03) / 0.24, 0.0, 1.0))
        raise_ = ss(0.3, 0.5, dt)
        pz = {"arm_sl": {"fwd": 165, "out": 28}, "arm_sr": {"fwd": 165, "out": 32},
              "leg_sl": {"fwd": 8 * math.exp(-dt * 10)}, "leg_sr": {"fwd": -6 * math.exp(-dt * 10)},
              "head_nod": -18 - 14 * raise_, "head_turn": 9 * math.sin(dt * 14) * raise_}
        M.set_noob(E, Vector(), y, pz, dict(_nf("shock") if dt < 0.3 else _nf("confused")), t)
        sq = 1 - 0.14 * math.exp(-dt * 12)
        N.root.scale = (s0 / sq ** 0.5, s0 / sq ** 0.5, s0 * sq)
        _pelvis_at(E, P0 + Vector((0, 0, 0.3)), 90.0, y)
        _seat(E, FLOOR_PAD)
        N.root.location.z += lift
        return True
    N.root.scale = (s0, s0, s0)
    if dt < 0.8:                                                   # the push: hands under the shoulders, chest up
        u = ss(0.55, 0.8, dt)
        th = 90 - 55 * u
        arm = lerp(165, th + 5, ss(0.55, 0.63, dt))
        pz = {"arm_sl": {"fwd": arm, "out": 14}, "arm_sr": {"fwd": arm, "out": 14},
              "leg_sl": {"fwd": -(90 - th)}, "leg_sr": {"fwd": -(90 - th)}, "head_nod": -26 + 10 * u}
        M.set_noob(E, Vector(), y, pz, dict(_nf("confused")), t)
        _pelvis_at(E, P0 + Vector((0, 0, 0.3)), th, y)
        _seat(E, FLOOR_PAD)
        return True
    u = ss(0.8, GETUP_END, dt)                                     # the legs swing under him; up onto his feet
    th = 35 * (1 - u)
    P = P0.lerp(RING, u) + Vector((0, 0, 0.3 + 0.5 * u))
    pz = {"arm_sl": {"fwd": lerp(40, 8, u), "out": 14 + 30 * math.sin(math.pi * u)},
          "arm_sr": {"fwd": lerp(40, 8, u), "out": 14 + 30 * math.sin(math.pi * u)},
          "leg_sl": {"fwd": -55 * (1 - u)}, "leg_sr": {"fwd": -55 * (1 - u) + 12 * math.sin(math.pi * u)},
          "head_nod": -16 * (1 - u), "chest_lean": 6 * math.sin(math.pi * u)}
    M.set_noob(E, Vector(), y, pz, dict(_nf("confused")), t)
    _pelvis_at(E, P, th, y)
    _seat(E, lerp(FLOOR_PAD, PAD_TOP, u))
    return True


GETUP_END = 1.02                                                   # seconds after the landing: on his feet
PAD_TOP = 0.06                                                     # the spawn pad's top (where he stands on it)


def _on_pad(p):
    """Standing on the spawn pad: on its top, not 6 cm inside it."""
    if (Vector((p.x - RING.x, p.y - RING.y, 0))).length < 0.95 and p.z < PAD_TOP:
        p = p.copy()
        p.z = PAD_TOP
    return p


def _noob_on_neck(E, t):
    """v3: Episode 3's pose on the neck, alive (breathing, looking round, re-gripping), clinging through the shudder
    and jolted with the dragon, then shaken loose."""
    N = E.N
    _use(E, 3)
    E3.noob(E, E.T3)
    _use(E, 4)
    base = Vector(N.root.location)
    pz = {k: (dict(v) if isinstance(v, dict) else v) for k, v in E.e3_pz.items()}
    k0 = b("tearoff") + 0.05 - SHUDDER / FPS
    sh = ss(k0 - 0.04, k0 + 0.08, t)
    pz["head_turn"] = pz.get("head_turn", 0) + (1 - sh) * 16 * math.sin(t * 1.6 - 0.4) + sh * 6 * math.sin(t * 31)
    pz["head_nod"] = pz.get("head_nod", 0) + (1 - sh) * 5 * math.sin(t * 2.1) - 10 * sh
    pz["chest_lean"] = pz.get("chest_lean", 0) + 1.5 * math.sin(t * 2 * math.pi * 0.3)
    for arm, ph in (("arm_sl", 0.0), ("arm_sr", 1.9)):
        a_ = dict(pz.get(arm, {}))
        a_["fwd"] = a_.get("fwd", 0) + 7 * math.sin(t * 2.4 + ph) * (1 - sh) + 6 * sh
        a_["out"] = a_.get("out", 0) - 8 * sh
        pz[arm] = a_
    face = dict(E.e3_face) if t < k0 - 0.05 else dict(_nf("shock"))
    M.set_noob(E, base, 0.0, pz, face, t)
    off, rot, on = dragon_shake(t)
    N.root.location = base + off * 0.8
    N.root.rotation_mode = "XYZ"
    N.root.rotation_euler = E.n0_rot
    if t > b("tearoff"):
        N.root.location = Vector(N.root.location) + Vector((0, 0, 0.12 * math.sin((t - b("tearoff")) * 40)))


def _burst4(E, dt, span, seed):
    """He comes apart Roblox style: head, torso, both arms, both legs, each flung on its own (in world space, so no
    part drags another), tumbling, shrinking away to nothing exactly as he respawns (`span` after the death)."""
    if dt < 0:
        return
    bpy.context.view_layer.update()
    order = ["torso", "neck", "arm_sl", "arm_sr", "leg_sl", "leg_sr"]
    home = {k: E.burst_parts[k].matrix_world.copy() for k in order}
    rnd = random.Random(seed)
    away = Vector((E.N.root.location.x - CUBE.x, E.N.root.location.y - CUBE.y, 0)).normalized()
    a0 = math.atan2(away.y, away.x)
    s = 1.0 - ss(span - 0.28, span, dt)
    mid = Vector(E.N.root.location) + Vector((0, 0, 1.0))
    drag = 3.5                                                     # a pop: fast out of his middle, then slowing
    reach = (1 - math.exp(-drag * dt)) / drag
    for i, k in enumerate(order):
        loc, rot, sc = home[k].decompose()
        out = loc - mid
        out.z = 0
        out = out.normalized() if out.length > 1e-3 else away
        a = math.atan2(out.y, out.x) * 0.6 + a0 * 0.4 + math.radians(rnd.uniform(-35, 35))
        dev = _wrap(math.degrees(a - a0))                         # never back over the cube
        if abs(dev) > 75:
            a = a0 + math.radians(75 if dev > 0 else -75)
        sp = rnd.uniform(3.0, 4.2)
        v = Vector((math.cos(a) * sp, math.sin(a) * sp, rnd.uniform(2.4, 3.4) + (1.2 if k == "neck" else 0.0)))
        if k.startswith("leg"):
            v.z *= 0.6
        ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        w = rnd.uniform(7.0, 12.0) * (1 if rnd.random() < 0.5 else -1)
        pos = loc + v * reach + Vector((0, 0, -3.5 * dt * dt))
        pos.z = max(pos.z, 0.05)                                   # they hit the floor, they do not sink
        q = Quaternion(ax, w * dt) @ rot
        E.burst_parts[k].matrix_world = Matrix.LocRotScale(pos, q, sc * max(0.001, s))
        if i == 0:
            bpy.context.view_layer.update()
    for ob in E.N.root.children_recursive:
        ob.hide_render = s < 0.02
    _dark_cube(E, dt, Vector(E.N.root.location))


def _burst_reset4(E):
    E3._burst_reset(E)
    for k, o in E.burst_parts.items():
        o.scale = E.burst_scale[k]


def noob(E, t):
    N = E.N
    _burst_reset4(E)
    E.N.root.rotation_mode = "XYZ"
    face = dict(_nf("happy"))
    pz = {"arm_sl": {"out": 8, "fwd": 4}, "arm_sr": {"out": 8, "fwd": 4}}
    t_slide, land = _fall_times()
    cube_c = cube_centre(E, t) or CUBE
    if t < t_slide:                                               # on the neck, alive, then jolted by the shudder
        _noob_on_neck(E, t)
        return
    if t < land:
        _noob_fall(E, t)
        return
    if _get_up(E, t):
        return
    up_t = land + GETUP_END                                       # on his feet
    _squash(E, t - up_t, grow=False)
    p, yaw = RING.copy(), _land_yaw()
    HANG = {"fwd": 3, "out": 5}
    pz = {"arm_sl": dict(HANG), "arm_sr": dict(HANG)}
    blinks = []                                                   # 3-frame blinks just before his head turns
    P_ = Vector(E.PA.root.location)
    if t < b("noob_secret"):                                      # on his feet: a shake of the head, he spots the cube
        t0 = up_t + 0.12                                          # and scampers over
        shake = math.sin((t - up_t) * 24) * math.exp(-(t - up_t) * 5)
        pz["head_turn"] = 16 * shake
        yaw = _turn_to(_land_yaw(), _face_to(RING, N_LOOK), ss(t0 - 0.05, t0 + 0.15, t))
        blinks.append(t0 - 0.06)
        p = _stride(pz, t, t0, b("noob_secret") - 0.02, RING, N_LOOK, amp=24, stride=0.5)
        face = dict(_nf("confused")) if t < t0 else dict(GRIN)
    elif t < b("poke1"):                                          # "A secret block!": bent to it, hands clasped, bouncing
        p = N_LOOK.copy()
        yaw = _face_to(p, cube_c)
        cr = ss(b("noob_secret"), b("noob_secret") + 0.3, t)
        tl, nd = _look(yaw, p, cube_c, h=1.4)
        excited = 1 - ss(b("noob_secret", 1), b("noob_secret", 1) + 0.6, t)
        bounce = abs(math.sin((t - b("noob_secret")) * 7.0)) * (0.35 + 0.65 * excited)
        p = p + Vector((0, 0, 0.035 * bounce))
        pz.update({"chest_lean": 9 * cr + 3 * bounce, "head_nod": nd * 0.5 * cr + 3 * bounce,
                   "head_turn": tl + 5 * math.sin(t * 2.3), "head_tilt": 7 * math.sin(t * 1.7),
                   "arm_sl": {"fwd": 60 * cr + 4 * bounce, "out": 5 - 35 * cr}, "arm_sr": {"fwd": 60 * cr + 4 * bounce, "out": 5 - 35 * cr},
                   "leg_sl": {"out": 3}, "leg_sr": {"out": 3}})
        face = dict(JOY)
        if t >= b("lean"):                                        # one hand drifts out toward it
            r = ss(b("lean"), b("lean") + 0.45, t)
            pz["arm_sr"] = _blend(pz["arm_sr"], {"fwd": 62 + 4 * math.sin(t * 3), "out": 2}, r)
            pz["arm_sl"] = _blend(pz["arm_sl"], {"fwd": 22, "out": 4}, r)
            face = dict(GRIN)
        if b("steve_touch") <= t:                                 # a glance back at Steve, the hand still hovering
            g = ss(b("steve_touch") + 0.4, b("steve_touch") + 0.8, t) * (1 - ss(b("steve_touch", 1) - 0.2, b("poke1"), t))
            tl2, nd2 = _look(yaw, p, gp(E, STEVE_EDGE) + Vector((0, 0, 1.6)), h=1.2)
            pz["head_turn"] = lerp(pz["head_turn"], tl2, g)
            pz["head_nod"] = lerp(pz["head_nod"], nd2, g)
            blinks += [b("steve_touch") + 0.33, b("steve_touch", 1) - 0.27]
            face = dict(GRIN)
    elif t < b("die1"):                                           # a step in and a poke with one finger; zapped
        p = _stride(pz, t, b("poke1"), b("poke1") + 0.22, N_LOOK, POKE_N, amp=14, stride=0.35)
        yaw = _face_to(p, cube_c)
        st = ss(b("poke1") + 0.12, b("poke1") + 0.26, t)          # the step: front leg forward, hips down a little
        pz["leg_sr"] = {"fwd": 22 * st}
        pz["leg_sl"] = {"fwd": -12 * st}
        pz["hips_drop"] = 0.1 * st
        poke = ss(b("poke1") + 0.18, b("poke1") + 0.3, t)
        pz["chest_lean"] = 5 + 5 * poke                           # a modest lean: the arm does the reaching
        pz["arm_sr"] = {"fwd": 62 + 26 * poke, "out": 2}
        pz["arm_sl"] = {"fwd": 22 - 40 * st, "out": 8}            # the other arm back for balance
        tl, nd = _look(yaw, p, cube_c, h=1.4)
        pz["head_turn"], pz["head_nod"] = tl, nd * 0.6
        face = dict(GRIN)
        if t >= b("poke1") + 0.32:                                # zapped: a jolt through him
            z = math.sin(t * 90)
            pz["chest_lean"] = 8 + 4 * z
            pz["arm_sl"] = {"fwd": 20 + 15 * z, "out": 40 + 10 * z}
            pz["arm_sr"] = {"fwd": 86 + 6 * z, "out": 2}
            face = dict(_nf("shock"))
    elif t < b("respawn1") - 0.06:                                # bursts (the parts last up to the respawn's flash)
        p = POKE_N.copy()
        yaw = _face_to(p, cube_c)
        M.set_noob(E, p, yaw, {"arm_sr": {"fwd": 86}, "arm_sl": {"fwd": 20, "out": 45}, "chest_lean": 8, "hips_drop": 0.1,
                               "leg_sr": {"fwd": 22}, "leg_sl": {"fwd": -12}}, dict(_nf("shock")), t)
        _burst4(E, t - b("die1"), b("respawn1") - b("die1"), 11)
        return
    elif t < b("chop") + 0.7:
        r1 = b("respawn1") - 0.06
        p = RING.copy()
        yaw = _face_to(RING, cube_c)
        face = dict(GRIN)
        _squash(E, t - r1)
        if t < b("noob_again"):
            if t < b("noob_touched2", 1) + 0.3:                   # "I touched it!": a fist pump, bouncing
                k = ss(r1 + 0.35, r1 + 0.55, t) * (1 - ss(b("noob_touched2", 1), b("noob_touched2", 1) + 0.3, t))
                pump = math.sin((t - r1) * 14)
                pz["arm_sr"] = {"fwd": 10, "out": 5 + (130 + 15 * pump) * k}
                pz["arm_sl"] = {"fwd": 8 + 10 * k, "out": 6}
                pz["chest_lean"] = -4 * k
                p = p + Vector((0, 0, 0.05 * k * abs(pump)))
                face = dict(JOY)
            else:                                                 # pleased with himself, rocking, looking at it
                tl, nd = _look(yaw, p, cube_c, h=1.4)
                k = ss(b("noob_touched2", 1) + 0.2, b("stare"), t)
                pz["head_turn"], pz["head_nod"] = tl * k, nd * k
                rock = math.sin((t - b("noob_touched2", 1)) * 3.2)
                pz["chest_side"] = 3 * rock
                pz["arm_sl"] = {"fwd": 4 - 6 * rock, "out": 6}
                pz["arm_sr"] = {"fwd": 4 + 6 * rock, "out": 6}
                pz["head_tilt"] = 8 * math.sin(t * 1.3)
                blinks.append(b("noob_touched2", 1) + 0.12)
        else:                                                     # "Again!": a hop, feet together; quick steps; the chop
            r0 = b("noob_again") + 0.5
            face = dict(JOY)
            if t < r0:
                h = math.sin(math.pi * ss(b("noob_again") + 0.05, b("noob_again") + 0.4, t))
                k = ss(b("noob_again"), b("noob_again") + 0.15, t) * (1 - ss(r0 - 0.15, r0, t))
                pz["arm_sl"] = {"fwd": 20, "out": 5 + 120 * k}
                pz["arm_sr"] = {"fwd": 20, "out": 5 + 120 * k}
                pz["leg_sl"] = {"fwd": 6 * h}                     # legs together, knees-up feel
                pz["leg_sr"] = {"fwd": 6 * h}
                p = p + Vector((0, 0, 0.13 * h))
            else:
                p = _stride(pz, t, r0, b("chop") + 0.05, RING, CHOP_N, amp=16, stride=0.32)
                yaw = _face_to(RING, CHOP_N) if t < b("chop") - 0.05 else _turn_to(_face_to(RING, CHOP_N), _face_to(p, cube_c), ss(b("chop") - 0.05, b("chop") + 0.1, t))
                if t >= b("chop") + 0.05:                          # the chop: a lunge, the front leg out, hips down
                    lu = ss(b("chop") + 0.05, b("chop") + 0.25, t)
                    up_ = ss(b("chop") + 0.08, b("chop") + 0.26, t)
                    dn = ss(b("chop") + 0.28, b("chop") + 0.36, t)
                    pz["leg_sr"] = {"fwd": 26 * lu}
                    pz["leg_sl"] = {"fwd": -16 * lu}
                    pz["hips_drop"] = 0.16 * lu
                    pz["arm_sr"] = {"fwd": 40 + 120 * up_ - 90 * dn, "out": 4}
                    pz["arm_sl"] = {"fwd": 10 - 30 * lu, "out": 10}
                    pz["chest_lean"] = 3 + 9 * dn
                if t >= b("chop") + 0.4:
                    z = math.sin(t * 90)
                    pz["chest_lean"] = 12 + 4 * z
                    pz["arm_sl"] = {"fwd": 20 + 15 * z, "out": 40 + 10 * z}
                    face = dict(_nf("shock"))
    elif t < b("respawn2") - 0.06:                                # bursts again
        p = CHOP_N.copy()
        yaw = _face_to(p, cube_c)
        M.set_noob(E, p, yaw, {"arm_sr": {"fwd": 70}, "arm_sl": {"fwd": 20, "out": 45}, "chest_lean": 12, "hips_drop": 0.16,
                               "leg_sr": {"fwd": 26}, "leg_sl": {"fwd": -16}}, dict(_nf("shock")), t)
        _burst4(E, t - b("die2"), b("respawn2") - b("die2"), 12)
        return
    elif t < b("react"):                                          # back; looks up at the huge cube; winds up again
        r2 = b("respawn2") - 0.06
        _squash(E, t - r2)
        p = _stride(pz, t, r2 + 0.75, r2 + 1.4, RING, WIND_N, amp=20, stride=0.45)
        yaw = _face_to(RING, cube_c) if t < r2 + 0.75 else _face_to(p, cube_c)
        face = dict(_nf("awe")) if t < r2 + 0.75 else dict(GRIN)
        if t < r2 + 0.75:
            tl, nd = _look(yaw, p, cube_c + Vector((0, 0, 0.5)), h=1.4)
            pz["head_turn"], pz["head_nod"] = tl, nd
            pz["chest_lean"] = -5
        wind = ss(r2 + 1.4, r2 + 1.7, t)                           # a backswing: the arm back, the chest turned away
        arm = {"fwd": 5 - 55 * wind, "out": 6 + 22 * wind}
        pz["chest_twist"] = -18 * wind
        pz["arm_sl"] = {"fwd": 5 + 30 * wind, "out": 8}
        lean = 4 * wind
        fl_t = b("patch_in") + 0.7                                # the flash over the gap
        if t >= fl_t - 0.1:                                       # the arm drops, startled; he looks at the flash
            k = ss(fl_t - 0.1, fl_t + 0.15, t)
            tgt = P_ if P_.z > -100 else P_FLASH
            tl, nd = _look(yaw, p, tgt, h=1.4, lim=80)
            pz["head_turn"], pz["head_nod"] = tl * k, nd * k
            arm = _blend(arm, {"fwd": 8, "out": 8}, ss(fl_t, fl_t + 0.3, t))
            pz["arm_sl"] = _blend(pz["arm_sl"], {"fwd": 8, "out": 8}, k)
            pz["chest_twist"] = pz.get("chest_twist", 0) * (1 - k)
            lean = lean * (1 - k) - 4 * k
            face = dict(_nf("shock")) if t < fl_t + 0.5 else dict(_nf("confused"))
            blinks.append(fl_t - 0.12)
        fl = ss(b("patch_in") + 1.95, b("patch_in") + 2.1, t) * (1 - ss(b("patch_stop") + 0.4, b("patch_stop") + 0.9, t))
        if fl > 0:                                                # it stops in his face: a flinch, forearms up a moment
            arm = _blend(arm, {"fwd": 125, "out": -28}, fl)           # one forearm up over his face, the other hand back
            pz["arm_sl"] = _blend(pz.get("arm_sl", {}), {"fwd": -15, "out": 14}, fl)
            lean = lean - 10 * fl
            pz["head_turn"] = pz.get("head_turn", 0) * (1 - 0.5 * fl)
            face = dict(_nf("shock"))
        if t >= b("patch_stop") + 0.4:                            # "Please stop doing that.": hands down; he leans in
            k = ss(b("patch_stop") + 0.6, b("patch_stop") + 1.2, t)   # with a tilt, one hand scratching his head
            sc = ss(b("patch_stop") + 1.0, b("patch_stop") + 1.4, t) * (1 - ss(b("react") - 0.6, b("react") - 0.2, t))
            arm = _blend(arm, {"fwd": 150 - 4 * math.sin(t * 14), "out": -20}, sc)
            lean = lerp(lean, 5, k)
            pz["head_tilt"] = 12 * k
            face = dict(_nf("confused"))
        pz["arm_sr"] = arm
        pz["chest_lean"] = pz.get("chest_lean", 0) + lean
    else:                                                         # the hop back; then with Patch
        hop = ss(b("react"), b("react") + 0.3, t)
        p = WIND_N.lerp(REACT_N, hop) + Vector((0, 0, 0.2 * math.sin(math.pi * hop)))
        yaw = _face_to(p, P_)
        tl, nd = _look(yaw, p, P_, h=1.4)
        pz["head_turn"], pz["head_nod"] = tl, nd
        sh = math.sin(math.pi * hop)
        pz["arm_sl"] = {"fwd": 5 + 25 * sh, "out": 5 + 14 * sh}   # the hands come up in the hop, then hang
        pz["arm_sr"] = {"fwd": 5 + 25 * sh, "out": 5 + 14 * sh}
        pz["leg_sl"] = {"fwd": 10 * sh}
        pz["leg_sr"] = {"fwd": 10 * sh}
        face = dict(_nf("shock")) if t < b("noob_cube") - 0.1 else dict(GRIN)
        if b("noob_cube") - 0.15 <= t < b("patch_name"):          # "A talking cube!": one hand pointing at it, the other
            k = ss(b("noob_cube") - 0.15, b("noob_cube") + 0.1, t) * (1 - ss(b("noob_cube", 1), b("patch_name"), t))
            d = P_ - (p + Vector((0, 0, 1.45)))                   # up waving, bouncing on his toes
            elev = math.degrees(math.atan2(d.z, Vector((d.x, d.y, 0)).length))
            pz["arm_sr"] = _blend(pz["arm_sr"], {"fwd": 90 + elev, "out": 4}, k)
            pz["arm_sl"] = _blend(pz["arm_sl"], {"fwd": 15, "out": 130 + 18 * math.sin(t * 11)}, k)
            p = p + Vector((0, 0, 0.05 * k * abs(math.sin(t * 8))))
            face = dict(JOY)
        if b("patch_name") <= t < b("scan") + 0.3:                # listening, delighted: hands behind his back, rocking
            face = dict(GRIN)
            k = ss(b("patch_name"), b("patch_name") + 0.4, t)
            pz["head_tilt"] = 10 * k + 3 * math.sin(t * 1.4)
            rock = math.sin((t - b("patch_name")) * 2.6)
            pz["arm_sl"] = _blend(pz["arm_sl"], {"fwd": -18, "out": -6}, k)
            pz["arm_sr"] = _blend(pz["arm_sr"], {"fwd": -18, "out": -6}, k)
            p = p + Vector((0, 0, 0.02 * k * max(0.0, rock)))
            pz["chest_lean"] = 2 * k * rock
        if b("scan") + 0.3 <= t < b("patch_feed"):                # watching the scan: up on his toes, hands to his chest
            tl2, nd2 = _look(yaw, p, cube_centre(E, t), h=1.4)
            k = ss(b("scan") + 0.3, b("scan") + 0.6, t) * (1 - ss(b("patch_feed") - 0.3, b("patch_feed"), t))
            pz["head_turn"], pz["head_nod"] = lerp(tl, tl2, k), lerp(nd, nd2, k)
            pz["arm_sl"] = _blend({"fwd": -18, "out": -6}, {"fwd": 48, "out": -14}, k)
            pz["arm_sr"] = _blend({"fwd": -18, "out": -6}, {"fwd": 48, "out": -14}, k)
            p = p + Vector((0, 0, 0.03 * k))
            face = dict(_nf("awe"))
            blinks.append(b("scan") + 0.25)
        if b("patch_feed") <= t < b("noob_helping") - 0.1:        # listening: it is his doing; a grin grows; a hand on his
            face = dict(_nf("awe")) if t < b("patch_grows") + 0.6 else dict(GRIN)   # chin, then a slow nod
            k = ss(b("patch_feed"), b("patch_feed") + 0.5, t)
            pz["head_tilt"] = 6 * math.sin(t * 0.8)
            pz["arm_sl"] = _blend({"fwd": 48, "out": -14}, {"fwd": 4, "out": 6}, k)
            pz["arm_sr"] = _blend({"fwd": 48, "out": -14}, {"fwd": 118, "out": -22}, k)
            pz["head_nod"] = pz["head_nod"] + 4 * k * math.sin((t - b("patch_feed")) * 4.0)
            blinks.append(b("patch_feed") - 0.1)
        if b("noob_helping") - 0.1 <= t < b("turn"):              # "So I'm helping!": chest out, a fist up, a hop
            k = ss(b("noob_helping") - 0.1, b("noob_helping") + 0.12, t)
            pz["arm_sr"] = {"fwd": 10 + 100 * k, "out": 8}
            pz["arm_sl"] = {"fwd": 4, "out": 6}
            pz["chest_lean"] = -8 * k
            p = p + Vector((0, 0, 0.14 * math.sin(math.pi * ss(b("noob_helping") - 0.1, b("noob_helping") + 0.25, t))))
            face = dict(JOY)
            if t >= b("sigh"):                                    # Steve: "No." He looks at him, the grin fading a little
                k2 = ss(b("sigh") + 0.05, b("sigh") + 0.45, t)
                pz["arm_sr"] = _blend(pz["arm_sr"], {"fwd": 6, "out": 6}, k2)
                pz["chest_lean"] = lerp(pz["chest_lean"], 0, k2)
                tl2, nd2 = _look(yaw, p, gp(E, STEVE_BACK) + Vector((0, 0, 1.6)), h=1.4, lim=75)
                pz["head_turn"], pz["head_nod"] = lerp(tl, tl2, k2), lerp(nd, nd2, k2)
                face = dict(GRIN)
                blinks.append(b("sigh") - 0.02)
        if t >= b("turn"):                                        # back to Patch as it turns to him; the smile goes
            blinks.append(b("turn") + 0.18)
            face = dict(_nf("confused")) if t < b("noob_doyou") else dict(_nf("worried"))
            k = ss(b("turn") + 0.85, b("turn") + 1.1, t)          # it dilates at him: he leans back a touch
            pz["chest_lean"] = 3 - 5 * k * (1 - ss(b("patch_know_b", 1), b("noob_doyou"), t))
            pz["arm_sl"] = {"fwd": 10 * k, "out": 6}
            pz["arm_sr"] = {"fwd": 10 * k, "out": 6}
            if t >= b("noob_doyou") - 0.2:                        # "Do you know me?": a half step in, hands open
                d = ss(b("noob_doyou") - 0.2, b("noob_doyou") + 0.3, t)
                p = p + Vector((P_.x - p.x, P_.y - p.y, 0)).normalized() * 0.12 * d
                op = d * (1 - 0.6 * ss(b("noob_doyou", 1), b("patch_deleted"), t))
                pz["arm_sl"] = _blend(pz["arm_sl"], {"fwd": 28, "out": 8, "twist": 20}, op)
                pz["arm_sr"] = _blend(pz["arm_sr"], {"fwd": 28, "out": 8, "twist": 20}, op)
                pz["chest_lean"] = 4 * d
                pz["head_tilt"] = 6 * d
            if t >= b("patch_deleted"):                           # the words land: the arms fall, the head drops a touch
                face = {"both_h": 1.9, "both_w": 1.05, "m_arch": 0.15, "both_ps": 0.8}
                k3 = ss(b("patch_deleted") + 0.3, b("patch_deleted") + 1.2, t)
                pz["arm_sl"] = _blend(pz["arm_sl"], {"fwd": 3, "out": 4}, k3)
                pz["arm_sr"] = _blend(pz["arm_sr"], {"fwd": 3, "out": 4}, k3)
                pz["head_nod"] = pz["head_nod"] + 5 * k3
                pz["chest_lean"] = lerp(pz["chest_lean"], 4, k3)
            if t >= b("hold"):                                    # stunned: blinks, a breath, a swallow
                blinks += [b("hold") + 0.7, b("hold") + 2.5]
                pz["chest_lean"] = pz["chest_lean"] + 1.5 * math.sin((t - b("hold")) * 2.2)
                pz["head_nod"] = pz["head_nod"] + 2.5 * math.exp(-((t - b("hold") - 1.6) / 0.15) ** 2)
    p = _on_pad(p)
    # alive: breathing, the hands never quite still
    br = math.sin(2 * math.pi * 0.3 * t)
    pz["chest_lean"] = pz.get("chest_lean", 0) + 1.0 * br
    for arm, ph in (("arm_sl", 0.0), ("arm_sr", 1.7)):
        a_ = dict(pz.get(arm, {}))
        a_["fwd"] = a_.get("fwd", 0) + 2.0 * math.sin(t * 1.3 + ph)
        a_["out"] = a_.get("out", 0) + 1.2 * br
        pz[arm] = a_
    for at in blinks:
        bl = math.exp(-((t - at) / 0.04) ** 2)
        if bl > 0.05:
            face = dict(face)
            face["both_h"] = lerp(face.get("both_h", 1.6), 0.15, bl)
    pz = life(E, "noob", pz, face, t, 1.6)
    if face.get("_joy"):
        _set_noob(E, p, yaw, pz, face, t)
    else:
        M.set_noob(E, p, yaw, pz, face, t)


def _squash(E, dt, grow=True):
    """Popping back onto the ring: grown out of the ring's flash in 3 frames, a stretch, a squash, settled."""
    N = E.N
    s0 = E.noob_scale0
    if dt < 0:
        return
    keys = [(0.0, 1.15), (0.12, 0.9), (0.33, 1.0)]
    z = 1.0
    for (a, za), (c, zc) in zip(keys, keys[1:]):
        if a <= dt < c:
            z = lerp(za, zc, ss(a, c, dt))
    g = (0.3 + 0.7 * ss(0.0, 0.12, dt)) if grow else 1.0
    N.root.scale = (g * s0 / z ** 0.5, g * s0 / z ** 0.5, g * s0 * z)


def _dark_cube(E, dt, p):
    """The planted clue: one small dark cube drifts away from where he died, slowly, up and to the side."""
    if dt < 0.05 or dt > 1.6:
        return
    c = p + Vector((0, 0, 1.1)) + Vector((-0.35, 0.55, 0.45)) * (dt - 0.05)
    E.dark_cube.location = c
    E.dark_cube.rotation_euler = (dt * 1.2, dt * 2.0, dt * 0.8)
    s = min(1.0, (dt - 0.05) / 0.1) * (1 - ss(1.2, 1.6, dt))
    E.dark_cube.scale = (s, s, s)


# ------------------------------------------------------------------ Steve
RELAX_R = {"fwd": 4, "out": 10, "elbow": 8}                        # v3: the pickaxe hanging at his side, well clear
RELAX_L = {"fwd": 4, "out": 7, "elbow": 10}                         # of his chin and chest
TIRED = {"both_to": -0.1, "both_ti": 0.1, "bb_tilt": -0.45, "bb_raise": 0.1, "m_arch": 0.12}   # not slits


def _blink(face, t, at, steve=True):
    bl = math.exp(-((t - at) / 0.05) ** 2)
    if bl > 0.05:
        for k in ("both_to", "both_tm", "both_ti"):
            face[k] = lerp(face.get(k, 0.0), -1.0, bl)


def steve(E, t):
    from ep09_new import SF
    S = E.S
    if t < b("tearoff"):
        _use(E, 3)
        E3.steve(E, E.T3)
        _use(E, 4)
        return
    face = dict(SF["flat"])
    pz = {"arm_sr": dict(RELAX_R), "arm_sl": dict(RELAX_L)}
    p0 = gp(E, E3.STEVE_PLAN)
    clear = gp(E, STEVE_CLEAR)
    p, yaw = p0.copy(), 35.0
    up = Vector(E.D.root.location) + Vector((0, 0, 1))
    N_ = Vector(E.N.root.location) + Vector((0, 0, 1.5))           # his head, more or less
    if N_.z < -100 or N_.z > 4.0:
        N_ = RING + Vector((0, 0, 1.5))
    cube_c = cube_centre(E, t) or CUBE
    w0, w1 = b("crystal") + 1.0, b("crystal") + 2.6
    breath = math.sin(2 * math.pi * 0.27 * t)
    if t < w0:                                                    # backs out from under the shuddering dragon,
        p = _stride(pz, t, b("tearoff") + 0.03, b("fall") + 0.15, p0, clear, steve=True)   # watching the Noob fall
        duck = ss(b("tearoff"), b("tearoff") + 0.15, t) * (1 - ss(b("tearoff") + 0.55, b("fall") + 0.05, t))
        pz["hips_drop"] = pz.get("hips_drop", 0) + 0.22 * duck  # v3: he ducks out from under the wing, clear of the stones
        pz["chest_lean"] = pz.get("chest_lean", 0) + 16 * duck
        yaw = _turn_to(35.0, _face_to(clear, RING), ss(b("tearoff") + 0.1, b("fall") + 0.6, t))
        tgt_k = ss(b("crystal") - 0.1, b("crystal") + 0.4, t)
        tl, nd = _look_mix(yaw, p, N_, up, tgt_k)
        pz["head_turn"], pz["head_nod"] = tl, nd
        flinch = math.exp(-((t - (b("fall") + 0.85)) / 0.12) ** 2)
        pz["chest_lean"] = pz.get("chest_lean", 0) - 10 * flinch
        face = dict(SF["stunned"]) if t < b("crystal") + 0.4 else dict(SF["worried"])
    elif t < w1:                                                  # to the pad's west edge
        yaw = _turn_to(_face_to(clear, RING), _face_to(clear, STEVE_EDGE), ss(w0, w0 + 0.25, t))
        p = _stride(pz, t, w0 + 0.1, w1, clear, STEVE_EDGE, steve=True)
        tl, nd = _look(yaw, p, N_)
        pz["head_turn"], pz["head_nod"] = tl * 0.6, nd * 0.4
        face = dict(SF["worried"])
    else:
        p = STEVE_EDGE.copy()
        yaw = _turn_to(_face_to(clear, STEVE_EDGE), _face_to(p, N_), ss(w1, w1 + 0.3, t))
        tl, nd = _look(yaw, p, N_)
        pz["head_turn"], pz["head_nod"] = tl, nd
        if t < b("poke1"):                                        # "It fell off the dragon. Don't touch it."
            k = ss(b("steve_touch"), b("steve_touch") + 0.3, t) * (1 - ss(b("steve_touch", 1), b("poke1"), t))
            pz["chest_lean"] = 10 * ss(b("lean"), b("lean") + 0.4, t)
            # v3: a real gesture, not a paddle: he points at the cube ("It fell off the dragon."), then the open
            # palm comes up toward the Noob ("Don't touch it."), with small beats on the stressed words
            mid = b("steve_touch") + 0.55 * (b("steve_touch", 1) - b("steve_touch"))
            pt = ss(b("steve_touch"), b("steve_touch") + 0.3, t) * (1 - ss(mid - 0.1, mid + 0.15, t))
            pa = ss(mid - 0.05, mid + 0.25, t) * (1 - ss(b("steve_touch", 1), b("poke1"), t))
            beat = 4 * math.sin(math.pi * ((t - mid) * 3.0 % 1.0)) * pa
            pz["arm_sl"] = _blend(_blend(RELAX_L, {"fwd": 62, "out": 16, "elbow": 12}, pt),
                                  {"fwd": 52 + beat, "out": 8, "elbow": 62}, pa)
            pz["head_nod"] = pz["head_nod"] + 3 * pa
            face = dict(SF["worried"])
        elif t < b("stare"):                                      # the poke: a reach, too late; the flinch
            k = ss(b("poke1"), b("poke1") + 0.25, t)
            pz["arm_sl"] = {"fwd": 75 * k + 6, "out": 10, "elbow": 14}
            fl = math.exp(-((t - b("die1") - 0.05) / 0.1) ** 2)
            pz["chest_lean"] = 10 * k - 12 * fl
            face = dict(SF["scared"]) if t < b("respawn1") + 0.5 else dict(SF["stunned"])
            if t >= b("respawn1") + 0.3:
                tl2, nd2 = _look(yaw, p, cube_c)
                k2 = ss(b("respawn1") + 0.3, b("respawn1") + 0.6, t)
                pz["head_turn"], pz["head_nod"] = lerp(tl, tl2, k2), lerp(nd, nd2, k2)
        elif t < b("noob_again"):                                 # he stares at the bigger cube: "...It grew."
            tl, nd = _look(yaw, p, cube_c)
            pz["head_turn"], pz["head_nod"] = tl, nd
            face = dict(SF["stunned"]) if t < b("steve_grew") else dict(TIRED)
            if b("stare") <= t < b("steve_grew"):                   # the beat before it: a slow blink, a breath in
                _blink(face, t, b("stare") + 0.45)
                pz["chest_lean"] = pz.get("chest_lean", 0) - 2 * math.sin(math.pi * ss(b("stare"), b("steve_grew"), t))
        elif t < b("respawn2") + 0.4:                             # the lunge: a step, an arm out, too late
            lu = ss(b("chop") - 0.1, b("chop") + 0.25, t) * (1 - ss(b("die2") + 0.2, b("respawn2") + 0.4, t))
            p = STEVE_EDGE + Vector((-0.35, -0.05, 0)) * lu
            pz["arm_sl"] = {"fwd": 85 * lu + 6, "out": 10, "elbow": 14}
            pz["chest_lean"] = 18 * lu
            face = dict(SF["scared"])
        elif t < b("react"):                                      # the portal flickers: he looks; then Patch
            P_ = Vector(E.PA.root.location)
            tgt = Vector((-1.6, 4.4, 3.3)) if P_.z < -100 else P_
            k = ss(b("patch_in") - 0.05, b("patch_in") + 0.3, t)
            tl, nd = _look_mix(yaw, p, cube_c, tgt, k, lim=80)
            pz["head_turn"], pz["head_nod"] = tl, nd
            face = dict(SF["stunned"]) if t >= b("patch_in") + 0.4 else dict(SF["worried"])
        else:                                                     # the jump back into a guard; wary, then listening
            P_ = Vector(E.PA.root.location)
            jb = ss(b("react"), b("react") + 0.25, t)
            p = STEVE_EDGE.lerp(STEVE_BACK, jb) + Vector((0, 0, 0.12 * math.sin(math.pi * jb)))
            y_p = _face_to(p, P_)
            low = ss(b("patch_name") + 0.3, b("patch_name") + 1.3, t)
            gu = ss(b("react") - 0.05, b("react") + 0.18, t)          # he flinches back, the pickaxe up to his side
            guard_r = {"fwd": 58, "out": 42, "elbow": 48}             # (out to the side, well clear of his face)
            pz["arm_sr"] = _blend(RELAX_R, _blend(guard_r, RELAX_R, low), gu)
            pz["arm_sl"] = _blend(RELAX_L, _blend({"fwd": 42, "out": 24, "elbow": 45}, RELAX_L, low), gu)
            pz["hips_drop"] = 0.15 * gu * (1 - low)
            pz["chest_lean"] = -10 * gu * (1 - low) + 4 * math.exp(-((t - b("react") - 0.1) / 0.08) ** 2)
            # where he looks (eased, never snapped): Patch; the cube while it is scanned; the Noob on "No."
            k_cube = ss(b("scan") + 0.3, b("scan") + 0.6, t) * (1 - ss(b("patch_feed") - 0.3, b("patch_feed"), t))
            k_noob = ss(b("sigh"), b("sigh") + 0.45, t) * (1 - ss(b("turn") + 0.1, b("turn") + 0.5, t))
            yaw = _turn_to(y_p, _face_to(p, N_), 0.5 * k_noob)      # the torso turns with the look
            tl, nd = _look(yaw, p, P_, lim=70)
            tl2, nd2 = _look(yaw, p, cube_c, lim=70)
            tl3, nd3 = _look(yaw, p, N_, lim=70)
            tl, nd = lerp(tl, tl2, k_cube), lerp(nd, nd2, k_cube)
            tl, nd = lerp(tl, tl3, k_noob), lerp(nd, nd3, k_noob)
            pz["head_turn"], pz["head_nod"] = tl, nd
            face = dict(SF["scared"]) if t < b("noob_cube") else dict(SF["worried"])
            if b("patch_name") + 0.5 <= t < b("sigh"):
                face = dict(TIRED) if t < b("scan") else dict(SF["worried"])
            if b("sigh") <= t < b("turn"):                        # the pickaxe sinks, a breath out: "No."
                d = ss(b("sigh"), b("sigh") + 0.4, t)
                pz["arm_sr"] = _blend(RELAX_R, {"fwd": 3, "out": 7, "elbow": 6}, d)
                drop = ss(b("sigh") + 0.3, b("sigh") + 0.6, t)          # v3: the 0.6 s pause: a blink, the shoulders
                pz["chest_lean"] = 2 * d + 4 * drop                     # drop, then "No."
                pz["head_nod"] = pz["head_nod"] + 4 * drop
                for arm in ("arm_sl", "arm_sr"):
                    pz[arm] = dict(pz[arm])
                    pz[arm]["out"] = pz[arm].get("out", 8) - 4 * drop
                face = dict(TIRED)
                _blink(face, t, b("sigh") + 0.3)
            if t >= b("turn"):                                    # tense, the pickaxe low at his side, watching it;
                face = dict(SF["worried"])                        # the weight shifting, the grip working
                pz["arm_sr"] = {"fwd": 6 + 3 * math.sin(t * 1.9), "out": 11, "elbow": 12 + 6 * math.sin(t * 1.1)}
                pz["chest_lean"] = 2
                pz["chest_side"] = 2.5 * math.sin(t * 0.9)
                pz["chest_twist"] = 3 * math.sin(t * 0.7 + 1)
                _blink(face, t, b("turn") + 0.1)
            if t >= b("patch_deleted"):
                face = dict(SF["stunned"])
                _blink(face, t, b("patch_deleted") + 1.4)
                k_w = ss(b("patch_deleted") + 0.2, b("patch_deleted") + 0.9, t)   # the words land: a small step back
                p = p + Vector((0.12, -0.05, 0)) * k_w
                pz["chest_lean"] = pz["chest_lean"] - 3 * k_w
            if t >= b("hold") + 1.9:                              # the glance: alarmed, a look to the Noob, a blink
                g = ss(b("hold") + 1.9, b("hold") + 2.2, t)
                tl3, nd3 = _look(yaw, p, N_, lim=70)
                pz["head_turn"] = lerp(pz["head_turn"], tl3, g)
                pz["head_nod"] = lerp(pz["head_nod"], nd3, g)
                pz["chest_lean"] = 2 - 4 * g
                face = dict(SF["scared"])
                _blink(face, t, b("hold") + 1.84)                 # (a 3-frame blink just before the head turns)
                _blink(face, t, b("hold") + 2.9)
    pz["chest_lean"] = pz.get("chest_lean", 0) + 1.6 * breath     # breathing
    pz["arm_sr"] = dict(pz.get("arm_sr", {}))
    pz["arm_sr"]["fwd"] = pz["arm_sr"].get("fwd", 0) + 2.0 * math.sin(t * 1.2)   # the pickaxe sways a little
    for arm in ("arm_sl", "arm_sr"):
        a_ = dict(pz.get(arm, {}))
        a_["out"] = a_.get("out", 8) + 1.2 * breath
        pz[arm] = a_
    pz = life(E, "steve", pz, face, t, 2.7)
    M.set_steve(E, p, yaw, pz, face, t)


# ------------------------------------------------------------------ one frame
def apply(E, t):
    prepare(E)
    E._t_now = t
    name, t0, t1 = which(t)
    E.cam_loc_now = _cam(E, t, name, t0, t1)[0]
    ep3_world(E, t)
    dragon(E, t)
    cube(E, t)
    tether(E, t)
    shockwave(E, t)
    sparks(E, t)
    ring(E, t)
    warp(E, t)
    patch(E, t)
    steve(E, t)
    noob(E, t)
    bpy.context.view_layer.update()
    camera(E, t, name, t0, t1)
    bars(E, t)
    E2.set_wash(E, 0.0)


# ------------------------------------------------------------------ the camera
def camera(E, t, shot, t0, t1):
    from ep10_p2_omg import handheld
    loc, look, lens, fstop, focus, shake = _cam(E, t, shot, t0, t1)
    hit = 0.0
    for rb in ("respawn1", "respawn2"):
        g = b(rb) + 0.6
        hit += 1.2 * math.exp(-max(0.0, t - g) * 6) * (t >= g)
    shake += hit + 0.8 * math.exp(-max(0.0, t - b("fall") - 0.35) * 6) * (t >= b("fall") + 0.35) * (t < b("crystal"))
    if t < b("tearoff"):
        shake = 0.0                                               # still Episode 3's frozen camera
    y1, p1, r1 = handheld(t, shake)
    E.cam.location = loc
    E.cam.rotation_mode = "QUATERNION"
    E.cam.rotation_quaternion = M.P6.look_quat(look - loc) @ Quaternion((0, 1, 0), math.radians(y1)) \
        @ Quaternion((1, 0, 0), math.radians(p1)) @ Quaternion((0, 0, 1), math.radians(r1))
    E.cam.data.lens = lens
    E.cam.data.dof.use_dof = fstop < 30
    E.cam.data.dof.focus_distance = (look - loc).length if focus is None else focus
    E.cam.data.dof.aperture_fstop = fstop
    S_ = Vector(E.S.holder.location)
    N_ = Vector(E.N.root.location)
    near = [v for v in (S_, N_) if v.z > -100 and (v - loc).length < 25]
    tgt = (sum(near, Vector()) / len(near) + Vector((0, 0, 1.3))) if near else look
    E.key.location = loc + (tgt - loc) * 0.3 + Vector((0.5, 0, 1.4))
    E.key.rotation_euler = (tgt - E.key.location).to_track_quat("-Z", "Y").to_euler()
    E.key.data.energy = 260.0


def _c(x, y, z):
    return Vector((x, y, z))


def _cam(E, t, shot, t0, t1):
    """(location, look-at, lens mm, f-stop, focus or None, handheld)"""
    u = ss(t0, t1, t) if t1 < 1e8 else ss(t0, t0 + 3, t)
    N_ = Vector(E.N.root.location)
    S_ = Vector(E.S.holder.location)
    if shot == "open":                                            # Episode 3's last camera, unchanged
        loc, look, lens, f, fo, sh = E.cam_open
        return loc, look, lens, 30, None, 0.0
    if shot == "drop":                                            # wide and low from the south-west: the cube and the Noob fall
        return _c(-10.5, -10.5, 1.6), _c(-3.6, 0.4, 2.6), 20, 30, None, 0.4
    if shot == "getup":                                           # side on to his run, low: he drops onto the pad, bounces,
        loc = _c(-9.7, -5.1, 1.45) + _c(0.3, 0.15, 0) * u         # pushes up, shakes his head and scampers off to the cube
        lk = RING + _c(0.1, -0.1, 0.55 + 0.4 * ss(b("fall") + 1.3, b("fall") + 1.9, t))
        if N_.z > -100 and t > b("fall") + 1.9:
            lk = lk.lerp(Vector((N_.x, N_.y, 0.95)), 0.7 * ss(b("fall") + 1.9, t1, t))
        return loc, lk, 35, 4.0, None, 0.25
    if shot == "secret":                                          # close: the Noob bent to the little cube
        return _c(-3.0, -4.9, 1.05), N_LOOK + _c(0.2, -0.2, 0.85), 30, 3.2, None, 0.25
    if shot == "warn":                                            # Steve at the pad's edge, the portal behind him
        return STEVE_EDGE + _c(-2.7, -1.3, 1.45), STEVE_EDGE + _c(0, 0, 1.45), 36, 2.8, None, 0.3
    if shot in ("master", "master2"):                             # locked: the ring, the cube, the Noob (a fixed ruler)
        return _c(-5.1, -8.6, 1.5), _c(-5.5, -0.4, 0.95), 30, 30, None, 0.15
    if shot == "grew":                                            # Steve stares at it: a held beat, then "...It grew."
        a = STEVE_EDGE + _c(-2.5, -1.6, 1.45)
        return a.lerp(STEVE_EDGE + _c(0, 0, 1.45), 0.06 * u), STEVE_EDGE + _c(0, 0, 1.5), 40, 2.8, None, 0.2
    if shot == "arrive":                                          # wide: the flash over the gap, Patch banks in
        lk = _c(-4.3, 0.3, 2.4).lerp(_c(-5.2, -0.6, 1.8), ss(b("patch_in") + 1.0, b("patch_in") + 2.0, t))
        return _c(-8.0, -7.0, 1.9), lk, 24, 30, None, 0.25
    if shot == "stop":                                            # Patch between the fist and the cube
        return _c(-6.0, -4.9, 1.5), _c(-6.1, -1.2, 1.4), 30, 3.2, None, 0.2
    if shot == "react":                                           # Steve flinches back, the pickaxe up (cube out of shot)
        a = STEVE_BACK + _c(-1.7, -4.7, 1.6)
        return a + _c(-0.15, 0.1, 0) * u, STEVE_BACK + _c(0.05, 0, 1.15), 30, 3.2, None, 0.35
    if shot == "cube":                                            # the Noob, pointing at it: "A talking cube!"
        return REACT_N + _c(2.3, -2.7, 1.45), REACT_N + _c(0.35, -0.2, 1.45), 32, 2.8, None, 0.25
    if shot == "name":                                            # Patch, three-quarter: "I'm Patch."
        return _c(-6.9, -3.2, 1.5), P_STOP + _c(0, 0, 0.05), 42, 2.8, None, 0.2
    if shot == "scan":                                            # the triangle, from the south and a little high: the
        a = _c(-4.6, -7.4, 2.3)                                   # Noob left, the cube in the middle, Patch right over
        return a + _c(0.3, 0.2, -0.1) * u, _c(-4.8, -0.9, 1.25), 26, 30, None, 0.2   # the gap, the beam across the air
    if shot == "feed":                                            # Patch three-quarter, the cube beside it: a slow arc
        a = _c(-3.75, -3.75, 1.3).lerp(_c(-4.15, -3.6, 1.4), u)   # low, south of the gap: Patch up right, the cube's face
        c = cube_centre(E, t) or CUBE                             # beside it on the left
        return a, P_SCAN.lerp(c, 0.25) + _c(0, 0, 0.2), 42, 3.2, (P_SCAN - a).length, 0.3
    if shot == "helping":                                         # the Noob, proud
        return REACT_N + _c(1.6, -2.5, 1.45), REACT_N + _c(0, 0, 1.4), 34, 2.8, None, 0.2   # three-quarter front
    if shot == "no":                                              # Steve: the pause, then "No."
        return _c(-4.0, -0.45, 1.5), STEVE_BACK + _c(0, 0, 1.45), 34, 2.8, None, 0.15
    if shot == "turn":                                            # back and to the left of the Noob: his head soft in the
        n = REACT_N + _c(0, 0, 1.77)                              # lower right, Patch sharp as it glides in over the top
        d = P_TURN - n                                            # and stops (a steady frame: it comes to its mark)
        d.z = 0
        d.normalize()
        left = Vector((-d.y, d.x, 0))
        loc = n - d * 3.5 + left * 2.2 + _c(0, 0, 1.2)            # (measured on his real head, 1.77 m up: about a fifth of
        P_ = Vector(E.PA.root.location) if E.PA.root.location.z > -100 else P_TURN   # the frame, low right; Patch near centre)
        return loc + d * 0.15 * u, P_TURN - left * 0.15 + _c(0, 0, 0.15), 60, 2.0, (P_ - loc).length, 0.12
    if shot == "doyou":                                           # beside Patch (out of frame): the Noob's face owns it
        n = REACT_N + _c(0, 0, 1.45)
        d = n - P_TURN
        d.z = 0
        d.normalize()
        r = Vector((-d.y, d.x, 0))
        loc = P_TURN - r * 0.9 - d * 0.35 + _c(0, 0, -0.3)
        return loc + d * 0.1 * u, n + _c(0, 0, 0.05), 45, 2.6, None, 0.12
    if shot == "two":                                             # tight two-shot, side on: the Noob left third, Patch
        n = REACT_N + _c(0, 0, 1.5)                               # right third, turned to him
        a_ = P_TWIST - n
        a_.z = 0
        a_.normalize()
        c_dir = Vector((-a_.y, a_.x, 0))                          # the side that puts Patch on the right, swung 40 degrees
        c_dir = Matrix.Rotation(math.radians(55), 3, "Z") @ c_dir # to the Noob's front (and the cube out of frame right)
        m = (n + P_TWIST) / 2
        loc = m - c_dir * lerp(2.9, 2.7, u) + _c(0, 0, 0.1)
        return loc, m + _c(0, 0, 0.05), 40, 2.8, None, 0.12
    if shot == "stunned":                                         # the Noob's stunned face: a slow push in, drifting
        a, look = REACT_N + _c(-0.5, -3.1, 1.55), REACT_N + _c(0, 0, 1.6)   # (from the west: Patch out of shot)
        return a.lerp(look, 0.12 * ss(t0, t1, t)), look, 42, 2.6, None, 0.18
    if shot == "glance":                                          # Steve's alarmed glance: a slow push in, drifting
        a, look = STEVE_BACK + _c(-2.6, -1.8, 1.5), STEVE_BACK + _c(0, 0, 1.5)
        return a.lerp(look, 0.12 * ss(t0, t1 if t1 < 1e8 else t0 + 1.8, t)), look, 42, 2.8, None, 0.18
    return _c(-5, -12, 3), _c(-5, 0, 2), 24, 30, None, 0.3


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
    B.clear()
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
    E.cuts = sorted(t0 for _, t0 in shot_bounds())
    M._render(E, frames, out, apply, M.finish_forest)


if __name__ == "__main__":
    main()
