"""The leap (finale 4/5, redone after the creator's own clip): one sequence on the film's set, with its own clock u.

A 0.0  the block's own view, hurtling at the Noob and Steve       B 1.7  behind him: the sprint, the leap, off the edge with him
C 4.3  the block's view again, into his hands                     D 4.9  the impact in profile, thrown back, nearly lost, clutched
E 7.3  (same shot) over his shoulder and straight down into the abyss

`install(F)` puts it in place of the chapter's own staging: every picture is then F.render_frames at t = T0 + u."""
import math
import random

import bpy
from mathutils import Matrix, Quaternion, Vector

T0, END = 17.0, 10.6
CUT_B, OFF, CUT_C, HIT, GRAB, TIP = 1.7, 3.0, 4.3, 4.9, 6.35, 7.35
CUTS = [T0 + CUT_B, T0 + CUT_C, T0 + HIT]
HUB = Vector((-0.55, -27.3, 13.55))                         # the middle of his chest when it hits him
UP = 1.45                                                    # his chest above his feet
SIDE = -1.0                                                  # the turn of his head that brings his face to the +y side
FAR = Vector((-17.0, -4.0, -3.0))
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def ss(a, b, x):
    x = min(1.0, max(0.0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def lin(a, b, x):
    return min(1.0, max(0.0, (x - a) / (b - a)))


def mix(a, b, k):
    return a + (b - a) * k


SMASH = 0.78


def lie(head, front):
    z = Vector(head).normalized()
    f = Vector(front)
    f = (f - z * f.dot(z)).normalized()
    return Matrix(((-f).cross(z), -f, z)).transposed().to_quaternion()


def keys(u, ks):
    """Ease through [(u, value)], values floats, vectors or quaternions."""
    if u <= ks[0][0]:
        return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if u < b:
            k = ss(a, b, u)
            return va.slerp(vb, k) if isinstance(va, Quaternion) else mix(va, vb, k)
    return ks[-1][1]


def shake(u, amp, f=9.0, seed=0.0):
    return Vector([amp * (math.sin(u * f * a + seed + p) + 0.5 * math.sin(u * f * 2.3 * a + p * 3)) for a, p in ((1.0, 0.3), (1.17, 2.1), (0.91, 4.4))])


# ------------------------------------------------------------------ where he is
STRIDE = 2.55                                                # leg cycles a second


def run_x(u):
    return 9.4 - 6.35 * lin(CUT_B - 0.1, OFF, u) ** 1.15


def chest(u):
    """The middle of his chest."""
    if u < CUT_B:                                            # he backs off to take his run
        return Vector((mix(3.65, 5.2, ss(0.75, 1.7, u)), -27.4, 11.0 + UP))
    if u < OFF:
        return Vector((run_x(u), -26.9, 11.0 + UP + 0.13 * abs(math.sin(2 * math.pi * STRIDE * u))))
    if u < HIT:                                              # up and out, the world slowing round him
        s = lin(OFF, HIT, u)
        e = 1 - (1 - s) ** 1.7
        return Vector((mix(3.05, HUB.x, e), mix(-26.9, HUB.y, e), 11.0 + UP + (HUB.z - 11.0 - UP) * e + 0.75 * math.sin(math.pi * min(1, s * 1.05))))
    d = u - HIT                                              # thrown back, then the fall takes him
    p = HUB + X * 1.55 * (1 - math.exp(-d / 0.42)) + Z * (0.25 * (1 - math.exp(-d / 0.2)) - 2.2 * d ** 1.6)
    if u > TIP - 0.5:
        g = u - (TIP - 0.5)
        p = p + Vector((-0.35 * ss(0, 1.5, g), -0.5 * ss(0, 2, g), -0.55 * g ** 2.0 - 0.95 * max(0, g - 0.7) ** 2.35))
    return p


Q_RUN = lie((-0.24, 0, 0.97), (-1, 0, -0.24))
TURNS = [(OFF - 0.05, Q_RUN), (OFF + 0.45, lie((-0.08, 0.05, 1), (-1, 0, 0.0))), (HIT, lie((-0.34, 0.0, 0.94), (-0.94, 0.12, -0.34))),
         (HIT + 0.20, lie((0.46, -0.05, 0.88), (-0.88, 0.30, 0.46))), (HIT + 0.85, lie((0.80, -0.1, 0.58), (-0.55, 0.45, 0.80))),
         (GRAB, lie((0.10, 0.02, 1.0), (-0.95, 0.42, 0.10))), (TIP - 0.1, lie((-0.42, 0.10, 0.90), (-0.90, 0.35, -0.42))),
         (TIP + 0.65, lie((-0.93, 0.05, -0.20), (-0.15, 0.35, -0.95))), (TIP + 1.5, lie((-0.42, -0.30, -0.87), (-0.75, 0.55, 0.20))), (END, lie((-0.12, -0.45, -0.90), (-0.35, 0.90, -0.30)))]


def turn(u):
    if u < CUT_B:
        return lie((0.0, 0, 1), (-1, -0.03, 0))
    return keys(u, TURNS)


def pose(u):
    w = 2 * math.pi * STRIDE * u
    if u < CUT_B:                                            # braced, then stepping back
        b = ss(0.7, 1.0, u)
        s = math.sin(2 * math.pi * 1.9 * u) * b
        return {"hips_drop": 0.22 - 0.1 * b, "chest_lean": 16 - 6 * b, "head_nod": -12, "arm_sl": {"fwd": -20 - 20 * s, "out": 16}, "arm_sr": {"fwd": 26 + 20 * s, "out": 14},
                "leg_sl": {"fwd": 22 * (1 - b) + 24 * s}, "leg_sr": {"fwd": -24 * (1 - b) - 24 * s}}
    if u < OFF:
        s = math.sin(w)
        return {"hips_drop": 0.0, "chest_lean": 10, "chest_twist": 9 * s, "head_nod": -8, "arm_sl": {"fwd": -62 * s, "out": 9}, "arm_sr": {"fwd": 62 * s, "out": 9},
                "leg_sl": {"fwd": 50 * s}, "leg_sr": {"fwd": -50 * s}}
    d = u - HIT
    fl = math.sin(u * 7.0)
    arm = lambda ks: {"fwd": keys(u, [(a, b) for a, b, _ in ks]), "out": keys(u, [(a, c) for a, _, c in ks])}
    return {"hips_drop": 0.0, "chest_lean": keys(u, [(OFF, 12), (OFF + 0.4, -14), (HIT, -4), (HIT + 0.12, 26), (GRAB - 0.3, -8), (GRAB, 16), (TIP, 8)]),
            "head_nod": keys(u, [(OFF, -10), (HIT, -14), (HIT + 0.1, 24), (HIT + 0.4, -16), (GRAB, 20), (TIP + 0.4, 6), (END, 4)]),
            "head_turn": SIDE * keys(u, [(HIT, 0), (HIT + 0.2, 34), (GRAB - 0.3, 34), (GRAB, 36), (TIP, 22), (END, 0)]), "head_tilt": keys(u, [(HIT, 0), (HIT + 0.3, -10), (GRAB, 8), (TIP, 0)]),
            "arm_sl": arm([(OFF - 0.1, -30, 14), (OFF + 0.35, 150, 26), (CUT_C - 0.2, 112, 34), (HIT - 0.12, 96, 10), (HIT + 0.14, 62, 46), (HIT + 0.5, 128, 62), (GRAB - 0.42, 118, 42), (GRAB - 0.08, 62, 14), (GRAB + 0.1, 57, -9)]),
            "arm_sr": arm([(OFF - 0.1, 50, 14), (OFF + 0.35, 128, 30), (CUT_C - 0.2, 92, 40), (HIT - 0.12, 96, 10), (HIT + 0.14, 50, 52), (HIT + 0.55, 146, 54), (GRAB - 0.36, 112, 44), (GRAB - 0.02, 62, 14), (GRAB + 0.14, 56, -9)]),
            "leg_sl": {"fwd": keys(u, [(OFF - 0.05, -46), (OFF + 0.35, 46), (HIT - 0.1, 16), (HIT + 0.2, 62), (HIT + 0.8, 78), (GRAB, 34), (TIP + 0.5, -18), (END, -10)]) + 4 * fl, "out": 6},
            "leg_sr": {"fwd": keys(u, [(OFF - 0.05, 46), (OFF + 0.35, -44), (HIT - 0.1, -34), (HIT + 0.22, 44), (HIT + 0.8, 52), (GRAB, 8), (TIP + 0.5, -34), (END, -26)]) - 4 * fl, "out": 6}}


def face(u):
    will = {"both_to": 0.05, "both_ti": -0.85, "both_tm": -0.40, "both_ps": 1.0, "both_h": 1.6, "both_px": 0.0, "m_arch": 0.18, "m_o": 0.0, "m_w": 1.5}
    if HIT <= u < HIT + 0.8:                                 # the blow: eyes wide, mouth open
        will.update({"both_ti": 0.25, "both_tm": 0.1, "both_h": 1.85, "both_ps": 0.7, "m_o": 0.9, "m_arch": 0.3})
    elif HIT + 0.8 <= u < GRAB:                              # it is getting away from him
        will.update({"both_ti": -0.6, "both_h": 1.75, "both_ps": 0.8, "m_o": 0.55, "m_arch": 0.3})
    elif u >= GRAB:                                          # his: jaw set
        will.update({"both_ti": -1.05, "both_h": 1.45, "both_open": 1.0, "m_o": 0.0, "m_arch": 0.30, "m_w": 1.6})
    return will


# ------------------------------------------------------------------ where the block is
def block(u):
    if u < CUT_B:
        return Vector((-60, -80, -40))                       # we are the block
    if u < HIT:
        s = lin(OFF + 0.15, HIT, u)
        far = Vector((-21.0, -31.5, 21.0))
        to = HUB + X * -1.12
        k = 0.55 * s + 0.45 * s ** 2.6
        return far.lerp(to, k) + Vector((0, math.sin(s * 9) * 0.25, math.cos(s * 7) * 0.3)) * (1 - s)
    c, q = chest(u), turn(u)
    f, h = q @ Vector((0, -1, 0)), q @ Z
    d = u - HIT
    gap = keys(u, [(HIT, 1.0), (HIT + 0.12, 0.92), (HIT + 0.75, 2.05), (GRAB - 0.4, 1.95), (GRAB, 0.98)])   # it bounces off his chest, nearly gone
    return c + f * gap + h * keys(u, [(HIT, 0.0), (HIT + 0.75, 0.10), (GRAB, -0.05)]) + Vector((0, 0, 0))


def spin(u):
    if u < HIT:
        return Quaternion((0.3, 1, 0.45), u * 9.0)
    a = Quaternion((0.3, 1, 0.45), HIT * 9.0 + 2.6 * (1 - math.exp(-(u - HIT) * 1.6)))
    return a


# ------------------------------------------------------------------ the camera
def camera_at(u):
    c = chest(u)
    if u < CUT_B:                                            # the block's eyes: tumbling in over the chasm
        s = u / CUT_B
        k = 0.45 * s + 0.55 * s ** 2.4
        a, b = Vector((-19.0, -33.5, 17.5)), Vector((1.1, -27.35, 12.9))
        loc = a.lerp(b, k) + Vector((0, 0, 1.2 * math.sin(math.pi * k))) + shake(u, 0.05 + 0.05 * s)
        look = Vector((3.4, -27.0, 12.1)).lerp(c + Vector((0, 0, 0.55)), ss(0.7, 1.5, u))
        return {"loc": loc, "look": look, "lens": mix(26, 17, ss(0.6, 1.7, u)), "roll": mix(34, -9, ss(0, 1.35, u)), "fstop": 8.0, "focus": max(1.0, (c - loc).length)}
    if u < CUT_C:                                            # low at his heels, then off the edge with him, sliding out to his side
        o = ss(OFF - 0.05, CUT_C + 0.1, u)
        lag = 0.55 * math.sin(math.pi * lin(OFF - 0.1, OFF + 0.8, u))
        loc = c + Vector((mix(3.0, 2.9, o) + lag, mix(0.10, 2.35, o), mix(-0.72, -0.35, o)))
        amp = 0.045 * (1 - o) + 0.012
        loc += shake(u, amp, 11.0) + Z * 0.05 * math.sin(2 * math.pi * STRIDE * 2 * u) * (1 - o)
        look = c + Vector((mix(-1.6, -2.4, o), mix(0.0, -0.25, o), mix(0.10, 0.55, o)))
        return {"loc": loc, "look": look, "lens": mix(18, 24, o), "roll": 3.0 * math.sin(2 * math.pi * STRIDE * u) * (1 - o) - 7 * o, "fstop": 5.6, "focus": (c - loc).length}
    if u < HIT:                                              # the block's eyes again: into his hands
        s = lin(CUT_C, HIT, u)
        head = c + Vector((0, 0, 0.75))
        loc = c + Vector((mix(-6.2, -1.45, 0.5 * s + 0.5 * s * s), mix(-1.6, 0.45, s), mix(1.5, 0.55, s))) + shake(u, 0.05 * s, 15.0)
        return {"loc": loc, "look": head + Vector((0, 0.1 * s, -0.28)), "lens": mix(24, 17, s), "roll": mix(-26, 7, ss(0, 1, s)), "fstop": 8.0, "focus": max(0.8, (head - loc).length)}
    d = u - HIT                                              # the impact, square to it; in to the clutch; over the shoulder; down
    o = ss(TIP - 0.35, TIP + 1.0, u)
    at = c.lerp(block(u), 0.42 * (1 - o) + 0.12 * o)
    side = Vector((-0.10, 1.0, 0.0)).lerp(Vector((-0.50, 0.90, -0.10)), ss(HIT, GRAB, u)).normalized()
    dist = keys(u, [(HIT, 4.3), (HIT + 0.25, 5.3), (GRAB - 0.1, 4.7), (GRAB + 0.55, 3.5), (TIP, 3.5)])
    p0 = at + side * dist
    fall = max(0.0, u - TIP)
    p1 = c + Vector((0.9, 1.3, 3.3)) + Z * (0.9 * fall ** 1.5 + 0.95 * max(0, fall - 0.9) ** 2.2) # he drops away from us
    loc = p0.lerp(p1, o)
    kick = 0.22 * math.exp(-d / 0.16)
    loc += shake(u, 0.012 + kick, 21.0)
    up = (Z * (1 - o) + Vector((-0.75, -0.65, 0)) * o).normalized()
    if d < 2:
        up = (up + X * 0.10 * math.exp(-d / 0.5) * math.cos(d * 9)).normalized()
    return {"loc": loc, "look": at, "lens": mix(keys(u, [(HIT, 26), (GRAB, 32), (TIP, 32)]), 22, o), "fstop": 4.0, "focus": (c - loc).length, "up": up}


SLAB_GO = (camera_at(SMASH)["loc"] - camera_at(SMASH - 0.3)["loc"]).normalized()     # the way we fly
_x = SLAB_GO.cross(Z).normalized()
_n = (Quaternion(_x, math.radians(38)) @ _x.cross(SLAB_GO)).normalized()                # its top, tipped 13 degrees up into our way
if _n.dot(SLAB_GO) > 0:
    _n = (Quaternion(_x, math.radians(-38)) @ _x.cross(SLAB_GO)).normalized()
SLAB_Q = Matrix((_x, _n.cross(_x), _n)).transposed().to_quaternion()
PIERCE = Vector((0.1, 0.1, 0))                               # it goes through near the far end: a loose chunk, coming up at us
SLAB = camera_at(SMASH)["loc"] + SLAB_GO * 0.25 - SLAB_Q @ PIERCE


# ------------------------------------------------------------------ the actors, as the chapter's staging wants them
def stage(st, t, h):
    u = t - T0
    c, q = chest(u), turn(u)
    n = st["noob"]
    n["quat"], n["yaw"] = q, 0.0
    n["loc"] = c - q @ Vector((0, 0, UP))
    n["pose"] = pose(u)
    n["face"].update(face(u))
    s, sp = st["steve"], st["steve"]["pose"]
    fear = {"both_ps": 0.5, "both_to": -0.25, "both_ti": 0.25, "both_tm": 0.12, "both_px": 0.0, "both_h": 1.8, "bb_raise": 1.6, "bb_tilt": -1.0, "bb_arch": 0.5, "m_o": 1.0, "m_w": 1.5, "m_arch": 0.45}
    s["face"].update(fear)
    s["lean"], s["roll"] = 0.0, 0.0
    sp.clear()
    if u < CUT_B:
        k = ss(0.15, 0.6, u)
        s["loc"], s["yaw"] = Vector((3.32 + 0.5 * k, -26.05 + 0.25 * k, 11.0)), -92
        sp.update({"root_yaw": 0, "hips_drop": 0.08, "chest_lean": -16 * k + 2 * math.sin(u * 14), "head_nod": -4, "head_tilt": -6, "head_turn": 4,
                   "arm_sr": {"fwd": 30 + 66 * k, "out": 24, "elbow": 40}, "arm_sl": {"fwd": 30 + 74 * k, "out": 12, "elbow": 62}, "leg_sr": {"fwd": -18 * k}})
    else:                                                    # he reaches for him as he goes by, one step too late
        k = ss(OFF - 0.35, OFF + 0.15, u)
        s["loc"], s["yaw"] = Vector((3.95 - 0.35 * k, -25.05, 11.0)), mix(-20, -78, ss(OFF - 0.35, OFF + 0.25, u))
        sp.update({"root_yaw": 0, "hips_drop": 0.10, "chest_lean": 6 + 16 * k, "head_nod": -4, "head_turn": 10 * (1 - k),
                   "arm_sr": {"fwd": mix(22, 88, k), "out": 12, "elbow": 8}, "arm_sl": {"fwd": mix(14, 60, k), "out": 18, "elbow": 26},
                   "leg_sl": {"fwd": 26 * k}, "leg_sr": {"fwd": -20 * k}})
    p = st["patch"]
    p["loc"] = Vector((4.6, -24.4, 13.4)) + Z * 0.06 * math.sin(u * 5)
    p["yaw"], p["hide"], p["by_face"] = -100, u >= HIT, 0
    p["eye"].update({"open": 1.0, "wide": 1.0})
    cu = st["cube"]
    b = block(u)
    held = ss(GRAB - 0.06, GRAB + 0.12, u)
    cu.update({"loc": b, "quat": spin(u), "held": held, "front": 0.50, "up": 0.98, "static": 0.0, "shut": 1.0, "glow": 1.0})
    fx = st["fx"]
    fx.update({"fog": 0.006, "motes": False, "debris": 0.0, "key": 0.35, "shutter": 0.5})
    glow = 1.0 + 3.5 * math.exp(-max(0, u - HIT) / 0.12) * (u >= HIT)
    L = []
    if u < CUT_B:
        e = c + Vector((0, 0.6, 0.3))
        L = [{"loc": Vector((-13, -28, 14.5)), "to": e, "energy": 4200, "color": "#FF4FE0", "size": 1.6},
             {"loc": camera_at(u)["loc"] + X * 0.2, "to": e, "energy": mix(3, 330, ss(0.75, 1.65, u)), "color": "#FFE3C0", "size": 0.9},
             {"loc": e + Vector((2.4, 1.4, 3.0)), "to": e, "energy": 260, "color": "#8FA8FF", "size": 1.4}]
    elif u < HIT and u >= CUT_C:
        L = [{"loc": camera_at(u)["loc"] + Vector((0.1, 0, -0.5)), "to": c, "energy": mix(420, 95, lin(CUT_C, HIT, u)), "color": "#FFE3B8", "size": 0.9},
             {"loc": c + Vector((2.6, 1.0, 1.4)), "to": c, "energy": 170, "color": "#8FA8FF", "size": 1.4},
             {"loc": c + Vector((1.2, -2.4, 0.8)), "to": c, "energy": 120, "color": "#FF5FE0", "size": 1.0}]
    else:
        near = math.exp(-max(0, (b - c).length - 1.0) / 2.2)
        L = [{"loc": b + (c - b).normalized() * 0.55, "to": c + Z * 0.2, "energy": 42 * near * glow, "color": "#FFD9A0", "size": 0.8},   # its light on him
             {"loc": c + Vector((1.4, -2.6, 2.4)), "to": c, "energy": 330, "color": "#7C8CFF", "size": 1.4},                                 # a cold rim from behind
             {"loc": c + Vector((2.2, 2.4, 0.9)), "to": c, "energy": 60, "color": "#C9A8FF", "size": 2.0},
             {"loc": b + Vector((0, 1.0, 0.8)), "to": c + Z * 0.9, "energy": (9 + 5 * ss(GRAB - 0.3, GRAB + 0.4, u)) * near * (u >= HIT), "color": "#FFD9A0", "size": 0.8}]
    st["lamps"] = L


def camera(st, t, h):
    return camera_at(t - T0)


# ------------------------------------------------------------------ sparks, the shock ring, lightning, planks, clouds
def _emit(name, col, k, alpha=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, e = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value, e.inputs["Strength"].default_value = (*col, 1), k
    nt.links.new(e.outputs[0], o.inputs[0])
    return m, e


def _ob(E, name, me, mat):
    ob = bpy.data.objects.new(name, me)
    if mat is not None and not me.materials:
        me.materials.append(mat)
    E.sc.collection.objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    ob.hide_render = True
    ob.visible_shadow = False
    return ob


def _cube(name):
    me = bpy.data.meshes.new(name)
    v = [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    return me


def build(E):
    if hasattr(E, "leap"):
        for ob in E.leap["all"]:
            bpy.data.objects.remove(ob, do_unlink=True)
    r = random.Random(7)
    L = E.leap = {"all": []}
    mg, _ = _emit("leap_magenta", (1.0, 0.03, 0.42), 2.6)
    wh, _ = _emit("leap_hot", (1.0, 0.30, 0.62), 4.0)
    ma, mb = _cube("leap_spark"), _cube("leap_spark_hot")
    ma.materials.append(mg)
    mb.materials.append(wh)

    def many(n, tag):
        obs = [_ob(E, f"{tag}_{i}", mb if r.random() < 0.3 else ma, None) for i in range(n)]
        L["all"] += obs
        return obs
    unit = lambda: Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
    L["trail"] = [(ob, i / 150, unit(), r.uniform(0.35, 0.95), r.uniform(0.03, 0.10)) for i, ob in enumerate(many(150, "leap_trail"))]
    L["burst"] = [(ob, unit(), r.uniform(3.0, 13.0), r.uniform(0.5, 1.5), r.uniform(0.025, 0.07)) for ob in many(200, "leap_burst")]
    L["arcs"] = []
    for i in range(6):
        cu = bpy.data.curves.new(f"leap_arc_{i}", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.007, 1
        sp = cu.splines.new("POLY")
        sp.points.add(9)
        cu.materials.append(mg if i % 3 else wh)
        ob = _ob(E, cu.name, cu, None)
        L["arcs"].append(ob)
        L["all"].append(ob)
    # the block white-hot: a burning skin over the cell, which cools once he has it and shows who is inside
    hot = bpy.data.materials.new("leap_core")
    hot.use_nodes = True
    nt = hot.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    out, mx, tr, em, lw, rp = N("ShaderNodeOutputMaterial"), N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeEmission"), N("ShaderNodeLayerWeight"), N("ShaderNodeValToRGB")
    lw.inputs[0].default_value = 0.4
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (1.0, 0.86, 0.60, 1), (1.0, 0.50, 0.20, 1)
    em.inputs["Strength"].default_value = 1.12
    nt.links.new(lw.outputs["Facing"], rp.inputs[0])
    nt.links.new(rp.outputs[0], em.inputs["Color"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    cm = _cube("leap_core")
    cm.materials.append(hot)
    core = _ob(E, "leap_core", cm, None)
    dim = max(E.cell.dimensions)
    core.scale = (dim * 1.015,) * 3
    bv = core.modifiers.new("b", "BEVEL")
    bv.width, bv.segments = 0.06, 3
    L["core"], L["core_k"] = core, mx.inputs[0]
    L["all"].append(core)
    # the shock: a thin bubble, bright only at its rim
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0)
    s = bpy.context.object
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("leap_shock")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    out, mx, tr, em, lw, pw = N("ShaderNodeOutputMaterial"), N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeEmission"), N("ShaderNodeLayerWeight"), N("ShaderNodeMath")
    mu = N("ShaderNodeMath")
    pw.operation, pw.inputs[1].default_value, mu.operation = "POWER", 5.0, "MULTIPLY"
    lw.inputs[0].default_value = 0.35
    em.inputs["Color"].default_value, em.inputs["Strength"].default_value = (1.0, 0.25, 0.8, 1), 4.0
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    nt.links.new(pw.outputs[0], mu.inputs[0])
    nt.links.new(mu.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    s.data.materials.append(m)
    s.hide_render, s.visible_shadow = True, False
    L["shock"], L["shock_k"] = s, mu.inputs[1]
    L["all"].append(s)
    # planks torn up under his feet
    wood = next((x for x in bpy.data.objects["old_bridge_stub"].data.materials if x), None) or bpy.data.objects["old_bridge"].data.materials[0]
    pm = _cube("leap_plank")
    pm.materials.append(bpy.data.materials.get("leap_wood") or _wood())
    L["planks"] = []
    for i in range(20):
        ob = _ob(E, f"leap_plank_{i}", pm, None)
        ob.visible_shadow = True
        L["all"].append(ob)
        x = r.uniform(2.9, 5.4)
        L["planks"].append((ob, Vector((x, -26.9 + r.choice((-1, 1)) * r.uniform(0.2, 1.1), 11.05)), Vector((r.uniform(-1.6, 1.0), r.choice((-1, 1)) * r.uniform(0.5, 2.2), r.uniform(2.0, 5.0))),
                            unit(), r.uniform(3, 11), Vector((r.uniform(.16, .5), r.uniform(.06, .13), r.uniform(.03, .06)))))
    yl = bpy.data.materials.new("leap_brick")
    yl.use_nodes = True
    b = yl.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.90, 0.52, 0.05, 1), 0.35
    bm = _cube("leap_brick")
    bm.materials.append(yl)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.5, depth=1.0)
    so = bpy.context.object
    st = so.data
    st.name = "leap_stud"
    st.materials.append(yl)
    bpy.data.objects.remove(so)
    L["slab"] = []
    n, w_ = 4, 5
    for i in range(n):
        for j in range(w_):
            ob, sd = _ob(E, f"leap_brick_{i}_{j}", bm, None), _ob(E, f"leap_stud_{i}_{j}", st, None)
            for o in (ob, sd):
                o.visible_shadow = True
                L["all"].append(o)
            q = Vector(((i - n // 2) * 0.62, (j - w_ // 2) * 0.62, 0))
            w = q - PIERCE                                   # blown forward and outward, clear of our path
            out = SLAB_Q @ (Vector((w.x, w.y, 0)) if w.length > 0.4 else Vector((r.choice((-1, 1)), r.uniform(-1, 1), 0)))
            out = (out - SLAB_GO * out.dot(SLAB_GO) + unit() * 0.25 + Z * r.uniform(-.4, .4)).normalized()
            near = math.exp(-w.length / 1.3)
            L["slab"].append((ob, sd, q, SLAB_GO * (17 * near + 1) + out * (9 * near + 2.0), unit(), r.uniform(3, 11), w.length))
    clouds(E, r)
    # the other world hangs far off across the void: nowhere to land. And his run is clear of tall grass.
    if not hasattr(E, "leap_set"):
        E.leap_set = [(o, o.location.copy()) for o in bpy.data.objects if o.name.startswith("rbx_") and o.parent is None]
    if not hasattr(E, "leap_mown"):
        E.leap_mown = True
        import bmesh
        o = bpy.data.objects["island_plants"]
        bm_ = bmesh.new()
        bm_.from_mesh(o.data)
        gone = [f for f in bm_.faces if 4.2 < f.calc_center_median().x < 13.2 and -28.2 < f.calc_center_median().y < -25.5]
        print("LEAP set", len(E.leap_set), "grass faces", len(gone), "of", len(bm_.faces), flush=True)
        bmesh.ops.delete(bm_, geom=gone, context="FACES")
        bm_.to_mesh(o.data)
        bm_.free()
    for o, p in E.leap_set:
        o.location = p + FAR


def _wood():
    m = bpy.data.materials.new("leap_wood")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.30, 0.15, 0.065, 1), 0.8
    return m


def clouds(E, r):
    """The abyss: a well of storm cloud, puff on puff, darker the deeper it goes."""
    import numpy as np
    m = bpy.data.materials.new("leap_cloud")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.075, 0.035, 0.17, 1), 1.0
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (0.10, 0.03, 0.30, 1), 0.07
    lw, pw, sb = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath")   # soft at the rim
    lw.inputs[0].default_value, pw.operation, sb.operation = 0.5, "POWER", "SUBTRACT"
    pw.inputs[1].default_value, sb.inputs[0].default_value = 2.2, 1.0
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    nt.links.new(pw.outputs[0], sb.inputs[1])
    nt.links.new(sb.outputs[0], b.inputs["Alpha"])
    ms = []
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0)
    o = bpy.context.object
    bv = np.array([v.co[:] for v in o.data.vertices])
    bf = np.array([p.vertices[:] for p in o.data.polygons])
    bpy.data.objects.remove(o)
    for k in range(5):                                       # a cumulus: big lumps, and small lumps budding off them
        V, Fc, at, big = [], [], 0, []
        for i in range(74):
            if i < 12:
                a, d = r.uniform(0, 6.283), r.uniform(0, 0.75) ** 0.7
                c, q = Vector((math.cos(a) * d, math.sin(a) * d, r.uniform(-.25, .3))), r.uniform(.30, .52)
                big.append((c, q))
            else:
                c0, q0 = r.choice(big)
                n = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0.25, 1))).normalized()
                c, q = c0 + n * q0 * 0.95, q0 * r.uniform(.22, .52)
            V.append(bv * q + np.array(c))
            Fc.append(bf + at)
            at += len(bv)
        me = bpy.data.meshes.new(f"leap_cloud_{k}")
        me.from_pydata(np.concatenate(V).tolist(), [], np.concatenate(Fc).tolist())
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.materials.append(m)
        ms.append(me)
    E.leap["clouds"] = []
    for i in range(210):
        dep = i / 210
        z = 4.5 - 62 * dep + r.uniform(-1.5, 1.5)
        a = i * 2.39996 + r.uniform(-.3, .3)
        rad = mix(11.0, 6.2, dep) + r.uniform(-0.8, 2.6)
        s = r.uniform(2.2, 4.6)
        ob = bpy.data.objects.new(f"leap_cloud_{i}", ms[i % 5])
        E.sc.collection.objects.link(ob)
        ob.location = Vector((0.4 + math.cos(a) * rad, -28.0 + math.sin(a) * rad, z))
        ob.rotation_euler = (r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6))
        ob.scale = (s, s, s * r.uniform(.6, .9))
        E.leap["clouds"].append(ob)
        E.leap["all"].append(ob)
    for i in range(90):                                      # and the storm standing round them, far off
        a = math.radians(r.uniform(125, 330))
        d = r.uniform(24, 60)
        s = r.uniform(4.5, 11.0) * d / 40
        ob = bpy.data.objects.new(f"leap_bank_{i}", ms[i % 5])
        E.sc.collection.objects.link(ob)
        ob.location = Vector((math.cos(a) * d, -28.0 + math.sin(a) * d, r.uniform(-14, 9) * d / 45 + 3 - 5 * (i % 3 == 0)))
        ob.rotation_euler = (r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6))
        ob.scale = (s * 1.4, s * 1.4, s * .8)
        E.leap["clouds"].append(ob)
        E.leap["all"].append(ob)
    rock = bpy.data.materials.get("leap_rock") or bpy.data.materials.new("leap_rock")
    rock.use_nodes = True
    rock.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.035, 0.025, 0.05, 1)
    rm = _cube("leap_rock")
    rm.materials.append(rock)
    E.leap["rocks"] = []
    for i in range(70):                                      # broken blocks of both worlds, hanging in the void
        ob = _ob(E, f"leap_rock_{i}", rm if i % 3 else bpy.data.meshes["leap_plank"], None)
        ob.visible_shadow = True
        p = Vector((r.uniform(-9, 2.4), r.choice((r.uniform(-46, -31), r.uniform(-24.5, -23.5) - 40 * (i % 2))), r.uniform(3, 20)))
        E.leap["rocks"].append((ob, p, Vector((r.gauss(0, 1), r.gauss(0, 1), 1)).normalized(), r.uniform(0.2, 0.9), r.uniform(0.12, 0.7)))
        E.leap["all"].append(ob)
    E.leap["well"] = []
    for i in range(7):                                       # lights down the well, colder and dimmer with depth
        ld = bpy.data.lights.new(f"leap_well_{i}", "POINT")
        ld.energy, ld.color, ld.shadow_soft_size = 1500 * 0.72 ** i, (0.42, 0.28, 1.0), 1.5
        ob = bpy.data.objects.new(ld.name, ld)
        ob.location = Vector((0.4 + 3.2 * math.cos(i * 2.1), -28 + 3.2 * math.sin(i * 2.1), 2 - 8.5 * i))
        ob.visible_camera = False
        E.sc.collection.objects.link(ob)
        E.leap["well"].append(ob)
        E.leap["all"].append(ob)


