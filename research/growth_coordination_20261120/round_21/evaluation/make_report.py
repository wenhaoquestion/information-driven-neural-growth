"""Rebuild the public westbound evaluation summary and normalized CSV tables from original receipts."""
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
    yield "all","2018–21",z["all"]
    for level in ("years","months"):
        for m,v in z[level].items():yield level[:-1],m,v


def csvfile(d,name,rows):
    fields=tuple(dict.fromkeys(k for row in rows for k in row))
    with (d/(name+".csv")).open("w",newline="") as f:
        w=csv.DictWriter(f,fields,lineterminator="\n");w.writeheader();w.writerows(rows)


def west_flat(z):
    v=scalars(z)
    for k,data in z["by_class"].items():
        v.update({k+"_"+field:val for field,val in data.items()})
    return v


def export(d,r):
    tables=defaultdict(list)
    def add(name,head,z):tables[name].append({**head,**z})
    def contrast(h,z):
        for target,v in z["west"].items():add("west_gains",{**h,"target":target},west_flat(v))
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
                    for target,v in z["west"].items():add("west_scores",{**k,"target":target},west_flat(v))
                    for design,plans in z["schedules"].items():
                        for side,v in {"all":plans["all"],**plans["by_direction"]}.items():add("shift_coverage",{**k,"design":design,"direction":side},v)
                for name,z in g["comparisons"].items():
                    a,b=name.split("_vs_");contrast({**h,"candidate":a,"comparator":b},z)
    for c,sc in r["telemetry"].items():
        for level,m,g in periods(sc):
            for a,z in g["arms"].items():
                contrast(dict(scenario="permanent_vs_natural",clock=c,level=level,period=m,candidate=a,comparator=a),z)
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
                p=g["comparisons"]["a_support_vs_legacy"]
                for label,obj,base in (("withheld_west_loss",p["west"]["withheld"],"additive_nats"),("all_west_loss",p["west"]["all"],"additive_nats"),
                        ("joint_loss",p["joint"],"additive_nats"),("west_hits",p["schedules"]["west"],"additive_observed_hit_gain"),
                        ("exclusive_hits",p["schedules"]["exclusive"],"additive_observed_hit_gain")):
                    low,high=sums[s,c,mo,label];signed=obj[base]
                    for key,val in (("lower",math.fsum(low)),("upper",math.fsum(high))):
                        assert math.isclose(obj.get(key,obj.get(key+"_nats")),signed+val,rel_tol=1e-12,abs_tol=1e-8),(s,c,mo,label,key)
            for name,z in k["all"]["comparisons"].items():
                for level in ("months","years"):
                    for target,rec in z["west"].items():
                        for field in ("additive_nats","lower_nats","upper_nats"):
                            assert math.isclose(rec[field],math.fsum(x["comparisons"][name]["west"][target][field] for x in k[level].values()),rel_tol=1e-12,abs_tol=1e-8)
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


