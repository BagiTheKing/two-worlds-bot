"""The build job: Gemini writes a shot card, the bench stages it, a machine measures it, a second pass judges the pictures, and
it goes round again. Only cards that pass the fence (sandbox.py) are loaded; Claude has the last word on what is kept.

Job: {"kind": "build", "chapter": "finale4", "rounds": 4, "shots": [{"id": "S5", "times": [...], "brief": "...",
      "goals": [{"who": "steve", "what": "face_seen", "min": 0.7, "at": [21.2, 22.4]}, ...], "questions": ["..."]}]}
"""
import json
import os
import re
import shutil
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import bench
import media
import sandbox
from forge import arr, obj, prompt, text, N, S
from gemini import GeminiError

CARD = obj(plan=S, code=S)
JUDGE = obj(frames=arr(obj(t=N, what_a_stranger_sees=S)), goals=arr(obj(question=S, yes={"type": "BOOLEAN"}, why=S)),
            faults=arr(obj(t=N, what=S, fix=S)), score=N)
LOCK = threading.Lock()                                            # one bench, one attempt at a time


def missed(goals, measures):
    """The goals a machine can check: [text of each miss], and how many there were."""
    out, n = [], 0
    for g in goals:
        for t in g["at"]:
            n += 1
            key = min((k for k in measures if set(measures[k]) - {"lens"}), key=lambda k: abs(float(k) - t))
            v = measures[key].get(g["who"], {}).get(g["what"])
            who = f"{g['who']} {g['what']} at {t} s"
            if v is None or v is False:
                if g.get("max") is None or g["what"] == "in_frame":
                    out.append(f"{who}: not in the picture")
                continue
            if g.get("min") is not None and v < g["min"]:
                cov = measures[key][g["who"]].get("covered_by") if g["what"] == "face_seen" else None
                out.append(f"{who}: {v}, must be at least {g['min']}" + (f" (covered by {cov})" if cov else ""))
            if g.get("max") is not None and abs(v) > g["max"]:
                out.append(f"{who}: {v}, must be at most {g['max']}")
    for t, m in measures.items():                                  # and always: no body inside another
        n += 1
        o = m.get("bodies", {}).get("overlaps")
        if o:
            out.append(f"at {t} s bodies pass through each other (depth in m): {o}")
        n += 1
        if m.get("lens"):
            out.append(f"at {t} s the camera passes through the set, or something of the set fills the lens (share of the picture): {m['lens']}")
    return out, n


def short(m):
    return "\n".join(f"{t} s: " + json.dumps({k: v for k, v in d.items() if v.get("in_frame")}) for t, d in m.items())


def code_of(ans):
    c = ans["code"].strip()
    m = re.match(r"^```\w*\n(.*?)\n?```$", c, re.S)
    return (m.group(1) if m else c) + "\n"


