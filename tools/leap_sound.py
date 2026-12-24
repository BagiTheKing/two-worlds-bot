"""The leap's sound: the block's rush among Null's pieces, the slab, the sky going quiet for the two lines, the run, the dock
breaking, the catch (a soft held moment), "NOOB!" across the abyss, the fall; the published takes; and its score.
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
# as in src/lookdev/leap.py: the cuts on the story clock; the leap's own clock + S
SMASH, B, C, D_, E, F, G, H, I, END = 2.6, 4.0, 8.45, 11.1, 12.3, 14.3, 14.9, 16.6, 18.1, 20.95
S = 9.75
RS, PLANT, OFF, HIT, GRAB = 1.78 + S, 3.10 + S, 3.3 + S, 5.15 + S, 5.4 + S
SAY = {"noob_remember": 4.75, "noob_player": 6.40, "steve_dont": 8.65, "steve_noob": 16.68}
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
    """Low strings and timpani with the block; then almost nothing: a piano and a held chord for his line, cellos pulsing under
    Steve's; the drive again as he runs, the horns' call, the breath as he leaves the ground; at the catch one warm chord; and
    it sinks with him. (D minor, the finale's key.)"""
    D = M.D
    out = np.zeros(N + 6 * SR)
    put = lambda c, at, g: M.place(out, c, at, g)
    step = 0.17

    def drive(a, b, g0, g1):
        i, at = 0, a
        while at < b - 0.1:
            m = [D - 24, D - 24, D - 28, D - 26][int((at - a) / (step * 7)) % 4]
            quiet = 0.55 if OFF + 0.05 < at < OFF + 0.75 else 1.0
            put(M.strings([m, m + 12], step * 1.15, bright=0.4, attack=0.02, vib=0.002), at, 0.55 * (1.0 if i % 4 == 0 else 0.68) * (g0 + (g1 - g0) * (at - a) / (b - a)) * quiet)
            at += step
            i += 1
    drive(0.0, SMASH + 0.75, 0.60, 0.95)
    for k, v in ((0.0, 0.9), (1.19, 0.6), (SMASH, 1.0)):
        put(M.timpani(D - 24, v), k, 0.8)
    for iv, off, d in ((0, 0.0, 0.42), (3, 0.45, 0.3), (7, 0.8, 1.2)):
        put(M.brass([D - 12 + iv, D - 24 + iv], d + 0.12, bright=0.7, attack=0.06), 0.35 + off, 0.36)
    put(M.strings([D - 12, D - 5, D + 3], 2.0, bright=0.45, attack=0.5), SMASH + 0.1, 0.40)      # up into the sky with it
    # "Steve, remember... I am a Roblox player."
    put(M.strings([D - 24, D - 12, D - 5], C - B + 0.8, bright=0.25, attack=0.9), B - 0.1, 0.30)
    for m, a, v in ((D + 12, 0.35, 0.45), (D + 7, 2.05, 0.42), (D + 10, 2.40, 0.40), (D + 15, 3.95, 0.45)):
        put(M.piano(m, 2.6, v), B + a, 0.80)
    # "DON'T-"
    put(M.timpani(D - 24, 0.6), SAY["steve_dont"] + 0.18, 0.6)
    at = C + 0.05
    while at < D_ - 0.1:
        put(M.strings([D - 28 if at > 9.9 else D - 26], 0.30, bright=0.35, attack=0.03), at, 0.40 + 0.18 * (at - C) / (D_ - C))
        at += 0.34
    # over the top, and he goes
    drive(D_, HIT, 0.62, 1.0)
    for k, v in ((D_, 0.8), (RS, 0.6), (E, 0.8), (PLANT, 1.0), (F, 0.8), (F + 0.17, 0.5), (F + 0.34, 0.8)):
        put(M.timpani(D - 24, v), k, 0.75)
    for iv, off, d in ((0, 0.0, 0.32), (3, 0.34, 0.2), (7, 0.56, 0.62)):   # the call, as he runs
        put(M.brass([D - 12 + iv, D - 24 + iv], d + 0.12, bright=0.8, attack=0.05), RS + 0.1 + off, 0.42)
    for iv, off, d in ((5, 0.0, 0.3), (8, 0.32, 0.25), (12, 0.6, 1.15)):     # and higher, as he flies
        put(M.brass([D - 12 + iv, D - 24 + iv], d + 0.12, bright=0.9, attack=0.05), OFF + 0.06 + off, 0.5)
    put(M.strings([D - 12, D - 4, D + 3], HIT - OFF + 0.1, bright=0.7, attack=1.5), OFF, 0.42)
    cy = M.lowpass(M.cymbal_swell(1.7), 7000)                # it rolls up to the catch and lets go, it isn't cut
    put(cy * np.interp(np.arange(len(cy)) / SR, [0, 1.45, 1.5, len(cy) / SR], [1, 1, 0.8, 0]), HIT - 1.5, 0.40)
    # he has him
    put(M.strings([D - 28, D - 16, D - 9, D - 4, D], H - HIT + 0.9, bright=0.45, attack=0.25), HIT + 0.02, 0.62)
    put(M.choir([D - 4, D, D + 5], H - HIT + 1.0), HIT + 0.1, 0.22)
    for m, a, v in ((D + 12, 0.30, 0.55), (D + 9, 0.78, 0.45), (D + 5, 1.26, 0.5)):
        put(M.piano(m, 2.6, v), HIT + a, 0.85)
    # "NOOB!", and down
    put(M.timpani(D - 24, 0.7), H, 0.6)
    put(M.strings([D - 31, D - 19, D - 12, D - 7], END - H + 1.5, bright=0.4, attack=0.7), H - 0.05, 0.60)
    put(M.choir([D - 7, D - 4, D + 5], END - I + 1.8), I - 0.2, 0.34)
    for m, a, v in ((D + 4, 0.25, 0.45), (D, 1.05, 0.42), (D - 3, 1.85, 0.4)):
        put(M.piano(m, 3.0, v), I + a, 0.7)
    out = M.reverb(out, 2.4, 0.3, 5)[:N]
    return out / np.abs(out).max()


def voices(out):
    """The published takes (movie/finale4), at this cut's times; "NOOB!" rings across the abyss. Writes voice.flac (dry, for the lips)."""
    import soundfile as sf
    src = os.path.join(ROOT, "movie", "finale4")
    x, sr = sf.read(os.path.join(src, "voice.flac"))
    assert sr == SR
    x = x if x.ndim == 1 else x.mean(1)
    with open(os.path.join(src, "timeline.json")) as f:
        lines = [q for q in json.load(f)["lines"] if q["name"] in SAY]
    dry, wet, L = np.zeros(N), np.zeros(N + 5 * SR), []
    for q in lines:
        seg = x[int(q["start"] * SR):int(q["end"] * SR)].copy()
        e = int(0.012 * SR)
        seg[:e] *= np.linspace(0, 1, e)
        seg[-e:] *= np.linspace(1, 0, e)
        at = SAY[q["name"]]
        A.place(dry, seg, at, 1.0)
        if q["name"] == "steve_noob":
            tail = np.concatenate([seg, np.zeros(4 * SR)])
            M.place(wet, M.reverb(tail, 3.4, 0.55, 9), at, 1.0)
        L.append({**q, "start": at, "end": round(at + q["end"] - q["start"], 3), "caption": False})
    sf.write(os.path.join(out, "voice.flac"), dry.astype(np.float32), SR)
    return dry, wet[:N], L


def main(out):
    import soundfile as sf
    os.makedirs(out, exist_ok=True)
    dry, wet, lines = voices(out)
    mix = np.zeros(N)
    # air: the block's rush; the sky opens and it falls away for the lines; the dive, the run, the leap; held breath; the fall
    mix += 0.34 * noise(180, 1500) * curve([(0, .55), (.6, .85), (2.2, .95), (SMASH, 1.1), (2.95, .7), (B - .05, .32), (B + .3, .14), (D_ - .2, .15), (D_ + .1, .75), (E - .02, .7), (E + .1, .30), (OFF, .32), (OFF + .3, .6), (F - .02, .5), (F + .04, .85), (HIT - .04, 1.1), (HIT + .15, .30), (H - .1, .22), (H + .1, .30), (I - .05, .35), (I + .3, .85), (19.4, 1.0), (20.4, .7), (END, 0)])
    mix += 0.30 * noise(35, 130) * curve([(0, .8), (SMASH, 1.0), (B, .45), (C, .30), (D_, .35), (D_ + .2, .7), (E, .45), (OFF + .2, .4), (F, .7), (HIT - .04, 1.0), (HIT + .2, .25), (H, .25), (I, .5), (19.6, 1.0), (END, 0)])
    # the block's voice: a warm electric hum, there whenever we are with it
    f = curve([(0, 105), (SMASH - .05, 150), (SMASH + .1, 210), (B, 150), (D_, 150), (D_ + .8, 135), (E, 120), (OFF + .6, 110), (F, 150), (HIT - .02, 250), (HIT + .2, 165), (H, 120), (I, 95), (END, 60)])
    ph = 2 * np.pi * np.cumsum(f) / SR
    hum = np.sin(ph) + 0.5 * np.sin(2 * ph + 0.4) + 0.28 * np.sin(3.01 * ph) + 0.12 * np.sin(5.02 * ph)
    mix += 0.085 * hum * (1 + 0.35 * np.sin(2 * np.pi * 13 * T)) * curve([(0, .9), (SMASH, 1.2), (B - .1, .4), (B + .1, .05), (D_ - .05, .05), (D_ + .1, .9), (E - .05, .7), (E + .1, .18), (F - .05, .3), (F + .05, .9), (HIT, 1.1), (HIT + .25, .5), (H - .05, .3), (H + .1, 0), (I, .2), (END, 0)])
    # Null's pieces: they go by, they rattle off the pillars and the tiles, and keep coming down far off
    for i in range(20):
        at = 0.05 + 3.3 * (i + rng.random()) / 20
        A.place(mix, A.sfx_whoosh(0.35 + 0.3 * rng.random()), at, 0.10 + 0.22 * rng.random())
    for i in range(34):
        at = 2.5 * rng.random() ** 0.8
        A.place(mix, A.sfx_place() if i % 3 else A.sfx_punch_wood(), at, 0.08 + 0.20 * rng.random())
    for at in (4.3, 5.2, 7.75, 8.3, 9.55, 11.0, 11.9, 12.6, 17.9):
        A.place(mix, A.sfx_thump(48, 0.7, 0.5), at, 0.13 + 0.09 * rng.random())
    # the slab
    A.place(mix, A.sfx_break(), SMASH - 0.02, 0.85)
    A.place(mix, A.sfx_thump(62, 0.6, 0.7), SMASH - 0.02, 0.9)
    for i in range(16):
        A.place(mix, A.sfx_place(), SMASH + 0.06 + 0.5 * rng.random(), 0.10 + 0.14 * rng.random())
    A.place(mix, A.sfx_whoosh(0.9), SMASH + 0.08, 0.5)
    A.place(mix, A.sfx_whoosh(0.8), D_ + 0.05, 0.45)         # over the top of its arc
    for n in range(12):                                      # his feet, where the picture puts them (leap.gait): grass, then boards
        x = (n + 0.5) * 1.02
        if x >= 3.05:
            break
        at = RS + (PLANT - RS) * (x / 3.05) ** (1 / 1.45)
        if at < PLANT - 0.1:
            wood = 6.35 - x < 4.1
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
    A.place(mix, A.norm(A.band(rng.standard_normal(len(x)), 500, 6000)) * (x / 1.1) ** 3.2, HIT - 1.1, 0.30)
    A.place(mix, A.sfx_thump(84, 0.4, 0.45), HIT, 0.8)       # into his arms
    A.place(mix, np.concatenate([sweep(0.9, 330, 660, 0.7) * np.exp(-np.arange(int(0.9 * SR)) / SR / 0.35)]), GRAB, 0.07)
    x = np.arange(int(2.8 * SR)) / SR                        # and down: a low tone that sinks and dies away by itself
    f = 58 * np.exp(-x * 0.55) + 30
    A.place(mix, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.interp(x, [0, 0.5, 1.4, 2.75, 2.8], [0, 1, 0.9, 0, 0]), I, 0.26)
    A.place(mix, A.sfx_plunge(2.8) * np.interp(np.arange(int(2.8 * SR)) / SR, [0, 0.5, 1.6, 2.8], [0, 1, 0.75, 0]), I + 0.02, 0.62)
    mix = mix * 0.80 + 0.62 * score()
    duck = np.ones(N)                                        # everything gives way to a voice
    for q in lines:
        duck = np.minimum(duck, np.interp(T, [q["start"] - 0.25, q["start"] + 0.05, q["end"] - 0.05, q["end"] + 0.45], [1, 0.50, 0.50, 1]))
    mix = np.tanh(mix * 1.1) * duck
    mix = mix / np.abs(mix).max() * 0.86 + dry * 0.62 + wet * 0.42
    mix = np.tanh(mix * 1.05)
    mix = mix / np.abs(mix).max() * 0.74
    fade = np.interp(T, [0, 0.03, END - 0.5, END + 0.05], [0, 1, 1, 0])
    sf.write(os.path.join(out, "audio.flac"), (mix * fade).astype(np.float32), SR)
    beats = dict(zip(("block_flies", "noob_line", "steve_line", "block_falls", "leap", "reach", "catch", "noob_cry", "fall"), zip((0, B, C, D_, E, F, G, H, I), (B, C, D_, E, F, G, H, I, END))))
    with open(os.path.join(out, "timeline.json"), "w") as fo:
        json.dump({"id": "movie_leap", "fps": 24, "length": END, "lines": lines, "cast": {}, "overlays": [{"type": "watermark", "text": "@GLITCHBOUND2469", "start": 0.0, "end": END + 0.4}], "impacts": [], "fx_times": {}, "vignette_off": [], "assemble": {"vignette": [[0, 99, 0.45]]},
                   "beats": beats}, fo, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
