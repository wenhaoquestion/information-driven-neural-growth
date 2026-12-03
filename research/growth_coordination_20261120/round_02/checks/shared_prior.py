"""A shared-state mixture of frozen, hard-growing and local-gate forecasts.

Construct SharedPrior(tree) at the deployment boundary. Pass the visit from
forecast(base, bits) to update(base, bits, label, visit) after scoring.
Run this module directly to verify two deployment cuts on a nested-split stream.
"""

from dataclasses import dataclass
import json
import math
from pathlib import Path
import sys


ROUND_ONE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROUND_ONE / "reversible"))
from reversible import ReversibleGrowth, Visit, log_probability


@dataclass(frozen=True, slots=True)
class SharedPriorVisit:
    local_probability: float
    route: Visit

    @property
    def hard_probability(self):
        return self.route.hard_probability

    @property
    def frozen_probability(self):
        if self.route.steps:
            return self.route.steps[0].parent_probability
        return self.route.hard_probability


class SharedPrior:
    def __init__(self, fitted_tree):
        self.local = ReversibleGrowth.at_deployment(fitted_tree)
        # Log posterior odds relative to frozen. Initial F/H/local = 1/4,1/4,1/2.
        self.hard_log_odds = 0.0
        self.local_log_odds = math.log(2)

    def forecast(self, base, bits):
        local_p, route = self.local.forecast(base, bits)
        visit = SharedPriorVisit(local_p, route)
        if not route.steps:
            return local_p, visit
        log_weights = (0.0, self.hard_log_odds, self.local_log_odds)
        high = max(log_weights)
        weights = [math.exp(x - high) for x in log_weights]
        probabilities = (visit.frozen_probability, visit.hard_probability, local_p)
        p = math.fsum(w * q for w, q in zip(weights, probabilities)) / math.fsum(weights)
        # Preserve the convex hull in the presence of a rounding error.
        return min(max(probabilities), max(min(probabilities), p)), visit

    def update(self, base, bits, y, visit):
        self.local.update(base, bits, y, visit.route)
        if visit.route.steps:
            frozen_log_prob = log_probability(visit.frozen_probability, y)
            self.hard_log_odds += log_probability(visit.hard_probability, y) - frozen_log_prob
            self.local_log_odds += log_probability(visit.local_probability, y) - frozen_log_prob


def verify(cut):
    import copy
    from branch import CalibratedGrowth
    from test_reversible import logsumexp, two_level_fixture

    rows = list(two_level_fixture())
    hard = CalibratedGrowth(2, cap=3)
    for base, bits, y in rows[:cut]:
        _, leaf = hard.forecast(base, bits)
        hard.update(base, bits, y, leaf)

    shared = SharedPrior(hard)
    independent_local = ReversibleGrowth.at_deployment(hard)
    frozen = copy.deepcopy(hard)
    initial_splits = len(hard.events)
    frozen.cap = initial_splits + 1
    priors = (0.25, 0.25, 0.5)
    component_logs = [0.0] * 3
    joint_log = largest_component_error = largest_identity_error = 0.0
    nested_visits = 0
    for base, bits, y in rows[cut:]:
        p, visit = shared.forecast(base, bits)
        fp, frozen_leaf = frozen.forecast(base, bits)
        hp, hard_leaf = hard.forecast(base, bits)
        ap, local_visit = independent_local.forecast(base, bits)
        refs = (fp, hp, ap)
        offered = (visit.frozen_probability, visit.hard_probability, visit.local_probability)
        row_error = max(abs(x - z) for x, z in zip(refs, offered))
        largest_component_error = max(largest_component_error, row_error)
        nested_visits += int(len(visit.route.steps) >= 2)
        for j, ref in enumerate(refs):
            component_logs[j] += log_probability(ref, y)
        joint_log += log_probability(p, y)
        expected = logsumexp([math.log(w) + s for w, s in zip(priors, component_logs)])
        largest_identity_error = max(largest_identity_error, abs(joint_log - expected))
        frozen.update(base, bits, y, frozen_leaf)
        hard.update(base, bits, y, hard_leaf)
        independent_local.update(base, bits, y, local_visit)
        shared.update(base, bits, y, visit)
        assert shared.local.hard.events == hard.events

    assert largest_component_error < 1e-12
    assert largest_identity_error < 1e-10
    assert [e["sample"] for e in hard.events] == [32, 115]
    return {"warmup": cut, "scored_prefixes": len(rows) - cut,
            "post_cut_promotions": [e["sample"] for e in hard.events[initial_splits:]],
            "nested_visits": nested_visits, "max_component_error": largest_component_error,
            "max_identity_error_nats": largest_identity_error}


if __name__ == "__main__":
    results = [verify(cut) for cut in (15, 40)]
    assert results[0]["nested_visits"] > 0 and results[1]["nested_visits"] == 0
    print(json.dumps(results, indent=2))
