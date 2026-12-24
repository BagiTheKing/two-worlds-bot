"""The bench: a chapter's scene built once and kept in memory, so every new attempt at a shot costs seconds.

    python tools/dualforge/bench.py serve finale4 --tex TEX --assets ASSETS --box DIR
    python tools/dualforge/bench.py ask DIR '{"cards": "...", "times": [17.2, 18.1], "out": "...", "res": 360}'

One request = one JSON file in the box; the answer is the same name with .done.json: the stills, a contact sheet and the
measures (what a viewer can really see: how big each face is, how far it is turned from the lens, how much of it is
covered and by what). Cards are read by sandbox.check_card before they are loaded.
"""
import argparse
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(ROOT, "src", "lookdev"), os.path.join(ROOT, "src")]
CHAPTERS = {"finale4": ("movie_finale4", "movie/finale4"), "finale5": ("movie_finale5", "movie/finale5")}


# ------------------------------------------------------------------ the client
def ask(box, job, timeout=1800):
    n = f"{time.time():.3f}_{os.getpid()}_{os.urandom(2).hex()}"
    p = os.path.join(box, n + ".job.json")
    with open(p + ".tmp", "w") as f:
        json.dump(job, f)
    os.chmod(p + ".tmp", 0o644)
    os.rename(p + ".tmp", p)
    done, t0 = os.path.join(box, n + ".done.json"), time.time()
    while not os.path.exists(done):
        if time.time() - t0 > timeout:
            raise TimeoutError("the bench did not answer")
        time.sleep(0.3)
    with open(done) as f:
        return json.load(f)


def wait_ready(box, timeout=1500, proc=None):
    t0 = time.time()
    while not os.path.exists(os.path.join(box, "ready")):
        if time.time() - t0 > timeout or (proc is not None and proc.poll() is not None):
            raise RuntimeError("the bench did not start (see its log)")
        time.sleep(1)


# ------------------------------------------------------------------ the measures
class Plate:
    """A face plate's own centre, right, up and out, from its UVs (so any rig works)."""

    def __init__(self, ob):
        import numpy as np
        me = ob.data
        n = len(me.loops)
        uv = np.empty(n * 2, np.float32)
        me.uv_layers[0].uv.foreach_get("vector", uv)
        vi = np.empty(n, np.int32)
        me.loops.foreach_get("vertex_index", vi)
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        uv, co = uv.reshape(-1, 2), co.reshape(-1, 3)[vi]
        A = np.c_[np.ones(n), uv - 0.5]
        k, *_ = np.linalg.lstsq(A, co, rcond=None)
        from mathutils import Vector
        self.c, self.r, self.u = (Vector(v) for v in k)
        nrm = np.empty(len(me.polygons) * 3, np.float32)
        me.polygons.foreach_get("normal", nrm)
        self.n = Vector(nrm.reshape(-1, 3).mean(axis=0)).normalized()


