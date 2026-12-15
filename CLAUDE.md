# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Morinus 6.2 (traditional astrology, Robert Nagy, GPL v3) recovered by decompiling the 2014 Windows `morinus.exe` (Python 2.7 bytecode), ported to Python 3 / wxPython 4 (Phoenix) / Pillow, plus added traditional techniques. It must run on Linux (GTK3) and Windows. All modules live flat in the repo root; the program runs from its own folder (`morinus.py` chdirs there) and reads/writes relative paths (`Opts/`, `Hors/`, `Res/`, `SWEP/Ephem/`).

## Commands

```sh
./build.sh                 # compile the Swiss Ephemeris C extension (SWEP/src) -> ./sweastrology*.so
./install.sh               # .venv (system wx/Pillow + timezonefinder), build.sh, offline atlas, menu entry
./morinus                  # run (uses .venv/bin/python if present); or: python3 morinus.py
python3 tools/build_atlas.py   # build Res/atlas.db (needed by some tests / the smoke test)

# unit tests (CI runs them under xvfb on Linux; must all pass before committing)
python3 -m unittest discover -s tests -p 'test_*.py'
python3 -m unittest discover -s tests -p 'test_multiwheel_layout.py'        # one file
python3 -m unittest discover -s tests -p 'test_multiwheel_layout.py' -k test_glyph_clearance   # one test (tests/ is not a package)

# calculation regression: every computed value vs. the Swiss Ephemeris 2.10 reference (run with empty Opts/)
python3 tests/refdump.py . /tmp/py3.json
python3 tests/refcompare.py tests/reference/se210.json.gz /tmp/py3.json

# GUI smoke test: opens every menu command/popup/dialog. Run on a COPY of the folder (it saves options).
cp -r . /tmp/copy
xvfb-run -a -s "-screen 0 1600x1000x24" python3 tests/guismoke.py /tmp/copy /tmp/out --exercise [--multiwheel-only] [--lang 3] [--variant 1|2|3] [--shots]
python3 tests/check_smoke.py /tmp/out/guismoke.json   # must report 0 errors and 0 clipped controls
```

There is no linter configured. CI (`.github/workflows/guismoke.yml`) runs unit tests and GUI smoke tests on Linux and Windows; `windows.yml` builds the PyInstaller/Inno Setup package and runs reference comparisons; `macos.yml` builds and smoke-tests native Intel and Apple Silicon DMGs. `release.yml` runs on a public `v<version>` tag matching `version.py` and publishes only after Windows and both macOS matrix jobs succeed. `classic.yml` is dispatched manually to publish the legacy `clean-port` edition.

## Architecture

