"""Gemini as a worker with hands: it reads the repo, changes files, has them checked, and its work is pushed to its own
branch, gemini/<job>. It never runs a command: it asks for one of the few actions below and this file does it.

Job: {"kind": "task", "title", "task": what to do, "base": branch to start from, "may_change": ["src/**"], "read_first": [...],
      "done_when": [...], "steps": 40}
"""
import difflib
import fnmatch
import json
import os
import re
import subprocess
import sys

import media
import sandbox
from gemini import GeminiError

# Whoever could change these could reach the keys or loosen the rules, so Gemini may read them and never write them.
PROTECTED = (".git", ".git/*", ".github/*", ".claude/*", "CLAUDE.md", "*/CLAUDE.md", "tools/dualforge/*", "dualforge/studio/*", "dualforge/inbox/*",
             ".env*", "*/.env*", ".gitmodules", ".gitattributes", "*/.gitattributes")
TEXT = (".py", ".md", ".json", ".txt", ".html", ".css", ".js", ".csv", ".srt", ".yml", ".yaml", ".toml", ".sh")
SECRET = re.compile(r"AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[0-9A-Za-z]{30,}|github_pat_\w{30,}|sk-[A-Za-z0-9_-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY")
MODEL = re.compile(r"\b(gemini|claude|gpt)-[a-z0-9.]*-?\d[\w.-]*", re.I)
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,60}")
BIG = 400_000


def allowed(path, may):
    """None if Gemini may write this path, else the reason."""
    p = path.replace("\\", "/")
    if p.startswith("/") or ".." in p.split("/") or p != os.path.normpath(p) or not p.strip():
        return "the path must be plain and inside the repo"
    low = p.lower()
    if any(fnmatch.fnmatch(low, x.lower()) for x in PROTECTED):
        return "this file is protected (keys, rules and workflows are not yours to change)"
    if may and not any(fnmatch.fnmatch(p, x) or p == x or p.startswith(x.rstrip("/*") + "/") for x in may):
        return "outside what this job may change: " + ", ".join(may)
    if not low.endswith(TEXT):
        return "only text files: " + " ".join(TEXT)
    return None


def bad_text(new, old=""):
    """What must never be pushed (only what is new counts)."""
    if len(new) > BIG:
        return "the file is too big"
    if SECRET.search(new) and not SECRET.search(old):
        return "it looks like it holds a key or a token"
    fresh = "\n".join(x[2:] for x in difflib.ndiff(old.splitlines(), new.splitlines()) if x.startswith("+ ")) if len(new) < 60_000 else new
    if MODEL.search(fresh):
        return "a model name or version must never be pushed"
    return None


