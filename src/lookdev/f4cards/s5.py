from mathutils import Vector
import math

VIEW = (-2.2, 6.0, 1.5)
CUTS = [20.95, 22.75]


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    s, p = st["steve"], st["steve"]["pose"]
    down = ss(T["s5"] + 0.05, T["s5"] + 0.6, t)
    yell = ss(T["steve_noob"] - 0.12, T["steve_noob"] + 0.12, t) * (1 - ss(T["steve_noob_end"], T["steve_noob_end"] + 0.4, t))
    shake = yell * (2.0 * math.sin(t * 23.0) + 1.3 * math.sin(t * 37.0))
    s["loc"] = Vector(s["loc"]) + Vector((-0.75 * down, 0, 0))
    p["head_nod"] = lerp(0, -30, down) - 6 * yell + 0.4 * shake
    p["head_turn"] = 4 + shake
    p["head_tilt"] = 5 * math.sin(t * 1.9)
    p["chest_lean"] = -4 * down - 8 * yell + 1.5 * math.sin(t * 7.0)
    strain = math.sin(t * 5.3) + 0.6 * math.sin(t * 8.7)
    c = 1 - ss(T["s5"], T["s5"] + 0.32, t)                       # out of the pose shot 4 leaves him in, so the cut carries
    s["yaw"] = lerp(s["yaw"], -94, c)
    s["loc"] = Vector(s["loc"]).lerp(h.POS["S"] + Vector((-0.20, 0.02, 0)), c)
    for k_, v_ in {"head_nod": 4, "head_turn": 4, "chest_lean": 20, "chest_twist": 0, "hips_drop": 0.08, "root_yaw": 0}.items():
        p[k_] = lerp(p.get(k_, 0.0), v_, c)
    p["arm_sl"] = {"fwd": 60 + 3 * strain, "out": lerp(30, 18, c) + 2 * strain, "elbow": lerp(4, 40, c)}
    p["arm_sr"] = {"fwd": lerp(70, 62, c), "out": lerp(38, 30, c), "elbow": lerp(80, 8, c)}
    f = s["face"]
    f.update({"both_open": 1.0, "both_h": 1.8, "both_ps": 0.35, "m_w": lerp(1.9, 2.7, yell), "m_o": 1.7 * yell, "m_cy": 1.5 - 0.75 * yell, "m_arch": 0.3, "bb_raise": 1.2, "bb_tilt": -1.0})
    pt = st["patch"]
    pt["by_face"] = 0
    zip_ = h.ss(20.55, 20.95, t)                                 # Patch zips down beside his face, with a small overshoot
    pt["loc"] = Vector((3.35, -26.2, 13.55)).lerp(Vector((2.95, -25.75, 11.75)), zip_) + Vector((0, 0, -0.18 * math.sin(math.pi * h.ss(20.8, 21.25, t)) + 0.05 * math.sin(t * 3)))
    pt["yaw"] = -70
    st["fx"]["key"] = 0.35
    face = Vector((2.9, -26.8, 11.1))
    st["lamps"] = [
        {"loc": face + Vector((-1.6, -1.2, -1.4)), "to": face, "energy": 70, "color": "#FFD9A0", "size": 0.8},
        {"loc": face + Vector((1.2, 1.6, 1.8)), "to": face, "energy": 160, "color": "#7FA8FF", "size": 1.0}]
    if t >= CUTS[1]:                                         # from far below: Steve's small shape at the edge, the Noob coming down to the light
        n = st["noob"]
        u = ss(CUTS[1], T["s6"], t)
        q4 = h.lie((-0.88, -0.22, 0.34), (-0.36, -0.42, -0.88))     # as shot 4 leaves him, on to how shot 6 finds him
        q6 = h.lie((-0.80, 0.10, 0.10), (-0.10, 0.25, -1.0))
        qd = h.lie((-0.70, 0.05, -0.55), (-0.52, 0.30, -0.74))    # head first, a dive
        w = (t - CUTS[1]) / (T["s6"] - CUTS[1])
        q = q4.slerp(q6, 0.45 + 0.55 * u).slerp(qd, 0.75 * (1 - 0.7 * ss(0.4, 1.0, w)))
        c = h.path(t) + Vector((0.3 - 0.1 * (1 - u), 0, 1.2 + 1.6 * (1 - (t - CUTS[1]) / (T["s6"] - CUTS[1])) ** 1.6))   # he drops into the picture
        n["quat"], n["loc"] = q, h.feet_for(c, q, 1.2)
        fl = math.sin(t * 4.0)
        n["pose"] = {"chest_lean": -8, "head_nod": lerp(-14, -34, u), "head_turn": 12 * u, "arm_sl": {"fwd": lerp(68, 95, u) + 12 * fl, "out": lerp(50, 26, u)},
                     "arm_sr": {"fwd": lerp(58, 89, u) - 12 * fl, "out": lerp(56, 26, u)},
                     "leg_sl": {"fwd": lerp(-34, -22, u) + 10 * fl, "out": 6}, "leg_sr": {"fwd": lerp(-40, -6, u) - 10 * fl, "out": 6}}
        n["face"].update({"m_arch": -0.3, "both_ps": 0.95})
        cu = st["cube"]
        cu["loc"] = wait(T, h)                               # it waits where shot 6 finds it, and he comes down to it
        cu["head_quat"] = h.lie((0, 0, 1), (c - cu["loc"]).normalized() + 1.1 * Vector((-0.35, 0.90, -0.2)))
        cu["glow"], cu["static"] = 1.6, 0.3 * (1 - u)
        st["fx"].update({"motes": True, "debris": 0.0, "fog": 0.010, "key": 0.4})
        st["lamps"] = [{"loc": cu["loc"] + Vector((-0.2, 0.7, -0.2)), "to": c, "energy": 110, "color": "#FFDFA0", "size": 0.8},
                       {"loc": c + Vector((1.2, 1.2, 3.2)), "to": c, "energy": 260, "color": "#9FB0FF", "size": 1.5}]


def wait(T, h):
    c0 = h.path(T["s6"]) + Vector((0.3, 0, 1.2))
    q6 = h.lie((-0.80, 0.10, 0.10), (-0.10, 0.25, -1.0))
    return c0 + q6 @ Vector((0, 0, 2.75)) + q6 @ Vector((0, -0.75, 0))


def camera(st, t, h):
    y, p, r = h.handheld(t, 0.1)
    f = h.head("steve")
    if t < CUTS[0]:
        return {"loc": Vector((0.55, -28.75, 12.15)), "look": f + Vector((0, 0, -0.1)), "lens": 35, "fstop": 4, "yaw": y, "pitch": p}
    if t < CUTS[1]:
        u = (t - CUTS[0]) / (CUTS[1] - CUTS[0])
        d = Vector((-0.80, -0.34, -0.55)).normalized()
        return {"loc": f + d * (1.75 + 0.45 * u), "look": f + Vector((-0.05, 0, 0.0)), "lens": 35, "fstop": 2.8, "yaw": y, "pitch": p}
    n = h.chest()
    u = h.ss(CUTS[1], h.T["s6"], t)
    m = wait(h.T, h).lerp(h.path(h.T["s6"]) + Vector((0.3, 0, 1.2)), 0.5)     # level, and still: he falls through the picture
    loc = m + Vector(VIEW)
    return {"loc": loc, "look": m.lerp(n, 0.18) + Vector((0.25, 0, 0.30)), "lens": 28 + 3 * u, "fstop": 4, "focus": (n - loc).length, "yaw": y, "pitch": p}
