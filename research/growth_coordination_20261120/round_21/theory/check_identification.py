"""Companion checks for missing-B identification. The design calculation uses no seed."""

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
import gzip
import hashlib
from itertools import groupby, product
import json
from math import comb, exp, isclose, log
from pathlib import Path


def table(m, r0, r1):
    return ((1 - m) * (1 - r0), m * (1 - r1), (1 - m) * r0, m * r1)


def marginal(q):
    return q[1] + q[3]


def move(p, offset):
    return p * exp(offset) / (1 - p + p * exp(offset))


def kl(p, q):
    return sum(x * log(x / y) for x, y in zip(p, q, strict=True))


def best(q, west=False):
    if west:
        return marginal(q), 1
    return max(q[1:3]), 1 if q[1] >= q[2] else 2


def finite_examples():
    f = F
    tail = [table(f(".1"), f(".01"), f(".99"))] * 8
    worlds = (
        [table(f(".8"), f(".2"), f(".1")), table(f(".6"), f(".3"), f(".7")), *tail],
        [table(f(".8"), f(".2"), f(".96")), table(f(".6"), f(".95"), f(".95")), *tail],
    )
    assert [marginal(q) for q in worlds[0]] == [marginal(q) for q in worlds[1]]
    for w, world in enumerate(worlds):
        assert min(min(q) for q in world) > 0
        assert max(range(10), key=lambda i: best(world[i], west=True)[0]) == 0
        hour = max(range(10), key=lambda i: best(world[i])[0])
        assert (hour, best(world[hour])[1]) == ((0, 1), (1, 2))[w]
        print(
            "world",
            w,
            "exclusive expected hit difference hour 1/A minus hour 2/B",
            world[0][1] - world[1][2],
        )
    q_good = table(0.6, 0.2, 0.2)
    q_alt = table(0.5, 0.8, 0.8)
    gain_a = 0.6 * log(0.6 / 0.5) + 0.4 * log(0.4 / 0.5)
    for r in (0.2, 0.8):
        actual = table(0.6, r, r)
        print(
            "B probability",
            r,
            "A gain, joint gain:",
            gain_a,
            kl(actual, q_alt) - kl(actual, q_good),
        )
    # Given only A, each vector's two components can be moved independently.
    m = F(3, 5)
    for r0, r1 in product((0, 1), repeat=2):
        q = table(m, r0, r1)
        assert (q[1], q[2]) == ((1 - r1) * m, r0 * (1 - m))
    for pi in (F(0), F(1, 2), m, F(1)):
        corners = (table(m, *r) for r in product((0, 1), repeat=2))
        regret = max(max(q[1:3]) - pi * q[1] - (1 - pi) * q[2] for q in corners)
        assert regret == max((1 - pi) * m, pi * (1 - m))


def tiers_value(tiers, panel=64, k=6):
    """Equal-mass feature types. Ties have common preferred direction within each tier here."""

    def cap(p):
        return sum(
            min(k, j) * comb(panel, j) * p**j * (1 - p) ** (panel - j) for j in range(panel + 1)
        )

    seen = 0
    value = 0.0
    types = sum(len(rewards) for rewards in tiers.values())
    for _, rewards in sorted(tiers.items(), reverse=True):
        n = seen + len(rewards)
        value += (cap(n / types) - cap(seen / types)) * sum(rewards) / len(rewards)
        seen = n
    return value


def controlled():
    signs = (-1, 1)
    buckets = {k: defaultdict(list) for k in ("west", "stationary", "stale", "oracle", "mixture")}
    risk = js = 0.0
    for v, h, x in product(signs, repeat=3):
        den = 1 + exp(0.8 * v) + 2 * exp(-0.4 * v)
        d = 2 * exp(-0.4 * v) / den
        s = 1 / (1 + exp(-(0.35 * h + 0.10 * v)))
        q = (1 / den, d * s, d * (1 - s), exp(0.8 * v) / den)
        m = marginal(q)
        r0, r1 = q[2] / (1 - m), q[3] / m
        drift = table(m, move(r0, x), move(r1, x))
        assert isclose(marginal(drift), m)
        mixture = tuple((p + t) / 2 for p, t in zip(q, drift, strict=True))
        risk += kl(drift, q) / 8
        js += (kl(q, mixture) + kl(drift, mixture)) / 16
        native, direction = best(q)
        buckets["west"][m].append(m)
        buckets["stationary"][native].append(q[direction])
        buckets["stale"][native].append(drift[direction])
        for name, forecast in (("oracle", drift), ("mixture", mixture)):
            score, _ = best(forecast)
            buckets[name][score].append(score)
        if (v, h, x) == (-1, 1, 1):
            print(
                "V=-1,H=X=+1 reference and shifted exclusive west/east:",
                q[1:3],
                drift[1:3],
                "west",
                m,
            )
    vals = {k: tiers_value(v) for k, v in buckets.items()}
    decision_gap = (vals["stationary"] + vals["oracle"]) / 2 - vals["mixture"]
    print("expected hits per 64-hour panel with six assignments:", vals)
    print(
        "stale policy exclusive regret under B drift, best prior-average regret:",
        vals["oracle"] - vals["stale"],
        decision_gap,
    )
    print("full joint excess loss for stale q and minimum prior-average excess per hour:", risk, js)
    assert isclose(risk, 0.09678599614834471) and isclose(js, 0.024387111353037758)
    assert isclose(decision_gap, 0.004968907958125879, abs_tol=1e-14)


