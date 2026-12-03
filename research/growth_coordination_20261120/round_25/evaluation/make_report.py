"""Rebuild separate Broadway and Fremont price, gain and assignment tables."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
from statistics import median

HERE=Path(__file__).resolve().parent
R24=HERE.parents[1]/"round_24/evaluation"
spec=importlib.util.spec_from_file_location("r25_report_helpers",R24/"make_report.py")
r24=importlib.util.module_from_spec(spec);spec.loader.exec_module(r24)
prior=r24.prior
read=prior.read;csvfile=prior.csvfile;fmt=prior.fmt;tab=prior.tab;span=prior.span
NAMES={**r24.NAME,"direct":"Original direct","staged":"Original staged","fixed_pair":"Original immediate pair",
       "domain_direct":"Domain-aware direct","domain_staged":"Domain-aware staged","domain_fixed_pair":"Domain-aware immediate pair",
       "band":"Immediate three-band","global":"Global offset","guarded":"Guarded native tree","unguarded":"Unguarded native tree",
       "root":"Refittable native root","immediate":"Immediate native tree"}
CLOCKS=("delayed","prompt")
TRIALS=("domain_direct_vs_direct","domain_staged_vs_staged","domain_fixed_pair_vs_fixed_pair")


def primary(group):return group["comparisons"][TRIALS[0]]


def verify(directory,r):
    for n in ("schedule.csv.gz","schedule_ties.csv.gz","bounds_witness.csv.gz"):
        with (directory/n).open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==r[n]["sha256"]
    w=defaultdict(lambda:([],[]))
    with gzip.open(directory/"bounds_witness.csv.gz","rt",newline="") as f:
        for x in csv.DictReader(f):
            for idx,edge in enumerate(("min","max")):
                assert x[edge+"_state"] in x["feasible_states"].split("|")
                w[x["clock"],x["month"],x["quantity"]][idx].append(float(x[edge+"_gain"]))
    close=lambda a,b:math.isclose(a,b,rel_tol=1e-12,abs_tol=2e-8)
    for c,cl in r["scenarios"]["permanent"]["clocks"].items():
        assert len(cl["months"])==24 and len(cl["years"])==2
        for _,_,g in prior.periods(cl):
            assert len(g["arms"])==18 and len(g["comparisons"])==153
            for a in g["arms"].values():
                for sample,cal in a["calibration"].items():
                    assert sum(b["n"] for b in cal["bins"])==cal["n"]==a["a"][sample]["valid"]
                    assert sum(b["busy"] for b in cal["bins"])==cal["busy"]==a["a"][sample]["by_class"]["busy"]["n"]
                    assert close(cal["brier_numerator"],math.fsum(b["brier_numerator"] for b in cal["bins"]))
        for mo,g in cl["months"].items():
            x=primary(g)
            for kind,z,k in (("withheld_a_loss",x["a"]["withheld"],"additive_nats"),("all_a_loss",x["a"]["all"],"additive_nats"),
                ("joint_loss",x["joint"],"additive_nats"),("a_hits",x["schedules"]["a"],"additive_observed_hit_gain"),
                ("exclusive_hits",x["schedules"]["exclusive"],"additive_observed_hit_gain")):
                for j,side in enumerate(("lower","upper")):
                    assert close(z.get(side,z.get(side+"_nats")),z[k]+math.fsum(w[c,mo,kind][j]))
        for k,row in cl["all"]["comparisons"].items():
            for sample,x in row["a"].items():
                a,b=x["by_class"].values();assert close(x["additive_nats"],a["additive_nats"]+b["additive_nats"])
                for metric in ("additive_nats","lower_nats","upper_nats"):
                    assert close(x[metric],math.fsum(g["comparisons"][k]["a"][sample][metric] for g in cl["months"].values()))
                for cls,z in x["by_class"].items():
                    for key in ("additive_nats","class_gain_lower_nats","class_gain_upper_nats"):
                        assert close(z[key],math.fsum(g["comparisons"][k]["a"][sample]["by_class"][cls][key] for g in cl["months"].values()))


def tables(directory,r):
    prior.export(directory,r);prior.memberships(directory,r);primary_rows=[];classes=[]
    for c,cl in r["scenarios"]["permanent"]["clocks"].items():
        for level,mo,g in prior.periods(cl):
            head=dict(site=r["site"],clock=c,level=level,period=mo)
            for k,x in g["comparisons"].items():
                a,b=k.split("_vs_")
                for sample,z in x["a"].items():
                    for cls,v in z["by_class"].items():
                        classes.append(dict(**head,candidate=a,comparator=b,sample=sample,a_class=cls,missing_a=z["missing"],**v))
                if a=="domain_direct" or k in TRIALS:
                    z=x["a"]["withheld"];arec=g["arms"][a]["a"]["withheld"];brec=g["arms"][b]["a"]["withheld"]
                    primary_rows.append(dict(**head,candidate=a,comparator=b,candidate_rank=arec["rank"],comparator_rank=brec["rank"],
                        candidate_raw_nats=arec["observed_nats"],comparator_raw_nats=brec["observed_nats"],**prior.a_flat(z),
                        changed_a=x["changed_a"],other_a_gain=x["a"]["nonwithheld"]["observed_nats"],all_valid_a_gain=x["a"]["all"]["observed_nats"],
                        joint_gain=x["joint"]["observed_nats"],**{f"{design}_{field}":x["schedules"][design][field] for design in r["designs"] for field in ("observed_hit_gain","lower","upper")}))
    csvfile(directory,"domain_comparisons",primary_rows);csvfile(directory,"class_gain_bounds",classes)


def prices(directory,r):
    current=read(directory,"standalone_costs.json")["clocks"];work=read(directory,"work.json")["clocks"]
    sched=read(directory,"schedule_costs.json")["scenarios"]["permanent"];cost=[];activity=[];ranking=[]
    for c,cl in r["scenarios"]["permanent"]["clocks"].items():
        h=cl["all"]["intended"];engine=work[c]
        for a in r["arms"]:
            z=current[c][a];med=z["medians"];account=engine["arms"].get(a,{});scored=account.get("scored",{})
            group="bank + calendar + residual" if a in engine["arms"] else "calendar + native tree" if a in engine["native"] else "bank + calendar" if a=="bank" else "calendar"
            row=dict(site=r["site"],clock=c,arm=a,issued_hours=h,standalone_components=group,
                issue_us_per_hour=z["median_scored_issue_us_per_hour"],release_us_per_hour=z["median_scored_release_us_per_hour"],
                incremental_issue_us_per_hour=z["incremental_issue_us_per_hour"],incremental_release_us_per_hour=z["incremental_release_us_per_hour"],
                first_scored_issue_ms=med["standalone"]["cut_issue"]/1e6,numeric_peak_upper_bytes=sum(z[k] for k in ("calendar_peak_numeric_bytes","head_peak_numeric_bytes","residual_peak_numeric_bytes")),
                **{k:z[k] for k in ("calendar_peak_numeric_bytes","head_peak_numeric_bytes","residual_peak_numeric_bytes")},**r24.flat(med,"median_ns_"),**r24.flat(z["trace"],"traced_"),
                **{f"scored_{k}":v for k,v in scored.items() if isinstance(v,(int,float))},
                **{k:account.get(k) for k in ("peak_state_with_certificate_bytes","certificate_array_bytes","certificate_lookup_metadata_bytes","catalog_metadata_bytes","peak_catalog_build_workspace_estimate_bytes","peak_validation_workspace_estimate_bytes","domain_errors")})
            for source,prefix in (("passes_ns","wall"),("passes_cpu_ns","cpu")):
                for component in med:
                    for stages,phase in ((("cut_issue","scored_issue"),"issue"),(("scored_release","terminal_release"),"release")):
                        row[f"{prefix}_{component}_{phase}_us_per_hour"]=median(sum(rep.get(component,{}).get(s,0) for s in stages) for rep in z[source])/(1000*h)
            cost.append(row)
            for design in r["designs"]:
                k=sched[c]["tie_keys"];v=sched[c][a+"/"+design]
                ranking.append(dict(site=r["site"],clock=c,arm=a,design=design,monthly_rank_calls=v["calls"],rank_median_ns=v["median_ns"],common_hash_median_ns=k["median_ns"],
                    ranking_us_per_hour=v["median_ns"]/(1000*h),ranking_plus_common_keys_us_per_hour=(v["median_ns"]+k["median_ns"])/(1000*h),
                    rank_peak_above_entry_bytes=v["peak_above_entry"],rank_scratch_bytes=v["temporary_bytes"]))
        for scope in ("shared_bank","arms","native","calendars"):
            for a,v in engine[scope].items():
                if scope=="shared_bank" and a=="calendar":continue
                for k,value in r24.flat(v).items():
                    if isinstance(value,(int,float)) and not isinstance(value,bool):activity.append(dict(site=r["site"],clock=c,scope=scope,arm=a,statistic=k,value=value))
    csvfile(directory,"costs",cost);csvfile(directory,"work_counts",activity);csvfile(directory,"schedule_costs",ranking)
    storage=[]
    for scope,path,files in (("original source and assessor",HERE/"source"/r["site"],None),
            ("native issuance and audit",directory,("panels.csv.gz","issues.jsonl.gz","confirmations.csv.gz","commitments.jsonl.gz","work.json","timing.json","execution_receipt.json","boundary.json")),
            ("assessment and price",directory,("schedule.csv.gz","schedule_ties.csv.gz","bounds_witness.csv.gz","results.json","standalone_costs.json","schedule_costs.json"))):
        for f in (sorted(n.name for n in path.iterdir() if n.is_file()) if files is None else files):
            if (path/f).is_file():storage.append(dict(site=r["site"],scope=scope,file=f,bytes=(path/f).stat().st_size))
    csvfile(directory,"data_costs",storage)
    return {(x["clock"],x["arm"]):x for x in cost}


def measured(gain):
    if gain is None:return "had no measured gain"
    if gain==0:return "had the same measured loss"
    return "had "+fmt(abs(gain),3)+" nats "+("less" if gain>0 else "more")+" loss"


def render(d,r,price):
    site=r["site"];broad=site=="broadway";title="Broadway Cycle Track" if broad else "Fremont Bridge";years="2017–18" if broad else "2015–16"
    clocks=r["scenarios"]["permanent"]["clocks"];g=clocks["delayed"]["all"];p=primary(g)["a"]["withheld"];states=g["arms"];a,b=r["field_ids"]
    lines=[f"# {title} field results, {years}",""]
    if p["valid"]:
        comparison=("tied original direct" if p["observed_nats"]==0 else measured(p["observed_nats"])+" than original direct")
        lines.extend([f"With two-month feedback, the domain-aware direct policy {comparison} over {p['valid']:,} valid withheld readings. "
            f"**Original minus domain-aware direct loss was {fmt(p['observed_nats'],3,True)} nats** ({fmt(p['nats_per_valid'],6,True)} per reading). The two raw losses were {fmt(states['direct']['a']['withheld']['observed_nats'],3)} and {fmt(states['domain_direct']['a']['withheld']['observed_nats'],3)} nats. "
            f"The {p['by_class']['busy']['n']:,} busy readings contributed {fmt(p['by_class']['busy']['nats'],3,True)} nats and the {p['by_class']['quiet']['n']:,} quiet readings {fmt(p['by_class']['quiet']['nats'],3,True)}. "
            f"The full intended audit range is {span(p['lower_nats'],p['upper_nats'],3)} nats.",""])
    else:
        lines.extend([f"**The primary predictive comparison is unmeasured.** None of the {p['intended']:,} intended audit readings had a valid A label. The empirical loss totals, ranks, gain and per-reading rate are undefined. "
               f"The full-calendar audit gain has a sharp range of {span(p['lower_nats'],p['upper_nats'],3)} nats. The additive observed contribution is zero.",""])
    if p["missing"]:
        with gzip.open(d/"bounds_witness.csv.gz","rt",newline="") as f:
            obs=[z for z in csv.DictReader(f) if z["clock"]=="delayed" and z["quantity"]=="withheld_a_loss"]
        assert len(obs)==p["missing"]
        if len(obs)==1:
            e=obs[0];lines.extend([f"The only missing audit reading was {e['timestamp']}. Its possible contribution to the primary gain was {span(float(e['min_gain']),float(e['max_gain']),4)} nats. [Attaining outcome witnesses](bounds_witness.csv.gz)",""])
    p0=primary(g);shift_a=p0["schedules"]["a"];shift_ex=p0["schedules"]["exclusive"]
    if p["valid"]:
        prog=states["domain_direct"]["a"]["withheld"];sh=states["domain_direct"]["schedules"]["a"]["all"]
        lines.extend([f"The two direct policies issued different A probabilities in {p0['changed_a']:,} of {g['intended']:,} delayed hours. The domain-aware A schedule captured {fmt(sh['observed_hits'],0)} measured busy events in {sh['valid_shifts']:,} valid shifts, with {sh['shifts']:,} shifts assigned. "
                      f"Its observed advantage over original direct was {fmt(shift_a['observed_hit_gain'],0,True)} A-busy hits and {fmt(shift_ex['observed_hit_gain'],0,True)} exclusive hits. The corresponding full bounds are {span(shift_a['lower'],shift_a['upper'])} and {span(shift_ex['lower'],shift_ex['upper'])}.",""])
    lines.extend([f"{'Broadway is the preselected new field window' if broad else 'Fremont is a transfer on a previously studied window'}. A is `{a}` and B is `{b}`. A is busy at 25 or more measured passages per hour. "
        "B was withheld from learning throughout scoring. A was withheld on predetermined dates and otherwise became available on its monthly clock. "
        "[Protocol and direction-specific source rules](../OUTCOMES_PROTOCOL.md) · [Source coverage published before scoring](../source/CENSUS.md)","",
        "## Policy rankings","","For predictive comparisons a positive gain means lower loss under domain-aware direct. For schedules a positive gain means its assigned shifts covered more counter events. All policies saw the same intended hours.",""])
    if (d/"MECHANISM.md").is_file():
        with (d/"nominee_displacement.csv").open() as f:
            switched=[z for z in csv.DictReader(f) if z["arm"]=="direct" and z["changes_nominee"]=="True"]
        effective=[z for z in switched if z["changes_selected_state_on_same_history"]=="True" and z["clock"]=="prompt"]
        if not effective and not any(primary(cl["all"])["changed_a"] for cl in clocks.values()):
            lines[6:6]=[f"The expanded search changed the nominee at {len(switched)} original-history openings across the two clocks. Confirmation still produced exactly the same direct forecasts at every hour. [Original nominees and confirmation evidence](MECHANISM.md)",""]
        elif effective:
            when=", ".join(z["month"] for z in effective)
            pg=clocks["prompt"]["all"];diff=primary(pg)["a"]["withheld"]["observed_nats"];bank=pg["comparisons"]["domain_direct_vs_bank"]["a"]["withheld"]["observed_nats"]
            lines[6:6]=[f"On prompt feedback, the expanded search changed the confirmed disposition on the original direct history at {when}. Domain-direct gained {fmt(diff,3,True)} nats against original direct and {fmt(bank,3,True)} nats against the bare bank on withheld readings. [Contemporaneous nominees, vetoes and subsequent service](MECHANISM.md)",""]
    for c,cl in clocks.items():
        g=cl["all"];rank=[]
        for arm,z in g["arms"].items():
            v=z["a"]["withheld"];x=None if arm=="domain_direct" else g["comparisons"]["domain_direct_vs_"+arm]["a"]["withheld"]
            rank.append([v["rank"] or "—",NAMES[arm],fmt(v["observed_nats"],3),
                  fmt(x["observed_nats"],3,True) if x else "—",fmt(x["by_class"]["busy"]["nats"],3,True) if x else "—",
                  fmt(x["by_class"]["quiet"]["nats"],3,True) if x else "—",span(x["lower_nats"],x["upper_nats"],2) if x else "—"])
        rank.sort(key=lambda v:v[0] if isinstance(v[0],int) else 99)
        lines.extend([f"### {'Two-month' if c=='delayed' else 'One-month'} feedback","",tab(["Rank","Policy","Raw withheld loss","Gain vs domain direct","Busy gain","Quiet gain","Full audit gain bounds"],rank),""])
        v=primary(g)["a"]["withheld"];best=[NAMES[a] for a,z in g["arms"].items() if z["a"]["withheld"]["rank"]==1]
        if best:
            lines.extend([f"The lowest withheld loss belonged to {', '.join(best)}. The original minus domain-aware direct contrast was {fmt(v['observed_nats'],3,True)} nats on withheld readings and {fmt(primary(g)['a']['all']['observed_nats'],3,True)} on all valid A readings. "
                f"The domain-aware direct gains against the bare bank and the immediate three-band control were {fmt(g['comparisons']['domain_direct_vs_bank']['a']['withheld']['observed_nats'],3,True)} and {fmt(g['comparisons']['domain_direct_vs_band']['a']['withheld']['observed_nats'],3,True)} nats.",""])
    lines.extend(["[All 153 paired scores and class bounds](a_gains.csv) · [Direct policy against all 17 alternatives](domain_comparisons.csv) · [Raw losses and ranks](a_scores.csv)","","## Coverage, classes and review timing",""])
    rows=[]
    for c,cl in clocks.items():
        for period,g in (("Full",cl["all"]),*cl["years"].items()):
            v=primary(g)["a"]["withheld"];full=primary(g)["joint"];fa=g["availability"]["by_direction"][a]
            rows.append([c,period,g["intended"],fa["naturally_known"],fa["recorded_zero"],g["complete"],v["intended"],v["valid"],v["by_class"]["busy"]["n"],v["by_class"]["quiet"]["n"],
                fmt(v["observed_nats"],3,True),span(v["lower_nats"],v["upper_nats"],3),fmt(full["observed_nats"],3,True),span(full["lower_nats"],full["upper_nats"],3)])
    lines.extend([tab(["Clock","Period","Hours","A valid","A zeros","Complete pairs","Audit hours","Audit valid","Busy","Quiet","Audit gain","Full audit bounds","Joint gain","Full joint bounds"],rows),""])
    for c,cl in clocks.items():
        vals={m:primary(z)["a"]["withheld"]["observed_nats"] for m,z in cl["months"].items()}
        counts=Counter("unmeasured" if n is None else "higher" if n<0 else "lower" if n>0 else "tied" for n in vals.values())
        adverse=", ".join(f"{k} ({fmt(v,2,True)})" for k,v in vals.items() if v is not None and v<0)
        lines.extend([f"**{c.capitalize()} feedback.** Domain-aware direct loss was lower in {counts['lower']} months, higher in {counts['higher']} and tied in {counts['tied']}. {counts['unmeasured']} months had no valid audit labels. "+(f"Months with higher loss were {adverse}." if adverse else ""),""])
    lines.extend(["Each missing A can be busy or quiet under the same completion for both policies. A class-specific gain can therefore range from zero to its contribution on that class. The separate class extrema can require different completions. "
        "[Class-specific bounds](class_gain_bounds.csv) · [Monthly source availability](availability.csv) · [Issued joint score comparisons](joint_gains.csv) · [Primary attaining outcomes on unobserved rows](bounds_witness.csv.gz)","","## Paired domain rules, calibration and shifts",""])
    rows=[];cal=[];shift=[]
    for c,cl in clocks.items():
        g=cl["all"]
        for pair in TRIALS:
            x=g["comparisons"][pair];v=x["a"]["withheld"];ca,co=pair.split("_vs_")
            rows.append([c,NAMES[ca],NAMES[co],x["changed_a"],fmt(v["observed_nats"],3,True),fmt(v["by_class"]["busy"]["nats"],3,True),fmt(v["by_class"]["quiet"]["nats"],3,True),
                         fmt(x["schedules"]["a"]["observed_hit_gain"],0,True),span(x["schedules"]["a"]["lower"],x["schedules"]["a"]["upper"])])
        for arm,z in g["arms"].items():
            v=z["calibration"]["withheld"];cal.append([c,NAMES[arm],v["n"],v["busy"],fmt(v["expected_busy"],1),fmt(v["mean_forecast"],4),fmt(v["event_rate"],4),fmt(v["brier"],5),fmt(v["ece"],5)])
            for design,plan in z["schedules"].items():
                k=plan["all"];v=None if arm=="domain_direct" else g["comparisons"]["domain_direct_vs_"+arm]["schedules"][design]
                shift.append([c,NAMES[arm],design,k["shifts"],k["valid_shifts"],fmt(k["observed_hits"],0),span(k["identified_hits"],k["possible_hits"]),fmt(v["observed_hit_gain"],0,True) if v else "—",span(v["lower"],v["upper"]) if v else "—"])
    cold=clocks["delayed"]["all"]["arms"]["domain_direct"]["calibration"]["withheld"]
    if cold["n"]:
        lines.extend([f"The domain-aware direct model predicted {fmt(cold['expected_busy'],2)} busy audit hours against {cold['busy']:,} observed on the delayed clock. Its mean probability differed from the empirical frequency by {fmt(100*cold['signed_calibration_error'],3,True)} percentage points.",""])
    lines.extend([tab(["Clock","Domain model","Original comparator","Changed A forecasts","Withheld gain","Busy","Quiet","A-hit gain","Full hit bounds"],rows),"",
                  tab(["Clock","Policy","Audit valid","Busy","Expected busy","Mean probability","Busy fraction","Brier","ECE"],cal),"",
                  "Reliability uses the ten predeclared probability bins. Empty bins contribute zero weight and have undefined observed rates. [All monthly and yearly calibration](calibration.csv) · [Complete reliability bins](calibration_bins.csv)","",
                  tab(["Clock","Policy","Plan","Assigned","Valid selected","Observed hits","Possible hit count","Domain-direct hit gain","Full gain interval"],shift),"",
                  "Every monthly plan selects floor(intended hours / 10) distinct hours. A-only shifts capture any busy A event. Exclusive shifts capture the chosen field only if the other field is quiet. Both arms receive the same unknown physical state when paired. Counter observations quantify potential coverage. Staffing effects and historical first-publication times are unavailable. "
                  "[Month-by-month shift results](shift_gains.csv) · [Original selections and tie keys](schedule.csv.gz) · [Each policy’s choice at every hour](shift_choices.csv.gz) · [Field-specific gains](directional_shift_gains.csv)",""])
    if (d/"matched_paths.csv").is_file() and (d/"nominee_displacement.csv").is_file():
        with (d/"matched_paths.csv").open() as f:matched=list(csv.DictReader(f))
        with (d/"nominee_displacement.csv").open() as f:displaced=list(csv.DictReader(f))
        as_true=lambda rec,k:rec.get(k,"").lower() in ("1","true")
        lines.extend(["## Did the extra three-region candidates reach service?","",
                      "The declaration describes every possible hour and day type before fitting. A certified empty fourth cell is excluded from that candidate’s fit. A physically possible cell with too few released readings still disqualifies a candidate. The counterfactual nominee below uses the same opening history and incumbent. The served paths include all later decisions.",""])
        summaries=[]
        rows=[]
        for c in CLOCKS:
            for original,extended in (("direct","domain_direct"),("staged","domain_staged"),("fixed_pair","domain_fixed_pair")):
                months=[z for z in matched if z["clock"]==c and z["extended"]==extended]
                opens=[z for z in displaced if z["clock"]==c and z["arm"]==original]
                if original=="direct":
                    nominees=sum(as_true(z,"changes_nominee") for z in opens)
                    changed=sum(as_true(z,"changes_selected_state_on_same_history") for z in opens)
                    nthree=sum(int(z["domain_reachable"])==3 for z in months)
                    different=sum(int(z["different_issued_hours"])>0 for z in months)
                    summaries.append(f"On {c} feedback, allowing three cells changed {nominees} of {len(opens)} direct-policy nominees on the original history and changed the selected state at {changed} of those openings. The operational domain-aware direct path served a three-region correction in {nthree} months. Its A probabilities differed from original direct in {different} of {len(months)} issues.")
                rows.append([c,NAMES[extended],len(opens),sum(as_true(z,"changes_nominee") for z in opens),sum(as_true(z,"is_new_three_region") for z in opens),
                    sum(int(z["domain_reachable"])==3 for z in months),sum(int(z["different_issued_hours"])==0 for z in months),sum(int(z["different_held_known"]) for z in months)])
        for z in summaries:lines.extend([z,""])
        lines.extend([tab(["Clock","Model","Matched openings","Nominee changed","New three-region nominees","Issues serving three regions","Issues with identical forecasts","Changed valid audit forecasts"],rows),"",
                      "[Same-history displaced nominees](nominee_displacement.csv) · [Original issue-by-issue paths](matched_paths.csv) · [Gate decisions and terminal exposure](review_decisions.csv)",""])
    if price:
        rows=[]
        for c in CLOCKS:
            for arm in r["arms"]:
                z=price[c,arm]
                rows.append([c,NAMES[arm],fmt(z["first_scored_issue_ms"],2),fmt(z["issue_us_per_hour"],3),fmt(z["incremental_issue_us_per_hour"],3) if arm in r["arms"][:9] else "—",fmt(z["release_us_per_hour"],3),
                             fmt(z["numeric_peak_upper_bytes"]/1048576,3),fmt(z["traced_total_traced_bytes"]/1048576,3)])
        lines.extend(["## Measured operational cost","","Each policy was measured on its own site and clock. A residual policy includes one copy of the shared calendar and bank. Native tree and calendar controls use their actual components. Three reordered replays supply timings. A separate traced pass records peak Python-visible allocations. Sums of peak numeric component bytes are upper bounds.","",
                  tab(["Clock","Policy","First issue ms","Issue µs/hour","Residual issue µs/hour","Release µs/hour","Numeric peak upper MiB","Traced peak MiB"],rows),""])
        for c in CLOCKS:
            native=price[c,"domain_direct"];old=price[c,"direct"];bank=price[c,"bank"]
            lines.extend([f"On the {c} clock, issuing the domain-aware direct policy took {fmt(native['issue_us_per_hour'],3)} µs per intended hour, compared with {fmt(old['issue_us_per_hour'],3)} for original direct and {fmt(bank['issue_us_per_hour'],3)} for the bare bank.",""])
        workrows=[]
        for c in CLOCKS:
            for a in ("domain_direct","direct","domain_staged","staged","domain_fixed_pair","fixed_pair","band"):
                item=price[c,a]
                workrows.append([c,NAMES[a],fmt(item.get("scored_structural_candidates",0),0),fmt(item.get("scored_eligible_candidates",0),0),
                   fmt(item.get("scored_distinct_partitions"),0),fmt(item.get("scored_eligible_distinct_partitions"),0),fmt(item.get("scored_duplicate_eligible_raw_fits"),0),
                   fmt(item.get("scored_reachable_candidate_cells"),0),fmt(item.get("scored_scored_leaf_offset_options",0),0),fmt(item.get("scored_shadow_role_rows",0),0),
                   fmt(item.get("catalog_metadata_bytes"),0)])
        lines.extend([tab(["Clock","Model","Raw candidates","Eligible","Distinct partitions","Eligible partitions","Duplicate eligible fits","Reachable cells checked","Leaf/offset scores","Shadow role-rows","Catalog metadata bytes"],workrows),"",
                      "Distinct partition counts are accumulated across openings. Unmeasured implementation-specific counters are blank. The domain certificate and catalog have additional retained array and Python metadata scopes, and the costs file lists these separately from the numeric-state upper bound.",""])
        prices_by_arm=read(d,"schedule_costs.json")["scenarios"]["permanent"]["delayed"]
        n=clocks["delayed"]["all"]["intended"]
        for design in r["designs"]:
            z=prices_by_arm["domain_direct/"+design]
            name="A-busy" if design=="a" else "exclusive"
            lines.extend([f"Retrospective construction of the delayed {name} domain-direct schedule took {fmt(z['median_ns']/n/1000,3)} µs per issued hour for sorting, or {fmt((z['median_ns']+prices_by_arm['tie_keys']['median_ns'])/n/1000,3)} µs including the common tie keys.",""])
        lines.extend(["[Standalone wall and CPU time, component peaks and search work](costs.csv) · [Raw counts by phase and policy](work_counts.csv) · [Separate schedule ranking prices](schedule_costs.csv) · [Source and audit storage](data_costs.csv)",""])
    for name,text in (("MECHANISM.md","Nominations, three-cell service, vetoes and exposure"),):
        if (d/name).is_file():lines.extend([f"[{text}]({name})",""])
    if (d/"reproduction.json").is_file():
        rr=read(d,"reproduction.json")
        if rr.get("verified"):lines.extend([f"A clean reissue reproduced {rr.get('byte_identical_files',len(rr.get('sha256',{})))} deterministic artifacts byte-for-byte and reconciled each retained standalone state maximum. [Site reproduction receipt](reproduction.json)",""])
    if (HERE.parent/"checks"/"primary_field.md").is_file():lines.extend(["[Independent check of both field primaries and the missing audit reading](../../checks/primary_field.md)",""])
    if (HERE/"verification.json").is_file():lines.extend(["[Independent field reconstruction](../verification.json)",""])
    lines.extend(["[Immutable issue receipt](execution_receipt.json) · [Original forecasts](panels.csv.gz) · [Machine-readable results](results.json)","",
                  "To rebuild the report, run the following from the repository root.","","```sh",f"python3 -B research/growth_coordination_20261120/round_25/evaluation/make_report.py --site {site}","```"])
    (d/("RESULTS.md" if price else "OUTCOME_READOUT.md")).write_text("\n".join(lines)+"\n")


def main(site,d,partial):
    r=read(d,"results.json")
    if site!=r["site"]:raise ValueError("Mixed site inputs")
    verify(d,r);tables(d,r);render(d,r,None if partial else prices(d,r))


def index(directory):
    lines=["# Field outcomes for the reachable-cell rule","",
           "The field primary is the change in withheld northbound loss at Broadway with two-month feedback. Fremont reuses a previously studied window as a transfer comparison. Positive gain means allowing certified three-cell candidates reduced forecast loss. A candidate can change later forecasts even if it never enters service. Each site uses its own measurements.",""]
    for site,name,period in (("broadway","Broadway Cycle Track","2017–18"),("fremont","Fremont Bridge","2015–16")):
        r=read(directory/site,"results.json");cl=r["scenarios"]["permanent"]["clocks"];v=primary(cl["delayed"]["all"])["a"]["withheld"]
        pr=primary(cl["prompt"]["all"])["a"]["withheld"];rank=cl["delayed"]["all"]["arms"]["domain_direct"]["a"]["withheld"]["rank"]
        lines.extend([f"## {name}, {period}","",
           f"Original minus domain-aware direct loss was **{fmt(v['observed_nats'],3,True)} nats** on {v['valid']:,} valid withheld readings with two-month feedback. The sharp gain range over all {v['intended']:,} intended audit hours was {span(v['lower_nats'],v['upper_nats'],3)}. With one-month feedback the gain was {fmt(pr['observed_nats'],3,True)} nats. "
           +(f"The domain-aware direct policy ranked {rank} of 18 on delayed feedback. " if rank is not None else "No measured ranking was available. ")
           +f"[Site results]({site}/RESULTS.md) · [Policy gains and bounds]({site}/domain_comparisons.csv) · [Standalone prices]({site}/costs.csv)",""])
    lines.extend(["[Registered field scores](OUTCOMES_PROTOCOL.md) · [Pre-score source coverage](source/CENSUS.md) · [Clean reproduction procedure](REPRODUCTION.md)"])
    (directory/"RESULTS.md").write_text("\n".join(lines)+"\n")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);sel=p.add_mutually_exclusive_group(required=True)
    sel.add_argument("--site",choices=("broadway","fremont"));sel.add_argument("--index",action="store_true")
    p.add_argument("--directory",type=Path);p.add_argument("--outcomes-only",action="store_true");a=p.parse_args()
    if a.index:index(a.directory or HERE)
    else:main(a.site,a.directory or HERE/a.site,a.outcomes_only)
