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


def look_fixes(E, island=True):
    """The creator's global notes (2026-12-18), applied to every part's scene:
    - Null's thin grey trail curves (behind his orbiting blocks) are not rendered; the blocks still orbit.
    - the Noob's yellow, blue and green are solid matte Roblox plastic (no pixel-skin patches, no shine).
    - island scenes: the void floor's far edge fades into the sky's horizon colour (a B-spline ramp), so no hard
      horizon line cuts across the sky."""
    for ob in bpy.data.objects:
        if "_trail_" in ob.name:
            ob.hide_render = True
    for m in list(bpy.data.materials):
        if not m.name.startswith(("noob_yellow", "noob_blue", "noob_green")):
            continue
        if not (m.node_tree and "Principled BSDF" in m.node_tree.nodes):
            continue
        b = m.node_tree.nodes["Principled BSDF"]
        for ln in list(b.inputs["Base Color"].links):
            m.node_tree.links.remove(ln)
        b.inputs["Roughness"].default_value = 0.6
        b.inputs["Specular IOR Level"].default_value = 0.25
        if "Coat Weight" in b.inputs:
            b.inputs["Coat Weight"].default_value = 0.0
    # the Noob's face plate reads an 8x8 pixel-skin image (noob.py): flat yellow (sRGB bytes, as noob.py writes it)
    img = bpy.data.images.get("noob_skin")
    if img is not None and not img.get("flat"):
        import noob as NB
        img.pixels = [*(v / 255 for v in NB.YELLOW), 1.0] * (img.size[0] * img.size[1])
        img.update()
        img["flat"] = 1
    # Steve's face under the violet twilight came out crimson (the creator: "harsh salmon-red"); lights barely
    # change it (his tan skin under pink-violet light): a hue shift toward tan and less saturation on his face
    # plate (the body texture also holds his shirt: left alone)
    for m in list(bpy.data.materials):
        if not (m.node_tree and m.get("skin_fixed") is None):
            continue
        face = m.name.startswith("steve_faceplate")
        nt = m.node_tree
        if face:                                             # the face: its base colour, toward tan
            b = nt.nodes.get("Principled BSDF")
            src = b.inputs["Base Color"].links[0].from_socket if b and b.inputs["Base Color"].links else None
            if src is None:
                continue
            hs_ = nt.nodes.new("ShaderNodeHueSaturation")
            hs_.inputs["Hue"].default_value, hs_.inputs["Saturation"].default_value = 0.52, 0.78
            hs_.inputs["Value"].default_value = 1.05
            nt.links.new(src, hs_.inputs["Color"])
            nt.links.new(hs_.outputs["Color"], b.inputs["Base Color"])
            m["skin_fixed"] = 1
            continue
    if island:
        vm = bpy.data.materials.get("void_floor")
        if vm:
            ramp = next(n_ for n_ in vm.node_tree.nodes if n_.type == "VALTORGB")
            cr = ramp.color_ramp
            cr.interpolation = "B_SPLINE"
            lin = lambda c: (*(((u / 255 + 0.055) / 1.055) ** 2.4 for u in c), 1)        # noqa: E731
            cr.elements[0].color = lin((236, 168, 222))          # far: the sky's own horizon pink
            e = cr.elements.new(0.35)
            e.color = lin((128, 60, 176))
            cr.elements[-1].color = lin((150, 60, 190))
            nt = vm.node_tree
            if not nt.nodes.get("fade_mix"):                 # and it fades out to nothing before its edge
                outn = next(n_ for n_ in nt.nodes if n_.type == "OUTPUT_MATERIAL")
                bs = nt.nodes["Principled BSDF"]
                gr = next(n_ for n_ in nt.nodes if n_.type == "TEX_GRADIENT")
                tr = nt.nodes.new("ShaderNodeBsdfTransparent")
                mx_ = nt.nodes.new("ShaderNodeMixShader")
                mx_.name = "fade_mix"
                sm = nt.nodes.new("ShaderNodeMapRange")
                sm.interpolation_type = "SMOOTHERSTEP"
                sm.inputs["From Min"].default_value, sm.inputs["From Max"].default_value = 0.0, 0.55
                nt.links.new(gr.outputs["Fac"], sm.inputs["Value"])
                nt.links.new(sm.outputs["Result"], mx_.inputs[0])
                nt.links.new(tr.outputs[0], mx_.inputs[1])
                nt.links.new(bs.outputs[0], mx_.inputs[2])
                nt.links.new(mx_.outputs[0], outn.inputs["Surface"])


def grade_finish(path, mist, haze, grade):
    """Haze and the grade; no vignette (the creator: no heavy black vignette anywhere in 2/5)."""
    from PIL import Image
    import grade as G
    import assemble
    im = Image.open(path).convert("RGB")
    if os.path.exists(mist):
        im = G.haze(im, mist, None, haze)
    assemble.W, assemble.H = im.size
    assemble.grade(im, grade, 0, 0, None)
    im.save(path)


ISLAND_HAZE = {"L": 260, "start": 30, "max": 0.35}
ISLAND_GRADE = {"saturation": 1.0, "glow": 0.5, "threshold": 0.74, "tint": [1.0, 0.98, 1.02]}


def face_light(E, k_pink=0.5):
    """Steve's face: no salmon-red wash. The camera key neutral and lower, Null's pink rim down."""
    E.key.data.color = (0.92, 0.95, 1.0)                  # cool, like the twilight sky
    E.key.data.energy = getattr(E, "key_e0", E.key.data.energy) * 0.6
    for o in getattr(E.X, "lights", []):
        if "pink" in o.name:
            o.data.energy *= k_pink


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


def void_dressing(E, sc, centre_, box, n=160, seed=5, mist=True):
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
    for k in range(9 if mist else 0):                     # (the mist cards read as flat pink circles up close)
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
    look_fixes(E, island=False)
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
        N.root.rotation_euler = (0, 0, 0)                    # (as in v1: the creator praised this shot as it was)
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
    grade_finish(path, mist, {"L": 140, "start": 14, "max": 0.45, "haze_storm": True},
                 {"saturation": 1.12, "glow": 0.7, "threshold": 0.68, "tint": [1.0, 0.9, 1.06]})


