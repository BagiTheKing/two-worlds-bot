"""Episode 2, 27.72-33.31 s (the shots 'respawn' and 'chaos'): Steve is alive, and he fights.

He scrambles out from behind the stone while the Noob cheers, crouches in the gap at its left, his head snapping between
zombie 1 and the Noob; zombie 1 lurches in at the left edge and just misses him. In the wide shot he backs off, plants his
feet, winds up over his shoulder and hits it; it reels back and catches itself, he gets away to where the film has him.
The grass sways and the leaves in the air drift. Only while `on` is true, from cut to cut; the rest of the chapter, and
everything recorded for the gait, keeps the film's own state (E.film).

Everything is a pure function of the time. The feet are placed one step at a time and the legs solved to them, as in
fix_ep02_0215_64ef (FIX), whose helpers are used here. Times below are the chapter's seconds (`clock`).
"""
import math

import numpy as np
from mathutils import Matrix, Quaternion, Vector

import fix_ep02_0215_64ef as FIX
from ep10_entrance import lerp, ss

R = None                                    # the movie_ep02 module (it sets this when it has loaded)

T0 = 27.724                                 # the beat 'respawn', which the times below are written against
HIT = 31.75                                 # the pickaxe meets zombie 1
kf = FIX.kf


# ------------------------------------------------------------------ when
def clock(t):
    return t - R.b("respawn") + T0


def on(E, t):
    return R.b("respawn") <= t < R.b("notice") and not getattr(E, "film", False) and not getattr(E, "gait_recording", False)


def _rush(c, a, z, k):
    """0..1 from a to z, faster and faster: a blow does not slow down before it lands."""
    return min(1.0, max(0.0, (c - a) / (z - a))) ** k


def _blow(c, pre, post, w):
    """The keys before the blow and the keys from it on, joined by the blow itself."""
    x, y = kf(c, pre), kf(c, post)
    return tuple(lerp(i, j, w) for i, j in zip(x, y)) if isinstance(x, tuple) else lerp(x, y, w)


# ------------------------------------------------------------------ the paths
S_HIT = Vector((-0.30, -0.05))              # where he plants himself, clear of the stone (x 0.5 on)
U = Vector((-0.961, 0.277)).normalized()    # from there to zombie 1
S_PATH = [(27.70, (0.45, 2.20)), (28.42, (-0.10, 0.95)), (29.26, (-0.10, 0.95)), (29.42, (-0.03, 0.93)), (30.00, (-0.10, 0.92)),
          (30.31, (-0.10, 0.92)), (31.20, tuple(S_HIT))]
LEAVE, THERE = 31.92, 33.05                 # away again, to where the film has him
# his weight along U: back over the rear foot, thrown into the blow, carried over the front foot, back
PUSH_A = [(31.25, 0.0), (31.55, -0.08), (31.66, -0.09)]
PUSH_Z = [(31.75, 0.14), (31.80, 0.18), (31.88, 0.20), (32.04, 0.07), (32.16, 0.0)]


def steve_base(c):
    p = Vector(kf(c, S_PATH))
    return p.lerp(R.STEVE_DODGE.to_2d(), R._cruise((c - LEAVE) / (THERE - LEAVE))) if c > LEAVE else p


def _sway(c):
    """His weight going from foot to foot (uneven), while he has nowhere to go: -1..1."""
    w = ss(28.40, 28.60, c) * (1 - ss(30.30, 30.50, c)) + ss(33.00, 33.12, c) * (1 - ss(33.18, 33.30, c))
    return w * (0.75 * math.sin(6.9 * (c - 28.4)) + 0.25 * math.sin(11.3 * (c - 28.4) + 0.8))


def steve_xy(c):
    push = _blow(c, PUSH_A, PUSH_Z, _rush(c, 31.60, 31.74, 1.5))
    return steve_base(c) + U * push + Vector((0.035, 0.0)) * _sway(c)


