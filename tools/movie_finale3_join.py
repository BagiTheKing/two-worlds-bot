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


def main(src, out):
    os.makedirs(out, exist_ok=True)
    tl = json.load(open(os.path.join(src, "timeline.json")))
    a, sr = sf.read(os.path.join(src, "audio.wav"))
    v, _ = sf.read(os.path.join(src, "voice.wav"))
    a = a if a.ndim > 1 else np.stack([a, a], 1)
    v = v.mean(axis=1) if v.ndim > 1 else v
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
    json.dump(tl, open(os.path.join(out, "timeline.json"), "w"), indent=1)
    print(f"wrote {out}: {L:.3f} s")


if __name__ == "__main__":
    main(*sys.argv[1:3])
