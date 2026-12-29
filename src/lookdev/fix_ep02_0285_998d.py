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
# the fight runs straight across the wide picture, north of zombie 2's way: he is seen from the side, the pickaxe
# between them against the bright portal
S_HIT = Vector((-0.16, 0.42))               # where he plants himself, clear of the stone (x 0.5 on)
Z_READY = Vector((-2.36, 0.81))             # zombie 1 as it gathers: out of reach of him
U = (Z_READY - S_HIT).normalized()          # from him to it
# the gap he has in the respawn shot is narrow: he keeps close to the stone, the left of it belongs to zombie 1's arms
S_PATH = [(27.70, (0.45, 2.20)), (28.42, (-0.10, 1.05)), (28.80, (-0.10, 1.05)), (28.98, (-0.02, 1.06)), (29.26, (-0.03, 1.05)),
          (29.40, (0.00, 1.04)), (30.00, (-0.04, 1.02)), (30.31, (-0.04, 1.02)), (31.00, tuple(S_HIT))]
LEAVE, THERE = 31.94, 33.12                 # away again, to where the film has him
# his weight along U: back over the rear foot, thrown into the blow, carried over the front foot, back
PUSH_A = [(31.25, 0.0), (31.55, -0.05), (31.66, -0.06)]
PUSH_Z = [(31.75, 0.10), (31.80, 0.13), (31.86, 0.15), (31.93, 0.14), (32.08, 0.05), (32.18, 0.0)]


def steve_base(c):
    p = Vector(kf(c, S_PATH))
    return p.lerp(R.STEVE_DODGE.to_2d(), R._cruise((c - LEAVE) / (THERE - LEAVE))) if c > LEAVE else p


def _sway(c):
    """His weight going from foot to foot (uneven), while he has nowhere to go: -1..1."""
    w = ss(28.40, 28.60, c) * (1 - ss(30.30, 30.50, c)) + ss(33.00, 33.12, c) * (1 - ss(33.18, 33.30, c))
    return w * (0.75 * math.sin(6.9 * (c - 28.4)) + 0.25 * math.sin(11.3 * (c - 28.4) + 0.8))


def steve_xy(c):
    push = _blow(c, PUSH_A, PUSH_Z, _rush(c, 31.60, 31.74, 1.5))
    return steve_base(c) + U * push + Vector((0.055, 0.0)) * _sway(c)


# side on to us in the gap (he is narrow there); round to the Noob with his whole body, twice
S_YAW = [(27.70, -90), (27.95, -50), (28.28, -40), (28.46, -64), (28.60, -64), (28.71, -36), (28.87, -36), (28.97, -62), (29.26, -62),
         (29.38, -56), (29.80, -61), (29.94, -42), (30.12, -42), (30.24, -62), (30.31, -62), (30.65, -88), (31.00, -112), (31.30, -97), (31.66, -94),
         (31.75, -97), (31.93, -97), (32.20, -76), (32.70, -78), (33.05, -103), (33.31, -110)]


def steve_yaw(c):
    return kf(c, S_YAW)


# it stays in at the edge for the Noob's whole line; having missed, it staggers back towards the portal and stands there in
# the wide shot, in the gap between zombie 2 and him, until it comes at him in a run as he winds up
Z_PATH = [(28.45, (-1.92, 1.55)), (29.08, (-1.94, 1.55)), (29.28, (-1.93, 1.55)), (29.42, (-1.93, 1.55)), (29.90, (-1.96, 1.55)),
          (30.31, (-2.12, 1.72)), (30.60, (-2.10, 1.95)), (30.88, (-2.08, 1.96)), (31.48, tuple(Z_READY))]
Z_HIT = S_HIT + U * 1.88                    # its place as the pickaxe meets its chest
REEL = 0.37                                 # how far it is thrown back


