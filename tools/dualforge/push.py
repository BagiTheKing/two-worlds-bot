"""Pushes what Gemini changed to its own branch, gemini/<job>, as a normal commit on top of the base. Runs in its own workflow
step, which holds the GitHub token and no Gemini key. It trusts nothing: every path and every text is checked again here.

    python tools/dualforge/push.py /tmp/reply/<job>
"""
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import task                                                       # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))


def git(*a, stdin=None, env=None):
    r = subprocess.run(["git", "-C", ROOT, *a], input=stdin, capture_output=True, env={**os.environ, **(env or {})})
    if r.returncode:
        raise SystemExit(f"git {a[0]} failed: " + re.sub(r"://[^@/\s]*@", "://", r.stderr.decode(errors="replace"))[-600:])
    return r.stdout.decode().strip()


def commit(folder, remote):
    """(branch, commit) for the change in `folder`; nothing is pushed yet."""
    job = os.path.basename(os.path.normpath(folder))
    if not task.NAME.fullmatch(job):
        raise SystemExit("bad job name")
    with open(os.path.join(folder, "changes.json")) as f:
        c = json.load(f)
    if not re.fullmatch(r"[0-9a-f]{40}", c["base"]):
        raise SystemExit("bad base")
    with tempfile.TemporaryDirectory() as d:
        env = {"GIT_INDEX_FILE": os.path.join(d, "index")}
        git("read-tree", c["base"], env=env)
        for p, t in sorted(c["files"].items()):
            old = subprocess.run(["git", "-C", ROOT, "show", f"{c['base']}:{p}"], capture_output=True).stdout.decode(errors="replace")
            why = task.allowed(p, c.get("may_change")) or (task.bad_text(t, old) if t is not None else None)
            if why:
                raise SystemExit(f"not pushed, {p}: {why}")
            if t is None:
                git("update-index", "--force-remove", "--", p, env=env)
                continue
            was = git("ls-files", "-s", "--", p, env=env).split(" ")[0]
            if was not in ("", "100644", "100755"):
                raise SystemExit(f"not pushed, {p}: not a plain file")
            blob = git("hash-object", "-w", "--stdin", stdin=t.encode())
            git("update-index", "--add", "--cacheinfo", f"{was or '100644'},{blob},{p}", env=env)
        tree = git("write-tree", env=env)
    msg = f"{c['title']}\n\n{c['summary']}\n\nWritten by Gemini through DualForge (job {job}).\n"
    who = {"GIT_AUTHOR_NAME": "Gemini (DualForge)", "GIT_AUTHOR_EMAIL": "41898282+github-actions[bot]@users.noreply.github.com",
           "GIT_COMMITTER_NAME": "github-actions[bot]", "GIT_COMMITTER_EMAIL": "41898282+github-actions[bot]@users.noreply.github.com"}
    sha = git("commit-tree", tree, "-p", c["base"], stdin=msg.encode(), env=who)
    here = {x.split("refs/heads/")[1] for x in git("ls-remote", "--heads", remote, "gemini/*").splitlines()}
    b = c.get("base_branch") or ""
    if b.startswith("gemini/"):                                     # carrying on its own work: the same branch moves forward
        return b, sha
    name, n = f"gemini/{job}", 2
    while name in here:                                             # never over earlier work
        name, n = f"gemini/{job}-{n}", n + 1
    return name, sha


if __name__ == "__main__":
    remote = os.environ.get("PUSH_URL", "origin")
    branch, sha = commit(sys.argv[1], remote)
    git("push", "-q", remote, f"{sha}:refs/heads/{branch}")          # no force: if someone was faster, it fails
    with open(os.path.join(sys.argv[1], "pushed.json"), "w") as f:
        json.dump({"branch": branch, "commit": sha}, f)
    with open(os.path.join(sys.argv[1], "report.md"), "a") as f:
        f.write(f"\n## Pushed\n\nBranch `{branch}`, commit {sha[:9]}.\n")
    print("pushed", branch, sha[:9])