def controlled_archive():
    """Test the coupled stationary and B-only laws on original permanent-outage ledgers."""
    import numpy as np

    path = Path(__file__).resolve().parents[1] / "prototype/results"

    def sha(p):
        with p.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest()

    meta = json.loads((path / "controlled.json").read_bytes())
    digest = sha(path / "controlled.json")
    assert digest == "ea2c2786209eca12afbf756087e7ca6ac2d828ed532459600e88602c0b7a2386"
    assert digest == json.loads((path / "runtime.json").read_bytes())["controlled_sha256"]
    stems = ("stationary_permanent", "second_only_permanent")
    for stem in stems:
        name = stem + ".npz"
        assert sha(path / name) == meta["ledgers"][name]
    checks = Counter()
    ranks = np.empty((160, 64, 2), dtype=int)
    for t in range(56, 216):
        keys = [
            (hashlib.sha256(f"R19-synthetic|{t}|{h}|{card}".encode()).digest(), h, s)
            for h in range(64)
            for s, card in enumerate("NS")
        ]
        for rank, (_, h, s) in enumerate(sorted(keys)):
            ranks[t - 56, h, s] = rank
    with np.load(path / (stems[0] + ".npz")) as old, np.load(path / (stems[1] + ".npz")) as new:
        for a, b in zip(*(meta["conditions"][s]["seeds"] for s in stems), strict=True):
            assert a["seed"] == b["seed"]
            for k in (
                "input_hash",
                "release_hash",
                "fit_history_hash",
                "shadow_hash",
                "bank_weight_hash",
                "true_a",
                "assessment_mask",
            ):
                assert a["array_sha256"][k] == b["array_sha256"][k]

            def read(k):
                name = f"seed_{a['seed']}_{k}"
                u, v = old[name], new[name]
                for arr, entry in ((u, a), (v, b)):
                    assert hashlib.sha256(arr.tobytes()).hexdigest() == entry["array_sha256"][k]
                return u, v

            u, v = read("forecast_hash")
            native = [i for i, m in enumerate(meta["policies"]) if m != "truth"]
            assert np.array_equal(u[:, native], v[:, native])
            checks["identical_scored_issue_forecasts"] += len(native) * 2 * 192
            u, v = read("labels")
            assert np.array_equal(u[..., 0], v[..., 0]) and np.array_equal(u[:56], v[:56])
            checks["changed_B"] += np.count_nonzero(u[56:, :, 1] != v[56:, :, 1])
            checks["post_change"] += u[56:, :, 1].size
            issued = old[f"seed_{a['seed']}_probabilities"]
            west = old[f"seed_{a['seed']}_a_probabilities"]
            for k, arr in (("probabilities", issued), ("a_probabilities", west)):
                assert hashlib.sha256(arr.tobytes()).hexdigest() == a["array_sha256"][k]
            for arm in ("base", "a_support"):
                m = meta["policies"].index(arm)
                q = issued[0, m, 56:]
                ap = west[0, m, 56:]
                choose_e = (q[:, :, 2] > q[:, :, 1]) | (
                    (q[:, :, 2] == q[:, :, 1]) & (ranks[:, :, 1] < ranks[:, :, 0])
                )
                best_p = np.where(choose_e, q[:, :, 2], q[:, :, 1])
                rank = np.where(choose_e, ranks[:, :, 1], ranks[:, :, 0])
                worder = np.lexsort((ranks[:, :, 0], -ap), axis=1)[:, :6]
                eorder = np.lexsort((rank, -best_p), axis=1)[:, :6]
                t = np.arange(160)[:, None]
                for name, z in (("stationary", u[56:]), ("B drift", v[56:])):
                    checks[arm, name, "west_hits"] += int(z[t, worder, 0].sum())
                    wanted_e = choose_e[t, eorder]
                    checks[arm, name, "exclusive_hits"] += np.count_nonzero(
                        (z[t, eorder, 1] == wanted_e) & (z[t, eorder, 0] != wanted_e)
                    )
    print(
        "controlled original permanent archives",
        dict(checks),
        "receipt",
        sha(path / "controlled.json"),
    )


