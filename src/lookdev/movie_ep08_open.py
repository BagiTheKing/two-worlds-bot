"""Movie Ep8 v3: the opening (0 to the dissolve into the memory), re-animated after the creator's notes on the v2
playblast ("the movements are weird ... when they fell ... when he's removing the plants, it didn't seem like he was
removing them"). The reference is chapter 1 v10: big in frame, low cameras near the eyes, clean backgrounds, one idea
per shot, and every move with its anticipation, its contact and its follow-through.

What is new here, against v2:
  - Steve's feet are planted on the grass in world space (his rig has foot controls): a walk lands each foot on its
    step sound and it stays put until it lifts; nothing slides. The landing drives into a deep crouch, a hand on the
    grass, and back up, the head last.
  - Real gravity: both fall out of the warp on ballistic arcs and land on the sound's two hits (0.95, 1.2).
  - The Noob's walk and run keep the stance foot on the ground (his body drops as his rigid legs swing).
  - The vines are strands, not rigid sticks: each hangs from the lintel; the hand pushes into them, grabs a bunch, the
    strands run from the lintel to the fist and hang on below it; the bunch is swept to the column's edge and
    draped there; the outer clusters are crowded aside; leaves drop.
  - The hand goes where the vines are: Steve's arms are solved (IK) onto the vines and the column at key times
    (measured once per shard), and eased between.
"""
import math
import random

import bpy
from mathutils import Euler, Vector

import ep10_p6_fall as P6
import movie_ep00 as M
from ep10_entrance import FPS, PORTAL_AT, lerp, ss

B = M.B


def b(name, i=0):
    return B[name][i]


# ------------------------------------------------------------------ easing
def sss(a, c, x):
    """Smootherstep (no jerk at either end)."""
    if c == a:
        return 1.0 if x >= c else 0.0
    u = min(1.0, max(0.0, (x - a) / (c - a)))
    return u * u * u * (u * (6 * u - 15) + 10)


def kf(t, keys, ease=sss):
    """Eased steps through keys [(time, value)]; holds before the first and after the last."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, va), (c, vc) in zip(keys, keys[1:]):
        if t < c:
            return va + (vc - va) * ease(a, c, t)
    return keys[-1][1]


def kfv(t, keys):
    """kf for Vectors."""
    if t <= keys[0][0]:
        return Vector(keys[0][1])
    for (a, va), (c, vc) in zip(keys, keys[1:]):
        if t < c:
            return Vector(va).lerp(Vector(vc), sss(a, c, t))
    return Vector(keys[-1][1])


def pulse(t, at, w):
    return math.exp(-((t - at) / w) ** 2)


def noise(t, f, seed):
    return math.sin(t * f + seed) * 0.6 + math.sin(t * f * 2.31 + seed * 1.7) * 0.3 + math.sin(t * f * 4.07 + seed * 2.9) * 0.1


def blink(t, at, d=0.06):
    return 1.0 - 0.95 * math.exp(-((t - at) / d) ** 2)


def yaw_to(a, c):
    return math.degrees(math.atan2(c[0] - a[0], -(c[1] - a[1])))


def wrap(d):
    return (d + 180) % 360 - 180


def merge(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out[k] = dict(out.get(k, {}), **v) if isinstance(v, dict) else v
    return out


def mixf(a, c, u):
    return {k: lerp(a.get(k, 0.0), c.get(k, 0.0), u) for k in set(a) | set(c)}


# ------------------------------------------------------------------ places (metres; the ground is flat at z 0 here)
LAND_S = Vector((-0.75, 1.55, 0))         # Steve lands (his feet)
LAND_N = Vector((0.95, 2.65, 0))           # v4: the Noob's feet once he is up (he lies in profile to the low camera, head toward Steve)
NOOB_YAW_FALL = 75.0                      # his facing as he falls: the body lands across the low camera
NOOB_WATCH = Vector((1.25, 1.8, 0))   # v4: where he backs off to and watches Steve: clear of him, through the opening
NOOB_AWAY = Vector((1.7, -0.9, 0))      # v3c: where he wanders off to: fully behind the right column from the vine shot
VS = Vector((0.0, 3.86, 0))               # Steve before the opening (its front face y 4.5; vines at y 4.62)
VS_R, VS_L = Vector((0.38, 3.9, 0)), Vector((-0.38, 3.9, 0))
VS_RG, VS_LG = Vector((0.06, 3.9, 0)), Vector((-0.06, 3.9, 0))   # in front of the bunch for the grab   # his weight shifted for each pull
NOOB_SEE = Vector((1.65, 2.35, 0))        # the Noob, come running up behind Steve's right
OPEN_C = Vector((0.0, 4.62, 2.3))         # the middle of the opening
VINE_Y = 4.42                             # the vines hang down the frame's front face (y 4.5)
STEVE_SCALE = 0.6221                      # the holder's scale (rig units -> metres)

# Steve's foot controls, measured (probe, 2026-12-18): a control offset (x, y) in the idle pose moves the foot by
# A @ (x, y) in his body frame; z moves it by 0.622 z. The feet stand at REST in the body frame.
_A = ((0.803, 0.177), (-0.200, 0.703))
_DET = _A[0][0] * _A[1][1] - _A[0][1] * _A[1][0]
_AI = ((_A[1][1] / _DET, -_A[0][1] / _DET), (-_A[1][0] / _DET, _A[0][0] / _DET))
REST = {"sl": (-0.189, 0.015), "sr": (0.192, -0.003)}


def feet_pose(loc, yaw, fw, pitch=None):
    """The foot controls that put each foot at its world point fw[side] (the body at loc, facing yaw)."""
    out = {}
    c, s = math.cos(math.radians(-yaw)), math.sin(math.radians(-yaw))
    for side, F in fw.items():
        dx, dy = F.x - loc.x, F.y - loc.y
        bx, by = c * dx - s * dy - REST[side][0], s * dx + c * dy - REST[side][1]
        d = {"x": _AI[0][0] * bx + _AI[0][1] * by, "y": _AI[1][0] * bx + _AI[1][1] * by, "z": (F.z - loc.z) / 0.622}
        if pitch and side in pitch:
            d["pitch"] = pitch[side]
        out["foot_" + side] = d
    return out


def body_axes(yaw):
    """(forward, right) unit vectors in the ground plane for a body facing yaw (0 = -y)."""
    r = math.radians(yaw)
    f = Vector((math.sin(r), -math.cos(r), 0))
    return f, Vector((-f.y, f.x, 0)) * -1          # right = his own right


# ------------------------------------------------------------------ Steve's walk (feet planted)
class StevePath:
    """A walk from p0 to p1: the feet land on the given times (the sound's steps) and stay put while planted; the
    body rides between them (eased out of the start, into the stop); the last step closes the stance."""

    def __init__(self, p0, p1, steps, lead="sr", start=None, y0=None, y1=None, width=0.19, bow=0.0):
        self.p0, self.p1, self.steps = Vector(p0), Vector(p1), list(steps)
        self.d = (self.p1 - self.p0)
        self.D = self.d.length
        self.u = self.d.normalized()
        self.bow = bow                               # v5c: a sideways curve (metres, + = to his left), 0 at both ends
        self.yaw = yaw_to(self.p0, self.p1)
        self.y0 = self.yaw if y0 is None else y0
        self.y1 = self.yaw if y1 is None else y1
        self.t0 = steps[0] - 0.42 if start is None else start
        self.t1 = steps[-1] + 0.12
        self.lead = lead
        self.width = width
        side = Vector((-self.u.y, self.u.x, 0))      # left of the path
        n = len(steps)
        self.marks = {"sl": [], "sr": []}            # (time, world point) per foot, in order
        r0 = body_axes(self.y0)[1]
        self.marks["sl"].append((-1e9, self.p0 + r0 * 0.19))
        self.marks["sr"].append((-1e9, self.p0 - r0 * 0.19))
        foot = lead
        for k, ts in enumerate(steps):
            if k == n - 1:                           # the closing step: beside the other foot
                s_ = self.D
            else:
                s_ = min(self.D, self.s(ts) + 0.2)
            lat = (1 if foot == "sr" else -1) * width * 0.5     # sr is his left: left of the path
            r1 = body_axes(self.y1)[1] if k >= n - 2 else None
            if r1 is not None and k >= n - 2:
                pt = self.p1 + (-r1 if foot == "sr" else r1) * 0.19
            else:
                pt = self.p0 + self.u * s_ + side * (lat + self.bend(s_))
            self.marks[foot].append((ts, pt))
            foot = "sl" if foot == "sr" else "sr"

    def s(self, t):
        """The body's distance along the path: a trapezoid speed profile (0.35 s to speed up, 0.3 s to stop)."""
        T = self.t1 - self.t0
        if t <= self.t0:
            return 0.0
        if t >= self.t1:
            return self.D
        a, c = 0.35, 0.3
        v = self.D / (T - 0.5 * a - 0.5 * c)
        x = t - self.t0
        if x < a:
            return 0.5 * v * x * x / a
        if x < T - c:
            return 0.5 * v * a + v * (x - a)
        y = T - x
        return self.D - 0.5 * v * y * y / c

    def moving(self, t):
        return ss(self.t0 - 0.05, self.t0 + 0.25, t) * (1 - ss(self.t1 - 0.2, self.t1 + 0.1, t))

    def bend(self, s_):
        return self.bow * math.sin(math.pi * max(0.0, min(1.0, s_ / self.D)))

    def body(self, t):
        s_ = self.s(t)
        return self.p0 + self.u * s_ + Vector((-self.u.y, self.u.x, 0)) * self.bend(s_)

    def bend_yaw(self, t):
        """The yaw change from following the curve (0 without a bow)."""
        if not self.bow:
            return 0.0
        s_ = max(0.0, min(self.D, self.s(t)))
        sl = self.bow * math.pi / self.D * math.cos(math.pi * s_ / self.D)
        tg = self.u + Vector((-self.u.y, self.u.x, 0)) * sl
        return wrap(math.degrees(math.atan2(tg.x, -tg.y)) - self.yaw)

    def feet(self, t):
        out, lifted = {}, {}
        for side, ms in self.marks.items():
            out[side], lifted[side] = ms[0][1].copy(), 0.0
            for (ta, pa), (tb, pb) in zip(ms, ms[1:]):
                lift_t = max(ta + 0.05, tb - 0.4)            # the foot leaves as the body passes over it
                if t < lift_t:
                    out[side] = pa.copy()
                    break
                if t < tb:
                    u = sss(lift_t, tb, t)
                    p = pa.lerp(pb, u)
                    p.z = 0.11 * math.sin(math.pi * min(1.0, (t - lift_t) / (tb - lift_t)))
                    out[side], lifted[side] = p, math.sin(math.pi * u)
                    break
                out[side] = pb.copy()
        return out, lifted

    def pose(self, t):
        """(loc, yaw, pose dict) for this time; arms swing against the legs; the hips dip on each contact."""
        loc = self.body(t)
        k = self.moving(t)
        yaw = lerp(self.y0, self.yaw, ss(self.t0 - 0.2, self.t0 + 0.3, t))
        yaw = yaw + self.bend_yaw(t) * k
        yaw = lerp(yaw, self.y1, ss(self.t1 - 0.45, self.t1 + 0.1, t))
        fw, lifted = self.feet(t)
        f, _ = body_axes(yaw)
        sw = max(-1.0, min(1.0, ((fw["sl"] - fw["sr"]).dot(f)) / 0.42))     # + = his right foot ahead
        contact = sum(pulse(t, ts + 0.05, 0.09) for ts in self.steps)
        acc = pulse(t, self.t0 + 0.25, 0.22)                                # leaning into the first step
        dec = pulse(t, self.t1 - 0.05, 0.18)                                # and back off the last
        pz = {"hips_drop": (0.07 + 0.07 * min(1.0, contact)) * k,
              "chest_lean": (5 + 7 * acc - 6 * dec) * k + 2 * dec,
              "chest_twist": 7 * sw * k,
              "head_turn": -5 * sw * k,
              "arm_sl": {"fwd": -24 * sw * k + 4, "out": 6, "elbow": 14 + 14 * max(0.0, -sw) * k},
              "arm_sr": {"fwd": 24 * sw * k + 4, "out": 6, "elbow": 14 + 14 * max(0.0, sw) * k}}
        pitch = {s_: -18 * lifted[s_] for s_ in ("sl", "sr")}
        pz.update(feet_pose(loc, yaw, fw, pitch))
        return loc, yaw, pz


# ------------------------------------------------------------------ the Noob's legs
def noob_stride(phase, amp):
    """Rigid R6 legs: (pose, drop) - the body drops so the stance foot stays on the grass."""
    th = amp * math.sin(phase)
    pz = {"leg_sl": {"fwd": th}, "leg_sr": {"fwd": -th}, "arm_sl": {"fwd": -0.9 * th, "out": 6},
          "arm_sr": {"fwd": 0.9 * th, "out": 6}}
    return pz, th


def noob_drop(E, th):
    L = getattr(E.N, "leg_len", 0.9)
    return -L * (1 - math.cos(math.radians(th)))


# ------------------------------------------------------------------ the arm IK (keys solved once, eased between)
def _pose_steve_only(E, loc, yaw, pz):
    from pose import pose
    from ep09_new import flat, unflat
    sp = flat(E.lib["idle (Benly 2.2)"])
    sp.update(flat(pz))
    pose(E.S.arm, unflat(sp))
    E.S.holder.rotation_euler = (0, 0, math.radians(yaw))
    E.S.holder.location = loc
    bpy.context.view_layer.update()


def _ik_cache():
    import json
    import os
    path = os.environ.get("EP8_IK_CACHE")
    if not path:                       # the solved keys, committed (read only): render machines skip the solve
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "movie", "ep08", "ik_cache.json")
        try:
            return None, json.load(open(here))
        except (OSError, ValueError):
            return None, {}
    try:
        return path, json.load(open(path))
    except (OSError, ValueError):
        return path, {}


