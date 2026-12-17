"""The movie, chapter 6 v3 ("The World Started Deleting Itself"), in the new look and in 16:9.

v3 (the creator on v2, 2026-12-12: "look at ep 1 v10 ... cinematic dynamics and shots"; v2's movie_ep06_v2.py kept):
shot after Episode 1 v10 (story/movie/ep06_v3_plan.md): 23 shots, each beat its own lens and move (low hero push-ins,
a pan with the pickaxe, an over-the-shoulder, a whip-pan, face close-ups at f/2.8-4 focused on the eyes, a shake burst
on every impact); Ep5's portal erased with the dragon (the black the only backdrop); the void one clean shape (a
quarter of the floating squares, faint veins); the surge played with Steve lunging to grab the Noob, both braced.

v2 (the creator's notes, 2026-12-11; v1's movie_ep06.py kept as it was): built on Episode 5 v2 (its last instant:
the solid dark dragon over the grey pad, the matte Noob by the open door, Steve with his pickaxe, Patch by the Noob,
REALITY 71%). The void's edge erases Ep5's door first (the same rule), then the dragon. A real 3D void boundary
(a crackling magenta-checker edge, a crumbling skin of voxels, veins, depth, its silhouette rim, violet spill), one
narrow checker band for every erase, a stone-brick wall, the TNT dissolving as it flashes white, Patch staged in open
air (3/4 to the camera, a translucent wireframe scan cone), poses whose necks never break (the body turns), the
pickaxe kept clear of Steve's head, the hammer in the Noob's fist the whole chapter, the static ripple in the black,
a smooth Fresnel warp blooming into cyan-white. The assembly is clean (no watermark, captions or vignette; the crisp
REALITY bar).

The creator's rewritten blueprint (2026-11-27, story/movie/ep06_shots.md). It picks up Episode 5's last instant (the
Noob on the blue terrace, scared, the hammer in his fist; Steve on the grey pad; Patch by the Noob; the dragon sealed
in crystal over the pad; the door open at the terrace's edge; REALITY 71%). An unseen Void Wall (no Null on screen)
rolls in from the east, beyond where Ep5's checkpoint stones vanished: a pitch-black hole in reality with a jagged,
crackling magenta-checker edge; its crest curls over the sky and erases the dragon tail to head. Steve's pickaxe,
the Noob's stone wall and the TNT are erased in turn (Ep5's one erase rule). Patch scans the edge ("it's
correcting"). The Noob's "...Hi?" into the black; the black answers in his own voice (a static ripple, no body, no
face). The wall surges over the grey pad and bites the terrace's corner; Patch warps them out in a cyan flash.
Sound and timing: episodes/movie_ep06_deleting_itself.json (movie/ep06).

    python src/lookdev/movie_ep06_v3.py TIMELINE VOICE TEX_DIR ASSETS OUT_DIR [--times 1.0,5.0] [--res 720]
"""
import argparse
import json
import math
import os
import random
import sys

import bpy
import bmesh
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import movie_ep00 as M                                                # noqa: E402
import movie_ep02 as E2                                               # noqa: E402
import movie_ep03 as E3                                               # noqa: E402
import movie_ep05_v2 as E5                                            # noqa: E402
from ep10_entrance import FPS, lerp, ss                              # noqa: E402

B = M.B
_yaw, _wrap, _clamp, _cr = E2._yaw, E2._wrap, E2._clamp, E2._cr
life = E2.life
_face_to, _look, _run = E3._face_to, E3._look, E3._run
EP5_TL = os.path.join(HERE, "..", "..", "movie", "ep05_v2", "timeline.json")
FAR = (0, 0, -300)

# ------------------------------------------------------------------ the place (metres, z up; the cameras look north)
N0 = Vector((-6.3, -0.5, 0.0))           # the Noob at Ep5 v2's end (on the terrace, by the ring)
S0 = Vector((-2.35, -1.2, 0.0))          # Steve at Ep5's end (the grey pad)
P0 = Vector((-6.2, -0.9, 2.57))          # Patch at Ep5 v2's end
N_EDGE = Vector((-4.6, -0.6, 0.0))       # the Noob at the terrace's east edge, facing the void
N_BACK = Vector((-5.7, -0.15, 0.0))      # where he stumbles back to at the surge (1.9 m from Steve)
S_T = Vector((-7.4, -1.6, 0.0))          # Steve on the terrace, west of the Noob (side by side for the cameras, never
S_WAY = Vector((-4.2, -2.15, 0.0))       # behind him): he backs off the pad round the Noob's front, well clear of him
P_NEAR = Vector((-6.0, -2.7, 2.85))      # Patch out in front of the Noob and above him (before Steve comes over)
P_SCAN = Vector((-3.0, -3.4, 2.9))       # Patch over the gap, out in front, scanning the void's edge (3/4 to the camera)
P_BACK = Vector((-5.0, -3.4, 2.95))      # after the scan: in front of them and above, clear of both
P_WARP = Vector((-6.1, -0.95, 3.15))      # between them and above their heads for the warp (open air)
S_GRAB = Vector((-6.5, -0.65, 0.0))       # v3: the surge: Steve lunges to the Noob, a hand on his shoulder
BARRIER_C = Vector((2.55, -0.1, 1.5))    # the Noob's stone wall: on the grey pad's east edge (the edge facing the void)
BARRIER_S = (0.6, 4.6, 3.0)
DRAGON_C = Vector((-1.0, 0.8, 7.97))     # the dragon over the grey pad (measured in prepare)


def b(name, i=0):
    return B[name][i]


# ------------------------------------------------------------------ the Void Wall's motion (time only)
def void_x(t):
    """The wall's foot (x of its face at y = 0): 8 m off the grey pad's east edge (x 3) at the start, drifting in; it
    lurches into the Noob's stone wall (x 2.9) on the glide and holds there, creeping; it surges over the grey pad at
    the end."""
    x = lerp(11.0, 8.6, ss(0.0, b("glide"), t))
    x = lerp(x, 3.05, ss(b("glide"), b("glide", 1), t))
    x = lerp(x, 2.55, ss(b("glide", 1), b("surge"), t))
    x = lerp(x, -3.2, ss(b("surge"), b("surge") + 0.6, t))
    return x


def void_top(t):
    """The height where the face turns into the crest: it rises out of the haze as it rolls in."""
    return lerp(-25.0, 13.0, ss(b("void_in") - 0.2, b("void_in", 1) + 0.2, t))


def void_reach(t):
    """How far the crest curls west over the sky from the face: out to the dragon, then held over the arena."""
    x0 = void_x(t)
    r = lerp(0.0, 6.0, ss(b("void_in") + 0.6, b("void_in", 1), t))
    r = lerp(r, x0 - 1.5, ss(b("void_in", 1) - 0.3, b("dragon_gone") + 0.35, t))   # its edge reaches the dragon
    r = lerp(r, max(2.0, x0 - 5.0), ss(b("dragon_gone", 1) - 0.2, b("noob_delete", 1), t))   # pulls back: overcast
    r = lerp(r, max(r, x0 + 1.5), ss(b("bank"), b("hush"), t))    # by the "...Hi?" the sky is almost gone
    return r


def void_droop(t):
    """The crest's tip dips to touch the dragon, then lifts back."""
    return 1.5 + 7.5 * ss(b("void_in", 1) - 0.3, b("dragon_gone") + 0.35, t) * (1 - ss(b("dragon_gone", 1) - 0.2, b("noob_delete", 1), t))


def void_bulge(y, t):
    """The surge's tongue: the wall bites further in at the terrace's front corner."""
    k = ss(b("surge") + 0.1, b("surge") + 0.7, t)
    return 1.0 * k * math.exp(-((y + 2.6) / 1.5) ** 2)


def _hash(*a):
    h = 0
    for v in a:
        h = (h * 1000003 + int(v) * 7919 + 12345) & 0xFFFFFFFF
    return ((h * 2654435761) & 0xFFFFFFFF) / 4294967295.0


# ------------------------------------------------------------------ the build
def build(tl, tex_dir, assets, res, samples):
    t5 = json.load(open(EP5_TL))
    E = E5.build(t5, tex_dir, assets, res, samples)               # Episode 5's world, rigs and props
    E.B6 = {k: tuple(v) for k, v in tl["beats"].items()}
    E.T5 = t5["length"]
    _void(E)
    _debris(E)
    _ripple(E)
    _void_light(E)
    _barrier(E, assets)
    _tnt(E, assets)
    _sparks(E)
    _warp6(E)
    L = bpy.data.lights.new("pick_light", "POINT")
    L.energy, L.color, L.shadow_soft_size = 60.0, (1.0, 0.92, 0.85), 0.3
    E.pick_light = bpy.data.objects.new("pick_light", L)
    E.sc.collection.objects.link(E.pick_light)
    E.pick_light.location = FAR
    _flash_colour(E)
    _edge_voxels(E)
    _scan_cone(E)
    _hide_ep5_leftovers(E)
    E.erasable = {}
    E.prepped6 = False
    return E


# ------------------------------------------------------------------ v2 (the creator's notes, 2026-12-11)
def _clean_noob_head(E):
    """The Noob's head (and the face plate's skin) in a clean solid matte Roblox yellow: no pixel noise (the creator:
    "Strip the pixelated light/dark yellow checkerboard noise off Noob's head ... Shade Smooth + Weighted Normal")."""
    from noob import YELLOW, _lin
    col = (*_lin(YELLOW), 1)
    for ob in (E.N.head_mesh,):
        for s in ob.material_slots:
            m = s.material
            if m is None:
                continue
            m = m.copy()
            m.name = m.name + "_matte"
            nt = m.node_tree
            bs = next(n_ for n_ in nt.nodes if n_.type == "BSDF_PRINCIPLED")
            for ln in list(bs.inputs["Base Color"].links):
                nt.links.remove(ln)
            bs.inputs["Base Color"].default_value = col
            bs.inputs["Roughness"].default_value = 0.62
            if "Coat Weight" in bs.inputs:
                bs.inputs["Coat Weight"].default_value = 0.0
            s.link = "OBJECT"
            s.material = m
        for p in ob.data.polygons:
            p.use_smooth = True
        if not any(md.type == "WEIGHTED_NORMAL" for md in ob.modifiers):
            wn = ob.modifiers.new("weighted_normal", "WEIGHTED_NORMAL")
            wn.keep_sharp = True
    for m in bpy.data.materials:                                   # the face plate's 8x8 skin: one flat yellow
        if m.name.startswith(E.N.face.name) or m in [s.material for s in E.N.face.material_slots]:
            for n_ in (m.node_tree.nodes if m.node_tree else []):
                if n_.type == "TEX_IMAGE" and n_.image and n_.image.name.endswith("_skin"):
                    img = n_.image
                    img.pixels = ([c / 255 for c in YELLOW] + [1.0]) * (img.size[0] * img.size[1])


def _hammer_v2(E):
    """The BTools hammer 30% smaller, its parts bevelled with a little detail (a grip wrap, a ridge on the head),
    held in the fist through the whole chapter (it never drops: nothing left on the platform)."""
    for ob in E.ham_parts:
        for md in ob.modifiers:
            if md.type == "BEVEL":
                md.width, md.segments = 0.07, 3
                md.limit_method = "ANGLE"
    grip = next(o for o in E.ham_parts if o.name.startswith("hammer_grip"))
    dark = grip.data.materials[0]
    head = next(o for o in E.ham_parts if o.name.startswith("hammer_head"))
    extra = []
    for k in range(4):                                             # the grip wrap: four thin dark rings
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"hammer_wrap_{k}"
        ob.scale = (0.38, 0.07, 0.38)
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments = 0.03, 2
        ob.data.materials.append(dark)
        ob.parent = E.ham
        ob.location = (0, -0.25 - 0.22 * k, 0)
        extra.append(ob)
    for sx in (-1, 1):                                             # the head's face plates (a stepped ridge)
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"hammer_face_{sx}"
        ob.scale = (0.5, 0.6, 0.1)
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments = 0.03, 2
        ob.data.materials.append(head.data.materials[0])
        ob.parent = E.ham
        ob.location = (0, -2.15, sx * 0.71)
        extra.append(ob)
    E.ham_parts = list(E.ham_parts) + extra
    E.ham_k = 0.7


def _hide_ep5_leftovers(E):
    """Ep5's freestanding door is not in this chapter (the creator, 2026-12-11: "Delete both stray Episode 5 props
    completely"). Hidden from the first frame, every frame (Ep5's frame code re-places it)."""
    E.ep5_hide = []
    th = getattr(E, "things", {}).get("door")
    if th is not None:
        E.ep5_hide += [th.root] + list(th.meshes)
    if hasattr(E, "door_hinge"):
        E.ep5_hide.append(E.door_hinge)


PORTAL_ERASE = (0.2, 1.0)                 # v3: Ep5's portal erased with the dragon: (after dragon_gone, seconds)
DOOR_ERASE = ("void_in", 1.1, 0.8)        # the void's edge erases Ep5's door first: (beat, offset, seconds)


def _hide_leftovers(E, t=0.0):
    th = getattr(E, "things", {}).get("door")
    if th is not None:                                             # the same rule as Ep5 (its own erase material)
        t0 = b(DOOR_ERASE[0]) + DOOR_ERASE[1]
        dur = DOOR_ERASE[2]
        if t >= t0 + dur:
            th.root.location = FAR
        elif t >= t0:
            lo, hi = th.box
            band = 0.45
            f = lerp(hi.z + band + 0.2, lo.z - 0.2, ss(0.0, 1.0, (t - t0) / dur))
            E5._set_erase(th.meshes, f - band, f, -999.0)
    for sh in getattr(E, "shells", []):                            # no crystal glass: the dragon in its dark scales
        sh.hide_render = True
    for nm in ("shell_far",):
        ob = getattr(E, nm, None)
        if ob is not None and hasattr(ob, "hide_render"):
            ob.hide_render = True


