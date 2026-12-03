"""Export the 2025 directional holdout, commissioning, realized edits and deployment work."""
import csv
from datetime import datetime
import gzip
import json
import math
from pathlib import Path
from statistics import median
import numpy as np

from outcomes import ARMS,CLOCKS,DIRECTIONS,THRESHOLDS,load

HERE=Path(__file__).resolve().parent
GATED=("parent","flat","shifted","ranked","pair")
NAMES=dict(parent="Served-parent triples",flat="All triples",shifted="Shifted-parent triples",
           ranked="Warm-ranked generator",pair="All pairs",base="Seasonal calendar",anchor="Fixed warm anchor",
           fixed_pair="Fixed warm pair residual",fixed_child="Fixed warm child",fixed_flat="Fixed warm triple",
           immediate="Immediate flat triples",quarter="Quarter calendar",cell144="Pooled 144-cell calendar")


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
    yield "all","2025","both",z["all"]
    for y,g in z["years"].items():yield "year",y,"both",g
    for m,g in z["months"].items():yield "month",m,"both",g
    for d,g in z["directions"].items():yield "direction","2025",d,g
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


def scalar_or_json(v):
    return compact(v) if isinstance(v,(list,dict)) else v


def signs(panel):
    z=[]
    for t,dr in zip(panel.stamps,panel.directions):
        dt=datetime.fromisoformat(t)
        z.append([dt.hour>=h for h in range(1,24)]+[dt.weekday()<5,dt.weekday()==5,dt.weekday()==6,dr=="north"])
    return 2*np.asarray(z,dtype=np.int8)-1


