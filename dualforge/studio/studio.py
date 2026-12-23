"""DualForge Studio: the desk where you give Gemini work and read what it did. Runs only on your computer.

    python studio.py            opens http://127.0.0.1:8765

It uses your own git sign-in, so there is no key or password in here. Jobs run on GitHub, where the Gemini keys already are.
Everything it needs from the repository goes to the folder `data` next to this file.
"""
import http.server
import json
import mimetypes
import os
import re
import secrets
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
GIT = os.path.join(DATA, "repo.git")
VERSION = "2.0"
SETTINGS = {"repo": "BagiTheKing/two-worlds-bot", "tools_branch": "claude/elegant-archimedes-wszq7r", "port": 8765}
OWN = ("studio.py", "studio.html", "presets.json", "READ ME FIRST.txt")
KEY = secrets.token_urlsafe(24)                                    # only the page this program opened may give orders
LOCK = threading.RLock()
NAME = re.compile(r"[a-z0-9][a-z0-9._-]{0,50}")
BRANCH = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,120}")
KINDS = ("ask", "review", "compare", "task", "build", "probe")
SECRET = re.compile(r"AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[0-9A-Za-z]{30,}|github_pat_\w{30,}|sk-[A-Za-z0-9_-]{30,}")


class Trouble(Exception):
    """Something to tell the person, in plain words."""


def settings():
    p = os.path.join(HERE, "settings.json")
    s = dict(SETTINGS)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            s.update(json.load(f))
    return s


def remote():
    r = settings()["repo"]
    return r if "://" in r or os.path.isabs(r) else f"https://github.com/{r}.git"


def git(*a, stdin=None, env=None, raw=False, ok=False, timeout=240):
    e = {**os.environ, "GIT_TERMINAL_PROMPT": "0", **(env or {})}
    flags = {"creationflags": 0x08000000} if os.name == "nt" else {}
    try:
        r = subprocess.run(["git", "--git-dir", GIT, *a], input=stdin, capture_output=True, env=e, timeout=timeout, **flags)
    except FileNotFoundError:
        raise Trouble("Git is not installed on this computer. Get it from https://git-scm.com/downloads, then start the Studio again.")
    except subprocess.TimeoutExpired:
        raise Trouble("GitHub took too long to answer. Check your internet connection and try again.")
    if r.returncode and not ok:
        m = re.sub(r"://[^@/\s]*@", "://", r.stderr.decode("utf-8", "replace"))
        low = m.lower()
        if any(x in low for x in ("could not read username", "authentication failed", "permission to", "403", "terminal prompts disabled")):
            raise Trouble("GitHub does not know you on this computer yet, or this account may not push. Sign in once with GitHub Desktop, or with "
                          "the command  gh auth login  and then  gh auth setup-git , and try again.")
        if "could not resolve host" in low or "unable to access" in low:
            raise Trouble("I can't reach GitHub. Check your internet connection.")
        raise Trouble(f"git {a[0]}: {m.strip()[-400:]}")
    return r.stdout if raw else r.stdout.decode("utf-8", "replace").strip()


def setup():
    os.makedirs(DATA, exist_ok=True)
    if not os.path.isdir(GIT):
        subprocess.run(["git", "init", "-q", "--bare", GIT], check=True, capture_output=True)
    git("config", "remote.origin.url", remote())
    git("config", "remote.origin.promisor", "true")                # files come only when they are looked at: small and quick
    git("config", "remote.origin.partialclonefilter", "blob:none")


def fetch(branch):
    if not BRANCH.fullmatch(branch) or ".." in branch:
        raise Trouble("That is not a branch name.")
    git("fetch", "-q", "--no-tags", "--filter=blob:none", "origin", f"+refs/heads/{branch}:refs/studio/{branch}")
    return git("rev-parse", f"refs/studio/{branch}")


_memo = {}


def memo(key, seconds, make):
    t, v = _memo.get(key, (0, None))
    if time.time() - t > seconds:
        v = make()
        _memo[key] = (time.time(), v)
    return v


def heads():
    def make():
        return {x.split("\trefs/heads/")[1]: x.split("\t")[0] for x in git("ls-remote", "--heads", "origin").splitlines()}
    return memo("heads", 20, make)