def _streak(ob, p, v, w, stretch):
    ob.hide_render = False
    ob.location = p
    ob.rotation_quaternion = v.to_track_quat("Z", "Y") if v.length > 1e-4 else Quaternion()
    ob.scale = (w, w, max(w, w * stretch))


def effects(E, t):
    u, L = t - T0, E.leap
    seen = CUT_B <= u
    for ob, ph, d, life, w in L["trail"]:                    # shed by the block as it flies
        on = False
        if OFF + 0.2 < u < GRAB + 0.4 and not CUT_C <= u < HIT:
            k = (u / life + ph * 7.13) % 1.0
            born = u - k * life
            if OFF + 0.2 < born < HIT + 0.15:
                p = block(min(born, HIT)) + d * (0.30 + 1.0 * k)
                on = True
                _streak(ob, p, (block(born) - block(born - 0.04)) + d * 0.1, w * (1 - k) * 0.9, 5)
        if not on:
            ob.hide_render = True
    d = u - HIT
    hub = HUB + X * -0.45
    for ob, v, sp, life, w in L["burst"]:
        if 0 <= d < life:
            k = d / life
            p = hub + v * sp * 0.42 * (1 - math.exp(-d / 0.42)) - Z * 0.5 * d * d
            _streak(ob, p, v * math.exp(-d / 0.42) - Z * 0.12 * d, w * (1 - k) ** 0.6, 1.5 + 14 * math.exp(-d / 0.18))
        else:
            ob.hide_render = True
    # lightning crawling over the block, thrown into a new shape every other frame
    b = block(u)
    near = (OFF + 0.5 < u < CUT_C) or (HIT <= u < GRAB + 0.35)
    r = random.Random(int(u * 12 + 1e-6) * 13 + 5)
    for i, ob in enumerate(L["arcs"]):
        ob.hide_render = not near or r.random() < 0.18
        if ob.hide_render:
            continue
        a = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        c = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        R = r.uniform(0.62, 1.0)
        ob.location = b
        for j, pt in enumerate(ob.data.splines[0].points):
            s = j / 9
            q = (a * (1 - s) + c * s).normalized() * mix(0.55, R, s)
            q += Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * 0.13
            pt.co = (*q, 1)
    at, tilt = SLAB, SLAB_Q
    for ob, sd, q, v, ax, w, far in L["slab"]:                    # a loose piece of the other world, in the block's way
        ob.hide_render = sd.hide_render = u >= CUT_B
        if u >= CUT_B:
            continue
        e = max(0.0, u - SMASH + 0.10 - far * 0.03)
        p = at + tilt @ q + v * e - Z * 1.5 * e * e
        rot = Quaternion(ax, w * e) @ tilt
        ob.location, ob.rotation_quaternion, ob.scale = p, rot, (0.615, 0.615, 0.26)
        sd.location, sd.rotation_quaternion, sd.scale = p + rot @ (Z * 0.17), rot, (0.38, 0.38, 0.10)
    core = L["core"]
    k = 1 - 0.80 * ss(GRAB + 0.55, TIP + 0.5, u)
    us = u < CUT_B or CUT_C <= u < HIT                       # (we are the block)
    core.hide_render = us or k <= 0.001
    core.location, core.rotation_quaternion = E.cell.location, E.cell.rotation_quaternion
    L["core_k"].default_value = k
    for ob in (E.cell, E.cell_head):
        ob.hide_render = us or k > 0.98
    if us:
        E.cell_glow.hide_render = True
    s = L["shock"]
    s.hide_render = not 0 <= d < 0.42
    if not s.hide_render:
        R = 0.4 + 5.2 * (1 - math.exp(-d / 0.17))
        s.location, s.scale = hub, (R, R, R)
        L["shock_k"].default_value = 0.55 * (1 - d / 0.42) ** 1.4
    for ob, p, v, ax, w, sc in L["planks"]:                  # each breaks loose as his feet pass it
        born = CUT_B - 0.1 + (OFF - CUT_B + 0.1) * ((9.4 - p.x) / 6.35) ** (1 / 1.15)
        e = (u - born) * (1.0 if u < OFF + 0.2 else 0.6) if seen and u < CUT_C else -1
        ob.hide_render = e < 0
        if e >= 0:
            ob.location = p + v * e - Z * 3.2 * e * e
            ob.rotation_quaternion = Quaternion(ax, w * e)
            ob.scale = sc
    for ob, p, ax, w, sc in L["rocks"]:
        ob.hide_render = not seen
        ob.location = p + Z * 0.25 * u
        ob.rotation_quaternion = Quaternion(ax, w * u + p.x)
        ob.scale = (sc, sc * 0.7, sc * 0.5)
    for ob in L["clouds"] + L["well"]:
        ob.hide_render = not seen


