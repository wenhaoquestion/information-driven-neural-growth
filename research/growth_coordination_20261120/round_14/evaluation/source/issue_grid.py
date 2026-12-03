"""Spokane calendar-only issue records, true nullable settlements and separate bracket sensitivity."""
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
PROJECT = HERE.parents[4]
COORD = HERE.parents[2]
WARM_DIR = COORD / "round_13/evaluation/source"
spec = importlib.util.spec_from_file_location("r13_spokane_grid", WARM_DIR/"issue_grid.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
SOURCE_LOCK = "1669c456bf1a1c764a5ad69394dfd4e2588174ef4d9ceae17ab04ed6bc08449f"
WARM_SAMPLE = "ebe1e96dda53a7fa808d3b0e1fe80c23406694b228855e7a9b09c2a0c9cf6fca"
FIELDS = ("date", "spokane_st_bridge_total", "east", "west")
REASONS = ("absent","conflict","invalid_total","side_mismatch","unsupported_resolution")
METRICS = ("wall_hours","nonexistent","ambiguous","intended","settled","unsettled","positive","total_zero",
           "east_zero","west_zero","east_unavailable","west_unavailable","east_zero_west_positive",
           "west_zero_east_positive",*REASONS,"mismatch_both_below","mismatch_both_at_least_threshold",
           "mismatch_straddles","bracket_fixed_negative_excluded","bracket_fixed_positive_excluded","bracket_free_excluded")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def iter_calendar(start_year=2017, end_year=2026):
    """Yield (offset-aware Seattle timestamp, tuple of 37 calendar bits), independently of observations."""
    yield from old.iter_calendar(start_year,end_year)


def read_new():
    data = (HERE/"source_lock.json").read_bytes()
    if sha(data) != SOURCE_LOCK or any(sha((PROJECT/name).read_bytes())!=h for name,h in json.loads(data)["sha256"].items()):
        raise ValueError("source custody differs")
    rc = json.loads((HERE/"source_receipt.json").read_bytes())
    if rc["source_lock_sha256"]!=SOURCE_LOCK or sha((HERE.parent/"protocol_lock.json").read_bytes())!=rc["evaluation_protocol_lock_sha256"]:
        raise ValueError("the joint or source registration differs from acquisition")
    packed = (HERE/rc["preserved_file"]).read_bytes()
    if sha(packed)!=rc["gzip_sha256"]:
        raise ValueError("archived gzip differs")
    raw = gzip.decompress(packed)
    if len(raw)!=rc["raw_response_bytes"] or sha(raw)!=rc["raw_response_sha256"]:
        raise ValueError("decoded new City CSV differs")
    return raw, rc


def index(raw, start, stop):
    native = defaultdict(list)
    mixed = set()
    count = 0
    times = set()
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    if tuple(next(reader,()))!=FIELDS:
        raise ValueError("City response header differs")
    for row in reader:
        if len(row)!=4:
            raise ValueError("incomplete City CSV")
        t = datetime.fromisoformat(row[0])
        if t.tzinfo is not None or not start<=t.year<stop:
            raise ValueError("City response contains an unexpected timestamp")
        count+=1
        times.add(t)
        wall=t.replace(minute=0,second=0,microsecond=0)
        if t!=wall:
            mixed.add(wall)
        else:
            native[wall].append(row[1:])
    if not 0<count<100000:
        raise ValueError("empty or potentially capped City response")
    groups=[values for wall,values in native.items() if wall not in mixed]
    return native,mixed,dict(raw_rows=count,distinct_timestamps=len(times),mixed_wall_hours=len(mixed),
                             repeated_native_wall_hours=sum(len(g)>1 for g in groups),
                             distinct_conflicting_native_wall_hours=sum(len({tuple(row) for row in g})>1 for g in groups),
                             exact_duplicate_native_rows=sum(len(g)-len({tuple(row) for row in g}) for g in groups),
                             distinct_wall_hours=len(set(native)|mixed))


def settle(entries, mixed):
    if mixed:
        return None, (0,1), "unsupported_resolution", None
    if not entries:
        return None, (0,1), "absent", None
    values={tuple(row) for row in entries}
    if len(values)!=1:
        return None, (0,1), "conflict", None
    total,east,west = map(old.calendar._count,values.pop())
    if total is None:
        return None, (0,1), "invalid_total", None
    if east is not None and west is not None and east+west!=total:
        endpoints=tuple(sorted({int(total>=50),int(east+west>=50)}))
        return None, endpoints, "side_mismatch", (total,east,west)
    y=int(total>=50)
    return y, (y,), "accepted", (total,east,west)


def frame(fields):
    return (json.dumps(fields,separators=(",",":"))+"\n").encode()


def reconstruct():
    warm,_,warm_receipt=old._raw()
    new,receipt=read_new()
    phases=defaultdict(Counter)
    monthly=defaultdict(lambda:Counter(dict.fromkeys(METRICS,0)))
    records=[]
    sample={k:hashlib.sha256() for k in ("all","warm","deployment")}
    brackets={k:hashlib.sha256() for k in sample}
    source={}
    outages=defaultdict(list)
    for phase,start,stop,raw,rc in (("warm",2017,2025,warm,warm_receipt),("deployment",2025,2026,new,receipt)):
        native,mixed,transport=index(raw,start,stop)
        source[phase]=dict(raw_sha256=sha(raw),gzip_sha256=rc["gzip_sha256"],**transport)
        for wall,stamp,clock_error in old.calendar._wall_grid(start,stop):
            c=monthly[f"{wall.year}-{wall.month:02}"]
            c["wall_hours"]+=1
            if clock_error:
                c[clock_error]+=1
                continue
            c["intended"]+=1
            y,allowed,reason,values=settle(native.get(wall),wall in mixed)
            total=side_sum=None
            if y is None:
                c["unsettled"]+=1
                c[reason]+=1
                c[{(0,):"bracket_fixed_negative_excluded",(1,):"bracket_fixed_positive_excluded",(0,1):"bracket_free_excluded"}[allowed]]+=1
                outages[phase,"unsettled"].append(stamp)
                if reason=="side_mismatch":
                    total,east,west=values
                    side_sum=east+west
                    key={(0,):"mismatch_both_below",(1,):"mismatch_both_at_least_threshold",(0,1):"mismatch_straddles"}[allowed]
                    c[key]+=1
            else:
                c["settled"]+=1
                c["positive"]+=y
                t,e,w=values
                c.update(total_zero=int(t==0),east_zero=int(e==0),west_zero=int(w==0),east_unavailable=int(e is None),
                         west_unavailable=int(w is None),east_zero_west_positive=int(e==0 and (w or 0)>0),
                         west_zero_east_positive=int(w==0 and (e or 0)>0))
                if t==0:outages[phase,"total_zero"].append(stamp)
            bits=old.calendar._bits(stamp)
            records.append((stamp,bits,y,allowed,reason,total,side_sum))
            for k in (phase,"all"):
                sample[k].update(frame([stamp.isoformat(),bits,y]))
                brackets[k].update(frame([stamp.isoformat(),y,allowed,reason]))
    for m,counts in monthly.items():
        assert counts["intended"]==counts["settled"]+counts["unsettled"]
        assert counts["unsettled"]==sum(counts[k] for k in REASONS)
        assert counts["unsettled"]==sum(counts[k] for k in ("bracket_fixed_negative_excluded","bracket_fixed_positive_excluded","bracket_free_excluded"))
        phases["warm" if m[:4]!="2025" else "deployment"].update(counts)
    if sample["warm"].hexdigest()!=WARM_SAMPLE or phases["warm"]["intended"]!=70112 or phases["deployment"]["intended"]!=8758:
        raise ValueError("warm issue prefix or calendar denominator differs")
    run_summary={}
    for phase in phases:
        run_summary[phase]={}
        for category in ("total_zero","unsettled"):
            groups=[]
            for stamp in outages[phase,category]:
                if not groups or stamp-groups[-1][-1]!=old.calendar.HOUR:
                    groups.append([])
                groups[-1].append(stamp)
            longest=max(groups,key=len,default=[])
            run_summary[phase][category]=dict(runs=len(groups),hours=sum(map(len,groups)),
                    longest_hours=len(longest),first_longest_start=longest[0].isoformat() if longest else None,
                    first_longest_end=longest[-1].isoformat() if longest else None)
    report=dict(source_lock_sha256=SOURCE_LOCK,evaluation_protocol_lock_sha256=receipt["evaluation_protocol_lock_sha256"],
                source=source,months=monthly,phases=phases,by_period_runs=run_summary,
                sample_sha256=sample["all"].hexdigest(),phase_sample_sha256={k:sample[k].hexdigest() for k in phases},
                bracket_sha256=brackets["all"].hexdigest(),phase_bracket_sha256={k:brackets[k].hexdigest() for k in phases},
                encoding="compact UTF-8 JSON plus LF. Sample [local_offset_iso,bits37,y_or_null], bracket [local_offset_iso,y_or_null,allowed_labels,reason].")
    return records,report


def iter_stream():
    """Yield (fixed-offset timestamp, bits37, nullable official y) in chronological order for 2017–2025."""
    rows,_=reconstruct()
    for stamp,bits,y,*_ in rows:
        yield stamp,bits,y


def iter_brackets():
    """Yield (timestamp, nullable official y, allowed label tuple, reason) for post-score sensitivity."""
    rows,_=reconstruct()
    for stamp,_,y,allowed,reason,_,_ in rows:
        yield stamp,y,allowed,reason


def bracket_csv(rows):
    buf=io.StringIO(newline="")
    w=csv.writer(buf,lineterminator="\n")
    w.writerow(("timestamp","official_y","allowed_y","reason","reported_total_if_mismatch","direction_sum_if_mismatch"))
    for stamp,_,y,allowed,reason,t,s in rows:
        if stamp.year==2025:
            w.writerow((stamp.isoformat(),y,"|".join(map(str,allowed)),reason,t,s))
    binary=io.BytesIO()
    with gzip.GzipFile(fileobj=binary,filename="",mode="wb",mtime=0) as f:
        f.write(buf.getvalue().encode())
    return binary.getvalue()


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-brackets",type=Path)
    args=parser.parse_args()
    rows,report=reconstruct()
    if args.write_brackets:
        data=bracket_csv(rows)
        if args.write_brackets.exists():
            if args.write_brackets.read_bytes()!=data:raise ValueError("existing bracket receipt differs")
        else:
            args.write_brackets.write_bytes(data)
    print(json.dumps(report,indent=2))
