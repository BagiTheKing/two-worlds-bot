"""The movie's Episode 0 v7 sound folder (`movie/ep00_v7`: audio.flac stereo, voice.flac, timeline.json) from a build of
episodes/movie_ep00_v7.json (tools/movie_ep00_v7_local_sound.py), for `prep_dir`. One chapter clock (beats s1..s9c):
src/lookdev/movie_ep00_v7.py drives every shot from it.

- loudness to -15 LUFS (the chapters' level), a soft limiter;
- the REALITY meter's drops (`fx_times["meter"]`, 1% each, 100 -> 1) placed where the creator's notes of 2026-12-04
  put the readings: 52 by 15.45, 52 -> 38 (B), 38 -> 18 (C), 18 -> 4 (D), 4 -> 1 as the planks go;
- the 16:9 master (the blueprint): no watermark, no captions, no vignette (`no_watermark`, `no_captions`,
  `vignette_off` over the whole chapter); the meter, the achievement and the card stay.

    python tools/movie_ep00_v7_join.py <build dir with audio.wav, voice.wav, timeline.json> movie/ep00_v7
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "tools"))
from movie_finale5_join import lufs, soft_limit          # noqa: E402

TARGET_LUFS = -15.0
# spikes already in the published takes (the same spike sits in the published mix): (line, seconds into its span)
# the Noob's glottal "Oh" onset; the void voice's first bit-crushed syllable
SPIKES = [("noob_oh", 0.157, 3.0), ("noob_oh", 0.197, 3.0), ("null_1", 0.162, 2.0), ("null_1", 0.515, 1.5),
          ("vo_4", 0.0816, 3.0)]          # v7: a mouth click at "Then" (the flat mix no longer covers it)


def tame(x, at, sr, k=3.0, half=0.015):
    """A spike held to k x the level around it (+-40 ms), over +-12 ms, smoothly: the word stays, the click goes."""
    a, b = int((at - half) * sr), int((at + half) * sr)
    w0, w1 = int((at - 0.04) * sr), int((at + 0.04) * sr)
    mono = x.mean(1) if x.ndim > 1 else x
    hop = int(0.001 * sr)                    # the level around it: the median 1 ms peak (the spike can't lift it)
    seg = np.abs(mono[w0:w1])
    lim = k * float(np.median(seg[:len(seg) // hop * hop].reshape(-1, hop).max(axis=1)))
    g = np.minimum(1.0, lim / (np.abs(mono[a:b]) + 1e-9))
    from numpy.lib.stride_tricks import sliding_window_view       # widened first (a min over 2 ms each side),
    g = sliding_window_view(np.pad(g, 48, mode="edge"), 97).min(axis=1)   # so the smoothing can't refill the dip
    g = np.convolve(np.pad(g, 48, mode="edge"), np.hanning(97) / np.hanning(97).sum(), "same")[48:-48]
    g = np.minimum(g, 1.0)
    x = x.copy()
    x[a:b] *= g[:, None] if x.ndim > 1 else g
    return x


# a hot sibilant, after the mix (the voice compressor would give half of a take-level cut back): (line, from, to
# (seconds into its span), split frequency, gain of the top band in dB). "What... IS that?": the take's "is" is clipped
# (energy past its band limit) and 8 dB hotter than any other sibilant in the chapter.
DEESS = [("steve_what", 0.99, 1.27, 4500.0, -9.0)]


def deess(x, t0, t1, sr, fc, gain_db):
    """The band above fc taken down by gain_db over [t0, t1] (zero-phase split, so low + high = x), 10 ms ramps."""
    from scipy.signal import butter, sosfiltfilt
    a, b = int(t0 * sr), int(t1 * sr)
    pad = int(0.05 * sr)
    seg = x[a - pad:b + pad]
    low = sosfiltfilt(butter(6, fc, fs=sr, output="sos"), seg, axis=0)
    k = 10 ** (gain_db / 20)
    g = np.zeros(len(seg))
    f = int(0.010 * sr)
    g[pad:pad + (b - a)] = 1.0
    g[pad - f:pad] = np.linspace(0, 1, f)
    g[pad + (b - a):pad + (b - a) + f] = np.linspace(1, 0, f)
    g = g[:, None] if x.ndim > 1 else g
    x = x.copy()
    x[a - pad:b + pad] = low + (seg - low) * (1 - g * (1 - k))
    return x


def spread(a, b, n):
    return [round(a + (b - a) * (i + 0.5) / n, 3) for i in range(n)]


def meter_drops(B):
    """v7 (the creator, 2026-12-04): 100 -> 52 by the end of 4B (15.45), 52 -> 38 as the tile in front of the Noob
    is deleted (B), 38 -> 18 as he kicks off the block and the ramp snaps (C), 18 -> 4 as he crosses (D), 4 -> 1 as
    the planks go. Silent drops (the flat mix plays no sound for them)."""
    s = lambda k: B[k][0]                                  # noqa: E731
    e = lambda k: B[k][1]                                  # noqa: E731
    drops = []
    drops += spread(s("s4a") + 0.1, s("s4a") + 0.4, 5)                     # 100 -> 95 at once
    drops += spread(s("s4a") + 0.45, e("s4a") - 0.05, 26)                  # -> 69 over the wide
    drops += spread(s("s4b") + 0.05, s("s4b") + 0.5, 17)                   # -> 52 by 15.45
    drops += spread(s("noob_running") + 0.15, s("noob_running") + 1.35, 14)   # -> 38: the tile goes (B)
    drops += spread(s("noob_running") + 2.45, s("noob_running") + 3.15, 20)   # -> 18: the kick, the ramp (C)
    drops += spread(s("s4d") + 1.85, s("s4d") + 3.05, 14)                  # -> 4 over the bridge (D)
    drops += [round(s("s6a") + x, 3) for x in (0.05, 0.18, 0.32)]          # 4 -> 1 as the planks go
    assert len(drops) == 99, len(drops)
    return sorted(drops)


def main(src, out):
    os.makedirs(out, exist_ok=True)
    tl = json.load(open(os.path.join(src, "timeline.json")))
    a, sr = sf.read(os.path.join(src, "audio.wav"))
    v, _ = sf.read(os.path.join(src, "voice.wav"))
    a = a if a.ndim > 1 else np.stack([a, a], 1)
    v = v.mean(axis=1) if v.ndim > 1 else v
    n = int(round(tl["length"] * sr))
    a, v = a[:n], v[:n]
    spans = {ln["name"]: ln["start"] for ln in tl["lines"]}
    for name, off, k in SPIKES:
        a, v = tame(a, spans[name] + off, sr, k=k), tame(v, spans[name] + off, sr, k=k)
    for name, o0, o1, fc, gain_db in DEESS:
        a, v = deess(a, spans[name] + o0, spans[name] + o1, sr, fc, gain_db), deess(v, spans[name] + o0, spans[name] + o1, sr, fc, gain_db)
    g = 10 ** ((TARGET_LUFS - lufs(a, sr)) / 20)
    for _ in range(3):
        g *= 10 ** ((TARGET_LUFS - lufs(soft_limit(a * g), sr)) / 20)
    a = soft_limit(a * g)
    v = soft_limit(v * g)
    print(f"loudness gain {20 * np.log10(g):+.1f} dB -> {lufs(a, sr):.1f} LUFS, peak {np.abs(a).max():.3f}")
    sf.write(os.path.join(out, "audio.flac"), a.astype(np.float32), sr)
    sf.write(os.path.join(out, "voice.flac"), v.astype(np.float32), sr)
    L = tl["length"]
    tl["id"] = "movie_ep00_v7"
    tl["fx_times"]["meter"] = meter_drops(tl["beats"])
    tl["no_watermark"] = True
    tl["no_captions"] = True
    tl["vignette_off"] = [[-1.0, round(L + 1.0, 3), 0.1]]
    json.dump(tl, open(os.path.join(out, "timeline.json"), "w"), indent=1)
    print(f"wrote {out}: {L:.3f} s")


if __name__ == "__main__":
    main(*sys.argv[1:3])
