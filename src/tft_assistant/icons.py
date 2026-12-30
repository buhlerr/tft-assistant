"""Copy the icons a page shows into its site, so the page's own server serves them.

Community Dragon serves an icon with an hour's cache life, so a browser asks for every icon
again each hour, from a second host. A copy in the site is named by its content: its address
changes when the picture does, and the server can tell a browser to keep it for good.
"""

from __future__ import annotations

import hashlib
import time
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import httpx

from tft_assistant.static_data import CACHE_DIR

ICON_DIR = "icons"
_MAX_AGE_SECONDS = 7 * 24 * 3600
_MISS_AGE_SECONDS = 24 * 3600
_TABLES = ("units", "traits", "items", "augments")


def _fetch(url: str) -> bytes:
    response = httpx.get(url, timeout=30.0, follow_redirects=True)
    response.raise_for_status()
    return response.content


def _cached(url: str, cache: Path, fetch: Callable[[str], bytes]) -> bytes | None:
    """The picture at `url`, downloaded at most once a week; None when there is no copy to use.

    A download that fails falls back on the copy from an earlier week, or remembers the miss for
    a day so a broken icon URL is not requested on every build.
    """
    stem = hashlib.sha256(url.encode()).hexdigest()[:24]
    kept = cache / f"{stem}.png"
    miss = cache / f"{stem}.miss"
    now = time.time()
    if kept.exists() and now - kept.stat().st_mtime <= _MAX_AGE_SECONDS:
        return kept.read_bytes()
    if not kept.exists() and miss.exists() and now - miss.stat().st_mtime <= _MISS_AGE_SECONDS:
        return None
    try:
        content = fetch(url)
    except httpx.HTTPError:
        if kept.exists():
            return kept.read_bytes()
        cache.mkdir(parents=True, exist_ok=True)
        miss.write_bytes(b"")
        return None
    cache.mkdir(parents=True, exist_ok=True)
    kept.write_bytes(content)
    miss.unlink(missing_ok=True)
    return content


def mirror(
    snapshots: Sequence[dict[str, Any]],
    site: Path,
    *,
    fetch: Callable[[str], bytes] = _fetch,
    cache: Path | None = None,
) -> str:
    """Write every icon the snapshots name under `site`, and point the snapshots at the copies.

    The snapshots change in place: an icon's address becomes a path relative to the page. An icon
    that cannot be had keeps its address, so the page shows it from where it came. A copy no
    snapshot names any more is removed. Returns one line that says how it went.
    """
    entries = [entry for snapshot in snapshots for table in _TABLES for entry in snapshot[table].values()]
    urls = sorted({entry["icon"] for entry in entries if (entry["icon"] or "").startswith("http")})
    cache = cache or CACHE_DIR / ICON_DIR
    if fetch is _fetch:
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            def pooled_fetch(url: str) -> bytes:
                response = client.get(url)
                response.raise_for_status()
                return response.content

            with ThreadPoolExecutor(max_workers=8) as pool:
                pictures = dict(zip(urls, pool.map(lambda url: _cached(url, cache, pooled_fetch), urls), strict=True))
    else:
        with ThreadPoolExecutor(max_workers=8) as pool:
            pictures = dict(zip(urls, pool.map(lambda url: _cached(url, cache, fetch), urls), strict=True))

    folder = site / ICON_DIR
    folder.mkdir(parents=True, exist_ok=True)
    local: dict[str, str] = {}
    for url, picture in pictures.items():
        if picture is not None:
            name = f"{hashlib.sha256(picture).hexdigest()[:20]}.png"
            if not (folder / name).exists():
                (folder / name).write_bytes(picture)
            local[url] = f"{ICON_DIR}/{name}"
    for entry in entries:
        entry["icon"] = local.get(entry["icon"], entry["icon"])
    for stale in set(folder.iterdir()) - {site / path for path in local.values()}:
        stale.unlink()

    missed = len(urls) - len(local)
    return f"{len(local)} icons in the site" + (f", {missed} left at their source" if missed else "")
