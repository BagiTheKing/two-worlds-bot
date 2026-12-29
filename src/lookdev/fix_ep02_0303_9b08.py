"""Episode 2, 30.31-33.31 s (the shot 'chaos'): Steve is cornered.

Three zombies close in: he backs away from zombie 1 until the button's stone stops him. Nowhere to go: his head snaps from
one to the next, he winds up and strikes zombie 1 as it lunges (31.75). It is thrown onto its back and stays down. Zombie
2's swipe just misses and drives him, stumbling, through the gap to where the next shot needs him; a breath of hope; then
the other two lunge from both sides and he shrinks behind his forearm. The camera is low and close in front of him.

Only while `on` is true, from cut to cut. The shot before keeps fix_ep02_0285_998d (LIFE), whose clock and swaying plants
go on here; from 'notice' on everything is the film's own. Everything is a pure function of the time.
"""
import math

from mathutils import Matrix, Quaternion, Vector

import fix_ep02_0215_64ef as FIX
import fix_ep02_0285_998d as LIFE
from ep10_entrance import lerp, ss

R = None                                    # the movie_ep02 module (it sets this when it has loaded)

CH = 30.308                                 # the cut into the shot, on LIFE's clock
HIT = 31.75                                 # the pickaxe meets zombie 1 (the Noob flinches here)
kf, clock, _rush, _blow = FIX.kf, LIFE.clock, LIFE._rush, LIFE._blow


def on(E, t):
    return t >= R.b("chaos") and LIFE.on(E, t)


# ------------------------------------------------------------------ the paths
S_HIT = Vector((0.0, 0.12))                 # where he strikes from, a step off the stone (x 0.5..1.5, y -0.5..0.5)
U = Vector((-1.57, 1.04)).normalized()      # from him to zombie 1
Z_HIT = S_HIT + U * 1.88                    # its place as the pickaxe meets its chest
Z_READY = S_HIT + U * 2.23
RUN0, RUN1 = 31.82, 32.70                   # the stumble
GAP = Vector((-0.95, -0.35))                # ... bends through the gap between zombies 0 and 2
# backing off; the bump; pressed against the stone; off it into the blow
S_PATH = [(CH, (-0.04, 1.02)), (30.84, (0.205, 0.14)), (30.98, (0.225, 0.145)), (31.40, (0.225, 0.14)), (31.74, tuple(S_HIT))]
# his weight along U: back over the rear foot, thrown into the blow, carried on over the front foot
PUSH_A = [(31.35, 0.0), (31.55, -0.05), (31.66, -0.06)]
PUSH_Z = [(31.75, 0.10), (31.80, 0.13), (31.86, 0.15), (31.93, 0.14), (32.18, 0.0)]
S_YAW = [(CH, -62), (30.55, -76), (30.86, -68), (31.30, -70), (31.66, -117), (31.75, -120.5), (31.90, -120), (32.12, -72),
         (32.40, -40), (32.66, -25), (33.31, -25)]


def steve_base(c):
    if c <= RUN0:
        return Vector(kf(c, S_PATH))
    x, n = min(1.0, (c - RUN0) / (RUN1 - RUN0)), 2.5
    u = 1 - (1 - x) ** n * (1 + n * x)                                           # thrown forward, then running out
    return S_HIT * (1 - u) ** 2 + GAP * (2 * u * (1 - u)) + R.STEVE_DODGE.to_2d() * (u * u)


def steve_xy(c):
    return steve_base(c) + U * _blow(c, PUSH_A, PUSH_Z, _rush(c, 31.60, 31.74, 1.5))


def steve_yaw(c):
    return kf(c, S_YAW)


# the zombies lurch: a step, a moment's weight, a step
Z1_WAY = [(CH, 0.0), (30.62, 0.42), (30.76, 0.45), (31.12, 0.90), (31.28, 0.92), (31.50, 1.0)]
Z0_PATH = [(CH, (-3.25, 1.05)), (30.62, (-3.24, 0.86)), (30.72, (-3.24, 0.84)), (31.08, (-3.28, 0.62)), (31.20, (-3.29, 0.60)),
           (31.58, (-3.42, 0.28)), (31.70, (-3.44, 0.25)), (32.08, (-3.60, -0.06)), (32.20, (-3.61, -0.10)), (32.50, (-3.62, -0.28)),
           (32.64, (-3.66, -0.25)), (32.94, (-3.32, -0.89))]
# zombie 2 starts just outside the shot before, goes round to the right at once (Steve against the stone stays open to us, and
# its right hand stays short of the button), and throws itself back at him for the swipe
Z2_PATH = [(30.36, (-0.32, -1.98)), (30.66, (0.02, -1.96)), (30.74, (0.04, -1.95)), (31.00, (0.36, -1.90)), (31.08, (0.38, -1.89)),
           (31.34, (0.64, -1.80)), (31.42, (0.66, -1.79)), (31.60, (0.80, -1.72)), (31.66, (0.80, -1.72)), (31.94, (0.43, -1.59)),
           (32.10, (0.36, -1.54)), (32.22, (0.38, -1.58)), (32.58, (0.57, -2.10)), (32.66, (0.58, -2.13)), (32.97, (0.29, -2.40))]
