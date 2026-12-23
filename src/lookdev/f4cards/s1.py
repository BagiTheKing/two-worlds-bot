from mathutils import Vector
import math


def stage(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    r = ss(0.0, 5.2, t)
    c = Vector((-1.75, -28.75, lerp(8.0, 10.1, r) + 0.05 * math.sin(t * 1.4)))
    cu = st["cube"]
    cu["loc"] = c
    cu["head_quat"] = h.lie((0.04 * math.sin(t), 0.06 * math.sin(t * 0.8), 1), (-0.9 + 0.2 * math.sin(t * 0.5), -0.55, 0.05))
    cu["glow"] = 3.0
    cu["static"] = 0.9 * (1 - ss(1.8, 3.0, t))
    st["steve"]["loc"] = Vector(st["steve"]["loc"]) + Vector((0, 0.24, 0))
    for w, k in (("steve", 0.0), ("noob", 1.3)):
        p = st[w]["pose"]
        lean = ss(1.0, 2.6, t)
        p["head_turn"] = (14 if w == "steve" else 2) + 2 * math.sin(t * 0.7 + k)
        p["head_nod"] = 26 - 14 * r + (-7 * math.sin(math.pi * ss(3.0, 3.7, t)) if w == "steve" else 4 * ss(3.6, 5.0, t))
        p["chest_lean"] = 5 + 9 * lean - 5 * r + (-15 * ss(3.0, 3.3, t) + 6 * ss(3.6, 4.6, t) if w == "steve" else 9 * ss(3.6, 5.2, t)) + 1.3 * math.sin(t * 1.9 + k)
    st["noob"]["face"].update({"both_to": -0.3, "both_ti": 0.1, "m_arch": 0.12})
    st["patch"]["loc"] = Vector((2.75, -25.85, 12.45 + 0.05 * math.sin(t * 3)))
    st["patch"]["yaw"] = -108
    st["patch"]["pitch"] = 12
    st["fx"].update({"key": 0.45, "fog": lerp(0.05, 0.009, ss(0, 3.2, t))})
    g = Vector((3.3, -27.2, 12.5))
    beat = 1 + 0.35 * math.sin(t * 4.0)
    st["lamps"] = [{"loc": c + Vector((-0.75, -0.62, 0.12)), "to": c, "energy": 13 * beat, "color": "#FFE2A8", "size": 0.35},
                   {"loc": g + Vector((-2.2, -0.9, -1.0)), "to": g, "energy": 150 * r + 10, "color": "#FFD9A0", "size": 1.2},
                   {"loc": g + Vector((2.0, 1.2, 1.9)), "to": g, "energy": 260, "color": "#7FA8FF", "size": 1.6}]


def camera(st, t, h):
    u = h.ss(0.0, 6.0, t)
    c = h.cube
    y, p, r = h.handheld(t, 0.07)
    loc = Vector((-4.15, -30.55, 0)) + Vector((0.25 * u, 0.25 * u, h.lerp(8.0, 9.75, h.ss(0, 5.4, t))))
    trio = Vector((3.3, -27.0, 12.55))
    tgt = c.lerp(loc + (trio - loc).normalized() * (c - loc).length, h.lerp(0.15, 0.55, h.ss(1.0, 4.4, t)))
    return {"loc": loc, "look": tgt, "lens": 32, "fstop": 5.6, "focus": h.lerp((c - loc).length, (c - loc).length * 1.5, h.ss(3.2, 4.8, t)), "yaw": y, "pitch": p}
