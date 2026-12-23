from mathutils import Vector
import math


def stage(st, t, h):
    T, ss = h.T, h.ss
    s = max(0.0, t - T["s8"])
    # the ring keeps pace with the camera for 8 s: slow at first (each tree seen rising), then out to the hills
    R = 5.0 + 5.0 * s + 1.15 * s ** 2.35
    st["world"]["R"] = R
    st["world"]["band"] = 5.0 + 0.16 * R
    st["world"]["done"] = s > 10.6


def camera(st, t, h):
    T, ss, lerp = h.T, h.ss, h.lerp
    c = h.clear_pt
    s = (t - T["s8"]) / (T["s9"] - T["s8"])
    k = ss(0, 1, s)
    a = math.radians(lerp(236, 262, k))
    rad = lerp(9.0, 58.0, k ** 1.25)
    loc = c + Vector((math.cos(a) * rad, math.sin(a) * rad, lerp(2.6, 40.0, k ** 1.35)))
    tgt = c + Vector((lerp(0, 6, k), lerp(4, 70, k), lerp(1.8, 25.0, k)))
    y, p, r = h.handheld(t, 0.03)
    return {"loc": loc, "look": tgt, "lens": lerp(28, 24, k), "fstop": 11, "yaw": y, "pitch": p}
