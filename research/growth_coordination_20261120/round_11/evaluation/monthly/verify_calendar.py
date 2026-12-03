"""Check every original calendar panel against a raw-source UTC census and integer cell counts."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import sys


HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"source"))
from verify_source import census, ZONE
ARMS=("prompt","delayed","frozen_delayed","frozen_prompt")
PAIRS=(("delayed","prompt"),("frozen_delayed","delayed"),("frozen_prompt","prompt"),
       ("frozen_delayed","frozen_prompt"),("frozen_delayed","prompt"),("frozen_prompt","delayed"))


def verify():
    primary=json.loads((HERE/"calendar_results.json").read_bytes())
    raw=(HERE/"calendar_panels.csv.gz").read_bytes()
    assert hashlib.sha256(raw).hexdigest()==primary["issued_ledger_sha256"]
    physical,totals,_,fingerprints,_=census()
    assert fingerprints==primary["source_raw_sha256"]
    monthly_counts=defaultdict(Counter)
    intended=defaultdict(list)
    for instant,local in physical:
        m=local.year*12+local.month-1
        cell=(local.hour,min(max(local.weekday()-4,0),2))
        y=int(totals[instant]>=100) if instant in totals else None
        if y is not None:
            monthly_counts[m][cell,y]+=1
        if local.year in (2023,2024):
            intended[local.strftime("%Y-%m")].append((local,cell,y))
    reader=iter(csv.DictReader(io.StringIO(gzip.decompress(raw).decode(),newline="")))
    labels=Counter()
    score_evidence=defaultdict(lambda:defaultdict(list))
    flips=defaultdict(lambda:defaultdict(Counter))
    costs=defaultdict(lambda:defaultdict(Counter))
    maximum=0.
    for month,hours in sorted(intended.items()):
        start=datetime.strptime(month,"%Y-%m").replace(tzinfo=ZONE)
        issue=start.astimezone(timezone.utc).isoformat()
        m=start.year*12+start.month-1
        expected={"prompt":m-1,"delayed":m-2,"frozen_delayed":2022*12+10,"frozen_prompt":2022*12+11}
        info=primary["months"][month]
        assert issue==info["simulated_issue_utc"]
        histories={}
        for a,k in expected.items():
            counts=Counter()
            for old,data in monthly_counts.items():
                if old<=k: counts.update(data)
            histories[a]=counts
            month_name=f"{k//12:04d}-{k%12+1:02d}"
            ref=info["history"][a]
            assert ref["through"]==month_name and counts.total()==ref["valid"]
            assert sum(v for (c,y),v in counts.items() if y)==ref["positives"]
            packed=b"".join(struct.pack(">II",counts[(hour,day),0]+counts[(hour,day),1],counts[(hour,day),1])
                            for hour in range(24) for day in range(3))
            assert hashlib.sha256(packed).hexdigest()==ref["state_sha256"]
        h=hashlib.sha256()
        for stamp,cell,y in hours:
            row=next(reader)
            assert row["simulated_issue_utc"]==issue and row["target_local"]==stamp.isoformat()
            assert row["settled_y"]==("" if y is None else str(y))
            pp={}
            for a,count in histories.items():
                positives,negatives=count[cell,1],count[cell,0]
                total=positives+negatives
                pp[a]=(2*positives+1)/(2*total+2)
                assert pp[a]==float(row[a])
                if y is None: continue
                loss=math.log(2*total+2)-math.log(2*(positives if y else negatives)+1)
                for key in (month,month[:4],"all"):
                    score_evidence[key][a].append(loss)
                    c=costs[key][a]
                    c["alerts"]+=pp[a]>=.5
                    c["misses"]+=pp[a]<.5 and y==1
                    c["false_alarms"]+=pp[a]>=.5 and y==0
                    c["exact_half"]+=pp[a]==.5
            h.update(stamp.isoformat().encode()+b"\0"+struct.pack(">4d",*(pp[a] for a in ARMS)))
            for key in (month,month[:4],"all"):
                labels[key,"intended"]+=1
                labels[key,"scored"]+=y is not None
                labels[key,"positive"]+=y==1
            if y is None: continue
            for a,b in PAIRS:
                relative=(pp[a]>=.5)-(pp[b]>=.5)
                name=a+"_minus_"+b
                for key in (month,month[:4],"all"):
                    c=flips[key][name]
                    c["changed_probabilities"]+=pp[a]!=pp[b]
                    if relative: c[("on_y" if relative>0 else "off_y")+str(y)]+=1
        assert h.hexdigest()==info["issued_forecast_sha256"]
    assert next(reader,None) is None
    for key,cells in score_evidence.items():
        group = primary["all"] if key=="all" else primary["years"][key] if len(key)==4 else primary["months"][key]
        assert group["scored"]==labels[key,"scored"] and group["positives"]==labels[key,"positive"]
        assert group["intended"]==labels[key,"intended"] and group["intended"]-group["scored"]==group["missing_or_invalid_settlement"]
        for a,array in cells.items():
            summary=group["scenarios"][a]
            maximum=max(maximum,abs(math.fsum(array)-summary["loss_nats"]))
            assert all(summary[j]==v for j,v in costs[key][a].items())
            assert summary["unit_cost_errors"]==costs[key][a]["false_alarms"]+costs[key][a]["misses"]
        for a,b in PAIRS:
            name=a+"_minus_"+b
            ref=group["comparisons"][name]
            delta=math.fsum(x-y for x,y in zip(cells[a],cells[b],strict=True))
            maximum=max(maximum,abs(delta-ref["paired_nats"]))
            assert all(ref[j]==flips[key][name][j] for j in ("on_y0","on_y1","off_y0","off_y1","changed_probabilities"))
    assert maximum<1e-8
    return {"status":"passed","method":"Independent raw-source physical UTC calendar, calendar-month grouping, integer numerator/denominator estimates, action switches and losses, including issued but unavailable settlements.",
            "source_raw_sha256":fingerprints,"issued_ledger_sha256":primary["issued_ledger_sha256"],
            "panels_verified":len(intended),"intended_hours":labels["all","intended"],"settled_hours":labels["all","scored"],
            "issued_probabilities_checked":4*labels["all","intended"],"maximum_loss_discrepancy_nats":maximum,
            "annual_monthly_overall_pairs_checked":6*len(score_evidence),
            "verify_code_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


if __name__=="__main__":
    print(json.dumps(verify(),indent=2))