def solve_arm(E, loc, yaw, pz, side, target, x0=(60.0, 10.0, 20.0)):
    """The arm angles (fwd, out, elbow) that put the hand at target; cached by input when EP8_IK_CACHE is set
    (local test runs only)."""
    import json
    path, cache = _ik_cache()
    key = json.dumps([side, [round(v, 3) for v in loc], round(yaw, 2), [round(v, 3) for v in target],
                      json.dumps(pz, sort_keys=True, default=lambda o: round(o, 3))])
    if key in cache:
        return cache[key][0], cache[key][1]
    x, err = _solve_arm(E, loc, yaw, pz, side, target, x0)
    if path:
        cache[key] = [x, err]
        json.dump(cache, open(path, "w"))
    return x, err


def _minimize(f, x0):
    """scipy's Nelder-Mead where it is installed; otherwise a plain pattern search (render machines)."""
    try:
        from scipy.optimize import minimize
    except ImportError:
        x, fx, step = list(x0), f(x0), 16.0
        while step > 0.3:
            better = False
            for i in range(len(x)):
                for d in (step, -step):
                    y = list(x)
                    y[i] += d
                    fy = f(y)
                    if fy < fx:
                        x, fx, better = y, fy, True
            if not better:
                step /= 2
        return x
    return list(minimize(f, list(x0), method="Nelder-Mead", options={"xatol": 0.3, "fatol": 1e-6, "maxiter": 160}).x)


def _solve_arm(E, loc, yaw, pz, side, target, x0):

    def f(x):
        q = merge(pz, {"arm_" + side: {"fwd": x[0], "out": x[1], "elbow": min(140.0, max(0.0, x[2]))}})
        _pose_steve_only(E, loc, yaw, q)
        h = P6._steve_hand(E.S, side)
        return (h - target).length ** 2 + 2e-7 * (x[1] ** 2 + x[2] ** 2) + 4e-5 * max(0.0, -x[1] - 55) ** 2 \
            + 2e-5 * max(0.0, x[0] - 120) ** 2 + 1e-3 * max(0.0, -x[2]) ** 2   # no flat floor under a straight elbow

    best = None
    for start in (list(x0), [55.0, -15.0, 70.0]):                      # two starts: the last key's pose, a bent arm
        r = _minimize(f, start)
        if best is None or f(r) < f(best):
            best = r
    r = best
    return [float(r[0]), float(r[1]), float(min(140.0, max(0.0, r[2])))], math.sqrt(max(0.0, f(r)))


# ------------------------------------------------------------------ the vine strands
VTOP = 4.62
GRAB_Z = 1.3                               # v3c: his shoulder is at 1.37 m, his arm 0.6 m: chest height, in reach
VCX = (-0.62, -0.21, 0.21, 0.62)          # four clusters of four strands: one closed curtain, its seam in the middle
NSTR = 4


def vine_material(leaves):
    """The hanging vines a darker, bluer green than the oak leaves and moss of the frame, so the curtain reads as
    its own thing in front of them."""
    m = bpy.data.materials.get("e8_vines") or leaves.copy()
    m.name = "e8_vines"
    nt = m.node_tree
    bs = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bs is not None and bs.inputs["Base Color"].is_linked and "vine_tint" not in nt.nodes:
        src = bs.inputs["Base Color"].links[0].from_socket
        mix = nt.nodes.new("ShaderNodeMix")
        mix.name = "vine_tint"
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs[7].default_value = (0.52, 0.78, 0.5, 1.0)
        nt.links.new(src, mix.inputs[6])
        nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
    return m


def build_vines(E, col, leaves):
    """Four clusters of three strands hanging in the opening from the lintel; each cluster one mesh whose cells are
    moved every frame (a strand is a chain of leaf cubes)."""
    from movie_ep08 import _cubes
    rnd = random.Random(8)
    E.vclusters = []
    leaves = vine_material(leaves)
    for k, cx in enumerate(VCX):
        strands = []
        cells = []
        # v3e: a front row of four strands and a back row of three in their gaps (7 cm behind): the curtain is
        # thick enough that nothing behind it shows through the leaves' holes (his face read as glasses and a hat)
        rows = [(i - (NSTR - 1) / 2, 0.0) for i in range(NSTR)] + [(i - (NSTR - 2) / 2, 0.07) for i in range(NSTR - 1)]
        for so, dy in rows:
            x = cx + 0.1 * so + rnd.uniform(-0.015, 0.015)
            n = rnd.randint(25, 28) - (1 if dy else 0)            # down to ~1.1 m, just over the sill
            st = {"x": x, "y": VINE_Y + dy + rnd.uniform(-0.03, 0.03), "n": n, "step": 0.128, "first": len(cells),
                  "jit": [(rnd.uniform(-0.025, 0.025), rnd.uniform(-0.025, 0.025), rnd.uniform(0.85, 1.12)) for _ in range(n)],
                  "ph": rnd.uniform(0, 6.28), "so": so}
            for j in range(n):
                cells.append((x, st["y"], VTOP - st["step"] * j, st["jit"][j][2]))
            strands.append(st)
        ob = _cubes(f"vines_{k}_mesh", cells, 0.13, leaves, col)
        base = [v.co.copy() for v in ob.data.vertices]
        cent = [Vector(c[:3]) for c in cells]
        E.vclusters.append({"ob": ob, "strands": strands, "base": base, "cent": cent, "cx": cx})
    # loose leaves that fall when a bunch is torn aside
    E.vleaves = [_cubes(f"vleaf_{i}", [(0, 0, 0)], 0.07, leaves, col) for i in range(14)]
    for o in E.vleaves:
        o.location = (0, 0, -300)


def _bez(a, c, h, u):
    return a * (1 - u) ** 2 + c * 2 * u * (1 - u) + h * u * u


def vine_state(E, t):
    """Per cluster: None (hanging free) or (grab point, how much it is held 0..1, the bunch tightness)."""
    st = {}
    for k, (g0, g1, rel, side) in E.pulls.items():
        if t < g0:
            continue
        if t < rel:
            st[k] = ("held", side, sss(g0, g0 + 0.2, t))
        else:
            st[k] = ("hooked", side, 1.0)
    return st


V_G = 9.81
V_YANK = 4.5                                        # v5: the yank's speed: the curtain comes off the lintel already falling
V_GROUND = 0.065                                    # a leaf cell's centre lying on the grass


def _pile(p, d, over, ph):
    """A cell that would be under the grass: laid along the ground from where the chain meets it (a heap)."""
    w = 0.07 * math.sin(over * 6.0 + ph)
    side = Vector((-d.y, d.x, 0))
    q = Vector((p.x, p.y, V_GROUND)) + d * (over * 0.55) + side * w
    q.z = V_GROUND + 0.09 * abs(math.sin(over * 2.2 + ph))
    return q


def _detach_t(E, S):
    """v4: the curtain rips off the lintel from his fists outward (a zipper), on the big yank."""
    return E.vt["rip"] + 0.02 + 0.06 * abs(S["x"])          # v5: the whole curtain at once (outer ones 2 frames later)