S_YAW = [(27.70, -90), (27.95, -50), (28.28, -34), (28.50, -45), (28.74, -36), (28.98, -47), (29.26, -46), (29.40, -31), (29.80, -42),
         (30.31, -46), (30.75, -74), (31.20, -100), (31.50, -104), (31.92, -104), (32.20, -78), (32.70, -80), (33.05, -103),
         (33.31, -110)]


def steve_yaw(c):
    return kf(c, S_YAW)


Z_PATH = [(28.45, (-2.05, 1.58)), (29.08, (-2.07, 1.59)), (29.30, (-1.96, 1.57)), (29.60, (-2.04, 1.58)), (30.31, (-2.04, 1.50)),
          (31.20, (-2.27, 0.66)), (31.45, (-2.31, 0.62))]
Z_HIT = S_HIT + U * 1.92                    # its place as the pickaxe meets its chest
REEL = 0.34                                 # how far it is thrown back


def z1_xy(E, c):
    if c < 31.48:
        return Vector(kf(c, [(T0, tuple(R.lunge_end().to_2d()))] + Z_PATH))      # from exactly where the film has it
    if c <= HIT + 0.02:
        return Vector(Z_PATH[-1][1]).lerp(Z_HIT, _rush(c, 31.48, HIT, 1.6))
    p0 = Z_HIT + U * REEL
    p = Z_HIT + U * (REEL * (1 - math.exp(-(c - HIT - 0.02) / 0.07)))
    x = min(1.0, max(0.0, (c - 32.10) / (33.308 - 32.10)))                       # and on after him, to the film's place
    v = (x * x / 0.6 if x < 0.3 else x - 0.15) / 0.85
    c1, c2, p3 = Vector((-2.50, 0.20)), Vector((-2.70, -0.55)), E.life_end
    w = 1 - v
    return p + p0 * (w ** 3 - 1) + c1 * (3 * w * w * v) + c2 * (3 * w * v * v) + p3 * v ** 3


Z_OFF = [(T0, 0), (28.30, 17), (30.31, 14), (30.70, -6), (31.10, -8), (31.40, 0)]      # its body, off the straight line to him


def z1_yaw(E, c):
    a = R.lunge_end().to_2d()
    y0 = FIX._yaw2(Vector(S_PATH[0][1]) - a)                                     # the film's, at both ends
    y1 = FIX._yaw2(R.ZOMBIES[1][2].to_2d() - a)
    y = y0 + R._wrap(FIX._yaw2(steve_base(c) - z1_xy(E, c)) + kf(c, Z_OFF) - y0) * ss(T0, 28.30, c)
    return y + R._wrap(y1 - y) * ss(32.35, 33.25, c)


# ------------------------------------------------------------------ zombie 1
#          lift   down   placed under the body as it is at .., this far ahead
Z_LEFT = [(27.90, 28.12, 28.30, 0.06), (28.58, 28.80, 29.00, 0.06), (29.12, 29.29, 29.30, 0.24), (29.88, 30.08, 30.25, 0.04),
          (30.66, 30.86, 31.00, 0.04), (31.18, 31.36, 31.42, -0.14), (31.80, 31.93, 32.02, -0.26), (32.24, 32.42, 32.54, 0.10),
          (32.68, 32.86, 32.97, 0.08), (33.12, 33.28, 33.30, 0.06)]
Z_RIGHT = [(28.22, 28.46, 28.60, 0.02), (29.42, 29.64, 29.75, 0.00), (30.38, 30.60, 30.72, 0.08), (30.92, 31.12, 31.25, 0.06),
           (31.52, 31.72, 31.75, 0.16), (31.99, 32.14, 32.22, 0.00), (32.46, 32.64, 32.76, 0.10), (32.90, 33.08, 33.19, 0.08)]