def halo(E, path, u):
    """The light in the air round the block."""
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    from PIL import Image
    if u < OFF or CUT_C <= u < HIT:
        return
    E.sc.render.resolution_percentage = 100
    p = world_to_camera_view(E.sc, E.cam, E.cell.location)
    if p.z <= 0.3 or not (-0.3 < p.x < 1.3 and -0.3 < p.y < 1.3):
        return
    a = np.asarray(Image.open(path).convert("RGB"), np.float32) / 255
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot(xx - p.x * w, yy - (1 - p.y) * h)
    R = max(0.012 * w, 0.62 * E.cam.data.lens / 36 * w / p.z)       # half the block's own width in the picture
    k = 1 - 0.65 * ss(GRAB + 0.5, TIP + 0.6, u)
    k *= 1 + 0.6 * math.exp(-abs(u - HIT) / 0.15)
    g = 0.34 * np.exp(-(d / (R * 1.5)) ** 2)[..., None] * np.array([1.0, 0.80, 0.55], np.float32)
    g = g + 0.42 * np.exp(-d / (R * 1.9))[..., None] * np.array([1.0, 0.28, 0.62], np.float32)
    a = 1 - (1 - a) * (1 - np.clip(g * k, 0, 1))
    Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(path)


def flash(im_path, u):
    """The blow itself: two frames of light."""
    import numpy as np
    from PIL import Image
    k = max(0.0, 1 - abs(u - (HIT - 0.02)) / 0.075) * 0.8
    if k <= 0:
        return
    a = np.asarray(Image.open(im_path).convert("RGB"), np.float32) / 255
    a = a + (np.array([1.0, 0.90, 0.97], np.float32) - a) * k
    Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(im_path)


