"""The movie's FINALE 4/5 voices: the published takes of parts 10-12, lifted from the published mixes
(tools/rebuild_published_voices.py into movie/finale4_published/p10, p11, p12; P12's decoded mix padded by 13 samples
first, the lag the cross-correlation found), joined into one `voices_from` folder (movie/finale4_published:
voice.flac + timeline.json).

- noob_player: the raw take P10 used (assets/clips/ep10/p10_noob_player.wav, no bed at all), at the lifted line's
  level, split at its own pause into noob_remember ("Steve, remember...") and noob_player ("...I am a Roblox
  player."), so the creator's 0.4 s pause can be set (same take, same words).
- steve_dont (P10), noob_normal (P12): lifted, the old bed's leak spectrally gated out (its profile from the lift's
  own voice-free stretch beside the line).
- steve_noob (P11): the published "NOOB!" was the take slowed like tape (resampled to 1/0.55 of its length, the
  "robotic warble" the creator heard); it is resampled back to full speed (the same take, its own pitch and pace),
  then gated. Its canyon reverb is put on in the episode (`hall`), not here.

    python tools/movie_finale4_voices.py
"""
import json
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "tools"))
from movie_finale3_voices import gate, deplosive, edges          # noqa: E402

PUB = os.path.join(REPO, "movie", "finale4_published")
SR = 48000


def lifted(part):
    v, sr = sf.read(os.path.join(PUB, part, "voice.flac"))
    assert sr == SR
    tl = json.load(open(os.path.join(PUB, part, "timeline.json")))
    return v if v.ndim == 1 else v.mean(1), {x["name"]: x for x in tl["lines"]}


def cut(v, a, b):
    return v[int(a * SR):int(b * SR)].copy()


def trim_tail(x, floor_db=-40, keep=0.08):
    e = np.array([np.sqrt(np.mean(x[i:i + 480] ** 2)) for i in range(0, len(x) - 480, 480)])
    loud = np.flatnonzero(20 * np.log10(e + 1e-9) > floor_db)
    return x[:min(len(x), int((loud[-1] + 1) * 480 + keep * SR))] if len(loud) else x


def rms(x):
    return float(np.sqrt(np.mean(x ** 2)))


def main():
    v10, L10 = lifted("p10")
    v11, L11 = lifted("p11")
    v12, L12 = lifted("p12")

    # the Noob's "Steve, remember... I am a Roblox player.": the raw take, at the lifted line's level
    raw, sr = sf.read(os.path.join(REPO, "assets", "clips", "ep10", "p10_noob_player.wav"))
    assert sr == SR
    ln = L10["noob_player"]
    lift = cut(v10, ln["start"], ln["end"])
    n = min(len(raw), len(lift))
    k = float(np.dot(lift[:n], raw[:n]) / np.dot(raw[:n], raw[:n]))
    corr = float(np.corrcoef(lift[:n], raw[:n])[0, 1])
    print(f"noob_player: raw vs lifted corr {corr:.3f}, gain {k:.3f}")
    raw = raw * k
    env = np.array([np.sqrt(np.mean(raw[i:i + 480] ** 2)) for i in range(0, len(raw) - 480, 480)])
    db = 20 * np.log10(env + 1e-9)
    loud = np.flatnonzero(db > db.max() - 30)
    gaps = [(a, b) for a, b in zip(loud[:-1], loud[1:]) if b - a > 15]
    # the take: "Steve," 0.17-0.50 | "remember..." 0.91-1.30 | "I am a Roblox player." 1.53-3.1: the second pause
    g0, g1 = gaps[1]                                          # the pause after "remember..."
    print(f"  its pause {g0 * 0.01:.2f}-{g1 * 0.01:.2f} s into the take")
    a_remember = raw[:int((g0 * 0.01 + 0.14) * SR)]
    a_player = raw[int((g1 * 0.01 - 0.05) * SR):]

    # Steve's "DON'T- We can find another way!" (P10): gated with the leak after it (10.2-10.9)
    ln = L10["steve_dont"]
    prof = cut(v10, ln["end"] + 0.05, min(len(v10) / SR, ln["end"] + 0.7))
    a_dont = trim_tail(deplosive(gate(cut(v10, ln["start"], ln["end"] - 0.01), prof), k=3.0))   # (no chase music after it)

    # "NOOB!" (P11): back to full speed (the slowed take was linearly resampled to 1/0.55 of its length)
    ln = L11["steve_noob"]
    prof = cut(v11, 0.3, ln["start"] - 0.1)
    slow = gate(cut(v11, ln["start"], len(v11) / SR), prof)
    fast = resample_poly(slow, 11, 20)
    a_noob = trim_tail(fast, floor_db=-42)

    # "Now I can bring everything back to normal." (P12): gated with the leak before it
    ln = L12["noob_normal"]
    prof = cut(v12, 0.4, ln["start"] - 0.1)
    a_normal = trim_tail(gate(cut(v12, ln["start"], ln["end"]), prof))     # ends at the word: P12's charge/chime after it

    takes = [("noob", "noob_remember", "Steve, remember...", a_remember),
             ("noob", "noob_player", "...I am a Roblox player.", a_player),
             ("steve", "steve_dont", "DON'T— We can find another way!", a_dont),
             ("steve", "steve_noob", "NOOB!", a_noob),
             ("noob", "noob_normal", "Now I can bring everything back to normal.", a_normal)]
    gap = int(0.5 * SR)
    v = np.zeros(gap)
    lines = []
    for who, name, text, a in takes:
        a = edges(np.asarray(a, np.float64))
        st = len(v) / SR
        v = np.concatenate([v, a, np.zeros(gap)])
        lines.append({"name": name, "who": who, "text": text, "start": round(st, 6), "end": round(st + len(a) / SR, 6)})
        print(f"  {name:14s} {len(a) / SR:5.2f} s  {20 * np.log10(rms(a) + 1e-9):6.1f} dB")
    sf.write(os.path.join(PUB, "voice.flac"), v.astype(np.float32), SR)
    json.dump({"id": "finale4_published", "fps": 24, "length": round(len(v) / SR, 3), "lines": lines,
               "note": "P10+P11+P12 voices (runs 43320141153, 43320155662, 43320170172): the Noob's P10 take raw "
                       "(assets/clips/ep10/p10_noob_player.wav) split at its pause; Steve's two lines and the Noob's "
                       "P12 line lifted from the published mixes and spectrally gated; 'NOOB!' resampled back to "
                       "full speed (the published slow motion undone)"},
              open(os.path.join(PUB, "timeline.json"), "w"), indent=1)
    print("wrote", PUB)


if __name__ == "__main__":
    main()
