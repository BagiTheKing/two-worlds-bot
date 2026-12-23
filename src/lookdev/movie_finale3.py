"""The movie's FINALE 3/5 (16:9): parts 7-9 (what Null is made of, sorry, Null's end) re-staged on the creator's
13-shot blueprint of 2026-11-30, on the chapter sound (movie/finale3, tools/movie_finale3_join.py). Shot list:
story/movie/finale3_shots.md.

One scene: part 9's (part 7's island and Null, the soul under the world, the explosion's cubes), with
  - the three of them ON the bridge's wooden stub (2/5's ending, Steve upright after the seam): Steve left, the Noob
    crouched a metre to his left (screen right as they face Null), Patch forward of them over the edge, 3/4 to us;
    Null's swarm 12-15 m across the abyss in front of them;
  - a translucent wireframe scan (Patch's cone, then a thin sheet sweeping down over Null), the copies' faces glowing
    inside his swarm;
  - the eye dive straight from the Noob's pupil into the tunnel of cages, and back out;
  - every trapped head the same yellow Noob, in five rings from the centre (their own face objects), for the
    staggered :) -> :| -> :( cascade; magenta emissive cage edges; distant cages darker;
  - a water tear (refractive, no glow) sliding down his cheek to the jaw and off;
  - Null's meltdown (stepped glitch, the :( snap, magenta cracks, cubes ripping off in rings), the flash, the blast
    (two sizes of debris, a shockwave ring, nothing near the lens), his head falling into the chasm;
  - one continuous purple-indigo sky (the world shader's gradient, the void's floor plane gone) and a fog volume in
    the abyss; OIDN denoising (albedo + normal), light clamping, more samples on the tunnel frames.

    python src/lookdev/movie_finale3.py TIMELINE VOICE TEX ASSETS OUT [--shard k/n] [--res 1080] [--samples 32]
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
import prims                                                    # noqa: E402
from ep10_entrance import FPS, lerp, ss                          # noqa: E402

# the chapter's clock (the creator's blueprint); align() reads the timeline's beats
T = {"s1": 0.0, "patch_look": 0.25, "s2": 3.5, "s3": 5.0, "s4": 8.0, "steve_you": 8.15, "steve_you_end": 12.16,
     "s5": 10.5, "steve_left": 12.5, "dive": 13.5, "s6": 15.5, "back": 18.0, "s7": 20.0,
     "noob_never": 22.2, "noob_never_end": 24.14, "noob_sorry": 24.74, "noob_sorry_end": 25.38,
     "s8": 27.0, "s9": 30.5, "s10": 35.0, "s11": 36.5, "s12": 41.5, "s13": 44.0,
     "null_survive": 45.4, "null_survive_end": 48.3, "end": 52.0, "length": 52.4}

# where they stand (on the stub's planks, facing Null at -x)
# 2/5 v2 (2026-12-18) ends with them standing on the grass past the stub's fences (its `land_x/land_y`: the chasm's
# edge at the bridge is x 3.97, so x 4 + 3.6 / 4 + 4.6), the Noob on Steve's RIGHT (+y as they face Null at -x),
# Patch at Steve's left-front over the grass (its `_p6_patch` home): 3/5 opens there (the creator's notes on the 3/5
# preview: the old layout put the Noob through the stub's fence post)
POS = {"S": Vector((7.6, -26.95, 11.0)), "N": Vector((8.6, -24.5, 11.0)), "P": Vector((5.3, -28.75, 12.9))}
OLD_S = Vector((3.75, -26.7, 11.0))      # the v1-v4 Steve: the locked shots' cameras (3, 9) stay where they were
# the splintered edge (shot 12): both on the stub's planks (x 3-4, y -28..-25, its fence posts at y -28.1 / -24.9),
# a clean 0.3 m between them, the Noob on Steve's right
EDGE = {"S": Vector((3.55, -27.4, 11.0)), "N": Vector((3.55, -25.88, 11.0))}   # 0.3 m clear between them
S1_CAM = Vector((3.9, -26.6, 12.6))      # shot 1: out over the chasm in front of them (Null behind the lens)
PATCH_S1 = Vector((6.6, -27.9, 12.85))   # shot 1: at Steve's left, the frame's right third, clear of the Noob
NULL_ROOT = Vector((-14.0, -27.6, 5.0))
FLASH = 36.3                      # the white-violet flash's peak (dead silence 36.3-36.5 on the sound)
RINGS = (0, 5, 10, 16, 22)        # the cascade's frame offsets, centre ring outward


def lin(c):
    return (*(((v / 255 + 0.055) / 1.055) ** 2.4 for v in c), 1)


def hexc(h):
    h = h.lstrip("#")
    return lin(tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)))


# ------------------------------------------------------------------ shots
def shots():
    # each shot ends where its dissolve does (S5 ran on to dive+0.45 past its dissolve: the v3 stutter in the eye)
    return [("S1", T["s2"]), ("S2", T["s3"]), ("S3", T["s4"]), ("S4", T["s5"]), ("S5", T["dive"] + 0.22),
            ("S5T", T["s6"]), ("S6", T["back"] + 1.52), ("S7", T["s8"]), ("S8", T["s9"]), ("S9", T["s10"]),
            ("S10", T["s11"]), ("S11", T["s12"]), ("S12", T["s13"]), ("S13", 1e9)]


def which(t):
    t0 = -1.0
    for name, t1 in shots():
        if t < t1:
            return name, t0, t1
        t0 = t1
    return "S13", t0, 1e9


# the eye: in through the pupil (13.5 -> 14.0, a dark dissolve into the tunnel), and back out (19.55 -> 20.0)
DISSOLVES = [("S5", "S5T", lambda: (T["dive"] + 0.1, T["dive"] + 0.22)),
             ("S6", "S7", lambda: (T["back"] + 1.4, T["back"] + 1.52))]


def layers(t):
    for a, b, win in DISSOLVES:
        t0, t1 = win()
        if t0 <= t < t1:
            u = ss(t0, t1, t)
            return [(a, 1 - u), (b, u)]
    return [(which(t)[0], 1.0)]


INSIDE = ("S5T", "S6", "S8")


# ------------------------------------------------------------------ the build
def build(tl, tex_dir, assets, res, samples):
    import ep10_p9_death as P9
    import ep10_p7_reveal as P7
    from movie_finale2 import landscape, noob_skin
    E = P9.build({}, tex_dir, assets, res, samples)
    E.P7, E.P9 = P7, P9
    landscape(E.sc, res)
    noob_skin(E.N)
    E.base_samples = samples
    sc = E.sc
    # ---- render: denoise (albedo + normal, accurate prefilter), clamp the fireflies
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
        sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        sc.cycles.denoising_prefilter = "ACCURATE"
    except Exception as e:
        print("denoise settings:", e)
    sc.cycles.sample_clamp_direct = 10.0
    sc.cycles.sample_clamp_indirect = 3.0
    for pc in E.pieces + E.rainbow:                        # the fallen bridge's pieces (stray blocks over the void)
        pc.ob.hide_render = True
    for ob in bpy.data.objects:
        if ob.name.startswith(("rbx_bridge", "plank_")) and ob.type == "MESH":
            ob.hide_render = True
    _sky(E)
    _abyss_fog(E)
    _cells(E)
    _swarm_faces(E)
    _scan(E)
    _tear(E)
    _debris(E)
    _cracks(E)
    # the eye: a smooth oval rim on the macro (the plate subdivided)
    for ob in (E.N.face, E.N.head_mesh):
        if not any(m.type == "SUBSURF" for m in ob.modifiers):
            md = ob.modifiers.new("smooth_eye", "SUBSURF")
            md.levels, md.render_levels = 1, 2
            try:
                while ob.modifiers[0] != md:
                    bpy.ops.object.modifier_move_up({"object": ob}, modifier=md.name)
            except Exception:
                pass
    for ob in bpy.data.objects:                            # a light is never seen (an area light edge-on read as a pillar)
        if ob.type == "LIGHT":
            ob.visible_camera = False
    for ob in getattr(E, "soul_lights", ()):              # the tunnel's pale walls (v3): the glass mirrored these
        ob.visible_glossy = False                          # lamps at grazing angles; lit, not mirrored, they stay dark
    print("KEY", E.key.data.type, flush=True)
    # Null's head checker in object space (no pinched bullseye on top)
    _null_box_mapping(E)
    # the creator's global notes (2026-12-18), as 2/5 v2 applies them: Null's grey trail curves off, the Noob solid
    # matte Roblox plastic (no pixel checker on his head in the macro shots), Steve's face toward tan, a cooler key
    # the Noob's eyes: the mirror (a glossy BSDF mixed in at 0.7 over the eyes, faceplate.GLOSSY_EYES) only in the
    # eye dive and its way back out; elsewhere deep glossy black with an ~18% reflection coat (the creator)
    E.eye_gain = None
    for ms in E.N.face.material_slots:
        m_ = ms.material
        if not (m_ and m_.use_nodes):
            continue
        nt = m_.node_tree
        mxs = next((n for n in nt.nodes if n.type == "MIX_SHADER" and n.inputs[2].links
                    and n.inputs[2].links[0].from_node.type == "BSDF_GLOSSY"), None)
        if mxs is None or not mxs.inputs[0].links:
            continue
        src = mxs.inputs[0].links[0].from_socket
        g = nt.nodes.new("ShaderNodeMath")
        g.operation = "MULTIPLY"
        g.inputs[1].default_value = 1.0
        nt.links.new(src, g.inputs[0])
        nt.links.new(g.outputs[0], mxs.inputs[0])
        E.eye_gain = g
        E.eye_glossy = mxs.inputs[2].links[0].from_node
    print("EYE GAIN", E.eye_gain is not None, flush=True)
    from movie_finale2 import look_fixes, face_light
    look_fixes(E, island=False)
    face_light(E)
    sc.render.dither_intensity = 1.5
    E.mouth = {}
    return E


def _sky(E):
    """One continuous purple-indigo sky: the camera-seen gradient from the world's own direction (below the horizon
    too), the void's finite floor plane gone (it drew the hard horizon line)."""
    I = E.I
    I.void.hide_render = True
    w = I.world
    nt = w.node_tree
    ramp = I.W.sky_ramp
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.55            # the whole sphere, below the horizon included
    mr.inputs["From Max"].default_value = 0.85
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    cr = ramp.color_ramp
    while len(cr.elements) > 2:
        cr.elements.remove(cr.elements[-1])
    cr.elements[0].position, cr.elements[0].color = 0.0, hexc("#0B0418")
    cr.elements[1].position, cr.elements[1].color = 1.0, hexc("#1C1238")
    e = cr.elements.new(0.42)
    e.color = hexc("#3D1A66")
    e2 = cr.elements.new(0.5)                              # the horizon glows a little warmer (the twilight)
    e2.color = lin((120, 70, 150))
    E.sky_ramp = ramp
    # the sun's glow screened over it: softer
    pw = I.W.sky_pow
    pw.inputs[1].default_value = 9.0


