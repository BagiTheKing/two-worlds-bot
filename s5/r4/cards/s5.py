from mathutils import Vector
import math

CUTS = [20.95, 22.75]

def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    s, p = st["steve"], st["steve"]["pose"]
    down = ss(T["s5"] + 0.05, T["s5"] + 0.6, t)
    yell = ss(T["steve_noob"] - 0.12, T["steve_noob"] + 0.12, t) * (1 - ss(T["steve_noob_end"], T["steve_noob_end"] + 0.4, t))
    shake = yell * (2.0 * math.sin(t * 23.0) + 1.3 * math.sin(t * 37.0))
    slide = ss(20.6, 22.6, t)
    s["loc"] = Vector((3.3 - 0.95 * down - 0.25 * slide, -26.75, 11.0))
    p["head_nod"] = lerp(-5, -34, down) - 6 * yell + 0.4 * shake
    p["head_turn"] = 4 + shake
    p["head_tilt"] = 5 * math.sin(t * 1.9)
    p["chest_lean"] = -6 * down - 8 * yell + 1.5 * math.sin(t * 7.0)
    strain = math.sin(t * 5.3) + 0.6 * math.sin(t * 8.7)
    p["arm_sl"] = {"fwd": lerp(150, 42, down) + 3 * strain, "out": 38 + 2 * strain, "elbow": 4}
    p["arm_sr"] = {"fwd": lerp(70, 45, down), "out": 35, "elbow": 60}
    eye_down = ss(20.95, 22.6, t)
    f = s["face"]
    f.update({"both_open": 1.0, "both_h": 1.8, "both_ps": 0.35, "both_py": -0.5 * eye_down, "m_w": lerp(1.9, 2.7, yell), "m_o": 1.7 * yell, "m_cy": 1.5 - 0.75 * yell, "m_arch": 0.3, "bb_raise": 1.2, "bb_tilt": -1.0})
    pt = st["patch"]
    pt["by_face"] = 0
    pt["loc"] = Vector((4.5, -25.0, 12.4)) + Vector((0, 0, 0.05 * math.sin(t * 3)))
    pt["yaw"] = -70
    if t > CUTS[1]:
        st["patch"]["hide"] = True
        st["fx"]["debris"] = 0.45
    else:
        st["fx"]["debris"] = 0.0
    st["fx"]["key"] = 0.35
    face = Vector((2.9, -26.8, 11.1))
    st["lamps"] = [
        {"loc": face + Vector((-1.6, -1.2, -1.4)), "to": face, "energy": 80, "color": "#FFD9A0", "size": 0.8},
        {"loc": face + Vector((1.2, 1.6, 1.8)), "to": face, "energy": 160, "color": "#7FA8FF", "size": 1.0},
        {"loc": h.cube + Vector((0.4, 0.2, 0.6)), "to": h.head("noob"), "energy": 280, "color": "#FF40FF", "size": 0.6}
    ]

def camera(st, t, h):
    y, p, r = h.handheld(t, 0.08)
    f = h.head("steve")
    if t < CUTS[0]:
        return {"loc": Vector((0.3, -28.3, 12.0)), "look": f + Vector((0, 0, -0.1)), "lens": 35, "fstop": 4, "yaw": y, "pitch": p}
    if t < CUTS[1]:
        u = (t - CUTS[0]) / (CUTS[1] - CUTS[0])
        d = Vector((-0.80, -0.34, -0.55)).normalized()
        return {"loc": f + d * (1.68 + 0.40 * u), "look": f + Vector((-0.05, 0, -0.05 * u)), "lens": 35, "fstop": 2.8, "yaw": y, "pitch": p}
    n_head = h.head("noob")
    c_loc = h.cube
    target = n_head.lerp(c_loc, 0.42)
    cam_loc = Vector((2.2, -26.0, 11.4))
    return {"loc": cam_loc, "look": target, "lens": 42, "fstop": 2.8, "focus": (cam_loc - n_head).length, "yaw": y, "pitch": p}
