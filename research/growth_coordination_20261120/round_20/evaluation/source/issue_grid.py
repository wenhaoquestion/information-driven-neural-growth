"""Build separate original-assessment and release-only files for the Elliott Bay continuation."""
import csv
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
OLD=HERE.parents[2]/"round_19/evaluation/source"
ROOT=HERE.parents[4]
LOCK="c113844643b880ec4cd60725b66248ceb9c18ed030bd2740db5f4b264ba8634a"
spec=importlib.util.spec_from_file_location("r19_elliott_bay_raw",OLD/"issue_grid.py")
original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
DIRS=("north","south")
HEADER=("timestamp",*DIRS,"north_reason","south_reason","north_count","south_count")
CATEGORIES=("neither","south_only","north_only","both")
HOUR=timedelta(hours=1)
CUT=datetime(2026,1,1)
END=datetime(2026,9,1)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_new(path,blob):
    if path.exists():
        if path.read_bytes()!=blob:raise ValueError(f"would overwrite different {path.name}")
    else:
        with path.open("xb") as f:f.write(blob)


def csv_bytes(header,rows):
    buf=io.StringIO(newline="");out=csv.writer(buf,lineterminator="\n");out.writerow(header);out.writerows(rows)
    return buf.getvalue().encode()


def dump(name,content):
    write_new(HERE/name,(json.dumps(content,indent=2,allow_nan=False)+"\n").encode())


def read_lock():
    raw=(HERE/"source_lock.json").read_bytes();lock=json.loads(raw)
    assert sha(raw)==LOCK
    for fn,h in lock["sha256"].items():assert sha((ROOT/fn).read_bytes())==h,fn
    return lock


def index_target(raw):
    groups=defaultdict(list);mixed=set();tokens=set();n=0
    reader=csv.reader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    if tuple(next(reader,()))!=original.FIELDS:raise ValueError("ordered six registered headers required")
    for row in reader:
        if len(row)!=6:raise ValueError("source row has wrong width")
        t=datetime.fromisoformat(row[0])
        if t.tzinfo is not None or not CUT<=t<END:raise ValueError("timestamp outside registered edition")
        n+=1;tokens.add(row[0]);w=t.replace(minute=0,second=0,microsecond=0)
        if w!=t or ("." in row[0] and row[0].partition(".")[2].strip("0")):mixed.add(w)
        else:groups[w].append(tuple(row[1:]))
    if n>=100000:raise ValueError("truncated City response")
    valid=[v for w,v in groups.items() if w not in mixed]
    return groups,mixed,dict(raw_records=n,distinct_timestamp_tokens=len(tokens),distinct_wall_hours=len(set(groups)|mixed),
        unsupported_wall_hours=len(mixed),native_repeated_wall_hours=sum(len(v)>1 for v in valid),
        exact_duplicate_native_rows=sum(len(v)-len(set(v)) for v in valid),conflicting_native_wall_hours=sum(len(set(v))>1 for v in valid))


def load_target():
    r=json.loads((HERE/"source_receipt.json").read_bytes())
    assert r["source_lock_sha256"]==LOCK and r["evaluation_protocol_lock_sha256"]==sha((HERE.parent/"protocol_lock.json").read_bytes())
    if r["status"]=="unavailable":return {},set(),None
    z=(HERE/r["preserved_file"]).read_bytes();raw=gzip.decompress(z)
    assert sha(z)==r["gzip_sha256"] and sha(raw)==r["raw_response_sha256"] and len(raw)==r["raw_response_bytes"]
    index=index_target(raw);assert index[2]["raw_records"]==r["source_records"]
    return index


def masks():
    day=CUT.date();mapping={}
    while day<END.date():
        text=day.isoformat();h=hashlib.sha256(("R20-public-outage|"+text).encode()).digest();b=h[0]
        mapping[text]=(h.hex(),b,"both" if b<64 else "north" if b<160 else "south")
        day+=timedelta(days=1)
    return mapping


def availability(labels):
    return CATEGORIES[2*int(labels[0] is not None)+int(labels[1] is not None)]


