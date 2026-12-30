"""TFT Academy's comp guides, for what the match data cannot give: the augments to take.

No match records an augment, so the page derives none. TFT Academy publishes a guide for each
comp of its tier list, and a guide names its augments by Riot's own ids and gives its advice
for the comp and for each stage. The build reads the
tier list's page, which carries every guide as data, and gives each comp the guide that
describes it. The reader's own augments for a comp still come first on the page.

The page is fetched at most once in `_MAX_AGE_SECONDS`. A fetch that fails leaves the last
copy in use, and a build with no copy has no guides: the comps are built all the same.
"""

from __future__ import annotations

import json
import os
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

import httpx

from tft_assistant.static_data import CACHE_DIR

URL = "https://tftacademy.com/tierlist/comps"
GUIDE_URL = "https://tftacademy.com/tierlist/comps/{slug}"

_MAX_AGE_SECONDS = 6 * 3600
_CACHE_NAME = "academy-comps.html"
_MARKER = '\\"compSlug\\"'
_TIERS = "SABC"
"""The tiers of the published list, best first. A guide of any other tier is a draft or a joke."""
_CORE_HELD = 0.75


@dataclass(frozen=True)
class Guide:
    title: str
    slug: str
    tier: str
    carry: str
    """The unit the guide is built around."""
    units: frozenset[str]
    """Its final board."""
    augments: tuple[str, ...]
    priority: tuple[str, ...]
    """The kinds of augment to take, the first before the rest, as the guide words them."""
    tip: str = ""
    """Its advice on the comp as a whole."""
    stages: tuple[tuple[str, str], ...] = ()
    """Its advice for each stage, as (stage, advice), in the guide's order."""


def _unescaped_quote(text: str, pos: int) -> bool:
    if text[pos] != '"':
        return False
    slashes = 0
    cursor = pos - 1
    while cursor >= 0 and text[cursor] == "\\":
        slashes += 1
        cursor -= 1
    return slashes % 2 == 0


def parse(html: str, set_number: int) -> tuple[Guide, ...]:
    """The published guides of one set that a tier list page carries, in the page's order.

    The page holds its data as JSON inside a JavaScript string. A page without that string, or
    with one this cannot read, has no guides.
    """
    at = html.find(_MARKER)
    if at < 0:
        return ()
    start = at
    while start > 0 and not _unescaped_quote(html, start):
        start -= 1
    end = at
    while end < len(html) and not _unescaped_quote(html, end):
        end += 1
    try:
        records = json.loads(json.loads(html[start : end + 1]))["guides"]
    except (ValueError, KeyError, TypeError):
        return ()
    return tuple(
        Guide(
            record["title"],
            record["compSlug"],
            record["tier"],
            (record.get("mainChampion") or {}).get("apiName", ""),
            frozenset(unit["apiName"] for unit in record.get("finalComp") or ()),
            tuple(augment["apiName"] for augment in record.get("augments") or () if not augment.get("disabled")),
            tuple(record.get("augmentTypes") or ()),
            (record.get("augmentsTip") or "").strip(),
            tuple((note["stage"], note["tip"].strip()) for note in record.get("tips") or () if note.get("stage") and (note.get("tip") or "").strip()),
        )
        for record in records
        if record.get("set") == set_number and record.get("isPublic") and record.get("tier") in _TIERS
    )


def _get(url: str) -> str:
    response = httpx.get(url, timeout=30.0, follow_redirects=True, headers={"User-Agent": "tft-assistant (a personal comp reference)"})
    response.raise_for_status()
    return response.text


def _get_conditional(url: str, meta_path: Path) -> str | None:
    """Fetch `url`, sending ETag/Last-Modified when known. Returns None on 304 Not Modified."""
    headers = {"User-Agent": "tft-assistant (a personal comp reference)"}
    if meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text())
        except ValueError:
            meta = {}
        if meta.get("etag"):
            headers["If-None-Match"] = meta["etag"]
        if meta.get("last_modified"):
            headers["If-Modified-Since"] = meta["last_modified"]
    response = httpx.get(url, timeout=30.0, follow_redirects=True, headers=headers)
    if response.status_code == 304:
        return None
    response.raise_for_status()
    meta = {}
    if etag := response.headers.get("etag"):
        meta["etag"] = etag
    if last_modified := response.headers.get("last-modified"):
        meta["last_modified"] = last_modified
    if meta:
        meta_path.parent.mkdir(parents=True, exist_ok=True)
        meta_path.write_text(json.dumps(meta))
    return response.text


def guides(set_number: int, *, cache: Path | None = None, fetch: Callable[[str], str] = _get) -> tuple[Guide, ...]:
    """The set's published guides, from a copy of the page no older than `_MAX_AGE_SECONDS` where one can be had."""
    kept = (cache or CACHE_DIR) / _CACHE_NAME
    meta = kept.with_suffix(kept.suffix + ".meta.json")
    if not kept.exists() or time.time() - kept.stat().st_mtime > _MAX_AGE_SECONDS:
        try:
            if fetch is _get and kept.exists():
                html = _get_conditional(URL, meta)
                if html is None:
                    os.utime(kept, None)
                    return parse(kept.read_text(), set_number)
            else:
                html = fetch(URL)
        except httpx.HTTPError:
            html = ""
        # A page with no guides is a changed page or a failed fetch, and does not replace a copy that has them.
        parsed = parse(html, set_number) if html else ()
        if parsed:
            kept.parent.mkdir(parents=True, exist_ok=True)
            kept.write_text(html)
            return parsed
    return parse(kept.read_text(), set_number) if kept.exists() else ()


def guide_for(core: Sequence[str], carries: Sequence[str], found: Sequence[Guide]) -> Guide | None:
    """The guide that describes a comp, or None.

    A guide describes a comp when it is built around one of the comp's key units and its final
    board holds `_CORE_HELD` of the comp's core. Among those, the one built around the comp's
    own carry wins, then the one whose board holds more of the core, then the better tier.
    """
    fits = [
        (guide.carry != (carries[0] if carries else None), -len(guide.units & set(core)) / len(core), _TIERS.index(guide.tier), place, guide)
        for place, guide in enumerate(found)
        if core and (guide.carry in carries or guide.carry in core) and len(guide.units & set(core)) / len(core) >= _CORE_HELD
    ]
    return min(fits)[-1] if fits else None
