from mathutils import Vector, Quaternion
import math


def cam_offset_dir(t, h):
    u = h.ss(h.T["s6"], h.T["s7"], t)
    a = math.radians(h.lerp(158.0, 126.0, u))
    dz = h.lerp(-0.15, -0.07, u)
    return Vector((math.cos(a), math.sin(a), dz)).normalized()


def turn(t, h):
    ss = h.ss
    a = ss(h.T["s6"], h.T["catch"], t)
    b = ss(h.T["catch"] + 0.25, h.T["s7"], t)
    q1 = h.lie((0.12, 0.04, 0.99), (-0.74, 0.67, -0.05))
    q2 = h.lie((0.09, 0.03, 0.995), (-0.64, 0.77, 0.0))
    q3 = h.lie((0.12, -0.04, 0.99), (-0.50, 0.86, 0.04))
    return q1.slerp(q2, a).slerp(q3, b)


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    n = st["noob"]
    q = turn(t, h)
    f = q @ Vector((0, -1, 0))
    up_vec = q @ Vector((0, 0, 1))

    give = ss(T["catch"] - 0.04, T["catch"] + 0.14, t) * (1.0 - ss(T["catch"] + 0.14, T["catch"] + 0.58, t))
    c0 = h.path(t) + Vector((0.3, 0, 1.2)) - f * (0.045 * give)
    n["quat"] = q
    n["loc"] = h.feet_for(c0, q, 1.2)

    reach = ss(T["s6"], T["catch"] - 0.05, t)
    fold = ss(T["catch"] + 0.04, T["catch"] + 0.65, t)
    bow = ss(T["catch"] + 0.30, T["s7"] - 0.25, t)

    breath = math.sin(t * 2.1)
    arm_fwd = lerp(lerp(104.0, 86.0, reach), 62.0, fold) + 0.6 * breath
    arm_out = lerp(lerp(18.0, 4.0, reach), -8.8, fold)
    chest_lean = lerp(lerp(15.0, 12.0, reach), 10.0, fold) - 3.5 * give + 0.9 * breath
    head_nod = lerp(lerp(8.0, 12.0, reach), 24.0, bow) + 2.5 * ss(T["catch"] + 1.3, T["s7"], t) + 2.2 * give + 0.7 * math.sin(t * 1.8 + 0.5)
    head_tilt = 3.0 * bow

    n["pose"] = {
        "chest_lean": chest_lean,
        "head_nod": head_nod,
        "head_tilt": head_tilt,
        "arm_sl": {"fwd": arm_fwd, "out": arm_out},
        "arm_sr": {"fwd": arm_fwd + 1.2, "out": arm_out},
        "leg_sl": {"fwd": lerp(-8.0, 6.0, fold) + 3.0 * math.sin(t * 1.5), "out": 5.0},
        "leg_sr": {"fwd": lerp(6.0, 0.0, fold) + 3.0 * math.sin(t * 1.5 + 1.4), "out": 5.0}
    }

    relief_shut = ss(25.98, 26.22, t) * (1.0 - ss(26.38, 26.70, t))
    peace_soft = ss(26.60, 27.60, t)
    both_open = lerp(1.0, 0.82, peace_soft) * (1.0 - relief_shut)
    catch_to_peace = ss(T["catch"] - 0.10, T["catch"] + 1.10, t)

    n["face"] = {
        "both_open": both_open,
        "both_h": lerp(1.35, 1.30, catch_to_peace),
        "both_w": 1.0,
        "both_ps": lerp(0.85, 0.96, catch_to_peace),
        "both_px": 0.0,
        "both_py": lerp(-0.20, -0.34, bow),
        "both_to": lerp(-0.26, -0.10, catch_to_peace),
        "both_tm": lerp(-0.08, 0.0, catch_to_peace),
        "both_ti": lerp(0.14, 0.06, catch_to_peace),
        "both_bo": 0.0,
        "both_bm": 0.0,
        "both_bi": 0.0,
        "m_arch": lerp(lerp(0.05, -0.08, reach), -0.44, catch_to_peace),
        "m_w": lerp(1.18, 1.62, catch_to_peace),
        "m_o": lerp(0.18, 0.0, ss(T["catch"] - 0.18, T["catch"] + 0.35, t))
    }

    cu = st["cube"]
    far = ss(T["s6"], T["catch"], t)
    draw_in = ss(T["catch"], T["catch"] + 0.75, t)
    meet = c0 + f * 0.60 + up_vec * -0.06
    cu["loc"] = meet + f * (1.22 * (1.0 - far)) + Vector((0, 0, -0.48 * (1.0 - far)))
    cu["held"] = ss(T["catch"] - 0.02, T["catch"] + 0.25, t)
    cu["front"] = lerp(0.60, 0.52, draw_in)
    cu["up"] = 0.98
    cu["side"] = 0.0
    cu["quat"] = None
    cu["turn"] = None

    d = cam_offset_dir(t, h)
    pic_right = Vector((-d.y, d.x, 0.0)).normalized()
    prof_dir = (pic_right * 0.78 + d * 0.22 + Vector((0, 0, 0.60))).normalized()
    out_dir = (d * 0.90 + Vector((0, 0, 0.42))).normalized()
    head_turn_u = ss(T["catch"] - 0.55, T["catch"] + 0.55, t)
    cube_look = prof_dir.lerp(out_dir, head_turn_u).normalized()
    cu["head_quat"] = h.lie((0, 0, 1), cube_look)
    cu["shut"] = ss(26.35, 26.65, t) * (1.0 - ss(27.75, 28.10, t))
    cu["glow"] = lerp(0.45, 0.38, draw_in)
    cu["static"] = 0.0

    st["fx"].update({"key": 0.30, "motes": True, "debris": 0.45, "fog": 0.012})
    st["look"].update({"bloom": 0.06, "glow": 0.10})

    cube_pos = cu["loc"] if cu["held"] < 0.5 else (c0 + f * cu["front"] + up_vec * -0.06)
    st["lamps"] = [
        {"loc": cube_pos + f * 0.25 + Vector((0, 0, -0.15)), "to": c0 + Vector((0, 0, 0.38)), "energy": 28.0 + 20.0 * fold, "color": "#FFCC77", "size": 0.65},
        {"loc": c0 + Vector((1.7, -2.1, 1.9)), "to": c0 + Vector((0, 0, 0.40)), "energy": 220.0, "color": "#8AA4FF", "size": 1.2},
        {"loc": c0 + d * 1.5 + pic_right * -1.3 + Vector((0, 0, -0.4)), "to": c0 + Vector((0, 0, 0.25)), "energy": 26.0, "color": "#9B86D9", "size": 1.6}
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
        "loc": look + d * h.lerp(3.85, 2.90, u),
        "look": look,
        "lens": h.lerp(32.0, 39.0, u),
        "fstop": 2.8,
        "yaw": y,
        "pitch": p
    }