def _abyss_fog(E):
    """A fog volume filling the abyss (under the islands' tops): the falling head dissolves into real depth."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -20, -110))
    v = bpy.context.active_object
    v.name = "abyss_fog"
    v.scale = (260, 260, 236)                               # z from -228 to +8
    m = bpy.data.materials.new("abyss_fog")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = hexc("#5C2E91")
    pv.inputs["Density"].default_value = 0.008
    pv.inputs["Anisotropy"].default_value = 0.3
    out = nt.nodes["Material Output"]
    nt.links.new(pv.outputs[0], out.inputs["Volume"])
    v.data.materials.append(m)
    v.visible_shadow = False
    v.hide_render = True
    E.fog = v
    E.fog_mat = pv


def _cells(E):
    """The prison: every head today's yellow Noob (the pale faded / Episode 0 ones out), in five rings from the
    centre of the view, each ring its own copy of the head (its own face object: its own expression), the cages'
    edges emissive magenta, the far cages darker."""
    P7 = E.P7
    src = E.styles[0]
    E.ring_cols, E.ring_faces = [], []
    for k in range(len(RINGS)):
        c = bpy.data.collections.new(f"cell_ring_{k}")
        bpy.data.collections["soul_src"].children.link(c)
        mp = {}
        for o in src.objects:
            o2 = o.copy()
            c.objects.link(o2)
            mp[o] = o2
        for o, o2 in mp.items():
            if o.parent in mp:
                o2.parent = mp[o.parent]
        c.instance_offset = src.instance_offset
        face = mp.get(E.style_faces[0])
        E.ring_cols.append(c)
        E.ring_faces.append(face)
    # the view's centre in the prison (where the creep stops and the cascade is seen from)
    look = P7.SOUL + E.dome_c
    E.ring_of = []
    for i, (em, p, ph, st) in enumerate(E.cells):
        d = (p - look)
        r = math.hypot(d.x, d.z) if abs(d.y) < 9 else 99
        # rings by distance from the dome's axis (the camera looks down +y at the dome's back wall)
        k = 0 if r < 1.6 else 1 if r < 3.2 else 2 if r < 5.0 else 3 if r < 7.0 else 4
        if i >= len(E.cells) - 0:
            pass
        em.instance_collection = E.ring_cols[k]
        s = E.style_scale[0]
        em.scale = (s, s, s)
        E.cells[i] = (em, p, ph, 0)
        E.ring_of.append(k)
    # cage edges: emission #FF33CC, 1.8
    m = bpy.data.materials.get("soul_cell")
    if m:
        for n in m.node_tree.nodes:
            if n.type == "EMISSION":
                n.inputs["Color"].default_value = hexc("#FF33CC")
                n.inputs["Strength"].default_value = 1.8
            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Roughness"].default_value = 0.26     # soft reflections: no single-pixel fireflies
                # the pale walls (v3) were the glass's grazing reflections of the lamps, white: tint them dark purple
                n.inputs["Specular Tint"].default_value = (0.42, 0.16, 0.55, 1)
                n.inputs["Specular IOR Level"].default_value = 0.45
                n.inputs["Base Color"].default_value = (0.03, 0.008, 0.05, 1)
            if n.type == "BSDF_TRANSPARENT":               # darker smoked glass: glossy dark-purple walls, not white
                n.inputs["Color"].default_value = (0.36, 0.24, 0.44, 1)
        # the far cages darker: camera depth into the emission
        nt = m.node_tree
        em_ = next(n for n in nt.nodes if n.type == "EMISSION")
        cd = nt.nodes.new("ShaderNodeCameraData")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 4.0
        mr.inputs["From Max"].default_value = 26.0
        mr.inputs["To Min"].default_value = 1.8
        mr.inputs["To Max"].default_value = 0.35
        nt.links.new(cd.outputs["View Z Depth"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], em_.inputs["Strength"])
    # the heads' skin: the chapter's matte yellow (noob_skin covers noob_* materials); the face emission lower
    for f in [E.style_faces[0]] + E.ring_faces:
        if f is None:
            continue
        fm = f.data.materials[0]
        b = fm.node_tree.nodes.get("Principled BSDF")
        if b:
            b.inputs["Emission Strength"].default_value = 0.9


def ring_face(E, k, amount, blink):
    """Ring k's faces: amount 0 = the frozen :) grin, 0.5 = :|, 1 = :( ; blink closes the eyes."""
    from faceplate import NOOB_EYES
    P7 = E.P7
    grin = dict(P7.CREEPY)
    flat_ = {"both_h": 1.5, "both_to": 0.2, "m_w": 2.0, "m_arch": 0.0, "m_o": 0.0}
    sad = {"both_h": 1.3, "both_to": 0.55, "both_tm": 0.25, "both_ti": -0.1, "m_w": 1.8, "m_arch": 0.6, "m_o": 0.08}
    vals = dict(grin)
    if amount <= 0.5:
        u = amount / 0.5
        for kk, v in flat_.items():
            vals[kk] = lerp(grin.get(kk, v), v, u)
    else:
        u = (amount - 0.5) / 0.5
        for kk in set(flat_) | set(sad):
            vals[kk] = lerp(flat_.get(kk, grin.get(kk, 0.0)), sad.get(kk, flat_.get(kk, 0.0)), u)
    vals["both_open"] = 1.0 - blink
    f = E.ring_faces[k]
    for kk, v in vals.items():
        if kk.startswith("both_"):
            for e in NOOB_EYES:
                f[f"{e}_{kk[5:]}"] = v
        else:
            f[kk] = v


def _swarm_faces(E):
    """The copies inside Null: small heads (today's Noob, the creepy grin) packed in his dark cubes, near the front
    of his torso; hidden until the scan sheet passes them, then glowing faintly."""
    X = E.X
    rng = random.Random(77)
    E.swarm = []
    for i in range(64):
        em = bpy.data.objects.new(f"swarm_face_{i}", None)
        em.instance_type = "COLLECTION"
        em.instance_collection = E.styles[0]
        E.sc.collection.objects.link(em)
        em.parent = X.root
        # the torso's own space (unscaled root): a slab in front of his chest, x across, z up
        lx = rng.uniform(-3.6, 3.6)
        lz = rng.uniform(1.0, 10.5)
        ly = rng.uniform(-2.6, -1.2)
        em.location = (lx, ly, lz)
        k = E.style_scale[0] * rng.uniform(0.42, 0.62) / 1.6
        em.scale = (k, k, k)
        em.rotation_euler = (math.radians(rng.uniform(-12, 12)), math.radians(rng.uniform(-14, 14)),
                             math.radians(rng.uniform(-20, 20)))
        em.hide_render = True
        E.swarm.append((em, lz))


def _scan(E):
    """Patch's scan, translucent: a cone from his eye to Null (transparent at its middle, its edges glowing cyan:
    layer weight facing), and a thin wireframe sheet (alpha ~0.15, a bright leading line) sweeping down over him."""
    def scan_mat(name, center=0.12, edge=0.65, grid=False):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            if n.type == "BSDF_PRINCIPLED":
                nt.nodes.remove(n)
        out = nt.nodes["Material Output"]
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = hexc("#33E6FF")
        em.inputs["Strength"].default_value = 4.0
        mx = nt.nodes.new("ShaderNodeMixShader")
        if grid:
            uv = nt.nodes.new("ShaderNodeTexCoord")
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(uv.outputs["UV"], sep.inputs[0])

            def lines(sock, n_):
                a = nt.nodes.new("ShaderNodeMath")
                a.operation = "MULTIPLY"
                a.inputs[1].default_value = n_
                nt.links.new(sock, a.inputs[0])
                fr = nt.nodes.new("ShaderNodeMath")
                fr.operation = "PINGPONG"
                fr.inputs[1].default_value = 0.5
                nt.links.new(a.outputs[0], fr.inputs[0])
                lt = nt.nodes.new("ShaderNodeMath")
                lt.operation = "LESS_THAN"
                lt.inputs[1].default_value = 0.04
                nt.links.new(fr.outputs[0], lt.inputs[0])
                return lt.outputs[0]
            gx, gy = lines(sep.outputs["X"], 28.0), lines(sep.outputs["Y"], 28.0)
            mxg = nt.nodes.new("ShaderNodeMath")
            mxg.operation = "MAXIMUM"
            nt.links.new(gx, mxg.inputs[0])
            nt.links.new(gy, mxg.inputs[1])
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["To Min"].default_value = center
            mr.inputs["To Max"].default_value = edge
            nt.links.new(mxg.outputs[0], mr.inputs["Value"])
            fac = mr.outputs["Result"]
        else:
            lw = nt.nodes.new("ShaderNodeLayerWeight")
            lw.inputs["Blend"].default_value = 0.35
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["To Min"].default_value = center
            mr.inputs["To Max"].default_value = edge
            nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
            fac = mr.outputs["Result"]
        gain = nt.nodes.new("ShaderNodeMath")
        gain.operation = "MULTIPLY"
        gain.inputs[1].default_value = 1.0
        nt.links.new(fac, gain.inputs[0])
        nt.links.new(gain.outputs[0], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
        m["gain"] = gain.name
        return m
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=1.0, radius2=0.0, depth=1.0, end_fill_type="NOTHING")
    c = bpy.context.active_object
    c.name = "scan_cone"
    for p in c.data.polygons:
        p.use_smooth = True
    c.data.transform(Matrix.Translation((0, 0, 0.5)))        # apex at z=1 -> flip: apex at the origin
    c.data.transform(Matrix.Rotation(math.pi, 4, "X"))
    c.data.transform(Matrix.Translation((0, 0, 1.0)))        # apex at 0, base at z=1
    E.cone_mat = scan_mat("scan_cone", 0.02, 0.32)            # a thin beam: near-clear core, glowing Fresnel edges
    E.cone_mat.node_tree.nodes["Emission"].inputs["Strength"].default_value = 3.0
    c.data.materials.append(E.cone_mat)
    c.visible_shadow = False
    c.hide_render = True
    E.cone = c
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    sh = bpy.context.active_object
    sh.name = "scan_sheet"
    # the sheet (the creator, 2026-12-18: no hard-edged wireframe grid, no white ring): a thin, softly glowing
    # translucent plane, faint in its middle, a soft glow toward its rim, fading out before its edge
    m = bpy.data.materials.new("scan_sheet_soft")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hexc("#5CEBFF")
    em.inputs["Strength"].default_value = 3.0
    uv = nt.nodes.new("ShaderNodeTexCoord")
    vm = nt.nodes.new("ShaderNodeVectorMath")
    vm.operation = "DISTANCE"
    vm.inputs[1].default_value = (0.5, 0.5, 0.0)
    nt.links.new(uv.outputs["UV"], vm.inputs[0])
    rim = nt.nodes.new("ShaderNodeMapRange")              # 0 in the middle -> a soft swell near r 0.38 -> 0 at 0.5
    rim.interpolation_type = "SMOOTHSTEP"
    rim.inputs["From Min"].default_value, rim.inputs["From Max"].default_value = 0.05, 0.4
    rim.inputs["To Min"].default_value, rim.inputs["To Max"].default_value = 0.14, 0.42   # (0.05-0.2: unseen)
    nt.links.new(vm.outputs["Value"], rim.inputs["Value"])
    out_fade = nt.nodes.new("ShaderNodeMapRange")
    out_fade.interpolation_type = "SMOOTHSTEP"
    out_fade.inputs["From Min"].default_value, out_fade.inputs["From Max"].default_value = 0.5, 0.4
    nt.links.new(vm.outputs["Value"], out_fade.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(rim.outputs["Result"], mul.inputs[0])
    nt.links.new(out_fade.outputs["Result"], mul.inputs[1])
    mx_ = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul.outputs[0], mx_.inputs[0])
    nt.links.new(tr.outputs[0], mx_.inputs[1])
    nt.links.new(em.outputs[0], mx_.inputs[2])
    nt.links.new(mx_.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    E.sheet_mat = m
    sh.data.materials.append(E.sheet_mat)
    sh.visible_shadow = False
    sh.hide_render = True
    E.sheet = sh
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.0, depth=1.0, end_fill_type="NOTHING")
    ln = bpy.context.active_object
    ln.name = "scan_line"
    m = bpy.data.materials.new("scan_line")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value = hexc("#9FF6FF")
    b.inputs["Emission Strength"].default_value = 14.0
    ln.data.materials.append(m)
    ln.visible_shadow = False
    ln.hide_render = True
    E.scan_line = ln
    L = bpy.data.lights.new("scan_light", "POINT")
    L.color = (0.3, 0.9, 1.0)
    L.shadow_soft_size = 4.0
    E.scan_light = bpy.data.objects.new("scan_light", L)
    E.sc.collection.objects.link(E.scan_light)
    L.energy = 0.0


def _tear(E):
    """A drop of water: elongated, refractive (transmission 1, IOR 1.333, roughness 0.03), no emission, no rim."""
    import bmesh
    me = bpy.data.meshes.new("tear")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0)
    for v in bm.verts:                                     # a teardrop: pointed at the top (-z is down the cheek)
        z = v.co.z
        k = 1.0 - 0.55 * max(0.0, z) ** 1.5
        v.co.x *= k
        v.co.y *= k * 0.55                                 # flat against the skin
        v.co.z *= 1.35 if z > 0 else 1.0
    bm.to_mesh(me)
    bm.free()
    tr = bpy.data.objects.new("tear_drop", me)
    E.sc.collection.objects.link(tr)
    for p in me.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new("tear_water")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Roughness"].default_value = 0.03
    b.inputs["Emission Strength"].default_value = 0.0
    me.materials.append(m)
    tr.hide_render = True
    E.tear2 = tr
    L = bpy.data.lights.new("tear_glint2", "POINT")
    L.energy = 0.0
    L.shadow_soft_size = 0.01
    gl = bpy.data.objects.new("tear_glint2", L)
    E.sc.collection.objects.link(gl)
    E.tear_glint2 = gl


