"""Episode 2, 62.67-64.61 s (the shot 'go'): "Into the portal. Now!"

The dive has driven them back. Steve scrambles in with three heavy steps, plants, flings the pickaxe arm at the portal, stamps on
"Now!" and coils to run; the Noob stumbles in on stiff legs, shakes and jolts at the shout. The camera is low and close: it rushes
in beside Steve, swings round in front of the two faces and gives way before them, already on the next shot's path.

Only while `on` is true, from cut to cut. Every last key is the first pose of the next shot (RUN), so the cut joins. Everything is
a pure function of the time; the times below are the chapter's seconds (RUN's clock).

For the sound: STEPS holds every real contact, (time, who).
"""
import math

from mathutils import Matrix, Vector

import fix_ep02_0215_64ef as FIX
import fix_ep02_0368_108f as DASH
import fix_ep02_0385_c917 as SWING
import fix_ep02_0646_6d5c as RUN
from ep10_entrance import lerp, ss

R = None                                    # the movie_ep02 module (it sets this when it has loaded)

kf, _sp, clock, _axis = FIX.kf, DASH._sp, RUN.clock, FIX._axes
END = RUN.T0                                # 64.613: the next shot begins
NOW = 64.02                                 # where "Now!" starts (read off the plan, not measured from the voice): he lifts his foot
STAMP = NOW + 0.16                          # ... and it comes down

STEPS = [(62.90, "steve"), (63.02, "noob"), (63.14, "steve"), (63.24, "noob"), (63.38, "steve"), (63.46, "noob"), (63.62, "steve"),
         (63.66, "noob"), (STAMP, "steve")]


def on(E, t):
    return R.b("steve_go") <= t < R.b("run") and not getattr(E, "film", False) and not getattr(E, "gait_recording", False)


# ------------------------------------------------------------------ Steve: his way and his feet
S_A, S_YAW0 = RUN.S_A, RUN.S_YAW0
F0, L0 = _axis(S_YAW0)                      # to the portal, and to his left (the lens's side)
# metres along the line to the portal; 0 is where the next shot finds him
S_WAY = [(62.35, -1.28), (62.45, -1.17), (62.653, -0.95), (62.90, -0.62), (63.14, -0.31), (63.38, -0.06), (63.50, 0.03), (63.74, 0.0),
         (64.06, -0.03), (64.20, 0.06), (64.40, 0.0), (END, 0.0)]
WIDE = 0.13
S_R = S_A + F0 * 0.05 - L0 * 0.22           # where his feet stand as RUN begins (RUN._s_feet)
S_L = S_A - F0 * 0.07 + L0 * 0.22


def _at(along, side):
    return S_A + F0 * along + L0 * (side * WIDE)


#          lift,  down,  to, how high, toes down behind him, toes up ahead
S_SL = (_at(-1.25, -1), [(62.60, 62.90, _at(-0.42, -1), 0.21, -34, 12), (63.17, 63.38, S_R, 0.18, -30, 12)])
S_SR = (_at(-0.85, 1), [(62.92, 63.14, _at(-0.20, 1), 0.19, -32, 12), (63.40, 63.62, S_L, 0.12, -22, 8),
                        (NOW - 0.06, STAMP, S_L, 0.36, -8, 10)])                 # the stamp: the knee on the lens's side comes right up
S_TOE = {"foot_sl": [(63.17, 0), (63.38, -16)], "foot_sr": [(63.40, 0), (63.62, 18)]}        # a planted foot keeps its heading


def s_at(c):
    return S_A + F0 * _sp(c, S_WAY)


def _step(c, start, steps):
    """(where, how high, its pitch) of one of his feet: on its spot in the grass, or on the way to the next one."""
    def rolled(w):
        return RUN.TOE * math.sin(math.radians(RUN.HEEL * w)), -RUN.HEEL * w
    spot = start
    for a, d, to, high, back, front in steps:
        if c < a:
            return (spot, *rolled(ss(a - RUN.PEEL, a, c)))
        if c < d:
            u = (c - a) / (d - a)
            x, up = min(1.0, u / 0.93), math.sin(math.pi * u ** 0.8)
            z, pitch = rolled(1 - ss(0.0, 0.25, u))
            return spot.lerp(to, x * x * (3 - 2 * x)), high * up + z, lerp(back, front, u) * up + pitch
        spot = to
    return spot, 0.0, 0.0


