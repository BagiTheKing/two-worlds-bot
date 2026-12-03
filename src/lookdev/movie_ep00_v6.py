"""The movie, chapter 0, v6: the creator's rebuild of 2026-12-02 (story/movie/ep00_blueprint_2026-12-02.md, the build
in story/movie/ep00_v6_shots.md), on the v6 chapter sound (movie/ep00_v6).

v5's sets are kept (movie_ep00.py builds them: the finale's egg, the bridge and its stub, the sign, the meadow) and
everything on them is re-staged:
  - the light: FINALE 2/5's twilight. One world-shader gradient for sky and abyss (no void floor plane, no horizon
    line), a fog volume in the abyss, a low golden sun; darkening into a magenta uplight from below at the hang;
  - no birds (they were the black sticks by the sun), no Null: a storm of black voxel debris and magenta lightning
    rises out of the abyss, two huge shoulders inside it, one 6-frame flicker of magenta static where a face would be,
    and a shockwave that rips up to the pier;
  - living intros, the erasure on the REALITY meter's drops (the HUD and the deletion sounds land together), a chase
    that never holds on empty sky, the bridge gag acted, the pickaxe dropped into the chasm, a real hang (Steve's
    left hand on the pier, his right hand round the Noob's left wrist, the Noob swinging under him), a fall that
    peels off the wall and flails;
  - the meadow: a magenta sky rift over the trees (open and shut in 35 frames), the Noob tumbling out through petals,
    landing (squash, rebound, a puff of petals), getting up; Steve far off at the left third, freezing mid-stride;
    the matte Noob head; no vignette anywhere.

Everything is a function of time, so any frame renders on its own (shards).

    python src/lookdev/movie_ep00_v6.py TIMELINE VOICE TEX ASSETS OUT [--shard k/n] [--res 1080] [--samples 32]
        [--times 0.5,3.6] [--list]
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
import movie_ep00 as M                                               # noqa: E402
import ep10_p6_fall as P6                                            # noqa: E402
from ep10_entrance import FPS, lerp, ss                              # noqa: E402

B = M.B                                   # the v6 timeline's beats (shared with v5's builders)
G = 9.81
# v5's builders read these names; on v6's clock they are these beats
ALIAS = {"erasure": "s4a", "erasure_b": "s4d", "bridge_delete": "s6a", "fall": "s6_pick", "grab": "s6_grab",
         "forest": "s9a", "forest_end": "s9c", "null_rise": "s7a", "null_hand": "shockwave", "freeze": "freeze"}
LOOK = {}                                 # per frame, for the finish (glitch tear, flash)


def b(name, i=0):
    return B[name][i]


def lin(c):
    return tuple(((v / 255 + 0.055) / 1.055) ** 2.4 for v in c) + (1.0,)


def hexc(h):
    h = h.lstrip("#")
    return lin(tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)))


def hexmix(a, c, u):
    return tuple(lerp(x, y, u) for x, y in zip(a, c))


# ------------------------------------------------------------------ the clock
SHOTS = [("both", "s1"), ("mine", "s2a"), ("his", "s2b"), ("seam", "s3a"), ("sky", "s3b"), ("erase_wide", "s4a"),
         ("obby", "s4b"), ("shout", "steve_run"), ("runs", "noob_running"), ("side", "s5a"), ("sign", "noob_bridge"),
         ("two", ("noob_bridge", 0.85)), ("drop", "s6a"), ("below", "noob_respawn"), ("faces", ("steve_no", -0.16)),
         ("reveal", "s7a"), ("storm", "null_1"), ("ledge", "ledge_gone"), ("plunge", "s8b"), ("black", "black"),
         ("forest", "s9a")]


def shot_bounds():
    return [(n, b(r) if isinstance(r, str) else b(r[0]) + r[1]) for n, r in SHOTS]


def which(t):
    bs = shot_bounds()
    for k, (name, t0) in enumerate(bs):
        t1 = bs[k + 1][1] if k + 1 < len(bs) else 1e9
        if t < t1:
            return name, t0, t1
    return bs[-1][0], bs[-1][1], 1e9


def world_t(t):
    """The world's own clock: it stutters (4 frames) and stops dead on "stopped", and runs again from 4A."""
    f0, f1 = b("freeze"), b("freeze", 1)
    if t < f0:
        return t
    if t < f1:
        k = int((t - f0) * FPS)
        if k < 4:
            return f0 - (2.0 / FPS if k % 2 == 0 else 0.0)
        return f0
    return t - (f1 - f0)


# ------------------------------------------------------------------ the build
def build(tl, tex_dir, assets, res, samples):
    for k, v in ALIAS.items():
        if v in B:
            B[k] = B[v]
    E = M.build(tl, tex_dir, assets, res, samples)
    sc = E.sc
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
        sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception as e:                                  # noqa: BLE001
        print("denoise settings:", e)
    sc.cycles.sample_clamp_direct = 10.0
    sc.cycles.sample_clamp_indirect = 3.0
    sc.cycles.volume_step_rate = 4.0
    for root, *_ in E.birds:                                # the birds were the black sticks by the sun
        root.location = (0, 0, -3000)
        root.hide_render = True
        for w in root.children:
            w.hide_render = True
    E.X.root.location = (0, 0, -3000)                       # Null is never seen in this chapter
    for ob in bpy.data.objects:
        if ob.type == "LIGHT":
            ob.visible_camera = False
    _twilight(E)
    _fog(E)
    _head_fix(E.N)
    _particles(E)
    _erase_plan6(E)
    _pick_free(E)
    _storm(E)
    _splinters(E)
    _depth_cubes(E)
    # where the pickaxe is the instant it slips: taken here, outside the render's frame handler (inside it the
    # rig's pose isn't evaluated yet, and the loose copy started far from his hand)
    had = hasattr(E, "mouth")
    E.mouth = getattr(E, "mouth", {})
    _hold_pose_at(E, b("s6_pick"))
    E.pick_m0 = E.S.holder.matrix_world @ E.pick.matrix_world   # his rig is instanced by the holder: in world space
    if not had:
        del E.mouth
    return E


