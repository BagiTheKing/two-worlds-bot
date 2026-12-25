"""Finale 5/5 version 4: the sound of the rescue (C to K of src/lookdev/rescue.py), on its clock.
    python tools/finale5_v4_sound.py OUT.wav [FROM TO]"""
import os
import sys

import numpy as np
import soundfile as sf

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
os.environ.setdefault("VOICE_ENGINE", "none")
import audio as A                                                      # noqa: E402
import music as M                                                      # noqa: E402

SR = A.SR
rng = np.random.default_rng(54)
WC, WD, WE, WF, WG, WK, WH = 4.40, 8.20, 10.80, 12.60, 13.90, 15.30, 17.70                                  # rescue.py
UNFOLD, UNFOLD_L, SWOOP, CATCH, TAUT, OUT_AT, STUCK, FREE, SHUT = 4.75, 2.40, 7.74, 9.30, 9.56, 15.34, 15.55, 16.08, 16.35
END = 18.7
N = int(END * SR)
T = np.arange(N) / SR
CELLS = 66                                                             # (rescue.locks: how many come back before the last two)
LOCKS = [12.30 + 2.96 * (i / 59) ** 0.95 for i in range(60)] + [15.36 + 0.115 * i for i in range(6)]
CALM = [(0, 1), (OUT_AT, 1), (STUCK, .60), (SHUT - .02, .72), (SHUT, 1.0), (END, 1)]


def curve(ks):
    return np.interp(T, [k for k, _ in ks], [v for _, v in ks])


def noise(lo, hi):
    return A.norm(A.band(rng.standard_normal(N), lo, hi))