def runs():
    """What GitHub says is running (public, no sign-in; 60 questions an hour, so it is asked rarely)."""
    repo = settings()["repo"]
    if "/" not in repo or "://" in repo or os.path.isabs(repo):
        return {}

    def make():
        try:
            q = urllib.request.Request(f"https://api.github.com/repos/{repo}/actions/runs?event=push&per_page=60", headers={"User-Agent": "dualforge-studio"})
            with urllib.request.urlopen(q, timeout=20) as r:
                L = json.load(r)["workflow_runs"]
        except Exception:
            return _memo.get("runs", (0, {}))[1] or {}
        out = {}
        for x in L:
            if x["name"] == "DualForge" and x["head_branch"] not in out:
                out[x["head_branch"]] = {"status": x["status"], "result": x["conclusion"], "url": x["html_url"], "at": x["created_at"]}
        return out
    return memo("runs", 75, make)


def tools_branch():
    """Where the workflow lives: main once it is there, else the branch it was built on."""
    s = settings()["tools_branch"]

    def make():
        fetch("main")
        return "main" if git("ls-tree", "--name-only", "refs/studio/main", ".github/workflows/dualforge.yml", ok=True) else s
    return memo("tools", 600, make) if "main" in heads() else s


def show(branch, path):
    return git("show", f"refs/studio/{branch}:{path}", raw=True, ok=True)


def state():
    H = heads()
    R = runs()
    J = {}
    for b in H:
        for pre, k in (("preview-dualforge-", "reply"), ("studio/", "sent"), ("gemini/", "pushed")):
            if b.startswith(pre):
                J.setdefault(b[len(pre):], {})[k] = b
    jobs = []
    for n, j in J.items():
        r = R.get("studio/" + n)
        where = "answered" if "reply" in j else "changed" if "pushed" in j else "sent"
        if r and r["status"] != "completed":
            where = "running" if r["status"] == "in_progress" else "waiting"
        elif r and r["result"] not in (None, "success"):
            where = "failed"
        jobs.append({"name": n, **j, "where": where, "run": r})
    jobs.sort(key=lambda x: (x["where"] not in ("running", "waiting", "sent"), x["name"]))
    return {"version": VERSION, "repo": settings()["repo"], "tools": tools_branch(), "jobs": jobs,
            "videos": sorted(b for b in H if b.startswith("preview-") and not b.startswith("preview-dualforge-")),
            "branches": sorted(b for b in H if not b.startswith(("preview-", "studio/")))}


def bring(branch, paths):
    """All the pictures of an answer in one go (one by one takes a second each)."""
    try:
        ids = {x.split()[2] for x in git("ls-tree", "-r", f"refs/studio/{branch}", "--", *paths).splitlines()} if paths else set()
        if ids:
            git("-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q", "--no-tags", "--no-write-fetch-head", "--filter=blob:none", "origin", "--stdin",
                stdin="\n".join(ids).encode() + b"\n", ok=True)
    except Trouble:
        pass                                                        # (they still come one by one)


def read(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,60}", name):
        raise Trouble("That is not a job name.")
    H, out = heads(), {"name": name}
    b = "preview-dualforge-" + name
    if b in H:
        fetch(b)
        out["branch"] = b
        out["report"] = show(b, "report.md").decode("utf-8", "replace")
        try:
            r = json.loads(show(b, "reply.json"))
            out["job"], out["status"], out["minutes"], out["error"] = r.get("job"), r.get("status"), r.get("minutes"), r.get("error")
        except ValueError:
            pass
        files = git("ls-tree", "-r", "--name-only", f"refs/studio/{b}").splitlines()
        out["pictures"] = [f for f in files if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))][:60]
        threading.Thread(target=bring, args=(b, out["pictures"]), daemon=True).start()
    g = "gemini/" + name
    try:
        g = json.loads(show(b, "pushed.json"))["branch"] if "branch" in out else g     # (a job sent back goes on on its first branch)
    except (ValueError, KeyError):
        pass
    if g in H and g.startswith("gemini/"):
        sha = fetch(g)
        out["pushed"], base = g, sha + "^"
        for x in git("log", "--first-parent", "-30", "--format=%H %an", sha).splitlines()[1:]:   # back to where Gemini began
            base = x.split(" ")[0]
            if "Gemini" not in x:
                break
        out["diff"] = git("diff", base, sha, ok=True)[:300_000]
    s = "studio/" + name
    if "job" not in out and s in H:
        fetch(s)
        try:
            out["job"] = json.loads(show(s, f"dualforge/inbox/{name}.json"))
        except ValueError:
            pass
    return out


