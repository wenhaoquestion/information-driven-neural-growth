"""Rebuild both directional targets and runs on a physical-UTC clock with a separate raw parser."""
from collections import Counter,defaultdict
import csv
from datetime import datetime,timedelta,timezone
from decimal import Decimal,InvalidOperation
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
from zoneinfo import ZoneInfo


HERE=Path(__file__).resolve().parent
ZONE=ZoneInfo("America/Los_Angeles")
HOUR=timedelta(hours=1)
ROLES=("combined","pedestrian_northbound","pedestrian_southbound","bicyclist_northbound","bicyclist_southbound")
DIRECTIONS=("northbound","southbound")
FIELDS=("time","thomas_st_overpass","pedestrian_northbound","pedestrian_southbound","bicyclist_northbound","bicyclist_southbound")


def sha(data):return hashlib.sha256(data).hexdigest()


def count(token):
    try:
        d=Decimal(token)
        if d.is_finite() and d>=0 and d==int(d):return int(d)
    except (InvalidOperation,ValueError,OverflowError):
        pass
    return None




def parse(folder, first, end):
    receipt=json.loads((folder/"source_receipt.json").read_bytes())
    if receipt.get("status")=="unavailable":
        return {},{},None
    raw=gzip.decompress((folder/receipt["preserved_file"]).read_bytes())
    assert sha(raw)==receipt["raw_response_sha256"]
    reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    assert tuple(reader.fieldnames)==FIELDS
    grouped=defaultdict(list);tokens=set();n=0
    for row in reader:
        assert None not in row and None not in row.values()
        t=datetime.fromisoformat(row["time"]);assert t.tzinfo is None and first<=t<end
        wall=t.replace(minute=0,second=0,microsecond=0)
        fractional=row["time"].partition(".")[2]
        grouped[wall].append((t!=wall or bool(fractional and int(fractional)),row))
        tokens.add(row["time"]);n+=1
    values={};statuses={};conflicts=dupes=repeats=unsupported=0
    for t,items in grouped.items():
        if any(off for off,_ in items):
            statuses[t]="unsupported_resolution";unsupported+=1;continue
        distinct={tuple(r[k] for k in FIELDS[1:]) for _,r in items}
        dupes+=len(items)-len(distinct);repeats+=len(items)>1
        if len(distinct)>1:statuses[t]="conflict";conflicts+=1;continue
        raw_vals=dict(zip(ROLES,map(count,distinct.pop())))
        values[t]=raw_vals
        observed=list(raw_vals.values())
        if None not in observed and observed[0]!=sum(observed[1:]):statuses[t]="combined_mismatch"
    return values,statuses,dict(raw_records=n,distinct_timestamp_tokens=len(tokens),distinct_wall_hours=len(grouped),
                    unsupported_wall_hours=unsupported,native_repeated_wall_hours=repeats,exact_duplicate_native_rows=dupes,
                    conflicting_native_wall_hours=conflicts)


