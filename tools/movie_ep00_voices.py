"""The movie's Episode 0 v6 voices: every line of the published Short (run 39075607720, commit 8199dda), lifted
from its mix into one `voices_from` folder (movie/ep00_published: voice.flac + timeline.json + lines/<name>.wav).

No clean takes of Episode 0 were kept (its voices came from the speech service; the cache is gone), so:
- the published run's own sound code (`<code_dir>/src/audio.py`, a worktree at 8199dda) rebuilds its bed (music,
  ambience, effects: all seeded) on the published timeline (`--keep-timeline`), the speech replaced by silent
  placeholders of each line's published length (the random draws the voice chain makes are still made, in order, so
  every effect after them comes out sample-exact);
- the bed is aligned to the published soundtrack (movie/ep00/audio.flac, the declicked published mix) per stretch,
  its gain fitted where nobody speaks, and subtracted; the duck follows the voice, so the voice estimate is iterated;
- each line is then spectrally gated against the residual bed just before it (what the subtraction left).

    git worktree add <code_dir> 8199dda8839740451e77ed0cee22e8faab632fc2
    python tools/movie_ep00_voices.py <code_dir>
"""
import json
import os
import subprocess
import sys
import types

import numpy as np
import soundfile as sf

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "tools"))
from movie_finale3_voices import gate, edges          # noqa: E402

OUT = os.path.join(REPO, "movie", "ep00_published")
SR = 48000


def load_audio_module(code_dir, dump):
    src_dir = os.path.join(code_dir, "src")
    sys.path.insert(0, src_dir)
    path = os.path.join(src_dir, "audio.py")
    text = open(path).read()
    hook = "    duck = np.convolve(np.abs(voice) > 0.02"
    assert text.count(hook) == 1, "the mix line moved: adapt the hook"
    text = text.replace(hook, f"    np.savez({dump!r}, voice=voice, mix=mix, score=score)\n" + hook)
    mod = types.ModuleType("audio")
    mod.__file__ = path
    sys.modules["audio"] = mod
    exec(compile(text, path, "exec"), mod.__dict__)
    return mod