class Tree:
    """The files as Gemini sees them: the base branch, with its changes on top (kept in memory until the end)."""

    def __init__(self, root, may):
        self.root, self.may, self.new = os.path.realpath(root), may, {}
        self.files = subprocess.run(["git", "-C", self.root, "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines()

    def names(self):
        return sorted((set(self.files) | {k for k, v in self.new.items() if v is not None}) - {k for k, v in self.new.items() if v is None})

    def old(self, p):
        full = os.path.realpath(os.path.join(self.root, p))
        if p not in self.files or not full.startswith(self.root + os.sep) or not os.path.isfile(full):
            return None
        with open(full, encoding="utf-8", errors="replace") as f:
            return f.read()

    def get(self, p):
        return self.new[p] if p in self.new else self.old(p)

    def put(self, p, text):
        if p in self.files and self.old(p) is None:
            return "REFUSED: not a plain file"
        why = allowed(p, self.may) or (bad_text(text, self.old(p) or "") if text is not None else None)
        if why:
            return "REFUSED: " + why
        self.new[p] = text
        if text == self.old(p):
            del self.new[p]
        return "ok"

    def diff(self):
        out = []
        for p in sorted(self.new):
            a, b = self.old(p) or "", self.new[p] or ""
            out += difflib.unified_diff(a.splitlines(1), b.splitlines(1), f"a/{p}", f"b/{p}")
        return "".join(x if x.endswith("\n") else x + "\n" for x in out)

    # ---- what Gemini can ask for
    def do(self, a):
        k, p = a["do"], (a.get("path") or "").strip()
        if k == "list":
            hit = [n for n in self.names() if fnmatch.fnmatch(n, p or "*") or n.startswith(p.rstrip("/") + "/")]
            return "\n".join(hit[:300]) + (f"\n... {len(hit) - 300} more" if len(hit) > 300 else "") or "nothing there"
        if k == "search":
            try:
                rx = re.compile(a.get("text") or "")
            except re.error as e:
                return f"bad pattern: {e}"
            out = []
            for n in self.names():
                if n.endswith(TEXT) and (not p or fnmatch.fnmatch(n, p) or n.startswith(p.rstrip("/") + "/")):
                    for i, line in enumerate((self.get(n) or "").splitlines(), 1):
                        if len(line) < 2000 and rx.search(line):
                            out.append(f"{n}:{i}: {line.strip()[:200]}")
                    if len(out) > 120:
                        break
            return "\n".join(out[:120]) or "no match"
        t = self.get(p)
        if k == "read":
            if t is None or not p.endswith(TEXT):
                return "no such text file"
            L = t.splitlines()
            i = max(1, int(a.get("from_line") or 1))
            j = min(len(L), int(a.get("to_line") or i + 399), i + 599)
            return f"{p}, lines {i}-{j} of {len(L)}:\n" + "\n".join(f"{n}\t{x}" for n, x in enumerate(L[i - 1:j], i))
        if k == "write":
            return self.put(p, a.get("text") or "")
        if k == "replace":
            n = (t or "").count(a.get("text") or "\0")
            if n != 1:
                return f"REFUSED: the old text must be there exactly once; it is there {n} times"
            return self.put(p, t.replace(a["text"], a.get("new_text") or "", 1))
        if k == "delete":
            return self.put(p, None) if t is not None else "no such file"
        return "unknown action"


def check(tree):
    """Every changed file read by a machine (never run)."""
    bad = []
    for p, t in tree.new.items():
        if t is None:
            continue
        try:
            if p.endswith(".py"):
                compile(t, p, "exec")
                if "/f4cards/" in p:
                    sandbox.check_card(t, os.path.basename(p))
                r = subprocess.run([sys.executable, "-m", "pyflakes"], input=t, capture_output=True, text=True)
                was = subprocess.run([sys.executable, "-m", "pyflakes"], input=tree.old(p) or "", capture_output=True, text=True)
                known = {x.split(" ", 1)[-1] for x in was.stdout.splitlines()}
                bad += [f"{p}: {x}" for x in r.stdout.splitlines() if x.split(" ", 1)[-1] not in known][:10]
            elif p.endswith(".json"):
                json.loads(t)
        except (SyntaxError, ValueError) as e:                      # (sandbox.Refused and JSON errors are ValueErrors)
            bad.append(f"{p}: {type(e).__name__}: {e}")
    return bad


def base_tree(job):
    """The base branch in a folder of its own (the checkout that holds this code is never touched)."""
    b = job.get("base")
    if not b:
        return media.ROOT, subprocess.run(["git", "-C", media.ROOT, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,100}", b) or ".." in b:
        raise RuntimeError("the base is not a branch name")
    subprocess.run(["git", "-C", media.ROOT, "fetch", "-q", "--depth", "1", "origin", f"refs/heads/{b}"], check=True)
    sha = subprocess.run(["git", "-C", media.ROOT, "rev-parse", "FETCH_HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    d = os.path.join("/tmp", "dualforge_base_" + sha[:12])
    if not os.path.isdir(d):
        subprocess.run(["git", "-C", media.ROOT, "worktree", "add", "-q", "--detach", d, sha], check=True)
    return d, sha


def run(g, job, out):
    from forge import S, N, arr, enum, obj, prompt
    STEP = obj(req=["thought", "actions"], thought=S, title=S, summary=S, actions=arr(obj(
        req=["do"], do=enum("list", "search", "read", "write", "replace", "delete", "done"), path=S, text=S, new_text=S, from_line=N, to_line=N)))
    LOOK = obj(verdict=enum("good", "fix"), problems=arr(S), risk=S)
    root, sha = base_tree(job)
    T = Tree(root, job.get("may_change") or [])
    rules = [f"THE RULES OF THIS PROJECT ({p}):\n{T.old(p)}" for p in ("CLAUDE.md", "story/creator_notes.md") if T.old(p)]
    ask0 = ["THE JOB:\n" + job["task"], "IT IS DONE WHEN:\n" + "\n".join("- " + x for x in job.get("done_when", ["the job above is done, and nothing else changed"])),
            "YOU MAY CHANGE: " + (", ".join(T.may) or "any text file that is not protected")] + rules
    for p in job.get("read_first", []):
        ask0.append(T.do({"do": "read", "path": p}))
    log, looks, title, summary, left, steps = [], 0, job["title"], "", [], int(min(job.get("steps", 40), 80))
    for n in range(1, steps + 1):
        keep, size = [], 0
        for x in reversed(log):                                     # the newest first, as much as fits
            size += len(x)
            if size > 260_000:
                keep.append("(older steps left out; read a file again if you need it)")
                break
            keep.append(x)
        r = g.ask(ask0 + ["YOUR STEPS SO FAR:"] + keep[::-1] + [f"CHANGED SO FAR: {', '.join(sorted(T.new)) or 'nothing'}", f"Step {n} of {steps}. What next?"],
                  STEP, prompt("worker"), label=f"step {n}", temperature=0.2, max_tokens=60000)
        done, got = False, []
        for a in r["actions"][:12]:
            if a["do"] == "done":
                done = True
                continue
            got.append(f"[{a['do']} {a.get('path', '')} {(a.get('text') or '')[:80] if a['do'] == 'search' else ''}]\n{T.do(a)}")
        print(f"[task] step {n}: " + "; ".join(f"{a['do']} {a.get('path', '')}" for a in r["actions"]), flush=True)
        log.append(f"STEP {n}: {r['thought']}\n" + "\n".join(got))
        if not done:
            continue
        title, summary = (r.get("title") or title).strip().splitlines()[0][:90], r.get("summary") or summary
        bad = check(T)
        if bad:
            log.append("THE CHECKS FAILED, so it is not done:\n" + "\n".join(bad))
            continue
        if not T.new:
            break
        if looks < 2:                                               # a second, colder look at the whole change
            looks += 1
            v = g.ask(ask0 + ["THE CHANGE:\n" + T.diff()[:200_000], "Judge it."], LOOK, prompt("second_look"), label=f"second look {looks}", temperature=0)
            if v["verdict"] == "fix" and v["problems"]:
                log.append("A SECOND PAIR OF EYES FOUND:\n" + "\n".join("- " + x for x in v["problems"]) + "\nFix what is right, say why for what is not.")
                left = v["problems"]
                continue
        left = []
        break
    else:
        left = check(T) + ["it ran out of steps before it said it was done"]
    why = bad_text(title + "\n" + summary)
    if why:
        title, summary = job["title"], ""
    diff = T.diff()
    with open(os.path.join(out, "changes.json"), "w") as f:
        json.dump({"base": sha, "base_branch": job.get("base"), "title": title, "summary": summary, "may_change": T.may, "files": T.new}, f)
    with open(os.path.join(out, "changes.diff"), "w") as f:
        f.write(diff)
    with open(os.path.join(out, "report.md"), "w") as f:
        f.write("\n".join([f"# {title}", "", summary or "(no summary)", "", "## Files", ""] + [f"- {p}" + (" (deleted)" if T.new[p] is None else "") for p in sorted(T.new)]
                          + ["", "## Still open", ""] + [f"- {x}" for x in left or ["nothing"]]) + "\n")
    if not T.new:
        raise GeminiError("Gemini finished without changing a file: " + (summary or "no reason given"))
    return {"title": title, "summary": summary, "files": sorted(T.new), "open": left, "steps": n}
