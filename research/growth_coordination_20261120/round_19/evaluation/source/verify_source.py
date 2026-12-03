"""Rebuild Elliott Bay pair labels from source bytes on an independently enumerated UTC timeline."""
from collections import Counter,defaultdict
import csv
from datetime import datetime,timedelta,timezone
from decimal import Decimal,InvalidOperation
import gzip
import hashlib
import io
import importlib.util
import json
from pathlib import Path
from zoneinfo import ZoneInfo

HERE=Path(__file__).resolve().parent
ZONE=ZoneInfo("America/Los_Angeles")
HOUR=timedelta(hours=1)
FIELDS=("date","eilliott_bay_trail_in_myrtle_edwards_park_total","pedestrian_northbound","pedestrian_southbound","bicyclist_northbound","bicyclist_southbound")
ROLES=("combined",*FIELDS[2:])
DIRS=("northbound","southbound")


def sha(b):return hashlib.sha256(b).hexdigest()


def integer(token):
    try:
        v=Decimal(token)
        if v.is_finite() and v>=0 and v==v.to_integral_value():return int(v)
    except (InvalidOperation,ValueError,OverflowError):
        pass
    return None


def source():
    r=json.loads((HERE/"source_receipt.json").read_bytes())
    if r["status"]=="unavailable":return None,{},None
    z=(HERE/r["preserved_file"]).read_bytes();assert sha(z)==r["gzip_sha256"]
    raw=gzip.decompress(z);assert len(raw)==r["raw_response_bytes"] and sha(raw)==r["raw_response_sha256"]
    groups=defaultdict(list);tokens=set();records=0
    rows=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""));assert tuple(rows.fieldnames)==FIELDS
    for row in rows:
        assert None not in row and None not in row.values();records+=1
        text=row["date"];tokens.add(text);t=datetime.fromisoformat(text);assert t.tzinfo is None and 2018<=t.year<=2025
        wall=t.replace(minute=0,second=0,microsecond=0)
        groups[wall].append((t!=wall or bool(int(text.partition(".")[2] or "0")),row))
    assert 0<=records<100000 and records==r["source_records"]
    cs={};invalid={};mixed=repeats=duplicates=conflicts=0
    for wall,values in groups.items():
        if any(off for off,_ in values):
            invalid[wall]="unsupported_resolution";mixed+=1;continue
        distinct={tuple(row[f] for f in FIELDS[1:]) for _,row in values}
        repeats+=len(values)>1;duplicates+=len(values)-len(distinct)
        if len(distinct)!=1:
            invalid[wall]="conflict";conflicts+=1;continue
        vals=tuple(integer(w) for w in distinct.pop());cs[wall]=vals
        if None not in vals and vals[0]!=sum(vals[1:]):invalid[wall]="combined_mismatch"
    return cs,invalid,dict(raw_records=records,distinct_timestamp_tokens=len(tokens),distinct_wall_hours=len(groups),
             unsupported_wall_hours=mixed,native_repeated_wall_hours=repeats,exact_duplicate_native_rows=duplicates,
             conflicting_native_wall_hours=conflicts)


