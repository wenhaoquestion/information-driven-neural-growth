"""Independent three-edition UTC-clock, count, lag and feature audit for Seattle."""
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


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
R9=ROOT/"round_09/evaluation/new_source"
R10=ROOT/"round_10/evaluation/source"
ZONE=ZoneInfo("America/Los_Angeles")
HOUR=timedelta(hours=1)
LIMITS=(25,50,100,150,200,300,450)
EDITS=((2017,2021,R9),(2021,2023,R10),(2023,2025,HERE))
HEADERS=("date","fremont_bridge","fremont_bridge_nb","fremont_bridge_sb")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def integer(s):
    try:
        value=Decimal(s)
        return int(value) if value.is_finite() and value>=0 and value==int(value) else None
    except (InvalidOperation,OverflowError,ValueError):
        return None


def census():
    """Return eligible physical instants and valid totals; intended clocks include missing settlements."""
    source=defaultdict(set)
    raw_sha={}
    for begin,end,directory in EDITS:
        rc=json.loads((directory/"source_receipt.json").read_bytes())
        data=gzip.decompress((directory/rc["preserved_file"]).read_bytes())
        assert sha(data)==rc["raw_response_sha256"]
        raw_sha[f"{begin}_{end-1}"]=sha(data)
        rows=csv.DictReader(io.StringIO(data.decode("utf-8-sig"),newline=""))
        assert tuple(rows.fieldnames)==HEADERS
        for row in rows:
            stamp=datetime.fromisoformat(row["date"])
            assert begin<=stamp.year<end and stamp.tzinfo is None and not (stamp.minute or stamp.second or stamp.microsecond)
            source[stamp].add(tuple(row[f] for f in HEADERS[1:]))
    physical=defaultdict(list)
    t=datetime(2017,1,1,tzinfo=ZONE).astimezone(timezone.utc)
    limit=datetime(2025,1,1,tzinfo=ZONE).astimezone(timezone.utc)
    while t<limit:
        local=t.astimezone(ZONE)
        physical[local.replace(tzinfo=None)].append((t,local))
        t+=HOUR
    valid={}
    intended=[]
    reasons=defaultdict(Counter)
    wall=datetime(2017,1,1)
    missing=[]
    while wall<datetime(2025,1,1):
        c=reasons["deployment" if wall.year>=2023 else "warm"]
        cells=physical[wall]
        entries=source.get(wall,set())
        c["wall_hours"]+=1
        c["source_distinct_wall_hours"]+=bool(entries)
        why=None
        if len(cells)!=1:
            why="ambiguous_hours" if cells else "nonexistent_hours"
            c[why.removesuffix("_hours")+"_with_source"]+=bool(entries)
        else:
            utc,local=cells[0]
            intended.append((utc,local))
            if not entries:
                why="missing_record"
            elif len(entries)!=1:
                why="conflicting_unique_hour"
            else:
                total,west,east=map(integer,next(iter(entries)))
                if total is None:
                    why="invalid_total"
                elif west is not None and east is not None and west+east!=total:
                    why="total_mismatch"
                else:
                    valid[utc]=total
                    c["missing_or_invalid_side_on_retained_hour"]+=west is None or east is None
            if why: missing.append((local.isoformat(),why))
        if why:c[why]+=1
        wall+=HOUR
    return intended,valid,reasons,raw_sha,missing


def audit():
    import continuation
    primary=json.loads((HERE/"coverage.json").read_bytes())
    raw_rows,sc=continuation.reconstruct()
    assert primary==sc
    official=iter(raw_rows)
    intended,valid,stats,raw_sha,missing=census()
    assert primary["source_raw_sha256"]==raw_sha
    by_year=defaultdict(Counter)
    all_digest=hashlib.sha256()
    phases={s:hashlib.sha256() for s in ("warm","deployment")}
    older={y:hashlib.sha256() for y in (2019,2021)}
    border={}
    for utc,local in intended:
        if utc not in valid: continue
        total=valid[utc]
        previous=valid.get(utc-HOUR)
        h,m,wd=local.hour,local.month,local.weekday()
        bits=tuple(map(int,[h>=i for i in range(1,24)]+[m>=i for i in range(2,13)]+[wd<5,wd==5,wd==6]
             +[previous is not None and previous>=i for i in LIMITS]+[previous is None]))
        b=8 if previous is None else sum(previous>=i for i in LIMITS)
        tags=((0,),(1,h),(2,m),(3,0 if wd<5 else wd-4),(4,b),(5,h,int(wd<5)),(6,h,b),(7,m,b))
        active=local.year>=2023
        phase="deployment" if active else "warm"
        y=int(total>=100)
        o=next(official)
        assert (o.stamp.isoformat(),o.count,o.previous,o.bits,o.tags,o.target,o.deployed)==(local.isoformat(),total,previous,bits,tags,y,active)
        for c in (stats[phase],by_year[local.year]):
            c["retained"]+=1;c["positive"]+=y;c["zero_count"]+=total==0;c["missing_lag"]+=previous is None
        frame=[local.isoformat(),total,previous,bits,tags,y]
        pack=lambda deploy:(json.dumps([*frame,int(deploy)],separators=(",",":"))+"\n").encode()
        all_digest.update(pack(active));phases[phase].update(pack(active))
        for year,digest in older.items():
            if local.year<year+2:digest.update(pack(local.year>=year))
        if (local.month,local.day,local.hour) in ((1,1,0),(12,31,23)):
            border[local.isoformat()]=dict(count=total,previous=previous)
    assert next(official,None) is None
    assert all_digest.hexdigest()==primary["sample_sha256"]
    assert all(phase.hexdigest()==primary[f"{key}_sample_sha256"] and stats[key]==Counter(primary["phases"][key])
               for key,phase in phases.items())
    for year,file in ((2019,R9),(2021,R10)):
        assert older[year].hexdigest()==json.loads((file/"coverage.json").read_bytes())["sample_sha256"]
    return {"status":"passed","method":"Independent physical UTC enumeration, three raw CSVs, public loader records with counts/lag/features/target/phase, two old-cut prefix hashes.",
            "source_raw_sha256":raw_sha,"sample_sha256":all_digest.hexdigest(),"coverage_sha256":sha((HERE/"coverage.json").read_bytes()),
            "source_audit_code_sha256":sha(Path(__file__).read_bytes()),"phase_sizes":{k:c["retained"] for k,c in stats.items()},
            "restored_old_cut_sha256":{str(k):v.hexdigest() for k,v in older.items()},
            "unsettled_calendar_hours":missing,"year_boundaries":border,"year_counts":dict(by_year)}


if __name__=="__main__":
    print(json.dumps(audit(),indent=2))