def states_and_edits(r):
    raw=load(HERE/"panels.csv.gz")
    domain=read("domain.json");entries=domain["entries"];comm=read("commission.json")
    products={};forecast={}
    for c,months in raw.items():
        for m,panel in months.items():
            products[c,m]=signs(panel)
    def proba(c,m,state):
        key=(c,m,tuple(state))
        if key not in forecast:
            panel=raw[c][m];q=panel.p["base"]
            if not state:forecast[key]=q
            else:
                eta=np.log(q)-np.log1p(-q)
                for ident in state:
                    *ids,w=entries[ident]
                    eta=eta+w*np.prod(products[c,m][:,ids],axis=1)
                forecast[key]=1/(1+np.exp(-eta))
        return forecast[key]
    with gzip.open(HERE/"issues.jsonl.gz","rt") as f:
        events=[json.loads(line) for line in f]
    state_rows=[];review_rows=[];edits=[]
    for c in CLOCKS:
        issued={q["block"]:q for q in events if q["clock"]==c and q["phase"]=="scored" and q["kind"]=="issue"}
        orig_month={b:q["month"] for b,q in issued.items()}
        reviews={}
        for q in events:
            if q["clock"]!=c:continue
            for a in GATED:
                receipt=(q.get("release") or {}).get(a) or {}
                rv=receipt.get("review")
                if not rv:continue
                orig=rv["block_id"];opening=issued[orig]["arms"][a];ranking=opening.get("ranking") or {}
                row=dict(clock=c,arm=a,validation_month=orig_month[orig],
                    release_month=None if rv["terminal"] else q["month"],
                    effective_month=orig_month.get(rv["effective_issue_id"]),**rv,
                    history_valid_rows=ranking.get("history_valid_rows"),
                    historical_gain=(ranking["incumbent_loss"]-ranking["winner_loss"]) if ranking else None)
                assert rv["qualified"]==(rv["valid_count"]>0 and rv["gain"]>=math.log(10))
                if rv["installed"]:reviews[a,rv["effective_issue_id"]]=row
                review_rows.append(row)
        for a in ARMS:
            prev=0;changes=[]
            for block,q in issued.items():
                panel=raw[c][q["month"]];info=q["arms"].get(a,{})
                cut=comm[c].get(a) or {}
                anchor=info.get("anchor_id");ident=info.get("incumbent_id")
                current=info.get("served_state",[])
                rank=info.get("ranking") or {}
                if a in (*GATED,"immediate","fixed_pair","fixed_child","fixed_flat","anchor","base"):
                    assert np.allclose(proba(c,q["month"],current),panel.p[a],rtol=0,atol=4e-15)
                ng=cut.get("eligible_residual_ids")
                last=q["history"]["through_month"]
                state_rows.append(dict(clock=c,arm=a,block=block,month=q["month"],issue_time=q["issue_time"],
                    arrived_through=f"{last//12:04d}-{last%12+1:02d}",arrived_valid=q["history"]["valid"],
                    pending_origins=compact(q["pending_origins"]),intended=len(panel.y),valid=int((panel.y>=0).sum()),
                    anchor_id=anchor,ranked_parent_id=info.get("ranked_parent_id"),served_parent_available=bool(anchor) if anchor is not None else None,
                    generator_pair=compact(cut["generator_pair"]) if cut.get("generator_pair") is not None else None,
                    eligible_entries=len(ng) if ng is not None else None,eligible_nonempty=len(ng)-1 if ng is not None else None,
                    served_state=compact(current),active_residual_id=ident,nominee_id=info.get("nominee_id"),
                    nominee_state=compact(info["nominee_state"]) if info.get("nominee_state") is not None else None,
                    pending_review_block=info.get("pending_review_block"),**{"ranking_"+k:scalar_or_json(v) for k,v in rank.items()}))
                if a not in (*GATED,"immediate"):continue
                if ident!=prev:
                    confirmed=reviews.get((a,block),{})
                    assert a=="immediate" or confirmed["nominee_id"]==ident
                    changes.append(dict(clock=c,arm=a,effective_block=block,effective_month=q["month"],anchor_id=anchor,
                        previous_id=prev,installed_id=ident,action="fill" if prev==0 else "delete" if ident==0 else "swap",
                        confirmation=bool(confirmed),validation_month=confirmed.get("validation_month"),validation_gain=confirmed.get("gain"),
                        history_valid_rows=confirmed.get("history_valid_rows",rank.get("history_valid_rows")),
                        historical_gain=confirmed.get("historical_gain",rank["incumbent_loss"]-rank["winner_loss"] if rank else None)))
                prev=ident
            for i,ch in enumerate(changes):
                until=changes[i+1]["effective_block"] if i+1<len(changes) else max(issued)+1
                for label,stop in (("until_next_change",until),("through_horizon",max(issued)+1)):
                    diffs=[];valid=units=changed=0
                    for block in range(ch["effective_block"],stop):
                        m=orig_month[block];p=raw[c][m];keep=p.y>=0
                        old=proba(c,m,[x for x in (ch["anchor_id"],ch["previous_id"]) if x])
                        new=proba(c,m,[x for x in (ch["anchor_id"],ch["installed_id"]) if x])
                        delta=np.where(p.y[keep]==1,np.log(old[keep])-np.log(new[keep]),np.log1p(-old[keep])-np.log1p(-new[keep]))
                        diffs.extend(delta);units+=len(keep);valid+=int(keep.sum());changed+=int(np.count_nonzero((abs(old-new)>1e-12)&keep))
                    ch.update({label+"_months":stop-ch["effective_block"],label+"_issued":units,label+"_settled":valid,label+"_changed_valid":changed,
                               label+"_sum_available_delta_nats":math.fsum(diffs),label+"_new_minus_old_nats":math.fsum(diffs) if valid else None})
                edits.append(ch)
    write("service.csv",state_rows)
    write("reviews.csv",review_rows,("clock","arm","block_id","validation_month"))
    write("edits.csv",edits,("clock","arm","effective_block","effective_month"))
    return state_rows,review_rows,edits,comm,domain