def _debris(E):
    """The blast's debris in two sizes: ~60 dark voxel chunks (0.15-0.35 m) and ~120 small glowing embers, magenta
    and dark; and the shockwave ring."""
    rng = np.random.default_rng(36)
    dark = bpy.data.materials.new("blast_chunk")
    dark.use_nodes = True
    b = dark.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.012, 0.008, 0.02, 1)
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Emission Color"].default_value = hexc("#FF33CC")
    b.inputs["Emission Strength"].default_value = 0.4
    glow = bpy.data.materials.new("blast_ember")
    glow.use_nodes = True
    b = glow.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.05, 0.01, 0.04, 1)
    b.inputs["Emission Color"].default_value = hexc("#FF33CC")
    b.inputs["Emission Strength"].default_value = 9.0
    E.debris = []
    for i in range(180):
        big = i < 60
        ob = prims.cube(1.0, (0, 0, -900))
        ob.name = f"blast_{'chunk' if big else 'ember'}_{i}"
        ob.data.materials.append(dark if (big or i % 3 == 0) else glow)
        ob.hide_render = True
        d = rng.normal(0, 1, 3)
        d[2] = abs(d[2]) * 0.6 + 0.1 * d[2]
        d /= np.linalg.norm(d) + 1e-6
        E.debris.append({"ob": ob, "big": big, "dir": Vector(d), "size": rng.uniform(0.15, 0.35) if big else rng.uniform(0.04, 0.09),
                         "speed": rng.uniform(5, 14) if big else rng.uniform(2, 7), "spin": Vector(rng.normal(0, 3, 3)),
                         "die": rng.uniform(2.5, 5.0)})
    # the shockwave (the creator, 2026-12-18: not a flat white hoop): a fat translucent torus of magenta-violet glow,
    # clear where we look straight through it and glowing at its grazing edges (a soft volume), thinning as it goes
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.09, major_segments=128, minor_segments=24)
    ring = bpy.context.active_object
    ring.name = "shockwave"
    for p_ in ring.data.polygons:
        p_.use_smooth = True
    m = bpy.data.materials.new("shockwave_soft")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = lin((214, 92, 255))
    em.inputs["Strength"].default_value = 6.0
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.4
    inv = nt.nodes.new("ShaderNodeMath")                    # glow where the surface turns away (the volume's edges)
    inv.operation = "POWER"
    nt.links.new(lw.outputs["Facing"], inv.inputs[0])
    inv.inputs[1].default_value = 2.2
    amt = nt.nodes.new("ShaderNodeMath")
    amt.operation = "MULTIPLY"
    amt.inputs[1].default_value = 0.6
    nt.links.new(inv.outputs[0], amt.inputs[0])
    # additive, never occluding (the reviewer: the near side read as an opaque pink tube at 36.3): the island always
    # shows through; the glow is the light the wave's edges add on top of it
    gain = nt.nodes.new("ShaderNodeMath")
    gain.operation = "MULTIPLY"
    gain.inputs[1].default_value = 6.0
    nt.links.new(amt.outputs[0], gain.inputs[0])
    nt.links.new(gain.outputs[0], em.inputs["Strength"])
    add_ = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add_.inputs[0])
    nt.links.new(em.outputs[0], add_.inputs[1])
    nt.links.new(add_.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    ring.data.materials.append(m)
    ring.visible_shadow = False
    ring.visible_diffuse = False
    ring.visible_glossy = False
    ring.hide_render = True
    E.shock = ring
    E.shock_em = gain
    E.shock_amt = amt
    L = bpy.data.lights.new("blast_flash", "POINT")
    L.color = (1.0, 0.85, 1.0)
    L.shadow_soft_size = 6.0
    E.flash = bpy.data.objects.new("blast_flash", L)
    E.sc.collection.objects.link(E.flash)
    L.energy = 0.0
    E.flash_side = bpy.data.objects.new("flash_side", bpy.data.lights.new("flash_side", "AREA"))
    E.flash_side.data.size = 6.0
    E.flash_side.data.color = (0.95, 0.85, 1.0)
    E.flash_side.data.energy = 0.0
    E.sc.collection.objects.link(E.flash_side)


def _cracks(E):
    """Magenta cracks spidering across his skull: a Voronoi edge mask into the head's emission, grown by a value."""
    m = bpy.data.materials.get("null_head")
    if not m:
        E.crack = None
        return
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 1.6
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    grow = nt.nodes.new("ShaderNodeValue")
    grow.outputs[0].default_value = 0.0
    lt = nt.nodes.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    nt.links.new(vo.outputs["Distance"], lt.inputs[0])
    nt.links.new(grow.outputs[0], lt.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hexc("#FF33CC")
    em.inputs["Strength"].default_value = 18.0
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    add = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lt.outputs[0], add.inputs[0])
    nt.links.new(src, add.inputs[1])
    nt.links.new(em.outputs[0], add.inputs[2])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    E.crack = grow


def _null_box_mapping(E):
    """His head's checker from object space with box projection (the published UV pinched into a bullseye on top
    as it tumbled); the face drawing keeps its own (front) mapping."""
    m = bpy.data.materials.get("null_head")
    if not m:
        return
    nt = m.node_tree
    for n in nt.nodes:
        if n.type == "TEX_CHECKER":
            tc = nt.nodes.new("ShaderNodeTexCoord")
            mp = nt.nodes.new("ShaderNodeMapping")
            nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
            nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
            print("null checker: object space", flush=True)


# ------------------------------------------------------------------ per frame
def apply(E, t, shot=None):
    shot = shot or layers(t)[0][0]
    P7 = E.P7
    inside = shot in INSIDE
    P7.set_world(E, inside)
    E.I.void.hide_render = True
    E.fog.hide_render = shot not in ("S12", "S13")
    E.fog_mat.inputs["Density"].default_value = 0.008 + 0.05 * ss(T["null_survive_end"], T["end"] - 1.0, t)
    E.sc.cycles.samples = int(E.base_samples * (2.0 if shot in ("S5T", "S6") or (shot == "S5" and t > T["dive"]) else 1.0))
    E.sc.cycles.blur_glossy = 1.0 if inside else 0.0           # inside the glass cells: no glossy fireflies
    E.sc.cycles.caustics_reflective = not inside
    E.sc.cycles.caustics_refractive = not inside
    if inside:
        for ob in E.soul_lights:
            ob.data.shadow_soft_size = max(ob.data.shadow_soft_size, 1.6)
    cast(E, t, shot)
    null(E, t, shot)
    scan(E, t, shot)
    if inside:
        prison(E, t, shot)
    look = camera(E, t, shot)
    bpy.context.view_layer.update()
    for o in (E.X.orbit, E.X.orbit2):                      # nothing flies into the lens
        for ch in o.children_recursive:
            if ch.type == "MESH" and not ch.hide_render and (ch.matrix_world.translation - E.cam.matrix_world.translation).length < 6.0:
                ch.hide_render = True
    gl = E.X.glow                                          # his back-glow card: turned to the camera (edge-on it read
    cl = E.cam.matrix_world.translation                    # as a white pillar), gone with him in the blast
    v = cl - gl.location
    gl.rotation_euler = (0, 0, math.atan2(v.y, v.x) - math.pi / 2)
    gl.hide_render = t >= T["s11"] + 0.15
    if shot not in INSIDE and shot != "S7":                 # the key rides with the camera (as parts 7-9 did)
        cl = E.cam.matrix_world.translation
        fwd = E.cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
        E.key.location = cl + Vector((0.4, 0.0, 1.2))
        E.key.rotation_euler = (cl + fwd * 5.0 - E.key.location).to_track_quat("-Z", "Y").to_euler()
    tear(E, t, shot)
    blast(E, t, shot)
    return look


# ---- the three of them
def _path(pts, u):
    """A point along a polyline at fraction u of its length."""
    segs = [(pts[i], pts[i + 1], (pts[i + 1] - pts[i]).length) for i in range(len(pts) - 1)]
    L = sum(s_[2] for s_ in segs)
    d = max(0.0, min(1.0, u)) * L
    for a_, b_, l_ in segs:
        if d <= l_ or l_ == segs[-1][2]:
            return a_.lerp(b_, min(1.0, d / l_) if l_ > 0 else 1.0)
        d -= l_
    return pts[-1].copy()


def walk_to_edge(t, who):
    """Where Steve or the Noob is, and how much he is walking (0-1), the stride phase: they stand where 2/5 left
    them until the blast's flash fades, walk up toward the splintered edge during the wide (shot 11), and take the last
    steps onto the stub's planks in shot 12. The Noob goes round the end of the fence rail (x 6.5) to Steve's right."""
    a0 = T["s11"] + 2.5
    if who == "S":
        pts = [POS["S"], EDGE["S"] + Vector((1.4, 0, 0)), EDGE["S"]]
    else:
        pts = [POS["N"], Vector((7.0, -25.45, 11.0)), EDGE["N"] + Vector((1.4, 0, 0)), EDGE["N"]]
    L1 = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 2))
    L2 = (pts[-1] - pts[-2]).length
    if t < a0:
        return pts[0].copy(), 0.0, 0.0
    if t < T["s12"]:
        u = ss(a0, T["s12"], t)
        d = L1 * u
        w = 1.0 if a0 + 0.3 < t < T["s12"] - 0.05 else ss(a0, a0 + 0.3, t)
    else:
        u = ss(T["s12"], T["s12"] + 1.4, t)
        d = L1 + L2 * u
        w = 1.0 - ss(T["s12"] + 1.0, T["s12"] + 1.4, t)
    return _path(pts, d / (L1 + L2)), w, d


def steve_pose(E, t, shot):
    """Standing on the grass where 2/5 left him, facing Null, breathing (never a statue); the turns; the shield;
    the walk up to the splintered edge and the look down."""
    from pose import pose
    from ep09_new import flat, unflat
    S = E.S
    lib = E.lib
    sp = flat(lib["idle (Benly 2.2)"])
    br = math.sin(2 * math.pi * t / 3.6)
    nz = 0.02 * (math.sin(t * 1.7) + 0.6 * math.sin(t * 2.9 + 1.1))     # the noise sway
    see_beam = ss(T["s2"] + 0.2, T["s2"] + 0.9, t)
    to_noob = ss(T["s4"] + 1.0, T["s4"] + 1.6, t) * (1 - ss(T["s5"] + 0.6, T["s5"] + 1.4, t))
    glance = ss(T["s1"] + 0.5, T["s1"] + 0.9, t) * (1 - ss(T["s1"] + 1.8, T["s1"] + 2.4, t))   # at Patch darting in
    drift = 3.0 * math.sin(t * 0.9) + 1.5 * math.sin(t * 2.3 + 0.4)                  # small head life
    pz = {"chest_lean": 2 + 2.0 * br + 3 * ss(2.0, 3.2, t), "head_nod": 4 - 8 * see_beam + 1.5 * math.sin(t * 1.3),
          "head_turn": 14 * glance + 20 * see_beam * (1 - ss(T["s4"], T["s4"] + 0.4, t)) - 38 * to_noob
          + drift * (1 - to_noob),
          "arm_sl": {"fwd": 6 + 3 * br, "out": 10, "elbow": 12 + 4 * br},
          "arm_sr": {"fwd": 6 + 3 * br, "out": 10, "elbow": 12 + 4 * br}}
    yaw = -90.0 - 8 * to_noob          # the Noob on his right: he turns to his right (head_turn > 0 is his left)
    lean_back = 0.0
    if T["s10"] <= t < T["s11"] + 2.5:                      # the flash: he flinches back, forearm up across his
        u = ss(T["s10"] + 0.45, T["s10"] + 0.45 + 5 / FPS, t)          # brow over 5 frames, the other hand up too
        g = ss(T["s10"] + 0.4, T["s10"] + 0.75, t)
        rel = 1 - ss(T["s11"] + 1.2, T["s11"] + 2.4, t)    # lowered as the flash fades
        u, g = u * rel, g * rel
        # (the reviewer: both hands up beside his head read "whoa"; on v6: the forearm stopped at his temple). His arm
        # is too short to pass in front of his face with the head upright (the face's front is further from the
        # shoulder than the arm is long), so he ducks into it: the right arm up and bent, the forearm diagonally
        # across his brow and right eye, his face turned down and into it (tested on stills, 2026-12-23)
        pz["arm_sl"] = {"fwd": lerp(6, 105, u), "out": lerp(10, 0, u), "elbow": lerp(12, 135, u), "twist": lerp(-8, -20, u)}
        pz["arm_sr"] = {"fwd": lerp(6, 34, g), "out": lerp(10, 22, g), "elbow": lerp(12, 38, g)}
        pz["head_turn"] = -35 * u
        pz["head_nod"] = 30 * u
        pz["chest_lean"] = 2 - 6 * u
        lean_back = 10 * u
    p, w, d = walk_to_edge(t, "S")
    if w > 0 or t >= T["s12"]:                             # walking up to the edge, then looking down
        stp = math.sin(2 * math.pi * d / 1.3) * w
        look_down = ss(T["s12"] + 1.1, T["s12"] + 2.0, t)
        pz["head_nod"] = lerp(4, 34, look_down)
        pz["chest_lean"] = lerp(4, 16, look_down)
        pz["head_turn"] = 0.0
        # (the reviewer on v6: his right hand still met the Noob's arm on the planks): the right arm (the Noob's side)
        # in at his side with a short swing; the left a little freer
        pz["arm_sl"] = {"fwd": 6 - 5 * stp, "out": 1, "elbow": 5, "twist": 0}
        pz["arm_sr"] = {"fwd": 10 + 12 * stp, "out": 9 - 5 * look_down, "elbow": 15}
        pz["leg_sl"] = {"fwd": 26 * stp}
        pz["leg_sr"] = {"fwd": -26 * stp}
    for k, v in flat(pz).items():
        sp[k] = v
    pose(S.arm, unflat(sp))
    S.holder.rotation_mode = "QUATERNION"
    S.holder.rotation_quaternion = Quaternion((0, 0, 1), math.radians(yaw)) @ Quaternion((1, 0, 0), math.radians(-lean_back))
    S.holder.location = p + Vector((0, nz, 0.03 * abs(math.sin(math.pi * d / 1.3)) * w))


