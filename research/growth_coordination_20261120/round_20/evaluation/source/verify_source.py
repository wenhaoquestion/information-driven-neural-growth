"""Independently reconcile raw native tokens, physical UTC hours, learner-only releases and assessment."""
from collections import Counter, defaultdict
from contextlib import ExitStack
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
PRIOR=HERE.parents[2]/"round_19/evaluation/source"
FIELDS=("date","eilliott_bay_trail_in_myrtle_edwards_park_total","pedestrian_northbound","pedestrian_southbound","bicyclist_northbound","bicyclist_southbound")
DIRS=("north","south")
HOUR=timedelta(hours=1)


def sha(b):return hashlib.sha256(b).hexdigest()


def value(s):
    try:x=Decimal(s)
    except InvalidOperation:return None
    if x.is_finite() and x>=0 and x==x.to_integral_value():return int(x)
    return None


def original_rows(folder,begin,end):
    receipt=json.loads((folder/"source_receipt.json").read_bytes())
    if receipt["status"]=="unavailable":return None
    zipbytes=(folder/receipt["preserved_file"]).read_bytes();body=gzip.decompress(zipbytes)
    assert (sha(zipbytes),sha(body),len(body))==(receipt["gzip_sha256"],receipt["raw_response_sha256"],receipt["raw_response_bytes"])
    out=defaultdict(list)
    src=csv.DictReader(io.StringIO(body.decode("utf-8-sig"),newline=""));assert tuple(src.fieldnames)==FIELDS
    for row in src:
        assert None not in row and None not in row.values()
        raw=row["date"];d=datetime.fromisoformat(raw)
        assert d.tzinfo is None and begin<=d<end
        hour=d.replace(minute=0,second=0,microsecond=0)
        exact=not (d!=hour or int(raw.partition(".")[2] or "0")!=0)
        out[hour].append((exact,tuple(row[field] for field in FIELDS[1:])))
    assert sum(map(len,out.values()))==receipt["source_records"]
    return out


def native(grouped,wall):
    if grouped is None:return [None,None],["source_unavailable"]*2,None
    entries=grouped.get(wall)
    if not entries:return [None,None],["absent"]*2,None
    if not all(ok for ok,_ in entries):return [None,None],["unsupported_resolution"]*2,None
    choices={tokens for _,tokens in entries}
    if len(choices)>1:return [None,None],["conflict"]*2,None
    counts=[value(s) for s in choices.pop()]
    if all(v is not None for v in counts):
        if counts[0]!=sum(counts[1:]):return [None,None],["combined_mismatch"]*2,"complete_five_mismatch"
        quality="complete_five_agree"
    else:quality="incomplete_five_numeric"
    numbers=counts[1:3];return numbers,["accepted" if x is not None else "invalid_pedestrian_direction" for x in numbers],quality


def mark(n,s):
    if n is not None:return "both" if s is not None else "north_only"
    return "south_only" if s is not None else "neither"


