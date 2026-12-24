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
- Append-only odds observation and raw-payload storage schema.
- No generated/demo match data and no silent fallback behavior.

The upstream collector is deliberately not enabled until source transport, event identity, and update cadence have been verified. Empty data views mean no real records have been collected.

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