def vines_now(E, t, past, burn):
    """v4: the curtain is ripped DOWN: he grips it at its seam and tugs (it holds: the strands stretch toward him,
    then spring back), regrips higher, and yanks it down with his whole body: the strands tear off the lintel
    from the seam outward; the middle ones come down in his fists, the outer ones drop in a heap at the frame's
    foot; he flings the two fistfuls aside onto the grass. Nothing of it hangs in the opening after."""
    if past or burn >= 0.999:
        for C in E.vclusters:
            C["ob"].hide_render = True
        for o in E.vleaves:
            o.location = (0, 0, -300)
        return
    hands = getattr(E, "hands", {})
    T = E.vt
    for k, C in enumerate(E.vclusters):
        ob = C["ob"]
        ob.hide_render = False
        me = ob.data
        cos = [0.0] * (len(me.vertices) * 3)
        s_ = max(1e-3, 1 - burn)
        sd = 1.0 if k >= 2 else -1.0
        side = "sl" if k >= 2 else "sr"
        inner = k in (1, 2)
        H = hands.get(side)
        if t >= T["rel"]:                                              # flung: the fistful flies on, lands, slides
            dt = t - T["rel"]
            H0 = Vector(E.rel_hand[side])
            v = Vector((sd * 1.7, -0.2, 2.1))                          # v5: up and out: the fistfuls fly clear
            tl_ = (v.z + math.sqrt(v.z * v.z + 2 * V_G * max(0.0, H0.z - 0.3))) / V_G
            tt = min(dt, tl_)
            H = H0 + v * tt + Vector((0, 0, -0.5 * V_G * tt * tt))
            if dt > tl_:
                H = H + Vector((v.x, v.y, 0)) * 0.25 * (1 - math.exp(-(dt - tl_) / 0.12))
        for si, S in enumerate(C["strands"]):
            so = S.get("so", si - (NSTR - 1) / 2)
            ph = S["ph"]
            A = Vector((S["x"], S["y"], VTOP))
            td = _detach_t(E, S)
            gi = max(3, min(S["n"] - 1, round((VTOP - 1.62) / S["step"])))      # the cell in his fist
            dpile = Vector((0.25 * sd * (1 if inner else 0.4) + 0.1 * math.sin(ph), -1.0, 0)).normalized()
            hold = 0.0
            if inner and H is not None and t >= T["grip"]:
                # v5b: he grabs a fistful at the seam; the rest of the cluster is drawn in more slowly (bowing
                # toward his fist), all of it in his fist by the yank (it was all snatched in 3 frames: half the
                # curtain seemed to vanish)
                seam = so * (1.0 if k == 1 else -1.0)
                w0 = 0.3 + 0.6 * max(0.0, min(1.0, (seam + 1.5) / 3.0))
                if si >= NSTR:
                    w0 *= 0.8
                w = lerp(w0, 1.0, sss(T["set"] - 0.25, T["rip"], t))
                hold = sss(T["grip"], T["grip"] + 0.35, t) * w
            sway = Vector((0.025 * math.sin(t * 1.3 + ph), 0.02 * math.sin(t * 0.9 + ph * 2), 0))
            Hs = None
            if H is not None and hold > 0:
                Hs = H + Vector((0.03 * so, 0.02 * so + 0.07, -0.02 * so))     # v5: in front of his fist (the lens side)
            for j in range(S["n"]):
                jx, jy, sc = S["jit"][j]
                jit = Vector((jx, jy, 0))
                if t < td:
                    free = A + jit + Vector((0, 0, -S["step"] * j)) + sway * (j / S["n"]) ** 1.5
                    if Hs is None:
                        p = free
                        for h in hands.values():                       # a hand pushing into hanging strands
                            d = p - h
                            if d.length < 0.17:
                                p = p + d.normalized() * (0.17 - d.length) * 0.9
                    else:                                              # held at the lintel and in his fist: stretched
                        dd = (Hs - A).length
                        Lg = gi * S["step"]
                        sag = max(0.0, Lg - dd) * 0.5
                        Cc = (A + Hs) / 2 + Vector((0, 0, -sag))
                        if j <= gi:
                            p = _bez(A, Cc, Hs, j / gi) + jit * 0.6
                        else:
                            p = Hs + jit + Vector((0, 0, -S["step"] * (j - gi)))
                        p = free.lerp(p, hold)
                else:
                    dt = t - td
                    if Hs is not None:                                 # torn off: hanging from his fist both ways
                        Pa, ga = Hs, gi
                    else:                                              # torn off: the free strand drops
                        Pa = A + jit + Vector((0, 0, -V_YANK * dt - 0.5 * V_G * dt * dt))   # yanked: already moving
                        ga = 0
                    ztop = VTOP - V_YANK * dt - 0.5 * V_G * dt * dt
                    wob = Vector((0.05 * math.sin(dt * 9 + ph), 0.03 * math.sin(dt * 7 + ph), 0)) * math.exp(-dt / 0.5)
                    if j >= ga:
                        d = (j - ga) * S["step"]
                        p = Pa + jit + Vector((0, 0, -d)) + wob * min(1.0, d)
                    else:
                        d = (ga - j) * S["step"]
                        hup = max(0.0, min(ga * S["step"], ztop - Pa.z))
                        if d <= hup:
                            p = Pa + jit * 0.6 + Vector((0, 0, d))
                        else:
                            p = Pa + jit + Vector((0.07 * sd, 0.05, hup - (d - hup))) + wob * min(1.0, d)
                    if p.z < V_GROUND:
                        p = _pile(p, dpile, V_GROUND - p.z, ph + j * 0.1)
                i0 = S["first"] + j
                c0 = C["cent"][i0]
                for v in range(8):
                    bv = C["base"][i0 * 8 + v]
                    q = p + (bv - c0) * s_
                    cos[(i0 * 8 + v) * 3:(i0 * 8 + v) * 3 + 3] = (q.x, q.y, q.z)
        me.vertices.foreach_set("co", cos)
        me.update()
    # leaves knocked loose as it tears off the lintel
    rnd = random.Random(31)
    for i, o in enumerate(E.vleaves):
        sd = 1.0 if i % 2 == 0 else -1.0
        t0 = T["rip"] + 0.04 + 0.02 * (i // 2)
        dt = t - t0
        x0 = Vector((sd * rnd.uniform(0.05, 0.85), VINE_Y + 0.05, rnd.uniform(3.6, 4.5)))
        if 0 <= dt < 2.4 and burn < 0.5:
            v = Vector((sd * rnd.uniform(0.0, 0.3), rnd.uniform(0.05, 0.35), 0))
            fall = 1.0 * dt
            p = x0 + v * dt + Vector((0.08 * math.sin(dt * 7 + i), 0, -fall))
            if p.z < 0.02:
                p.z = 0.02
            o.location = p
            o.rotation_euler = (dt * 5 + i, dt * 3, dt * 4)
        else:
            o.location = (0, 0, -300)


def C_X(k):
    return VCX[k]


# ------------------------------------------------------------------ grass puffs on the landings
def build_puffs(E, col, mat):
    from movie_ep08 import _cubes
    E.puffs = [_cubes(f"puff_{i}", [(0, 0, 0)], 0.05, mat, col) for i in range(24)]


def puffs_now(E, t, past):
    rnd = random.Random(44)
    hits = [(b("tumble") + 0.35, LAND_S, 0.9), (b("tumble") + 0.6, E.noob_flat_at, 1.2)]
    for i, o in enumerate(E.puffs):
        th, at, k = hits[i % 2]
        v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized() * rnd.uniform(0.6, 1.4) * k
        v.z = rnd.uniform(1.0, 2.2) * k
        dt = t - th
        if past or not (0 <= dt < 0.6):
            o.location = (0, 0, -300)
            continue
        p = Vector(at) + Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 0.05)) + v * dt + Vector((0, 0, -4.9 * dt * dt))
        p.z = max(0.02, p.z)
        o.location = p
        o.scale = ((1 - dt / 0.6) * 1.3 + 0.2,) * 3
        o.rotation_euler = (dt * 9 + i, dt * 7, 0)


# ------------------------------------------------------------------ the opening's shots and times
CAM1 = Vector((0.85, -1.75, 0.62))        # the arrival: low over the (cleared) grass
G_DROP = 9.81


def t_land_s():
    return b("tumble") + 0.35            # the sound's heavy step: Steve's feet on the grass


def t_land_n():
    return b("tumble") + 0.6             # the sound's thud: the Noob's belly-flop


WALK_STEPS = None


def walk_steps():
    w = b("walk")
    return [w + 0.15 + k * (1.7 / 4) for k in range(5)]


def open_shots():
    return [("arrive", 0.0), ("push", t_land_n() + 0.6), ("spot", gu_times()["plant"] + 0.4), ("walk", b("walk") + 0.02),
            ("vines", b("vines") - 1.2),
            ("noob_see", b("scramble")), ("stare", b("stare") + 0.2)]


Y_LAND = None


def steve_yaw_land():
    return 80.0                                    # toward the Noob: in profile to the low camera


def noob_yaw_fall():
    """v4: he lies (and gets up) in profile to the arrival camera, head toward Steve, turned a little to the lens:
    the sprawl and the push read in silhouette (head-on, both arms ahead of him read as a T)."""
    return yaw_to(LAND_N, LAND_N + Vector((-1.0, -0.38, 0)))


LIE_BACK = 0.85                                    # v3e: replaced by the get-up's measured hop (prepare_open)


def noob_lie_at():
    """Where his feet are while he lies face down: back from LAND_N by exactly what the get-up (the drag and the
    frog hop) carries them, so that he stands on LAND_N."""
    return LAND_N - body_axes(noob_yaw_fall())[0] * LIE_BACK


def gu_times():
    """v3e: the get-up's beats: the heave (chest up, arms sweeping round), the slam (hands down), the pike (hips
    up), the frog hop (feet in under him), the roll up onto his feet (pop1: upright, into the stumble)."""
    # v4: slower and on screen only up to the push (the cut to Steve at "spot" is on the push); the pike, the
    # hop and the roll up happen off screen (we hear them), ending as the walk shot finds him on his feet
    # v5: one beat at a time (the reviewer: the lift, the fist and the push ran together in a few frames): the head
    # comes up, holds (dazed, a blink), flops back down; a breath; the hands come in and plant; the push, on screen
    # for 0.4 s before the cut to Steve (the fist thump is gone: one beat too many for the shot)
    g = {"hu": t_land_n() + 0.66, "hd": t_land_n() + 1.12, "fist": t_land_n() + 1.12,
         "a0": t_land_n() + 1.3, "plant": t_land_n() + 1.44, "slam": t_land_n() + 1.86}
    # v5: he holds the push-up (catching his breath) while we are on Steve; the pike, the hop and the roll up
    # come in the walk shot, where we see him get to his feet behind Steve
    # v5c: the hop, the landing and the roll up each get their own beat (the reviewer: in v5b he went from the
    # grass to standing in three frames): the pike now comes sooner (off screen, on Steve: we hear it), the walk
    # shot opens on the hop, the feet land under him with his weight on them, a held crouch (his head comes up, a
    # breath), then the roll up past upright, the stumble step on the cut (the shot can't hold longer: Steve walks
    # into the lens)
    g["pk0"] = g["slam"] + 0.2
    g["pk"] = g["pk0"] + 0.28
    g["hop1"] = g["pk"] + 0.26
    g["rs0"] = g["hop1"] + 0.18
    g["pop1"] = g["rs0"] + 0.42
    return g


