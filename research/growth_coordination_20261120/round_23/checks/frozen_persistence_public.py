"""Price issued R23 field switches against their original frozen choices; no learner imports."""
import csv
import gzip
import hashlib
import json
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from time import perf_counter

import numpy as np


HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "evaluation"
SITES = {"fremont": ("65db-xm6k", "fremont_bridge_sb"), "thomas": ("t8i6-tipf", "pedestrian_northbound")}
PREFIX = {"G_prefix": "guarded", "U_prefix": "unguarded"}
ROLES = {"T":"nominee_tree","P":"parent_tree","I":"incumbent_tree"}
OFFSETS = np.array([-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5])
START, STOP = 24, 48


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def array_sha(values, dtype):
    return hashlib.sha256(np.asarray(values,dtype=dtype).tobytes()).hexdigest()


def csv_rows(path):
    with gzip.open(path,"rt",newline="") as f:
        yield from csv.DictReader(f)


def events(path):
    with gzip.open(path,"rt") as f:
        yield from map(json.loads,f)


def bits(ts):
    dt=datetime.fromisoformat(ts)
    return [dt.hour>=j for j in range(1,24)]+[dt.weekday()<5,dt.weekday()==5,dt.weekday()==6]


def project(tree, m, x):
    def leaf(node):
        if node[0]==0:
            return node[1]
        assert node[0]==1
        return np.where(x[:,node[1]],leaf(node[3]),leaf(node[2]))
    k=np.broadcast_to(leaf(tree),m.shape)
    out=m.copy(); use=k!=5
    num=m[use]*np.exp(OFFSETS[k[use]])
    out[use]=num/((1.-m[use])+num)
    return np.clip(out,np.nextafter(0.,1.),np.nextafter(1.,0.))


@dataclass
class Panel:
    month: str
    stamps: tuple
    base: np.ndarray
    bits: np.ndarray
    y: np.ndarray
    audit: np.ndarray
    actual: dict
    trees: dict

    def counts(self):
        return np.array([len(self.y), self.audit.sum(), (self.audit&(self.y==0)).sum(),
                         (self.audit&(self.y==1)).sum(), (self.audit&(self.y<0)).sum()],int)

    def losses(self,p):
        return np.array([math.fsum(-np.log1p(-p[self.audit&(self.y==0)])),
                         math.fsum(-np.log(p[self.audit&(self.y==1)]))])


def load_native(site, d):
    rid, field=SITES[site];src=EVAL/"source"/site;ex=json.loads((d/"execution_receipt.json").read_text())
    assert ex["status"]=="passed" and ex["site"]==site
    names=["commitments.jsonl.gz","bases.csv.gz","panels.csv.gz","issues.jsonl.gz","split_service.csv.gz"]
    pins={n:sha(d/n) for n in names}
    assert all(ex["sha256"][n]==p for n,p in pins.items())
    pins["execution_receipt.json"]=sha(d/"execution_receipt.json")
    pins["assessment.csv.gz"]=sha(src/"assessment.csv.gz")
    assessed = {r["timestamp"]: int(r[field]) if r[field] else -1 for r in csv_rows(src/"assessment.csv.gz")}
    commit={(r["clock"],r["origin"]):r for r in events(d/"commitments.jsonl.gz") if r["kind"]=="issue"}
    issued={(r["clock"],r["block"]):r for r in events(d/"issues.jsonl.gz") if r["kind"]=="issue" and r["block"]>=START}
    base=defaultdict(list); forecasts=defaultdict(list)
    for name,into,columns in [("bases.csv.gz",base,("m",)),("panels.csv.gz",forecasts,("m_guarded","m_unguarded"))]:
        for r in csv_rows(d/name):
            t=int(r["block"])
            if t>=START:
                assert r["scenario"]=="permanent"
                into[r["clock"],t].append((r["timestamp"],*[float(r[k]) for k in columns]))
    panels={};starts=defaultdict(dict)
    for key,v in base.items():
        c,t=key
        times,m=zip(*v); st,g,u=zip(*forecasts[key]);assert times==st
        m=np.array(m); x=np.array([bits(ts) for ts in times],bool)
        y=np.array([assessed[ts] for ts in times])
        audit=np.array([hashlib.sha256(("R23-A|"+rid+"|"+ts[:10]).encode()).digest()[0]<64 for ts in times])
        cm=commit[key]; ev=issued[key]
        assert array_sha(m,">f8")==cm["original_m_sha256"] and array_sha(x,"i1")==cm["features_sha256"]
        native=dict(guarded=np.array(g),unguarded=np.array(u))
        trees={a:ev["arms"][a]["tree"] for a in native}
        for a,p in native.items():
            assert array_sha(p,">f8")==cm["arm_m_sha256"][a] and np.array_equal(project(trees[a],m,x),p)
            review=ev["release"][a]["review"] if ev["release"][a] else None
            if not review or review["edit"]!="split" or review["terminal"]:
                continue
            gain,increment,refit=(review[k] for k in ("gain_ti","gain_tp","gain_pi"))
            assert math.isclose(gain,increment+refit,abs_tol=1e-9)
            role_p="P" if refit>=math.log(20) else "I"
            g_role="T" if gain>=math.log(20) and increment>=math.log(10) else role_p
            u_role="T" if gain>=math.log(20) else role_p
            assert (g_role,u_role)==tuple(review["dispositions"][k] for k in ("guarded","unguarded"))
            if g_role!=u_role:
                assert review["reason"]=="upper" and trees[a]==review[ROLES[review["decision_role"]]]
                order=next(k for k,v in PREFIX.items() if v==a)
                starts[c,order][t]=dict(origin=review["origin"],g_role=g_role,u_role=u_role,
                      g_tree=review[ROLES[g_role]],u_tree=review[ROLES[u_role]])
        panels[key]=Panel(ev["month"],times,m,x,y,audit,native,trees)
    assert len(panels)==48
    # Both first choices were priced in the native queued comparison even when only one served.
    first=defaultdict(list)
    for r in csv_rows(d/"split_service.csv.gz"):
        if r["arm"] not in PREFIX.values():
            continue
        order=next(k for k,v in PREFIX.items() if v==r["arm"])
        c,t=r["clock"],int(r["block"])
        item=starts[c,order].get(t)
        if item and int(r["origin"])==item["origin"]:
            first[c,order,t].append(r)
    for (c,order),by_t in starts.items():
        for t,item in by_t.items():
            pn=panels[c,t]; cols={"T":"m_tree","P":"m_parent","I":"m_inc"}
            rr=first[c,order,t];assert tuple(row["timestamp"] for row in rr)==pn.stamps
            for tag in ("g","u"):
                native=np.array([float(row[cols[item[tag+"_role"]]]) for row in rr])
                assert np.array_equal(project(item[tag+"_tree"],pn.base,pn.bits),native)
            assert np.array_equal([float(row["m_served"]) for row in rr],pn.actual[PREFIX[order]])
    return panels,starts,pins


