from __future__ import annotations
import hashlib, json
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any
from .database import get_connection

PROVIDERS = {"iddaa", "sportradar"}

class IngestError(ValueError):
    pass

def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")

def required_text(value: Any, field: str, limit: int = 200) -> str:
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
        raise IngestError(f"{field}: boş olmayan, en fazla {limit} karakter metin gerekli")
    return value.strip()

def timestamp(value):
    if value is None: return utc_now()
    if not isinstance(value, str): raise IngestError("captured_at_utc ISO-8601 metin olmalı")
    try: parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc: raise IngestError("captured_at_utc geçerli ISO-8601 olmalı") from exc
    if parsed.tzinfo is None: raise IngestError("captured_at_utc saat dilimi içermeli")
    return parsed.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")

def decimal_odds(value):
    try: number = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc: raise IngestError("odds_decimal sayısal olmalı") from exc
    if not number.is_finite() or number <= 1 or number > 100000:
        raise IngestError("odds_decimal 1 ile 100000 arasında sonlu değer olmalı")
    return format(number, "f")

def ingest_snapshot(db_path, document: dict[str, Any]) -> dict[str, int]:
    if not isinstance(document, dict): raise IngestError("JSON nesnesi gerekli")
    provider = required_text(document.get("provider"), "provider", 32).lower()
    if provider not in PROVIDERS: raise IngestError("provider yalnızca iddaa veya sportradar olabilir")
    endpoint = required_text(document.get("endpoint"), "endpoint", 1000)
    event_id = required_text(document.get("provider_event_id"), "provider_event_id", 128)
    home = required_text(document.get("home_name"), "home_name")
    away = required_text(document.get("away_name"), "away_name")
    if home.casefold() == away.casefold(): raise IngestError("ev ve deplasman takımları aynı olamaz")
    competition = document.get("competition_name")
    if competition is not None: competition = required_text(competition, "competition_name")
    status = required_text(document.get("status", "unknown"), "status", 32)
    captured = timestamp(document.get("captured_at_utc"))
    odds = document.get("odds", [])
    if not isinstance(odds, list) or len(odds) > 10000: raise IngestError("odds en fazla 10000 elemanlı liste olmalı")
    normalized = []
    for i, item in enumerate(odds):
        if not isinstance(item, dict): raise IngestError(f"odds[{i}] nesne olmalı")
        normalized.append((required_text(item.get("market_key"), f"odds[{i}].market_key", 100),
          required_text(item.get("outcome_key"), f"odds[{i}].outcome_key", 100),
          None if item.get("line_value") is None else required_text(str(item["line_value"]), f"odds[{i}].line_value", 40),
          decimal_odds(item.get("odds_decimal"))))
    raw = json.dumps(document.get("raw_payload", document), ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()
    with get_connection(db_path) as conn:
        raw_id = conn.execute("""INSERT INTO raw_payloads(provider,endpoint,captured_at_utc,http_status,content_type,payload_sha256,body)
          VALUES(?,?,?,?,?,?,?)""", (provider,endpoint,captured,document.get("http_status",200),
          document.get("content_type","application/json"),digest,raw)).lastrowid
        existing = conn.execute("SELECT match_id FROM provider_events WHERE provider=? AND provider_event_id=?",
          (provider,event_id)).fetchone()
        requested_match_id = document.get("internal_match_id")
        if requested_match_id is not None and (not isinstance(requested_match_id, int) or requested_match_id <= 0):
            raise IngestError("internal_match_id pozitif tam sayı olmalı")
        if existing:
            match_id = existing["match_id"]
            if requested_match_id is not None and requested_match_id != match_id:
                raise IngestError("Bu sağlayıcı etkinliği farklı bir iç maç kaydına bağlı")
            conn.execute("UPDATE matches SET home_name=?,away_name=?,competition_name=?,status=? WHERE id=?",
              (home,away,competition,status,match_id))
        elif requested_match_id is not None:
            found = conn.execute("SELECT id FROM matches WHERE id=?", (requested_match_id,)).fetchone()
            if not found:
                raise IngestError("internal_match_id bulunamadı")
            match_id = requested_match_id
            conn.execute("INSERT INTO provider_events(match_id,provider,provider_event_id) VALUES(?,?,?)",
              (match_id,provider,event_id))
        else:
            match_id = conn.execute("""INSERT INTO matches(home_name,away_name,competition_name,status,created_at_utc)
              VALUES(?,?,?,?,?)""", (home,away,competition,status,captured)).lastrowid
            conn.execute("INSERT INTO provider_events(match_id,provider,provider_event_id) VALUES(?,?,?)",
              (match_id,provider,event_id))
        conn.executemany("""INSERT INTO odds_observations(match_id,provider,market_key,outcome_key,line_value,odds_decimal,captured_at_utc,raw_payload_id)
          VALUES(?,?,?,?,?,?,?,?)""", [(match_id,provider,m,o,l,p,captured,raw_id) for m,o,l,p in normalized])
    return {"match_id":int(match_id),"raw_payload_id":int(raw_id),"observations_inserted":len(normalized)}

def record_collection_error(db_path, provider, endpoint, message, http_status=None, response_body=None):
    with get_connection(db_path) as conn:
        conn.execute("""INSERT INTO collection_errors(provider,endpoint,occurred_at_utc,http_status,response_body,error_message)
          VALUES(?,?,?,?,?,?)""", (str(provider)[:32],str(endpoint)[:1000],utc_now(),http_status,
          str(response_body or "")[:20000],str(message)[:2000]))
