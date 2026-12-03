"""Publish the Thomas Street Overpass retrospective pedestrian forecast and observation-shift results."""
import csv
import gzip
import json
import math
from pathlib import Path
from statistics import median

from outcomes import ARMS, CLOCKS, DIRECTIONS

HERE=Path(__file__).resolve().parent
GATED=("fit8","coarse8","fit1","coarse1","fine8","pair8")
NAMES=dict(fit8="Fitted triples, H=8",coarse8="Coarse triples, H=8",fit1="Fitted triples, H=1",
           coarse1="Coarse triples, H=1",fine8="Fine grid, H=8",base="Seasonal calendar",anchor="Fixed warm anchor",
           fixed_fit="Fixed warm fitted triple",immediate="Immediate fitted triples",bank="Fixed fine-grid bank",
           pair8="Fitted pair, H=8",quarter="Quarter calendar",cell144="Pooled 144-cell calendar")


def read(name):
    return json.loads((HERE/name).read_bytes())


def compact(value):
    return json.dumps(value,separators=(",",":"))


def scalar(record,prefix=""):
    result={}
    for key,value in record.items():
        if isinstance(value,(float,int,str)) or value is None:
            result[prefix+key]=value
        elif isinstance(value,dict):
            result.update(scalar(value,prefix+key+"_"))
    return result


def write(name,rows,first=()):
    keys=list(dict.fromkeys([*first,*(k for r in rows for k in r)]))
    with (HERE/name).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator="\n");w.writeheader();w.writerows(rows)


def table(head,rows):
    return "\n".join(["| "+" | ".join(head)+" |","| "+" | ".join("---" for _ in head)+" |",
                      *("| "+" | ".join(map(str,row))+" |" for row in rows)])


def number(x,d=3,signed=False):
    if x is None:return "—"
    if abs(x)<.5*10**(-d):x=0.0
    return format(x,("+" if signed else "")+",."+str(d)+"f")


def groups(z):
    yield "all","2024–2025","both",z["all"]
    for y,g in z["years"].items():yield "year",y,"both",g
    for m,g in z["months"].items():yield "month",m,"both",g
    for d,g in z["directions"].items():yield "direction","2024–2025",d,g
    for key,name in (("months_by_direction","direction_month"),("years_by_direction","direction_year")):
        for t,v in z[key].items():
            for d,g in v.items():yield name,t,d,g


def metric_exports(r):
    scores=[];contrasts=[];actions=[];switches=[];plans=[];overlap=[];bounds=[];random=[]
    for c in CLOCKS:
        for k,t,d,g in groups(r["clocks"][c]):
            common=dict(clock=c,group=k,period=t,direction=d,**{v:g[v] for v in ("intended","settled","missing","positives","negatives","realized_score_available")})
            for a,values in g["arms"].items():
                scores.append(dict(**common,arm=a,**{m:v for m,v in values.items() if m not in ("actions","schedule")}))
                plans.append(dict(**common,arm=a,**values["schedule"]))
                for th,v in values["actions"].items():actions.append(dict(**common,arm=a,threshold=th,**v))
            for key,values in g["comparisons"].items():
                a,b=key.split("_minus_")
                contrasts.append(dict(**common,first=a,second=b,**{m:v for m,v in values.items() if m not in ("actions","schedule")}))
                overlap.append(dict(**common,first=a,second=b,**values["schedule"]))
                for th,v in values["actions"].items():switches.append(dict(**common,first=a,second=b,threshold=th,**v))
            bounds.append(dict(**common,**g["primary_bounds"]))
            random.append(dict(**common,**g["random_schedule"]))
    for f,x in (("scores",scores),("contrasts",contrasts),("decisions",actions),("action_switches",switches),
        ("allocations_by_policy",plans),("allocation_contrasts",overlap),("bounds",bounds),("uniform_allocation",random)):
        write(f+".csv",x)