def _twilight(E):
    """FINALE 2/5's twilight: the sky and the abyss one gradient on the world's own direction (the blueprint's ramp),
    the void's floor plane gone (it drew the hard horizon line), a low golden sun."""
    from world import set_sun
    I = E.I
    I.void.hide_render = True
    nt = I.world.node_tree
    ramp = I.W.sky_ramp
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1.0
    mr.inputs["From Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    cr = ramp.color_ramp
    cr.interpolation = "B_SPLINE"
    while len(cr.elements) > 2:
        cr.elements.remove(cr.elements[-1])
    E.ramp_day = [(0.0, "#2B104A"), (0.42, "#5E2A84"), (0.48, "#C98FB8"), (0.54, "#F5B895"), (0.60, "#3A66B8"),
                  (1.0, "#1B2D6B")]
    E.ramp_dark = [(0.0, "#1A0626"), (0.42, "#4A1460"), (0.48, "#8A3A86"), (0.54, "#B0507E"), (0.60, "#2A2460"),
                   (1.0, "#0E0A2A")]
    cr.elements[0].position, cr.elements[1].position = 0.0, 1.0
    for pos, _ in E.ramp_day[1:-1]:
        cr.elements.new(pos)
    E.ramp = cr
    I.W.sky_pow.inputs[1].default_value = 14.0
    I.W.sky_glow.inputs["B"].default_value = lin((255, 200, 150))
    set_sun(I.W, SUN_AZ, SUN_EL, energy=3.2, color=(1.0, 0.7, 0.48))
    I.sun = I.W.sun
    E.to_sun = Vector(I.W.to_sun)
    for ob in E.sunq:                                       # the square sun: low, warm
        d = 1500.0 if ob.name == "sun_disc" else 1520.0
        ob.location = E.to_sun * d
        ob.rotation_quaternion = (-E.to_sun).to_track_quat("Z", "Y")
        em = next(n for n in ob.data.materials[0].node_tree.nodes if n.type == "EMISSION")
        em.inputs["Color"].default_value = (1.0, 0.86, 0.62, 1) if ob.name == "sun_disc" else (1.0, 0.72, 0.5, 1)
    I.W.sky_lit.inputs["Color"].default_value = lin((196, 168, 226))
    I.W.sky_lit.inputs["Strength"].default_value = 0.55


SUN_AZ, SUN_EL = -10.0, 12.0              # low in the north, behind the islands from the opening's camera


def set_light(E, dk):
    """dk 0 = the twilight, 1 = the darkening (the magenta uplight from below)."""
    for el, (pos, a), (_, c) in zip(sorted(E.ramp.elements, key=lambda e: e.position), E.ramp_day, E.ramp_dark):
        el.position = pos
        el.color = hexmix(hexc(a), hexc(c), dk)
    I = E.I
    I.W.sun.data.energy = lerp(3.2, 0.45, dk)
    I.W.sky_lit.inputs["Strength"].default_value = lerp(0.55, 0.32, dk)
    I.W.sky_lit.inputs["Color"].default_value = hexmix(lin((196, 168, 226)), lin((170, 110, 210)), dk)
    I.W.sky_glow.inputs["B"].default_value = hexmix(lin((255, 200, 150)), lin((150, 90, 140)), dk)
    E.sc.view_settings.exposure = lerp(-0.1, -0.75, dk)
    E.dark_light.data.energy = 9000.0 * dk
    for ob in E.sunq:
        ob.hide_render = dk > 0.6


def _fog(E):
    """The abyss fog (the blueprint: density 0.006, #6E3FA3, anisotropy 0.25), under the islands' tops."""
    top = E.deck - 3.0
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(E.XE - 10.0, E.Y0, (top - 240.0) / 2))
    v = bpy.context.active_object
    v.name = "abyss_fog"
    v.scale = (420, 420, top + 240.0)
    m = bpy.data.materials.new("abyss_fog")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = hexc("#6E3FA3")
    pv.inputs["Anisotropy"].default_value = 0.25
    # no edge: the density fades out over the top 14 m (a flat top read as a hard line from above)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sz.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value = top - 14.0
    mr.inputs["From Max"].default_value = top
    mr.inputs["To Min"].default_value = 0.006
    mr.inputs["To Max"].default_value = 0.0
    nt.links.new(sz.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], pv.inputs["Density"])
    nt.links.new(pv.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    v.data.materials.append(m)
    v.visible_shadow = False
    E.fog = v


def _head_fix(N):
    """The matte Noob head (as in the finale chapters): smooth, roughness 0.6, specular 0.25, no coat."""
    from movie_finale2 import noob_skin
    noob_skin(N)
    for sl in N.head_mesh.material_slots:
        m = sl.material
        bs = m.node_tree.nodes.get("Principled BSDF") if m and m.node_tree else None
        if bs is None:
            continue
        bs.inputs["Roughness"].default_value = 0.6
        bs.inputs["Specular IOR Level"].default_value = 0.25
        if "Coat Weight" in bs.inputs:
            bs.inputs["Coat Weight"].default_value = 0.0
    flat = (0.807, 0.527, 0.021)                            # one smooth matte yellow (no skin-pixel squares)
    srgb = [1.055 * c ** (1 / 2.4) - 0.055 for c in flat]
    img = bpy.data.images.get("noob_skin_flat") or bpy.data.images.new("noob_skin_flat", 8, 8)
    img.pixels = [v for _ in range(64) for v in (*srgb, 1.0)]
    for sl in N.head_mesh.material_slots:
        m = sl.material
        bs = m.node_tree.nodes.get("Principled BSDF") if m and m.node_tree else None
        if bs is None:
            continue
        for ln in list(bs.inputs["Base Color"].links):
            m.node_tree.links.remove(ln)
        bs.inputs["Base Color"].default_value = (*flat, 1)
    for sl in N.face.material_slots:
        m = sl.material
        if not m or not m.node_tree:
            continue
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image is not None and n.image.name.startswith("noob_skin"):
                n.image = img
            if n.type == "BSDF_GLOSSY":
                n.inputs["Color"].default_value = (0.13, 0.125, 0.15, 1)
                n.inputs["Roughness"].default_value = 0.08
    if not any(md.type == "SUBSURF" for md in N.head_mesh.modifiers):
        md = N.head_mesh.modifiers.new("smooth_head", "SUBSURF")
        md.levels, md.render_levels = 1, 2
        wn = [x for x in N.head_mesh.modifiers if x.type == "WEIGHTED_NORMAL"]
        if wn:                                              # the weighted normals after the subdivision
            try:
                with bpy.context.temp_override(object=N.head_mesh):
                    bpy.ops.object.modifier_move_to_index(modifier=wn[0].name, index=len(N.head_mesh.modifiers) - 1)
            except Exception as e:                          # noqa: BLE001
                print("modifier order:", e)


def _particles(E):
    """Drifting leaves and warm specks in the sky shot (they lock mid-air on "stopped"); dust motes along the seam
    where his purple part meets the oak planks."""
    from world import add_particles
    rnd = random.Random(17)
    T = E.textures
    c = E.steve_home
    E.leaves = add_particles(E.sc, T, (c.x - 9, c.x + 4, c.y - 12, c.y + 2, c.z + 0.6, c.z + 7.0), rnd,
                             leaves=60, petals=0, specks=40)
    s = Vector((E.rb_near, E.Y0 + 0.5, E.deck))
    E.motes = add_particles(E.sc, T, (s.x - 3.0, s.x + 3.0, s.y - 1.6, s.y + 1.6, s.z - 0.2, s.z + 2.2), rnd,
                            leaves=0, petals=0, specks=90)
    for ob in E.leaves + E.motes:
        ob["home"] = tuple(ob.location)


# ------------------------------------------------------------------ the erasure, on the meter's drops
def _erase_plan6(E):
    """Every obby part, his rainbow and the bridge's planks go on a drop of the REALITY meter (fx_times.meter), so
    the HUD, the deletion sounds and the picture land together: 4A sweeps the far side, 4B the middle (and the
    other players), 4D and 5A eat what the Noob has just run past (never the ground under him), 6A the planks."""
    drops = sorted(E.tl.get("fx_times", {}).get("meter", []))
    rng = random.Random(4)
    E.erase, E.hold = {}, {}
    w4a = [d for d in drops if b("s4a") <= d < b("s4b")]
    w4b = [d for d in drops if b("s4b") <= d < b("steve_run")]
    w4d = [d for d in drops if b("noob_running") <= d < b("s5a")]
    w5a = [d for d in drops if b("s5a") <= d < b("s5a", 1) + 0.2]
    w6 = [d for d in drops if d >= b("s6a") - 0.1]
    obby = [(ob, p) for ob, p in zip(E.objs, E.plan.parts) if p["kind"] != "bridge"]
    obby.sort(key=lambda op: op[1]["at"][0])
    n = len(obby)
    far, mid, near = obby[: int(n * 0.45)], obby[int(n * 0.45): int(n * 0.6)], obby[int(n * 0.6):]

    def spread(items, ticks):
        for k, (ob, p) in enumerate(items):
            E.erase[ob.name] = ticks[min(len(ticks) - 1, int(k * len(ticks) / max(1, len(items))))] + rng.uniform(0, 0.04)

    spread(far, w4a)
    spread(mid, w4b)
    keys = noob_keys(E)
    samples = [(keys[0][0] + 0.02 * i, _track(keys, keys[0][0] + 0.02 * i)[0])
               for i in range(int((keys[-1][0] - keys[0][0]) / 0.02) + 1)]
    late = w4d + w5a

    def after(tt):
        return next((d for d in late if d >= tt), late[-1])

    rest = []
    for ob, p in near:
        at = Vector(p["at"])
        passed = next((tt for tt, q in samples if q.x >= at.x + 1.2), None)
        if passed is not None and abs(at.y - E.y_n) < 6.0:
            E.erase[ob.name] = after(passed + 0.25) + rng.uniform(0, 0.03)       # just behind his heels
        else:
            rest.append((ob, p))
    spread(rest, late)
    for p in E.rainbow:                                    # his rainbow: behind the two of them as they run off it
        passed = next((tt for tt, q in samples if q.x >= p.c0.x + 1.4), keys[-1][0])
        E.erase[p.ob.name] = after(passed + 0.2)
    # the oak planks: far to near on 6A's three drops; under their feet on the last
    w6 = (w6 + [b("s6a") + 0.3] * 3)[:3]
    for p in E.pieces:
        k = 0 if p.x <= -1 else (1 if p.x <= 1 else 2)
        tt = w6[k] + rng.uniform(0, 0.03)
        for o in [p.ob] + [o for o, _ in p.extra]:
            E.erase[o.name] = tt
            E.hold[o.name] = 0.12
    E.fall_t = w6[2] + 0.12                                 # the planks under them are gone: they drop
    E.stub_gone = b("ledge_gone") + 0.1
    # the other players glitch out in 4B
    E.avatar_gone = [w4b[min(len(w4b) - 1, k * 3 + 1)] if w4b else b("s4b") + 0.3 * k for k in range(len(E.avatars))]


def _erase_state(E, ob, t):
    te = E.erase.get(ob.name)
    if te is None:
        M._swap(ob, None)
        return
    if t >= te + E.hold.get(ob.name, 0.22):
        ob.hide_render = True
        M._swap(ob, None)
    elif t >= te:
        ob.hide_render = False
        M._swap(ob, E.checker)
    else:
        M._swap(ob, None)


# ------------------------------------------------------------------ the pickaxe, the storm, the splinters
def _pick_free(E):
    """A loose copy of the pickaxe: it takes over from the held one the moment it slips (26.65) and falls."""
    pk = E.pick
    free = pk.copy()
    free.data = pk.data
    free.parent = None
    free.constraints.clear() if hasattr(free, "constraints") else None
    E.sc.collection.objects.link(free)
    free.name = "pick_free"
    free.location = (0, 0, -3000)
    E.pick_free = free
    E.pick_m0 = None


def _mat_emit(name, col, strength, base=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = base or (0.01, 0.006, 0.014, 1)
    bs.inputs["Roughness"].default_value = 0.55
    bs.inputs["Emission Color"].default_value = col
    bs.inputs["Emission Strength"].default_value = strength
    return m


def _storm(E):
    """What rises out of the abyss (never Null's face or body): a tornado of black voxel debris and dark cloud
    blocks round a towering dark silhouette (two shoulders, a head), magenta lightning, a face-flicker plate (magenta
    static and white glare, 6 frames), a shockwave ring."""
    rng = random.Random(23)
    E.storm_c = Vector((E.XE - 24.0, E.Y0 - 2.0, E.deck))
    col = bpy.data.collections.new("storm")
    E.sc.collection.children.link(col)

    def add(ob):
        for c_ in ob.users_collection:
            c_.objects.unlink(ob)
        col.objects.link(ob)
        return ob

    black = _mat_emit("storm_black", (0.6, 0.05, 0.5, 1), 0.04, (0.004, 0.002, 0.006, 1))
    cloud = _mat_emit("storm_cloud", (0.35, 0.06, 0.4, 1), 0.12, (0.03, 0.012, 0.045, 1))
    lit = _mat_emit("storm_lit", (1.0, 0.1, 0.8, 1), 6.0)
    E.storm_bits = []
    for k in range(420):
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = add(bpy.context.active_object)
        ob.name = f"storm_bit_{k}"
        big = k % 7 == 0
        s = rng.uniform(1.6, 3.6) if big else rng.uniform(0.25, 0.9)
        ob.scale = (s, s, s)
        ob.data.materials.append(cloud if big else (lit if k % 23 == 5 else black))
        ob.visible_shadow = False
        h = rng.uniform(-55.0, 18.0)                         # height from the deck
        E.storm_bits.append((ob, h, rng.uniform(0, 2 * math.pi), rng.uniform(0.75, 1.25), rng.uniform(-0.4, 0.4),
                             Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))))
    # the silhouette: near-black slabs, only ever glimpsed through the debris
    sil = _mat_emit("storm_sil", (0.4, 0.02, 0.3, 1), 0.02, (0.002, 0.001, 0.003, 1))
    # not solid slabs (they read as a plain block figure): a swarm of dark voxel chunks that only *forms* the shape -
    # torso, two shoulders, a neck, a head - with gaps the backlight comes through, each chunk drifting
    E.sil = []
    srng = random.Random(41)
    mesh = None
    for part, loc, sc_, n in (("torso", (0, 0, -6.0), (9.0, 4.0, 14.0), 240), ("sh_l", (-6.5, 0, 0.8), (6.0, 4.4, 4.0), 80),
                              ("sh_r", (6.5, 0, 0.8), (6.0, 4.4, 4.0), 80), ("neck", (0, 0, 3.0), (2.6, 2.6, 2.0), 14),
                              ("head", (0, 0, 6.5), (5.2, 5.2, 5.2), 90)):
        for k in range(n):
            if mesh is None:
                bpy.ops.mesh.primitive_cube_add(size=1)
                ob = add(bpy.context.active_object)
                ob.data.materials.append(sil)
                mesh = ob.data
            else:
                ob = bpy.data.objects.new("x", mesh)
                col.objects.link(ob)
            ob.name = f"sil_{part}_{k}"
            q = [srng.uniform(-0.5, 0.5) for _ in range(3)]
            ax = srng.randrange(3)                                    # biased to the surface: the outline reads
            q[ax] = math.copysign(srng.uniform(0.32, 0.5), q[ax])
            s_ = srng.uniform(0.9, 2.0)
            ob.scale = (s_, s_, s_)
            ob.rotation_euler = (srng.uniform(-0.4, 0.4), srng.uniform(-0.4, 0.4), srng.uniform(-0.4, 0.4))
            ob.visible_shadow = False
            ob["ph"] = srng.uniform(0, 2 * math.pi)
            E.sil.append((ob, Vector(loc) + Vector((q[0] * sc_[0], q[1] * sc_[1], q[2] * sc_[2]))))
    # the face flicker: magenta static and a white glare on a plate over the head (6 frames)
    fm = bpy.data.materials.new("storm_face")
    fm.use_nodes = True
    nt = fm.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 22.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "4D"
    nt.links.new(mp.outputs[0], wn.inputs["Vector"])
    E.face_seed = wn.inputs["W"]
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.9, 0.0, 0.75, 1)
    cr.color_ramp.elements[1].color = (1.0, 0.95, 1.0, 1)
    nt.links.new(wn.outputs["Value"], cr.inputs["Fac"])
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Location"].default_value = (-0.5, -0.5, 0)
    mp2.inputs["Scale"].default_value = (2.0, 2.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp2.inputs["Vector"])
    # (UV 0..1 -> -1..1 round the plate's middle)
    nt.links.new(mp2.outputs[0], gr.inputs["Vector"])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(cr.outputs["Color"], em.inputs["Color"])
    E.face_power = em.inputs["Strength"]
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(gr.outputs["Fac"], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=1)
    E.face_plate = add(bpy.context.active_object)
    E.face_plate.name = "storm_face"
    E.face_plate.data.materials.append(fm)
    E.face_plate.visible_shadow = False
    # lightning: jagged chains of thin glowing boxes
    E.bolts = []
    bolt_m = _mat_emit("storm_bolt", (1.0, 0.25, 0.95, 1), 40.0, (1, 0.5, 1, 1))
    for k in range(9):
        segs = []
        p = Vector((rng.uniform(-9, 9), rng.uniform(-5, 5), rng.uniform(-20, 14)))
        for j in range(7):
            q = p + Vector((rng.uniform(-2.2, 2.2), rng.uniform(-1.2, 1.2), -rng.uniform(1.4, 3.2)))
            bpy.ops.mesh.primitive_cube_add(size=1)
            ob = add(bpy.context.active_object)
            ob.name = f"bolt_{k}_{j}"
            d = q - p
            ob.scale = (0.09, 0.09, d.length)
            ob.rotation_mode = "QUATERNION"
            ob.rotation_quaternion = d.to_track_quat("Z", "Y")
            ob.data.materials.append(bolt_m)
            ob.visible_shadow = False
            segs.append((ob, (p + q) / 2))
            p = q
        E.bolts.append(segs)
    rng2 = random.Random(31)
    E.bolt_times = sorted(b("s7a") + rng2.uniform(0, b("shockwave", 1) - b("s7a")) for _ in range(26))
    L_ = bpy.data.objects.new("storm_light", bpy.data.lights.new("storm_light", "POINT"))
    E.sc.collection.objects.link(L_)
    L_.data.color = (1.0, 0.2, 0.8)
    L_.data.shadow_soft_size = 6.0
    L_.data.energy = 0.0
    L_.visible_camera = False
    E.storm_light = L_
    # the shockwave: a glowing ring rising to the pier
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.08, major_segments=64, minor_segments=8)
    E.ring = add(bpy.context.active_object)
    E.ring.name = "shock_ring"
    E.ring.data.materials.append(_mat_emit("shock_ring", (1.0, 0.55, 1.0, 1), 25.0, (1, 0.6, 1, 1)))
    E.ring.visible_shadow = False
    # the churning cloud round it (black and magenta, never clear): a noisy volume the silhouette stands inside
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1.0, depth=1.0)
    cl = add(bpy.context.active_object)
    cl.name = "storm_cloud_vol"
    cl.scale = (17.0, 13.0, 64.0)
    cm = bpy.data.materials.new("storm_cloud_vol")
    cm.use_nodes = True
    nt = cm.node_tree
    for n_ in list(nt.nodes):
        if n_.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n_)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 4.0
    nz.inputs["Roughness"].default_value = 0.6
    mp = nt.nodes.new("ShaderNodeMapping")                  # object space (-1..1) to metres x 0.1: ~10 m clumps
    mp.inputs["Scale"].default_value = (1.7, 1.3, 6.4)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.47
    mr.inputs["From Max"].default_value = 0.62
    mr.inputs["To Min"].default_value = 0.0
    mr.inputs["To Max"].default_value = 0.16
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (0.07, 0.015, 0.09, 1)              # dark smoke: it hides, it doesn't glow
    pv.inputs["Absorption Color"].default_value = (0.0, 0.0, 0.0, 1)
    pv.inputs["Anisotropy"].default_value = 0.5
    nt.links.new(mr.outputs[0], pv.inputs["Density"])
    nt.links.new(pv.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    cl.data.materials.append(cm)
    cl.visible_shadow = False
    cl.location = (0, 0, -3000)
    E.storm_cloud = cl
    E.cloud_w = nz.inputs["W"]
    E.storm_col = col


def _splinters(E):
    """The pier's top planks breaking off (8A) and the broken planks that spin past them in the fall (8B)."""
    pl = next((m for m in bpy.data.materials if "plank" in m.name), None)
    rng = random.Random(41)
    E.splinters = []
    for k in range(14):
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"splinter_{k}"
        long = k < 8
        ob.scale = (rng.uniform(0.7, 1.0), 0.22, 0.12) if long else (rng.uniform(0.2, 0.4), 0.14, 0.1)
        if pl:
            ob.data.materials.append(pl)
        ob.location = (0, 0, -3000)
        E.splinters.append((ob, Vector((rng.uniform(-3.2, -0.8), rng.uniform(-2.6, 2.6), rng.uniform(-1.0, 3.5))),
                            Vector((rng.uniform(-6, 6), rng.uniform(-6, 6), rng.uniform(-6, 6))), rng.uniform(0, 1)))


def _depth_cubes(E):
    """8B's depth: dark voxel blocks hanging in the violet below them (as v5's fall), still in the world, so they
    rise past the falling pair and the drop reads as depth, not a flat screen."""
    m = bpy.data.materials.new("depth_cube")
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.035, 0.02, 0.05, 1)
    bs.inputs["Roughness"].default_value = 0.8
    rng = random.Random(57)
    E.depth_cubes = []
    for k in range(26):
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.active_object
        ob.name = f"depth_cube_{k}"
        s = rng.uniform(0.5, 1.5)
        ob.scale = (s, s, s)
        ob.data.materials.append(m)
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(2.6, 9.0)
        home = Vector((WALL - 2.0 + r * math.cos(a), E.y_s + r * math.sin(a), E.deck - rng.uniform(6.0, 60.0)))
        rot = Vector((rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3)))
        ob.location = (0, 0, -3000)
        E.depth_cubes.append((ob, home, rot))


