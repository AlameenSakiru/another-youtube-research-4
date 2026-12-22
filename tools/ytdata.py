"""Read public YouTube pages (search, channel, uploads) and return plain dicts.

No login, no API key. Every page is cached on disk and requests are paced, so
re-running an analysis does not hit YouTube again.

    from ytdata import YT
    yt = YT()
    yt.search("map animation", when="month", kind="video", sort="views", pages=2)
    yt.channel("UC...")            # joined date, subs, total views, uploads
    yt.uploads("UC...", "shorts")  # latest Shorts with view counts
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import threading
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import requests

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
SORT = {"relevance": 0, "date": 2, "views": 3}
WHEN = {None: 0, "today": 2, "week": 3, "month": 4, "year": 5}
KIND = {None: 0, "video": 1, "channel": 2, "short": 9}
LENGTH = {None: 0, "over20": 2, "under3": 4, "3to20": 5}


def walk(obj, key, out=None):
    """Collect every value stored under `key`, at any depth."""
    if out is None:
        out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == key:
                out.append(v)
            walk(v, key, out)
    elif isinstance(obj, list):
        for v in obj:
            walk(v, key, out)
    return out


def number(text):
    """'1.2M views' -> 1200000, '78 thousand' -> 78000, 'No views' -> 0, unknown -> None."""
    if not text:
        return None
    t = text.replace(",", "").replace("\u00a0", " ").strip().lower()
    if t.startswith("no "):
        return 0
    m = re.search(r"([\d.]+)\s*(k|m|b|thousand|million|billion)?\b", t)
    if not m:
        return None
    mult = {"k": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6, "b": 1e9, "billion": 1e9}
    try:
        return int(round(float(m.group(1)) * mult.get(m.group(2), 1)))
    except ValueError:
        return None


def seconds(text):
    """'1:02:03' -> 3723."""
    if not text or not re.fullmatch(r"[\d:]+", text.strip()):
        return None
    total = 0
    for part in text.strip().split(":"):
        total = total * 60 + int(part)
    return total


def age_days(text):
    """'3 weeks ago' or '3w ago' -> 21 (YouTube rounds down, so this is a lower bound)."""
    if not text:
        return None
    m = re.search(r"(\d+)\s*(mo|y|w|d|h|min|m|s)[a-z]*\b", text.lower())
    if not m:
        return None
    unit = {"y": 365, "mo": 30, "w": 7, "d": 1}
    return int(m.group(1)) * unit.get(m.group(2), 0)


def search_param(sort="relevance", when=None, kind=None, length=None):
    """Build YouTube's `sp` search-filter value."""
    f = b""
    if WHEN[when]:
        f += bytes([0x08, WHEN[when]])
    if KIND[kind]:
        f += bytes([0x10, KIND[kind]])
    if LENGTH[length]:
        f += bytes([0x18, LENGTH[length]])
    raw = b""
    if SORT[sort]:
        raw += bytes([0x08, SORT[sort]])
    if f:
        raw += bytes([0x12, len(f)]) + f
    return base64.b64encode(raw).decode()


class RateLimited(RuntimeError):
    """YouTube asked this session to slow down. Stop and retry later, slower."""


