"""Episode 2, 36.84-38.04 s (the shot 'dash'): Steve sprints to the button.

Three long, heavy strides with his chest thrown forward and his arms swinging from the shoulder, a hard brake on the front
foot, his weight carried a little too far, and back into the place and stance the wind-up starts from. The feet meet the
grass at 37.083 (right), 37.333 (left), 37.583 (right, a short skid) and, softly, 37.75 (left): the times for the sound.

Only while `on` is true, from cut to cut. The camera, the zombies (they face movie_ep02.steve_spot) and the recorded gait
keep the film's own path. Everything is a pure function of the time.
"""
import math

from mathutils import Vector

import fix_ep02_0215_64ef as FIX
import fix_ep02_0303_9b08 as CORNER
from ep10_entrance import lerp, ss

R = None                                    # the movie_ep02 module (it sets this when it has loaded)

T0 = 36.839                                 # the beat 'dash', which the times below are written against
BRAKE = 37.583                              # the front foot hits
kf = FIX.kf


def clock(t):
    return t - R.b("dash") + T0


def on(E, t):
    return R.b("dash") <= t < R.b("windup") and not getattr(E, "film", False) and not getattr(E, "gait_recording", False)


def _sp(c, keys):
    """One unbroken movement through (time, number or tuple) keys."""
    if isinstance(keys[0][1], tuple):
        return tuple(CORNER._spline(c, keys))
    return CORNER._spline(c, [(k, (v,)) for k, v in keys])[0]


# ------------------------------------------------------------------ the path: metres along the way to the stone
WAY = [(36.839, 0.0), (36.94, 0.10), (37.083, 0.36), (37.333, 1.09), (37.583, 1.82), (37.70, 2.11), (37.80, 2.21), (37.96, 2.157),
       (38.039, 2.157)]
YAW = [(37.50, 134), (37.667, 108), (37.92, 76)]                                # the film's 90 and the idle's -14


def _along(s, side=0.0):
    a = R.STEVE_DODGE.to_2d()
    d = (R.STEVE_SMASH.to_2d() - a).normalized()
    return a + d * s + Vector((-d.y, d.x)) * side                                # + is to his left


def steve_xy(c):
    return _along(_sp(c, WAY))


# ------------------------------------------------------------------ the feet
WIDE = 0.09
HIT_AT, SKID_TO = Vector((0.18, -0.29)), Vector((0.223, -0.248))
#         lift    down
R_STEPS = [(36.84, 37.083), (37.265, BRAKE)]
L_STEPS = [(37.04, 37.333), (37.515, 37.75)]
#         a planted foot keeps its heading
R_YAW = [(37.265, 134), (BRAKE, 95)]
L_YAW = [(37.515, 134), (37.75, 92)]


def _feet(c):
    """{foot: (where, how high 0..1, its yaw, its pitch, side)}"""
    x = min(1.0, max(0.0, (c - BRAKE) / 0.10))
    brace = HIT_AT.lerp(SKID_TO, 1 - (1 - x) ** 2)
    right = [_along(0.05, -WIDE), _along(0.60, -WIDE), brace]
    left = [_along(-0.10, WIDE), _along(1.36, WIDE), Vector((-0.17, 0.08))]
    out = {}
    for key, s, pl, steps, turn in (("foot_sl", -1, right, R_STEPS, R_YAW), ("foot_sr", 1, left, L_STEPS, L_YAW)):
        pos, up, _ = FIX._foot(pl, steps, c)
        u = next(((c - a) / (d - a) for a, d in steps if a <= c < d), 0.0)
        out[key] = (pos, up, kf(c, turn), lerp(-18, 10, u) * up, s)              # it leaves by the toe, lands by the heel
    return out


# ------------------------------------------------------------------ the body
HIPS = [(36.84, 0.08), (36.92, 0.15), (37.083, 0.11), (37.16, 0.18), (37.292, 0.08), (37.333, 0.11), (37.41, 0.18), (37.542, 0.11),
        (37.583, 0.17), (37.667, 0.24), (37.80, 0.12), (37.92, 0.10), (38.0, 0.09)]