def classes(a):
    return dict(quiet=float(a[0]),busy=float(a[1]),total=math.fsum(a))


def counts(a):
    return dict(zip(("hours","audit","quiet","busy","missing"),map(int,a),strict=True))


def compare(panels, starts, order, actual, validate=None):
    """Anchor the adjacent hybrids' class losses in the opposite native policy.

    actual maps changed (switch,target) pairs to two loss gains, quiet then busy.
    For G prefixes prev=U and curr=G. For U prefixes prev=G and curr=U.
    """
    anchors={t:pn.losses(pn.actual["unguarded" if order=="G_prefix" else "guarded"]) for t,pn in panels.items()}
    native_total=sum((pn.losses(pn.actual["unguarded"])-pn.losses(pn.actual["guarded"]) for pn in panels.values()),np.zeros(2))
    assert set(actual)=={(s,t) for s in starts for t in panels if t>=s}
    rows=[]; summaries={}; seen=set()
    bins=("first","second","third","near","later","full")
    costs=dict(projected_rows=0,held_function_losses=0)
    values=defaultdict(lambda: np.zeros(2)); count=defaultdict(lambda:np.zeros(5,int)); visits=Counter()
    for s,r in sorted(starts.items()):
        for t,pn in sorted(panels.items()):
            if t<s:continue
            fp={a:project(r[k],pn.base,pn.bits) for a,k in (("guarded","g_tree"),("unguarded","u_tree"))}
            fl_g=pn.losses(fp["guarded"]); fl_u=pn.losses(fp["unguarded"])
            gain=np.array(actual[s,t],float)
            if order=="G_prefix":
                n_u=anchors[t]; n_g=n_u-gain; anchors[t]=n_g
            else:
                n_g=anchors[t]; n_u=n_g+gain; anchors[t]=n_u
            if validate:
                validate(s,t,fp,n_g,n_u)
            if t==s:
                assert np.array_equal(fp[PREFIX[order]],pn.actual[PREFIX[order]])
                assert np.allclose(n_g,fl_g,atol=2e-10,rtol=0) and np.allclose(n_u,fl_u,atol=2e-10,rtol=0)
            fg=fl_u-fl_g
            vv=dict(native=gain,frozen=fg,adaptation=gain-fg,guarded_adaptation=fl_g-n_g,unguarded_adaptation=fl_u-n_u)
            assert np.allclose(vv["guarded_adaptation"]-vv["unguarded_adaptation"],vv["adaptation"],atol=2e-10,rtol=0)
            cc=pn.counts();age=t-s;seen.add(t)
            costs["projected_rows"]+=2*len(pn.y); costs["held_function_losses"]+=2*(int(cc[2])+int(cc[3]))
            rows.append(dict(switch=s,origin=r["origin"],target=t,months_after_switch=age,**counts(cc),**{k:classes(z) for k,z in vv.items()}))
            names=["full","near" if age<3 else "later"]
            if age<3:names.append(("first","second","third")[age])
            for group in names:
                visits[group]+=1;count[group]+=cc
                for k,z in vv.items(): values[group,k]+=z
    for t,pn in panels.items():
        assert np.allclose(anchors[t],pn.losses(pn.actual[PREFIX[order]]),atol=2e-10,rtol=0)
    for g in bins:
        c=counts(count[g]); n=c["quiet"]+c["busy"]
        summaries[g]=dict(panel_visits=visits[g],**c,**{k:classes(values[g,k]) for k in ("native","frozen","adaptation","guarded_adaptation","unguarded_adaptation")})
        summaries[g]["observed_native_gain_per_visit"]=math.fsum(values[g,"native"])/n if n else None
    assert np.allclose(values["full","native"],native_total,atol=3e-9,rtol=0)
    original=counts(sum((p.counts() for p in panels.values()),np.zeros(5,int)));n=original["quiet"]+original["busy"]
    for g in bins:
        for k in ("native","frozen","adaptation"):
            summaries[g][k]["per_original_known_held"]=summaries[g][k]["total"]/n if n else None
    unique=counts(sum((panels[t].counts() for t in seen),np.zeros(5,int)))
    return dict(authoritative_different_switches=len(starts),switches=starts,original=original,unique_suffix_hours=unique,
                original_gain=classes(native_total),unique_suffix_months=len(seen),summaries=summaries,work=costs,rows=rows)


