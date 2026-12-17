"""The movie, chapter 7 ("Patch Remembered Another World": the Memory Grid), in the new look and in 16:9.

The creator's blueprint and fixes (2026-11-27, story/movie/ep07_shots.md). It picks up Ep6's last instant: the
cyan-white flash of Patch's emergency warp. The flash fades down onto the Memory Grid: an endless translucent blue
floor of glowing cyan lines over fainter layers below, in deep navy-cyan fog. Steve (empty-handed), the Noob (no
hammer) and Patch tumble out of the warp. A hologram of the Noob dies on a red kill-brick and leaves a dark cube
behind each time; the cubes rain down into a dark corrupted core far below (no figure, no face: Null stays unseen);
the recorded past loop; the infinite pullback over hundreds of varied cells, each with its void fissure; Patch's
"...I stopped counting."; "I don't want to be deleted."; the void cracks the archive (REALITY 52 -> 30) and Patch
warps them out (a white-cyan flash into Ep8). Sound and timing: episodes/movie_ep07_another_world.json (movie/ep07).

    python src/lookdev/movie_ep07.py TIMELINE VOICE TEX_DIR ASSETS OUT_DIR [--times 1.0,5.0] [--res 720]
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
import movie_ep04_v3 as E4                                            # noqa: E402
import movie_ep06_v2 as E6                                            # noqa: E402
from ep10_entrance import FPS, lerp, ss                              # noqa: E402

B = M.B
_yaw, _wrap, _clamp = E2._yaw, E2._wrap, E2._clamp
life = E2.life
_face_to, _look, _run = E3._face_to, E3._look, E3._run
EP6_TL = os.path.join(HERE, "..", "..", "movie", "ep06", "timeline.json")
FAR = Vector((0, 0, -900))


def b(name, i=0):
    return B[name][i]


def _hash(*a):
    return E6._hash(*a)


# ------------------------------------------------------------------ the place (metres, z up; the cameras look +y)
S_LAND = Vector((-0.9, -0.3, 0.0))       # Steve lands (one knee), facing +y
N_LAND = Vector((0.9, -0.1, 0.0))        # the Noob lands flat on his back
P_HOME = Vector((0.15, 0.75, 2.55))         # Patch steadies here
P_RES = Vector((3.3, 4.6, 0.75))           # Patch just behind the residue cubes, looking down at them (toward the s4 camera)
S_STAND = Vector((-1.0, 0.2, 0.0))       # Steve after he rises
N_STAND = Vector((0.7, 0.4, 0.0))        # the Noob after he hops up
PAD_R = Vector((3.6, 3.6, 0.0))          # the replay pad
GHOST0 = PAD_R + Vector((0.0, -1.7, 0.0))  # the ghost spawns here, walks +y
BRICK = PAD_R + Vector((0.0, 0.9, 0.0))  # the red kill-brick
CUBES = [PAD_R + Vector((-0.55, 1.75, 0.0)), PAD_R + Vector((0.5, 1.6, 0.0)), PAD_R + Vector((1.05, 2.2, 0.0))]  # the old one off the brick
N_EDGE = Vector((2.0, 1.6, 0.0))         # the Noob leans over the pad's edge ("...Where does it go?")
N_FACE = Vector((1.6, 3.0, 0.0)).normalized()   # which way he faces there (out over the drop, toward the core)
N_TOE = Vector((1.25, 2.02, 0.0))   # v8 third review: his toes on the arrival pad's edge (y = 2.3) where nothing lies
#                                     beyond it (at N_EDGE the replay pad overlapped: no drop in front of him)
CORE = Vector((5.0, 9.0, -30.0))         # the dark core far below
CELL_P = Vector((-6.5, 8.0, 0.0))        # the recorded past loop
FISSURE_P = CELL_P + Vector((0.6, 3.2, 0.0))
CUBE_S = 0.34
P_WEIGHT = Vector((-0.67, -0.33, 2.35))   # behind them, high: in the two-shot between their heads
P_BREACH = Vector((1.1, 3.0, 2.7))   # Patch in the breach: high, in front of them on the breach wide's side (v8 review: glancing up at him shows their faces)
LOOK_OUT = Vector((10.0, 12.0, 0.5))
B_FRONT = Vector((0.9, 3.6, 0.6))       # v8 third review: a shard breaking in front of them (the breach wide's side)
P_ME = Vector((0.15, 1.3, 2.3))           # v8: Patch beside the Noob's head in "Hey, that's me!", never on it   # where the Noob looks out over the ghosts


# ------------------------------------------------------------------ the build
def build(tl, tex_dir, assets, res, samples):
    t6 = json.load(open(EP6_TL))
    E = E6.build(t6, tex_dir, assets, res, samples)               # the rigs, Patch, the lens wash (cyan), the warp
    E.B7 = {k: tuple(v) for k, v in tl["beats"].items()}
    E.T6 = t6["length"]
    _hide_world(E)
    E_COL[0] = E.sc.collection
    _sky(E)
    _floor(E)
    _pads(E)
    _brick(E)
    _cubes(E)
    _core(E)
    _snow(E)
    _ghost(E)
    _fissure_mesh(E)
    _cracks(E)
    _shards(E)
    _lights(E)
    _patch_screen(E)
    E.prepped7 = False
    return E


def _use(E):
    B.clear()
    B.update(E.B7)


def _top(o):
    while o.parent:
        o = o.parent
    return o


def _hide_world(E):
    """Nothing of the obby comes along: only the three of them, the camera and its lens wash, the warp."""
    keep = {E.S.holder, E.N.root, E.PA.root, E.cam}
    rig = set(E.S.rig.all_objects) if hasattr(E.S.rig, "all_objects") else set()
    sw, sr, sl = E.warp6
    for ob in bpy.data.objects:
        if ob in rig or _top(ob) in keep or ob in (sw, sr, sl):
            continue
        ob.hide_render = True
        ob.hide_viewport = True
    for ob in list(E.ham_parts) + [E.ham, getattr(E, "ham_light", None)] + [o for o in bpy.data.objects if o.name.startswith("hammer")]:
        if ob is not None:
            ob.hide_render = True
            ob.hide_viewport = True
    for ob in bpy.data.objects:                                   # Steve's pickaxe: erased in Ep6
        if ob.name.startswith("item_"):
            ob.hide_render = True
            ob.hide_viewport = True
    E.PA.beam.hide_render = True


def _nt(m):
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    return nt


def _hex(h):
    c = tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


HORIZON = _hex("#0A2438")
ZENITH = _hex("#030B14")
FOG_HEX = "#0E2C44"                       # the mist colour (#0A2438, a touch lifted)
FOG_START, FOG_DEPTH, FOG_MAX = 5.0, 85.0, 0.85
FOG_BASE = (("mg_pad", 0.78), ("mg_floor", 0.6))   # v7's measured look: the pads ~85% mist, the floor ~40%


def _srgb_mix(lin, hexs, k):
    """Linear colour `lin` mixed with sRGB `hexs` by k, the mix done in sRGB (as the old post fog was)."""
    def to_s(v):
        return 1.055 * v ** (1 / 2.4) - 0.055 if v > 0.0031308 else v * 12.92
    def to_l(v):
        return ((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92
    f = [int(hexs[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(to_l(to_s(a_) * (1 - k) + b2 * k) for a_, b2 in zip(lin, f))


def _sky(E):
    """A deep abyssal blue-teal: dark overhead, the cyan-navy mist at the horizon (the far grid fades into it)."""
    w = bpy.data.worlds.new("memory_world")
    nt = _nt(w)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.15
    mr.inputs["From Max"].default_value = 0.55
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*_srgb_mix(HORIZON, FOG_HEX, FOG_MAX), 1)   # v8: the fog in the sky itself
    ramp.color_ramp.elements[1].color = (*_srgb_mix(ZENITH, FOG_HEX, FOG_MAX), 1)
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.0
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    w.mist_settings.start = 5.0
    w.mist_settings.depth = 85.0
    w.mist_settings.falloff = "QUADRATIC"
    E.sc.world = w
    E.sky_bg = bg.inputs["Strength"]


def _grid_mat(name, strength, step=3.0, width=0.035, tint=1.0, base=0.06):
    """A floor of glowing cyan grid lines (every `step` m) on faint translucent blue glass."""
    m = bpy.data.materials.new(name)
    nt = _nt(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    lines = []
    for ax in ("X", "Y"):
        d = nt.nodes.new("ShaderNodeMath")
        d.operation = "DIVIDE"
        nt.links.new(sep.outputs[ax], d.inputs[0])
        d.inputs[1].default_value = step
        fr = nt.nodes.new("ShaderNodeMath")
        fr.operation = "PINGPONG"
        nt.links.new(d.outputs[0], fr.inputs[0])
        fr.inputs[1].default_value = 0.5
        ln = nt.nodes.new("ShaderNodeMath")
        ln.operation = "LESS_THAN"
        nt.links.new(fr.outputs[0], ln.inputs[0])
        ln.inputs[1].default_value = width / step
        lines.append(ln)
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    nt.links.new(lines[0].outputs[0], mx.inputs[0])
    nt.links.new(lines[1].outputs[0], mx.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.15 * tint, 0.85 * tint, 1.0 * tint, 1)
    st = nt.nodes.new("ShaderNodeMath")
    st.operation = "MULTIPLY_ADD"
    nt.links.new(mx.outputs[0], st.inputs[0])
    st.inputs[1].default_value = strength
    st.inputs[2].default_value = base
    nt.links.new(st.outputs[0], em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.75, 0.9, 1.0, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.4, 0.8, 1.0, 1)
    gl.inputs["Roughness"].default_value = 0.08
    fr_ = nt.nodes.new("ShaderNodeLayerWeight")
    fr_.inputs["Blend"].default_value = 0.2
    m1 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr_.outputs["Fresnel"], m1.inputs[0])
    nt.links.new(tr.outputs[0], m1.inputs[1])
    nt.links.new(gl.outputs[0], m1.inputs[2])
    ad = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(m1.outputs[0], ad.inputs[0])
    nt.links.new(em.outputs[0], ad.inputs[1])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(ad.outputs[0], out.inputs["Surface"])
    return m, st


def _plane(name, size, z, mat, cut=None):
    bpy.ops.mesh.primitive_plane_add(size=size)
    ob = bpy.context.active_object
    ob.name = name
    ob.location = (0, 0, z)
    ob.data.materials.append(mat)
    ob.visible_shadow = False
    return ob


def _floor(E):
    m, st = _grid_mat("mg_floor", 4.0, step=3.0, width=0.06, base=0.0)
    E.floor = _plane("mg_floor", 600, 0.0, m)
    E.floor_em = st
    E.layers = []
    for i, (z, s, step) in enumerate(((-9.0, 1.4, 6.0), (-19.0, 0.9, 9.0), (-34.0, 0.6, 12.0))):
        mi, sti = _grid_mat(f"mg_layer{i}", s, step=step, width=0.06 * (i + 1), tint=0.8, base=0.02)
        E.layers.append((_plane(f"mg_layer{i}", 600, z, mi), sti))


def _glass_mat(name, edge=(0.2, 0.9, 1.0), strength=2.5, alpha=0.18):
    """The memory pads (v8, the creator: no stochastic glass): a tinted see-through sheet (a transparent BSDF, no
    refraction to sample), a faint cyan fill and a clean Fresnel edge glow."""
    m = bpy.data.materials.new(name)
    nt = _nt(m)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.78, 0.93, 1.0, 1)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.12
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*edge, 1)
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY_ADD"
    nt.links.new(lw.outputs["Fresnel"], mul.inputs[0])
    mul.inputs[1].default_value = strength
    mul.inputs[2].default_value = 0.6 * alpha                       # the sheet's faint fill
    nt.links.new(mul.outputs[0], em.inputs["Strength"])
    ad = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], ad.inputs[0])
    nt.links.new(em.outputs[0], ad.inputs[1])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(ad.outputs[0], out.inputs["Surface"])
    return m


def _wire_mat(name, rgb=(0.3, 0.95, 1.0), strength=5.0):
    m, _, em = E3._emit_mat(name, rgb, strength)
    return m, em


def _box_mesh(name, size):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    return me


def _slab(name, size, loc, mat, wire=None, col=None):
    """A box (its size in the mesh, scale 1); `wire`: a thin glowing border (its edges as a 2.5 cm wireframe)."""
    col = col or E_COL[0]
    ob = bpy.data.objects.new(name, _box_mesh(name, size))
    ob.location = loc
    ob.data.materials.append(mat)
    ob.visible_shadow = False
    col.objects.link(ob)
    w = None
    if wire is not None:
        w = bpy.data.objects.new(name + "_wire", ob.data.copy())
        w.data.materials.clear()
        w.data.materials.append(wire)
        w.location = loc
        md = w.modifiers.new("wire", "WIREFRAME")
        md.thickness = 0.025
        md.use_relative_offset = False
        md.use_even_offset = True
        w.visible_shadow = False
        col.objects.link(w)
    return ob, w


E_COL = [None]


def _pads(E):
    E.pad_mat = _glass_mat("mg_pad")
    E.pad_wire, E.pad_wire_em = _wire_mat("mg_pad_wire", rgb=(0.2, 0.85, 1.0), strength=2.5)
    E.pad_a = _slab("mg_pad_a", (5.0, 4.4, 0.18), (0, 0.1, -0.09), E.pad_mat, E.pad_wire)
    E.pad_r = _slab("mg_pad_r", (2.6, 6.2, 0.18), PAD_R + Vector((0, 0.4, -0.09)), E.pad_mat, E.pad_wire)
    E.pad_p = _slab("mg_pad_p", (5.0, 5.0, 0.18), CELL_P + Vector((0, 1.0, -0.09)), E.pad_mat, E.pad_wire)
    # a few empty pads around them (the archive goes on)
    E.pad_deco = []
    for i, (x, y, z) in enumerate(((-9.5, -1.0, -0.6), (9.5, 9.0, -0.4), (-2.0, 14.0, 0.8), (12.0, -2.0, 0.3))):
        E.pad_deco.append(_slab(f"mg_pad_d{i}", (4.0, 4.0, 0.18), (x, y, z), E.pad_mat, E.pad_wire))


PAD_A = (5.0, 4.4)                    # the arrival pad (x, y), centred at (0, 0.1)
SHARD_W = 0.6                          # the rim that breaks away in the breach


def _shards(E):
    """v8 (the creator: "physically fracture the platform edges into tilting/falling shards"): the arrival pad's rim
    as separate slabs, swapped in when the floor cracks (the pad shrinks to its inner part on the same frame)."""
    r = random.Random(7)
    sx, sy = PAD_A
    w = SHARD_W
    E.shards = []
    # v8 review ("the shards read as faint see-through outlines": the pad glass carries the 0.78 fog floor): the
    # broken rim in its own brighter glass, no fog floor, its edges lit the cracks' magenta (the corruption in them)
    sh_mat = _glass_mat("mg_shardglass", edge=(0.35, 0.95, 1.0), strength=3.6, alpha=0.5)
    sh_wire, _ = _wire_mat("mg_shardwire", rgb=(1.0, 0.3, 0.85), strength=3.2)
    edges = []                                                    # (start, direction, length, outward normal)
    edges.append((Vector((-sx / 2, 0.1 - sy / 2 + w / 2, 0)), Vector((1, 0, 0)), sx, Vector((0, -1, 0))))   # the front
    edges.append((Vector((-sx / 2, 0.1 + sy / 2 - w / 2, 0)), Vector((1, 0, 0)), sx, Vector((0, 1, 0))))    # the back
    edges.append((Vector((-sx / 2 + w / 2, 0.1 - sy / 2 + w, 0)), Vector((0, 1, 0)), sy - 2 * w, Vector((-1, 0, 0))))
    edges.append((Vector((sx / 2 - w / 2, 0.1 - sy / 2 + w, 0)), Vector((0, 1, 0)), sy - 2 * w, Vector((1, 0, 0))))
    n = 0
    for e0, d, L, out in edges:
        cuts = [0.0]
        while cuts[-1] < L - 0.01:
            cuts.append(min(L, cuts[-1] + r.uniform(0.8, 1.3)))
        for a_, b2 in zip(cuts, cuts[1:]):
            ln = b2 - a_ - 0.02
            size = (ln, w - 0.02, 0.18) if d.x else (w - 0.02, ln, 0.18)
            c = e0 + d * ((a_ + b2) / 2) + Vector((0, 0, -0.09))
            ob, wi = _slab(f"mg_shard{n}", size, c, sh_mat, sh_wire)
            front = out.y > 0                                     # the side the breach wide sees first
            delay = (0.0 if front else 0.5) + r.uniform(0.0, 1.6) ** 1.3
            E.shards.append({"obs": (ob, wi), "p0": c.copy(), "out": out.copy(), "axis": d.copy(), "delay": delay,
                             "spin": r.uniform(-0.6, 0.6)})
            for o in (ob, wi):
                o.hide_render = True
            n += 1


def shards(E, t):
    """Before the crack: the whole pad. From it: the inner pad, the rim in pieces; each shudders, then tilts outward
    about its inner edge and falls away into the layers below."""
    ts = b("breach") + 0.2
    pa, pw = E.pad_a
    sx, sy = PAD_A
    inner = (t >= ts)
    k = ((sx - 2 * SHARD_W) / sx, (sy - 2 * SHARD_W) / sy, 1.0) if inner else (1.0, 1.0, 1.0)
    for o in (pa, pw):
        if o is not None:
            o.scale = k
    for sh in E.shards:
        for o in sh["obs"]:
            if o is None:
                continue
            o.hide_render = not inner
        if not inner:
            continue
        d = t - ts - sh["delay"]
        p = sh["p0"].copy()
        rot = Quaternion()
        if d < 0:                                                 # loose: a shudder
            amp = 0.012 * ss(-0.6, 0.0, d)
            p += Vector((amp * math.sin(t * 61 + sh["delay"] * 9), amp * math.cos(t * 53), amp * abs(math.sin(t * 47))))
        else:
            ang = min(math.radians(80), 2.6 * d ** 1.4)
            hinge = -sh["out"] * (SHARD_W / 2)                        # tilts about its inner edge
            ax = sh["axis"].cross(Vector((0, 0, 1)))
            if ax.dot(sh["out"]) < 0:
                ang = -ang
            rot = Quaternion(sh["axis"], ang) @ Quaternion(Vector((0, 0, 1)), sh["spin"] * d)
            p = p + hinge + rot @ (-hinge) + sh["out"] * 0.35 * d + Vector((0, 0, -4.9 * max(0.0, d - 0.15) ** 2))
        for o in sh["obs"]:
            if o is None:
                continue
            o.location = p
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = rot
            if p.z < -40:
                o.hide_render = True


def _voids(E):
    """v8 (the creator: "dissolve 2-3 background memory cells into dark voids"): three cells the breach's wide sees,
    each swallowed by a growing black hole of the void."""
    cam = Vector((2.7, 7.8, 2.85))                                  # the breach wide (s10), mid-move
    fw = (Vector((0.2, 0.6, 0.7)) - cam).normalized()
    pick = []
    for e in E.cells:
        if e.instance_collection not in E.groups.values():
            continue
        rel = Vector(e.location) + Vector((0, 0, 1.0)) - cam
        dist = rel.length
        if not 24.0 < dist < 52.0:                                  # v8 review: none huge in the foreground
            continue
        ang = math.degrees(rel.normalized().angle(fw))
        if ang < 22.0:
            pick.append((ang + dist * 0.2, e))
    pick.sort(key=lambda x: x[0])
    chosen = []
    for _, e in pick:
        if all((Vector(e.location) - Vector(c.location)).length > 10.0 for c in chosen):
            chosen.append(e)
        if len(chosen) == 3:
            break
    E.void_cells = []
    for i, e in enumerate(chosen):
        pads = [c for c in E.cells if c is not e and (Vector(c.location) - Vector(e.location)).length < 0.01]
        me = bpy.data.meshes.new(f"mg_voidcell{i}")
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        bm.to_mesh(me)
        bm.free()
        for pl in me.polygons:
            pl.use_smooth = True
        me.materials.append(_void_mat())
        ob = bpy.data.objects.new(f"mg_voidcell{i}", me)
        E.sc.collection.objects.link(ob)
        ob.location = FAR
        ob.visible_shadow = False
        E.void_cells.append({"cell": e, "pads": pads, "ob": ob, "at": 0.55 + 0.75 * i})


def _void_mat():
    """v8 review ("the voids read as black domes"): a black hole with a hot magenta rim (Fresnel), the cracks' colour."""
    m = bpy.data.materials.get("mg_void") or bpy.data.materials.new("mg_void")
    if m.get("built"):
        return m
    nt = _nt(m)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    pw.inputs[1].default_value = 5.0
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(pw.outputs[0], mul.inputs[0])
    mul.inputs[1].default_value = 2.2
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.12, 0.75, 1)
    nt.links.new(mul.outputs[0], em.inputs["Strength"])
    dk = nt.nodes.new("ShaderNodeEmission")
    dk.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1)
    dk.inputs["Strength"].default_value = 0.0
    # v8 review ("black balloons"): the edge goes see-through (a hole torn in the view, not a solid ball)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    fp = nt.nodes.new("ShaderNodeMath")
    fp.operation = "POWER"
    nt.links.new(lw.outputs["Facing"], fp.inputs[0])
    fp.inputs[1].default_value = 1.6
    hole = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fp.outputs[0], hole.inputs[0])
    nt.links.new(dk.outputs[0], hole.inputs[1])
    nt.links.new(tr.outputs[0], hole.inputs[2])
    ad = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(hole.outputs[0], ad.inputs[0])
    nt.links.new(em.outputs[0], ad.inputs[1])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(ad.outputs[0], out.inputs["Surface"])
    m["built"] = True
    return m


