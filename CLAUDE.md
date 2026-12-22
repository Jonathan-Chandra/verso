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
- **Backend entry** `backend/src/verso/__init__.py:main`: parses `--port` and `--db-path` (both
  required), calls `create_app(db_path)`, starts the parent-death watchdog thread, runs Sanic in
  single-process mode.
- **App factory** `backend/src/verso/app.py:create_app(db_path)`: a `before_server_start` listener
  creates the engine, runs `Base.metadata.create_all` (until Alembic), and stores
  `app.ctx.engine` and `app.ctx.Session` (a `sessionmaker`). `after_server_stop` disposes the
  engine, but only on a normal stop (Ctrl+C): the watchdog's `os._exit(0)` skips listeners, so a
  `-wal` file is left behind. That's safe; SQLite recovers it on the next open.
- **Watchdog** `backend/src/verso/host/watchdog.py`: blocks on stdin and exits on EOF, so the backend
  dies when Electron dies (stdin is a pipe from `spawn`). A neat trick; keep it.
- **DB layer** `backend/src/verso/adapters/db/`: `engine.py` (SQLite with WAL and foreign keys),
  `models/` package, `photo_store.py` (empty). The models package has one file per model:
  `base.py` (`Base`), `enums.py`, `asset.py`, `file.py`. **`models/__init__.py` must import every
  model** (otherwise its table isn't registered and string relationships don't resolve), and
  other code imports from `verso.adapters.db.models`, not from the individual files. Models refer to
  each other with string names in `relationship()` and import each other only under
  `if TYPE_CHECKING:`, which avoids circular imports.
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
uv run verso --port 8000 --db-path ./dev.sqlite   # run the backend alone (from backend/)
```

Running the backend alone: the watchdog waits on stdin, so Ctrl+Z then Enter (Windows) or Ctrl+D
(Mac/Linux) stops it. `*.sqlite*` and `*.db` files are git-ignored, so a local `dev.sqlite` is safe.

Note: `node_modules/`, `out/` and `backend/.venv/` are not in git, so run the install steps after
every fresh clone.

VS Code: install the recommended extensions (Python + Pylance, Ruff, ESLint; listed in
`.vscode/extensions.json`). Python errors only show in the Problems tab once those are installed
**and** `uv sync` has created `backend/.venv`. `.vscode/settings.json` points Pylance at that venv
(Windows path) and sets type checking to `standard`, the same as the CLI `pyright`.

## Known issues (found in the 2026-12-17 scan)

Ordered roughly by priority. Tick them off here as they get fixed.

### Blocking: the app can't run correctly yet
- [ ] **`library` blueprint not registered.** The import crash in `app.py` is fixed (it now imports
      from `verso.routes`), but only `health.bp` is registered. Import `library` too and call
      `app.blueprint(library.bp)`.
- [ ] **Health check result is ignored.** `src/main/index.ts:48`: `waitForHealth()` returns `false` on
      timeout but never throws, so the `catch` never runs and the window opens with a dead backend.
      Also, `app.quit()` doesn't stop the rest of the `whenReady` callback; `return` after it.
- [ ] **Electron doesn't pass `--db-path`.** The backend now requires it, so `npm run dev` can't
      start the backend until `src/main/backend.ts` adds `'--db-path', dbPath` to the `spawn` args,
      with `dbPath = join(app.getPath('userData'), 'verso.sqlite')` (or `verso-dev.sqlite` when
      `!app.isPackaged`; see "Decisions made").
- [ ] **The renderer can't reach the backend.** The CSP in `src/renderer/index.html` is
      `default-src 'self'`, which blocks `fetch('http://localhost:8000')`. Decide on an approach
      (see "Decisions to make") before working around it.

### Schema (`backend/src/verso/adapters/db/models/`)
- [ ] Optional: drop the explicit `nullable=` arguments and let `Mapped[X]` / `Mapped[X | None]`
      decide, so the type and the column can't disagree (an explicit `nullable=` overrides the type
      silently). They match today.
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
- [ ] `verso/host/` has no `__init__.py` (it works as a namespace package, but is inconsistent).
- [ ] `pyproject.toml` description is still "Add your description here"; `backend/README.md` is
      empty.
- [ ] No tests yet. Start with the DB layer and route tests with Sanic's test client
      (`sanic-testing`). `create_app` takes a file path, so use pytest's `tmp_path / "test.sqlite"`
      (a real file also exercises WAL mode and the `mkdir`).

## Decisions made

- **DB location (2026-12-22):** Electron chooses the path and passes it as `--db-path`:
  `app.getPath('userData')/verso.sqlite`, or `verso-dev.sqlite` in dev (`!app.isPackaged`) so dev
  runs never touch real data. Not next to the app (not writable when installed) and not in synced
  folders (Dropbox/OneDrive can corrupt SQLite in WAL mode). The `userData` folder is named after the
  app, so **fix `productName`/`appId` before anyone has real data**, or the DB will seem to vanish.
  Thumbnails will go in `userData/thumbnails/` later.
- **DB access in Sanic (2026-12-22):** synchronous SQLAlchemy (not async). Engine and `sessionmaker`
  live on `app.ctx`; each route opens its own short session (`with request.app.ctx.Session() as s:`,
  or `Session.begin()` for writes, which commits/rolls back for you). No shared session, no
  per-request middleware. Anything slow (scans, hashing, ExifTool) goes off the event loop with
  `await asyncio.to_thread(...)`.
- **`File.sha256` and `File.mime_type` may be empty (2026-12-22):** e.g. a file row is saved before
  it's hashed. Duplicate detection must skip files with no hash (SQL `NULL = NULL` is never true).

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
- 2026-12-22: Claude split `models.py` into a `models/` package. All three FKs are in place with
  relationships: `File.asset` ↔ `Asset.files` (`back_populates`), `File.derived_from_file`
  (self-referencing, `remote_side`), and `Asset.primary_file` (Claude's worked example of the
  assets↔files cycle: `use_alter`, `post_update`, `foreign_keys=`). Because two FK paths join the
  tables, every relationship between them names its `foreign_keys` (as a string on the `Asset`
  side). Fixed the `app.py` import crash and the column-type `Enum`. Every column's type now
  matches its nullability (`| None` exactly when nullable).
  Backend now opens the DB on startup (`--db-path`, `create_app(db_path)`, engine/sessionmaker on
  `app.ctx`). Tested by running it on a scratch DB: `/health` OK, `assets`/`files` tables with all
  three FKs, WAL mode, `foreign_keys=1`; exits when stdin closes. pyright clean. Decisions recorded
  under "Decisions made". Next: Electron must pass `--db-path`.
  Python errors weren't showing in VS Code because no Python extension was installed and
  `backend/.venv` didn't exist on that machine; added the VS Code Python settings and extension
  recommendations.