# ------------------------------------------------------------------ the paths
def _track(keys, t):
    return M._track(keys, t)


def noob_keys(E):
    """Off his plate (a hop), along his lane across the obby, over his rainbow onto the oak planks, to the sign."""
    a = E.noob_home
    off = Vector((a.x + 1.2, E.y_n, E.deck))
    lane_end = Vector((-2.0, E.y_n, E.deck))
    stop = Vector((E.x_meet_n, E.y_n, E.deck))
    return [(17.25, a), (17.6, off), (b("s5a"), lane_end), (b("noob_bridge") - 0.05, stop)]


def steve_keys(E):
    """From his tree to the bridge's end (4A, as the world starts going), out along the planks to the Noob
    (unseen, during 4D), back with him to the sign."""
    a = E.steve_home
    edge = Vector((E.XE + 0.45, E.y_s + 0.3, E.deck))
    out = Vector((1.4, E.y_s, E.deck))                       # onto the planks, to meet him (never onto the obby)
    stop = Vector((E.x_meet_s, E.y_s, E.deck))
    return [(13.4, a), (14.6, edge), (20.95, edge), (21.7, out), (21.95, out), (b("noob_bridge") - 0.1, stop)]


def noob_track(E, t):
    keys = noob_keys(E)
    p, moving = _track(keys, t)
    ha, hb = keys[0][0], keys[1][0]
    if ha < t < hb:                                         # off his plate: a hop down
        u = (t - ha) / (hb - ha)
        p.z = lerp(E.noob_home.z, E.deck, u) + 0.5 * math.sin(math.pi * u)
    return p, (t - ha) * 2.4 * 2 * math.pi, moving


def steve_track(E, t):
    p, moving = _track(steve_keys(E), t)
    if p.x > E.XE + 0.2:
        p.z = E.I.height(p.x, p.y) or E.deck
    return p, (t - 13.4) * 2.6 * 2 * math.pi, moving


def run_cycle(ph, k=1.0, steve=True):
    """The run: torso 15 degrees forward, elbows bent, arms pumping."""
    sw = math.sin(ph)
    if steve:
        return {"chest_lean": 15 * k, "chest_twist": 9 * sw * k, "head_nod": -8, "hips_drop": 0.14 * k,
                "arm_sl": {"fwd": -55 * sw * k, "elbow": 90 * k, "out": 8}, "arm_sr": {"fwd": 55 * sw * k, "elbow": 90 * k, "out": 8},
                "foot_sl": {"y": -0.5 * sw * k, "z": max(0.0, 0.45 * math.sin(ph + 1.2)) * k},
                "foot_sr": {"y": 0.5 * sw * k, "z": max(0.0, 0.45 * math.sin(ph + 1.2 + math.pi)) * k}}
    return {"chest_lean": 15 * k, "chest_twist": 6 * sw * k, "head_nod": -6, "arm_sl": {"fwd": -65 * sw * k, "out": 10},
            "arm_sr": {"fwd": 65 * sw * k, "out": 10}, "leg_sl": {"fwd": 46 * sw * k}, "leg_sr": {"fwd": -46 * sw * k}}


def blink(face, t, at, dur=0.12):
    if at <= t < at + dur:
        face["both_open"] = 0.08
    return face


def yaw_to(a, c):
    d = c - a
    return math.degrees(math.atan2(d.x, -d.y))


# ------------------------------------------------------------------ per frame
def apply(E, t):
    from stage import place_null_lights
    name, t0, t1 = which(t)
    LOOK.clear()
    LOOK["shot"] = name
    tw = world_t(t)
    dk = ss(b("darken"), b("darken", 1), t)
    set_light(E, dk)
    if name in ("reveal", "storm"):                              # as bright as the original's Null scene
        E.sc.view_settings.exposure += 0.6
    if name == "plunge":                                         # the fall as bright as v5's
        E.sc.view_settings.exposure += 1.0
    E.X.root.location = (0, 0, -3000)
    place_null_lights(E.X, fade=0.0)
    # the world's pieces
    for ob in E.objs:
        ob.hide_render = ob.name in E.hidden0
        if ob.name not in E.hidden0:
            _erase_state(E, ob, tw)
    for p in E.pieces + E.rainbow:
        p.place(-100.0)
        # the oak planks go on the meter's own clock (the real one, as the fall): under them first, then they drop
        te = t if p in E.pieces else tw
        _erase_state(E, p.ob, te)
        for o, _ in p.extra:
            _erase_state(E, o, te)
        if p.ob.name in E.under_rb:
            p.ob.hide_render = True
    gone = t >= E.stub_gone
    flash = E.stub_gone - 0.1 <= t < E.stub_gone
    E.stub.hide_render = gone
    M._swap(E.stub, E.checker if flash else None)
    for o in E.sign:
        o.hide_render = gone
    # the leaves and motes drift (and lock with the world)
    for ob in E.leaves + E.motes:
        h = Vector(ob["home"])
        ob.location = h + Vector((0.35 * tw, 0.12 * math.sin(tw * 0.7), -0.08 * tw + 0.1 * math.sin(tw * 1.3)))
        ob.hide_render = name not in (("sky",) if ob in E.leaves else ("seam",))
    # the void's cells (Null's) never; its dark blocks only from the bridge on, never in the fall
    for ob, c, v, wv in E.cells:
        ob.location = c + v * t
        ob.rotation_euler = tuple(wv * t)
        ob.hide_render = (not ob.name.startswith("void_block")) or t < b("s6a") or name in ("ledge", "plunge", "storm")
    cast(E, t, tw, name)
    storm(E, t, name)
    splinters(E, t, name)
    avatars(E, t, tw, name)
    camera(E, t, name, t0, t1)
    cl = E.cam.location                                          # no debris block right on the lens
    for ob, *_ in E.storm_bits:
        if (Vector(ob.location) - cl).length < 4.0:
            ob.location = (0, 0, -3000)
    for ob, home, rot in E.depth_cubes:                          # 8B: the dark blocks in the violet depth
        on = name == "plunge" and (home - cl).length > 4.0
        ob.location = home if on else Vector((0, 0, -3000))
        ob.rotation_euler = tuple(rot + Vector((0.3, 0.2, 0.1)) * t)
    for ob, *_ in E.splinters:                                   # a plank spinning past, never across the lens
        if (Vector(ob.location) - cl).length < 1.2:
            ob.location = (0, 0, -3000)
    LOOK["shot"] = name


def avatars(E, t, tw, shot):
    far = Vector((0, 0, -900))
    course = E.course
    for k, A in enumerate(E.avatars):
        gone = E.avatar_gone[k]
        if shot not in ("obby", "erase_wide", "both") or len(course) < 2 or t >= gone + 0.18:
            A.root.location = far
            continue
        ph = tw * 1.6 + k * 0.7
        i = int(math.floor(ph)) % (len(course) - 1)
        u = ph - math.floor(ph)
        a, c = course[i], course[i + 1]
        p = a.lerp(c, u)
        p.z = lerp(a.z, c.z, u) + 1.6 * math.sin(math.pi * u)
        pz = {"arm_sl": {"out": 120, "fwd": 30}, "arm_sr": {"out": 120, "fwd": 30}, "leg_sl": {"fwd": 25}, "leg_sr": {"fwd": -15}} \
            if 0.1 < u < 0.9 else {"arm_sl": {"fwd": 20}, "arm_sr": {"fwd": -20}}
        M.set_noob(E, p, yaw_to(a, c), pz, {}, t, N=A)
        chk = gone <= t
        for o in [A.root] + list(A.root.children_recursive):
            if o.type == "MESH":
                M._swap(o, E.checker if chk else None)


def cast(E, t, tw, shot):
    from ep09_new import SF, NF
    deck, XE = E.deck, E.XE
    tf = E.fall_t
    # ---------------------------------------------------------------- Steve
    if t < tf:
        steve_up(E, t, tw, shot)
    elif t < b("ledge_gone") + 0.05:
        steve_hang(E, t)
    else:
        fall(E, t, "S")
    # ---------------------------------------------------------------- the Noob
    if t < tf:
        noob_up(E, t, tw, shot)
    elif t < b("ledge_gone") + 0.05:
        noob_hang(E, t)
    else:
        fall(E, t, "N")
    pickaxe(E, t)


