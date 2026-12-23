from mathutils import Vector
import math


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    d0 = T["steve_dont"]

    # Timing curves for Steve's acting beats
    jolt = ss(d0 - 0.12, d0 + 0.18, t)
    plead = ss(d0 + 0.8, d0 + 1.6, t) * (1 - ss(T["steve_dont_end"] - 0.1, T["steve_dont_end"] + 0.7, t))
    despair = ss(15.2, 15.8, t)
    br = math.sin(t * 6.0)

    # Steve position & body
    s, p = st["steve"], st["steve"]["pose"]
    s["yaw"] = -90 + 24 * jolt
    # Keep Steve far enough in y to prevent mesh penetration with Noob
    s["loc"] = Vector((3.30, -26.56 - 0.06 * jolt + 0.02 * despair, 11.0))
    step = math.sin(math.pi * jolt)

    p.clear()
    p.update({
        "root_yaw": 0,
        "hips_drop": 0.05 + 0.05 * jolt + 0.02 * plead,
        "chest_lean": 3.0 + 8.5 * jolt - 2.8 * plead - 1.5 * despair + 0.6 * br,
        "chest_twist": 13.5 * jolt - 2.5 * plead - 2.0 * despair,
        "chest_side": -2.2 * jolt + 0.8 * plead + 0.8 * despair,
        # Beat 1: sharp turn; Beat 2: desperate tilt; Beat 3: drooping nod
        "head_turn": 24.0 * jolt - 3.0 * plead + 4.0 * despair + 1.2 * math.sin(t * 8.0) * plead,
        "head_nod": -2.5 + 7.5 * plead + 5.0 * despair + 0.5 * br,
        "head_tilt": 2.0 - 9.0 * plead + 4.0 * despair,
        # Right arm (arm_sl): panic flung open -> pleading gesture -> droops in despair
        "arm_sl": {
            "fwd": lerp(8.0, 54.0, jolt) - 16.0 * plead - 16.0 * despair + 2.5 * plead * math.sin(t * 7.5),
            "out": lerp(8.0, 22.0, jolt) - 6.0 * plead - 6.0 * despair,
            "elbow": lerp(12.0, 26.0, jolt) + 28.0 * plead - 22.0 * despair,
        },
        # Left arm (arm_sr): reaches outward to grip Noob's upper arm surface cleanly
        "arm_sr": {
            "fwd": lerp(6.0, 25.0, jolt) - 3.0 * plead - 4.0 * despair,
            "out": lerp(0.0, 22.5, jolt) + 2.5 * plead - 1.5 * despair,
            "elbow": lerp(10.0, 34.0, jolt) + 6.0 * plead + 5.0 * despair,
        },
        "foot_sl": {"x": -0.1, "y": 0.08 * jolt, "yaw": -10},
        "foot_sr": {"x": 0.12, "y": -0.22 * jolt, "z": 0.12 * step, "yaw": 14},
    })

    # Steve's expressive face
    f = s["face"]
    f.update({
        "both_open": 1.05 + 0.1 * jolt - 0.15 * despair,
        "both_px": 0.22 * jolt + 0.08 * plead,
        "both_ps": lerp(0.48, 0.36, jolt) + 0.16 * plead - 0.05 * despair,
        "both_to": -0.3 - 0.12 * plead,
        "both_ti": 0.1 + 0.12 * plead,
        "both_tm": 0.0,
        "bb_raise": 1.25 * jolt - 0.35 * plead - 0.3 * despair,
        "bb_tilt": -1.0,
        "bb_squeeze": 0.7 * plead + 0.25 * despair,
        "bb_arch": 0.45,
        "m_arch": 0.48 - 0.12 * plead,
        "m_w": 1.5 - 0.1 * plead,
        "m_o": 0.65 * jolt * (1 - ss(d0 + 0.35, d0 + 0.85, t)) + 0.35 * plead + 0.15 * despair,
    })

    # Noob: listens with 3/4 profile visible, then resolves and turns back
    n, q = st["noob"], st["noob"]["pose"]
    look = ss(d0 + 0.25, d0 + 0.75, t) * (1 - ss(15.45, 15.95, t))
    turn_back = ss(15.5, 16.2, t)
    recoil = math.sin(math.pi * ss(d0 + 0.1, d0 + 0.6, t))

    # Reduced turn keeps quarter profile visible to camera
    q["head_turn"] = -22.0 * look
    q["head_nod":] = 4.0 + 8.0 * turn_back
    q["chest_twist"] = -3.0 * look
    q["chest_side"] = -1.8 * recoil
    # Right arm swings slightly back under Steve's grip to avoid penetration
    q["arm_sl"] = {
        "fwd": lerp(5.0, -7.0, ss(d0, d0 + 0.3, t)) + 12.0 * turn_back,
        "out": 3.5,
    }
    q["arm_sr"] = {"fwd": 6.0 + 2.0 * turn_back, "out": 6.0}

    n["face"].update({
        "both_ps": 0.95,
        "m_arch": -0.15,
        "both_to": -0.25,
        "both_ti": 0.05,
        "both_px": -0.4 * look,
    })

    # Patch in the mid-background
    pt = st["patch"]
    pt["loc"] = Vector((4.42, -25.25, 12.52 + 0.04 * math.sin(t * 3.0)))
    pt["yaw"] = -58
    pt["eye"].update({"wide": 1.0, "sad": 0.6})

    # Atmosphere & Lighting: keep background softer and Steve prominent
    st["fx"]["key"] = 0.34
    st["fx"]["fog"] = 0.02
    fc = Vector((3.15, -26.85, 12.65))
    st["lamps"] = [
        # Focused warm key on Steve's face
        {"loc": Vector((1.55, -28.3, 13.35)), "to": fc, "energy": 95, "color": "#FFE4C4", "size": 0.75},
        # Cool rim light carving Steve out from behind
        {"loc": Vector((4.45, -25.5, 13.85)), "to": fc, "energy": 135, "color": "#7FA8FF", "size": 0.9},
        # Gentle warm fill on Noob
        {"loc": Vector((2.2, -28.9, 11.9)), "to": Vector((3.65, -27.75, 12.5)), "energy": 40, "color": "#FFD2A0", "size": 1.0},
    ]


def camera(st, t, h):
    u = h.ss(h.T["s3"], h.T["s4"], t)
    f = h.head("steve")
    n = h.head("noob")
    y, p, _ = h.handheld(t, 0.08 + 0.05 * h.ss(12.75, 13.1, t) * (1 - h.ss(13.4, 14.5, t)))
    loc = Vector((1.75 + 0.12 * u, -29.75 + 0.15 * u, 12.95))
    look_target = f.lerp(n, 0.15) + Vector((0, 0, -0.11))
    # fstop 1.8 delivers beautiful shallow depth of field, de-cluttering background
    return {
        "loc": loc,
        "look": look_target,
        "lens": h.lerp(46.5, 50.5, u),
        "fstop": 1.8,
        "focus": (f - loc).length,
        "yaw": y,
        "pitch": p,
    }
