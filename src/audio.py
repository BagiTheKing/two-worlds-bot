"""
Voices, sound effects and the episode timeline.

The audio decides the timing: every dialogue line is synthesised first
(Kokoro, local, Apache-2.0), and the beats between lines get the durations
the episode file asks for. The result is build/timeline.json, which the
Blender scene reads, so mouths (head bobs), punches and cuts land exactly on
the sound. All sound effects are synthesised here from noise and sine waves,
so there is nothing to license.

    python src/audio.py episodes/ep00_poc.json build/
"""

import json
import math
import os
import sys

import numpy as np
import soundfile as sf

SR = 48000
KOKORO_SR = 24000
MODEL = os.getenv("KOKORO_MODEL_PATH", "models/kokoro-v1.0.onnx")
VOICES = os.getenv("KOKORO_VOICES_PATH", "models/voices-v1.0.bin")

PUNCH_AT = 0.18          # seconds into a "punch" beat when the fist lands
FLURRY_GAP = 0.19        # seconds between hits in a "flurry" beat
rng = np.random.default_rng(7)


# ------------------------------------------------------------------ helpers

def t(sec):
    return np.arange(int(sec * SR)) / SR


def band(x, lo, hi):
    """Band-pass through the FFT with soft edges (no scipy needed)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    mask = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * mask, len(x))


def env(n, attack, decay):
    a = int(attack * SR)
    e = np.exp(-np.arange(n) / max(1, decay * SR))
    if a:
        e[:a] *= np.linspace(0, 1, a)
    return e


def norm(x, peak=1.0):
    m = np.max(np.abs(x)) or 1
    return x / m * peak


def _env(x, win):
    """RMS envelope of x over a centred window of win samples."""
    c = np.concatenate(([0.0], np.cumsum(x.astype(np.float64) ** 2)))
    h = win // 2
    i = np.arange(len(x))
    lo, hi = np.clip(i - h, 0, len(x)), np.clip(i + h, 0, len(x))
    return np.sqrt((c[hi] - c[lo]) / np.maximum(hi - lo, 1))


def clean_tail(x, sr=SR):
    """Drop what a take leaves after its last word: a short burst of noise
    (a click, a breath, the generator's end-of-take hiss) that comes after a
    real silence. Only noise-like bursts (spectrally flat, under 0.2 s) after
    0.2 s or more of silence go; a word said after a pause is voiced and stays."""
    w = int(0.01 * sr)
    n = len(x) // w
    if n < 40:
        return x
    fr = np.sqrt(np.mean(x[:n * w].reshape(n, w) ** 2, axis=1)) + 1e-9
    db = 20 * np.log10(fr / fr.max())
    loud = np.nonzero(db > -40)[0]
    if len(loud) < 2:
        return x
    # the last stretch of sound, and the silence before it
    end = loud[-1]
    start = end
    while start > 0 and db[start - 1] > -40:
        start -= 1
        # a burst broken by a few frames of digital silence (exact zeros) is one burst
        # (the movie's new takes, 2026-11-24: 40 ms, 30 ms of zeros, 90 ms)
        z = start
        while z > 0 and fr[z - 1] < 1e-8 and start - z < 6:
            z -= 1
        if z < start and z > 0 and fr[z - 1] >= 1e-8 and db[z - 1] > -40:
            start = z
    gap_end = start
    gap_start = gap_end
    while gap_start > 0 and db[gap_start - 1] <= -40:
        gap_start -= 1
    burst = (end + 1 - start) * w
    gap = (gap_end - gap_start) * w
    if gap_start == 0 or burst > 0.2 * sr or gap < 0.2 * sr:
        return x
    seg = x[start * w:(end + 1) * w]
    X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) + 1e-9
    if np.exp(np.mean(np.log(X))) / np.mean(X) < 0.25:       # voiced: a word, keep it
        return x
    out = x[:gap_start * w + int(0.06 * sr)].copy()
    f = int(0.04 * sr)
    out[-f:] *= np.linspace(1, 0, f)
    return out


def level_line(x, target_db=-18.0, quiet=False, sr=SR):
    """Every line at the same speaking loudness: the RMS of its spoken parts
    (20 ms frames within 25 dB of its loudest) brought to target_db. A
    whispered or very quiet line sits 4 dB lower, but stays clear."""
    w = int(0.02 * sr)
    if len(x) < 2 * w:
        return x
    fr = np.sqrt(np.mean(x[:len(x) // w * w].reshape(-1, w) ** 2, axis=1)) + 1e-9
    db = 20 * np.log10(fr)
    act = fr[db > db.max() - 25]
    rms_db = 20 * np.log10(np.sqrt(np.mean(act ** 2)))
    g = 10 ** ((target_db - (4.0 if quiet else 0.0) - rms_db) / 20)
    return x * float(np.clip(g, 0.3, 8.0))


def master(out, voice, speech_db=-16.0, ceiling=0.95, sr=SR):
    """The final level: the dialogue at a steady loudness (speech_db RMS while
    someone speaks; about what Shorts play at), and a peak limiter instead of
    turning the whole track down for one loud hit. The limiter looks 5 ms ahead
    and lets go over 120 ms, so it never clicks or pumps on words."""
    from numpy.lib.stride_tricks import sliding_window_view
    ev = _env(voice, int(0.05 * sr))
    talk = ev > ev.max() * 10 ** (-30 / 20)
    rms = np.sqrt(np.mean(out[talk] ** 2)) if talk.any() else np.sqrt(np.mean(out ** 2))
    y = out * (10 ** (speech_db / 20) / max(rms, 1e-9))
    la = int(0.005 * sr)
    pk = np.pad(np.abs(y), (la, la), mode="edge")
    pk = sliding_window_view(pk, 2 * la + 1).max(axis=1)        # the peak around each sample
    g = np.minimum(1.0, ceiling / np.maximum(pk, 1e-9))
    rel = int(0.12 * sr)
    step = int(0.002 * sr)
    gs = g[::step].copy()
    a = np.exp(-step / rel)
    for i in range(1, len(gs)):
        gs[i] = min(gs[i], a * gs[i - 1] + (1 - a))
    gs = np.minimum(gs, np.pad(sliding_window_view(g, step).min(axis=1)[::step], (0, len(gs)))[:len(gs)])
    g = np.interp(np.arange(len(y)), np.arange(len(gs)) * step, gs)
    return np.clip(y * g, -ceiling, ceiling)


def keep_under(voice, bg, margin_db=15.0, cap_db=-26.0, sr=SR, loud=None, free=None, held=None):
    """The background (music, effects, ambience) never covers a word: while
    someone speaks it stays margin_db under the voice; and whenever it rises
    above cap_db (a big moment) it is compressed 3:1, so nothing is ever much
    louder than the dialogue. Gains move smoothly (fast down, slow back up)."""
    win = int(0.05 * sr)
    ev, eb = _env(voice, win), _env(bg, win) + 1e-9
    g = np.ones(len(bg))
    speaking = ev > 10 ** (-45 / 20)
    for f0_, f1_ in (free or []):               # (5/5) windows where a reverb tail must not hold a hit under it
        speaking[max(0, f0_):max(0, f1_)] = False
    marg = np.full(len(bg), 10 ** (-margin_db / 20))
    if held:                                    # (Ep0 v6) a booming line with music meant to speak under it: the voice
        from scipy.ndimage import maximum_filter1d  # level held over its short gaps (0.4 s), its own smaller margin
        evh = maximum_filter1d(ev, int(0.4 * sr))
        for h0, h1, mdb in held:
            ev[max(0, h0):max(0, h1)] = evh[max(0, h0):max(0, h1)]
            marg[max(0, h0):max(0, h1)] = 10 ** (-mdb / 20)
        speaking = ev > 10 ** (-45 / 20)
        for f0_, f1_ in (free or []):
            speaking[max(0, f0_):max(0, f1_)] = False
    g[speaking] = np.minimum(1.0, ev[speaking] * marg[speaking] / eb[speaking])
    cap = np.full(len(bg), 10 ** (cap_db / 20))
    for l0, l1, cdb in (loud or []):            # a big moment allowed over the cap (samples, its own cap in dB)
        cap[max(0, l0):max(0, l1)] = 10 ** (cdb / 20)
    over = eb > cap
    g[over] = np.minimum(g[over], (cap[over] / eb[over]) ** (2 / 3))
    # fast down (a running minimum over 80 ms, so a word's start is covered), slow up
    from numpy.lib.stride_tricks import sliding_window_view
    step = int(0.01 * sr)
    gs = g[::step]
    k = 8
    gs = np.pad(gs, (k // 2, k - k // 2 - 1), mode="edge")
    gs = sliding_window_view(gs, k).min(axis=1)
    sm = np.ones(16) / 16                                     # 160 ms release
    gs = np.convolve(np.pad(gs, (8, 7), mode="edge"), sm, "valid")
    g = np.interp(np.arange(len(bg)), np.arange(len(gs)) * step, gs)
    return bg * g


def place(mix, clip, at, gain=1.0):
    i = int(at * SR)
    if i >= len(mix):
        return
    if i < 0:                       # starts before the video: keep only the part after 0
        clip, i = clip[-i:], 0
    n = min(len(clip), len(mix) - i)
    mix[i:i + n] += clip[:n] * gain


def edge_fade(clip, ms=6.0):
    """A voice clip's first and last few milliseconds faded, its offset removed: a take cut
    mid-waveform (or with a DC offset) starts with a 1-2 ms spike, heard as a click."""
    clip = np.asarray(clip, dtype=np.float64)
    n = min(len(clip) // 4, int(ms / 1000 * SR))
    if n < 2:
        return clip
    clip = clip - np.median(clip[:n * 4])                 # the offset a cut leaves behind
    ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n))
    clip[:n] *= ramp
    clip[-n:] *= ramp[::-1]
    return clip


# --------------------------------------------------------------- the sounds

def sfx_portal(dur):
    x = t(dur + 0.6)
    sweep = np.sin(2 * np.pi * (80 * x + 260 * x ** 2))
    hiss = band(rng.standard_normal(len(x)), 600, 5000)
    s = 0.6 * sweep * np.sin(np.pi * x / x[-1]) + 0.5 * norm(hiss) * env(len(x), 0.3, 0.6)
    return norm(s, 0.8)


def sfx_fall(dur):
    x = t(dur)
    f = 1400 - 900 * x / dur
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.linspace(0.1, 0.5, len(x)), 0.25)


def sfx_thump(freq=70, length=0.45, click=0.5):
    x = t(length)
    body = np.sin(2 * np.pi * freq * x * (1 - 0.4 * x)) * env(len(x), 0.002, 0.12)
    crack = band(rng.standard_normal(len(x)), 300, 4000) * env(len(x), 0.0005, 0.02)
    return norm(body + click * norm(crack), 0.9)


def sfx_land(dur):
    return sfx_thump(55, 0.6, 0.35)


def sfx_punch_wood():
    x = t(0.3)
    knock = np.sin(2 * np.pi * 180 * x) * env(len(x), 0.001, 0.05)
    tap = band(rng.standard_normal(len(x)), 800, 3500) * env(len(x), 0.0005, 0.015)
    return norm(knock + 0.7 * norm(tap), 0.9)


def sfx_step():
    x = t(0.12)
    return norm(band(rng.standard_normal(len(x)), 150, 1800) * env(len(x), 0.002, 0.03), 0.4)


def sfx_break():
    out = np.zeros(int(0.8 * SR))
    for i in range(7):
        place(out, norm(band(rng.standard_normal(int(0.08 * SR)), 400 + i * 200, 3000))
              * env(int(0.08 * SR), 0.001, 0.02), i * 0.035)
    place(out, sfx_thump(240, 0.3, 0.8), 0.0)
    pop = np.sin(2 * np.pi * 520 * t(0.12) * (1 + 2 * t(0.12))) * env(int(0.12 * SR), 0.001, 0.04)
    place(out, pop, 0.25, 0.6)
    return norm(out, 0.9)


def sfx_glitch(dur):
    """The Null's signature: digital stutter over a low drone."""
    n = int((dur + 1.5) * SR)
    out = np.zeros(n)
    x = t(dur + 1.5)
    drone = (np.sin(2 * np.pi * 41 * x) + 0.5 * np.sin(2 * np.pi * 61.5 * x)) * np.minimum(1, x / 0.4)
    out += 0.5 * drone
    pos = 0.0
    while pos < dur:
        seg = rng.uniform(0.03, 0.09)
        f = rng.choice([220, 330, 880, 1320, 95])
        burst = np.sign(np.sin(2 * np.pi * f * t(seg)))
        burst = np.round(burst * 4) / 4 * env(len(burst), 0.001, seg)
        place(out, burst, pos, 0.35)
        pos += seg + rng.uniform(0.0, 0.12)
    # three-note signal
    for i, f in enumerate((392, 311, 466)):
        tone = np.sin(2 * np.pi * f * t(0.35)) * env(int(0.35 * SR), 0.01, 0.25)
        place(out, tone, 0.25 + i * 0.38, 0.45)
    return norm(out, 0.8)


def ambience(length):
    """Wind plus a few birds."""
    n = int(length * SR)
    wind = band(rng.standard_normal(n), 80, 700)
    wind = norm(wind) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * np.arange(n) / SR))
    out = 0.5 * wind
    at = 0.8
    while at < length - 1:
        x = t(0.09)
        chirp = np.sin(2 * np.pi * (3200 * x + 9000 * x ** 2)) * env(len(x), 0.005, 0.03)
        place(out, chirp, at, 0.25)
        place(out, chirp, at + 0.13, 0.18)
        at += rng.uniform(1.6, 3.2)
    return out


# ------------------------------------------------------------------- voices

_kokoro = None
_chatterbox = None
ENGINE = os.getenv("VOICE_ENGINE", "kokoro")        # "chatterbox" for final renders
REF_LINES = {
    "am_puck": "Oh wow, this place is amazing! I have no idea where I am, but "
               "honestly, that has never stopped me before. Let's go!",
    "am_michael": "Every problem has a solution. You just need the right blocks, "
                  "the right tools, and enough time to build it properly.",
}


def _kokoro_say(text, voice, speed):
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(MODEL, VOICES)
    s, sr = _kokoro.create(text, voice=voice, speed=speed, lang="en-us")
    return np.asarray(s, dtype=np.float64), sr


def tts_text(text):
    """What the voice model reads. ALL-CAPS words get spelled out letter by
    letter ("RUN" -> "R... run"), so shout with "!" instead of capitals."""
    words = []
    for k, w in enumerate(text.split()):
        core = "".join(ch for ch in w if ch.isalpha())
        if len(core) > 1 and core.isupper():
            w = w.lower()
            if k == 0 or words[-1][-1:] in ".!?":
                w = w[0].upper() + w[1:]
        words.append(w)
    return " ".join(words)


def _norm_words(text):
    import unicodedata
    # diacritics (Arabic harakat, accents) are dropped, not taken for word breaks
    text = "".join(ch for ch in unicodedata.normalize("NFD", text) if unicodedata.category(ch) != "Mn")
    keep = "".join(ch.lower() if (ch.isalnum() or ch in "' ") else " " for ch in text)
    return keep.split()


_whisper = None
WHISPER_LANG = "en"            # an episode's "language" (dubs) sets it
PIN_MODEL = None               # an episode's "tts_model" pins every take to one model


def transcribe(samples, sr):
    """Words with timings, from Whisper (faster-whisper, CPU)."""
    global _whisper
    from faster_whisper import WhisperModel
    if _whisper is None:
        _whisper = WhisperModel(os.getenv("WHISPER_MODEL", "base.en"), device="cpu", compute_type="int8")
    x = np.interp(np.linspace(0, len(samples) - 1, int(len(samples) * 16000 / sr)),
                  np.arange(len(samples)), samples).astype(np.float32)
    # temperature 0 only: Whisper's default retries at higher temperatures
    # sample at random, so the same audio could be cut differently each run
    segs, _ = _whisper.transcribe(x, language=WHISPER_LANG, word_timestamps=True, beam_size=5,
                                  condition_on_previous_text=False, temperature=0.0)
    return [(w.word, w.start, w.end) for seg in segs for w in (seg.words or [])]


def score_take(text, words):
    """How well a take says the line: similarity of the words, minus a
    penalty for extra words (stutters, invented sounds)."""
    import difflib
    ref, hyp = _norm_words(text), _norm_words(" ".join(w for w, _, _ in words))
    if not ref:
        return 0.0
    sim = difflib.SequenceMatcher(None, " ".join(ref), " ".join(hyp)).ratio()
    return sim - 0.15 * max(0, len(hyp) - len(ref))


def _chatterbox_take(text, voice, speed, emotion, pace, ref_dir, seed):
    global _chatterbox
    import torch
    if _chatterbox is None:
        from chatterbox.tts import ChatterboxTTS
        _chatterbox = ChatterboxTTS.from_pretrained(device="cpu")
    ref = os.path.join(ref_dir, f"ref_{voice}.wav")
    if not os.path.exists(ref):
        s, sr = _kokoro_say(REF_LINES.get(voice, REF_LINES["am_puck"]), voice, speed)
        os.makedirs(ref_dir, exist_ok=True)
        sf.write(ref, s, sr)
    torch.manual_seed(seed)
    wav = _chatterbox.generate(tts_text(text), audio_prompt_path=ref,
                               exaggeration=emotion, cfg_weight=pace)
    return wav.squeeze(0).numpy().astype(np.float64), _chatterbox.sr


def _chatterbox_say(text, voice, speed, emotion, pace, ref_dir, takes=3, max_takes=6):
    """Chatterbox performs the line in the timbre of a Kokoro reference clip,
    so every character keeps one voice but gets real delivery. Several takes
    are generated; Whisper transcribes each and the take that says the line
    best wins, trimmed to where its first word starts and last word ends."""
    best = None
    base = sum(map(ord, text))
    k = 0
    while k < max_takes and (k < takes or best[0] < 0.85):
        e = emotion if k < takes else max(0.25, emotion - 0.15)
        s, sr = _chatterbox_take(text, voice, speed, e, pace, ref_dir, base + 7919 * k)
        try:
            words = transcribe(s, sr)
            sc = score_take(text, words)
        except Exception as ex:                    # no Whisper: keep the first take
            print("whisper unavailable:", ex)
            return s, sr
        print(f"  take {k}: {sc:.2f} {' '.join(w for w, _, _ in words)!r}")
        if best is None or sc > best[0]:
            best = (sc, s, sr, words)
        k += 1
    sc, s, sr, words = best
    if words and sc >= 0.5:                        # trim stray sounds around the words
        a = max(0, int((words[0][1] - 0.06) * sr))
        b = min(len(s), int((words[-1][2] + 0.15) * sr))
        s = s[a:b]
    print(f"line {text!r}: best {sc:.2f}")
    return s, sr


# --------------------------------------------------------------- ElevenLabs
# Eleven v3 acts: inline audio tags such as [excited], [whispers], [sighs]
# shape the delivery. Each cast member names a voice id ("eleven_voice");
# the key comes from the ELEVENLABS_API_KEY secret and is never printed.

ELEVEN = "https://api.elevenlabs.io/v1"


def _eleven_post(path, payload, timeout=120):
    import requests
    key = os.environ["ELEVENLABS_API_KEY"]
    for attempt in range(4):
        r = requests.post(ELEVEN + path, json=payload, timeout=timeout,
                          headers={"xi-api-key": key, "Content-Type": "application/json"})
        if r.status_code == 429 or r.status_code >= 500:
            import time
            time.sleep(2 ** attempt * 3)
            continue
        if r.status_code != 200:
            raise RuntimeError(f"ElevenLabs {path.split('?')[0]}: HTTP {r.status_code} {r.text[:300]}")
        return r.content
    raise RuntimeError(f"ElevenLabs {path.split('?')[0]}: still failing after retries")


def _eleven_take(text, voice_id, stability, seed):
    pcm = _eleven_post(f"/text-to-speech/{voice_id}?output_format=pcm_24000", {
        "text": text, "model_id": os.getenv("ELEVEN_MODEL", "eleven_v3"), "seed": seed,
        "voice_settings": {"stability": stability, "similarity_boost": 0.8}})
    return np.frombuffer(pcm, dtype="<i2").astype(np.float64) / 32768.0, 24000


def eleven_sfx(prompt, seconds):
    """A sound effect from a description (screams, gasps, crowd noise...)."""
    mp3 = _eleven_post("/sound-generation", {"text": prompt, "duration_seconds": seconds,
                                             "prompt_influence": 0.6})
    import io
    import subprocess
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "-", "-f", "s16le", "-ac", "1",
                          "-ar", "24000", "-"], input=mp3, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0, 24000


def _eleven_say(text, voice_id, stability, takes=2, max_takes=4):
    """Best of a few takes, checked by Whisper like Chatterbox's. The audio
    tags in brackets are direction, not words, so they are not scored."""
    import re
    spoken = re.sub(r"\[[^\]]*\]", " ", text)
    best = None
    k = 0
    while k < max_takes and (k < takes or best[0] < 0.85):
        s, sr = _eleven_take(text, voice_id, stability, 1000 + k)
        try:
            words = transcribe(s, sr)
            sc = score_take(spoken, words)
        except ImportError:
            return s, sr
        print(f"  take {k}: {sc:.2f} {' '.join(w for w, _, _ in words)!r}")
        if best is None or sc > best[0]:
            best = (sc, s, sr, words)
        k += 1
    sc, s, sr, words = best
    if words and sc >= 0.5:
        a = max(0, int((words[0][1] - 0.08) * sr))
        b = min(len(s), int((words[-1][2] + 0.2) * sr))
        s = s[a:b]
    print(f"line {spoken.strip()!r}: best {sc:.2f}")
    return s, sr


# ------------------------------------------------------------------- Gemini
# Gemini's speech models voice up to two speakers in one request, so a whole
# scene's dialogue costs one request of the small free daily quota. Whisper
# then finds where each line starts and ends in the scene's audio. Direction
# goes in [brackets] at the start of a line; the key comes from the
# GEMINI_API_KEY secret and is never printed.

GEMINI = "https://generativelanguage.googleapis.com/v1beta"
SCENE_NOTES = ("Perform this scene from an animated comedy-adventure series like "
               "professional voice actors: natural, expressive, with real comic timing. "
               "Words in [brackets] are acting directions: follow them, never say them.")
_gemini_models = None
_spent = set()                       # (key, model) pairs whose daily free quota is used up


def gemini_keys():
    """GEMINI_API_KEY, GEMINI_API_KEY_2, ... Quota is per Google Cloud
    project, so keys from different projects each add a daily allowance."""
    keys = [os.environ.get("GEMINI_API_KEY")] + [os.environ.get(f"GEMINI_API_KEY_{i}") for i in range(2, 10)]
    return [k for k in keys if k]


def gemini_models():
    """Speech models to use, best first: GEMINI_TTS_MODEL, then every speech
    model the key can see (asked from the API, so renames do not break runs).
    Free quotas are per model, so later ones are fallbacks for the day."""
    global _gemini_models
    if _gemini_models is None:
        import requests
        r = requests.get(f"{GEMINI}/models", params={"pageSize": 200},
                         headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]}, timeout=60)
        r.raise_for_status()
        names = [m["name"].split("/")[-1] for m in r.json().get("models", []) if "tts" in m["name"]]

        def rank(n):
            return ("lite" in n, "pro" in n,
                    [-int(x) for x in "".join(c if c.isdigit() else " " for c in n).split()])
        names.sort(key=rank)
        if os.getenv("GEMINI_TTS_MODEL"):
            names.insert(0, os.environ["GEMINI_TTS_MODEL"])
        if PIN_MODEL:                # one model for the whole job: no voice changes mid-dub
            names = [PIN_MODEL]
        if not names:
            raise RuntimeError("no Gemini speech (TTS) model is available to this key")
        _gemini_models = names
        print("Gemini speech models, in order:", ", ".join(names))
    return list(_gemini_models)


