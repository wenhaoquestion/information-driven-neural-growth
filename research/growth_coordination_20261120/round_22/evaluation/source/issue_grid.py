"""Build the permanent-outage learner tape and physically separate A/B assessment from preserved native counts."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[4]
OLD=HERE.parents[2]/"round_19/evaluation/source/issue_grid.py"
spec=importlib.util.spec_from_file_location("prior_seattle_dates_and_counts",OLD)
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
FIELDS=("date","chief_sealth_trl_north_of_thistle_total","ped_north","ped_south","bike_north","bike_south")
START=datetime(2014,1,1)
CUT=datetime(2017,1,1)
END=datetime(2021,1,1)
DIRS=("north","south")
HOUR=timedelta(hours=1)
ASSESS=("timestamp","north","south","north_reason","south_reason","north_count","south_count")
FEEDBACK=ASSESS[:3]
SCENARIOS=("permanent",)


def sha(b):return hashlib.sha256(b).hexdigest()


def store(name,b):
    path=HERE/name
    if path.exists():
        if path.read_bytes()!=b:raise ValueError(f"existing {name} differs from reconstruction")
    else:
        with path.open("xb") as f:f.write(b)


def store_json(name,value):store(name,(json.dumps(value,indent=2,allow_nan=False)+"\n").encode())


def encode(fields,rows):
    s=io.StringIO(newline="");w=csv.writer(s,lineterminator="\n");w.writerow(fields);w.writerows(rows)
    return s.getvalue().encode()


def write_csv(name,fields,rows):
    raw=encode(fields,rows);b=gzip.compress(raw,mtime=0) if name.endswith(".gz") else raw
    store(name,b)
    return dict(rows=len(rows),bytes=len(b),sha256=sha(b),decoded_sha256=sha(raw))


def index(body):
    groups=defaultdict(list);mixed=set();tokens=set();n=0
    reader=csv.reader(io.StringIO(body.decode("utf-8-sig"),newline=""))
    if tuple(next(reader,()))!=FIELDS:raise ValueError("registered ordered six fields required")
    for row in reader:
        if len(row)!=6:raise ValueError("six source tokens required")
        t=datetime.fromisoformat(row[0])
        if t.tzinfo is not None or not START<=t<END:raise ValueError("timestamp outside registered bounds")
        n+=1;tokens.add(row[0]);w=t.replace(minute=0,second=0,microsecond=0)
        if w!=t or ("." in row[0] and row[0].partition(".")[2].strip("0")):mixed.add(w)
        else:groups[w].append(tuple(row[1:]))
    if n>=100000:raise ValueError("source response capped")
    ok=[rows for wall,rows in groups.items() if wall not in mixed]
    return groups,mixed,dict(raw_rows=n,distinct_timestamp_tokens=len(tokens),distinct_wall_hours=len(set(groups)|mixed),
        unsupported_wall_hours=len(mixed),repeated_wall_hours=sum(len(r)>1 for r in ok),exact_duplicate_rows=sum(len(r)-len(set(r)) for r in ok),
        conflicting_wall_hours=sum(len(set(r))>1 for r in ok))


def edition():
    r=json.loads((HERE/"source_receipt.json").read_bytes());reg=(HERE/"source_lock.json").read_bytes()
    assert sha(reg)==r["source_lock_sha256"] and sha((HERE.parent/"protocol_lock.json").read_bytes())==r["evaluation_protocol_lock_sha256"]
    for file,h in json.loads(reg)["sha256"].items():assert sha((PROJECT/file).read_bytes())==h,file
    if r["status"]=="unavailable":return {},set(),None
    z=(HERE/r["preserved_file"]).read_bytes();raw=gzip.decompress(z)
    assert sha(z)==r["gzip_sha256"] and sha(raw)==r["raw_response_sha256"] and len(raw)==r["raw_response_bytes"]
    parts=index(raw);assert parts[2]["raw_rows"]==r["source_records"]
    return parts


def day_mask():
    out={};d=CUT.date()
    while d<END.date():
        text=d.isoformat();h=hashlib.sha256(("R22-north-audit|"+text).encode("utf-8")).digest()
        out[text]=(h.hex(),h[0],int(h[0]<64));d+=timedelta(days=1)
    return out


def presence(pair):
    return ("neither","south_only","north_only","both")[2*int(pair[0] is not None)+int(pair[1] is not None)]


def build():
    groups,mixed,transport=edition();dates=day_mask();assess=[];tapes={s:[] for s in SCENARIOS}
    runs=[];opened={};periods=defaultdict(Counter)
    for wall,ts,problem in old.site.clock._wall_grid(START.year,END.year):
        month=wall.strftime("%Y-%m");phase="warm" if wall<CUT else "target";stat=Counter(wall_hours=1)
        if problem:stat[problem]=1
        else:
            iso=ts.isoformat();cut=bool(dates[iso[:10]][2]) if phase=="target" else False
            counts,why=(None,"source_unavailable") if transport is None else old.site.prior.settle(groups.get(wall),wall in mixed)
            results=list(old.site.directional_pair(counts,why));vals=[t[3] for t in results];labels=tuple(t[1] for t in results);reasons=[t[2] for t in results]
            assess.append((iso,*labels,*reasons,*vals))
            north,south=labels;releases={s:(None if cut else north,None if phase=="target" else south) for s in SCENARIOS}
            stat["intended"]=1;stat["source_"+presence(labels)]=1
            if counts is not None:stat["incomplete_five" if None in counts else "complete_five_mismatch" if why else "complete_five_agree"]=1
            if None not in labels:stat["source_state_"+str(north)+str(south)]=1
            stat["north_audit_slots"]+=cut
            if cut and north is not None:
                stat["north_audit_positive" if north else "north_audit_negative"]=1;stat["north_audit_recorded_zero"]+=vals[0]==0
            for d,val,y,reason in zip(DIRS,vals,labels,reasons):
                stat[d+"_reason_"+reason]=1;stat[d+"_native_known"]+=y is not None
                stat[d+"_native_busy"]+=y==1;stat[d+"_recorded_zero"]+=val==0
            for s,visible in releases.items():
                tapes[s].append((iso,*visible));stat[s+"_"+presence(visible)]=1
                if None not in visible:stat[s+"_discordant"]+=visible[0]!=visible[1]
                for i,d in enumerate(DIRS):
                    stat[s+"_"+d+"_withheld_known"]+=labels[i] is not None and visible[i] is None
                    stat[s+"_"+d+"_visible_zero"]+=vals[i]==0 and visible[i] is not None
            for i,d in enumerate(DIRS):
                for flag,active in (("native_missing",labels[i] is None),("recorded_zero",vals[i]==0)):
                    key=(phase,d,flag);prior=opened.get(key)
                    if prior and (not active or ts-prior["end"]!=HOUR):runs.append(opened.pop(key));prior=None
                    if active:
                        if prior is None:opened[key]=dict(phase=phase,direction=d,status=flag,start=ts,end=ts,hours=1)
                        else:prior["end"]=ts;prior["hours"]+=1
        for k in (month,month[:4],phase):periods[k].update(stat)
    assert len(assess)==61354 and len(dates)==1461 and periods["warm"]["intended"]==26298 and periods["target"]["intended"]==35056
    runs.extend(opened.values())
    for r in runs:r["start"]=r["start"].isoformat();r["end"]=r["end"].isoformat()
    runs.sort(key=lambda r:(r["start"],r["direction"],r["status"]))
    files={"assessment.csv.gz":write_csv("assessment.csv.gz",ASSESS,assess)}
    for sc,rows in tapes.items():
        name=f"feedback_{sc}.csv.gz";files[name]=write_csv(name,FEEDBACK,rows)
    name="day_mask.csv";files[name]=write_csv(name,("date","sha256","first_byte","north_held_out"),[(date,*v) for date,v in dates.items()])
    name="direction_runs.csv.gz";keys=("phase","direction","status","start","end","hours");files[name]=write_csv(name,keys,[tuple(r[k] for k in keys) for r in runs])
    assert tapes["permanent"][:26298]==[row[:3] for row in assess[:26298]]
    summary={phase:{d:{a:max((r for r in runs if (r["phase"],r["direction"],r["status"])==(phase,d,a)),key=lambda r:r["hours"],default=None)
               for a in ("native_missing","recorded_zero")} for d in DIRS} for phase in ("warm","target")}
    obj=dict(source_transport=transport,periods=periods,files=files,north_holdout_days=sum(v[2] for v in dates.values()),dates=len(dates),
             warm_full_native_feedback_sha256=sha(encode(FEEDBACK,tapes["permanent"][:26298])),longest_runs=summary)
    store_json("coverage.json",obj);return obj


if __name__=="__main__":build()
