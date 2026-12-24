from mathutils import Vector
import math


HAND = (62, -28)                                             # the arm across his chest: forward, in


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
    # Steve listens, then understands: the eyes search his face, the brows go up, he pulls back a little, and a small "no"
    get = ss(b + 0.55, b + 0.95, t) * (1 - 0.85 * ss(12.05, 12.45, t))      # (eased back to the pose shot 3 opens on)
    no = ss(11.35, 11.6, t) * (1 - ss(12.05, 12.35, t))
    look = ss(9.0, 9.1, t) * (1 - ss(9.5, 9.6, t))
    sp["head_turn"] += 5 * get + 6 * no * math.sin((t - 11.35) * 10.5)
    sp["head_nod"] += -5 * get + 4 * ss(8.7, 9.1, t) * (1 - get)
    sp["head_tilt"] = 5 * ss(8.6, 9.2, t) * (1 - get) - 3 * get
    sp["chest_lean"] += 3 * ss(8.6, 9.2, t) * (1 - get) - 5 * get
    sp["arm_sr"]["fwd"] += 16 * get
    sp["arm_sr"]["elbow"] += 22 * get
    fs = s["face"]
    fs["both_px"] += -0.35 * look + 0.4 * get
    fs["both_py"] = -0.35 * look
    fs.update({"bb_raise": fs["bb_raise"] + 0.35 * get, "bb_tilt": -0.8 - 0.35 * get, "both_ps": 0.5 - 0.1 * get, "m_arch": 0.3 + 0.12 * get, "m_o": 0.22 * get * (1 - ss(12.0, 12.4, t)),
               "both_to": -0.1 - 0.25 * get})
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
    # his body speaks too: he leans in to Steve on "remember", and on "I am a Roblox player" his hand goes to his chest
    lean = ss(a, a + 0.5, t) * (1 - ss(b - 0.1, b + 0.4, t))
    own = ss(b - 0.25, b + 0.3, t) * (1 - ss(T["noob_player_end"] + 0.2, T["noob_player_end"] + 0.8, t))
    p["chest_side"] = -4 * lean + 2 * own
    p["chest_lean"] += 3 * lean - 3 * own
    p["arm_sl"] = {"fwd": 6 + 3 * br + HAND[0] * own + 4 * own * math.sin(math.pi * ss(b + 0.5, b + 0.9, t)), "out": 8 + (HAND[1] - 8) * own}
    p["arm_sr"] = {"fwd": 6 + 3 * math.sin(t * 2.0 + 0.8) + 10 * lean, "out": 8 + 3 * lean}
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