CACHE_ONLY = False


def gemini_speak(turns, voices, notes=""):
    """turns: [(speaker, text)] (one or two speakers). voices: {speaker:
    voice name}. notes: acting notes for the whole scene. Returns
    (samples, 24000). Newer speech models take one part per line tagged with
    its speaker; older ones a "Name: line" script. Both are tried."""
    if CACHE_ONLY:          # the movie: the same takes as the published episode, never a new recording
        raise SystemExit(f"voices_cache_only: {turns!r} is not in the voice cache (it would be a NEW recording)")
    import base64
    import requests
    import time
    multi = len(voices) > 1
    if multi:
        speech = {"multiSpeakerVoiceConfig": {"speakerVoiceConfigs": [
            {"speaker": sp, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v}}}
            for sp, v in voices.items()]}}
    else:
        speech = {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": next(iter(voices.values()))}}}
    script = "\n".join(f"{sp}: {t}" for sp, t in turns) if multi else " ".join(t for _, t in turns)
    if multi:   # one part per line, tagged with its speaker (newer models)
        parts = [{"text": t, "speech_metadata": {"speaker": sp}} for sp, t in turns]
        variants = [("per-line parts", {"contents": [{"role": "user", "parts": parts}]}),
                    ("script", {"contents": [{"parts": [{"text": script}]}]})]
    else:
        variants = [("script", {"contents": [{"parts": [{"text": script}]}]})]
    # acting notes are never put in the text, where they would be read aloud;
    # the [bracket] directions on each line carry the acting
    errors = []
    for model, (ki, key) in ((m, k) for m in gemini_models() for k in enumerate(gemini_keys(), 1)):
        if (ki, model) in _spent:
            continue
        for label, body in variants:
            body["generationConfig"] = {"responseModalities": ["AUDIO"], "speechConfig": speech}
            for attempt in range(4):
                r = requests.post(f"{GEMINI}/models/{model}:generateContent", json=body, timeout=300,
                                  headers={"x-goog-api-key": key})
                if r.status_code == 429 and "PerDay" in r.text:
                    break                                   # this model is done for today
                if r.status_code in (429, 500, 503):
                    wait = 30 * (attempt + 1)
                    print(f"{model}: busy or per-minute limit (HTTP {r.status_code}); retrying in {wait}s")
                    time.sleep(wait)
                    continue
                break
            if r.status_code == 429 and "PerDay" in r.text:
                print(f"{model} with key {ki}: daily free quota used up, trying the next key or model")
                _spent.add((ki, model))
                errors.append(f"{model} key {ki}: daily quota used up")
                break
            if r.status_code == 200:
                try:
                    part = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
                except (KeyError, IndexError):
                    errors.append(f"{model} {label}: no audio in reply {r.text[:200]}")
                    continue
                print(f"Gemini speech ok ({model}, key {ki}, {label})")
                pcm = base64.b64decode(part["data"])
                return np.frombuffer(pcm, dtype="<i2").astype(np.float64) / 32768.0, 24000
            errors.append(f"{model} {label}: HTTP {r.status_code} {r.text[:240]}")
            if r.status_code != 400:
                break
    raise RuntimeError("Gemini speech failed:\n" + "\n".join(errors))


def _spoken(text):
    import re
    return re.sub(r"\[[^\]]*\]", " ", text).strip()


def split_scene(samples, sr, lines):
    """Find each line in a scene's audio. lines: [(name, text)]. Returns
    {name: (start, end)} for the lines Whisper could place."""
    import difflib
    words = transcribe(samples, sr)
    hyp = [(_norm_words(w) or [""])[0] for w, _, _ in words]
    ref, owner = [], []
    for k, (_, text) in enumerate(lines):
        for w in _norm_words(_spoken(text)):
            ref.append(w)
            owner.append(k)
    match = {}
    for a, b, n in difflib.SequenceMatcher(None, ref, hyp, autojunk=False).get_matching_blocks():
        for i in range(n):
            match[a + i] = b + i
    spans = {}
    total = len(samples) / sr
    for k, (name, text) in enumerate(lines):
        idx = [match[i] for i in range(len(ref)) if owner[i] == k and i in match]
        n_words = sum(1 for o in owner if o == k)
        if n_words and len(idx) >= max(1, round(0.6 * n_words)):
            i0, i1 = min(idx), max(idx)
            # the line's last words misheard ("wall" heard as "well"): take as
            # many unmatched words right after it as there are scripted words missing
            last = max(i for i in range(len(ref)) if owner[i] == k)
            missing = sum(1 for i in range(len(ref)) if owner[i] == k and i not in match and i > max(
                j for j in range(len(ref)) if owner[j] == k and j in match))
            taken = set(match.values())
            while missing and i1 + 1 < len(words) and i1 + 1 not in taken and last not in match:
                i1 += 1
                missing -= 1
            prev_end = words[i0 - 1][2] if i0 > 0 else 0.0          # any word, scripted or not
            next_start = words[i1 + 1][1] if i1 + 1 < len(words) else total
            spans[name] = (words[i0][1], words[i1][2], prev_end, next_start)
    return spans


def cut_lines(samples, sr, spans, order, loose=False):
    """Cut each line at the middle of the silence between it and the lines
    around it, so drawn-out words are never clipped and pauses are not
    swallowed. (Cutting at any unrecognised word instead dropped scripted
    words Whisper misheard, like "Noob" heard as "new".)"""
    placed = [n for n in order if n in spans]
    total = len(samples) / sr
    cuts = {}
    for i, n in enumerate(placed):
        a, b = spans[n][:2]
        prev_end = spans[placed[i - 1]][1] if i else 0.0
        next_start = spans[placed[i + 1]][0] if i + 1 < len(placed) else total
        # loose (dubs): halfway into the gaps, without the 0.3 s / 0.6 s limits,
        # where Whisper's word timings are late and would chop a line's start
        start = (prev_end + a) / 2 if loose else max((prev_end + a) / 2, a - 0.3)
        end = (b + next_start) / 2 if loose else min((b + next_start) / 2, b + 0.6)
        cuts[n] = samples[int(start * sr):int(end * sr)]
    return cuts


def stretch(x, ratio, sr=SR):
    """Play x `ratio` times faster without changing its pitch (WSOLA: overlap
    windows of the original, each shifted a little to line up its waveform
    with the last one, so nothing clicks or turns into a chipmunk)."""
    if abs(ratio - 1) < 1e-3 or len(x) < sr // 10:
        return x
    n = int(0.04 * sr)
    hop = n // 2
    tol = int(0.012 * sr)
    win = np.hanning(n)
    n_out = int(len(x) / ratio)
    out = np.zeros(n_out + n)
    weight = np.zeros(n_out + n)
    prev = None
    k = 0
    while k * hop + n <= len(out):
        centre = int(k * hop * ratio)
        if centre + n + tol >= len(x):
            break
        best = centre
        if prev is not None and prev + hop + n <= len(x):
            target = x[prev + hop:prev + hop + n]
            lo, hi = max(0, centre - tol), min(len(x) - n, centre + tol)
            scores = [(np.dot(x[c:c + n], target), c) for c in range(lo, hi + 1, 4)]
            best = max(scores)[1] if scores else centre
        out[k * hop:k * hop + n] += x[best:best + n] * win
        weight[k * hop:k * hop + n] += win
        prev = best
        k += 1
    weight[weight < 1e-3] = 1.0
    return (out / weight)[:n_out]


def gate(x, thr_db=-32.0, cut_db=-20.0, min_gap=0.06, sr=SR):
    """Turn down breaths and mouth noise between words: wherever the voice
    stays more than thr_db below its peak for min_gap or longer, it drops by
    cut_db, with smooth ramps so nothing pumps. Words, soft consonants
    included, sit well above the threshold. The line's edges get a short fade."""
    win = int(0.01 * sr)
    if len(x) < 3 * win:
        return x
    size = len(x)
    x = np.concatenate([x, np.zeros(-size % win)])      # the last few ms count too (a take can end on a pop)
    n = len(x) // win
    rms = np.sqrt(np.mean(x.reshape(n, win) ** 2, axis=1))
    quiet = 20 * np.log10(rms / (rms.max() + 1e-12) + 1e-12) < thr_db
    g = np.ones(n)
    i = 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) * 0.01 >= min_gap:
                g[i:j] = 10 ** (cut_db / 20)
            i = j
        else:
            i += 1
    # stray noise bursts: short, mostly hiss, after a silence (the "tch" a
    # speech model can leave at the end of a take). A word's own final "s"
    # is attached to the word, with no silence before it, and stays.
    loud = ~(20 * np.log10(rms / (rms.max() + 1e-12) + 1e-12) < -40)
    bursts = []
    i = 0
    while i < n:
        if loud[i]:
            j = i
            while j < n and loud[j]:
                j += 1
            calm_before = i == 0 or not loud[max(0, i - 10):i].any()
            calm_after = j >= n or not loud[j:min(n, j + 5)].any()
            # and the tick some takes end on: a few ms alone after the last word
            end_tick = j - i <= 3 and not loud[j:].any()
            # and its mirror: a click or smack alone before the first word,
            # with a clear pause (0.15 s) between it and the speech
            start_tick = (not loud[:i].any() and j - i <= 8 and not loud[j:min(n, j + 15)].any()
                          and loud[j:].any())
            if start_tick:
                bursts.append((0, min(n, j + 1) * win))
            elif j - i <= 20 and calm_before and calm_after and i > 0:
                y = x[i * win:j * win]
                S = np.abs(np.fft.rfft(y * np.hanning(len(y))))
                f = np.fft.rfftfreq(len(y), 1 / sr)
                if end_tick or S[f > 3000].sum() / (S.sum() + 1e-12) > 0.45:
                    bursts.append((max(0, i - 1) * win, min(n, j + 1) * win))
            i = j
        else:
            i += 1
    k = np.ones(5) / 5                                   # 50 ms ramps
    g = np.convolve(np.concatenate([[g[0]] * 2, g, [g[-1]] * 2]), k, "valid")
    gain = np.interp(np.arange(len(x)), np.arange(n) * win + win / 2, g)
    # bursts go after the smoothing, which would blur a cut this short away
    r = int(0.003 * sr)
    for a, b in bursts:
        cut = np.full(b - a + 2 * r, 10 ** (-60 / 20))
        cut[:r], cut[-r:] = np.linspace(1, cut[r], r), np.linspace(cut[r], 1, r)
        a0 = a - r
        lo, hi = max(0, a0), min(len(x), b + r)
        gain[lo:hi] *= cut[lo - a0:hi - a0]
    y = (x * gain)[:size]
    f = int(0.006 * sr)
    y[:f] *= np.linspace(0, 1, f)
    y[-f:] *= np.linspace(1, 0, f)
    return y


def tighten(x, max_gap=0.22, sr=SR, floor=0.03):
    """Shorten every pause inside a line to at most max_gap seconds: the same
    take and delivery, less dead air between sentences."""
    win = int(0.01 * sr)
    n = len(x) // win
    if n < 3:
        return x
    rms = np.sqrt(np.mean(x[:n * win].reshape(n, win) ** 2, axis=1))
    quiet = rms < floor * rms.max()
    keep = np.ones(len(x), bool)
    fade = int(0.008 * sr)
    i = 0
    loud = np.nonzero(~quiet)[0]
    first, last = (loud[0], loud[-1]) if len(loud) else (0, n - 1)
    i = first
    while i <= last:
        if quiet[i]:
            j = i
            while j <= last and quiet[j]:
                j += 1
            gap = (j - i) * win
            if gap > max_gap * sr:                 # cut the middle of the pause
                cut = gap - int(max_gap * sr)
                a0 = i * win + (gap - cut) // 2
                keep[a0:a0 + cut] = False
            i = j
        else:
            i += 1
    out = x[keep].copy()
    # soften each splice
    for k in np.nonzero(np.diff(keep.astype(int)) == 1)[0]:
        pos = int(np.sum(keep[:k + 1]))
        lo, hi = max(0, pos - fade), min(len(out), pos + fade)
        out[lo:hi] *= np.concatenate([np.linspace(1, 0.3, pos - lo), np.linspace(0.3, 1, hi - pos)])
    return out


def falling(x, sr=SR):
    """A voice falling away: fades and drops in pitch as it goes."""
    n = len(x)
    rate = np.linspace(1.0, 0.82, n)                       # playback speed, slowing
    pos = np.cumsum(rate)
    pos = pos[pos < n - 1]
    y = np.interp(pos, np.arange(n), x)
    return y * np.linspace(1.0, 0.12, len(y)) ** 1.5


def gemini_lines(ep, cache_dir):
    """Voice every line of an episode with Gemini, a scene at a time.
    Returns {line name: (samples, sr)}. Each scene's full recording is cached,
    so changing how lines are cut never costs another request."""
    cast = ep["cast"]
    todo, counts = [], {}
    solos = {}          # lines re-done on their own; the scene recording stays as it was
    cut_style = {}      # lines that ask for their own cut
    pick = {}           # lines that use a chosen take of their solo recording
    borrowed = {}       # lines whose recording comes from another (cached) scene
    files = {}          # lines taken as they are from a recording in the repo
    own = set()         # lines recorded as a scene of their own, direction kept, used whole
    starts = set()      # lines that always begin a new scene
    fresh = set()       # lines added to the movie (new takes)
    for ev in ep["events"]:
        if "line" not in ev:
            continue
        who = ev["line"]
        counts[who] = counts.get(who, 0) + 1
        name = ev.get("name", f"{who}_{counts[who]}")
        if ev.get("voice_file"):
            files[name] = ev["voice_file"]
            continue
        text = ev.get("direction_text") or ev.get("eleven_text") or ev["text"]
        todo.append((name, who, text, ev.get("nonverbal", False)))
        if ev.get("own_scene"):
            own.add(name)
        if ev.get("scene_start"):          # a new scene starts here (keeps a recorded scene as it was)
            starts.add(name)
        if ev.get("solo_text"):
            solos[name] = (who, ev["solo_text"], ev.get("nonverbal", False))
        if ev.get("new_take"):                       # an added line: recorded fresh, all its takes, even in a cache-only run
            fresh.add(name)
        if ev.get("solo_take") is not None:         # this take by number, not Whisper's pick
            pick[name] = ev["solo_take"]
        if ev.get("cut"):
            cut_style[name] = ev["cut"]
        if ev.get("cut_at"):               # pinned: [start, end] seconds in its scene's recording
            cut_style[name] = ("at", ev["cut_at"])
        if ev.get("solo_only"):            # recorded on its own: the scenes stay as they were
            todo.pop()
            if not ev.get("solo_text"):
                solos[name] = (who, _spoken(text), ev.get("nonverbal", False))
        if ev.get("voice_from"):
            borrowed[name] = ev["voice_from"]
    # scenes: consecutive lines with at most two voices (Null speaks alone)
    scenes, cur = [], []
    for item in todo:
        speakers = {w for _, w, _, _ in cur} | {item[1]}
        if cur and (item[3] or cur[-1][3] or len(speakers) > 2 or "null" in speakers and len(speakers) > 1
                    or item[0] in own or cur[-1][0] in own or item[0] in starts):
            scenes.append(cur)              # screams and Null are voiced on their own
            cur = []
        cur.append(item)
    if cur:
        scenes.append(cur)
    scenes = [[it[:3] for it in sc] for sc in scenes]
    nonverbal = {it[0] for it in todo if it[3]}

    out = {}
    for scene in scenes:
        if len(scene) == 1 and scene[0][0] in nonverbal and scene[0][0] in solos:
            continue                                            # voiced below, on its own
        whos = []
        for _, w, _ in scene:
            if w not in whos:
                whos.append(w)
        label = {w: w.capitalize() for w in whos}
        voices = {label[w]: cast[w]["gemini_voice"] for w in whos}
        notes = " ".join(f"{label[w]}: {cast[w].get('acting', '')}" for w in whos if cast[w].get("acting"))
        turns = [(label[w], t) for _, w, t in scene]
        raw = _cache_path(cache_dir, "gemini-scene-raw", turns, voices) if cache_dir else None
        if raw and os.path.exists(raw):
            s, sr = sf.read(raw)
        else:
            s, sr = gemini_speak(turns, voices, notes)
            if raw:
                os.makedirs(cache_dir, exist_ok=True)
                sf.write(raw, s, sr)
        names = [n for n, _, _ in scene]
        if len(scene) == 1 and names[0] in own:     # the whole take, acting and all (silence trimmed later)
            # a few takes (the first is the one above); Whisper keeps the one
            # that says the words best, so a take that adds speech or reads
            # its direction aloud loses. "solo_take" picks one by hand.
            n0, best = names[0], None
            for k in range(ep.get("own_takes", 1)):
                if k:
                    key = _cache_path(cache_dir, "gemini-scene-raw", turns, voices, k) if cache_dir else None
                    if key and os.path.exists(key):
                        s, sr = sf.read(key)
                    else:
                        s, sr = gemini_speak(turns, voices, notes)
                        if key:
                            sf.write(key, s, sr)
                words = transcribe(s, sr)
                sc = score_take(_spoken(scene[0][2]), words)
                print(f"  {n0} take {k} ({len(s) / sr:.2f}s): {sc:.2f} {' '.join(w for w, _, _ in words)[:80]!r}")
                if best is None or sc > best[0] or k == pick.get(n0):
                    best = (99 if k == pick.get(n0) else sc, s, sr)
            out[n0] = (best[1], best[2])
            continue
        if len(scene) == 1 and names[0] in nonverbal:          # a scream: no words to find
            out[names[0]] = (s, sr)
            continue
        spans = split_scene(s, sr, [(n, t) for n, _, t in scene])
        print("scene", names, "placed", [n for n in names if n in spans])
        for n in names:
            if n in spans:
                print(f"  {n}: words at {spans[n][0]:.2f}-{spans[n][1]:.2f}s of the scene")
        if os.getenv("SCENES_OUT"):         # the recording itself, to check or pin cuts by hand
            os.makedirs(os.environ["SCENES_OUT"], exist_ok=True)
            sf.write(os.path.join(os.environ["SCENES_OUT"], names[0] + ".wav"), s, sr)
        # each line's cut: the episode's choice, or the line's own ("cut": tight/loose)
        loose = {n: cut_style.get(n, "loose" if ep.get("cut_loose") else "tight") == "loose" for n in names}
        pinned = {n: cut_style[n][1] for n in names if isinstance(cut_style.get(n), tuple)}
        both = {k: cut_lines(s, sr, spans, names, loose=k) for k in (False, True)}
        cuts = {n: both[loose[n]][n] for n in names if n in both[loose[n]]}
        for n, (a, b) in pinned.items():
            if b > len(s) / sr + 0.05:
                raise SystemExit(f"{n}: pinned cut {a}-{b}s is past the end of its scene "
                                 f"({len(s) / sr:.2f}s): the scene was re-recorded or regrouped")
            seg = s[int(a * sr):int(b * sr)].copy()
            f = int(0.006 * sr)
            seg[:f] *= np.linspace(0, 1, f)
            seg[-f:] *= np.linspace(1, 0, f)
            cuts[n] = seg
            print(f"  {n}: pinned cut {a:.2f}-{b:.2f}s")
        for n, w, t in scene:
            if n in cuts:
                out[n] = (cuts[n], sr)
                continue
            # Whisper could not place it: re-take it alone, without the
            # [direction] (on their own the models tend to read it aloud), best
            # of three by how well each says the words
            print("  re-taking", n, "alone")
            clip, _ = gemini_solo(cast, w, _spoken(t), False, cache_dir)
            out[n] = (clip, sr)
    global CACHE_ONLY
    for n, (w, text, nonverbal) in solos.items():
        keep_only = CACHE_ONLY
        CACHE_ONLY = CACHE_ONLY and n not in fresh
        out[n] = gemini_solo(cast, w, text, nonverbal, cache_dir, takes=ep.get("solo_takes", 3),
                             whole=ep.get("solo_whole", False), pick=pick.get(n))
        CACHE_ONLY = keep_only
    for n, path in files.items():                    # a recording kept as it is
        clip, sr = sf.read(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", path))
        out[n] = (clip.mean(1) if clip.ndim > 1 else clip, sr)
        print(f"  {n}: from {path}")
    for n, src in borrowed.items():                  # an earlier episode's exact take
        turns = [tuple(t) for t in src["turns"]]
        raw = _cache_path(cache_dir, "gemini-scene-raw", turns, src["voices"])
        if not os.path.exists(raw):
            raise SystemExit(f"{n}: the recording it reuses is not in the voice cache")
        s, sr = sf.read(raw)
        spans = split_scene(s, sr, [(n, turns[0][1])])
        out[n] = (cut_lines(s, sr, spans, [n]).get(n, s), sr)
        print(f"  {n}: reused an earlier recording")
    return out


def gemini_solo(cast, who, text, nonverbal, cache_dir, takes=3, whole=False, pick=None):
    """One line on its own, without touching the scene it belongs to. Speech
    gets a few takes and Whisper keeps the one that says the words best;
    non-words (screams) get one take. No [directions]: on their own, the
    speech models tend to read them aloud. whole: keep each take whole (only
    its silence trimmed) instead of cutting it at the words Whisper found,
    for languages where Whisper's word timings are too loose to cut by."""
    label = who.capitalize()
    voice = {label: cast[who]["gemini_voice"]}
    best = None
    for k in range(1 if nonverbal else takes):
        key = _cache_path(cache_dir, "gemini-solo-raw", label, text, voice, k) if cache_dir else None
        if key and os.path.exists(key):
            clip, sr = sf.read(key)
            print(f"  solo {label} {text!r} take {k}: from the cache")
        elif CACHE_ONLY and best is not None:
            # the movie: a take the published run never made (it had fewer takes); keep to the recorded ones
            print(f"  solo {label} {text!r} take {k}: not in the cache, skipped (cache only)")
            continue
        else:
            clip, sr = gemini_speak([(label, text)], voice)
            print(f"  solo {label} {text!r} take {k}: NEW recording")
            if key:
                os.makedirs(cache_dir, exist_ok=True)
                sf.write(key, clip, sr)
        if nonverbal:
            return clip, sr
        span = split_scene(clip, sr, [("x", text)])
        words = transcribe(clip, sr)
        sc = score_take(text, words)
        print(f"  solo take {k} for {text!r}: {sc:.2f} {' '.join(w for w, _, _ in words)!r}")
        cut = clip if whole else cut_lines(clip, sr, span, ["x"]).get("x", clip)
        if best is None or sc > best[0] or k == pick:
            best = (sc if k != pick else 99, cut, sr)        # a picked take always wins
    return best[1], best[2]


def _cache_path(cache_dir, *key):
    import hashlib
    h = hashlib.sha1(json.dumps(key).encode()).hexdigest()[:16]
    return os.path.join(cache_dir, h + ".wav")


def say(text, voice, speed, pitch, emotion=0.5, pace=0.5, ref_dir="build/voice_refs",
        cache_dir=None, eleven_voice=None, stability=0.5, sfx=None):
    """sfx: {"prompt": ..., "seconds": ...} makes the line a generated sound
    effect instead of speech (screams and other non-words)."""
    engine = ENGINE if not (ENGINE == "elevenlabs" and not eleven_voice and not sfx) else "kokoro"
    key = (engine, text, voice, speed, emotion, pace, eleven_voice, stability, sfx, "v3")
    cache = _cache_path(cache_dir, *key) if cache_dir else None
    if cache and os.path.exists(cache):
        s, sr = sf.read(cache)
    else:
        if engine == "elevenlabs" and sfx:
            s, sr = eleven_sfx(sfx["prompt"], sfx.get("seconds", 2.0))
        elif engine == "elevenlabs":
            s, sr = _eleven_say(text, eleven_voice, stability)
        elif engine == "chatterbox":
            s, sr = _chatterbox_say(text, voice, speed, emotion, pace, ref_dir)
        else:
            s, sr = _kokoro_say(tts_text(text), voice, speed)
        if cache:
            os.makedirs(cache_dir, exist_ok=True)
            sf.write(cache, s, sr)
    return finish(np.asarray(s, dtype=np.float64), sr, pitch)


def finish(s, sr, pitch):
    """Trim silence, resample to the mix rate with the character's pitch."""
    peak = np.max(np.abs(s)) or 1.0
    loud = np.where(np.abs(s) > 0.03 * peak)[0]
    if len(loud):                        # generous tail: soft word endings stay
        s = s[max(0, loud[0] - int(0.03 * sr)): loud[-1] + int(0.25 * sr)]
    # a small pitch lift/drop by resampling gives each character a register
    n_out = int(len(s) * (SR / sr) / pitch)
    s = np.interp(np.linspace(0, len(s) - 1, n_out), np.arange(len(s)), s)
    return norm(s, 0.95)


# ------------------------------------------------------- episode-1 sounds

def sfx_pop():
    """A digital blip: what erasing a chunk of reality sounds like."""
    n = int(0.09 * SR)
    x = np.arange(n) / SR
    f = 1500 * np.exp(-x * 30) + 180
    blip = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.03)
    click = band(rng.standard_normal(n), 2000, 9000) * env(n, 0.0002, 0.004)
    return norm(blip + 0.4 * norm(click), 0.8)


