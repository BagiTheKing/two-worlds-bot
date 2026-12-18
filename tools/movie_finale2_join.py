"""The movie's FINALE 2/5 sound folder (`movie/finale2`: audio.flac stereo, voice.flac, timeline.json) from a
build of episodes/movie_finale2.json (the CI voices run's preview-logs, or tools/movie_finale2_local_sound.py),
for `prep_dir`.

The chapter is one build (one master, the cues running across the parts' joins). The timeline gets a "parts" list
(p0 the rip, p4, p5, p6: id, offset, length, the part's own timeline with its beats un-prefixed and its lines at
part times) that src/lookdev/movie_finale2.py reads to drive each published part's choreography on its own clock.

    python tools/movie_finale2_join.py <build dir with audio.wav, voice.wav, timeline.json> movie/finale2
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

PARTS = ("p0", "p4", "p5", "p6")
LINE_PART = {"patch_bad": "p4", "steve_noob_run": "p5", "noob_running": "p5", "steve_412": "p5", "steve_trap": "p5",
             "noob_wake": "p6", "patch_omg": "p6", "steve_seen": "p6", "steve_delete": "p6"}


def main(src, out):
    os.makedirs(out, exist_ok=True)
    tl = json.load(open(os.path.join(src, "timeline.json")))
    a, sr = sf.read(os.path.join(src, "audio.wav"))
    v, _ = sf.read(os.path.join(src, "voice.wav"))
    a = a if a.ndim > 1 else np.stack([a, a], 1)
    v = v.mean(axis=1) if v.ndim > 1 else v
    sf.write(os.path.join(out, "audio.flac"), a.astype(np.float32), sr)
    sf.write(os.path.join(out, "voice.flac"), v.astype(np.float32), sr)
    beats = tl["beats"]
    starts = {p: min(s for k, (s, e) in beats.items() if k.startswith(p + "_")) for p in PARTS}
    for ln in tl["lines"]:                       # a part starts with its first line if that comes first
        p = LINE_PART[ln["name"]]
        starts[p] = min(starts[p], ln["start"])
    starts["p5"] = beats["p5_a"][0]
    starts["p6"] = beats["p6_a"][0]
    info = []
    for i, p in enumerate(PARTS):
        off = starts[p]
        end = starts[PARTS[i + 1]] if i + 1 < len(PARTS) else tl["length"]
        pb = {k[len(p) + 1:]: [round(s - off, 3), round(e - off, 3)] for k, (s, e) in beats.items() if k.startswith(p + "_")}
        pl = []
        for ln in tl["lines"]:
            if LINE_PART[ln["name"]] == p:
                pb[ln["name"]] = [round(ln["start"] - off, 3), round(ln["end"] - off, 3)]
                pl.append(dict(ln, start=round(ln["start"] - off, 3), end=round(ln["end"] - off, 3)))
        info.append({"id": p, "offset": round(off, 3), "length": round(end - off, 3),
                     "timeline": {"id": p, "fps": tl["fps"], "length": round(end - off, 3), "beats": pb, "lines": pl,
                                  "cast": tl.get("cast", {})}})
    for ln in tl["lines"]:
        ln.pop("caption_y", None)
        if ln["name"] == "noob_running":                   # its caption leaves with the cut to Steve's wince (the
            ln["caption_end"] = round(ln["start"] + 0.88, 3)   # slowed "running" rings on under him)
    L = tl["length"]
    tl["id"] = "movie_finale2"
    tl["overlays"] = [{"type": "watermark", "text": "@GLITCHBOUND2469", "start": 0.0, "end": round(L + 0.4, 3)},
                      {"type": "hud", "text": "REALITY: 12%", "alert": True, "start": 0.0, "end": round(L + 0.4, 3)}]
    tl["parts"] = info
    # the creator (2026-12-18): no heavy black vignette anywhere in this chapter (the assembler's vignette off;
    # the renderer's frames carry none either)
    tl["assemble"] = {"vignette": [[0.0, round(L + 0.4, 3), 0.0]]}
    json.dump(tl, open(os.path.join(out, "timeline.json"), "w"), indent=1)
    print(f"wrote {out}: {L:.3f} s; parts at", [(p["id"], p["offset"], p["length"]) for p in info])


if __name__ == "__main__":
    main(*sys.argv[1:3])
