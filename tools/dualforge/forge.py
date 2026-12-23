"""DualForge: Claude directs, Gemini does the heavy looking and the heavy drafting. One job file in, one short reply out.

    python tools/dualforge/forge.py run dualforge/inbox/<job>.json --out DIR

Kinds of job (see dualforge/README.md):
  probe   which models each key can use today
  review  watch a chapter shot by shot next to the reference chapters; every finding re-checked on full-size frames;
          then a cross-critique against Claude's own findings
  build   write code for one task, render it, judge it, repeat (tools/dualforge/build.py)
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
    refs = [(r["name"], media.proxy(media.fetch(r["media"], md), 480), r.get("clips") or [[0, 12]]) for r in job.get("references", [])]
    rules = text("story/creator_notes.md")
    spec = "\n\n".join(text(p) for p in job.get("spec", []))
    base = ["THE CREATOR'S RULES (every one binds):\n" + rules, "THE SHOT LIST FOR THIS CHAPTER:\n" + spec]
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
        if job["kind"] == "build":
            import build
            reply = build.run(g, job, a.out)
        else:
            reply = {"probe": probe, "review": review}[job["kind"]](g, job, a.out)
    except Exception as e:
        status = "failed"
        reply = {"error": str(e), "trace": traceback.format_exc()[-3000:]}
        print(reply["trace"], file=sys.stderr)
    tot = g.save_ledger()
    use = {k: sum(t[k] for t in tot.values()) for k in ("calls", "in", "out", "thinking")}
    with open(os.path.join(a.out, "reply.json"), "w") as f:
        json.dump({"job": job, **reply, "status": status, "minutes": round((time.time() - t0) / 60, 1), "gemini": use}, f, indent=1)
    print(status, json.dumps(tot))
    sys.exit(status != "ok")


if __name__ == "__main__":
    main()
