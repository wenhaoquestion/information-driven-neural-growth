"""Chronological paired log loss, probability changes and threshold decisions."""
from collections import defaultdict
import math

import numpy as np


THRESHOLDS=(.20,.50,.80)


def decision_counts(probabilities,reference,labels):
    result={}
    for t in THRESHOLDS:
        alert=probabilities>=t
        reference_alert=reference>=t
        switched=alert!=reference_alert
        fp=int(np.count_nonzero(alert & ~labels))
        fn=int(np.count_nonzero(~alert & labels))
        result[f"{t:.2f}"]={"alerts":int(np.count_nonzero(alert)),"false_alarms":fp,"misses":fn,
            "switches_vs_selected":int(np.count_nonzero(switched)),
            "added_alerts_vs_selected":int(np.count_nonzero(alert & ~reference_alert)),
            "removed_alerts_vs_selected":int(np.count_nonzero(~alert & reference_alert)),
            "correct_on_switch_vs_selected":int(np.count_nonzero(switched & (alert==labels))),
            "weighted_cost":t*fp+(1-t)*fn}
    return result


def summarize(rows,arms,prob,loss):
    labels=np.asarray([x[3] for x in rows],dtype=bool)
    reference=arms.index("selected")
    fixed=arms.index("rank2")
    def group(ix):
        y=labels[ix]
        control=prob[ix,reference]
        lref=loss[ix,reference]
        result={"n":len(y),"positive":int(np.count_nonzero(y)),"negative":int(np.count_nonzero(~y)),
                "loss_nats":{},"selected_minus_other_nats":{},"actions":{}}
        for j,a in enumerate(arms):
            result["loss_nats"][a]=math.fsum(loss[ix,j])
            result["selected_minus_other_nats"][a]=math.fsum(lref-loss[ix,j])
            result["actions"][a]=decision_counts(prob[ix,j],control,y)
        return result
    out=group(slice(None))
    out["paired_nats"]={a:{b:math.fsum(loss[:,j]-loss[:,k]) for k,b in enumerate(arms)} for j,a in enumerate(arms)}
    out["paired_nats_per_1000"]={a:{b:v*1000/len(rows) for b,v in sub.items()} for a,sub in out["paired_nats"].items()}
    def comparisons(j):
        stats={}
        for k,a in enumerate(arms):
            delta=prob[:,j]-prob[:,k]
            maximum=int(np.argmax(np.abs(delta)))
            changed=np.flatnonzero(np.abs(delta)>=1e-12)
            stats[a]={"different":int(np.count_nonzero(delta)),"materially_different":int(len(changed)),
                      "first_material_timestamp":rows[changed[0]][0].isoformat() if len(changed) else None,
                      "mean_abs_delta":float(np.mean(np.abs(delta))),"max_abs_delta":float(abs(delta[maximum])),
                      "max_at":rows[maximum][0].isoformat()}
        return stats
    out["probability_changes"]={"selected":comparisons(reference),"rank2":comparisons(fixed)}
    months=defaultdict(list)
    routes=defaultdict(list)
    for i,(stamp,_,_,_,route,_) in enumerate(rows):
        months[stamp.strftime("%Y-%m")].append(i)
        routes[str(route)].append(i)
    out["months"]={k:group(v) for k,v in months.items()}
    out["routes"]={k:group(v) for k,v in routes.items()}
    years=defaultdict(list)
    for i,row in enumerate(rows):
        years[str(row[0].year)].append(i)
    out["years"]={k:group(v) for k,v in years.items()}
    return out
