"""Independent likelihood-and-routing audit for the Jersey City detector comparison."""
from collections import Counter
import argparse
import csv
from dataclasses import dataclass
from datetime import datetime, timedelta
import fcntl
import gzip
import heapq
import hashlib
import importlib.util
import io
import json
import math
from pathlib import Path
import sys
from zipfile import ZipFile
from zoneinfo import ZoneInfo

import numpy as np


HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("beijing_audit", COORD / "round_02/evaluation/verify.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)


@dataclass
class Promotion:
    stop: int                   # Index of the triggering observation, zero-based.
    feature: int
    search_rows: np.ndarray     # Only these visits initialize child predictors.
    epoch: int
    evidence: float
    threshold: float


def scan(rows, epoch, depth, bits, coarse, fine):
    if len(rows) < 32:
        return None
    ages = np.arange(1, len(rows) + 1)
    null = np.cumsum(fine[rows], axis=0).max(axis=1) + ages/2048
    threshold = math.log(45 * (2**depth) * (depth+1) * (depth+2) / .05)
    if epoch:
        threshold += math.log(epoch * (epoch+1))
    best = None
    for j, indicator in enumerate(bits[rows].T):
        ones = np.cumsum(indicator)
        eligible = (ones >= 16) & (ages - ones >= 16)
        if not eligible.any():
            continue
        log_evidence = -null.copy()
        for side in (indicator, ~indicator):
            ll = np.cumsum(coarse[rows] * side[:, None], axis=0)
            log_evidence += np.logaddexp.reduce(ll, axis=1) - math.log(5)
        crossed = np.flatnonzero(eligible & (log_evidence >= threshold))
        if crossed.size:
            k = int(crossed[0])
            rank = (k, -log_evidence[k], j)
            if best is None or rank < best:
                best = rank
    if best is None:
        return None
    k, negative_score, j = best
    return Promotion(int(rows[k]), j, rows[:k+1], epoch, float(-negative_score), threshold)


def epochs(rows):
    start, epoch = 0, 1
    while start < len(rows):
        end = start + math.ceil(128 * (1 + math.log(epoch)))
        yield epoch, rows[start:end]
        start, epoch = end, epoch + 1


def windows(rows, cut, mode):
    if mode == "lifetime":
        yield 0, rows
        return
    yield 0, rows[rows < cut]
    scored = rows[rows >= cut]
    if mode == "epoch":
        yield from epochs(scored)
    else:
        yield 0, scored


def schedule(mode, cut, bits, coarse, fine):
    """Compute each leaf's first eligible crossing. Honor the global leaf cap."""
    decisions, queue = {}, []
    def propose(address, rows):
        for epoch, subset in windows(rows, cut, mode):
            p = scan(subset, epoch, len(address), bits, coarse, fine)
            if p:
                heapq.heappush(queue, (p.stop, address, p, rows))
                return
    propose("", np.arange(len(bits)))
    while queue and len(decisions) < 31:
        _, address, promotion, rows = heapq.heappop(queue)
        decisions[address] = promotion
        after = rows[rows > promotion.stop]
        for side in range(2):
            selected = after[bits[after, promotion.feature] == side]
            propose(address + str(side), selected)
    return decisions


def shared_losses(fixed, hard, local):
    if np.array_equal(fixed, hard) and np.array_equal(fixed, local):
        return fixed.copy()
    # A half prior on the local model, and a quarter each on hard and frozen.
    return prior.equal_mix_losses(prior.equal_mix_losses(fixed, hard), local)


def served(decisions, cut, bits, coarse, gate_weights=None):
    """Evaluate by differences of posterior log marginals, including nested gates."""
    rows = np.arange(len(bits))
    def visit(address, visits, inherited, freeze):
        p = decisions.get(address)
        if p is None or (freeze and p.stop >= cut):
            loss = prior.loss_path(coarse[visits], inherited)
            return loss, loss
        before, after = visits[visits <= p.stop], visits[visits > p.stop]
        center = prior.loss_path(coarse[before], inherited)
        hard, local = np.empty(len(after)), np.empty(len(after))
        for side in range(2):
            subset = p.search_rows[bits[p.search_rows, p.feature] == side]
            # The shared-offset alternatives obtain a fresh prior for every
            # search window even when the served parent spans many windows.
            child_prior = coarse[subset].sum(axis=0)
            mask = bits[after, p.feature] == side
            hard[mask], local[mask] = visit(address + str(side), after[mask], child_prior, freeze)
        if p.stop >= cut:
            retained = inherited + coarse[before].sum(axis=0)
            parent_loss = prior.loss_path(coarse[after], retained)
            if gate_weights is not None:
                odds = math.fsum(parent_loss) - math.fsum(local)
                gate_weights[address] = math.exp(-np.logaddexp(0., -odds))
            local = prior.equal_mix_losses(local, parent_loss)
        return np.r_[center, hard], np.r_[center, local]
    hard, local = visit("", rows, np.zeros(5), False)
    fixed, _ = visit("", rows, np.zeros(5), True)
    fixed, hard, local = fixed[cut:], hard[cut:], local[cut:]
    return fixed, hard, local, shared_losses(fixed, hard, local)


def audit_work(mode, decisions, bits, cut):
    """Replay route-local clocks including unsplit endpoints and labels at capacity."""
    compact = {a: (p.stop, p.feature) for a, p in decisions.items()}
    ids = prior.tree_addresses(compact)
    warm = {a: e for a, e in compact.items() if e[0] < cut}
    width = cut_width = 1 + len(warm)
    visits, epoch, visits_by_gate = Counter(), Counter(), Counter()
    searches = resets = 0
    hard_leaves, gate_counts, widths = [], [], []
    for i in range(cut, len(bits)):
        leaf, path = prior.tree_path(bits[i], compact, i)
        gates = [ids[a] for a in path if a not in warm]
        visits_by_gate.update(gates)
        hard_leaves.append(ids[leaf])
        gate_counts.append(len(gates))
        widths.append(width)
        if width == 32:
            continue
        searches += bits.shape[1]
        visits[leaf] += 1
        p = decisions.get(leaf)
        if p and p.stop == i:
            if mode == "epoch":
                assert p.epoch == 1+epoch[leaf] and len(p.search_rows) == visits[leaf]
            width += 1
        elif mode == "epoch" and visits[leaf] == math.ceil(128*(1+math.log(1+epoch[leaf]))):
            resets += 1
            visits[leaf] = 0
            epoch[leaf] += 1
    return {"cut_resets": 0 if mode == "lifetime" else cut_width, "epoch_resets": resets,
            "candidate_side_updates": searches, "parent_updates": sum(visits_by_gate.values()),
            "widths": np.asarray(widths), "hard_leaves": hard_leaves, "gate_counts": gate_counts,
            "visits_by_gate": visits_by_gate, "final_leaves": width, "cut_width": cut_width}


NY = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")
HOUR = timedelta(hours=1)


def eligible_hours():
    # Iterate in physical time. Source start timestamps do not distinguish
    # either instance of a repeated fall-back hour.
    utc = datetime(2019, 1, 1, tzinfo=NY).astimezone(UTC)
    end = datetime(2021, 1, 1, tzinfo=NY).astimezone(UTC)
    while utc < end:
        local = utc.astimezone(NY)
        if local.replace(fold=0).utcoffset() == local.replace(fold=1).utcoffset():
            yield utc, local
        utc += HOUR


def inputs(grid, counts):
    bits, labels, logits, lags = [], [], [], []
    state = {}
    for utc, local in grid:
        lag = counts.get(utc - HOUR)
        lags.append(lag)
        above = [lag is not None and lag >= v for v in (5, 10, 20, 30, 40, 60, 90)]
        bucket = 8 if lag is None else sum(above)
        h, m, d = local.hour, local.month, local.weekday()
        weekday = d < 5
        daytype = 0 if weekday else d - 4
        bits.append([h >= j for j in range(1, 24)] + [m >= j for j in range(2, 13)]
                    + [weekday, d == 5, d == 6] + above + [lag is None])
        tags = enumerate([(), (h,), (m,), (daytype,), (bucket,), (h, weekday), (h, bucket), (m, bucket)])
        keys = list(tags)
        logit = sum(state.get(k, (0., 0., 0.))[2] for k in keys)
        logits.append(logit)
        y = int(counts[utc] >= 40)
        labels.append(y)
        gradient = 1/(1+math.exp(-logit)) - y
        for k in keys:
            n, z, weight = state.get(k, (0., 0., 0.))
            now = n + gradient**2
            z += gradient - (math.sqrt(now) - math.sqrt(n)) * weight / .2
            state[k] = (now, z, -z / (1 + (1 + math.sqrt(now)) / .2))
    return np.asarray(bits), np.asarray(labels), np.asarray(logits), lags


def count_source(grid, raw_dir):
    published = Counter()
    spill, found = Counter(), Counter()
    spill_times = set()
    expected = [f"JC-{year}{month:02d}-citibike-tripdata.csv.zip" for year in (2019, 2020) for month in range(1, 13)]
    for name in expected:
        with ZipFile(raw_dir / name) as bundle:
            members = [s for s in bundle.namelist() if s.lower().endswith(".csv") and not Path(s).name.startswith(".")
                       and "__MACOSX" not in Path(s).parts]
            assert members, name
            for member in members:
                with bundle.open(member) as csv_file, io.TextIOWrapper(csv_file, encoding="utf-8-sig", newline="") as lines:
                    rows = csv.DictReader(lines)
                    field, = [k for k in rows.fieldnames if k.lower().replace(" ", "") in ("starttime", "started_at")]
                    for r in rows:
                        t = datetime.fromisoformat(r[field])
                        assert t.tzinfo is None
                        if t.year*100 + t.month != int(name[3:9]):
                            assert name[3:9] == "202009" and (t.year, t.month) == (2020, 10)
                            spill[tuple(sorted(r.items()))] += 1
                            spill_times.add(t)
                            continue
                        if name[3:9] == "202010" and t in spill_times:
                            found[tuple(sorted(r.items()))] += 1
                        published[t.replace(minute=0, second=0, microsecond=0)] += 1
    assert sum(spill.values()) == 13451 and all(found[k] == v for k, v in spill.items()), "unmatched September spillover"
    return {utc: published[local.replace(tzinfo=None)] for utc, local in grid}


def load_counts(grid, raw_dir):
    observed = {}
    with gzip.open(HERE / "data/hourly_counts.csv.gz", "rt", encoding="utf-8", newline="") as file:
        for row, (utc, local) in zip(csv.DictReader(file), grid, strict=True):
            assert datetime.fromisoformat(row["timestamp"]) == utc
            assert datetime.fromisoformat(row["timestamp"]).replace(tzinfo=None) == local.replace(tzinfo=None)
            observed[utc] = int(row["count"])
            assert observed[utc] >= 0
            lag = int(row["previous_count"]) if row["previous_count"] else None
            assert lag == observed.get(utc - HOUR)
    if raw_dir:
        manifest = json.loads((HERE / "data/source_manifest.json").read_text())
        archives = list(manifest["archives"].values())
        assert len(archives) == 24
        for item in archives:
            digest = hashlib.sha256((raw_dir / item["name"]).read_bytes()).hexdigest()
            assert digest == item["sha256"], item["name"]
        assert count_source(grid, raw_dir) == observed
    return observed


MODES = ("lifetime", "reset_once", "epoch")


def audit_mode(result, mode, decisions, work, bits, cut, grid, gate_weights):
    diag = result["mode_diagnostics"][mode]
    compact = {a: (p.stop, p.feature) for a, p in decisions.items()}
    ids = prior.tree_addresses(compact)
    warm = {a: p for a, p in compact.items() if p[0] < cut}
    new = sorted((p.stop, a, p) for a, p in decisions.items() if p.stop >= cut)
    ordered_warm = sorted((p.stop, a, p) for a, p in decisions.items() if p.stop < cut)
    for record, (i, address, p) in zip(result["warm_splits"], ordered_warm, strict=True):
        assert record["sample"] == i+1 and record["feature"] == p.feature and record["node_id"] == ids[address]
        assert record["visits"] == len(p.search_rows) and record["depth"] == len(address)
        assert record["timestamp"] == grid[i][1].isoformat()
        prior.close(record["log_evidence"], p.evidence)
        prior.close(record["threshold"], p.threshold, 1e-12)
    for recorded, (i, address, p) in zip(diag["promotions"], new, strict=True):
        cut_leaf, _ = prior.tree_path(bits[i], warm, i)
        assert recorded["cut_leaf"] == ids[cut_leaf] and recorded["node_id"] == ids[address]
        assert p.feature == recorded["feature"] and len(address) == recorded["depth"]
        assert recorded["sample"] == i+1 and datetime.fromisoformat(recorded["timestamp"]) == grid[i][0]
        assert recorded["epoch"] == (p.epoch or None)
        assert recorded["visits"] == len(p.search_rows)
        prior.close(recorded["log_evidence"], p.evidence)
        prior.close(recorded["threshold"], p.threshold, 1e-12)
        prior.close(recorded["final_child_weight"], gate_weights[address], 1e-9)
    for key in ("epoch_resets", "cut_resets", "candidate_side_updates", "final_leaves"):
        assert diag[key] == work[key], (mode, key, diag[key], work[key])
    assert diag["retained_parent_forecast_update_pairs"] == work["parent_updates"]
    assert diag["max_gates_visited_on_one_row"] == max(work["gate_counts"])
    assert diag["shared_prior_mixes_and_posterior_updates"] == np.count_nonzero(work["gate_counts"])
    assert diag["at_cut_leaves"] == work["cut_width"]
    prior.close(diag["mean_pre_forecast_leaves"], float(work["widths"].mean()))
    assert diag["peak_pre_forecast_leaves"] == max(work["widths"])
    assert diag["retained_parent_numeric_bytes"] == 48 * len(new)


def bank_losses(bits, cut, coarse, decisions, frozen_loss):
    """Compute each static warm leaf's mixture directly from prefix likelihoods."""
    warm = {a: (p.stop, p.feature) for a, p in decisions.items() if p.stop < cut}
    # With the 32-leaf cap reached during warm-up, candidate shadows would
    # stop updating then. Here the verified commissioning tree has four leaves.
    assert len(warm) + 1 < 32
    leaves = [prior.tree_path(b, warm, i)[0] for i, b in enumerate(bits)]
    addresses = np.array(leaves)
    indices = np.arange(len(bits))
    j = bits.shape[1]
    log_prior = np.r_[math.log(.5), np.full(j, math.log(.5/j))]
    losses = np.empty(len(bits)-cut)
    for leaf in set(leaves[cut:]):
        history = indices[(addresses == leaf) & (indices < cut)]
        future = indices[(addresses == leaf) & (indices >= cut)]
        # Arrivals before this leaf's birth belonged to its parent and never
        # entered the leaf's shadow bank. Only the served incumbent inherited
        # offset weights from the split, already included in frozen_loss.
        components = np.empty((len(future), 1+j))
        components[:, 0] = frozen_loss[future-cut]
        for feature in range(j):
            for side in (0, 1):
                warm_side = history[bits[history, feature] == side]
                mask = bits[future, feature] == side
                components[mask, feature+1] = prior.loss_path(coarse[future[mask]], coarse[warm_side].sum(axis=0))
        marginal = np.logaddexp.reduce(log_prior-np.cumsum(components, axis=0), axis=1)
        losses[future-cut] = -np.diff(marginal, prepend=0.)
    return losses


def replay(grid, counts, results):
    cut = next(i for i, (_, t) in enumerate(grid) if t.year == 2020)
    bits, labels, logits, lags = inputs(grid, counts)
    coarse = prior.likelihoods(logits, labels, prior.OFFSETS)
    fine = prior.likelihoods(logits, labels, prior.FINE)
    paths = {"ftrl": -coarse[cut:, 2]}
    route_info = {}
    for mode in MODES:
        decisions = schedule(mode, cut, bits, coarse, fine)
        gate_weights = {}
        fixed, hard, local, shared = served(decisions, cut, bits, coarse, gate_weights)
        if "frozen" in paths:
            np.testing.assert_array_equal(fixed, paths["frozen"])
        paths["frozen"] = fixed
        for kind, loss in (("hard", hard), ("local", local), ("global", prior.equal_mix_losses(fixed, hard)), ("shared", shared)):
            paths[f"{mode}_{kind}"] = loss
        work = audit_work(mode, decisions, bits, cut)
        audit_mode(results, mode, decisions, work, bits, cut, grid, gate_weights)
        route_info[mode] = (decisions, work)
    bank = bank_losses(bits, cut, coarse, route_info["lifetime"][0], paths["frozen"])
    report = results["secondary_fixed_bank"]
    bank_total = math.fsum(bank)
    prior.close(report["cumulative_nats"], bank_total)
    prior.close(report["mean_nats"], bank_total/len(bank))
    for arm in ("ftrl", "frozen", "epoch_shared"):
        prior.close(report[arm + "_minus_bank_nats"], math.fsum(paths[arm] - bank))
    width = route_info["lifetime"][1]["cut_width"]
    n, j = len(bank), bits.shape[1]
    assert report["n"] == n and report["leaves"] == width
    assert report["candidate_side_updates"] == n*j and report["component_forecasts"] == n*(1+j)
    assert report["per_leaf_arrays_bytes_total"] == width*(5 + 2*j*5 + 1+j)*8
    assert report["shared_feature_index_and_offsets_bytes"] == j*np.dtype(int).itemsize + 5*8
    return bits, labels, lags, cut, paths, route_info, bank


def group(mask, paths, labels, reported):
    assert int(mask.sum()) == reported["n"] and int(labels[mask].sum()) == reported["positives"]
    for name, losses in paths.items():
        total = math.fsum(losses[mask])
        prior.close(total, reported["cumulative_log_loss"][name])
        if mask.any():
            prior.close(total / mask.sum(), reported["mean_log_loss"][name], 1e-9)
    for ref in ("lifetime_shared", "reset_once_shared", "frozen", "ftrl"):
        delta = math.fsum((paths["epoch_shared"] - paths[ref])[mask])
        prior.close(delta, reported["paired_cumulative_nats"]["epoch_shared_minus_" + ref])


def verify_ledger(grid, counts, cut, bits, targets, lags, paths, route_info):
    compacts = {m: {a: (p.stop, p.feature) for a, p in decisions.items()}
                for m, (decisions, _) in route_info.items()}
    warm = {a: val for a, val in compacts["lifetime"].items() if val[0] < cut}
    ids = {m: prior.tree_addresses(table) for m, table in compacts.items()}
    months, cut_leaves, period = [], [], []
    max_error = 0.
    with gzip.open(HERE / "predictions.csv.gz", "rt", newline="") as lines:
        for r, i in zip(csv.DictReader(lines), range(cut, len(grid)), strict=True):
            t = i-cut
            utc, local = grid[i]
            assert r["timestamp"] == local.isoformat() and int(r["sample"]) == i+1
            assert int(r["count"]) == counts[utc] and int(r["target"]) == targets[i]
            assert (int(r["previous_count"]) if r["previous_count"] else None) == lags[i]
            cut_addr, _ = prior.tree_path(bits[i], warm, i)
            cut_id = ids["lifetime"][cut_addr]
            assert int(r["cut_leaf"]) == cut_id
            cut_leaves.append(cut_id)
            months.append(local.strftime("%Y-%m"))
            period.append(local < datetime(2020, 3, 21, 21, tzinfo=NY))
            for m in MODES:
                leaf, path = prior.tree_path(bits[i], compacts[m], i)
                assert int(r[m + "_leaf"]) == ids[m][leaf]
                assert r[m + "_gate_path"] == ",".join(str(ids[m][a]) for a in path if a not in warm)
                work = route_info[m][1]
                width = work["widths"][t]
                next_width = work["widths"][t+1] if t+1 < len(work["widths"]) else work["final_leaves"]
                assert int(r[m + "_width_before"]) == width and int(r[m + "_width_after"]) == next_width
            for arm, losses in paths.items():
                p = math.exp(-losses[t]) if targets[i] else -math.expm1(-losses[t])
                max_error = max(max_error, abs(p - float(r["p_" + arm])))
    prior.close(max_error, 0, 1e-9)
    return np.array(months), np.array(cut_leaves), np.array(period), max_error


def check_locks():
    root = COORD.parents[1]
    historical = {"research/growth_coordination_20261120/round_03/BRIEF.md": HERE / "registration/BRIEF.md",
                  "research/growth_coordination_20261120/round_03/prototype/API.md": HERE / "registration/prototype/API.md"}
    for lock in ("protocol_lock.json", "detector_lock.json", "source_amendment_lock.json"):
        for name, digest in json.loads((HERE / lock).read_text())["sha256"].items():
            assert hashlib.sha256(historical.get(name, root / name).read_bytes()).hexdigest() == digest, name


def check_artifacts(results):
    names = {"protocol_sha256": HERE/"PROTOCOL.md", "source_manifest_sha256": HERE/"data/source_manifest.json",
             "hourly_counts_sha256": HERE/"data/hourly_counts.csv.gz", "predictions_sha256": HERE/"predictions.csv.gz"}
    for field, path in names.items():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == results[field], path
    for name, digest in results["code_sha256"].items():
        external = {"epoch.py": "prototype/epoch.py", "fixed_bank.py": "checks/fixed_bank.py"}
        path = HERE.parent/external[name] if name in external else HERE/name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, help="also reaggregate all 24 original monthly ZIPs")
    args = parser.parse_args()
    check_locks()
    results = json.loads((HERE / "results.json").read_text())
    check_artifacts(results)
    grid = list(eligible_hours())
    counts = load_counts(grid, args.raw_dir)
    with (COORD.parent / "pivot_20261024/TRAINING.lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        bits, targets, lags, cut, paths, route_info, bank = replay(grid, counts, results)
    ledger_paths = {**paths, "fixed_bank": bank}
    months, leaves, before_order, error = verify_ledger(grid, counts, cut, bits, targets, lags, ledger_paths, route_info)
    labels = targets[cut:]
    group(np.full(len(labels), True), paths, labels, results["overall"])
    assert results["monthly"].keys() == set(months)
    for month, reported in results["monthly"].items():
        group(months == month, paths, labels, reported)
    for leaf, reported in results["by_cut_leaf"].items():
        group(leaves == int(leaf), paths, labels, reported)
    for name, reported in results["registered_periods"].items():
        group(before_order if "before" in name else ~before_order, paths, labels, reported)
    difference = math.fsum(paths["epoch_shared"] - paths["lifetime_shared"])
    prior.close(difference, results["primary"]["cumulative_nats"])
    prior.close(difference/len(labels), results["primary"]["mean_nats"])
    print(json.dumps({"verified": True, "raw_archives_reaggregated": 24 if args.raw_dir else 0,
                      "warmup_hours": cut, "scored_hours": len(labels), "forecasts_per_hour": len(ledger_paths),
                      "fixed_bank_cumulative_nats": math.fsum(bank),
                      "maximum_probability_discrepancy": error, "epoch_minus_lifetime_nats": difference,
                      "deployment_promotions": {m: d["final_leaves"] - d["cut_width"] for m, (_, d) in route_info.items()}},
                     indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