def _s_feet(c, p):
    """({foot: its place under the hip, in metres}, how far the hips must be down for his legs to reach)"""
    out, need = {}, -9.0
    for key, s, (start, steps) in (("foot_sl", -1, S_SL), ("foot_sr", 1, S_SR)):
        pos, up, pitch = _step(c, start, steps)
        rel = pos - p
        x, y = rel.dot(L0) - s * 0.125, -rel.dot(F0)
        need = max(need, 0.75 - math.sqrt(max(0.1, 0.745 ** 2 - x * x - y * y)) - up)
        out[key] = {"x": x, "y": y, "z": up, "yaw": kf(c, S_TOE[key]), "pitch": pitch}
    return out, need


# ------------------------------------------------------------------ Steve's body
# how far his hips are down: his knees give just after each contact
S_HIPS = [(62.45, 0.33), (62.653, 0.28), (62.80, 0.15), (62.90, 0.16), (62.96, 0.26), (63.07, 0.11), (63.14, 0.15), (63.20, 0.26),
          (63.31, 0.11), (63.38, 0.16), (63.46, 0.31), (63.60, 0.17), (63.67, 0.21), (63.84, 0.11), (64.00, 0.10), (64.09, 0.09),
          (STAMP, 0.18), (64.25, 0.36), (64.35, 0.25), (64.47, 0.17), (END, 0.09)]
# the whole of him from the hip joints up, and his back on top of it
S_TIP = [(62.45, 13), (62.80, 12), (62.96, 15), (63.07, 11), (63.20, 15), (63.31, 11), (63.46, 17), (63.64, 9), (63.86, 2), (64.07, 0),
         (64.22, 13), (64.38, 7), (END, 0)]
S_CHEST = [(62.45, 18), (62.80, 12), (62.96, 17), (63.07, 11), (63.20, 17), (63.31, 11), (63.46, 18), (63.62, 9), (63.84, 1), (64.07, -7),
           (64.22, 16), (64.38, 7), (64.52, -3), (END, -4)]
S_TWIST = [(62.45, 6), (62.653, 4), (62.90, -8), (63.14, 12), (63.38, 14), (63.46, 15), (63.60, 3), (63.78, 12), (64.07, 17), (64.20, 5),
           (64.40, 12), (END, 12)]                                               # + his right shoulder forward
# fwd, out, elbow, twist in his chest's frame. The pickaxe arm stays low while he runs and is drawn back beside his hip; then the fist is
# thrown at the portal at the height of his chest: from this low lens an arm at shoulder height would hide his face. For "Now!" the elbow
# goes back beside his ribs and the fist is thrown out again. Only in the end does it come up, to where the next shot has it
S_PICK = [(62.45, (26, 14, 34, 0)), (62.653, (-2, 14, 40, 0)), (62.90, (28, 14, 42, 0)), (63.14, (-6, 14, 42, 0)), (63.32, (8, 14, 40, 0)),
          (63.46, (-14, 12, 44, 0)), (63.60, (70, 4, 4, 0)), (63.72, (61, 4, 5, 0)), (63.94, (59, 5, 9, 0)), (64.08, (-20, 9, 74, 0)),
          (64.20, (66, 4, 3, 0)), (64.30, (60, 4, 8, 0)), (64.43, (34, 4, 46, 14)), (END, (62, 4, 36, 31))]
OPEN = [(63.46, 0.0), (63.60, 1.0), (64.30, 1.0), (64.56, 0.0)]                  # so far the pointing arm keeps its aim as the back bends
# (the free arm close to his side and behind him, clear of the Noob in the lens)
S_FREE = [(62.45, (14, 8, 60, 0)), (62.653, (38, 6, 70, 0)), (62.90, (-30, 10, 40, 0)), (63.14, (42, 6, 70, 0)), (63.38, (-32, 10, 42, 0)),
          (63.60, (6, 6, 54, 0)), (63.80, (-12, 6, 38, 0)), (64.07, (-28, 6, 50, 0)), (64.21, (-6, 6, 58, 0)), (64.42, (3, 6, 26, -4)),
          (END, (8, 6, 14, -8))]
# where the pickaxe points, whatever the arm does: degrees forward from straight up (90: level, at the portal). Level it stays below both
# faces; it comes up in the gap between them once the fist has been drawn back. 43 is what RUN's grip (tipped 80) makes at the cut
S_TOOL = [(62.45, 95), (63.14, 96), (63.46, 102), (63.60, 92), (63.94, 92), (64.08, 98), (64.20, 92), (64.30, 90), (64.43, 50), (END, 43)]
# his head: + is his left, where the dragon climbs away behind the lens
S_TURN = [(62.45, 62), (62.653, 60), (63.30, 56), (63.70, 46), (64.0, 45), (64.20, 40), (END, 32)]
S_NOD = [(62.45, -6), (63.38, -5), (63.70, -10), (63.98, -8), (64.20, -3), (END, 0)]


