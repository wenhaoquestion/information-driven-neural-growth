"""Score only immutable issue rows, with exact New York hour joins."""
from datetime import datetime
import math

from store import ARMS, NY
from source import eligible_hours


THRESHOLDS = (0.2, 0.5, 0.8)


def settlement_result(month, issue, observations):
    hours = list(eligible_hours(month))
    obs = list(observations)
    if len(obs) != len(hours):
        raise ValueError("incomplete target observation calendar")
    labels = []
    for hour, (stamp, count) in zip(hours, obs, strict=True):
        if stamp.utcoffset() is None or stamp.astimezone(NY).isoformat() != hour.isoformat():
            raise ValueError("outcome timestamp differs from expected target hour")
        if type(count) is not int or count < 0:
            raise ValueError("invalid target count")
        labels.append(count >= 40)
    if issue is None:
        return {"expected_hours": len(hours), "labelled_hours": len(hours), "scored_hours": 0,
                "status": "missed_issue", "loss_nats": None, "local_minus_fixed_nats": None}
    rows = issue["panel"]["rows"]
    for hour, row in zip(hours, rows, strict=True):
        if datetime.fromisoformat(row["timestamp"]).isoformat() != hour.isoformat():
            raise ValueError("issue row does not match target timestamp")
    losses, action = {}, {}
    for arm in ARMS:
        probs = [row["p_"+arm] for row in rows]
        if not all(0 < p < 1 for p in probs):
            raise ValueError("invalid sealed probability")
        losses[arm] = [-math.log(p) if y else -math.log1p(-p)
                       for p, y in zip(probs, labels, strict=True)]
        action[arm] = {}
        for t in THRESHOLDS:
            alarms = [p >= t for p in probs]
            fp = sum(a and not y for a, y in zip(alarms, labels))
            fn = sum(y and not a for a, y in zip(alarms, labels))
            cost = t * fp + (1-t) * fn
            action[arm][str(t)] = {
                "alarms": sum(alarms), "false_alarms": fp, "misses": fn,
                "disagreements_with_fixed": sum(a != (r["p_fixed"] >= t) for a, r in zip(alarms, rows)),
                "weighted_cost_total": cost, "weighted_cost_per_hour": cost/len(rows),
            }
    totals = {a: math.fsum(v) for a, v in losses.items()}
    contrasts = {a: math.fsum(x-y for x,y in zip(losses[a],losses["fixed"])) for a in ARMS}
    return {"status": "scored", "expected_hours": len(hours), "labelled_hours": len(hours),
            "scored_hours": len(hours), "positive_hours": sum(labels), "loss_nats": totals,
            "mean_loss_nats": {a: v/len(hours) for a,v in totals.items()},
            "minus_fixed_nats": contrasts, "local_minus_fixed_nats": contrasts["local"],
            "threshold_actions": action}


def combine(scored):
    """Aggregate first settlements only; expose the denominator for any partial score."""
    n = sum(s["scored_hours"] for s in scored)
    if not n:
        return {"scored_hours": 0, "loss_nats": None, "local_minus_fixed_nats": None}
    totals = {a: math.fsum(s["loss_nats"][a] for s in scored) for a in ARMS}
    actions = {}
    for a in ARMS:
        actions[a] = {}
        for t in map(str, THRESHOLDS):
            cells = [s["threshold_actions"][a][t] for s in scored]
            vals = {k: sum(c[k] for c in cells) for k in ("alarms","false_alarms","misses",
                                                          "disagreements_with_fixed")}
            cost = math.fsum(c["weighted_cost_total"] for c in cells)
            actions[a][t] = dict(vals, weighted_cost_total=cost, weighted_cost_per_hour=cost/n)
    paired = {a: math.fsum(s["minus_fixed_nats"][a] for s in scored) for a in ARMS}
    return {"scored_hours": n, "loss_nats": totals, "mean_loss_nats": {a:v/n for a,v in totals.items()},
            "minus_fixed_nats": paired, "local_minus_fixed_nats": paired["local"], "threshold_actions": actions}
