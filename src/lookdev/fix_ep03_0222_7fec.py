"""Upgraded obsidian voxel dragon (v2) for Episode 3 shot 'jump' (22.25-24.29 s).

Builds a sharper dark-obsidian voxel dragon with contrasting dark-slate armor plates,
deep ribbed chest, continuous tapered dorsal spines ending in a spiked tail fin,
swept-back segmented horns, overhanging brow ridge, recessed glowing violet eyes
visible in side profile, voxel teeth, muscular clawed legs, jointed armored wings
with a wrist thumb-claw horn, 3 fanning finger spars, and a seamless scalloped
dark-violet membrane deformed by a 6-bone armature.

Keeps exact Dragon attributes and pivot locations from dragon.py so pose_dragon(),
HEAD_AHEAD (3.6 m), and 112 px per-side wing+tip reach are preserved.
"""
import math

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

from dragon import Dragon, PX, _rad, lerp, mc
from ep10_entrance import ss

# Finger spar rest angles (degrees backward from outer leading edge toward tail) and lengths (game px)
_FINGER_ANGLES = (75.0, 48.0, 22.0)   # f0 (innermost), f1 (middle), f2 (outermost)
_FINGER_LENGTHS = (46.0, 54.0, 57.0)


# ------------------------------------------------------------------ materials
def _voxel_noise_nodes(nt, tc, scale=16.0, seed=0.0):
    """Object-coord voxel-snapped 3D white noise (0..1) shifted off integer seams."""
    N, L = nt.nodes.new, nt.links.new
    sc = N("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    sc.inputs["Scale"].default_value = scale
    L(tc.outputs["Object"], sc.inputs[0])

    # Tiny offset keeps axis-aligned voxel faces safely off integer FLOOR boundaries
    eps = N("ShaderNodeVectorMath")
    eps.operation = "ADD"
    eps.inputs[1].default_value = (0.017 + seed * 3.1, 0.023 + seed * 5.7, 0.031 + seed * 7.3)
    L(sc.outputs[0], eps.inputs[0])

    fl = N("ShaderNodeVectorMath")
    fl.operation = "FLOOR"
    L(eps.outputs[0], fl.inputs[0])

    wn = N("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "3D"
    L(fl.outputs[0], wn.inputs["Vector"])
    return wn.outputs["Value"]


def _mix_rgba(nt, fac, c0, c1, blend="MIX"):
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = blend
    if isinstance(fac, (int, float)):
        mx.inputs[0].default_value = fac
    else:
        nt.links.new(fac, mx.inputs[0])
    if isinstance(c0, tuple):
        mx.inputs[6].default_value = c0
    else:
        nt.links.new(c0, mx.inputs[6])
    if isinstance(c1, tuple):
        mx.inputs[7].default_value = c1
    else:
        nt.links.new(c1, mx.inputs[7])
    return mx.outputs[2]


def _map_range(nt, val, f0, f1, t0, t1, clamp=True):
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = clamp
    mr.inputs["From Min"].default_value = f0
    mr.inputs["From Max"].default_value = f1
    mr.inputs["To Min"].default_value = t0
    mr.inputs["To Max"].default_value = t1
    nt.links.new(val, mr.inputs["Value"])
    return mr.outputs["Result"]


def _mat_skin():
    """Deep obsidian-black (linear ~0.005-0.014 under Ep3 bright daylight), voxel-snapped noise
    + subtle purple flecks, procedural bump ~0.50, matte roughness ~0.73 varied per voxel, no clearcoat."""
    m = bpy.data.materials.get("dragon_v2_skin")
    if m is not None:
        return m
    m = bpy.data.materials.new("dragon_v2_skin")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    bs = nt.nodes["Principled BSDF"]

    tc = N("ShaderNodeTexCoord")
    v_fine = _voxel_noise_nodes(nt, tc, scale=16.0, seed=1.0)
    v_patch = _voxel_noise_nodes(nt, tc, scale=5.5, seed=2.0)
    v_fleck = _voxel_noise_nodes(nt, tc, scale=16.0, seed=4.0)

    # Combine fine per-voxel and broader 3x3 scale patches
    comb = N("ShaderNodeMath")
    comb.operation = "MULTIPLY_ADD"
    L(v_fine, comb.inputs[0])
    comb.inputs[1].default_value = 0.65
    comb.inputs[2].default_value = 0.0
    comb2 = N("ShaderNodeMath")
    comb2.operation = "MULTIPLY_ADD"
    L(v_patch, comb2.inputs[0])
    comb2.inputs[1].default_value = 0.35
    L(comb.outputs[0], comb2.inputs[2])

    # Deep obsidian-black linear 0.005..0.014 with subtle cool violet undertone
    base_col = _mix_rgba(nt, comb2.outputs[0], (0.005, 0.0045, 0.008, 1.0), (0.014, 0.012, 0.019, 1.0))

    # Subtle dark-amethyst purple obsidian flecks on ~6% of voxels
    gt = N("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    L(v_fleck, gt.inputs[0])
    gt.inputs[1].default_value = 0.94
    fleck_fac = N("ShaderNodeMath")
    fleck_fac.operation = "MULTIPLY"
    L(gt.outputs[0], fleck_fac.inputs[0])
    fleck_fac.inputs[1].default_value = 0.32
    col_out = _mix_rgba(nt, fleck_fac.outputs[0], base_col, (0.048, 0.015, 0.088, 1.0))
    L(col_out, bs.inputs["Base Color"])

    # Per-voxel matte roughness (0.66..0.80) + low specular so bright sky never washes it grey
    rough = _map_range(nt, v_fine, 0.0, 1.0, 0.66, 0.80)
    L(rough, bs.inputs["Roughness"])
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = 0.10
    if "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value = 0.0

    # Procedural bump (~0.50): voxel relief + fine obsidian grain
    nz = N("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 22.0
    nz.inputs["Detail"].default_value = 4.0
    L(tc.outputs["Object"], nz.inputs["Vector"])
    h_mix = N("ShaderNodeMath")
    h_mix.operation = "MULTIPLY_ADD"
    L(comb2.outputs[0], h_mix.inputs[0])
    h_mix.inputs[1].default_value = 0.65
    h_mix.inputs[2].default_value = 0.0
    h_tot = N("ShaderNodeMath")
    h_tot.operation = "MULTIPLY_ADD"
    L(nz.outputs["Fac"], h_tot.inputs[0])
    h_tot.inputs[1].default_value = 0.35
    L(h_mix.outputs[0], h_tot.inputs[2])

    bp = N("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.50
    bp.inputs["Distance"].default_value = 0.025
    L(h_tot.outputs[0], bp.inputs["Height"])
    L(bp.outputs["Normal"], bs.inputs["Normal"])
    return m


def _mat_plates():
    """Contrasting dark-slate obsidian (linear ~0.020-0.038 under Ep3 bright daylight) for horns,
    brow, spines, ribs, wing bones/spars, teeth and claws."""
    m = bpy.data.materials.get("dragon_v2_plates")
    if m is not None:
        return m
    m = bpy.data.materials.new("dragon_v2_plates")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    bs = nt.nodes["Principled BSDF"]

    tc = N("ShaderNodeTexCoord")
    v_fine = _voxel_noise_nodes(nt, tc, scale=16.0, seed=7.0)
    v_patch = _voxel_noise_nodes(nt, tc, scale=6.0, seed=9.0)

    comb = N("ShaderNodeMath")
    comb.operation = "MULTIPLY_ADD"
    L(v_fine, comb.inputs[0])
    comb.inputs[1].default_value = 0.65
    comb.inputs[2].default_value = 0.0
    comb2 = N("ShaderNodeMath")
    comb2.operation = "MULTIPLY_ADD"
    L(v_patch, comb2.inputs[0])
    comb2.inputs[1].default_value = 0.35
    L(comb.outputs[0], comb2.inputs[2])

    # Contrasting dark-slate obsidian linear ~0.020..0.038
    col_out = _mix_rgba(nt, comb2.outputs[0], (0.020, 0.019, 0.027, 1.0), (0.038, 0.036, 0.048, 1.0))
    L(col_out, bs.inputs["Base Color"])

    rough = _map_range(nt, v_fine, 0.0, 1.0, 0.58, 0.72)
    L(rough, bs.inputs["Roughness"])
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = 0.16
    if "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value = 0.0

    nz = N("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 20.0
    nz.inputs["Detail"].default_value = 3.0
    L(tc.outputs["Object"], nz.inputs["Vector"])
    h_mix = N("ShaderNodeMath")
    h_mix.operation = "MULTIPLY_ADD"
    L(comb2.outputs[0], h_mix.inputs[0])
    h_mix.inputs[1].default_value = 0.65
    h_mix.inputs[2].default_value = 0.0
    h_tot = N("ShaderNodeMath")
    h_tot.operation = "MULTIPLY_ADD"
    L(nz.outputs["Fac"], h_tot.inputs[0])
    h_tot.inputs[1].default_value = 0.35
    L(h_mix.outputs[0], h_tot.inputs[2])

    bp = N("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.45
    bp.inputs["Distance"].default_value = 0.022
    L(h_tot.outputs[0], bp.inputs["Height"])
    L(bp.outputs["Normal"], bs.inputs["Normal"])
    return m


def _mat_membrane():
    """Deep dark charcoal-violet matte wing membrane (~0.86 roughness, ~0.08 spec) mixed with
    ~0.10 dark-plum Translucent BSDF. Uses Generated coords so texture sticks under armature."""
    m = bpy.data.materials.get("dragon_v2_membrane")
    if m is not None:
        return m
    m = bpy.data.materials.new("dragon_v2_membrane")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    bs = nt.nodes["Principled BSDF"]
    out = nt.nodes["Material Output"]

    tc = N("ShaderNodeTexCoord")
    # Generated coords remain fixed to rest undeformed mesh during armature deformation
    nz = N("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 9.0
    nz.inputs["Detail"].default_value = 4.0
    L(tc.outputs["Generated"], nz.inputs["Vector"])

    nz_fine = N("ShaderNodeTexNoise")
    nz_fine.inputs["Scale"].default_value = 28.0
    nz_fine.inputs["Detail"].default_value = 3.0
    L(tc.outputs["Generated"], nz_fine.inputs["Vector"])

    col_out = _mix_rgba(nt, nz.outputs["Fac"], (0.007, 0.004, 0.012, 1.0), (0.016, 0.009, 0.026, 1.0))
    L(col_out, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = 0.08
    if "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value = 0.0

    bp = N("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.28
    bp.inputs["Distance"].default_value = 0.015
    L(nz_fine.outputs["Fac"], bp.inputs["Height"])
    L(bp.outputs["Normal"], bs.inputs["Normal"])

    tr = N("ShaderNodeBsdfTranslucent")
    tr.inputs["Color"].default_value = (0.038, 0.014, 0.065, 1.0)
    if "Normal" in tr.inputs:
        L(bp.outputs["Normal"], tr.inputs["Normal"])

    mx = N("ShaderNodeMixShader")
    mx.inputs["Fac"].default_value = 0.10
    L(bs.outputs["BSDF"], mx.inputs[1])
    L(tr.outputs["BSDF"], mx.inputs[2])
    L(mx.outputs["Shader"], out.inputs["Surface"])
    return m


def _mat_eyes():
    """Rich magenta-violet glowing voxel eyes."""
    m = bpy.data.materials.get("dragon_v2_eyes")
    if m is not None:
        return m
    m = bpy.data.materials.new("dragon_v2_eyes")
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.80, 0.12, 1.0, 1.0)
    bs.inputs["Roughness"].default_value = 0.2
    bs.inputs["Emission Color"].default_value = (0.86, 0.10, 1.0, 1.0)
    bs.inputs["Emission Strength"].default_value = 11.5
    return m


# ------------------------------------------------------------------ voxel mesh builder
def _add_mc_box(bm, b, rot_deg=None):
    """Add a single clean voxel box (x, y, z, w, h, d) in game pixels (mc() space) to bmesh."""
    x, y, z, w, h, d = b
    cx, cy, cz = x + w * 0.5, y + h * 0.5, z + d * 0.5
    center = mc((cx, cy, cz))
    # In mc(): game w -> X, game d -> Y, game h -> Z
    scale_m = Matrix.Diagonal((w * PX, d * PX, h * PX, 1.0))
    if rot_deg is not None:
        rot_m = Euler(_rad(*rot_deg), "XYZ").to_matrix().to_4x4()
        xf = Matrix.Translation(center) @ rot_m @ scale_m
    else:
        xf = Matrix.Translation(center) @ scale_m
    bmesh.ops.create_cube(bm, size=1.0, matrix=xf)


def _add_oriented_box(bm, center_px, size_xyz_px, rot_z_rad=0.0):
    """Add a box directly in Blender-axis pixel coords (center_px, size along local X/Y/Z in px),
    optionally rotated about Z by rot_z_rad."""
    c = Vector(center_px) * PX
    sx_, sy_, sz_ = size_xyz_px
    scale_m = Matrix.Diagonal((sx_ * PX, sy_ * PX, sz_ * PX, 1.0))
    rot_m = Matrix.Rotation(rot_z_rad, 4, "Z")
    xf = Matrix.Translation(c) @ rot_m @ scale_m
    bmesh.ops.create_cube(bm, size=1.0, matrix=xf)


def _make_part_mesh(col, full_name, parent, boxes, mat, scale, bevel=True, oriented=None):
    """Create one mesh object from a list of mc-space boxes (and/or oriented boxes) with bevel."""
    bm = bmesh.new()
    for item in boxes:
        if len(item) == 2 and isinstance(item[0], (tuple, list)):
            _add_mc_box(bm, item[0], rot_deg=item[1])
        else:
            _add_mc_box(bm, item)
    if oriented:
        for center_px, size_xyz_px, rot_z_rad in oriented:
            _add_oriented_box(bm, center_px, size_xyz_px, rot_z_rad)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(full_name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(full_name, me)
    col.objects.link(ob)
    ob.parent = parent
    ob.location = (0.0, 0.0, 0.0)
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width = 0.02 / max(scale, 1e-3) * PX * 16 * 0.4
        bv.segments = 2
        bv.use_clamp_overlap = True
    return ob


# ------------------------------------------------------------------ wing armature + scalloped membrane
def _build_wing_armature(col, name, side, sx, body):
    """Build a 6-bone armature (body/wing/tip/f0/f1/f2) parented to body, with every bone's
    local rest axes aligned identically to body XYZ (tail along +Y, roll=0)."""
    arm_data = bpy.data.armatures.new(f"{name}_wing_arm_{side}")
    arm_ob = bpy.data.objects.new(f"{name}_wing_arm_{side}", arm_data)
    col.objects.link(arm_ob)

    prev_active = bpy.context.view_layer.objects.active
    if prev_active is not None and prev_active.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.objects.active = arm_ob
    arm_ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")

    p_wing = mc((-12 * sx, 1, -6))
    p_tip = mc((-68 * sx, 1, -6))

    def add_bone(bname, head_pt, parent_eb=None):
        eb = arm_data.edit_bones.new(bname)
        eb.head = head_pt
        eb.tail = head_pt + Vector((0.0, 0.25, 0.0))  # +Y tail, roll=0 -> local XYZ == body XYZ
        eb.roll = 0.0
        eb.use_connect = False
        eb.use_deform = True
        if parent_eb is not None:
            eb.parent = parent_eb
        return eb

    eb_body = add_bone("body", Vector((0.0, 0.0, 0.0)))
    eb_wing = add_bone("wing", p_wing, eb_body)
    eb_tip = add_bone("tip", p_tip, eb_wing)
    add_bone("f0", p_tip, eb_tip)
    add_bone("f1", p_tip, eb_tip)
    add_bone("f2", p_tip, eb_tip)

    bpy.ops.object.mode_set(mode="OBJECT")
    arm_ob.select_set(False)
    bpy.context.view_layer.objects.active = prev_active

    for pb in arm_ob.pose.bones:
        pb.rotation_mode = "XYZ"

    arm_ob.parent = body
    arm_ob.location = (0.0, 0.0, 0.0)
    arm_ob.rotation_mode = "XYZ"
    arm_ob.rotation_euler = (0.0, 0.0, 0.0)
    return arm_ob


def _build_wing_membrane(col, name, side, sx, body, arm_ob, mat_membrane, scale):
    """Build one seamless, cleanly tessellated quad/tri wing membrane per side (wing_mem_l/r)
    with 4 scalloped bays (body/inner-arm -> f0 -> f1 -> f2 -> outer leading edge, 6 segments
    per concave arch, zero concave n-gons), armature-deformed + Solidify."""
    nu = 6  # segments per concave scalloped arch (4-6 per spec)
    nv = 5  # radial divisions from leading edge / wrist to trailing edge

    # Anchor points in body-space Blender coords (meters via * PX)
    p_sh = Vector((-12.0 * sx, -6.0, -1.0)) * PX
    p_wr = Vector((-68.0 * sx, -6.0, -1.0)) * PX
    p_flank = Vector((-11.0 * sx, 34.0, -5.0)) * PX   # tucked slightly inside torso flank
    p_outer = Vector((-124.0 * sx, -6.0, -1.0)) * PX

    # Finger spar tips in body space
    p_fingers = []
    for ang_deg, length_px in zip(_FINGER_ANGLES, _FINGER_LENGTHS):
        ang = math.radians(ang_deg)
        d_vec = Vector((-sx * math.cos(ang), math.sin(ang), 0.0)) * (length_px * PX)
        p_fingers.append(p_wr + d_vec)

    bm = bmesh.new()
    weights_by_v = {}

    def make_v(pos, wdict):
        v = bm.verts.new(pos)
        weights_by_v[v] = wdict
        return v

    # Shared wrist vertex (v=0 for fan bays and corner (nu, 0) of Bay 0)
    v_wr = make_v(p_wr, {"tip": 1.0})

    # Shared vertices along each finger spar f0, f1, f2 (j = 1..nv) and outer leading edge
    def make_spar_verts(p_end, bname):
        return [make_v(p_wr.lerp(p_end, j / nv), {bname: 1.0}) for j in range(1, nv + 1)]

    spar_f0 = make_spar_verts(p_fingers[0], "f0")
    spar_f1 = make_spar_verts(p_fingers[1], "f1")
    spar_f2 = make_spar_verts(p_fingers[2], "f2")
    spar_out = make_spar_verts(p_outer, "tip")

    # ---- Bay 0: body flank & inner arm -> f0 (structured (nu+1) x (nv+1) quad grid)
    m_inner = p_sh.lerp(p_wr, 0.48)
    grid0 = [[None] * (nv + 1) for _ in range(nu + 1)]
    for i in range(nu + 1):
        u = i / nu
        top_pt = p_sh.lerp(p_wr, u)
        chord_pt = p_flank.lerp(p_fingers[0], u)
        scallop = 4.0 * u * (1.0 - u)
        bot_pt = chord_pt.lerp(m_inner, 0.34 * scallop)
        for j in range(nv + 1):
            v = j / nv
            if i == nu and j == 0:
                grid0[i][j] = v_wr
                continue
            if i == nu and j > 0:
                grid0[i][j] = spar_f0[j - 1]
                continue
            pt = top_pt.lerp(bot_pt, v)
            if i == 0 and j == 0:
                w = {"wing": 1.0}
            elif i == 0:
                w = {"body": 1.0}
            elif j == 0:
                w = {"wing": 1.0}
            else:
                # Smooth edge-exact harmonic weights: body=1 on u=0, f0=1 on u=1, wing=1 on v=0
                d_l = u
                d_r = 1.0 - u
                d_t = v
                e_body = d_r * d_t
                e_f0 = d_l * d_t
                e_wing = d_l * d_r * (1.0 - v) * 2.5
                s_tot = e_body + e_f0 + e_wing
                w = {"body": e_body / s_tot, "f0": e_f0 / s_tot, "wing": e_wing / s_tot}
            grid0[i][j] = make_v(pt, w)

    for i in range(nu):
        for j in range(nv):
            v00, v10 = grid0[i][j], grid0[i + 1][j]
            v11, v01 = grid0[i + 1][j + 1], grid0[i][j + 1]
            bm.faces.new((v00, v10, v11, v01))

    # ---- Bays 1, 2, 3: wrist fan bays (f0->f1, f1->f2, f2->outer tip)
    fan_specs = (
        ("f0", p_fingers[0], spar_f0, "f1", p_fingers[1], spar_f1, 0.24),
        ("f1", p_fingers[1], spar_f1, "f2", p_fingers[2], spar_f2, 0.22),
        ("f2", p_fingers[2], spar_f2, "tip", p_outer, spar_out, 0.18),
    )
    for b_a, p_a, sv_a, b_b, p_b, sv_b, arch_depth in fan_specs:
        # grid[i][j] for i in 0..nu, j in 1..nv (j=0 is shared wrist v_wr)
        g = [[None] * nv for _ in range(nu + 1)]
        for i in range(nu + 1):
            if i == 0:
                g[i] = sv_a
                continue
            if i == nu:
                g[i] = sv_b
                continue
            u = i / nu
            su = u * u * (3.0 - 2.0 * u)
            chord_pt = p_a.lerp(p_b, u)
            scallop = 4.0 * u * (1.0 - u)
            edge_pt = chord_pt.lerp(p_wr, arch_depth * scallop)
            w = {b_a: 1.0 - su, b_b: su}
            for j in range(1, nv + 1):
                v = j / nv
                g[i][j - 1] = make_v(p_wr.lerp(edge_pt, v), w)

        # Innermost ring: clean triangles fanning from shared wrist v_wr
        for i in range(nu):
            bm.faces.new((v_wr, g[i][0], g[i + 1][0]))
        # Outer rings: clean quads
        for i in range(nu):
            for j in range(nv - 1):
                bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.z < 0.0:
            f.normal_flip()
        f.smooth = True

    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    idx_weights = [(v.index, weights_by_v[v]) for v in bm.verts]

    me = bpy.data.meshes.new(f"{name}_wing_mem_{side}")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_membrane)

    mem_ob = bpy.data.objects.new(f"{name}_wing_mem_{side}", me)
    col.objects.link(mem_ob)
    mem_ob.parent = body
    mem_ob.location = (0.0, 0.0, 0.0)

    vgs = {bn: mem_ob.vertex_groups.new(name=bn) for bn in ("body", "wing", "tip", "f0", "f1", "f2")}
    for vi, wdict in idx_weights:
        for bn, wval in wdict.items():
            if wval > 1e-6:
                vgs[bn].add([vi], float(wval), "REPLACE")

    am = mem_ob.modifiers.new("armature", "ARMATURE")
    am.object = arm_ob
    am.use_vertex_groups = True
    am.use_bone_envelopes = False

    sf = mem_ob.modifiers.new("solidify", "SOLIDIFY")
    sf.thickness = 0.02 / max(scale, 1e-3)
    sf.offset = 0.0
    sf.use_even_offset = True
    return mem_ob


# ------------------------------------------------------------------ builder
def build_dragon_v2(sc, assets, scale=0.5, name="dragon_v2", collection=None):
    """Build the upgraded obsidian voxel dragon with exact pivot compatibility with build_dragon()."""
    col = collection or sc.collection
    mat_skin = _mat_skin()
    mat_plates = _mat_plates()
    mat_mem = _mat_membrane()
    mat_eyes = _mat_eyes()

    D = Dragon()
    D.name = name
    D.mat = mat_skin
    D.mats = {"skin": mat_skin, "plates": mat_plates, "membrane": mat_mem, "eyes": mat_eyes}
    D.root = bpy.data.objects.new(name, None)
    col.objects.link(D.root)
    D.root.scale = (scale,) * 3
    D.root.rotation_mode = "XYZ"
    D.parts = {}

    def pivot(key, parent, at):
        ob = bpy.data.objects.new(f"{name}_{key}", None)
        col.objects.link(ob)
        ob.parent = parent
        ob.location = mc(at)
        ob.rotation_mode = "XYZ"
        D.parts[key] = ob
        return ob

    def add_part(key, parent, boxes, mat, bevel=True, oriented=None):
        return _make_part_mesh(col, f"{name}_{key}", parent, boxes, mat, scale, bevel=bevel, oriented=oriented)

    # ------------------------------------------------------------ body (pivot at (0, 4, 8))
    body = pivot("body", D.root, (0, 4, 8))
    body_skin = [
        (-12.0, 0.0, -16.0, 24.0, 21.5, 64.0),          # main torso core
        (-13.2, 2.5, -15.5, 26.4, 22.0, 29.0),         # deeper muscular chest / ribcage bulk
        (-10.5, 3.5, 13.0, 21.0, 17.5, 24.0),          # tapered mid-waist
        (-12.2, 2.0, 34.0, 24.4, 18.0, 16.0),          # armored pelvic haunches
        # layered dorsal carapace slabs
        (-13.2, -2.0, -14.5, 26.4, 4.5, 18.5),
        (-12.2, -1.5, 4.0, 24.4, 4.0, 20.0),
        (-11.2, -1.0, 24.0, 22.4, 3.8, 22.0),
        # shoulder pauldrons
        (-15.5, -1.0, -13.0, 4.5, 10.0, 15.0),
        (11.0, -1.0, -13.0, 4.5, 10.0, 15.0),
        (-14.5, -3.0, -11.0, 4.0, 3.0, 11.0),
        (10.5, -3.0, -11.0, 4.0, 3.0, 11.0),
    ]
    body_plates = [
        # shoulder ridge plates
        (-16.2, -2.6, -12.0, 3.0, 3.8, 12.0),
        (13.2, -2.6, -12.0, 3.0, 3.8, 12.0),
    ]
    # Deep ribbed chest & ventral sternum plates (6 prominent ribs visible in side profile)
    for z_r in (-11.0, -5.0, 1.0, 7.0, 13.0, 19.0):
        # Lateral chest ribs (left & right)
        body_plates.append((-14.3, 7.5, z_r, 2.2, 10.5, 3.2))
        body_plates.append((12.1, 7.5, z_r, 2.2, 10.5, 3.2))
        body_plates.append((-12.9, 17.0, z_r + 0.5, 2.4, 7.2, 3.0))
        body_plates.append((10.5, 17.0, z_r + 0.5, 2.4, 7.2, 3.0))
        # Ventral sternum / keel armor
        body_plates.append((-5.5, 22.5, z_r + 0.4, 11.0, 3.0, 3.5))
    # Rear belly armor plates
    for z_b in (26.0, 33.0, 40.0):
        body_plates.append((-4.8, 19.2, z_b, 9.6, 2.6, 4.2))
    # Continuous serrated dorsal spines along the back (6 swept 2-tier blades)
    for k, z_s in enumerate((-13.0, -3.0, 7.0, 17.0, 27.0, 37.0)):
        h_s = lerp(10.6, 8.2, k / 5.0)
        body_plates.append((-2.0, -5.2, z_s, 4.0, 5.2, 7.5))
        body_plates.append((-1.2, -h_s, z_s + 2.4, 2.4, h_s - 3.6, 4.8))
        # Subtle secondary flank ridges beside dorsal spines
        body_plates.append((-6.8, -3.4, z_s + 1.0, 2.0, 2.4, 5.5))
        body_plates.append((4.8, -3.4, z_s + 1.0, 2.0, 2.4, 5.5))
    add_part("body_skin", body, body_skin, mat_skin)
    add_part("body_plates", body, body_plates, mat_plates)

    # ------------------------------------------------------------ neck (5 segments, exact pivots)
    prev, at = D.root, (0, 12, -10)
    D.neck = []
    for i in range(5):
        p = pivot(f"neck_{i}", prev, at)
        w_n = 11.4 - 0.45 * i
        h_n = 10.8 - 0.35 * i
        n_skin = [
            (-w_n * 0.5, -h_n * 0.5, -5.6, w_n, h_n, 11.2),
            (-w_n * 0.5 - 1.0, -3.2, -4.0, 1.6, 6.2, 8.0),
            (w_n * 0.5 - 0.6, -3.2, -4.0, 1.6, 6.2, 8.0),
        ]
        # Dorsal neck spines kept <= 9.5 px high so neck passes cleanly under Noob at 23.46 s
        top_y = -9.4 + 0.22 * i
        n_plates = [
            (-w_n * 0.42, h_n * 0.5 - 0.8, -4.2, w_n * 0.84, 2.4, 7.6),   # throat armor plate
            (-1.6, -h_n * 0.5 - 2.6, -4.0, 3.2, 3.2, 7.5),               # dorsal spine base
            (-1.0, top_y, -1.6, 2.0, abs(top_y) - h_n * 0.5 - 1.0, 4.6), # swept dorsal tip
        ]
        add_part(f"neck_skin_{i}", p, n_skin, mat_skin)
        add_part(f"neck_plates_{i}", p, n_plates, mat_plates)
        D.neck.append(p)
        prev, at = p, (0, 0, -10)

    # ------------------------------------------------------------ head & jaw (exact pivots)
    head = pivot("head", prev, (0, 0, -6))
    head_skin = [
        (-8.4, -8.4, -10.5, 16.8, 15.2, 16.5),          # cranium
        (-6.4, -2.4, -25.0, 12.8, 6.4, 16.0),           # upper snout
        (-5.5, -3.4, -26.4, 11.0, 5.4, 5.2),            # snout tip boss
        (-5.2, -5.2, -24.5, 2.5, 2.4, 4.4),             # nostril_l
        (2.7, -5.2, -24.5, 2.5, 2.4, 4.4),              # nostril_r
        # Recessed eye-cavity framing (lower cheek & rear temple around eyes)
        (-9.4, 0.4, -12.5, 2.4, 5.4, 13.5),
        (7.0, 0.4, -12.5, 2.4, 5.4, 13.5),
        (-9.4, -7.4, -5.6, 2.4, 11.8, 11.0),
        (7.0, -7.4, -5.6, 2.4, 11.8, 11.0),
    ]
    head_plates = [
        # Overhanging stepped brow ridge casting shadow over recessed eyes
        (-10.2, -8.2, -14.2, 4.4, 3.2, 11.6),
        (5.8, -8.2, -14.2, 4.4, 3.2, 11.6),
        (-6.0, -7.6, -13.2, 12.0, 2.8, 8.6),
        (-10.6, -6.4, -14.8, 2.6, 2.0, 4.0),
        (8.0, -6.4, -14.8, 2.6, 2.0, 4.0),
        # Nasal / crown ridge spikes
        (-1.2, -5.2, -21.2, 2.4, 2.8, 4.0),
        (-1.4, -7.0, -15.8, 2.8, 3.2, 4.6),
        (-1.6, -11.0, -6.2, 3.2, 3.2, 8.2),
    ]
    # Two swept-back segmented horns + cheek spikes
    for sx in (-1, 1):
        # 4 tapering swept-back horn segments
        for cx, y0, z0, w_, h_, d_ in (
            (sx * 5.8, -10.6, -1.2, 3.6, 3.8, 6.0),
            (sx * 6.9, -13.3, 3.4, 3.0, 3.2, 6.0),
            (sx * 7.9, -15.7, 7.9, 2.4, 2.6, 5.8),
            (sx * 8.7, -17.6, 12.3, 1.7, 1.9, 5.0),
        ):
            head_plates.append((cx - w_ * 0.5, y0, z0, w_, h_, d_))
        # Swept-back lower cheek spikes (2 segments)
        for cx, y0, z0, w_, h_, d_ in (
            (sx * 9.3, 1.4, 1.4, 2.4, 2.8, 5.5),
            (sx * 10.5, 0.9, 5.8, 1.6, 2.0, 4.5),
        ):
            head_plates.append((cx - w_ * 0.5, y0, z0, w_, h_, d_))
        # Upper jaw voxel teeth along both sides (overhanging narrower lower jaw, clearly readable in side profile)
        for k, zt in enumerate((-23.6, -19.6, -15.6, -11.6)):
            th = 2.6 if k == 0 else 2.0
            tx = sx * 5.6 - 0.65
            head_plates.append((tx, 3.6, zt, 1.3, th, 1.6))

    add_part("head_skin", head, head_skin, mat_skin)
    add_part("head_plates", head, head_plates, mat_plates)

    # Explicit recessed voxel eye blocks wrapping onto lateral (+/-x) sides for crisp profile glow
    add_part("eye_l", head, [(-9.0, -4.6, -12.8, 3.2, 3.0, 5.8)], mat_eyes, bevel=False)
    add_part("eye_r", head, [(5.8, -4.6, -12.8, 3.2, 3.0, 5.8)], mat_eyes, bevel=False)

    jaw = pivot("jaw", head, (0, 4, -8))
    jaw_skin = [
        (-5.3, 1.0, -16.2, 10.6, 3.8, 16.6),            # narrower lower jaw leaving crisp snarling tooth gap
        (-4.4, 4.2, -15.2, 8.8, 1.8, 12.8),
    ]
    jaw_plates = [
        (-3.4, 5.0, -16.0, 6.8, 1.8, 6.0),              # chin armor plate
    ]
    for sx in (-1, 1):
        for zt in (-14.2, -10.5, -6.8):
            jaw_plates.append((sx * 4.5 - 0.6, -0.8, zt, 1.2, 2.0, 1.4))
    add_part("jaw_skin", jaw, jaw_skin, mat_skin)
    add_part("jaw_plates", jaw, jaw_plates, mat_plates)
    D.head, D.jaw = head, jaw

    # ------------------------------------------------------------ tail (12 segments + spiked tail fin)
    prev, at = D.root, (0, 10, 58)
    D.tail = []
    for i in range(12):
        p = pivot(f"tail_{i}", prev, at)
        u = i / 11.0
        w_t = lerp(11.0, 4.2, u)
        h_t = lerp(10.4, 4.0, u)
        t_skin = [(-w_t * 0.5, -h_t * 0.5, -5.5, w_t, h_t, 11.0)]
        t_plates = [
            (-w_t * 0.38, h_t * 0.5 - 0.6, -4.0, w_t * 0.76, lerp(2.0, 1.0, u), 7.5),
            (-lerp(1.5, 0.8, u), -h_t * 0.5 - lerp(2.8, 1.4, u), -3.5, lerp(3.0, 1.6, u), lerp(3.2, 1.8, u), 7.0),
            (-lerp(1.0, 0.6, u), -h_t * 0.5 - lerp(5.6, 2.6, u), -0.8, lerp(2.0, 1.2, u), lerp(3.4, 1.6, u), lerp(4.6, 3.2, u)),
        ]
        if i == 10:
            # Transition flanges and vertical serrated crests leading into the tail fin
            t_plates += [
                (-6.5, -1.2, -1.0, 4.5, 2.4, 7.0),
                (2.0, -1.2, -1.0, 4.5, 2.4, 7.0),
                (-1.0, -7.2, 0.5, 2.0, 5.2, 7.0),
                (-0.9, 1.8, 1.5, 1.8, 3.4, 6.0),
            ]
        elif i == 11:
            # Spiked / flanged arrowhead tail fin (bold in both dorsal and side profiles)
            t_skin += [
                (-2.5, -2.0, -4.0, 5.0, 4.0, 13.0),
                (-1.4, -1.2, 8.0, 2.8, 2.4, 8.5),
            ]
            t_plates += [
                (-9.5, -1.2, -2.5, 7.5, 2.4, 8.0),
                (2.0, -1.2, -2.5, 7.5, 2.4, 8.0),
                (-12.5, -1.0, 2.5, 6.0, 2.0, 6.5),
                (6.5, -1.0, 2.5, 6.0, 2.0, 6.5),
                (-6.5, -1.0, 5.0, 4.5, 2.0, 6.5),
                (2.0, -1.0, 5.0, 4.5, 2.0, 6.5),
                (-1.0, -9.8, -1.5, 2.0, 8.2, 11.5),
                (-0.8, -7.6, 8.5, 1.6, 6.2, 7.5),
                (-0.9, 1.4, 0.5, 1.8, 6.4, 10.5),
                (-0.7, 0.8, 9.5, 1.4, 4.6, 6.5),
            ]
        add_part(f"tail_skin_{i}", p, t_skin, mat_skin)
        add_part(f"tail_plates_{i}", p, t_plates, mat_plates)
        D.tail.append(p)
        prev, at = p, (0, 0, 10)

    # ------------------------------------------------------------ wings, fingers, armature & membrane
    D.wing, D.tip = {}, {}
    D.fingers, D.wing_arm = {}, {}
    for side, sx in (("l", 1), ("r", -1)):
        w = pivot(f"wing_{side}", body, (-12 * sx, 1, -6))
        x_a0 = -29.0 if sx > 0 else 0.0
        x_b0 = -56.0 if sx > 0 else 27.0
        x_wr = -57.5 if sx > 0 else 48.5
        w_skin = [
            (x_a0, -5.5, -5.5, 29.0, 11.0, 11.0),         # thick armored upper wing arm
            (x_b0, -4.75, -4.75, 29.0, 9.5, 9.5),         # tapering toward wrist
            (x_wr, -5.2, -5.2, 9.0, 10.4, 10.4),          # chunky wrist knuckle joint
        ]
        w_plates = []
        for k in range(3):
            px0 = -(k + 1) * 18.0 + 1.0 if sx > 0 else k * 18.0 + 1.0
            w_plates.append((px0, -6.4, -6.6, 16.0, 3.6, 5.5))   # leading-edge armor segments
        w_plates.append((x_wr - 0.5, -6.2, -6.2, 10.0, 3.5, 11.5))  # armored wrist cuff
        add_part(f"wing_arm_skin_{side}", w, w_skin, mat_skin)
        add_part(f"wing_arm_plates_{side}", w, w_plates, mat_plates)

        tp = pivot(f"tip_{side}", w, (-56 * sx, 0, 0))
        t_skin = []
        t_plates = []
        # Thick stepped tapering forearm leading edge (56 px reach)
        for s0, s1, th in ((0.0, 20.0, 8.0), (18.0, 38.0, 6.2), (36.0, 56.0, 4.4)):
            bx = -s1 if sx > 0 else s0
            t_skin.append((bx, -th * 0.5, -th * 0.5, s1 - s0, th, th))
            t_plates.append((bx + 0.5, -th * 0.5 - 1.1, -th * 0.5 - 1.0, s1 - s0 - 1.0, 2.4, th * 0.7))
        # Sharp outer wingtip spear point
        tx_tip = -60.0 if sx > 0 else 55.0
        t_plates.append((tx_tip, -1.6, -1.6, 5.0, 3.2, 3.2))

        # Hooked wrist thumb-claw horn at tip origin (forward -z, up -y)
        for cx, y0, z0, bw, bh, bd in (
            (-2.0 * sx, -6.5, -9.2, 4.8, 5.4, 7.2),
            (-3.2 * sx, -10.2, -14.8, 3.5, 4.2, 6.4),
            (-4.2 * sx, -11.6, -19.8, 2.2, 2.8, 5.4),
        ):
            t_plates.append((cx - bw * 0.5, y0, z0, bw, bh, bd))

        add_part(f"tip_arm_skin_{side}", tp, t_skin, mat_skin)
        add_part(f"tip_arm_plates_{side}", tp, t_plates, mat_plates)

        # 3 tapered finger-spar pivots parented to tip (rest rotation 0,0,0 aligned to body XYZ)
        f_pivots = []
        for k, (ang_deg, length_px) in enumerate(zip(_FINGER_ANGLES, _FINGER_LENGTHS)):
            fp = pivot(f"finger_{side}_{k}", tp, (0, 0, 0))
            ang = math.radians(ang_deg)
            dx = -sx * math.cos(ang)
            dy = math.sin(ang)
            # Rotate local +X box axis onto (dx, dy)
            rot_z = math.atan2(dy, dx)
            oriented_segs = []
            for f0, f1, bw, bh in (
                (0.0, 0.36, 4.0, 4.0),
                (0.33, 0.70, 3.0, 3.0),
                (0.67, 1.02, 2.0, 2.2),
            ):
                mid = 0.5 * (f0 + f1) * length_px
                seg_len = (f1 - f0) * length_px
                oriented_segs.append(((dx * mid, dy * mid, 0.0), (seg_len, bw, bh), rot_z))
            add_part(f"finger_spar_{side}_{k}", fp, [], mat_plates, oriented=oriented_segs)
            f_pivots.append(fp)

        D.wing[side], D.tip[side] = w, tp
        D.fingers[side] = f_pivots

        # 6-bone wing armature + seamless scalloped membrane
        arm_ob = _build_wing_armature(col, name, side, sx, body)
        D.wing_arm[side] = arm_ob
        _build_wing_membrane(col, name, side, sx, body, arm_ob, mat_mem, scale)

    # ------------------------------------------------------------ muscular clawed legs (exact pivots)
    D.legs = {}
    for side, sx in (("l", 1), ("r", -1)):
        # Front leg
        f = pivot(f"fleg_{side}", body, (-12 * sx, 16, -6))
        f_skin = [
            (-4.8, -4.5, -4.8, 9.6, 24.5, 9.6),
            (-5.5, -4.0, -5.2, 11.0, 11.0, 10.4),
        ]
        f_plates = [
            (-5.8 if sx > 0 else 3.6, -2.0, -4.5, 2.2, 14.0, 9.0),   # outer bicep plate
            (-2.0, 14.0, 3.8, 4.0, 6.5, 3.2),                       # elbow spur
        ]
        add_part(f"fleg_skin_{side}", f, f_skin, mat_skin)
        add_part(f"fleg_plates_{side}", f, f_plates, mat_plates)

        ft = pivot(f"fleg_tip_{side}", f, (0, 20, -1))
        ft_skin = [(-3.6, -1.5, -3.6, 7.2, 24.5, 7.2)]
        ft_plates = [
            (-2.6, 1.0, -4.6, 5.2, 19.0, 2.0),                      # front shin guard
            (-1.4, 7.0, 3.0, 2.8, 4.5, 2.8),                        # back spur 1
            (-1.2, 15.0, 3.0, 2.4, 4.0, 2.6),                       # back spur 2
        ]
        add_part(f"fleg_tip_skin_{side}", ft, ft_skin, mat_skin)
        add_part(f"fleg_tip_plates_{side}", ft, ft_plates, mat_plates)

        ff = pivot(f"ffoot_{side}", ft, (0, 23, 0))
        ff_skin = [(-4.8, -0.5, -10.5, 9.6, 4.8, 13.5)]
        ff_plates = [(-1.4, 0.5, 2.4, 2.8, 3.0, 4.2)]               # rear dewclaw
        # 3 splayed voxel claws per front foot
        for cx in (-4.0, 0.0, 4.0):
            ff_plates.append((cx - 1.2, 0.2, -14.2, 2.4, 3.6, 4.5))
            ff_plates.append((cx - 0.85, 1.4, -17.8, 1.7, 3.0, 4.0))
        add_part(f"ffoot_skin_{side}", ff, ff_skin, mat_skin)
        add_part(f"ffoot_plates_{side}", ff, ff_plates, mat_plates)

        # Rear leg
        r = pivot(f"rleg_{side}", body, (-16 * sx, 12, 34))
        r_skin = [
            (-8.5, -4.5, -8.5, 17.0, 32.5, 17.0),
            (-9.5, -5.0, -9.0, 19.0, 14.0, 18.0),
        ]
        r_plates = [
            (-10.2 if sx > 0 else 7.4, -2.5, -7.5, 2.8, 22.0, 15.0),  # outer thigh armor
            (-5.0, 21.0, -9.8, 10.0, 9.5, 2.6),                       # knee guard
        ]
        add_part(f"rleg_skin_{side}", r, r_skin, mat_skin)
        add_part(f"rleg_plates_{side}", r, r_plates, mat_plates)

        rt = pivot(f"rleg_tip_{side}", r, (0, 32, -4))
        rt_skin = [(-6.5, -2.5, -0.5, 13.0, 32.5, 13.0)]
        rt_plates = [
            (-4.5, 1.0, -2.0, 9.0, 26.0, 2.4),                        # front shin plate
            (-2.0, 8.0, 11.8, 4.0, 6.0, 3.4),                         # calf spur 1
            (-1.6, 19.0, 11.8, 3.2, 5.5, 3.2),                        # calf spur 2
        ]
        add_part(f"rleg_tip_skin_{side}", rt, rt_skin, mat_skin)
        add_part(f"rleg_tip_plates_{side}", rt, rt_plates, mat_plates)

        rf = pivot(f"rfoot_{side}", rt, (0, 31, 4))
        rf_skin = [(-9.0, -0.5, -16.5, 18.0, 6.5, 20.0)]
        rf_plates = [(-2.2, 1.0, 2.8, 4.4, 4.2, 5.8)]                 # rear heel spur
        # 3 splayed heavy voxel claws per rear foot
        for cx in (-7.0, 0.0, 7.0):
            rf_plates.append((cx - 1.9, 0.5, -21.5, 3.8, 5.0, 6.0))
            rf_plates.append((cx - 1.3, 2.2, -26.2, 2.6, 4.2, 5.2))
        add_part(f"rfoot_skin_{side}", rf, rf_skin, mat_skin)
        add_part(f"rfoot_plates_{side}", rf, rf_plates, mat_plates)

        D.legs[side] = (f, ft, ff, r, rt, rf)

    for ob in D.root.children_recursive:
        if ob.type == "MESH":
            ob["dragon"] = True
    return D


# ------------------------------------------------------------------ articulated v2 wing pose
def pose_dragon_v2(D, flap, amp=1.0, glide=0.0, fold=0.0, bank_deg=0.0):
    """Apply heavier, articulated v2 wing motion on top of pose_dragon():
    - Stronger upstroke arch (up to ~+46 deg) matching wish.jpg
    - Downstroke roll/tip-roll capped <= -28/-22 deg (plus smooth counter-bank lift on wing_l
      when bank_deg < 0 so wing_l clears both Steve and the blue terrace during the kill bank)
    - 3 finger spars fan wide open on downstroke and fold narrower on upstroke (+/-15 deg)
    - Sync 6-bone wing armature pose bones to wing, tip, and finger pivots."""
    ph = 2.0 * math.pi * (flap if flap is not None else 0.0)
    beat = (1.0 - glide) * amp
    w = math.sin(ph + 0.35 * math.sin(ph))
    up = max(0.0, -math.cos(ph))
    tw = math.sin(ph - 1.0 + 0.35 * math.sin(ph - 1.0))
    # Fanning phase slightly lagging the power downstroke: +1 downstroke (wide open), -1 upstroke (folded)
    fan = math.sin(ph - 0.35) * beat

    for side, sx in (("l", 1), ("r", -1)):
        # Asymmetric wing lift: strong high arch on upstroke (+46 deg), full capped downstroke (-28/-22 deg)
        if w < 0.0:
            roll_u = -46.0 * w * beat + 6.0 * glide
        else:
            roll_u = -28.0 * w * beat + 6.0 * glide
        roll_u = max(-28.0, roll_u)

        if tw < 0.0:
            troll_u = -34.0 * tw * beat - 8.0 * up * beat + 4.0 * glide
        else:
            troll_u = -22.0 * tw * beat - 8.0 * up * beat + 4.0 * glide
        troll_u = max(-22.0, troll_u)

        # Keep inside/north wing (wing_l) cleanly clear of the blue terrace (z=0) and Steve during kill bank
        if side == "l" and bank_deg < -2.0 and fold < 0.5:
            cb = ss(2.0, 10.0, -bank_deg)
            min_roll = -14.0 - bank_deg
            if roll_u < min_roll:
                roll_u = lerp(roll_u, min_roll, cb)
            arm_world = bank_deg + roll_u
            min_troll = -10.0 - arm_world
            if troll_u < min_troll:
                troll_u = lerp(troll_u, min_troll, cb)

        sweep_u = 6.0 * math.cos(ph) * beat - 4.0 * glide - 70.0 * fold
        tsweep_u = (16.0 * up - 4.0 * max(0.0, w)) * beat - 75.0 * fold

        D.wing[side].rotation_euler = Euler(_rad(0.0, roll_u * sx, sweep_u * sx), "XYZ")
        D.tip[side].rotation_euler = Euler(_rad(0.0, troll_u * sx, tsweep_u * sx), "XYZ")

        # Fan 3 finger spars open on downstroke (+d_th toward tail), fold back on upstroke (-d_th)
        for k, (fan_deg, fold_deg) in enumerate(((17.0, 26.0), (12.0, 18.0), (6.0, 9.0))):
            d_th = fan_deg * fan - fold_deg * fold
            dz = -sx * math.radians(d_th)
            D.fingers[side][k].rotation_euler = Euler((0.0, 0.0, dz), "XYZ")

        # Sync 6-bone armature pose bones (rest axes aligned to body XYZ -> exact 1:1 Euler copy)
        pb = D.wing_arm[side].pose.bones
        pb["body"].rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
        pb["wing"].rotation_euler = D.wing[side].rotation_euler.copy()
        pb["tip"].rotation_euler = D.tip[side].rotation_euler.copy()
        for k in range(3):
            pb[f"f{k}"].rotation_euler = D.fingers[side][k].rotation_euler.copy()
