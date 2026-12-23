from mathutils import Vector
import math


def stage(st, t, h):
    ss, lerp = h.ss, h.lerp
    u_rise = ss(0.0, 6.2, t)
    u_rev = ss(1.55, 4.1, t)
    u_end = ss(4.0, 6.0, t)

    cam_loc = Vector((
        lerp(-4.25, -3.45, u_rise),
        lerp(-30.65, -30.10, u_rise),
        lerp(7.70, 9.72, u_rise),
    ))

    # Cube floats smoothly upward with continuous rise through 5.9 s
    c = Vector((
        lerp(-1.75, -1.51, u_rise),
        lerp(-28.40, -27.82, u_rise),
        lerp(8.00, 10.07, u_rise) + 0.02 * math.sin(t * 1.8),
    ))
    cu = st["cube"]
    cu["loc"] = c
    cu["held"] = 0.0
    cu["shut"] = 0.0
    to_cam = (cam_loc - c).normalized()
    look_dir = (to_cam + Vector((0.05 * math.sin(t * 0.7), 0.0, 0.03 * math.sin(t * 0.9)))).normalized()
    cu["head_quat"] = h.lie((0.05 * math.sin(t * 0.9), 0.06 * math.sin(t * 0.7), 1.0), look_dir)
    cu["quat"] = h.lie((0.03 * math.sin(t * 0.9), 0.03 * math.cos(t * 0.7), 1.0), Vector((-0.82, -0.57, 0.0)).normalized())
    cu["glow"] = 3.8 + 0.4 * math.sin(t * 2.2)
    cu["static"] = lerp(0.32, 0.16, ss(0.8, 3.2, t))

    # Acting curves
    br_s = math.sin(t * 2.1)
    br_n = math.sin(t * 1.8 + 1.2)
    watch = ss(1.0, 2.7, t)
    flinch = ss(3.05, 3.38, t)
    s_settle = ss(3.65, 5.45, t)
    recoil = flinch - 0.30 * s_settle
    lean_in = ss(3.2, 5.2, t)
    p_tilt = ss(2.6, 3.9, t)
    p_settle = ss(4.6, 5.7, t)

    # Steve: spaced cleanly from Noob, recoils back on recognizing the face (~3.2 s)
    st["steve"]["loc"] = Vector((3.30 + 0.20 * recoil, -26.38, 11.0))
    st["steve"]["yaw"] = -90.0
    sp = st["steve"]["pose"]
    sp["chest_lean"] = 10.0 + 6.0 * watch - 21.0 * flinch + 6.0 * s_settle + 1.2 * br_s
    sp["chest_twist"] = -4.5 * flinch + 2.0 * s_settle
    sp["head_nod"] = 26.0 - 12.0 * ss(0.5, 3.0, t) - 6.0 * flinch + 2.5 * s_settle + 0.8 * br_s
    sp["head_turn"] = 17.5 + 6.5 * flinch - 1.5 * s_settle + 1.8 * math.sin(t * 0.8)
    sp["head_tilt"] = -5.5 * flinch + 2.0 * s_settle
    sp["arm_sl"] = {
        "fwd": 11.0 + 3.0 * watch + 38.0 * flinch - 10.0 * s_settle + 1.5 * br_s,
        "out": 4.0 + 8.0 * flinch - 2.0 * s_settle,
        "elbow": 18.0 + 66.0 * flinch - 14.0 * s_settle,
    }
    sp["arm_sr"] = {
        "fwd": 10.0 + 3.0 * watch + 34.0 * flinch - 8.0 * s_settle + 1.2 * br_s,
        "out": 2.0 + 1.5 * flinch,
        "elbow": 16.0 + 60.0 * flinch - 12.0 * s_settle,
    }
    st["steve"]["face"].update({
        "both_open": 1.0,
        "both_ps": lerp(0.72, 0.36, flinch) + 0.08 * s_settle,
        "bb_raise": lerp(0.55, 1.25, flinch) - 0.15 * s_settle,
        "bb_tilt": lerp(-0.35, -0.95, flinch),
        "m_o": max(0.0, 0.45 * flinch - 0.22 * s_settle),
        "m_arch": lerp(0.20, 0.48, flinch),
        "m_w": 1.32,
    })

    # Noob: moved inward (+y) clear of the right fence post, leans slowly closer (3.5-5.0 s)
    st["noob"]["loc"] = Vector((3.58, -27.58, 11.0))
    st["noob"]["yaw"] = -90.0
    np = st["noob"]["pose"]
    np["hips_drop"] = 0.15 + 0.28 * lean_in
    np["chest_lean"] = 6.0 + 4.0 * watch + 18.0 * lean_in + 1.1 * br_n
    np["chest_twist"] = 5.0 * lean_in
    np["head_nod"] = 24.0 - 10.0 * ss(0.5, 3.0, t) + 10.0 * lean_in + 0.8 * br_n
    np["head_turn"] = 3.0 + 9.0 * lean_in + 1.5 * math.sin(t * 0.7 + 1.3)
    np["head_tilt"] = 8.0 * lean_in
    np["arm_sl"] = {"fwd": 8.0 + 26.0 * lean_in + 1.2 * br_n, "out": 1.0}
    np["arm_sr"] = {"fwd": 10.0 + 30.0 * lean_in + 1.2 * br_n, "out": 8.0 + 4.0 * lean_in}
    np["leg_sl"] = {"fwd": 4.0 + 10.0 * lean_in}
    np["leg_sr"] = {"fwd": -2.0 - 8.0 * lean_in}
    st["noob"]["face"].update({
        "both_open": 1.0,
        "both_to": lerp(-0.25, -0.45, lean_in),
        "both_ti": lerp(0.08, 0.15, lean_in),
        "both_ps": lerp(1.15, 0.95, lean_in),
        "both_px": 0.14 * lean_in,
        "both_py": -0.10 * lean_in,
        "m_arch": lerp(0.10, 0.22, lean_in),
        "m_o": 0.0,
        "m_w": 1.42,
    })

    # Patch: floats closer and tilts curiously
    pa = st["patch"]
    pa["loc"] = Vector((2.75, -25.72, 12.50 - 0.12 * p_tilt + 0.06 * math.sin(t * 2.8)))
    pa["yaw"] = -108.0 - 16.0 * p_tilt + 3.5 * math.sin(t * 1.4)
    pa["pitch"] = 10.0 + 13.0 * ss(1.0, 4.5, t)
    pa["roll"] = 2.0 + 22.0 * p_tilt - 6.0 * p_settle + 2.2 * math.sin(t * 1.8)
    pa["eye"].update({
        "open": 1.0,
        "wide": 0.55 * ss(2.9, 3.5, t),
        "sad": lerp(0.15, 0.45, ss(3.0, 5.0, t)),
        "look_x": -0.22,
        "look_y": -0.32,
    })

    # Dusk mist clears smoothly so cube reads at 0.4 s and friends stay rich in twilight
    st["fx"].update({
        "key": 0.28,
        "fog": lerp(0.022, 0.009, ss(0.4, 2.8, t)),
    })
    st["look"].update({"bloom": 0.35, "glow": 0.35})

    # Motivated purple dusk + warm glowing cube lighting rig (5 soft lamps)
    friends_glow = ss(1.0, 4.2, t)
    st["lamps"] = [
        {"loc": c + Vector((-0.75, -0.65, -0.15)), "to": c, "energy": 55.0 + 18.0 * u_rise, "color": "#FFCC70", "size": 0.45},
        {"loc": c + Vector((0.35, -0.20, 0.25)), "to": Vector((2.6, -27.2, 11.4)), "energy": 115.0 + 65.0 * u_rise, "color": "#FF90C8", "size": 0.7},
        {"loc": Vector((0.6, -28.2, 11.3)), "to": Vector((3.2, -26.8, 12.4)), "energy": 55.0 + 115.0 * friends_glow, "color": "#FFC49A", "size": 1.3},
        {"loc": Vector((5.4, -25.8, 14.5)), "to": Vector((3.2, -26.9, 12.5)), "energy": 280.0, "color": "#8A8CFF", "size": 1.6},
        {"loc": Vector((0.8, -25.2, 10.6)), "to": Vector((3.1, -26.8, 12.2)), "energy": 90.0, "color": "#D060FF", "size": 1.8},
    ]


def camera(st, t, h):
    ss, lerp = h.ss, h.lerp
    u_rise = ss(0.0, 6.2, t)
    u_rev = ss(1.55, 4.1, t)
    u_end = ss(4.0, 6.0, t)
    c = h.cube
    loc = Vector((
        lerp(-4.25, -3.45, u_rise),
        lerp(-30.65, -30.10, u_rise),
        lerp(7.70, 9.72, u_rise),
    ))
    yaw_deg = lerp(40.0, 35.0, u_rev) - 0.5 * u_end
    pitch_deg = lerp(0.5, 13.2, u_rev) + 0.5 * u_end
    yr = math.radians(yaw_deg)
    pr = math.radians(pitch_deg)
    aim = Vector((math.cos(pr) * math.cos(yr), math.cos(pr) * math.sin(yr), math.sin(pr)))
    y, p, r = h.handheld(t, 0.06)
    c_dist = (c - loc).length
    focus = lerp(c_dist, 5.4, ss(2.8, 4.8, t))
    return {
        "loc": loc,
        "look": loc + aim * 5.0,
        "lens": 32.0,
        "fstop": 4.5,
        "focus": focus,
        "yaw": y,
        "pitch": p,
        "roll": r * 0.4,
    }