# how far each body is turned off the straight line to him: zombie 0 comes round him the way it walks, half towards us
Z_OFF = {0: [(CH, -25), (31.00, -35), (32.50, -30), (32.70, -10), (32.92, 0)],
         1: [(CH, 14), (30.62, -14), (31.20, -12), (31.45, -4), (31.55, 0)],
         2: [(CH, 0)]}

# zombie 1 struck: only its speeds at the contact are set; gravity and the ground do the rest
V_BACK, V_UP = 1.5, 1.5                     # m/s
SPIN, TOPPLE = 170.0, 960.0                 # degrees/s backwards, and its weight pulling it over
RP_HIT = 7.0
T_LAND = (math.sqrt(SPIN ** 2 + 2 * TOPPLE * (90 + RP_HIT)) - SPIN) / TOPPLE     # flat on its back
SLIDE_V, SLIDE_A = 1.0, 7.0                 # it skids a little


def _fall(dt):
    """(how far back, how high, its pitch) this long after the blow."""
    if dt < T_LAND:
        return V_BACK * dt, max(0.0, V_UP * dt - 4.9 * dt * dt), RP_HIT - SPIN * dt - 0.5 * TOPPLE * dt * dt
    x = dt - T_LAND
    s = min(x, SLIDE_V / SLIDE_A)
    return (V_BACK * T_LAND + SLIDE_V * s - 0.5 * SLIDE_A * s * s, max(0.0, 0.7 * x - 4.9 * x * x),
            -90 + max(0.0, 95 * x - 620 * x * x))                                # one small bounce


def z_xy(k, c):
    if k == 0:
        return Vector(kf(c, Z0_PATH))
    if k == 2:
        return Vector(kf(c, Z2_PATH))
    if c <= 31.52:
        return Vector((-2.12, 1.72)).lerp(Z_READY, kf(c, Z1_WAY))                # from where the shot before leaves it
    if c <= HIT:
        return Z_READY.lerp(Z_HIT, _rush(c, 31.52, HIT, 1.6))
    return Z_HIT + U * _fall(c - HIT)[0]


def z_yaw(k, c):
    if k == 1:
        c = min(c, HIT)
    return FIX._yaw2(steve_base(c) - z_xy(k, c)) + kf(c, Z_OFF[k])


# ------------------------------------------------------------------ the zombies' poses
#           (lift, down, placed under the body as it is at .., this far ahead)
Z_STEPS = {0: ([(30.33, 30.56, 30.70, 0.04), (31.20, 31.50, 31.66, 0.06), (32.18, 32.42, 32.56, 0.02), (32.84, 33.02, 33.10, -0.08)],
               [(30.72, 31.00, 31.16, 0.06), (31.70, 32.00, 32.16, 0.06), (32.64, 32.84, 32.96, 0.26)]),
           1: ([(30.33, 30.54, 30.68, 0.04), (30.98, 31.16, 31.26, 0.04), (31.32, 31.44, 31.50, -0.12)],
               [(30.62, 30.84, 30.96, 0.04), (31.16, 31.31, 31.42, 0.06), (31.54, 31.72, 31.75, 0.16)]),
           2: ([(30.66, 30.92, 30.92, 0.04), (31.26, 31.46, 31.48, 0.04), (31.70, 31.90, 32.10, 0.14), (32.38, 32.56, 32.62, 0.02),
                (32.90, 33.06, 33.10, -0.08)],
               [(30.36, 30.64, 30.86, 0.04), (30.98, 31.22, 31.30, 0.04), (32.18, 32.37, 32.48, 0.04), (32.67, 32.88, 32.97, 0.24)])}
# they drop onto each step and rise out of it; gather, then throw the chest into the lunge
Z_CHEST = {0: [(CH, 18), (30.56, 27), (30.74, 17), (31.00, 26), (31.20, 17), (31.50, 27), (31.72, 17), (32.00, 26), (32.20, 18), (32.42, 24),
               (32.62, 5), (32.84, 29), (32.96, 25), (33.12, 18), (33.30, 22)],
           1: [(CH, 19), (30.54, 27), (30.68, 17), (30.84, 25), (31.00, 16), (31.16, 24), (31.45, 4), (31.62, 13), (31.75, 21)],
           2: [(CH, 14), (30.64, 24), (30.78, 16), (30.92, 22), (31.06, 15), (31.22, 24), (31.34, 16), (31.46, 22), (31.62, 17), (31.90, 6), (32.06, 29), (32.18, 32), (32.37, 16),
               (32.56, 22), (32.67, 5), (32.88, 28), (33.00, 25), (33.14, 17), (33.30, 21)]}
Z_TWIST = {0: [(CH, 3), (30.56, 8), (31.00, -7), (31.50, 8), (32.00, -7), (32.42, 5), (32.62, -10), (32.84, 14), (33.05, 10), (33.30, 13)],
           1: [(CH, 2), (30.54, 8), (30.84, -8), (31.16, 7), (31.45, 4), (31.75, 2)],
           2: [(CH, 3), (30.64, -7), (30.92, 1), (31.22, -8), (31.46, 1), (31.64, -8), (31.90, -24), (32.09, 28), (32.18, 31), (32.42, 2), (32.67, -8), (32.88, 14),
               (33.05, 9), (33.30, 12)]}
