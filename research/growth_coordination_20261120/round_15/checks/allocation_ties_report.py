"""Render the tie sensitivity results from the completed schedules and numerical output."""

import json
from fractions import Fraction
from pathlib import Path


HERE=Path(__file__).resolve().parent


def f(value):
    return float(Fraction(value))


def pretty(value):
    return f"{f(value):,.2f}"


def interval(row,low,high):
    a,b=row[low],row[high]
    return pretty(a) if Fraction(a)==Fraction(b) else f"[{pretty(a)}, {pretty(b)}]"


def main():
    report=json.loads((HERE/"allocation_ties.json").read_bytes())
    primary_path=HERE/"allocation.json"
    det=json.loads(primary_path.read_bytes()) if primary_path.is_file() else None
    if det:
        assert det["panel_sha256"]==report["panel_sha256"]
    clocks=report["clocks"]
    delayed=clocks["delayed"]["all"]["contrasts"]["separate_minus_joint"]
    prompt=clocks["prompt"]["all"]["contrasts"]["separate_minus_joint"]
    text=["# Sensitivity of directional coverage to tied forecasts","",
          f'Across 1,746 shifts, the separate gate covers **{pretty(delayed["lower"])} more events in expectation** than the standard joint gate on the delayed clock after averaging over tied schedules. Missing labels cancel in that contrast. On the prompt clock, the sharp range is **{interval(prompt,"lower","upper")} events**. All between-gate differences in inclusion probabilities occur in 2024. An event is a direction-hour with at least 25 reported bicycle passages.',"",
          "Each month, hours tied at the probability cutoff share the remaining shifts equally in expectation. An eligible direction tie splits that hour’s selection probability equally. Every realized schedule uses the full monthly budget. [Registered tie rule](allocation_ties_protocol.md) · [Calculation and sharp bounds](allocation_ties_method.md)","",
          "## Separate gate minus standard joint gate","",
          "| Release clock | Window | Shifts | Months with different inclusion weights | Expected known-hit difference | Sharp expected-hit difference | Deterministic paired bounds |",
          "|---|---|---:|---:|---:|---:|---:|"]
    for c in ("delayed","prompt"):
        st=clocks[c]
        for label,r in [*st["years"].items(),("combined",st["all"])]:
            periods=[v for m,v in st["months"].items() if label=="combined" or m.startswith(label)]
            def unequal(v):
                return Fraction(v["contrasts"]["separate_minus_joint"]["shared_selection_mass"]) < v["models"]["separate"]["shifts"]
            s=r["contrasts"]["separate_minus_joint"]
            drange="pending"
            if det:
                d=det["clock_results"][c]
                dt=(d["all"] if label=="combined" else d["years"][label])["arms"]["separate"]["vs_joint"]
                drange=interval(dt,"lower","upper")
            text.append(f'| {c.title()} | {label} | {r["models"]["separate"]["shifts"]:,} | {sum(map(unequal,periods))}/{len(periods)} | {pretty(s["expected_known_hit_difference"])} | {interval(s,"lower","upper")} | {drange} |')
    text.extend(["","Expected differences average over tie-breaking, conditional on the realized label panel. Unknown labels vary over all binary completions. Shared inclusion mass cancels in the paired interval. Bounds for deterministic shifts use the registered hash tie rule. [Deterministic analysis](allocation.json) · [Exact rational results, including all pairwise contrasts](allocation_ties.json)","",
                 "## Coverage across all 24 issues","",
                 "Expected coverage bounds vary the missing labels and average over tied optimal schedules. Attainable hit ranges allow both a favorable or unfavorable optimal schedule and a completion of missing labels. They describe how far outcomes could range if the ties were resolved with outcome knowledge.","",
                 "| Arm | Delayed expected hits | Delayed attainable hits | Prompt expected hits | Prompt attainable hits |",
                 "|---|---:|---:|---:|---:|"])
    order=["separate","joint",*[a for a in clocks["delayed"]["all"]["models"] if a not in ("separate","joint","uniform")],"uniform"]
    for arm in order:
        ds=[clocks[c]["all"]["models"][arm] for c in ("delayed","prompt")]
        cells=[]
        for d in ds:
            cells.extend([interval(d,"expected_hits_lower","expected_hits_upper"),f'{d["attainable_hits_min"]:,}–{d["attainable_hits_max"]:,}'])
        text.append("| "+" | ".join([arm.replace("_"," "),*cells])+" |")
    text.extend(["","## Where choices were tied","",
                 "| Clock | Gate | Months with a partially selected cutoff group | Hours at monthly cutoffs, summed | Slots in cutoff groups, summed | Eligible hours with a direction tie |",
                 "|---|---|---:|---:|---:|---:|"])
    for c in ("delayed","prompt"):
        for arm in ("separate","joint"):
            d=clocks[c]["all"]["models"][arm]
            text.append(f'| {c.title()} | {arm} | {d["partial_cutoff"]}/24 | {d["cutoff_hours"]:,} | {d["cutoff_slots"]:,} | {d["eligible_direction_tie_hours"]:,} |')
    text.extend(["","The exact file includes these quantities, cutoff probabilities, north/south inclusion totals, attainable endpoints and expected unknown shifts for every arm and month. Comparisons share one completion within each interval. Different arms’ absolute extrema can require different schedules and completions. The uniform reference assigns equal probability to every hour and direction. [Exact results](allocation_ties.json) · [Sealed forecast receipt](../evaluation/execution_receipt.json) · [Finite exhaustive checks](allocation_ties_fixture.json)"])
    (HERE/"allocation_ties.md").write_text("\n".join(text)+"\n")


if __name__=="__main__":
    main()
