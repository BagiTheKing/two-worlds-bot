"""Finale 5/5's sound, whole, on the clock of src/lookdev/rescue.py and after.py (0 = the frame after 4/5's last one).
    python tools/finale5_sound.py movie/finale5_whole
The rescue itself (4.40 to 17.70) is tools/finale5_v4_sound.py's, as the creator approved it; this file plays what is before it and after it."""
import json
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
rng = np.random.default_rng(51)
WB, WC, WH, WI, WJ, WT = 2.70, 4.40, 17.70, 20.90, 22.30, 24.90        # rescue.py
TIP, STEP, SLIP, GRAB, TOUCH, LET_S, LET_N, FOLD, WAKE = 2.30, 2.12, 19.52, 19.74, 25.75, 26.55, 27.05, 27.10, 27.30
WL, WM, WN, WO, WP, WR, WS, WU, WV, WW, LUNGE, BLACK, CRED = 28.20, 31.20, 33.95, 37.00, 41.70, 44.10, 50.00, 53.00, 59.10, 62.10, 66.72, 67.45, 68.00      # after.py
QUACK, RUN0, SCOOP, GROUND, CELL_T = 36.45, 37.55, 38.72, 51.16, 49.75
END = 81.0
SAY = {"patch_allow": 0.60, "noob_back": 28.60, "steve_jumped": 31.55, "noob_bridge": 34.35, "noob_duck": 38.75, "patch_did": 42.15, "steve_null": 44.75, "noob_void": 48.85,
       "null_fix": 54.50, "null_back": 59.75, "null_finish": 62.80}
GAIN = {"noob_duck": 0.95, "patch_allow": 1.55}
N = int((END + 0.4) * SR)
T = np.arange(N) / SR
D = M.D


def curve(ks):
    return np.interp(T, [k for k, _ in ks], [v for _, v in ks])


# no ducking under a line, ever: one level for the whole of a scene, and slow ramps between scenes
LEVEL = curve([(0, .66), (0.5, .52), (2.0, .52), (WB, .95), (WT, 1.0), (TOUCH + .3, .85), (WL, .74), (36.0, .74), (WO + .5, 1.0), (41.0, .95), (WP + .3, .84), (WR - .2, .95), (WR + 1.0, 1.25), (49.6, 1.25), (51.0, 1.0), (WU, .95), (WU + 1.5, .62), (63.5, .62), (LUNGE - .15, 1.0), (END, 1.0)])


def noise(lo, hi):
    return A.norm(A.band(rng.standard_normal(N), lo, hi))


def goo(at_len, f0=150, wet=1.0, seed=0):
    """Something wet that moves: bubbles that rise in it, and the smack of it letting go."""
    q = np.random.default_rng(900 + seed)
    n = int(at_len * SR)
    out = np.zeros(n + SR // 4)
    for _ in range(int(9 + 26 * at_len)):
        a = q.uniform(0, 0.85) * at_len
        d = q.uniform(0.018, 0.075)
        t = np.arange(int(d * SR)) / SR
        f = f0 * q.uniform(0.8, 4.5)
        A.place(out, np.sin(2 * np.pi * (f * t + f * q.uniform(0.6, 2.4) * t * t / d / 2)) * np.sin(np.pi * t / d) ** 2, a, q.uniform(0.15, 0.6))
    x = q.standard_normal(len(out))
    F = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(out), 1 / SR)
    x = np.fft.irfft(F * np.exp(-((np.log2(np.maximum(fr, 1) / 900)) / 1.1) ** 2), len(out))
    x /= np.abs(x).max()
    tt = np.arange(len(out)) / SR
    g = np.interp(tt, np.linspace(0, at_len + 0.25, 24), np.r_[0, q.uniform(0, 1, 21) ** 2.5, 0, 0])
    out = out + wet * 0.55 * x * g
    return out / np.abs(out).max()


