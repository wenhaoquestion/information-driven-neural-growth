"""Report the registered Burke-Gilman 2023–2024 directional holdout from frozen receipts."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import median


HERE=Path(__file__).resolve().parent
CLOCKS=("delayed","prompt")
DIRECTIONS=("north","south")
THRESHOLDS=("0.20","0.50","0.80")
ARMS=("separate","joint","strict","no_fallback","immediate","mixture","protected_two","mutable_one",
      "fixed","anchor","base","quarter","cell144")
GATED=("separate","joint","strict","no_fallback","protected_two","mutable_one")
LABEL={"separate":"Separate tests with fallback","joint":"Standard joint gate","strict":"Stricter joint gate",
       "no_fallback":"Separate tests without fallback","immediate":"Immediate mutable two","mixture":"50:50 mixture",
       "protected_two":"Protected two","mutable_one":"Mutable one","fixed":"Up to two fixed warm terms",
       "anchor":"Fixed warm anchor","base":"Seasonal calendar","quarter":"Quarter-smoothed calendar","cell144":"Pooled 144-cell calendar"}
FEATURES=[f"hour ≥ {h}" for h in range(1,24)]+["weekday","Saturday","Sunday","northbound"]
AXES=(0,)*23+(1,)*3+(2,)
PAIRS=[(i,j) for i in range(27) for j in range(i+1,27) if AXES[i]!=AXES[j]]
OFFSETS=(-1.,-.5,.5,1.)
assert len(PAIRS)==95



def read(name):
    return json.loads((HERE/name).read_text())


def entry(value):
    if value in ("",None):return "—"
    if value==0:return "empty"
    pair,offset=divmod(int(value)-1,4)
    i,j=PAIRS[pair]
    return f"{value} ({FEATURES[i]} × {FEATURES[j]}, {OFFSETS[offset]:+g})"


def number(x,n=3,signed=False):
    if x is None:
        return "—"
    if abs(x)<.5*10**(-n):
        x=0.
    return format(x,("+" if signed else "")+",."+str(n)+"f")


def table(head,rows):
    return "\n".join(["| "+" | ".join(head)+" |","| "+" | ".join("---" for _ in head)+" |",
                    *("| "+" | ".join(map(str,row))+" |" for row in rows)])


def csvout(name,rows,headers=()):
    keys=list(dict.fromkeys([*headers,*(k for row in rows for k in row)]))
    if not keys:raise ValueError("empty export "+name)
    with (HERE/name).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator="\n")
        w.writeheader(); w.writerows(rows)


def flatten_scalars(record,prefix=""):
    fields={}
    for k,v in record.items():
        key=prefix+k
        if isinstance(v,(int,float)) and not isinstance(v,bool):
            fields[key]=v
        elif isinstance(v,dict):
            fields.update(flatten_scalars(v,key+"_"))
    return fields


def audit_archive(sizes):
    totals=[]
    for name,info in sizes["files"].items():
        p=HERE/name
        stored=p.stat().st_size
        assert stored==info.get("gzip_bytes",info.get("plain_bytes"))
        decoded=stored
        if name.endswith(".gz"):
            with gzip.open(p,"rb") as h:
                decoded=sum(len(chunk) for chunk in iter(lambda:h.read(1<<20),b""))
            assert info["uncompressed_bytes"]==decoded
        totals.append([name,stored,decoded])
    return totals


def pair(g,a,b):
    if a==b:return 0.
    k=a+"_minus_"+b
    return g["comparisons"][k]["paired_nats"] if k in g["comparisons"] else -g["comparisons"][b+"_minus_"+a]["paired_nats"]


def comparison_phrase(v):
    if v==0:return "tied"
    return f"{'saved' if v<0 else 'lost'} {abs(v):,.3f} nats"


def encode_state(v):
    return None if v is None else json.dumps(list(v),separators=(",",":"))


def show_state(v):
    if v is None:return "—"
    return "+".join(map(str,v)) if v else "empty"


def head_costs(r,work,timing,base,allocation):
    rows=[]
    for c in CLOCKS:
        g=r["clocks"][c]["all"]
        units=g["intended"]
        stages=work["clocks"][c]
        for a in r["arms"]:
            mode=a if a in ("quarter","cell144") else "base"
            b=base["clocks"][c][mode]
            w=b["work"]
            row=dict(clock=c,arm=a,intended=units,settled=g["settled"],loss_nats=g["arms"][a]["loss_nats"],
                     calendar=mode,base_warm_s=b["median_warm_s"],base_issue_us=b["median_scored_issue_us_per_direction_hour"],
                     base_release_us=b["median_scored_release_us_per_direction_hour_including_terminal"],
                     base_state_bytes=w["state_count_array_bytes"],base_peak_with_pending_bytes=w["peak_total_retained_numeric_bytes"],
                     **{"base_"+k:v for k,v in b["traced_allocation"].items()})
            for phase in ("warm","scored","terminal"):
                row.update(flatten_scalars(w[phase],"base_"+phase+"_"))
            h=stages["after_terminal"]["arms"].get(a)
            warm=issue=release=0.
            if h:
                for k,v in h.items():
                    if isinstance(v,(int,float)) and not isinstance(v,bool):
                        row["head_"+k]=v
                    elif k in ("commission","warm","scored","cut_work","mixture_warm","mixture_scored"):
                        row.update(flatten_scalars(v,"head_"+k+"_"))
                if a=="mixture":
                    for part,receipt in h["components"].items():
                        standalone=stages["after_terminal"]["arms"][part]
                        for phase in ("warm","scored","cut_work"):
                            assert receipt[phase]==standalone[phase]
                    for phase in ("warm","scored","cut_work"):
                        for op,value in h[phase].items():
                            assert value==sum(part[phase][op] for part in h["components"].values())
                for at,stage in stages.items():
                    s=stage["arms"][a]
                    for k,v in s.items():
                        if isinstance(v,(int,float)) and not isinstance(v,bool) and ("byte" in k or "pending" in k or k=="anchor_id"):
                            row[at+"_"+k]=v
                clocks=[p["clocks"][c] for p in timing["passes"]]
                spans=[q["elapsed_ns"][a] for q in clocks]
                for operation in spans[0]:
                    row["native_"+operation+"_ns"]=median(v[operation] for v in spans)
                    row["native_"+operation+"_case_rows"]=clocks[0]["cases"][a].get(operation,0)
                warm=median(sum(q.get(k,0) for k in ("commission","warm_issue","warm_release")) for q in spans)/1e9
                issue=median(q.get("cut_issue",0)+q["scored_issue"] for q in spans)/(units*1000)
                release=median(q.get("scored_release",0)+q.get("terminal_release",0) for q in spans)/(units*1000)
                row["cut_issue_s"]=median(q.get("cut_issue",0) for q in spans)/1e9
                if "cut_commission_subset_ns" in clocks[0]:
                    row["cut_commission_subset_s"]=median(q["cut_commission_subset_ns"][a] for q in clocks)/1e9
                row["steady_issue_us"]=median(q["scored_issue"] for q in spans)/(1000*clocks[0]["cases"][a]["scored_issue"])
                for op,metrics in allocation["clock_mode_operations"][c][a].items():
                    row.update(flatten_scalars(metrics,"traced_"+op+"_"))
            required=a not in ("quarter","cell144","base")
            row.update(head_warm_s=warm,head_issue_us=issue,head_release_us=release,
                warm_component_sum_s=row["base_warm_s"]+(warm if required else 0),
                issue_component_sum_us=row["base_issue_us"]+(issue if required else 0),
                release_component_sum_us=row["base_release_us"]+(release if required else 0),
                component_peak_numeric_bytes_bound=row["base_peak_with_pending_bytes"]+
                (row.get("head_peak_state_array_bytes",0) if required else 0))
            rows.append(row)
    return rows


def strata(clock):
    yield "all","2023–2024","both",clock["all"]
    for year,g in sorted(clock["years"].items()):
        yield "year",year,"both",g
    for month,g in sorted(clock["months"].items()):
        yield "month",month,"both",g
    for d in DIRECTIONS:
        yield "direction","2023–2024",d,clock["directions"][d]
    for key,kind in (("years_by_direction","direction_year"),("months_by_direction","direction_month")):
        for period,dirs in sorted(clock[key].items()):
            for d in DIRECTIONS:
                yield kind,period,d,dirs[d]


def exports(r):
    scores=[];pairs=[];actions=[];switches=[];bounds=[]
    for c in CLOCKS:
        for kind,period,d,g in strata(r["clocks"][c]):
            common=dict(clock=c,group=kind,period=period,direction=d,
                        **{k:g[k] for k in ("intended","settled","missing","positives","negatives")})
            assert g["intended"]==g["settled"]+g["missing"] and g["settled"]==g["positives"]+g["negatives"]
            for a in ARMS:
                v=g["arms"][a]
                scores.append(dict(**common,arm=a,loss_nats=v["loss_nats"],nats_per_1000=v["nats_per_1000"],
                                   separate_minus_arm_nats=pair(g,"separate",a)))
                for th,t in v["actions"].items():
                    assert t["alerts"]+t["missing_alerts"]==t["issued_alerts"]
                    actions.append(dict(**common,arm=a,threshold=th,**t))
            for k,v in g["comparisons"].items():
                a,b=k.split("_minus_")
                pairs.append(dict(**common,a=a,b=b,loss_a=g["arms"][a]["loss_nats"],loss_b=g["arms"][b]["loss_nats"],
                                   **{key:z for key,z in v.items() if key!="actions"}))
                for th,t in v["actions"].items():
                    switches.append(dict(**common,a=a,b=b,threshold=th,**t))
            interval=g["primary_bounds"]
            bounds.append(dict(**common,accepted_only_nats=interval["accepted_only_nats"],**interval["free"]))
    assert tuple(map(len,(scores,pairs,actions,switches,bounds)))==(2106,12636,6318,37908,162)
    return scores,pairs,actions,switches,bounds


def side_result(lo,hi):
    if lo>0:return "Joint lower for every completion"
    if hi<0:return "Separate lower for every completion"
    if lo==hi==0:return "Exact tie"
    if lo<0<hi:return "Either could be lower"
    return "Tie is possible"


def loss_sections(r):
    out=["# Testing removals and additions separately on the Burke-Gilman Trail"]
    overall={c:r["clocks"][c]["all"] for c in CLOCKS};g=overall["delayed"]
    delta={c:pair(v,"separate","joint") for c,v in overall.items()}
    compared=lambda x:"tied with the standard joint gate" if x==0 else comparison_phrase(x)+" against the standard joint gate"
    out.append(f"On the registered delayed clock, the separate test with deletion fallback {compared(delta['delayed'])} over {g['settled']:,} settled direction-hours. On the prompt clock it {compared(delta['prompt'])}. Lower cumulative natural-log loss is better. [Registration](PROTOCOL.md) · [Official outcomes](results.json)")
    delayed=overall["delayed"]["primary_bounds"]["free"]
    prompt=overall["prompt"]["primary_bounds"]["free"]
    out.append(f"Across all completions of the missing directional labels, delayed separate-minus-joint loss lies between {number(delayed['lower_nats'],3,True)} and {number(delayed['upper_nats'],3,True)} nats. Its sign favors the standard gate throughout. Prompt bounds span {number(prompt['lower_nats'],3,True)} to {number(prompt['upper_nats'],3,True)} nats, so either gate could have lower full-panel loss. The seasonal calendar tied the two warm-selected controls for the lowest observed loss on both clocks.")
    out.append(f"The City counter north of NE 70th Street supplied direction-specific bicycle counts. The event was at least 25 recorded bicycle passages in the target direction in one hour. Models warmed on January 2017 through December 2022. The January 2023 through December 2024 holdout contained {g['intended']:,} issued direction-hours, {g['positives']:,} settled busy cases, {g['negatives']:,} settled cases below 25, and {g['missing']:,} missing labels. Each local month was issued in full before outcomes or label availability were used. Pedestrian counts enter source quality checks. Each forecast uses calendar, direction and feedback from earlier releases. The delayed clock releases a month’s observations two month-starts later, and the prompt clock releases them one month-start later. [Source rules](source/PROTOCOL.md)")
    out.append("## Loss by policy, direction and period")
    out.append("North and south are paired observations from the same counter and release month. The pooled contrast sums their losses. Both directions share an issue and a release, so they do not provide independent replications. Negative signed differences favor the separate gate with fallback. Fixed controls select once at the warm cut, immediate mutates without a fresh test, and the fixed 50:50 probability mixture serves and updates both gated constituent paths.")
    rows=[]
    for a in ARMS:
        vals=[x for c in CLOCKS for x in (number(overall[c]["arms"][a]["loss_nats"]),
             number(overall[c]["arms"][a]["nats_per_1000"]),number(pair(overall[c],"separate",a),3,True))]
        rows.append([LABEL[a],*vals])
    out.append(table(["Policy","Delayed loss","Per 1,000 valid","Separate Δ","Prompt loss","Per 1,000 valid","Separate Δ"],rows))
    rows=[]
    for name,group in [("All target hours","all"),("Northbound","north"),("Southbound","south"),("2023","2023"),("2024","2024")]:
        data={}
        for c in CLOCKS:
            x=r["clocks"][c]
            data[c]=x["all"] if group=="all" else x["directions"][group] if group in DIRECTIONS else x["years"][group]
        rows.append([name,data["delayed"]["settled"],data["delayed"]["missing"],data["delayed"]["positives"],*(
            number(pair(data[c],"separate",a),3,True) for c in CLOCKS for a in ("joint","strict","no_fallback"))])
    out.append(table(["Stratum","Valid","Missing","≥25","Delayed Δ joint","Δ stricter joint","Δ no fallback",
                      "Prompt Δ joint","Δ stricter joint","Δ no fallback"],rows))
    rows=[]
    for m in sorted(r["clocks"]["delayed"]["months"]):
        x=r["clocks"]["delayed"]["months"][m]
        rows.append([m,x["settled"],x["missing"],*(number(pair(v,"separate","joint"),3,True) for c in CLOCKS for v in (
            r["clocks"][c]["months"][m],r["clocks"][c]["months_by_direction"][m]["north"],
            r["clocks"][c]["months_by_direction"][m]["south"]))])
    out.append(table(["Month","Valid","Missing","Delayed Δ joint","North","South","Prompt Δ joint","North","South"],rows))
    out.append("The primary gates tied throughout 2023 under both release schedules. The aggregate adverse differences arose in 2024 and were larger northbound. The stricter joint gate issued the same probabilities as the standard gate on every target. The two individual mixture constituents also issued the same probabilities as their mixture throughout, while the mixture maintained and priced both independent learners.")
    out.append("The underlying tables retain all 13 policies and all 78 pairwise comparisons for the whole holdout, each year and month, and their direction-specific strata. Undefined valid-case rates are blank. [Policy scores](scores.csv) · [All paired losses](contrasts.csv)")
    return out


def bound_sections(r,rows):
    out=["## Missing-label bounds on separate minus joint",
         "On each unsettled direction-hour the two issued policies share the same unknown label. For each possible label, subtract joint loss from separate loss. An unrestricted full-panel lower bound adds the smaller difference to the accepted-label total, and the upper bound adds the larger difference. The endpoints are sharp over all completions allowed by this assumption. North and south remain separate target labels issued and released as a pair. No missing label is used to train a policy."]
    show=[]
    for v in rows:
        if v["group"] not in ("all","direction","year"):continue
        lo=v["lower_nats"];hi=v["upper_nats"]
        show.append([v["clock"],v["period"],v["direction"],v["intended"],v["missing"],number(v["accepted_only_nats"],3,True),
                    number(lo,3,True),number(hi,3,True),side_result(lo,hi)])
    out.append(table(["Clock","Period","Direction","Issued","Missing","Accepted Δ","Full lower Δ","Full upper Δ","Ordering"],show))
    out.append("The bound ledger covers direction-by-month and direction-by-year strata as well as both directions together. Its witness gives the minimizing and maximizing choices for every missing label. [All bounds](bounds.csv) · [Missing-hour witnesses](bounds_witness.csv.gz)")
    return out


def decision_sections(r):
    out=["## Decisions at the three thresholds","An alert is an issued probability at least t. The illustrative cost weights each false alarm by t and each miss by (1−t). The switch directions below are for separate-with-fallback compared with the standard joint gate. Counts of missed busy cases and false alarms require a known directional outcome."]
    show=[]
    for c in CLOCKS:
        g=r["clocks"][c]["all"]
        for t in THRESHOLDS:
            a=g["arms"]["separate"]["actions"][t];z=g["comparisons"]["separate_minus_joint"]["actions"][t]
            show.append([c,t,a["issued_alerts"],a["alerts"],a["missing_alerts"],a["false_alarms"],a["misses"],
                         z["action_flips"],f"{z['on_y0']} / {z['on_y1']}",f"{z['off_y0']} / {z['off_y1']}",
                         f"{z['on_missing']} / {z['off_missing']}",number(z["weighted_cost_difference"],2,True)])
    out.append(table(["Clock","t","Issued alerts","Valid alerts","Missing alerts","False alarms","Misses","Valid switches",
                      "On y=0 / 1","Off y=0 / 1","Missing on / off","Cost Δ"],show))
    out.append("The separate gate’s illustrative alert cost was higher at all three thresholds on delayed release. The prompt gate saved 3.0 cost units at 0.20 and 0.6 at 0.80, while adding 51.5 at 0.50. December 2024 alert choices are observable even though none of its outcomes settled.")
    out.append("Action receipts preserve every threshold, arm and policy pair by direction and time period, including issued decisions on missing labels. Monetary or intervention costs were unobserved. [All threshold decisions](decisions.csv) · [All paired switches](action_switches.csv)")
    return out


def transition(before,after):
    removed=sorted(set(before)-set(after))
    added=sorted(set(after)-set(before))
    if max(len(added),len(removed))>1:
        raise ValueError("More than one edit between consecutive serviced states")
    old=next(iter(removed),None)
    new=next(iter(added),None)
    if old is None:
        action="insert" if new is not None else "unchanged"
    elif new is None:
        action="delete"
    elif (old-1)//4!=(new-1)//4:
        action="replace_pair"
    else:
        action="reverse_sign" if OFFSETS[(old-1)%4]*OFFSETS[(new-1)%4]<0 else "change_magnitude"
    return action,old,new


def serialize(record):
    return {k:json.dumps(v,separators=(",",":")) if isinstance(v,(list,dict,tuple)) else v for k,v in record.items()}


def state_exports(r):
    states=[];edits=[];reviews=[]
    previous={}; retired=set(); confirmed={}
    with gzip.open(HERE/"issues.jsonl.gz","rt") as f:
        for line in f:
            q=json.loads(line)
            c=q["clock"]
            if q["phase"]=="warm":continue
            for a in GATED:
                settled=q["release"].get(a)
                rev=settled and settled.get("review")
                if not rev:continue
                s,k,t=(rev[z] for z in ("incumbent_state","cut_state","challenger_state"))
                assert k==sorted(set(s)&set(t)) and math.isclose(rev["gain_st"],rev["gain_sk"]+rev["gain_kt"],abs_tol=1e-9)
                assert rev["decision_state"]=={"S":s,"K":k,"T":t}[rev["decision_branch"]]
                assert (rev["decision_branch"]!="S")==rev["qualified"]
                assert rev["installed"]==(rev["qualified"] and not rev["terminal"])
                if rev["installed"]:
                    confirmed[c,a,rev["effective_issue_id"]]=rev
                    assert rev["installed_state"]==rev["decision_state"]
                block=rev["block_id"]
                date=lambda b:f"{2017+b//12:04d}-{b%12+1:02d}"
                eligible=rev["valid_count"]>0
                replacement=rev["proposed_action"]=="replace"
                pass_standard=eligible and rev["gain_st"]>=math.log(10)
                pass_strict=eligible and rev["gain_st"]>=(math.log(20) if replacement else math.log(10))
                pass_increment=pass_strict and (not replacement or rev["gain_kt"]>=math.log(10))
                fallback=eligible and replacement and rev["gain_sk"]>=math.log(20)
                reviews.append(serialize(dict(clock=c,arm=a,validation_month=date(block),
                    same_test_standard_choice="T" if pass_standard else "S",
                    same_test_strict_choice="T" if pass_strict else "S",
                    same_test_no_fallback_choice="T" if pass_increment else "S",
                    same_test_separate_choice="T" if pass_increment else "K" if fallback else "S",release_block=q["block"],terminal=rev["terminal"],
                    release_month=None if rev["terminal"] else q["month"],
                    effective_month=date(rev["effective_issue_id"]) if rev["installed"] else None,
                    jointly_passed=rev["valid_count"]>0 and rev["gain_st"]>=rev["threshold"],
                    proposed_new_id_rejected=rev["added_id"] is not None and rev["decision_branch"]!="T",
                    proposed_new_id_unserved=rev["added_id"] is not None and (not rev["installed"] or rev["decision_branch"]!="T"),
                    **{k:v for k,v in rev.items() if k!="terminal"})))
            if q["kind"]!="issue":continue
            g=r["clocks"][c]["months"][q["month"]]
            for a in ARMS:
                ir=q["arms"].get(a,{})
                state=ir.get("served_state",[]) if a!="mixture" else None
                anchor=ir.get("anchor_id")
                if state is not None:
                    assert sorted(state)==state and len(state)==len({(v-1)//4 for v in state})
                nominee=ir.get("nominee_state"); rank=ir.get("ranking") or {}
                cut=sorted(set(state)&set(nominee)) if nominee is not None else None
                if "cut_state" in ir:assert ir["cut_state"]==cut
                comp=ir.get("components",{})
                for name,branch in comp.items():assert branch==q["arms"][name]
                first=q["history"]["through_month"]
                common=dict(clock=c,arm=a,block=q["block"],month=q["month"],issue_time=q["issue_time"],
                    intended=g["intended"],settled=g["settled"],missing=g["missing"],anchor_id=anchor)
                states.append(dict(**common,released_through=f"{first//12:04d}-{first%12+1:02d}",valid_labels_arrived=q["history"]["valid"],
                    served_state=encode_state(state),active_terms=len(state) if state is not None else None,
                    nominee_state=encode_state(nominee),cut_state=encode_state(cut),pending_review_block=ir.get("pending_review_block"),
                    historical_blocks=encode_state(rank.get("history_block_ids")),historical_valid_rows=rank.get("history_valid_rows"),
                    unique_neighbors=rank.get("neighborhood_size"),ranking_from=encode_state(rank.get("incumbent_state")),
                    ranking_winner=encode_state(rank.get("winner_state")),ranking_incumbent_loss=rank.get("incumbent_loss"),
                    ranking_winner_loss=rank.get("winner_loss"),ranking_strict_improvement=rank.get("strict"),
                    mixture_protected=encode_state(comp.get("protected_two",{}).get("served_state")),
                    mixture_mutable=encode_state(comp.get("mutable_one",{}).get("served_state")),
                    mixture_path_terms=sum(len(v["served_state"]) for v in comp.values()) if comp else None))
                if a not in (*GATED,"immediate"):continue
                old=previous.get((c,a),[anchor] if anchor else [])
                previous[c,a]=state
                action,removed,added=transition(old,state)
                if action=="unchanged":continue
                review=confirmed.get((c,a,q["block"]),{})
                assert a=="immediate" or review["installed_state"]==state
                e=dict(**common,actual_edit=action,old_state=encode_state(old),new_state=encode_state(state),
                       removed_id=removed,added_id=added,removed_term=entry(removed),added_term=entry(added),
                       cause=review.get("cause","immediate"),decision_branch=review.get("decision_branch"),
                       proposed_action=review.get("proposed_action"),proposed_state=encode_state(review.get("challenger_state")),
                       retired_original_entry=removed is not None and removed==anchor,restored_original_entry=added is not None and added==anchor,
                       reacquired_removed_entry=added is not None and (c,a,added) in retired,
                       validation_block=review.get("block_id"),validation_valid=review.get("valid_count"),
                       gain_st=review.get("gain_st"),gain_sk=review.get("gain_sk"),gain_kt=review.get("gain_kt"),
                       replicated_in_mixture=a in ("protected_two","mutable_one"))
                details=r["clocks"][c]["attribution"]["by_arm"][a]["installations"]
                outcome=next(v for v in details if v["effective_issue_id"]==q["block"])
                for interval in ("until_next_change","through_horizon"):
                    e.update({interval+"_"+k:v for k,v in outcome[interval].items()
                              if not isinstance(v,(dict,list,tuple))})
                if removed is not None:retired.add((c,a,removed))
                edits.append(e)
    assert len(states)==2*24*len(ARMS)
    assert sum(bool(v["installed"]) for v in reviews)==sum(v["arm"] in GATED for v in edits)
    return states,edits,reviews


def structure_sections(r,states,edits,reviews):
    out=["## What the gates actually installed",
        "The search dictionary contains 95 pairs across hour, day type and direction, four signed offsets per pair and one empty state. The seasonal base smooths the same month’s labels toward the pooled probability for its hour, day type and direction, with 32 pseudo-observations. Each nomination freezes the incumbent S, the proposed one-edit state T and their intersection K. A replacement on the same physical pair with a different signed offset removes the whole pair from K. All three gains use losses on the same original valid rows. The ordinary joint gate requires a gain of ln 10 for T. The stricter joint gate uses ln 20 for replacements. Both separate gates require replacement gains of at least ln 20 for T versus S and ln 10 for T versus K. If that fails, only the fallback policy can install K, when removing the displaced term gains at least ln 20. Insertions and deletions retain ln 10 for every tested gate."]
    show=[]
    for c in CLOCKS:
        for a in (*GATED,"immediate"):
            rs=[v for v in reviews if v["clock"]==c and v["arm"]==a]
            es=[v for v in edits if v["clock"]==c and v["arm"]==a]
            ss=[v for v in states if v["clock"]==c and v["arm"]==a]
            v=lambda key,val:sum(z[key]==val for z in rs)
            show.append([c,LABEL[a],entry(ss[0]["anchor_id"]),len(rs),v("proposed_action","replace"),v("decision_branch","S"),
                v("decision_branch","T"),v("decision_branch","K"),sum(bool(z["qualified"] and z["terminal"]) for z in rs),
                len(es),sum(z["cause"]=="fallback" for z in es),sum(z["active_terms"]==2 for z in ss)])
    out.append(table(["Clock","Policy","Initial anchor","Reviews","Replacements proposed","Keep S","Approve T","Approve K",
                      "Passed at end","Edits later served","Fallback deletions served","Months with two terms"],show))
    for c in CLOCKS:
        matched=[v for v in reviews if v["clock"]==c and v["arm"]=="separate" and v["proposed_action"]=="replace"]
        joint_t=sum(v["same_test_standard_choice"]=="T" for v in matched)
        strict_t=sum(v["same_test_strict_choice"]=="T" for v in matched)
        rejected=sum(v["same_test_strict_choice"]=="T" and v["same_test_no_fallback_choice"]=="S" for v in matched)
        fallback=sum(v["decision_branch"]=="K" for v in matched)
        out.append(f"On the {c} clock, the separate gate tested {len(matched)} replacements. Applying the standard and stricter joint thresholds to those same frozen comparisons would approve T on {joint_t} and {strict_t}, respectively. The incremental test rejected {rejected} of the stricter joint approvals. Fallback approvals of K numbered {fallback}. This comparison isolates the test on a common nomination. The operational baselines rerank their own subsequent histories as their states diverge.")
    show=[]
    for v in reviews:
        if v["arm"]!="separate" or v["proposed_action"]!="replace":continue
        show.append([v["clock"],v["validation_month"],v["incumbent_state"],v["cut_state"],v["challenger_state"],v["valid_count"],
                    number(v["gain_st"],2,True),number(v["gain_sk"],2,True),number(v["gain_kt"],2,True),
                    v["decision_branch"],v["cause"],v["effective_month"] or "—"])
    if show:
        out.append(table(["Clock","Test month","S","K","T","Valid","S to T gain","S to K gain","K to T gain","Choice","Reason","First service"],show))
    else:
        out.append("The separate gate evaluated no proposed replacements on either clock.")
    show=[]
    for v in edits:
        if v["arm"] not in ("separate","joint"):continue
        show.append([v["clock"],LABEL[v["arm"]],v["month"],v["actual_edit"],v["cause"],v["old_state"],v["new_state"],
                     v["until_next_change_valid"],number(v["until_next_change_new_minus_old_nats"],2,True),
                     number(v["through_horizon_new_minus_old_nats"],2,True)])
    if show:
        out.append(table(["Clock","Gate","First service","Effective edit","Reason","Old IDs","Installed IDs",
                          "Valid before next edit","New − old until next","New − old through end"],show))
    else:
        out.append("Neither primary gate served a change from its commissioned anchor during either replay.")
    telescope=[]
    for c in CLOCKS:
        i=r["clocks"][c]["attribution"]["primary_identity"]
        telescope.append([c,number(i["separate_suffix_nats"],3,True),number(i["joint_suffix_nats"],3,True),
                          number(i["suffix_contribution_nats"],3,True),number(i["observed_separate_minus_joint_nats"],3,True)])
    out.append(table(["Clock","Separate edits vs anchor","Joint edits vs anchor","Difference of edit sums","Observed separate − joint"],telescope))
    fallbacks=[e for e in edits if e["arm"]=="separate" and e["cause"]=="fallback"]
    for c in CLOCKS:
        taken=[e for e in fallbacks if e["clock"]==c]
        sentences=[]
        for e in taken:
            label=e["month"]
            if e["until_next_change_valid"]==0:
                sentences.append(f"The {label} fallback had zero valid later direction-hours before the horizon.")
            else:
                sentences.append(f"The deletion first served in {label} had gained {e['gain_sk']:.2f} nats on its validation block, while adding the proposed term to K had gained {e['gain_kt']:+.2f}. Against keeping the old state, the deletion {comparison_phrase(e['until_next_change_new_minus_old_nats'])} over its next {e['until_next_change_valid']:,} valid direction-hours.")
        if sentences:out.append(f"**{c.capitalize()} fallback outcomes.** "+" ".join(sentences))
    out.append("Each prospective validation gain is positive when the challenger is better. The later service columns use the opposite sign and compare the effective new state with its predecessor at the original future calendar probabilities. Summing the full-suffix differences across a policy’s sequence of edits recovers its realized difference against the fixed warm anchor. A terminal qualification has no later service. The station records do not identify a true interaction, an interaction’s retirement date or a causal effect. [Issued states and nominations](service.csv) · [Every validation and branch](reviews.csv) · [Effective edits and later exposure](edits.csv) · [Interaction dictionary](domain.json)")
    return out


def coverage_section(src):
    out=["## What the measured counts cover"]
    show=[]
    for phase in ("warm","deployment"):
        phase_data=src["phases"][phase]
        hrs=phase_data["hours"]
        for d in DIRECTIONS:
            v=phase_data[d]
            zeros=src["run_summary"][phase][d]["observed_zero"]["longest"]
            gaps=src["run_summary"][phase][d]["missing"]["longest"]
            show.append([phase,d,v["intended"],v.get("settled",0),v.get("positive",0),v.get("explicit_zero",0),
                v.get("missing",0),hrs.get("both_missing",0),hrs.get(d+"_only",0),
                zeros["hours"] if zeros else 0,gaps["hours"] if gaps else 0])
    out.append(table(["Period","Direction","Issued","Settled","Busy","Explicit zeros","Missing","Both missing hours",
                     "Only this direction valid","Longest zero run h","Longest missing run h"],show))
    held=src["phases"]["deployment"]
    absent=held["north"].get("absent",0); invalid=held["north"].get("invalid_bike_direction",0)
    entire=[k for k,x in src["months"].items() if k>="2023" and x["north"].get("settled",0)==x["south"].get("settled",0)==0]
    out.append(f"Both directional bike counts were missing in the same {held['hours'].get('both_missing',0):,} physical hours. Of these, {absent:,} lacked a source row and {invalid:,} had unusable bicycle-channel values. The following months contained no valid directional outcomes: {', '.join(entire) if entire else 'none'}. The holdout contained {held['hours'].get('complete_five_numeric',0):,} hours with all five numeric channels, restricting the all-component consistency check. The two directions were scored wherever their own bicycle counts were valid.")
    out.append("The source rule preserves directly observed nonnegative bicycle counts independently by direction. Exact repeated records collapse. An hour with conflicting records, a non-hourly sibling or a mismatch between a complete numeric total and its four components contributes neither label. The replay excludes ambiguous and nonexistent Seattle wall hours and retains forecasts for all other hours, including source gaps. An explicit zero supplies a valid below-threshold case. Its status as a sensor reading leaves actual traffic uncertain during long zero runs. The City archive provides retrospective observations, while the experiments impose one- and two-month release schedules. [Source documentation](source/README.md) · [Coverage and run lengths](source/coverage.json) · [Reason for each direction-hour](source/direction_reasons.csv.gz)")
    return out


def resource_section(rows,archive):
    out=["## Work and retained memory"]
    lookup={(v["clock"],v["arm"]):v for v in rows}
    show=[]
    for c in CLOCKS:
        for a in ARMS:
            v=lookup[c,a]
            show.append([c,LABEL[a],number(v["warm_component_sum_s"]),number(v.get("cut_issue_s"),4),
                number(v["issue_component_sum_us"]),number(v.get("steady_issue_us")),number(v["release_component_sum_us"]),
                f"{v['component_peak_numeric_bytes_bound']:,}"])
    out.append(table(["Clock","Policy","Warm s","First scored head issue s","All issue µs/direction-hour",
                     "Later head issue µs/direction-hour","Release µs/direction-hour","Peak numeric bound B"],show))
    out.append("The timing columns use three native replays. Warm time covers construction, warm issues and release of their labels. January 2023 head issue includes warm commissioning and any required archive reread. All-issue time includes that first issue. Release time includes terminal settlement. The head uses precomputed signs and the common seasonal probability. Head-plus-calendar totals add independently measured components, as do the peak retained numeric byte bounds. Each standalone calendar matched all issued warm and scored probabilities. Peak Python-traced call allocations come from separate untimed replays. Source parsing, building calendar panels, audit export and process-wide memory are outside the per-arm measurements.")
    show=[]
    for c in CLOCKS:
        for a in (*GATED,"immediate","mixture","fixed"):
            v=lookup[c,a]
            count=lambda key:f"{v.get('head_scored_'+key,0):,}"
            show.append([c,LABEL[a],count("neighborhood_searches"),count("neighborhood_states"),count("window_reread_valid_rows"),
                count("neighborhood_state_valid_rows"),count("decision_cut_rows"),count("decision_cut_loss_rows"),
                count("decision_cut_pending_bytes"),count("audit_cut_rows"),count("audit_cut_loss_rows"),
                f"{v.get('head_mixture_scored_mixture_additions',0):,}"])
    out.append(table(["Clock","Policy","Searches","Neighbors summed","History valid rows reread","Neighbor × valid rows","Decision K forecasts (rows)",
                      "Decision K valid rows scored","Decision K buffer bytes written","Audit-only K forecast rows",
                      "Audit-only K valid rows scored","Mixture sums"],show))
    cut_rows=[]
    for c in CLOCKS:
        for a in ("separate","joint","mixture","fixed"):
            v=lookup[c,a]
            cut_rows.append([c,LABEL[a],v.get("head_cut_work_archive_reread_valid",0),
                         f"{v.get('head_cut_work_archive_reread_payload_bytes',0):,}",
                         number(v.get("cut_commission_subset_s"),4),
                         f"{v.get('traced_cut_issue_peak_above_entry',0):,}",
                         f"{v.get('traced_cut_issue_peak_above_both_endpoints',0):,}"])
    out.append(table(["Clock","Policy","Valid warm rows reread at cut","Warm payload bytes reread","Commission subset of first issue s",
                      "Cut tracked bytes above call entry","Cut temporary bytes above both endpoints"],cut_rows))
    out.append("A replacement can require an extra issued K forecast, a retained logit array and its future loss. For insertion and deletion, K aliases an existing forecast. The standard and stricter joint gates record analogous audit-only K work for replacements. Their measured physical timings and retained memory include this audit work. The mixture maintains and prices two complete learner paths, plus one addition and one multiplication per direction-hour. Its paths share the base calendar. [All 26 cost records](costs.csv) · [Native work and checkpoints](work.json) · [Native timing](timing.json) · [Native allocation traces](allocations.json) · [Standalone calendar benchmark](base_costs.json)")
    out.append(f"The run’s original compressed and plain numerical audit files totalled {sum(b for _,b,_ in archive):,} bytes on disk and {sum(u for _,_,u in archive):,} bytes when decoded. These totals cover both clocks and all policies and are separate from operating memory. [Audit storage inventory](audit_storage.json) · [Historical neighbor losses](neighbor_losses.csv.gz) · [Warm commissioning](commission.json)")
    return out


def practical_section(r,rows):
    out=["## What would have changed in service"]
    for c in CLOCKS:
        all_=r["clocks"][c]["all"]
        best_loss=min(all_["arms"][a]["loss_nats"] for a in ARMS)
        winners=[a for a in ARMS if all_["arms"][a]["loss_nats"]==best_loss]
        winner_names=", ".join(LABEL[a].lower() for a in winners)
        cheap=min(("base","quarter","cell144"),key=lambda arm:all_["arms"][arm]["loss_nats"])
        changed=all_["comparisons"]["separate_minus_joint"]["changed_probabilities"]
        monthly=[pair(g,"separate","joint") for g in r["clocks"][c]["months"].values()]
        signs=[sum(x<0 for x in monthly),sum(x==0 for x in monthly),sum(x>0 for x in monthly)]
        h=next(v for v in rows if v["clock"]==c and v["arm"]=="separate")
        joint=next(v for v in rows if v["clock"]==c and v["arm"]=="joint")
        bg=next(v for v in rows if v["clock"]==c and v["arm"]==cheap)
        out.append(f"On the {c} clock, the lowest observed loss was {best_loss:,.3f} nats ({winner_names}). The separate gate {comparison_phrase(pair(all_,'separate',cheap))} against the lowest-loss standalone calendar ({LABEL[cheap].lower()}). It differed from the standard joint gate on {changed:,} settled predictions and recorded lower, equal and higher loss in {signs[0]}, {signs[1]} and {signs[2]} months, respectively. A month with zero valid directional outcomes contributes zero loss to both models. Its measured head-plus-base issue cost was {h['issue_component_sum_us']:.3f} µs per intended direction-hour, against {joint['issue_component_sum_us']:.3f} µs for the standard gate and {bg['issue_component_sum_us']:.3f} µs for the standalone seasonal calendar.")
    nf={c:pair(r["clocks"][c]["all"],"separate","no_fallback") for c in CLOCKS}
    out.append(f"The warm anchor search selected the empty state. The fixed second-term search also retained empty, reproducing the seasonal calendar. Disabling the deletion fallback saved {nf['delayed']:.3f} nats against the separate gate on delayed release and {nf['prompt']:.3f} on prompt release. Immediate edits and the two-path mixture were worse than the separate gate on delayed release. On prompt release, immediate edits had lower loss while the mixture remained worse.")
    out.append("A threshold decision and a probability forecast answer different operational questions. The illustrative alert costs rely on settled counts and the chosen thresholds. Actual intervention costs and original issue-date data vintages are unavailable. Both clocks reuse this site and the same two-year holdout.")
    return out


def main():
    r,work,timing,base,allocation=map(read,("results.json","work.json","timing.json","base_costs.json","allocations.json"))
    if tuple(r["arms"])!=ARMS:raise ValueError("Operational policy order changed")
    scores,pairs,decisions,switches,bounds=exports(r)
    states,edits,reviews=state_exports(r)
    costs=head_costs(r,work,timing,base,allocation)
    archive=audit_archive(read("audit_storage.json"))
    for name,rows,headers in (("scores",scores,()),("contrasts",pairs,()),("decisions",decisions,()),
            ("action_switches",switches,()),("bounds",bounds,()),("service",states,()),
            ("edits",edits,("clock","arm","block","month","actual_edit")),("reviews",reviews,("clock","arm","validation_month")),
            ("costs",costs,())):csvout(name+".csv",rows,headers)
    out=loss_sections(r)+practical_section(r,costs)+decision_sections(r)+bound_sections(r,bounds)+structure_sections(r,states,edits,reviews)
    out+=coverage_section(read("source/coverage.json"))+resource_section(costs,archive)
    out+=["## Reproduction","The postprocessor reads the original numerical receipts, writes the tables and generates this report. From this directory run `python3 make_report.py`. Reproduce the independent base benchmark with `python3 base_costs.py --directory .`. [Registered evaluation](PROTOCOL.md) · [Execution receipt](execution_receipt.json) · [Independent verifier](verify.py) · [Source verification](source/source_verification.json) · [Issued directional probabilities](panels.csv.gz) · [Monthly chronology](issues.jsonl.gz)"]
    (HERE/"RESULTS.md").write_text("\n\n".join(out)+"\n")


if __name__=="__main__":
    main()
