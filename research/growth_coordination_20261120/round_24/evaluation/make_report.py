"""Export the site-specific comparison tables and rebuild a field readout from original receipts."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
import importlib.util
import json
import math
from pathlib import Path
from statistics import median

HERE=Path(__file__).resolve().parent
R23=HERE.parents[1]/"round_23/evaluation"
spec=importlib.util.spec_from_file_location("r24_frozen_report",R23/"make_report.py")
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
read=prior.read;csvfile=prior.csvfile;fmt=prior.fmt;tab=prior.tab;span=prior.span
NATIVE=("direct","global","staged","fixed_stump","fixed_pair","bank")
CLOCKS=("delayed","prompt")
NAME={"direct":"Direct pair","global":"Global offset","staged":"Staged tree","fixed_stump":"Immediate fixed stump",
      "fixed_pair":"Immediate fixed pair","bank":"Bare stump bank","guarded":"Prior guarded tree","unguarded":"Prior unguarded tree",
      "root":"Prior refittable root","immediate":"Prior immediate tree","base":"Direct quarter","pooled":"Pooled calendar",
      "month":"Monthly calendar","rolling":"Four-release calendar"}
def primary(g):return g["comparisons"]["direct_vs_global"]


def hit_sentence(gain,label):
    if gain is None:return f"had no observed comparison for {label}"
    if gain==0:return f"covered the same number of {label}"
    return f"covered {abs(gain):,} "+("more " if gain>0 else "fewer ")+label


def relative_loss(gain):
    if gain is None:return "had no measured loss comparison with the bare bank"
    if gain==0:return "tied the bare bank on withheld readings"
    return f"had {fmt(abs(gain),3)} nats "+("less" if gain>0 else "more")+" withheld loss than the bare bank"


def flat(record,prefix=""):
    out={}
    for name,v in record.items():
        key=f"{prefix}{name}"
        if isinstance(v,dict):out.update(flat(v,key+"_"))
        elif not isinstance(v,list):out[key]=v
    return out


def verify(d,r):
    import hashlib
    for n in ("schedule.csv.gz","schedule_ties.csv.gz","bounds_witness.csv.gz"):
        with (d/n).open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==r[n]["sha256"]
    witness=defaultdict(lambda:([],[]))
    with gzip.open(d/"bounds_witness.csv.gz","rt",newline="") as f:
        for row in csv.DictReader(f):
            key=(row["clock"],row["month"],row["quantity"])
            for j,t in enumerate(("min","max")):
                assert row[t+"_state"] in row["feasible_states"].split("|")
                witness[key][j].append(float(row[t+"_gain"]))
    close=lambda x,y:math.isclose(x,y,rel_tol=1e-12,abs_tol=2e-8)
    for c,cl in r["scenarios"]["permanent"]["clocks"].items():
        for _,_,g in prior.periods(cl):
            assert len(g["arms"])==14 and len(g["comparisons"])==91
            for arm in g["arms"].values():
                for target,cal in arm["calibration"].items():
                    score=arm["a"][target]
                    assert sum(z["n"] for z in cal["bins"])==cal["n"]==score["valid"]
                    assert sum(z["busy"] for z in cal["bins"])==cal["busy"]==score["by_class"]["busy"]["n"]
                    assert close(math.fsum(z["brier_numerator"] for z in cal["bins"]),cal["brier_numerator"])
            for v in g["comparisons"].values():
                for target,x in v["a"].items():
                    assert close(x["additive_nats"],math.fsum(clss["additive_nats"] for clss in x["by_class"].values()))
        for name,v in cl["all"]["comparisons"].items():
            for sample,z in v["a"].items():
                for field in ("lower_nats","upper_nats","additive_nats"):
                    assert close(z[field],math.fsum(g["comparisons"][name]["a"][sample][field] for g in cl["months"].values()))
            for design,z in v["schedules"].items():
                for field in ("lower","upper","additive_observed_hit_gain"):
                    assert z[field]==sum(g["comparisons"][name]["schedules"][design][field] for g in cl["months"].values())
        for mo,g in cl["months"].items():
            x=primary(g)
            for kind,vals,base in (("withheld_a_loss",x["a"]["withheld"],"additive_nats"),("all_a_loss",x["a"]["all"],"additive_nats"),("joint_loss",x["joint"],"additive_nats"),
                 ("a_hits",x["schedules"]["a"],"additive_observed_hit_gain"),("exclusive_hits",x["schedules"]["exclusive"],"additive_observed_hit_gain")):
                for idx,side in enumerate(("lower","upper")):
                    delta=math.fsum(witness[c,mo,kind][idx])
                    assert close(vals.get(side,vals.get(side+"_nats")),vals[base]+delta)


def tables(d,r):
    prior.export(d,r);prior.memberships(d,r)
    rows=[]
    for c,cl in r["scenarios"]["permanent"]["clocks"].items():
        for level,period,g in prior.periods(cl):
            for a in r["arms"]:
                if a=="direct":continue
                compared=g["comparisons"]["direct_vs_"+a];x=compared["a"]["withheld"]
                rows.append(dict(site=r["site"],clock=c,level=level,period=period,comparator=a,direct_rank=g["arms"]["direct"]["a"]["withheld"]["rank"],
                    comparator_rank=g["arms"][a]["a"]["withheld"]["rank"],direct_raw_nats=g["arms"]["direct"]["a"]["withheld"]["observed_nats"],
                    comparator_raw_nats=g["arms"][a]["a"]["withheld"]["observed_nats"],**prior.a_flat(x),
                    changed_issued_a=compared["changed_a"],all_valid_a_gain=compared["a"]["all"]["observed_nats"],
                    joint_gain=compared["joint"]["observed_nats"],a_hit_gain=compared["schedules"]["a"]["observed_hit_gain"],
                    a_hit_lower=compared["schedules"]["a"]["lower"],a_hit_upper=compared["schedules"]["a"]["upper"],
                    exclusive_hit_gain=compared["schedules"]["exclusive"]["observed_hit_gain"],exclusive_hit_lower=compared["schedules"]["exclusive"]["lower"],
                    exclusive_hit_upper=compared["schedules"]["exclusive"]["upper"]))
    csvfile(d,"direct_comparisons",rows)


def resource_tables(d,r):
    site=r["site"];hist=R23/site;nc=read(d,"standalone_costs.json")["clocks"];native_work=read(d,"work.json")["clocks"]
    with (hist/"costs.csv").open(newline="") as f: old={(z["clock"],z["arm"]):z for z in csv.DictReader(f)}
    price=[];work=[];schedule=[];sched=read(d,"schedule_costs.json")["scenarios"]["permanent"]
    for c,clock in r["scenarios"]["permanent"]["clocks"].items():
        n=clock["all"]["intended"]
        for scope,items in (("shared_bank",native_work[c]["shared_bank"]),("residual",native_work[c]["arms"])):
            for name,v in items.items():
                for k,x in flat(v).items():
                    if isinstance(x,(int,float)) and not isinstance(x,bool):work.append(dict(site=site,clock=c,scope=scope,component=name,statistic=k,value=x))
        for a in r["arms"]:
            header=dict(site=site,clock=c,arm=a,issued_hours=n)
            if a in NATIVE:
                z=nc[c][a];med=z["medians"];trace=z["trace"]
                row=dict(**header,provenance="current standalone bank plus residual" if a!="bank" else "current shared bank alone",
                    issue_us_per_hour=z["median_scored_issue_us_per_hour"],release_us_per_hour=z["median_scored_release_us_per_hour"],
                    incremental_issue_us_per_hour=z["incremental_issue_us_per_hour"],incremental_release_us_per_hour=z["incremental_release_us_per_hour"],
                    first_scored_issue_ms=med["standalone"]["cut_issue"]/1e6,
                    numeric_peak_upper_bytes=sum(z[k] for k in ("calendar_peak_numeric_bytes","head_peak_numeric_bytes","residual_peak_numeric_bytes")),
                    **{k:z[k] for k in ("calendar_peak_numeric_bytes","head_peak_numeric_bytes","residual_peak_numeric_bytes")},
                    **flat(trace,"traced_"),**flat(med,"median_ns_"))
                for k in ("bank","residual","standalone"):
                    for source,prefix in (("passes_ns","wall"),("passes_cpu_ns","cpu")):
                        for stages,phase in ((("cut_issue","scored_issue"),"issue"),(("scored_release","terminal_release"),"release")):
                            row[f"{prefix}_{k}_{phase}_us_per_hour"]=median(sum(rep.get(k,{}).get(w,0) for w in stages) for rep in z[source])/(1000*n)
            else:
                z=old[c,a]
                row=dict(**header,provenance="round 23 original standalone calendar and policy",
                    issue_us_per_hour=float(z["median_scored_issue_us_per_hour"]),release_us_per_hour=float(z["median_scored_release_us_per_hour"]),
                    first_scored_issue_ms=float(z["median_cut_issue_ns"])/1e6,numeric_peak_upper_bytes=int(z["separate_numeric_peak_upper_bytes"]),
                    calendar_peak_numeric_bytes=int(z["calendar_peak_numeric_bytes"]),head_peak_numeric_bytes=int(z["head_peak_numeric_bytes"]),
                    traced_total_traced_bytes=int(z["traced_total_traced_bytes"]),traced_over_entry_bytes=int(z["traced_over_entry_bytes"]),
                    traced_temporary_above_endpoints_bytes=int(z["traced_temporary_above_endpoints_bytes"]))
            price.append(row)
            for design in r["designs"]:
                zz=sched[c][a+"/"+design];key=sched[c]["tie_keys"]
                schedule.append(dict(**header,design=design,monthly_rank_calls=zz["calls"],rank_wall_ns=zz["median_ns"],common_keys_wall_ns=key["median_ns"],
                    rank_us_per_hour=zz["median_ns"]/(n*1000),with_common_keys_us_per_hour=(zz["median_ns"]+key["median_ns"])/(n*1000),
                    rank_peak_above_entry_bytes=zz["peak_above_entry"],rank_temporary_bytes=zz["temporary_bytes"]))
    csvfile(d,"costs",price);csvfile(d,"work_counts",work);csvfile(d,"schedule_costs",schedule)
    storage=[]
    for scope,directory,names in (("original input package",HERE/"source"/site,("feedback.csv.gz","delayed.npz","prompt.npz")),
              ("frozen previous forecasts",hist,("panels.csv.gz",)),("offline-only assessment",R23/"source"/site,("assessment.csv.gz","day_mask.csv")),
              ("new issue archive",d,("panels.csv.gz","commitments.jsonl.gz","confirmations.csv.gz","issues.jsonl.gz","work.json","timing.json","execution_receipt.json")),
              ("offline scoring and pricing",d,("results.json","schedule.csv.gz","schedule_ties.csv.gz","bounds_witness.csv.gz","schedule_costs.json","standalone_costs.json"))):
        for name in names:
            if (directory/name).is_file():storage.append(dict(site=site,scope=scope,file=name,stored_bytes=(directory/name).stat().st_size))
    csvfile(d,"data_costs",storage)
    return {(v["clock"],v["arm"]):v for v in price}


def records_by_clock(path):
    served=defaultdict(lambda:defaultdict(list));reviews=defaultdict(lambda:defaultdict(list))
    if not path.is_file():return served,reviews
    with gzip.open(path,"rt") as f:
        for line in f:
            x=json.loads(line);c=x["clock"]
            if x["kind"]=="issue" and x["phase"]=="scored":
                for a,z in x["arms"].items():served[c][a].append((x["month"],z["state"]))
            if x["kind"]=="release":
                for a,z in x["arms"].items():
                    if z.get("review") is not None:reviews[c][a].append(z["review"])
    return served,reviews


def render(d,r,price):
    site=r["site"];title,years,_,what,context=prior.info(r);field_a,field_b=r["field_ids"]
    clocks=r["scenarios"]["permanent"]["clocks"];delayed=clocks["delayed"]["all"];v=primary(delayed)["a"]["withheld"]
    desc="reduced" if v["additive_nats"]>0 else "increased" if v["additive_nats"]<0 else "tied"
    if v["valid"]:
        opening=(f"With two-month feedback, the direct-pair correction {desc} withheld log loss "
            +(f"by **{fmt(abs(v['additive_nats']),3)} nats** against the global-only correction" if desc!="tied" else "with the global-only correction")
            +f" across **{v['valid']:,}** observations. Global loss was {fmt(delayed['arms']['global']['a']['withheld']['observed_nats'],3)} nats and direct-pair loss was "
             f"{fmt(delayed['arms']['direct']['a']['withheld']['observed_nats'],3)}. Global minus direct was {fmt(v['nats_per_valid'],6,True)} nats per reading. "
             f"Busy readings ({v['by_class']['busy']['n']:,}) contributed {fmt(v['by_class']['busy']['nats'],3,True)} nats and quiet readings ({v['by_class']['quiet']['n']:,}) {fmt(v['by_class']['quiet']['nats'],3,True)}.")
    else:opening="The site supplied no valid withheld assessments for the field endpoint. The tables preserve the missing-data bounds."
    lines=[f"# {title} bank corrections, {years}","",opening,"",
           f"This {'prespecified field comparison' if site=='fremont' else 'separate transfer comparison'} reuses published outcomes and baseline forecasts. A is `{field_a}` and B is `{field_b}`. Busy A means at least 25 {what} in an intended hour. {context} "
           "The learners had no scored B readings and received valid A only on the prescribed non-audit dates at first release. "
           "[Registered field method](../PROTOCOL.md) · [Registered scoring and schedules](../OUTCOMES_PROTOCOL.md) · [Original census](../../../round_23/evaluation/source/CENSUS.md)","",
           "## Direct pair against the alternatives","",
           "Direct can challenge a global offset with a crossed pair immediately. Staged must first admit a stump. The two fixed-capacity controls select a new stump or crossed pair at each opening and serve it immediately. Every new residual acts on the same evolving bank. Positive loss gains below favor direct pair.",""]
    action=primary(delayed)["schedules"]
    window_a=primary(delayed)["a"]["all"]
    lines[4:4]=[f"On all valid A readings, including dates released during learning, the gain was {fmt(window_a['observed_nats'],3,True)} nats. At the same budget of {delayed['budget']:,} shifts, direct {hit_sentence(action['a']['observed_hit_gain'],'A-busy events')} and {hit_sentence(action['exclusive']['observed_hit_gain'],'exclusive events')} than global. It {relative_loss(delayed['comparisons']['direct_vs_bank']['a']['withheld']['observed_nats'])}. [Original shifts](schedule.csv.gz) · [All scored alternatives](direct_comparisons.csv)",""]
    for c,cl in clocks.items():
        g=cl["all"];a=g["arms"]["direct"];rows=[]
        for arm in r["arms"]:
            raw=g["arms"][arm]["a"]["withheld"]
            if arm=="direct":gains=["—"]*5
            else:
                diff=g["comparisons"]["direct_vs_"+arm];p=diff["a"]["withheld"]
                gains=[fmt(p["observed_nats"],3,True),fmt(p["by_class"]["busy"]["nats"],3,True),fmt(p["by_class"]["quiet"]["nats"],3,True),
                       fmt(diff["a"]["all"]["observed_nats"],3,True),span(p["lower_nats"],p["upper_nats"],2)]
            rows.append([raw["rank"] or "—",NAME[arm],fmt(raw["observed_nats"],3),*gains])
        rows.sort(key=lambda v:v[0] if isinstance(v[0],int) else 99)
        lines.extend([f"### {'Two-month' if c=='delayed' else 'One-month'} feedback","",tab(["Rank","Policy","Raw withheld loss","Gain vs direct","Busy gain","Quiet gain","All-valid A gain","Full audit bounds"],rows),""])
        w=primary(g)["a"]["withheld"];best=[NAME[arm] for arm,k in g["arms"].items() if k["a"]["withheld"]["rank"]==1]
        lines.extend([f"The lowest measured loss belonged to {', '.join(best) or 'no policy'}. Direct ranked {a['a']['withheld']['rank']} of {len(r['arms'])}. "
          f"The direct gain over staged was {fmt(g['comparisons']['direct_vs_staged']['a']['withheld']['observed_nats'],3,True)} nats, over the bare bank {fmt(g['comparisons']['direct_vs_bank']['a']['withheld']['observed_nats'],3,True)}, and over an immediately refitted crossed pair {fmt(g['comparisons']['direct_vs_fixed_pair']['a']['withheld']['observed_nats'],3,True)}.",""])
    lines.extend(["The assignments, scores and reliability summaries of all nine historical policies were checked against their original site results. "
                 "[Direct against all 13 alternatives](direct_comparisons.csv) · [All 91 paired A scores](a_gains.csv) · [Absolute loss, ranks and classes](a_scores.csv) · [Bounds on each class contribution](class_gain_bounds.csv)","","As a descriptive extension, the class-bound table allows each missing A outcome either to contribute its own class-specific gain or to contribute zero by falling in the other class. The busy and quiet extrema are individually attainable and can require different completions. All withheld class contributions at this site are fully measured.","","## When the gains occurred",""])
    rows=[]
    for c,cl in clocks.items():
        for label,g in (("Full",cl["all"]),*cl["years"].items()):
            p=primary(g)["a"]["withheld"];cc=primary(g)["joint"]
            rows.append([c,label,g["intended"],g["complete"],p["intended"],p["valid"],p["by_class"]["busy"]["n"],p["by_class"]["quiet"]["n"],
                         fmt(p["by_class"]["busy"]["nats"],3,True),fmt(p["by_class"]["quiet"]["nats"],3,True),fmt(p["observed_nats"],3,True),fmt(cc["observed_nats"],3,True),span(cc["lower_nats"],cc["upper_nats"],2)])
    lines.extend([tab(["Clock","Period","Hours","Valid pairs","Audit hours","Audit valid","Busy","Quiet","Busy gain","Quiet gain","Audit gain","Joint gain","Full joint bounds"],rows),""])
    for c,cl in clocks.items():
        amounts={mo:primary(g)["a"]["withheld"]["observed_nats"] for mo,g in cl["months"].items()}
        signs=Counter("missing" if x is None else "loss" if x<0 else "gain" if x>0 else "tie" for x in amounts.values())
        adverse=", ".join(f"{t} ({fmt(n,2,True)})" for t,n in amounts.items() if n is not None and n<0)
        lines.extend([f"**{c.capitalize()} feedback.** Direct had lower loss in {signs['gain']} months, higher loss in {signs['loss']}, and equal measured loss in {signs['tie']}. {signs['missing']} had no valid audit targets. "
            +(f"Months with higher direct loss were {adverse}." if adverse else ""),""])
    lines.extend(["[All 24 monthly class contributions](direct_comparisons.csv) · [Source coverage and state frequencies](coverage.csv) · [Reasons by field](availability.csv) · [Four-state bounds](joint_gains.csv)","","## Calibration on withheld readings",""])
    rows=[]
    for c,cl in clocks.items():
        for a in r["arms"]:
            v=cl["all"]["arms"][a]["calibration"]["withheld"]
            rows.append([c,NAME[a],fmt(v["mean_forecast"],4),fmt(v["event_rate"],4),fmt(v["signed_calibration_error"],4,True),
                         fmt(v["expected_busy"],1),v["busy"],fmt(v["brier"],5),fmt(v["ece"],5)])
    direct=delayed["arms"]["direct"]["calibration"]["withheld"]
    if direct["n"]:
        global_=delayed["arms"]["global"]["calibration"]["withheld"]
        lines.extend([f"The delayed direct-pair forecast expected {fmt(direct['expected_busy'],1)} busy hours against {direct['busy']:,} measured. Its mean probability differed from the measured frequency by {fmt(100*direct['signed_calibration_error'],2,True)} percentage points. Its Brier score was {fmt(direct['brier'],5)}, compared with {fmt(global_['brier'],5)} for the global correction.",""])
    lines.extend([tab(["Clock","Policy","Mean probability","Busy fraction","Mean minus fraction","Expected busy","Observed busy","Brier","ECE"],rows),"",
       "Calibration uses ten fixed bins and counts every valid withheld hour once. ECE weights each bin’s absolute error by its observed size. "
       "[Window, yearly and monthly calibration](calibration.csv) · [All decile counts](calibration_bins.csv)","","## Which shifts the forecasts selected",""])
    rows=[]
    for c,cl in clocks.items():
        g=cl["all"]
        for a in r["arms"]:
            for design in r["designs"]:
                p=g["arms"][a]["schedules"][design]["all"];pair=None if a=="direct" else g["comparisons"]["direct_vs_"+a]["schedules"][design]
                rows.append([c,NAME[a],design,p["shifts"],p["valid_shifts"],fmt(p["observed_hits"],0),fmt(p["hit_rate"],3),
                             fmt(pair["observed_hit_gain"],0,True) if pair else "—",span(pair["lower"],pair["upper"]) if pair else "—"])
    lines.extend([tab(["Clock","Policy","Plan","Planned","Valid","Hits","Hit rate","Direct minus these hits","Full gain range"],rows),"",
        "The A-only shift covers any busy A hour. An exclusive shift covers an hour when its selected field alone was busy. Monthly assignments use floor(intended hours / 10). The sharp intervals evaluate both assignments on the same compatible physical state, including any shared or opposite-field selection. Counter events measure potential observation coverage. Staffing effects and historical first-publication times are unavailable. "
        "[All original selected hours](schedule.csv.gz) · [All monthly plans and field-specific contrasts](shift_gains.csv) · [All assigned and unassigned hours](shift_choices.csv.gz) · [Missing outcome witnesses](bounds_witness.csv.gz)",""])
    serves,rev=records_by_clock(d/"issues.jsonl.gz")
    if serves:
        lines.extend(["## Served corrections and gate decisions","","A crossed pair has four learned offsets. The numbers below count issues by their actual served topology. An accepted decision after the last usable issue has zero service.",""])
        rows=[]
        for c in CLOCKS:
            for a in NATIVE[:-1]:
                states=serves[c][a];weights=Counter(len(st[0]) for _,st in states)
                pairs=[mo+" ("+",".join(map(str,st[0]))+")" for mo,st in states if len(st[0])==2]
                v=rev[c][a];vetoes=Counter(k for event in v for k in event.get("vetoes",[]))
                rows.append([c,NAME[a],weights[0],weights[1],weights[2],pairs[0] if pairs else "—",len(v),sum(bool(x["installed"]) for x in v),sum(bool(x["terminal"]) for x in v),", ".join(f"{k}={n}" for k,n in sorted(vetoes.items())) or "—"])
        lines.extend([tab(["Clock","Policy","Global issues","Stump issues","Crossed issues","First crossed issue (feature IDs)","Gate reviews","Installs","Terminal reviews","Failed hurdles"],rows),"",
                      "The hurdle names in the table correspond to gains against the incumbent (ti), the refit (tr), and each component stump (ts0 and ts1). "
                      "[Original issues and releases](issues.jsonl.gz) · [Prospective confirmation probabilities](confirmations.csv.gz)",""])
    if price:
        lines.extend(["## What the forecasts cost","","New standalone prices time one evolving bank, its calendars and one correction on the same replay. Incremental time prices just the selected correction. The eight inherited policies retain their original measured standalone prices. Time excludes tape loading and commitment checks. Memory is reported as the summed upper bound of individual numeric peaks and as a separate Python-visible allocation trace.",""])
        rows=[]
        for c in CLOCKS:
            for a in r["arms"]:
                z=price[c,a]
                rows.append([c,NAME[a],fmt(z["first_scored_issue_ms"],2),fmt(z["issue_us_per_hour"],3),fmt(z["incremental_issue_us_per_hour"],3) if a in NATIVE else "—",
                             fmt(z["release_us_per_hour"],3),fmt(z["incremental_release_us_per_hour"],3) if a in NATIVE else "—",fmt(z["numeric_peak_upper_bytes"]/1048576,3),fmt(z["traced_total_traced_bytes"]/1048576,3)])
        lines.extend([tab(["Clock","Policy","First scored panel ms","Issue µs/hour","Residual issue µs/hour","Release µs/hour","Residual release µs/hour","Numeric peak upper MiB","Traced peak MiB"],rows),"",
                 "[Full timings, including CPU and bank component](costs.csv) · [Actual work counters](work_counts.csv) · [Standalone replay receipt](standalone_costs.json) · [Offline shift-ranking costs](schedule_costs.csv) · [Source and archive bytes](data_costs.csv)",""])
        direct_cost=price["delayed","direct"];bare=price["delayed","bank"];glob=price["delayed","global"]
        lines.extend([f"With delayed feedback, direct took {fmt(direct_cost['issue_us_per_hour'],3)} µs per issued hour, including {fmt(direct_cost['incremental_issue_us_per_hour'],3)} µs of residual work. The standalone bare bank took {fmt(bare['issue_us_per_hour'],3)} µs and the global correction including its own bank took {fmt(glob['issue_us_per_hour'],3)} µs. Those medians come from separately timed, reordered replays.",""])
        operational=read(d,"work.json")["clocks"]
        workrows=[]
        for c in CLOCKS:
            for a,account in operational[c]["arms"].items():
                w=account["scored"]
                workrows.append([c,NAME[a],w.get("openings",0),w.get("structural_candidates",0),w.get("eligible_candidates",0),
                    w.get("stump_fits",0),w.get("pair_fits",0),w.get("scored_leaf_offset_options",0),w.get("shadow_role_rows",0),
                    w.get("distinct_shadow_score_rows",0)])
        lines.extend([tab(["Clock","Residual policy","Search openings","Topologies checked","Eligible","Stump fits","Pair fits","Leaf/offset scores","Shadow role-rows","Distinct shadow row scores"],workrows),""])
        with (d/"schedule_costs.csv").open() as f:
            sr=[z for z in csv.DictReader(f) if z["arm"]=="direct" and z["clock"]=="delayed"]
        ranks=" and ".join(f"{fmt(float(z['with_common_keys_us_per_hour']),3)} µs/hour for the "+("A-busy" if z["design"]=="a" else "exclusive")+" plan" for z in sr)
        lines.extend([f"After the forecasts were issued, sorting the delayed direct-pair plans with their original field tie keys took {ranks}. These are offline allocation costs. The shared bank's search and reweighting counters appear once per clock in the work export.",""])
    for name,text in (("MECHANISM.md","Review evidence, vetoes and subsequent service"),("native_reproduction.json","Independent native replay receipt")):
        if (d/name).is_file():lines.extend([f"[{text}]({name})",""])
    if (d/"reproduction.json").is_file():
        rec=read(d,"reproduction.json")
        if rec.get("verified"):
            lines.extend([f"The clean reissue reproduced all {rec['byte_identical_files']} deterministic site artifacts byte-for-byte and reconciled retained numeric memory in each standalone benchmark. [Clean reissue receipt](reproduction.json)",""])
    if (HERE/"reproduction.json").is_file():lines.extend(["[Both sites’ independent clean replay](../reproduction.json)",""])
    if (HERE/"verification.json").is_file():lines.extend(["[Independent numerical and cost checks](../verification.json)",""])
    lines.extend(["[Original probability ledger](panels.csv.gz) · [Execution receipt](execution_receipt.json) · [Machine-readable results](results.json)","",
                   "Rebuild from the repository root.","","\x60\x60\x60sh",f"python3 -B research/growth_coordination_20261120/round_24/evaluation/make_report.py --site {site}","\x60\x60\x60"])
    (d/("RESULTS.md" if price else "OUTCOME_READOUT.md")).write_text("\n".join(lines)+"\n")


def run(d,site,partial,*,history=None,source=None):
    r=read(d,"results.json")
    if r["site"]!=site:raise ValueError("Wrong site")
    verify(d,r);tables(d,r)
    from class_bounds import export as export_class_bounds
    export_class_bounds(d,history or R23/site,source or R23/"source"/site,r)
    render(d,r,None if partial else resource_tables(d,r))


def index(directory):
    lines=["# Field results for the bank corrections","",
           "The primary field comparison prices the direct-pair correction against a global-only correction at Fremont with two-month feedback. These sites reuse outcomes and bank forecasts previously examined in round 23. Positive gain means that the direct pair reduced loss. Each site uses its own measured targets.",""]
    for site in ("fremont","thomas"):
        r=read(directory/site,"results.json");title,years,_,_,_=prior.info(r);clocks=r["scenarios"]["permanent"]["clocks"]
        g=clocks["delayed"]["all"];h=clocks["prompt"]["all"];v=primary(g)["a"]["withheld"];x=g["comparisons"]["direct_vs_bank"]["a"]["withheld"]
        best=", ".join(NAME[a] for a,arm in g["arms"].items() if arm["a"]["withheld"]["rank"]==1)
        lines.extend([f"## {title}, {years}","",
           f"Global minus direct-pair loss was **{fmt(v['observed_nats'],3,True)} nats** on {v['valid']:,} withheld readings with delayed feedback and {fmt(primary(h)['a']['withheld']['observed_nats'],3,True)} nats with prompt feedback. "
           f"Direct ranked {g['arms']['direct']['a']['withheld']['rank']} of 14 on delayed feedback. It {relative_loss(x['observed_nats'])}. {best} had the lowest delayed loss. "
           +f"[Site results]({site}/RESULTS.md) · [Served corrections]({site}/MECHANISM.md) · [Operating costs]({site}/costs.csv)",""])
    lines.extend(["[Frozen field protocol](PROTOCOL.md) · [Registered scores and schedules](OUTCOMES_PROTOCOL.md) · [Source editions and original clocks](source/README.md) · [Clean replay procedure](REPRODUCTION.md)"])
    (directory/"RESULTS.md").write_text("\n".join(lines)+"\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--site",choices=("fremont","thomas"));mode.add_argument("--index",action="store_true")
    parser.add_argument("--directory",type=Path);parser.add_argument("--outcomes-only",action="store_true");args=parser.parse_args()
    if args.index:index(args.directory or HERE)
    else:run(args.directory or HERE/args.site,args.site,args.outcomes_only)