Z_RP = [(31.77, 7), (31.92, -5), (32.10, 2), (32.30, 7)]
# it drops onto each step and rises out of it; the lurch (29.30); gathering, the lunge (31.75); whipped back, folding again
Z_CHEST = [(T0, 16), (28.12, 26), (28.32, 17), (28.52, 25), (28.90, 21), (29.10, 15), (29.30, 27), (29.55, 22), (29.85, 15),
           (30.10, 23), (30.31, 19), (30.60, 27), (30.78, 15), (30.95, 26), (31.14, 15), (31.45, 6), (31.62, 14), (31.75, 21),
           (31.79, 20), (31.92, -20), (32.04, -13), (32.22, 10), (32.42, 25), (32.54, 15), (32.66, 24), (32.80, 14), (32.92, 22),
           (33.10, 14), (33.31, 12)]
Z_TWIST = [(28.50, 0), (28.90, 4), (29.10, -4), (29.30, 10), (29.60, -4), (29.90, 3), (30.10, 6), (30.31, 2), (30.60, 9), (30.86, -8),
           (31.12, 7), (31.45, 4), (31.75, 0), (31.79, -2), (31.92, -17), (32.20, 6), (32.50, -6), (32.75, 6), (33.00, -5), (33.30, 0)]
# its arms, measured from hanging straight down however the back moves: the near one (its right), the far one
Z_NEAR = [(T0, 50), (28.30, 76), (28.90, 80), (29.10, 70), (29.30, 86), (29.55, 80), (29.85, 70), (30.10, 82), (30.31, 76), (30.80, 70),
          (31.20, 62), (31.45, 54), (31.62, 76), (31.75, 72), (31.79, 60), (31.92, 100), (32.12, 46), (32.35, 40), (32.70, 60),
          (33.31, 60)]
Z_FAR = [(T0, 40), (28.30, 64), (28.90, 72), (29.10, 64), (29.30, 72), (29.60, 84), (29.85, 74), (30.10, 66), (30.31, 72), (30.80, 78),
         (31.20, 66), (31.45, 58), (31.62, 78), (31.75, 76), (31.79, 72), (31.92, 116), (32.12, 62), (32.35, 48), (32.70, 62),
         (33.31, 60)]
Z_OUT = [(31.20, 6), (31.60, 18), (31.79, 18), (31.92, 36), (32.20, 14), (32.50, 6)]
Z_NOD = [(31.77, 0), (31.90, -32), (32.10, -8), (32.30, 0)]


def zombie_state(E, t):
    c = clock(t)
    p, yaw = z1_xy(E, c), z1_yaw(E, c)
    return {"p": Vector((p.x, p.y, E.ground(p.x, p.y))), "yaw": yaw, "phase": None, "arms_up": 1.0, "lean": R.HUNCH,
            "lunge": 0.0, "lift": 0.0, "flail": 0.0, "glow": FIX.film_state(E, 1, t)["glow"], "life": True,
            "look": R.steve_spot(E, t) + Vector((0, 0, 1.6))}


def _z1_feet(E, c):
    def path(x):
        return z1_xy(E, x)

    def yawf(x):
        return z1_yaw(E, x)
    out = {}
    for key, s, st in (("leg_l", 1, Z_LEFT), ("leg_r", -1, Z_RIGHT)):
        pl = [FIX._spot(path, yawf, T0, 0.0, s, 0.18)] + [FIX._spot(path, yawf, r, a, s, 0.18) for _, _, r, a in st]
        out[key] = FIX._foot(pl, [(a, d) for a, d, _, _ in st], c)
    return out


