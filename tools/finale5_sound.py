"""Finale 5/5's sound, whole, on the clock of src/lookdev/rescue.py and after.py (0 = the frame after 4/5's last one).
    python tools/finale5_sound.py movie/finale5_whole"""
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
WB, WC, WD, WE, WF, WG, WH, WI, WJ, WK = 2.60, 4.50, 7.20, 9.40, 11.90, 14.20, 15.30, 17.30, 19.60, 22.40          # rescue.py
TIP, MISS, CATCH, SHUT = 2.30, 8.62, 9.95, 15.95
WL, WM, WN, WO, WP, WQ, WR, WS, WU, WV, WW, LUNGE, BLACK, CRED = 25.60, 31.30, 34.20, 36.20, 38.80, 41.80, 42.90, 51.00, 56.00, 62.10, 65.10, 69.72, 70.45, 71.00      # after.py
END = 84.0
SAY = {"patch_allow": 0.60, "noob_back": 26.70, "steve_jumped": 29.10, "noob_bridge": 31.85, "noob_duck": 36.75, "patch_did": 39.70, "steve_null": 43.00, "noob_void": 47.10,
       "null_fix": 57.50, "null_back": 62.75, "null_finish": 65.80}
GAIN = {"noob_duck": 0.95, "patch_allow": 1.55}
N = int((END + 0.4) * SR)
T = np.arange(N) / SR


def curve(ks):
    return np.interp(T, [k for k, _ in ks], [v for _, v in ks])


# no ducking under a line, ever: one level for the whole of a scene, and slow ramps between scenes
LEVEL = curve([(0, .66), (0.5, .52), (2.0, .52), (WB, .92), (WC, 1.0), (WI, 1.0), (WJ, 1.0), (WL, .80), (31.0, .80), (WM + .3, 1.0), (WP, .95), (WR, 1.38), (50, 1.38), (WS + 3, .95), (WU, .95), (WU + 1.5, .62), (66.5, .62), (LUNGE - .15, 1.0), (END, 1.0)])


def noise(lo, hi):
    return A.norm(A.band(rng.standard_normal(N), lo, hi))


