"""Channel identity: python3 brand.py <folder>   avatar, banner and watermark, drawn from the same data as the films."""
import sys
from pathlib import Path

import cv2
import skia

from film import *

TILT = 23.4                                                      # degrees: the tilt of the Earth, and of the line in the logo


def globes(size, r, lon, lat, cy=0.5, cx=0.5, deep=-4614):
    """The same planet twice: with its water and without."""
    out_ = []
    for lv in (0, deep):
        f = Film("brand", size=size, bg="#050812")
        f.scene("[1.0]", level=[(0, lv)], hud=False)(lambda s: s.globe((0, dict(lon=lon, lat=lat, r=r, cx=cx, cy=cy))))
        f.timeline
        out_.append(f.frame(0.5))
    return out_


def halves(size, r, lon, lat, line=0.0, **kw):
    a, b = globes(size, r, lon, lat, **kw)
    W, H = size
    cx, cy = kw.get("cx", 0.5) * W, kw.get("cy", 0.5) * H
    t = math.radians(TILT)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = (x - cx) * math.cos(t) + (y - cy) * math.sin(t)          # signed distance from the tilted axis
    m = np.clip(d + 0.5, 0, 1)[..., None]
    im = (a * (1 - m) + b * m).astype(np.uint8)
    im[..., 3] = 255
    im = np.ascontiguousarray(im)
    p = look.Pen(im, W, H)
    if line:
        R = r * min(size) * 1.13
        q = [(cx - math.sin(t) * -R, cy + math.cos(t) * -R), (cx + math.sin(t) * -R, cy + math.cos(t) * R)]
        p.line(q, INK, line * 2.0)
        p.line(q, WHITE, line)
    return im, p


def avatar(dst):
    """YouTube crops this to a circle and often shows it 36 pixels wide, so the planet fills it and the halves are pushed apart in colour."""
    a, b = globes((1600, 1600), 0.485, -24, 14)
    t = math.radians(TILT)
    y, x = np.mgrid[0:1600, 0:1600].astype(np.float32) - 800
    m = np.clip(x * math.cos(t) + y * math.sin(t) + 0.5, 0, 1)[..., None]
    disc = np.clip(0.485 * 1600 - np.hypot(x, y), 0, 1)[..., None]
    tone = lambda f, c, k: np.clip(f[..., :3].astype(np.float32) * 1.75 * (1 - k) + np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) * k * (0.55 + f[..., :3].mean(-1, keepdims=True) / 130), 0, 255)
    im = tone(a, TEAL, 0.45) * (1 - m) + tone(b, ORANGE, 0.45) * m
    im = im * disc + np.array([11, 19, 32], np.float32) * (1 - disc)
    im = np.ascontiguousarray(np.dstack([im, np.full((1600, 1600, 1), 255, np.float32)]).astype(np.uint8))
    p = look.Pen(im, 1600, 1600)
    q = [(math.sin(t) * 830 + 800, 800 - math.cos(t) * 830), (800 - math.sin(t) * 830, 800 + math.cos(t) * 830)]
    p.line(q, INK, 92)
    p.line(q, WHITE, 58)
    im = cv2.resize(im, (800, 800), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(dst / "avatar-800.png"), cv2.cvtColor(im, cv2.COLOR_RGBA2BGR))
    return im


def banner(dst):
    """2560x1440. Phones and laptops only show the middle 1546x423, so everything that matters is inside it."""
    im, p = halves((2560, 1440), 0.62, -24, 14, line=0, cx=0.5, cy=0.5)
    W, H = 2560, 1440
    x0, y0 = (W - 1546) / 2, (H - 423) / 2
    p.shade(0, H, 0.35, 0.35)
    p.rect(-20, y0 - 60, W + 40, 543, INK, 0.62, blur=50)
    p.text("TILT THE MAP", W / 2, H / 2 + 34, 270, WHITE, HEAD, "c", shadow=0.7)
    p.text("WE CHANGE ONE THING ABOUT THE PLANET AND SHOW WHAT HAPPENS", W / 2, H / 2 + 128, 59, SAND, BOLD, "c", shadow=0.8)
    cv2.imwrite(str(dst / "banner-2560x1440.jpg"), cv2.cvtColor(im, cv2.COLOR_RGBA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
    safe = im[int(y0):int(y0) + 423, int(x0):int(x0) + 1546]
    cv2.imwrite(str(dst / "banner-check-phone-area.jpg"), cv2.cvtColor(np.ascontiguousarray(safe), cv2.COLOR_RGBA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])


def mark(dst, size=300):
    """Video watermark: transparent, readable at 40 pixels."""
    im = np.zeros((size * 2, size * 2, 4), np.uint8)
    p = look.Pen(im, 600, 600)
    t = math.radians(TILT)
    R = 250
    circle = skia.Path()
    circle.addCircle(300, 300, R)
    p.c.save()
    p.c.clipPath(circle, doAntiAlias=True)
    p.rect(0, 0, 600, 600, TEAL)
    c, s_ = math.cos(t), math.sin(t)
    far = 700
    p.poly([[(300 + s_ * far, 300 - c * far), (300 + s_ * far + c * far, 300 - c * far + s_ * far), (300 - s_ * far + c * far, 300 + c * far + s_ * far), (300 - s_ * far, 300 + c * far)]], ORANGE)
    p.c.restore()
    p.circle(300, 300, R, WHITE, 1, stroke=26)
    p.line([(300 + s_ * 290, 300 - c * 290), (300 - s_ * 290, 300 + c * 290)], WHITE, 34)
    im = cv2.resize(im, (150, 150), interpolation=cv2.INTER_AREA)
    a = im[..., 3:].astype(float) / 255
    im[..., :3] = np.where(a > 0, np.clip(im[..., :3] / np.maximum(a, 1e-3), 0, 255), 0)
    cv2.imwrite(str(dst / "watermark-150.png"), cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA))


if __name__ == "__main__":
    d = Path(sys.argv[1])
    d.mkdir(parents=True, exist_ok=True)
    avatar(d), banner(d), mark(d)
