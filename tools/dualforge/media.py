"""Media for DualForge: fetch a preview, a small copy with the time burned in (so a model can cite it), frames, sheets."""
import os
import re
import shutil
import subprocess

import requests
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FONT = os.path.join(ROOT, "fonts", "FreeMonoBold.ttf")
REPO = os.environ.get("GITHUB_REPOSITORY", "BagiTheKing/two-worlds-bot")


def _ffmpeg():
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    import imageio_ffmpeg                                    # (a pip package: no waiting on a system mirror)
    return imageio_ffmpeg.get_ffmpeg_exe()


FF = _ffmpeg()


def sh(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{a[0]} failed: {r.stderr[-600:]}")
    return r.stdout


def fetch(src, folder):
    """A path in the repo, or 'preview:<branch>' (that branch's episode.mp4)."""
    if not src.startswith("preview:"):
        return os.path.join(ROOT, src)
    branch = src.split(":", 1)[1]
    dst = os.path.join(folder, branch + ".mp4")
    if not os.path.exists(dst):
        os.makedirs(folder, exist_ok=True)
        with requests.get(f"https://raw.githubusercontent.com/{REPO}/{branch}/episode.mp4", stream=True, timeout=300) as r:
            r.raise_for_status()
            with open(dst + ".tmp", "wb") as f:
                for b in r.iter_content(1 << 20):
                    f.write(b)
        os.replace(dst + ".tmp", dst)
    return dst


def duration(path):
    r = subprocess.run([FF, "-i", path], capture_output=True, text=True).stderr          # (no ffprobe needed)
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def proxy(path, height=720):
    """A small copy with the clock burned into a strip above the picture (nothing in the picture is covered)."""
    dst = path[:-4] + f".proxy{height}.mp4"
    if not os.path.exists(dst):
        vf = (f"scale=-2:{height},pad=iw:ih+44:0:44:black,drawtext=fontfile={FONT}:text='TIME %{{pts\\:flt}}':"
              "x=16:y=8:fontsize=30:fontcolor=white")
        sh(FF, "-v", "error", "-y", "-i", path, "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "25",
           "-c:a", "aac", "-b:a", "96k", dst + ".tmp.mp4")
        os.replace(dst + ".tmp.mp4", dst)
    return dst


def frame(path, t, dst, width=1280):
    sh(FF, "-v", "error", "-y", "-ss", f"{max(0, t):.3f}", "-i", path, "-frames:v", "1", "-vf", f"scale={width}:-2",
       "-q:v", "3", dst)
    return dst


def sheet(images, dst, labels=None, cols=4, width=480):
    """Images in a grid, each labelled."""
    ims = [Image.open(p).convert("RGB") for p in images]
    ims = [im.resize((width, round(im.height * width / im.width)), Image.LANCZOS) for im in ims]
    h = max(im.height for im in ims) + 24
    rows = (len(ims) + cols - 1) // cols
    out = Image.new("RGB", (cols * width, rows * h), (0, 0, 0))
    d, f = ImageDraw.Draw(out), ImageFont.truetype(FONT, 17)
    for i, im in enumerate(ims):
        x, y = (i % cols) * width, (i // cols) * h
        out.paste(im, (x, y + 24))
        if labels:
            d.text((x + 6, y + 3), labels[i], font=f, fill=(255, 255, 255))
    out.save(dst, quality=88)
    return dst
