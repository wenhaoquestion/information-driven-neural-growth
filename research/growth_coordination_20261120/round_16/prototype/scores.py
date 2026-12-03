"""Summarize all issued paths and unconditional structural exposure from archived cases."""
import csv
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

from population import ENTRIES, LAWS, MODES, geometry

OUT=Path(__file__).resolve().parent/"results"
ARMS=(*MODES,"named","bayes")
WINDOWS={"full":(24,216),"stable":(24,56),"changed":(56,216)}
SEEDS=range(91600,91624)


def write(name,rows):
    with (OUT/name).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def estimate(data,tol=1e-8):
    x=np.array(data,float)
    mu=float(x.mean())
    radius=float(1.96*x.std(ddof=1)/np.sqrt(len(x)))
    return dict(n=len(x),mean=mu,lo=mu-radius,hi=mu+radius,negative=int((x < -tol).sum()),
                tied=int((np.abs(x)<=tol).sum()),positive=int((x>tol).sum()))


def entropy(p,target):
    return -(target*np.log(p)+(1.-target)*np.log1p(-p))


def counts(positions):
    hit=np.flatnonzero(positions)
    return int(hit[0]) if len(hit) else None


def measure(state,truth,valid,lo,hi):
    exact=np.empty(hi-lo,bool)
    false=[];miss=[];unrelated=[];wrong=[];false_inserts=0
    carry=set(i for i in state[lo-1] if i>0)
    for idx, (s,t) in enumerate(zip(state[lo:hi],truth[lo:hi])):
        actual={int(i) for i in s if i>0};target={int(i) for i in t if i>0}
        tp={ENTRIES[i][0] for i in target}
        bad=actual-target
        exact[idx]=actual==target
        false.append(len(bad));miss.append(len(target-actual))
        unrelated.append(sum(ENTRIES[i][0] not in tp for i in bad))
        wrong.append(sum(ENTRIES[i][0] in tp for i in bad))
        false_inserts+=len((actual-carry)-target)
        carry=actual
    n=valid[lo:hi].sum(axis=1)
    edges=np.diff(np.r_[False,exact,False].astype(int))
    starts=np.flatnonzero(edges==1)
    lengths=np.flatnonzero(edges==-1)-starts
    false,miss,unrelated,wrong=map(np.asarray,(false,miss,unrelated,wrong))
    return dict(exact_cases=int(n@exact),denominator=int(n.sum()),exact_fraction=float((n@exact)/n.sum()),
                first_exact_lag=counts(exact),censored=int(not exact.any()),end_exact=int(exact[-1]),
                exact_episodes=len(starts),first_exact_duration=int(lengths[0]) if len(starts) else 0,
                longest_exact_duration=int(max(lengths,default=0)),false_signed_cases=int(n@(false>0)),
                false_term_cases=int(n@false),wrong_coefficient_cases=int(n@(wrong>0)),
                unrelated_tuple_cases=int(n@(unrelated>0)),missing_signed_cases=int(n@(miss>0)),
                missing_term_cases=int(n@miss),false_signed_entries_introduced=false_inserts),exact


