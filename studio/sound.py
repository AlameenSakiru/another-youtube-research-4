"""Original music and effects, synthesised from scratch, so nothing can ever be claimed.

Every film passes its own Score (tempo, chords, instrument colours, seed). Scenes set an
intensity from 0 to 3 and layers fade in and out with the story. Effects are placed in beat
time and move with the narration.
"""
from __future__ import annotations

import json
import subprocess
import zlib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.signal import butter, fftconvolve, istft, sosfilt, stft

SR = 48000
TAU = 2 * np.pi


def hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def rng(*key):
    return np.random.default_rng(zlib.crc32("|".join(map(str, key)).encode()))


def ramp(n, a, b):
    return np.linspace(a, b, n, dtype=np.float32)


def adsr(n, a, r, hold=1.0):
    e = np.full(n, hold, np.float32)
    na, nr = min(int(a * SR), n), min(int(r * SR), n)
    e[:na] *= np.sin(ramp(na, 0, np.pi / 2)) ** 2
    e[n - nr:] *= np.cos(ramp(nr, 0, np.pi / 2)) ** 2
    return e


def lowpass(x, f, order=2):
    return sosfilt(butter(order, min(f, SR * 0.45), "low", fs=SR, output="sos"), x, axis=0).astype(np.float32)


def highpass(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x, axis=0).astype(np.float32)


@lru_cache(maxsize=256)
def table(f, tilt, top):
    """One cycle of a band-limited wave whose harmonics fall off as 1/h^tilt up to `top` Hz."""
    H = max(1, int(min(top, SR * 0.42) / f))
    p = np.arange(2049) / 2048
    w = sum(np.sin(TAU * h * p) / h ** tilt * np.exp(-(h * f / top) ** 2) for h in range(1, H + 1))
    return (w / np.abs(w).max()).astype(np.float32)


def osc(f, n, tab, phase=0.0, wob=0.0, rate=0.2):
    t = np.arange(n, dtype=np.float64) / SR
    ph = (f * t + phase + (wob * np.sin(TAU * rate * t + phase * 9) if wob else 0)) % 1.0
    i = ph * 2048
    k = i.astype(np.int32)
    return tab[k] * (1 - (i - k)).astype(np.float32) + tab[k + 1] * (i - k).astype(np.float32)


# ---------------------------------------------------------------- instruments (stereo out)
def pad(notes, dur, bright=1400, r=None):
    n = int(dur * SR)
    y = np.zeros((n, 2), np.float32)
    r = r or rng("pad")
    for m in notes:
        f = hz(m)
        for v in range(4):
            det = 2 ** ((v - 1.5) * 5.5 / 1200)
            p = 0.5 + (v - 1.5) * 0.28
            s = osc(f * det, n, table(round(f, 3), 1.15, bright), r.random(), 0.35, 0.11 + 0.07 * v)
            y[:, 0] += s * (1 - p)
            y[:, 1] += s * p
    return y * adsr(n, min(1.6, dur * 0.35), min(2.2, dur * 0.4))[:, None] / (len(notes) * 2.2)


def pluck(m, vel=1.0, kind="kalimba", pan=0.5, dur=1.8):
    n = int(dur * SR)
    t, f = np.arange(n, dtype=np.float32) / SR, hz(m)
    parts = {"kalimba": [(1, 1.0, 3.2), (2.0, 0.18, 6), (5.42, 0.16, 18), (8.9, 0.05, 30)],
             "glass": [(1, 0.9, 2.0), (2.01, 0.35, 2.8), (3.02, 0.20, 4.2), (4.98, 0.12, 7)],
             "marimba": [(1, 1.0, 7.5), (3.93, 0.25, 16), (9.2, 0.07, 32)],
             "keys": [(1, 1.0, 2.4), (2, 0.42, 3.4), (3, 0.20, 4.8), (4, 0.11, 6.5), (5, 0.06, 8), (6, 0.03, 10)],
             "string": [(h, 1 / h ** 1.25, 2.2 + 0.9 * h) for h in range(1, 12)]}[kind]
    s = sum(a * np.sin(TAU * f * k * t) * np.exp(-d * t) for k, a, d in parts if f * k < SR * 0.45)
    s *= np.minimum(1, t / 0.004) * vel * 0.5
    s[-600:] *= ramp(600, 1, 0)
    return np.stack([s * (1 - pan), s * pan], 1).astype(np.float32) * 1.5


