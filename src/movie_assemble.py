"""The movie's assembly: a chapter's 16:9 frames with its overlays, in landscape.

The Shorts' assembly (assemble.py) is built for 1080x1920. This one reuses its
overlay drawing at 1920x1080 and changes what the movie changes
(story/creator_notes.md, "The movie"):
  - the Shorts packaging is dropped: episode labels, comment prompts, hooks,
    tutorials, end cards;
  - captions sit in the lower third, sized for landscape;
  - the REALITY readout is the movie's meter (movie_hud.Meter, approved
    version 6): hidden while still, glitching in for each wave of drops;
  - the watermark is on every frame.
The chapter ends at `--end` (seconds on the timeline); the sound is cut there
with a short fade (the join pass smooths it into the next chapter).

    python src/movie_assemble.py TIMELINE FRAMES AUDIO OUT.mp4 [--end 55.96] [--start 0]
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assemble as A                                                   # noqa: E402
from movie_hud import CrispMeter, Meter                                # noqa: E402

W, H = 1920, 1080
A.W, A.H = W, H                      # the Shorts' overlay drawers read these at call time
CAPTION_Y = 948                      # the lower third, clear of the frame's edge
CAPTION_SIZE = 66
DROP = {"label", "prompt", "hook", "tutorial", "endcard", "comment", "endnote", "hud"}
WATERMARK = "@GLITCHBOUND2469"


def meter_for(tl):
    """The REALITY meter from the timeline's hud overlays: a counting one (steps from fx_times), or a
    run of fixed readouts (REALITY: 99% then 97%), whose changes become the drops."""
    huds = [o for o in tl.get("overlays", []) if o["type"] == "hud" and "REALITY" in o.get("text", "")]
    if not huds:
        return None
    count = [o for o in huds if o.get("steps")]
    if count:
        o = count[0]
        names = o["steps"] if isinstance(o["steps"], list) else [o["steps"]]
        steps = sorted(sum((tl.get("fx_times", {}).get(s, []) for s in names), []))
        return Meter(steps, start=o["start"], end=o["end"], count_from=o["count_from"], count_to=o["count_to"])
    huds.sort(key=lambda o: o["start"])
    vals = [int(re.search(r"(\d+)\s*%", o["text"]).group(1)) for o in huds]
    steps, prev = [], vals[0]
    for o, v in zip(huds[1:], vals[1:]):
        steps += [o["start"] + 0.14 * i for i in range(max(0, prev - v))]   # one drop per percent lost
        prev = v
    if not steps:
        return None
    return Meter(steps, start=huds[0]["start"], end=huds[-1]["end"], count_from=vals[0], count_to=vals[-1],
                 crisp=bool(huds[0].get("crisp")), hold_end=bool(huds[-1].get("hold")))


def crisp_meter_for(tl):
    """The crisp REALITY bar: the values of the timeline's hud overlays, each from its start."""
    huds = sorted((o for o in tl.get("overlays", []) if o["type"] == "hud" and "REALITY" in o.get("text", "")),
                  key=lambda o: o["start"])
    if not huds:
        return None
    asm = tl.get("assemble", {})
    return CrispMeter([(o["start"], int(re.search(r"(\d+)\s*%", o["text"]).group(1))) for o in huds],
                      open_hold=float(asm.get("meter_open_hold", 0.0)), hold_end=bool(huds[-1].get("hold")))


def achievement(img, o, t, f, fonts, k=0.62, x0=48, y0=44):
    """The achievement in landscape: the Shorts' panel drawn at 62% and slid in from the left at the top
    left (the meter's corner is free then), clear of the middle of the picture where the action is."""
    a, b = o["start"], o["end"]
    slide = min(1.0, (t - a) / 0.25, (b - t) / 0.25)
    if slide <= 0:
        return
    import random
    w, h = 980, 250
    panel = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(panel)
    for dx, col in ((-6, (255, 0, 200, 255)), (6, (0, 230, 255, 255))):
        d.rectangle((10 + dx, 10, w + 10 + dx, h + 10), outline=col, width=4)
    d.rectangle((10, 10, w + 10, h + 10), fill=(8, 6, 14, 238), outline=(255, 255, 255, 255), width=3)
    cx, cy = 125, 10 + h // 2
    d.polygon([(cx, cy - 62), (cx + 62, cy), (cx, cy + 62), (cx - 62, cy)], fill=(255, 0, 200, 255))
    d.polygon([(cx, cy - 34), (cx + 34, cy), (cx, cy + 34), (cx - 34, cy)], fill=(8, 6, 14, 255))
    d.text((220, 75), o["title"], font=fonts["mono_small"], fill=(0, 230, 255, 255), anchor="lm")
    size = 62
    while size > 26:
        fnt = ImageFont.truetype(A.FONT, size)
        if d.textlength(o["text"], font=fnt) <= w - 230:
            break
        size -= 2
    d.text((220, 150), o["text"], font=fnt, fill=(255, 255, 255, 255), anchor="lm")
    if o.get("sub"):
        d.text((220, 212), o["sub"], font=fonts["small"], fill=(255, 120, 200, 255), anchor="lm")
    panel = panel.resize((int(panel.width * k), int(panel.height * k)), Image.LANCZOS)
    x = int(-panel.width + (panel.width + x0) * (1 - (1 - slide) ** 3))
    x += random.Random(f).choice((0, 0, 0, 0, 3, -3))
    img.paste(panel, (x, y0), panel)


