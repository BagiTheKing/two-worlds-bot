"""The leap's sound: wind and a rising roar, feet on wood, the slab breaking, one huge blow, silence, then the fall.
    python tools/leap_sound.py movie/leap"""
import json
import os
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
os.environ.setdefault("VOICE_ENGINE", "none")
import audio as A                                                      # noqa: E402

SR = A.SR
rng = np.random.default_rng(4)
SMASH, B, OFF, C, HIT, GRAB, TIP, END = 0.78, 1.7, 3.0, 4.3, 4.9, 6.35, 7.35, 10.6
N = int((END + 0.4) * SR)
T = np.arange(N) / SR


def curve(ks):
    return np.interp(T, [k for k, _ in ks], [v for _, v in ks])


def noise(lo, hi):
    return A.norm(A.band(rng.standard_normal(N), lo, hi))


def sweep(dur, f0, f1, p=1.0):
    x = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** ((x / dur) ** p)) / SR)


def main(out):
    mix = np.zeros(N)
    # air: the block's rush, the run, the leap; it stops dead at the blow, and comes back under the fall
    mix += 0.34 * noise(180, 1500) * curve([(0, .35), (.7, .55), (.9, .7), (1.65, 1.0), (1.72, .22), (3.0, .32), (3.3, .7), (4.25, .5), (4.32, .9), (4.86, 1.3), (4.93, .0), (5.35, .02), (6.2, .22), (7.4, .45), (8.6, 1.0), (9.8, .7), (END, 0)])
    mix += 0.30 * noise(35, 130) * curve([(0, .6), (1.65, 1.0), (1.72, .3), (3.2, .35), (4.3, .9), (4.86, 1.4), (4.93, 0), (6.4, .12), (7.6, .7), (9.2, 1.0), (END, 0)])
    # the block's voice: a hot electric hum that climbs as it comes
    f = curve([(0, 90), (1.68, 190), (1.72, 70), (3.2, 80), (4.3, 150), (4.88, 330), (4.92, 120), (6.3, 98), (7.3, 82), (END, 60)])
    ph = 2 * np.pi * np.cumsum(f) / SR
    hum = np.sin(ph) + 0.5 * np.sin(2 * ph + 0.4) + 0.28 * np.sin(3.01 * ph) + 0.12 * np.sin(5.02 * ph)
    mix += 0.10 * hum * (1 + 0.35 * np.sin(2 * np.pi * 13 * T)) * curve([(0, .6), (1.66, 1.3), (1.74, .15), (3.2, .25), (4.3, .9), (4.88, 1.7), (4.93, 0), (5.3, .15), (5.7, .5), (6.3, .8), (7.4, .5), (9.0, .2), (END, 0)])
    A.place(mix, A.sfx_break(), SMASH - 0.02, 0.75)
    A.place(mix, A.sfx_thump(62, 0.6, 0.7), SMASH - 0.02, 0.75)
    for i in range(16):                                      # bricks clattering off
        A.place(mix, A.sfx_place(), SMASH + 0.06 + 0.5 * rng.random(), 0.10 + 0.14 * rng.random())
    A.place(mix, A.sfx_whoosh(0.5), 1.35, 0.8)               # past us, on the cut
    k = 0                                                    # his feet: grass, then boards, the last ones breaking
    step = 0.5 / 2.55
    s0 = np.ceil(B / step) * step
    while s0 + k * step < OFF:
        at = s0 + k * step
        wood = at > 2.45
        A.place(mix, A.sfx_thump(95 if wood else 70, 0.18, 0.5), at, 0.42 + 0.2 * wood)
        A.place(mix, A.sfx_punch_wood() if wood else A.sfx_step(), at, 0.5 if wood else 0.45)
        if at > 2.6:
            A.place(mix, A.sfx_break(), at + 0.03, 0.30)
        k += 1
    A.place(mix, A.sfx_break(), OFF - 0.02, 0.6)             # the last plank
    A.place(mix, A.sfx_thump(58, 0.5, 0.6), OFF - 0.02, 0.8)
    A.place(mix, A.sfx_whoosh(0.9), OFF, 0.8)
    x = np.arange(int(1.1 * SR)) / SR                        # drawn in, before the blow
    A.place(mix, A.norm(A.band(rng.standard_normal(len(x)), 500, 6000)) * (x / 1.1) ** 3.2, HIT - 1.1, 0.55)
    # the blow
    x = np.arange(int(2.4 * SR)) / SR
    boom = np.sin(2 * np.pi * np.cumsum(30 + 95 * np.exp(-x * 9)) / SR) * np.exp(-x / 0.55)
    crack = A.norm(A.band(rng.standard_normal(len(x)), 200, 7000)) * np.exp(-x / 0.055)
    A.place(mix, np.tanh(2.2 * boom + 1.3 * crack), HIT - 0.01, 1.25)
    ring = sum(np.sin(2 * np.pi * fr * x) * g for fr, g in ((2093, .5), (3136, .3), (4310, .15))) * np.exp(-x / 0.9) * np.minimum(1, x / 0.12)
    A.place(mix, ring, HIT + 0.05, 0.05)                     # ears ringing in the silence
    for at in (5.62, 5.95):                                  # it slips; it slips again
        A.place(mix, A.sfx_crackle(0.3), at, 0.6)
        A.place(mix, A.sfx_whoosh(0.3), at, 0.25)
    A.place(mix, A.sfx_thump(84, 0.4, 0.45), GRAB - 0.03, 0.95)   # his
    A.place(mix, np.concatenate([sweep(0.9, 330, 660, 0.7) * np.exp(-np.arange(int(0.9 * SR)) / SR / 0.35)]), GRAB, 0.07)
    A.place(mix, A.sfx_sub_drop(2.4), TIP + 0.05, 0.75)      # and down
    A.place(mix, A.sfx_plunge(2.6) * np.linspace(1, 0, int(2.6 * SR)) ** 0.7, TIP + 0.1, 0.55)
    mix = np.tanh(mix * 1.1)
    mix = mix / np.abs(mix).max() * 0.89
    fade = np.interp(T, [0, 0.03, END - 0.5, END + 0.05], [0, 1, 1, 0])
    import soundfile as sf
    os.makedirs(out, exist_ok=True)
    sf.write(os.path.join(out, "audio.flac"), (mix * fade).astype(np.float32), SR)
    with open(os.path.join(out, "timeline.json"), "w") as fo:
        json.dump({"id": "movie_leap", "fps": 24, "length": END, "lines": [], "cast": {}, "overlays": [{"type": "watermark", "text": "@GLITCHBOUND2469", "start": 0.0, "end": END + 0.4}], "impacts": [HIT], "fx_times": {}, "vignette_off": [],
                   "beats": {"block_view": [0, B], "run": [B, OFF], "leap": [OFF, C], "block_view_2": [C, HIT], "blow": [HIT, GRAB], "clutch": [GRAB, TIP], "dive": [TIP, END]}}, fo, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