def fixture():
    grid=np.array([[0],[1],[0],[1]],bool); m=np.array([.2,.4,.5,.7]); y=np.array([0,1,1,-1]); au=np.array([1,1,0,1],bool)
    before=[0,5]; after=[1,0,[0,4],[0,7]]; extra=[0,8]
    ps={}
    for t in range(4):
        g=after if t<2 else extra
        p=Panel(str(t),(),m,grid,y,au,{"guarded":project(g,m,grid),"unguarded":m}, {"guarded":g,"unguarded":before})
        ps[t]=p
    # A second divergent decision on the G history changes its two final issues.
    starts={0:dict(origin=-1,g_tree=after,u_tree=before),2:dict(origin=1,g_tree=extra,u_tree=after)}
    loss=lambda tr: ps[0].losses(project(tr,m,grid))
    d={(s,t):loss(r["u_tree"])-loss(r["g_tree"]) for s,r in starts.items() for t in ps if t>=s}
    g=compare(ps,starts,"G_prefix",d); assert g["summaries"]["later"]["panel_visits"]==1 and g["original"]["missing"]==4
    # On the U history there is only the first divergence; the common continuation adapts on t=2.
    u0={0:starts[0]}; du={(0,t):loss(before)-loss(after if t<2 else extra) for t in ps}
    u=compare(ps,u0,"U_prefix",du)
    assert abs(u["summaries"]["later"]["adaptation"]["total"])>1e-3
    z=Panel("empty",(),m,grid,np.full(4,-1),au,{"guarded":m,"unguarded":m},{"guarded":before,"unguarded":before})
    empty=compare({0:z},{},"G_prefix",{})
    assert empty["summaries"]["full"]["native"]["total"]==0 and empty["summaries"]["full"]["native"]["per_original_known_held"] is None
    return {"status":"passed","overlapping_suffixes":True,"both_orders":True,"zero_opportunities_and_zero_valid":True}


def save_results(cases, pins, elapsed):
    """Publish a compact case summary and all per-target, per-switch scores."""
    detail_path=HERE/"frozen_persistence_public.horizons.jsonl.gz"
    with gzip.open(detail_path,"wt") as f:
        for site,per_clock in cases.items():
            for clock,orders in per_clock.items():
                for order,case in orders.items():
                    for r in case.pop("rows"):
                        f.write(json.dumps(dict(site=site,clock=clock,order=order,**r),separators=(",",":"),allow_nan=False)+"\n")
    data=dict(protocol_sha256=sha(HERE/"frozen_persistence_protocol.md"),script_sha256=sha(Path(__file__)),
              source_sha256=pins,details_sha256=sha(detail_path),fixtures=fixture(),wall_seconds=elapsed,
              new_fits=0,new_hybrid_or_native_deployments=0,cases=cases)
    (HERE/"frozen_persistence_public.json").write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")
    return data


