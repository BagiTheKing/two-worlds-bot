"""The wheel shot: the broken gate (fix_ep03_0034_8e49) lies behind the pad while Steve's wall bursts over it.

    clear(E, t_build, t_crash, t_end, dragon, wall)      # after RUIN.place(), on every frame of the shot only

An obsidian cube on the pad that a cobblestone or the dragon would go through lies a little aside, by one offset for the
whole shot; the others stay where the burst left them. The offsets are found once, only from the film's own paths (no
random numbers), so every machine finds the same ones. dragon(t) and wall(t) pose those two; portal() runs before both in
apply(), so the frame's own pose follows.
"""
import numpy as np
from mathutils import Euler, Vector

import fix_ep03_0034_8e49 as RUIN

X, Y = 2.65, (1.45, 2.15)                                   # where a cube's centre may lie: whole on the pad, clear of Steve's run
STEP, REACH = 0.05, 1.2                                     # the offsets tried, nearest first


def _apart(a, b, gap):
    """Two boxes (centre, rotation matrix, half size): is there a plane between them, with gap to spare?"""
    d = b[0] - a[0]
    if d.length > 1.7321 * (a[2] + b[2]) + gap:
        return True
    ea, eb = [a[1].col[i] for i in range(3)], [b[1].col[i] for i in range(3)]
    for n in ea + eb + [u.cross(v) for u in ea for v in eb]:
        if n.length < 1e-3:
            continue
        n = n.normalized()
        if abs(d.dot(n)) > a[2] * sum(abs(n.dot(e)) for e in ea) + b[2] * sum(abs(n.dot(e)) for e in eb) + gap:
            return True
    return False


def _cobbles(E, t0, t1, wall):
    """Every place a cobblestone has over the pad, from the first one set down until all lie still."""
    out, seen = [], set()
    for n in range(int((t1 - t0) * 48) + 1):
        wall(t0 + n / 48)
        for ob, _ in E.wall:
            c, r = Vector(ob.location), ob.rotation_euler.copy()
            key = tuple(round(v, 4) for v in (*c, *r))
            if key in seen or not (-1 < c.z < 2 and abs(c.x) < 4.2):
                continue
            seen.add(key)
            out.append((c, r.to_matrix(), 0.5))
    return out


def _dragon_points(E, t0, t1, dragon):
    """The corners of the dragon's blocks that come down to where the cubes lie."""
    def co(verts):
        a = np.empty(3 * len(verts))
        verts.foreach_get("co", a)
        return a.reshape(-1, 3)

    parts = []
    for ob in E.D.meshes:
        keys = ob.data.shape_keys
        taut = keys.key_blocks.get("taut") if keys else None
        base = co(ob.data.vertices)
        parts.append((ob, base, taut, co(taut.data) - base if taut else None))
    out = [np.empty((0, 3))]
    for n in range(int((t1 - t0) * 12) + 1):
        dragon(min(t0 + n / 12, t1 - 0.01))
        for ob, base, taut, more in parts:
            m = np.array(ob.matrix_world)
            p = (base + more * taut.value if taut else base) @ m[:3, :3].T + m[:3, 3]
            out.append(p[(np.abs(p[:, 0]) < 3.1) & (p[:, 1] > 1.0) & (p[:, 1] < 2.6) & (p[:, 2] > 0.0) & (p[:, 2] < 0.55)])
    return np.concatenate(out)


def _in_dragon(box, pts):
    q = np.abs((pts - np.array(box[0])) @ np.array(box[1]))      # (in the cube's own axes)
    return bool((q < box[2] + 0.02).all(axis=1).any())


def _solve(E, t_build, t_crash, t_end, dragon, wall):
    stones = _cobbles(E, t_build, t_crash + 1.6, wall)
    pts = _dragon_points(E, t_crash, t_end, dragon)
    cubes = [p for p in E.ruin if p.rest and p.rest[2] == RUIN.PAD]
    box = {p.ob.name: (p.spot.copy(), Euler(p.w, "XYZ").to_matrix(), p.s / 2) for p in cubes}
    k = int(round(REACH / STEP))
    tries = sorted(((STEP * i, STEP * j) for i in range(-k, k + 1) for j in range(-k, k + 1)),
                   key=lambda o: (round(o[0] ** 2 + o[1] ** 2, 6), o))
    E.ruin_aside = {}
    for p in cubes:
        name = p.ob.name
        c, rot, h = box[name]
        near = [s for s in stones if (s[0] - c).length < 1.5 * REACH + 1.4]
        others = [b for q, b in box.items() if q != name]
        second = found = None                               # clear of the stones only; clear of the dragon too
        for x, y in tries:
            at = (c + Vector((x, y, 0)), rot, h)
            if (x or y) and not (abs(at[0].x) <= X + 1e-6 and Y[0] - 1e-6 <= at[0].y <= Y[1] + 1e-6
                                 and all(_apart(at, b, 0.03) for b in others)):
                continue
            if not all(_apart(at, s, 0.02) for s in near):
                continue
            second = second or at
            if not _in_dragon(at, pts):
                found = at
                break
        best = found or second or box[name]
        box[name] = best
        E.ruin_aside[name] = best[0] - c
        print("RUIN CUBE", name, "aside (%.2f, %.2f)" % (best[0].x - c.x, best[0].y - c.y),
              "clear" if found else "THE DRAGON TOUCHES IT" if second else "A COBBLESTONE TOUCHES IT", flush=True)


def clear(E, t_build, t_crash, t_end, dragon, wall):
    if not hasattr(E, "ruin_aside"):
        _solve(E, t_build, t_crash, t_end, dragon, wall)
    for p in E.ruin:
        off = E.ruin_aside.get(p.ob.name)
        if off is not None:
            p.ob.location = p.spot + off
