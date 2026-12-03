"""R21 clock, first-return support, and four-stage fresh-gate witnesses; no deployments."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from functools import lru_cache
from itertools import product
from pathlib import Path
import gzip
import hashlib
import json
import math

import mpmath as mp
import numpy as np

R21 = Path(__file__).resolve().parents[1]
LAWS = ("subgroup", "uniform", "second_only", "interaction", "stationary")
W, R, END = 24, 120, 216


def history(t, d):
    return range(max(0, t - d - 3), max(0, t - d + 1))


def possible_windows(left, right, d, first, end):
    intervals = [
        (max(first, d + max(lo, hi)), min(end - 1, d + 3 + min(lo, hi)))
        for lo in left
        for hi in right
        if abs(lo - hi) <= 3
    ]
    return {t for begin, stop in intervals for t in range(begin, stop + 1)}


def clock_fixture():
    for d in (2, 1):
        for a, b in product(range(16), repeat=2):
            left = {W - 4 + j for j in range(4) if a >> j & 1}
            right = {W - 4 + j for j in range(4) if b >> j & 1}
            direct = {
                t
                for t in range(W, W + 10)
                if left.intersection(history(t, d)) and right.intersection(history(t, d))
            }
            assert possible_windows(left, right, d, W, W + 10) == direct
        expiry = W + d + 3
        assert W - 1 in history(expiry - 1, d) and min(history(expiry, d)) == W
        assert R in history(R + d, d) and R not in history(R + d - 1, d)
        print(
            "d, expiry, last possible split service, first return search, first return service",
            d,
            expiry,
            expiry - 1 + d + 3,
            R + d,
            R + 2 * d,
        )


@lru_cache(maxsize=None)
def mask(seed, t):
    if t < W:
        return (True,) * 64
    return tuple(
        hashlib.sha256(f"R21-A|{seed}|{t}|{h}".encode()).digest()[0] >= 64 for h in range(64)
    )


def known(seed, t):
    return sum(mask(seed, t))


def sig(x):
    return 1 / (1 + np.exp(-x))


def base(h, v):
    busy = np.exp(0.8 * v)
    disc = 2 * np.exp(-0.4 * v)
    den = 1 + busy + disc
    s = sig(0.35 * h + 0.10 * v)
    q = np.array([1 / den, disc * s / den, disc * (1 - s) / den, busy / den])
    return q, q[1] + q[3]


def return_design():
    cases = np.array(list(product((-1, 1), repeat=4)))
    h, x, z, v = cases.T
    q, m = base(h, v)
    c0, c1 = q[2] / (1 - m), q[3] / m
    cnt = np.array([[known(seed, t) for t in range(W, END)] for seed in range(92100, 92124)])
    pure_counts = np.stack([cnt[:, t : t + 4].sum(axis=1) for t in range(END - W - 3 - 1)])
    # Both clocks together, earliest through latest possible pure scored history (prompt has one more).
    assert pure_counts.shape == (188, 24)
    print(
        "A-known per four-scored-release window range",
        pure_counts.min(),
        pure_counts.max(),
        "all possible two-predicate cells failure upper",
        264 * 0.75 ** int(pure_counts.min()),
    )
    for name in LAWS:
        delta = {"subgroup": x, "uniform": 1, "interaction": x * z}.get(name, 0)
        pm = sig(np.log(m / (1 - m)) + delta)
        sc = x if name == "second_only" else 0
        b0 = sig(np.log(c0 / (1 - c0)) + sc)
        b1 = sig(np.log(c1 / (1 - c1)) + sc)
        disc = (1 - pm) * b0 + pm * (1 - b1)
        p = [np.mean(disc * (x == s)) for s in (-1, 1)]
        for k in (1, 4):
            m_known = cnt[:, R - W : R - W + k].sum(axis=1)
            fail = (1 - p[0]) ** m_known + (1 - p[1]) ** m_known - (1 - sum(p)) ** m_known
            print(
                "return",
                name,
                "B panels",
                k,
                "low/high witness mass",
                *p,
                "A-count range",
                m_known.min(),
                m_known.max(),
                "fixed X support failure range",
                fail.min(),
                fail.max(),
            )


def gate_atoms(law, scale):
    # Nominee adds X to original marginal logit. Stable truth is correction 0.
    iv = mp.iv
    iv.dps = 44
    atoms = defaultdict(float)
    for h, v, x in product((-1, 1), repeat=3):
        busy = iv.exp(iv.mpf(".8") * v)
        disc = 2 * iv.exp(iv.mpf("-.4") * v)
        score = 1 / (1 + iv.exp(-iv.mpf(".35") * h - iv.mpf(".10") * v))
        p = (busy + disc * score) / (1 + busy + disc)
        a = p * iv.exp(x) / (1 - p + p * iv.exp(x))
        true = a if law == "subgroup" else p
        for y in (0, 1):
            g = iv.ln(a / p) if y else iv.ln((1 - a) / (1 - p))
            grid = int(round(float((g * scale).mid)))
            assert abs(g - grid / scale) < iv.mpf(1) / (2 * scale)
            atom = (true if y else 1 - true) / 8
            mass = float(atom.mid)
            assert abs(atom - mass) < atom * 1e-15
            atoms[grid] += mass
    assert abs(sum(atoms.values()) - 1) < 1e-14
    return atoms


def gate_bound(counts, law, scale, sign, stage=False):
    """Round per-row gains and use a pointwise lower/upper crossing process."""
    atoms = gate_atoms(law, scale)
    left, right = min(atoms), max(atoms)
    value = np.array([1.0])
    start = 0
    seen = upper = lower = 0.0
    result = []
    bar = math.log(10)
    for n in counts:
        for _ in range(n):
            nxt = np.zeros(len(value) + right - left)
            for shift, weight in atoms.items():
                j = shift - left
                nxt[j : j + len(value)] += weight * value
            start += left
            value = nxt
        seen += n
        # The half-step correction bounds the true accumulated log gain.
        axis = (start + np.arange(len(value))) / scale
        err = seen / (2 * scale)
        hi, lo = axis + sign * err >= bar, axis + sign * err <= -bar
        if stage:
            hi, lo = axis + sign * err >= bar, axis - sign * err <= -bar
            inside = abs(axis) < bar + sign * err
            upper, lower = value[hi].sum(), value[lo].sum()
        else:
            upper += value[hi].sum()
            lower += value[lo].sum()
            inside = ~(hi | lo)
        start += int(np.flatnonzero(inside)[0])
        value = value[inside]
        if not stage:
            assert abs(upper + lower + value.sum() - 1) < 1e-12
        result.append((upper, lower, value.sum()))
    return np.array(result)


def witnesses():
    scale = 1024
    for o, law in ((28, "stationary"), (122, "subgroup")):
        counts = [known(92100, t) for t in range(o, o + 4)]
        minus = gate_bound(counts, law, scale, -1)
        plus = gate_bound(counts, law, scale, 1)
        inner = gate_bound(counts, law, scale, -1, stage=True)
        outer = gate_bound(counts, law, scale, 1, stage=True)
        tol = 1e-8
        assert np.all(plus[:, 0] + tol >= minus[:, 0]) and np.all(minus[:, 1] + tol >= plus[:, 1])
        print("gate", o, law, "known rows", counts)
        for k, (lo, hi) in enumerate(zip(minus, plus), 1):
            unresolved = (max(0.0, inner[k - 1, 2] - tol), min(1.0, outer[k - 1, 2] + tol))
            print(
                k,
                "upper",
                lo[0] - tol,
                hi[0] + tol,
                "lower",
                hi[1] - tol,
                lo[1] + tol,
                "no boundary",
                *unresolved,
                "upper on this stage",
                inner[k - 1, 0] - tol,
                outer[k - 1, 0] + tol,
            )


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def support_arrays(bits, w):
    """Per-origin hits on either side of every root or 2-feature conjunction."""
    cols = np.arange(12)
    x = ((bits[:, :, None] >> cols) & 1).astype(np.uint8)
    n = (x * w[:, :, None]).sum(axis=1)
    root = np.stack((w.sum(axis=1)[:, None] - n, n), axis=-1)
    pairs = np.triu_indices(12, 1)
    both = np.einsum("thj,thk->tjk", x * w[:, :, None], x, dtype=np.int64, optimize=True)
    n11 = both[:, pairs[0], pairs[1]]
    i, j = n[:, pairs[0]], n[:, pairs[1]]
    joint = np.stack((w.sum(axis=1)[:, None] - i - j + n11, j - n11, i - n11, n11), axis=-1)
    assert np.all(joint >= 0)
    return root, joint


def available(support, t, d):
    rows = support[list(history(t, d))].sum(axis=0)
    return (rows > 0).all(axis=-1)


def shape(tree):
    return () if tree[0] == 0 else (tree[1], shape(tree[2]), shape(tree[3]))


def leaves(tree):
    return 1 if tree[0] == 0 else leaves(tree[2]) + leaves(tree[3])


def audit_legacy(trees, reviews, rankings, d, w, end, restore=None):
    expiry = w + d + 3
    after = w + 2 * d + 6
    cutoff = end if restore is None else restore + d
    out = Counter(paths=1)
    for r in rankings:
        if expiry <= r["block_id"] < cutoff:
            assert r["eligible_legacy_splits"] == 0
    out["branched_at_expiry"] = int(trees[expiry][0] != 0)
    out["branched_after_last_possible_service"] = int(trees[after][0] != 0)
    out["branched_before_restored_feedback_or_final"] = int(trees[cutoff - 1][0] != 0)
    out["branched_issues_dark"] = sum(trees[t][0] != 0 for t in range(after, cutoff))
    out["dark_issues"] = cutoff - after
    out["never_branched"] = int(all(t[0] == 0 for t in trees[w:]))
    for e in reviews:
        if e["edit"] != "split":
            continue
        o = e["origin"]
        assert o < expiry or o >= cutoff
        close = min(e["block_id"] + d, end)
        if e.get("release_before_issue") is not None:
            assert close == e["release_before_issue"]
        if o < expiry:
            out["early_opened"] += 1
            out["early_installed"] += e["installed"]
            if close >= expiry:
                out["expired_eligibility_at_decision"] += 1
                out["expired_" + e["reason"]] += 1
                out["decided_on_expiry"] += int(close == expiry)
                out["still_pending_after_expiry_release"] += int(close > expiry)
                if e["installed"]:
                    assert expiry <= e["effective_issue_id"] <= w + 2 * d + 5
            if e["installed"]:
                assert trees[e["effective_issue_id"]] == e["nominee_tree"]
        elif restore is not None:
            out["restored_openings"] += 1
            out["restored_installs"] += e["installed"]
            if e["installed"]:
                assert e["effective_issue_id"] >= restore + 2 * d
    if restore is not None:
        later = [r for r in reviews if r["edit"] == "split" and r["origin"] >= cutoff]
        out["ever_restore_open"] = bool(later)
        out["ever_restore_install"] = any(r["installed"] for r in later)
        out["return_first_search_split"] = any(r["origin"] == cutoff for r in later)
        out["return_earliest_service"] = any(
            r["effective_issue_id"] == restore + 2 * d for r in later
        )
    return out


def study_archive():
    folder = R21 / "prototype" / "results"
    meta = json.loads((folder / "controlled.json").read_text())
    assert (
        sha(folder / "controlled.json")
        == json.loads((folder / "runtime.json").read_text())["controlled_sha256"]
    )
    native = meta["native_policies"]
    result = defaultdict(Counter)
    for name in LAWS:
        checks = {}
        for scenario in ("permanent", "recovery"):
            stem = name + "_" + scenario
            files = [folder / (stem + ".npz"), folder / (stem + ".jsonl.gz")]
            for file, key in zip(files, ("ledgers", "event_ledgers")):
                assert sha(file) == meta[key][file.name]
            with np.load(files[0], allow_pickle=False) as data, gzip.open(files[1], "rt") as stream:
                for seed in meta["seeds"]:
                    row = json.loads(next(stream))
                    assert row["seed"] == seed
                    pre = f"seed_{seed}_"
                    bits = data[pre + "feature_masks"]
                    rel = data[pre + "released_labels"]
                    a = rel[:, :, 0] >= 0
                    assert np.array_equal(a, np.array([mask(seed, t) for t in range(END)]))
                    expect_b = np.arange(END) < W
                    if scenario == "recovery":
                        expect_b |= np.arange(END) >= R
                    assert np.all((rel[:, :, 1] >= 0) == expect_b[:, None])
                    disc = (rel >= 0).all(axis=-1) & (rel[:, :, 0] != rel[:, :, 1])
                    assert not disc[W : (END if scenario == "permanent" else R)].any()
                    root_support, joint_support = support_arrays(bits, disc)
                    ids = data[pre + "tree_ids"]
                    ps = data[pre + "a_probabilities"]
                    hist = data[pre + "history_block_ids"]
                    cat = row["tree_catalog"]
                    x = row["coordinates"]["X"]
                    for i, d in enumerate(meta["delays"]):
                        for t in range(W, END):
                            assert hist[i, t].tolist() == list(history(t, d))
                        ex = W + d + 3
                        if name == "subgroup" and scenario == "permanent":
                            if i == 0:
                                _, asup = support_arrays(bits, a)
                            total = sum(not available(asup, t, d).all() for t in range(W, END))
                            assert total == 0
                        assert not available(root_support, ex, d).any()
                        targets = (
                            ps[i, native.index("legacy"), : R + 2 * d].tobytes(),
                            ps[i, native.index("a_support")].tobytes(),
                        )
                        key = (seed, d)
                        if scenario == "permanent":
                            checks[key] = [hashlib.sha256(v).digest() for v in targets]
                        else:
                            assert checks[key] == [hashlib.sha256(v).digest() for v in targets]
                        event = row["clocks"][str(d)]["policies"]["legacy"]
                        seq = [cat[j] for j in ids[i, native.index("legacy")]]
                        assert event["commission"]["tree"][0] == 0
                        counts = audit_legacy(
                            seq,
                            event["reviews"],
                            event["rankings"],
                            d,
                            W,
                            END,
                            R if scenario == "recovery" else None,
                        )
                        warm_id = ids[i, native.index("warm_tree"), W]
                        assert np.all(ids[i, native.index("warm_tree"), W:] == warm_id)
                        assert all(
                            shape(cat[j]) == shape(cat[warm_id])
                            for j in np.unique(ids[i, native.index("topology"), W:])
                        )
                        counts["warm_control_four_leaves"] += int(leaves(cat[warm_id]) == 4)
                        counts["last_warm_X"] += available(root_support, ex - 1, d)[x]
                        counts["last_warm_all_roots"] += available(root_support, ex - 1, d).all()
                        counts["last_warm_all_two"] += available(joint_support, ex - 1, d).all()
                        if scenario == "recovery":
                            for k in (1, 4):
                                t = R + d + k - 1
                                roots = available(root_support, t, d)
                                two = available(joint_support, t, d)
                                counts[f"return{k}_X_supported"] += roots[x]
                                counts[f"return{k}_all_roots"] += roots.all()
                                counts[f"return{k}_all_depth_two"] += two.all()
                        result[name, scenario, d].update(counts)
                assert next(stream, None) is None
    for tag, counts in result.items():
        print("study", *tag, json.dumps(dict(sorted(counts.items())), default=lambda x: x.item()))
    return result


def public_archive():
    base = R21 / "evaluation"
    receipt = json.loads((base / "execution_receipt.json").read_text())
    assert sha(base / "issues.jsonl.gz") == receipt["sha256"]["issues.jsonl.gz"]
    w, n = 48, 96
    temp = defaultdict(dict)
    final = defaultdict(list)
    warm_shapes = {}
    with gzip.open(base / "issues.jsonl.gz", "rt") as f:
        for line in f:
            row = json.loads(line)
            scenario, clock = row["scenario"], row["clock"]
            if row["kind"] == "issue":
                temp[scenario, clock][row["block"]] = row["arms"]["legacy"]
                if row["block"] >= w:
                    fixed = row["arms"]["warm_tree"]["tree"]
                    if row["block"] == w:
                        warm_shapes[scenario, clock] = shape(fixed)
                    assert (
                        warm_shapes[scenario, clock]
                        == shape(fixed)
                        == shape(row["arms"]["topology"]["tree"])
                    )
                    assert leaves(fixed) == 4
            event = row["release"].get("legacy")
            if event is not None and event["review"] is not None:
                final[scenario, clock].append(event["review"])
    for scenario in ("permanent", "natural"):
        tape = base / "source" / f"feedback_{scenario}.csv.gz"
        assert sha(tape) == receipt["scenario_receipts"][scenario]["feedback_sha256"]
        nroot = np.zeros((n, 2, 26, 2), dtype=int)
        with gzip.open(tape, "rt") as f:
            for row in csv.DictReader(f):
                t = datetime.fromisoformat(row["timestamp"])
                origin = (t.year - 2014) * 12 + t.month - 1
                h = t.hour
                cat = 0 if t.weekday() < 5 else t.weekday() - 4
                features = np.concatenate((np.arange(1, 24) <= h, np.arange(3) == cat)).astype(int)
                aa = row["west"]
                bb = row["east"]
                if aa:
                    nroot[origin, 0, np.arange(26), features] += 1
                    if bb and aa != bb:
                        nroot[origin, 1, np.arange(26), features] += 1
        for clock, d in (("delayed", 2), ("prompt", 1)):
            recs = temp[scenario, clock]
            assert set(recs) == set(range(n))
            trees = [recs[t]["tree"] for t in range(n)]
            rankings = [r["ranking"] for r in recs.values() if r["ranking"] is not None]
            partial = [nroot[list(history(t, d))].sum(axis=0).min(axis=-1) > 0 for t in range(w, n)]
            counts = Counter()
            for rule, j in (("A", 0), ("legacy", 1)):
                per = [int(q[j].sum()) for q in partial]
                counts[rule + "_root_counts"] = per[: d + 4]
                counts[rule + "_any_issues"] = sum(k > 0 for k in per)
                counts[rule + "_last_root_issue"] = max(
                    (w + i for i, k in enumerate(per) if k), default=None
                )
                counts[rule + "_all_root_issues"] = sum(k == 26 for k in per)
            if scenario == "permanent":
                counts.update(audit_legacy(trees, final[scenario, clock], rankings, d, w, n))
            print("public", scenario, clock, json.dumps(dict(counts), sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", action="store_true", help="read final controlled manifests")
    parser.add_argument(
        "--public", action="store_true", help="read final public release tapes and issues"
    )
    args = parser.parse_args()
    clock_fixture()
    return_design()
    witnesses()
    if args.archives:
        study_archive()
    if args.public:
        public_archive()