def _scan_cone(E):
    """Patch's scan: a subtle translucent cyan cone with a fine wireframe (no opaque stripes)."""
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=1.0, radius2=0.02, depth=1.0, end_fill_type="NOTHING")
    ob = bpy.context.active_object
    ob.name = "scan_cone6"
    m = bpy.data.materials.new("scan_cone6")
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    N, L = nt.nodes.new, nt.links.new
    wf = N("ShaderNodeWireframe")
    wf.use_pixel_size = True
    wf.inputs["Size"].default_value = 1.2
    lw = N("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.4
    fac = N("ShaderNodeMath")
    fac.operation = "MULTIPLY_ADD"                                 # a faint fill, brighter wire lines
    L(wf.outputs["Fac"], fac.inputs[0])
    fac.inputs[1].default_value = 0.32
    fac.inputs[2].default_value = 0.025
    fr = N("ShaderNodeMath")
    fr.operation = "ADD"
    L(fac.outputs[0], fr.inputs[0])
    fr2 = N("ShaderNodeMath")
    fr2.operation = "MULTIPLY"
    L(lw.outputs["Facing"], fr2.inputs[0])
    fr2.inputs[1].default_value = 0.06
    L(fr2.outputs[0], fr.inputs[1])
    op = N("ShaderNodeValue")
    op.outputs[0].default_value = 0.0
    k = N("ShaderNodeMath")
    k.operation = "MULTIPLY"
    L(fr.outputs[0], k.inputs[0])
    L(op.outputs[0], k.inputs[1])
    em = N("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.25, 0.95, 1.0, 1)
    em.inputs["Strength"].default_value = 2.2
    tr = N("ShaderNodeBsdfTransparent")
    mx = N("ShaderNodeMixShader")
    L(k.outputs[0], mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1])
    L(em.outputs[0], mx.inputs[2])
    out = N("ShaderNodeOutputMaterial")
    L(mx.outputs[0], out.inputs["Surface"])
    ob.data.materials.append(m)
    ob.visible_shadow = False
    for k_ in ("visible_diffuse", "visible_glossy"):
        setattr(ob, k_, False)
    ob.location = FAR
    E.cone6 = ob
    E.cone6_op = op.outputs[0]


def _edge_voxels(E):
    """The Void Wall's leading edge: a crumbling skin of glowing magenta-and-black checker voxels clinging to its face
    at the arena's height, flickering in and out (the boundary where the world is being turned into nothing)."""
    m = bpy.data.materials.get("void_debris")
    E.edge_vox = []
    r = random.Random(23)
    for k in range(70):                                         # v3: a sparse crumble on the edge, not a wall of squares
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"void_edge_{k}"
        ob.data.materials.append(m)
        ob.visible_shadow = False
        for k_ in ("visible_diffuse", "visible_glossy", "visible_transmission"):
            setattr(ob, k_, False)
        ob.location = FAR
        z_ = -1.5 + 8.0 * r.random() ** 1.8                       # thickest near the arena's height
        E.edge_vox.append((ob, r.uniform(-14, 14), z_, r.uniform(0.12, 0.4), r.random(), r.random()))


def edge_voxels(E, t):
    if t < b("void_in") + 0.3:
        for ob, *_ in E.edge_vox:
            ob.location = FAR
        return
    step = int(t * FPS) // 2
    grow = ss(b("void_in") + 0.3, b("void_in", 1), t)
    for k, (ob, y, z, s, ph, sd) in enumerate(E.edge_vox):
        on = _hash(k, step // (2 + int(sd * 4))) > 0.5
        if not on or _hash(k * 5, 3) > grow:
            ob.location = FAR
            continue
        d = 0.15 + 0.6 * _hash(k * 13, step // 3)                 # standing proud of the face, ragged
        p = face_edge(E, t, y, z) + Vector((-d, 0, 0))
        cl = getattr(E, "cam_loc_now", None)
        if cl is not None and (p - cl).length < 3.0:                # none blurred huge across the lens
            ob.location = FAR
            continue
        sz = s * (0.6 + 0.6 * _hash(k * 7, step // 2))
        ob.location = p
        ob.scale = (sz, sz, sz)
        ob.rotation_euler = (0, 0, 0) if sd < 0.7 else (t * 1.5 + k, t + k * 0.3, k)


def _use(E, which):
    B.clear()
    B.update(E.B6 if which == 6 else E.B5)


# -------- the wall
NU, NV = 96, 64                           # columns along y, rows up the profile
Y0, Y1 = -26.0, 30.0
WRAP = 0.02                               # the face curves round the arena at both ends (its edges never show)


def _void_mat():
    """The Void Rift: a hole in reality, not a flat black card (the creator, 2026-12-11: "an actual 3D encroaching
    Void Boundary with a jagged, crackling magenta-and-checkerboard leading edge"). Near-black violet depth with a
    faint receding grid in it; magenta crackle veins that crawl and flicker in patches; a glowing checker rim wherever
    its edge turns away from us (the silhouette: the jagged outline reads against the sky); the crest's torn tip; and
    the static ripple of the void's "...Hi?" deep in the black (rings of static from one point, only on the word).
    Returns (material, time socket, ripple amount socket, ripple centre socket)."""
    m = bpy.data.materials.new("void_wall")
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    N, L = nt.nodes.new, nt.links.new

    def math_(op, a, b_=None, c=None):
        n_ = N("ShaderNodeMath")
        n_.operation = op
        for i, v in enumerate((a, b_, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n_.inputs[i].default_value = v
            else:
                L(v, n_.inputs[i])
        return n_.outputs[0]

    def col_mul(colour, fac):                                  # an RGB colour times a scalar
        n_ = N("ShaderNodeVectorMath")
        n_.operation = "SCALE"
        n_.inputs[0].default_value = colour
        L(fac, n_.inputs["Scale"])
        return n_.outputs[0]

    def vadd(a, b_):
        n_ = N("ShaderNodeVectorMath")
        n_.operation = "ADD"
        L(a, n_.inputs[0])
        L(b_, n_.inputs[1])
        return n_.outputs[0]

    tval = N("ShaderNodeValue")
    tval.outputs[0].default_value = 0.0
    T = tval.outputs[0]
    rip = N("ShaderNodeValue")
    rip.outputs[0].default_value = 0.0
    ripc = N("ShaderNodeCombineXYZ")
    uv = N("ShaderNodeUVMap")
    sep = N("ShaderNodeSeparateXYZ")
    L(uv.outputs["UV"], sep.inputs[0])
    geo = N("ShaderNodeNewGeometry")
    P = geo.outputs["Position"]
    pz = N("ShaderNodeSeparateXYZ")
    L(P, pz.inputs[0])
    # 1. the depth: near black, violet; a faint grid of lines 1.5 m apart, fading in noisy patches
    grid = []
    for comp in ("Y", "Z"):
        fr = math_("FRACT", math_("DIVIDE", pz.outputs[comp], 1.5))
        ln_ = math_("LESS_THAN", math_("ABSOLUTE", math_("SUBTRACT", fr, 0.5)), 0.03)
        grid.append(ln_)
    gl = math_("MAXIMUM", grid[0], grid[1])
    nz = N("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 0.18
    L(P, nz.inputs["Vector"])
    L(math_("MULTIPLY", T, 0.15), nz.inputs["W"])
    gfade = math_("MULTIPLY", gl, math_("MULTIPLY", math_("SUBTRACT", nz.outputs["Fac"], 0.45), 0.25))
    colour = vadd(N("ShaderNodeCombineXYZ").outputs[0], col_mul((0.45, 0.12, 0.9), math_("MAXIMUM", gfade, 0.0)))
    base = N("ShaderNodeCombineXYZ")
    base.inputs[0].default_value, base.inputs[1].default_value, base.inputs[2].default_value = 0.004, 0.0, 0.010
    colour = vadd(colour, base.outputs[0])
    # 2. crackle: thin veins (Voronoi edges) crawling with time, only in flickering patches
    vo = N("ShaderNodeTexVoronoi")
    vo.voronoi_dimensions = "4D"
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 0.8
    L(P, vo.inputs["Vector"])
    L(math_("MULTIPLY", T, 0.8), vo.inputs["W"])
    vein = math_("SUBTRACT", 1.0, math_("DIVIDE", math_("MINIMUM", vo.outputs["Distance"], 0.05), 0.05))
    vein = math_("POWER", vein, 3.0)
    nz2 = N("ShaderNodeTexNoise")
    nz2.noise_dimensions = "4D"
    nz2.inputs["Scale"].default_value = 0.35
    L(P, nz2.inputs["Vector"])
    L(math_("MULTIPLY", T, 1.7), nz2.inputs["W"])
    patch_ = math_("MULTIPLY", math_("SUBTRACT", nz2.outputs["Fac"], 0.58), 8.0)
    patch_ = math_("MINIMUM", math_("MAXIMUM", patch_, 0.0), 1.0)
    colour = vadd(colour, col_mul((1.0, 0.08, 0.8), math_("MULTIPLY", math_("MULTIPLY", vein, patch_), 0.55)))
    # 3. the rim: where the surface turns away (its outline), a glowing checker band, jagged by the geometry
    lw = N("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    rimk = math_("MINIMUM", math_("MAXIMUM", math_("MULTIPLY", math_("SUBTRACT", lw.outputs["Facing"], 0.86), 9.0), 0.0), 1.0)
    ck = N("ShaderNodeTexChecker")
    ck.inputs["Color1"].default_value = (1.0, 0.0, 0.85, 1)
    ck.inputs["Color2"].default_value = (0.05, 0.0, 0.06, 1)
    ck.inputs["Scale"].default_value = 1.6
    L(P, ck.inputs["Vector"])
    rimc = N("ShaderNodeVectorMath")
    rimc.operation = "SCALE"
    L(ck.outputs["Color"], rimc.inputs[0])
    L(math_("MULTIPLY", rimk, 3.0), rimc.inputs["Scale"])
    colour = vadd(colour, rimc.outputs[0])
    # 4. the crest's tip (the outermost rows of the profile)
    tip = math_("GREATER_THAN", sep.outputs["X"], 0.965)
    tipc = N("ShaderNodeVectorMath")
    tipc.operation = "SCALE"
    L(ck.outputs["Color"], tipc.inputs[0])
    L(math_("MULTIPLY", tip, 3.0), tipc.inputs["Scale"])
    colour = vadd(colour, tipc.outputs[0])
    # 5. the ripple: rings of static spreading from one point deep in the black
    dv = N("ShaderNodeVectorMath")
    dv.operation = "DISTANCE"
    L(P, dv.inputs[0])
    L(ripc.outputs[0], dv.inputs[1])
    r_ = dv.outputs["Value"]
    ring = math_("POWER", math_("MULTIPLY_ADD", math_("SINE", math_("SUBTRACT", math_("MULTIPLY", r_, 9.0), math_("MULTIPLY", T, 13.0))), 0.5, 0.5), 11.0)
    env = math_("EXPONENT", math_("MULTIPLY", r_, -2.3))
    snap = N("ShaderNodeVectorMath")
    snap.operation = "SNAP"
    snap.inputs[1].default_value = (0.06, 0.06, 0.06)
    L(P, snap.inputs[0])
    wn2 = N("ShaderNodeTexWhiteNoise")
    wn2.noise_dimensions = "4D"
    L(snap.outputs[0], wn2.inputs["Vector"])
    L(math_("FLOOR", math_("MULTIPLY", T, 24.0)), wn2.inputs["W"])
    stat = math_("POWER", wn2.outputs["Value"], 2.0)            # sparse static, not a solid band
    rv = math_("MULTIPLY", math_("MULTIPLY", math_("MULTIPLY", ring, env), stat), rip.outputs[0])
    colour = vadd(colour, col_mul((1.0, 0.55, 0.95), math_("MULTIPLY", rv, 1.5)))
    em = N("ShaderNodeEmission")
    L(colour, em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.0
    # torn: the crest's outermost band holed by blocky noise
    vox = N("ShaderNodeVectorMath")
    vox.operation = "SNAP"
    vox.inputs[1].default_value = (0.5, 0.5, 0.5)
    L(P, vox.inputs[0])
    wn = N("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "3D"
    L(vox.outputs[0], wn.inputs["Vector"])
    both = math_("MULTIPLY", math_("GREATER_THAN", sep.outputs["X"], 0.985), math_("LESS_THAN", wn.outputs["Value"], 0.55))
    tr = N("ShaderNodeBsdfTransparent")
    mix2 = N("ShaderNodeMixShader")
    L(both, mix2.inputs[0])
    L(em.outputs[0], mix2.inputs[1])
    L(tr.outputs[0], mix2.inputs[2])
    out = N("ShaderNodeOutputMaterial")
    L(mix2.outputs[0], out.inputs["Surface"])
    return m, T, rip.outputs[0], ripc


def _void(E):
    me = bpy.data.meshes.new("void_wall")
    verts, faces = [], []
    for i in range(NU):
        for j in range(NV):
            verts.append((0.0, 0.0, 0.0))
    for i in range(NU - 1):
        for j in range(NV - 1):
            a = i * NV + j
            faces.append((a, a + NV, a + NV + 1, a + 1))
    me.from_pydata(verts, [], faces)
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            i, j = divmod(vi, NV)
            uvl.data[li].uv = (j / (NV - 1), i / (NU - 1))
    vm, E.void_t, E.void_rip, E.void_ripc = _void_mat()
    me.materials.append(vm)
    ob = bpy.data.objects.new("void_wall", me)
    E.sc.collection.objects.link(ob)
    ob.visible_shadow = False                    # it is a hole, not a roof: the light is set by hand (void_light)
    for k in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        if hasattr(ob, k):
            setattr(ob, k, False)
    E.void = ob
    E.void_co = [0.0] * (NU * NV * 3)


def _profile(x0, ztop, reach, droop, s):
    """The wall's section at parameter s (0 the foot far below, 1 the crest's tip): straight up, a quarter turn of
    radius 3, then west along the sky, drooping toward the tip. Returns (x, z)."""
    R = 3.0
    zb = -45.0
    up = ztop - zb
    arc = math.pi * R / 2
    total = up + arc + max(0.01, reach)
    d = s * total
    if d <= up:
        return x0, zb + d
    d -= up
    if d <= arc:
        a = d / R
        return x0 - R + R * math.cos(a), ztop + R * math.sin(a)
    d -= arc
    u = d / max(0.01, reach)
    return x0 - R - d, ztop + R - droop * u * u


def void_shape(E, t):
    """Every vertex from time alone: the face at void_x (concave toward the arena, a little), the crest curling west,
    a blocky jagged tip that twitches every few frames, the surge's tongue."""
    if t < b("void_in") - 0.25:
        E.void.location = FAR
        return
    E.void.location = (0, 0, 0)
    x0, zt, rc = void_x(t), void_top(t), void_reach(t)
    step = int(t * FPS) // 3
    droop = void_droop(t)
    co = E.void_co
    for i in range(NU):
        y = Y0 + (Y1 - Y0) * i / (NU - 1)
        blk = math.floor((y + 100) / 1.1)
        jag = 1.6 * (_hash(blk, step // 2) - 0.5) + 0.8 * (_hash(blk * 3 + 1, step) - 0.5)
        xf = x0 - WRAP * y * y - void_bulge(y, t)
        r = max(0.01, rc + jag)
        far_y = ss(14.0, 30.0, abs(y - 2.0))                    # the crest lower toward the ends
        for j in range(NV):
            s = j / (NV - 1)
            x, z = _profile(xf, zt - 6.0 * far_y, r, droop + 3 * far_y, s)
            if j == NV - 1:                                       # the tip: blocky, stepped in z too
                z += 0.7 * (_hash(blk * 7, step) - 0.5)
            elif z < zt - 0.5:                                    # the face: blocky, uneven (not a flat card)
                x -= 0.45 * _hash(blk, math.floor((z + 100) / 1.1), step // 4)
            k = (i * NV + j) * 3
            co[k], co[k + 1], co[k + 2] = x, y, z
    E.void.data.vertices.foreach_set("co", co)
    E.void.data.update()


def void_look(t):
    """Where someone looking at the wall looks: high on its face, in front of them (never behind)."""
    return Vector((void_x(t) - 1.0, -1.0, 2.0 + 0.5 * void_top(t)))


def crest_tip(E, t, y=0.8):
    """Where the crest's tip is at a given y (for the dragon's erase, the debris, Patch's scan target)."""
    x0, zt, rc = void_x(t), void_top(t), void_reach(t)
    droop = void_droop(t)
    x, z = _profile(x0 - WRAP * y * y, zt, rc, droop, 1.0)
    return Vector((x, y, z))


def face_edge(E, t, y, z):
    """A point on the wall's face (its edge where it meets the arena, for the scan)."""
    return Vector((void_x(t) - WRAP * y * y - void_bulge(y, t) - 0.05, y, z))


# -------- debris, the ripple, the light
def _debris(E):
    """Cubes torn off at the edge: pink-and-black checker, glowing; they drift up and spin."""
    m = bpy.data.materials.new("void_debris")
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Color1"].default_value = (1.0, 0.0, 0.85, 1)
    ck.inputs["Color2"].default_value = (0.02, 0.0, 0.02, 1)
    ck.inputs["Scale"].default_value = 2.0
    nt.links.new(tc.outputs["Generated"], ck.inputs["Vector"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 3.0
    nt.links.new(ck.outputs["Color"], em.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    E.debris = []
    for k in range(32):
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"void_debris_{k}"
        ob.data.materials.append(m)
        ob.visible_shadow = False
        ob.location = FAR
        E.debris.append(ob)


def debris(E, t):
    if t < b("void_in"):
        for ob in E.debris:
            ob.location = FAR
        return
    r = random.Random(11)
    for k, ob in enumerate(E.debris):
        life_ = r.uniform(2.0, 4.0)
        ph = r.uniform(0, life_)
        u = ((t + ph) % life_) / life_
        cyc = int((t + ph) // life_)
        rr = random.Random(k * 977 + cyc)
        y = rr.uniform(-14, 22)
        on_tip = k % 3 != 0
        if on_tip:                                                   # off the crest's tip, falling up and away
            p = crest_tip(E, t, y) + Vector((rr.uniform(-0.6, 0.6), 0, rr.uniform(-0.4, 0.4)))
            p += Vector((-0.5 * u, rr.uniform(-0.3, 0.3) * u, 1.6 * u))
        else:                                                        # off the face, near the pads, rising
            z = rr.uniform(-6, 6)
            p = face_edge(E, t, y, z) + Vector((-0.4 - 0.8 * u, 0, 2.2 * u))
        s = rr.uniform(0.12, 0.45) * math.sin(math.pi * min(1.0, u * 1.3)) ** 0.5
        ob.location = p
        ob.scale = (s, s, s)
        ob.rotation_euler = (t * 2 + k, t * 1.3 + k * 0.5, k)


def _ripple(E):
    """The static ripple in the black (the void's "...Hi?"): a thin sheet just in front of the wall's face, a
    stretched horizontal band of noisy lines, pale magenta and white; invisible except on the word."""
    bpy.ops.mesh.primitive_plane_add(size=1)
    ob = bpy.context.active_object
    ob.name = "void_ripple"
    m = bpy.data.materials.new("void_ripple")
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    N, L = nt.nodes.new, nt.links.new
    tc = N("ShaderNodeTexCoord")
    mp = N("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.0, 45.0, 1.0)
    L(tc.outputs["Generated"], mp.inputs["Vector"])
    wv = N("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "Y"
    wv.inputs["Scale"].default_value = 1.0
    wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 4.0
    L(mp.outputs["Vector"], wv.inputs["Vector"])
    nz = N("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 9.0
    L(mp.outputs["Vector"], nz.inputs["Vector"])
    mul = N("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    L(wv.outputs["Fac"], mul.inputs[0])
    L(nz.outputs["Fac"], mul.inputs[1])
    # a soft band in the middle (fades out to the sheet's edges)
    gr = N("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    mp2 = N("ShaderNodeMapping")
    mp2.inputs["Location"].default_value = (0.5, 0.5, 0)
    mp2.inputs["Scale"].default_value = (1.0, 7.0, 1.0)
    sub = N("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    L(tc.outputs["Generated"], sub.inputs[0])
    sub.inputs[1].default_value = (0.5, 0.5, 0)
    L(sub.outputs[0], mp2.inputs["Vector"])
    mp2.inputs["Location"].default_value = (0, 0, 0)
    L(mp2.outputs["Vector"], gr.inputs["Vector"])
    mul2 = N("ShaderNodeMath")
    mul2.operation = "MULTIPLY"
    L(mul.outputs[0], mul2.inputs[0])
    L(gr.outputs["Fac"], mul2.inputs[1])
    op = N("ShaderNodeValue")
    op.outputs[0].default_value = 0.0
    mul3 = N("ShaderNodeMath")
    mul3.operation = "MULTIPLY"
    L(mul2.outputs[0], mul3.inputs[0])
    L(op.outputs[0], mul3.inputs[1])
    clamp = N("ShaderNodeClamp")
    L(mul3.outputs[0], clamp.inputs["Value"])
    ramp = N("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (1.0, 0.35, 0.95, 1)
    ramp.color_ramp.elements[1].color = (1.0, 0.95, 1.0, 1)
    L(nz.outputs["Fac"], ramp.inputs["Fac"])
    em = N("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 4.0
    L(ramp.outputs["Color"], em.inputs["Color"])
    tr = N("ShaderNodeBsdfTransparent")
    mx = N("ShaderNodeMixShader")
    L(clamp.outputs[0], mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1])
    L(em.outputs[0], mx.inputs[2])
    out = N("ShaderNodeOutputMaterial")
    L(mx.outputs[0], out.inputs["Surface"])
    ob.data.materials.append(m)
    ob.visible_shadow = False
    ob.location = FAR
    E.ripple = ob
    E.ripple_op = op.outputs[0]


def ripple(E, t):
    """The void's "...Hi?": rings of static spreading through the black from one point deep in it (in the wall's own
    shader, no flat card): still until the word comes, a twitch, the rings at the word, gone as it fades."""
    E.ripple.location = FAR
    E.void_t.default_value = t
    c = face_edge(E, t, -1.0, 2.1)
    E.void_ripc.inputs[0].default_value, E.void_ripc.inputs[1].default_value, E.void_ripc.inputs[2].default_value = c
    w0 = b("void_hi") + 1.15                                       # the word (after the pre-echo)
    a = ss(w0 - 0.25, w0 + 0.1, t) * (1 - ss(w0 + 1.3, w0 + 2.0, t))
    f = int(round(t * FPS))
    flick = 0.55 + 0.45 * _hash(f, 77)
    twitch = 0.9 * math.exp(-((t - (w0 - 0.35)) / 0.05) ** 2)      # one twitch just before the word
    E.void_rip.default_value = 1.6 * (a * flick + twitch)


def _void_light(E):
    """A soft magenta-violet light off the wall's edge onto the arena (the void's rim light on their faces)."""
    L = bpy.data.lights.new("void_light", "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = 14.0, 10.0
    L.color = (0.62, 0.3, 1.0)                                   # violet (no salmon wash on the skin)
    L.energy = 0.0
    ob = bpy.data.objects.new("void_light", L)
    E.sc.collection.objects.link(ob)
    E.vlight = ob


def light(E, t):
    """The sunlit sky eclipsed as the wall rolls over: the sun and sky down by half by the dragon's erase, more by the
    "...Hi?" (moody, the faces still readable); the magenta rim light growing as the wall comes closer."""
    k1 = ss(b("void_in"), b("dragon_gone", 1), t)
    k2 = ss(b("bank"), b("hush"), t)
    f = (1 - 0.5 * k1) * (1 - 0.3 * k2)
    E.sun.data.energy = E.sun_energy0 * 0.75 * f
    c0 = Vector(E.sun_col0).lerp(Vector((0.86, 0.9, 1.0)), 0.6)
    E.sun.data.color = tuple(c0.lerp(Vector((0.8, 0.82, 1.0)), 0.5 * k1))
    for n_, s0 in E.bgs:                                          # the sky seen and the fill it gives, both dimmed
        n_.inputs["Strength"].default_value = s0 * 0.85 * f
    x = void_x(t)
    E.vlight.location = (x - 1.0, -1.0, 4.5)
    E.vlight.rotation_euler = (0, math.radians(-90), 0)             # facing west, at the arena
    near = ss(12.0, 3.0, x - 3.0 + 12.0 * (1 - ss(b("void_in"), b("void_in", 1), t)))
    E.vlight.data.energy = 450.0 * (0.25 + 0.75 * near) * ss(b("void_in"), b("void_in", 1), t)
    # no salmon on the skin (the creator, 2026-12-11): the violet lights on Steve's tan skin, with the warm key and
    # the skin's subsurface, pushed it pink-red. Ep5's portal arrival light fades down, the key is a neutral white.
    al = bpy.data.objects.get("arrival_light")
    if al is not None:
        if not hasattr(E, "arrival_e0"):
            E.arrival_e0 = al.data.energy
        pt0 = b("dragon_gone") + PORTAL_ERASE[0]                 # v3: and out with the portal's erase
        al.data.energy = E.arrival_e0 * lerp(1.0, 0.25, ss(0.0, b("void_in", 1), t)) * (1 - ss(pt0, pt0 + PORTAL_ERASE[1], t))
    if getattr(E, "key", None) is not None:
        E.key.data.color = (1.0, 0.97, 0.94)
    if not getattr(E, "skin_sss_done", False):
        for m in bpy.data.materials:
            if m.name.startswith("Skin") and m.use_nodes:
                for n_ in m.node_tree.nodes:
                    if n_.type == "BSDF_PRINCIPLED" and "Subsurface Weight" in n_.inputs:
                        n_.inputs["Subsurface Weight"].default_value = min(n_.inputs["Subsurface Weight"].default_value, 0.03)
        E.skin_sss_done = True


# -------- the props
def _barrier(E, assets):
    """The Noob's wall: a thick wall of stone bricks (Minecraft's own texture, box-mapped in 0.75 m blocks, bevelled
    edges), not a grey box."""
    d = os.path.join(assets, "mcprep", "resourcepacks", "mcprep_default", "assets", "minecraft", "textures", "block")
    m = bpy.data.materials.new("void_barrier_stone")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / 0.75, 1 / 0.75, 1 / 0.75)
    mp.inputs["Location"].default_value = (0.5, 0.5, 0.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    tx = nt.nodes.new("ShaderNodeTexImage")
    path = os.path.join(d, "stone_bricks.png")
    if os.path.exists(path):
        tx.image = bpy.data.images.load(path)
    tx.interpolation = "Closest"
    tx.projection = "BOX"
    tx.projection_blend = 0.0
    nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.85
    me = bpy.data.meshes.new("void_barrier")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * BARRIER_S[0], v.co.y * BARRIER_S[1], v.co.z * BARRIER_S[2]))
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    ob = bpy.data.objects.new("void_barrier", me)
    E.sc.collection.objects.link(ob)
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments = 0.04, 2
    ob.location = FAR
    E.barrier = ob


def _face_uv_cube(name, mats):
    """A unit cube whose every face maps the whole texture (as a Minecraft block): mats = (side, top, bottom)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        f.material_index = 1 if n.z > 0.5 else 2 if n.z < -0.5 else 0
        # a square UV per face, upright on the sides
        ax = (0, 2) if abs(n.y) > 0.5 else (1, 2) if abs(n.x) > 0.5 else (0, 1)
        for lp in f.loops:
            co = lp.vert.co
            u = co[ax[0]] + 0.5
            v = co[ax[1]] + 0.5
            if abs(n.y) > 0.5 and n.y > 0 or abs(n.x) > 0.5 and n.x < 0:
                u = 1 - u
            lp[uv].uv = (u, v)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me


def _block_mat(name, path):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path)
    tx.interpolation = "Closest"
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.8
    bs.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    bs.inputs["Emission Strength"].default_value = 0.0
    return m, bs.inputs["Emission Strength"]


def _tnt(E, assets):
    d = os.path.join(assets, "mcprep", "resourcepacks", "mcprep_default", "assets", "minecraft", "textures", "block")
    side, e1 = _block_mat("tnt_side", os.path.join(d, "tnt_side.png"))
    top, e2 = _block_mat("tnt_top", os.path.join(d, "tnt_top.png"))
    bot, e3 = _block_mat("tnt_bottom", os.path.join(d, "tnt_bottom.png"))
    me = _face_uv_cube("tnt", (side, top, bot))
    ob = bpy.data.objects.new("tnt", me)
    E.sc.collection.objects.link(ob)
    ob.location = FAR
    E.tnt = ob
    E.tnt_glow = (e1, e2, e3)


def _sparks(E):
    m, mx, em = E3._emit_mat("tnt_spark", (1.0, 0.75, 0.25), 25.0)
    E.sparks6 = []
    for k in range(18):
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"tnt_spark_{k}"
        ob.data.materials.append(m)
        ob.visible_shadow = False
        ob.location = FAR
        E.sparks6.append(ob)


def _warp_mat(name, colour, blend, strength, base=0.0):
    """Additive: transparent plus a Fresnel emission (bright at the sphere's rim, clear through its middle)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    N, L = nt.nodes.new, nt.links.new
    lw = N("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = blend
    st = N("ShaderNodeValue")
    st.outputs[0].default_value = strength
    fb = N("ShaderNodeMath")                                       # v3: a glow through the whole globe, a soft rim
    fb.operation = "ADD"
    L(lw.outputs["Fresnel"], fb.inputs[0])
    fb.inputs[1].default_value = base
    mul = N("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    L(fb.outputs[0], mul.inputs[0])
    L(st.outputs[0], mul.inputs[1])
    em = N("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*colour, 1)
    L(mul.outputs[0], em.inputs["Strength"])
    tr = N("ShaderNodeBsdfTransparent")
    add = N("ShaderNodeAddShader")
    L(tr.outputs[0], add.inputs[0])
    L(em.outputs[0], add.inputs[1])
    out = N("ShaderNodeOutputMaterial")
    L(add.outputs[0], out.inputs["Surface"])
    return m, st.outputs[0]


def _warp6(E):
    """Patch's emergency warp (the creator, 2026-12-11: "Shade Smooth + Subdivide the warp sphere, drive it with an
    additive Fresnel Emission + Fog Glow shockwave shader"): a smooth glowing sphere of cyan light (a fine UV sphere,
    smooth shaded, subdivided), a faster thin shockwave shell, a light; the bloom and the cyan-white flash in the
    finish."""
    objs = []
    for nm, colour, blend, strength, base in (("warp6_sphere", (0.3, 0.9, 1.0), 0.2, 1.0, 0.35),
                                              ("warp6_ring", (0.2, 0.8, 1.0), 0.5, 0.45, 0.0)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=64, ring_count=32)
        sp = bpy.context.active_object
        sp.name = nm
        bpy.ops.object.shade_smooth()
        sd = sp.modifiers.new("subd", "SUBSURF")
        sd.levels = sd.render_levels = 1
        m, st = _warp_mat(nm, colour, blend, strength, base)
        sp.data.materials.append(m)
        sp.visible_shadow = False
        for k_ in ("visible_diffuse", "visible_glossy"):
            setattr(sp, k_, False)
        sp.location = FAR
        objs.append((sp, st))
    L = bpy.data.lights.new("warp6_light", "POINT")
    L.color = (0.35, 0.95, 1.0)
    L.energy = 0.0
    L.shadow_soft_size = 0.6
    lo = bpy.data.objects.new("warp6_light", L)
    E.sc.collection.objects.link(lo)
    E.warp6 = (objs[0][0], objs[1][0], lo)
    E.warp6_st = (objs[0][1], objs[1][1])


def _flash_colour(E):
    """Ep2's lens wash, recoloured cyan-white for the warp's flash (the chapter's last frames, which Ep7 opens on)."""
    m = bpy.data.materials.get("lens_wash")
    if not m:
        return
    for n_ in m.node_tree.nodes:
        if n_.type == "VALTORGB":
            n_.color_ramp.elements[0].color = (0.25, 0.9, 1.0, 1)
            n_.color_ramp.elements[1].color = (0.9, 1.0, 1.0, 1)
        if n_.type == "EMISSION":
            n_.inputs["Strength"].default_value = 1.6


# ------------------------------------------------------------------ the erase rule on anything
def _erasable(E, ob, axis):
    """Ep5's one erase rule on an object keeping its own look: its materials copied (object-level slots) with the
    checker front and the cut added along `axis` (world): where position . axis (+ a ragged noise) > e_hi it turns
    pink-and-black checkerboard (glowing), > e_cut it is gone. e_hi/e_cut are the object's properties."""
    key = (ob.name, tuple(round(a, 3) for a in axis))
    if key in E.erasable:
        return
    mats = []
    for s in ob.material_slots:
        m0 = s.material
        cache = f"{m0.name if m0 else 'none'}__er_{axis[0]:.2f}_{axis[1]:.2f}_{axis[2]:.2f}"
        m = bpy.data.materials.get(cache)
        if m is None:
            m = m0.copy() if m0 else bpy.data.materials.new(cache)
            m.name = cache
            m.use_nodes = True
            _add_erase(m, axis)
        mats.append(m)
    for s, m in zip(ob.material_slots, mats):
        s.link = "OBJECT"
        s.material = m
    ob["e_hi"], ob["e_cut"] = 1e4, 1e4
    E.erasable[key] = ob


def _add_erase(m, axis):
    nt = m.node_tree
    out = next((n_ for n_ in nt.nodes if n_.type == "OUTPUT_MATERIAL" and n_.is_active_output), None) \
        or next((n_ for n_ in nt.nodes if n_.type == "OUTPUT_MATERIAL"), None)
    if out is None:
        out = nt.nodes.new("ShaderNodeOutputMaterial")
    src = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].links else None
    N, L = nt.nodes.new, nt.links.new
    geo = N("ShaderNodeNewGeometry")
    dot = N("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    L(geo.outputs["Position"], dot.inputs[0])
    dot.inputs[1].default_value = axis
    nz = N("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    L(geo.outputs["Position"], nz.inputs["Vector"])
    rag = N("ShaderNodeMath")
    rag.operation = "MULTIPLY_ADD"
    L(nz.outputs["Fac"], rag.inputs[0])
    rag.inputs[1].default_value = 0.25
    rag.inputs[2].default_value = -0.125
    v = N("ShaderNodeMath")
    v.operation = "ADD"
    L(dot.outputs["Value"], v.inputs[0])
    L(rag.outputs[0], v.inputs[1])

    def attr(name):
        a = N("ShaderNodeAttribute")
        a.attribute_type = "OBJECT"
        a.attribute_name = name
        return a.outputs["Fac"]

    def gt(a, b_):
        g = N("ShaderNodeMath")
        g.operation = "GREATER_THAN"
        L(a, g.inputs[0])
        L(b_, g.inputs[1])
        return g.outputs[0]

    ck_mask = gt(v.outputs[0], attr("e_hi"))
    cut_mask = gt(v.outputs[0], attr("e_cut"))
    tc = N("ShaderNodeTexCoord")
    ck = N("ShaderNodeTexChecker")
    ck.inputs["Color1"].default_value = (1.0, 0.0, 0.85, 1)
    ck.inputs["Color2"].default_value = (0.01, 0.0, 0.01, 1)
    ck.inputs["Scale"].default_value = 4.0
    L(tc.outputs["Object"], ck.inputs["Vector"])
    em = N("ShaderNodeEmission")
    L(ck.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 2.2
    m1 = N("ShaderNodeMixShader")
    L(ck_mask, m1.inputs[0])
    if src is not None:
        L(src, m1.inputs[1])
    L(em.outputs[0], m1.inputs[2])
    tr = N("ShaderNodeBsdfTransparent")
    m2 = N("ShaderNodeMixShader")
    L(cut_mask, m2.inputs[0])
    L(m1.outputs[0], m2.inputs[1])
    L(tr.outputs[0], m2.inputs[2])
    L(m2.outputs[0], out.inputs["Surface"])


def _span(ob, axis):
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    ds = [p.dot(Vector(axis)) for p in pts]
    return min(ds), max(ds)


def erase_set(obs, axis, t, t0, dur, lo=None, hi=None, stop=None, band=None):
    """The erase rule over [t0, t0 + dur] along `axis` (from the high end to the low end): a narrow band of glowing
    checkerboard sweeps across, and behind it the object is gone (never the whole thing turned into a magenta blob).
    stop: the sweep halts there (a bite, not the whole thing): its edge stays crackling checker."""
    for ob in obs:
        a, z = _span(ob, axis) if lo is None else (lo, hi)
        if stop is not None:
            a = stop
        h = max(0.05, z - a)
        bd = band if band is not None else min(0.7, 0.12 + 0.18 * h)
        u = (t - t0) / dur
        if u < 0:
            ob["e_hi"], ob["e_cut"] = 1e4, 1e4
            continue
        f = lerp(z + bd + 0.2, a - (0.2 if stop is None else -0.05), ss(0.0, 1.0, u))
        ob["e_cut"] = f
        ob["e_hi"] = f - bd


# ------------------------------------------------------------------ prepare (measured once, every shard)
X_AXIS = (1.0, 0.0, 0.0)
UP_AXIS = (0.0, 0.0, -1.0)                 # bottom to top (the dot is -z: the front rises)
DIAG = (0.7071, -0.7071, 0.0)              # the terrace's front-east corner


def prepare(E):
    if E.prepped6:
        return
    E.prepped6 = True
    _use(E, 5)
    E5.apply(E, E.T5)                                             # Ep5's last instant (its own prepare runs inside)
    bpy.context.view_layer.update()
    fw = E.cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    E.cam_end5 = (E.cam.location.copy(), E.cam.location + fw * 15.0, E.cam.data.lens)
    _use(E, 6)
    by = {ob.name: ob for ob in bpy.data.objects}
    E.d_meshes = list(E.D.meshes)
    global DRAGON_C
    pts = [ob.matrix_world @ Vector(c) for ob in E.d_meshes for c in ob.bound_box]
    DRAGON_C = Vector(tuple(sum(p[i] for p in pts) / len(pts) for i in range(3)))
    E.shells = [sh for sh, *_ in E.shell]
    for ob in E.d_meshes + E.shells:
        _erasable(E, ob, X_AXIS)
    E.pick6 = next(ob for ob in bpy.data.objects if ob.name.startswith("item_iron_pickaxe") and ob.parent is not None
                   and ob.parent.name == E.S.arm.name)
    _erasable(E, E.pick6, X_AXIS)
    _erasable(E, E.barrier, UP_AXIS)
    _erasable(E, E.tnt, X_AXIS)
    # v3: Ep5's nether portal (it sat behind every v2 shot) goes with the dragon: the black is the only backdrop
    E.portal_obs = [ob for ob in bpy.data.objects if ob.type == "MESH" and (ob.name.startswith("arrival_block_")
                                                                             or ob.name == "arrival_membrane")]
    for ob in E.portal_obs:
        _erasable(E, ob, X_AXIS)
    E.cobbles = [ob for ob in bpy.data.objects if ob.name.startswith("cobble_") and ob.type == "MESH"]
    for ob in E.cobbles:
        _erasable(E, ob, X_AXIS)
    w = bpy.context.scene.world
    E.bgs = [(n_, n_.inputs["Strength"].default_value) for n_ in w.node_tree.nodes if n_.type == "BACKGROUND"] if w else []
    E.pad_obs = [by[n] for n in by if n == "spawn" or n == "spawn_plate" or n.startswith("spawn_mark_")]
    for ob in E.pad_obs:
        _erasable(E, ob, X_AXIS)
    E.terrace = by["terrace"]
    _erasable(E, E.terrace, DIAG)
    for ob in E.ham_parts:
        _erasable(E, ob, DIAG)
    # the pickaxe's release: where it leaves his hand (posed once)
    t_rel = b("throw") + 0.14
    steve(E, t_rel)
    bpy.context.view_layer.update()
    E.pick_rel = E.pick6.matrix_world.copy()
    # the hammer's drop: where it leaves his fist
    t_drop = b("disbelief") + 0.05
    patch(E, t_drop)
    noob(E, t_drop)
    bpy.context.view_layer.update()
    E.ham_drop = E.ham.matrix_world.copy()
    E.ham_scale = E.ham.scale.copy()
    # the TNT's release
    t_tr = b("tnt_throw") + 0.18
    steve(E, t_tr)
    bpy.context.view_layer.update()
    E.tnt_rel = _steve_hand(E) + Vector((0, 0, 0.1))


def _steve_hand(E, side="sr"):
    return M.P6._steve_hand(E.S, side)


# ------------------------------------------------------------------ the shots
SHOTS = [("s0", "open", 0), ("s1", "void_in", 2.0), ("s1n", "noob_delete", 0), ("s2", "resolve", 0), ("s3a", "windup", 0),
         ("s3b", "throw", 0.05), ("s3h", "pick_gone", -0.22), ("s3c", "blink", 0), ("s4a", "raise", 0), ("s4b", "build_wall", 0),
         ("s4c", "glide", 0), ("s4s", "steve_nowall", -0.2), ("s5a", "tnt_pull", 0), ("s5b", "tnt_throw", 0.1), ("s5c", "whip", 0),
         ("s6", "bank", 0), ("s6b", "patch_correct", 0), ("s7a", "hush", 0), ("s7b", "listen", 0), ("s8a", "stare", 0.3),
         ("s8b", "noob_copy", 0), ("s8c", "patch_hold", 0), ("s8d", "warp", 0)]


def shot_bounds():
    return [(name, b(beat) + off) for name, beat, off in SHOTS]


def which(t):
    bs = shot_bounds()
    for i, (name, t0) in enumerate(bs):
        t1 = bs[i + 1][1] if i + 1 < len(bs) else 1e9
        if t < t1:
            return name, t0, t1
    return bs[-1][0], bs[-1][1], 1e9


# ------------------------------------------------------------------ the dragon, the pads, the props
def dragon(E, t):
    """Sealed as Ep5 left it; the crest's edge touches its east end and it erases east to west (tail to head), dead
    pixels rising off it."""
    t0, dur = b("dragon_gone") + 0.1, 1.05                       # done by 4.35 s: 0.55 s still before the Noob's line
    _reassert(E, E.d_meshes + E.shells, X_AXIS)
    lo = min(_span(ob, X_AXIS)[0] for ob in E.d_meshes + E.shells)
    hi = max(_span(ob, X_AXIS)[1] for ob in E.d_meshes + E.shells)
    erase_set(E.d_meshes + E.shells, X_AXIS, t, t0, dur, lo, hi)
    _reassert(E, E.cobbles, X_AXIS)                               # the cobblestones that hung round it go with it
    vis = [ob for ob in E.cobbles if ob.location.z > -100]
    if vis:
        clo = min(_span(ob, X_AXIS)[0] for ob in vis)
        chi = max(_span(ob, X_AXIS)[1] for ob in vis)
        erase_set(vis, X_AXIS, t, t0 + 0.3, 0.75, clo, chi)
        if t >= t0 + 1.1:
            for ob in vis:
                ob.location = FAR
    if E.portal_obs:                                              # v3: the portal, east to west, a beat after the tail
        _reassert(E, E.portal_obs, X_AXIS)
        plo = min(_span(ob, X_AXIS)[0] for ob in E.portal_obs)
        phi = max(_span(ob, X_AXIS)[1] for ob in E.portal_obs)
        pt0 = b("dragon_gone") + PORTAL_ERASE[0]
        erase_set(E.portal_obs, X_AXIS, t, pt0, PORTAL_ERASE[1], plo, phi)
        E.portal_span = (plo, phi)
        if t >= pt0 + PORTAL_ERASE[1] + 0.1:
            for ob in E.portal_obs:
                ob.hide_render = True
        else:
            for ob in E.portal_obs:
                ob.hide_render = False
    if t >= t0 + dur + 0.1:
        E.D.root.location = FAR
        for sh in E.shells:
            sh.hide_render = True
    return lo, hi


def _reassert(E, obs, axis):
    """Ep5's frame code puts the dragon's own material back each frame: the erase copies go back on."""
    for ob in obs:
        for s in ob.material_slots:
            m = s.material
            if m and "__er_" not in m.name:
                cache = f"{m.name}__er_{axis[0]:.2f}_{axis[1]:.2f}_{axis[2]:.2f}"
                if cache in bpy.data.materials:
                    s.link = "OBJECT"
                    s.material = bpy.data.materials[cache]


def pads(E, t):
    """The surge: the grey pad goes (east to west, as the wall rolls over it), and the wall bites the terrace's
    front-east corner (the Noob stumbles back from it)."""
    t0 = b("surge") + 0.05
    erase_set(E.pad_obs, X_AXIS, t, t0, 0.6)
    a, z = _span(E.terrace, DIAG)
    erase_set([E.terrace], DIAG, t, t0 + 0.25, 0.55, a, z, stop=z - 1.3)


def pickaxe(E, t):
    """In his fist until the release; then along a crisp arc toward the wall, spinning (-720 degrees over 12 frames);
    a 4-frame hit-freeze at the wall's face; checkerboard; gone."""
    pk = E.pick6
    tr = b("throw") + 0.14
    if t < tr:
        pk.hide_render = False
        pk["e_hi"], pk["e_cut"] = 1e4, 1e4
        E.pick_light.location = FAR
        if hasattr(E, "pick_fly"):
            E.pick_fly.location = FAR
        return
    if not hasattr(E, "pick_fly"):
        E.pick_fly = pk.copy()
        E.sc.collection.objects.link(E.pick_fly)
        E.pick_fly.parent = None
    pk.hide_render = True
    f = E.pick_fly
    th = b("pick_gone")                                           # the hit
    fr = 4.0 / FPS
    dur = th - tr
    p = pick_path(E, t)
    spin = -720.0 * ((min(t, th) - tr) / (12.0 / FPS))
    rot = E.pick_rel.to_3x3() @ Matrix.Rotation(math.radians(spin), 3, "X")
    if t >= th:                                                   # the hit-freeze: held exactly where it struck
        spin = -720.0 * (dur / (12.0 / FPS))
        rot = E.pick_rel.to_3x3() @ Matrix.Rotation(math.radians(spin), 3, "X")
    f.matrix_world = Matrix.Translation(p) @ rot.to_4x4() @ Matrix.Diagonal(E.pick_rel.to_scale() * 1.35).to_4x4()
    if t >= th + fr:
        erase_set([f], X_AXIS, t, th + fr, 0.4, band=0.25)
    else:
        f["e_hi"], f["e_cut"] = 1e4, 1e4
    E.pick_light.location = p if t < th + fr + 0.4 else FAR
    if t >= th + fr + 0.45:
        f.location = FAR


def hit_point(E):
    """Where the pickaxe strikes: just proud of the jagged face (its blocks jut out up to 0.45 m), so it is seen."""
    return face_edge(E, b("pick_gone"), E.pick_rel.to_translation().y + 0.2, 3.1) - Vector((0.6, 0, 0))


def pick_path(E, t):
    """The pickaxe's arc from the release to the wall's face (time only; the release measured in prepare)."""
    tr = b("throw") + 0.14
    th = b("pick_gone")
    p0 = E.pick_rel.to_translation()
    tgt = hit_point(E)
    u = max(0.0, min(1.0, (min(t, th) - tr) / (th - tr)))
    return p0.lerp(tgt, u) + Vector((0, 0, 2.4 * 4 * u * (1 - u)))


def barrier(E, t):
    """The Noob's wall: a crisp cyan box snaps on the grey pad's east edge; the stone wall drops into it (a thud, dust);
    the void glides into it and it dissolves bottom to top in one sweep, nothing left floating."""
    tb = b("build_wall") + 0.3                                    # the hammer's contact
    ob = E.barrier
    if t < tb + 0.08:
        ob.location = FAR
        return
    drop = ss(tb + 0.08, tb + 0.3, t)
    sq = 1.0 + 0.06 * math.sin(math.pi * ss(tb + 0.3, tb + 0.45, t)) * (t < tb + 0.45)
    ob.location = BARRIER_C + Vector((0, 0, 2.5 * (1 - drop) ** 2))
    ob.scale = (1.0, 1.0, 1.0 / sq)
    lo, hi = BARRIER_C.z - BARRIER_S[2] / 2, BARRIER_C.z + BARRIER_S[2] / 2
    erase_set([ob], UP_AXIS, t, b("wall_gone"), 1.2, -hi, -lo)
    if t >= b("wall_gone") + 1.3:
        ob.location = FAR


def gizmo(E, t):
    tb = b("build_wall") + 0.3
    specs = []
    if tb - 0.25 <= t < tb + 0.45:
        k = 1.0 if t < tb - 0.25 + 1.0 / FPS else 0.0
        size = tuple(s * 1.06 for s in BARRIER_S)
        specs.append({"m": Matrix.Translation(BARRIER_C), "size": size, "mode": "snap", "k": k, "w": 0.035})
    E.giz.draw(specs)


def hammer(E, t):
    """In his right fist the whole chapter (Ep5 v2's hammer: 30% smaller, bevelled): it never drops, so nothing is
    left lying on the platform. When his arm is down it hangs along it; raised, it stands up from the fist."""
    E.ham.parent = E.N.arms["sr"]
    E.ham.matrix_parent_inverse = Matrix.Identity(4)
    E.ham.location = (0, -0.05, -1.38)
    E.ham.scale = (1, 1, 1)
    low = 1.0 - ss(35.0, 60.0, getattr(E, "arm_sr_fwd6", 20.0))
    E.ham.rotation_euler = (math.radians(90.0 * low), 0, 0)
    for ob in E.ham_parts:
        ob.hide_render = False
    E.ham_glow.default_value = 1.8
    E.ham_light.data.energy = 18.0


def tnt(E, t):
    """Pulled from his side (his inventory), lit (sparks, the block flashing white as lit TNT does), thrown overhand in
    a high lob toward the wall; swelling white at its peak; the void snatches it: checkerboard, gone, no boom."""
    tp = b("tnt_pull")
    th = b("tnt_gone")
    tr = b("tnt_throw") + 0.18
    ob = E.tnt
    if t < tp + 0.3 or t >= th + 0.6:
        ob.location = FAR
        for e_ in E.tnt_glow:
            e_.default_value = 0.0
        return
    s = 0.55
    if t < tr:
        p = _steve_hand(E) + Vector((0, -0.05, -0.05))
        rot = Matrix.Rotation(math.radians(_face_to(S0, face_edge(E, t, -1, 2))), 4, "Z")
    else:
        p0 = E.tnt_rel
        p1 = face_edge(E, th, p0.y + 0.3, 2.6)
        u = min(1.0, (t - tr) / (th - tr))
        p = p0.lerp(p1, u) + Vector((0, 0, 3.2 * 4 * u * (1 - u)))
        tt = min(t, th)                                           # snatched: it stops dead in the glitch field
        rot = Matrix.Rotation(math.radians(200 * (tt - tr)), 4, "Y") @ Matrix.Rotation(math.radians(90 * (tt - tr)), 4, "Z")
        s = s * (1 + 0.35 * ss(th - 0.35, th, t))                 # swelling, about to go off
    lit = t >= tp + 0.5
    blink = 0.5 + 0.5 * math.sin((t - tp) * 2 * math.pi * (2.0 + 6.0 * ss(tr, th, t)))
    white = (2.5 * blink if lit else 0.0) + 14.0 * ss(th - 0.2, th, t) * (1 - ss(th + 0.2, th + 0.5, t))
    for e_ in E.tnt_glow:
        e_.default_value = white
    ob.location = p
    ob.matrix_world = Matrix.Translation(p) @ rot @ Matrix.Diagonal((s, s, s, 1.0))
    erase_set([ob], X_AXIS, t, th - 0.02, 0.5, band=0.22)        # the one erase rule, over 12 frames
    E.tnt_now = p


def sparks(E, t):
    tp = b("tnt_pull")
    th = b("tnt_gone")
    r = random.Random(3)
    for k, ob in enumerate(E.sparks6):
        if not (tp + 0.5 <= t < th) or not hasattr(E, "tnt_now"):
            ob.location = FAR
            continue
        per = r.uniform(0.25, 0.45)
        ph = r.uniform(0, per)
        u = ((t + ph) % per) / per
        cyc = int((t + ph) // per)
        rr = random.Random(k * 31 + cyc)
        d = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(0.6, 1.6))).normalized()
        ob.location = E.tnt_now + Vector((0, 0, 0.32)) + d * 0.5 * u + Vector((0, 0, -0.3 * u * u))
        s = 0.03 * (1 - u)
        ob.scale = (s, s, s)


def pixels(E, t, d_span):
    """Dead pixels rising off what the void erases (the dragon, the pickaxe, the wall, the TNT, the pad)."""
    pool = E.pix5
    used = 0
    rnd = random.Random(5)
    lo, hi = d_span
    jobs = [(b("dragon_gone") + 0.1, 1.05, lambda u_, r_: Vector((lerp(hi, lo, u_) + r_.uniform(-0.5, 0.5), DRAGON_C.y + r_.uniform(-2.0, 2.0),
                                                                     DRAGON_C.z + r_.uniform(-1.2, 1.6))), 26, 0.12),
            (b("wall_gone"), 1.2, lambda u_, r_: Vector((BARRIER_C.x + r_.uniform(-0.3, 0.3), BARRIER_C.y + r_.uniform(-2.2, 2.2),
                                                       lerp(0.0, 3.0, u_))), 16, 0.09)]
    if getattr(E, "portal_span", None):
        plo, phi = E.portal_span
        jobs.append((b("dragon_gone") + PORTAL_ERASE[0], PORTAL_ERASE[1],
                     lambda u_, r_: Vector((lerp(phi, plo, u_), 4.5, 1.0 + r_.uniform(0.0, 8.0))), 16, 0.1))
    if hasattr(E, "pick_fly"):
        pf = hit_point(E)
        jobs.append((b("pick_gone") + 4.0 / FPS, 0.3, lambda u_, r_, pf=pf: pf + Vector((0, r_.uniform(-0.3, 0.3), r_.uniform(-0.3, 0.3))), 8, 0.06))
    for t0, dur, where, n, sz in jobs:
        if not t0 <= t < t0 + dur + 1.0:
            continue
        for k in range(n):
            if used >= len(pool):
                break
            ob = pool[used]
            used += 1
            st = t0 + dur * rnd.uniform(0.0, 0.9)
            u = (t - st) / 1.0
            if not 0 <= u < 1:
                ob.location = FAR
                continue
            base = where((st - t0) / dur, rnd)
            E5._pix(ob, base + Vector((0, 0, 1.8 * u)), sz * (1 - u), k + t)
    for ob in pool[used:]:
        ob.location = FAR


def warp(E, t):
    """Patch charges: the sphere of cyan light swells from his chassis (its rim glowing), a thin shockwave races
    ahead of it; the frame blooms to cyan-white over the last 6 frames (the finish)."""
    sp, ring, lo = E.warp6
    t0, t1 = b("warp"), b("flash")
    if t < t0:
        for o in (sp, ring):
            o.location = FAR
        lo.data.energy = 0.0
        return
    c = Vector(E.PA.root.location)
    u = ss(t0, t1 + 0.1, t)
    r = 0.35 + 5.8 * u ** 2.2                                     # v3: encloses them, never reaches the lens
    sp.location = c
    sp.scale = (r, r, r)
    E.warp6_st[0].default_value = 0.7 + 1.3 * u              # they stay seen in it; the finish blooms
    w = ss(t0 + 0.35, t0 + 1.05, t)                               # the shockwave: out fast, fading as it goes
    ring.location = c if 0 < w < 1 else FAR
    rr = 0.5 + 6.5 * w                                            # v3: dies out short of the camera
    ring.scale = (rr, rr, rr)
    E.warp6_st[1].default_value = 0.45 * (1 - w)                # a faint haze bubble, no hard ring
    lo.location = c
    lo.data.energy = 300.0 + 2600.0 * u ** 2


# ------------------------------------------------------------------ Patch
def _patch_keys():
    T = b
    return [
        (0.0, P0),
        (T("void_in") + 0.4, P0),
        (T("void_in") + 1.6, P_NEAR),
        (T("bank"), P_NEAR),
        (T("bank") + 0.55, P_SCAN),                                # banks sharply forward at the edge
        (T("patch_correct") + 1.4, P_SCAN),
        (T("patch_correct", 1) + 0.2, P_BACK),
        (T("surge") + 0.5, P_BACK),
        (T("noob_copy") + 0.6, P_WARP),                            # whips between them, above their heads
    ]


def patch_pos(t):
    K = _patch_keys()
    if t <= K[0][0]:
        return K[0][1].copy()
    for i in range(len(K) - 1):
        if K[i][0] <= t < K[i + 1][0]:
            if (K[i + 1][1] - K[i][1]).length < 1e-3:
                return K[i][1].copy()
            u = ss(0, 1, (t - K[i][0]) / (K[i + 1][0] - K[i][0]))
            p0 = K[max(0, i - 1)][1]
            p3 = K[min(len(K) - 1, i + 2)][1]
            return _cr(p0, K[i][1], K[i + 1][1], p3, u)
    return K[-1][1].copy()


def scan_target(E, t):
    """Patch_ScanTarget: a point sliding along the wall's crackling magenta edge, south of him (so he faces 3/4 to
    the camera while he scans it)."""
    s0 = b("bank") + 0.5
    y = -4.6 + 1.4 * math.sin((t - s0) * 0.9)
    z = 2.0 + 1.0 * math.sin((t - s0) * 1.7)
    return face_edge(E, t, y, z)


def patch(E, t):
    from patch import set_patch
    P = E.PA
    p = patch_pos(t)
    dt = 0.04
    v = (patch_pos(t + dt) - patch_pos(t - dt)) / (2 * dt)
    a = (patch_pos(t + dt) - 2 * p + patch_pos(t - dt)) / (dt * dt)
    bob = 0.05 * math.sin((E.T5 + t) * 2.4) + 0.02 * math.sin((E.T5 + t) * 5.3 + 1)
    cam = Vector(E.cam_loc_now)
    N_ = Vector(E.N.root.location) + Vector((0, 0, 1.3))
    scanning = b("bank") + 0.5 <= t < b("patch_correct") + 1.6
    tgt = N_
    if t < b("bank"):
        tgt = void_look(t)
        if b("steve_stop") <= t:
            tgt = N_
        if b("windup") <= t < b("blink"):
            tgt = getattr(E, "pick_fly", E.pick6).matrix_world.to_translation() if t >= b("throw") else Vector(E.S.holder.location) + Vector((0, 0, 1.4))
        if b("build_wall") <= t < b("disbelief"):
            tgt = BARRIER_C
        if b("tnt_throw") <= t < b("whip"):
            tgt = getattr(E, "tnt_now", N_)
    if scanning:
        tgt = scan_target(E, t)
    if b("patch_correct") + 1.6 <= t:                              # rotates back toward them
        tgt = N_
    if b("surge") <= t:
        tgt = face_edge(E, t, -2.0, 1.0) if t < b("noob_copy") + 0.3 else N_
    if v.length > 0.8:
        tgt = p + v * 2
    to = tgt - p
    yaw = _yaw(Vector((to.x, to.y, 0)))
    if v.length <= 0.8:                                            # 3/4 to the camera: his eye always reads
        tc = cam - p
        yaw = yaw + _wrap(_yaw(Vector((tc.x, tc.y, 0))) - yaw) * (0.45 if scanning else 0.3)
    fw = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
    side = Vector((-fw.y, fw.x, 0))
    pitch = _clamp(-a.dot(fw) * 0.9 - v.dot(fw) * 4.0, -20, 20)
    roll = _clamp(a.dot(side) * 0.9, -20, 20)
    if scanning:
        pitch += 10.0
    P.root.location = p + Vector((0, 0, bob))
    P.root.rotation_euler = (math.radians(pitch), math.radians(roll), math.radians(yaw))
    P.root.scale = (1, 1, 1)
    for side_, sx in (("l", -1), ("r", 1)):
        P.fins[side_].rotation_euler = (math.radians(8 * math.sin(t * 9 + sx) + pitch * 0.6), 0, 0)
    talk = 0.0
    f = int(round(t * FPS))
    mo = E.mouth.get("patch", {})
    if mo.get(f):
        talk = mo[f].get("m_o", 0.0)
    per = 2.8
    ph = (E.T5 + t + 0.9) % per
    blink = math.exp(-((ph - 0.06) / 0.04) ** 2)
    vals = {"open": max(0.05, 1 - blink), "look_x": 0.0, "look_y": 0.0, "squint": 0.0, "wide": 0.9, "glitch": 0.0,
            "scan": 0.0, "smile": 0.0, "sad": 0.0}
    if t >= b("tnt_gone"):
        vals.update({"wide": 0.6, "squint": 0.2})
    if scanning:
        vals.update({"scan": 1.0, "wide": 0.5, "squint": 0.35})
    if b("patch_correct") <= t:                                    # the eye narrows with dread
        vals.update({"squint": 0.55, "wide": 0.2, "sad": 0.25})
        vals["open"] = max(0.05, 1 - blink) * (0.8 + 0.12 * talk)
    if b("surge") <= t:                                            # dilates wide
        vals.update({"squint": 0.0, "wide": 1.0, "sad": 0.0, "open": 1.0})
    if b("warp") <= t:
        vals["glitch"] = 0.5 if f % 2 else 0.2
    set_patch(P, vals)
    P.glow.data.energy = 12.0 + 60.0 * ss(b("warp"), b("flash"), t)
    P.beam.location = FAR                                          # the old striped beam: never
    P.beam.hide_render = True
    if scanning:                                                   # a subtle translucent wireframe cone, eye to edge
        bpy.context.view_layer.update()
        o = P.root.matrix_world @ Vector((0, -0.55 * 0.42, 0.02 * 0.42))
        tg = scan_target(E, t)
        d = o - tg
        q = d.to_track_quat("Z", "Y")
        rad = 0.55
        E.cone6.matrix_world = Matrix.Translation((o + tg) / 2) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((rad, rad, d.length, 1.0))
        s0 = b("bank") + 0.5
        E.cone6_op.default_value = ss(s0, s0 + 0.25, t) * (1 - ss(b("patch_correct") + 1.35, b("patch_correct") + 1.6, t)) \
            * (0.85 + 0.15 * math.sin(t * 31))
    else:
        E.cone6.location = FAR


# ------------------------------------------------------------------ the bodies: no broken necks
HEAD_LIM = 32.0                          # a head never turns further than this from the chest: the body turns


def _settle(yaw, p, look_at, h, pz, lim=HEAD_LIM, up=26.0):
    """The body takes what the neck can't: past `lim` the chest/feet turn toward the look, and a steep look up is
    shared with the chest leaning back. Returns (yaw, head_turn, head_nod)."""
    want = _face_to(p, look_at)
    diff = _wrap(want - yaw)
    if abs(diff) > lim:
        yaw = yaw + diff - math.copysign(lim, diff)
    tl, nd = _look(yaw, p, look_at, h=h, lim=lim)
    if nd < -up:
        pz["chest_lean"] = pz.get("chest_lean", 0) + 0.45 * (nd + up)
        nd = -up
    return yaw, tl, max(-up, min(30.0, nd))


# ------------------------------------------------------------------ the Noob
def noob(E, t):
    from ep09_new import NF
    p, yaw = N0.copy(), _face_to(N0, Vector((4.0, -1.0, 0)))
    face = dict(NF["scared"])
    pz = {"arm_sl": {"out": 25, "fwd": 25}, "arm_sr": {"out": 20, "fwd": 20}, "chest_lean": -6}
    S_ = Vector(E.S.holder.location) + Vector((0, 0, 1.4))
    look_at = void_look(t) if t >= b("void_in") else Vector((10.0, -1.0, 3.0))
    WORRY = {"both_to": -0.4, "both_ti": 0.15, "both_h": 1.75, "both_bi": 0.45, "both_bm": 0.2, "m_arch": 0.22}
    if t < b("void_in") + 0.5:                                     # Ep5's last instant: scared, to Steve
        yaw = _face_to(N0, Vector(E5.STEVE_D))
        look_at = S_
        k = ss(b("void_in"), b("void_in") + 0.5, t)
        yaw = lerp(yaw, _face_to(N0, Vector((4.0, -1.0, 0))), k)
    elif t < b("resolve"):                                         # up at the wall's crest and the dragon going
        look_at = void_look(t) if not (b("dragon_gone") <= t < b("noob_delete")) else DRAGON_C
        pz["chest_lean"] = -10
        pz["arm_sl"] = {"fwd": 35, "out": 30, "elbow": 25}
        pz["arm_sr"] = {"fwd": 25, "out": 22, "elbow": 15}
        if b("noob_delete") - 0.1 <= t < b("noob_delete", 1) + 0.1:
            face = dict(NF["shout"])
            look_at = void_look(t)
            pz["arm_sl"] = {"fwd": 75, "out": 35, "elbow": 15}       # pointing at it
    elif t < b("raise"):                                           # watching Steve: the throw
        look_at = S_ if t < b("throw") else getattr(E, "pick_fly", E.pick6).matrix_world.to_translation()
        yaw = _face_to(N0, Vector(E.S.holder.location)) * 0.5 + _face_to(N0, Vector((4.0, -1.0, 0))) * 0.5
        face = dict(WORRY)
        pz["arm_sl"] = {"fwd": 20, "out": 18, "elbow": 30}
        pz["arm_sr"] = {"fwd": 15, "out": 15, "elbow": 15}
        if t >= b("pick_gone"):
            face = dict(NF["shock"])
        if t >= b("steve_pick"):
            look_at = S_
            face = dict(WORRY)
    else:
        # to the terrace's east edge; the hammer up: "Wall!"
        k = ss(b("raise") - 0.1, b("raise") + 0.55, t)       # v3: the run seen in the shot, not across the cut
        p = N0.lerp(N_EDGE, k)
        yaw = _face_to(p, Vector((4.0, -0.5, 0)))
        if 0.05 < k < 0.95:
            _run(pz, t, b("raise") - 0.1, 2.0, k=0.45, steve=False)
        look_at = BARRIER_C + Vector((0, 0, 0.5))
        if t < b("wall_gone"):
            face = dict(NF["happy"]) if b("noob_wall") - 0.1 <= t else dict(WORRY)
            if t < b("build_wall"):                                # the hammer raised
                r_ = ss(b("raise"), b("noob_wall"), t)
                pz["arm_sr"] = {"fwd": 40 + 120 * r_, "out": 15, "elbow": 30 * r_}
                pz["chest_lean"] = -6 * r_
                if b("noob_wall") <= t:
                    face = dict(NF["shout"])
            else:
                E5._swing(pz, t, b("build_wall"))
                pz["chest_lean"] = pz.get("chest_lean", 0)
                face = dict(NF["happy"])
                if t >= b("glide"):                                 # the confident grin, then the void glides in
                    face = dict(NF["happy"]) if t < b("glide") + 0.35 else dict(WORRY)
        elif t < b("tnt_pull"):                                    # the grin drops to pure disbelief
            face = dict(NF["shock"])
            dn = ss(b("disbelief"), b("disbelief") + 0.4, t)
            pz["arm_sr"] = {"fwd": lerp(45, 12, dn), "out": 14, "elbow": lerp(25, 10, dn)}
            pz["arm_sl"] = {"fwd": 15, "out": 15, "elbow": 15}
            pz["chest_lean"] = -4 + 6 * dn
            if b("steve_nowall") <= t:
                look_at = S_
        elif t < b("bank"):                                        # the TNT: watching it fly; it is snatched; to Steve
            face = dict(WORRY)
            look_at = getattr(E, "tnt_now", S_) if b("tnt_throw") <= t < b("tnt_gone") + 0.6 else S_
            pz["arm_sl"] = {"fwd": 25, "out": 20, "elbow": 35}
            pz["arm_sr"] = {"fwd": 15, "out": 15, "elbow": 15}
            if b("tnt_gone") <= t:
                face = dict(NF["shock"])
            if b("whip") <= t:                                     # whips his head to Steve (head, then shoulders)
                look_at = S_
                yaw = lerp(yaw, _face_to(p, Vector(E.S.holder.location)), ss(b("whip") + 0.1, b("whip") + 0.5, t) * 0.6)
                face = dict(NF["shout"]) if b("noob_boom") <= t < b("noob_boom", 1) else dict(NF["shock"])
                pz["arm_sl"] = {"fwd": 55, "out": 35, "elbow": 30}
                pz["arm_sr"] = {"fwd": 40, "out": 30, "elbow": 25}
        elif t < b("hush"):                                        # Patch's scan; listening, scared
            look_at = Vector(E.PA.root.location)
            yaw = _face_to(p, Vector((4.0, -1.5, 0)))
            face = dict(WORRY)
            pz["arm_sl"] = {"fwd": 22, "out": 14, "elbow": 35}
            pz["arm_sr"] = {"fwd": 12, "out": 14, "elbow": 15}
        elif t < b("surge"):                                       # hunched, leaning to the abyss; a tiny wave: "...Hi?"
            ln = ss(b("hush") + 0.1, b("noob_hi"), t)
            yaw = _face_to(p, Vector((4.0, -1.0, 0)))
            look_at = face_edge(E, t, -1.0, 2.0)
            face = dict(WORRY)
            face.update({"both_bi": 0.6, "both_bm": 0.3, "m_arch": 0.25, "m_o": 0.0})
            pz["chest_lean"] = 9 * ln
            pz["head_nod"] = 3 * ln
            # the left hand lifts, trembling, to chest height; two small hesitant waves on the word
            lift = ss(b("hush") + 0.4, b("noob_hi") - 0.1, t) * (1 - ss(b("listen") + 0.5, b("listen") + 1.1, t))
            wv = math.sin((t - b("noob_hi")) * 2 * math.pi * 2.2) * ss(b("noob_hi") - 0.05, b("noob_hi") + 0.15, t) \
                * (1 - ss(b("noob_hi", 1) - 0.2, b("noob_hi", 1) + 0.2, t))
            tremble = 1.6 * math.sin(t * 2 * math.pi * 9.0) + 0.8 * math.sin(t * 2 * math.pi * 13.0 + 1)
            pz["arm_sl"] = {"fwd": 15 + 20 * lift, "out": 10 + 28 * lift + 7 * wv * lift + tremble * lift, "elbow": 20 + 30 * lift}
            pz["arm_sr"] = {"fwd": 8, "out": 8, "elbow": 12}       # the hammer down at his side, out of the shot
            if b("void_hi") + 1.15 <= t:                            # it answered: frozen, wide eyes
                face = {"both_to": -0.45, "both_ti": 0.3, "both_h": 1.9, "both_w": 1.05, "both_ps": 0.7, "both_bi": 0.7,
                        "m_arch": 0.2, "m_o": 0.12}
                pz["chest_lean"] = 3
        else:                                                      # the surge: he stumbles back; "It's copying me!"
            k = ss(b("surge") + 0.2, b("surge") + 0.9, t)
            p = N_EDGE.lerp(N_BACK, k)
            yaw = _face_to(p, Vector((4.0, -1.5, 0)))
            look_at = face_edge(E, t, -2.0, 1.0)
            if 0.05 < k < 0.95:
                _run(pz, t, b("surge") + 0.2, -1.6, k=0.45, steve=False)
            pz["chest_lean"] = -10
            pz["arm_sl"] = {"fwd": 60, "out": 35, "elbow": 40}      # arms up, guarding
            pz["arm_sr"] = {"fwd": 45, "out": 30, "elbow": 30}
            face = dict(NF["scared"])
            if b("noob_copy") - 0.1 <= t < b("noob_copy", 1) + 0.1:
                face = dict(NF["shout"])
            tw = ss(b("noob_copy") - 0.2, b("noob_copy") + 0.2, t)   # v3: he turns to Steve, who has him
            if tw > 0:
                st_ = Vector(E.S.holder.location)
                yaw = lerp(yaw, _face_to(p, st_), 0.55 * tw)
                look_at = look_at.lerp(st_ + Vector((0, 0, 1.6)), tw)
                pz["arm_sl"] = {"fwd": lerp(60, 35, tw), "out": lerp(35, 30, tw), "elbow": 40}
            if b("patch_hold") <= t:
                look_at = Vector(E.PA.root.location)
    yaw, tl, nd = _settle(yaw, p, look_at, 1.4, pz)
    pz["head_turn"], pz["head_nod"] = tl, nd + pz.get("head_nod", 0)
    pz.pop("shoulders", None)
    E.arm_sr_fwd6 = pz.get("arm_sr", {}).get("fwd", 20.0)
    pz = life(E, "noob", pz, face, t, 1.6)
    M.set_noob(E, p, yaw, pz, face, t)


# ------------------------------------------------------------------ Steve
def steve_pos(t):
    """Steve on the grey pad (a step back when the wall goes); after Patch's warning he backs off the pad, round
    the Noob's front (well clear of him), to the terrace west of him."""
    p = S0.copy()
    p = p + Vector((-0.45, 0.1, 0)) * ss(b("wall_gone") + 0.05, b("wall_gone") + 0.45, t) \
        * (1 - ss(b("tnt_pull") - 0.3, b("tnt_pull") + 0.1, t))
    k = ss(b("patch_stop") + 0.35, b("patch_stop", 1) + 0.6, t)
    if k > 0:
        a_, c_ = S0, S_T
        q = Vector(((1 - k) ** 2 * a_.x + 2 * (1 - k) * k * (2 * S_WAY.x - (a_.x + c_.x) / 2) + k * k * c_.x,
                    (1 - k) ** 2 * a_.y + 2 * (1 - k) * k * (2 * S_WAY.y - (a_.y + c_.y) / 2) + k * k * c_.y, 0.0))
        hop = max(0.0, min(1.0, (-2.9 - q.x) / 1.2))              # the gap between the pad and the terrace: a hop
        q.z = 0.35 * math.sin(math.pi * hop)
        p = q
    g = ss(b("surge") + 0.1, b("surge") + 0.6, t)               # v3: the lunge to the Noob
    if g > 0:
        p = p.lerp(S_GRAB, g)
    return p, k


def steve(E, t):
    from ep09_new import SF
    p, walk = steve_pos(t)
    east = Vector((6.0, -1.0, 0))
    yaw = _face_to(p, east)
    face = dict(SF["scared"])
    look_at = void_look(t) if t >= b("void_in") else Vector(E.N.root.location) + Vector((0, 0, 1.0))
    pz = {"arm_sr": {"fwd": 18, "out": 22, "elbow": 20}, "arm_sl": {"fwd": 15, "out": 20, "elbow": 25}, "hips_drop": 0.02}
    N_ = Vector(E.N.root.location) + Vector((0, 0, 1.0))
    GRIM = {"both_to": -0.3, "both_tm": -0.35, "both_ti": -0.25, "bb_raise": -0.25, "bb_tilt": 0.35, "m_arch": 0.1}
    breathe = 1.2 * math.sin(t * 2 * math.pi * 0.35)
    if t < b("void_in") + 0.6:                                     # Ep5's end: to the Noob, then the wall turns his head
        yaw = lerp(_face_to(p, N_), _face_to(p, east), ss(b("void_in") + 0.2, b("void_in") + 0.9, t))
        face = dict(SF["flat"]) if t < b("void_in") else dict(SF["stunned"])
    elif t < b("resolve"):
        look_at = void_look(t) if not (b("dragon_gone") <= t < b("noob_delete")) else DRAGON_C
        face = dict(SF["scared"])
        pz["chest_lean"] = -4
    elif t < b("windup"):                                         # the gaze lowers from the sky to the horizon; stance
        dn = ss(b("resolve") - 0.1, b("resolve") + 0.7, t)
        look_at = DRAGON_C.lerp(face_edge(E, t, -1.0, 1.9), dn)
        st = ss(b("resolve") + 0.5, b("steve_stop"), t)
        face = dict(SF["stunned"]) if t < b("resolve") + 0.5 else dict(GRIM)
        # the pickaxe low at his right side, angled forward and out: never near his head
        pz["arm_sr"] = {"fwd": 18 + 10 * st, "out": 22 + 10 * st, "elbow": 15 + 10 * st}
        pz["arm_sl"] = {"fwd": 15 + 25 * st, "out": 20 - 8 * st, "elbow": 25 + 40 * st}
        pz["hips_drop"] = 0.02 + 0.05 * st
        pz["chest_lean"] = 4 * st + breathe
        if t >= b("steve_stop"):
            look_at = face_edge(E, t, -1.0, 1.9)
    elif t < b("blink"):                                          # the wind-up (arm out wide, behind), the throw
        face = dict(GRIM)
        look_at = face_edge(E, t, -1.0, 3.0)
        w = ss(b("windup"), b("windup") + 0.8, t)
        th = ss(b("throw") - 0.02, b("throw") + 0.2, t)
        pz["arm_sr"] = {"fwd": lerp(lerp(28, 165, w), 70, th), "out": lerp(lerp(32, 48, w), 20, th),
                        "elbow": lerp(lerp(25, 55, w), 5, th)}
        pz["arm_sl"] = {"fwd": lerp(40 + 25 * w, 75, th), "out": lerp(12 + 10 * w, 25, th), "elbow": lerp(65 * (1 - w), 10, th)}
        pz["chest_twist"] = lerp(lerp(0, -30, w), 18, th)
        pz["chest_lean"] = lerp(lerp(4, -8, w), 18, th)
        pz["hips_drop"] = 0.07 + 0.06 * th
        if t >= b("throw") + 0.6:                                  # the follow-through settles; he watches it
            k = ss(b("throw") + 0.6, b("pick_gone"), t)
            pz["chest_lean"] = lerp(18, 4, k)
            pz["chest_twist"] = lerp(18, 0, k)
            pz["arm_sr"] = {"fwd": lerp(70, 25, k), "out": 18, "elbow": 15}
            pz["hips_drop"] = lerp(0.13, 0.04, k)
            look_at = getattr(E, "pick_fly", E.pick6).matrix_world.to_translation() if hasattr(E, "pick_fly") else look_at
        if t >= b("pick_gone") + 0.2:
            face = dict(SF["stunned"])
    elif t < b("raise"):                                          # a stunned blink; he stares down at his empty hands
        look_at = face_edge(E, t, -1.0, 3.0)
        face = dict(SF["stunned"])
        hd = ss(b("blink") + 0.3, b("steve_pick") + 0.2, t)
        fw = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
        if hd > 0:
            look_at = look_at.lerp(p + fw * 0.55 + Vector((0, 0, 0.95)), hd)
            pz["arm_sr"] = {"fwd": 18 + 4 * hd, "out": 22 - 10 * hd, "elbow": 20 + 35 * hd, "twist": 25 * hd}
            pz["arm_sl"] = {"fwd": 15 + 7 * hd, "out": 20 - 8 * hd, "elbow": 25 + 30 * hd, "twist": 25 * hd}
            pz["head_nod"] = 10 * hd
            face = {"both_to": -0.25, "both_ti": 0.1, "bb_raise": 0.15, "bb_tilt": -0.3, "m_arch": 0.15}
            pz["chest_lean"] = 6 * hd + breathe
    elif t < b("tnt_pull"):                                       # the Noob's wall: brace, then recoil; "...No wall."
        look_at = N_ if t < b("build_wall") else BARRIER_C + Vector((0, 0, 0.5))
        yaw = lerp(_face_to(p, N_), _face_to(p, east), ss(b("build_wall") - 0.2, b("build_wall") + 0.3, t))
        face = dict(SF["flat"])
        pz["chest_lean"] = breathe
        br = ss(b("build_wall") + 0.25, b("build_wall") + 0.45, t) * (1 - ss(b("build_wall") + 0.8, b("glide") + 0.3, t))
        if br > 0:                                                # the wall drops in: he braces (guard up, knees in)
            pz["arm_sr"] = {"fwd": 18 + 45 * br, "out": 22 + 8 * br, "elbow": 20 + 70 * br}
            pz["arm_sl"] = {"fwd": 15 + 50 * br, "out": 20 + 8 * br, "elbow": 25 + 75 * br}
            pz["hips_drop"] = 0.02 + 0.12 * br
            pz["chest_lean"] = -8 * br + breathe
            face = dict(SF["stunned"])
        if b("glide") <= t:
            look_at = face_edge(E, t, -1.0, 2.2)
        rc = ss(b("wall_gone") + 0.05, b("wall_gone") + 0.4, t) * (1 - ss(b("wall_gone") + 0.9, b("disbelief") + 0.3, t))
        if rc > 0:                                                # it erases: he recoils, a step back, arms up
            pz["arm_sr"] = {"fwd": 18 + 40 * rc, "out": 22 + 18 * rc, "elbow": 20 + 50 * rc}
            pz["arm_sl"] = {"fwd": 15 + 45 * rc, "out": 20 + 18 * rc, "elbow": 25 + 55 * rc}
            pz["chest_lean"] = -12 * rc + breathe
            pz["hips_drop"] = 0.02 + 0.06 * rc
            face = dict(SF["stunned"])
            look_at = BARRIER_C + Vector((0, 0, 1.0 + 1.5 * rc))
        if b("steve_nowall") - 0.25 <= t:                         # deadpan, to the Noob; a 3-frame blink, breathing
            look_at = N_ + Vector((0, 0, 0.3))
            yaw = lerp(_face_to(p, east), _face_to(p, N_), 0.55 * ss(b("steve_nowall") - 0.4, b("steve_nowall"), t))
            face = dict(SF["flat"])
            face.update({"both_to": -0.18, "both_tm": -0.2, "both_ti": -0.15})   # deadpan, eyes still open to us
            fb = int(round((t - b("steve_nowall") + 0.08) * FPS))
            if 0 <= fb < 3:
                for kk in ("both_to", "both_tm", "both_ti"):
                    face[kk] = -1.0
            pz["arm_sr"] = {"fwd": 15, "out": 18, "elbow": 15}
            pz["arm_sl"] = {"fwd": 12, "out": 18, "elbow": 20}
            pz["head_tilt"] = 0.0
    elif t < b("bank"):                                           # the TNT: from his side, lit, an athletic overhand
        look_at = face_edge(E, t, -1.0, 2.5)
        face = dict(GRIM)
        pull = ss(b("tnt_pull"), b("tnt_pull") + 0.3, t) * (1 - ss(b("tnt_pull") + 0.3, b("tnt_pull") + 0.6, t))
        hold_ = ss(b("tnt_pull") + 0.3, b("tnt_pull") + 0.6, t)
        w = ss(b("tnt_throw") - 0.35, b("tnt_throw") + 0.05, t)
        th = ss(b("tnt_throw") + 0.05, b("tnt_throw") + 0.25, t)
        # held out at waist height, forward and to the side (never at his face); then up and back, and over
        pz["arm_sr"] = {"fwd": lerp(lerp(-20 * pull + 45 * hold_, 175, w), 65, th), "out": lerp(26 + 10 * pull + 6 * hold_, 40, w) if th == 0 else lerp(40, 18, th),
                        "elbow": lerp(lerp(15 + 20 * hold_, 70, w), 5, th)}
        pz["arm_sl"] = {"fwd": lerp(25 + 20 * hold_, 85, w) if th == 0 else lerp(85, 20, th), "out": 18, "elbow": lerp(30, 10, w)}
        pz["chest_twist"] = lerp(lerp(-8 * pull, -32, w), 22, th)
        pz["chest_lean"] = lerp(lerp(breathe, -10, w), 22, th)
        pz["hips_drop"] = 0.03 + 0.06 * w + 0.06 * th
        if b("tnt_throw") + 0.4 <= t:
            k = ss(b("tnt_throw") + 0.4, b("tnt_throw") + 1.0, t)
            pz["arm_sr"] = {"fwd": lerp(65, 22, k), "out": 20, "elbow": 15}
            pz["arm_sl"] = {"fwd": lerp(20, 15, k), "out": 18, "elbow": 20}
            pz["chest_twist"] = lerp(22, 0, k)
            pz["chest_lean"] = lerp(22, 3, k)
            pz["hips_drop"] = lerp(0.15, 0.03, k)
            look_at = getattr(E, "tnt_now", look_at)
        if b("tnt_gone") <= t:
            face = dict(SF["stunned"])
            look_at = face_edge(E, t, -1.0, 3.0)
        if b("whip") + 0.2 <= t:
            look_at = N_
            face = dict(SF["flat"])
    else:                                                         # Patch: Steve steps back in alarm, then backs off
        face = dict(SF["worried"])
        look_at = Vector(E.PA.root.location)
        al = ss(b("patch_stop") - 0.05, b("patch_stop") + 0.25, t) * (1 - ss(b("patch_stop") + 0.6, b("patch_stop") + 1.2, t))
        pz["chest_lean"] = -12 * al + breathe
        pz["arm_sr"] = {"fwd": 18 + 40 * al, "out": 22 + 12 * al, "elbow": 20 + 55 * al}
        pz["arm_sl"] = {"fwd": 15 + 45 * al, "out": 20 + 12 * al, "elbow": 25 + 60 * al}
        if al > 0.3:
            face = dict(SF["stunned"])
        if 0.03 < walk < 0.97:                                    # walking back off the pad (his eyes on the edge)
            _run(pz, t, b("patch_stop") + 0.35, 1.4, k=0.35)
            nxt, _ = steve_pos(t + 0.05)
            mv = nxt - p
            if mv.length > 1e-4:
                yaw = _face_to(p, p + mv)
        elif walk >= 0.97:
            yaw = _face_to(p, east)
        if b("patch_correct") <= t:
            look_at = Vector(E.PA.root.location) if t < b("patch_correct") + 1.6 else face_edge(E, t, -1.0, 2.0)
        if b("hush") <= t:                                         # the Noob leans to the abyss: a hand half out
            look_at = N_
            face = dict(SF["scared"])
            pz["arm_sl"] = {"fwd": 30, "out": 20, "elbow": 30}
        if b("void_hi") + 1.15 <= t:
            look_at = face_edge(E, t, -1.0, 2.0)
            face = dict(SF["scared"])
        if b("surge") <= t:                                        # v3: he lunges, grabs the Noob's shoulder, braces
            g = ss(b("surge") + 0.1, b("surge") + 0.6, t)
            look_at = N_ if t < b("patch_hold") else Vector(E.PA.root.location)
            if g < 0.97:
                _run(pz, t, b("surge") + 0.1, 1.2, k=0.4)
            nb = Vector(E.N.root.location)
            yaw = _face_to(p, nb.lerp(nb + Vector((1.0, -0.6, 0)), 0.35))
            pz["arm_sl"] = {"fwd": lerp(30, 82, g), "out": lerp(20, 6, g), "elbow": lerp(30, 12, g)}
            pz["arm_sr"] = {"fwd": 45 * g, "out": 22 + 10 * g, "elbow": 20 + 40 * g}
            pz["chest_lean"] = -9 * ss(b("surge") + 0.5, b("surge") + 0.8, t) + 0.6 * breathe
            pz["hips_drop"] = 0.04 + 0.1 * g
            face = dict(SF["scared"])
    yaw, tl, nd = _settle(yaw, p, look_at, 1.6, pz)
    pz["head_turn"], pz["head_nod"] = tl, nd + pz.get("head_nod", 0)
    pz = life(E, "steve", pz, face, t, 2.7)
    M.set_steve(E, p, yaw, pz, face, t)
    if os.environ.get("EP6_DEBUG"):
        print("DBG steve", round(t, 2), {k: v for k, v in pz.items() if k.startswith(("head", "chest"))}, tuple(round(c, 2) for c in look_at))


# ------------------------------------------------------------------ one frame
def apply(E, t):
    prepare(E)
    _use(E, 5)
    E5.apply(E, E.T5)                                             # Ep5's last instant: the world as it was left
    _use(E, 6)
    _hide_leftovers(E, t)
    E._t_now = t
    name, t0, t1 = which(t)
    E.cam_loc_now = _cam(E, t, name, t0, t1)[0]
    void_shape(E, t)
    light(E, t)
    d_span = dragon(E, t)
    pads(E, t)
    patch(E, t)
    steve(E, t)
    noob(E, t)
    bpy.context.view_layer.update()
    pickaxe(E, t)
    hammer(E, t)
    barrier(E, t)
    tnt(E, t)
    sparks(E, t)
    debris(E, t)
    edge_voxels(E, t)
    ripple(E, t)
    warp(E, t)
    gizmo(E, t)
    E.scanp.location = FAR
    pixels(E, t, d_span)
    camera(E, t, name, t0, t1)
    E2.set_wash(E, 0.0)                                           # the flash: a cyan-white bloom in the finish


# ------------------------------------------------------------------ the camera
# v3 (the creator on v2, 2026-12-12: "look at ep 1 v10 look at how it was built cinematic dynamics and shots"): shot
# the way Episode 1 v10 is: every beat its own lens and move, low hero push-ins, a whip-pan, an over-the-shoulder,
# face close-ups at f/2.8-4 focused on the eyes, a shake burst and hit-stop on every impact; no locked wide.
HITS = (("pick_gone", 0.0, 1.4), ("build_wall", 0.6, 1.8), ("surge", 0.05, 1.6), ("flash", 0.0, 1.2))


def hits():
    return [(b(beat) + off, amp) for beat, off, amp in HITS]


def noob_p(t):
    """Where the Noob stands (time only; the same path noob() poses him on)."""
    if t < b("raise"):
        return N0.copy()
    if t < b("surge"):
        return N0.lerp(N_EDGE, ss(b("raise") - 0.1, b("raise") + 0.55, t))
    return N_EDGE.lerp(N_BACK, ss(b("surge") + 0.2, b("surge") + 0.9, t))


def tnt_path(E, t):
    """Where the TNT is (time only, tnt()'s own path); held where the void snatched it."""
    th, tr = b("tnt_gone"), b("tnt_throw") + 0.18
    p0 = E.tnt_rel
    if t < tr:
        return p0.copy()
    p1 = face_edge(E, th, p0.y + 0.3, 2.6)
    u = min(1.0, (t - tr) / (th - tr))
    return p0.lerp(p1, u) + Vector((0, 0, 3.2 * 4 * u * (1 - u)))


def heads(E):
    """(Steve's head, the Noob's head, Patch's centre) from the posed rigs."""
    hs = M.P6._head(E.S.face, E.S.holder)
    hn = M.P6._head(E.N.face)
    hp = Vector(E.PA.root.location) + Vector((0, 0, 0.35))
    return hs, hn, hp


def camera(E, t, shot, t0, t1):
    from ep10_p2_omg import handheld
    bpy.context.view_layer.update()
    loc, look, lens, fstop, focus, shake = _cam(E, t, shot, t0, t1, posed=True)
    y1, p1, r1 = handheld(E.T5 + t, shake)
    for th, amp in hits():                                        # the burst: a 6-frame shake on each impact
        if th <= t < th + 6.0 / FPS:
            k = 1.0 - (t - th) / (6.0 / FPS)
            rr = random.Random(int(t * FPS) * 7 + 3)
            y1 += amp * k * rr.uniform(-1, 1)
            p1 += amp * k * rr.uniform(-1, 1)
            r1 += 0.5 * amp * k * rr.uniform(-1, 1)
    E.cam.location = loc
    E.cam.rotation_mode = "QUATERNION"
    E.cam.rotation_quaternion = M.P6.look_quat(look - loc) @ Quaternion((0, 1, 0), math.radians(y1)) \
        @ Quaternion((1, 0, 0), math.radians(p1)) @ Quaternion((0, 0, 1), math.radians(r1))
    E.cam.data.lens = lens
    E.cam.data.dof.use_dof = fstop < 30
    E.cam.data.dof.focus_distance = (look - loc).length if focus is None else (focus - loc).length
    E.cam.data.dof.aperture_fstop = fstop
    S_ = Vector(E.S.holder.location)
    N_ = Vector(E.N.root.location)
    near = [v for v in (S_, N_) if v.z > -100 and (v - loc).length < 25]
    tgt = (sum(near, Vector()) / len(near) + Vector((0, 0, 1.3))) if near else look
    E.key.location = loc + (tgt - loc) * 0.3 + Vector((0.5, 0, 1.4))
    E.key.rotation_euler = (tgt - E.key.location).to_track_quat("-Z", "Y").to_euler()
    E.key.data.energy = 260.0 * (1 - 0.35 * ss(b("bank"), b("hush"), t))


def _c(x, y, z):
    return Vector((x, y, z))


def _cam(E, t, shot, t0, t1, posed=False):
    """(location, look-at, lens mm, f-stop, focus point or None, handheld). The location is time only (Patch turns
    to it before the rigs are posed); the look and the focus follow the posed heads when `posed`."""
    u = ss(t0, t1, t) if t1 < 1e8 else ss(t0, t0 + 3, t)
    S_ = steve_pos(t)[0]
    N_ = noob_p(t)
    if posed:
        hs, hn, hp = heads(E)
    else:
        hs, hn, hp = S_ + _c(0, 0, 1.65), N_ + _c(0, 0, 1.75), patch_pos(t)
    if shot == "s0":                                              # Ep5 v2's last wide: a slow creep in (continuity)
        q = E.cam_end5
        k = ss(t0, t0 + 3.5, t)
        return q[0] + (q[1] - q[0]).normalized() * 0.9 * k, q[1], q[2], 30, None, 0.05
    if shot == "s1":                                              # 28 mm low from the south, tilting up: Steve's profile
        k = ss(t0, t1, t)                                         # left, the dragon AND the portal erased together
        loc = _c(-1.8, -9.0, 0.9).lerp(_c(-1.5, -8.2, 1.0), k)
        look = _c(0.0, 2.5, 4.0).lerp(_c(0.0, 2.5, 5.6), ss(b("dragon_gone") + 0.3, b("dragon_gone") + 1.5, t))
        return loc, look, 24, 30, None, 0.12
    if shot == "s1n":                                             # 50 mm on the Noob's front 3/4, a slow push, f/2.8
        loc = N0 + _c(2.7, -1.75, 1.55).lerp(_c(2.25, -1.45, 1.6), u)
        return loc, hn + _c(0, 0, -0.12), 50, 2.8, hn, 0.06
    if shot == "s2":                                              # 50 mm MCU Steve, pushing in: "Then we stop it."
        loc = S0 + _c(2.9, -2.2, 1.55).lerp(_c(2.35, -1.75, 1.6), u)
        return loc, hs + _c(0, 0, -0.15), 50, 2.8, hs, 0.05
    if shot == "s3a":                                             # 28 mm low hero push-in, side-on: the wind-up against
        loc = S0 + _c(0.6, -3.3, 0.45).lerp(_c(0.5, -2.6, 0.5), u)   # the void's bright edge (right of frame)
        look = S0 + _c(0.9, 0.0, 1.5)
        return loc, look, 28, 4.0, hs, 0.06
    if shot == "s3b":                                             # 35 mm side-on, panning with the pickaxe's arc
        f = getattr(E, "pick_fly", None)
        pk = f.matrix_world.to_translation() if (posed and f is not None and f.location.z > -100) else None
        tr = b("throw") + 0.14
        loc = _c(2.0, -10.2, 1.9).lerp(_c(2.8, -10.0, 2.0), u)
        look = S0 + _c(1.0, 0, 1.6)
        if pk is not None and t >= tr:
            look = look.lerp(pk, ss(tr, tr + 0.18, t))
        return loc, look, 35, 30, None, 0.08
    if shot == "s3h":                                             # 40 mm on the hit: freeze, shake, checker dissolve
        ph = hit_point(E)
        return ph + _c(-1.9, -2.5, 0.15), ph + _c(-0.35, 0.0, -0.05), 40, 30, None, 0.05
    if shot == "s3c":                                             # 40 mm Steve, the Noob soft behind: "...My pickaxe."
        loc = S0 + _c(2.6, -1.45, 1.6).lerp(_c(2.3, -1.25, 1.6), u)
        return loc, hs + _c(0, 0, -0.1), 40, 2.8, hs, 0.05
    if shot == "s4a":                                             # 35 mm low on the Noob: he runs up, the hammer up: "Wall!"
        loc = N_EDGE + _c(2.1, 2.0, 0.6).lerp(_c(1.8, 1.7, 0.62), u)   # from his front-left (Steve out of frame right)
        return loc, hn + _c(0.0, 0, -0.3), 35, 3.5, hn, 0.1
    if shot == "s4b":                                             # 24 mm low at the wall's foot: the stone slams down
        loc = _c(0.3, -4.4, 0.35).lerp(_c(0.45, -4.1, 0.38), u)
        return loc, _c(1.6, -0.4, 1.35), 24, 30, None, 0.08
    if shot == "s4c":                                             # 32 mm side-on: the void glides in, the wall dissolves
        loc = _c(-0.5, -7.6, 1.6).lerp(_c(-0.4, -6.9, 1.55), u)   # bottom to top; Steve recoils at the left
        return loc, _c(0.0, -0.4, 1.6), 32, 30, None, 0.06
    if shot == "s4s":                                             # 38 mm Steve, deadpan: "...No wall."
        loc = S_ + _c(-2.4, -1.5, 1.7).lerp(_c(-2.1, -1.3, 1.7), u)
        return loc, hs + _c(0, 0, -0.08), 38, 2.8, hs, 0.04
    if shot == "s5a":                                             # 35 mm medium: the TNT pulled, lit at his side
        loc = S0 + _c(2.9, -3.3, 1.3).lerp(_c(2.5, -2.85, 1.3), u)
        return loc, hs + _c(0.2, 0, -0.55), 35, 3.5, hs, 0.08
    if shot == "s5b":                                             # 32 mm over his shoulder (its edge): the TNT into the
        loc = S0 + _c(-1.6, -0.9, 1.45)                          # black, the flash, the silence held where it vanished
        p_ = tnt_path(E, t)
        look = p_.lerp(_c(1.6, -1.2, 2.9), 0.35)
        return loc + _c(0.15, 0.05, 0) * u, look, 28, 4.0, p_, 0.05
    if shot == "s5c":                                             # the whip-pan to 45 mm on the Noob: "It deleted the BOOM!"
        loc = N_EDGE + _c(1.75, -2.6, 1.55)                       # (Steve out of frame right, never swept across)
        w = 1.0 - ss(t0, t0 + 0.28, t)
        look = hn + _c(0, 0, -0.12) + _c(-2.6 * w * w, -0.9 * w * w, 0.5 * w)
        sh = 0.05 + 0.35 * math.exp(-((t - t0 - 0.3) / 0.06) ** 2)
        return loc, look, 45, 2.8, hn, sh
    if shot == "s6":                                              # 35 mm: Patch swoops into the foreground, Steve backs
        loc = _c(-3.7, -7.6, 2.2).lerp(_c(-3.9, -7.0, 2.25), u)   # off the pad mid-frame, the Noob at the left
        look = _c(-3.9, -1.3, 2.0)
        return loc, look, 35, 4.0, hp, 0.06
    if shot == "s6b":                                             # 28 mm side-on: Patch 3/4, the faint cone to the edge
        pc = patch_pos(t)                                         # with him as he backs off the edge
        loc = pc + _c(2.4, -4.6, 0.15) + _c(0.25, 0.45, 0.0) * u
        return loc, pc + _c(1.6, 0.0, -0.3), 28, 5.6, hp, 0.05
    if shot == "s7a":                                             # 48 mm on the Noob, worried; the small trembling wave
        loc = N_EDGE + _c(3.1, 0.9, 1.6).lerp(_c(2.8, 0.8, 1.6), u)   # from the front: his face and the lifting,
        return loc, hn + _c(0.0, 0.15, -0.3), 40, 2.8, hn, 0.04      # trembling hand both in the frame
    if shot == "s7b":                                             # 24 mm push into the black: the static ripple, "...Hi?"
        loc = _c(-3.7, -1.0, 1.9).lerp(_c(-1.6, -1.0, 2.0), u * u * (3 - 2 * u))
        return loc, _c(6.0, -1.0, 2.1), 24, 30, None, 0.03
    if shot == "s8a":                                             # 24 mm low, shaking: the surge swallows the pad and the
        loc = _c(-5.9, -5.6, 0.65).lerp(_c(-6.0, -5.9, 0.67), u)  # terrace's corner; Steve lunges for the Noob
        return loc, _c(-5.4, -0.4, 1.3), 24, 30, None, 0.12 + 0.6 * ss(b("surge"), b("surge") + 0.2, t)
    if shot == "s8b":                                             # 50 mm on the Noob, Steve's grip at the left: "It's copying me!"
        loc = N_BACK + _c(0.35, -2.95, 1.55).lerp(_c(0.3, -2.6, 1.55), u)
        return loc, hn + _c(-0.1, 0, -0.15), 50, 2.8, hn, 0.18
    if shot == "s8c":                                             # 30 mm low on Patch, the two braced behind him
        loc = _c(-5.6, -4.7, 1.0).lerp(_c(-5.75, -4.3, 1.05), u)
        return loc, _c(-6.1, -0.8, 2.1), 30, 4.0, hp, 0.15
    if shot == "s8d":                                             # 28 mm wide pushing in: the warp sphere, the flash
        k = ss(t0, b("flash"), t)
        loc = _c(-7.3, -11.0, 2.8).lerp(_c(-7.0, -10.2, 2.7), k)  # 10 m back: the sphere a clean globe, never a ring
        return loc, _c(-6.0, -0.6, 2.1), 28, 30, None, 0.12 + 0.9 * ss(b("warp"), b("flash"), t)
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
    E.tl = tl
    B.clear()
    B.update(E.B6)
    E.force = bool(a.times)
    E.mouth = {}
    voice = a.voice if os.path.exists(a.voice) else os.path.join(os.path.dirname(a.voice), "audio.wav")
    if os.path.exists(voice):
        from ep09_new import _lipsync
        E.mouth = _lipsync(tl, voice)
    E.cuts = sorted(t0 for _, t0 in shot_bounds())
    M._render(E, frames, out, apply, finish_void)


def finish_void(path, mist_path):
    """The forest finish (the distance haze), except where the raw render is black: the void is a hole in reality,
    no haze sits on it. On the warp: a cyan fog-glow bloom off everything bright, and over the last 6 frames the
    frame blooms cleanly into bright cyan-white (Ep7 opens on that flash)."""
    import numpy as np
    from PIL import Image, ImageFilter
    pre = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    M.finish_forest(path, mist_path)
    im = Image.open(path)
    post = np.asarray(im.convert("RGB")).astype(np.float32)
    if post.shape != pre.shape:
        return
    lum = pre.max(axis=2, keepdims=True)
    k = np.clip((10.0 - lum) / 6.0, 0.0, 1.0)                     # black (< 4/255) kept black, a soft edge to 10/255
    out = post * (1 - k) + pre * k
    try:
        f = int(os.path.splitext(os.path.basename(path))[0])
        t = (f - 1) / FPS
        tw, tf = b("warp"), b("flash")
    except (ValueError, KeyError):
        t, tw, tf = -1.0, 1e9, 1e9
    if t >= tw:
        g = ss(tw, tf, t)
        hi = np.clip((out.max(axis=2, keepdims=True) - 150.0) / 105.0, 0, 1) * out
        h_, w_ = out.shape[:2]
        rad = max(4, int(w_ * (0.012 + 0.02 * g)))
        glow = np.asarray(Image.fromarray(hi.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(rad))).astype(np.float32)
        tint = np.array([0.55, 1.0, 1.05], np.float32)
        late = ss(tf - 0.3, tf, t)                                # the glow held down until the last frames
        out = out + glow * tint * (0.25 + 0.35 * g + 1.4 * late)
        fl = ss(tf - 0.02, tf + 0.22, t) ** 0.8                    # the last 6 frames: to cyan-white
        cw = np.array([200.0, 247.0, 255.0], np.float32)
        out = out * (1 - fl) + cw * fl + (1 - fl) * fl * 60.0
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(path)


if __name__ == "__main__":
    main()