def cost_exports(r):
    work,timing,alloc,base,plan=map(read,("work.json","timing.json","allocations.json","base_costs.json","schedule_costs.json"))
    rows=[]
    for c in CLOCKS:
        H=r["clocks"][c]["all"]["intended"]
        stages=work["clocks"][c];timers=[v["clocks"][c] for v in timing["passes"]]
        for a in ARMS:
            cal=a if a in ("quarter","cell144") else "base"
            cb=base["clocks"][c][cal];cw=cb["work"];h=stages["after_terminal"]["arms"].get(a)
            row=dict(clock=c,arm=a,intended=H,calendar=cal,base_warm_s=cb["median_warm_s"],
                base_issue_us=cb["median_scored_issue_us_per_direction_hour"],
                base_release_us=cb["median_scored_release_us_per_direction_hour_including_terminal"],
                base_state_bytes=cw["state_count_array_bytes"],base_peak_numeric_bytes=cw["peak_total_retained_numeric_bytes"],
                **scalar(cb["traced_allocation"],"base_traced_"),**scalar(cw["scored"],"base_scored_"))
            warm=issue=release=0.
            if h is not None:
                row.update(scalar(h,"head_"))
                scopes=[v["elapsed_ns"][a] for v in timers]
                op=lambda *k:median(sum(x.get(v,0) for v in k) for x in scopes)
                warm=op("commission","warm_issue","warm_release")/1e9
                issue=op("cut_issue","scored_issue")/(1000*H)
                release=op("scored_release","terminal_release")/(1000*H)
                row.update(first_scored_issue_s=op("cut_issue")/1e9,
                    commission_within_first_issue_s=median(v["cut_commission_subset_ns"][a] for v in timers)/1e9)
                for stage,receipt in stages.items():
                    row.update({stage+"_"+k:v for k,v in receipt["arms"][a].items() if isinstance(v,(int,float)) and ("byte" in k or "pending" in k)})
                for k in scopes[0]:
                    row["native_"+k+"_ns"]=op(k)
                    row["native_"+k+"_rows"]=timers[0]["cases"][a][k]
                row.update(scalar(alloc["clock_mode_operations"][c][a],"traced_"))
            native=a not in ("base","quarter","cell144")
            row.update(head_warm_s=warm,head_issue_us=issue,head_release_us=release,
                combined_warm_s=row["base_warm_s"]+(warm if native else 0),
                combined_issue_us=row["base_issue_us"]+(issue if native else 0),
                combined_release_us=row["base_release_us"]+(release if native else 0),
                combined_peak_numeric_bound=row["base_peak_numeric_bytes"]+(row.get("head_peak_state_array_bytes",0) if native else 0),
                **scalar(plan["clocks"][c][a],"schedule_"),**scalar(plan["clocks"][c]["shared_keys"],"schedule_shared_"))
            rows.append(row)
    write("costs.csv",rows)
    return rows




def comp(group,first,second):
    """Orient every contrast as first minus second, including the direction of both bounds."""
    if first==second:return (0. if group["settled"] else None),0.,0.
    key=first+"_minus_"+second
    if key in group["comparisons"]:
        v=group["comparisons"][key]
        return v["paired_nats"],v["full_panel_lower_nats"],v["full_panel_upper_nats"]
    v=group["comparisons"][second+"_minus_"+first]
    x=v["paired_nats"]
    return -x if x is not None else None,-v["full_panel_upper_nats"],-v["full_panel_lower_nats"]


def order(lo,hi):
    if lo==hi==0:return "Identical total"
    if hi<0:return "Fitted lower throughout"
    if lo>0:return "Coarse lower throughout"
    if lo<0<hi:return "Either could be lower"
    return "Tie possible"


