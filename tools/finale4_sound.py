"""Finale 4/5's sound, whole: 2.5 s of opening (Null bursts, deep in the void), then the leap's approved mix (movie/leap) untouched to 20.3 s, then the rest of the chapter (src/lookdev/leap_light.py):
his line in the fall, the block going into him, the hush, the light, the world coming back, the dock, and the void still open.
    python tools/finale4_sound.py movie/leap movie/finale4_redo"""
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
rng = np.random.default_rng(12)
# as in src/lookdev/leap_light.py
J, K, L, M_, W, O, P, END = 20.95, 25.35, 28.0, 30.6, 32.2, 38.6, 41.6, 45.0
IN0, IN1, BURST, DOCK, DOWN = K + 0.55, K + 1.75, L + 0.45, O + 1.35, O + 1.75
SAY = {"noob_normal": 21.75}
PRE, BLOW = 2.5, -1.62                                       # the opening is before 0
IN_A, IN_B = 20.3, 20.95                                     # the join with the leap's mix
N = int((END + 0.4) * SR)
T = np.arange(N) / SR


def curve(ks):
    return np.interp(T, [k for k, _ in ks], [v for _, v in ks])


def noise(lo, hi):
    return A.norm(A.band(rng.standard_normal(N), lo, hi))


def score():
    """The piano of his line again over a warm held chord; nothing at all once the block is in him; then D major, for the first time in the
    finale: horns, high strings, a choir, the harp, as the world comes back; and it goes out from under them as Steve looks down."""
    D = M.D
    out = np.zeros(N + 6 * SR)
    put = lambda c, at, g: M.place(out, c, at, g)
    put(M.strings([D - 28, D - 16, D - 9, D - 4], 2.7, bright=0.3, attack=0.9), 20.2, 0.36)
    put(M.strings([D - 24, D - 12, D - 7, D - 3], 2.4, bright=0.3, attack=0.7), 22.7, 0.36)
    put(M.choir([D - 4, D, D + 5], 4.4), 20.9, 0.10)
    for m, a, v in ((D + 12, 21.15, .40), (D + 7, 22.55, .38), (D + 10, 23.05, .36), (D + 14, 24.05, .40), (D + 12, 24.85, .42)):
        put(M.piano(m, 2.6, v), a, 0.75)
    at, i = K, 0                                             # pressing it in: the cellos climb with it
    while at < IN1 - 0.05:
        k = (at - K) / (IN1 - K)
        put(M.strings([D - 24 + int(7 * k), D - 12 + int(7 * k)], 0.2, bright=0.4 + 0.3 * k, attack=0.02, vib=0.002), at, 0.30 + 0.5 * k)
        at += 0.17
        i += 1
    # the light
    for m, g in ((D - 24, 1.0), (D - 12, .7)):
        put(M.timpani(m, 1.0), BURST, 0.9 * g)
    put(M.brass([D - 24, D - 12, D - 5, D, D + 4], W - BURST + 0.3, bright=0.8, attack=0.05), BURST, 0.50)
    put(M.strings([D - 12, D, D + 7, D + 12, D + 16], W - BURST + 0.4, bright=0.8, attack=0.12), BURST, 0.52)
    put(M.choir([D, D + 4, D + 7, D + 12], W - BURST + 0.5), BURST, 0.46)
    cy = M.lowpass(M.cymbal_swell(1.7), 8000)
    put(cy, W - 1.55, 0.42)
    for k in range(6):
        put(M.timpani(D - 24, 0.45 + 0.09 * k), M_ + 0.55 + 0.18 * k, 0.6)
    # the world comes back: G, A, D: the horns' call of the leap, in the major
    for ch, a, d in (([D - 19, D - 12, D - 7, D, D + 4], W, 1.75), ([D - 17, D - 10, D - 5, D + 2, D + 7], W + 1.65, 1.75), ([D - 24, D - 12, D - 5, D + 4, D + 12], W + 3.3, 3.4)):
        put(M.strings(ch, d, bright=0.65, attack=0.12), a, 0.50)
        put(M.choir([c for c in ch if c >= D - 7], d + 0.2), a, 0.24)
        put(M.timpani(ch[0], 0.8), a, 0.6)
    for m, a, d in ((D - 5, .10, .42), (D, .50, .40), (D + 4, .90, .85), (D + 7, 1.70, .45), (D + 9, 2.12, .45), (D + 7, 2.52, .85), (D + 12, 3.32, 1.9)):
        put(M.brass([m - 12, m], d + 0.12, bright=0.75, attack=0.05), W + a, 0.42)
    for i in range(26):                                      # a harp running through it
        sc = [0, 4, 7, 12, 16, 19, 24, 19, 16, 12, 7, 4]
        root = D - 7 if i < 7 else D - 5 if i < 13 else D
        put(M.pluck(root + sc[i % 12], 0.5), W + 0.05 + 0.25 * i, 0.10)
    put(M.chimes(4.0, 3, 1.3), W + 3.2, 0.20)
    put(M.strings([D, D + 7, D + 16], 1.9, bright=0.35, attack=0.3), O - 0.15, 0.26)
    put(M.piano(D + 16, 2.4, 0.4), O + 0.45, 0.7)
    put(M.piano(D + 12, 2.4, 0.4), O + 1.05, 0.7)
    # he looks down
    put(M.timpani(D - 24, 0.75), DOWN + 0.12, 0.7)
    put(M.strings([D - 24, D - 17, D - 12, D - 9], P - DOWN + 1.6, bright=0.35, attack=0.4), DOWN + 0.1, 0.46)
    put(M.timpani(D - 28, 0.9), P, 0.8)
    put(M.strings([D - 28, D - 16, D - 13, D - 9, D - 4], END - P + 0.4, bright=0.5, attack=0.9), P, 0.62)
    put(M.choir([D - 9, D - 4, D - 1], END - P + 0.4), P + 0.2, 0.34)
    for m, a, v in ((D + 3, .55, .45), (D, 1.35, .42), (D - 1, 2.25, .42)):
        put(M.piano(m, 3.0, v), P + a, 0.75)
    out = M.reverb(out, 2.4, 0.3, 5)[:N]
    return out / np.abs(out).max()