def steve_face_at(E, t):
    from ep09_new import SF
    smirk = {"both_to": -0.15, "both_tm": -0.1, "both_ti": 0.0, "both_ps": 0.85, "bb_tilt": 0.9,   # 2/5's last
             "bb_squeeze": 1.3, "bb_raise": -0.3, "m_arch": -0.12, "m_tilt": 0.14, "both_bm": 0.2}   # face, exactly
    puzzled = {"both_to": 0.15, "both_tm": 0.2, "both_ps": 0.75, "bb_tilt": 0.5, "bb_squeeze": 0.9, "bb_raise": 0.15,
               "m_arch": 0.05, "m_w": 1.4}
    dread = {"both_to": -0.3, "both_tm": -0.35, "both_ti": -0.25, "both_ps": 0.45, "bb_tilt": -0.7, "bb_raise": 1.0,
             "bb_arch": 0.4, "m_arch": 0.35, "m_w": 1.45, "m_o": 0.45}
    import ep10_p6_fall as P6
    # every face complete: P6._mixf takes a key missing from one face from the OTHER face, so the smirk got the
    # dread's open "o" and the puzzled mouth's width at t=0 (the v3 join)
    rest = {"both_to": 0.0, "both_tm": 0.0, "both_ti": 0.0, "both_ps": 0.75, "both_bm": 0.0, "bb_tilt": 0.0,
            "bb_squeeze": 0.0, "bb_raise": 0.0, "bb_arch": 0.0, "m_arch": 0.06, "m_tilt": 0.0, "m_w": 1.9, "m_o": 0.0}
    smirk, puzzled, dread = ({**rest, **x} for x in (smirk, puzzled, dread))
    f = dict(smirk)
    f = P6._mixf(f, puzzled, ss(T["s1"] + 2.0, T["s1"] + 3.1, t))      # the smirk drops from 2.0 (the creator)
    f = P6._mixf(f, dread, ss(T["s4"] + 0.1, T["s4"] + 0.7, t))
    if t >= T["s7"]:
        f = P6._mixf(dread, {"both_to": -0.1, "both_ps": 0.5, "bb_tilt": -0.5, "bb_raise": 0.6, "m_arch": 0.3, "m_w": 1.3}, 1.0)
    if T["s10"] <= t < T["s12"]:                             # squeezed shut against the flash
        al = ss(T["s10"], T["s10"] + 0.2, t)                # alarm first (the reviewer: a half-shut "bored" look)
        f = P6._mixf(f, {"both_open": 1.0, "both_ps": 0.4, "bb_tilt": -0.4, "bb_raise": 0.9, "m_arch": 0.2,
                         "m_w": 1.4, "m_o": 0.25}, al)
        sq = ss(T["s10"] + 0.42, T["s10"] + 0.5, t)         # then a wince, squeezed shut as the arm comes up
        f = P6._mixf(f, {"both_to": 0.35, "bb_tilt": 0.9, "bb_squeeze": 0.8, "bb_raise": -0.2, "m_arch": 0.3,
                         "m_w": 1.7, "m_o": 0.12}, sq)
        if T["s10"] + 0.46 <= t < FLASH + 0.7:              # shut: the lid lines (a thin open eye printed as a white
            f["both_open"] = 0.0                             # slit in the flash)
        elif t >= FLASH + 0.7:
            f["both_open"] = 0.6
    # blinks: a 3-frame blink in shot 2, and a few more
    for tb in (T["s2"] + 0.7, T["s4"] + 0.95, 6.6, T["s8"] + 1.5, T["s12"] + 1.1):
        if 0 <= t - tb < 3 / FPS:
            f["both_open"] = 0.0                  # shut: the lid line only (0.05 left a white slit)
    return f


def cast(E, t, shot):
    import ep10_p6_fall as P6
    from noob import pose_noob
    from patch import DEFAULTS as PD, set_patch
    from movie_finale2 import steve_face
    from ep09_new import NF
    if not hasattr(E, "lib"):
        E.lib = json.load(open(os.path.join(HERE, "poses_lib.json")))
    S, N, Pt = E.S, E.N, E.Pt
    f_render = int(round(t * FPS))
    if shot in INSIDE:                                     # nobody out there in the soul's shots
        S.holder.location = Vector((0, 0, -500))
        N.root.location = Vector((5, 0, -500))
        Pt.root.location = Vector((10, 0, -500))
        return
    steve_pose(E, t, shot)
    steve_face(E, steve_face_at(E, t), E.mouth.get("steve", {}).get(f_render))
    # ---- the Noob: standing on Steve's right as 2/5 left him (its last pose); the eye shots; the apology (alive: a
    # chin tremble, breathing, the head dipping); the flash (he flinches, both arms up over his eyes); the walk
    look_up = 0.05
    nod = 0.0
    turn = 0.0
    if t >= T["s7"]:                                       # the apology: he can't look at them; "Sorry": the dip
        nod = 6 * ss(T["s7"] + 0.8, T["s7"] + 2.0, t) + 5 * ss(T["noob_sorry"] - 0.1, T["noob_sorry"] + 0.35, t)
        turn = 8 * ss(T["s7"] + 0.8, T["s7"] + 2.0, t)
        trem = ss(T["s7"] + 0.6, T["s7"] + 1.4, t) * (1 - ss(T["s8"] - 0.4, T["s8"], t))
        nod += trem * (0.9 * math.sin(t * 37.0) + 0.6 * math.sin(t * 23.0 + 1.0) + 1.4 * math.sin(t * 1.9))
        turn += trem * (0.7 * math.sin(t * 29.0 + 2.0) + 2.0 * math.sin(t * 1.1))
    br = math.sin(2 * math.pi * t / 3.1 + 0.7)
    at_null = ss(T["s4"] + 1.2, T["s4"] + 2.2, t) * (1 - ss(T["s7"] - 0.2, T["s7"] + 0.6, t))
    nod -= 22 * at_null                                    # (head_nod: negative looks up)
    shield = 0.0
    if T["s10"] <= t < T["s11"] + 2.5:                      # the flash: flinch back, both arms up across his eyes
        shield = ss(T["s10"] + 0.5, T["s10"] + 0.5 + 6 / FPS, t) * (1 - ss(T["s11"] + 1.2, T["s11"] + 2.4, t))
    p, w, d = walk_to_edge(t, "N")
    stp = math.sin(2 * math.pi * d / 1.1) * w
    edge = ss(T["s12"] + 1.1, T["s12"] + 2.0, t) if t >= T["s12"] else 0.0
    wk = ss(T["s11"] + 2.5, T["s11"] + 2.9, t)             # from the walk on: arms down at his sides (the reviewer on v6:
    #                                                        an "airplane" walk, his left arm into Steve's hand)
    yaw = -90 + 4 * math.sin(t * 0.6) * (1 - at_null) * (1 - w)
    if w > 0 and t < T["s12"]:                             # round the fence's end: he faces where he goes
        p2, _, _ = walk_to_edge(t + 0.1, "N")
        dv = p2 - p
        if dv.length > 1e-4:
            yaw = lerp(yaw, math.degrees(math.atan2(dv.x, -dv.y)), w)
    pose_noob(N, {"root_yaw": yaw, "hips_drop": 0.0,
                  "chest_lean": 4 + 2 * br - 14 * shield + 14 * edge, "head_nod": -2 + nod + 24 * edge + 14 * shield,
                  "head_turn": turn - 25 * shield,
                  "arm_sl": {"fwd": lerp(18 + 3 * br - 10 * stp, 112, shield) - 10 * wk, "out": lerp(10, -32, shield) - 7 * wk},
                  "arm_sr": {"fwd": lerp(12 + 3 * br + 8 * stp, 104, shield) - 6 * wk, "out": lerp(12, -26, shield) - 12 * wk},
                  "leg_sl": {"fwd": 4 + 28 * stp + 8 * shield}, "leg_sr": {"fwd": -4 - 28 * stp}})
    N.root.location = p + Vector((0, 0, 0.03 * abs(math.sin(math.pi * d / 1.1)) * w))
    if shot == "S5" or (shot == "S4" and t > T["s4"] + 1.2):
        aim_eye(E, t)
    nf = dict(NF["scared"])
    if t >= T["s4"] + 1.4:                                 # he understands: wide, still
        u = ss(T["s4"] + 1.4, T["s4"] + 2.4, t)
        nf = P6._mixf(nf, {"both_h": 1.9, "both_ps": 0.35, "both_open": 1.0, "m_arch": 0.25, "m_w": 1.4, "m_o": 0.1}, u)
    fn_extra = {}
    if t >= T["s7"]:
        nf = apology_face(E, t)
    for tb in (T["s7"] + 1.5, T["noob_sorry"] - 0.4, T["s8"] - 0.7):   # slow 4-frame blinks (21.5, in the pause, after)
        if 0 <= t - tb < 4 / FPS:
            nf["both_open"] = 0.0
    if not (T["s7"] <= t):
        for e in ("eL", "eR"):
            fn_extra[f"{e}_py"] = look_up
    from movie_finale2 import noob_face
    face = dict(nf)
    if T["s4"] + 1.4 <= t < T["s8"]:                       # the eye shots and the apology: clean ovals (Fix B), no
        for kk in ("both_bo", "both_bm", "both_bi"):       # lower-lid cut (it read as a V point / a flat bottom)
            face[kk] = 0.0
        face["both_ti"] = max(face.get("both_ti", 0.0), -0.2)
        face["both_to"] = min(face.get("both_to", 0.0), 0.12)
    face.update({"both_py": look_up if t < T["s7"] else face.get("both_py", -0.2)})
    noob_face(E, face, E.mouth.get("noob", {}).get(f_render))
    # ---- Patch: at Steve's left-front where 2/5 left him (never between the lens and the Noob); drifts to the
    # frame's edge for shot 1, his screen 3/4 to the lens; at the edge (shot 12) beside Steve over the drop
    dart = ss(T["s1"] + 0.1, T["s1"] + 0.8, t)
    loc = POS["P"].lerp(PATCH_S1, dart).lerp(POS["P"], ss(T["s2"] - 0.05, T["s2"] + 0.35, t))
    loc.z += 0.05 * math.sin(t * 3.0)
    if t >= T["s11"] + 2.5:                                # with them, up to the edge, then out over the drop
        k12 = ss(T["s11"] + 2.5, T["s12"] + 1.0, t)
        loc = loc.lerp(EDGE["S"] + Vector((-1.0, -1.3, 1.5 - 0.3 * ss(T["s12"], T["s12"] + 1.0, t))), k12)
    Pt.root.location = loc
    null_c = E.null_c
    d = null_c - loc
    yaw_null = math.atan2(-d.x, d.y) + math.pi
    E.patch_yaw = yaw_null
    Pt.root.rotation_euler = (math.radians(-6), 0, yaw_null + math.radians(48))
    if t < T["s4"]:                                        # shot 1: his screen 3/4 to the lens
        to_cam = (S1_CAM - loc).normalized()
        to_null = (null_c - loc).normalized()
        w_ = (to_cam * 0.62 + to_null * 0.38).normalized()
        Pt.root.rotation_euler = (math.radians(-6), 0, math.atan2(w_.x, -w_.y))
    if t >= T["s12"]:                                      # 3/4 toward the chasm, his eye readable from behind them
        cam_ = getattr(E, "s12_cam", loc + Vector((4.0, 1.0, 1.0)))
        w_ = ((cam_ - loc).normalized() * 0.55 + Vector((-1.0, 0.0, -0.3)).normalized() * 0.45).normalized()
        Pt.root.rotation_euler = (math.radians(-10), 0, math.atan2(w_.x, -w_.y))
    for o in Pt.col.objects:
        o.hide_render = False
    vals = dict(PD)
    vals.update({"open": 1.0, "sad": 0.0, "squint": 0.55 if t < T["s4"] else 0.2, "wide": 0.0, "smile": 0.0,
                 "scan": 1.0 if t < T["s4"] else 0.0})
    if t >= T["s7"]:
        vals.update({"sad": 0.6, "squint": 0.0})
    set_patch(Pt, vals)
    Pt.beam.hide_render = True
    for side in ("l", "r"):
        Pt.fins[side].rotation_euler = (math.radians(14 * math.sin(t * 12.0)), 0, 0)
    E.patch_at = loc
    if getattr(E, "eye_gain", None) is not None:          # the mirror only for the eye dive and its way back out
        # (the creator: the mirror only 11.3 -> the dive, and the 19.3 way out; dark glossy eyes everywhere else)
        mirror = 0.0
        if shot == "S5":
            mirror = ss(T["s5"] + 0.45, T["s5"] + 0.8, t)
        if shot == "S7":
            mirror = 1.0 - ss(T["back"] + 1.5, T["back"] + 1.85, t)
        E.eye_gain.inputs[1].default_value = lerp(0.2, 1.0, mirror)
        E.eye_glossy.inputs["Color"].default_value = (*(lerp(0.15, 0.42, mirror),) * 2, lerp(0.18, 0.46, mirror), 1)