def scores_section(r):
    all_={c:r["clocks"][c]["all"] for c in CLOCKS};g=all_["delayed"]
    out=["# Learning pedestrian interaction strength at the Thomas Street Overpass"]
    if g["settled"]:
        for c in CLOCKS:
            group=all_[c];delta,lo,hi=comp(group,"fit8","coarse8")
            description=("had identical settled loss" if delta==0 else
                f"{'saved' if delta<0 else 'lost'} {abs(delta):,.3f} nats")
            out.append(f"On {c} release, fitted H=8 {description} against coarse H=8 over {group['settled']:,} settled direction-hours. Its sharp full-panel loss difference runs from {number(lo,3,True)} to {number(hi,3,True)} nats. {order(lo,hi)}.")
    else:
        out.append("**No target direction-hour settled.** The public predictive comparison was unevaluable on both clocks. The original issued probabilities, schedules and missing-label bounds remain available.")
    out.append(f"The City counter records directional pedestrian passages on the Thomas Street Overpass in Seattle. Each monthly issue predicted at least 25 passages in one direction during an hour. January 2022 through December 2023 supplied the warm period. The January 2024 through December 2025 holdout contained {g['intended']:,} direction-hours, {g['positives']:,} settled positives and {g['missing']:,} missing labels. The same northbound and southbound targets were issued before their outcomes or availability were known. Delayed feedback arrives after two month-starts and prompt feedback after one. [Registered evaluation](PROTOCOL.md) · [Source and coverage](source/README.md)")
    if g["settled"] and all(all_[c]["missing"]==0 for c in CLOCKS):
        out.append("All target months settled completely, so every missing-label bound equals the measured contrast. The first two warm months remained in the chronology despite having no usable readings. The City archive was retrieved after the study dates, and the release schedules simulate when feedback became available.")
        for c in CLOCKS:
            x=all_[c];a,b=x["arms"]["fit8"]["schedule"],x["arms"]["coarse8"]["schedule"]
            best=min(ARMS,key=lambda k:x["arms"][k]["loss_nats"]);gap=comp(x,"fit8",best)[0]
            out.append(f"On {c} feedback the primary gain was {abs(comp(x,'fit8','coarse8')[0])*1000/x['settled']:.3f} nats per 1,000 direction-hours. {NAMES[best]} had the lowest observed loss, {gap:.3f} nats below fitted H=8. With the same {a['shifts']:,}-shift budget, fitted H=8 covered {a['known_hits']:,} busy shifts against {b['known_hits']:,} for coarse H=8.")
    out.append("## Loss across all policies")
    out.append(table(["Policy","Delayed nats","Per 1,000 valid","Fit8 − policy","Prompt nats","Per 1,000 valid","Fit8 − policy"],
        [[NAMES[a],*(v for c in CLOCKS for v in (number(all_[c]["arms"][a]["loss_nats"]),number(all_[c]["arms"][a]["nats_per_1000"]),
          number(comp(all_[c],"fit8",a)[0],3,True)))] for a in ARMS]))
    contrast_rows=[]
    matched=(("fit8","coarse8"),("fit1","coarse1"),("fit8","fit1"),("coarse8","coarse1"),("fit8","fine8"),
             ("fit8","fixed_fit"),("fit8","immediate"),("fit8","bank"),("coarse8","bank"),("fit8","pair8"),("fit8","base"))
    for a,b in matched:
        contrast_rows.append([a+" − "+b,*(number(v,3,True) for c in CLOCKS for v in comp(all_[c],a,b))])
    out.append(table(["Paired strategies","Delayed observed","Lower","Upper","Prompt observed","Lower","Upper"],contrast_rows))
    if g["settled"]:
        for c in CLOCKS:
            x=all_[c];h8,h1=comp(x,'fit8','coarse8')[0],comp(x,'fit1','coarse1')[0]
            by_d=r["clocks"][c]["directions"]
            north=comp(by_d["northbound"],"fit8","coarse8")[0];south=comp(by_d["southbound"],"fit8","coarse8")[0]
            months=[comp(v,"fit8","coarse8")[0] for v in r["clocks"][c]["months"].values() if v["settled"]]
            out.append(f"With {c} feedback the fitted-minus-coarse loss changed from {h1:+.3f} nats at H=1 to {h8:+.3f} at H=8. The difference in differences was {h8-h1:+.3f}. Fitted H=8 had {north:+.3f} nats northbound and {south:+.3f} southbound against coarse H=8. It had lower loss in {sum(v<0 for v in months)} months, equal loss in {sum(v==0 for v in months)} and higher loss in {sum(v>0 for v in months)}.")
    out.append("A negative loss difference favors the first strategy. The 2 × 2 comparison distinguishes fitted versus coarse coefficients at a fixed horizon from changing the maximum evidence horizon for one coefficient family. The fine grid, fixed bank, lower-order pair and calendars were prespecified operational comparisons.")
    rows=[]
    for kind,t,d,v in groups(r["clocks"]["delayed"]):
        if kind not in ("all","direction","year","direction_year","month"):continue
        if kind=="all":prompt=all_["prompt"]
        elif kind=="direction":prompt=r["clocks"]["prompt"]["directions"][d]
        elif kind=="year":prompt=r["clocks"]["prompt"]["years"][t]
        elif kind=="direction_year":prompt=r["clocks"]["prompt"]["years_by_direction"][t][d]
        else:prompt=r["clocks"]["prompt"]["months"][t]
        rows.append([t,d,v["intended"],v["settled"],v["missing"],v["positives"],
                     *(number(x,2,True) for g0 in (v,prompt) for x in comp(g0,"fit8","coarse8"))])
    out.append(table(["Period","Direction","Intended","Valid","Missing","≥25","Delayed Δ","Lower","Upper","Prompt Δ","Lower","Upper"],rows))
    out.append("The two coarse policies left the warm seasonal forecast unchanged on both clocks. A finer coefficient grid reduced delayed loss by less than fitting, and slightly increased prompt loss versus coarse. Immediate fitted reselection lost to H=8 on the delayed clock but narrowly beat it on the prompt clock. These control paths appear in the tables regardless of which had lower loss.")
    out.append("The bounds hold the two original forecast paths fixed. For each missing direction-hour they use one common unknown binary outcome and add the smaller or larger paired loss difference. They can determine, reverse or leave unresolved the ordering on the full intended panel. The two directions share measurement conditions and release dates. The CSVs include directional results within every month, all 78 policy pairs and available-case denominators. [Scores](scores.csv) · [Pair contrasts and bounds](contrasts.csv) · [Primary bounds](bounds.csv) · [Endpoint witnesses](bounds_witness.csv.gz)")
    return out


