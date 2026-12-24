"""DualForge: Claude directs, Gemini does the heavy looking and the heavy drafting. One job file in, one short reply out.

    python tools/dualforge/forge.py run dualforge/inbox/<job>.json --out DIR

Kinds of job (see dualforge/README.md):
  probe   which models each key can use today
  review  watch a chapter shot by shot next to the reference chapters; every finding re-checked on full-size frames;
          then a cross-critique against Claude's own findings
  build   write a shot card, stage it, measure it, judge it, repeat (tools/dualforge/build.py)
  task    change files in the repo and push them to a branch of its own, gemini/<job> (tools/dualforge/task.py, push.py)
  ask     one question about files, a video or pictures; the answer is the report
  compare two versions of a video, moment by moment: what got better, what got worse
"""
import argparse
import json
import os
import sys
import time
import traceback
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import media                                                      # noqa: E402
from gemini import Gemini, GeminiError                             # noqa: E402

ROOT = media.ROOT


def prompt(name):
    with open(os.path.join(HERE, "prompts", name + ".md")) as f:
        return f.read()


def text(path):
    with open(os.path.join(ROOT, path)) as f:
        return f.read()


S, N, A, O = ({"type": t} for t in ("STRING", "NUMBER", "ARRAY", "OBJECT"))


def obj(req=None, **props):
    return {**O, "properties": props, "required": req or list(props), "propertyOrdering": list(props)}


def arr(items):
    return {**A, "items": items}


def enum(*v):
    return {**S, "enum": list(v)}


FINDING = obj(start=N, end=N, what_i_see=S, why_it_fails=S, fix=S,
              category=enum("animation", "contact_or_clipping", "framing", "lighting", "continuity", "story", "sound",
                            "effects", "faces"),
              severity=enum("must_fix", "should_fix", "polish"))
SHOT = obj(describe=S, reference_gap=S, score=N, findings=arr(FINDING))
VERDICT = obj(id=S, really_there=S, verdict=enum("confirmed", "wrong", "unclear"))
CROSS = obj(on_b=arr(obj(b_id=S, answer=enum("agree", "disagree", "partly"), what_i_see=S)),
            dropped=arr(obj(id=S, why=S)),
            merged=arr(obj(rank=N, shot=S, start=N, end=N, problem=S, fix=S, from_ids=arr(S),
                           severity=enum("must_fix", "should_fix", "polish"))),
            overall=S)


def probe(g, job, out):
    res = {}
    for m in dict.fromkeys(g.ranked("deep")[:4] + g.ranked("fast")[:4]):
        import requests
        for ki, k in enumerate(g.keys):
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", timeout=90,
                              headers={"x-goog-api-key": k}, json={"contents": [{"parts": [{"text": "Reply with OK."}]}]})
            res.setdefault(m, []).append("ok" if r.ok else f"HTTP {r.status_code}" + (" no quota" if "limit: 0" in r.text else ""))
    print(json.dumps(res, indent=1))                                # (names stay in the run's log, never in what is pushed)
    return {"keys": len(g.keys), "per_key": [sum(v[i] == "ok" for v in res.values()) for i in range(len(g.keys))]}


