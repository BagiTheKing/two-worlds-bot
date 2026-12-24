from mathutils import Vector
import math

CUTS = []



def body(t, h):
    """his turn through the air: tall on the push, then opening out, chest to the drop, slowly tipping forward."""
    ss = h.ss
    a = ss(h.T["push"], h.T["push"] + 0.5, t)
    b = ss(h.T["push"] + 0.5, h.T["s5"], t)
    q0 = h.lie((-0.25, 0, 0.97), (-1, 0, -0.2))
    q1 = h.lie((-0.55, -0.05, 0.83), (-0.83, -0.25, -0.5))
    q2 = h.lie((-0.88, -0.22, 0.34), (-0.36, -0.42, -0.88))
    return q0.slerp(q1, a).slerp(q2, b)


def stage0(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    n, p = st["noob"], st["noob"]["pose"]
    to = ss(T["s4"] + 0.02, T["s4"] + 0.3, t) * (1 - ss(T["s4"] + 0.82, T["s4"] + 1.02, t))
    if t < T["push"]:
        nod = math.sin(math.pi * ss(T["s4"] + 0.32, T["s4"] + 0.72, t))
        c = ss(T["push"] - 0.24, T["push"] - 0.04, t)
        go = ss(T["push"] - 0.05, T["push"], t)
        n["yaw"] = -90 - 16 * to
        p.clear()
        p.update({"head_turn": -40 * to, "head_nod": 4 + 17 * nod - 10 * c, "chest_lean": 4 + 28 * c, "hips_drop": 0.08 + 0.95 * c * (1 - go),
                  "arm_sl": {"fwd": 5 - 50 * c, "out": lerp(9, -4, c)}, "arm_sr": {"fwd": 5 - 50 * c, "out": 12},
                  "leg_sl": {"fwd": 4 + 30 * c}, "leg_sr": {"fwd": -2 + 28 * c}})
        n["face"].update({"both_px": -1.0 * to * (1 - ss(T["s4"] + 0.3, T["s4"] + 0.5, t)), "m_arch": -0.38, "both_to": -0.15 * to})
    else:
        tt = t - T["push"]
        q = body(t, h)
        feet = h.path(t)
        c0 = feet + Vector((0.0, 0, 1.0))
        n["quat"] = q
        n["loc"] = h.feet_for(c0, q, 1.0).lerp(feet, 1 - ss(0, 0.35, tt))
        up = ss(0, 0.28, tt)
        op = ss(0.35, 1.3, tt)
        fl = math.sin(t * 2.3)
        kick = ss(0.7, 1.5, tt)                        # the arms and legs swim: he falls, he is not parked
        sw = math.sin(tt * 4.6)
        p.clear()
        p.update({"head_nod": lerp(-6, 6, op), "chest_lean": lerp(16, -8, up) + 6 * op,
                  "arm_sl": {"fwd": lerp(lerp(-45, 128, up), 62, op) + 5 * fl + 20 * kick * sw, "out": lerp(12, 58, op)},
                  "arm_sr": {"fwd": lerp(lerp(-45, 118, up), 50, op) - 5 * fl - 20 * kick * sw, "out": lerp(12, 64, op)},
                  "leg_sl": {"fwd": lerp(lerp(34, -28, up), -38, op) + 4 * fl - 5 * kick * sw, "out": 6}, "leg_sr": {"fwd": lerp(lerp(6, -8, up), -48, op) - 4 * fl + 5 * kick * sw, "out": 6}})
        n["face"].update({"m_arch": -0.36, "both_ps": 0.9, "both_h": 1.75})
    s, sp = st["steve"], st["steve"]["pose"]
    see = ss(T["push"] + 0.12, T["push"] + 0.5, t)
    s["yaw"] = -90 + 8 * (1 - see) - 4 * see
    duck = ss(T["push"] - 0.4, T["push"] - 0.1, t) * (1 - see)
    s["loc"] = h.POS["S"] + Vector((0.02 - 0.22 * see, 0.02 + 0.24 * duck, 0))
    sp.clear()
    sp.update({"root_yaw": 0, "hips_drop": 0.08, "chest_lean": 6 + 14 * see + math.sin(t * 6), "chest_twist": 4 * (1 - see), "head_turn": 46 * (1 - see) + 4 * see, "head_nod": 4 * see,
               "arm_sr": {"fwd": lerp(12, 62, see), "out": lerp(2, 30, see), "elbow": lerp(20, 8, see)},
               "arm_sl": {"fwd": lerp(20, 60, see), "out": 18, "elbow": 40},
               "foot_sl": {"x": -0.1, "y": 0.14}, "foot_sr": {"x": 0.12, "y": -0.14, "yaw": 10}})
    s["face"].update({"bb_raise": 1.2, "bb_tilt": -1.0, "both_ps": 0.4, "m_o": 0.25 + 0.4 * see, "m_arch": 0.4})
    pt = st["patch"]
    fly = ss(T["push"] + 0.15, T["push"] + 0.7, t)           # Patch shoots up over Steve's head to see
    pt["loc"] = Vector((3.9, -25.5, 12.7)).lerp(Vector((3.35, -26.2, 13.55)), fly) + Vector((0, 0, 0.05 * math.sin(t * 3)))
    pt["yaw"] = -90 - 25 * fly
    pt["eye"].update({"open": 1.0, "wide": fly})
    st["fx"]["key"] = 0.45
    c = Vector((3.4, -27.4, 12.6)).lerp(h.path(t) + Vector((0, 0, 1.4)), ss(T["push"], T["push"] + 0.6, t))
    st["lamps"] = [{"loc": c + Vector((-1.9, -1.1, -1.2)), "to": c, "energy": 95, "color": "#FFD9A0", "size": 1.0},
                   {"loc": c + Vector((1.6, 1.4, 1.9)), "to": c, "energy": 230, "color": "#8FA8FF", "size": 1.2}]



def stage(st, t, h):
    stage0(st, t, h)
    s, sp = st["steve"], st["steve"]["pose"]
    n, p = st["noob"], st["noob"]["pose"]
    pt = st["patch"]
    fear = {"both_ps": 0.5, "both_to": -0.25, "both_ti": 0.25, "both_tm": 0.12, "both_px": 0.0, "both_h": 1.8, "bb_raise": 1.6, "bb_tilt": -1.0, "bb_arch": 0.5, "m_o": 1.0, "m_w": 1.5, "m_arch": 0.45}
    will = {"both_to": 0.05, "both_ti": -0.85 if t < 18.2 else -1.2, "both_tm": -0.40, "both_ps": 1.0, "both_h": 1.6, "both_px": 0.0, "m_arch": 0.18, "m_o": 0.0 if t < 18.2 else 0.3, "m_w": 1.5}
    if t < h.T["push"]:                                     # far: both see it coming
        sp.update({"chest_lean": -16, "head_turn": 4, "head_nod": -4, "head_tilt": -6, "chest_twist": 0,
                   "arm_sr": {"fwd": 96, "out": 24, "elbow": 40}, "arm_sl": {"fwd": 104, "out": 12, "elbow": 62}, "leg_sr": {"fwd": -18}})
        s["yaw"] = -92
        n["yaw"] = -92
        p.clear(); p.update({"hips_drop": 0.30, "chest_lean": 20, "head_nod": -14, "arm_sl": {"fwd": -26, "out": 18}, "arm_sr": {"fwd": 34, "out": 14}, "leg_sl": {"fwd": 26}, "leg_sr": {"fwd": -28}})
        pt["loc"] = Vector((3.7, -25.2, 13.2))
    else:                                                   # near: he has jumped, both hands coming for the lens
        a = 106
        p.update({"head_nod": -16, "head_turn": 2, "chest_twist": -22, "arm_sl": {"fwd": a, "out": 2}, "arm_sr": {"fwd": a, "out": 2}, "chest_lean": 4})
        sp.update({"arm_sr": {"fwd": 88, "out": 8, "elbow": 5}, "chest_lean": 16, "head_nod": -18, "head_turn": 0})
        s["loc"] = h.POS["S"] + Vector((-0.35, 0.34, 0))
        pt["loc"] = Vector((4.4, -25.1, 13.9))
    s["face"].update(fear); n["face"].update(will)
    st["cube"]["loc"] = Vector((-60, -80, -40))
    st["fx"].update({"key": 0.42, "fog": 0.005, "debris": 0.0 if t < h.T["push"] else 0.5, "motes": True})
    if t < h.T["push"]:
        e = Vector((3.4, -27.2, 12.4))
        st["lamps"] = [{"loc": Vector((-13.0, -28.0, 14.5)), "to": e, "energy": 5200, "color": "#FF4FE0", "size": 1.6},   # the blast behind us
                       {"loc": e + Vector((-3.0, -1.5, 0.6)), "to": e, "energy": 260, "color": "#FFC9F4", "size": 1.2},
                       {"loc": e + Vector((2.4, 1.4, 3.0)), "to": e, "energy": 260, "color": "#8FA8FF", "size": 1.4}]
    else:
        c = h.path(t) + Vector((0, 0, 1.6))
        st["lamps"] = [{"loc": c + Vector((-2.0, 0.4, -0.5)), "to": c, "energy": 80, "color": "#FFE3B8", "size": 0.8},      # our own light on him
                       {"loc": c + Vector((-2.4, 1.6, 0.8)), "to": c, "energy": 90, "color": "#FF7FE6", "size": 1.0},
                       {"loc": c + Vector((2.6, 1.0, 1.4)), "to": c, "energy": 150, "color": "#8FA8FF", "size": 1.4}]


def camera(st, t, h):
    n = h.head("noob")
    if t < h.T["push"]:
        loc = Vector((-9.6, -29.6, 14.0)); look = Vector((3.2, -27.0, 11.7))
        return {"loc": loc, "look": look, "lens": 27, "fstop": 8.0, "focus": (look - loc).length, "roll": 14.0}
    loc = n + Vector((-1.75, 0.60, -0.02))
    return {"loc": loc, "look": n + Vector((0, 0.36, -0.06)), "lens": 19, "fstop": 5.6, "focus": 1.7, "roll": -8.0}