def decision_section(r):
    out=["## Which shifts would have been selected",
        "The original month-start forecasts allocate exactly floor(H/10) observation shifts across H distinct intended hours, with at most one direction chosen per hour. The greatest unrounded probability wins. The previously registered hash breaks ties. Ranks are frozen before any observation settles. A covered event is a chosen direction-hour with at least 25 recorded pedestrian passages."]
    rows=[]
    for a in ARMS:
        row=[NAMES[a]]
        for c in CLOCKS:
            x=r["clocks"][c]["all"]["arms"][a]["schedule"]
            row.extend([x["shifts"],x["known_hits"],x["unknown"],f"{x['lower_hits']}–{x['upper_hits']}",number(x["forecast_expected_hits"],1)])
        rows.append(row)
    out.append(table(["Policy","Delayed shifts","Known hits","Unknown shifts","Possible hits","Σ issued p","Prompt shifts",
                      "Known hits","Unknown shifts","Possible hits","Σ issued p"],rows))
    pairs=[("fit8","coarse8"),("fit1","coarse1"),("fit8","fit1"),("coarse8","coarse1"),("fit8","base"),("coarse8","base"),
           ("fit8","bank"),("coarse8","bank"),("fit8","pair8")]
    rows=[]
    for c in CLOCKS:
        g=r["clocks"][c]["all"]
        for a,b in pairs:
            s=g["comparisons"][a+"_minus_"+b]["schedule"]
            rows.append([c,a+" − "+b,s["shared"],s["shared_unknown"],s["only_first"],s["only_second"],
                        s["first_only_unknown"],s["second_only_unknown"],s["known_difference"],s["lower"],s["upper"]])
    out.append(table(["Clock","Schedules","Shared","Shared unknown","First only","Second only","Unknown first only",
                      "Unknown second only","Known hit Δ","Full lower","Full upper"],rows))
    annual=[]
    for c in CLOCKS:
        z=r["clocks"][c]
        for year,direction,g in [(y,"both",g) for y,g in z["years"].items()]+[(y,d,g) for y,ds in z["years_by_direction"].items() for d,g in ds.items()]:
            a=g["arms"]["fit8"]["schedule"];b=g["arms"]["coarse8"]["schedule"];u=g["comparisons"]["fit8_minus_coarse8"]["schedule"]
            annual.append([c,year,direction,a["shifts"],b["shifts"],a["known_shifts"],a["known_hits"],b["known_hits"],u["shared"],u["known_difference"],u["lower"],u["upper"]])
    out.append(table(["Clock","Year","Direction","Fit8 shifts","Coarse8 shifts","Fit8 settled","Fit8 hits","Coarse8 hits","Shared","Known Δ","Lower","Upper"],annual))
    u=r["clocks"]["delayed"]["all"]["random_schedule"]
    out.append(f"A uniform feasible randomized plan would cover between {u['lower_expected_hits']:.2f} and {u['upper_expected_hits']:.2f} expected busy shifts over the full holdout. Model schedules share the same budget of {u['expected_shifts']:,.0f}. Positive paired hit differences favor the first schedule. Shared unknown slots cancel. The lower endpoint subtracts uncertain shifts unique to the second plan, and the upper includes uncertain shifts unique to the first. The sum of scheduled probabilities is a forecast. Staffing effects and monetary costs were unobserved. [Every selected shift](schedule.csv.gz) · [All allocation comparisons](allocation_contrasts.csv) · [Coverage by policy](allocations_by_policy.csv) · [Uniform schedule](uniform_allocation.csv)")
    rows=[]
    for c in CLOCKS:
        g=r["clocks"][c]["all"]
        for t in ("0.20","0.50","0.80"):
            a=g["arms"]["fit8"]["actions"][t]
            b=g["comparisons"]["fit8_minus_coarse8"]["actions"][t]
            rows.append([c,t,a["issued_alerts"],a["settled_alerts"],a["missing_alerts"],a["false_alarms"] if g["settled"] else "—",
                a["misses"] if g["settled"] else "—",b["issued_action_flips"],f"{b['on_y0']}/{b['on_y1']}",f"{b['off_y0']}/{b['off_y1']}",
                f"{b['on_missing']}/{b['off_missing']}",number(b["weighted_cost_difference"],2,True)])
    out.append(table(["Clock","Threshold","Fit8 alerts","Known alerts","Unknown alerts","False alarms","Misses","All switches vs coarse8",
                      "On, y=0/1","Off, y=0/1","Unknown on/off","Known cost Δ"],rows))
    for c in CLOCKS:
        x=r["clocks"][c]["all"];v=x["comparisons"]["fit8_minus_coarse8"]["actions"]
        if x["settled"]:
            shift_best=max(ARMS,key=lambda a:x["arms"][a]["schedule"]["known_hits"])
            out.append(f"The {c} fit8-minus-coarse8 illustrative alert-cost differences were {v['0.20']['weighted_cost_difference']:+.1f}, {v['0.50']['weighted_cost_difference']:+.1f}, and {v['0.80']['weighted_cost_difference']:+.1f} at the three thresholds. The most known busy shifts on this clock came from {NAMES[shift_best].lower()} ({x['arms'][shift_best]['schedule']['known_hits']:,} covered).")
    out.append("Threshold alerts use p ≥ t without a monthly capacity limit. The illustrative cost weights false alarms by t and misses by 1−t on valid outcomes. [Every threshold decision](decisions.csv) · [Paired threshold switches](action_switches.csv)")
    return out


