"""Report realized service, repair times and losses directly from frozen case and issue arrays."""
from collections import Counter
import csv
from itertools import combinations
import json
import math
from pathlib import Path
import random
from statistics import mean, median, stdev

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/"results"
MODES=("base","warm_fixed","immediate","bank","permanent","replaceable")
SEARCH=("permanent","replaceable")
CLOCKS=(2,1)
PAIRS=list(combinations(range(12),2))
OFFSETS=(-1,-.5,.5,1)
WARM,ONSET,N=24,56,216
NAMES={"replace_cd":"Replace AB with −CD","reverse_ab":"Reverse AB","remove_ab":"Remove AB",
       "add_cd":"Retain AB and add −CD","stationary":"Keep AB"}


def truth(law,t,ab,cd,reverse):
    if t<ONSET or law=="stationary": return {ab}
    if law=="remove_ab": return {0}
    if law=="replace_cd": return {cd}
    if law=="reverse_ab": return {reverse}
    if law=="add_cd": return {ab,cd}
    raise ValueError(law)


def describe(entry):
    if entry==0: return "empty"
    i,j=PAIRS[(entry-1)//4]
    return f"({i},{j},{OFFSETS[(entry-1)%4]:+g})"


def contrast(v):
    a=mean(v); rad=1.96*stdev(v)/math.sqrt(len(v))
    return dict(mean=a,lo=a-rad,hi=a+rad,wins=sum(x < -1e-8 for x in v),
                ties=sum(abs(x)<=1e-8 for x in v),losses=sum(x>1e-8 for x in v))


def save(name,rows):
    with (OUT/name).open("w",newline="") as stream:
        w=csv.DictWriter(stream,fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)


def table(columns,rows):
    return "\n".join("| "+" | ".join(map(str,r))+" |" for r in [columns,["---"]*len(columns),*rows])


def main():
    summary={}; seedloss=[]; repairs=[]; reviews=[]; actions=[]
    for law in NAMES:
        totals={d:[] for d in CLOCKS}; lawrep={d:[] for d in CLOCKS}
        with np.load(OUT/(law+".npz"),allow_pickle=False) as data:
            for seed in range(91200,91224):
                pre=f"seed_{seed}_"
                p=data[pre+"probabilities"]; valid=data[pre+"valid"].astype(bool); y=data[pre+"labels"]
                incumbent=data[pre+"incumbent_ids"]; nominee=data[pre+"nominee_ids"]; shadow=data[pre+"shadow_probabilities"]
                coords=list(range(12)); random.Random(seed+1000000).shuffle(coords)
                abidx=PAIRS.index(tuple(sorted(coords[1:3]))); cdidx=PAIRS.index(tuple(sorted(coords[3:5])))
                ab,cd,rev=4+4*abidx,1+4*cdidx,1+4*abidx
                assert p.shape==(2,6,216,64) and valid.shape==(216,64)
                for k,delay in enumerate(CLOCKS):
                    probs=p[k]
                    losses=np.where(valid,np.where(y==1,-np.log(probs),-np.log1p(-probs)),0)
                    scored=losses[:,WARM:].sum(axis=(1,2)); totals[delay].append(scored)
                    for m,arm in enumerate(MODES):
                        seedloss.append(dict(law=law,delay=delay,seed=seed,policy=arm,
                            scored_blocks=N-WARM,valid_cases=int(valid[WARM:].sum()),loss_nats=float(scored[m]),
                            pre_change_nats=float(losses[m,WARM:ONSET].sum()),post_change_nats=float(losses[m,ONSET:].sum())))
                        for threshold in (.2,.5,.8):
                            alarms=probs[m,WARM:]>=threshold; ok=valid[WARM:]; pos=y[WARM:]==1
                            actions.append(dict(law=law,delay=delay,seed=seed,policy=arm,threshold=threshold,
                                valid_cases=int(ok.sum()),positive=int((ok&pos).sum()),negative=int((ok&~pos).sum()),
                                alarms=int((ok&alarms).sum()),false_alarms=int((ok&alarms&~pos).sum()),
                                misses=int((ok&~alarms&pos).sum()),hits=int((ok&alarms&pos).sum())))
                    for sid,arm in enumerate(SEARCH):
                        m=MODES.index(arm); ids=incumbent[k,m]
                        target={"replace_cd":cd,"reverse_ab":rev,"remove_ab":0,"add_cd":cd,"stationary":ab}[law]
                        reached=np.flatnonzero(ids[ONSET:]==target)
                        serves=np.array([int(ids[t]) in truth(law,t,ab,cd,rev) for t in range(ONSET,N)])
                        actual={}
                        for t in range(WARM+1,N):
                            if ids[t]!=ids[t-1]: actual[t]=int(ids[t])
                        checked={}; kinds=Counter()
                        for t in range(WARM,N):
                            n=int(nominee[k,sid,t])
                            if n<0: continue
                            r=t+delay
                            mask=valid[t]; raw=shadow[k,sid,t,mask]; original=probs[m,t,mask]; yy=y[t,mask]
                            nloss=np.where(yy==1,-np.log(raw),-np.log1p(-raw)).sum()
                            iloss=np.where(yy==1,-np.log(original),-np.log1p(-original)).sum()
                            gain=float(iloss-nloss)
                            qualifies=bool(mask.any() and gain>=math.log(10))
                            installed=qualifies and r<N
                            prev=int(ids[t]); action="none"; relevance=""
                            if installed:
                                assert actual[r]==n and prev==int(ids[r-1]) and n!=prev
                                checked[r]=n
                                action="fill" if prev==0 else "delete" if n==0 else "swap"
                                wanted=truth(law,r,ab,cd,rev)
                                oldok,newok=prev in wanted,n in wanted
                                relevance=("repaired" if newok and not oldok else "left_correct_state" if oldok and not newok
                                           else "both_correct" if oldok else "both_off_target")
                                kinds[action]+=1; kinds[relevance]+=1
                            reviews.append(dict(law=law,delay=delay,seed=seed,policy=arm,trial_scored_block=t-WARM+1,
                                due_scored_block=r-WARM+1,incumbent=describe(prev),incumbent_id=prev,challenger=describe(n),challenger_id=n,
                                valid_cases=int(mask.sum()),incumbent_loss_nats=float(iloss),challenger_loss_nats=float(nloss),
                                gain_nats=gain,qualified=qualifies,installed=installed,terminal=r>=N,action=action,relevance=relevance))
                        assert checked==actual
                        row=dict(law=law,delay=delay,seed=seed,policy=arm,changed_term_id=target,
                            changed_term=describe(target),first_served_scored_block=int(reached[0]+ONSET-WARM+1) if len(reached) else None,
                            blocks_from_change_to_service=int(reached[0]) if len(reached) else None,censored=not len(reached),
                            postchange_blocks=N-ONSET,blocks_serving_changed_term=int((ids[ONSET:]==target).sum()),
                            blocks_serving_a_correct_entry=int(serves.sum()),final_entry=describe(int(ids[-1])),
                            final_serves_changed_term=bool(ids[-1]==target),whole_law_representable=law!="add_cd",
                            fills=kinds['fill'],swaps=kinds['swap'],deletions=kinds['delete'],
                            left_correct_state=kinds['left_correct_state'],both_off_target=kinds['both_off_target'],
                            both_correct=kinds['both_correct'],repaired=kinds['repaired'])
                        repairs.append(row); lawrep[delay].append(row)
        group={}
        for delay in CLOCKS:
            ar=np.stack(totals[delay]); s=MODES.index("replaceable")
            search_stats={}
            for arm in SEARCH:
                rows=[r for r in lawrep[delay] if r["policy"]==arm]
                obs=[r['blocks_from_change_to_service'] for r in rows if not r['censored']]
                search_stats[arm]=dict(attained=len(obs),censored=len(rows)-len(obs),median_if_attained=median(obs) if obs else None,
                    final_target=sum(r['final_serves_changed_term'] for r in rows),**{k:sum(r[k] for r in rows) for k in
                        ('fills','swaps','deletions','left_correct_state','both_off_target','both_correct','repaired')})
            group[str(delay)]=dict(absolute={m:float(ar[:,i].mean()) for i,m in enumerate(MODES)},
                contrasts={m:contrast((ar[:,s]-ar[:,i]).tolist()) for i,m in enumerate(MODES) if i!=s},search=search_stats)
        a,b=(np.stack(totals[d]) for d in CLOCKS)
        group["delayed_minus_prompt"]={m:contrast((a[:,i]-b[:,i]).tolist()) for i,m in enumerate(MODES)}
        summary[law]=group
    save("seed_outcomes.csv",seedloss); save("seed_repair.csv",repairs); save("reviews.csv",reviews); save("seed_actions.csv",actions)
    (OUT/"ledger_summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
    parts=["# Loss, repair and censoring","Each law pairs 24 seed streams. Each seed contributes all 192 scored blocks and 12,288 valid cases. Losses are mean cumulative natural-log loss. Intervals are descriptive paired means ± 1.96 seed standard errors. The issue-state summaries apply only to the two single-correction review policies."]
    for delay,label in ((2,"Delayed release"),(1,"Prompt release")):
        ss={law:v[str(delay)] for law,v in summary.items()}
        parts += ["## "+label,table(["Policy",*NAMES.values()],[[m,*[f'{x["absolute"][m]:.2f}' for x in ss.values()]] for m in MODES])]
        ds=[]
        for m in MODES[:-1]:
            cells=[]
            for x in ss.values():
                c=x['contrasts'][m]; cells.append(f"{c['mean']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}]")
            ds.append([m,*cells])
        parts.append(table(["Replaceable minus",*NAMES.values()],ds))
        parts.append(table(["Law","Policy","Reached / 24","Censored","Median blocks if reached","At target at end","Initial or later fills","Swaps","Deletions"],
            [[NAMES[l],arm,r["attained"],r["censored"],r["median_if_attained"] if r["attained"] else "—",r["final_target"],r["fills"],r["swaps"],r["deletions"]]
             for l,x in ss.items() for arm,r in x["search"].items()]))
    parts += ["The changed target is −CD for either disjoint shift, −AB for reversal, empty for removal and +AB for stationary. In the additive law +AB alone also represents one true component. Joint recovery is impossible with one slot. Reaching empty includes a policy already serving empty at onset. Deletions count only an actual transition from occupied to empty. Terminal approvals produce no installations. The per-seed export gives time, full exposure and right censoring."]
    (OUT/"tables.md").write_text("\n\n".join(parts)+"\n")


if __name__=="__main__":
    main()
