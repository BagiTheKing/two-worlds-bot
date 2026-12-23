from mathutils import Vector
import math

def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    u = ss(T["s7"], T["s8"], t)
    n = st["noob"]
    q = h.lie((0.55, -0.1, 0.62), (-0.35, 0.85, 0.42))
    c = h.path(t) + Vector((0.3, 0, 0.2))
    n["quat"] = q
    n["loc"] = h.feet_for(c, q, 1.2)
    
    sway = math.sin(t * 1.1)
    n["pose"] = {
        "chest_lean": 4 + 2 * math.sin(t * 1.6),
        "head_nod": 14 + 2 * math.sin(t * 0.9),
        "head_tilt": 7 + 2 * sway,
        "arm_sl": {"fwd": 56 + 2 * sway, "out": -7},
        "arm_sr": {"fwd": 58 - 2 * sway, "out": -7},
        "leg_sl": {"fwd": 14 + 4 * math.sin(t * 0.9), "out": 7},
        "leg_sr": {"fwd": 4 + 4 * math.sin(t * 0.9 + 2), "out": 7}
    }
    
    # Peaceful face transitioning to closed-eye smile after speech
    u_smile = ss(32.5, 33.2, t)
    n["face"] = {
        "both_open": lerp(1.0, 0.0, u_smile),
        "m_arch": lerp(-0.45, -0.65, u_smile),
        "both_to": lerp(0.35, 0.4, u_smile),
        "both_ti": lerp(0.2, 0.1, u_smile),
        "both_tm": 0.3,
        "both_h": 1.5,
        "both_ps": 1.0,
        "m_w": 1.9,
        "m_o": 0.0
    }
    
    cu = st["cube"]
    cu["front"], cu["up"], cu["side"] = 0.48, 0.72, 0.0
    cu["shut"] = 1.0
    cu["glow"] = 1.0 + 4.0 * ss(31.0, 36.0, t)
    cu["static"] = 0.0
    
    f = q @ Vector((0, -1, 0))
    st["fx"].update({"key": 0.25, "motes": True, "debris": 1.0, "fog": 0.025})
    g = ss(T["s7"] + 1.0, T["s8"], t)
    st["lamps"] = [
        # Warm key / cube glow light
        {"loc": c + f * 0.85 + Vector((0, 0, 0.2)), "to": c + (q @ Vector((0, 0, 0.6))), "energy": 70 + 280 * g, "color": "#FFE2B0", "size": 0.5},
        # Strong rim light behind character for separation
        {"loc": c + Vector((0.5, 3.2, 2.2)), "to": c, "energy": 450, "color": "#6B8AFF", "size": 1.8},
        # Far background atmospheric fill to illuminate background debris layers
        {"loc": c + Vector((-4.0, -2.0, -3.0)), "to": c + Vector((-2.0, 0, -5.0)), "energy": 550, "color": "#3A1F5C", "size": 4.0},
        # Side accent
        {"loc": c + Vector((2.2, -1.8, 1.2)), "to": c, "energy": 220, "color": "#9A8FFF", "size": 1.5}
    ]
    
    # Grade to white near frame 36.1
    st["look"]["from_white"] = ss(35.5, 36.15, t)

def camera(st, t, h):
    T = h.T
    u = h.ss(T["s7"], T["s8"], t)
    f = h.head("noob")
    d = (h.face_dir("noob") + Vector((-0.52 + 0.22 * u, 0.0, 0.06))).normalized()
    c = f.lerp(h.cube, 0.42)
    y, p, r = h.handheld(t, 0.05)
    up_vec = (Vector((0, 0, 1)) + 0.4 * (st["noob"]["quat"] @ Vector((0, 0, 1)))).normalized()
    return {
        "loc": c + d * h.lerp(2.85, 2.25, u),
        "look": c,
        "lens": 42,
        "fstop": 2.8,
        "yaw": y,
        "pitch": p,
        "up": up_vec
    }