def serialize(raw):
    return {k:compact(v) if isinstance(v,(list,dict)) else v for k,v in raw.items()}


def chronology():
    with gzip.open(HERE/"issues.jsonl.gz","rt") as f:
        events=[json.loads(line) for line in f]
    ori={(q["clock"],q["block"]):q for q in events if q["kind"]=="issue" and q["phase"]=="scored"}
    states=[];reviews=[];evidence=[];edits=[]
    for event in events:
        if event["phase"]=="warm":continue
        c,b=event["clock"],event["block"]
        for a in GATED:
            release=(event["release"] or {}).get(a) or {}
            progress=release.get("progress");review=release.get("review")
            if progress:
                start=ori[c,progress["origin"]];shadow=ori[c,progress["block_id"]]
                evidence.append(serialize(dict(clock=c,arm=a,origin_month=start["month"],shadow_issue_month=shadow["month"],
                    release_month=None if event["kind"]=="terminal" else event["month"],shadow_intended=release["row_count"],
                    shadow_settled=release["valid_count"],**progress)))
            if review:
                start=ori[c,review["origin"]];opening=start["arms"][a];rank=opening["ranking"]
                effective=ori[c,review["effective_issue_id"]]["month"] if review["installed"] else None
                reviews.append(serialize(dict(clock=c,arm=a,origin_month=start["month"],end_shadow_issue_month=ori[c,review["block_id"]]["month"],
                    release_month=None if event["kind"]=="terminal" else event["month"],effective_month=effective,
                    initial_history_valid=rank["history_valid_rows"],initial_history_gain=rank["incumbent_loss"]-rank["winner_loss"],
                    elapsed_to_next_service_blocks=review["effective_issue_id"]-review["origin"] if review["installed"] else None,
                    discarded_shadows=len(review["discarded_issue_ids"]),**review)))
                if review["installed"]:
                    edits.append(dict(clock=c,arm=a,origin_month=start["month"],month=effective,block=review["effective_issue_id"],
                        action=review["action"],old_id=review["incumbent_id"],old_coef=review["incumbent_coef"],new_id=review["nominee_id"],
                        new_coef=review["nominee_coef"],historical_gain=rank["incumbent_loss"]-rank["winner_loss"],
                        cumulative_fresh_gain=review["cumulative_gain"],fresh_panels=review["panels_used"],fresh_valid=review["cumulative_valid"]))
        if event["kind"]!="issue":continue
        th=event["history"]["through_month"];hist=f"{th//12:04d}-{th%12+1:02d}"
        for a in ARMS:
            info=event["arms"].get(a,{})
            ranking=info.get("ranking") or {}
            edit=info.get("immediate_edit")
            states.append(serialize(dict(clock=c,arm=a,block=b,month=event["month"],issue_time=event["issue_time"],
                through_released_month=hist,arrived_valid=event["history"]["valid"],pending_origins=event["pending_origins"],
                **{k:v for k,v in info.items() if k not in ("ranking","bank_weights","immediate_edit")},
                **{"ranking_"+k:v for k,v in ranking.items()},immediate_edit=edit)))
            if a=="immediate" and edit:
                edits.append(dict(clock=c,arm=a,origin_month=event["month"],month=event["month"],block=b,
                    action=edit["action"],old_id=edit["old_id"],old_coef=edit["old_coef"],new_id=edit["new_id"],
                    new_coef=edit["new_coef"],historical_gain=ranking["incumbent_loss"]-ranking["winner_loss"],cumulative_fresh_gain=None,
                    fresh_panels=0,fresh_valid=0))
    for c in CLOCKS:
        for a in GATED:
            ss=[v for v in states if v["clock"]==c and v["arm"]==a]
            ps=[v for v in evidence if v["clock"]==c and v["arm"]==a]
            rs=[v for v in reviews if v["clock"]==c and v["arm"]==a]
            assert sum(v.get("nominee_id") is not None for v in ss)==len(rs)
            assert sum(v.get("shadow_id") is not None for v in ss)==len(ps)
            assert sum(v["panels_used"] for v in rs)==sum(bool(v["used"]) for v in ps)
            assert sum(v["discarded_shadows"] for v in rs)==sum(bool(v["discarded"]) for v in ps)
    write("service.csv",states);write("reviews.csv",reviews,("clock","arm","origin","origin_month"))
    write("evidence.csv",evidence,("clock","arm","origin","block_id","used","discarded"))
    write("edits.csv",edits,("clock","arm","month","block","action"))
    return states,reviews,evidence,edits