def _grip(E, c, fwd, elbow, lean):
    """The handle turned in his left fist (FIX.grip has just put it back into the film's grip: 65 degrees forward of straight up
    with the arm hanging, and back with the forearm as that comes up)."""
    fist = Matrix.Translation(E.pick_home[0])
    tip = FIX._rot(FIX.X, _sp(c, S_TOOL) - 65 + fwd + elbow - lean).to_matrix().to_4x4()
    E.pick.matrix_basis = fist @ tip @ fist.inverted() @ E.pick.matrix_basis


def _tip(E, c):
    return _sp(c, S_TIP) if getattr(E, "swing_hinge", False) else 0.0            # (a rig that cannot: then his back does it all)


def after(E, t, pz):
    """Once M.set_steve has posed him: tipped forward over his legs."""
    SWING._bend(E, _tip(E, clock(t)), 0.0, pz["hips_drop"])


def steve(E, t):
    """(place, yaw, pose, face)"""
    from ep09_new import SF
    c = clock(t)
    q = s_at(c)
    tip, twist = _tip(E, c), _sp(c, S_TWIST)
    lean = _sp(c, S_CHEST) + _sp(c, S_TIP)
    chest, turn = lean - tip, _sp(c, S_TURN)
    pick = dict(zip(DASH.NAMES, _sp(c, S_PICK)))
    pick["fwd"] += lean * kf(c, OPEN)
    _grip(E, c, pick["fwd"], pick["elbow"], lean)
    pz = {"root_yaw": kf(c, [(63.30, 0), (63.62, -14)]), "chest_lean": chest, "chest_side": 0, "chest_twist": twist,
          "arm_sl": dict(zip(DASH.NAMES, _sp(c, S_FREE))), "arm_sr": pick}
    pz.update(FIX._aim_head(tip, twist, 0, chest, turn, _sp(c, S_NOD), 0))
    feet, need = _s_feet(c, q)
    k_ = R.STEVE_FOOT
    for key, x in feet.items():
        pz[key] = dict(x, x=x["x"] * k_, y=x["y"] * k_, z=x["z"] * k_)
    pz["hips_drop"] = max(_sp(c, S_HIPS), need) * k_
    face = dict(SF["scared"])                                                    # RUN's face (the mouth this far open: he never blinks)
    face.update({"both_to": 0.36, "both_tm": 0.40, "both_ti": 0.36, "both_ps": 0.6, "bb_raise": 0.5, "bb_tilt": -0.85,
                 "m_o": 0.64, "m_arch": 0.2, "both_px": R._clamp(-0.012 * turn, -0.3, 0.3),
                 "both_py": 0.2 * ss(63.48, 63.62, c) * (1 - ss(64.24, 64.44, c))})   # up at the dragon
    return Vector((q.x, q.y, E.ground(q.x, q.y))), S_YAW0, pz, face


# ------------------------------------------------------------------ the Noob: stiff legs, no knees
N_A, N_BACK = RUN.N_A, Vector((0.10, -0.50))
N_WAY = [(62.45, 1.15), (62.653, 1.0), (63.02, 0.66), (63.24, 0.40), (63.46, 0.14), (63.60, -0.03), (63.78, 0.0)]     # x N_BACK
N_SL, N_SR = [(62.84, 63.02), (63.28, 63.46)], [(63.06, 63.24), (63.50, 63.66)]
HOP = 0.025                                 # a stumble: each step throws him up a little
N_CHEST = [(62.45, 24), (62.653, 20), (62.84, 12), (63.02, 27), (63.14, 13), (63.24, 20), (63.46, 28), (63.66, 12), (63.80, 6), (64.07, 10),
           (64.18, -20), (64.30, 6), (64.43, 21), (END, 7)]
N_SIDE = [(62.45, 5), (62.84, 7), (63.06, -9), (63.28, 8), (63.50, -7), (63.72, 0), (64.17, 3), (64.36, 0), (END, 0)]
N_TWIST = [(62.45, -8), (62.653, -6), (63.02, 9), (63.24, -8), (63.46, 7), (63.70, 0), (64.07, 0), (64.17, -7), (64.36, 0), (END, 0)]
# (fwd, out): thrown about for balance, never higher than his chest; the left one, on Steve's side, stays low and close, so that grass
# shows between the two of them; at the shout the right one flies up
N_ARM_L = [(62.45, (16, 24)), (62.653, (10, 20)), (63.02, (24, 14)), (63.24, (-6, 28)), (63.46, (28, 18)), (63.66, (12, 14)), (63.86, (12, 8)),
           (64.07, (12, 8)), (64.18, (28, 22)), (64.32, (8, 12)), (END, (18, 18))]