def _ang(a, c):
    """A limb's world angle (degrees) pointing from a to c in the (s, z) plane: 0 straight down, 90 forward."""
    return math.degrees(math.atan2(c[0] - a[0], -(c[1] - a[1])))


def _ang_up(a, c):
    """The torso's pitch from upright (degrees, forward positive) for a torso from a (pelvis) to c (shoulders)."""
    return math.degrees(math.atan2(c[0] - a[0], c[1] - a[1]))


def _circ(P, r1, H, r2):
    """The point at r1 from P and r2 from H, on the left of P->H (above it, for a body facing +s)."""
    dx, dz = H[0] - P[0], H[1] - P[1]
    dd = max(1e-6, math.hypot(dx, dz))
    d = min(max(dd, abs(r1 - r2) + 1e-4), r1 + r2 - 1e-4)
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, r1 * r1 - a * a))
    ex, ez = dx / dd, dz / dd
    return (P[0] + a * ex - h * ez, P[1] + a * ez + h * ex)


def _hip_off(E, rx, yaw):
    """The pelvis relative to the root (his feet) for a body pitched rx and turned yaw."""
    from mathutils import Euler as _Eu
    return _Eu((math.radians(rx), 0, math.radians(yaw))).to_matrix() @ Vector((0, 0, getattr(E.N, "leg_len", 0.9)))


def steve_turn_yaw():
    return steve_yaw_land()


# ------------------------------------------------------------------ Steve
def steve_vine_body(E, t):
    """v5: before the opening, his feet planted where the walk left them, square to the curtain (the idle's twist
    taken out: he read side-on): he reaches up and grips the curtain at its seam; tugs back (it holds; he leans
    back on it, shaking); lets it give, rises onto his toes and regrips higher; then yanks it down with his whole
    weight, sitting back (not toward the lens: his head no longer jumps at us); the curtain comes down off the
    lintel through his fists; he swings the two fistfuls out to the sides and lets them fly, straightens, and looks
    up into the cleared frame."""
    T = E.vt
    reach = ss(T["lift"], T["inn"], t) * (1 - ss(T["rip"], T["rip"] + 0.15, t))
    tug = ss(T["grip"] + 0.05, T["tug"], t) * (1 - ss(T["tug"] + 0.05, T["give"], t))
    up = ss(T["give"], T["set"], t) * (1 - ss(T["rip"], T["rip"] + 0.12, t))
    rip = sss(T["rip"], T["down"], t) * (1 - sss(T["rel"], T["rel"] + 0.5, t))
    fl = ss(T["down"], T["rel"], t) * (1 - ss(T["rel"] + 0.1, T["rel"] + 0.55, t))
    after = ss(T["rel"] + 0.2, T["rel"] + 0.8, t)
    shake = math.sin(t * 2 * math.pi * 7.0) * tug
    loc = VS + Vector((0.012 * shake, -0.07 * tug + 0.02 * up - 0.05 * rip, 0))
    pz = {"chest_lean": 6 * reach - 12 * tug + 4 * up - 8 * rip + 4 * fl + 1.5 * shake,
          "chest_side": 2.0 * shake, "chest_twist": 14.0, "head_turn": 3 * shake,
          "head_nod": -12 * reach - 4 * tug - 10 * up + 12 * rip - 6 * fl - 8 * after,
          "hips_drop": 0.03 + 0.04 * tug - 0.03 * up + 0.16 * rip}
    pz.update(feet_pose(loc, 180.0, E.vine_feet))
    return loc, 180.0, pz


def steve_arm_keys(E):
    """v5: both hands at once, as targets: in at the curtain's seam, the grip, the tug back (it holds), the give,
    the regrip high, the yank down (the curtain comes off the lintel), the swing out to the sides with the two
    fistfuls, the release up and out, then the arms down. None keys take the relaxed arm."""
    T = E.vt
    keys = {}
    for side, sx, lag in (("sl", 1.0, 0.0), ("sr", -1.0, 0.03)):
        V = lambda x, y, zz: Vector((sx * x, y, zz))
        keys[side] = [(T["lift"] + lag, None), (T["inn"] + lag, V(0.16, 4.33, 1.5)), (T["grip"], V(0.17, 4.33, 1.48)),
                      (T["tug"], V(0.2, 4.06, 1.36)), (T["give"], V(0.19, 4.2, 1.44)), (T["set"], V(0.16, 4.28, 1.74)),
                      (T["rip"], V(0.18, 4.26, 1.66)), (T["down"], V(0.26, 4.1, 1.22)), (T["fling"], V(0.5, 3.98, 1.2)),
                      (T["rel"], V(0.66, 3.9, 1.5)), (T["rel"] + 0.6 + lag, None)]
    return keys


RELAX_ARM = {"fwd": 4.0, "out": 5.0, "elbow": 14.0}


def arm_from_keys(E, side, t):
    ks = E.arm_ik.get(side)
    if not ks or t <= ks[0][0] or t >= ks[-1][0]:
        return None
    for (ta, va), (tb, vb) in zip(ks, ks[1:]):
        if t < tb:
            u = sss(ta, tb, t)
            return {"fwd": lerp(va[0], vb[0], u), "out": lerp(va[1], vb[1], u), "elbow": lerp(va[2], vb[2], u)}
    return None


def prepare_open(E):
    """Once per shard: the walk, the vine pulls' times and the arm keys solved onto the vines and the columns, the
    landing hand on the grass, the Noob's leg length."""
    # the Noob's leg (pelvis height over the feet)
    from noob import pose_noob
    pose_noob(E.N, {})
    E.N.root.location = (0, 0, 0)
    E.N.root.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    E.N.leg_len = E.N.pelvis.matrix_world.translation.z - E.N.root.matrix_world.translation.z
    # v3e: the get-up's chain, measured (rigid limbs: pelvis->shoulder T, shoulder->fingertips A) and solved once
    global LIE_BACK
    piv = E.N.arms["sl"].matrix_world.translation.copy()
    A = (P6._noob_hand(E.N, "sl") - piv).length / 0.93
    T = piv.z - E.N.leg_len
    L = E.N.leg_len
    D = 1.75                                                        # v4: the hands planted this far ahead of the feet
    gu = {"T": T, "A": A, "D": D, "drag": 0.35, "g_pk": 52.0}
    S = _circ((L, 0.0), T, (D, 0.0), A)
    gu["th_c"] = _ang_up((L, 0.0), S)
    P_pk = (gu["drag"] + L * math.cos(math.radians(gu["g_pk"])), L * math.sin(math.radians(gu["g_pk"])))
    gu["P_pk"] = P_pk
    gu["psi_pk"] = _ang(P_pk, (gu["drag"], 0.0))
    gu["th1"] = math.degrees(math.acos(max(-1.0, min(1.0, (A - L) / T))))
    gu["F1"] = D - T * math.sin(math.radians(gu["th1"]))
    E.gu = gu
    LIE_BACK = gu["F1"]
    E.n_meshes = [o for o in E.N.root.children_recursive if o.type == "MESH"]
    print("GETUP", {k: (tuple(round(x, 3) for x in v) if isinstance(v, tuple) else round(v, 3)) for k, v in gu.items()},
          "L", round(L, 3), "|Ppk-H|", round(math.hypot(D - P_pk[0], P_pk[1]), 3), "max", round(T + A, 3))
    v0 = b("vines")
    r1, r2 = b("vines") + 0.25, b("vines") + 1.3                     # the two rustles in the sound
    # v4: the grip and the tug on the first rustle (it holds); the regrip; the rip on the second
    E.vt = {"lift": v0 - 0.04, "inn": r1 - 0.06, "grip": r1 + 0.1, "tug": r1 + 0.45, "give": r1 + 0.62,
            "set": r2 - 0.18, "rip": r2 - 0.02, "down": r2 + 0.2, "fling": r2 + 0.4, "rel": r2 + 0.56}
    T = E.vt
    E.pulls = {2: (T["grip"], T["down"], T["rel"], "sl"), 1: (T["grip"], T["down"], T["rel"], "sr")}
    # v5c: he curves round the Noob crouched beside his path (his hand passed over the Noob's head)
    E.walk = StevePath(LAND_S, VS, walk_steps(), lead="sr", start=b("walk") - 0.32, y0=steve_turn_yaw(), y1=180.0,
                       bow=0.4)
    fw, _ = E.walk.feet(b("vines") + 0.2)
    E.vine_feet = fw
    # the landing: the right hand to the grass beside his foot
    E.arm_ik = {}
    akeys = steve_arm_keys(E)
    import os as _os
    if _os.environ.get("EP8_SKIP_VINE_IK"):                         # local stills of other shots only: no solve
        akeys = {sd: [(tk, None) for tk, _ in ks] for sd, ks in akeys.items()}
    for side, keys in akeys.items():
        if side == "sr" and "sl" in E.arm_ik:
            # his body is symmetric through the pull: the left arm mirrors the right one's solution at its own key
            # times (solved on its own it falls into poses 10-20 cm off the vines)
            E.arm_ik["sr"] = [(tk, x) for (tk, _), (_, x) in zip(keys, E.arm_ik["sl"])]
            continue
        out, prev = [], [80.0, 5.0, 40.0]
        for tk, tgt in keys:
            if tgt is None:
                out.append((tk, [RELAX_ARM["fwd"], RELAX_ARM["out"], RELAX_ARM["elbow"]]))
                continue
            loc, yaw, pz = steve_vine_body(E, tk)
            x, err = solve_arm(E, loc, yaw, pz, side, tgt, prev)
            prev = x
            out.append((tk, x))
            print(f"ik {side} t={tk:.2f} err={err:.3f} x={[round(v, 1) for v in x]}", flush=True)
        E.arm_ik[side] = out
    # v4: where each fist lets go of its fistful (the fling)
    E.rel_hand = {}
    loc, yaw, pz = steve_vine_body(E, E.vt["rel"])
    for side in ("sl", "sr"):
        pz["arm_" + side] = arm_from_keys(E, side, E.vt["rel"]) or RELAX_ARM
    _pose_steve_only(E, loc, yaw, pz)
    for side in ("sl", "sr"):
        E.rel_hand[side] = tuple(P6._steve_hand(E.S, side))
    # the landing crouch: the right hand on the grass
    f, r = body_axes(steve_yaw_land())
    loc = LAND_S.copy()
    pz = crouch_pose(1.0)
    pz.update(feet_pose(loc, steve_yaw_land(), land_feet()))
    tgt = LAND_S + f * 0.36 + r * 0.3 + Vector((0, 0, 0.06))
    x, err = solve_arm(E, loc, steve_yaw_land(), pz, "sl", tgt, [70.0, 15.0, 10.0])
    E.land_arm = x
    print(f"ik land err={err:.3f} x={[round(v, 1) for v in x]}", flush=True)
    f, _ = body_axes(noob_yaw_fall())
    E.noob_flat_at = noob_lie_at() + f * 0.9