# the arms, from hanging straight down however the back moves: its right one, its left one
Z_ARM_R = {0: [(CH, 40), (30.70, 56), (31.20, 66), (31.70, 60), (32.20, 67), (32.62, 42), (32.82, 90), (33.00, 82), (33.15, 76), (33.30, 83)],
           1: [(CH, 34), (30.70, 52), (31.20, 58), (31.50, 48), (31.65, 72), (31.75, 64)],
           2: [(CH, 44), (30.80, 62), (31.20, 73), (31.70, 76), (31.90, 112), (32.09, 80), (32.20, 62), (32.45, 40), (32.67, 46), (32.88, 88),
               (33.02, 80), (33.30, 85)]}
Z_ARM_L = {0: [(CH, 46), (30.80, 64), (31.30, 73), (32.00, 64), (32.62, 50), (32.87, 92), (33.05, 80), (33.30, 88)],
           1: [(CH, 40), (30.80, 60), (31.25, 66), (31.50, 52), (31.65, 76), (31.75, 68)],
           2: [(CH, 36), (30.60, 33), (30.90, 30), (32.25, 30),           # low: below Steve's chest in the picture
               (32.67, 44), (32.90, 80), (33.06, 72), (33.30, 78)]}
Z_OUT = {0: [(CH, 6), (32.62, 14), (32.90, 4)], 1: [(31.20, 6), (31.60, 22), (31.75, 24)], 2: [(CH, 6), (32.62, 12), (32.90, 4)]}
# zombie 2's swipe: its right arm flung out, then across (+ is outwards)
SWIPE = [(31.72, 0), (31.90, 40), (32.09, -26), (32.18, -34), (32.42, 0)]
Z_RP = {0: [(32.62, 7), (32.84, 10), (33.05, 7)], 1: [(CH, RP_HIT)], 2: [(31.90, 7), (32.08, 10), (32.30, 7), (32.67, 7), (32.88, 10), (33.05, 7)]}
Z_TILT = {0: 8, 1: -5, 2: 12}
# zombie 1 after the blow (seconds from it): chest driven in, the head snapping after it, all of it flopping as it lands
F_CHEST = [(0.0, 21), (0.04, -2), (0.14, -22), (0.24, -4), (0.30, 9), (0.40, 14), (0.55, 8)]
F_NOD = [(0.05, 22), (0.16, -8), (0.29, 24), (0.40, 26), (0.56, 16)]
F_ARM_R = [(0.06, 104), (0.20, 82), (0.31, 50), (0.42, 3), (0.49, 10), (0.58, 2)]
F_ARM_L = [(0.07, 122), (0.21, 98), (0.33, 64), (0.46, 3), (0.53, 8), (0.61, 2)]
F_LEG_R = [(0.08, 24), (0.20, 46), (0.32, 32), (0.44, 2), (0.50, 6), (0.58, 0)]
F_LEG_L = [(0.08, 34), (0.21, 60), (0.34, 46), (0.49, 2), (0.55, 7), (0.63, 0)]


def zombie_state(E, k, t):
    c = clock(t)
    p, sp = z_xy(k, c), steve_xy(c)
    return {"p": Vector((p.x, p.y, E.ground(p.x, p.y))), "yaw": z_yaw(k, c), "phase": None, "arms_up": 1.0, "lean": R.HUNCH,
            "lunge": 0.0, "lift": 0.0, "flail": 0.0, "glow": FIX.film_state(E, k, t)["glow"], "corner": True,
            "look": Vector((sp.x, sp.y, E.ground(sp.x, sp.y) + 1.6))}


def _z_feet(k, c):
    out = {}
    for key, s, st in (("leg_l", 1, Z_STEPS[k][0]), ("leg_r", -1, Z_STEPS[k][1])):
        def path(x):
            return z_xy(k, x)

        def yawf(x):
            return z_yaw(k, x)
        pl = [FIX._spot(path, yawf, CH, 0.0, s, 0.18)] + [FIX._spot(path, yawf, r, a, s, 0.18) for _, _, r, a in st]
        out[key] = FIX._foot(pl, [(a, d) for a, d, _, _ in st], c)
    return out


def _walking(k, c):
    """(pose, how far the root rides up or down) of a zombie on its feet."""
    from mob import _n
    p, yaw = z_xy(k, c), z_yaw(k, c)
    rp, tw = kf(c, Z_RP[k]), kf(c, Z_TWIST[k])
    chest = kf(c, Z_CHEST[k]) + 1.2 * math.sin(3.1 * c + 2 * k)
    side = 0.4 * tw + 1.5 * _n(c, 1.3, 1.0 + 3 * k)
    level, out = rp + chest, kf(c, Z_OUT[k])
    grab = 3.0 * math.sin(5.2 * c + 1.7 * k), 3.0 * math.sin(4.4 * c + 1.8 + k)
    want = R._wrap(FIX._yaw2(steve_xy(c) - p) - yaw)
    pz = {"root_yaw": yaw, "root_pitch": rp, "root_roll": 1.5 * _n(c, 1.9, 4.0 + k), "chest_lean": chest, "chest_twist": tw, "chest_side": side,
          "arm_r": {"fwd": level + kf(c, Z_ARM_R[k]) + grab[0], "out": min(out, 30.0), "twist": kf(c, SWIPE) if k == 2 else 0},
          "arm_l": {"fwd": level + kf(c, Z_ARM_L[k]) + grab[1], "out": out, "twist": 0}}
    pz.update(FIX._aim_head(rp, tw, side, chest, R._clamp(want, -62, 62), 0, Z_TILT[k] + 4 * _n(c, 0.9, 2.0 + k)))
    legs, bob = FIX._stand(p, yaw, rp, _z_feet(k, c))
    pz.update(legs)
    return pz, bob


