# Data-source discovery

Status: initial evidence reviewed; live behavior is not yet verified.

## Captured evidence

Reference capture: [CAN repository commit 07b389b](https://github.com/xsinanxaykacx-debug/can/commit/07b389ba6abbccbe22f906ce4069635d36e9c758), file `iddaacom verileri.txt`.

The capture contains successful browser requests to:

| Endpoint | Evidence in capture | Initial interpretation |
|---|---|---|
| `sportsbookv2.iddaa.com/sportsbook/get_market_config` | HTTP 200; market/group configuration payload | Market metadata/configuration |
| `sportsbookv2.iddaa.com/sportsbook/info` | HTTP 200; response includes event data | Full response structure needs inspection before assigning a collection role |
| `sportsbookv2.iddaa.com/sportsbook/event/{id}` | HTTP 200; event, teams, markets, outcomes, and score-state object | Candidate event detail and odds snapshot endpoint |
| `contentv2.iddaa.com/appconfig?platform=WEB` | HTTP 200; application configuration | Client configuration, not match history |
| `statisticsv2.iddaa.com/statistics/soccer/match-card/{id}?isLive=true` | HTTP 200 | Candidate live match statistics endpoint |

The captured event detail for Iddaa event `3452283` includes:

- Iddaa event ID: `i = 3452283`
- Home and away team names
- Sport ID: `sid = 1`
- Live flag: `il = true`
- Market array `m[]`, with market identifiers/type fields and outcome array `o[]`
- Outcome fields including `no`, `odd`, `wodd`, and `n`
- A score-state object `sc` containing event ID, minute, score-state fields, and source timestamp
- A nested provider mapping identifying `src = "BetRadar"` and `sei = "77499748"`

This supports recording the Iddaa event ID and BetRadar event ID as separate external identifiers linked to one internal match. It does not prove that the detail endpoint is the only or authoritative live transport.

## Questions to answer before collector design is frozen

1. Which endpoint supplies the complete live event list, and how are additions, removals, postponements, and status changes represented?
2. Does repeated polling of the event detail endpoint return every odds movement, or only the latest snapshot?
3. Is there a WebSocket/SignalR stream used by the site, and what exact messages carry score, clock, events, and odds?
4. What are the actual update intervals and server timestamps for each data class?
5. Which fields are stable identifiers for markets and outcomes across payloads?
6. What are the rate limits, required headers, cache behavior, and failure responses?
7. Does the statistics endpoint expose live values incrementally, and how are missing/unavailable statistics represented?

## Verification protocol

- Capture the same live event repeatedly over a measured interval.
- Record request start/end times, HTTP status, response headers, server timestamps, and payload hashes.
- Compare market/outcome values between consecutive responses to establish whether intermediate odds changes can be missed.
- Inspect browser network traffic for WebSocket/SignalR connections and preserve representative frames.
- Validate all event identity links against multiple matches, not one example.
- Save raw payload fixtures and write parser tests before implementing normalized ingestion.
- Treat unavailable fields as unavailable. Do not infer or fabricate them.

## Data integrity requirements

- Every odds observation is append-only and has a UTC capture timestamp.
- Preserve both offered and displayed odds fields when present; do not silently choose one.
- Preserve market identity, outcome identity, line/handicap value, and source identifiers.
- Store source payloads or a content-addressed raw-payload reference for auditability.
- Deduplicate only exact repeated observations according to a documented key; never collapse distinct price changes within the same minute.
- A failed request produces an error record and no synthetic match, score, statistic, or odds row.