def land_feet():
    f, r = body_axes(steve_yaw_land())
    return {"sl": LAND_S + r * 0.19 + f * 0.04, "sr": LAND_S - r * 0.19 - f * 0.02}


def spot_t():
    return b("walk") - 0.42                        # he sees the overgrown frame


def crouch_pose(k):
    return {"hips_drop": 0.95 * k, "chest_lean": 34 * k, "head_nod": 20 * k}


def steve_open(E, t):
    """Steve from the warp to the dissolve. Returns (loc, yaw, pose, face)."""
    from movie_ep08 import STEVE_FLAT, STEVE_GUILT, STEVE_AWE
    tl = t_land_s()
    face = dict(STEVE_FLAT)
    yl = steve_yaw_land()
    f, r = body_axes(yl)
    if t < tl:                                                    # falling out of the warp, feet first
        h = 3.4
        tf = tl - math.sqrt(2 * h / G_DROP)
        dt = max(0.0, t - tf)
        z = max(0.0, h - 0.5 * G_DROP * dt * dt)
        u = min(1.0, dt / (tl - tf))
        loc = LAND_S + Vector((0.45, -0.25, 0)) * (1 - u) + Vector((0, 0, z))
        yaw = yl + 25 * (1 - u)
        reach = ss(tl - 0.16, tl, t)                              # legs reach for the ground
        fw = {s_: p + Vector((0, 0, z)) for s_, p in land_feet().items()}
        fw["sl"] = fw["sl"] + Vector((0, 0, 0.28 * (1 - reach))) + f * 0.12 * (1 - reach)
        fw["sr"] = fw["sr"] + Vector((0, 0, 0.12 * (1 - reach)))
        pz = {"arm_sl": {"out": 62 + 22 * math.sin(t * 13), "fwd": 20 + 28 * math.sin(t * 9 + 1), "elbow": 30},
              "arm_sr": {"out": 58 + 22 * math.sin(t * 12 + 2), "fwd": 10 + 28 * math.sin(t * 8), "elbow": 30},
              "chest_lean": 10 - 14 * reach, "head_nod": -12 + 20 * reach, "hips_drop": 0.15 * (1 - reach)}
        pz.update(feet_pose(loc, yaw, fw))
        face = {"both_to": 0.25, "both_tm": 0.3, "bb_raise": 0.35, "m_o": 0.25}
        return loc, yaw, pz, face
    if t < b("walk") - 0.32:
        # the impact into a deep crouch, the right hand on the grass; a beat; up, the head last; a look round;
        # he sees the overgrown frame behind him and turns to it
        comp = sss(tl, tl + 0.12, t) * (1 - sss(tl + 0.38, tl + 0.95, t))
        settle = 0.08 * sss(tl + 0.12, tl + 0.3, t) * (1 - sss(tl + 0.38, tl + 0.8, t))
        heave = math.sin((t - tl) * 2 * math.pi * 2.6) * ss(tl + 0.1, tl + 0.2, t) * (1 - ss(tl + 0.4, tl + 0.9, t))
        k = comp - settle + 0.03 * heave
        over = pulse(t, tl + 0.98, 0.12)                           # rising past straight, then back
        pz = crouch_pose(k)
        pz["chest_lean"] = 34 * k - 5 * over + 3 * heave + 1.2 * math.sin(t * 2.1)
        # the head: down with the impact, then up and a shake (dazed) while still crouched; last to come up
        pz["head_nod"] = (20 * sss(tl, tl + 0.1, t) * (1 - sss(tl + 0.16, tl + 0.34, t)) + 4 * sss(tl + 0.34, tl + 0.6, t)
                          * (1 - sss(tl + 0.55, tl + 1.1, t)) - 7 * pulse(t, tl + 1.1, 0.12))
        pz["head_turn"] = 11 * math.sin((t - tl) * 20) * pulse(t, tl + 0.3, 0.1)
        hand = sss(tl + 0.02, tl + 0.1, t) * (1 - sss(tl + 0.4, tl + 0.7, t))
        la = E.land_arm
        push = pulse(t, tl + 0.45, 0.08)                            # he pushes off the grass with it
        pz["arm_sl"] = {"fwd": lerp(RELAX_ARM["fwd"], la[0], hand) - 10 * pulse(t, tl + 0.85, 0.1) - 8 * push,
                        "out": lerp(RELAX_ARM["out"], la[1], hand),
                        "elbow": lerp(RELAX_ARM["elbow"], la[2], hand) + 6 * hand * heave}
        bal = sss(tl, tl + 0.08, t) * (1 - sss(tl + 0.4, tl + 0.9, t))
        pz["arm_sr"] = {"fwd": 4 - 38 * bal + 8 * heave * bal, "out": 5 + 34 * bal - 8 * pulse(t, tl + 0.25, 0.08),
                        "elbow": 14 + 30 * bal}
        # v3e: never frozen while the Noob is down: he gets his breath (chest heaving), shakes out the hand that hit
        # the grass (a glance down at it), rolls that shoulder, his weight shifting foot to foot
        pant = math.sin((t - tl) * 2 * math.pi * 1.3) * ss(tl + 0.6, tl + 0.9, t) * (1 - ss(tl + 1.4, tl + 1.8, t))
        shk = pulse(t, tl + 0.98, 0.16)
        pz["chest_lean"] += 2.6 * pant
        pz["chest_side"] = pz.get("chest_side", 0.0) + 2.5 * math.sin((t - tl) * 1.9) * ss(tl + 0.7, tl + 1.0, t)
        pz["arm_sl"]["fwd"] += 14 * shk + 9 * math.sin(t * 40) * shk
        pz["arm_sl"]["elbow"] = pz["arm_sl"].get("elbow", 0) + 40 * shk
        pz["arm_sl"]["out"] += 6 * math.sin(t * 33) * shk
        pz["head_nod"] += 9 * shk
        pz["head_turn"] += -10 * shk
        pz["arm_sr"]["fwd"] += -5 * pulse(t, tl + 1.12, 0.12)              # the shoulder roll
        pz["arm_sr"]["out"] += 5 * pulse(t, tl + 1.12, 0.12)
        # the look round (head first, then the chest), the spotting, the turn
        t1, t2 = tl + 1.15, spot_t()
        yp = wrap(yaw_to(LAND_S, OPEN_C) - yl)                        # the frame, over his left shoulder
        # v4: he looks round, then back at the Noob struggling up (a wince), then past him: the frame
        ln = wrap(yaw_to(LAND_S, noob_lie_at() + body_axes(noob_yaw_fall())[0] * 1.4) - yl)   # the Noob's head
        look = kf(t, [(t1, 0.0), (t1 + 0.35, ln), (t2 - 0.2, ln), (t2 + 0.05, yp), (t2 + 0.5, yp)])
        yaw = yl
        lookc = look
        pz["head_turn"] = max(-72, min(72, lookc * 0.68))
        pz["chest_twist"] = max(-32, min(32, lookc * 0.32))
        spot = ss(t2 + 0.1, t2 + 0.35, t)
        pz["head_nod"] += -6 * spot
        pz["chest_lean"] += -3 * spot
        pz.update(feet_pose(LAND_S, yaw, land_feet()))
        face = mixf(STEVE_FLAT, STEVE_AWE, 0.4 * (1 - ss(tl + 1.1, tl + 1.4, t)))
        wince = ss(t1 + 0.55, t1 + 0.75, t) * (1 - ss(t2 - 0.2, t2, t))
        face = mixf(face, {"both_to": 0.1, "both_tm": -0.1, "bb_raise": 0.2, "bb_tilt": 0.3, "m_arch": 0.2, "m_tilt": -0.1}, 0.8 * wince)
        g = ss(t2 + 0.15, t2 + 0.4, t)                                 # the frame: recognition, then guilt
        face = mixf(face, STEVE_GUILT, 0.65 * g)
        face["both_open"] = blink(t, tl + 1.3) * blink(t, t2 + 0.32, 0.08)
        wn = ss(t1, t1 + 0.35, t) * (1 - ss(t2 - 0.2, t2 + 0.05, t))   # v5b: his eyes down on the Noob on the grass
        face["both_py"] = face.get("both_py", 0.0) - 0.3 * wn
        pz["head_nod"] += 7 * wn
        return LAND_S.copy(), yaw, pz, face
    if t < b("vines") - 0.05:
        loc, yaw, pz = E.walk.pose(t)
        # v5c: passing the Noob crouched beside his path he swings his arms short and glances down at him
        g_ = gu_times()
        tight = ss(g_["hop1"] - 0.15, g_["hop1"] - 0.02, t) * (1 - ss(g_["rs0"] + 0.2, g_["rs0"] + 0.35, t))
        glance = ss(g_["hop1"] - 0.1, g_["hop1"] + 0.05, t) * (1 - ss(g_["rs0"] + 0.05, g_["rs0"] + 0.25, t))
        for sd in ("arm_sl", "arm_sr"):
            if sd in pz:
                pz[sd] = dict(pz[sd])
                pz[sd]["fwd"] = pz[sd].get("fwd", 0.0) * (1 - 0.7 * tight)
                pz[sd]["out"] = pz[sd].get("out", 0.0) * (1 - 0.5 * tight)
        rem = wrap(yaw_to(loc, OPEN_C) - yaw)                         # v4: his eyes stay on the frame while his body
        pz["head_turn"] = max(-72, min(72, rem * 0.68))               # turns to it (no snap at the turn's start)
        rn = wrap(yaw_to(loc, LAND_N) - yaw)
        pz["head_turn"] = lerp(pz["head_turn"], max(-60, min(60, rn * 0.6)), 0.45 * glance)
        pz["chest_twist"] = pz.get("chest_twist", 0.0) + max(-32, min(32, rem * 0.32))
        pz["head_nod"] = -4 + 6 * glance
        face = mixf(STEVE_FLAT, STEVE_GUILT, 0.45)
        face["both_open"] = blink(t, b("walk") + 0.9)
        face["both_py"] = face.get("both_py", 0.0) - 0.4 * glance
        return loc, yaw, pz, face
    loc, yaw, pz = steve_vine_body(E, t)
    for side in ("sl", "sr"):
        a = arm_from_keys(E, side, t)
        pz["arm_" + side] = a if a is not None else dict(RELAX_ARM)
    # after the pulls: he looks into the empty frame; the Noob behind him; he looks back at him; back to the frame
    done = E.pulls[1][2] + 0.4
    hear = b("scramble") + 0.25
    back = b("stare") - 0.25                                          # v3c: both faces to the frame for the stare
    yn = wrap(yaw_to(loc, NOOB_SEE) - 180.0)                          # the Noob, behind his right (negative)
    over = ss(hear, hear + 0.45, t) * (1 - ss(back, back + 0.6, t))
    yaw = 180 + 0.3 * yn * over
    pz["head_turn"] = pz.get("head_turn", 0) + 0.45 * yn * over
    pz["chest_twist"] = pz.get("chest_twist", 0) + 0.2 * yn * over
    sink = ss(done, done + 0.6, t)
    pz["head_nod"] = pz.get("head_nod", 0) + 8 * sink * (1 - over) + 3 * over
    pz["chest_lean"] = pz.get("chest_lean", 0) + 2 * sink + 1.2 * math.sin(t * 2.0)
    pz.update(feet_pose(loc, yaw, E.vine_feet))
    effort = max(ss(E.pulls[2][0], E.pulls[2][0] + 0.1, t) * (1 - ss(E.pulls[2][2], E.pulls[2][2] + 0.2, t)),
                 ss(E.pulls[1][0], E.pulls[1][0] + 0.1, t) * (1 - ss(E.pulls[1][2], E.pulls[1][2] + 0.2, t)))
    face = mixf(STEVE_FLAT, STEVE_GUILT, 0.3 + 0.6 * max(sink, over))
    face = mixf(face, {"both_to": 0.1, "both_tm": -0.35, "bb_raise": -0.3, "m_arch": 0.2, "m_w": 0.85}, 0.8 * effort)
    face["both_open"] = blink(t, done + 0.2) * blink(t, hear + 0.5) * blink(t, b("noob_portal") + 1.1) * blink(t, back + 0.3)
    return loc, yaw, pz, face