# ================================================================== P4: the Noob builds
def build_p4(tl, assets, res, samples):
    import ep10_p4_build as P4
    P4.align(tl)
    E = P4.build(tl, assets, res, samples)
    E.tool_head = None
    landscape(E.sc, res)
    noob_skin(E.N)
    look_fixes(E)
    E.key_e0 = E.key.data.energy
    gizmos_small(E.giz)
    _fill_lip(E)
    _move_pillar(E)
    I = E.I
    void_dressing(E, E.sc, Vector((0, -10, I.bridge_z - 30)), (-80, 80, -80, 60, -12, 6))
    _patch_debris(E, P4.PATCH_AT)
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


def _patch_debris(E, PA):
    """Sky debris drifting below and behind Patch (his close-up looks down past him: no empty sky)."""
    rng = random.Random(9)
    isl = Vector((0.0, -12.0, 10.0))
    fh = Vector(((isl - PA).x, (isl - PA).y, 0)).normalized()
    side = Vector((-fh.y, fh.x, 0))
    dm = bpy.data.materials.get("void_debris")
    E.patch_bits = []
    for k in range(55):
        d = rng.uniform(12.0, 60.0)
        c = PA - fh * d * rng.uniform(0.3, 1.0) + side * rng.uniform(-1.2, 1.2) * d + Vector((0, 0, -d * rng.uniform(0.3, 0.9)))
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"patch_debris_{k}"
        sz = rng.choice((0.25, 0.4, 0.5, 0.7, 1.0))
        ob.scale = (sz, sz, sz)
        ob.location = c
        ob.rotation_euler = (rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6))
        if dm:
            ob.data.materials.append(dm)
        E.void_bits.append((ob, Vector(c), Vector(ob.rotation_euler), rng.uniform(0.1, 0.4), rng.uniform(0, 6)))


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
    # 4B: the published "moment" held the BTools straight up: its glass cube sat on his head like a hat (the
    # creator read it as Patch). The tool stays forward (P4's run aim) through 4B.
    b_saved = T["b"]
    if T["b"] <= t < T["b2"]:
        T["b"] = 1e9
    try:
        P4.apply(E, t)
    finally:
        T["b"] = b_saved
    if t < T["c"]:                                           # the tool's beams cut across his chest and face: off
        P4._beams(E, [])                                     # in the close running shots (the gizmos stay)
    # the parts he drags come from beside the tool, off his face (screen-left of him from the camera's side)
    if E.tool_head is not None:
        nb, nd, _ = P4.noob_at(E, t)
        side = Vector((-nd.y, nd.x, 0)).normalized()
        E.tool_head = E.tool_head - side * 1.2 + Vector((0, 0, 0.5))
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
    elif t < T["c"]:                                         # 4B2: higher and to the right: his run reads through
        f_ = (look - loc).normalized()                       # the arch, not behind its pillar
        right = f_.cross(Vector((0, 0, 1))).normalized()
        loc = loc + Vector((0, 0, 1.4))
        look = look + Vector((0, 0, -0.5))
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
    E.sc.view_settings.exposure = getattr(E, "expo0", None) if hasattr(E, "expo0") else E.sc.view_settings.exposure
    if not hasattr(E, "expo0"):
        E.expo0 = E.sc.view_settings.exposure
    E.sc.view_settings.exposure = E.expo0 - (0.75 if t >= T["e"] else 0.0)   # E: not a bright flash between shots
    E.I.void.hide_render = t >= T["e"]                       # E: no void floor (no edge behind Patch), no mist cards
    for ob, _, _ in getattr(E, "void_cards", []):
        ob.hide_render = t >= T["e"]
    if t < T["e"]:
        pass
    else:                                                    # E: Patch close, 3/4 from above: the islands below him
        PA = P4.PATCH_AT + Vector((0, 0, 0.1 * math.sin(t * 3)))
        isl = Vector((0.0, -12.0, 10.0))
        down = (isl - PA).normalized()
        fh = Vector((down.x, down.y, 0)).normalized()
        side = Vector((-fh.y, fh.x, 0))
        u = ss(T["e"], T["e"] + 1.0, t)
        loc = PA + fh * lerp(1.45, 1.25, u) + side * 0.6 + Vector((0, 0, 0.95))
        look = PA + Vector((0, 0, -0.25))
        lens, fstop, focus = 26.0, 2.8, (PA - loc).length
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
    grade_finish(path, mist, ISLAND_HAZE, ISLAND_GRADE)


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
    look_fixes(E)
    E.key_e0 = E.key.data.energy
    _fill_lip(E)
    I = E.I
    void_dressing(E, E.sc, Vector((0, -10, I.bridge_z - 30)), (-80, 80, -80, 60, -12, 6), mist=False)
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
    face_light(E)
    bpy.context.view_layer.update()
    if k_fl is not None:
        u = (t - fl[k_fl]) / FLASH
        look["memory"] = 1.0
        look["flash_k"] = k_fl
        look["flash_u"] = u
        _flash(E, k_fl, u)
        return look
    if t >= wince0:                                          # Steve: the memories slam in; he clutches his head;
        u = ss(wince0, wince0 + 0.25, t)                     # "412 times.": his hands slide down, his head stays
        lib = json.load(open(os.path.join(HERE, "poses_lib.json")))       # bowed, one slow bow on through "I built
        sp = flat(lib["idle (Benly 2.2)"])                   # a trap." (no reset to a neutral stare at the snap)
        b = 0.6 * math.sin(t * 7.0) * (1 - ss(T["snap"] - 0.6, T["snap"], t))
        late = ss(T["steve_412"] + 3.5, T["snap"], t)
        bow = ss(T["snap"] - 0.3, T["end"] + 0.6, t)          # the slow bow after "412 times."
        pz = {"chest_lean": lerp(4, 16, u) - 6 * late + 3 * bow, "head_nod": lerp(-4, 14, u) + b - 8 * late + 14 * bow,
              "head_tilt": 6 * u - 2 * bow, "hips_drop": 0.1 * u,
              "arm_sl": {"fwd": lerp(10, 150, u), "out": lerp(12, 38, u), "elbow": lerp(18, 125, u)},
              "arm_sr": {"fwd": lerp(10, 150, u), "out": lerp(12, 38, u), "elbow": lerp(18, 125, u)}}
        hands_down = ss(T["steve_412"] + 3.2, T["steve_412"] + 3.9, t)   # "412 times.": the hands slide down
        if hands_down > 0:
            for a in ("arm_sl", "arm_sr"):
                pz[a] = {"fwd": lerp(150, 10, hands_down), "out": lerp(38, 12, hands_down), "elbow": lerp(125, 18, hands_down)}
        for k, v in flat(pz).items():
            sp[k] = v
        pose(S.arm, unflat(sp))
        S.holder.location = Sp
        S.holder.rotation_euler = (0, 0, math.radians(-90))
        sq = u * (1 - hands_down)
        guilt = hands_down                                    # eyes open again, down; brows up in the middle
        face = {"both_open": lerp(1.0, 0.18, sq), "both_to": lerp(0.1, -0.22, guilt), "both_tm": -0.15 * guilt,
                "both_py": -0.5 * guilt, "both_ps": lerp(1.0, 0.85, guilt),
                "bb_squeeze": 1.3 * sq * (1 - guilt), "bb_tilt": lerp(-0.5, 0.4, sq) * (1 - guilt) - 0.75 * guilt,
                "bb_raise": -0.3 * sq + 0.35 * guilt, "m_o": 0.12 * sq, "m_w": 2.1, "m_arch": 0.18 + 0.06 * guilt}
        steve_face(E, face, E.mouth.get("steve", {}).get(int(round(t * FPS))) if t >= T["steve_412"] else None)
        look["wince"] = 1.0
        hs = centre(S.face, S.holder.matrix_world)
        # close on him from the front-left, creeping in; after "412 times." the camera drifts round to his side and
        # down with the bow (one continuous shot to the cut)
        cr = ss(wince0, T["snap"], t)
        base = Vector((-1.75 + 0.45 * cr, -1.0 + 0.25 * cr, -0.12))
        a2 = math.radians(28) * bow
        rot = Vector((base.x * math.cos(a2) - base.y * math.sin(a2), base.x * math.sin(a2) + base.y * math.cos(a2),
                      base.z - 0.25 * bow))
        set_cam(E, hs + rot, hs + Vector((0, 0, -0.08 - 0.06 * bow)), 32 + 6 * cr + 4 * bow, 2.2, None,
                roll=0.4 * math.exp(-((t - wince0) / 0.12) ** 2) * math.sin(t * 70))
        E.key.location = hs + rot + Vector((0.6, 0.4, 1.2))
        E.key.rotation_euler = (hs - E.key.location).to_track_quat("-Z", "Y").to_euler()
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
        fl_ = 2 * math.pi * 2.4 * u * FLASH                   # flailing: arms windmilling, legs kicking
        pose_noob(N, {"root_yaw": 0, "chest_lean": -25 + 10 * math.sin(fl_ * 0.7), "head_nod": 15 + 10 * math.sin(fl_ + 1),
                      "arm_sl": {"fwd": 150 + 40 * math.sin(fl_), "out": 30 + 20 * math.sin(fl_ * 1.3)},
                      "arm_sr": {"fwd": 120 + 45 * math.sin(fl_ + 2.2), "out": 35 + 15 * math.sin(fl_ * 1.1 + 1)},
                      "leg_sl": {"fwd": 25 + 35 * math.sin(fl_ * 1.4)}, "leg_sr": {"fwd": -10 + 35 * math.sin(fl_ * 1.4 + 2.5)}})
        N.root.location = (x - 0.4, ey - 1.5, z)
        N.root.rotation_euler = (math.radians(-35 * u), math.radians(10 + 25 * u), math.radians(15 * u))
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
        pose_noob(N, {"root_yaw": 0, "chest_lean": -10, "head_nod": 25, "arm_sl": {"fwd": 170, "out": 6},
                      "arm_sr": {"fwd": 150, "out": 25}, "leg_sl": {"fwd": 20}, "leg_sr": {"fwd": -10}})
        N.root.location = (x - 0.2, ey - 1.3, z)
        noob_face(E, NF["scared"])
        c = Vector((x - 0.1, ey - 0.8, deck - 0.9))
        loc = Vector((x + 1.4, ey - 7.2, deck + 0.3))
        set_cam(E, loc, c, 28, 5.0, None)
        E.key.location = loc + Vector((0.5, 0.5, 1.5))
        E.key.rotation_euler = (c - E.key.location).to_track_quat("-Z", "Y").to_euler()
    elif k == 2:                                            # another loop: a plastic Noob running at us, terrified
        from ep10_p5_dejavu import run_pose
        from faceplate import set_face, NOOB_EYES, NOOB_EYE_DEFAULTS, MOUTH_DEFAULTS, NOOB_MOUTH
        x = -5.5 + 3.2 * u
        c = E.clones[0]                                      # the plastic make of him (not Ep0's printed :) face)
        for o in [c.root] + list(c.root.children_recursive):
            o.hide_render = False
        ph = 2 * math.pi * 2.6 * u * FLASH
        pz = run_pose(ph)
        pz.update({"root_yaw": 90, "chest_lean": 18, "head_nod": -6})
        pose_noob(c, pz)
        c.root.location = (x, plan.lip.y, deck + 0.07 * abs(math.sin(ph)))
        if getattr(c, "face", None) is not None:
            set_face(c.face, face_dict(NOOB_EYE_DEFAULTS, NOOB_EYES, NF["scared"], (MOUTH_DEFAULTS, NOOB_MOUTH)))
        N.root.location = (0, 0, -300)
        S.holder.hide_render = True
        cc = Vector((x, plan.lip.y, deck + 1.2))
        set_cam(E, cc + Vector((4.2, 0.6, 0.1)), cc + Vector((0, 0, 0.1)), 30, 3.0, None)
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
            E.sun.data.energy = E.sun_e * 0.75
            E.sun.data.color = (0.62, 0.72, 1.0)
        if E.world_bg:
            for s in E.world_bg:
                s.default_value *= 0.95
        c = E.trap_at + Vector((3.2, 0.5, 2.2))
        c = E.trap_at + Vector((2.6, -0.3, 1.6))
        loc = E.trap_at + Vector((6.8, -5.4, 1.5))           # beside him: Steve in front, the frame behind him
        hg = E.I.H.get((int(math.floor(loc.x)), int(math.floor(loc.y))))
        if hg is not None:
            loc.z = max(loc.z, hg + 0.8)                     # never under the ground
        set_cam(E, loc, c, 26, 5.0, None)
        E.key.data.energy = 900.0
        E.key.location = c + Vector((-0.5, -2.2, 1.4))
        E.key.rotation_euler = (c - E.key.location).to_track_quat("-Z", "Y").to_euler()
    E.sc.render.motion_blur_shutter = 0.15


