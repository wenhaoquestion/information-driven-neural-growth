"""Package only already-issued calendar/bank inputs and a separate original first-due feedback tape."""
from collections import defaultdict
import csv
from datetime import datetime,timezone
import gzip
import hashlib
import io
from itertools import groupby
import json
from pathlib import Path
import resource
import sys
from time import perf_counter,process_time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import FIELDS, load_inputs

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
OLD=HERE.parents[2]/"round_23/evaluation"
LOCK="15d647136dd9ff2dc306a14c622cf45ae069e91b59b4e636d1c574aae87367bf"
SITES={"fremont":("65db-xm6k","fremont_bridge_sb","fremont_bridge_nb"),"thomas":("t8i6-tipf","pedestrian_northbound","pedestrian_southbound")}
CONTROL=("guarded","unguarded","bank","root","immediate","base","pooled","month","rolling")
STATE=("00","10","01","11")
BITS=tuple(f"hour>={j}" for j in range(1,24))+("weekday","Saturday","Sunday")
sha=lambda v:hashlib.sha256(v).hexdigest()
native_hash=lambda a:sha(np.asarray(a,dtype=">f8",order="C").tobytes())


def put(path,blob):
    if path.exists():
        if path.read_bytes()!=blob:raise ValueError(f"changed sealed file {path}")
    else:
        with path.open("xb") as f:f.write(blob)


def doc(path,data):put(path,(json.dumps(data,indent=2,allow_nan=False)+"\n").encode())


def read_original(site):
    src=OLD/site
    tags=defaultdict(dict);releases=defaultdict(dict)
    with gzip.open(src/"commitments.jsonl.gz","rt") as f:
        last=defaultdict(lambda:"0"*64)
        for line in f:
            row=json.loads(line);c=row["clock"];canonical=row.copy()
            ch=canonical.pop("sha256")
            assert row["previous"]==last[c] and sha(json.dumps(canonical,separators=(",",":"),sort_keys=True).encode())==ch
            last[c]=ch
            dest=tags if row["kind"]=="issue" else releases
            t=row["origin"];assert t not in dest[c]
            dest[c][t]=row
    with gzip.open(OLD/"source"/site/"feedback.csv.gz","rt",newline="") as f:
        rd=csv.DictReader(f);fields=SITES[site][1:]
        assert rd.fieldnames==["timestamp",*fields]
        feed={r["timestamp"]:tuple(-1 if not r[k] else int(r[k]) for k in fields) for r in rd}
    assert len(feed)==35056
    put(HERE/site/"feedback.csv.gz",(OLD/"source"/site/"feedback.csv.gz").read_bytes())
    return tags,releases,feed


