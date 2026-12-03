"""Independent byte-level replay using exact decimal validation and an explicit UTC enumeration."""
import csv
import gzip
import hashlib
import io
import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from itertools import groupby
from pathlib import Path
from zoneinfo import ZoneInfo
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from issue_grid import HERE,ROOT as PROJECT,R23,R24,SITE
import importlib.util
o=importlib.util.spec_from_file_location("independent_R23",R23/"verify_source.py")
previous=importlib.util.module_from_spec(o);o.loader.exec_module(previous)

ZONE=ZoneInfo("America/Los_Angeles")
HOUR=timedelta(hours=1)
digest=lambda data: hashlib.sha256(data).hexdigest()


def decode(value):
    try:
        n=Decimal(value)
        if n.is_finite() and n>=0 and int(n)==n:return int(n)
    except (ValueError,InvalidOperation):
        pass
    return None


def resolve(site, rows):
    if rows is None:return [None,None],["source_unavailable"]*2,None
    if not rows:return [None,None],["absent"]*2,None
    if any(r[0] for r in rows):return [None,None],["unsupported_resolution"]*2,None
    tokens={r[1] for r in rows}
    if len(tokens)!=1:return [None,None],["conflict"]*2,None
    n=list(map(decode,tokens.pop()))
    complete=all(i is not None for i in n)
    if complete and n[0]!=sum(n[1:]):return [None,None],["combined_mismatch"]*2,"complete_mismatch"
    v=n[1:3]
    return v,[site.invalid if x is None else "accepted" for x in v],"complete_agree" if complete else "incomplete_numeric"