def _falling(c):
    """Zombie 1 from the blow on: off its feet, onto its back, and there it stays."""
    dt = c - HIT
    pz, bob = _walking(1, HIT)
    _, up, rp = _fall(dt)
    go = ss(0.0, 0.06, dt)

    def to(key, part, keys):
        pz[key] = dict(pz[key], **{part: lerp(pz[key].get(part, 0.0), kf(dt, keys), go)})
    pz["root_pitch"] = rp
    pz["root_roll"] *= 1 - go
    pz["chest_lean"] += kf(dt, F_CHEST) - F_CHEST[0][1]
    pz["chest_twist"] = lerp(pz["chest_twist"], kf(dt, [(0.06, -16), (0.20, -10), (0.36, 0)]), go)
    pz["chest_side"] *= 1 - go
    for key, z in (("head_nod", kf(dt, F_NOD)), ("head_turn", 7.0), ("head_tilt", 0.0)):
        pz[key] = lerp(pz[key], z, go)
    to("arm_r", "fwd", F_ARM_R)
    to("arm_l", "fwd", F_ARM_L)
    to("arm_r", "out", [(0.10, 26), (0.42, 38)])
    to("arm_l", "out", [(0.10, 34), (0.44, 46)])
    to("leg_r", "fwd", F_LEG_R)
    to("leg_l", "fwd", F_LEG_L)
    to("leg_r", "out", [(0.10, 6), (0.44, 9)])
    to("leg_l", "out", [(0.10, 9), (0.48, 15)])
    # its root is at its soles: lying, half its thickness (0.147) keeps the back on the grass, not in it
    return pz, bob * (1 - go) + up + 0.145 * max(0.0, math.sin(math.radians(-rp)))


def pose_zombie(E, Z, k, t, st):
    from mob import pose_mob
    c = clock(t)
    pz, bob = _falling(c) if k == 1 and c > HIT else _walking(k, c)
    pose_mob(Z, pz)
    Z.root.location = st["p"] + Vector((0, 0, bob))
    Z.root.scale = (R.ZH / 2.0,) * 3


# ------------------------------------------------------------------ Steve
#            lift    down    under him at, ahead, how wide
S_RIGHT = [(30.52, 30.70, 30.98, 0.04, 0.27), (31.50, 31.69, 31.74, 0.46, 0.12), (31.99, 32.14, 32.22, 0.10, 0.16),
           (32.28, 32.46, 32.70, 0.16, 0.26)]
S_LEFT = [(30.34, 30.52, 30.62, 0.00, 0.22), (30.68, 30.82, 30.98, -0.02, 0.27), (31.34, 31.46, 31.74, -0.38, 0.13),
          (31.83, 32.00, 32.08, 0.10, 0.17), (32.13, 32.28, 32.36, 0.08, 0.20), (32.46, 32.64, 32.70, -0.06, 0.28)]


def _steve_feet(c):
    out = {}
    for key, s, st, a0 in (("foot_sl", -1, S_RIGHT, 0.06), ("foot_sr", 1, S_LEFT, -0.08)):
        pl = [FIX._spot(steve_base, steve_yaw, CH, a0, s, 0.20)] + [FIX._spot(steve_base, steve_yaw, r, a, s, w) for _, _, r, a, w in st]
        pos, up, _ = FIX._foot(pl, [(x[0], x[1]) for x in st], c)
        turn = [(CH, steve_yaw(CH))]                                             # a planted foot keeps its heading too
        for lift, down, r, _, _ in st:
            turn += [(lift, turn[-1][1]), (down, steve_yaw(r))]
        out[key] = (pos, up, kf(c, turn) + s * 12, s)
    return out


# each channel: up to the wind-up, and from the blow on (_blow joins them: hips, then chest, then arm)
# the bump against the stone is at 30.84-30.92; the stumble reels forward, up, forward; the deep catch is at 32.58
CHEST_A = [(CH, -4), (30.52, -11), (30.70, -6), (30.84, -10), (30.92, 5), (31.03, -3), (31.30, -2), (31.46, -9), (31.66, -20)]
CHEST_Z = [(31.75, 28), (31.80, 31), (31.86, 33), (31.95, 34), (32.08, 37), (32.22, 13), (32.36, 31), (32.56, 35), (32.76, 7), (32.92, 24),
           (33.04, 22), (33.13, 11), (33.30, 14)]