def review(g, job, out):
    md = os.path.join(out, "media")
    os.makedirs(md, exist_ok=True)
    src = media.fetch(job["media"], md)
    vid = media.proxy(src)
    length = media.duration(src)
    if not job.get("shots"):                                      # no shot list given: pieces of about 6 s
        n = max(1, round(length / 6))
        job["shots"] = [{"id": f"S{i + 1}", "start": round(i * length / n, 1), "end": round((i + 1) * length / n, 1), "about": "(not described: say what you see)"}
                        for i in range(n)]
    refs = [(r["name"], media.proxy(media.fetch(r["media"], md), 480), r.get("clips") or [[0, 12]]) for r in job.get("references", [])]
    rules = text("story/creator_notes.md")
    spec = "\n\n".join(text(p) for p in job.get("spec", []))
    base = ["THE CREATOR'S RULES (every one binds):\n" + rules, "THE SHOT LIST FOR THIS CHAPTER:\n" + (spec or "(none given)")]
    for name, p, clips in refs:
        for a, b in clips:
            base += [f"REFERENCE LEVEL, {name} ({a}-{b} s). This is how good it must look and move:",
                     {"video": p, "fps": 2, "start": a, "end": b}]

    def one(sh):
        a, b = max(0, sh["start"] - 0.4), min(length, sh["end"] + 0.4)
        ask = (f"Now review SHOT {sh['id']} ({sh['start']}-{sh['end']} s on the clock): {sh['about']}\n"
               "The clip runs 0.4 s into its neighbours so you can judge the cuts. First describe what happens, moment by "
               "moment, then compare with the references, then list findings. Score 1-10 where the references are 9.")
        return sh["id"], g.ask(base + [f"THE CHAPTER, {a:.1f}-{b:.1f} s:", {"video": vid, "fps": job.get("fps", 8), "start": a, "end": b}, ask],
                               SHOT, prompt("critic"), label=f"shot {sh['id']}")

    def whole():
        ask = ("Now watch the WHOLE chapter with its sound, as a stranger who knows nothing. Does the story read? Does each cut "
               "follow? Pacing, music, silences, lines clear? Report only faults that need the whole chapter to see (story, "
               "continuity across shots, pacing, sound). Score 1-10 where the references are 9.")
        return "whole", g.ask(base + ["THE CHAPTER:", {"video": vid, "fps": 2}, ask], SHOT, prompt("critic"), label="whole chapter")
    shots, failed = {}, []
    with ThreadPoolExecutor(job.get("parallel", 3)) as ex:
        futs = {ex.submit(one, sh): sh["id"] for sh in job["shots"]}
        futs[ex.submit(whole)] = "whole"
        for f, name in futs.items():
            try:
                k, v = f.result()
                shots[k] = v
            except GeminiError as e:
                failed.append(f"{name}: {e}")
    if not shots:
        raise GeminiError("no shot could be reviewed:\n" + "\n".join(failed))
    # ---- every finding again, on full-size frames, by a second pass that doesn't trust the first
    items = []
    for k, v in shots.items():
        for i, f in enumerate(v["findings"], 1):
            items.append({"id": f"G-{k}.{i}", "shot": k, **f})
    fr = os.path.join(out, "evidence")
    os.makedirs(fr, exist_ok=True)

    def check(chunk):
        parts = []
        for it in chunk:
            a, b = it["start"], max(it["end"], it["start"])
            ts = [a, (a + b) / 2, b] if b - a > 0.3 else [a - 0.2, a, a + 0.2]
            parts.append(f"REPORT {it['id']} at {a:.1f}-{b:.1f} s: {it['what_i_see']} | {it['why_it_fails']}")
            for j, t in enumerate(ts):
                t = min(max(0.0, t), length - 0.1)
                parts += [f"frame at {t:.2f} s:", {"image": media.frame(src, t, os.path.join(fr, f"{it['id']}_{j}.jpg"))}]
        return g.ask(parts + ["Judge every report above."], arr(VERDICT), prompt("verifier"), tier="fast", label="verify", temperature=0)
    vis = [it for it in items if it["category"] not in ("sound", "story")]
    verdicts = {}
    with ThreadPoolExecutor(job.get("parallel", 3)) as ex:
        for f in [ex.submit(check, vis[i:i + 4]) for i in range(0, len(vis), 4)]:
            try:
                verdicts.update({v["id"]: v for v in f.result()})
            except GeminiError as e:
                failed.append(f"verify: {e}")
    for it in items:
        v = verdicts.get(it["id"])
        it["check"] = v["verdict"] if v else "not checked"
        it["really_there"] = v["really_there"] if v else ""
    kept = [it for it in items if it["check"] != "wrong"]
    reply = {"scores": {k: v["score"] for k, v in shots.items()}, "gaps": {k: v["reference_gap"] for k, v in shots.items()},
             "findings": kept, "rejected": [it for it in items if it["check"] == "wrong"], "failed": failed}
    # ---- the argument: Gemini meets Claude's list only now
    if job.get("claude_findings"):
        mine = json.loads(text(job["claude_findings"]))
        try:
            reply["cross"] = g.ask(["THE CREATOR'S RULES:\n" + rules, "THE CHAPTER:", {"video": vid, "fps": 4},
                                    "YOUR VERIFIED FINDINGS (A):\n" + json.dumps(kept, indent=1),
                                    "B'S FINDINGS:\n" + json.dumps(mine, indent=1), "Argue it out."],
                                   CROSS, prompt("cross"), label="cross-critique")
        except GeminiError as e:
            failed.append(f"cross: {e}")
    with open(os.path.join(out, "report.md"), "w") as f:
        f.write(report(job, reply))
    return reply