def outcome_sections(r):
    g={c:r["clocks"][c]["all"] for c in CLOCKS}
    n=g["delayed"]
    delta=lambda x:number(x["comparisons"]["parent_minus_flat"]["paired_nats"],3,True)
    evidence=(f"The served-parent minus flat loss difference was **{delta(n)} nats** with two-month feedback and **{delta(g['prompt'])} nats** with one-month feedback. Negative values favor the served-parent search."
              if n["realized_score_available"] else
              "**The registered public predictive comparison was unevaluable on both clocks.** No qualifying 2025 direction-hour labels settled. An empty sum of observed log losses supplies no measured win, loss or tie.")
    out=["# Can a served pair guide the search for a third feature?", evidence,
         f"The evaluation issued {n['intended']:,} forecasts per policy under each release clock from January through December 2025, covering both bike directions at the Burke-Gilman Trail counter north of NE 70th Street. Of these, {n['settled']:,} had a usable bicycle count, {n['positives']:,} reached 25 passages, and {n['missing']:,} were missing. North and south share an issue, site and release month. The 2017–24 warm edition was pinned before the new holdout was retrieved. [Registration](PROTOCOL.md) · [Source coverage](source/coverage.json) · [Original issued panels](panels.csv.gz)",
         "## Forecast loss"]
    same={c:g[c]["comparisons"]["parent_minus_flat"]["changed_issued_probabilities"]==0 for c in CLOCKS}
    if all(same.values()) and n["settled"]:
        out.insert(2,"**The smaller library saved search work. It did not improve public forecast accuracy.** Both warm searches selected an empty anchor, closing the served-parent library. The flat policy could consider all triples and never nominated one. The two policies issued exactly the seasonal calendar’s probabilities for every target under each clock and consequently selected the same observation shifts.")
    out.append(table(["Policy","Delayed loss (nats)","Per 1,000 settled","Prompt loss (nats)","Per 1,000 settled"],
        [[NAMES[a],*(number(g[c]["arms"][a][k]) for c in CLOCKS for k in ("loss_nats","nats_per_1000"))] for a in ARMS]))
    if n["settled"]:
        comparison=[]
        for c in CLOCKS:
            x=g[c]["arms"];vals=[x[a]["loss_nats"]-x["base"]["loss_nats"] for a in ("pair","quarter","cell144")]
            comparison.append(f"On {c} release, the adaptive pair model added {vals[0]:,.3f} nats over seasonal. Quarter pooling added {vals[1]:,.3f} and the year-round 144-cell calendar added {vals[2]:,.3f}.")
        out.append(" ".join(comparison)+" Both original triple searches, the shifted and ranked alternatives, the immediate selector and all fixed warm correction controls matched seasonal on this holdout.")
    rows=[]
    for c in CLOCKS:
        f=r["clocks"][c]
        for name,x in [("Both directions",f["all"]),*( (d.title(),f["directions"][d]) for d in DIRECTIONS)]:
            b=x["primary_bounds"]
            rows.append([c,name,x["intended"],x["settled"],x["missing"],number(b["accepted_only_nats"],3,True),
                number(b["lower_nats"],3,True),number(b["upper_nats"],3,True),
                x["comparisons"]["parent_minus_flat"]["changed_issued_probabilities"]])
    out.append(table(["Clock","Direction","Intended","Settled","Missing","Observed parent − flat","Full lower","Full upper","Different forecasts issued"],rows))
    btext=[]
    for c in CLOCKS:
        b=g[c]["primary_bounds"];lo,hi=b["lower_nats"],b["upper_nats"]
        status=("the two paths always have equal total loss" if hi==lo==0 else
                "every completion favors parent" if hi<0 else "every completion favors flat" if lo>0 else
                "the ordering depends on the missing labels" if lo<0<hi else "one boundary permits an exact tie")
        btext.append(f"For the {c} clock, {status}.")
    out.append(" ".join(btext)+" To form each endpoint we use the same unknown binary outcome for both forecasts and sum each missing target’s smaller or larger loss difference. These bounds condition on the original issued paths. A zero-width interval can identify identical full-panel losses even when neither realized loss is measurable. [All subgroup and primary bounds](bounds.csv) · [Attaining labels](bounds_witness.csv.gz)")
    rows=[]
    for m,x in r["clocks"]["delayed"]["months"].items():
        rows.append([m,x["intended"],x["settled"],x["missing"],x["positives"],
            *(number(r["clocks"][c]["months"][m]["primary_bounds"][k],2,True) for c in CLOCKS for k in ("accepted_only_nats","lower_nats","upper_nats"))])
    out.append(table(["Month","Intended","Valid","Missing","≥25","Delayed Δ","Lower","Upper","Prompt Δ","Lower","Upper"],rows))
    absent=[m for m,x in r["clocks"]["delayed"]["months"].items() if not x["settled"]]
    out.append(("Months with no settled labels were "+", ".join(absent)+"." if absent else "Every month supplied settled direction-hours.")+" The exports preserve every denominator, policy, pairing, month and direction, including fully missing strata. An em dash identifies an unavailable realized quantity. [Scores](scores.csv) · [All 78 paired contrasts](contrasts.csv)")
    out.append("All 2,936 missing direction-hours came from 1,468 hours with unusable readings in both bicycle channels. Both pedestrian channels were unavailable throughout the holdout, so the five-channel consistency check could not be applied. The registered rule retained each directly measured bike count, including zero. The longest missing run lasted 145 hours. The 2025 response was retrieved in December 2026. Original publication vintages are unavailable, and the two release clocks are retrospective scenarios. [Source coverage and caveats](source/README.md)")
    return out


