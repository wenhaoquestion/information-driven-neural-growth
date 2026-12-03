"""Verify monthly panels from raw city CSV and independent UTC calendar enumeration."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import struct
from zoneinfo import ZoneInfo

HERE=Path(__file__).resolve().parent
SRC=HERE.parents[1]/"round_09/evaluation/new_source"


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def check():
    zone=ZoneInfo("America/Los_Angeles")
    edition=gzip.decompress((SRC/"fremont_2017_2020.csv.gz").read_bytes())
    assert sha(edition)==json.loads((SRC/"source_receipt.json").read_bytes())["raw_response_sha256"]
    physical=defaultdict(list)
    s=datetime(2017,1,1,tzinfo=zone).astimezone(timezone.utc)
    end=datetime(2021,1,1,tzinfo=zone).astimezone(timezone.utc)
    while s<end:
        hour=s.astimezone(zone)
        physical[hour.replace(tzinfo=None)].append(hour.isoformat())
        s+=timedelta(hours=1)
    raw=defaultdict(set)
    for r in csv.DictReader(io.StringIO(edition.decode("utf-8-sig"))):
        wall=datetime.fromisoformat(r["date"])
        assert 2017<=wall.year<=2020
        raw[wall].add(tuple(r[k] for k in ("fremont_bridge","fremont_bridge_nb","fremont_bridge_sb")))
    # This specific pinned edition contains a valid total and two integer sides at all unique wall hours.
    labels={}
    cells_by_month=defaultdict(Counter)
    for wall,local in physical.items():
        if len(local)!=1: continue
        assert len(raw[wall])==1
        total,side1,side2=map(int,next(iter(raw[wall])))
        assert total>=0 and min(side1,side2)>=0 and total==side1+side2
        d=wall.weekday()
        category=("weekday" if d<5 else "saturday" if d==5 else "sunday",wall.hour)
        y=int(total>=100)
        m=wall.year*12+wall.month-1
        labels[local[0]]=(m,category,y)
        cells_by_month[m][category,y]+=1
    pinned=json.loads((HERE/"calendar_lock.json").read_bytes())
    primary=json.loads((HERE/"calendar_results.json").read_bytes())
    assert sha((HERE/"calendar_protocol.md").read_bytes())==pinned["protocol_sha256"]==primary["protocol_sha256"]
    assert sha((HERE/"calendar_scenarios.py").read_bytes())==primary["model_scoring_code_sha256"]
    ledger=(HERE/"calendar_panels.csv.gz").read_bytes()
    assert sha(ledger)==primary["issued_ledger_sha256"]
    rows=list(csv.DictReader(io.StringIO(gzip.decompress(ledger).decode())))
    arms=tuple(primary["all"]["scenarios"])
    assert set(arms)=={"prompt","delayed","frozen_prompt","frozen_delayed"}
    assert [r["target_local"] for r in rows]==sorted(k for k in labels if k[:4] in {"2019","2020"})
    groups=defaultdict(list)
    for r in rows: groups[r["target_local"][:7]].append(r)
    nprob=0
    maximal_error=0.
    losses=defaultdict(list)
    flips=defaultdict(Counter)
    jan=2019*12
    for key in sorted(groups):
        sample=groups[key]
        m=labels[sample[0]["target_local"]][0]
        info=primary["months"][key]
        first=datetime.fromisoformat(key+"-01T00:00:00").replace(tzinfo=zone).astimezone(timezone.utc)
        assert info["simulated_issue_utc"]==first.isoformat()
        cutoff={"prompt":m-1,"delayed":m-2,"frozen_prompt":jan-1,"frozen_delayed":jan-2}
        histories={}
        for a in arms:
            pooled=Counter()
            for old,counts in cells_by_month.items():
                if old<=cutoff[a]: pooled.update(counts)
            histories[a]=pooled
            spec=info["history"][a]
            cy,cm=divmod(cutoff[a],12)
            assert spec["through"]==f"{cy:04d}-{cm+1:02d}"
            assert pooled.total()==spec["valid"] and sum(v for (c,y),v in pooled.items() if y)==spec["positives"]
        curve=hashlib.sha256()
        month_losses=defaultdict(list)
        for r in sample:
            assert r["simulated_issue_utc"]==first.isoformat()
            m2,cell,y=labels[r["target_local"]]
            assert m==m2 and int(r["settled_y"])==y
            p={}
            for a in arms:
                hist=histories[a]
                S,F=hist[cell,1],hist[cell,0]
                denominator=2*(S+F)+2
                p[a]=(2*S+1)/denominator
                assert float(r[a])==p[a]
                nprob+=1
                term=math.log(denominator)-math.log(2*(S if y else F)+1)
                losses[a].append(term)
                month_losses[a].append(term)
            curve.update(r["target_local"].encode()+b"\0"+struct.pack(">4d",*(p[a] for a in arms)))
            for k in primary["all"]["comparisons"]:
                left,right=k.split("_minus_")
                decision=int(p[left]>=.5)-int(p[right]>=.5)
                if decision: flips[k][("on_y" if decision>0 else "off_y")+str(y)]+=1
        assert curve.hexdigest()==info["issued_forecast_sha256"]
        for a,v in month_losses.items():
            maximal_error=max(maximal_error,abs(math.fsum(v)-info["scenarios"][a]["loss_nats"]))
    for a,v in losses.items():
        maximal_error=max(maximal_error,abs(math.fsum(v)-primary["all"]["scenarios"][a]["loss_nats"]))
    for k,c in flips.items():
        ref=primary["all"]["comparisons"][k]
        assert c.total()==ref["action_flips"] and all(c[a]==ref[a] for a in ("on_y0","on_y1","off_y0","off_y1"))
    assert nprob==17540*4 and maximal_error<1e-9
    return {"check_code_sha256":sha(Path(__file__).read_bytes()),"source_raw_sha256":sha(edition),
            "protocol_sha256":pinned["protocol_sha256"],"ledger_sha256":sha(ledger),
            "first_and_last_month":(min(groups),max(groups)),"monthly_issues_checked":len(groups),
            "raw_calendar_and_target_matches":len(rows),"per_hour_probabilities_reproduced_exactly":nprob,
            "monthly_panel_digests_reproduced":len(groups),"action_flip_contingencies_reproduced":len(flips),
            "maximum_absolute_monthly_or_total_nats_discrepancy":maximal_error}


if __name__=="__main__":
    report=check()
    (HERE/"calendar_verification.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