def verify():
    spec=importlib.util.spec_from_file_location("bgt_grid",HERE/"issue_grid.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    primary,coverage,primary_runs=m.reconstruct()
    assert coverage==json.loads((HERE/"coverage.json").read_bytes())
    primary=iter(primary);calendar=iter(m.iter_calendar())
    original=HERE.parents[2]/"round_17/evaluation/source"
    values,unknown,warm_transport=parse(original,datetime(2022,1,1),datetime(2026,1,1))
    additional,invalid,target_transport=parse(HERE,datetime(2026,1,1),datetime(2026,9,1))
    assert not (set(values)|set(unknown)) & (set(additional)|set(invalid))
    values.update(additional);unknown.update(invalid)
    assert dict(warm=warm_transport,deployment=target_transport)==coverage["transport"]
    local_instants=defaultdict(list)
    utc=datetime(2022,1,1,8,tzinfo=timezone.utc)
    while utc<datetime(2026,9,1,7,tzinfo=timezone.utc):
        s=utc.astimezone(ZONE);local_instants[s.replace(tzinfo=None)].append(s);utc+=HOUR
    reason_path=HERE/"direction_reasons.csv.gz"
    reasons=iter(csv.DictReader(io.StringIO(gzip.decompress(reason_path.read_bytes()).decode(),newline="")))
    amounts=defaultdict(lambda:defaultdict(Counter));events=defaultdict(list)
    hashes={(phase,k):hashlib.sha256() for phase in ("warm","deployment","all") for k in ("sample","reasons")}
    slots=0;checked_target=0
    wall=datetime(2022,1,1)
    while wall<datetime(2026,9,1):
        times=local_instants[wall];phase="deployment" if wall.year>=2026 else "warm"
        month=wall.strftime("%Y-%m");c=amounts[month]["hours"];c["wall_hours"]+=1
        if len(times)!=1:
            c["nonexistent" if not times else "ambiguous"]+=1;wall+=HOUR;continue
        stamp=times[0];iso=stamp.isoformat();cs=values.get(wall)
        c["intended_hours"]+=1
        if cs is not None:
            if all(v is not None for v in cs.values()):
                c["complete_five_numeric"]+=1
                c["complete_five_mismatch" if wall in unknown else "complete_five_agree"]+=1
            else:
                c["incomplete_five_numeric"]+=1
                for key,val in cs.items():c["unavailable_"+key]+=val is None
        valid=[]
        for direction in DIRECTIONS:
            why=unknown.get(wall);ped=None
            if why is None:
                if cs is None:why="source_unavailable" if target_transport is None and phase=="deployment" else "absent"
                else:
                    ped=cs["pedestrian_"+direction]
                    why="invalid_pedestrian_direction" if ped is None else "accepted"
            y=int(ped>=25) if why=="accepted" else None
            valid.append(y is not None)
            cc=amounts[month][direction];cc["intended"]+=1
            if y is None:cc["missing"]+=1;cc[why]+=1
            else:cc.update(settled=1,positive=y,explicit_zero=int(ped==0))
            for key,label in (("missing",y is None),("observed_zero",y is not None and ped==0)):
                if label:events[phase,direction,key].append(datetime.fromisoformat(iso))
            day=max(0,wall.weekday()-4)
            bits=(1,)*wall.hour+(0,)*(23-wall.hour)+tuple(int(day==v) for v in range(3))+(int(direction=="northbound"),)
            ts,d,b,v,actual=next(primary);cal_t,cal_d,cal_b=next(calendar)
            assert iso==ts.isoformat()==cal_t.isoformat() and d==direction==cal_d and bits==b==cal_b and v==y and why==actual
            if phase=="deployment":
                ledger=next(reasons);assert (iso,direction,"" if y is None else str(y),why)==tuple(ledger[key] for key in ("timestamp","direction","y","reason"))
                checked_target+=1
            for k,row in (("sample",[iso,direction,bits,y]),("reasons",[iso,direction,y,why])):
                data=(json.dumps(row,separators=(",",":"))+"\n").encode()
                hashes[phase,k].update(data);hashes["all",k].update(data)
            slots+=1
        c[["both_missing","south_only","north_only","both_valid"][2*int(valid[0])+int(valid[1])]]+=1
        wall+=HOUR
    assert all(next(it,None) is None for it in (primary,calendar,reasons))
    for m,metrics in amounts.items():
        for key,c in metrics.items():assert c==Counter(coverage["months"][m][key])
    for section in ("phases","years"):
        for group,vals in coverage[section].items():
            in_scope=lambda m:m[:4]==group if section=="years" else (m<"2026")== (group=="warm")
            for key,c in vals.items():
                assert sum((v[key] for m,v in amounts.items() if in_scope(m)),Counter())==Counter(c)
    for k in ("sample","reasons"):
        assert hashes["all",k].hexdigest()==coverage[k+"_sha256"]
        for g in ("warm","deployment"):assert hashes[g,k].hexdigest()==coverage["phase_"+k+"_sha256"][g]
    assert slots==81774 and checked_target==11662
    assert hashes["warm","sample"].hexdigest()=="7e1e88645f4c0e93c88d0fedf0d5dafc0c28ccd9999489394b3eedc993795a59"
    rebuilt=[]
    for (phase,direction,status),times in events.items():
        segments=[]
        for t in times:
            if not segments or t-segments[-1][-1]!=HOUR:segments.append([])
            segments[-1].append(t)
        for seg in segments:rebuilt.append(dict(phase=phase,direction=direction,status=status,start=seg[0].isoformat(),end=seg[-1].isoformat(),hours=len(seg)))
    rebuilt.sort(key=lambda r:(r["start"],r["direction"],r["status"]))
    run_path=HERE/"direction_runs.csv.gz"
    with gzip.open(run_path,"rt") as f:recorded=[dict(r,hours=int(r["hours"])) for r in csv.DictReader(f)]
    assert rebuilt==primary_runs==recorded
    return dict(status="passed",method="Separate City CSV parser, independent five-channel rules, physical UTC clock, calendar bits, missingness and maximal observed runs.",
                warm_raw_response_sha256=coverage["warm_raw_sha256"],raw_response_sha256=json.loads((HERE/"source_receipt.json").read_bytes()).get("raw_response_sha256"),all_direction_hours_checked=slots,scored_reason_rows_checked=checked_target,runs_checked=len(rebuilt),
                sample_sha256=coverage["sample_sha256"],reasons_sha256=coverage["reasons_sha256"],phase_sample_sha256=coverage["phase_sample_sha256"],
                coverage_sha256=sha((HERE/"coverage.json").read_bytes()),reason_file_sha256=sha(reason_path.read_bytes()),
                runs_file_sha256=sha(run_path.read_bytes()),verifier_sha256=sha(Path(__file__).read_bytes()))


if __name__=="__main__":
    print(json.dumps(verify(),indent=2))
