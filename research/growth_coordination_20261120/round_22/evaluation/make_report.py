"""Rebuild the public northbound evaluation summary and normalized CSV tables from original receipts."""
import argparse
from collections import Counter,defaultdict
from datetime import date,timedelta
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
    yield "all","2018–21",z["all"]
    for level in ("years","months"):
        for m,v in z[level].items():yield level[:-1],m,v


def csvfile(d,name,rows):
    fields=tuple(dict.fromkeys(k for row in rows for k in row))
    with (d/(name+".csv")).open("w",newline="") as f:
        w=csv.DictWriter(f,fields,lineterminator="\n");w.writeheader();w.writerows(rows)


def north_flat(z):
    v=scalars(z)
    for k,data in z["by_class"].items():
        v.update({k+"_"+field:val for field,val in data.items()})
    return v


def export(d,r):
    tables=defaultdict(list)
    def add(name,head,z):tables[name].append({**head,**z})
    def contrast(h,z):
        for target,v in z["north"].items():add("north_gains",{**h,"target":target},north_flat(v))
        add("joint_gains",h,{**scalars(z),**z["joint"]})
        for design,tr in z["schedules"].items():
            key={**h,"design":design};add("shift_gains",key,scalars(tr))
            for k,v in tr["parts"].items():add("schedule_attribution",{**key,"component":k},v)
            for k,v in tr["by_direction"].items():add("directional_shift_gains",{**key,"direction":k},v)
    for s,x in r["scenarios"].items():
        for c,sc in x["clocks"].items():
            for level,m,g in periods(sc):
                h=dict(scenario=s,clock=c,level=level,period=m)
                add("coverage",h,{**scalars(g),**scalars(g["availability"]),**{"state_"+k:v for k,v in g["by_state"].items()}})
                for side,v in g["availability"]["by_direction"].items():
                    add("availability",{**h,"direction":side},{**scalars(v),**{"reason_"+k:n for k,n in v["reason_counts"].items()}})
                for a,z in g["arms"].items():
                    k={**h,"arm":a};add("joint_scores",k,z["joint"])
                    for target,v in z["north"].items():add("north_scores",{**k,"target":target},north_flat(v))
                    for design,plans in z["schedules"].items():
                        for side,v in {"all":plans["all"],**plans["by_direction"]}.items():add("shift_coverage",{**k,"design":design,"direction":side},v)
                for name,z in g["comparisons"].items():
                    a,b=name.split("_vs_");contrast({**h,"candidate":a,"comparator":b},z)
                fx=g["parent_guard_by_fallback"]
                for target,v in fx["north"].items():add("factorial_north_gains",{**h,"target":target},north_flat(v))
                add("factorial_joint_gains",h,fx["joint"])
                for design,v in fx["schedules"].items():add("factorial_shift_gains",{**h,"design":design},v)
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
            for mo,g in k["months"].items():
                p=g["comparisons"]["guarded_vs_unguarded"]
                for label,obj,base in (("withheld_north_loss",p["north"]["withheld"],"additive_nats"),("all_north_loss",p["north"]["all"],"additive_nats"),
                        ("joint_loss",p["joint"],"additive_nats"),("north_hits",p["schedules"]["north"],"additive_observed_hit_gain"),
                        ("exclusive_hits",p["schedules"]["exclusive"],"additive_observed_hit_gain")):
                    low,high=sums[s,c,mo,label];signed=obj[base]
                    for key,val in (("lower",math.fsum(low)),("upper",math.fsum(high))):
                        assert math.isclose(obj.get(key,obj.get(key+"_nats")),signed+val,rel_tol=1e-12,abs_tol=1e-8),(s,c,mo,label,key)
            for name,z in k["all"]["comparisons"].items():
                for level in ("months","years"):
                    for target,rec in z["north"].items():
                        for field in ("additive_nats","lower_nats","upper_nats"):
                            assert math.isclose(rec[field],math.fsum(x["comparisons"][name]["north"][target][field] for x in k[level].values()),rel_tol=1e-12,abs_tol=1e-8)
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
                z=dict(scenario=s,clock=c,arm=a,issued_hours=n,
                    separate_numeric_peak_upper_bytes=p["calendar_peak_numeric_bytes"]+p["head_peak_numeric_bytes"])
                z.update(scalars(p));z.update({"median_"+k+"_ns":v for k,v in p["median_ns"].items()});z.update({"traced_"+k:v for k,v in p["trace"].items()})
                z.update({"head_"+k:v for k,v in scalars(head).items()})
                for phase in ("cut_work","warm","scored"):z.update({phase+"_"+k:v for k,v in head.get(phase,{}).items()})
                z.update({"direct_calendar_"+k:v for k,v in cal["work"].items()})
                z.update({"aux_joint_calendar_"+k:v for k,v in cal["auxiliary"]["work"].items()});out.append(z)
                for plan in r["designs"]:
                    v=schedule[s][c][a+"/"+plan];shared=schedule[s][c]["tie_keys"]
                    ranking.append(dict(scenario=s,clock=c,arm=a,design=plan,ranking_median_ns=v["median_ns"],shared_hash_median_ns=shared["median_ns"],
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




def primary(g):
    return g["comparisons"]["guarded_vs_unguarded"]


def verdict(v):
    if v is None:return "The source supplied no valid withheld readings."
    if v>0:return "Requiring the split to beat its fitted parent reduced held-out loss."
    if v<0:return "The unguarded split rule had lower held-out loss."
    return "Both rules accumulated equal held-out loss."


def report(d,r,cost):
    clocks=r["scenarios"]["permanent"]["clocks"];g=clocks["delayed"]["all"];v=primary(g)["north"]["withheld"]
    busy,quiet=(v["by_class"][k] for k in ("busy","quiet"))
    first=date(2017,1,1);days=(date(2021,1,1)-first).days
    hidden_days=sum(hashlib.sha256(("R22-north-audit|"+(first+timedelta(days=i)).isoformat()).encode()).digest()[0]<64 for i in range(days))
    lines=["# Chief Sealth Trail northbound forecasts, 2017–20","",
        f"**Two-month feedback, primary result.** Unguarded loss minus guarded loss was **{fmt(v['observed_nats'],3,True)} nats** on "
        f"{v['valid']:,} prespecified withheld northbound readings ({fmt(v['nats_per_valid'],6,True)} nats per valid reading). {verdict(v['observed_nats'])} "
        f"The {busy['n']:,} busy targets contributed {fmt(busy['nats'],3,True)} nats; the {quiet['n']:,} quiet targets contributed {fmt(quiet['nats'],3,True)}. "
        f"The sharp gain over all {v['intended']:,} audit-date hours, including {v['missing']:,} with unknown north readings, was {span(v['lower_nats'],v['upper_nats'],3)} nats.",
        "", "A busy target required at least 25 directly recorded northbound pedestrian passages in an hour. A calendar-day hash withheld northbound readings from every learner on the same dates. "
        "No scored southbound readings reached a learner. The two clocks use identical targets and different release histories. All signed forecast gains use comparator loss minus candidate loss; positive favors the candidate. "
        "[Registered score and assignments](OUTCOMES_PROTOCOL.md) · [Counter coverage and validation](source/README.md)","",
        "## What changed when a split had to beat its parent","",
        "Both primary policies search the same candidate set and can serve the same historically fitted unsplit parent. A split review closes on the whole split versus incumbent at ±ln(20), or after four authoritative releases. "
        "When the split clears the upper boundary, the guarded arm also requires ln(10) of fresh gain over the fitted parent. If the split is declined, either primary rule can serve the original parent refit when its own gain over the incumbent reaches ln(20). "
        "A structural rejection can thus change the forecasts through a refit.",""]
    if not v["valid"]:
        lines[2]=(f"**Primary result unavailable.** The archive supplied no valid northbound reading among {v['intended']:,} prescribed audit hours. "
            f"The audit mask covered {hidden_days} local dates. There were zero observed busy targets and zero observed quiet targets. The class contributions, total measured gain and nats per reading are undefined. "
            f"The sharp unguarded-minus-guarded gain over every completion of these hours is **{span(v['lower_nats'],v['upper_nats'],3)} nats**. "
            +("The two issued paths therefore have equal loss under every compatible completion. " if v["lower_nats"]==v["upper_nats"]==0 else "The interval describes the compatible outcomes for these original forecasts. ")
            +"[Registered estimand and missingness rule](OUTCOMES_PROTOCOL.md)")
        north=g["availability"]["by_direction"]["northbound"];south=g["availability"]["by_direction"]["southbound"]
        lines.insert(5,"")
        lines.insert(6,f"Across all {g['intended']:,} target hours the archive supplied {north['naturally_known']:,} usable north readings and {south['naturally_known']:,} usable south readings. "
             f"North source reasons were "+", ".join(f"{k} ({n:,})" for k,n in north["reason_counts"].items())+". "
             "A table dash denotes an unavailable measurement. A zero-width interval can still be established by comparing the issued probabilities or assignments on the same physical states. [Source custody and coverage](source/README.md)")
        lines.insert(7,"")
    rows=[]
    for c,sc in clocks.items():
        z=sc["all"]
        for a,b in (("guarded","unguarded"),("guarded_no_fallback","unguarded_no_fallback"),("guarded","guarded_no_fallback"),("unguarded","unguarded_no_fallback"),("guarded","previous"),("guarded","root"),("guarded","bank")):
            rec=z["comparisons"][a+"_vs_"+b];w=rec["north"]["withheld"];n=rec["schedules"]["north"];ex=rec["schedules"]["exclusive"]
            rows.append([c,a,b,fmt(w["observed_nats"],3,True),fmt(w["by_class"]["busy"]["nats"],3,True),fmt(w["by_class"]["quiet"]["nats"],3,True),
                 fmt(rec["north"]["all"]["observed_nats"],2,True),fmt(n["observed_hit_gain"],0,True),fmt(ex["observed_hit_gain"],0,True)])
        rec=z["parent_guard_by_fallback"];w=rec["north"]["withheld"]
        rows.append([c,"guard × fallback","interaction",fmt(w["observed_nats"],3,True),fmt(w["by_class"]["busy"]["nats"],3,True),fmt(w["by_class"]["quiet"]["nats"],3,True),
            fmt(rec["north"]["all"]["observed_nats"],2,True),fmt(rec["schedules"]["north"]["observed_hit_gain"],0,True),fmt(rec["schedules"]["exclusive"]["observed_hit_gain"],0,True)])
    lines.extend([tab(["Clock","Candidate","Comparator","Withheld gain, nats","Busy contribution","Quiet contribution","All-valid north gain","North Δ hits","Exclusive Δ hits"],rows),"",
        "The interaction is the guard’s gain when fallback is enabled minus its gain when fallback is disabled. Its bounds use one shared outcome for all four paths at each hour. A whole-deployment contrast includes later differences in search history. "
        "[All 105 pairwise north gains by class](north_gains.csv) · [Factorial forecast gains and bounds](factorial_north_gains.csv) · [Factorial shift effects](factorial_shift_gains.csv)","",
        "## Source coverage and yearly results",""])
    rows=[]
    for y,gr in clocks["delayed"]["years"].items():
        av=gr["availability"]["by_direction"];n=av["northbound"];s=av["southbound"];w=primary(gr)["north"]["withheld"]
        wp=primary(clocks["prompt"]["years"][y])["north"]["withheld"]
        rows.append([y,gr["intended"],n["naturally_known"],s["naturally_known"],gr["complete"],n["recorded_zero"],w["intended"],w["valid"],w["by_class"]["busy"]["n"],
                     w["by_class"]["quiet"]["n"],fmt(w["observed_nats"],3,True),fmt(wp["observed_nats"],3,True)])
    lines.extend([tab(["Year","Hours","North known","South known","Both known","North zeros","Audit hours","Valid audit","Audit busy","Audit quiet","Delayed gain","Prompt gain"],rows),"",
        "A recorded zero remains a quiet reading. A naturally missing count has neither class. South contributes to joint assessment even though it was administratively hidden from each learner. "
        "[Availability by source reason, north/south and month](availability.csv) · [Monthly source states and budgets](coverage.csv)",""])
    for c,sc in clocks.items():
        pos=[];neg=[];tie=[];absent=[]
        for month,gr in sc["months"].items():
            w=primary(gr)["north"]["withheld"]["observed_nats"]
            if w is None:absent.append(month)
            elif w==0:tie.append(month)
            else:(pos if w>0 else neg).append(f"{month} ({fmt(w,2,True)})")
        lines.extend([f"**{c.capitalize()} months.** {len(pos)} positive, {len(neg)} negative, {len(tie)} tied, {len(absent)} unavailable. "
                      f"Positive months: {', '.join(pos) if pos else 'none'}. Negative months: {', '.join(neg) if neg else 'none'}. "
                      f"Unavailable: {', '.join(absent) if absent else 'none'}. [All monthly gains and both classes](north_gains.csv)",""])
    lines.extend(["## Fifteen policies on the same original targets","","Lower loss is better. North-only shifts earn a hit whenever north is busy. Exclusive shifts require exactly one direction to be busy and the observer assigned to that direction. "
                  "The hit columns use known north outcomes and complete pairs, respectively. The full ranges in the CSV retain further information from partial readings.",""])
    rows=[]
    for a in r["arms"]:
        d0=clocks["delayed"]["all"]["arms"][a];p0=clocks["prompt"]["all"]["arms"][a]
        rows.append([a,fmt(d0["north"]["withheld"]["observed_nats"]),fmt(p0["north"]["withheld"]["observed_nats"]),
                   fmt(d0["north"]["all"]["observed_nats"]),fmt(p0["north"]["all"]["observed_nats"]),fmt(d0["joint"]["observed_nats"]),fmt(p0["joint"]["observed_nats"]),
                   fmt(d0["schedules"]["north"]["all"]["observed_hits"],0),fmt(p0["schedules"]["north"]["all"]["observed_hits"],0),
                   fmt(d0["schedules"]["exclusive"]["all"]["observed_hits"],0),fmt(p0["schedules"]["exclusive"]["all"]["observed_hits"],0)])
    if v["valid"]==0 and not any(cl["all"]["arms"]["guarded"]["north"]["all"]["valid"] for cl in clocks.values()):
        all_bounds=[]
        for a in r["arms"]:
            dd,pp=(clocks[c]["all"]["arms"][a] for c in ("delayed","prompt"))
            def score_range(entry):return span(entry["lower_nats"],entry["upper_nats"],1)
            def hits_range(entry):return span(entry["identified_hits"],entry["possible_hits"])
            all_bounds.append([a,score_range(dd["north"]["withheld"]),score_range(pp["north"]["withheld"]),score_range(dd["north"]["all"]),
                score_range(dd["joint"]),hits_range(dd["schedules"]["north"]["all"]),hits_range(dd["schedules"]["exclusive"]["all"])])
        lines.extend([tab(["Policy","D raw audit loss range","P raw audit loss range","D all-north loss range","D joint loss range","D raw north hits","D raw exclusive hits"],all_bounds),"",
            "All measured raw scores and coverage rates in this table are unavailable. These columns give each policy’s individually attainable extremes, in nats or hits as labeled. A difference of individual endpoints generally fails to give the paired bound.",""])
    else:
        lines.extend([tab(["Policy","Audit loss D","Audit loss P","All north loss D","All north loss P","Joint loss D","Joint loss P","North hits D","North hits P","Exclusive hits D","Exclusive hits P"],rows),""])
    lines.extend(["D is two-block delayed feedback and P is one-block prompt feedback. The fixed stump bank, immediate grower, warm controls, single root and updating quarter, pooled, month and rolling calendars all face the same withheld dates. "
        "[Full scores, rates, classes and bounds](north_scores.csv) · [Joint scores](joint_scores.csv) · [Every plan’s hit exposure and identification bounds](shift_coverage.csv)",""])
    for c,sc in clocks.items():
        z=sc["all"];known=[(a,h["north"]["withheld"]["observed_nats"]) for a,h in z["arms"].items() if h["north"]["withheld"]["observed_nats"] is not None]
        if known:
            best=min(v for a,v in known);names=[a for a,v in known if v==best]
            lines.extend([f"**{c.capitalize()} benchmark.** The lowest withheld loss was {fmt(best)} nats ({', '.join(names)}). "
                f"Guarded versus the stump bank yielded {fmt(z['comparisons']['guarded_vs_bank']['north']['withheld']['observed_nats'],3,True)} nats; "
                f"versus root refitting it yielded {fmt(z['comparisons']['guarded_vs_root']['north']['withheld']['observed_nats'],3,True)}.",""])
        else:
            exact=["guarded",*[a for a in r["arms"] if a!="guarded" and z["comparisons"]["guarded_vs_"+a]["changed_north"]==0]]
            lines.extend([f"**{c.capitalize()} unchanged forecasts.** {', '.join(exact)} shared the guarded model’s exact north probabilities on every issued hour. For those paths, the paired direct gain is zero under every compatible label sequence. The raw loss of each individual path remains unmeasured.",""])
            rows=[]
            for a in ("unguarded","guarded_no_fallback","unguarded_no_fallback","previous","root","immediate","warm_root","warm_tree","topology","bank","base","pooled","month","rolling"):
                rec=z["comparisons"]["guarded_vs_"+a];w=rec["north"]["withheld"]
                rows.append([a,rec["changed_north"],fmt(w["observed_nats"],3,True),span(w["lower_nats"],w["upper_nats"],2),
                          span(rec["schedules"]["north"]["lower"],rec["schedules"]["north"]["upper"]),
                          span(rec["schedules"]["exclusive"]["lower"],rec["schedules"]["exclusive"]["upper"])])
            lines.extend([f"**{c.capitalize()} controls.** No empirical predictor ranking is available. The ranges below identify which comparisons can change sign with the unseen outcomes.","",
                      tab(["Comparator (positive favors guarded)","Different issued north probabilities","Observed gain","Full audit gain, nats","Full north Δ hits","Full exclusive Δ hits"],rows),""])
    lines.extend(["## Which shifts changed?",""])
    rows=[]
    for c,sc in clocks.items():
        for label,z in (("All",sc["all"]),*sc["years"].items()):
            pair=primary(z)
            for design,plan in pair["schedules"].items():
                parts=plan["parts"]
                rows.append([c,label,design,z["budget"],plan["shared_slot"],plan["opposite_on_shared"],plan["first_only_hours"],
                    fmt(parts["opposite_shared_hour"]["observed_sum"],0,True),fmt(parts["first_only_hour"]["observed_sum"]+parts["second_only_hour"]["observed_sum"],0,True),
                    fmt(plan["observed_hit_gain"],0,True),span(plan["lower"],plan["upper"])])
    lines.extend([tab(["Clock","Period","Plan","Shifts/path","Identical slot","Reversed on shared hour","Hours unique to each","Reversal Δ","Changed-hour Δ","Observed Δ hits","Full Δ range"],rows),"",
        "Each month supplied floor(H/10) shifts for H intended hours, with at most one direction on each hour. Both plans in a comparison see the same unknown physical state, allowing identical choices to cancel on missing hours. "
        "The archive evaluates planned observation coverage; it contains no staffed counterfactual. [Original assignments](schedule.csv.gz) · [Every policy’s decision on every physical hour](shift_choices.csv.gz) · "
        "[All paired shifts and bounds](shift_gains.csv) · [Directional contributions](directional_shift_gains.csv) · [Extremizing states](bounds_witness.csv.gz)",""])
    for c,sc in clocks.items():
        z=primary(sc["all"]);p=z["joint"]
        lines.extend([f"**{c.capitalize()} joint score.** "+(f"The guarded gain was {fmt(p['observed_nats'],3,True)} nats on {p['complete']:,} complete pairs. " if p["complete"] else "With no complete pair, the measured joint gain is unavailable. ")+
                      f"Over all intended hours the sharp range was {span(p['lower_nats'],p['upper_nats'],3)}. All within-clock forecast paths preserved the same south conditional on north; "
                      f"the checked maximum absolute four-state discrepancy for the primary pair was {z['max_abs_joint_vs_north_state_gain_difference_nats']:.3g} nats. [All joint gains](joint_gains.csv)",""])
    lines.extend(["## Changes in service and deployment costs",""])
    if (d/"mechanism.json").exists():
        mech=read(d,"mechanism.json")["scenarios"]["permanent"];rows=[]
        for c,cl in mech.items():
            for a in ("guarded","unguarded","guarded_no_fallback","unguarded_no_fallback","previous","root","immediate"):
                z=cl["arms"][a];installed=z["installed_edits"]
                rows.append([c,a,z["reviews"],z["scored_ranks"],installed.get("split",0),installed.get("fallback",0),
                             installed.get("refit",0),installed.get("merge",0),z["functional_multi_months"],z["terminal_uppers"]])
        lines.extend([tab(["Clock","Policy","Reviews","Scored rankings","Splits served","Fallbacks served","Ordinary refits","Merges","Months with distinct leaf offsets","Terminal upper crossings"],rows),"",
            "A closed review has service only if a later original issue actually used its chosen tree. When no review occurred, first-service loss and the gain attributable to a parent test are unavailable. "
            "[All reviews](review_service.csv) · [Prospective stages](stage_service.csv) · [Served trees](state_runs.csv) · [Same-history candidate, incumbent and parent](split_parent.csv) · [Eligible support](fit_support.csv)",""])
        if all(mech[c]["arms"]["guarded"]["reviews"]==mech[c]["arms"]["unguarded"]["reviews"]==0 for c in clocks):
            lines.extend(["Neither primary path nominated a split, reached a structural close, invoked a fallback, or first served a proposed change on either clock. The original exposure count for each of those events is zero. The unavailable first-service comparison cannot distinguish a useful rejection from a missed split. [Support for every searched proposal](fit_support.csv)",""])
    if (d/"MECHANISM.md").exists():lines.extend(["[Review, fallback and first-service audit](MECHANISM.md) follows each proposal through closure, actual service or terminal qualification. It distinguishes decisions the opposite rule would have made on the same original review from those reached later on different histories.",""])
    if cost:
        rows=[]
        for a in r["arms"]:
            d0,p0=(cost["permanent",c,a] for c in ("delayed","prompt"))
            rows.append([a,fmt(d0["median_cut_issue_ns"]/1e6,2),fmt(d0["median_scored_issue_us_per_hour"],3),fmt(d0["median_scored_release_us_per_hour"],3),
                fmt(p0["median_scored_issue_us_per_hour"],3),fmt(p0["median_scored_release_us_per_hour"],3),fmt(d0["separate_numeric_peak_upper_bytes"]/1048576,3),fmt(d0["traced_total_traced_bytes"]/1048576,3)])
        lines.extend([tab(["Policy","D first scored issue ms","D issue µs/hour","D release µs/hour","P issue µs/hour","P release µs/hour","D numeric peak upper MiB","D traced peak MiB"],rows),"",
            "Three reordered standalone replays reproduced the original probability digests. First assessed issue time includes warm commissioning. Release time includes terminal settlement. A separate traced pass measures Python-visible allocations. "
            "Adding head and calendar state maxima gives an upper bound on simultaneous numeric state. Model, schedule and assessor work have different scopes. "
            "[All native work, parent forecasts, decision counters, commissioning and state](costs.csv) · [Separate schedule sorts and common tie hashes](schedule_costs.csv) · [Measured standalone deployments](standalone_costs.json)",""])
        op=[]
        for c in clocks:
            for a in ("guarded","unguarded","guarded_no_fallback","unguarded_no_fallback","previous"):
                v=cost["permanent",c,a]
                op.append([c,a,v.get("scored_operating_parent_new_forecast_rows",0),v.get("scored_audit_parent_new_forecast_rows",0),
                           v.get("scored_operating_parent_new_loss_rows",0),v.get("scored_audit_parent_new_loss_rows",0),
                           v.get("scored_incremental_gain_subtractions",0),v.get("scored_operating_dispositions",0),v.get("scored_assessor_dispositions",0)])
        lines.extend([tab(["Clock","Path","New operating parent forecasts","New audit parent forecasts","New operating parent loss rows","New audit parent loss rows","Incremental subtractions","Operating dispositions","Assessor dispositions"],op),"",
            "Reusing an existing parent forecast can require less new work than the number of nominal parent comparisons suggests. These realized counters separate the deployed rule from the extra alternatives archived for assessment. "
            "The full pricing table also includes warm/cut work, bytes, bank contractions and first-service comparisons. A replay with no structural reviews can price the ongoing model but cannot measure the runtime effect of adjudicating an actual additional hurdle. [Audit file sizes outside learner state](audit_storage.json)",""])
    lines.extend(["Rebuild this report after original scoring, structural analysis and native pricing.","","```sh","python3 -B research/growth_coordination_20261120/round_22/evaluation/make_report.py","```","",
                  "[Original label-free forecasts with exact north probabilities](panels.csv.gz) · [Original execution receipt](execution_receipt.json) · [All numerical outcomes](results.json)"])
    (d/("RESULTS.md" if cost else "OUTCOME_READOUT.md")).write_text("\n".join(lines)+"\n")


def main(d,partial):
    r=read(d,"results.json");check(d,r);export(d,r);memberships(d,r)
    report(d,r,None if partial else resources(d,r))


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__);arg.add_argument("--directory",type=Path,default=HERE);arg.add_argument("--outcomes-only",action="store_true")
    args=arg.parse_args();main(args.directory,args.outcomes_only)
