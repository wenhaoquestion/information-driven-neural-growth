"""Render the two registered Seattle release clocks from the frozen issued forecasts."""
import csv
import json
from pathlib import Path


HERE=Path(__file__).resolve().parent
ARMS=("replaceable","permanent","base","warm_fixed","immediate","bank","quarter","cell72")
LABEL={"replaceable":"Replaceable correction","permanent":"Permanent correction",
       "base":"Uncorrected seasonal","warm_fixed":"Best warm entry, fixed",
       "immediate":"Highest past score","bank":"Full fixed bank",
       "quarter":"Quarter-smoothed calendar","cell72":"72-cell calendar"}
CLOCKS=("delayed","prompt")
FEATURE_NAMES=([f"hour ≥ {h}" for h in range(1,24)]
               +[f"month ≥ {m}" for m in range(2,13)]+["weekday","Saturday","Sunday"])
PAIRS=[(i,j) for i in range(37) for j in range(i+1,37)
       if (0 if i<23 else 1 if i<34 else 2)!=(0 if j<23 else 1 if j<34 else 2)]
OFFSETS=(-1.,-.5,.5,1.)


def entry(identifier):
    if identifier is None:
        return "—"
    if identifier==0:
        return "empty"
    pair,offset=divmod(int(identifier)-1,4)
    i,j=PAIRS[pair]
    return f"{identifier} ({FEATURE_NAMES[i]} × {FEATURE_NAMES[j]}, {OFFSETS[offset]:+g})"


def read(name):
    return json.loads((HERE/name).read_text())


def markdown_table(head,rows):
    return "\n".join(["| "+" | ".join(head)+" |","| "+" | ".join("---" for _ in head)+" |",
            *("| "+" | ".join(map(str,row))+" |" for row in rows)])


def write_csv(path,rows):
    if not rows:
        raise ValueError(f"empty table: {path}")
    columns=list(dict.fromkeys(k for row in rows for k in row))
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=columns,lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def field(value, precision=3, signed=False):
    if value is None:
        return "—"
    return format(value, ("+" if signed else "")+",."+str(precision)+"f")


def pair(group,a,b):
    if a==b:
        raise ValueError("identical pair")
    forward=a+"_minus_"+b
    if forward in group["comparisons"]:
        return group["comparisons"][forward],1
    return group["comparisons"][b+"_minus_"+a],-1


def delta(group,a,b):
    if a==b:
        return 0.
    comparison,direction=pair(group,a,b)
    return direction*comparison["paired_nats"]