# the apology's mouth shapes (the creator: it snapped between two shapes): a shape per sound, spread over each
# line's own time; the opening still follows the voice (the lip-sync's m_o), so silence closes the mouth
VIS = {"A": {"m_w": 1.45, "m_r": 0.45, "m_up": 0.7, "m_tu": 0.6, "m_tl": 0.0, "m_tg": 0.3, "k": 1.0},
       "E": {"m_w": 1.75, "m_r": 0.25, "m_up": 0.6, "m_tu": 1.0, "m_tl": 0.4, "m_tg": 0.0, "k": 0.55},
       "O": {"m_w": 0.85, "m_r": 1.0, "m_up": 0.5, "m_tu": 0.0, "m_tl": 0.0, "m_tg": 0.0, "k": 0.9},
       "U": {"m_w": 0.7, "m_r": 1.0, "m_up": 0.5, "m_tu": 0.0, "m_tl": 0.0, "m_tg": 0.0, "k": 0.6},
       "M": {"m_w": 1.25, "m_r": 0.3, "m_up": 0.5, "m_tu": 0.0, "m_tl": 0.0, "m_tg": 0.0, "k": 0.0},
       "F": {"m_w": 1.4, "m_r": 0.3, "m_up": 0.8, "m_tu": 1.0, "m_tl": 0.0, "m_tg": 0.0, "k": 0.3},
       "S": {"m_w": 1.6, "m_r": 0.2, "m_up": 0.55, "m_tu": 1.0, "m_tl": 1.0, "m_tg": 0.0, "k": 0.25}}
APOLOGY_VIS = {"noob_never": "A E E F E S A E A E F O U U A E S".split(),   # I ne-ver came back for you guys
               "noob_sorry": "S O O E".split()}                               # so-rry


def noob_visemes(E):
    tl = E.tl if hasattr(E, "tl") else None
    mo = E.mouth.get("noob", {})
    for name, seq in APOLOGY_VIS.items():
        t0, t1 = T.get(name), T.get(name + "_end")
        if t0 is None or t1 is None:
            continue
        f0, f1 = int(round(t0 * FPS)), int(round(t1 * FPS))
        for f in range(f0, f1 + 1):
            if f not in mo:
                continue
            u = (f / FPS - t0) / max(1e-3, t1 - t0)
            x = min(len(seq) - 1.001, max(0.0, u * len(seq)))
            i = int(x)
            a_, b_ = VIS[seq[i]], VIS[seq[min(i + 1, len(seq) - 1)]]
            k = ss(0.65, 1.0, x - i)                       # hold a shape, then ease into the next
            v = {kk: lerp(a_[kk], b_[kk], k) for kk in a_}
            m = dict(mo[f])
            op = m["m_o"]
            m["m_o"] = op * (0.35 + 0.65 * v["k"]) if v["k"] > 0 else op * 0.15
            for kk in ("m_w", "m_r", "m_up", "m_tu", "m_tl", "m_tg"):
                m[kk] = v[kk]
            mo[f] = m


def aim_eye(E, t):
    """Turn his head (yaw, then nod) until his near eye faces Null's head: the eye mirrors Null."""
    from noob import pose_noob
    P7 = E.P7
    N = E.N
    nh = P7.null_head(E)
    yaw = math.degrees(N.root.rotation_euler.z)
    for _ in range(4):
        bpy.context.view_layer.update()
        nrm = P7.noob_eye_normal(E)
        v = (nh - P7.noob_eye(E)).normalized()
        dyaw = math.atan2(v.y, v.x) - math.atan2(nrm.y, nrm.x)
        dyaw = (dyaw + math.pi) % (2 * math.pi) - math.pi
        dp = math.asin(max(-1, min(1, v.z))) - math.asin(max(-1, min(1, nrm.z)))
        n_ = N.neck.rotation_quaternion.to_euler()
        N.root.rotation_euler.z += dyaw
        N.neck.rotation_quaternion = (Quaternion((1, 0, 0), n_.x - dp) @ Quaternion((0, 0, 1), n_.z)).normalized()


def apology_face(E, t):
    """His face out of the eye: the inner brows tilted up (sad) the whole time, wet eyes, the mouth turned down."""
    from ep09_new import NF
    import ep10_p6_fall as P6
    sad = dict(NF.get("teary", NF["scared"]))
    base = {"both_h": 1.75, "both_ps": 0.4, "both_open": 1.0, "both_ti": -0.35, "both_to": 0.25, "m_arch": 0.38,
            "m_w": 1.35}
    f = P6._mixf(base, sad, 0.5)
    f["both_ti"] = -0.35                                    # the sad arch (inner ends up)
    f["m_arch"] = 0.38 + 0.03 * math.sin(t * 23.0)
    down = ss(T["s7"] + 0.8, T["s7"] + 2.0, t)
    f["both_py"] = lerp(0.1, -0.35, down)
    f["both_ps"] = lerp(0.3, 0.45, ss(T["s7"], T["s7"] + 1.0, t))
    return f


# ---- Null
def null(E, t, shot):
    """Where he hovers (12-15 m across), his smile, the meltdown (stepped glitches 31.5-32.5, the :( at 33.0,
    cracks, cubes ripping off in rings), then the explosion (part 9's cubes) and his head's fall."""
    from stage import place_null_lights
    from null import null_smile, cells_look
    P9 = E.P9
    X = E.X
    X.root.scale = (1.6,) * 3
    X.root.rotation_euler = (math.radians(8), 0, math.radians(-90 + 180 - 0))
    X.orbit.rotation_euler = (math.radians(-10), math.radians(-16), 0.9 * (t + 20))
    X.orbit2.rotation_euler = (math.radians(-12), math.radians(14), -0.6 * (t + 20))
    place_null_lights(X, fade=1.0)
    for o in (X.orbit, X.orbit2):
        o.scale = (1, 1, 1)
        for ch in o.children_recursive:                   # (his grey trail curves stay off: the creator's note)
            ch.hide_render = shot == "S3" or t >= T["s11"] or "_trail_" in ch.name
    m0, g0, g1, sn = T["s9"], T["s9"] + 1.0, T["s9"] + 2.0, T["s9"] + 2.5
    err = ss(m0, T["s11"], t)
    jit = 0.12 * err ** 2 if t < T["s11"] else 0.0
    X.root.location = NULL_ROOT + Vector((jit * math.sin(t * 61.0), jit * math.sin(t * 47.0 + 1), 0.5 * jit * math.sin(t * 53.0)))
    if t < g0:
        up = 0.0
    elif t < g1:                                           # stepped glitch tearing: held states, not a flicker
        step = int((t - g0) * 12)
        up = (0.0, 1.0, 0.0, 0.5, 1.0, 0.0, 0.0, 1.0, 0.5, 0.0, 1.0, 1.0)[step % 12]
    elif t < sn:                                           # the spasm before it snaps
        up = 0.25 * (1 if int(t * 20) % 3 == 0 else 0)
    else:
        up = 1.0
    P9.null_upset(up)
    null_smile(1.0 - ss(T["null_survive_end"] + 0.3, T["end"] - 1.0, t))
    cells_look(near=70.0, far=170.0, power=2.6) if t >= T["s11"] else cells_look()
    for sd, sg in (("sl", 1), ("sr", -1)):
        X.arms[sd].rotation_euler = (math.radians(-60 + 25 * err - 6 * math.sin(t * 1.3)), math.radians(sg * 14), 0)
        X.forearms[sd].rotation_euler = (math.radians(-20), 0, 0)
    if t < T["s11"]:
        X.head.rotation_euler = (math.radians(-3 + 3 * err * math.sin(t * 37.0)), math.radians(2 * err * math.sin(t * 29.0)), 0)
    if E.crack is not None:
        E.crack.outputs[0].default_value = 0.045 * ss(sn - 0.3, T["s10"] + 0.8, t)
    for ob in E.ntears:
        ob.hide_render = True
    E.strobe.data.energy = 0.0 if t < m0 or t >= T["s11"] else 1.2e4 * err * (0.6 + 0.4 * math.sin(t * 31.0))
    E.strobe.location = E.P7.null_head(E) + Vector((8.0, -3.0, -2.0))
    # the cubes: torn off in swirling rings as the meltdown grows, then the blast (part 9's own, on this clock)
    P9.T["null_glitch"], P9.T["boom"] = m0, T["s11"]
    if t < T["s11"]:
        for P in E.boom_parts:
            me = P["ob"].data
            if err <= 0:
                co = P["co"]
            else:
                c = P["cen"]
                ang = np.arctan2(c[:, 1], c[:, 0])
                rr = np.linalg.norm(c[:, :2], axis=1)
                ring = (np.sin(c[:, 2] * 1.3 + ang * 3 + t * 6.0) > 0.6) & (P["die"] < 0.6 * err)
                swirl = np.stack([-np.sin(ang), np.cos(ang), np.zeros_like(ang)], 1)
                outw = np.stack([np.cos(ang), np.sin(ang), np.zeros_like(ang)], 1)
                dd = (outw * 1.2 + swirl * 0.8) * (0.4 + rr[:, None] * 0.05) * err * 1.4
                co = P["co"] + (ring[:, None, None] * dd[:, None, :])
            me.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
            me.update()
    else:
        explode(E, t)
        head_fall(E, t)
    E.null_c = NULL_ROOT + Vector((0, 0, 9.0))


def explode(E, t):
    """Part 9's cubes blown out (its own data), going out fast: no lasting flat black snow; the chunks and embers
    (blast) carry the depth."""
    s = t - T["s11"]
    for P in E.boom_parts:
        me = P["ob"].data
        chest = np.array([0.0, 0.0, 6.0], np.float32)
        out = P["cen"] - chest[None, :]
        out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-6
        d = out * 0.75 + P["dir"] * 0.4
        dist = (3.0 + 10.0 * P["speed"])[:, None] * 1.2 * (1 - math.exp(-s / 1.2)) + 0.3 * s
        cen = P["cen"] + d * dist
        cen[:, 2] -= 0.2 * s * s
        ang = P["spin"] * s
        ax = P["axis"] / (np.linalg.norm(P["axis"], axis=1, keepdims=True) + 1e-6)
        rel = P["co"] - P["cen"][:, None, :]
        c, sn = np.cos(ang)[:, None, None], np.sin(ang)[:, None, None]
        axv = ax[:, None, :]
        rot = rel * c + np.cross(axv, rel) * sn + axv * np.sum(axv * rel, axis=2, keepdims=True) * (1 - c)
        life = 1.0 - np.clip((s - (0.15 + P["die"] ** 2 * 1.6)) / 0.3, 0, 1)
        co = cen[:, None, :] + rot * life[:, None, None]
        me.vertices.foreach_set("co", co.astype(np.float32).ravel())
        me.update()
    X = E.X
    for o in (getattr(X, "orbit", None), getattr(X, "orbit2", None)):
        if o is not None:
            for ch in o.children_recursive:
                ch.hide_render = True