def report(d,r,cost):
    branches={(s,c):z for s,sc in r["scenarios"].items() for c,z in sc["clocks"].items()}
    pri=branches["permanent","delayed"]["all"];pr=pri["comparisons"]["a_support_vs_legacy"];w=pr["west"]["withheld"]
    if w['observed_nats'] is None:verdict="No archived west reading was eligible for the primary point estimate."
    elif w['observed_nats']>0:verdict="The A-support tree had lower loss on the prespecified targets."
    elif w['observed_nats']<0:verdict="The legacy-support tree had lower loss on the prespecified targets."
    else:verdict="The two paths had equal total loss on the prespecified targets."
    lines=["# Westbound forecasts at Seattle’s Mountains to Sound Trail, 2018–21","",
        f"**Primary gain: {fmt(w['observed_nats'],3,True)} nats** over {w['valid']:,} valid date-withheld west readings under permanent east outage and two-month feedback "
        f"({fmt(w['nats_per_valid'],6,True)} nats per withheld reading). {verdict} "
        f"Of those targets, {w['by_class']['busy']['n']:,} were busy and contributed {fmt(w['by_class']['busy']['nats'],3,True)} nats; "
        f"{w['by_class']['quiet']['n']:,} were quiet and contributed {fmt(w['by_class']['quiet']['nats'],3,True)}. "
        "A positive gain means the comparator accumulated more loss than the A-support tree. [Preregistered scoring rule](OUTCOMES_PROTOCOL.md)","",
        "A target was busy at 25 or more westbound pedestrian passages in a local hour. The date hash withheld west for all policies on the same days. East stayed hidden from the primary learner across the scored window. "
        "Under natural telemetry, valid east readings reached the learner at the usual delay and west remained held out on the same dates. All original forecasts enter these comparisons, including months with no new branch. "
        "[Site, raw fields, missingness and timing](source/README.md) · [Monthly source and release counts](availability.csv)","",
        "## Held-out west readings",""]
    rows=[]
    for (s,c),cl in branches.items():
        for b in ("legacy","root","bank"):
            z=cl["all"]["comparisons"]["a_support_vs_"+b];v=z["west"]["withheld"]
            rows.append([s,c,b,v["valid"],fmt(v["observed_nats"],3,True),fmt(v["nats_per_valid"],6,True),
                  fmt(v["by_class"]["busy"]["nats"],2,True),fmt(v["by_class"]["quiet"]["nats"],2,True),fmt(z["west"]["all"]["observed_nats"],2,True),
                  span(v["lower_nats"],v["upper_nats"],1)])
    lines.extend([tab(["East feedback","Clock","Comparator","Valid withheld","Withheld gain, nats","Nats/reading","Busy gain","Quiet gain","All-valid west gain","Full audit-date gain range"],rows),"",
        "The observed gain uses every valid withheld west reading whether or not east was measured. The last column extends that comparison to every audit-date hour, setting each naturally unknown west reading to the admissible label that minimizes or maximizes the shared gain. "
        "Reported zeros are quiet readings. An unknown west reading contributes no observed loss. [Every within- and across-scenario west contrast by class, month and year](west_gains.csv)",""])
    root=pri["comparisons"]["a_support_vs_root"]["west"]["withheld"];bank=pri["comparisons"]["a_support_vs_bank"]["west"]["withheld"]
    prompt=branches["permanent","prompt"]["all"]["comparisons"]["a_support_vs_legacy"]["west"]["withheld"]
    lines.extend([f"Under delayed feedback the A-support tree’s gain against the root was {fmt(root['observed_nats'],3,True)} nats, and its gain against the stump bank was {fmt(bank['observed_nats'],3,True)}. "
                  f"Under prompt feedback its gain against legacy was {fmt(prompt['observed_nats'],3,True)}, comprising {fmt(prompt['by_class']['quiet']['nats'],3,True)} on quiet readings and {fmt(prompt['by_class']['busy']['nats'],3,True)} on busy readings. "
                  "The two clocks use the same withheld outcomes and different release histories.",""])
    scopes=[]
    for year,g in branches["permanent","delayed"]["years"].items():
        a=g["availability"]["by_direction"]["westbound"];e=g["availability"]["by_direction"]["eastbound"]
        scopes.append([year,g["intended"],a["naturally_known"],a["naturally_missing"],a["recorded_zero"],a["busy"],e["naturally_known"],e["recorded_zero"],g["complete"]])
    lines.extend([tab(["Year","Intended hours","Valid west","Missing west","West recorded zero","West busy","Valid east","East recorded zero","Complete pairs"],scopes),"",
        "A direct zero remains an observed quiet hour; a missing count has neither class. Calendar updates used valid released west readings, even without east. The joint model estimated east conditional on west from released complete pairs and lifted each native west forecast back to four probabilities. "
        "Within each scenario, changing only west therefore gives the same joint and Bernoulli gain on a complete state. The numerical scorer checked this identity on all four states for every original forecast comparison. [All class and period counts](coverage.csv)",""])
    last=branches["permanent","delayed"]["years"].get("2021")
    if last:
        a=last["availability"]["by_direction"]["westbound"]
        if a["naturally_known"] and a["recorded_zero"]==a["naturally_known"]:
            lines.extend([f"Every one of the {a['naturally_known']:,} settled west readings in 2021 was a recorded zero. The source audit found a 5,831-hour run of zeros on both meters from December 2020 through July 2021, followed by five months without valid pedestrian readings. The archive cannot distinguish true absence of passage from instrument behavior. [Recorded zero runs and gaps](source/README.md)",""])
    rows=[]
    for y,g in branches["permanent","delayed"]["years"].items():
        z=g["comparisons"]["a_support_vs_legacy"];a=z["west"]["withheld"];wv=z["schedules"]["west"];ex=z["schedules"]["exclusive"]
        rows.append([y,g["intended"],a["intended"],a["valid"],a["missing"],a["by_class"]["busy"]["n"],a["by_class"]["quiet"]["n"],fmt(a["observed_nats"],2,True),
                     fmt(wv["observed_hit_gain"],0,True),span(wv["lower"],wv["upper"]),fmt(ex["observed_hit_gain"],0,True),span(ex["lower"],ex["upper"])])
    lines.extend([tab(["Year","Hours","Audit hours","Valid west","Missing west","Busy","Quiet","Held-out gain nats","West Δ hits","Full west Δ","Exclusive Δ hits","Full exclusive Δ"],rows),""])
    for tag,test in (("Positive",lambda x:x>0),("Negative",lambda x:x<0)):
        changes=[f"{m} ({fmt(g['comparisons']['a_support_vs_legacy']['west']['withheld']['observed_nats'],2,True)})"
                 for m,g in branches["permanent","delayed"]["months"].items()
                 if g["comparisons"]["a_support_vs_legacy"]["west"]["withheld"]["observed_nats"] is not None and test(g["comparisons"]["a_support_vs_legacy"]["west"]["withheld"]["observed_nats"])]
        lines.extend([f"**{tag} months under the primary clock.** "+(", ".join(changes) if changes else "None")+".",""])
    missing=[m for m,g in branches["permanent","delayed"]["months"].items() if not g["comparisons"]["a_support_vs_legacy"]["west"]["withheld"]["valid"]]
    lines.extend([f"Months without a valid audit reading: {', '.join(missing) if missing else 'none'}. [All 48 monthly denominators, including absent and single-class samples](west_scores.csv)","",
                  "## All twelve paths",""])
    rows=[]
    for a in r["arms"]:
        zs=[branches[s,c]["all"]["arms"][a] for s,c in (("permanent","delayed"),("permanent","prompt"),("natural","delayed"),("natural","prompt"))]
        one=zs[0];w=one["schedules"]["west"]["all"];ex=one["schedules"]["exclusive"]["all"]
        rows.append([a,*(fmt(z["west"]["withheld"]["observed_nats"],2) for z in zs),fmt(one["west"]["all"]["observed_nats"],2),
                     fmt(one["joint"]["observed_nats"],2),fmt(w["observed_hits"],0),fmt(ex["observed_hits"],0)])
    lines.extend([tab(["Policy","Permanent delayed audit loss","Permanent prompt","Natural delayed","Natural prompt","Permanent delayed all-west loss","Complete joint loss","West hits","Exclusive hits"],rows),"",
       "The last four columns all use permanent outage and delayed feedback. Absolute losses are natural-log units and lower is better. West hits use every known west reading on a selected west hour; exclusive hit subtotals use complete pairs. "
       "[All proportions and absolute losses](west_scores.csv) · [Joint score bounds](joint_scores.csv) · [Every plan’s observed and feasible coverage](shift_coverage.csv)",""])
    for (s,c),cl in branches.items():
        g=cl["all"];arms=g["arms"]
        best=min(r["arms"],key=lambda a:arms[a]["west"]["withheld"]["additive_nats"])
        q=g["comparisons"]["a_support_vs_legacy"];a=q["schedules"]["west"];b=q["schedules"]["exclusive"]
        lines.extend([f"**{s.capitalize()}, {c} release.** The lowest measured audit loss was {fmt(arms[best]['west']['withheld']['observed_nats'])} nats for `{best}`. "
            f"A-support and legacy differed by {fmt(a['observed_hit_gain'],0,True)} observed west hits (full range {span(a['lower'],a['upper'])}) and "
            f"{fmt(b['observed_hit_gain'],0,True)} observed exclusive hits (full range {span(b['lower'],b['upper'])}). "
            f"They chose {a['first_only_hours']} different hours per westbound plan; the exclusive plans reversed {b['opposite_on_shared']} directions on shared hours. "
            f"The joint log-score gain on {q['joint']['complete']:,} complete hours was {fmt(q['joint']['observed_nats'],2,True)} nats, with full bounds {span(q['joint']['lower_nats'],q['joint']['upper_nats'],2)}.",""])
    lines.extend(["Each plan selected floor(H/10) assignments within a month. Because both paths used the same feasible state on every hour, shared slots cancel under all possible completions. Their observed totals can depend on different subsets of known outcomes. "
        "[All per-hour assignments](schedule.csv.gz) · [Full membership and disagreements](shift_choices.csv.gz) · [Paired action gains](shift_gains.csv) · [Hour and direction changes](schedule_attribution.csv) · [Primary bound witnesses](bounds_witness.csv.gz)","",
        "## What access to east changed",""])
    rows=[]
    for a in r["arms"]:
        zz=[r["telemetry"][c]["all"]["arms"][a] for c in ("delayed","prompt")]
        rows.append([a,*(fmt(z["west"]["withheld"]["observed_nats"],2,True) for z in zz),
            *(fmt(z["schedules"]["west"]["observed_hit_gain"],0,True) for z in zz),*(z["materially_changed_west"] for z in zz)])
    if "all" in r["telemetry"]["delayed"]:
        for c,o in r["telemetry"].items():
            unchanged=[a for a in r["arms"] if o["all"]["arms"][a]["changed_west"]==0]
            lines.extend([f"**{c.capitalize()} feedback.** Bit-identical native west forecasts under the two east scenarios: "+(", ".join(unchanged) if unchanged else "none")+".",""])
    lines.extend([tab(["Same policy","Permanent versus natural west gain, delayed","Prompt","West Δ hits, delayed","Prompt","Changed west forecasts, delayed","Prompt"],rows),"",
        "Natural-minus-permanent loss is positive when the permanently masked path forecast the common withheld west readings better. A changed forecast here means its native west probability differed by more than 10⁻¹². "
        "The two paths share the west mask throughout. [All telemetry contrasts, including naturally unknown targets](west_gains.csv)","",
        "## Branch service and cost",""])
    lines.extend(["Both growing policies use the same west loss, same warm root, same four-release search window, and the same confirmation gate. A-support permits a split if each child has an observed west target; legacy requires a complete, discordant west/east pair in each child. "
        "A-root can update the overall west rate without opening a branch. The fixed bank reweights its prespecified stump functions from the last four released blocks; the baseline calendars also update whenever valid west observations arrive.",""])
    if (d/"mechanism.json").exists():
        mech=read(d,"mechanism.json")["scenarios"];srows=[]
        for (s,c),_ in branches.items():
            for name in ("a_support","legacy","root"):
                v=mech[s][c]["arms"][name];ed=v["installed_edits"]
                srows.append([s,c,name,v["reviews"],ed.get("split",0),ed.get("refit",0),ed.get("merge",0),v["functional_multi_months"],
                              v["terminal_uppers"],v["decisions"].get("terminal_censored",0),v["blocked_by_legacy_locations"]])
        lines.extend([tab(["East","Clock","Policy","Reviews","Installed splits","Refits","Merges","Months serving distinct leaf offsets","Terminal upper crossings","Terminal censors","A-supported split sites failing legacy test"],srows),"",
            "A newly suggested split counts as an installation only when it receives later service. The matched-parent audit compares the split with a separately fitted unsplit parent on its actual confirmation releases and first subsequent issued panel using the released west labels. The public primary uses the separately withheld west labels. [Full review decisions](review_service.csv) · [Split versus fitted parent](split_parent.csv) · [All enumerated support](fit_support.csv)",""])
        with (d/"split_parent.csv").open(newline="") as f:
            entries=[v for v in csv.DictReader(f) if v["arm"]=="a_support" and v["scenario"]=="permanent" and v["first_month"]]
        sp=[]
        for v in entries:
            sp.append([v["clock"],v["origin_month"],v["first_month"],v["also_legacy_eligible"],
                       fmt(float(v["history_gain_vs_parent"]),3,True),fmt(float(v["confirmation_gain_vs_parent"]),3,True),
                       fmt(float(v["first_gain_vs_parent"]),3,True)])
        lines.extend([tab(["Permanent outage clock","Split nominated","First served","Also legacy-eligible at nomination","History gain vs fitted parent","Confirmation gain vs parent","First-service gain vs parent"],sp),""])
    if (d/"MECHANISM.md").exists():lines.extend(["[Review decisions, first effective dates, unserved proposals and split versus unsplit-parent gains](MECHANISM.md) · [All prospective releases](stage_service.csv) · [Branch service](state_runs.csv) · [Split/parent comparisons](split_parent.csv)",""])
    if cost:
        rows=[]
        for a in r["arms"]:
            z=cost["permanent","delayed",a]
            rows.append([a,fmt(z["median_cut_issue_ns"]/1e6,2),fmt(z["median_scored_issue_us_per_hour"],3),fmt(z["median_scored_release_us_per_hour"],3),
                     fmt(z["separate_numeric_peak_upper_bytes"]/1048576,3),fmt(z["traced_total_traced_bytes"]/1048576,3),fmt(z.get("scored_ranked_candidates",0),0),fmt(z.get("scored_ineligible_splits",0),0)])
        lines.extend([tab(["Permanent delayed policy","First scored issue ms","Issue µs/hour","Release µs/hour","Numeric peak sum MiB","Traced peak MiB","Candidates","Ineligible splits"],rows),"",
        "Three standalone replays compare each native calendar-plus-model forecast with its original issued digest. The first scored issue includes commissioning. Release includes terminal settlement. Separate maxima for numeric calendar and head state give an upper bound on simultaneous memory. "
        "The Python-visible allocation peak comes from a separate traced replay. Search and bank counts capture the grouped work and equivalent candidate or expert rows. The independent schedule timing charges the common cardinal hashes separately. "
        "[All policies, clocks, native costs and commissioning work](costs.csv) · [Schedule pricing](schedule_costs.csv) · [Original replay costs](standalone_costs.json)",""])
    lines.extend(["Rebuild from the repository root after the original forecast, assessment, service and pricing receipts are present.","",
      "```sh","python3 -B research/growth_coordination_20261120/round_21/evaluation/make_report.py","```","",
      "[Forecasts including exact native west probabilities](panels.csv.gz) · [Original execution](execution_receipt.json) · [All numerical outcomes](results.json)"])
    (d/("RESULTS.md" if cost else "OUTCOME_READOUT.md")).write_text("\n".join(lines)+"\n")


def main(d,partial):
    r=read(d,"results.json");check(d,r);export(d,r);memberships(d,r);report(d,r,None if partial else resources(d,r))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--directory",type=Path,default=HERE);p.add_argument("--outcomes-only",action="store_true")
    args=p.parse_args();main(args.directory,args.outcomes_only)