def summarize():
    scores=[];service=[];contrasts=[];groups=defaultdict(list);curves={}
    for law in LAWS:
        curves[law]=np.zeros((2,len(ARMS),192))
        with np.load(OUT/f"{law}.npz") as archive:
            for seed in SEEDS:
                get=lambda k:archive[f"seed_{seed}_{k}"]
                q, y, valid, theta, truth=(get(k) for k in ("bases","labels","valid","true_probabilities","true_entry_ids"))
                p=np.concatenate([get("probabilities"),get("oracle_probabilities")[:,None],
                                  np.broadcast_to(theta,(2,1,*q.shape))],axis=1)
                states=np.concatenate([get("active_ids"),get("oracle_active_ids")[:,None],
                                  np.broadcast_to(truth,(2,1,*truth.shape))],axis=1)
                logged=np.concatenate([get("function_match"),get("oracle_function_match")[:,None],
                                  np.ones((2,1,216),bool)],axis=1)
                cost=entropy(p,y)*valid
                expected=entropy(p,theta)*valid
                for ci,delay in enumerate((2,1)):
                    for w,(lo,hi) in WINDOWS.items():
                        case_den=int(valid[lo:hi].sum())
                        loss=cost[ci,:,lo:hi].sum(axis=(1,2))
                        risk=expected[ci,:,lo:hi].sum(axis=(1,2))
                        fractions=[]
                        for i,mode in enumerate(ARMS):
                            key=dict(law=law,seed=seed,delay=delay,window=w,policy=mode)
                            scores.append(dict(**key,cases=case_den,observed_nats=loss[i],expected_nats=risk[i],
                                observed_nats_per_case=loss[i]/case_den,expected_nats_per_case=risk[i]/case_den))
                            exposure,match=measure(states[ci,i],truth,valid,lo,hi)
                            np.testing.assert_array_equal(match,logged[ci,i,lo:hi])
                            service.append(dict(**key,**exposure));fractions.append(exposure["exact_fraction"])
                            if w=="full":
                                curves[law][ci,i] += match/len(SEEDS)
                        for a,b in combinations(range(len(ARMS)),2):
                            # Orient each comparison involving the primary model served-parent first.
                            if ARMS[b]=="served_parent":
                                a,b=b,a
                            arms=ARMS[a],ARMS[b]
                            base=dict(law=law,seed=seed,delay=delay,window=w,left=arms[0],right=arms[1])
                            row=dict(**base,observed=loss[a]-loss[b],expected=risk[a]-risk[b],
                                     exact_fraction=fractions[a]-fractions[b])
                            contrasts.append(row)
                            groups[law,delay,w,*arms].append(row)
                for w,(lo,hi) in WINDOWS.items():
                    for i,mode in enumerate(ARMS):
                        row=dict(law=law,seed=seed,delay="2-minus-1",window=w,left=mode,right=mode,
                                 observed=cost[0,i,lo:hi].sum()-cost[1,i,lo:hi].sum(),
                                 expected=expected[0,i,lo:hi].sum()-expected[1,i,lo:hi].sum(),
                                 exact_fraction=logged[0,i,lo:hi].mean()-logged[1,i,lo:hi].mean())
                        contrasts.append(row)
                        groups[law,row["delay"],w,mode,mode].append(row)
    stats=[]
    for (law,d,w,a,b),rows in groups.items():
        assert len(rows)==len(SEEDS)
        for metric in ("observed","expected","exact_fraction"):
            stats.append(dict(law=law,delay=d,window=w,left=a,right=b,metric=metric,
                              **estimate([r[metric] for r in rows],1e-12 if metric=="exact_fraction" else 1e-8)))
    write("seed_scores.csv",scores);write("seed_service.csv",service);write("seed_contrasts.csv",contrasts)
    write("paired_intervals.csv",stats)
    draw(curves)
    return stats,scores,service


def draw(curves):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,5,figsize=(13.5,5.6),sharex=True,sharey=True)
    arms=(("flat","#34749d","--"),("shifted_parent","#bb771e","-."),("pair_residual","#568257",":"),("served_parent","#77305b","-"))
    for col,(law,name) in enumerate(zip(LAWS,("Shared pair","One shared index","Disjoint triple","Pair added","Stationary"))):
        for row,d in enumerate((2,1)):
            ax=axes[row,col]
            ax.axvspan(0,32,color="#f1ede7")
            for mode,color,ls in arms:
                ax.step(np.arange(192),curves[law][row,ARMS.index(mode)],where="post",label=mode.replace("_"," "),c=color,ls=ls,lw=1.4)
            ax.set(xlim=(0,191),ylim=(-.04,1.04),xticks=(0,32,96,160),yticks=(0,.25,.5,.75,1.))
            if row==0:ax.set_title(name,fontsize=11)
            if col==0:ax.set_ylabel(f"{d}-block delay\nFraction of 24 seeds")
            ax.spines[["right","top"]].set_visible(False);ax.grid(axis="y",alpha=.15)
    fig.legend(*axes[0,0].get_legend_handles_labels(),ncol=4,frameon=False,loc="upper center",bbox_to_anchor=(.5,.93))
    fig.suptitle("How often did the issued predictor equal the entire generating function?",fontsize=15,y=.98)
    fig.supxlabel("Scored issue (zero-based). The changed law begins at issue 32.",fontsize=10,y=.025)
    fig.subplots_adjust(left=.075,right=.995,bottom=.13,top=.79,wspace=.14,hspace=.21)
    fig.savefig(OUT/"service.png",dpi=150);plt.close(fig)


if __name__=="__main__":
    stats,scores,exposures=summarize()
    print(len(stats),"paired estimates;",len(scores),"absolute scores;",len(exposures),"service rows")
