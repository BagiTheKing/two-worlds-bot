from mathutils import Vector
import math


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    sp, s = st["steve"]["pose"], st["steve"]
    a, b = T["noob_remember"], T["noob_player"]

    # Steve: listening, breathing room, delayed realization & shock recoil
    hear = ss(a - 0.2, a + 0.3, t)
    realize = ss(11.4, 12.1, t)
    s["loc"] = Vector((3.26, -26.38, 11.0))
    s["yaw"] = -90 + 7 * hear
    sp["arm_sl"] = {"fwd": 6 + 0.8 * math.sin(t * 1.5), "out": 6, "elbow": 12}
    # Tuck Steve's left arm close to torso to prevent any overlap with Noob's arm
    sp["arm_sr"] = {"fwd": 7 + 0.8 * math.sin(t * 1.8), "out": -4, "elbow": 18}
    sp["head_turn"] = 8 + 36 * hear - 4 * realize
    sp["head_nod"] = lerp(13, 0, hear) - 6 * realize + 0.8 * math.sin(t * 1.5)
    sp["chest_lean"] = lerp(4.0, -3.5, realize) + 0.8 * math.sin(t * 1.7)
    s["face"].update({
        "bb_raise": lerp(0.5 + 0.3 * hear, 1.3, realize),
        "bb_tilt": lerp(-0.4, -0.9, realize),
        "bb_arch": lerp(0.0, 0.25, realize),
        "m_arch": lerp(0.2, 0.55, realize),
        "m_o": lerp(0.0, 0.55, realize),
        "both_open": lerp(1.0, 1.3, realize),
        "both_px": 0.35 * hear,
        "both_to": lerp(-0.1, 0.2, realize),
    })

    # Noob: contemplative downward gaze, brave bittersweet smile, resolve
    n, p = st["noob"], st["noob"]["pose"]
    p["hips_drop"] = 0.05
    p["leg_sl"] = {"fwd": 3}
    p["leg_sr"] = {"fwd": -2}
    # Tuck right arm away from Steve
    p["arm_sl"] = {"fwd": 12, "out": -4}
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
    p["head_nod"] = lerp(lerp(15 + 2.0 * intro_drift, 3, know), 10, away) - 4 * beat
    p["head_tilt"] = 3.5 * facing_steve - 2 * beat
    p["chest_lean"] = lerp(lerp(10 + 1.2 * intro_drift, 2.5, know), 6, away) + 1.0 * alive
    p["chest_twist"] = -7 * facing_steve

    f = n["face"]
    warm = ss(7.5, 8.3, t) * (1 - away)
    resolve = away
    f.update({
        "both_open": 1.0,
        "both_to": lerp(-0.45, 0.05, warm) - 0.22 * resolve,
        "both_ti": lerp(0.14, 0.0, warm) - 0.10 * resolve,
        "m_arch": lerp(0.26, -0.38, warm) + 0.18 * resolve,
        "m_w": lerp(1.35, 1.5, warm) - 0.25 * resolve,
        "both_px": -0.9 * eyes * (1 - 0.75 * to) * (1 - away),
        "both_py": lerp(lerp(-0.58, -0.05, know), -0.38, resolve),
        "both_ps": lerp(1.08, 0.92, warm) - 0.06 * resolve,
    })

    # Patch & Cube
    st["patch"]["loc"] = Vector((3.5, -25.5, 12.55 + 0.04 * math.sin(t * 2.8)))
    st["cube"]["shut"] = 0.0
    st["cube"]["glow"] = 1.2

    # Lighting: Low camera key, dramatic warm abyss underlight, cool rim behind
    st["fx"]["key"] = 0.08
    pulse = 1.0 + 0.08 * math.sin(t * 3.7)
    st["lamps"] = [
        # Warm key from below on the abyss side shaping Noob's face and chin
        {"loc": Vector((1.9, -27.8, 11.2)), "to": Vector((3.55, -27.72, 12.65)), "energy": 220 * pulse, "color": "#FF8C24", "size": 0.35},
        # Warm underlight shaping Steve's face
        {"loc": Vector((1.7, -26.5, 11.3)), "to": Vector((3.26, -26.40, 12.65)), "energy": 120 * pulse, "color": "#FF9430", "size": 0.35},
        # Cool rim from behind-above
        {"loc": Vector((4.6, -27.5, 13.8)), "to": Vector((3.4, -27.2, 12.5)), "energy": 160, "color": "#506BFF", "size": 0.6},
    ]
    st["look"] = {"bloom": 0.06}


def camera(st, t, h):
    u = h.ss(h.T["s2"], h.T["s3"], t)
    n = h.head("noob")
    y, p, r = h.handheld(t, 0.03)

    # Re-centered look target so Noob x is comfortably inside [0.45, 0.72] and Steve is fully framed
    look = Vector((3.30, -27.30, 12.60))
    d = Vector((-0.955, 0.20 + 0.02 * u, -0.015)).normalized()
    dist = h.lerp(3.20, 2.85, u)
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
