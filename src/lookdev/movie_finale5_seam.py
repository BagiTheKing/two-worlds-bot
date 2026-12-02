"""FINALE 4/5's new last shot (the creator's FINALE 5/5 blueprint, section 2: the continuity lock): 4/5's shot 9 (Steve
standing alone in the clearing, 47.5-52.4) is replaced by Steve still clinging to the restored wooden ledge, looking down
in horror as the Noob's glowing silhouette falls toward the cherry trees far below, Patch beside the ledge; 5/5 opens on
the exact next frame.

It is 5/5's own scene and clock (src/lookdev/movie_finale5.py) run before 0: 4/5's chapter time t4 is 5/5's
t4 - L4 (L4 = 4/5's length, 52.4). Run over 4/5's preview by range, on 4/5's timeline and sound (prep_dir=movie/finale4,
new_range=47.5-52.4, reuse_run_id=<4/5's run>, movie_id=movie_finale4_seam). 5/5's clock is read from
movie/finale5/timeline.json in the repo.

    python src/lookdev/movie_finale5_seam.py TIMELINE4 VOICE TEX ASSETS OUT --times 47.5,50.0 [--res 720] [--samples 20]
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import movie_finale5 as F5                                       # noqa: E402
from ep10_entrance import FPS                                    # noqa: E402

SEAM_FROM = 47.5                                                 # 4/5's shot 9 began here


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline")
    ap.add_argument("voice")
    ap.add_argument("tex_dir")
    ap.add_argument("assets")
    ap.add_argument("out_dir")
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--res", type=int, default=1080)
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--times")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    tl4 = json.load(open(a.timeline))
    L4 = float(tl4["length"])
    repo = os.path.abspath(os.path.join(HERE, "..", ".."))
    tl5 = json.load(open(os.path.join(repo, "movie", "finale5", "timeline.json")))
    F5.align(tl5)
    n_frames = int(round(L4 * FPS)) + 1
    if a.list:
        print(json.dumps({"frames": list(range(1, n_frames + 1)), "count": n_frames}))
        return
    if a.times:
        ts = [float(x) for x in a.times.split(",")]
    else:
        frames = list(range(1, n_frames + 1))
        k, n = (int(x) for x in a.shard.split("/"))
        per = (len(frames) + n - 1) // n
        ts = [(f - 1) / FPS for f in frames[k * per:(k + 1) * per]]
    items = [(int(round(t4 * FPS)) + 1, t4 - L4) for t4 in ts if t4 >= SEAM_FROM - 1e-6]
    if not items:
        return
    F5.T["seam"] = SEAM_FROM - L4
    a.voice = ""                                                 # nobody speaks in the seam
    E = F5.open_scene(tl5, a)
    F5.render_frames(E, os.path.abspath(a.out_dir), items)


if __name__ == "__main__":
    main()