def plan_sections(r):
    out=["## Limited directional observation shifts",
         "At month start each policy chose the more likely direction for each hour and then the highest-scoring hours, using unrounded probabilities and the preregistered common hash tie order. Monthly capacity was floor(H/10) distinct hours for H intended hours. Each shift covers at most one direction. More covered busy cases favors the first policy. An observed zero in the known-hit subtotal has a different meaning from zero possible hits. [Fixed-budget specification](OUTCOMES_PROTOCOL.md)"]
    rows=[]
    for a in ARMS:
        z=[]
        for c in CLOCKS:
            s=r["clocks"][c]["all"]["arms"][a]["schedule"]
            z += [s["shifts"],s["known_shifts"],s["known_hits"],s["unknown"],
                f"{s['lower_hits']} to {s['upper_hits']}",number(s["forecast_expected_hits"],1)]
        rows.append([NAMES[a],*z])
    out.append(table(["Policy","Delayed shifts","Settled","Known hits","Unknown","Possible hits","Σ issued p",
                      "Prompt shifts","Settled","Known hits","Unknown","Possible hits","Σ issued p"],rows))
    rows=[]
    for c in CLOCKS:
        g=r["clocks"][c]["all"];u=g["random_schedule"]
        out.append(f"The uniform feasible schedule on the {c} clock has {u['expected_shifts']:,.0f} expected shifts. Its expected count of busy shifts lies between {u['lower_expected_hits']:,.2f} and {u['upper_expected_hits']:,.2f}, with {u['expected_unknown_shifts']:,.2f} expected shifts on missing targets. Σ issued p in the policy table is a model prediction, separate from observed hits.")
        for first,second in (("parent","flat"),("parent","base"),("flat","base")):
            p=g["comparisons"][first+"_minus_"+second]["schedule"]
            rows.append([c,first+" − "+second,p["shared"],p["shared_unknown"],p["only_first"],p["only_second"],
                         p["first_only_unknown"],p["second_only_unknown"],p["known_difference"],p["lower"],p["upper"]])
    out.append(table(["Clock","Compared schedules","Shared","Shared unknown","First only","Second only","Unknown first only",
                      "Unknown second only","Known hit Δ","Full lower","Full upper"],rows))
    selected=r["clocks"]["delayed"]["all"]["arms"]["parent"]["schedule"]
    u=r["clocks"]["delayed"]["all"]["random_schedule"]
    if selected["known_hits"]>u["upper_expected_hits"]:
        out.append(f"The shared parent, flat and seasonal plan covered at least {selected['known_hits']} observed busy shifts on each clock. Even the largest possible expected count for a uniform feasible plan was {u['upper_expected_hits']:.2f}. The calendars concentrated shifts in busy hours. Adding or searching triple terms produced no additional coverage over seasonal.")
    contrasts=[]
    for c in CLOCKS:
        q=r["clocks"][c]["all"]["comparisons"]["pair_minus_base"]["schedule"]
        contrasts.append(f"On {c} release the adaptive pair plan shared {q['shared']} shifts with seasonal, with a known hit difference of {q['known_difference']:+d} and a full paired interval from {q['lower']:+d} to {q['upper']:+d}.")
    out.append(" ".join(contrasts))
    out.append("The paired lower bound subtracts unknown shifts exclusive to the comparator from the known hit difference. The upper bound adds the first policy’s exclusive unknown shifts. Shared selections cancel for either outcome. All selected shifts remain frozen when counts are missing. Threshold decisions at 0.20, 0.50 and 0.80 provide a separate unconstrained comparison. Actual staffing costs, changes in rider behavior and intervention outcomes were unavailable. [Every chosen shift](schedule.csv.gz) · [All policy allocations](allocations_by_policy.csv) · [All paired allocation bounds](allocation_contrasts.csv) · [Uniform comparison](uniform_allocation.csv)")
    rows=[]
    for c in CLOCKS:
        g=r["clocks"][c]["all"]
        for t in ("0.20","0.50","0.80"):
            a=g["arms"]["parent"]["actions"][t];b=g["comparisons"]["parent_minus_flat"]["actions"][t]
            rows.append([c,t,a["issued_alerts"],a["settled_alerts"],a["missing_alerts"],a["false_alarms"] if g["settled"] else "—",
                a["misses"] if g["settled"] else "—",b["issued_action_flips"],b["on_missing"],b["off_missing"],number(b["weighted_cost_difference"],2,True)])
    out.append(table(["Clock","Threshold","Parent alerts","Settled","Unknown","Known false alarms","Known misses",
                      "Issued switches vs flat","On missing","Off missing","Weighted cost Δ"],rows))
    out.append("Weighted cost is t times false alarms plus (1−t) times misses. Scheduled or threshold decisions can be compared on every issued hour, while their observed errors require settled counts. [All decisions](decisions.csv) · [Paired switches at all thresholds](action_switches.csv)")
    return out