def commit(parent, files, message, second=None, tree=None):
    env = {"GIT_INDEX_FILE": os.path.join(DATA, f"index_{secrets.token_hex(4)}")}
    try:
        if tree is None:
            git("read-tree", parent, env=env)
            for p, t in files.items():
                blob = git("hash-object", "-w", "--stdin", stdin=t.encode("utf-8"))
                git("update-index", "--add", "--cacheinfo", f"100644,{blob},{p}", env=env)
            tree = git("write-tree", "--missing-ok", env=env)
    finally:
        if os.path.exists(env["GIT_INDEX_FILE"]):
            os.remove(env["GIT_INDEX_FILE"])
    who = {} if git("config", "user.email", ok=True) else {
        "GIT_AUTHOR_NAME": "DualForge Studio", "GIT_AUTHOR_EMAIL": "studio@localhost", "GIT_COMMITTER_NAME": "DualForge Studio", "GIT_COMMITTER_EMAIL": "studio@localhost"}
    return git("commit-tree", tree, "-p", parent, *(["-p", second] if second else []), stdin=message.encode("utf-8"), env=who)


def send(name, job):
    if not NAME.fullmatch(name):
        raise Trouble("The job's name: small letters, numbers and dashes only, for example  check-finale-4 .")
    if job.get("kind") not in KINDS:
        raise Trouble("Choose what kind of job it is.")
    text = json.dumps(job, indent=1, ensure_ascii=False)
    if SECRET.search(text):
        raise Trouble("This job seems to hold a key or a token. The repository is public, so I did not send it. Take the key out first.")
    with LOCK:
        _memo.pop("heads", None)
        if any(p + name in heads() for p in ("studio/", "preview-dualforge-", "gemini/")):
            raise Trouble("A job with this name is already there. Give this one another name.")
        tip = fetch(tools_branch())
        sha = commit(tip, {f"dualforge/inbox/{name}.json": text}, f"DualForge job: {job.get('title', name)}")
        git("push", "-q", "origin", f"{sha}:refs/heads/studio/{name}")
        _memo.pop("heads", None)
        _memo.pop("runs", None)
    return {"sent": name}


def accept(branch, into):
    """Gemini's branch into one of yours, as a merge. Nothing is forced; if the two disagree, nothing happens."""
    if not branch.startswith("gemini/") or into.startswith(("gemini/", "studio/", "preview-")):
        raise Trouble("Choose one of Gemini's branches, and a branch of yours to bring it into.")
    with LOCK:
        a, b = fetch(into), fetch(branch)
        if git("merge-base", a, b, ok=True) == b:
            raise Trouble("That work is already in this branch.")
        r = git("merge-tree", "--write-tree", a, b, ok=True).splitlines()
        if not r or not re.fullmatch(r"[0-9a-f]{40}", r[0]):
            raise Trouble("Your git is too old for this button (it needs 2.38 or newer). Update git, or ask Claude to bring the branch in.")
        if len(r) > 1:
            raise Trouble("Both sides changed the same lines, so I left everything as it was. Ask Claude to bring it in: " + "; ".join(x for x in r[1:] if "CONFLICT" in x)[:300])
        sha = commit(a, {}, f"Bring in Gemini's work: {branch}", second=b, tree=r[0])
        git("push", "-q", "origin", f"{sha}:refs/heads/{into}")
        _memo.pop("heads", None)
    return {"into": into, "commit": sha[:9]}


