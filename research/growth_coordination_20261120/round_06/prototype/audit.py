"""Independently measure retained objects, logical work and runtime on a diagnostic stream."""

from collections import Counter
from dataclasses import fields, is_dataclass
import gc
import hashlib
import json
import math
from pathlib import Path
import platform
import statistics
import sys
import time
import types
from types import SimpleNamespace

import numpy as np


HERE = Path(__file__).resolve().parent
J, K, BLOCK = 12, 4, 64
WARM, DEPLOY = 768, 2048
MODES = ("adaptive", "fixed", "full")


def diagnostic_rows():
    """Construct two deterministic routes and shift the useful bit after commissioning."""
    rng = np.random.default_rng(772106)
    rows = []
    for i in range(WARM + DEPLOY):
        bits = rng.integers(2, size=J)
        route = i % 2
        bits[0] = route
        base = float(rng.uniform(.30, .70))
        signal = (1 if i < WARM else 7) + route
        y = int(bits[signal]) ^ int(rng.random() < .08)
        rows.append((base, bits, y))
    return rows[:WARM], rows[WARM:]


def make_warm(rows):
    """Force two distinct routes, independently train and check per-leaf warm likelihoods."""
    from cost_bank import warm_root
    nodes = [(0, 1)]
    ranks = {}
    acquisition = {}
    offsets = np.arange(-2., 3.)
    for side in (0, 1):
        sub = [r for r in rows if int(r[1][0]) == side]
        fitted = warm_root(J, sub)
        acquisition[side + 1] = fitted.warm_accounting
        assert fitted.warm_accounting["candidate_updates"] == J * len(sub)
        assert fitted.warm_accounting["offset_writes"] == 5 * (J + 1) * len(sub)
        assert fitted.warm_accounting["state_array_bytes"] == 8 * (5 + 10 * J)
        leaf = fitted.nodes[0]
        by_side = np.zeros((J, 2, 5))
        common = np.zeros(5)
        for base, bits, y in sub:
            incr = np.log((1 / (1 + ((1-base) / base) * np.exp(-offsets))) / base) if y else (
                np.log((1 / (1 + (base / (1-base)) * np.exp(offsets))) / (1-base)))
            common += incr
            for j in range(J):
                by_side[j, int(bits[j])] += incr
        np.testing.assert_allclose(by_side, leaf.searches, rtol=1e-12, atol=2e-12)
        np.testing.assert_allclose(common, leaf.weights, rtol=1e-12, atol=2e-12)
        evidence = np.logaddexp.reduce(by_side, axis=-1).sum(axis=-1)
        ranks[side + 1] = sorted(range(J), key=lambda j: (-evidence[j], j))
        nodes.append(leaf)
    return SimpleNamespace(j=J, nodes=nodes), ranks, acquisition


def clock_runs(factory, rows):
    """Measure forecast and update separately; receipt generation and warm fitting are outside."""
    timed = MODES + ("bare_legacy_full",)
    times = {mode: {"forecast": [], "update": []} for mode in timed}
    orders = [timed[i:] + timed[:i] for i in range(len(timed))]
    for modes in orders:
        for mode in modes:
            model = factory(mode)
            durations = [0, 0]
            gc.collect()
            legacy = mode == "bare_legacy_full"
            for base, bits, y in rows:
                start = time.perf_counter_ns()
                _, ticket = model.forecast(base, bits)
                stop = time.perf_counter_ns()
                if legacy:
                    model.update(base, y, ticket)
                else:
                    model.update(base, bits, y, ticket)
                end = time.perf_counter_ns()
                durations[0] += stop - start
                durations[1] += end - stop
            for key, duration in zip(("forecast", "update"), durations, strict=True):
                times[mode][key].append(duration)
    return {m: {k: {"samples_ns": v, "median_us_per_row": statistics.median(v) / len(rows) / 1000}
                for k, v in measurements.items()} for m, measurements in times.items()}


def retained_state(model):
    """Traverse one model's reachable data, charging shared buffers and objects once."""
    visited = set()
    state = Counter()
    ignored = (type, types.ModuleType, types.FunctionType, types.MethodType)

    def walk(obj):
        if id(obj) in visited or isinstance(obj, ignored):
            return
        visited.add(id(obj))
        state["reachable_bytes"] += sys.getsizeof(obj)
        if isinstance(obj, np.ndarray):
            if obj.base is None:
                state["owned_array_bytes"] += obj.nbytes
            else:
                walk(obj.base)
        elif isinstance(obj, dict):
            for key, value in obj.items():
                walk(key)
                walk(value)
        elif isinstance(obj, (tuple, list, set, frozenset)):
            for value in obj:
                walk(value)
        elif hasattr(obj, "__dict__"):
            walk(vars(obj))
        elif is_dataclass(obj):
            for member in fields(obj):
                walk(getattr(obj, member.name))
        elif hasattr(type(obj), "__slots__"):
            slots = type(obj).__slots__
            for name in (slots,) if isinstance(slots, str) else slots:
                if hasattr(obj, name):
                    walk(getattr(obj, name))

    walk(model)
    return dict(state)


