from mathutils import Vector, Quaternion
import math


def cam_offset_dir(t, h):
    u = h.ss(h.T["s6"], h.T["s7"], t)
    a = math.radians(h.lerp(156.0, 140.0, u))
    dz = h.lerp(-0.14, -0.06, u)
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

    give = ss(T["catch"] - 0.04, T["catch"] + 0.14, t) * (1.0 - ss(T["catch"] + 0.14, T["catch"] + 0.55, t))
    c0 = h.path(t) + Vector((0.3, 0, 1.2)) - f * (0.04 * give)
    n["quat"] = q
    n["loc"] = h.feet_for(c0, q, 1.2)

    reach = ss(T["s6"], T["catch"] - 0.05, t)
    fold = ss(T["catch"], T["catch"] + 0.55, t)
    bow = ss(T["catch"] + 0.25, T["s7"] - 0.20, t)

    breath = math.sin(t * 2.1)
    arm_fwd = lerp(lerp(98.0, 88.0, reach), 70.0, fold) + 0.5 * breath
    arm_sl_out = lerp(lerp(-3.0, -5.0, reach), -11.0, fold)
    arm_sr_out = lerp(lerp(-1.0, -2.5, reach), -4.0, fold)
    chest_lean = lerp(lerp(14.0, 11.0, reach), 9.0, fold) - 3.0 * give + 0.8 * breath
    head_nod = lerp(lerp(8.0, 14.0, reach), 29.0, bow) + 1.8 * give + 0.6 * math.sin(t * 1.8 + 0.5)
    head_tilt = 3.5 * bow

    n["pose"] = {
        "chest_lean": chest_lean,
        "head_nod": head_nod,
        "head_tilt": head_tilt,
        "arm_sl": {"fwd": arm_fwd, "out": arm_sl_out},
        "arm_sr": {"fwd": arm_fwd + 1.0, "out": arm_sr_out},
        "leg_sl": {"fwd": lerp(-8.0, 6.0, fold) + 3.0 * math.sin(t * 1.5), "out": 5.0},
        "leg_sr": {"fwd": lerp(6.0, 0.0, fold) + 3.0 * math.sin(t * 1.5 + 1.4), "out": 5.0}
    }

    relief_shut = ss(26.05, 26.25, t) * (1.0 - ss(26.45, 26.65, t))
    peace_soft = ss(26.60, 27.50, t)
    both_open = lerp(1.0, 0.84, peace_soft) * (1.0 - relief_shut)
    catch_to_peace = ss(T["catch"], T["catch"] + 1.0, t)

    n["face"] = {
        "both_open": both_open,
        "both_h": lerp(1.35, 1.28, catch_to_peace),
        "both_w": 1.0,
        "both_ps": lerp(0.85, 0.95, catch_to_peace),
        "both_px": 0.0,
        "both_py": lerp(-0.18, -0.35, bow),
        "both_to": lerp(-0.25, -0.08, catch_to_peace),
        "both_tm": lerp(-0.06, 0.0, catch_to_peace),
        "both_ti": lerp(0.14, 0.05, catch_to_peace),
        "both_bo": 0.0,
        "both_bm": 0.0,
        "both_bi": 0.0,
        "m_arch": lerp(lerp(-0.05, -0.15, reach), -0.44, catch_to_peace),
        "m_w": lerp(1.20, 1.60, catch_to_peace),
        "m_o": lerp(0.14, 0.0, ss(T["catch"] - 0.15, T["catch"] + 0.30, t))
    }

    cu = st["cube"]
    far = ss(T["s6"], T["catch"], t)
    draw_in = ss(T["catch"], T["catch"] + 0.80, t)
    reach_dist = (1.0 - far) ** 1.4
    cu["loc"] = c0 + f * (0.55 + 1.20 * reach_dist) + up_vec * (0.02 - 0.40 * reach_dist)
    cu["held"] = ss(T["catch"] - 0.02, T["catch"] + 0.15, t)
    cu["front"] = lerp(0.52, 0.46, draw_in)
    cu["up"] = 1.02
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
    cu["shut"] = ss(26.40, 27.00, t)
    cu["glow"] = lerp(0.45, 0.38, draw_in)
    cu["static"] = 0.0

    st["fx"].update({"key": 0.30, "motes": True, "debris": 0.55, "fog": 0.012})
    st["look"].update({"bloom": 0.06, "glow": 0.10})

    cube_pos = cu["loc"] if cu["held"] < 0.5 else (c0 + f * cu["front"] + up_vec * -0.04)
    st["lamps"] = [
        {"loc": cube_pos + f * 0.20 + Vector((0, 0, -0.10)), "to": c0 + Vector((0, 0, 0.38)), "energy": 32.0 + 24.0 * fold, "color": "#FFCC77", "size": 0.65},
        {"loc": c0 + Vector((1.8, -2.0, 1.8)), "to": c0 + Vector((0, 0, 0.40)), "energy": 210.0, "color": "#8AA4FF", "size": 1.3},
        {"loc": c0 + d * 1.5 + pic_right * -1.2 + Vector((0, 0, -0.3)), "to": c0 + Vector((0, 0, 0.25)), "energy": 28.0, "color": "#9B86D9", "size": 1.6}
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
        "loc": look + d * h.lerp(3.75, 2.95, u),
        "look": look,
        "lens": h.lerp(33.0, 38.0, u),
        "fstop": 2.8,
        "yaw": y,
        "pitch": p
    }