def update():
    b = tools_branch()
    fetch(b)
    new = {f: show(b, "dualforge/studio/" + f) for f in OWN}
    if not new["studio.py"] or not new["studio.html"]:
        raise Trouble("I found no newer Studio in the repository.")
    compile(new["studio.py"], "studio.py", "exec")
    changed = []
    for f, t in new.items():
        p = os.path.join(HERE, f)
        now = open(p, "rb").read() if os.path.exists(p) else b""
        if t and t.replace(b"\r\n", b"\n") != now.replace(b"\r\n", b"\n"):
            if now:
                with open(p + ".old", "wb") as o:
                    o.write(now)
            with open(p, "wb") as o:
                o.write(t)
            changed.append(f)
    return {"changed": changed}


class Desk(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def give(self, body, kind="application/json", code=200):
        body = body if isinstance(body, bytes) else (body if isinstance(body, str) else json.dumps(body)).encode("utf-8")
        self.send_response(code)
        for k, v in (("Content-Type", kind + ("; charset=utf-8" if not kind.startswith("image") else "")), ("Content-Length", str(len(body))),
                     ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"), ("X-Frame-Options", "DENY"), ("Referrer-Policy", "no-referrer")):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def ours(self, q):
        """Only this computer's own page: the right address, and the key the page was given."""
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        key = self.headers.get("X-Studio") or q.get("k", [""])[0]
        return host in ("127.0.0.1", "localhost") and secrets.compare_digest(key, KEY)

    def answer(self, do):
        try:
            self.give(do())
        except Trouble as e:
            self.give({"trouble": str(e)}, code=400)
        except Exception as e:
            self.give({"trouble": f"Something unexpected went wrong: {type(e).__name__}: {e}"}, code=500)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path == "/":
            if (self.headers.get("Host") or "").rsplit(":", 1)[0] not in ("127.0.0.1", "localhost"):
                return self.give("no", code=403)
            with open(os.path.join(HERE, "studio.html"), encoding="utf-8") as f:
                return self.give(f.read().replace("%KEY%", KEY), "text/html")
        if not self.ours(q):
            return self.give({"trouble": "Open the Studio again from its start file."}, code=403)
        if u.path == "/api/state":
            return self.answer(state)
        if u.path == "/api/presets":
            with open(os.path.join(HERE, "presets.json"), encoding="utf-8") as f:
                return self.give(f.read())
        if u.path == "/api/job":
            return self.answer(lambda: read(q.get("name", [""])[0]))
        if u.path == "/picture":
            b, p = "preview-dualforge-" + q.get("job", [""])[0], q.get("path", [""])[0]
            kind = mimetypes.guess_type(p)[0] or ""
            if not BRANCH.fullmatch(b) or ".." in b or kind not in ("image/jpeg", "image/png", "image/webp"):
                return self.give("no", code=404)
            return self.give(show(b, p), kind)
        self.give("no", code=404)

    def do_POST(self):
        if not self.ours({}):
            return self.give({"trouble": "Open the Studio again from its start file."}, code=403)
        n = int(self.headers.get("Content-Length") or 0)
        if n > 2_000_000:
            return self.give({"trouble": "That job is too big."}, code=400)
        try:
            d = json.loads(self.rfile.read(n) or b"{}")
        except ValueError:
            return self.give({"trouble": "The job is not valid JSON."}, code=400)
        do = {"/api/send": lambda: send(d["name"], d["job"]), "/api/accept": lambda: accept(d["branch"], d["into"]), "/api/update": update,
              "/api/refresh": lambda: (_memo.clear(), state())[1]}.get(self.path)
        return self.answer(do) if do else self.give("no", code=404)


def main():
    try:
        setup()
    except FileNotFoundError:
        print("Git is not installed on this computer. Get it from https://git-scm.com/downloads, then start the Studio again.")
        input("Press Enter to close.")
        return
    port = settings()["port"]
    for p in range(port, port + 10):
        try:
            s = http.server.ThreadingHTTPServer(("127.0.0.1", p), Desk)
            break
        except OSError:
            continue
    else:
        print("No free port. Close the other Studio windows and try again.")
        return
    url = f"http://127.0.0.1:{p}/"
    print(f"DualForge Studio {VERSION} is open at {url}\nKeep this window open while you use it. Close it to stop.")
    if "--quiet" not in sys.argv:
        webbrowser.open(url)
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