def pose_zombie(E, Z, t, st):
    from mob import _n, pose_mob
    c = clock(t)
    p, yaw = st["p"].to_2d(), st["yaw"]
    rp, tw = kf(c, Z_RP), kf(c, Z_TWIST)
    chest = kf(c, Z_CHEST) + 1.2 * math.sin(3.1 * c)
    side = 0.4 * tw + 1.5 * _n(c, 1.3, 1.0)
    level, out = rp + chest, kf(c, Z_OUT)
    want = R._wrap(FIX._yaw2(steve_xy(c) - p) - yaw)
    pz = {"root_pitch": rp, "root_roll": 1.5 * _n(c, 1.9, 4.0), "chest_lean": chest, "chest_twist": tw, "chest_side": side,
          "arm_r": {"fwd": level + kf(c, Z_NEAR) + 2.5 * math.sin(5.2 * c), "out": out, "twist": 0},
          "arm_l": {"fwd": level + kf(c, Z_FAR) + 2.5 * math.sin(4.4 * c + 1.8), "out": out, "twist": 0}}
    pz.update(FIX._aim_head(rp, tw, side, chest, R._clamp(want, -62, 62), kf(c, Z_NOD), -5 + 4 * _n(c, 0.9, 2.0)))
    w = ss(33.00, 33.29, c)
    if w > 0:                                                                    # handed back to the film's own walk
        film = FIX.film_pose(E, 1, t)[0]
        pz = R.mix_pose(pz, {k: v for k, v in film.items() if k not in ("leg_l", "leg_r", "root_yaw")}, w)
    legs, bob = FIX._stand(p, yaw, pz["root_pitch"], _z1_feet(E, c))
    pz.update(legs)
    pz["root_yaw"] = yaw
    pose_mob(Z, pz)
    Z.root.location = st["p"] + Vector((0, 0, bob))
    Z.root.scale = (R.ZH / 2.0,) * 3


# ------------------------------------------------------------------ Steve
#            lift    down    under him at, ahead, how wide
S_RIGHT = [(27.735, 27.89, 27.99, 0.05, 0.16), (28.03, 28.18, 28.30, 0.12, 0.17), (28.33, 28.47, 28.60, 0.16, 0.24),
           (28.88, 29.00, 28.98, 0.20, 0.27), (29.58, 29.72, 29.90, 0.15, 0.24), (30.54, 30.72, 30.86, 0.08, 0.16),
           (30.92, 31.08, 31.30, 0.26, 0.16), (32.13, 32.32, 32.45, 0.14, 0.16), (32.55, 32.74, 32.88, 0.14, 0.18),
           (32.97, 33.11, 33.20, 0.16, 0.24)]
S_LEFT = [(27.89, 28.04, 28.15, 0.08, 0.16), (28.19, 28.33, 28.55, -0.14, 0.23), (28.60, 28.72, 28.72, -0.09, 0.26),
          (29.29, 29.42, 29.50, -0.18, 0.24), (29.86, 30.00, 30.10, -0.14, 0.23), (30.34, 30.52, 30.70, 0.00, 0.18),
          (30.73, 30.90, 31.05, -0.10, 0.18), (31.12, 31.28, 31.30, -0.30, 0.18), (31.93, 32.11, 32.24, -0.14, 0.18),
          (32.34, 32.53, 32.66, -0.14, 0.18), (32.76, 32.94, 33.05, -0.16, 0.24)]


def _steve_feet(c):
    out = {}
    for key, s, st, a0 in (("foot_sl", -1, S_RIGHT, 0.06), ("foot_sr", 1, S_LEFT, -0.08)):
        pl = [FIX._spot(steve_base, steve_yaw, 27.70, a0, s, 0.20)]
        pl += [FIX._spot(steve_base, steve_yaw, r, a, s, w) for _, _, r, a, w in st]
        pos, up, _ = FIX._foot(pl, [(x[0], x[1]) for x in st], c)
        turn = [(27.70, steve_yaw(27.70))]                                       # a planted foot keeps its heading too
        for lift, down, r, _, _ in st:
            turn += [(lift, turn[-1][1]), (down, steve_yaw(r))]
        out[key] = (pos, up, kf(c, turn) + s * 12, s)
    return out