def finish_p5(E, path, mist, look):
    import numpy as np
    from PIL import Image
    grade_finish(path, mist, ISLAND_HAZE, ISLAND_GRADE)
    if not look.get("memory"):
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
        a = np.clip(a * 1.22 + 0.03, 0, 1)
        a *= (1 - 0.18 * np.clip((r - 0.55) / 0.8, 0, 1) ** 1.4)[..., None]     # a light edge only
        a += rnd.normal(0, 0.035, (h, w, 1)).astype(np.float32)          # light grain
        a *= (1 - 0.06 * (np.arange(h) % 3 == 0))[:, None, None]         # faint scanlines
        u = look.get("flash_u", 0.5)
        a = a + (1 - a) * 0.35 * max(0.0, 1 - u / 0.06)                 # the cut in: a quick bloom (one frame)
        a *= 1 - 0.06 * math.sin(int(os.path.basename(path)[:-4]) * 2.3) ** 2   # a projector's flicker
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
    look_fixes(E)
    E.key_e0 = E.key.data.energy
    # P6's block() bakes each block's location into its mesh (this Blender's transform_apply applies the location
    # too) and then places the object there again: every plank, post, rail and splinter sat at twice its place (the
    # planks were off over the void: they stood on nothing). Re-centre those meshes on their objects.
    n_fix = 0
    moved = [pc.ob for pc in E.pieces] + [o for pc in E.pieces for o, _ in pc.extra] + list(E.bits) + list(E.px)
    for ob in moved:
        if ob.type != "MESH" or not len(ob.data.vertices):
            continue
        c = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        if c.length > 0.05:
            ob.data.transform(Matrix.Translation(-c))
            n_fix += 1
    print("P6 blocks re-centred:", n_fix)
    rng_ = random.Random(17)
    xs_ = sorted({pc.x for pc in E.pieces if pc.kind == "plank"})
    for pc in E.pieces:
        if pc.kind == "plank" and pc.x <= xs_[1]:            # the two far columns, behind the Noob
            t_r = P6.T["noob_wake"] + 1.3 + 0.35 * (pc.x - xs_[0]) + rng_.uniform(0, 0.12)
            pc.release(t_r, Vector((pc.x + 1.0, pc.c0.y, E.deck)), (0, -1, 0), math.radians(rng_.uniform(20, 45)),
                       spin=(rng_.uniform(-1.5, 1.5), rng_.uniform(-0.8, 0.8), rng_.uniform(-1.2, 1.2)), shudder=0.35)
    I = E.I
    void_dressing(E, E.sc, Vector((0, -10, I.bridge_z - 30)), (-80, 80, -80, 60, -12, 6), mist=False)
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
    # Patch's scan beam (the creator: not a solid white stick): a thin translucent cyan beam, brighter at its
    # edges (a Fresnel/facing mix), with pulses travelling along it into Null, and a cyan glow where it hits his core
    bmat = bpy.data.materials.new("scan_beam")
    bmat.use_nodes = True
    nt = bmat.node_tree
    out = next(n_ for n_ in nt.nodes if n_.type == "OUTPUT_MATERIAL")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.18, 0.85, 1.0, 1)
    em.inputs["Strength"].default_value = 3.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.4
    fac = nt.nodes.new("ShaderNodeMath")
    fac.operation = "MULTIPLY_ADD"
    fac.inputs[1].default_value = 0.45
    fac.inputs[2].default_value = 0.05
    nt.links.new(lw.outputs["Facing"], fac.inputs[0])
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fac.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=1.0, vertices=16, end_fill_type="NOTHING")
    bm_ = bpy.context.active_object
    bm_.name = "scan_beam_long"
    bm_.data.materials.append(bmat)
    for a_ in ("visible_shadow", "visible_diffuse", "visible_glossy"):
        setattr(bm_, a_, False)
    bm_.hide_render = True
    E.long_beam = bm_
    E.pulses = []
    for k in range(4):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.12, major_segments=32, minor_segments=6)
        ob = bpy.context.active_object
        ob.name = f"scan_pulse_{k}"
        ob.data.materials.append(bmat)
        ob.visible_shadow = False
        ob.hide_render = True
        E.pulses.append(ob)
    L_ = bpy.data.lights.new("scan_core", "POINT")
    L_.color, L_.energy, L_.shadow_soft_size = (0.25, 0.85, 1.0), 0.0, 1.5
    E.core = bpy.data.objects.new("scan_core", L_)
    E.sc.collection.objects.link(E.core)
    # where they come down: past the stub's fences, on the grass (the creator: no landing through the posts)
    from island import BRIDGE_Y
    l0, r0 = I.chasm(BRIDGE_Y)
    E.land_x = {"S": int(math.ceil(r0)) + 3.6, "N": int(math.ceil(r0)) + 4.6}
    E.land_y = {"S": E.Y0 + 0.05, "N": E.Y0 + 2.5}
    E.land_z = {k: float(I.H.get((int(math.floor(E.land_x[k])), int(math.floor(E.land_y[k]))), E.deck)) for k in "SN"}
    print("P6 landing:", E.land_x, E.land_y, E.land_z)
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
    for ob in E.scan_lines + E.pulses:
        ob.hide_render = True
    E.long_beam.hide_render = True
    E.core.data.energy = 0.0
    face_light(E)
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
    # ---- Steve spins round to run through the cameras' side (+y), not away from them (the back of his head)
    t_turn = T["run"]
    if t_turn <= tau < P6.W.get("leap_S", 1e9):
        tu = ss(t_turn, t_turn + 0.26, tau)
        S.holder.rotation_mode = "XYZ"
        S.holder.rotation_euler = (0, 0, math.radians(-90 - 180 * tu))
    # ---- the Noob's run and dive: leaning into it, arms pumping, then reaching ahead, knees bent (no statue)
    if T["run"] + 0.04 <= tau < P6.W.get("leap_N", 1e9):
        from noob import pose_noob
        ph = 2 * math.pi * 2.9 * max(0.0, tau - T["run"] - 0.1)
        sw = math.sin(ph)
        runw = ss(T["run"] + 0.04, T["run"] + 0.3, tau)
        dive = ss(P6.W["leap_N"] - 0.3, P6.W["leap_N"], tau)
        pose_noob(N, {"root_yaw": 90, "chest_lean": lerp(22 * runw, 30, dive), "head_nod": lerp(-8, -16, dive),
                      "arm_sl": {"fwd": lerp(40 - 55 * sw * runw, 100, dive), "out": lerp(4, 10, dive)},
                      "arm_sr": {"fwd": lerp(40 + 55 * sw * runw, 92, dive), "out": lerp(4, 12, dive)},
                      "leg_sl": {"fwd": lerp(50 * sw * runw, 65, dive)}, "leg_sr": {"fwd": lerp(-50 * sw * runw, -35, dive)}})
        N.root.rotation_euler = (math.radians(-(14 * runw + 16 * dive)), 0, math.radians(90))
    # ---- the landing: past the stub's fences, on the grass; Steve gets up and stands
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
    if T["patch_omg_end"] - 0.4 <= t < T["steve_seen"] - 0.4:           # the cutaway: what Patch scanned (held
        u = ss(T["patch_omg_end"] - 0.4, T["steve_seen"], t)                 # longer: the core reads)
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
        elif name == "S4":                                   # 3/4 from the side, ahead of them: the lean reads
            mid = 0.5 * (hs + hn)
            loc = Vector((XE + 2.2, yc + 4.4, deck + 2.1))      # the Noob's side, a little high: both read
            lk = Vector((XE - 1.2, yc, deck + 0.7))            # a fixed aim (tracking them smeared the frame)
            lens, focus = 24, (mid - loc).length
        else:
            lens *= lens_k
        y1, p1, r1 = handheld(t, sh)
        set_cam(E, loc, lk, lens, fstop, focus, roll=r1, yaw=y1, pitch=p1)
    else:
        _p6_cam(E, t, tau, hs, hn, pa)
    E.sc.render.motion_blur_shutter = 0.3
    return look