CHEST = [(36.84, 18), (36.94, 26), (37.50, 26), (37.583, 12), (37.667, -8), (37.80, 7), (37.94, 1), (38.0, 0)]
TWIST = [(37.083, -8), (37.333, 8), (37.583, -6), (37.80, 0)]                   # + his right shoulder forward
#          fwd, out, elbow, twist, in the leaning chest's frame.
# The pickaxe arm: at the brake it is straighter and turned a little outwards, so that the pickaxe's head passes in front of
# and beside his face, and the forearm above the stone.
PICK = [(36.84, (85, 20, 0, 0)), (37.083, (70, 22, 15, 0)), (37.333, (-25, 26, 20, 0)), (37.583, (62, 22, 15, 0)),
        (37.667, (70, 22, 34, -10)), (37.80, (75, 20, 38, -12)), (37.96, (48, 14, 58, -16)), (38.039, (48, 14, 59, -15))]
FREE = [(36.84, (20, 15, 45, 0)), (37.083, (-25, 12, 25, 0)), (37.333, (75, 10, 45, 0)), (37.583, (-30, 18, 25, 0)),
        (37.80, (15, 15, 40, 0)), (37.96, (25, 15, 40, -7)), (38.0, (25, 15, 40, -8))]
NAMES = ("fwd", "out", "elbow", "twist")


def _button(E):
    return R.gp(E, R.PILLAR + Vector((0.5, 0.5, 0))) + Vector((0, 0, 1.1))


def _drop(c, p, yaw):
    """(how far the hips are down, the legs' own need for it, {foot: its place under the hip})"""
    f, l_ = FIX._axes(yaw)
    k_ = R.STEVE_FOOT
    need, feet = -9.0, {}
    for key, (pos, up, fyaw, pitch, s) in _feet(c).items():
        rel = pos - p
        x, y, z = rel.dot(l_) - s * 0.125, -rel.dot(f), 0.22 * up
        need = max(need, 0.75 - math.sqrt(max(0.1, 0.745 ** 2 - x * x - y * y)) - z)      # his legs always reach the grass
        feet[key] = {"x": x * k_, "y": y * k_, "z": z * k_, "yaw": R._clamp(R._wrap(fyaw - yaw), -35, 35), "pitch": pitch}
    return _sp(c, HIPS), need, feet


def steve(E, t):
    """(place, yaw, pose, face)"""
    from ep09_new import SF
    c = clock(t)
    q, yaw = steve_xy(c), kf(c, YAW)
    p = Vector((q.x, q.y, E.ground(q.x, q.y)))
    chest, twist = _sp(c, CHEST), _sp(c, TWIST)
    pz = {"root_yaw": 0, "chest_lean": chest, "chest_side": 0, "chest_twist": twist,
          "arm_sl": dict(zip(NAMES, _sp(c, FREE))), "arm_sr": dict(zip(NAMES, _sp(c, PICK)))}
    # his head on the button; as he settles it comes up to where the wind-up has it, and his eyes stay on the button
    tgt = _button(E)
    want, down = R._head_to(yaw, p, tgt), R._nod_to(p, tgt)
    turn = want * lerp(1.0, 0.15, ss(37.78, 37.94, c))
    pitch = down * lerp(0.8, 0.4, ss(37.85, 38.0, c))
    pz.update(FIX._aim_head(0, twist, 0, chest, turn, pitch, 0))
    drop, need, feet = _drop(c, q, yaw)
    pz.update(feet)
    pz["hips_drop"] = max(drop, need) * R.STEVE_FOOT
    face = dict(SF["flat"])
    face.update({"bb_tilt": 0.6, "bb_raise": -0.18, "both_to": -0.1, "both_tm": -0.1, "m_arch": 0.15,      # as the film has it
                 "both_px": R._clamp(0.0145 * (want - turn), -0.3, 0.3), "both_py": R._clamp(-0.0145 * (down - pitch), -0.25, 0.0)})
    return p, yaw, pz, face


