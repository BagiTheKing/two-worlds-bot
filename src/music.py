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

def theme_soft(sec, seed=0, smooth=False):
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
            place(out, (soft_pluck if smooth else pluck)(D + 12 + n, 0.5), at, 0.35)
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


def theme_full(sec, seed=0, smooth=False, sting=True):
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
        place(out, (soft_lead if smooth else lead)(D + 12 + n, BEAT * (0.95 if j < 6 else 2.5)), j * BEAT, 0.4)
    if sting:
        sting_at = max(0.0, sec - 1.2)
        place(out, braam(1.6, D - 24, smooth), sting_at, 0.6)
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


def marimba_dry(m, sec=0.35):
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
            place(out, marimba_dry(D - 12 + roots[bar], 0.3), at, 0.5)
        n = (MOTIF + [0, -2])[i % 8]
        if i % 8 not in (3, 7):
            place(out, marimba_dry(D + 12 + n + (12 if i % 16 == 14 else 0), 0.25), at, 0.38 + 0.06 * r.random())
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


def marimba(m, sec=0.7):
    """A wooden bar struck with a soft mallet: the fundamental, the bar's 4th partial, a little knock."""
    t = _t(sec)
    f = hz(m)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.25 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t * 28)
    knock = np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 90) * 0.3
    return (x + knock) * env(len(t), 0.002, 10, 1.0, 0.02) * 0.5


def pizz(m, sec=0.5, bright=0.5):
    """A plucked string (Karplus-Strong): pizzicato strings and the pizz bass."""
    f = hz(m)
    n, p = int(sec * SR), max(2, int(round(SR / f)))
    r = np.random.default_rng(int(m * 7))
    buf = r.uniform(-1, 1, p)
    out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * (0.992 + 0.006 * bright)
    out = lowpass(out, 1200 + 3000 * bright)
    return out / (np.max(np.abs(out)) or 1) * env(n, 0.003, sec * 0.45, 0.0, 0.03) * 0.5


def woodblock(hi=True):
    """A real woodblock: a noise strike ringing two wooden modes (inharmonic), short and dry, not a sine bip."""
    t = _t(0.1)
    f = 1150 if hi else 820
    r = np.random.default_rng(11 if hi else 12)
    strike = r.standard_normal(len(t)) * np.exp(-t * 900)
    x = np.zeros(len(t))
    for fm, dec, g in ((f, 70, 1.0), (f * 2.63, 110, 0.35)):
        x += g * np.sin(2 * np.pi * fm * t) * np.exp(-t * dec)
    y = lowpass(strike, 4000) * 0.5 + x * (0.5 + 0.5 * np.exp(-t * 300))
    return y / (np.max(np.abs(y)) or 1) * 0.35


def romp(sec, seed=0, bpm=121.5, intro_bars=1):
    """Episode 1's comedy: a light pizzicato and marimba groove on the series motif (D F A G F E), played
    bouncy. The first bar is the marimba alone (it grows out of chapter 0's quiet ending), then the pizz bass
    and the woodblock come in. At bpm 121.5 bar 5 falls on 7.90 s: the one-punch stop lands on a downbeat."""
    r = np.random.default_rng(seed)
    beat = 60 / bpm
    bar = beat * 4
    out = np.zeros(int((sec + 2) * SR))
    prog = [[D - 12, D - 9, D - 5, D + 0], [D - 7, D - 3, D + 0, D + 5],      # Dm  G
            [D - 12, D - 9, D - 5, D + 0], [D - 5, D - 1, D + 2, D + 7]]      # Dm  A
    roots = [D - 12, D - 7, D - 12, D - 5]
    tune = MOTIF + [0, None]
    k = 0
    while k * bar < sec:
        b0 = k * bar
        ch = prog[k % 4]
        for i in range(8):                                   # the marimba: a bouncing broken chord in 8ths
            at = b0 + i * beat / 2 + (0.018 if i % 2 else 0.0)   # a touch of swing
            place(out, marimba(ch[[0, 2, 1, 3, 2, 1, 3, 2][i]] + 12, 0.5), at, 0.42 if i % 2 else 0.55)
        if k >= intro_bars:
            for i, off in enumerate((0, 1.5, 2, 3.5)):        # pizz bass: root, fifth, a little skip
                m = roots[k % 4] - 12 + (7 if i in (1, 3) else 0)
                place(out, pizz(m, 0.45, 0.3), b0 + off * beat, 0.9)
            for i in (1, 3):
                place(out, woodblock(True), b0 + i * beat, 0.5)
            place(out, woodblock(False), b0 + 3.5 * beat, 0.35)
            if r.random() < 0.6:
                place(out, woodblock(True), b0 + 2.75 * beat, 0.25)
        if k >= intro_bars and k % 2 == 1:                    # the motif on pizzicato strings, every other bar
            for j, n in enumerate(tune):
                if n is not None:
                    place(out, pizz(D + 12 + n + (0 if k % 4 == 1 else 2), 0.35, 0.8), b0 + j * beat / 2, 0.55)
        k += 1
    if intro_bars:                                            # the first bar eases in
        n = int(bar * SR)
        out[:n] *= np.linspace(0.35, 1.0, n)
    return reverb(out, 1.2, 0.18, seed)[:int(sec * SR)]


