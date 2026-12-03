"""Independent batch likelihood and split reconstruction for the locked simulation."""

from dataclasses import dataclass
import hashlib
import heapq
import json
import math
from pathlib import Path
import random

import numpy as np


HERE = Path(__file__).resolve().parent
COARSE = np.arange(-2., 3.)
FINE = np.linspace(-2., 2., 33)
LOG2 = math.log(2)


def prefix(values):
    zeros = np.zeros((1,) + values.shape[1:])
    return np.concatenate([zeros, np.cumsum(values, axis=0)])


def log_marginal(scores):
    return np.logaddexp.reduce(scores, axis=-1) - math.log(scores.shape[-1])


def component_joint(initial, rows):
    """Prefixwise posterior-predictive log joint conditional on initial scores."""
    return log_marginal(initial + prefix(rows)) - log_marginal(initial)


def score_bank(ell, bits, incumbent, initial_sides):
    """Sum joint probabilities over the incumbent and J one-step models."""
    j = bits.shape[1]
    single = component_joint(incumbent, ell)
    members = [single - LOG2]
    for k in range(j):
        branch = np.zeros(len(ell) + 1)
        for side in (0, 1):
            active = (bits[:, k] == side)[:, None]
            branch += component_joint(initial_sides[k, side], ell * active)
        members.append(branch - math.log(2 * j))
    return np.diff(np.logaddexp.reduce(members, axis=0)), np.diff(single)


@dataclass
class Node:
    rows: np.ndarray
    inherited: np.ndarray
    node_id: int
    event: dict | None = None


class Reference:
    def __init__(self, bits, labels, logits, warm):
        self.bits, self.warm = bits, warm
        sign = 1 - 2 * labels[:, None]
        self.ell = -np.logaddexp(0, (logits[:, None] + COARSE) * sign)
        self.fine = -np.logaddexp(0, (logits[:, None] + FINE) * sign)
        self.nodes = {"": Node(np.arange(len(bits)), np.zeros(5), 0)}
        self.history = []
        self.gate_visits = {}
        self.deployment_routes = {}
        self.j = bits.shape[1]

    def first_crossing(self, address):
        rows = self.nodes[address].rows
        if len(rows) < 32:
            return None
        ell = self.ell[rows]
        n = np.arange(1, len(rows) + 1)
        null = np.cumsum(self.fine[rows], axis=0).max(axis=1) + n / 2048
        depth = len(address)
        threshold = math.log(self.j * 2**depth * (depth + 1) * (depth + 2) / .05)
        crossings = []
        for j, b in enumerate(self.bits[rows].T):
            right = np.cumsum(b)
            eligible = (right >= 16) & (n - right >= 16)
            if not np.any(eligible):
                continue
            score = sum(log_marginal(np.cumsum(ell * (b == side)[:, None], axis=0))
                        for side in (0, 1)) - null
            reached = np.flatnonzero(eligible & (score >= threshold))
            if len(reached):
                ix = reached[0]
                crossings.append((int(rows[ix]), -float(score[ix]), j, int(n[ix]), threshold, address))
        return min(crossings) if crossings else None

    def discover(self, cap=32):
        heap = []

        def search(address):
            event = self.first_crossing(address)
            if event is not None:
                heapq.heappush(heap, event)

        search("")
        while heap and len(self.history) < cap - 1:
            stop, neg_score, j, visits, level, address = heapq.heappop(heap)
            node = self.nodes[address]
            node.event = dict(address=address, node_id=node.node_id, depth=len(address), feature=j,
                              sample=stop + 1, visits=visits, log_evidence=-neg_score, threshold=level)
            self.history.append(node.event)
            before, after = node.rows[:visits], node.rows[visits:]
            assert before[-1] == stop
            for s in (0, 1):
                born = after[self.bits[after, j] == s]
                inherited = self.ell[before[self.bits[before, j] == s]].sum(axis=0)
                child = address + str(s)
                self.nodes[child] = Node(born, inherited, len(self.nodes))
                search(child)

    def paths(self):
        horizon = len(self.bits) - self.warm
        increments = {arm: np.zeros(horizon) for arm in ("hard", "local", "fixed", "frozen")}
        routes = np.full(horizon, -1, dtype=int)

        def subtree(address, commissioned):
            node = self.nodes[address]
            pre = node.rows[node.rows < self.warm] if commissioned else node.rows[:0]
            rows = node.rows[node.rows >= self.warm] if commissioned else node.rows
            incumbent = node.inherited + self.ell[pre].sum(axis=0)
            sides = np.zeros((self.j, 2, len(COARSE)))
            for j in range(self.j):
                for s in (0, 1):
                    sides[j, s] = self.ell[pre[self.bits[pre, j] == s]].sum(axis=0)
            parent, single = score_bank(self.ell[rows], self.bits[rows], incumbent, sides)
            hard = parent.copy()
            local = parent.copy()
            event = node.event
            if event is not None:
                n = np.searchsorted(rows, event["sample"], side="left")
                remain = rows[n:]
                self.gate_visits[node.node_id] = len(remain)
                branch = np.zeros(len(remain))
                for s in (0, 1):
                    child = address + str(s)
                    mask = self.bits[remain, event["feature"]] == s
                    assert np.array_equal(remain[mask], self.nodes[child].rows)
                    h, a, _, _ = subtree(child, False)
                    hard[n + np.flatnonzero(mask)] = h
                    branch[mask] = a
                local[n:] = np.diff(np.logaddexp(prefix(parent[n:]), prefix(branch)) - LOG2)
            return hard, local, parent, single

        def warm_routes(address):
            node = self.nodes[address]
            if node.event and node.event["sample"] <= self.warm:
                for s in (0, 1):
                    warm_routes(address + str(s))
                return
            rows = node.rows[node.rows >= self.warm] - self.warm
            self.deployment_routes[node.node_id] = address
            routes[rows] = node.node_id
            for arm, logs in zip(increments, subtree(address, True), strict=True):
                increments[arm][rows] = logs

        warm_routes("")
        assert min(routes) >= 0
        out = {k: -prefix(v) for k, v in increments.items()}
        out["global"] = LOG2 - np.logaddexp(-out["hard"], -out["fixed"])
        out["routewise"] = sum(LOG2 - np.logaddexp(prefix(increments["hard"] * (routes == rid)),
                                                    prefix(increments["fixed"] * (routes == rid)))
                               for rid in self.deployment_routes)
        out["ftrl"] = -prefix(self.ell[self.warm:, 2])
        return out, routes

    def joint_cell_loss(self):
        # Eight preallocated cells trained even before the deployment tree exists.
        codes = self.bits @ (2 ** np.arange(self.j))
        ell = self.ell[self.warm:]
        joint = np.zeros(len(ell) + 1)
        for cell in range(2**self.j):
            start = self.ell[:self.warm][codes[:self.warm] == cell].sum(axis=0)
            joint += component_joint(start, ell * (codes[self.warm:] == cell)[:, None])
        return -joint