# ------------------------------------------------------------------ a few bits of dirt from the braking foot
#       from the foot,    speed (m/s),        size,  late,  spin
BITS = [((0.05, -0.12), (0.24, -0.95, 1.75), 0.060, 0.000, (9, 4, 2)),
        ((-0.07, -0.11), (-0.30, -0.62, 1.45), 0.045, 0.016, (-6, 11, 3)),
        ((0.00, -0.14), (-0.08, -1.20, 1.68), 0.070, 0.028, (5, -8, 7)),
        ((0.09, -0.10), (0.30, -0.50, 1.30), 0.040, 0.041, (-10, 3, -5)),
        ((-0.03, -0.13), (-0.19, -0.80, 1.80), 0.052, 0.052, (7, 7, -4))]


def dirt(E, t):
    live, dt0 = on(E, t), clock(t) - BRAKE
    for ob, (off, v, size, late, spin) in zip(E.dash_bits, BITS):
        if not live:
            ob.location = (0, 0, -300)
            continue
        x, y = HIT_AT.x + off[0], HIT_AT.y + off[1]
        dt = max(0.0, dt0 - late)
        p0, v = Vector((x, y, E.ground(x, y) - 0.6 * size)), Vector(v)           # until the foot hits: just under the grass
        rest = E.ground(x, y) + 0.42 * size
        fly = min(dt, R.T._land_time(p0, v, rest))
        skid = 0.08 * (1 - math.exp(-(dt - fly) / 0.07))                         # it lands, skids a little and lies there
        ob.location = R.T._ballistic(p0, v, fly) + Vector((v.x, v.y, 0)) * skid
        ob.rotation_euler = tuple(s * (fly + skid) for s in spin)


def build(E):
    get = R.bpy.data.materials.get
    E.dash_bits = [R._cube(E, f"dash_dirt_{i}", x[2], get("w_grass_top" if i in (1, 3) else "w_dirt")) for i, x in enumerate(BITS)]


# ------------------------------------------------------------------ checking (no render)
def report(E, near=0.05):
    """Every frame of the shot (EP2_DASHCHECK=1 with the usual command line): what of him is closer than `near` metres to the
    stone or the button, the pickaxe against his head and his body (negative: inside), his lowest point over the grass, and
    where his legs' reach takes over from HIPS."""
    bpy = R.bpy
    for f in range(math.ceil(R.b("dash") * R.FPS), math.ceil(R.b("windup") * R.FPS)):
        t = E.frame_t = f / R.FPS
        R.apply(E, t)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        hold, pts = E.S.holder.matrix_world, {}
        for o in E.S.rig.all_objects:
            if o.type == "MESH" and not o.hide_render:
                ev = o.evaluated_get(dg)
                me = ev.to_mesh()
                pts[o.name] = [hold @ (ev.matrix_world @ v.co) for v in me.vertices]
                ev.to_mesh_clear()
        close = []
        for who, ob, half in (("stone", E.pillar, (0.5, 0.5, 0.5)), ("button", E.button, (0.21, 0.21, 0.08))):
            inv = ob.matrix_world.inverted()
            for name, vs in pts.items():
                best = min((max(abs(a) - h for a, h in zip(inv @ v, half)) for v in vs), default=9.0)
                if best < near:
                    close.append((round(best, 3), name, who))
        for name, bone in (("Head_NoDeform", "Head"), ("Body", "Upper_Body")):
            m = hold @ E.S.arm.matrix_world @ E.S.arm.pose.bones[bone].matrix
            inv, k = m.inverted(), m.to_scale().x
            box = [inv @ v for v in pts.get(name, [])]
            if not box:
                continue
            lo, hi = ([fn(v[i] for v in box) for i in range(3)] for fn in (min, max))
            best = min(max(max(lo[i] - q[i], q[i] - hi[i]) for i in range(3)) for q in (inv @ v for v in pts[E.pick.name])) * k
            if best < near:
                close.append((round(best, 3), "pickaxe", name))
        c = clock(t)
        q = steve_xy(c)
        low = min(v.z for name in ("R.leg", "L.Leg") for v in pts.get(name, [])) - E.ground(q.x, q.y)
        drop, need, _ = _drop(c, q, kf(c, YAW))
        print(f"DASH {t:.3f} at ({q.x:.2f}, {q.y:.2f}) lowest {low:+.3f}", f"REACH +{need - drop:.3f}" if need > drop else "", close,
              flush=True)