def cuts(media_, clips, md, fps=4):
    """A video as parts of a question: each [from, to] piece, or the whole."""
    v = media.proxy(media.fetch(media_, md))
    if not clips:
        return [{"video": v, "fps": 2}]
    return [x for a, b in clips for x in (f"{a:g}-{b:g} s:", {"video": v, "fps": fps, "start": a, "end": b})]


def ask(g, job, out):
    md = os.path.join(out, "media")
    os.makedirs(md, exist_ok=True)
    parts = []
    for p in job.get("files", []):
        full = os.path.realpath(os.path.join(ROOT, p))
        if not full.startswith(os.path.realpath(ROOT) + os.sep):
            raise ValueError(f"{p} is outside the repo")
        parts.append({"image": full} if p.lower().endswith((".png", ".jpg", ".jpeg", ".webp")) else f"FILE {p}:\n{text(p)}")
    for m in job.get("videos", []):
        parts += [f"VIDEO {m.get('name', m['media'])}"] + cuts(m["media"], m.get("clips"), md)
    a = g.ask(parts + ["THE QUESTION:\n" + job["question"]], system=prompt("answer"), label="ask", temperature=0.4)
    with open(os.path.join(out, "report.md"), "w") as f:
        f.write(f"# {job['title']}\n\n{a}\n")
    return {"answer": a}


MOMENT = obj(start=N, end=N, old=S, new=S, better=enum("new", "old", "same"), fix=S)
VERSUS = obj(moments=arr(MOMENT), asked=arr(obj(change=S, done=enum("yes", "partly", "no"), what_i_see=S)), score_old=N, score_new=N, overall=S)


def compare(g, job, out):
    md = os.path.join(out, "media")
    os.makedirs(md, exist_ok=True)
    c = job.get("clips")
    v = g.ask(["THE CREATOR'S RULES:\n" + text("story/creator_notes.md"), "THE OLD VERSION"] + cuts(job["old"], c, md) + ["THE NEW VERSION"]
              + cuts(job["new"], c, md) + ["WHAT WAS SUPPOSED TO CHANGE:\n" + ("\n".join("- " + x for x in job.get("asked", [])) or "(not said)"),
                                          "Compare them."], VERSUS, prompt("compare"), label="compare")
    L = [f"# {job['title']}", "", f"Old {v['score_old']:g}, new {v['score_new']:g} (out of 10).", "", v["overall"], "", "## What was asked", ""]
    L += [f"- **{x['done']}**: {x['change']}. {x['what_i_see']}" for x in v["asked"]] + ["", "## Moment by moment", ""]
    L += [f"- {m['start']:.1f}-{m['end']:.1f} s, better: **{m['better']}**. Old: {m['old']} New: {m['new']}" + (f" Fix: {m['fix']}" if m["fix"].strip() else "") for m in v["moments"]]
    with open(os.path.join(out, "report.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    return {"compare": v}


def flowtest(g, job, out):
    """The Studio's filming, worked by the real Gemini, on a stand-in of the Flow page."""
    import subprocess
    import imageio_ffmpeg
    clip = "/tmp/flowtest.mp4"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=1280x720:d=8", "-pix_fmt", "yuv420p", clip], check=True)
    r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "flowtest", "run.js"), "gemini"], capture_output=True, text=True, timeout=3000,
                       env={**os.environ, "CLIP": clip, "DUALFORGE_CHROME_ARGS": "--headless=new --no-sandbox"})
    with open(os.path.join(out, "report.md"), "w") as f:
        f.write("# Filming test\n\n```\n" + r.stdout[-12000:] + "\n" + r.stderr[-2000:] + "\n```\n")
    if r.returncode:
        raise RuntimeError("the filming test failed")
    return {"passed": True}


