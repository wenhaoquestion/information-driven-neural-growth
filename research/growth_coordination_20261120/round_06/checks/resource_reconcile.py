"""Reconcile four-slot work/storage to the exposure and route-width ledgers."""
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
EVAL=HERE.parent/"evaluation"
MODES=("fixed","adaptive","grow","full")


def expected_bytes(mode, leaves, served):
    if mode=="full":
        return 8*(5+45) + leaves*8*(5+45*10+46)
    slots, offsets, ids, incumbent, sides = 4,5,4,5,40
    review_scores = 0 if mode=="fixed" else slots
    return 8*(offsets+slots+leaves*(ids+incumbent+sides+1+review_scores)+served)


def validate(key,stream,timing):
    warm=stream["warmup"]
    counts=Counter()
    route_visits=Counter()
    file=EVAL/"ledgers"/(key+".csv.gz")
    assert hashlib.sha256(file.read_bytes()).hexdigest()==stream["ledger_sha256"]
    with gzip.open(file,"rt") as inp:
        for row in csv.DictReader(inp):
            route_visits[row["route"]]+=1
            counts["grow"]+=int(row["grow_served"])
            counts["adaptive"]+=int(row["adaptive_served"])
    n=sum(route_visits.values())
    counts["full"],counts["fixed"]=45*n,4*n
    assert n==stream["deployment"]["n"] and route_visits==stream["deployment"]["visits_by_route"]
    assert warm["leaves"]<32 and warm["candidate_side_updates"]==45*warm["n"]
    reviews=sum(k//64 for k in route_visits.values())
    result={}
    for a in MODES:
        k=45 if a=="full" else 4
        final=stream["accounting_final"][a]
        begin=stream["accounting_initial"][a]
        rank=0 if a=="full" else warm["leaves"]*45
        assert final["commission"]["ranked_candidates"]==rank
        assert final["commission"]["ranking_offset_entries"]==10*rank
        assert final["candidate_forecasts"]==final["candidate_updates"]==k*n
        assert final["served_candidate_forecasts"]==final["served_candidate_updates"]==counts[a]
        assert final["proposal_forecasts"]==final["proposal_updates"]==k*n-counts[a]
        assert final["proposal_reviews"]==(reviews if a in ("grow","adaptive") else 0)
        for c in (begin, final):
            width=sum(map(len,c["selected"].values()))
            assert expected_bytes(a,warm["leaves"],width)==c["state_array_bytes"]
        result[a]=dict(served_forecasts=counts[a], shadow_forecasts=k*n-counts[a],
                       deployed_total_candidate_updates=k*n,
                       warm_plus_deployed_side_updates=warm["candidate_side_updates"]+k*n,
                       commission_numpy_bytes=begin["state_array_bytes"],
                       peak_numpy_bytes=stream["peak_state_array_bytes"][a])
    total_us={}
    for mode in (*MODES,"full_native"):
        durations=[sum(p["deploy_ns"][mode].values())/n/1000 for p in timing["passes"]]
        total_us[mode]=sorted(durations)[len(durations)//2]
    return dict(warm_labels=warm["n"],scored_labels=n,live_routes=warm["leaves"],
                warm_candidate_side_updates=warm["candidate_side_updates"],
                reviews_per_adaptive_arm=reviews,work_and_bytes=result,
                median_total_head_us_per_row=total_us,
                warm_plus_deployment_update_reduction=1-result["fixed"]["warm_plus_deployed_side_updates"]
                                /result["full"]["warm_plus_deployed_side_updates"])


if __name__=="__main__":
    streams=json.loads((EVAL/"results.json").read_text())["streams"]
    timing=json.loads((EVAL/"timing.json").read_text())["streams"]
    data={k:validate(k,v,timing[k]) for k,v in streams.items()}
    output=json.dumps(data,indent=2,allow_nan=False)+"\n"
    (HERE/"resource_reconciliation.json").write_text(output)
    print(output)
