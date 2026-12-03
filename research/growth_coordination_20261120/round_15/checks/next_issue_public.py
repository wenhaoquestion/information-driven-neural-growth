"""Score four decisions at the same standard-gate reviews without running any policy."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np


HERE=Path(__file__).resolve().parent
EVALUATION=HERE.parent/"evaluation"
RULES=("standard","stricter","incremental_no_fallback","incremental_fallback")
ARM=dict(zip(RULES,("joint","strict","no_fallback","separate")))
DIRS=("northbound","southbound")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def direction_bits(stamp,direction):
    dow=stamp.weekday()
    bits=[stamp.hour>=i for i in range(1,24)]+[dow<5,dow==5,dow==6,direction=="northbound"]
    return [1 if b else -1 for b in bits]


def choose(gains,n):
    st,sk,kt=(gains[k] for k in ("S_to_T","S_to_K","K_to_T"))
    if abs(st-sk-kt)>1e-8:
        raise ValueError("Validation gains do not telescope")
    if not n: return dict.fromkeys(RULES,"S")
    joint=st>=math.log(10)
    stronger=st>=math.log(20)
    add=stronger and kt>=math.log(10)
    return dict(zip(RULES,("T" if joint else "S","T" if stronger else "S",
                           "T" if add else "S","T" if add else "K" if sk>=math.log(20) else "S")))


def effective(origin,lag,last):
    return origin+lag if origin+lag<=last else None


@dataclass
class Panel:
    month:str
    stamp:list
    direction:np.ndarray
    q:np.ndarray
    y:np.ndarray
    probabilities:dict
    shadows:dict

    def __post_init__(self):
        if not np.all((self.q>0)&(self.q<1)) or not set(self.direction)<=set(DIRS) or not set(self.y)<=set((-1,0,1)):
            raise ValueError("Invalid panel probabilities, direction or labels")
        pairs=defaultdict(set)
        self.z=[]
        for s,d in zip(self.stamp,self.direction,strict=True):
            t=datetime.fromisoformat(s)
            if t.strftime("%Y-%m")!=self.month or t.utcoffset() is None or d in pairs[s]:
                raise ValueError("Duplicate or nonlocal target-direction")
            pairs[s].add(d)
            self.z.append(direction_bits(t,d))
        if any(v!=set(DIRS) for v in pairs.values()):
            raise ValueError("Issued hour missing one of its two predictions")
        self.z=np.array(self.z,dtype=np.int8)
        self.h=np.log(self.q)-np.log1p(-self.q)

    def state(self,state,entries):
        z=self.h.copy()
        for eid in state:
            i,j,d=entries[eid]
            z+=d*self.z[:,i]*self.z[:,j]
        p=1/(1+np.exp(-z))
        valid=self.y>=0
        loss=np.zeros(len(p))
        loss[valid]=np.logaddexp(0.,(1-2*self.y[valid])*z[valid])
        return p,loss


def inspect_validation(panel,s,t,entries):
    k=tuple(sorted(set(s)&set(t)))
    if len(set(s)-set(t))!=1 or len(set(t)-set(s))!=1:
        raise ValueError("Expected a single replacement")
    states=dict(S=s,T=t,K=k)
    values={key:panel.state(v,entries) for key,v in states.items()}
    losses={key:math.fsum(v[1]) for key,v in values.items()}
    gains={"S_to_T":losses["S"]-losses["T"],"S_to_K":losses["S"]-losses["K"],
           "K_to_T":losses["K"]-losses["T"]}
    decisions=choose(gains,int((panel.y>=0).sum()))
    return states,values,gains,decisions


def measure(panel,states,decisions,entries,tag=None):
    if panel is None:
        return {d:dict(issued=0,valid=0,missing=0,events=0,rule_losses=dict.fromkeys(RULES,0.),
                       delta_vs_standard=dict.fromkeys(RULES,0.),different_forecasts=dict.fromkeys(RULES,0))
                for d in ("combined",*DIRS)}
    issued={k:panel.state(v,entries) for k,v in states.items()}
    basep,baseloss=issued[decisions["standard"]]
    if tag is not None:
        if float(np.max(abs(basep-panel.probabilities[tag])))>2e-13:
            raise ValueError("Next issue differs from standard gate's reconstructed choice")
    result={}
    for d in ("combined",*DIRS):
        index=np.ones(len(basep),dtype=bool) if d=="combined" else panel.direction==d
        valid=index & (panel.y>=0)
        losses={}
        diff={}
        different={}
        for mode,v in decisions.items():
            p,loss=issued[v]
            losses[mode]=math.fsum(loss[valid])
            diff[mode]=math.fsum((loss-baseloss)[valid])
            different[mode]=int(np.count_nonzero(abs(p[index]-basep[index])>1e-12))
        result[d]=dict(issued=int(index.sum()),valid=int(valid.sum()),missing=int(index.sum()-valid.sum()),
                       events=int(panel.y[valid].sum()),rule_losses=losses,
                       delta_vs_standard=diff,different_forecasts=different)
    for mode in RULES:
        if abs(result["combined"]["delta_vs_standard"][mode]-sum(result[d]["delta_vs_standard"][mode] for d in DIRS))>1e-9:
            raise ValueError("Directional losses do not sum")
    return result


def fixture():
    # A replacement on one physical pair drops the old coefficient from K.
    entries=[None,[0,26,.5],[0,26,1.]]
    def panel(month,labels,base=.5):
        stamp=[f"2024-{month:02d}-01T{h//2+1:02d}:00:00-08:00" for h in range(len(labels))]
        ds=np.array((list(DIRS)*len(labels))[:len(labels)])
        return Panel(f"2024-{month:02d}",stamp,ds,np.full(len(labels),base),np.array(labels),{}, {})
    reviewed=panel(1,[0,1]*10)
    states,_,g,decisions=inspect_validation(reviewed,(2,),(1,),entries)
    assert states["K"]==() and list(decisions.values())==["T","T","S","K"]
    next_block=panel(3,[1,-1,-1,0,0,1],.25)
    totals=measure(next_block,states,decisions,entries)
    assert totals["combined"]["issued"]==6 and totals["combined"]["valid"]==4
    assert totals["northbound"]["valid"]==totals["southbound"]["valid"]==2
    assert totals["combined"]["delta_vs_standard"]["incremental_fallback"]!=0
    missing=panel(3,[-1,-1])
    assert measure(missing,states,decisions,entries)["combined"]["valid"]==0
    assert measure(None,states,decisions,entries)["combined"]["issued"]==0
    assert effective(0,2,2)==2 and effective(1,2,2) is None and effective(1,1,2)==2
    assert set(choose(g,0).values())=={"S"}
    threshold_only=choose({"S_to_T":2.5,"S_to_K":.1,"K_to_T":2.4},1)
    assert list(threshold_only.values())==["T","S","S","S"]
    rescue=choose({"S_to_T":1.,"S_to_K":4.,"K_to_T":-3.},1)
    assert list(rescue.values())==["S","S","S","K"]
    assert len(set(choose({"S_to_T":7.,"S_to_K":3.,"K_to_T":4.},1).values()))==1
    return dict(scope="synthetic fixture only",same_pair_states=states,valid_gains=g,
                decisions=decisions,first_effective_issue=totals,strict_threshold_case=threshold_only,
                fallback_without_standard_approval=rescue,missing_and_terminal_checks="passed")


def convert(v):
    if isinstance(v,dict): return {str(k):convert(x) for k,x in v.items()}
    if isinstance(v,(tuple,list)): return [convert(x) for x in v]
    if isinstance(v,np.generic): return v.item()
    return v


def load():
    lock=json.loads((HERE/"next_issue_public_lock.json").read_text())
    assert lock["sha256"]["checks/next_issue_public_protocol.md"]==sha(HERE/"next_issue_public_protocol.md")
    receipt=EVALUATION/"execution_receipt.json"
    seal=json.loads(receipt.read_text())
    names=("panels.csv.gz","issues.jsonl.gz","domain.json")
    actual={n:sha(EVALUATION/n) for n in names}
    if (any(h!=seal["sha256"][n] for n,h in actual.items()) or seal["identical_passes"]!=3
            or seal["analysis_status"]!="registered_2023_2024_burke_gilman_directional"
            or seal["protocol_lock_sha256"]!=sha(EVALUATION/"protocol_lock.json")
            or seal["implementation_lock_sha256"]!=sha(EVALUATION/"implementation_lock.json")):
        raise ValueError("Incomplete or mismatched public execution receipt")
    with gzip.open(EVALUATION/"issues.jsonl.gz","rt") as f:
        records=[json.loads(line) for line in f]
    domain=json.loads((EVALUATION/"domain.json").read_text())
    assert len(domain["predicates"])==27 and domain["predicates"][-1]=="northbound"
    entries=domain["entries"]
    assert len(entries)==381 and entries[0] is None
    panels=defaultdict(dict)
    with gzip.open(EVALUATION/"panels.csv.gz","rt",newline="") as f:
        for (c,t),rowgroup in itertools.groupby(csv.DictReader(f),lambda r:(r["clock"],int(r["block"]))):
            group=list(rowgroup)
            if group[0]["phase"]!="scored":continue
            cols=group[0].keys()
            q=np.array([float(r["p_base"]) for r in group])
            y=np.array([int(r["y"]) if r["y"] else -1 for r in group])
            dirs={"north":"northbound","south":"southbound",**{d:d for d in DIRS}}
            ds=np.array([dirs[r["direction"]] for r in group])
            p={a:np.array([float(r["p_"+a]) for r in group]) for a in ARM.values()}
            # The standard gate issues S, T and audit-only K; blanks mean no review opened here.
            shadows={k:np.array([float(r[k]) if r[k] else np.nan for r in group])
                     for k in cols if k in ("shadow_joint","cut_joint","cut_separate","cut_no_fallback")}
            assert "shadow_joint" in shadows
            assert t not in panels[c]
            panels[c][t]=Panel(group[0]["month"],[r["timestamp"] for r in group],ds,q,y,p,shadows)
    for c,blocks in panels.items():
        assert len(blocks)==24 and sum(len(b.q) for b in blocks.values())==35080
    assert set(panels)=={"delayed","prompt"}
    for t,b in panels["delayed"].items():
        a=panels["prompt"][t]
        assert b.stamp==a.stamp and np.array_equal(b.direction,a.direction) and np.array_equal(b.y,a.y)
    return {"execution_receipt_sha256":sha(receipt),**actual},records,entries,panels


def indicators(decisions,valid):
    st,strict,no,fb=[decisions[k] for k in RULES]
    return dict(all_four_agree=len(set(decisions.values()))==1,
                standard_retains_incumbent=st=="S",standard_selects_challenger=st=="T",
                stricter_threshold_veto=st=="T" and strict=="S",
                incremental_veto_of_strict_acceptance=strict=="T" and no=="S",
                fallback_deletion=fb=="K",fallback_while_standard_keeps_S=fb=="K" and st=="S",
                veto_retaining_S=st=="T" and fb=="S",empty_validation=valid==0)


def summarize(rows):
    result={}
    for d in ("combined",*DIRS):
        a=[v["next_issue"][d] for v in rows]
        result[d]={k:sum(x[k] for x in a) for k in ("issued","valid","missing","events")}
        result[d].update({k:{mode:math.fsum(x[k][mode] for x in a) for mode in RULES}
                          for k in ("rule_losses","delta_vs_standard")})
        result[d]["different_forecasts"]={mode:sum(x["different_forecasts"][mode] for x in a) for mode in RULES}
    return result


def census(p):
    result={}
    for d in ("combined",*DIRS):
        mask=np.ones(len(p.q),dtype=bool) if d=="combined" else p.direction==d
        valid=mask&(p.y>=0)
        result[d]={"issued":int(mask.sum()),"valid":int(valid.sum()),"events":int(p.y[valid].sum())}
    return result


def full_paths(blocks):
    total={}
    for d in ("combined",*DIRS):
        losses={r:[] for r in RULES}
        valid_count=issued=0
        for p in blocks.values():
            mask=np.ones(len(p.q),dtype=bool) if d=="combined" else p.direction==d
            issued+=int(mask.sum())
            mask &= p.y>=0
            y=p.y[mask]
            valid_count+=len(y)
            for mode,arm in ARM.items():
                v=p.probabilities[arm][mask]
                losses[mode].append(math.fsum(np.where(y,-np.log(v),-np.log1p(-v))))
        cumulative={m:math.fsum(v) for m,v in losses.items()}
        total[d]=dict(issued=issued,valid=valid_count,rule_losses=cumulative,
                      delta_vs_standard={m:v-cumulative["standard"] for m,v in cumulative.items()})
    return total


def inspect_clock(clock,records,entries,blocks):
    lag={"delayed":2,"prompt":1}[clock]
    issues={r["block"]:r for r in records if r["kind"]=="issue" and r["phase"]=="scored"}
    assert set(issues)==set(blocks)
    closes={}
    for r in records:
        review=(r["release"]["joint"] or {}).get("review")
        if review:
            origin=review["block_id"]
            assert origin not in closes and origin in issues
            closes[origin]=(r,review)
    last=max(issues); effective_used=set(); total_errors=defaultdict(float)
    opportunities=[]; types=Counter(); all_issues=[]
    for origin,issue in sorted(issues.items()):
        arm=issue["arms"]["joint"]
        s=tuple(arm["served_state"]);nominee=arm["nominee_state"];b=blocks[origin]
        assert (origin in closes)==(nominee is not None)
        status="no_nomination"
        if nominee is not None:
            t=tuple(nominee)
            rec,rev=closes[origin];status=rev["proposed_action"]
            assert tuple(rev["incumbent_state"])==s and tuple(rev["challenger_state"])==t
        types[status]+=1
        all_issues.append(dict(origin=origin,month=b.month,standard_opportunity=status,exposure=census(b)))
        if status!="replace": continue
        states,values,gains,decisions=inspect_validation(b,s,t,entries)
        assert tuple(rev["cut_state"])==states["K"] and rev["valid_count"]==int((b.y>=0).sum())
        assert rev["decision_branch"]==decisions["standard"]
        for key,col in (("S_to_T","gain_st"),("S_to_K","gain_sk"),("K_to_T","gain_kt")):
            error=abs(rev[col]-gains[key])
            if error>1e-8:raise ValueError("Invalid sealed validation gain")
            total_errors["validation_gain"]=max(total_errors["validation_gain"],error)
        checks=[("S",b.probabilities["joint"]),("T",b.shadows["shadow_joint"])]
        checked_cut=[]
        for arm_name in ("joint","separate","no_fallback"):
            name="cut_"+arm_name
            if name not in b.shadows:continue
            evidence=issue["arms"][arm_name]
            ch=evidence["nominee_state"]
            if ch is None:continue
            common=tuple(sorted(set(evidence["served_state"]) & set(ch)))
            if common==states["K"] and np.isfinite(b.shadows[name]).all():
                checks.append(("K",b.shadows[name]));checked_cut.append(arm_name)
        for key,stored in checks:
            err=float(np.max(abs(values[key][0]-stored)))
            if not err<2e-13:raise ValueError("Invalid incumbent/challenger/common sealed probability")
            total_errors["validation_probability"]=max(total_errors["validation_probability"],err)
        target=effective(origin,lag,last)
        assert (target is None)==rev["terminal"]
        if target is not None:
            assert target==rec["block"] and target not in effective_used and rec["kind"]=="issue"
            effective_used.add(target)
            actual=tuple(issues[target]["arms"]["joint"]["served_state"])
            assert actual==states[decisions["standard"]]
            p=blocks[target]
            err=float(np.max(abs(p.state(actual,entries)[0]-p.probabilities["joint"])))
            total_errors["next_standard_probability"]=max(total_errors["next_standard_probability"],err)
        else:
            assert rec["kind"]=="terminal"
            p=None
        follow=measure(p,states,decisions,entries,"joint" if p is not None else None)
        opportunities.append(dict(origin=origin,validation_month=b.month,states=states,
                                  same_pair=rev["same_pair"],validation=census(b),validation_gain=gains,
                                  direct_K_probability_crosscheck_arms=checked_cut,
                                  choice=decisions,classification=indicators(decisions,rev["valid_count"]),
                                  terminal=rev["terminal"],effective_block=target,
                                  effective_month=p.month if p is not None else None,next_issue=follow))
    by_class={k:[o for o in opportunities if o["classification"][k]] for k in
              indicators(dict.fromkeys(RULES,"S"),0)}
    by_year={str(y):[o for o in opportunities if (o["effective_month"] or "").startswith(str(y))] for y in (2023,2024)}
    return dict(all_scored_issues=all_issues,standard_issue_counts=dict(types),
                replacements=opportunities,replacement_count=len(opportunities),
                terminal_count=sum(o["terminal"] for o in opportunities),mapped_months=len(effective_used),
                no_valid_next_month=sum(o["effective_month"] is not None and not o["next_issue"]["combined"]["valid"] for o in opportunities),
                next_issue_totals=summarize(opportunities),by_effective_year={k:summarize(v) for k,v in by_year.items()},
                by_overlapping_classification={k:{"review_count":len(v),"next_issue":summarize(v)} for k,v in by_class.items()},
                actual_full_path_totals=full_paths(blocks),largest_reconstruction_errors=total_errors)


def run():
    pins,records,entries,panels=load()
    return dict(scope="Burke-Gilman directional 2023–2024 retrospective monthly release scenarios",pins=pins,
                code_sha256=sha(Path(__file__)),protocol_sha256=sha(HERE/"next_issue_public_protocol.md"),
                clocks={c:inspect_clock(c,[r for r in records if r["clock"]==c],entries,b) for c,b in panels.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture",action="store_true")
    args=parser.parse_args()
    if args.fixture:
        x=fixture()
        x["code_sha256"]=sha(Path(__file__))
        target=HERE/"next_issue_public_fixture.json"
    else:
        x=run()
        target=HERE/"next_issue_public_results.json"
    target.write_text(json.dumps(convert(x),indent=2,allow_nan=False)+"\n")
    print("PASS",target.name)