def main(code_dir):
    work = os.path.join(OUT, "_work")
    os.makedirs(os.path.join(OUT, "lines"), exist_ok=True)
    os.makedirs(work, exist_ok=True)
    pub_tl_path = os.path.join(work, "published_timeline.json")
    with open(pub_tl_path, "wb") as f:
        f.write(subprocess.check_output(["git", "-C", REPO, "show", "origin/preview-ep00_the_end:timeline.json"]))
    tl_pub = json.load(open(pub_tl_path))
    pub_lines = {ln["name"]: ln for ln in tl_pub["lines"]}
    dump = os.path.join(work, "parts.npz")
    os.environ["VOICE_ENGINE"] = "gemini"
    A = load_audio_module(code_dir, dump)

    plen = {n: int(round((ln["end"] - ln["start"]) * SR)) for n, ln in pub_lines.items()}
    A.gemini_lines = lambda ep, cache_dir: {n: (np.zeros(plen[n]), SR) for n in plen}
    A.finish = lambda s, sr, pitch: np.asarray(s, np.float64)
    _nv = A.null_voice

    def null_voice(s):                    # the draw it makes (its reverb tail), then the placeholder unchanged
        A.rng.standard_normal(int(0.9 * SR))
        return s
    A.null_voice = null_voice
    A.falling = lambda x, sr=SR: x
    episode = os.path.join(code_dir, "episodes", "ep00_the_end.json")
    cwd = os.getcwd()
    os.chdir(code_dir)                    # the forest clip's sound is read by a relative path
    try:
        A.build(episode, work, pub_tl_path)
    finally:
        os.chdir(cwd)
    parts = np.load(dump)
    M, S = parts["mix"], parts["score"]
    P, psr = sf.read(os.path.join(REPO, "movie", "ep00", "audio.flac"))
    assert psr == SR
    P = P.mean(1) if P.ndim > 1 else P
    tl = json.load(open(os.path.join(work, "timeline.json")))
    for ln in tl["lines"]:
        p = pub_lines[ln["name"]]
        if "scream" in ln["name"]:          # (keep mode squeezes these placeholders; the lift uses the published span)
            ln["end"] = p["end"]
            continue
        assert abs(p["start"] - ln["start"]) < 0.002 and abs(p["end"] - ln["end"]) < 0.002, ln["name"]

    n = min(len(P), len(M))
    P, M, S = P[:n], M[:n], S[:n]
    span = {ln["name"]: (int(ln["start"] * SR), int(ln["end"] * SR)) for ln in tl["lines"]}
    order = sorted(span, key=lambda k: span[k][0])
    for i, nm in enumerate(order):       # a take can ring on a little past its span (or start just before it)
        a, b = span[nm]
        lo = 0 if i == 0 else span[order[i - 1]][1]
        hi = n if i + 1 == len(order) else span[order[i + 1]][0]
        span[nm] = (max(lo, a - SR // 8, 0), min(hi, b + SR // 4))
    # the screams overlap (said together): one span for the pair
    a = min(span["steve_scream"][0], span["noob_scream"][0])
    b = max(span["steve_scream"][1], span["noob_scream"][1])
    span["steve_scream"] = span["noob_scream"] = (a, b)

    # the bed's alignment: the whole thing first (the decode may sit a few samples off), then per 2 s stretch
    from scipy.signal import correlate
    free = np.ones(n, bool)
    for a, b in span.values():
        free[max(0, a - SR // 5):b + SR // 5] = False
    B0 = M + S
    seg = slice(int(0.2 * SR), int(60.0 * SR))
    c = correlate(P[seg] * free[seg], B0[seg], "full", method="fft")
    mid = len(B0[seg]) - 1
    w = 2400
    lag = int(np.argmax(c[mid - w:mid + w + 1])) - w
    print(f"global lag {lag} samples")
    if lag > 0:
        P = np.concatenate([P[lag:], np.zeros(lag)])
    elif lag < 0:
        P = np.concatenate([np.zeros(-lag), P[:lag]])

    def movavg(x, w):                    # == np.convolve(x, ones(w)/w, "same"), by a running sum (fast)
        c = np.concatenate([[0.0], np.cumsum(x.astype(np.float64))])
        lo = np.arange(len(x)) - w // 2
        hi = lo + w
        return (c[np.clip(hi, 0, len(x))] - c[np.clip(lo, 0, len(x))]) / w

    def bed(voice):
        d = movavg(np.abs(voice) > 0.02, SR // 10)
        d = np.clip(d * 3, 0, 1)
        return M * (1 - 0.45 * d) + S * (1 - 0.75 * d)

    V = np.zeros(n)
    B = bed(V)
    k = float(np.dot(P[free], B[free]) / np.dot(B[free], B[free]))
    res = P[free] / k - B[free]
    print(f"gain k={k:.5f}; voice-free residual {20 * np.log10(np.std(res) / np.std(B[free]) + 1e-12):.1f} dB "
          f"under the bed")
    for it in range(80):
        Bn = bed(V)
        est = P / k - Bn
        moved = 0.0
        for nm, (a, b) in span.items():
            moved = max(moved, float(np.max(np.abs(V[a:b] - est[a:b]))))
            V[a:b] = est[a:b]
        if moved < 1e-9:
            break
    print(f"voices settled after {it + 1} passes")
    Bn = bed(V)
    R = P / k - Bn                     # what the bed doesn't explain: the voices + the leftover
    lines = []
    done = set()
    for ln in tl["lines"]:
        nm = ln["name"]
        a, b = span[nm]
        if (a, b) in done:
            continue
        done.add((a, b))
        x = R[a:b].copy()
        # the gate's profile: the residual where nobody speaks, close before the line
        pa = a - int(1.2 * SR)
        prof_idx = np.flatnonzero(free[max(0, pa):a])
        prof = R[max(0, pa):a][prof_idx] if len(prof_idx) > SR // 4 else R[free][-SR:]
        y = edges(gate(x, prof, over=1.8, floor=0.06))
        who, text = ln["who"], ln["text"]
        if nm in ("steve_scream", "noob_scream"):
            nm, who, text = "screams", "both", "AAAAAAAAH!"
        sf.write(os.path.join(OUT, "lines", nm + ".wav"), y.astype(np.float32), SR)
        bed_db = 20 * np.log10(np.std(Bn[a:b]) / (np.std(y) + 1e-12))
        lines.append({"name": nm, "who": who, "text": text, "lift_start": round(a / SR, 4),
                      "published": [ln["start"], ln["end"]], "length": round(len(y) / SR, 4)})
        print(f"  {nm:14s} {len(y) / SR:5.2f} s  {20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-9):6.1f} dB rms, "
              f"bed {bed_db:5.1f} dB under it")
    # one folder: every take, half a second apart
    gap = np.zeros(SR // 2)
    v = gap.copy()
    for ln in lines:
        y, _ = sf.read(os.path.join(OUT, "lines", ln["name"] + ".wav"))
        ln["start"] = round(len(v) / SR, 6)
        v = np.concatenate([v, y, gap])
        ln["end"] = round(ln["start"] + len(y) / SR, 6)
    sf.write(os.path.join(OUT, "voice.flac"), v.astype(np.float32), SR)
    sf.write(os.path.join(work, "residual.flac"), (R * 0.5).astype(np.float32), SR)
    json.dump({"id": "ep00_published", "fps": 24, "length": round(len(v) / SR, 3), "lines": lines,
               "note": "Episode 0's published takes (run 39075607720), lifted from the published mix: the bed rebuilt "
                       "by the published code (8199dda) on its own timeline and subtracted, then spectrally gated. "
                       "Steve's and the Noob's screams overlap in the mix: one take, 'screams'."},
              open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main(sys.argv[1])
