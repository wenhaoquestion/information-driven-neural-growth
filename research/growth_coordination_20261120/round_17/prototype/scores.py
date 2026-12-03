"""Paired realized and expected loss, ABC amplitude error, service, and bank mass from original cases."""
import csv
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/"results"
MODES=("base","warm_anchor","warm_fitted","immediate_fitted","bank","coarse_h1","coarse_h8",
       "fitted_h1","fitted_h8","fine_h8","pair_fitted_h8","named_h1","named_h8")
GATED=MODES[5:]
ARMS=(*MODES,"bayes")
LAWS=("weak","medium","strong","pulse","stationary")
WINDOWS={"full":(24,216),"stable":(24,56),"changed":(56,216),"early":(56,72),"late":(72,216)}
SEEDS=range(91700,91724)
COEF_GRID=np.array([-1.,-.5,-.25,-.125,.125,.25,.5,1.])
PRIORITY=("fitted_h8","coarse_h8","fitted_h1","coarse_h1","fine_h8","immediate_fitted","bank","warm_fitted",
          "warm_anchor","base","pair_fitted_h8","named_h8","named_h1","bayes")


def write(name,rows):
    with (OUT/name).open("w",newline="") as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)


def entropy(p,y):
    return -(y*np.log(p)+(1-y)*np.log1p(-p))


def estimate(v,tol):
    v=np.asarray(v,float);m=v.mean();half=1.96*v.std(ddof=1)/np.sqrt(len(v))
    return dict(n=len(v),mean=m,lo=m-half,hi=m+half,lower=int((v < -tol).sum()),
                tied=int((abs(v)<=tol).sum()),higher=int((v>tol).sum()))


def runstats(mask):
    edges=np.diff(np.r_[False,mask,False].astype(int));starts=np.flatnonzero(edges==1)
    lengths=np.flatnonzero(edges==-1)-starts
    return dict(first_named_lag=int(starts[0]) if len(starts) else None,censored=int(not len(starts)),
                end_named=int(mask[-1]),named_service_episodes=len(starts),
                first_named_duration=int(lengths[0]) if len(starts) else 0,longest_named_duration=int(max(lengths,default=0)))


