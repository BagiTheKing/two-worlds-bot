"""The movie's FINALE 3/5 sound folder (`movie/finale3`: audio.flac stereo, voice.flac, timeline.json) from a build of
episodes/movie_finale3.json (the CI voices run's preview-logs, or tools/movie_finale3_local_sound.py), for `prep_dir`.
One chapter clock (beats s1..s13): src/lookdev/movie_finale3.py drives every shot from it.

    python tools/movie_finale3_join.py <build dir with audio.wav, voice.wav, timeline.json> movie/finale3
"""
import json
import os
import sys

import numpy as np
import soundfile as sf


CAPTION_LEN = {"steve_left": 1.3}
# (start, end, gain dB): a short dip over a hard consonant burst the review flagged as a click
DECLICK = [(22.823, 22.842, -10.0)]                # the "c" of "came" (noob_never)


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
    sf.write(os.path.join(out, "audio.flac"), a.astype(np.float32), sr)
    sf.write(os.path.join(out, "voice.flac"), v.astype(np.float32), sr)
    for ln in tl["lines"]:
        ln.pop("caption_y", None)
        if ln["name"] in CAPTION_LEN:              # a take with its echo on it: the caption goes with the words
            ln["end"] = round(ln["start"] + CAPTION_LEN[ln["name"]], 3)
    L = tl["length"]
    tl["id"] = "movie_finale3"
    tl["overlays"] = [{"type": "watermark", "text": "@GLITCHBOUND2469", "start": 0.0, "end": round(L + 0.4, 3)},
                      {"type": "hud", "text": "REALITY: 12%", "alert": True, "start": 0.0, "end": round(L + 0.4, 3)}]
    # the creator's notes on the 3/5 preview (2026-12-18), section 3, "repeat global export violations": no
    # watermark, no burned-in captions, no vignette (the assembler's; the renderer's frames carry none either)
    tl["assemble"] = {"vignette": [[0.0, round(L + 0.4, 3), 0.0]], "watermark": False, "captions": False}
    json.dump(tl, open(os.path.join(out, "timeline.json"), "w"), indent=1)
    print(f"wrote {out}: {L:.3f} s")


if __name__ == "__main__":
    main(*sys.argv[1:3])
