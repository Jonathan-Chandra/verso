# Verso — project guide for Claude

## How to work with me (read first)

- **I'm writing this code myself. Act as a guide, not as the person writing it.** Explain the problem,
  point to the file and line, describe the fix or the concept, and give a short snippet only when the
  idea needs one. Don't change source files or write whole features unless I ask outright.
- Editing this CLAUDE.md is fine, and expected: keep "Known issues" and "Progress log" up to date
  as things get fixed or decided.
- I work on more than one computer. This file, committed to git, is the shared memory, so anything
  worth remembering goes here, not in machine-local memory.

## What Verso is

A desktop app for **writing metadata to photos and videos** (dates, titles, descriptions, and
possibly people, places and tags), plus a few basic library tools. The DB schema suggests it is also
meant for **digitized family archives**: scans of prints (front/back), negatives, analog video,
partial dates ("circa 1970s"), and derived files (enhanced, upscaled, color corrected).

## Architecture

```
Electron main (src/main)  ──spawn──▶  Python backend (backend/, Sanic + SQLAlchemy + SQLite)
        │                                   ▲  HTTP on 127.0.0.1:8000 (hardcoded for now)
        │ preload (src/preload)             │
        ▼                                   │
Renderer (src/renderer, React 19 + Chakra UI v3) ──── (not wired up yet) ┘
```

- **Electron main** `src/main/index.ts`: starts the backend, polls `/health`, opens the window,
  kills the backend on `will-quit`.
- **Backend launcher** `src/main/backend.ts`: spawns `backend/.venv/Scripts/verso.exe --port 8000`.
  That path only works on Windows in dev.
- **Backend entry** `backend/src/verso/__init__.py:main`: parses `--port`, starts the parent-death
  watchdog thread, runs Sanic in single-process mode.
- **Watchdog** `backend/src/verso/host/watchdog.py`: blocks on stdin and exits on EOF, so the backend
  dies when Electron dies (stdin is a pipe from `spawn`). A neat trick; keep it.
- **DB layer** `backend/src/verso/adapters/db/`: `engine.py` (SQLite with WAL and foreign keys),
  `models.py` (`Asset`, `File`), `photo_store.py` (empty).
- **Routes** `backend/src/verso/routes/`: `health.py` works; `library.py` is an empty blueprint.

Tooling: electron-vite, Electron 44, Vite 8, TypeScript 5.9, ESLint 9 and Prettier (2 spaces, single
quotes, no semicolons, width 100). Python 3.12 via **uv**, with ruff, pyright and pytest as dev deps.

## Setting up on a new machine

```bash
npm install                 # root: Electron/renderer deps
cd backend && uv sync       # creates backend/.venv, which Electron spawns from
cd .. && npm run dev        # starts Electron, which starts the backend
```

Checks:

```bash
npm run lint && npm run typecheck
cd backend && uv run ruff check src && uv run pyright && uv run pytest
uv run verso --port 8000    # run the backend alone (the watchdog waits on stdin; Ctrl+Z/Ctrl+D or close it to stop)
```

Note: `node_modules/`, `out/` and `backend/.venv/` are not in git, so run the install steps after
every fresh clone.

## Known issues (found in the 2026-12-17 scan)

Ordered roughly by priority. Tick them off here as they get fixed.

### Blocking: the app can't run correctly yet
- [ ] **Backend crashes on import.** `backend/src/verso/app.py:3-4` imports `verso.host.routes`, but
      routes live in `verso/routes/`. Confirmed: `ModuleNotFoundError`. `library.bp` is imported but
      never registered, either.
- [ ] **Health check result is ignored.** `src/main/index.ts:48`: `waitForHealth()` returns `false` on
      timeout but never throws, so the `catch` never runs and the window opens with a dead backend.
      Also, `app.quit()` doesn't stop the rest of the `whenReady` callback; `return` after it.
- [ ] **`models.py` uses the wrong `Enum`.** `models.py:3` imports `Enum` from SQLAlchemy and uses it
      as the base class for `MediaType`, `Role` and the others. Python enums must subclass
      `enum.Enum`; the SQLAlchemy `Enum(...)` is only the *column type*. Keep the two apart
      (`import enum` and `from sqlalchemy import Enum as SAEnum`, for example).
- [ ] **`Mapped[dict]` has no default SQL type.** `File.raw_metadata` needs `mapped_column(JSON)`.
- [ ] **`engine.py` type mismatch.** `create_db_engine(db_path: str)` calls `db_path.parent`, which
      only exists on `Path`. Also, nothing calls `create_engine`/`create_all` yet, and the DB file's
      location isn't decided (should be the OS app-data dir: pass `app.getPath('userData')` from
      Electron as a CLI arg).
- [ ] **The renderer can't reach the backend.** The CSP in `src/renderer/index.html` is
      `default-src 'self'`, which blocks `fetch('http://localhost:8000')`. Decide on an approach
      (see "Decisions to make") before working around it.

### Schema (`backend/src/verso/adapters/db/models.py`)
- [ ] Use `Mapped[str | None]` and the like for optional columns; SQLAlchemy 2 infers `nullable`
      from the annotation, and pyright will then catch `None` bugs.