def build():
    lock=read_lock();history,receipt=original.read_raw()
    assert sha(history)==lock["warm_decoded_sha256"]
    warm=original.index(history);target=load_target();days=masks()
    assessment=[];feedback={s:[] for s in ("masked","natural")};periods=defaultdict(Counter)
    reason_hash=hashlib.sha256();sample_hash=hashlib.sha256()
    runs=[];active={}
    for wall,stamp,problem in original.site.clock._wall_grid(2018,2027):
        if wall>=END:break
        if problem:continue
        phase="warm" if wall<CUT else "target";native,mixed,transport=warm if phase=="warm" else target
        counts,why=(None,"source_unavailable") if transport is None else original.site.prior.settle(native.get(wall),wall in mixed)
        north,south=original.site.directional_pair(counts,why)
        labels=(north[1],south[1]);reasons=(north[2],south[2]);values=(north[3],south[3])
        ts=stamp.isoformat();day=ts[:10];mask=days[day][2] if phase=="target" else "both"
        masked=tuple(v if mask in ("both",d) else None for d,v in zip(DIRS,labels,strict=True))
        assessment.append((ts,*labels,*reasons,*values))
        feedback["natural"].append((ts,*labels));feedback["masked"].append((ts,*masked))
        if phase=="warm":
            sample_hash.update(original.frame([ts,original.bits(stamp),*labels]));reason_hash.update(original.frame([ts,*labels,*reasons]))
        items=Counter()
        items["intended"]=1;items["natural_"+availability(labels)]=1;items["masked_"+availability(masked)]=1;items["mask_exposes_"+mask]=1
        if counts is not None:
            if None in counts:items["incomplete_five_numeric"]=1
            else:items["complete_five_mismatch" if why else "complete_five_agree"]=1
        if None not in labels:items["state_"+str(labels[0])+str(labels[1])]=1
        for d,y,v,z,reason in zip(DIRS,labels,masked,values,reasons,strict=True):
            items[d+"_reason_"+reason]=1
            items[d+"_native_known"]+=y is not None;items[d+"_native_busy"]+=y==1
            items[d+"_native_zero_count"]+=z==0;items[d+"_visible_zero_count"]+=z==0 and v is not None
            items[d+"_masked_known"]+=v is not None;items[d+"_masked_busy"]+=v==1;items[d+"_withheld_known"]+=y is not None and v is None
            if phase=="target":
                for name,on in (("native_missing",y is None),("native_zero_count",z==0),("withheld_known",y is not None and v is None)):
                    key=(d,name);last=active.get(key)
                    if last and (not on or stamp-last["end"]!=HOUR):runs.append(active.pop(key));last=None
                    if on:
                        if last:last["end"]=stamp;last["hours"]+=1
                        else:active[key]=dict(direction=d,status=name,start=stamp,end=stamp,hours=1)
        for k in (phase,ts[:7]):periods[k].update(items)
    assert len(assessment)==75943 and periods["warm"]["intended"]==70112 and periods["target"]["intended"]==5831 and len(days)==243
    old_cov=json.loads((OLD/"coverage.json").read_bytes())
    assert reason_hash.hexdigest()==old_cov["reasons_sha256"] and sample_hash.hexdigest()==old_cov["sample_sha256"]
    runs.extend(active.values())
    for r in runs:r["start"]=r["start"].isoformat();r["end"]=r["end"].isoformat()
    runs.sort(key=lambda r:(r["start"],r["direction"],r["status"]))
    def store(name,head,rows):
        plain=csv_bytes(head,rows);blob=gzip.compress(plain,compresslevel=9,mtime=0) if name.endswith(".gz") else plain
        write_new(HERE/name,blob);return dict(bytes=len(blob),sha256=sha(blob),decoded_sha256=sha(plain),rows=len(rows))
    artifacts={"assessment.csv.gz":store("assessment.csv.gz",HEADER,assessment)}
    for key,rows in feedback.items():
        name="feedback_"+key+".csv.gz";artifacts[name]=store(name,HEADER[:3],rows)
    artifacts["day_mask.csv"]=store("day_mask.csv",("date","sha256","first_byte","exposed"),[(d,*s) for d,s in days.items()])
    fields=("direction","status","start","end","hours")
    artifacts["direction_runs.csv.gz"]=store("direction_runs.csv.gz",fields,[tuple(r[f] for f in fields) for r in runs])
    reread=csv_bytes(HEADER[:3],feedback["natural"][:70112]);assert reread==csv_bytes(HEADER[:3],feedback["masked"][:70112])
    cov=dict(scope="104 chronological months of exact physical Seattle hours.",periods=periods,original_warm_raw_sha256=sha(history),
        warm_reasons_sha256=reason_hash.hexdigest(),warm_sample_sha256=sample_hash.hexdigest(),identical_warm_feedback_csv_sha256=sha(reread),
        warm_transport=warm[2],target_transport=target[2],target_mask_days=Counter(x[2] for x in days.values()),artifacts=artifacts,
        longest_target_runs={d:{k:max((r for r in runs if r["direction"]==d and r["status"]==k),key=lambda r:r["hours"],default=None)
            for k in ("native_missing","native_zero_count","withheld_known")} for d in DIRS})
    dump("coverage.json",cov)
    return cov


if __name__=="__main__":build()
