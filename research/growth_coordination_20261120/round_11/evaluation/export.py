"""Produce readable operational decisions and a route-complete birth register."""
import argparse
from collections import Counter
import csv
import gzip
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
NAMES={"selected":"Targeted factor birth","blind":"Blind matched birth","explicit":"One explicit pair",
       "rank1":"Fixed rank one","rank2":"Fixed dense rank two","cut":"Blind factor at the cut",
       "exact":"Four-slot exact grower","linear":"Fixed main effects","full_scaled":"Normalized all pairs",
       "prior_ftrl":"FTRL","prior_additive4":"Fixed four-feature additive","prior_full_share":"Full bank with sharing"}


def birth_table(out,report):
    fields=("route","outcome","scored_hours","eligible_pairs","prefix_hours_equal_through_first_followup",
            "trigger_local_visit","trigger_timestamp","confirmation_start_local_visit","log_e5","pair","selected_anchor",
            "blind_anchor","both_anchors_identical","post_birth_visits","first_zero_weight_issue",
            "selected_first_training","selected_first_material_effect","blind_first_material_effect",
            "explicit_first_material_effect","selected_extra_structure_loss_nats","blind_extra_structure_loss_nats",
            "explicit_extra_structure_loss_nats","selected_minus_rank2_full_route_nats")
    with (out/"births.csv").open("w",newline="") as fp:
        w=csv.DictWriter(fp,fieldnames=fields,lineterminator="\n");w.writeheader()
        for r,rr in report["births"].items():
            row=dict(route=r,outcome=rr["status"],scored_hours=rr["scored_visits"],eligible_pairs=rr["eligible_pairs"],
                prefix_hours_equal_through_first_followup=rr["common_prefix_rows"],
                post_birth_visits=0,selected_minus_rank2_full_route_nats=report["routes"][r]["selected_minus_other_nats"]["rank2"])
            b=rr["qualifying"]
            if b:
                a=rr["arms"]
                def stamp(arm,key):
                    return (a[arm][key] or {}).get("timestamp","")
                row.update(trigger_local_visit=b["local_visit"],trigger_timestamp=b["timestamp"],
                    confirmation_start_local_visit=b["confirmation_start"],log_e5=b["log_e5"],
                    pair=",".join(map(str,b["pair"])),selected_anchor=a["selected"]["coordinate"],blind_anchor=a["blind"]["coordinate"],
                    both_anchors_identical=a["selected"]["coordinate"]==a["blind"]["coordinate"],
                    post_birth_visits=a["selected"]["later_visits"],first_zero_weight_issue=stamp("selected","first_subsequent_issue"),
                    selected_first_training=stamp("selected","first_training"))
                for arm in ("selected","blind","explicit"):
                    row[arm+"_first_material_effect"]=stamp(arm,"first_material_influence")
                    row[arm+"_extra_structure_loss_nats"]=a[arm]["same_state_extra_structure_loss_nats"]
            w.writerow(row)