def public():
    """Use only the saved original probabilities, auxiliary tables and assessment bits."""
    import numpy as np

    path = Path(__file__).resolve().parents[1] / "evaluation"

    def sha(p):
        with p.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest()

    receipt = json.loads((path / "execution_receipt.json").read_bytes())
    assert (
        sha(path / "execution_receipt.json")
        == "9f2ba3d66c5cd7b5f811e22ea060d1d617bb4b981ce0d1d2a343c705be5b6798"
    )
    assert receipt["status"] == "passed" and receipt["identical_passes"] == 3
    assert sha(path / "implementation_lock.json") == receipt["implementation_lock_sha256"]
    for f in ("bases.csv.gz", "panels.csv.gz"):
        assert sha(path / f) == receipt["sha256"][f]
    assessment = path / "source/assessment.csv.gz"
    coverage = json.loads((path / "source/coverage.json").read_bytes())
    assert sha(assessment) == coverage["files"][assessment.name]["sha256"]
    with gzip.open(assessment, "rt") as f:
        assessed = {
            r["timestamp"]: tuple(int(r[k]) if r[k] else -1 for k in ("west", "east"))
            for r in csv.DictReader(f)
        }
    arms = (
        "a_support",
        "legacy",
        "root",
        "bank",
        "immediate",
        "warm_root",
        "warm_tree",
        "topology",
        "base",
        "pooled",
        "month",
        "rolling",
    )
    states = ("00", "10", "01", "11")
    totals = defaultdict(Counter)
    errors = Counter()
    with gzip.open(path / "bases.csv.gz", "rt") as a, gzip.open(path / "panels.csv.gz", "rt") as b:
        chunks = groupby(
            zip(csv.DictReader(a), csv.DictReader(b), strict=True),
            lambda p: (p[0]["scenario"], p[0]["clock"], int(p[0]["block"])),
        )
        for (scenario, clock, t), rows in chunks:
            pair = list(rows)
            assert all(
                all(x[k] == y[k] for k in ("scenario", "clock", "block", "timestamp"))
                for x, y in pair
            )
            if t < 48:
                continue
            aux = np.array([[float(x["q" + s]) for s in states] for x, _ in pair])
            r = np.column_stack(
                (aux[:, 2] / (aux[:, 0] + aux[:, 2]), aux[:, 3] / (aux[:, 1] + aux[:, 3]))
            )
            y = np.array([assessed[x["timestamp"]] for x, _ in pair])
            assert all(z["phase"] == "scored" for _, z in pair)
            complete = (y >= 0).all(axis=1)
            valid = y[:, 0] >= 0
            A, B = y[complete].T
            i = np.flatnonzero(complete)
            r_known = r[i, A]
            b_loss = -np.log(np.where(B, r_known, 1 - r_known))
            res = Counter(
                hours=len(pair),
                known_west=int(valid.sum()),
                complete=int(complete.sum()),
                unknown_both=int(((y < 0).all(axis=1)).sum()),
                conditional_nll=b_loss.sum(),
            )
            for v in (0, 1):
                mask = A == v
                res["count", v] = int(mask.sum())
                res["busy_east", v] = int(B[mask].sum())
                res["expected_east", v] = r_known[mask].sum()
            mbase = np.array([float(z["m_base"]) for _, z in pair])
            assert np.array_equal(mbase, [float(z["m"]) for z, _ in pair])
            for arm in arms:
                m = np.array([float(z["m_" + arm]) for _, z in pair])
                p = np.array([[float(z["p_" + arm + "_" + s]) for s in states] for _, z in pair])
                rq = np.column_stack((p[:, 2] / (p[:, 0] + p[:, 2]), p[:, 3] / (p[:, 1] + p[:, 3])))
                errors["conditional"] = max(errors["conditional"], np.max(abs(rq - r)))
                assert np.max(abs(rq - r)) < 1e-12
                west = -np.log(np.where(y[:, 0] == 1, m, 1 - m))
                full_score = -np.log(p[i, A + 2 * B])
                if len(i):
                    error = np.max(abs(full_score - west[complete] - b_loss))
                    errors["decomposition"] = max(errors["decomposition"], error)
                    assert error < 2e-12
                res["west_valid", arm] = west[valid].sum()
                res["west_common", arm] = west[complete].sum()
                res["joint", arm] = full_score.sum()
            totals[scenario, clock].update(res)
    print("public row max absolute errors", dict(errors))
    for key, res in totals.items():
        print(
            key,
            "hours, valid west, complete, neither, common east|west loss",
            *(
                res[k]
                for k in ("hours", "known_west", "complete", "unknown_both", "conditional_nll")
            ),
        )
        print(
            "A=0,1 strata: count, actual east busy, summed predicted east busy",
            [tuple(res[k, v] for k in ("count", "busy_east", "expected_east")) for v in (0, 1)],
        )
        for arm in ("a_support", "legacy", "bank"):
            wa, wc, jo = [
                res[k, "base"] - res[k, arm] for k in ("west_valid", "west_common", "joint")
            ]
            assert abs(wc - jo) < 1e-8
            print(
                arm,
                "gain vs direct quarter: all known A, A on complete, joint on complete",
                wa,
                wc,
                jo,
            )
        assert res["hours"] == 35056
    assert len(totals) == 4
    print("public receipt", sha(path / "execution_receipt.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--public",
        action="store_true",
        help="also audit the original public assessment and scored probabilities",
    )
    parser.add_argument(
        "--controlled",
        action="store_true",
        help="also verify the stationary and second-only permanent-outage original forecasts",
    )
    args = parser.parse_args()
    finite_examples()
    controlled()
    if args.controlled:
        controlled_archive()
    if args.public:
        public()