def z1_xy(E, c):
    if c < 31.52:
        return Vector(kf(c, [(T0, tuple(R.lunge_end().to_2d()))] + Z_PATH))      # from exactly where the film has it
    if c <= HIT:
        return Z_READY.lerp(Z_HIT, _rush(c, 31.52, HIT, 1.6))
    p0 = Z_HIT + U * REEL
    p = Z_HIT + U * (REEL * (1 - math.exp(-(c - HIT) / 0.06)))                   # at once: fastest as it is hit
    x = min(1.0, max(0.0, (c - 32.04) / (33.308 - 32.04)))                       # and on after him, to the film's place
    v = (x * x / 0.6 if x < 0.3 else x - 0.15) / 0.85
    c1, c2, p3 = Vector((-2.42, 0.35)), Vector((-2.72, -0.50)), E.life_end
    w = 1 - v
    return p + p0 * (w ** 3 - 1) + c1 * (3 * w * w * v) + c2 * (3 * w * v * v) + p3 * v ** 3


Z_OFF = [(T0, 0), (28.30, 17), (30.31, 14), (30.60, 30), (30.95, 30), (31.22, -15), (31.42, -5),
         (31.55, 0)]                        # its body, off the straight line to him: side on to us by the portal, then the way it runs


def z1_yaw(E, c):
    a = R.lunge_end().to_2d()
    y0 = FIX._yaw2(Vector(S_PATH[0][1]) - a)                                     # the film's, at both ends
    y1 = FIX._yaw2(R.ZOMBIES[1][2].to_2d() - a)
    y = y0 + R._wrap(FIX._yaw2(steve_base(c) - z1_xy(E, c)) + kf(c, Z_OFF) - y0) * ss(T0, 28.30, c)
    return y + R._wrap(y1 - y) * ss(32.35, 33.25, c)


# ------------------------------------------------------------------ zombie 1
#          lift   down   placed under the body as it is at .., this far ahead
Z_LEFT = [(27.90, 28.12, 28.30, 0.06), (28.58, 28.80, 29.00, 0.06), (29.12, 29.29, 29.30, 0.24), (29.88, 30.08, 30.25, 0.04),
          (30.56, 30.74, 30.85, 0.04), (31.02, 31.17, 31.27, 0.04), (31.32, 31.44, 31.50, -0.12), (31.78, 31.91, 32.00, -0.28), (32.24, 32.42, 32.54, 0.10),
          (32.68, 32.86, 32.97, 0.08), (33.12, 33.28, 33.30, 0.06)]
Z_RIGHT = [(28.22, 28.46, 28.60, 0.02), (29.42, 29.64, 29.75, 0.00), (30.36, 30.54, 30.65, 0.02), (30.86, 31.01, 31.12, 0.06),
           (31.18, 31.31, 31.40, 0.06), (31.54, 31.72, 31.75, 0.16), (31.99, 32.14, 32.22, 0.00), (32.46, 32.64, 32.76, 0.10), (32.90, 33.08, 33.19, 0.08)]
Z_RP = [(31.75, 7), (31.80, 0), (31.90, -7), (32.10, 2), (32.30, 7)]
# it drops onto each step and rises out of it; the lurch (29.28-29.42: its face comes in at the edge after its hands);
# gathering, the lunge (31.75); whipped back at once, folding again
Z_CHEST = [(T0, 16), (28.12, 26), (28.32, 20), (28.50, 29), (28.90, 28), (29.08, 23), (29.28, 38), (29.42, 36), (29.65, 26), (29.85, 24),
           (30.10, 27), (30.31, 19), (30.60, 25), (30.78, 14), (30.95, 24), (31.14, 13), (31.45, 4), (31.62, 13), (31.75, 21),
           (31.79, -4), (31.90, -26), (32.02, -16), (32.22, 10), (32.42, 25), (32.54, 15), (32.66, 24), (32.80, 14), (32.92, 22),
           (33.10, 14), (33.31, 12)]
Z_TWIST = [(28.30, 0), (28.50, 5), (28.90, 4), (29.08, -6), (29.28, 14), (29.42, 13), (29.65, -4), (29.90, 3), (30.10, 7), (30.31, 2),
           (30.60, 8), (30.86, -8), (31.12, 7), (31.45, 4), (31.75, 2), (31.79, -12), (31.90, -20), (32.20, 6), (32.50, -6), (32.75, 6),
           (33.00, -5), (33.30, 0)]
