# EXORCAN

EXORCAN is an independent football live-data collection and analysis application.

## Run the local dashboard
Requirements: Python 3.12 or newer; standard library only.

    git pull --ff-only
    .\run.ps1

Open http://127.0.0.1:8766

## Run the live collector
Start the dashboard in one PowerShell window. Start the collector in a second window:

    .\run-collector.ps1

The collector polls the Iddaa live-event list and fetches each live event detail. The default interval is 15 seconds (minimum 5). Stop it with Ctrl+C. A single pass can be checked with:

    C:\Python314\python.exe -m exorcan.collector --once

The captured Iddaa event may include a BetRadar/Sportradar event identifier (src/sei). EXORCAN stores that identifier as a separate provider-event mapping to the same internal match. This is NOT a second independent Sportradar feed: only the Iddaa HTTP endpoints are polled by this collector.

## Data integrity
- Every polling observation is append-only with a UTC capture timestamp; distinct changes within the same minute are retained.
- Both odd and wodd source fields are retained when supplied.
- Original response JSON is stored with SHA-256, endpoint, HTTP status and content type.
- HTTP and parsing errors are recorded; failed requests do not create synthetic odds.
- The collector does not claim to capture every intermediate odds movement between polls. The source WebSocket/SignalR transport still requires measured verification.

## API
- POST /api/ingest: validated normalized snapshots.
- POST /api/collection-errors: source error evidence.
- GET /api/matches, GET /api/matches/{id}/odds, GET /api/analysis/movements.

## Tests
    C:\Python314\python.exe -m unittest discover -s tests -v
