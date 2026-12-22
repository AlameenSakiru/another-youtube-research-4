"""Command line for every film (see README.md).

  python make.py <video> info                      length and scenes
  python make.py <video> sheet [n=24 t0= t1=]      contact sheet, for checking the look
  python make.py <video> still t=12.5              one full-size frame
  python make.py <video> render [voice=...]        finished MP4 with sound, plus .srt
  python make.py <video> audio | srt | script      only the soundtrack, captions or recording script

Options: film=<part of slug> (a file can hold several Shorts), voice=timing|<folder with WAVs>|<voice name>,
captions=1 burns the narration in (for versions without a voice), jobs=4, k=1 for 1080p, scene=<name> renders one scene.
"""
import importlib
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
if "render" in sys.argv[2:3]:
    os.environ["NUMBA_NUM_THREADS"] = "1"                 # one core per worker; must be set before numba starts its threads


def load(name, voice="timing", captions=None):
    import voice as V
    m = importlib.import_module(f"videos.{name}")
    films = [f for f in vars(m).values() if type(f).__name__ == "Film"]
    for f in films:
        f.voice, f.module = V.get(voice), name
        if captions is not None:
            f.captions = bool(int(captions))
        if voice != "timing":
            f.dir = f.dir.with_name(f.slug + "-voiced")
    return films


_film = {}


def _work(job):
    name, slug, voice, captions, a, b, path, k = job
    if slug not in _film:
        _film.clear()
        _film[slug] = next(f for f in load(name, voice, captions) if f.slug == slug)
        _film[slug].timeline
    _film[slug].render_chunk(a, b, Path(path), k)
    return b - a


def render(F, name, voice, captions, jobs=4, scene=None, k=None):
    """Long films are drawn at 2560x1440: YouTube gives those uploads a better codec, and fine terrain needs it."""
    k = k or (1.0 if F.tall else 4 / 3)
    t, out = time.time(), F.dir / f"chunks-{round(F.size[1] * k)}"
    out.mkdir(parents=True, exist_ok=True)
    chunks = [c for c in F.chunks() if scene is None or c[2].startswith(scene + "-")]
    todo = [(name, F.slug, voice, captions, a, b, str(out / f"{c}.mp4"), k) for a, b, c in chunks if not (out / f"{c}.mp4").exists()]
    done = 0
    with ProcessPoolExecutor(jobs) as ex:
        for n in ex.map(_work, sorted(todo, key=lambda j: j[4] - j[5])):
            done += n
    if todo:
        print(f"{F.slug}: {done} frames in {time.time() - t:.0f} s = {done / (time.time() - t):.1f} frames/s", flush=True)
    keep = {f"{c}.mp4" for *_, c in F.chunks()}
    for old in out.glob("*.mp4"):
        if old.name not in keep:
            old.unlink()                                  # our own stale pieces
    if scene:
        return None
    lst = F.dir / "list.txt"
    lst.write_text("".join(f"file '{out.name}/{c}.mp4'\n" for *_, c in chunks))
    wav = audio(F)
    final = F.dir / f"{F.slug}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(wav), "-c:v", "copy", "-c:a", "aac", "-b:a", "384k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", "-metadata", f"title={F.title}", str(final)], check=True)
    F.srt(F.dir / f"{F.slug}.srt")
    print(f"{final}  {final.stat().st_size / 1e6:.0f} MB, total {time.time() - t:.0f} s", flush=True)
    return final


def audio(F):
    import sound
    wav, key = F.dir / "mix.wav", F.dir / "mix.key"
    sig = sound.signature(F)
    if not (wav.exists() and key.exists() and key.read_text() == sig):
        i, lra, peak = sound.mix(F, wav)
        key.write_text(sig)
        print(f"{F.slug}: sound {i:.1f} LUFS, range {lra:.1f} LU, peak {peak:.1f} dBTP", flush=True)
    return wav


def script(F):
    """Numbered lines to read aloud. Save each as 001.wav, 002.wav ... and pass voice=<folder>."""
    from film import shown, spoken
    rows, seen = [f"# {F.title}", "", "Read each line as its own recording: 001.wav, 002.wav and so on. Brackets show how to say a name.", ""], set()
    for s in F.scenes:
        for line in s.lines:
            if re.fullmatch(r"\[[\d.]+\]", line) or spoken(line) in seen:
                continue
            seen.add(spoken(line))
            say = re.sub(r"\{([^|}]*)\|([^}]*)\}", lambda m: m[1] if m[1] == m[2] else f"{m[1]} [{m[2]}]", line).replace("*", "")
            rows.append(f"{len(seen):03d}  {say}")
        rows.append("")
    return "\n".join(rows)


if __name__ == "__main__":
    name, cmd, *rest = sys.argv[1:]
    opt = dict(a.split("=", 1) for a in rest if "=" in a)
    voice, captions = opt.get("voice", "timing"), opt.get("captions")
    films = load(name, voice, captions)
    if "film" in opt:
        films = [f for f in films if opt["film"] in f.slug]
    for F in films:
        F.timeline
        F.dir.mkdir(parents=True, exist_ok=True)
        if cmd == "info":
            words = sum(len(s.words) for s in F.scenes)
            print(f"{F.slug}: {F.dur / 60:.2f} min, {words} words, {F.frames} frames")
            for s in F.scenes if "short" not in opt else []:
                print(f"  {s.start:7.1f}s  {s.dur:5.1f}s  {s.name}")
        elif cmd == "sheet":
            F.sheet(opt.get("out", F.dir / "sheet.jpg"), float(opt["every"]) if "every" in opt else None, int(opt.get("n", 24)), int(opt.get("cols", 4)), int(opt.get("w", 480)),
                    float(opt.get("t0", 0)), float(opt["t1"]) if "t1" in opt else None)
        elif cmd == "still":
            import cv2
            for t in opt["t"].split(","):
                cv2.imwrite(str(F.dir / f"still-{t}.jpg"), cv2.cvtColor(F.frame(float(t), float(opt.get("k", 1))), cv2.COLOR_RGBA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
        elif cmd == "render":
            render(F, name, voice, captions, int(opt.get("jobs", 4)), opt.get("scene"), float(opt["k"]) if "k" in opt else None)
        elif cmd == "audio":
            print(audio(F))
        elif cmd == "srt":
            F.srt(F.dir / f"{F.slug}.srt")
        elif cmd == "script":
            (F.dir / f"{F.slug}-script.txt").write_text(script(F), encoding="utf-8")