def verify():
    module_spec=importlib.util.spec_from_file_location("paired_seattle_reader",HERE/"issue_grid.py")
    reader=importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(reader)
    actual,cov,raw_runs=reader.reconstruct();expected=json.loads((HERE/"coverage.json").read_bytes())
    assert json.loads(json.dumps(cov))==expected
    actual=iter(actual);calendar=iter(reader.iter_calendar())
    instants=defaultdict(list);utc=datetime(2018,1,1,8,tzinfo=timezone.utc)
    while utc<datetime(2026,1,1,8,tzinfo=timezone.utc):
        local=utc.astimezone(ZONE);instants[local.replace(tzinfo=None)].append(local);utc+=HOUR
    counts,excluded,transport=source();assert transport==cov["transport"]
    report=defaultdict(lambda:defaultdict(Counter));runpoints=defaultdict(list)
    hashes={(g,k):hashlib.sha256() for g in ("warm","deployment","all") for k in ("sample","reasons")}
    n=target=0
    ledger_path=HERE/"pair_reasons.csv.gz"
    with gzip.open(ledger_path,"rt",newline="") as src:
        ledger=csv.DictReader(src)
        wall=datetime(2018,1,1)
        while wall<datetime(2026,1,1):
            local=instants[wall];phase="warm" if wall.year<2023 else "deployment";mo=wall.strftime("%Y-%m")
            stats=report[mo];h=stats["hours"];h["wall_hours"]+=1
            if len(local)!=1:
                h["nonexistent" if not local else "ambiguous"]+=1;wall+=HOUR;continue
            stamp=local[0];ts=stamp.isoformat();n+=1;h["intended_hours"]+=1
            unavailable=excluded.get(wall);numbers=None if counts is None else counts.get(wall)
            if numbers is not None:
                if None in numbers:
                    h["incomplete_five_numeric"]+=1
                    for k,v in zip(ROLES,numbers,strict=True):h["unavailable_"+k]+=v is None
                else:
                    h["complete_five_numeric"]+=1;h["complete_five_mismatch" if unavailable else "complete_five_agree"]+=1
            labels=[];reasons=[]
            for idx,direction in enumerate(DIRS,1):
                val=None
                if unavailable:why=unavailable
                elif counts is None:why="source_unavailable"
                elif numbers is None:why="absent"
                else:
                    val=numbers[idx];why="accepted" if val is not None else "invalid_pedestrian_direction"
                y=int(val>=25) if why=="accepted" else None
                labels.append(y);reasons.append(why);d=stats[direction];d["intended"]+=1
                if y is None:d["missing"]+=1;d[why]+=1
                else:d["settled"]+=1;d["positive"]+=y;d["explicit_zero"]+=val==0
                for k,ok in (("missing",y is None),("observed_zero",y is not None and val==0)):
                    if ok:runpoints[phase,direction,k].append(datetime.fromisoformat(ts))
            n_y,s_y=labels
            if n_y is None:h["both_missing" if s_y is None else "south_only"]+=1
            elif s_y is None:h["north_only"]+=1
            else:h["both_valid"]+=1;stats["complete_states"][f"{n_y}{s_y}"]+=1
            day=max(0,wall.weekday()-4);b=(1,)*wall.hour+(0,)*(23-wall.hour)+tuple(int(day==k) for k in range(3))
            issue=next(actual);t,bits=next(calendar)
            assert issue[0].isoformat()==t.isoformat()==ts and bits==b and issue[1:]==(*labels,*reasons)
            if phase=="deployment":
                row=next(ledger);target+=1
                assert tuple(row.values())==(ts,*["" if y is None else str(y) for y in labels],*reasons)
            for k,items in (("sample",[ts,b,*labels]),("reasons",[ts,*labels,*reasons])):
                framed=(json.dumps(items,separators=(",",":"))+"\n").encode()
                for g in (phase,"all"):hashes[g,k].update(framed)
            wall+=HOUR
        assert next(ledger,None) is None
    assert next(actual,None) is None and next(calendar,None) is None
    assert n==70112 and target==26298
    for month,r in cov["months"].items():
        for k,c in r.items():assert Counter(c)==report[month][k]
    for s in ("years","phases"):
        for name,r in cov[s].items():
            subset=[v for month,v in report.items() if (month[:4]==name if s=="years" else ((month<"2023")==(name=="warm")))]
            for k,c in r.items():assert sum((v[k] for v in subset),Counter())==Counter(c)
    for k in ("sample","reasons"):
        assert hashes["all",k].hexdigest()==cov[k+"_sha256"]
        for phase in ("warm","deployment"):assert hashes[phase,k].hexdigest()==cov["phase_"+k+"_sha256"][phase]
    rebuilt=[]
    for (phase,direction,status),stamps in runpoints.items():
        chunks=[]
        for ts in stamps:
            if not chunks or ts-chunks[-1][-1]!=HOUR:chunks.append([])
            chunks[-1].append(ts)
        for seq in chunks:rebuilt.append(dict(phase=phase,direction=direction,status=status,start=seq[0].isoformat(),end=seq[-1].isoformat(),hours=len(seq)))
    rebuilt.sort(key=lambda r:(r["start"],r["direction"],r["status"]))
    runs_file=HERE/"direction_runs.csv.gz"
    with gzip.open(runs_file,"rt",newline="") as f:recorded=[dict(r,hours=int(r["hours"])) for r in csv.DictReader(f)]
    assert rebuilt==recorded==raw_runs
    return dict(status="passed",method="Independent physical UTC grid, paired direct labels from decimal source parser, month/year/phase and maximal-run reconciliation.",
                raw_response_sha256=cov["raw_response_sha256"],all_physical_hours_checked=n,scored_pairs_checked=target,runs_checked=len(rebuilt),
                sample_sha256=cov["sample_sha256"],reasons_sha256=cov["reasons_sha256"],phase_sample_sha256=cov["phase_sample_sha256"],
                coverage_sha256=sha((HERE/"coverage.json").read_bytes()),reason_file_sha256=sha(ledger_path.read_bytes()),
                runs_file_sha256=sha(runs_file.read_bytes()),verifier_sha256=sha(Path(__file__).read_bytes()))


if __name__=="__main__":print(json.dumps(verify(),indent=2))