def report(job, r):
    L = [f"# {job['title']}", "", "Scores (references = 9): " + ", ".join(f"{k} {v:g}" for k, v in sorted(r["scores"].items())), ""]
    if r.get("cross"):
        c = r["cross"]
        L += [c["overall"], "", "## The merged list", ""]
        for m in sorted(c["merged"], key=lambda m: m["rank"]):
            L.append(f"{m['rank']:g}. **{m['shot']} {m['start']:.1f}-{m['end']:.1f} [{m['severity']}]** {m['problem']} -> {m['fix']} ({', '.join(m['from_ids'])})")
        L += ["", "## On Claude's findings", ""] + [f"- {x['b_id']}: **{x['answer']}**. {x['what_i_see']}" for x in c["on_b"]]
        L += ["", "Dropped by Gemini: " + ("; ".join(f"{x['id']} ({x['why']})" for x in c["dropped"]) or "none")]
    L += ["", "## Gemini's findings", ""]
    for it in r["findings"]:
        L.append(f"- {it['id']} {it['start']:.1f}-{it['end']:.1f} [{it['severity']}, {it['check']}] {it['what_i_see']} -> {it['fix']}")
    L += ["", f"Rejected on the frames: {len(r['rejected'])}"] + [f"- {it['id']} {it['what_i_see']} (really: {it['really_there']})" for it in r["rejected"]]
    if r["failed"]:
        L += ["", "## Not done", ""] + [f"- {x}" for x in r["failed"]]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run"])
    ap.add_argument("job")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.job) as f:
        job = json.load(f)
    os.makedirs(a.out, exist_ok=True)
    g = Gemini(a.out, os.environ.get("DUALFORGE_CACHE"))
    t0, status = time.time(), "ok"
    try:
        kinds = {"flowtest": flowtest, "probe": probe, "review": review, "ask": ask, "compare": compare}
        if job["kind"] in ("build", "task", "video"):
            reply = __import__(job["kind"]).run(g, job, a.out)
        elif job["kind"] in kinds:
            reply = kinds[job["kind"]](g, job, a.out)
        else:
            raise ValueError(f"no such kind of job: {job['kind']}")
    except Exception as e:
        status = "failed"
        reply = {"error": str(e), "trace": traceback.format_exc()[-3000:]}
        if not os.path.exists(os.path.join(a.out, "report.md")):
            with open(os.path.join(a.out, "report.md"), "w") as f:
                f.write(f"# {job.get('title', 'Job')}: it failed\n\n{type(e).__name__}: {str(e)[:1500]}\n")
        print(reply["trace"], file=sys.stderr)
    rep = os.path.join(a.out, "report.md")                         # what is published never names a model
    if os.path.exists(rep):
        import task
        with open(rep) as f:
            t = f.read()
        with open(rep, "w") as f:
            f.write(task.MODEL.sub("[a model]", t))
        reply = json.loads(task.MODEL.sub("[a model]", json.dumps(reply)))
    tot = g.save_ledger()
    use = {k: sum(t[k] for t in tot.values()) for k in ("calls", "in", "out", "thinking")}
    with open(os.path.join(a.out, "reply.json"), "w") as f:
        json.dump({"job": job, **reply, "status": status, "minutes": round((time.time() - t0) / 60, 1), "gemini": use}, f, indent=1)
    print(status, json.dumps(tot))
    sys.exit(status != "ok")


if __name__ == "__main__":
    main()
