"""Narration. Every backend returns clips with word timings, so films re-time themselves.

Timing    silent, durations estimated from the text (for previews and voice-free versions)
Recorded  your own voice: one WAV per line, named by the number in the recording script
Kokoro    open-licence neural voice (Apache-2.0), added in speak.py once its files are present
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

SR = 48000


@dataclass
class Clip:
    dur: float
    words: list = field(default_factory=list)   # [(start, end), ...] in seconds, one per written word
    audio: np.ndarray | None = None             # mono float32 at 48 kHz


def syllables(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    if not w:
        return 0
    n = len(re.findall(r"[aeiouy]+", w))
    return max(1, n - (w.endswith("e") and not w.endswith("le") and n > 1))


def weight(w):
    """Rough spoken length of one written word, in syllables, plus the pause after it."""
    d = re.sub(r"[^\d]", "", w)
    s = syllables(w) + (len(d) * 1.6 + (len(d) > 2) if d else 0)
    pause = 1.7 if w[-1:] in ".?!:" else 0.8 if w[-1:] in ",;" else 0
    return max(s, 1) + 0.35, pause


class Timing:
    """No sound: how long a calm narrator at ~165 words a minute would take."""
    name = "timing"

    def __init__(self, rate=1.0):
        self.unit = 0.172 / rate

    def say(self, text):
        t, marks = 0.05, []
        for w in text.split():
            a, p = weight(w)
            marks.append((t, t + a * self.unit))
            t += (a + p) * self.unit
        return Clip(marks[-1][1] + 0.12, marks)


class Recorded:
    """Uses folder/001.wav, 002.wav ... in the order lines are first spoken."""
    name = "recorded"

    def __init__(self, folder, fallback=None):
        self.folder, self.fallback, self.seen = Path(folder), fallback or Timing(), {}

    def say(self, text):
        n = self.seen.setdefault(text, len(self.seen) + 1)
        f = self.folder / f"{n:03d}.wav"
        if not f.exists():
            return self.fallback.say(text)
        import soundfile as sf
        from scipy.signal import resample_poly
        x, sr = sf.read(f, dtype="float32", always_2d=True)
        x = x.mean(1)
        if sr != SR:
            x = resample_poly(x, SR, sr).astype(np.float32)
        env = np.convolve(np.abs(x), np.ones(960) / 960, "same")
        on = np.flatnonzero(env > env.max() * 0.04)
        x = x[max(on[0] - 1500, 0):on[-1] + 4000]
        est = Timing().say(text)
        k = (len(x) / SR) / est.dur
        return Clip(len(x) / SR, [(a * k, b * k) for a, b in est.words], x)


def get(name):
    """timing | a folder with your own recordings | the name of a neural voice (see speak.py)."""
    if name == "timing":
        return Timing()
    if Path(name).is_dir():
        return Recorded(name)
    from speak import Neural
    return Neural(name)