def head_fall(E, t):
    """The head, blown up and back off him, tumbling 2 m+ clear of both islands' edges, down the open chasm."""
    X = E.X
    if not hasattr(E, "head_m0"):
        E.head_m0 = X.head.matrix_world.copy()
        X.head.parent = None
        X.head.matrix_world = E.head_m0
    s = max(0.0, t - T["s11"])
    loc, rot, scl = E.head_m0.decompose()
    # up and back first, then over the chasm's middle (x -1.3: 4.3 m from both edges), sinking, drifting down-chasm
    k = 1 - math.exp(-s / 1.1)
    tx = lerp(loc.x, -1.3, ss(0.3, 3.2, s))
    ty = loc.y - 6.0 * k - 0.6 * s
    up = 3.0 * k * math.exp(-s / 1.6)
    drop = 1.2 * max(0.0, s - 1.0) ** 2 / (1 + 0.12 * max(0.0, s - 1.0))
    p = Vector((tx - 2.0 * k * (1 - ss(0.3, 3.2, s)), ty, loc.z + up - drop))
    tumble = Quaternion((1, 0, 0), -0.55 * s) @ Quaternion((0, 1, 0), 0.22 * math.sin(s * 0.8))
    q = tumble @ rot
    # for his words the tumble settles with his face turned up toward us (above him); then he turns away, sinking
    face_up = ss(T["s13"] - 0.5, T["null_survive"], t) * (1 - ss(T["null_survive_end"] + 0.4, T["end"] - 1.0, t))
    if face_up > 0:
        f_now = q @ Vector((0, -1, 0))
        want = Vector((0.15, 0.35, 0.92)).normalized()
        q_up = f_now.rotation_difference(want) @ q
        q = q.slerp(q_up, face_up)
    if t >= T["s13"]:                                      # deeper and deeper into the dark
        p.z -= 2.2 * (t - T["s13"]) ** 1.5
    X.head.matrix_world = Matrix.LocRotScale(p, q, scl)


# ---- the scan
def scan(E, t, shot):
    """Shot 1: the cone from Patch's eye toward Null (translucent, glowing edges). Shot 3: the sheet sweeping top to
    bottom over him, a bright line on its leading edge, the copies' faces lit as it passes and glowing after."""
    E.cone.hide_render = True
    E.sheet.hide_render = True
    E.scan_line.hide_render = True
    E.scan_light.data.energy = 0.0
    for em, lz in E.swarm:
        em.hide_render = True
    beam_on = T["s1"] + 0.9 <= t < T["s4"] + 0.2
    if beam_on and shot in ("S1", "S2"):
        bpy.context.view_layer.update()
        a = E.patch_at + Vector((0, 0, 0.05))
        tgt = E.null_c + Vector((0, 0, 1.0 - 8.0 * ss(T["s3"], T["s4"], t)))
        grow = ss(T["s1"] + 0.9, T["s1"] + 1.4, t)
        d = (tgt - a)
        L = d.length * grow
        E.cone.hide_render = False
        E.cone.location = a
        E.cone.rotation_mode = "QUATERNION"
        E.cone.rotation_quaternion = d.to_track_quat("Z", "Y")
        r = 0.55 * grow                                     # (5.5 was a solid wedge: the creator wants a thin beam)
        E.cone.scale = (r, r, L)
        g = E.cone_mat.node_tree.nodes[E.cone_mat["gain"]]
        g.inputs[1].default_value = 0.9
    if T["s3"] - 0.1 <= t < T["s4"] + 0.3:
        u = ss(T["s3"] + 0.15, T["s4"] - 0.15, t)          # top to bottom over his torso
        top, bot = E.null_c.z + 9.5, E.null_c.z - 8.0
        z = lerp(top, bot, u)
        c = Vector((E.null_c.x, E.null_c.y, z))
        E.sheet.hide_render = False
        E.sheet.location = c
        E.sheet.rotation_euler = (0, 0, 0)
        E.sheet.scale = (13.0, 13.0, 1.0)
        E.scan_line.hide_render = True                     # (the bright ring read as a white semicircle)
        E.scan_line.location = c
        E.scan_line.scale = (6.2, 6.2, 0.05)
        E.scan_light.location = c + Vector((4.0, 0, 0))
        E.scan_light.data.energy = 3.0e3
        for em, lz in E.swarm:
            wz = (E.X.root.matrix_world @ Vector((0, 0, lz))).z
            em.hide_render = not (wz > z - 0.4)
    elif T["s4"] + 0.3 <= t < T["s9"]:
        for em, lz in E.swarm:
            em.hide_render = shot not in ("S3", "S4", "S5")


# ---- the prison
def prison(E, t, shot):
    """The heads turned to the camera (frozen grins, bobbing out of sync +-2 degrees); in shot 8 the cascade."""
    P7 = E.P7
    up = 1.0
    for ob in E.soul_lights:
        ob.data.energy = E.soul_light_base[ob.name] * (0.08 + 0.92 * up)
        if "rim" in ob.name:
            ob.data.color = (1.0, 0.2, 0.85) if int(ob.name[-1]) % 2 else (0.3, 0.75, 1.0)
    cam = soul_cam(E, t, shot)[0]
    for i, (em, p, ph, st) in enumerate(E.cells):
        v = cam - p
        if v.length < 1e-4:
            continue
        k = E.ring_of[i]
        q = Vector((0, -1, 0)).rotation_difference(v.normalized())
        bob = math.radians(2.0) * math.sin(t * 1.1 + ph * 5.0)
        drop = 0.0
        if shot == "S8":
            t0 = T["s8"] + 0.3 + RINGS[k] / FPS
            drop = math.radians(3.0) * ss(t0, t0 + 0.4, t)
        em.rotation_quaternion = q @ Quaternion((1, 0, 0), bob - drop) @ Quaternion((0, 1, 0), 0.5 * bob)
    for k in range(len(RINGS)):
        if shot == "S8":
            t0 = T["s8"] + 0.3 + RINGS[k] / FPS
            amt = ss(t0 + 0.05, t0 + 0.35, t)
            blink = 1.0 if 0 <= t - t0 < 3 / FPS else 0.0
        else:
            amt, blink = 0.0, 0.0
        ring_face(E, k, amt, blink)


SOUL_Y0, SOUL_Y1 = -9.0, 14 * 1.25 + 5.5


def soul_cam(E, t, shot):
    """The flight inside: in down the tunnel (14.0-15.5), the slow creep (15.5-18.0), back out fast (18.0-19.6); the
    cascade's view (shot 8) from the dome's middle."""
    P7 = E.P7
    S0 = P7.SOUL
    C = E.dome_c
    if shot == "S8":
        u = ss(T["s8"], T["s9"], t)
        p = S0 + Vector((0.05, C.y - 4.2 + 0.4 * u, 0.12))
        return p, p + Vector((0, 4.0, 0.15)), 35
    if t < T["s6"]:
        u = ss(T["dive"] + 0.3, T["s6"], t)
        y = lerp(SOUL_Y0, 6.0, 1 - (1 - u) ** 1.6)
    elif t < T["back"]:
        u = ss(T["s6"], T["back"], t)
        y = lerp(6.0, C.y - 3.6, u)
    else:
        u = ss(T["back"], T["back"] + 1.6, t)
        y = lerp(C.y - 3.6, SOUL_Y0 - 1.0, u ** 1.6)
    x = 0.05 + 0.25 * math.sin(t * 0.9) * (1 if t < T["back"] else 0.3)
    z = 0.12 + 0.15 * math.sin(t * 0.7 + 0.5)
    p = S0 + Vector((x, y, z))
    look = p + Vector((0, 4.0, 0.1)) if t < T["back"] else p + Vector((0, 4.0, 0.1))
    return p, look, 28


