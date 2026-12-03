"""Run the independently registered four-slot finite check; emit JSON to stdout."""
import hashlib
import json
import math
from pathlib import Path
import platform
import sys
import time

import numpy as np


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "prototype"
sys.path.insert(0, str(SOURCE))
from cost_bank import CostBank, warm_root

J, B, BLOCK, WARM, T = 16, 4, 64, 256, 4096
P = 1 / (1 + math.exp(-2))
MODES = ("adaptive", "fixed", "full")


def warm_rows():
    for i in range(WARM):
        bits = tuple((i & (j + 1)).bit_count() % 2 for j in range(J))
        yield 0.5, bits, (i & 17).bit_count() % 2


def stream(i, null):
    rng = np.random.Generator(np.random.PCG64(641900 + i))
    bits = rng.integers(0, 2, size=(T, J))
    draw = rng.random(T)
    labels = (draw < 0.5) if null else np.where(draw < P, bits[:, i], 1 - bits[:, i])
    return bits, labels.astype(int)


class TracedRow:
    def __init__(self, values):
        self.values, self.reads = values, 0

    def __len__(self):
        return len(self.values)

    def __getitem__(self, j):
        self.reads += 1
        return self.values[j]


def log_sum(x):
    top = max(x)
    return top + math.log(math.fsum(math.exp(v - top) for v in x))


def integrated_loss(tree, selected, bits, y):
    # Integrated Bayes likelihood ratios against the 0.5 baseline in exact
    # sufficient-statistic form. This never calls the online bank or reads its
    # post-training weights. Apply the actual pre-cut conditional offset prior.
    g = np.arange(-2., 3)
    def marginal(ys, initial):
        delta = (ys.sum() - len(ys) / 2) * g - len(ys) * np.log(np.cosh(g / 2))
        return log_sum(initial + delta) - log_sum(initial)
    leaf = tree.nodes[0]
    terms = [math.log(0.5) + marginal(y, leaf.weights)]
    for j in selected:
        entry = math.log(0.5 / len(selected))
        for b in (0, 1):
            entry += marginal(y[bits[:, j] == b], leaf.searches[j, b])
        terms.append(entry)
    return len(y) * math.log(2) - log_sum(terms)


