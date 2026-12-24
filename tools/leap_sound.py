"""The leap's sound: wind and a rising roar, the slab breaking, feet, the dock going under him, he catches it, a soft held moment, then the fall; and its score.
    python tools/leap_sound.py movie/leap"""
import json
import math
import os
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
os.environ.setdefault("VOICE_ENGINE", "none")
import audio as A                                                      # noqa: E402
import music as M                                                      # noqa: E402

SR = A.SR
rng = np.random.default_rng(4)
SMASH, B, PLANT, OFF, C, HIT, GRAB, TIP, END = 0.62, 1.7, 2.80, 3.0, 4.3, 4.9, 5.15, 6.75, 9.8
N = int((END + 0.4) * SR)
T = np.arange(N) / SR


def curve(ks):
    return np.interp(T, [k for k, _ in ks], [v for _, v in ks])


def noise(lo, hi):
    return A.norm(A.band(rng.standard_normal(N), lo, hi))


def sweep(dur, f0, f1, p=1.0):
    x = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** ((x / dur) ** p)) / SR)


def score():
    """Low strings and timpani driving at them; the horns' call as he runs and leaps; and at the catch it all falls away
    to one warm chord and a piano: he has him. Then the strings sink with the two of them. (D minor, the finale's key.)"""
    D = M.D
    out = np.zeros(N + 5 * SR)
    r = np.random.default_rng(3)
    put = lambda c, at, g: M.place(out, c, at, g)
    step = 0.17
    i, at = 0, 0.0
    while at < HIT - 0.12:
        m = [D - 24, D - 24, D - 28, D - 26][int(at / (step * 7)) % 4]
        quiet = 0.55 if OFF + 0.05 < at < OFF + 0.75 else 1.0            # the breath as he leaves the ground
        put(M.strings([m, m + 12], step * 1.15, bright=0.4, attack=0.02, vib=0.002), at, 0.55 * (1.0 if i % 4 == 0 else 0.68) * (0.55 + 0.45 * at / HIT) * quiet)
        at += step
        i += 1
    for k, v in ((SMASH, 0.8), (B, 1.0), (B + 0.34, 0.5), (B + 0.68, 0.7), (PLANT, 1.0), (C, 0.8), (C + 0.17, 0.5), (C + 0.34, 0.8)):
        put(M.timpani(D - 24, v), k, 0.75)
    for iv, off, d in ((0, 0.0, 0.32), (3, 0.34, 0.2), (7, 0.56, 0.62)):   # the call, as he runs
        put(M.brass([D - 12 + iv, D - 24 + iv], d + 0.12, bright=0.8, attack=0.05), B + 0.05 + off, 0.42)
    for iv, off, d in ((5, 0.0, 0.3), (8, 0.32, 0.25), (12, 0.6, 1.15)):     # and higher, as he flies
        put(M.brass([D - 12 + iv, D - 24 + iv], d + 0.12, bright=0.9, attack=0.05), OFF + 0.06 + off, 0.5)
    put(M.strings([D - 12, D - 4, D + 3], HIT - OFF + 0.1, bright=0.7, attack=1.5), OFF, 0.42)
    cy = M.lowpass(M.cymbal_swell(1.7), 7000)                # it rolls up to the catch and lets go, it isn't cut
    put(cy * np.interp(np.arange(len(cy)) / SR, [0, 1.45, 1.5, len(cy) / SR], [1, 1, 0.8, 0]), HIT - 1.5, 0.40)
    # he has him
    put(M.strings([D - 28, D - 16, D - 9, D - 4, D], TIP - HIT + 0.9, bright=0.45, attack=0.25), HIT + 0.02, 0.62)
    put(M.choir([D - 4, D, D + 5], TIP - HIT + 1.0), HIT + 0.1, 0.22)
    for m, a, v in ((D + 12, 0.30, 0.55), (D + 9, 0.78, 0.45), (D + 5, 1.26, 0.5)):
        put(M.piano(m, 2.6, v), HIT + a, 0.85)
    # and down
    put(M.strings([D - 31, D - 19, D - 12, D - 7], END - TIP + 1.5, bright=0.4, attack=0.7), TIP - 0.05, 0.62)
    put(M.choir([D - 7, D - 4, D + 5], END - TIP + 1.5), TIP + 0.2, 0.34)
    for m, a, v in ((D + 4, 0.35, 0.45), (D, 1.15, 0.42), (D - 3, 2.0, 0.4)):
        put(M.piano(m, 3.0, v), TIP + a, 0.7)
    out = M.reverb(out, 2.4, 0.3, 5)[:N]
    return out / np.abs(out).max()


