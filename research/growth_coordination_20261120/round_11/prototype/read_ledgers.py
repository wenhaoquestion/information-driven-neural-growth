"""Readable exports computed directly from issued forecasts, effective coefficients and search evidence."""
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
PAIRS=list(combinations(range(12),2))
N,ONSET,WARM=12288,2049,384
NAMES={"strong_disjoint":"Strong disjoint pair", "weak_disjoint":"Weak disjoint pair",
       "linear_c":"Linear shift", "reverse_ab":"Reversal of AB", "stationary":"Stationary"}
GATED=("selected","blind","explicit")


def write_csv(name,rows):
    with (OUT/name).open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def table(cols,rows):
    return "\n".join("| "+" | ".join(str(v) for v in r)+" |" for r in [cols,["---"]*len(cols),*rows])


def paired(v):
    avg=mean(v); half=1.96*stdev(v)/math.sqrt(len(v))
    return dict(mean=avg,interval=[avg-half,avg+half],wins=sum(x< -1e-8 for x in v),
                ties=sum(abs(x)<=1e-8 for x in v),losses=sum(x>1e-8 for x in v))


def main():
    archive=json.loads((OUT/"controlled.json").read_text())
    policies=archive["policies"]; idx={m:i for i,m in enumerate(policies)}
    seed_rows=[]; gates=[]; actions=[]; coeffs=[]; report={}
    for law,group in archive["conditions"].items():
        dr=[]; relevant=[]
        with np.load(OUT/(law+".npz"),allow_pickle=False) as ledger:
            for row in group["seeds"]:
                seed=row["seed"]; key=f"seed_{seed}_"
                p=ledger[key+"probabilities"]; ef=ledger[key+"effective_pairs"]; y=ledger[key+"labels"][WARM:]
                probe=ledger[key+"probe_ids"][0]; evidence=ledger[key+"log_e5"][0]
                losses=np.where(y.astype(bool),-np.log(p),-np.log1p(-p))
                assert p.shape==(len(policies),N) and ef.shape==(len(policies),2,N)
                gate=np.flatnonzero((np.arange(1,N+1)%64==0)&(probe>=0)&(evidence>=math.log(10)))
                assert len(gate)<=1
                birth=int(gate[0]+1) if len(gate) else None
                start=N if birth is None else birth
                native=row["search"]["selected"]["birth"]
                assert (native["route_visit"] if native else None)==birth
                roles=list(range(12)); random.Random(seed+1000000).shuffle(roles)
                _,a,b,c,d=roles[:5]
                ab=tuple(sorted((a,b))); cd=tuple(sorted((c,d)))
                pair=PAIRS[int(probe[birth-1])] if birth else None
                anchors={m:row["search"][m]["birth"]["coordinate"] if birth else None for m in ("selected","blind")}
                if birth:
                    assert tuple(native["pair"])==pair
                diffs={}
                for m in GATED:
                    assert np.array_equal(p[idx[m],:min(N,start+1)],p[idx["rank1"],:min(N,start+1)])
                    assert np.array_equal(ef[idx[m],:,:min(N,start+1)],ef[idx["rank1"],:,:min(N,start+1)])
                    changed=np.flatnonzero(p[idx[m]]!=p[idx["rank1"]])
                    diffs[m]=int(changed[0]+1) if len(changed) else None
                g=dict(law=law,seed=seed,birth_visit=birth,censored=birth is None,
                    pre_onset_birth=bool(birth and birth<ONSET),confirmed_i=pair[0] if pair else None,
                    confirmed_j=pair[1] if pair else None,confirmed_AB=pair==ab,confirmed_CD=pair==cd,
                    confirmed_new_CD=bool(pair==cd and birth>=ONSET and law in ("strong_disjoint","weak_disjoint")) if birth else False,
                    **{m+"_anchor":v for m,v in anchors.items()},
                    **{m+"_anchor_on_AB":v in ab if v is not None else None for m,v in anchors.items()},
                    **{m+"_anchor_on_CD":v in cd if v is not None else None for m,v in anchors.items()},
                    **{m+"_first_different_issue":v for m,v in diffs.items()},
                    post_birth_visits=N-start)
                for m in (*GATED,"rank1","rank2"):
                    for offset in (1,2):
                        g[f"{m}_p_after_{offset}"]=float(p[idx[m],start+offset-1]) if start+offset<=N else None
                for m in ("blind","explicit","rank1","rank2"):
                    delta=losses[idx["selected"]]-losses[idx[m]]
                    g["selected_minus_"+m+"_before_through_close"]=float(delta[:start].sum())
                    g["selected_minus_"+m+"_postbirth_nats"]=float(delta[start:].sum())
                    g["selected_minus_"+m+"_all_nats"]=float(delta.sum())
                    if m in ("blind","explicit","rank1"):
                        assert g["selected_minus_"+m+"_before_through_close"]==0
                gates.append(g); relevant.append(g)
                costs=losses.sum(axis=1)
                dr.append(costs)
                for m,k in idx.items():
                    seed_rows.append(dict(law=law,seed=seed,policy=m,all_visits=N,total_nats=float(costs[k]),
                        nats_per_visit=float(costs[k]/N),pre_visits=ONSET-1,pre_nats=float(losses[k,:ONSET-1].sum()),
                        post_visits=N-ONSET+1,post_nats=float(losses[k,ONSET-1:].sum()),
                        matched_gate_visit=birth,post_gate_visits=N-start,post_gate_nats=float(losses[k,start:].sum())))
                    for t in sorted(set([1,ONSET-1,ONSET,ONSET+63,ONSET+511,N]+([birth] if birth else [])
                                      +([birth+1] if birth and birth<N else [])+([birth+2] if birth and birth<N-1 else []))):
                        coeffs.append(dict(law=law,seed=seed,policy=m,visit=t,AB=float(ef[k,0,t-1]),CD=float(ef[k,1,t-1])))
                    for threshold in (.2,.5,.8):
                        alarm=p[k]>=threshold
                        pos=y.astype(bool)
                        actions.append(dict(law=law,seed=seed,policy=m,threshold=threshold,visits=N,events=int(pos.sum()),
                                            nonevents=int((~pos).sum()),alarms=int(alarm.sum()),hits=int((alarm&pos).sum()),
                                            false_alarms=int((alarm&~pos).sum()),misses=int((~alarm&pos).sum()),
                                            correct_rejections=int((~alarm&~pos).sum())))
        ar=np.stack(dr); sm=idx["selected"]
        report[law]=dict(absolute={m:float(ar[:,k].mean()) for m,k in idx.items()},
            contrasts={m:paired((ar[:,sm]-ar[:,k]).tolist()) for m,k in idx.items() if m!="selected"},
            births=sum(g["birth_visit"] is not None for g in relevant),pre_onset=sum(g["pre_onset_birth"] for g in relevant),
            censored=sum(g["censored"] for g in relevant),confirmed_AB=sum(g["confirmed_AB"] for g in relevant),
            confirmed_new_CD=sum(g["confirmed_new_CD"] for g in relevant),completed_next=sum(g["post_birth_visits"]>=1 for g in relevant),
            completed_second=sum(g["post_birth_visits"]>=2 for g in relevant),
            differing_second={m:sum(g["post_birth_visits"]>=2 and g[m+"_p_after_2"]!=g["rank1_p_after_2"] for g in relevant) for m in GATED},
            postbirth_delta_per_all_seeds={m:mean(g["selected_minus_"+m+"_postbirth_nats"] for g in relevant) for m in ("blind","explicit","rank1","rank2")},
            postbirth_rows=sum(g["post_birth_visits"] for g in relevant))
    write_csv("seed_outcomes.csv",seed_rows); write_csv("seed_gates.csv",gates)
    write_csv("seed_actions.csv",actions); write_csv("coefficient_checkpoints.csv",coeffs)
    (OUT/"ledger_summary.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    laws=list(report)
    blocks=["# Controlled result tables",
        "Each cell uses all 24 paired seeds. Absolute losses are mean total nats over 12,288 scored visits per seed. Every interval is mean paired difference ± 1.96 sample standard errors across those seeds.",
        "## Absolute loss",table(["Arm",*[NAMES[l] for l in laws]],[[m,*[f'{report[l]["absolute"][m]:.2f}' for l in laws]] for m in policies]),
        "## Selected factor birth minus each comparator"]
    deltas=[]
    for m in policies:
        if m=="selected": continue
        values=[]
        for l in laws:
            c=report[l]["contrasts"][m]; lo,hi=c["interval"]
            values.append(f'{c["mean"]:+.2f} [{lo:+.2f}, {hi:+.2f}]')
        deltas.append([m,*values])
    blocks.append(table(["Comparator",*[NAMES[l] for l in laws]],deltas))
    blocks+=["## Gate and first trained forecast",
        "In each law the 24 one-route streams share the same three matched gates. The second subsequent issue is the first on which the trained addition can change a probability. Counts in the last three columns compare those actual issued probabilities with rank one.",
        table(["Law","Born","Pre-onset","No birth","Confirmed AB","Confirmed new CD","Next observed","Second observed","Selected differed","Blind differed","Explicit differed"],
              [[NAMES[l],*[r[k] for k in ("births","pre_onset","censored","confirmed_AB","confirmed_new_CD","completed_next","completed_second")],
                *[r["differing_second"][m] for m in GATED]] for l,r in report.items()])]
    (OUT/"tables.md").write_text("\n\n".join(blocks)+"\n")


if __name__=="__main__":
    main()