def mechanism_section(states,reviews,evidence,edits,r):
    out=["## Which coefficients reached service",
      "Every policy used the same seasonal base and, where applicable, the same frozen warm anchor. At an available issue the search used the latest four released blocks. For each fitted tuple it tested derivative signs at −1 and +1, then bisected any interior root. The coarse grid searched ±0.5 and ±1, while the fine grid also admitted ±0.125 and ±0.25. The bank combined the fine-grid entries and empty using their fixed priors and four-block likelihoods."]
    cuts=read("commission.json")
    domain=read("domain.json");terms=domain["physical_terms"]
    def decode(i):
        if not i:return "empty"
        return " × ".join(domain["predicates"][j] for j in terms[i])
    for c in CLOCKS:
        cut=cuts[c]["fit8"];fixed=cuts[c]["fixed_fit"]
        out.append(f"On {c} release, commissioning from {cut['arrived_warm_valid_rows']:,} valid warm direction-hours gave signed-pair anchor ID {cut['anchor_id']}. The fixed warm fitted residual selected physical ID {fixed['selected_residual_id']} ({decode(fixed['selected_residual_id'])}) at coefficient {number(fixed['selected_residual_coef'],5,True)}. [Warm decisions and original scores](commission.json)")
    rows=[]
    for c in CLOCKS:
        for a in GATED:
            ss=[v for v in states if v["clock"]==c and v["arm"]==a];rs=[v for v in reviews if v["clock"]==c and v["arm"]==a]
            ee=[v for v in evidence if v["clock"]==c and v["arm"]==a];ed=[v for v in edits if v["clock"]==c and v["arm"]==a]
            rows.append([c,a,len(rs),sum(v["reason"]=="upper" for v in rs),sum(v["reason"]=="lower" for v in rs),
                sum(v["reason"]=="horizon" for v in rs),sum(v["reason"]=="terminal_censored" for v in rs),
                sum(v["terminal"] and v["qualified"] for v in rs),len(ed),sum(v["action"]=="refit" for v in ed),
                sum(v["used"] for v in ee),sum(v["discarded"] for v in ee),sum(bool(v.get("incumbent_id")) for v in ss)])
    out.append(table(["Clock","Policy","Opened/closed tests","Upper","Lower","H cap","Terminal censor","Terminal approvals",
                      "Installed","Same-tuple refits","Shadows used","Discarded","Residual months"],rows))
    if edits:
        show=[]
        for e in edits:
            if e["arm"] not in ("fit8","coarse8"):continue
            show.append([e["clock"],e["arm"],e["origin_month"],e["month"],e["action"],decode(e["new_id"]),
                number(e["new_coef"],5,True),number(e["historical_gain"],2,True),number(e["cumulative_fresh_gain"],2,True),
                e["fresh_panels"],e["fresh_valid"]])
        if show:out.append(table(["Clock","Policy","Nominated","First service","Action","New physical term","Coefficient",
                                  "Historical gain","Fresh gain","Fresh panels","Fresh valid"],show))
    follow=HERE/"review_service.csv"
    if follow.is_file():
        with follow.open() as f:operational=list(csv.DictReader(f))
        issued=[v for v in operational if v["arm"] in ("fit8","coarse8") and v["installed"].lower()=="true"]
        if issued:
            tab=[]
            for e in issued:
                tab.append([e["clock"],e["arm"],e["effective_month"],e["proposed_action"],e["service_months"],e["service_settled"],
                           number(float(e["validation_gain_nats"]),2,True),number(float(e["service_gain_nats"]),2,True) if int(e["service_settled"]) else "—",
                           number(float(e["suffix_gain_nats"]),2,True) if int(e["suffix_settled"]) else "—"])
            out.append(table(["Clock","Policy","First service","Edit","Months to next change","Subsequent settled rows",
                              "Validation gain","Actual gain before next edit","Gain if held to end"],tab))
    if all(not any(v["arm"]==a for v in reviews) for a in ("coarse8","coarse1")):
        out.append("No coarse policy opened a review on either clock. The fitted H=8 policy installed three weak negative triple coefficients per clock. Its first fill passed the positive likelihood boundary on the first fresh panel, then lost to the previous state over its first seven months of actual service. Later tests on each clock included a useful second change and a final December change that slightly increased loss in its only served month. Holding a fitted value fixed across fresh releases permitted evidence to accumulate, with eight already-issued comparison panels subsequently discarded on delayed feedback.")
    out.append("Positive historical gain measures selection on the four released blocks. Each fresh evidence update compares the frozen two correction functions at that month’s original base. Upper or lower crossing stops the test. Discarded overlapping shadows were issued and priced but supplied no subsequent decision evidence. An approval after the last issue has zero service. Neither an actual interaction nor its coefficient is identified by these station counts. [Every issued state and fitted value](service.csv) · [Closed reviews](reviews.csv) · [All used and discarded shadows](evidence.csv) · [Effective edits](edits.csv)")
    return out


