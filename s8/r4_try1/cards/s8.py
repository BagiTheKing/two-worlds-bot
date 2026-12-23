from mathutils import Vector
import math

def stage(st, t, h):
    T = h.T
    s = max(0.0, t - T["s8"])
    R = 6.0 + 8.5 * s + 1.15 * (s ** 2.2)
    st["world"]["R"] = R
    st["world"]["band"] = 5.0 + 0.16 * R
    st["world"]["done"] = s > 10.5

def camera(st, t, h):
    T, lerp = h.T, h.lerp
    c = h.clear_pt
    s = max(0.0, min(1.0, (t - T["s8"]) / (T["s9"] - T["s8"])))
    u = s
    a = math.radians(lerp(230.0, 268.0, u))
    rad = lerp(8.0, 72.0, u)
    height = lerp(2.0, 50.0, u)
    loc = c + Vector((math.cos(a) * rad, math.sin(a) * rad, height))
    tgt = c + Vector((lerp(-0.5, 8.0, u), lerp(6.0, 85.0, u), lerp(1.8, 30.0, u)))
    y, p, r = h.handheld(t, 0.025)
    return {"loc": loc, "look": tgt, "lens": lerp(28.0, 23.0, u), "fstop": 11.0, "yaw": y, "pitch": p, "roll": r}