def bed():
    mix = np.zeros(N)
    place = lambda c, at, g: A.place(mix, c, at, g)
    # the air he falls through; held breath; the wave; a morning; the void
    mix += 0.30 * noise(160, 1300) * curve([(20.2, .7), (J, .45), (21.5, .20), (24.8, .20), (K, .30), (IN0, .35), (IN1 - .05, .45), (IN1 + .12, .03), (L, .02), (BURST - .02, .08), (BURST + .05, .9), (BURST + .8, .55), (M_, .45), (31.4, .8), (W - .05, 1.1), (W + .4, .35), (W + 2, .12), (O, .05), (DOWN, .05), (P, .30), (P + 1.5, .45), (END, .6)])
    mix += 0.34 * noise(32, 120) * curve([(20.2, .8), (J, .4), (24.8, .3), (IN0, .5), (IN1 - .05, .9), (IN1 + .1, .04), (BURST - .02, .06), (BURST + .03, 1.2), (BURST + 1, .7), (M_, .6), (W - .05, 1.0), (W + .8, .35), (O - .3, .05), (DOWN + .1, .06), (P, .7), (END, 1.0)])
    # the block's warm hum: with him, then up and into him
    f = curve([(20, 100), (J, 110), (K, 125), (IN0, 140), (IN1, 420), (END, 420)])
    ph = 2 * np.pi * np.cumsum(f) / SR
    hum = np.sin(ph) + 0.5 * np.sin(2 * ph + 0.4) + 0.28 * np.sin(3.01 * ph) + 0.12 * np.sin(5.02 * ph)
    mix += 0.080 * hum * (1 + 0.30 * np.sin(2 * np.pi * 13 * T)) * curve([(20.4, 0), (J, .5), (21.6, .22), (24.7, .22), (K, .5), (IN0, .8), (IN1 - .04, 1.2), (IN1 + .02, 0), (END, 0)])
    place(A.sfx_thump(52, 0.6, 0.35), IN1, 0.85)             # it is in him
    for at, g in ((IN1 + 0.42, .55), (IN1 + 0.70, .40), (IN1 + 1.12, .65)):      # his heart, alone
        place(A.sfx_heart(), at, g)
    x = np.arange(int(0.42 * SR)) / SR                       # drawn in
    place(A.norm(A.band(rng.standard_normal(len(x)), 700, 7000)) * (x / 0.42) ** 2.6, BURST - 0.42, 0.42)
    place(A.sfx_sub_drop(1.8), BURST, 0.75)                  # out of him
    place(A.sfx_harp_swell(3.2, 0.5), BURST - 0.05, 0.42)
    place(A.sfx_flash(0.9), BURST, 0.55)
    place(A.sfx_whoosh(1.4), BURST + 0.05, 0.7)
    place(A.sfx_gust(2.0), M_ + 0.1, 0.55)                   # up over the edge, at Steve
    place(A.sfx_whoosh(1.5), W - 0.9, 0.6)
    for i in range(70):                                      # block on block, further and further out
        k = (i + rng.random()) / 70
        place(A.sfx_place() if i % 4 else A.sfx_pop(), W + 0.35 + 5.4 * k ** 1.15, (0.34 - 0.24 * k) * (0.6 + 0.4 * rng.random()))
    for at, g in ((34.9, .10), (36.3, .13), (37.4, .12), (38.75, .20), (39.55, .16)):
        place(A.sfx_bird(), at, g)
    place(A.sfx_whoosh(0.9), O - 0.05, 0.35)
    for i in range(22):                                      # the dock flies back together
        k = (i + rng.random()) / 22
        place(A.sfx_punch_wood() if i % 3 else A.sfx_place(), O + 0.25 + 1.1 * k ** 0.7, 0.16 + 0.26 * k)
    place(A.sfx_clunk(), DOCK - 0.02, 0.6)
    place(A.sfx_step(), DOWN + 0.10, 0.5)                    # one step nearer the edge
    y = np.arange(int((END + 0.4 - P) * SR)) / SR            # the void, under them
    lo = np.sin(2 * np.pi * np.cumsum(46 + 3 * np.sin(2 * np.pi * 0.5 * y)) / SR) * np.interp(y, [0, 0.6, y[-1]], [0, 1, 1])
    place(lo, P, 0.20)
    place(A.sfx_plunge(3.0) * np.interp(np.arange(len(A.sfx_plunge(3.0))) / SR, [0, .5, 1.8, 3.0], [0, .8, .6, 0]), P + 0.1, 0.40)
    return mix