def rift(sec, seed=0, hit_at=None, rise_s=6.0, rise_pow=1.6):
    """The sky tear: one long swell, no hits, no melody. Low brass (detuned saws, the filter opening slowly)
    over a sub-bass (D2 73 Hz with A1 55 Hz), rising steadily from nothing over its first 6 s and then holding.
    hit_at: where the tear opens: the brass opens a little more (no choir: the spec asks for brass and sub only)."""
    x = _t(sec + 2)
    n = len(x)
    rise = np.minimum(1, x / rise_s) ** rise_pow
    sub = (np.sin(2 * np.pi * 73.42 * x) + 0.7 * np.sin(2 * np.pi * 55.0 * x)) \
        * (0.85 + 0.15 * np.sin(2 * np.pi * 0.11 * x))                     # 55-73 Hz: inside the spec's 45-90
    brass = np.zeros(n)
    for m in (D - 24, D - 17, D - 12):                        # D2 A2 D3: open, no third (awe, not sadness)
        for det in (-0.1, 0.0, 0.09):
            brass += saw(hz(m + det), sec + 2)
    brass /= 9
    opened = rise if hit_at is None else np.clip(rise * 0.7 + 0.3 * np.clip((x - hit_at) / 3.0, 0, 1), 0, 1)
    y = np.zeros(n)
    blk = int(0.05 * SR)
    for i in range(0, n, blk):                                # the filter opens with the swell (250 -> 900 Hz)
        lo, hi = max(0, i - blk), min(n, i + 2 * blk)
        seg = lowpass(brass[lo:hi], 250 + 650 * opened[min(i, n - 1)])
        y[i:i + blk] = seg[i - lo:i - lo + len(y[i:i + blk])]
    out = (0.55 * sub + 0.9 * y) * rise
    return reverb(out, 3.0, 0.35, seed)[:int(sec * SR)]


CUES = {"drone": drone, "memory": memory, "theme_soft": theme_soft, "chase": chase, "null": null_theme, "theme_full": theme_full,
        "dread": dread, "bounce": bounce, "curious": curious, "deleted": deleted, "romp": romp, "rift": rift}


# ------------------------------------------------------------------ Episode 4 v3 (the creator, 2026-12-11): one score
def unease(sec, seed=0, darken=(), pulse=1.7):
    """Tense and mysterious, straight out of Ep3's freeze: a low close cluster held and slowly breathing, a soft
    distant pulse in the sub, a faint airy tremble. No melody, no beat. darken: cue times where it steps a
    semitone lower and a little heavier (each growth of the block)."""
    r = np.random.default_rng(seed)
    x = _t(sec + 2)
    n = len(x)
    step = np.zeros(n)
    for d in darken:
        step += np.clip((x - d) / 1.2, 0, 1)
    k = 2 ** (-step / 12)
    out = np.zeros(n)
    for m, a in ((D - 24, 0.55), (D - 23, 0.32), (D - 17, 0.25), (D - 12, 0.12)):
        f = hz(m) * k
        ph = 2 * np.pi * np.cumsum(f) / SR
        out += a * (np.sin(ph) + 0.18 * np.sin(2 * ph))
    out *= 0.8 + 0.2 * np.sin(2 * np.pi * 0.09 * x + seed)
    out *= 1 + 0.18 * step
    t_ = 0.6
    while t_ < sec + 1:                                     # the slow pulse, like a far heartbeat in the floor
        m_ = int(0.5 * SR)
        xp = np.arange(m_) / SR
        place(out, np.sin(2 * np.pi * 46 * xp) * np.exp(-xp / 0.12) * np.minimum(1, xp / 0.02), t_, 0.55)
        t_ += pulse * (0.95 + 0.1 * r.random())
    air = lowpass(r.standard_normal(n), 700) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.23 * x)) * 0.08
    out += air
    out *= np.minimum(1, x / 1.0)
    return reverb(out, 2.8, 0.35, seed)[:int(sec * SR)]


