"""The movie's Episode 0 v8 sound, built locally: episodes/movie_ep00_v8.json on the published takes
(movie/ep00_published; no new line, so nothing goes to the speech service).

The screams take is cut where the picture hard-cuts to black (the blueprint: "Hard cut to pure black at peak scream ->
... slam into total black silence"): the take runs from `screams` to `black`, so it is cut at that length (8 ms fade)
in a working copy of the voices folder.

    python tools/movie_ep00_v8_local_sound.py <out_dir>
"""
import json
import os
import shutil
import sys

import numpy as np
import soundfile as sf

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "src"))
SR = 48000
EP = os.path.join(REPO, "episodes", "movie_ep00_v8.json")


def scream_room(ep):
    """Seconds from the screams line to the black beat, from the episode's own events (slots and beat lengths)."""
    evs = ep["events"]
    i = next(k for k, e in enumerate(evs) if e.get("name") == "screams")
    room = evs[i]["slot"]
    for e in evs[i + 1:]:
        if e.get("beat") == "black":
            return room
        room += e.get("dur", 0.0) if "beat" in e else e["slot"]
    raise ValueError("no black beat after the screams")


def _gate_air(x, p0, p1, f0=2000.0, over=2.5, floor_db=-24.0):
    """Above f0, every STFT bin under `over` x its level in the pause [p0, p1] s is lowered by floor_db (the mask
    smoothed over 3 frames); below f0 nothing changes."""
    from scipy.signal import stft, istft
    mono = x.ndim == 1
    chans = [x] if mono else [x[:, c] for c in range(x.shape[1])]
    out = []
    for c in chans:
        f, tt, Z = stft(c, SR, nperseg=1024, noverlap=768)
        mag = np.abs(Z)
        pa = (tt >= p0) & (tt <= p1)
        ref = np.median(mag[:, pa], axis=1, keepdims=True) if pa.any() else np.zeros((len(f), 1))
        keep = (mag > over * ref).astype(float)
        k3 = np.copy(keep)
        k3[:, 1:-1] = np.maximum(keep[:, :-2], np.maximum(keep[:, 1:-1], keep[:, 2:]))
        g = np.where(k3 > 0, 1.0, 10 ** (floor_db / 20))
        g[f < f0] = 1.0
        _, y = istft(Z * g, SR, nperseg=1024, noverlap=768)
        y = y[:len(c)]
        if len(y) < len(c):
            y = np.pad(y, (0, len(c) - len(y)))
        out.append(y)
    return out[0] if mono else np.stack(out, axis=1)


def main(out):
    ep = json.load(open(EP))
    src = os.path.join(REPO, "movie", "ep00_published")
    work = os.path.join(out, "voices")
    os.makedirs(work, exist_ok=True)
    tl = json.load(open(os.path.join(src, "timeline.json")))
    v, sr = sf.read(os.path.join(src, "voice.flac"))
    assert sr == SR
    ln = next(x for x in tl["lines"] if x["name"] == "screams")
    a, b = int(round(ln["start"] * SR)), int(round(ln["end"] * SR))
    keep = int(scream_room(ep) * SR)
    if b - a > keep:
        f = int(0.008 * SR)
        v[a + keep - f:a + keep] *= np.linspace(1, 0, f)
        v[a + keep:b] = 0.0
        ln["end"] = round(ln["start"] + keep / SR, 6)
        print(f"screams cut at {keep / SR:.3f} s (the black)")
    # the Null take starts mid-syllable, loud: the placer takes the median of a take's first 24 ms as its offset and
    # removes it from the whole take (a -0.052 offset, i.e. +0.054 DC under the whole line and its reverb tail).
    # Read it with 40 ms of the folder's silence in front (the takes sit half a second apart), so that median is 0.
    nl = next(x for x in tl["lines"] if x["name"] == "null_1")
    nl["start"] = round(nl["start"] - 0.04, 6)
    # the take of "...reality just stopped." carries four 5 kHz ticks 0.3 s after the word (3.26-3.36 s in; the word
    # has died to -80 dB by 3.24): v6's crackle hid them, the flat mix bared them right after the freeze glitch.
    # The take ends at 3.22 s (10 ms fade).
    l5 = next(x for x in tl["lines"] if x["name"] == "vo_5")
    a5, b5 = int(round(l5["start"] * SR)), int(round(l5["end"] * SR))
    c5, f = a5 + int(3.22 * SR), int(0.010 * SR)
    v[c5 - f:c5] *= np.linspace(1, 0, f)[:, None] if v.ndim > 1 else np.linspace(1, 0, f)
    v[c5:b5] = 0.0
    # v8 r5: "What... is that?" was lifted from the published mix with that mix's sub still in it (a 36-38 Hz rumble,
    # -27 dB, as loud as the drone, loudest in the pause between "What..." and "is that?"). It played only while the
    # take played, so when Steve finished, it stopped and Null's music seemed to change into another one (the
    # creator: "exactly after Steve finished his sentence"). A steep high-pass under his voice (8th order at 70 Hz:
    # -30 dB at 37 Hz; his voice sits above 80 Hz) removes it.
    from scipy.signal import butter, sosfiltfilt
    lw = next(x for x in tl["lines"] if x["name"] == "steve_what")
    aw, bw = int(round(lw["start"] * SR)), int(round(lw["end"] * SR))
    hp = butter(4, 70.0, btype="highpass", fs=SR, output="sos")      # 4th order, run both ways: 8th, no phase shift
    if v.ndim > 1:
        v[aw:bw] = sosfiltfilt(hp, v[aw:bw], axis=0)
    else:
        v[aw:bw] = sosfiltfilt(hp, v[aw:bw])
    # r5 review: the same take also carries the old mix's faint air above 2 kHz through its pause and tail (-54 dB in
    # the mix, 7 dB over the drone there), which also stopped at the line's end: gated out above 2 kHz against its
    # own floor (measured in the pause, 0.35-0.85 s in); the words' consonants are far above it
    v[aw:bw] = _gate_air(v[aw:bw], 0.35, 0.85)
    sf.write(os.path.join(work, "voice.flac"), v.astype(np.float32), SR)
    json.dump(tl, open(os.path.join(work, "timeline.json"), "w"), indent=1)
    os.environ["VOICES_FROM"] = work
    os.environ["VOICE_ENGINE"] = "gemini"
    os.environ["VOICE_STEM"] = "1"
    import audio as A
    A.finish = lambda s, sr_, pitch: s
    A.build(EP, out)
    shutil.rmtree(work)


if __name__ == "__main__":
    main(sys.argv[1])