TWIST_A = [(CH, -8), (30.60, -5), (30.90, 2), (31.00, -13), (31.08, -12), (31.17, 13), (31.26, 11), (31.36, 0), (31.52, 25), (31.66, 32)]
TWIST_Z = [(31.76, -8), (31.84, -13), (31.96, -30), (32.08, -20), (32.22, 13), (32.36, -12), (32.52, -20), (32.70, -16), (32.90, 4), (33.06, 2),
           (33.16, -7), (33.27, 7)]
SIDE_A = [(CH, 0), (30.52, -6), (30.70, 5), (30.88, -5), (31.02, 3), (31.12, -3), (31.30, 0), (31.66, -4)]       # - is to his left
SIDE_Z = [(31.76, 3), (31.92, 6), (32.06, -8), (32.20, 9), (32.36, -9), (32.56, 5), (32.76, 0), (32.92, -4), (33.30, 0)]
HIPS_A = [(CH, 0.20), (30.44, 0.12), (30.60, 0.21), (30.76, 0.14), (30.92, 0.25), (31.05, 0.18), (31.18, 0.21), (31.36, 0.19), (31.66, 0.12)]
HIPS_Z = [(31.76, 0.12), (31.90, 0.18), (32.00, 0.11), (32.13, 0.22), (32.26, 0.12), (32.42, 0.24), (32.58, 0.37), (32.76, 0.20), (32.92, 0.34),
          (33.05, 0.31), (33.16, 0.26), (33.30, 0.28)]
#          fwd, out, elbow, twist: his left arm, with the pickaxe: across his chest, over the shoulder, through zombie 1, flung out
#          for balance, back against his chest
PICK_A = [(CH, (14, 6, 80, 32)), (30.60, (18, 6, 82, 34)), (30.84, (13, 6, 80, 34)), (30.92, (28, 8, 80, 30)), (31.04, (12, 6, 84, 35)),
          (31.30, (14, 6, 82, 34)), (31.46, (122, 14, 54, 4)), (31.58, (164, 12, 32, 0)), (31.66, (169, 12, 36, 0))]
PICK_Z = [(31.79, (90, 4, 6, 2)), (31.84, (88, 4, 6, 2)), (31.95, (58, 6, 12, 0)), (32.08, (22, 26, 24, 0)), (32.22, (44, 34, 28, 0)),
          (32.38, (12, 24, 44, 4)), (32.60, (20, 10, 76, 10)), (32.78, (16, 8, 78, 10)), (32.90, (6, 5, 84, 16)), (33.30, (8, 5, 82, 15))]
#          his right arm, when it is not on the handle (_both): balance in the blow, thrown about, then up in front of his face
FREE_A = [(31.42, (46, 26, 84, 8)), (31.56, (32, 24, 70, 0)), (31.66, (30, 22, 70, 0))]
FREE_Z = [(31.77, (-18, 24, 40, 0)), (31.90, (-26, 28, 34, 0)), (32.06, (72, 48, 20, 0)), (32.22, (12, 40, 52, 0)), (32.38, (80, 50, 18, 0)),
          (32.58, (14, 22, 84, 0)), (32.74, (26, 18, 86, 8)), (32.91, (84, 8, 66, 33)), (33.06, (83, 8, 65, 32)), (33.18, (76, 8, 66, 30)),
          (33.30, (79, 8, 66, 31))]
LET_GO = (31.30, 31.41)
# where the pickaxe points in his chest's own frame (his left, his back, up)
ACROSS = (-0.86, -0.15, 0.48)
TOOL = [(CH, ACROSS), (31.40, ACROSS), (31.90, (-0.10, -0.80, 0.55)), (32.30, (0.05, -0.70, 0.70)), (32.60, (0.15, -0.45, 0.88)),
        (32.88, (0.30, -0.15, 0.94))]
# ... and in the swing: 0 points ahead, 90 up, 180 back over his shoulder
# (his chest leans back too: at 120 its head stands clear above his hair)
PHI_A = [(31.32, 100), (31.46, 113), (31.56, 120), (31.66, 122)]
PHI_Z = [(31.79, 63), (31.84, 60), (31.95, 38), (32.15, 30)]
MOUTH = [(CH, 0.48), (30.84, 0.46), (30.90, 0.66), (31.06, 0.50), (31.30, 0.46), (31.58, 0.52), (31.72, 0.74), (32.05, 0.72), (32.40, 0.52),
         (32.58, 0.34), (32.70, 0.34), (32.78, 0.66), (32.92, 0.30), (33.04, 0.32), (33.12, 0.70), (33.30, 0.64)]
#          from when, at what, how much of the way his head goes from us to it (his eyes do the rest)
LOOK = [(CH, "z1", 0.45), (30.94, "z0", 0.50), (31.09, "z2", 0.55), (31.26, "z1", 0.80), (31.98, "go", 0.60), (32.46, "z1", 0.52),
        (32.72, "z0", 0.36), (32.83, "z2", 0.36), (33.05, "z0", 0.22), (33.19, "z2", 0.24)]
SNAP = 0.075


def _arm_w(c):
    return _rush(c, 31.645, HIT, 2.0)


