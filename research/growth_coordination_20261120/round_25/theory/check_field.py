"""Reconcile published aggregate evaluations and original policy summaries. No hourly data."""

import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from itertools import combinations, product
import json
from math import fsum, isclose
from pathlib import Path
from statistics import median


EVAL = Path(__file__).resolve().parents[1]/"evaluation"
CLOCKS = {"delayed":2,"prompt":1}
FEATURES = [tuple([int(h>=j) for j in range(1,24)]+[int(kind==i) for i in range(3)])
            for h,kind in product(range(24),range(3))]
PAIRS = ("domain_direct","direct","domain_staged","staged","domain_fixed_pair","fixed_pair","band")
CONTRASTS = ("domain_direct_vs_direct","domain_staged_vs_staged","domain_fixed_pair_vs_fixed_pair",
             "domain_direct_vs_domain_fixed_pair","domain_direct_vs_band","domain_direct_vs_bank",
             "domain_direct_vs_global","domain_direct_vs_base")


def read(p):
    return json.loads(p.read_bytes())


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def eq(a,b):
    assert isclose(a,b,abs_tol=1e-8,rel_tol=0),(a,b)


def reach(axes):
    return {tuple(bits[j] for j in axes) for bits in FEATURES}


def partition(axes):
    regions=defaultdict(list)
    for row,bits in enumerate(FEATURES):
        regions[tuple(bits[j] for j in axes)].append(row)
    return frozenset(tuple(indices) for indices in regions.values())


def states(path):
    out=defaultdict(Counter)
    service=defaultdict(dict)
    transitions=defaultdict(list)
    with gzip.open(path,"rt") as src:
        for line in src:
            row=json.loads(line)
            c,t=row["clock"],row["block"]
            if row["kind"]=="issue" and t>=24:
                for arm in PAIRS:
                    meta=row["arms"][arm]
                    axes,ix=meta["state"]
                    service[c,arm][t]=meta["state"]
                    bits=reach(axes)
                    out[c,arm][f"service_{len(bits)}"]+=1
                    if len(axes)==2 and len(bits)==3:
                        assert all(ix[2*a+b]==5 for a,b in set(product((0,1),repeat=2))-bits)
                    rank=meta["ranking"]
                    if rank is None:
                        continue
                    assert t in range(24,48,3+CLOCKS[c])
                    assert rank["history_block_ids"]==list(range(t-CLOCKS[c]-3,t-CLOCKS[c]+1))
                    cnt=out[c,arm]
                    cnt["openings"]+=1
                    cand=[v for v in rank["candidates"] if len(v["features"])==2]
                    cnt["raw_pairs"]+=len(cand)
                    valid=[v for v in cand if v["eligible"]]
                    cnt["eligible_pairs"]+=len(valid)
                    three=sum(len(reach(v["features"]))==3 for v in valid)
                    cnt["eligible_three"]+=three
                    if arm in ("fixed_pair","domain_fixed_pair"):
                        assert len(cand)==325
                    if arm=="band":
                        assert all(v["features"][1]<23 for v in cand) and len(cand)==253
                    if arm in ("direct","staged","fixed_pair"):
                        assert three==0
                    if arm.startswith("domain_"):
                        cmp=rank["comparison"]
                        cnt["aware_offer_diff"]+=cmp["four_cell_state"]!=cmp["domain_state"]
                    if arm in row.get("audit_openings",{}):
                        cmp=row["audit_openings"][arm]["ranking"]["comparison"]
                        assert cmp["four_cell_state"]==rank["challenger_state"]
                        cnt["original_offer_diff"]+=cmp["four_cell_state"]!=cmp["domain_state"]
            elif row["kind"]=="release":
                for arm in ("direct","domain_direct","staged","domain_staged"):
                    review=row["arms"][arm]["review"]
                    if review is None:
                        continue
                    eff=review["effective_issue_id"]
                    if review["origin"]==44:
                        assert review["terminal"]
                    if review["terminal"]:
                        assert eff is None
                    if eff is not None:
                        assert eff==review["origin"]+3+CLOCKS[c]
                    transitions[c,arm].append((review["origin"],review["decision_role"],eff,review["post_state"]))
    for (c,a),values in service.items():
        assert list(values)==list(range(24,48))
        for t,role,eff,st in transitions[c,a]:
            if eff is not None:
                assert values[eff]==st
    return out,service,transitions