def main(out):
    mix = np.zeros(N)
    # air: the block's rush, the run, the leap; it drops away as he catches it, and comes back under the fall
    mix += 0.34 * noise(180, 1500) * curve([(0, .35), (.7, .55), (.9, .7), (1.65, 1.0), (1.72, .22), (3.0, .32), (3.3, .7), (4.25, .5), (4.32, .9), (4.86, 1.1), (5.05, .30), (5.6, .16), (6.4, .24), (7.0, .6), (8.0, 1.0), (9.1, .7), (END, 0)])
    mix += 0.30 * noise(35, 130) * curve([(0, .6), (1.65, 1.0), (1.72, .3), (3.2, .35), (4.3, .9), (4.86, 1.1), (5.1, .25), (6.2, .15), (7.2, .7), (8.5, 1.0), (END, 0)])
    # the block's voice: a hot electric hum that climbs as it comes
    f = curve([(0, 90), (1.68, 190), (1.72, 70), (3.2, 80), (4.3, 150), (4.88, 330), (5.1, 165), (6.3, 120), (7.3, 90), (END, 60)])
    ph = 2 * np.pi * np.cumsum(f) / SR
    hum = np.sin(ph) + 0.5 * np.sin(2 * ph + 0.4) + 0.28 * np.sin(3.01 * ph) + 0.12 * np.sin(5.02 * ph)
    mix += 0.10 * hum * (1 + 0.35 * np.sin(2 * np.pi * 13 * T)) * curve([(0, .6), (1.66, 1.3), (1.74, .15), (3.2, .25), (4.3, .9), (4.88, 1.4), (5.1, .6), (6.0, .35), (7.4, .3), (8.8, .15), (END, 0)])
    A.place(mix, A.sfx_break(), SMASH - 0.02, 0.75)
    A.place(mix, A.sfx_thump(62, 0.6, 0.7), SMASH - 0.02, 0.75)
    for i in range(16):                                      # bricks clattering off
        A.place(mix, A.sfx_place(), SMASH + 0.06 + 0.5 * rng.random(), 0.10 + 0.14 * rng.random())
    A.place(mix, A.sfx_whoosh(0.5), 1.42, 0.8)               # over our heads, on the cut
    A.place(mix, A.sfx_whoosh(0.6), 1.86, 0.55)              # and round again, out across the void
    A.place(mix, A.sfx_whoosh(0.9), 3.7, 0.4)                # coming back
    for n in range(12):                                      # his feet, where the picture puts them (leap.gait): grass, then boards
        x = (math.pi / 2 + n * math.pi - 0.5) * 1.16 / math.pi
        if not 0 <= x < 5.3:
            continue
        at = B - 0.12 + (PLANT - B + 0.12) * (x / 5.3) ** (1 / 1.35)
        if B <= at < PLANT - 0.1:
            wood = 8.6 - x < 4.1
            A.place(mix, A.sfx_thump(95 if wood else 70, 0.18, 0.5), at, 0.45 + 0.2 * wood)
            A.place(mix, A.sfx_punch_wood() if wood else A.sfx_step(), at, 0.5)
    A.place(mix, A.sfx_thump(66, 0.35, 0.7), PLANT, 0.95)    # both feet down, the boards give
    A.place(mix, A.sfx_punch_wood(), PLANT, 0.8)
    A.place(mix, A.sfx_creak(0.3), PLANT + 0.01, 0.35)
    A.place(mix, A.sfx_snap(), PLANT + 0.10, 0.7)            # and break as he drives off
    for k in range(9):                                       # the rest of it goes, down into the void
        A.place(mix, A.sfx_break() if k % 3 else A.sfx_punch_wood(), PLANT + 0.13 + 0.085 * k + 0.05 * rng.random(), 0.55 * 0.80 ** k)
    A.place(mix, A.sfx_whoosh(0.9), OFF, 0.8)
    x = np.arange(int(1.1 * SR)) / SR                        # drawn in, before the catch
    A.place(mix, A.norm(A.band(rng.standard_normal(len(x)), 500, 6000)) * (x / 1.1) ** 3.2, HIT - 1.1, 0.35)
    A.place(mix, A.sfx_thump(84, 0.4, 0.45), HIT, 0.9)                # into his arms
    A.place(mix, np.concatenate([sweep(0.9, 330, 660, 0.7) * np.exp(-np.arange(int(0.9 * SR)) / SR / 0.35)]), GRAB, 0.07)
    x = np.arange(int(3.4 * SR)) / SR                        # and down: a low tone that sinks and dies away by itself
    f = 58 * np.exp(-x * 0.55) + 30
    A.place(mix, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.interp(x, [0, 0.7, 1.6, 3.35, 3.4], [0, 1, 0.9, 0, 0]), TIP, 0.26)
    A.place(mix, A.sfx_plunge(3.0) * np.interp(np.arange(int(3.0 * SR)) / SR, [0, 0.8, 1.8, 3.0], [0, 1, 0.75, 0]), TIP + 0.05, 0.62)
    mix = mix * 0.80 + 0.62 * score()
    mix = np.tanh(mix * 1.1)
    mix = mix / np.abs(mix).max() * 0.89
    fade = np.interp(T, [0, 0.03, END - 0.5, END + 0.05], [0, 1, 1, 0])
    import soundfile as sf
    os.makedirs(out, exist_ok=True)
    sf.write(os.path.join(out, "audio.flac"), (mix * fade).astype(np.float32), SR)
    with open(os.path.join(out, "timeline.json"), "w") as fo:
        json.dump({"id": "movie_leap", "fps": 24, "length": END, "lines": [], "cast": {}, "overlays": [{"type": "watermark", "text": "@GLITCHBOUND2469", "start": 0.0, "end": END + 0.4}], "impacts": [], "fx_times": {}, "vignette_off": [], "assemble": {"vignette": [[0, 99, 0.45]]},
                   "beats": {"block_view": [0, B], "run": [B, OFF], "leap": [OFF, C], "block_view_2": [C, HIT], "catch": [HIT, TIP], "dive": [TIP, END]}}, fo, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
