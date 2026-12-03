"""Link original nominations to fresh outcomes and service until the next actual edit."""
import csv
import gzip
import json
from pathlib import Path

import numpy as np

from scores import ARMS, OUT, LAWS, MODES, SEEDS, entropy


def termset(ids):
    return {int(i) for i in ids if i>0}


def main():
    with (OUT/"review_service.csv").open("w",newline="") as dest:
        writer=None
        for law in LAWS:
            with gzip.open(OUT/f"{law}.jsonl.gz","rt") as events, np.load(OUT/f"{law}.npz") as pack:
                for seed,raw in zip(SEEDS,events,strict=True):
                    record=json.loads(raw);assert record["seed"]==seed
                    get=lambda k:pack[f"seed_{seed}_{k}"]
                    y,valid,theta,truth=(get(k) for k in ("labels","valid","true_probabilities","true_entry_ids"))
                    p,op=get("probabilities"),get("oracle_probabilities")
                    sh,osh=get("shadow_probabilities"),get("oracle_shadow_probabilities")
                    ids,oids=get("active_ids"),get("oracle_active_ids")
                    exact,oexact=get("function_match"),get("oracle_function_match")
                    for ci,d in enumerate((2,1)):
                        clock=record["clocks"][str(d)]
                        for i,mode in enumerate((*MODES[6:],"named")):
                            named=mode=="named"
                            path=clock["oracle"] if named else clock["policies"][mode]
                            rank={e["block_id"]:e for e in path["rankings"]}
                            reviews=path["reviews"]
                            installed=[e["effective_issue_id"] for e in reviews if e["installed"]]
                            issued=op[ci] if named else p[ci,6+i]
                            shadow=osh[ci] if named else sh[ci,i]
                            states=oids[ci] if named else ids[ci,6+i]
                            match=oexact[ci] if named else exact[ci,6+i]
                            nblock=valid.sum(axis=1)
                            targets=[termset(t) for t in truth]
                            active=[termset(s) for s in states]
                            false_mask=np.array([bool(s-t) for s,t in zip(active,targets)])
                            missing_mask=np.array([bool(t-s) for s,t in zip(active,targets)])
                            prefix=lambda x:np.r_[0,np.cumsum(x)]
                            totals=[prefix(v) for v in (nblock,nblock*match,nblock*false_mask,nblock*missing_mask,
                                (entropy(issued,y)*valid).sum(axis=1),(entropy(issued,theta)*valid).sum(axis=1))]
                            changed=np.flatnonzero(np.any(states[25:]!=states[24:-1],axis=1))+25
                            assert changed.tolist()==installed
                            for e in reviews:
                                t=e["block_id"];r=rank[t];before=e["release_before_issue"]
                                lo=216 if before is None else before
                                hi=next((k for k in installed if k>lo),216)
                                actual=termset(states[lo]) if lo<216 else set()
                                exposed=set(truth[t]);exposed.discard(0)
                                candidate={j for j in (e["anchor_id"],e["nominee_id"]) if j}
                                actual_inc=termset(states[t])
                                hs=r["incumbent_loss"]-r["winner_loss"]
                                er=float((entropy(issued[t],theta[t])-entropy(shadow[t],theta[t]))[valid[t]].sum())
                                f=e["gain"]
                                den,nexact,false,miss,actlog,actrisk=(v[hi]-v[lo] for v in totals)
                                row=dict(law=law,seed=seed,delay=d,policy=mode,
                                    phase="stable" if t<56 else "changed",origin=t,release_before_issue=before,
                                    A=e["anchor_id"],incumbent=e["incumbent_id"],nominee=e["nominee_id"],
                                    incumbent_exact=int(actual_inc==exposed),nominee_exact=int(candidate==exposed),
                                    nominee_includes_false=int(bool(candidate-exposed)),
                                    added_false_terms=len((candidate-actual_inc)-exposed),
                                    historical_rows=r["history_valid_rows"],historical_gain=hs,
                                    historical_gain_per_row=hs/r["history_valid_rows"] if r["history_valid_rows"] else None,
                                    fresh_cases=e["valid_count"],fresh_gain=f,
                                    fresh_gain_per_case=f/e["valid_count"] if e["valid_count"] else None,
                                    fresh_conditional_expected_gain=er,qualified=int(e["qualified"]),
                                    installed=int(e["installed"]),terminal=int(e["terminal"]),
                                    effective_issue=e["effective_issue_id"],actual_next_state=" ".join(map(str,sorted(actual))),
                                    through_issue_exclusive=hi,subsequent_cases=den,
                                    subsequent_exact_cases=int(nexact),
                                    subsequent_false_cases=false,subsequent_missing_true_cases=miss,
                                    subsequent_observed_loss=actlog,subsequent_expected_loss=actrisk)
                                if writer is None:
                                    writer=csv.DictWriter(dest,fieldnames=list(row));writer.writeheader()
                                writer.writerow(row)


if __name__=="__main__":main()