class Shot:
    def __init__(self, g, job, sh, out, box):
        self.g, self.job, self.sh, self.box = g, job, sh, box
        self.dir = os.path.join(out, sh["id"].lower())
        os.makedirs(self.dir, exist_ok=True)
        os.chmod(self.dir, 0o777)
        self.log, self.best = [], None

    def stage(self, code, tag, render=True, describe=False):
        d = os.path.join(self.dir, tag)
        cards = os.path.join(d, "cards")
        os.makedirs(cards, exist_ok=True)
        os.chmod(d, 0o777)
        if code is not None:
            with open(os.path.join(cards, self.sh["id"].lower() + ".py"), "w") as f:
                f.write(code)
        with LOCK:
            r = bench.ask(self.box, {"cards": cards, "times": self.sh["times"], "sweep": [self.sh["times"][0], self.sh["times"][-1]], "out": d, "render": render, "res": 360,
                                        "samples": self.job.get("samples", 12), "describe": describe, "cols": 2}, timeout=900)
        for t, hit in (r.get("lens") or {}).items():                # what the sweep saw between the test pictures
            r["measures"].setdefault(t, {})["lens"] = {"in_frame": True, **hit}
        return r

    def write(self, parts, label):
        """A card that loads and runs; its own errors go back to its author (twice at most)."""
        for k in range(3):
            ans = self.g.ask(parts, CARD, prompt("stager"), label=f"{label} write", temperature=0.5)
            code = code_of(ans)
            try:
                sandbox.check_card(code, self.sh["id"])
                r = self.stage(code, f"{label.split()[-1]}_try{k}", render=False)
                if r["ok"]:
                    return ans["plan"], code, r
                err = r["error"] + " | " + " | ".join(r.get("at", []))
            except sandbox.Refused as e:
                err = str(e)
            self.log.append({"round": label, "error": err})
            parts = parts + [f"YOUR LAST FILE:\n{code}\nIT FAILED: {err}\nReturn the corrected complete file."]
        return None

    def weigh(self, n, plan, code, sheet, measures):
        """The machine's goals and the judge's eyes, as one mark out of 10."""
        sh = self.sh
        miss, total = missed(sh.get("goals", []), measures)
        v = self.g.ask(["REFERENCE FRAMES (a 9):"] + self.refs + [
            f"WHAT THE SHOT MUST DO:\n{sh['brief']}", "THE QUESTIONS:\n" + "\n".join("- " + q for q in sh.get("questions", [])),
            f"THE TEST FRAMES (left to right, top to bottom; times {sh['times']}):", {"image": sheet}, "Judge them."],
            JUDGE, prompt("judge"), label=f"{sh['id']} r{n} judge", temperature=0.1)
        yes = sum(q["yes"] for q in v["goals"]) / max(1, len(v["goals"]))
        a = {"round": n, "mark": round(4 * (1 - len(miss) / max(1, total)) + 3 * yes + 0.3 * v["score"], 2), "missed": miss, "score": v["score"],
             "judge": v, "plan": plan, "sheet": os.path.relpath(sheet, os.path.dirname(self.dir)), "code": code}
        self.log.append(a)
        print(f"[build] {sh['id']} round {n}: mark {a['mark']}, {len(miss)}/{total} goals missed, judge {v['score']}", flush=True)
        return a

    def run(self):
        sh, g = self.sh, self.g
        start = sh.get("start")
        code0 = text(start) if start else None
        now = self.stage(code0, "today", describe=True)
        if not now["ok"]:
            raise RuntimeError(f"{sh['id']}: the bench failed on today's staging: {now['error']}")
        goals = "\n".join(f"- {x['who']} {x['what']} at {x['at']} s: " + (f"at least {x['min']} " if x.get("min") is not None else "")
                          + (f"at most {x['max']}" if x.get("max") is not None else "") for x in sh.get("goals", []))
        ask0 = ["THE MANUAL:\n" + text("src/lookdev/f4cards/README.md"),
                "THE LEVEL THE CREATOR WANTS (reference frames of our own film):"] + self.refs + [
                f"YOUR SHOT, {sh['id']}, {sh['times'][0]}-{sh['times'][-1]} s. THE DIRECTOR SAYS:\n{sh['brief']}",
                "GOALS A MACHINE MEASURES (face_height and x, y are fractions of the picture, y from the top; turned_away_deg 0 = "
                "looking into the lens; head_roll_deg 0 = upright; face_seen 1 = nothing covers it):\n" + goals,
                "QUESTIONS THE JUDGE WILL ASK:\n" + "\n".join("- " + q for q in sh.get("questions", [])),
                "THE STAGE AS IT IS TODAY (st, plus the measured positions and the camera):\n" + json.dumps(now["stage"]),
                "TODAY'S FRAMES:", {"image": now["sheet"]}]
        if code0:
            ask0.append("TODAY'S CARD (keep what works):\n" + code0)
        parts = list(ask0) + ["Write the card."]
        if code0:                                                  # the start card is the one to beat
            b = self.best = self.weigh(0, "the start card", code0, now["sheet"], now["measures"])
            parts = list(ask0) + ["MACHINE GOALS TODAY'S CARD MISSES:\n" + ("\n".join("- " + m for m in b["missed"]) or "none"),
                                  "THE JUDGE SAYS:\n" + json.dumps({k: b["judge"][k] for k in ("goals", "faults", "score")}, indent=1),
                                  "Write a better card: fix the worst problem first, keep what works."]
        for n in range(1, self.job.get("rounds", 4) + 1):
            got = self.write(parts, f"{sh['id']} r{n}")
            if got is None:
                break
            plan, code, r = got
            a = self.weigh(n, plan, code, self.stage(code, f"r{n}")["sheet"], r["measures"])
            miss, verdict, mark = a["missed"], a["judge"], a["mark"]
            if self.best is None or mark > self.best["mark"]:
                self.best = a
            if not miss and verdict["score"] >= 8:
                break
            b = self.best
            parts = list(ask0) + [f"YOUR BEST CARD SO FAR (round {b['round']}):\n{b['code']}"]
            if b is not a:
                parts.append("ROUND %d WAS WORSE, don't go back to it: %s" % (n, "; ".join(miss[:4] + [f["what"] for f in verdict["faults"][:3]])))
            parts += ["ITS FRAMES:", {"image": os.path.join(os.path.dirname(self.dir), b["sheet"])},
                      "MACHINE GOALS IT MISSES:\n" + ("\n".join("- " + m for m in b["missed"]) or "none"),
                      "THE JUDGE SAYS:\n" + json.dumps({k: b["judge"][k] for k in ("goals", "faults", "score")}, indent=1),
                      "Write the next version: fix the worst problem first, keep what works."]
        if self.best:
            with open(os.path.join(self.dir, "best.py"), "w") as f:
                f.write(self.best["code"])
        return {"best": self.best and {k: v for k, v in self.best.items() if k != "code"},
                "log": [{k: v for k, v in x.items() if k not in ("code", "judge")} for x in self.log]}


