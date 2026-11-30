"""The seam between the movie's FINALE 2/5 and 3/5 (the creator's continuity lock, 2026-11-30): 2/5's last shot
re-staged so Steve is off his back before 3/5 opens. It is src/lookdev/movie_finale2.py unchanged except for the
end of P6's landing (`_p6_land`), from "HE'S LITERALLY COMING TO DELETE US." on:

  - Steve pushes himself up off his elbow (a knee under him, a forward lean through the rise) and stands on the
    stub's planks facing Null across the chasm, his arms down (the shoving arm comes down), the smirk upright;
  - the Noob gets off his knees and scurries round behind him, crouched, to his other side (his left: screen right
    as they face Null), where 3/5 finds him; 3/5's layout (src/lookdev/movie_finale3.py POS) is where they end.

Rendered by range over 2/5's preview run (`reuse_run_id` + `new_range`) to its own preview branch
(`movie_id=movie_finale2_seam`): 2/5's branch and files are untouched.

    python src/lookdev/movie_finale3_seam.py TIMELINE VOICE TEX ASSETS OUT [--shard k/n] [--res 1080] [--times ...]
"""
import math
import os
import sys

import bpy                                                       # noqa: F401  (mathutils comes with it)
from mathutils import Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import movie_finale2 as F2                                       # noqa: E402
from ep10_entrance import lerp, ss                               # noqa: E402

# 3/5's opening layout (movie_finale3.POS)
END_S = Vector((3.75, -26.7, 11.0))
END_N = Vector((4.05, -27.75, 11.0))
_orig_land = F2._p6_land


def _bez(a, b, c, u):
    return (1 - u) ** 2 * a + 2 * (1 - u) * u * b + u * u * c


def _land(E, t, tau):
    _orig_land(E, t, tau)
    import ep10_p6_fall as P6
    from pose import pose
    from noob import pose_noob
    from ep09_new import flat, unflat
    import json
    T = P6.T
    dl = T["steve_delete"]
    if t < dl + 0.1 or tau < P6.W["land"]:
        return
    S, N = E.S, E.N
    lib = json.load(open(os.path.join(HERE, "poses_lib.json")))
    # ---- Steve: up off his elbow onto his feet (dl+0.1 -> dl+1.35), stepping a little right onto the stub
    u = ss(dl + 0.1, dl + 1.35, t)
    k = math.sin(math.pi * u)                              # the effort in the middle of the rise
    sp = flat(lib["idle (Benly 2.2)"])
    pz = {"chest_lean": lerp(-10, 2, u) + 22 * k, "head_nod": lerp(16, 4, u) - 6 * k, "hips_drop": 0.5 * k,
          "arm_sr": {"fwd": lerp(-55, 6, u), "out": lerp(32, 10, u), "elbow": lerp(95, 12, u)},
          "arm_sl": {"fwd": lerp(25, 6, u) + 25 * k, "out": lerp(22, 10, u), "elbow": lerp(40, 12, u)},
          "foot_sl": {"y": lerp(-0.55, 0.0, u) + 0.25 * k, "z": lerp(0.25, 0.0, u) + 0.2 * k},
          "foot_sr": {"y": lerp(-0.3, 0.0, u), "z": lerp(0.15, 0.0, u)}}
    for kk, v in flat(pz).items():
        sp[kk] = v
    pose(S.arm, unflat(sp))
    back0 = 38.0                                           # how far back he lay on his elbow (deg)
    back = back0 * (1 - u) ** 1.4
    S.holder.rotation_mode = "QUATERNION"
    S.holder.rotation_quaternion = Quaternion((0, 0, 1), math.radians(-90)) @ Quaternion((1, 0, 0), math.radians(-back))
    start = Vector((E.XE + 1.1, E.lane["S"], E.deck))
    p = start.lerp(END_S, ss(0.2, 1.0, u))
    S.holder.location = p + Vector((0, 0, 0.24 * math.sin(math.radians(back))))
    # ---- the Noob: off his knees, round behind Steve, crouched, to his left (dl+0.35 -> dl+1.9)
    v = ss(dl + 0.35, dl + 1.9, t)
    if v <= 0:
        return
    a = Vector((E.XE + 1.4, E.lane["N"], E.deck))
    b = Vector((END_S.x + 1.25, (a.y + END_N.y) / 2, E.deck))   # behind him (island side)
    pos = _bez(a, b, END_N, v)
    d = _bez(a, b, END_N, min(1.0, v + 0.05)) - _bez(a, b, END_N, max(0.0, v - 0.05))
    head = math.degrees(math.atan2(d.x, -d.y)) if d.length > 1e-4 else -90.0    # (yaw 0 faces -y)
    turn = ss(0.75, 1.0, v)
    yaw = lerp(head, -90.0, turn) if v < 1 else -90.0
    rise = ss(0.0, 0.2, v)
    step = math.sin(v * math.pi * 7.0) * (1 - turn)
    pose_noob(N, {"root_yaw": yaw, "hips_drop": lerp(0.0, 0.8, rise), "chest_lean": lerp(8, 16, rise) + 6 * (1 - turn),
                  "head_nod": 6, "head_turn": 25 * (1 - turn) * (1 if v < 0.6 else -1),
                  "arm_sl": {"fwd": 28 + 18 * step, "out": 14}, "arm_sr": {"fwd": 34 - 18 * step, "out": 12},
                  "leg_sl": {"fwd": lerp(90, 78, rise) + 18 * step}, "leg_sr": {"fwd": lerp(90, 58, rise) - 18 * step}})
    N.root.location = pos + Vector((0, 0, lerp(-0.75, 0.0, rise)))
    N.root.rotation_euler = (0, 0, N.root.rotation_euler.z)


_orig_cam = F2._p6_cam


def _cam(E, t, tau, hs, hn, pa):
    """2/5's last camera, pulled back while he gets up (we see him rise to his feet), easing back in for the smirk."""
    _orig_cam(E, t, tau, hs, hn, pa)
    import ep10_p6_fall as P6
    dl = P6.T["steve_delete"]
    k = ss(dl - 0.1, dl + 0.7, t) * (1 - ss(dl + 1.5, dl + 2.3, t))
    if k <= 0:
        return
    cam = E.cam
    fwd = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
    cam.location = cam.location - fwd * 2.4 * k + Vector((0, 0, -0.35 * k))
    cam.data.lens = lerp(cam.data.lens, 28.0, k)
    cam.data.dof.focus_distance = cam.data.dof.focus_distance + 2.4 * k


F2._p6_land = _land
F2._p6_cam = _cam

if __name__ == "__main__":
    F2.main()