def steve_up(E, t, tw, shot):
    from ep09_new import SF
    loc, ph, moving = steve_track(E, t)
    keys = steve_keys(E)
    look_obby = yaw_to(E.steve_home, E.noob_home)
    if moving:
        p = run_cycle(ph)
        d = _track(keys, t + 0.05)[0] - _track(keys, t - 0.05)[0]
        yaw = math.degrees(math.atan2(d.x, -d.y)) if d.length > 1e-4 else -90.0
        face = dict(SF["scared"])
        if keys[3][0] - 0.05 <= t < keys[4][0] + 0.02:        # turning back with the Noob
            yaw = lerp(-90.0, 90.0, ss(keys[3][0], keys[4][0], t))
        if t >= keys[4][0]:
            yaw = 90.0
    elif t < b("s4a"):
        # the narration: under his tree; 2A: the weight shift, the pickaxe up onto his shoulder, a blink; 3B: at the
        # bridge's end? (no: he stays home, a step out, squinting up at the sun)
        s = tw - b("s2a")
        shift = ss(b("s2a") + 0.2, b("s2a") + 0.9, tw)
        shoulder = ss(b("s2a") + 0.35, b("s2a") + 1.1, tw)
        sway = 0.04 * math.sin(tw * 1.6)
        p = {"chest_side": 4 * shift + 1.5 * math.sin(tw * 1.6), "hips_drop": 0.02 + 0.01 * math.sin(tw * 1.6),
             "head_turn": -14 + 10 * shift, "head_nod": -3,
             "foot_sl": {"x": 0.04 * shift, "y": 0.0, "z": 0.0}, "foot_sr": {"x": -0.03 * shift, "y": 0.06, "z": 0.0},
             "arm_sl": {"fwd": 6, "out": 7, "elbow": 14},
             "arm_sr": {"fwd": lerp(8, 18, shoulder), "out": lerp(6, 22, shoulder), "elbow": lerp(20, 118, shoulder),
                        "twist": lerp(0, 40, shoulder)}}
        loc = loc + Vector((sway, 0, 0))
        yaw = look_obby * 0.35 + 8 * shift
        face = dict(SF["neutral"])
        face["both_px"] = -0.25 * shift
        blink(face, tw, b("s2a") + 0.55)
        blink(face, tw, b("s2a") + 1.45)
        if tw >= b("s3b"):
            # 3B: squinting up at the sun (we are behind him, low)
            c = Vector((E.to_sun.x, E.to_sun.y, 0)).normalized()
            yaw = math.degrees(math.atan2(c.x, -c.y))
            p.update({"head_nod": -24, "chest_lean": -5, "head_turn": 0})
            face = dict(SF["amazed"]) if tw < b("freeze") else dict(SF["stunned"])
            face.update({"both_to": 0.25, "both_tm": 0.3, "both_ti": 0.25})
    elif t < keys[0][0]:
        # 4A: the obby going: alarm
        p = {"head_turn": -20, "chest_lean": 6, "arm_sl": {"fwd": 20, "out": 20, "elbow": 30}, "arm_sr": {"fwd": 18, "out": 22, "elbow": 118, "twist": 40}}
        yaw = look_obby * 0.6
        face = dict(SF["scared"])
    elif t < keys[3][0]:
        # 4C: at the bridge's end, leaning out over the chasm, a hand to his mouth, yelling
        yell = ss(b("steve_run") - 0.15, b("steve_run") + 0.1, t)
        p = {"chest_lean": 14 * yell + 4, "head_nod": -8, "head_turn": 0, "chest_side": -3,
             "arm_sl": {"fwd": lerp(20, 128, yell), "out": lerp(18, 38, yell), "elbow": lerp(30, 120, yell)},
             "arm_sr": {"fwd": lerp(40, 25, yell), "out": 30, "elbow": 40},
             "foot_sl": {"y": -0.18, "z": 0.0}, "foot_sr": {"y": 0.12, "z": 0.0}}
        yaw = yaw_to(loc, E.noob_home)
        face = dict(SF["scared"])
    else:
        # 5C: at the sign: he stops dead, his shoulders drop, a slow blink, a sideways glare at the Noob
        a = b("noob_bridge")
        drop = ss(a + 0.05, a + 0.45, t)
        p = {"chest_lean": lerp(14, 3, drop), "hips_drop": 0.03, "head_turn": lerp(0, 16, ss(a + 1.6, a + 2.1, t)),
             "head_nod": 3, "chest_side": 2 * drop,
             "arm_sl": {"fwd": lerp(40, 4, drop), "out": lerp(20, 3, drop), "elbow": lerp(60, 8, drop)},
             "arm_sr": {"fwd": lerp(40, 6, drop), "out": lerp(20, 3, drop), "elbow": lerp(60, 10, drop)}}
        yaw = lerp(90.0, -20.0, ss(a - 0.1, a + 0.4, t))
        face = dict(SF["flat"])
        sb = a + 1.0                                         # the slow blink
        if sb <= t < sb + 0.42:
            face["both_open"] = max(0.06, abs(math.cos(math.pi * (t - sb) / 0.42)))
        face["both_px"] = 0.55 * ss(a + 1.6, a + 1.9, t)       # the glare, sideways at the Noob
        face["both_to"] = -0.5
        face["both_tm"] = -0.45
        if t >= b("s6a"):
            face = dict(SF["scared"])
    M.set_steve(E, loc, yaw, p, face, t)


def noob_up(E, t, tw, shot):
    from ep09_new import NF
    loc, ph, moving = noob_track(E, t)
    keys = noob_keys(E)
    if moving:
        p = run_cycle(ph, steve=False)
        d = _track(keys, t + 0.05)[0] - _track(keys, t - 0.05)[0]
        yaw = math.degrees(math.atan2(d.x, -d.y)) if d.length > 1e-4 else 90.0
        face = dict(NF["shout"]) if b("noob_running") - 0.1 < t < b("noob_running", 1) + 0.1 else dict(NF["scared"])
    elif t < keys[0][0]:
        # on his plate: the dance (it stops dead with the world); 2B: the stiff arm drops, he leans forward and waves
        u = tw * 1.5 * 2 * math.pi
        bounce = 0.55 * 0.5 * abs(math.sin(u))
        loc = loc + Vector((0, 0, 0.18 * bounce))
        p = {"chest_lean": -4, "head_tilt": 8 * math.sin(u), "arm_sl": {"out": 120 + 40 * math.sin(u), "fwd": 20},
             "arm_sr": {"out": 120 - 40 * math.sin(u), "fwd": 20}, "leg_sl": {"fwd": 14 * math.sin(u)}, "leg_sr": {"fwd": -14 * math.sin(u)}}
        yaw = 20.0
        face = dict(NF["happy"])
        if b("s2b") <= tw < b("s3a") + 0.3:
            k = ss(b("s2b"), b("s2b") + 0.35, tw)
            wv = math.sin((tw - b("s2b")) * 2 * math.pi * 2.2)
            p = {"chest_lean": 14 * k, "head_nod": -6 * k, "head_tilt": 6 * wv * k,
                 "arm_sr": {"fwd": lerp(0, 25, k), "out": lerp(90, 150 + 22 * wv, k)},     # the 90-degree arm drops into a wave
                 "arm_sl": {"fwd": lerp(0, 35, k), "out": lerp(8, 60 + 18 * wv, k)},
                 "leg_sl": {"fwd": 6 * k}, "leg_sr": {"fwd": -4 * k}}
            loc = E.noob_home + Vector((0, 0, 0.05 * abs(wv) * k))
            yaw = 8.0
            face = dict(NF["happy"])
            face["m_o"] = 0.35
            face["m_w"] = 2.3
            blink(face, tw, b("s2b") + 0.9)
        if tw >= b("s4a") + 0.3:
            p = {"chest_lean": -6, "head_nod": -14, "head_turn": 20, "arm_sl": {"out": 20}, "arm_sr": {"out": 20}}
            face = dict(NF["confused"])
    else:
        # 5C: 3/4 to the camera, pointing at the sign, delighted (the mouth on the take)
        a = b("noob_bridge")
        pt = ss(a + 0.05, a + 0.4, t)
        bob = math.sin((t - a) * 5.0) * (1 - ss(a + 2.4, a + 2.6, t))
        p = {"chest_lean": 4 + 3 * bob, "head_turn": lerp(0, -28, pt), "head_nod": -4, "head_tilt": 5 * bob,
             "arm_sr": {"fwd": lerp(10, 90, pt), "out": lerp(6, 35, pt)},      # his left: the sign is on his left
             "arm_sl": {"fwd": 12 + 4 * bob, "out": 10}}
        yaw = lerp(90.0, 30.0, ss(a - 0.05, a + 0.35, t))
        face = dict(NF["happy"]) if t < b("s6a") else dict(NF["shock"])
    M.set_noob(E, loc, yaw, p, face, t)


# the hang: Steve's left hand (his rig's "sr") on the pier's top edge, his arm straight up over him under load; his
# right hand ("sl") straight down round the Noob's left wrist (the Noob's "sr"); both turned out to the chasm
YAW_HANG = -72.0
HANG_S = {"chest_lean": -3, "head_nod": -8, "arm_sr": {"fwd": 188, "out": 4, "elbow": 2},
          "arm_sl": {"fwd": 24, "out": 24, "elbow": 3}, "foot_sl": {"y": 0.04, "z": 0.02}, "foot_sr": {"y": -0.1, "z": 0.08}}
HANG_N = {"chest_lean": -4, "head_nod": -10, "head_tilt": -6, "arm_sr": {"fwd": 180, "out": 3},
          "arm_sl": {"fwd": 30, "out": 28}, "leg_sl": {"fwd": 4}, "leg_sr": {"fwd": -4}}
WALL = 3.0                                 # the pier's face (x)
CLEAR = 0.06


def _bbox(objs):
    pts = []
    for o in objs:
        mw = o.matrix_world
        pts += [mw @ Vector(c) for c in o.bound_box]
    return pts


def _steve_meshes(E):
    from pose import ARM
    return [o for o in E.S.rig.all_objects if o.type == "MESH" and not o.hide_render and o is not E.pick]


def _steve_world_pts(E):
    out = []
    for o in _steve_meshes(E):
        mw = E.S.holder.matrix_world @ o.matrix_world if o.parent is None and o.name not in E.S.holder.children_recursive else o.matrix_world
        out += [o.matrix_world @ Vector(c) for c in o.bound_box]
    return out


def _clear_of_wall(pts, below):
    xs = [q.x for q in pts if q.z < below]
    return max(xs) if xs else -1e9


def _rot_about(ob, pivot, axis, ang):
    R = Matrix.Rotation(ang, 4, axis)
    ob.matrix_world = Matrix.Translation(pivot) @ R @ Matrix.Translation(-pivot) @ ob.matrix_world


def steve_hang(E, t):
    """6A's drop and grab, then the dead hang (alive: a tremble in the gripping arm, the jolt of the catch, the
    Noob's weight swinging under his right hand)."""
    from ep09_new import SF
    deck = E.deck
    grip = Vector((WALL - 0.02, E.y_s, deck + 0.06))
    p = json.loads(json.dumps(HANG_S))
    face = dict(SF["scared"])
    tg = b("s6_grab")
    s = t - tg
    trem = 2.5 * math.sin(t * 2 * math.pi * 7.3) * (0.6 + 0.4 * math.sin(t * 2.1))
    p["arm_sr"]["fwd"] += trem
    p["arm_sr"]["out"] += 0.6 * trem
    if t < tg:
        # the planks are gone: he drops, twisting to the pier, his left arm going up for the edge
        u = ss(E.fall_t, tg, t)
        s0 = t - E.fall_t
        p["arm_sr"] = {"fwd": lerp(60, 188, u), "out": 6, "elbow": lerp(40, 4, u)}
        p["arm_sl"] = {"fwd": lerp(40, 20, u), "out": lerp(25, 14, u), "elbow": 30}
        start = Vector((E.x_meet_s, E.y_s, deck - 0.5 * G * s0 * s0))
        M.set_steve(E, start, lerp(-20.0, YAW_HANG, u), p, face, t)
        if u > 0.55:
            bpy.context.view_layer.update()
            h = P6._steve_hand(E.S, "sr")
            k = ss(0.55, 1.0, u)
            E.S.holder.location = Vector(E.S.holder.location) + (grip - h) * k
    else:
        # the catch's jolt (the Noob's weight arrives 0.12 s after his grab), then a slow sag and settle
        jolt = math.exp(-5.0 * max(0.0, s - 0.12)) * math.cos(9.0 * max(0.0, s - 0.12)) if s > 0.12 else 0.0
        p["chest_lean"] = -3 - 7 * jolt
        p["arm_sl"]["fwd"] = 24 + 6 * jolt
        # his legs scrabble for the wall (never standing on anything): knees up, feet pedalling, off the wood
        sc1 = math.sin(t * 2 * math.pi * 1.6)
        sc2 = math.sin(t * 2 * math.pi * 1.6 + 2.2)
        p["foot_sl"] = {"x": 0.0, "y": 0.18 + 0.16 * sc1, "z": 0.22 + 0.16 * max(0.0, sc1)}
        p["foot_sr"] = {"x": 0.0, "y": 0.1 + 0.16 * sc2, "z": 0.3 + 0.16 * max(0.0, sc2)}
        p["chest_side"] = 4 * math.sin(t * 1.3)
        if t >= b("noob_respawn") + 0.6:                    # "...can you respawn": he looks down at the Noob
            k = ss(b("noob_respawn") + 0.6, b("noob_respawn") + 1.0, t)
            p["head_nod"] = lerp(-8, 24, k)
            p["head_turn"] = lerp(0, -10, k)
        if t >= b("steve_no") - 0.2:
            face = dict(SF["flat"])
        if t >= b("look_down"):                             # both look straight down: the glow rising
            k = ss(b("look_down"), b("look_down", 1), t)
            p["head_nod"] = lerp(24, 38, k)
            p["head_turn"] = lerp(-10, 6, k)
            face = dict(SF["scared"])
        if t >= b("steve_what"):
            face = dict(SF["scared"])
            face.update({"m_o": 0.3})
        M.set_steve(E, grip + Vector((0, 0, -2.0)), YAW_HANG, p, face, t, grip=grip, grip_sides=("sr",))
        bpy.context.view_layer.update()
        sw = noob_swing(t) * 0.22                           # his weight pulls Steve's body with the swing
        _rot_about(E.S.holder, grip, "X", sw)
    # keep his body off the pier's face: tilt out about the hand until clear
    bpy.context.view_layer.update()
    for _ in range(6):
        mx = _clear_of_wall(_steve_world_pts(E), deck - 0.15)
        if mx < WALL - CLEAR:
            break
        _rot_about(E.S.holder, grip, "Y", math.radians(3.0))
        bpy.context.view_layer.update()