N_ARM_R = [(62.45, (20, 40)), (62.653, (48, 36)), (63.02, (10, 64)), (63.24, (55, 34)), (63.46, (12, 60)), (63.66, (38, 34)), (63.86, (30, 22)),
           (64.07, (30, 22)), (64.18, (16, 70)), (64.32, (42, 40)), (END, (32, 26))]


def n_at(c):
    return N_A + N_BACK * _sp(c, N_WAY)


def n_yaw(E, c):
    """From the portal round to Steve and the lens, only while one of his feet is up."""
    y1 = E.run_start[0]
    y0 = y1 - R._wrap(y1 + 125)
    d = y1 - y0
    return kf(c, [(62.84, y0), (63.02, y0 + 0.22 * d), (63.06, y0 + 0.22 * d), (63.24, y0 + 0.48 * d), (63.28, y0 + 0.48 * d),
                  (63.46, y0 + 0.74 * d), (63.50, y0 + 0.74 * d), (63.66, y1)])


def _n_legs(E, c):
    """(his stiff legs, each from the hip to its spot, how far the root goes up or down on the one that carries him): RUN's sums"""
    p = n_at(c)
    f, l_ = _axis(n_yaw(E, c))
    w_, h_ = RUN.HIP_W, RUN.HIP

    def spot(when, s):
        return n_at(when) + _axis(n_yaw(E, when))[1] * (s * w_)
    legs, num, den, bobs = {}, 0.0, 0.0, []
    for key, s, steps, first, second in (("leg_sl", -1, N_SL, 62.62, 63.12), ("leg_sr", 1, N_SR, 62.86, 63.34)):
        end = N_A + _axis(E.run_start[0])[1] * (s * w_)
        foot, w = RUN._n_foot([spot(first, s), spot(second, s), end], [(a, d, 0.0) for a, d in steps], c)
        rel = foot - p
        o = math.asin(R._clamp((rel.dot(l_) * s - w_) / h_, -0.5, 0.5))
        h = h_ * math.cos(o)
        a = math.asin(R._clamp(rel.dot(f) / h, -0.9, 0.9))
        bob = h * math.cos(a) + max(0.0, w_ * math.sin(abs(a)) - 0.015) - h_
        legs[key] = {"fwd": math.degrees(a), "out": math.degrees(o)}
        bobs.append(bob)
        num += w * bob
        den += w
    hop = sum(HOP * math.sin(math.pi * (c - a) / (d - a)) for a, d in N_SL + N_SR if a < c < d)
    return legs, (num / den if den > 1e-6 else sum(bobs) / 2) + hop


def noob(E, t):
    """(place, yaw, pose, face)"""
    from ep09_new import NF
    c = clock(t)
    q, yaw = n_at(c), n_yaw(E, c)
    shake = ss(63.68, 63.86, c)                                                  # RUN's trembling, already going at the cut
    chest, side, twist = _sp(c, N_CHEST) + 0.9 * shake * math.sin(46 * c), _sp(c, N_SIDE), _sp(c, N_TWIST)
    (lf, lo), (rf, ro) = _sp(c, N_ARM_L), _sp(c, N_ARM_R)
    pz = {"chest_lean": chest, "chest_side": side, "chest_twist": twist,
          "arm_sr": {"fwd": lf + 1.6 * shake * math.sin(41 * c), "out": lo}, "arm_sl": {"fwd": rf + 1.6 * shake * math.sin(43 * c + 1), "out": ro}}
    see = E.run_start[0] + E.run_start[1] - 32                                   # between Steve and us, his eyes on Steve
    pz.update(FIX._aim_head(0, twist, side, chest, R._clamp(R._wrap(see - yaw), -70, 70), -4, 0))
    legs, bob = _n_legs(E, c)
    pz.update(legs)
    face = dict(NF["scared"])
    face.update({"m_o": 0.62, "m_arch": 0.52, "m_w": 1.8, "both_h": 1.95, "both_to": -0.2, "both_ti": 0.1, "both_px": 0.25})
    return Vector((q.x, q.y, E.ground(q.x, q.y) + bob)), yaw, pz, face


