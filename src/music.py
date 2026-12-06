"""
The soundtrack, composed in code (so the channel owns every note).

A chiptune-meets-cinematic palette: square and pulse leads, triangle bass,
detuned-saw pads, synth drums, and a low "braam" for Null. Everything grows
out of one main motif (D F A G F E), so the series has a theme people learn:

    theme_soft   prologue: pad + plucked motif, gentle
    chase        erasure and running: driving bass, arpeggios, drums
    null         Null's theme: drone, braams, the motif slowed down and low
    theme_full   end card: drums + lead motif + pad, ends on a sting

    render(cue, seconds, seed) -> mono float array at SR
"""

import numpy as np
import math

SR = 48000
BPM = 104
BEAT = 60 / BPM
D = 62                                     # D4 in MIDI
MOTIF = [0, 3, 7, 5, 3, 2]                 # D F A G F E, relative to D


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _t(sec):
    return np.arange(int(sec * SR)) / SR


def env(n, a, d, sustain=0.0, release=0.05):
    a, r = int(a * SR), int(release * SR)
    e = np.full(n, 1.0)
    if a:
        e[:a] = np.linspace(0, 1, a)
    k = np.arange(n - a)
    e[a:] = sustain + (1 - sustain) * np.exp(-k / max(1, d * SR))
    if r and n > r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def lowpass(x, cutoff):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / cutoff) ** 4), len(x))


def square(f, sec, duty=0.5):
    ph = (_t(sec) * f) % 1.0
    return np.where(ph < duty, 1.0, -1.0)


def tri(f, sec):
    ph = (_t(sec) * f) % 1.0
    return 4 * np.abs(ph - 0.5) - 1


def saw(f, sec):
    return 2 * ((_t(sec) * f) % 1.0) - 1


def place(buf, clip, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf) or i + len(clip) <= 0:
        return
    n = min(len(clip), len(buf) - i)
    buf[i:i + n] += clip[:n] * gain


def reverb(x, size=1.6, mix=0.25, seed=0):
    r = np.random.default_rng(seed)
    n = int(size * SR)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / (size * SR / 5))
    ir = lowpass(ir, 5000)
    wet = np.fft.irfft(np.fft.rfft(x, len(x) + n) * np.fft.rfft(ir, len(x) + n))[:len(x)]
    wet /= (np.max(np.abs(wet)) or 1)
    return x * (1 - mix) + wet * mix * (np.max(np.abs(x)) or 1)


# ------------------------------------------------------------- instruments

def pluck(m, sec=0.4, duty=0.25):
    return square(hz(m), sec, duty) * env(int(sec * SR), 0.003, 0.12, 0.0, 0.03) * 0.5


def lead(m, sec, duty=0.5):
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * _t(sec))
    ph = np.cumsum(hz(m) * vib) / SR % 1.0
    w = np.where(ph < duty, 1.0, -1.0)
    return lowpass(w, 3500) * env(len(w), 0.01, 0.6, 0.6, 0.08) * 0.45


def soft_pluck(m, sec=0.4, duty=None):
    x = _t(sec)
    f = hz(m)
    return (np.sin(2 * np.pi * f * x) + 0.2 * np.sin(4 * np.pi * f * x)) * env(len(x), 0.003, 0.12, 0.0, 0.03) * 0.5


def soft_lead(m, sec, duty=None):
    x = _t(sec)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * x)
    ph = 2 * np.pi * np.cumsum(hz(m) * vib) / SR
    return (np.sin(ph) + 0.15 * np.sin(2 * ph)) * env(len(x), 0.01, 0.6, 0.6, 0.08) * 0.45


def bass(m, sec):
    return tri(hz(m - 24), sec) * env(int(sec * SR), 0.004, 0.25, 0.5, 0.03) * 0.8


def pad(chord, sec):
    out = np.zeros(int(sec * SR))
    for m in chord:
        for det in (-0.08, 0.0, 0.07):
            out += saw(hz(m + det), sec)
    out = lowpass(out, 1400) / (len(chord) * 3)
    return out * env(len(out), min(0.8, sec / 3), 10, 1.0, min(0.8, sec / 3))


def kick():
    t = _t(0.35)
    f = 50 + 120 * np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.001, 0.12) * 0.9


def snare(r):
    n = int(0.22 * SR)
    noise = lowpass(r.standard_normal(n), 7000) * env(n, 0.001, 0.06)
    body = np.sin(2 * np.pi * 190 * _t(0.22)) * env(n, 0.001, 0.04)
    return (0.6 * noise + 0.4 * body) * 0.6


def hat(r):
    n = int(0.05 * SR)
    x = r.standard_normal(n)
    x = x - lowpass(x, 6000)
    return x * env(n, 0.0005, 0.012) * 0.25


def boom(sec, root=D - 24):
    """A cinematic hit with no buzz (the movie, 2026-11-25): a deep sine body with a little second harmonic, a
    sub that drops, and a soft breath of low air on the attack."""
    t = _t(sec)
    out = np.zeros(len(t))
    for m, a in ((root, 1.0), (root + 7, 0.45), (root + 12, 0.3)):
        f = hz(m)
        out += a * (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t))
    f = hz(root - 12) * (1 + 0.6 * np.exp(-t * 6))
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR)
    air = lowpass(np.random.default_rng(3).standard_normal(len(t)), 300) * np.exp(-t * 5) * 0.8
    return (out / 3 + 0.6 * sub + air) * env(len(t), 0.03, sec * 0.5, 0.3, 0.6)


def braam(sec, root=D - 24, smooth=False):
    """The cinematic low brass hit for Null: detuned saws, filter opening. smooth: the buzz-free boom instead."""
    if smooth:
        return boom(sec, root)
    t = _t(sec)
    out = np.zeros(len(t))
    for m in (root, root + 7, root + 12):
        for det in (-0.12, 0.0, 0.1):
            out += saw(hz(m + det), sec)
    cut = 180 + 900 * np.minimum(1, t / (sec * 0.35))
    # time-varying low-pass, approximated in blocks
    y = np.zeros_like(out)
    blk = int(0.05 * SR)
    for i in range(0, len(out), blk):
        seg = out[max(0, i - blk):i + 2 * blk]
        y[i:i + blk] = lowpass(seg, cut[min(i, len(cut) - 1)])[(i - max(0, i - blk)):(i - max(0, i - blk)) + len(y[i:i + blk])]
    sub = np.sin(2 * np.pi * hz(root - 12) * t)
    return (y / 9 + 0.5 * sub) * env(len(t), 0.06, sec * 0.5, 0.3, 0.6)


# ------------------------------------------------------------------- cues

def theme_soft(sec, seed=0):
    out = np.zeros(int((sec + 2) * SR))
    chords = [[D - 12, D - 5, D + 3], [D - 14, D - 7, D + 0], [D - 9, D - 2, D + 5], [D - 7, D + 0, D + 4]]
    bar = BEAT * 4
    k = 0
    while k * bar < sec:
        place(out, pad(chords[k % 4], bar + 0.6), k * bar, 0.5)
        k += 1
    notes = MOTIF + [0, -2]
    for i, n in enumerate(notes * 4):
        at = BEAT * 0.5 + i * BEAT * (1 if i % 8 < 6 else 1.5)
        if at < sec - 0.3:
            place(out, pluck(D + 12 + n, 0.5), at, 0.35)
    return reverb(out, 2.2, 0.35, seed)[:int(sec * SR)]


