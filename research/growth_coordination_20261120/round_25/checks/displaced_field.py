"""Score previously fitted, displaced field nominees on the factual domain-direct histories."""
import csv
import gzip
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from time import perf_counter

import numpy as np


HERE=Path(__file__).resolve().parent
EVAL=HERE.parent/"evaluation"
SITES={"broadway":("nb","sb","j4vh-b42a","R25-A"),"fremont":("fremont_bridge_sb","fremont_bridge_nb","65db-xm6k","R23-A")}
GRID=np.array([-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5])
COMPARE={"ti":("I","T"),"tr":("R","T"),"ts0":("S0","T"),"ts1":("S1","T"),"ri":("I","R")}


def sha(path):
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()


def csv_rows(path):
    with gzip.open(path,"rt",newline="") as f:yield from csv.DictReader(f)


def json_rows(path):
    with gzip.open(path,"rt") as f:yield from map(json.loads,f)


def canon(state):
    return (tuple(state[0]),tuple(state[1]))


def bval(v):
    return -1 if v=="" else int(v)


def features(ts):
    dt=datetime.fromisoformat(ts)
    return [dt.hour>=i for i in range(1,24)]+[dt.weekday()<5,dt.weekday()==5,dt.weekday()==6]


def probability(state,base,x):
    fs,offsets=state
    code=np.zeros(len(base),np.int8)
    for j in fs:code=2*code+x[:,j]
    k=np.asarray(offsets)[code]
    assert np.all((k>=0)&(k<len(GRID)))
    p=base.copy();use=k!=5
    scaled=base[use]*np.exp(GRID[k[use]])
    p[use]=scaled/((1.-base[use])+scaled)
    return np.clip(p,np.nextafter(0.,1.),np.nextafter(1.,0.))


def role_set(rank,nominee):
    rs={"I":canon(rank["incumbent_state"]),"R":canon(rank["refit_state"])}
    if nominee is not None:
        rs["T"]=canon(nominee)
        if not rs["I"][0] and len(rs["T"][0])==2:
            stumps={r["features"][0]:canon(r["state"]) for r in rank["candidates"] if r["eligible"] and len(r["features"])==1}
            for j,feature in enumerate(rs["T"][0]):
                rs["S"+str(j)]=stumps[feature]
    return rs


def gate(loss):
    gains={k:(loss[a]-loss[b] if a in loss and b in loss else None) for k,(a,b) in COMPARE.items()}
    veto=[k for k in ("ti","tr","ts0","ts1") if gains[k] is not None and gains[k]<(math.log(20) if k=="ti" else math.log(10))]
    action="T" if gains["ti"] is not None and not veto else ("R" if gains["ri"]>=math.log(20) else "I")
    return action,veto,gains


def loss(p,y):
    return float(-np.log1p(-p[y==0]).sum())+float(-np.log(p[y==1]).sum())


def fixture():
    x=np.array([[0,0],[1,0],[1,1]],np.int8);b=np.array([.4,.6,.2])
    tr=((0,1),(3,5,5,9))
    p=probability(tr,b,x); assert p[0]<b[0] and p[1]==b[1] and p[2]>b[2]
    domain={"I":25.,"R":20.,"T":18.,"S0":23.,"S1":22.}
    old=dict(domain,T=16.);assert gate(domain)[:2]==("R",["tr"]) and gate(old)[:2]==("T",[])
    return "PASS"