def score():
    out = np.zeros(N + 8 * SR)
    put = lambda c, at, g: M.place(out, c, at, g)
    # the dread 4/5 left; then he makes up his mind, and the drums go with him
    put(M.strings([D - 28, D - 16, D - 13, D - 9], 2.6, bright=0.4, attack=0.05), 0.0, 0.66)
    put(M.brass([D - 24, D - 17, D - 12], 0.9, bright=0.55, attack=0.25), 1.55, 0.34)
    put(M.timpani(D - 24, 1.0), TIP, 0.9)
    at, i = TIP, 0
    while at < WC - 0.05:                                    # the dive, into the rescue's own music
        k = (at - TIP) / (WC - TIP)
        root = D - 24 + (0, 0, 3)[min(2, int(k * 3))]
        put(M.strings([root, root + (12 if i % 4 else 19)], 0.19, bright=0.5 + 0.2 * k, attack=0.012, vib=0.002), at, 0.30 + 0.16 * k)
        if i % 4 == 0:
            put(M.timpani(root, 0.5 + 0.3 * k), at, 0.55)
        at += 0.165
        i += 1
    for m, a, d in ((D - 5, 3.0, .5), (D, 3.6, .85)):
        put(M.brass([m - 12, m], d + 0.1, bright=0.65, attack=0.05), a, 0.34)
    # up the cliff: lighter than the climb out of the void; it runs to the plank, and stops on one high note
    at, i = 18.10, 0
    while at < SLIP - 0.08:
        k = (at - 18.1) / (SLIP - 18.1)
        root = (D - 12, D - 8, D - 5)[min(2, int(k * 3))]
        put(M.strings([root, root + (12 if i % 2 else 7)], 0.17, bright=0.5 + 0.3 * k, attack=0.01, vib=0.002), at, 0.30 + 0.12 * k)
        at += 0.150
        i += 1
    put(M.strings([D + 18, D + 19], GRAB - SLIP + 0.16, bright=0.4, attack=0.02), SLIP, 0.22)
    put(M.timpani(D - 24, 0.8), GRAB, 0.7)
    for m, a, v in ((D - 12, GRAB + .02, .30), (D - 5, 21.33, .24), (D - 6, 21.92, .26)):       # his face: two dry plucks
        put(M.pluck(m, 0.22), a, v)
    # one in each hand: the film's own big tune, once, wide open
    put(M.timpani(D - 24, 1.0), WJ, 0.9)
    for ch, a, d in (([D - 24, D - 12, D - 5, D, D + 4], WJ, 1.05), ([D - 19, D - 7, D, D + 5, D + 9], 23.25, 0.95), ([D - 17, D - 5, D + 2, D + 7, D + 11], 24.10, 0.95), ([D - 24, D - 12, D - 5, D + 4, D + 12], WT, 1.7)):
        put(M.strings(ch, d + 0.2, bright=0.62, attack=0.05), a, 0.44)
        put(M.brass(ch[:3], d + 0.1, bright=0.65, attack=0.04), a, 0.32)
    for m, a, d in ((D + 4, WJ, .42), (D + 7, 22.72, .55), (D + 12, 23.25, .82), (D + 9, 24.10, .40), (D + 11, 24.50, .42), (D + 12, WT, 1.1)):
        put(M.brass([m - 12, m], d + 0.08, bright=0.8, attack=0.03), a, 0.40)
    put(M.choir([D, D + 4, D + 7, D + 12], 2.6), WJ, 0.32)
    # his eyes: his own theme, in the major
    for m, a, v in ((D + 4, 26.95, .32), (D + 7, 27.36, .36), (D + 12, 27.80, .38)):
        put(M.piano(m, 2.6, v), a, 0.80)
    put(M.strings([D - 12, D - 5, D, D + 4], 2.7, bright=0.3, attack=0.9), 26.3, 0.32)
    # the talk: a warm bed that never stops, and plucked notes, light, out of the way of the words
    for ch, a, d in (([D - 24, D - 12, D - 5], 28.0, 3.8), ([D - 19, D - 12, D - 3], 31.3, 2.9), ([D - 15, D - 8, D - 3], 33.9, 2.4)):
        put(M.strings(ch, d, bright=0.28, attack=0.7), a, 0.46)
    chords = ([D - 12, D - 5, D + 4], [D - 7, D, D + 5], [D - 3, D + 4, D + 9], [D - 5, D + 2, D + 7])
    for j in range(5):
        a = 28.4 + 1.62 * j
        for q, m in enumerate(chords[j % 4]):
            put(M.guitar(m, 1.6, 0.45), a + 0.02 * q, 0.30)
        put(M.guitar(chords[j % 4][2], 1.1, 0.35), a + 0.81, 0.24)
    # the duck: he turns, he runs, he has it
    for j, m in enumerate((D, D + 7, D + 4, D + 7, D + 12, D + 7)):
        put(M.pluck(m, 0.16), 36.62 + 0.115 * j, 0.16)
    put(M.strings([D - 12, D - 5, D, D + 4, D + 7], 1.5, bright=0.5, attack=0.45), 37.35, 0.44)
    for j, m in enumerate((D + 4, D + 7, D + 9, D + 11)):
        put(M.piano(m, 1.6, 0.4), 37.55 + 0.27 * j, 0.6)
    put(M.brass([D - 12, D - 5, D, D + 4], 0.7, bright=0.7, attack=0.03), SAY["noob_duck"], 0.28)
    for ch, a, d in (([D - 19, D - 12, D - 7, D, D + 4], 39.75, 1.2), ([D - 17, D - 10, D - 5, D + 2, D + 7], 40.75, 1.2), ([D - 24, D - 12, D - 5, D, D + 4], 41.75, 2.7)):
        put(M.strings(ch, d, bright=0.5, attack=0.15), a, 0.36)
        for q, m in enumerate(ch[1:]):
            put(M.guitar(m, 1.6, 0.5), a + 0.09 * q, 0.17)
    # the four of them: wide and quiet; at his question it turns
    put(M.strings([D - 24, D - 12, D - 5, D + 4], 3.6, bright=0.3, attack=0.9), 43.9, 0.36)
    for m, a, v in ((D + 7, 44.2, .30), (D + 4, 47.85, .28), (D + 3, 48.4, .28)):
        put(M.piano(m, 3.0, v), a, 0.75)
    put(M.strings([D - 24, D - 16, D - 9, D + 3], 3.6, bright=0.25, attack=1.2), 47.7, 0.36)
    # down to it
    put(M.strings([D - 28, D - 16, D - 15, D - 9], 3.1, bright=0.40, attack=1.4), 50.1, 0.60)
    put(M.choir([D - 9, D - 4, D - 3], 2.4), 50.8, 0.30)
    # Null
    put(M.strings([D - 28, D - 16], 13.0, bright=0.25, attack=1.0), 53.3, 0.46)
    put(M.choir([D - 16, D - 9, D - 8], 5.4), 54.2, 0.24)
    for m, a in ((D + 3, 58.2), (D + 2, 58.75), (D - 1, 61.95)):
        put(M.piano(m, 3.0, 0.36), a, 0.7)
    put(M.timpani(D - 28, 0.9), WV, 0.8)
    put(M.brass([D - 28, D - 16, D - 9], 2.6, bright=0.4, attack=0.8), WV, 0.34)
    put(M.timpani(D - 28, 0.8), WW, 0.7)
    put(M.lowpass(M.cymbal_swell(1.5), 7000), LUNGE - 1.35, 0.46)
    put(M.brass([D - 28, D - 27, D - 16, D - 15], 0.75, bright=1.0, attack=0.02), LUNGE, 0.62)
    # the credits: the friends' song, plain
    seq = ([D - 12, D - 5, D, D + 4], [D - 7, D, D + 5, D + 9], [D - 3, D + 4, D + 7, D + 12], [D - 5, D + 2, D + 7, D + 11])
    tune = ((D + 7, 0.0), (D + 12, 0.5), (D + 11, 1.0), (D + 7, 1.5), (D + 9, 2.2), (D + 5, 3.0), (D + 4, 4.4), (D + 7, 4.9), (D + 12, 5.4), (D + 16, 6.0), (D + 14, 6.6), (D + 11, 7.5), (D + 12, 8.8))
    for j in range(5):
        ch = seq[j % 4] if j < 4 else seq[0]
        a = CRED + 0.3 + 2.2 * j
        put(M.strings(ch, 2.5 if j < 4 else 3.4, bright=0.4, attack=0.3), a, 0.36)
        for q in range(8 if j < 4 else 4):
            put(M.guitar(ch[q % 4], 1.4, 0.5), a + 0.275 * q, 0.16)
    for m, a in tune:
        put(M.piano(m, 2.6, 0.42), CRED + 0.3 + a, 0.7)
    out = M.reverb(out, 2.2, 0.28, 5)[:N]
    return out / np.abs(out).max()


