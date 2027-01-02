"""One marked moment of a chapter: which frames to render, and how they go back into the chapter.

    fix_moment.py order   ORDER.json                      -> the workflow's outputs
    fix_moment.py publish ORDER.json FRAMES CHAPTER OUT   -> run.json, sheet.jpg, moment.mp4, episode.mp4

`around` renders nothing: it answers with pictures of the film round the moment (sheet.jpg), of the whole scene it is in, two of every
shot (scene.jpg), and with where the shots change.
`motion` also renders two pictures before and two after the moment with the new code. They must be the film's own pictures, and
the moment must join them without a jump, or the fix goes back (run.json: ok false, seam true).

`whole` (the chapter's length): a new look for someone, in every shot. `motion` then draws the whole chapter quickly, finds the shots that
really changed (run.json: ranges) and puts only those into the film; `final` draws those again in full quality.

`marks`: one job with all corrections of a chapter: every sheet shows the moments in `times`, and run.json says which of them came out
exactly as they were (same).

ORDER: {id, round, kind: around|stills|motion|final, sha, look, prep, video, from, to, times}. `patch`: a repair of
this repository's own, laid upon `sha`. `video` is the preview branch
that holds the chapter as it is now (at: its exact commit); its sound is kept exactly. Only text and numbers are read from the order.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = {"around": (270, 1, 1), "stills": (540, 10, 2), "motion": (540, 10, 14), "final": (1080, 24, 20)}      # height, samples, machines
WIDE = {"motion": 40, "final": 60}                             # machines, when it is the whole chapter
FPS = 24


def read(path):
    with open(path) as f:
        o = json.load(f)
    ok = {"id": r"[a-z0-9][a-z0-9-]{0,60}", "sha": r"[0-9a-f]{40}", "look": r"[A-Za-z0-9_]+\.py", "prep": r"movie/[A-Za-z0-9_]+",
          "video": r"preview-[A-Za-z0-9._-]+", "kind": "around|stills|motion|final"}
    for k, rx in ok.items():
        if not re.fullmatch(rx, str(o.get(k, ""))):
            sys.exit(f"This order has a wrong {k}.")
    if not re.fullmatch(r"[0-9a-f]{40}", str(o.get("at") or "0" * 40)):
        sys.exit("This order has a wrong commit.")
    if not re.fullmatch(r"(dualforge/film/repairs/[a-z0-9-]+\.patch)?", str(o.get("patch") or "")):
        sys.exit("This order has a wrong patch.")
    o["from"], o["to"] = float(o["from"]), float(o["to"])
    if not 0 <= o["from"] < o["to"] <= 600 or o["to"] - o["from"] > 20:
        sys.exit("The marked moment is too long or has no length.")
    o["whole"] = float(o.get("whole") or 0)
    if not 0 <= o["whole"] <= 300:
        sys.exit("This chapter is too long to draw as a whole.")
    o["ranges"] = [[float(a), float(b)] for a, b in (o.get("ranges") or [])[:80]]
    if any(not 0 <= a < b <= o["whole"] + 0.1 for a, b in o["ranges"]) or (o["whole"] and o["kind"] == "final" and not o["ranges"]):
        sys.exit("This order has wrong shots.")
    return o


def frames(o):
    if o["kind"] == "stills":
        return sorted({int(round(float(t) * FPS)) + 1 for t in o["times"][:24 if o.get("marks") else 8]})
    if o["whole"] and o["kind"] in WIDE:
        R = [[0, o["whole"]]] if o["kind"] == "motion" else o["ranges"]
        return sorted({f for a, b in R for f in range(int(round(a * FPS)) + 1, int(round(b * FPS)) + 1)})
    return list(range(int(round(o["from"] * FPS)) + 1, int(round(o["to"] * FPS)) + 1))


def guards(o):
    """Two pictures on each side of a moving moment: (before, after), as frame numbers."""
    if o["kind"] != "motion" or o["whole"]:
        return [], []
    fr = frames(o)
    return [f for f in (fr[0] - 2, fr[0] - 1) if f >= 1], [fr[-1] + 1, fr[-1] + 2]


def order(path):
    o = read(path)
    fr, (res, samples, machines) = [] if o["kind"] == "around" else frames(o), SIZE[o["kind"]]
    machines = WIDE.get(o["kind"], machines) if o["whole"] else machines
    machines = 8 if o["kind"] == "stills" and o.get("marks") else machines
    fr = sorted(fr + sum(guards(o), []))
    n = min(machines, len(fr))
    shards = [{"n": k, "times": ",".join("%.5f" % ((f - 1) / FPS) for f in fr[k::n])} for k in range(n)]
    for k, v in dict(shards=json.dumps(shards), sha=o["sha"], look=o["look"], prep=o["prep"], res=res, samples=samples, id=o["id"], patch=o.get("patch") or "").items():
        print(f"{k}={v}")


def sheet(files, out, cols=3, w=640, film=()):
    from PIL import Image, ImageDraw, ImageFont
    h = w * 9 // 16
    img = Image.new("RGB", (cols * w, -(-len(files) // cols) * h), (12, 14, 20))
    font = ImageFont.load_default(size=26)
    for i, (t, p) in enumerate(files):
        x, y = i % cols * w, i // cols * h
        img.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), (x, y))
        d = ImageDraw.Draw(img)
        d.rectangle((x, y, x + (160 if p in film else 96), y + 34), fill=(0, 0, 0))
        d.text((x + 8, y + 3), "%.2f s%s" % (t, " film" if p in film else ""), fill=(255, 255, 255), font=font)
    img.save(out, quality=86)


def run(*a):
    subprocess.run([str(x) for x in a], check=True)


def film(video, first, last):
    """Small pictures of a video, frame number -> array: what is where, without the grain of a quick render."""
    import numpy as np
    w, h = 160, 90
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", video, "-vf", f"fps={FPS},trim=start_frame={max(0, first - 1)}:end_frame={last},scale={w}:{h}:flags=area,setpts=PTS-STARTPTS", "-vsync", "0",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(np.float32)
    a[:, 72:86] = 0                                                  # the words under the older films: the new pictures have none (watermark only)
    return {max(1, first) + i: x for i, x in enumerate(a)}


def far(a, b):
    """How different two small pictures are (0 to 255): the mean of the most different tenth, so that one body that moved counts."""
    import numpy as np
    d = np.abs(a - b).mean(2).ravel()
    return float(np.sort(d)[-len(d) // 10:].mean())


def spot(a, b):
    """The strongest difference in one place: the grain and softness of a quick render stay under 10, a new shape or colour is far above."""
    import numpy as np
    d = np.abs(a - b)[:, :160].reshape(45, 2, 80, 2, 3).mean((1, 3)) if a.shape[0] == 90 else np.abs(a - b)
    return float(np.sort(d.mean(2).ravel())[-12:].mean())


def cuts(P):
    """The frames at which another shot begins."""
    import numpy as np
    F = sorted(P)
    d = {f: far(P[f - 1], P[f]) for f in F[1:]}
    out = []
    for f, x in d.items():
        near = [d[g] for g in range(f - 4, f + 5) if g in d and g != f]
        if x > 40 and near and x > 2.5 * float(np.median(near)) + 12:
            out.append(f)
    return out


def changed(o, old, new):
    """The shots of the chapter that a new look really changed: [[from, to]], and the frame of each where it shows most."""
    import numpy as np
    A, B = film(old, 1, int(round(o["whole"] * FPS))), film(new, 1, 10 ** 6)
    last = min(max(A), max(B))
    S = sorted({1, *[c for c in cuts(A) if c <= last], last + 1})
    seen = [int(round(float(t) * FPS)) + 1 for t in (o.get("seen") or [])[:60]]
    R, best = [], []
    for p, q in zip(S, S[1:]):
        d = {f: spot(A[f], B[f]) for f in range(p, q)}
        x = sorted(d.values())
        if x[int(len(x) * 0.85)] > 14.0 or x[-min(3, len(x))] > 18.0 or (any(p <= f < q for f in seen) and x[-1] > 12.0):
            top = max(d, key=lambda f: d[f] - 0.02 * abs(f - (p + q) / 2))
            best.append(top)
            if R and abs(R[-1][1] - (p - 1) / FPS) < 1e-6:
                R[-1][1] = (q - 1) / FPS
            else:
                R.append([(p - 1) / FPS, (q - 1) / FPS])
    return [[round(a, 5), round(b, 5)] for a, b in R], best, [round((c - 1) / FPS, 4) for c in S[1:-1]]


SAME, JUMP, STILL = 10.0, 14.0, 9.0                                       # (the same picture, rendered quickly, measures 2 to 4)


def seams(o, old, wide, first):
    """What is wrong at the two ends of a moment, in words; nothing when it joins the film. `wide`: the new pictures with their guards."""
    before, after = guards(o)
    fr = frames(o)
    A = film(old, fr[0] - 8, fr[-1] + 10)
    N = {f + first - 1: p for f, p in film(wide, 1, 10 ** 6).items()}
    C, bad = cuts(A), []
    for side, G, at in (("before", before, o["from"]), ("after", after, o["to"])):
        off = [f for f in G if f in A and f in N and far(A[f], N[f]) > SAME]
        if off:
            bad.append(f"The code also changes the film {side} the moment: the picture at {(off[0] - 1) / FPS:.2f} s must come out exactly as it was, and it does not. "
                       f"Only {o['from']:.2f} to {o['to']:.2f} s may change.")
        a, b = (fr[0] - 1, fr[0]) if side == "before" else (fr[-1], fr[-1] + 1)
        pair = (A.get(a), N.get(b)) if side == "before" else (N.get(a), A.get(b))
        if b in C or any(p is None for p in pair):                    # another shot begins there anyway
            continue
        usual = [far(A[f], A[f + 1]) for f in range(a - 5, b + 5) if f in A and f + 1 in A and f + 1 not in C]
        usual += [far(N[f], N[f + 1]) for f in fr[:-1] if f in N and f + 1 in N and f + 1 not in C]
        own = far(A[a], A[b]) if a in A and b in A else 0.0            # where the film itself flies past, the joint may be as quick as the film is there
        if far(*pair) > max(JUMP + 1.5 * sorted(usual)[len(usual) // 2], 1.3 * own):
            bad.append(f"It jumps at {at:.2f} s, where the film {'goes over into the new pictures' if side == 'before' else 'goes on with its old pictures'}: camera, bodies and light "
                       f"must {'start from' if side == 'before' else 'arrive at'} exactly what the film shows there, in a natural movement, not in one step.")
    return bad, C


def around(o, old, out):
    """The film round the moment, up to where the shot changes, and the scene; the changes of shot."""
    fr = frames(o)
    P = film(old, 1, int(round(o["whole"] * FPS))) if o["whole"] else film(old, fr[0] - 12 * FPS, fr[-1] + 12 * FPS)
    C = cuts(P)
    end = min(next((f for f in C if f > fr[-1]), max(P)), fr[-1] + 48)
    a, z = max(min(P), fr[0] - 8), min(max(P), end + 2)
    pictures(o, old, [f for f in moments(o) if f <= max(P)] if o.get("marks") else sorted({int(round(a + (z - a) * i / 11)) for i in range(12)}), os.path.join(out, "sheet.jpg"))
    S = sorted({min(P), *C, max(P) + 1})
    shots = [(p, q) for p, q in zip(S, S[1:]) if q - p >= 3]
    mid = (fr[0] + fr[-1]) / 2
    shots = sorted(sorted(shots, key=lambda s: max(s[0] - mid, mid - s[1], 0))[:24 if o["whole"] else 12])        # the nearest shots, in order
    pictures(o, old, sorted({f for p, q in shots for f in (int(p + (q - p) * 0.25), int(p + (q - p) * 0.8))}), os.path.join(out, "scene.jpg"))
    return [round((f - 1) / FPS, 4) for f in C]


def moments(o):
    return sorted({int(round(float(t) * FPS)) + 1 for t in o["times"][:24]})


def pictures(o, old, pick, out):
    from PIL import Image
    fr = [0] if o.get("marks") else frames(o)
    d = out + ".d"
    os.makedirs(d, exist_ok=True)
    run("ffmpeg", "-y", "-loglevel", "error", "-i", old, "-vf", f"fps={FPS},select='{'+'.join(f'eq(n,{f - 1})' for f in pick)}',scale=640:-2", "-vsync", "0", f"{d}/%02d.png")
    files = []
    for i, f in enumerate(pick):
        p = f"{d}/{i + 1:02d}.png"
        if f in range(fr[0], fr[-1] + 1):                              # the marked ones in a red frame
            im = Image.open(p).convert("RGB")
            q = Image.new("RGB", im.size, (230, 40, 40))
            q.paste(im.crop((8, 8, im.width - 8, im.height - 8)), (8, 8))
            q.save(p)
        files.append(((f - 1) / FPS, p))
    sheet(files, out, cols=4, w=480)
    shutil.rmtree(d)


def publish(path, got, chapter, out):
    o = read(path)
    os.makedirs(out, exist_ok=True)
    if o["kind"] == "around":
        r = {"id": o["id"], "round": o["round"], "kind": "around", "from": o["from"], "to": o["to"], "ok": True}
        try:
            r["cuts"] = around(o, chapter_video(o), out)
        except Exception as e:                                       # noqa: BLE001
            r.update(ok=False, machine=True, error=f"The film round the moment could not be read: {e}"[-3000:])
        with open(os.path.join(out, "run.json"), "w") as f:
            json.dump(r, f, indent=1)
        return print(json.dumps(r))
    fr = frames(o)
    have = [(f, os.path.join(got, f"{f:04d}.png")) for f in fr]
    have = [(f, p) for f, p in have if os.path.exists(p)]
    logs = [open(p, errors="replace").read() for p in sorted(glob.glob(os.path.join(got, "failed-*.txt")))]
    r = {"id": o["id"], "round": o["round"], "kind": o["kind"], "from": o["from"], "to": o["to"], "ok": len(have) == len(fr), "frames": len(have), "of": len(fr)}
    if not r["ok"]:
        r["error"] = (logs[0] if logs else "Some machines stopped before their pictures were done.")[-6000:]
    subprocess.run(["cp", os.path.join(chapter, o["prep"], "timeline.json"), out], check=False)
    try:
        if have:
            pick = have if o["kind"] == "stills" else [have[int(i * (len(have) - 1) / 11)] for i in range(12)] if len(have) > 12 else have
            pick = [h for h in have if h[0] in set(moments(o))] or pick if o.get("marks") else pick
            sheet([((f - 1) / FPS, p) for f, p in pick], os.path.join(out, "sheet.jpg"), cols=3 if len(pick) <= 9 else 4, w=640 if len(pick) <= 9 else 480)
        if r["ok"] and o["kind"] != "stills":
            if o["whole"]:
                bad = relook(o, got, chapter, out, r)
            else:
                bad, r["cuts"] = join(o, got, chapter, out)
            if o["kind"] == "motion" and not o["whole"]:                                 # with the film's own picture on each side, to see whether it flows
                ends = [f for f in (fr[0] - 1, fr[-1] + 1) if f >= 1]
                run("ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/chapter.mp4", "-vf", f"fps={FPS},select='{'+'.join(f'eq(n,{f - 1})' for f in ends)}',scale=960:-2", "-vsync", "0", "/tmp/film%d.png")
                film_ = {f: f"/tmp/film{i + 1}.png" for i, f in enumerate(ends) if os.path.exists(f"/tmp/film{i + 1}.png")}
                pick = [have[int(i * (len(have) - 1) / 9)] for i in range(10)] if len(have) > 10 else have
                sheet([((f - 1) / FPS, p) for f, p in sorted([*pick, *film_.items()])], os.path.join(out, "sheet.jpg"), cols=4, w=480, film=set(film_.values()))
            if bad:
                r.update(ok=False, seam=True, error=("" if o["whole"] else "The new moment does not fit into the film yet:\n") + "\n".join(bad))
    except Exception as e:                                           # noqa: BLE001  (the Studio must hear of it, whatever it was)
        r.update(ok=False, machine=True, error=f"Putting it together failed: {e}"[-3000:])
    with open(os.path.join(out, "run.json"), "w") as f:
        json.dump(r, f, indent=1)
    print(json.dumps({k: v for k, v in r.items() if k != "error"}), r.get("error", "")[-1500:])


def chapter_video(o):
    old = "/tmp/chapter.mp4"
    for ref in [o.get("at"), o["video"]]:                              # the exact version first: a branch's newest file can be some minutes late there
        url = "https://raw.githubusercontent.com/%s/%s/episode.mp4" % (os.environ.get("GITHUB_REPOSITORY", "BagiTheKing/two-worlds-bot"), ref)
        if ref and subprocess.run(["curl", "-sSfL", "--retry", "4", "-o", old, url]).returncode == 0:
            break
    else:
        raise RuntimeError("the chapter's video could not be fetched")
    return old


def relook(o, got, chapter, out, r):
    """Someone's new look: only the shots in which it shows go into the film; every other one stays the film's own picture."""
    import soundfile as sf
    prep = os.path.join(chapter, o["prep"])
    x, sr = sf.read(os.path.join(prep, "audio.flac"))
    sf.write("/tmp/moment.wav", x, sr)
    new, old = "/tmp/new.mp4", chapter_video(o)
    run(sys.executable, os.path.join(HERE, "..", "..", "src", "movie_assemble.py"), os.path.join(prep, "timeline.json"), got, "/tmp/moment.wav", new, "--start", 0, "--end", o["whole"])
    if o["kind"] == "motion":
        o["ranges"], best, r["cuts"] = changed(o, old, new)
        if o.get("marks"):
            T = moments(o)
            A, B = film(old, 1, int(round(o["whole"] * FPS))), film(new, 1, 10 ** 6)
            r["same"] = [round((f - 1) / FPS, 4) for f in T if f in A and f in B and spot(A[f], B[f]) < STILL]
        if not o["ranges"]:
            return ["The pictures are the same as before in every shot: the new look does not show anywhere."]
        if o.get("marks"):                                            # the corrections themselves, as they came out
            return put_in(o, old, new, out, r)
        best = [best[int(i * (len(best) - 1) / 7)] for i in range(8)] if len(best) > 8 else best
        files, was = [], set()                                        # shot by shot: the film, and the same picture with the new look
        for f in best:
            p, q = f"/tmp/was{f}.png", f"/tmp/new{f}.png"
            for v, d in ((old, p), (new, q)):
                run("ffmpeg", "-y", "-loglevel", "error", "-i", v, "-vf", f"fps={FPS},select='eq(n,{f - 1})',scale=960:-2", "-frames:v", 1, d)
            was.add(p)
            files += [((f - 1) / FPS, p), ((f - 1) / FPS, q)]
        sheet(files, os.path.join(out, "sheet.jpg"), cols=4, w=480, film=was)
    return put_in(o, old, new, out, r)


def put_in(o, old, new, out, r):
    r["ranges"] = o["ranges"]
    on = "+".join(f"gte(t,{a - .01:.4f})*lt(t,{b - .01:.4f})" for a, b in o["ranges"])
    whole = os.path.join(out, "episode.mp4")
    for crf in (19, 23, 27):
        run("ffmpeg", "-y", "-loglevel", "error", "-i", old, "-i", new, "-filter_complex",
            f"[0:v]fps={FPS},scale=1920:1080[b];[1:v]fps={FPS}[m];[b][m]overlay=eof_action=pass:enable='{on}'[v]",
            "-map", "[v]", "-map", "0:a?", "-c:a", "copy", "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-pix_fmt", "yuv420p", "-movflags", "+faststart", whole)
        if os.path.getsize(whole) < 95e6:
            break
    run("ffmpeg", "-y", "-loglevel", "error", "-ss", f"{o['from']:.4f}", "-i", whole, "-t", f"{o['to'] - o['from']:.4f}", "-c:v", "libx264", "-crf", 18, "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart", os.path.join(out, "moment.mp4"))
    return []


def join(o, got, chapter, out):
    import soundfile as sf
    prep = os.path.join(chapter, o["prep"])
    x, sr = sf.read(os.path.join(prep, "audio.flac"))
    sf.write("/tmp/moment.wav", x, sr)
    a, b = o["from"], o["to"]
    moment = os.path.join(out, "moment.mp4")
    run(sys.executable, os.path.join(HERE, "..", "..", "src", "movie_assemble.py"), os.path.join(prep, "timeline.json"), got, "/tmp/moment.wav", moment, "--start", a, "--end", b)
    old = chapter_video(o)
    bad, C = [], []
    before, after = guards(o)
    if o["kind"] == "motion":
        last = int(round(float(json.load(open(os.path.join(prep, "timeline.json")))["length"]) * FPS))
        g = [f for f in before + after if f <= last and os.path.exists(os.path.join(got, f"{f:04d}.png"))]
        lo, hi = min(g + [frames(o)[0]]), max(g + [frames(o)[-1]])
        run(sys.executable, os.path.join(HERE, "..", "..", "src", "movie_assemble.py"), os.path.join(prep, "timeline.json"), got, "/tmp/moment.wav", "/tmp/wide.mp4", "--start", (lo - 1) / FPS, "--end", hi / FPS)
        bad, C = seams(o, old, "/tmp/wide.mp4", lo)
    whole = os.path.join(out, "episode.mp4")
    for crf in (19, 23, 27):                                          # GitHub takes files up to 100 MB
        run("ffmpeg", "-y", "-loglevel", "error", "-i", old, "-i", moment, "-filter_complex",
            f"[0:v]fps={FPS},scale=1920:1080[b];[1:v]setpts=PTS-STARTPTS+{a:.5f}/TB[m];[b][m]overlay=eof_action=pass:enable='gte(t,{a - .01:.4f})*lt(t,{b - .01:.4f})'[v]",
            "-map", "[v]", "-map", "0:a?", "-c:a", "copy", "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-pix_fmt", "yuv420p", "-movflags", "+faststart", whole)
        if os.path.getsize(whole) < 95e6:
            break
    return bad, [round((f - 1) / FPS, 4) for f in C]


if __name__ == "__main__":
    {"order": order, "publish": publish}[sys.argv[1]](*sys.argv[2:])
