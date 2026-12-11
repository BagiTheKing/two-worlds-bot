"""Creature sounds for the movie's Episode 2, made from real recorded voice (no synth tones, no noise beds).

A roar or a groan in film is usually a voice or an animal pitched far down and roughened; this does the same with
the series' own shouted takes: Steve's "DON'T!" and the Noob's "Whoa!" from movie/ep02_v7/voice.flac.
    python tools/make_creature_sfx.py   ->  assets/sfx/ep02/*.wav (mono, 48 kHz)
"""
import json
import os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "movie", "ep02_v7")
OUT = os.path.join(ROOT, "assets", "sfx", "ep02")
rng = np.random.default_rng(7)


def take(name, pad=0.05):
    v, sr = sf.read(os.path.join(SRC, "voice.flac"))
    v = v.mean(axis=1) if v.ndim > 1 else v
    tl = json.load(open(os.path.join(SRC, "timeline.json")))
    ln = next(l for l in tl["lines"] if l["name"] == name)
    a, b = int((ln["start"] - pad) * sr), int((ln["end"] + pad) * sr)
    return v[a:b].astype(np.float64), sr


def lp(x, f, sr, o=4):
    return sosfilt(butter(o, f, "low", fs=sr, output="sos"), x)


def hp(x, f, sr, o=2):
    return sosfilt(butter(o, f, "high", fs=sr, output="sos"), x)


def down(x, ratio):
    """Pitch and time down together (a tape slowed): ratio 0.4 = 2.5x slower, an octave and a third lower."""
    up, dn = int(round(100 / ratio)), 100
    return resample_poly(x, up, dn)


def norm(x, p=0.9):
    m = np.max(np.abs(x)) + 1e-9
    return x / m * p


def env_fade(x, sr, a=0.02, r=0.25):
    n = len(x)
    e = np.ones(n)
    na, nr = int(a * sr), int(r * sr)
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr) ** 1.5
    return x * e


def rough(x, sr, rate=38.0, depth=0.35):
    """The throat's rattle: a fast, irregular amplitude flutter (a growl's texture, not a tone)."""
    t = np.arange(len(x)) / sr
    jitter = np.cumsum(rng.standard_normal(len(x))) / sr * 6.0
    return x * (1 - depth + depth * (0.5 + 0.5 * np.sin(2 * np.pi * rate * t + jitter)))


def outdoor(x, sr, size=0.9, wet=0.12):
    """An open-air tail: sparse early reflections, then a short diffuse decay."""
    n = int(size * sr)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (0.22 * sr))
    ir = lp(ir, 3500, sr)
    ir[0] = 0
    wetsig = np.convolve(x, ir)[:len(x) + n]
    wetsig = np.pad(wetsig, (0, len(x) + n - len(wetsig)))
    dry = np.concatenate([x, np.zeros(n)])
    return dry + wet * norm(wetsig, np.max(np.abs(x)))


def save(name, x, sr):
    x = norm(x, 0.89)
    sf.write(os.path.join(OUT, name + ".wav"), x.astype(np.float32), sr)
    print(name, round(len(x) / sr, 2), "s")


def dragon_roar(src, sr, ratio=0.42, length=None):
    a = down(src, ratio)
    b = down(src, ratio * 0.5)[:len(a)]              # the chest, an octave under
    b = np.pad(b, (0, len(a) - len(b)))
    x = a + 0.55 * lp(b, 400, sr)
    x = rough(x, sr, 34, 0.4)
    x = np.tanh(2.2 * norm(x)) / np.tanh(2.2)       # strain in the throat
    x = lp(hp(x, 45, sr), 3200, sr)
    x = env_fade(x, sr, 0.04, 0.5)
    if length:
        x = x[:int(length * sr)]
        x = env_fade(x, sr, 0.01, 0.4)
    return outdoor(x, sr, 1.4, 0.22)


def zombie_groan(src, sr, ratio, rate):
    x = down(src, ratio)
    x = rough(x, sr, rate, 0.5)
    x = lp(hp(x, 70, sr), 2400, sr)
    x = np.tanh(1.6 * norm(x)) / np.tanh(1.6)
    x = env_fade(x, sr, 0.08, 0.35)
    return outdoor(x, sr, 0.7, 0.1)


def wing_whump(sr, size=1.0):
    """One big leathery wingbeat: a low push of air (a sail snapping), not a tone."""
    n = int(0.55 * sr)
    t = np.arange(n) / sr
    e = (t / 0.06) ** 2 * np.exp(-t / 0.11)
    e /= e.max()
    air = lp(rng.standard_normal(n), 260 * size, sr, 4)
    flap = lp(hp(rng.standard_normal(n), 300, sr), 1400, sr) * np.exp(-((t - 0.07) / 0.03) ** 2) * 0.35
    return norm(air * e + flap, 0.9)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    dont, sr = take("steve_dont")
    whoa, _ = take("noob_dragon")
    whoa = whoa[:int(0.75 * sr)]                    # "Whoa!" only
    yes, _ = take("steve_yes")
    planb, _ = take("steve_planb")
    save("dragon_roar", dragon_roar(dont, sr, 0.42), sr)          # the big one (the turn, the sky)
    save("dragon_roar_far", lp(dragon_roar(whoa, sr, 0.4), 1500, sr), sr)   # heard from far off: duller
    save("dragon_snarl", dragon_roar(planb, sr, 0.5, 1.1), sr)    # short, at the snatch
    save("zombie_groan_a", zombie_groan(whoa, sr, 0.55, 22), sr)
    save("zombie_groan_b", zombie_groan(yes, sr, 0.6, 26), sr)
    save("zombie_groan_c", zombie_groan(dont, sr, 0.62, 19), sr)
    save("wing_whump", wing_whump(sr), sr)