def resource_section(costs):
    by={(v["clock"],v["arm"]):v for v in costs}
    out=["## Fitting, forecasting and scheduling costs"]
    rows=[]
    for c in CLOCKS:
        for a in (*GATED,"fixed_fit","immediate","bank"):
            v=by[c,a];counters=lambda k:v.get("head_scored_"+k,0)
            rows.append([c,a,counters("history_searches"),counters("ranked_representations"),counters("fit_physical_tuples"),
                counters("fit_derivative_evaluations"),counters("fit_bisect_steps"),counters("fit_lower_terms")+counters("fit_upper_terms"),
                counters("fit_interior_terms"),counters("bank_expert_case_rows"),counters("shadow_rows_issued"),
                counters("used_shadow_valid_rows"),counters("discarded_shadow_rows")])
    out.append(table(["Clock","Policy","Searches","Ranked representations","Tuple fits","Derivatives","Bisections","Boundary fits",
                      "Interior fits","Bank expert × rows","Original shadow rows","Used valid","Discarded rows"],rows))
    rows=[]
    for v in costs:
        a=v["arm"]
        rows.append([v["clock"],a,number(v["combined_warm_s"],3),number(v.get("first_scored_issue_s"),4),
            number(v["combined_issue_us"]),number(v["combined_release_us"]),f"{v['combined_peak_numeric_bound']:,}",
            f"{v.get('head_peak_group_workspace_bytes',0):,}",number(v["schedule_median_ns"]/1e6,2)])
    out.append(table(["Clock","Policy","Warm seconds","First scored head issue s","Issue µs/direction-hour",
                      "Release µs/direction-hour","Peak retained numeric bound B","Peak kernel workspace B","Schedule ms"],rows))
    for c in CLOCKS:
        x=by[c,"fit8"];q=by[c,"coarse8"];bank=by[c,"bank"];base=by[c,"base"]
        out.append(f"On {c} feedback, fitting with H=8 cost {x['combined_issue_us']:.3f} µs per intended direction-hour to issue, against {q['combined_issue_us']:.3f} for coarse H=8, {bank['combined_issue_us']:.3f} for the full bank and {base['combined_issue_us']:.3f} for seasonal. The shared schedule tie-key pass computed {x['schedule_shared_digests']:,} digests in {x['schedule_shared_median_ns']/1e6:.2f} ms.")
    out.append("Three chronological timing passes cover native heads. The three standalone calendars reproduced every issued value in three timed passes and a separate traced run. Head-plus-calendar figures sum the separate medians. First scored head issue includes warm commissioning; releases include terminal settlement. Retained numeric bounds add component peaks; fitted workspace, Python metadata, pending labels, overlapping shadows, bank arrays and separate traced peaks have distinct columns. Schedule time excludes label lookup and learning. Generating or serializing the original panels, feature arrays and audit files is outside these per-arm timings. [All 26 cost records](costs.csv) · [Head timing](timing.json) · [Native work](work.json) · [Allocation traces](allocations.json) · [Standalone calendar](base_costs.json) · [Schedule costs](schedule_costs.json) · [Audit storage](audit_storage.json)")
    return out


