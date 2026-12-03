"""Independently reprice original Round 24 field issues. No policy initialization, fitting, or replay."""
from collections import Counter, defaultdict
import csv
import gzip
from hashlib import file_digest, sha256
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
EVAL = HERE.parent/"evaluation"
OLD = HERE.parents[1]/"round_23"
SITE = {"fremont":("65db-xm6k","fremont_bridge_sb",2015,(4775,2574,2201,3)),
        "thomas":("t8i6-tipf","pedestrian_northbound",2024,(4125,1593,2532,0))}
C = ("delayed","prompt")
NEW = ("direct","global","staged","fixed_stump","fixed_pair","bank")
HIST = ("guarded","unguarded","root","immediate","base","pooled","month","rolling")
ARMS = NEW+HIST
KEY = ("scenario","clock","phase","block","month","issue_time","timestamp","cell")
STATES = ("00","10","01","11")
TOL = 1.e-8
reader_spec = importlib.util.spec_from_file_location("independent_field_raw_source",OLD/"checks/source_audit.py")
raw = importlib.util.module_from_spec(reader_spec)
reader_spec.loader.exec_module(raw)


def sha(p):
    with p.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()


def rows(p):
    with gzip.open(p,"rt",newline="") as f:
        yield from csv.DictReader(f)


def read(p):
    return json.loads(p.read_bytes())


def near(a,b):
    assert abs(a-b)<TOL,(a,b)


def p4(row,arm):
    return [float(row[f"p_{arm}_{s}"]) for s in STATES]


def source(site):
    source_file=raw.SITES[site][3]
    tree=raw.month_stats(site)
    published=raw.verify_outputs(site,tree)
    resource,field,start,reference=SITE[site]
    stamps=[r[0] for r in tree["arows"]]
    assert len(stamps)==len(set(stamps))==35056
    audit=np.array([int(s[:4])>=start and sha256(f"R23-A|{resource}|{s[:10]}".encode()).digest()[0]<64 for s in stamps])
    y=np.array([-1 if not r[1] else int(r[1]) for r in tree["arows"]],dtype=np.int8)
    cut=17516
    assert int(stamps[cut][:4])==start and len(stamps[cut:])==17540
    assert (audit.sum(),(audit&(y==1)).sum(),(audit&(y==0)).sum(),(y[cut:]<0).sum())==reference
    return stamps,audit,y,dict(source=sha(source_file),assessment=published["assessment.csv.gz"],
                               feedback=published["feedback.csv.gz"],mask=published["day_mask.csv"])


