from mathutils import Vector
import math


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    u = ss(T["s7"], T["s8"], t)
    g = ss(30.5, 35.8, t)

    # Drifting orientation trailing in the air
    drift_h = Vector((0.55 + 0.04 * math.sin(t * 0.4), -0.10 + 0.03 * math.cos(t * 0.35), 0.62 + 0.03 * math.sin(t * 0.5))).normalized()
    drift_f = Vector((-0.35 + 0.03 * math.cos(t * 0.45), 0.85 + 0.02 * math.sin(t * 0.3), 0.42 + 0.03 * math.cos(t * 0.4))).normalized()
    q = h.lie(drift_h, drift_f)

    c = h.path(t) + Vector((0.35, -0.06, 0.2))
    n = st["noob"]
    n["quat"] = q
    n["loc"] = h.feet_for(c, q, 1.2)

    sway = math.sin(t * 1.1)
    # Legs trail back in the wind to prevent hitting the cube, arms cradle the frame
    n["pose"] = {
        "chest_lean": 4 + 1.5 * math.sin(t * 1.6),
        "head_nod": 13 + 2.5 * math.sin(t * 0.9),
        "head_tilt": 6 + 2.5 * sway,
        "arm_sl": {"fwd": 55 + 2.0 * math.sin(t * 1.3), "out": -6 + 1.0 * math.cos(t * 1.1)},
        "arm_sr": {"fwd": 57 - 2.0 * math.sin(t * 1.3), "out": -6 - 1.0 * math.cos(t * 1.1)},
        "leg_sl": {"fwd": -2 + 4 * math.sin(t * 1.2), "out": 9 + 2 * math.cos(t * 0.9)},
        "leg_sr": {"fwd": 1 + 4 * math.sin(t * 1.2 + 2.0), "out": 9 - 2 * math.cos(t * 0.9)}
    }

    # Acting: peaceful brave smile settling into a closed-eye smile from 33.0s
    u_smile = ss(32.5, 33.2, t)
    n["face"] = {
        "both_open": lerp(1.0, 0.0, u_smile),
        "both_ps": 0.95,
        "both_to": lerp(0.3, 0.35, u_smile),
        "both_tm": 0.3,
        "both_ti": lerp(0.15, 0.2, u_smile),
        "both_h": 1.5,
        "both_w": 1.0,
        "m_arch": lerp(-0.45, -0.65, u_smile),
        "m_w": 1.85,
        "m_o": 0.0
    }

    # Cube held cleanly without cutting chest or legs, inner head eyes closed
    cu = st["cube"]
    cu["held"] = 1.0
    cu["front"] = 0.50
    cu["up"] = 0.68
    cu["side"] = 0.0
    cu["shut"] = 1.0
    cu["glow"] = 1.0 + 5.0 * g
    cu["static"] = 0.0

    st["fx"].update({
        "key": 0.35,
        "motes": True,
        "debris": 1.0,
        "fog": 0.015,
        "shutter": 0.3
    })

    st["look"] = {
        "bloom": 0.3 + 1.4 * g,
        "white": ss(35.5, 36.15, t)
    }

    q_up = q @ Vector((0, 0, 1))
    q_fwd = q @ Vector((0, -1, 0))
    q_right = q @ Vector((1, 0, 0))

    st["lamps"] = [
        # Key light from the glowing cube illuminating his face
        {"loc": c + q_fwd * 0.7 + q_up * 0.2, "to": c + q_up * 0.55, "energy": 60 + 260 * g, "color": "#FFE4B5", "size": 0.45},
        # Cool rim light from behind for silhouette separation and depth
        {"loc": c - q_fwd * 1.6 + q_up * 1.3 - q_right * 0.7, "to": c + q_up * 0.5, "energy": 170 + 90 * g, "color": "#8FA8FF", "size": 1.2},
        # Warm upward ambient fill from the restoring core
        {"loc": c + q_fwd * 1.3 - q_up * 0.7, "to": c, "energy": 40 + 190 * g, "color": "#FFD080", "size": 0.8},
        # Deep purple chasm fill for background parallax
        {"loc": c + Vector((-2.5, 2.2, -1.0)), "to": c, "energy": 80, "color": "#423060", "size": 2.0}
    ]


def camera(st, t, h):
    T = h.T
    u = h.ss(T["s7"], T["s8"], t)
    f = h.head("noob")
    # Camera slowly pushes closer while tilting slightly down to read both faces
    d = (h.face_dir("noob") + Vector((-0.50 + 0.20 * u, 0.04, 0.08))).normalized()
    c = f.lerp(h.cube, 0.42)
    y, p, r = h.handheld(t, 0.06)
    up_vec = (Vector((0, 0, 1)) + 0.45 * (st["noob"]["quat"] @ Vector((0, 0, 1)))).normalized()
    return {
        "loc": c + d * h.lerp(2.85, 2.25, u),
        "look": c,
        "lens": 42,
        "fstop": 2.8,
        "yaw": y,
        "pitch": p,
        "up": up_vec
    }
