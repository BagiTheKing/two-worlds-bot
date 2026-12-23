"""The fence round code a model wrote. A shot card is plain staging maths: it may import math and mathutils, define
functions and constants, and nothing else. It is read before it runs, and it runs in a process with no key and no token
(in the workflow: another user, an empty environment)."""
import ast
import os
import shutil
import subprocess
import tempfile
import sys

ALLOWED_IMPORTS = {"math", "mathutils"}
BANNED_NAMES = {"open", "exec", "eval", "compile", "__import__", "globals", "locals", "vars", "getattr", "setattr", "delattr",
                "input", "breakpoint", "help", "memoryview", "bpy", "os", "sys", "subprocess", "type", "object", "super"}


class Refused(ValueError):
    pass


def check_card(src, name="card"):
    """Raises Refused with a reason the author can act on."""
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        raise Refused(f"{name}: syntax error on line {e.lineno}: {e.msg}")
    if len(src) > 40000:
        raise Refused(f"{name}: too long")
    for n in ast.walk(tree):
        ln = getattr(n, "lineno", "?")
        if isinstance(n, ast.Import) and any(a.name not in ALLOWED_IMPORTS for a in n.names):
            raise Refused(f"{name} line {ln}: only math and mathutils may be imported")
        if isinstance(n, ast.ImportFrom) and n.module not in ALLOWED_IMPORTS:
            raise Refused(f"{name} line {ln}: only math and mathutils may be imported")
        if isinstance(n, ast.Name) and n.id in BANNED_NAMES:
            raise Refused(f"{name} line {ln}: '{n.id}' is not available in a card")
        if isinstance(n, ast.Attribute) and (n.attr.startswith("_") or n.attr in ("E", "format_map")):
            raise Refused(f"{name} line {ln}: '.{n.attr}' is private")
        if isinstance(n, (ast.While, ast.AsyncFunctionDef, ast.Global, ast.Nonlocal, ast.ClassDef)):
            raise Refused(f"{name} line {ln}: {type(n).__name__} is not allowed in a card (use for-loops and functions)")
    defs = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
    if not defs & {"stage", "camera"}:
        raise Refused(f"{name}: must define stage(st, t, h) and/or camera(st, t, h)")
    return defs


def copy(root):
    """The user who runs the cards gets a throwaway copy of the repo (the scene build writes small caches next to its
    code), never the real checkout. Without such a user: the checkout itself."""
    user = os.environ.get("DUALFORGE_USER")
    if not (user and shutil.which("sudo")):
        return root
    new = os.path.join(tempfile.mkdtemp(prefix="forge_"), "repo")
    shutil.copytree(root, new, symlinks=True, ignore=shutil.ignore_patterns(".git", "build", "__pycache__"))
    os.chmod(os.path.dirname(new), 0o755)
    subprocess.run(["sudo", "-n", "chown", "-R", user, new], check=True)
    return new


def start(cmd, cwd, log):
    """Runs cmd without this process's environment; as the user 'forge' where one exists (the workflow makes it)."""
    env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1", "HOME": "/tmp"}
    if os.environ.get("DUALFORGE_USER") and shutil.which("sudo"):
        cmd = ["sudo", "-n", "-u", os.environ["DUALFORGE_USER"], "env", "-i"] + [f"{k}={v}" for k, v in env.items()] + cmd
    return subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=open(log, "w"), stderr=subprocess.STDOUT)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        with open(p) as fh:
            print(p, "ok:", sorted(check_card(fh.read(), os.path.basename(p))))
