from mathutils import Vector
import math

CUTS = [20.95, 22.75]

def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    s, p = st["steve"], st["steve"]["pose"]
    
    dive = ss(20.58, 20.95, t)
    scream = ss(20.95, 22.75, t)
    
    slide = lerp(0.0, 0.85, dive) + 0.15 * scream
    s["loc"] = Vector((3.3 - 1.1 * slide, -26.72, 11.0))
    s["lean"] = lerp(0.0, 85.0, dive)
    
    shake = scream * (1.5 * math.sin(t * 24.0) + 0.8 * math.sin(t * 38.0))
    
    p["head_nod"] = lerp(-15.0, -38.0, scream) + shake
    p["head_turn"] = 2.0 + shake
    p["head_tilt"] = 4.0 * math.sin(t * 2.0)
    p["chest_lean"] = lerp(-5.0, -15.0, scream)
    
    strain = math.sin(t * 6.0)
    p["arm_sl"] = {"fwd": lerp(120.0, 82.0, dive) + 3.0 * strain, "out": 18.0 + strain, "elbow": 6}
    p["arm_sr"] = {"fwd": 45.0, "out": 35.0, "elbow": 65}
    
    f = s["face"]
    yell_mouth = ss(20.8, 21.05, t)
    f.update({
        "both_open": 1.0,
        "both_h": 1.8,
        "both_ps": 0.35,
        "both_py": lerp(0.0, -0.5, scream),
        "m_w": lerp(1.9, 2.7, yell_mouth),
        "m_o": lerp(0.0, 1.7, yell_mouth),
        "m_cy": lerp(1.5, 0.75, yell_mouth),
        "m_arch": 0.3,
        "bb_raise": 1.2,
        "bb_tilt": -1.0
    })
    
    pt = st["patch"]
    pt["by_face"] = 0
    pt["loc"] = Vector((4.1, -25.4, 12.4)) + Vector((0, 0, 0.05 * math.sin(t * 3)))
    pt["yaw"] = -70
    
    if t >= CUTS[1]:
        st["patch"]["hide"] = True
        n_pose = st["noob"]["pose"]
        n_pose["head_nod"] = -45.0
        n_pose["arm_sl"] = {"fwd": 140.0, "out": 25.0}
        n_pose["arm_sr"] = {"fwd": 140.0, "out": 25.0}
        st["noob"]["face"].update({
            "both_open": 1.0,
            "both_ps": 0.85,
            "both_py": 0.3,
            "m_arch": 0.25,
            "m_o": 1.1,
            "m_w": 1.8
        })
        st["fx"]["debris"] = 0.65
        st["fx"]["motes"] = True
        st["cube"]["glow"] = 2.5
    else:
        st["fx"]["debris"] = 0.0

    if t < CUTS[1]:
        st["fx"]["key"] = 0.35
        face_pos = Vector((2.2, -26.8, 11.1))
        st["lamps"] = [
            {"loc": face_pos + Vector((-1.5, -1.2, -1.2)), "to": face_pos, "energy": 80, "color": "#FFD9A0", "size": 0.8},
            {"loc": face_pos + Vector((1.5, 1.5, 1.5)), "to": face_pos, "energy": 180, "color": "#7FA8FF", "size": 1.0}
        ]
    else:
        st["fx"]["key"] = 0.25
        c_loc = st["cube"]["loc"] if isinstance(st["cube"]["loc"], Vector) else Vector(st["cube"]["loc"])
        st["lamps"] = [
            {"loc": c_loc + Vector((0.4, 0.4, -0.4)), "to": c_loc + Vector((0, 0, 3.0)), "energy": 350, "color": "#FF44FF", "size": 1.2},
            {"loc": Vector((-1.0, -26.0, 7.0)), "to": Vector((-0.8, -27.9, 4.0)), "energy": 150, "color": "#FFB060", "size": 1.0}
        ]

def camera(st, t, h):
    y, p, r = h.handheld(t, 0.08)
    f = h.head("steve")
    
    if t < CUTS[0]:
        return {"loc": Vector((0.3, -28.3, 12.0)), "look": f + Vector((0, 0, -0.1)), "lens": 35, "fstop": 4.0, "yaw": y, "pitch": p}
    
    if t < CUTS[1]:
        u = (t - CUTS[0]) / (CUTS[1] - CUTS[0])
        d = Vector((-0.78, -0.32, -0.52)).normalized()
        cam_loc = f + d * (1.65 + 0.35 * u)
        return {"loc": cam_loc, "look": f + Vector((-0.05, 0.0, -0.05)), "lens": 36, "fstop": 2.8, "yaw": y, "pitch": p}
        
    n_head = h.head("noob")
    cube_pos = h.cube
    target = n_head.lerp(cube_pos, 0.35)
    cam_loc = Vector((1.75, -26.6, 11.15))
    dist = (cam_loc - n_head).length
    return {
        "loc": cam_loc,
        "look": target,
        "lens": 52,
        "fstop": 3.2,
        "focus": dist,
        "yaw": y,
        "pitch": p
    }