def sfx_crackle(dur):
    n = int(dur * SR)
    out = np.zeros(n)
    k = (rng.random(n) < 0.0012) * rng.uniform(-1, 1, n)
    out += band(k, 1500, 9000)
    return norm(out, 0.35)


def sfx_whistle(dur):
    x = t(dur)
    f = 900 - 500 * x / dur
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.linspace(0.6, 0.0, len(x)), 0.3)


def sfx_sub_drop(dur):
    x = t(dur)
    f = 70 * np.exp(-x * 1.2) + 28
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(x), 0.02, dur * 0.6), 0.9)


def sfx_rumble_rise(dur, smooth=False):
    """Null rising: a slow cinematic braam over a sub swell (no noise). smooth: the buzz-free boom."""
    import music
    x = t(dur + 1.5)
    sub = np.sin(2 * np.pi * 36 * x) * np.minimum(1, x / dur) ** 2
    b = np.zeros(len(x))
    place(b, music.braam(min(3.5, dur + 1.2), smooth=smooth), max(0.0, dur - 1.0))
    return norm(0.6 * sub + b, 0.9)


def sfx_plunge(dur):
    """Falling into the void: rushing air that rises in pitch."""
    x = t(dur)
    air = band(rng.standard_normal(len(x)), 200, 2500) * np.linspace(0.3, 1, len(x))
    return norm(air, 0.6) + sfx_whistle(dur) * 0.5


def sfx_jingle():
    """Cheerful achievement jingle, completely wrong for the moment."""
    out = np.zeros(int(1.3 * SR))
    for i, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
        x = t(0.5)
        tone = sum(np.sin(2 * np.pi * f * h * x) / h ** 1.5 for h in (1, 2, 3, 4))
        place(out, tone * env(len(x), 0.003, 0.18), i * 0.09, 0.5)
    x = t(1.0)
    ding = sum(np.sin(2 * np.pi * 1568 * r * x) / (k + 1) for k, r in enumerate((1, 2.76, 5.4)))
    place(out, ding * env(len(x), 0.002, 0.35), 0.38, 0.6)
    return norm(out, 0.85)


def sfx_whoosh(dur=0.7):
    x = t(dur)
    return norm(band(rng.standard_normal(len(x)), 300, 3000) * np.sin(np.pi * x / dur) ** 2, 0.5)


def sfx_run(dur, step=0.16):
    out = np.zeros(int(dur * SR) + SR)
    k = 0.0
    while k < dur:
        place(out, sfx_step(), k, 0.7)
        k += step
    return out


def sfx_place():
    """A block snapping into place: a dense knock with a click on top."""
    x = t(0.22)
    knock = np.sin(2 * np.pi * 150 * x * (1 - 0.3 * x)) * env(len(x), 0.001, 0.05)
    click = band(rng.standard_normal(len(x)), 1500, 6000) * env(len(x), 0.0003, 0.008)
    return norm(knock + 0.5 * norm(click), 0.9)


def sfx_click():
    """A big plastic button going down."""
    out = np.zeros(int(0.3 * SR))
    for at, f in ((0.0, 2400), (0.06, 1600)):
        n = int(0.03 * SR)
        place(out, band(rng.standard_normal(n), f * 0.6, f * 1.6) * env(n, 0.0002, 0.006), at)
    place(out, sfx_thump(110, 0.2, 0.3), 0.0, 0.6)
    return norm(out, 0.8)


def sfx_respawn():
    """Popping back into existence: three quick rising blips and a sparkle."""
    out = np.zeros(int(0.6 * SR))
    for i, f in enumerate((660, 880, 1320)):
        x = t(0.12)
        place(out, np.sin(2 * np.pi * f * x) * env(len(x), 0.002, 0.05), i * 0.06, 0.6)
    x = t(0.35)
    place(out, band(rng.standard_normal(len(x)), 4000, 11000) * env(len(x), 0.005, 0.12), 0.15, 0.25)
    return norm(out, 0.8)


def sfx_groan(dur=0.9):
    """A blocky zombie: a low, wobbling, throaty moan."""
    x = t(dur)
    f = 95 + 18 * np.sin(2 * np.pi * 3.2 * x) - 25 * x / dur
    saw = 2 * ((np.cumsum(f) / SR) % 1.0) - 1
    voice = band(saw, 150, 900) + 0.4 * band(rng.standard_normal(len(x)), 200, 700)
    return norm(voice * env(len(x), 0.08, dur * 0.4), 0.6)


def sfx_growl(dur=1.2, pitch=1.0):
    """A scary zombie (the movie): a deep, wet, rasping growl from the chest,
    slow and uneven, with a gurgle and breath noise; no cartoon moan."""
    x = t(dur)
    f = pitch * (58 + 9 * np.sin(2 * np.pi * 1.7 * x) + 6 * np.sin(2 * np.pi * 5.3 * x + 1.0))
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = sum(np.sin(k * ph) / k ** 0.8 for k in range(1, 18))            # a rough, buzzy throat
    rasp = 1 + 0.6 * np.sin(2 * np.pi * (31 + 9 * np.sin(2 * np.pi * 0.9 * x)) * x)   # the rattle
    breath = band(rng.standard_normal(len(x)), 300, 2600) * (0.6 + 0.4 * np.sin(2 * np.pi * 2.1 * x))
    y = np.tanh(2.2 * (norm(tone) * rasp + 0.7 * norm(breath)))            # saturated, nasty
    shape = np.minimum(1, x / 0.12) * np.sin(np.pi * np.minimum(x / dur, 1)) ** 0.5
    return norm(band(y * shape, 70, 4200), 0.75)


def sfx_snarl(dur=0.7):
    """A zombie lunging at someone: a short, rising, ragged shriek-growl."""
    x = t(dur)
    f = 90 + 160 * np.minimum(1, x / (dur * 0.35))
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = sum(np.sin(k * ph) / k for k in range(1, 14))
    breath = band(rng.standard_normal(len(x)), 600, 5000)
    y = np.tanh(2.6 * (norm(tone) * (1 + 0.5 * np.sin(2 * np.pi * 38 * x)) + 0.8 * norm(breath)))
    return norm(y * env(len(x), 0.03, dur * 0.45), 0.85)


def sfx_slowmo(dur=1.6):
    """Slow motion: a low, stretched whoosh dropping in pitch, a sub under it."""
    x = t(dur)
    air = band(rng.standard_normal(len(x)), 120, 900) * np.sin(np.pi * x / dur) ** 1.5
    f = 55 * np.exp(-x * 0.6) + 22
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / dur)
    return norm(0.7 * norm(air) + norm(sub), 0.8)


def sfx_grass_step(heavy=False):
    """A foot on grass: a soft crunch of blades, and for a heavy body a dull thud under it."""
    out = np.zeros(int(0.25 * SR))
    for i in range(5):
        n = int(0.025 * SR)
        place(out, band(rng.standard_normal(n), 900, 5000) * env(n, 0.001, 0.008), 0.004 * i + 0.01 * rng.random(), 0.35)
    n = int(0.12 * SR)
    place(out, band(rng.standard_normal(n), 200, 1500) * env(n, 0.003, 0.03), 0.0, 0.6)
    if heavy:
        place(out, sfx_thump(70, 0.22, 0.4), 0.0, 0.9)
    return norm(out, 0.6 if heavy else 0.4)


def _formants(x, bands):
    return sum(g * band(x, lo, hi) for lo, hi, g in bands)


def sfx_zgroan(dur=1.2, pitch=1.0):
    """A zombie's groan (v7, the creator 2026-11-25: no buzz): breath forced through a throat, shaped into a
    low "uuurgh" by vowel formants, a soft rattle in its amplitude and only a faint sine voice under it (the old
    harmonic stack read as an electric buzz)."""
    x = t(dur)
    f0 = pitch * (90 + 8 * np.sin(2 * np.pi * 1.7 * x) - 12 * x / dur)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    voice = np.sin(ph) + 0.25 * np.sin(2 * ph)
    breath = rng.standard_normal(len(x))
    rattle = 1 + 0.3 * np.sin(2 * np.pi * (9 + 3 * np.sin(2 * np.pi * 0.8 * x)) * x)
    throat = _formants(breath, ((250, 650, 1.0), (850, 1250, 0.45), (2300, 2800, 0.08)))
    shape = np.minimum(1, x / 0.18) * np.sin(np.pi * np.minimum(x / dur, 1)) ** 0.7
    return norm((norm(throat) * rattle + 0.22 * voice) * shape, 0.7)


def sfx_droar(dur=1.2):
    """The dragon's roar (v7: no buzz): a huge breath through a throat, a deep chest under it (a few soft
    harmonics, low-passed), rising then falling, a slow rattle in the air."""
    x = t(dur)
    f0 = 48 + 26 * np.sin(np.pi * x / dur) ** 1.4
    ph = 2 * np.pi * np.cumsum(f0) / SR
    chest = sum(np.sin(k * ph) / k ** 2 for k in range(1, 6))
    chest = band(chest, 30, 420)
    air = rng.standard_normal(len(x))
    throat = _formants(air, ((180, 520, 1.0), (650, 1100, 0.6), (1400, 2600, 0.25)))
    rattle = 1 + 0.25 * np.sin(2 * np.pi * 11 * x)
    rise = 0.55 + 0.45 * np.sin(np.pi * x / dur)
    shape = np.minimum(1, x / 0.1) * np.sin(np.pi * np.minimum(x / dur, 1)) ** 0.6
    return norm((norm(throat) * rattle * rise + 0.5 * norm(chest)) * shape, 0.95)


def sfx_clink():
    """Iron on stone or iron: a short bright ring, inharmonic."""
    x = t(0.5)
    tone = sum(a * np.sin(2 * np.pi * f * x) for f, a in ((1240, 1.0), (2710, 0.6), (4130, 0.35), (5900, 0.2)))
    return norm(tone * np.exp(-x / 0.07) + 0.3 * band(rng.standard_normal(len(x)), 3000, 9000) * np.exp(-x / 0.01), 0.7)


def sfx_shatter():
    """Stone and plastic shattering: a hard crack, a spray of fragments, then pieces pattering down."""
    out = np.zeros(int(1.4 * SR))
    place(out, sfx_thump(90, 0.35, 1.0), 0.0, 1.0)
    n = int(0.05 * SR)
    place(out, band(rng.standard_normal(n), 1500, 9000) * env(n, 0.0005, 0.015), 0.0, 1.0)
    for i in range(22):
        n = int(rng.uniform(0.01, 0.03) * SR)
        place(out, band(rng.standard_normal(n), rng.uniform(1500, 3500), 9500) * env(n, 0.0005, 0.006),
              0.02 + rng.exponential(0.12), rng.uniform(0.15, 0.5))
    for i in range(9):
        place(out, sfx_clink(), 0.35 + rng.uniform(0, 0.8), rng.uniform(0.04, 0.1))
    return norm(out, 0.95)


def sfx_glass():
    """Glitch crystal shattering (Ep3's frozen players freed): a sharp crack, then a spray of bright ringing
    shards (glassy, inharmonic partials high up), pattering down for over a second."""
    out = np.zeros(int(1.8 * SR))
    n = int(0.04 * SR)
    place(out, band(rng.standard_normal(n), 2500, 12000) * env(n, 0.0003, 0.01), 0.0, 1.0)
    place(out, sfx_thump(140, 0.2, 1.0), 0.0, 0.5)
    for i in range(34):
        f = rng.uniform(2600, 7500)
        d = rng.uniform(0.08, 0.35)
        x = t(d)
        tone = sum(a * np.sin(2 * np.pi * f * r * x) for r, a in ((1, 1.0), (1.47, 0.5), (2.09, 0.3)))
        place(out, tone * np.exp(-x / (d / 4)), 0.01 + rng.exponential(0.22), rng.uniform(0.08, 0.3))
    return norm(out, 0.9)


def sfx_wingbeat(dur=2.0, rate=1.1):
    """Huge wings: a deep whump on every downstroke, the air torn by the membrane (no tone)."""
    out = np.zeros(int((dur + 0.6) * SR))
    k = 0.0
    while k < dur:
        n = int(0.45 * SR)
        xx = np.arange(n) / SR
        whump = band(rng.standard_normal(n), 30, 220) * np.sin(np.pi * xx / 0.45) ** 3
        flap = band(rng.standard_normal(n), 250, 1400) * np.exp(-((xx - 0.12) / 0.06) ** 2)
        place(out, norm(whump, 1.0) + 0.35 * norm(flap), k, 1.0)
        k += 1 / rate
    return norm(out, 0.9)


def sfx_burst():
    """The Noob breaking apart: a pop, a plastic clatter."""
    out = np.zeros(int(0.9 * SR))
    place(out, sfx_pop(), 0.0, 1.0)
    place(out, sfx_thump(300, 0.15, 1.0), 0.0, 0.7)
    for i in range(6):
        n = int(0.05 * SR)
        place(out, band(rng.standard_normal(n), 1200, 5000) * env(n, 0.0005, 0.012),
              0.2 + i * 0.07 + 0.03 * rng.random(), 0.5)
    return norm(out, 0.9)


def sfx_whir(dur):
    """The spinning bar: air cut twice a turn."""
    x = t(dur)
    air = band(rng.standard_normal(len(x)), 250, 2200)
    return norm(air * (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 0.8 * x))) * np.minimum(1, x / 0.3), 0.4)


def sfx_fuse(dur):
    """A lit fuse (our own): bright hiss with crackles, cut dead at the end
    (the TNT is deleted mid-hiss)."""
    x = t(dur)
    hiss = band(rng.standard_normal(len(x)), 2500, 9000) * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * x))
    crack = np.zeros(len(x))
    for _ in range(int(dur * 14)):
        i = rng.integers(0, max(1, len(x) - 200))
        crack[i:i + 120] += rng.uniform(0.4, 1.0) * np.exp(-np.arange(120) / 25) * rng.choice((-1, 1))
    return norm((hiss + 1.5 * crack) * np.minimum(1, x / 0.05), 0.5)


def sfx_rewind(dur):
    """Into the past: a tape spun backwards, rising, then a soft whoosh of air."""
    x = t(dur)
    f = 180 + 2600 * (x / dur) ** 2
    chirp = np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.3 * np.sin(2 * np.pi * 23 * x))) / SR))
    chirp = band(chirp, 300, 3500) * 0.35
    air = band(rng.standard_normal(len(x)), 600, 3000) * (x / dur) ** 1.5 * 0.25   # a breath of air, not hiss
    return norm((chirp + air) * np.minimum(1, x / 0.08) * np.minimum(1, (dur - x) / 0.05 + 0.001), 0.6)


def sfx_reverse_whoosh(dur=0.45, seed=71):
    """A reverse whoosh (Ep0 v6, the drop into black): air only, no tone - a reversed reverb swell of broadband noise,
    its band opening upward as it builds, at full level on the very last sample (the slam cuts it)."""
    r = np.random.default_rng(seed)
    x = t(dur)
    u = x / dur
    lo = band(r.standard_normal(len(x)), 150, 900)
    mid = band(r.standard_normal(len(x)), 900, 3500)
    hi = band(r.standard_normal(len(x)), 3500, 9000)
    env = (np.exp(4.0 * u) - 1) / (np.exp(4.0) - 1)            # a reverb tail, reversed
    sig = lo * (0.9 - 0.4 * u) + mid * (0.3 + 0.7 * u) + hi * u ** 2 * 0.8
    return norm(sig * env * np.minimum(1, (dur - x) / 0.003 + 0.0), 0.7)


def sfx_charge(dur):
    """Patch's eye charging: a whine rising in pitch, a tremolo speeding up,
    air rushing in underneath, ending on a deep hit and a burst of air."""
    x = t(dur)
    u = x / dur
    f = 160 * (1 + 11 * u ** 1.8)
    ph = 2 * np.pi * np.cumsum(f) / SR
    whine = (np.sin(ph) + 0.4 * np.sin(2.01 * ph) + 0.2 * np.sign(np.sin(0.5 * ph))) * (0.25 + 0.75 * u ** 1.5)
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(4 + 26 * u ** 2) / SR)
    air = band(rng.standard_normal(len(x)), 400, 7000) * u ** 2 * 0.8
    out = (whine * trem * 0.5 + air)
    hit = np.zeros(int(1.4 * SR))
    place(hit, sfx_thump(42, 0.6, 1.0), 0.0, 1.0)
    place(hit, sfx_whoosh(1.0), 0.0, 0.8)
    return norm(np.concatenate([out, hit]), 0.9)


def sfx_creak(dur=1.0):
    """A big tree creaking before it goes: slow, rough, rising wood groans
    (pulses of a low tone through a resonance), then a crack."""
    x = t(dur)
    f = 70 + 40 * (x / dur) + 12 * np.sin(2 * np.pi * 1.3 * x)
    ph = 2 * np.pi * np.cumsum(f) / SR
    pulses = (np.sin(2 * np.pi * np.cumsum(9 + 14 * x / dur) / SR) > 0.2).astype(float)
    tone = (np.sign(np.sin(ph)) * 0.5 + np.sin(2 * ph) * 0.5) * pulses
    out = band(tone, 120, 1600) * (0.3 + 0.7 * x / dur)
    crack = np.zeros(len(x))
    i = int(len(x) * 0.92)
    crack[i:i + 2400] = band(rng.standard_normal(2400), 1200, 7000)[:len(crack) - i] * np.exp(-np.arange(min(2400, len(crack) - i)) / 400)
    return norm(out + 1.6 * crack, 0.8)


def sfx_snap():
    """A portal slamming shut: a hard hit, a sub drop, a burst of glitch."""
    out = np.zeros(int(1.6 * SR))
    place(out, sfx_thump(48, 0.7, 1.0), 0.0, 1.0)
    place(out, sfx_sub_drop(1.2), 0.0, 0.8)
    place(out, sfx_glitch(0.15)[:int(0.5 * SR)], 0.02, 0.5)
    return norm(out, 0.95)


def sfx_suck(dur=1.2):
    """A portal swallowing everything back: rushing air that rises and is
    cut off, over a falling sub."""
    x = t(dur)
    air = band(rng.standard_normal(len(x)), 300, 4000) * np.linspace(0.2, 1.0, len(x)) ** 2
    air[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))
    f = 220 - 160 * x / dur
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.linspace(0.6, 0.0, len(x))
    return norm(norm(air) + 0.5 * tone + 0.6 * sfx_sub_drop(dur)[:len(x)], 0.9)


def sfx_crunch():
    """The pickaxe through the button: a heavy hit, plastic shattering."""
    out = np.zeros(int(1.0 * SR))
    place(out, sfx_thump(60, 0.6, 1.0), 0.0, 1.0)
    place(out, sfx_break(), 0.0, 0.9)
    for i in range(5):
        n = int(0.06 * SR)
        place(out, band(rng.standard_normal(n), 2500, 9000) * env(n, 0.0005, 0.015), 0.05 + i * 0.05, 0.5)
    return norm(out, 0.95)


def sfx_roar(dur=1.2):
    """The dragon's roar: a growling low buzz that rises and falls, with
    breath noise and a rough, rattling edge."""
    x = t(dur)
    f0 = 62 + 38 * np.sin(np.pi * x / dur) ** 1.5                  # pitch swells, then sinks
    ph = 2 * np.pi * np.cumsum(f0) / SR
    saw = sum(np.sin(k * ph) / k for k in range(1, 14))             # a buzzy, throaty tone
    rattle = 1 + 0.45 * np.sin(2 * np.pi * 27 * x)                  # the growl's flutter
    breath = band(rng.standard_normal(len(x)), 250, 3200)
    shape = np.minimum(1, x / 0.08) * np.sin(np.pi * np.minimum(x / dur, 1)) ** 0.6
    return norm((norm(saw) * rattle + 0.55 * norm(breath)) * shape, 0.95)


def sfx_flaps(dur=2.0, rate=1.3):
    """Big wingbeats: a low whump on every downstroke."""
    out = np.zeros(int((dur + 0.5) * SR))
    k = 0.0
    while k < dur:
        n = int(0.32 * SR)
        y = band(rng.standard_normal(n), 60, 900) * np.sin(np.pi * np.arange(n) / n) ** 2
        place(out, norm(y, 0.8), k, 1.0)
        k += 1 / rate
    return out


def sfx_quack(n=2):
    """A duck: a nasal, falling buzz, twice (a Roblox build of a duck can still quack)."""
    out = []
    for k in range(n):
        d = 0.17 if k == 0 else 0.21
        tt = np.arange(int(d * SR)) / SR
        f = 520 - 140 * tt / d - 30 * k
        ph = 2 * np.pi * np.cumsum(f) / SR
        saw = 2 * ((ph / (2 * np.pi)) % 1.0) - 1
        x = saw + 0.15 * rng.standard_normal(len(tt))
        X = np.fft.rfft(x)
        fr = np.fft.rfftfreq(len(x), 1 / SR)
        g = np.exp(-((fr - 1150) / 420) ** 2) + 0.6 * np.exp(-((fr - 2500) / 600) ** 2) + 0.15
        x = np.fft.irfft(X * g, n=len(x))
        env = np.minimum(1, tt / 0.012) * np.exp(-tt / (d * 0.6))
        out += [x * env, np.zeros(int(0.09 * SR))]
    return norm(np.concatenate(out), 0.8)


def sfx_servo(dur=0.5, pitch=1.0):
    """A robot joint moving (Patch's arms unfolding): a geared motor whine that rises
    and settles, with the fine ratchet of its teeth."""
    x = t(dur)
    u = x / dur
    f = pitch * (220 + 260 * np.sin(np.pi * u) ** 0.7)
    ph = 2 * np.pi * np.cumsum(f) / SR
    whine = np.sin(ph) + 0.5 * np.sin(2 * ph + 0.3) + 0.25 * np.sign(np.sin(3 * ph))
    teeth = (np.sin(2 * np.pi * np.cumsum(f * 0.18) / SR) > 0.6).astype(float)
    grit = band(rng.standard_normal(len(x)), 1500, 6000) * teeth * 0.5
    e = np.minimum(1, x / 0.03) * np.minimum(1, (dur - x) / 0.06 + 1e-3)
    return norm((whine * 0.35 + grit) * e, 0.5)


def sfx_clunk(pitch=1.0):
    """A heavy part locking into place: a hard low knock and a short metal ring."""
    out = np.zeros(int(0.6 * SR))
    place(out, sfx_thump(85 * pitch, 0.3, 0.9), 0.0, 1.0)
    n = int(0.45 * SR)
    x = np.arange(n) / SR
    ring = sum(a * np.sin(2 * np.pi * f * pitch * x) for f, a in ((1240, 0.5), (1873, 0.35), (2690, 0.2))) * np.exp(-x / 0.08)
    place(out, ring * 0.5, 0.004, 1.0)
    n2 = int(0.02 * SR)
    place(out, band(rng.standard_normal(n2), 2000, 8000) * env(n2, 0.0005, 0.006), 0.0, 0.6)
    return norm(out, 0.85)