def score():
    D = M.D
    out = np.zeros(N + 8 * SR)
    put = lambda c, at, g: M.place(out, c, at, g)
    # the upgrade: a low pulse, and one voice more with every piece that locks
    put(M.strings([D - 24, D - 12], 3.5, bright=0.35, attack=0.3), WC, 0.40)
    for i in range(20):
        at = WC + 0.10 + 0.168 * i
        put(M.strings([D - 24 + (0, 0, 3, 5)[min(3, i // 5)]], 0.15, bright=0.5 + 0.02 * i, attack=0.01, vib=0.002), at, 0.30 + 0.012 * i)
    for k, m in ((0.28, D - 12), (0.44, D - 9), (0.52, D - 5), (0.68, D - 2), (0.97, D + 3)):
        put(M.brass([m - 12, m], 0.55, bright=0.6 + 0.3 * k, attack=0.03), UNFOLD + k * UNFOLD_L, 0.26 + 0.16 * k)
    put(M.brass([D - 24, D - 12, D - 5, D, D + 3], 0.85, bright=0.85, attack=0.03), UNFOLD + UNFOLD_L, 0.44)      # his own chord: arms open
    put(M.timpani(D - 24, 1.0), UNFOLD + UNFOLD_L, 0.75)
    # the swoop: everything thins out to one high note, and he has him
    put(M.strings([D + 7, D + 8], CATCH - WD + 0.1, bright=0.4, attack=0.35), WD, 0.20)
    put(M.timpani(D - 28, 1.0), TAUT, 1.0)
    put(M.brass([D - 24, D - 17, D - 9, D - 5], 1.5, bright=0.7, attack=0.04), TAUT, 0.44)
    put(M.strings([D - 24, D - 17, D - 12, D - 5], 1.9, bright=0.45, attack=0.1), TAUT, 0.44)
    # up: the leap's call, a step higher each time
    at, i = 10.9, 0
    while at < OUT_AT - 0.05:
        k = (at - 10.9) / (OUT_AT - 10.9)
        root = (D - 24, D - 21, D - 19, D - 17)[min(3, int(k * 4))]
        put(M.strings([root, root + 12, root + (19 if i % 2 else 24)], 0.17, bright=0.5 + 0.4 * k, attack=0.01, vib=0.002), at, 0.30 + 0.26 * k)
        if i % 2 == 0:
            put(M.timpani(root, 0.45 + 0.45 * k), at, 0.5)
        at += 0.150
        i += 1
    for m, a, d in ((D - 5, 11.4, .36), (D, 11.76, .75), (D - 2, 12.6, .36), (D + 3, 12.96, .80), (D, 13.9, .3), (D + 5, 14.2, .60), (D + 7, 14.9, .42)):
        put(M.brass([m - 12, m], d + 0.1, bright=0.8, attack=0.04), a, 0.42)
    # out, and he sticks: the chord hangs and shakes; he pulls; free; then the ground, and the day
    put(M.brass([D - 12, D - 5, D], 0.30, bright=0.8, attack=0.02), OUT_AT, 0.40)
    for i in range(8):
        put(M.strings([D - 24, D - 17, D - 11 + i // 3, D + 1 + i // 3], 0.10, bright=0.6 + 0.06 * i, attack=0.01), STUCK + 0.02 + 0.066 * i, 0.32 + 0.035 * i)
    put(M.strings([D - 12, D - 5, D, D + 7], 0.30, bright=0.8, attack=0.02), FREE, 0.42)
    put(M.timpani(D - 24, 1.0), SHUT, 1.0)
    put(M.brass([D - 24, D - 12, D - 5, D, D + 4], 1.9, bright=0.8, attack=0.03), SHUT, 0.50)
    put(M.strings([D - 12, D, D + 4, D + 7, D + 12], 2.3, bright=0.6, attack=0.05), SHUT, 0.44)
    put(M.choir([D, D + 4, D + 7, D + 12], 2.0), SHUT, 0.40)
    out = M.reverb(out, 2.0, 0.26, 5)[:N]
    return out / np.abs(out).max()


def bed():
    mix = np.zeros(N)
    place = lambda c, at, g: A.place(mix, c, at, g)
    mix += 0.30 * noise(160, 1400) * curve([(0, .6), (WC, .9), (6.0, .6), (SWOOP, .55), (WD - .05, 1.2), (WD + .1, .7), (CATCH, .8), (10.4, .25), (11.2, .4), (WF - .02, 1.0), (13.15, 1.2), (WG - .02, .7), (WG + .02, .16), (OUT_AT - .05, .25), (OUT_AT + .05, .7), (STUCK, .2), (FREE, .5), (SHUT - .05, .3), (16.95, .8), (WH, .5), (END, .3)])
    mix += 0.34 * noise(30, 115) * curve([(0, .8), (WC, .9), (SWOOP, .8), (CATCH, .8), (TAUT, 1.2), (10.6, .7), (WF, 1.1), (WG, 1.0), (15.25, 1.3), (OUT_AT + .05, .5), (SHUT - .02, .3), (SHUT, 1.2), (SHUT + .6, .3), (WH, .1), (END, 0)])
    th = A.sfx_thruster(END - WC)
    th = A.band(th, 30, 1300) + 0.25 * A.band(th, 3200, 9000)             # (without its whine near 2300 Hz)
    n = np.arange(len(th)) / SR + WC
    place(th * np.interp(n, [WC, SWOOP, 8.0, 9.2, TAUT, 9.9, 10.6, WF, 13.2, WG, WG + .02, 15.1, OUT_AT, STUCK, 15.8, SHUT, WH, END], [.35, .35, 1, .5, .9, 1.7, 1.2, 1.8, 1.8, .9, .35, .8, 1.3, .8, 1.6, 1.1, .6, 0]), WC, 0.30)
    # the arms: his side opens, sleeve by sleeve, the forearms swing out, the hands turn in, a grip test
    for a, d, p, g in ((0.02, .35, 1.3, .34), (0.18, .6, .9, .34), (0.52, .42, .8, .40), (0.72, .32, 1.35, .32)):
        place(A.sfx_servo(d, p), UNFOLD + a * UNFOLD_L, g)
    for i, a in enumerate((0.10, 0.28, 0.36, 0.44, 0.52, 0.68, 0.84, 0.97)):
        place(A.sfx_clunk(1.25 - 0.06 * i), UNFOLD + a * UNFOLD_L, 0.42 + 0.05 * i)
        if a in (0.52, 0.68, 0.97):
            place(A.sfx_thump(62, 0.3, 0.6), UNFOLD + a * UNFOLD_L, 0.45)
    place(A.sfx_hiss(0.35), UNFOLD + 0.02, 0.24)
    place(A.sfx_servo(0.3, 1.5), 7.30, 0.26)
    place(A.sfx_clunk(1.5), 7.47, 0.40)
    place(A.sfx_whoosh(0.6), SWOOP + 0.10, 0.75)
    place(A.sfx_whoosh(0.5), CATCH - 0.42, 0.50)
    # the hand closes; the arm runs out; he strains
    place(A.sfx_clunk(1.1), CATCH, 0.75)
    place(A.sfx_thump(58, 0.7, 0.6), TAUT, 1.0)
    place(A.sfx_groan(1.2), TAUT + 0.05, 0.30)
    place(A.sfx_servo(1.0, 0.6), TAUT + 0.15, 0.36)
    place(A.sfx_servo(0.45, 1.1), 10.98, 0.28)
    tb = A.sfx_turbine(1.7)
    tb = A.band(tb * np.minimum(1, np.arange(len(tb))[::-1] / (0.45 * SR)), 60, 1500)       # (it goes out under the rush, it does not stop)
    place(tb, WF - 1.5, 0.45)
    place(A.sfx_whoosh(0.7), 13.0 - 0.30, 0.80)
    # the earth: block after block
    for i, at in enumerate(LOCKS):
        near = at >= WG
        k = i / (CELLS - 1)
        place(A.sfx_place(), at, (0.42 + 0.20 * k if near else 0.24) * (0.85 + 0.3 * rng.random()))
        if near and i % 3 == 0:
            place(A.sfx_thump(80 - 18 * k, 0.22, 0.7), at, 0.26 + 0.24 * k)
    place(A.sfx_rumble_rise(2.6), OUT_AT - 2.62, 0.36)
    place(A.sfx_whoosh(0.5), OUT_AT - 0.10, 0.70)
    # stuck: a dull stop, the second hand, he strains, and he pops out
    place(A.sfx_thump(92, 0.25, 0.8), STUCK, 0.75)
    place(A.sfx_servo(0.14, 1.4), 15.58, 0.30)
    place(A.sfx_clunk(1.2), 15.71, 0.60)
    place(A.sfx_groan(0.48), 15.64, 0.34)
    place(A.sfx_servo(0.44, 0.7), 15.68, 0.40)
    place(A.sfx_thump(120, 0.16, 0.8), FREE, 0.60)
    place(A.sfx_whoosh(0.35), FREE - 0.05, 0.55)
    place(A.sfx_place(), SHUT - 0.10, 0.55)
    place(A.sfx_slam(1.4), SHUT, 0.95)
    place(A.sfx_sub_drop(1.4), SHUT, 0.70)
    for i in range(14):
        place(A.sfx_place(), SHUT + 0.22 + 0.7 * rng.random(), 0.06 + 0.08 * rng.random())
    place(A.sfx_whoosh(0.8), 16.75, 0.55)
    return mix


def main(out, a=WC, b=WH):
    mix = bed() * 0.80 + 0.62 * score()
    mix = np.tanh(mix * 1.15)
    mix *= curve(CALM)
    mix = np.tanh(mix * 1.05)
    x = mix[int(a * SR):int(b * SR)].copy()
    x *= np.interp(np.arange(len(x)) / SR, [0, .15, b - a - .35, b - a], [0, 1, 1, 0])
    sf.write(out, (x / np.abs(x).max() * 0.87).astype(np.float32), SR)


if __name__ == "__main__":
    main(sys.argv[1], *[float(q) for q in sys.argv[2:4]])