def voids(E, t):
    br = b("breach")
    for v in getattr(E, "void_cells", []):
        k = ss(br + v["at"], br + v["at"] + 0.9, t)
        ob = v["ob"]
        if k <= 0:
            ob.location = FAR
            continue
        c = Vector(v["cell"].location) + Vector((0, 0, 1.5))   # v8 review: lifted off the floor (not a dome)
        ob.location = c
        wob = 1 + 0.05 * math.sin(t * 17 + v["at"] * 5)
        ob.scale = (2.3 * k * wob, 2.3 * k / wob, 2.0 * k)
        gone = k > 0.6
        for e in [v["cell"]] + v["pads"]:
            e.hide_render = gone or e.hide_render


def _brick(E):
    m = bpy.data.materials.new("mg_killbrick")
    nt = _nt(m)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.08, 0.1, 1)
    em.inputs["Strength"].default_value = 1.6
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.85                               # mostly solid: the brick must read
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    E.brick_em = em.inputs["Strength"]
    E.brick, _ = _slab("mg_killbrick", (1.6, 1.0, 0.22), BRICK + Vector((0, 0, 0.11)), m)
    E.brick.visible_diffuse = False                                 # its red must not paint the residue cubes
    E.brick.visible_glossy = False
    E.brick.visible_transmission = False


def _dark_mat(name):
    """Pitch-black, glossy, a faint scatter of stars inside (the residue of a respawn)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.004, 0.003, 0.008, 1)
    bs.inputs["Roughness"].default_value = 0.55
    for nm in ("Specular IOR Level", "Specular"):
        if nm in bs.inputs:
            bs.inputs[nm].default_value = 0.15
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 28.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    lt = nt.nodes.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    nt.links.new(vo.outputs["Distance"], lt.inputs[0])
    lt.inputs[1].default_value = 0.06
    mu = nt.nodes.new("ShaderNodeMix")
    mu.data_type = "RGBA"
    nt.links.new(lt.outputs[0], mu.inputs[0])
    mu.inputs[6].default_value = (0, 0, 0, 1)
    mu.inputs[7].default_value = (0.8, 0.5, 1.0, 1)
    nt.links.new(mu.outputs[2], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 2.0
    lw = nt.nodes.new("ShaderNodeLayerWeight")                 # a faint magenta rim: it reads on the navy
    lw.inputs["Blend"].default_value = 0.08
    rim = nt.nodes.new("ShaderNodeMix")
    rim.data_type = "RGBA"
    rim.blend_type = "ADD"
    nt.links.new(lw.outputs["Fresnel"], rim.inputs[0])
    nt.links.new(mu.outputs[2], rim.inputs[6])
    rim.inputs[7].default_value = (0.25, 0.02, 0.2, 1)
    nt.links.new(rim.outputs[2], bs.inputs["Emission Color"])
    return m


def _cube(name, mat, s=CUBE_S):
    bpy.ops.mesh.primitive_cube_add(size=s)
    ob = bpy.context.active_object
    ob.name = name
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width = 0.012
    bv.segments = 2
    ob.data.materials.append(mat)
    ob.location = FAR
    return ob


def _cubes(E):
    E.dark = _dark_mat("mg_dark")
    E.res_cubes = [_cube(f"mg_residue{i}", E.dark) for i in range(3)]


def _crack_mat(name):
    """Black corrupted blocks with faint magenta cracks glowing inside."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.003, 0.002, 0.006, 1)
    bs.inputs["Roughness"].default_value = 0.7
    for nm in ("Specular IOR Level", "Specular"):
        if nm in bs.inputs:
            bs.inputs[nm].default_value = 0.1
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 1.3
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    lt = nt.nodes.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    nt.links.new(vo.outputs["Distance"], lt.inputs[0])
    lt.inputs[1].default_value = 0.02
    nz = nt.nodes.new("ShaderNodeTexNoise")                         # cracks only here and there
    nz.inputs["Scale"].default_value = 1.6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    nt.links.new(nz.outputs["Fac"], gt.inputs[0])
    gt.inputs[1].default_value = 0.56
    both = nt.nodes.new("ShaderNodeMath")
    both.operation = "MULTIPLY"
    nt.links.new(lt.outputs[0], both.inputs[0])
    nt.links.new(gt.outputs[0], both.inputs[1])
    mu = nt.nodes.new("ShaderNodeMix")
    mu.data_type = "RGBA"
    nt.links.new(both.outputs[0], mu.inputs[0])
    mu.inputs[6].default_value = (0, 0, 0, 1)
    mu.inputs[7].default_value = (1.0, 0.1, 0.75, 1)
    nt.links.new(mu.outputs[2], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 8.0
    E_ = bs.inputs["Emission Strength"]
    return m, E_


N_CORE = 260


def _core(E):
    """The churning core: a dense swirl of pitch-black corrupted blocks, magenta cracks pulsing; no figure."""
    E.core_mat, E.core_em = _crack_mat("mg_core")
    me = bpy.data.meshes.new("mg_core_block")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(E.core_mat)
    r = random.Random(7)
    E.core_blocks = []
    for i in range(N_CORE):
        ob = bpy.data.objects.new(f"mg_core{i}", me)
        E.sc.collection.objects.link(ob)
        rad = 5.0 * r.random() ** 0.6
        E.core_blocks.append((ob, rad, r.uniform(0, 2 * math.pi), r.uniform(-1, 1), r.uniform(0.25, 0.9),
                              r.uniform(0.3, 1.0), r.uniform(0, 6.3)))
        ob.location = FAR
    # a glow at its heart: the black blocks read as a swirl against it
    bpy.ops.mesh.primitive_uv_sphere_add(radius=2.6, segments=32, ring_count=16)
    gl = bpy.context.active_object
    gl.name = "mg_core_glow"
    gm = bpy.data.materials.new("mg_core_glow")
    gnt = _nt(gm)
    lw = gnt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv = gnt.nodes.new("ShaderNodeMath")
    inv.operation = "POWER"
    fr = gnt.nodes.new("ShaderNodeMath")
    fr.operation = "SUBTRACT"
    fr.inputs[0].default_value = 1.0
    nt_link = gnt.links.new
    nt_link(lw.outputs["Facing"], fr.inputs[1])
    nt_link(fr.outputs[0], inv.inputs[0])
    inv.inputs[1].default_value = 4.0
    em = gnt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.1, 0.7, 1)
    em.inputs["Strength"].default_value = 1.6
    tr = gnt.nodes.new("ShaderNodeBsdfTransparent")
    mx = gnt.nodes.new("ShaderNodeMixShader")
    nt_link(inv.outputs[0], mx.inputs[0])
    nt_link(tr.outputs[0], mx.inputs[1])
    nt_link(em.outputs[0], mx.inputs[2])
    out = gnt.nodes.new("ShaderNodeOutputMaterial")
    nt_link(mx.outputs[0], out.inputs["Surface"])
    gl.data.materials.append(gm)
    gl.visible_shadow = False
    gl.location = FAR
    E.core_glow = gl
    L = bpy.data.lights.new("mg_core_light", "POINT")
    L.color = (1.0, 0.15, 0.75)
    L.energy = 0.0
    L.shadow_soft_size = 3.0
    E.core_light = bpy.data.objects.new("mg_core_light", L)
    E.sc.collection.objects.link(E.core_light)
    E.core_light.location = CORE


N_SNOW = 70


def _snow(E):
    """The dark snow: residue cubes from every loop falling through the layers into the core."""
    r = random.Random(3)
    E.snow = []
    me = bpy.data.meshes.new("mg_snow")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=CUBE_S)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(E.dark)
    for i in range(N_SNOW):
        ob = bpy.data.objects.new(f"mg_snow{i}", me)
        E.sc.collection.objects.link(ob)
        ob.location = FAR
        a = r.uniform(0, 2 * math.pi)
        d = r.uniform(4.0, 22.0)
        E.snow.append((ob, Vector((CORE.x + d * math.cos(a), CORE.y + d * math.sin(a), r.uniform(-2, 14))),
                       r.uniform(0, 1), r.uniform(0.7, 1.3), r.uniform(0, 6.3)))