# its arms, measured from hanging straight down however the back moves: the near one (its right), and the far one, a little
# higher. Both reach at him below its face in the respawn shot, so that hands and eyes read apart; hanging while it stands
# by the portal, up again as it runs at him; beaten down and outwards by the pickaxe
Z_NEAR = [(T0, 40), (28.30, 58), (28.90, 63), (29.08, 56), (29.28, 64), (29.42, 64), (29.70, 56), (29.90, 62), (30.31, 34), (30.60, 18),
          (31.02, 14), (31.25, 34), (31.50, 46), (31.65, 72), (31.75, 64), (31.79, 28), (31.92, 62), (32.12, 40), (32.35, 40), (32.70, 60),
          (33.31, 60)]
Z_FAR = [(T0, 46), (28.30, 72), (28.90, 77), (29.08, 70), (29.28, 68), (29.42, 68), (29.70, 74), (29.90, 77), (30.31, 40), (30.60, 24),
         (31.02, 18), (31.25, 40), (31.50, 50), (31.65, 76), (31.75, 68), (31.79, 40), (31.92, 84), (32.12, 52), (32.35, 46), (32.70, 62),
         (33.31, 60)]
Z_OUT = [(31.20, 6), (31.60, 22), (31.75, 24), (31.79, 42), (31.92, 50), (32.20, 16), (32.50, 6)]
Z_NOD = [(31.75, 0), (31.79, -16), (31.88, -34), (32.08, -8), (32.28, 0)]


