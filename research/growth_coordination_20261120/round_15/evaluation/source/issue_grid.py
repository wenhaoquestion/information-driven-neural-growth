"""Burke–Gilman bicycle-direction issue grid and nullable settlements, 2017–2024."""
from collections import Counter,defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path


HERE=Path(__file__).resolve().parent
COORD=HERE.parents[2]
PROJECT=HERE.parents[4]
SPEC=importlib.util.spec_from_file_location("seattle_clock",COORD/"round_12/evaluation/source/issue_grid.py")
clock=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(clock)
LOCK="6e9886ac11ad66f509b8a0fd32938c72fc9d342a5ad0d93d9d0e28f19fc5ceab"
ROLES=("date","combined","ped_north","ped_south","bike_north","bike_south")
DIRECTIONS=("north","south")
REASONS=("absent","unsupported_resolution","conflict","combined_mismatch","invalid_bike_direction")
DIR_KEYS=("intended","settled","missing","positive","explicit_zero",*REASONS)
HOUR_KEYS=("wall_hours","nonexistent","ambiguous","intended_hours","both_valid","north_only","south_only",
           "both_missing","complete_five_numeric","complete_five_mismatch","complete_five_agree",
           "incomplete_five_numeric",*["unavailable_"+k for k in ROLES[1:]])


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _bits(stamp,direction):
    weekday=stamp.weekday()
    return (tuple(int(stamp.hour>=k) for k in range(1,24))
            +(int(weekday<5),int(weekday==5),int(weekday==6),int(direction=="north")))


def iter_calendar(start_year=2017,end_year=2025):
    """Yield (fixed-offset Seattle timestamp, north/south, tuple of 27 binary predicates), with no sensor I/O."""
    for wall,stamp,issue in clock._wall_grid(start_year,end_year):
        if issue is None:
            for direction in DIRECTIONS:
                yield stamp,direction,_bits(wall,direction)


def load_raw():
    lock=(HERE/"source_lock.json").read_bytes()
    if sha(lock)!=LOCK or any(sha((PROJECT/n).read_bytes())!=v for n,v in json.loads(lock)["sha256"].items()):
        raise ValueError("source registration changed")
    receipt=json.loads((HERE/"source_receipt.json").read_bytes())
    if receipt["source_lock_sha256"]!=LOCK or sha((HERE.parent/"protocol_lock.json").read_bytes())!=receipt["evaluation_protocol_lock_sha256"]:
        raise ValueError("source or joint receipt mismatch")
    binding=(HERE/"field_mapping.json").read_bytes()
    if sha(binding)!=receipt["field_mapping_sha256"]:raise ValueError("field-mapping digest changed")
    binding=json.loads(binding)
    if sha((HERE/"catalog.json").read_bytes())!=binding["catalog_sha256"]:raise ValueError("catalogue changed")
    fields=[binding["fields"][k]["api_name"] for k in ROLES]
    packed=(HERE/receipt["preserved_file"]).read_bytes()
    if sha(packed)!=receipt["gzip_sha256"]:raise ValueError("raw transport gzip changed")
    raw=gzip.decompress(packed)
    if len(raw)!=receipt["raw_response_bytes"] or sha(raw)!=receipt["raw_response_sha256"]:raise ValueError("raw CSV changed")
    return raw,fields,receipt


def index(raw,fields):
    native=defaultdict(list)
    mixed=set()
    times=set()
    n=0
    reader=csv.reader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    if list(next(reader,()))!=list(fields):raise ValueError("six expected City fields are absent or reordered")
    for row in reader:
        if len(row)!=6:raise ValueError("malformed City CSV")
        t=datetime.fromisoformat(row[0])
        if t.tzinfo is not None or not 2017<=t.year<2025:raise ValueError("unexpected City timestamp")
        wall=t.replace(minute=0,second=0,microsecond=0)
        times.add(row[0])
        n+=1
        if t!=wall or ("." in row[0] and row[0].split(".",1)[1].strip("0")):
            mixed.add(wall)
        else:
            native[wall].append(tuple(row[1:]))
    if not 0<n<100000:raise ValueError("empty or capped City response")
    groups=[v for t,v in native.items() if t not in mixed]
    return native,mixed,dict(raw_records=n,distinct_timestamp_tokens=len(times),distinct_wall_hours=len(set(native)|mixed),
                             unsupported_wall_hours=len(mixed),native_repeated_wall_hours=sum(len(v)>1 for v in groups),
                             exact_duplicate_native_rows=sum(len(v)-len(set(v)) for v in groups),
                             conflicting_native_wall_hours=sum(len(set(v))>1 for v in groups))


