"""Foot slip check for the movie's Episode 2: poses every frame (no render) and measures how fast each foot moves
over the ground while it is planted (a planted foot should not move). Reports, per character and window, the slip
speed of the planted foot next to the body's speed.
    SCRATCH=<dir> python3 tools/slip_ep02.py <timeline.json> <t0> <t1> [who ...]     (who: S N Z0..Z4)
A walk reads clean when the planted foot's slip stays under about 0.15 m/s while the body moves."""
import sys, json, os
args = sys.argv[1:]
sys.argv = ["x"]
sys.path.insert(0, "src/lookdev"); sys.path.insert(0, "src")
import movie_ep02 as R
import bpy
from mathutils import Vector

S = os.environ.get("SCRATCH", "build")
tl = json.load(open(args[0]))
t0, t1 = float(args[1]), float(args[2])
who = args[3:] or ["S", "N", "Z0", "Z1", "Z2", "Z3", "Z4"]
R.B.update({k: tuple(v) for k, v in tl["beats"].items()})
E = R.build(tl, S + "/b/tex", S + "/assets", 64, 1)
E.mouth = {}; E.force = True


def feet(w):
    if w == "S":
        ms = {o.name.split(".")[0] + "." + o.name.split(".")[1] if "." in o.name else o.name: o for o in E.S.rig.all_objects if o.type == "MESH"}
        l = [o for o in E.S.rig.all_objects if o.type == "MESH" and o.name.startswith("L.Leg")][0]
        r = [o for o in E.S.rig.all_objects if o.type == "MESH" and o.name.startswith("R.leg")][0]
        return l, r, E.S.holder
    if w == "N":
        return (bpy.data.objects["noob_leg_sl_mesh"], bpy.data.objects["noob_leg_sr_mesh"], E.N.root)
    k = int(w[1:])
    return (bpy.data.objects[f"zombie_{k}_leg_l"], bpy.data.objects[f"zombie_{k}_leg_r"], E.Z[k].root)


def low(ob, dg):
    if not any(m.type == "ARMATURE" for m in ob.modifiers):
        # a rigid block leg: the middle of its sole (its lowest corner rocks as it swings)
        bb = [Vector(c) for c in ob.bound_box]
        zl = min(c.z for c in bb)
        cx = sum(c.x for c in bb) / 8
        cy = sum(c.y for c in bb) / 8
        return ob.matrix_world @ Vector((cx, cy, zl))
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    # Steve's meshes live in a collection instanced by his holder: their own matrix is local to it
    hold = E.S.holder.matrix_world if ob.name in STEVE_MESHES else None
    pts = [(hold @ (ev.matrix_world @ v.co)) if hold is not None else ev.matrix_world @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    if not pts:
        return None
    zm = min(p.z for p in pts)
    near = [p for p in pts if p.z < zm + 0.03]
    c = sum(near, Vector()) / len(near)
    return c


STEVE_MESHES = {o.name for o in E.S.rig.all_objects}
rows = {w: [] for w in who}
dt = 1 / 24
t = t0
while t <= t1:
    R.apply(E, t)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for w in who:
        l, r, root = feet(w)
        if root.location.z < -100:
            rows[w].append(None)
            continue
        fl, fr = low(l, dg), low(r, dg)
        rows[w].append((t, fl, fr, Vector(root.matrix_world.translation)))
    t += dt

for w in who:
    print(f"== {w}")
    win = []
    rs = rows[w]
    for i in range(1, len(rs)):
        a, b_ = rs[i - 1], rs[i]
        if a is None or b_ is None:
            continue
        body = (Vector((b_[3].x, b_[3].y, 0)) - Vector((a[3].x, a[3].y, 0))).length / dt
        slips = []
        for j in (1, 2):
            pa, pb = a[j], b_[j]
            g = E.ground(pb.x, pb.y)
            if pb.z - g < 0.06 and pa.z - E.ground(pa.x, pa.y) < 0.06:
                slips.append((Vector((pb.x, pb.y, 0)) - Vector((pa.x, pa.y, 0))).length / dt)
        win.append((b_[0], body, min(slips) if slips else None, all(pb_[j].z - E.ground(pb_[j].x, pb_[j].y) > 0.06 for pb_ in [b_] for j in (1, 2))))
    k = 0
    while k < len(win):
        chunk = win[k:k + 6]
        ts = chunk[0][0]
        bodyv = sum(c[1] for c in chunk) / len(chunk)
        sl = [c[2] for c in chunk if c[2] is not None]
        air = sum(1 for c in chunk if c[3])
        flag = " <-- SLIDE" if sl and bodyv > 0.2 and max(sl) > 0.25 else ""
        if bodyv > 0.05 or flag:
            print(f"  {ts:6.2f}  body {bodyv:4.2f} m/s  planted-foot slip max {max(sl) if sl else float('nan'):4.2f}  airborne frames {air}{flag}")
        k += 6