# each channel: up to the wind-up, and from the blow on (_blow joins them: hips, then chest, then arm)
CHEST_A = [(T0, 4), (27.95, 16), (28.20, 12), (28.45, -8), (28.60, -3), (28.74, 3), (28.98, -8), (29.26, -5), (29.37, -24), (29.55, -17),
           (29.85, -7), (30.10, -9), (30.31, -10), (30.50, -16), (30.75, -12), (30.95, -16), (31.20, -8), (31.45, -14), (31.66, -18)]
CHEST_Z = [(31.75, 21), (31.80, 23), (31.88, 27), (32.06, -4), (32.25, -12), (32.60, -6), (33.00, -12), (33.30, -7)]
TWIST_A = [(T0, -6), (27.95, -14), (28.15, 8), (28.45, -10), (28.74, 14), (28.98, -10), (29.26, -8), (29.37, 10), (29.60, 2), (30.00, -8),
           (30.31, -8), (30.75, -14), (31.20, 0), (31.45, 22), (31.66, 30)]
TWIST_Z = [(31.76, -20), (31.88, -26), (32.08, -8), (32.30, -18), (32.70, -16), (33.10, -4), (33.30, 0)]
# - is to his left: away from zombie 1
SIDE_A = [(T0, 0), (27.95, -4), (28.15, 5), (28.45, -3), (28.74, -6), (28.98, 4), (29.26, 1), (29.37, -12), (29.60, -7), (30.00, 2),
          (30.31, 0), (30.55, -5), (30.80, 4), (31.20, 0), (31.66, -4)]
SIDE_Z = [(31.76, 3), (31.90, 5), (32.10, 0), (32.35, -5), (32.60, 5), (32.85, -4), (33.30, 0)]
HIPS_A = [(T0, 0.10), (27.90, 0.20), (28.05, 0.12), (28.20, 0.20), (28.35, 0.14), (28.50, 0.22), (28.74, 0.15), (29.00, 0.22), (29.26, 0.17),
          (29.38, 0.28), (29.60, 0.21), (29.95, 0.17), (30.31, 0.19), (30.50, 0.13), (30.70, 0.20), (30.90, 0.14), (31.10, 0.20),
          (31.30, 0.25), (31.66, 0.24)]
HIPS_Z = [(31.76, 0.24), (31.86, 0.27), (32.05, 0.18), (32.20, 0.13), (32.32, 0.20), (32.50, 0.13), (32.70, 0.20), (32.95, 0.15),
          (33.12, 0.24), (33.30, 0.20)]
#          fwd, out, elbow, twist: his left arm, with the pickaxe (the camera's side)
PICK_A = [(T0, (18, 32, 25, 0)), (28.00, (30, 14, 60, 6)), (28.25, (18, 10, 52, 12)), (28.50, (18, 8, 62, 18)), (28.74, (10, 9, 50, 14)),
          (28.98, (24, 8, 64, 18)), (29.26, (20, 8, 62, 18)), (29.36, (58, 6, 66, 22)), (29.58, (50, 6, 64, 20)), (29.95, (28, 8, 60, 18)),
          (30.31, (30, 8, 60, 18)), (30.75, (44, 8, 60, 16)), (31.18, (46, 10, 54, 14)), (31.42, (130, 12, 50, 4)),
          (31.58, (162, 12, 34, 0)), (31.66, (168, 12, 38, 0))]
PICK_Z = [(31.79, (84, 4, 6, -8)), (31.88, (66, 6, 12, -6)), (32.08, (36, 8, 56, 16)), (32.40, (44, 8, 58, 18)), (32.90, (32, 9, 56, 16)),
          (33.30, (30, 14, 42, 4))]
#          ... his right arm: tucked in out of its reach; out in front for balance in the wind-up, thrown back by the blow
FREE_A = [(T0, (30, 25, 40, 0)), (27.95, (-15, 22, 60, 0)), (28.15, (32, 18, 70, 0)), (28.40, (5, 18, 96, 4)), (28.74, (14, 18, 84, 0)),
          (28.98, (0, 13, 114, 6)), (29.26, (4, 13, 110, 6)), (29.36, (-6, 16, 126, 8)), (29.60, (6, 15, 116, 6)), (30.00, (4, 14, 106, 6)),
          (30.31, (8, 16, 100, 4)), (30.75, (26, 24, 80, 0)), (31.18, (20, 20, 80, 0)), (31.50, (44, 16, 50, 0)), (31.66, (46, 16, 48, 0))]
