"""The movie's FINALE 3/5 sound, built locally (no speech key here): episodes/movie_finale3.json with
VOICES_FROM=movie/finale3_published (the published takes of P7-P9). The one new line (Steve's VO "...you left them
behind.", `new_take`) is recorded by the CI voices run and kept in movie/finale3_published afterwards; until then a
stand-in (the end of his published "...respawned..." take) holds its place.

    python tools/movie_finale3_local_sound.py <out_dir>
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "src"))


def main(out):
    os.environ["VOICES_FROM"] = os.path.join(REPO, "movie", "finale3_published")
    os.environ["VOICE_ENGINE"] = "gemini"
    os.environ["VOICE_STEM"] = "1"
    import audio as A
    pub = os.environ["VOICES_FROM"]
    v, sr = sf.read(os.path.join(pub, "voice.flac"))
    tl = json.load(open(os.path.join(pub, "timeline.json")))
    names = {ln["name"] for ln in tl["lines"]}
    if "steve_left" in names:
        print("steve_left: its real take is in the voices folder")
    ln = next(x for x in tl["lines"] if x["name"] == "steve_you")
    stand_in = v[int((ln["end"] - 1.5) * sr):int(ln["end"] * sr)]

    def lines(ep, cache_dir):
        ns = [e["name"] for e in ep["events"] if "line" in e]
        print("stand-in takes for", ns)
        return {n: (np.asarray(stand_in), sr) for n in ns}

    A.gemini_lines = lines
    A.finish = lambda s, sr_, pitch: s
    A.build(os.path.join(REPO, "episodes", "movie_finale3.json"), out)


if __name__ == "__main__":
    main(sys.argv[1])