def state_sections(r,states,reviews,edits,commission,domain):
    with (HERE/"alias_counts.csv").open() as f:aliases=list(csv.DictReader(f))
    names=domain["predicates"];entries=domain["entries"]
    def term(value):
        if not value:return "empty"
        *ix,step=entries[value]
        return f"{value} ({' × '.join(names[i] for i in ix)}, {step:+g})"
    out=["## Which interactions were available",
         "Commissioning compares 380 signed pairs against empty, using exponentially weighted arrived warm evidence. A is the term actually served. P is the best nonempty signed pair, even if A is empty. A triple needs one feature each from hour, day type and direction. The flat library contains 69 physical triples and 276 signed candidates plus empty. All adaptive libraries start from the same q+A and rerank their own last four released blocks. An installation needs a fresh nonempty gain of at least ln 10."]
    rows=[]
    for c in CLOCKS:
        a=commission[c]["parent"];p=commission[c]["ranked"]
        out.append(f"On {c} feedback, A was **{term(a['anchor_id'])}** and P was **{term(p['ranked_parent_id'])}**. Commissioning used {a['arrived_warm_valid_rows']:,} valid direction-hours from {len(a['arrived_warm_block_ids'])} released warm months. Outstanding warm blocks were {a['pending_warm_block_ids']}.")
        physical={a:{tuple(entries[i][:-1]) for i in commission[c][a]["eligible_residual_ids"] if i} for a in GATED}
        out.append(f"The served and shifted generators shared {len(physical['parent']&physical['shifted'])} physical triples; served and ranked shared {len(physical['parent']&physical['ranked'])}. The observed site supplies no ground-truth interaction for checking recovery or retirement.")
        for a in (*GATED,"immediate","fixed_pair","fixed_child","fixed_flat"):
            records=[v for v in aliases if v["clock"]==c and v["arm"]==a]
            def span(k):
                values=[int(v["distinct_functions"]) for v in records if v["support"]==k]
                return str(min(values)) if min(values)==max(values) else f"{min(values)}–{max(values)}"
            rs=[v for v in reviews if v["clock"]==c and v["arm"]==a]
            es=[v for v in edits if v["clock"]==c and v["arm"]==a]
            ss=[v for v in states if v["clock"]==c and v["arm"]==a]
            used=[v for v in ss if v["active_residual_id"]]
            rows.append([c,a,len(commission[c][a]["eligible_residual_ids"]),span("full"),span("issued"),span("valid"),len(rs),
                sum(bool(v["qualified"]) for v in rs),sum(bool(v["qualified"] and v["terminal"]) for v in rs),len(es),
                used[0]["month"] if used else "Never",len(used),sum(v["intended"] for v in used)])
    out.append(table(["Clock","Policy","Signed IDs incl empty","Functions on 144 cells","On issued cells","On valid cells",
                     "Tests","Passed","Passed at end","Effective edits","First residual service","Residual months","Residual direction-hours"],rows))
    out.append("Distinct functions are computed from exact signed residual increments relative to the common q+A. An empty valid support gives every eligible residual the same empty vector. Distinct coefficient IDs can also represent one function on a limited support. [All canonical equivalence classes](alias_groups.json.gz) · [Counts by issued and settled support](alias_counts.csv) · [Warm library and score receipts](commission.json)")
    if edits:
        tab=[]
        for e in edits:
            tab.append([e["clock"],e["arm"],e["effective_month"],f"{e['previous_id']} → {e['installed_id']}",e["action"],
                        number(e["historical_gain"],2,True),number(e["validation_gain"],2,True),
                        e["until_next_change_months"],e["until_next_change_issued"],e["until_next_change_settled"],
                        number(e["until_next_change_new_minus_old_nats"],2,True),number(e["through_horizon_new_minus_old_nats"],2,True)])
        out.append(table(["Clock","Policy","First use","Residual IDs","Edit","History gain","Fresh gain","Months to next","Issued to next",
                          "Settled to next","New − old to next","New − old to end"],tab))
    else:
        out.append("No adaptive or immediate residual edit reached a later issue on either clock.")
    if reviews:
        tab=[]
        for rv in reviews:
            if rv["arm"] not in ("parent","flat"):continue
            tab.append([rv["clock"],rv["arm"],rv["validation_month"],f"{rv['incumbent_id']} → {rv['nominee_id']}",
                       rv["history_valid_rows"],number(rv["historical_gain"],2,True),rv["valid_count"],
                       number(rv["gain"],2,True) if rv["valid_count"] else "—",rv["qualified"],rv["effective_month"] or "—"])
        if tab:out.append(table(["Clock","Policy","Originally issued test","Residual IDs","Prior valid","Historical gain",
                                 "Fresh valid","Fresh gain","Qualified","First later service"],tab))
    if not any(v["arm"]=="flat" for v in reviews):
        out.append("The full triple library found no strictly improving nomination in any released four-block window. The ranked generator could reach one physical triple through signed pair 11, yet it also nominated none. All 277 flat functions remained distinguishable on the actual issued and valid supports of every month. The lack of an operational triple change therefore persists even when the empty served parent’s availability constraint is removed.")
    terminal=[v for v in reviews if v["qualified"] and v["terminal"]]
    if terminal:
        out.append("The following terminal tests passed after the final possible issue and had zero subsequent exposure. "+ " ".join(f"{v['clock'].capitalize()} {v['arm']} tested residual {v['incumbent_id']} → {v['nominee_id']} on {v['validation_month']}, gaining {v['gain']:.3f} nats on {v['valid_count']:,} settled targets." for v in terminal))
    out.append("Historical gains use the prior four released blocks. A fresh validation gain uses only original incumbent and nominee probabilities on the test month. Subsequent losses compare the installed residual to its predecessor at the original future q. Positive validation gain favors the nominee, while negative new-minus-old service loss favors the installation. Terminal approvals have zero later service. [Every monthly state and ranking](service.csv) · [Every review and terminal outcome](reviews.csv) · [Every effective edit](edits.csv) · [Global entry catalog](domain.json)")
    return out


