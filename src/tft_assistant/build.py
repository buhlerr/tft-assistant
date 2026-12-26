"""Write the site: a self-contained page for each language, with every snapshot embedded in it."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

WEB_DIR = Path(__file__).parent / "web"

PAGES = {"en": "index.html", "pt": "pt.html"}
"""Each language the page comes in, with the file that holds it."""

_SNAPSHOTS_OPEN = '<script id="snapshots" type="application/json">'


def web_stamp() -> dict[str, str]:
    """A digest of the page's files as they are now: `style.css` apart, the rest together.

    A browser swaps in a new style sheet without a reload, so a change to it alone need not
    reload the page.
    """

    def digest(*names: str) -> str:
        return hashlib.sha256(b"".join((WEB_DIR / name).read_bytes() for name in names)).hexdigest()[:16]

    return {"page": digest("index.html", "app.js", "pt.txt"), "style": digest("style.css")}


def catalogue() -> list[tuple[str, str]]:
    """The page's texts and their Portuguese, in the order `web/pt.txt` lists them.

    Raises:
        ValueError: a text has no translation under it, or a translation no text above it.
    """
    lines = [line for line in (WEB_DIR / "pt.txt").read_text().splitlines() if line.startswith(("- ", "+ "))]
    pairs = list(zip(lines[::2], lines[1::2]))
    if len(lines) % 2 or any(not (text.startswith("- ") and wanted.startswith("+ ")) for text, wanted in pairs):
        raise ValueError("web/pt.txt pairs each '- ' line with the '+ ' line under it")
    return [(text[2:], wanted[2:]) for text, wanted in pairs]


def in_portuguese(source: str) -> str:
    """One of the page's files with its texts in Portuguese. A text the catalogue lacks stays in English."""
    for text, wanted in catalogue():
        source = source.replace(text, wanted)
    return source


def render_page(data: str, language: str = "en") -> str:
    """The page, from the files under `web/` as they are now and the snapshots as JSON text."""
    translate = in_portuguese if language == "pt" else str
    page = translate((WEB_DIR / "index.html").read_text())
    for marker, content in (
        ("/*STYLE*/", (WEB_DIR / "style.css").read_text()),
        ("/*SCRIPT*/", translate((WEB_DIR / "app.js").read_text())),
        ("/*SNAPSHOTS*/", data),
    ):
        page = page.replace(marker, content)
    return page


def snapshots_of(page: str) -> str:
    """The snapshots' JSON text that a built page embeds, ready for `render_page`.

    The build writes `</` as `<\\/` inside the JSON, so the first `</script>` after the opening
    tag ends it.

    Raises:
        ValueError: the page holds no snapshots, so `tft build` did not write it.
    """
    start = page.find(_SNAPSHOTS_OPEN)
    if start < 0:
        raise ValueError("the page holds no snapshots, so `tft build` did not write it")
    start += len(_SNAPSHOTS_OPEN)
    return page[start : page.index("</script>", start)]


def build_site(snapshots: Sequence[dict[str, Any]], out_dir: Path, language: str = "en") -> Path:
    """Write the page of one language under `out_dir` and return its path.

    The snapshots travel inside the page as JSON, so the page needs no server beside the file.
    """
    data = json.dumps(list(snapshots), separators=(",", ":")).replace("</", "<\\/")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / PAGES[language]
    target.write_text(render_page(data, language))
    return target
