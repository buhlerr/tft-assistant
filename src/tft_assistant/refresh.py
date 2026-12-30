"""The unattended run: keep the store and the page current with nobody starting a command."""

from __future__ import annotations

import itertools
import time
from collections.abc import Callable

import httpx


def refresh(
    crawl: Callable[[], object],
    build: Callable[[], object],
    *,
    cycle_seconds: float,
    cycles: int | None = None,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], object] = time.sleep,
    should_build: Callable[[], bool] | None = None,
    max_backoff_seconds: float | None = None,
) -> None:
    """Build the page, then crawl and build again once a cycle, for `cycles` cycles or for ever.

    The first build comes before any crawl, so a restarted run has a page from the matches it
    already holds within seconds. When `should_build` is given, a build runs only while it
    answers true, skipping redundant rebuilds when neither the store nor the page files changed.
    A crawl that ends before its cycle does has walked the whole ladder. The run then waits out
    the cycle, because a second walk straight away finds almost nothing new.

    A crawl that fails does not end the run. An expired key or an API outage lasts longer than a
    restart takes, and a run that exits on one leaves its container restarting, which a
    deployment reads as the whole service being down while the page is fine. The run prints the
    failure, builds if `should_build` says the store changed, and backs off up to
    `max_backoff_seconds` when given before crawling again. A build that cannot download its
    static data does not end the run either, for the same reason: the last page stays, and the
    next cycle builds again. Any other failed build ends the run, because that is a fault in
    this code, not in a host it calls.
    """
    needs_build = should_build or (lambda: True)
    if needs_build():
        _build(build)
    consecutive_failures = 0
    for _ in itertools.count() if cycles is None else range(cycles):
        started = clock()
        try:
            crawl()
        except Exception as failure:  # noqa: BLE001 - whatever the API did, the next cycle tries again
            consecutive_failures += 1
            print(f"the crawl failed and the next cycle tries again: {failure}", flush=True)
        else:
            consecutive_failures = 0
        if needs_build():
            _build(build)
        wait_target = cycle_seconds
        if consecutive_failures and max_backoff_seconds is not None:
            wait_target = min(max_backoff_seconds, cycle_seconds * (2 ** (consecutive_failures - 1)))
        sleep(max(0.0, wait_target - (clock() - started)))


def _build(build: Callable[[], object]) -> None:
    try:
        build()
    except httpx.HTTPError as failure:
        print(f"the build could not download its static data and the next cycle tries again: {failure}", flush=True)
