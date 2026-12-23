from mathutils import Vector
import math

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
    p["arm_sl"] = {"fwd": lerp(150, 60, down) + 3 * strain, "out": 30 + 2 * strain, "elbow": 4}
    p["arm_sr"] = {"fwd": 70, "out": 38, "elbow": 80}
    f = s["face"]
    f.update({"both_open": 1.0, "both_h": 1.8, "both_ps": 0.35, "m_w": lerp(1.9, 2.7, yell), "m_o": 1.7 * yell, "m_cy": 1.5 - 0.75 * yell, "m_arch": 0.3, "bb_raise": 1.2, "bb_tilt": -1.0})
    pt = st["patch"]
    pt["by_face"] = 0
    zip_ = h.ss(20.55, 20.95, t)                                 # Patch zips down beside his face, with a small overshoot
    pt["loc"] = Vector((4.0, -25.4, 13.6)).lerp(Vector((2.95, -25.75, 11.75)), zip_) + Vector((0, 0, -0.18 * math.sin(math.pi * h.ss(20.8, 21.25, t)) + 0.05 * math.sin(t * 3)))
    pt["yaw"] = -70
    st["fx"]["key"] = 0.35
    face = Vector((2.9, -26.8, 11.1))
    st["lamps"] = [
        {"loc": face + Vector((-1.6, -1.2, -1.4)), "to": face, "energy": 70, "color": "#FFD9A0", "size": 0.8},
        {"loc": face + Vector((1.2, 1.6, 1.8)), "to": face, "energy": 160, "color": "#7FA8FF", "size": 1.0}]
    if t > CUTS[1]:                                          # what he sees: past his hand, the Noob falling to the light
        st["patch"]["hide"] = True
        n = st["noob"]
        u = ss(CUTS[1], T["s6"], t)
        q = h.lie((-0.75, 0.15, 0.30 - 0.25 * u), (-0.25 + 0.2 * u, 0.45, 0.85 - 0.5 * u))
        c = h.path(t) + Vector((0.3, 0, 1.2))
        n["quat"], n["loc"] = q, h.feet_for(c, q, 1.2)
        fl = math.sin(t * 4.0)
        n["pose"] = {"head_nod": -4, "head_tilt": 5 * fl, "arm_sl": {"fwd": 70 + 6 * fl, "out": 52}, "arm_sr": {"fwd": 58 - 6 * fl, "out": 60},
                     "leg_sl": {"fwd": 34 + 6 * fl, "out": 8}, "leg_sr": {"fwd": -12 - 6 * fl, "out": 8}}
        n["face"].update({"m_arch": -0.3, "both_ps": 0.95})
        cu = st["cube"]
        cu["loc"] = c + Vector((-1.9, 0.5, -2.6))
        cu["head_quat"] = h.lie((0, 0.5, 0.8), (0.5, 0.2, 0.9))
        cu["glow"], cu["static"] = 5.0, 0.0
        st["fx"].update({"motes": False, "debris": 0.5, "fog": 0.02, "key": 0.45})
        st["lamps"] = [{"loc": cu["loc"] + Vector((0.3, 0, 0.7)), "to": c, "energy": 260, "color": "#FFDFA0", "size": 0.8},
                       {"loc": c + Vector((1.2, 1.2, 3.2)), "to": c, "energy": 260, "color": "#9FB0FF", "size": 1.5}]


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
    loc = Vector((2.35, -26.1, 12.3)) + Vector((-0.25, 0, -0.35)) * u
    return {"loc": loc, "look": n.lerp(h.cube, 0.42), "lens": 40 + 8 * u, "fstop": 4, "focus": (n - loc).length, "yaw": y, "pitch": p}