# ------------------------------------------------------------------ the Noob
def noob_open(E, t):
    """The Noob from the warp to the dissolve: (loc, yaw, pose, face, rx) - rx the body's pitch about his feet."""
    from movie_ep08 import NOOB_SHOCK, NOOB_DAZED, NOOB_WORRIED, NOOB_HURT
    tl = t_land_n()
    yf = noob_yaw_fall()
    E.n_seat = None
    HALF = 0.24                                                  # half his body's depth: lying, the front clears the grass
    if t < tl:                                                   # tumbling out of the warp
        h = 3.8
        tf = tl - math.sqrt(2 * h / G_DROP)
        dt = max(0.0, t - tf)
        z = max(0.0, h - 0.5 * G_DROP * dt * dt)
        u = min(1.0, dt / (tl - tf))
        rx = -25 + 115 * u ** 1.3
        loc = noob_lie_at() + Vector((-0.35, 0.45, 0)) * (1 - u) + Vector((0, 0, z + HALF * max(0.0, math.sin(math.radians(rx)))))
        pz = {"arm_sl": {"out": 125 + 30 * math.sin(t * 14), "fwd": 20 * math.sin(t * 9)},
              "arm_sr": {"out": 120 + 30 * math.sin(t * 13 + 2), "fwd": 20 * math.sin(t * 8 + 1)},
              "leg_sl": {"fwd": 28 * math.sin(t * 11)}, "leg_sr": {"fwd": -28 * math.sin(t * 11 + 1)}, "head_nod": -15}
        return loc, yf + 30 * (1 - u), pz, dict(NOOB_SHOCK), rx
    r = b("rise")
    g = gu_times()
    a0, slam, pk, hop1, rs0, pop1 = g["a0"], g["slam"], g["pk"], g["hop1"], g["rs0"], g["pop1"]
    up = pop1 + 0.42
    f, rgt = body_axes(yf)
    lie = noob_lie_at()
    L, T, A, D = E.N.leg_len, E.gu["T"], E.gu["A"], E.gu["D"]
    E.n_seat = 0.0                                               # from here to pop1: his lowest point ON the grass

    def place(P, th, F, H, arm_extra, leg_extra=None):
        """A pose from the planar chain (s along his facing from where his feet lay, z up): pelvis P, torso pitch th
        (0 upright, 90 face down), feet F, hands H (or None: arm_extra gives the arms)."""
        S = (P[0] + T * math.sin(math.radians(th)), P[1] + T * math.cos(math.radians(th)))
        pz = {}
        for sd in ("sl", "sr"):
            if H is not None:
                pz["arm_" + sd] = {"fwd": _ang(S, H) + th, "out": 7.0}
            else:
                pz["arm_" + sd] = dict(arm_extra[sd])
        lf = _ang(P, F) + th
        for sd in ("sl", "sr"):
            pz["leg_" + sd] = {"fwd": lf + (leg_extra or {}).get(sd, 0.0)}
        root = (P[0] - L * math.sin(math.radians(th)), P[1] - L * math.cos(math.radians(th)))
        loc = lie + f * root[0] + Vector((0, 0, root[1]))
        return loc, pz

    tlie = t - tl
    hu, hd, fist, plant = g["hu"], g["hd"], g["fist"], g["plant"]
    H0 = L + T + A                                               # the superman sprawl: hands flat on the grass ahead
    breath = math.sin(tlie * 2 * math.pi * 0.85) * ss(tl + 0.4, tl + 0.7, t)
    if t < a0:
        # v4: the belly-flop, both arms flat out ahead of him past his head (a "superman" sprawl, in profile to us);
        # two bounces; the feet flutter; a beat; the head comes up, dazed, his face to us (a blink, a groan); it
        # drops back onto the grass; the near fist comes up and thumps the grass once (fed up)
        bn = math.exp(-tlie / 0.14) * abs(math.sin(math.pi * tlie / 0.17))
        slap = sss(tl, tl + 0.08, t)
        kick = pulse(t, tl + 0.3, 0.07) + 0.7 * pulse(t, tl + 0.42, 0.06)
        lift = sss(hu, hu + 0.24, t) * (1 - sss(hd, hd + 0.07, t))   # the head up, then it drops back
        flop = pulse(t, hd + 0.09, 0.05)
        fr = 0.0                                                     # v5: no fist thump
        th = 90 + 6 * math.exp(-tlie / 0.1) * math.cos(tlie * 30) - 2.0 * breath - 3 * lift
        arms = {"sl": {"fwd": lerp(25, 178, slap) + 6 * bn, "out": lerp(125, 8, slap) + 8 * bn},       # v5: parallel,
                "sr": {"fwd": lerp(20, 176, slap) - 55 * fr + 6 * bn + 4 * pulse(t, fist + 0.02, 0.04),   # ahead of him
                       "out": lerp(120, 8, slap) + 6 * bn + 6 * fr}}
        loc, pz = place((L, 0.0), th, (0.0, 0.0), None, arms)
        pz["leg_sl"]["fwd"] += -20 * bn - 26 * kick
        pz["leg_sr"]["fwd"] += -14 * bn + 22 * kick
        pz["leg_sl"]["out"] = 8.0
        pz["leg_sr"]["out"] = 4.0
        pz["head_nod"] = 14 * sss(tl, tl + 0.08, t) * (1 - sss(tl + 0.3, tl + 0.4, t)) - 34 * lift + 6 * flop
        pz["head_turn"] = -6 + 3 * breath                            # v5: his face lifts straight up to the lens ahead of him
        pz["head_tilt"] = 8 * lift * math.sin((t - hu) * 7)
        # v5: hurt and groggy, not a smirk: brows up in the middle, the mouth down and open on a groan
        face = mixf(NOOB_DAZED, NOOB_HURT, ss(hu, hu + 0.15, t))
        face["both_open"] = (0.25 if t < hu else lerp(0.5, 0.75, ss(hu, hu + 0.2, t)) * blink(t, hu + 0.32, 0.09)) * (1 - 0.6 * ss(hd, hd + 0.05, t))
        face["m_o"] = 0.12 + 0.2 * breath * (t < hu) + 0.3 * ss(hu + 0.05, hu + 0.2, t) * (1 - ss(hd - 0.05, hd, t))
        if t > hd:
            face = mixf(face, NOOB_HURT, ss(hd, fist, t))
            face["both_open"] = 0.35
        E.n_seat = 0.16 * bn
        return loc, yf, pz, face, th
    if t < slam:
        # v4: the push: his hands come in a little and plant, then he shoves his chest up off the grass, arms
        # straight and trembling with it, his face to us, straining (the cut to Steve is on this move)
        # v5: driven by the chest's angle, not the hands (rigid arms: sliding the hands in lifted the chest all at
        # once): the chest comes up steadily, slow at first (it is heavy), the hands sliding in under it
        e = sss(a0, slam, t)
        e = 0.65 * e * e + 0.35 * e                                   # slow to start, then he gets it up
        strain = ss(a0, a0 + 0.12, t)
        trem = math.sin(t * 2 * math.pi * 11) * strain * (1 - 0.6 * e)
        th = lerp(90.0, E.gu["th_c"], e) + 1.2 * trem
        Sx, Sz = L + T * math.sin(math.radians(th)), T * math.cos(math.radians(th))
        hx, hz = Sx + math.sqrt(max(0.0, A * A - Sz * Sz)), 0.0
        loc, pz = place((L, 0.0), th, (0.0, 0.0), (hx, hz), None)
        for sd in ("sl", "sr"):
            pz["arm_" + sd]["fwd"] += 1.5 * trem
            pz["arm_" + sd]["out"] = 8.0
        pz["head_nod"] = -(10 + max(0.0, th - 5) * 0.55) * ss(a0, a0 + 0.3, t) + 2 * trem
        pz["head_turn"] = -6.0                                       # v5: his straining face to the lens ahead
        face = mixf(NOOB_HURT, {"both_to": 0.15, "both_tm": -0.35, "both_ti": 0.3, "m_arch": 0.5, "m_w": 0.7}, strain)
        face["both_open"] = 0.55
        face["m_o"] = 0.22 * strain
        E.n_seat = -0.02 * pulse(t, a0 + 0.05, 0.04)
        return loc, yf, pz, face, th
    if t < pk:
        # the push: hands planted, he shoves his hips up and back into a pike, toes dragging in under him
        # v5: after a held beat on straight arms (catching his breath, off screen on Steve)
        pk0 = g["pk0"]
        u = sss(pk0, pk, t)
        gam = E.gu["g_pk"] * u
        Fs = E.gu["drag"] * sss(pk0 + 0.06, pk, t)
        P = (Fs + L * math.cos(math.radians(gam)), L * math.sin(math.radians(gam)))
        S = _circ(P, T, (D, 0.0), A)
        th = _ang_up(P, S)
        loc, pz = place(P, th, (Fs, 0.0), (D, 0.0), None)
        hold = 1 - ss(pk0 - 0.05, pk0 + 0.1, t)
        nod_push = -(10 + max(0.0, th - 5) * 0.55)
        pz["head_nod"] = lerp(-min(75.0, max(0.0, th - 5) * 0.8), nod_push, hold) + 3 * math.sin(t * 2 * math.pi * 1.8) * hold
        pz["chest_lean"] = pz.get("chest_lean", 0.0)
        face = mixf(dict(NOOB_WORRIED), NOOB_HURT, hold)
        face["m_o"] = lerp(0.35 + 0.2 * u, 0.25, hold)
        E.n_seat = -0.03 * pulse(t, pk0 + 0.02, 0.035)                  # the hands' squash into the grass
        return loc, yf, pz, face, th
    if t < hop1:
        # the frog hop: hands still planted, both feet leave the grass together and swing in under him
        u = sss(pk, hop1, t)
        P0, psi0 = E.gu["P_pk"], E.gu["psi_pk"]
        P1 = (E.gu["F1"], L)
        P = (lerp(P0[0], P1[0], u), lerp(P0[1], P1[1], u) + 0.13 * math.sin(math.pi * u))
        psi = lerp(psi0, 0.0, sss(pk + 0.02, hop1, t))
        F = (P[0] + L * math.sin(math.radians(psi)), P[1] - L * math.cos(math.radians(psi)))
        S = _circ(P, T, (D, 0.0), A)
        th = _ang_up(P, S)
        loc, pz = place(P, th, F, (D, 0.0), None)
        fl = math.sin(math.pi * u)
        pz["leg_sl"]["fwd"] += 10 * fl
        pz["leg_sr"]["fwd"] += -6 * fl
        pz["head_nod"] = -min(75.0, max(0.0, th - 5) * 0.8)
        face = mixf(NOOB_WORRIED, NOOB_SHOCK, 0.3)
        face["m_o"] = 0.2
        return loc, yf, pz, face, th
    if t < pop1:
        # the feet land (a squash), then he rolls up over them, hands leaving the grass, arms flung out for balance,
        # past upright (leaning back) into the stumble
        P1 = (E.gu["F1"], L)
        # v5c: the landing takes his weight (a deeper squash that settles), then a held crouch: a breath, his head
        # comes up to look (his face to us), before he rolls up
        hold = ss(hop1 + 0.04, hop1 + 0.12, t) * (1 - ss(rs0 - 0.02, rs0 + 0.12, t))
        sq = 0.09 * pulse(t, hop1 + 0.03, 0.06) + 0.012 * math.sin((t - hop1) * 2 * math.pi * 2.4) * hold
        u = ss(rs0, pop1, t)                                              # v5c: an even rise (no burst in the middle)
        th = lerp(E.gu["th1"], -10, u)
        S = (P1[0] + T * math.sin(math.radians(th)), P1[1] - sq + T * math.cos(math.radians(th)))
        hand = 1 - sss(rs0, rs0 + 0.2, t)
        ah = _ang(S, (D, 0.0)) + th
        fl = math.sin(math.pi * ss(rs0 + 0.05, pop1, t))
        arms = {"sl": {"fwd": lerp(lerp(30, 12, u), ah, hand), "out": lerp(7, 14, 1 - hand) + 6 * fl},    # v5c: the near
                "sr": {"fwd": lerp(lerp(-5, -15, u), ah, hand), "out": lerp(7, 34, 1 - hand) + 18 * fl}}  # arm in, off the lens
        loc, pz = place((P1[0], P1[1] - sq), th, (P1[0], 0.0), None, arms)
        pz["head_nod"] = lerp(-min(75.0, max(0.0, E.gu["th1"] - 5) * 0.8), 8, u) - 22 * hold
        pz["head_turn"] = -8 * hold
        face = mixf(mixf(NOOB_WORRIED, NOOB_HURT, 0.5 * hold), NOOB_SHOCK, 0.5 * u)
        face["both_open"] = blink(t, hop1 + 0.14)
        face["m_o"] = 0.2 + 0.15 * hold
        E.n_seat = -sq
        return loc, yf, pz, face, th
    E.n_seat = None
    if t < up:
        lt = t - pop1
        rx = -10 * math.exp(-lt / 0.16) * math.cos(lt * 11)               # the landing's sway, damped
        st = sss(pop1 + 0.08, pop1 + 0.3, t)                               # one stumble step back
        step = math.sin(math.pi * st) * (1 - st * 0)
        legs = {"leg_sl": {"fwd": -16 * math.sin(math.pi * st)}, "leg_sr": {"fwd": 8 * math.sin(math.pi * st)}}
        th = 16 * math.sin(math.pi * st)
        loc = LAND_N - f * 0.16 * math.sin(math.pi * st)
        squash = 0.05 * math.exp(-lt / 0.07)
        wind = math.exp(-lt / 0.25) * (1 - ss(up - 0.25, up, t))         # v5: settled by the time he turns
        pz = merge(legs, {"arm_sl": {"out": 42 * wind + 8 + 20 * wind * math.sin(lt * 14), "fwd": 35 * wind + 18 * wind * math.sin(lt * 11)},
                          "arm_sr": {"out": 26 * wind + 8 + 18 * wind * math.sin(lt * 13 + 1.5), "fwd": -15 * wind + 16 * wind * math.sin(lt * 12 + 2)},
                          "head_nod": 8 * math.exp(-lt / 0.1) - 4 * pulse(t, pop1 + 0.35, 0.1),
                          "head_turn": 12 * math.sin(lt * 22) * pulse(t, pop1 + 0.3, 0.12)})
        face = mixf(NOOB_SHOCK, NOOB_WORRIED, ss(pop1 + 0.15, pop1 + 0.5, t))
        face["both_open"] = blink(t, pop1 + 0.5)
        return loc + Vector((0, 0, noob_drop(E, th) - squash)), yf, pz, face, rx
    # v3e: up: a head shake; he turns round to Steve, dusting himself off, and backs off a few steps to watch him
    # (in the clear through the opening, his face to the vine camera); puzzled head tilts while Steve wrestles the
    # curtain; the second bunch torn aside: a double take; he crouches, then sprints to the frame and skids to a stop
    wander0 = up + 0.15                                              # v5: once he is up (later now)
    wander1 = max(b("walk") + 1.65, wander0 + 1.0)                   # v5c: he is up later: a second to back off
    away = NOOB_WATCH
    run0, run1 = b("scramble"), b("scramble") + 0.5
    face = dict(NOOB_WORRIED)
    if t < run0:
        u = sss(wander0, wander1, t)
        loc = LAND_N.lerp(away, u)
        dist = (away - LAND_N).length * u
        k = ss(wander0, wander0 + 0.15, t) * (1 - ss(wander1 - 0.15, wander1, t))
        legs, th = noob_stride(-math.pi * dist / 0.3, 24 * k)              # backing off: short steps
        shake = 14 * math.sin((t - up) * 24) * math.exp(-(t - up) / 0.3)
        dust = ss(up + 0.15, up + 0.3, t) * (1 - ss(wander1 - 0.1, wander1 + 0.15, t))
        tap = math.sin((t - up) * 2 * math.pi * 5.0)
        # v5: no snap: his eyes go from Steve walking to the spot Steve stops at in one smooth turn
        y1 = yaw_to(loc, E.steve_loc) if hasattr(E, "steve_loc") else yaw_to(loc, VS)
        y_st = y1 + wrap(yaw_to(loc, VS) - y1) * ss(b("walk") + 0.3, b("walk") + 1.0, t)
        yaw = yf + wrap(y_st - yf) * sss(up + 0.05, up + 0.45, t)
        seen = b("vines") + 1.6                                      # v5: the curtain comes down: he takes it in
        dt_ = ss(seen, seen + 0.12, t)
        snap = ss(seen + 0.35, seen + 0.45, t)                       # the double take
        yo = yaw_to(loc, OPEN_C)
        yaw = yaw + wrap(yo - yaw) * ss(seen + 0.3, seen + 0.7, t)
        crouch = ss(run0 - 0.3, run0, t)
        watch = ss(wander1, wander1 + 0.3, t) * (1 - dt_)
        tilt = math.sin((t - wander1) * 1.7) * watch                    # puzzled: what IS he doing?
        lean = 0.5 + 0.5 * math.sin((t - wander1) * 1.1 - 1.2)
        # v5: the double take is a pop back (head up, chest back, eyes wide) to the lens, not a turn away from it
        # (his face went blank: the side of his head for three frames)
        pz = merge(legs, {"head_turn": shake + 10 * tilt + 6 * dt_ * (1 - snap),
                          "head_nod": -6 * watch + 8 * dust - 6 * pulse(t, b("vines") + 0.3, 0.15) + 6 * dt_ * (1 - snap)
                          - 12 * snap * (1 - ss(seen + 0.6, seen + 1.0, t)),
                          "head_tilt": 14 * tilt,
                          "chest_lean": 6 * dust + 14 * crouch - 6 * snap * (1 - crouch) + 5 * watch * lean,
                          "chest_side": 6 * watch * (lean - 0.5),
                          "hips_drop": 0.3 * crouch})
        # v5: the arms as one continuous sum (the branches swapped poses in a frame): at rest, dusting, a hand up
        # to scratch his head, the crouch before the dash
        sc = pulse(t, b("vines") + 0.9, 0.35) * (1 - crouch)
        guard = snap * (1 - ss(seen + 0.6, seen + 1.0, t))             # v5b: hands up as a fistful flies past him
        pz["arm_sl"] = {"fwd": 38 * dust + 6 * tap * dust + 150 * sc - 30 * crouch + 70 * guard, "out": 8 - 14 * dust + 20 * sc - 10 * guard}
        pz["arm_sr"] = {"fwd": 30 * dust - 6 * tap * dust + 30 * crouch + 60 * guard, "out": 8 - 10 * dust + 3 * watch * math.sin(t * 1.3) - 8 * guard}
        face = dict(NOOB_WORRIED)
        if snap > 0:
            face = mixf(face, NOOB_SHOCK, 0.6 * snap)
        face["both_open"] = blink(t, up + 0.8) * blink(t, wander1 + 0.3) * blink(t, b("vines") + 1.1)
        return loc + Vector((0, 0, noob_drop(E, th))), yaw, pz, face, -5 * snap * (1 - crouch) + 10 * crouch
    if t < b("stare") + 0.2:
        src = NOOB_WATCH
        D = (NOOB_SEE - src).length
        u = ss(run0, run1, t)                                       # the sprint, then the skid
        skid = sss(run1 - 0.05, run1 + 0.15, t)
        loc = src.lerp(NOOB_SEE + (NOOB_SEE - src).normalized() * 0.1 * skid, min(1.0, u) * (1 - 0.0))
        dist = D * u
        k = ss(run0, run0 + 0.1, t) * (1 - ss(run1 - 0.08, run1 + 0.02, t))
        legs, th = noob_stride(math.pi * dist / 0.34, 30 * k)           # v5: two quick steps up beside Steve,
        yaw = yaw_to(loc, OPEN_C)                                       # his eyes on the frame (no spin, no back)
        brace = pulse(t, run1 + 0.08, 0.1)
        L0, L1 = b("noob_portal"), b("noob_portal", 1)
        ya = ss(L0 + 0.22, L0 + 0.32, t) * (1 - ss(L0 + 0.9, L0 + 1.0, t))      # "You had a" - pointing at it
        ant = ss(L0 + 0.62, L0 + 0.95, t) * (1 - ss(L0 + 1.03, L0 + 1.08, t))  # the gather before "POR-"
        fling = ss(L0 + 1.0, L0 + 1.1, t) * (1 - ss(L1 + 0.15, L1 + 0.9, t))
        hop = max(0.0, math.sin(math.pi * (t - (L0 + 1.06)) / 0.3)) if L0 + 1.06 < t < L0 + 1.36 else 0.0
        wav = fling * math.sin(2 * math.pi * 4.2 * (t - L0)) * ss(L0 + 1.3, L0 + 1.45, t)    # the arms shaking with it
        hop += 0.35 * fling * abs(math.sin(2 * math.pi * 2.1 * (t - L0 - 1.36))) * (t > L0 + 1.36)
        stare = ss(L1 + 0.1, L1 + 0.9, t)
        to_steve = ss(b("stare") - 0.1, b("stare") + 0.2, t)
        pz = merge(legs, {"chest_lean": 8 * k - 14 * brace - 8 * fling + 6 * ant,
                          "hips_drop": 0.22 * brace + 0.25 * ant,
                          "head_nod": -6 * fling + 4 * ant - 3 * ya + 4 * wav,
                          "head_turn": -30 * to_steve + 3 * noise(t, 1.1, 3),
                          "head_tilt": 6 * stare + 2 * noise(t, 0.8, 5)})
        if t > run1 - 0.1:
            pz["arm_sl"] = {"fwd": 50 * brace + 82 * ya * (1 - fling) + lerp(0, 10, fling) - 8 * ant, "out": 12 * brace - 8 * ya + 150 * fling + 14 * wav + 6 * (1 - fling) * stare + 4}
            pz["arm_sr"] = {"fwd": 50 * brace + 10 * fling + 14 * ya - 8 * ant, "out": 12 * brace + 150 * fling - 14 * wav + 6 + 6 * stare}
            pz["leg_sl"] = {"fwd": 22 * brace}
            pz["leg_sr"] = {"fwd": -8 * brace}
            th = 22 * brace
        face = dict(NOOB_SHOCK)
        face["both_w"] = lerp(1.0, 1.15, ss(run1, run1 + 0.35, t))
        face["m_o"] = lerp(0.3, 0.6, ss(run1, L0, t))
        face["both_open"] = blink(t, L1 + 0.35)
        z = noob_drop(E, th) + 0.12 * hop
        return loc + Vector((0, 0, z)), yaw, pz, face, 0.0
    # the stare (from behind): turned to the frame, arms slowly down, a look at Steve
    yaw = yaw_to(NOOB_SEE, OPEN_C)
    s0 = b("stare") + 0.2
    pz = {"arm_sl": {"out": lerp(18, 4, ss(s0, s0 + 0.8, t)), "fwd": 4}, "arm_sr": {"out": lerp(18, 4, ss(s0, s0 + 0.8, t)), "fwd": 4},
          "head_turn": lerp(-30, -8, ss(s0 + 0.2, s0 + 0.9, t)), "chest_lean": 1.5 * math.sin(t * 2.2)}
    return NOOB_SEE + Vector((0.1, 0.1, 0)).normalized() * 0.0, yaw, pz, dict(NOOB_WORRIED), 0.0