def _scan(E, u):
    """Patch's scan over Null: rings of cyan light sliding down his body, a cyan glow at his core where it hits."""
    c = E.null_c + Vector((0, 0, 8.0))
    for k, ob in enumerate(E.scan_lines):
        z = 8.0 - 16.0 * ((u * 1.4 + k / len(E.scan_lines)) % 1.0)
        r = 5.0 * math.sqrt(max(0.05, 1 - (z / 9.0) ** 2))
        ob.hide_render = False
        ob.location = c + Vector((0, 0, z))
        ob.scale = (r, r, 1)
        ob.rotation_euler = (math.radians(8), 0, 0)
    E.core.location = c + Vector((1.5, -1.5, 0.5))
    E.core.data.energy = 9000.0 * (0.75 + 0.25 * math.sin(u * 20.0))


def _get_up(r):
    """Steve getting up off his back (r 0..1): a sit-up into a crouch, then up (no board-like pivot).
    -> (lean back from upright, deg; pose overrides)"""
    back = 52.0 * (1 - ss(0.0, 0.45, r))
    crouch = math.sin(math.pi * min(1.0, r * 1.1)) * (1 - ss(0.75, 1.0, r))
    return back, {"chest_lean": 26 * crouch, "head_nod": -6 * crouch, "hips_drop": 0.42 * crouch,
                  "arm_sr": {"fwd": lerp(-55, 20, ss(0.0, 0.5, r)), "out": lerp(32, 14, r), "elbow": lerp(95, 20, r)},
                  "arm_sl": {"fwd": 35 * crouch + 8, "out": 18, "elbow": 30},
                  "foot_sl": {"y": -0.15 * crouch, "z": 0.0}, "foot_sr": {"y": 0.2 * crouch, "z": 0.0}}