# ------------------------------------------------------------------ the camera, the light, the grass
#      place (x, y, height), what it looks at (x, y, height), lens. The first key lies before the cut (it is already rushing), the
#      last three are the next shot's own, so that place and speed are the same on both sides of that cut
#      (a little ahead of Steve from the start: that opens the gap between the two heads. Closest at 64.0, a little wider and
#      looking higher there, so that he has room above him as he rises for the stamp)
CAM = [(62.45, (-5.4, -8.1, 0.6, -2.3, -5.75, 0.55, 17)), (62.65, (-5.4, -7.55, 0.6, -2.2, -5.35, 0.60, 17)),
       (63.0, (-5.35, -6.6, 0.6, -2.0, -4.75, 0.75, 17)), (63.3, (-5.1, -5.7, 0.6, -2.0, -5.7, 1.05, 17.5)),
       (63.6, (-4.8, -5.05, 0.6, -1.9, -6.2, 1.07, 18)), (64.0, (-4.25, -5.08, 0.6, -1.85, -6.3, 1.13, 19.5))] \
    + [(k, (*v, 22)) for k, v in RUN.CAM[:3]]


def cam(E, t):
    """(location, look-at, lens mm, f-stop, focus, handheld), as movie_ep02._cam returns them"""
    c = clock(t)
    x, y, h, lx, ly, lh, lens = _sp(c, CAM)
    jolt = sum((0.05 if h_ == STAMP else 0.025) * math.exp(-((c - h_ - 0.03) / 0.03) ** 2) for h_, who in STEPS if who == "steve")
    return R._g(E, x, y, h), R._g(E, lx, ly, lh - jolt), lens, 64.0, None, 0.25


def lights(E, t):
    """At the very end of camera(): the lamps at the lens eased down as RUN.lights has them at the cut."""
    E.fill_cam.data.energy *= 0.55
    E.key.data.energy *= 0.55


def scenery(E, t):
    """After RUN.sparks: the next shot's plants, so that no grass changes at the cut."""
    if on(E, t):
        E.run_plants.hide_render = False
        E.W.plants.hide_render = True


# ------------------------------------------------------------------ checking (no render)
def report(E):
    """Every frame of the shot (EP2_GOCHECK=1 with the usual command line): how near the lens is to the leaves, how many corners of
    plants lie between the lens and each face, and where things are in the picture (x, y from the bottom left, 0..1)."""
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view as see
    bpy, head = R.bpy, R.M.P6._head

    def verts(ob):
        co = np.empty(3 * len(ob.data.vertices), dtype=np.float32)
        ob.data.vertices.foreach_get("co", co)
        m = np.array(ob.matrix_world)
        return co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]

    leaves, plants = verts(E.W.leaves), verts(E.run_plants)
    for f in range(math.ceil(R.b("steve_go") * R.FPS), math.ceil(R.b("run") * R.FPS)):
        t = E.frame_t = f / R.FPS
        R.apply(E, t)
        bpy.context.view_layer.update()
        lens = np.array(E.cam.matrix_world.translation)

        def at(p):
            v = see(E.sc, E.cam, Vector(p))
            return tuple(round(x, 2) for x in v)

        def box(pts):
            v = [p for p in (at(p) for p in pts) if p[2] > 0]
            return (min(p[0] for p in v), max(p[0] for p in v), min(p[1] for p in v), max(p[1] for p in v)) if v else None
        hs, hn = head(E.S.face, E.S.holder), head(E.N.face)
        hidden = []
        for h in (hs, hn):
            d = np.array(h) - lens
            far = np.linalg.norm(d)
            r = plants - lens
            along = r @ (d / far)
            off = np.linalg.norm(r - along[:, None] * (d / far), axis=1)
            hidden.append(int(((along > 0.05) & (along < far - 0.3) & (off < 0.25 * along / far)).sum()))
        hold = E.S.holder.matrix_world
        pick = box([hold @ E.pick.matrix_world @ Vector(c) for c in E.pick.bound_box])
        dragon = box([o.matrix_world @ Vector(c) for o in E.D.root.children_recursive if o.type == "MESH" for c in o.bound_box])
        print(f"GO {t:.3f} leaves {np.linalg.norm(leaves - lens, axis=1).min():.2f} m, plants before (Steve, Noob) {hidden}, Steve {at(hs)}"
              f" Noob {at(hn)} fist {at(R.M.P6._steve_hand(E.S, 'sr'))} pickaxe {pick} top bar"
              f" {[at((x, R.PORTAL.y - 0.5, R.PH - 1)) for x in (-3.8, -0.8)]} dragon {dragon}", flush=True)
