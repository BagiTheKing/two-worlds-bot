"""Pop check for the movie's Episode 2: poses every frame (no render) and records, per frame, the world position
of each character's head and hands, the dragon's head and the camera. Writes them to a JSON file so jerks
(single-frame jumps: a big change in velocity between neighbouring frames, away from a cut) can be listed.
    SCRATCH=<dir> python3 tools/pops_ep02.py <timeline.json> <voice> <out.json> [t0 t1]"""
import sys, json, os
args = sys.argv[1:]
sys.argv = ["x"]
sys.path.insert(0, "src/lookdev"); sys.path.insert(0, "src")
import movie_ep02 as R
import bpy
from mathutils import Vector

S = os.environ.get("SCRATCH", "build")
tl = json.load(open(args[0]))
R.B.update({k: tuple(v) for k, v in tl["beats"].items()})
E = R.build(tl, S + "/b/tex", S + "/assets", 64, 1)
E.force = True
from ep09_new import _lipsync
E.mouth = _lipsync(tl, args[1])
E.cuts = sorted(t0 for _, t0 in R.shot_bounds()) + [R.cube_hit_at(), R.smash_at()]
t0 = float(args[3]) if len(args) > 3 else 0.0
t1 = float(args[4]) if len(args) > 4 else tl["length"]
fps = R.FPS


def wp(ob, local=Vector()):
    return list(ob.matrix_world @ local)


rows = []
cam = E.sc.camera
f = int(t0 * fps)
while f / fps <= t1:
    t = f / fps
    R.apply(E, t)
    bpy.context.view_layer.update()
    r = {"t": t, "shot": R.which(t)[0], "cam": list(cam.matrix_world.translation),
         "cam_fwd": list(cam.matrix_world.to_3x3() @ Vector((0, 0, -1)))}
    hs = E.S.holder.matrix_world
    r["S_head"] = list(R.M.P6._head(E.S.face, E.S.holder))
    r["S_root"] = list(E.S.holder.location)
    r["N_head"] = list(R.M.P6._head(E.N.face))
    r["N_root"] = list(E.N.root.location)
    for k, Z in enumerate(E.Z):
        r[f"Z{k}_head"] = wp(Z.boxes["head"])
    r["D_head"] = list(E.D.head.matrix_world.translation)
    rows.append(r)
    f += 1
json.dump({"fps": fps, "rows": rows}, open(args[2], "w"))
print("frames", len(rows))
