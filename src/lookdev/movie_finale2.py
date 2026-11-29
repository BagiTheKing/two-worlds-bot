"""The movie's FINALE 2/5 (16:9): the published finale parts 4-6 in one landscape chapter, after a new 3 s opening,
on the chapter sound (movie/finale2, made by tools/movie_finale2_join.py). Shot list: story/movie/finale2_shots.md.

  P0 (0 - 3.0)     the rip (new): in FINALE 1/5's forest, a beat after its last wide: Null's surge tears the ground
                   apart between Steve's path and the Noob's; the Noob's side drops into a glowing violet chasm; his
                   BTools glitch back into his fist and he snaps an obby chunk into existence across the gap.
  P4 (3.0 - 11.6)  ep10_p4_build's choreography as published, reframed; the gizmos smaller and the dragged parts kept
                   off his face; Patch's view a smooth crane in the sunset light, mist and debris below; the bridge's
                   deck whole where the two bridges meet.
  P5 (11.6 - 23.9) ep10_p5_dejavu's, reframed; the memories hit Steve (he clutches his head); four crisp memory
                   flashes instead of the ghost-Noob smear; dead air out of it.
  P6 (23.9 - 38.3) ep10_p6_fall's, re-staged on the creator's notes: the wake-up on the oak planks (0.3 m apart,
                   hands on the shoulders); a tucked leap; they tumble onto the stub's top (a level camera); Steve
                   props himself on an elbow; Patch at the side, 3/4 to us, his beam on Null; a cutaway to what he
                   scanned; Steve shoves the beam aside and looks across the void at Null.

Each part's scene is the published part's own build (they don't fit in one scene: P0 is 1/5's forest, P4-P6 the
island); a shard builds the one its frames need, and builds again if its frames cross into the next part.

    python src/lookdev/movie_finale2.py TIMELINE VOICE TEX ASSETS OUT [--shard k/n] [--res 1080] [--samples 32]
        [--times 0.4,2.6] [--list]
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
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
from ep10_entrance import FPS, lerp, ss, back_out                 # noqa: E402

OFF = {"p0": 0.0, "p4": 3.0, "p5": 11.604, "p6": 23.875}
PARTS = ("p0", "p4", "p5", "p6")
WIDE = 16 / 9
G_ = 9.81


def part_of(t):
    k = "p0"
    for p in PARTS:
        if t >= OFF[p] - 1e-6:
            k = p
    return k


# ================================================================== shared fixes
def landscape(sc, res):
    sc.render.resolution_x = res * 16 // 9
    sc.render.resolution_y = res


def noob_skin(N):
    """The Noob's head, matte and smooth (as in FINALE 1/5): roughness 0.58+, specular 0.25, coat down, smooth by
    angle and weighted normals (no square highlight blocks)."""
    for m in bpy.data.materials:
        if (m.name.startswith("noob_") or m.name.startswith("loop_")) and m.node_tree and "Principled BSDF" in m.node_tree.nodes:
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Roughness"].default_value = max(0.58, b.inputs["Roughness"].default_value)
            b.inputs["Specular IOR Level"].default_value = 0.25
            if "Coat Weight" in b.inputs:
                b.inputs["Coat Weight"].default_value = min(0.08, b.inputs["Coat Weight"].default_value)
    hm = N.head_mesh
    for p in hm.data.polygons:
        p.use_smooth = True
    try:
        bpy.ops.object.select_all(action="DESELECT")
        hm.select_set(True)
        bpy.context.view_layer.objects.active = hm
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    except Exception as e:
        print("smooth by angle:", e)
    if not any(md.type == "WEIGHTED_NORMAL" for md in hm.modifiers):
        wn = hm.modifiers.new("wnormal", "WEIGHTED_NORMAL")
        wn.keep_sharp = True


def set_cam(E, loc, look, lens, fstop=4.0, focus=None, roll=0.0, yaw=0.0, pitch=0.0, up=None):
    if up is None:
        q = (look - loc).to_track_quat("-Z", "Y")
    else:
        f = (look - loc).normalized()
        r = f.cross(up).normalized()
        u2 = r.cross(f)
        q = Matrix((r, u2, -f)).transposed().to_quaternion()
    q = q @ Quaternion((0, 1, 0), math.radians(yaw)) @ Quaternion((1, 0, 0), math.radians(pitch)) \
        @ Quaternion((0, 0, 1), math.radians(roll))
    E.cam.location = loc
    E.cam.rotation_mode = "QUATERNION"
    E.cam.rotation_quaternion = q
    E.cam.data.lens = lens
    E.cam.data.dof.focus_distance = (look - loc).length if focus is None else focus
    E.cam.data.dof.aperture_fstop = fstop


def centre(ob, m=None):
    c = sum((Vector(v) for v in ob.bound_box), Vector()) / 8
    return (m @ ob.matrix_world @ c) if m is not None else ob.matrix_world @ c


def face_dict(base_defaults, eyes, face, extra=()):
    d = {f"{e}_{k}": v for e in eyes for k, v in base_defaults.items()}
    for x in extra:
        d.update(x)
    for k, v in face.items():
        if k.startswith("both_"):
            for e in eyes:
                d[f"{e}_{k[5:]}"] = v
        elif not k.startswith("bb_"):
            d[k] = v
    return d


def steve_face(E, face, mouth=None):
    from faceplate import set_face, EYES, EYE_DEFAULTS, MOUTH_DEFAULTS
    from brows import set_brows
    from ep09_new import talk
    S = E.S
    fs = face_dict(EYE_DEFAULTS, EYES, face, (MOUTH_DEFAULTS,))
    talk(fs, mouth)
    set_face(S.face, fs)
    for ob_ in S.brows.values():
        for kb in ob_.data.shape_keys.key_blocks[1:]:
            kb.value = 0.0
    set_brows(S.brows, {k: v for k, v in face.items() if k.startswith("bb_")})


def noob_face(E, face, mouth=None):
    from faceplate import set_face, NOOB_EYES, NOOB_EYE_DEFAULTS, MOUTH_DEFAULTS, NOOB_MOUTH
    from ep09_new import talk
    fn = face_dict(NOOB_EYE_DEFAULTS, NOOB_EYES, face, (MOUTH_DEFAULTS, NOOB_MOUTH))
    talk(fn, mouth)
    set_face(E.N.face, fn)


def gizmos_small(giz, k=0.65):
    """Roblox Studio's gizmos with their handles at k of the published size (the creator: they swept across his
    face): the selection outline as thin as before, the move arrows and resize balls smaller."""
    from roblox import Gizmos

    def draw(specs):
        verts, faces, mi = [], [], []

        def box(c, hx, hy, hz, m_, mat):
            i = len(verts)
            for dx, dy, dz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                               (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
                verts.append(m_ @ Vector((c[0] + dx * hx, c[1] + dy * hy, c[2] + dz * hz)))
            for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                faces.append([i + q for q in f])
                mi.append(Gizmos.ORDER.index(mat))

        def cone(base, axis, length, radius, m_, mat, seg=10):
            axis = axis.normalized()
            u = axis.orthogonal().normalized()
            v = axis.cross(u)
            i = len(verts)
            verts.append(m_ @ (base + axis * length))
            for q in range(seg):
                a = 2 * math.pi * q / seg
                verts.append(m_ @ (base + (u * math.cos(a) + v * math.sin(a)) * radius))
            for q in range(seg):
                faces.append([i, i + 1 + q, i + 1 + (q + 1) % seg])
                mi.append(Gizmos.ORDER.index(mat))
            faces.append([i + 1 + q for q in range(seg)][::-1])
            mi.append(Gizmos.ORDER.index(mat))

        for s in specs:
            m_ = s["m"]
            sx, sy, sz = (v / 2 for v in s["size"])
            w = s.get("w", 0.035) * (0.8 if s["mode"] != "outline" else 1.0)
            mat = s.get("mat") or ("white" if s["mode"] == "snap" and s.get("k", 0) > 0.5 else "sel")
            ex, ey, ez = sx + w, sy + w, sz + w
            for yy in (-ey, ey):
                for zz in (-ez, ez):
                    box((0, yy, zz), ex, w / 2, w / 2, m_, mat)
            for xx in (-ex, ex):
                for zz in (-ez, ez):
                    box((xx, 0, zz), w / 2, ey, w / 2, m_, mat)
            for xx in (-ex, ex):
                for yy in (-ey, ey):
                    box((xx, yy, 0), w / 2, w / 2, ez, m_, mat)
            if s["mode"] == "move":
                L_ = 0.55 * k
                for ax, mat_ in ((Vector((1, 0, 0)), "red"), (Vector((0, 0, 1)), "green"), (Vector((0, 1, 0)), "blue")):
                    for sg in (1, -1):
                        d = ax * sg
                        o = Vector((d.x * (sx + 0.1), d.y * (sy + 0.1), d.z * (sz + 0.1)))
                        st = o + d * L_ * 0.5
                        box(tuple(st), *(L_ * 0.5 if abs(c) > 0.5 else 0.03 * k for c in d), m_, mat_)
                        cone(o + d * L_, d, 0.28 * k, 0.11 * k, m_, mat_)
            if s["mode"] == "resize":
                for d in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0)),
                          Vector((0, 0, 1)), Vector((0, 0, -1))):
                    c = Vector((d.x * (sx + 0.16), d.y * (sy + 0.16), d.z * (sz + 0.16)))
                    box(tuple(c), 0.09 * k, 0.09 * k, 0.09 * k, m_, "handle")
        giz.me.clear_geometry()
        if verts:
            giz.me.from_pydata([tuple(v) for v in verts], [], faces)
            for p, q in zip(giz.me.polygons, mi):
                p.material_index = q
        giz.me.update()
    giz.draw = draw


def void_dressing(E, sc, centre_, box, n=160, seed=5):
    """The chasm's depth: violet mist drifting below the islands (a few huge soft emissive cards) and floating
    voxel debris (small dark cubes, some faintly lit), so the drop reads as vast."""
    rng = random.Random(seed)
    col = bpy.data.collections.new("void_dressing")
    sc.collection.children.link(col)
    mm = bpy.data.materials.new("void_mist")
    mm.use_nodes = True
    nt = mm.node_tree
    out = next(n_ for n_ in nt.nodes if n_.type == "OUTPUT_MATERIAL")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.95, 0.72, 1.0, 1)
    em.inputs["Strength"].default_value = 1.6
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.0, 2.0, 1.0)
    mp.inputs["Location"].default_value = (-1.0, -1.0, 0.0)
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 2.2
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"
    mul2.inputs[1].default_value = 0.85
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs[0], gr.inputs["Vector"])
    nt.links.new(tc.outputs["UV"], no.inputs["Vector"])
    nt.links.new(gr.outputs["Fac"], mul.inputs[0])
    nt.links.new(no.outputs["Fac"], mul.inputs[1])
    nt.links.new(mul.outputs[0], mul2.inputs[0])
    nt.links.new(mul2.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    mm.blend_method = "BLEND" if hasattr(mm, "blend_method") else None
    cards = []
    x0, x1, y0, y1, z0, z1 = box
    for k in range(9):
        bpy.ops.mesh.primitive_plane_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"mist_{k}"
        s = rng.uniform(40, 80)
        ob.scale = (s, s * rng.uniform(0.5, 0.9), 1)
        ob.location = (centre_.x + rng.uniform(x0, x1), centre_.y + rng.uniform(y0, y1), centre_.z + rng.uniform(z0, z1))
        ob.rotation_euler = (0, 0, rng.uniform(0, 3.14))
        ob.data.materials.append(mm)
        ob.visible_shadow = False
        for c_ in ob.users_collection:
            c_.objects.unlink(ob)
        col.objects.link(ob)
        cards.append((ob, Vector(ob.location), rng.uniform(0.3, 0.8)))
    dm = bpy.data.materials.new("void_debris")
    dm.use_nodes = True
    b = dm.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.02, 0.012, 0.03, 1)
    b.inputs["Roughness"].default_value = 0.6
    b.inputs["Emission Color"].default_value = (0.5, 0.15, 0.9, 1)
    b.inputs["Emission Strength"].default_value = 0.25
    bits = []
    for k in range(n):
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"debris_{k}"
        s = rng.choice((0.5, 0.5, 1.0, 1.0, 1.0, 2.0))
        ob.scale = (s, s, s)
        ob.location = (centre_.x + rng.uniform(x0, x1) * 0.8, centre_.y + rng.uniform(y0, y1) * 0.8,
                       centre_.z + rng.uniform(z0 + 6, -4))
        ob.rotation_euler = (rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6))
        ob.data.materials.append(dm)
        for c_ in ob.users_collection:
            c_.objects.unlink(ob)
        col.objects.link(ob)
        bits.append((ob, Vector(ob.location), Vector(ob.rotation_euler), rng.uniform(0.1, 0.4), rng.uniform(0, 6)))
    E.void_cards, E.void_bits = cards, bits


def void_drift(E, t):
    for ob, p0, sp in getattr(E, "void_cards", []):
        ob.location = p0 + Vector((math.sin(t * 0.13 * sp + p0.x) * 3.0, t * 0.6 * sp, 0.4 * math.sin(t * 0.3 + p0.y)))
    for ob, p0, r0, sp, ph in getattr(E, "void_bits", []):
        ob.location = p0 + Vector((0, 0, 0.6 * math.sin(t * sp * 2 + ph) + 0.25 * t * sp))
        ob.rotation_euler = (r0.x + t * sp, r0.y + t * sp * 0.6, r0.z)


# ================================================================== P0: the rip
RIP_X = 8.0                     # where the ground splits: just inside the Noob's side (he is at x 11.4, Steve at -11.4)
RIP_Y0, RIP_Y1 = -14.0, -78.0   # from just behind the boulder, out along the paths
P0_T = {"surge": 0.0, "crack": 0.35, "open": 0.9, "drop": 1.05, "tool": 1.4, "snap": 1.62, "reveal": 2.0, "end": 3.0}


def rip_x(y):
    return RIP_X + 1.1 * math.sin(y * 0.31) + 0.55 * math.sin(y * 0.83 + 1.0)


def _rip_group():
    """A geometry-nodes rip on the world's meshes (per 2x2 column, on the original positions):
    chunks within W of the rip line (x = X0 + zigzag(y)), behind the front Yf, are deleted (the chasm); chunks on
    the far (+x) side behind the front drop by D (+ a tilt about the chasm's edge, + a crumble by noise)."""
    g = bpy.data.node_groups.get("rip_fx")
    if g:
        return g
    g = bpy.data.node_groups.new("rip_fx", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    for nme in ("X0", "W", "Yf", "D", "Tilt", "Y0"):
        g.interface.new_socket(nme, in_out="INPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd, L = g.nodes, g.links.new
    gi, go = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")

    def m(op, a, b=None):
        n_ = nd.new("ShaderNodeMath")
        n_.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n_.inputs[i].default_value = float(v)
            else:
                L(v, n_.inputs[i])
        return n_.outputs[0]

    cap = nd.new("GeometryNodeCaptureAttribute")
    cap.domain = "FACE"
    L(gi.outputs["Geometry"], cap.inputs["Geometry"])
    pos = nd.new("GeometryNodeInputPosition").outputs[0]
    try:
        cap.capture_items.new("VECTOR", "p0")
    except Exception:
        pass
    L(pos, cap.inputs["p0"] if "p0" in cap.inputs else cap.inputs[1])
    s0 = nd.new("ShaderNodeSeparateXYZ")
    L(cap.outputs["p0"] if "p0" in cap.outputs else cap.outputs[1], s0.inputs[0])
    cx = m("ADD", m("MULTIPLY", m("FLOOR", m("DIVIDE", s0.outputs[0], 2.0)), 2.0), 1.0)
    cy = m("ADD", m("MULTIPLY", m("FLOOR", m("DIVIDE", s0.outputs[1], 2.0)), 2.0), 1.0)
    zig = m("ADD", m("MULTIPLY", m("SINE", m("MULTIPLY", cy, 0.31)), 1.1),
            m("MULTIPLY", m("SINE", m("ADD", m("MULTIPLY", cy, 0.83), 1.0)), 0.55))
    xr = m("ADD", gi.outputs["X0"], zig)
    dx = m("SUBTRACT", cx, xr)
    active = m("MULTIPLY", m("GREATER_THAN", cy, gi.outputs["Yf"]), m("LESS_THAN", cy, gi.outputs["Y0"]))
    wn = nd.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "2D"
    cc = nd.new("ShaderNodeCombineXYZ")
    L(cx, cc.inputs[0])
    L(cy, cc.inputs[1])
    L(cc.outputs[0], wn.inputs["Vector"])
    noise = wn.outputs["Value"]
    chasm = m("MULTIPLY", active, m("LESS_THAN", m("ABSOLUTE", dx), m("ADD", gi.outputs["W"], m("MULTIPLY", noise, 0.8))))
    far = m("MULTIPLY", active, m("GREATER_THAN", dx, 0.0))
    drop = m("ADD", gi.outputs["D"], m("MULTIPLY", dx, gi.outputs["Tilt"]))
    drop = m("ADD", drop, m("MULTIPLY", m("MULTIPLY", noise, gi.outputs["D"]), 0.35))
    dz = m("MULTIPLY", far, drop)
    sp = nd.new("GeometryNodeSetPosition")
    L(cap.outputs[0], sp.inputs["Geometry"])
    off = nd.new("ShaderNodeCombineXYZ")
    L(m("MULTIPLY", dz, -1.0), off.inputs[2])
    L(off.outputs[0], sp.inputs["Offset"])
    dg = nd.new("GeometryNodeDeleteGeometry")
    dg.domain = "FACE"
    L(sp.outputs[0], dg.inputs["Geometry"])
    L(chasm, dg.inputs["Selection"])
    L(dg.outputs[0], go.inputs[0])
    return g


def rip_set(E, **kw):
    for md in E.rip_mods:
        ins = md.properties.inputs if hasattr(md, "properties") else None
        for k, v in kw.items():
            ident = E.rip_ids[k]
            if ins is not None:
                getattr(ins, ident).value = float(v)
            else:
                md[ident] = float(v)
    for ob in E.rip_obs:
        ob.update_tag()


def build_p0(tl_ch, assets, res, samples):
    import movie_finale1 as MF1
    import ep10_entrance as EN
    import ep10_p4_build as P4
    from roblox import make_part, plastic_material, Gizmos
    EN.EXTRA_KEEP.extend([(4.0, -35.0, 4.0), (0.0, -28.0, 5.0), (12.5, -38.0, 6.0), (9.0, -44.0, 5.0)])   # P0's cameras: no trees
    EN.EXTRA_CLEAR.extend([(4.0, -36.0, 3.0), (11.0, -37.0, 4.0)])
    tl1 = json.load(open(os.path.join(REPO, "movie", "finale1", "timeline.json")))
    parts = {p["id"]: p for p in tl1["parts"]}
    for k in MF1.OFF:
        MF1.OFF[k] = parts[k]["offset"]
    EN.align(parts["p1"]["timeline"], None)
    b3 = parts["p3"]["timeline"]["beats"]
    for k in MF1.T3:
        if k in b3:
            MF1.T3[k] = b3[k][0]
    E = MF1.build(tl1, assets, res, samples)
    E.mouth, E.noob_mouth = {}, {}
    E.env = lambda t: 0.7
    E.end1 = tl1["length"]
    sc = E.sc
    landscape(sc, res)
    noob_skin(E.N)
    # the rip on the world's meshes (after world_fx)
    g = _rip_group()
    E.rip_mods, E.rip_obs = [], []
    W = E.W
    for ob in (W.terrain, W.logs, W.leaves, W.plants):
        md = ob.modifiers.new("rip_fx", "NODES")
        md.node_group = g
        E.rip_mods.append(md)
        E.rip_obs.append(ob)
    E.rip_ids = {it.name: it.identifier for it in g.interface.items_tree if it.item_type == "SOCKET" and it.in_out == "INPUT"}
    rip_set(E, X0=RIP_X, W=0.0, Yf=1e4, D=0.0, Tilt=0.0, Y0=RIP_Y0)
    # the chasm's walls (the world's columns have no faces between them): dark earth plates along both edges
    col = bpy.data.collections.new("rip")
    sc.collection.children.link(col)
    dirt = next((m for m in bpy.data.materials if m.name in ("w_dirt", "w_stone")), None)
    E.walls = []
    y = RIP_Y0
    while y > RIP_Y1:
        for side in (-1, 1):
            bpy.ops.mesh.primitive_cube_add(size=1)
            ob = bpy.context.active_object
            ob.name = f"rip_wall_{side}_{int(-y)}"
            ob.scale = (0.25, 2.05, 16.0)
            if dirt:
                ob.data.materials.append(dirt)
            for c_ in ob.users_collection:
                c_.objects.unlink(ob)
            col.objects.link(ob)
            E.walls.append((ob, side, y - 1.0))
        y -= 2.0
    # the glow below: an emissive floor far down, a violet light rising out of the gap
    bpy.ops.mesh.primitive_plane_add(size=1)
    fl = bpy.context.active_object
    fl.name = "rip_glow"
    fl.scale = (60, 120, 1)
    fl.location = (RIP_X, -45, -34)
    gm = bpy.data.materials.new("rip_glow")
    gm.use_nodes = True
    gb = gm.node_tree.nodes["Principled BSDF"]
    gb.inputs["Base Color"].default_value = (0.05, 0.0, 0.1, 1)
    gb.inputs["Emission Color"].default_value = (0.55, 0.12, 1.0, 1)
    gb.inputs["Emission Strength"].default_value = 0.0
    fl.data.materials.append(gm)
    fl.visible_shadow = False
    for c_ in fl.users_collection:
        c_.objects.unlink(fl)
    col.objects.link(fl)
    E.rip_glow = gb
    L_ = bpy.data.lights.new("rip_light", "AREA")
    L_.shape, L_.size, L_.size_y = "RECTANGLE", 5.0, 60.0
    L_.color, L_.energy = (0.6, 0.25, 1.0), 0.0
    E.rip_light = bpy.data.objects.new("rip_light", L_)
    E.rip_light.location = (RIP_X, -46, -6)
    E.rip_light.rotation_euler = (0, 0, 0)                      # pointing down: flipped below
    E.rip_light.rotation_euler = (math.radians(180), 0, 0)
    E.rip_light.visible_camera = False
    sc.collection.objects.link(E.rip_light)
    # the obby chunk: the Noob's first build, across the chasm
    mat = plastic_material()
    E.obby = []
    for k, (c, size, colr) in enumerate((((0.0, 0, 0), (3.0, 3.4, 0.6), "Bright red"),
                                         ((3.0, 0, 0), (3.0, 3.4, 0.6), "Bright yellow"),
                                         ((6.0, 0, 0), (3.0, 3.4, 0.6), "Bright blue"),
                                         ((7.0, 1.2, 1.5), (0.8, 0.8, 2.4), "Bright green"))):
        ob = make_part(col, f"p0_obby_{k}", size, colr, mat)
        ob.hide_render = True
        E.obby.append((ob, Vector(c), Vector(size)))
    E.giz0 = Gizmos(col)
    gizmos_small(E.giz0)
    # the BTools: back in his fist (glitching in)
    E.tool = P4._btool(col)
    P4.hold_tool(E.N, E.tool, "sl")
    for o in [E.tool] + list(E.tool.children_recursive):
        o.hide_render = True
    return E


def p0_noob_ground(E, t):
    """How far the ground under the Noob has dropped (m) and how far it has tilted."""
    s = t - P0_T["drop"]
    if s <= 0:
        return 0.0, 0.0
    return 0.5 * G_ * s * s * 0.55, 0.06 * s


def p0_clock(t):
    """The world slows through the rip (the sound does not): full speed to 0.55 s, then a third."""
    a = 0.55
    if t <= a:
        return t
    return a + (t - a) * lerp(1.0, 0.3, ss(a, a + 0.3, t)) - 0.0


def apply_p0(E, t):
    import movie_finale1 as MF1
    t1 = E.end1 + p0_clock(t)                               # FINALE 1/5's clock, carried on (slowed through the rip)
    MF1.apply(E, t1)
    # ------------------------------------------------ the rip
    front = RIP_Y0 - 70.0 * ss(P0_T["crack"], P0_T["open"] + 0.5, t)
    w = 1.3 * ss(P0_T["crack"], P0_T["open"], t) + 2.2 * ss(P0_T["open"], P0_T["reveal"] + 0.4, t) ** 1.3
    d, tilt = p0_noob_ground(E, t)
    rip_set(E, X0=RIP_X, W=w, Yf=front, D=d, Tilt=tilt, Y0=RIP_Y0)
    for ob, side, y in E.walls:
        on = y > front and w > 0.05
        ob.hide_render = not on
        xr = rip_x(y)
        if side < 0:
            ob.location = (xr - w - 0.15, y, -7.6)
        else:
            dz = d + (w + 0.15) * tilt
            ob.location = (xr + w + 0.15, y, -7.6 - dz)
    glow = ss(P0_T["crack"], P0_T["open"] + 0.6, t)
    E.rip_glow.inputs["Emission Strength"].default_value = 14.0 * glow
    E.rip_light.data.energy = 140000.0 * glow
    if t >= P0_T["open"]:                                   # off the cut: Null higher and further back (his swarm
        E.G.root.location = E.G.root.location + Vector((-2.0, 7.0, 6.0))      # hid the rip)
    # Null's surge: his key flares
    surge = math.exp(-((t - 0.15) / 0.25) ** 2)
    E.null_key.data.energy = E.base["null_key"] * (1 + 3.0 * surge)
    # ------------------------------------------------ the Noob: the ground goes from under him; the BTools; the obby
    N = E.N
    nl = Vector(N.root.location)
    if not hasattr(E, "n_anchor"):
        E.n_anchor = None
    fall = 0.0
    if t >= P0_T["drop"]:
        fall = min(d, 0.55)                                 # he drops with it a moment, then the obby catches him
    snap = ss(P0_T["snap"], P0_T["snap"] + 0.22, t)
    z = -fall * (1 - snap) + 0.0 * snap
    N.root.location = (nl.x, nl.y, nl.z + z)
    tool_on = t >= P0_T["tool"]
    flick = t < P0_T["tool"] + 0.18 and int((t - P0_T["tool"]) * 48) % 2 == 0
    for o in [E.tool] + list(E.tool.children_recursive):
        o.hide_render = not tool_on or flick
    if t >= P0_T["drop"] - 0.1:                             # he skids, turns to the gap, the tool comes up
        from noob import pose_noob
        from ep09_new import NF
        a = ss(P0_T["drop"] - 0.1, P0_T["tool"] + 0.1, t)
        yaw = lerp(12, -75, ss(P0_T["drop"] - 0.1, P0_T["drop"] + 0.35, t))
        pose_noob(N, {"root_yaw": yaw, "chest_lean": lerp(22, 6, a), "head_nod": -6,
                      "arm_sl": {"fwd": lerp(30, 100, a), "out": 6}, "arm_sr": {"fwd": lerp(30, -30, a), "out": lerp(6, 35, a)},
                      "leg_sl": {"fwd": lerp(30, 22, a)}, "leg_sr": {"fwd": lerp(-30, -16, a)}})
        N.root.rotation_euler = (0, 0, 0)
        noob_face(E, NF["shout"] if t < P0_T["snap"] + 0.2 else NF["shock"])
    # the obby: three tiles and a post, snapped in under him, across the chasm toward Steve's side
    base = Vector((rip_x(nl.y) - w - 0.2, nl.y, -0.3))
    specs = []
    for k, (ob, c, size) in enumerate(E.obby):
        t0 = P0_T["snap"] + 0.07 * k
        u = t - t0
        if u < 0:
            ob.hide_render = True
            continue
        ob.hide_render = False
        k_ = back_out(min(1.0, u / 0.2), 1.8)
        ob.scale = (max(0.02, k_),) * 3
        ob.location = base + c + Vector((1.5, 0, 0))
        if u < 0.35:
            specs.append({"m": Matrix.Translation(ob.location), "size": tuple(size * k_), "mode": "snap" if u > 0.2 else "resize",
                          "k": 1.0 if u > 0.2 else 0.0, "w": 0.05})
    E.giz0.draw(specs)
    # ------------------------------------------------ the cameras
    bpy.context.view_layer.update()
    hn = centre(N.head_mesh)
    if t < P0_T["open"]:                                     # 0A: 1/5's last wide, a beat on: the ground splits
        u = ss(0.0, P0_T["open"], t)
        loc = Vector((-2.7 + 1.2 * u, -45.0 + 0.6 * u, 4.6 + 0.6 * u))
        look = Vector((2.5 + 2.5 * u, -27.0, 7.0 - 2.5 * u))
        set_cam(E, loc, look, 19, 16.0, None, roll=0.6 * surge)
    else:                                                    # 0B: high 3/4 from Steve's side: the gap opens at the
        u = ss(P0_T["open"], P0_T["end"] + 0.2, t)          # Noob's feet; the obby; then a crane up and back
        loc = Vector((rip_x(nl.y) - 7.0 - 5.0 * u, nl.y + 5.5 + 4.0 * u, 5.0 + 6.5 * u ** 1.3))
        look = Vector((rip_x(nl.y) + 1.6 + 0.6 * u, nl.y - 0.5 - 3.0 * u, 0.2 - 3.0 * u))
        sh = 0.4 * math.exp(-((t - P0_T["drop"]) / 0.15) ** 2) + 0.3 * math.exp(-((t - P0_T["snap"]) / 0.1) ** 2)
        set_cam(E, loc, look, 22 - 3 * u, 10.0, (hn - loc).length, roll=sh * math.sin(t * 60), pitch=sh * math.sin(t * 47))
    E.sc.render.motion_blur_shutter = 0.4


def finish_p0(E, path, mist):
    import ep10_entrance as EN
    EN.finish(path, mist)


# ================================================================== P4: the Noob builds
def build_p4(tl, assets, res, samples):
    import ep10_p4_build as P4
    P4.align(tl)
    E = P4.build(tl, assets, res, samples)
    E.tool_head = None
    landscape(E.sc, res)
    noob_skin(E.N)
    gizmos_small(E.giz)
    _fill_lip(E)
    _move_pillar(E)
    I = E.I
    void_dressing(E, E.sc, Vector((0, -10, I.bridge_z - 30)), (-80, 80, -80, 60, -12, 6))
    E.sun = next((o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"), None)
    E.sun0 = (E.sun.rotation_euler.copy(), E.sun.data.energy, tuple(E.sun.data.color)) if E.sun else None
    return E


def _fill_lip(E):
    """The black holes in front of Steve's feet (P4 D): the old bridge's ragged broken end (island.py leaves every
    other plank out where it stops). Seen from the over-the-shoulder shot they read as a glitch: plank blocks fill
    exactly those cells."""
    from island import BRIDGE_Y
    I = E.I
    plank = next((m for m in bpy.data.materials if "plank" in m.name), None)
    if plank is None:
        return
    l0, r0 = I.chasm(BRIDGE_Y)
    reach = r0 - 0.66 * (r0 - l0)
    Y0 = int(BRIDGE_Y)
    E.lip_fill = []
    for x in range(int(math.floor(reach)), int(math.ceil(r0)) + 3):
        for dy in (-1, 0, 1):
            if x < reach + 1.2 and (dy + x) % 2 == 0:
                bpy.ops.mesh.primitive_cube_add(size=1)
                ob = bpy.context.active_object
                ob.name = f"lip_fill_{x}_{dy}"
                ob.location = (x + 0.5, Y0 + dy + 0.5, I.bridge_z - 0.5)
                ob.data.materials.append(plank)
                ob.hide_render = True
                E.lip_fill.append(ob)
    print("lip fill:", len(E.lip_fill), "blocks")


def _move_pillar(E):
    """The tall yellow obby pillar that stood on the Noob's head at 0:02.5: moved left (along his path's side)."""
    plan = E.plan
    best = None
    for p, ob in zip(plan.parts, E.objs):
        if p["kind"] == "riser" and p["colour"] in ("Bright yellow", "Lime green") and p["size"][2] > 2.5:
            if best is None or p["t0"] < best[0]["t0"]:
                best = (p, ob)
    if best:
        p, ob = best
        p["at"] = p["at"] + Vector((-1.6, 1.2, 0))
        print("pillar moved:", ob.name, tuple(round(v, 2) for v in p["at"]))


def apply_p4(E, t):
    import ep10_p4_build as P4
    T = P4.T
    true_head = E.tool_head
    P4.apply(E, t)
    # the parts he drags come from beside the tool, off his face (screen-left of him from the camera's side)
    if E.tool_head is not None:
        nb, nd, _ = P4.noob_at(E, t)
        side = Vector((-nd.y, nd.x, 0)).normalized()
        E.tool_head = E.tool_head + side * 1.3 + Vector((0, 0, 0.5))
    for ob in getattr(E, "lip_fill", []):
        ob.hide_render = False
    void_drift(E, t)
    # the cameras, reframed for 16:9
    loc, look, lens, fstop, focus, shake, roll = P4.camera(E, t)
    nb, nd, _ = P4.noob_at(E, t)
    if t < T["b"]:                                           # A: further back, lower: his whole run and the parts
        loc = loc + (loc - look).normalized() * 1.6
        lens *= 0.72
    elif t < T["b2"]:
        loc = loc + (loc - look).normalized() * 0.9
        lens *= 0.66
    elif t < T["c"]:
        lens *= 0.66
    elif t < T["d"]:                                         # C: Patch's view: a smooth crane, no whip pans
        u = ss(T["c"], T["d"], t)
        PA = P4.PATCH_AT
        loc = PA + Vector((6.0 * (u - 0.5), -4.0 + 3.0 * u, 2.0 - 6.0 * u))
        look = Vector((lerp(-12.0, -4.0, ss(0.0, 1.0, u)), -12.0 + 2.0 * u, -2.0))
        lens, fstop, focus, shake, roll = 22.0, 8.0, None, 0.25, 0.0
    elif t < T["e"]:                                         # D: over his shoulder, wider
        loc = loc + (loc - look).normalized() * 1.0
        lens *= 0.7
    else:                                                    # E: Patch close
        lens *= 0.66
    from ep10_p2_omg import handheld
    y1, p1, r1 = handheld(t, shake * 0.8)
    set_cam(E, loc, look, lens, fstop, focus, roll=r1 + roll, yaw=y1, pitch=p1)
    E.key.location = loc + Vector((1.2, 0, 1.6))
    E.key.rotation_euler = (look - E.key.location).to_track_quat("-Z", "Y").to_euler()
    # the light: the aerial in a low sunset key from the side (not lit from the top), the sky fill down
    I = E.I
    if not hasattr(E, "sun_base"):
        E.sun_base = (I.sun.rotation_euler.copy(), I.sun.data.energy, tuple(I.sun.data.color),
                      I.W.sky_lit.inputs["Strength"].default_value)
    r0, e0, c0, f0 = E.sun_base
    if T["c"] <= t < T["d"]:
        az, el = math.radians(120), math.radians(9)
        to_sun = Vector((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)))
        I.sun.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler()
        I.sun.data.energy = e0 * 1.25
        I.sun.data.color = (1.0, 0.68, 0.52)
        I.W.sky_lit.inputs["Strength"].default_value = f0 * 0.45
    else:
        I.sun.rotation_euler, I.sun.data.energy, I.sun.data.color = r0, e0, c0
        I.W.sky_lit.inputs["Strength"].default_value = f0
    E.sc.render.motion_blur_shutter = 0.35 if T["c"] <= t < T["d"] else 0.5


def finish_p4(E, path, mist):
    import ep10_p4_build as P4
    P4.finish(path, mist)


# ================================================================== P5: deja vu
FLASH = 0.8


def flashes(T):
    """The four memory flashes (start times, part clock)."""
    s = T["steve_412"]
    return [s + 0.25 + 1.2 * k for k in range(4)]


def build_p5(tl, tex, assets, res, samples):
    import ep10_p5_dejavu as P5
    P5.align(tl)
    E = P5.build(tl, tex, assets, res, samples)
    landscape(E.sc, res)
    noob_skin(E.N)
    _fill_lip(E)
    I = E.I
    void_dressing(E, E.sc, Vector((0, -10, I.bridge_z - 30)), (-80, 80, -80, 60, -12, 6))
    # the trap, in the memory: Steve's half-built obsidian frame, on the island's grass (night)
    from world import material
    B = os.path.join(assets, "mcprep", "resourcepacks", "mcprep_default", "assets", "minecraft", "textures", "block")
    obs = bpy.data.materials.get("w_obsidian") or material("w_obsidian", os.path.join(B, "obsidian.png"), rough=0.35, spec=0.6)
    from island import BRIDGE_Y
    l0, r0 = I.chasm(BRIDGE_Y)
    best = None                                             # open ground beside the bridge's island end
    for dx in range(3, 12):
        for dy in (-7, -6, -5, 5, 6, 7):
            x_, y_ = int(math.ceil(r0)) + dx, int(BRIDGE_Y) + dy
            h_ = I.H.get((x_, y_))
            if h_ is None:
                continue
            ok = all(I.H.get((x_ + a, y_ + b)) == h_ for a in (-2, -1, 0, 1, 2, 3, 4) for b in (-3, -2, -1, 0, 1))
            if ok and (best is None or dx < best[0]):
                best = (dx, x_, y_, h_)
    if best:
        E.trap_at = Vector((best[1], best[2], best[3]))
    else:
        E.trap_at = Vector((int(math.ceil(r0)) + 5, int(BRIDGE_Y) + 6, I.bridge_z))
    print("trap at", tuple(E.trap_at))
    E.trap = []
    for k, (dx, dz) in enumerate(((0, 0), (1, 0), (2, 0), (3, 0), (0, 1), (0, 2), (0, 3), (3, 1), (3, 2))):
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"trap_obsidian_{k}"
        ob.location = E.trap_at + Vector((dx + 0.5, 0.5, dz + 0.5))
        ob.data.materials.append(obs)
        ob.hide_render = True
        E.trap.append(ob)
    E.sun = next((o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"), None)
    E.sun_e = E.sun.data.energy if E.sun else 0.0
    E.sun_c = tuple(E.sun.data.color) if E.sun else (1, 1, 1)
    E.key_e = E.key.data.energy
    E.world_bg = None
    w = bpy.context.scene.world
    if w and w.node_tree:
        E.world_bg = [n.inputs["Strength"] for n in w.node_tree.nodes if n.type == "BACKGROUND"]
        E.world_bg0 = [s.default_value for s in E.world_bg]
    return E


def apply_p5(E, t):
    import ep10_p5_dejavu as P5
    from pose import pose
    from noob import pose_noob
    from ep09_new import flat, unflat
    T = P5.T
    plan = E.plan
    for ob in getattr(E, "lip_fill", []):
        ob.hide_render = False
    rb = bpy.data.objects.get("rbx_bridge_reach")
    if rb:
        rb.hide_render = True
    for ob in E.trap:
        ob.hide_render = True
    E.key.data.energy = E.key_e
    if E.sun:
        E.sun.data.energy = E.sun_e
        E.sun.data.color = E.sun_c
    if E.world_bg:
        for s, v in zip(E.world_bg, E.world_bg0):
            s.default_value = v
    void_drift(E, t)
    fl = flashes(T)
    k_fl = next((k for k, f0 in enumerate(fl) if f0 <= t < f0 + FLASH), None)
    look = {"dv": 0.0, "flash": 0.0, "memory": 0.0, "wince": 0.0}
    wince0 = T["noob_running"] + 0.88
    # the published part's frame first (the Noob running at us, the world, Null)
    if T["steve_412"] <= t < T["snap"] or wince0 <= t < T["steve_412"]:
        # the ghost loops are out: the Noob alone; the world held where the memory caught it
        P5.apply(E, min(t, wince0 - 0.01))
        for c in E.clones:
            for o in [c.root] + list(c.root.children_recursive):
                o.hide_render = True
        for o in E.old.root.children_recursive:
            o.hide_render = True
    else:
        P5.apply(E, t)                                       # no smear and no ghost split: the memory comes as flashes
        for c in E.clones:
            for o in [c.root] + list(c.root.children_recursive):
                o.hide_render = True
        for o in E.old.root.children_recursive:
            o.hide_render = True
    S, N = E.S, E.N
    S.holder.hide_render = False
    Sp = E.Sp
    bpy.context.view_layer.update()
    if k_fl is not None:
        u = (t - fl[k_fl]) / FLASH
        look["memory"] = 1.0
        look["flash_k"] = k_fl
        look["flash_u"] = u
        _flash(E, k_fl, u)
        return look
    if wince0 <= t < T["snap"]:                             # Steve: the memories slam in; he clutches his head
        u = ss(wince0, wince0 + 0.25, t)
        lib = json.load(open(os.path.join(HERE, "poses_lib.json")))
        sp = flat(lib["idle (Benly 2.2)"])
        b = 0.6 * math.sin(t * 7.0)
        late = ss(T["steve_412"] + 3.5, T["snap"], t)
        pz = {"chest_lean": lerp(4, 16, u) - 6 * late, "head_nod": lerp(-4, 14, u) + b - 8 * late, "head_tilt": 6 * u,
              "hips_drop": 0.1 * u,
              "arm_sl": {"fwd": lerp(10, 150, u), "out": lerp(12, 38, u), "elbow": lerp(18, 125, u)},
              "arm_sr": {"fwd": lerp(10, 150, u), "out": lerp(12, 38, u), "elbow": lerp(18, 125, u)}}
        hands_down = ss(T["steve_412"] + 3.2, T["steve_412"] + 3.9, t)   # "412 times.": the hands slide down
        if hands_down > 0:
            for a in ("arm_sl", "arm_sr"):
                pz[a] = {"fwd": lerp(150, 14, hands_down), "out": lerp(38, 14, hands_down), "elbow": lerp(125, 22, hands_down)}
        for k, v in flat(pz).items():
            sp[k] = v
        pose(S.arm, unflat(sp))
        S.holder.location = Sp
        S.holder.rotation_euler = (0, 0, math.radians(-90))
        sq = u * (1 - 0.6 * hands_down)
        face = {"both_open": lerp(1.0, 0.18, sq), "both_to": 0.1, "both_py": -0.2 * hands_down,
                "bb_squeeze": 1.3 * sq, "bb_tilt": lerp(-0.5, 0.4, sq) - 0.9 * hands_down, "bb_raise": -0.3 * sq + 0.3 * hands_down,
                "m_o": 0.12 * sq, "m_w": 2.1, "m_arch": 0.18}
        steve_face(E, face, E.mouth.get("steve", {}).get(int(round(t * FPS))) if t >= T["steve_412"] else None)
        look["wince"] = 1.0
        hs = centre(S.face, S.holder.matrix_world)
        # close on him, from the front-left, creeping in
        cr = ss(wince0, T["snap"], t)
        loc = hs + Vector((-1.75 + 0.45 * cr, -1.0 + 0.25 * cr, -0.12))
        set_cam(E, loc, hs + Vector((0, 0, -0.08)), 32 + 6 * cr, 2.2, None,
                roll=0.4 * math.exp(-((t - wince0) / 0.12) ** 2) * math.sin(t * 70))
        return look
    # the published cameras, reframed
    hs = centre(S.face, S.holder.matrix_world)
    tc = P5.clock(t)
    loc, lk, lens, fstop, focus, shake = P5.camera(E, t, tc, hs)
    if t < T["noob_running"]:                                # A: Steve close: a little wider, room beside him
        loc = loc + (loc - lk).normalized() * 0.55
        lens *= 0.8
    elif t < T["snap"]:                                      # B: through his eyes
        lens *= 0.62
    else:                                                    # C: "I built a trap."
        lens *= 0.74
    from ep10_p2_omg import handheld
    y1, p1, r1 = handheld(tc, shake)
    set_cam(E, loc, lk, lens, fstop, focus, roll=r1, yaw=y1, pitch=p1)
    E.key.location = loc + Vector((0.8, 0.6, 1.4))
    E.key.rotation_euler = (lk - E.key.location).to_track_quat("-Z", "Y").to_euler()
    E.sc.render.motion_blur_shutter = 0.5
    return look


def _flash(E, k, u):
    """One memory flash (u 0..1 through its 0.8 s): crisp, a past loop seen from its own angle."""
    from pose import pose
    from noob import pose_noob
    from ep09_new import flat, unflat, NF, SF
    S, N, plan = E.S, E.N, E.plan
    Sp = E.Sp
    deck = plan.deck
    lib = json.load(open(os.path.join(HERE, "poses_lib.json")))
    sp = flat(lib["idle (Benly 2.2)"])
    E.S.holder.hide_render = False
    N.root.rotation_euler = (0, 0, 0)
    ey = plan.lip.y - 1.35                                  # the bridge's side edge (-y): they go off the side
    if k == 0:                                              # a past Noob falling off the bridge into the void
        x = Sp.x - 2.0
        z = deck - 0.5 * G_ * (0.3 + 0.9 * u) ** 2
        pose_noob(N, {"root_yaw": 0, "chest_lean": -20, "head_nod": 20, "arm_sl": {"fwd": 165, "out": 25},
                      "arm_sr": {"fwd": 150, "out": 35}, "leg_sl": {"fwd": 30}, "leg_sr": {"fwd": -15}})
        N.root.location = (x - 0.4, ey - 1.5, z)
        N.root.rotation_euler = (math.radians(-20 * u), math.radians(10), 0)
        noob_face(E, NF["shock"])
        for kk, v in flat({"chest_lean": 30, "head_nod": 25, "arm_sl": {"fwd": 120, "out": 10, "elbow": 10},
                           "arm_sr": {"fwd": 70, "out": 20, "elbow": 30}}).items():
            sp[kk] = v
        pose(S.arm, unflat(sp))
        S.holder.location = Vector((x + 0.5, ey + 0.4, deck))
        S.holder.rotation_euler = (0, 0, 0)                  # facing -y: over the edge
        steve_face(E, SF["scared"])
        loc = Vector((x + 1.0, ey - 8.0, deck + 1.6))
        set_cam(E, loc, Vector((x, ey - 1.5, deck - 2.2 - 1.2 * u)), 24, 8.0, None)
    elif k == 1:                                            # Steve's hand reaching down, missing the Noob's
        x = Sp.x - 1.0
        for kk, v in flat({"chest_lean": 58, "head_nod": 28, "hips_drop": 0.3,
                           "arm_sl": {"fwd": 140, "out": 4, "elbow": 4}, "arm_sr": {"fwd": 40, "out": 30, "elbow": 40}}).items():
            sp[kk] = v
        pose(S.arm, unflat(sp))
        S.holder.location = Vector((x, ey + 0.35, deck))
        S.holder.rotation_euler = (0, 0, 0)
        steve_face(E, {"both_to": 0.4, "both_tm": 0.45, "both_ti": 0.35, "both_ps": 0.6, "bb_tilt": -0.9, "bb_raise": 0.5,
                       "m_o": 0.7, "m_w": 2.0, "m_up": 0.9})
        z = deck - 1.9 - 1.6 * u ** 1.5
        pose_noob(N, {"root_yaw": 180, "chest_lean": -10, "head_nod": 25, "arm_sl": {"fwd": 170, "out": 6},
                      "arm_sr": {"fwd": 150, "out": 25}, "leg_sl": {"fwd": 20}, "leg_sr": {"fwd": -10}})
        N.root.location = (x - 0.2, ey - 1.3, z)
        noob_face(E, NF["scared"])
        c = Vector((x - 0.1, ey - 0.8, deck - 0.9))
        loc = Vector((x + 1.4, ey - 7.2, deck + 0.3))
        set_cam(E, loc, c, 28, 5.0, None)
        E.key.location = loc + Vector((0.5, 0.5, 1.5))
        E.key.rotation_euler = (c - E.key.location).to_track_quat("-Z", "Y").to_euler()
    elif k == 2:                                            # another loop: the old Noob running at us on the rainbow
        from ep10_p5_dejavu import run_pose
        x = -5.5 + 3.2 * u
        o = E.old
        for ob in o.root.children_recursive:
            ob.hide_render = False
        o.root.location = (x, plan.lip.y, deck)
        o.root.rotation_euler = (0, 0, math.radians(90))
        sw = math.sin(2 * math.pi * 2.6 * u * FLASH)
        for nm, a in (("arm_r", -62 * sw), ("arm_l", 62 * sw), ("leg_r", 46 * sw), ("leg_l", -46 * sw)):
            o.parts[nm].rotation_euler = (math.radians(a), 0, 0)
        N.root.location = (0, 0, -300)
        S.holder.hide_render = True
        c = Vector((x, plan.lip.y, deck + 1.2))
        set_cam(E, c + Vector((4.2, 0.6, 0.1)), c + Vector((0, 0, 0.1)), 30, 3.0, None)
    else:                                                   # the trap: Steve alone at night, stacking obsidian
        for ob in E.trap:
            ob.hide_render = False
        top = E.trap[-1]
        top.location = E.trap_at + Vector((3.5, 0.5, 2.5 + 0.7 * (1 - ss(0.1, 0.45, u))))
        N.root.location = (0, 0, -300)
        for kk, v in flat({"chest_lean": 18, "head_nod": 8, "arm_sl": {"fwd": 95, "out": 5, "elbow": 30},
                           "arm_sr": {"fwd": 20, "out": 15, "elbow": 30}}).items():
            sp[kk] = v
        pose(S.arm, unflat(sp))
        S.holder.location = E.trap_at + Vector((4.2, -1.6, 0))
        S.holder.rotation_euler = (0, 0, math.radians(30))
        steve_face(E, {"both_to": -0.25, "both_tm": -0.2, "both_py": -0.2, "bb_tilt": 0.5, "bb_squeeze": 0.6, "m_arch": 0.1})
        if E.sun:
            E.sun.data.energy = E.sun_e * 0.5
            E.sun.data.color = (0.6, 0.7, 1.0)
        if E.world_bg:
            for s in E.world_bg:
                s.default_value *= 0.6
        c = E.trap_at + Vector((3.2, 0.5, 2.2))
        c = E.trap_at + Vector((2.6, -0.3, 1.6))
        loc = E.trap_at + Vector((6.8, -5.4, 1.5))           # beside him: Steve in front, the frame behind him
        hg = E.I.H.get((int(math.floor(loc.x)), int(math.floor(loc.y))))
        if hg is not None:
            loc.z = max(loc.z, hg + 0.8)                     # never under the ground
        set_cam(E, loc, c, 26, 5.0, None)
        E.key.data.energy = 700.0
        E.key.location = c + Vector((-0.5, -2.2, 1.4))
        E.key.rotation_euler = (c - E.key.location).to_track_quat("-Z", "Y").to_euler()
    E.sc.render.motion_blur_shutter = 0.15


def finish_p5(E, path, mist, look):
    import numpy as np
    from PIL import Image
    import ep10_p4_build as P4
    P4.finish(path, mist)
    if not look.get("memory") and not look.get("wince"):
        return
    im = Image.open(path).convert("RGB")
    a = np.asarray(im, np.float32) / 255.0
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    if look.get("memory"):
        rnd = np.random.default_rng(int(os.path.basename(path)[:-4]))
        lum = a @ np.array([0.3, 0.59, 0.11], np.float32)
        cool = np.stack([lum * 0.96, lum * 1.0, lum * 1.08], -1)       # drained, a cold print
        a = a * 0.35 + cool * 0.65
        a = (a - 0.5) * 1.12 + 0.5                                      # crisp, a little contrast
        a = np.clip(a * 1.18, 0, 1)
        a *= (1 - 0.5 * np.clip((r - 0.4) / 0.85, 0, 1) ** 1.4)[..., None]     # the dark vignette
        a += rnd.normal(0, 0.035, (h, w, 1)).astype(np.float32)          # light grain
        a *= (1 - 0.06 * (np.arange(h) % 3 == 0))[:, None, None]         # faint scanlines
        u = look.get("flash_u", 0.5)
        a = a + (1 - a) * 0.35 * max(0.0, 1 - u / 0.06)                 # the cut in: a quick bloom (one frame)
        a *= 1 - 0.06 * math.sin(int(os.path.basename(path)[:-4]) * 2.3) ** 2   # a projector's flicker
    else:
        a *= (1 - 0.3 * np.clip((r - 0.5) / 0.8, 0, 1) ** 1.5)[..., None]
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(path)


# ================================================================== P6: the fall
def build_p6(tl, tex, assets, res, samples):
    import ep10_p6_fall as P6
    P6.align(tl)
    b = tl.get("beats", {})
    P6.T["scan"] = b["scan"][0] if "scan" in b else P6.T["patch_omg_end"] + 0.1
    P6.T["scan_end"] = b["scan"][1] if "scan" in b else P6.T["scan"] + 0.75
    E = P6.build(tl, tex, assets, res, samples)
    landscape(E.sc, res)
    noob_skin(E.N)
    I = E.I
    void_dressing(E, E.sc, Vector((0, -10, I.bridge_z - 30)), (-80, 80, -80, 60, -12, 6))
    # the scan: a grid of cyan lines sweeping down over Null (the cutaway)
    sm = bpy.data.materials.new("scan_grid")
    sm.use_nodes = True
    nt = sm.node_tree
    out = next(n_ for n_ in nt.nodes if n_.type == "OUTPUT_MATERIAL")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.2, 0.9, 1.0, 1)
    em.inputs["Strength"].default_value = 6.0
    out_s = em.outputs[0]
    nt.links.new(out_s, out.inputs["Surface"])
    E.scan_lines = []
    for k in range(7):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.02, major_segments=48, minor_segments=4)
        ob = bpy.context.active_object
        ob.name = f"scan_ring_{k}"
        ob.data.materials.append(sm)
        ob.visible_shadow = False
        ob.hide_render = True
        E.scan_lines.append(ob)
    E.null_c = Vector((E.XE - 26.0, E.Y0 + 7.0, E.deck - 8.0))
    # Patch's scan beam, long enough to reach Null (his own is a short cone)
    bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=1.0, vertices=12)
    bm_ = bpy.context.active_object
    bm_.name = "scan_beam_long"
    bm_.data.materials.append(sm)
    bm_.visible_shadow = False
    bm_.hide_render = True
    E.long_beam = bm_
    return E


def apply_p6(E, t):
    import ep10_p6_fall as P6
    T = P6.T
    look = P6.apply(E, t)
    void_drift(E, t)
    for ob in getattr(E, "lip_fill", []):
        ob.hide_render = False
    rb = bpy.data.objects.get("rbx_bridge_reach")         # the violet reach part: not under them (they stand on oak)
    if rb:
        rb.hide_render = True
    for ob in E.scan_lines:
        ob.hide_render = True
    E.long_beam.hide_render = True
    tau = P6.clock(t)
    S, N, Pt = E.S, E.N, E.Pt
    XE, deck, Y0 = E.XE, E.deck, E.Y0
    yc = Y0 + 0.5
    bpy.context.view_layer.update()
    # ---- the wake-up on the oak planks: the Noob 0.3 m off, hands on Steve's shoulders
    if tau < T["run"]:
        sx = Vector(S.holder.location)
        nl = Vector(N.root.location)
        hs = centre(S.face, S.holder.matrix_world)
        hn = centre(N.head_mesh)
        gap = (hs.x - hn.x)
        want = 0.3 + 0.42                                     # head centres: 0.3 m between faces (heads ~0.4 deep)
        if gap < want:
            N.root.location = (nl.x - (want - gap), nl.y, nl.z)
        S.holder.rotation_euler = (0, 0, S.holder.rotation_euler.z)
    # ---- the landing: they tumble onto the stub's top (not hanging off its face)
    if tau >= P6.W.get("leap_S", 1e9) - 0.001:
        _p6_land(E, t, tau)
    # ---- Patch at the side, 3/4 to us, his beam on Null
    if tau >= T["hang"] - 0.15:
        _p6_patch(E, t, tau)
    # ---- the cameras
    bpy.context.view_layer.update()
    hs = centre(S.face, S.holder.matrix_world)
    hn = centre(N.head_mesh)
    pa = Vector(Pt.root.location)
    from ep10_p2_omg import handheld
    lens_k = 0.7
    if T["patch_omg_end"] - 0.4 <= t < T["steve_seen"] - 0.02:          # the cutaway: what Patch scanned
        u = ss(T["patch_omg_end"] - 0.4, T["steve_seen"], t)
        c = E.null_c + Vector((0, 0, 8.0))
        _scan(E, u)
        loc = Vector((XE - 6.0 - 1.5 * u, Y0 - 8.0, deck + 9.0))
        set_cam(E, loc, c + Vector((0, 0, 1.0)), 24 + 6 * u, 16.0, None)
        look["cut"] = 1.0
        return look
    name, t0, t1 = P6.which(t)
    if tau < P6.W.get("leap_S", 1e9) - 0.001 or name in ("S1", "S2", "S3"):
        loc, lk, lens, fstop, focus, sh, roll = P6.camera(E, t, tau)
        if name == "S1":                                     # the wake-up: a two-shot, both faces, side on
            mid = 0.5 * (hs + hn)
            loc = mid + Vector((1.5, -2.3, -0.05))
            lk = mid + Vector((-0.15, 0, -0.08))
            lens, focus = 30, (hn - loc).length
        elif name == "S2":
            lens *= 0.75
        else:
            lens *= lens_k
        y1, p1, r1 = handheld(t, sh)
        set_cam(E, loc, lk, lens, fstop, focus, roll=r1, yaw=y1, pitch=p1)
    else:
        _p6_cam(E, t, tau, hs, hn, pa)
    E.sc.render.motion_blur_shutter = 0.3
    return look


def _scan(E, u):
    """Patch's scan over Null: rings of cyan light sliding down his body."""
    c = E.null_c + Vector((0, 0, 8.0))
    for k, ob in enumerate(E.scan_lines):
        z = 8.0 - 16.0 * ((u * 1.4 + k / len(E.scan_lines)) % 1.0)
        r = 5.0 * math.sqrt(max(0.05, 1 - (z / 9.0) ** 2))
        ob.hide_render = False
        ob.location = c + Vector((0, 0, z))
        ob.scale = (r, r, 1)
        ob.rotation_euler = (math.radians(8), 0, 0)


def _p6_land(E, t, tau):
    """After the leap: a tucked jump (knees up), a level arc over the gap, they come down on the stub's top and
    tumble; Steve ends on his back, feet toward the void, and pushes up onto his elbow; the Noob lands beside him
    and gets up on his knees."""
    import ep10_p6_fall as P6
    from pose import pose
    from noob import pose_noob
    from ep09_new import flat, unflat, SF, NF
    T, W = P6.T, P6.W
    S, N = E.S, E.N
    XE, deck = E.XE, E.deck
    lib = json.load(open(os.path.join(HERE, "poses_lib.json")))
    out = {}
    for k in ("S", "N"):
        leap = W["leap_" + k]
        land = W["land"]
        x0, v = P6.run_x(E, k, leap)
        y = E.lane[k]
        xl = XE + (1.1 if k == "S" else 1.4)                    # where they come down: on the stub's top
        if tau < land:
            s = (tau - leap) / max(0.05, land - leap)
            x = lerp(x0, xl, s)
            z = deck + 1.1 * math.sin(math.pi * s)
            out[k] = ("air", Vector((x, y, z)), s)
        else:
            out[k] = ("down", Vector((xl, y, deck)), tau - land)
    # ---------------- Steve
    st, p, s = out["S"]
    sp = flat(lib["idle (Benly 2.2)"])
    if st == "air":                                           # tucked: knees up, arms forward
        pz = {"chest_lean": 22, "head_nod": -10, "hips_drop": 0.35,
              "arm_sl": {"fwd": 95, "out": 12, "elbow": 30}, "arm_sr": {"fwd": 95, "out": 12, "elbow": 30},
              "foot_sl": {"y": -0.35, "z": 0.65}, "foot_sr": {"y": -0.25, "z": 0.55}}
        for kk, v in flat(pz).items():
            sp[kk] = v
        pose(S.arm, unflat(sp))
        turn = ss(0.3, 1.0, s)                                # he twists round in the air (to land facing back)
        S.holder.location = p
        S.holder.rotation_quaternion = Quaternion((0, 0, 1), math.radians(lerp(90, 270, turn)))
        S.holder.rotation_mode = "QUATERNION"
        S.holder.rotation_quaternion = Quaternion((0, 0, 1), math.radians(lerp(90, 270, turn)))
        steve_face(E, SF["scared"])
    else:
        # down on his back (rolled back), feet to the void (-x), head toward the island; then up on his right elbow
        roll = ss(0.0, 0.18, s)
        prop = ss(T["hang"] + 0.3, T["hang"] + 0.9, P6.clock(t)) if True else 0.0
        seen = T["steve_seen"]
        lift = ss(seen - 0.2, seen + 0.5, t)                   # higher on the elbow as he speaks
        back = lerp(0.0, lerp(78, 52, prop) - 14 * lift, roll)  # how far he lies back (deg from upright)
        pz = {"chest_lean": lerp(0, -10, prop), "head_nod": lerp(-10, 22, prop) - 6 * lift, "hips_drop": 0.0,
              "arm_sr": {"fwd": lerp(20, -55, prop), "out": lerp(15, 32, prop), "elbow": lerp(20, 95, prop)},
              "arm_sl": {"fwd": lerp(20, 25, prop), "out": 22, "elbow": 40},
              "foot_sl": {"y": -0.55 * roll, "z": 0.25 * roll}, "foot_sr": {"y": -0.3 * roll, "z": 0.15 * roll}}
        # "I've seen enough.": the free arm shoves Patch's beam aside
        sh = ss(seen - 0.15, seen + 0.15, t) * (1 - ss(seen + 0.7, seen + 1.1, t))
        if sh > 0:
            pz["arm_sl"] = {"fwd": lerp(25, 80, sh), "out": lerp(22, -25, sh), "elbow": lerp(40, 10, sh)}
        for kk, v in flat(pz).items():
            sp[kk] = v
        pose(S.arm, unflat(sp))
        S.holder.rotation_mode = "QUATERNION"
        yaw = Quaternion((0, 0, 1), math.radians(-90))         # facing -x: the void, Null
        S.holder.rotation_quaternion = yaw @ Quaternion((1, 0, 0), math.radians(-back))
        # rotating about his feet keeps him on the planks: only his back's half-depth lifts him as he lies down
        S.holder.location = p + Vector((0, 0, 0.24 * math.sin(math.radians(back))))
        dl = T["steve_delete"]
        hard = ss(seen - 0.1, seen + 0.6, t)
        smirk = ss(dl + 1.5, dl + 2.1, t)
        face = {"both_to": lerp(0.3, -0.15, hard), "both_tm": lerp(0.35, -0.1, hard), "both_ti": 0.0,
                "both_ps": lerp(0.7, 0.85, hard), "bb_tilt": lerp(-0.6, 0.9, hard), "bb_squeeze": 1.3 * hard,
                "bb_raise": lerp(0.3, -0.3, hard)}
        if t < seen - 0.2:
            face = dict(SF["scared"])
        if smirk > 0:
            face.update({"m_arch": -0.12 * smirk, "m_tilt": 0.14 * smirk, "both_bm": 0.2 * smirk})
        steve_face(E, face, E.mouth.get("steve", {}).get(int(round(t * FPS))))
    # ---------------- the Noob
    st, p, s = out["N"]
    if st == "air":
        pose_noob(N, {"root_yaw": 90, "chest_lean": 25, "head_nod": -15, "arm_sl": {"fwd": 120, "out": 15},
                      "arm_sr": {"fwd": 120, "out": 15}, "leg_sl": {"fwd": 70}, "leg_sr": {"fwd": 40}})
        N.root.location = p
        N.root.rotation_euler = (0, 0, 0)
        noob_face(E, NF["scared"])
    else:
        # landed belly-down, he scrambles up onto his knees, facing back at the void beside Steve
        up = ss(0.15, 0.7, s)
        pose_noob(N, {"root_yaw": -90 * up + 90 * (1 - up), "chest_lean": lerp(60, 8, up), "head_nod": lerp(-30, 4, up),
                      "arm_sl": {"fwd": lerp(80, 30, up), "out": 12}, "arm_sr": {"fwd": lerp(80, 25, up), "out": 12},
                      "leg_sl": {"fwd": lerp(-10, 90, up)}, "leg_sr": {"fwd": lerp(-10, 90, up)}})
        N.root.location = p + Vector((0, 0, lerp(0.0, -0.75, up)))
        N.root.rotation_euler = (math.radians(lerp(-60, 0, up)), 0, 0)
        dl = T["steve_delete"]
        noob_face(E, NF["scared"] if t < dl + 0.3 else NF["shock"], E.mouth.get("noob", {}).get(int(round(t * FPS))))


def _p6_patch(E, t, tau):
    """Patch rises at their side (screen-right of them), turned 3/4 toward the camera, his beam on Null."""
    import ep10_p6_fall as P6
    T = P6.T
    Pt = E.Pt
    XE, deck, Y0 = E.XE, E.deck, E.Y0
    u = ss(T["hang"] - 0.15, T["hang"] + 0.7, tau)
    home = Vector((XE - 0.6, E.lane["N"] + 2.0, deck + 1.0))
    loc = home + Vector((0, 0, -4.0 * (1 - u)))
    loc.z += 0.05 * math.sin(tau * 4.0)
    Pt.root.location = loc
    tgt = E.null_c + Vector((0, 0, 10.0))
    d = (tgt - loc)
    # his body turned 3/4 between Null and the camera (the camera is on -y): his screen reads
    yaw_null = math.atan2(-d.x, d.y) + math.pi
    Pt.root.rotation_euler = (math.radians(-4), 0, yaw_null + math.radians(40))
    if getattr(Pt, "beam", None) is not None:
        scanning = T["hang"] + 0.25 <= tau < T["steve_seen"] + 0.05
        Pt.beam.hide_render = True
        if scanning or (T["steve_seen"] <= t < T["steve_seen"] + 0.15):
            bpy.context.view_layer.update()
            a_ = centre(Pt.screen) if hasattr(Pt, "screen") else loc
            b_ = tgt + Vector((0.6 * math.sin(tau * 2.1), 0, 2.0 * math.sin(tau * 1.3)))
            seen = T["steve_seen"]
            if t >= seen:                                    # shoved aside: it swings off Null, up into the sky
                b_ = b_ + Vector((0, 18.0, 14.0)) * ss(seen, seen + 0.15, t)
            d_ = b_ - a_
            E.long_beam.hide_render = False
            E.long_beam.location = (a_ + b_) / 2
            E.long_beam.rotation_mode = "QUATERNION"
            E.long_beam.rotation_quaternion = d_.to_track_quat("Z", "Y")
            E.long_beam.scale = (0.035, 0.035, d_.length)
        if scanning:                                         # the beam aimed at Null (world direction -> local)
            bpy.context.view_layer.update()
            inv = Pt.root.matrix_world.to_3x3().inverted()
            dl = (inv @ d).normalized()
            par = Pt.beam.parent
            if par is not None and par is not Pt.root:
                dl = (par.matrix_world.to_3x3().inverted() @ d).normalized()
            Pt.beam.rotation_mode = "QUATERNION"
            Pt.beam.rotation_quaternion = dl.to_track_quat(E.beam_axis if hasattr(E, "beam_axis") else "-Y", "Z")
        seen = T["steve_seen"]
        if seen <= t < seen + 0.4:                           # shoved aside: it swings off Null and dies
            Pt.beam.hide_render = t > seen + 0.15
    E.patch_at = loc


def _p6_cam(E, t, tau, hs, hn, pa):
    import ep10_p6_fall as P6
    from ep10_p2_omg import handheld
    T, W = P6.T, P6.W
    XE, deck, Y0 = E.XE, E.deck, E.Y0
    land = W["land"]
    if tau < land + 0.6:                                     # the leap and the landing: level, from the side
        c = Vector((XE + 0.3, 0.5 * (E.lane["S"] + E.lane["N"]), deck + 0.6))
        loc = c + Vector((-0.8, -7.5, 0.7))
        jolt = math.exp(-((tau - land) / 0.06) ** 2) if tau > land - 0.1 else 0.0
        y1, p1, r1 = handheld(t, 0.3 + 1.2 * jolt)
        set_cam(E, loc, c, 22, 8.0, None, yaw=y1, pitch=p1)            # no roll: the horizon stays level
        return
    if t < T["patch_omg"] - 0.05:                            # Steve props himself up; the drop behind them
        u = ss(land, T["patch_omg"], tau)
        c = 0.5 * (hs + hn)
        loc = c + Vector((-4.6 + 0.4 * u, -2.6 + 0.2 * u, 1.7))
        set_cam(E, loc, c + Vector((0.2, 0, -0.45)), 24, 6.0, None, yaw=handheld(t, 0.25)[0])
        return
    if t < T["patch_omg"] + 1.3:                             # wide: Patch at their side, his beam across to Null
        u = ss(T["patch_omg"], T["patch_omg"] + 1.3, t)
        loc = Vector((XE - 9.0 + 0.6 * u, Y0 - 17.0 + 0.8 * u, deck + 3.0))
        look = Vector((XE - 10.5, Y0 + 1.5, deck + 1.2))
        set_cam(E, loc, look, 20, 16.0, None, yaw=handheld(t, 0.2)[0])
        return
    if t < T["patch_omg_end"] - 0.4:                         # Patch close, 3/4 to us: "Look!"
        u = ss(T["patch_omg"] + 1.3, T["patch_omg_end"], t)
        c = pa.lerp(0.5 * (hs + hn), 0.3)
        loc = pa + Vector((-1.4, -2.6 + 0.3 * u, 0.25))
        set_cam(E, loc, c + Vector((0, 0, -0.1)), 30, 4.0, (pa - loc).length, yaw=handheld(t, 0.22)[0])
        return
    # Steve on his elbow, the beam shoved aside; his brows harden; he looks across the void at Null: the smirk
    dl = T["steve_delete"]
    push = ss(dl + 0.6, dl + 1.6, t)
    loc = hs + Vector((-1.9 + 0.55 * push, -1.25 + 0.35 * push, 0.05))
    look = hs + Vector((-0.2 * (1 - push), 0, -0.08))
    sh = 0.2 + 1.2 * math.exp(-((t - (dl + 1.3)) / 0.2) ** 2)
    y1, p1, r1 = handheld(t, sh)
    set_cam(E, loc, look, lerp(32, 40, push), 2.4, None, yaw=y1, pitch=p1)


def finish_p6(E, path, mist):
    import ep10_p4_build as P4
    P4.finish(path, mist)


# ================================================================== the driver
class Driver:
    def __init__(self, tl, voice, tex, assets, res, samples):
        self.tl, self.voice, self.tex, self.assets, self.res, self.samples = tl, voice, tex, assets, res, samples
        self.parts = {p["id"]: p for p in tl["parts"]}
        for k in OFF:
            OFF[k] = self.parts[k]["offset"]
        self.cur, self.E, self.look = None, None, {}
        import tempfile
        import soundfile as sf
        self.vp = {}
        tmp = tempfile.mkdtemp()
        v, sr = (sf.read(voice) if voice and os.path.exists(voice) else (None, 48000))
        if v is not None and v.ndim > 1:
            v = v.mean(axis=1)
        for k, p in self.parts.items():
            if v is None:
                self.vp[k] = None
                continue
            a = int(round(p["offset"] * sr))
            b = a + int(round((p["length"] + 0.4) * sr))
            self.vp[k] = os.path.join(tmp, f"_voice_{k}.wav")
            sf.write(self.vp[k], v[a:b], sr)

    def ensure(self, k, out):
        if k == self.cur:
            return
        ptl = self.parts[k]["timeline"]
        if k == "p0":
            E = build_p0(self.tl, self.assets, self.res, self.samples)
        elif k == "p4":
            E = build_p4(ptl, self.assets, self.res, self.samples)
        elif k == "p5":
            E = build_p5(ptl, self.tex, self.assets, self.res, self.samples)
        else:
            E = build_p6(ptl, self.tex, self.assets, self.res, self.samples)
        E.mouth = getattr(E, "mouth", {}) or {}
        if self.vp.get(k) and ptl.get("lines"):
            from ep09_new import _lipsync
            E.mouth = _lipsync(ptl, self.vp[k])
        E.sc.render.resolution_percentage = 100
        mist_dir = os.path.join(out, "_mist")
        os.makedirs(mist_dir, exist_ok=True)
        of = E.sc.compositing_node_group.nodes[E.sc["mist_node"]]
        of.directory = mist_dir + os.sep
        of.file_name = "m"
        self.mist_dir = mist_dir
        bpy.app.handlers.frame_change_pre.clear()
        drv = self

        def handler(scene, depsgraph=None):
            drv.apply((scene.frame_current + scene.frame_subframe - 1) / FPS)
        bpy.app.handlers.frame_change_pre.append(handler)
        self.cur, self.E = k, E

    def apply(self, t):
        """Sets the scene for time t; returns the frame's look (sub-frames call it too: keep the frame's own)."""
        k = self.cur
        u = t - OFF[k]
        E = self.E
        if k == "p0":
            apply_p0(E, u)
            self.look = {}
        elif k == "p4":
            apply_p4(E, u)
            self.look = {}
        elif k == "p5":
            self.look = apply_p5(E, u) or {}
        else:
            self.look = apply_p6(E, u) or {}
        return self.look

    def finish(self, path, mist, look=None):
        k = self.cur
        if k == "p0":
            finish_p0(self.E, path, mist)
        elif k == "p4":
            finish_p4(self.E, path, mist)
        elif k == "p5":
            finish_p5(self.E, path, mist, look if look is not None else self.look)
        else:
            finish_p6(self.E, path, mist)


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
    out = os.path.abspath(a.out_dir)
    os.makedirs(out, exist_ok=True)
    n_frames = int(round((tl["length"] + 0.4) * FPS)) + 1
    if a.list:
        print(json.dumps({"frames": list(range(1, n_frames + 1)), "count": n_frames}))
        return
    D = Driver(tl, a.voice, a.tex_dir, a.assets, a.res, a.samples)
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
        D.ensure(part_of(t), out)
        sc = D.E.sc
        sc.frame_set(f)
        look = dict(D.apply(t))                              # the frame itself (not a sub-frame) sets the look
        sc.render.filepath = dst
        bpy.ops.render.render(write_still=True)
        cand = sorted((os.path.join(D.mist_dir, x) for x in os.listdir(D.mist_dir)), key=os.path.getmtime)
        D.finish(dst, cand[-1] if cand else "", look)
        for x in cand:
            os.remove(x)
        print("FRAME", f, part_of(t), flush=True)


if __name__ == "__main__":
    main()
