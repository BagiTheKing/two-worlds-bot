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
    pt["loc"] = Vector((4.1, -25.4, 12.4)) + Vector((0, 0, 0.05 * math.sin(t * 3)))
    pt["yaw"] = -70
    st["fx"]["key"] = 0.35
    face = Vector((2.9, -26.8, 11.1))
    st["lamps"] = [
        {"loc": face + Vector((-1.6, -1.2, -1.4)), "to": face, "energy": 70, "color": "#FFD9A0", "size": 0.8},
        {"loc": face + Vector((1.2, 1.6, 1.8)), "to": face, "energy": 160, "color": "#7FA8FF", "size": 1.0}]
    if t > CUTS[1]:
        st["patch"]["hide"] = True


def camera(st, t, h):
    y, p, r = h.handheld(t, 0.1)
    f = h.head("steve")
    if t < CUTS[0]:
        return {"loc": Vector((0.3, -28.3, 12.0)), "look": f + Vector((0, 0, -0.1)), "lens": 35, "fstop": 4, "yaw": y, "pitch": p}
    if t < CUTS[1]:
        u = (t - CUTS[0]) / (CUTS[1] - CUTS[0])
        d = Vector((-0.80, -0.34, -0.55)).normalized()
        return {"loc": f + d * (1.75 + 0.45 * u), "look": f + Vector((-0.05, 0, 0.0)), "lens": 35, "fstop": 2.8, "yaw": y, "pitch": p}
    n = h.chest()
    loc = Vector((2.5, -25.4, 12.0))
    return {"loc": loc, "look": n.lerp(h.cube, 0.4), "lens": 32, "fstop": 5.6, "yaw": y, "pitch": p}