def measures(E, F):
    import bpy
    from bpy_extras.object_utils import world_to_camera_view as w2c
    from mathutils import Matrix, Vector
    import math
    sc, cam = E.sc, E.cam
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    if not hasattr(E, "_plates"):
        E._plates = {k: Plate(o) for k, o in (("noob", E.N.face), ("steve", E.S.face), ("cube_head", E.cell_face))}
        E._clear = set()
        for ob in bpy.data.objects:
            if ob.type != "MESH":
                continue
            ms = [s.material for s in ob.material_slots if s.material and s.material.node_tree]
            outs = [n for m in ms for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"]
            if ms and outs and not any(n.inputs["Surface"].is_linked for n in outs):
                E._clear.add(ob.name)                         # a volume: you see through it
        E._clear.add(E.cell.name)
    skip = lambda ob: ob.name in E._clear or ob.hide_render or ob.name.startswith(  # noqa: E731
        ("fall_mote", "cell_static", "petal", "cell_star", "last_cell")) and ob.type == "MESH" and "head" not in ob.name
    cl = cam.matrix_world.translation
    asp = sc.render.resolution_x / sc.render.resolution_y

    def blocked(p, slack):
        """The name of what stands between the lens and p, or None."""
        d = p - cl
        L, d, o = d.length, d.normalized(), cl.copy()
        for _ in range(24):
            hit, q, _n, _i, ob, _m = sc.ray_cast(dg, o, d, distance=max(0.0, L - slack - (o - cl).length))
            if not hit:
                return None
            if not skip(ob):
                return ob.name
            o = q + d * 0.003
        return None

    def screen(p):
        s = w2c(sc, cam, p)
        return float(s.x), 1 - float(s.y), float(s.z)
    out = {}
    mats = {"noob": E.N.face.matrix_world, "steve": E.S.holder.matrix_world @ E.S.face.matrix_world,
            "cube_head": E.cell_head.matrix_world @ Matrix.Translation(-E.cell_head.instance_collection.instance_offset)
            @ E.cell_face.matrix_world}
    own = {"noob": E.N.face.name, "steve": E.S.face.name, "cube_head": E.cell_face.name}
    for who, m in mats.items():
        pl = E._plates[who]
        c = m @ pl.c
        r, u = m.to_3x3() @ pl.r, m.to_3x3() @ pl.u
        n = (m.to_3x3() @ pl.n).normalized()
        x, y, z = screen(c)
        a, b = screen(c - u * 0.5), screen(c + u * 0.5)
        if z <= 0:
            out[who] = {"in_frame": False}
            continue
        hits = {}
        seen = tot = 0
        facing = n.dot((cl - c).normalized())
        for i in range(6):
            for j in range(6):
                p = c + r * ((i + 0.5) / 6 - 0.5) * 0.92 + u * ((j + 0.5) / 6 - 0.5) * 0.92 + n * 0.02 * u.length
                sx, sy, _z = screen(p)
                tot += 1
                if not (0 <= sx <= 1 and 0 <= sy <= 1):
                    hits["the frame's edge"] = hits.get("the frame's edge", 0) + 1
                    continue
                k = blocked(p, 0.02 * u.length)
                if k is None or k == own[who]:                # (the plate is rounded: its own bulge is not a cover)
                    seen += 1
                else:
                    hits[k] = hits.get(k, 0) + 1
        fh = math.hypot((b[0] - a[0]) * asp, b[1] - a[1])
        ru = r.normalized()
        w = abs(screen(c + ru * r.length / 2)[0] - screen(c - ru * r.length / 2)[0])
        out[who] = {"in_frame": 0 <= x <= 1 and 0 <= y <= 1, "x": round(x, 3), "y": round(y, 3), "distance": round((c - cl).length, 2),
                    "face_height": round(max(fh, w * asp if abs(b[1] - a[1]) < 0.3 * fh else 0), 3),
                    "turned_away_deg": round(math.degrees(math.acos(max(-1, min(1, facing))))),
                    "head_roll_deg": round(math.degrees(math.atan2((b[0] - a[0]) * asp, -(b[1] - a[1])))),
                    "face_seen": round(seen / tot, 2) if facing > 0.05 else 0.0,
                    "covered_by": dict(sorted(((k, round(v / tot, 2)) for k, v in hits.items()), key=lambda kv: -kv[1])[:3])}
    for who, p, rad in (("cube", E.cell.location, F.CUBE / 2), ("patch", E.patch_at, 0.25)):
        x, y, z = screen(p)
        if z <= 0 or (who == "patch" and E.st["patch"]["hide"]):
            out[who] = {"in_frame": False}
            continue
        up = cam.matrix_world.to_3x3() @ Vector((0, 1, 0))
        out[who] = {"in_frame": 0 <= x <= 1 and 0 <= y <= 1, "x": round(x, 3), "y": round(y, 3), "distance": round((p - cl).length, 2),
                    "height": round(abs(screen(p + up * rad)[1] - screen(p - up * rad)[1]), 3)}
    if E.st["steve"].get("loc") is not None:
        out["bodies"] = {"in_frame": True, "overlaps": overlaps(E, dg)}
    return out


def lens(E, near=1.2):
    """What stands right in front of the lens (or around it): {object: share of the picture}. People may; the set may not."""
    import bpy
    dg = bpy.context.evaluated_depsgraph_get()
    m = E.cam.matrix_world
    o, f, hits = m.translation, E.cam.data.view_frame(scene=E.sc), {}
    for i in range(6):
        for j in range(6):
            p = f[2].lerp(f[1], (i + 0.5) / 6).lerp(f[3].lerp(f[0], (i + 0.5) / 6), (j + 0.5) / 6)
            d = (m @ p - o).normalized()
            a, left = o, near
            for _ in range(4):                                     # (what is hidden in the film is looked through)
                ok, at, _n, _i, ob, _m = E.sc.ray_cast(dg, a, d, distance=left)
                if not ok or not ob.original.hide_render:
                    break
                a, left = at + d * 0.002, left - (at - a).length - 0.002
                ok = False
                if left <= 0:
                    break
            if ok and not ob.name.startswith(("noob", "steve", "S_", "patch", "_")) and "fog" not in ob.name:
                hits[ob.name] = hits.get(ob.name, 0) + 1
    return {k: round(v / 36, 2) for k, v in hits.items()}


def overlaps(E, dg):
    """Bodies inside bodies: {"steve in noob_torso": depth in m, ...}, from points all over each surface."""
    import numpy as np
    cache = E.__dict__.setdefault("_surf", {})

    def points(ob, m):
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        if ob.name not in cache:                              # corners, plus points spread over every face
            tri = np.array([t.vertices[:] for t in me.loop_triangles] or np.zeros((0, 3)), int)
            a, b, c = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
            big = np.linalg.norm(np.cross(b - a, c - a), axis=1) > 0.003
            cache[ob.name] = tri[big]
        tri = cache[ob.name]
        w = [(i / 5, j / 5, 1 - i / 5 - j / 5) for i in range(6) for j in range(6 - i)]
        pts = [co] + [co[tri[:, 0]] * x + co[tri[:, 1]] * y + co[tri[:, 2]] * z for x, y, z in w]
        ev.to_mesh_clear()
        P = np.concatenate(pts)
        M = np.array(m)
        return P @ M[:3, :3].T + M[:3, 3]

    def inside(P, ob, m):
        bb = np.array([c[:] for c in ob.bound_box])
        lo, hi = bb.min(0), bb.max(0)
        Mi = np.array(m.inverted())
        L = P @ Mi[:3, :3].T + Mi[:3, 3]
        d = np.minimum(L - lo, hi - L).min(1)
        return float(d.max()) * m.to_scale().x if len(d) else 0.0
    out = {}
    S, N = E.S, E.N
    noob = [o for o in N.root.children_recursive if o.type == "MESH" and o.name.endswith("_mesh")]
    sm = [o for o in S.arm.children_recursive if o.type == "MESH" and not o.hide_render and "face" not in o.name]
    if (N.root.matrix_world.translation - S.holder.matrix_world.translation).length < 3.5:
        P = np.concatenate([points(o, S.holder.matrix_world @ o.matrix_world) for o in sm])
        for o in noob:
            d = inside(P, o, o.matrix_world)
            if d > 0.015:
                out[f"steve in {o.name}"] = round(d, 3)
    if (N.root.matrix_world.translation - E.cell.location).length < 4:
        for o in noob:
            d = inside(points(o, o.matrix_world), E.cell, E.cell.matrix_world)
            if d > 0.015:
                out[f"{o.name} in the cube"] = round(d, 3)
    return out


def motion(E, F, job, t0):
    """Position and turn of the camera and the cast on every frame of a range (JSON): a jump between two frames of one
    shot shows as a spike next to its neighbours, long before anyone renders it."""
    import bpy
    a, b = job["motion"]
    things = {"camera": E.cam, "patch": E.Pt.root, "noob": E.N.root, "steve": getattr(E.S, "holder", None) or E.S.root, "duck": getattr(E, "duck", None)}
    rows = []
    for f in range(int(round(a * F.FPS)), int(round(b * F.FPS))):
        t = f / F.FPS
        F.apply(E, t)
        bpy.context.view_layer.update()
        row = {"t": round(t, 4), "shot": list(F.cut_key(t)), "lens": E.cam.data.lens}
        for k, ob in things.items():
            if ob is not None:
                m = ob.matrix_world
                q = m.to_quaternion()
                row[k] = [round(x, 5) for x in (*m.translation, *q)]
        rows.append(row)
    os.makedirs(job["out"], exist_ok=True)
    with open(os.path.join(job["out"], "motion.json"), "w") as fo:
        json.dump(rows, fo)
    return {"ok": True, "measures": {}, "files": [], "seconds": round(time.time() - t0, 1)}


def do_live(E, F, job, tl):
    """A chapter without shot cards (finale5): its renderer is read again for every request, the built scene is kept."""
    import importlib
    import py_compile
    t0 = time.time()
    py_compile.compile(F.__file__, doraise=True)
    F = importlib.reload(F)
    F.align(tl)
    if job.get("fresh", True):                                    # measured again: the positions come from the code
        E._prep = E._planned = False
        for ob, o in getattr(E, "_view", None) or []:
            ob.hide_render, o.hide_render = False, True    # (the originals back, or the next request films bare hills)
        E._view = None
        F.prepare(E)
        F.setup_after_prepare(E)
        F.plan(E)
    if job.get("motion"):                                         # no pictures: where everything is, frame by frame
        return motion(E, F, job, t0)
    r = E.sc.render
    r.resolution_y = job.get("res", 360)
    r.resolution_x = int(round(r.resolution_y * 16 / 9 / 2)) * 2
    E.base_samples = E.sc.cycles.samples = job.get("samples", 16)
    r.use_motion_blur = bool(job.get("blur"))
    out = job["out"]
    os.makedirs(out, exist_ok=True)
    items = [(int(round(t * F.FPS)) + 1, t) for t in job["times"]]
    F.render_frames(E, out, items)
    files = [os.path.join(out, f"{f:04d}.png") for f, _ in items]
    sheet(files, job["times"], os.path.join(out, "sheet.jpg"), job.get("cols", 3), job.get("w", 640))
    return {"ok": True, "measures": {}, "files": files, "sheet": os.path.join(out, "sheet.jpg"), "seconds": round(time.time() - t0, 1)}


# ------------------------------------------------------------------ the server
def sheet(files, times, dst, cols=3, w=640):
    from PIL import Image, ImageDraw
    ims = [Image.open(f).convert("RGB") for f in files]
    h = round(w * ims[0].height / ims[0].width)
    rows = (len(ims) + cols - 1) // cols
    S = Image.new("RGB", (min(cols, len(ims)) * w, rows * h))
    d = ImageDraw.Draw(S)
    for i, (im, t) in enumerate(zip(ims, times)):
        x, y = i % cols * w, i // cols * h
        S.paste(im.resize((w, h), Image.LANCZOS), (x, y))
        d.rectangle((x, y, x + 74, y + 16), fill=(0, 0, 0))
        d.text((x + 4, y + 2), f"{t:.2f} s", fill=(255, 255, 255))
    S.save(dst, quality=90)


def describe(E, F):
    """The stage and the camera as plain numbers (what a card's author starts from)."""
    from mathutils import Quaternion, Vector

    def plain(v):
        if isinstance(v, dict):
            return {k: plain(x) for k, x in v.items()}
        if isinstance(v, (Vector, Quaternion, tuple, list)):
            return [plain(x) for x in v]
        return round(v, 3) if isinstance(v, float) else v
    h, cam = F.helper(E), E.cam
    st = plain(E.st)
    st["measured"] = plain({"noob_head": h.head("noob"), "noob_faces": h.face_dir("noob"), "noob_chest": h.chest(),
                            "steve_head": h.head("steve"), "steve_faces": h.face_dir("steve"), "cube": h.cube, "patch": h.patch})
    st["camera"] = plain({"loc": cam.matrix_world.translation, "aims_along": cam.matrix_world.to_3x3() @ Vector((0, 0, -1)),
                          "picture_up": cam.matrix_world.to_3x3() @ Vector((0, 1, 0)), "lens": cam.data.lens,
                          "fstop": cam.data.dof.aperture_fstop, "focus": cam.data.dof.focus_distance})
    return st


def do(E, F, job):
    import sandbox
    t0 = time.time()
    F.CARDS.clear()
    F.CARD_DIR = job.get("cards") or F.CARD_DIR
    for fn in sorted(os.listdir(F.CARD_DIR)) if os.path.isdir(F.CARD_DIR) else []:
        if fn.endswith(".py"):
            with open(os.path.join(F.CARD_DIR, fn)) as f:
                sandbox.check_card(f.read(), fn)
    r = E.sc.render
    r.resolution_y = job.get("res", 360)
    r.resolution_x = int(round(r.resolution_y * 16 / 9 / 2)) * 2
    E.base_samples = E.sc.cycles.samples = job.get("samples", 16)
    r.use_motion_blur = bool(job.get("blur"))
    r.use_persistent_data = bool(job.get("persistent"))      # (on: faster, but the faces' controls go stale: never)
    out = job["out"]
    os.makedirs(out, exist_ok=True)
    frames = [int(round(t * F.FPS)) + 1 for t in job["times"]]
    res = {"ok": True, "measures": {}}
    if job.get("measure", True):
        for f in frames:
            F.apply(E, (f - 1) / F.FPS)
            res["measures"][f"{(f - 1) / F.FPS:.2f}"] = measures(E, F)
            if job.get("describe"):
                res.setdefault("stage", {})[f"{(f - 1) / F.FPS:.2f}"] = describe(E, F)
    if job.get("sweep"):                                          # the whole shot, about every 0.17 s: does the camera pass through anything?
        a, b = job["sweep"]
        for f in range(int(a * F.FPS) + 1, int(b * F.FPS) + 1, 4):
            F.apply(E, (f - 1) / F.FPS)
            hit = {k: v for k, v in lens(E).items() if v >= 0.08}
            if hit:
                res.setdefault("lens", {})[f"{(f - 1) / F.FPS:.2f}"] = hit
    if job.get("render", True):
        F.render_frames(E, out, frames)
        files = [os.path.join(out, f"{f:04d}.png") for f in frames]
        sheet(files, [(f - 1) / F.FPS for f in frames], os.path.join(out, "sheet.jpg"), job.get("cols", 3))
        res.update({"files": files, "sheet": os.path.join(out, "sheet.jpg")})
    res["seconds"] = round(time.time() - t0, 1)
    return res


def serve(a):
    import importlib
    mod, prep = CHAPTERS[a.chapter]
    F = importlib.import_module(mod)
    prep = os.path.join(ROOT, prep)
    with open(os.path.join(prep, "timeline.json")) as f:
        tl = json.load(f)
    F.align(tl)
    a.tex_dir, a.res, a.samples = a.tex, 360, 16
    t0 = time.time()
    if a.profile:
        import cProfile
        pr = cProfile.Profile()
        E = pr.runcall(F.open_scene, tl, a)
        pr.dump_stats(a.profile)
    else:
        E = F.open_scene(tl, a)
    print(f"READY after {time.time() - t0:.0f} s", flush=True)
    with open(os.path.join(a.box, "ready"), "w") as f:
        f.write("ready")
    while not os.path.exists(os.path.join(a.box, "stop")):
        todo = sorted(x for x in os.listdir(a.box) if x.endswith(".job.json"))
        if not todo:
            time.sleep(0.2)
            continue
        p = os.path.join(a.box, todo[0])
        job = {}
        try:
            with open(p) as f:
                job = json.load(f)
            if job.get("py") and a.dev:                      # (local measuring only; never in the workflow)
                ns = {"E": E, "F": F, "res": {"ok": True}}
                with open(job["py"]) as f:
                    exec(compile(f.read(), job["py"], "exec"), ns)
                res = ns["res"]
            else:
                res = do_live(E, F, job, tl) if a.chapter == "finale5" else do(E, F, job)
        except Exception as e:
            tb = traceback.extract_tb(e.__traceback__)
            at = [f"{os.path.basename(x.filename)}:{x.lineno} {x.line}" for x in tb if job.get("cards") and job["cards"] in x.filename]
            res = {"ok": False, "error": f"{type(e).__name__}: {e}", "at": at[-3:], "trace": traceback.format_exc()[-1500:]}
        d = p.replace(".job.json", ".done.json")
        with open(d + ".tmp", "w") as f:
            json.dump(res, f)
        os.rename(d + ".tmp", d)
        os.rename(p, p.replace(".job.json", ".ran.json"))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve")
    s.add_argument("chapter", choices=list(CHAPTERS))
    s.add_argument("--tex", required=True)
    s.add_argument("--assets", required=True)
    s.add_argument("--box", required=True)
    s.add_argument("--voice", default="")
    s.add_argument("--profile")
    s.add_argument("--dev", action="store_true")
    q = sub.add_parser("ask")
    q.add_argument("box")
    q.add_argument("job")
    a = ap.parse_args()
    if a.cmd == "serve":
        serve(a)
    else:
        print(json.dumps(ask(a.box, json.loads(a.job)), indent=1))


if __name__ == "__main__":
    main()
