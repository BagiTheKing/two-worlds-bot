"""The movie's FINALE 5/5 sound, built locally: episodes/movie_finale5.json with VOICES_FROM=movie/finale5_published
(the published takes of P13-P14; no new line, so nothing goes to the speech service).

    python tools/movie_finale5_local_sound.py <out_dir>
"""
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "src"))


def main(out):
    os.environ["VOICES_FROM"] = os.path.join(REPO, "movie", "finale5_published")
    os.environ["VOICE_ENGINE"] = "gemini"
    os.environ["VOICE_STEM"] = "1"
    import audio as A
    A.finish = lambda s, sr_, pitch: s
    A.build(os.path.join(REPO, "episodes", "movie_finale5.json"), out)


if __name__ == "__main__":
    main(sys.argv[1])
