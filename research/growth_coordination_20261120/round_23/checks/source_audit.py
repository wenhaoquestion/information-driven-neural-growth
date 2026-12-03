"""Rebuild R23 field assessment and feedback membership from two original CSV bodies, then compare."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
from urllib.parse import parse_qsl, urlparse
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent/"evaluation/source"
OLD = HERE.parents[1]/"round_17/evaluation/source"
ZONE = ZoneInfo("America/Los_Angeles")
SITES = {
    "fremont": ("65db-xm6k", 2013, ("date","fremont_bridge","fremont_bridge_sb","fremont_bridge_nb"),
                SOURCE/"fremont/fremont_2013_2016.csv.gz"),
    "thomas": ("t8i6-tipf", 2022, ("time","thomas_st_overpass","pedestrian_northbound","pedestrian_southbound",
                                    "bicyclist_northbound","bicyclist_southbound"), OLD/"thomas_st_2022_2025.csv.gz"),
}
FIXED = {"fremont":("65b98bd61d33ebf27f32b3abb73ef32643bb6b64a93c6342c3fff048c40961f7","aac7fbb4815b326de2c39b713d9fcba8abd602d1cbaf30c69da2ad0e8f22a2d4"),
         "thomas":("a9d9f944afbf92c090c4df1b85193ccc92784f6c9cf8dbff7b8e4e7534433c49","b6fa9961e3675053d34b85767cedb2367934ba6350ed6438dd4c5cd49faef739")}
HOUR=timedelta(hours=1)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def number(s):
    try:
        v=Decimal(s.strip())
    except InvalidOperation:
        return None
    return int(v) if v.is_finite() and v>=0 and v==v.to_integral_value() else None


def decide(records, mixed):
    if mixed:
        return (None,None), ("off_hour",)*2
    if not records:
        return (None,None), ("absent",)*2
    if len(records)!=1:
        return (None,None), ("conflicting",)*2
    vals=tuple(map(number,next(iter(records))))
    if None not in vals and vals[0]!=sum(vals[1:]):
        return (None,None), ("sum_mismatch",)*2
    a,b=vals[1:3]
    return (a,b), tuple("invalid_direct" if x is None else "known" for x in (a,b))


def target(x):
    return "" if x is None else str(int(x>=25))


def mark(res, d):
    h=hashlib.sha256(("R23-A|"+res+"|"+d).encode()).digest()
    return h[0]<64


def month_stats(site):
    res,year,headers,path=SITES[site]
    report=json.loads((SOURCE/site/"source_receipt.json").read_bytes())
    raw_gz=path.read_bytes()
    raw=gzip.decompress(raw_gz)
    assert (digest(raw_gz),digest(raw))==FIXED[site]==(report["gzip_sha256"],report["raw_response_sha256"])
    assert (len(raw_gz),len(raw))==(report["gzip_bytes"],report["raw_response_bytes"])
    receipt=report if site=="fremont" else json.loads((OLD/"source_receipt.json").read_bytes())
    u=urlparse(receipt.get("query_url",report["query_url"]))
    assert u.path==f"/resource/{res}.csv"
    assert parse_qsl(u.query)==[("$select",",".join(headers)),
         ("$where",f"{headers[0]} >= '{year}-01-01T00:00:00' AND {headers[0]} < '{year+4}-01-01T00:00:00'"),
         ("$order",headers[0]),("$limit","100000")]
    if site=="thomas":
        assert report["retrieval_this_round"] is False
    reader=csv.reader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    assert tuple(next(reader))==headers
    groups=defaultdict(Counter); mixed=set()
    start=datetime(year,1,1); end=datetime(year+4,1,1)
    raw_counts=Counter()
    blanks=Counter()
    for stamp,*tokens in reader:
        assert len(tokens)==len(headers)-1
        dt=datetime.fromisoformat(stamp)
        assert dt.tzinfo is None and start<=dt<end
        hour=dt.replace(minute=0,second=0,microsecond=0)
        # datetime truncates fractional seconds beyond six digits.
        fraction=re.search(r'[.,](\d+)$',stamp)
        if dt!=hour or (fraction and any(ch!="0" for ch in fraction[1])):
            mixed.add(hour)
        raw_counts["rows"]+=1
        raw_counts["rows_with_any_blank_numeric"]+=any(not x.strip() for x in tokens)
        raw_counts["rows_with_all_blank_numeric"]+=all(not x.strip() for x in tokens)
        for f,x in zip(headers[1:],tokens,strict=True):
            blanks[f]+=not x.strip()
        groups[hour][tuple(tokens)]+=1
    assert raw_counts["rows"]==report["source_records"]<100000
    raw_counts["distinct_wall_hours"]=len(groups)
    raw_counts["off_hour_wall_hours"]=len(mixed)
    raw_counts["repeated_wall_hours"]=sum(v.total()>1 for v in groups.values())
    raw_counts["conflicting_wall_hours"]=sum(len(v)>1 for v in groups.values())
    raw_counts["identical_extra_rows"]=sum(v.total()-len(v) for v in groups.values())
    by_month=defaultdict(Counter); by_phase=defaultdict(Counter); raw_clock=Counter()
    rows=[];dates={}
    wall=start
    while wall<end:
        mon=wall.strftime("%Y-%m")
        phase="scored" if wall.year>=year+2 else "warm"
        day=wall.date().isoformat()
        if phase=="scored":
            dates[day]=mark(res,day)
        # For a repeated or skipped wall hour fold=0/1 have different UTC offsets.
        fold0=wall.replace(tzinfo=ZONE,fold=0)
        fold1=wall.replace(tzinfo=ZONE,fold=1)
        if fold0.utcoffset()!=fold1.utcoffset():
            kind="ambiguous" if fold0.utcoffset()>fold1.utcoffset() else "nonexistent"
            raw_clock[kind+"_wall_hours"]+=1
            raw_clock[kind+"_raw_rows"]+=groups.get(wall,Counter()).total()
            wall+=HOUR
            continue
        vals,why=decide(groups.get(wall),wall in mixed)
        slots=Counter(intended=1)
        held=bool(phase=="scored" and dates[day])
        slots["audit_slots"]+=held
        seen=[v is not None for v in vals]
        slots[("neither","B_only","A_only","both")[2*seen[0]+seen[1]]]+=1
        for role,x,reason in zip(("A","B"),vals,why,strict=True):
            slots[role+"_reason_"+reason]+=1
            if x is not None:
                cls="busy" if x>=25 else "quiet"
                slots[role+"_"+cls]+=1
                slots[role+"_recorded_zero"]+=x==0
                if held and role=="A":
                    slots["audit_"+cls]+=1
                    slots["audit_recorded_zero"]+=x==0
            elif held and role=="A":
                slots["audit_unavailable"]+=1
        a,b=(target(v) for v in vals)
        feedback=(a,b) if phase=="warm" else ("" if held else a,"")
        slots["A_feedback_known"]+=feedback[0]!=""
        slots["B_feedback_known"]+=feedback[1]!=""
        by_month[mon].update(slots);by_phase[phase].update(slots)
        rows.append((fold0.isoformat(),a,b,*("" if x is None else str(x) for x in vals),*feedback,*why))
        wall+=HOUR
    assert [by_phase[p]["intended"] for p in ("warm","scored")]==[17516,17540]
    assert len(dates)==731 and len(rows)==35056
    assert len(by_month)==48
    for counts in (*by_month.values(),*by_phase.values()):
        for k in ("audit_slots","audit_busy","audit_quiet","audit_unavailable","audit_recorded_zero",
                  "A_feedback_known","B_feedback_known","both","A_only","B_only","neither"):
            counts.setdefault(k,0)
        assert sum(counts[k] for k in ("audit_busy","audit_quiet","audit_unavailable"))==counts["audit_slots"]
    audit_days=sum(dates.values())
    return dict(resource=res,dates=dates,arows=rows,raw=dict(raw_counts),numeric_blank_fields=dict(blanks),
                clock_exclusions=dict(raw_clock),month=by_month,phase=by_phase,audit_days=audit_days)


def verify_outputs(site,own):
    p=SOURCE/site
    hdr=SITES[site][2]
    keys=("timestamp",hdr[2],hdr[3])
    with gzip.open(p/"assessment.csv.gz","rt",newline="") as af,gzip.open(p/"feedback.csv.gz","rt",newline="") as ff:
        assess=csv.DictReader(af);fb=csv.DictReader(ff)
        assert assess.fieldnames==[*keys,"A_reason","B_reason","A_count","B_count"] and fb.fieldnames==list(keys)
        for row,a,f in zip(own["arows"],assess,fb,strict=True):
            assert tuple(a[k] for k in (*keys,"A_count","B_count"))==row[:5]
            assert tuple(f[k] for k in keys)==(row[0],*row[5:7])
            reason_map={"known":"accepted", "invalid_direct":"invalid_channel" if site=="fremont" else "invalid_pedestrian_direction"}
            for own_reason,published in zip(row[7:],(a["A_reason"],a["B_reason"]),strict=True):
                assert reason_map[own_reason]==published
    with (p/"day_mask.csv").open() as f:
        all_days=list(csv.DictReader(f))
    assert len(all_days)==len(own["dates"]) and len({r["date"] for r in all_days})==len(all_days)
    for r in all_days:
        h=hashlib.sha256(f'R23-A|{own["resource"]}|{r["date"]}'.encode()).digest()
        assert h.hex()==r["sha256"] and h[0]==int(r["first_byte"])
        assert own["dates"][r["date"]]==bool(int(r["A_held_out"]))
    return {n:digest((p/n).read_bytes()) for n in ("source_receipt.json","assessment.csv.gz","feedback.csv.gz","day_mask.csv")}


def fixture():
    # One direct measurement survives a missing partner, while any complete sum mismatch rejects both.
    assert decide({("","25","")},False)[0]==(25,None)
    assert decide({("30","25","6")},False)[0]==(None,None)
    assert decide({("30","25","5")},False)[0]==(25,5)
    assert decide({("33","25","5","1","2")},False)[0]==(25,5)
    assert decide({("33","25","5","1","1")},False)[0]==(None,None)
    assert decide({("33","25","5","1","")},False)[0]==(25,5)
    assert decide({("7","2","5"),("7","02","5")},False)[0]==(None,None)
    assert decide({("7","2","5")},True)[0]==(None,None)
    assert all(number(v) is None for v in ("NaN","Inf","-1",".25",""))
    return "passed"


def main():
    out={}
    for name in SITES:
        o=month_stats(name)
        published=verify_outputs(name,o)
        del o["arows"],o["dates"]
        o.update(raw_gzip_sha256=FIXED[name][0],raw_decoded_sha256=FIXED[name][1],published_sha256=published)
        out[name]=o
        print(name, "audit",o["audit_days"],dict(o["phase"]["scored"]), "raw",o["raw"],"clocks",o["clock_exclusions"])
    result=dict(fixture=fixture(),coverage="Native count >=25 is busy; audit positives/quiet/unavailable apply to A only. Each site's two clocks share the assessment grid.",sites=out)
    (HERE/"source_audit.json").write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
