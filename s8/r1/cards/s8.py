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
    T, ss, lerp = h.T, h.ss, h.lerp
    c = h.clear_pt
    s = max(0.0, min(1.0, (t - T["s8"]) / (T["s9"] - T["s8"])))
    k = ss(0.0, 0.25, s) * (s ** 0.88)
    a = math.radians(lerp(232.0, 264.0, k))
    rad = lerp(9.5, 62.0, k ** 1.15)
    loc = c + Vector((math.cos(a) * rad, math.sin(a) * rad, lerp(2.8, 44.0, k ** 1.2)))
    tgt = c + Vector((lerp(-1.5, 6.0, k), lerp(6.0, 72.0, k), lerp(2.5, 26.0, k)))
    y, p, r = h.handheld(t, 0.03)
    return {"loc": loc, "look": tgt, "lens": lerp(28.0, 24.0, k), "fstop": 11.0, "yaw": y, "pitch": p, "roll": r}