def bed():
    mix = np.zeros(N)
    place = lambda c, at, g: A.place(mix, c, at, g)
    mix += 0.30 * noise(160, 1400) * curve([(0, .45), (TIP - .1, .30), (TIP + .3, .8), (WC, 1.1), (WC + .3, 0), (WH - .4, 0), (WH, .5), (18.8, 1.0), (19.5, .45), (WI, .25), (WJ - .05, .25), (WJ + .15, 1.0), (24.2, .9), (WT + .1, .45), (TOUCH, .10), (WL, .05), (WS + .6, .05), (52.4, .05), (WU - .1, .7), (WU, 0), (END, 0)])
    mix += 0.34 * noise(30, 115) * curve([(0, 1.0), (TIP, .7), (WC, 1.0), (WC + .3, 0), (WH, 0), (18.8, .4), (19.5, .1), (WJ, .1), (WJ + .3, .5), (WT, .3), (TOUCH, 0), (WS - .4, 0), (51.4, .35), (WU - .1, 1.1), (WU, .08), (54.5, .34), (WV, .55), (LUNGE, .7), (LUNGE + .5, 1.3), (BLACK, 0), (END, 0)])
    # the ledge, his decision, the jets; and Steve, who reached too far
    place(A.sfx_servo(0.45, 1.1), 1.72, 0.32)
    place(A.sfx_puff(), TIP - 0.05, 0.5)
    place(A.sfx_whoosh(0.8), TIP + 0.02, 0.7)
    place(A.sfx_step(), STEP - 0.08, 0.40)
    place(A.sfx_whoosh(0.25), 2.66, 0.34)                    # he comes off the edge; the hand on the plank; the plank takes him
    place(A.sfx_thump(125, 0.18, 0.7), 2.92, 0.70)
    place(A.sfx_groan(0.6), 3.00, 0.16)
    jet = np.interp(np.arange(int(26.0 * SR)) / SR, [0, .15, 2.1, 2.5, 15.2, 15.5, 16.8, 17.3, 18.6, 20.0, 20.2, 22.6, 23.45, 24.3, 24.8, 26.0], [0, .8, .7, 0, 0, .7, 1.0, .5, .30, .35, .9, .8, .6, .30, .10, .03])
    th = A.sfx_thruster(26.0)
    th = A.band(th, 30, 1300) + 0.25 * A.band(th, 3200, 9000)
    place(th[:len(jet)] * jet[:len(th)], TIP, 0.30)
    # up the cliff: rock and roots going by; the plank; the hand that slips, the hand that does not
    for at in (18.25, 18.70, 19.05):
        place(A.sfx_whoosh(0.4), at, 0.34)
    place(A.sfx_servo(0.22, 1.4), SLIP - 0.02, 0.34)
    place(A.sfx_whoosh(0.25), SLIP + 0.03, 0.30)
    place(A.sfx_thump(105, 0.22, 0.7), GRAB, 0.75)
    place(A.sfx_clunk(1.25), GRAB, 0.50)
    place(A.sfx_groan(0.7), GRAB + 0.10, 0.16)
    # out over the valley; down
    place(A.sfx_gust(2.4), WJ - 0.05, 0.62)
    place(A.sfx_whoosh(0.8), WJ - 0.08, 0.55)
    place(A.sfx_thump(80, 0.35, 0.5), TOUCH, 0.62)
    place(A.sfx_grass_step(True), TOUCH, 0.60)
    place(A.sfx_grass_step(), TOUCH + 0.12, 0.45)
    # the hands let go; the arms fold away
    place(A.sfx_clunk(1.4), LET_S, 0.26)
    place(A.sfx_servo(0.35, 1.25), LET_S + 0.04, 0.24)
    place(A.sfx_clunk(1.3), LET_N, 0.26)
    place(A.sfx_servo(0.55, 1.0), FOLD + 0.12, 0.26)
    place(A.sfx_clunk(1.1), FOLD + 0.95, 0.30)
    place(A.sfx_hiss(0.3), FOLD + 1.0, 0.12)
    place(A.sfx_breath(0.6), WAKE - 0.10, 0.50)
    for at in (27.0, 27.32, 27.62, 27.9):
        place(A.sfx_grass_step(), at, 0.20)
    # the duck
    place(A.sfx_quack(1), QUACK, 0.50)
    for i in range(10):
        place(A.sfx_grass_step(), 36.95 + 0.140 * i, 0.15)
    for i in range(5):
        place(A.sfx_grass_step(True), RUN0 + 0.05 + 0.185 * i, 0.34)
    place(A.sfx_whoosh(0.3), SCOOP - 0.05, 0.26)
    place(A.sfx_quack(1), 39.42, 0.42)
    place(A.sfx_quack(2), 40.42, 0.34)
    place(A.sfx_puff(), 40.9, 0.28)
    place(A.sfx_servo(0.4, 1.3), 41.78, 0.20)
    place(A.sfx_chime(1.2), 42.02, 0.18)
    for at in (43.96, 44.12):                                # they sit down
        place(A.sfx_grass_step(True), at, 0.24)
    m = A.morning_meadow(GROUND + 0.5 - 24.4)
    m = m if m.ndim == 1 else m.mean(1)
    n = len(m) / SR
    place(A.norm(m) * np.interp(np.arange(len(m)) / SR, [0, 1.8, n - 2.2, n - 1.3, n - .5, n], [0, 1, 1, .45, .2, 0]), 24.4, 0.26)
    # what is left of him in the grass (symbiote.py, its clock starts at CELL_T): it shivers, goes soft, reaches, pulls; it looks at us
    for i in range(9):
        place(A.sfx_click(), CELL_T + 0.42 + 0.045 * i, 0.10 + 0.02 * i)
    place(A.sfx_glitch(0.35), CELL_T + 0.45, 0.16)
    place(goo(0.55, 110, 0.8, 1), CELL_T + 0.66, 0.34)
    for a, g, k in ((1.04, .22, 2), (1.18, .20, 3), (1.32, .36, 4), (1.60, .22, 5), (1.80, .40, 6)):
        place(goo(0.24, 190, 1.0, k), CELL_T + a, g)
    place(goo(0.45, 90, 0.7, 7), CELL_T + 1.98, 0.30)
    place(A.sfx_glitch(0.22), CELL_T + 2.12, 0.30)           # two eyes
    place(A.sfx_thump(44, 0.8, 0.8), CELL_T + 2.13, 0.75)
    for b, g in ((50.85, .30), (51.35, .45), (51.86, .6), (52.55, .9), (52.78, .7)):
        place(A.sfx_heart(), b, g)
    place(A.sfx_whoosh(0.5), CELL_T + 2.72, 0.42)            # into its black
    # Null: a head, and what drips from it
    place(A.sfx_glitch(0.5), 53.62, 0.30)
    for i in range(9):
        place(goo(0.18 + 0.12 * rng.random(), 95, 0.6, 20 + i), 54.0 + 1.02 * i + 0.5 * rng.random(), 0.09 + 0.05 * rng.random())
    for at in (56.9, 58.6, 61.7):
        place(A.sfx_glitch(0.22), at, 0.16)
    place(A.sfx_glitch(0.4), 66.0, 0.30)
    place(A.sfx_horror_slam(), LUNGE, 0.95)
    place(A.sfx_roar(1.1), LUNGE - 0.02, 0.55)
    mix *= curve([(0, 1), (BLACK - 0.02, 1), (BLACK, 0), (END, 0)])
    return mix