class CountReads:
    """Report each feature value fetched through an ordinary indexable input."""

    def __init__(self, bits):
        self.bits = bits
        self.read = []

    def __len__(self):
        return len(self.bits)

    def __getitem__(self, j):
        value = self.bits[j]
        if isinstance(j, slice):
            self.read.extend(range(*j.indices(len(self.bits))))
        else:
            self.read.append(int(j))
        return value

    def __iter__(self):
        for j in range(len(self.bits)):
            yield self[j]


def selected(report):
    return {int(node): tuple(int(j) for j in features) for node, features in report["selected"].items()}


def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def marginal_full_loss(tree, rows):
    """Integrate likelihoods over five offsets and the warm component prior in batch."""
    offsets = np.arange(-2., 3.)
    logsum = np.logaddexp.reduce
    total = 0.
    for side in (0, 1):
        leaf = tree.nodes[1 + side]
        served = np.zeros(5)
        split = np.zeros((J, 2, 5))
        for base, bits, y in rows:
            if bits[0] != side:
                continue
            q = 1 / (1 + np.exp(-offsets) * (1-base) / base)
            loglik = np.log(q) if y else np.log1p(-q)
            served += loglik
            split[np.arange(J), bits] += loglik
        incumbent = logsum(leaf.weights + served) - logsum(leaf.weights)
        candidates = (logsum(leaf.searches + split, axis=2) - logsum(leaf.searches, axis=2)).sum(axis=1)
        total -= logsum(np.r_[incumbent - math.log(2), candidates - math.log(2*J)])
    return float(total)