# -------- the holograms
def _holo_mat(name, rgb=(0.25, 0.9, 1.0), strength=3.0, alpha=0.65):
    """A recorded memory: a clean Fresnel edge glow, horizontal scanlines (a wave texture) mixed with transparency,
    a faint fill so the shape reads."""
    m = bpy.data.materials.new(name)
    nt = _nt(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Window"], sep.inputs[0])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "Y"
    wv.inputs["Scale"].default_value = 60.0
    nt.links.new(tc.outputs["Window"], wv.inputs["Vector"])
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.45
    stp = nt.nodes.new("ShaderNodeMath")                  # v8: crisp lines, not a soft sine
    stp.operation = "GREATER_THAN"
    nt.links.new(wv.outputs["Fac"], stp.inputs[0])
    stp.inputs[1].default_value = 0.62
    sc_ = nt.nodes.new("ShaderNodeMath")
    sc_.operation = "MULTIPLY_ADD"
    nt.links.new(stp.outputs[0], sc_.inputs[0])
    sc_.inputs[1].default_value = 0.35
    sc_.inputs[2].default_value = 0.2
    edge = nt.nodes.new("ShaderNodeMath")
    edge.operation = "ADD"
    nt.links.new(lw.outputs["Fresnel"], edge.inputs[0])
    nt.links.new(sc_.outputs[0], edge.inputs[1])
    gain = nt.nodes.new("ShaderNodeMath")
    gain.operation = "MULTIPLY"
    nt.links.new(edge.outputs[0], gain.inputs[0])
    gain.inputs[1].default_value = strength
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    nt.links.new(gain.outputs[0], em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    op = nt.nodes.new("ShaderNodeMath")                    # opacity: the edge and the scanlines
    op.operation = "MULTIPLY"
    nt.links.new(edge.outputs[0], op.inputs[0])
    op.inputs[1].default_value = alpha
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(op.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m, gain


def _override(ob, mat):
    if ob.type != "MESH":
        return
    if not ob.material_slots:
        ob.data.materials.append(mat)
    for sl in ob.material_slots:
        sl.link = "OBJECT"
        sl.material = mat
    ob.visible_shadow = False


def _ghost(E):
    """The replay: a second Noob, all hologram; his limbs as glowing wireframes when he breaks."""
    from noob import build_noob
    col = bpy.data.collections.new("mg_ghost")
    E.sc.collection.children.link(col)
    E.holo, E.holo_gain = _holo_mat("mg_holo")
    G = build_noob(col, name="ghost")
    for ob in col.objects:
        _override(ob, E.holo)
    G.root.location = FAR
    G.arm_len = E.N.arm_len if hasattr(E.N, "arm_len") else 0.6
    E.G = G
    E.ghost_parts = [o for o in col.objects if o.type == "MESH" and o.name != "ghost_face"]
    for o in col.objects:
        if o.name == "ghost_face":
            o.hide_render = True
    # the break: each limb a wireframe copy that drifts apart and fades
    E.wire_mat, E.wire_em = _wire_mat("mg_ghost_wire", strength=2.5)
    E.ghost_bits = []
    for o in E.ghost_parts:
        w = bpy.data.objects.new(o.name + "_bit", o.data)
        E.sc.collection.objects.link(w)
        md = w.modifiers.new("wire", "WIREFRAME")
        md.thickness = 0.018
        md.use_relative_offset = False
        _override(w, E.wire_mat)
        w.location = FAR
        E.ghost_bits.append((o, w))


def _fissure_mesh(E):
    """A jagged void fissure: a tall translucent black slab, its torn edge glowing magenta."""
    r = random.Random(5)
    bm = bmesh.new()
    H, n = 4.2, 9
    left, right = [], []
    for i in range(n + 1):
        z = H * i / n
        w = 0.55 * math.sin(math.pi * i / n) ** 0.7 + 0.08
        left.append(bm.verts.new((-w * r.uniform(0.6, 1.4), 0, z)))
        right.append(bm.verts.new((w * r.uniform(0.6, 1.4), 0, z)))
    for i in range(n):
        bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))
    me = bpy.data.meshes.new("mg_fissure")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("mg_fissure")
    nt = _nt(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    # the edge: |x - 0.5| near 0.5 (generated x runs 0..1 across the slab)
    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    nt.links.new(sep.outputs["X"], sub.inputs[0])
    sub.inputs[1].default_value = 0.5
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    nt.links.new(sub.outputs[0], ab.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    nt.links.new(ab.outputs[0], gt.inputs[0])
    gt.inputs[1].default_value = 0.38
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.1, 0.8, 1)
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(gt.outputs[0], mul.inputs[0])
    mul.inputs[1].default_value = 4.0
    nt.links.new(mul.outputs[0], em.inputs["Strength"])
    dk = nt.nodes.new("ShaderNodeBsdfDiffuse")
    dk.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.8
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(dk.outputs[0], mx.inputs[2])
    ad = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(mx.outputs[0], ad.inputs[0])
    nt.links.new(em.outputs[0], ad.inputs[1])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(ad.outputs[0], out.inputs["Surface"])
    me.materials.append(m)
    E.fissure_me = me


def _cracks(E):
    """The breach: jagged black-and-magenta cracks spidering across the floor from under them (revealed by time)."""
    r = random.Random(11)
    bm = bmesh.new()
    E.crack_segs = []
    origin = Vector((0.4, 0.6, 0.0))
    for k in range(9):
        a = 2 * math.pi * k / 9 + r.uniform(-0.25, 0.25)
        p = origin.copy()
        d0 = 0.0
        for j in range(7):
            a += r.uniform(-0.5, 0.5)
            L = r.uniform(0.9, 2.4)
            q = p + Vector((math.cos(a) * L, math.sin(a) * L, 0))
            w = 0.09 * (1 - j / 8)
            nrm = Vector((-math.sin(a), math.cos(a), 0)) * w
            vs = [bm.verts.new(p - nrm), bm.verts.new(q - nrm * 0.6), bm.verts.new(q + nrm * 0.6), bm.verts.new(p + nrm)]
            f = bm.faces.new(vs)
            E.crack_segs.append(d0)
            d0 += L
            p = q
    me = bpy.data.meshes.new("mg_cracks")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("mg_cracks")
    nt = _nt(m)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.08, 0.7, 1)
    em.inputs["Strength"].default_value = 6.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    me.materials.append(m)
    E.cracks = bpy.data.objects.new("mg_cracks", me)
    E.sc.collection.objects.link(E.cracks)
    E.cracks.location = FAR
    E.cracks_em = em.inputs["Strength"]
    E.cracks.visible_diffuse = False                                  # glow only: they don't tint the cast magenta
    E.cracks.visible_glossy = False
    E.crack_origin = origin


def _lights(E):
    """The grid's own light: a cyan glow from below through the floor, a soft cool key, a rim."""
    up = bpy.data.lights.new("mg_under", "AREA")
    up.size = 14.0
    up.color = (0.3, 0.85, 1.0)
    up.energy = 350.0
    E.under = bpy.data.objects.new("mg_under", up)
    E.sc.collection.objects.link(E.under)
    E.under.location = (1.0, 2.0, -3.0)
    E.under.rotation_euler = (math.pi, 0, 0)
    rim = bpy.data.lights.new("mg_rim", "AREA")
    rim.size = 6.0
    rim.color = (0.35, 0.9, 1.0)
    rim.energy = 500.0
    E.rim = bpy.data.objects.new("mg_rim", rim)
    E.sc.collection.objects.link(E.rim)
    E.rim.location = (1.0, 9.0, 4.5)
    E.rim.rotation_euler = (Vector((0.5, 0.5, 1.2)) - Vector(E.rim.location)).to_track_quat("-Z", "Y").to_euler()
    E.key.hide_render = False
    E.key.hide_viewport = False
    E.key.data.color = (0.85, 0.95, 1.0)
    E.breach_light = bpy.data.objects.new("mg_breach", bpy.data.lights.new("mg_breach", "POINT"))
    E.sc.collection.objects.link(E.breach_light)
    E.breach_light.data.color = (1.0, 0.12, 0.7)
    E.breach_light.data.energy = 0.0
    E.breach_light.data.shadow_soft_size = 2.0
    E.breach_light.location = (0.4, 0.6, 0.05)
    # v8 third review ("no abyss"): the core's glow coming up out of the drop in front of the Noob's toes, lighting
    # his face from below as he peers over (only while the core is lit)
    E.abyss_light = bpy.data.objects.new("mg_abyss", bpy.data.lights.new("mg_abyss", "POINT"))
    E.sc.collection.objects.link(E.abyss_light)
    E.abyss_light.data.color = (1.0, 0.15, 0.75)
    E.abyss_light.data.energy = 0.0
    E.abyss_light.data.shadow_soft_size = 1.5
    E.abyss_light.location = FAR


def _patch_screen(E):
    """Patch's eye: dimmable, and an amber tint for his panic on the breach (this chapter's material only)."""
    m = E.PA.screen.active_material
    nt = m.node_tree
    bs = next(n_ for n_ in nt.nodes if n_.type == "BSDF_PRINCIPLED")
    E.eye_strength = bs.inputs["Emission Strength"]
    E.eye_strength0 = E.eye_strength.default_value
    link = bs.inputs["Emission Color"].links[0]
    src = link.from_socket
    nt.links.remove(link)
    bw = nt.nodes.new("ShaderNodeRGBToBW")                          # the eye's shape as brightness...
    nt.links.new(src, bw.inputs[0])
    am = nt.nodes.new("ShaderNodeMix")                              # ...in amber
    am.data_type = "RGBA"
    am.blend_type = "MULTIPLY"
    am.inputs[0].default_value = 1.0
    nt.links.new(bw.outputs[0], am.inputs[6])
    am.inputs[7].default_value = (1.6, 0.62, 0.04, 1)
    mu = nt.nodes.new("ShaderNodeMix")
    mu.data_type = "RGBA"
    mu.blend_type = "MIX"
    nt.links.new(src, mu.inputs[6])
    nt.links.new(am.outputs[2], mu.inputs[7])
    mu.inputs[0].default_value = 0.0
    nt.links.new(mu.outputs[2], bs.inputs["Emission Color"])
    E.eye_amber = mu.inputs[0]


# ------------------------------------------------------------------ snapshots (static holograms of posed rigs)
def _snapshot(E, col, objs, xf):
    """Static copies of posed rig parts (evaluated meshes), transformed by xf, into collection col."""
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in objs:
        if ob.type != "MESH" or ob.hide_render or ob.name.endswith("_face") or "beam" in ob.name:
            continue
        ev = ob.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev)
        cp = bpy.data.objects.new(ob.name + "_holo", me)
        col.objects.link(cp)
        mw = ob.matrix_world.copy()
        if ob in E.steve_objs:
            mw = E.S.holder.matrix_world @ mw
        cp.matrix_world = xf @ mw
        _override(cp, E.holo_field)


def _steve_objs(E):
    rig = list(E.S.rig.all_objects) if hasattr(E.S.rig, "all_objects") else []
    return [o for o in rig if o.type == "MESH" and not o.name.startswith("item_")]


POSES = ("wave", "shield", "run", "reach")


def _pose_group(E, kind):
    """One recorded loop: Steve, the Noob and Patch, posed (the field's four variations), as hologram copies."""
    from ep09_new import NF, SF
    o = Vector((0, 0, 0))
    if kind == "wave":
        M.set_steve(E, o + Vector((-1.0, 0, 0)), 15, {"arm_sr": {"fwd": 20, "out": 20}}, dict(SF["neutral"]), 0.0)
        M.set_noob(E, o + Vector((0.9, 0, 0)), -10, {"arm_sr": {"fwd": 160, "out": 30, "elbow": 20}}, dict(NF["happy"]), 0.0)
        pp = o + Vector((0.0, 0.4, 2.1))
    elif kind == "shield":
        M.set_steve(E, o + Vector((0.0, 0.6, 0)), 0, {"arm_sr": {"fwd": 80, "out": 60, "elbow": 10},
                                                       "arm_sl": {"fwd": 70, "out": 40, "elbow": 20}, "chest_lean": 10},
                    dict(SF["scared"]), 0.0)
        M.set_noob(E, o + Vector((0.3, -0.9, 0)), 0, {"arm_sl": {"fwd": 40, "out": 30, "elbow": 40},
                                                       "arm_sr": {"fwd": 40, "out": 30, "elbow": 40}, "chest_lean": -10},
                   dict(NF["scared"]), 0.0)
        pp = o + Vector((-1.3, 0.2, 2.3))
    elif kind == "run":
        pz = M.run_cycle(0.9, 1.0, steve=True)
        M.set_steve(E, o + Vector((-0.8, 0.3, 0)), 90, pz, dict(SF["scared"]), 0.0)
        M.set_noob(E, o + Vector((0.8, -0.3, 0)), 90, M.run_cycle(2.4, 1.0, steve=False), dict(NF["scared"]), 0.0)
        pp = o + Vector((0.0, 0.8, 2.0))
    else:
        M.set_steve(E, o + Vector((-1.1, 0.1, 0)), 25, {"arm_sr": {"fwd": 35, "out": 15}}, dict(SF["worried"]), 0.0)
        M.set_noob(E, o + Vector((0.8, 0.2, 0)), 20, {"arm_sr": {"fwd": 95, "out": 10, "elbow": 5}, "chest_lean": 22,
                                                       "arm_sl": {"fwd": 20, "out": 20}}, dict(NF["neutral"]), 0.0)
        pp = o + Vector((0.2, -0.6, 2.2))
    E.PA.root.location = pp
    E.PA.root.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    col = bpy.data.collections.new("mg_loop_" + kind)
    objs = E.steve_objs + [o_ for o_ in bpy.data.objects if _top(o_) in (E.N.root, E.PA.root)]
    _snapshot(E, col, objs, Matrix.Identity(4))
    # its fissure behind it
    f = bpy.data.objects.new("mg_fis_" + kind, E.fissure_me)
    col.objects.link(f)
    f.location = (0.3, 3.0, 0)
    f.scale = (1.4, 1, 1.15)
    return col


def _field(E):
    """The infinite archive: cells on jittered points out to ~150 m, each a pad and one of the four recorded loops,
    turned 0/90/180/270 at random; a gap where they stand."""
    E.holo_field, E.field_gain = _holo_mat("mg_holo_field", strength=2.4, alpha=0.55)
    E.groups = {k: _pose_group(E, k) for k in POSES}
    # v8 (the creator: "separate the foreground trio (crisp glowing cyan edges) from the background crowd (darker,
    # soft DOF)"): the recorded trio in cell P gets its own copy, brighter and crisper than the crowd
    E.holo_trio, _ = _holo_mat("mg_holo_trio", rgb=(0.2, 0.85, 1.0), strength=1.7, alpha=0.6)
    trio = _pose_group(E, "reach")
    for ob in trio.objects:
        if not ob.name.startswith("mg_fis_"):
            _override(ob, E.holo_trio)
    r = random.Random(17)
    E.cells = []
    pad_col = bpy.data.collections.new("mg_cellpad")
    pad, wire = _slab("mg_cellpad", (5.0, 5.0, 0.16), (0, 0, -0.08), E.pad_mat, E.pad_wire, col=pad_col)
    step = 12.0
    for i in range(-12, 13):
        for j in range(-6, 14):
            x = i * step + r.uniform(-2.5, 2.5)
            y = j * step + r.uniform(-2.5, 2.5)
            z = r.uniform(-1.5, 1.5)
            if abs(x) < 10 and -6 < y < 14:                       # where they stand, the replay, the past loop
                continue
            if math.hypot(x, y) > 150:
                continue
            k = POSES[r.randrange(4)]
            rot = r.randrange(4) * math.pi / 2
            for c in (E.groups[k], pad_col):
                e = bpy.data.objects.new(f"mg_cell_{i}_{j}_{c.name}", None)
                e.instance_type = "COLLECTION"
                e.instance_collection = c
                e.location = (x, y, z)
                e.rotation_euler = (0, 0, rot)
                E.sc.collection.objects.link(e)
                E.cells.append(e)
    # the recorded loop in cell P (shot 6): the trio reaching toward its fissure
    E.past = bpy.data.objects.new("mg_past", None)
    E.past.instance_type = "COLLECTION"
    E.past.instance_collection = trio
    E.past.location = CELL_P
    E.past.rotation_euler = (0, 0, 0)
    E.sc.collection.objects.link(E.past)