def bass(m, dur, vel=1.0):
    n = int(dur * SR)
    t, f = np.arange(n, dtype=np.float32) / SR, hz(m)
    s = np.tanh((np.sin(TAU * f * t) + 0.30 * np.sin(TAU * 2 * f * t) + 0.10 * np.sin(TAU * 3 * f * t)) * 1.2) * adsr(n, 0.012, min(0.12, dur / 3)) * vel * 0.55
    return np.stack([s, s], 1).astype(np.float32)


def kick(vel=1.0):
    t = np.arange(int(0.42 * SR), dtype=np.float32) / SR
    s = np.sin(TAU * (44 * t + 9.0 * (1 - np.exp(-t * 34)) / 3.4)) * np.exp(-t * 9) * vel * 0.9
    return np.stack([s, s], 1).astype(np.float32)


def noise_hit(dur, lo, hi, decay, vel=1.0, r=None, pan=0.5):
    n = int(dur * SR)
    s = (r or rng("n")).normal(size=n).astype(np.float32) * np.exp(-np.arange(n) / SR * decay)
    s = highpass(lowpass(s, hi), lo) * vel
    return np.stack([s * (1 - pan), s * pan], 1) * 1.6


@lru_cache(maxsize=4)
def hall(seconds=2.6, dark=3800):
    r, n = rng("hall", seconds), int(seconds * SR)
    x = r.normal(size=(n, 2)).astype(np.float32) * np.exp(-np.arange(n) / SR * 6.9 / seconds)[:, None]
    x[:int(0.012 * SR)] = 0
    x = highpass(lowpass(x, dark), 180)
    return x / np.sqrt((x ** 2).sum(0))


def reverb(x, wet=0.25, seconds=2.6, dark=3800):
    h = hall(seconds, dark)
    w = np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in (0, 1)], 1).astype(np.float32)
    return x * (1 - wet * 0.35) + w * wet


def shaped(dur, center, spread, gain, seed="w", stereo=0.5):
    """Noise whose colour moves over time: whooshes, wind, waves."""
    n = int(dur * SR)
    r = rng(seed)
    out = []
    base = r.normal(size=n + 4096)
    for c in range(2):
        x = base * (1 - stereo) + r.normal(size=n + 4096) * stereo
        f, t, Z = stft(x, SR, nperseg=1024)
        u = np.clip(t / dur, 0, 1)
        lf = np.log2(np.maximum(f, 20))[:, None]
        Z *= np.exp(-0.5 * ((lf - np.log2(center(u))[None]) / spread(u)[None]) ** 2) * gain(u)[None]
        out.append(istft(Z, SR, nperseg=1024)[1][:n])
    y = np.stack(out, 1).astype(np.float32)
    return y / (np.abs(y).max() + 1e-9)


# ---------------------------------------------------------------- effects
def bump(u, peak=0.5, sharp=2.0):
    return np.where(u < peak, (u / peak) ** sharp, ((1 - u) / (1 - peak)) ** sharp)


