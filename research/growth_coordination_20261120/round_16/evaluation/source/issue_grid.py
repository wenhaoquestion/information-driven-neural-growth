"""Combine pinned 2017–24 history with the separately captured 2025 Burke–Gilman direction-hour edition."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
COORD = HERE.parents[2]
PROJECT = HERE.parents[4]
PRIOR = COORD / "round_15/evaluation/source"
spec = importlib.util.spec_from_file_location("burke_round15", PRIOR / "issue_grid.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
LOCK = "db2fb211d6bd68c6c46a6c622ddf7f131c52d875a1fb7e70824e1f4f49846316"
WARM_SAMPLE = "3df880a69a4c2913dde3c4c89cc3cd589914e8a07d3aaa8f499ff959a270c03b"
FIELDS = ("date","bgt_north_of_ne_70th_total","ped_north","ped_south","bike_north","bike_south")
ROLES, DIRECTIONS = prior.ROLES, prior.DIRECTIONS
REASONS = prior.REASONS + ("source_unavailable",)
clock, _bits, directional_pair = prior.clock, prior._bits, prior.directional_pair
sha, frame, csv_bytes, publish = prior.sha, prior.frame, prior.csv_bytes, prior.publish


def new_stats():
    result = prior.new_stats()
    for direction in DIRECTIONS:
        result[direction]["source_unavailable"] = 0
    return result


def iter_calendar(start_year=2017,end_year=2026):
    yield from prior.iter_calendar(start_year,end_year)


def read_editions():
    lock = (HERE / "source_lock.json").read_bytes()
    if sha(lock) != LOCK:
        raise ValueError("registered source lock changed")
    for name,expected in json.loads(lock)["sha256"].items():
        original=PROJECT/name
        if original==HERE.parents[1]/"BRIEF.md":
            original=HERE.parent/"design_at_source_seal.md"
        if sha(original.read_bytes())!=expected:
            raise ValueError(f"registered source input changed: {name}")
    warm_raw, warm_fields, warm_receipt = prior.load_raw()
    if tuple(warm_fields) != FIELDS:
        raise ValueError("warm field mapping differs")
    receipt=json.loads((HERE/"source_receipt.json").read_bytes())
    if receipt["source_lock_sha256"] != LOCK or receipt["evaluation_protocol_lock_sha256"] != sha((HERE.parent/"protocol_lock.json").read_bytes()):
        raise ValueError("target source receipt does not match its registrations")
    if receipt["status"]=="unavailable":
        return warm_raw,warm_receipt,None,receipt
    packed=(HERE/receipt["preserved_file"]).read_bytes()
    raw=gzip.decompress(packed)
    if sha(packed)!=receipt["gzip_sha256"] or sha(raw)!=receipt["raw_response_sha256"] or len(raw)!=receipt["raw_response_bytes"]:
        raise ValueError("target archive differs from first response")
    return warm_raw,warm_receipt,raw,receipt


def index_target(raw):
    """Validate target transport and group only its exact native count tokens."""
    native=defaultdict(list);mixed=set();tokens=set()
    reader=csv.reader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    if tuple(next(reader,()))!=FIELDS:
        raise ValueError("expected ordered six-column CSV")
    n=0
    for record in reader:
        if len(record)!=6:
            raise ValueError("incorrect number of source fields")
        t=datetime.fromisoformat(record[0])
        if t.tzinfo is not None or t.year!=2025:
            raise ValueError("target response outside 2025 local timestamps")
        tokens.add(record[0]);n+=1
        wall=t.replace(minute=0,second=0,microsecond=0)
        if t!=wall or ("." in record[0] and record[0].partition(".")[2].strip("0")):
            mixed.add(wall)
        else:
            native[wall].append(tuple(record[1:]))
    if n>=100000:
        raise ValueError("capped source response")
    groups=[v for k,v in native.items() if k not in mixed]
    return native,mixed,dict(raw_records=n,distinct_timestamp_tokens=len(tokens),distinct_wall_hours=len(set(native)|mixed),
                             unsupported_wall_hours=len(mixed),native_repeated_wall_hours=sum(len(v)>1 for v in groups),
                             exact_duplicate_native_rows=sum(len(v)-len(set(v)) for v in groups),
                             conflicting_native_wall_hours=sum(len(set(v))>1 for v in groups))


def reconstruct():
    warm,warm_receipt,target,receipt=read_editions()
    native,mixed,warm_transport=prior.index(warm,FIELDS)
    target_transport=None
    if target is not None:
        new_native,new_mixed,target_transport=index_target(target)
        native.update(new_native);mixed.update(new_mixed)
        assert target_transport["raw_records"]==receipt["source_records"]
    transport=dict(warm=warm_transport,deployment=target_transport)
    source_rows=[]
    months=defaultdict(new_stats)
    runs=defaultdict(list)
    starts={}
    hashes={(phase,kind):hashlib.sha256() for phase in ("warm","deployment","all") for kind in ("sample","reasons")}
    for wall,stamp,clock_issue in clock._wall_grid(2017,2026):
        m=f"{wall.year:04}-{wall.month:02}"
        phase="warm" if wall.year<2025 else "deployment"
        hour=months[m]["hours"];hour["wall_hours"]+=1
        if clock_issue:
            hour[clock_issue]+=1;continue
        hour["intended_hours"]+=1
        counts,issue=(None,"source_unavailable") if phase=="deployment" and target is None else prior.settle(native.get(wall),wall in mixed)
        if counts is not None:
            if None not in counts:
                hour["complete_five_numeric"]+=1
                hour["complete_five_mismatch" if issue else "complete_five_agree"]+=1
            else:
                hour["incomplete_five_numeric"]+=1
                for k,v in zip(ROLES[1:],counts,strict=True):hour["unavailable_"+k]+=int(v is None)
        settled=[]
        for direction,y,reason,bike in directional_pair(counts,issue):
            settled.append(y is not None)
            c=months[m][direction]
            c["intended"]+=1
            if y is None:
                c["missing"]+=1;c[reason]+=1
            else:
                c["settled"]+=1;c["positive"]+=y;c["explicit_zero"]+=int(bike==0)
            for k,condition in (("missing",y is None),("observed_zero",y is not None and bike==0)):
                group=(phase,direction,k)
                if condition:
                    if group in starts and stamp-starts[group]["end"]==clock.HOUR:
                        starts[group]["end"]=stamp;starts[group]["hours"]+=1
                    else:
                        if group in starts:runs[group].append(starts.pop(group))
                        starts[group]=dict(start=stamp,end=stamp,hours=1)
                elif group in starts:runs[group].append(starts.pop(group))
            bits=_bits(stamp,direction)
            source_rows.append((stamp,direction,bits,y,reason))
            for group in (phase,"all"):
                hashes[group,"sample"].update(frame([stamp.isoformat(),direction,bits,y]))
                hashes[group,"reasons"].update(frame([stamp.isoformat(),direction,y,reason]))
        hour[{(True,True):"both_valid",(True,False):"north_only",(False,True):"south_only",(False,False):"both_missing"}[tuple(settled)]]+=1
    for group,row in starts.items():runs[group].append(row)
    details=[]
    for (phase,direction,k),records in runs.items():
        for r in records:
            details.append(dict(phase=phase,direction=direction,status=k,start=r["start"].isoformat(),end=r["end"].isoformat(),hours=r["hours"]))
    details.sort(key=lambda r:(r["start"],r["direction"],r["status"]))
    years=defaultdict(new_stats);phases=defaultdict(new_stats)
    for m,stats in months.items():
        prior.add_stats(years[m[:4]],stats);prior.add_stats(phases["warm" if m[:4]<"2025" else "deployment"],stats)
        assert stats["hours"]["intended_hours"]==sum(stats["hours"][k] for k in ("both_valid","north_only","south_only","both_missing"))
        for direction in DIRECTIONS:
            c=stats[direction]
            assert c["intended"]==c["settled"]+c["missing"] and c["missing"]==sum(c[k] for k in REASONS)
    assert phases["warm"]["hours"]["intended_hours"]==70112 and phases["deployment"]["hours"]["intended_hours"]==8758
    summaries={}
    for phase in phases:
        summaries[phase]={}
        for direction in DIRECTIONS:
            summaries[phase][direction]={}
            for k in ("missing","observed_zero"):
                matches=[r for r in details if (r["phase"],r["direction"],r["status"])==(phase,direction,k)]
                summaries[phase][direction][k]=dict(runs=len(matches),hours=sum(r["hours"] for r in matches),
                                                    longest=max(matches,key=lambda r:r["hours"],default=None))
    assert hashes["warm","sample"].hexdigest()==WARM_SAMPLE
    report=dict(source_status=receipt["status"],source_lock_sha256=LOCK,evaluation_protocol_lock_sha256=receipt["evaluation_protocol_lock_sha256"],
                warm_raw_sha256=warm_receipt["raw_response_sha256"],raw_response_sha256=receipt.get("raw_response_sha256"),fields=dict(zip(ROLES,FIELDS)),transport=transport,
                months=months,years=years,phases=phases,run_summary=summaries,sample_sha256=hashes["all","sample"].hexdigest(),
                reasons_sha256=hashes["all","reasons"].hexdigest(),phase_sample_sha256={p:hashes[p,"sample"].hexdigest() for p in phases},
                phase_reasons_sha256={p:hashes[p,"reasons"].hexdigest() for p in phases})
    return source_rows,report,details


def iter_stream():
    rows,_,_=reconstruct()
    for stamp,direction,bits,y,_ in rows:yield stamp,direction,bits,y


def iter_missingness():
    rows,_,_=reconstruct()
    for stamp,direction,_,y,reason in rows:yield stamp,direction,y,reason


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-ledgers",action="store_true")
    args=parser.parse_args()
    rows,report,runs=reconstruct()
    if args.write_ledgers:
        publish(HERE/"direction_reasons.csv.gz",csv_bytes(["timestamp","direction","y","reason"],
                ((t.isoformat(),di,y,why) for t,di,_,y,why in rows if t.year==2025)))
        keys=("phase","direction","status","start","end","hours")
        publish(HERE/"direction_runs.csv.gz",csv_bytes(keys,([r[k] for k in keys] for r in runs)))
    print(json.dumps(report,indent=2))