def _swing_w(c):
    return ss(31.32, 31.46, c) * (1 - ss(31.98, 32.22, c))


def _tool(c):
    phi = math.radians(_blow(c, PHI_A, PHI_Z, _arm_w(c)))
    side = lerp(0.22, 0.03, _arm_w(c))                                           # out to his side in the wind-up, straight in the blow
    return Vector(kf(c, TOOL)).normalized().lerp(Vector((side, -math.cos(phi), math.sin(phi))), _swing_w(c)).normalized()


def _both(E, pick, tool):
    """His right arm's (fwd, out, elbow, twist) with its fist on the handle, 0.44 of an arm's length up from his left fist."""
    fwd, out, elbow, twist = pick
    s2, e2, f2 = E.corner_arms["sr"]
    s1, e1, f1 = E.corner_arms["sl"]
    sh = FIX._rot(FIX.Z, -twist) @ FIX._rot(FIX.X, -fwd) @ FIX._rot(FIX.Y, -out)
    fist = s2 + sh @ (e2 - s2) + (sh @ FIX._rot(FIX.X, -elbow)) @ (f2 - e2)
    a, b_ = e1 - s1, f1 - e1
    la, lb = a.length, b_.length
    v = fist + tool * (0.44 * (la + lb)) - s1
    if v.length > 0.99 * (la + lb):
        v = v * (0.99 * (la + lb) / v.length)
    el = math.degrees(math.acos(R._clamp((v.length_squared - la * la - lb * lb) / (2 * la * lb), -1.0, 1.0)))
    spread = 14.0                                                                # his elbow, away from his ribs
    r = FIX._rot(FIX.Y, spread) @ (a + FIX._rot(FIX.X, -el) @ b_)
    rad, alpha = math.hypot(r.y, r.z), math.atan2(-r.y, -r.z)
    whole = math.acos(R._clamp(-v.z / rad, -1.0, 1.0))
    turn = math.atan2(v.y, v.x) - math.atan2(-rad * math.sin(whole), r.x)
    return math.degrees(whole - alpha), spread, el, R._wrap(math.degrees(turn))


def grip(E, c, arm):
    """The pickaxe turned in his left fist to where _tool points (FIX.grip has just put it back into the film's grip)."""
    fwd, out, elbow, twist = arm
    a = FIX._rot(FIX.Z, -twist) @ FIX._rot(FIX.X, -fwd) @ FIX._rot(FIX.Y, -out) @ FIX._rot(FIX.X, -elbow)

    def frame(d, n):
        d = Vector(d).normalized()
        n = (Vector(n) - d * d.dot(Vector(n))).normalized()
        return Matrix((d, n, d.cross(n))).transposed()
    # its flat side to us: from in front in the guard, from his left in the swing
    flat = Vector(LIFE.FLAT).lerp(Vector((-1, 0, 0)).lerp(Vector((-0.88, -0.45, 0)), _arm_w(c)), _swing_w(c))
    d0 = Vector((0.0, -math.cos(math.radians(25)), math.sin(math.radians(25))))  # as props.hold leaves it: up=25, face=60
    n0 = Quaternion(d0, math.radians(-60)) @ Vector((-1, 0, 0))
    q = (a.to_matrix().transposed() @ frame(_tool(c), flat) @ frame(d0, n0).transposed()).to_quaternion()
    fist = Matrix.Translation(E.pick_home[0])
    E.pick.matrix_basis = fist @ q.to_matrix().to_4x4() @ fist.inverted() @ E.pick.matrix_basis


def _look(c, p, yaw):
    """(the way to what he watches, how much of it his head turns), from the way his body faces."""
    def to(q):
        return R._wrap(FIX._yaw2(q - p) - yaw)
    us = to(Vector(_spline(c, CAM)[:2]))

    def at(i):
        _, who, k = LOOK[i]
        x = 0.0 if who == "go" else to(z_xy(int(who[1]), c))
        if who == "z1" and c > 32.0:                                             # the struck one is behind him, on his right
            x = -100.0
        return x, R._clamp(lerp(us, x, k), -65, 65)
    i = max([n for n, x in enumerate(LOOK) if c >= x[0]], default=0)
    w = ss(LOOK[i][0], LOOK[i][0] + SNAP, c) if i else 1.0
    if w >= 1:
        return at(i)
    return tuple(lerp(x, y, w) for x, y in zip(at(i - 1), at(i)))


