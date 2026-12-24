"""One marked moment of a chapter: which frames to render, and how they go back into the chapter.

    fix_moment.py order   ORDER.json                      -> the workflow's outputs
    fix_moment.py publish ORDER.json FRAMES CHAPTER OUT   -> run.json, sheet.jpg, moment.mp4, episode.mp4

ORDER: {id, round, kind: stills|motion|final, sha, look, prep, video, from, to, times}. `video` is the preview branch
that holds the chapter as it is now (at: its exact commit); its sound is kept exactly. Only text and numbers are read from the order.
"""
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = {"stills": (540, 10, 2), "motion": (540, 10, 14), "final": (1080, 24, 20)}      # height, samples, machines
FPS = 24


def read(path):
    with open(path) as f:
        o = json.load(f)
    ok = {"id": r"[a-z0-9][a-z0-9-]{0,60}", "sha": r"[0-9a-f]{40}", "look": r"[A-Za-z0-9_]+\.py", "prep": r"movie/[A-Za-z0-9_]+",
          "video": r"preview-[A-Za-z0-9._-]+", "kind": "stills|motion|final"}
    for k, rx in ok.items():
        if not re.fullmatch(rx, str(o.get(k, ""))):
            sys.exit(f"This order has a wrong {k}.")
    if not re.fullmatch(r"[0-9a-f]{40}", str(o.get("at") or "0" * 40)):
        sys.exit("This order has a wrong commit.")
    o["from"], o["to"] = float(o["from"]), float(o["to"])
    if not 0 <= o["from"] < o["to"] <= 600 or o["to"] - o["from"] > 20:
        sys.exit("The marked moment is too long or has no length.")
    return o


def frames(o):
    if o["kind"] == "stills":
        return sorted({int(round(float(t) * FPS)) + 1 for t in o["times"][:8]})
    return list(range(int(round(o["from"] * FPS)) + 1, int(round(o["to"] * FPS)) + 1))


def order(path):
    o = read(path)
    fr, (res, samples, machines) = frames(o), SIZE[o["kind"]]
    n = min(machines, len(fr))
    shards = [{"n": k, "times": ",".join("%.5f" % ((f - 1) / FPS) for f in fr[k::n])} for k in range(n)]
    for k, v in dict(shards=json.dumps(shards), sha=o["sha"], look=o["look"], prep=o["prep"], res=res, samples=samples, id=o["id"]).items():
        print(f"{k}={v}")


def sheet(files, out, cols=3, w=640):
    from PIL import Image, ImageDraw, ImageFont
    h = w * 9 // 16
    img = Image.new("RGB", (cols * w, -(-len(files) // cols) * h), (12, 14, 20))
    font = ImageFont.load_default(size=26)
    for i, (t, p) in enumerate(files):
        x, y = i % cols * w, i // cols * h
        img.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), (x, y))
        d = ImageDraw.Draw(img)
        d.rectangle((x, y, x + 96, y + 34), fill=(0, 0, 0))
        d.text((x + 8, y + 3), "%.2f s" % t, fill=(255, 255, 255), font=font)
    img.save(out, quality=86)


def run(*a):
    subprocess.run([str(x) for x in a], check=True)


def publish(path, got, chapter, out):
    o = read(path)
    os.makedirs(out, exist_ok=True)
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
            sheet([((f - 1) / FPS, p) for f, p in pick], os.path.join(out, "sheet.jpg"), cols=3 if len(pick) <= 9 else 4, w=640 if len(pick) <= 9 else 480)
        if r["ok"] and o["kind"] != "stills":
            join(o, got, chapter, out)
    except Exception as e:                                           # noqa: BLE001  (the Studio must hear of it, whatever it was)
        r.update(ok=False, machine=True, error=f"Putting it together failed: {e}"[-3000:])
    with open(os.path.join(out, "run.json"), "w") as f:
        json.dump(r, f, indent=1)
    print(json.dumps({k: v for k, v in r.items() if k != "error"}), r.get("error", "")[-1500:])


def join(o, got, chapter, out):
    import soundfile as sf
    prep = os.path.join(chapter, o["prep"])
    x, sr = sf.read(os.path.join(prep, "audio.flac"))
    sf.write("/tmp/moment.wav", x, sr)
    a, b = o["from"], o["to"]
    moment = os.path.join(out, "moment.mp4")
    run(sys.executable, os.path.join(HERE, "..", "..", "src", "movie_assemble.py"), os.path.join(prep, "timeline.json"), got, "/tmp/moment.wav", moment, "--start", a, "--end", b)
    old = "/tmp/chapter.mp4"
    for ref in [o.get("at"), o["video"]]:                              # the exact version first: a branch's newest file can be some minutes late there
        url = "https://raw.githubusercontent.com/%s/%s/episode.mp4" % (os.environ.get("GITHUB_REPOSITORY", "BagiTheKing/two-worlds-bot"), ref)
        if ref and subprocess.run(["curl", "-sSfL", "--retry", "4", "-o", old, url]).returncode == 0:
            break
    else:
        raise RuntimeError("the chapter's video could not be fetched")
    whole = os.path.join(out, "episode.mp4")
    for crf in (19, 23, 27):                                          # GitHub takes files up to 100 MB
        run("ffmpeg", "-y", "-loglevel", "error", "-i", old, "-i", moment, "-filter_complex",
            f"[0:v]fps={FPS},scale=1920:1080[b];[1:v]setpts=PTS-STARTPTS+{a:.5f}/TB[m];[b][m]overlay=eof_action=pass:enable='gte(t,{a - .01:.4f})*lt(t,{b - .01:.4f})'[v]",
            "-map", "[v]", "-map", "0:a?", "-c:a", "copy", "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-pix_fmt", "yuv420p", "-movflags", "+faststart", whole)
        if os.path.getsize(whole) < 95e6:
            break


if __name__ == "__main__":
    {"order": order, "publish": publish}[sys.argv[1]](*sys.argv[2:])
