"""python make.py <video> sheet|clip|frames|render|srt|script   (see README)"""
import importlib
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))


def load(name, voice="timing"):
    import voice as V
    m = importlib.import_module(f"videos.{name}")
    films = [f for f in vars(m).values() if type(f).__name__ == "Film"]
    v = V.Timing() if voice == "timing" else V.get(voice)
    for f in films:
        f.voice = v
        f.module = name
    return films


if __name__ == "__main__":
    name, cmd, *rest = sys.argv[1:]
    opt = dict(a.split("=", 1) for a in rest if "=" in a)
    films = load(name, opt.get("voice", "timing"))
    if "film" in opt:
        films = [f for f in films if opt["film"] in f.slug]
    for F in films:
        F.timeline
        F.dir.mkdir(parents=True, exist_ok=True)
        if cmd == "info":
            words = sum(len(s.words) for s in F.scenes)
            print(f"{F.slug}: {F.dur / 60:.2f} min, {words} words, {F.frames} frames")
            for s in F.scenes:
                print(f"  {s.start:7.1f}s  {s.dur:5.1f}s  {s.name}")
        elif cmd == "sheet":
            t = time.time()
            F.sheet(opt.get("out", F.dir / "sheet.jpg"), float(opt["every"]) if "every" in opt else None, int(opt.get("n", 24)), int(opt.get("cols", 4)), int(opt.get("w", 480)),
                    float(opt.get("t0", 0)), float(opt["t1"]) if "t1" in opt else None)
            print("sheet", round(time.time() - t, 1), "s")
        elif cmd == "still":
            import cv2
            for t in opt["t"].split(","):
                cv2.imwrite(str(F.dir / f"still-{t}.jpg"), cv2.cvtColor(F.frame(float(t), float(opt.get("k", 1))), cv2.COLOR_RGBA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