def adjudicate(site,clock,d,panels,decisions):
    prefix_path=d/"switches"/clock
    record=json.loads((prefix_path/"summary.json").read_text())
    assert record["site"]==site and record["clock"]==clock
    pins={n:sha(prefix_path/n) for n in ("summary.json","paths.json.gz","horizons.csv","switches.csv")}
    assert all(pins[n]==dg for n,dg in record["sha256"].items())
    with gzip.open(prefix_path/"paths.json.gz","rt") as f:
        paths=json.load(f)
    with (prefix_path/"horizons.csv").open() as f:
        h={(r["order"],int(r["switch"]),int(r["target"])):r for r in csv.DictReader(f)}
    assert len(h)==2*(STOP-START)*(STOP-START+1)//2
    cases={}
    for order,arm in PREFIX.items():
        opposite="unguarded" if arm=="guarded" else "guarded"
        path=paths["orders"][order]
        assert path["prefix_rule"]==arm and path["continuation_rule"]==opposite
        previous=list(paths["native"][opposite]["trees"])
        assert previous==[panels[t].trees[opposite] for t in panels]
        starts=decisions[clock,order];diff={};pair_trees={}
        for ix,e in enumerate(path["switches"]):
            s=START+ix
            assert e["issue_id"]==s and e["changed"]==(s in starts)
            if not e["changed"]:
                for t in range(s,STOP):
                    assert all(float(h[order,s,t][k])==0 for k in ("held_zero_gain","held_one_gain","held_gain"))
                continue
            first=starts[s]
            for key in ("g_tree","u_tree","g_role","u_role"):
                assert first[key]==e[key]
            after=e["suffix_trees"]
            assert len(after)==STOP-s
            for t in range(s,STOP):
                offset=t-s; row=h[order,s,t]
                g_tr,u_tr=(after[offset],previous[t-START]) if arm=="guarded" else (previous[t-START],after[offset])
                pair_trees[s,t]=(g_tr,u_tr)
                diff[s,t]=[float(row[k]) for k in ("held_zero_gain","held_one_gain")]
                assert all(diff[s,t][i]==e["metric_delta"][k][offset] for i,k in enumerate(("held_zero","held_one")))
                cc=panels[t].counts()
                assert (int(row["held_zero"]),int(row["held_one"]))==(cc[2],cc[3])
                if t==s:
                    assert (g_tr,u_tr)==(first["g_tree"],first["u_tree"])
            previous[ix:]=after
        assert previous==[panels[t].trees[arm] for t in panels]
        actual_evaluations=0
        def validate(s,t,frozen,n_g,n_u):
            nonlocal actual_evaluations
            pn=panels[t]
            for name,tr,loss in zip(("guarded","unguarded"),pair_trees[s,t],(n_g,n_u),strict=True):
                p=project(tr,pn.base,pn.bits)
                actual_evaluations+=len(p)
                assert np.allclose(pn.losses(p),loss,atol=2e-10,rtol=0)
                if t==s:assert np.array_equal(frozen[name],p)
        res=compare(panels,starts,order,diff,validate)
        for official,our in (("first3","near"),("later","later"),("sum","full")):
            for metric,label in (("held_zero","quiet"),("held_one","busy"),("held","total")):
                assert math.isclose(res["summaries"][our]["native"][label],
                    record["orders"][order]["metrics"][metric][official],abs_tol=2e-8)
        res["work"]["actual_neighboring_tree_projection_rows"]=actual_evaluations
        res["terminal_future_exposure"]=record["terminal_future_exposure"]
        res["unchanged_prefix_issues"]=len(path["switches"])-len(starts)
        cases[order]=res
    return cases,pins


def main():
    needed=[]
    for site in SITES:
        d=EVAL/site
        needed.extend(p for p in [d/"execution_receipt.json",*[d/"switches"/c/"summary.json" for c in ("delayed","prompt")]] if not p.exists())
    if needed:
        raise SystemExit("Awaiting sealed exports: "+", ".join(str(p.relative_to(EVAL)) for p in needed))
    start=perf_counter();fixture();cases={};pins={}
    src_lock=json.loads((EVAL/"source/source_verification.json").read_text())
    for site in SITES:
        d=EVAL/site;pans,decisions,original_pins=load_native(site,d)
        assert src_lock[site]["files_sha256"]["assessment.csv.gz"]==original_pins["assessment.csv.gz"]
        cases[site]={};pins[site]={"native":original_pins}
        for c in ("delayed","prompt"):
            pn={t:pans[c,t] for t in range(START,STOP)}
            cases[site][c],pins[site][c]=adjudicate(site,c,d,pn,decisions)
    result=save_results(cases,pins,perf_counter()-start)
    for site,clocks in result["cases"].items():
        for c,orders in clocks.items():
            for o,r in orders.items():
                print(site,c,o,r["authoritative_different_switches"],
                      [[round(r["summaries"][k][v]["total"],5) for v in ("native","frozen","adaptation")] for k in ("near","later")])


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture",action="store_true")
    if parser.parse_args().fixture:
        print(json.dumps(fixture()))
    else:
        main()