def verify():
    start=datetime(2018,1,1);cut=datetime(2026,1,1);end=datetime(2026,9,1);local=ZoneInfo("America/Los_Angeles")
    warm=original_rows(PRIOR,start,cut);target=original_rows(HERE,cut,end)
    months=defaultdict(Counter);run_points=defaultdict(list);dayrows={}
    grouped=defaultdict(list);u=datetime(2018,1,1,8,tzinfo=timezone.utc)
    while u<datetime(2026,9,1,7,tzinfo=timezone.utc):
        localtime=u.astimezone(local);grouped[localtime.replace(tzinfo=None)].append(localtime);u+=HOUR
    cov=json.loads((HERE/"coverage.json").read_bytes())
    for name,x in cov["artifacts"].items():
        b=(HERE/name).read_bytes();plain=gzip.decompress(b) if name.endswith(".gz") else b
        assert sha(b)==x["sha256"] and sha(plain)==x["decoded_sha256"] and len(b)==x["bytes"]
    with (HERE/"day_mask.csv").open() as f:
        rows=csv.DictReader(f);assert rows.fieldnames==["date","sha256","first_byte","exposed"]
        for r in rows:
            d=r["date"];hexval=hashlib.sha256(f"R20-public-outage|{d}".encode("ascii")).hexdigest()
            i=int(hexval[:2],16);keep="south" if i>=160 else "north" if i>=64 else "both"
            assert d not in dayrows and (r["sha256"],int(r["first_byte"]),r["exposed"])==(hexval,i,keep)
            dayrows[d]=keep
    checked=Counter();observed_days=set();oldhash=hashlib.sha256()
    with ExitStack() as stack:
        def reader(name):
            return csv.DictReader(stack.enter_context(gzip.open(HERE/name,"rt",newline="")))
        assess=reader("assessment.csv.gz");natural=reader("feedback_natural.csv.gz");masked=reader("feedback_masked.csv.gz")
        assert assess.fieldnames==["timestamp","north","south","north_reason","south_reason","north_count","south_count"]
        assert natural.fieldnames==masked.fieldnames==["timestamp","north","south"]
        for wall,instants in sorted(grouped.items()):
            if len(instants)!=1:continue
            st=instants[0];ts=st.isoformat();phase="warm" if wall<cut else "target"
            numbers,reasons,quality=native(warm if phase=="warm" else target,wall)
            labels=[None if v is None else int(v>=25) for v in numbers]
            mask=dayrows[ts[:10]] if phase=="target" else "both"
            visible=[v if mask==d or mask=="both" else None for d,v in zip(DIRS,labels)]
            if phase=="target":observed_days.add(ts[:10])
            def encoded(vals):return tuple("" if v is None else str(v) for v in vals)
            assert tuple(next(assess).values())==encoded((ts,*labels,*reasons,*numbers))
            assert tuple(next(natural).values())==encoded((ts,*labels))
            assert tuple(next(masked).values())==encoded((ts,*visible))
            if phase=="warm":
                oldhash.update((json.dumps([ts,*labels,*reasons],separators=(",",":"))+"\n").encode())
            checked[phase]+=1
            for dst in (months[ts[:7]],months[phase]):
                dst.update(("intended","mask_exposes_"+mask,"natural_"+mark(*labels),"masked_"+mark(*visible)))
                if quality:dst[quality]+=1
                if None not in labels:dst["state_"+"".join(map(str,labels))]+=1
                for d,v,y,l,why in zip(DIRS,numbers,labels,visible,reasons):
                    dst[d+"_reason_"+why]+=1
                    for k,on in (("native_known",y is not None),("native_busy",y==1),("native_zero_count",v==0),
                                  ("visible_zero_count",v==0 and l is not None),("masked_known",l is not None),
                                  ("masked_busy",l==1),("withheld_known",y is not None and l is None)):
                        if on:dst[d+"_"+k]+=1
            if phase=="target":
                for d,v,y,l in zip(DIRS,numbers,labels,visible):
                    for key,ok in (("native_missing",y is None),("native_zero_count",v==0),("withheld_known",y is not None and l is None)):
                        if ok:run_points[d,key].append((st.astimezone(timezone.utc),ts))
        assert next(assess,None) is next(natural,None) is next(masked,None) is None
    assert oldhash.hexdigest()==json.loads((PRIOR/"source_verification.json").read_bytes())["reasons_sha256"]==cov["warm_reasons_sha256"]
    assert checked=={"warm":70112,"target":5831} and len(dayrows)==243 and observed_days==set(dayrows)
    assert len(months)==106 and set(months)==set(cov["periods"])
    for k,stats in months.items():assert stats==Counter(cov["periods"][k]),k
    assert Counter(dayrows.values())==Counter(cov["target_mask_days"])
    runs=[]
    for (direction,status),points in run_points.items():
        chunks=[]
        for t,ts in points:
            if not chunks or t-chunks[-1][-1][0]!=HOUR:chunks.append([])
            chunks[-1].append((t,ts))
        for chunk in chunks:runs.append(dict(direction=direction,status=status,start=chunk[0][1],end=chunk[-1][1],hours=len(chunk)))
    runs.sort(key=lambda r:(r["start"],r["direction"],r["status"]))
    with gzip.open(HERE/"direction_runs.csv.gz","rt",newline="") as f:assert runs==[dict(r,hours=int(r["hours"])) for r in csv.DictReader(f)]
    assert all(cov["longest_target_runs"][d][k]==max((r for r in runs if (r["direction"],r["status"])==(d,k)),key=lambda r:r["hours"],default=None)
               for d in DIRS for k in ("native_missing","native_zero_count","withheld_known"))
    return dict(status="passed",method="Second original CSV/Decimal parser, UTC-to-Seattle cardinality, exhaustive assessment and both learner paths, independent day-mask, source-level count/zero/availability and physically continuous run checks.",
             checked_hours=checked,total_hours=sum(checked.values()),checked_target_days=len(dayrows),checked_target_runs=len(runs),
             warm_prior_reciprocal_reasons_sha256=oldhash.hexdigest(),coverage_sha256=sha((HERE/"coverage.json").read_bytes()),
             assessed_tables=cov["artifacts"],verifier_sha256=sha(Path(__file__).read_bytes()))


if __name__=="__main__":print(json.dumps(verify(),indent=2))