def settle(entries,mixed):
    if mixed:return None,"unsupported_resolution"
    if not entries:return None,"absent"
    values=set(entries)
    if len(values)!=1:return None,"conflict"
    counts=tuple(map(clock._count,next(iter(values))))
    issue="combined_mismatch" if None not in counts and counts[0]!=sum(counts[1:]) else None
    return counts,issue


def directional_pair(counts,issue):
    for i,direction in enumerate(DIRECTIONS):
        if issue:
            yield direction,None,issue,None
        else:
            bike=counts[3+i]
            yield direction,int(bike>=25) if bike is not None else None,"accepted" if bike is not None else "invalid_bike_direction",bike


def new_stats():
    return {"hours":Counter(dict.fromkeys(HOUR_KEYS,0)),**{k:Counter(dict.fromkeys(DIR_KEYS,0)) for k in DIRECTIONS}}


def add_stats(target,other):
    for key in ("hours",*DIRECTIONS):target[key].update(other[key])


def frame(record):
    return (json.dumps(record,separators=(",",":"))+"\n").encode()


def reconstruct():
    raw,fields,receipt=load_raw()
    native,mixed,transport=index(raw,fields)
    source_rows=[]
    months=defaultdict(new_stats)
    runs=defaultdict(list)
    starts={}
    hashes={(phase,kind):hashlib.sha256() for phase in ("warm","deployment","all") for kind in ("sample","reasons")}
    for wall,stamp,clock_issue in clock._wall_grid(2017,2025):
        m=f"{wall.year:04}-{wall.month:02}"
        phase="warm" if wall.year<2023 else "deployment"
        hour=months[m]["hours"];hour["wall_hours"]+=1
        if clock_issue:
            hour[clock_issue]+=1;continue
        hour["intended_hours"]+=1
        counts,issue=settle(native.get(wall),wall in mixed)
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
        add_stats(years[m[:4]],stats);add_stats(phases["warm" if m[:4]<"2023" else "deployment"],stats)
        assert stats["hours"]["intended_hours"]==sum(stats["hours"][k] for k in ("both_valid","north_only","south_only","both_missing"))
        for direction in DIRECTIONS:
            c=stats[direction]
            assert c["intended"]==c["settled"]+c["missing"] and c["missing"]==sum(c[k] for k in REASONS)
    assert phases["warm"]["hours"]["intended_hours"]==52572 and phases["deployment"]["hours"]["intended_hours"]==17540
    summaries={}
    for phase in phases:
        summaries[phase]={}
        for direction in DIRECTIONS:
            summaries[phase][direction]={}
            for k in ("missing","observed_zero"):
                matches=[r for r in details if (r["phase"],r["direction"],r["status"])==(phase,direction,k)]
                summaries[phase][direction][k]=dict(runs=len(matches),hours=sum(r["hours"] for r in matches),
                                                    longest=max(matches,key=lambda r:r["hours"],default=None))
    report=dict(source_lock_sha256=LOCK,evaluation_protocol_lock_sha256=receipt["evaluation_protocol_lock_sha256"],
                raw_response_sha256=receipt["raw_response_sha256"],fields=dict(zip(ROLES,fields)),transport=transport,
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


def csv_bytes(fields,records):
    text=io.StringIO(newline="")
    writer=csv.writer(text,lineterminator="\n");writer.writerow(fields);writer.writerows(records)
    buf=io.BytesIO()
    with gzip.GzipFile(fileobj=buf,filename="",mode="wb",mtime=0) as f:f.write(text.getvalue().encode())
    return buf.getvalue()


def publish(path,data):
    if path.exists():
        if path.read_bytes()!=data:raise ValueError(f"existing {path.name} differs")
    else:path.write_bytes(data)


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-ledgers",action="store_true")
    args=parser.parse_args()
    rows,report,runs=reconstruct()
    if args.write_ledgers:
        publish(HERE/"direction_reasons.csv.gz",csv_bytes(["timestamp","direction","y","reason"],
                ((t.isoformat(),di,y,why) for t,di,_,y,why in rows if t.year>=2023)))
        keys=("phase","direction","status","start","end","hours")
        publish(HERE/"direction_runs.csv.gz",csv_bytes(keys,([r[k] for k in keys] for r in runs)))
    print(json.dumps(report,indent=2))