# ------------------------------------------------------------------ Patch
def patch_open(E, t):
    """Patch: out of the warp tumbling, steadied (the servo at tumble+0.9); hovering near the Noob; drifting up to
    the frame with them. Returns (location, look-at target)."""
    s0 = b("tumble") + 0.9
    hover = Vector((0.35, 1.9, 2.25))
    if t < s0:
        u = ss(0.0, s0, t)
        p = hover + Vector((-0.6, -0.2, 1.5)) * (1 - u) ** 1.5
        return p, E.noob_flat_at + Vector((0, 0, 0.3))
    p = kfv(t, [(s0, hover), (b("rise") + 0.8, Vector((0.9, 1.6, 2.0))), (b("walk") + 1.2, Vector((0.5, 2.3, 2.25))),
                (b("vines") + 0.6, Vector((-0.75, 3.25, 2.45))), (b("scramble") + 0.3, Vector((-0.75, 3.25, 2.45))),
                (b("noob_portal"), Vector((0.45, 3.55, 2.5)))])
    p = p + Vector((0, 0, 0.05 * math.sin(t * 2.3) + 0.02 * math.sin(t * 5.1 + 1)))
    if t < b("walk"):
        tgt = E.noob_flat_at + Vector((0, 0, 0.6))
    elif t < b("scramble"):
        tgt = OPEN_C
    else:
        tgt = NOOB_SEE + Vector((0, 0, 1.7))
    return p, tgt