class YT:
    def __init__(self, cache=None, delay=0.35, max_age_h=72):
        self.cache = Path(cache or os.environ.get("YTDATA_CACHE", ".ytcache"))
        self.cache.mkdir(parents=True, exist_ok=True)
        self.delay, self.max_age = delay, max_age_h * 3600
        self.lock, self.next_at = threading.Lock(), 0.0
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
        self.s.cookies.set("SOCS", "CAI", domain=".youtube.com")
        self.version = "2.20261201.00.00"
        self.failures = []  # (url, reason): an empty answer is only data if this is empty

    # ---- fetching -------------------------------------------------------
    def _cached(self, kind, ref, build):
        """Keep the small parsed result on disk, not the 2 MB page it came from."""
        path = self.cache / (kind + "-" + hashlib.sha1(ref.encode()).hexdigest() + ".json")
        if path.exists() and time.time() - path.stat().st_mtime < self.max_age:
            return json.loads(path.read_text())
        value = build()
        if value:
            path.write_text(json.dumps(value))
        return value

    def _fetch(self, method, url, keep=True, **kw):
        key = hashlib.sha1((method + url + json.dumps(kw, sort_keys=True)).encode()).hexdigest()
        path = self.cache / key
        if path.exists() and time.time() - path.stat().st_mtime < self.max_age:
            return path.read_text()
        for attempt in range(4):
            with self.lock:
                wait = self.next_at - time.time()
                self.next_at = max(time.time(), self.next_at) + self.delay
            if wait > 0:
                time.sleep(wait)
            try:
                r = self.s.request(method, url, timeout=30, allow_redirects=False, **kw)
                for _ in range(3):
                    if r.status_code not in (301, 302, 303, 307, 308):
                        break
                    target = requests.compat.urljoin(r.url, r.headers.get("location", ""))
                    if "google.com/sorry" in target or "consent." in target:
                        self.failures.append((url, "rate limited"))
                        raise RateLimited(url)
                    r = self.s.get(target, timeout=30, allow_redirects=False)
            except requests.RequestException as e:
                reason = type(e).__name__
                time.sleep(2 ** attempt)
                continue
            if r.status_code == 200:
                if keep:
                    path.write_text(r.text)
                return r.text
            if r.status_code in (404, 410):
                path.write_text("")
                return ""
            if r.status_code == 429:
                self.failures.append((url, "rate limited"))
                raise RateLimited(url)
            reason = f"HTTP {r.status_code}"
            time.sleep(3 * 2 ** attempt)
        self.failures.append((url, reason))
        return ""

    def _page(self, url, keep=True, **params):
        params = {"hl": "en", "gl": "US", **params}
        q = "&".join(f"{k}={requests.utils.quote(str(v), safe='')}" for k, v in params.items())
        html = self._fetch("GET", f"{url}?{q}", keep=keep)
        m = re.search(r'"INNERTUBE_CLIENT_VERSION":"([^"]+)"', html)
        if m:
            self.version = m.group(1)
        # YouTube serves two page layouts; the same data sits in a different place in each
        m = re.search(r"var ytInitialData = (\{.*?\});</script>", html, re.S) or re.search(
            r'<script[^>]*id="yt-initial-data"[^>]*>(.*?)</script>', html, re.S)
        if m:
            return json.loads(m.group(1))
        if html:  # never let an unreadable page pass as "no results"
            self.failures.append((url, "page layout not recognised"))
        return {}

    def _more(self, endpoint, token):
        body = {
            "context": {"client": {"clientName": "WEB", "clientVersion": self.version, "hl": "en", "gl": "US"}},
            "continuation": token,
        }
        text = self._fetch("POST", f"https://www.youtube.com/youtubei/v1/{endpoint}?prettyPrint=false", json=body)
        try:
            return json.loads(text) if text else {}
        except ValueError:
            return {}

    @staticmethod
    def _token(data):
        for item in reversed(walk(data, "continuationItemRenderer")):
            tokens = walk(item, "token")
            if tokens:
                return tokens[0]
        return None

    # ---- parsing --------------------------------------------------------
    @staticmethod
    def _video(v):
        owner = (v.get("ownerText") or v.get("longBylineText") or {}).get("runs", [{}])[0]
        ids = walk(owner, "browseId")
        ids = [i for i in ids if i.startswith("UC")]
        return {
            "id": v.get("videoId"),
            "title": "".join(r.get("text", "") for r in v.get("title", {}).get("runs", [])),
            "channel": owner.get("text"),
            "channel_id": ids[0] if ids else None,
            "views": number((v.get("viewCountText") or {}).get("simpleText")),
            "published": (v.get("publishedTimeText") or {}).get("simpleText"),
            "seconds": seconds((v.get("lengthText") or {}).get("simpleText")),
            "short": False,
        }

    @staticmethod
    def _short(s):
        vid = (walk(s, "videoId") or [None])[0]
        text = s.get("accessibilityText", "")
        m = re.match(r"(.*), ([^,]*?views?) - play Short", text, re.S)
        meta = s.get("overlayMetadata", {})
        return {
            "id": vid,
            "title": (m.group(1) if m else (meta.get("primaryText") or {}).get("content", text)),
            "views": number(m.group(2) if m else (meta.get("secondaryText") or {}).get("content")),
            "short": True,
        }

    @staticmethod
    def _lockup(x):
        meta = x.get("metadata", {}).get("lockupMetadataViewModel", {})
        parts = []
        for group in walk(meta.get("metadata", {}), "metadataParts"):
            for p in group:
                parts.append(p.get("accessibilityLabel") or (p.get("text") or {}).get("content", ""))
        badge = [b.get("text") for b in walk(x.get("contentImage", {}), "thumbnailBadgeViewModel")]
        length = next((seconds(b) for b in badge if seconds(b)), None)
        views = next((number(p) for p in parts if "view" in p.lower() or "watching" in p.lower()), None)
        when = next((p for p in parts if "ago" in p), None)
        return {
            "id": x.get("contentId"),
            "title": (meta.get("title") or {}).get("content"),
            "views": views,
            "published": when,
            "seconds": length,
            "short": False,
        }

    # ---- public API -----------------------------------------------------
    def search(self, query, sort="relevance", when=None, kind=None, length=None, pages=1):
        sp = search_param(sort, when, kind, length)
        params = {"search_query": query}
        if sp:
            params["sp"] = sp
        data = self._page("https://www.youtube.com/results", **params)
        out, seen = [], set()
        for page in range(pages):
            rows = [self._video(v) for v in walk(data, "videoRenderer")]
            rows += [self._short(s) for s in walk(data, "shortsLockupViewModel")]
            for r in rows:
                if r["id"] and r["id"] not in seen:
                    seen.add(r["id"])
                    r["query"] = query
                    out.append(r)
            token = self._token(data)
            if page + 1 >= pages or not token:
                break
            data = self._more("search", token)
        return out

    def owner(self, video_id):
        """Channel handle URL for a video (search results omit it for Shorts)."""
        url = f"https://www.youtube.com/oembed?format=json&url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3D{video_id}"
        text = self._fetch("GET", url)
        try:
            return json.loads(text) if text else {}
        except ValueError:
            return {}

    def channel(self, ref):
        """`ref` is a UC… id, an @handle or a channel URL."""
        if ref.startswith("http"):
            base = ref.replace("http://", "https://").rstrip("/")
        elif ref.startswith("@"):
            base = f"https://www.youtube.com/{ref}"
        else:
            base = f"https://www.youtube.com/channel/{ref}"
        return self._cached("channel", base, lambda: self._channel(base))

    def _channel(self, base):
        data = self._page(base + "/about", keep=False)
        about = walk(data, "aboutChannelViewModel")
        meta = (walk(data, "channelMetadataRenderer") or [{}])[0]
        if not about:
            return None
        a = about[0]
        joined = (a.get("joinedDateText") or {}).get("content", "").replace("Joined ", "")
        try:
            j = datetime.strptime(joined, "%b %d, %Y").date()
        except ValueError:
            j = None
        return {
            "channel_id": a.get("channelId"),
            "name": meta.get("title"),
            "url": a.get("canonicalChannelUrl"),
            "joined": j.isoformat() if j else None,
            "age_days": (date.today() - j).days if j else None,
            "subs": number(a.get("subscriberCountText")) if a.get("subscriberCountText") else None,
            "views": number(a.get("viewCountText")),
            "videos": number(a.get("videoCountText")),
            "country": a.get("country"),
            "description": a.get("description", ""),
        }

    def uploads(self, channel_id, tab="videos", pages=1):
        """Latest uploads from the `videos`, `shorts` or `streams` tab."""
        return self._cached(f"{tab}{pages}", channel_id, lambda: self._uploads(channel_id, tab, pages)) or []

    def _uploads(self, channel_id, tab, pages):
        data = self._page(f"https://www.youtube.com/channel/{channel_id}/{tab}", keep=False)
        selected = [t for t in walk(data, "tabRenderer") if t.get("selected")]
        if selected and not str(walk(selected[0], "url")[:1]).lower().rstrip("']").endswith(tab):
            return []  # the channel has no such tab, YouTube shows Home instead
        out = []
        for page in range(pages):
            if tab == "shorts":
                out += [self._short(s) for s in walk(data, "shortsLockupViewModel")]
            else:
                out += [self._lockup(x) for x in walk(data, "lockupViewModel")]
                out += [self._video(v) for v in walk(data, "videoRenderer")]
            token = self._token(data)
            if page + 1 >= pages or not token:
                break
            data = self._more("browse", token)
        return [v for v in out if v["id"]]


if __name__ == "__main__":
    import sys

    yt = YT()
    for row in yt.search(" ".join(sys.argv[1:]) or "map animation", when="month", kind="video", sort="views"):
        print(f'{row["views"] or 0:>12,}  {row.get("published") or "":<14} {row.get("channel") or "":<28.28} {row["title"][:80]}')