def _p6_land(E, t, tau):
    """After the leap: a tucked jump over the stub's fences, they come down on the grass beyond them. Steve lands on
    his back (feet toward the void), props himself on his elbow, then gets up and stands tall facing the void and Null
    for "I've seen enough. He's literally coming to delete us." and the smirk (held, breathing). The Noob lands on
    his front, gets to his knees, then up on his feet as Steve stands, looking from Steve to Null."""
    import ep10_p6_fall as P6
    from pose import pose
    from noob import pose_noob
    from ep09_new import flat, unflat, SF, NF
    T, W = P6.T, P6.W
    S, N = E.S, E.N
    lib = json.load(open(os.path.join(HERE, "poses_lib.json")))
    seen, dl = T["steve_seen"], T["steve_delete"]
    out = {}
    for k in ("S", "N"):
        leap = W["leap_" + k]
        land = W["land"] + (0.0 if k == "S" else 0.06)
        x0, v = P6.run_x(E, k, leap)
        y0 = E.lane[k]
        pl = Vector((E.land_x[k], E.land_y[k], E.land_z[k]))
        if tau < land:
            s_ = (tau - leap) / max(0.05, land - leap)
            x = lerp(x0, pl.x, s_)
            z = lerp(E.deck, pl.z, s_) + 1.5 * math.sin(math.pi * s_)
            out[k] = ("air", Vector((x, lerp(y0, pl.y, s_), z)), s_)
        else:
            out[k] = ("down", pl, tau - land)
    # ---------------- Steve
    st, p, s_ = out["S"]
    sp = flat(lib["idle (Benly 2.2)"])
    S.holder.rotation_mode = "QUATERNION"
    if st == "air":                                           # tucked: knees up, arms forward, twisting round
        pz = {"chest_lean": 22, "head_nod": -10, "hips_drop": 0.35,
              "arm_sl": {"fwd": 95, "out": 12, "elbow": 30}, "arm_sr": {"fwd": 95, "out": 12, "elbow": 30},
              "foot_sl": {"y": -0.35, "z": 0.65}, "foot_sr": {"y": -0.25, "z": 0.55}}
        for kk, v in flat(pz).items():
            sp[kk] = v
        pose(S.arm, unflat(sp))
        turn = ss(0.5, 1.0, s_)                               # he faces where he flies, turning toward the cameras' side
        S.holder.location = p
        S.holder.rotation_quaternion = Quaternion((0, 0, 1), math.radians(lerp(90, 0, turn)))
        steve_face(E, SF["scared"])
    else:
        roll = ss(0.22, 0.58, s_)                              # he turns first (upright), then goes down on his back
        prop = ss(T["hang"] + 0.3, T["hang"] + 0.9, tau)
        r = ss(seen - 0.8, seen + 0.2, t)                      # getting up (during the end of the cutaway)
        if r <= 0:
            back = lerp(0.0, lerp(78, 52, prop), roll)
            pz = {"chest_lean": lerp(0, -10, prop), "head_nod": lerp(-10, 22, prop), "hips_drop": 0.0,
                  "arm_sr": {"fwd": lerp(20, -55, prop), "out": lerp(15, 32, prop), "elbow": lerp(20, 95, prop)},
                  "arm_sl": {"fwd": lerp(20, 25, prop), "out": 22, "elbow": 40},
                  "foot_sl": {"y": -0.55 * roll, "z": 0.25 * roll}, "foot_sr": {"y": -0.3 * roll, "z": 0.15 * roll}}
        else:
            back, pz = _get_up(r)
        if r >= 1.0:                                          # standing tall, facing the void and Null
            br = math.sin(2 * math.pi * 0.42 * t)              # breathing (and more on the held smirk)
            hold = ss(dl + 2.4, dl + 2.8, t)
            build = ss(dl - 0.1, dl + 1.4, t)
            pz = {"chest_lean": -3 + 4 * build - 3 * hold + (0.8 + 0.6 * hold) * br, "head_nod": 4 * build - 3 * hold + 0.5 * br,
                  "head_turn": 0.0, "hips_drop": 0.02,
                  "arm_sr": {"fwd": 8, "out": 14, "elbow": 22 + 8 * build},
                  "arm_sl": {"fwd": 8, "out": 14, "elbow": 22 + 8 * build},
                  "foot_sl": {"y": 0.18, "z": 0.0}, "foot_sr": {"y": -0.12, "z": 0.0}}
            # "I've seen enough.": the right arm shoves Patch's beam aside (out to his right, away from the Noob)
            shv = ss(seen + 0.05, seen + 0.3, t) * (1 - ss(seen + 0.7, seen + 1.1, t))
            if shv > 0:
                pz["arm_sr"] = {"fwd": lerp(8, 55, shv), "out": lerp(14, 65, shv), "elbow": lerp(22, 8, shv)}
            # "...DELETE US.": the left arm flings out at Null, across the void (forward, clear of the Noob)
            fl_ = ss(dl + 0.9, dl + 1.2, t) * (1 - ss(dl + 2.0, dl + 2.5, t))
            if fl_ > 0:
                pz["arm_sl"] = {"fwd": lerp(8, 68, fl_), "out": lerp(14, 38, fl_), "elbow": lerp(30, 6, fl_)}
        for kk, v in flat(pz).items():
            sp[kk] = v
        pose(S.arm, unflat(sp))
        yaw = Quaternion((0, 0, 1), math.radians(lerp(0, -90, ss(0.0, 0.24, s_))))  # on to facing the void, Null
        S.holder.rotation_quaternion = yaw @ Quaternion((1, 0, 0), math.radians(-back))
        S.holder.location = p + Vector((0, 0, 0.24 * math.sin(math.radians(back))))
        hard = ss(seen - 0.3, seen + 0.4, t)
        smirk = ss(dl + 1.5, dl + 2.1, t)
        face = {"both_to": lerp(0.3, -0.15, hard), "both_tm": lerp(0.35, -0.1, hard), "both_ti": 0.0,
                "both_ps": lerp(0.7, 0.85, hard), "bb_tilt": lerp(-0.6, 0.9, hard), "bb_squeeze": 1.3 * hard,
                "bb_raise": lerp(0.3, -0.3, hard)}
        if t < seen - 0.9:
            face = dict(SF["scared"])
        if smirk > 0:
            face.update({"m_arch": -0.12 * smirk, "m_tilt": 0.14 * smirk, "both_bm": 0.2 * smirk,
                         "both_to": -0.2 * smirk + face["both_to"] * (1 - smirk)})
        steve_face(E, face, E.mouth.get("steve", {}).get(int(round(t * FPS))))
    # ---------------- the Noob
    st, p, s_ = out["N"]
    if st == "air":                                           # a panicked dive: leaning in, arms reaching, knees bent
        pose_noob(N, {"root_yaw": lerp(90, 0, ss(0.5, 1.0, s_)), "chest_lean": 30, "head_nod": -16, "arm_sl": {"fwd": 100, "out": 10},
                      "arm_sr": {"fwd": 92, "out": 12}, "leg_sl": {"fwd": 65}, "leg_sr": {"fwd": -30}})
        ny = lerp(90, 0, ss(0.5, 1.0, s_))
        N.root.location = p
        N.root.rotation_euler = (math.radians(-(30 + 15 * s_)), 0, math.radians(ny))   # diving: tipped forward
        noob_face(E, NF["scared"])
    else:
        up = ss(0.3, 0.9, s_)                                 # the crouch held, then on his knees
        stand = ss(seen - 0.3, seen + 0.6, t)                 # up on his feet as Steve stands
        look_s = ss(seen - 0.2, seen + 0.3, t) * (1 - ss(dl + 0.8, dl + 1.2, t))   # to Steve, then back at Null
        bob = 0.5 * math.sin(2 * math.pi * 0.5 * t + 1.0)
        nyaw = lerp(lerp(0, -90, up), -90, stand)             # from the cameras' side round to the void and us
        pose_noob(N, {"root_yaw": nyaw,
                      "chest_lean": lerp(lerp(45, 8, up), 4, stand) + bob, "head_nod": lerp(lerp(-15, 4, up), -2, stand),
                      "head_turn": 35 * look_s,
                      "arm_sl": {"fwd": lerp(lerp(45, 30, up), 18, stand), "out": 10},
                      "arm_sr": {"fwd": lerp(lerp(40, 25, up), 12, stand), "out": 12},
                      "leg_sl": {"fwd": lerp(lerp(70, 90, up), 4, stand)}, "leg_sr": {"fwd": lerp(lerp(60, 90, up), -4, stand)}})
        N.root.location = p + Vector((0, 0, lerp(lerp(-0.45, -0.75, up), 0.0, stand)))
        N.root.rotation_euler = (math.radians(lerp(-20, 0, up)), 0, math.radians(nyaw))
        blink = math.exp(-((t - (seen + 1.4)) / 0.05) ** 2) + math.exp(-((t - (dl + 2.3)) / 0.05) ** 2)
        nf = dict(NF["worried"]) if t >= seen - 0.3 else dict(NF["scared"])
        if blink > 0.3:
            nf["both_open"] = 0.1
        noob_face(E, nf)


