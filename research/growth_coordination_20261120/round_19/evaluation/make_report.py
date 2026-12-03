"""Export the public physical-hour evaluation from immutable original forecast and outcome receipts."""
import argparse
import csv
import gzip
import hashlib
import io
import math
from collections import Counter, defaultdict
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLOCKS = ("delayed", "prompt")


def read(directory, name):
    return json.loads((directory / name).read_bytes())


def csvfile(directory, name, rows):
    columns = tuple(dict.fromkeys(k for row in rows for k in row))
    with (directory / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, columns, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def scalar(row):
    return {k: v for k, v in row.items() if not isinstance(v, (dict, list, tuple))}


def views(clock):
    yield "all", "2023–25", clock["all"]
    for level in ("years", "months"):
        for key, group in clock[level].items():
            yield level[:-1], key, group


def export_results(directory, results):
    export = {k: [] for k in ("coverage", "scores", "score_contrasts", "directional_marginals", "shift_coverage",
                               "shift_contrasts", "shift_attribution", "directional_shift_contrasts")}
    for clock, panels in results["clocks"].items():
        for level, period, g in views(panels):
            head = dict(clock=clock, level=level, period=period)
            coverage = {**head, **scalar(g), **{"complete_"+k: v for k, v in g["complete_state_counts"].items()}}
            export["coverage"].append(coverage)
            for a, arm in g["arms"].items():
                prefix = dict(**head, arm=a)
                for loss, row in arm["loss"].items():
                    export["scores"].append(dict(**prefix, loss=loss, complete_pairs=g["complete_pairs"], discordant_pairs=g["complete_discordant"], **row))
                for side, row in arm["direct_marginals"].items():
                    export["directional_marginals"].append(dict(**prefix, direction=side, **row))
                for design, records in arm["schedules"].items():
                    for side, row in {"all": records["all"], **records["by_direction"]}.items():
                        export["shift_coverage"].append(dict(**prefix, design=design, direction=side, **row))
            for name, obj in g["comparisons"].items():
                a, b = name.split("_minus_")
                prefix = dict(**head, first=a, second=b)
                for loss, row in obj["loss"].items():
                    export["score_contrasts"].append(dict(**prefix, loss=loss, **scalar(obj), **row))
                for design, row in obj["schedules"].items():
                    export["shift_contrasts"].append(dict(**prefix, design=design, **scalar(row)))
                    for part, data in row["parts"].items():
                        export["shift_attribution"].append(dict(**prefix, design=design, component=part, **data))
                    for side, data in row["by_direction"].items():
                        export["directional_shift_contrasts"].append(dict(**prefix, design=design, direction=side, **data))
    for name, rows in export.items():
        csvfile(directory, name+".csv", rows)


def leaf_count(tree):
    if tree is None:
        return None
    if tree[0] == 0:
        return 1
    return leaf_count(tree[2])+leaf_count(tree[3])


def resource_rows(directory, results):
    prices = read(directory, "standalone_costs.json")["clocks"]
    work = read(directory, "work.json")["clocks"]
    schedule = read(directory, "schedule_costs.json")["clocks"]
    charges, schedule_rows = [], []
    for clock, bundle in results["clocks"].items():
        n = bundle["all"]["intended_hours"]
        after = work[clock]["after_terminal"]
        for a in results["arms"]:
            native = after["arms"].get(a, {}) if a != "base" else {}
            cal = after["calendars"][a if a in ("month", "pooled", "product") else "base"]
            price = prices[clock][a]
            cut = work[clock]["first_scored_issue"]["arms"].get(a, {})
            row = dict(clock=clock, arm=a, hours=n, cut_served_leaves=leaf_count(cut.get("tree")),
                       final_served_leaves=leaf_count(native.get("tree")), calendar_peak_numeric_bytes=cal["peak_numeric_bytes"],
                       head_peak_numeric_bytes=native.get("peak_state_array_bytes", 0),
                       separate_numeric_peak_sum_upper_bytes=cal["peak_numeric_bytes"]+native.get("peak_state_array_bytes", 0))
            for k in ("median_scored_issue_us_per_hour","median_post_cut_issue_us_per_hour","median_scored_release_us_per_hour"):
                row[k] = price[k]
            row.update({"median_"+k+"_ns":v for k,v in price["median_ns"].items()})
            row.update({"traced_"+k:v for k,v in price["trace"].items()})
            row.update({"native_"+k:v for k,v in scalar(native).items()})
            for stage in ("warm", "cut_work", "scored"):
                row.update({stage+"_"+k:v for k,v in native.get(stage,{}).items()})
            row.update({"calendar_"+k:v for k,v in cal["work"].items()})
            charges.append(row)
            for mode in results["designs"]:
                item = schedule[clock][a+"/"+mode]
                ties = schedule[clock]["tie_keys"]
                base = schedule[clock]["base/exclusive"] if mode == "fixed_base_hours" else None
                schedule_rows.append(dict(clock=clock,arm=a,design=mode,monthly_calls=item["calls"],intended_hours=n,
                    median_own_ranking_ns=item["median_ns"],median_shared_hash_ns=ties["median_ns"],
                    median_base_hour_set_ns=base["median_ns"] if base else 0,
                    own_ranking_us_per_intended_hour=item["median_ns"]/(1000*n),
                    standalone_sum_of_medians_us_per_intended_hour=(item["median_ns"]+ties["median_ns"]+(base["median_ns"] if base else 0))/(1000*n),
                    traced_own_peak_above_entry_bytes=item["traced_peak_above_entry"],traced_own_temporary_bytes=item["traced_temporary"],
                    traced_shared_hash_peak_above_entry_bytes=ties["traced_peak_above_entry"]))
    csvfile(directory,"costs.csv",charges)
    csvfile(directory,"schedule_costs.csv",schedule_rows)
    return {(r["clock"],r["arm"]):r for r in charges}, {(r["clock"],r["arm"],r["design"]):r for r in schedule_rows}


def fmt(x, digits=2, plus=False):
    if x is None:
        return "—"
    return f"{x:+,.{digits}f}" if plus else f"{x:,.{digits}f}"


def bracket(low, high, digits=0):
    return f"[{fmt(low,digits)}, {fmt(high,digits)}]"


def table(headers, rows):
    lines = ["| "+" | ".join(headers)+" |", "| "+" | ".join("---" for _ in headers)+" |"]
    lines.extend("| "+" | ".join(map(str,row))+" |" for row in rows)
    return "\n".join(lines)


def primary(g, design="exclusive"):
    return g["comparisons"]["grow_minus_root"]["schedules"][design]


def observed(x):
    return fmt(x["observed_hit_difference"],0,True)


def path_row(a, grp):
    arm = grp["arms"][a]
    selections = arm["schedules"]["exclusive"]["all"]
    marginal = arm["schedules"]["marginal"]["all"]
    fixed = arm["schedules"]["fixed_base_hours"]["all"]
    losses = arm["loss"]
    return [f"`{a}`", selections["complete_hits"], selections["complete_shifts"],
            bracket(selections["identified_hits"], selections["possible_hits_upper"]),
            fixed["complete_hits"], marginal["complete_hits"],
            *(fmt(losses[k]["complete_total_nats"]) for k in ("joint","marginal","conditional"))]


def note_primary(g):
    rec = primary(g)
    if rec["lower"] > 0:
        return "Every compatible completion favors growth."
    if rec["upper"] < 0:
        return "Every compatible completion favors the root."
    if rec["lower"] == rec["upper"] == 0:
        return "Every compatible completion gives equal coverage."
    if rec["lower"] == 0:
        return "Compatible completions range from equal coverage to a gain for growth."
    if rec["upper"] == 0:
        return "Compatible completions range from a loss for growth to equal coverage."
    return "The incomplete hours permit either sign for the full-panel difference."


def structural_text(directory):
    groups=read(directory,"mechanism.json")["clocks"]
    predicates=read(directory,"domain.json")["predicates"]
    with (directory/"split_parent.csv").open(newline="") as f:
        splits=list(csv.DictReader(f))
    rows=[]
    for c,g in groups.items():
        a=g["arms"]["grow"]
        rows.append([c,a["reviews"],a["installed_edits"].get("split",0),a["max_leaves"],a["first_multileaf_month"],
                     a["shadows_used"],a["shadows_discarded"],a["decisions"].get("horizon",0),a["decisions"].get("terminal_censored",0)])
    details=[]
    for row in splits:
        if row["arm"]=="grow" and row["first_service_month"]:
            details.append([row["clock"],row["origin_month"],predicates[int(row["predicate"])],row["first_service_month"],
                *(fmt(float(row[v]),3,True) for v in ("history_gain_vs_parent","confirmation_gain_vs_parent","first_service_gain_vs_parent"))])
    return "\n\n".join([
        "A split was eligible only when both children contained at least one complete, one-direction-only event in the released search history. This also restricted marginal-score search. "
        "The conditional grower installed two splits under each clock. A confirmation crossed against the incumbent tree; the fitted unsplit parent gives a separate test of what the new branches added.",
        table(["Clock","Reviews","Installed splits","Max leaves","First multileaf issue","Stages used","Stages discarded","Horizon stops","Terminal censors"],rows),
        table(["Clock","Nominated","Split predicate","First service","Historical gain vs parent","Confirmation gain vs parent","First service gain vs parent"],details),
        "Gains in the split table are conditional nats saved. The first delayed split improved on parent refitting by only 0.444 nats during confirmation, then saved 5.049 on its first issued service month. "
        "The second prompt split saved 2.744 during confirmation and lost 0.174 at first service. Warm, immediate and marginal controls have separate paths. "
        "[Structural audit](MECHANISM.md) · [Reviews](review_service.csv) · [Prospective stages](stage_service.csv) · [Served trees](state_runs.csv) · [Split versus parent](split_parent.csv)"])



def render(directory, results, costs, scheduling):
    clocks = results["clocks"]
    delayed = clocks["delayed"]["all"]
    prompt = clocks["prompt"]["all"]
    lines = ["# Elliott Bay Trail pedestrian shifts, 2023–25", ""]
    for clock, g in (("Two-month feedback",delayed), ("One-month feedback",prompt)):
        x = primary(g)
        ga = g["arms"]["grow"]["schedules"]["exclusive"]["all"]; ra = g["arms"]["root"]["schedules"]["exclusive"]["all"]
        lines.append(f"**{clock}.** Growth covered {ga['complete_hits']:,} observed one-direction-only events on its own shifts, and root refitting covered {ra['complete_hits']:,}. "
                     f"The measured difference on complete hours was **{observed(x)} shifts**. The sharp difference on all intended hours was "
                     f"**{bracket(x['lower'],x['upper'])} shifts**. {note_primary(g)}")
        lines.append("")
    lines.extend([f"Each path chose {delayed['budget']:,} one-direction shifts across 36 monthly issues. Each month’s budget was 10% of all intended physical hours, rounded down. "
                  "A hit required at least 25 pedestrian passages in the chosen direction and fewer than 25 in the other. Source availability never entered the selection. "
                  "The schedules describe how many recorded events an observer could cover. No staffing intervention was evaluated. [Registered scoring](OUTCOMES_PROTOCOL.md) · [Every assignment](schedule.csv.gz)",
                  "", "## Coverage and attainable events", ""])
    rows=[]
    for label,g in (("2023–25",delayed),*clocks["delayed"]["years"].items()):
        rows.append([label,fmt(g["intended_hours"],0),fmt(g["complete_pairs"],0),fmt(g["north_only_observed"],0),fmt(g["south_only_observed"],0),
                     fmt(g["neither_observed"],0),*(fmt(g["complete_state_counts"][s],0) for s in results["state_order"]),
                     fmt(g["budget"],0),fmt(g["hindsight_complete_exclusive_hits"],0),bracket(g["hindsight_full_exclusive_lower"],g["hindsight_full_exclusive_upper"])])
    lines.extend([table(["Period","Hours","Both labels","North label only","South label only","Neither label","Both quiet","North busy only","South busy only","Both busy","Shifts","Complete hindsight hits","Full hindsight range"],rows),"",
           "The complete-pair ceiling gives a retrospective observer the best shifts separately within each month. Its full range also permits each partly observed hour to take any state consistent with its direct readings. "
           "The City reports hardware replacement in summer 2024. The archive gives no exact replacement day. Coverage and the balance of exclusive events differ by year. "
           "Twenty-one inconsistent totals in 2025 remove both labels. The rules retain a 476-hour run of directly reported zeros in both directions in 2025. "
           "[Source and hardware history](source/README.md) · [Monthly coverage](coverage.csv)","",
           "## Changes in hours and directions",""])
    rows=[]
    for clock,bundle in clocks.items():
        for label,g in (("All",bundle["all"]),*bundle["years"].items()):
            for design in results["designs"]:
                x=primary(g,design);parts=x["parts"];orientation=parts["opposite_shared_hour"]
                a,b=(parts[k] for k in ("first_only_hour","second_only_hour"))
                rows.append([clock,label,design,x["shared_slot"],x["opposite_on_shared"],x["first_only_hours"],fmt(orientation["observed_sum"],0,True),
                             fmt(a["observed_sum"]+b["observed_sum"],0,True),observed(x),bracket(x["lower"],x["upper"])])
    lines.extend([table(["Feedback","Period","Schedule","Same slot","Opposite on shared hour","Hours only growth chose","Δ opposite on shared","Δ changed hours","Complete Δ hits","Full Δ range"],rows),"",
       "Each pair uses the same unobserved physical state when bounding the difference. Equal slots cancel. The changed-hour column sums the exclusive contributions from each schedule’s separate hours. "
       "Fixing hours to the quarterly base’s exclusive schedule isolates directional choices on those hours. The marginal schedule chooses hours using ordinary busy-direction probabilities and credits a jointly busy hour. "
       "[Every original hourly choice and disagreement](shift_choices.csv.gz) · [All paired shifts](shift_contrasts.csv) · [Shared and changed hours](shift_attribution.csv) · [Results by selected direction](directional_shift_contrasts.csv) · [Completion witnesses](bounds_witness.csv.gz)",""])
    for clock,bundle in clocks.items():
        details=[]
        for m,g in bundle["months"].items():
            d=primary(g)
            if d["observed_hit_difference"] is not None and d["observed_hit_difference"] != 0:
                details.append(f"{m} ({observed(d)})")
        unavailable=[m for m,g in bundle["months"].items() if primary(g)["observed_hit_difference"] is None]
        lines.extend([f"**{clock.capitalize()} monthly differences.** "+(", ".join(details) if details else "No complete-pair difference in any evaluable month")+". "
                      +(f"No complete selected hour in {', '.join(unavailable)}. " if unavailable else "")+"[All monthly denominators and intervals](shift_contrasts.csv)",""])
    lines.extend(["The delayed net gain arose in 2025; growth and root tied on complete shifts in both earlier years. Under prompt release growth lost three observed hits in 2024 and gained 30 in 2025. "
        "A few decisions account for the delayed advantage despite 8,416 hours with an unknown counterpart: every compatible completion leaves the difference at +4. Absolute hit totals still span hundreds of events. "
        "The [independent crossed-schedule audit](../checks/decision_public.json) also asks which hours each path would visit with the other path’s preferred direction.",""])
    cross=read(HERE.parent/"checks","decision_public.json")["totals"]
    crossed=[]
    for c,v in cross.items():
        for mode,group in v.items():
            components=group["effects"]; dr=components["direction"]; tm=components["timing"]
            crossed.append([c,mode,fmt(dr["observed_complete"],1,True),bracket(dr["lower"],dr["upper"],1),
                            fmt(tm["observed_complete"],1,True),bracket(tm["lower"],tm["upper"],1)])
            design="exclusive" if mode=="exclusive" else "marginal"
            assert components["total"]["observed_complete"]==primary(clocks[c]["all"],design)["observed_complete_hit_difference"]
    lines.extend([table(["Clock","Schedule","Direction-rule Δ hits","Full direction range","Hour-set Δ hits","Full hour-set range"],crossed),"",
                  "These half-shift contributions average the two orders of substituting one policy’s hour set and the other policy’s direction rule. "
                  "The earlier whole-shift attribution counts actual slots. Each component has its own sharp range; the total is bounded on a shared completion.",""])
    lines.extend(["## Forecast and assignment results for all 13 policies","",
                  "Compare columns within the same feedback clock. Exclusive, fixed-hour and old busy hits are observed totals on the complete pairs each plan selected. The full range includes partial labels. "
                  "All three loss totals are in natural-log units. The marginal loss averages the two directional binary losses on each complete hour. The conditional loss sums over complete discordant pairs. Lower loss is better.",""])
    for c,g in (("delayed",delayed),("prompt",prompt)):
        lines.extend([f"### {c.capitalize()} release","",table(["Policy","Exclusive hits","Complete shifts","Full exclusive hits","Base-hour hits","Old busy hits",
                                                           "Joint loss","Marginal loss","Conditional loss"],[path_row(a,g) for a in results["arms"]]),""])
        evidence=[]
        for a in ("grow","root"):
            arm=g["arms"][a]; picked=arm["schedules"]["exclusive"]
            for d in ("northbound","southbound"):
                k=picked["by_direction"][d]; e=arm["direct_marginals"][d]
                evidence.append([a,d,k["shifts"],k["complete_shifts"],k["complete_hits"],k["missed_opposite_only"],k["both_busy"],k["both_quiet"],
                                 k["unresolved"],e["available_labels"],e["partial_only_labels"],fmt(e["partial_loss_nats"])])
        lines.extend([table(["Path","Chosen direction","Shifts","Complete","Exclusive hits","Opposite only","Both busy","Both quiet","Unresolved shifts",
                             "Available direct readings","Partial-only readings","Partial-only marginal loss"],evidence),""])
        p = g["comparisons"]["grow_minus_root"]["loss"]
        best_joint=min(results["arms"],key=lambda a:g["arms"][a]["loss"]["joint"]["sum_complete_nats"])
        best_shift=max(g["arms"][a]["schedules"]["exclusive"]["all"]["complete_hits"] for a in results["arms"])
        leaders=[a for a in results["arms"] if g["arms"][a]["schedules"]["exclusive"]["all"]["complete_hits"]==best_shift]
        lines.extend([f"Growth minus root joint loss was {fmt(p['joint']['observed_nats'],3,True)} nats on complete pairs, with a full-hour range of "
                      f"{bracket(p['joint']['lower_nats'],p['joint']['upper_nats'],3)}. Conditional direction loss changed by "
                      f"{fmt(p['conditional']['nats_per_discordant_pair'],5,True)} nats per observed discordant pair. The observed marginal loss difference was "
                      f"{fmt(p['marginal']['observed_nats'],3,True)} nats. The lowest complete-pair joint loss came from `{best_joint}`. "
                      f"The most observed exclusive hits were {best_shift:,} ({', '.join(leaders)}). Availability varied across their selected hours.",""])
        design_rows=[]
        for a,b in (("grow","root"),("grow","marg_grow"),("root","marg_root"),("marg_grow","marg_root"),("grow","warm_tree"),
                    ("grow","topology"),("grow","immediate"),("grow","bank"),("base","product"),("base","month"),("base","pooled")):
            pair=g["comparisons"][a+"_minus_"+b]
            targets=pair["schedules"];ls=pair["loss"]
            q=targets["exclusive"]
            design_rows.append([a,b,observed(q),bracket(q["lower"],q["upper"]),observed(targets["fixed_base_hours"]),observed(targets["marginal"]),
                                fmt(ls["joint"]["observed_nats"],2,True),fmt(ls["marginal"]["observed_nats"],2,True)])
        lines.extend([table(["First","Second","Exclusive Δ hits","Exclusive full range","Base-hour Δ hits","Ordinary busy Δ hits","Joint Δ nats","Marginal Δ nats"],design_rows),""])
    lines.extend(["The bank attained lower conditional loss than the growing tree on both clocks, and the pooled calendar attained the lowest delayed joint loss. "
                  "Neither result delivered the most observed delayed exclusive hits. On prompt feedback, marginal root refitting covered 388 complete exclusive events, one more than the conditional grower. "
                  "The marginal-score tree gained zero measured hits against its marginal root on delayed feedback and lost 17 on prompt feedback; both full-panel intervals cross zero. "
                  "Under the primary comparison the conditional grower improved joint loss while increasing average directional marginal loss under every compatible completion on both clocks.",""])
    lines.extend(["A tree can change the direction chosen on a fixed hour only by moving the preferred one-sided probability across its competitor, including the registered tie rule. "
                  "It can also move a different hour above the assignment boundary. Joint and conditional differences agree between the two primary paths because they preserve the same probabilities of jointly quiet, jointly busy and discordant traffic. "
                  "The month, pooled and independence controls can change those aggregate probabilities. The product control multiplies the original quarter table’s directional marginals. "
                  "[All 78 paired losses, complete totals and bounds](score_contrasts.csv) · [Rates and denominators](scores.csv) · [Directional losses on all available and partial-only labels](directional_marginals.csv)",
                  "", "## What the trees learned","",structural_text(directory),"",
                  "## Deployment work and measured costs",""])
    for c,g in (("delayed",delayed),("prompt",prompt)):
        yr=[]
        for a in results["arms"]:
            price=costs[c,a];sched=scheduling[c,a,"exclusive"]
            yr.append([a,fmt(price["median_cut_issue_ns"]/1e6,2),fmt(price["median_scored_issue_us_per_hour"],3),
                       fmt(price["median_scored_release_us_per_hour"],3),fmt(sched["own_ranking_us_per_intended_hour"],3),
                       fmt(price["separate_numeric_peak_sum_upper_bytes"]/1048576,3),
                       fmt(price["traced_total_traced_bytes"]/1048576,3),fmt(price.get("scored_ranked_candidates",0),0),
                       fmt(price.get("scored_distinct_partitions",0),0)])
        lines.extend([f"### {c.capitalize()} cost per intended hour","",table(["Policy","First scored issue ms","Issue μs/hour","Release μs/hour","Exclusive rank μs/hour",
                       "Peak numeric sum MiB","Traced peak MiB","Scored candidate evaluations","Distinct supported partitions summed over searches"],yr),""])
    a=costs["delayed","grow"]; rt=costs["delayed","root"]; tree=costs["delayed","warm_tree"]; bank=costs["delayed","bank"]
    lines.extend([f"The delayed grower searched {a['scored_eligible_splits']:,} eligible leaf/predicate combinations and rejected {a['scored_ineligible_splits']:,} for insufficient two-sided support. "
                  f"Counting every candidate on every relevant row would produce {a['scored_candidate_score_rows']:,} score contributions. The grouped implementation actually computed {a['scored_score_offset_rows']:,} row/offset losses. "
                  f"The fixed warm tree reread {tree['cut_work_cut_reread_rows']:,} arrived warm hours and evaluated {tree['cut_work_ranked_candidates']:,} candidates before serving its first scored forecast. "
                  f"The stump bank represented {bank['native_bank_entries']:,} distinct functions and {bank['scored_bank_expert_rows_issued']:,} expert/hour predictions across the holdout. "
                  "These counts use each model’s actual visit history.",""])
    lines.extend(["Each native observation is a standalone calendar plus that policy’s actual head. Three reordered replays reproduced original probabilities and final work. Issue timing includes warm fitting charged on the first scored issue. "
                  "Release timing includes terminal releases. The calendar and head numeric peaks may occur at different times, so their sum is an upper bound. The traced peak measures Python-visible allocations on a separate pass. "
                  "Bank evaluation uses a probability contraction across its stump functions. Its expert-row and contraction counts in the work table capture work that the tree-candidate column does not. "
                  "[All measured stages, counts and memory](costs.csv) · [Standalone replay](standalone_costs.json) · [Native work](work.json) · [Original audit storage](audit_storage.json)","",
                  "Scheduling ranks eligible hours after issuing probabilities. Its separate three-pass timing measures each policy’s ranking; common cardinal hashes and base-hour selection are charged separately when required. "
                  "Serialization and the offline construction of bounds are outside deployment timing. [Allocation timing and traced workspace](schedule_costs.csv) · [Rank and direction ties](schedule_ties.csv.gz) · [Policy shifts, opposite-only misses and direction counts](shift_coverage.csv)","",
                  "## Reproduce the tables","",
                  "Run the following from the repository root after the official outcome, mechanism and standalone cost receipts are present.","",
                  "```sh","python3 -B research/growth_coordination_20261120/round_19/evaluation/make_report.py","```","",
                  "[Original monthly forecast vectors](panels.csv.gz) · [Execution receipt](execution_receipt.json) · [Fresh reproduction](reproduction.json) · [All numerical outcomes](results.json) · [Results generator](make_report.py)"])
    (directory/"RESULTS.md").write_text("\n".join(lines)+"\n")


def write_choices(directory, results):
    arms=results["arms"]
    selected={}
    with gzip.open(directory/"schedule.csv.gz","rt",newline="") as fp:
        for r in csv.DictReader(fp):
            k=(r["clock"],r["timestamp"],r["design"])
            choices=selected.setdefault(k,{})
            assert r["arm"] not in choices
            choices[r["arm"]]=r["direction"]
    fields=["clock","month","timestamp","design","y_north","y_south","any_disagreement",*arms]
    path=directory/"shift_choices.csv.gz"
    with gzip.open(directory/"panels.csv.gz","rt",newline="") as original, path.open("wb") as binary:
        with gzip.GzipFile(filename="",mode="wb",mtime=0,fileobj=binary) as stream, io.TextIOWrapper(stream,encoding="utf-8",newline="") as out:
            writer=csv.DictWriter(out,fieldnames=fields,lineterminator="\n")
            writer.writeheader()
            for r in csv.DictReader(original):
                if r["phase"]!="scored":
                    continue
                for design in results["designs"]:
                    k=(r["clock"],r["timestamp"],design)
                    chosen=selected.pop(k,{})
                    slots={a:chosen.get(a,"unassigned") for a in arms}
                    writer.writerow({**{f:r[f] for f in ("clock","month","timestamp","y_north","y_south")},
                                      "design":design,"any_disagreement":int(len(set(slots.values()))>1),**slots})
    assert not selected


def audit_outputs(directory, results):
    for name in ("bounds_witness.csv.gz", "schedule.csv.gz", "schedule_ties.csv.gz"):
        with (directory/name).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == results[name]["sha256"]
    endpoints=defaultdict(lambda: ([], []))
    n_witness=0
    with gzip.open(directory/"bounds_witness.csv.gz","rt",newline="") as f:
        for row in csv.DictReader(f):
            quantity, name = row["quantity"].split("_",1)
            key=(row["clock"], row["month"], quantity, name)
            lo,hi=endpoints[key]
            assert row["min_state"] in row["feasible_states"].split("|") and row["max_state"] in row["feasible_states"].split("|")
            lo.append(float(row["min_delta"])); hi.append(float(row["max_delta"]))
            n_witness+=1
    assert n_witness==results["bounds_witness.csv.gz"]["rows"]
    count=Counter()
    with gzip.open(directory/"schedule.csv.gz","rt",newline="") as f:
        for row in csv.DictReader(f):
            key=(row["clock"],row["month"],row["design"],row["arm"])
            count[key]+=1
            assert count[key]==int(row["rank"])
    assert count.total()==results["schedule.csv.gz"]["rows"]
    for c,panels in results["clocks"].items():
        for m,g in panels["months"].items():
            d=g["comparisons"]["grow_minus_root"]
            for design in results["designs"]:
                for arm in results["arms"]:
                    assert count[c,m,design,arm]==g["budget"]
            for kind, quantities in (("schedule",results["designs"]),("loss",results["losses"])):
                for name in quantities:
                    lo,hi=endpoints[c,m,kind,name]
                    assert len(lo)==len(hi)==g["missing_either"]
                    if kind=="loss":
                        obj=d["loss"][name]
                        a,b,base=obj["lower_nats"],obj["upper_nats"],obj["sum_complete_delta_nats"]
                    else:
                        obj=d["schedules"][name]
                        a,b,base=obj["lower"],obj["upper"],obj["observed_complete_hit_difference"]
                    assert math.isclose(base+math.fsum(lo),a,rel_tol=1e-12,abs_tol=1e-9)
                    assert math.isclose(base+math.fsum(hi),b,rel_tol=1e-12,abs_tol=1e-9)


def main(directory):
    results = read(directory,"results.json")
    audit_outputs(directory,results)
    export_results(directory,results)
    write_choices(directory,results)
    costs, schedules = resource_rows(directory,results)
    render(directory,results,costs,schedules)


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--directory",type=Path,default=HERE)
    main(cli.parse_args().directory)