def rescue():
    """The approved scene, as it was, and the tail of its last chord."""
    import finale5_v4_sound as V
    x = np.tanh((V.bed() * 0.80 + 0.62 * V.score()) * 1.15) * V.curve(V.CALM)
    x = np.tanh(x * 1.05)
    a, b = int(V.WC * SR), int(V.WH * SR)
    x = x / np.abs(x[a:b]).max() * 0.87
    out = np.zeros(N)
    out[:len(x)] = x
    return out


def main(out):
    os.makedirs(out, exist_ok=True)
    approved = rescue()                                      # first of all: the sound kit draws its noise in order, and this must come out as it was
    src = os.path.join(ROOT, "movie", "finale5")
    x, sr = sf.read(os.path.join(src, "voice.flac"))
    assert sr == SR
    x = x if x.ndim == 1 else x.mean(1)
    with open(os.path.join(src, "timeline.json")) as f:
        tl = json.load(f)
    dry, wet, lines = np.zeros(N), np.zeros(N + 6 * SR), []
    for q in tl["lines"]:
        at = SAY[q["name"]]
        seg = x[int(q["start"] * SR):int((q["end"] + 0.14) * SR)].copy()
        e = int(0.010 * SR)
        seg[:e] *= np.linspace(0, 1, e)
        e = int(0.12 * SR)
        seg[-e:] *= np.linspace(1, 0, e) ** 0.7
        A.place(dry, seg, at, GAIN.get(q["name"], 1.0))
        big = q["who"] == "null"
        M.place(wet, M.reverb(np.concatenate([seg, np.zeros(3 * SR)]), 3.0 if big else 1.2, 0.6 if big else 0.3, 9), at, 1.3 if big else 0.35)
        d = q["end"] - q["start"]
        lines.append({**q, "start": at, "end": round(at + d, 3), "caption": False})
    mix = bed() * 0.72 + 0.62 * score()
    mix *= curve([(0, .92), (.25, 1), (END, 1)])
    mix = np.tanh(mix * 1.15)
    mix = mix / 0.838386 * 0.86 * LEVEL + dry * 0.66 + wet[:N] * 0.16
    mix = np.tanh(mix * 1.05)
    mix = mix / 0.814000 * 0.87
    mix = mix * np.sqrt(curve([(WC - .12, 1), (WC, 0), (WH, 0), (WH + .85, 1)])) + approved * np.sqrt(curve([(WC - .12, 0), (WC, 1), (WH, 1), (WH + .85, 0)]))
    mix = np.clip(mix, -0.89, 0.89)
    mix *= np.interp(T, [END - 1.2, END + 0.2], [1, 0])
    sf.write(os.path.join(out, "audio.flac"), mix.astype(np.float32), SR)
    sf.write(os.path.join(out, "voice.flac"), dry.astype(np.float32), SR)
    B = (("ledge", 0, WB), ("dive", WB, WC), ("rescue", WC, WH), ("cliff", WH, WI), ("hair", WI, WJ), ("flight", WJ, WT), ("landing", WT, WL), ("back_line", WL, WO), ("duck", WO, WP), ("we_did_it", WP, WR), ("the_question", WR, WS), ("what_is_left", WS, WU), ("null", WU, CRED), ("credits", CRED, END))
    t = {"id": "movie_finale5", "fps": 24, "length": END, "pre": -45.0, "lines": lines, "cast": {}, "impacts": [], "fx_times": {}, "assemble": {"vignette": [[0, 99, 0.45]]}, "beats": {k: [a, b] for k, a, b in B},
         "overlays": [{"type": "watermark", "text": "@GLITCHBOUND2469", "start": 0.0, "end": CRED}], "vignette_off": [[0.0, WC, 0.05], [15.3, 49.6, 0.05]]}
    with open(os.path.join(out, "timeline.json"), "w") as f:
        json.dump(t, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
