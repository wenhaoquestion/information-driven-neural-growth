"""Render the Spokane 2025 registered replay from immutable issue and outcome receipts."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import median


HERE=Path(__file__).resolve().parent
CLOCKS=("delayed","prompt")
THRESHOLDS=("0.20","0.50","0.80")
FEATURES=([f"hour ≥ {h}" for h in range(1,24)]+[f"month ≥ {m}" for m in range(2,13)]
          +["weekday","Saturday","Sunday"])
AXES=(0,)*23+(1,)*11+(2,)*3
PAIRS=[(i,j) for i in range(37) for j in range(i+1,37) if AXES[i]!=AXES[j]]
OFFSETS=(-1.,-.5,.5,1.)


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


def groups(x):
    return (("2025",x["all"]),*sorted(x["months"].items()))


def pair(g,a,b):
    if a==b:return 0.
    k=a+"_minus_"+b
    return g["comparisons"][k]["paired_nats"] if k in g["comparisons"] else -g["comparisons"][b+"_minus_"+a]["paired_nats"]


def settled_exports(r):
    pairs,actions,switches=[],[],[]
    for c in CLOCKS:
        for period,g in groups(r["clocks"][c]):
            common=dict(clock=c,period=period,**{k:g[k] for k in ("intended","settled","missing","positives","negatives")})
            assert g["settled"]+g["missing"]==g["intended"] and g["positives"]+g["negatives"]==g["settled"]
            for k,value in g["comparisons"].items():
                a,b=k.split("_minus_")
                pairs.append(dict(**common,a=a,b=b,loss_a=g["arms"][a]["loss_nats"],loss_b=g["arms"][b]["loss_nats"],
                                   **{k:v for k,v in value.items() if k!="actions"}))
                for t,sw in value["actions"].items():
                    switches.append(dict(**common,a=a,b=b,threshold=t,**sw))
            for a in r["arms"]:
                for t,act in g["arms"][a]["actions"].items():
                    assert act["issued_alerts"]==act["alerts"]+act["missing_alerts"]
                    actions.append(dict(**common,arm=a,threshold=t,**act))
    assert (len(pairs),len(actions),len(switches))==(1170,780,3510)
    return pairs,actions,switches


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


LABEL={"mutable_two":"Mutable two","protected_two":"Protected two","mutable_one":"Mutable one",
       "immediate":"Immediate mutable two","fixed":"Two fixed warm terms","anchor":"Fixed warm anchor",
       "base":"Seasonal calendar","mixture":"50:50 protected-two / mutable-one mixture",
       "quarter":"Quarter-smoothed calendar","cell72":"72-cell calendar"}
PRIMARY="mutable_two"
REF="protected_two"
GATED=(PRIMARY,REF,"mutable_one")


def comparison_phrase(v):
    if v==0:return "tied"
    return f"{'saved' if v<0 else 'lost'} {abs(v):,.3f} nats"


def loss_sections(r):
    out=[]
    g={c:r["clocks"][c]["all"] for c in CLOCKS}
    overall=g["delayed"]
    d,p=(pair(g[c],PRIMARY,REF) for c in CLOCKS)
    best={c:min(r["arms"],key=lambda a:g[c]["arms"][a]["loss_nats"]) for c in CLOCKS}
    out.append("# Editing up to two calendar interactions at the Spokane Street Bridge")
    primary_text="tied with protected two" if d==0 else comparison_phrase(d)+" against protected two"
    out.append(f"On the registered delayed clock, mutable two {primary_text} on the {overall['settled']:,} settled hours of 2025. Under prompt release it {comparison_phrase(p)}. {LABEL[best['delayed']]} had the lowest cumulative loss on delayed release ({number(g['delayed']['arms'][best['delayed']]['loss_nats'])} nats). {LABEL[best['prompt']]} ranked first on prompt release ({number(g['prompt']['arms'][best['prompt']]['loss_nats'])} nats). [Registration](PROTOCOL.md) · [Frozen source contract](source/PROTOCOL.md) · [Complete scores](results.json)")
    out.append(f"The two gated policies issued identical probabilities throughout the delayed holdout. Mutable two also lost {pair(g['delayed'],PRIMARY,'mutable_one'):.3f} nats to mutable one, {pair(g['delayed'],PRIMARY,'mixture'):.3f} to the simultaneous mixture, and {pair(g['delayed'],PRIMARY,'fixed'):.3f} to the fixed warm pair. On prompt release it lost {pair(g['prompt'],PRIMARY,'fixed'):.3f} nats to the fixed pair. The extra editing freedom produced no gain against either registered fixed warm control on either clock.")
    out.append(f"Each clock issued {overall['intended']:,} local hourly forecasts for the City's combined bicycle/scooter counter. Among settled hours, {overall['positives']:,} had at least 50 passages and {overall['negatives']:,} had fewer. Another {overall['missing']:,} forecasts had unsettled outcomes. All ten policies kept those forecasts and used the same training masks. Natural-log loss is summed over settled hours unless a full-panel bound is explicitly identified.")
    out.append("## Forecast losses")
    out.append("Each signed difference is mutable two minus the named policy. Negative nats favor mutable two. All policies except the two calendar alternatives start from the same seasonal calendar probability. The adaptive models receive the same warm-selected A for their respective clock.")
    rows=[]
    for a in r["arms"]:
        rows.append([LABEL[a],*(x for c in CLOCKS for x in (number(g[c]["arms"][a]["loss_nats"]),
                   number(g[c]["arms"][a]["nats_per_1000"]),number(pair(g[c],PRIMARY,a),3,True)))])
    out.append(table(["Policy","Delayed loss","Per 1,000 valid","Mutable-two Δ","Prompt loss","Per 1,000 valid","Mutable-two Δ"],rows))
    out.append("The fixed two-term control chooses a warm residual after selecting A. The immediate policy follows the best strictly improving one-edit neighbor at once. The three tested policies first compare their nominee against the incumbent on a complete fresh issue block. A comparison requires a gain of at least ln(10) on one or more settled validation hours. Under the two-block delay the January issue knows labels through November 2024, and on the prompt clock through December 2024. These clocks simulate publication timing retrospectively.")
    x=[]
    comparisons=(REF,"mutable_one","fixed","mixture")
    for month in sorted(r["clocks"]["delayed"]["months"]):
        blocks={c:r["clocks"][c]["months"][month] for c in CLOCKS}
        a=blocks["delayed"]
        x.append([month,a["intended"],a["settled"],a["missing"],a["positives"],
                 *(number(pair(blocks[c],PRIMARY,b),3,True) for c in CLOCKS for b in comparisons)])
    out.append(table(["Month","Issued","Valid","Missing","≥50","Delayed Δ protected","Δ one","Δ fixed","Δ mixture",
                     "Prompt Δ protected","Δ one","Δ fixed","Δ mixture"],x))
    freq=[]
    for c in CLOCKS:
        xs=[pair(k,PRIMARY,REF) for k in r["clocks"][c]["months"].values()]
        freq.append(f"{c.capitalize()} had {sum(x<0 for x in xs)} favorable, {sum(x==0 for x in xs)} tied and {sum(x>0 for x in xs)} unfavorable months")
    out.append(". ".join(freq)+". The complete paired ledger includes 45 comparisons for each month and the full year under both clocks. [All paired losses](contrasts.csv)")
    return out


def action_section(r):
    out=["## Alerts and missed high-volume hours",
         "Alerts use p ≥ t. The illustrative loss of an alert decision is t for a false alarm and 1−t for a missed busy hour. Each switch compares mutable two with protected two. An on-switch means mutable two alone alerted, and an off-switch means protected two alone alerted."]
    rows=[]
    for c in CLOCKS:
        g=r["clocks"][c]["all"]
        records=g["comparisons"][PRIMARY+"_minus_"+REF]["actions"]
        for t in THRESHOLDS:
            a=g["arms"][PRIMARY]["actions"][t]
            z=records[t]
            rows.append([c,t,a["issued_alerts"],a["alerts"],a["missing_alerts"],a["false_alarms"],a["misses"],
                z["action_flips"],f"{z['on_y0']} / {z['on_y1']}",f"{z['off_y0']} / {z['off_y1']}",
                f"{z['on_missing']} / {z['off_missing']}",number(z["weighted_cost_difference"],2,True)])
    out.append(table(["Clock","t","Issued alerts","Settled alerts","Missing alerts","False alarms","Misses","Settled switches",
                "On y=0 / 1","Off y=0 / 1","Missing on / off","Δ decision cost"],rows))
    prompt=r["clocks"]["prompt"]["all"]["comparisons"][PRIMARY+"_minus_"+REF]["actions"]
    out.append(f"The delayed policies agreed at all three thresholds. On prompt release, mutable two avoided {-prompt['0.50']['delta_false_alarms']} false alarms at 0.50 but missed {prompt['0.50']['delta_misses']} additional busy hours, lowering the equal-error-weight cost by {-prompt['0.50']['weighted_cost_difference']:.1f}. Its cost rose by {prompt['0.20']['weighted_cost_difference']:.1f} at 0.20. At 0.80, four fewer false alarms and 16 additional misses balanced exactly under the specified weights.")
    out.append("Only settled decisions enter the accuracy and illustrative cost comparisons. The switch file preserves every policy pair, direction and outcome, including missing labels, for each threshold and period. The study observes neither monetary costs nor the consequences of intervening. [Policy decisions](decisions.csv) · [All paired switches](action_switches.csv)")
    return out


def bounds_export(r):
    records=[]
    for c in CLOCKS:
        for period,g in groups(r["clocks"][c]):
            b=g["primary_bounds"]
            row=dict(clock=c,period=period,intended=g["intended"],settled=g["settled"],missing=g["missing"],
                     accepted_only_nats=b["accepted_only_nats"])
            for field,value in b.items():
                if field in ("free","bracket"):
                    row.update(flatten_scalars(value,field+"_"))
                elif isinstance(value,(int,float)):
                    row[field]=value
            for case in ("free","bracket"):
                assert row[case+"_lower_nats"]<=row[case+"_upper_nats"]+1e-10
            assert row["free_lower_nats"]<=row["bracket_lower_nats"]+1e-8
            assert row["bracket_upper_nats"]<=row["free_upper_nats"]+1e-8
            records.append(row)
    return records


def bound_sign(lo,hi):
    if hi<0:return "Mutable two lower for every completion"
    if lo>0:return "Protected two lower for every completion"
    if lo==hi==0:return "Exact full-panel tie"
    return "Either could be lower" if lo<0<hi else "A tie is compatible"


def bounds_section(r,rows):
    out=["## What missing counts can change"]
    out.append("The target is whether the hour had at least 50 recorded passages. The observed endpoint sums loss over accepted labels. The intervals below instead cover all intended hours, holding everyone’s original predictions fixed. Each missing hour supplies two candidate differences, one shared label of 0 or one shared label of 1 for both policies. Summing the smaller or larger choice gives the sharp endpoints when missing labels can vary independently by hour.")
    table_rows=[]
    for a in rows:
        if a["period"]!="2025":continue
        for key in ("free","bracket"):
            lo=a[key+"_lower_nats"]; hi=a[key+"_upper_nats"]
            table_rows.append([a["clock"],"Free missing labels" if key=="free" else "Reported-count bracket",
                a["settled"],a["missing"],number(a["accepted_only_nats"],3,True),number(lo,3,True),
                number(hi,3,True),bound_sign(lo,hi)])
    out.append(table(["Clock","Assumption","Accepted","Missing","Accepted Δ","Full lower Δ","Full upper Δ","Ordering"],table_rows))
    difference=[]
    for clock in CLOCKS:
        x=r["clocks"][clock]["all"]["comparisons"][PRIMARY+"_minus_"+REF]
        difference.append(x["changed_issued_probabilities"]-x["changed_probabilities"])
    if difference==[0,0]:
        out.append("Every excluded target had exactly the same mutable-two and protected-two probability on both clocks. Either possible label therefore adds zero to the paired difference. This is why both full-panel intervals collapse to the settled result, even though many individual policy losses remain unknown.")
    out.append("The bracket assumes that the true count lies between the reported combined count and the sum of its two directions when the records support both measurements. Values entirely on one side of 50 then fix the binary label. Hours straddling 50 and cases without two usable measurements remain free. This sensitivity changes only the evaluation bounds. The forecast histories, warm selection and release updates use the registered mask. [Full and monthly bounds](bounds.csv) · [Per-hour bound inputs](bounds_inputs.csv.gz) · [Every missing-hour endpoint witness](bounds_witness.csv.gz)")
    return out


def head_costs(r,work,timing,base,allocation):
    rows=[]
    for c in CLOCKS:
        g=r["clocks"][c]["all"]
        units=g["intended"]
        stages=work["clocks"][c]
        for a in r["arms"]:
            mode=a if a in ("quarter","cell72") else "base"
            b=base["clocks"][c][mode]
            w=b["work"]
            row=dict(clock=c,arm=a,intended=units,settled=g["settled"],loss_nats=g["arms"][a]["loss_nats"],
                     calendar=mode,base_warm_s=b["median_warm_s"],base_issue_us=b["median_scored_issue_us_per_hour"],
                     base_release_us=b["median_scored_release_us_per_hour_including_terminal"],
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
            required=a not in ("quarter","cell72","base")
            row.update(head_warm_s=warm,head_issue_us=issue,head_release_us=release,
                warm_component_sum_s=row["base_warm_s"]+(warm if required else 0),
                issue_component_sum_us=row["base_issue_us"]+(issue if required else 0),
                release_component_sum_us=row["base_release_us"]+(release if required else 0),
                component_peak_numeric_bytes_bound=row["base_peak_with_pending_bytes"]+
                (row.get("head_peak_state_array_bytes",0) if required else 0))
            rows.append(row)
    return rows


def coverage_section(r,src):
    q=src["phases"]["deployment"]
    g=r["clocks"]["delayed"]["all"]
    assert q["settled"]==g["settled"] and q["unsettled"]==g["missing"]
    out=["## Measurement coverage"]
    out.append(f"The registered source rules classified {q['total_zero']:,} observations as recorded zero counts. They remained valid. Of the excluded hours, {q['conflict']:,} had conflicting records and {q['invalid_total']:,} had an invalid total. Missing labels are held out of all training, nomination and validation. Among the {q['unsettled']:,} excluded hours, the reported-count bracket supplies {q['bracket_fixed_negative_excluded']:,} additional negative labels and {q['bracket_fixed_positive_excluded']:,} additional positive labels for the separate sensitivity, leaving {q['bracket_free_excluded']:,} unrestricted.")
    rows=[]
    for month,g in r["clocks"]["delayed"]["months"].items():
        m=src["months"][month]
        rows.append([month,g["intended"],g["settled"],g["missing"],m.get("absent",0),m.get("unsupported_resolution",0),
                    m.get("side_mismatch",0),m.get("invalid_total",0),m.get("conflict",0),
                    m["bracket_fixed_negative_excluded"],m["bracket_fixed_positive_excluded"],m["bracket_free_excluded"]])
    out.append(table(["Month","Issued","Settled","Missing","Absent","Mixed interval","Total/side mismatch","Invalid total","Conflicting records",
                      "Bracket fixes 0","Bracket fixes 1","Bracket free"],rows))
    warm=src["phases"]["warm"]
    z=src["by_period_runs"]["deployment"]["total_zero"]
    zero_note=(f"The longest scored run of recorded zeros lasted {z['longest_hours']:,} hours, from {z['first_longest_start']} through {z['first_longest_end']}." if z["longest_hours"] else "There were no recorded zero counts in the holdout.")
    out.append(f"The 96-month warm history contained {warm['settled']:,} valid labels from {warm['intended']:,} intended 2017–2024 hours. It preserves the pinned mixed-resolution treatment. The 2025 registration specified that rule before requesting the new holdout. {zero_note}")
    out.append("The hourly total and directional counts come from the City’s south-pathway counter. A recorded zero describes the sensor reading. The source record documents the raw edition, direction fields, dated checks, local-clock exclusions and count-quality rules used for this holdout. [Source and coverage](source/README.md) · [Detailed monthly validation](source/coverage.json)")
    return out


def resource_section(r,rows,archive):
    out=["## Training, search and serving costs"]
    by={(v["clock"],v["arm"]):v for v in rows}
    out.append("Warm time includes native model construction, the warm issues and the releases of their original labels. The first scored head call selects the warm anchor, performs any required reread and issues January’s probabilities. Full-year issue time includes that call. Release time includes final settlements, even when a qualification has no subsequent issue. All per-hour figures divide by intended hours. Head-plus-base figures sum independently measured components.")
    tab=[]
    for c in CLOCKS:
        for arm in r["arms"]:
            v=by[c,arm]
            tab.append([c,LABEL[arm],number(v["warm_component_sum_s"]),number(v.get("cut_issue_s"),4),
                number(v["issue_component_sum_us"]),number(v.get("steady_issue_us")),number(v["release_component_sum_us"]),
                f"{v['component_peak_numeric_bytes_bound']:,}"])
    out.append(table(["Clock","Policy","Warm s","First scored head issue s","All issue µs/hour","Later head issue µs/hour",
                     "Release µs/hour","Bound on peak numeric B"],tab))
    out.append("The three calendar bases ran separately over identical source cells. Each standalone benchmark performed three native timing passes and one traced pass and matched every original warm and scored forecast. The numeric byte bound adds each independently held calendar and head peak, including outstanding buffers. The timed head sees already materialized signs and base probabilities. Producing or reading the common grid, source parsing, logging, serialization and full-process RSS fall outside those head timings. [All native and standalone counters](costs.csv) · [Head timings](timing.json) · [Standalone base costs](base_costs.json) · [Separate allocation measurements](allocations.json)")
    search=[]
    for c in CLOCKS:
        for arm in (*GATED,"immediate","mixture","fixed"):
            j=by[c,arm]
            search.append([c,LABEL[arm],
                *(f"{j.get('head_scored_'+key,0):,}" for key in ("neighborhood_searches","neighborhood_states","neighborhood_state_valid_rows",
                "window_reread_valid_rows","window_reread_bytes","historical_pair_products","served_nonempty_term_rows")),
                f"{j.get('head_mixture_scored_mixture_additions',0):,}",
                f"{j.get('head_cut_work_archive_reread_valid',0):,}"])
    out.append(table(["Clock","Policy","Searches","Unique neighbors across searches","Neighbor × valid hour",
                   "Valid window rows read","Window bytes read","Historical sign products","Served term-hours","Mixture sums","Valid warm rows rescored at cut"],search))
    mutable=by["delayed",PRIMARY]; protected=by["delayed",REF]; mixture=by["delayed","mixture"]; quarter=by["delayed","quarter"]
    out.append(f"On delayed release, mutable two evaluated {mutable['head_scored_neighborhood_states']:,} neighboring states over six searches, against {protected['head_scored_neighborhood_states']:,} for protected two. They read the same {mutable['head_scored_window_reread_valid_rows']:,} valid historical rows and produced identical year-long forecasts. Independent head-plus-base issue time was {mutable['issue_component_sum_us']:.2f} µs per intended hour for mutable two, {protected['issue_component_sum_us']:.2f} for protected two and {mixture['issue_component_sum_us']:.2f} for the two-path mixture. The quarter calendar, which had the lowest loss, used {quarter['issue_component_sum_us']:.3f} µs per issued hour with a {quarter['component_peak_numeric_bytes_bound']:,}-byte peak numeric bound.")
    out.append("Each neighborhood contains the unchanged state plus deduplicated canonical one-edit alternatives. The mixture owns two independent learners. Its search, validation, retained numeric buffers and native times cover both paths. It also performs one probability addition and one multiplication per issued hour. Within an independently deployed mixture, both paths can consume the same issued seasonal base. [Per-issue state and both mixture components](service.csv) · [All ranked neighborhood losses](neighbor_losses.csv.gz)")
    out.append("The issued-panel, state, source-bound and native-work receipts are stored for both clocks together. Their on-disk footprint is independent of one policy’s peak live state.")
    out.append(table(["Original numerical audit file","Published bytes","Bytes uncompressed"],
      [[n,f"{b:,}",f"{u:,}"] for n,b,u in archive]+[["Total",f"{sum(b for _,b,_ in archive):,}",f"{sum(u for _,_,u in archive):,}"]]))
    return out


def encode_state(v):
    return None if v is None else json.dumps(list(v),separators=(",",":"))


def transition(old,new):
    gone=sorted(set(old)-set(new)); added=sorted(set(new)-set(old))
    if not gone and not added:
        return "unchanged",None,None
    if len(gone)>1 or len(added)>1:
        raise ValueError("two-slot edit changed more than one entry")
    if not gone:return "insert",None,added[0]
    if not added:return "delete",gone[0],None
    old_pair,od=divmod(gone[0]-1,4); new_pair,nd=divmod(added[0]-1,4)
    kind="replace_pair"
    if old_pair==new_pair:
        kind="reverse_sign" if OFFSETS[od]*OFFSETS[nd]<0 else "change_magnitude"
    return kind,gone[0],added[0]


def state_exports(r,path):
    states=[]
    edits=[]
    previous={}
    removed={}
    with gzip.open(path,"rt") as f:
        for line in f:
            q=json.loads(line)
            if q["kind"]!="issue" or q["phase"]!="scored":continue
            c=q["clock"];month=q["month"]
            g=r["clocks"][c]["months"][month]
            current=q["arms"]
            for a in r["arms"]:
                slot=(c,a)
                ir=current.get(a,{})
                state=ir.get("served_state",[]) if a!="mixture" else None
                anchor=ir.get("anchor_id")
                if state is not None:
                    assert sorted(state)==list(state) and len(state)==len({(int(idx)-1)//4 for idx in state})
                l=current[REF]["served_state"] if a=="mixture" else None
                rr=current["mutable_one"]["served_state"] if a=="mixture" else None
                nominee=ir.get("nominee_state")
                ranking=ir.get("ranking") or {}
                if a=="mixture":
                    for native in (REF,"mutable_one"):
                        trained=ir["components"][native]
                        assert trained["served_state"]==current[native]["served_state"]
                        assert trained["nominee_state"]==current[native]["nominee_state"]
                origin=q["history"]["through_month"]
                common=dict(clock=c,arm=a,block=q["block"],month=month,issue_time=q["issue_time"],intended=g["intended"],
                           settled=g["settled"],missing=g["missing"],anchor_id=anchor)
                states.append(dict(**common,released_through=f"{origin//12:04d}-{origin%12+1:02d}",
                      valid_labels_arrived=q["history"]["valid"],served_state=encode_state(state),
                      term_count=len(state) if state is not None else None,nominee_state=encode_state(nominee),
                      pending_review_block=ir.get("pending_review_block"),
                      historical_window_ids=encode_state(ranking.get("history_block_ids")),
                      historical_valid_rows=ranking.get("history_valid_rows"),unique_neighbors=ranking.get("neighborhood_size"),
                      ranking_incumbent_id_tuple=encode_state(ranking.get("incumbent_state")),
                      ranking_winner_id_tuple=encode_state(ranking.get("winner_state")),
                      ranking_incumbent_loss_nats=ranking.get("incumbent_loss"),ranking_winner_loss_nats=ranking.get("winner_loss"),
                      ranking_strict_improvement=ranking.get("strict"),protected_mixture_path=encode_state(l),
                      mutable_one_mixture_path=encode_state(rr),total_mixture_path_terms=len(l)+len(rr) if a=="mixture" else None))
                if a in (*GATED,"immediate"):
                    old=previous.get(slot,tuple([anchor] if anchor else []))
                    new=tuple(state)
                    kind,drop,add=transition(old,new)
                    lost=removed.setdefault(slot,set())
                    if kind!="unchanged":
                        edits.append(dict(**common,prior_state=encode_state(old),new_state=encode_state(new),action=kind,
                           removed_id=drop,added_id=add,removed_name=entry(drop) if drop else None,
                           added_name=entry(add) if add else None,reacquires_previous_entry=add in lost if add else False,
                           retires_original_anchor=bool(drop==anchor and anchor),restores_original_anchor=bool(add==anchor and anchor),
                           cause="immediate four-block ranking" if a=="immediate" else "fresh-block confirmation",
                           replicated_in_mixture_constituent=(a in (REF,"mutable_one"))))
                    if drop is not None:lost.add(drop)
                    previous[slot]=new
    assert len(states)==240
    for e in edits:
        a=e["arm"];c=e["clock"]
        data=r["clocks"][c]["attribution"]["by_arm"][a]["installations"]
        v=next(z for z in data if z["effective_issue_id"]==e["block"])
        assert encode_state(v["incumbent_state"])==e["prior_state"] and encode_state(v["nominee_state"])==e["new_state"]
        e.update(validation_month=v.get("validation_month"),release_month=v.get("release_month"),
                 validation_rows=v.get("valid_count"),validation_gain_nats=v.get("gain"),
                 retired_original_pair=v["retired_original_pair"])
        for interval in ("until_next_change","through_horizon"):
            e.update({interval+"_"+k:x for k,x in v[interval].items() if x is None or isinstance(x,(float,int,str,bool))})
    return states,edits


def show_state(v):
    if v is None:return "—"
    return "+".join(map(str,v)) if v else "empty"


def reviews_export(r):
    out=[]
    for c in CLOCKS:
        record=r["clocks"][c]["attribution"]
        for a in GATED:
            for rev in record["by_arm"][a]["reviews"]:
                row=dict(clock=c,arm=a)
                for k,v in rev.items():
                    if isinstance(v,(list,dict)):
                        row[k]=json.dumps(v,separators=(",",":"))
                    elif v is None or isinstance(v,(int,float,str,bool)):
                        row[k]=v
                out.append(row)
    return out


def structural_section(r,edits):
    out=["## Which terms changed",
         "A term’s identity combines a signed feature pair and a fixed offset. Reversing or resizing its coefficient is a replacement on the same pair. Inserting a second term, removing a term and replacing a term with a different pair are separate edits. The fresh gate uses only the challenger and incumbent probabilities issued on the validation month."]
    summary=[]
    for c in CLOCKS:
        by=r["clocks"][c]["attribution"]["by_arm"]
        for arm in (*GATED,"immediate"):
            m=by[arm]
            s=m["summary"]
            summary.append([c,LABEL[arm],entry(m["anchor_id"]),s["reviews"],s["qualified"],s["installations"],
                len(s["no_change_months"]),s["terminal_reviews"],s["terminal_qualified_uninstalled"],s["first_two_term_month"] or "Never",
                s["first_retired_original_month"] or "Never",s["first_removed_original_pair_month"] or "Never"])
    out.append(table(["Clock","Policy","Warm A","Closed tests","Passed","Served edits","Unchanged months","Terminal tests",
            "Terminal passed","First two terms","First removed A ID","First removed A pair"],summary))
    visible=[]
    for e in edits:
        if e["arm"]!=PRIMARY:continue
        visible.append([e["clock"],e["month"],e["action"],e["prior_state"],e["new_state"],e["validation_month"] or "—",
            number(e["validation_gain_nats"]),e["until_next_change_valid"],e["until_next_change_materially_changed_valid"],
            number(e["until_next_change_new_minus_old_nats"],3,True),number(e["through_horizon_new_minus_old_nats"],3,True)])
    if visible:
        out.append(table(["Clock","First served","Mutable-two edit","Old IDs","New IDs","Validation month","Validation gain",
              "Valid to next edit","Materially changed","Δ loss to next","Δ loss to end"],visible))
    else:
        out.append("Mutable two made no edit with later service on either clock. All scored issues used the commissioned anchor.")
    d=r["clocks"]["delayed"]["attribution"]["by_arm"][PRIMARY]
    p=r["clocks"]["prompt"]["attribution"]["by_arm"][PRIMARY]
    di=d["installations"];pi=p["installations"]
    if di and pi:
        out.append(f"Both clocks commissioned A = {entry(d['anchor_id'])}. On delayed release, mutable two and protected two made the same two effective edits. Both inserted {entry(di[0]['added_ids'][0])} in July and replaced the inserted term in September. Neither removed A from an issued forecast. Both had one additional passing terminal test with no future service. Prompt mutable two first served two terms in March, exchanged A for entry 1124 in August, and kept entry 1124 through year-end while changing its companion in October. August and September accounted for {sum(pair(r['clocks']['prompt']['months'][k],PRIMARY,REF) for k in ('2025-08','2025-09')):.3f} excess nats against protected two. The final three months recovered only part of that loss.")
    out.append("The downstream contrasts remove or retain an entire specific edit on the subsequent issued dates. Negative means the new state had lower loss. A material probability difference exceeds 10⁻¹². Calendar aliases can give distinct IDs identical effects. The counter provides no ground-truth interaction or retirement date. [All effective edits and follow-up](edits.csv) · [Every future review](reviews.csv) · [Every issued state and nomination](service.csv) · [Entry catalog](domain.json)")
    decomposition=[]
    for c in CLOCKS:
        ident=r["clocks"][c]["attribution"]["primary_identity"]
        decomposition.append([c,number(ident["mutable_two_suffix_nats"],3,True),
                              number(ident["protected_two_suffix_nats"],3,True),number(ident["suffix_contribution_nats"],3,True),
                              number(ident["observed_mutable_two_minus_protected_two_nats"],3,True)])
    out.append(table(["Clock","Mutable edits vs fixed A","Protected edits vs fixed A","Difference of edit sums","Observed primary difference"],decomposition))
    out.append("Each full-suffix change compares the new and old canonical states using that future hour’s original base. Summing along each realized sequence of changes telescopes to the loss difference against fixed A. A failed test or an unserved terminal qualification has no operational contribution.")
    return out


def main():
    r,w,t,b,a=map(read,("results.json","work.json","timing.json","base_costs.json","allocations.json"))
    if set(r["arms"])!=set(LABEL):
        raise ValueError("required ten operational policies missing")
    rows=head_costs(r,w,t,b,a)
    pairs,actions,switches=settled_exports(r)
    bounds=bounds_export(r)
    states,edits=state_exports(r,HERE/"issues.jsonl.gz")
    reviews=reviews_export(r)
    csvout("costs.csv",rows)
    csvout("contrasts.csv",pairs)
    csvout("decisions.csv",actions)
    csvout("action_switches.csv",switches)
    csvout("bounds.csv",bounds)
    csvout("service.csv",states)
    csvout("edits.csv",edits,("clock","arm","block","month","action"))
    csvout("reviews.csv",reviews,("clock","arm","block_id"))
    archive=audit_archive(read("audit_storage.json"))
    report=loss_sections(r)+bounds_section(r,bounds)+coverage_section(r,read("source/coverage.json"))
    report.extend(structural_section(r,edits))
    report.extend(action_section(r))
    report.extend(resource_section(r,rows,archive))
    report.append("Run `python3 make_report.py` in the evaluation directory to regenerate this report and its CSV tables. The standalone calendar comparison uses `python base_costs.py --directory .`. Wall-clock times vary. [Report generator](make_report.py) · [Execution receipt](execution_receipt.json) · [Independent numerical check](verification.json)")
    (HERE/"RESULTS.md").write_text("\n\n".join(report)+"\n")


if __name__=="__main__":
    main()
