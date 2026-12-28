# AGENTS.md

This file provides guidance to coding agents when working with code in this repository.

## What this is

StreamCables connects to audio stream metadata sources (icecast/shoutcast "now playing" info) and publishes it to other places (stdout, Twitter). It's a plugin-style reader/writer tool, not a library.

## Commands

```
uv sync   # make init
uv run streamcables   # make run
```

CI (`.github/workflows/ci.yml`) runs `ruff check`, `ruff format --check`, and `pytest --cov=streamcables` on push and pull request. `main` requires the `lint` and `test` checks to pass before merge. Dependabot PRs auto-merge once CI passes (`.github/workflows/dependabot-auto-merge.yml`), except major version bumps.

Pushing a `v*` tag runs `.github/workflows/release.yml`, which builds with `uv build` and publishes to PyPI through trusted publishing (the `pypi` environment, no token secret). Bump `version` in `pyproject.toml` before tagging, because PyPI rejects a version it already has.

Requires Python 3.11+ (see `pyproject.toml`), and modules import each other with relative imports (`from . import settings`). The package must be installed to run; `uv sync` installs it.

## Architecture

Everything is a plugin loaded by name from `settings.toml`, resolved dynamically in `streamcables.py:plugins()`:

- `config["main"]["reader"]` names one module (e.g. `icecast`) whose `register()` function is called.
- `config["main"]["writers"]` names one or more modules (e.g. `stdout`, `twitter`) whose `register()` functions are each called.
- Each plugin module's `register()` returns a callable — the reader's callable takes no args and returns an `info` dict with at least `hash` and `now` keys; each writer's callable takes that `info` dict.
- The main loop (`streamcables.py:main`) polls the reader on `refresh-rate` (seconds), and only invokes the writers when `info["hash"]` changes from the last poll — this is how track changes are detected and deduped.
- A plugin that isn't installed/importable is skipped with a warning rather than crashing the run (see the `NotImplementedError` catch in `plugins()` — new plugins should follow the existing modules' `register()`/`NotImplementedError` convention to fit this).

To add a new reader or writer, add a module at `streamcables/<name>.py` exposing `register()`, and reference `<name>` in `settings.toml`.

Existing plugins:
- `icecast.py` — reader; scrapes an icecast `status.xsl` page with BeautifulSoup for the currently-playing track.
- `shoutcast.py` — reader for the SHOUTcast DNAS JSON stats and legacy `7.html` endpoints.
- `stdout.py` — writer; prints to the screen.
- `twitter.py` — writer; posts to Twitter via tweepy, handling OAuth token storage/refresh under the user's app data dir.

## Settings

Config is TOML, loaded by `settings.py:init()` from an OS-specific app data dir (via `appdirs.AppDirs("StreamCables", "NoNoTools")`), not from the repo. If the file doesn't exist, it's copied from `streamcables/settings.default.toml` and the process exits, prompting the user to edit it and rerun. See `README.md` for the settings file format (`[main]`, `[icecast]`, `[shoutcast]`, `[twitter]` sections).
