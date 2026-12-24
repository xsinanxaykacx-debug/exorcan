# EXORCAN

Independent football live-data collection and analysis platform.

EXORCAN is a new project. It does not embed, import, or depend on the source code, UI, database, or runtime architecture of CANORAN or any other existing project.

## Project principles

- Collect only data received from real upstream responses.
- Preserve every observed odds change with its own capture timestamp; never overwrite earlier movements.
- Keep provider event identifiers and internal match identity explicit and auditable.
- Store raw source payloads alongside normalized records so parsing can be reviewed and corrected.
- Log request failures with endpoint, HTTP status, response body (subject to safe size limits), and capture time. Never turn failures into synthetic data.
- Make collection cadence configurable and measure it rather than assuming an update frequency.
- Keep the application on the `main` branch.

## Initial development sequence

1. Verify live and prematch data endpoints and their update behavior.
2. Define the canonical match, market, outcome, score, event, statistics, and odds-history schema.
3. Implement a fault-tolerant collector and deterministic parser with tests based on captured real payloads.
4. Build the analysis API and query layer.
5. Build the live dashboard, match detail, odds movement history, minute matrix, and analysis interface.
6. Run end-to-end tests against real upstream responses before enabling continuous collection.

## Current status

Repository initialized. Data-source discovery is in progress. No production collector, database, or UI is claimed to exist yet.

See [Data-source discovery](docs/data-source-discovery.md).
