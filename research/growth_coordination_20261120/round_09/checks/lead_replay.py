"""Independently rescore paired forecasts and count both shadow and learned-pair work."""
import hashlib
import itertools
import json
import math
from pathlib import Path
from statistics import fmean

import numpy as np

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent/"prototype"
PAIRS=list(itertools.combinations(range(12),2))


def check_condition(study,condition):
    path=STUDY/f"{condition}_ledger.npz"
    with path.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==study["ledgers"][path.name]
    draws=[]
    with np.load(path,allow_pickle=False) as ledger:
        for row in study["conditions"][condition]["seeds"]:
            pref=f"seed_{row['seed']}_"
            labels=ledger[pref+"labels"][study["warm_rows"]:].astype(bool)
            p=ledger[pref+"probabilities"]
            probe=ledger[pref+"probe_ids"]
            log5=ledger[pref+"log_e5"]
            log4=ledger[pref+"log_e4"]
            measures={}
            for i,name in enumerate(study["search_policies"]):
                prob=p[study["policies"].index(name)]
                nll=math.fsum(np.where(labels,-np.log(prob),-np.log1p(-prob)))
                assert abs(nll-row["policies"][name]["loss_nats"])<1e-8
                ids=probe[i]
                age=serving=0
                active=set()
                starts=exits=0
                for j,pair in enumerate(ids):
                    serving+=len(active)
                    if pair<0:
                        assert age==0
                        continue
                    assert pair not in active
                    starts+=age==0
                    age+=1
                    if name=="early" and 8<=age<64 and log4[i,j]<=-math.log(16):
                        age=0
                        exits+=1
                    elif age==64:
                        if log5[i,j]>=math.log(10):
                            active.add(pair)
                        age=0
                shadow=int(np.sum(ids>=0))
                actual=row["policies"][name]["work"]
                assert serving==actual["served_pair_products"] and shadow==actual["shadow_pair_products"]
                assert len(active)==actual["admissions"]
                measures[name]=dict(nll=nll,serving=serving,shadow=shadow,total=serving+shadow,
                                    candidate_starts=starts,abandonments=exits)
            delta={k:v-measures["fixed64"][k] for k,v in measures["early"].items()}
            draws.append(delta)
    return dict(seed_count=len(draws),mean_early_minus_fixed={k:fmean(d[k] for d in draws) for k in draws[0]},
                wins=sum(d["nll"]< -1e-9 for d in draws),ties=sum(abs(d['nll'])<=1e-9 for d in draws))


if __name__=="__main__":
    study=json.loads((STUDY/"results.json").read_text())
    data={k:check_condition(study,k) for k in study["conditions"]}
    (HERE/"lead_replay.json").write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")
    for k,d in data.items():
        v=d["mean_early_minus_fixed"]
        print(k,v["nll"],v["shadow"],v["serving"],v["total"])