FREE_Z = [(31.77, (-18, 24, 40, 0)), (31.90, (-26, 28, 34, 0)), (32.10, (12, 24, 90, 0)), (32.40, (4, 18, 104, 4)), (32.90, (10, 16, 100, 4)),
          (33.30, (18, 15, 66, 0))]
# the pickaxe in his chest's own frame (his left, his back, up): across him in the guard ...
GUARD = [(28.98, (-0.62, -0.10, 0.76)), (29.36, (-0.48, -0.15, 0.86)), (29.70, (-0.62, -0.10, 0.76))]
FLAT = (-0.2, 0.95, 0.1)
# ... and in the swing: 0 points ahead, 90 up, 180 back over his shoulder
PHI_A = [(31.18, 100), (31.42, 122), (31.58, 164), (31.66, 172)]
PHI_Z = [(31.79, 57), (31.88, 38), (32.08, 75)]
MOUTH = [(T0, 0.45), (28.45, 0.40), (28.74, 0.52), (28.98, 0.42), (29.26, 0.42), (29.36, 0.72), (29.70, 0.50), (31.20, 0.46), (31.62, 0.52),
         (31.75, 0.70), (32.00, 0.58), (33.30, 0.46)]


def _arm_w(c):
    return _rush(c, 31.645, HIT, 2.0)


def grip(E, c, arm):
    """The pickaxe turned in his fist to where it should point (FIX.grip's sum, with this moment's angles). FIX.grip has just
    put it back into the film's grip, which it leaves at the first cut and is in again at the last."""
    fwd, out, elbow, twist = arm
    a = FIX._rot(FIX.Z, -twist) @ FIX._rot(FIX.X, -fwd) @ FIX._rot(FIX.Y, -out) @ FIX._rot(FIX.X, -elbow)

    def frame(d, n):
        d = Vector(d).normalized()
        n = (Vector(n) - d * d.dot(Vector(n))).normalized()
        return Matrix((d, n, d.cross(n))).transposed()
    phi = math.radians(_blow(c, PHI_A, PHI_Z, _arm_w(c)))
    sw = ss(31.18, 31.40, c) * (1 - ss(31.92, 32.10, c))
    tool = Vector(kf(c, GUARD)).lerp(Vector((0.1, -math.cos(phi), math.sin(phi))), sw)
    flat = Vector(FLAT).lerp(Vector((-1, 0, 0)), sw)
    d0 = Vector((0.0, -math.cos(math.radians(25)), math.sin(math.radians(25))))  # as props.hold leaves it: up=25, face=60
    n0 = Quaternion(d0, math.radians(-60)) @ Vector((-1, 0, 0))
    q = (a.to_matrix().transposed() @ frame(tool, flat) @ frame(d0, n0).transposed()).to_quaternion()
    if q.w < 0:
        q.negate()
    q = Quaternion((1, 0, 0, 0)).slerp(q, ss(T0, 28.10, c) * (1 - ss(32.95, 33.28, c)))
    fist = Matrix.Translation(E.pick_home[0])
    E.pick.matrix_basis = fist @ q.to_matrix().to_4x4() @ fist.inverted() @ E.pick.matrix_basis


