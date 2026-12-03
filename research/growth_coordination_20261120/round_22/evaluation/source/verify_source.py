"""Independent physical UTC + native token reconstruction of the permanent-outage release tape and untouched assessment."""
from collections import Counter,defaultdict
from contextlib import ExitStack
import csv
from datetime import datetime,timedelta,timezone
from decimal import Decimal,InvalidOperation
import gzip
import hashlib
import io
import json
from pathlib import Path
from zoneinfo import ZoneInfo

HERE=Path(__file__).resolve().parent
FIELDS=("date","chief_sealth_trl_north_of_thistle_total","ped_north","ped_south","bike_north","bike_south")
DIRS=("north","south");SCENARIOS=("permanent",);HOUR=timedelta(hours=1)
START=datetime(2014,1,1);CUT=datetime(2017,1,1);END=datetime(2021,1,1)


def sha(b):return hashlib.sha256(b).hexdigest()


def direct(x):
    try:v=Decimal(x)
    except InvalidOperation:return None
    return int(v) if v.is_finite() and v>=0 and v==v.to_integral_value() else None


def source():
    r=json.loads((HERE/"source_receipt.json").read_bytes())
    if r["status"]=="unavailable":return None,None
    z=(HERE/r["preserved_file"]).read_bytes();body=gzip.decompress(z)
    assert sha(z)==r["gzip_sha256"] and sha(body)==r["raw_response_sha256"] and len(body)==r["raw_response_bytes"]
    table=csv.DictReader(io.StringIO(body.decode("utf-8-sig"),newline=""));assert tuple(table.fieldnames)==FIELDS
    groups=defaultdict(list);n=0;tokens=set()
    for row in table:
        assert None not in row and None not in row.values()
        n+=1;text=row["date"];t=datetime.fromisoformat(text);assert t.tzinfo is None and START<=t<END
        w=t.replace(minute=0,second=0,microsecond=0);tokens.add(text)
        supported=w==t and not int(text.partition(".")[2] or "0")
        groups[w].append((supported,tuple(row[k] for k in FIELDS[1:])))
    assert n==r["source_records"]<100000
    ok=[v for v in groups.values() if all(x[0] for x in v)]
    return groups,dict(raw_rows=n,distinct_timestamp_tokens=len(tokens),distinct_wall_hours=len(groups),unsupported_wall_hours=len(groups)-len(ok),
        repeated_wall_hours=sum(len(v)>1 for v in ok),exact_duplicate_rows=sum(len(v)-len(set(v)) for v in ok),
        conflicting_wall_hours=sum(len(set(v))>1 for v in ok))


def at(groups,w):
    if groups is None:return [None]*2,["source_unavailable"]*2,None
    g=groups.get(w);why=None
    if not g:why="absent"
    elif not all(x[0] for x in g):why="unsupported_resolution"
    elif len(set(g))!=1:why="conflict"
    if why:return [None]*2,[why]*2,None
    values=list(map(direct,g[0][1]))
    if None not in values:
        if values[0]!=sum(values[1:]):return [None]*2,["combined_mismatch"]*2,"complete_five_mismatch"
        quality="complete_five_agree"
    else:quality="incomplete_five"
    nums=values[1:3];return nums,["invalid_pedestrian_direction" if x is None else "accepted" for x in nums],quality


def pattern(w,e):
    if w is None:return "neither" if e is None else "south_only"
    return "north_only" if e is None else "both"