def sfx_hiss(dur=0.4):
    """Air let out of a piston: a sharp start, falling away."""
    x = t(dur)
    h = band(rng.standard_normal(len(x)), 3000, 11000) * np.exp(-x / (dur * 0.45)) * np.minimum(1, x / 0.005)
    return norm(h, 0.45)


def sfx_chime(pitch=1.0):
    """An upgrade chime: a bright bell (inharmonic partials) with a sparkle tail."""
    out = np.zeros(int(1.4 * SR))
    for i, f in enumerate((1046.5, 1568.0)):
        x = t(1.1)
        bell = sum(np.sin(2 * np.pi * f * pitch * r * x) / (k + 1) ** 1.2 for k, r in enumerate((1, 2.0, 2.76, 4.07)))
        place(out, bell * env(len(x), 0.002, 0.32), i * 0.07, 0.55)
    x = t(0.6)
    place(out, band(rng.standard_normal(len(x)), 5000, 12000) * env(len(x), 0.004, 0.18), 0.05, 0.18)
    return norm(out, 0.8)


def sfx_scan(dur=1.2):
    """A scan line sweeping up a body: a soft rising digital tone with a shimmer."""
    x = t(dur)
    f = 300 + 900 * (x / dur) ** 1.4
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) * 0.6 + np.sign(np.sin(ph * 2)) * 0.12
    shimmer = band(rng.standard_normal(len(x)), 3000, 9000) * (0.5 + 0.5 * np.sin(2 * np.pi * 18 * x))
    e = np.sin(np.pi * np.clip(x / dur, 0, 1)) ** 0.7
    return norm((tone + 0.25 * norm(shimmer)) * e, 0.6)


def sfx_hum(dur, semi=0.0, sub=0.0):
    """The glitch block's hum: a soft low tone with a slow wobble and a faint digital grain (stepped, not
    buzzed: a few sines, lightly quantised, low-passed). semi: lower as the block grows; sub: a sub-rumble."""
    x = t(dur)
    f = 98.0 * 2 ** (semi / 12)
    wob = 1 + 0.004 * np.sin(2 * np.pi * 0.7 * x)
    ph = 2 * np.pi * np.cumsum(f * wob) / SR
    tone = np.sin(ph) + 0.35 * np.sin(2 * ph + 0.4) + 0.12 * np.sin(3 * ph + 1.1)
    tone = np.round(tone * 10) / 10                           # the grain: a light bit crush
    tone = band(tone, 30, 1400) * (0.8 + 0.2 * np.sin(2 * np.pi * 3.1 * x))
    if sub:
        tone = tone + sub * 1.4 * np.sin(np.pi * np.cumsum(f * wob) / SR)   # an octave under
    e = np.minimum(1, x / 0.25) * np.minimum(1, (dur - x) / 0.15 + 1e-3)
    return norm(tone * e, 0.5)


def sfx_zap():
    """A finger on the glitch: a crisp digital zap (a fast falling chirp and a hiss)."""
    x = t(0.18)
    f = 3200 * np.exp(-x * 30) + 380
    z = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + np.sin(2 * np.pi * np.cumsum(f) / SR)
    z = band(z, 300, 7000) * env(len(x), 0.001, 0.05)
    h = band(rng.standard_normal(len(x)), 4000, 11000) * env(len(x), 0.0005, 0.02)
    return norm(z + 0.5 * norm(h), 0.85)


def sfx_siphon(dur=0.6, big=False):
    """The respawn drawn into the block: a rising electric zip along the tether, then the block swelling
    (a heavy low thud). big: deeper, longer."""
    x = t(dur)
    f = 260 + (2600 if big else 2000) * (x / dur) ** 1.6
    ph = 2 * np.pi * np.cumsum(f) / SR
    zip_ = (np.sin(ph) + 0.25 * np.sin(3 * ph)) * (0.6 + 0.4 * (np.sin(2 * np.pi * 34 * x) > 0))
    crackle = band(rng.standard_normal(len(x)), 2500, 9000) * (rng.random(len(x)) < 0.02) * 3
    out = np.zeros(int((dur + 0.9) * SR))
    place(out, band(zip_, 150, 8000) * np.minimum(1, x / 0.05) + crackle * 0.3, 0.0, 0.55)
    place(out, sfx_thump(48 if big else 60, 0.8 if big else 0.6, 0.4), dur, 1.0)
    return norm(out, 0.9)


def sfx_ping(pitch=1.0):
    """A sonar ping from Patch's scan: a clean sine with a soft echo."""
    out = np.zeros(int(1.2 * SR))
    for i, g in enumerate((1.0, 0.35, 0.12)):
        x = t(0.5)
        place(out, np.sin(2 * np.pi * 1760 * pitch * x) * env(len(x), 0.002, 0.09), i * 0.18, g)
    return norm(out, 0.6)


def sfx_trill(dur=0.8):
    """Data read out: tiny fast blips at random pitches."""
    out = np.zeros(int((dur + 0.1) * SR))
    k = 0.0
    while k < dur:
        x = t(0.03)
        place(out, np.sin(2 * np.pi * float(rng.choice([1320, 1568, 1760, 2093, 2637])) * x) * env(len(x), 0.001, 0.012), k, 0.5)
        k += 0.035 + 0.02 * rng.random()
    return norm(out, 0.45)



# ------------------------------------------------------- episode-5 sounds (the movie)

def sfx_erase(dur=0.55, size=1.0):
    """The one deletion sound (every erased thing gets it, so the ear learns the rule): a dry digital tear
    (bit-crushed crackle) as the checkerboard sweeps over it, an inward air suction (a reversed breath,
    swelling to the end) and a sub vacuum drop, 60 -> 30 Hz; it stops dead (the thing is gone).
    size: bigger things tear longer and lower."""
    x = t(dur)
    n = len(x)
    noise = rng.standard_normal(n)
    held = np.repeat(noise[::24], 24)[:n]                       # sample-and-hold: a bit-crushed grain
    held = np.round(held * 3) / 3
    gate = (rng.random(n // 240 + 1) < 0.55).repeat(240)[:n]    # it tears in bursts
    tear = band(held * gate, 1800, 9000) * np.minimum(1, x / 0.02)
    suck = band(rng.standard_normal(n), 250 / size, 3200) * (x / dur) ** 2.2   # air pulled in, rising to the cut
    f = 60 * (0.5 ** (x / dur)) / size ** 0.25
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, x / 0.05)
    out = 0.25 * norm(tear) + 0.55 * norm(suck) + 0.8 * sub
    out[-int(0.004 * SR):] *= np.linspace(1, 0, int(0.004 * SR))   # cut dead
    return norm(out, 0.9)


def sfx_btool(size=1.0):
    """A BTools build: the selection box locks on (a magnetic UI click), a bright scan rises through it, and
    the part pops in. size: 0.5 a light rubbery pop (a duck), 1 a block, 2+ heavy (the statue: see slam)."""
    out = np.zeros(int(0.75 * SR))
    for at, f in ((0.0, 3200), (0.035, 2100)):                     # click-lock
        m = int(0.025 * SR)
        place(out, band(rng.standard_normal(m), f * 0.7, f * 1.4) * env(m, 0.0002, 0.005), at, 0.8)
    xs = t(0.36)
    f = 600 + 2400 * (xs / 0.36) ** 1.5                            # the scan sweeping up
    shimmer = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 38 * xs)) * env(len(xs), 0.03, 0.25)
    place(out, shimmer, 0.06, 0.25)
    xp = t(0.25)
    f0 = 260 / size ** 0.5
    pop = np.sin(2 * np.pi * f0 * xp * (1 + 0.8 * np.exp(-xp * 30))) * env(len(xp), 0.001, 0.06)
    place(out, pop + 0.3 * band(rng.standard_normal(len(xp)), 1200, 5000) * env(len(xp), 0.0003, 0.01), 0.42, 0.9)
    return norm(out, 0.85)


def sfx_slam(dur=1.4):
    """Something huge landing: a deep concrete boom with a dusty rumble tail (the statue)."""
    x = t(dur)
    f = 48 * np.exp(-x * 1.5) + 30
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(x), 0.003, 0.45)
    hit = band(rng.standard_normal(len(x)), 80, 1400) * env(len(x), 0.001, 0.07)
    dust = band(rng.standard_normal(len(x)), 300, 3000) * np.exp(-x / 0.5) * np.minimum(1, x / 0.08)
    return norm(boom + 0.6 * norm(hit) + 0.18 * norm(dust), 0.95)


def sfx_door(dur=1.6):
    """A wooden door swinging slowly open: a dry hinge creak (stick-slip squeaks speeding up then easing,
    through a wooden body), no crack."""
    x = t(dur)
    rate = 14 + 30 * np.sin(np.pi * np.minimum(1, x / (dur * 0.85))) ** 1.5
    ph = np.cumsum(rate) / SR
    pulse = np.exp(-((ph % 1.0) * 26)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * x))
    pitch = 520 + 260 * np.sin(np.pi * x / dur)
    squeak = np.sin(2 * np.pi * np.cumsum(pitch) / SR) * pulse
    body = band(squeak, 300, 2600) + 0.35 * band(pulse * rng.standard_normal(len(x)), 150, 900)
    out = body * env(len(x), 0.05, dur * 0.5)
    tail = np.ones(len(x))
    tail[-int(0.25 * SR):] = np.linspace(1, 0, int(0.25 * SR))
    return norm(out * tail, 0.8)


def sfx_gust(dur=2.4):
    """High-altitude wind whistling through an open doorway: a breathy roar with a hollow, wavering whistle."""
    x = t(dur)
    roar = band(rng.standard_normal(len(x)), 120, 1600) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.4 * x))
    f = 780 + 90 * np.sin(2 * np.pi * 0.55 * x) + 40 * np.sin(2 * np.pi * 1.7 * x)
    whistle = band(rng.standard_normal(len(x)), 1, 20000) * 0.0 + np.sin(2 * np.pi * np.cumsum(f) / SR)
    whistle *= 0.5 + 0.5 * np.sin(2 * np.pi * 0.9 * x + 1.0) ** 2
    shape = np.minimum(1, x / 0.6) * np.minimum(1, (dur - x) / 0.7)
    return norm((norm(roar) + 0.22 * whistle) * shape, 0.7)

def sfx_warp(dur=0.7):
    """Something squeezing out of a portal: a reversed shimmer rushing in, a pixel crackle, a bright chime."""
    out = np.zeros(int((dur + 1.4) * SR))
    x = t(dur)
    rush = band(rng.standard_normal(len(x)), 1500, 9000) * (x / dur) ** 2.5
    place(out, rush, 0.0, 0.45)
    for i in range(7):
        place(out, sfx_zap() * 0.25, dur * (0.45 + 0.07 * i), 0.4)
    place(out, sfx_chime(1.25), dur, 0.9)
    return norm(out, 0.85)


def sfx_fuse_rise(dur=1.4):
    """A lit TNT fuse in flight (Ep6): the hiss and crackle growing brighter and louder all the way
    ("tssssss-"); meant to be cut dead (`cut`) on the frame the TNT is deleted."""
    x = t(dur)
    u = x / dur
    hiss = band(rng.standard_normal(len(x)), 2000, 9500) * (0.6 + 0.4 * np.sin(2 * np.pi * (13 + 10 * u) * x))
    sizzle = band(rng.standard_normal(len(x)), 5000, 11000) * u ** 1.5
    crack = np.zeros(len(x))
    for _ in range(int(dur * 22)):
        i = rng.integers(0, max(1, len(x) - 200))
        crack[i:i + 120] += rng.uniform(0.3, 1.0) * (0.3 + 0.7 * i / len(x)) * np.exp(-np.arange(120) / 25) * rng.choice((-1, 1))
    out = (hiss * (0.35 + 0.65 * u ** 1.3) + 0.8 * sizzle + 1.5 * crack) * np.minimum(1, x / 0.04)
    return norm(out, 0.7)


def sfx_turbine(dur=1.6):
    """An emergency warp spinning up (Ep6's end): an electronic turbine whine rising fast in pitch, a
    rushing air bed and a sub swelling under it, ending at full tilt (the flash takes it)."""
    x = t(dur)
    u = x / dur
    f = 90 * (1 + 14 * u ** 2.2)
    ph = 2 * np.pi * np.cumsum(f) / SR
    whine = (np.sin(ph) + 0.5 * np.sin(2.002 * ph) + 0.25 * np.sin(3.01 * ph)) * (0.15 + 0.85 * u ** 1.6)
    air = band(rng.standard_normal(len(x)), 500, 8000) * u ** 2.2
    sub = np.sin(2 * np.pi * np.cumsum(40 + 25 * u) / SR) * u ** 1.2
    return norm(0.5 * whine + 0.5 * air + 0.6 * sub, 0.9)


def sfx_pressure(dur=4.0):
    """Room pressure in total silence: a faint sub-50 Hz swell, felt more than heard."""
    x = t(dur)
    sub = np.convolve(rng.standard_normal(len(x)), np.ones(SR // 60) / (SR // 60), "same")
    sub = band(sub, 18, 50) + 0.4 * np.sin(2 * np.pi * 38 * x) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.23 * x))
    return norm(sub * np.minimum(1, x / 0.6) * np.minimum(1, (dur - x) / 0.4 + 0.001), 0.8)


def mimic_voice(s, semi=-6.0, keep=0.55, pre_echo=1.5, ring=0.15, crush=0.15, room=0.25):
    """Something copying a character's own take (Ep6's unseen void "...Hi?"): the take pitched down `semi`
    semitones with its length only partly stretched (`keep`: 1 keeps the length, 0 a plain slowed tape: the
    voice still recognisably the Noob's, stretched wrong); a reverse-reverb pre-echo (`pre_echo` seconds of dark
    hall, reversed) sucking in before the word; a ring-mod and bit-crush layer `ring`/`crush` wet (hollow,
    digital); a dark room after."""
    p = 2 ** (semi / 12)
    slow = np.interp(np.linspace(0, len(s) - 1, int(len(s) / p)), np.arange(len(s)), s)   # down, longer
    v = stretch(slow, (1 / p) ** keep)                                                    # partly back
    i = np.arange(len(v))
    rm = v * np.sin(2 * np.pi * 63 * i / SR)
    cr = np.round(v / (np.max(np.abs(v)) or 1) * 12) / 12 * (np.max(np.abs(v)) or 1)
    v = v * (1 - ring - crush) + ring * rm * 1.6 + crush * cr
    n = int(pre_echo * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (0.38 * SR))
    ir = np.convolve(ir, np.ones(24) / 24, "same")                       # a dark hall
    wet = np.convolve(v[::-1], ir)[::-1]                                 # reversed: it swells into the word
    lead = len(wet) - len(v)
    wet = band(wet, 120, 3500)
    wet = wet / (np.max(np.abs(wet)) or 1) * (np.max(np.abs(v)) or 1) * 0.55
    out = wet.copy()
    out[lead:] += v
    m = int(1.2 * SR)
    tail = rng.standard_normal(m) * np.exp(-np.arange(m) / (0.4 * SR))
    tail = np.convolve(tail, np.ones(16) / 16, "same")
    rm_ = np.convolve(out, tail)[:len(out) + m]
    rm_ = rm_ / (np.max(np.abs(rm_)) or 1) * (np.max(np.abs(out)) or 1) * room
    out = np.concatenate([out, np.zeros(m)])
    out[:len(rm_)] += rm_[:len(out)]
    f = int(0.3 * SR)
    out[-f:] *= np.linspace(1, 0, f)
    return norm(out, 0.95)


SFX = {"step": lambda e: sfx_step(), "run": lambda e: sfx_run(e.get("dur", 2.0), e.get("step", 0.16)), "rumble_rise": lambda e: sfx_rumble_rise(e.get("dur", 2.0), e.get("smooth", False)), "chime": lambda e: sfx_chime(e.get("pitch", 1.0)), "scan": lambda e: sfx_scan(e.get("dur", 1.2)),
       "place": lambda e: sfx_place(), "roar": lambda e: sfx_roar(e.get("dur", 1.2)),
       "flaps": lambda e: sfx_flaps(e.get("dur", 2.0), e.get("rate", 1.3)), "suck": lambda e: sfx_suck(e.get("dur", 1.2)),
       "crunch": lambda e: sfx_crunch(), "click": lambda e: sfx_click(), "respawn": lambda e: sfx_respawn(),
       "groan": lambda e: sfx_groan(e.get("dur", 0.9)), "burst": lambda e: sfx_burst(),
       "whir": lambda e: sfx_whir(e.get("dur", 2.0)), "snap": lambda e: sfx_snap(),
       "pop": lambda e: sfx_pop(), "thump": lambda e: sfx_thump(e.get("freq", 70), 0.45, 0.6),
       "glitch": lambda e: sfx_glitch(e.get("dur", 0.3)), "portal": lambda e: sfx_portal(e.get("dur", 0.9)),
       "whoosh": lambda e: sfx_whoosh(e.get("dur", 0.7)), "break": lambda e: sfx_break(),
       "jingle": lambda e: sfx_jingle(), "sub_drop": lambda e: sfx_sub_drop(e.get("dur", 1.0)),
       "fuse": lambda e: sfx_fuse(e.get("dur", 1.0)), "rewind": lambda e: sfx_rewind(e.get("dur", 1.0)),
       "reverse_whoosh": lambda e: (rng.standard_normal(int(e.get("burn", 0) * SR)),     # the draws a replaced effect made,
                                     sfx_reverse_whoosh(e.get("dur", 0.45), e.get("seed", 71)))[1],  # so all after stays as it was
       "charge": lambda e: sfx_charge(e.get("dur", 1.8)), "creak": lambda e: sfx_creak(e.get("dur", 1.0)),
       "punch": lambda e: sfx_punch_wood(), "bird": lambda e: sfx_bird(),
       "heart": lambda e: sfx_heart(e.get("dub", False)),
       "ring": lambda e: sfx_ring(e.get("dur", 4.0)),
       "clip": lambda e: _clip_file(e["path"]), "quack": lambda e: sfx_quack(e.get("n", 2)),
       "servo": lambda e: sfx_servo(e.get("dur", 0.5), e.get("pitch", 1.0)), "clunk": lambda e: sfx_clunk(e.get("pitch", 1.0)),
       "hiss": lambda e: sfx_hiss(e.get("dur", 0.4)),
       "growl": lambda e: sfx_growl(e.get("dur", 1.2), e.get("pitch", 1.0)),
       "snarl": lambda e: sfx_snarl(e.get("dur", 0.7)), "slowmo": lambda e: sfx_slowmo(e.get("dur", 1.6)),
       "gstep": lambda e: sfx_grass_step(e.get("heavy", False)),
       "zgroan": lambda e: sfx_zgroan(e.get("dur", 1.2), e.get("pitch", 1.0)),
       "clink": lambda e: sfx_clink(), "glass": lambda e: sfx_glass(), "shatter": lambda e: sfx_shatter(), "droar": lambda e: sfx_droar(e.get("dur", 1.2)),
       "wingbeat": lambda e: sfx_wingbeat(e.get("dur", 2.0), e.get("rate", 1.1)),
       "hum": lambda e: sfx_hum(e.get("dur", 2.0), e.get("semi", 0.0), e.get("sub", 0.0)), "zap": lambda e: sfx_zap(),
       "siphon": lambda e: sfx_siphon(e.get("dur", 0.6), e.get("big", False)), "ping": lambda e: sfx_ping(e.get("pitch", 1.0)),
       "trill": lambda e: sfx_trill(e.get("dur", 0.8)), "crackle": lambda e: sfx_crackle(e.get("dur", 0.6)),
       "land": lambda e: sfx_land(0.6), "fall": lambda e: sfx_fall(e.get("dur", 0.6)), "warp": lambda e: sfx_warp(e.get("dur", 0.7)),
       "erase": lambda e: sfx_erase(e.get("dur", 0.55), e.get("size", 1.0)), "btool": lambda e: sfx_btool(e.get("size", 1.0)),
       "slam": lambda e: sfx_slam(e.get("dur", 1.4)), "door": lambda e: sfx_door(e.get("dur", 1.6)),
       "gust": lambda e: sfx_gust(e.get("dur", 2.4)), "fuse_rise": lambda e: sfx_fuse_rise(e.get("dur", 1.4)),
       "turbine": lambda e: sfx_turbine(e.get("dur", 1.6)), "pressure": lambda e: sfx_pressure(e.get("dur", 4.0)),
       "obsidian_boom": lambda e: sfx_obsidian_boom(e.get("dur", 3.2)), "plasma_hum": lambda e: sfx_plasma_hum(e.get("dur", 4.0)),
       "stone_groan": lambda e: sfx_stone_groan(e.get("dur", 0.9)), "flint": lambda e: sfx_flint(e.get("n", 2)),
       "vines": lambda e: sfx_vines(e.get("dur", 1.2)), "plasma_crack": lambda e: sfx_plasma_crack(e.get("dur", 0.8))}


def _clip_file(path):
    """A ready-made sound from the repo (mono, at SR), placed like any effect."""
    x, r = sf.read(path)
    x = x.mean(axis=1) if x.ndim > 1 else x
    if r != SR:
        x = np.interp(np.linspace(0, len(x) - 1, int(len(x) * SR / r)), np.arange(len(x)), x)
    return x


def sfx_heart(dub=False):
    """A heartbeat ("bom"): a deep, round thump (58 Hz), soft-attacked, with warm
    harmonics so a phone speaker can still play it; no click and no knock (a knock
    sounds like a table). "dub" is the softer second beat."""
    n = 0.5
    x = t(n)
    f0 = 64 if dub else 56
    sweep = 1 - 0.25 * x
    attack = np.minimum(1, x / 0.018)                        # soft: a pulse, not a hit
    decay = np.exp(-x / (0.09 if dub else 0.12))
    e = attack * decay
    body = np.sin(2 * np.pi * f0 * x * sweep)
    harm = 0.75 * np.sin(2 * np.pi * 2 * f0 * x * sweep) + 0.5 * np.sin(2 * np.pi * 3 * f0 * x * sweep) \
        + 0.28 * np.sin(2 * np.pi * 4 * f0 * x * sweep)
    y = np.tanh(1.6 * (body + harm) * e) / np.tanh(1.6)
    y = lowpass_simple(y, 520)                               # muffled, as if heard from inside
    return norm(y, 0.75 if not dub else 0.58)


def lowpass_simple(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for k in range(len(x)):
        acc = (1 - a) * x[k] + a * acc
        y[k] = acc
    return y


def sfx_ring(dur):
    """The ringing of total silence (anime slow motion): a thin high tone, swelling in and out."""
    x = t(dur)
    tone = np.sin(2 * np.pi * 3900 * x) + 0.4 * np.sin(2 * np.pi * 3907 * x)
    shape = np.minimum(1, x / 0.8) * np.minimum(1, (dur - x) / 0.5)
    return norm(tone * shape, 0.5)


def sfx_bird():
    """One small bird: three quick rising chirps (the silence breaking)."""
    out = np.zeros(int(0.75 * SR))
    for k, (t0, f0, f1) in enumerate(((0.0, 3200, 4300), (0.17, 3500, 4700), (0.36, 3000, 5200))):
        n = int(0.11 * SR)
        f = np.linspace(f0, f1, n)
        ch = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(n)
        out[int(t0 * SR):int(t0 * SR) + n] += ch * (0.7 + 0.15 * k)
    return norm(out)


def void_wind(length):
    n = int(length * SR)
    w = band(rng.standard_normal(n), 50, 320)
    return norm(w) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.09 * np.arange(n) / SR))