A.DRAW["achievement"] = achievement


def captions(tl):
    caps = []
    for ln in tl["lines"]:
        if not ln.get("caption", True):
            continue
        colour = tl["cast"][ln["who"]]["caption"]
        size = int(ln.get("caption_size", 92) * CAPTION_SIZE / 92)
        for a, b, txt in A.chunks(ln):
            caps.append((a, b, txt, colour, size))
    return caps


def draw_captions(img, caps, t):
    row = 0
    for a, b, txt, colour, base in caps:
        if not (a <= t < b):
            continue
        y = CAPTION_Y + 84 * row
        row += 1
        pop = min(1.0, (t - a) / 0.08)
        shout = base > CAPTION_SIZE * 1.3
        size = int(base * ((1.35 - 0.35 * pop) if shout else (0.82 + 0.18 * pop)))
        fnt = A.fitted(txt, size, W - 400)
        x = W // 2
        if shout:
            k = max(0.0, 1 - (t - a) / 0.6)
            x += int(10 * k * math.sin(t * 61))
            y += int(7 * k * math.sin(t * 47 + 1))
        ImageDraw.Draw(img).text((x, y), txt, font=fnt, fill=colour, anchor="mm",
                                 stroke_width=max(7, base // 9), stroke_fill=(0, 0, 0))


def loudness(audio, start, dur, target):
    """A plain gain to the target loudness (measured first), the rare peak above -1.5 dB caught by a fast
    limiter: the mix's dynamics stay as they are."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", audio,
                        "-af", f"loudnorm=I={target}:TP=-1.5:LRA=20:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    txt = r.stderr
    m = json.loads(txt[txt.rindex("{"):txt.rindex("}") + 1])
    gain = target - float(m["input_i"])
    return f"volume={gain:.2f}dB,alimiter=limit={10 ** (-1.5 / 20):.4f}:level=false:attack=2:release=60"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline")
    ap.add_argument("frames")
    ap.add_argument("audio")
    ap.add_argument("out")
    ap.add_argument("--start", type=float, default=0.0, help="the chapter's first second on the timeline")
    ap.add_argument("--end", type=float, default=None, help="the chapter's last second on the timeline")
    ap.add_argument("--fade", type=float, default=0.03, help="sound fade at the chapter's end (seconds): a click guard only - the movie is one film, chapters run into each other")
    ap.add_argument("--lufs", type=float, default=-15.0, help="the chapter's loudness (all chapters match); none to keep the mix")
    ap.add_argument("--clean", action="store_true", help="no watermark, no captions, no vignette, the crisp REALITY bar "
                    "(the creator, 2026-12-11); also on when the timeline says \"assemble\": {\"clean\": true}")
    a = ap.parse_args()
    tl = json.load(open(a.timeline))
    clean = a.clean or bool(tl.get("assemble", {}).get("clean"))
    fps = tl["fps"]
    end = a.end if a.end is not None else tl["length"]
    f0, f1 = int(round(a.start * fps)) + 1, int(round(end * fps))
    overlays = [o for o in tl.get("overlays", []) if o["type"] not in DROP and o["type"] != "clip"]
    asm0 = tl.get("assemble", {})
    if clean or asm0.get("watermark", True) is False:     # the creator (Ep5 v2, 2026-12-11): no watermark in the movie
        overlays = [o for o in overlays if o["type"] != "watermark"]
    elif not any(o["type"] == "watermark" for o in overlays):
        overlays.append({"type": "watermark", "text": WATERMARK, "start": 0.0, "end": 1e9})
    for o in overlays:
        if o["type"] == "watermark":
            o["end"] = 1e9
        if o["type"] == "timer":
            o["y"] = 104                 # the PLAN stopwatch at the top centre in landscape, clear of the action
    meter = crisp_meter_for(tl) if clean else meter_for(tl)
    caps = captions(tl) if (asm0.get("captions", True) and not clean) else []    # the creator (Ep5 v2): no burned-in captions
    fonts = {"mono": ImageFont.truetype(A.MONO, 54), "mono_small": ImageFont.truetype(A.MONO, 40),
             "big": ImageFont.truetype(A.FONT, 80), "mid": ImageFont.truetype(A.FONT, 50),
             "small": ImageFont.truetype(A.FONT, 38), "title": ImageFont.truetype(A.FONT, 130)}
    vig = A.vignette()
    asm = tl.get("assemble", {})                  # opt-in, per chapter: the vignette's strength by time
    vig_at = asm.get("vignette")                  # [[t0, t1, strength(, strength at t1)], ...], 1.0 = the usual;
    vig_cache = {}                                # none outside them; with two strengths it fades from one to the other

    def vignette_at(t):
        if vig_at is None:
            return vig
        k = 0.0
        for e_ in vig_at:
            if e_[0] <= t < e_[1]:
                k = e_[2] if len(e_) < 4 else e_[2] + (e_[3] - e_[2]) * (t - e_[0]) / (e_[1] - e_[0])
                break
        k = round(k * 40) / 40
        if k not in vig_cache:
            vig_cache[k] = vig.point(lambda v: int(round(v * k)))
        return vig_cache[k]
    cool = asm.get("cool")                        # [[t0, t1, k0, k1], ...]: the grade fading from k0 to k1

    def cool_at(t):
        for e_ in cool or []:
            if e_[0] <= t < e_[1]:
                return e_[2] + (e_[3] - e_[2]) * (t - e_[0]) / max(1e-6, e_[1] - e_[0])
        if cool and t >= cool[-1][1]:
            return cool[-1][3]
        return 0.0
    black = Image.new("RGB", (W, H), (0, 0, 0))
    dur = (f1 - f0 + 1) / fps
    af = f"afade=t=out:st={max(0.0, dur - a.fade):.3f}:d={a.fade:.3f}"
    if "gain_db" in asm:                          # a chapter mixed to the movie's dialogue level: a plain gain
        af = f"volume={asm['gain_db']:.2f}dB," + af
    elif a.lufs is not None:
        af = loudness(a.audio, a.start, dur, a.lufs) + "," + af
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(fps), "-i", "-", "-ss", f"{a.start:.3f}", "-t", f"{dur:.3f}", "-i", a.audio,
         "-af", af, "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.out],
        stdin=subprocess.PIPE)
    missing = 0
    for f in range(f0, f1 + 1):
        t = (f - 1) / fps
        path = os.path.join(a.frames, f"{f:04d}.png")
        if os.path.exists(path):
            img = Image.open(path).convert("RGB")
        else:
            img, missing = black.copy(), missing + 1
        if img.size != (W, H):
            img = img.resize((W, H), Image.LANCZOS)
        k_cool = cool_at(t)
        if k_cool > 0:                                   # the world emptying: less colour, a cooler sky
            g_ = img.convert("L").convert("RGB")
            img = Image.blend(img, g_, 0.35 * k_cool)
            r_, g2, b_ = img.split()
            img = Image.merge("RGB", (r_.point(lambda v: int(v * (1 - 0.06 * k_cool))), g2,
                                      b_.point(lambda v: min(255, int(v * (1 + 0.05 * k_cool))))))
        v_ = vignette_at(t)
        if not clean and (vig_at is None or v_.getextrema()[1] > 0):
            img = Image.composite(black, img, v_)
        for o in overlays:                                   # full-frame ones first
            if o["type"] in A.FULL and o["start"] <= t < o["end"]:
                A.DRAW[o["type"]](img, o, t, f, fonts)
        draw_captions(img, caps, t)
        if meter is not None:
            meter.draw(img, t)
        for o in overlays:
            if o["type"] not in A.FULL and o["start"] <= t < o["end"]:
                A.DRAW[o["type"]](img, o, t, f, fonts)
        ff.stdin.write(img.tobytes())
    ff.stdin.close()
    ff.wait()
    print("wrote", a.out, f1 - f0 + 1, "frames", f"({missing} missing, drawn black)" if missing else "")


if __name__ == "__main__":
    main()
