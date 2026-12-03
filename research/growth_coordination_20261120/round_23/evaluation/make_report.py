"""Rebuild one public field-site evaluation summary and normalized CSV tables from original receipts."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
import hashlib
import io
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent


def read(d,name):
    return json.loads((d/name).read_bytes())


def scalars(z):
    return {k:v for k,v in z.items() if not isinstance(v,(dict,list,tuple))}


def periods(z):
    yield "all","full",z["all"]
    for level in ("years","months"):
        for m,v in z[level].items():yield level[:-1],m,v


def csvfile(d,name,rows):
    fields=tuple(dict.fromkeys(k for row in rows for k in row))
    with (d/(name+".csv")).open("w",newline="") as f:
        w=csv.DictWriter(f,fields,lineterminator="\n");w.writeheader();w.writerows(rows)


def a_flat(z):
    v=scalars(z)
    for k,data in z["by_class"].items():
        v.update({k+"_"+field:val for field,val in data.items()})
    return v


def export(d,r):
    tables=defaultdict(list)
    def add(name,head,z):tables[name].append({**head,**z})
    def contrast(h,z):
        for target,v in z["a"].items():add("a_gains",{**h,"target":target},a_flat(v))
        add("joint_gains",h,{**scalars(z),**z["joint"]})
        for design,tr in z["schedules"].items():
            key={**h,"design":design};add("shift_gains",key,scalars(tr))
            for k,v in tr["parts"].items():add("schedule_attribution",{**key,"component":k},v)
            for k,v in tr["by_direction"].items():add("directional_shift_gains",{**key,"direction":k},v)
    for s,x in r["scenarios"].items():
        for c,sc in x["clocks"].items():
            for level,m,g in periods(sc):
                h=dict(site=r["site"],resource_id=r["resource_id"],scenario=s,clock=c,level=level,period=m)
                add("coverage",h,{**scalars(g),**scalars(g["availability"]),**{"state_"+k:v for k,v in g["by_state"].items()}})
                for side,v in g["availability"]["by_direction"].items():
                    add("availability",{**h,"direction":side},{**scalars(v),**{"reason_"+k:n for k,n in v["reason_counts"].items()}})
                for a,z in g["arms"].items():
                    k={**h,"arm":a};add("joint_scores",k,z["joint"])
                    for target,cal in z["calibration"].items():
                        add("calibration",{**k,"target":target},scalars(cal))
                        for binc in cal["bins"]:add("calibration_bins",{**k,"target":target},binc)
                    for target,v in z["a"].items():add("a_scores",{**k,"target":target},a_flat(v))
                    for design,plans in z["schedules"].items():
                        for side,v in {"all":plans["all"],**plans["by_direction"]}.items():add("shift_coverage",{**k,"design":design,"direction":side},v)
                for name,z in g["comparisons"].items():
                    a,b=name.split("_vs_");contrast({**h,"candidate":a,"comparator":b},z)
    for name,rows in tables.items():csvfile(d,name,rows)


def check(d,r):
    for n in ("schedule.csv.gz","schedule_ties.csv.gz","bounds_witness.csv.gz"):
        with (d/n).open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==r[n]["sha256"]
    sums=defaultdict(lambda:([],[]))
    with gzip.open(d/"bounds_witness.csv.gz","rt",newline="") as f:
        for v in csv.DictReader(f):
            x,y=sums[v["scenario"],v["clock"],v["month"],v["quantity"]];x.append(float(v["min_gain"]));y.append(float(v["max_gain"]))
            assert all(v[key] in v["feasible_states"].split("|") for key in ("min_state","max_state"))
    for s,sc in r["scenarios"].items():
        for c,k in sc["clocks"].items():
            for _,_,group in periods(k):
                for target in ("withheld","all","nonwithheld"):
                    losses=[arm["a"][target]["observed_nats"] for arm in group["arms"].values()]
                    for arm in group["arms"].values():
                        score=arm["a"][target];cal=arm["calibration"][target];bins=cal["bins"]
                        assert len(bins)==10 and [x["index"] for x in bins]==list(range(10))
                        assert score["valid"]==cal["n"]==sum(b["n"] for b in bins)
                        assert score["by_class"]["busy"]["n"]==cal["busy"]==sum(b["busy"] for b in bins)
                        for key in ("expected_busy","brier_numerator"):
                            assert math.isclose(cal[key],math.fsum(b[key] for b in bins),abs_tol=1e-9)
                        if score["valid"]:
                            assert score["rank"]==1+sum(v<score["observed_nats"] for v in losses)
                            assert math.isclose(cal["ece"],sum(abs(b["expected_busy"]-b["busy"]) for b in bins)/cal["n"],abs_tol=1e-12)
                        else:
                            assert all(cal[x] is None for x in ("mean_forecast","brier","ece","event_rate"))
                            assert score["rank"] is None
            for mo,g in k["months"].items():
                p=g["comparisons"]["guarded_vs_unguarded"]
                for label,obj,base in (("withheld_a_loss",p["a"]["withheld"],"additive_nats"),("all_a_loss",p["a"]["all"],"additive_nats"),
                        ("joint_loss",p["joint"],"additive_nats"),("a_hits",p["schedules"]["a"],"additive_observed_hit_gain"),
                        ("exclusive_hits",p["schedules"]["exclusive"],"additive_observed_hit_gain")):
                    low,high=sums[s,c,mo,label];signed=obj[base]
                    for key,val in (("lower",math.fsum(low)),("upper",math.fsum(high))):
                        assert math.isclose(obj.get(key,obj.get(key+"_nats")),signed+val,rel_tol=1e-12,abs_tol=1e-8),(s,c,mo,label,key)
            for name,z in k["all"]["comparisons"].items():
                for level in ("months","years"):
                    for target,rec in z["a"].items():
                        for field in ("additive_nats","lower_nats","upper_nats"):
                            assert math.isclose(rec[field],math.fsum(x["comparisons"][name]["a"][target][field] for x in k[level].values()),rel_tol=1e-12,abs_tol=1e-8)
                    for design,rec in z["schedules"].items():
                        for field in ("lower","upper","additive_observed_hit_gain"):
                            assert rec[field]==sum(x["comparisons"][name]["schedules"][design][field] for x in k[level].values())


def memberships(d,r):
    arms=r["arms"];plans={};counts=Counter()
    with gzip.open(d/"schedule.csv.gz","rt",newline="") as f:
        for z in csv.DictReader(f):
            key=(z["scenario"],z["clock"],z["timestamp"],z["design"]);slot=plans.setdefault(key,{})
            assert z["arm"] not in slot;slot[z["arm"]]=z["direction"]
            k=(z["scenario"],z["clock"],z["month"],z["design"],z["arm"]);counts[k]+=1;assert int(z["rank"])==counts[k]
    fields=("scenario","clock","month","timestamp","design","any_disagreement",*arms)
    with gzip.open(d/"panels.csv.gz","rt",newline="") as original,(d/"shift_choices.csv.gz").open("wb") as dest:
        with gzip.GzipFile(filename="",mtime=0,mode="wb",fileobj=dest) as compressed,io.TextIOWrapper(compressed,encoding="utf-8",newline="") as out:
            w=csv.DictWriter(out,fields,lineterminator="\n");w.writeheader()
            for x in csv.DictReader(original):
                if x["phase"]!="scored":continue
                for design in r["designs"]:
                    key=(x["scenario"],x["clock"],x["timestamp"],design);slot=plans.pop(key,{})
                    values={a:slot.get(a,"unassigned") for a in arms}
                    w.writerow({**{k:x[k] for k in fields[:4]},"design":design,"any_disagreement":int(len(set(values.values()))>1),**values})
    assert not plans and sum(counts.values())==r["schedule.csv.gz"]["rows"]
    for (s,c,m,_,_),v in counts.items():assert v==r["scenarios"][s]["clocks"][c]["months"][m]["budget"]


def resources(d,r):
    prices=read(d,"standalone_costs.json")["scenarios"];work=read(d,"work.json")["scenarios"];schedule=read(d,"schedule_costs.json")["scenarios"]
    out=[];ranking=[]
    for s,sc in r["scenarios"].items():
        for c,cl in sc["clocks"].items():
            g=cl["all"];n=g["intended"];native=work[s]["clocks"][c]["after_terminal"]
            for a in r["arms"]:
                p=prices[s]["clocks"][c][a];head=native["arms"].get(a,{}) if a!="base" else {}
                cal=native["calendars"][a if a in ("pooled","month","rolling") else "base"]
                z=dict(site=r["site"],scenario=s,clock=c,arm=a,issued_hours=n,
                    separate_numeric_peak_upper_bytes=p["calendar_peak_numeric_bytes"]+p["head_peak_numeric_bytes"])
                z.update(scalars(p));z.update({"median_"+k+"_ns":v for k,v in p["median_ns"].items()});z.update({"traced_"+k:v for k,v in p["trace"].items()})
                z.update({"head_"+k:v for k,v in scalars(head).items()})
                for phase in ("cut_work","warm","scored"):z.update({phase+"_"+k:v for k,v in head.get(phase,{}).items()})
                z.update({"direct_calendar_"+k:v for k,v in cal["work"].items()})
                z.update({"aux_joint_calendar_"+k:v for k,v in cal["auxiliary"]["work"].items()});out.append(z)
                for plan in r["designs"]:
                    v=schedule[s][c][a+"/"+plan];shared=schedule[s][c]["tie_keys"]
                    ranking.append(dict(site=r["site"],scenario=s,clock=c,arm=a,design=plan,ranking_median_ns=v["median_ns"],shared_hash_median_ns=shared["median_ns"],
                        ranking_us_per_hour=v["median_ns"]/(n*1000),ranking_plus_hash_us_per_hour=(v["median_ns"]+shared["median_ns"])/(n*1000),
                        peak_above_entry_bytes=v["peak_above_entry"],temporary_peak_bytes=v["temporary_bytes"]))
    csvfile(d,"costs",out);csvfile(d,"schedule_costs",ranking)
    return {(v["scenario"],v["clock"],v["arm"]):v for v in out}


def fmt(x,places=2,sign=False):
    if x is None:return "—"
    return f"{x:+,.{places}f}" if sign else f"{x:,.{places}f}"


def span(low,high,places=0):
    return f"[{fmt(low,places)}, {fmt(high,places)}]"


def tab(labels,rows):
    return "\n".join(["| "+" | ".join(labels)+" |","| "+" | ".join("---" for _ in labels)+" |",
                      *("| "+" | ".join(map(str,v))+" |" for v in rows)])






def custody(d,source,full):
    rows=[]
    for root,scope,names in ((source,"site source custody",[v.name for v in sorted(source.iterdir()) if v.is_file()]),
            (d,"original issue and release audit",("bases.csv.gz","panels.csv.gz","issues.jsonl.gz","commitments.jsonl.gz","calendar_counts.jsonl.gz","shadows.csv.gz","split_service.csv.gz","bank_weights.csv.gz","commission.json","domain.json","boundary.json","execution_receipt.json","work.json","timing.json")),
            (d,"offline evaluation",("results.json","schedule.csv.gz","bounds_witness.csv.gz","schedule_ties.csv.gz","schedule_costs.json")),
            (d,"standalone resource measurement",("standalone_costs.json",) if full else ())):
        for name in names:
            p=root/name
            if p.is_file():rows.append(dict(site=source.name,scope=scope,file=name,stored_bytes=p.stat().st_size))
    source_receipt=source/"source_receipt.json"
    if source_receipt.exists():
        sr=json.loads(source_receipt.read_bytes())
        if sr.get("retrieval_this_round") is False and "gzip_bytes" in sr:
            rows.append(dict(site=source.name,scope="inherited source archive",file=sr["archive"],stored_bytes=sr["gzip_bytes"]))
    csvfile(d,"data_costs",rows)
    return rows


def info(r):
    if r["site"]=="fremont":
        return "Fremont Bridge","2015–16","Fresh Fremont field comparison","passages at the named bridge counter","City metadata assigns the sidewalk names inconsistently. The loop measures passages without resolving travel direction."
    if r["site"]=="thomas":
        return "Thomas Street Overpass","2024–25","Prespecified Thomas transfer","directly recorded pedestrian passages","This site reuses the pinned round-seventeen source edition on a previously studied period."
    raise ValueError("unregistered site")


def primary(g):
    return g["comparisons"]["guarded_vs_unguarded"]


def calibrated(arm):
    return arm["calibration"]["withheld"]


def report(d,r,price,files):
    clocks=r["scenarios"]["permanent"]["clocks"]
    site,years,role,measure,context=info(r);field_a,field_b=r["field_ids"]
    g=clocks["delayed"]["all"];contrast=primary(g);w=contrast["a"]["withheld"]
    ga,ua=(g["arms"][a]["a"]["withheld"] for a in ("guarded","unguarded"))
    busy,quiet=(w["by_class"][k] for k in ("busy","quiet"))
    if w["valid"]:
        a=w["observed_nats"];desc=("Guarding reduced loss." if a>0 else "The unguarded rule had lower loss." if a<0 else "The two rules had equal measured loss.")
        opening=(f"**{role}, two-block feedback.** On {w['valid']:,} valid withheld readings the guarded tree accumulated {fmt(ga['observed_nats'],3)} nats and the unguarded tree {fmt(ua['observed_nats'],3)}. "
          f"**Unguarded minus guarded loss was {fmt(a,3,True)} nats**, or {fmt(w['nats_per_valid'],6,True)} per reading. {desc} "
          f"The {busy['n']:,} busy targets contributed {fmt(busy['nats'],3,True)} nats and the {quiet['n']:,} quiet targets contributed {fmt(quiet['nats'],3,True)}.")
    else:
        opening=(f"**Measured result unavailable for {role.lower()} with two-block feedback.** Of {w['intended']:,} prescribed audit hours, no A readings were usable. Both classes have zero observations. Measured gain, individual raw loss totals and rates are unavailable.")
    lines=[f"# {site} forecast results, {years}","",opening,"",f"The guarded tree (G) requires an additional log(10) gain against a refitted unsplit parent before accepting a split. The unguarded tree (U) applies the same whole-proposal threshold. Channel A is `{field_a}` and channel B is `{field_b}` (City resource `{r['resource_id']}`). An A target is busy at 25 or more {measure} per hour. "
       f"{context} B was unavailable to every learner in the scored period. A was withheld on dates selected by a site-specific hash and otherwise released on its clock. Two-block feedback exposes eligible readings two monthly issues later. Prompt feedback exposes them at the next issue. The two clocks share the same targets. "
       "[Registered scoring rule](../OUTCOMES_PROTOCOL.md) · [Pre-score source census](../source/CENSUS.md)","",
       "## Withheld loss against the bank, root and calendar controls","",
       "All gains below are comparator loss minus guarded loss. Positive nats favor the guarded policy. Ranks use full-precision original probabilities and the same valid A readings for every arm within a site and clock. The fixed bank reweights its original stumps, the root can refit a single offset, and the immediate tree applies changes without a confirmation delay.",""]
    rows=[]
    for c,cl in clocks.items():
        z=cl["all"]
        for a in r["arms"]:
            arm=z["arms"][a];v=arm["a"]["withheld"]
            if a=="guarded":continue
            paired=z["comparisons"]["guarded_vs_"+a]["a"]["withheld"]
            rows.append([c,a,v["rank"] if v["rank"] is not None else "—",fmt(v["observed_nats"],3),fmt(paired["observed_nats"],3,True),
                         fmt(paired["by_class"]["busy"]["nats"],3,True),fmt(paired["by_class"]["quiet"]["nats"],3,True),span(paired["lower_nats"],paired["upper_nats"],2)])
        guarded=z["arms"]["guarded"]["a"]["withheld"]
        rows.append([c,"guarded",guarded["rank"] if guarded["rank"] is not None else "—",fmt(guarded["observed_nats"],3),"—","—","—","—"])
    rows.sort(key=lambda row:(list(clocks).index(row[0]),row[2] if isinstance(row[2],int) else 99,r["arms"].index(row[1])))
    lines.extend([tab(["Feedback","Policy","Rank","Withheld raw loss","Gain vs guarded¹","Busy contribution","Quiet contribution","Full audit gain range"],rows),"",
        "¹ Each gain equals this comparator’s loss minus guarded loss. The full range includes naturally missing A targets on audit dates and fixes the shared A outcome when comparing two forecasts. "
        "[All ranks and absolute scores](a_scores.csv) · [All 36 pairwise contrasts, including both classes](a_gains.csv)",""])
    for c,cl in clocks.items():
        z=cl["all"];v=primary(z)["a"]["withheld"];b=z["comparisons"]["guarded_vs_bank"]["a"]["withheld"];t=z["comparisons"]["guarded_vs_root"]["a"]["withheld"]
        eligible=[a for a in r["arms"] if z["arms"][a]["a"]["withheld"]["rank"]==1];best=", ".join(eligible) if eligible else "unavailable"
        lines.extend([f"**{c.capitalize()} release.** The lowest measured loss belonged to {best}. The guarded gain was {fmt(b['observed_nats'],3,True)} nats versus the bank and {fmt(t['observed_nats'],3,True)} versus the refittable root. "
             f"The guarded gain versus unguarded was {fmt(v['observed_nats'],3,True)} nats on withheld targets and {fmt(primary(z)['a']['all']['observed_nats'],3,True)} nats on all valid A readings.",""])
    change=contrast["changed_a"]
    if w["valid"]:
        main_result=("The two delayed rules issued identical A probabilities throughout." if change==0 else
            f"Their A probabilities differed in {change:,} of {g['intended']:,} delayed hours.")
        lines.extend([main_result+" The delayed calendar control with the lowest withheld loss was "+
            min(("base","pooled","month","rolling"),key=lambda a:g["arms"][a]["a"]["withheld"]["observed_nats"])+
            ". The base uses the quarter, month uses the calendar month, pooled combines releases, and rolling uses the four most recent eligible releases.",""])
    lines.extend(["## Coverage and timing of gains",""])
    rows=[]
    for key,z in (("Full",g),*clocks["delayed"]["years"].items()):
        av=z["availability"]["by_direction"];aa,bb=av[field_a],av[field_b];p=primary(z)["a"]["withheld"]
        d2=primary(clocks["prompt"]["all"] if key=="Full" else clocks["prompt"]["years"][key])["a"]["withheld"]
        rows.append([key,z["intended"],aa["naturally_known"],bb["naturally_known"],z["complete"],aa["recorded_zero"],p["intended"],p["valid"],p["by_class"]["busy"]["n"],
                     p["by_class"]["quiet"]["n"],fmt(p["observed_nats"],3,True),fmt(d2["observed_nats"],3,True)])
    lines.extend([tab(["Period","Hours","A valid","B valid","Pairs valid","A recorded zeros","Audit hours","Audit valid","Audit busy","Audit quiet","Delayed gain","Prompt gain"],rows),"",
       "A recorded zero is quiet. Invalid or absent counts are missing for assessment. A known source value withheld from the learner is still available for assessment. [Source reasons and released counts](availability.csv) · [Monthly state frequencies, missingness and budgets](coverage.csv)",""])
    for c,cl in clocks.items():
        pos=[];neg=[];null=[];ties=[]
        for m,z in cl["months"].items():
            n=primary(z)["a"]["withheld"]["observed_nats"]
            if n is None:null.append(m)
            elif n==0:ties.append(m)
            else:(pos if n>0 else neg).append(f"{m} ({fmt(n,2,True)})")
        lines.extend([f"**{c.capitalize()} monthly gains.** {len(pos)} positive, {len(neg)} negative, {len(ties)} tied, {len(null)} unavailable. "
            f"Positive months were {', '.join(pos) or 'absent'}. Negative months were {', '.join(neg) or 'absent'}. Months without usable audit readings were {', '.join(null) or 'absent'}. [Monthly raw losses and class-resolved comparisons](a_gains.csv)",""])
    lines.extend(["## Calibration on withheld readings","",
      "A calibrated forecast of 0.30 should be busy about 30% of the time among comparable issued hours. The signed calibration error is mean forecast minus observed frequency. The Brier score averages squared errors. "
      "Expected calibration error (ECE) averages absolute within-bin discrepancies using their observed sample sizes. These descriptive statistics retain dependence among hours and calendar days.",""])
    rows=[]
    for c,cl in clocks.items():
        for a in r["arms"]:
            z=calibrated(cl["all"]["arms"][a])
            rows.append([c,a,z["n"],z["busy"],fmt(z["expected_busy"],2),fmt(z["mean_forecast"],4),fmt(z["event_rate"],4),fmt(z["signed_calibration_error"],4,True),fmt(z["brier"],5),fmt(z["ece"],5)])
    lines.extend([tab(["Clock","Policy","Valid","Busy","Expected busy","Mean p","Observed rate","Signed error","Brier","ECE"],rows),""])
    cal=calibrated(g["arms"]["guarded"])
    if cal["n"]:
        drift=cal["expected_busy"]-cal["busy"]
        lines.extend([f"The delayed guard predicted {cal['expected_busy']:,.1f} busy readings against {cal['busy']:,} observed. Its mean probability was {abs(cal['signed_calibration_error'])*100:.2f} percentage points "+("above" if drift>=0 else "below")+" the observed frequency.",""])
    rows=[]
    for v in cal["bins"]:
        rows.append([f"[{v['lower']:.1f}, {v['upper']:.1f}"+("]" if v["index"]==9 else ")"),v["n"],v["busy"],fmt(v["mean_forecast"],4),
                    fmt(v["event_rate"],4),fmt(v["signed_calibration_error"],4,True),fmt(v["ece_contribution"],5)])
    lines.extend([tab(["Guarded delayed bin","Readings","Busy","Mean p","Observed rate","Signed error","ECE contribution"],rows),"",
       "The ten probability bands were fixed before acquisition. Empty intervals have zero weight and no empirical rate. [Calibration by clock, policy, month and classifiable sample](calibration.csv) · [All fixed reliability bins](calibration_bins.csv)","",
       "## Observation schedules and shared-hour bounds",""])
    rows=[]
    for c,cl in clocks.items():
        for period,z in (("Full",cl["all"]),*cl["years"].items()):
            rec=primary(z)
            for design,v in rec["schedules"].items():
                aa=z["arms"]["guarded"]["schedules"][design]["all"];bb=z["arms"]["unguarded"]["schedules"][design]["all"]
                rows.append([c,period,design,z["budget"],fmt(aa["observed_hits"],0),aa["valid_shifts"],fmt(bb["observed_hits"],0),bb["valid_shifts"],v["shared_slot"],v["opposite_on_shared"],
                          v["first_only_hours"],fmt(v["observed_hit_gain"],0,True),span(v["lower"],v["upper"])])
    lines.extend([tab(["Clock","Period","Schedule","Quota","G hits","G valid shifts","U hits","U valid shifts","Same slot","Opposite field on shared hour","Hours unique to each","Observed Δ hits","Full Δ interval"],rows),"",
        f"The A-only plan ranks the native probability for `{field_a}`. The exclusive plan earns a hit only when its chosen field alone was busy. Each monthly plan assigns floor(H/10) distinct hours. Equal choices cancel in every compatible completion. "
        "Each policy’s individual hit bounds and both policies’ changes by physical hour and field remain available. These retrospective shifts measure potential observation coverage. The replay did not dispatch observers. "
        "[Original assignments](schedule.csv.gz) · [All hourly choices](shift_choices.csv.gz) · [Pairwise matched-shift bounds](shift_gains.csv) · [Field-specific coverage](directional_shift_gains.csv) · [Primary completion witnesses](bounds_witness.csv.gz)",""])
    rows=[]
    for c,cl in clocks.items():
        z=cl["all"];a=primary(z);v=a["joint"];ga=z["arms"]["guarded"];ua=z["arms"]["unguarded"]
        rows.append([c,v["complete"],fmt(ga["joint"]["observed_nats"],2),fmt(ua["joint"]["observed_nats"],2),fmt(v["observed_nats"],3,True),span(v["lower_nats"],v["upper_nats"],3),
                     fmt(a["a"]["all"]["observed_nats"],3,True),span(a["a"]["all"]["lower_nats"],a["a"]["all"]["upper_nats"],3)])
    lines.extend([tab(["Clock","Complete pairs","G joint loss","U joint loss","Joint gain","Full joint gain range","All-valid A gain","Full A gain range"],rows),"",
        "Raw four-state scores use common complete assessments. State-specific paired gains preserve the shared B conditional on A, while different missingness masks can give the two observed subtotals different denominators. [Raw joint scores](joint_scores.csv) · [Pairwise joint scores and bounds](joint_gains.csv)","",
        "## Operational and data costs",""])
    if price is not None:
        rows=[]
        for a in r["arms"]:
            zz=[price["permanent",c,a] for c in ("delayed","prompt")];z=zz[0]
            rows.append([a,fmt(z["median_cut_issue_ns"]/1e6,2),*(fmt(v["median_scored_issue_us_per_hour"],3) for v in zz),*(fmt(v["median_scored_release_us_per_hour"],3) for v in zz),
                    fmt(z["separate_numeric_peak_upper_bytes"]/1048576,3),fmt(z["traced_total_traced_bytes"]/1048576,3),fmt(z.get("scored_ranked_candidates",0),0)])
        lines.extend([tab(["Arm","D first scored issue ms","D issue µs/hour","P issue µs/hour","D release µs/hour","P release µs/hour","D numeric peak upper MiB","D Python-visible peak MiB","D ranked candidates"],rows),"",
          "Each standalone replay includes the policy’s own direct and auxiliary calendars. Three timing rotations reproduced the original issued forecasts. Release time includes the terminal drain. The sum of separate head and calendar peaks is an upper bound. "
          "A separate traced pass records Python-visible allocations including benchmark overhead. Timings exclude reading the tape and verifying hashes. Bank expert work and additional parent forecasts for deployment or audit have different computational scopes. "
          "[All native timing, counters and state](costs.csv) · [Real schedule ranking and common field-key prices](schedule_costs.csv) · [Independent standalone cost receipt](standalone_costs.json)",""])
        resources_rows=[]
        for c in ("delayed","prompt"):
            for a in ("guarded","unguarded","bank","root"):
                v=price["permanent",c,a]
                resources_rows.append([c,a,fmt(v.get("scored_rankings",0),0),fmt(v.get("scored_candidate_score_rows",0),0),
                                       fmt(v.get("scored_operating_parent_new_forecast_rows",0),0),fmt(v.get("scored_audit_parent_new_forecast_rows",0),0),
                                       fmt(v.get("scored_bank_expert_rows_issued",0),0),fmt(v.get("head_peak_group_workspace_bytes",0)/1048576,3)])
        with (d/"schedule_costs.csv").open() as src:
            schedule_rows=[v for v in csv.DictReader(src) if v["arm"]=="guarded" and v["clock"]=="delayed"]
        for v in schedule_rows:
            design="A-only" if v["design"]=="a" else "exclusive"
            lines.extend([f"Constructing the delayed guarded {design} schedule took {fmt(float(v['ranking_us_per_hour']),3)} µs per issued hour for ranking alone, or {fmt(float(v['ranking_plus_hash_us_per_hour']),3)} µs including generation of the common field keys.",""])
        lines.extend([tab(["Clock","Policy","Searches","Candidate-case score evaluations","New operating parent forecasts","New audit parent forecasts","Bank expert rows issued","Peak group workspace MiB"],resources_rows),""])
    size=sum(x["stored_bytes"] for x in files if x["scope"]=="site source custody");archive=sum(x["stored_bytes"] for x in files if x["scope"]=="original issue and release audit")
    lines.extend([f"The listed source-custody files occupy {size:,} bytes, and the listed original forecast, release and audit files occupy {archive:,} bytes on disk. These retrospective storage scopes are separate from peak deployed model memory. [Data and audit storage by file](data_costs.csv)",""])
    inherited=sum(v["stored_bytes"] for v in files if v["scope"]=="inherited source archive")
    if inherited:
        lines.extend([f"Thomas reused a {inherited:,}-byte compressed raw source from round seventeen. This archive is stored once and listed separately from new site files.",""])
    if (d/"review_service.csv").is_file():
        lines.extend(["[Review decisions and subsequent service](review_service.csv) · [Installed structures by month](state_runs.csv) · [Unsplit-parent comparisons](split_parent.csv)",""])
    if (d/"MECHANISM.md").is_file():lines.extend(["[Original structural decisions and service](MECHANISM.md)",""])
    switch_index=d.parent/"SWITCHES.md"
    if switch_index.exists():
        lines.extend(["## Where the difference arose","",
                      "Each order changes one original decision at a time and runs both paths forward under the same subsequent rule. The first three issues start in the month the decision can serve. Each row sums to the full gain for this site and clock.",""])
        rows=[]
        for c in clocks:
            summary=read(d/"switches"/c,"summary.json")
            for order,z in summary["orders"].items():
                effect=z["metrics"]["held"];case=primary(clocks[c]["all"])["a"]["withheld"]
                for name,original in (("held",case["additive_nats"]),("held_zero",case["by_class"]["quiet"]["additive_nats"]),("held_one",case["by_class"]["busy"]["additive_nats"])):
                    assert math.isclose(z["metrics"][name]["sum"],original,abs_tol=1e-8)
                rows.append([c,order.split("_")[0],z["changed_switches"],z["switch_count"],fmt(effect["first3"],3,True),
                             fmt(effect["later"],3,True),fmt(effect["sum"],3,True)])
        lines.extend([tab(["Clock","Prefix rule","Changed decisions","Issues","First three gain","Later gain","Full gain"],rows),"",
                      "[Decision-by-decision attribution and replay costs](../SWITCHES.md) · [Delayed decisions](switches/delayed/switches.csv) · [Prompt decisions](switches/prompt/switches.csv)",""])
    if (d/"native_reproduction.json").is_file() and (d/"attribution_reproduction.json").is_file():
        nreplay=read(d,"native_reproduction.json");areplay=read(d,"attribution_reproduction.json")
        assert nreplay["verified"] and areplay["verified"]
        n=sum(len(v["sha256"]) for v in nreplay["parts"]);a=sum(len(v["sha256"]) for v in areplay["parts"])
        lines.extend([f"A clean replay reproduced {n} deterministic forecast, schedule and score artifacts and {a} structural or switch artifacts byte-for-byte. [Native verification](native_reproduction.json) · [Service and attribution verification](attribution_reproduction.json)",""])
    lines.extend(["Rebuild this site’s tables from the repository root after the original numerical and pricing receipts are present.","","```sh",
        f"python3 -B research/growth_coordination_20261120/round_23/evaluation/make_report.py --site {r['site']}","```","",
        "[Label-free original forecasts](panels.csv.gz) · [Native execution receipt](execution_receipt.json) · [Machine-readable scores](results.json)"])
    (d/("RESULTS.md" if price is not None else "OUTCOME_READOUT.md")).write_text("\n".join(lines)+"\n")


def main(d,source,site,partial):
    r=read(d,"results.json")
    if r["site"]!=site:raise ValueError("wrong requested field site")
    check(d,r);export(d,r);memberships(d,r);files=custody(d,source,not partial)
    report(d,r,None if partial else resources(d,r),files)


def field_index(directory):
    lines=["# Outcomes at the two field counters","",
           "Positive gains mean that adding the refitted-parent test reduced forecast loss. The prespecified field primary is the change in withheld-channel loss at Fremont with two-month feedback. Thomas uses a previously measured cohort as a transfer check. Each site's scores, ranks, calibration and prices use its own issued forecasts and source labels.",""]
    for site in ("fremont","thomas"):
        r=read(directory/site,"results.json");title,years,role,_,_=info(r)
        clocks=r["scenarios"]["permanent"]["clocks"]
        delayed=clocks["delayed"]["all"];prompt=clocks["prompt"]["all"];val=primary(delayed)["a"]["withheld"]
        dp=primary(prompt)["a"]["withheld"]
        best=", ".join(a for a,v in delayed["arms"].items() if v["a"]["withheld"]["rank"]==1) or "unavailable"
        lines.extend([f"## {role} ({years})","",f"{title} provided {val['valid']:,} withheld A measurements. Unguarded minus guarded loss was **{fmt(val['observed_nats'],3,True)} nats** with two-month feedback and {fmt(dp['observed_nats'],3,True)} nats with prompt feedback. The guarded policy ranked {delayed['arms']['guarded']['a']['withheld']['rank']} of {len(r['arms'])} on delayed feedback. The lowest delayed loss belonged to {best}. "
                       +f"[{title} results]({site}/RESULTS.md) · [Measured operating costs]({site}/costs.csv) · [Monthly comparisons]({site}/a_gains.csv)",""])
    lines.extend(["[Registered scoring rules](OUTCOMES_PROTOCOL.md) · [Source census published before scoring](source/CENSUS.md)"])
    if (directory/"SWITCHES.md").is_file():lines.extend(["","[What changed after a split decision](SWITCHES.md)"])
    (directory/"RESULTS.md").write_text("\n".join(lines)+"\n")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);selection=p.add_mutually_exclusive_group(required=True)
    selection.add_argument("--site",choices=("fremont","thomas"));selection.add_argument("--index",action="store_true")
    p.add_argument("--directory",type=Path);p.add_argument("--source-directory",type=Path);p.add_argument("--outcomes-only",action="store_true");args=p.parse_args()
    if args.index:
        field_index(args.directory or HERE)
    else:
        main(args.directory or HERE/args.site,args.source_directory or HERE/"source"/args.site,args.site,args.outcomes_only)