def install(F, E):
    """The chapter's renderer, playing this sequence instead of its own shots."""
    import sys
    me = sys.modules[__name__]
    if not hasattr(F, "_leap_apply"):
        F._leap_apply, F._leap_finish = F.apply, F.finish
    F.which = lambda t: ("S4", T0, T0 + END)
    F.card = lambda shot: me
    build(E)

    def apply(E_, t, shot=None):
        look = F._leap_apply(E_, t, "S4")
        effects(E_, t)
        bpy.context.view_layer.update()
        return look

    def finish(E_, path, mist, look, t):
        F._leap_finish(E_, path, mist, look, t)
        halo(E_, path, t - T0)
        flash(path, t - T0)
    F.apply, F.finish = apply, finish


def main():
    """The chapter renderer's own command line, so the render workflow can run it as a chapter (timeline: movie/leap)."""
    import argparse
    import json
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    ap = argparse.ArgumentParser()
    for x in ("timeline", "voice", "tex_dir", "assets", "out_dir"):
        ap.add_argument(x)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--res", type=int, default=1080)
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--times")
    a = ap.parse_args()
    import leap
    import movie_finale4 as F
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    with open(os.path.join(root, "movie", "finale4", "timeline.json")) as f:
        F.align(json.load(f))
    with open(a.timeline) as f:
        tl = json.load(f)
    n = int(round(tl["length"] * 24)) + 1
    if a.times:
        frames = [int(round(float(x) * 24)) + 1 for x in a.times.split(",")]
    else:
        k, m = (int(x) for x in a.shard.split("/"))
        frames = list(range(1, n + 1))[k::m]                 # dealt out in turn: every machine gets light and heavy ones
    if not frames:
        return
    a.voice = ""
    with open(os.path.join(root, "movie", "finale4", "timeline.json")) as f:
        E = F.open_scene(json.load(f), a)
    leap.install(F, E)
    E.sc.render.use_motion_blur = True
    off = int(round(T0 * 24))
    F.render_frames(E, a.out_dir, [f + off for f in frames])
    for f in frames:
        os.replace(os.path.join(a.out_dir, f"{f + off:04d}.png"), os.path.join(a.out_dir, f"{f:04d}.png"))


if __name__ == "__main__":
    main()
