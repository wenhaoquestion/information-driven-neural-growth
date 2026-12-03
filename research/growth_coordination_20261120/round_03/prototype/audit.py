"""Reconstruct each detector from threshold crossings in batch Bernoulli likelihoods.

Only the optional online trace comparison imports the study runner. The event,
loss and cost reference calculations use independently regenerated observations,
an explicit additive FTRL recursion, and complete-window likelihoods.
"""

import hashlib
import json
import math
from pathlib import Path
import random

import numpy as np


HERE = Path(__file__).resolve().parent
MODES = ("lifetime", "reset_once", "epoch")
COARSE = np.arange(-2., 3.)
FINE = np.linspace(-2., 2., 33)
LOG2 = math.log(2.)


def inputs(warm, seed, condition):
    n = warm + 3072
    bit = np.empty(n, dtype=int)
    labels = np.empty(n, dtype=int)
    logits = np.empty(n)
    rng = random.Random(seed)
    n_grad, z, w = ([0.] * 5 for _ in range(3))
    for k in range(n):
        if k < warm:
            x, t = k % 2, (k // 2) % 2
        else:
            x, t = rng.getrandbits(1), rng.getrandbits(1)
        bit[k] = x ^ t
        tags = (0, 1 + x, 3 + t)
        logits[k] = sum(w[tag] for tag in tags)
        p = 1 / (1 + math.exp(-logits[k]))
        if k < warm:
            labels[k] = (k // 4) % 2
        else:
            s = k + 1 - warm
            on = s >= 902 and (condition == "sustained" or (condition == "transient" and s < 1286))
            logit_truth = logits[k] + (2 * bit[k] - 1 if on else 0)
            labels[k] = int(rng.random() < 1 / (1 + math.exp(-logit_truth)))
        g = p - labels[k]
        for tag in tags:
            old = n_grad[tag]
            n_grad[tag] += g * g
            z[tag] += g - 5 * (math.sqrt(n_grad[tag]) - math.sqrt(old)) * w[tag]
            w[tag] = -z[tag] / (6 + 5 * math.sqrt(n_grad[tag]))
    return bit, labels, logits


def prefix(values):
    return np.concatenate([np.zeros_like(values[:1]), np.cumsum(values, axis=0)])


def log_marginal(values):
    return np.logaddexp.reduce(values, axis=-1) - math.log(values.shape[-1])


def log_likelihood(logits, y, grid):
    shifted = logits[:, None] + grid
    # Log probability of the observed outcome under each of the offset logits.
    return -np.logaddexp(0., shifted * (1 - 2 * y[:, None]))


class Reference:
    def __init__(self, warm, seed, condition):
        self.warm = warm
        bit, y, logits = inputs(warm, seed, condition)
        self.end = len(bit)
        self.right = prefix(bit)
        ell = log_likelihood(logits, y, COARSE)
        self.coarse = prefix(ell)
        self.fine = prefix(log_likelihood(logits, y, FINE))
        self.side = [prefix((bit == b)[:, None] * ell) for b in (0, 1)]
        self.frozen_joint = log_marginal(self.coarse)
        self.ftrl_joint = self.coarse[:, 2]
        assert self.crossing(0, warm, 0, None) is None, "warm root unexpectedly promoted"

    def crossing(self, start, end, skip, epoch):
        """First qualifying prefix. start/end count consumed observations."""
        times = np.arange(start + 1, end + 1)
        n = times - start
        right = self.right[times] - self.right[start]
        eligible = (times > skip) & (right >= 16) & (n - right >= 16)
        threshold = math.log(40.)
        if epoch is not None:
            threshold += math.log(epoch * (epoch + 1))
        side_joint = sum(log_marginal(side[times] - side[start]) for side in self.side)
        null = (self.fine[times] - self.fine[start]).max(axis=1) + n / 2048
        evidence = side_joint - null
        hits = np.flatnonzero(eligible & (evidence >= threshold))
        if hits.size:
            i = hits[0]
            return {"sample": int(times[i]), "epoch": epoch, "visits": int(n[i]),
                    "threshold": threshold, "log_evidence": float(evidence[i]),
                    "depth": 0, "feature": 0, "node_id": 0, "window_start": start}
        return None

    def locate(self, mode):
        if mode != "epoch":
            return self.crossing(0 if mode == "lifetime" else self.warm,
                                 self.end, self.warm, None), 0
        start, epoch, resets = self.warm, 1, 0
        while start < self.end:
            length = epoch_length(epoch)
            end = min(self.end, start + length)
            event = self.crossing(start, end, start, epoch)
            if event is not None:
                return event, resets
            if end - start == length:
                resets += 1
            start, epoch = end, epoch + 1
        return None, resets

    def paths(self, mode):
        event, resets = self.locate(mode)
        cut = self.warm
        parent = self.frozen_joint[cut:] - self.frozen_joint[cut]
        hard = parent.copy()
        if event is not None:
            stop, start = event["sample"], event["window_start"]
            joint = np.zeros(self.end - stop + 1)
            for side in self.side:
                # Each child starts with just its side's likelihood from the
                # opening search bank and keeps learning on subsequent visits.
                member = log_marginal(side[stop:] - side[start])
                joint += member - member[0]
            hard[stop - cut:] = parent[stop - cut] + joint
            if mode == "epoch":
                right = int(self.right[-1] - self.right[stop])
                resets += completed_banks(right) + completed_banks(self.end - stop - right)
        local = np.logaddexp(parent, hard) - LOG2
        shared = np.logaddexp.reduce(np.array([parent - 2 * LOG2, hard - 2 * LOG2, local - LOG2]), axis=0)
        np.testing.assert_allclose(local, shared, rtol=0, atol=2e-12)
        return event, resets, {"hard": -hard, "shared": -shared, "local": -local}


def epoch_length(e):
    return math.ceil(128 + 128 * math.log(e))


def completed_banks(visits):
    k = 1
    while visits >= epoch_length(k):
        visits -= epoch_length(k)
        k += 1
    return k - 1


def check_close(a, b, label, tol=2e-7):
    error = float(np.abs(np.asarray(a) - np.asarray(b)).max())
    if not error <= tol:
        raise AssertionError(f"{label} discrepancy {error}, tolerance {tol}")
    return error


def audit_seed(warm, seed, condition, online, traces):
    reference = Reference(warm, seed, condition)
    paths = {"ftrl": reference.ftrl_joint[warm] - reference.ftrl_joint[warm:],
             "frozen": reference.frozen_joint[warm] - reference.frozen_joint[warm:]}
    errors = {}
    def compare(kind, observed, expected):
        errors[kind] = max(errors.get(kind, 0.), check_close(observed, expected, kind))

    for mode in MODES:
        event, resets, members = reference.paths(mode)
        mode_row = online["modes"][mode]
        observed = mode_row["events"]
        assert len(observed) == int(event is not None), (warm, seed, condition, mode)
        if event is not None:
            obs = observed[0]
            for field in ("sample", "epoch", "visits", "depth", "feature", "node_id"):
                assert obs[field] == event[field], (warm, seed, condition, mode, field)
            assert obs["deployment_visit"] == event["sample"] - warm
            compare("log_evidence", obs["log_evidence"], event["log_evidence"])
            compare("threshold", obs["threshold"], event["threshold"])
        for key, values in members.items():
            paths[f"{mode}_{key}"] = values
        # Compare the actual shared-prior path with its independently scored
        # joint components, then compare each component with the batch model.
        joint = np.logaddexp.reduce([
            -np.asarray(traces["frozen"]) - 2 * LOG2,
            -np.asarray(traces[f"{mode}_hard"]) - 2 * LOG2,
            -np.asarray(traces[f"{mode}_local"]) - LOG2,
        ], axis=0)
        compare("online_shared_joint", traces[f"{mode}_shared"], -joint)
        check_counters(mode_row, mode, event, resets, warm)

    for arm, values in paths.items():
        assert len(traces[arm]) == 3073
        compare("prefix_" + arm, traces[arm], values)
        for window, start, end in (("all", 0, 3072), ("pre", 0, 901),
                                   ("pulse", 901, 1285), ("tail", 1285, 3072)):
            if arm in online["loss"][window]:
                compare("period_totals", online["loss"][window][arm], values[end] - values[start])
    return errors, {k: v[-1] for k, v in paths.items()}


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_counters(row, mode, event, resets, warm):
    split = int(event is not None)
    routed = 0 if event is None else 3072 + warm - event["sample"]
    assert row["epoch_resets"] == resets
    assert row["cut_resets"] == int(mode != "lifetime")
    assert row["candidate_side_updates"] == 3072
    assert row["hard_calibrator_visit_pairs"] == 3072
    assert row["shared_calibrator_visit_pairs"] == 3072 + routed
    assert row["local_gate_and_policy_mixture_visits"] == routed
    state = row["state"]
    assert state["leaves_search_banks"] == 1 + split
    assert state["epoch_index_entries"] == (1 + split if mode == "epoch" else 0)
    # One five-offset served array, two five-offset shadows, two int64 counts,
    # and a 33-offset null grid. All entries are 8 bytes.
    leaf_arrays = (5 + 10 + 2 + 33) * 8 * (1 + split)
    assert state["leaf_array_bytes"] == leaf_arrays
    assert state["shared_prior_numeric_bytes_excluding_counters"] == leaf_arrays + 8 + 48 * split + 16


def main():
    from study import run_seed

    assert sum(epoch_length(e) for e in range(1, 4)) < 902 < sum(epoch_length(e) for e in range(1, 5))
    maxima, checks, replays = {}, {}, {}
    for warm in (256, 2048):
        for condition in ("sustained", "transient", "null"):
            key = f"{warm}/{condition}"
            primary = []
            replays[key] = []
            for seed in range(73200, 73224):
                row, traces = run_seed(warm, seed, condition, return_traces=True)
                assert row["warm_width"] == 1 and row["ftrl_coordinate_updates"] == 3072 * 3
                assert row["ftrl_final_coordinates"] == 5
                errors, totals = audit_seed(warm, seed, condition, row, traces)
                primary.append(totals["epoch_shared"] - totals["lifetime_shared"])
                for name, v in errors.items():
                    maxima[name] = max(maxima.get(name, 0.), v)
                replays[key].append(row)
            mean = float(np.mean(primary))
            radius = float(1.96 * np.std(primary, ddof=1) / math.sqrt(len(primary)))
            checks[key] = {"count": len(primary), "mean_epoch_minus_lifetime_shared_nats": mean,
                           "paired_95": [mean - radius, mean + radius]}
            print(f"Audited {key}", flush=True)
    source = json.loads((HERE / "results.json").read_text())
    for key, replay in replays.items():
        warm, condition = key.split("/")
        section = source["warm_ages"][warm]["conditions"][condition]
        assert section["seeds"] == replay
        p = section["summary"]["outcomes"]["all"]["paired_cumulative_nats"]["epoch_shared_minus_lifetime_shared"]
        error = check_close([p["mean"], *p["paired_95_normal"]],
                            [checks[key]["mean_epoch_minus_lifetime_shared_nats"], *checks[key]["paired_95"]],
                            "paired primary interval", 5e-8)
        maxima["primary_paired_mean_and_interval"] = max(maxima.get("primary_paired_mean_and_interval", 0.), error)

    receipt = {
        "status": "PASS", "seeded_streams": 144, "deployment_visits_per_stream": 3072,
        "paths_per_stream_including_local_components": 11,
        "prefixes_per_path_across_streams_including_empty": 3073 * 144,
        "method": "Independent additive FTRL and coupled synthetic label generation. "
                  "Batch Bernoulli logit likelihoods from each bank's first through last row "
                  "give its first eligible crossing, score, threshold, chosen epoch and side "
                  "posteriors. Differences of log marginals give every hard/frozen prefix. "
                  "Reconstruct local and fixed-prior joints and compare each with the served "
                  "trace. Verify all three reset counts, forecast/update costs, numeric banks, "
                  "eight registered and three auxiliary loss paths, all windows and paired primary intervals.",
        "largest_absolute_errors": maxima, "primary_checks": checks,
        "sha256": {f: file_hash(HERE / f) for f in ("PROTOCOL.md", "study.py", "epoch.py", "results.json", "audit.py")},
    }
    (HERE / "audit.json").write_text(json.dumps(receipt, allow_nan=False, indent=2) + "\n")
    print(f"All {receipt['seeded_streams']} streams passed. Maximum discrepancy {max(maxima.values()):.4g}")


if __name__ == "__main__":
    main()
