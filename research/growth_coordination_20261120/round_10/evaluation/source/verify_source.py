"""Check both Seattle byte editions using a physical UTC clock and independent feature construction."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import io
import json
from pathlib import Path
from zoneinfo import ZoneInfo

import continuation


HERE = Path(__file__).resolve().parent
PAST = HERE.parents[2] / "round_09/evaluation/new_source"
PST = ZoneInfo("America/Los_Angeles")
HOUR = timedelta(hours=1)
COUNTS = (25,50,100,150,200,300,450)
COLUMNS = ("date","fremont_bridge","fremont_bridge_nb","fremont_bridge_sb")
BEGIN, CUT, END = (datetime(i,1,1) for i in (2017,2021,2023))


def integer(text):
    try:
        v=Decimal(text)
        return int(v) if v.is_finite() and v>=0 and v==int(v) else None
    except (InvalidOperation,ValueError,OverflowError):
        return None


def fields(rawfile, lo, hi, sha):
    raw=gzip.decompress(rawfile.read_bytes())
    assert hashlib.sha256(raw).hexdigest()==sha
    records=defaultdict(set)
    count=0
    for r in csv.reader(io.StringIO(raw.decode("utf-8-sig"),newline="")):
        if count==0:
            assert tuple(r)==COLUMNS
        else:
            assert len(r)==4
            wall=datetime.fromisoformat(r[0])
            assert wall.tzinfo is None and lo<=wall<hi and wall==wall.replace(minute=0,second=0,microsecond=0)
            records[wall].add(tuple(r[1:]))
        count+=1
    return records,count-1


def decoded(stamp, previous):
    h,m,wd=stamp.hour,stamp.month,stamp.weekday()
    bits=tuple(map(int, [h>=v for v in range(1,24)]+[m>=v for v in range(2,13)]
                   +[wd<5,wd==5,wd==6]+[previous is not None and previous>=v for v in COUNTS]
                   +[previous is None]))
    bucket=8 if previous is None else sum(previous>=v for v in COUNTS)
    day=0 if wd<5 else wd-4
    return bits,((0,),(1,h),(2,m),(3,day),(4,bucket),(5,h,int(wd<5)),(6,h,bucket),(7,m,bucket))


def audit():
    coverage=json.loads((HERE/"coverage.json").read_bytes())
    raw_sha=coverage["source_raw_sha256"]
    old,old_n=fields(PAST/"fremont_2017_2020.csv.gz",BEGIN,CUT,raw_sha["warm"])
    new,new_n=fields(HERE/"fremont_2021_2022.csv.gz",CUT,END,raw_sha["deployment"])
    assert len(old.keys() & new.keys())==0
    records=old|new
    actual=iter(continuation.iter_stream())
    utc=BEGIN.replace(tzinfo=PST).astimezone(timezone.utc)
    limit=END.replace(tzinfo=PST).astimezone(timezone.utc)
    instants=[]
    clocks=Counter()
    while utc<limit:
        local=utc.astimezone(PST)
        wall=local.replace(tzinfo=None)
        clocks[wall]+=1
        instants.append((utc,local,wall))
        utc+=HOUR
    phase_counts={"warm":Counter(),"deployment":Counter()}
    old_checksums=hashlib.sha256()
    combined=hashlib.sha256()
    by_phase={k:hashlib.sha256() for k in phase_counts}
    valid={}
    wall=BEGIN
    while wall<END:
        c=phase_counts["deployment" if wall>=CUT else "warm"]
        c["wall_hours"]+=1
        c["source_distinct_wall_hours"]+=wall in records
        if clocks[wall]!=1:
            kind="ambiguous" if clocks[wall] else "nonexistent"
            c[kind+"_hours"]+=1
            c[kind+"_with_source"]+=wall in records
        elif not records.get(wall):
            c["missing_record"]+=1
        elif len(records[wall])!=1:
            c["conflicting_unique_hour"]+=1
        else:
            total,a,b=map(integer,next(iter(records[wall])))
            if total is None: c["invalid_total"]+=1
            elif a is not None and b is not None and a+b!=total: c["total_mismatch"]+=1
            else:
                valid[wall]=total
                c["missing_or_invalid_side_on_retained_hour"]+=a is None or b is None
        wall+=HOUR
    lookup={}
    by_year=defaultdict(Counter)
    for utc,local,wall in instants:
        if wall not in valid:
            continue
        count=valid[wall]
        lag=lookup.get(utc-HOUR)
        lookup[utc]=count
        y=int(count>=100)
        deploy=wall>=CUT
        bits,tags=decoded(local,lag)
        observed=next(actual)
        assert (observed[0].isoformat(),*observed[1:])==(local.isoformat(),bits,tags,y,deploy)
        phase="deployment" if deploy else "warm"
        for stat in (phase_counts[phase],by_year[local.year]):
            stat["retained"]+=1
            stat["zero_count"]+=count==0
            stat["missing_lag"]+=lag is None
            stat["positive"]+=y
        row=[local.isoformat(),count,lag,bits,tags,y,int(deploy)]
        encode=lambda item:(json.dumps(item,separators=(",",":"))+"\n").encode()
        combined.update(encode(row))
        by_phase[phase].update(encode(row))
        if not deploy:
            old_checksums.update(encode(row[:-1]+[int(local.year>=2019)]))
    assert next(actual,None) is None
    assert combined.hexdigest()==coverage["sample_sha256"]
    assert old_checksums.hexdigest()==json.loads((PAST/"coverage.json").read_bytes())["sample_sha256"]
    for phase,c in phase_counts.items():
        assert c==Counter(coverage["phases"][phase])
        assert by_phase[phase].hexdigest()==coverage[phase+"_sample_sha256"]
    assert (old_n,new_n)==tuple(coverage["source_records"][key]["source_records"] for key in ("warm","deployment"))
    return {"status":"passed","method":"Independent two-file parsing, physical UTC-hour enumeration, offset-aware joined lag, feature/tag reconstruction, target/phase assignment and per-row equality with the public loader.",
            "warm_rows":phase_counts["warm"]["retained"],"deployment_rows":phase_counts["deployment"]["retained"],
            "by_year":dict(by_year),"sample_sha256":combined.hexdigest(),
            "warm_original_cut_sample_sha256":old_checksums.hexdigest(),
            "script_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "coverage_sha256":hashlib.sha256((HERE/"coverage.json").read_bytes()).hexdigest()}


if __name__=="__main__":
    print(json.dumps(audit(),indent=2))