# ------------------------------------------------------------------ the opening's cameras
def cam_open(E, t, shot):
    """(loc, look, lens, fstop, focus or None, handheld amp, extra pitch/yaw kick)."""
    kick = 0.0
    for th, a in ((t_land_s(), 0.9), (t_land_n(), 0.6)):
        if t >= th:
            kick += a * math.exp(-(t - th) / 0.09) * math.sin((t - th) * 55)
    if shot == "arrive":
        u = ss(0.0, b("rise"), t)
        loc = CAM1 + Vector((0.0, 0.3 * u, 0.0))
        fall = 1 - ss(0.35, t_land_s() + 0.1, t)
        look = Vector((0.15, 2.2, 1.05 + 1.1 * fall))
        return loc, look, 26, 8.0, None, 0.04, kick
    if shot == "push":
        # v4: low, beside his head on his near side, a little ahead of him: his face on the grass, the head lift,
        # the fist, the push (rising with his chest)
        f, r = body_axes(noob_yaw_fall())
        g = gu_times()
        # v5: further and longer (the near arm filled the lens): ahead of his head on his left, at the height of a
        # crouching onlooker; his face, both arms and the push all in frame, the camera rising with his chest
        base = noob_lie_at() + f * 1.45
        up = sss(g["a0"], g["slam"], t)
        u = ss(t_land_n() + 0.6, g["slam"], t)
        loc = base + f * (1.75 - 0.1 * u) + r * 0.55 + Vector((0, 0, 0.45 + 0.5 * up))   # clear of Steve's arm
        look = base + Vector((0, 0, 0.2 + 0.7 * up))
        return loc, look, 27, 4.0, None, 0.03, 0.0
    if shot == "spot":
        # v5: his face along his eyeline to the Noob (just off it, on the frame's side): the cut from the Noob's
        # side of the line to the frame's side goes through this near-neutral angle; the Noob behind the lens
        h = E.steve_head
        nh = noob_lie_at() + body_axes(noob_yaw_fall())[0] * 1.45
        d = Vector((nh.x - LAND_S.x, nh.y - LAND_S.y, 0)).normalized()
        a = math.radians(12.0)
        d = Vector((d.x * math.cos(a) - d.y * math.sin(a), d.x * math.sin(a) + d.y * math.cos(a), 0))
        u = ss(gu_times()["plant"] + 0.4, b("walk") + 0.1, t)
        back = ss(spot_t() + 0.1, b("walk") + 0.1, t)                  # easing back as he sets off
        loc = Vector((LAND_S.x, LAND_S.y, 0)) + d * (1.5 - 0.08 * u + 0.35 * back) + Vector((0, 0, 1.5))
        return loc, h + Vector((0, 0, -0.12)), 40, 3.0, None, 0.03, 0.0
    if shot == "walk":
        # v4: from in front of the frame's left column, looking back over the clearing: Steve walks up to it, toward
        # us (his face), the Noob behind him on his feet again, finding his balance, dusting himself off
        u = ss(b("walk"), b("vines"), t)
        # v5b: from the frame's face, left of the middle, a little high: Steve walks toward us (his face all the way),
        # and past him the Noob gets to his feet (the pike, the hop, the roll up, the stumble) - both framed on
        # purpose; the camera drifts left with Steve and settles on him as the Noob turns to watch
        p = E.walk.body(t)
        u = ss(b("walk"), b("vines") - 1.2, t)
        # v5c: further right and higher (parallax), and Steve curves round him: the Noob, nearer the lens, no longer
        # lines up over Steve's swinging hand as Steve passes him (it read as Steve's hand brushing his head)
        loc = Vector((-0.85, 4.32, 2.2)) + Vector((-0.12, 0.0, -0.2)) * u
        mid = Vector((p.x, p.y, 1.25)) * 0.4 + (LAND_N + Vector((0, 0, 1.0))) * 0.6
        look = mid
        return loc, look, 20, 8.0, None, 0.03, 0.0
    if shot == "vines":                                        # behind his right shoulder: the curtain, the grab
        u = ss(b("walk") + 0.12, b("scramble"), t)                 # from behind the frame: the opening frames the curtain;
        u = 0.75 * u + 0.25 * ss(E.vt["rip"], E.vt["rel"] + 0.4, t)       # he walks up, grips it, tears it apart; the push
        loc = Vector((0.2, 7.6, 2.0)) + Vector((-0.08, -1.05, -0.17)) * u   # quickens as the curtain opens on his face
        look = Vector((0.1, 3.9, 1.9)) + Vector((-0.06, 0, -0.17)) * u
        look.z += 1.1 * (1 - sss(b("vines") - 0.95, b("vines") + 0.3, t))   # v5b: opens on the lintel the vines hang from
        return loc, look, 26, 6.0, None, 0.025, 0.0
    if shot == "vines_in":                                     # from inside the frame: the curtain parts on his face
        u = ss(b("vines") + 0.9, b("scramble"), t)
        loc = Vector((0.1, 5.7, 1.75)) + Vector((0.0, -0.15, 0.0)) * u      # closer: the second bunch clears his face
        look = Vector((-0.05, 3.9, 1.6))
        return loc, look, 28, 5.6, None, 0.03, 0.0
    if shot == "noob_see":
        head = E.noob_head
        u = ss(b("noob_portal"), b("stare"), t)
        loc = Vector((-0.35, 2.95, 1.45)) + Vector((-0.2, -0.12, 0.0)) * u     # his left: the point goes off left
        return loc, head + Vector((0.1, 0.4, -0.22)), 30, 4.0, None, 0.045, 0.0
    # the stare (v3c): from behind the empty frame, through its opening: both their faces, staring into it
    u = ss(b("stare"), b("dissolve", 1), t)
    loc = Vector((-0.9, 6.25, 1.72)) + Vector((0.08, -0.3, -0.04)) * u
    look = Vector((0.9, 3.3, 1.66))
    return loc, look, 24, 6.0, None, 0.025, 0.0
