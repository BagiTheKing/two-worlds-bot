from mathutils import Vector
import math

CUTS = [26.05]


def turn(t, h):
    """Head first toward the cell; when he has it, the fall swings him round it, upright, tipping slowly back."""
    ss, T = h.ss, h.T
    a = ss(T["s6"], T["catch"], t)
    b = ss(T["catch"] - 0.55, T["catch"] + 1.1, t)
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
    k = ss(T["catch"] - 0.6, CUTS[0] + 0.02, t) if t < CUTS[0] else 1.0    # and close round it: he has it when we cut close
    give = math.sin(math.pi * ss(T["catch"], T["catch"] + 0.55, t))
    up = q @ Vector((0, 0, 1))
    f = q @ Vector((0, -1, 0))
    fwd = lerp(lerp(95, 138, r), 57, k)
    shut_ = ss(T["catch"] + 0.22, T["catch"] + 0.72, t) if t < CUTS[0] else 1.0
    out = lerp(lerp(26, 6, r) + 16 * ss(T["catch"] - 0.2, T["catch"] + 0.1, t), -9, shut_)    # open first: the cube comes in between them
    flow = math.sin(t * 3.1)
    n["pose"] = {"chest_lean": lerp(-10, 7, k) + 7 * give, "head_nod": lerp(-34, 20, k) + 6 * give, "head_tilt": 8 * k,
                 "head_turn": lerp(16, 6, k),
                 "arm_sl": {"fwd": fwd, "out": out - 1.0 * k}, "arm_sr": {"fwd": fwd - 6 * (1 - k), "out": out - 1.0 * k},
                 "leg_sl": {"fwd": lerp(-22 + 5 * flow, 30 + 4 * math.sin(t * 1.6), k), "out": 6},
                 "leg_sr": {"fwd": lerp(-6 - 5 * flow, 8 + 4 * math.sin(t * 1.6 + 1.5), k), "out": 6}}
    peace = ss(T["catch"] + 0.5, T["catch"] + 1.6, t)
    fc = n["face"]
    was = dict(fc)
    fc.update({"both_to": lerp(-0.38, -0.05, peace), "both_ti": lerp(0.12, 0.0, peace), "m_arch": lerp(-0.05, -0.42, peace),
               "both_ps": 1.0, "both_open": 1 - 0.95 * ss(T["catch"] + 0.45, T["catch"] + 0.7, t) * (1 - ss(T["catch"] + 1.25, T["catch"] + 1.5, t))})
    vf = ss(T["s7"] - 1.2, T["s7"], t)
    for k_ in ("both_to", "both_ti", "m_arch", "both_ps"):
        if k_ in was:
            fc[k_] = lerp(fc[k_], was[k_], vf)
    cu = st["cube"]
    a = ss(T["s6"], T["catch"], t)
    far = c0 + up * (2.75 - 0.95 * a) + f * lerp(0.75, 0.42, a)
    held = c0 + f * 0.93 + up * 0.18
    cu["loc"] = far.lerp(held, k) + f * 0.6 * math.sin(math.pi * k)     # round in front of his face, never through it
    cu["held"] = k
    v = ss(T["s7"] - 1.2, T["s7"], t)                         # into shot 7 without a step: its pose, light and frame
    cu["front"], cu["up"] = 0.50, lerp(0.98, 0.90, v)
    p7 = {"chest_lean": 5 + 2 * math.sin(t * 1.6), "head_nod": 14 + 2 * math.sin(t * 0.9), "head_tilt": 8 + 3 * math.sin(t * 1.1), "head_turn": 5 * math.sin(t * 0.7)}
    for k_, x_ in p7.items():
        n["pose"][k_] = lerp(n["pose"][k_], x_, v)
    for a_, x_, y_ in (("leg_sl", 30 + 9 * math.sin(t * 0.9), 7), ("leg_sr", 8 + 9 * math.sin(t * 0.9 + 2), 7), ("arm_sl", 57 + 2.5 * math.sin(t * 1.1), -10), ("arm_sr", 58 - 2 * math.sin(t * 1.1), -10)):
        n["pose"][a_] = {"fwd": lerp(n["pose"][a_]["fwd"], x_, v), "out": lerp(n["pose"][a_]["out"], y_, v)}
    face = h.head("noob")
    see = (face - cu["loc"]).normalized()
    side = Vector((-0.35, 0.90, 0.1))
    if t < T["catch"] + 0.7:
        cu["head_quat"] = h.lie((0, 0, 1), see + side * 0.75).slerp(q, k)
    if t >= CUTS[0]:                                         # he looks up at the one who came for him
        cu["head_quat"] = h.lie((0.25, -0.35, 0.9), Vector((-0.55, 0.80, 0.30))).slerp(q, v)
    cu["shut"] = ss(T["catch"] + 1.0, T["catch"] + 1.9, t)
    cu["static"] = 0.0
    cu["glow"] = 1.4
    st["fx"].update({"key": 0.35, "motes": True, "debris": 0.0, "fog": 0.010 + 0.002 * v})
    st["fx"]["key"] = lerp(0.35, 0.32, v)
    at = Vector(cu["loc"])
    st["lamps"] = [{"loc": at + side * 0.5 + Vector((0, 0, 0.1)), "to": c0 + up * 0.9, "energy": 45 + 45 * k, "color": "#FFD9A0", "size": 0.5},
                   {"loc": c0 + Vector((1.8, -1.6, 2.2)), "to": c0 + up * 0.5, "energy": 240, "color": "#8FA8FF", "size": 1.2}]
    if v > 0:
        a7, b7 = c0 + f * 1.15 + up * 0.15, c0 + Vector((1.6, -2.2, 1.9))
        L0, L1 = st["lamps"]
        L0.update({"loc": L0["loc"].lerp(a7, v), "to": (c0 + up * 0.9).lerp(c0 + up * 0.95, v), "energy": lerp(L0["energy"], 75, v), "color": "#FFD9A0" if v < 0.02 else "#FFDEA8"})
        L1.update({"loc": L1["loc"].lerp(b7, v), "to": (c0 + up * 0.5).lerp(c0 + up * 0.4, v), "energy": lerp(240, 260, v)})


def camera(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    k = ss(T["catch"] - 0.1, T["catch"] + 1.5, t)
    e = ss(T["s6"], T["s7"], t)
    face = h.head("noob")
    if t >= CUTS[0]:                                         # the embrace, close, drifting in
        u = ss(CUTS[0], T["s7"], t)
        v = ss(T["s7"] - 1.2, T["s7"], t)
        c = face.lerp(h.cube, lerp(0.52, 0.46, v))
        d = Vector((-0.62, 0.78, 0.02)).lerp(Vector((-0.50, 0.86, 0.10)), u).normalized()
        y, p, r = h.handheld(t, 0.07)
        return {"loc": c + d * lerp(3.05, 2.75, u), "look": c, "lens": 44, "fstop": lerp(2.4, 2.6, v), "yaw": y, "pitch": p, "up": Vector((0, 0, 1)) + 0.4 * v * (st["noob"]["quat"] @ Vector((0, 0, 1)))}
    c = face.lerp(h.cube, 0.5)
    d = Vector((-0.55, 0.82, -0.12)).lerp(Vector((-0.42, 0.90, 0.10)), k).normalized()
    y, p, r = h.handheld(t, 0.07)
    return {"loc": c + d * lerp(lerp(4.3, 3.3, ss(T["s6"], T["catch"], t)), 3.0, k), "look": c, "lens": lerp(36, 42, k), "fstop": 2.8, "yaw": y, "pitch": p}
