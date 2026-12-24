# EXORCAN

EXORCAN is an independent football live-data collection and analysis application.

## Run on Windows

Requirements: Python 3.12 or newer. Runtime uses only the Python standard library.

```powershell
git pull --ff-only
.\run.ps1
```

Open http://127.0.0.1:8766

## Current scope

- Modular browser UI (HTML, CSS, ES modules).
- Local HTTP API and SQLite database.
- Explicit health and data-availability states.
- `POST /api/ingest`: validated normalized provider snapshots; every observation is append-only.\n- `POST /api/collection-errors`: stores HTTP status, response body, endpoint and error.\n- `GET /api/matches`, `/api/matches/{id}/odds`, `/api/analysis/movements`.\n- Raw payload SHA-256 and original bytes are retained per capture.
- No generated/demo match data and no silent fallback behavior.

The upstream polling/WebSocket collector is not yet enabled: transport, event identity mapping and update cadence still require source verification. The ingestion API is operational, but only explicitly submitted real provider snapshots are stored. Empty data views mean no real records have been collected. Never submit generated/demo values to the ingestion API.

## Project layout

- `server.py`: local HTTP server and API routes.
- `exorcan/database.py`: SQLite schema and connection management.
- `static/`: modular frontend.
- `tests/`: standard-library tests.
- `data/`: runtime database (ignored by Git).
- `docs/data-source-discovery.md`: source evidence and verification checklist.

## Tests

```powershell
python -m unittest discover -s tests -v
```