def evening_forest(length, crickets=(0.25, 1.0), seed=11):
    """Ep8's clearing at sunset into twilight (the creator, 2026-11-27: dry, outdoors, startlingly physical after
    Ep7's hollow archive): a light breeze through oak leaves (a soft low air bed, slow gusts, a leafy rustle on
    top that swells with each gust) and faint crickets fading in as the light goes (`crickets`: their level at the
    start and at the end, 0..1). Its own random generator: placing it never moves any other sound's noise."""
    r = np.random.default_rng(seed)
    n = int(length * SR)
    x = np.arange(n) / SR
    gust = 0.55 + 0.25 * np.sin(2 * np.pi * 0.07 * x + 1.3) + 0.2 * np.sin(2 * np.pi * 0.19 * x + 0.4)
    air = band(r.standard_normal(n), 60, 420)
    air = air / (np.std(air) or 1)
    rustle = band(r.standard_normal(n), 1800, 7500)
    flutter = np.convolve(np.abs(r.standard_normal(n)), np.ones(SR // 40) / (SR // 40), "same")
    rustle = rustle / (np.std(rustle) or 1) * flutter * np.clip(gust - 0.35, 0, None) ** 1.5
    out = 0.35 * air * gust + 0.5 * rustle
    out = out / (np.max(np.abs(out)) or 1) * 0.8
    lvl = np.interp(x, [0, length], [crickets[0], crickets[1]])
    for k, (f0, rate, every, pan) in enumerate(((4650, 32, 0.55, 1.0), (4300, 28, 0.73, 0.8), (5000, 36, 0.92, 0.6))):
        at = r.uniform(0.1, every)
        while at < length - 0.2:
            m = int(0.12 * SR)
            xx = np.arange(m) / SR
            pulses = (np.sin(2 * np.pi * rate * xx) > 0.3).astype(float) * np.hanning(m)
            ch = np.sin(2 * np.pi * f0 * xx) * pulses
            i = int(at * SR)
            seg = ch[:max(0, min(m, n - i))]
            out[i:i + len(seg)] += 0.09 * pan * seg * lvl[i]
            at += every * r.uniform(0.92, 1.08)
    return out


AMBIENCE = {"meadow": lambda n_, **k: ambience(n_), "evening": evening_forest}


def sfx_obsidian_boom(dur=3.2):
    """The portal self-igniting (Ep8's end): a deep, heavy subterranean THOOM (a 45 Hz body sagging to ~38 Hz with
    its second harmonic, a felt-not-heard sub), a dull stone knock on the front, and the oak leaves rattling in the
    shock for a moment after."""
    x = t(dur)
    f = 38 + 7 * np.exp(-x * 1.2)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * env(len(x), 0.006, dur * 0.38)
    knock = band(rng.standard_normal(len(x)), 60, 700) * env(len(x), 0.001, 0.09)
    rattle = band(rng.standard_normal(len(x)), 1600, 6500) * (0.6 + 0.4 * np.sin(2 * np.pi * 17 * x))
    rattle *= np.minimum(1, x / 0.05) * np.exp(-x / 0.45)
    return norm(body + 0.5 * norm(knock) + 0.12 * norm(rattle), 0.95)


def sfx_plasma_hum(dur=4.0):
    """A lit portal's violet plasma: a low electric hum (55 Hz and partials, two slightly detuned layers beating
    slowly), a shimmering band above it and a sparse crackle; swells in over 0.3 s."""
    x = t(dur)
    hum = sum(a * np.sin(2 * np.pi * h * 55 * x) for h, a in ((1, 1.0), (2, 0.55), (3, 0.3), (5, 0.12)))
    hum = hum + 0.6 * np.sin(2 * np.pi * 55.6 * x)
    shimmer = band(rng.standard_normal(len(x)), 2200, 4200) * (0.5 + 0.5 * np.sin(2 * np.pi * 5.3 * x) ** 2)
    crack = np.zeros(len(x))
    for _ in range(int(dur * 9)):
        i = rng.integers(0, max(1, len(x) - 300))
        crack[i:i + 240] += rng.uniform(0.2, 1.0) * np.exp(-np.arange(240) / 40) * rng.choice((-1, 1))
    crack = band(crack, 900, 9000)
    shape = np.minimum(1, x / 0.3) * np.minimum(1, (dur - x) / 0.15 + 0.001)
    return norm((norm(hum) + 0.18 * norm(shimmer) + 0.35 * norm(crack)) * shape, 0.85)


def sfx_stone_groan(dur=0.9):
    """Obsidian under strain (pre-lapping a hand gripping the frame): a low grinding groan, stick-slip pulses
    through a heavy stone body, the pitch sinking."""
    x = t(dur)
    rate = 34 - 12 * x / dur
    pulse = np.exp(-((np.cumsum(rate) / SR) % 1.0) * 9)
    grind = band(rng.standard_normal(len(x)) * pulse, 55, 520)
    tone = np.sin(2 * np.pi * np.cumsum(92 - 30 * x / dur) / SR) * pulse
    out = (norm(grind) + 0.4 * tone) * np.minimum(1, x / 0.12)
    return norm(out, 0.85)


def sfx_flint(n=2):
    """Flint and steel: `n` quick bright scrapes, each throwing a little shower of sparks."""
    out = np.zeros(int((0.32 * n + 0.5) * SR))
    for k in range(n):
        m = int(0.07 * SR)
        xx = np.arange(m) / SR
        scrape = band(rng.standard_normal(m), 2500, 11000) * env(m, 0.002, 0.05)
        ring = np.sin(2 * np.pi * (3100 + 400 * k) * xx) * np.exp(-xx / 0.03)
        place(out, norm(scrape) + 0.3 * ring, 0.32 * k, 0.8)
        for _ in range(9):
            s = int(0.006 * SR)
            spark = band(rng.standard_normal(s), 4000, 12000) * np.hanning(s)
            place(out, spark, 0.32 * k + rng.uniform(0.02, 0.3), rng.uniform(0.1, 0.35))
    return norm(out, 0.8)


def sfx_vines(dur=1.2):
    """Hanging vines and moss pulled clear by hand: a thick leafy rustle with a few tendrils snapping."""
    x = t(dur)
    rustle = band(rng.standard_normal(len(x)), 900, 6000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 2.3 * x)))
    rustle *= np.minimum(1, x / 0.08) * np.minimum(1, (dur - x) / 0.3 + 0.001)
    out = norm(rustle)
    for _ in range(4):
        i = int(rng.uniform(0.1, dur - 0.1) * SR)
        m = int(0.02 * SR)
        place(out, band(rng.standard_normal(m), 600, 4000) * np.exp(-np.arange(m) / (0.004 * SR)), i / SR, 0.7)
    return norm(out, 0.75)


def sfx_plasma_crack(dur=0.8):
    """One bright crack rippling across a portal's plasma sheet: a sharp electric snap, then a fizzing tail
    falling in pitch."""
    x = t(dur)
    snap = band(rng.standard_normal(len(x)), 1500, 12000) * env(len(x), 0.0005, 0.02)
    f = 2400 * np.exp(-x * 4) + 200
    fizz = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * band(rng.standard_normal(len(x)), 1000, 8000)
    fizz = band(fizz, 400, 7000) * np.exp(-x / 0.25)
    return norm(norm(snap) + 0.4 * norm(fizz), 0.8)


# ---- the movie's FINALE 2/5 (the creator, 2026-11-29: no cartoon sounds on the dramatic transitions)
def sfx_brass_hit(dur=2.2, pitch=1.0):
    """A low cinematic brass hit: a stack of detuned saws on D1/A1/D2 through a closing filter, a hard attack,
    a long dark tail, a sub under it."""
    x = t(dur)
    out = np.zeros(len(x))
    for f0, a in ((36.7, 1.0), (55.0, 0.7), (73.4, 0.6), (110.0, 0.25)):
        for det in (-0.006, 0.0, 0.007):
            ph = 2 * np.pi * f0 * pitch * (1 + det) * x
            out += a * (2 * ((ph / (2 * np.pi)) % 1.0) - 1)
    cut = 300 + 2200 * np.exp(-x * 3.0)
    lo = np.zeros(len(x))
    y = 0.0
    for i in range(0, len(x), 64):                    # a filter that closes (blockwise one-pole)
        a_ = np.exp(-2 * np.pi * cut[i] / SR)
        seg = out[i:i + 64]
        o = np.empty(len(seg))
        for j, v in enumerate(seg):
            y = (1 - a_) * v + a_ * y
            o[j] = y
        lo[i:i + 64] = o
    body = lo * env(len(x), 0.012, dur * 0.42)
    sub = np.sin(2 * np.pi * 36.7 * pitch * x) * env(len(x), 0.01, dur * 0.5)
    return norm(norm(body) + 0.6 * sub, 0.95)


def sfx_riser(dur=1.4):
    """A sharp cinematic riser: filtered noise and a bending tone climbing into the cut, ending dead (no tail)."""
    x = t(dur)
    u = x / dur
    nz = band(rng.standard_normal(len(x)), 400, 9000)
    nz = nz * (0.1 + 0.9 * u ** 2.2)
    f = 120 * 2 ** (4.5 * u ** 1.6)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * u ** 2
    out = norm(nz) * 0.6 + 0.4 * tone
    out[-int(0.006 * SR):] *= np.linspace(1, 0, int(0.006 * SR))
    return norm(out, 0.85)


def sfx_rip(dur=2.4):
    """The ground ripped apart: a long tearing crack (stone and earth splitting, sharp crackles running along it),
    roots snapping, a falling rumble of the land dropping away, a sub boom on the tear."""
    x = t(dur)
    tear = band(rng.standard_normal(len(x)), 150, 4000) * (np.abs(np.sin(2 * np.pi * 9 * x)) ** 3 + 0.3)
    tear *= np.minimum(1, x / 0.05) * np.exp(-x / (dur * 0.45))
    k = (rng.random(len(x)) < 0.003 * np.exp(-x / (dur * 0.5))) * rng.uniform(-1, 1, len(x))
    crack = band(k, 900, 9000)
    rum = band(rng.standard_normal(len(x)), 25, 180) * env(len(x), 0.15, dur * 0.7)
    boom = np.sin(2 * np.pi * np.cumsum(55 * np.exp(-x * 1.5) + 30) / SR) * env(len(x), 0.004, 0.9)
    return norm(0.55 * norm(tear) + 0.5 * norm(crack) + 0.7 * norm(rum) + 0.8 * boom, 0.95)


def sfx_deep_scan(dur=1.2):
    """Patch's scan, serious: a low pulsing sweep (no whistle), a fine digital grain riding on it."""
    x = t(dur)
    f = 95 + 40 * np.sin(np.pi * x / dur)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 14 * x)))
    tone = band(tone, 60, 1200)
    grain = band(rng.standard_normal(len(x)), 2500, 7000) * (np.sin(2 * np.pi * 14 * x) > 0.6)
    e = np.minimum(1, x / 0.08) * np.minimum(1, (dur - x) / 0.15)
    return norm((tone + 0.15 * norm(grain)) * e, 0.7)


def sfx_flash(dur=0.8):
    """A memory flash cut in: a soft reversed swell into a muffled film thump, a faint projector flutter."""
    x = t(dur)
    sw = band(rng.standard_normal(len(x)), 300, 3000) * np.minimum(1, x / (dur * 0.25)) ** 2 * (x < dur * 0.25)
    th = np.zeros(len(x))
    i0 = int(dur * 0.25 * SR)
    xx = x[:len(x) - i0]
    th[i0:] = np.sin(2 * np.pi * 70 * xx) * np.exp(-xx * 18)
    flutter = band(rng.standard_normal(len(x)), 800, 2500) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 24 * x)))
    flutter *= np.exp(-np.maximum(0, x - dur * 0.25) * 3) * (x > dur * 0.25)
    return norm(0.5 * norm(sw) + norm(th) + 0.08 * norm(flutter), 0.7)


SFX.update({"brass_hit": lambda e: sfx_brass_hit(e.get("dur", 2.2), e.get("pitch", 1.0)),
            "riser": lambda e: sfx_riser(e.get("dur", 1.4)), "rip": lambda e: sfx_rip(e.get("dur", 2.4)),
            "deep_scan": lambda e: sfx_deep_scan(e.get("dur", 1.2)), "flash": lambda e: sfx_flash(e.get("dur", 0.8))})


# ---------------------------------------------------------------- the movie's FINALE 3/5 (added; nothing above changed)
def sfx_sonar(dur=2.2):
    """Patch's scan meeting Null (3/5): one clean sci-fi sonar ping (a pure tone with a soft attack, a slight
    downward bend) and its echoes fading off into the void. No whistle, no warble."""
    out = np.zeros(int(dur * SR))
    x = t(0.9)
    f = 1180 * (1 - 0.04 * np.minimum(1, x / 0.9))
    p = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.2 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    p = p * np.minimum(1, x / 0.006) * np.exp(-x / 0.18)
    for k, (d, g) in enumerate(((0.0, 1.0), (0.32, 0.38), (0.64, 0.17), (0.96, 0.08), (1.28, 0.035))):
        place(out, band(p, 400, 6000 - 900 * k), d, g)
    return norm(out, 0.7)


def sfx_buried_chorus(dur=3.0, path="assets/clips/ep10/cells_chorus.wav"):
    """The copies inside Null (3/5): a faint, distorted chorus of Noob giggles buried low, muffled as if through
    his body: the cells' own chorus, cut into short syllables, pitched about (some up, some down), stuttered
    into "he-he-he" laughs, low-passed and smeared. For burying under everything (a low gain)."""
    here = os.path.dirname(os.path.abspath(__file__))
    fp = path if os.path.isabs(path) else os.path.join(here, "..", path)
    src, r_ = sf.read(fp)
    src = src.mean(axis=1) if src.ndim > 1 else src
    if r_ != SR:
        src = np.interp(np.linspace(0, len(src) - 1, int(len(src) * SR / r_)), np.arange(len(src)), src)
    talk = np.flatnonzero(np.abs(src) > 0.05 * (np.max(np.abs(src)) or 1))
    src = src[talk[0]:talk[-1]] if len(talk) > 10 else src
    out = np.zeros(int(dur * SR))
    g = np.random.default_rng(31)
    at = 0.0
    while at < dur - 0.2:
        k = g.uniform(0.72, 1.35)                                 # a voice higher or lower
        n = int(g.uniform(0.07, 0.12) * SR)
        i0 = int(g.integers(0, max(1, len(src) - n * 2)))
        syl = src[i0:i0 + int(n * k)]
        syl = np.interp(np.linspace(0, len(syl) - 1, n), np.arange(len(syl)), syl)
        syl = syl * np.hanning(n)
        for j in range(int(g.integers(2, 5))):                    # he-he-he
            place(out, syl * (0.85 ** j), at + j * n * 1.15 / SR, g.uniform(0.3, 0.8))
        at += g.uniform(0.08, 0.3)
    out = np.round(out * 12) / 12                                 # a little crushed (distorted)
    out = band(out, 180, 1400)                                    # muffled: through his body
    sm = rng.standard_normal(int(0.5 * SR)) * np.exp(-np.arange(int(0.5 * SR)) / (0.1 * SR))
    out = out + 0.4 * np.convolve(out, sm)[:len(out)] / (np.max(np.abs(sm)) * 30)
    sh = np.minimum(1, t(dur) / 0.5) * np.minimum(1, (dur - t(dur)) / 0.6)
    return norm(out * sh, 0.6)


def sfx_overload(dur=4.0):
    """Null's meltdown (3/5): no cartoon sounds. A straining low-end digital overload (a sub bending 40 -> 120 Hz,
    driven harder and harder), a metallic groan (inharmonic low partials, wavering), an overloaded digital screech
    climbing on top, crackling glass and static thickening to the peak."""
    x = t(dur)
    u = x / dur
    f = 40 * 3 ** (u ** 1.5)
    ph = 2 * np.pi * np.cumsum(f) / SR
    drive = 2 + 10 * u ** 1.4
    sub = np.tanh((np.sin(ph) + 0.6 * np.sin(2 * ph)) * drive) / np.tanh(drive)
    sub = band(sub, 25, 900) * (0.4 + 0.6 * u)
    wob = 1 + 0.03 * np.sin(2 * np.pi * 0.9 * x) + 0.02 * np.sin(2 * np.pi * 2.3 * x)
    groan = sum(a * np.sin(2 * np.pi * np.cumsum(f0 * wob * (1 - 0.15 * u)) / SR)
                for f0, a in ((73, 1.0), (151, 0.6), (233, 0.45), (389, 0.3), (611, 0.15)))
    groan = groan * (0.5 + 0.5 * np.sin(2 * np.pi * 0.45 * x)) * np.minimum(1, x / 0.6)
    fs = 1800 + 3600 * u ** 1.3 + 300 * np.sin(2 * np.pi * 11 * x)
    scr = np.sign(np.sin(2 * np.pi * np.cumsum(fs) / SR)) * 0.6 + np.sin(2 * np.pi * np.cumsum(fs * 1.5) / SR)
    hold = 8 + (24 * (1 - u)).astype(int)
    scr = np.array([scr[i - i % hold[i]] for i in range(len(scr))])         # bit-crushed: the digital edge
    scr = band(scr, 1200, 9000) * u ** 1.8
    cr = (rng.random(len(x)) < 0.002 + 0.02 * u ** 2) * rng.uniform(-1, 1, len(x))
    cr = band(cr, 1500, 11000)
    st = band(rng.standard_normal(len(x)), 3000, 10000) * (rng.random(len(x)) < 0.4) * u ** 2
    out = 0.9 * norm(sub) + 0.45 * norm(groan) + 0.32 * norm(scr) + 0.4 * norm(cr) + 0.12 * norm(st)
    return norm(out * np.minimum(1, (dur - x) / 0.01 + 0.0), 0.95)


def sfx_detonation(dur=4.5):
    """Null blowing apart (3/5): a massive, chest-rattling sub-bass detonation (a 60 -> 35 Hz hit with a long
    body), a blast of air, then a cascade of shattering crystalline voxels echoing off across the void."""
    out = np.zeros(int(dur * SR))
    x = t(dur)
    f = 35 + 25 * np.exp(-x * 2.2)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, x / 0.003) * np.exp(-x / 1.3)
    blast = band(rng.standard_normal(len(x)), 40, 2500) * np.exp(-x / 0.35) * np.minimum(1, x / 0.002)
    place(out, 1.0 * sub + 0.55 * norm(blast), 0.0)
    for i in range(46):                                         # the voxels shattering, thinning out, echoing
        at = 0.05 + rng.exponential(0.7)
        if at > dur - 0.6:
            continue
        g = 0.55 * np.exp(-at / 1.6)
        place(out, sfx_glass()[:int(0.9 * SR)] if i % 6 == 0 else sfx_clink(), at, g * (0.6 if i % 6 == 0 else 0.35))
    tail = rng.standard_normal(int(1.8 * SR)) * np.exp(-np.arange(int(1.8 * SR)) / (0.45 * SR))
    tail[:int(0.06 * SR)] = 0
    hi = band(out, 1500, 12000)
    out = out + 0.004 * np.convolve(hi, tail)[:len(out)]
    return norm(out, 0.98)


def sfx_breath(dur=0.5):
    """A quiet breath in, before a broken word (3/5: the Noob's "Sorry...")."""
    x = t(dur)
    b = band(rng.standard_normal(len(x)), 500, 5000) * np.sin(np.pi * np.clip(x / dur, 0, 1)) ** 1.5
    return norm(b, 0.25)


def sfx_tinnitus(dur=2.5):
    """After the blast (3/5): a high, ethereal ringing (two close tones beating) and a soft harmonic chime under it."""
    x = t(dur)
    tone = np.sin(2 * np.pi * 4100 * x) + 0.5 * np.sin(2 * np.pi * 4113 * x)
    harm = sum(a * np.sin(2 * np.pi * f0 * x) for f0, a in ((880, 0.5), (1320, 0.35), (1760, 0.25), (2640, 0.15)))
    shape = np.minimum(1, x / 0.05) * np.exp(-x / (dur * 0.6))
    return norm((0.6 * tone + 0.4 * harm * np.exp(-x / 0.9)) * shape, 0.5)


SFX.update({"sonar": lambda e: sfx_sonar(e.get("dur", 2.2)),
            "buried_chorus": lambda e: sfx_buried_chorus(e.get("dur", 3.0)),
            "overload": lambda e: sfx_overload(e.get("dur", 4.0)),
            "detonation": lambda e: sfx_detonation(e.get("dur", 4.5)),
            "breath": lambda e: sfx_breath(e.get("dur", 0.5)),
            "tinnitus": lambda e: sfx_tinnitus(e.get("dur", 2.5))})


# ------------------------------------------------------------- the movie's FINALE 4/5 (added; nothing above changed)
# each has its own random generator: placing one never moves any other sound's noise

def sfx_plank_push(seed=41):
    """A foot driving off an oak plank (4/5's leap): a crisp wooden crunch (a few dry cracks over a short knock)
    and a quick grit scrape of the sole sliding as it pushes. No thud, no boing."""
    r = np.random.default_rng(seed)
    out = np.zeros(int(0.6 * SR))
    x = t(0.12)
    place(out, np.sin(2 * np.pi * 145 * x) * np.exp(-x / 0.025), 0.0, 0.35)
    for k in range(5):
        n = int(r.uniform(0.006, 0.02) * SR)
        c = band(r.standard_normal(n), 1400, 6000) * np.exp(-np.arange(n) / (0.004 * SR))
        place(out, c, 0.004 + k * r.uniform(0.008, 0.02), r.uniform(0.5, 1.0))
    n = int(0.26 * SR)
    sc = band(r.standard_normal(n), 900, 4200) * np.abs(band(r.standard_normal(n), 20, 90)) * 3
    place(out, sc * np.sin(np.pi * np.arange(n) / n) ** 1.5, 0.03, 0.5)
    return norm(out, 0.8)


def sfx_air_rush(dur=2.0, seed=42):
    """Rushing air swelling as a body clears the ledge: wind noise opening up and getting louder, then easing."""
    r = np.random.default_rng(seed)
    x = t(dur)
    lo = band(r.standard_normal(len(x)), 120, 700)
    hi = band(r.standard_normal(len(x)), 700, 4200)
    u = x / dur
    shape = np.minimum(1, u / 0.35) ** 1.5 * np.minimum(1, (1 - u) / 0.45)
    return norm((lo * 0.7 + hi * u ** 0.7 * 0.6) * shape, 0.7)


def sfx_crystal_pulse(seed=43):
    """A faint crystalline heartbeat (the last cell's light): two soft glass tones, lub-dub, with a breath of air."""
    out = np.zeros(int(1.6 * SR))
    for k, (f, a) in enumerate(((1318.5, 1.0), (1174.7, 0.7))):
        x = t(1.2)
        g = sum(np.sin(2 * np.pi * f * m * x) / (j + 1) ** 1.4 for j, m in enumerate((1, 2.01, 3.03)))
        place(out, g * np.minimum(1, x / 0.012) * np.exp(-x / 0.35), 0.29 * k, a)
    return norm(out, 0.5)


def sfx_harp_swell(dur=3.5, rise=1.2, seed=44):
    """The light becoming the world (4/5): a soft cymbal swell rising into a harp glissando up D major, and a pure
    crystalline chord blooming at `rise` and ringing out. Warm, orchestral: no arcade chime."""
    r = np.random.default_rng(seed)
    out = np.zeros(int((dur + 0.5) * SR))
    n = int(rise * SR)
    cym = band(r.standard_normal(n), 3500, 12000) * np.linspace(0, 1, n) ** 2.5
    place(out, cym, 0.0, 0.35)
    tail = int(1.6 * SR)
    place(out, band(r.standard_normal(tail), 3500, 12000) * np.exp(-np.arange(tail) / (0.45 * SR)), rise, 0.3)
    scale = [62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86, 88, 90, 93]
    for k, m in enumerate(scale):
        f = 440.0 * 2 ** ((m - 69) / 12)
        x = t(2.5)
        s = (np.sin(2 * np.pi * f * x) + 0.4 * np.sin(4 * np.pi * f * x)) * np.exp(-x / 0.8) * np.minimum(1, x / 0.003)
        place(out, s, rise - 1.0 + k * 0.075, 0.16)            # a harp's sweep, not a quick arpeggio
    x = t(dur - rise + 0.5)
    ch = sum(np.sin(2 * np.pi * f * x) * a for f, a in ((587.3, 1.0), (739.99, 0.7), (880.0, 0.6), (1174.7, 0.45),
                                                       (1760.0, 0.25), (2349.3, 0.15)))
    place(out, ch * np.minimum(1, x / 0.08) * np.exp(-x / max(0.5, (dur - rise) * 0.55)), rise, 0.4)
    return norm(out, 0.8)