def _p6_patch(E, t, tau):
    """Patch rises at their side, out over the grass by them, turned 3/4 toward the camera, his beam across the void
    on Null (translucent, pulses running along it)."""
    import ep10_p6_fall as P6
    T = P6.T
    Pt = E.Pt
    u = ss(T["hang"] - 0.15, T["hang"] + 0.7, tau)
    home = Vector((E.land_x["S"] - 2.3, E.land_y["S"] - 1.8, E.land_z["S"] + 1.9))    # on Steve's right
    loc = home + Vector((0, 0, -4.0 * (1 - u)))
    loc.z += 0.05 * math.sin(tau * 4.0)
    Pt.root.location = loc
    tgt = E.null_c + Vector((0, 0, 8.0))
    d = (tgt - loc)
    yaw_null = math.atan2(-d.x, d.y) + math.pi
    Pt.root.rotation_euler = (math.radians(-4), 0, yaw_null + math.radians(40))
    if getattr(Pt, "beam", None) is not None:
        Pt.beam.hide_render = True
    seen = T["steve_seen"]
    scanning = T["hang"] + 0.25 <= tau and t < seen + 0.2
    if scanning:
        bpy.context.view_layer.update()
        a_ = centre(Pt.screen) if hasattr(Pt, "screen") else loc
        b_ = tgt + Vector((0.6 * math.sin(tau * 2.1), 0, 1.2 * math.sin(tau * 1.3)))
        if t >= seen:                                        # shoved aside: it swings off Null, up into the sky, gone
            b_ = b_ + Vector((0, 22.0, 18.0)) * ss(seen, seen + 0.2, t)
        d_ = b_ - a_
        E.long_beam.hide_render = False
        E.long_beam.location = (a_ + b_) / 2
        E.long_beam.rotation_mode = "QUATERNION"
        q = d_.to_track_quat("Z", "Y")
        E.long_beam.rotation_quaternion = q
        w_ = 0.028 * (1 - ss(seen + 0.1, seen + 0.2, t))
        E.long_beam.scale = (w_, w_, d_.length)
        for k, ob in enumerate(E.pulses):                    # pulses running from Patch into Null
            f_ = ((t * 0.9) + k / len(E.pulses)) % 1.0
            ob.hide_render = w_ < 0.01
            ob.location = a_ + d_ * f_
            ob.rotation_mode = "QUATERNION"
            ob.rotation_quaternion = q
            r_ = 0.12 + 0.25 * f_
            ob.scale = (r_, r_, r_)
    E.patch_at = loc