def chase(sec, seed=0, smooth=False):
    """smooth (the movie): the same groove with soft plucks and lead (sine, triangle): no square-wave buzz."""
    r = np.random.default_rng(seed)
    out = np.zeros(int((sec + 1) * SR))
    eighth = BEAT / 2 * 0.72                 # faster: the world is ending
    roots = [0, 0, -4, -2]                   # Dm  Dm  Bb  C
    i = 0
    while i * eighth < sec:
        bar_pos = i % 8
        root = D + roots[(i // 8) % 4]
        at = i * eighth
        place(out, bass(root + (12 if bar_pos % 2 else 0), eighth * 0.95), at, 0.7)
        arp = [0, 3, 7, 12][i % 4]
        place(out, (soft_pluck if smooth else pluck)(root + 12 + arp, eighth * 0.9), at, 0.22)
        if bar_pos in (0, 4):
            place(out, kick(), at, 0.9)
        if bar_pos in (2, 6):
            place(out, snare(r), at, 0.7)
        place(out, hat(r), at, 0.6)
        i += 1
    for j, n in enumerate(MOTIF):            # the theme, urgent, on top
        place(out, (soft_lead if smooth else lead)(D + 12 + n, eighth * 1.8), 8 * eighth + j * eighth * 2, 0.3)
    return reverb(out, 1.2, 0.18, seed)[:int(sec * SR)]


def null_theme(sec, seed=0):
    out = np.zeros(int((sec + 3) * SR))
    t = _t(sec + 3)
    drone = (np.sin(2 * np.pi * hz(D - 36) * t) + 0.4 * np.sin(2 * np.pi * hz(D - 29) * t * 1.002))
    out += 0.35 * drone * np.minimum(1, t / 1.5)
    place(out, braam(3.5), 0.0, 0.9)
    if sec > 5:
        place(out, braam(3.5, D - 26), 4.0, 0.8)
    for j, n in enumerate(MOTIF[:4]):        # the theme, slowed down and low
        at = 1.2 + j * BEAT * 2
        if at < sec:
            place(out, lead(D - 12 + n, BEAT * 1.9, 0.3), at, 0.25)
    return reverb(out, 3.0, 0.4, seed)[:int(sec * SR)]


def theme_full(sec, seed=0):
    r = np.random.default_rng(seed)
    out = np.zeros(int((sec + 2) * SR))
    chords = [[D - 12, D - 5, D + 3], [D - 14, D - 7, D + 0], [D - 9, D - 2, D + 5], [D - 7, D + 0, D + 4]]
    bar = BEAT * 4
    for k in range(int(sec / bar) + 1):
        place(out, pad(chords[k % 4], bar + 0.4), k * bar, 0.45)
        for b in range(8):
            at = k * bar + b * BEAT / 2
            place(out, bass(D + [0, -2, -7, -5][k % 4] + (12 if b % 2 else 0), BEAT / 2 * 0.9), at, 0.6)
            if b in (0, 4):
                place(out, kick(), at, 0.9)
            if b in (2, 6):
                place(out, snare(r), at, 0.6)
            place(out, hat(r), at, 0.5)
    for j, n in enumerate(MOTIF + [0]):
        place(out, lead(D + 12 + n, BEAT * (0.95 if j < 6 else 2.5)), j * BEAT, 0.4)
    sting_at = max(0.0, sec - 1.2)
    place(out, braam(1.6, D - 24), sting_at, 0.6)
    return reverb(out, 1.8, 0.25, seed)[:int(sec * SR)]


def dread(sec, seed=0, hit_at=None, minimal=False, smooth=False, sustain=False, rise_over=None):
    """The eye: a heartbeat that speeds up, a tension tone rising underneath,
    a high dissonant shimmer, and one hard hit when it locks on (hit_at s)."""
    out = np.zeros(int((sec + 3) * SR))
    t = 0.0
    while t < sec:                                   # heartbeat: lub-dub, faster and faster
        place(out, kick(), t, 0.9)
        place(out, kick(), t + 0.16, 0.6)
        t += max(0.32, 0.8 - 0.22 * t)
    x = _t(sec + 3)
    if minimal:                                      # over Null's theme: heartbeat and the hit only
        hit = hit_at if hit_at is not None else max(0.0, sec - 1.4)
        place(out, braam(2.8, D - 26, smooth), hit, 1.0)
        place(out, kick(), hit, 1.0)
        if not sustain:
            out[int((hit + 2.6) * SR):] *= 0.0
        return reverb(out, 2.0, 0.3, seed)[:int(sec * SR)]
    span = max(rise_over or sec, 0.1)                # rise_over: the rise's length fixed (a later chapter carrying it on)
    rise = np.zeros(len(x))
    for m, det in ((D - 24, 0.0), (D - 23, 0.05), (D - 17, -0.04)):      # a tight, ugly cluster
        f = hz(m + det) * (1 + 0.5 * np.minimum(1, x / span))              # bends upward
        ph_ = 2 * np.pi * np.cumsum(f) / SR
        rise += (np.sin(ph_) + 0.2 * np.sin(2 * ph_) if smooth else np.sign(np.sin(ph_))) * 0.3   # smooth: no buzz
    rise = lowpass(rise, 900) * np.minimum(1, x / span) ** 1.5
    out += rise * 0.5
    shimmer = (np.sin(2 * np.pi * hz(D + 25) * x) + np.sin(2 * np.pi * hz(D + 26) * x)) * 0.06
    out += shimmer * np.minimum(1, x / 1.5)
    hit = hit_at if hit_at is not None else max(0.0, sec - 1.4)
    place(out, braam(2.8, D - 26, smooth), hit, 1.0)
    place(out, kick(), hit, 1.0)
    if not sustain:                                  # sustain: the tension goes on after the hit (a chase to the cut)
        out[int((hit + 2.6) * SR):] *= 0.0
    return reverb(out, 2.0, 0.3, seed)[:int(sec * SR)]


def music_box(m, sec=1.6):
    """A music-box tine: bright, bell-like, ringing out."""
    t = _t(sec)
    f = hz(m)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 6) \
        + 0.15 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 10)
    return x * env(len(t), 0.002, 0.55, 0.0, 0.05) * 0.4


def choir(chord, sec):
    """Soft "aah" voices: stacked sines with a slow vibrato and a long swell."""
    t = _t(sec)
    out = np.zeros(len(t))
    for i, m in enumerate(chord):
        for det in (-0.06, 0.05):
            vib = 1 + 0.006 * np.sin(2 * np.pi * (4.6 + 0.3 * i) * t + i)
            ph = 2 * np.pi * np.cumsum(hz(m + det) * vib) / SR
            out += np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    out = lowpass(out, 2600) / (len(chord) * 2)
    return out * env(len(t), min(1.2, sec / 2), 10, 1.0, min(1.0, sec / 3))


def memory(sec, seed=0, hit_at=None):
    """Patch's memory: the series motif on a music box, slow and far away,
    over a warm pad, everything slightly warped like an old tape, with a
    reversed swell pulling us in. hit_at: the moment the past opens up
    (a low hit, voices rising, the motif an octave up)."""
    out = np.zeros(int((sec + 4) * SR))
    x = _t(sec + 4)
    swell = reverb(np.concatenate([music_box(D + 24, 0.8), np.zeros(int(1.2 * SR))]), 1.6, 0.9, seed)[::-1]
    place(out, swell[-int(1.0 * SR):], 0.0, 0.8)            # the reversed shimmer that pulls us in
    chords = [[D - 12, D - 5, D + 2, D + 3], [D - 14, D - 7, D + 2], [D - 17, D - 10, D - 5, D + 4], [D - 7, D + 0, D + 7]]
    bar = BEAT * 4 * 1.25
    k = 0
    while k * bar < sec:
        place(out, pad(chords[k % 4], bar + 1.0), 0.6 + k * bar, 0.42)
        k += 1
    step = BEAT * 1.25
    i = 0
    at = 0.9
    while at < sec - 0.5:
        if hit_at is None or not (hit_at - 0.6 < at < hit_at + 0.5):
            up = 12 if hit_at is not None and at > hit_at else 0
            place(out, music_box(D + 24 + up + (MOTIF + [0, -2])[i % 8], 1.8), at, 0.55)
        i += 1
        at += step * (1.5 if i % 8 == 6 else 1.0)
    if hit_at is not None:
        place(out, braam(3.2, D - 29), hit_at, 0.85)
        place(out, kick(), hit_at, 0.8)
        place(out, choir([D - 5, D + 0, D + 3, D + 7], max(1.0, sec - hit_at + 0.5)), hit_at, 0.75)
    # tape wobble: the whole cue drifts slightly in pitch
    wob = 0.0035 * np.sin(2 * np.pi * 0.45 * x) + 0.0015 * np.sin(2 * np.pi * 1.7 * x)
    idx = np.clip(np.arange(len(out)) + wob * SR * 0.6, 0, len(out) - 1)   # a varying delay = a pitch wobble
    out = np.interp(idx, np.arange(len(out)), out)
    return reverb(out, 3.4, 0.5, seed)[:int(sec * SR)]


def drone(sec, seed=0):
    """A serious, quiet bed: a low dark chord held, slowly breathing, a sub under it; no beat, no melody."""
    t = _t(sec + 2)
    out = np.zeros(len(t))
    for m, a in ((D - 24, 0.5), (D - 17, 0.32), (D - 12, 0.22), (D - 9, 0.12)):
        f = hz(m)
        out += a * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2.003 * f * t))
    out *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t + seed)
    out += 0.4 * np.sin(2 * np.pi * hz(D - 36) * t)
    out *= np.minimum(1, t / 1.5)
    return reverb(out, 2.6, 0.35, seed)[:int(sec * SR)]


def marimba(m, sec=0.35):
    """A marimba bar: a warm sine with its 4x partial dying fast (wood, not plastic)."""
    t = _t(sec)
    f = hz(m)
    x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t * 40)
    return x * env(len(t), 0.002, 0.11, 0.0, 0.03)


