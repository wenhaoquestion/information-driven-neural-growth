"""Finite R22 population capacity, analytic patience use and published timing receipts."""

from itertools import product
from math import comb, exp, fsum, log, log1p
from pathlib import Path
import argparse
import gzip
import hashlib
import json


GRID = (-1.5, -1.0, -0.5, -0.25, -0.125, 0.0, 0.125, 0.25, 0.5, 1.0, 1.5)
REGIMES = {
    "stable": (0.0, 0.0),
    "common": (1.0, 1.0),
    "subgroup": (-1.0, 1.0),
    "asymmetric": (0.0, 1.5),
}
COUNTS = {
    "alternating": (32, 64, 0, 96),
    "uniform": (32, 160, 0, 0),
    "persistent": (32, 0, 160, 0),
    "transient": (176, 0, 16, 0),
    "stationary": (192, 0, 0, 0),
}
TYPES = list(product((-1, 1), repeat=3))  # H,V,X, all fair
PROTO = Path(__file__).resolve().parents[1] / "prototype"


def marginal(h, v):
    both, discord = exp(0.8 * v), 2 * exp(-0.4 * v)
    return (both + discord / (1 + exp(-0.35 * h - 0.1 * v))) / (1 + both + discord)


def forecasts(left, right):
    out = []
    for h, v, x in TYPES:
        m = marginal(h, v)
        e = exp(left if x < 0 else right)
        out.append(m * e / (1 - m + m * e))
    return out


def risk(truth, forecast):
    return (
        -64 * fsum(y * log(p) + (1 - y) * log1p(-p) for y, p in zip(truth, forecast)) / len(truth)
    )


def top_six(truth, forecast):
    seen = 0.0
    count = 0
    total = 0.0
    for p in sorted(set(forecast), reverse=True):
        group = [y for f, y in zip(forecast, truth) if f == p]
        count += len(group)
        u = count / len(truth)
        filled = 6 - fsum((6 - j) * comb(64, j) * u**j * (1 - u) ** (64 - j) for j in range(6))
        total += (filled - seen) * fsum(group) / len(group)
        seen = filled
    assert abs(seen - 6) < 1e-12
    return total


def fit(t):
    def best(candidates):
        return min(candidates, key=lambda c: risk(t, forecasts(*c)))

    return best([(u, u) for u in GRID]), best(list(product(GRID, repeat=2)))