def score():
    D = M.D
    out = np.zeros(N + 8 * SR)
    put = lambda c, at, g: M.place(out, c, at, g)
    # the dread 4/5 left; then he makes up his mind, and the drums go with him
    put(M.strings([D - 28, D - 16, D - 13, D - 9], 2.6, bright=0.4, attack=0.05), 0.0, 0.66)
    put(M.brass([D - 24, D - 17, D - 12], 0.9, bright=0.55, attack=0.25), 1.55, 0.34)
    put(M.timpani(D - 24, 1.0), TIP, 0.9)
    at, i = TIP, 0
    while at < MISS - 0.1:                                   # the dive: cellos running, higher and higher
        k = (at - TIP) / (MISS - TIP)
        root = D - 24 + (0, 0, 3, 3, 5, 5, 7, 8)[min(7, int(k * 8))]
        put(M.strings([root, root + (12 if i % 4 else 19)], 0.19, bright=0.5 + 0.3 * k, attack=0.012, vib=0.002), at, 0.30 + 0.22 * k)
        if i % 4 == 0:
            put(M.timpani(root, 0.5 + 0.3 * k), at, 0.55)
        at += 0.165
        i += 1
    for m, a, d in ((D - 5, 3.0, .5), (D, 3.6, .9), (D + 3, 4.7, .5), (D + 2, 5.2, .5), (D - 2, 5.7, 1.2), (D + 3, 7.1, .5), (D + 7, 7.6, .95)):
        put(M.brass([m - 12, m], d + 0.1, bright=0.65, attack=0.05), a, 0.34)
    # he misses: everything stops but one high note; then the catch
    put(M.strings([D + 19, D + 20], 1.25, bright=0.4, attack=0.02), MISS + 0.04, 0.20)
    put(M.timpani(D - 28, 1.0), CATCH, 1.0)
    put(M.brass([D - 24, D - 12, D - 9, D - 5], 1.9, bright=0.7, attack=0.04), CATCH, 0.46)
    put(M.strings([D - 24, D - 17, D - 12, D - 5], 2.2, bright=0.5, attack=0.1), CATCH, 0.46)
    # the climb: the leap's call, a step higher each time, into the major as they come out
    at, i = WF - 0.1, 0
    while at < SHUT - 0.05:
        k = (at - WF) / (SHUT - WF)
        root = (D - 24, D - 21, D - 19, D - 17)[min(3, int(max(0, k) * 4))]
        put(M.strings([root, root + 12, root + (19 if i % 2 else 24)], 0.17, bright=0.6 + 0.3 * k, attack=0.01, vib=0.002), at, 0.34 + 0.22 * k)
        if i % 2 == 0:
            put(M.timpani(root, 0.5 + 0.4 * k), at, 0.5)
        at += 0.150
        i += 1
    for m, a, d in ((D - 5, 12.0, .36), (D, 12.36, .8), (D - 2, 13.2, .36), (D + 3, 13.56, .8), (D, 14.4, .3), (D + 5, 14.7, .55), (D + 7, 15.25, .62)):
        put(M.brass([m - 12, m], d + 0.1, bright=0.8, attack=0.04), a, 0.44)
    put(M.timpani(D - 24, 1.0), SHUT, 1.0)
    put(M.brass([D - 24, D - 12, D - 5, D, D + 4], 1.6, bright=0.8, attack=0.03), SHUT, 0.50)
    put(M.choir([D, D + 4, D + 7, D + 12], 1.5), SHUT, 0.40)
    # is he...? a held breath
    put(M.strings([D - 17, D - 12, D - 5], 2.4, bright=0.25, attack=0.5), 17.7, 0.24)
    for m, a, v in ((D + 7, 20.0, .28), (D + 3, 20.9, .28), (D + 2, 21.8, .26)):
        put(M.piano(m, 2.6, v), a, 0.75)
    # his eyes: his own theme, in the major
    for m, a, v in ((D + 4, 23.10, .36), (D + 7, 23.62, .38), (D + 12, 24.15, .42), (D + 11, 24.95, .34), (D + 7, 25.45, .34)):
        put(M.piano(m, 3.0, v), a, 0.80)
    put(M.strings([D - 12, D - 5, D, D + 4], 3.6, bright=0.3, attack=1.2), 23.2, 0.30)
    # the talk: a warm bed that never stops, and plucked notes, light, out of the way of the words
    for ch, a, d in (([D - 24, D - 12, D - 5], 25.6, 4.2), ([D - 19, D - 12, D - 3], 29.2, 2.9), ([D - 15, D - 8, D - 3], 31.6, 2.6), ([D - 17, D - 10, D - 5], 33.6, 1.6)):
        put(M.strings(ch, d, bright=0.28, attack=0.7), a, 0.46)
    chords = ([D - 12, D - 5, D + 4], [D - 7, D, D + 5], [D - 3, D + 4, D + 9], [D - 5, D + 2, D + 7])
    for j in range(5):
        a = 27.0 + 1.8 * j
        for q, m in enumerate(chords[j % 4]):
            put(M.guitar(m, 1.7, 0.45), a + 0.02 * q, 0.30)
        put(M.guitar(chords[j % 4][2] + 0, 1.2, 0.35), a + 0.9, 0.24)
    # pulled in; the duck
    put(M.strings([D - 12, D - 5, D, D + 4, D + 7], 1.5, bright=0.45, attack=0.35), 34.35, 0.42)
    for j, m in enumerate((D + 4, D + 7, D + 9, D + 12)):
        put(M.piano(m, 1.6, 0.4), 34.5 + 0.24 * j, 0.6)
    for j, m in enumerate((D, D + 7, D + 4, D + 7, D + 12, D + 7)):
        put(M.pluck(m, 0.16), 36.05 + 0.115 * j, 0.16)
    put(M.brass([D - 12, D - 5, D, D + 4], 0.7, bright=0.7, attack=0.03), SAY["noob_duck"], 0.26)
    for ch, a, d in (([D - 19, D - 12, D - 7, D, D + 4], 37.9, 1.7), ([D - 17, D - 10, D - 5, D + 2, D + 7], 39.5, 1.5), ([D - 24, D - 12, D - 5, D, D + 4], 41.0, 1.9)):
        put(M.strings(ch, d, bright=0.5, attack=0.15), a, 0.36)
        for q, m in enumerate(ch[1:]):
            put(M.guitar(m + 0, 1.6, 0.5), a + 0.09 * q, 0.17)
    # the end of the dock: wide and quiet; at his answer it turns
    put(M.strings([D - 24, D - 12, D - 5, D + 4], 3.4, bright=0.3, attack=0.9), 42.2, 0.34)
    for m, a, v in ((D + 7, 42.3, .30), (D + 4, 46.1, .28), (D + 3, 46.6, .28)):
        put(M.piano(m, 3.0, v), a, 0.75)
    put(M.strings([D - 24, D - 16, D - 9, D + 3], 5.2, bright=0.25, attack=1.4), 45.9, 0.32)
    put(M.piano(D, 3.4, 0.3), 50.05, 0.8)
    put(M.strings([D - 28, D - 16, D - 15, D - 9], 5.0, bright=0.35, attack=2.6), 51.2, 0.55)
    put(M.choir([D - 9, D - 4, D - 3], 4.2), 52.0, 0.22)
    # Null
    put(M.strings([D - 28, D - 16], 13.0, bright=0.25, attack=1.0), 56.3, 0.46)
    put(M.choir([D - 16, D - 9, D - 8], 5.4), 57.2, 0.24)
    for m, a in ((D + 3, 61.2), (D + 2, 61.75), (D - 1, 64.95)):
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
    # the air: the ledge; the dive; the well; out; morning; the dark
    mix += 0.30 * noise(160, 1400) * curve([(0, .45), (TIP - .1, .30), (TIP + .3, .8), (WC - .1, 1.25), (WC + .1, .85), (WD, .70), (MISS, .60), (CATCH, .75), (11.6, .35), (12.4, .8), (WH - .05, 1.3), (WH + .1, .9), (SHUT, .7), (16.6, .25), (17.5, .10), (18.0, .35), (19.2, .10), (WJ + .2, .05), (WS, .05), (52.0, .30), (54.6, .55), (WU - .1, .9), (WU, 0), (END, 0)])
    mix += 0.34 * noise(30, 115) * curve([(0, 1.0), (TIP, .7), (WC, 1.0), (MISS, .7), (CATCH, 1.1), (11.8, .8), (WG, 1.1), (SHUT - .02, 1.2), (SHUT + .5, .5), (17.2, 0), (WS + .5, 0), (54, .4), (WU - .1, 1.0), (WU, .08), (57.5, .34), (WV, .55), (LUNGE, .7), (LUNGE + .5, 1.3), (BLACK, 0), (END, 0)])
    # the ledge, his decision, the jets
    place(A.sfx_servo(0.45, 1.1), 1.72, 0.32)
    place(A.sfx_puff(), TIP - 0.05, 0.5)
    place(A.sfx_whoosh(0.8), TIP + 0.02, 0.7)
    jet = np.interp(np.arange(int(17.6 * SR)) / SR, [0, .15, 5.9, 6.3, 6.9, 7.2, 7.6, 8.2, 9.4, 10.2, 14.5, 16.0, 17.1, 17.6], [0, .8, .65, .25, .3, 1.0, .7, 1.0, 1.0, 1.4, 1.2, .7, .35, 0])
    th = A.sfx_thruster(17.6)
    place(th[:len(jet)] * jet[:len(th)], TIP, 0.30)
    place(A.sfx_servo(0.6, 0.9), 7.6, 0.42)                  # the arms come out
    place(A.sfx_servo(0.35, 1.2), 8.2, 0.35)
    place(A.sfx_whoosh(0.35), MISS - 0.18, 0.55)
    place(A.sfx_clunk(1.3), MISS, 0.50)                      # it closes on nothing
    place(A.sfx_heart(), 8.95, 0.5)
    place(A.sfx_heart(), 9.45, 0.6)
    place(A.sfx_thump(60, 0.6, 0.6), CATCH, 0.9)
    place(A.sfx_clunk(0.9), CATCH, 0.65)
    place(A.sfx_groan(1.1), CATCH + 0.25, 0.32)
    place(A.sfx_servo(1.2, 0.7), CATCH + 0.5, 0.34)
    place(A.sfx_turbine(1.7), WF - 0.5, 0.5)
    for at in (12.6, 13.4, 14.3):
        place(A.sfx_whoosh(0.7), at, 0.35)
    place(A.sfx_rumble_rise(3.4), SHUT - 3.5, 0.42)          # it is closing
    place(A.sfx_whoosh(0.6), WH - 0.12, 0.75)
    place(A.sfx_horror_slam(), SHUT, 0.70)
    place(A.sfx_sub_drop(1.8), SHUT, 0.8)
    for i in range(16):
        place(A.sfx_place(), SHUT + 0.35 + 1.0 * rng.random(), 0.10 + 0.10 * rng.random())
    # up over the edge; down in the grass
    place(A.sfx_gust(1.4), 17.75, 0.50)
    place(A.sfx_thump(75, 0.4, 0.5), 19.66, 0.70)
    place(A.sfx_grass_step(True), 19.66, 0.6)
    place(A.sfx_clunk(1.2), 19.97, 0.34)
    place(A.sfx_hiss(0.5), 20.05, 0.18)
    for at in (19.75, 19.95):
        place(A.sfx_grass_step(), at, 0.45)
    for at in (20.42, 20.62, 20.83, 21.03):
        place(A.sfx_grass_step(), at, 0.20)
    place(A.sfx_heart(), 21.35, 0.35)
    place(A.sfx_heart(), 22.25, 0.45)
    place(A.sfx_breath(0.6), 22.95, 0.50)
    place(A.sfx_grass_step(), 25.95, 0.42)                   # he sits up
    place(A.sfx_grass_step(), 26.35, 0.30)
    place(A.sfx_grass_step(True), 34.35, 0.40)               # pulled in
    place(A.sfx_thump(110, 0.2, 0.3), 34.75, 0.26)
    place(A.sfx_quack(1), 35.50, 0.50)
    for i in range(9):
        place(A.sfx_grass_step(), 36.05 + 0.155 * i, 0.16)
    place(A.sfx_quack(2), 37.72, 0.44)
    place(A.sfx_puff(), 38.75, 0.32)
    place(A.sfx_servo(0.5, 1.2), 38.85, 0.24)
    place(A.sfx_chime(1.2), 39.58, 0.20)
    place(A.sfx_quack(1), 50.35, 0.16)
    m = A.morning_meadow(WS + 3.0 - 17.2)
    m = m if m.ndim == 1 else m.mean(1)
    n = len(m) / SR
    place(A.norm(m) * np.interp(np.arange(len(m)) / SR, [0, 1.6, 33.6, n], [0, 1, 1, 0]), 17.2, 0.26)
    # the crack
    for b, g in ((53.55, .5), (53.87, .35), (54.65, .7), (54.97, .5), (55.5, .9), (55.72, .7)):
        place(A.sfx_heart(), b, g)
    place(A.sfx_whoosh(1.2), 54.9, 0.45)
    place(A.sfx_erase(0.6), 54.7, 0.16)
    # Null: his pieces going home, one after another
    place(A.sfx_glitch(0.5), 56.62, 0.30)
    for i in range(46):
        at = 57.0 + 7.4 * (i + rng.random()) / 46
        place(A.sfx_place() if i % 3 else A.sfx_click(), at, 0.08 + 0.16 * rng.random())
    for at in (59.9, 61.6, 64.7):
        place(A.sfx_glitch(0.22), at, 0.16)
    place(A.sfx_stone_groan(1.2), 63.0, 0.42)                # the hand
    place(A.sfx_crunch(), 64.15, 0.40)
    place(A.sfx_glitch(0.4), 69.0, 0.30)
    place(A.sfx_horror_slam(), LUNGE, 0.95)
    place(A.sfx_roar(1.1), LUNGE - 0.02, 0.55)
    mix *= curve([(0, 1), (BLACK - 0.02, 1), (BLACK, 0), (END, 0)])
    return mix


