from mathutils import Vector
import math

def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    d0 = T["steve_dont"]

    # Key acting beats
    jolt = ss(d0 - 0.12, d0 + 0.15, t)
    plead = ss(d0 + 0.45, d0 + 1.25, t) * (1 - ss(T["steve_dont_end"] - 0.1, T["steve_dont_end"] + 0.5, t))
    despair = ss(15.1, 15.8, t)
    br = math.sin(t * 6.0)

    # Steve positioning - safe distance from Noob to prevent mesh intersection
    s, p = st["steve"], st["steve"]["pose"]
    s["yaw"] = -90 + 22.0 * jolt - 6.0 * plead + 2.0 * despair
    s["loc"] = Vector((3.30, -26.50 - 0.02 * jolt + 0.03 * plead, 11.0))
    step = math.sin(math.pi * jolt)

    p.clear()
    p.update({
        "root_yaw": 0,
        "hips_drop": 0.04 + 0.06 * jolt + 0.02 * plead,
        # Distinct body posture across frames: 13.1 (lean 11.5), 14.6 (lean 5.5), 15.4 (lean 2.5)
        "chest_lean": 3.0 + 8.5 * jolt - 6.0 * plead - 3.0 * despair + 0.5 * br,
        "chest_twist": 12.0 * jolt - 8.0 * plead - 3.0 * despair,
        "chest_side": -2.5 * jolt + 2.0 * plead + 0.5 * despair,
        # Head acting progression
        "head_turn": 24.0 * jolt - 8.0 * plead + 6.0 * despair + 1.5 * math.sin(t * 8.0) * plead,
        "head_nod": -2.0 + 3.0 * jolt + 5.0 * plead + 5.0 * despair + 0.5 * br,
        "head_tilt": 2.0 - 12.0 * plead + 4.0 * despair,
        # Steve's RIGHT arm (arm_sl): flung wide at 13.1 -> clenches inward at 14.6 -> sags at 15.4
        "arm_sl": {
            "fwd": lerp(8.0, 55.0, jolt) - 20.0 * plead - 17.0 * despair + 3.0 * plead * math.sin(t * 7.5),
            "out": lerp(8.0, 26.0, jolt) - 34.0 * plead - 10.0 * despair,
            "elbow": lerp(12.0, 38.0, jolt) + 42.0 * plead - 55.0 * despair,
        },
        # Steve's LEFT arm (arm_sr): reaches forward to grab Noob's right upper arm
        "arm_sr": {
            "fwd": lerp(8.0, 66.0, jolt) - 10.0 * plead - 18.0 * despair,
            "out": lerp(0.0, -12.0, jolt) + 4.0 * plead + 4.0 * despair,
            "elbow": lerp(10.0, 52.0, jolt) + 10.0 * plead - 25.0 * despair,
        },
        "foot_sl": {"x": -0.1, "y": 0.08 * jolt, "yaw": -10},
        "foot_sr": {"x": 0.12, "y": -0.22 * jolt, "z": 0.10 * step, "yaw": 14},
    })

    # Expressive facial acting for Steve
    f = s["face"]
    f.update({
        "both_open": 1.1 + 0.1 * jolt - 0.15 * despair,
        "both_px": 0.22 * jolt + 0.08 * plead,
        "both_ps": lerp(0.48, 0.38, jolt) + 0.12 * plead - 0.05 * despair,
        "both_to": -0.32 - 0.08 * plead,
        "both_ti": 0.10 + 0.14 * plead,
        "both_tm": 0.0,
        "bb_raise": 1.25 * jolt - 0.40 * plead - 0.35 * despair,
        "bb_tilt": -1.0,
        "bb_squeeze": 0.80 * plead + 0.35 * despair,
        "bb_arch": 0.45,
        "m_arch": 0.48 - 0.12 * plead,
        "m_w": 1.55 - 0.1 * plead,
        "m_o": 0.68 * jolt * (1 - ss(d0 + 0.35, d0 + 0.85, t)) + 0.38 * plead + 0.15 * despair,
    })

    # Noob acting: turns head to listen showing face, then turns back to abyss
    n, q = st["noob"], st["noob"]["pose"]
    look = ss(d0 + 0.25, d0 + 0.75, t) * (1 - ss(15.45, 15.95, t))
    turn_back = ss(15.5, 16.2, t)

    q["head_turn"] = -28.0 * look
    q["head_nod"] = 4.0 + 7.0 * turn_back
    q["chest_twist"] = -4.0 * look
    q["chest_side"] = 0.0
    q["arm_sl"] = {"fwd": 8.0, "out": 4.0}
    q["arm_sr"] = {"fwd": 6.0 + 2.0 * turn_back, "out": 6.0}

    n["face"].update({
        "both_ps": 0.95,
        "m_arch": -0.15,
        "both_to": -0.25,
        "both_ti": 0.05,
        "both_px": -0.45 * look,
    })

    # Patch floating clear in background
    pt = st["patch"]
    pt["loc"] = Vector((4.45, -25.20, 12.52 + 0.04 * math.sin(t * 3.0)))
    pt["yaw"] = -58
    pt["eye"].update({"wide": 1.0, "sad": 0.6})

    # Lighting & Atmosphere
    st["fx"]["key"] = 0.32
    st["fx"]["fog"] = 0.035
    fc = Vector((3.15, -26.85, 12.65))
    st["lamps"] = [
        {"loc": Vector((1.45, -28.4, 13.4)), "to": fc, "energy": 130, "color": "#FFE4C4", "size": 0.6},
        {"loc": Vector((4.45, -25.4, 13.9)), "to": fc, "energy": 160, "color": "#7FA8FF", "size": 0.8},
        {"loc": Vector((2.2, -28.9, 11.8)), "to": Vector((3.65, -27.75, 12.5)), "energy": 35, "color": "#FFD2A0", "size": 1.0},
    ]

def camera(st, t, h):
    u = h.ss(h.T["s3"], h.T["s4"], t)
    f = h.head("steve")
    n = h.head("noob")
    y, p, _ = h.handheld(t, 0.07 + 0.04 * h.ss(12.75, 13.1, t) * (1 - h.ss(13.4, 14.5, t)))
    loc = Vector((1.75 + 0.12 * u, -29.75 + 0.15 * u, 12.95))
    look_target = f.lerp(n, 0.15) + Vector((0, 0, -0.11))
    return {
        "loc": loc,
        "look": look_target,
        "lens": h.lerp(46.5, 50.5, u),
        "fstop": 1.8,
        "focus": (f - loc).length,
        "yaw": y,
        "pitch": p,
    }