def noob_swing(t):
    """The Noob's pendulum (radians, parallel to the wall): set going by the catch, slowly dying, kept alive by his
    kicks; L ~1.2 m: omega ~2.9."""
    s = max(0.0, t - b("s6_grab") - 0.12)
    return math.radians(14.0 * math.exp(-0.22 * s) * math.sin(2.9 * s) + 5.0 * math.sin(1.9 * s + 0.6) * min(1.0, s))


def noob_hang(E, t):
    from ep09_new import NF
    deck = E.deck
    p = json.loads(json.dumps(HANG_N))
    face = dict(NF["scared"])
    tc = b("s6_grab") + 0.12
    s = t - tc
    kick = math.sin(t * 2 * math.pi * 0.9) * 0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.7 + 1.0)
    p["leg_sl"] = {"fwd": 10 + 30 * kick, "out": 6}
    p["leg_sr"] = {"fwd": -8 - 26 * math.sin(t * 2 * math.pi * 1.3 + 2.0), "out": 5}
    reach = math.sin(t * 2 * math.pi * 0.7)                 # his free arm grabbing up at Steve's ankle, never held out
    p["arm_sl"] = {"fwd": 120 + 35 * reach, "out": 12 + 10 * math.sin(t * 2 * math.pi * 1.1)}
    p["chest_twist"] = 8 * math.sin(t * 1.7)
    if t < tc:
        # falling past Steve, arms up, his left wrist into Steve's hand
        u = ss(E.fall_t, tc, t)
        s0 = t - E.fall_t
        p["arm_sr"] = {"fwd": lerp(80, 180, u), "out": 4}
        p["arm_sl"] = {"fwd": lerp(80, 60, u), "out": 40}
        free = Vector((E.x_meet_n + 0.6 * u, E.y_n, deck - 0.5 * G * s0 * s0))
        M.set_noob(E, free, lerp(90.0, YAW_HANG, u), p, face, t)
        if u > 0.5:
            bpy.context.view_layer.update()
            at_free = Vector(E.N.root.location)
            _hang_on_wrist(E, t, p, face, 0.0)
            E.N.root.location = at_free.lerp(Vector(E.N.root.location), ss(0.5, 1.0, u))
        return
    if t >= b("noob_respawn") - 0.1:                        # "Steve... can you respawn...?": up at Steve
        k = ss(b("noob_respawn") - 0.1, b("noob_respawn") + 0.3, t)
        p["head_nod"] = lerp(-10, -30, k)
        face = dict(NF["confused"])
    if t >= b("noob_oh") - 0.15:
        face = dict(NF["worried"])
    if t >= b("look_down"):
        k = ss(b("look_down"), b("look_down", 1), t)
        p["head_nod"] = lerp(-30, 32, k)
        face = dict(NF["scared"])
    _hang_on_wrist(E, t, p, face, noob_swing(t))


def _hang_on_wrist(E, t, p, face, swing):
    """The Noob's left hand ("sr") inside Steve's right fist ("sl"), his body under it, swinging about it."""
    bpy.context.view_layer.update()
    h = P6._steve_hand(E.S, "sl")
    M.set_noob(E, h + Vector((0, 0, -2.6)), YAW_HANG, p, face, t)
    bpy.context.view_layer.update()
    top = M._noob_arm_top(E.N, ("sr",))
    E.N.root.location = Vector(E.N.root.location) + (h + Vector((0, 0, -0.1)) - top)
    bpy.context.view_layer.update()
    _rot_about(E.N.root, h, "X", swing)
    bpy.context.view_layer.update()
    for _ in range(8):
        pts = _bbox([o for o in [E.N.root] + list(E.N.root.children_recursive) if o.type == "MESH"])
        if _clear_of_wall(pts, E.deck) < WALL - CLEAR:
            break
        _rot_about(E.N.root, h, "Y", math.radians(3.0))
        bpy.context.view_layer.update()


def pickaxe(E, t):
    """Held until 26.65; then it slips, clips the pier's edge (the two clinks) and drops into the chasm, spinning."""
    tr = b("s6_pick")
    pf = E.pick_free
    if t < tr:
        E.pick.hide_render = False
        pf.location = (0, 0, -3000)
        return
    E.pick.hide_render = True
    if E.pick_m0 is None:                                   # where it was the instant it slipped
        save = getattr(E, "frame_t", None)
        _hold_pose_at(E, tr)
        E.pick_m0 = E.S.holder.matrix_world @ E.pick.matrix_world
    s = t - tr
    m0 = E.pick_m0
    p0 = m0.to_translation()
    # it slips out of his opening hand toward the lens (in front of them both: never hidden behind his own arm)
    # and tumbles past them into the chasm
    v0 = Vector((-0.8, -1.2, 0.4))
    pos = p0 + v0 * s + Vector((0, 0, -0.5 * G * s * s))
    if s > 0.35:                                           # it clips the edge on the way: a kick out from the wall
        s2 = s - 0.35
        pos += Vector((-0.9 * s2, 0, 0.3 * s2))
    rot = m0.to_quaternion() @ Quaternion(Vector((0.3, 1.0, 0.2)).normalized(), 6.0 * s)
    pf.matrix_world = Matrix.Translation(pos) @ rot.to_matrix().to_4x4() @ Matrix.Diagonal(m0.to_scale()).to_4x4()
    pf.hide_render = s > 3.0


def _hold_pose_at(E, tt):
    steve_hang(E, tt) if tt >= E.fall_t else steve_up(E, tt, world_t(tt), which(tt)[0])
    bpy.context.view_layer.update()