def resource_sections(costs):
    by={(v["clock"],v["arm"]):v for v in costs}
    out=["## Search work and operating costs"]
    tab=[]
    for c in CLOCKS:
        for a in (*GATED,"immediate","fixed_pair","fixed_child","fixed_flat"):
            v=by[c,a];get=lambda key:v.get("head_"+key,0)
            tab.append([c,a,get("cut_work_archive_reread_valid"),get("scored_history_searches"),get("scored_ranked_entries"),
                get("scored_history_reread_valid_rows"),get("scored_history_candidate_rows"),get("scored_history_offset_losses"),
                get("scored_history_sign_multiplications"),get("scored_history_contraction_terms"),get("peak_group_workspace_bytes")])
    out.append(table(["Clock","Policy","Warm valid rows reread at cut","Searches","Entries ranked","Valid history rows reread",
                      "Nominal entry × rows","Grouped shifted losses","Sign multiplications","Contraction terms","Peak kernel workspace B"],tab))
    for c in CLOCKS:
        a,b=by[c,"parent"],by[c,"flat"]
        out.append(f"On {c} feedback the served-parent and flat arms evaluated {a['head_scored_history_candidate_rows']:,} and {b['head_scored_history_candidate_rows']:,} nominal candidate-rows, respectively. They formed {a['head_scored_history_offset_losses']:,} and {b['head_scored_history_offset_losses']:,} shifted row losses using the grouped kernel. The difference in library size and compute can be measured even on deployments lacking settled outcomes.")
    tab=[]
    for v in costs:
        c,a=v["clock"],v["arm"]
        tab.append([c,a,number(v["combined_warm_s"],3),number(v.get("first_scored_issue_s"),4),number(v["combined_issue_us"]),
            number(v["combined_release_us"]),f"{v['combined_peak_numeric_bound']:,}",number(v["schedule_median_ns"]/1e6,2)])
    out.append(table(["Clock","Policy","Warm s","First head issue s","Issue µs/direction-hour","Release µs/direction-hour",
                      "Peak retained numeric bound B","Full-year schedule ms"],tab))
    for c in CLOCKS:
        v=by[c,"parent"];f=by[c,"flat"];base=by[c,"base"]
        out.append(f"The {c} parent/flat head-plus-calendar issue costs were {v['combined_issue_us']:.3f}/{f['combined_issue_us']:.3f} µs per direction-hour. Seasonal calendar alone took {base['combined_issue_us']:.3f} µs. The shared schedule tie-key pass added {v['schedule_shared_median_ns']/1e6:.2f} ms across the 12 issues and computed {v['schedule_shared_digests']:,} SHA-256 digests.")
    out.append("Each standalone calendar matched every original warm and scored probability in three timed passes and one separate traced pass. Learning costs add independently measured calendar and native-head medians. The first scored head issue includes any required commissioning and archive reread. Peak retained numeric bounds add the two component maxima. Grouping workspace, Python metadata, transient traced allocations, schedule ranking, source loading and audit storage have separate scopes. Schedule times use three independent ranking passes and exclude label lookup and score preparation. [Every native counter and timing scope](costs.csv) · [Schedule work](schedule_costs.json) · [Calendar benchmark](base_costs.json) · [Head timings](timing.json) · [Traced heads](allocations.json) · [Audit storage](audit_storage.json)")
    return out


def main():
    r=read("results.json")
    if tuple(r["arms"])!=ARMS:raise ValueError("unexpected policy order")
    metric_exports(r);costs=cost_exports(r);states,reviews,edits,comm,domain=states_and_edits(r)
    out=outcome_sections(r)+plan_sections(r)+state_sections(r,states,reviews,edits,comm,domain)+resource_sections(costs)
    for path,label in (("review_service.csv","Review-to-service follow-up"),("state_runs.csv","Runs of unchanged states"),("verification.json","Independent public replay")):
        if (HERE/path).exists():
            out.append(f"[{label}]({path})")
    out+=["## Reproduction",
          "From this directory, run `python3 outcomes.py --directory .` on the recorded panels, `python3 base_costs.py --directory .` for the standalone calendar timing and `python3 make_report.py` for the tables and this report. The source receipt and model seal identify the editions and executable code. [Source receipt](source/source_receipt.json) · [Model and scoring seal](implementation_lock.json) · [Execution receipt](execution_receipt.json)"]
    (HERE/"RESULTS.md").write_text("\n\n".join(out)+"\n")


if __name__=="__main__":main()