def join(site,only_inputs):
    ff=EVAL/site
    old=OLD/"evaluation"/site
    stamps,audit,y,hashes=source(site)
    r23=read(old/"execution_receipt.json")
    prev=old/"panels.csv.gz"
    assert r23["status"]=="passed" and r23["site"]==site and sha(prev)==r23["sha256"][prev.name]
    hashes["round_23_panels"]=sha(prev)
    originals={}
    fee=Counter()
    for c in C:
        p=EVAL/"source"/site/(c+".npz")
        hashes["input_"+c]=sha(p)
        with np.load(p,allow_pickle=False) as bank:
            assert bank["timestamp"].astype(str).tolist()==stamps
            b,q,starts=bank["b"],bank["bank_joint"],bank["start"]
            assert tuple([len(b),q.shape,len(starts)])==(35056,(35056,4),49)
            assert (starts[0],starts[24],starts[-1])==(0,17516,35056)
            originals[c]=(b,q,starts)
    new_path=ff/"panels.csv.gz"
    nf=None
    if not only_inputs:
        receipt=ff/"execution_receipt.json"
        if not receipt.is_file():
            raise FileNotFoundError(receipt)
        r24=read(receipt)
        assert r24["status"]=="passed" and r24["site"]==site and sha(new_path)==r24["sha256"][new_path.name]
        hashes.update(round_24_panels=sha(new_path),round_24_execution=sha(receipt))
        nf=iter(rows(new_path))
    ind=Counter()
    paths={c:np.empty((35056,len(ARMS)),dtype="f8") for c in C} if nf else {}
    for h in rows(prev):
        c=h["clock"];i=ind[c];ind[c]+=1
        assert h["timestamp"]==stamps[i] and h["scenario"]=="permanent"
        t=int(h["block"]);b,q,starts=originals[c]
        assert starts[t]<=i<starts[t+1]
        assert h["phase"]==("warm" if t<24 else "scored") and h["month"]==stamps[i][:7]
        assert h["issue_time"]==stamps[starts[t]]
        oh=float(h["m_bank"]);oq=p4(h,"bank")
        assert oh==b[i] and np.array_equal(oq,q[i])
        fee[c+"/"+h["phase"]+"_matched_r23_input_rows"]+=1
        if nf:
            n=next(nf)
            assert all(n[k]==h[k] for k in KEY)
            assert oh==float(n["m_bank"]) and np.array_equal(oq,p4(n,"bank"))
            vals=[float(n["m_"+a]) for a in NEW]+[float(h["m_"+a]) for a in HIST]
            for j,a in enumerate(NEW):
                joint=p4(n,a)
                assert 0<vals[j]<1 and abs(sum(joint)-1)<3e-13 and abs(joint[1]+joint[3]-vals[j])<3e-13
                if t<24:
                    assert vals[j]==oh and joint==oq
            paths[c][i]=vals
            fee[c+"/"+h["phase"]+"_matched_r24_output_rows"]+=1
    assert ind==dict.fromkeys(C,35056)
    if nf:
        assert next(nf,None) is None
    return dict(stamps=stamps[17516:],audit=audit[17516:],y=y[17516:],paths={c:v[17516:] for c,v in paths.items()},
                hashes=hashes,matched=dict(fee))


def prices(p,y,take):
    quiet=take & (y==0);busy=take & (y==1);missing=take & (y<0)
    zero=-np.log1p(-p);one=-np.log(p)
    absq=zero[quiet].sum(axis=0);absh=one[busy].sum(axis=0)
    abs_loss=absq+absh
    zero_diff=zero-zero[:,[0]];one_diff=one-one[:,[0]]
    qg=zero_diff[quiet].sum(axis=0);hg=one_diff[busy].sum(axis=0)
    gains=qg+hg
    abslo=np.minimum(zero[missing],one[missing]).sum(axis=0)+abs_loss
    abshi=np.maximum(zero[missing],one[missing]).sum(axis=0)+abs_loss
    lo=np.minimum(zero_diff[missing],one_diff[missing]).sum(axis=0)+gains
    hi=np.maximum(zero_diff[missing],one_diff[missing]).sum(axis=0)+gains
    n=int(quiet.sum()+busy.sum())
    assert n and np.max(abs(abs_loss-abs_loss[0]-gains))<TOL
    out=dict(intended=int(take.sum()),known=n,busy=int(busy.sum()),quiet=int(quiet.sum()),missing=int(missing.sum()),policies={})
    for i,a in enumerate(ARMS):
        out["policies"][a]=dict(loss=float(abs_loss[i]),quiet_loss=float(absq[i]),busy_loss=float(absh[i]),
                                loss_bounds=[float(abslo[i]),float(abshi[i])],rank=1+int((abs_loss<abs_loss[i]).sum()),
                                comparator_minus_direct=float(gains[i]),gain_per_known=float(gains[i]/n),
                                quiet_gain=float(qg[i]),busy_gain=float(hg[i]),gain_bounds=[float(lo[i]),float(hi[i])])
    out["best_r23"]=[a for a in ("bank",*HIST) if out["policies"][a]["loss"]==min(out["policies"][k]["loss"] for k in ("bank",*HIST))]
    out["best_historical_calendar"]=[a for a in ("base","month","pooled","rolling") if out["policies"][a]["loss"]==min(out["policies"][k]["loss"] for k in ("base","month","pooled","rolling"))]
    return out