def resources(r,w,t,bases):
    from statistics import median
    rows=[]
    for clock in CLOCKS:
        stage=w["clocks"][clock]
        shots=t["passes"]
        for arm in ARMS:
            mode=arm if arm in ("quarter","cell72") else "base"
            b=bases["clocks"][clock][mode]
            bw=b["work"]
            group=r["clocks"][clock]["all"]
            n=group["intended"]
            row=dict(clock=clock,arm=arm,intended=n,settled=group["settled"],loss_nats=group["arms"][arm]["loss_nats"],
                     standalone_base=mode,base_count_bytes=bw["state_count_array_bytes"],
                     base_peak_with_pending_bytes=bw["peak_total_retained_numeric_bytes"],
                     base_preterminal_payload_bytes=bw["before_terminal_retained_numeric_bytes"],
                     base_warm_s=b["median_warm_s"],base_issue_us_per_intended=b["median_scored_issue_us_per_hour"],
                     base_release_us_per_intended_incl_terminal=b["median_scored_release_us_per_hour_including_terminal"],
                     **{"base_"+k:v for k,v in b["traced_allocation"].items()})
            for phase in ("warm","scored","terminal"):
                row.update({"base_"+phase+"_"+k:v for k,v in bw[phase].items()})
            head=stage["after_terminal"]["arms"].get(arm)
            head_warm=head_issue=head_release=0.
            if head:
                row.update({k:head[k] for k in ("entries","pairs","score_table_entries","weight_table_entries","static_array_bytes",
                          "entry_metadata_bytes","dictionary_array_bytes","peak_state_array_bytes","peak_pending_payload_bytes",
                          "peak_pending_rows","peak_pending_blocks")})
                for milestone in ("last_warm_issue","cut_after_due_release_before_first_scored_head_issue","last_scored_issue","after_terminal"):
                    receipt=stage[milestone]["arms"][arm]
                    for k in ("state_array_bytes","pending_payload_bytes","pending_rows","pending_review_block"):
                        row[milestone+"_"+k]=receipt[k]
                for phase in ("commission","warm","scored"):
                    row.update({"head_"+phase+"_"+k:v for k,v in head[phase].items()})
                timings=[rep["clocks"][clock]["elapsed_ns"][arm] for rep in shots]
                head_warm=median(sum(z.get(k,0) for k in ("commission","warm_issue","warm_release")) for z in timings)/1e9
                head_issue=median(z["scored_issue"] for z in timings)/(1000*n)
                head_release=median(z.get("scored_release",0)+z.get("terminal_release",0) for z in timings)/(1000*n)
            row.update(head_warm_s=head_warm,head_issue_us_per_intended=head_issue,
                       head_release_us_per_intended_incl_terminal=head_release)
            required=arm not in ("base","quarter","cell72")
            row["warm_component_sum_s"]=row["base_warm_s"]+(head_warm if required else 0)
            row["issue_component_sum_us_per_intended"]=row["base_issue_us_per_intended"]+(head_issue if required else 0)
            row["release_component_sum_us_per_intended"]=row["base_release_us_per_intended_incl_terminal"]+(head_release if required else 0)
            row["component_peak_retained_bytes_upper_bound"]=row["base_peak_with_pending_bytes"]+(row.get("peak_state_array_bytes",0) if required else 0)
            rows.append(row)
    return rows


def outcomes_tables(r):
    pairs=[]
    actions=[]
    for clock in CLOCKS:
        c=r["clocks"][clock]
        for period,group in (("2025",c["all"]),*sorted(c["months"].items())):
            common=dict(clock=clock,period=period,intended=group["intended"],settled=group["settled"],
                        positives=group["positives"],negatives=group["negatives"],missing=group["missing"])
            for key,value in group["comparisons"].items():
                a,b=key.split("_minus_")
                pairs.append(dict(**common,a=a,b=b,loss_a=group["arms"][a]["loss_nats"],loss_b=group["arms"][b]["loss_nats"],
                    **{k:v for k,v in value.items() if k!="actions"}))
            for a in ARMS:
                for t,stat in group["arms"][a]["actions"].items():
                    against=dict(on_y0=0,on_y1=0,off_y0=0,off_y1=0,on_missing=0,off_missing=0)
                    if a!="permanent":
                        pairwise,direction=pair(group,a,"permanent")
                        src=pairwise["actions"][t]
                        for k in against:
                            other=k if direction==1 else ("off_"+k[3:] if k.startswith("on_") else "on_"+k[4:])
                            against[k]=src[other]
                    assert stat["issued_alerts"]==stat["alerts"]+stat["missing_alerts"]
                    assert stat["false_alarms"]+stat["true_positives"]==stat["alerts"]
                    actions.append(dict(**common,arm=a,threshold=t,**stat,
                                        **{k+"_vs_permanent":v for k,v in against.items()}))
    return pairs,actions


def comparison_text(d):
    if d<0:
        return f"saved {abs(d):,.3f} nats"
    if d>0:
        return f"lost {d:,.3f} nats"
    return "tied"


