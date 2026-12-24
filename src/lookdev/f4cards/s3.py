from mathutils import Vector
import math


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    d0 = T["steve_dont"]
    s, p = st["steve"], st["steve"]["pose"]
    eyes = ss(d0 - 0.35, d0 - 0.15, t)
    jolt = ss(d0 - 0.12, d0 + 0.2, t)
    settle = ss(d0 + 0.2, d0 + 0.7, t)
    plead = ss(d0 + 1.2, d0 + 1.7, t) * (1 - ss(T["steve_dont_end"] + 0.1, T["steve_dont_end"] + 0.8, t))
    br = math.sin(t * 6.5)
    tug = math.sin(math.pi * ss(d0 + 0.35, d0 + 0.8, t)) + math.sin(math.pi * ss(d0 + 1.5, d0 + 2.1, t))      # he pulls at him, twice
    s["yaw"] = -90 + 26 * jolt
    s["loc"] = h.POS["S"] + Vector((0.02, 0.47 - 0.15 * jolt - 0.02 * tug, 0))
    step = math.sin(math.pi * jolt)
    p.clear()
    p.update({"root_yaw": 0, "hips_drop": 0.05 + 0.06 * jolt, "chest_lean": 3 + 9 * jolt - 3 * settle + 0.8 * br, "chest_twist": 14 * jolt,
              "chest_side": -3 * jolt, "head_turn": lerp(48, 44, eyes) + 6 * math.sin(t * 9.0) * plead, "head_nod": -2 + 5 * plead + 0.6 * br,
              "head_tilt": 2 - 9 * plead,
              "arm_sr": {"fwd": lerp(8, 82, jolt) - 5 * tug, "out": lerp(4, 9, jolt), "elbow": lerp(14, 40, jolt) + 14 * tug},
              "arm_sl": {"fwd": lerp(8, 30, jolt) + 42 * plead, "out": lerp(10, 30, jolt) - 12 * plead, "elbow": lerp(14, 60, jolt) + 24 * plead},
              "foot_sl": {"x": -0.1, "y": 0.12 * jolt, "yaw": -10}, "foot_sr": {"x": 0.12, "y": -0.32 * jolt, "z": 0.18 * step, "yaw": 14}})
    f = s["face"]
    f.update({"both_px": lerp(0.4, 0.7, eyes), "both_ps": 0.45, "both_to": -0.3, "both_ti": 0.1, "both_tm": 0.0,
              "bb_raise": 1.15 - 0.2 * plead, "bb_tilt": -1.0, "bb_arch": 0.4, "m_arch": 0.45})
    n, q = st["noob"], st["noob"]["pose"]
    look = ss(d0 + 0.25, d0 + 0.8, t) * (1 - ss(15.7, 16.25, t))
    q["head_turn"] = -26 * look
    q["head_nod"] = 5 + 7 * ss(15.3, 15.9, t)
    q["chest_side"] = -2.5 * tug
    q["chest_twist"] = -7 * look
    fade = ss(d0 + 0.05, d0 + 0.55, t) * (1 - ss(15.95, 16.42, t))   # the smile of shot 2 goes as Steve grabs him; it is back as he turns to the edge (shot 4 opens on it)
    n["face"].update({"both_ps": 0.95, "m_arch": lerp(-0.4, 0.08, fade), "m_w": lerp(1.8, n["face"].get("m_w", 1.85), fade), "both_to": lerp(0.05, -0.4, fade), "both_ti": 0.1 * fade, "both_px": -1.1 * ss(d0 + 0.1, d0 + 0.3, t) * (1 - ss(15.6, 15.9, t))})
    pt = st["patch"]
    pt["loc"] = Vector((3.5, -24.85, 12.8 + 0.05 * math.sin(t * 3)))
    pt["yaw"] = -35
    pt["eye"].update({"wide": 1.0, "sad": 0.5})
    st["fx"]["key"] = 0.42
    fc = Vector((3.05, -26.95, 12.65))
    st["lamps"] = [{"loc": fc + Vector((-1.7, -0.5, -1.1)), "to": fc, "energy": 62, "color": "#FFD9A0", "size": 0.9},
                   {"loc": fc + Vector((1.3, 1.5, 1.2)), "to": fc, "energy": 150, "color": "#7FA8FF", "size": 1.0}]


def camera(st, t, h):
    u = h.ss(h.T["s3"], h.T["s4"], t)
    f = h.head("steve")
    n = h.head("noob")
    y, p, r = h.handheld(t, 0.09 + 0.08 * h.ss(12.75, 13.1, t) * (1 - h.ss(13.4, 14.5, t)))
    loc = Vector((1.35 + 0.12 * u, -29.45 + 0.15 * u, 12.85))
    return {"loc": loc, "look": f.lerp(n, 0.32) + Vector((0, 0, -0.12)), "lens": h.lerp(46, 50, u), "fstop": 2.2, "focus": (f - loc).length, "yaw": y, "pitch": p}
