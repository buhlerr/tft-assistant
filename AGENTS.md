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

## Adding a Feature
- **The snapshot is the contract.** The page reads nothing but the JSON `snapshot.py` writes, so a new figure goes analysis module → field in `snapshot.py` → rendering in `web/app.js`. Removing or renaming a field raises `SCHEMA` in `snapshot.py`.
- **Check what the data can give first.** `docs/plan.md` § *Constraints* and § *What the data supports*: match payloads hold no unit positions, no per-round data, no augments and no patch, and Riot's terms forbid showing augment win rates. A feature that needs one of these is hand-kept data or out of scope.
- **Each pane handles its own clicks.** `app.js` listens per pane (`#detail`, `#meta`, `#comps`, `#roster`…). A clickable element in a pane needs a handler on that pane, or the click does nothing (the Meta tab's strongest comps broke this way after upstream #130).
- **Translate what the page says.** A new or reworded text in `web/index.html` or `web/app.js`, from a sync with upstream too, needs its pair in `web/pt.txt`; `tests/test_portuguese.py` names the stale pairs and most missing ones. Take a game term from Riot's `pt_BR` data, never from memory.
- **Document the design.** A new feature gets a section in `docs/plan.md` that says what it shows and where its data comes from, as the existing sections do.
