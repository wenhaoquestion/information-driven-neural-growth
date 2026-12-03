"""Issue one Elliott Bay physical hour, with independently nullable north and south outcomes."""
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
PROJECT=HERE.parents[4]
PRIOR=HERE.parents[2]/"round_17/evaluation/source/issue_grid.py"
spec=importlib.util.spec_from_file_location("seattle_site_eligibility",PRIOR)
site=importlib.util.module_from_spec(spec);spec.loader.exec_module(site)
sha,frame=site.sha,site.frame
LOCK="175c2185e8f8df0517a57dc7bea83937ed59a392973f4f7fd5390e2a5ef74240"
FIELDS=("date","eilliott_bay_trail_in_myrtle_edwards_park_total","pedestrian_northbound","pedestrian_southbound","bicyclist_northbound","bicyclist_southbound")
DIRECTIONS=("northbound","southbound")
CAUSES=site.REASONS
JOINT=("00","10","01","11")


def read_raw():
    b=(HERE/"source_lock.json").read_bytes()
    if sha(b)!=LOCK or any(sha((PROJECT/k).read_bytes())!=v for k,v in json.loads(b)["sha256"].items()):
        raise ValueError("source registration changed")
    receipt=json.loads((HERE/"source_receipt.json").read_bytes())
    if receipt["source_lock_sha256"]!=LOCK or receipt["evaluation_protocol_lock_sha256"]!=sha((HERE.parent/"protocol_lock.json").read_bytes()):
        raise ValueError("source receipt does not match registration")
    if receipt["status"]=="unavailable":return None,receipt
    zipped=(HERE/receipt["preserved_file"]).read_bytes();raw=gzip.decompress(zipped)
    if sha(zipped)!=receipt["gzip_sha256"] or sha(raw)!=receipt["raw_response_sha256"] or len(raw)!=receipt["raw_response_bytes"]:
        raise ValueError("City response differs")
    return raw,receipt


def index(raw):
    native=defaultdict(list);mixed=set();tokens=set();n=0
    rows=csv.reader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    if tuple(next(rows,()))!=FIELDS:raise ValueError("six registered ordered columns required")
    for row in rows:
        if len(row)!=6:raise ValueError("malformed six-field native row")
        t=datetime.fromisoformat(row[0])
        if t.tzinfo is not None or not 2018<=t.year<2026:raise ValueError("out-of-scope native timestamp")
        n+=1;tokens.add(row[0]);wall=t.replace(minute=0,second=0,microsecond=0)
        if t!=wall or ("." in row[0] and row[0].partition(".")[2].strip("0")):
            mixed.add(wall)
        else:
            native[wall].append(tuple(row[1:]))
    if n>=100000:raise ValueError("source query limit reached")
    groups=[v for wall,v in native.items() if wall not in mixed]
    return native,mixed,dict(raw_records=n,distinct_timestamp_tokens=len(tokens),distinct_wall_hours=len(set(native)|mixed),
                unsupported_wall_hours=len(mixed),native_repeated_wall_hours=sum(len(v)>1 for v in groups),
                exact_duplicate_native_rows=sum(len(v)-len(set(v)) for v in groups),conflicting_native_wall_hours=sum(len(set(v))>1 for v in groups))


def bits(stamp):
    return tuple(int(stamp.hour>=h) for h in range(1,24))+(int(stamp.weekday()<5),int(stamp.weekday()==5),int(stamp.weekday()==6))


def iter_calendar():
    for wall,stamp,issue in site.clock._wall_grid(2018,2026):
        if issue is None:yield stamp,bits(stamp)


def new_stats():
    s=site.new_stats()
    s["complete_states"]=Counter(dict.fromkeys(JOINT,0))
    return s


