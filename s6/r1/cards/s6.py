from mathutils import Vector, Quaternion
import math


def cam_offset_dir(t, h):
    u = h.ss(h.T["s6"], h.T["s7"], t)
    a = math.radians(h.lerp(148.0, 122.0, u))
    dz = h.lerp(-0.14, 0.04, u)
    return Vector((math.cos(a), math.sin(a), dz)).normalized()


def turn(t, h):
    ss = h.ss
    a = ss(h.T["s6"], h.T["catch"], t)
    b = ss(h.T["catch"] + 0.25, h.T["s7"], t)
    q1 = h.lie((0.12, 0.04, 0.99), (-0.82, 0.57, -0.08))
    q2 = h.lie((0.08, 0.03, 0.996), (-0.68, 0.73, 0.0))
    q3 = h.lie((0.13, -0.04, 0.99), (-0.50, 0.86, 0.05))
    return q1.slerp(q2, a).slerp(q3, b)


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    n = st["noob"]
    q = turn(t, h)
    f = q @ Vector((0, -1, 0))
    up_vec = q @ Vector((0, 0, 1))

    give = ss(T["catch"] - 0.05, T["catch"] + 0.14, t) * (1.0 - ss(T["catch"] + 0.14, T["catch"] + 0.60, t))
    c0 = h.path(t) + Vector((0.3, 0, 1.2)) - f * (0.045 * give)
    n["quat"] = q
    n["loc"] = h.feet_for(c0, q, 1.2)

    r = ss(T["s6"], T["catch"] - 0.08, t)
    k = ss(T["catch"] - 0.04, T["catch"] + 0.55, t)
    bow = ss(T["catch"] + 0.35, T["s7"] - 0.15, t)

    breath = math.sin(t * 2.1)
    arm_fwd = lerp(lerp(82.0, 79.0, r), 75.0, k) + 0.8 * breath
    arm_out = lerp(lerp(7.0, 0.0, r), -7.5, k)
    chest_lean = lerp(lerp(14.0, 11.5, r), 11.0, k) - 3.5 * give + 1.0 * breath
    head_nod = lerp(lerp(10.0, 13.0, r), 22.0, bow) + 3.0 * ss(T["catch"] + 1.4, T["s7"], t) + 2.5 * give + 0.8 * math.sin(t * 1.9 + 0.6)
    head_tilt = 3.5 * bow

    n["pose"] = {
        "chest_lean": chest_lean,
        "head_nod": head_nod,
        "head_tilt": head_tilt,
        "arm_sl": {"fwd": arm_fwd, "out": arm_out},
        "arm_sr": {"fwd": arm_fwd + 1.5, "out": arm_out},
        "leg_sl": {"fwd": lerp(-6.0, 9.0, k) + 3.5 * math.sin(t * 1.5), "out": 5.0},
        "leg_sr": {"fwd": lerp(8.0, 3.0, k) + 3.5 * math.sin(t * 1.5 + 1.4), "out": 5.0}
    }

    relief_shut = ss(26.00, 26.22, t) * (1.0 - ss(26.52, 26.98, t))
    peace_soft = ss(26.60, 27.60, t)
    both_open = lerp(1.0, 0.78, peace_soft) * (1.0 - relief_shut)
    longing_to_peace = ss(T["catch"] - 0.15, T["catch"] + 1.15, t)

    n["face"] = {
        "both_open": both_open,
        "both_h": 1.35,
        "both_w": 1.0,
        "both_ps": lerp(0.86, 0.94, longing_to_peace),
        "both_px": 0.0,
        "both_py": lerp(-0.22, -0.35, bow),
        "both_to": lerp(-0.32, -0.14, longing_to_peace),
        "both_tm": lerp(-0.10, -0.04, longing_to_peace),
        "both_ti": lerp(0.12, 0.05, longing_to_peace),
        "both_bo": 0.0,
        "both_bm": 0.0,
        "both_bi": 0.0,
        "m_arch": lerp(lerp(-0.06, -0.18, r), -0.40, longing_to_peace),
        "m_w": lerp(1.35, 1.55, longing_to_peace),
        "m_o": lerp(0.05, 0.0, ss(T["catch"] - 0.1, T["catch"] + 0.5, t))
    }

    cu = st["cube"]
    far = ss(T["s6"], T["catch"], t)
    draw_in = ss(T["catch"], T["catch"] + 0.75, t)
    meet = c0 + f * 0.66 + up_vec * -0.02
    cu["loc"] = meet + f * (1.20 * (1.0 - far)) + Vector((0, 0, -0.55 * (1.0 - far)))
    cu["held"] = ss(T["catch"] - 0.04, T["catch"] + 0.28, t)
    cu["front"] = lerp(0.64, 0.55, draw_in)
    cu["up"] = 1.05
    cu["side"] = 0.0
    cu["quat"] = None
    cu["turn"] = None

    d = cam_offset_dir(t, h)
    pic_right = Vector((-d.y, d.x, 0.0)).normalized()
    prof_dir = (pic_right * 0.80 + d * 0.42 + Vector((0, 0, 0.52))).normalized()
    out_dir = (d * 0.96 + Vector((0, 0, 0.26))).normalized()
    head_turn_u = ss(T["catch"] - 0.55, T["catch"] + 0.45, t)
    cube_look = prof_dir.lerp(out_dir, head_turn_u).normalized()
    cu["head_quat"] = h.lie((0, 0, 1), cube_look)
    cu["shut"] = ss(26.35, 26.65, t) * (1.0 - ss(27.75, 28.15, t))
    cu["glow"] = lerp(0.42, 0.32, draw_in)
    cu["static"] = 0.0

    st["fx"].update({"key": 0.28, "motes": True, "debris": 0.4, "fog": 0.013})
    st["look"].update({"bloom": 0.14, "glow": 0.28})

    cube_pos = cu["loc"] if cu["held"] < 0.5 else (c0 + f * cu["front"] + up_vec * -0.02)
    to_noob = (c0 + Vector((0, 0, 0.42)) - cube_pos).normalized()
    st["lamps"] = [
        {"loc": cube_pos + to_noob * 0.26, "to": c0 + Vector((0, 0, 0.45)), "energy": 36.0 + 36.0 * k, "color": "#FFCF80", "size": 0.48},
        {"loc": c0 + Vector((1.6, -2.0, 1.8)), "to": c0 + Vector((0, 0, 0.45)), "energy": 210.0, "color": "#8AA4FF", "size": 1.2},
        {"loc": c0 + d * 1.4 + pic_right * -1.2 + Vector((0, 0, -0.5)), "to": c0 + Vector((0, 0, 0.2)), "energy": 22.0, "color": "#9B86D9", "size": 1.6}
    ]


def camera(st, t, h):
    T = h.T
    u = h.ss(T["s6"], T["s7"], t)
    d = cam_offset_dir(t, h)
    nh = h.head("noob")
    ch = h.head("cube")
    look = nh.lerp(ch, 0.42)
    y, p, r = h.handheld(t, 0.05)
    return {
        "loc": look + d * h.lerp(4.2, 3.1, u),
        "look": look,
        "lens": h.lerp(33.0, 43.0, u),
        "fstop": 2.8,
        "yaw": y,
        "pitch": p
    }
