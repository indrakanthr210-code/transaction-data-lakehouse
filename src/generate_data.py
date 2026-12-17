import csv, random
from pathlib import Path
from datetime import datetime, timedelta, timezone

FIELDS = ["transaction_id","account_id","merchant_category","amount_usd","currency","event_timestamp","updated_at","status"]

def generate(path=Path("data/transactions.csv"), count=250, seed=42):
    if count < 5:
        raise ValueError("count must be at least 5")
    rng=random.Random(seed)
    start=datetime(2026,11,1,tzinfo=timezone.utc)
    rows=[]
    for i in range(count):
        dt=start+timedelta(minutes=i*13)
        rows.append(dict(transaction_id=f"TXN-{i+1:06d}",account_id=f"ACC-{rng.randrange(100,130)}",merchant_category=rng.choice(["grocery","travel","fuel"]),amount_usd=f"{rng.randrange(100,50000)/100:.2f}",currency="USD",event_timestamp=dt.isoformat(),updated_at=(dt+timedelta(minutes=1)).isoformat(),status=rng.choice(["settled","pending","failed"])))
    rows.append(dict(rows[4],amount_usd="27.40",updated_at=(datetime.fromisoformat(rows[4]["updated_at"])+timedelta(minutes=2)).isoformat()))
    rows.extend([dict(rows[1],transaction_id="BAD-NEGATIVE",amount_usd="-12"),dict(rows[2],transaction_id=""),dict(rows[3],transaction_id="BAD-CURRENCY",currency="BTC")])
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    return len(rows)

if __name__=="__main__":
    print(generate(),"synthetic rows generated")