def inputs(seed, condition):
    warm, n = 288, 4096
    bits = np.empty((warm + n, 3), dtype=int)
    labels = np.empty(warm + n, dtype=int)
    logits = np.empty(warm + n)
    gen = random.Random(seed)
    grad2, z, w = ([0.] * 9 for _ in range(3))
    for k in range(warm + n):
        if k < warm:
            c, x1, x2, x3, x4 = ((k >> j) & 1 for j in range(5))
        else:
            c, x1, x2, x3, x4 = (gen.getrandbits(1) for _ in range(5))
        a, b = x1 ^ x2, x3 ^ x4
        bits[k] = c, a, b
        ix = (0, 1+x1, 3+x2, 5+x3, 7+x4)
        logits[k] = sum(w[t] for t in ix)
        q = 1 / (1 + math.exp(-logits[k]))
        if k < warm:
            labels[k] = c if k < 32 else ((k >> 5) & 1) ^ c ^ a ^ b
        else:
            delta = {"nested": 2*(a+b-1), "one_step": 2*a-1, "null": 0}[condition]
            truth = 1 / (1 + math.exp(-logits[k] - delta))
            labels[k] = gen.random() < truth
        g = q - labels[k]
        for t in ix:
            old = grad2[t]
            grad2[t] += g*g
            z[t] += g - 5 * (math.sqrt(grad2[t])-math.sqrt(old)) * w[t]
            w[t] = -z[t]/(6 + 5*math.sqrt(grad2[t]))
    return bits, labels, logits


