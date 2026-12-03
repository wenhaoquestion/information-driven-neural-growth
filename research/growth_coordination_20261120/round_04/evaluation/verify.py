"""Independent prefix-likelihood replay of the Jersey City bank-growth deployment."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
import fcntl
import gzip
import hashlib
import importlib.util
import io
import json
import math
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np


HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("jc_audit", COORD / "round_03/evaluation/verify.py")
jc = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = jc
spec.loader.exec_module(jc)
maths = jc.prior


def bank_likelihoods(bits, coarse, visits, incumbent_seed, candidate_history):
    """Start model selection now; reconstruct the offset priors for each expert."""
    j = bits.shape[1]
    losses = np.empty((len(visits), 1+j))
    losses[:, 0] = maths.loss_path(coarse[visits], incumbent_seed)
    for feature in range(j):
        for side in (0, 1):
            seed_rows = candidate_history[bits[candidate_history, feature] == side]
            choice = bits[visits, feature] == side
            losses[choice, feature+1] = maths.loss_path(coarse[visits[choice]], coarse[seed_rows].sum(axis=0))
    log_prior = np.r_[math.log(.5), np.full(j, math.log(.5/j))]
    marginal = np.logaddexp.reduce(log_prior - np.cumsum(losses, axis=0), axis=1)
    return -np.diff(marginal, prepend=0.)


def bank_paths(cut, bits, coarse, decisions):
    """Hold every parent bank alive and recurse into only children born after the cut."""
    compact = {a: (p.stop, p.feature) for a, p in decisions.items()}
    warm = {a: pair for a, pair in compact.items() if pair[0] < cut}
    leaves = np.array([maths.tree_path(b, warm, i)[0] for i, b in enumerate(bits)])
    fixed = np.empty(len(bits)-cut)
    hard, local, single = fixed.copy(), fixed.copy(), fixed.copy()
    gates = {}
    def inherited(address):
        if not address:
            return np.zeros(coarse.shape[1])
        parent = decisions[address[:-1]]
        side = int(address[-1])
        rows = parent.search_rows[bits[parent.search_rows, parent.feature] == side]
        return coarse[rows].sum(axis=0)

    def visit(address, rows, parent):
        if address not in decisions:
            return parent, parent
        p = decisions[address]
        after = rows > p.stop
        later = rows[after]
        hard_loss, local_loss = parent.copy(), parent.copy()
        for side in (0, 1):
            mask = bits[later, p.feature] == side
            child_rows = later[mask]
            child = address + str(side)
            # Born child banks start every candidate shadow from its uniform
            # five-offset prior; only the incumbent inherits side statistics.
            bank = bank_likelihoods(bits, coarse, child_rows, inherited(child), np.array([], dtype=int))
            child_hard, child_local = visit(child, child_rows, bank)
            indices = np.flatnonzero(after)[mask]
            hard_loss[indices] = child_hard
            local_loss[indices] = child_local
        routed_parent_loss = parent[after]
        routed_child_loss = local_loss[after].copy()
        local_loss[after] = maths.equal_mix_losses(routed_parent_loss, routed_child_loss)
        gates[address] = (later, routed_parent_loss, routed_child_loss, local_loss[after])
        return hard_loss, local_loss

    all_rows = np.arange(len(bits))
    for address in set(leaves[cut:]):
        same = leaves == address
        before = all_rows[same & (all_rows < cut)]
        future = all_rows[same & (all_rows >= cut)]
        incumbent_seed = inherited(address) + coarse[before].sum(axis=0)
        own = bank_likelihoods(bits, coarse, future, incumbent_seed, before)
        index = future-cut
        fixed[index] = own
        hard[index], local[index] = visit(address, future, own)
        single[index] = maths.loss_path(coarse[future], incumbent_seed)
    paths = {"fixed": fixed, "hard": hard, "local": local,
             "global": maths.equal_mix_losses(hard, fixed), "frozen": single, "ftrl": -coarse[cut:, 2]}
    return paths, gates


def calendar():
    utc = datetime(2019, 1, 1, tzinfo=jc.NY).astimezone(jc.UTC)
    end = datetime(2023, 1, 1, tzinfo=jc.NY).astimezone(jc.UTC)
    while utc < end:
        local = utc.astimezone(jc.NY)
        if local.replace(fold=1).utcoffset() == local.replace(fold=0).utcoffset():
            yield utc, local
        utc += timedelta(hours=1)


def compute(grid, counts):
    cut = next(i for i, (_, t) in enumerate(grid) if t.year == 2021)
    bits, labels, logits, lags = jc.inputs(grid, counts)
    coarse = maths.likelihoods(logits, labels, maths.OFFSETS)
    fine = maths.likelihoods(logits, labels, maths.FINE)
    decisions = jc.schedule("lifetime", cut, bits, coarse, fine)
    paths, gates = bank_paths(cut, bits, coarse, decisions)
    return cut, bits, labels, lags, decisions, paths, gates


def file_hash(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def raw_rows(path):
    with ZipFile(path) as bundle:
        names = [n for n in bundle.namelist() if n.lower().endswith(".csv")
                 and not Path(n).name.startswith(".") and "__macosx" not in {p.lower() for p in Path(n).parts}]
        assert names, path
        for name in names:
            with bundle.open(name) as source, io.TextIOWrapper(source, encoding="utf-8-sig", newline="") as text:
                rows = csv.reader(text, strict=True)
                header = [s.strip().lower().replace(" ", "") for s in next(rows)]
                assert len(set(header)) == len(header)
                if "started_at" in header:
                    start, ride = header.index("started_at"), header.index("ride_id")
                    assert "starttime" not in header
                else:
                    start, ride = header.index("starttime"), None
                    assert "ride_id" not in header
                for row in rows:
                    assert len(row) == len(header)
                    ride_id = row[ride].strip() if ride is not None else None
                    assert ride_id != ""
                    yield header, row, row[start], ride_id


def raw_counts(rawdir):
    with (HERE/"data/archive_index.csv").open(newline="") as fp:
        inventory = list(csv.DictReader(fp))
    assert len(inventory) == 24
    catalog = [rawdir / r["name"] for r in inventory]
    modern_ids, repeated_ids, outside_ids = set(), set(), set()
    counts, legacy_spill, schema = Counter(), Counter(), defaultdict(set)
    for path in catalog:
        month = int(path.name[3:9])
        for header, row, stamp, rid in raw_rows(path):
            t = datetime.fromisoformat(stamp)
            assert t.tzinfo is None
            actual = t.year*100 + t.month
            schema[month].add("modern" if rid is not None else "legacy")
            if actual < 202101 or actual > 202212:
                continue
            if rid is None and actual != month:
                legacy_spill[tuple(sorted(zip(header, row)))] += 1
                continue
            if rid is not None:
                if actual != month:
                    outside_ids.add(rid)
                if rid in modern_ids:
                    repeated_ids.add(rid)
                    continue
                modern_ids.add(rid)
            counts[t.replace(minute=0, second=0, microsecond=0)] += 1
    # Verify any duplicate IDs by every original field; no row-level identifiers
    # are emitted. Verify native-month inclusion and multiplicities for spillovers.
    missing_native = 0
    if repeated_ids or outside_ids or legacy_spill:
        targeted = repeated_ids | outside_ids
        reference, native, foreign, legacy_found = {}, Counter(), Counter(), Counter()
        for path in catalog:
            month = int(path.name[3:9])
            for header, row, stamp, rid in raw_rows(path):
                if rid is None and not legacy_spill or rid is not None and rid not in targeted:
                    continue
                t = datetime.fromisoformat(stamp)
                actual = t.year*100+t.month
                key = tuple(sorted(zip(header, row)))
                if rid is None:
                    if actual == month and key in legacy_spill:
                        legacy_found[key] += 1
                    continue
                assert reference.setdefault(rid, key) == key, "Conflicting ride ID records"
                assert "modern" in schema[actual]
                (native if actual == month else foreign)[rid] += 1
        assert not legacy_spill - legacy_found
        for rid in outside_ids:
            assert native[rid] == 0 or native[rid] >= foreign[rid]
            missing_native += int(native[rid] == 0)
    return counts, catalog, {"unique_modern_ids": len(modern_ids), "repeated_modern_ids": len(repeated_ids),
                             "modern_ids_without_native_copy": missing_native, "legacy_out_of_month_rows": legacy_spill.total()}


def load_source(grid, rawdir, manifest):
    archive = HERE/"data/hourly_counts.csv.gz"
    counts = {}
    with gzip.open(archive, "rt", newline="") as fp:
        for (utc, local), row in zip(grid, csv.DictReader(fp), strict=True):
            assert row["timestamp"] == local.isoformat()
            n = int(row["count"])
            assert n >= 0
            lag = int(row["previous_count"]) if row["previous_count"] else None
            assert lag == counts.get(utc - timedelta(hours=1))
            counts[utc] = n
    warm = jc.load_counts([(u, l) for u, l in grid if l.year < 2021], None)
    assert all(counts[u] == n for u, n in warm.items())
    if rawdir:
        fresh, paths, _ = raw_counts(rawdir)
        archives = manifest["archives"]
        for p in paths:
            assert file_hash(p) == archives[p.name[3:9]]["sha256"]
        for utc, local in grid:
            if local.year >= 2021:
                assert counts[utc] == fresh[local.replace(tzinfo=None)]
    return counts


def score_group(mask, labels, paths, reported):
    n = int(mask.sum())
    assert reported["n"] == n and reported["positive"] == int(labels[mask].sum())
    for arm, losses in paths.items():
        total = math.fsum(losses[mask])
        maths.close(total, reported["cumulative_log_loss"][arm])
        if n:
            maths.close(total/n, reported["mean_log_loss"][arm], 1e-10)
    for key, value in reported["paired_cumulative_nats"].items():
        a, b = key.split("_minus_")
        delta = math.fsum((paths[a] - paths[b])[mask])
        maths.close(delta, value)
        if n:
            maths.close(delta/n, reported["paired_mean_nats"][key], 1e-10)


def score_ledger(results, grid, counts, cut, bits, labels, lags, decisions, paths):
    compact = {a:(p.stop,p.feature) for a,p in decisions.items()}
    ids = maths.tree_addresses(compact)
    warm = {a: val for a, val in compact.items() if val[0] < cut}
    widths = 1 + len(warm)
    openings = {p.stop for p in decisions.values() if p.stop >= cut}
    cut_ids, years, months, before, depths = [], [], [], [], []
    max_error = 0.
    with gzip.open(HERE/"predictions.csv.gz", "rt", newline="") as fp:
        for row, i in zip(csv.DictReader(fp), range(cut, len(grid)), strict=True):
            utc, local = grid[i]
            assert row["timestamp"] == local.isoformat() and int(row["sample"]) == i+1
            assert (int(row["previous_count"]) if row["previous_count"] else None) == lags[i]
            assert int(row["target"]) == labels[i] and int(row["count"]) == counts[utc]
            hard, path = maths.tree_path(bits[i], compact, i)
            fixed, _ = maths.tree_path(bits[i], warm, i)
            gate_path = [a for a in path if a not in warm]
            assert int(row["cut_leaf"]) == ids[fixed] and int(row["hard_leaf"]) == ids[hard]
            assert row["gate_path"] == ",".join(str(ids[a]) for a in gate_path)
            depths.append(len(gate_path))
            assert int(row["width_before"]) == widths
            widths += int(i in openings)
            assert int(row["width_after"]) == widths
            cut_ids.append(ids[fixed])
            years.append(str(local.year))
            months.append(local.strftime("%Y-%m"))
            before.append(local < datetime(2021, 5, 12, tzinfo=jc.NY))
            for arm, losses in paths.items():
                ll = losses[i-cut]
                p = math.exp(-ll) if labels[i] else -math.expm1(-ll)
                max_error = max(max_error, abs(float(row["p_" + arm]) - p))
            if not openings or i <= min(openings):
                assert float(row["p_fixed"]) == float(row["p_hard"])
            if sum(j < i for j in openings) <= 1:
                maths.close(float(row["p_local"]), float(row["p_global"]), 1e-10)
    maths.close(max_error, 0., 1e-9)
    y = labels[cut:]
    for keys, section in ((months, "monthly"), (years, "years"), (list(map(str, cut_ids)), "by_cut_leaf")):
        for key, reported in results[section].items():
            score_group(np.array(keys) == key, y, paths, reported)
        assert set(map(str, keys)) <= results[section].keys()
    for name, reported in results["registered_periods"].items():
        score_group(np.array(before) if "before" in name else ~np.array(before), y, paths, reported)
    score_group(np.full(len(y), True), y, paths, results["overall"])
    first = min(openings) if openings else len(grid)
    score_group(np.arange(cut,len(grid)) > first, y, paths, results["after_first_promotion_next_case_to_end"])
    return max_error, cut_ids, depths


def verify_events(results, grid, cut, decisions, gates, depths, cut_ids, paths):
    compact = {a:(p.stop,p.feature) for a,p in decisions.items()}
    ids = maths.tree_addresses(compact)
    ordered = sorted(decisions, key=lambda a: decisions[a].stop)
    warm = [a for a in ordered if decisions[a].stop < cut]
    post = [a for a in ordered if decisions[a].stop >= cut]
    assert set(post) == set(gates)
    for addresses, section in ((warm, "warm_splits"), (post, "promotions")):
        for addr, r in zip(addresses, results[section], strict=True):
            p = decisions[addr]
            assert r["sample"] == p.stop+1 and r["timestamp"] == grid[p.stop][1].isoformat()
            assert r["node_id"] == ids[addr] and r["depth"] == len(addr) and r["feature"] == p.feature
            assert r["visits"] == len(p.search_rows)
            maths.close(p.evidence, r["log_evidence"])
            maths.close(p.threshold, r["threshold"], 1e-12)
            if addr in gates:
                rows, parent, subtree, mix = gates[addr]
                assert len(rows) == r["subsequent_observed_visits"]
                assert cut_ids[p.stop-cut] == r["cut_leaf"]
                ancestors = [a for a in post if addr != a and addr.startswith(a)]
                assert r["parent_gate_node"] == (ids[max(ancestors, key=len)] if ancestors else None)
                for part, name in ((parent, "parent_nats"), (subtree, "subtree_nats"), (mix, "mixture_nats")):
                    maths.close(math.fsum(part), r[name])
                odds = math.fsum(parent) - math.fsum(subtree)
                maths.close(odds, r["final_log_child_odds"])
                maths.close(math.exp(-np.logaddexp(0., -odds)), r["final_child_weight"], 1e-9)
    n, initial, final = len(grid) - cut, len(warm)+1, len(ordered)+1
    top = sum(ids[a] in set(cut_ids) for a in post)
    assert results["attribution"]["nested_promotions"] == len(post)-top
    assert results["attribution"]["cut_leaves_with_post_cut_splits"] == top
    cost = results["cost"]
    assert cost["cut_width"] == initial and cost["final_width"] == final <= 32
    arms = cost["by_standalone_arm"]
    hard_updates = 45 * (n if final < 32 else max(0, decisions[ordered[-1]].stop - cut + 1))
    bank_bytes = (5+45*2*5+46)*8
    for arm, visits, allocated in (("fixed", n, initial), ("hard", n, final),
                                   ("global", n+np.count_nonzero(depths), final+top),
                                   ("local", n+sum(depths), final+len(post))):
        record = arms[arm]
        assert record["predictive_bank_forecast_update_pairs"] == visits
        assert record["bank_component_forecast_update_pairs"] == visits*46
        assert record["live_predictive_banks_at_end"] == allocated
        assert record["predictive_bank_array_bytes"] == allocated*bank_bytes
        assert record["proposal_candidate_side_updates"] == (0 if arm == "fixed" else hard_updates)
    delta = math.fsum(paths["local"] - paths["fixed"])
    maths.close(results["primary"]["cumulative_nats"], delta)
    maths.close(results["primary"]["mean_nats"], delta/n)
    return delta


def verify_hashes(results, manifest):
    root = COORD.parents[1]
    for name in ("protocol_lock.json", "implementation_lock.json"):
        lock = json.loads((HERE/name).read_text())
        for path, expected in lock["sha256"].items():
            assert file_hash(root/path) == expected, path
    mapping = {"protocol_sha256": HERE/"PROTOCOL.md", "source_manifest_sha256": HERE/"data/source_manifest.json",
               "predictions_sha256": HERE/"predictions.csv.gz", "hourly_counts_sha256": HERE/"data/hourly_counts.csv.gz"}
    for key, path in mapping.items():
        assert file_hash(path) == results[key]
    for name, expected in results["code_sha256"].items():
        external = {"bank_growth.py": HERE.parent/"prototype/bank_growth.py",
                    "fixed_bank.py": COORD/"round_03/checks/fixed_bank.py"}
        assert file_hash(external.get(name, HERE/name)) == expected, name
    assert file_hash(HERE/"data/archive_index.csv") == manifest["archive_index_sha256"]
    assert manifest["hourly_counts_sha256"] == results["hourly_counts_sha256"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, help="also reaggregate the 24 fresh official ZIPs")
    args = parser.parse_args()
    results = json.loads((HERE/"results.json").read_text())
    manifest = json.loads((HERE/"data/source_manifest.json").read_text())
    verify_hashes(results, manifest)
    grid = list(calendar())
    counts = load_source(grid, args.raw_dir, manifest)
    with (COORD.parent/"pivot_20261024/TRAINING.lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        cut, bits, labels, lags, decisions, paths, gates = compute(grid, counts)
    error, cut_ids, depths = score_ledger(results, grid, counts, cut, bits, labels, lags, decisions, paths)
    delta = verify_events(results, grid, cut, decisions, gates, depths, cut_ids, paths)
    print(json.dumps({"verified": True, "new_raw_archives_reaggregated": 24 if args.raw_dir else 0,
                      "warmup": cut, "scored": len(grid)-cut, "forecast_paths": len(paths),
                      "maximum_probability_error": error, "deployment_promotions": len(gates),
                      "local_minus_fixed_nats": delta}, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