def _p6_cam(E, t, tau, hs, hn, pa):
    import ep10_p6_fall as P6
    from ep10_p2_omg import handheld
    T, W = P6.T, P6.W
    XE, deck, Y0 = E.XE, E.deck, E.Y0
    land = W["land"]
    seen, dl = T["steve_seen"], T["steve_delete"]
    if tau < land - 0.02:                                    # the leap, level, from ahead (cut on the touchdown)
        mx = lerp(XE + 0.5, E.land_x["S"] - 0.5, ss(W["leap"] - 0.1, land + 0.2, tau))
        c = Vector((mx, 0.5 * (E.lane["S"] + E.lane["N"]), deck + 0.7))
        loc = Vector((E.land_x["S"] + 7.0, c.y - 2.2, deck + 2.9))   # ahead of them: they fly at us, side by side
        c = c + Vector((0, 0, -0.3))
        jolt = math.exp(-((tau - land) / 0.06) ** 2) if tau > land - 0.1 else 0.0
        y1, p1, r1 = handheld(t, 0.3 + 1.4 * jolt)
        set_cam(E, loc, c, 30, 8.0, None, yaw=y1, pitch=p1)            # no roll: the horizon stays level
        return
    if t < T["patch_omg"] - 0.05:                            # Steve on his back, props himself up; the void beyond
        u = ss(land, T["patch_omg"], tau)
        c = 0.5 * (hs + hn)
        loc = c + Vector((-4.2 + 0.4 * u, -2.6 + 0.2 * u, 1.6))
        set_cam(E, loc, c + Vector((0.2, 0, -0.35)), 24, 6.0, None, yaw=handheld(t, 0.25)[0])
        return
    if t < T["patch_omg"] + 1.3:                             # wide: Patch at their side, his beam across to Null
        u = ss(T["patch_omg"], T["patch_omg"] + 1.3, t)
        loc = Vector((E.land_x["S"] - 13.0 + 0.6 * u, Y0 - 19.0 + 0.8 * u, deck + 3.5))
        look = Vector((E.land_x["S"] - 13.0, Y0 + 1.5, deck + 1.5))
        set_cam(E, loc, look, 18, 16.0, None, yaw=handheld(t, 0.2)[0])
        return
    if t < T["patch_omg_end"] - 0.4:                         # Patch close, 3/4 to us: "Look!"
        u = ss(T["patch_omg"] + 1.3, T["patch_omg_end"], t)
        c = pa.lerp(0.5 * (hs + hn), 0.15)
        loc = pa + Vector((-1.2, -2.4 + 0.3 * u, 0.15))
        set_cam(E, loc, c + Vector((0, 0, -0.1)), 30, 4.0, (pa - loc).length, yaw=handheld(t, 0.22)[0])
        return
    # Steve rising into the hero: one continuous shot, low from the void side looking up (sky behind him), dollying
    # in as he stands, through "I've seen enough" and "DELETE US" to a close hold on the smirk
    stand_h = Vector((E.land_x["S"], E.land_y["S"], E.land_z["S"] + 1.62))       # his head, standing
    u = ss(seen - 0.4, T["end"] + 0.8, t)
    d = lerp(4.6, 1.7, u ** 0.8)
    loc = stand_h + Vector((-d * 0.99, d * 0.04, lerp(-1.1, -0.15, u)))   # between the stub fences: no rail
    two = 1 - ss(dl - 0.2, dl + 0.9, t)                      # a two-shot (the Noob's reaction) until "DELETE US"
    look = hs.lerp(stand_h, 0.3).lerp(0.5 * (hs + hn), 0.45 * two) + Vector((0, 0, -0.1))
    sh = 0.18 + 0.9 * math.exp(-((t - (dl + 1.1)) / 0.18) ** 2)
    y1, p1, r1 = handheld(t, sh)
    set_cam(E, loc, look, lerp(24, 38, u), 2.6, (hs - loc).length, yaw=y1, pitch=p1)
    E.key.location = loc + Vector((0.4, -0.6, 1.4))
    E.key.rotation_euler = (hs - E.key.location).to_track_quat("-Z", "Y").to_euler()