def fx(kind, dur=None, seed=0):
    k = lambda u: np.full_like(u, 1.0)
    if kind == "whoosh":
        return shaped(1.0, lambda u: 300 + 2600 * np.sin(np.pi * u) ** 1.4, lambda u: 0.75 * k(u), lambda u: bump(u, 0.42, 2.2), f"wh{seed}") * 0.30, -0.42
    if kind == "tilt":
        a = shaped(1.6, lambda u: 220 * 2 ** (3.6 * u), lambda u: 0.55 * k(u), lambda u: bump(u, 0.7, 1.6), f"ti{seed}") * 0.26
        for i, m in enumerate((50, 57, 62, 66, 69)):
            p = pluck(m + 12, 0.32, "glass", 0.3 + 0.1 * i, 1.2)
            j = int((0.62 + 0.05 * i) * SR)
            q = min(len(p), len(a) - j)
            a[j:j + q] += p[:q]
        return a, 0.0
    if kind in ("rush", "drain"):
        d = dur or 3.4
        up = kind == "rush"
        return shaped(d, lambda u: (180 * 2 ** (2.6 * u) if up else 1200 * 2 ** (-2.4 * u)), lambda u: 1.0 * k(u), lambda u: bump(u, 0.72 if up else 0.3, 1.3), f"ru{seed}", 0.8) * 0.34, 0.0
    if kind == "wind":
        d = dur or 9.0
        r = rng("wind", seed)
        a, b = r.random(2) * 6
        return shaped(d, lambda u: 420 + 260 * np.sin(u * 7 + a) + 120 * np.sin(u * 17 + b), lambda u: 0.5 * k(u), lambda u: np.sin(np.pi * u) ** 0.6 * (0.7 + 0.3 * np.sin(u * 11 + b)), f"wi{seed}", 0.9) * 0.13, 0.0
    if kind == "sea":
        d = dur or 11.0
        return shaped(d, lambda u: 500 + 500 * np.maximum(np.sin(u * TAU * d / 5.2), 0), lambda u: 1.15 * k(u), lambda u: np.sin(np.pi * u) ** 0.5 * (0.28 + 0.72 * np.maximum(np.sin(u * TAU * d / 5.2), 0) ** 1.6), f"se{seed}", 0.9) * 0.17, 0.0
    if kind == "swell":
        return shaped(2.4, lambda u: 900 * 2 ** (2.6 * u), lambda u: 0.8 * k(u), lambda u: u ** 2.6 * (u < 0.985), f"sw{seed}", 0.7) * 0.22, -2.3
    if kind in ("boom", "hit"):
        L = 2.8 if kind == "boom" else 1.3
        t = np.arange(int(L * SR), dtype=np.float32) / SR
        s = np.sin(TAU * (38 * t + 14 * (1 - np.exp(-t * 18)) / 4)) * np.exp(-t * (1.7 if kind == "boom" else 4.0))
        s = np.stack([s, s], 1) * 0.62 + noise_hit(L, 90, 1500, 11, 0.30, rng("bm", seed))
        return reverb(s.astype(np.float32), 0.35, 2.6, 1800) * (0.85 if kind == "boom" else 0.62), 0.0
    if kind == "drone":
        d = dur or 7.0
        return pad([26, 38, 45], d, 260, rng("dr", seed)) * 0.55, 0.0
    if kind == "stop":
        t = np.arange(int(0.8 * SR), dtype=np.float32) / SR
        s = np.sin(TAU * np.cumsum(190 * np.exp(-t * 3.6)) / SR) * np.exp(-t * 3) * 0.25
        return np.stack([s, s], 1).astype(np.float32), 0.0
    if kind == "tick":
        return noise_hit(0.05, 1800, 7000, 120, 0.16, rng("tk", seed)), 0.0
    if kind == "bell":
        return reverb(sum(pluck(m, v, "glass", p, 3.4) for m, v, p in ((74, 0.42, .4), (81, 0.30, .6), (86, 0.22, .5))), 0.45, 2.6, 6000) * 0.8, 0.0
    if kind == "clock":
        return noise_hit(0.06, 900, 4200, 90, 0.28, rng("ck", seed)) + np.pad(pluck(88, 0.10, "marimba", 0.5, 0.05), ((0, int(0.06 * SR) - int(0.05 * SR)), (0, 0))), 0.0
    if kind == "firework":
        a = shaped(0.9, lambda u: 500 * 2 ** (1.8 * u), lambda u: 0.25 * k(u), lambda u: bump(u, 0.8, 1.2), f"fw{seed}") * 0.07
        b = reverb(np.concatenate([np.zeros((int(0.86 * SR), 2), np.float32), noise_hit(1.6, 60, 900, 6, 0.55, rng("fb", seed), 0.3 + 0.4 * rng(seed).random())]), 0.5, 2.6, 2600)
        b[:len(a)] += a
        return b * 0.6, -0.86
    raise KeyError(kind)