def bounce(sec, seed=0):
    """Light comedy (the Noob feeding the block): a staccato marimba figure on the motif over a soft
    plucked bass, a tick on the off-beats; no drums, no lead, nothing loud."""
    r = np.random.default_rng(seed)
    out = np.zeros(int((sec + 1) * SR))
    eighth = BEAT / 2
    roots = [0, 0, -4, -2]
    i = 0
    while i * eighth < sec:
        at = i * eighth
        bar = (i // 8) % 4
        if i % 2 == 0:
            place(out, marimba(D - 12 + roots[bar], 0.3), at, 0.5)
        n = (MOTIF + [0, -2])[i % 8]
        if i % 8 not in (3, 7):
            place(out, marimba(D + 12 + n + (12 if i % 16 == 14 else 0), 0.25), at, 0.38 + 0.06 * r.random())
        if i % 2 == 1:
            tk = np.random.default_rng(i).standard_normal(int(0.02 * SR)) * env(int(0.02 * SR), 0.0005, 0.004)
            place(out, tk, at, 0.12)
        i += 1
    return reverb(out, 1.2, 0.18, seed)[:int(sec * SR)]


def curious(sec, seed=0):
    """Patch arrives: a clean, slightly mysterious pad (minor, an added ninth) and a soft arpeggio of
    sine bells, slow; it wonders rather than threatens."""
    out = np.zeros(int((sec + 3) * SR))
    chords = [[D - 12, D - 5, D + 0, D + 4], [D - 14, D - 7, D + 2, D + 5], [D - 17, D - 10, D - 5, D + 2]]
    bar = BEAT * 4
    k = 0
    while k * bar < sec:
        place(out, pad(chords[k % 3], bar + 1.2) * 0.8, k * bar, 0.4)
        k += 1
    step = BEAT / 2
    arp = [0, 7, 12, 14, 12, 7, 3, 7]
    i = 0
    while i * step < sec - 0.2:
        m = D + 12 + arp[i % 8] + (-2 if (i // 16) % 3 == 1 else 0)
        place(out, music_box(m, 0.9) * 0.6, i * step, 0.5)
        i += 1
    return reverb(out, 2.6, 0.4, seed)[:int(sec * SR)]


def deleted(sec, seed=0, fall_at=None):
    """"From a world that got deleted": a deep sub swell that blooms and rings, and one faint, sad high
    note (a sine with a slow vibrato) held over it, falling a step at the end. Nothing else."""
    x = _t(sec + 3)
    sw = np.minimum(1, x / 1.6) ** 2 * np.exp(-np.maximum(0, x - 2.2) / 5.0)
    sub = (np.sin(2 * np.pi * hz(D - 36) * x) + 0.5 * np.sin(2 * np.pi * hz(D - 24) * x)
           + 0.15 * np.sin(2 * np.pi * hz(D - 17) * x)) * sw
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.0 * x) * np.minimum(1, x / 1.5)
    fa = sec - 1.6 if fall_at is None else fall_at        # carried on into the next chapter: fallen where it fell
    fall = np.where(x > fa, -2.0 * np.minimum(1, (x - fa) / 0.5), 0.0)
    f = hz(D + 21) * vib * 2 ** (fall / 12)
    hi = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, np.maximum(0, x - 0.4) / 1.2) * 0.22
    return reverb(sub * 0.9 + hi, 3.2, 0.45, seed)[:int(sec * SR)]


def industrial(sec, seed=0):
    """The world deleting itself (Ep6): a low, pulsing industrial tension drone; a dark fifth-less chord
    breathing on the beat (a slow pump, never a groove), a sub under it, and a dull metallic clank every
    bar (inharmonic partials, struck and choked), with a grinding noise band slowly rising. No melody."""
    r = np.random.default_rng(seed)
    t = _t(sec + 2)
    out = np.zeros(len(t))
    for m, a in ((D - 24, 0.5), (D - 23, 0.18), (D - 12, 0.22), (D - 6, 0.1)):     # a minor second and a tritone
        f = hz(m)
        out += a * (np.sin(2 * np.pi * f * t) + 0.25 * np.sign(np.sin(2 * np.pi * f * t)) * 0.3)
    pump = 0.55 + 0.45 * (1 - (t % BEAT) / BEAT) ** 2.5          # a slow pump on every beat
    out *= pump
    out += 0.45 * np.sin(2 * np.pi * hz(D - 36) * t)
    grind = np.convolve(r.standard_normal(len(t)), np.ones(40) / 40, "same")
    grind = grind - np.convolve(grind, np.ones(400) / 400, "same")   # a band of grinding noise
    out += 0.6 * grind * np.minimum(1, t / max(1.0, sec)) ** 1.5
    bar = BEAT * 4
    k = 0
    while k * bar < sec:
        n = int(0.6 * SR)
        x = np.arange(n) / SR
        clank = sum(np.sin(2 * np.pi * f * x) * np.exp(-x * d) for f, d in ((187, 9), (431, 14), (977, 22), (1613, 30)))
        place(out, clank * (0.25 + 0.05 * r.random()), k * bar + BEAT * 2, 0.5)
        k += 1
    out *= np.minimum(1, t / 1.0)
    return reverb(out, 2.4, 0.32, seed)[:int(sec * SR)]


def tremolo(sec, seed=0):
    """A faint, high dissonant string-synth tremolo (a cluster a semitone apart, bowed fast at ~9 Hz),
    swelling in slowly: dread under a calm voice."""
    t = _t(sec + 1)
    out = np.zeros(len(t))
    for m, a in ((D + 19, 0.5), (D + 20, 0.4), (D + 26, 0.25)):
        f = hz(m) * (1 + 0.003 * np.sin(2 * np.pi * 4.7 * t + m))
        ph = 2 * np.pi * np.cumsum(f) / SR
        out += a * (np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph))
    out *= 0.45 + 0.55 * np.abs(np.sin(2 * np.pi * 4.5 * t))       # the bow: ~9 strokes a second
    out *= np.minimum(1, t / max(0.5, sec * 0.6)) ** 1.5
    return reverb(out, 2.8, 0.45, seed)[:int(sec * SR)]


def taiko(r, root=D - 26, big=1.0):
    """A war drum: a deep skin (a pitch that drops), a hard slap on the hit, a short boom of air."""
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    f = hz(root) * (1 + 0.9 * np.exp(-t * 28))
    skin = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5.0)
    over = 0.45 * np.sin(2 * np.pi * np.cumsum(f * 2.31) / SR) * np.exp(-t * 12)
    slap = lowpass(r.standard_normal(n), 3200) * np.exp(-t * 30) * 1.1
    air = lowpass(r.standard_normal(n), 200) * np.exp(-t * 6.0) * 0.25
    return (skin + over + slap + air) * big * 0.8


