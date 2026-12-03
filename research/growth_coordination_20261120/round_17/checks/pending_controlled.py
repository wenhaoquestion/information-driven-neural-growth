"""Compare archived fitted-H8 shadows, active H8 incumbents and immediate fitted forecasts."""

from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
from time import perf_counter

import numpy as np


HERE=Path(__file__).resolve().parent
DATA=HERE.parent/"prototype"/"results"
COMPARISONS=(("immediate","nominee"),("immediate","incumbent"),("nominee","incumbent"))
GROUPS=("subsequent","used","discarded")
CLASSES=("opening","subsequent_used","subsequent_discarded","cap_wait","eligible_no_nominee")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def block_scores(ps,y,valid,theta,issues):
    y,valid,theta=(v[issues] for v in (y,valid,theta))
    ps={k:v[issues] for k,v in ps.items()}
    assert all(np.all((p>0)&(p<1)) for p in ps.values())
    logs={k:(-np.log1p(-p),-np.log(p)) for k,p in ps.items()}
    losses={k:np.where(y==1,l1,l0) for k,(l0,l1) in logs.items()}
    expected={k:(1-theta)*l0+theta*l1 for k,(l0,l1) in logs.items()}
    result=dict(panels=int(issues.sum()),valid=int(valid.sum()),missing=int((~valid).sum()),issued=int(valid.size),
                absolute_nats={k:float(l[valid].sum()) for k,l in losses.items()},comparisons={})
    for a,b in COMPARISONS:
        d0,d1=[x-z for x,z in zip(logs[a],logs[b])]
        mask_missing=~valid
        d=float((losses[a]-losses[b])[valid].sum())
        lower=d+float(np.minimum(d0,d1)[mask_missing].sum())
        upper=d+float(np.maximum(d0,d1)[mask_missing].sum())
        equal=ps[a]==ps[b]
        result["comparisons"][a+"_minus_"+b]=dict(observed=d,expected=float((expected[a]-expected[b])[valid].sum()),
                lower=lower,upper=upper,exact_equal_issued_cases=int(equal.sum()),
                exact_equal_panels=int(np.all(equal,axis=1).sum()),
                equal_within_1e_12_issued_cases=int((abs(ps[a]-ps[b])<=1e-12).sum()))
        assert abs(d-(result["absolute_nats"][a]-result["absolute_nats"][b]))<1e-9
    return result


def arrays(archive,seed,gi,im,hm):
    def get(k):
        return archive[f"seed_{seed}_{k}"]
    p=get("probabilities")
    out=dict(y=get("labels"),valid=get("valid").astype(bool),theta=get("true_probabilities"),
             immediate=p[:,im],incumbent=p[:,hm],
             nominee=get("shadow_probabilities")[:,gi],shadow_inc=get("shadow_incumbent_probabilities")[:,gi],
             stage=get("shadow_indices")[:,gi],origin=get("review_origins")[:,gi],
             pending=get("pending_review_blocks")[:,gi],opening=get("nominee_tuple_ids")[:,gi],
             neighbors=get("neighbor_counts")[:,hm],anchors=get("anchor_ids")[:,[im,hm]])
    assert out["valid"].all()
    return out


def extract(data,event,clock_idx,delay):
    key=str(delay)
    heads=event["clocks"][key]["policies"]
    gate=heads["fitted_h8"]
    progress={r["block_id"]:r for r in gate["progress"]}
    ranked={r["block_id"] for r in gate["rankings"]}
    assert len(progress)==len(gate["progress"])
    stage=data["stage"][clock_idx]
    pending=data["pending"][clock_idx]
    opening=data["opening"][clock_idx]
    origin=data["origin"][clock_idx]
    neighbor=data["neighbors"][clock_idx]
    assert np.array_equal(data["anchors"][clock_idx,0,24:],data["anchors"][clock_idx,1,24:])
    ps={k:data[k][clock_idx] for k in ("immediate","incumbent","nominee")}
    masks={k:np.zeros(len(stage),dtype=bool) for k in CLASSES}
    for t in range(24,len(stage)):
        j=int(stage[t])
        assert (t in ranked)==(neighbor[t]>0)
        if j<0:
            kind="cap_wait" if pending[t]>=0 else "eligible_no_nominee"
            assert (kind=="eligible_no_nominee")== (t in ranked)
            assert t not in progress and not np.isfinite(ps["nominee"][t]).any() and opening[t]<0
        else:
            s=progress[t]
            assert s["shadow_index"]==j and s["origin"]==origin[t] and t==origin[t]+j-1
            assert s["used"]!=s["discarded"]
            assert np.array_equal(data["shadow_inc"][clock_idx,t],ps["incumbent"][t])
            assert (t in ranked)==(j==1)==(opening[t]>=0)
            kind="opening" if j==1 else "subsequent_used" if s["used"] else "subsequent_discarded"
            if s["used"]:
                for model,field in (("nominee","challenger_loss"),("incumbent","incumbent_loss")):
                    p=ps[model][t]
                    l=-np.where(data["y"][t]==1,np.log(p),np.log1p(-p))
                    assert abs(float(l[data["valid"][t]].sum())-s[field])<1e-9
            else:
                assert s["gain"] is None and j>1
        masks[kind][t]=True
    assert np.array_equal(sum(mask.astype(int) for mask in masks.values()),np.arange(len(stage))>=24)
    counts={k:int(m.sum()) for k,m in masks.items()}
    splits=dict(subsequent=masks["subsequent_used"]|masks["subsequent_discarded"],used=masks["subsequent_used"],
                discarded=masks["subsequent_discarded"])
    scores={k:block_scores(ps,data["y"],data["valid"],data["theta"],m) for k,m in splits.items()}
    work={}
    for mode in ("fitted_h8","immediate_fitted"):
        s=heads[mode]["work"]["scored"]
        t=event["timing"][key][mode]
        work[mode]={k:s[k] for k in ("history_searches","history_reread_rows","fit_physical_tuples","fit_derivative_evaluations","fit_derivative_group_cells")}
        work[mode].update(scored_issue_ms=t["scored_issue_ns"]/1e6,scored_release_ms=t["scored_release_ns"]/1e6)
    assert work["immediate_fitted"]["history_searches"]==192
    return dict(seed=event["seed"],partitions=counts,scores=scores,operational_work=work)


