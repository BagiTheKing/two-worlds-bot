"""The movie's FINALE 5/5 voices: the published takes of parts 13-14 (runs 43320185475, 43320198493), joined into one
`voices_from` folder (movie/finale5_published: voice.flac + timeline.json).

- tools/rebuild_published_voices.py lifted every line from the published mixes into movie/finale5_published/p13 and
  p14 (P13's decoded mix trimmed by 14 samples first: the lag the cross-correlation found; P14: 0).
- The seven P14 lines of the Noob, Steve and Patch: the raw takes P14 used (assets/clips/ep10/p14_*.wav, no bed at
  all), at the lifted line's level (fitted on the lift).
- patch_allow (P13): lifted, the old bed's leak spectrally gated out. Patch's machine voice goes on in the episode
  (`fx: patch`), as in 2/5-3/5 (P13 published him without it).
- null_end (P14): lifted (its distortion kept), gated, and split at its two pauses (3.80 s, 5.97 s into the lift) into null_fix ("All I wanted
  was to fix this world."), null_back ("I'll be back.") and null_finish ("And next time, I'll finish it."), so the
  creator's slow push-in can breathe between them (same take, same words).

    python tools/movie_finale5_voices.py
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "tools"))
from movie_finale3_voices import gate, edges          # noqa: E402

PUB = os.path.join(REPO, "movie", "finale5_published")
SR = 48000


def lifted(part):
    v, sr = sf.read(os.path.join(PUB, part, "voice.flac"))
    assert sr == SR
    tl = json.load(open(os.path.join(PUB, part, "timeline.json")))
    return v if v.ndim == 1 else v.mean(1), {x["name"]: x for x in tl["lines"]}


def cut(v, a, b):
    return v[int(a * SR):int(b * SR)].copy()


def env_db(x, hop=480):
    e = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, max(1, len(x) - hop), hop)])
    return 20 * np.log10(e + 1e-9)


def trim(x, floor_db=-42, keep=0.08):
    db = env_db(x)
    loud = np.flatnonzero(db > floor_db)
    if not len(loud):
        return x
    a = max(0, int(loud[0] * 480 - keep * SR))
    b = min(len(x), int((loud[-1] + 1) * 480 + keep * SR))
    return x[a:b]


def raw_at_level(name, lift):
    raw, sr = sf.read(os.path.join(REPO, "assets", "clips", "ep10", f"p14_{name}.wav"))
    assert sr == SR
    raw = raw if raw.ndim == 1 else raw.mean(1)
    n = min(len(raw), len(lift))
    # the lift may sit a few ms off the raw file's start: find the offset first
    best = (0, -1.0)
    for off in range(0, min(4800, len(lift) - n + 1) if len(lift) > n else 1, 24):
        c = float(np.corrcoef(lift[off:off + n], raw[:n])[0, 1])
        if c > best[1]:
            best = (off, c)
    off = best[0]
    k = float(np.dot(lift[off:off + n], raw[:n]) / np.dot(raw[:n], raw[:n]))
    if best[1] < 0.95:                               # (the published VO had its own colour on it: match loudness)
        k = float(np.sqrt(np.mean(lift ** 2)) / np.sqrt(np.mean(raw ** 2)))
    print(f"  {name:14s} raw vs lifted corr {best[1]:.3f}, gain {k:.3f}")
    return raw * k


# hard edges in the raw takes (a TTS splice): (seconds into the raw take, "in" | "blip"); softened over a few ms
DECLICK = {"patch_did": [(0.800, "blip"), (0.870, "in")]}     # the reviewer's click at 31.48 ("...guys")


def declick(x, marks):
    x = x.copy()
    for at, kind in marks:
        i = int(at * SR)
        if kind == "in":                             # a 12 ms raised-cosine onset instead of a step (the "g")
            n = int(0.012 * SR)
            x[i:i + n] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n))
        else:                                        # a 6 ms tick: down 20 dB under a raised-cosine dip
            n = int(0.008 * SR)
            w = 1 - 0.9 * (0.5 - 0.5 * np.cos(np.linspace(0, 2 * np.pi, n)))
            x[i - n // 4:i - n // 4 + n] *= w
    return x


def main():
    v13, L13 = lifted("p13")
    v14, L14 = lifted("p14")
    takes = []
    # Patch's "I will not allow this." (P13): gated with the voice-free stretch before it
    ln = L13["patch_allow"]
    prof = cut(v13, 0.05, ln["start"] - 0.1)
    takes.append(("patch", "patch_allow", "I will not allow this.", trim(gate(cut(v13, ln["start"], ln["end"]), prof))))
    texts = {"noob_back": ("noob", "...So. I'm back?"), "steve_jumped": ("steve", "You jumped off a cliff."),
             "noob_bridge": ("noob", "...Technically, a bridge."), "noob_duck": ("noob", "MY DUCK!"),
             "patch_did": ("patch", "We did it, guys."),
             "steve_null": ("steve", "What do you think happens to Null... in the void?"),
             "noob_void": ("noob", "What do you think happens to anyone in the void?")}
    for name, (who, text) in texts.items():
        ln = L14[name]
        lift = cut(v14, ln["start"], ln["end"])
        x = raw_at_level(name, lift)
        if name in DECLICK:
            x = declick(x, DECLICK[name])
        takes.append((who, name, text, trim(x)))
    # Null: lifted, gated (the void's bed before it), split at its two pauses
    ln = L14["null_end"]
    prof = cut(v14, ln["start"] - 1.2, ln["start"] - 0.05)
    x = gate(cut(v14, ln["start"], ln["end"]), prof)
    # its pauses (the envelope's dips, measured on the lift: the take is one breath, its reverb fills the gaps)
    c0, c1 = int(3.80 * SR), int(5.97 * SR)
    pieces = [x[:c0], x[c0:c1], x[c1:]]
    for (name, text), p in zip((("null_fix", "All I wanted was to fix this world."), ("null_back", "I'll be back."),
                                ("null_finish", "And next time, I'll finish it.")), pieces):
        takes.append(("null", name, text, trim(p, floor_db=-40, keep=0.12)))
    gap = int(0.5 * SR)
    v = np.zeros(gap)
    lines = []
    for who, name, text, a in takes:
        a = edges(np.asarray(a, np.float64))
        st = len(v) / SR
        v = np.concatenate([v, a, np.zeros(gap)])
        lines.append({"name": name, "who": who, "text": text, "start": round(st, 6), "end": round(st + len(a) / SR, 6)})
        print(f"  {name:14s} {len(a) / SR:5.2f} s  {20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9):6.1f} dB")
    sf.write(os.path.join(PUB, "voice.flac"), v.astype(np.float32), SR)
    json.dump({"id": "finale5_published", "fps": 24, "length": round(len(v) / SR, 3), "lines": lines,
               "note": "P13+P14 voices (runs 43320185475, 43320198493): P14's Noob/Steve/Patch lines the raw takes "
                       "(assets/clips/ep10/p14_*.wav) at the lifted level; Patch's P13 line and Null's line lifted "
                       "from the published mixes and spectrally gated; Null's take split at its two pauses"},
              open(os.path.join(PUB, "timeline.json"), "w"), indent=1)
    print("wrote", PUB)


if __name__ == "__main__":
    main()
