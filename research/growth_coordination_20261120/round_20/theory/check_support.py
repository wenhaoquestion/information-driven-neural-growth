"""R20 selection support and finite identification. No model issue, release or study execution."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
from itertools import product
import json
from math import comb, exp, fsum, log1p
from pathlib import Path

import mpmath as mp
import numpy as np

GRID = (-1.5, -1, -0.5, -0.25, -0.125, 0, 0.125, 0.25, 0.5, 1, 1.5)
R20 = Path(__file__).resolve().parents[1]


def discord(volume=False):
    return (
        sum(2 * exp(-0.4 * v) / (1 + exp(0.8 * v + volume) + 2 * exp(-0.4 * v)) for v in (-1, 1))
        / 2
    )


def binomial(n, p):
    return [(k, comb(n, k) * p**k * (1 - p) ** (n - k)) for k in range(n + 1)]


def pblocked(n, r):
    return 2 * (1 - r / 2) ** n - (1 - r) ** n


def groups():
    for vol in (False, True):
        d = discord(vol)
        for n in (64, 256):
            for node, width in ((1.0, 12), (0.5, 11)):
                r = 0.25 * d * node
                miss = pblocked(n, r)
                one = fsum(
                    v * (1 - (1 - 2 ** (1 - k)) ** width if k else 1) for k, v in binomial(n, r)
                )
                assert miss <= one <= width * miss + 1e-11
                print(
                    "volume",
                    vol,
                    "rows",
                    n,
                    "node mass",
                    node,
                    "fixed-predicate / any-at-node failure",
                    miss,
                    one,
                )
            low, high = [], []
            for k, p in binomial(n, 0.25 * d):
                e = (4 * 0.75**k - 6 * 0.5**k + 4 * 0.25**k) if k else 1.0
                low.append(p * (1 - (1 - e) ** 6))
                high.append(p * min(1.0, 66 * e))
            print("any missing 2-coordinate cell, lower and upper", fsum(low), fsum(high))


def channels(c, h, v, iv):
    one = iv.mpf(1)
    b, d = iv.exp(iv.mpf(".8") * v), 2 * iv.exp(iv.mpf("-.4") * v)
    den = 1 + b + d
    s = one / (1 + iv.exp(-iv.mpf(".35") * h - iv.mpf(".10") * v - c))
    q = [one / den, d * s / den, d * (1 - s) / den, b / den]
    return (q, [q[1] + q[3], q[0] + q[2]], [q[2] + q[3], q[0] + q[1]])


def affinity():
    iv = mp.iv
    iv.dps = 45
    aff = []
    gaps = []
    for c in GRID:
        a = [iv.mpf(0) for _ in range(3)]
        g = [iv.mpf(0) for _ in range(3)]
        for h, v, sign in product((-1, 1), repeat=3):
            truth = channels(sign, h, v, iv)
            roots = channels(iv.mpf(str(c)), h, v, iv)
            for j, (t, r) in enumerate(zip(truth, roots)):
                a[j] += sum(iv.sqrt(x * y) for x, y in zip(t, r)) / 8
                g[j] += sum(x * iv.ln(x / y) for x, y in zip(t, r)) / 8
        aff.append(a)
        gaps.append(g)
    for label, w, alpha in (
        ("all complete", (1, 0, 0), 1),
        ("quarter observed", (0.25, 0.375, 0.375), 0.25),
        ("quarter CC", (0.25, 0, 0), 0.25),
        ("north alone", (0, 1, 0), 0),
    ):
        root_bounds = [(1 - sum(w) + sum(x * y for x, y in zip(w, row))) ** 256 for row in aff]
        excesses = [sum(x * y for x, y in zip(w, row)) for row in gaps]
        eps = iv.exp(iv.mpf("0.00000000005"))
        score_lb = 1 - eps * sum(root_bounds)
        assert all(excesses[j] > excesses[GRID.index(0)] for j, c in enumerate(GRID) if c)
        support = pblocked(256, alpha * discord()) if alpha else 1
        available = float(score_lb.a) - support
        print(
            label,
            "root KL gap",
            float(excesses[GRID.index(0)].mid),
            "true beats all roots lower",
            float(score_lb.a),
            "and eligible lower",
            max(0.0, available),
        )
        if label == "quarter observed":
            assert available > 0.38933
    return np.array([[float(x.b) for x in row] for row in aff])


def channel_id(seed, block, hour):
    key = f"R20-mask|{seed}|{block}|{hour}".encode()
    h = hashlib.sha256(key).digest()
    return 0 if h[0] < 64 else (1 if h[8] < 128 else 2)


def hashed_masks(aff):
    counts = []
    for seed in range(92000, 92024):
        seed_blocks = []
        for block in range(56, 216):
            c = np.zeros(3, dtype=int)
            for hour in range(64):
                c[channel_id(seed, block, hour)] += 1
            seed_blocks.append(c)
        counts.append(seed_blocks)
    for delay in (2, 1):
        bounds, complete = [], []
        for blocks in counts:
            for t in range(59 + delay, 216):
                end = t - delay - 56
                cnt = np.sum(blocks[end - 3 : end + 1], axis=0)
                assert sum(cnt) == 256
                bound = (
                    1 - exp(5e-11) * np.prod(aff**cnt, axis=1).sum() - pblocked(cnt[0], discord())
                )
                bounds.append(bound)
                complete.append(cnt[0])
        print(
            "hash-conditioned delay",
            delay,
            "fixed windows",
            len(bounds),
            "complete count min/median/max",
            *np.quantile(complete, [0, 0.5, 1]),
            "lower-certificate min/median/max",
            *np.quantile(bounds, [0, 0.5, 1]),
        )


def one_meter():
    q11 = exp(-0.8) / (1 + exp(-0.8) + 2 * exp(0.4))
    d = 2 * exp(0.4) / (1 + exp(-0.8) + 2 * exp(0.4))
    s = 1 / (1 + np.exp(-(0.25 + np.array(GRID))))
    pn = q11 + d * s
    outcomes = np.arange(65)
    costs = -outcomes[:, None] * np.log(pn) - (64 - outcomes[:, None]) * np.log1p(-pn)
    fit = np.array(GRID)[np.argmin(np.round(costs, 10), axis=1)]
    # No possible rounded tie for this design and sample size.
    ordered = np.sort(np.round(costs, 10), axis=1)
    assert np.all(ordered[:, 0] < ordered[:, 1])
    for true in (-1, 1):
        pmf = np.array([v for _, v in binomial(64, pn[GRID.index(true)])])
        print(
            "north-only fixed-stratum true",
            true,
            "north probability",
            pn[GRID.index(true)],
            "sign/exact recovery",
            pmf[fit * true > 0].sum(),
            pmf[fit == true].sum(),
            "exact fit counts",
            outcomes[fit == true].tolist(),
        )
    # Two complete discordances in each already eligible branch, one label of each direction.
    cc = -np.log(s) - np.log1p(-s)
    low = cc - 10 * np.log1p(-pn)
    high = cc - 10 * np.log(pn)
    c0, c1, i = low.argmin(), high.argmin(), cc.argmin()
    assert (GRID[i], GRID[(low + high).argmin()], GRID[c0], GRID[c1]) == (-0.25, 0, -1.5, 1.5)
    # Keep the actual four-block channel schedule, specify alternative case draws.
    nfull, n, south = np.bincount(
        [channel_id(92000, block, hour) for block in range(56, 60) for hour in range(64)],
        minlength=3,
    )
    assert (nfull, n, south) == (62, 100, 94)
    ps = q11 + d * (1 - s)
    qlow = cc - (n // 2) * np.log1p(-pn) - (south // 2) * np.log(ps)
    qhigh = cc - (n - n // 2) * np.log(pn) - (south - south // 2) * np.log1p(-ps)
    assert (GRID[qlow.argmin()], GRID[qhigh.argmin()], GRID[(qlow + qhigh).argmin()]) == (
        -1.5,
        1.5,
        -0.25,
    )
    print(
        "fixed hash mask, alternative stationary readings, training gain",
        (qlow + qhigh).min() - qlow.min() - qhigh.min(),
    )
    true_s = s[GRID.index(0)]
    loss = -d * (true_s * np.log(s) + (1 - true_s) * np.log1p(-s))
    print(
        "stationary eligible finite fixture, observed training gain/fresh conditional excess vs CC refit",
        (low + high).min() - low.min() - high.min(),
        (loss[c0] + loss[c1]) / 2 - loss[i],
    )
    fresh = []
    for h, v, a in product((-1, 1), repeat=3):
        z = 0.35 * h + 0.1 * v
        pnorth = 1 / (1 + exp(-z))
        d = 2 * exp(-0.4 * v) / (1 + exp(0.8 * v) + 2 * exp(-0.4 * v))
        b = GRID[c1 if a == 1 else c0]
        c = GRID[i]
        fresh.append(d * (log1p(exp(z + b)) - log1p(exp(z + c)) - pnorth * (b - c)))
    print("fresh stationary full cube excess", fsum(fresh) / 8)


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def active_leaves(tree, mask=None, used=None):
    used = () if used is None else used
    if tree[0] == 0:
        if len(used) < 2:
            yield used, mask
        return
    for val, sub in enumerate(tree[2:]):
        sub_mask = ((tree[1], val),) if mask is None else mask + ((tree[1], val),)
        yield from active_leaves(sub, sub_mask, used + (tree[1],))


def opportunity(bits, dis, single, tree, width=12):
    result = Counter()
    for used, path in active_leaves(tree):
        take = np.ones(len(bits), dtype=bool)
        for j, bit in path or ():
            take &= ((bits >> j) & 1) == bit
        columns = [j for j in range(width) if j not in used]
        x = (bits[take, None] >> columns) & 1

        def supported(subset):
            cases = x[subset[take]]
            return cases.any(axis=0) & (~cases.astype(bool)).any(axis=0)

        eligible = supported(dis)
        informative = supported(dis | single)
        geometrical = x.any(axis=0) & (~x.astype(bool)).any(axis=0)
        where = "root" if not used else "child"
        result["total_" + where] += len(columns)
        result["blocked_" + where] += int((~eligible).sum())
        result["both_have_information_" + where] += int((~eligible & informative).sum())
        result["empty_feature_side_" + where] += int((~geometrical).sum())
    return result


def check_counter():
    # For the first sign, both sides contain singly observed cases. Only the
    # negative side contains a complete discordance, so all root splits fail.
    bits = np.array([0, 0, 1, 2, 3])
    dis = np.array([True, False, False, False, False])
    single = ~dis
    root = opportunity(bits, dis, single, [0, 5])
    assert root["total_root"] == root["blocked_root"] == 12
    assert root["both_have_information_root"] == 2
    dis[2] = True
    root = opportunity(bits, dis, single & ~dis, [0, 5])
    assert root["blocked_root"] == 11
    tree = [1, 0, [0, 5], [0, 5]]
    children = opportunity(bits, dis, single & ~dis, tree)
    assert children["total_child"] == children["blocked_child"] == 22
    assert children["both_have_information_child"] == 2


def archive():
    folder = R20 / "prototype" / "results"
    manifest = json.loads((folder / "controlled.json").read_text())
    assert (
        file_hash(folder / "controlled.json")
        == json.loads((folder / "runtime.json").read_text())["controlled_sha256"]
    )
    totals = defaultdict(Counter)
    for law in ("hetero", "stationary", "volume"):
        key = law + "_random"
        pairs = (folder / (key + ".npz"), folder / (key + ".jsonl.gz"))
        for path, fld in zip(pairs, ("ledgers", "event_ledgers")):
            assert file_hash(path) == manifest[fld][path.name]
        seeds = []
        with np.load(pairs[0], allow_pickle=False) as data, gzip.open(pairs[1], "rt") as stream:
            for line in stream:
                row = json.loads(line)
                seed = row["seed"]
                seeds.append(seed)
                prefix = f"seed_{seed}_"
                masks = data[prefix + "feature_masks"]
                reading = data[prefix + "released_labels"]
                full = (reading >= 0).all(axis=-1)
                complete_dis = full & (reading[:, :, 0] != reading[:, :, 1])
                single = (reading >= 0).sum(axis=-1) == 1
                for delay in (2, 1):
                    for arm in ("cc", "oo"):
                        for r in row["clocks"][str(delay)]["policies"][arm]["rankings"]:
                            h = r["history_block_ids"]
                            out = opportunity(
                                masks[h].ravel(),
                                complete_dis[h].ravel(),
                                single[h].ravel(),
                                r["incumbent_tree"],
                            )
                            n = out["total_root"] + out["total_child"]
                            blocked = out["blocked_root"] + out["blocked_child"]
                            assert (
                                blocked == r["ineligible_splits"]
                                and n - blocked == r["eligible_splits"]
                            )
                            assert 121 * blocked == r["ineligible_split_candidates"]
                            out["searches_with_block"] = int(blocked > 0)
                            out["all_predicates_blocked"] = int(n > 0 and blocked == n)
                            out["searches"] = 1
                            totals[law, delay, arm].update(out)
        assert sorted(seeds) == list(range(92000, 92024))
    for name, counts in totals.items():
        print("archived", *name, dict(sorted(counts.items())))


def public_archives():
    base = R20 / "evaluation"
    receipt = json.loads((base / "execution_receipt.json").read_text())
    assert file_hash(base / "issues.jsonl.gz") == receipt["sha256"]["issues.jsonl.gz"]
    locked = json.loads((base / "source/implementation_lock.json").read_text())["sha256"]
    months = {}
    for scenario in ("masked", "natural"):
        f = base / "source" / f"feedback_{scenario}.csv.gz"
        digests = [v for k, v in locked.items() if k.endswith("/" + f.name)]
        assert digests == [file_hash(f)]
        tape = defaultdict(list)
        with gzip.open(f, "rt") as stream:
            for row in csv.DictReader(stream):
                ts = datetime.fromisoformat(row["timestamp"])
                t = 12 * (ts.year - 2018) + ts.month - 1
                code = (1 << ts.hour) - 1
                daycat = 0 if ts.weekday() < 5 else ts.weekday() - 4
                code |= 1 << (23 + daycat)
                n, s = row["north"], row["south"]
                tape[t].append((code, bool(n and s and n != s), bool(n) != bool(s)))
        for t, entries in tape.items():
            months[scenario, t] = np.array(entries, dtype=int).T
    totals = defaultdict(Counter)
    with gzip.open(base / "issues.jsonl.gz", "rt") as stream:
        for line in stream:
            rec = json.loads(line)
            if rec["kind"] != "issue" or rec["phase"] != "scored":
                continue
            for name in ("obs", "complete"):
                r = rec["arms"][name]["ranking"]
                if r is None:
                    continue
                scenario = rec["scenario"]
                bits, dis, single = np.concatenate(
                    [months[scenario, u] for u in r["history_block_ids"]], axis=1
                )
                counts = opportunity(
                    bits, dis.astype(bool), single.astype(bool), r["incumbent_tree"], 26
                )
                npred = counts["total_root"] + counts["total_child"]
                blocked = counts["blocked_root"] + counts["blocked_child"]
                assert blocked == r["ineligible_splits"] and npred - blocked == r["eligible_splits"]
                assert 121 * blocked == r["ineligible_split_candidates"]
                counts["all_predicates_blocked"] = int(npred > 0 and blocked == npred)
                counts["searches"] = 1
                counts["searches_with_block"] = int(blocked > 0)
                totals[scenario, rec["clock"], name].update(counts)
    assert len(totals) == 8
    for tag, counts in totals.items():
        print("public search", *tag, dict(sorted(counts.items())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--archives",
        action="store_true",
        help="also verify original search counts after publication",
    )
    parser.add_argument(
        "--public",
        action="store_true",
        help="verify public ranked search support against the released learner tapes",
    )
    args = parser.parse_args()
    check_counter()
    groups()
    hashed_masks(affinity())
    one_meter()
    if args.archives:
        archive()
    if args.public:
        public_archives()