def native(site):
    d=EVAL/site;src=EVAL/"source"/site
    receipt=json.loads((d/"execution_receipt.json").read_bytes())
    pins={k:sha(d/k) for k in ("bases.csv.gz","panels.csv.gz","issues.jsonl.gz","commitments.jsonl.gz","confirmations.csv.gz")}
    assert all(receipt["sha256"][n]==dg for n,dg in pins.items())
    src_receipt=json.loads((EVAL/"source/source_verification.json").read_bytes())[site]
    for name in ("feedback.csv.gz","assessment.csv.gz"):
        pins["source/"+name]=sha(src/name)
        assert pins["source/"+name]==src_receipt["files_sha256"][name]
    pins["execution_receipt.json"]=sha(d/"execution_receipt.json")
    a,b,rid,salt=SITES[site]
    assessment={r["timestamp"]:bval(r[a]) for r in csv_rows(src/"assessment.csv.gz")}
    feedback={r["timestamp"]:(bval(r[a]),bval(r[b])) for r in csv_rows(src/"feedback.csv.gz")}
    commits={(r["clock"],r["kind"],r["block"]):r for r in json_rows(d/"commitments.jsonl.gz")}
    iss={}; rel={}; closes={}
    for r in json_rows(d/"issues.jsonl.gz"):
        clk,t=r["clock"],r["block"]
        v=r["arms"]["domain_direct"]
        if r["kind"]=="issue":iss[clk,t]=v
        else:
            rel[clk,t]=v
            if v["review"]:closes[clk,v["review"]["origin"]]=v["review"]
    bases=defaultdict(list);issued=defaultdict(list);shadows=defaultdict(list)
    for r in csv_rows(d/"bases.csv.gz"):bases[r["clock"],int(r["block"])].append((r["timestamp"],float(r["b"])))
    for r in csv_rows(d/"panels.csv.gz"):
        issued[r["clock"],int(r["block"])].append((r["timestamp"],float(r["m_bank"]),float(r["m_domain_direct"]),
                              *[float(r["p_domain_direct_"+v]) for v in ("00","10","01","11")]))
    for r in csv_rows(d/"confirmations.csv.gz"):
        if r["arm"]=="domain_direct":shadows[r["clock"],int(r["block"]),r["role"]].append((r["timestamp"],int(r["review_origin"]),float(r["m"])))
    panels={}
    for (clk,t),r in bases.items():
        times,bb=zip(*r);ts,b2,pp,*q=zip(*issued[clk,t]);base=np.array(bb);p=np.array(pp)
        assert ts==times and np.array_equal(base,b2)
        x=np.array([features(st) for st in ts],np.int8);f=np.array([feedback[st] for st in ts],np.int8)
        y=np.array([assessment[st] for st in ts],np.int8)
        mask=np.array([t>=24 and hashlib.sha256((salt+"|"+rid+"|"+st[:10]).encode()).digest()[0]<64 for st in ts])
        assert np.array_equal(f[:,0],np.where(mask,-1,y))
        assert hashlib.sha256(x.tobytes()).hexdigest()==commits[clk,"issue",t]["features_sha256"]
        assert hashlib.sha256(f.tobytes()).hexdigest()==commits[clk,"release",t]["feedback_sha256"]
        h=hashlib.sha256(np.array(q,dtype=">f8").T.copy().tobytes());h.update(p.astype(">f8").tobytes())
        assert h.hexdigest()==commits[clk,"issue",t]["sha256"]["domain_direct"]
        assert np.array_equal(p,probability(canon(iss[clk,t]["state"]),base,x))
        panels[clk,t]=dict(stamps=times,x=x,base=base,issued=p,y=y,known=f[:,0],audit=mask)
    return panels,iss,rel,closes,shadows,pins


