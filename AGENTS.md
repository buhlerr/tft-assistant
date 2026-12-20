# TFT Assistant — Fork Rules (`buhlerr/tft-assistant`)

These rules override `CLAUDE.md` wherever they conflict.

## Remotes & Git Workflow
- `origin` = `DanielH2018/tft-assistant` (upstream — **never push**; push URL is locked to `no_push`).
- `fork` = `buhlerr/tft-assistant` (default repo for `gh`).
- **Fork-only changes:** branch from `fork/main`, push to `fork`, open PR on `buhlerr/tft-assistant`, and merge with `gh pr merge <n> --squash` after local tests pass (no per-PR approval needed).
- **Upstream-worthy fixes/features:** branch from `origin/main` (never `fork/main`, so fork-only docs stay out), push to `fork`, and open a PR against `DanielH2018/tft-assistant` (never self-merge upstream PRs).
- **Sync with upstream:** `git fetch origin`, rebase onto `origin/main`, run `uv run pytest -q`, push to `fork` (`--force-with-lease` if rebased), then rebuild with `uv run tft build --out site`.
- **No releases or Docker images:** never bump `version` in `pyproject.toml` or push `v*` tags on the fork.

## Verification & Local Runtime
- Run tests locally with `uv run pytest -q` (no `cc-wait`; GitHub Actions is disabled on the fork).
- `tests/test_web.py` does not run a browser. Verify any change under `src/tft_assistant/web/` (`index.html`, `app.js`, `style.css`) in a real or headless browser against `uv run tft dev --source http://localhost:8080` or the built `site/index.html`.
- Local background service runs `tft refresh` and `tft serve` continuously via Windows Scheduled Tasks (`../tft-assistant-app/tft-assistant.ps1`), serving `http://localhost:8080`. Never run `tft crawl` or a second `tft refresh` in dev; develop against the existing match store.
- **Windows launchers:** never create shortcuts or launchers invoking hidden PowerShell with `-ExecutionPolicy Bypass` (flagged by AV); use `pythonw.exe`.