def reconstruct():
    raw,receipt=read_raw()
    native,mixed,transport=index(raw) if raw is not None else ({},set(),None)
    if raw is not None:assert transport["raw_records"]==receipt["source_records"]
    months=defaultdict(new_stats);runs=[];open_runs={};rows=[]
    hashes={(phase,k):hashlib.sha256() for phase in ("all","warm","deployment") for k in ("sample","reasons")}
    for wall,stamp,clock_problem in site.clock._wall_grid(2018,2026):
        month=f"{wall.year:04}-{wall.month:02}";record=months[month];hours=record["hours"]
        hours["wall_hours"]+=1
        if clock_problem:
            hours[clock_problem]+=1;continue
        phase="warm" if wall.year<=2022 else "deployment"
        hours["intended_hours"]+=1
        counts,problem=(None,"source_unavailable") if raw is None else site.prior.settle(native.get(wall),wall in mixed)
        if counts is not None:
            if None in counts:
                hours["incomplete_five_numeric"]+=1
                for k,x in zip(site.ROLES[1:],counts,strict=True):hours["unavailable_"+k]+=x is None
            else:
                hours["complete_five_numeric"]+=1
                hours["complete_five_mismatch" if problem else "complete_five_agree"]+=1
        pair=list(site.directional_pair(counts,problem))
        labels=[y for _,y,_,_ in pair];reasons=[why for _,_,why,_ in pair]
        for direction,y,why,number in pair:
            d=record[direction];d["intended"]+=1
            if y is None:d["missing"]+=1;d[why]+=1
            else:d["settled"]+=1;d["positive"]+=y;d["explicit_zero"]+=number==0
            for status,active in (("missing",y is None),("observed_zero",y is not None and number==0)):
                key=(phase,direction,status);prev=open_runs.get(key)
                if prev and (not active or stamp-prev["end"]!=site.clock.HOUR):runs.append(open_runs.pop(key));prev=None
                if active:
                    if prev:prev.update(end=stamp,hours=prev["hours"]+1)
                    else:open_runs[key]=dict(phase=phase,direction=direction,status=status,start=stamp,end=stamp,hours=1)
        north,south=labels
        presence=("both_missing","south_only","north_only","both_valid")[2*int(north is not None)+int(south is not None)]
        hours[presence]+=1
        if presence=="both_valid":record["complete_states"][str(north)+str(south)]+=1
        rows.append((stamp,north,south,*reasons))
        for phase_key in (phase,"all"):
            hashes[phase_key,"sample"].update(frame([stamp.isoformat(),bits(stamp),north,south]))
            hashes[phase_key,"reasons"].update(frame([stamp.isoformat(),north,south,*reasons]))
    runs.extend(open_runs.values())
    for row in runs:
        row["start"]=row["start"].isoformat();row["end"]=row["end"].isoformat()
    runs.sort(key=lambda r:(r["start"],r["direction"],r["status"]))
    phases=defaultdict(new_stats);years=defaultdict(new_stats)
    for m,rec in months.items():
        assert sum(rec["complete_states"].values())==rec["hours"]["both_valid"]
        assert rec["hours"]["intended_hours"]==sum(rec["hours"][k] for k in ("both_valid","north_only","south_only","both_missing"))
        for direction in DIRECTIONS:
            d=rec[direction];assert d["intended"]==d["settled"]+d["missing"] and d["missing"]==sum(d[k] for k in CAUSES)
        for scope in (phases["warm" if int(m[:4])<=2022 else "deployment"],years[m[:4]]):
            for key in rec:scope[key].update(rec[key])
    assert len(months)==96 and phases["warm"]["hours"]["intended_hours"]==43814 and phases["deployment"]["hours"]["intended_hours"]==26298
    run_summary={}
    for phase in phases:
        run_summary[phase]={}
        for direction in DIRECTIONS:
            run_summary[phase][direction]={}
            for status in ("missing","observed_zero"):
                group=[r for r in runs if (r["phase"],r["direction"],r["status"])==(phase,direction,status)]
                run_summary[phase][direction][status]=dict(runs=len(group),hours=sum(r["hours"] for r in group),
                                                longest=max(group,key=lambda e:e["hours"],default=None))
    coverage=dict(source_status=receipt["status"],source_lock_sha256=LOCK,evaluation_protocol_lock_sha256=receipt["evaluation_protocol_lock_sha256"],
                  raw_response_sha256=receipt.get("raw_response_sha256"),fields=FIELDS,transport=transport,months=months,years=years,phases=phases,
                  run_summary=run_summary,sample_sha256=hashes["all","sample"].hexdigest(),reasons_sha256=hashes["all","reasons"].hexdigest(),
                  phase_sample_sha256={p:hashes[p,"sample"].hexdigest() for p in phases},
                  phase_reasons_sha256={p:hashes[p,"reasons"].hexdigest() for p in phases})
    return rows,coverage,runs


def iter_stream():
    for stamp,north,south,_,_ in reconstruct()[0]:yield stamp,north,south


def iter_missingness():
    yield from reconstruct()[0]


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--write-ledgers",action="store_true")
    args=parser.parse_args();rows,coverage,runs=reconstruct()
    if args.write_ledgers:
        site.publish(HERE/"pair_reasons.csv.gz",site.csv_bytes(("timestamp","north_y","south_y","north_reason","south_reason"),
                     [(t.isoformat(),n,s,rn,rs) for t,n,s,rn,rs in rows if t.year>=2023]))
        cols=("phase","direction","status","start","end","hours")
        site.publish(HERE/"direction_runs.csv.gz",site.csv_bytes(cols,([r[k] for k in cols] for r in runs)))
    print(json.dumps(coverage,indent=2))