def structure(t,c,aid,target,truth,u,n,isbank,weight,start,previous):
    fields=("named_cases","true_active_tuple_served_cases","missed_active_cases","false_physical_cases",
            "obsolete_named_cases","active_right_sign_cases","exact_amplitude_and_tuple_cases",
            "mean_abs_ABC_error","mean_squared_ABC_error","conditional_mean_abs_ABC_error_on_active_hits",
            "mean_squared_full_cube_logit_error","false_entries_introduced","first_named_lag","censored",
            "end_named","named_service_episodes","first_named_duration","longest_named_duration")
    blank=dict.fromkeys(fields)
    denominator=int(n.sum())
    row=dict(denominator=denominator,active_signal_cases=int(n@(truth!=0)),**blank,
             mean_bank_weight_ABC=None,mean_bank_weight_empty=None,
             bank_mass_weighted_ABC_coefficient=None)
    i=target-67
    if isbank:
        assert i>=0
        wt=weight[:,1+8*i:1+8*(i+1)]
        row.update(mean_bank_weight_ABC=float(n@wt.sum(axis=1)/denominator),
                   mean_bank_weight_empty=float(n@weight[:,0]/denominator),
                   bank_mass_weighted_ABC_coefficient=float(n@(wt@COEF_GRID)/denominator))
        return row
    named=(t==target)&(c!=0);active=truth!=0;occupied=(t>0)&(c!=0);hit=named&active
    eff=c*named
    false=occupied&(~active|~named)
    abs_err=abs(eff-truth)
    ac=np.array([-1.,-.5,.5,1.])[np.maximum(aid-1,0)%4]*(aid>0)
    ap=np.where(aid>0,1+(aid-1)//4,0);up=1+(u-1)//4
    cube=ac*ac+1-2*ac*(ap==up)+c*c+truth*truth-2*eff*truth+2*c*(ac*(ap==t)-(t==up))
    assert cube.min()>=-1.e-14
    orig_t,orig_c=previous
    edit=(np.diff(np.r_[orig_t,t])!=0)|(np.diff(np.r_[orig_c,c])!=0)
    hit_n=int(n@hit)
    row.update(named_cases=int(n@named),true_active_tuple_served_cases=hit_n,missed_active_cases=int(n@(active&~named)),
               false_physical_cases=int(n@false),obsolete_named_cases=int(n@(named&~active)),
               active_right_sign_cases=int(n@(hit&(np.sign(c)==np.sign(truth)))),
               exact_amplitude_and_tuple_cases=int(n@(hit&(c==truth))),
               mean_abs_ABC_error=float(n@abs_err/denominator),mean_squared_ABC_error=float(n@(abs_err**2)/denominator),
               conditional_mean_abs_ABC_error_on_active_hits=float((n*hit)@abs_err/hit_n) if hit_n else None,
               mean_squared_full_cube_logit_error=float(n@np.maximum(0,cube)/denominator),
               false_entries_introduced=int((false&edit).sum()),**runstats(named))
    return row


def main():
    scores=[];service=[];comparisons=[];groups=defaultdict(list);curves={}
    manifest=json.loads((OUT/"controlled.json").read_text())
    for law in LAWS:
        sums=np.zeros((2,len(MODES),192,3))
        with np.load(OUT/f"{law}.npz") as pack:
            for seed,meta in zip(SEEDS,manifest["conditions"][law]["seeds"],strict=True):
                get=lambda k:pack[f"seed_{seed}_{k}"]
                y,valid,theta=get("labels"),get("valid"),get("true_probabilities")
                p=get("probabilities");p=np.concatenate([p,np.broadcast_to(theta,(2,1,*theta.shape))],axis=1)
                t,c,aid=(get(k) for k in ("residual_tuple_ids","residual_coefficients","anchor_ids"))
                truth=get("true_residual_coefficients");u,target=meta["U"],meta["named_tuple_id"]
                locus=np.where(truth!=0,target,0)
                t=np.concatenate([t,np.broadcast_to(locus,(2,1,216))],axis=1)
                c=np.concatenate([c,np.broadcast_to(truth,(2,1,216))],axis=1)
                aid=np.concatenate([aid,np.full((2,1,216),u)],axis=1)
                bank_weights=get("bank_weights");lb=entropy(p,y)*valid;er=entropy(p,theta)*valid
                per={}
                for ci,d in enumerate((2,1)):
                    for w,(lo,hi) in WINDOWS.items():
                        n=valid[lo:hi].sum(axis=1);den=int(n.sum());sl=slice(lo,hi)
                        l=lb[ci,:,sl].sum(axis=(1,2));e=er[ci,:,sl].sum(axis=(1,2));per[ci,w]=(l,e)
                        for j,m in enumerate(ARMS):
                            key=dict(law=law,seed=seed,delay=d,window=w,policy=m)
                            scores.append(dict(**key,cases=den,observed_nats=l[j],expected_nats=e[j],
                                observed_per_case=l[j]/den,expected_per_case=e[j]/den,
                                realized_regret=l[j]-l[-1],expected_regret=e[j]-e[-1]))
                            row=structure(t[ci,j,sl],c[ci,j,sl],aid[ci,j,sl],target,truth[sl],u,n,m=="bank",
                                bank_weights[ci,lo-24:hi-24] if m=="bank" else None,lo,(t[ci,j,lo-1],c[ci,j,lo-1]))
                            service.append(dict(**key,**row))
                            if w=="full" and j<len(MODES) and m!="bank":
                                chosen=t[ci,j,sl]==target;eff=c[ci,j,sl]*chosen
                                sums[ci,j,:,0]+=chosen/24;sums[ci,j,:,1]+=eff/24
                                sums[ci,j,:,2]+=(er[ci,j,sl]-er[ci,-1,sl]).mean(axis=1)/24
                        for a,b in combinations(PRIORITY,2):
                            x,yidx=ARMS.index(a),ARMS.index(b)
                            row=dict(law=law,seed=seed,delay=d,window=w,left=a,right=b,observed=l[x]-l[yidx],expected=e[x]-e[yidx])
                            comparisons.append(row);groups[law,d,w,a,b].append(row)
                for w in WINDOWS:
                    for j,m in enumerate(ARMS):
                        l,e=per[0,w];ll,ee=per[1,w]
                        row=dict(law=law,seed=seed,delay="2-minus-1",window=w,left=m,right=m,
                                 observed=l[j]-ll[j],expected=e[j]-ee[j])
                        comparisons.append(row);groups[law,row["delay"],w,m,m].append(row)
        curves[law]=sums
    summary=[]
    for (law,d,w,a,b),rows in groups.items():
        assert len(rows)==24
        for k in ("observed","expected"):
            summary.append(dict(law=law,delay=d,window=w,left=a,right=b,metric=k,**estimate([r[k] for r in rows],1e-8)))
    write("seed_scores.csv",scores);write("seed_service.csv",service);write("seed_contrasts.csv",comparisons);write("paired_intervals.csv",summary)
    draw(curves)
    print(len(scores),"absolute scores;",len(comparisons),"seed contrasts;",len(summary),"intervals")


def draw(curves):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,5,figsize=(14.3,6),sharex=True,sharey="row")
    styles=(("coarse_h8","#b87528","--"),("fitted_h1","#317b99","-."),("named_h8","#6b8570",":"),("fitted_h8","#743157","-"))
    for j,(law,title) in enumerate(zip(LAWS,("Weak (−0.25)","Medium (−0.625)","Strong (−1)","16-block pulse","Stationary"))):
        for k in range(2):
            ax=axes[k,j];ax.axvspan(0,32,color="#f2eee8");ax.axvline(32,lw=.7,c="#bbb")
            if law=="pulse":ax.axvline(48,lw=.8,c="#999")
            for m,col,sty in styles:
                ax.step(np.arange(192),curves[law][0,MODES.index(m),:,k],where="post",lw=1.5,color=col,ls=sty,label=m.replace("_"," "))
            if k==1:
                beta={"weak":-.25,"medium":-.625,"strong":-1.,"pulse":-.625,"stationary":0.}[law]
                x=np.arange(192);actual=beta*(x>=32)*((x<48) if law=="pulse" else 1)
                ax.step(x,actual,where="post",color="#262626",lw=1,ls=(0,(5,2)),label="generating value")
            ax.set_xlim(0,191);ax.set_xticks([0,32,96,160]);ax.spines[["top","right"]].set_visible(False);ax.grid(axis="y",alpha=.15)
            if k==0:ax.set_title(title,fontsize=11);ax.set_ylim(-.04,1.04)
            if k==1:ax.set_ylim(-1.04,.1)
            if j==0:ax.set_ylabel(("Fraction serving ABC","Mean served ABC coefficient")[k],fontsize=10)
    fig.suptitle("Discovery and learned strength under two-block release",y=.98,fontsize=16)
    fig.legend(*axes[1,0].get_legend_handles_labels(),loc="upper center",bbox_to_anchor=(.5,.925),ncol=5,frameon=False)
    fig.supxlabel("Scored issue (zero-based). The pulse starts at 32 and ends at 48.",fontsize=10,y=.035)
    fig.subplots_adjust(left=.065,right=.992,top=.79,bottom=.13,wspace=.14,hspace=.2)
    fig.savefig(OUT/"service.png",dpi=150);plt.close(fig)


if __name__=="__main__":main()