def trial(i, null, tree):
    bits, labels = stream(i, null)
    final = {}
    for mode in MODES:
        stamp = time.perf_counter_ns()
        model = CostBank(tree, mode=mode, budget=B, block=BLOCK, margin=math.log(10))
        setup_ns = time.perf_counter_ns() - stamp
        initial = model.accounting()
        resident = initial["selected"]["0"]
        assert len(resident) == {"adaptive": B - 1, "fixed": B, "full": J}[mode]
        forecast_ns = update_ns = 0
        history = []
        changes = []
        reads = [0, 0]
        peak = initial["state_array_bytes"]
        previous = list(resident)
        for step, (x, y) in enumerate(zip(bits, labels), 1):
            label = int(y)
            if i == 0:
                x = TracedRow(x)
            stamp = time.perf_counter_ns()
            p, ticket = model.forecast(0.5, x)
            issued = time.perf_counter_ns()
            if i == 0:
                reads[0] += x.reads
                x.reads = 0
            model.update(0.5, x, label, ticket)
            updated = time.perf_counter_ns()
            if i == 0:
                reads[1] += x.reads
            forecast_ns += issued - stamp
            update_ns += updated - issued
            history.append(-math.log(p) if label else -math.log1p(-p))
            if step % BLOCK == 0:
                now = model.accounting()
                peak = max(peak, now["state_array_bytes"])
                current = now["selected"]["0"]
                if set(previous) != set(current):
                    changes.append({"step": step, "served": list(current)})
                previous = list(current)
        end = model.accounting()
        size = J if mode == "full" else B
        assert end["candidate_forecasts"] == end["candidate_updates"] == T * size
        assert end["incumbent_forecasts"] == end["incumbent_updates"] == T
        assert end["proposal_reviews"] == (T // BLOCK if mode == "adaptive" else 0)
        assert end["proposal_forecasts"] == end["proposal_updates"] == (T if mode == "adaptive" else 0)
        assert end["promotions"] == len(changes)
        if i == 0:
            assert reads == [T * size] * 2
        loss, early = math.fsum(history), math.fsum(history[:128])
        error = None
        if mode != "adaptive":
            error = max(abs(loss - integrated_loss(tree, resident, bits, labels)),
                        abs(early - integrated_loss(tree, resident, bits[:128], labels[:128])))
            assert error < 1e-7
        final[mode] = {"loss": loss, "loss_first_128": early, "commissioning": initial, "final": end,
                       "admissions": changes, "peak_array_bytes": peak, "batch_marginal_error": error,
                       "independently_counted_feature_reads_forecast_update": reads if i == 0 else None,
                       "commission_ns": setup_ns, "mean_forecast_us": forecast_ns / T / 1000,
                       "mean_update_us": update_ns / T / 1000}
    return {"seed": 641900 + i, "signal_if_selective": i, "arms": final}


def summarize(rows):
    def mean(numbers):
        return math.fsum(numbers) / len(rows)
    summary = {}
    for arm in MODES:
        group = [r["arms"][arm] for r in rows]
        summary[arm] = {key: mean([r[key] for r in group]) for key in
                        ("loss", "loss_first_128", "mean_forecast_us", "mean_update_us", "peak_array_bytes")}
        summary[arm]["mean_nats_per_visit"] = summary[arm]["loss"] / T
        summary[arm]["mean_promotions"] = mean([r["final"]["promotions"] for r in group])
        summary[arm]["initial_contains_signal_if_selective"] = sum(
            r["signal_if_selective"] in r["arms"][arm]["commissioning"]["selected"]["0"] for r in rows)
        summary[arm]["final_contains_signal_if_selective"] = sum(
            r["signal_if_selective"] in r["arms"][arm]["final"]["selected"]["0"] for r in rows)
    for arm in ("fixed", "full"):
        delta = [r["arms"]["adaptive"]["loss"] - r["arms"][arm]["loss"] for r in rows]
        summary["adaptive_minus_" + arm] = {
            "mean_cumulative_nats": mean(delta), "mean_per_case": mean(delta) / T,
            "first_128_mean_per_case": (summary["adaptive"]["loss_first_128"] -
                                        summary[arm]["loss_first_128"]) / 128,
            "wins_ties_losses": [sum(d < -1e-8 for d in delta), sum(abs(d) <= 1e-8 for d in delta),
                                 sum(d > 1e-8 for d in delta)]}
    summary["within_full_0_001"] = summary["adaptive_minus_full"]["mean_per_case"] <= 0.001
    return summary


if __name__ == "__main__":
    stamp = time.perf_counter_ns()
    tree = warm_root(J, warm_rows())
    warm_ns = time.perf_counter_ns() - stamp
    entropy = -P * math.log(P) - (1 - P) * math.log1p(-P)
    out = {"shape": {"J": J, "B": B, "warm": WARM, "post": T, "seeds": [641900, 641915]},
           "unobserved_identity_selective": {"signal_agreement": P, "dense_oracle_entropy": entropy,
               "any_precommitted_four_feature_expected_loss_floor": math.log(2) - B / J * (math.log(2) - entropy)},
           "base_loss_per_post_stream": T * math.log(2),
           "input_bits_generated_per_stream": {"warm": WARM * J, "post": T * J},
           "common_warm_accounting": tree.warm_accounting, "shared_warm_build_ns_including_inputs": warm_ns,
           "protocol_sha256": hashlib.sha256((HERE / "CHECK_PROTOCOL.md").read_bytes()).hexdigest(),
           "cost_bank_sha256": hashlib.sha256((SOURCE / "cost_bank.py").read_bytes()).hexdigest(),
           "python": platform.python_version(), "numpy": np.__version__}
    for condition in ("selective", "null"):
        rows = [trial(i, condition == "null", tree) for i in range(J)]
        out[condition] = {"summary": summarize(rows), "rows": rows}
    print(json.dumps(out, indent=2, allow_nan=False))