# ---- the tear
def tear(E, t, shot):
    """Swells at the lower lid of his near eye (22.0), slides down the cheek hugging it (4 mm off) to the jaw
    (25.5), lets go and drops out of the frame (26.0)."""
    tr = E.tear2
    tr.hide_render = True
    E.tear_glint2.data.energy = 0.0
    if shot != "S7" or not (T["s7"] + 2.0 <= t < T["s8"]):
        return
    P7 = E.P7
    bpy.context.view_layer.update()
    eye = P7.noob_eye(E)
    nrm = P7.noob_eye_normal(E)
    N = E.N
    dn = (N.neck.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
    dn = (dn - nrm * dn.dot(nrm)).normalized()
    t0 = T["s7"] + 2.0
    grow = ss(t0, t0 + 0.6, t)
    slide = ss(t0 + 0.6, T["s7"] + 4.3, t) ** 1.15
    fall = 0.0                                             # (it no longer drops off: it fades out at the jaw)
    # the creator: fade it out as it reaches the jaw. It reaches the jaw line at s7+3.49 (the reviewer on v6: the fade
    # at +3.75..4.25 left it over the blue collar for 6 frames): gone over the 3 frames before
    gone = ss(T["s7"] + 3.38, T["s7"] + 3.52, t)
    if gone >= 1.0:
        return
    r = 0.012 * grow * (1.0 - gone)
    # down the cheek: the face is a rounded block; the drop keeps 4 mm off its surface (the plate's normal)
    path = 0.06 + 0.26 * slide
    loc = eye + dn * path + nrm * (0.004 + r * 0.55)
    if fall > 0:
        loc = loc + Vector((0, 0, -4.9 * fall * fall)) + nrm * 0.02 * fall
    tr.hide_render = False
    tr.scale = (r, r, r * (1.0 + 0.6 * slide))
    tr.rotation_mode = "QUATERNION"
    tr.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(dn) if fall <= 0 else Quaternion()
    tr.location = loc
    cam = E.cam.matrix_world.translation
    to_cam = (cam - loc).normalized()
    E.tear_glint2.location = loc + (to_cam * 0.7 + Vector((0, 0, 0.5))).normalized() * 0.12
    E.tear_glint2.data.energy = 0.08 * grow * (1.0 - gone)    # (out with the drop: no glow left on the cheek)


# ---- the blast
def blast(E, t, shot):
    """The flash (peak 4 frames, 800 -> 120), the shockwave ring, the debris (two sizes; never within 2.5 m of the
    lens)."""
    for d in E.debris:
        d["ob"].hide_render = True
    E.shock.hide_render = True
    E.flash.data.energy = 0.0
    E.flash_side.data.energy = 0.0
    c = E.null_c
    if shot == "S12":                                      # embers drifting up past their faces from the abyss
        mid = EDGE["S"].lerp(EDGE["N"], 0.5)
        for i, d in enumerate(E.debris[60:84]):
            ph = (i * 0.137) % 1.0
            u = ((t - T["s12"]) * 0.28 + ph) % 1.0
            ob = d["ob"]
            ob.hide_render = False
            ob.location = mid + Vector((-1.2 - 2.2 * ((i * 0.31) % 1.0), -1.5 + 3.0 * ((i * 0.53) % 1.0), -2.5 + 5.0 * u))
            k = 0.035 * math.sin(math.pi * u)
            ob.scale = (k, k, k)
            ob.rotation_euler = (t * 2.0 + i, t * 1.3, 0)
        return
    if T["s10"] <= t < T["s11"]:                           # the flash swelling from screen-right (Null's side)
        u = ss(T["s10"] + 0.2, FLASH, t)
        E.flash_side.location = POS["S"] + Vector((-6.0, -2.0, 2.0))
        E.flash_side.rotation_euler = (POS["S"] - E.flash_side.location).to_track_quat("-Z", "Y").to_euler()
        E.flash_side.data.energy = 3.0e3 * u ** 2.5
    if t < T["s11"]:
        return
    s = t - T["s11"]
    pk = 800.0 if s < 4 / FPS else lerp(800.0, 120.0, ss(4 / FPS, 0.6, s)) * math.exp(-max(0.0, s - 0.6) / 0.8)
    E.flash.location = c
    E.flash.data.energy = pk * 1.0e3 * math.exp(-max(0.0, s - 0.3) / 0.35)
    if s < 2.2:
        E.shock.hide_render = False
        R = 2.0 + 40.0 * (1 - math.exp(-s / 0.7))
        E.shock.location = c + Vector((0, 0, -2.0))
        E.shock.rotation_euler = (math.radians(8), math.radians(-6), 0)
        E.shock.scale = (R, R, R * 0.6)
        fade = 1 - ss(0.3, 2.2, s)                         # softens and dissipates as it grows
        E.shock_em.inputs[1].default_value = 7.0 * fade
        E.shock_amt.inputs[1].default_value = 0.7 * fade ** 0.7
    cam = E.cam.matrix_world.translation
    for d in E.debris:
        if s > d["die"]:
            continue
        ob = d["ob"]
        dist = d["speed"] * 1.6 * (1 - math.exp(-s / 1.6))
        p = c + d["dir"] * (3.0 + dist)
        p.z -= 0.4 * s * s
        if (p - cam).length < 2.5:
            continue
        ob.hide_render = False
        ob.location = p
        ob.rotation_euler = tuple(x * s for x in d["spin"])
        k = d["size"] * (1 - ss(d["die"] - 0.6, d["die"], s))
        ob.scale = (k, k, k)


# ------------------------------------------------------------------ cameras
def camera(E, t, shot):
    from movie_finale2 import set_cam
    from ep10_p2_omg import handheld
    import ep10_p6_fall as P6
    bpy.context.view_layer.update()
    P7 = E.P7
    S, N = E.S, E.N
    for o in getattr(E, "s3_hide", ()):                    # (hidden for shot 3 only)
        o.hide_render = shot == "S3"
    if not hasattr(E, "far_isle"):                         # the obby island across the chasm, as built
        E.far_isle = [(o, o.location.copy()) for o in bpy.context.scene.objects
                      if o.name.startswith("rbx_") and o.name != "rbx_bridge_reach" and o.parent is None
                      and (o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)).x < -5.0]
    for o, l0 in E.far_isle:                               # (the creator: in shot 12 it sat "1 m in front of their
        o.location = l0 + Vector((-7.0, 0, 0)) if shot == "S12" else l0      # noses": back to the chasm's width)
    hs = P6._head(S.face, S.holder)
    hn = P6._head(N.face)
    pa = E.patch_at
    nh = P7.null_head(E)
    name, t0, t1 = which(t)
    u = ss(t0, t1, t) if t1 < 1e8 else ss(t0, T["end"], t)
    look_ = {"shot": shot}
    E.sc.render.motion_blur_shutter = 0.3
    E.cam.data.clip_start = 0.05
    E.cam.data.dof.use_dof = True
    if shot == "S1":                                       # 35 mm medium: the Noob near, Steve, Patch at the right edge
        loc = S1_CAM + Vector((0.05 * u, 0, 0))
        y1, p1, r1 = handheld(t, 0.18)
        tgt = hs * 0.5 + hn * 0.25 + PATCH_S1 * 0.25 + Vector((0, 0, -0.3))
        set_cam(E, loc, tgt, 25, 1.8, (hs - loc).length, yaw=y1, pitch=p1)    # closer (the smirk reads), the far
                                                                                # trees and sky soft
        return look_
    if shot == "S2":                                       # 55 mm close on Steve, the beam's cyan on him
        loc = hs + Vector((-1.55, 0.75, 0.02))
        y1, p1, r1 = handheld(t, 0.12)
        set_cam(E, loc, hs + Vector((0, 0, -0.05)), 55, 2.0, None, yaw=y1, pitch=p1)
        return look_
    if shot == "S3":                                       # 32 mm low wide across the chasm at his torso, push 1.5 m
        base = Vector((OLD_S.x - 1.2, OLD_S.y + 1.6, OLD_S.z + 0.35))    # (locked: the camera of v1-v4)
        tgt = E.null_c + Vector((0, 0, 1.0))
        d = (tgt - base).normalized()
        loc = base + d * 1.5 * u
        set_cam(E, loc, tgt, 32, 11.0, (tgt - loc).length, yaw=handheld(t, 0.08)[0])
        if not hasattr(E, "s3_hide"):
            E.s3_hide = [o for o in bpy.context.scene.objects if o.name.startswith(("rbx_obby_", "rbx_tile_"))
                         and not o.hide_render and (o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
                                               - base).length < (21.0 if o.name.startswith("rbx_obby_") else 14.0)]
        for o in E.s3_hide:
            o.hide_render = True
        return look_
    if shot == "S4":                                       # 65 mm tight on Steve
        loc = hs + Vector((-1.85, 0.55, -0.04))
        y1, p1, r1 = handheld(t, 0.15 + 0.3 * ss(T["s4"] + 1.0, T["s4"] + 1.3, t))
        set_cam(E, loc, hs + Vector((0, 0, -0.06)), 65, 1.8, None, yaw=y1, pitch=p1)
        return look_
    if shot == "S5":                                       # the push: his head, then his eye, then through the pupil
        eye = P7.noob_eye(E)
        nrm = P7.noob_eye_normal(E)
        side = nrm.cross(Vector((0, 0, 1))).normalized()
        a = ss(T["s5"], T["s5"] + 1.5, t)
        b = ss(T["s5"] + 1.5, T["dive"], t)
        c_ = ss(T["dive"], T["dive"] + 0.5, t)
        dist = lerp(1.25, 0.32, a) - 0.25 * b - 0.068 * c_
        off = side * lerp(0.22, 0.0, a) + Vector((0, 0, lerp(0.05, 0.0, a)))
        loc = eye + nrm * max(0.004, dist) + off
        look = eye.lerp(hn, 0.55 * (1 - a))
        lens = lerp(50, 85, ss(T["s5"], T["dive"], t))
        E.cam.data.clip_start = 0.002
        fd = (eye - loc).length
        for ms in E.N.face.material_slots:                 # the eye's mirror razor-sharp as we fill the frame with it
            if ms.material and ms.material.use_nodes:
                for n in ms.material.node_tree.nodes:
                    if n.type == "BSDF_GLOSSY":
                        n.inputs["Roughness"].default_value = lerp(0.03, 0.0, b)
        set_cam(E, loc, look, lens, lerp(2.8, 11.0, a) + 21.0 * b, fd)
        E.cam.data.dof.use_dof = b < 0.35                  # filling the frame with the mirror: no depth of field (at
                                                           # macro range it smeared the reflection to a blur)
        look_["dark"] = 0.6 * ss(T["dive"] - 0.05, T["dive"] + 0.22, t)
        if t > T["dive"] - 0.6:
            E.sc.render.motion_blur_shutter = 0.06               # the push stays sharp (it smeared to a blur)
        return look_
    if shot in ("S5T", "S6", "S8"):
        p, look, lens = soul_cam(E, t, shot)
        roll = 3.0 * math.sin(t * 1.3) * (1 if shot != "S8" else 0.2)
        set_cam(E, p, look, lens, 8.0, 5.0, roll=roll)
        fwd = (look - p).normalized()
        E.soul_key.location = p + Vector((0.3, -0.2, 0.5)) + fwd * 0.4
        E.soul_under.location = p + Vector((0, 0, -0.9)) + fwd * 1.2
        if shot == "S8":                                   # how far into the tunnel (its glass walls darkened in finish)
            tun = 0.0
        elif t < T["back"]:
            tun = 1.0 - ss(T["s6"] + 0.3, T["s6"] + 1.6, t)
        else:
            tun = ss(T["back"] + 0.3, T["back"] + 1.0, t)
        look_["tun"] = tun
        return look_
    if shot == "S7":                                       # 65 mm on the Noob: out of his eye, settling; 3% creep
        eye = P7.noob_eye(E)
        nrm = P7.noob_eye_normal(E)
        side = nrm.cross(Vector((0, 0, 1))).normalized()
        out = ss(T["s7"] - 0.3, T["s7"] + 1.0, t)
        creep = ss(T["s7"] + 1.0, T["s8"], t)
        hc = hn + Vector((0, 0, -0.08))
        far = hc + nrm * 1.5 + side * 0.18 + Vector((0, 0, 0.42))
        near = eye + nrm * 0.4
        loc = near.lerp(far, out ** 0.7)
        loc = loc.lerp(hc, 0.03 * creep)
        look = eye.lerp(hc, out)
        E.cam.data.clip_start = 0.002
        E.sc.render.motion_blur_shutter = lerp(0.06, 0.3, out)
        set_cam(E, loc, look, lerp(85, 65, out), lerp(22.0, 2.2, out), (look - loc).length,
                yaw=handheld(t, 0.08)[0])
        E.key.location = hc + side * 1.5 + Vector((0.6, 0, 0.9))           # a warm side key on his face
        E.key.rotation_euler = (hc - E.key.location).to_track_quat("-Z", "Y").to_euler()
        return look_
    if shot == "S9":                                       # 32 mm low angle on his head, shake ramping
        loc = OLD_S + Vector((-1.2, 3.6, -0.6))                 # (locked: the camera of v1-v4)
        tgt = nh + Vector((0, 0, -2.2))
        amp = 0.2 + 1.4 * ss(T["s9"], T["s10"], t) ** 2
        y1, p1, r1 = handheld(t, amp)
        set_cam(E, loc, tgt, 28, 11.0, None, yaw=y1, pitch=p1, roll=r1)
        return look_
    if shot == "S10":                                      # 50 mm medium close on Steve and the Noob, the flash right
        mid = hs.lerp(hn, 0.5) + Vector((0, 0, 0.1))        # both of them, the flash coming from Null's side
        loc = mid + Vector((-4.3, -0.9, 0.15))
        y1, p1, r1 = handheld(t, 0.2 + 0.6 * ss(T["s10"] + 0.5, FLASH, t))
        set_cam(E, loc, mid + Vector((0, -0.2, -0.1)), 40, 2.8, None, yaw=y1, pitch=p1)
        look_["flash"] = 0.55 * ss(T["s10"] + 0.5, FLASH, t) ** 2 + 0.45 * ss(FLASH - 4 / FPS, FLASH, t)
        look_["flash_side"] = 1.0 - ss(FLASH - 4 / FPS, FLASH, t)
        return look_
    if shot == "S11":                                      # 24 mm sweeping wide of the islands
        c = Vector((-4.0, -24.0, 12.0))
        a = math.radians(lerp(-118, -96, u))
        loc = c + Vector((math.cos(a) * 46.0, math.sin(a) * 46.0, 9.0 - 2.0 * u))
        s = t - T["s11"]
        amp = 0.1 + 2.2 * math.exp(-(s / 0.35) ** 2)
        y1, p1, r1 = handheld(t, amp)
        set_cam(E, loc, c + Vector((0, 0, 2.0)), 24, 16.0, None, yaw=y1, pitch=p1, roll=r1)
        look_["flash"] = math.exp(-max(0.0, s) / 0.12) * 0.75 if s < 0.6 else 0.0
        return look_
    if shot == "S12":                                      # 35 mm rear 3/4 over them at the edge
        mid = hs.lerp(hn, 0.5)
        base = EDGE["S"].lerp(EDGE["N"], 0.5) + Vector((0.0, 0.0, 1.3))
        # high behind them, looking steeply down into the abyss (the reviewer: the far wall still filled the frame
        # "in front of their noses"): their backs, the planks' broken edge, and the drop
        loc = base + Vector((2.9, 0.0, 3.3)) + Vector((-0.4 * u, 0.0, 0.25 * u))
        look = base + Vector((-5.0, -0.3, -7.5))
        E.s12_cam = loc.copy()
        set_cam(E, loc, look, 28, 8.0, (base - loc).length, yaw=handheld(t, 0.12)[0])
        return look_
    # S13: 40 mm high angle tracking down on his head sinking into the fog
    hc = E.X.head.matrix_world.translation.copy()
    hold = T["null_survive_end"] + 0.1                    # down with him (above, over the chasm) for his words, then
    if t > hold:                                           # the lens stops and he falls away into the mist
        head_fall(E, hold)
        bpy.context.view_layer.update()
        hp = E.X.head.matrix_world.translation.copy()
        head_fall(E, t)
        bpy.context.view_layer.update()
    else:
        hp = hc
    d = 24.0 + 1.5 * (min(t, hold) - T["s13"])
    loc = Vector((hp.x - 0.4, hp.y + 0.45 * d, hp.z + 0.9 * d))
    hm = E.X.head.matrix_world
    look = hm @ (sum((Vector(c) for c in E.X.head.bound_box), Vector()) / 8)
    set_cam(E, loc, look, 40, 16.0, None, yaw=handheld(t, 0.05)[0])
    # gone, then a 0.7 s hold (the creator). The mist swallows him at sink ~0.75, so the ramp runs to end-0.35: he
    # vanishes ~0.7 s before the end (v5's first render ramped to end-0.7 and left 1.2 s of empty purple)
    look_["sink"] = ss(T["null_survive_end"] + 0.2, T["end"] - 0.35, t)
    E.cam.data.clip_end = 5000
    return look_