def opening():
    """Out of the silence 3/5 ends on: a tremor, the burst, and the pieces coming up past us. Starts at -PRE, rings 1.2 s into the leap."""
    n = int((PRE + 1.2) * SR)
    t = np.arange(n) / SR - PRE
    c = lambda ks: np.interp(t, [k for k, _ in ks], [v for _, v in ks])
    nz = lambda lo, hi: A.norm(A.band(rng.standard_normal(n), lo, hi))
    at = lambda x: x + PRE
    m = np.zeros(n)
    m += 0.55 * nz(28, 95) * c([(-2.5, .16), (-2.1, .24), (BLOW - .05, .55), (BLOW, 1.1), (-1.0, .7), (0, .35), (1.1, 0)])
    m += 0.30 * nz(200, 2200) * c([(-2.5, .035), (BLOW, .06), (BLOW + .1, .5), (-.9, .55), (-.24, 1.0), (0, .8), (.5, .2), (1.0, 0)])
    A.place(m, A.sfx_sub_drop(1.6), at(BLOW), 0.85)
    A.place(m, A.sfx_shatter(), at(BLOW + 0.05), 0.40)
    A.place(m, A.sfx_thump(44, 1.0, 0.6), at(BLOW), 0.95)
    for i in range(16):
        A.place(m, A.sfx_whoosh(0.3 + 0.25 * rng.random()), at(-1.1 + 1.15 * (i + rng.random()) / 16), 0.10 + 0.20 * rng.random())
    A.place(m, A.sfx_whoosh(0.7), at(-0.52), 0.55)           # the block, close by
    f = c([(-2.5, 80), (-1.4, 95), (-.24, 190), (.1, 110), (1, 105)])
    ph = 2 * np.pi * np.cumsum(f) / SR
    m += 0.10 * (np.sin(ph) + 0.5 * np.sin(2 * ph + .4) + 0.28 * np.sin(3.01 * ph)) * c([(-1.5, 0), (-.45, 1.0), (0, .4), (.6, 0)])
    mu = np.zeros(n + 5 * SR)
    M.place(mu, M.timpani(M.D - 24, 1.0), at(BLOW), 0.8)
    M.place(mu, M.strings([M.D - 24, M.D - 12, M.D - 9], 2.0, bright=0.5, attack=1.2), at(BLOW), 0.55)
    M.place(mu, M.brass([M.D - 24, M.D - 12], 1.6, bright=0.6, attack=0.9), at(BLOW), 0.35)
    mu = M.reverb(mu, 2.0, 0.3, 5)[:n]
    m = np.tanh((m * 0.8 + 0.55 * mu / np.abs(mu).max()) * 1.1)
    return m / np.abs(m).max() * 0.80 * c([(-2.5, .35), (-2.2, 1), (.0, 1), (1.15, 0)])