- [ ] No `ForeignKey`s: `File.asset_id → assets.id`, `File.derived_from_file_id → files.id`,
      `Asset.primary_file_id → files.id` (a cycle; needs `use_alter=True` or a nullable column set
      after insert). Add `relationship()`s too.
- [ ] `File.modified_at` should be the file's **filesystem mtime** (set by the scanner), not a server
      default with `onupdate`. Consider separate `created_at` and `updated_at` columns for the row.
- [ ] Add indexes and constraints: `files.path` unique, an index on `files.sha256` (duplicate
      detection), and an index on `files.asset_id`.
- [ ] `Role` has no value for a plain original (`original` or `primary`); `front` only makes sense
      for scans.
- [ ] `DatePrecision` order is odd (EXACT, YEAR, DAY, …). Order it fine→coarse. Decide whether
      `taken_start`/`taken_end` stay ISO strings (fine for partial dates) or become datetimes.
- [ ] Missing concepts for a metadata app: tags/keywords, people, places/GPS, albums or events, and
      a "pending write" or audit/history table (what changed, and whether it was written to the
      file).
- [ ] No migrations. Add **Alembic** before real data exists; `create_all` can't alter tables.

### Electron side
- [ ] Port 8000 is hardcoded in `backend.ts:14` and `:28`. Pick a free port (bind to port 0 in Python
      and print it, or find one in Node) and pass it through.
- [ ] Backend path `backend/.venv/Scripts/verso.exe` is Windows- and dev-only. Packaging needs a
      plan (PyInstaller/Nuitka one-folder build placed in `extraResources`, then use
      `process.resourcesPath` when `app.isPackaged`).
- [ ] `electron-builder.yml` doesn't ship the backend at all.
- [ ] Scaffold leftovers: `appId: com.electron.app`, `setAppUserModelId('com.electron')`,
      `<title>Electron</title>`, `author: example.com`, `publish.url: example.com`, the unused
      `Versions.tsx` and assets, and the `ping` IPC.
- [ ] `sandbox: false` in `webPreferences`. Turn it on unless the preload needs Node.
- [ ] `src/main/config.ts` is empty and `src/main/env.d.ts` has an empty `ImportMetaEnv`. Fill or
      delete them.
- [ ] `backend.ts` uses 4-space indents and blank-line clutter. Run `npm run format`.

### Python hygiene
- [ ] `ruff check` reports 12 errors (unused and duplicate imports, e.g. `health.py:2-3`), all
      auto-fixable.
- [ ] `verso/host/` has no `__init__.py` (it works as a namespace package, but is inconsistent).
- [ ] `pyproject.toml` description is still "Add your description here"; `backend/README.md` is
      empty.
- [ ] No tests yet. Start with the DB layer (in-memory SQLite) and route tests with Sanic's test
      client (`sanic-testing`).

## Decisions to make (open)

1. **Renderer ↔ backend transport.** Pick one:
   - (a) Renderer → preload → `ipcMain` → main does `fetch` to the backend. CSP stays strict, and
     the port and token stay in main. **Recommended.**
   - (b) Renderer fetches the backend directly. Needs `connect-src http://127.0.0.1:<port>` in the CSP
     and CORS on Sanic.
   Either way, have the backend require a **random per-launch token** header, since any local
   process or browser page can hit an unauthenticated localhost port.
2. **Metadata writing engine.** **ExifTool** (via `pyexiftool`, or a subprocess with `-stay_open`) is
   the de facto standard. It reads and writes EXIF, IPTC and XMP for images and most video
   containers (MP4/MOV QuickTime and XMP tags). You'll have to bundle the exiftool binary. FFmpeg is
   the fallback for formats ExifTool can't write.
3. **Write strategy.** Write in place, or use XMP sidecars, or offer both? Whatever you pick: never
   touch a file without a backup or a verify step (hash before and after, re-read the written tags).
   Keep the DB as the source of truth and treat "written to file" as a sync state
   (`metadata_written_at`).
4. **Which tags map to which fields.** For example, date → `EXIF:DateTimeOriginal`,
   `XMP:DateCreated` and `QuickTime:CreateDate`; description → `XMP-dc:Description` and
   `IPTC:Caption-Abstract`. Partial dates ("1970s") can only be stored exactly in XMP; EXIF needs a
   full timestamp.
5. **Folder access.** Native folder picker through `dialog.showOpenDialog` in main. Scanning,
   hashing and thumbnails belong in the backend, as a background job with progress reporting.
6. **"Basic tools"** still to define: rename by date? find duplicates (sha256 / perceptual hash)?
   bulk date shift? Write them down here once chosen.

## Suggested roadmap

1. Get the skeleton green: fix the import crash, handle the health result, fix the models, and run
   ruff, pyright and lint clean.
2. DB bootstrap: DB path from Electron, Alembic, first migration.
3. Transport plus auth token (decision 1), and a typed `window.api` in preload.
4. "Choose folder" → backend scans the folder → `files` and `assets` rows → list in the UI.
5. Read metadata with ExifTool into `raw_metadata` and show it.
6. Edit fields in the UI → save to the DB → "write to file" with backup and verify.
7. Thumbnails, then the basic tools, then packaging (bundled Python and exiftool).

## Progress log

- 2026-12-17: First review by Claude. Scaffold done (Electron starts the backend, watchdog
  shutdown works, initial models). Backend currently fails to start (see Known issues). No
  renderer↔backend communication yet.