def steve(E, t):
    """(place, yaw, pose, face)"""
    from ep09_new import SF
    c = clock(t)
    p, yaw = steve_xy(c), steve_yaw(c)
    wh, wc, wa = _rush(c, 31.60, 31.73, 1.5), _rush(c, 31.62, 31.745, 1.7), _arm_w(c)
    calm = 1 - ss(31.30, 31.45, c) * (1 - ss(32.45, 32.65, c))
    cower = ss(32.78, 32.92, c)
    chest = _blow(c, CHEST_A, CHEST_Z, wc) + calm * (1.5 * math.sin(9.2 * c) + (0.5 + 0.4 * cower) * math.sin(44 * c))   # breath, trembling
    side = _blow(c, SIDE_A, SIDE_Z, wc) + 0.7 * cower * math.sin(37 * c)
    twist = _blow(c, TWIST_A, TWIST_Z, wh)
    pick = _blow(c, PICK_A, PICK_Z, wa)
    free = _blow(c, FREE_A, FREE_Z, wc)
    off = ss(LET_GO[0], LET_GO[1], c)
    if off < 1:
        free = tuple(lerp(x, y, off) for x, y in zip(_both(E, pick, _tool(c)), free))
    names = ("fwd", "out", "elbow", "twist")
    pz = {"root_yaw": 0, "chest_lean": chest, "chest_side": side, "chest_twist": twist,
          "arm_sl": dict(zip(names, free)), "arm_sr": dict(zip(names, pick))}
    want, turn = _look(c, p, yaw)
    pz.update(FIX._aim_head(0, twist, side, chest, turn, 0.12 * chest - 3 + 5 * cower, 0.4 * side))
    grip(E, c, pick)
    f, l_ = FIX._axes(yaw)
    k_ = R.STEVE_FOOT
    drop = _blow(c, HIPS_A, HIPS_Z, wh) + 0.006 * calm * math.sin(6.1 * c)
    for key, (pos, up, fyaw, s) in _steve_feet(c).items():
        rel = pos - p
        x, y, z = rel.dot(l_) - s * 0.125, -rel.dot(f), 0.16 * up
        drop = max(drop, 0.75 - math.sqrt(max(0.1, 0.745 ** 2 - x * x - y * y)) - z)       # his legs always reach the grass
        pz[key] = {"x": x * k_, "y": y * k_, "z": z * k_, "yaw": R._clamp(R._wrap(fyaw - yaw), -35, 35), "pitch": 8 * up}
    pz["hips_drop"] = drop * k_
    shut = ss(32.865, 32.905, c) * (1 - ss(33.05, 33.10, c))                     # squeezed shut, then open in panic
    hope = ss(32.44, 32.56, c) * (1 - ss(32.71, 32.78, c))
    shock = max(ss(30.84, 30.90, c) * (1 - ss(31.05, 31.25, c)), ss(31.45, 31.60, c) * (1 - ss(32.00, 32.30, c)), ss(33.06, 33.12, c))
    lid = 0.36 + 0.07 * shock - 0.16 * hope
    face = dict(SF["scared"])
    # "open" at 0 brings both lids together (a line, no white); the top lid alone, at -1, leaves a slit
    face.update({"both_open": 1 - shut, "both_to": lid, "both_tm": lid + 0.04, "both_ti": lid, "both_ps": 0.6 - 0.08 * shock,
                 "bb_raise": lerp(0.45 + 0.12 * shock - 0.10 * hope, -0.42, shut), "bb_tilt": lerp(face["bb_tilt"], 0.25, shut),
                 "bb_squeeze": 0.5 * shut, "m_o": kf(c, MOUTH) + 0.03 * math.sin(9.2 * c),
                 "both_px": R._clamp(0.0145 * (want - turn), -0.85, 0.85), "both_py": 0.05})
    return Vector((p.x, p.y, E.ground(p.x, p.y))), yaw, pz, face


# ------------------------------------------------------------------ the camera
#      place (x, y, height), what it looks at (x, y, height), lens: low in front of him; closing in; the fall kept in the
#      picture; giving way as he comes at us; in on his face
CAM = [(CH, (-2.60, -3.60, 0.95, -0.65, 1.00, 1.15, 22.0)), (31.00, (-2.54, -3.46, 0.95, -0.64, 0.94, 1.13, 22.0)),
       (31.70, (-2.50, -3.35, 0.95, -0.66, 0.78, 1.10, 22.5)), (32.10, (-2.60, -3.60, 0.95, -1.20, 0.71, 0.95, 23.0)),
       (32.60, (-2.72, -3.95, 1.05, -1.60, -1.45, 1.25, 26.0)), (32.95, (-2.58, -3.78, 1.15, -1.56, -1.55, 1.33, 29.5)),
       (33.308, (-2.45, -3.62, 1.20, -1.55, -1.60, 1.36, 31.0))]


def _spline(c, keys):
    """One unbroken movement through the keys (no stop at each of them, as kf makes)."""
    n = len(keys)
    c = min(max(c, keys[0][0]), keys[-1][0])
    i = max(j for j in range(n - 1) if c >= keys[j][0])

    def slope(j, d):
        if j in (0, n - 1):
            return 0.0
        (t0, a), (t1, m), (t2, z) = keys[j - 1], keys[j], keys[j + 1]
        x, y = (m[d] - a[d]) / (t1 - t0), (z[d] - m[d]) / (t2 - t1)
        return 0.0 if x * y <= 0 else 2 * x * y / (x + y)                        # it never swings past a key
    (t0, a), (t1, z) = keys[i], keys[i + 1]
    h = t1 - t0
    u = (c - t0) / h
    return [(2 * u ** 3 - 3 * u * u + 1) * a[d] + (u ** 3 - 2 * u * u + u) * h * slope(i, d)
            + (3 * u * u - 2 * u ** 3) * z[d] + (u ** 3 - u * u) * h * slope(i + 1, d) for d in range(len(a))]