SFX.update({"plank_push": lambda e: sfx_plank_push(),
            "air_rush": lambda e: sfx_air_rush(e.get("dur", 2.0)),
            "crystal_pulse": lambda e: sfx_crystal_pulse(),
            "harp_swell": lambda e: sfx_harp_swell(e.get("dur", 3.5), e.get("rise", 1.2))})


def morning_meadow(length, seed=13, birds=1.0):
    """The world restored (4/5's end): a gentle morning breeze, cherry leaves rustling with each gust, and distant
    birdsong (several small birds, far apart). Its own random generator."""
    r = np.random.default_rng(seed)
    n = int(length * SR)
    x = np.arange(n) / SR
    gust = 0.55 + 0.25 * np.sin(2 * np.pi * 0.06 * x + 0.7) + 0.2 * np.sin(2 * np.pi * 0.17 * x + 2.1)
    air = band(r.standard_normal(n), 70, 500)
    air = air / (np.std(air) or 1)
    rustle = band(r.standard_normal(n), 2000, 8000)
    flutter = np.convolve(np.abs(r.standard_normal(n)), np.ones(SR // 40) / (SR // 40), "same")
    rustle = rustle / (np.std(rustle) or 1) * flutter * np.clip(gust - 0.3, 0, None) ** 1.5
    out = 0.3 * air * gust + 0.45 * rustle
    out = out / (np.max(np.abs(out)) or 1) * 0.8
    at = r.uniform(0.6, 1.4)
    while at < length - 0.8 and birds > 0:
        f0 = r.uniform(2600, 3800)
        for j in range(r.integers(2, 5)):
            m = int(r.uniform(0.06, 0.12) * SR)
            f = np.linspace(f0 * r.uniform(0.9, 1.0), f0 * r.uniform(1.15, 1.45), m)
            ch = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(m)
            i = int((at + j * r.uniform(0.11, 0.2)) * SR)
            seg = ch[:max(0, min(m, n - i))]
            out[i:i + len(seg)] += 0.07 * birds * r.uniform(0.5, 1.0) * seg
        at += r.uniform(1.3, 3.0)
    return out


AMBIENCE.update({"morning": lambda n_, seed=13: morning_meadow(n_, seed)})


def whisperize_first(x, keep=0.12, n=1024, hop=256):
    """The first whisper (the creator's choice). Turn a spoken take into a whisper. A whisper is breath through the same
    mouth shapes, with no voice under it: keep each moment's spectrum (the
    words) and throw away its phase (the pitch), so the vocal cords are gone
    and only the breath is left. `keep` mixes a trace of the real voice back in
    for clarity. A little extra air on top, the low end thinned."""
    win = np.hanning(n)
    pad = np.concatenate([np.zeros(n), x, np.zeros(n)])
    frames = [pad[i:i + n] * win for i in range(0, len(pad) - n, hop)]
    S = np.fft.rfft(np.array(frames), axis=1)
    mag = np.abs(S)
    f = np.fft.rfftfreq(n, 1 / SR)
    shape = np.clip((f - 120) / 500, 0, 1) * (1 + 0.6 * np.clip((f - 2500) / 3000, 0, 1))   # thin lows, air on top
    ph = np.exp(1j * rng.uniform(0, 2 * np.pi, mag.shape))
    Y = np.fft.irfft(mag * shape * ph, n=n, axis=1)
    out = np.zeros(len(pad))
    wsum = np.zeros(len(pad))
    for k, fr in enumerate(Y):
        out[k * hop:k * hop + n] += fr * win
        wsum[k * hop:k * hop + n] += win ** 2
    out = (out / np.maximum(wsum, 1e-6))[n:n + len(x)]
    out = norm(out, 0.9)
    return norm((1 - keep) * out + keep * norm(x, 0.9), 0.9)


def _lpc(frame, order):
    """Linear prediction coefficients (Levinson-Durbin): the shape of the mouth
    in this frame, as an all-pole filter 1 / A(z). -> (a[0..order], gain)."""
    r = np.correlate(frame, frame, "full")[len(frame) - 1:len(frame) + order]
    if r[0] <= 1e-9:
        return np.r_[1.0, np.zeros(order)], 0.0
    r = r.copy()
    r[0] *= 1.0001                                          # a hair of noise floor: always stable
    a = np.zeros(order + 1)
    a[0] = 1.0
    e = r[0]
    for i in range(1, order + 1):
        k = -(r[i] + np.dot(a[1:i], r[i - 1:0:-1])) / e
        a[1:i + 1] = a[1:i + 1] + k * np.r_[a[i - 1:0:-1], 1.0]
        e *= (1 - k * k)
        if e <= 0:
            break
    return a, float(np.sqrt(max(e, 0.0)))


def whisperize(x, keep=0.0, order=20, frame=0.025, hop=0.0125, air=0.35):
    """A whisper made the way a whisper is made: the same mouth shapes, moved
    by breath instead of voice. Each 25 ms frame's mouth shape (linear
    prediction) filters soft noise at the frame's own energy; the pieces are
    overlapped smoothly. `air` adds the breathy hiss on the consonants and
    edges; `keep` mixes back a trace of the real voice (0 = a pure whisper)."""
    n, h = int(frame * SR), int(hop * SR)
    win = np.hanning(n)
    pre = np.r_[x[0], x[1:] - 0.94 * x[:-1]]                 # pre-emphasis: the mouth's shape, not the throat's tilt
    out = np.zeros(len(x) + n)
    wsum = np.zeros(len(x) + n)
    noise = rng.standard_normal(len(x) + 2 * n)
    zi = np.zeros(order)
    for s0 in range(0, len(x) - n, h):
        seg = pre[s0:s0 + n] * win
        a, g = _lpc(seg, order)
        exc = noise[s0:s0 + n] * g
        y = np.zeros(n)                                     # the all-pole filter, run by hand (no scipy here)
        for t_ in range(n):
            acc = exc[t_]
            m = min(order, t_)
            if m:
                acc -= np.dot(a[1:m + 1], y[t_ - 1::-1][:m])
            y[t_] = acc
        out[s0:s0 + n] += y * win
        wsum[s0:s0 + n] += win ** 2
    out = out[:len(x)] / np.maximum(wsum[:len(x)], 1e-6)
    de = np.zeros_like(out)                                 # undo the pre-emphasis
    acc = 0.0
    for t_ in range(len(out)):
        acc = out[t_] + 0.94 * acc
        de[t_] = acc
    hiss = band(rng.standard_normal(len(x)), 2500, 9000) * _env(x, int(0.01 * SR))   # breath on the edges of words
    de = norm(de, 0.9) + air * norm(hiss, 0.9) * 0.25
    de = band(de, 140, 10000)
    if keep > 0:
        de = (1 - keep) * norm(de, 0.9) + keep * norm(x, 0.9)
    return norm(de, 0.9)



def patch_voice(s, soft=False):
    """Patch, a small machine: the low end cut (180 Hz), a very short metallic slap and a slow flanger
    blended in (about 10% wet, 5% when soft: the line that is meant to land as feeling)."""
    v = band(s, 180, 11000)
    n = len(v)
    i = np.arange(n)
    d = (0.0022 + 0.0014 * np.sin(2 * np.pi * 0.6 * i / SR)) * SR       # 0.8-3.6 ms, slowly moving
    fl = np.interp(np.clip(i - d, 0, n - 1), i, v)
    slap = np.concatenate([np.zeros(int(0.019 * SR)), v])[:n]
    wet = 0.05 if soft else 0.10
    out = v * (1 - wet) + wet * (0.6 * fl + 0.4 * band(slap, 900, 6000) * 2.0)
    return norm(out, np.max(np.abs(s)) or 1.0)

def null_voice(s, light=False, punch=False):
    """Null speaks with the Noob's voice: pitched down, doubled an octave
    lower, bit-crushed, with a reversed reverb swelling into each word.
    punch: a shout that hits at once: the pitch goes down but the word keeps
    its length (no slow-motion, no late octave echo), a short swell, driven."""
    def pitch(x, p):
        return np.interp(np.linspace(0, len(x) - 1, int(len(x) / p)), np.arange(len(x)), x)
    if punch:
        a = stretch(pitch(s, 0.76), 1 / 0.76)[:len(s)]      # deep, but the vowel stays a vowel
        b = stretch(pitch(s, 0.38), 1 / 0.38)[:len(s)]      # and the monster an octave under it
        a, b = np.pad(a, (0, len(s) - len(a))), np.pad(b, (0, len(s) - len(b)))
        v = np.tanh(1.8 * (a + 0.3 * b)) / np.tanh(1.8)
        v = np.round(v * 40) / 40
        tail = rng.standard_normal(int(0.5 * SR)) * np.exp(-np.arange(int(0.5 * SR)) / (0.12 * SR))
        rev = np.convolve(v[::-1], tail * 0.02)[:len(v)][::-1]
        lead = int(0.12 * SR)
        v = np.concatenate([np.zeros(lead), v])
        rev = np.concatenate([rev, np.zeros(lead)])
        room = np.convolve(v, rng.standard_normal(int(1.2 * SR)) * np.exp(-np.arange(int(1.2 * SR)) / (0.35 * SR)) * 0.012)[:len(v)]
        return norm(v + 0.4 * rev + room, 0.95)
    a = pitch(s, 0.8 if light else 0.62)      # light: the words still clear (an echo of the Noob)
    b = pitch(s, 0.4 if light else 0.31)[:len(a)]
    b = np.pad(b, (0, len(a) - len(b)))
    v = a + (0.15 if light else 0.35) * b
    v = np.round(v * 48) / 48                          # a light bit crush
    tail = rng.standard_normal(int(0.9 * SR)) * np.exp(-np.arange(int(0.9 * SR)) / (0.25 * SR))
    rev = np.convolve(v[::-1], tail * 0.02)[:len(v)][::-1]
    v = np.concatenate([np.zeros(int(0.35 * SR)), v])
    rev = np.concatenate([rev, np.zeros(int(0.35 * SR))])
    return norm(v + 0.6 * rev, 0.95)


# ----------------------------------------------------------------- timeline

def resolve_ref(beats, ref, length):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from kit.timeref import resolve
    return resolve(beats, ref, length)


def build(episode_path, out_dir, keep=None):
    """keep: an earlier timeline whose timing must not change (the frames are
    already rendered). New voices are placed at the old line starts; a take
    that runs long is sped up slightly (at most 10%) to fit."""
    ep = json.load(open(episode_path))
    global WHISPER_LANG, PIN_MODEL, CACHE_ONLY
    CACHE_ONLY = bool(ep.get("voices_cache_only"))
    WHISPER_LANG = ep.get("language", "en")
    PIN_MODEL = ep.get("tts_model")
    old = json.load(open(keep)) if keep else None
    old_lines = {ln["name"]: ln for ln in old["lines"]} if old else {}
    starts = sorted(a for a, _ in old["beats"].values()) if old else []
    cache_dir = os.getenv("VOICE_CACHE", os.path.join(out_dir, "voice_cache"))
    keeping = old is not None        # until an event says "retime"
    # the movie: every line exactly as an earlier run finished it (its voices-only track, cut at its line times)
    prep = {}
    vdir = os.getenv("VOICES_FROM")
    vfile = next((os.path.join(vdir, f) for f in ("voice.wav", "voice.flac")
                  if vdir and os.path.exists(os.path.join(vdir, f))), None)
    if vfile:       # an earlier run's prep, or a chapter folder in the repo (movie/epNN)
        vw, vsr = sf.read(vfile)
        if vw.ndim > 1:
            vw = vw.mean(axis=1)
        assert vsr == SR, vsr
        for ln in json.load(open(os.path.join(vdir, "timeline.json")))["lines"]:
            prep[ln["name"]] = np.asarray(vw[int(round(ln["start"] * SR)):int(round(ln["end"] * SR))], dtype=np.float64)
        print(f"voices from {vdir}: {sorted(prep)}")
        for ev in ep["events"]:                  # a line copying another line's own take (processed when placed)
            if "line" in ev and ev.get("mimic_of") in prep:
                prep[ev["name"]] = prep[ev["mimic_of"]]
    need = [ev.get("name") for ev in ep["events"] if "line" in ev and not ev.get("unused")]
    for ev in ep["events"]:                      # a line re-recorded on purpose is never taken from the old voices
        if "line" in ev and ev.get("new_take"):
            prep.pop(ev.get("name"), None)
    if prep and all(n in prep for n in need):
        pre = {}
    elif prep:
        # lines added to the movie ("new_take": the creator allowed new lines, November 15) are recorded in the
        # same voices; every other line must come exactly as it was finished
        added = [ev for ev in ep["events"] if "line" in ev and not ev.get("unused")
                 and (ev.get("name") not in prep or ev.get("new_take"))]
        if not all(ev.get("new_take") for ev in added):
            raise SystemExit(f"VOICES_FROM is missing lines: {[ev.get('name') for ev in added if not ev.get('new_take')]}")
        print(f"new takes (added lines): {[ev['name'] for ev in added]}")
        CACHE_ONLY = False          # only the added lines are in this request; nothing else can be re-recorded
        pre = gemini_lines(dict(ep, events=added), cache_dir) if ENGINE == "gemini" else {}
        CACHE_ONLY = bool(ep.get("voices_cache_only"))
    else:
        pre = gemini_lines(ep, cache_dir) if ENGINE == "gemini" else {}
    os.makedirs(out_dir, exist_ok=True)
    cursor = 0.0
    beats, lines, clips, impacts = {}, [], [], []
    fx_times = {}
    counts = {}
    for ev in ep["events"]:
        if ev.get("unused"):         # recorded with its scene (so the scene stays as approved), never placed
            continue
        if "pause" in ev:
            cursor += ev["pause"]
            continue
        if ev.get("retime"):
            keeping = False
        if "beat" in ev:
            name, dur = ev["beat"], ev["dur"]
            beats[name] = [cursor, cursor + dur]
            if name == "punch":
                impacts.append(cursor + PUNCH_AT)
            if name == "flurry":
                h = cursor + 0.12
                while h < cursor + dur - 0.05:
                    impacts.append(h)
                    h += FLURRY_GAP
            kind = ev.get("sfx")
            if keeping and name in old["beats"]:
                beats[name] = list(old["beats"][name])
                cursor = beats[name][0]
                dur = beats[name][1] - cursor
            if keeping and name in old.get("fx_times", {}):
                fx_times[name] = old["fx_times"][name]
            elif kind == "erasure":
                r = np.random.default_rng(ev.get("seed", 1))
                ts = np.sort(r.uniform(cursor + 0.2, cursor + dur - 0.2, ev.get("count", 40)))
                # the pops accelerate as the corruption closes in
                ts = cursor + 0.2 + (ts - cursor - 0.2) ** 0.8 * (dur - 0.4) ** 0.2
                fx_times[name] = [round(float(x), 3) for x in ts]
            elif kind == "bridge":
                n = ev.get("count", 14)
                fx_times[name] = [round(cursor + dur * 0.7 * i / (n - 1), 3) for i in range(n)]
            if kind == "steps" and "step_every" in ev:     # on the walk cycle's foot contacts
                clips.append((kind, cursor, (dur, ev["step_every"], ev.get("step_first", 0.1))))
            elif kind:
                clips.append((kind, cursor, dur))
            if ev.get("audio_clip"):                 # a ready-made clip's own sound
                clips.append(("file", cursor, ev["audio_clip"]))
            cursor += dur
        else:
            who = ev["line"]
            c = ep["cast"][who]
            pre_name = ev.get("name", f"{who}_{counts.get(who, 0) + 1}")
            if pre_name in prep:                           # finished already: placed as it is
                audio = prep[pre_name]
                if c.get("fx") == "patch":                  # Patch's machine voice on his reused takes too
                    audio = patch_voice(audio, soft=ev.get("patch_soft", False))
                if ev.get("mimic_of"):                     # something copying that take (Ep6's void "...Hi?")
                    audio = mimic_voice(audio, **ev.get("mimic", {}))
                if ev.get("presence"):                     # urgency on a shouted take: dB at 2.5-4 kHz
                    audio = audio + (10 ** (ev["presence"] / 20) - 1) * band(audio, 2500, 4000)
                if ev.get("gain_db"):                      # a take sat louder or softer in the scene
                    audio = audio * 10 ** (ev["gain_db"] / 20)
                for lo_, hi_, db_ in ev.get("eq", []):      # a band lifted or cut (dB), e.g. air up, the shout's mids down
                    audio = audio + (10 ** (db_ / 20) - 1) * band(audio, lo_, hi_)
            else:
                if pre_name in pre:
                    s_, sr_ = pre[pre_name]
                    audio = finish(np.asarray(s_, dtype=np.float64), sr_, c["pitch"])
                else:
                    audio = say(ev.get("eleven_text", ev["text"]) if ENGINE == "elevenlabs" else ev["text"],
                            c["voice"], c["speed"], c["pitch"],
                            emotion=ev.get("emotion", c.get("emotion", 0.5)),
                            pace=ev.get("pace", c.get("pace", 0.5)),
                            ref_dir=os.path.join(out_dir, "voice_refs"), cache_dir=cache_dir,
                            eleven_voice=c.get("eleven_voice"),
                            stability=ev.get("stability", c.get("stability", 0.5)),
                            sfx=ev.get("sfx_voice") if ENGINE == "elevenlabs" else None)
                if ep.get("gate") is not None:              # breaths and mouth noise down
                    audio = gate(audio, ep["gate"])
                if c.get("fx") == "null":
                    audio = null_voice(audio, light=ev.get("null_light", False), punch=ev.get("null_punch", False))
                if c.get("fx") == "patch":                  # Patch: a machine's voice, softer on the line that lands
                    audio = patch_voice(audio, soft=ev.get("patch_soft", False))
                if ev.get("whisper"):                       # a real whisper: the words without the voice's pitch
                    if ev.get("whisper") == "first":
                        audio = whisperize_first(audio, keep=ev.get("whisper_keep", 0.12))
                    else:
                        audio = whisperize(audio, keep=ev.get("whisper_keep", 0.0), air=ev.get("whisper_air", 0.35))
                if ev.get("fx") == "falling":
                    audio = norm(falling(audio), 0.95)
                if ev.get("slowmo"):                        # slow motion: the tape slowed (lower, longer), a dark room on it
                    k = float(ev["slowmo"])
                    audio = np.interp(np.linspace(0, len(audio) - 1, int(len(audio) / k)), np.arange(len(audio)), audio)
                    tail = rng.standard_normal(int(0.8 * SR)) * np.exp(-np.arange(int(0.8 * SR)) / (0.22 * SR))
                    audio = norm(audio + np.convolve(audio, tail * 0.01)[:len(audio)], 0.95)
                for b0, b1, db in ev.get("boost", []):    # a quiet word lifted (seconds into the line)
                    i0, i1 = int(b0 * SR), min(len(audio), int(b1 * SR))
                    ramp = min(int(0.03 * SR), (i1 - i0) // 2)
                    g = np.full(i1 - i0, 10 ** (db / 20))
                    g[:ramp] = np.linspace(1, g[0], ramp)
                    g[len(g) - ramp:] = np.linspace(g[0], 1, ramp)
                    audio = audio.copy()
                    audio[i0:i1] *= g
                if ev.get("deess"):                       # harsh "s" sounds softened (dB off 4.5-9 kHz)
                    audio = audio - (1 - 10 ** (-ev["deess"] / 20)) * band(audio, 4500, 9000)
                if ev.get("tighten"):                     # shorter pauses inside the line
                    audio = tighten(audio, ev["tighten"], floor=ep.get("tighten_floor", 0.03))
                if ev.get("speed", 1.0) != 1.0:                 # a little faster, same pitch
                    audio = stretch(audio, ev["speed"])
                if ev.get("trim") and len(audio) > ev["trim"] * SR:   # cut short, fading out
                    audio = audio[:int(ev["trim"] * SR)].copy()
                    f = int(ev.get("trim_fade", 0.25) * SR)
                    audio[-f:] *= np.linspace(1, 0, f)
                if ev.get("mute_start"):                       # a click before the first word: silenced in place
                    m = int(ev["mute_start"] * SR)
                    f = int(0.01 * SR)
                    audio = audio.copy()
                    audio[:m - f] = 0.0
                    audio[m - f:m] *= np.linspace(0, 1, f)
                if not ev.get("trim"):                         # a cut-off line ends where it was cut
                    audio = clean_tail(audio)
                quiet = any(w in ev.get("direction_text", "").lower() for w in ("whisper", "very quiet"))
                audio = level_line(audio, quiet=quiet)
                if ev.get("shout"):                         # a shout: driven a little (grit) and louder
                    pk = np.max(np.abs(audio)) or 1.0
                    audio = audio - band(audio, 20, 150) + 0.45 * band(audio, 2500, 4000)   # no rumble, presence (urgency)
                    pk = np.max(np.abs(audio)) or 1.0
                    audio = np.tanh(2.2 * audio / pk) / np.tanh(2.2) * pk * 10 ** (ev["shout"] / 20)
            if ev.get("together") and lines:              # said at the same time as the last line
                cursor = lines[-1]["start"]
            counts[who] = counts.get(who, 0) + 1
            name = ev.get("name", f"{who}_{counts[who]}")
            if keeping and name in old_lines:
                cursor = old_lines[name]["start"]
                nxt = next((x for x in starts if x > cursor + 0.01), cursor + 99)
                room = nxt + 0.1 - cursor
                if ev.get("slot") is not None:          # plays over what follows, on purpose
                    room = len(audio) / SR
                if len(audio) / SR > room:              # faster, same pitch
                    ratio = min(ep.get("fit_max", 1.10), len(audio) / SR / room)
                    audio = stretch(audio, ratio)
                    print(f"  {name}: sped up x{ratio:.2f} to fit its {room:.2f}s")
            if ep.get("declick"):                         # a take's first milliseconds faded in (a click at a cut)
                n = int(ep["declick"] * SR)
                z = int(ep.get("declick_blank", 0.0) * SR)     # a lone spike in the first samples: blanked, then the fade
                audio = np.asarray(audio, dtype=np.float64).copy()
                audio[:z] = 0.0
                audio[z:z + n] *= np.linspace(0, 1, len(audio[z:z + n]))
            dry_dur = None
            if ev.get("hall"):                            # this line's own reverb tail (decay s, wet), the tail kept
                def fftconvolve(a_, b_):                  # numpy only (the CI prep has no scipy)
                    n2 = 1 << int(np.ceil(np.log2(len(a_) + len(b_))))
                    return np.fft.irfft(np.fft.rfft(a_, n2) * np.fft.rfft(b_, n2), n2)[:len(a_) + len(b_) - 1]
                hv = ev["hall"]
                dry_dur = len(audio) / SR                 # the words' own end (captions, beats): not the tail's
                dec_, wet_ = float(hv.get("decay", 2.0)), float(hv.get("wet", 0.25))
                n_ = int(dec_ * 1.2 * SR)
                t_ = np.arange(n_) / SR
                ir = np.random.default_rng(int(hv.get("seed", 5))).standard_normal(n_) * np.exp(-6.91 * t_ / dec_)
                ir[:int(hv.get("predelay", 0.03) * SR)] = 0.0
                ir = band(ir, float(hv.get("hp", 150)), float(hv.get("lp", 5000)))
                dry = np.concatenate([np.asarray(audio, np.float64), np.zeros(n_)])
                wetx = fftconvolve(dry, ir)[:len(dry)]
                talk_ = np.abs(dry) > 0.01
                rv, rh = (np.sqrt(np.mean(dry[talk_] ** 2)), np.sqrt(np.mean(wetx[talk_] ** 2))) if talk_.any() else (0, 0)
                audio = dry * (1 - 0.5 * wet_) + (wetx * rv / rh * wet_ / (1 - wet_) if rh else 0.0)
                tail_ = np.flatnonzero(np.abs(audio) > 1e-4)
                audio = audio[:tail_[-1] + 1] if len(tail_) else audio
                if hv.get("fade_words"):                  # the words themselves fading into the echo
                    m_ = len(audio)
                    audio = audio * np.linspace(1.0, 0.35, m_) ** 0.8
            dur = len(audio) / SR
            lines.append({"name": name, "who": who, "text": ev["text"], "vo": ev.get("vo", False),
                          "caption": ev.get("caption", True), **{k: ev[k] for k in ("caption_size", "caption_y") if ev.get(k)},
                          "start": round(cursor, 3), "end": round(cursor + (dry_dur or dur), 3)})
            beats[name] = [cursor, cursor + (dry_dur or dur)]
            clips.append(("voice", cursor, audio))
            end_here = cursor + dur + ev.get("pad", 0.2)
            if ev.get("slot") is not None:        # the story moves on; the line plays over it
                end_here = cursor + ev["slot"]
            if ev.get("together") and len(lines) > 1:
                prev = lines[-2]
                prev_end = prev["start"] + ev["slot"] if ev.get("slot") is not None else prev["end"] + ev.get("pad", 0.2)
                end_here = max(end_here, prev_end)
            cursor = end_here
    length = old["length"] if keeping else cursor
    R = lambda ref: resolve_ref(beats, ref, length)  # noqa: E731

    if ep.get("mix_mode") == "flat":                # (Ep0 v7) no ducking: a flat gain structure (flat_mix, below)
        out, voice = flat_mix(ep, R, length, clips)
        return finish_build(ep, out, voice, out_dir, beats, impacts, fx_times, lines, length)
    mix = np.zeros(int((length + 0.5) * SR))
    voice = np.zeros_like(mix)
    amb_spec = ep.get("ambience")
    if amb_spec is None:                     # episode 2's original behaviour
        crack_at = beats.get("crack", [length])[0]
        amb_spec = [{"kind": "meadow", "from": 0, "to": crack_at}]
    for a in amb_spec:
        a0, a1 = R(a["from"]), R(a["to"])
        seg = AMBIENCE.get(a["kind"], void_wind)(a1 - a0, **({k: a[k] for k in ("crickets", "seed") if k in a}))
        if a.get("glitch_at") is not None:   # one bird call stutters
            g = int((R(a["glitch_at"]) - a0) * SR)
            if 0 < g < len(seg) - SR // 4:
                piece = seg[g:g + int(0.06 * SR)].copy()
                for k in range(4):
                    seg[g + k * len(piece):g + (k + 1) * len(piece)] = np.round(piece * 6) / 6
            place(mix, sfx_pop(), R(a["glitch_at"]) + 0.25, 0.25)
        cut = int(0.03 * SR)
        seg[-cut:] *= np.linspace(1, 0, cut)                   # hard cuts, on purpose
        if a.get("fade_in"):
            f = int(a["fade_in"] * SR)
            seg[:f] *= np.linspace(0, 1, f)
        if a.get("fade_out"):                                 # (4/5) a slow fade instead of the hard cut
            f = min(len(seg), int(a["fade_out"] * SR))
            seg[len(seg) - f:] *= np.linspace(1, 0, f)
        if a.get("duck"):                                     # (4/5) [from, to, dB] windows held lower (a voice over it)
            for d0, d1, db in a["duck"]:
                i0, i1 = int((R(d0) - a0) * SR), int((R(d1) - a0) * SR)
                g = np.ones(len(seg))
                i0c, i1c = max(0, i0), min(len(seg), i1)
                if i1c > i0c:
                    rr = int(0.15 * SR)
                    w = np.full(i1c - i0c, 10 ** (db / 20))
                    k_ = min(rr, len(w) // 2)
                    if k_:
                        w[:k_] = np.linspace(1, w[k_], k_)
                        w[-k_:] = np.linspace(w[-k_ - 1], 1, k_)
                    g[i0c:i1c] = w
                seg = seg * g
        if a.get("lp_sweep"):                                 # (5/5) [from, to, Hz]: a low-pass sweep down to Hz
            q0, q1, hz_ = a["lp_sweep"]
            seg = lp_sweep(seg, SR, int((R(q0) - a0) * SR), int((R(q1) - a0) * SR), float(hz_))
        place(mix, seg, a0, a.get("gain", 0.10))
    for kind, at, arg in clips:
        if kind == "voice":
            place(voice, edge_fade(arg), at, 1.0)
        elif kind == "portal":
            place(mix, sfx_portal(arg), at, 0.5)
        elif kind == "fall":
            place(mix, sfx_fall(arg), at, 0.5)
        elif kind == "land":
            place(mix, sfx_land(arg), at, 0.7)
        elif kind == "steps":
            dur, every, first = arg if isinstance(arg, tuple) else (arg, 0.25, 0.1)
            for i in range(int((dur - first) / every) + 1):
                place(mix, sfx_step(), at + first + i * every, 0.5)
        elif kind == "glitch":
            place(mix, sfx_glitch(arg), at, 0.55)
        elif kind == "break":
            place(mix, sfx_break(), at, 0.75)
        elif kind == "crackle":
            place(mix, sfx_crackle(arg), at, 0.5)
        elif kind == "run":
            place(mix, sfx_run(arg), at, 0.45)
        elif kind == "grab":
            place(mix, sfx_thump(90, 0.4, 0.6), at + 0.05, 0.8)
            place(mix, sfx_thump(70, 0.4, 0.5), at + 0.32, 0.6)
        elif kind == "sub_drop":
            place(mix, sfx_sub_drop(arg + 1.0), at, 0.8)
        elif kind == "rumble_rise":
            place(mix, sfx_rumble_rise(arg), at, 0.7)
        elif kind == "jingle":
            place(mix, sfx_jingle(), at + 0.1, 0.7)
        elif kind == "whoosh":
            place(mix, sfx_whoosh(), at, 0.6)
        elif kind == "file":
            x, r = sf.read(arg)
            x = x.mean(axis=1) if x.ndim > 1 else x
            if r != SR:
                x = np.interp(np.linspace(0, len(x) - 1, int(len(x) * SR / r)), np.arange(len(x)), x)
            place(mix, x, at, 1.0)
        elif kind == "plunge":
            place(mix, sfx_plunge(arg), at, 0.6)
        elif kind == "ledge":
            place(mix, sfx_thump(160, 0.3, 1.0), at, 0.7)
    from kit.timeref import spread
    for e in ep.get("sfx", []):                   # timed effects, not tied to a beat
        times = (spread(R(e["from"]), R(e["to"]), e["count"]) if "count" in e else [R(e["at"])])
        if "to" in e and "count" not in e:       # a sound that lasts until a moment
            e = dict(e, dur=R(e["to"]) - R(e["at"]))
        for h in times:
            clip = SFX[e["kind"]](e)
            if "cut" in e:                         # stopped dead at a moment (the freeze), not faded
                clip = clip[:max(0, int((R(e["cut"]) - h) * SR))]
            if "fade_at" in e:                     # (Ep0 v6) gone by a moment: an 80 ms fade, then nothing (no tail on)
                end_ = max(0, int((R(e["fade_at"]) - h) * SR))
                f_ = min(end_, int(0.08 * SR))
                clip = np.asarray(clip[:end_], dtype=np.float64).copy()
                if f_:
                    clip[end_ - f_:end_] *= np.linspace(1, 0, f_) ** 2
            place(mix, clip, h, e.get("gain", 0.6))
    for name, ts in fx_times.items():
        for k, h in enumerate(ts):
            place(mix, sfx_pop(), h, 0.35 + 0.25 * (k % 3 == 0))
        if name.startswith("bridge"):
            place(mix, sfx_thump(200, 0.35, 1.0), ts[0], 0.6)
            place(mix, sfx_whistle(1.4), ts[-1], 0.6)
    for h in impacts:
        place(mix, sfx_punch_wood(), h, 0.6)
    score = np.zeros_like(mix)
    import music
    for k, m in enumerate(ep.get("music", [])):
        m0, m1 = R(m["from"]), R(m["to"])
        kw = {"hit_at": R(m["hit_at"]) - m0} if m.get("hit_at") else {}
        if m.get("minimal"):
            kw["minimal"] = True
        if m.get("hard_end"):
            kw["hard_end"] = True
        if m.get("offset"):                     # carrying on the cue the last chapter ended on
            kw["offset"] = float(m["offset"])
        if m.get("open_tail"):                  # the next chapter carries it on: no fade at the end
            kw["open_tail"] = True
        if m.get("smooth"):                     # no square-wave buzz in the tension
            kw["smooth"] = True
        if m.get("sustain"):                    # the tension goes on after its hit (to the cut)
            kw["sustain"] = True
        if m.get("rise_over"):                  # the rise's length fixed (carrying a cue on across a cut)
            kw["rise_over"] = float(m["rise_over"])
        if m.get("fall_at") is not None:        # "deleted": where its high note falls (cue time, offset included)
            kw["fall_at"] = float(m["fall_at"])
        for kk_, vv_ in m.get("cue_kw", {}).items():   # a cue's own options (refs resolved to cue time)
            kw[kk_] = (R(vv_) - m0) if isinstance(vv_, str) else vv_
        x = music.render(m["cue"], m1 - m0, seed=m.get("seed", k), **kw)
        if m.get("fade_out"):                   # dies away by its own end (no hard stop), whatever tail the cue has
            end = min(len(x), int((m1 - m0) * SR))
            n = min(end, int(m["fade_out"] * SR))
            x = x[:end].copy()
            x[end - n:] *= np.linspace(1, 0, n) ** 2
        for q0, q1 in m.get("mutes", []):       # drops out dead for a gag (a shatter, a deadpan line), the groove
            a_ = max(0, int((R(q0) - m0) * SR))  # keeping time underneath so it comes back on the beat
            b_ = min(len(x), int((R(q1) - m0) * SR))
            if b_ > a_:
                f_ = min(int(0.012 * SR), (b_ - a_) // 2)
                g = np.zeros(b_ - a_)
                g[:f_] = np.linspace(1, 0, f_)
                g[len(g) - f_:] = np.linspace(0, 1, f_)
                x = x.copy()
                x[a_:b_] *= g
        for sw in m.get("swell", []):           # louder while nobody speaks, eased in and out
            s0, s1 = int((R(sw["from"]) - m0) * SR), int((R(sw["to"]) - m0) * SR)
            ramp = int(sw.get("ramp", 0.3) * SR)
            g = np.ones(len(x))
            g[max(0, s0):max(0, s1)] = sw["gain"]
            for i0, i1, up in ((s0 - ramp, s0, True), (s1, s1 + ramp, False)):
                a_, b_ = max(0, i0), min(len(x), i1)
                if b_ > a_:
                    r = np.linspace(0, 1, i1 - i0)[a_ - i0:b_ - i0]
                    g[a_:b_] = 1 + (sw["gain"] - 1) * (r if up else 1 - r)
            x = x * g
        place(score, x, m0, m.get("gain", 0.2))
    if ep.get("voice_air"):
        n_ = int(0.35 * SR)
        ir = rng.standard_normal(n_) * np.exp(-np.arange(n_) / (0.07 * SR))
        ir[:int(0.012 * SR)] = 0.0                               # the first reflection a little after the voice
        air = np.convolve(band(voice, 250, 6000), ir)[:len(voice)]
        air = air / (np.max(np.abs(air)) or 1) * np.max(np.abs(voice)) * float(ep["voice_air"])
        mix = mix + air
    duck = np.convolve(np.abs(voice) > 0.02, np.ones(SR // 10) / (SR // 10), "same")
    duck = np.clip(duck * 3, 0, 1)
    loud_ = [(int(R(w["from"]) * SR), int(R(w["to"]) * SR), float(w.get("cap_db", -14))) for w in ep.get("loud", [])]
    free_ = [(int(R(w["from"]) * SR), int(R(w["to"]) * SR)) for w in ep.get("unduck", [])]
    if free_:                                   # (5/5) no ducking there either (the voice is only a tail)
        for f0_, f1_ in free_:
            duck[max(0, f0_):max(0, f1_)] = 0.0
    held_ = [(int(R(w["from"]) * SR), int(R(w["to"]) * SR), float(w.get("margin_db", 9))) for w in ep.get("held", [])]
    out = voice + keep_under(voice, mix * (1 - 0.45 * duck) + score * (1 - 0.75 * duck), loud=loud_ or None,
                             free=free_ or None, held=held_ or None)
    if ep.get("voice_hall"):
        # a wide digital hall on the dialogue (Ep7's Memory Grid: an infinite hollow archive): a dense noise tail
        # falling 60 dB over `decay` s after a 25 ms pre-delay, fed the voices high-passed at `hp`; `wet` is the
        # plugin-style mix (the tail's RMS is wet / (1 - wet) of the voices'); optional `from`/`to` (refs) limit
        # it to part of the chapter. Added after the ducking so the tails between words are heard.
        from scipy.signal import fftconvolve
        vh = ep["voice_hall"]
        dec = float(vh.get("decay", 1.1))
        n_ = int(dec * 1.2 * SR)
        t_ = np.arange(n_) / SR
        hr = np.random.default_rng(int(vh.get("seed", 3)))
        ir = hr.standard_normal(n_) * np.exp(-6.91 * t_ / dec)
        ir[:int(0.025 * SR)] = 0.0
        ir = band(ir, 200, float(vh.get("lp", 6500)))                # a soft, slightly dark digital hall
        src = voice.copy()
        if "from" in vh or "to" in vh:
            h0 = int(R(vh.get("from", 0)) * SR)
            h1 = int(R(vh.get("to", "end")) * SR)
            src[:max(0, h0)] = 0.0
            src[h1:] = 0.0
        hall = fftconvolve(band(src, float(vh.get("hp", 250)), 9000), ir)[:len(voice)]
        w = float(vh.get("wet", 0.13))
        talk = np.abs(src) > 0.01
        rv = np.sqrt(np.mean(src[talk] ** 2)) if talk.any() else 0.0
        rh = np.sqrt(np.mean(hall[talk] ** 2)) if talk.any() else 0.0
        if rh > 0:
            out = out + hall * (rv / rh) * (w / (1 - w))
    for st in ep.get("stutters", []):              # the sound itself freezes: a slice repeats, then dead silence
        h, sl = int(R(st["at"]) * SR), int(st.get("slice", 0.06) * SR)
        piece = out[h - sl:h].copy()
        k = h
        for i in range(st.get("n", 4)):
            seg = piece * (st.get("decay", 0.85) ** i)
            seg[:48] *= np.linspace(0, 1, 48)
            out[k:k + sl] = seg[:len(out[k:k + sl])]
            k += sl
        quiet = int(st.get("silence", 0.0) * SR)     # what follows is cut (the voices stay)
        if quiet:
            out[k:k + quiet] = voice[k:k + quiet]
    out = master(out, voice)
    for vc in ep.get("vacuums", []):                # dead silence (everything, voices too) for an instant: the suction
        h0, h1 = int(R(vc["at"]) * SR), int((R(vc["at"]) + vc.get("dur", 0.2)) * SR)
        f_ = int(0.003 * SR)
        out = out.copy()
        out[h0 - f_:h0] *= np.linspace(1, 0, f_)
        out[h0:h1] = 0.0
    if ep.get("end_fade"):                         # the chapter's own ending: everything fades out by its last beat
        e1 = int(length * SR)
        n = int(ep["end_fade"] * SR)
        out = out.copy()
        out[max(0, e1 - n):e1] *= np.linspace(1, 0, min(n, e1)) ** 2
        out[e1:] = 0.0
    sf.write(os.path.join(out_dir, "audio.wav"), np.stack([out, out], 1).astype(np.float32), SR)
    if os.getenv("VOICE_STEM"):                    # the voices alone, for checking dubs
        sf.write(os.path.join(out_dir, "voice.wav"), voice.astype(np.float32), SR)

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from kit.timeref import resolve_overlays
    overlays = resolve_overlays(ep.get("overlays", []), beats, length)
    timeline = {"id": ep["id"], "fps": 24, "length": round(length, 3),
                "beats": {k: [round(a, 3), round(b, 3)] for k, (a, b) in beats.items()},
                "impacts": [round(h, 3) for h in impacts], "fx_times": fx_times,
                "lines": lines, "cast": ep["cast"], "overlays": overlays}
    with open(os.path.join(out_dir, "timeline.json"), "w") as f:
        json.dump(timeline, f, indent=1)
    return timeline


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("out_dir", nargs="?", default="build")
    ap.add_argument("--keep-timeline", help="re-voice only: keep this timeline's timing")
    args = ap.parse_args()
    tl = build(args.episode, args.out_dir, args.keep_timeline)
    print(json.dumps({k: tl[k] for k in ("length", "beats")}, indent=1))


# ------------------------------------------------------------- the movie's FINALE 5/5 (added; nothing above changed)

def sfx_thruster(dur=2.0, seed=51):
    """Patch's jet thrusters igniting (5/5): a crisp ignition crack, a hiss that catches into a roaring jet (band
    noise rising in pitch and body), a faint turbine whine on top, holding then easing as he levels out."""
    r = np.random.default_rng(seed)
    x = t(dur)
    u = np.minimum(1, x / 0.35)
    crack = band(r.standard_normal(len(x)), 1500, 9000) * np.exp(-x / 0.025)
    n = r.standard_normal(len(x))
    roar = band(n, 120, 900) * (0.4 + 0.6 * u) + band(n, 900, 5000) * 0.5 * u
    roar *= 1 + 0.15 * np.sin(2 * np.pi * 9 * x + r.uniform(0, 6))
    f = 900 + 1400 * u
    whine = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.06 * u
    e = np.minimum(1, (dur - x) / max(0.3, dur * 0.35))
    return norm((0.9 * crack + roar * 0.5 + whine) * e, 0.85)


def sfx_puff(seed=52):
    """A small tired thruster puff (Patch setting them down): a short soft breath of air with a falling hiss."""
    r = np.random.default_rng(seed)
    x = t(0.7)
    n = band(r.standard_normal(len(x)), 300, 3000) * np.minimum(1, x / 0.04) * np.exp(-x / 0.18)
    return norm(n, 0.6)


def sfx_horror_slam(seed=53):
    """The stinger (5/5's last frame): a sharp metallic glitch snap (a bit-crushed ring), then a chest-rattling
    sub-bass slam (a 34 Hz body falling to 26 Hz under a dull low thud), its tail cut by the black."""
    r = np.random.default_rng(seed)
    out = np.zeros(int(2.5 * SR))
    x = t(0.12)
    ring = (np.sin(2 * np.pi * 2350 * x) + 0.7 * np.sin(2 * np.pi * 3710 * x) + 0.5 * np.sign(np.sin(2 * np.pi * 517 * x)))
    ring = np.round(ring * 4) / 4 * np.exp(-x / 0.04)
    place(out, ring, 0.0, 0.45)
    place(out, band(r.standard_normal(int(0.06 * SR)), 2000, 10000) * np.exp(-t(0.06) / 0.012), 0.0, 0.6)
    x = t(2.4)
    f = 26 + 14 * np.exp(-x * 2.5)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, x / 0.006) * np.exp(-x / 0.9)
    thud = band(r.standard_normal(len(x)), 40, 220) * np.exp(-x / 0.12)
    place(out, sub * 1.0 + thud * 0.7, 0.03, 1.0)
    return norm(out, 0.95)


def sfx_void_static(dur=4.0, seed=54):
    """Distant echoing void static (5/5's descent): sparse crackles and short digital fizz bursts far away,
    smeared by a long dark echo."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    out = np.zeros(n)
    at = r.uniform(0.05, 0.3)
    while at < dur - 0.1:
        k = int(r.uniform(0.01, 0.08) * SR)
        b = band(r.standard_normal(k), 1200, 7000) * np.hanning(k) * r.uniform(0.3, 1.0)
        b = np.round(b * 6) / 6
        i = int(at * SR)
        out[i:i + len(b[:n - i])] += b[:n - i]
        at += r.exponential(0.22) + 0.03
    ir_n = int(1.4 * SR)
    ir = r.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / (0.35 * SR))
    wet = np.fft.irfft(np.fft.rfft(out, n + ir_n) * np.fft.rfft(band(ir, 200, 2500), n + ir_n))[:n]
    wet = wet / (np.max(np.abs(wet)) or 1)
    return norm(0.35 * out + wet, 0.6) * np.minimum(1, t(dur) / 0.8)


SFX.update({"thruster": lambda e: sfx_thruster(e.get("dur", 2.0), e.get("seed", 51)),
            "puff": lambda e: sfx_puff(),
            "horror_slam": lambda e: sfx_horror_slam(),
            "void_static": lambda e: sfx_void_static(e.get("dur", 4.0))})


def lp_sweep(seg, sr, i0, i1, hz_end, hz_start=16000.0):
    """(5/5) A smooth low-pass sweep over seg[i0:i1] from hz_start down to hz_end (log), held at hz_end after:
    overlapping Hann-windowed FFT blocks (numpy only)."""
    n = len(seg)
    blk, hop = 4096, 1024
    out = np.zeros(n + blk)
    wsum = np.zeros(n + blk)
    w = np.hanning(blk)
    f = np.fft.rfftfreq(blk, 1 / sr)
    src = np.concatenate([seg, np.zeros(blk)])
    for s in range(0, n, hop):
        c = s + blk // 2
        u = 0.0 if c <= i0 else 1.0 if c >= i1 else (c - i0) / max(1, i1 - i0)
        cut = hz_start * (hz_end / hz_start) ** u
        X = np.fft.rfft(src[s:s + blk] * w)
        y = np.fft.irfft(X / np.sqrt(1 + (f / cut) ** 6), blk)
        out[s:s + blk] += y * w
        wsum[s:s + blk] += w * w
    return out[:n] / np.maximum(wsum[:n], 1e-6)


# ------------------------------------------------------------- the movie's Episode 0 v6 (added; nothing above changed)
# each has its own random generator: placing one never moves any other sound's noise

def sfx_wood_scrape(dur=0.9, seed=61):
    """Hands and boots scrabbling for grip on oak planks (Ep0 v6's grab): several short, rough scrapes of different
    lengths, a dry grain on each (wood fibre), a knock or two where a hand slaps the edge. No whoosh, no boing."""
    r = np.random.default_rng(seed)
    out = np.zeros(int((dur + 0.3) * SR))
    at = 0.0
    while at < dur:
        n = int(r.uniform(0.07, 0.22) * SR)
        grain = band(r.standard_normal(n), 700, 3800) * np.abs(band(r.standard_normal(n), 15, 70)) * 3
        shape = np.sin(np.pi * np.arange(n) / n) ** 0.8
        place(out, grain * shape, at, r.uniform(0.5, 1.0))
        if r.random() < 0.35:                                   # a palm slapping the plank
            x = t(0.1)
            place(out, np.sin(2 * np.pi * r.uniform(120, 170) * x) * np.exp(-x / 0.02), at, 0.35)
        at += r.uniform(0.06, 0.16)
    return norm(out, 0.8)


def sfx_splinter(dur=1.0, seed=63):
    """Oak planks splitting (Ep0 v6: the bridge and the pier giving way): a hard crack, then a run of dry fibre
    snaps spreading along the grain, a low wooden groan under them, and small pieces knocking as they fall away."""
    r = np.random.default_rng(seed)
    out = np.zeros(int((dur + 0.4) * SR))
    x = t(0.18)
    place(out, np.sin(2 * np.pi * 95 * x) * np.exp(-x / 0.05), 0.0, 0.6)          # the body of the crack
    n = int(0.05 * SR)
    place(out, band(r.standard_normal(n), 800, 7000) * np.exp(-np.arange(n) / (0.008 * SR)), 0.0, 1.0)
    at = 0.03
    while at < dur * 0.7:                                                         # fibres snapping along the grain
        n = int(r.uniform(0.004, 0.015) * SR)
        c = band(r.standard_normal(n), 1500, 7000) * np.exp(-np.arange(n) / (0.003 * SR))
        place(out, c, at, r.uniform(0.25, 0.8) * (1 - at / dur))
        at += r.uniform(0.01, 0.05)
    n = int(dur * 0.8 * SR)
    g = np.arange(n) / SR
    groan = np.sin(2 * np.pi * np.cumsum(70 + 25 * np.sin(2 * np.pi * 3.1 * g)) / SR) * np.exp(-g / (dur * 0.3))
    place(out, band(groan, 50, 600), 0.02, 0.3)
    for k in range(4):                                                            # pieces knocking as they go
        x = t(0.08)
        place(out, np.sin(2 * np.pi * r.uniform(180, 320) * x) * np.exp(-x / 0.015), dur * r.uniform(0.3, 0.95), 0.25)
    return norm(out, 0.85)


def sfx_typewriter(seed=None):
    """One key of a title card being typed: a crisp mechanical tick with a little body (not a computer beep).
    No seed: each key its own (drawn from the build's random stream, so the run is still repeatable)."""
    r = np.random.default_rng(seed if seed is not None else int(rng.integers(1 << 30)))
    n = int(0.05 * SR)
    tick = band(r.standard_normal(n), 2000, 8000) * np.exp(-np.arange(n) / (0.002 * SR))
    x = t(0.05)
    body = np.sin(2 * np.pi * r.uniform(380, 460) * x) * np.exp(-x / 0.006)
    return norm(tick + 0.4 * body, 0.6)


SFX.update({"wood_scrape": lambda e: sfx_wood_scrape(e.get("dur", 0.9), e.get("seed", 61)),
            "splinter": lambda e: sfx_splinter(e.get("dur", 1.0), e.get("seed", 63)),
            "typewriter": lambda e: sfx_typewriter(e.get("seed"))})


def sfx_air_fall(dur=1.4, seed=71):
    """Something dropping away into a chasm: a whistle of AIR (band-passed noise whose band falls 1600 -> 450 Hz,
    swelling then fading as it goes), not a tone (the creator: no cartoon slide whistle)."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    noise = r.standard_normal(n + SR // 10)
    out = np.zeros(n)
    w = int(0.08 * SR)
    hop = w // 2
    win = np.hanning(w)
    for k in range(0, n - w, hop):
        u = k / max(1, n - w)
        fc = 1600 * (450 / 1600) ** u
        seg = band(noise[k:k + w + w], fc * 0.75, fc * 1.3)[:w]
        out[k:k + w] += seg * win
    e = np.sin(np.pi * np.clip(np.arange(n) / n, 0, 1)) ** 0.8 * np.linspace(1.0, 0.35, n)
    return norm(out * e, 0.5)


def sfx_digital_tear(dur=0.25, seed=73):
    """A glitch with no tune: bit-crushed noise bursts, sample-held and gated in a stutter, a short reverse-air
    suck at the end (no sine signal, no drone)."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    out = np.zeros(n + int(0.12 * SR))
    pos = 0
    while pos < n:
        seg = int(r.uniform(0.012, 0.045) * SR)
        hold = int(r.choice((6, 12, 24, 48)))
        x = band(r.standard_normal(seg), 300, 9000)
        x = np.repeat(x[::hold], hold)[:seg]
        x = np.round(x * 3) / 3 * env(seg, 0.0005, seg / SR * 0.7)
        out[pos:pos + seg] += x * r.uniform(0.5, 1.0)
        pos += seg + int(r.uniform(0.0, 0.03) * SR)
    m = int(0.12 * SR)
    suck = band(r.standard_normal(m), 800, 6000) * np.linspace(0, 1, m) ** 2
    out[n:n + m] += 0.5 * suck
    return norm(out, 0.7)


SFX.update({"air_fall": lambda e: sfx_air_fall(e.get("dur", 1.4), e.get("seed", 71)),
            "digital_tear": lambda e: sfx_digital_tear(e.get("dur", 0.25), e.get("seed", 73))})


# ------------------------------------------------------------- the movie's Ep0 v7: the flat mix (added; opt-in)
# The creator, 2026-12-04: "Delete all sidechain ducking on dialogue ... Lock a flat, stable gain structure":
# the dialogue at a steady level (a gentle 2:1 compressor only), the music flat under it with slow manual ramps
# (0.8-1.2 s) only where the scene changes, a continuous low ambience floor under every shot. An episode opts in
# with "mix_mode": "flat"; every level is in dB relative to the dialogue's loud level (the 95th percentile of its
# 400 ms RMS: the dialogue's "peaks" on a meter), so the spacing between the stems is exact whatever the loudness
# the chapter is mastered to. Nothing here changes any other episode.

def level95(x, sr=SR, win=0.4, hop=0.1, floor_db=35.0):
    """The loud level of a stem (dB): the 95th percentile of its 400 ms RMS over its active part (windows within
    floor_db of its loudest)."""
    w, h = int(win * sr), int(hop * sr)
    if len(x) < w:
        return 20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-12)
    from numpy.lib.stride_tricks import sliding_window_view
    r = np.sqrt(np.mean(sliding_window_view(np.square(x), w)[::h], axis=1)) + 1e-12
    d = 20 * np.log10(r)
    return float(np.percentile(d[d > d.max() - floor_db], 95))


def peak_level(x, sr=SR, win=0.1):
    """A short sound's level (dB): its loudest 100 ms RMS."""
    w = max(1, min(len(x), int(win * sr)))
    c = np.cumsum(np.concatenate([[0.0], np.square(x)]))
    return float(20 * np.log10(np.sqrt(np.max(c[w:] - c[:-w]) / w) + 1e-12))


def comp_2to1(x, thresh_db, ratio=2.0, knee_db=6.0, attack=0.010, release=0.200, sr=SR):
    """A gentle vocal compressor: an RMS detector (10 ms attack, 200 ms release), a soft knee, ratio:1 above the
    threshold. No make-up gain (levels are relative anyway)."""
    step = int(0.001 * sr)
    p = np.square(x[:len(x) // step * step]).reshape(-1, step).mean(axis=1)
    p = np.concatenate([p, [np.mean(np.square(x[len(x) // step * step:])) if len(x) % step else 0.0]])
    a_a, a_r = np.exp(-0.001 / attack), np.exp(-0.001 / release)
    lv = np.empty(len(p))
    s = 0.0
    for i, v in enumerate(p):
        s = a_a * s + (1 - a_a) * v if v > s else a_r * s + (1 - a_r) * v
        lv[i] = s
    d = 10 * np.log10(lv + 1e-14)
    over = d - thresh_db
    k = knee_db / 2
    gr = np.where(over <= -k, 0.0, np.where(over >= k, over, (over + k) ** 2 / (4 * k)))
    g_db = -(1 - 1 / ratio) * gr
    g = np.interp(np.arange(len(x)), np.arange(len(g_db)) * step + step / 2, 10 ** (g_db / 20))
    return x * g


def gain_curve(n, t0, keys, R, sr=SR):
    """A dB automation over a stem starting at t0: keys [[ref, dB], ...] (refs resolved to chapter time), linear
    in dB between keys, held before the first and after the last."""
    ts = np.array([R(k[0]) for k in keys], dtype=float)
    ds = np.array([float(k[1]) for k in keys], dtype=float)
    o = np.argsort(ts, kind="stable")
    tt = t0 + np.arange(n) / sr
    return 10 ** (np.interp(tt, ts[o], ds[o]) / 20)


def chasm_wind(length, seed=17):
    """The chasm (Ep0 v7): a steady low wind with slow gusts, no hiss (nothing above 1.2 kHz), its own generator."""
    r = np.random.default_rng(seed)
    n = int(length * SR)
    x = np.arange(n) / SR
    low = band(r.standard_normal(n), 45, 380)
    mid = band(r.standard_normal(n), 300, 1100)
    low, mid = low / (np.std(low) or 1), mid / (np.std(mid) or 1)
    gust = 0.86 + 0.09 * np.sin(2 * np.pi * 0.071 * x + 0.4) + 0.05 * np.sin(2 * np.pi * 0.19 * x + 2.0)   # steady
    return (low + 0.35 * mid * gust ** 2) * gust


def morning_soft(length, seed=13):
    """The morning (Ep0 v7: the roaring hiss deleted): a light low breeze (no leaf hiss) and the distant
    birdsong of morning_meadow."""
    b_ = morning_meadow(length, seed=seed, birds=1.0)
    air_only = morning_meadow(length, seed=seed, birds=0.0)
    birds = b_ - air_only
    r = np.random.default_rng(seed + 1)
    n = int(length * SR)
    x = np.arange(n) / SR
    breeze = band(r.standard_normal(n), 60, 600)
    breeze = breeze / (np.std(breeze) or 1) * (0.6 + 0.25 * np.sin(2 * np.pi * 0.06 * x + 0.7) + 0.15 * np.sin(2 * np.pi * 0.17 * x))
    return 0.05 * breeze + birds


AMBIENCE.update({"chasm": lambda n_, seed=17: chasm_wind(n_, seed), "morning_soft": lambda n_, seed=13: morning_soft(n_, seed)})


def sfx_wood_step(seed=0):
    """A soft foot on a wooden plank: a hollow knock and a little grit."""
    r = np.random.default_rng(900 + seed)
    x = t(0.16)
    knock = np.sin(2 * np.pi * (170 + r.uniform(-15, 15)) * x) * np.exp(-x / 0.03)
    grit = band(r.standard_normal(len(x)), 500, 3000) * np.exp(-x / 0.012)
    return norm(knock + 0.35 * grit, 0.6)


def sfx_skid(dur=0.35, seed=91):
    """Feet skidding to a stop on dusty planks: a rough friction scrape falling in pitch, a soft knock at the end."""
    r = np.random.default_rng(seed)
    x = t(dur)
    n = len(x)
    fc = 1800 - 1100 * x / dur
    noise = r.standard_normal(n)
    out = np.zeros(n)
    w = int(0.03 * SR)
    for k in range(0, n - w, w // 2):
        seg = band(noise[k:k + 2 * w], fc[k] * 0.6, fc[k] * 1.4)[:w] * np.hanning(w)
        out[k:k + w] += seg
    grain = 0.6 + 0.4 * (r.random(n // 120 + 1) > 0.5).repeat(120)[:n]
    out = out * grain * np.sin(np.pi * np.minimum(1, x / dur)) ** 0.5
    out = norm(out, 0.6)
    place(out, sfx_wood_step(3) * 0.7, dur - 0.08, 1.0)
    return out


def sfx_dissolve(dur=0.4, seed=93):
    """A soft digital deletion (no crackle): a filtered air that sweeps down and sucks out, a little sub."""
    r = np.random.default_rng(seed)
    x = t(dur)
    n = len(x)
    out = np.zeros(n)
    w = int(0.04 * SR)
    noise = r.standard_normal(n + 2 * w)
    for k in range(0, n - w, w // 2):
        u = k / n
        fc = 2400 * (300 / 2400) ** u
        out[k:k + w] += band(noise[k:k + 2 * w], fc * 0.7, fc * 1.3)[:w] * np.hanning(w)
    f = 90 * 0.5 ** (x / dur)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / dur)
    out = norm(out, 0.7) * np.sin(np.pi * x / dur) ** 0.7 + 0.5 * sub
    out[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
    return norm(out, 0.8)


def sfx_equip(seed=95):
    """A Roblox tool equip (soft): a quick rising shimmer and a light click into the hand."""
    r = np.random.default_rng(seed)
    x = t(0.3)
    f = 700 + 2000 * (x / 0.3) ** 1.3
    sh = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 30 * x)) * np.sin(np.pi * x / 0.3)
    out = np.zeros(int(0.38 * SR))
    place(out, sh * 0.5, 0.0, 1.0)
    m = int(0.02 * SR)
    place(out, band(r.standard_normal(m), 1500, 4500) * env(m, 0.0002, 0.004), 0.28, 0.6)
    place(out, sfx_thump(140, 0.1, 0.0), 0.28, 0.4)
    return norm(out, 0.7)


def sfx_portal_woosh(dur=0.8, seed=97):
    """A crisp portal opening: a swirling filtered air (a band that wobbles and opens upward, no hiss above 3 kHz)
    over a soft violet hum (D), a clean attack."""
    r = np.random.default_rng(seed)
    x = t(dur)
    n = len(x)
    noise = r.standard_normal(n + 4000)
    out = np.zeros(n)
    w = int(0.03 * SR)
    for k in range(0, n - w, w // 2):
        u = k / n
        fc = (350 + 1300 * u ** 0.6) * (1 + 0.25 * np.sin(2 * np.pi * 7 * u))
        out[k:k + w] += band(noise[k:k + 2 * w], fc * 0.6, min(3000, fc * 1.5))[:w] * np.hanning(w)
    hum = sum(a * np.sin(2 * np.pi * f_ * x) for f_, a in ((146.8, 1.0), (220.0, 0.5), (293.7, 0.3)))
    e = np.minimum(1, x / 0.02) * np.exp(-x / (dur * 0.55))
    return norm((norm(out) + 0.35 * hum) * e, 0.8)


def sfx_portal_close(dur=0.35, seed=99):
    """The portal snapping shut: a short reversed suck rising to a soft low pop."""
    r = np.random.default_rng(seed)
    x = t(dur)
    s = band(r.standard_normal(len(x)), 300, 2500) * (x / dur) ** 2.5
    out = np.zeros(len(x) + int(0.15 * SR))
    place(out, norm(s, 0.6), 0, 1.0)
    place(out, sfx_thump(110, 0.15, 0.1) * 0.5, dur - 0.01, 1.0)
    f = int(0.06 * SR)                       # no hard stop: the pop's tail fades out
    out[-f:] *= np.linspace(1, 0, f) ** 2
    return norm(out, 0.7)


def sfx_leaf_thud(seed=101):
    """A soft landing on grass under cherry trees: a dull body thud, a leafy rustle, no crack."""
    r = np.random.default_rng(seed)
    out = np.zeros(int(0.6 * SR))
    x = t(0.35)
    body = np.sin(2 * np.pi * 62 * x * (1 - 0.3 * x)) * env(len(x), 0.004, 0.09)
    place(out, body, 0, 1.0)
    m = int(0.45 * SR)
    rust = band(r.standard_normal(m), 700, 4000) * env(m, 0.01, 0.12)
    place(out, rust, 0.01, 0.25)
    return norm(out, 0.8)


SFX.update({"wood_step": lambda e: sfx_wood_step(e.get("seed", 0)), "skid": lambda e: sfx_skid(e.get("dur", 0.35)),
            "dissolve": lambda e: sfx_dissolve(e.get("dur", 0.4), e.get("seed", 93)),
            "equip": lambda e: sfx_equip(), "portal_woosh": lambda e: sfx_portal_woosh(e.get("dur", 0.8)),
            "portal_close": lambda e: sfx_portal_close(e.get("dur", 0.35)), "leaf_thud": lambda e: sfx_leaf_thud()})


def flat_mix(ep, R, length, clips):
    """The flat mix (see above). Returns (out, voice): the mastered mix and the dialogue stem.
    ep["flat"]: {"ratio": 2.0, "thresh_db": -6 (relative to the dialogue's loud level)}.
    ambience / music entries: "level_db" (relative), or "auto": [[ref, dB], ...] (relative, ramps written by hand).
    sfx entries: "level_db" (their loudest 100 ms, relative).
    ep["freeze_glitch"]: {"at": ref, "slice": s, "n": k}: the bed (music, ambience) freezes there: its last slice
    repeated k times, each a little quieter and darker, then nothing (the voices untouched)."""
    import music
    from kit.timeref import spread
    n = int((length + 0.5) * SR)
    voice = np.zeros(n)
    fl = ep.get("flat", {})
    vcl = [(at, edge_fade(arg)) for kind, at, arg in clips if kind == "voice"]
    for at, c in vcl:
        place(voice, c, at, 1.0)
    if fl.get("line_window"):                                # every line's loud level held inside a window (dB)
        lo_, hi_ = fl["line_window"]
        lall = level95(voice)
        voice = np.zeros(n)
        for at, c in vcl:
            d_ = level95(c) - lall
            place(voice, c, at, 10 ** ((min(hi_, max(lo_, d_)) - d_) / 20))
    lv0 = level95(voice)
    voice = comp_2to1(voice, lv0 + float(fl.get("thresh_db", -6.0)), ratio=float(fl.get("ratio", 2.0)))
    if ep.get("voice_air"):                                  # the same small room as the other mix, on the dialogue
        n_ = int(0.35 * SR)
        ir = np.random.default_rng(29).standard_normal(n_) * np.exp(-np.arange(n_) / (0.07 * SR))
        ir[:int(0.012 * SR)] = 0.0
        air = np.convolve(band(voice, 250, 6000), ir)[:len(voice)]
        air = air / (np.max(np.abs(air)) or 1) * np.max(np.abs(voice)) * float(ep["voice_air"])
    else:
        air = np.zeros(n)
    lv = level95(voice)
    ref = 10 ** (lv / 20)
    bed = np.zeros(n)                                        # music + ambience (what the freeze glitch freezes)
    fx = np.zeros(n)
    report = []

    def levelled(x, entry, t0, meas):
        if "auto" in entry:
            g = gain_curve(len(x), t0, entry["auto"], R)
        else:
            g = np.full(len(x), 10 ** (float(entry.get("level_db", -20)) / 20))
        return x / (10 ** (meas / 20)) * ref * g

    for a in ep.get("ambience", []):
        a0, a1 = R(a["from"]), R(a["to"])
        seg = AMBIENCE.get(a["kind"], void_wind)(a1 - a0, **({k: a[k] for k in ("seed",) if k in a}))
        seg = np.asarray(seg, dtype=np.float64)
        meas = level95(seg)
        f = int(a.get("fade_in", 0.03) * SR)
        if f:
            seg[:f] *= np.linspace(0, 1, f)
        f = min(len(seg), int(a.get("fade_out", 0.03) * SR))
        if f:
            seg[len(seg) - f:] *= np.linspace(1, 0, f)
        seg = levelled(seg, a, a0, meas)
        place(bed, seg, a0, 1.0)
        report.append(("amb " + a["kind"], a0, a1))
    for k, m in enumerate(ep.get("music", [])):
        m0, m1 = R(m["from"]), R(m["to"])
        kw = {}
        for kk_, vv_ in m.get("cue_kw", {}).items():
            kw[kk_] = (R(vv_) - m0) if isinstance(vv_, str) else vv_
        x = music.render(m["cue"], m1 - m0, seed=m.get("seed", k), hard_end=bool(m.get("hard_end")),
                         open_tail=bool(m.get("open_tail")), **kw)
        if m.get("fade_out"):
            q = min(len(x), int(m["fade_out"] * SR))
            x = x.copy()
            x[len(x) - q:] *= np.linspace(1, 0, q) ** 2
        meas = level95(x[int(m.get("measure_from", 0) * SR):])
        place(bed, levelled(x, m, m0, meas), m0, 1.0)
        report.append(("music " + m["cue"], m0, m1))
    for e in ep.get("sfx", []):
        times = (spread(R(e["from"]), R(e["to"]), e["count"]) if "count" in e else [R(e["at"])])
        if "to" in e and "count" not in e:
            e = dict(e, dur=R(e["to"]) - R(e["at"]))
        for h in times:
            clip = np.asarray(SFX[e["kind"]](e), dtype=np.float64)
            if "fade_at" in e:
                end_ = max(0, int((R(e["fade_at"]) - h) * SR))
                f_ = min(end_, int(0.08 * SR))
                clip = clip[:end_].copy()
                if f_:
                    clip[end_ - f_:end_] *= np.linspace(1, 0, f_) ** 2
            if not len(clip):
                continue
            clip = clip / (10 ** (peak_level(clip) / 20)) * ref * 10 ** (float(e.get("level_db", -12)) / 20)
            place(fx, clip, h, 1.0)
    fg = ep.get("freeze_glitch")
    if fg:
        import music as M_
        h = int(R(fg["at"]) * SR)
        sl = int(fg.get("slice", 0.042) * SR)
        piece = bed[h - sl:h].copy()
        k_ = h
        for i in range(int(fg.get("n", 6))):
            seg = M_.lowpass(np.pad(piece, (0, sl)), 6000 * 0.6 ** i)[:sl] * (0.82 ** i)
            seg = np.repeat(seg[::3], 3)[:sl]                     # crisp: held at a third of the rate (no static)
            f_ = int(0.002 * SR)
            seg[:f_] *= np.linspace(0, 1, f_)
            seg[-f_:] *= np.linspace(1, 0, f_)
            bed[k_:k_ + sl] = seg[:len(bed[k_:k_ + sl])]
            k_ += sl
    out = voice + air + bed + fx
    if os.getenv("FLAT_STEMS"):                              # the stems, for measuring the spacing (dB vs the dialogue)
        np.savez(os.getenv("FLAT_STEMS"), voice=voice, bed=bed, fx=fx, lv=lv,
                 parts=np.array([f"{a}|{b:.3f}|{c:.3f}" for a, b, c in report]))
    return master(out, voice), voice


def finish_build(ep, out, voice, out_dir, beats, impacts, fx_times, lines, length):
    """The end of build(): the chapter's end fade, the files, the timeline (shared by both mixes)."""
    if ep.get("end_fade"):
        e1 = int(length * SR)
        n = int(ep["end_fade"] * SR)
        out = out.copy()
        out[max(0, e1 - n):e1] *= np.linspace(1, 0, min(n, e1)) ** 2
        out[e1:] = 0.0
    sf.write(os.path.join(out_dir, "audio.wav"), np.stack([out, out], 1).astype(np.float32), SR)
    if os.getenv("VOICE_STEM"):
        sf.write(os.path.join(out_dir, "voice.wav"), voice.astype(np.float32), SR)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from kit.timeref import resolve_overlays
    overlays = resolve_overlays(ep.get("overlays", []), beats, length)
    timeline = {"id": ep["id"], "fps": 24, "length": round(length, 3),
                "beats": {k: [round(a, 3), round(b, 3)] for k, (a, b) in beats.items()},
                "impacts": [round(h, 3) for h in impacts], "fx_times": fx_times,
                "lines": lines, "cast": ep["cast"], "overlays": overlays}
    with open(os.path.join(out_dir, "timeline.json"), "w") as f:
        json.dump(timeline, f, indent=1)
    return timeline


def sfx_block_snap(seed=103):
    """A BTools part snapped into place (Ep0 v7, no bouncy pop): the selection box's magnetic click-lock, a short
    bright scan, a soft solid thunk as the part lands."""
    r = np.random.default_rng(seed)
    out = np.zeros(int(0.4 * SR))
    for at, f in ((0.0, 3000), (0.03, 2000)):
        m = int(0.02 * SR)
        place(out, band(r.standard_normal(m), f * 0.7, f * 1.3) * env(m, 0.0002, 0.004), at, 0.7)
    xs = t(0.2)
    f = 900 + 1800 * (xs / 0.2)
    place(out, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(xs), 0.01, 0.07), 0.02, 0.25)
    place(out, sfx_thump(150, 0.18, 0.15), 0.04, 0.6)
    return norm(out, 0.8)


SFX.update({"block_snap": lambda e: sfx_block_snap()})