def run(g, job, out):
    md = os.path.join(out, "media")
    os.makedirs(md, exist_ok=True)
    refs = []
    for r in job.get("references", []):
        src = media.fetch(r["media"], md)
        for t in r["at"]:
            refs.append({"image": media.frame(src, t, os.path.join(md, f"ref_{len(refs)}.jpg"), 960)})
    Shot.refs = refs
    box = os.path.join(out, "box")
    os.makedirs(box, exist_ok=True)
    os.chmod(out, 0o777)
    os.chmod(box, 0o777)
    given = os.environ.get("DUALFORGE_BOX")                         # a bench that is already running (local work)
    proc = None
    if given:
        box = given
    else:
        import soundfile
        import sys
        tex, voice = os.path.join(out, "media", "tex"), os.path.join(out, "media", "voice.wav")
        x, sr = soundfile.read(os.path.join(media.ROOT, "movie", job["chapter"], "voice.flac"))
        soundfile.write(voice, x, sr)
        media.sh(sys.executable, os.path.join(media.ROOT, "src", "textures.py"), tex)
        root = sandbox.copy(media.ROOT)    # its own repo to write in
        proc = sandbox.start([sys.executable, "-u", os.path.join(root, "tools", "dualforge", "bench.py"), "serve", job["chapter"],
                              "--tex", tex, "--assets", os.environ["DUALFORGE_ASSETS"], "--box", box, "--voice", voice],
                             root, os.path.join(out, "bench.log"))
    t0 = time.time()
    try:
        bench.wait_ready(box, proc=proc)
        print(f"[build] bench ready after {time.time() - t0:.0f} s", flush=True)
        reply, failed = {}, []

        def one(sh):
            s = Shot(g, job, sh, out, box)
            try:
                return s.run()
            except (GeminiError, RuntimeError, TimeoutError) as e:
                failed.append(f"{sh['id']}: {e}")
                return {"best": s.best and {k: v for k, v in s.best.items() if k != "code"}, "log": []}
        with ThreadPoolExecutor(job.get("parallel", 2)) as ex:
            for sh, r in zip(job["shots"], ex.map(one, job["shots"])):
                reply[sh["id"]] = r
    finally:
        if proc:
            with open(os.path.join(box, "stop"), "w") as f:
                f.write("stop")
            try:
                proc.wait(60)
            except Exception:
                proc.terminate()
            shutil.rmtree(box, ignore_errors=True)
    with open(os.path.join(out, "report.md"), "w") as f:
        f.write(report(job, reply, failed))
    if not any(r["best"] for r in reply.values()):
        raise RuntimeError("no shot got a usable card: " + " | ".join(failed))
    return {"shots": reply, "failed": failed}


def report(job, reply, failed):
    L = [f"# {job['title']}", ""]
    for k, r in reply.items():
        b = r["best"]
        L += [f"## {k}", ""]
        if not b:
            L += ["no usable card", ""]
            continue
        L += [f"Best: round {b['round']}, mark {b['mark']}/10, judge {b['score']:g}/10, card `{k.lower()}/best.py`, frames `{b['sheet']}`",
              "", "Plan: " + b["plan"], "", "Machine goals missed: " + ("; ".join(b["missed"]) or "none"), ""]
        L += [f"- {q['question']} **{'yes' if q['yes'] else 'NO'}** {q['why']}" for q in b["judge"]["goals"]]
        L += [f"- fault at {x['t']:.1f}: {x['what']} -> {x['fix']}" for x in b["judge"]["faults"]]
        L += ["", "Rounds: " + "; ".join(f"{x['round']}: {x['mark']}" if "mark" in x else f"{x['round']}: {x['error'][:160]}" for x in r["log"]), ""]
    if failed:
        L += ["## Not done", ""] + [f"- {x}" for x in failed]
    return "\n".join(L) + "\n"
