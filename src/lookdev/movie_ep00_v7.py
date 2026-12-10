"""The movie, chapter 0, v7: the creator's notes of 2026-12-04 (story/movie/ep00_notes_2026-12-04.md; every note
mapped in story/movie/ep00_v7_plan.md), on the v7 chapter sound (movie/ep00_v7). v6 (movie_ep00_v6.py) is imported
and kept as it is; only what the notes change is replaced here:

  - 2B: a real wave (his right arm down, his left arm up waving two energetic cycles, a head tilt; no X pose);
  - 15.5-26.15, the BTools escape in five shots: A Steve anchored by the sign at the Minecraft end, the pickaxe in
    his left hand, waving with his right ("Noob! Run!"); B the tile in front of the Noob deleted (a 3.6 m gap), he
    whips out his BTools hammer ("I am running!"); C the leap, a swing, the move gizmo snaps a neon block under his
    right foot (19.6), the kick (20.0, the block goes checkerboard), a second swing snaps a ramp onto the rainbow
    (20.6); D from behind Steve: he sprints over the last planks and skids to a stop in front of Steve's outstretched
    arm; E1 the sign; E2 the two-shot: the arm drops slowly, one blink, the deadpan stare, a first flicker under them;
  - the hang: Steve's left hand on top of the pier's top plank, his right arm straight down round the Noob's left
    wrist (closed round it), the Noob's right arm in at his chest, his legs swaying under the weight; the pickaxe
    released at 26.5 and spinning down into the chasm (its release a motion-blur cut: no streak);
  - the storm: the lightning bolts gone (the white wire), the cloud fading to nothing before its sides (no box
    edges), the shockwave a translucent Fresnel ring facing the lens (never across it);
  - the fall: thrown clear of the wall from the cut on (1.5 m further screen-left, and pushed further), checked
    every frame against the wall;
  - the meadow: the 3D obsidian portal back in the blue sky over the canopy, the Noob dropping out (52.8), it
    collapses on its X/Z in 10 frames with a ring of fading sparks (gone by 53.5); the Noob's curious "O", Steve's
    cautious squint.

    python src/lookdev/movie_ep00_v7.py TIMELINE VOICE TEX ASSETS OUT [--shard k/n] [--res 1080] [--samples 32]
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
import movie_ep00_v6 as V                                            # noqa: E402
from movie_ep00_v6 import B, M, P6, G, WALL, CLEAR, LOOK, YAW_HANG, b, yaw_to, blink, lin  # noqa: E402
from ep10_entrance import FPS, lerp, ss                              # noqa: E402

# ------------------------------------------------------------------ the clock (beats unchanged; shots by offsets)
V.SHOTS = [("both", "s1"), ("mine", "s2a"), ("his", "s2b"), ("seam", "s3a"), ("sky", "s3b"), ("erase_wide", "s4a"),
           ("obby", "s4b"), ("hold", ("steve_run", -0.45)), ("gap", ("noob_running", -0.05)),
           ("leap", ("noob_running", 1.45)), ("skid", ("s4d", 1.65)), ("sign", ("s5a", 0.55)),
           ("two", ("noob_bridge", 0.35)), ("drop", "s6a"), ("below", "noob_respawn"), ("faces", ("steve_no", -0.16)),
           ("reveal", "s7a"), ("storm", "null_1"), ("ledge", "ledge_gone"), ("plunge", "s8b"), ("black", "black"),
           ("forest", "s9a")]


class T:
    """The escape's moments (seconds), from the beats."""
    @staticmethod
    def set():
        nr, d4 = b("noob_running"), b("s4d")
        T.hop0, T.hop1 = 17.25, 17.6
        T.tile = nr + 0.15             # 17.70 the tile in front of him goes
        T.equip = nr + 0.75            # 18.30 the hammer out
        T.takeoff = nr + 1.6           # 19.15
        T.swing1 = nr + 1.75           # 19.30 (contact 0.3 s later)
        T.snap1 = nr + 2.05            # 19.60 the gizmo snaps a block under his right foot
        T.kick = nr + 2.45             # 20.00 he kicks off it; it goes checkerboard
        T.swing2 = nr + 2.75           # 20.30
        T.snap2 = nr + 3.05            # 20.60 the ramp
        T.land2 = nr + 3.13            # 20.68 on the ramp
        T.skid0 = d4 + 2.4             # 21.75 heels planted: the braking slide (v8: a real 10-frame skid stop)
        T.stop = d4 + 2.6              # 21.95 the slide ends; he settles upright until 22.25
        T.unequip = b("s5c_deadpan") + 0.5   # 25.85: it dissolves into pixels in his hand (on the dissolve sound)
        T.pick = b("s6a") + 0.35       # 26.50 the pickaxe released
        T.flicker = b("s5c_deadpan") + 0.5   # 25.85 the first checkerboard flicker under them


X_TAKEOFF = -9.25                      # the takeoff: the end of the tile before the gap (tile -10.5 ends at -9.02)
V1, VZ1 = 4.0, 3.0                     # the first leap
Z_BLK = 11.30                          # the snapped block's top
BLK = 1.0                              # its size (x, z); 1.4 across the lane
RAMP = (-6.75, 10.75, -5.43, 11.0)     # the ramp's top: (x, z) low end -> high end (onto the rainbow piece -5.06)
X_RUN_END, X_STOP = 0.4, 1.0           # the skid: from 0.4 to his mark (x_meet_n): 0.6 m, quad ease-out (~6 m/s in)
WONDER = {"both_py": 0.35, "both_h": 1.85, "m_o": 0.62, "m_w": 0.85, "m_up": 0.9, "m_r": 0.95, "m_vee": 0.0,
          "m_arch": -0.14}             # the Noob's curious round "O" (no downturn)
SQUINT = {"both_to": -0.12, "both_tm": -0.15, "both_ti": -0.08, "both_bm": 0.08, "both_ps": 0.95,
          "bb_raise": -0.12, "bb_arch": 0.1}   # Steve's cautious squint (the lids ~15% lower than the stunned look)


def _land1():
    """When and where the first leap lands on the block's top (descending)."""
    a, bq, c = 0.5 * G, -VZ1, Z_BLK - 11.0
    s = (-bq + math.sqrt(bq * bq - 4 * a * c)) / (2 * a)
    return T.takeoff + s, X_TAKEOFF + V1 * s


def ramp_z(x):
    x0, z0, x1, z1 = RAMP
    return lerp(z0, z1, min(1.0, max(0.0, (x - x0) / (x1 - x0))))


def _leap2():
    """The second leap: from the block (kick) onto the ramp at land2."""
    t1, x1 = _land1()
    xl = -5.9
    s = T.land2 - T.kick
    vx = (xl - x1) / s
    vz = (ramp_z(xl) - Z_BLK + 0.5 * G * s * s) / s
    return x1, vx, vz, xl


# ------------------------------------------------------------------ the paths
def noob_pos(E, t):
    """(position (feet), phase, mode) along the escape. Modes: home, hop, run, air1, block, air2, run2, skid, stand."""
    yn, deck = E.y_n, E.deck
    a = E.noob_home
    off = Vector((a.x + 1.2, yn, deck))
    if t < T.hop0:
        return a.copy(), 0.0, "home"
    if t < T.hop1:
        u = (t - T.hop0) / (T.hop1 - T.hop0)
        p = a.lerp(off, u)
        p.z = lerp(a.z, deck, u) + 0.5 * math.sin(math.pi * u)
        return p, 0.0, "hop"
    if t < T.takeoff:                                         # 6.05 m in 1.55 s, easing in from the hop
        u = (t - T.hop1) / (T.takeoff - T.hop1)
        x = lerp(off.x, X_TAKEOFF, u * u * (1.6 - 0.6 * u) / 1.0)
        return Vector((x, yn, deck)), (t - T.hop1) * 2.6 * 2 * math.pi, "run"
    tl1, xl1 = _land1()
    if t < tl1:
        s = t - T.takeoff
        return Vector((X_TAKEOFF + V1 * s, yn, deck + VZ1 * s - 0.5 * G * s * s)), 0.0, "air1"
    if t < T.kick:
        return Vector((xl1, yn, Z_BLK)), 0.0, "block"
    x1, vx, vz, xl = _leap2()
    if t < T.land2:
        s = t - T.kick
        return Vector((x1 + vx * s, yn, Z_BLK + vz * s - 0.5 * G * s * s)), 0.0, "air2"
    if t < T.skid0:
        u = (t - T.land2) / (T.skid0 - T.land2)
        x = lerp(xl, X_RUN_END, u)
        z = ramp_z(x) if x < RAMP[2] else deck
        return Vector((x, yn, z)), (t - T.land2) * 3.0 * 2 * math.pi, "run2"
    if t < T.stop:
        u = (t - T.skid0) / (T.stop - T.skid0)
        return Vector((X_RUN_END + (X_STOP - X_RUN_END) * (1 - (1 - u) ** 2), yn, deck)), 0.0, "skid"
    return Vector((X_STOP, yn, deck)), 0.0, "stand"


def noob_keys(E):
    """(v6's erase plan and others read keys: a coarse path through the escape)"""
    T.set()
    return [(tt, noob_pos(E, tt)[0]) for tt in (T.hop0, T.hop1, T.takeoff, T.land2, T.skid0, T.stop)]


def noob_track(E, t):
    p, ph, mode = noob_pos(E, t)
    return p, ph, mode not in ("home", "stand")


def steve_keys(E):
    """From his tree to the bridge's end (4A), out onto the first planks by the sign, and anchored there."""
    a = E.steve_home
    edge = Vector((E.XE + 0.45, E.y_s + 0.3, E.deck))
    stop = Vector((E.x_meet_s, E.y_s, E.deck))
    return [(13.4, a), (14.6, edge), (15.25, stop)]


def steve_track(E, t):
    p, moving = V._track(steve_keys(E), t)
    if p.x > E.XE + 0.2:
        p.z = E.I.height(p.x, p.y) or E.deck
    return p, (t - 13.4) * 2.6 * 2 * math.pi, moving


V.noob_keys, V.noob_track, V.steve_keys, V.steve_track = noob_keys, noob_track, steve_keys, steve_track