def interaction_exports(r):
    rows=[]
    for c in CLOCKS:
        for k,t,d,g in groups(r["clocks"][c]):
            def delta(a,b):return comp(g,a,b)[0]
            h8=delta("fit8","coarse8");h1=delta("fit1","coarse1")
            rows.append(dict(clock=c,group=k,period=t,direction=d,settled=g["settled"],
                 fit_minus_coarse_at_h8=h8,fit_minus_coarse_at_h1=h1,fit_h8_minus_h1=delta("fit8","fit1"),
                 coarse_h8_minus_h1=delta("coarse8","coarse1"),
                 difference_in_differences=(h8-h1) if h8 is not None else None))
    write("matched_horizons.csv",rows)


def main():
    r=read("results.json")
    if tuple(r["arms"])!=ARMS:raise ValueError("unexpected policy order")
    metric_exports(r);interaction_exports(r);costs=cost_exports(r);states,reviews,evidence,edits=chronology()
    out=scores_section(r)+decision_section(r)+mechanism_section(states,reviews,evidence,edits,r)+resource_section(costs)
    out.append("## Original evidence and reproduction")
    out.append("The matched H=1/H=8 differences and difference in differences are available by direction and period. Full-precision search and bank receipts contain every original eligible representation and weight. [Matched horizon contrasts](matched_horizons.csv) · [Search candidate losses](candidate_losses.csv.gz) · [Issued bank weights](bank_weights.csv.gz) · [Original issue probabilities and labels](panels.csv.gz)")
    extra=[(x,y) for x,y in (("review_service.csv","Historical, fresh and later gain"),("stage_service.csv","Released and discarded comparison stages"),
        ("state_runs.csv","Contiguous fitted-state runs"),("reproduction.json","Fresh-state numerical replay"),("verify.py","Independent public verifier")) if (HERE/x).is_file()]
    if extra:out.append(" · ".join(f"[{title}]({doc})" for doc,title in extra))
    out.append("From this directory, `python3 outcomes.py --directory .` reconstructs scores, schedules and bounds. Run `python3 base_costs.py --directory .` to benchmark native calendars and `python3 make_report.py` to regenerate the report and CSVs from the numerical receipts. [Execution receipt](execution_receipt.json) · [Model seal](implementation_lock.json) · [Source receipt](source/source_receipt.json)")
    (HERE/"RESULTS.md").write_text("\n\n".join(out)+"\n")


if __name__=="__main__":main()