def score(site, prices):
    d=EVAL/site
    origin=read(d/"execution_receipt.json")
    assert origin["status"]=="passed"
    for file in ("issues.jsonl.gz","work.json"):
        assert digest(d/file)==origin["sha256"][file]
    report=read(d/"results.json")
    assert report["original_panel_sha256"]==origin["sha256"]["panels.csv.gz"]
    assert report["primary"]=="permanent/delayed/domain_direct_vs_direct/withheld"
    op,issued,transitions=states(d/"issues.jsonl.gz")
    counts=read(d/"work.json")
    mechanism=read(d/"mechanism.json")
    assert digest(d/"nominee_displacement.csv")==mechanism["output_sha256"]["nominee_displacement.csv"]
    with (d/"nominee_displacement.csv").open(newline="") as f:
        displacements=list(csv.DictReader(f))
    if prices:
        timing=read(d/"standalone_costs.json")
        assert timing["execution_receipt_sha256"]==digest(d/"execution_receipt.json")
    for c,cl in report["scenarios"]["permanent"]["clocks"].items():
        g=cl["all"]
        assert len(cl["months"])==24 and len(g["arms"])==18
        base=g["arms"]["domain_direct"]["a"]["withheld"]
        pair=g["comparisons"][CONTRASTS[0]]
        print(site,c,"valid/intended audit",base["valid"],base["intended"],"budget",g["budget"])
        ranked=sorted((v["a"]["withheld"]["additive_nats"],arm) for arm,v in g["arms"].items())
        print("absolute losses",[(a,round(v,4)) for v,a in ranked] if base["valid"] else "no measured loss")
        for name in CONTRASTS:
            first,second=name.split("_vs_")
            rec=g["comparisons"][name]
            part=rec["a"]["withheld"]
            orig,aware=(g["arms"][a]["a"]["withheld"] for a in (second,first))
            eq(orig["additive_nats"]-aware["additive_nats"],part["additive_nats"])
            eq(fsum(x["additive_nats"] for x in part["by_class"].values()),part["additive_nats"])
            assert part["intended"]==part["valid"]+part["missing"]
            for key in ("additive_nats","lower_nats","upper_nats","valid","intended"):
                eq(part[key],fsum(v["comparisons"][name]["a"]["withheld"][key] for v in cl["months"].values()))
            hits=rec["schedules"]["a"]
            h1,h0=(g["arms"][a]["schedules"]["a"]["all"] for a in (first,second))
            eq(h1["additive_observed_hits"]-h0["additive_observed_hits"],hits["additive_observed_hit_gain"])
            print(name,"measured/quiet/busy, bound, A-plan gain/bounds",part["observed_nats"],
                  *(part["by_class"][j]["nats"] for j in ("quiet","busy")),
                  part["lower_nats"],part["upper_nats"],hits["observed_hit_gain"],hits["lower"],hits["upper"])
        print("changed direct hourly probabilities (all months)",pair["changed_a"],"changed months",
              [mo for mo,v in cl["months"].items() if v["comparisons"][CONTRASTS[0]]["changed_a"]])
        print("class completion intervals",[(k,v["class_gain_lower_nats"],v["class_gain_upper_nats"])
               for k,v in pair["a"]["withheld"]["by_class"].items()])
        for arm in PAIRS:
            oper=op[c,arm]
            timeline=[(t,st[0]) for t,st in issued[c,arm].items() if t==24 or issued[c,arm][t-1][0]!=st[0]]
            print(arm,"work",dict(oper),"axes changes",timeline)
            if arm in ("domain_direct","direct"):
                print("decisions (opening,role,effective,served axes)",[(t,r,eff,st[0]) for t,r,eff,st in transitions[c,arm]])
                offers=[v for v in displacements if v["arm"]==arm and v["clock"]==c and v["changes_nominee"]=="True"]
                assert len(offers)==oper["aware_offer_diff" if arm=="domain_direct" else "original_offer_diff"]
                print("different nominee on same history (origin,original/domain choice,terminal)",
                      [(int(v["origin"]),v["prior_confirmation_choice"],v["domain_confirmation_choice"],v["terminal"]) for v in offers])
        for arm in ("direct","domain_direct","fixed_pair","domain_fixed_pair","band"):
            w=counts["clocks"][c]["arms"][arm]
            peak=w["peak_state_array_bytes"]
            search=w["scored"]
            print(arm,"scored structural/eligible; leaf-offset options; peak residual numeric bytes",
                  search["structural_candidates"],search["eligible_candidates"],search["scored_leaf_offset_options"],peak)
            if prices:
                t=timing["clocks"][c][arm]; passes=t["passes_ns"]
                assert len(passes)==3
                for v in passes:
                    for phase,elapsed in v["standalone"].items():
                        assert elapsed==sum(amounts.get(phase,0) for key,amounts in v.items() if key!="standalone")
                n=origin["intended_scored_hours"]
                def us(component,phases):
                    return median(sum(v[component].get(k,0) for k in phases) for v in passes)/(n*1000)
                measured=(us("standalone",("cut_issue","scored_issue")),us("residual",("cut_issue","scored_issue")),
                          us("standalone",("scored_release","terminal_release")))
                for x,k in zip(measured,("median_scored_issue_us_per_hour","incremental_issue_us_per_hour","median_scored_release_us_per_hour")):
                    eq(x,t[k])
                print(arm,"standalone issue / residual issue / standalone release us per hour",*measured)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prices",action="store_true",help="Include the separately published standalone timing receipt.")
    args=parser.parse_args()
    pairs=list(combinations(range(26),2))
    assert Counter(len(reach(pair)) for pair in pairs)=={3:256,4:69}
    assert len({partition(pair) for pair in pairs})==323
    for site in ("broadway","fremont"):
        score(site,args.prices)