def inspect_mode(mode, tree, factory, rows, warm_ranks):
    from fixed_bank import FixedBank

    head = factory(mode)
    reference = FixedBank(tree) if mode == "full" else None
    initial_report = head.accounting()
    initial_memory = retained_state(head)
    peak_memory = initial_memory.copy()
    initial_features = selected(initial_report)
    served_n = K - 1 if mode == "adaptive" else K if mode == "fixed" else J
    allocated = J if mode == "full" else K
    leaf_count = len(warm_ranks)
    ranked = 0 if mode == "full" else J * leaf_count
    commission = initial_report["commission"]
    assert commission["ranked_candidates"] == ranked
    assert commission["ranking_offset_entries"] == 10 * ranked
    assert commission["selection_scan_entries"] == K * ranked
    assert commission["side_weights_copied"] == leaf_count * allocated * 10
    for node, features in initial_features.items():
        expected = list(range(J)) if mode == "full" else warm_ranks[node][:served_n]
        assert set(features) == set(expected), (mode, node, features, expected)
    incurred = Counter()
    change_rows = []
    largest_full_error = 0.
    losses = []
    visits = Counter()
    previous = initial_features
    last_report = initial_report
    for i, (base, bits, y) in enumerate(rows, start=1):
        tracer = CountReads(bits)
        p, ticket = head.forecast(base, tracer)
        incurred["feature_value_reads_forecast"] += len(tracer.read)
        tracer.read.clear()
        head.update(base, tracer, y, ticket)
        incurred["feature_value_reads_update"] += len(tracer.read)
        if reference is not None:
            q, ref_ticket = reference.forecast(base, bits)
            largest_full_error = max(largest_full_error, abs(q - p))
            reference.update(base, y, ref_ticket)
            losses.append(-math.log(p) if y else -math.log1p(-p))
        report = head.accounting()
        node = 1 + int(bits[0])
        visits[node] += 1
        current = selected(report)
        if mode == "adaptive" and visits[node] % BLOCK == 0:
            probe = last_report["challengers"][str(node)]
            while True:
                probe = (probe + 1) % J
                if probe in current[node]:
                    incurred["proposal_membership_comparisons"] += current[node].index(probe) + 1
                else:
                    incurred["proposal_membership_comparisons"] += len(current[node])
                    break
            assert probe == report["challengers"][str(node)]
        for route in current:
            if current[route] != previous[route]:
                assert mode == "adaptive" and route == node and visits[route] % BLOCK == 0
                change_rows.append(i)
        previous = current
        last_report = report
        count = K if mode != "full" else J
        assert report["candidate_forecasts"] == i * count
        assert report["candidate_updates"] == i * count
        assert report["incumbent_forecasts"] == report["incumbent_updates"] == i
        assert report["proposal_forecasts"] == report["proposal_updates"] == (i if mode == "adaptive" else 0)
        assert report["served_candidate_forecasts"] == report["served_candidate_updates"] == i * served_n
        assert report["mixture_forecast_terms"] == report["mixture_score_updates"] == i * (served_n + 1)
        assert report["offset_weight_updates"] == i * 5 * (count + 1)
        assert report["forecast_route_decisions"] == i
        assert report["update_route_decisions"] == (0 if mode == "full" else i)
        expected_external_reads = i * (J if mode == "full" else K + 1)
        assert incurred["feature_value_reads_update"] == incurred["feature_value_reads_forecast"] == expected_external_reads
        memory = retained_state(head)
        for metric, amount in memory.items():
            peak_memory[metric] = max(peak_memory[metric], amount)
        assert report["state_array_bytes"] == memory["owned_array_bytes"], (
            mode, report["state_array_bytes"], memory["owned_array_bytes"])
    assert report["promotions"] == len(change_rows), (mode, report["promotions"], len(change_rows))
    reviews = sum(n // BLOCK for n in visits.values()) if mode == "adaptive" else 0
    assert report["proposal_reviews"] == reviews
    assert report["review_score_reads"] == (K + 1) * reviews
    assert report["proposal_membership_comparisons"] == incurred["proposal_membership_comparisons"]
    assert report["proposal_side_reset_writes"] == reviews * 10
    assert report["proposal_score_reset_writes"] == reviews * K
    assert report["promotion_side_copy_writes"] == len(change_rows) * 10
    assert report["mixture_reset_writes"] == len(change_rows) * (served_n + 2)
    assert report["proposal_score_additions"] == (len(rows) * K if mode == "adaptive" else 0)
    comparison = {}
    if mode == "full":
        batched = marginal_full_loss(tree, rows)
        discrepancy = abs(batched - math.fsum(losses))
        assert largest_full_error <= 1e-12 and discrepancy < 2e-8
        comparison = {"maximum_legacy_forecast_discrepancy": largest_full_error,
                      "prequential_full_nats": math.fsum(losses), "batch_marginal_full_nats": batched,
                      "absolute_discrepancy_nats": discrepancy}
    return {"initial_served": initial_features, "final_served": current,
            "route_visits": visits, "promotion_rows_from_changed_ids": change_rows,
            "independent_reviews": reviews, "counter_checks_each_prefix": True,
            "independent_observed_work": dict(incurred), "commissioned_state": initial_memory,
            "peak_postupdate_state": peak_memory, "final_state": memory,
            "accounting": report, **comparison}


def main():
    from cost_bank import CostBank
    import fixed_bank

    warm, deployment = diagnostic_rows()
    tree, ranks, warm_work = make_warm(warm)

    def factory(mode):
        if mode == "bare_legacy_full":
            return fixed_bank.FixedBank(tree)
        return CostBank(tree, mode=mode, budget=K, block=BLOCK)

    arms = {mode: inspect_mode(mode, tree, factory, deployment, ranks) for mode in MODES}
    adaptive = arms["adaptive"]
    assert adaptive["promotion_rows_from_changed_ids"], "expected a nonvacuous admission audit"
    h = hashlib.sha256()
    for base, bits, y in warm + deployment:
        h.update(np.asarray(base, dtype=">f8").tobytes())
        h.update(bytes(int(x) for x in bits))
        h.update(bytes([y]))
    paths = (Path(__file__).resolve(), HERE / "cost_bank.py", Path(fixed_bank.__file__).resolve())
    doc = {
        "status": "PASS", "fixture": "Two synthetic routes with distinct warm and post-cut signals.",
        "seed": 772106, "dictionary_size": J, "candidate_cap": K, "route_review_interval": BLOCK,
        "warm_visits": len(warm), "deployment_visits": len(deployment),
        "warm_acquisition_by_route": warm_work,
        "independently_counted_warm_candidate_side_updates": len(warm) * J,
        "input_sha256_big_endian_base_bits_label": h.hexdigest(),
        "arms": arms, "wall_time": clock_runs(factory, deployment),
        "timing_scope": "Four rotated arm orders on the same precomputed NumPy inputs, with separate "
                        "perf_counter_ns intervals around each forecast and update. Includes input validation "
                        "and bookkeeping where performed. Bare legacy full calls the unchanged FixedBank "
                        "directly without the new wrapper's validation, single-use ticket and counters. "
                        "Excludes fixture construction, model commissioning, accounting() snapshots, external "
                        "FTRL and I/O. Values are specific to this machine and include clock-call overhead.",
        "memory_scope": "The data-object walk deduplicates by identity, includes NumPy owning buffers "
                        "and Python objects reachable through the model, and excludes type/module code "
                        "and globals. The peak is over commissioned and every completed update. Transient "
                        "tickets, temporary allocations, process RSS and allocator overhead are outside it.",
        "bit_read_scope": "Feature value fetches through a diagnostic Python sequence; NumPy-vector "
                          "inputs used in timing can have different conversion overhead. Values cover the "
                          "complete call including validation and any ticket checks.",
        "full_loss_check": "Batch each route's Bernoulli likelihoods under every offset and both sides "
                           "of each candidate. Integrate against its conditional warm posteriors "
                           "and the original component prior, then add route losses.",
        "versions": {"python": platform.python_version(), "numpy": np.__version__,
                     "platform": platform.platform(), "machine": platform.machine()},
        "source_sha256": {str(f.relative_to(HERE.parents[3])): hash_file(f) for f in paths},
    }
    (HERE / "audit.json").write_text(json.dumps(doc, indent=2, allow_nan=False) + "\n")
    print(f"Audited {len(deployment)} paired visits, {len(adaptive['promotion_rows_from_changed_ids'])} "
          f"admissions, and full-bank marginal loss with {arms['full']['absolute_discrepancy_nats']:.3g} nat error.")


if __name__ == "__main__":
    main()
