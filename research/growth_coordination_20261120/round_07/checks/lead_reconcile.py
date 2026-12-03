"""Rescore sealed study exports and verify review calendars independently of study counters."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent/"prototype"
EVAL = HERE.parent/"evaluation"
SCHEDULES = ("dense", "square")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def synthetic(results, condition):
    group = results["conditions"][condition]
    policy = group["policies"]
    gaps, savings = [], []
    path = STUDY/f"{condition}_ledger.npz"
    with np.load(path, allow_pickle=False) as ledger:
        for seed in group["seeds"]:
            pre = f"seed_{seed['seed']}_"
            y = ledger[pre+"labels"][results["warm_rows"]:].astype(bool)
            forecasts = ledger[pre+"probabilities"]
            loss, charges = {}, {}
            for schedule in SCHEDULES:
                name = schedule+"_share"
                arc = seed["policies"][name]
                p = forecasts[policy.index(name)]
                loss[schedule] = math.fsum(np.where(y,-np.log(p),-np.log1p(-p)))
                assert abs(loss[schedule]-arc["loss_nats"])<1e-7
                events = {e["step"]: e for e in arc["admissions"]}
                residents = set(arc["initial_served"])
                shadow = 0
                for pos in range(0,len(y),64):
                    sweep, slot = divmod(pos//64,16)
                    active = (schedule=="dense" or math.isqrt(sweep)**2==sweep)
                    n = min(64,len(y)-pos)
                    if active and slot not in residents:
                        shadow += n
                    event = events.get(pos+n)
                    if event:
                        assert active and slot == event["incoming"] and slot not in residents
                        residents.remove(event["outgoing"])
                        residents.add(slot)
                assert shadow == arc["work"]["proposal_forecasts"] == arc["work"]["proposal_updates"]
                charges[schedule] = shadow
            gaps.append(loss["square"]-loss["dense"])
            savings.append(charges["dense"]-charges["square"])
    return {"ledger_sha256":sha(path),"seeds":len(gaps),"mean_square_minus_dense_nats":math.fsum(gaps)/len(gaps),
            "mean_pairs_saved":math.fsum(savings)/len(savings),"count_dense_lower_loss":sum(g>0 for g in gaps)}


def public(common, official, name):
    path = EVAL/f"ledgers/{name}.csv.gz"
    checker = common["streams"][name]
    archive = official["streams"][name]
    assert sha(path)==archive["ledger_sha256"]
    with gzip.open(path,"rt",newline="") as f:
        rows=list(csv.DictReader(f))
    outcomes={}
    for schedule in SCHEDULES:
        aid=schedule+"_share"
        a=checker["arms"][schedule]
        events={}
        probs=[]
        shadow=0
        for r in rows:
            p=float(r[aid+"_p"])
            probs.append(-math.log(p) if int(r["y"]) else -math.log1p(-p))
            shadow += int(r[aid+"_probe"] != "")
            if r[aid+"_admit"] != "":
                events.setdefault(r["route"],[]).append(dict(t=int(r["local_visit"]),timestamp=r["timestamp"],
                    incoming=int(r[aid+"_admit"]),outgoing=int(r[aid+"_evict"])))
        assert events==a["admissions"]
        assert shadow == a["shadow_pairs"] == archive["final"][aid]["proposal_updates"]
        loss=math.fsum(probs)
        assert abs(loss-archive["loss_nats"][aid])<1e-8
        outcomes[schedule]=loss
    gap=outcomes["square"]-outcomes["dense"]
    return dict(ledger_sha256=sha(path),rows=len(rows),all_admission_ids_and_times_match=True,
                primary_square_minus_dense_nats=gap,common_clock_square_minus_dense_nats=checker["square_minus_dense_nats"],
                same_saved_pairs=checker["dense_minus_square_candidate_pairs"])


if __name__=="__main__":
    study=json.loads((STUDY/"results.json").read_text())
    official=json.loads((EVAL/"results.json").read_text())
    extra=json.loads((HERE/"common_clock.json").read_text())
    out={"synthetic":{n:synthetic(study,n) for n in study["conditions"]},
         "public":{n:public(extra,official,n) for n in official["streams"]}}
    (HERE/"lead_reconciliation.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(json.dumps(out,indent=2))
