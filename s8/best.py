from mathutils import Vector
import math

def stage(st, t, h):
    T = h.T
    s = max(0.0, t - T["s8"])
    R = 8.0 + 7.5 * s + 1.1 * (s ** 2.3)
    st["world"]["R"] = R
    st["world"]["band"] = 5.0 + 0.16 * R
    st["world"]["done"] = s > 10.5

def camera(st, t, h):
    T, lerp = h.T, h.lerp
    c = h.clear_pt
    s = max(0.0, min(1.0, (t - T["s8"]) / (T["s9"] - T["s8"])))
    u = s ** 0.92
    a = math.radians(lerp(234.0, 265.0, u))
    rad = lerp(10.0, 68.0, u ** 1.1)
    height = lerp(2.5, 48.0, u ** 1.15)
    loc = c + Vector((math.cos(a) * rad, math.sin(a) * rad, height))
    tgt = c + Vector((lerp(-1.0, 7.0, u), lerp(5.0, 78.0, u), lerp(2.0, 28.0, u)))
    y, p, r = h.handheld(t, 0.025)
    return {"loc": loc, "look": tgt, "lens": lerp(28.0, 23.5, u), "fstop": 11.0, "yaw": y, "pitch": p, "roll": r}
