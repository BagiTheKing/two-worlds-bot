"""Finale 5/5: the rendered film, the credits after it (from the beat "credits" of the timeline), and the whole sound.
    python tools/finale5_join.py FILM.mp4 movie/finale5_whole OUT.mp4"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "src", "lookdev"))
W, H, FPS = 1920, 1080, 24


def main(film, sound, out):
    from credits_card import credits_frame
    with open(os.path.join(sound, "timeline.json")) as f:
        tl = json.load(f)
    c0, end = tl["beats"]["credits"]
    n = int(round((end - c0) * FPS))
    with tempfile.TemporaryDirectory() as d:
        for i in range(n):
            credits_frame(os.path.join(d, f"{i:04d}.png"), i / FPS, end - c0, W, H)
        g = (f"[0:v]scale={W}:{H},setsar=1,fps={FPS},trim=end_frame={int(round(c0 * FPS))},setpts=PTS-STARTPTS[a];"
             f"[1:v]setsar=1,fps={FPS}[b];[a][b]concat=n=2:v=1[v]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", film, "-framerate", str(FPS), "-i", os.path.join(d, "%04d.png"), "-i", os.path.join(sound, "audio.flac"),
                        "-filter_complex", g, "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "256k", "-t", str(end), "-movflags", "+faststart", out], check=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
