"""Verify one-admission and primary bank path losses against the offline block integral."""
from collections import Counter
import json
import math
import sys
from time import perf_counter_ns

from lead_blocks import HERE, R6, CalibratedGrowth, OnlineLogistic, get_rows, np, commission, route_loss
sys.path.insert(0, str(R6 / "prototype"))
from cost_bank import CostBank


class AdmitOnce(CostBank):
    """Keep all old experts at the first admission; thereafter use all slots for serving."""
    def __init__(self, warm):
        super().__init__(warm, mode="adaptive", budget=4)
        self.admissions = {}

    def _review(self, route, slate):
        if slate.scores[-1] - np.min(slate.scores[:-1]) < self.margin:
            return super()._review(route, slate)
        self._work["proposal_reviews"] += 1
        self._work["review_score_reads"] += len(slate.scores) + 1
        self._work["promotions"] += 1
        self.admissions[route] = self._work["update_calls"]
        mix = slate.mixture
        slate.mixture = np.r_[mix - np.logaddexp.reduce(mix) - math.log(2), -math.log(2)]
        slate.scores = np.empty(0)
        slate.block_visits = 0

    def update(self, base, bits, y, ticket):
        self._probe = ticket.route not in self.admissions
        super().update(base, bits, y, ticket)


def verify(name):
    base, warm, arms = OnlineLogistic(), None, {}
    offline = json.loads((HERE / f"lead_{name}.json").read_text())
    losses, timings = {}, {}
    visits = Counter()
    actual_events = {}
    for _, bits, tags, y, deployed in get_rows(name):
        q = base.forecast(tags)
        if warm is None:
            warm = CalibratedGrowth(len(bits))
        if not deployed:
            _, node = warm.forecast(q, bits)
            warm.update(q, bits, y, node)
        else:
            if not arms:
                for key, mode in (("replace", "adaptive"), ("fixed", "fixed"), ("full", "full")):
                    arms[key] = CostBank(warm, mode, budget=4)
                arms["admit"] = AdmitOnce(warm)
                losses = {key: [] for key in arms}
                timings = {key: [0, 0] for key in arms}
            forecasts = {}
            for key, arm in arms.items():
                start = perf_counter_ns()
                forecasts[key] = arm.forecast(q, bits)
                timings[key][0] += perf_counter_ns() - start
            for key, arm in arms.items():
                p, ticket = forecasts[key]
                losses[key].append(-math.log(p) if y else -math.log1p(-p))
                if key == "admit":
                    visits[ticket.route] += 1
                start = perf_counter_ns()
                arm.update(q, bits, y, ticket)
                timings[key][1] += perf_counter_ns() - start
            promotion = arms["replace"].last_promotion
            if promotion and promotion["step"] == sum(visits.values()):
                node = promotion["route"]
                actual_events.setdefault(node, {})[visits[node]] = dict(promotion)
        base.update(tags, q, y)
    report = {}
    for key, arm in arms.items():
        expected = offline["arms"][key]
        work = arm.accounting()
        loss = math.fsum(losses[key])
        err = loss - expected["loss"]
        nominal_err = err
        tie_decisions = 0
        if key == "replace" and abs(err) >= 1e-6:
            warmed, rows = commission(name)
            block_losses = []
            for node, group in rows.items():
                checked_loss, c, _ = route_loss(warmed.nodes[node], group, key, actual_events.get(node, {}))
                tie_decisions += c["roundoff_tie_resolutions"]
                block_losses.append(checked_loss)
            err = loss - math.fsum(block_losses)
            expected = dict(expected, events=actual_events)
        assert abs(err) < 1e-6, (name, key, loss, err)
        record = {k: work[k] for k in ("candidate_forecasts", "candidate_updates", "proposal_forecasts",
                                       "proposal_updates", "proposal_reviews", "state_array_bytes", "promotions")}
        assert work["candidate_forecasts"] == expected["candidate_forecasts"]
        assert work["candidate_updates"] == expected["candidate_updates"]
        assert work["proposal_forecasts"] == work["proposal_updates"] == expected["work"].get("shadow_candidate_pairs", 0)
        assert work["proposal_reviews"] == expected["work"].get("reviews", 0)
        assert work["promotions"] == sum(map(len, expected["events"].values()))
        report[key] = dict(loss=loss, online_minus_batch=err, online_minus_unconstrained_batch=nominal_err,
                           equivalent_tie_resolutions=tie_decisions, **record,
                           us_per_case_one_pass=[t/(1000*offline["n"]) for t in timings[key]])
    treated = sum(bool(events) for events in offline["arms"]["admit"]["events"].values())
    delta = report["admit"]["loss"] - offline["arms"]["fixed_three"]["loss"]
    assert delta <= treated * math.log(2) + 1e-6
    print(name, {k: (round(v["loss"], 5), v["candidate_updates"]) for k, v in report.items()}, flush=True)
    return {"n": sum(visits.values()), "route_visits": dict(visits), "online": report,
            "admit_minus_always_top_three": delta, "one_bit_per_admission_bound": treated * math.log(2)}


if __name__ == "__main__":
    names = sys.argv[1:] or ["i94", "beijing", "jc", "air"]
    for stream in names:
        result = verify(stream)
        (HERE / f"lead_online_{stream}.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
