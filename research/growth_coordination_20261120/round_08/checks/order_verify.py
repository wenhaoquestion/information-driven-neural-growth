"""Compare the identity forecast with the primary ledger and reconstruct shuffled work by block."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import random
import struct

HERE=Path(__file__).resolve().parent
EVAL=HERE.parent/"evaluation"
PAIRS=list(combinations(range(45),2))
B=64


def expected_work(arm,ordering,reviewed_union=None):
    events=defaultdict(dict)
    for event in arm["admission_events"]:
        r=event["route"]
        end=event["route_visit"]
        assert end not in events[r] and end%B==0
        events[r][end]=tuple(event["pair"])
    grand=Counter()
    union_probes=set()
    union_reviews=set()
    a=arm["accounting"]
    for route,n in a["route_visits"].items():
        served=[]
        probed=set()
        reviewed=set()
        slots=set()
        for lo in range(0,n,B):
            width=min(n-lo,B)
            grand["served_pair_products"]+=len(served)*width
            if len(served)==4:
                grand["stopped_capacity_visits"]+=width
                continue
            slot=lo//B%len(ordering)
            slots.add(slot)
            pair=PAIRS[ordering[slot]]
            if pair in served:
                grand["skipped_resident_visits"]+=width
                continue
            probed.add(pair)
            grand["shadow_pair_products"]+=width
            if width==B:
                reviewed.add(pair)
                grand["reviews"]+=1
            if lo+width in events[int(route)]:
                assert width==B and events[int(route)][lo+width]==pair
                served.append(pair)
                grand["admissions"]+=1
        assert [list(u) for u in served]==a["selected"][route]
        expected={"distinct_positions_reached":len(slots),"distinct_pairs_physically_probed":len(probed),
                  "distinct_pairs_completely_reviewed":len(reviewed)}
        assert expected==arm["route_coverage"][route]
        union_probes|=probed
        union_reviews|=reviewed
    assert len(union_probes)==arm["distinct_pairs_probed_any_route"]
    assert len(union_reviews)==arm["distinct_pairs_reviewed_any_route"]
    if reviewed_union is not None:
        reviewed_union.update(union_reviews)
    keys=("served_pair_products","shadow_pair_products","stopped_capacity_visits","skipped_resident_visits","reviews","admissions")
    for key in keys:
        assert grand[key]==a[key],key
    return {key:grand[key] for key in keys}


def check(stream, values, permutations):
    canonical=values["canonical"]
    path=EVAL/"ledgers"/(stream+".csv.gz")
    digest=hashlib.sha256()
    counted=Counter()
    n=0
    losses=defaultdict(list)
    events=[]
    with gzip.open(path,"rt",newline="") as src:
        for row in csv.DictReader(src):
            n+=1
            y=int(row["y"])
            digest.update(struct.pack(">dd",float(row["p_grow"]),float(row["eta_grow"])))
            for arm in ("grow","main","fixed4","full"):
                eta=float(row["eta_"+arm])
                signed=(1-2*y)*eta
                losses[arm].append(max(signed,0)+math.log1p(math.exp(-abs(signed))))
            counted["served_pair_products"]+=len(row["served"].split(",")) if row["served"] else 0
            counted["shadow_pair_products"]+=bool(row["probe"])
            counted["reviews"]+=int(row["review"])
            if row["admit"]:
                counted["admissions"]+=1
                events.append([n,int(row["route"]),int(row["local_visit"]),list(PAIRS[int(row["admit"])])])
    c=canonical["accounting"]
    assert digest.hexdigest()==canonical["issued_probability_logit_sha256"] and n==values["n"]
    canonical_expected=expected_work(canonical,list(range(990)))
    for k in ("served_pair_products","shadow_pair_products","reviews","admissions"):
        assert counted[k]==canonical_expected[k]==c[k]
    assert events==[[e["step"],e["route"],e["route_visit"],e["pair"]] for e in canonical["admission_events"]]
    official={m:math.fsum(ll) for m,ll in losses.items()}
    assert abs(official["grow"]-canonical["stable_loss"])<1e-9
    shuffled={}
    reviewed_union=set()
    for seed,arm in values["all_eight"].items():
        order=list(range(990))
        random.Random(int(seed)).shuffle(order)
        assert order==permutations[seed]["ordered_pair_ids"] and len(set(order))==990
        assert abs(arm["stable_loss"]-official["grow"]-arm["paired_minus_canonical"])<1e-9
        checked=expected_work(arm,order,reviewed_union)
        shuffled[seed]={"work":checked,"loss_minus_main":arm["stable_loss"]-official["main"],
                        "loss_minus_fixed4":arm["stable_loss"]-official["fixed4"],
                        "loss_minus_full":arm["stable_loss"]-official["full"]}
    with path.open("rb") as f:
        ledger_sha=hashlib.file_digest(f,"sha256").hexdigest()
    return {"n":n,"identity_matches_primary_all_forecasts_logits_admissions":True,"primary_ledger_sha256":ledger_sha,
            "primary_losses":official,"canonical_reconstructed_work":canonical_expected,"order_checks":shuffled,
            "distinct_pairs_completely_reviewed_across_eight_separate_replays":len(reviewed_union)}


if __name__=="__main__":
    results=json.loads((HERE/"order_results.json").read_bytes())
    permutations=json.loads((HERE/"order_permutations.json").read_bytes())
    report={name:check(name,stream,permutations) for name,stream in results["streams"].items()}
    assert len(report)==4
    (HERE/"order_verification.json").write_text(json.dumps(report,indent=1)+"\n")
    print("All four primary forecast/logit traces and all 36 work traces matched.")