def main(out):
    os.makedirs(out, exist_ok=True)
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
    mix = mix / np.abs(mix).max() * 0.86 * LEVEL + dry * 0.66 + wet[:N] * 0.16
    mix = np.tanh(mix * 1.05)
    mix = mix / np.abs(mix).max() * 0.87
    mix *= np.interp(T, [END - 1.2, END + 0.2], [1, 0])
    sf.write(os.path.join(out, "audio.flac"), mix.astype(np.float32), SR)
    sf.write(os.path.join(out, "voice.flac"), dry.astype(np.float32), SR)
    B = (("ledge", 0, WB), ("dive", WB, WC), ("well", WC, WD), ("miss", WD, WE), ("catch", WE, WF), ("climb", WF, WH), ("shut", WH, WI), ("back", WI, WJ), ("is_he", WJ, WL), ("back_line", WL, WN), ("hug", WN, WO), ("duck", WO, WP), ("we_did_it", WP, WQ), ("dock_end", WQ, WS), ("crack", WS, WU), ("null", WU, CRED), ("credits", CRED, END))
    t = {"id": "movie_finale5", "fps": 24, "length": END, "pre": -45.0, "lines": lines, "cast": {}, "impacts": [], "fx_times": {}, "assemble": {"vignette": [[0, 99, 0.45]]}, "beats": {k: [a, b] for k, a, b in B},
         "overlays": [{"type": "watermark", "text": "@GLITCHBOUND2469", "start": 0.0, "end": CRED}], "vignette_off": [[0.0, WC, 0.05], [WH, WU, 0.05]]}
    with open(os.path.join(out, "timeline.json"), "w") as f:
        json.dump(t, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
