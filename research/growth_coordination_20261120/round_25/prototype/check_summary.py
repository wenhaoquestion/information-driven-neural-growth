"""Reprice original arrays without importing the model, generator, or scoring module."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from itertools import combinations, groupby
import json
import math
from pathlib import Path
from time import perf_counter
import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/"results"
STRATA=(("band",2),("band",1),("threshold",2),("stationary",2))
WINS={"full":(24,216),"stable":(24,56),"early_changed":(56,72),"post_early":(72,216),"late":(120,216),"changed":(56,216)}
SEEDS=tuple(range(92500,92524))
C=Counter()
ERR=Counter()


def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()


def read(name):
    f=OUT/name
    with (gzip.open if f.suffix==".gz" else open)(f,"rt",newline="") as s:
        yield from csv.DictReader(s)


def key(r):return r["law"],int(r["delay"]),int(r["seed"])


def verify(a,b,kind):
    ea=float(a);eb=float(b)
    assert math.isclose(ea,eb,abs_tol=3e-9,rel_tol=1e-12),(kind,ea,eb)
    ERR[kind]=max(ERR[kind],abs(ea-eb))


def counts(x):
    return dict(wins=sum(v>1e-8 for v in x),ties=sum(abs(v)<=1e-8 for v in x),losses=sum(v < -1e-8 for v in x))


def main():
    start=perf_counter();rec=json.loads((OUT/"controlled.json").read_text())
    modes=rec["policies"];learners=sorted(modes);all_values={}
    archives={}
    per_seed={}
    for name,stem in (("seeds","seed_scores.csv"),("blocks","block_scores.csv.gz"),("cells","cell_calibration.csv"),("bins","calibration_bins.csv.gz")):
        per_seed[name]=iter(groupby(read(stem),key))
    for l,d in STRATA:
        name=f"{l}_d{d}.npz";archives[name]=sha(OUT/name);assert rec["ledgers"][name]==archives[name]
        with np.load(OUT/name) as raw:
            for seed in SEEDS:
                groups={}
                for what,reader in per_seed.items():
                    ident,group=next(reader);assert ident==(l,d,seed)
                    groups[what]=list(group)
                def get(k):return raw[f"seed_{seed}_{k}"]
                y=get("labels")[:,:,0].astype(np.bool_);joint_y=y.astype(int)+2*get("labels")[:,:,1]
                theta=get("true_a");theta4=get("true_probabilities");mask=get("feature_masks")
                held=get("assessment_mask").astype(bool);visible=get("released_labels");assert np.array_equal(held,visible[:,:,0]<0)
                assert ((mask&3)!=2).all() and (visible[24:,:,1]==-1).all()
                a=get("a_probabilities");joint=get("probabilities")
                assert np.array_equal(a[modes.index("bank")],get("bank_a"))
                data={}
                for i,m in enumerate(modes):
                    p=a[i];neg=-np.log1p(-p);pos=-np.log(p);ll=np.where(y,pos,neg)
                    e0=(1-theta)*neg;e1=theta*pos;jlog=-np.log(joint[i])
                    jl=np.take_along_axis(jlog,joint_y[...,None],axis=-1)[...,0]
                    data[m]=dict(negative=neg,positive=pos,ll=ll,e0=e0,e1=e1,jl=jl,ej=(theta4*jlog).sum(-1),p=p)
                for r in groups["seeds"]:
                    start_i,stop_i=WINS[r["window"]];sl=slice(start_i,stop_i);f=r["frame"]
                    ix={"held":held[sl],"released_a":~held[sl],"all":np.ones_like(held[sl])}[f]
                    n=int(ix.sum());yv=y[sl][ix];q=theta[sl][ix];w=data[r["policy"]]
                    p=w["p"][sl][ix];z=(w["negative"][sl][ix])[~yv];o=(w["positive"][sl][ix])[yv]
                    zero=z.sum();one=o.sum();ez=w["e0"][sl][ix].sum();eo=w["e1"][sl][ix].sum()
                    # Count threshold exceedances for a probability; this isolates exactly-on-decile prices.
                    bi=sum((p>=k/10).astype(np.int8) for k in range(1,10))
                    obs=np.bincount(bi,weights=yv,minlength=10);ps=np.bincount(bi,weights=p,minlength=10);ts=np.bincount(bi,weights=q,minlength=10)
                    brier=np.where(yv,(1-p)**2,p**2).sum()
                    eb=(q*(1-p)**2+(1-q)*p**2).sum()
                    stats=dict(n=n,busy=yv.sum(),quiet=n-yv.sum(),a_loss=zero+one,zero_loss=zero,one_loss=one,
                        expected_a_loss=ez+eo,expected_zero_loss=ez,expected_one_loss=eo,joint_loss=w["jl"][sl][ix].sum(),
                        expected_joint_loss=w["ej"][sl][ix].sum(),brier=brier/n,expected_brier=eb/n,mean_loss=(zero+one)/n,
                        sum_predicted=p.sum(),sum_true=q.sum(),mean_prediction=p.mean(),observed_rate=yv.mean(),generating_rate=q.mean(),
                        signed_calibration=yv.mean()-p.mean(),brier_sum=brier,expected_brier_sum=eb,sum_abs_true=np.abs(p-q).sum(),
                        binned_absolute_error=np.abs(obs-ps).sum()/n,true_binned_absolute_error=np.abs(ts-ps).sum()/n,absolute_probability_error=np.abs(p-q).mean())
                    for k,val in stats.items():verify(val,r[k],"seed_"+k)
                    assert (l,d,f,r["window"],r["policy"],seed) not in all_values
                    all_values[l,d,f,r["window"],r["policy"],seed]=stats
                    C["seed_score_rows"]+=1
                for r in groups["blocks"]:
                    t=int(r["issue"]);ix=held[t];v=data[r["policy"]];yv=y[t,ix];p=v["p"][t,ix];q=theta[t,ix]
                    vals=dict(n=ix.sum(),busy=yv.sum(),quiet=(~yv).sum(),a_loss=v["ll"][t,ix].sum(),one_loss=v["positive"][t,ix][yv].sum(),
                        zero_loss=v["negative"][t,ix][~yv].sum(),expected_a_loss=(v["e0"][t,ix]+v["e1"][t,ix]).sum(),joint_loss=v["jl"][t,ix].sum(),
                        sum_predicted=p.sum(),sum_true=q.sum(),brier_sum=np.where(yv,(1-p)**2,p**2).sum())
                    for k,z in vals.items():verify(z,r[k],"block_"+k)
                    C["block_score_rows"]+=1
                for kind in ("bins","cells"):
                    for r in groups[kind]:
                        sl=slice(*WINS[r["window"]]);v=data[r["policy"]];p=v["p"][sl];ix=held[sl].copy()
                        if kind=="bins":
                            i=int(r["bin"]);ix&=(p>=i/10)&((p<(i+1)/10) if i<9 else (p<=1))
                        else:
                            bits=int(r["x"])+2*int(r["z"]);assert bits in (0,1,3)
                            ix&=(mask[sl]&3)==bits
                        vals=dict(n=ix.sum(),predicted_sum=p[ix].sum(),generating_sum=theta[sl][ix].sum(),ones=y[sl][ix].sum())
                        if kind=="cells":
                            vals["busy"]=vals.pop("ones");vals["true_sum"]=vals.pop("generating_sum");vals["a_loss"]=v["ll"][sl][ix].sum()
                        for k,z in vals.items():verify(z,r[k],kind+"_"+k)
                        C[kind+"_rows"]+=1
    assert all(next(g,None) is None for g in per_seed.values())
    expected=len(STRATA)*len(SEEDS)*len(modes)
    assert C["seed_score_rows"]==expected*3*6 and C["block_score_rows"]==expected*192
    assert C["cells_rows"]==expected*2*3 and C["bins_rows"]==expected*6*10
    checked=set()
    for r in read("paired_intervals.csv"):
        l,d,f,w=r["law"],int(r["delay"]),r["frame"],r["window"];m,ref,k=r["policy"],r["reference"],r["metric"]
        tag=l,d,f,w,m,ref,k
        assert tag not in checked;checked.add(tag)
        diff=[all_values[l,d,f,w,ref,s][k]-all_values[l,d,f,w,m,s][k] for s in SEEDS]
        avg=math.fsum(diff)/len(diff);se=(math.fsum((v-avg)**2 for v in diff)/23/24)**.5
        for kk,v in dict(mean=avg,low=avg-1.96*se,high=avg+1.96*se,**counts(diff)).items():verify(v,r[kk],"interval_"+kk)
    C["paired_intervals"]=len(checked)
    assert len(checked)==4*3*6*math.comb(len(modes),2)*14
    primary=json.loads((OUT/"primary.json").read_text())
    for r in read("primary_seeds.csv"):
        l,d,s=key(r);v=all_values[l,d,"held","full","domain_direct",s];orig=all_values[l,d,"held","full","direct",s]
        for k in ("a_loss","one_loss","zero_loss","expected_a_loss"):
            for label,z in (("original",orig[k]),("certified",v[k]),("gain",orig[k]-v[k])):
                verify(z,r[f"{label}_{k}"],"primary_seed")
        C["primary_seeds"]+=1
    for l,d in STRATA:
        for k,size in (("a_loss","n"),("one_loss","busy"),("zero_loss","quiet"),("expected_a_loss","n")):
            r=primary[f"{l}_d{d}"][k]
            actual={m:sum(all_values[l,d,"held","full",m,s][k] for s in SEEDS) for m in ("domain_direct","direct")}
            n=sum(all_values[l,d,"held","full","direct",s][size] for s in SEEDS)
            for n1,v in dict(held=n,original_loss=actual["direct"],certified_loss=actual["domain_direct"],
                       gain=actual["direct"]-actual["domain_direct"],gain_per_reading=(actual["direct"]-actual["domain_direct"])/n).items():
                verify(v,r[n1],"primary_aggregate")
    out=dict(status="PASS",counts=C,maximum_absolute_discrepancy=ERR,wall_seconds=perf_counter()-start,
        checker_sha256=sha(Path(__file__)),source_sha256={**archives,**{f:sha(OUT/f) for f in
        ("controlled.json","seed_scores.csv","block_scores.csv.gz","cell_calibration.csv","calibration_bins.csv.gz","paired_intervals.csv","primary_seeds.csv","primary.json")}})
    (HERE/"summary_verification.json").write_text(json.dumps(out,indent=2)+"\n")
    print(C,flush=True)


if __name__=="__main__":
    main()