# ------------------------------------------------------------------ the erasure (v7)
def _erase_plan7(E):
    """4A sweeps the far side, 4B the middle (as v6). B: the gap opens in front of him (the -7.5 tiles, the pillar
    top under them, the first rainbow piece); the tiles he has run past go behind him. C: the pillars under the
    gap collapse, the takeoff tile and the rest of the near side go. D: the rainbow behind him as he crosses, the
    ramp. 6A: the oak planks (as v6)."""
    T.set()
    drops = sorted(E.tl.get("fx_times", {}).get("meter", []))
    rng = random.Random(4)
    E.erase, E.hold = {}, {}
    nr = b("noob_running")
    w4a = [d for d in drops if b("s4a") <= d < b("s4b")]
    w4b = [d for d in drops if b("s4b") <= d < b("steve_run")]
    wB = [d for d in drops if nr <= d < nr + 1.6]
    wC = [d for d in drops if nr + 2.3 <= d < nr + 3.3]
    wD = [d for d in drops if b("s4d") + 1.7 <= d < b("s6a") - 0.2]
    w6 = [d for d in drops if d >= b("s6a") - 0.1]
    assert wB and wC and wD, (len(wB), len(wC), len(wD))
    obby = [(ob, p) for ob, p in zip(E.objs, E.plan.parts) if p["kind"] != "bridge"]
    obby.sort(key=lambda op: op[1]["at"][0])
    n = len(obby)
    far, mid, near = obby[: int(n * 0.45)], obby[int(n * 0.45): int(n * 0.6)], obby[int(n * 0.6):]

    def spread(items, ticks):
        for k, (ob, p) in enumerate(items):
            E.erase[ob.name] = ticks[min(len(ticks) - 1, int(k * len(ticks) / max(1, len(items))))] + rng.uniform(0, 0.04)

    spread(far, w4a)
    spread(mid, w4b)
    E.gap_parts = []
    rest = []
    for ob, p in near:
        at = Vector(p["at"])
        if p["kind"] == "tile" and abs(at.x + 7.5) < 0.1:                        # the gap: the -7.5 tiles
            lane = abs(at.y - E.y_n) < 1.5
            E.erase[ob.name] = wB[0] if lane else wB[min(2, len(wB) - 1)] + 0.02 * (at.y > E.y_n)
            E.gap_parts.append(ob.name)
        elif (p["kind"] == "obby" and at.z < 12.0 and at.x - p["size"][0] / 2 < -6.0 < at.x + p["size"][0] / 2
              and at.y < E.y_n):
            # the finish pad beside the gap (-8.5..-2.9, y < -28.7): with the side tiles, so C sees the drop under
            # him (r2: it stood level with his feet, the leap read as a hop on a floor)
            E.erase[ob.name] = wB[min(2, len(wB) - 1)] + 0.05
            E.gap_parts.append(ob.name)
        elif p["kind"] == "under" and abs(at.x + 9.0) < 0.1:                     # the pillar under it
            # the whole pillar with the tiles: a hole straight down onto the void (r2: its top stayed 0.35 s, a grey
            # floor; its lower blocks stood under the gap, a grey wall seen from B's low lens)
            E.erase[ob.name] = wB[0] + (0.04 if at.z > 7.0 else 0.1 if at.z > 3.5 else 0.16)
            E.gap_parts.append(ob.name)
        else:
            rest.append((ob, p, at))
    later = wB + wC + wD

    def after(tt):
        return next((d for d in later if d >= tt), later[-1])

    for ob, p, at in rest:
        # behind his heels: once he is 1.2 m past it (his lane), never the ground under him
        passed = None
        if abs(at.y - E.y_n) < 6.0:
            for i in range(400):
                tt = T.hop1 + 0.02 * i
                if noob_pos(E, tt)[0].x >= at.x + 1.2 + p["size"][0] / 2:
                    passed = tt
                    break
        if p["kind"] == "tile" and abs(at.x + 10.5) < 0.1 and at.y < E.y_n - 1.5:
            # the takeoff row's tiles on C's side (between the lens and him): they go in B's wave, with the gap's
            # side tiles (r3: in C they stood in front of the lens, then flashed across half the frame)
            E.erase[ob.name] = wB[min(3, len(wB) - 1)] + rng.uniform(0.04, 0.1)
            continue
        if p["kind"] == "tile" and min(abs(at.x + 10.5), abs(at.x + 13.5)) < 0.1 and at.y >= E.y_n - 1.5:
            # the takeoff tile and the ones beyond it: they crumble behind his heel as he leaves the ground, so the
            # snapped block hangs over open air in C, not in front of the deck (r4)
            E.erase[ob.name] = T.takeoff + 0.12 + rng.uniform(0, 0.14)
            continue
        if passed is not None and passed < T.takeoff + 0.3:
            E.erase[ob.name] = after(max(passed + 0.25, T.tile + 0.1)) + rng.uniform(0, 0.03)
        else:
            E.erase[ob.name] = wC[rng.randrange(len(wC))] + rng.uniform(0, 0.03)
    for pc in E.rainbow:                                    # the rainbow: the first piece opens the gap; the rest
        if abs(pc.c0.x + 5.74) < 0.05:                      # goes behind him as he crosses (D)
            E.erase[pc.ob.name] = wB[0] + 0.03
            E.gap_parts.append(pc.ob.name)
            continue
        passed = next((T.land2 + 0.02 * i for i in range(200)
                       if noob_pos(E, T.land2 + 0.02 * i)[0].x >= pc.c0.x + pc.size[0] / 2 + 1.2), T.stop)
        E.erase[pc.ob.name] = next((d for d in wD if d >= passed + 0.2), wD[-1])
    # the obby and the rainbow are erased on the world's clock (v6: it stops for the freeze, 0.8 s behind the real
    # one after it); everything above is on the real clock (his path, the meter's drops): moved onto the world's
    lag = b("freeze", 1) - b("freeze")
    for ob, _ in near:
        E.erase[ob.name] -= lag
    for pc in E.rainbow:
        E.erase[pc.ob.name] -= lag
    E.ramp_gone = next((d for d in wD if d >= T.land2 + 0.6), wD[0])
    w6 = (w6 + [b("s6a") + 0.3] * 3)[:3]
    for p in E.pieces:
        k = 0 if p.x <= -1 else (1 if p.x <= 1 else 2)
        tt = w6[k] + rng.uniform(0, 0.03)
        for o in [p.ob] + [o for o, _ in p.extra]:
            E.erase[o.name] = tt
            E.hold[o.name] = 0.12
    E.fall_t = w6[2] + 0.12
    # v8 r5: the Noob falls when the planks under his feet go (r4 left him standing on air until Steve's went)
    nx = noob_pos(E, E.fall_t)[0].x
    under = [E.erase[p.ob.name] + E.hold.get(p.ob.name, 0.0) for p in E.pieces if abs(p.x - nx) < 0.75]
    E.fall_tn = min(E.fall_t, max(under)) if under else E.fall_t
    print(f"FALL planks: Steve's go at {E.fall_t:.3f}, the Noob's (x {nx:.2f}) at {E.fall_tn:.3f}; "
          f"pieces {[round(p.x, 2) for p in E.pieces]}", flush=True)
    E.stub_gone = b("ledge_gone") + 0.1
    E.avatar_gone = [w4b[min(len(w4b) - 1, k * 3 + 1)] if w4b else b("s4b") + 0.3 * k for k in range(len(E.avatars))]


V._erase_plan6 = _erase_plan7

_erase_state6 = V._erase_state
FLICKER = ((0.0, 2), (0.17, 1), (0.25, 1))   # E2's last beat: the planks under them blink checkerboard (from T.flicker:
#                                              offset, frames), on the dissolve sound, before 6A erases them for real


def _erase_state7(E, ob, t):
    _erase_state6(E, ob, t)
    if ob.hide_render or not hasattr(E, "plank_names") or ob.name not in E.plank_names:
        return
    if any(T.flicker + o <= t < T.flicker + o + n / FPS for o, n in FLICKER):
        M._swap(ob, E.checker)


V._erase_state = _erase_state7


# ------------------------------------------------------------------ the build (v6's, then v7's additions)
_build6 = V.build


def build(tl, tex_dir, assets, res, samples):
    T.set()
    E = _build6(tl, tex_dir, assets, res, samples)
    _hammer(E)
    _blocks(E)
    _dust(E)
    _storm_fixes(E)
    E.plank_names = {o.name for p in E.pieces for o in [p.ob] + [x for x, _ in p.extra]}
    had = hasattr(E, "mouth")
    E.mouth = getattr(E, "mouth", {})
    V._hold_pose_at(E, T.pick)                              # the pickaxe's last held place (26.5)
    E.pick_m0 = E.S.holder.matrix_world @ E.pick.matrix_world
    if not had:
        del E.mouth
    return E


def _neon(name, rgb, power):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*lin(rgb)[:3], 1)
    bs.inputs["Roughness"].default_value = 0.35
    bs.inputs["Emission Color"].default_value = (*lin(rgb)[:3], 1)
    bs.inputs["Emission Strength"].default_value = power
    return m


def _hammer(E):
    """The BTools hammer (Ep5's): a dark handle in his RIGHT fist (the rig's "sl"), a white head with a cyan
    glowing rim; scale 0 until he whips it out."""
    piv = E.N.arms["sl"]
    root = bpy.data.objects.new("hammer", None)
    E.sc.collection.objects.link(root)
    root.parent = piv
    root.location = (0, -0.05, -1.38)
    hm = bpy.data.materials.new("hammer_handle")
    hm.use_nodes = True
    hb = hm.node_tree.nodes["Principled BSDF"]
    hb.inputs["Base Color"].default_value = (0.05, 0.05, 0.06, 1)
    hb.inputs["Roughness"].default_value = 0.5
    head = bpy.data.materials.new("hammer_head")
    head.use_nodes = True
    nt = head.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.92, 0.94, 0.96, 1)
    bs.inputs["Roughness"].default_value = 0.35
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(lw.outputs["Fresnel"], mx.inputs[0])
    mx.inputs[6].default_value = (0.0, 0.0, 0.0, 1)
    mx.inputs[7].default_value = (0.2, 0.95, 1.0, 1)
    nt.links.new(mx.outputs[2], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 1.8
    E.ham_glow = bs.inputs["Emission Strength"]
    for nm, size, loc, mat in (("hammer_grip", (0.32, 2.3, 0.32), (0, -0.85, 0), hm),
                               ("hammer_head", (0.62, 0.72, 1.35), (0, -2.15, 0), head),
                               ("hammer_band", (0.36, 0.2, 0.36), (0, -1.72, 0), head)):
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.active_object
        ob.name = nm
        ob.scale = size
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width = 0.05
        bv.segments = 2
        ob.data.materials.append(mat)
        ob.parent = root
        ob.location = loc
    E.ham = root
    root.scale = (0, 0, 0)


def _blocks(E):
    """The block the move gizmo snaps under his foot, and the ramp (a Roblox wedge) onto the rainbow: neon parts."""
    neon = _neon("btools_neon", (60, 235, 255), 3.0)
    tl1, xl1 = _land1()
    bpy.ops.mesh.primitive_cube_add(size=1)
    blk = bpy.context.active_object
    blk.name = "btools_block"
    blk.scale = (BLK, 1.4, BLK)
    blk.data.materials.append(neon)
    E.blk = blk
    E.blk_at = Vector((xl1 - 0.05, E.y_n, Z_BLK - BLK / 2))
    blk.location = (0, 0, -3000)
    x0, z0, x1, z1 = RAMP
    zb = 10.35
    hy = 0.7
    vs = [(x0, -hy, zb), (x1, -hy, zb), (x1, hy, zb), (x0, hy, zb), (x0, -hy, z0), (x1, -hy, z1), (x1, hy, z1), (x0, hy, z0)]
    c = Vector((sum(v[0] for v in vs) / 8, 0, sum(v[2] for v in vs) / 8))
    me = bpy.data.meshes.new("btools_ramp")
    me.from_pydata([tuple(Vector(v) - c) for v in vs], [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5),
                                                             (2, 3, 7, 6), (3, 0, 4, 7)])
    me.materials.append(neon)
    ramp = bpy.data.objects.new("btools_ramp", me)
    E.sc.collection.objects.link(ramp)
    E.bramp = ramp
    E.bramp_at = Vector((c.x, E.y_n, c.z))
    E.bramp_box = (Vector((x1 - x0, 2 * hy, max(z0, z1) - zb)), Vector(((x0 + x1) / 2, E.y_n, (zb + max(z0, z1)) / 2)))
    ramp.location = (0, 0, -3000)


def _dust(E):
    """The skid's dust: small tan puffs kicked up from his feet."""
    m = _neon("skid_dust", (226, 204, 168), 0.35)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
    rng = random.Random(19)
    E.dust = []
    for k in range(40):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.14)
        o = bpy.context.active_object
        o.name = f"skid_dust_{k}"
        o.data.materials.append(m)
        o.visible_shadow = False
        o.location = (0, 0, -3000)
        side = 1.0 if k % 2 else -1.0                       # kicked out to both sides of his feet (seen past his legs)
        E.dust.append((o, rng.uniform(T.skid0, T.stop - 0.05), Vector((rng.uniform(0.6, 1.6), side * rng.uniform(0.7, 1.6),
                                                                       rng.uniform(0.6, 1.5))), rng.uniform(0.8, 1.4)))


