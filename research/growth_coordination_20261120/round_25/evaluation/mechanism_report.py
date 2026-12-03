"""Render the two site service reports from the closed issue and assessment ledgers."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from math import isclose
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLOCKS = ("delayed", "prompt")
MATCHES = (("direct", "domain_direct"), ("staged", "domain_staged"), ("fixed_pair", "domain_fixed_pair"))
ARMS = ("domain_direct", "direct", "domain_staged", "staged", "global",
        "domain_fixed_pair", "fixed_pair", "band", "fixed_stump")


def records(folder, name):
    with (folder / (name + ".csv")).open(newline="") as stream:
        return list(csv.DictReader(stream))


def table(columns, rows):
    def line(values):
        return "| " + " | ".join(map(str, values)) + " |"
    return "\n".join([line(columns), line(["---"] * len(columns)), *map(line, rows)])


def value(number):
    return "—" if number in (None, "") else f"{float(number):+.2f}"


def is_true(v):
    return v == "True"


def report(site, folder):
    def read(name):
        return json.loads((folder / name).read_bytes())

    nodes = read("mechanism.json")
    for name, sha in nodes["output_sha256"].items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == sha
    by = nodes["clocks"]
    work = read("work.json")["clocks"]
    timings = read("timing.json")
    opening, decision, alternate, paths, scores = [
        records(folder, name) for name in ("review_openings", "review_decisions",
                                           "nominee_displacement", "matched_paths", "a_scores")]
    scored = {(r["clock"], r["arm"]): r for r in scores
              if r["level"] == "all" and r["period"] == "full" and r["target"] == "withheld"}
    def selected(rows, clock, arm):
        return [r for r in rows if r["clock"] == clock and r["arm"] == arm]
    def total(rows, key):
        return sum(float(r[key]) for r in rows)
    def count(rows, key):
        return sum(is_true(r[key]) for r in rows)
    def sum_pair(clock, arm):
        return [r for r in paths if r["clock"] == clock and r["original"] == arm]

    prefix = "Broadway" if site == "broadway" else "Fremont Bridge"
    paragraphs = [f"# {prefix} nomination and service",
        ("The expanded direct search changed three of five delayed nominees and all six prompt nominees. "
         "Every direct review retained the neutral incumbent. The two direct policies issued the same probability on every scored hour. "
         "The immediate expanded pair fits lost held-out log score to the original immediate fits on both clocks.")
        if site == "broadway" else
        ("The expanded direct search made no change to delayed service. On the prompt clock its May 2015 three-band nominee displaced an admissible hour-by-weekday pair and failed confirmation. "
         "Avoiding that installation improved the two-year held-A score by 20.02 nats over original direct. The expanded policy still lost 23.05 nats to the bank. "
         "No confirmed three-region pair entered direct service under either clock."),
        "## Which forecasts changed?",
        "A positive gain means less log loss for the expanded policy. The quiet and busy columns partition that gain on valid A observations from the dates hidden throughout learning. A changed hour has a different signed A probability. Each row compares the two complete, originally issued policy paths.",
        ]
    data = []
    for c in CLOCKS:
        for a, b in MATCHES:
            z = sum_pair(c, a)
            expected = float(scored[c,a]["observed_nats"]) - float(scored[c,b]["observed_nats"])
            actual = total(z, "held_gain_original_minus_extended")
            assert isclose(actual, expected, abs_tol=1e-8)
            assert isclose(actual, total(z, "held_quiet_gain") + total(z, "held_busy_gain"), abs_tol=1e-8)
            data.append([c,a,sum(int(r["different_issued_hours"])>0 for r in z),
                         int(total(z,"different_issued_hours")),int(total(z,"different_held_known")),
                         sum(int(r["domain_reachable"])==3 for r in z),value(actual),
                         value(total(z,"held_quiet_gain")),value(total(z,"held_busy_gain"))])
    paragraphs.append(table(["Clock","Matched search","Months changed / 24","Hours changed","Known held hours changed","Months serving 3 regions","Gain, nats","Quiet","Busy"],data))
    basis = scored["delayed","direct"]
    paragraphs.append(f"Both clocks have {int(basis['valid']):,} valid held hours out of {int(basis['intended']):,} intended, including {int(basis['quiet_n']):,} quiet and {int(basis['busy_n']):,} busy. Monthly state IDs and the nonneutral coefficient count distinguish serving a three-region representation from using all three offsets. The separate field readout gives missing-label bounds and staffing-budget comparisons. [Monthly paths](matched_paths.csv) · [Field readout](OUTCOME_READOUT.md) · [Source census](../source/CENSUS.md)")
    paragraphs += ["## Which nominees displaced an original choice?",
        "At each opening we compared both catalogues on the actual incumbent and four released history months of each named policy. The counts below distinguish changed nominee identity, a different selected state after fresh evidence, and actual installation. The immediate pair and band arms install at openings without a four-release review. The band row compares its band nominees to its own restricted four-cell subset, which has no structurally eligible band pair."]
    data = []
    for c in CLOCKS:
        for a in ("domain_direct","direct","domain_staged","staged","domain_fixed_pair","fixed_pair","band"):
            rr=selected(alternate,c,a)
            decisions=selected(decision,c,a)
            choice_counts=Counter(r["decision"] for r in decisions)
            data.append([c,a,len(rr),sum(bool(r["domain_nominee"]) and r["domain_nominee"]!="null" for r in rr),
                         count(rr,"is_new_three_region"),count(rr,"changes_nominee"),
                         count(rr,"changes_selected_state_on_same_history") if decisions else "—",
                         "/".join(str(choice_counts[k]) for k in ("T","R","I")) if decisions else "immediate",
                         sum(is_true(r["terminal"]) and int(r["service_months"])==0 for r in decisions) if decisions else "—"])
    paragraphs.append(table(["Clock","History owner","Openings","Nonempty expanded nominees","Three-region nominees","Nominees changed","Selected states changed on same history","Native T/R/I decisions","Terminal with zero later months"],data))
    paragraphs.append("Duplicate counts across history owners describe matched checks of the same dates. A direct pair from a global incumbent must gain at least log(20) over the incumbent and at least log(10) over each of its three remaining comparators, the incumbent refit and the two individual stumps. A fresh incumbent refit can pass by gaining at least log(20) over the incumbent. The per-stage ledger holds every signed role, hurdle and released-label count. [Matched nominee checks](nominee_displacement.csv) · [Fresh evidence](review_stages.csv) · [All closures](review_decisions.csv)")
    paragraphs += ["## Direct reviews and first service",
        "Each row follows one expanded direct opening through its four released months. T denotes the proposed structure, R the refitted incumbent, and I the retained incumbent. Ordered supports include the literal zero in a certified impossible cell. The last column scores the installed state against the preceding state on the first later month of valid held A. Terminal closures have no later service."]
    data = []
    for c in CLOCKS:
        opt={r["origin"]:r for r in selected(opening,c,"domain_direct")}
        cmp={r["origin"]:r for r in selected(alternate,c,"domain_direct")}
        for r in selected(decision,c,"domain_direct"):
            o=opt[r["origin"]]; p=cmp[r["origin"]]
            data.append([c,r["origin_month"],p["prior_features"] or "—",p["domain_features"] or "—",o["nominee_counts"] or "—",
                         f"{o['nominee_reachable'] or '—'}/{o['nominee_nonneutral_leaves'] or '—'}",r["known"],
                         "/".join(value(r["gain_"+k]) for k in ("ti","tr","ts0","ts1","ri")),
                         r["decision"]+(" · terminal" if is_true(r["terminal"]) else ""),r["service_months"],
                         (f"{value(r['first_held_gain'])} / {r['first_held_n']}" if r["first_held_gain"] else "—")])
    paragraphs.append(table(["Clock","Opening","Four-cell rule nominee","Certificate nominee","Historical counts by cell","Reachable / nonneutral","Fresh known","T−I / T−R / T−S0 / T−S1 / R−I gain¹","Decision","Service months","First gain / held n"],data))
    paragraphs.append("¹ The entries are advantages in log score, e.g. the T−I gain is incumbent loss minus nominee loss. A dash denotes an unavailable comparison. Once a committed two-feature state occupies capacity, its refit can still be reviewed. [Rankings, support and historical objectives](review_openings.csv) · [Service until next edit and through the suffix](state_service.csv)")
    if site == "fremont":
        r=next(r for r in selected(alternate,"prompt","domain_direct") if r["month"]=="2015-05")
        delta={k:float(r[k]) for k in ("prior_confirmation_gain_ti","domain_confirmation_gain_ti","prior_confirmation_gain_ts0","prior_confirmation_gain_ts1")}
        diff=next(r for r in sum_pair("prompt","direct") if int(r["different_issued_hours"])>0)
        paragraphs.append(f"At the May 2015 prompt opening, the four-cell nominee beat the incumbent by {delta['prior_confirmation_gain_ti']:.2f} nats and its two stumps by {delta['prior_confirmation_gain_ts0']:.2f} and {delta['prior_confirmation_gain_ts1']:.2f}. The two-threshold nominee lost {-delta['domain_confirmation_gain_ti']:.2f} nats to that incumbent. The original forecasts first diverged in {diff['month']}, when {diff['different_held_known']} valid held hours had different probabilities. On the delayed clock the accepted hour≥19 by weekday split lost 17.51 nats to the prior state in its first held month despite passing every prospective test.")
    paragraphs += ["## Gains and work by serving policy",
        "Gains below are held A nats relative to the updating bank. An effective edit changes the stored coefficient state, including a change confined to the incumbent topology. These comparisons price the original served probabilities. Four-release evidence came only from learner-visible A."]
    data = []
    for a in ARMS:
        row=[a]
        for c in CLOCKS:
            m=by[c][a]; g=m["native_vs_bank_gain"]["held"]
            assert isclose(g,float(scored[c,"bank"]["observed_nats"])-float(scored[c,a]["observed_nats"]),abs_tol=1e-8)
            row.extend([value(g),m["effective_edits"]])
        data.append(row)
    paragraphs.append(table(["Arm","Delayed gain","Edits","Prompt gain","Edits"],data))
    paragraphs.append("The 26 calendar features define 325 pairs. Of these, 69 reach four cells and 256 reach three. Three different day-type pairs describe the same partition of the 72-hour/day-type combinations. Every admissible raw fit is charged, including repeated partitions. Counts in the table are summed across native scored openings. Raw and distinct eligible counts include the admissible stumps. Nominal cells cover every attempted candidate before the support test. The certified arms also expose cells reachable on the declared calendar. Offset options count actual scoring across the 11-point coefficient grid.")
    data = []
    for c in CLOCKS:
        for a in ARMS:
            o=selected(opening,c,a); z=work[c]["arms"][a]; s=z["scored"]
            data.append([c,a,int(total(o,"attempted")),int(total(o,"eligible")),int(total(o,"eligible_distinct_partitions")),
                         s.get("nominal_candidate_cells",s["candidate_cells"]),s.get("reachable_candidate_cells","—"),
                         s["scored_leaf_offset_options"],s["candidate_objective_rows"],z.get("peak_state_with_certificate_bytes",z["peak_state_array_bytes"]),
                         z["peak_group_workspace_bytes"]])
    paragraphs.append(table(["Clock","Arm","Attempted","Eligible raw","Eligible partitions","Nominal cells","Certificate-reachable cells","Offset options","Objective rows","Peak state bytes¹","Peak grouped workspace bytes"],data))
    native=work["delayed"]["arms"]["domain_direct"]
    lines=[]
    for c in CLOCKS:
        t=timings[c]["measured_wall_ns"]
        lines.append(f"{c} {t['diagnostic']['audit_opening']/1e9:.3f} s")
    paragraphs.append(f"¹ The certified peak includes its catalogue, certificate and lookups. The original head exposes array payload. The direct certificate itself uses {native['certificate_array_bytes']:,} bytes, its lookup {native['certificate_lookup_metadata_bytes']:,} and its catalogue {native['catalog_metadata_bytes']:,}. It validates {native['warm']['certificate_validated_rows']:,} warm and {native['scored']['certificate_validated_rows']:,} scored rows ({native['scored']['certificate_validated_values']:,} scored predicate values). These last counts use the original work receipt's validated-field names. The two convenience fields spelled ‘validation’ in the service summary are null. The matched-opening diagnostics took {', '.join(lines)} of wall time across the three original-history arms. They were metered separately. [Full work counters](work.json) · [Original measured time](timing.json) · [Machine service receipt](mechanism.json)")
    return "\n\n".join(paragraphs)+"\n"


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--site",choices=("broadway","fremont"),required=True)
    parser.add_argument("--directory",type=Path)
    args=parser.parse_args()
    directory=args.directory or HERE / args.site
    (directory / "MECHANISM.md").write_text(report(args.site,directory))
