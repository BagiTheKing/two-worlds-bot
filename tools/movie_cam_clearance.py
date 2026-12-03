"""A camera clearance check for a movie chapter's renderer (no render): every Nth frame, the shortest distance from
the camera to any visible surface (14 rays); prints the frames closer than --min metres (a lens inside a character,
a block or a tree). The reviewer's rule: the camera is never inside scenery or a character.

    python tools/movie_cam_clearance.py <renderer.py> <timeline.json> <tex> <assets> island|forest [--every 3] [--min 0.9]
"""
import argparse
import importlib.util
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "src", "lookdev"))
sys.path.insert(0, os.path.join(REPO, "src"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("renderer")
    ap.add_argument("timeline")
    ap.add_argument("tex")
    ap.add_argument("assets")
    ap.add_argument("part", choices=("island", "forest"))
    ap.add_argument("--every", type=int, default=3)
    ap.add_argument("--min", type=float, default=0.9)
    a = ap.parse_args()
    import bpy
    from mathutils import Vector
    spec = importlib.util.spec_from_file_location("R", a.renderer)
    V = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(V)
    tl = json.load(open(a.timeline))
    V.B.update({k: tuple(v) for k, v in tl["beats"].items()})
    for k, v in V.ALIAS.items():
        if v in V.B:
            V.B[k] = V.B[v]
    E = (V.build if a.part == "island" else V.build_forest)(tl, a.tex, a.assets, 360, 8)
    E.mouth = {}
    E.force = True
    fn = V.apply_island if a.part == "island" else V.apply_forest
    lo, hi = (0.0, V.b("black")) if a.part == "island" else (V.b("s9a"), V.b("s9c", 1))
    dirs = [Vector(d).normalized() for d in [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1),
                                             (1, 1, 1), (-1, 1, 1), (1, -1, 1), (-1, -1, 1), (1, 1, -1), (-1, 1, -1),
                                             (1, -1, -1), (-1, -1, -1)]]
    sc = bpy.context.scene
    f0, f1 = int(lo * 24) + 1, int(hi * 24)
    bad = 0
    for f in range(f0, f1 + 1, a.every):
        t = (f - 1) / 24.0
        fn(E, t)
        bpy.context.view_layer.update()
        hidden = []
        for o in sc.objects:
            if o.hide_render and not o.hide_viewport:
                o.hide_viewport = True
                hidden.append(o)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        L = E.cam.location.copy()
        md, mo = 99.0, None
        for d in dirs:
            h, loc, _, _, ob, _ = sc.ray_cast(dg, L, d, distance=3.0)
            if h and (loc - L).length < md and not (ob.active_material and ob.active_material.node_tree and any(
                    n.type == "VOLUME_PRINCIPLED" for n in ob.active_material.node_tree.nodes)):   # fog: not a surface
                md, mo = (loc - L).length, ob.name
        for o in hidden:
            o.hide_viewport = False
        if md < a.min:
            bad += 1
            print(f"CLOSE t={t:.2f} f={f} {md:.2f} m from {mo}", flush=True)
    print(f"DONE {a.part}: {bad} close frames (every {a.every})", flush=True)


if __name__ == "__main__":
    main()