def zombie_state(E, t):
    c = clock(t)
    p, yaw = z1_xy(E, c), z1_yaw(E, c)
    # its eyes flare as in the film when it goes for him: they light its own hands at the dark edge of the respawn shot
    glow = lerp(FIX.film_state(E, 1, t)["glow"], 9.0, ss(27.95, 28.40, c) * (1 - ss(29.92, 30.28, c)))
    return {"p": Vector((p.x, p.y, E.ground(p.x, p.y))), "yaw": yaw, "phase": None, "arms_up": 1.0, "lean": R.HUNCH,
            "lunge": 0.0, "lift": 0.0, "flail": 0.0, "glow": glow, "life": True,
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
          "arm_r": {"fwd": level + kf(c, Z_NEAR) + 2.5 * math.sin(5.2 * c), "out": min(out, 30.0), "twist": 0},     # (zombie 2's side)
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
S_RIGHT = [(27.735, 27.89, 27.99, 0.05, 0.16), (28.03, 28.18, 28.30, 0.12, 0.17), (28.33, 28.47, 28.58, 0.10, 0.20),
           (28.86, 28.98, 29.05, 0.05, 0.18), (29.28, 29.50, 29.55, 0.12, 0.20), (30.02, 30.14, 30.25, 0.10, 0.22),
           (30.48, 30.62, 30.72, 0.08, 0.16), (30.82, 30.97, 31.00, 0.08, 0.16), (31.20, 31.36, 31.30, 0.46, 0.12),
           (32.13, 32.32, 32.45, 0.14, 0.16), (32.55, 32.74, 32.88, 0.14, 0.18), (32.97, 33.11, 33.20, 0.16, 0.24)]
S_LEFT = [(27.89, 28.04, 28.15, 0.08, 0.16), (28.19, 28.33, 28.55, -0.02, 0.24), (28.64, 28.76, 29.05, -0.02, 0.18),
          (29.60, 29.72, 29.85, -0.04, 0.22), (30.33, 30.47, 30.56, 0.00, 0.18), (30.64, 30.79, 31.00, -0.10, 0.18),
          (31.02, 31.17, 31.30, -0.40, 0.12), (31.95, 32.11, 32.24, -0.14, 0.18),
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
# in the gap: crouched at zombie 1 (28.5), round to the Noob (28.8), reared up a step away (29.0), thrown back (29.38)
CHEST_A = [(T0, 4), (27.95, 16), (28.20, 12), (28.46, 12), (28.60, 9), (28.74, 4), (28.87, 2), (28.98, -14), (29.24, -11), (29.36, -23),
           (29.44, -21), (29.65, -8), (29.82, 7), (30.10, 0), (30.31, -8), (30.50, -16), (30.75, -10), (30.95, -14), (31.20, -4),
           (31.45, -14), (31.66, -20)]
CHEST_Z = [(31.75, 28), (31.80, 31), (31.86, 32), (31.93, 30), (32.10, -4), (32.25, -12), (32.60, -6), (33.00, -12), (33.30, -7)]
TWIST_A = [(T0, -6), (27.95, -14), (28.15, 8), (28.46, -12), (28.60, -12), (28.71, 28), (28.87, 28), (28.97, -6), (29.26, -8), (29.37, 6),
           (29.60, 0), (29.80, -8), (29.94, 22), (30.12, 22), (30.24, -8), (30.31, -8), (30.70, -12), (31.10, 0), (31.45, 24), (31.66, 32)]
# (no further round in the blow: his back would hide it)
TWIST_Z = [(31.76, -8), (31.92, -14), (32.10, -8), (32.30, -18), (32.70, -16), (33.10, -4), (33.30, 0)]
# - is to his left: away from zombie 1
SIDE_A = [(T0, 0), (27.95, -4), (28.15, 5), (28.46, 6), (28.60, 6), (28.74, -6), (28.98, -9), (29.26, -6), (29.37, -11), (29.60, -4),
          (29.82, 7), (30.10, -5), (30.31, 0), (30.55, -5), (30.80, 4), (31.20, 0), (31.66, -4)]
SIDE_Z = [(31.76, 3), (31.90, 5), (32.10, 0), (32.35, -5), (32.60, 5), (32.85, -4), (33.30, 0)]
# in the wide stance (31.36-31.93) his hips sink only as far as the feet pull them: with less, his legs are straight and open
# like a pair of compasses; with more, both knees bend forward and fill the gap between them
HIPS_A = [(T0, 0.10), (27.90, 0.20), (28.05, 0.12), (28.20, 0.20), (28.33, 0.16), (28.48, 0.30), (28.60, 0.29), (28.74, 0.15),
          (28.87, 0.13), (28.98, 0.06), (29.24, 0.09), (29.38, 0.22), (29.48, 0.25), (29.65, 0.14), (29.82, 0.27), (30.05, 0.14),
          (30.31, 0.20), (30.48, 0.13), (30.64, 0.20), (30.82, 0.13), (31.00, 0.18), (31.36, 0.10), (31.66, 0.10)]
HIPS_Z = [(31.76, 0.12), (31.92, 0.16), (32.06, 0.20), (32.20, 0.13), (32.32, 0.20), (32.50, 0.13), (32.70, 0.20), (32.95, 0.15),
          (33.12, 0.24), (33.30, 0.20)]
#          fwd, out, elbow, twist: his left arm, with the pickaxe (the camera's side)
PICK_A = [(T0, (18, 32, 25, 0)), (28.00, (30, 14, 60, 6)), (28.25, (18, 10, 52, 12)), (28.46, (-14, 6, 95, 14)), (28.60, (-14, 6, 95, 14)),
          (28.74, (2, 14, 32, 0)), (28.87, (2, 14, 32, 0)), (28.98, (24, 6, 72, 16)), (29.24, (22, 6, 72, 16)), (29.36, (40, 6, 62, 20)),
          (29.46, (38, 6, 64, 20)), (29.68, (28, 8, 60, 16)), (29.94, (10, 10, 48, 10)), (30.12, (12, 10, 50, 10)), (30.31, (24, 8, 70, 18)),
          (30.75, (14, 8, 84, 14)), (31.08, (24, 8, 76, 12)), (31.40, (130, 12, 50, 4)), (31.56, (164, 12, 32, 0)),
          (31.66, (169, 12, 36, 0))]
# the blow is held a moment where it landed before he recovers
PICK_Z = [(31.79, (90, 4, 6, 2)), (31.84, (88, 4, 6, 2)), (31.93, (72, 6, 12, 0)), (32.12, (36, 8, 56, 16)), (32.40, (44, 8, 58, 18)),
          (32.90, (32, 9, 56, 16)), (33.30, (30, 14, 42, 4))]
#          ... his right arm: tucked in out of its reach; out in front for balance in the wind-up, thrown back by the blow
FREE_A = [(T0, (30, 25, 40, 0)), (27.95, (-15, 22, 60, 0)), (28.15, (32, 18, 70, 0)), (28.46, (-8, 13, 118, 4)), (28.60, (-8, 13, 118, 4)),
          (28.74, (16, 24, 52, 0)), (28.87, (16, 24, 52, 0)), (28.98, (-6, 13, 114, 6)), (29.26, (-4, 13, 112, 6)), (29.36, (-10, 18, 126, 8)),
          (29.60, (2, 15, 116, 6)), (30.00, (4, 16, 90, 4)), (30.31, (2, 16, 104, 4)), (30.75, (6, 18, 98, 2)), (31.10, (12, 18, 90, 0)),
          (31.50, (28, 22, 72, 0)), (31.66, (30, 22, 70, 0))]
FREE_Z = [(31.77, (-18, 24, 40, 0)), (31.90, (-26, 28, 34, 0)), (32.10, (12, 24, 90, 0)), (32.40, (4, 18, 104, 4)), (32.90, (10, 16, 100, 4)),
          (33.30, (18, 15, 66, 0))]
# the pickaxe in his chest's own frame (his left, his back, up): upright in front of him in the guard, never
# across his face; forgotten, pointing ahead, while he looks at the Noob ...
GUARD = [(28.46, (-0.20, 0.12, 0.97)), (28.60, (-0.20, 0.12, 0.97)), (28.74, (-0.10, -0.80, 0.50)), (28.87, (-0.10, -0.80, 0.50)),
         (28.98, (-0.18, -0.05, 0.98)), (29.24, (-0.18, -0.05, 0.98)), (29.36, (-0.10, -0.28, 0.95)), (29.46, (-0.10, -0.28, 0.95)),
         (29.70, (-0.25, -0.10, 0.96)), (30.31, (-0.40, -0.05, 0.91))]
FLAT = (0.10, 0.97, 0.10)                   # its head turned a little edge on to us: narrow, clear of the zombie's hands and his face
# ... and in the swing: 0 points ahead, 90 up, 180 back over his shoulder
PHI_A = [(31.12, 100), (31.40, 122), (31.56, 164), (31.66, 172)]
PHI_Z = [(31.79, 63), (31.84, 60), (31.93, 44), (32.12, 75)]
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
    sw = ss(31.12, 31.36, c) * (1 - ss(31.96, 32.14, c))
    tool = Vector(kf(c, GUARD)).lerp(Vector((0.03, -math.cos(phi), math.sin(phi))), sw)
    flat = Vector(FLAT).lerp(Vector((-1, 0, 0)).lerp(Vector((-0.88, -0.45, 0)), _arm_w(c)), sw)      # its flat side to us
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
    # at zombie 1: in the respawn shot his face stays open to us, more so in the flinch, and his eyes stay on it
    want = to(z1_xy(E, c))
    us = lerp(0.42, 0.56, ss(29.26, 29.34, c) * (1 - ss(29.55, 29.75, c))) * (1 - ss(30.32, 30.60, c))
    turn = R._clamp(want + us * (to(Vector((1.6, -6.6))) - want), -65, 65) * (1 - 0.35 * ss(32.05, 32.30, c))
    noob = ss(28.60, 28.69, c) * (1 - ss(28.88, 28.96, c)) + ss(29.84, 29.93, c) * (1 - ss(30.12, 30.21, c))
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
        kick = 0.16 if s < 0 and 29.28 < c < 29.50 else 0.0                      # the flinch: his front foot comes right up
        x, y, z = rel.dot(l_) - s * 0.125, -rel.dot(f), (0.16 + kick) * up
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