def war_drums(sec, seed=0, tempo=148):
    """The chase in the movie's finale (the creator, 2026-11-27: no retro groove on the chase; keep the terror
    unbroken): driving cinematic percussion (taikos, war drums, mid toms, a snare rattle), a pulsing dark synth bass
    on sixteenths, and an urgent dissonant string ostinato (spiccato, a minor second and a tritone over D). No
    melody, no major chord. Weighted to the mids so it drives on a phone, not only in the sub."""
    r = np.random.default_rng(seed)
    out = np.zeros(int((sec + 2) * SR))
    six = 60 / tempo / 4
    pat = [1.0, 0, 0, 0.45, 0, 0, 0.8, 0, 0.9, 0, 0.4, 0, 0.7, 0.35, 0.55, 0.3]      # a war pattern on one bar
    tom = [0, 0, 0.5, 0, 0.6, 0, 0, 0.5, 0, 0.5, 0, 0.6, 0, 0, 0, 0]                 # mid toms between the hits
    i = 0
    while i * six < sec:
        at = i * six
        if pat[i % 16]:
            place(out, taiko(r, D - 26 + (5 if i % 16 in (12, 14) else 0), pat[i % 16]), at, 0.95)
        if tom[i % 16]:
            place(out, taiko(r, D - 14 + (2 if i % 8 > 3 else 0), tom[i % 16]), at, 0.5)
        n_ = int(0.09 * SR)                                     # the rattle: a dry snare brush on every sixteenth
        rat = r.standard_normal(n_)
        rat = (rat - lowpass(rat, 1800)) * env(n_, 0.001, 0.025)
        place(out, rat, at, 0.16 if i % 4 else 0.3)
        # the bass: a dark saw pulse on every sixteenth, accented on the beat, filter breathing per bar
        acc = 1.0 if i % 4 == 0 else 0.55
        nb = int(six * 0.9 * SR)
        b = saw(hz(D - 24 + (1 if (i // 16) % 4 == 3 else 0)), six * 0.9)
        b = lowpass(b, 380 + 500 * (0.5 + 0.5 * math.sin(2 * math.pi * i / 16))) * env(nb, 0.003, 0.08, 0.2, 0.02)
        place(out, b, at, 0.35 * acc)
        # the strings: spiccato, D / Eb / A-flat cluster, rising through the bar
        sm = [D, D + 1, D, D + 6][i % 4] + (12 if (i // 16) % 2 else 0)
        ns = int(six * 0.7 * SR)
        x = np.arange(ns) / SR
        ph = 2 * np.pi * hz(sm) * x
        s_ = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph) + 0.15 * np.sin(5 * ph))
        s_ = s_ * env(ns, 0.004, 0.05, 0.15, 0.02)
        place(out, s_, at, 0.34 + 0.08 * (i % 4 == 0))
        i += 1
    return reverb(out, 1.8, 0.28, seed)[:int(sec * SR)]


def void_surge(sec, seed=0, tempo=112, rise_over=None):
    """The movie's FINALE 2/5 (the creator, 2026-11-29: no chiptune under Null; the dread of 1/5 carried
    straight on): heavy cinematic percussion (big taikos on a slow, lopsided war pattern, toms, a low metal
    clang on each bar), a sub-bass that rises and distorts more and more over `rise_over` seconds (default: the whole
    cue), and a glitch storm on top (bit-crushed crackle, stuttering bursts). No melody. Mid-weighted like
    war_drums so it drives under keep_under's cap."""
    r = np.random.default_rng(seed)
    n = int((sec + 2) * SR)
    out = np.zeros(n)
    rise = rise_over or sec
    six = 60 / tempo / 4
    pat = [1.0, 0, 0, 0, 0, 0, 0.7, 0, 0.85, 0, 0, 0.45, 0, 0, 0.6, 0.4]
    tom = [0, 0, 0.45, 0, 0.5, 0, 0, 0, 0, 0.5, 0, 0, 0.55, 0, 0, 0]
    i = 0
    while i * six < sec:
        at = i * six
        if pat[i % 16]:
            place(out, taiko(r, D - 27, pat[i % 16] * 1.15), at, 1.0)
        if tom[i % 16]:
            place(out, taiko(r, D - 15 + (1 if i % 32 > 15 else 0), tom[i % 16]), at, 0.55)
        if i % 16 == 0:                                         # a low anvil clang on each bar (metal, not a ding)
            m_ = int(0.7 * SR)
            x = np.arange(m_) / SR
            cl = sum(a * np.sin(2 * np.pi * hz(D - 5) * k_ * x) for k_, a in ((1, 1), (2.76, 0.5), (5.4, 0.25)))
            cl = cl * np.exp(-x * 7) + lowpass(r.standard_normal(m_), 2500) * np.exp(-x * 40) * 0.6
            place(out, cl, at, 0.22)
        i += 1
    x = _t(sec + 2)
    g = np.minimum(1, x / rise)
    # the sub: D an octave and a fifth down, bending up a semitone, driven harder as it rises (the distortion)
    f = hz(D - 36) * (1 + 0.06 * g)
    ph = 2 * np.pi * np.cumsum(f) / SR
    sub = np.sin(ph) + 0.5 * np.sin(2 * ph + 0.3)
    drive = 1.5 + 7.0 * g ** 1.5
    sub = np.tanh(sub * drive) / np.tanh(drive)
    sub = lowpass(sub, 700) * (0.25 + 0.75 * g ** 1.2)
    out += sub * 0.55
    # the glitch storm: crushed crackle that thickens, and stuttering bursts
    cr = (r.random(len(x)) < 0.0009 + 0.004 * g) * r.uniform(-1, 1, len(x))
    cr = cr - lowpass(cr, 1200)
    out += np.round(cr * 6) / 6 * 0.45
    t_ = 0.3
    while t_ < sec:
        m_ = int(r.uniform(0.04, 0.12) * SR)
        seg = r.standard_normal(m_)
        seg = np.repeat(seg[::int(r.integers(6, 24))], int(r.integers(6, 24)))[:m_]        # bit-crushed hold
        seg = (seg - lowpass(seg, 900)) * env(len(seg), 0.002, 0.03, 0.3, 0.01)
        for k_ in range(int(r.integers(1, 4))):                                         # a stutter
            place(out, seg, t_ + k_ * len(seg) / SR, 0.18 * (0.4 + 0.6 * min(1, t_ / rise)))
        t_ += r.uniform(0.35, 0.9)
    return reverb(out, 2.2, 0.3, seed)[:int(sec * SR)]


CUES = {"drone": drone, "memory": memory, "theme_soft": theme_soft, "chase": chase, "null": null_theme, "theme_full": theme_full,
        "dread": dread, "bounce": bounce, "curious": curious, "deleted": deleted, "industrial": industrial,
        "tremolo": tremolo, "war_drums": war_drums, "void_surge": void_surge}


def render(cue, sec, seed=0, hard_end=False, offset=0.0, open_tail=False, **kw):
    """offset: the cue as it goes on `offset` seconds in (the next chapter carrying on the last one's cue: the
    same seed, the same level, no new start). open_tail: no fade at the end (the next chapter carries it on)."""
    x = CUES[cue](sec + offset, seed, **kw)
    o = int(round(offset * SR))
    m = (np.max(np.abs(x[:o])) if o else 0) or None   # carrying on: the level of the part already heard
    x = x[o:].copy()
    if not open_tail:
        fade = int((0.012 if hard_end else min(0.4, sec / 4)) * SR)   # hard_end: cut dead (a gag's silence)
        if fade:
            x[-fade:] *= np.linspace(1, 0, fade)
    if not o:
        x[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
    m = m or np.max(np.abs(x)) or 1
    return x / m * 0.9


if __name__ == "__main__":
    import sys
    import soundfile as sf
    out = sys.argv[1] if len(sys.argv) > 1 else "build/music_demo.wav"
    parts = [render(c, s) for c, s in (("theme_soft", 9), ("chase", 8), ("null", 7), ("theme_full", 5))]
    gap = np.zeros(int(0.5 * SR))
    demo = np.concatenate(sum(([p, gap] for p in parts), []))
    sf.write(out, np.stack([demo, demo], 1).astype(np.float32), SR)
    print("wrote", out, round(len(demo) / SR, 1), "s")


# ------------------------------------------------------------- the movie's FINALE 3/5 (added; nothing above changed)

def piano(m, sec=3.0, vel=1.0):
    """A soft felt piano note: a few slightly stretched partials, each dying at its own rate, a hammer's thud and a
    little detune between the strings of a unison."""
    x = _t(sec)
    f = hz(m)
    out = np.zeros(len(x))
    for k, a in ((1, 1.0), (2, 0.42), (3, 0.2), (4, 0.11), (5, 0.06), (6, 0.03)):
        fk = f * k * (1 + 0.0004 * k * k)                       # string stiffness: partials a hair sharp
        dec = 2.6 / (1 + 0.5 * k) * (220 / max(110, f)) ** 0.35
        for det in (-0.6, 0.6):                                  # two strings, a beat between them
            out += a * 0.5 * np.sin(2 * np.pi * (fk + det * 0.15 * k) * x) * np.exp(-x / dec)
    n = int(0.012 * SR)
    thud = np.zeros(len(x))
    thud[:n] = np.random.default_rng(int(m)).standard_normal(n) * np.linspace(1, 0, n) * 0.25
    out = lowpass(out + lowpass(thud, 900), 2200 + 2400 * vel)
    e = np.minimum(1, x / 0.004)
    r = int(0.08 * SR)
    if len(x) > r:
        e[-r:] *= np.linspace(1, 0, r)
    return out * e * 0.4 * vel


def lament(sec, seed=0, chord_at=None, start_at=0.0):
    """The finale's mourning (3/5: the eye, the copies, the apology): a stark solo piano in D minor, a few notes
    and a lot of air, a faint crystalline room tone (glassy partials breathing high up). chord_at: one low resonant
    chord held from there (the copies stop smiling), the melody stopping for it. No beat."""
    r = np.random.default_rng(seed)
    out = np.zeros(int((sec + 4) * SR))
    x = _t(sec + 4)
    # the room: two glassy tones far up, breathing very slowly, and the faintest air
    room = (np.sin(2 * np.pi * hz(D + 31) * x) + 0.6 * np.sin(2 * np.pi * hz(D + 38) * x * 1.0007))
    room *= (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * x + seed)) * 0.025
    out += room + lowpass(r.standard_normal(len(x)), 5000) * 0.004
    # the melody: D minor, falling; long gaps; the left hand's low D and A under it
    phrase = [(D + 12, 0.0, 0.8), (D + 10, 1.25, 0.65), (D + 8, 2.5, 0.6), (D + 7, 3.4, 0.7), (D + 5, 4.9, 0.55),
              (D + 3, 6.3, 0.6), (D + 5, 7.6, 0.5), (D + 2, 8.8, 0.65), (D, 10.6, 0.7), (D + 7, 12.4, 0.45),
              (D + 5, 13.6, 0.5), (D + 3, 15.0, 0.55), (D + 2, 16.7, 0.5)]
    lows = [(D - 24, 0.0), (D - 19, 2.5), (D - 22, 4.9), (D - 24, 7.6), (D - 17, 10.6), (D - 22, 13.6)]
    stop = chord_at if chord_at is not None else 1e9
    for m, at, v in phrase:
        at += start_at
        if 0 <= at < min(sec, stop - 0.3):
            place(out, piano(m, 3.5, v), at, 1.0)
    for m, at in lows:
        at += start_at
        if 0 <= at < min(sec, stop - 0.3):
            place(out, piano(m, 4.0, 0.55), at, 0.8)
    if chord_at is not None and chord_at < sec:
        for m, v in ((D - 24, 0.9), (D - 12, 0.6), (D - 9, 0.45), (D - 5, 0.4), (D, 0.3)):
            place(out, piano(m, max(2.0, sec - chord_at + 2), v), chord_at, 1.0)
    return reverb(out, 3.2, 0.42, seed)[:int(sec * SR)]


def tension_rise(sec, seed=0):
    """Patch's discovery (3/5): a quiet dark synth drone that rises (a minor-second cluster on D, opening up and
    getting brighter), Null's swarm humming far off under it (a beating low buzz, softly granular). No beat."""
    r = np.random.default_rng(seed)
    x = _t(sec + 2)
    g = np.minimum(1, x / max(1.0, sec))
    out = np.zeros(len(x))
    for m, a in ((D - 24, 0.5), (D - 12, 0.3), (D - 11, 0.18), (D - 5, 0.14)):
        for det in (-0.07, 0.06):
            out += a * saw(hz(m + det), sec + 2)[:len(x)]
    out = lowpass(out, 500) * (0.3 + 0.7 * g ** 1.4)
    bright = lowpass(saw(hz(D + 1), sec + 2)[:len(x)], 2500) * g ** 3 * 0.05
    swarm = np.sin(2 * np.pi * 55 * x) * (0.5 + 0.5 * np.sin(2 * np.pi * 7.3 * x)) * 0.0
    for k in range(6):                                         # the swarm: many low buzzes beating against each other
        fk = 60 + r.uniform(-4, 4)
        swarm += np.sign(np.sin(2 * np.pi * fk * x + r.uniform(0, 6))) * 0.04
    swarm = lowpass(swarm, 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * x))
    out = out + bright + swarm
    return reverb(out, 2.6, 0.35, seed)[:int(sec * SR)]


def abyss(sec, seed=0):
    """The bottomless pit (3/5's end, carried into 4/5): a low dark sub-drone, a slow beating between two subs, a
    hollow wind tone far above it. Pass open_tail when the next chapter carries it on."""
    x = _t(sec + 2)
    sub = np.sin(2 * np.pi * hz(D - 38) * x) + 0.7 * np.sin(2 * np.pi * hz(D - 38) * 1.012 * x)
    mid = lowpass(saw(hz(D - 26), sec + 2)[:len(x)] + saw(hz(D - 25.9), sec + 2)[:len(x)], 300) * 0.25
    air = lowpass(np.random.default_rng(seed).standard_normal(len(x)), 900) * 0.05
    air *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * x)
    out = (0.6 * sub + mid + air) * np.minimum(1, x / 1.2)
    return reverb(out, 3.5, 0.3, seed)[:int(sec * SR)]


CUES.update({"lament": lament, "tension_rise": tension_rise, "abyss": abyss})


# ------------------------------------------------------------- the movie's FINALE 4/5 (added; nothing above changed)

def strings(chord, sec, bright=1.0, attack=None, vib=0.005):
    """A warm string section: detuned saws per note with a slow, slightly uneven vibrato, a soft bow attack and a
    rounded top (bright moves the cutoff)."""
    x = _t(sec)
    out = np.zeros(len(x))
    for i, m in enumerate(chord):
        for k, det in enumerate((-0.09, -0.02, 0.04, 0.1)):
            v = 1 + vib * np.sin(2 * np.pi * (5.1 + 0.37 * k + 0.21 * i) * x + 1.7 * k + i)
            ph = np.cumsum(hz(m + det) * v) / SR
            out += 2 * (ph % 1.0) - 1
    out = lowpass(out, 900 + 1900 * bright) / (len(chord) * 4)
    a = attack if attack is not None else min(1.2, sec / 3)
    return out * env(len(x), a, 10, 1.0, min(0.9, sec / 3))


def cello_pulse(m, sec, rate=1.55):
    """Low cellos bowing a pulse (heartbeat-tight): short swelled strokes on one note, an octave doubled."""
    x = _t(sec)
    out = np.zeros(len(x))
    stroke = strings([m, m - 12], 1 / rate * 0.9, bright=0.25, attack=0.06, vib=0.003)
    n = len(stroke)
    sh = np.sin(np.linspace(0, np.pi, n)) ** 0.7
    at = 0.0
    while at < sec:
        place(out, stroke * sh, at, 1.0)
        at += 1 / rate
    return out


def sacrifice(sec, seed=0, cellos_at=None, strings_at=None, swell_at=None, peak_at=None):
    """The Noob's choice (4/5): a tender solo felt piano (D minor, sparse) from "Steve, remember..."; pulsing low
    cellos from Steve's "Don't-" through his dive; warm strings swelling in under the embrace and the fall; a choral
    pad and the strings climbing into one radiant, held D major chord at `swell_at`, a pure harmonic shimmer
    growing on it to `peak_at` (the light). No beat, no chime."""
    r = np.random.default_rng(seed)
    L = sec + 4
    out = np.zeros(int(L * SR))
    ca = cellos_at if cellos_at is not None else 1e9
    sa = strings_at if strings_at is not None else 1e9
    wa = swell_at if swell_at is not None else 1e9
    pk = peak_at if peak_at is not None else sec
    # the piano: a falling phrase, then the same notes turned upward (his hope) once the strings come
    phrase = [(D + 9, 0.0, 0.55), (D + 7, 1.4, 0.5), (D + 5, 2.9, 0.5), (D + 4, 4.2, 0.45), (D + 2, 5.6, 0.5),
              (D + 5, 7.3, 0.45), (D + 4, 8.6, 0.42), (D, 10.4, 0.5), (D + 2, 12.2, 0.45), (D + 5, 13.6, 0.5),
              (D + 9, 15.1, 0.5), (D + 7, 16.8, 0.45), (D + 9, 18.4, 0.5), (D + 12, 20.2, 0.55), (D + 14, 22.0, 0.5),
              (D + 16, 23.6, 0.55)]
    lows = [(D - 24, 0.0), (D - 19, 2.9), (D - 22, 5.6), (D - 26, 8.6), (D - 17, 12.2), (D - 22, 15.1),
            (D - 19, 18.4), (D - 24, 22.0)]
    for m, at, v in phrase:
        if at < min(sec, wa - 0.2):
            place(out, piano(m, 3.5, v), at, 1.0)
    for m, at in lows:
        if at < min(sec, wa - 0.2):
            place(out, piano(m, 4.0, 0.5), at, 0.8)
    # the cellos: a pulse on D, then on Bb, tightening (faster) toward the dive; out under the strings
    if ca < sec:
        c_end = min(sec, sa + 2.0)
        n1 = c_end - ca
        cp = cello_pulse(D - 24, n1, rate=1.45) * np.linspace(0.6, 1.0, int(n1 * SR)) ** 1.2
        cp[-int(min(1.5, n1 / 3) * SR):] *= np.linspace(1, 0, int(min(1.5, n1 / 3) * SR))
        place(out, cp, ca, 0.55)
    # the strings: Bb - F - G minor - A, each ~2.4 s, swelling; then D major held from the swell
    if sa < sec:
        prog = [[D - 4, D + 2, D + 5], [D - 9, D - 5, D], [D - 7, D - 2, D + 2], [D - 5, D - 1, D + 4]]
        at, i = sa, 0
        while at < min(sec, wa) - 0.3:
            dur = min(2.6, wa - at) + 0.5
            g = 0.5 + 0.5 * min(1, (at - sa) / max(1.0, wa - sa))
            place(out, strings(prog[i % 4], dur, bright=0.6 + 0.3 * g, attack=0.9), at, 0.55 * g)
            place(out, strings([prog[i % 4][0] - 12], dur, bright=0.3, attack=0.9), at, 0.35 * g)
            at += 2.4
            i += 1
    if wa < sec:
        n = sec - wa + 3
        maj = [D - 24, D - 12, D - 5, D, D + 4, D + 7, D + 12]
        cres = np.minimum(1, _t(n) / max(0.5, pk - wa)) ** 1.5
        place(out, strings(maj, n, bright=1.1, attack=0.6) * (0.55 + 0.45 * cres), wa, 0.8)
        place(out, choir([D + 4, D + 7, D + 12, D + 16], n) * (0.4 + 0.6 * cres), wa - 0.4, 0.55)
        # the pure harmonic swell: the chord's high partials blooming as the light builds
        x = _t(n)
        sh = np.zeros(len(x))
        for k, m in enumerate((D + 24, D + 28, D + 31, D + 36)):
            sh += np.sin(2 * np.pi * hz(m) * x + k) * (0.5 + 0.5 * np.sin(2 * np.pi * (0.7 + 0.2 * k) * x))
        place(out, sh * cres ** 2 * 0.05, wa, 1.0)
    out += lowpass(r.standard_normal(len(out)), 4000) * 0.002
    return reverb(out, 3.0, 0.4, seed)[:int(sec * SR)]


def chimes(sec, seed=0, density=1.1):
    """Gentle wind chimes: small tuned bells (D major pentatonic, high), struck in loose clusters by the breeze."""
    r = np.random.default_rng(seed)
    out = np.zeros(int((sec + 3) * SR))
    notes = [D + 24, D + 26, D + 28, D + 31, D + 33, D + 36]
    at = r.uniform(0.1, 0.6)
    while at < sec:
        for j in range(r.integers(1, 4)):
            m = notes[r.integers(len(notes))]
            x = _t(2.2)
            b = (np.sin(2 * np.pi * hz(m) * x) + 0.35 * np.sin(2 * np.pi * hz(m) * 2.76 * x) * np.exp(-x / 0.25))
            place(out, b * np.exp(-x / 0.9) * r.uniform(0.25, 0.6), at + j * r.uniform(0.06, 0.18), 1.0)
        at += r.exponential(1 / density) + 0.25
    return out[:int(sec * SR)]


def restoration(sec, seed=0, fade_at=None):
    """The world restored (4/5's end): radiant warm strings in D major (D - G - Bm - A - D, slow), a piano's bright
    broken chords, gentle wind chimes; from `fade_at` it all fades out completely (the meadow's quiet left)."""
    L = sec + 3
    out = np.zeros(int(L * SR))
    prog = [[D - 12, D - 5, D, D + 4, D + 9], [D - 17, D - 5, D - 1, D + 2, D + 7], [D - 15, D - 3, D + 2, D + 6],
            [D - 9, D - 3, D + 1, D + 4], [D - 12, D - 5, D, D + 4, D + 12]]
    at, i = 0.0, 0
    while at < sec:
        dur = 3.4
        place(out, strings(prog[min(i, 4)], dur + 0.7, bright=1.0, attack=0.5 if i else 0.25), at, 0.7)
        for k, m in enumerate(sorted(prog[min(i, 4)])[1:]):
            place(out, piano(m + 12, 2.5, 0.35), at + 0.35 * k, 0.6)
        at += dur
        i += 1
    place(out, chimes(sec, seed + 3), 0.4, 0.5)
    out = reverb(out, 2.8, 0.38, seed)[:int(sec * SR)]
    if fade_at is not None and fade_at < sec:
        f0 = int(fade_at * SR)
        out[f0:] *= np.linspace(1, 0, len(out) - f0) ** 1.6
    return out


CUES.update({"sacrifice": sacrifice, "restoration": restoration})


# ------------------------------------------------------------- the movie's FINALE 5/5 (added; nothing above changed)

def brass(chord, sec, bright=1.0, attack=0.12, swell=False, detune=0.05):
    """A horn section: each note two detuned saws through a filter that opens as the note is blown (the brassy
    bite), a slow vibrato, a soft round top. swell: the whole note grows (a held crescendo) instead of a blown
    attack and a gentle settle."""
    x = _t(sec)
    out = np.zeros(len(x))
    for i, m in enumerate(chord):
        for k, det in enumerate((-detune, detune)):
            v = 1 + 0.004 * np.sin(2 * np.pi * (4.8 + 0.4 * k + 0.2 * i) * x + i + k)
            ph = np.cumsum(hz(m + det) * v) / SR
            out += 2 * (ph % 1.0) - 1
    out /= len(chord) * 2
    # the filter opens on the attack (blocks), and a little more with the swell
    blow = np.minimum(1, x / max(0.02, attack))
    lvl = (np.minimum(1, x / max(0.3, sec * 0.9)) ** 1.5) if swell else (0.75 + 0.25 * np.exp(-x / 0.4))
    cut = (350 + 1900 * bright * blow * (0.6 + 0.4 * lvl))
    y = np.zeros_like(out)
    blk = int(0.04 * SR)
    for i in range(0, len(out), blk):
        a0 = max(0, i - blk)
        seg = lowpass(out[a0:i + 2 * blk], float(cut[min(i, len(cut) - 1)]))
        y[i:i + blk] = seg[i - a0:i - a0 + len(y[i:i + blk])]
    e = np.minimum(1, x / max(0.02, attack)) * lvl
    r = int(min(0.4, sec / 4) * SR)
    if r:
        e[-r:] *= np.linspace(1, 0, r)
    return y * e


def timpani(m, vel=1.0, sec=2.2):
    """A timpani stroke: a pitched membrane (slightly falling, a couple of inharmonic modes) and a felt thump."""
    x = _t(sec)
    f = hz(m) * (1 + 0.03 * np.exp(-x * 12))
    out = sum(a * np.sin(2 * np.pi * np.cumsum(f * k) / SR) * np.exp(-x / d)
              for k, a, d in ((1.0, 1.0, 0.9), (1.5, 0.35, 0.4), (1.98, 0.2, 0.25)))
    th = lowpass(np.random.default_rng(int(m)).standard_normal(len(x)), 400) * np.exp(-x / 0.04) * 0.6
    return (out + th) * vel * 0.5


def cymbal_swell(sec):
    """A suspended cymbal rolled with mallets: a hiss of metal growing to the hit, then ringing away."""
    x = _t(sec + 2.5)
    r = np.random.default_rng(7)
    n = r.standard_normal(len(x))
    hi = n - lowpass(n, 3000)
    g = np.where(x < sec, (x / max(0.1, sec)) ** 2.5, np.exp(-(x - sec) / 0.9))
    return hi * g * 0.35


def guitar(m, sec=1.6, vel=0.8):
    """A nylon-string acoustic guitar note (Karplus-Strong: a noise burst through a short, damped delay line),
    a soft thumb pluck and a warm body."""
    f = hz(m)
    n = int(sec * SR)
    p = max(2, int(round(SR / f)))
    r = np.random.default_rng(int(m * 7))
    buf = lowpass(r.standard_normal(p * 4), 3000 + 2500 * vel)[:p]
    out = np.zeros(n)
    out[:p] = buf
    damp = 0.4985 - 0.0012 * max(0, (m - 60) / 12)
    for i in range(p, n, p):                      # vectorised per period: y[i] = damp * (y[i-p] + y[i-p+1])
        prev = out[i - p:i]
        nxt = np.concatenate([prev[1:], prev[-1:]])
        k = min(p, n - i)
        out[i:i + k] = (damp * (prev + nxt))[:k]
    body = lowpass(out, 2800)
    e = np.minimum(1, _t(sec) / 0.002)
    rr = int(0.05 * SR)
    e[-rr:] *= np.linspace(1, 0, rr)
    return body * e * vel * 0.9


def rescue(sec, seed=0, dive_at=None, catch_at=None, land_at=None):
    """Patch's rescue (5/5, the creator's "animated feature climax"): from his resolve, low strings driving a
    rising D minor ostinato with timpani; from `dive_at` the horns call (the series motif, heroic) over it, climbing,
    a cymbal rolling up to `catch_at`; at the catch a full triumphant tutti in D major (horns, strings, choir,
    timpani, the cymbal crashing), the horns' theme soaring over the carry; from `land_at` it all settles into one
    warm held D major chord and fades. No synth, no beat, no arcade anything."""
    da = dive_at if dive_at is not None else 1.5
    ca = catch_at if catch_at is not None else sec * 0.45
    la = land_at if land_at is not None else sec * 0.85
    L = sec + 4
    out = np.zeros(int(L * SR))
    # the ostinato: eighth notes on D (then Bb, C, D), low strings, tightening; to the catch
    step = 0.21
    roots = [D - 24, D - 24, D - 28, D - 26]
    at, i = 0.0, 0
    while at < ca - 0.05:
        bar = int(at / (step * 8))
        m = roots[bar % 4]
        acc = 1.0 if i % 4 == 0 else 0.7
        grow = 0.45 + 0.55 * min(1, at / max(0.5, ca))
        place(out, strings([m, m + 12], step * 1.1, bright=0.35, attack=0.02, vib=0.002), at, 0.55 * acc * grow)
        at += step
        i += 1
    for k in np.arange(0.0, ca - 0.3, step * 4):                  # the timpani on the downbeats, building
        place(out, timpani(D - 24, 0.5 + 0.5 * min(1, k / max(0.5, ca))), k, 0.7)
    # the horns' call: the motif, up a fourth each time (heroic), from the dive
    call = [(0, 0.0, 0.5), (3, 0.42, 0.3), (7, 0.63, 0.9), (5, 1.55, 0.3), (7, 1.85, 1.0)]
    for rep, base in enumerate((D - 12, D - 7)):
        t0 = da + rep * 2.2
        if t0 > ca - 1.0:
            break
        for iv, off, d in call:
            if t0 + off < ca - 0.1:
                place(out, brass([base + iv, base + iv - 12], d + 0.15, bright=0.8, attack=0.08), t0 + off, 0.5)
    # the strings swelling under the calls, the cymbal rolling up to the catch
    if da < ca:
        place(out, strings([D - 12, D - 7, D - 3], ca - da + 0.3, bright=0.6, attack=ca - da), da, 0.35)
        cs = min(2.5, ca - da)
        place(out, cymbal_swell(cs), ca - cs, 0.8)
    # the catch: the tutti (D major), the horn theme soaring over the carry
    hold = max(1.0, la - ca)
    maj = [D - 24, D - 12, D - 5, D, D + 4, D + 7]
    place(out, brass([D - 12, D - 5, D, D + 4], hold + 0.6, bright=1.1, attack=0.05), ca, 0.9)
    place(out, strings(maj, hold + 1.0, bright=1.2, attack=0.08), ca, 1.05)
    place(out, choir([D, D + 4, D + 7, D + 12], hold + 1.0), ca - 0.2, 0.45)
    for k, v in ((0.0, 1.0), (0.21, 0.6), (0.42, 0.8)):
        place(out, timpani(D - 24, v), ca + k, 1.3)
    theme = [(D + 7, 0.0, 0.9), (D + 9, 0.9, 0.45), (D + 11, 1.35, 0.45), (D + 12, 1.8, 1.4), (D + 14, 3.3, 0.6),
             (D + 12, 3.9, 0.5), (D + 11, 4.4, 0.5), (D + 9, 4.9, 0.9), (D + 7, 5.9, 1.6)]
    for m, off, d in theme:
        if ca + off < la - 0.2:
            place(out, brass([m - 12, m - 24], d + 0.2, bright=0.9, attack=0.06), ca + off, 0.45)
    for k in np.arange(ca + 1.6, la - 0.5, 1.6):                  # the ostinato's pulse carried in the cellos, lighter
        place(out, strings([D - 24, D - 12], 0.8, bright=0.3, attack=0.05), k, 0.3)
    # the landing: the warm settle
    if la < sec:
        place(out, strings([D - 12, D - 5, D, D + 4, D + 9], sec - la + 2.5, bright=0.7, attack=0.6), la - 0.3, 0.5)
        place(out, choir([D + 4, D + 9], sec - la + 2.0), la - 0.2, 0.2)
    out = reverb(out, 2.4, 0.3, seed)[:int(sec * SR)]
    if la < sec:
        f0 = int((la + 0.4) * SR)
        if f0 < len(out):
            out[f0:] *= np.linspace(1, 0, len(out) - f0) ** 1.4
    return out


def meadow_warm(sec, seed=0, fade_at=None, cello_end=None, start_at=0.0):
    """The meadow after the rescue (5/5): a warm fingerpicked nylon guitar (D - A/C# - Bm - G, slow arpeggios), a
    soft piano answering with a simple motif, a cushion of strings far back. From `fade_at` it trails off: the
    guitar and piano stop and one hollow low cello note (D) is left, sustained, dying away by `cello_end`.
    start_at: where in the pattern it begins (a reprise)."""
    L = sec + 4
    out = np.zeros(int(L * SR))
    fa = fade_at if fade_at is not None else 1e9
    prog = [[D - 24, D - 12, D - 5, D, D + 4], [D - 27, D - 15, D - 8, D + 4, D + 9], [D - 25, D - 13, D - 6, D + 2, D + 6],
            [D - 29, D - 17, D - 10, D + 2, D + 7]]
    bar = 2.4
    pat = [0, 2, 3, 4, 2, 3, 1, 3]                                  # a travis-ish arpeggio, 8 notes a bar
    at = -start_at
    i = 0
    while at < min(sec, fa - 0.1):
        ch = prog[i % 4]
        for j, idx in enumerate(pat):
            tt = at + j * bar / 8 + (0.012 if j % 2 else 0.0)
            if 0 <= tt < min(sec, fa - 0.1):
                place(out, guitar(ch[idx], 1.8, 0.75 if j == 0 else 0.5), tt, 0.5)
        place(out, strings(ch[1:4], bar + 0.6, bright=0.45, attack=0.8), max(0.0, at), 0.13) if at + bar > 0 else None
        at += bar
        i += 1
    motif = [(D + 12, 1.2), (D + 14, 1.8), (D + 16, 2.4), (D + 14, 3.6), (D + 9, 4.8), (D + 11, 6.0), (D + 12, 6.6),
             (D + 7, 7.2), (D + 9, 9.6), (D + 12, 10.8), (D + 14, 11.4), (D + 16, 12.0), (D + 19, 13.2), (D + 16, 14.4)]
    for m, mt in motif:
        tt = mt - start_at
        if 0 <= tt < min(sec, fa - 0.4):
            place(out, piano(m, 3.0, 0.45), tt, 0.5)
    if fa < sec:
        ce = cello_end if cello_end is not None else min(sec, fa + 4.0)
        n = max(0.5, ce - fa)
        c = strings([D - 24], n + 0.5, bright=0.22, attack=0.9, vib=0.004)
        c = c[:int((n + 0.5) * SR)]
        c *= np.linspace(1, 0, len(c)) ** 1.2
        place(out, c, fa - 0.3, 0.6)
        # what was already ringing dies away under it
        f0 = int(fa * SR)
        out[f0:f0 + int(1.2 * SR)] *= np.linspace(1, 0.25, len(out[f0:f0 + int(1.2 * SR)]))
    out = reverb(out, 2.2, 0.28, seed)[:int(sec * SR)]
    return out


CUES.update({"rescue": rescue, "meadow_warm": meadow_warm})


# ------------------------------------------------------------- the movie's Ep0 v7 (added; nothing above changed)
# The creator, 2026-12-04: one musical spine in the opening's key (D minor): the opening motif, a driving chase in
# the same key (no rattle, no clicks, no dissonant cluster) that stops dead on a downbeat, one deep drone under the
# void's voice, and a soft piano reprise of the opening's warm chord in the morning.

def chase_dm(sec, seed=0, tempo=144, pickup=None, end_at=None):
    """The BTools escape: taikos and mid toms on a driving pattern, a dark saw bass on eighths following the
    opening's roots (Dm Dm Bb C), the opening motif (D F A G F E) as a soft plucked ostinato over it, a low string
    pad on the chord. pickup: seconds of tom pickup before the first downbeat (the cue starts there). end_at: cue
    time of the final downbeat: one short low hit there and everything stops dead (a 15 ms fade, no tail)."""
    r = np.random.default_rng(seed)
    beat = 60 / tempo
    e8 = beat / 2
    p = beat if pickup is None else pickup
    out = np.zeros(int((sec + 2) * SR))
    stop = end_at if end_at is not None else sec
    # the pickup: two rising toms into the downbeat
    for k, at in enumerate((p - e8, p - e8 / 2)):
        if at >= 0:
            place(out, taiko(r, D - 16 + 3 * k, 0.55 + 0.15 * k), at, 0.5)
    roots = [0, 0, -4, -2]                                      # Dm Dm Bb C
    pat = [1.0, 0, 0.5, 0, 0.8, 0.35, 0.5, 0]                   # taiko on eighths, one bar
    tom = [0, 0.4, 0, 0.45, 0, 0, 0.5, 0.55]
    i = 0
    while p + i * e8 < stop - 1e-6:
        at = p + i * e8
        bar = i // 8
        root = roots[bar % 4]
        k8 = i % 8
        lift = min(1.0, 0.8 + 0.05 * bar)                        # a little more drive each bar
        if pat[k8]:
            place(out, taiko(r, D - 26 + root, pat[k8] * lift), at, 0.9)
        if tom[k8]:
            place(out, taiko(r, D - 14 + root + (2 if k8 > 4 else 0), tom[k8]), at, 0.55)
        # the bass: a dark saw on every eighth, the root, the octave on the off-beats of beat 4
        m = D - 24 + root + (12 if k8 == 7 else 0)
        nb = int(e8 * 0.85 * SR)
        bline = lowpass(saw(hz(m), e8 * 0.85), 420 + 160 * (k8 == 0)) * env(nb, 0.004, 0.12, 0.35, 0.02)
        place(out, bline, at, 0.42 if k8 % 2 == 0 else 0.3)
        # the motif: soft plucks on the eighths, the opening's own notes over the root
        mo = (MOTIF + [0, -2])[k8]
        place(out, soft_pluck(D + 12 + mo, 0.3), at, 0.2)
        # spiccato low strings on the eighths (root and fifth, consonant): the drive a phone speaker can carry
        sm = D - 12 + root + (7 if k8 % 2 else 0)
        ns = int(e8 * 0.6 * SR)
        xs = np.arange(ns) / SR
        ph = 2 * np.pi * hz(sm) * xs
        st = (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph) + 0.2 * np.sin(4 * ph)) * env(ns, 0.006, 0.06, 0.12, 0.02)
        place(out, st, at, 0.32 + 0.08 * (k8 == 0))
        i += 1
    # a low string pad on each bar's chord (the opening's timbre family, darker)
    nbars = int(np.ceil((stop - p) / (8 * e8)))
    for bar in range(nbars):
        root = roots[bar % 4]
        chord = [D - 12 + root, D - 5 + root, D - 12 + root + (3 if root == 0 else 4)]   # Dm, Bb, C
        place(out, pad(chord, 8 * e8 + 0.3), p + bar * 8 * e8, 0.35)
    out = reverb(out, 1.4, 0.22, seed)
    # stop dead on the downbeat, then the one final hit (short, low)
    cut = int(stop * SR)
    f = int(0.015 * SR)
    out[cut - f:cut] *= np.linspace(1, 0, f)
    out[cut:] = 0.0
    if end_at is not None:
        hit = taiko(r, D - 26, 1.2)[:int(0.55 * SR)]
        hit = lowpass(hit, 900)
        hit[-int(0.2 * SR):] *= np.linspace(1, 0, int(0.2 * SR)) ** 2
        b_ = lowpass(saw(hz(D - 24), 0.45), 300) * env(int(0.45 * SR), 0.004, 0.15, 0.0, 0.15)
        place(out, hit, stop, 0.4)                                 # at the groove's level: "Oh!" lands on it
        place(out, b_, stop, 0.2)
    return out[:int(sec * SR)]


def null_drone(sec, seed=0, swell_over=3.0, steady=False, carve_db=0.0):
    """The void's voice (Ep0 v7): one deep drone in D: a sub D (two sines a hair apart: a slow beat), a low brass
    fifth (D, A) and its octave swelling in over `swell_over` seconds, then held, breathing. No beat, no hits.
    steady (Ep0 v8): held dead level once in (no breathing). carve_db (Ep0 v8): a broad dip at 180-600 Hz (e.g. -3)
    so a voice cuts through the drone without the drone's level moving."""
    x = _t(sec + 2)
    g = np.minimum(1, x / max(0.1, swell_over)) ** (1.0 if steady else 1.6)
    if steady:
        # Ep0 v8: the sub chord in 45-90 Hz (A1 55 Hz, D2 73 Hz), pure and beat-free (no detuned partner, the brass
        # in tune with it), and more of the low brass's own harmonics (what a phone plays) over it
        sub = np.sin(2 * np.pi * hz(D - 29) * x) * 0.45 + np.sin(2 * np.pi * hz(D - 24) * x) * 0.45
        sub2 = 0.0
        br = brass([D - 24, D - 17], sec + 2, bright=0.85, attack=0.3, detune=0.0)
        br2 = brass([D - 12, D - 5], sec + 2, bright=0.7, attack=0.3, detune=0.0) * 0.55
    else:
        beat = 0.6
        sub = (np.sin(2 * np.pi * hz(D - 36) * x) + beat * np.sin(2 * np.pi * hz(D - 36) * 1.006 * x)) * 0.55
        sub2 = np.sin(2 * np.pi * hz(D - 24) * x) * 0.35
        br = brass([D - 24, D - 17], sec + 2, bright=0.55, attack=0.3)      # held (the swell is g, below)
        br2 = brass([D - 12], sec + 2, bright=0.4, attack=0.3) * 0.35
    breathe = 1.0 if steady else 0.85 + 0.15 * np.sin(2 * np.pi * 0.11 * x + seed)
    out = (sub + sub2) * g + (br + br2) * (2.2 if steady else 1.6) * g * breathe
    out = reverb(out, 3.0, 0.3, seed)[:int(sec * SR)]
    if steady:                                   # the brass voices' slow beating levelled out: a dead-level hold
        w = int(0.4 * SR)
        c = np.concatenate([[0.0], np.cumsum(out ** 2)])
        i0 = np.clip(np.arange(len(out)) - w // 2, 0, len(out))
        i1 = np.clip(np.arange(len(out)) + w // 2, 0, len(out))
        e = np.sqrt((c[i1] - c[i0]) / np.maximum(1, i1 - i0)) + 1e-9
        k = int(max(0.1, swell_over) * SR)
        tgt = np.median(e[k:]) if len(e) > k else np.median(e)
        gl = np.where(np.arange(len(out)) < k, 1.0, tgt / e)
        gl[k:] = np.clip(gl[k:], 0.5, 2.0)
        out = out * gl
    if carve_db:
        from scipy.signal import butter, sosfiltfilt
        mid = sosfiltfilt(butter(2, [180.0, 600.0], btype="bandpass", fs=SR, output="sos"), out)
        out = out + (10 ** (carve_db / 20) - 1) * mid
    return out


def storm_riser(sec, seed=0):
    """The swell into the void's line (Ep0 v8): a low brass cluster (D, A, and the void's Eb a half step above D)
    under a band of noise climbing from a rumble to a hiss of air, flat in level: the episode's `auto` draws the
    rise (-30 -> -15 dB) and its 1 s crossfade out under the held drone. Same key as the drone."""
    x = _t(sec + 2)
    u = np.minimum(1.0, x / max(0.5, sec))
    rng = np.random.default_rng(seed + 7)
    nz = rng.standard_normal(len(x))
    lo, hi = lowpass(nz, 220), lowpass(nz, 1100)
    lo, hi = lo / (np.max(np.abs(lo)) or 1), hi / (np.max(np.abs(hi)) or 1)
    noise = lo * (1 - u) + hi * u * 0.6
    br = brass([D - 24, D - 17, D - 11], sec + 2, bright=0.5, attack=0.4)
    sub = np.sin(2 * np.pi * hz(D - 36) * x) * 0.5
    out = noise * 0.55 + br * 1.3 + sub
    return reverb(out, 2.5, 0.3, seed)[:int(sec * SR)]


def ominous_swell(sec, seed=0, braam_at=None):
    """Ep0 v8: the v7 swell into the void's line (the `rumble_rise` effect the creator liked: a 36 Hz sub and the
    smooth braam blooming), re-made as a cue of any length, held flat so the episode's `auto` draws its rise and
    its 1 s crossfade out under the drone (in v7 the effect's own end cut it off cold at 40.5). braam_at: when the
    braam starts (cue seconds; v7: 1.4 s before the end of its 2.4 s rise)."""
    x = _t(sec + 2)
    sub = np.sin(2 * np.pi * hz(D - 36) * x)                     # in tune with the braam's sub (36 vs 36.7 Hz beat)
    b = np.zeros(len(x))
    at = max(0.0, sec - 2.0) if braam_at is None else max(0.0, float(braam_at))
    bm = braam(max(8.0, 2 * (sec - at) + 2.0), smooth=True)          # slow decay: the auto draws the fade
    place(b, bm, at)
    return (0.6 * sub + b)[:int(sec * SR)]


def piano_reprise(sec, seed=0):
    """The morning (Ep0 v7): the opening's warm D minor chord on a soft felt piano (D, A, D, F), the motif's first
    notes answering it slowly (D F A), then a Bb chord settling under. Quiet, a lot of air."""
    out = np.zeros(int((sec + 4) * SR))
    for m, v in ((D - 24, 0.6), (D - 17, 0.45), (D - 12, 0.4), (D - 9, 0.38)):
        place(out, piano(m, 4.5, v), 0.0, 1.0)
    for m, at, v in ((D, 1.4, 0.4), (D + 3, 2.1, 0.38), (D + 7, 2.8, 0.42)):
        if at < sec - 0.5:
            place(out, piano(m, 3.0, v), at, 1.0)
    if sec > 4.2:
        for m, v in ((D - 28, 0.5), (D - 16, 0.38), (D - 12, 0.32), (D - 9, 0.3)):
            place(out, piano(m, 4.0, v), 3.9, 1.0)
    return reverb(out, 3.0, 0.38, seed)[:int(sec * SR)]


CUES.update({"chase_dm": chase_dm, "null_drone": null_drone, "piano_reprise": piano_reprise, "storm_riser": storm_riser,
             "ominous_swell": ominous_swell})