def report(r,costs):
    o=[]
    e=o.append
    counts={c:r["clocks"][c]["all"] for c in CLOCKS}
    sc={c:{a:counts[c]["arms"][a]["loss_nats"] for a in ARMS} for c in CLOCKS}
    best={c:min(ARMS,key=sc[c].get) for c in CLOCKS}
    primary={c:delta(counts[c],"replaceable","permanent") for c in CLOCKS}
    costs={(row["clock"],row["arm"]):row for row in costs}
    n=counts["delayed"]["settled"]
    e("# Can one replaceable calendar correction improve Seattle’s monthly forecasts?")
    e(f"With a two-month release delay, replaceable {comparison_text(primary['delayed'])} against permanent over {n:,} settled hours in 2025 ({field(1000*primary['delayed']/n,3,True)} nats per 1,000). On the one-month prompt clock, it {comparison_text(primary['prompt'])}. The lowest-loss policy was {LABEL[best['delayed']].lower()} under delayed release ({field(sc['delayed'][best['delayed']])} nats) and {LABEL[best['prompt']].lower()} under prompt release ({field(sc['prompt'][best['prompt']])} nats). [Registration](PROTOCOL.md) · [Complete scores](results.json)")
    gap_delayed=delta(counts["delayed"],"replaceable","warm_fixed")
    gap_prompt=delta(counts["prompt"],"replaceable","immediate")
    e(f"Keeping the warm-selected entry throughout 2025 saved {gap_delayed:.3f} nats against replaceable on the primary clock and required no further candidate-score updates. With earlier feedback, immediately following the highest historical score saved {gap_prompt:.3f} nats against replaceable. The prompt improvement over permanent therefore did not carry over to either of these stronger controls.")
    g=counts["delayed"]
    e(f"Each clock issued {g['intended']:,} local hourly forecasts. The Fremont Bridge counter recorded {g['positives']:,} hours with at least 100 combined passages and {g['negatives']:,} below that threshold. {g['missing']:,} issued hours had unavailable or invalid outcomes. The calendar omitted the nonexistent spring hour and the repeated autumn wall hour before forecasting. All eight policies used the same hours under both clocks. [Source and eligibility](source/PROTOCOL.md) · [Issued probabilities](panels.csv.gz)")
    e("Both clocks started in January 2017 with probability ½ for all three calendar bases. Each calendar month was issued in full before any of its outcomes arrived. For the January 2025 issue, prompt used observations through December 2024 and delayed through November 2024. Publication delays are assumptions in a retrospective replay. The event labels supply no ground truth about the correct interaction.")
    e("## Loss by policy and month")
    e("The differences below are replaceable minus the named policy. Negative nats favor replaceable. Each clock supplies all six correction policies the same seasonal base. The last two rows change only the calendar baseline.")
    e(markdown_table(["Policy","Delayed loss","Per 1,000","Delayed difference","Prompt loss","Per 1,000","Prompt difference"],
      [[LABEL[a],*(x for c in CLOCKS for x in (field(sc[c][a]),field(counts[c]["arms"][a]["nats_per_1000"]),
      field(delta(counts[c],"replaceable",a),3,True)))] for a in ARMS]))
    e("The seasonal base pools 32 pseudo-observations from its hour-by-day-type cell into the corresponding calendar-month cell. The quarter control uses the same shrinkage with four seasons, and the 72-cell control uses only hour and day type. The fixed bank mixes all 1,421 candidates, including the empty correction. One-slot policies keep their issued entry fixed throughout a month. [Mathematical and release contract](../prototype/API.md)")
    rows=[]
    for month in sorted(r["clocks"]["delayed"]["months"]):
        blocks={c:r["clocks"][c]["months"][month] for c in CLOCKS}
        x=blocks["delayed"]
        row=[month,x["settled"],x["missing"]]
        for c in CLOCKS:
            q=blocks[c]
            row.extend([field(q["arms"]["replaceable"]["loss_nats"]),field(delta(q,"replaceable","permanent"),3,True),
                        field(delta(q,"replaceable","base"),3,True)])
        rows.append(row)
    e(markdown_table(["2025 month","Valid","Missing","Delayed replaceable","Δ permanent","Δ seasonal","Prompt replaceable","Δ permanent","Δ seasonal"],rows))
    monthly=[]
    for c in CLOCKS:
        ds={m:delta(g,"replaceable","permanent") for m,g in r["clocks"][c]["months"].items()}
        better=sum(v<0 for v in ds.values())
        worse=sum(v>0 for v in ds.values())
        monthly.append(f"{c.capitalize()} had {better} lower-loss, {len(ds)-better-worse} tied and {worse} higher-loss months against permanent")
    e(". ".join(monthly)+". The full 28 paired contrasts are available for each clock, month and the entire year. [All policy pairs](contrasts.csv)")
    e("## What each installation changed")
    e("Before issuing a new month the gate tests its pending challenger on the originally issued validation probabilities. It requires a gain of at least ln 10 on valid outcomes. An accepted entry may fill the empty slot, replace an incumbent or return it to empty. The following counts include reviews closed during terminal settlement.")
    gate=[]
    changes=[]
    primaryrows=[]
    for c in CLOCKS:
        attribution=r["clocks"][c]["attribution"]
        ident=attribution["primary_identity"]
        primaryrows.append([c,int(ident["shared_first_install"]),ident["equal_prefix_settled"],ident["later_changes"],
                            field(ident["suffix_contribution_nats"],3,True),field(ident["observed_replaceable_minus_permanent_nats"],3,True)])
        for key in ("permanent","replaceable"):
            p=attribution["by_arm"][key]
            s=p["summary"]
            gate.append([c,LABEL[key],s["reviews"],s["qualified"],s["installations"],len(s["no_change_months"]),
                         s["terminal_reviews"],s["terminal_qualified_uninstalled"],s["never_recouped_on_served_interval"],
                         s["unfavorable_on_served_interval"],s["redundant_on_all_valid_suffix_hours"]])
            if key=="replaceable":
                for event in p["installations"]:
                    f=event["through_horizon"]
                    h=event["until_next_change"]
                    changes.append([c,event["effective_month"],event["action"],entry(event["incumbent_id"]),
                        entry(event["nominee_id"]),event["validation_month"],field(event["gain"]),
                        h["valid"],field(h["new_minus_old_nats"],3,True),f["valid"],f["probability_ties"],
                        field(f["new_minus_old_nats"],3,True),f["first_negative_cumulative_month"] or "Never"])
    e(markdown_table(["Clock","Gate","Reviews","Qualified","Installed","Unchanged months","Terminal reviews","Terminal passed","No payback while served","Lost while served","Redundant on suffix"],gate))
    if changes:
        e(markdown_table(["Clock","First served","Action","Old entry","New entry","Validation","Validation gain","Valid to next","Δ to next","All later valid","Probability ties","Δ to end","First favorable cumulative month"],changes))
    else:
        e("Neither clock installed an entry that reached a later issue. Every observed gate forecast stayed on its seasonal base.")
    e("A downstream change is new-entry minus previous-entry loss on the same issued seasonal bases and valid targets. The first horizon ends when the next actual change starts. The second carries both entries to year-end and can overlap another change. A negative value favors the new entry. Payback is the first complete month when cumulative new-minus-old loss turns negative.")
    e(markdown_table(["Clock","Shared first installation","Equal prefix, valid hours","Later changes","Sum of later full-suffix Δ","Observed primary Δ"],primaryrows))
    changes_by_clock={c:r["clocks"][c]["attribution"]["by_arm"]["replaceable"]["installations"] for c in CLOCKS}
    d,p=changes_by_clock["delayed"],changes_by_clock["prompt"]
    if [len(d),len(p)]==[3,4]:
        e(f"On delayed feedback, the September swap initially saved {-d[1]['until_next_change']['new_minus_old_nats']:.3f} nats through October. Comparing those same entries through December instead gives {d[1]['through_horizon']['new_minus_old_nats']:+.3f} nats. November’s swap contributed {d[2]['through_horizon']['new_minus_old_nats']:+.3f} and recovered only part of that loss. On prompt feedback, June and August contributed {p[1]['through_horizon']['new_minus_old_nats']:+.3f} and {p[2]['through_horizon']['new_minus_old_nats']:+.3f} nats. October’s swap passed validation by {p[3]['gain']:.3f} nats, then lost {p[3]['through_horizon']['new_minus_old_nats']:.3f} across {p[3]['through_horizon']['valid']:,} later hours. It never reached a favorable cumulative month.")
    terminal=[z for z in r["clocks"]["prompt"]["attribution"]["by_arm"]["replaceable"]["reviews"] if z["terminal"] and z["qualified"]]
    if terminal:
        q=terminal[0]
        e(f"The prompt challenger on the final validation month qualified by a margin of {q['gain']:.3f} nats of incumbent-minus-challenger loss, above the {q['threshold']:.3f}-nat threshold. The final settlement could not affect a future issue in this study. Its subsequent exposure was zero.")
    e("The suffix contrasts of changes *after* the common first installation add to the observed replaceable-minus-permanent contrast. Unchanged forecasts can occur even when entry IDs differ on the constrained Seattle calendar. Every nomination, rejection and terminal qualification remains in the issue and attribution receipts. [Attribution identity](../checks/repair_attribution.md) · [Review receipts](issues.jsonl.gz) · [Monthly follow-up](results.json)")
    e("## Alert decisions")
    e("An alert is an issued probability at or above the threshold. False alarms, misses and paired switches use settled hours. The illustrative cost is t × false alarms + (1−t) × misses. An on-switch means replaceable alerted while permanent did not.")
    act=[]
    for c in CLOCKS:
        for threshold in ("0.20","0.50","0.80"):
            a=counts[c]["arms"]["replaceable"]["actions"][threshold]
            p=counts[c]["comparisons"]["replaceable_minus_permanent"]["actions"][threshold]
            act.append([c,threshold,a["issued_alerts"],a["alerts"],a["missing_alerts"],a["false_alarms"],a["misses"],
                        p["action_flips"],f"{p['on_y0']} / {p['on_y1']}",f"{p['off_y0']} / {p['off_y1']}",
                        field(p["weighted_cost_difference"],2,True)])
    e(markdown_table(["Clock","t","Issued alerts","Settled alerts","Missing alerts","False alarms","Misses","Switched","On, y=0 / 1","Off, y=0 / 1","Cost Δ permanent"],act))
    cdel=counts["delayed"]["comparisons"]["replaceable_minus_permanent"]["actions"]
    cpro=counts["prompt"]["comparisons"]["replaceable_minus_permanent"]["actions"]
    e(f"On the delayed clock, replaceable had higher illustrative cost at thresholds 0.20 and 0.50 and saved {-cdel['0.80']['weighted_cost_difference']:.2f} units at 0.80. The prompt clock showed the same directions, with {-cpro['0.80']['weighted_cost_difference']:.2f} units saved at 0.80. At that last operating point, prompt replacement added {cpro['0.80']['on_y1']} true alerts and {cpro['0.80']['on_y0']} false alarms against permanent.")
    e("The policy and month breakdown includes all three thresholds, alerts issued on missing outcomes, and each direction of disagreement against permanent. The full outcome record covers every pair. No monetary values or intervention outcomes were observed. [All policy decisions](decisions.csv) · [All pairwise switches](results.json)")
    e("## Training, serving and pending work")
    e("Warm time includes all 96 warm-origin releases, including those arriving after the deployment cut. Release time per intended 2025 hour includes final settlements after December’s issue. The table sums separately measured median calendar and correction-head components. Base, quarter and 72-cell rows use a standalone calendar directly. The CSV also records the generic pass-through head that validated inputs during the experimental seasonal replay.")
    costtable=[]
    for c in CLOCKS:
        for a in ARMS:
            k=costs[c,a]
            costtable.append([c,LABEL[a],field(k["warm_component_sum_s"],3),field(k["issue_component_sum_us_per_intended"],3),
                              field(k["release_component_sum_us_per_intended"],3),f"{k['component_peak_retained_bytes_upper_bound']:,}",
                              f"{k.get('head_scored_score_valid_expert_rows',0):,}",f"{k.get('head_scored_bank_mixture_weight_terms',0):,}",
                              k.get("head_scored_nominations",0)])
    e(markdown_table(["Clock","Policy","Warm s","Issue µs/hour","Release µs/hour","Peak numeric bound B","Candidate scores, hour×entry","Bank weight terms","Nominations"],costtable))
    dcost=costs["delayed","replaceable"]
    pcost=costs["delayed","permanent"]
    bank=costs["delayed","bank"]
    e(f"The two delayed gates each served a single nonempty term for {dcost['head_scored_served_nonempty_term_rows']:,} hours. Continuing to look for a replacement used {dcost['head_scored_score_valid_expert_rows']:,} valid hour-by-entry score contributions and wrote {dcost['head_scored_pending_payload_bytes_written']:,} pending bytes. Permanent used {pcost['head_scored_score_valid_expert_rows']:,} contributions and wrote {pcost['head_scored_pending_payload_bytes_written']:,} bytes. The fixed bank served {bank['head_scored_bank_issued_expert_rows']:,} logical hour-by-entry forecasts, evaluating the four offsets through common signed pair products. Each generic head retained a separately measured {dcost['entry_metadata_bytes']:,}-byte Python entry catalog. A direct calendar-only deployment needs just its calendar state and pending cell IDs.")
    e(f"On delayed feedback the native replaceable head alone used {dcost['head_warm_s']:.3f} warm seconds, {dcost['head_issue_us_per_intended']:.3f} µs per issued hour and {dcost['head_release_us_per_intended_incl_terminal']:.3f} µs per released hour, including terminal processing. The seasonal base independently used {dcost['base_warm_s']:.3f} warm seconds, {dcost['base_issue_us_per_intended']:.3f} µs per issue and {dcost['base_release_us_per_intended_incl_terminal']:.3f} µs per release, both per intended hour. These wall times exclude reading input files, creating the common calendar/sign inputs, writing ledgers and checking predictions. Allocation traces cover Python-visible native calls. They do not measure process RSS.")
    e("The byte bound sums each component’s own peak and includes typed arrays and pending copies. Python dictionary entry metadata is reported separately. The retained cell IDs align delayed outcomes to their original hours. Independent base timing used three rotated passes plus a separate allocation trace. All warm and scored base probabilities matched the original panels exactly. Native head work includes the full dictionary, score decays and rankings, pending issue rows, batched loss calculations and bank normalization. [Policy costs](costs.csv) · [Head counters](work.json) · [Native timings](timing.json) · [Standalone base measurements](base_costs.json)")
    e("Rebuild these four report files with `python3 make_report.py` in the evaluation directory. The separate base benchmark reads the published warm and scored ledgers with `python base_costs.py --directory .`. A fresh timing run will include ordinary wall-clock variation. [Report generator](make_report.py) · [Three-pass replay receipt](execution_receipt.json) · [Pinned source and coverage](source/README.md)")
    return "\n\n".join(o)+"\n"


def main():
    r,w,t,b=map(read,("results.json","work.json","timing.json","base_costs.json"))
    if tuple(r["arms"])!=ARMS:
        raise ValueError("unexpected policy set or ordering")
    costs=resources(r,w,t,b)
    pairs,actions=outcomes_tables(r)
    assert len(costs)==16 and len(pairs)==728 and len(actions)==624
    write_csv(HERE/"costs.csv",costs)
    write_csv(HERE/"contrasts.csv",pairs)
    write_csv(HERE/"decisions.csv",actions)
    (HERE/"RESULTS.md").write_text(report(r,costs))


if __name__=="__main__":
    main()
