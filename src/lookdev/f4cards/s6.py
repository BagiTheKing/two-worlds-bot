from mathutils import Vector
import math

CUTS = [26.05]


def turn(t, h):
    """Head first toward the cell; when he has it, the fall swings him round it, upright, tipping slowly back."""
    ss, T = h.ss, h.T
    a = ss(T["s6"], T["catch"], t)
    b = ss(T["catch"], T["catch"] + 1.3, t)
    c = ss(CUTS[0], T["s7"], t)
    q0 = h.lie((-0.80, 0.10, 0.10), (-0.10, 0.25, -1.0))
    q1 = h.lie((-0.86, 0.12, -0.12), (-0.25, 0.30, -0.9))
    q2 = h.lie((-0.25, 0.05, 0.95), (-0.80, 0.62, -0.05))
    q3 = h.lie((0.18, -0.10, 0.95), (-0.55, 0.85, 0.22))
    if t >= CUTS[0]:                                         # close: the swing dying out, his face to us
        return h.lie((-0.42, 0.10, 0.80), (-0.62, 0.78, -0.12)).slerp(q3, c)
    return q0.slerp(q1, a).slerp(q2, b)


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    n = st["noob"]
    q = turn(t, h)
    c0 = h.path(t) + Vector((0.3, 0, 1.2))
    n["quat"] = q
    n["loc"] = h.feet_for(c0, q, 1.2)
    r = ss(T["s6"] + 0.2, T["catch"] - 0.15, t)               # the arms stretch out to it
    k = ss(T["catch"], T["catch"] + 0.75, t) if t < CUTS[0] else 1.0    # and close round it: he has it when we cut close
    give = math.sin(math.pi * ss(T["catch"], T["catch"] + 0.55, t))
    up = q @ Vector((0, 0, 1))
    f = q @ Vector((0, -1, 0))
    fwd = lerp(lerp(95, 138, r), 57, k)
    shut_ = ss(T["catch"] + 0.22, T["catch"] + 0.72, t) if t < CUTS[0] else 1.0
    out = lerp(lerp(26, 6, r) + 16 * ss(T["catch"] - 0.2, T["catch"] + 0.1, t), -9, shut_)    # open first: the cube comes in between them
    flow = math.sin(t * 3.1)
    n["pose"] = {"chest_lean": lerp(-10, 7, k) + 7 * give, "head_nod": lerp(-34, 20, k) + 6 * give, "head_tilt": 8 * k,
                 "head_turn": lerp(16, 6, k),
                 "arm_sl": {"fwd": fwd, "out": out}, "arm_sr": {"fwd": fwd - 6 * (1 - k), "out": out},
                 "leg_sl": {"fwd": lerp(-22 + 5 * flow, 30 + 4 * math.sin(t * 1.6), k), "out": 6},
                 "leg_sr": {"fwd": lerp(-6 - 5 * flow, 8 + 4 * math.sin(t * 1.6 + 1.5), k), "out": 6}}
    peace = ss(T["catch"] + 0.5, T["catch"] + 1.6, t)
    fc = n["face"]
    fc.update({"both_to": lerp(-0.38, -0.05, peace), "both_ti": lerp(0.12, 0.0, peace), "m_arch": lerp(-0.05, -0.42, peace),
               "both_ps": 1.0, "both_open": 1 - 0.95 * ss(T["catch"] + 0.45, T["catch"] + 0.7, t) * (1 - ss(T["catch"] + 1.25, T["catch"] + 1.5, t))})
    cu = st["cube"]
    a = ss(T["s6"], T["catch"], t)
    far = c0 + up * (2.75 - 0.95 * a) + f * lerp(0.75, 0.42, a)
    held = c0 + f * 0.93 + up * 0.18
    cu["loc"] = far.lerp(held, k)
    cu["held"] = k
    cu["front"], cu["up"] = 0.50, 0.98
    face = h.head("noob")
    see = (face - cu["loc"]).normalized()
    side = Vector((-0.35, 0.90, 0.1))
    if t < T["catch"] + 0.7:
        cu["head_quat"] = h.lie((0, 0, 1), see + side * 0.75).slerp(q, k)
    if t >= CUTS[0]:                                         # he looks up at the one who came for him
        cu["head_quat"] = h.lie((0.25, -0.35, 0.9), Vector((-0.55, 0.80, 0.30)))
    cu["shut"] = ss(T["catch"] + 1.0, T["catch"] + 1.9, t)
    cu["static"] = 0.0
    cu["glow"] = 1.4
    st["fx"].update({"key": 0.35, "motes": True, "debris": 0.0, "fog": 0.010})
    at = Vector(cu["loc"])
    st["lamps"] = [{"loc": at + side * 0.5 + Vector((0, 0, 0.1)), "to": c0 + up * 0.9, "energy": 45 + 45 * k, "color": "#FFD9A0", "size": 0.5},
                   {"loc": c0 + Vector((1.8, -1.6, 2.2)), "to": c0 + up * 0.5, "energy": 240, "color": "#8FA8FF", "size": 1.2}]


def camera(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    k = ss(T["catch"] - 0.1, T["catch"] + 1.5, t)
    e = ss(T["s6"], T["s7"], t)
    face = h.head("noob")
    if t >= CUTS[0]:                                         # the embrace, close, drifting in
        u = ss(CUTS[0], T["s7"], t)
        c = face.lerp(h.cube, 0.52)
        d = Vector((-0.62, 0.78, 0.02)).lerp(Vector((-0.50, 0.86, 0.10)), u).normalized()
        y, p, r = h.handheld(t, 0.07)
        return {"loc": c + d * lerp(3.05, 2.75, u), "look": c, "lens": 44, "fstop": 2.4, "yaw": y, "pitch": p}
    c = face.lerp(h.cube, 0.5)
    d = Vector((-0.55, 0.82, -0.12)).lerp(Vector((-0.42, 0.90, 0.10)), k).normalized()
    y, p, r = h.handheld(t, 0.07)
    return {"loc": c + d * lerp(lerp(4.3, 3.3, ss(T["s6"], T["catch"], t)), 3.0, k), "look": c, "lens": lerp(36, 42, k), "fstop": 2.8, "yaw": y, "pitch": p}
