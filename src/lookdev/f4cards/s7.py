from mathutils import Vector
import math


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    u = ss(T["s7"], T["s8"], t)
    n = st["noob"]
    roll = 0.16 * math.sin((t - T["s7"]) * 0.75)              # the fall turns him, slowly
    q = h.lie((lerp(0.18, 0.34, u) + roll, -0.10, 0.95 - 0.12 * u), (-0.55 + 0.25 * roll, 0.85, 0.22 + 0.25 * u))
    c = h.path(t) + Vector((0.3, 0, 1.2 - 1.0 * u))
    n["quat"] = q
    n["loc"] = h.feet_for(c, q, 1.2)
    sway = math.sin(t * 1.1)
    line = ss(29.2, 29.6, t) * (1 - ss(32.4, 32.9, t))
    rest = ss(32.7, 33.6, t)
    n["pose"] = {"chest_lean": 5 + 2 * math.sin(t * 1.6), "head_nod": 14 - 9 * line + 5 * rest + 2 * math.sin(t * 0.9),
                 "head_tilt": 8 + 3 * sway, "head_turn": 5 * math.sin(t * 0.7),
                 "arm_sl": {"fwd": 57 + 2.5 * sway, "out": -10}, "arm_sr": {"fwd": 58 - 2 * sway, "out": -10},
                 "leg_sl": {"fwd": 30 + 9 * math.sin(t * 0.9), "out": 7}, "leg_sr": {"fwd": 8 + 9 * math.sin(t * 0.9 + 2), "out": 7}}
    cu = st["cube"]
    cu["front"], cu["up"], cu["shut"], cu["static"] = 0.50, 0.90, 1.0, 0.0
    f = q @ Vector((0, -1, 0))
    up = q @ Vector((0, 0, 1))
    g = ss(T["s7"] + 1.0, T["s8"] - 0.4, t)
    cu["glow"] = 1.4 + 1.6 * g
    st["fx"].update({"key": 0.32, "motes": True, "debris": 0.0, "fog": 0.012})
    st["lamps"] = [{"loc": c + f * 1.15 + up * 0.15, "to": c + up * 0.95, "energy": 75 + 85 * g, "color": "#FFE2B0", "size": 0.5},
                   {"loc": c + Vector((1.6, -2.2, 1.9)), "to": c + up * 0.4, "energy": 260, "color": "#8FA8FF", "size": 1.2}]


def camera(st, t, h):
    T = h.T
    u = h.ss(T["s7"], T["s8"], t)
    f = h.head("noob")
    q = st["noob"]["quat"]
    d = Vector((-0.50 + 0.30 * u, 0.86, 0.10 + 0.04 * u)).normalized()
    c = f.lerp(h.cube, 0.46 - 0.06 * u)
    y, p, r = h.handheld(t, 0.07)
    return {"loc": c + d * h.lerp(2.75, 2.25, u), "look": c, "lens": 44, "fstop": 2.6, "yaw": y, "pitch": p,
            "up": Vector((0, 0, 1)) + 0.4 * (q @ Vector((0, 0, 1)))}
