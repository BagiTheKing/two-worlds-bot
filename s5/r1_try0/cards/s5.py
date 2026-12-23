from mathutils import Vector
import math

CUTS = [20.95, 22.75]


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    s, p = st["steve"], st["steve"]["pose"]

    # Setup A dive into Setup B scream slide
    dive = ss(20.58, 20.88, t)
    down = ss(T["s5"] + 0.05, T["s5"] + 0.55, t)
    slide = ss(21.0, 22.7, t)
    yell = ss(T["steve_noob"] - 0.12, T["steve_noob"] + 0.12, t) * (1 - ss(T["steve_noob_end"], T["steve_noob_end"] + 0.4, t))
    alarm = ss(20.62, 20.88, t)
    shake = yell * (1.8 * math.sin(t * 23.0) + 1.2 * math.sin(t * 37.0))

    # Steve position & lean
    s["lean"] = lerp(1.0, 90.0, dive)
    s["loc"] = Vector(s["loc"]) + Vector((-0.75 * down - 0.3 * slide, 0, 0))

    # Steve pose
    p["head_nod"] = lerp(0, -28, down) - 6 * yell - 8 * slide + 0.4 * shake
    p["head_turn"] = 4 + shake
    p["head_tilt"] = 4 * math.sin(t * 1.9)
    p["chest_lean"] = -4 * down - 8 * yell - 3 * slide + 1.5 * math.sin(t * 7.0)

    strain = math.sin(t * 5.3) + 0.6 * math.sin(t * 8.7)
    # Reaching arm (viewer's left) foreshortened past the side of the lens
    reach_fwd = lerp(150, 75, down) - 4 * slide + 2.5 * strain
    reach_out = lerp(30, 26, down) + 1.5 * strain
    p["arm_sl"] = {"fwd": reach_fwd, "out": reach_out, "elbow": 0}
    p["arm_sr"] = {"fwd": 74, "out": 40, "elbow": 78}

    # Steve face
    sf = s["face"]
    sf.update({
        "both_open": 1.0,
        "both_h": 1.8,
        "both_ps": lerp(0.35, 0.22, slide),
        "both_py": lerp(0.0, -0.65, slide),
        "m_w": lerp(1.9, 2.7, max(alarm, yell)),
        "m_o": max(0.7 * alarm, 1.7 * yell),
        "m_cy": lerp(1.5, 0.75, max(alarm, yell)),
        "m_arch": 0.3,
        "bb_raise": 1.2,
        "bb_tilt": -1.0,
    })

    # Patch placement: shifted away so he doesn't clutter Steve's head silhouette
    pt = st["patch"]
    pt["by_face"] = 0
    pt["loc"] = Vector((4.6, -24.4, 12.8))
    pt["yaw"] = -70

    face = Vector((2.0, -26.8, 11.2))
    if t < CUTS[1]:
        st["fx"]["key"] = 0.3
        st["fx"]["fog"] = 0.015
        st["lamps"] = [
            {"loc": Vector((0.5, -27.8, 9.8)), "to": face, "energy": 85, "color": "#FFD294", "size": 0.8},
            {"loc": Vector((3.8, -25.5, 13.0)), "to": face, "energy": 220, "color": "#709FFF", "size": 0.9},
            {"loc": Vector((-1.0, -26.0, 9.5)), "to": face, "energy": 90, "color": "#C060FF", "size": 1.2},
        ]
    else:
        # Setup C: Noob falling toward glowing cell
        pt["hide"] = True
        st["fx"]["debris"] = 0.8
        st["fx"]["motes"] = True
        st["fx"]["fog"] = 0.02
        st["fx"]["key"] = 0.25
        st["cube"]["glow"] = 3.5

        # Turn Noob to face up toward Steve & camera
        np = st["noob"]["pose"]
        np["head_nod"] = -35
        np["head_turn"] = -55
        np["arm_sl"] = {"fwd": 45, "out": 22}   # Reaching toward glowing cell
        np["arm_sr"] = {"fwd": 140, "out": 25}  # Reaching back toward Steve
        nf = st["noob"]["face"]
        nf.update({
            "both_open": 1.0,
            "both_ps": 0.35,
            "both_py": 0.5,
            "both_to": -0.35,
            "both_ti": 0.1,
            "m_arch": 0.25,
            "m_o": 0.75,
        })

        # Lighting from the cell below and void
        c_loc = Vector(st["cube"]["loc"])
        st["lamps"] = [
            {"loc": c_loc + Vector((0, 0, -0.3)), "to": Vector((-0.8, -27.9, 4.5)), "energy": 380, "color": "#8CE8FF", "size": 0.5},
            {"loc": Vector((-2.5, -28.5, 2.0)), "to": Vector((-0.8, -27.9, 4.5)), "energy": 180, "color": "#D050FF", "size": 1.0},
            {"loc": Vector((3.5, -25.0, 13.0)), "to": Vector((2.2, -26.2, 11.0)), "energy": 100, "color": "#FFD0A0", "size": 0.8},
        ]


def camera(st, t, h):
    y, p, r = h.handheld(t, 0.08)
    f = h.head("steve")

    # Setup A: Dynamic dive toward camera
    if t < CUTS[0]:
        loc = Vector((0.7, -27.9, 11.7))
        return {"loc": loc, "look": f + Vector((-0.1, 0, -0.05)), "lens": 35, "fstop": 3.2, "yaw": y, "pitch": p}

    # Setup B: Falling away from his scream; reaching arm big at frame side
    if t < CUTS[1]:
        u = (t - CUTS[0]) / (CUTS[1] - CUTS[0])
        d = Vector((-0.80, -0.34, -0.55)).normalized()
        return {"loc": f + d * (1.70 + 0.50 * u), "look": f + Vector((-0.05, 0, -0.05 * u)), "lens": 35, "fstop": 2.8, "yaw": y, "pitch": p}

    # Setup C: Steve's POV looking down at Noob falling toward the glowing cell
    n = h.head("noob")
    c = h.cube
    loc = Vector((2.35, -26.15, 11.45))
    look = n.lerp(c, 0.38)
    focus = (loc - n).length
    return {"loc": loc, "look": look, "lens": 48, "fstop": 2.8, "focus": focus, "yaw": y, "pitch": p}