def main(leap, out):
    os.makedirs(out, exist_ok=True)
    a, sr = sf.read(os.path.join(leap, "audio.flac"))
    vo, _ = sf.read(os.path.join(leap, "voice.flac"))
    assert sr == SR
    with open(os.path.join(leap, "timeline.json")) as f:
        tl = json.load(f)
    src = os.path.join(ROOT, "movie", "finale4")
    x, _ = sf.read(os.path.join(src, "voice.flac"))
    x = x if x.ndim == 1 else x.mean(1)
    with open(os.path.join(src, "timeline.json")) as f:
        q = next(z for z in json.load(f)["lines"] if z["name"] == "noob_normal")
    seg = x[int(q["start"] * SR):int((q["end"] + 0.10) * SR)].copy()
    e = int(0.012 * SR)
    seg[:e] *= np.linspace(0, 1, e)
    e = int(0.13 * SR)                                       # (the end of the last word rings out)
    seg[-e:] *= np.linspace(1, 0, e) ** 0.7
    dry, wet = np.zeros(N), np.zeros(N + 5 * SR)
    at = SAY["noob_normal"]
    A.place(dry, seg, at, 1.0)
    M.place(wet, M.reverb(np.concatenate([seg, np.zeros(3 * SR)]), 2.2, 0.5, 9), at, 1.0)
    mix = bed() * 0.72 + 0.66 * score()
    mix = np.tanh(mix * 1.1)
    s = np.interp(T, [21.0, 21.7, 24.75, 25.6], [0, 1, 1, 0])     # held low under all of his line
    mix *= 1 - 0.30 * s * s * (3 - 2 * s)
    mix = mix / np.abs(mix).max() * 0.86 + dry * 0.62 + wet[:N] * 0.16
    mix = np.tanh(mix * 1.05)
    mix = mix / np.abs(mix).max() * 0.87
    k = np.interp(T, [IN_A, IN_B], [0, 1])
    full = np.zeros(N)
    n = min(len(a), N)
    full[:n] = a[:n] * np.cos(k[:n] * np.pi / 2)             # (its own fade begins at 20.45)
    full += mix * np.sin(k * np.pi / 2)
    full *= np.interp(T, [END, END + 0.35], [1, 0])
    p = int(PRE * SR)
    op = opening()
    whole = np.zeros(N + p)
    whole[p:] = full
    whole[:len(op)] += op
    over = np.abs(whole[:p + SR]).max()
    if over > 0.98:                                          # (they overlap for a second)
        whole[:p + 2 * SR] = np.tanh(whole[:p + 2 * SR])
    full = whole
    voice = np.zeros(N + p)
    n = min(len(vo), N)
    voice[p:p + n] = vo[:n]
    voice[p:] += dry
    sf.write(os.path.join(out, "audio.flac"), full.astype(np.float32), SR)
    sf.write(os.path.join(out, "voice.flac"), voice.astype(np.float32), SR)
    tl["id"], tl["length"], tl["pre"] = "movie_finale4", END + PRE, PRE
    tl["lines"].append({**q, "start": at, "end": round(at + q["end"] - q["start"], 3), "caption": False})
    tl["overlays"] = [{"type": "watermark", "text": "@GLITCHBOUND2469", "start": 0.0, "end": END + 0.4}]
    tl["vignette_off"] = [[W, P - 0.05, 0.05]]
    tl["beats"].update(dict(zip(("noob_normal", "into_him", "light", "edge", "world_back", "morning", "void_open"), zip((J, K, L, M_, W, O, P), (K, L, M_, W, O, P, END)))))
    for ln in tl["lines"]:                                   # the film's own clock starts with the opening
        ln["start"], ln["end"] = round(ln["start"] + PRE, 3), round(ln["end"] + PRE, 3)
    tl["beats"] = {"opening": [0.0, PRE], **{k: [a + PRE, b + PRE] for k, (a, b) in tl["beats"].items()}}
    tl["vignette_off"] = [[a + PRE, b + PRE, c] for a, b, c in tl["vignette_off"]]
    tl["overlays"][0]["end"] += PRE
    with open(os.path.join(out, "timeline.json"), "w") as f:
        json.dump(tl, f, indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:3])
