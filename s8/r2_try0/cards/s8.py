from mathutils import Vector
import math


def stage(st, t, h):
    T = h.T
    s = max(0.0, t - T["s8"])
    R = 5.0 + 5.0 * s + 1.15 * (s ** 2.35)
    st["world"]["R"] = R
    st["world"]["band"] = 5.0 + 0.16 * R
    st["world"]["done"] = s > 10.6


def camera(st, t, h):
    T, lerp = h.T, h.lerp
    c = h.clear_pt
    s = max(0.0, min(1.0, (t - T["s8"]) / (T["s9"] - T["s8"])))
    u = s ** 0.92
    a = math.radians(lerp(228.0, 264.0, u))
    rad = lerp(10.0, 68.0, u)
    height = lerp(2.2, 46.0, u ** 1.1)
    loc = c + Vector((math.cos(a) * rad, math.sin(a) * rad, height))
    tgt = c + Vector((lerp(-0.5, 6.5, u), lerp(8.0, 75.0, u), lerp(2.2, 27.0, u)))
    y, p, r = h.handheld(t, 0.025)
    return {"loc": loc, "look": tgt, "lens": lerp(28.0, 23.5, u), "fstop": 11.0, "yaw": y, "pitch": p, "roll": r}