def _look(E, t, c, p, yaw):
    """(the way to what he watches, how much of it his head turns; his eyes do the rest), from the way his body faces."""
    def to(q):
        return R._wrap(FIX._yaw2(Vector((q.x, q.y)) - p) - yaw)
    # at zombie 1: in the respawn shot his head stays half open to us
    want = to(z1_xy(E, c))
    turn = R._clamp(want, -65, 65) * (lerp(0.38, 1.0, ss(30.32, 30.70, c)) - 0.35 * ss(32.05, 32.30, c))
    noob = ss(28.66, 28.75, c) * (1 - ss(28.90, 28.98, c)) + ss(29.86, 29.96, c) * (1 - ss(30.12, 30.21, c))
    other = ss(32.34, 32.43, c) * (1 - ss(32.66, 32.75, c)) + ss(32.98, 33.06, c) * (1 - ss(33.20, 33.28, c))
    for w, q in ((noob, E.pad_at), (other, FIX.film_state(E, 2, t)["p"])):
        if w > 0:
            x = to(q)
            want, turn = lerp(want, x, w), lerp(turn, R._clamp(x, -62, 62), w)
    return want, turn, noob


def steve(E, t):
    """(place, yaw, pose, face)"""
    from ep09_new import SF
    c = clock(t)
    p, yaw = steve_xy(c), steve_yaw(c)
    wh, wc, wa = _rush(c, 31.60, 31.73, 1.5), _rush(c, 31.62, 31.745, 1.7), _arm_w(c)
    calm = 1 - ss(31.15, 31.35, c) * (1 - ss(32.05, 32.25, c))
    sway = _sway(c)
    chest = _blow(c, CHEST_A, CHEST_Z, wc) + calm * (1.8 * math.sin(9.2 * c) + 0.5 * math.sin(44 * c))      # breathing hard
    side = _blow(c, SIDE_A, SIDE_Z, wc) + 2.5 * sway
    twist = _blow(c, TWIST_A, TWIST_Z, wh)
    free, pick = _blow(c, FREE_A, FREE_Z, wc), _blow(c, PICK_A, PICK_Z, wa)
    names = ("fwd", "out", "elbow", "twist")
    pz = {"root_yaw": 0, "chest_lean": chest, "chest_side": side, "chest_twist": twist,
          "arm_sl": dict(zip(names, free)), "arm_sr": dict(zip(names, pick))}
    want, turn, noob = _look(E, t, c, p, yaw)
    pz.update(FIX._aim_head(0, twist, side, chest, turn, 0.15 * chest - 4 * (1 - noob), 0.4 * side))
    grip(E, c, pick)
    f, l_ = FIX._axes(yaw)
    k_ = R.STEVE_FOOT
    drop = _blow(c, HIPS_A, HIPS_Z, wh) + 0.012 * abs(sway)
    for key, (pos, up, fyaw, s) in _steve_feet(c).items():
        rel = pos - p
        x, y, z = rel.dot(l_) - s * 0.125, -rel.dot(f), 0.16 * up
        drop = max(drop, 0.75 - math.sqrt(max(0.1, 0.745 ** 2 - x * x - y * y)) - z)       # his legs always reach the grass
        pz[key] = {"x": x * k_, "y": y * k_, "z": z * k_, "yaw": R._clamp(R._wrap(fyaw - yaw), -35, 35), "pitch": 8 * up}
    pz["hips_drop"] = drop * k_
    shock = ss(29.28, 29.36, c) * (1 - ss(29.55, 29.85, c)) + ss(31.45, 31.60, c) * (1 - ss(32.00, 32.30, c))
    face = dict(SF["scared"])
    face.update({"both_to": 0.36, "both_tm": 0.40, "both_ti": 0.36, "both_ps": 0.6 - 0.08 * shock, "bb_raise": 0.45 + 0.12 * shock,
                 "m_o": kf(c, MOUTH) + 0.03 * math.sin(9.2 * c), "both_px": R._clamp(0.0145 * (want - turn), -0.85, 0.85),
                 "both_py": 0.05})
    return Vector((p.x, p.y, E.ground(p.x, p.y))), yaw, pz, face


# ------------------------------------------------------------------ the clearing breathes
SWAY = 0.04                                 # metres, at the tips