def check(site):
    folder=HERE/site.name
    rec=json.loads((folder/"source_receipt.json").read_text())
    root_sha=digest((HERE.parent/"protocol_lock.json").read_bytes())
    assert rec["evaluation_protocol_lock_sha256"]==root_sha
    assert rec["source_lock_sha256"]==digest((HERE/"source_lock.json").read_bytes())
    contract=json.loads((HERE/"source_lock.json").read_bytes())
    for k,v in contract["sha256"].items():assert digest((PROJECT/k).read_bytes())==v
    if site.name=="broadway":
        assert rec["query_url"] in (contract["primary_uri"],contract["fallback_uri"])
        headers=(folder/"http_headers.txt").read_bytes()
        assert digest(headers)==rec["response_header_sha256"]
        assert f" {rec['response_http']} ".encode() in headers and b"text/csv" in headers.lower()
    packed=(PROJECT/rec["archive"]).read_bytes();raw=gzip.decompress(packed)
    assert (len(packed),digest(packed),len(raw),digest(raw))==(rec["gzip_bytes"],rec["gzip_sha256"],rec["raw_response_bytes"],rec["raw_response_sha256"])
    reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    assert tuple(reader.fieldnames)==site.fields
    native=defaultdict(list); seen=set(); count=0
    for r in reader:
        token=r[site.fields[0]];time=datetime.fromisoformat(token)
        assert site.start<=time<site.end and time.tzinfo is None and set(r)==set(site.fields)
        k=(time.date(),time.hour)
        fract=token.partition(".")[2]
        off=bool(time.minute or time.second or time.microsecond or any(ch!="0" for ch in fract))
        native[k].append((off,tuple(r[k] for k in site.fields[1:])))
        seen.add(token);count+=1
    assert count==rec["source_records"]<100000
    utc=site.start.replace(tzinfo=ZONE).astimezone(timezone.utc)
    end=site.end.replace(tzinfo=ZONE).astimezone(timezone.utc)
    stamps=defaultdict(list)
    while utc<end:
        local=utc.astimezone(ZONE)
        stamps[local.date(),local.hour].append((utc,local.isoformat()))
        utc+=HOUR
    eligible=sorted((v[0][0],v[0][1],k) for k,v in stamps.items() if len(v)==1)
    assert len(eligible)==35056 and sum(len(v)>1 for v in stamps.values())==4
    cover=json.loads(gzip.decompress((folder/"coverage.json.gz").read_bytes()))
    mixed={k for k,x in native.items() if any(o for o,_ in x)}
    groups=[[v for _,v in x] for k,x in native.items() if k not in mixed]
    assert cover["transport"]==dict(raw_records=count,distinct_timestamp_tokens=len(seen),distinct_wall_hours=len(native),
               unsupported_wall_hours=len(mixed),native_repeated_wall_hours=sum(len(g)>1 for g in groups),
               exact_duplicate_native_rows=sum(len(g)-len(set(g)) for g in groups),conflicting_native_wall_hours=sum(len(set(g))>1 for g in groups))
    periods={k:defaultdict(Counter) for k in ("days","months","years","phases")}
    days={}; qualified=defaultdict(list); previous=hashlib.sha256(); nulls=0
    with (folder/"day_mask.csv").open() as inp:
        for r in csv.DictReader(inp):
            d=r["date"]
            assert d not in days
            hx=digest(("R25-A|"+site.resource+"|"+d).encode("utf-8"))
            b=int(hx[:2],16); days[d]=b<64
            assert (r["sha256"],r["first_byte"],r["A_held_out"])==(hx,str(b),str(int(days[d])))
    assert len(days)==cover["target_days"]==730 and sum(days.values())==cover["audit_days"]
    with gzip.open(folder/"assessment.csv.gz","rt") as af,gzip.open(folder/"feedback.csv.gz","rt") as ff:
        a=csv.DictReader(af);f=csv.DictReader(ff)
        head=["timestamp",*site.fields[2:4]]
        assert f.fieldnames==head and a.fieldnames==head+["A_reason","B_reason","A_count","B_count"]
        for (u,s,k),ar,fr in zip(eligible,a,f,strict=True):
            assert ar["timestamp"]==fr["timestamp"]==s
            values,reasons,check_type=resolve(site,native.get(k,[]))
            date=s[:10];phase="target" if k[0]>=site.cut.date() else "warm"
            assert (date in days)==(phase=="target")
            audit=days.get(date,False)
            bits=[None if n is None else int(n>=25) for n in values]
            valid=[n is not None for n in values]
            row=Counter(intended=1,audit_hours=int(audit))
            row[{(1,1):"both_valid",(1,0):"A_only",(0,1):"B_only",(0,0):"both_missing"}[tuple(valid)]]+=1
            if check_type:row[check_type]+=1
            if audit:
                row["audit_valid"]+=valid[0]
                row["audit_missing" if not valid[0] else ("audit_busy" if bits[0] else "audit_quiet")]+=1
            for j,(side,v,y,why) in enumerate(zip("AB",values,bits,reasons)):
                col=site.fields[j+2];given=valid[j] and (phase=="warm" or (side=="A" and not audit))
                assert ar[col]==("" if y is None else str(y)) and ar[side+"_reason"]==why
                assert ar[side+"_count"]==("" if v is None else str(v)) and fr[col]==(str(y) if given else "")
                if v is None:
                    row[side+"_missing"]+=1;row[side+"_reason_"+why]+=1
                else:
                    row[side+"_valid"]+=1;row[side+("_busy" if y else "_quiet")]+=1
                    row[side+"_zero"]+=v==0;row[side+"_exposed"]+=given
                    row[side+"_exposed_busy"]+= bool(y and given);row[side+"_withheld_valid"]+=not given
                if v is None or v==0:qualified[phase,col,"missing" if v is None else "observed_zero"].append((u,s))
            for kind,id in (("phases",phase),("years",s[:4]),("months",s[:7]),("days",date)):periods[kind][id].update(row)
    for kind,items in periods.items():
        assert set(items)==set(cover["periods"][kind])
        for key,c in items.items():assert c==Counter(cover["periods"][kind][key]),(kind,key)
    wanted=[]
    for (phase,field,kind),items in qualified.items():
        for _,group in groupby(enumerate(items),lambda item:item[1][0]-item[0]*HOUR):
            group=list(group);wanted.append((phase,field,kind,group[0][1][1],group[-1][1][1],len(group)))
    with gzip.open(folder/"direction_runs.csv.gz","rt") as run:
        actual=[(r["phase"],r["field"],r["status"],r["start"],r["end"],int(r["hours"])) for r in csv.DictReader(run)]
    assert sorted(wanted)==sorted(actual)
    return dict(site=site.name,raw_records=count,original_http=rec["response_http"],local_hour_rows_checked=len(eligible),
                directions_checked=len(eligible)*2,days_checked=len(periods["days"]),months_checked=len(periods["months"]),
                hashes_verified=len(days),full_zero_missing_runs_checked=len(wanted),
                raw_response_sha256=digest(raw),files_sha256={n:digest((folder/n).read_bytes()) for n in ("assessment.csv.gz","feedback.csv.gz","day_mask.csv","direction_runs.csv.gz","coverage.json.gz","source_receipt.json")})


def fremont():
    evidence=previous.check(previous.SITES["fremont"]);folder=HERE/"fremont";src=R23/"fremont"
    for name in ("feedback.csv.gz","assessment.csv.gz","day_mask.csv","direction_runs.csv.gz","coverage.json.gz"):
        assert digest((folder/name).read_bytes())==evidence["files_sha256"][name]
    rec=json.loads((folder/"source_receipt.json").read_bytes());assert not rec["new_http_request"]
    assert digest((PROJECT/rec["original_source_receipt"]).read_bytes())==rec["original_source_receipt_sha256"]
    assert rec["r25_source_lock_sha256"]==digest((HERE/"source_lock.json").read_bytes()) and rec["r25_evaluation_protocol_lock_sha256"]==digest((HERE.parent/"protocol_lock.json").read_bytes())
    assert all(digest((PROJECT/f).read_bytes())==rec["original_input_hashes"][c] for c,f in rec["original_learner_inputs"].items())
    evidence["r25_retained_fremont_source_sha256"]=digest((folder/"source_receipt.json").read_bytes())
    return evidence

if __name__=="__main__":
    print(json.dumps(dict(broadway=check(SITE),fremont=fremont()),indent=2,sort_keys=True))