def fall(E, t, k):
    """8A: the pier shatters; they peel 1.3 m out from the wall before they drop (never down its face).
    8B: falling into the violet depth, flailing: elbows 45-60 degrees in alternating 6-frame beats, kicks out of
    phase, spines rolling +-15 degrees, tumbling slowly onto their backs (faces up to the camera above)."""
    from ep09_new import SF, NF
    t0 = b("ledge_gone") + 0.05
    s = t - t0
    out = 1.35 * (1 - math.exp(-s / 0.16))
    g = 7.5
    zs = -0.5 * g * max(0.0, s - 0.08) ** 2
    beat = 1.0 if int((t * FPS) // 6) % 2 == 0 else -1.0      # 6 frames each way
    sm = math.sin(t * 2 * math.pi * 2.0)
    tip = ss(0.15, 0.9, s)
    roll = math.radians(15) * math.sin(t * 2.3 + (0.0 if k == "S" else 1.7))
    if k == "S":
        el = 52 + 8 * beat
        p = {"chest_lean": -8, "chest_twist": 15 * math.sin(t * 2.3), "chest_side": 10 * sm, "head_nod": -18,
             "arm_sl": {"fwd": 140 + 22 * beat, "out": 45, "elbow": el}, "arm_sr": {"fwd": 140 - 22 * beat, "out": 40, "elbow": 112 - el},
             "foot_sl": {"y": 0.25 * sm, "z": 0.25 + 0.2 * beat}, "foot_sr": {"y": -0.2 * math.sin(t * 2 * math.pi * 1.4 + 1),
                                                                               "z": 0.2 - 0.15 * beat}}
        base = Vector((WALL - 0.55 - out, E.y_s, E.deck - 2.0 + zs))
        M.set_steve(E, base, YAW_HANG, p, dict(SF["scared"], m_o=0.85), t)
        E.S.holder.rotation_euler = (math.radians(-75) * tip + roll, 0.25 * roll, math.radians(YAW_HANG))
    else:
        p = {"chest_lean": -8, "chest_twist": 14 * math.sin(t * 2.0 + 1.0), "head_nod": -16,
             "arm_sl": {"fwd": 140 - 45 * beat, "out": 40 + 30 * beat}, "arm_sr": {"fwd": 140 + 45 * beat, "out": 40 - 30 * beat},
             "leg_sl": {"fwd": 30 + 35 * sm, "out": 8}, "leg_sr": {"fwd": -10 - 40 * math.sin(t * 2 * math.pi * 1.5), "out": 6}}
        sep = 0.6 * ss(0.0, 0.8, s)                          # his wrist slips out of Steve's hand: they part
        base = Vector((WALL - 0.75 - out * 1.05 - sep, E.y_s + 0.4 + 1.2 * sep, E.deck - 4.2 + zs * 1.03))
        M.set_noob(E, base, YAW_HANG, p, dict(NF["shout"], m_o=1.0, m_w=1.4), t)
        E.N.root.rotation_mode = "XYZ"
        E.N.root.rotation_euler = (math.radians(-72) * tip - roll, -0.25 * roll, E.N.root.rotation_euler[2])


def splinters(E, t, shot):
    t0 = b("ledge_gone")
    for k, (ob, v, w, ph) in enumerate(E.splinters):
        if t < t0 or shot not in ("ledge", "plunge"):
            ob.location = (0, 0, -3000)
            continue
        s = t - t0
        if shot == "ledge":                                 # bursting off the pier's top, out over the chasm
            c = Vector((WALL + 0.3, E.y_s + 0.3 * (k % 3 - 1), E.deck))
            pos = c + v * s + Vector((0, 0, -0.5 * G * s * s))
        else:                                               # thrown down past them, spinning (well clear of them)
            sx = t - b("s8b")
            side = Vector((math.cos(k * 2.4), math.sin(k * 2.4), 0)) * (1.8 + 0.25 * (k % 4))
            ref = Vector((WALL - 1.9, E.y_s + 0.2, E.deck - 2.0 - 0.5 * 7.5 * max(0.0, t - b("ledge_gone") - 0.13) ** 2))
            pos = ref + side + Vector((0, 0, 4.0 + 1.2 * ph - 4.5 * sx - 2.0 * sx * sx))
        ob.location = pos
        ob.rotation_euler = tuple(w * s)


def storm(E, t, shot):
    """It rises out of the fog (7A), towers over the chasm (7B), its lightning, the face flicker, the shockwave."""
    vis = t >= b("s7a") - 0.2 and shot in ("reveal", "storm", "ledge", "plunge", "faces")
    rise = ss(b("s7a"), b("null_1") + 0.6, t)
    c = E.storm_c + Vector((0, 0, lerp(-46.0, 0.0, rise)))
    for ob, h, a0, rk, dz, w in E.storm_bits:
        if not vis:
            ob.location = (0, 0, -3000)
            continue
        r = (3.0 + 0.32 * (h + 55.0)) * rk                  # the funnel: narrow deep down, wide at the top
        ang = a0 + t * (1.1 / max(0.4, r / 8.0))
        ob.location = c + Vector((r * math.cos(ang), r * math.sin(ang) * 0.75, h + dz * math.sin(t * 2.0 + a0)))
        ob.rotation_euler = tuple(w * t)
    for ob, rel in E.sil:
        # broadside to the pier: the shoulders spread along y (parallel to the pier's face), never toward us
        ph = ob["ph"]
        wob = Vector((0.35 * math.sin(t * 0.9 + ph), 0.5 * math.sin(t * 0.7 + 2 * ph), 0.4 * math.sin(t * 1.1 + ph)))
        ob.location = c + Vector((0, 0, 4.0)) + Vector((rel.y, rel.x, rel.z)) + wob if vis else Vector((0, 0, -3000))
    # the face flicker: 6 frames
    f0 = b("null_1") + 2.3
    on = vis and f0 <= t < f0 + 6.0 / FPS
    head = c + Vector((0, 0, 4.0 + 6.5))
    E.face_plate.location = head + Vector((2.75, 0, 0)) if on else Vector((0, 0, -3000))
    E.face_plate.rotation_euler = (math.radians(90), 0, math.radians(90))
    E.face_plate.scale = (6.5, 5.5, 1)
    E.face_seed.default_value = int(t * FPS) * 1.37
    E.face_power.default_value = 9.0 + 14.0 * (int(t * FPS) % 2)
    LOOK["flash"] = 0.35 * (1.0 if on and int(t * FPS) % 2 == 0 else 0.0)
    # lightning: each strike 2 frames, a bolt and the light
    strike = vis and any(x <= t < x + 2.0 / FPS for x in E.bolt_times)
    for k, segs in enumerate(E.bolts):
        live = vis and any(x <= t < x + 2.0 / FPS for x in E.bolt_times[k::len(E.bolts)])
        for ob, mid in segs:
            ob.location = c + Vector((0, 0, 4.0)) + mid if live else Vector((0, 0, -3000))
    E.storm_light.location = c + Vector((-7.0, 0, 9.0))           # behind it: a silhouette, rim-lit through the cloud
    E.storm_cloud.location = c + Vector((0, 0, -14.0)) if vis else Vector((0, 0, -3000))
    E.cloud_w.default_value = t * 0.35
    E.storm_light.data.energy = (vis * (100000.0 * rise + 240000.0 * strike + 600000.0 * on))
    # the shockwave: from the storm up to the pier (46.87 -> 47.77)
    a, e = b("shockwave"), b("ledge_gone")
    if a <= t < e + 0.15 and shot in ("storm", "ledge"):
        u = (t - a) / (e - a)
        E.ring.location = c.lerp(Vector((WALL - 1.0, E.y_s, E.deck - 1.0)), min(1.0, u)) + Vector((0, 0, 4.0 * (1 - u)))
        r = lerp(3.0, 16.0, min(1.0, u))
        E.ring.scale = (r, r, r * 0.6)
        E.ring.rotation_euler = (0, math.radians(90 - 60 * u), 0)
        LOOK["flash"] = max(LOOK.get("flash", 0.0), 0.5 * math.exp(-((t - a) / 0.06) ** 2))
    else:
        E.ring.location = (0, 0, -3000)


# ------------------------------------------------------------------ the camera
def camera(E, t, shot, t0, t1):
    from ep10_p2_omg import handheld, rumble
    bpy.context.view_layer.update()
    loc, look, lens, fstop, focus, shake, up = _cam(E, t, shot, t0, t1)
    y1, p1, r1 = handheld(t, shake)
    if shot == "seam":                                       # the seam: a subtle rumble
        y2, p2, r2 = rumble(t, 0.05)
        y1, p1, r1 = y1 + y2, p1 + p2, r1 + r2
    if shot == "storm":                                      # the push-in trembles
        y2, p2, r2 = rumble(t, 0.05 + 0.2 * ss(b("null_1"), b("shockwave"), t))
        y1, p1, r1 = y1 + y2, p1 + p2, r1 + r2
    q = P6.look_quat(look - loc, up) @ Quaternion((0, 1, 0), math.radians(y1)) \
        @ Quaternion((1, 0, 0), math.radians(p1)) @ Quaternion((0, 0, 1), math.radians(r1))
    E.cam.location = loc
    E.cam.rotation_mode = "QUATERNION"
    E.cam.rotation_quaternion = q
    E.cam.data.lens = lens
    E.cam.data.dof.use_dof = fstop < 30
    E.cam.data.dof.focus_distance = (look - loc).length if focus is None else focus
    E.cam.data.dof.aperture_fstop = fstop
    E.key.location = loc + Vector((0.6, 0.0, 1.6))
    E.key.rotation_euler = (look - E.key.location).to_track_quat("-Z", "Y").to_euler()
    E.key.data.energy = 260.0 if shot not in ("reveal", "storm", "both", "erase_wide", "seam") else 0.0


def _cam(E, t, shot, t0, t1):
    """(location, look-at, lens mm, f-stop, focus distance or None, handheld amount, up)"""
    XE, deck, Y0 = E.XE, E.deck, E.Y0
    up = Vector((0, 0, 1))
    u = ss(t0, t1, t) if t1 < 1e8 else 0.0
    ul = (t - t0) / max(1e-3, t1 - t0)
    hs = P6._head(E.S.face, E.S.holder)
    hn = P6._head(E.N.face)
    if shot in ("both", "erase_wide"):
        # 1: a slow aerial glide toward the two islands (26 mm); 4A: wide, the checker sweeping the obby
        if shot == "both":
            loc = Vector((XE - 26.0, Y0 - 50.0, deck + 22.0)).lerp(Vector((XE - 22.0, Y0 - 41.0, deck + 17.5)), ul)
            return loc, Vector((XE - 7.0, Y0 + 10.0, deck + 1.0)), 26, 64.0, None, 0.0, up
        loc = Vector((XE - 30.0, Y0 - 30.0, deck + 14.0)).lerp(Vector((XE - 31.0, Y0 - 28.0, deck + 13.0)), ul)
        return loc, Vector((XE - 38.0, Y0 + 2.0, deck - 1.0)), 28, 64.0, None, 0.05, up
    if shot == "mine":
        # 2A: Steve waist up (50 mm), the breathing handheld
        f = hs + Vector((0, 0, -0.3))
        d = Vector((-0.55, -1.0, 0.04)).normalized()
        return f + d * lerp(3.7, 3.55, ul), f + Vector((0.2, 0, 0.05)), 50, 2.8, None, 0.07, up
    if shot == "his":
        c = E.noob_home + Vector((0, 0, 1.6))
        loc = c + Vector((1.8, -5.2, 0.5)) + Vector((-0.15, 0.25, 0)) * ul
        return loc, c + Vector((0.2, 0, 0.1)), 50, 3.2, None, 0.07, up
    if shot == "seam":
        # 3A: side on to the bridge (35 mm), low, the seam where his purple part meets the oak
        mid = Vector((E.rb_near + 0.3, Y0 + 0.5, deck))
        loc = mid + Vector((-0.6, -11.0, -0.4)) + Vector((0.5, 0.3, 0.05)) * ul
        return loc, mid + Vector((0, 0, 0.5)), 35, 8.0, None, 0.0, up
    if shot == "sky":
        # 3B: low behind Steve, up past him to the low sun (28 mm)
        c = Vector((E.to_sun.x, E.to_sun.y, 0)).normalized()
        foot = E.steve_home - c * 3.2 + Vector((0.6, 0, 0.45)) + Vector((0, 0, 0.1)) * ul
        look = E.steve_home + c * 10.0 + Vector((0, 0, 10.0 * math.tan(math.radians(17))))
        return foot, look, 28, 64.0, None, 0.0, up
    if shot == "obby":
        # 4B: ground level on the obby (35 mm): the plates and the players going
        c = sum(E.course, Vector()) / len(E.course) if E.course else E.noob_home
        loc = c + Vector((5.0, -7.5, 0.6)) + Vector((-0.8, 0.0, 0.0)) * ul
        return loc, c + Vector((-1.0, 1.0, 1.6)), 35, 64.0, None, 0.18, up
    if shot == "shout":
        # 4C: Steve at the bridge's end, leaning out over the chasm, yelling (45 mm)
        f = hs + Vector((0, 0, -0.25))
        d = Vector((-1.0, -0.62, 0.0)).normalized()
        return f + d * 3.4, f + Vector((0.1, 0.0, 0.0)), 45, 3.5, None, 0.22, up
    if shot == "runs":
        # 4D: low, in front, retreating ahead of him (32 mm): the platforms tearing away behind his heels
        p, _, _ = noob_track(E, t)
        cam = Vector((p.x + 3.4, E.y_n - 2.6, deck + 1.7))      # out to the side: clear of Steve as he meets him
        look = Vector((p.x - 3.0, E.y_n + 0.2, deck + 0.2))
        return cam, look, 32, 64.0, None, 0.22, up
    if shot == "side":
        # 5A: side on, tracking them onto the oak (35 mm)
        p, _, _ = noob_track(E, t)
        x = p.x + 0.8
        return Vector((x - 0.4, E.y_s - 8.2, deck + 0.9)), Vector((x, E.y_s + 0.3, deck + 1.0)), 35, 64.0, None, 0.15, up
    if shot == "sign":
        # 5B: the sign, clean (50 mm)
        c = E.sign_at + Vector((0, 0, 1.38))
        loc = c + Vector((-2.4, 1.6, -0.15)) + Vector((0, -0.05, 0)) * ul
        return loc, c + Vector((0, -0.05, -0.05)), 50, 4.0, None, 0.06, up
    if shot == "two":
        # 5C: the two-shot (40 mm): the Noob 3/4 to us pointing, Steve deadpan
        m = 0.5 * (hs + hn) + Vector((0, 0, -0.35))
        loc = m + Vector((-2.2, -3.4, 0.25)) + Vector((0.05, 0.1, 0)) * ul
        return loc, m, 40, 5.0, None, 0.08, up
    if shot == "drop":
        # 6A: three-quarter low, under the bridge's level (32 mm): the planks go, the pickaxe, the grab
        c = Vector((WALL - 0.9, E.y_s + 0.3, deck - 0.6))
        loc = c + Vector((-1.5, -6.5, 0.6))                  # deck level, out to the side: clear of the rails and posts
        sh = 0.12 + 1.8 * math.exp(-((t - b("s6_grab")) / 0.07) ** 2)
        look = c + Vector((0, 0, lerp(1.5, 0.0, ss(E.fall_t - 0.1, b("s6_grab"), t))))   # on them, then down with them
        return loc, look, 32, 8.0, None, sh, up
    if shot == "below":
        # 6B: low, looking up at them dangling off the pier (35 mm)
        c = Vector((WALL - 0.6, E.y_s + 0.5, deck - 1.6))
        loc = c + Vector((-5.0, 1.2, 0.3)) + Vector((0.25, -0.1, 0.1)) * ul   # in front, square to his swing
        return loc, c + Vector((0.1, -0.1, 0.4)), 35, 8.0, None, 0.1, up
    if shot == "faces":
        # 6C: the tight two-shot (50 mm), the magenta rising from below
        c = hn.lerp(hs, 0.45)
        loc = c + Vector((-3.9, -1.8, -0.6)) + Vector((0.2, 0.1, 0.05)) * ul
        return loc, c, 50, 4.5, None, 0.1, up
    if shot == "reveal":
        # 7A: the high pull-back past the edge into the chasm (24 mm): them tiny on the pier, the storm rising
        a = Vector((WALL + 1.5, E.y_s - 1.5, deck + 2.5))
        z = Vector((WALL + 6.0, E.y_s - 9.0, deck + 9.0))
        loc = a.lerp(z, u)
        look = Vector((WALL - 1.0, E.y_s, deck - 2.5)).lerp(E.storm_c + Vector((0, 0, -6.0)), ss(t0, t1 + 0.6, t))
        return loc, look, 24, 64.0, None, 0.05, up
    if shot == "storm":
        # 7B: the slow trembling push-in toward it (35 mm), from beside the hang
        head = E.storm_c + Vector((0, 0, 10.5))                # the silhouette's head (the face flicker's plate)
        a = Vector((WALL + 4.0, E.y_s - 11.0, deck + 1.0))     # back past the pier: the whole dark mass in frame
        loc = a.lerp(head, 0.12 * ss(t0, t1, t))
        # framed on the shoulders and the head (the flicker lands in frame), the pier's edge low in the corner
        return loc, head + Vector((0, 0, -3.0)), lerp(24, 27, u), 64.0, None, 0.12, up
    if shot == "ledge":
        # 8A: low, 1.5 m+ clear of the wall (28 mm): the pier shatters, they peel off it
        # broadside along the wall (its face edge-on at the right): the gap opening between them and the wood reads
        # the lens almost in the wall's plane: the wall a thin edge at the right, the gap opening beside it
        loc = Vector((WALL - 0.25, E.y_s - 8.5, deck - 2.6))
        look = Vector((WALL - 1.4 - 0.6 * u, E.y_s, deck - 2.0 - 1.6 * u))
        return loc, look, 24, 8.0, None, 0.5, up
    if shot == "plunge":
        # 8B: top-down, falling with them into the violet depth (32 mm)
        c = 0.5 * (hs + hn) + Vector((0, 0, -0.6))           # on both of them: both heads in frame
        loc = c + Vector((0.3, -0.5, 6.0 + 0.6 * ul))
        return loc, c + Vector((-0.2, 0.25, -6.0)), 28, 64.0, None, 0.45, Vector((1, 0, 0))
    return Vector((0, -10, deck + 5)), Vector((0, 0, deck)), 30, 64.0, None, 0.0, up


# ------------------------------------------------------------------ the finish (no vignette)
def _violet_depth(im, mist_path):
    """8B: the empty depth below them is misty violet (v5's lavender), brightest in the middle, deeper at the
    edges: never one flat dark colour. Only the open void is touched (by the depth pass), the two of them never."""
    import numpy as np
    from PIL import Image
    a = np.asarray(im, np.float32) / 255.0
    d = np.asarray(Image.open(mist_path).resize(im.size, Image.BILINEAR), np.float32)
    if d.ndim == 3:
        d = d[..., 0]
    d = d / (65535.0 if d.max() > 255 else 255.0)
    h, w = d.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - 0.52 * w) / w) ** 2 + ((yy - 0.55 * h) / h) ** 2)
    glow = np.clip(1.0 - r / 0.75, 0.0, 1.0)[..., None]
    deep = np.array((0.30, 0.17, 0.42), np.float32)
    lav = np.array((0.70, 0.52, 0.86), np.float32)
    col = deep * (1 - glow) + lav * glow
    f = (np.clip((d - 0.55) / 0.4, 0.0, 1.0) ** 1.5 * 0.85)[..., None]   # far: the mist; near: untouched
    a = a * (1 - f) + col * f
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))