def build(E):
    """A second copy of the plants, the only one that can sway: it takes the film's place while `on`, so that every other
    second renders the film's own mesh. Two shapes, a quarter turn apart, make one slow wave over the meadow."""
    E.life_end = FIX.film_state(E, 1, R.b("notice") - 1e-3)["p"].to_2d()
    src = E.W.plants
    ob = src.copy()
    ob.data = src.data.copy()
    ob.name = "plants_sway"
    E.sc.collection.objects.link(ob)
    ob.hide_render = True
    n = len(ob.data.vertices)
    co = np.empty(3 * n, dtype=np.float32)
    ob.data.vertices.foreach_get("co", co)
    co = co.reshape(n, 3)
    H = E.W.H
    # how high above its block of ground (the attribute "top" starts again in the upper half of the tall grass)
    base = np.array([H.get((math.floor(x), math.floor(y)), z) for x, y, z in co.tolist()], dtype=np.float32)
    w = np.clip((co[:, 2] - base) / 1.2, 0.0, 1.0) * SWAY
    ph = 0.9 * co[:, 0] + 0.6 * co[:, 1]
    ob.shape_key_add(name="Basis", from_mix=False)
    E.sway_keys = []
    for name, wave in (("sway_a", np.cos(ph)), ("sway_b", np.sin(ph))):
        kb = ob.shape_key_add(name=name, from_mix=False)
        kb.slider_min, kb.slider_max = -1.0, 1.0
        q = co.copy()
        q[:, 0] += 0.92 * w * wave
        q[:, 1] += 0.39 * w * wave
        kb.data.foreach_set("co", q.ravel())
        kb.value = 0.0
        E.sway_keys.append(kb)
    E.sway = ob
    E.drift = [(o, o.location.copy()) for o in E.W.particles if o.name.startswith("falling_leaf")]


def scenery(E, t):
    live = on(E, t)
    E.sway.hide_render = not live
    E.W.plants.hide_render = live
    dt = t - R.b("respawn")
    if live:
        a, g = 2.1 * dt, 4.7 * dt
        E.sway_keys[0].value = (math.cos(a) + 0.35 * math.sin(g + 1.0)) / 1.35
        E.sway_keys[1].value = (math.sin(a) + 0.35 * math.cos(g)) / 1.35
    for i, (o, home) in enumerate(E.drift):
        if live:
            o.location = home + Vector(((0.16 + 0.05 * i) * dt + 0.06 * math.sin(1.9 * dt + i), -0.05 * dt, -(0.20 - 0.04 * i) * dt))
        else:
            o.location = home


# ------------------------------------------------------------------ checking (no render)
def report(E, near=0.06):
    """Every second frame of the moment (EP2_LIFECHECK=1 with the usual command line): where the two are, and what is closer
    than `near` metres to what (negative: inside), the stone included. The pickaxe counts as Steve."""
    bpy = R.bpy
    for f in range(math.ceil(R.b("respawn") * R.FPS), math.ceil(R.b("notice") * R.FPS), 2):
        t = E.frame_t = f / R.FPS
        R.apply(E, t)
        close = [x for x in FIX.clearances(E, near) if not x[2].startswith("portal")]
        dg = bpy.context.evaluated_depsgraph_get()
        inv = E.pillar.matrix_world.inverted()
        pts = [(o.name, E.S.holder.matrix_world, o) for o in E.S.rig.all_objects if o.type == "MESH" and not o.hide_render]
        pts += [(o.name, Matrix(), o) for o in E.Z[1].boxes.values()]
        for name, m, o in pts:
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            best = min((max(abs(x) - 0.5 for x in inv @ (m @ (ev.matrix_world @ v.co))) for v in me.vertices), default=9.0)
            ev.to_mesh_clear()
            if best < near:
                close.append((round(best, 3), name, "stone"))
        s, z = E.S.holder.location, E.Z[1].root.location
        print(f"LIFE {t:.3f} Steve ({s.x:.2f}, {s.y:.2f}) zombie 1 ({z.x:.2f}, {z.y:.2f})", close, flush=True)
