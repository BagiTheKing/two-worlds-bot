from mathutils import Vector
import math


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    sp, s = st["steve"]["pose"], st["steve"]
    a, b = T["noob_remember"], T["noob_player"]

    # Steve: listening and delayed realization / shock recoil
    hear = ss(a - 0.2, a + 0.3, t)
    realize = ss(11.4, 12.1, t)
    s["loc"] = Vector((3.3, -26.55, 11.0))
    s["yaw"] = -90 + 7 * hear
    sp["arm_sl"] = {"fwd": 6 + 1.0 * math.sin(t * 1.5), "out": 6, "elbow": 12}
    # Keep Steve's left arm tucked so it never clips Noob's arm
    sp["arm_sr"] = {"fwd": 8 + 1.0 * math.sin(t * 1.8), "out": -2, "elbow": 16}
    sp["head_turn"] = 8 + 36 * hear - 4 * realize
    # Moderate nod and chest recoil so head doesn't separate from collar
    sp["head_nod"] = lerp(13, 0, hear) - 5 * realize + 0.8 * math.sin(t * 1.5)
    sp["chest_lean"] = lerp(4.5, -3.0, realize) + 0.8 * math.sin(t * 1.7)
    s["face"].update({
        "bb_raise": lerp(0.5 + 0.3 * hear, 1.25, realize),
        "bb_tilt": lerp(-0.4, -0.9, realize),
        "bb_arch": lerp(0.0, 0.25, realize),
        "m_arch": lerp(0.2, 0.55, realize),
        "m_o": lerp(0.0, 0.5, realize),
        "both_open": lerp(1.0, 1.25, realize),
        "both_px": 0.35 * hear,
        "both_to": lerp(-0.1, 0.2, realize),
    })

    # Noob: contemplative, bittersweet speech, then firm resolve
    n, p = st["noob"], st["noob"]["pose"]
    p["hips_drop"] = 0.05
    p["leg_sl"] = {"fwd": 3}
    p["leg_sr"] = {"fwd": -2}
    p["arm_sl"] = {"fwd": 10, "out": 0}
    p["arm_sr"] = {"fwd": 6, "out": 6}

    alive = math.sin(t * 1.8)
    know = ss(7.1, 7.6, t)
    eyes = ss(7.3, 7.55, t)
    to = ss(7.5, 8.1, t)
    away = ss(11.7, 12.2, t)
    facing_steve = to * (1 - away)
    beat = ss(b, b + 0.35, t) * (1 - ss(T["noob_player_end"], T["noob_player_end"], t))

    intro_drift = ss(6.1, 7.0, t)
    p["head_turn"] = -34 * facing_steve + 0.6 * alive
    p["head_nod"] = lerp(lerp(15 + 2.5 * intro_drift, 3, know), 10, away) - 4 * beat
    p["head_tilt"] = 3.5 * facing_steve - 2 * beat
    p["chest_lean"] = lerp(lerp(11 + 1.2 * intro_drift, 2.5, know), 6, away) + 1.0 * alive
    p["chest_twist"] = -7 * facing_steve

    f = n["face"]
    warm = ss(7.5, 8.3, t) * (1 - away)
    resolve = away
    f.update({
        "both_open": 1.0,
        "both_to": lerp(-0.45, 0.05, warm) - 0.22 * resolve,
        "both_ti": lerp(0.14, 0.0, warm) - 0.10 * resolve,
        "m_arch": lerp(0.26, -0.35, warm) + 0.18 * resolve,
        "m_w": lerp(1.35, 1.5, warm) - 0.25 * resolve,
        "both_px": -0.9 * eyes * (1 - 0.75 * to) * (1 - away),
        "both_py": lerp(lerp(-0.62, -0.05, know), -0.38, resolve),
        "both_ps": lerp(1.08, 0.92, warm) - 0.06 * resolve,
    })

    # Patch & Cube
    st["patch"]["loc"] = Vector((3.5, -25.5, 12.55 + 0.04 * math.sin(t * 2.8)))
    st["cube"]["shut"] = 0.0
    st["cube"]["glow"] = 1.2

    # Lighting: warm abyss underlight from below-left, cool rim behind
    st["fx"]["key"] = 0.15
    fc = Vector((3.45, -27.65, 12.65))
    pulse = 1.0 + 0.08 * math.sin(t * 3.7)
    st["lamps"] = [
        {"loc": fc + Vector((-1.8, -0.7, -1.3)), "to": fc + Vector((0, 0, 0.05)), "energy": 135 * pulse, "color": "#FFA038", "size": 0.65},
        {"loc": fc + Vector((1.8, 1.0, 1.2)), "to": fc, "energy": 65, "color": "#6B80FF", "size": 0.9},
    ]
    st["look"] = {"bloom": 0.06}


def camera(st, t, h):
    u = h.ss(h.T["s2"], h.T["s3"], t)
    n = h.head("noob")
    y, p, r = h.handheld(t, 0.03)

    # Frame both characters cleanly: aim slightly more towards Steve so Steve's head is not cut off
    look = Vector((3.32, -27.18, 12.62))
    d = Vector((-0.945, 0.26 + 0.03 * u, -0.015)).normalized()
    dist = h.lerp(3.28, 2.88, u)
    loc = look + d * dist

    return {
        "loc": loc,
        "look": look,
        "lens": 50,
        "fstop": 2.8,
        "focus": (n - loc).length,
        "yaw": y,
        "pitch": p,
    }