def finish(path, mist_path):
    import numpy as np
    from PIL import Image
    import grade as Gr
    import assemble
    im = Image.open(path).convert("RGB")
    if mist_path and os.path.exists(mist_path):
        im = Gr.haze(im, mist_path, None, {"L": 260, "start": 35, "max": 0.06 if LOOK.get("shot") in ("storm", "ledge") else 0.22, "haze_storm": True})
    if LOOK.get("shot") == "plunge" and mist_path and os.path.exists(mist_path):
        im = _violet_depth(im, mist_path)
    assemble.W, assemble.H = im.size
    assemble.grade(im, {"saturation": 1.14, "glow": 0.5, "threshold": 0.74, "tint": [1.02, 0.98, 1.02]}, 0, 0, None)
    a = np.asarray(im, np.float32) / 255.0
    tear = LOOK.get("tear", 0.0)
    if tear:                                                # "stopped": a faint horizontal tear across the sun
        h, w = a.shape[:2]
        y0 = int(np.clip(LOOK.get("tear_y", 0.3), 0.05, 0.9) * h)
        rnd = np.random.default_rng(int(LOOK.get("tear_seed", 1)))
        for _ in range(3):
            yy = int(np.clip(y0 + rnd.integers(-h // 30, h // 30), 0, h - 4))
            hh = max(2, h // 140)
            a[yy:yy + hh] = np.roll(a[yy:yy + hh], int(rnd.integers(-w // 40, w // 40) * tear), 1)
            a[yy:yy + hh] = a[yy:yy + hh] * (1 - 0.25 * tear) + np.array([1.0, 0.2, 0.9]) * 0.25 * tear
    f = LOOK.get("flash", 0.0)
    if f:
        a = a + (np.array([1.0, 0.9, 1.0], np.float32) - a) * f
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(path)


# ------------------------------------------------------------------ the meadow (shot 9)
STEVE_V6 = Vector((-5.0, 1.0, 0.0))       # Steve in the last shot: the left third (screen x 0.12-0.2), ~6 m back over
STEVE_V6_FROM = Vector((-6.6, 2.7, 0.0))  # the Noob's left shoulder, fully in view (found by ray casts); he walks in
RIFT = Vector((-1.6, 3.2, 11.0))          # the rift over the trees, from the landing spot


def build_forest(tl, tex_dir, assets, res, samples):
    import movie_ep01 as E1
    for k, v in ALIAS.items():
        if v in B:
            B[k] = B[v]
    E = M.build_forest(tl, tex_dir, assets, res, samples, drop_trees=[(M.NEAR_OAK[0], M.NEAR_OAK[1])], clear=E1.CLEAR)
    E1._oak(E, assets)
    E.P.root.location = (0, 0, -500)                         # no obsidian portal
    _head_fix(E.N)
    E.n_k = E.N.root.scale[0]                               # his built size (the squash scales relative to it)
    _rift(E)
    _petals(E)
    return E


def _rift(E):
    """The sky rift (the magenta tear of Episodes 1-2): a jagged glowing rim round a deep swirling purple inside."""
    from PIL import Image, ImageDraw, ImageFilter
    W_, H_ = 1024, 1024
    rng = random.Random(5)
    n = 28
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = (0.28 + 0.16 * rng.random()) * (1.0 if i % 2 else 0.62)
        pts.append((W_ / 2 + r * W_ * 0.9 * math.cos(a) * 0.62, H_ / 2 + r * H_ * math.sin(a)))
    mask = Image.new("L", (W_, H_), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    glow = mask.filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(24))
    rim = mask.filter(ImageFilter.MaxFilter(9))
    img = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    halo = Image.new("RGBA", (W_, H_), (255, 70, 230, 0))
    halo.putalpha(glow)
    img = Image.alpha_composite(img, halo)
    edge = Image.new("RGBA", (W_, H_), (255, 200, 255, 0))
    edge.putalpha(rim)
    img = Image.alpha_composite(img, edge)
    inside = Image.new("RGBA", (W_, H_), (40, 6, 70, 255))
    d = ImageDraw.Draw(inside)
    for k in range(9):                                        # swirl bands
        rr = 60 + 42 * k
        d.arc((W_ / 2 - rr, H_ / 2 - rr * 1.3, W_ / 2 + rr, H_ / 2 + rr * 1.3), 20 * k, 20 * k + 200,
              fill=(150 + 10 * k, 40, 210, 255), width=10)
    inside = inside.filter(ImageFilter.GaussianBlur(5))
    img.paste(inside, (0, 0), mask)
    path = os.path.join(bpy.app.tempdir or "/tmp", "ep00_rift.png")
    img.save(path)
    m = bpy.data.materials.new("rift")
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 4.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    nt.links.new(tx.outputs["Alpha"], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=1)
    ob = bpy.context.active_object
    ob.name = "sky_rift"
    ob.data.materials.append(m)
    ob.visible_shadow = False
    ob.visible_diffuse = False
    E.rift = ob
    E.rift_at = E.spot + RIFT
    L_ = bpy.data.objects.new("rift_light", bpy.data.lights.new("rift_light", "POINT"))
    E.sc.collection.objects.link(L_)
    L_.data.color = (1.0, 0.3, 0.9)
    L_.data.shadow_soft_size = 2.0
    L_.visible_camera = False
    E.rift_light = L_
    mm = bpy.data.materials.new("rift_mote")
    mm.use_nodes = True
    bs = mm.node_tree.nodes["Principled BSDF"]
    bs.inputs["Emission Color"].default_value = (1.0, 0.45, 0.95, 1)
    bs.inputs["Emission Strength"].default_value = 12.0
    rng = random.Random(8)
    E.rift_motes = []
    for k in range(40):
        bpy.ops.mesh.primitive_cube_add(size=0.06)
        o = bpy.context.active_object
        o.name = f"rift_mote_{k}"
        o.data.materials.append(mm)
        o.visible_shadow = False
        E.rift_motes.append((o, rng.uniform(0, 2 * math.pi), rng.uniform(0.6, 2.4), rng.uniform(-1, 1), rng.uniform(1.5, 3.0)))


def _petals(E):
    """Petals: a drift of them round his fall from the rift, and the puff where he lands (18)."""
    rng = random.Random(13)
    m = bpy.data.materials.new("petal_v6")
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = lin((250, 176, 212))
    bs.inputs["Roughness"].default_value = 0.6
    bs.inputs["Emission Color"].default_value = lin((250, 176, 212))
    bs.inputs["Emission Strength"].default_value = 0.15
    E.petals = []
    for k in range(48):
        bpy.ops.mesh.primitive_plane_add(size=0.11)
        o = bpy.context.active_object
        o.name = f"petal_v6_{k}"
        o.data.materials.append(m)
        o.visible_shadow = False
        E.petals.append((o, Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))), rng.uniform(0, 6.28),
                         Vector((rng.uniform(-3, 3), rng.uniform(-3, 3), rng.uniform(-3, 3)))))
    gm = bpy.data.materials.new("grass_bit")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = lin((96, 150, 50))
    E.grass_bits = []
    for k in range(10):
        bpy.ops.mesh.primitive_plane_add(size=0.08)
        o = bpy.context.active_object
        o.name = f"grass_bit_{k}"
        o.data.materials.append(gm)
        o.visible_shadow = False
        E.grass_bits.append((o, rng.uniform(0, 6.28), rng.uniform(0.6, 1.6), rng.uniform(1.2, 2.4)))


def noob_land_time():
    return b("s9b") + 0.33                                  # on screen in 9B (the cut is 0.3 s before)


def noob_out_time():
    return b("s9a") + 0.3


def apply_forest(E, t):
    """9A: the rift opens over the trees (35 frames, 0 -> 1 -> 0), he tumbles out through petals; it shuts before
    the camera tilts down. 9B: he hits the grass (squash 0.85, rebound 1.08 in 12 frames, a puff), pushes up with
    both hands, stands, shakes his head; "Whoa..." looking round; "...where am I?" 9C: he walks toward us and stops
    (chapter 1 opens on him there); Steve, far up the hill at the left, walking down, freezes mid-stride."""
    from ep09_new import NF, SF
    LOOK.clear()
    t9 = b("s9a")
    tl_, tout = noob_land_time(), noob_out_time()
    # ---- the rift: 35 frames
    r0, r1 = t9 + 0.02, t9 + 0.02 + 35.0 / FPS
    u = (t - r0) / (r1 - r0)
    sc_ = 0.0
    if 0 <= u <= 1:
        sc_ = ss(0.0, 0.28, u) * (1 - ss(0.72, 1.0, u))
    E.rift.hide_render = sc_ < 0.01
    bpy.context.view_layer.update()
    E.rift.location = E.rift_at
    to_cam = E.cam.location - E.rift_at
    E.rift.rotation_mode = "QUATERNION"
    E.rift.rotation_quaternion = to_cam.to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), math.radians(-14))
    E.rift.scale = (5.5 * max(sc_, 1e-3), 4.0 * max(sc_, 1e-3), 1)
    E.rift_light.location = E.rift_at + to_cam.normalized() * 1.0
    E.rift_light.data.energy = 9000.0 * sc_
    for o, a0, r, dz, w in E.rift_motes:
        if sc_ < 0.01:
            o.location = (0, 0, -500)
            continue
        ang = a0 + w * (t - r0)
        o.location = E.rift_at + Vector((r * math.cos(ang) * 1.4 * sc_, r * math.sin(ang) * 0.5, dz * 1.2 * sc_ + r * math.sin(ang) * sc_))
    # ---- the Noob
    rest_end = Vector((0.1, -1.2, 0))
    if t < tout:
        M.set_noob(E, Vector((0, 0, -500)), 0, {}, NF["shout"], t)
        hn_pos = None
    elif t < tl_:
        s = t - tout
        T_ = tl_ - tout
        p0 = E.rift_at + Vector((0, 0, -0.8))
        v0 = 2.2
        top = p0
        goal = E.spot
        z = top.z - v0 * s - 0.5 * G * s * s
        zf = top.z - v0 * T_ - 0.5 * G * T_ * T_            # where the free fall would end: scaled onto the ground
        k = (top.z - goal.z) / max(1e-3, (top.z - zf))
        z = top.z - (top.z - z) * k
        xy = top.lerp(goal, s / T_)
        pose_d = {"chest_lean": -10, "head_nod": -12, "arm_sl": {"out": 150, "fwd": 30 + 30 * math.sin(t * 13)},
                  "arm_sr": {"out": 140, "fwd": 20 - 30 * math.sin(t * 13)}, "leg_sl": {"fwd": 35 * math.sin(t * 11)},
                  "leg_sr": {"fwd": -30 * math.sin(t * 11)}}
        M.set_noob(E, Vector((xy.x, xy.y, z)), 20 + 260 * (s / T_), pose_d, NF["shout"], t)
        E.N.root.rotation_euler = (math.radians(-60 + 70 * (s / T_)), math.radians(25 * math.sin(t * 5)), E.N.root.rotation_euler[2])
    else:
        s = t - tl_
        # squash and rebound (12 frames): 0.85 at frame 3, 1.08 at frame 8, settled at 12
        f = s * FPS
        if f < 3:
            sz = lerp(1.0, 0.85, f / 3)
        elif f < 8:
            sz = lerp(0.85, 1.08, (f - 3) / 5)
        elif f < 12:
            sz = lerp(1.08, 1.0, (f - 8) / 4)
        else:
            sz = 1.0
        g0, g1, g2, g3 = tl_ + 0.4, tl_ + 0.62, tl_ + 0.85, tl_ + 1.12     # sitting -> hands down -> up -> standing
        walk0 = b("s9c") - 0.35                              # he walks only once 9C has him (never into 9B's lens)
        # wide-eyed wonder once he's up: the arms lift and open a little, never still ("Whoa..."), and spread on
        # "...where am I?"; they ease into his walk
        wn = ss(g3 + 0.1, g3 + 0.55, t) * (1 - 0.85 * ss(walk0, walk0 + 0.5, t))
        wh = ss(b("noob_where") + 1.3, b("noob_where") + 1.7, t)
        ph_ = t - g3
        wl = (wn * (26 + 9 * math.sin(2.1 * ph_) + 10 * wh), wn * (16 + 7 * math.sin(1.6 * ph_ + 1.0) + 18 * wh))
        wr = (wn * (22 + 9 * math.sin(2.1 * ph_ + 2.2) + 10 * wh), wn * (18 + 7 * math.sin(1.6 * ph_ + 2.5) + 18 * wh))
        if t < walk0:
            up_ = ss(g1, g3, t)
            push = ss(g0, g1, t) * (1 - ss(g2, g3, t))
            shake = math.sin((t - g3) * 2 * math.pi * 4.5) * ss(g3, g3 + 0.08, t) * (1 - ss(g3 + 0.4, g3 + 0.5, t))
            look = math.sin((t - b("noob_where")) * 2.2) * 30 * ss(b("noob_where") + 0.2, b("noob_where") + 0.6, t)
            pose_d = {"hips_drop": lerp(1.25, 0.0, up_), "chest_lean": lerp(-8, 0, up_) + 32 * push,
                      "head_turn": 22 * shake + look, "head_nod": lerp(-14, -4, up_) - 6 * ss(b("noob_where"), b("noob_where") + 0.3, t),
                      "arm_sl": {"fwd": lerp(40, -18, push) * (1 - up_) + 6 * up_ + wl[0], "out": lerp(30, 14, push) * (1 - up_) + 8 * up_ + wl[1]},
                      "arm_sr": {"fwd": lerp(40, -18, push) * (1 - up_) + 6 * up_ + wr[0], "out": lerp(30, 14, push) * (1 - up_) + 8 * up_ + wr[1]},
                      "leg_sl": {"fwd": lerp(80, 0, up_)}, "leg_sr": {"fwd": lerp(75, 0, up_)}}
            face = dict(NF["shock"]) if t < g3 else (dict(NF["awe"]) if t >= b("noob_where") - 0.15 else dict(NF["confused"]))
            if t < g3 + 0.5:
                face = dict(NF["confused"]) if t >= g2 else dict(NF["shock"])
            M.set_noob(E, E.spot, 0, pose_d, face, t)
            E.N.root.scale = (E.n_k / math.sqrt(sz), E.n_k / math.sqrt(sz), E.n_k * sz)
        else:
            # 9C: he walks toward us and slows to a stop in the pose chapter 1 opens on (v5's ending, unchanged)
            u = min(1.0, (t - walk0) / (b("s9c", 1) - walk0))
            s2 = u * (2 - u)
            p = E.spot.lerp(rest_end, s2)
            p.z = E.ground(p.x, p.y)
            ph = (t - walk0) * 1.8 * 2 * math.pi * (1 - 0.35 * u)
            sw = math.sin(ph) * (1 - ss(0.55, 1.0, u))
            k = ss(0.55, 1.0, u)
            spot_s = ss(b("s9c", 1) - 0.95, b("s9c", 1) - 0.55, t)    # he hears Steve: a turn over his right shoulder
            pose_d = {"head_turn": lerp(18 * math.sin((t - walk0) * 1.7), -7.4, k) - 32 * spot_s, "head_nod": -4 * (1 - k),
                      "arm_sl": {"fwd": -28 * sw + 12 * k + wl[0], "out": 10 * k + wl[1]},
                      "arm_sr": {"fwd": 28 * sw + 12 * k + wr[0], "out": 10 * k + wr[1]},
                      "leg_sl": {"fwd": 30 * sw}, "leg_sr": {"fwd": -30 * sw}}
            M.set_noob(E, p + Vector((0, 0, 0.04 * abs(sw))), 0, pose_d, NF["awe"], t)
            E.N.root.scale = (E.n_k,) * 3
        if t < tl_ + 0.5 / 1:
            pass
    if t < tl_:
        E.N.root.scale = (E.n_k,) * 3
    # ---- the petals: round his fall, then the puff
    for k, (o, d, ph, w) in enumerate(E.petals):
        if k < 30 and tout - 0.1 <= t < tl_ + 0.3:            # through the petals as he falls
            s = t - tout
            c = E.rift_at + Vector((0, 0, -1.5)) + (E.spot - E.rift_at) * 0.45
            o.location = c + Vector((d.x * 2.2, d.y * 2.2, d.z * 3.0 - 0.9 * s)) + Vector((0.3 * math.sin(t * 2 + ph), 0, 0))
            o.rotation_euler = tuple(w * t)
        elif k >= 30 and tl_ <= t < tl_ + 2.6:               # the landing puff: 18 petals
            s = t - tl_
            v = Vector((d.x * 1.6, d.y * 1.6, 1.8 + 1.2 * abs(d.z)))
            pos = E.spot + Vector((0, 0, 0.25)) + v * s + Vector((0, 0, -0.5 * 3.2 * s * s))
            pos.z = max(pos.z, E.spot.z + 0.02)
            o.location = pos + Vector((0.2 * math.sin(t * 3 + ph), 0.2 * math.cos(t * 2.5 + ph), 0))
            o.rotation_euler = tuple(w * t)
        else:
            o.location = (0, 0, -500)
    for o, a0, r, vz in E.grass_bits:
        s = t - tl_
        if 0 <= s < 1.0:
            o.location = E.spot + Vector((r * s * math.cos(a0), r * s * math.sin(a0), max(0.02, vz * s - 2.6 * s * s)))
            o.rotation_euler = (s * 7 + a0, s * 5, a0)
        else:
            o.location = (0, 0, -500)
    # ---- Steve: far up the hill at the left; walking down, he sees the Noob and freezes mid-stride
    ws0, ws1 = b("s9c") - 0.3, b("s9c") + 1.25
    u = ss(ws0, ws1, t)
    pos = STEVE_V6_FROM.lerp(STEVE_V6, min(1.0, max(0.0, (t - ws0) / (ws1 - ws0))))
    pos = Vector((pos.x, pos.y, E.ground(pos.x, pos.y)))
    walking = ws0 <= t < ws1
    if walking:
        ph = (t - ws0) * 1.7 * 2 * math.pi
        sw = math.sin(ph)
        sp = {"head_turn": 8, "arm_sl": {"fwd": -30 * sw, "out": 6, "elbow": 20}, "arm_sr": {"fwd": 30 * sw, "out": 6, "elbow": 20},
              "foot_sl": {"y": -0.32 * sw, "z": max(0.0, 0.18 * math.sin(ph + 1.2))},
              "foot_sr": {"y": 0.32 * sw, "z": max(0.0, 0.18 * math.sin(ph + 1.2 + math.pi))}}
    else:
        frz = ws1 - ws0
        ph = frz * 1.7 * 2 * math.pi if t >= ws1 else 0.0
        sw = math.sin(ph)
        sp = {"head_turn": 18 if t >= ws1 else 8, "head_nod": 2,
              "arm_sl": {"fwd": -30 * sw, "out": 6, "elbow": 20}, "arm_sr": {"fwd": 30 * sw, "out": 6, "elbow": 20},
              "foot_sl": {"y": -0.32 * sw, "z": max(0.0, 0.18 * math.sin(ph + 1.2))},
              "foot_sr": {"y": 0.32 * sw, "z": max(0.0, 0.18 * math.sin(ph + 1.2 + math.pi))}}
    yaw = yaw_to(STEVE_V6_FROM, STEVE_V6)
    M.set_steve(E, pos, yaw, sp, SF["neutral"] if t < ws1 else SF["stunned"], t)
    # ---- the camera
    from ep10_p2_omg import handheld
    bpy.context.view_layer.update()
    hn = P6._head(E.N.face)
    tc9 = tl_ - 0.3
    if t < tc9:
        # 9A (24 mm, a clear line to the rift and the whole fall - found by ray casts): the rift, him tumbling out
        # through the petals; it shuts, then a whip-tilt down after him
        g9 = Vector((E.spot.x - 4.5, E.spot.y - 7.8, 0.0))
        loc = Vector((g9.x, g9.y, E.ground(g9.x, g9.y) + 2.2))
        sky = E.rift_at + Vector((0, 0, -2.5))
        down = E.N.root.location + Vector((0, 0, 0.5)) if E.N.root.location.z > -100 else E.spot
        k = ss(r1 - 0.1, tc9, t)
        look = sky.lerp(down, k)
        lens, fs, sh = 24, 64.0, 0.07
        focus = (sky - loc).length
    elif t < b("s9c"):
        # 9B (45 mm): ground level on him
        g9 = Vector((-3.8, 0.4, 0.0))                          # front-left, clear (ray casts), off his walking line
        loc = Vector((g9.x, g9.y, E.ground(g9.x, g9.y) + 1.2))
        look = E.spot + Vector((0, 0, lerp(1.0, 1.7, ss(tl_ + 0.55, tl_ + 1.25, t))))   # rises with him as he stands
        lens, fs, sh = 45, 3.5, 0.08 + 0.5 * math.exp(-((t - tl_) / 0.08) ** 2)
        focus = (E.spot - loc).length
    else:
        # 9C: chapter 0's last camera, as v5 (chapter 1 picks up on this frame)
        loc = Vector((0.9, -2.6, E.ground(0.9, -2.6) + 1.2))
        # a touch toward Steve (v5's camera, turned): him in the left third, clear of the Noob's arm
        sv = Vector((STEVE_V6.x, STEVE_V6.y, E.ground(STEVE_V6.x, STEVE_V6.y) + 1.2))
        look = (hn + Vector((0, 0, -0.2))).lerp(sv, 0.2)
        lens, fs, sh = 28, 3.5, 0.12
        focus = (hn - loc).length
    y1, p1, r1_ = handheld(t, sh)
    E.cam.location = loc
    E.cam.rotation_mode = "QUATERNION"
    E.cam.rotation_quaternion = P6.look_quat(look - loc) @ Quaternion((0, 1, 0), math.radians(y1)) \
        @ Quaternion((1, 0, 0), math.radians(p1)) @ Quaternion((0, 0, 1), math.radians(r1_))
    E.cam.data.lens = lens
    E.cam.data.dof.use_dof = fs < 30
    E.cam.data.dof.focus_distance = focus
    E.cam.data.dof.aperture_fstop = fs
    E.key.location = loc + Vector((0.6, 0.0, 1.6))
    E.key.rotation_euler = (look - E.key.location).to_track_quat("-Z", "Y").to_euler()


def finish_forest(path, mist_path):
    from ep09_new import finish as f9
    f9(path, mist_path, {"g": 0.0, "s": 0.0})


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
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    tl = json.load(open(a.timeline))
    B.update({k: tuple(v) for k, v in tl["beats"].items()})
    for k, v in ALIAS.items():
        if v in B:
            B[k] = B[v]
    n_frames = int(round(b("s9c", 1) * FPS)) + 1
    if a.list:
        print(json.dumps({"frames": list(range(1, n_frames + 1)), "count": n_frames}))
        return
    if a.times:
        frames = [int(round(float(x) * FPS)) + 1 for x in a.times.split(",")]
    else:
        frames = list(range(1, n_frames + 1))
        k, n = (int(x) for x in a.shard.split("/"))
        per = (len(frames) + n - 1) // n
        frames = frames[k * per:(k + 1) * per]
    out = os.path.abspath(a.out_dir)
    os.makedirs(out, exist_ok=True)
    tt = lambda f: (f - 1) / FPS                                                  # noqa: E731
    island = [f for f in frames if tt(f) < b("black")]
    black = [f for f in frames if b("black") <= tt(f) < b("s9a")]
    forest = [f for f in frames if tt(f) >= b("s9a")]
    print("rendering", len(island), "island,", len(black), "black,", len(forest), "meadow frames", flush=True)
    silent = ("vo_", "null_1", "screams")
    mouth_tl = dict(tl, lines=[ln for ln in tl["lines"] if not ln.get("vo") and not ln["name"].startswith(silent)])
    if black:
        from PIL import Image
        for f in black:
            Image.new("RGB", (a.res * 16 // 9, a.res), (0, 0, 0)).save(os.path.join(out, f"{f:04d}.png"))
    for part, fr in (("island", island), ("forest", forest)):
        if not fr:
            continue
        E = build(tl, a.tex_dir, a.assets, a.res, a.samples) if part == "island" else \
            build_forest(tl, a.tex_dir, a.assets, a.res, a.samples)
        E.force = bool(a.times)
        E.mouth = {}
        voice = a.voice
        if not os.path.exists(voice):
            alt = os.path.join(os.path.dirname(voice), "audio.wav")
            voice = alt if os.path.exists(alt) else voice
        if os.path.exists(voice):
            from ep09_new import _lipsync
            E.mouth = _lipsync(mouth_tl, voice)
            if part == "forest":                                   # "Whoa...": the mouth held open on the word
                w0 = b("noob_where")
                for fr_ in range(int((w0 + 0.35) * FPS), int((w0 + 0.8) * FPS) + 1):
                    d_ = E.mouth.get("noob", {}).get(fr_)
                    if d_:
                        d_["m_o"] = max(d_.get("m_o", 0.0), 0.85)
        if part == "island":
            E.cuts = sorted([t0 for _, t0 in shot_bounds()] + [E.stub_gone, E.fall_t, b("freeze")])
            M._render(E, fr, out, apply_island, finish)
        else:
            tl_ = noob_land_time()
            E.cuts = [b("s9a"), tl_ - 0.3, b("s9c")]
            M._render(E, fr, out, apply_forest, finish_forest)


def apply_island(E, t):
    apply(E, t)
    name = LOOK.get("shot")
    f0 = b("freeze")
    if name == "sky" and f0 <= t < b("freeze", 1):              # the tear across the sun (strong on the stutter)
        from bpy_extras.object_utils import world_to_camera_view
        bpy.context.view_layer.update()
        q = world_to_camera_view(E.sc, E.cam, E.cam.location + E.to_sun * 100.0)
        k = int((t - f0) * FPS)
        LOOK["tear"] = 1.0 if k < 4 else 0.3
        LOOK["tear_y"] = 1.0 - q.y
        LOOK["tear_seed"] = 7 + min(k, 4)


if __name__ == "__main__":
    main()
