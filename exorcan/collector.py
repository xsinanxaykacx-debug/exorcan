from __future__ import annotations
import argparse, json, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from .database import initialize_database
from .ingest import IngestError, ingest_snapshot, link_provider_event, record_collection_error

BASE="https://sportsbookv2.iddaa.com/sportsbook"
EVENTS=BASE+"/events?"+urlencode({"st":1,"type":1,"version":0})
HEADERS={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36","Accept":"application/json, text/plain, */*","Origin":"https://www.iddaa.com","Referer":"https://www.iddaa.com/"}

def now_utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00","Z")

class SourceRequestError(RuntimeError):
    def __init__(self, endpoint, status, body, message="source request failed"):
        super().__init__(message); self.endpoint=endpoint; self.status=status; self.body=body

def request_json(url, timeout=15):
    req=Request(url,headers=HEADERS,method="GET")
    try:
        with urlopen(req,timeout=timeout) as response:
            status=response.status; content_type=response.headers.get("Content-Type","application/json"); body=response.read()
    except HTTPError as exc:
        raise SourceRequestError(url,exc.code,exc.read(20000).decode("utf-8",errors="replace")) from exc
    except (URLError,TimeoutError,OSError) as exc:
        raise SourceRequestError(url,None,str(exc)) from exc
    text=body.decode("utf-8",errors="replace")
    try: payload=json.loads(text)
    except json.JSONDecodeError as exc: raise SourceRequestError(url,status,text[:20000],"JSON parse error") from exc
    if not isinstance(payload,dict): raise SourceRequestError(url,status,text[:20000],"JSON root is not an object")
    return payload,status,content_type,text

def live_events(payload):
    if payload.get("isSuccess") is not True: raise ValueError("Iddaa event-list isSuccess=true değil")
    data=payload.get("data"); events=data.get("events") if isinstance(data,dict) else None
    if not isinstance(events,list): raise ValueError("Iddaa data.events listesi bulunamadı")
    return [e for e in events if isinstance(e,dict) and e.get("il") is True and e.get("i") is not None]

def event_detail(payload):
    if payload.get("isSuccess") is not True or not isinstance(payload.get("data"),dict):
        raise ValueError("Iddaa event-detail yanıtı başarılı değil veya data nesnesi yok")
    return payload["data"]

def betradar_id(value):
    if isinstance(value,dict):
        if str(value.get("src","")).casefold() in {"betradar","sportradar"} and value.get("sei") is not None:
            return str(value["sei"])
        for child in value.values():
            found=betradar_id(child)
            if found: return found
    elif isinstance(value,list):
        for child in value:
            found=betradar_id(child)
            if found: return found
    return None

def normalize_odds(markets):
    rows=[]
    if not isinstance(markets,list): return rows
    for market in markets:
        if not isinstance(market,dict): continue
        market_key="t:"+str(market.get("t","?"))+"|st:"+str(market.get("st","?"))+"|i:"+str(market.get("i","?"))
        line=market.get("v"); outcomes=market.get("o")
        if not isinstance(outcomes,list): continue
        for outcome in outcomes:
            if not isinstance(outcome,dict) or outcome.get("odd") is None: continue
            key="no:"+str(outcome["no"]) if outcome.get("no") is not None else "n:"+str(outcome.get("n","unknown"))[:90]
            rows.append({"market_key":market_key,"outcome_key":key,"line_value":None if line is None or line == "" else str(line),
                         "odds_decimal":str(outcome["odd"]),
                         "odds_wodd_decimal":None if outcome.get("wodd") is None else str(outcome["wodd"])})
    return rows

def collect_once(db_path,timeout=15):
    payload,_,_,_=request_json(EVENTS,timeout); events=live_events(payload)
    result={"events_seen":len(events),"events_stored":0,"observations":0,"errors":0}
    for listed in events:
        event_id=str(listed["i"]); endpoint=BASE+"/event/"+event_id
        try:
            raw,status,content_type,_=request_json(endpoint,timeout)
            detail=event_detail(raw); markets=detail.get("m")
            if not isinstance(markets,list): markets=listed.get("m",[])
            home=detail.get("hn") or listed.get("hn"); away=detail.get("an") or listed.get("an")
            if not isinstance(home,str) or not home.strip() or not isinstance(away,str) or not away.strip():
                raise ValueError("Takım adları kaynak yanıtında eksik")
            competition=detail.get("cn") or listed.get("cn")
            if not isinstance(competition,str) or not competition.strip(): competition=None
            saved=ingest_snapshot(db_path,{"provider":"iddaa","endpoint":endpoint,"provider_event_id":event_id,
                "home_name":home,"away_name":away,"competition_name":competition,"status":"live",
                "captured_at_utc":now_utc(),"http_status":status,"content_type":content_type,
                "raw_payload":raw,"odds":normalize_odds(markets)})
            srid=betradar_id(raw)
            if srid: link_provider_event(db_path,saved["match_id"],"sportradar",srid)
            result["events_stored"]+=1; result["observations"]+=saved["observations_inserted"]
        except SourceRequestError as exc:
            record_collection_error(db_path,"iddaa",exc.endpoint,str(exc),exc.status,exc.body); result["errors"]+=1
        except (ValueError,IngestError) as exc:
            record_collection_error(db_path,"iddaa",endpoint,str(exc),None,""); result["errors"]+=1
    return result

def run(db_path,interval,timeout):
    if interval<5: raise ValueError("Polling aralığı en az 5 saniye olmalı")
    initialize_database(db_path)
    print("EXORCAN Iddaa collector başladı; interval="+str(interval)+"s; DB="+str(db_path),flush=True)
    while True:
        started=time.monotonic()
        try: print(json.dumps({"at":now_utc(),**collect_once(db_path,timeout)},ensure_ascii=False),flush=True)
        except SourceRequestError as exc:
            record_collection_error(db_path,"iddaa",exc.endpoint,str(exc),exc.status,exc.body)
            print("Kaynak hatası: "+str(exc)+" HTTP="+str(exc.status),flush=True)
        except Exception as exc:
            record_collection_error(db_path,"iddaa",EVENTS,str(exc),None,"")
            print("Toplama hatası: "+type(exc).__name__+": "+str(exc),flush=True)
        time.sleep(max(0,interval-(time.monotonic()-started)))

def main():
    p=argparse.ArgumentParser(description="EXORCAN gerçek Iddaa canlı oran toplayıcısı")
    p.add_argument("--db",default="data/exorcan.sqlite3"); p.add_argument("--interval",type=float,default=15)
    p.add_argument("--timeout",type=float,default=15); p.add_argument("--once",action="store_true")
    a=p.parse_args(); db=Path(a.db).resolve(); initialize_database(db)
    if a.once:
        try:
            print(json.dumps(collect_once(db,a.timeout),ensure_ascii=False))
        except SourceRequestError as exc:
            record_collection_error(db,"iddaa",exc.endpoint,str(exc),exc.status,exc.body)
            print(json.dumps({"error":str(exc),"http_status":exc.status},ensure_ascii=False))
            raise SystemExit(2)
        except Exception as exc:
            record_collection_error(db,"iddaa",EVENTS,str(exc),None,"")
            print(json.dumps({"error":type(exc).__name__+": "+str(exc)},ensure_ascii=False))
            raise SystemExit(2)
    else:
        run(db,a.interval,a.timeout)
if __name__=="__main__": main()
