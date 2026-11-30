"""The movie's FINALE 3/5 voices: the published takes of parts 7-9, lifted from the published mixes
(tools/rebuild_published_voices.py into movie/finale3_published/p7, p8, p9), joined into one `voices_from` folder
(movie/finale3_published: voice.flac + timeline.json).

- patch_look, steve_you (P7), null_survive (P9): as lifted.
- P8's "I never came back for you guys... sorry." carries the old bed ~10 dB under it (its sobs and music): a
  spectral gate with the bed's own profile (taken in the take's long gap before "sorry") cleans it; the take is
  split at that gap into noob_never and noob_sorry (the spiking "c" of "came" held down), so the creator's 0.6 s pause can be set (same take, same words).

    python tools/movie_finale3_voices.py
"""
import json
import os

import numpy as np
import soundfile as sf

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PUB = os.path.join(REPO, "movie", "finale3_published")
SR = 48000


def take(part, name, tail=0.0):
    v, sr = sf.read(os.path.join(PUB, part, "voice.flac"))
    assert sr == SR
    ln = next(x for x in json.load(open(os.path.join(PUB, part, "timeline.json")))["lines"] if x["name"] == name)
    return v[int(ln["start"] * SR):int((ln["end"] + tail) * SR)].copy()


def gate(x, prof, over=2.2, floor=0.04, n=1024, hop=256):
    """Spectral gate: each bin pulled down where it is not well above the bed's profile (soft, smoothed)."""
    win = np.hanning(n)
    pad = np.concatenate([np.zeros(n), x, np.zeros(n)])
    P = np.abs(np.fft.rfft(np.array([prof[i:i + n] * win for i in range(0, len(prof) - n, hop)]), axis=1)).mean(0)
    fr = np.array([pad[i:i + n] * win for i in range(0, len(pad) - n, hop)])
    S = np.fft.rfft(fr, axis=1)
    m = np.abs(S)
    g = np.clip((m - over * P) / (m + 1e-12), 0, 1)
    g = np.maximum(g, floor)
    from scipy.ndimage import uniform_filter
    g = uniform_filter(g, size=(5, 3))                          # no musical noise: smooth in time and frequency
    y = np.fft.irfft(S * g, n, axis=1) * win
    out = np.zeros(len(pad))
    wsum = np.zeros(len(pad))
    for k, i in enumerate(range(0, len(pad) - n, hop)):
        out[i:i + n] += y[k]
        wsum[i:i + n] += win ** 2
    return (out / np.maximum(wsum, 1e-6))[n:n + len(x)]


def deplosive(x, k=2.0, win=0.08):
    """A hard consonant ("c" of "came") spiking far over the word around it: its peaks held to k x the local RMS."""
    w = int(win * SR)
    e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same")) + 1e-6
    lim = k * e
    g = np.minimum(1.0, lim / (np.abs(x) + 1e-9))
    g = np.convolve(g, np.hanning(97) / np.hanning(97).sum(), "same")       # ~2 ms smoothing: no new click
    return x * g


def edges(x, f=0.006):
    k = int(f * SR)
    x[:k] *= np.linspace(0, 1, k)
    x[-k:] *= np.linspace(1, 0, k)
    return x


def main():
    nb = take("p8", "noob_sorry", tail=0.1)
    env = np.array([np.sqrt(np.mean(nb[i:i + 480] ** 2)) for i in range(0, len(nb) - 480, 480)])
    db = 20 * np.log10(env + 1e-9)
    # the long gap before "sorry": the last stretch of >0.8 s with no syllable above -20 dB
    loud = db > -20
    idx = np.flatnonzero(loud)
    gaps = [(a, b) for a, b in zip(idx[:-1], idx[1:]) if b - a > 80]
    g0, g1 = max(gaps, key=lambda ab: ab[1] - ab[0])
    print(f"noob gap {g0 * 0.01:.2f}-{g1 * 0.01:.2f} s into the take")
    prof = nb[int((g0 * 0.01 + 0.25) * SR):int((g1 * 0.01 - 0.2) * SR)]
    clean = gate(nb, prof)
    a_never = deplosive(clean[:int((g0 * 0.01 + 0.3) * SR)])
    a_sorry = clean[int((g1 * 0.01 - 0.12) * SR):]
    # trim the sorry's tail where it falls into the floor
    e2 = np.array([np.sqrt(np.mean(a_sorry[i:i + 480] ** 2)) for i in range(0, len(a_sorry) - 480, 480)])
    last = np.flatnonzero(20 * np.log10(e2 + 1e-9) > -38)
    a_sorry = a_sorry[:min(len(a_sorry), int((last[-1] + 12) * 480))]
    takes = [("patch", "patch_look", "No. Look at what he is made of.", take("p7", "patch_look")),
             ("steve", "steve_you", "Noob... that IS you! Every time you respawned...", take("p7", "steve_you")),
             ("noob", "noob_never", "I never came back for you guys...", a_never),
             ("noob", "noob_sorry", "...Sorry.", a_sorry),
             ("null", "null_survive", "You weren't supposed to survive.", take("p9", "null_survive"))]
    gap = int(0.5 * SR)
    v = np.zeros(gap)
    lines = []
    for who, name, text, a in takes:
        a = edges(np.asarray(a, np.float64))
        st = len(v) / SR
        v = np.concatenate([v, a, np.zeros(gap)])
        lines.append({"name": name, "who": who, "text": text, "start": round(st, 6), "end": round(st + len(a) / SR, 6)})
        print(f"  {name:13s} {len(a) / SR:5.2f} s")
    sf.write(os.path.join(PUB, "voice.flac"), v.astype(np.float32), SR)
    json.dump({"id": "finale3_published", "fps": 24, "length": round(len(v) / SR, 3), "lines": lines,
               "note": "P7+P8+P9 voices lifted from the published mixes (runs 43191695297, 43191735988, 43343168704), "
                       "joined as a voices_from folder; the Noob's take spectrally gated (the old bed out) and split "
                       "at its gap before 'sorry' (noob_never / noob_sorry)"},
              open(os.path.join(PUB, "timeline.json"), "w"), indent=1)
    print("wrote", PUB)


if __name__ == "__main__":
    main()