def stat(values):
    a=np.asarray(values,dtype=float)
    mean=float(a.mean())
    se=float(a.std(ddof=1)/np.sqrt(len(a)))
    return dict(total=float(a.sum()),mean_per_seed=mean,normal_95=[mean-1.96*se,mean+1.96*se],
                better=int((a< -1e-9).sum()),tied=int((abs(a)<=1e-9).sum()),worse=int((a>1e-9).sum()))


def across(rows):
    counts={k:sum(r["partitions"][k] for r in rows) for k in CLASSES}
    assert sum(counts.values())==24*192
    groups={}
    for g in GROUPS:
        local=[r["scores"][g] for r in rows]
        grp={k:sum(v[k] for v in local) for k in ("panels","valid","missing","issued")}
        grp["seeds_exposed"]=sum(v["panels"]>0 for v in local)
        grp["exposure_status"]="scored" if grp["panels"] else "no_exposure"
        grp["absolute_nats"]={m:sum(v["absolute_nats"][m] for v in local) for m in ("immediate","incumbent","nominee")}
        grp["comparisons"]={}
        for a,b in COMPARISONS:
            k=a+"_minus_"+b
            d=[v["comparisons"][k] for v in local]
            t={n:sum(s[n] for s in d) for n in ("lower","upper","exact_equal_issued_cases","exact_equal_panels","equal_within_1e_12_issued_cases")}
            t.update(observed=stat([s["observed"] for s in d]) if grp["panels"] else None,
                     expected=stat([s["expected"] for s in d]) if grp["panels"] else None)
            grp["comparisons"][k]=t
        groups[g]=grp
    costs={m:{k:float(np.mean([r["operational_work"][m][k] for r in rows])) for k in rows[0]["operational_work"][m]}
           for m in ("fitted_h8","immediate_fitted")}
    return dict(partitions=counts,per_seed_mean_operational_work=costs,groups=groups,seeds=rows)


def main():
    tic=perf_counter()
    manifest=json.loads((DATA/"controlled.json").read_bytes())
    gi=manifest["search_policies"].index("fitted_h8")
    im,hm=(manifest["policies"].index(k) for k in ("immediate_fitted","fitted_h8"))
    assert manifest["delays"]==[2,1] and manifest["seeds"]==list(range(91700,91724))
    hashes={"controlled.json":digest(DATA/"controlled.json")}
    result={}
    for law in manifest["laws"]:
        for key,ext in (("ledgers",".npz"),("event_ledgers",".jsonl.gz")):
            name=law+ext
            hashes[name]=digest(DATA/name)
            assert hashes[name]==manifest[key][name]
        by_clock={str(d):[] for d in manifest["delays"]}
        with np.load(DATA/(law+".npz"),allow_pickle=False) as archive, gzip.open(DATA/(law+".jsonl.gz"),"rt") as stream:
            for seed,event in zip(manifest["seeds"],map(json.loads,stream),strict=True):
                assert event["seed"]==seed and event["law"]==law
                arr=arrays(archive,seed,gi,im,hm)
                for ci,d in enumerate(manifest["delays"]):
                    by_clock[str(d)].append(extract(arr,event,ci,d))
        result[law]={c:across(r) for c,r in by_clock.items()}
        print(law,[(c,r["groups"]["subsequent"]["panels"],r["groups"]["subsequent"]["comparisons"]["immediate_minus_nominee"]["observed"]) for c,r in result[law].items()],flush=True)
    payload=dict(scope="Subsequent original fitted-H8 shadow issues of five R17 controlled laws. Positive loss contrast favors second forecast.",
                 source_sha256=hashes,protocol_sha256=digest(HERE/"pending_forecasts_protocol.md"),
                 elapsed_scoring_seconds=perf_counter()-tic,conditions=result)
    (HERE/"pending_controlled.json").write_text(json.dumps(payload,indent=1,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
