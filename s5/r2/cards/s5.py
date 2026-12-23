from mathutils import Vector
import math

CUTS = [20.95, 22.75]


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    s, p = st["steve"], st["steve"]["pose"]
    f = s["face"]

    # Steve's dive and scream
    dive = ss(20.58, 20.95, t)
    slide = ss(20.95, 22.70, t)
    s["lean"] = lerp(s.get("lean", 0.0), 90.0, dive)
    s_x = lerp(3.30, 2.85, dive) - 0.25 * slide
    s["loc"] = Vector((s_x, -26.80, 11.08))

    yell = ss(T["steve_noob"] - 0.12, T["steve_noob"] + 0.12, t) * (1.0 - ss(T["steve_noob_end"], T["steve_noob_end"] + 0.35, t))
    shake = yell * (1.8 * math.sin(t * 24.0) + 1.1 * math.sin(t * 38.0))
    strain = math.sin(t * 5.3) + 0.6 * math.sin(t * 8.7)

    # Tracking the falling Noob with head and eyes
    u_track = ss(20.95, 22.75, t)
    p["head_nod"] = lerp(-10.0, -32.0, dive) - 7.0 * u_track - 5.0 * yell + 0.4 * shake
    p["head_turn"] = 3.5 + shake
    p["head_tilt"] = 3.5 * math.sin(t * 1.9)
    p["chest_lean"] = -4.0 * dive - 8.0 * yell + 1.2 * math.sin(t * 7.0)

    # Left arm (viewer's right) braces on ledge; right arm (viewer's left) reaches down towards camera
    p["arm_sl"] = {"fwd": lerp(140.0, 78.0, dive) + 2.0 * strain, "out": 22.0 + 1.5 * strain, "elbow": 2.0}
    p["arm_sr"] = {"fwd": 65.0, "out": 35.0, "elbow": 75.0}

    alarm = ss(20.65, 20.95, t)
    f.update({
        "both_open": 1.0,
        "both_h": 1.8,
        "both_ps": 0.35,
        "both_py": lerp(-0.05, -0.55, u_track),
        "both_px": lerp(0.0, 0.15, u_track),
        "m_w": lerp(lerp(1.85, 2.2, alarm), 2.7, yell),
        "m_o": lerp(0.3 * alarm, 1.7, yell),
        "m_cy": 1.5 - 0.75 * yell,
        "m_arch": lerp(0.3, 0.1, alarm),
        "bb_raise": 1.2,
        "bb_tilt": -1.0,
    })

    # Patch repositioned away from Steve's head silhouette
    pt = st["patch"]
    pt["by_face"] = 0
    pt["loc"] = Vector((5.2, -23.8, 13.2))
    pt["yaw"] = -70
    if t > CUTS[0]:
        pt["hide"] = True

    # Shot C staging: Noob falling towards glowing cube
    if t >= CUTS[1]:
        u_fall = ss(CUTS[1], 23.8, t)
        # Cube drops ahead with clear separation
        c_z = lerp(1.7, 0.15, u_fall)
        st["cube"]["loc"] = Vector((-1.45, -28.0, c_z))
        st["cube"]["glow"] = 3.2
        st["cube"]["static"] = 0.25

        # Noob oriented so face and chest point toward Steve & camera
        n_z = lerp(4.8, 2.75, u_fall)
        st["noob"]["loc"] = Vector((-0.84, -27.9, n_z))
        st["noob"]["quat"] = h.lie(head=(-0.25, -0.05, 1.0), front=(0.85, 0.35, 0.38))
        nb_p = st["noob"]["pose"]
        nb_p["head_nod"] = -18.0
        nb_p["head_turn"] = 10.0
        nb_p["arm_sl"] = {"fwd": 65.0, "out": 16.0}
        nb_p["arm_sr"] = {"fwd": 65.0, "out": 16.0}
        st["noob"]["face"].update({
            "both_open": 1.0,
            "both_h": 1.7,
            "both_ps": 0.9,
            "m_arch": -0.35,
            "both_to": 0.1,
            "both_ti": -0.1,
        })
        st["fx"]["debris"] = 0.8
        st["fx"]["motes"] = True
        st["fx"]["fog"] = 0.02
    else:
        st["fx"]["debris"] = 0.0
        st["fx"]["motes"] = False
        st["fx"]["fog"] = 0.012

    st["fx"]["key"] = 0.35

    # Lighting setups for each cut
    if t < CUTS[1]:
        s_head = Vector((2.2, -26.8, 11.2))
        st["lamps"] = [
            {"loc": s_head + Vector((-1.5, -1.1, -1.2)), "to": s_head, "energy": 85, "color": "#FFAA66", "size": 0.8},
            {"loc": s_head + Vector((1.8, 1.6, 1.6)), "to": s_head, "energy": 240, "color": "#6699FF", "size": 1.2},
            {"loc": s_head + Vector((1.2, -1.8, 0.6)), "to": s_head, "energy": 110, "color": "#FF88AA", "size": 0.8},
        ]
    else:
        c_pos = Vector(st["cube"]["loc"])
        n_pos = Vector(st["noob"]["loc"])
        st["lamps"] = [
            {"loc": c_pos + Vector((0.0, 0.0, 0.25)), "to": n_pos, "energy": 320, "color": "#FFAAEE", "size": 0.5},
            {"loc": n_pos + Vector((2.0, 1.5, 2.0)), "to": n_pos, "energy": 140, "color": "#7FA8FF", "size": 1.0},
        ]


def camera(st, t, h):
    y, p, r = h.handheld(t, 0.08)
    f = h.head("steve")

    # A: The dive towards camera
    if t < CUTS[0]:
        u_a = h.ss(20.58, CUTS[0], t)
        cam_loc = Vector((0.85, -28.05, 11.65)) + Vector((-0.2 * u_a, 0, 0))
        return {"loc": cam_loc, "look": f + Vector((0.0, 0.0, 0.05)), "lens": 38, "fstop": 3.5, "yaw": y, "pitch": p}

    # B: From below the edge, falling away from Steve's scream
    if t < CUTS[1]:
        u_b = (t - CUTS[0]) / (CUTS[1] - CUTS[0])
        d = Vector((-0.80, -0.36, -0.52)).normalized()
        cam_loc = f + d * (1.72 + 0.48 * u_b)
        return {"loc": cam_loc, "look": f + Vector((-0.04, 0.0, 0.0)), "lens": 35, "fstop": 2.8, "yaw": y, "pitch": p}

    # C: Steve's POV looking down at Noob falling toward glowing cell
    n_pos = Vector(st["noob"]["loc"]) + Vector((0, 0, 0.9))
    c_pos = Vector(st["cube"]["loc"])
    cam_loc = Vector((2.65, -26.15, 11.75))
    look_target = n_pos.lerp(c_pos, 0.38)
    return {"loc": cam_loc, "look": look_target, "lens": 50, "fstop": 2.8, "focus": (n_pos - cam_loc).length, "yaw": y, "pitch": p}
