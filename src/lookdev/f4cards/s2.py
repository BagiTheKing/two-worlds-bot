from mathutils import Vector
import math


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    sp, s = st["steve"]["pose"], st["steve"]
    a, b = T["noob_remember"], T["noob_player"]
    hear = ss(a - 0.2, a + 0.3, t)
    s["yaw"] = -90 + 7 * hear
    s["loc"] = Vector(s["loc"]) + Vector((0, 0.24 - 0.06 * hear, 0))
    sp["arm_sr"] = {"fwd": 8 + 2 * math.sin(t * 1.9), "out": 3, "elbow": 16}
    sp["head_turn"] = 8 + 40 * hear
    sp["head_nod"] = lerp(14, 0, hear) + 1.5 * math.sin(t * 1.7)
    sp["chest_lean"] = 5 + 1.3 * math.sin(t * 1.9)
    s["face"].update({"bb_raise": 0.6 + 0.4 * hear, "bb_tilt": -0.8, "m_arch": 0.3, "both_px": 0.4 * hear})
    n, p = st["noob"], st["noob"]["pose"]
    know = ss(6.9, 7.3, t)                                    # he understands: a breath in, the head comes up
    eyes = ss(7.3, 7.5, t)
    to = ss(7.42, 8.0, t)
    away = ss(T["noob_player_end"] + 0.35, T["noob_player_end"] + 0.95, t)
    back = to * (1 - away)
    br = math.sin(t * 2.0)
    beat = ss(b, b + 0.35, t) * (1 - ss(T["noob_player_end"], T["noob_player_end"] + 0.5, t))
    p["head_turn"] = -36 * back + 1.2 * math.sin(t * 0.9)
    p["head_nod"] = lerp(17, 5, know) - 5 * beat + 3 * math.sin(math.pi * ss(a, a + 0.5, t)) + 6 * away
    p["head_tilt"] = 5 * back - 3 * beat
    p["chest_lean"] = lerp(15, 3, know) + 1.6 * br
    p["chest_twist"] = -9 * back
    p["hips_drop"] = 0.1
    f = n["face"]
    warm = ss(7.6, 8.4, t)
    f.update({"both_to": lerp(-0.5, 0.05, warm), "both_ti": lerp(0.15, 0.0, warm), "m_arch": lerp(0.22, -0.4, warm), "m_w": lerp(1.35, 1.8, warm),
              "both_px": -1.1 * eyes * (1 - 0.7 * to) * (1 - away), "both_py": -0.5 * (1 - know), "both_ps": lerp(1.15, 0.95, warm)})
    st["patch"]["loc"] = Vector((3.5, -25.5, 12.55 + 0.05 * math.sin(t * 3)))
    st["fx"]["key"] = 0.32
    fc = Vector((3.4, -27.7, 12.7))
    pulse = 1 + 0.12 * math.sin(t * 4.2)
    st["lamps"] = [{"loc": fc + Vector((-1.5, -0.7, -1.2)), "to": fc, "energy": 52 * pulse, "color": "#FFD9A0", "size": 0.7},
                   {"loc": fc + Vector((1.4, -1.2, 1.1)), "to": fc, "energy": 130, "color": "#8F9CFF", "size": 0.9}]


def camera(st, t, h):
    u = h.ss(h.T["s2"], h.T["s3"], t)
    n = h.head("noob")
    y, p, r = h.handheld(t, 0.06)
    base = Vector((3.45, -27.72, 12.72))
    d = Vector((-0.94, 0.30 + 0.06 * u, -0.02)).normalized()
    loc = base + d * h.lerp(3.75, 3.1, u)
    return {"loc": loc, "look": base.lerp(n, 0.5) + Vector((0, h.lerp(0.46, 0.34, u), -0.12)), "lens": 58, "fstop": 2.0, "focus": (n - loc).length, "yaw": y, "pitch": p}