def summarize(panels,iss,rel,closes,shadows,clk,delay):
    openings=[]; total=Counter(); reachable=Counter(); gains=Counter(); all_cost=Counter(); eligible_cost=Counter()
    for t in range(24,48):
        p=panels[clk,t];target=p["y"][p["audit"]]
        total.update(dict(intended=len(target),quiet=int((target==0).sum()),busy=int((target==1).sum()),missing=int((target<0).sum())))
    for s in range(24,48,3+delay):
        rank=iss[clk,s]["ranking"];nom=rank["comparison"];current=role_set(rank,nom["domain_state"]);old=role_set(rank,nom["four_cell_state"])
        assert rank["history_block_ids"]==list(range(s-delay-3,s-delay+1))
        assert {k:canon(v) for k,v in rank["role_states"].items()}==current
        displaced="T" in old and "T" in current and old["T"]!=current["T"]
        added=set(old.values())-set(current.values()) if displaced else set()
        all_states=set(current.values())|added
        cumulative={state:0. for state in all_states}
        review=closes[clk,s]
        used=review["issued_issue_ids"];assert used==list(range(s,min(s+4,48)))
        detail=dict(origin=s,month=panels[clk,s]["stamps"][0][:7],history=rank["history_block_ids"],
                    domain_roles=current,original_roles=old,displaced=displaced,exposure=len(used),terminal=review["terminal"],
                    additional_unique_states=len(added),stages=[])
        w=Counter()
        for t in used:
            p=panels[clk,t];base=p["base"]; vectors={k:probability(k,base,p["x"]) for k in all_states}
            stage=rel[clk,t]["progress"];assert stage["origin"]==s
            assert stage["known_a_count"]==int((p["known"]>=0).sum())
            stage_loss={k:loss(v,p["known"]) for k,v in vectors.items()}
            for k,v in current.items():
                st,orig,arr=zip(*shadows[clk,t,k])
                assert tuple(st)==p["stamps"] and set(orig)=={s} and np.array_equal(vectors[v],arr)
                assert math.isclose(stage_loss[v],stage["role_losses"][k],abs_tol=2e-10)
            for state,value in stage_loss.items():cumulative[state]+=value
            if displaced:
                w.update(dict(review_issues=1,additional_state_vectors=len(added),additional_probability_values=len(added)*len(base),
                              additional_known_A_losses=len(added)*stage["known_a_count"],extra_role_references=len(old)-2))
            detail["stages"].append(dict(issue=t,valid_A=stage["known_a_count"],
                domain={a:stage_loss[k] for a,k in current.items()},original={a:stage_loss[k] for a,k in old.items()} if displaced else None))
        def decision(roles):
            sums={a:cumulative[k] for a,k in roles.items()}
            action,veto,metrics=gate(sums)
            return dict(action=action,vetoes=veto,gains=metrics,losses=sums)
        actual_decision=decision(current)
        for name,v in actual_decision["gains"].items():
            if v is None:assert review["gains"][name] is None
            else:assert math.isclose(v,review["gains"][name],abs_tol=3e-10)
        full=len(used)==4
        if full:
            assert actual_decision["action"]==review["decision_role"] and actual_decision["vetoes"]==review["vetoes"]
        else:assert review["decision_role"]=="censored"
        can_serve=full and not review["terminal"];effective=s+3+delay if can_serve else None
        alt=decision(old) if displaced and full else None
        detail.update(factual_decision=actual_decision if full else None,original_decision=alt,
                      effective_issue=effective,extra_cost=dict(w),first_service=None)
        all_cost.update(w)
        detail["backup_qualifies"]=bool(displaced and full and actual_decision["action"]!="T" and alt["action"]=="T")
        if can_serve:
            p=panels[clk,effective];action=current[actual_decision["action"]]
            assert action==canon(iss[clk,effective]["state"]) and np.array_equal(probability(action,p["base"],p["x"]),p["issued"])
            if displaced:eligible_cost.update(w)
            if detail["backup_qualifies"]:
                t=p["audit"];y=p["y"]; ps=p["issued"];pb=probability(old["T"],p["base"],p["x"])
                z=np.log1p(-pb)-np.log1p(-ps);o=np.log(pb)-np.log(ps);unc=t&(y<0)
                gz=math.fsum(z[t&(y==0)]);go=math.fsum(o[t&(y==1)])
                counter=dict(intended=int(t.sum()),quiet=int((t&(y==0)).sum()),busy=int((t&(y==1)).sum()),missing=int(unc.sum()))
                val=dict(quiet=gz,busy=go,total=gz+go,lower=gz+go+math.fsum(np.minimum(z[unc],o[unc])),
                         upper=gz+go+math.fsum(np.maximum(z[unc],o[unc])))
                losses=dict(factual=loss(ps[t],y[t]),backup=loss(pb[t],y[t]))
                assert math.isclose(val["total"],losses["factual"]-losses["backup"],abs_tol=2e-10)
                detail["first_service"]=dict(issue=effective,month=p["stamps"][0][:7],counts=counter,gains=val,
                                             losses=losses,extra_prediction_values=len(ps))
                reachable.update(counter);gains.update(val)
        openings.append(detail)
    for cost in (all_cost,eligible_cost):
        for key in ("review_issues","additional_state_vectors","additional_probability_values","additional_known_A_losses","extra_role_references"):
            cost.setdefault(key,0)
    for k in ("intended","quiet","busy","missing"):reachable.setdefault(k,0)
    for k in ("quiet","busy","total","lower","upper"):gains.setdefault(k,0.)
    orig_n=total["quiet"]+total["busy"];n=reachable["quiet"]+reachable["busy"]
    return dict(openings=openings,counts=dict(all=len(openings),different_nominees=sum(r["displaced"] for r in openings),
        different_with_effective_service=sum(r["displaced"] and r["effective_issue"] is not None for r in openings),
        qualifying_backup_with_future_service=sum(r["first_service"] is not None for r in openings),
        qualifying_backup_without_future_service=sum(r["backup_qualifies"] and r["effective_issue"] is None for r in openings),
        partial_reviews=sum(r["exposure"]<4 for r in openings),terminal_reviews=sum(r["terminal"] for r in openings)),
        original_audit=dict(total),reached_audit=dict(reachable),outside_reached={k:total[k]-reachable[k] for k in total},
        first_issue_gains=dict(gains),nats_per_original_valid=gains["total"]/orig_n if orig_n else None,
        nats_per_reached_valid=gains["total"]/n if n else None,extra_work_all_displaced=dict(all_cost),
        extra_work_future_service_eligible=dict(eligible_cost))


def main():
    start=perf_counter();fixture();records={};pins={}
    for site in SITES:
        bundles=native(site);pins[site]=bundles[-1]
        records[site]={c:summarize(*bundles[:-1],c,d) for c,d in (("delayed",2),("prompt",1))}
    output=dict(protocol_sha256=sha(HERE/"displaced_protocol.md"),script_sha256=sha(Path(__file__)),
                source_sha256=pins,fixture=fixture(),new_model_fits=0,new_deployments=0,elapsed_seconds=perf_counter()-start,cases=records)
    (HERE/"displaced_field.json").write_text(json.dumps(output,indent=2,allow_nan=False)+"\n")
    for site,cs in records.items():
        for c,r in cs.items():print(site,c,r["counts"],r["first_issue_gains"],r["reached_audit"])


if __name__=="__main__":
    main()
