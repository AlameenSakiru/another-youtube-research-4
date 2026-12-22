"""Real elevation and ocean depth as numpy arrays, from the open Terrain Tiles
dataset on AWS (credit: Mapzen/Tilezen; SRTM, GMTED2010, ETOPO1 and others)."""
import math
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
import requests

CACHE = Path(os.environ.get("ATLAS_CACHE", Path(__file__).parent / ".cache")) / "terrain"
URL = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
_s = requests.Session()
_s.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=24, max_retries=3))


def _tile(z, x, y):
    x %= 2 ** z
    path = CACHE / str(z) / f"{x}_{y}.png"
    if not path.exists():
        r = _s.get(URL.format(z=z, x=x, y=y), timeout=30)
        r.raise_for_status()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(r.content)
    bgr = cv2.imread(str(path), cv2.IMREAD_COLOR).astype(np.float32)
    return bgr[..., 2] * 256 + bgr[..., 1] + bgr[..., 0] / 256 - 32768


def merc(lon, lat):
    """Longitude/latitude -> Web-Mercator in the unit square."""
    lat = np.clip(lat, -85.0511, 85.0511)
    x = (np.asarray(lon, float) + 180) / 360
    s = np.sin(np.radians(lat))
    return x, 0.5 - np.log((1 + s) / (1 - s)) / (4 * math.pi)


def elevation(z, x0=0, y0=0, x1=None, y1=None, workers=24):
    """Mosaic of tiles [x0,x1) x [y0,y1) at zoom z, in metres."""
    x1, y1 = x1 or 2 ** z, y1 or 2 ** z
    out = np.zeros(((y1 - y0) * 256, (x1 - x0) * 256), np.float32)

    def put(t):
        x, y = t
        out[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = _tile(z, x, y)

    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(put, [(x, y) for y in range(y0, y1) for x in range(x0, x1)]))
    return out


def hillshade(elev, exaggeration=1.0, metres_per_px=1.0, azimuth=315, altitude=42):
    gy, gx = np.gradient(elev * exaggeration / metres_per_px)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    az, alt = math.radians(azimuth), math.radians(altitude)
    return np.clip(np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect), 0, 1)