def allocate(stamps,p,y,audit,field):
    months=defaultdict(list)
    for i,s in enumerate(stamps):
        months[s[:7]].append(i)
    if len(months)!=24:
        raise ValueError("24 monthly budgets required")
    tie=[sha256(("BGT-R15-allocation-v1|"+s+"|"+field).encode()).digest() for s in stamps]
    # Schedules use only issue-time probabilities, timestamp hashes and the fixed budget.
    choices=defaultdict(list); rank={}
    for month,indices in months.items():
        for j,a in enumerate(ARMS):
            ids=sorted(indices,key=lambda i:(-p[i,j],tie[i],stamps[i],field))[:len(indices)//10]
            choices[a].extend(ids)
            rank[month,a]=tuple(stamps[i] for i in ids)
    selected=np.zeros((len(stamps),len(ARMS)),dtype=np.int8)
    for j,a in enumerate(ARMS):
        selected[choices[a],j]=1
    assert np.all(selected.sum(axis=0)==1746)
    out={}
    for name,take in (("all",np.ones(len(stamps),bool)),("withheld",audit)):
        unknown=take & (y<0)
        observed=take & (y==1)
        absolute=selected[observed].sum(axis=0)
        hits=selected-selected[:,[0]]   # comparator minus direct
        changes=(-hits)[observed].sum(axis=0)
        lo=changes+np.minimum(0,-hits[unknown]).sum(axis=0)
        hi=changes+np.maximum(0,-hits[unknown]).sum(axis=0)
        out[name]={}
        for i,a in enumerate(ARMS):
            inds=selected[:,i].astype(bool)&take
            out[name][a]=dict(selections=int(inds.sum()),known_selections=int((inds&(y>=0)).sum()),
                             observed_busy_hits=int(absolute[i]),absolute_hit_bounds=[int(absolute[i]),int(absolute[i]+inds[unknown].sum())],
                             shared_selections_with_direct=int((inds&selected[:,0].astype(bool)).sum()),
                             direct_minus_comparator_hits=int(changes[i]),paired_hit_bounds=[int(lo[i]),int(hi[i])])
    return out,rank


def verify_schedule(file,digest,rank,arms,field,y,stamps):
    assert sha(file)==digest
    index={s:i for i,s in enumerate(stamps)}
    counters=Counter()
    for r in rows(file):
        if r["design"]!="a" or r["arm"] not in arms:
            continue
        c,m,a=r["clock"],r["month"],r["arm"]
        s=r["timestamp"];j=int(r["rank"])-1
        assert j==counters[c,m,a] and s==rank[c][m,a][j] and r["direction"]==field
        counters[c,m,a]+=1
        actual=y[index[s]]
        assert r["observed_hit"]==("" if actual<0 else str(int(actual)))
    for c in C:
        for k,seq in rank[c].items():
            if k[1] in arms:
                assert counters[c,*k]==len(seq)
    return sum(counters.values())


def verify_report(out,doc,arms):
    for clock,cohorts in out["clocks"].items():
        official=doc["scenarios"]["permanent"]["clocks"][clock]["all"]
        if "direct" in official["arms"]:
            assert all("direct_vs_"+a in official["comparisons"] for a in ARMS[1:])
        for scope,prices_ in cohorts["scores"].items():
            for a in arms:
                r=prices_["policies"][a];z=official["arms"][a]["a"][scope]
                assert (prices_["known"],prices_["missing"])==(z["valid"],z["missing"])
                if "direct" in official["arms"]:
                    assert r["rank"]==z["rank"]
                assert (prices_["busy"],prices_["quiet"])==(z["by_class"]["busy"]["n"],z["by_class"]["quiet"]["n"])
                for sk,tk in (("loss","observed_nats"),("quiet_loss","quiet"),("busy_loss","busy")):
                    v=z[tk] if sk=="loss" else z["by_class"][tk]["nats"]
                    near(r[sk],v)
                for j,k in enumerate(("lower_nats","upper_nats")):
                    near(r["loss_bounds"][j],z[k])
                if a!="direct" and "direct_vs_"+a in official["comparisons"]:
                    z=official["comparisons"]["direct_vs_"+a]["a"][scope]
                    for k,l in (("comparator_minus_direct","observed_nats"),("gain_per_known","nats_per_valid")):
                        near(r[k],z[l])
                    near(r["quiet_gain"],z["by_class"]["quiet"]["nats"])
                    near(r["busy_gain"],z["by_class"]["busy"]["nats"])
                    for j,k in enumerate(("lower_nats","upper_nats")):
                        near(r["gain_bounds"][j],z[k])
        for a in arms:
            r=cohorts["busy_hour_schedules"]["all"][a];z=official["arms"][a]["schedules"]["a"]["all"]
            assert (r["selections"],r["known_selections"],r["observed_busy_hits"])==(z["shifts"],z["valid_shifts"],z["observed_hits"])
            assert r["absolute_hit_bounds"]==[z["identified_hits"],z["possible_hits"]]
            if a!="direct" and "direct_vs_"+a in official["comparisons"]:
                z=official["comparisons"]["direct_vs_"+a]["schedules"]["a"]
                assert r["direct_minus_comparator_hits"]==z["additive_observed_hit_gain"]
                assert r["paired_hit_bounds"]==[z["lower"],z["upper"]]


def site_report(name):
    data=join(name,False)
    stamps,audit,y=data["stamps"],data["audit"],data["y"]
    s=SITE[name]
    out=dict(site=name,field=s[1],clock_exposure="Same issue-hour grid on both clocks",hashes=data["hashes"],matched_banks=data["matched"],clocks={})
    ranks={}
    for c,p in data["paths"].items():
        cuts={"all":np.ones(len(y),bool),"withheld":audit,"nonwithheld":~audit}
        g={k:prices(p,y,t) for k,t in cuts.items()}
        acts,ranks[c]=allocate(stamps,p,y,audit,s[1])
        months={}
        for month in sorted(set(t[:7] for t in stamps)):
            ids=np.fromiter((t[:7]==month for t in stamps),bool)
            pp=prices(p,y,ids&audit)
            months[month]={**{k:pp[k] for k in ("known","busy","quiet","missing")},
                           **{k:pp["policies"]["global"][k] for k in ("comparator_minus_direct","quiet_gain","busy_gain","gain_bounds")}}
        for key in ("comparator_minus_direct","quiet_gain","busy_gain"):
            near(sum(m[key] for m in months.values()),g["withheld"]["policies"]["global"][key])
        out["clocks"][c]=dict(scores=g,busy_hour_schedules=acts,monthly_primary=months)
    old=OLD/"evaluation"/name
    old_doc=read(old/"results.json")
    new=EVAL/name
    assert old_doc["original_panel_sha256"]==out["hashes"]["round_23_panels"]
    verify_report(out,old_doc,("bank",*HIST))
    out["verified_r23_A_schedules"]=verify_schedule(old/"schedule.csv.gz",old_doc["schedule.csv.gz"]["sha256"],ranks,("bank",*HIST),s[1],y,stamps)
    if (new/"schedule_costs.json").is_file():
        new_doc=read(new/"results.json")
        assert new_doc["original_panel_sha256"]==out["hashes"]["round_24_panels"]
        verify_report(out,new_doc,ARMS)
        out["verified_r24_A_schedules"]=verify_schedule(new/"schedule.csv.gz",new_doc["schedule.csv.gz"]["sha256"],ranks,ARMS,s[1],y,stamps)
        out["hashes"]["round_24_results"]=sha(new/"results.json")
    out["round_24_official_scores_and_schedules_checked"]=("verified_r24_A_schedules" in out)
    return out


if __name__=="__main__":
    if "--input-only" in sys.argv:
        for site in SITE:
            print(site,join(site,True)["matched"],flush=True)
    else:
        required=[EVAL/site/"execution_receipt.json" for site in SITE]
        if missing:=[p for p in required if not p.is_file()]:
            raise SystemExit("Waiting for sealed issues: "+", ".join(str(p) for p in missing))
        results={site:site_report(site) for site in SITE}
        path=HERE/"primary_field.json"
        path.write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
        for name,r in results.items():
            for clock,c in r["clocks"].items():
                held=c["scores"]["withheld"]
                print(name,clock,held["policies"]["global"]["comparator_minus_direct"],held["best_r23"])