# ---------------------------------------------------------------- score
@dataclass
class Score:
    tempo: float = 84
    chords: list = field(default_factory=lambda: [[50, 57, 60, 64, 65], [46, 53, 57, 62, 65], [41, 53, 57, 60, 67], [48, 55, 60, 64, 67]])
    bars: int = 2                      # bars per chord
    lead: str = "kalimba"
    pattern: tuple = (0, 2, 4, 1, 3, 2, 4, 3)
    bright: float = 1300
    groove: str = "pulse"              # pulse | four | half | none
    seed: str = "a"
    gain: float = 1.0
    swing: float = 0.0

    def render(self, dur, intensity):
        """intensity: function(seconds) -> 0..3. Returns stereo music of length dur."""
        n = int(dur * SR)
        beat = 60 / self.tempo
        bar = beat * 4
        r = rng(self.seed, "score")
        L = {k: np.zeros((n + SR * 6, 2), np.float32) for k in ("pad", "arp", "bass", "drum", "air")}

        def put(layer, y, t):
            i = int(t * SR)
            if 0 <= i < n:
                L[layer][i:i + len(y)] += y[:len(L[layer]) - i]

        t, c = 0.0, 0
        step = beat / 2
        while t < dur:
            ch = self.chords[c % len(self.chords)]
            d = self.bars * bar
            put("pad", pad(ch[1:], d + 1.6, self.bright * (1.0 + 0.25 * (c % 2)), r), max(t - 0.2, 0))
            for k in range(int(round(d / step))):
                tk = t + k * step + (self.swing * step if k % 2 else 0)
                tones = [m + 12 for m in ch[1:]] + [ch[1] + 24]
                m = tones[self.pattern[k % len(self.pattern)] % len(tones)]
                if r.random() < (0.94 if k % 2 == 0 else 0.72):
                    put("arp", pluck(m, 0.20 + 0.10 * (k % 8 == 0) + 0.05 * r.random(), self.lead, 0.28 + 0.44 * ((k * 5) % 8) / 7), tk + r.normal() * 0.004)
                if k % 16 == 14 and r.random() < 0.6:
                    put("air", pluck(tones[-1] + 12, 0.10, "glass", r.random(), 2.4), tk)
            root = ch[0] if ch[0] < 44 else ch[0] - 12
            beats = int(round(d / beat))
            for b in range(beats):
                tb = t + b * beat
                if self.groove == "pulse":
                    put("bass", bass(root, beat * 0.44, 0.62), tb)
                    put("bass", bass(root, beat * 0.40, 0.42), tb + beat / 2)
                    if b % 4 == 0:
                        put("drum", kick(0.75), tb)
                    if b % 4 == 2:
                        put("drum", noise_hit(0.30, 700, 5200, 17, 0.12, r), tb)
                elif self.groove == "four":
                    put("bass", bass(root, beat * 0.5, 0.60), tb + beat / 2)
                    put("drum", kick(0.72), tb)
                    put("drum", noise_hit(0.07, 5200, 13000, 70, 0.10, r, 0.6), tb + beat / 2)
                    if b % 2 == 1:
                        put("drum", noise_hit(0.22, 1100, 7600, 22, 0.13, r, 0.45), tb)
                elif self.groove == "half":
                    if b % 4 == 0:
                        put("bass", bass(root, beat * 1.8, 0.66), tb)
                        put("drum", kick(0.85), tb)
                    if b % 4 == 2:
                        put("bass", bass(root + (7 if c % 2 else 0), beat * 1.4, 0.46), tb)
                        put("drum", noise_hit(0.42, 420, 3600, 12, 0.14, r), tb)
                    put("drum", noise_hit(0.05, 6000, 14000, 90, 0.05, r, 0.35 + 0.3 * (b % 2)), tb + beat / 2)
                if self.groove == "none" and b == 0:
                    put("bass", bass(root, d * 0.95, 0.40), tb)
            t += d
            c += 1

        ts = np.arange(0, dur + 0.1, 0.05)
        lv = np.array([intensity(x) for x in ts])
        ker = np.hanning(33)
        lv = np.convolve(np.pad(lv, 16, "edge"), ker / ker.sum(), "valid")
        g = np.interp(np.arange(n) / SR, ts, lv).astype(np.float32)[:, None]
        cl = lambda a, b: np.clip((g - a) / (b - a), 0, 1)
        dry = L["pad"][:n] * (0.20 + 0.55 * np.clip(g, 0, 1)) * (g > 0.01) * 0.55
        dry += L["bass"][:n] * cl(0.8, 1.8) * 0.42 + L["arp"][:n] * cl(0.3, 1.5) * 0.62 + L["air"][:n] * cl(0.2, 1.0) * 0.5
        y = reverb(dry, 0.32, 2.6, 4200) + reverb(L["drum"][:n] * cl(1.4, 2.6), 0.10, 1.2, 5000) * 0.55
        return highpass(y, 32) * self.gain


# ---------------------------------------------------------------- mixing
def loudness(path):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    tail = p[p.rfind("Summary"):]
    num = lambda k: float(tail.split(k)[1].split()[0])
    return num("I:"), num("LRA:"), num("Peak:")


