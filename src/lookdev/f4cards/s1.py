from mathutils import Vector
import math


def stage(st, t, h):
    ss, lerp = h.ss, h.lerp
    u_rise = ss(0.0, 6.2, t)
    cam_loc = Vector((
        lerp(-4.20, -3.40, u_rise),
        lerp(-30.60, -30.00, u_rise),
        lerp(7.65, 9.76, u_rise),
    ))

    # Cube floats steadily up from the mist with continuous drift
    c = Vector((
        lerp(-1.75, -1.50, u_rise),
        lerp(-28.40, -27.75, u_rise),
        lerp(8.00, 10.18, u_rise) + 0.02 * math.sin(t * 1.8),
    ))
    cu = st["cube"]
    cu["loc"] = c
    cu["held"] = 0.0
    cu["shut"] = 0.0
    to_cam = (cam_loc - c).normalized()
    look_dir = (to_cam + Vector((0.04 * math.sin(t * 0.7), 0.0, 0.02 * math.sin(t * 0.9)))).normalized()
    cu["head_quat"] = h.lie((0.04 * math.sin(t * 0.9), 0.05 * math.sin(t * 0.7), 1.0), look_dir)
    cu["quat"] = h.lie((0.02 * math.sin(t * 0.9), 0.03 * math.cos(t * 0.7), 1.0), Vector((-0.82, -0.57, 0.0)).normalized())
    # Controlled glow that preserves facial contrast without washing out
    cu["glow"] = lerp(2.0, 1.3, ss(2.5, 4.5, t)) + 0.12 * math.sin(t * 2.2)
    cu["static"] = 0.85 * ss(0.4, 1.4, t)                      # the magenta leaks up to the sky: the last piece of Null

    # Timing curves for acting
    br_s = math.sin(t * 2.1)
    br_n = math.sin(t * 1.8 + 1.2)
    watch = ss(1.0, 2.6, t)
    flinch = ss(2.9, 3.35, t)
    flinch_settle = ss(3.5, 4.3, t)
    s_recoil = flinch - 0.30 * flinch_settle
    settle_end = ss(4.8, 5.95, t)
    lean_in = ss(3.3, 5.0, t)
    n_settle = ss(4.8, 5.95, t)
    p_tilt = ss(2.5, 3.8, t)
    p_settle = ss(4.4, 5.95, t)

    # Steve: recoil, then follow-through settle where he reaches toward Noob
    st["steve"]["loc"] = Vector((3.35 + 0.18 * s_recoil - 0.05 * settle_end, -26.10, 11.0))
    st["steve"]["yaw"] = -90.0
    sp = st["steve"]["pose"]
    sp["chest_lean"] = 10.0 + 5.0 * watch - 20.0 * flinch + 6.0 * flinch_settle + 4.5 * settle_end + 1.1 * br_s
    sp["chest_twist"] = -4.0 * flinch + 3.0 * flinch_settle + 8.0 * settle_end
    sp["head_nod"] = 25.0 - 11.0 * ss(0.5, 2.8, t) - 8.0 * flinch + 4.0 * flinch_settle + 5.0 * settle_end + 0.8 * br_s
    sp["head_turn"] = 17.0 + 5.0 * flinch - 3.0 * flinch_settle + 11.0 * settle_end + 1.5 * math.sin(t * 0.8)
    sp["head_tilt"] = -5.0 * flinch + 2.0 * flinch_settle - 4.0 * settle_end
    sp["arm_sl"] = {
        "fwd": 12.0 + 3.0 * watch + 28.0 * flinch - 10.0 * flinch_settle - 8.0 * settle_end + 1.2 * br_s,
        "out": 3.0 + 6.0 * flinch - 3.0 * flinch_settle,
        "elbow": 20.0 + 45.0 * flinch - 15.0 * flinch_settle - 18.0 * settle_end,
    }
    sp["arm_sr"] = {
        "fwd": 10.0 + 4.0 * watch + 22.0 * flinch - 8.0 * flinch_settle + 18.0 * settle_end + 1.0 * br_s,
        "out": -4.0 + 2.0 * flinch - 3.0 * settle_end,
        "elbow": 18.0 + 40.0 * flinch - 12.0 * flinch_settle + 6.0 * settle_end,
    }
    st["steve"]["face"].update({
        "both_open": 1.0,
        "both_ps": lerp(0.70, 0.35, flinch) + 0.08 * flinch_settle,
        "bb_raise": lerp(0.50, 1.28, flinch) - 0.20 * flinch_settle + 0.15 * settle_end,
        "bb_tilt": lerp(-0.30, -0.95, flinch) + 0.25 * settle_end,
        "bb_squeeze": 0.65 * settle_end,
        "m_o": max(0.0, 0.48 * flinch - 0.25 * flinch_settle),
        "m_arch": lerp(0.20, 0.45, flinch) + 0.10 * settle_end,
        "m_w": 1.32,
    })

    # Noob: hypnotized lean toward the cube with active drift into the final second
    st["noob"]["loc"] = Vector((3.60, -27.65, 11.0))
    st["noob"]["yaw"] = -90.0
    np = st["noob"]["pose"]
    np["hips_drop"] = 0.14 + 0.22 * lean_in + 0.08 * n_settle
    np["chest_lean"] = 6.0 + 4.0 * watch + 15.0 * lean_in + 5.0 * n_settle + 1.0 * br_n
    np["chest_twist"] = 4.0 * lean_in + 3.0 * n_settle
    np["head_nod"] = 24.0 - 10.0 * ss(0.5, 2.8, t) + 9.0 * lean_in + 5.0 * n_settle + 0.8 * br_n
    np["head_turn"] = 2.0 + 7.0 * lean_in + 3.0 * n_settle + 1.2 * math.sin(t * 0.7 + 1.3)
    np["head_tilt"] = 7.0 * lean_in + 3.0 * n_settle
    np["arm_sl"] = {"fwd": 6.0 + 8.0 * lean_in + 2.0 * n_settle + 1.0 * br_n, "out": -6.0}
    np["arm_sr"] = {"fwd": 10.0 + 30.0 * lean_in + 8.0 * n_settle + 1.2 * br_n, "out": 8.0 + 3.0 * lean_in}
    np["leg_sl"] = {"fwd": 4.0 + 8.0 * lean_in}
    np["leg_sr"] = {"fwd": -2.0 - 7.0 * lean_in}
    st["noob"]["face"].update({
        "both_open": 1.0,
        "both_to": lerp(-0.25, -0.45, lean_in),
        "both_ti": lerp(0.08, 0.16, lean_in),
        "both_ps": lerp(1.15, 0.92, lean_in),
        "both_px": 0.12 * lean_in,
        "both_py": -0.12 * lean_in,
        "m_arch": lerp(0.10, 0.25, lean_in),
        "m_o": 0.0,
        "m_w": 1.42,
    })

    # Patch: expressive tilt and roll that continues into frame 5.92
    pa = st["patch"]
    pa["loc"] = Vector((
        2.70 - 0.14 * p_settle,
        -25.35,
        12.48 - 0.10 * p_tilt - 0.10 * p_settle + 0.05 * math.sin(t * 2.8),
    ))
    pa["yaw"] = -108.0 - 14.0 * p_tilt - 4.0 * p_settle + 4.0 * math.sin(t * 1.4)
    pa["pitch"] = 10.0 + 12.0 * ss(1.0, 3.8, t) + 8.0 * p_settle
    pa["roll"] = 2.0 + 20.0 * p_tilt + 10.0 * p_settle + 2.0 * math.sin(t * 1.8)
    pa["eye"].update({
        "open": 1.0,
        "wide": 0.50 * ss(2.8, 3.4, t),
        "sad": lerp(0.15, 0.55, ss(3.0, 5.2, t)),
        "look_x": -0.22,
        "look_y": -0.35,
    })

    # 3/5 ends on plain purple: the light is born out of it, so nothing pops at the cut
    born = ss(0.0, 1.0, t)
    # Mist clears smoothly, bloom controlled so sad face remains crisp
    st["fx"].update({
        "key": 0.28,
        "fog": lerp(0.014, 0.007, ss(0.0, 2.5, t)),
    })
    st["look"].update({
        "bloom": born * lerp(0.28, 0.12, ss(2.5, 4.2, t)),
        "glow": lerp(0.28, 0.12, ss(2.5, 4.2, t)),
        "glow_gain": born,
    })

    # Dedicated soft lamps: focused warm light on head, crisp rim, clear separation
    friends_glow = ss(1.2, 3.5, t)
    st["lamps"] = [
        {"loc": c + Vector((-0.65, -0.55, -0.05)), "to": c, "energy": lerp(38.0, 24.0, ss(2.5, 4.5, t)), "color": "#FFD28A", "size": 0.40},
        {"loc": c + Vector((0.30, -0.20, 0.20)), "to": c, "energy": lerp(45.0, 28.0, ss(2.5, 4.5, t)), "color": "#FF7FE0", "size": 0.55},
        {"loc": Vector((0.5, -28.0, 11.4)), "to": Vector((3.3, -26.8, 12.4)), "energy": 45.0 + 115.0 * friends_glow, "color": "#FFC69E", "size": 1.4},
        {"loc": Vector((5.5, -25.5, 14.5)), "to": Vector((3.3, -26.8, 12.5)), "energy": 260.0, "color": "#8890FF", "size": 1.8},
        {"loc": Vector((0.5, -25.0, 10.5)), "to": Vector((3.2, -26.8, 12.2)), "energy": 60.0, "color": "#C855FF", "size": 1.8},
    ]


def camera(st, t, h):
    ss, lerp = h.ss, h.lerp
    u_rise = ss(0.0, 6.2, t)
    u_tilt = ss(1.3, 2.7, t)
    u_end = ss(4.2, 5.95, t)
    c = h.cube
    loc = Vector((
        lerp(-4.20, -3.40, u_rise),
        lerp(-30.60, -30.00, u_rise),
        lerp(7.65, 9.76, u_rise),
    ))
    yaw_deg = lerp(40.0, 35.0, u_tilt) - 0.8 * u_end
    pitch_deg = lerp(1.2, 13.5, u_tilt) + 1.2 * u_end
    yr = math.radians(yaw_deg)
    pr = math.radians(pitch_deg)
    aim = Vector((math.cos(pr) * math.cos(yr), math.cos(pr) * math.sin(yr), math.sin(pr)))
    y, p, r = h.handheld(t, 0.05)
    c_dist = (c - loc).length
    focus = lerp(c_dist, 5.2, ss(2.5, 4.2, t))
    return {
        "loc": loc,
        "look": loc + aim * 5.0,
        "lens": 32.0,
        "fstop": 4.5,
        "focus": focus,
        "yaw": y,
        "pitch": p,
        "roll": r * 0.35,
    }
