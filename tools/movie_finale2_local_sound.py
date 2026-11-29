"""The movie's FINALE 2/5 sound, built locally (no speech key here): episodes/movie_finale2.json with
VOICES_FROM=movie/finale2_published (the published takes), and the one new take (Patch's "Wait-how did I miss
this?! Look!", `new_take`) recorded by voices run 46270015700 and kept in movie/finale2_published since; any new_take would be stood in for by
his published "Oh my gosh..." take (lifted from the published mix: ep10_p6_fall run 43324335673).

    python tools/movie_finale2_local_sound.py <out_dir>
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "src"))


def main(out):
    os.environ["VOICES_FROM"] = os.path.join(REPO, "movie", "finale2_published")
    os.environ["VOICE_ENGINE"] = "gemini"
    os.environ["VOICE_STEM"] = "1"
    import audio as A
    pub = os.environ["VOICES_FROM"]
    v, sr = sf.read(os.path.join(pub, "voice.flac"))
    p6 = json.load(open(os.path.join(pub, "p6", "timeline.json")))
    ln = next(x for x in p6["lines"] if x["name"] == "patch_omg")
    v6, _ = sf.read(os.path.join(pub, "p6", "voice.flac"))
    stand_in = v6[int(ln["start"] * sr):int(ln["end"] * sr)]

    def lines(ep, cache_dir):
        names = [e["name"] for e in ep["events"] if "line" in e]
        print("stand-in takes for", names)
        return {n: (np.asarray(stand_in), sr) for n in names}

    A.gemini_lines = lines
    A.finish = lambda s, sr_, pitch: s          # the stand-in is a finished take already
    A.build(os.path.join(REPO, "episodes", "movie_finale2.json"), out)


if __name__ == "__main__":
    main(sys.argv[1])