def extract(site):
    src=OLD/site
    domain=json.loads((src/"domain.json").read_text())
    assert tuple(domain["fields"])==SITES[site][1:] and tuple(domain["predicates"])==BITS and tuple(domain["arms"])==CONTROL
    assert tuple(domain["state_order"])==STATE
    tags,releases,feed=read_original(site)
    arrays=defaultdict(lambda:{k:[] for k in FIELDS}); receipts=defaultdict(list)
    with gzip.open(src/"panels.csv.gz","rt",newline="") as p,gzip.open(src/"bases.csv.gz","rt",newline="") as q:
        both=zip(csv.DictReader(p),csv.DictReader(q),strict=True)
        key=lambda z:(z[0]["clock"],int(z[0]["block"]))
        for (clock,t),group in groupby(both,key):
            base,raw=map(list,zip(*group))
            h=tags[clock][t];r=releases[clock][t];data=arrays[clock];n=len(base)
            assert t==len(data["start"]) and n==h["rows"]==r["rows"]
            data["start"].append(n)
            stamps=[row["timestamp"] for row in base];month=stamps[0][:7]
            assert all((row["clock"],int(row["block"]),row["scenario"],row["timestamp"])==(clock,t,"permanent",s) for row,s in zip(raw,stamps,strict=True))
            assert all((row["phase"],row["month"],row["scenario"])==("warm" if t<24 else "scored",month,"permanent") for row in base)
            local=list(map(datetime.fromisoformat,stamps)); assert all(dt.tzinfo for dt in local)
            hour=np.array([u.hour for u in local]);wd=np.array([u.weekday() for u in local])
            x=np.column_stack((hour[:,None]>=np.arange(1,24),wd<5,wd==5,wd==6)).astype("i1")
            assert all(int(row["cell"])==3*u.hour+max(0,u.weekday()-4) for row,u in zip(base,local,strict=True))
            aux=np.array([[float(row["q"+s]) for s in STATE] for row in raw]);m=np.array([float(row["m"]) for row in raw])
            assert sha(x.tobytes())==h["features_sha256"] and native_hash(aux)==h["original_q_sha256"] and native_hash(m)==h["original_m_sha256"]
            bank,joint=None,None
            for arm in CONTROL:
                a=np.array([float(row["m_"+arm]) for row in base])
                j=np.array([[float(row["p_"+arm+"_"+s]) for s in STATE] for row in base])
                assert np.all((a>0)&(a<1)) and np.max(abs(j.sum(axis=1)-1))<1e-12 and np.max(abs(j[:,1]+j[:,3]-a))<1e-13
                assert native_hash(a)==h["arm_m_sha256"][arm] and native_hash(j)==h["arm_sha256"][arm]
                if arm=="base":assert np.array_equal(a,m)
                if arm=="bank":bank,joint=a,j
            if t<24:
                assert np.array_equal(bank,m) and h["arm_sha256"]["base"]==native_hash(joint)
            y=np.array([feed[s] for s in stamps],dtype="i1")
            assert sha(y.tobytes())==r["feedback_sha256"] and sha((y>=0).astype("u1").tobytes())==r["mask_sha256"]
            if t>=24:
                assert np.all(y[:,1]==-1)
                held=np.array([hashlib.sha256(f"R23-A|{SITES[site][0]}|{s[:10]}".encode()).digest()[0]<64 for s in stamps])
                assert np.all(y[held,0]==-1)
            assert r["terminal"]==(t+(2 if clock=="delayed" else 1)>=48)
            for k,v in (("timestamp",np.array(stamps,dtype="S25")),("x",x),("q",aux),("m",m),("b",bank),("bank_joint",joint)):data[k].append(v)
            receipts[clock].append(dict(block=t,month=month,rows=n,phase="warm" if t<24 else "scored",
                input_sha256={k:h[k] for k in ("original_q_sha256","original_m_sha256","features_sha256","panel_sha256")},
                marginal_sha256=h["arm_m_sha256"],joint_sha256=h["arm_sha256"],feedback_sha256=r["feedback_sha256"],mask_sha256=r["mask_sha256"],
                issue_chain_sha256=h["sha256"],release_chain_sha256=r["sha256"]))
    for clock,data in arrays.items():
        data["start"]=np.array([0,*np.cumsum(data["start"])],dtype="i4")
        for k in FIELDS[1:]:data[k]=np.concatenate(data[k])
        buf=io.BytesIO();np.savez_compressed(buf,**data)
        name=HERE/site/(clock+".npz");put(name,buf.getvalue())
        check=load_inputs(name)
        assert all(np.array_equal(data[k],check[k]) for k in FIELDS)
        assert list(data["timestamp"].astype(str))==list(feed)
        for sl,phase in ((slice(None,17516),"warm"),(slice(17516,None),"scored")):
            receipts[clock].append(dict(phase=phase,rows=len(data["b"][sl]),bank_marginal_sha256=native_hash(data["b"][sl]),bank_joint_sha256=native_hash(data["bank_joint"][sl])))
    doc(HERE/site/"issue_commitments.json",dict(site=site,resource=SITES[site][0],fields=SITES[site][1:],predicate_ids=BITS,state_order=STATE,clocks=receipts))


def main():
    start=perf_counter();cpu=process_time()
    seal=(HERE/"source_lock.json").read_bytes();assert sha(seal)==LOCK
    for k,v in json.loads(seal)["sha256"].items():assert sha((ROOT/k).read_bytes())==v,k
    for site in SITES:extract(site)
    print(json.dumps(dict(process_wall_seconds=perf_counter()-start,process_cpu_seconds=process_time()-cpu,process_maxrss_native_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,platform=sys.platform)))

if __name__=="__main__":main()