def mix(film, path, music=True, target=-14.0):
    """Voice + ducked music + effects -> stereo WAV at the target loudness."""
    import soundfile as sf
    film.timeline
    n = int(film.dur * SR) + SR // 4
    voice, effects = np.zeros(n, np.float32), np.zeros((n, 2), np.float32)
    talk = np.zeros(n, np.float32)

    def add(buf, y, t):
        i = int(t * SR)
        if i < 0:
            y, i = y[-i:], 0
        m = min(len(y), n - i)
        if m > 0:
            buf[i:i + m] += y[:m]

    for s in film.scenes:
        for t, clip in s.clips:
            if clip.audio is not None:
                add(voice, clip.audio, s.start + t)
            a, b = int((s.start + t) * SR), int((s.start + t + clip.dur) * SR)
            talk[a:b] = 1
        for i, (kind, at, *opt) in enumerate(s.sfx):
            o = opt[0] if opt else {}
            if kind == "ticks":
                continue
            y, off = fx(kind, o.get("dur"), zlib.crc32(f"{film.slug}{s.name}{i}".encode()) % 997)
            add(effects, y * o.get("gain", 1.0), s.start + s.sec(at) + off)
    if film.count_start or any(s.hud and s.level_keys and not callable(s.hud) for s in film.scenes):   # a rising note for every country reached
        scale, _ = [0, 2, 4, 7, 9], film.crossings
        last, k, n0 = -9, 0, sum(r["drop"] == 0 for r in film.rows)
        for j, t in enumerate(sorted(film.crossings.values())):
            if t - last < 0.075:
                continue
            last = t
            m = 62 + 12 * (k % 15 // 5) + scale[k % 5]
            add(effects, pluck(m + 5, 0.17 if j < n0 else 0.34, "marimba" if j < n0 else "glass", 0.35 + 0.3 * (k % 3) / 2, 1.0), t)
            k += 1
    speech = np.abs(voice).max() > 0
    if speech:
        voice = highpass(voice, 75)
        env = np.sqrt(np.convolve(voice ** 2, np.ones(4800) / 4800, "same") + 1e-12)
        act = env > env.max() * 0.08
        voice *= 0.125 / np.sqrt((voice[act] ** 2).mean())              # about -18 dBFS RMS while speaking
        lvl = np.sqrt(np.convolve(voice ** 2, np.ones(480) / 480, "same") + 1e-12)
        over = np.maximum(lvl / 0.16, 1.0)
        voice *= over ** -0.45                                            # gentle levelling
    out = np.zeros((n, 2), np.float32)
    if music and film.music:
        ends = [(s.start, s.start + s.dur, 1.2 if s.music is None else s.music) for s in film.scenes]

        def level(t):
            for a, b, v in ends:
                if t < b:
                    if isinstance(v, (list, tuple)):
                        s = film.at(t)
                        from look import track
                        return track(s.bt(t - a), list(v))
                    return v
            return 0.0
        m = film.music.render(film.dur + 0.25, level)[:n]
        m = np.pad(m, ((0, n - len(m)), (0, 0)))
        ref = np.sqrt((m[np.abs(m).max(1) > 1e-4] ** 2).mean() + 1e-12)
        m *= (0.040 if speech else 0.085) / ref
        if speech:
            k = np.hanning(int(0.36 * SR))
            duck = fftconvolve(talk, k / k.sum(), "same")
            m *= (1 - 0.55 * np.clip(duck, 0, 1))[:, None]
        out += m
    out += effects * (0.62 if speech else 0.85)
    out += voice[:, None]
    f = int(0.4 * SR)
    out[-f:] *= ramp(f, 1, 0)[:, None] ** 2 if not film.tall else ramp(f, 1, 0.0)[:, None] ** 0.5
    raw = Path(path).with_suffix(".raw.wav")
    peak = np.abs(out).max()
    sf.write(raw, out / max(peak, 1.0) * 0.89, SR, subtype="FLOAT")
    I, *_ = loudness(raw)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", f"volume={target - I + 0.3:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=60:level=disabled,aresample=48000",
                    "-ar", "48000", "-c:a", "pcm_s16le", str(path)], check=True)
    raw.unlink()
    return loudness(path)


def signature(film):
    """Changes whenever anything that affects the soundtrack changes."""
    film.timeline
    parts = [Path(__file__).read_text(), repr(film.music), str(film.dur), film.slug]
    for s in film.scenes:
        parts += [s.name, str(s.start), str(s.b), str(s.e), str(s.sfx), str(s.music)] + [f"{t}:{c.dur}:{0 if c.audio is None else zlib.crc32(c.audio.tobytes())}" for t, c in s.clips]
    if film.count_start:
        parts.append(json.dumps(film.crossings, sort_keys=True))
    return str(zlib.crc32("|".join(parts).encode()))