def close(observed, reference, what, tol=1e-7):
    error = float(np.max(np.abs(np.asarray(observed) - reference)))
    if error > tol or not np.isfinite(error):
        raise AssertionError(f"{what} maximum discrepancy {error:g} exceeds {tol:g}")
    return error


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_costs(ref, row):
    post = [e for e in ref.history if e["sample"] > ref.warm]
    n, j, g = len(ref.bits) - ref.warm, ref.j, len(post)
    cut = len(ref.deployment_routes)
    distinct = sum(rid in ref.gate_visits for rid in ref.deployment_routes)
    gates = sum(ref.gate_visits.values())
    affected = sum(ref.gate_visits.get(rid, 0) for rid in ref.deployment_routes)
    # Count eligible rows from every node's own visitation subsequence through
    # its triggering visit, including historical support already present at cut.
    reductions = 0
    for node in ref.nodes.values():
        rows = node.rows if node.event is None else node.rows[:node.event["visits"]]
        right = ref.bits[rows].cumsum(axis=0)
        total = np.arange(1, len(rows)+1)[:, None]
        valid = np.any((right >= 16) & (total-right >= 16), axis=1)
        reductions += int((valid & (rows >= ref.warm)).sum())
    leaf_count = cut + g
    assert leaf_count < 32
    bank_bytes = 8 * (5 + 10*j + 1 + j)
    search_bytes = 8 * (10*j + 2*j + 33)
    expected = {
        "scored": n, "feature_count": j, "candidate_side_updates": n*j,
        "eligible_evidence_reductions": reductions, "resets": 0, "warm_width": cut,
        "final_width": leaf_count, "postcut_promotions": g,
        "distinct_deployment_leaves_promoted": distinct, "nested_postcut_promotions": g-distinct,
        "postcut_retained_banks": g, "final_bank_count": cut + 2*g,
        "local_gate_visits": gates, "affected_visits": affected, "local_bank_visits": n+gates,
        "global_shared_bank_visits": n+affected, "hard_bank_visits": n, "fixed_bank_visits": n,
        "local_bank_component_visits": (j+1)*(n+gates), "local_bank_selected_side_visits": j*(n+gates),
        "hard_proposal_calibration_updates": n,
        "hard_proposal_bank_bytes": (search_bytes+40)*leaf_count + 8*j,
        "proposal_search_arrays_bytes": search_bytes*leaf_count, "per_bank_numeric_bytes": bank_bytes,
        "prediction_banks_numeric_bytes": bank_bytes*(cut+2*g), "local_gate_odds_numeric_bytes": 8*g,
        "global_gate_odds_numeric_bytes": 8, "fixed_bank_numeric_bytes": cut*bank_bytes,
        "hard_active_bank_numeric_bytes": bank_bytes*leaf_count,
        "global_shared_bank_numeric_bytes": bank_bytes*(leaf_count+distinct),
        "joint_cells_numeric_bytes": 40*2**j, "joint_cell_visits": n,
        "ftrl_coordinate_updates": n*5, "ftrl_final_coordinates": 9,
    }
    for key, value in expected.items():
        assert row["cost"][key] == value, (row["seed"], row["condition"], key, row["cost"][key], value)
    width = cut + sum(len(ref.bits)-e["sample"] for e in post)/n
    close(row["cost"]["mean_pre_forecast_width"], width, "mean width")