def finish_p6(E, path, mist):
    grade_finish(path, mist, ISLAND_HAZE, ISLAND_GRADE)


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

    def cuts(self):
        """Every hard cut's time (chapter seconds)."""
        import ep10_p4_build as P4
        import ep10_p5_dejavu as P5
        import ep10_p6_fall as P6
        c = [OFF["p0"] + P0_T["open"]] + [OFF[p] for p in PARTS[1:]]
        if self.cur == "p4":
            c += [OFF["p4"] + P4.T[k] for k in ("b", "b2", "c", "d", "e")]
        if self.cur == "p5":
            T = P5.T
            c += [OFF["p5"] + v for v in (T["noob_running"], T["noob_running"] + 0.88)]
            c += [OFF["p5"] + f + d for f in flashes(T) for d in (0.0, FLASH)]
        if self.cur == "p6":
            T = P6.T
            c += [OFF["p6"] + v for _, v in P6.shots()[:5]]
            t_ = T["run"]                                     # the cut into the leap camera (world clock -> t)
            while t_ < T["catch"] and P6.clock(t_) < P6.W.get("leap_S", 1e9) - 0.001:
                t_ += 1.0 / 96
            c += [OFF["p6"] + t_, OFF["p6"] + t_ - 1.0 / FPS]
            c += [OFF["p6"] + v for v in (T["patch_omg"] - 0.05, T["patch_omg"] + 1.3, T["patch_omg_end"] - 0.4,
                                          T["steve_seen"] - 0.4)]
        return c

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
        cams = []
        for dt in (-0.5 / FPS, 0.5 / FPS):                   # where the camera is half a frame either side
            D.apply(t + dt)
            cams.append((Vector(sc.camera.location), sc.camera.matrix_world.to_quaternion()))
        look = dict(D.apply(t))                              # the frame itself (not a sub-frame) sets the look
        jump = (cams[0][0] - cams[1][0]).length > 0.4 or cams[0][1].rotation_difference(cams[1][1]).angle > math.radians(8)
        sc.render.use_motion_blur = not jump and not any(abs(t - c) < 0.7 / FPS for c in D.cuts())
        sc.render.filepath = dst
        bpy.ops.render.render(write_still=True)
        cand = sorted((os.path.join(D.mist_dir, x) for x in os.listdir(D.mist_dir)), key=os.path.getmtime)
        D.finish(dst, cand[-1] if cand else "", look)
        for x in cand:
            os.remove(x)
        print("FRAME", f, part_of(t), flush=True)


if __name__ == "__main__":
    main()