def _soft_synth(m, sec, cutoff=1400):
    """A muted synth pluck: a triangle and a sine, low-passed, quick decay."""
    t = _t(sec)
    f = hz(m)
    x = tri(f, sec) * 0.6 + np.sin(2 * np.pi * f * t) * 0.6
    return lowpass(x, cutoff) * env(len(t), 0.004, sec * 0.35, 0.0, 0.04)


def probe(sec, seed=0, bpm=92):
    """Patch investigating: a sleek, curious, slightly ominous underscore. A dark low pad (D minor, a flat
    sixth), a muted synth arpeggio ticking in sixteenths with a tritone in it, a soft sub on each beat. No bells."""
    beat = 60 / bpm
    bar = beat * 4
    out = np.zeros(int((sec + 3) * SR))
    chords = [[D - 24, D - 17, D - 12, D - 7], [D - 26, D - 19, D - 14, D - 10],
              [D - 24, D - 17, D - 12, D - 8], [D - 23, D - 16, D - 11, D - 6]]
    arps = [[0, 3, 7, 10, 8, 7, 3, 7], [0, 3, 8, 10, 8, 3, 0, 3], [0, 3, 7, 6, 7, 3, 0, -2], [0, 3, 6, 7, 6, 3, 1, 3]]
    k = 0
    while k * bar < sec:
        ch = chords[k % 4]
        place(out, lowpass(pad(ch, bar + 1.0), 900) * 0.9, k * bar, 0.45)
        for i in range(16):
            at = k * bar + i * beat / 4
            if at >= sec:
                break
            m = D + arps[k % 4][i % 8] + (12 if i % 8 == 4 else 0)
            place(out, _soft_synth(m, 0.25, 1100 + 500 * (i % 4 == 0)), at, 0.38 if i % 4 == 0 else 0.24)
        for b_ in range(4):
            at = k * bar + b_ * beat
            m_ = int(0.35 * SR)
            xp = np.arange(m_) / SR
            place(out, np.sin(2 * np.pi * hz(ch[0] - 12) * xp) * np.exp(-xp / 0.15) * np.minimum(1, xp / 0.01), at, 0.5)
        k += 1
    x = _t(len(out) / SR)
    out *= np.minimum(1, x / 1.2)
    return reverb(out, 2.2, 0.32, seed)[:int(sec * SR)]


def piano(m, sec=3.0, vel=1.0):
    """A felt-soft piano note: slightly stretched partials, the high ones dying first, a soft hammer."""
    t = _t(sec)
    f = hz(m)
    out = np.zeros(len(t))
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 5000:
            break
        out += (1 / k ** 1.3) * np.sin(2 * np.pi * fk * t) * np.exp(-t * (0.9 + 0.9 * k) * (1 + m / 120))
    ham = lowpass(np.random.default_rng(int(m)).standard_normal(len(t)), 900) * np.exp(-t * 60) * 0.25
    return (out + ham) * np.minimum(1, t / 0.004) * vel * 0.5


def elegy(sec, seed=0, notes_at=0.0):
    """'From a world that got deleted': a dark, melancholic piano. Low octaves under a slow falling phrase
    (F E D, then C# resolving down), over a quiet low string pad; it ends on a low D minor chord that rings on
    into the next chapter. Nothing high or thin (no whine): the top note is A4."""
    out = np.zeros(int((sec + 4) * SR))
    a = notes_at
    place(out, piano(D - 24, 6.0, 0.9) + piano(D - 12, 6.0, 0.6), a, 0.8)
    for dt, m, v in ((0.0, D + 3, 0.8), (0.9, D + 2, 0.7), (1.8, D + 0, 0.75), (2.9, D - 1, 0.6), (3.6, D - 3, 0.7)):
        place(out, piano(m, 4.0, v), a + dt, 0.7)
    place(out, piano(D - 17, 6.0, 0.7), a + 1.8, 0.6)
    end = a + 4.4
    for m in (D - 24, D - 17, D - 12, D - 9, D - 5):           # the low chord that rings on
        place(out, piano(m, 8.0, 0.65), end, 0.55)
    x = _t(len(out) / SR)
    strings = np.zeros(len(x))
    for m, g in ((D - 24, 0.4), (D - 17, 0.3), (D - 12, 0.25), (D - 9, 0.15)):
        f = hz(m)
        strings += g * (np.sin(2 * np.pi * f * x) + 0.25 * np.sin(2 * np.pi * 2 * f * x)) \
            * (1 + 0.003 * np.sin(2 * np.pi * 5 * x))
    strings = lowpass(strings, 800) * np.clip((x - a) / 2.5, 0, 1) ** 1.5
    out += strings * 0.35
    return reverb(out, 3.4, 0.42, seed)[:int(sec * SR)]


CUES.update({"unease": unease, "probe": probe, "elegy": elegy})
CUES.update({"industrial": industrial, "tremolo": tremolo})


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
