"""Direct likelihood reconstruction from the sealed binary predictions and inputs."""
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent/"prototype"
OFFSETS=np.arange(-2.,3.)


def audit_condition(r,condition):
    xs=list(itertools.combinations(range(r["width"]),2))
    counters=Counter()
    maxerr=0.
    gaps={k:[] for k in ("growing_minus_fixed4","growing_minus_linear","growing_minus_full")}
    path=STUDY/f"{condition}_ledger.npz"
    with path.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==r["ledgers"][path.name]
    with np.load(path,allow_pickle=False) as data:
        for row in r["conditions"][condition]["seeds"]:
            stem=f"seed_{row['seed']}_"
            p=data[stem+"probabilities"]
            q=p[r["policies"].index("growing")]
            masks=data[stem+"feature_masks"][r["warm_rows"]:]
            y=data[stem+"labels"][r["warm_rows"]:].astype(bool)
            true_pair=tuple(sorted((row["A"],row["B"])))
            probes=data[stem+"probe_ids"]
            nll={}
            for k,probs in zip(r["policies"],p,strict=True):
                loss=-np.log(np.where(y,probs,1-probs))
                nll[k]=math.fsum(loss)
                assert abs(nll[k]-row["policies"][k]["loss_nats"])<1e-7
            for k in ("fixed4","linear","full"):
                gaps["growing_minus_"+k].append(nll["growing"]-nll[k])
            for review in row["reviews"]:
                lo,hi=review["start"]-1,review["step"]
                win=slice(lo,hi)
                i,j=review["pair"]
                assert hi-lo==64 and np.all(probes[win]==xs.index((i,j)))
                same=((masks[win]>>i)^(masks[win]>>j)) & 1
                v=1.-2.*same
                eta=np.log(q[win])-np.log1p(-q[win])
                alt=eta[:,None]+v[:,None]*OFFSETS
                sign=1.-2.*y[win]
                delta=np.logaddexp(0.,sign*eta)[:,None]-np.logaddexp(0.,sign[:,None]*alt)
                cum=delta.cumsum(axis=0)
                bf=np.logaddexp.reduce(cum[-1])-math.log(5)
                maxerr=max(maxerr,abs(bf-review["log_lr"]))
                assert (bf>=math.log(10))==review["admitted"]
                altbf=np.logaddexp.reduce(cum[:,[0,1,3,4]],axis=1)-math.log(4)
                hits=np.flatnonzero(altbf[7:63]<=-math.log(16))
                is_true=(condition=="parity" and (i,j)==true_pair and lo+1>=r["onset"])
                counters["complete_reviews"]+=1
                counters["accepted_original"]+=int(review["admitted"])
                counters["complete_true_windows"]+=int(is_true)
                counters["original_case_exposures"]+=hi-lo
                if len(hits):
                    used=int(hits[0])+8
                    counters["would_stop_early"]+=1
                    counters["would_stop_later_passing"]+=int(review["admitted"])
                    counters["would_stop_true_windows"]+=int(is_true)
                    counters["original_suffix_exposures"]+=64-used
    assert maxerr<1e-7
    return {"reconstructed":dict(counters),"maximum_log_evidence_discrepancy_nats":maxerr,
            "mean_cumulative_loss_differences":{k:math.fsum(a)/len(a) for k,a in gaps.items()}}


if __name__=="__main__":
    study=json.loads((STUDY/"results.json").read_text())
    result={k:audit_condition(study,k) for k in study["conditions"]}
    (HERE/"evidence.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result,indent=2))