- **Entry / main window**: `morinus.py` creates `options.Options()`, sets the language, and opens `morin.MFrame` (`morin.py`, very large). `MFrame.buildMenus()` builds every menu with the `new(...)` helper, and `enableMenus()` lists the ids that need an open chart. Menu handlers (`onTransits`, `onRevolutions`, …) create charts and open windows.
- **Ephemeris**: `astrology.py` is `from sweastrology import *` (the compiled C extension from `SWEP/src`) plus SE constants. `swe_compat.py` exposes the subset of the pyswisseph API that `hor_tools` uses, registered as `swisseph`.
- **Chart model**: `chart.Chart(name, male, chart.Time(...), chart.Place(...), htype, notes, options, full)` computes everything (planets, houses, lots, fortune, almutens, syzygy, …) via the per-technique calculation modules (`planets.py`, `houses.py`, `lots.py`, `firdaria.py`, `primdirs.py` and the `*pd.py` direction methods…). Secondary charts (transits, returns) use `full=False`. Saved charts are pickled `.hor` files in `Hors/`, loaded with `morin.MFrame.subLoad(...)`; the format must stay readable by Windows Morinus 6.2.
- **Window pattern**: each table/technique is usually a triple: calculation module `foo.py`, `fooframe.py` (wx.Frame), `foownd.py` (drawing, mostly bitmap tables on `commonwnd.CommonWnd`); options dialogs are `*dlg.py`. Newer "workspace" windows (`positionsworkspace.py`, `ephemerisworkspace.py`, …) group several tables in tabs, with tab catalogs in pure modules (`positionscatalog.py`, `hourscatalog.py`, …).
- **Chart drawing**: `graphchart.GraphChart(...).drawChart()` returns a `wx.Bitmap` for the single wheel and the existing bi-wheel; its radii are hard-coded per branch. The multi-wheel (`multiwheel.py`, branch work described in `docs/MULTIWHEEL-REDESIGN.md` and `docs/MULTIWHEEL-BRIEF.md`) is a separate renderer and must not call or change `GraphChart`; its logic is split into wx-free, unit-tested modules (`multiwheel_layout.py`, `multiwheel_sources.py`, `multiwheel_time.py`, `multiwheel_returnnav.py`, `multiwheel_highlight.py`) and shared geometry/labels in `wheel_primitives.py`. Wheel orientation: longitude `lon` is at angle `math.pi + math.radians(asc - lon)`.
- **Options**: Morinus's own settings are `options.Options` saved as `.opt` files in `Opts/` (format must stay compatible with Windows Morinus). Settings for added features go in `Opts/traditional.json` via `tradoptions.py` (`DEFAULTS`, `get`). Don't add new keys to the `.opt` files.
- **Texts / i18n**: Morinus's original texts are dict tables in `mtexts.py` (`txts...eng` etc., languages in `mtexts.langtexts`), Serbian overlays in `mtexts_sr.py`. Texts added after 6.2 are written in English in the code and wrapped in `i18n.tr(...)`; their Serbian goes in `i18n_sr.TEXTS` (menu texts without `...`/`:`/shortcut). `tests/test_serbian.py` checks the tables.
- **hor_tools/**: vendored traditional-analysis library (planetary conditions, temperament, …). Keep it unchanged so it can be updated from upstream (see `hor_tools/VENDORED.txt`); Morinus glue lives in `traditional.py` and `swe_compat.py`.
- **Pure helpers for testability**: new logic is put in modules without wx imports (e.g. `commandindex.py`, `settingsindex.py`, `transitsearch.py` helpers, `chartquality.py`) so unit tests run headless.

## Rules

- Do not change astrological calculations or the existing single/bi-wheel and table appearance unless asked; refcompare must still match. Add new modules rather than growing `graphchart.py`/`morin.py` logic.
- Indentation: decompiled files (header "Recovered from morinus.exe") use 4 spaces; most new modules use tabs. Match the file you edit.
- One menu entry per feature (no two commands leading to the same place). New chart-dependent commands go in `buildMenus()` and `enableMenus()`, and new GUI features need a step in `tests/guismoke.py` (`HANDLERS`).
- Every new user-visible string goes through `i18n.tr` with a Serbian entry in `i18n_sr.py`.
- Never commit personal data: `Opts/*`, `Hors/*.hor` (except the shipped `Morinus.hor`), `Res/placedb.dat`, `Res/atlas.db`.
- Known original-program bugs kept on purpose are listed in README "Known issues" and in `tests/check_smoke.py` `KNOWN`.

@AGENTS.md

## Release and synchronization procedure

- Follow `AGENTS.md`. Make general changes in the public canonical codebase, then synchronize public commits into the private installation; never push or merge private history into public. If a general fix originates privately, transfer only audited shared changes onto a clean public branch/clone. Do not push all branches or tags.
- Before publication, check the staged diff, tracked files and commit ancestry for personal data, private modules, private configuration and unrelated changes. Review shared source differences after synchronizing, preserving intentional private-only differences.
- Run the Windows and GUI CI on public main and dispatch `macos.yml` for both architectures. Inspect failed job steps/logs before modifying source; a runner allocation failure is not a compilation failure.
- Match the public and private `version.py` values, and add the matching section to `packaging/changes.md`. Only tag a tested, clean public commit. Never create release tags in the private repository.
- After tag-triggered release succeeds, verify the Windows installer and portable ZIP, Intel and Apple Silicon DMGs, Linux archive, `files.json` and `latest.json`. Validate asset names, checksums and the update metadata, and test upgrading without losing charts, options or places. Windows can self-install updates; Linux/macOS notify and open the download page. Older releases without file manifests require a full installer.
- Publish Morinus Classic separately via `classic.yml`; it must never become the latest Traditional release. Native Git installations are updated with Git, not packaged installers.
