from mathutils import Vector, Quaternion
import math


def turn(t, h):
    """his body: facing down-left to the cube at the reach, then folding round it, slowly tipping back."""
    ss = h.ss
    a = ss(h.T["s6"], h.T["catch"], t)
    b = ss(h.T["catch"] + 0.3, h.T["s7"], t)
    q1 = h.lie((0.35, 0.0, 0.94), (-0.80, 0.60, -0.2))
    q2 = h.lie((0.1, 0.05, 1.0), (-0.62, 0.78, 0.0))
    q3 = h.lie((0.35, -0.15, 0.92), (-0.45, 0.85, 0.35))
    return q1.slerp(q2, a).slerp(q3, b)


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    n = st["noob"]
    q = turn(t, h)
    c0 = h.path(t) + Vector((0.3, 0, 1.2))
    n["quat"] = q
    n["loc"] = h.feet_for(c0, q, 1.2)
    r = ss(T["catch"] - 0.9, T["catch"] - 0.1, t)
    k = ss(T["catch"] - 0.05, T["catch"] + 0.45, t)
    arm = lerp(lerp(120, 85, r), 58, k)
    out = lerp(lerp(28, 10, r), -9, k)
    n["pose"] = {"chest_lean": lerp(10, 6, k), "head_nod": lerp(8, 20, k), "head_tilt": 6 * k,
                 "arm_sl": {"fwd": arm, "out": out}, "arm_sr": {"fwd": arm + 3, "out": out},
                 "leg_sl": {"fwd": lerp(-15, 25, k) + 5 * math.sin(t * 1.6), "out": 5},
                 "leg_sr": {"fwd": lerp(10, 5, k) + 5 * math.sin(t * 1.6 + 1.5), "out": 5}}
    cu = st["cube"]
    f = q @ Vector((0, -1, 0))
    chest = c0
    meet = chest + f * 0.42 + (q @ Vector((0, 0, 1))) * -0.12
    far = ss(T["s6"], T["catch"], t)
    cu["loc"] = meet + f * (1.5 * (1 - far)) + Vector((0, 0, -0.9 * (1 - far)))
    cu["held"] = ss(T["catch"], T["catch"] + 0.3, t)
    cu["front"], cu["up"] = 0.42, 0.8
    cu["head_quat"] = None
    st["fx"].update({"key": 0.35, "motes": True, "debris": 0.8, "fog": 0.010})
    st["lamps"] = [{"loc": chest + f * 0.9 + Vector((0, 0, -0.3)), "to": chest + Vector((0, 0, 0.6)), "energy": 45 + 40 * k, "color": "#FFD9A0", "size": 0.5},
                   {"loc": chest + Vector((1.6, -2.2, 2.0)), "to": chest + Vector((0, 0, .4)), "energy": 220, "color": "#8FA8FF", "size": 1.2}]


def camera(st, t, h):
    T = h.T
    u = h.ss(T["s6"], T["s7"], t)
    c = h.chest(1.4)
    a = math.radians(h.lerp(150, 105, u))
    d = Vector((math.cos(a), math.sin(a), h.lerp(-0.25, 0.12, u))).normalized()
    y, p, r = h.handheld(t, 0.06)
    return {"loc": c + d * h.lerp(4.4, 3.3, u), "look": c + Vector((0, 0, 0.0)), "lens": h.lerp(32, 42, u), "fstop": 2.8, "yaw": y, "pitch": p}