def audit_seed(seed, condition, row, traces):
    ref = Reference(*inputs(seed, condition), warm=288)
    ref.discover()
    paths, routes = ref.paths()
    paths["joint"] = ref.joint_cell_loss()
    check_costs(ref, row)
    errors = {}

    def compare(name, observed, expected):
        err = close(observed, expected, f"{seed}/{condition} {name}")
        errors[name] = max(errors.get(name, 0.), err)

    for event, independent in zip(row["events"], ref.history, strict=True):
        for k in ("node_id", "depth", "sample", "feature", "visits", "address"):
            assert event[k] == independent[k], (seed, condition, k, event, independent)
        for k in ("threshold", "log_evidence"):
            compare("event_" + k, event[k], independent[k])
    for arm in ("ftrl", "frozen", "fixed", "hard", "local", "global", "joint"):
        trial = traces[arm]
        assert len(trial) == len(paths[arm]) == 4097
        compare("prefix_" + arm, trial, paths[arm])
        compare("score_totals", row["loss"][arm], paths[arm][-1])
        for rid in ref.deployment_routes:
            selected = routes == rid
            record = row["routes"][str(rid)]
            assert record["visits"] == int(selected.sum())
            compare("routed_totals", record["loss"][arm], np.diff(paths[arm])[selected].sum())
    for rid in ref.deployment_routes:
        delta = np.diff(paths["hard"]-paths["fixed"])[routes == rid].sum()
        compare("signed_hard_minus_fixed", row["routes"][str(rid)]["hard_minus_fixed_nats"], delta)
    attr = row["attribution"]
    for key, expected in {
        "routewise_hard_fixed_nats": paths["routewise"][-1],
        "routewise_minus_global_nats": paths["routewise"][-1]-paths["global"][-1],
        "local_minus_routewise_nats": paths["local"][-1]-paths["routewise"][-1],
        "local_minus_global_nats": paths["local"][-1]-paths["global"][-1],
    }.items():
        compare("attribution", attr[key], expected)
    post = [e for e in ref.history if e["sample"] > ref.warm]
    first = post[0]["sample"] - ref.warm if post else len(routes)
    second = post[1]["sample"] - ref.warm if len(post) > 1 else len(routes)
    for arm in ("hard", "global", "local"):
        # The old predictor serves through the observation opening a split.
        compare("before_first_inclusive", traces[arm][:first+1], paths["fixed"][:first+1])
    compare("through_second_opening", traces["local"][:second+1], np.asarray(traces["global"][:second+1]))
    compare("global_joint_from_issued", traces["global"],
            LOG2 - np.logaddexp(-np.asarray(traces["fixed"]), -np.asarray(traces["hard"])))
    return errors, paths, ref


def main():
    from study import run_seed

    conditions = ("nested", "one_step", "null")
    replays, summaries, errors = {}, {}, {}
    for condition in conditions:
        replays[condition] = []
        diffs = []
        large = []
        events = []
        for seed in range(84600, 84624):
            row, traces = run_seed(seed, condition, return_traces=True)
            maxima, paths, ref = audit_seed(seed, condition, row, traces)
            replays[condition].append(row)
            for name, err in maxima.items():
                errors[name] = max(errors.get(name, 0.), err)
            diffs.append(paths["local"][-1]-paths["fixed"][-1])
            large.append(paths["local"][-1]-paths["joint"][-1])
            events.append(sum(e["sample"] > ref.warm for e in ref.history))
        mean = float(np.mean(diffs))
        radius = 1.96 * float(np.std(diffs, ddof=1)) / math.sqrt(len(diffs))
        summaries[condition] = {
            "seeds": len(diffs), "mean_local_minus_fixed_nats": mean,
            "paired_normal_95": [mean-radius, mean+radius],
            "mean_local_minus_joint_nats": float(np.mean(large)),
            "min_max_postcut_promotions": [min(events), max(events)],
        }
        print(f"Audited {condition}: {len(diffs)} streams", flush=True)
    saved = json.loads((HERE / "results.json").read_text())
    for condition in conditions:
        section = saved["conditions"][condition]
        assert section["seeds"] == replays[condition]
        claimed = section["summary"]["paired_cumulative_nats"]["local_minus_fixed"]
        verified = summaries[condition]
        err = close([claimed["mean"], *claimed["paired_95_normal"]],
                    [verified["mean_local_minus_fixed_nats"], *verified["paired_normal_95"]],
                    "primary paired interval")
        errors["primary_paired_mean_and_interval"] = max(errors.get("primary_paired_mean_and_interval", 0.), err)
    report = {
        "status": "PASS", "method": "Separately regenerated labels and online FTRL. "
            "Original lifetime split times were found from fresh-leaf prefix log likelihoods. "
            "Each bank's joint sums incumbent and two-sided marginal likelihoods with its own "
            "birth priors. Recursive integration at each later split scores the retained parent "
            "through the horizon. Compare every deployed arm at every prefix, every recorded "
            "split, each deployment route, and the signed route-weighting and nesting terms. "
            "Separately count proposal eligibility, each routed bank evaluation, and numeric state.",
        "n_seeded_runs": 72, "prefixes_per_arm_including_empty": 72*4097, "arms": 7,
        "largest_absolute_errors": errors, "conditions": summaries,
        "sha256": {f: sha(HERE / f) for f in ("PROTOCOL.md", "results.json", "study.py",
                                               "bank_growth.py", "audit.py")},
    }
    (HERE / "audit.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(f"All 72 streams passed, maximum discrepancy {max(errors.values()):.4g}")


if __name__ == "__main__":
    main()
