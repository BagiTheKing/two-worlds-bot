"""Episode 4 opens by posing Episode 3's functions at Ep3 v3's last instant (movie_ep04.ep3_world/prepare). Any
change to movie_ep03.py must leave that instant as it was. This dumps the posed scene (the dragon and its parts, the
Noob and his parts, Steve, the cobblestones, the glitch) with one version of movie_ep03 and compares two dumps.

    python tools/check_ep03_endstate.py dump <module dir> <out.json> <tex_dir> <assets>   # module dir holds movie_ep03.py
    python tools/check_ep03_endstate.py compare a.json b.json
(For an older version: `git show <rev>:src/lookdev/movie_ep03.py > <dir>/movie_ep03.py`, and copy poses_lib.json there.)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def dump(mod_dir, out, tex, assets):
    sys.path.insert(0, os.path.join(HERE, "..", "src", "lookdev"))
    sys.path.insert(0, os.path.abspath(mod_dir))
    import movie_ep03 as X
    import bpy
    tl = json.load(open(os.path.join(HERE, "..", "movie", "ep03_v3", "timeline.json")))
    X.B.clear()
    X.B.update({k: tuple(v) for k, v in tl["beats"].items()})
    E = X.build(tl, tex, assets, 270, 2)
    E.mouth, E.force, E.B3 = {}, True, dict(X.B)
    T3 = tl["length"]
    for f in (X.light, X.portal, X.dragon, X.wall, X.crystals, X.players):
        f(E, T3)
    X.steve(E, T3)
    X.noob(E, T3)
    bpy.context.view_layer.update()
    d = {}

    def put(name, ob):
        m = ob.matrix_world
        d[name] = [round(x, 3) for x in list(m.translation) + list(m.to_euler())]
    put("dragon_root", E.D.root)
    for k, ob in E.D.parts.items():
        put("d_" + k, ob)
    put("noob_root", E.N.root)
    for k, ob in E.burst_parts.items():
        put("n_" + k, ob)
    put("steve_holder", E.S.holder)
    for i, (ob, h) in enumerate(E.wall):
        put("cobble_%d" % i, ob)
    d["checker_on"] = E.D.meshes[0].material_slots[0].material.name
    json.dump(d, open(out, "w"))


def compare(a, c):
    a, c = json.load(open(a)), json.load(open(c))
    bad = []
    for k in a:
        if k == "checker_on":
            if a[k] != c.get(k):
                bad.append(k)
        elif k not in c or max(abs(x - y) for x, y in zip(a[k], c[k])) > 0.01:
            bad.append(k)
    print(f"{len(a)} compared; differing: {bad}")
    return not bad


if __name__ == "__main__":
    if sys.argv[1] == "dump":
        dump(*sys.argv[2:6])
    else:
        sys.exit(0 if compare(sys.argv[2], sys.argv[3]) else 1)
