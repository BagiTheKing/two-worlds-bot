"""The movie's FINALE 5/5 sound folder (`movie/finale5`: audio.flac stereo, voice.flac, timeline.json) from a build of
episodes/movie_finale5.json (the CI voices run's preview-logs, or tools/movie_finale5_local_sound.py), for `prep_dir`.
One chapter clock (beats s1..s9): src/lookdev/movie_finale5.py drives every shot from it.

    python tools/movie_finale5_join.py <build dir with audio.wav, voice.wav, timeline.json> movie/finale5
"""
import json
import os
import sys

import subprocess
import tempfile

import numpy as np
import soundfile as sf

SEAM_DB = -3.0                                         # 4/5's quiet end (a breeze) against our first seconds
TARGET_LUFS = -15.0                                   # the chapters' loudness (3/5: -15.0 on its preview)


def lufs(x, sr):
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        sf.write(f.name, x.astype(np.float32), sr)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f.name, "-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    return float([ln for ln in r.splitlines() if " I:" in ln][-1].split()[1])


def soft_limit(x, ceil=0.80):
    """Peaks over the ceiling folded in smoothly (tanh knee from 0.7 of it): no clipping after the gain."""
    k = 0.7 * ceil
    a = np.abs(x)
    over = a > k
    y = x.copy()
    y[over] = np.sign(x[over]) * (k + (ceil - k) * np.tanh((a[over] - k) / (ceil - k)))
    return y


CAPTION_LEN = {}
# (start, end, gain dB): a short dip over a hard consonant burst the review flagged as a click
DECLICK = []


def declick(x, sr):
    for t0, t1, db in DECLICK:
        a, b = int(t0 * sr), int(t1 * sr)
        r = int(0.004 * sr)
        g = np.ones(len(x), np.float64)
        g[a:b] = 10 ** (db / 20)
        g[a - r:a] = np.linspace(1, 10 ** (db / 20), r)
        g[b:b + r] = np.linspace(10 ** (db / 20), 1, r)
        x = x * (g[:, None] if x.ndim > 1 else g)
    return x


def main(src, out):
    os.makedirs(out, exist_ok=True)
    tl = json.load(open(os.path.join(src, "timeline.json")))
    a, sr = sf.read(os.path.join(src, "audio.wav"))
    v, _ = sf.read(os.path.join(src, "voice.wav"))
    a = a if a.ndim > 1 else np.stack([a, a], 1)
    v = v.mean(axis=1) if v.ndim > 1 else v
    a, v = declick(a, sr), declick(v, sr)
    n = int(round(tl["length"] * sr))                # the file ends with the timeline (no dead tail)
    a, v = a[:n], v[:n]
    g = 10 ** ((TARGET_LUFS - lufs(a, sr)) / 20)
    for _ in range(3):                                 # the gain, the limiter, measured again
        a2 = soft_limit(a * g)
        g *= 10 ** ((TARGET_LUFS - lufs(a2, sr)) / 20)
    a = soft_limit(a * g)
    v = soft_limit(v * g)
    # the seam: shot 1 opens near 4/5's closing level and rises to the chapter's over 5 s
    ramp = np.ones(n)
    k = int(5.0 * sr)
    ramp[:k] = 10 ** (SEAM_DB * (1 - np.sin(np.linspace(0, np.pi / 2, k))) / 20)
    a = a * ramp[:, None]
    print(f"loudness gain {20 * np.log10(g):+.1f} dB -> {lufs(a, sr):.1f} LUFS, peak {np.abs(a).max():.3f}")
    sf.write(os.path.join(out, "audio.flac"), a.astype(np.float32), sr)
    sf.write(os.path.join(out, "voice.flac"), v.astype(np.float32), sr)
    for ln in tl["lines"]:
        ln.pop("caption_y", None)
        if ln["name"] in CAPTION_LEN:              # a take with its echo on it: the caption goes with the words
            ln["end"] = round(ln["start"] + CAPTION_LEN[ln["name"]], 3)
    L = tl["length"]
    tl["id"] = "movie_finale5"
    # the watermark only: REALITY is back to normal (the meter stays hidden), no badge, no end prompt
    tl["overlays"] = [{"type": "watermark", "text": "@GLITCHBOUND2469", "start": 0.0,
                      "end": round(tl["beats"]["credits"][0], 3), "keep_end": True}]          # not over the credits (they end on it)
    # no vignette over the sunlit world (the blueprint: Shots 1-6); it comes back in the void
    tl["vignette_off"] = [[-1.0, round(tl["beats"]["s7"][0] + 2.0, 3), 1.2]]
    json.dump(tl, open(os.path.join(out, "timeline.json"), "w"), indent=1)
    print(f"wrote {out}: {L:.3f} s")


if __name__ == "__main__":
    main(*sys.argv[1:3])
