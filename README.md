# Verso

A desktop app for writing metadata (dates, titles, descriptions, tags) to photos and videos, plus
some basic library tools. Built with Electron + React (Chakra UI) and a Python backend (Sanic,
SQLAlchemy, SQLite).

## Project Setup

### Install

```bash
npm install
cd backend && uv sync
```

### Development

```bash
npm run dev
```

### Build

```bash
# For windows
npm run build:win

# For macOS
npm run build:mac

# For Linux
npm run build:linux
```

## To-do

Found in the 2026-12-17 review. Details live in `CLAUDE.md`.

### Blocking
- [ ] Fix the backend import crash: `app.py` imports `verso.host.routes`, but routes live in `verso/routes/`; also register the `library` blueprint
- [ ] Handle the `waitForHealth()` result in `src/main/index.ts`: it returns `false` instead of throwing, so the window opens with a dead backend; `return` after `app.quit()`
- [ ] `models.py`: make the Python enums subclass `enum.Enum`; use SQLAlchemy `Enum` only as the column type
- [ ] `models.py`: give `raw_metadata` an explicit `JSON` column type
- [ ] `engine.py`: change the `db_path` type to `Path`; create the DB in the user-data dir passed in from Electron
- [ ] Renderer can't reach the backend (the CSP `default-src 'self'` blocks it): route calls through IPC → main, and add a per-launch auth token

### Schema
- [ ] Use `Mapped[X | None]` for optional columns
- [ ] Add foreign keys and relationships (`asset_id`, `derived_from_file_id`, `primary_file_id`)
- [ ] Make `File.modified_at` the filesystem mtime instead of a server default
- [ ] Add a unique constraint on `files.path` and indexes on `sha256` and `asset_id`
- [ ] Add an `original` value to `Role`; reorder `DatePrecision`
- [ ] Add tables for tags, people, places, albums, and the metadata write history
- [ ] Set up Alembic migrations

### Electron
- [ ] Replace the hardcoded port 8000 with a free port
- [ ] Make the backend path cross-platform and work when packaged; ship the backend in `electron-builder.yml`
- [ ] Replace scaffold leftovers (appId, AppUserModelId, window title, author, publish URL, `Versions.tsx`, `ping` IPC)
- [ ] Enable `sandbox` in `webPreferences`
- [ ] Fill in or delete the empty `config.ts` and `env.d.ts`; run `npm run format`

### Python hygiene
- [ ] Fix the 12 `ruff check` errors
- [ ] Add `verso/host/__init__.py`; fill in the `pyproject.toml` description and `backend/README.md`
- [ ] Add tests (DB layer with in-memory SQLite, plus route tests)

### Decisions
- [ ] Renderer ↔ backend transport (IPC via main recommended)
- [ ] Metadata engine (ExifTool recommended) and write strategy (in-place vs. XMP sidecar, backup + verify)
- [ ] Field → tag mapping (EXIF/IPTC/XMP/QuickTime)
- [ ] Define the "basic tools" (duplicates, rename by date, bulk date shift, …)