# ------------------------------------------------------------------ prepare (every shard, first frame)
def prepare(E):
    if E.prepped7:
        return
    E.prepped7 = True
    _use(E)
    _chain_look(E)
    E.steve_objs = _steve_objs(E)
    E.noob_s0 = E.N.root.scale[0]
    E.n_meshes = [o for o in E.N.root.children_recursive if o.type == "MESH"]
    _field(E)
    _voids(E)
    _shader_fog(E)
    # where the ghost's limbs are when he breaks (posed once per death)
    E.break_mw = {}
    for k in range(2):
        tb = _death_t(k)
        ghost(E, tb - 1e-3)
        bpy.context.view_layer.update()
        E.break_mw[k] = {o.name: o.matrix_world.copy() for o, _ in E.ghost_bits}
    E.G.root.location = FAR


def _shader_fog(E):
    """v8: the depth fog computed in the grid's own materials from the camera distance (deterministic: no pass, no
    speckle), replacing the post fog driven by Cycles' mist pass, which is a binary speckle on every see-through
    surface and printed the "TV static". The fog = ((d - 5) / 85)^2 (the old mist's quadratic falloff), ^1.3, x0.85:
    the old curve. Each material's surface is mixed toward a flat emission of the mist colour."""
    fog = _hex(FOG_HEX)
    for m in list(bpy.data.materials):
        if not m.name.startswith("mg_") or not m.use_nodes or m.get("fog8"):
            continue
        nt = m.node_tree
        out = next((n_ for n_ in nt.nodes if n_.type == "OUTPUT_MATERIAL" and n_.is_active_output), None) or \
            next((n_ for n_ in nt.nodes if n_.type == "OUTPUT_MATERIAL"), None)
        if out is None or not out.inputs["Surface"].is_linked:
            continue
        src = out.inputs["Surface"].links[0].from_socket
        cd = nt.nodes.new("ShaderNodeCameraData")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = FOG_START
        mr.inputs["From Max"].default_value = FOG_START + FOG_DEPTH
        mr.clamp = True
        nt.links.new(cd.outputs["View Distance"], mr.inputs["Value"])
        pw = nt.nodes.new("ShaderNodeMath")
        pw.operation = "POWER"
        nt.links.new(mr.outputs["Result"], pw.inputs[0])
        pw.inputs[1].default_value = 2.6
        mu = nt.nodes.new("ShaderNodeMath")
        mu.operation = "MULTIPLY"
        nt.links.new(pw.outputs[0], mu.inputs[0])
        mu.inputs[1].default_value = FOG_MAX
        base = next((v for k_, v in FOG_BASE if m.name == k_ or m.name.startswith(k_ + "_l")), 0.0)
        if base > 0:                                              # see-through sheets: the old pass saw the far
            mxm = nt.nodes.new("ShaderNodeMath")                  # distance through them (the v7 look keeps it)
            mxm.operation = "MAXIMUM"
            nt.links.new(mu.outputs[0], mxm.inputs[0])
            mxm.inputs[1].default_value = base
            mu = mxm
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*fog, 1)
        em.inputs["Strength"].default_value = 1.0
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(mu.outputs[0], mx.inputs[0])
        nt.links.new(src, mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
        m["fog8"] = True


def _chain_look(E):
    """v8: the looks the chapters before settled (Ep4 v3 -> Ep6 v2): the Noob's head and arms a solid matte Roblox
    yellow (smooth, weighted normals, no pixel grid), Steve's skin without the salmon cast (low subsurface), a
    neutral white key."""
    E4._matte_noob(E)
    for m in bpy.data.materials:
        if m.name.startswith("Skin") and m.use_nodes:
            for n_ in m.node_tree.nodes:
                if n_.type == "BSDF_PRINCIPLED" and "Subsurface Weight" in n_.inputs:
                    n_.inputs["Subsurface Weight"].default_value = min(n_.inputs["Subsurface Weight"].default_value, 0.03)
    E.skin_sss_done = True


# ------------------------------------------------------------------ the shots
SHOTS = [("s1", "wash", 0), ("s2", "spot", 0), ("s2b", "noob_me", -0.45), ("s2", "replay2", -0.05), ("s3", "steve_what", -0.15), ("s4", "residue", 0),
         ("s5", "drop", 0), ("s6", "past", 0), ("s7", "noob_us", -0.2), ("s8", "pull", 0), ("s9a", "weight", 0),
         ("s9b", "look", 0), ("s10", "breach", -0.1)]


def shot_bounds():
    return [(name, b(beat) + off) for name, beat, off in SHOTS]


def which(t):
    bs = shot_bounds()
    for i, (name, t0) in enumerate(bs):
        t1 = bs[i + 1][1] if i + 1 < len(bs) else 1e9
        if t < t1:
            return name, t0, t1
    return bs[-1][0], bs[-1][1], 1e9


# ------------------------------------------------------------------ the replay
def _spawn_t(k):                     # the ghost pops up on the pad: the first at spot+0.4, then after each death
    return (b("spot") + 0.4, b("replay") + 1.7, b("replay2") + 1.95)[k]


def _death_t(k):
    return (b("replay") + 0.6, b("replay2") + 0.85)[k]


def _cube_land_t(k):                 # the residue cube thuds down (k 0, 1); cube 2 was there from an earlier loop
    return (b("replay") + 1.15, b("replay2") + 1.4)[k]


def ghost(E, t):
    """Pops up on the pad, walks cheerfully to the red brick, hops on it: breaks (wireframe limbs drift apart)."""
    from ep09_new import NF
    G = E.G
    k = 0
    while k + 1 < 3 and t >= _spawn_t(k + 1):
        k += 1
    t0 = _spawn_t(k)
    td = _death_t(k) if k < 2 else 1e9
    for o, w in E.ghost_bits:
        w.location = FAR
    if t < t0 or (t >= td) or t >= b("residue"):
        G.root.location = FAR
        if k < 2 and td <= t < td + 1.0 and E.prepped7 and k in E.break_mw:
            u = (t - td) / 1.0
            for i, (o, w) in enumerate(E.ghost_bits):
                mw = E.break_mw[k][o.name]
                loc, rot, scl = mw.decompose()
                out = loc - (BRICK + Vector((0, 0, 1.0)))
                out.z = abs(out.z) + 0.3
                spin = Quaternion((1, 0, 0) if i % 2 else (0, 1, 0), u * 2.5 * (1 if i % 3 else -1))
                s = 1.0 - 0.7 * u
                w.matrix_world = Matrix.LocRotScale(loc + out.normalized() * 0.9 * u, rot @ spin, scl * s)
            E.wire_em.inputs["Strength"].default_value = 2.5 * (1 - u)
        return
    # the pop (squash and stretch), the walk, the hop onto the brick
    pop = ss(t0, t0 + 0.25, t)
    walk_end = td - 0.35
    u = ss(t0 + 0.35, walk_end, t)
    p = GHOST0.lerp(BRICK - Vector((0, 0.55, 0)), u)
    pz = {"arm_sl": {"fwd": 10, "out": 12}, "arm_sr": {"fwd": 10, "out": 12}}
    if t0 + 0.35 < t < walk_end:
        E2._walk(pz, t, t0 + 0.35, 1.8, amp=0.0)
        sw = math.sin((t - t0 - 0.35) * 1.8 * 2 * math.pi)
        pz["arm_sl"] = {"fwd": 25 * sw, "out": 10}
        pz["arm_sr"] = {"fwd": -25 * sw, "out": 10}
        pz["leg_sl"] = {"fwd": 25 * sw}
        pz["leg_sr"] = {"fwd": -25 * sw}
    if t >= walk_end:                                            # the cheerful hop onto the brick
        h = (t - walk_end) / 0.35
        p = (BRICK - Vector((0, 0.55, 0))).lerp(BRICK, min(1.0, h)) + Vector((0, 0, 0.5 * math.sin(math.pi * min(1.0, h)) + 0.22 * min(1.0, h)))
        pz["arm_sl"] = {"fwd": 40, "out": 40}
        pz["arm_sr"] = {"fwd": 40, "out": 40}
    M.set_noob(E, p, 0.0, pz, dict(NF["happy"]), t, N=G)
    sq = 1.0 + 0.25 * math.sin(math.pi * pop) * (pop < 1)
    G.root.scale = (E.G_scale / sq ** 0.5, E.G_scale / sq ** 0.5, E.G_scale * sq * pop) if pop < 1 else (E.G_scale,) * 3


# ------------------------------------------------------------------ props
def residue(E, t):
    """The cubes on the replay pad: one already there, one thud per death (a small bounce), trembling."""
    for i, ob in enumerate(E.res_cubes):
        if i == 2:
            t_land = -1.0
        else:
            t_land = _cube_land_t(i)
        if t < t_land - 0.45 or t >= b("drop") + 0.6:
            ob.location = FAR
            continue
        c = CUBES[i] + Vector((0, 0, CUBE_S / 2))
        if t < t_land:                                          # dropping out of the break
            u = (t - (t_land - 0.45)) / 0.45
            c = c + Vector((0, -0.8 * (1 - u), 1.2 * (1 - u * u)))
        else:
            d = t - t_land
            c = c + Vector((0, 0, 0.12 * abs(math.sin(d * 9)) * math.exp(-d * 6)))
        tr = 0.012 * (math.sin(t * 37 + i * 2) + math.sin(t * 23 + i))     # trembling
        if t >= b("drop"):                                      # they sink through the glass, down to the core
            u = ss(b("drop"), b("drop") + 0.6, t)
            c = c + Vector((0, 0, -3.0 * u * u))
        ob.location = c + Vector((tr, tr * 0.7, 0))
        ob.rotation_euler = (0, 0, 0.3 * i + tr * 4)


def core(E, t):
    vis = b("drop") - 0.2 <= t < b("noob_us")
    E.core_light.data.energy = 600.0 * (0.7 + 0.3 * math.sin(t * 5)) if vis else 0.0
    E.core_em.default_value = 8.0 * (0.6 + 0.4 * math.sin(t * 7.0) * math.sin(t * 2.3))
    E.core_glow.location = CORE if vis else FAR
    ab = ss(b("drop") + 1.0, b("drop") + 2.0, t) * (1 - ss(b("core") + 0.4, b("core") + 1.0, t))
    E.abyss_light.location = (N_TOE + N_FACE * 1.2 + Vector((0, 0, -0.8))) if ab > 0 else FAR
    E.abyss_light.data.energy = 700.0 * ab * (0.85 + 0.15 * math.sin(t * 5))
    for ob, rad, a0, h, s, w, ph in E.core_blocks:
        if not vis:
            ob.location = FAR
            continue
        a = a0 + t * w * (1.2 / max(0.6, rad))
        rr = rad * (1 + 0.06 * math.sin(t * 2 + ph))
        ob.location = CORE + Vector((rr * math.cos(a), rr * math.sin(a), h * rad * 0.8))
        ob.rotation_euler = (t * w + ph, t * 0.7 * w, a)
        ob.scale = (s * 1.4, s * 1.4, s * 1.4)


def snow(E, t):
    vis = b("drop") <= t < b("noob_us")
    for ob, p0, ph, sp, rot in E.snow:
        if not vis:
            ob.location = FAR
            continue
        u = ((t - b("drop")) * 0.22 * sp + ph) % 1.0               # fall, spiralling in, then start again above
        p = p0.lerp(CORE, u ** 1.4)
        a = u * 3.0
        d = p - CORE
        p = CORE + Vector((d.x * math.cos(a) - d.y * math.sin(a), d.x * math.sin(a) + d.y * math.cos(a), d.z))
        p.z = lerp(p0.z + 10.0, CORE.z, u)
        ob.location = p
        ob.rotation_euler = (t * 2 + rot, t * 1.3, rot)


def fx(E, t):
    """The pullback's field only when seen; the breach (cracks, cells dissolving), the warp, the flash."""
    far_vis = t >= b("past") - 0.3
    shot = which(t)[0]
    clear = shot in ("s7", "s9a")                                 # v8: no hologram clump behind the close-ups
    cl = Vector(E.cam_loc_now)
    for e in E.cells:
        e.hide_render = not far_vis or (clear and (Vector(e.location) - cl).length < 42.0)
    dim = ss(b("past") - 0.3, b("past"), t) * (1 - ss(b("noob_us") - 0.2, b("noob_us") + 0.3, t))
    E.field_gain.inputs[1].default_value = 2.4 * (1 - 0.55 * dim)  # the crowd darker behind the trio
    E.past.hide_render = not (b("past") - 0.3 <= t)
    # the breach: cracks grow out from under them; near cells dissolve (sink, gone)
    br = b("breach")
    if t >= br:
        E.cracks.location = (0, 0, 0.012)
        g = ss(br, br + 1.4, t)
        E.cracks.scale = (0.15 + 0.85 * g, 0.15 + 0.85 * g, 1)
        E.cracks_em.default_value = 3.5 + 2.0 * math.sin(t * 30) ** 2
        E.breach_light.data.energy = 5.0 * g
        for e in E.cells:
            d = Vector(e.location).length
            k_ = ss(br + 0.2 + d * 0.03, br + 0.8 + d * 0.03, t)
            if k_ > 0.98:
                e.hide_render = True
            else:
                e.scale = (1, 1, 1 - k_)
        for i, (sl, w) in enumerate(E.pad_deco):
            f = ss(br + 0.15 + 0.15 * i, br + 1.6 + 0.15 * i, t)
            for o in (sl, w):
                if o is None:
                    continue
                if "p0" not in o:
                    o["p0"] = tuple(o.location)
                p0 = Vector(o["p0"])
                o.location = p0 + Vector((0, 0, -9.0 * f * f))
                o.rotation_euler = (0.9 * f * (1 if i % 2 else -1), 0.6 * f, 0)
                o.hide_render = f > 0.98
        E.floor_em.inputs[1].default_value = 4.0 * (1 - 0.25 * ss(br, br + 1.0, t)) * (0.85 + 0.15 * math.sin(t * 40))
    else:
        E.cracks.location = FAR
        E.breach_light.data.energy = 0.0
        E.floor_em.inputs[1].default_value = 4.0
        for e in E.cells:
            e.scale = (1, 1, 1)
        for (sl, w) in E.pad_deco:
            for o in (sl, w):
                if o is None:
                    continue
                if "p0" in o:
                    o.location = Vector(o["p0"])
                o.rotation_euler = (0, 0, 0)
                o.hide_render = False
    E.brick.hide_render = not (b("spot") <= t < b("drop") + 0.2)
    dorm = ss(b("steve_what"), b("residue"), t)                   # the brick goes dormant once the replay is over
    E.brick_em.default_value = (3.0 - 2.85 * dorm) + 1.2 * math.exp(-((t - _death_t(0)) / 0.1) ** 2) + 1.2 * math.exp(-((t - _death_t(1)) / 0.1) ** 2)
    shards(E, t)
    voids(E, t)


def warp(E, t):
    """Patch's emergency warp (v8: Ep6 v2's warp, the creator's "subdivide + shade smooth, a clean glowing Fresnel
    cyan-white energy wave"): the smooth sphere of cyan light swells from his chassis, a faint shockwave races ahead
    of it; the frame blooms to cyan-white in the finish."""
    sp, ring, lo = E.warp6
    t0, t1 = b("warp"), b("flash")
    if t < t0:
        for o in (sp, ring):
            o.location = FAR
        lo.data.energy = 0.0
        return
    c = Vector(E.PA.root.location)
    u = ss(t0, t1 + 0.1, t)
    dc = (Vector(E.cam_loc_now) - c).length                       # v8 review: the shell passed the lens and vanished
    r = 0.35 + (0.85 * dc - 0.35) * u ** 1.6                      # (a dark pop): it swells steadily to just short of
    #                                                               the lens, reaching it on the flash (no pumping)
    sp.location = c
    sp.scale = (r, r, r)
    E.warp6_st[0].default_value = (1.6 + 3.4 * u) * ss(t0, t0 + 0.35, t)   # v8 review: fades in (no flat white disc)
    w = ss(t0 + 0.35, t0 + 1.05, t)
    ring.location = c if 0 < w < 1 else FAR
    rr = 0.5 + (0.55 * dc - 0.5) * w                              # the shockwave stays well inside the frame
    ring.scale = (rr, rr, rr)
    E.warp6_st[1].default_value = 0.9 * (1 - w)
    lo.location = c
    lo.data.energy = 300.0 + 2600.0 * u ** 2


# ------------------------------------------------------------------ the cast
def _arrive(t, delay, h0):
    """Falling out of the warp: (height, tumble angle, landed fraction)."""
    t0 = b("tumble") + delay
    T = t0 - 0.05                     # falling from the first frames (nobody hangs in the air)
    if t < t0 - T:
        return h0, 1.0, 0.0
    if t < t0:
        u = (t - (t0 - T)) / T
        return h0 * (1 - u * u), 1.0 - u, 0.0
    return 0.0, 0.0, min(1.0, (t - t0) / 0.25)


def _noob_breach_pos(E, t):
    """Where the Noob is during the breach (time only: Steve reads it before the Noob is posed)."""
    p0 = Vector((0.9, 0.9, 0.0))
    away = p0 - E.crack_origin
    away.z = 0.0
    away.normalize()
    br = b("breach")
    back = 0.45 * ss(br + 0.05, br + 0.75, t) + 0.22 * ss(br + 2.3, br + 2.7, t) + 0.22 * ss(br + 3.7, br + 4.1, t)
    return p0 + away * back


def _glance(E, t, t0, seq, dwell=0.75):
    """A look that keeps moving: through the targets in seq, dwell s each, a quick eye-led turn between them."""
    i = max(0.0, (t - t0) / dwell)
    n = int(i)
    a, b_ = seq[n % len(seq)], seq[(n + 1) % len(seq)]
    return a.lerp(b_, ss(0.7, 1.0, i - n))


def _flinch(t):
    """0..1: a start each time a cell goes dark (the voids' times)."""
    br = b("breach")
    return max([math.exp(-max(0.0, t - (br + 0.55 + 0.75 * i)) * 5.0) * (1.0 if t >= br + 0.55 + 0.75 * i else 0.0)
                for i in range(3)] + [0.0])


N_LAND_YAW = 30.0                      # the Noob lands face down, his body lying away from Steve (to his right)
N_T_LAND = 1.45                        # his touchdown (the thud in the sound)
N_UP = N_T_LAND + 1.45                 # on his feet


def _n_min_z(E):
    bpy.context.view_layer.update()
    return min((ob.matrix_world @ Vector(c)).z for ob in E.n_meshes if not ob.hide_render for c in ob.bound_box)


def _n_seat(E, floor=0.0, exact=True):
    """His lowest point on the pad (exact), or only lifted out of it: never inside the floor."""
    mz = _n_min_z(E)
    if exact or mz < floor:
        E.N.root.location.z += floor - mz


def _n_pelvis_at(E, P, th, y):
    """The root placed so his pelvis is at P, the body pitched th degrees forward (90: face down) at yaw y."""
    from mathutils import Euler
    N = E.N
    N.root.rotation_mode = "XYZ"
    N.root.rotation_euler = (math.radians(th), 0, math.radians(y))
    R = Euler(N.root.rotation_euler, "XYZ").to_matrix()
    N.root.location = P - R @ Vector((0, 0, 2.0 * N.root.scale[2]))


def _noob_arrive(E, t):
    """v8 (the creator: "lands folded face-down, levitates up horizontally and snaps to an A-pose"; "keep both on top
    of the pad; the Noob plants both hands and pushes/bounces up over 10-12 frames"): Episode 4 v3's get-up, which
    the creator passed. He tumbles out of the warp (one forward turn) and lands flat ON the pad, face down: a squash,
    a small bounce, a dazed beat lifting his head and looking round; then the hands plant under his shoulders and the
    chest comes up about his hips (5 frames), the legs swing under him and he rises onto his feet (7 frames)."""
    from ep09_new import NF
    N = E.N
    s0 = E.noob_s0
    y = N_LAND_YAW
    fwd = Vector((math.sin(math.radians(y)), -math.cos(math.radians(y)), 0))
    P0 = N_STAND + fwd * (2.0 * s0)                               # the pelvis, lying (his feet at his standing spot)
    N.root.scale = (s0, s0, s0)
    dt = t - N_T_LAND
    if dt < 0:                                                    # falling: one forward turn, arms and legs flung
        u = _clamp(t / N_T_LAND, 0.0, 1.0)
        h = 2.6 * (1 - u * u)
        th = lerp(-150.0, 90.0, ss(0.0, 1.0, u))
        flail = math.sin(t * 9.0)
        pz = {"arm_sl": {"fwd": 120 + 30 * flail, "out": 55}, "arm_sr": {"fwd": 120 - 30 * flail, "out": 60},
              "leg_sl": {"fwd": 25 * flail}, "leg_sr": {"fwd": -25 * flail}}
        M.set_noob(E, Vector(), y + 40 * (1 - u), pz, dict(NF["shock"]), t)
        _n_pelvis_at(E, P0 + Vector((0, 0, 0.3 + h)), th, y + 40 * (1 - u))
        _n_seat(E, 0.0, exact=False)
        return
    if dt < 0.95:                                                 # the landing, the bounce, the dazed beat
        lift = 0.1 * math.sin(math.pi * _clamp((dt - 0.03) / 0.24, 0.0, 1.0))
        raise_ = ss(0.3, 0.55, dt)
        look = 22 * math.sin((dt - 0.5) * 5.0) * ss(0.5, 0.7, dt)
        pz = {"arm_sl": {"fwd": 165, "out": 28}, "arm_sr": {"fwd": 165, "out": 32},
              "leg_sl": {"fwd": 8 * math.exp(-dt * 10)}, "leg_sr": {"fwd": -6 * math.exp(-dt * 10)},
              "head_nod": -18 - 14 * raise_, "head_turn": 9 * math.sin(dt * 14) * raise_ * (1 - ss(0.5, 0.7, dt)) + look}
        M.set_noob(E, Vector(), y, pz, dict(NF["shock"] if dt < 0.3 else NF["confused"]), t)
        sq = 1 - 0.14 * math.exp(-dt * 12)
        N.root.scale = (s0 / sq ** 0.5, s0 / sq ** 0.5, s0 * sq)
        _n_pelvis_at(E, P0 + Vector((0, 0, 0.3)), 90.0, y)
        _n_seat(E, 0.0)
        N.root.location.z += lift
        return
    if dt < 1.16:                                                 # the push: hands under the shoulders, chest up
        u = ss(0.95, 1.16, dt)
        th = 90 - 55 * u
        arm = lerp(165, th + 5, ss(0.95, 1.02, dt))
        pz = {"arm_sl": {"fwd": arm, "out": 14}, "arm_sr": {"fwd": arm, "out": 14},
              "leg_sl": {"fwd": -(90 - th)}, "leg_sr": {"fwd": -(90 - th)}, "head_nod": -26 + 10 * u}
        M.set_noob(E, Vector(), y, pz, dict(NF["confused"]), t)
        _n_pelvis_at(E, P0 + Vector((0, 0, 0.3)), th, y)
        _n_seat(E, 0.0)
        return
    u = ss(1.16, N_UP - N_T_LAND, dt)                             # the legs swing under him; up onto his feet
    th = 35 * (1 - u)
    P = P0.lerp(N_STAND, u) + Vector((0, 0, 0.3 + 0.5 * u))
    pz = {"arm_sl": {"fwd": lerp(40, 40, u), "out": 14 + 16 * u + 20 * math.sin(math.pi * u), "elbow": 25 * u},
          "arm_sr": {"fwd": lerp(40, 40, u), "out": 14 + 16 * u + 20 * math.sin(math.pi * u), "elbow": 25 * u},
          "leg_sl": {"fwd": -55 * (1 - u)}, "leg_sr": {"fwd": -55 * (1 - u) + 12 * math.sin(math.pi * u)},
          "head_nod": -16 * (1 - u), "chest_lean": 6 * math.sin(math.pi * u)}
    M.set_noob(E, Vector(), y, pz, dict(NF["awe"] if u > 0.6 else NF["confused"]), t)
    _n_pelvis_at(E, P, th, y)
    _n_seat(E, 0.0)


def patch_pos(E, t):
    if t < b("tumble") + 1.0:                                     # wobbling out of the warp
        u = ss(0.0, b("tumble") + 1.0, t)
        return P_HOME + Vector((0.6 * (1 - u), -0.4 * (1 - u), 0.9 * (1 - u))) + \
            Vector((0.12 * math.sin(t * 13), 0.0, 0.08 * math.sin(t * 9))) * (1 - u)
    if t < b("residue"):                                          # v8: off to the side in the Noob's close-up
        u = ss(b("noob_me") - 0.9, b("noob_me") - 0.45, t) * (1 - ss(b("steve_what") - 0.1, b("steve_what") + 0.6, t))
        return P_HOME.lerp(P_ME, u)
    if t < b("drop"):                                             # drifts in beside the cubes
        u = ss(b("residue"), b("residue") + 1.5, t)
        return P_HOME.lerp(P_RES, u)
    if t < b("past"):
        # v8 fourth review (half of Patch at the right edge during "...Where does it go?"): he drifts aside, out of
        # that frame, while the camera is down in the dive, and back while it looks down at the core
        aside = ss(b("noob_where") - 0.7, b("noob_where") - 0.15, t) * (1 - ss(b("core") + 0.5, b("core") + 1.2, t))
        return PAD_R + Vector((-1.6, 0.6, 1.6)) + Vector((0.0, 1.2, 0.0)) * aside
    if t < b("weight"):
        u = ss(b("past"), b("past") + 1.5, t)
        # v8 review ("Patch sits on Steve's head like a hat" in the pullback's first frames): up and to the side for
        # the crane, back to his spot for the 85 mm close-up on "weight"
        aside = ss(b("pull") - 0.8, b("pull") - 0.2, t) * (1 - ss(b("crowd", 1) - 0.4, b("weight") - 0.05, t))
        return (PAD_R + Vector((-1.6, 0.6, 1.6))).lerp(P_WEIGHT, u) + Vector((0.6, -0.5, 0.55)) * aside
    if t < b("breach"):
        return P_WEIGHT
    u = ss(b("breach") + 0.2, b("patch_archive"), t)
    # v8 (the creator: "Patch darts/bobs urgently"): quick darts this way and that, settling a little for the warp
    k = ss(b("breach"), b("breach") + 0.15, t) * (1 - ss(b("warp") - 0.4, b("warp") + 0.05, t))   # still for the warp
    ph = t * 6.0
    seg = math.floor(ph)
    f = ph - seg
    def jit(n_):
        return Vector((_hash(n_, 1) - 0.5, (_hash(n_, 2) - 0.5) * 0.6, (_hash(n_, 3) - 0.5) * 0.7))
    dart = jit(seg).lerp(jit(seg + 1), ss(0.0, 0.35, f)) * 0.5            # a snap to each new spot, then a hold
    return P_WEIGHT.lerp(P_BREACH, u) + dart * k


def patch(E, t):
    from patch import set_patch
    P = E.PA
    p = patch_pos(E, t)
    bob = 0.05 * math.sin(t * 2.4) + 0.02 * math.sin(t * 5.3 + 1)
    N_ = Vector(E.N.root.location) + Vector((0, 0, 1.3))
    S_ = Vector(E.S.holder.location) + Vector((0, 0, 1.4))
    tgt = (N_ + S_) / 2
    if b("spot") <= t < b("residue"):
        tgt = GHOST0 + Vector((0, 1.5, 1.0))
    if b("residue") <= t < b("past"):
        tgt = CUBES[1] + Vector((0, 0, 0.2)) if t < b("patch_behind") else N_
        if b("residue") <= t < b("drop"):                         # he looks down at the front cube he is talking about (no turn):
            tgt = CUBES[2] + Vector((0, 0, CUBE_S / 2))           # three-quarters off the s4 lens, downcast
    if b("weight") <= t < b("look"):
        tgt = Vector(E.cam_loc_now)
    if b("breach") + 0.1 <= t:                                    # v8 review: he snapped 180 degrees in one frame;
        tgt = tgt.lerp(Vector(E.cam_loc_now), 0.6 * ss(b("breach") + 0.1, b("breach") + 0.45, t))   # a fast turn now
    to = tgt - p
    yaw = _yaw(Vector((to.x, to.y, 0)))
    pitch = -math.degrees(math.atan2(to.z, max(0.3, Vector((to.x, to.y, 0)).length))) * 0.5
    if b("residue") <= t < b("drop"):                             # really looking down at the cubes
        pitch = pitch * 2.0 + 8.0
    roll = 0.0
    if t < b("tumble") + 1.0:                                     # wobbling, steadying
        k = 1 - ss(0.0, b("tumble") + 1.0, t)
        roll = 25 * k * math.sin(t * 11)
        pitch += 18 * k * math.sin(t * 7 + 1)
    vals = {"open": 1.0, "look_x": 0.0, "look_y": 0.0, "squint": 0.0, "wide": 0.6, "glitch": 0.0, "scan": 0.0,
            "smile": 0.0, "sad": 0.0}
    per = 2.8
    ph = (t + 0.9) % per
    blink = math.exp(-((ph - 0.06) / 0.04) ** 2)
    vals["open"] = max(0.05, 1 - blink)
    bright = 1.0
    if b("residue") <= t < b("weight"):
        vals.update({"wide": 0.3})
    if b("residue") <= t < b("drop"):
        vals.update({"look_y": -0.4})
    if b("weight") <= t < b("look"):                             # "...I stopped counting.": dims, one flicker, down
        k = ss(b("weight") + 0.3, b("patch_count") + 0.4, t)
        bright = 1.0 - 0.8 * k
        fl = b("patch_count") + 0.75
        if fl <= t < fl + 0.08:
            bright *= 0.15
        vals.update({"wide": 0.0, "sad": 0.0, "squint": 0.0, "look_y": -0.45 * k})
        pitch += 5.0 * k
        vals["open"] = max(0.05, 1 - blink) * (1 - 0.2 * k)
    if b("look") <= t < b("breach"):
        bright = 0.35
        vals.update({"look_y": -0.3})
    amber = 0.0
    if b("breach") <= t:                                          # panic: amber, wide
        vals.update({"wide": 1.0, "sad": 0.0, "squint": 0.0, "open": 1.0, "look_y": 0.0})
        amber = ss(b("breach") + 0.05, b("breach") + 0.15, t) * (1 - ss(b("warp") - 0.3, b("warp"), t))
        amber *= 0.7 + 0.3 * (1.0 if int(t * 8) % 2 == 0 else 0.0)        # v8: flashing amber-red
        if b("patch_archive") <= t < b("warp"):
            vals["glitch"] = 0.3 if int(t * FPS) % 3 == 0 else 0.0
        bright = 1.2 + 1.5 * ss(b("warp"), b("flash"), t)
    P.root.location = p + Vector((0, 0, bob))
    P.root.rotation_euler = (math.radians(pitch), math.radians(roll), math.radians(yaw))
    P.root.scale = (1, 1, 1)
    for side_, sx in (("l", -1), ("r", 1)):
        P.fins[side_].rotation_euler = (math.radians(8 * math.sin(t * 9 + sx) + pitch * 0.6), 0, 0)
    set_patch(P, vals)
    E.eye_strength.default_value = E.eye_strength0 * bright
    E.eye_amber.default_value = amber
    P.glow.data.energy = 8.0 * bright + 60.0 * ss(b("warp"), b("flash"), t)


def noob(E, t):
    from ep09_new import NF
    N = E.N
    S_ = Vector(E.S.holder.location) + Vector((0, 0, 1.4))
    face = dict(NF["shock"])
    pz = {"arm_sl": {"fwd": 6, "out": 7, "elbow": 10}, "arm_sr": {"fwd": 6, "out": 7, "elbow": 10}}   # v8: arms down
    p, yaw = N_STAND.copy(), 20.0
    look_at = GHOST0 + Vector((0, 1.0, 1.0))
    lie = 0.0
    h, tum, land = _arrive(t, 0.75, 2.6)
    worried = {"both_to": -0.6, "both_ti": 0.35, "both_h": 1.7, "m_arch": 0.3, "m_o": 0.0}
    if t < N_UP:                                                  # v8: out of the warp, face down ON the pad, pushes up
        _noob_arrive(E, t)
        return
    if t < b("settle") + 0.9:                                     # on his feet: the knees give, the arms settle down
        tum = 0.0
        d = t - N_UP
        w = math.exp(-d * 9)
        e = ss(0.0, 0.3, d)
        pz = {"arm_sl": {"fwd": lerp(40, 14, e), "out": lerp(30, 16, e), "elbow": lerp(25, 12, e)},
              "arm_sr": {"fwd": lerp(40, 14, e), "out": lerp(30, 16, e), "elbow": lerp(25, 12, e)},
              "hips_drop": 0.12 * w, "chest_lean": 8 * w}
        yaw = N_LAND_YAW
        look_at = p + Vector((0.4, 3.0, 1.4))
        face = dict(NF["awe"])
    elif t < b("replay"):                                         # fascinated, turning; spots his hologram
        yaw = _alerp(N_LAND_YAW, _face_to(N_STAND, GHOST0), ss(b("spot") + 0.35, b("spot") + 0.95, t))
        look_at = GHOST0 + Vector((0, 0.5 * ss(b("spot"), b("replay"), t), 1.0)) if t >= b("spot") + 0.3 else N_STAND + Vector((1.5, -4.0, 3.5))
        face = dict(NF["awe"])
        pz["chest_lean"] = -4
    elif t < b("steve_what"):                                     # the replay: delight, he points ("Hey, that's me!")
        yaw = _face_to(N_STAND, GHOST0)                           # the body stays three-quarter to us; the head follows
        look_at = (GHOST0 + Vector((0, 0.5, 1.0))).lerp(GHOST0 + Vector((0, 1.6, 1.0)), ss(b("replay"), b("replay") + 0.6, t))
        pz["chest_lean"] = -4 * (1 - ss(b("replay"), b("replay") + 0.5, t))   # v8 review: eased (no pop at 6.8)
        face = dict(NF["awe"])
        if b("noob_me") - 0.45 <= t < b("noob_me", 1) + 0.4:     # v8: his face lights up on the cut, a real smile
            lit = ss(b("noob_me") - 0.45, b("noob_me") - 0.2, t)
            face = {"both_py": 0.3, "both_h": lerp(1.8, 1.9, lit), "both_bm": 0.3 * lit, "m_arch": -0.5 * lit,
                    "m_w": 1.0 + 0.35 * lit, "m_o": 0.0}
            k = ss(b("noob_me") - 0.3, b("noob_me") + 0.1, t)
            pz["arm_sr"] = {"fwd": 15 + 75 * k, "out": 20 - 10 * k, "elbow": 5}
        if t >= _death_t(1) - 0.1:
            face = dict(worried)
    elif t < b("drop"):                                           # worried: the cubes, Patch
        yaw = _face_to(N_STAND, CUBES[1])
        look_at = CUBES[1] if t < b("patch_behind") else Vector(E.PA.root.location)
        face = dict(worried)
    elif t < b("past"):                                           # leans over the pad's edge: "...Where does it go?"
        k = ss(b("drop") + 0.2, b("drop") + 1.4, t)
        p = N_STAND.lerp(N_TOE, k) - N_FACE * 0.08 * k            # the hips back a little as he leans out
        yaw = _face_to(p, p + N_FACE)
        if 0.05 < k < 0.95:
            _run(pz, t, b("drop") + 0.2, 1.2, k=0.25, steve=False)
        look_at = p + N_FACE * 1.8 + Vector((0, 0, 0.2))           # v8 third review: seen from the side now, so he really
        pz["chest_lean"] = 32 * k                                 # leans out and looks down into the drop
        pz["head_nod"] = -27 * k                                  # (the neck takes most of the lean back: the head ~40 down)
        pz["arm_sl"] = {"fwd": 10 * k + 4, "out": 6, "elbow": 0}     # v8 review: the arms hang (no flared blocks)
        pz["arm_sr"] = {"fwd": 10 * k + 4, "out": 6, "elbow": 0}
        # v8 third review: the smile is held ~0.4 s into the shot, then fades as he takes in the drop
        fade = ss(b("noob_where") + 0.25, b("noob_where") + 0.85, t)
        smile = {"both_h": 1.9, "both_bm": 0.3, "m_arch": -0.5, "m_w": 1.35, "m_o": 0.0}
        dflt = {"both_h": 1.75, "m_w": 1.0}
        face = {k_: lerp(smile.get(k_, dflt.get(k_, 0.0)), worried.get(k_, dflt.get(k_, 0.0)), fade)
                for k_ in set(smile) | set(worried)}
        face["both_py"] = -0.75 * k                               # looking down into the drop
    else:
        p = (N_TOE - N_FACE * 0.08).lerp(Vector((0.9, 0.9, 0)), ss(b("past") - 0.2, b("past") + 1.2, t))
        yaw = _face_to(p, CELL_P)
        look_at = CELL_P + Vector((0, 0.8, 1.2))
        face = dict(worried)
        if b("noob_us") - 0.2 <= t < b("pull"):                  # "That's... us?" / "From last time.": a slow blink
            face = {"both_to": -0.6, "both_ti": 0.35, "both_h": 1.65, "both_ps": 0.85, "m_arch": 0.32, "m_o": 0.0}
            face["both_open"] = 1.0 - 0.95 * math.exp(-((t - (b("noob_us") + 0.6)) / 0.1) ** 2)   # v8: a curved blink
            pz["head_turn_add"] = 4.0 * math.sin((t - b("noob_us")) * 1.7)
            pz["chest_twist"] = 3.0 * math.sin((t - b("noob_us")) * 1.3 + 0.5)
            pz["chest_lean"] = 2.0 + 1.5 * math.sin((t - b("noob_us")) * 2.4)
        aw = ss(b("pull") - 0.4, b("pull") + 0.2, t) * (1 - ss(b("crowd") - 0.2, b("crowd") + 0.5, t))
        if aw > 0:                                                # v8: the pullback: turned out, looking round in awe
            sw = math.sin((t - b("pull")) * 0.9)
            yaw = _alerp(yaw, _face_to(p, p + Vector((5.0, 4.0, 0))), 0.55 * aw)   # v8 review: only partly turned out
            look_at = look_at.lerp(p + Vector((6.0 + 5.0 * sw, 8.0, 3.0 + 1.0 * sw)), aw)
            if aw > 0.5:
                face = dict(NF["awe"])
                face["m_o"] = 0.25
        if b("look") <= t:                                        # looks out over the ghosts, hands lowering
            yaw = _face_to(p, LOOK_OUT)
            look_at = LOOK_OUT
            k = ss(b("look"), b("noob_deleted") + 0.5, t)
            pz["arm_sl"] = {"fwd": 8 * (1 - k) + 3, "out": 7 - 4 * k, "elbow": 14 * (1 - k) + 8}   # v8: arms down
            pz["arm_sr"] = {"fwd": 8 * (1 - k) + 3, "out": 7 - 4 * k, "elbow": 14 * (1 - k) + 8}
            hd = ss(b("noob_deleted", 1) + 0.1, b("noob_deleted", 1) + 0.9, t)                     # the quiet: his head lowers
            pz["chest_lean"] = 6 * k + 4 * hd
            pz["head_nod"] = 6 * k + 16 * hd                       # v8 review: the head lowers so it reads
            face = {"both_to": -0.62, "both_ti": 0.38, "both_h": 1.6, "both_ps": 0.8, "m_arch": 0.34, "m_o": 0.0}
        if b("breach") <= t:                                      # the floor cracks under him: he stumbles back
            br = b("breach")
            yaw = _face_to(p, E.crack_origin + Vector((0, 2.5, 0)))   # the crack at his side, three-quarter to the wide
            p = _noob_breach_pos(E, t)
            # v8 (the creator: "both stumble back a step, arms swinging for balance, heads whipping down at the floor
            # then up toward Patch"): down at the crack in 0.1 s, up at Patch at +0.6 s
            look_at = E.crack_origin.lerp(Vector(E.PA.root.location), ss(br + 0.55, br + 0.7, t))
            face = dict(NF["scared"])
            if br + 0.05 < t < br + 0.75:
                _run(pz, t, br + 0.05, 1.7, k=0.3 * (1 - ss(br + 0.55, br + 0.75, t)), steve=False)
            wob = math.exp(-max(0.0, t - br - 0.6) * 1.2)                 # arms windmilling for balance, settling
            pz["arm_sl"] = {"fwd": 60 + 35 * math.sin(t * 9.0) * wob, "out": 32 + 10 * math.sin(t * 7.0), "elbow": 20}
            pz["arm_sr"] = {"fwd": 60 - 35 * math.sin(t * 9.0 + 0.6) * wob, "out": 14 + 6 * math.sin(t * 6.3), "elbow": 25}
            pz["chest_lean"] = -10 + 8 * math.sin(t * 5.0) * wob
            # v8 review ("the Noob stands rigid with one arm out", 46.7-50.4): his arms come in to his chest, shaking;
            # he starts at each cell going dark, sways, glances crack / void / Patch / Steve, shuffles back with Steve
            gk = ss(br + 1.0, br + 1.7, t)
            if gk > 0:
                tt = t - br
                fl = _flinch(t)
                tr = math.sin(t * 23.0) * 2.5 + math.sin(t * 17.0) * 1.5            # a tremble
                # (his arms are stiff blocks, no elbows: held low in front of him, not raised)
                guard_l = {"fwd": 16 + 14 * fl + tr, "out": 5 + 2 * math.sin(tt * 1.7), "elbow": 0}
                guard_r = {"fwd": 14 + 14 * fl - tr, "out": 5 + 2 * math.sin(tt * 1.5 + 1.0), "elbow": 0}
                for sd, gd in (("arm_sl", guard_l), ("arm_sr", guard_r)):
                    pz[sd] = {key: lerp(pz[sd].get(key, 0.0), gd[key], gk) for key in gd}
                pz["chest_lean"] = lerp(pz["chest_lean"], -4 - 7 * fl + 2.5 * math.sin(tt * 2.2), gk)
                pz["chest_side"] = 3.0 * math.sin(tt * 1.3) * gk
                yaw += 7.0 * math.sin(tt * 0.9) * gk
                pa = Vector(E.PA.root.location)
                vd = B_FRONT                                      # v8 third review: the voids are behind them (his face
                #                                                   turned away): the shards breaking in front instead
                n_seq = [E.crack_origin, pa, vd, pa, Vector(E.S.holder.location) + Vector((0, 0, 1.5)), pa]
                look_at = look_at.lerp(_glance(E, t, br + 1.2, [Vector(v) for v in n_seq], 0.8), gk)
                for st in (2.3, 3.7):                             # the shuffle steps back
                    if br + st - 0.05 < t < br + st + 0.45:
                        _run(pz, t, br + st - 0.05, 1.8, k=0.18 * (1 - ss(br + st + 0.3, br + st + 0.45, t)), steve=False)
            if b("warp") - 0.2 <= t:                              # shields his eyes from the warp
                k = ss(b("warp") - 0.2, b("warp") + 0.3, t)
                a0 = pz["arm_sl"]
                pz["arm_sl"] = {"fwd": lerp(a0["fwd"], 125, k), "out": lerp(a0["out"], 15, k), "elbow": lerp(a0["elbow"], 70, k)}
                pz["chest_lean"] = lerp(pz["chest_lean"], 12, k)
            if b("warp") - 0.3 <= t:                              # v8 review: the glances go on to the warp
                look_at = look_at.lerp(Vector(E.PA.root.location), ss(b("warp") - 0.3, b("warp"), t))
    tl, nd = _look(yaw, p, look_at, h=1.4, lim=75)
    pz["head_turn"], pz["head_nod"] = tl + pz.pop("head_turn_add", 0.0), nd + pz.get("head_nod", 0)
    h_keep = face.get("both_h")
    pz = life(E, "noob", pz, face, t, 1.6)
    if h_keep is None:                                            # v8: life()'s blink squashed the eye to a slit;
        face.pop("both_h", None)                                  # the curved lid blink (Ep1 v10's) instead
    else:
        face["both_h"] = h_keep
    per = 3.1 + 0.6 * math.sin(1.6)
    bl = math.exp(-((((t + 1.6 * 0.37) % per) - 0.06) / 0.045) ** 2)
    if bl > 0.05 and face.get("m_o", 0) < 0.6:
        face["both_open"] = min(face.get("both_open", 1.0), 1.0 - 0.95 * bl)
    M.set_noob(E, p, yaw, pz, face, t)
    if lie > 0.001:                                               # on his back: the body pivots up at his feet
        N.root.rotation_euler = (math.radians(-88 * lie), 0, math.radians(yaw))
        N.root.location = p + Vector((0, 0, 0.18 * lie))
    if tum > 0:
        N.root.rotation_euler = (math.radians(-88 * lie - 140 * tum), math.radians(30 * tum), math.radians(yaw))


def steve(E, t):
    from ep09_new import SF
    S = E.S
    lib = E.lib
    face = dict(SF["flat"])
    pz = {"arm_sr": {"fwd": 10, "out": 12, "elbow": 15}, "arm_sl": {"fwd": 8, "out": 12, "elbow": 15},
          "hips_drop": 0.0, "chest_lean": 1.0}                    # v8: upright, the knees straight (no crouch)
    p, yaw = S_STAND.copy(), 0.0
    N_ = Vector(E.N.root.location) + Vector((0, 0, 1.3))
    look_at = N_
    h, tum, land = _arrive(t, 0.45, 2.4)
    if t < b("settle") + 1.2:                                     # lands, drops to one knee, looks round, rises
        p = S_LAND + Vector((0, 0, h))
        yaw = S_LAND_YAW + 120 * tum                              # kneels facing us (three-quarter)
        t_l = b("tumble") + 0.45                                  # touchdown (the thud)
        if t >= t_l - 0.02:
            # v8 (the creator: "Steve's shins sink through the pad"; "Steve catches himself on one hand and pushes
            # up"): lands in a deep crouch, his right hand slapping down to the pad to catch himself, a breath, then
            # pushes off that hand and rises (his lowest point kept on the pad's top below).
            imp = math.exp(-max(0.0, t - t_l) * 7) * ss(t_l - 0.02, t_l + 0.04, t)   # the impact dip
            up = ss(b("settle") - 0.6, b("settle") + 0.3, t)
            k = ss(t_l - 0.04, t_l + 0.1, t) * (1 - up)
            # v8 review: down on his left knee, the body tipped to the right so the right palm is flat on the pad
            # (measured on the rig: the hand lands within a few cm of the top), the left hand on the front knee;
            # his head up and looking round (not the top of his head to us); then he pushes off the palm and rises
            pz = _kneel(lib, k, imp)
            press = math.sin(math.pi * ss(b("settle") - 0.75, b("settle") - 0.15, t))  # the elbow loads, then drives
            pz["hips_drop"] = (LAND[1] + 0.1 * imp) * k
            pz["chest_lean"] = (LAND[0] + 8 * imp) * k
            pz["chest_side"] = -LAND[4] * k
            pz["head_nod"] = (LAND[3] + 10 * imp) * k
            pz["arm_sr"] = {"fwd": (LAND[2] + 8 * imp) * k + 10 * up, "out": 5 + 6 * up, "elbow": 4 + 26 * press * k}
            pz["arm_sl"] = {"fwd": 38 * k + 8, "out": 4 - 30 * k + 6 * up, "elbow": 50 * k + 12}   # in to the knee (the tip swings it out)
            # breathing, then a look round the place from his knee
            br = 0.5 + 0.5 * math.sin((t - t_l) * 4.2)
            pz["chest_lean"] = pz.get("chest_lean", 0) + 3 * br * k
            look_at = p + Vector((0.3, -3.0, 0.4))                # dazed, ahead and low (he faces -y, us)
            g = ss(t_l + 0.3, t_l + 0.7, t)
            if g > 0:                                             # then up and round the place, left to right
                sweep = math.sin(ss(t_l + 0.3, b("settle") + 0.2, t) * math.pi * 1.3)
                look_at = look_at.lerp(p + Vector((5.0 * sweep - 1.5, -5.0, 2.2)), g)
        else:
            pz = {"arm_sr": {"fwd": 70 * tum, "out": 50, "elbow": 30}, "arm_sl": {"fwd": 70 * tum, "out": 50, "elbow": 30}}
            look_at = p + Vector((2.0, 6.0, 1.2))
        p = p.lerp(S_STAND, ss(b("settle") + 0.6, b("settle") + 1.2, t))
        yaw = _alerp(yaw, _face_to(S_STAND, GHOST0 + Vector((0, 1, 0))), ss(b("settle") + 0.6, b("settle") + 1.2, t))
        if b("settle") + 0.8 < t < b("settle") + 1.15:            # a step as he settles
            _run(pz, t, b("settle") + 0.8, 1.4, k=0.12 * (1 - ss(b("settle") + 1.0, b("settle") + 1.15, t)), steve=True)
        face = dict(SF["stunned"])
    elif t < b("replay"):
        yaw = _face_to(p, GHOST0 + Vector((0, 1, 0)))
        look_at = N_ if t < b("spot") else GHOST0 + Vector((0, 1.0, 1.0))
        face = dict(SF["stunned"])
        # v8 review ("Steve nearly motionless 4.25-6.5"): still catching his breath, the weight shifting, a look
        # round the place before the ghost catches his eye
        tt = t - b("settle")
        bk = 1 - ss(b("replay") - 0.6, b("replay"), t)            # v8 review: eased out (no pop at the replay beat)
        pz["chest_lean"] = pz.get("chest_lean", 0) + (3.0 + 2.5 * math.sin(tt * 3.4) * (1 - ss(b("spot"), b("replay"), t) * 0.6)) * bk
        pz["chest_side"] = 2.5 * math.sin(tt * 1.1) * bk
        pz["arm_sr"] = {"fwd": 10 + 3 * math.sin(tt * 3.4) * bk, "out": 12 + bk, "elbow": 15 + 3 * bk}
        pz["arm_sl"] = {"fwd": 8 + 3 * math.sin(tt * 3.4 + 0.4) * bk, "out": 12 + bk, "elbow": 15 + 3 * bk}
        if t < b("spot"):
            look_at = look_at.lerp(p + Vector((3.0 * math.sin(tt * 0.9) - 1.0, -4.0, 2.4)), 0.6 * ss(b("settle") + 1.3, b("settle") + 1.7, t))
    elif t < b("residue"):                                        # watches; "What are those?": looking DOWN at the cubes
        yaw = _alerp(_face_to(p, GHOST0 + Vector((0, 1, 0))), _face_to(p, CUBES[0]), ss(b("replay"), b("replay") + 0.7, t))
        look_at = (GHOST0 + Vector((0, 1.0, 1.0))).lerp(GHOST0 + Vector((0, 2.0, 1.0)), ss(b("replay"), b("replay") + 0.6, t))
        face = dict(SF["worried"])
        if b("replay2") + 1.0 <= t:
            look_at = CUBES[0] + Vector((0, 0, 0.1))
            pz["head_nod"] = 14
            face["both_py"] = -0.6                                # the eyes down too, never the lens
            face["both_px"] = -0.45                               # v8: both pupils the same way (no cross-eye)
            face["both_ti"] = 0.0
    elif t < b("past"):
        yaw = _face_to(p, CUBES[1])
        look_at = Vector(E.PA.root.location) if t < b("drop") else Vector(E.N.root.location) + Vector((0, 0, 1.0))
        face = dict(SF["worried"])
        if b("drop") <= t:
            p = S_STAND.lerp(Vector((0.0, 0.5, 0)), ss(b("drop"), b("drop") + 1.5, t))
    else:
        p = Vector((0.0, 0.5, 0)).lerp(Vector((-1.25, 0.45, 0)), ss(b("past") - 0.2, b("past") + 1.2, t))
        yaw = _face_to(p, CELL_P)
        look_at = CELL_P + Vector((0, 0.8, 1.2))
        face = dict(SF["worried"])
        if b("steve_times") - 0.2 <= t < b("weight"):
            face = {"both_to": -0.35, "both_ti": 0.2, "bb_tilt": -0.9, "bb_raise": 0.3, "m_arch": 0.2}
        aw = ss(b("pull") - 0.3, b("pull") + 0.3, t) * (1 - ss(b("crowd") - 0.2, b("crowd") + 0.5, t))
        if aw > 0:                                                # v8: the pullback: turned out, looking round
            sw = math.sin((t - b("pull")) * 0.8 + 1.0)
            yaw = _alerp(yaw, _face_to(p, p + Vector((-5.0, -3.0, 0))), aw)   # side-on to the crane, away from it
            look_at = look_at.lerp(p + Vector((-7.0, -3.0 + 4.0 * sw, 3.5)), aw)
        if b("weight") <= t:
            look_at = Vector(E.PA.root.location)
        if b("look") <= t:
            # v8 (the creator: "he drops his gaze slowly toward the Noob with guilt, chest breathing, a slow blink";
            # in the quiet after "deleted", "Steve glances in guilt"): to the Noob's face, then slowly down to the
            # floor at his feet; a slow blink; one guilty glance up at him in the hush, and down again.
            n_head = Vector(E.N.root.location) + Vector((0, 0, 1.3))
            n_feet = Vector(E.N.root.location) + Vector((-0.4, -0.2, 0.0))
            g = ss(b("look") + 0.2, b("look") + 0.9, t)
            look_at = LOOK_OUT.lerp(n_head, g)
            look_at = look_at.lerp(n_feet, ss(b("noob_deleted") + 0.4, b("noob_deleted") + 2.0, t))
            gl = ss(b("hush") + 0.15, b("hush") + 0.45, t) * (1 - ss(b("hush") + 0.85, b("hush") + 1.2, t))
            look_at = look_at.lerp(n_head, gl)
            face = {"both_to": -0.3, "both_ti": 0.1, "bb_tilt": -0.5, "bb_raise": 0.0, "m_arch": 0.15}
            sb = math.exp(-((t - (b("noob_deleted") + 1.1)) / 0.13) ** 2)            # the slow blink
            for k_ in ("both_to", "both_tm", "both_ti"):
                face[k_] = lerp(face.get(k_, 0.0), -1.0, sb)
            pz["chest_lean"] = pz.get("chest_lean", 0) + 2.0 + 2.2 * math.sin(t * 2.1)    # breathing
            pz["arm_sr"] = {"fwd": 6, "out": 9 + 1.5 * math.sin(t * 2.1), "elbow": 12}
            pz["arm_sl"] = {"fwd": 5, "out": 9 + 1.5 * math.sin(t * 2.1), "elbow": 12}
        if b("breach") <= t:
            # v8 (the creator): the crack throws him back a step, arms swinging for balance, his head whipping down at
            # the floor and up at Patch; then he steps in to the Noob and reaches for his arm
            br = b("breach")
            n_ = _noob_breach_pos(E, t)
            away = p - E.crack_origin
            away.z = 0.0
            away = away.normalized() if away.length > 1e-3 else Vector((-1, 0, 0))
            back = p + away * 0.4 * ss(br + 0.02, br + 0.4, t)
            go = ss(br + 0.75, br + 1.5, t)
            p = back.lerp(n_ + Vector((-1.25, -0.2, 0)), go)        # v8 review: close enough to take his shoulder
            yaw = lerp(_face_to(p, E.crack_origin), _face_to(p, n_), go)
            look_at = E.crack_origin.lerp(Vector(E.PA.root.location), ss(br + 0.55, br + 0.7, t))
            if t >= br + 0.9 and t < b("patch_archive"):
                look_at = n_ + Vector((0, 0, 1.2))
            face = dict(SF["scared"])
            face["m_o"] = 0.2
            if br + 0.02 < t < br + 0.45:
                _run(pz, t, br + 0.02, 1.8, k=0.3 * (1 - ss(br + 0.3, br + 0.45, t)), steve=True)
            if br + 0.75 < t < br + 1.5:
                _run(pz, t, br + 0.75, 1.8, k=0.35 * (1 - ss(br + 1.3, br + 1.5, t)), steve=True)
            wob = math.exp(-max(0.0, t - br) * 2.2) * (1 - go)
            pz["arm_sr"] = {"fwd": lerp(40 + 40 * math.sin(t * 9.0) * wob, 78, go), "out": lerp(35, 6, go), "elbow": lerp(20, 30, go)}
            pz["arm_sl"] = {"fwd": 35 - 35 * math.sin(t * 9.0 + 0.7) * wob, "out": 30 + 8 * wob, "elbow": 20}
            pz["chest_lean"] = -8 * wob + 8 * ss(br + 1.4, br + 2.0, t)
            pz["hips_drop"] = 0.12 * ss(br + 1.4, br + 2.0, t)                         # braced
            hk = ss(br + 1.35, br + 1.8, t)
            if hk > 0:
                # v8 review ("Steve holds a leaning reach with his back foot lifted", 46.7-50.4): his hand on the
                # Noob's shoulder, pulling him back; the weight rocking, the free arm out for balance, the head never
                # still (cracks, the voids, Patch, the Noob), a start at each cell going dark, two shuffle steps back
                tt = t - br
                fl = _flinch(t)
                pz["arm_sr"] = {"fwd": lerp(pz["arm_sr"]["fwd"], 64 + 6 * math.sin(tt * 2.3), hk), "out": lerp(pz["arm_sr"]["out"], -4, hk),
                                "elbow": lerp(pz["arm_sr"]["elbow"], 34 + 8 * math.sin(tt * 2.3 + 0.8), hk)}
                pz["arm_sl"] = {"fwd": lerp(pz["arm_sl"]["fwd"], 16 + 8 * math.sin(tt * 1.6) + 14 * fl, hk),
                                "out": lerp(pz["arm_sl"]["out"], 22 + 6 * fl, hk), "elbow": lerp(pz["arm_sl"]["elbow"], 38, hk)}
                pz["chest_lean"] = lerp(pz["chest_lean"], 3 + 4 * math.sin(tt * 1.9) - 6 * fl, hk)
                pz["chest_twist"] = pz.get("chest_twist", 0) + 7 * math.sin(tt * 0.95) * hk
                pz["hips_drop"] = 0.1 + 0.04 * math.sin(tt * 1.9)
                # v8 third review (the back of his head for ~2 s): no void behind them in his glances (the shards in
                # front instead), and his body opened a third of the way to the lens while he holds the Noob
                s_seq = [Vector(E.PA.root.location), E.crack_origin, n_ + Vector((0, 0, 1.3)),
                         B_FRONT, Vector(E.PA.root.location), n_ + Vector((0, 0, 1.3))]
                look_at = look_at.lerp(_glance(E, t, br + 1.5, s_seq, 0.7), hk)
                yaw = _alerp(yaw, _face_to(p, Vector(E.cam_loc_now)), 0.33 * hk) + 6.0 * math.sin(tt * 0.95) * hk
                for st in (2.3, 3.7):                             # the shuffle steps back, with the Noob
                    if br + st - 0.05 < t < br + st + 0.45:
                        _run(pz, t, br + st - 0.05, 1.8, k=0.18 * (1 - ss(br + st + 0.3, br + st + 0.45, t)), steve=True)
            if b("warp") - 0.2 <= t:                              # a forearm up against the flash
                k = ss(b("warp") - 0.2, b("warp") + 0.3, t)
                a0 = pz["arm_sl"]
                pz["arm_sl"] = {"fwd": lerp(a0["fwd"], 120, k), "out": lerp(a0["out"], 10, k), "elbow": lerp(a0["elbow"], 80, k)}
            if b("warp") - 0.3 <= t:
                look_at = look_at.lerp(Vector(E.PA.root.location), ss(b("warp") - 0.3, b("warp"), t))
    tl, nd = _look(yaw, p, look_at, h=1.55, lim=80)
    if b("look") <= t < b("breach"):                              # the head leads, the shoulders follow
        pz["chest_twist"] = pz.get("chest_twist", 0) + 0.35 * tl
        tl *= 0.65
    pz["head_turn"], pz["head_nod"] = tl, nd + pz.get("head_nod", 0)
    pz = life(E, "steve", pz, face, t, 2.3)
    M.set_steve(E, p, yaw, pz, face, t)
    if tum > 0:                                                   # tumbling out of the warp
        S.holder.rotation_euler = (math.radians(70 * tum), math.radians(-40 * tum), math.radians(yaw))
    if t < b("settle") + 1.3:                                     # v8: never inside the pad (lifted out if he is)
        mz = _s_min_z(E)
        if mz < 0.0:
            S.holder.location.z -= mz


def _s_min_z(E):
    """Steve's lowest point, measured on his deformed meshes."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    mz = 1e9
    for ob in E.steve_objs:
        if ob.hide_render:
            continue
        oe = ob.evaluated_get(dg)
        me = oe.to_mesh()
        mw = oe.matrix_world
        for v in me.vertices:
            z = (mw @ v.co).z
            if z < mz:
                mz = z
        oe.to_mesh_clear()
    return mz


LAND = [52.0, 1.0, 65.0, -30.0, 28.0]   # the landing kneel: chest lean, hips drop, right arm fwd, head nod, side tip
S_LAND_YAW = 0.0                       # Steve lands facing us (yaw 0 faces -y, the camera)


def _alerp(a, b_, k):
    """Angle lerp (degrees) the short way round."""
    d = (b_ - a + 180.0) % 360.0 - 180.0
    return a + d * k


def _kneel(lib, k, imp=0.0):
    """Steve on one knee (his right knee down, his left foot planted in front), k 0..1; imp: the landing's dip."""
    pz = _crouch(lib, k)
    pz["hips_drop"] = (0.95 + 0.12 * imp) * k
    pz["chest_lean"] = (22 + 14 * imp) * k
    pz["head_nod"] = (10 + 14 * imp) * k
    pz["foot_sl"] = {"x": -0.12 * k, "y": -0.6 * k, "z": 0.0}
    pz["foot_sr"] = {"x": 0.14 * k, "y": 0.78 * k, "z": 0.0, "pitch": -55 * k}
    pz["arm_sl"] = {"fwd": 30 * k, "out": 18, "elbow": 45 * k}          # a hand on the front knee
    pz["arm_sr"] = {"fwd": (25 + 15 * imp) * k, "out": 26, "elbow": 15}  # the other hand down to the floor
    return pz


def _crouch(lib, k):
    from ep09_new import flat, unflat
    c = flat(lib["crouch"])
    i = flat(lib["idle (Benly 2.2)"])
    out = {key: lerp(i.get(key, 0.0), v, k) if isinstance(v, (int, float)) else v for key, v in c.items()}
    return unflat(out)


# ------------------------------------------------------------------ apply
def apply(E, t):
    _use(E)
    prepare(E)
    E._t_now = t
    name, t0, t1 = which(t)
    E.cam_loc_now = _cam(E, t, name, t0, t1)[0]
    fx(E, t)
    patch(E, t)
    steve(E, t)
    noob(E, t)
    ghost(E, t)
    residue(E, t)
    core(E, t)
    snow(E, t)
    bpy.context.view_layer.update()
    warp(E, t)
    camera(E, t, name, t0, t1)
    E.PA.beam.hide_render = True
    # the wash: Ep6's cyan-white flash fading down at the start; Patch's flash at the end
    # v8: no lens-wash sheet in the render (it read as a white blob); the finish lays the flash over the frame
    w = 1.0 - ss(0.0, b("wash", 1) + 0.15, t)
    w = max(w, ss(b("flash") - 0.02, b("flash") + 0.22, t))
    E2.set_wash(E, 0.0)
    WASH[0] = w


# ------------------------------------------------------------------ the camera
def camera(E, t, shot, t0, t1):
    from ep10_p2_omg import handheld
    loc, look, lens, fstop, focus, shake = _cam(E, t, shot, t0, t1)
    land = b("tumble") + 0.45
    shake += 0.8 * math.exp(-max(0.0, t - land) * 6) * (t >= land)
    shake += 1.6 * ss(b("breach"), b("breach") + 0.3, t)
    y1, p1, r1 = handheld(t, shake)
    E.cam.location = loc
    E.cam.rotation_mode = "QUATERNION"
    q = M.P6.look_quat(look - loc)
    if E.cam_slerp is not None:                                   # a tilt that turns past straight down: slerp it
        lk0, lk1, u = E.cam_slerp
        q = M.P6.look_quat(lk0 - loc).slerp(M.P6.look_quat(lk1 - loc), u)
    E.cam.rotation_quaternion = q @ Quaternion((0, 1, 0), math.radians(y1)) \
        @ Quaternion((1, 0, 0), math.radians(p1)) @ Quaternion((0, 0, 1), math.radians(r1))
    E.cam.data.lens = lens
    E.cam.data.dof.use_dof = fstop < 30
    E.cam.data.dof.focus_distance = (look - loc).length if focus is None else focus
    E.cam.data.dof.aperture_fstop = fstop
    E.cam.data.clip_end = 2000.0
    S_ = Vector(E.S.holder.location)
    N_ = Vector(E.N.root.location)
    tgt = (S_ + N_) / 2 + Vector((0, 0, 1.3))
    if shot in ("s9a",):
        tgt = Vector(E.PA.root.location)
    E.key.location = loc + (tgt - loc) * 0.35 + Vector((0.6, 0, 1.4))
    E.key.rotation_euler = (tgt - E.key.location).to_track_quat("-Z", "Y").to_euler()
    E.key.data.energy = 220.0


def _c(x, y, z):
    return Vector((x, y, z))


def _cam(E, t, shot, t0, t1):
    """(location, look-at, lens mm, f-stop, focus or None, handheld). Time only (shards start anywhere)."""
    E.cam_slerp = None
    u = ss(t0, t1, t) if t1 < 1e8 else ss(t0, t0 + 3, t)
    if shot == "s1":                                              # 28 mm wide, low: the arrival; a slow push-in
        return _c(-1.2, -8.0, 1.1).lerp(_c(-0.6, -6.6, 1.2), u), _c(1.0, 2.0, 1.1), 28, 30, None, 0.15
    if shot == "s2":                                              # 34 mm, from the replay's side: the pair left (faces), the brick right
        return _c(7.0, -4.0, 2.2), _c(1.8, 2.0, 0.9), 34, 30, None, 0.1
    if shot == "s2b":                                             # 40 mm MCU: the Noob, front three-quarter ("Hey, that's me!")
        return _c(3.3, 0.27, 1.05), _c(0.7, 0.45, 1.95), 42, 3.5, None, 0.06  # the wide's side of the line; low: Steve hidden behind him, Patch whole above
    if shot == "s3":                                              # 50 mm MCU Steve, front-left; he looks down
        s = S_STAND
        return s + _c(-0.3, 3.3, 1.55), s + _c(-0.3, 0, 1.5), 50, 2.8, None, 0.06   # v8 review: his whole head in   # v8: tighter; the Noob out of frame
    if shot == "s4":                                              # 40 mm: a slow tilt down onto the cubes; Patch in
        c = CUBES[1]
        lk = c + _c(-0.3, 0.1, 0.5)                               # on the cubes from the first frame; Patch drifts down behind them
        return (c + _c(0.8, 3.8, 3.1)).lerp(c + _c(0.7, 3.4, 3.0), u), lk, 40, 4.0, None, 0.05
    if shot == "s5":                                              # 24 mm crane drop through the layers to the core
        k = ss(t0, t0 + 4.0, t)
        loc = _c(3.0, -1.5, 2.6).lerp(_c(6.5, 1.5, -24.0), k ** 1.3)
        lk = (N_EDGE + _c(1.0, 2.0, -0.5)).lerp(CORE, ss(t0, t0 + 1.6, t))
        if t >= b("noob_where") - 0.1:
            # v8 (the creator: the camera clipped through the floor; "a clean high-angle 3/4 above the glass edge,
            # the Noob leaning forward looking down, his smile fading"): high, out over the drop, three-quarter on
            # his face as he peers down; then it tilts down past him to the core far below.
            # v8 reviews: the first had only the top of his head (too far off his line, his head pitched far down);
            # the second, low and frontal, lost the "high-angle 3/4 above the glass edge" and the abyss. Now: high
            # (level with his leaning head, 1.75 m, 3.6 m out over the drop), 35 degrees off his line, 28 mm, so
            # his face (the body leaning, the head pitched less, the eyes doing the looking down), the glass edge at
            # his feet and the depth below it are all in frame (from any higher, a face looking down is hidden)
            # v8 third review (level and 35 degrees off his line: no lean, no drop, Steve's hair behind his head): now
            # 65 degrees to his right (the s2 side), 3.4 m out over the drop and above him, looking down past his toes:
            # the lean in profile, his face three-quarter, the glass edge and the drop below it; Steve clear behind
            a = math.radians(45)
            d = N_FACE * math.cos(a) + Vector((N_FACE.y, -N_FACE.x, 0)) * math.sin(a)
            loc = N_TOE + d * 3.2 + _c(0, 0, 1.6) + _c(0.12, 0.08, 0.0) * ss(b("noob_where") - 0.1, b("core"), t)
            # as it tilts down to the core it cranes back to the first playblast's spot (the core stays clear)
            loc = loc.lerp(N_EDGE + _c(3.45, 1.5, 2.05), ss(b("core") - 0.15, b("core") + 0.9, t))
            # v8 fourth review (a one-frame roll snap at 23.0: the look point passed under the camera, so the heading
            # whipped round): the camera's rotation is slerped from on the Noob to on the core (see camera())
            lk0, lk1 = N_TOE + N_FACE * 0.45 + _c(0, 0, 0.95), CORE + _c(0, 0, 2.0)
            u = ss(b("core"), b("core") + 0.9, t) ** 1.4
            E.cam_slerp = (lk0, lk1, u)
            return loc, lk0.lerp(lk1, u), 26, 30, None, 0.04
        return loc, lk, 24, 30, None, 0.05
    if shot == "s6":                                              # 45 mm past the recorded trio toward its fissure
        loc = CELL_P + _c(-4.2, -6.4, 1.7).lerp(_c(-3.6, -5.6, 1.7), u)
        return loc, CELL_P + _c(0.3, 1.6, 1.4), 45, 2.8, (CELL_P + _c(0, 0, 1.2) - loc).length, 0.05   # focus on the trio
    if shot == "s7":                                              # 65 mm close-up on the Noob (the cell behind camera)
        n = Vector(E.N.root.location)
        n0 = Vector((0.9, 0.9, 0))
        d = (CELL_P - n0).normalized()
        return n0 + d * 3.4 + _c(0, 0, 1.85), n0 + _c(0, 0, 1.72), 65, 2.4, None, 0.04
    if shot == "s8":                                              # 24 mm: one continuous crane pullback, high and wide
        k = ss(t0, b("crowd", 1), t)
        loc = _c(-3.0, 3.8, 1.8).lerp(_c(-30.0, 34.0, 36.0), k ** 1.5)
        lk = _c(-0.4, 0.8, 1.3).lerp(_c(8.0, -12.0, 0.0), k)
        return loc, lk, 24, 30, None, 0.03
    if shot == "s9a":                                             # 85 mm, shallow focus: Patch alone, centred
        pp = P_WEIGHT
        return pp + _c(0.8, 3.7, 0.1), pp, 85, 2.0, None, 0.02
    if shot == "s9b":                                             # 50 mm two-shot: the Noob looks out; Steve's glance
        return _c(3.6, 5.2, 1.6), _c(0.1, 0.7, 1.35), 50, 3.5, None, 0.04
    if shot == "s10":                                             # 28 mm wide, low: the breach, the warp
        # v8 review: from in front of them, the look-out two-shot's side of the line (from behind, they swapped sides
        # on the cut and turned their backs to us)
        return _c(2.5, 7.3, 2.7).lerp(_c(2.9, 8.4, 3.0), ss(t0, b("flash"), t)), _c(0.2, 0.6, 0.7), 28, 30, None, 0.12
    return _c(-1, -8, 2), _c(0, 1, 1), 28, 30, None, 0.1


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
    _use(E)
    E.G_scale = E.G.root.scale.x
    E.force = bool(a.times)
    E.mouth = {}
    voice = a.voice if os.path.exists(a.voice) else os.path.join(os.path.dirname(a.voice), "audio.wav")
    if os.path.exists(voice):
        from ep09_new import _lipsync
        E.mouth = _lipsync(tl, voice)
    E.cuts = sorted(t0 for _, t0 in shot_bounds())
    M._render(E, frames, out, apply, finish_grid)


WASH = [0.0]        # the lens wash this frame: the fog stays off it (the mist pass looks through the sheet)


FLASH_CW = (200.0, 247.0, 255.0)   # Ep6 v2's last frame: the warp's cyan-white (Ep7 opens on it, ends on it)


def finish_grid(path, mist_path):
    """The movie's grade, then the flash.

    v8 (the creator: "coarse static on holograms, glass pads and the kill-brick"): the raw render was clean; the static
    came from the post fog, driven by Cycles' mist pass (not denoised, a binary speckle on every see-through surface).
    The fog is now in the materials (_shader_fog) and the mist pass is not used. The flash at both ends is laid here
    as a clean cyan-white (no lens sheet); Ep6 v2's bloom off bright things on the warp."""
    import numpy as np
    from PIL import Image, ImageFilter
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.float32)
    try:
        f = int(os.path.splitext(os.path.basename(path))[0])
        t = (f - 1) / FPS
        tw, tf, w1 = b("warp"), b("flash"), b("wash", 1)
    except (ValueError, KeyError):
        t, tw, tf, w1 = -1.0, 1e9, 1e9, -1.0
    # v8: no fog here any more (it is in the materials, see _shader_fog); the mist pass is not used
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    import assemble
    assemble.W, assemble.H = im.size
    assemble.grade(im, {"saturation": 1.15, "glow": 0.6, "threshold": 0.65}, 0, 0, None)
    out = np.asarray(im.convert("RGB")).astype(np.float32)
    cw = np.array(FLASH_CW, np.float32)
    if t >= tw:                                                   # the warp: Ep6 v2's cyan bloom, then the flash
        gw = ss(tw, tf, t)
        hi = np.clip((out.max(axis=2, keepdims=True) - 150.0) / 105.0, 0, 1) * out
        rad = max(4, int(out.shape[1] * (0.012 + 0.02 * gw)))
        glow = np.asarray(Image.fromarray(hi.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(rad))).astype(np.float32)
        late = ss(tf - 0.3, tf, t)
        out = out + glow * np.array([0.55, 1.0, 1.05], np.float32) * (0.25 + 0.35 * gw + 1.4 * late)
        fl = ss(tf - 0.02, tf + 0.22, t) ** 0.8
        out = out * (1 - fl) + cw * fl + (1 - fl) * fl * 60.0
    elif 0.0 <= t < w1 + 0.3:                                     # the opening: Ep6's flash clears onto the grid
        fl = 1.0 - ss(0.0, w1 + 0.15, t)
        out = out * (1 - fl) + cw * fl + (1 - fl) * fl * 60.0
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(path)


if __name__ == "__main__":
    main()