def cam(E, t):
    """(location, look-at, lens mm, f-stop, focus, handheld), as movie_ep02._cam returns them"""
    c = clock(t)
    x, y, h, lx, ly, lh, lens = _spline(c, CAM)
    loc = R._g(E, x, y, h)
    look = R._g(E, lx, ly, lh - 0.06 * math.exp(-((c - 31.785) / 0.035) ** 2))   # the one short jolt
    sp = steve_xy(c)
    focus = (R._g(E, sp.x, sp.y, 1.4) - loc).dot((look - loc).normalized())
    return loc, look, lens, 8.0, focus, 0.2 + 0.5 * math.exp(-((c - 31.77) / 0.08) ** 2)


def lights(E, t):
    """The portal's violet off their faces, as in the other close shots; the key eased down as the camera comes close."""
    E.PP.light.data.energy *= 0.35
    E.key.data.energy *= lerp(1.3, 0.75, ss(32.10, 33.00, clock(t)))


# ------------------------------------------------------------------ the dirt zombie 1's heels tear out
#       from its feet,   speed (m/s),         size,  late,  spin
BITS = [((0.10, 0.06), (-0.7, -1.0, 2.6), 0.085, 0.000, (9, 4, 2)),
        ((-0.16, 0.10), (-1.6, 0.3, 1.9), 0.060, 0.014, (-6, 11, 3)),
        ((0.02, -0.18), (0.5, -1.5, 2.1), 0.100, 0.022, (5, -8, 7)),
        ((-0.08, -0.12), (-1.9, -0.8, 2.9), 0.055, 0.008, (-10, 3, -5)),
        ((0.18, -0.04), (1.0, -0.4, 1.7), 0.075, 0.030, (7, 7, -4)),
        ((-0.20, -0.02), (-0.9, 1.1, 2.3), 0.095, 0.018, (4, -12, 6))]


def dirt(E, t):
    live, dt0 = on(E, t), clock(t) - HIT
    for ob, (off, v, size, late, spin) in zip(E.corner_bits, BITS):
        if not live:
            ob.location = (0, 0, -300)
            continue
        x, y = Z_HIT.x + off[0], Z_HIT.y + off[1]
        dt = max(0.0, dt0 - late)
        p0, v = Vector((x, y, E.ground(x, y) - size)), Vector(v)                 # until the blow: under the grass
        rest = E.ground(x, y) + 0.42 * size
        fly = min(dt, R.T._land_time(p0, v, rest))
        p = R.T._ballistic(p0, v, fly)
        skid = 0.10 * (1 - math.exp(-(dt - fly) / 0.08))                         # it lands, skids a little and lies there
        ob.location = p + Vector((v.x, v.y, 0)) * skid
        ob.rotation_euler = tuple(s * (fly + skid) for s in spin)


def build(E):
    from pose import ARM, pose
    mat = R.bpy.data.materials.get("w_dirt")
    E.corner_bits = [R._cube(E, f"corner_dirt_{i}", x[2], mat) for i, x in enumerate(BITS)]
    # his arms at rest (shoulder, elbow, fist), so that _both can put the right fist on the handle
    pose(E.S.arm, {})
    m, pb = E.S.arm.matrix_world.copy(), E.S.arm.pose.bones
    s, e = {}, {}
    for side, (shoulder, elbow) in ARM.items():
        s[side], e[side] = m @ pb[shoulder].head, m @ pb[elbow].head
    fist = Vector(E.pick_home[0])
    other = Vector((s["sl"].x + s["sr"].x - fist.x, fist.y, fist.z))
    E.corner_arms = {"sr": (s["sr"], e["sr"], fist), "sl": (s["sl"], e["sl"], other)}


# ------------------------------------------------------------------ checking (no render)
def report(E, near=0.06):
    """With LIFE.report (EP2_LIFECHECK=1): zombies 0 and 2 against the stone, how far his right fist is from the handle's
    line while both hands hold it, and the lowest point of zombie 1."""
    bpy = R.bpy
    for f in range(math.ceil(R.b("chaos") * R.FPS), math.ceil(R.b("notice") * R.FPS)):
        t = E.frame_t = f / R.FPS
        R.apply(E, t)
        bpy.context.view_layer.update()
        inv = E.pillar.matrix_world.inverted()
        close = []
        for k in (0, 2):
            for name, o in E.Z[k].boxes.items():
                best = min(max(abs(x) - 0.5 for x in inv @ (o.matrix_world @ v.co)) for v in o.data.vertices)
                if best < near:
                    close.append((round(best, 3), f"Z{k}:{name}", "stone"))
        low = min((o.matrix_world @ v.co).z for o in E.Z[1].boxes.values() for v in o.data.vertices)
        c = clock(t)
        hold = ""
        if c < LET_GO[0]:
            r, l_ = (R.M.P6._steve_hand(E.S, sd) for sd in ("sl", "sr"))
            hold = f"fists {(r - l_).length:.3f} apart"
        z = z_xy(1, c)
        print(f"CORNER {t:.3f} zombie 1 lowest {low - E.ground(z.x, z.y):+.3f}", hold, close, flush=True)