def population():
    profiles = {}
    for label, pair in REGIMES.items():
        t = forecasts(*pair)
        root, stump = fit(t)
        assert stump == pair
        p = forecasts(*root)
        no_x = [(t[j // 2 * 2] + t[j // 2 * 2 + 1]) / 2 for j in range(len(t))]
        raw, ng, opt = (risk(t, z) for z in (p, no_x, t))
        profiles[label] = (t, raw, opt)
        print(
            "phase",
            label,
            "root",
            root[0],
            "stump",
            stump,
            "root/no-X optimum/stump nats/64",
            *(f"{v:.6f}" for v in (raw, ng, opt)),
            "hits root/stump",
            *(f"{top_six(t, v):.6f}" for v in (p, t)),
        )
    for law, counts in COUNTS.items():
        assert sum(counts) == 192
        mean = [
            sum(n * profiles[k][0][i] for n, k in zip(counts, REGIMES)) / 192
            for i in range(len(TYPES))
        ]
        root, stump = fit(mean)
        R, S = (risk(mean, forecasts(*v)) for v in (root, stump))
        phase_root, phase_stump = (
            sum(n * profiles[k][j] for n, k in zip(counts, REGIMES)) for j in (1, 2)
        )
        assert 192 * S >= phase_stump - 1e-10 and 192 * R >= phase_root - 1e-10
        print(
            "deployment",
            law,
            "fixed root/stump",
            root[0],
            stump,
            "total fixed root/stump, phase root/stump",
            *(f"{v:.4f}" for v in (192 * R, 192 * S, phase_root, phase_stump)),
            "random-mask expected withheld gap",
            f"{0.25 * (phase_root - phase_stump):.5f}",
        )


def pricing():
    from check_patience import TABLE, enumerate_stops

    for name, t in zip(("I", "P", "T"), TABLE):
        dist = enumerate_stops(t)
        consumed = fsum(v * (k - j) for (u, m, j, c, k), v in dist.items())
        issued = [
            fsum(v * (min(4, k + d - 1) - min(4, j + d - 1)) for (u, m, j, c, k), v in dist.items())
            for d in (2, 1)
        ]
        print(
            "patience",
            name,
            "extra releases/issued shadows at delays 2,1",
            *(f"{v:.7f}" for v in (consumed, *issued)),
        )
    rec = json.loads((PROTO / "timing.json").read_bytes())
    assert rec["status"] == "PASS" and rec["fixture_seed"] == 892337
    for k, file in (("model_lock_sha256", "model_lock.json"), ("script_sha256", "timing.py")):
        assert hashlib.sha256((PROTO / file).read_bytes()).hexdigest() == rec[k]
    for name in ("root", "bank", "unguarded", "guarded"):
        for d in (2, 1):
            r = rec["arms"][f"{name}_{d}"]
            tm = r["median_us_per_call"]
            w = r["outcome"]["work"]
            print(
                "fixture cost",
                name,
                d,
                "later issue/release us",
                f"{tm['later_scored_issue']:.3f}",
                f"{tm['scored_release']:.3f}",
                "peak numeric",
                w["peak_state_array_bytes"],
            )
    print(
        "bank expert-row equivalents issued and expected scored over 192 panels",
        1331 * 64 * 192,
        1331 * 48 * 192,
    )


def archived():
    """Price only the bank/root forecasts and work counters on original common-subgroup paths."""
    import numpy as np

    folder = PROTO / "results"

    def digest(file):
        with file.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest()

    m = json.loads((folder / "controlled.json").read_bytes())
    rt = json.loads((folder / "runtime.json").read_bytes())
    assert digest(folder / "controlled.json") == rt["controlled_sha256"] and rt["exit_code"] == 0
    stem = m["conditions"]["common_subgroup_permanent"]
    arc, event = folder / stem["archive"], folder / stem["events"]
    assert digest(arc) == m["ledgers"][arc.name] and digest(event) == m["event_ledgers"][event.name]
    scores = []
    work = []
    with np.load(arc, allow_pickle=False) as data, gzip.open(event, "rt") as stream:
        for seed, line in zip(m["seeds"], stream, strict=True):
            rec = json.loads(line)
            assert rec["seed"] == seed
            get = lambda key: data[f"seed_{seed}_{key}"]
            rate = get("true_a")
            base = get("base_a")
            aa = get("a_probabilities")
            pred = aa[:, [m["policies"].index(k) for k in ("root", "bank")]]
            assert np.max(abs(aa[:, m["policies"].index("truth")] - rate)) < 1e-12
            loss = -(rate * np.log(pred) + (1 - rate) * np.log1p(-pred))
            table = []
            for a, b, c in ((24, 56, 0), (56, 120, 1), (120, 216, 0.5)):
                p = base[a:b] * exp(c) / (1 - base[a:b] + base[a:b] * exp(c))
                t = rate[a:b]
                ref = -(t * np.log(p) + (1 - t) * np.log1p(-p))
                oracle = -(t * np.log(t) + (1 - t) * np.log1p(-t))
                calc = np.concatenate(
                    (
                        loss[:, :, a:b].sum(axis=-1).mean(axis=-1),
                        np.broadcast_to(
                            [ref.sum(axis=-1).mean(), oracle.sum(axis=-1).mean()], (2, 2)
                        ),
                    ),
                    axis=1,
                )
                table.append(calc)
            scores.append(table)
            wr = []
            for d in m["delays"]:
                ds = []
                for name in ("root", "bank", "unguarded", "guarded"):
                    v = rec["clocks"][str(d)]["policies"][name]["work"]
                    t = rec["timing"][str(d)][name]
                    ms = (
                        sum(
                            t[k]
                            for k in (
                                "construct_ns",
                                "warm_issue_ns",
                                "warm_release_ns",
                                "scored_issue_ns",
                                "scored_release_ns",
                                "terminal_release_ns",
                            )
                        )
                        / 1e6
                    )
                    q = v["scored"]
                    ds.append(
                        [
                            q["candidate_score_rows"],
                            q["bank_expert_rows_issued"],
                            q["bank_expert_rows_scored"],
                            v["peak_state_array_bytes"],
                            ms,
                        ]
                    )
                wr.append(ds)
            work.append(wr)
    for phase, entry in zip(("stable", "common", "asymmetric"), np.mean(scores, axis=0)):
        for d, values in zip(m["delays"], entry):
            print(
                "archived expected A nats/64, root/bank/oracle root/oracle stump",
                phase,
                d,
                *(f"{v:.5f}" for v in values),
            )
    for d, names in zip(m["delays"], np.mean(work, axis=0)):
        for name, v in zip(("root", "bank", "unguarded", "guarded"), names):
            print(
                "archived cost candidate-score rows / bank issued / bank scored / peak bytes / total ms",
                d,
                name,
                *(f"{x:.2f}" for x in v),
            )
    gate = json.loads((folder / "gate_costs.json").read_bytes())
    assert gate["status"] == "PASS" and gate["clocks"] == m["delays"] and gate["closures"] == 95
    for row in gate["prices"]:
        assert row["median"] == sorted(row["samples"])[len(row["samples"]) // 2]
        print("gate cost", row["component"], f"{row['median']:.3f}", row["unit"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--population-only", action="store_true")
    parser.add_argument(
        "--archive", action="store_true", help="Read the finalized common-subgroup archive."
    )
    args = parser.parse_args()
    population()
    if not args.population_only:
        pricing()
    if args.archive:
        archived()
