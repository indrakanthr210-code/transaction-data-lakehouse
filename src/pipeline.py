import csv, hashlib, json, sqlite3
from pathlib import Path
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone

def timestamp(s):
    d=datetime.fromisoformat(s)
    if d.utcoffset() is None: raise ValueError("timezone required")
    return d.astimezone(timezone.utc).isoformat(timespec="microseconds")

def validate(r):
    tx,account,category=(r[k].strip() for k in ("transaction_id","account_id","merchant_category"))
    if not all((tx,account,category)): raise ValueError("missing identifier")
    if r["currency"]!="USD": raise ValueError("unsupported currency")
    if r["status"] not in ("settled","pending","failed"): raise ValueError("unsupported status")
    amount=Decimal(r["amount_usd"])*100
    if not amount.is_finite() or amount<=0 or amount!=amount.to_integral_value() or amount>10**12: raise ValueError("invalid amount")
    return tx,account,category,int(amount),timestamp(r["event_timestamp"]),timestamp(r["updated_at"]),r["status"]

def execute(source=Path("data/transactions.csv"), db=Path("output/transactions.db"), report=Path("output/quality_report.json")):
    source,db=Path(source),Path(db)
    db.parent.mkdir(parents=True,exist_ok=True)
    checksum=hashlib.sha256(source.read_bytes()).hexdigest()
    with sqlite3.connect(db) as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS runs (checksum TEXT PRIMARY KEY, accepted INTEGER, rejected INTEGER);
        CREATE TABLE IF NOT EXISTS raw (checksum TEXT, row_no INTEGER, payload TEXT, PRIMARY KEY(checksum,row_no));
        CREATE TABLE IF NOT EXISTS quarantine (checksum TEXT,row_no INTEGER,reason TEXT, PRIMARY KEY(checksum,row_no));
        CREATE TABLE IF NOT EXISTS staging (id TEXT PRIMARY KEY,account TEXT,category TEXT,cents INTEGER,event_at TEXT,updated_at TEXT,status TEXT);
        CREATE TABLE IF NOT EXISTS mart (day TEXT,category TEXT,n INTEGER,cents INTEGER,PRIMARY KEY(day,category));
        """)
        c.execute("BEGIN IMMEDIATE")
        repeated=c.execute("SELECT 1 FROM runs WHERE checksum=?",(checksum,)).fetchone() is not None
        if not repeated:
            accepted=rejected=0
            with source.open(newline="",encoding="utf-8") as f:
                for i,r in enumerate(csv.DictReader(f),1):
                    c.execute("INSERT INTO raw VALUES (?,?,?)",(checksum,i,json.dumps(r)))
                    try: record=validate(r)
                    except (ValueError,InvalidOperation,KeyError,AttributeError,TypeError,OverflowError) as e:
                        c.execute("INSERT INTO quarantine VALUES (?,?,?)",(checksum,i,str(e)));rejected+=1;continue
                    c.execute("""INSERT INTO staging VALUES (?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET account=excluded.account,category=excluded.category,cents=excluded.cents,event_at=excluded.event_at,updated_at=excluded.updated_at,status=excluded.status WHERE excluded.updated_at>staging.updated_at""",record)
                    accepted+=1
            c.execute("INSERT INTO runs VALUES (?,?,?)",(checksum,accepted,rejected))
            c.execute("DELETE FROM mart")
            c.execute("INSERT INTO mart SELECT substr(event_at,1,10),category,count(*),sum(cents) FROM staging WHERE status='settled' GROUP BY 1,2")
        raw=c.execute("SELECT count(*) FROM raw").fetchone()[0]
        accepted,rejected=c.execute("SELECT coalesce(sum(accepted),0),coalesce(sum(rejected),0) FROM runs").fetchone()
        quarantined=c.execute("SELECT count(*) FROM quarantine").fetchone()[0]
        settled=c.execute("SELECT count(*),coalesce(sum(cents),0) FROM staging WHERE status='settled'").fetchone()
        mart=c.execute("SELECT coalesce(sum(n),0),coalesce(sum(cents),0) FROM mart").fetchone()
        if raw!=accepted+rejected or rejected!=quarantined or settled!=mart: raise ValueError("reconciliation failed")
        result=dict(already_processed=repeated,raw_rows=raw,accepted_rows=accepted,rejected_rows=rejected,staged_rows=c.execute("SELECT count(*) FROM staging").fetchone()[0],settled_count=settled[0],settled_cents=settled[1],reconciliation_passed=True)
    if report:
        report=Path(report);report.parent.mkdir(parents=True,exist_ok=True);report.write_text(json.dumps(result,indent=2))
    return result

if __name__=="__main__":
    print(json.dumps(execute(),indent=2))