def verify():
    cov=json.loads((HERE/"coverage.json").read_bytes());groups,info=source();assert info==cov["source_transport"]
    for name,v in cov["files"].items():
        data=(HERE/name).read_bytes();plain=gzip.decompress(data) if name.endswith(".gz") else data
        assert sha(data)==v["sha256"] and sha(plain)==v["decoded_sha256"] and len(data)==v["bytes"]
    instants=defaultdict(list);u=datetime(2014,1,1,8,tzinfo=timezone.utc);limit=datetime(2021,1,1,8,tzinfo=timezone.utc)
    zone=ZoneInfo("America/Los_Angeles")
    while u<limit:
        t=u.astimezone(zone);instants[t.replace(tzinfo=None)].append((u,t.isoformat()));u+=HOUR
    stats=defaultdict(Counter);masks={};seen_days=set();runpoints=defaultdict(list);hours=Counter()
    with (HERE/"day_mask.csv").open() as f:
        rd=csv.DictReader(f);assert rd.fieldnames==["date","sha256","first_byte","north_held_out"]
        for row in rd:
            ds=row["date"];digest=hashlib.sha256(("R22-north-audit|"+ds).encode("ascii")).hexdigest()
            k=int(digest[0:2],16);bit=int(k in range(64))
            assert (digest,k,bit)==(row["sha256"],int(row["first_byte"]),int(row["north_held_out"])) and ds not in masks;masks[ds]=bool(bit)
    assert sum(masks.values())==cov["north_holdout_days"] and len(masks)==1461
    with ExitStack() as stack:
        def reader(name):return csv.DictReader(stack.enter_context(gzip.open(HERE/name,"rt",newline="")))
        assess=reader("assessment.csv.gz");fb={s:reader(f"feedback_{s}.csv.gz") for s in SCENARIOS}
        assert assess.fieldnames==["timestamp","north","south","north_reason","south_reason","north_count","south_count"]
        assert all(f.fieldnames==["timestamp","north","south"] for f in fb.values())
        wall=START
        while wall<END:
            mo=wall.strftime("%Y-%m");phase="target" if wall>=CUT else "warm"
            ds=(stats[mo],stats[mo[:4]],stats[phase]);local=instants[wall];counts=Counter(wall_hours=1)
            if len(local)!=1:counts["nonexistent" if not local else "ambiguous"]+=1
            else:
                utc,ts=local[0];counts["intended"]=1;hours[phase]+=1
                nums,why,quality=at(groups,wall);y=[None if x is None else int(x>=25) for x in nums];north,south=y
                def tokens(vals):return tuple("" if v is None else str(v) for v in vals)
                assert tuple(next(assess).values())==tokens([ts,*y,*why,*nums]),ts
                if phase=="target":seen_days.add(ts[:10])
                audit=phase=="target" and masks[ts[:10]]
                counts["source_"+pattern(*y)]=1
                if quality:counts[quality]=1
                if None not in y:counts["source_state_"+str(north)+str(south)]=1
                if audit:
                    counts["north_audit_slots"]=1
                    if north is not None:counts["north_audit_"+("positive" if north else "negative")]=1;counts["north_audit_recorded_zero"]+=nums[0]==0
                for side,n,d,k in zip(DIRS,nums,y,why):
                    counts[side+"_reason_"+k]=1
                    for key,ok in (("native_known",d is not None),("native_busy",d==1),("recorded_zero",n==0)):
                        if ok:counts[side+"_"+key]+=1
                    for stat,on in (("native_missing",d is None),("recorded_zero",n==0)):
                        if on:runpoints[phase,side,stat].append((utc,ts))
                for sc in SCENARIOS:
                    shown=[None if audit else north,south if phase=="warm" else None]
                    assert tuple(next(fb[sc]).values())==tokens([ts,*shown])
                    counts[sc+"_"+pattern(*shown)]=1
                    if None not in shown and shown[0]!=shown[1]:counts[sc+"_discordant"]=1
                    for side,n,l,a in zip(DIRS,nums,shown,y):
                        if l is None and a is not None:counts[sc+"_"+side+"_withheld_known"]=1
                        if l is not None and n==0:counts[sc+"_"+side+"_visible_zero"]=1
            for dest in ds:dest.update(counts)
            wall+=HOUR
        assert next(assess,None) is None and all(next(f,None) is None for f in fb.values())
    assert set(masks)==seen_days and hours=={"warm":26298,"target":35056}
    assert set(stats)==set(cov["periods"])
    for k,x in stats.items():assert Counter(x)==Counter(cov["periods"][k]),k
    runs=[]
    for (phase,d,k),points in runpoints.items():
        chunks=[]
        for utc,ts in points:
            if not chunks or utc-chunks[-1][-1][0]!=HOUR:chunks.append([])
            chunks[-1].append((utc,ts))
        for run in chunks:runs.append(dict(phase=phase,direction=d,status=k,start=run[0][1],end=run[-1][1],hours=len(run)))
    runs.sort(key=lambda r:(r["start"],r["direction"],r["status"]))
    with gzip.open(HERE/"direction_runs.csv.gz","rt") as f:assert runs==[dict(r,hours=int(r["hours"])) for r in csv.DictReader(f)]
    for phase,v in cov["longest_runs"].items():
        for d,x in v.items():
            for k,longest in x.items():assert longest==max((r for r in runs if (r["phase"],r["direction"],r["status"])==(phase,d,k)),key=lambda r:r["hours"],default=None)
    return dict(status="passed",method="Independent decimal original-byte parser, physical UTC to local grid, each intended measurement, release-only tape and date digest, each class and source reason, and every maximal run reconciled.",
                intended_hours=hours,total_hours=sum(hours.values()),target_dates=len(masks),audit_dates=sum(masks.values()),maximal_runs=len(runs),
                coverage_sha256=sha((HERE/"coverage.json").read_bytes()),source_receipt_sha256=sha((HERE/"source_receipt.json").read_bytes()),
                verifier_sha256=sha(Path(__file__).read_bytes()),files=cov["files"])


if __name__=="__main__":print(json.dumps(verify(),indent=2))
