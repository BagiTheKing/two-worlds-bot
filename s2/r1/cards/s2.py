from mathutils import Vector
import math


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    sp, s = st["steve"]["pose"], st["steve"]
    a, b = T["noob_remember"], T["noob_player"]

    # Steve: listening and delayed shock realization
    hear = ss(a - 0.2, a + 0.3, t)
    realize = ss(11.5, 12.1, t)
    s["loc"] = Vector((3.3, -26.75, 11.0))
    s["yaw"] = -90 + 9 * hear
    sp["arm_sl"] = {"fwd": 6 + 1.2 * math.sin(t * 1.5), "out": 6, "elbow": 12}
    sp["arm_sr"] = {"fwd": 8 + 1.5 * math.sin(t * 1.8), "out": -2, "elbow": 14}
    sp["head_turn"] = 8 + 36 * hear
    sp["head_nod"] = lerp(12, 0, hear) - 8 * realize + 1.0 * math.sin(t * 1.7)
    sp["chest_lean"] = lerp(4, -1, realize) + 0.8 * math.sin(t * 1.9)
    s["face"].update({
        "bb_raise": lerp(0.5 + 0.3 * hear, 1.25, realize),
        "bb_tilt": lerp(-0.4, -0.9, realize),
        "m_arch": lerp(0.2, 0.45, realize),
        "m_o": lerp(0.0, 0.4, realize),
        "both_open": lerp(1.0, 1.2, realize),
        "both_px": 0.35 * hear,
        "both_to": lerp(-0.1, 0.15, realize),
    })

    # Noob: contemplative, bittersweet brave speech, then silent resolve to abyss
    n, p = st["noob"], st["noob"]["pose"]
    p["hips_drop"] = 0.05
    p["leg_sl"] = {"fwd": 3}
    p["leg_sr"] = {"fwd": -2}
    p["arm_sl"] = {"fwd": 6, "out": -2}
    p["arm_sr"] = {"fwd": 0, "out": 4}

    alive = math.sin(t * 1.8)
    know = ss(7.1, 7.6, t)
    eyes = ss(7.3, 7.55, t)
    to = ss(7.5, 8.1, t)
    away = ss(11.7, 12.2, t)
    facing_steve = to * (1 - away)
    beat = ss(b, b + 0.35, t) * (1 - ss(T["noob_player_end"], T["noob_player_end"] + 0.4, t))

    p["head_turn"] = -32 * facing_steve + 0.8 * alive
    p["head_nod"] = lerp(13 + 0.8 * alive, 3, know) - 4 * beat + 7 * away
    p["head_tilt"] = 4.0 * facing_steve - 2 * beat
    p["chest_lean"] = lerp(10, 2.5, know) + 1.2 * alive
    p["chest_twist"] = -7 * facing_steve

    f = n["face"]
    warm = ss(7.6, 8.3, t) * (1 - away)
    resolved = away
    f.update({
        "both_open": 1.0,
        "both_to": lerp(-0.42, 0.05, warm),
        "both_ti": lerp(0.12, 0.0, warm),
        "m_arch": lerp(0.25, -0.32, warm) * (1 - resolved),
        "m_w": lerp(1.35, 1.45, warm),
        "both_px": -0.9 * eyes * (1 - 0.75 * to) * (1 - away),
        "both_py": lerp(-0.55, 0.0, know) - 0.22 * away,
        "both_ps": lerp(1.05, 0.92, warm),
    })

    # Patch & Cube
    st["patch"]["loc"] = Vector((3.5, -25.5, 12.55 + 0.04 * math.sin(t * 2.8)))
    st["cube"]["shut"] = 0.0
    st["cube"]["glow"] = 1.0

    # Lighting: warm abyss underlight, dim cool rim from behind, low ambient
    st["fx"]["key"] = 0.25
    fc = Vector((3.45, -27.65, 12.65))
    pulse = 1.0 + 0.08 * math.sin(t * 3.7)
    st["lamps"] = [
        {"loc": fc + Vector((-1.6, -0.8, -1.3)), "to": fc, "energy": 95 * pulse, "color": "#FFA848", "size": 0.65},
        {"loc": fc + Vector((1.3, -1.3, 1.2)), "to": fc, "energy": 110, "color": "#7B8CFF", "size": 0.85},
    ]
    st["look"] = {"bloom": 0.06}


def camera(st, t, h):
    u = h.ss(h.T["s2"], h.T["s3"], t)
    n = h.head("noob")
    y, p, r = h.handheld(t, 0.04)

    # Framing centered between Steve and Noob, biased slightly toward Noob
    look = Vector((3.30, -27.40, 12.62))
    d = Vector((-0.945, 0.26 + 0.04 * u, -0.015)).normalized()
    dist = h.lerp(3.20, 2.78, u)
    loc = look + d * dist

    return {
        "loc": loc,
        "look": look,
        "lens": 52,
        "fstop": 2.5,
        "focus": (n - loc).length,
        "yaw": y,
        "pitch": p,
    }
