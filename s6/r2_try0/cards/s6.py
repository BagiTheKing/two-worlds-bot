from mathutils import Vector, Quaternion
import math


def cam_offset_dir(t, h):
    u = h.ss(h.T["s6"], h.T["s7"], t)
    a = math.radians(h.lerp(114.0, 102.0, u))
    dz = h.lerp(-0.20, -0.13, u)
    return Vector((math.cos(a), math.sin(a), dz)).normalized()


def turn(t, h):
    ss = h.ss
    a = ss(h.T["s6"], h.T["catch"], t)
    b = ss(h.T["catch"] + 0.25, h.T["s7"], t)
    q1 = h.lie((0.10, 0.04, 0.99), (-0.77, 0.64, -0.05))
    q2 = h.lie((0.08, 0.03, 0.996), (-0.67, 0.74, 0.0))
    q3 = h.lie((0.12, -0.04, 0.99), (-0.56, 0.83, 0.04))
    return q1.slerp(q2, a).slerp(q3, b)


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    n = st["noob"]
    q = turn(t, h)
    f = q @ Vector((0, -1, 0))
    up_vec = q @ Vector((0, 0, 1))

    give = ss(T["catch"] - 0.05, T["catch"] + 0.16, t) * (1.0 - ss(T["catch"] + 0.16, T["catch"] + 0.68, t))
    c0 = h.path(t) + Vector((0.3, 0, 1.2)) - f * (0.06 * give)
    n["quat"] = q
    n["loc"] = h.feet_for(c0, q, 1.2)

    r = ss(T["s6"], T["catch"] - 0.15, t)
    k = ss(T["catch"] - 0.08, T["catch"] + 0.55, t)
    bow = ss(T["catch"] + 0.25, T["s7"] - 0.15, t)

    breath = math.sin(t * 2.0)
    arm_fwd = lerp(lerp(106.0, 88.0, r), 56.0, k) + 0.6 * breath
    arm_out = lerp(lerp(18.0, 6.0, r), -10.0, k)
    chest_lean = lerp(lerp(8.0, 18.0, r), 12.0, k) - 4.5 * give + 0.8 * breath
    head_nod = lerp(lerp(10.0, 14.0, r), 24.5, bow) + 2.0 * ss(T["catch"] + 1.4, T["s7"], t) + 2.5 * give + 0.6 * math.sin(t * 1.8 + 0.5)
    head_tilt = 4.2 * bow

    n["pose"] = {
        "chest_lean": chest_lean,
        "head_nod": head_nod,
        "head_tilt": head_tilt,
        "arm_sl": {"fwd": arm_fwd, "out": arm_out},
        "arm_sr": {"fwd": arm_fwd + 1.5, "out": arm_out - 0.5},
        "leg_sl": {"fwd": lerp(-8.0, 10.0, k) + 3.0 * math.sin(t * 1.5), "out": 5.0},
        "leg_sr": {"fwd": lerp(8.0, 2.0, k) + 3.0 * math.sin(t * 1.5 + 1.4), "out": 5.0}
    }

    relief_shut = ss(26.10, 26.28, t) * (1.0 - ss(26.44, 26.80, t))
    peace_soft = ss(26.65, 27.65, t)
    both_open = lerp(1.0, 0.84, peace_soft) * (1.0 - relief_shut)
    longing_to_peace = ss(T["catch"] - 0.12, T["catch"] + 1.15, t)
    eye_track = ss(T["s6"], T["catch"] - 0.12, t)

    n["face"] = {
        "both_open": both_open,
        "both_h": 1.38,
        "both_w": 1.0,
        "both_ps": lerp(0.86, 0.95, longing_to_peace),
        "both_px": lerp(0.24, 0.0, eye_track),
        "both_py": lerp(-0.22, -0.36, bow),
        "both_to": lerp(-0.30, -0.10, longing_to_peace),
        "both_tm": lerp(-0.08, -0.02, longing_to_peace),
        "both_ti": lerp(0.12, 0.05, longing_to_peace),
        "both_bo": 0.0,
        "both_bm": 0.0,
        "both_bi": 0.0,
        "m_arch": lerp(lerp(-0.06, -0.16, r), -0.42, longing_to_peace),
        "m_w": lerp(1.32, 1.56, longing_to_peace),
        "m_o": lerp(0.06, 0.0, ss(T["catch"] - 0.1, T["catch"] + 0.45, t))
    }

    d = cam_offset_dir(t, h)
    pic_right = Vector((-d.y, d.x, 0.0)).normalized()

    cu = st["cube"]
    far = ss(T["s6"], T["catch"], t)
    draw_in = ss(T["catch"], T["catch"] + 0.65, t)
    meet = c0 + f * 0.54 + up_vec * -0.14
    cu["loc"] = meet + f * (0.95 * (1.0 - far)) + pic_right * (0.42 * (1.0 - far)) + Vector((0, 0, -0.42 * (1.0 - far)))
    cu["held"] = ss(T["catch"] - 0.04, T["catch"] + 0.28, t)
    cu["front"] = lerp(0.54, 0.41, draw_in)
    cu["up"] = 0.85
    cu["side"] = 0.0
    cu["quat"] = None
    cu["turn"] = None

    prof_dir = (-pic_right * 0.80 + d * 0.38 + Vector((0, 0, 0.46))).normalized()
    out_dir = (d * 0.95 + Vector((0, 0, 0.28))).normalized()
    head_turn_u = ss(T["catch"] - 0.55, T["catch"] + 0.45, t)
    cube_look = prof_dir.lerp(out_dir, head_turn_u).normalized()
    cu["head_quat"] = h.lie((0, 0, 1), cube_look)
    cu["shut"] = ss(26.38, 26.64, t) * (1.0 - 0.80 * ss(27.72, 28.35, t))
    cu["glow"] = lerp(0.52, 0.40, draw_in)
    cu["static"] = 0.0

    st["fx"].update({"key": 0.34, "motes": True, "debris": 0.52, "fog": 0.011})
    st["look"].update({"bloom": 0.06, "glow": 0.10})

    cube_pos = cu["loc"] if cu["held"] < 0.5 else (c0 + f * cu["front"] + up_vec * -0.14)
    to_face = (c0 + Vector((0, 0, 0.52)) - cube_pos).normalized()
    st["lamps"] = [
        {"loc": cube_pos + to_face * 0.28 + f * 0.16, "to": c0 + Vector((0, 0, 0.48)), "energy": 14.0 + 10.0 * k, "color": "#FFCF86", "size": 0.68},
        {"loc": c0 + Vector((1.6, -2.0, 1.8)), "to": c0 + Vector((0, 0, 0.42)), "energy": 165.0, "color": "#8AA4FF", "size": 1.2},
        {"loc": c0 + d * 1.6 + pic_right * -1.2 + Vector((0, 0, -0.4)), "to": c0 + Vector((0, 0, 0.25)), "energy": 18.0, "color": "#9B86D9", "size": 1.6}
    ]


def camera(st, t, h):
    T = h.T
    u = h.ss(T["s6"], T["s7"], t)
    d = cam_offset_dir(t, h)
    nh = h.head("noob")
    ch = h.head("cube")
    look = nh.lerp(ch, 0.44)
    y, p, r = h.handheld(t, 0.05)
    return {
        "loc": look + d * h.lerp(4.2, 3.15, u),
        "look": look,
        "lens": h.lerp(33.0, 43.0, u),
        "fstop": 2.8,
        "yaw": y,
        "pitch": p
    }
