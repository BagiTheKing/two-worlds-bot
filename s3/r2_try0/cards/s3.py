from mathutils import Vector
import math

def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    d0 = T["steve_dont"]

    # Distinct timing curves for acting beats
    jolt = ss(d0 - 0.12, d0 + 0.15, t)
    plead = ss(d0 + 0.5, d0 + 1.3, t) * (1 - ss(T["steve_dont_end"] - 0.2, T["steve_dont_end"] + 0.5, t))
    despair = ss(15.1, 15.8, t)
    br = math.sin(t * 6.0)

    # Steve positioning - keep clear of Noob's torso & arm geometry
    s, p = st["steve"], st["steve"]["pose"]
    s["yaw"] = -90 + 20.0 * jolt - 4.0 * plead + 2.0 * despair
    s["loc"] = Vector((3.26, -26.42 - 0.04 * jolt + 0.03 * plead, 11.0))
    step = math.sin(math.pi * jolt)

    p.clear()
    p.update({
        "root_yaw": 0,
        "hips_drop": 0.04 + 0.06 * jolt + 0.02 * plead,
        # Strong pose contrast between beats: 13.1 (lean 11.5), 14.6 (lean 5.5), 15.4 (lean 3.0)
        "chest_lean": 3.0 + 8.5 * jolt - 6.0 * plead - 2.5 * despair + 0.5 * br,
        "chest_twist": 10.0 * jolt - 6.0 * plead - 2.0 * despair,
        "chest_side": -2.0 * jolt + 1.5 * plead + 0.5 * despair,
        # Head movement progresses across acting beats
        "head_turn": 22.0 * jolt - 6.0 * plead + 5.0 * despair + 1.5 * math.sin(t * 8.0) * plead,
        "head_nod": -3.0 + 4.0 * jolt + 6.0 * plead + 6.0 * despair + 0.5 * br,
        "head_tilt": 2.0 - 10.0 * plead + 3.0 * despair,
        # Right arm (arm_sl): flung wide at 13.1 -> clenches inward at 14.6 -> sags down at 15.4
        "arm_sl": {
            "fwd": lerp(8.0, 58.0, jolt) - 22.0 * plead - 20.0 * despair + 3.0 * plead * math.sin(t * 7.5),
            "out": lerp(8.0, 24.0, jolt) - 8.0 * plead - 8.0 * despair,
            "elbow": lerp(12.0, 30.0, jolt) + 32.0 * plead - 25.0 * despair,
        },
        # Left arm (arm_sr): reaches outward to touch Noob's arm surface without penetrating
        "arm_sr": {
            "fwd": lerp(6.0, 22.0, jolt) - 4.0 * plead - 4.0 * despair,
            "out": lerp(0.0, 10.0, jolt) - 3.0 * plead - 2.0 * despair,
            "elbow": lerp(10.0, 28.0, jolt) + 12.0 * plead + 4.0 * despair,
        },
        "foot_sl": {"x": -0.1, "y": 0.08 * jolt, "yaw": -10},
        "foot_sr": {"x": 0.12, "y": -0.22 * jolt, "z": 0.10 * step, "yaw": 14},
    })

    # Expressive facial acting for Steve
    f = s["face"]
    f.update({
        "both_open": 1.1 + 0.1 * jolt - 0.15 * despair,
        "both_px": 0.20 * jolt + 0.10 * plead,
        "both_ps": lerp(0.48, 0.35, jolt) + 0.15 * plead - 0.05 * despair,
        "both_to": -0.32 - 0.10 * plead,
        "both_ti": 0.10 + 0.12 * plead,
        "both_tm": 0.0,
        "bb_raise": 1.30 * jolt - 0.35 * plead - 0.3 * despair,
        "bb_tilt": -1.0,
        "bb_squeeze": 0.75 * plead + 0.3 * despair,
        "bb_arch": 0.45,
        "m_arch": 0.48 - 0.15 * plead,
        "m_w": 1.55 - 0.1 * plead,
        "m_o": 0.70 * jolt * (1 - ss(d0 + 0.35, d0 + 0.85, t)) + 0.35 * plead + 0.15 * despair,
    })

    # Noob acting: turns head to listen while maintaining 3/4 profile, then turns back to abyss
    n, q = st["noob"], st["noob"]["pose"]
    look = ss(d0 + 0.25, d0 + 0.75, t) * (1 - ss(15.45, 15.95, t))
    turn_back = ss(15.5, 16.2, t)
    recoil = math.sin(math.pi * ss(d0 + 0.1, d0 + 0.6, t))

    q["head_turn"] = -22.0 * look
    q["head_nod"] = 4.0 + 8.0 * turn_back
    q["chest_twist"] = -3.0 * look
    q["chest_side"] = -1.5 * recoil
    q["arm_sl"] = {
        "fwd": lerp(5.0, -4.0, ss(d0, d0 + 0.3, t)) + 10.0 * turn_back,
        "out": 2.0,
    }
    q["arm_sr"] = {"fwd": 6.0 + 2.0 * turn_back, "out": 6.0}

    n["face"].update({
        "both_ps": 0.95,
        "m_arch": -0.15,
        "both_to": -0.25,
        "both_ti": 0.05,
        "both_px": -0.4 * look,
    })

    # Patch in upper background
    pt = st["patch"]
    pt["loc"] = Vector((4.42, -25.25, 12.52 + 0.04 * math.sin(t * 3.0)))
    pt["yaw"] = -58
    pt["eye"].update({"wide": 1.0, "sad": 0.6})

    # Lighting & Atmosphere: enhance background blur & isolate Steve
    st["fx"]["key"] = 0.30
    st["fx"]["fog"] = 0.038
    fc = Vector((3.15, -26.85, 12.65))
    st["lamps"] = [
        {"loc": Vector((1.45, -28.4, 13.4)), "to": fc, "energy": 120, "color": "#FFE4C4", "size": 0.6},
        {"loc": Vector((4.45, -25.4, 13.9)), "to": fc, "energy": 160, "color": "#7FA8FF", "size": 0.8},
        {"loc": Vector((2.2, -28.9, 11.8)), "to": Vector((3.65, -27.75, 12.5)), "energy": 35, "color": "#FFD2A0", "size": 1.0},
    ]

def camera(st, t, h):
    u = h.ss(h.T["s3"], h.T["s4"], t)
    f = h.head("steve")
    n = h.head("noob")
    y, p, _ = h.handheld(t, 0.08 + 0.05 * h.ss(12.75, 13.1, t) * (1 - h.ss(13.4, 14.5, t)))
    loc = Vector((1.75 + 0.12 * u, -29.75 + 0.15 * u, 12.95))
    look_target = f.lerp(n, 0.15) + Vector((0, 0, -0.11))
    return {
        "loc": loc,
        "look": look_target,
        "lens": h.lerp(46.5, 50.5, u),
        "fstop": 1.5,
        "focus": (f - loc).length,
        "yaw": y,
        "pitch": p,
    }