# ------------------------------------------------------------------ the look
def smooth_mist(path):
    """A 5x5 median then a 3x3 box on the 16-bit mist pass (numpy only), written back in place."""
    from numpy.lib.stride_tricks import sliding_window_view
    from PIL import Image
    im = Image.open(path)
    d = np.asarray(im, dtype=np.float32)
    if d.ndim == 3:
        d = d[..., 0]
    p = np.pad(d, 2, mode="edge")
    med = np.median(sliding_window_view(p, (5, 5)).reshape(d.shape[0], d.shape[1], 25), axis=2)
    box = med
    hi = 65535.0 if d.max() > 255 else 255.0
    out = np.clip(box, 0, hi)
    if hi > 255:
        Image.fromarray(out.astype(np.uint16)).save(path)
    else:
        Image.fromarray(out.astype(np.uint8)).save(path)


def finish(E, path, mist_path, look, t):
    import numpy as np
    from PIL import Image
    shot = look.get("shot")
    P7, P9 = E.P7, E.P9
    if os.environ.get("F3_RAW"):                           # debugging: the render as it came out
        return
    if shot == "S5T" and mist_path and os.path.exists(mist_path):
        os.remove(mist_path)                              # the tunnel: depth through glass means nothing (no fog)
    if mist_path and os.path.exists(mist_path):           # the mist pass isn't denoised: through glass it is salt and
        smooth_mist(mist_path)                            # pepper, and the fog/haze grade printed it onto the frame
        if shot not in INSIDE and shot not in ("S11", "S13"):   # nor is it blurred by the depth of field: on the close-ups
            from PIL import ImageFilter                    # the haze printed the leaves' sharp outlines over the soft
            mi = Image.open(mist_path)                     # background ("jagged lilac cutouts"): blur it to match
            mode = mi.mode
            md = np.asarray(mi, np.float32)
            if md.ndim == 3:
                md = md[..., 0]
            sc_ = 257.0 if md.max() > 255 else 1.0
            # the sky gets the far air's haze too: grade.haze leaves depth > 0.995 unhazed, a hard step from hazed
            # (pale) far leaves to raw (deep violet) sky; every gap in the canopy printed as a flat cut-out polygon
            # (the reviewer on v6: S1, S2, S4, S10, S12's far island). Kept just under the step, the haze runs on
            # into the sky with no edge. (Only the shots named: the locked beats keep v6's finish exactly.)
            if shot in ("S1", "S2", "S4", "S10", "S12"):
                md = np.minimum(md, 0.985 * (65535.0 if sc_ > 1 else 255.0))
            im8 = Image.fromarray(np.clip(md / sc_, 0, 255).astype(np.uint8), "L")
            if shot in ("S2", "S4", "S7", "S10"):
                im8 = im8.filter(ImageFilter.GaussianBlur(max(3, im8.size[0] // 45)))
            else:                                          # wides: the nearest depth spread first (a plain blur haloed
                im8 = im8.filter(ImageFilter.MinFilter(5))     # the figures in haze), then a soft edge like the lens's
                im8 = im8.filter(ImageFilter.GaussianBlur(max(2, im8.size[0] // (60 if shot == "S1" else 240))))
            out_ = np.asarray(im8, np.float32) * sc_
            if shot not in ("S1", "S2", "S4", "S7", "S10", "S12"):    # the other wides as v6: their sky stays sky
                sky0 = md / (65535.0 if sc_ > 1 else 255.0) > 0.995
                out_ = np.where(sky0, md, out_)
            Image.fromarray(out_.astype(np.uint16 if sc_ > 1 else np.uint8)).save(mist_path)
    if shot in INSIDE:
        if mist_path and os.path.exists(mist_path):          # _finish_soul reads 8-bit: a 16-bit pass clipped to
            mi = Image.open(mist_path)                       # white made every wall 'far' (75% fog) and its noisy
            md = np.asarray(mi, np.float32)                  # near edge sparkle (the tunnel's salt and pepper)
            if md.ndim == 3:
                md = md[..., 0]
            if md.max() > 255:
                md = md / 257.0
            Image.fromarray(np.clip(md, 0, 255).astype(np.uint8), "L").save(mist_path)
        P7._finish_soul(path, mist_path)
    elif shot in ("S11", "S13"):
        import grade as G
        import assemble
        im = Image.open(path).convert("RGB")
        if os.path.exists(mist_path):
            im = G.haze(im, mist_path, None, {"L": 260, "start": 60, "max": 0.12})
        assemble.W, assemble.H = im.size
        assemble.grade(im, {"saturation": 1.15, "glow": 0.5, "threshold": 0.72, "tint": [1.0, 0.97, 1.03]}, 0, 0, None)
        im.save(path)
    else:                                                  # 2/5 v2's island finish: haze and grade, no vignette (the
        from movie_finale2 import grade_finish, ISLAND_HAZE, ISLAND_GRADE    # creator, 2026-12-18), saturation 1.0
        hz = ISLAND_HAZE                                                     # (no salmon-red wash on Steve)
        if shot == "S12":                                  # the far cliff across the chasm: violet air between, so
            hz = {"L": 22, "start": 7, "max": 0.6, "haze_storm": True}      # it reads far, not "1 m in front"
        grade_finish(path, mist_path, hz, ISLAND_GRADE)
    im = Image.open(path).convert("RGB")
    a = np.asarray(im, np.float32) / 255.0
    if shot == "S5T":                                      # the tunnel: dark glossy walls rushing past, light ahead
        h_, w_ = a.shape[:2]
        yy, xx = np.mgrid[0:h_, 0:w_]
        r = np.hypot((xx - w_ / 2) / (w_ / 2), (yy - h_ / 2) / (h_ / 2))
        a = a * (0.85 * (1 - 0.55 * np.clip(r - 0.15, 0, 1)))[..., None]
    if look.get("tun"):                                    # a dark cube tunnel: its glass walls down, a soft knee
        k = look["tun"]
        a = a * (1 - 0.15 * k)                             # (0.5 while the walls were mirroring lamps white)
        a = np.where(a > 0.45, 0.45 + (a - 0.45) * (1 - 0.6 * k), a)
    if look.get("sink"):                                   # his eyes dim, the head into the purple-black mist
        k = look["sink"]
        h_, w_ = a.shape[:2]
        bg = a[:max(2, h_ // 12)].reshape(-1, 3).mean(0)   # the mist's own colour (the frame's top band)
        a = a * (1 - k) + bg[None, None, :] * k
    if look.get("dark"):                                   # through the pupil: into the dark
        a = a * (1 - 0.9 * look["dark"])
    if shot == "S10":                                      # Steve hot pink here (the reviewer: cheek 136/70/88 against
        mx = a.max(axis=2)                                 # 93/57/67 at 2/5's end; the creator: no salmon-red wash):
        mn = a.min(axis=2)                                 # pink-magenta pulled toward 2/5's tone (hue 300-360 only:
        r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]       # the sky's violet and the Noob are left alone)
        pink = (r_ >= b_) & (b_ > g_) & (mx - mn > 0.08)
        hue_k = np.clip((b_ - g_) / np.maximum(mx - mn, 1e-4), 0, 1)       # 0 at red, 1 at magenta
        k = np.where(pink, 0.45 * (1 - 0.5 * hue_k), 0.0)[..., None]
        grey = a.mean(axis=2, keepdims=True)
        tan = np.stack([r_ * 0.9, g_ * 0.9 + (r_ - g_) * 0.18, g_ * 0.92], axis=2)
        a = a * (1 - k) + (0.5 * tan + 0.5 * grey * np.array([1.05, 0.9, 0.82], np.float32)) * k
    if look.get("flash"):
        f = look["flash"]
        if look.get("flash_side"):                         # swelling from screen right (where Null is)
            xr = np.linspace(0.0, 1.0, a.shape[1], dtype=np.float32)[None, :, None]
            side = look["flash_side"]
            f = f * ((1 - side) + side * np.clip(0.15 + 1.1 * xr ** 1.6, 0, 1))
        a = a + (np.array([1.0, 0.93, 1.0], np.float32) - a) * 0.92 * f
    if shot == "S9":                                       # the error: torn lines on his meltdown (stepped)
        err = ss(T["s9"] + 1.0, T["s10"], t)
        h, w = a.shape[:2]
        rnd = np.random.default_rng(int(t * 12))
        if T["s9"] + 1.0 <= t < T["s9"] + 2.0 or err > 0.6:
            for _ in range(int(3 + 8 * err)):
                y0 = int(rnd.integers(0, h - 12))
                hh = int(rnd.integers(3, 12))
                a[y0:y0 + hh] = np.roll(a[y0:y0 + hh], int(rnd.integers(-40, 40) * err * w / 640), 1)
    if shot in INSIDE:                                     # P7's soul finish darkens the edges by half: give back all but
        h_, w_ = a.shape[:2]                               # a light edge (the creator: no heavy black vignette)
        yy, xx = np.mgrid[0:h_, 0:w_]
        r = np.hypot((xx - w_ / 2) / (w_ / 2), (yy - h_ / 2) / (h_ / 2))
        v = 1 - 0.5 * np.clip((r - 0.45) / 0.7, 0, 1) ** 1.3
        a = a / v[..., None] * (1 - 0.12 * np.clip((r - 0.6) / 0.7, 0, 1) ** 1.5)[..., None]
    # dither (the creator: no banding rings in the dark purple void): a triangular +-1.5/255 grain before 8 bits
    rnd_d = np.random.default_rng(int(t * FPS) + 7)
    a = a + (rnd_d.random(a.shape[:2] + (1,), np.float32) - rnd_d.random(a.shape[:2] + (1,), np.float32)) * (1.5 / 255)
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path)


# ------------------------------------------------------------------ main
def align(tl):
    b = tl.get("beats", {})
    m = {"s1_a": "s1", "s2": "s2", "s3": "s3", "s4": "s4", "s5_dive": "dive", "s6": "s6", "s6_back": "back",
         "s7": "s7", "s8": "s8", "s9": "s9", "s10": "s10", "s11": "s11", "s12": "s12", "s13": "s13"}
    for k, v in m.items():
        if k in b:
            T[v] = b[k][0]
    for ln in tl.get("lines", []):
        n = ln["name"]
        if n in ("patch_look", "steve_you", "steve_left", "noob_never", "noob_sorry", "null_survive"):
            T[n] = ln["start"]
            T[n + "_end"] = ln["end"]
    T["s5"] = T["s4"] + 2.5
    if b:
        T["end"] = tl["length"]
        T["length"] = tl["length"] + 0.4
    global FLASH
    FLASH = T["s10"] + 1.3                                 # the flash's peak: the dead silence at s10+1.3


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
    E.null_c = NULL_ROOT + Vector((0, 0, 9.0))
    E.patch_at = POS["P"]
    if os.path.exists(a.voice):
        from ep09_new import _lipsync
        E.mouth = _lipsync(tl, a.voice)
        noob_visemes(E)
    sc = E.sc
    out = os.path.abspath(a.out_dir)
    os.makedirs(out, exist_ok=True)
    mist_dir = os.path.join(out, "_mist")
    os.makedirs(mist_dir, exist_ok=True)
    of = sc.compositing_node_group.nodes[sc["mist_node"]]
    of.directory = mist_dir + os.sep
    of.file_name = "m"
    state = {"shot": None}

    def handler(scene, depsgraph=None):
        apply(E, (scene.frame_current + scene.frame_subframe - 1) / FPS, state["shot"])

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
    from PIL import Image
    for f in frames:
        dst = os.path.join(out, f"{f:04d}.png")
        if os.path.exists(dst) and not a.times:
            continue
        t = (f - 1) / FPS
        ls = [(s_, w_) for s_, w_ in layers(t) if w_ >= 0.003]
        parts = []
        for shot, wgt in ls:
            state["shot"] = shot
            sc.frame_set(f)
            look = dict(apply(E, t, shot))
            p = dst if len(ls) == 1 else dst[:-4] + f"_{shot}.png"
            sc.render.filepath = p
            bpy.ops.render.render(write_still=True)
            cand = sorted((os.path.join(mist_dir, x) for x in os.listdir(mist_dir)), key=os.path.getmtime)
            finish(E, p, cand[-1] if cand else "", look, t)
            for x in cand:
                if os.path.exists(x):
                    os.remove(x)
            parts.append((p, wgt))
        state["shot"] = None
        if len(parts) > 1:
            acc = None
            for p, wgt in parts:
                a_ = np.asarray(Image.open(p).convert("RGB"), np.float32)
                acc = a_ * wgt if acc is None else acc + a_ * wgt
                os.remove(p)
            Image.fromarray(np.clip(acc, 0, 255).astype(np.uint8)).save(dst)
        print("FRAME", f, which(t)[0], flush=True)


if __name__ == "__main__":
    main()