def _storm_fixes(E):
    """Fix 1: no lightning bolts (the thin white wire). Fix 2: the cloud fades to nothing before its sides and top
    (no box edges), inside v6's own volume (r1 made it twice as wide: the lens sat inside the fog, the silhouette
    washed out and the haze reached the toast shot); only in the storm shot, v6's cloud everywhere else. Fix 3: the
    shockwave ring thin and translucent (Fresnel): the background shows through it everywhere."""
    for segs in E.bolts:
        for ob, _ in segs:
            bpy.data.objects.remove(ob, do_unlink=True)
    E.bolts = []
    cl = E.storm_cloud
    m = cl.data.materials[0]
    nt = m.node_tree
    pv = next(n for n in nt.nodes if n.type == "PRINCIPLED_VOLUME")
    src = pv.inputs["Density"].links[0].from_socket
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    vl = nt.nodes.new("ShaderNodeVectorMath")
    vl.operation = "LENGTH"
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], cmb.inputs["X"])
    nt.links.new(sep.outputs["Y"], cmb.inputs["Y"])
    nt.links.new(cmb.outputs[0], vl.inputs[0])
    fr = nt.nodes.new("ShaderNodeMapRange")                 # radial (the cylinder's radius is 1): full to 0.55,
    fr.interpolation_type = "SMOOTHSTEP"                   # nothing by 0.97
    fr.inputs["From Min"].default_value = 0.55
    fr.inputs["From Max"].default_value = 0.97
    fr.inputs["To Min"].default_value = 1.0
    fr.inputs["To Max"].default_value = 0.0
    nt.links.new(vl.outputs["Value"], fr.inputs["Value"])
    absz = nt.nodes.new("ShaderNodeMath")
    absz.operation = "ABSOLUTE"
    nt.links.new(sep.outputs["Z"], absz.inputs[0])
    fz = nt.nodes.new("ShaderNodeMapRange")                 # top and bottom too
    fz.interpolation_type = "SMOOTHSTEP"
    fz.inputs["From Min"].default_value = 0.3
    fz.inputs["From Max"].default_value = 0.485
    fz.inputs["To Min"].default_value = 1.0
    fz.inputs["To Max"].default_value = 0.0
    nt.links.new(absz.outputs[0], fz.inputs["Value"])
    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    nt.links.new(src, m1.inputs[0])
    nt.links.new(fr.outputs[0], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    nt.links.new(m1.outputs[0], m2.inputs[0])
    nt.links.new(fz.outputs[0], m2.inputs[1])
    nt.links.new(m2.outputs[0], pv.inputs["Density"])
    E.cloud_fall = (fr, fz)                                 # off outside the storm shot (v6's cloud there)
    # a thin tube (v6's was 0.08 of the radius: at 26 m a 2 m band)
    rme = E.ring.data
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.028, major_segments=96, minor_segments=8)
    tmp = bpy.context.active_object
    E.ring.data = tmp.data
    bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.meshes.remove(rme)
    # the ring: Transparent mixed with a magenta-white Emission 4.0 by Layer Weight Fresnel 0.25
    rm = bpy.data.materials.new("shock_ring_v7")
    rm.use_nodes = True
    nt = rm.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.55, 0.95, 1)
    em.inputs["Strength"].default_value = 4.0
    E.ring_power = em.inputs["Strength"]
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    inv = nt.nodes.new("ShaderNodeMath")                    # the rim (grazing) glows, the face to us is see-through
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    cap = nt.nodes.new("ShaderNodeMath")                    # never opaque: at most 45 % emission over the background
    cap.operation = "MULTIPLY"
    cap.inputs[1].default_value = 0.45
    nt.links.new(inv.outputs[0], cap.inputs[0])
    E.ring_cap = cap.inputs[1]
    nt.links.new(cap.outputs[0], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    E.ring.data.materials.clear()
    E.ring.data.materials.append(rm)
    E.ring.visible_diffuse = False
    E.ring.visible_glossy = False


V.build = build


# ------------------------------------------------------------------ per frame: the cast
def cast(E, t, tw, shot):
    tf = E.fall_t
    tg = b("ledge_gone")                                    # the fall starts on the cut into 8A (no jump in-shot)
    if t < tf:
        V.steve_up(E, t, tw, shot)
    elif t < tg:
        _clear_curves(E)
        V.steve_hang(E, t)
    else:
        (_fall6 if shot == "plunge" else fall)(E, t, "S")       # 8B (the 0:49 toast): v6's exactly, as asked
    if t < getattr(E, "fall_tn", tf):                        # v8 r5: the Noob falls when his planks go
        V.noob_up(E, t, tw, shot)
    elif t < tg:
        V.noob_hang(E, t)
    else:
        (_fall6 if shot == "plunge" else fall)(E, t, "N")
    if os.environ.get("CLEAR_DEBUG") and b("s6_grab") - 0.25 <= t <= b("s6_grab") + 0.3:
        _probe_hand(E, t)
    pickaxe(E, t)
    btools(E, t)


def _probe_hand(E, t):
    """Debug: Steve's free hand ("sl") against each of the Noob's arms (segment pivot -> visible end), in metres."""
    bpy.context.view_layer.update()
    h = P6._steve_hand(E.S, "sl")
    out = []
    for side in ("sr", "sl"):
        a = E.N.arms[side].matrix_world.to_translation()
        e = _noob_arm_end(E.N, side)
        ab = e - a
        u = max(0.0, min(1.0, (h - a).dot(ab) / max(1e-9, ab.dot(ab))))
        q = a + ab * u
        out.append(f"{side}: d {(h - q).length:.3f} at {u:.2f} of the arm, h-q {tuple(round(c, 3) for c in (h - q))}")
    print(f"HAND t={t:.3f} " + " | ".join(out), flush=True)


V.cast = cast


def steve_up(E, t, tw, shot):
    from ep09_new import SF
    loc, ph, moving = steve_track(E, t)
    keys = steve_keys(E)
    to_obby = -90.0                                          # facing the obby (-x) from the bridge's end
    if t < b("s4a"):
        return _steve6(E, t, tw, shot)
    if moving:
        p = V.run_cycle(ph)
        d = V._track(keys, t + 0.05)[0] - V._track(keys, t - 0.05)[0]
        yaw = math.degrees(math.atan2(d.x, -d.y)) if d.length > 1e-4 else to_obby
        face = dict(SF["scared"])
        p["arm_sr"] = {"fwd": 18, "out": 22, "elbow": 118, "twist": 40}      # the pickaxe stays on his shoulder
    elif t < keys[0][0]:
        return _steve6(E, t, tw, shot)
    elif t < b("s4d") + 1.15:
        # A: planted at the bridge's end by the sign, leaning out toward the obby, the pickaxe in his left hand,
        # his right arm waving over his head ("Noob! Run!"); then (C) still there, urging
        ar = ss(keys[-1][0], keys[-1][0] + 0.3, t)
        wv = math.sin((t - keys[-1][0]) * 2 * math.pi * 2.1)
        yell = ss(b("steve_run") - 0.2, b("steve_run") + 0.05, t)
        p = {"chest_lean": 6 + 10 * yell, "head_nod": -6, "chest_side": -2,
             # a Minecraft arm raised straight up only reaches his hair (it reads as a hand on his head): the wave
             # swings out to his side, in the picture's plane (A's lens is square in front of him)
             "arm_sl": {"fwd": lerp(20, 24, ar), "out": lerp(15, 124, ar) + 24 * wv,
                        "elbow": lerp(10, 12, ar) + 30 * ar * (0.5 + 0.5 * wv)},
             "arm_sr": {"fwd": 14, "out": 12, "elbow": 22, "twist": 0},                 # the pickaxe low in his left hand
             "foot_sl": {"y": -0.22, "z": 0.0}, "foot_sr": {"y": 0.16, "z": 0.0}}
        yaw = to_obby + 6 * math.sin(t * 1.3)
        face = dict(SF["scared"])
    elif t < b("noob_bridge") + 0.3:
        # D: his right arm out to catch him as he comes in; the Noob skids to a stop in front of him
        k = ss(b("s4d") + 1.15, b("s4d") + 1.5, t)          # out before D's first frame (21.0)
        p = {"chest_lean": lerp(16, 8, k), "head_nod": -4,
             "arm_sl": {"fwd": lerp(24, 78, k), "out": lerp(124, 12, k), "elbow": lerp(27, 12, k)},
             "arm_sr": {"fwd": 14, "out": 12, "elbow": 22, "twist": 0},
             "foot_sl": {"y": -0.22, "z": 0.0}, "foot_sr": {"y": 0.16, "z": 0.0}}
        yaw = to_obby + 4 * ss(T.stop, T.stop + 0.3, t)
        face = dict(SF["scared"])
        if t >= T.stop + 0.15:
            face = dict(SF["stunned"])
    else:
        # E2: the catching arm drops slowly to his side, one blink, the deadpan stare at the Noob
        a = b("noob_bridge")
        drop = ss(a + 0.45, a + 1.45, t)
        turn = ss(a + 0.3, a + 0.9, t)
        p = {"chest_lean": lerp(8, 2, drop), "hips_drop": 0.03, "head_turn": lerp(0, -12, turn), "head_nod": 3,
             "chest_side": 2 * drop,
             "arm_sl": {"fwd": lerp(78, 4, drop), "out": lerp(12, 4, drop), "elbow": lerp(12, 8, drop)},
             "arm_sr": {"fwd": lerp(14, 8, drop), "out": lerp(12, 6, drop), "elbow": lerp(22, 20, drop), "twist": 0}}
        yaw = lerp(-86.0, -60.0, turn)
        face = dict(SF["flat"])
        sb = a + 1.65                                        # one slow blink
        if sb <= t < sb + 0.4:
            face["both_open"] = max(0.06, abs(math.cos(math.pi * (t - sb) / 0.4)))
        face["both_px"] = -0.45 * ss(a + 2.0, a + 2.3, t)
        if t >= b("s6a"):
            face = dict(SF["scared"])
    M.set_steve(E, loc, yaw, p, face, t)


_steve6 = V.steve_up


SKID_LEG = (40.0, 22.0)                  # v8: the heels out in front through the skid (seen from D's lens)


def _blend_pose(a, b_, k):
    """Every pose value lerped a -> b_ (nested dicts too; a value missing on one side counts as 0)."""
    out = {}
    for key in set(a) | set(b_):
        va, vb = a.get(key, 0.0), b_.get(key, 0.0)
        if isinstance(va, dict) or isinstance(vb, dict):
            out[key] = _blend_pose(va if isinstance(va, dict) else {}, vb if isinstance(vb, dict) else {}, k)
        else:
            out[key] = lerp(float(va), float(vb), k)
    return out


def noob_up(E, t, tw, shot):
    from ep09_new import NF
    loc, ph, mode = noob_pos(E, t)
    if mode == "home":
        if b("s2b") <= tw < b("s3a") + 0.3:                  # 2B: a real wave
            k = ss(b("s2b"), b("s2b") + 0.3, tw)
            w0 = b("s2b") + 0.3
            cyc = ss(w0 - 0.05, w0, tw) * (1 - ss(w0 + 1.0, w0 + 1.25, tw))   # two energetic cycles (2 Hz)
            wv = math.sin((tw - w0) * 2 * math.pi * 2.0) * cyc
            wv2 = math.sin((tw - w0) * 2 * math.pi * 1.0) * (1 - cyc) * ss(w0 + 1.0, w0 + 1.25, tw) * 0.35
            p = {"chest_lean": 4 * k, "head_nod": -3 * k, "head_tilt": 9 * wv + 6 * k,
                 "arm_sl": {"fwd": 4, "out": lerp(6, 10, k)},                     # his right arm down at his side
                 "arm_sr": {"fwd": lerp(0, 14, k), "out": lerp(8, 152, k) + 24 * (wv + wv2), "twist": 18 * wv},
                 "leg_sl": {"fwd": 3 * k}, "leg_sr": {"fwd": -2 * k}}
            face = dict(NF["happy"])
            face["m_o"] = 0.35
            face["m_w"] = 2.3
            blink(face, tw, b("s2b") + 1.2)
            M.set_noob(E, E.noob_home, 8.0, p, face, t)
            return
        return _noob6(E, t, tw, shot)
    nr = b("noob_running")
    shout = nr - 0.1 < t < b("noob_running", 1) + 0.1
    face = dict(NF["shout"]) if shout else dict(NF["scared"])
    yaw = 90.0
    ham_arm = None
    if mode == "hop":
        p = {"chest_lean": 10, "arm_sl": {"out": 60, "fwd": 30}, "arm_sr": {"out": 60, "fwd": 30},
             "leg_sl": {"fwd": 25}, "leg_sr": {"fwd": -10}}
    elif mode in ("run", "run2"):
        p = V.run_cycle(ph, steve=False)
        p["chest_lean"] = 18
        sw = math.sin(ph)
        p["arm_sl"] = {"fwd": 75 * sw, "out": 10}                # pumping hard
        p["arm_sr"] = {"fwd": -75 * sw, "out": 10}
        if mode == "run":                                         # the tile ahead goes: a flinch, then he digs in
            fl = ss(T.tile, T.tile + 0.12, t) * (1 - ss(T.tile + 0.3, T.tile + 0.55, t))
            p["chest_lean"] = 18 - 24 * fl
            p["head_nod"] = -10 * fl
            p["arm_sr"] = {"fwd": -75 * sw * (1 - fl) + 60 * fl, "out": 10 + 45 * fl}
            if t < T.equip:
                p["arm_sl"] = {"fwd": 75 * sw * (1 - fl) + 60 * fl, "out": 10 + 45 * fl}
            if T.tile <= t < T.tile + 0.6:
                face = dict(NF["shock"])
        if t >= T.equip:                                          # the hammer out in his right hand
            e = ss(T.equip, T.equip + 0.18, t) * (1 - ss(T.equip + 0.18, T.equip + 0.45, t))
            p["arm_sl"] = {"fwd": 40 + 35 * sw * (1 - e) + 60 * e, "out": 14}
        if mode == "run2":
            # D (v8): the sprint arms swing forward/back only, +-35 (r5's +-75 read from the front as arms flapping
            # in and out), no sideways flare; the hammer held low and a little forward (never up across Steve)
            p["chest_lean"] = 14
            p["arm_sr"] = {"fwd": -35 * sw, "out": 4}
            p["arm_sl"] = {"fwd": 22 + 12 * sw, "out": 5}
            face = dict(NF["shout"], m_o=0.6)
    elif mode == "air1":
        s = (t - T.takeoff) / (_land1()[0] - T.takeoff)
        p = {"chest_lean": 14, "head_nod": 8, "arm_sr": {"out": 70, "fwd": 40},
             "leg_sl": {"fwd": lerp(40, 10, s)}, "leg_sr": {"fwd": lerp(-30, -12, s)}}
        ham_arm = _swing(t, T.swing1)
        face = dict(NF["shout"], m_o=0.9)
    elif mode == "block":
        u = ss(_land1()[0], T.kick, t)
        crouch = math.sin(math.pi * min(1.0, u * 1.2)) * (1 - ss(0.8, 1.0, u))
        p = {"hips_drop": 0.45 * crouch, "chest_lean": 12 + 18 * crouch, "head_nod": 6,
             "arm_sr": {"out": 50, "fwd": 30}, "leg_sl": {"fwd": 30 * crouch}, "leg_sr": {"fwd": 30 * crouch}}
        ham_arm = _swing(t, T.swing1)
        face = dict(NF["shout"], m_o=0.9)
    elif mode == "air2":
        s = (t - T.kick) / (T.land2 - T.kick)
        p = {"chest_lean": 16, "head_nod": 6, "arm_sr": {"out": 65, "fwd": 35},
             "leg_sl": {"fwd": lerp(-25, 35, s)}, "leg_sr": {"fwd": lerp(35, -10, s)}}
        ham_arm = _swing(t, T.swing2)
        face = dict(NF["shout"], m_o=0.9)
    elif mode == "skid":
        # v8: heels planted forward, the spine leaning BACK 15 (braking), the arms angled a little back for balance.
        # Blended from the run's own pose at 21.75 over the 5 frames of the slide (r1 jumped legs ~35 deg in a frame);
        # from D's lens (in front of him) the brake shows as his heels shooting out toward us and his hips dropping
        u = (t - T.skid0) / (T.stop - T.skid0)
        k = ss(0.0, 1.0, u)
        ph0 = (T.skid0 - T.land2) * 3.0 * 2 * math.pi            # the run's phase as the heels plant
        p0 = V.run_cycle(ph0, steve=False)
        sw0 = math.sin(ph0)
        p0["chest_lean"] = 14
        p0["arm_sr"] = {"fwd": -35 * sw0, "out": 4}
        p0["arm_sl"] = {"fwd": 22 + 12 * sw0, "out": 5}
        p1 = {"chest_lean": -15, "head_nod": 4, "arm_sl": {"fwd": -12, "out": 9}, "arm_sr": {"fwd": -18, "out": 10},
              "leg_sl": {"fwd": SKID_LEG[0]}, "leg_sr": {"fwd": SKID_LEG[1]}, "hips_drop": 0.06}
        p = _blend_pose(p0, p1, k)
        p["hips_drop"] = p.get("hips_drop", 0.0) + 0.05 * math.sin(math.pi * k)   # sinks into the slide
        face = dict(NF["scared"])
    else:                                                        # stand: then 5C (as v6) once the line starts
        a = b("noob_bridge")
        if t < a:
            # v8: he settles upright (-15 -> 0) with a small knee-bend recoil (0.06 m -> 0) by 22.25
            k = ss(T.stop, T.stop + 0.3, t)
            look = ss(T.stop + 0.1, T.stop + 0.4, t)
            p = {"chest_lean": lerp(-15, 0, k) + 3 * math.sin(math.pi * k), "head_nod": lerp(4, -10, look),
                 "head_turn": -26 * look, "hips_drop": 0.06 * (1 - k),
                 "leg_sl": {"fwd": lerp(SKID_LEG[0], 0, k)}, "leg_sr": {"fwd": lerp(SKID_LEG[1], 0, k)},
                 "arm_sl": {"fwd": lerp(-12, 14, k), "out": lerp(9, 10, k)}, "arm_sr": {"fwd": lerp(-18, 8, k), "out": lerp(10, 8, k)}}
            yaw = 90.0
            face = dict(NF["confused"]) if look > 0.5 else dict(NF["scared"])
        else:
            pt = ss(a + 0.05, a + 0.4, t)
            # delivered cheerfully (r2: one held pose for 2.5 s): a bounce on the knees, the head rocking side to
            # side, and a jab of the pointing hand, a nod and a dip on each stressed syllable of the take
            # ("Oh!" +0.23, "bridge" +1.23, "mainte-" +1.65, "-nance!" +1.97); he settles, proud, after it
            st = sum(k * math.exp(-((t - a - c) / 0.09) ** 2) for c, k in ((0.23, 1.0), (1.23, 1.0), (1.65, 0.8),
                                                                              (1.97, 1.0)))
            live = 1 - 0.6 * ss(a + 2.25, a + 2.7, t)
            bob = math.sin((t - a) * 7.5) * live
            sway = math.sin((t - a) * 3.6 + 0.6) * live
            p = {"chest_lean": 4 + 4 * bob + 7 * st, "chest_side": 4 * sway, "hips_drop": 0.03 * (1 + bob) + 0.07 * st,
                 "head_turn": lerp(-26, -28, pt), "head_nod": -4 - 8 * st, "head_tilt": 10 * sway,
                 "arm_sr": {"fwd": lerp(10, 138, pt) + 14 * st - 5 * bob, "out": lerp(6, 22, pt)},   # up at the
                 #                                                                         sign (clear of Steve's arm)
                 "arm_sl": {"fwd": 12 + 8 * bob + 10 * st, "out": 10}}
            yaw = lerp(90.0, 30.0, ss(a - 0.05, a + 0.35, t))
            face = dict(NF["happy"]) if t < b("s6a") else dict(NF["shock"])
            if T.flicker <= t < b("s6a"):
                face = dict(NF["confused"])
    if ham_arm is not None:
        p["arm_sl"] = ham_arm
    M.set_noob(E, loc, yaw, p, face, t)


_noob6 = V.noob_up


def _swing(t, t0):
    """A BTools swing with the hammer (his right arm): up and back, then down at the target (contact t0 + 0.3)."""
    up_ = ss(t0 - 0.05, t0 + 0.2, t)
    dn = ss(t0 + 0.2, t0 + 0.32, t)
    back = 1 - ss(t0 + 0.5, t0 + 0.9, t)
    return {"fwd": (40 + 130 * up_ - 95 * dn) * back + 40 * (1 - back), "out": 15}


V.steve_up, V.noob_up = steve_up, noob_up


def btools(E, t):
    """The hammer (out at 18.3, gone into pixels as the line starts), the snapped block (19.6, checkerboard at the
    kick, gone), the ramp (20.6, gone behind him), the move gizmos, the skid's dust."""
    # the hammer
    if T.equip - 0.04 <= t < T.unequip + 0.3:
        # whipped out over ~9 frames: it grows out of his fist, overshoots and settles, flaring cyan as it forms
        u = (t - T.equip + 0.04) / 0.36
        s = 1.0 if u >= 1 else (1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2) * min(1.0, u * 1.6)
        if t >= T.unequip:                                  # the unequip: it flickers out into pixels
            v = (t - T.unequip) / 0.3
            s = (1 - v) * (1.0 if int(t * FPS) % 2 else 0.55)
        E.ham.scale = (s, s, s)
        E.ham_glow.default_value = 1.8 + 7.0 * math.exp(-((t - T.equip - 0.12) / 0.16) ** 2) \
            + 6.0 * ss(T.unequip, T.unequip + 0.1, t) \
            + 5.0 * sum(math.exp(-((t - x) / 0.06) ** 2) for x in (T.snap1, T.snap2))
    else:
        E.ham.scale = (0, 0, 0)
    # the block
    gone1 = T.kick + 0.22
    if T.snap1 <= t < gone1:
        E.blk.location = E.blk_at
        M._swap(E.blk, E.checker if t >= T.kick else None)
    else:
        E.blk.location = (0, 0, -3000)
    if T.snap2 <= t < E.ramp_gone + 0.22:
        E.bramp.location = E.bramp_at
        M._swap(E.bramp, E.checker if t >= E.ramp_gone else None)
    else:
        E.bramp.location = (0, 0, -3000)
    # the gizmos: the cyan selection box with the RGB move arrows, from two frames before the snap (the wireframe,
    # white on its first frame) until 0.35 s after
    specs = []
    for ts, size, c in ((T.snap1, (BLK, 1.4, BLK), E.blk_at), (T.snap2, tuple(E.bramp_box[0]), E.bramp_box[1])):
        if ts - 2.0 / FPS <= t < ts + 0.35:
            specs.append({"m": Matrix.Translation(c), "size": size, "mode": "move",
                          "k": 1.0 if t < ts - 1.0 / FPS else 0.0, "w": 0.04})
    E.giz.draw(specs)
    # the dust
    for o, t0, v, sc in E.dust:
        s = t - t0
        if 0 <= s < 0.9:
            foot = noob_pos(E, t0)[0]
            # kicked up fast (into frame above his feet while he slides), then drifting (air drag)
            o.location = (foot + Vector((0, 0, 0.08)) + Vector((v.x, v.y, 1.3 * v.z)) * 0.75 * (1 - math.exp(-5.0 * s))
                          + Vector((0, 0, -0.3 * s * s)))
            k = sc * (0.9 + 1.4 * s) * (1 - s / 0.9)
            o.scale = (k, k, k)
        else:
            o.location = (0, 0, -3000)


# ------------------------------------------------------------------ the hang (v7)
HANG_S7 = {"chest_lean": -3, "head_nod": -8, "arm_sr": {"fwd": 186, "out": 4, "elbow": 4},
           "arm_sl": {"fwd": 3, "out": 1, "elbow": 2}, "foot_sl": {"y": 0.04, "z": 0.02}, "foot_sr": {"y": -0.1, "z": 0.08}}
HANG_N7 = {"chest_lean": -4, "head_nod": -10, "head_tilt": -6, "arm_sr": {"fwd": 180, "out": 2},
           "arm_sl": {"fwd": 38, "out": -18}, "leg_sl": {"fwd": 4}, "leg_sr": {"fwd": -4}}
GRIP_DY = 0.0                              # along the pier from Steve's line: clear of the fence posts
GRIP_IN = 0.06                             # his left hand on top of the pier's top plank: this far in from the face
GRIP_Z = 0.07                              # the fist's middle above the deck (palm on the wood)
WRIST_IN = 0.10                            # the visible end of the Noob's arm this far above Steve's hand point: Steve's
#                                            fist's mesh ends 0.14 below that point, so his hand closes 24 cm down his arm
#                                            (12 cm read end to end from the low lenses: the arm's sides must show by the fist)
WRIST_BACK = 0.135                         # ...with the arm's end just behind the fist (toward the wall; every hang camera
#                                            looks at the wall): his arm is 0.47 m across, the fist 0.27 m; level, his arm's
#                                            face was 0.10 m nearer the lens and hid the fist (the reviewer's "end to end")


def _grip(E):
    return Vector((WALL + GRIP_IN, E.y_s + GRIP_DY, E.deck + GRIP_Z))


def _idle_head(E, key):
    from ep09_new import flat
    return float(flat(E.lib["idle (Benly 2.2)"]).get(key, 0.0))


def _clear_curves(E):
    """v8 r3: the wall-clearance turn of each hanging body, measured at every frame of the hang once, then held over
    +-0.5 s (running max) and smoothed (0.17 s): applied per frame, it can't jump between frames (r3's per-frame solve
    jumped where the swinging legs changed the shape it measured: the Noob popped at 30.50 and 30.92)."""
    if getattr(E, "clear_curve", None) is not None:
        return
    import numpy as np
    E.clear_curve = {}
    ts = [E.fall_t + 2 * i / FPS for i in range(int((b("ledge_gone") - E.fall_t) * FPS / 2) + 2)]   # every 2nd frame
    for key in ("steve", "noob"):
        E.clear_measuring, E.clear_meas = key, []
        for tt in ts:
            V.steve_hang(E, tt)
            if key == "noob":
                V.noob_hang(E, tt)
        a = np.array([m for _, m in E.clear_meas], dtype=float)
        tt_ = np.array([m for m, _ in E.clear_meas], dtype=float)
        w = 6                                               # +-0.5 s (samples are 2 frames apart)
        mx = np.array([a[max(0, i - w):i + w + 1].max() for i in range(len(a))])
        g = np.exp(-0.5 * (np.arange(-6, 7) / 2.0) ** 2)
        g /= g.sum()
        sm = np.convolve(np.pad(mx, 6, mode="edge"), g, mode="valid")
        E.clear_curve[key] = (tt_, sm)
    E.clear_measuring = None


def _clear_rot(ob, pivot, axis, clear_fn, limit, max_deg=24.0, E=None, key=None, t=None):
    """Turn `ob` about `pivot` by the smallest angle that brings clear_fn() under `limit` (bisection, ~0.02 deg).
    With E/key/t: while the hang is being measured, record that angle; once measured, apply the smoothed curve."""
    if E is not None:
        cur = (getattr(E, "clear_curve", None) or {}).get(key)
        if cur is not None and getattr(E, "clear_measuring", None) != key:
            import numpy as np
            V._rot_about(ob, pivot, axis, math.radians(float(np.interp(t, cur[0], cur[1]))))
            bpy.context.view_layer.update()
            return
    bpy.context.view_layer.update()
    if clear_fn() < limit:
        if E is not None and getattr(E, "clear_measuring", None) == key:
            E.clear_meas.append((t, 0.0))
        return
    base = ob.matrix_world.copy()
    lo, hi = 0.0, max_deg
    for _ in range(11):
        mid = 0.5 * (lo + hi)
        ob.matrix_world = base
        V._rot_about(ob, pivot, axis, math.radians(mid))
        bpy.context.view_layer.update()
        if clear_fn() < limit:
            hi = mid
        else:
            lo = mid
    ob.matrix_world = base
    V._rot_about(ob, pivot, axis, math.radians(hi))
    bpy.context.view_layer.update()
    if E is not None and getattr(E, "clear_measuring", None) == key:
        E.clear_meas.append((t, hi))


def steve_hang(E, t):
    """6A's drop and grab, then the dead hang: his left hand on top of the pier's top plank, his right arm straight
    down round the Noob's left wrist."""
    from ep09_new import SF
    deck = E.deck
    grip = _grip(E)
    p = json.loads(json.dumps(HANG_S7))
    face = dict(SF["scared"])
    tg = b("s6_grab")
    s = t - tg
    if t < tg and getattr(E, "clear_measuring", None) is None:
        return _fall_body(E, t, "steve")                    # v8 r5: the fall itself (see _fall_body)
    # v8 r3: no 7.3 Hz "tremble" (at 24 fps it aliased into a frame-to-frame shake, and the Noob hangs from that hand):
    # a slow strain in the arm instead
    p["arm_sr"]["fwd"] += 1.2 * math.sin(t * 2 * math.pi * 0.7)
    if t < tg:                                               # (r4's fall: kept only to measure the hang's clearance
        #                                                       exactly as r4 did, so the hang itself is unchanged)
        u = ss(E.fall_t, tg, t)
        s0 = t - E.fall_t
        p["arm_sr"] = {"fwd": lerp(60, 186, u), "out": 6, "elbow": lerp(40, 4, u)}
        p["arm_sl"] = {"fwd": lerp(60, 10, u), "out": lerp(25, 8, u), "elbow": lerp(30, 4, u)}
        start = Vector((E.x_meet_s, E.y_s, deck - 0.5 * G * s0 * s0))
        M.set_steve(E, start, lerp(-60.0, YAW_HANG, u), p, face, t)
        if u > 0.55:
            bpy.context.view_layer.update()
            h = P6._steve_hand(E.S, "sr")
            k = ss(0.55, 1.0, u)
            E.S.holder.location = Vector(E.S.holder.location) + (grip - h) * k
    else:
        jolt = math.exp(-5.0 * max(0.0, s - 0.12)) * math.cos(9.0 * max(0.0, s - 0.12)) if s > 0.12 else 0.0
        live = getattr(E, "clear_measuring", None) is None
        if live and s < 0.75:
            # v8 r5: the catch's jolt starts at the grab, from 0 (r4's switched on whole at grab+0.12: a one-frame
            # pop at 27.29), and hands over to r4's by 0.75 s (the next shot is r4's, unchanged)
            j5 = 1.6 * math.exp(-5.0 * s) * math.sin(9.0 * s)
            jolt = lerp(j5, jolt, ss(0.5, 0.75, s))
        p["chest_lean"] = -3 - 6 * jolt
        p["arm_sl"]["fwd"] = 3 + 4 * jolt
        if live and s < 0.75:
            # r5 review: the catches give: each catching arm closes bent and straightens under the weight (the
            # hand stays where it holds; the body decelerates over ~0.2 s, not in a frame): his on the plank at the
            # grab (the Noob's catch: see below)
            fade = 1 - ss(0.5, 0.75, s)
            p["arm_sr"]["elbow"] = p["arm_sr"].get("elbow", 0.0) + 50 * math.exp(-s / 0.06) * fade
        # v8 r3: his legs hang and sway slowly (r2's 1.1 Hz kick with a hard corner, solved through the knee each
        # frame, flicked the legs' shape from frame to frame)
        sc1 = math.sin(t * 2 * math.pi * 0.35)
        sc2 = math.sin(t * 2 * math.pi * 0.35 + 1.9)
        p["foot_sl"] = {"x": 0.0, "y": 0.12 + 0.04 * sc1, "z": 0.18 + 0.03 * sc2}
        p["foot_sr"] = {"x": 0.0, "y": 0.08 + 0.04 * sc2, "z": 0.24 + 0.03 * sc1}
        if live and s < 0.75:
            # v8 r5: the legs carry the fall on past the grab (knees up and forward), then hang again
            c2 = _bump(s, 0.14) * (1 - ss(0.5, 0.75, s))
            p["foot_sl"]["z"] += 0.22 * c2
            p["foot_sl"]["y"] += 0.10 * c2
            p["foot_sr"]["z"] += 0.16 * _bump(s, 0.18) * (1 - ss(0.5, 0.75, s))
            p["foot_sr"]["y"] += 0.06 * c2
        p["chest_side"] = 3 * math.sin(t * 1.3)
        # v8 r3: his head turn starts from the idle base pose's own value (r2/r3 set it from 0 the frame the look
        # began: the idle's turn snapped away in one frame at 28.54)
        ht0 = _idle_head(E, "head_turn")
        p["head_turn"] = ht0
        if t >= b("noob_respawn") + 0.6:
            k = ss(b("noob_respawn") + 0.6, b("noob_respawn") + 1.0, t)
            p["head_nod"] = lerp(-8, 24, k)
            p["head_turn"] = lerp(ht0, -10, k)
        if t >= b("steve_no") - 0.2:
            face = dict(SF["flat"])
        if t >= b("look_down"):
            k = ss(b("look_down"), b("look_down", 1), t)
            p["head_nod"] = lerp(24, 38, k)
            p["head_turn"] = lerp(-10, 6, k)
            face = dict(SF["scared"])
        if t >= b("steve_what"):
            face = dict(SF["scared"])
            face.update({"m_o": 0.3})
        M.set_steve(E, grip + Vector((0, 0, -2.0)), YAW_HANG, p, face, t, grip=grip, grip_sides=("sr",))
        bpy.context.view_layer.update()
        sw = V.noob_swing(t) * 0.18
        V._rot_about(E.S.holder, grip, "X", sw)
        sn = s - 0.12
        if live and 0.0 < sn < 0.75:
            # r5 review 2: the Noob's catch gives through Steve's whole body: the weight pulls him round his ledge
            # hand (his free hand down with the Noob's wrist), a few degrees and back. (A bent waiting arm put the
            # closed hand in the falling arm's path: the arm slid through it.) Turned the way that lowers that hand.
            th = math.radians(6.0) * _bump(sn, 0.08) * (1 - ss(0.5, 0.75, s))
            bpy.context.view_layer.update()
            h0 = P6._steve_hand(E.S, "sl").z
            m_ = E.S.holder.matrix_world.copy()
            V._rot_about(E.S.holder, grip, "X", th)
            bpy.context.view_layer.update()
            if P6._steve_hand(E.S, "sl").z > h0:
                E.S.holder.matrix_world = m_
                V._rot_about(E.S.holder, grip, "X", -th)
            bpy.context.view_layer.update()
    # his body below the shoulder clear of the wall (the gripping arm wraps the rim): turned by the smallest angle that
    # clears, solved continuously (r2's 3-degree steps flipped between frames as he swung: the hang's vibration)
    _clear_rot(E.S.holder, grip, "Y", lambda: V._clear_of_wall(V._steve_world_pts(E), deck - 0.75), WALL - CLEAR,
               E=E, key="steve", t=t)
    if os.environ.get("CLEAR_DEBUG") and getattr(E, "clear_measuring", None) is None:
        bpy.context.view_layer.update()
        print(f"CLEAR steve t={t:.3f} {V._clear_of_wall(V._steve_world_pts(E), deck - 0.75):.3f} "
              f"limit {WALL - CLEAR:.3f}", flush=True)


def noob_hang(E, t):
    from ep09_new import NF
    deck = E.deck
    p = json.loads(json.dumps(HANG_N7))
    face = dict(NF["scared"])
    tc = b("s6_grab") + 0.12
    # his legs sway under the weight (a slow noise, small), his right arm in at his chest
    n1 = math.sin(t * 2 * math.pi * 0.43) + 0.5 * math.sin(t * 2 * math.pi * 1.07 + 1.3)
    n2 = math.sin(t * 2 * math.pi * 0.51 + 2.0) + 0.5 * math.sin(t * 2 * math.pi * 0.93 + 0.4)
    p["leg_sl"] = {"fwd": 6 + 7 * n1, "out": 4}
    p["leg_sr"] = {"fwd": -4 + 7 * n2, "out": 4}
    p["arm_sl"] = {"fwd": 40 + 6 * math.sin(t * 2 * math.pi * 0.6), "out": -18}
    p["chest_twist"] = 5 * math.sin(t * 1.3)
    if t < tc and getattr(E, "clear_measuring", None) is None:
        return _fall_body(E, t, "noob")                     # v8 r5: the fall itself (see _fall_body)
    if t < tc:                                               # (r4's fall: kept only for the clearance measurement)
        u = ss(E.fall_t, tc, t)
        s0 = t - E.fall_t
        p["arm_sr"] = {"fwd": lerp(80, 180, u), "out": 4}
        p["arm_sl"] = {"fwd": lerp(80, 40, u), "out": lerp(30, -18, u)}
        free = Vector((E.x_meet_n + 0.6 * u, E.y_n, deck - 0.5 * G * s0 * s0))
        M.set_noob(E, free, lerp(30.0, YAW_HANG, u), p, face, t)
        if u > 0.5:
            bpy.context.view_layer.update()
            at_free = Vector(E.N.root.location)
            _hang_on_wrist(E, t, p, face, 0.0)
            E.N.root.location = at_free.lerp(Vector(E.N.root.location), ss(0.5, 1.0, u))
        return
    if t >= b("noob_respawn") - 0.1:
        k = ss(b("noob_respawn") - 0.1, b("noob_respawn") + 0.3, t)
        p["head_nod"] = lerp(-10, -30, k)
        face = dict(NF["confused"])
    if t >= b("noob_oh") - 0.15:
        face = dict(NF["worried"])
    if t >= b("look_down"):
        k = ss(b("look_down"), b("look_down", 1), t)
        p["head_nod"] = lerp(-30, 32, k)
        face = dict(NF["scared"])
    sc = t - tc
    live = getattr(E, "clear_measuring", None) is None and sc < 0.75
    if live:                                                 # v8 r5: his legs carry the fall on past the catch
        e_ = math.exp(-3.5 * sc) * (1 - ss(0.5, 0.75, sc))
        p["leg_sl"]["fwd"] += 22 * e_ * math.sin(2 * math.pi * 1.6 * sc)
        p["leg_sr"]["fwd"] -= 18 * e_ * math.sin(2 * math.pi * 1.6 * sc + 0.5)
    _hang_on_wrist(E, t, p, face, V.noob_swing(t) * 0.8)
    if os.environ.get("CLEAR_DEBUG") and getattr(E, "clear_measuring", None) is None:
        meshes = [o for o in [E.N.root] + list(E.N.root.children_recursive) if o.type == "MESH"]
        print(f"CLEAR noob t={t:.3f} {V._clear_of_wall(V._bbox(meshes), E.deck):.3f} limit {WALL - CLEAR:.3f}",
              flush=True)


def _bump(s, tau):
    """0 at s=0, a peak of 1 at s=tau, gone by ~6 tau: (s/tau) e^(1 - s/tau) (a critically damped give)."""
    return 0.0 if s <= 0 else (s / tau) * math.exp(1.0 - s / tau)


def _spy(name, call):
    """Run `call` and return the last (loc, yaw, pose, face) it gave M.<name> (set_steve / set_noob)."""
    rec = {}
    orig = getattr(M, name)

    def spy(E_, loc, yaw, pose_d, face, t, *a, **kw):
        rec.update(pose=json.loads(json.dumps(pose_d)), face=dict(face))
        return orig(E_, loc, yaw, pose_d, face, t, *a, **kw)
    setattr(M, name, spy)
    try:
        call()
    finally:
        setattr(M, name, orig)
    bpy.context.view_layer.update()
    return rec


def _fall_ends(E):
    """v8 r5, once: each body's last frame standing (its pose and placement in the world) and its first frame
    hanging (Steve's grab at s6_grab, the Noob caught 0.12 s later): the fall runs between the two."""
    if getattr(E, "_fall", None) is not None:
        return E._fall
    from ep09_new import flat
    _clear_curves(E)
    lag = b("freeze", 1) - b("freeze")
    tg = b("s6_grab")
    tc = tg + 0.12
    F = {}
    t0 = E.fall_t - 1e-4
    r0 = _spy("set_steve", lambda: V.steve_up(E, t0, t0 - lag, "drop"))
    m0 = E.S.holder.matrix_world.copy()
    r1 = _spy("set_steve", lambda: V.steve_hang(E, tg))
    m1 = E.S.holder.matrix_world.copy()
    idle = flat(E.lib["idle (Benly 2.2)"])
    full = lambda d: {**idle, **flat(d)}                     # Steve's pose: a missing value is the idle pose's own
    F["steve"] = (E.fall_t, m0, full(r0["pose"]), tg, m1, full(r1["pose"]))
    t0 = E.fall_tn - 1e-4
    r0 = _spy("set_noob", lambda: V.noob_up(E, t0, t0 - lag, "drop"))
    m0 = E.N.root.matrix_world.copy()
    V.steve_hang(E, tc)
    r1 = _spy("set_noob", lambda: V.noob_hang(E, tc))
    m1 = E.N.root.matrix_world.copy()
    F["noob"] = (E.fall_tn, m0, flat(r0["pose"]), tc, m1, flat(r1["pose"]))
    for k, (a_, ma, _, b_, mb, _) in F.items():
        d = ma.to_translation() - mb.to_translation()
        ang = math.degrees(ma.to_quaternion().rotation_difference(mb.to_quaternion()).angle)
        print(f"FALL {k}: {a_:.3f} -> {b_:.3f} drop {d.z:.2f} m, across {d.xy.length:.2f} m, "
              f"accel {2 * d.z / (b_ - a_) ** 2:.1f} m/s2, turn {ang:.1f} deg", flush=True)
    E._fall = F
    return F


def _fall_body(E, t, who):
    """v8 r5: the fall from the vanished planks to the grab (the creator: Steve "turned in his place before falling";
    r4 jumped him off his spot on the fall's first frame, tumbled him, lifted him and turned him over before the
    hang). Now: still from where he stood, he drops with gravity (from rest, accelerating, timed to reach the hang
    at the grab), drifts toward the pier as he goes, the grabbing arm reaching up ahead of the body, the rest of the
    pose easing into the hang's; his small turn (the standing yaw to the hang's) spread over the whole fall. The
    Noob the same, from the moment the plank under him goes, to Steve's catch."""
    from ep09_new import SF, NF, unflat
    F = _fall_ends(E)[who]
    t0, m0, p0, t1, m1, p1 = F
    u = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
    k = ss(0.0, 1.0, u)
    reach = ss(0.0, 0.7, u)                                   # the catching arm leads
    arm = "arm_sr."                                           # Steve's on the plank, the Noob's up to Steve's hand
    pose = {key: lerp(float(p0.get(key, 0.0)), float(p1.get(key, 0.0)), reach if key.startswith(arm) else k)
            for key in set(p0) | set(p1)}
    l0, q0, _ = m0.decompose()
    l1, q1, _ = m1.decompose()
    loc = l0.lerp(l1, k)
    loc.z = l0.z + (l1.z - l0.z) * u * u                      # from rest, constant acceleration: gravity
    rot = q0.slerp(q1, k)
    # r5 review: the limbs live while falling (the Noob fell as a statue; Steve's legs hung dead): slow enough not to
    # alias (under 2 Hz), in from the planks going, out into the hang's pose by the catch
    sf = t - t0
    f = ss(0.0, 0.2, u) * (1 - ss(0.75, 1.0, u))
    w = 2 * math.pi
    if who == "steve":
        pose["arm_sr.out"] = pose.get("arm_sr.out", 0.0) + 45 * math.sin(math.pi * reach)   # beside his head, not
        #                                                                                       across his face
        for side, ph in (("sl", 0.0), ("sr", math.pi)):
            pose[f"foot_{side}.z"] = pose.get(f"foot_{side}.z", 0.0) + 0.24 * f * (0.5 + 0.5 * math.sin(w * 1.7 * sf + ph))
            pose[f"foot_{side}.y"] = pose.get(f"foot_{side}.y", 0.0) + 0.12 * f * math.sin(w * 1.7 * sf + ph + 1.0)
    else:
        pose["arm_sl.fwd"] = pose.get("arm_sl.fwd", 0.0) + 60 * f * math.sin(w * 1.8 * sf)        # windmilling
        pose["arm_sl.out"] = pose.get("arm_sl.out", 0.0) + 30 * f * (0.5 + 0.5 * math.cos(w * 1.8 * sf))
        pose["leg_sl.fwd"] = pose.get("leg_sl.fwd", 0.0) + 32 * f * math.sin(w * 1.6 * sf + 0.4)    # kicking
        pose["leg_sr.fwd"] = pose.get("leg_sr.fwd", 0.0) + 32 * f * math.sin(w * 1.6 * sf + 0.4 + math.pi)
        pose["chest_lean"] = pose.get("chest_lean", 0.0) - 8 * f
        pose["head_tilt"] = pose.get("head_tilt", 0.0) + 8 * f * math.sin(w * 0.9 * sf)
    if who == "steve":
        M.set_steve(E, Vector((0, 0, 0)), 0.0, unflat(pose), dict(SF["scared"]), t)
        ob = E.S.holder
    else:
        M.set_noob(E, Vector((0, 0, 0)), 0.0, unflat(pose), dict(NF["scared"]), t)
        ob = E.N.root
    ob.matrix_world = Matrix.LocRotScale(loc, rot, m1.to_scale())
    bpy.context.view_layer.update()


def _hang_on_wrist(E, t, p, face, swing):
    """The Noob's left hand ("sr") up through Steve's right fist ("sl"): the fist closed round his wrist. Placed by
    the visible end of his arm on its own axis (not its bounding box's top, which shifts as he swings; not the
    axis point at N.arm_len, which lies 0.30 m past the mesh: the gap at 0:28-0:32 in the v7 r1 render)."""
    bpy.context.view_layer.update()
    h = P6._steve_hand(E.S, "sl")
    M.set_noob(E, h + Vector((0, 0, -2.6)), YAW_HANG, p, face, t)
    bpy.context.view_layer.update()
    top = _noob_arm_end(E.N, "sr")
    E.N.root.location = Vector(E.N.root.location) + (h + Vector((WRIST_BACK, 0, WRIST_IN)) - top)
    bpy.context.view_layer.update()
    V._rot_about(E.N.root, h, "X", swing)
    meshes = [o for o in [E.N.root] + list(E.N.root.children_recursive) if o.type == "MESH"]
    _clear_rot(E.N.root, h, "Y", lambda: V._clear_of_wall(V._bbox(meshes), E.deck), WALL - CLEAR, E=E, key="noob", t=t)


def _noob_arm_end(N, side):
    """The far end of the Noob's arm mesh on the arm's own axis, in the world (the mesh is rigid on its pivot, so
    the end's depth in the pivot's space is measured once)."""
    piv = N.arms[side]
    cache = N.__dict__.setdefault("_arm_end_z", {})
    if side not in cache:
        inv = piv.matrix_world.inverted()
        zs = [(inv @ ch.matrix_world @ v.co).z for ch in piv.children_recursive if ch.type == "MESH"
              for v in ch.data.vertices]
        cache[side] = min(zs)
    return piv.matrix_world @ Vector((0, 0, cache[side]))


V.steve_hang, V.noob_hang, V._hang_on_wrist = steve_hang, noob_hang, _hang_on_wrist


def _steve_world_pts(E):
    """Steve's mesh corners in the world: his rig is instanced by the holder (v6's version left them in the rig's
    own space, so its wall checks never caught anything: the calves in the wall at 0:48)."""
    hm = E.S.holder.matrix_world
    out = []
    for o in V._steve_meshes(E):
        mw = hm @ o.matrix_world
        out += [mw @ Vector(c) for c in o.bound_box]
    return out


V._steve_world_pts = _steve_world_pts


def pickaxe(E, t):
    """Held until 26.5, then let go: it spins down into the chasm, away from the Noob, out of frame in ~10 frames."""
    tr = T.pick
    pf = E.pick_free
    if t < tr:
        E.pick.hide_render = False
        pf.location = (0, 0, -3000)
        return
    E.pick.hide_render = True
    s = t - tr
    m0 = E.pick_m0
    p0 = m0.to_translation()
    pos = p0 + Vector((-1.5, -0.3, -5.0)) * s + Vector((0, 0, -0.5 * G * s * s))   # out, clear of their legs
    rot = m0.to_quaternion() @ Quaternion(Vector((0.2, 1.0, 0.35)).normalized(), 14.0 * s)
    pf.matrix_world = Matrix.Translation(pos) @ rot.to_matrix().to_4x4() @ Matrix.Diagonal(m0.to_scale()).to_4x4()
    pf.hide_render = s > 1.2


V.pickaxe = pickaxe


# ------------------------------------------------------------------ the fall (v7: clear of the wall)
_fall6 = V.fall                            # 8B keeps v6's (the creator: "keep the 0:49 toast and framing")
FALL_START = 1.5                           # metres further from the wall (screen-left in 8A) from the cut on
FALL_PUSH = 1.4                            # and pushed this much more by the blast
WALL_GAP = 0.35                            # nothing of either of them within this of the wall's face, ever


def fall(E, t, k):
    from ep09_new import SF, NF
    t0 = b("ledge_gone")
    s = t - t0
    out = FALL_START + FALL_PUSH * (1 - math.exp(-s / 0.12))
    g = 7.5
    zs = -0.5 * g * max(0.0, s - 0.08) ** 2
    beat = 1.0 if int((t * FPS) // 6) % 2 == 0 else -1.0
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
        bpy.context.view_layer.update()
        for _ in range(12):                                  # never into the wall (feet, calves): pushed out
            mx = max(q.x for q in V._steve_world_pts(E))
            if mx < WALL - WALL_GAP:
                break
            E.S.holder.location = Vector(E.S.holder.location) - Vector((mx - (WALL - WALL_GAP) + 0.02, 0, 0))
            bpy.context.view_layer.update()
    else:
        p = {"chest_lean": -8, "chest_twist": 14 * math.sin(t * 2.0 + 1.0), "head_nod": -16,
             "arm_sl": {"fwd": 140 - 45 * beat, "out": 40 + 30 * beat}, "arm_sr": {"fwd": 140 + 45 * beat, "out": 40 - 30 * beat},
             "leg_sl": {"fwd": 30 + 35 * sm, "out": 8}, "leg_sr": {"fwd": -10 - 40 * math.sin(t * 2 * math.pi * 1.5), "out": 6}}
        sep = 0.6 * ss(0.0, 0.8, s)
        base = Vector((WALL - 0.75 - out * 1.05 - sep, E.y_s + 0.4 + 1.2 * sep, E.deck - 4.2 + zs * 1.03))
        M.set_noob(E, base, YAW_HANG, p, dict(NF["shout"], m_o=1.0, m_w=1.4), t)
        E.N.root.rotation_mode = "XYZ"
        E.N.root.rotation_euler = (math.radians(-72) * tip - roll, -0.25 * roll, E.N.root.rotation_euler[2])
        bpy.context.view_layer.update()
        for _ in range(12):
            pts = V._bbox([o for o in [E.N.root] + list(E.N.root.children_recursive) if o.type == "MESH"])
            mx = max(q.x for q in pts)
            if mx < WALL - WALL_GAP:
                break
            E.N.root.location = Vector(E.N.root.location) - Vector((mx - (WALL - WALL_GAP) + 0.02, 0, 0))
            bpy.context.view_layer.update()


V.fall = fall


# ------------------------------------------------------------------ the storm's shockwave (v7)
_storm6 = V.storm


def storm(E, t, shot):
    """v6's storm (bolts gone at build), and the shockwave as a translucent ring that grows from behind the
    silhouette toward us, always square to the lens: it sweeps out past the frame's edges, never across the lens."""
    _storm6(E, t, shot)
    fr, fz = E.cloud_fall
    soft = shot == "storm"
    fr.inputs["From Min"].default_value, fr.inputs["From Max"].default_value = (0.55, 0.97) if soft else (5.0, 6.0)
    fz.inputs["From Min"].default_value, fz.inputs["From Max"].default_value = (0.3, 0.485) if soft else (5.0, 6.0)
    a, e = b("shockwave"), b("ledge_gone")
    if not (a <= t < e and shot == "storm"):
        E.ring.location = (0, 0, -3000)
        return
    rise = ss(b("s7a"), b("null_1") + 0.6, t)
    c = E.storm_c + Vector((0, 0, lerp(-46.0, 0.0, rise) + 4.0))
    name, t0, t1 = V.which(t)
    cam = V._cam(E, t, name, t0, t1)[0]
    u = min(1.0, (t - a) / (e - a))
    w = u * (2 - u)
    to_cam = cam - c
    dist = to_cam.length
    centre = c + to_cam.normalized() * (dist - 14.0) * w * 0.85     # never nearer than ~14 m to the lens
    r = lerp(3.0, 22.0, ss(0.0, 1.0, u) * 0.6 + u * 0.4)        # a smooth, steady growth (r1: 13 m in 0.2 s)
    E.ring.location = centre
    E.ring.rotation_mode = "QUATERNION"
    E.ring.rotation_quaternion = to_cam.to_track_quat("Z", "Y")
    E.ring.scale = (r, r, r * 1.6)
    E.ring_power.default_value = 4.0
    # see-through (r2: a 0.45 cap read as a solid white tube) and gone by u 0.4 (47.23): it crosses the frame's
    # edges at 47.27, so it has faded out before it gets there
    E.ring_cap.default_value = 0.16 * (1 - ss(0.12, 0.4, u))
    LOOK["flash"] = max(LOOK.get("flash", 0.0), 0.35 * math.exp(-((t - a) / 0.06) ** 2))


V.storm = storm


# ------------------------------------------------------------------ the cameras (v7's new shots)
_cam6 = V._cam


def _cam(E, t, shot, t0, t1):
    XE, deck, Y0 = E.XE, E.deck, E.Y0
    up = Vector((0, 0, 1))
    ul = (t - t0) / max(1e-3, t1 - t0)
    if shot == "hold":
        # A (40 mm): Steve by the sign at the bridge's end, leaning out toward the obby; the sign behind him
        hs = P6._head(E.S.face, E.S.holder)
        f = Vector((E.x_meet_s, E.y_s, deck + 1.25))
        # square in front of him (he faces the obby): his waving arm swings in the picture's plane; the sign at his
        # right shoulder
        loc = f + Vector((-5.2, -1.0, 0.2)) + Vector((0.25, 0.05, 0.0)) * ul
        return loc, f + Vector((0.2, 0.55, 0.35)), 40, 4.0, None, 0.16, up
    if shot == "gap":
        # B (30 mm): low, front three-quarter, pulling back fast ahead of him; the gap opening between us
        p = noob_pos(E, t)[0]
        # low over the bridge's first piece, just past the gap: the hole (-9..-6) fills the lower foreground, he runs
        # at us beyond it (30 % of the frame's height growing to 60 %), the camera pulling back
        # back over the bridge (x -3), 2 m up, 17 degrees down: the hole's near edge (-6) at the frame's bottom, the
        # hole across the lower third, the Noob running at it (his head just under the top edge at the start)
        cam = Vector((lerp(-3.2, -2.5, ss(t0, t1, t)), E.y_n - 0.9, deck + 2.0))
        pitch = math.radians(17.0)
        return cam, cam + Vector((-10.0, 0.9 * 0.3, -10.0 * math.tan(pitch))), 30, 64.0, None, 0.25, up
    if shot == "leap":
        # C (28 mm): low side angle tracking the leap; the low sun and the collapsing pillars behind him
        # front three-quarter, ahead of him and off his lane (his face, never his back; he comes at us and to the
        # right, as in B and D), the obby's pillars behind him; clear of the finish pad (y < -28.7) on the -y side
        # r3: out past the island's -y side, low, looking across the open gap row: the drop
        # under him fills the lower half (the gap's tiles, its pillars and the finish pad gone); still front 3/4
        p = noob_pos(E, t)[0]
        x = lerp(-8.6, -5.6, ss(t0, t1, t)) * 0.5 + p.x * 0.5
        # below the deck, looking up (r3: at deck height every tile's top lined up with his feet): the tiles are
        # slabs seen from under, the open air of the gap under his feet and the snapped block
        # r4: forward toward the bridge (front 3/4): his face, never his back; just under the deck and out to the
        # side so the line to him passes over the rainbow's top (x+4.6 / deck-1.5 put its underside across him)
        cam = Vector((x + 2.4, E.y_n - 6.8, deck - 1.0))
        return cam, Vector((x - 0.3, E.y_n, deck + 0.7 + 0.6 * (p.z - deck))), 28, 64.0, None, 0.2, up
    if shot == "skid":
        # D (35 mm): from behind Steve (over his right shoulder), back across the bridge: the Noob sprints in
        # over the stub, behind him on his right (clear of the island's plants): Steve at the left edge, the Noob
        # skidding in at the middle
        # 35 mm; tilting down as he arrives, so the skid and its dust (at his feet) are in frame
        # over his right shoulder, high: all of the Noob in frame as he arrives 3.3 m away (head to the dust at his
        # feet), tilting from 12 to 20 degrees down as he comes in
        # (y -26.35: between Steve's head and the bridge's fence, which hid his legs from -25.8)
        cam = Vector((5.2, -26.35, deck + 2.4)) + Vector((-0.1, 0.0, 0.0)) * ul
        pitch = math.radians(lerp(10.0, 19.5, ss(T.skid0 - 0.4, T.stop, t)))
        return cam, Vector((-1.5, -26.2, deck + 2.4 - 6.7 * math.tan(pitch))), 35, 64.0, None, 0.14, up
    if shot == "ledge":
        loc, look, lens, fs, fo, sh, up_ = _cam6(E, t, shot, t0, t1)
        u = ss(t0, t1, t)
        look = Vector((WALL - 2.6 - 0.8 * u, E.y_s, deck - 2.0 - 1.6 * u))     # they are 1.5 m+ further out
        return loc, look, lens, fs, fo, sh, up_
    return _cam6(E, t, shot, t0, t1)


V._cam = _cam


# ------------------------------------------------------------------ the meadow (v7: the obsidian portal)
PORTAL_OPEN = 6.0 / FPS                   # it opens in 6 frames from the first frame after the black
PORTAL_SHUT = 10.0 / FPS                  # collapses in 10 frames: 2 of anticipation (1.0 -> 1.1), 8 down to 0 (v8)
PORTAL_K = 1.6                            # v8: 1.6x bigger (a full-size Noob drops through it; r5's read as a toy box)
PORTAL_TILT = 45.0                        # v8: its face pitched 45 deg down: a trapdoor in the sky
PORTAL_YAW = -60.0                        # v8 r2: turned off the 9A lens so the tilt reads
RIFT8 = Vector((0.8, 1.4, 15.0))          # v8: high in open sky above the canopy (from 9A ~50 deg up), set back along his arc
_forest6 = V.build_forest


def build_forest(tl, tex_dir, assets, res, samples):
    T.set()
    E = _forest6(tl, tex_dir, assets, res, samples)
    mm = bpy.data.materials.get("rift_mote")              # the sparks purple, not blown to white
    if mm:
        bs = mm.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (0.35, 0.08, 0.6, 1)
        bs.inputs["Emission Color"].default_value = (0.55, 0.12, 1.0, 1)
        bs.inputs["Emission Strength"].default_value = 5.0
    E.rift.hide_render = True
    E.rift.location = (0, 0, -500)
    E.P.root.location = (0, 0, -500)
    E.rift_at = E.spot + RIFT8
    # the Noob's half height at his built size (he turns about his middle as he tumbles, not about his feet)
    from noob import pose_noob
    pose_noob(E.N, {"root_yaw": 0})
    E.N.root.location = (0, 0, 0)
    bpy.context.view_layer.update()
    pts = V._bbox([o for o in [E.N.root] + list(E.N.root.children_recursive) if o.type == "MESH"])
    E.n_half = 0.5 * (max(q.z for q in pts) - min(q.z for q in pts))
    E.n_mid = 0.5 * (max(q.z for q in pts) + min(q.z for q in pts))   # his middle above his root
    E.N.root.location = (0, 0, -500)
    return E


V.build_forest = build_forest


def noob_out_time():
    return b("s9a") + 0.25                                 # 52.57: he drops out as soon as it is fully open


def portal_times():
    o0 = b("s9a")
    c0 = b("s9a") + 0.677                  # v8: 53.00 (on the portal-close sound), gone by 53.42
    return o0, o0 + PORTAL_OPEN, c0, c0 + PORTAL_SHUT


def _portal_rot(E, cam_loc):
    """Its front (-y) toward the camera, pitched PORTAL_TILT down (the top leaning toward us): a trapdoor."""
    to_cam = cam_loc - E.rift_at
    flat = Vector((to_cam.x, to_cam.y, 0)).normalized()
    # r1: faced square to 9A, the 45 deg pitch cancelled the camera's ~50 deg look up and it read as a flat upright
    # door. Turned PORTAL_YAW away (its opening toward screen-left, the cherry side), the pitch shows: keystoned,
    # its underside and thickness in view, a trapdoor in the sky
    flat = Quaternion(Vector((0, 0, 1)), math.radians(PORTAL_YAW)) @ flat
    R = Vector((0, -1, 0)).rotation_difference(flat)
    return R @ Quaternion(Vector((1, 0, 0)), math.radians(PORTAL_TILT))


def _portal_scale(t):
    o0, o1, c0, c1 = portal_times()
    if t < o0 or t >= c1:
        return None
    if t >= c0:                                            # 2 frames out to 1.1, then 8 frames in to 0, easing in
        f = (t - c0) * FPS
        if f < 2:
            return (lerp(1.0, 1.1, f / 2),) * 3
        u = min(1.0, (f - 2) / 8)
        k = 1.1 * (1 - u ** 2.2)
        return (max(k, 1e-3),) * 3
    sx = ss(o0, o1, t) * 0.4 + 0.6 if t < o1 else 1.0
    return (sx, 1.0, sx)


V.noob_out_time = noob_out_time


def _portal(E, t, cam_loc):
    """v8: the obsidian portal, 1.6x, a trapdoor pitched 45 deg down high in the open sky; it opens in 6 frames and
    collapses in 10 (1.0 -> 1.1 -> 0, uniformly), with a burst of purple embers as it goes (53.4)."""
    P = E.P
    o0, o1, c0, c1 = portal_times()
    C = E.rift_at
    Rt = _portal_rot(E, cam_loc)
    sc = _portal_scale(t)
    if sc is None:
        P.root.location = (0, 0, -500)
        k = 0.0
    else:
        P.root.rotation_mode = "QUATERNION"
        P.root.rotation_quaternion = Rt
        P.root.scale = tuple(PORTAL_K * c for c in sc)
        P.root.location = C - (Rt @ Vector((0, 0, P.h / 2 * PORTAL_K * sc[2])))
        k = sc[0]
    front = Rt @ Vector((0, -1, 0))
    E.rift_light.location = C + front * 1.5
    E.rift_light.data.energy = 4000.0 * min(1.0, k)
    # the embers: a burst from its middle as it snaps shut, flying out and fading (53.37 -> 53.9)
    ax, az = Rt @ Vector((1, 0, 0)), Rt @ Vector((0, 0, 1))
    e0, e1 = c1 - 0.05, c1 + 0.5
    for i, (o, a0, r, dz, w) in enumerate(E.rift_motes):
        if not (e0 <= t < e1):
            o.location = (0, 0, -500)
            continue
        s_ = (t - e0) / (e1 - e0)
        ang = 2 * math.pi * i / len(E.rift_motes) + a0 * 0.3
        rad = (0.3 + 4.2 * (1 - (1 - s_) ** 2)) * (0.75 + 0.25 * r / 2.4)
        o.location = C + ax * (rad * math.cos(ang)) + az * (rad * math.sin(ang)) + front * 0.4 + Vector((0, 0, -1.2 * s_ * s_))
        k_ = max(1e-3, (1 - s_) * 1.5)
        o.scale = (k_, k_, k_)


def _cam9a(E):
    """9A's camera position (the portal and the drop are staged to it, in every shot)."""
    g9 = Vector((E.spot.x - 4.5, E.spot.y - 7.8, 0.0))
    return Vector((g9.x, g9.y, E.ground(g9.x, g9.y) + 2.2))


def _drop(E, t, cam_loc):
    """v8: out through the portal's light at full size (he starts behind its membrane), facing the camera three-
    quarter, windmilling and kicking, a 120-degree backward tumble (head-first out, upright by the cut), on one
    gravity arc that lands him on his spot at the landing time. Returns his middle."""
    from ep09_new import NF
    tl_, tout = V.noob_land_time(), noob_out_time()
    T_ = tl_ - tout
    s = t - tout
    Rt = _portal_rot(E, cam_loc)
    front = Rt @ Vector((0, -1, 0))
    p0 = E.rift_at + Rt @ Vector((0, 0.9, 0))                # his middle, behind the membrane
    v0 = front * 2.5                                        # pushed out through it (toward us, then gravity)
    goal = E.spot + Vector((0, 0, E.n_mid))
    # across: one smooth arc (out toward us, curving onto his spot)
    h0, hv, hg = Vector((p0.x, p0.y, 0)), Vector((v0.x, v0.y, 0)), Vector((goal.x, goal.y, 0))
    hacc = (hg - h0 - hv * T_) * (2.0 / (T_ * T_))
    hpos = h0 + hv * s + hacc * (0.5 * s * s)
    # down: gravity (quadratic ease-in) until he is falling ~10 m/s, then steady to the ground, so the 9B landing
    # shot sees him drop in from the top of frame over several frames (a pure gravity arc from this high is a blur)
    D, vd0 = p0.z - goal.z, -v0.z
    t1 = 0.45 * T_
    vmax = (D - 0.5 * vd0 * t1) / (T_ - 0.5 * t1)
    a_ = (vmax - vd0) / t1
    dz = vd0 * s + 0.5 * a_ * s * s if s < t1 else vd0 * t1 + 0.5 * a_ * t1 * t1 + vmax * (s - t1)
    c = Vector((hpos.x, hpos.y, p0.z - dz))
    tc9 = tl_ - 0.3
    u = min(1.0, s / max(0.1, tc9 - 0.12 - tout))
    pitch = 120.0 * (1 - u) ** 2 if u < 1 else 0.0          # +120 (head-first, face down) -> 0 (upright)
    yaw = lerp(32.0, 0.0, ss(0.0, 1.0, u))                  # three-quarter to us, turning square by the cut (9B: 0)
    wm = math.degrees(2 * math.pi * 2.2 * t)
    kick = math.sin(2 * math.pi * 3.2 * t)
    # the last quarter second: limbs brace into the landing's first pose (arms 40 fwd / 30 out, legs up to sit)
    br = ss(tl_ - 0.28, tl_ - 0.02, t)

    def _arm(cur, tgt):
        d = ((tgt - cur + 180.0) % 360.0) - 180.0           # the short way round
        return cur + d * br
    pose_d = {"chest_lean": lerp(6, -8, br), "head_nod": lerp(-10, -14, br), "head_tilt": 8 * math.sin(t * 9) * (1 - br),
              "arm_sl": {"fwd": _arm(wm % 360.0, 40.0), "out": lerp(28, 30, br)},
              "arm_sr": {"fwd": _arm((wm + 180.0) % 360.0, 40.0), "out": lerp(28, 30, br)},
              "leg_sl": {"fwd": lerp(38 * kick, 80, br)}, "leg_sr": {"fwd": lerp(-38 * kick, 75, br)}}
    M.set_noob(E, Vector((0, 0, 0)), yaw, pose_d, NF["shout"], t)
    E.N.root.rotation_mode = "XYZ"
    e = E.N.root.rotation_euler
    E.N.root.rotation_euler = (math.radians(pitch), math.radians(6 * math.sin(t * 6)), e[2])
    E.N.root.scale = (E.n_k,) * 3                           # never scaled: his built size from the first frame
    bpy.context.view_layer.update()
    mid = E.N.root.matrix_world @ Vector((0, 0, E.n_mid / E.n_k))
    E.N.root.location = c - (mid - E.N.root.location)
    return c


def apply_forest(E, t):
    """9A: the portal in the blue sky over the canopy (open 52.3), he drops out (52.8), it collapses with a ring of
    sparks (gone by 53.5), the camera follows him down. 9B/9C as v6, with the curious "O" and Steve's squint."""
    from ep09_new import NF, SF
    LOOK.clear()
    tl_, tout = V.noob_land_time(), noob_out_time()
    o0, o1, c0, c1 = portal_times()
    # ---- the Noob
    rest_end = Vector((0.1, -1.2, 0))
    if t < tout:
        M.set_noob(E, Vector((0, 0, -500)), 0, {}, NF["shout"], t)
    elif t < tl_:
        E.n_mid_at = _drop(E, t, _cam9a(E))                # v8: full size, through the membrane, a tumbling arc
    else:
        s = t - tl_
        f = s * FPS
        if f < 3:
            sz = lerp(1.0, 0.85, f / 3)
        elif f < 8:
            sz = lerp(0.85, 1.08, (f - 3) / 5)
        elif f < 12:
            sz = lerp(1.08, 1.0, (f - 8) / 4)
        else:
            sz = 1.0
        g0, g1, g2, g3 = tl_ + 0.4, tl_ + 0.62, tl_ + 0.85, tl_ + 1.12
        walk0 = b("s9c") - 0.35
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
            face = dict(NF["shock"]) if t < g3 else (dict(WONDER) if t >= b("noob_where") - 0.15 else dict(NF["confused"]))
            if t < g3 + 0.5:
                face = dict(NF["confused"]) if t >= g2 else dict(NF["shock"])
            M.set_noob(E, E.spot, 0, pose_d, face, t)
            E.N.root.scale = (E.n_k / math.sqrt(sz), E.n_k / math.sqrt(sz), E.n_k * sz)
        else:
            u = min(1.0, (t - walk0) / (b("s9c", 1) - walk0))
            s2 = u * (2 - u)
            p = E.spot.lerp(rest_end, s2)
            p.z = E.ground(p.x, p.y)
            ph = (t - walk0) * 1.8 * 2 * math.pi * (1 - 0.35 * u)
            sw = math.sin(ph) * (1 - ss(0.55, 1.0, u))
            k = ss(0.55, 1.0, u)
            spot_s = ss(b("s9c", 1) - 0.95, b("s9c", 1) - 0.55, t)
            pose_d = {"head_turn": lerp(18 * math.sin((t - walk0) * 1.7), -7.4, k) - 32 * spot_s, "head_nod": -4 * (1 - k),
                      "arm_sl": {"fwd": -28 * sw + 12 * k + wl[0], "out": 10 * k + wl[1]},
                      "arm_sr": {"fwd": 28 * sw + 12 * k + wr[0], "out": 10 * k + wr[1]},
                      "leg_sl": {"fwd": 30 * sw}, "leg_sr": {"fwd": -30 * sw}}
            M.set_noob(E, p + Vector((0, 0, 0.04 * abs(sw))), 0, pose_d, dict(WONDER), t)
            E.N.root.scale = (E.n_k,) * 3
    if t < tl_:
        E.N.root.scale = (E.n_k,) * 3
    # ---- the petals and the grass (as v6)
    for k, (o, d, ph, w) in enumerate(E.petals):
        if k < 30 and tout - 0.1 <= t < tl_ + 0.3:
            s = t - tout
            c = E.rift_at + Vector((0, 0, -1.5)) + (E.spot - E.rift_at) * 0.45
            o.location = c + Vector((d.x * 2.2, d.y * 2.2, d.z * 3.0 - 0.9 * s)) + Vector((0.3 * math.sin(t * 2 + ph), 0, 0))
            o.rotation_euler = tuple(w * t)
        elif k >= 30 and tl_ <= t < tl_ + 2.6:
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
    # ---- Steve: walking down, he sees the stranger: a cautious, suspicious squint from 9C on
    ws0, ws1 = b("s9c") - 0.3, b("s9c") + 1.25
    pos = V.STEVE_V6_FROM.lerp(V.STEVE_V6, min(1.0, max(0.0, (t - ws0) / (ws1 - ws0))))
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
    yaw = yaw_to(V.STEVE_V6_FROM, V.STEVE_V6)
    M.set_steve(E, pos, yaw, sp, dict(SQUINT) if t >= b("s9c") else SF["neutral"], t)
    # ---- the camera
    from ep10_p2_omg import handheld
    bpy.context.view_layer.update()
    hn = P6._head(E.N.face)
    tc9 = tl_ - 0.3
    if t < tc9:
        # 9A (24 mm): the portal in the sky over the canopy; he drops out; it collapses; the camera follows him down
        g9 = Vector((E.spot.x - 4.5, E.spot.y - 7.8, 0.0))
        loc = Vector((g9.x, g9.y, E.ground(g9.x, g9.y) + 2.2))
        sky = E.rift_at + Vector((0, 0, -2.5))
        down = E.n_mid_at if (tout <= t < tl_ and getattr(E, "n_mid_at", None) is not None) else E.spot
        k = ss(tout + 0.15, tc9, t)
        look = sky.lerp(down, k)
        lens, fs, sh = 24, 64.0, 0.07
        focus = (sky - loc).length
    elif t < b("s9c"):
        g9 = Vector((-3.8, 0.4, 0.0))
        loc = Vector((g9.x, g9.y, E.ground(g9.x, g9.y) + 1.2))
        look = E.spot + Vector((0, 0, lerp(1.0, 1.7, ss(tl_ + 0.55, tl_ + 1.25, t))))
        lens, fs, sh = 45, 3.5, 0.08 + 0.5 * math.exp(-((t - tl_) / 0.08) ** 2)
        focus = (E.spot - loc).length
    else:
        loc = Vector((0.9, -2.6, E.ground(0.9, -2.6) + 1.2))
        sv = Vector((V.STEVE_V6.x, V.STEVE_V6.y, E.ground(V.STEVE_V6.x, V.STEVE_V6.y) + 1.2))
        look = (hn + Vector((0, 0, -0.2))).lerp(sv, 0.2)
        lens, fs, sh = 28, 3.5, 0.12
        focus = (hn - loc).length
    _portal(E, t, _cam9a(E))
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


V.apply_forest = apply_forest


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
    for k, v in V.ALIAS.items():
        if v in B:
            B[k] = B[v]
    T.set()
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
            if part == "forest":
                w0 = b("noob_where")
                for fr_ in range(int((w0 + 0.35) * FPS), int((w0 + 0.8) * FPS) + 1):
                    d_ = E.mouth.get("noob", {}).get(fr_)
                    if d_:
                        d_["m_o"] = max(d_.get("m_o", 0.0), 0.85)
        if part == "island":
            # cuts for the motion blur: every shot, the ledge, the drop, the freeze, the pickaxe's release, the
            # snapped block and the ramp appearing and going, the hammer's equip
            # (v8 r5: not the fall's start any more: the fall is continuous from the standing pose, so it blurs)
            E.cuts = sorted([t0 for _, t0 in V.shot_bounds()] + [E.stub_gone, b("freeze"), T.pick,
                            T.snap1, T.kick + 0.22, T.snap2, E.ramp_gone + 0.22, T.equip])
            M._render(E, fr, out, V.apply_island, V.finish)
        else:
            tl_ = V.noob_land_time()
            E.cuts = [b("s9a"), tl_ - 0.3, b("s9c"), noob_out_time()]
            M._render(E, fr, out, apply_forest, V.finish_forest)


if __name__ == "__main__":
    main()