def decisions(out,r):
    thresholds=(.20,.50,.80)
    counters={(t,a):Counter() for t in thresholds for a in NAMES}
    first={}
    with gzip.open(out/"ledgers/seattle.csv.gz","rt") as file:
        for row in csv.DictReader(file):
            y=int(row["y"]); p=float(row["p_selected"])
            for a in NAMES:
                other=float(row["p_"+a])
                for t in thresholds:
                    call=p>=t; base=other>=t; c=counters[t,a]
                    c["n"]+=1; c["events"]+=y; c["other_alerts"]+=base
                    c["other_fp"]+=int(base and not y);c["other_fn"]+=int(not base and y)
                    if call!=base:
                        c["changed"]+=1;c["target_added_alert"]+=call;c["target_removed_alert"]+=not call
                        c["target_correct"]+=call==y;c["other_correct"]+=base==y
                        if (t,a) not in first:
                            first[t,a]=(row["timestamp"],row["route"],p,other,y)
    records=[]
    for t in thresholds:
        cur=counters[t,"selected"]
        for a in NAMES:
            c=counters[t,a]; check=r["actions"][a][f"{t:.2f}"]
            assert (c["n"],c["events"],c["other_alerts"],c["other_fp"],c["other_fn"],c["changed"])==(
                r["n"],r["positive"],check["alerts"],check["false_alarms"],check["misses"],check["switches_vs_selected"])
            delta=t*(cur["other_fp"]-c["other_fp"])+(1-t)*(cur["other_fn"]-c["other_fn"])
            assert math.isclose(delta,r["actions"]["selected"][f"{t:.2f}"]["weighted_cost"]-check["weighted_cost"],abs_tol=1e-10)
            records.append(dict(threshold=t,comparator=a,scored_hours=c["n"],event_hours=c["events"],
                comparator_alerts=c["other_alerts"],comparator_false_alarms=c["other_fp"],comparator_misses=c["other_fn"],
                changed=c["changed"],targeted_added_alerts=c["target_added_alert"],targeted_removed_alerts=c["target_removed_alert"],
                changed_correct_by_targeted=c["target_correct"],changed_correct_by_comparator=c["other_correct"],
                targeted_minus_comparator_cost=round(delta,9) or 0.0,first_switch_timestamp=first.get((t,a),[""])[0]))
    with (out/"decisions.csv").open("w",newline="") as fp:
        w=csv.DictWriter(fp,fieldnames=list(records[0]),lineterminator="\n");w.writeheader();w.writerows(records)
    txt=["# Hourly threshold decisions on the Seattle continuation","",
        f"The event was at least 100 combined Fremont Bridge passages during the hour. There were {r['positive']:,} event hours and {r['negative']:,} non-event hours among {r['n']:,} eligible forecasts. A probability at or above the threshold produced an alert. At threshold t the illustrative cost weights are t for a false alarm and 1−t for a missed event. These costs describe three operating points under immediate feedback.","",
        "## Targeted birth versus fixed dense rank two","",
        "| Threshold | Alerts, targeted / fixed | False alarms, targeted / fixed | Misses, targeted / fixed | Decisions changed | Corrected / introduced by targeted | Targeted minus fixed cost |",
        "|---:|---:|---:|---:|---:|---:|---:|"]
    for t in thresholds:
        cur=counters[t,"selected"]; b=counters[t,"rank2"]
        d=next(x for x in records if x["threshold"]==t and x["comparator"]=="rank2")
        txt.append(f"| {t:.2f} | {cur['other_alerts']:,} / {b['other_alerts']:,} | {cur['other_fp']:,} / {b['other_fp']:,} | {cur['other_fn']:,} / {b['other_fn']:,} | {b['changed']:,} | {b['target_correct']:,} / {b['other_correct']:,} | {d['targeted_minus_comparator_cost']:+.2f} |")
    txt.extend(["","## Matched interventions and fixed controls","",
        "Each column gives the number of decisions changed and the change in weighted cost when using targeted birth in place of that comparator. Negative cost differences favor targeted birth.","",
        "| Comparator | 0.20 changes / cost | 0.50 changes / cost | 0.80 changes / cost |","|---|---:|---:|---:|"])
    for a in NAMES:
        if a=="selected":continue
        parts=[f"{v['changed']:,} / {v['targeted_minus_comparator_cost']:+.2f}" for v in records if v["comparator"]==a]
        txt.append("| "+" | ".join([NAMES[a],*parts])+" |")
    txt.extend(["","## First observed disagreement with fixed dense rank two","",
        "| Threshold | Seattle timestamp | Route | Targeted probability | Fixed probability | Observed event |",
        "|---:|---|---:|---:|---:|---:|"])
    for t in thresholds:
        item=first.get((t,"rank2"))
        if item:
            ts,route,p,q,y=item
            txt.append(f"| {t:.2f} | {ts} | {route} | {p:.6f} | {q:.6f} | {y} |")
        else:
            txt.append(f"| {t:.2f} | No disagreement | — | — | — | — |")
    txt+=["","[All 36 operating points](decisions.csv) · [Hourly forecast ledger](ledgers/seattle.csv.gz) · [Monthly and route-specific outcomes](results.json) · [Separate monthly-release study](monthly/RESULTS.md)",""]
    (out/"DECISIONS.md").write_text("\n".join(txt))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--directory",type=Path,default=HERE)
    d=p.parse_args().directory
    report=json.loads((d/"results.json").read_bytes());birth_table(d,report);decisions(d,report)
