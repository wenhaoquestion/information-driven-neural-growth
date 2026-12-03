"""Read original R19 issue trees. Compute post-change population risk without fitting a policy."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "prototype"
GRID = np.array([-1.5, -1, -0.5, -0.25, -0.125, 0, 0.125, 0.25, 0.5, 1, 1.5])
MODES = ("conditional", "named", "immediate", "warm_tree", "topology", "root")
WARM, CHANGE, END = 24, 56, 216


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def thaw(tree):
    return tuple(thaw(i) if isinstance(i, list) else i for i in tree)


def leaves(tree, path=()):
    if tree[0] == 0:
        yield path, tree[1]
    else:
        _, pred, low, high = tree
        yield from leaves(low, path + ((pred, -1),))
        yield from leaves(high, path + ((pred, 1),))


def route(tree, bits):
    if tree[0] == 0:
        return GRID[tree[1]]
    _, pred, low, high = tree
    return np.where((bits >> pred) & 1, route(high, bits), route(low, bits))


def sig(z):
    return 1 / (1 + np.exp(-z))


@dataclass(frozen=True)
class Measures:
    root: str
    leaf_count: int
    coverage: float
    exact: bool
    all_directions: bool
    risk: float
    best_topology: float


class Law:
    def __init__(self, name, roles):
        self.name = name
        self.coords = [roles[n] for n in ("H", "A", "B")]
        self.required = {roles["A"]} if name == "hetero" else {roles["A"], roles["B"]}
        cells = np.array(list(product((-1, 1), repeat=4)))
        h, a, b, v = cells.T
        self.signs = dict(zip(self.coords, (h, a, b)))
        self.delta = a if name == "hetero" else a * b
        self.z = 0.35 * h + 0.10 * v
        d = 2 * np.exp(-0.4 * v) / (1 + np.exp(0.8 * v) + 2 * np.exp(-0.4 * v))
        m = sig(self.z + self.delta)
        z = self.z[:, None] + GRID
        self.losses = d[:, None] * (np.logaddexp(0, z) - m[:, None] * z)
        self.oracle = float(
            (d * (np.logaddexp(0, self.z + self.delta) - m * (self.z + self.delta))).mean()
        )
        self.root_opt = float(self.losses.mean(axis=0).min())

    def measure(self, tree):
        risk = fit = coverage = 0.0
        exact = directions = True
        nodes = list(leaves(tree))
        for path, k in nodes:
            seen = {j for j, _ in path}
            assert len(path) <= 2 and len(seen) == len(path)
            mask = np.ones(len(self.z), dtype=bool)
            for j, s in path:
                if j in self.signs:
                    mask &= self.signs[j] == s
            weight = 1 / (16 * 2 ** len(seen - self.signs.keys()))
            leaf_scores = self.losses[mask].sum(axis=0) * weight
            risk += leaf_scores[k]
            fit += leaf_scores.min()
            coverage += mask.sum() * weight * self.required.issubset(seen)
            exact &= bool(np.all(self.delta[mask] == GRID[k]))
            directions &= bool(
                np.all(np.sign(self.z[mask] + GRID[k]) == np.sign(self.z[mask] + self.delta[mask]))
            )
        root = (
            "leaf"
            if tree[0] == 0
            else dict(zip(self.coords, ("H", "A", "B"))).get(tree[1], "other")
        )
        assert coverage in (0.0, 0.5, 1.0) and self.oracle - 1e-13 <= fit <= risk + 1e-13
        assert (not exact or directions) and (coverage == 1 or not directions)
        return Measures(root, len(nodes), coverage, exact, directions, risk, fit)

    def check_dense(self, tree):
        bits = np.tile(np.arange(4096), 2)
        v = np.repeat([-1, 1], 4096)
        h, a, b = (2 * ((bits >> j) & 1) - 1 for j in self.coords)
        z = 0.35 * h + 0.10 * v
        delta = a if self.name == "hetero" else a * b
        m, s = sig(z + delta), sig(z + route(tree, bits))
        d = 2 * np.exp(-0.4 * v) / (1 + np.exp(0.8 * v) + 2 * np.exp(-0.4 * v))
        dense = np.mean(-d * (m * np.log(s) + (1 - m) * np.log1p(-s)))
        assert abs(dense - self.measure(tree).risk) < 2e-14


def wrong(state, name):
    return name == "interaction" and state.root in ("H", "other")


def count_runs(values):
    return sum(bool(x) and (i == 0 or not values[i - 1]) for i, x in enumerate(values))


def path_summary(law, mode, states, trees, event):
    out = Counter()
    commission = thaw(event["commission"]["tree"])
    out["warm_split"] = int(commission[0] == 1)
    if mode != "immediate":
        assert commission == trees[WARM]
    if mode in ("conditional", "named", "root"):
        assert commission[0] == 0
    installs = {}
    for e in event["reviews"]:
        if e["installed"]:
            t = e["effective_issue_id"]
            assert t not in installs and trees[t] == thaw(e["nominee_tree"])
            installs[t] = (e["origin"], e["edit"])
    if mode == "immediate":
        for e in event["immediate_edits"]:
            t = e["effective_issue_id"]
            assert e["origin"] == t and trees[t] == thaw(e["nominee_tree"])
            installs[t] = (t, e["edit"])
    for t in range(WARM + 1, END):
        assert (t in installs) == (trees[t] != trees[t - 1])
    changed = states[CHANGE:]
    cap = [s.coverage == 1 for s in changed]
    lock = [wrong(s, law.name) for s in changed]
    out["paths"] = 1
    for s in states[WARM:CHANGE]:
        out["stable_cover" + str(int(2 * s.coverage))] += 1
    out["never_grew_scored"] = int(all(s.leaf_count == 1 for s in states[WARM:]))
    out["never_grew_changed"] = int(all(s.leaf_count == 1 for s in changed))
    out["never_complete"] = int(not any(cap))
    out["onset_" + states[CHANGE].root] = 1
    out["onset_partial"] = int(states[CHANGE].coverage == 0.5)
    out["onset_complete"] = int(cap[0])
    out["runs_complete"] = count_runs(cap)
    out["losses_complete"] = sum(cap[i - 1] and not cap[i] for i in range(1, len(cap)))
    out["regains_complete"] = max(0, count_runs(cap) - 1)
    out["cap_at_end"] = int(cap[-1])
    out["lock_ever"] = int(any(lock))
    out["lock_runs"] = count_runs(lock)
    out["lock_exits"] = sum(lock[i - 1] and not lock[i] for i in range(1, len(lock)))
    out["lock_to_complete_paths"] = int(
        any(lock[i] and any(cap[i + 1 :]) for i in range(len(lock)))
    )
    out["lock_at_end"] = int(lock[-1])
    h_root = [s.root == "H" for s in changed]
    out["h_root_ever"] = int(any(h_root))
    out["h_root_exits"] = sum(h_root[i - 1] and not h_root[i] for i in range(1, len(h_root)))
    out["h_root_to_complete_paths"] = int(
        any(h_root[i] and any(cap[i + 1 :]) for i in range(len(cap)))
    )
    out["h_root_at_end"] = int(h_root[-1])
    out["below_best_root_issues"] = sum(s.risk < law.root_opt - 1e-12 for s in changed)
    for s in changed:
        out["cover" + str(int(2 * s.coverage))] += 1
        out["root_" + s.root] += 1
        out["size" + str(s.leaf_count)] += 1
        if law.name == "interaction" and s.root == "H":
            out["h_root_best_fit_issues"] += abs(s.risk - s.best_topology) < 1e-12
        out["exact_issues"] += s.exact
        out["direction_issues"] += s.all_directions
        out["risk"] += s.risk
        out["fit"] += s.best_topology
    out["exact_ever"] = int(any(s.exact for s in changed))
    out["correct_direction_ever"] = int(any(s.all_directions for s in changed))
    if any(cap):
        first = CHANGE + cap.index(True)
        out["first_post_index_sum"] = first - CHANGE
        # Latest uninterrupted spell for the current root, through first full service.
        j = first
        while j > WARM and trees[j - 1][0] and trees[j][0] and trees[j - 1][1] == trees[j][1]:
            j -= 1
        if trees[j][0] == 0:
            raise AssertionError("fully capable tree has no root predicate")
        source = (
            "warm"
            if j == WARM and commission[0] and commission[1] == trees[j][1]
            else ("pre" if installs[j][0] < CHANGE else "post")
        )
        out["first_full_root_origin_" + source] = 1
        out["first_full_predate"] = int(first == CHANGE)
        out["first_full_issue"] = first
        if mode == "conditional" and law.name == "interaction":
            assert j in installs
            out["this_root_origin"] = installs[j][0]
            out["this_root_effective"] = j
    return out


def fixture():
    leaf = lambda c: (0, GRID.tolist().index(c))
    node = lambda j, a, b: (1, j, a, b)
    roles = dict(H=8, A=4, B=2)
    law = Law("interaction", roles)
    down = node(2, leaf(1), leaf(-1))
    up = node(2, leaf(-1), leaf(1))
    parity = node(4, down, up)
    partial = node(4, down, leaf(0))
    trap = node(8, node(4, leaf(0.125), leaf(0.25)), node(2, leaf(-0.125), leaf(0)))
    for tree, covered in [(parity, 1), (partial, 0.5), (trap, 0)]:
        assert law.measure(tree).coverage == covered
        law.check_dense(tree)
    assert law.measure(parity).exact and abs(law.measure(parity).risk - law.oracle) < 1e-13
    print("fixture passed: complete, partial, wrong root with A/B in disjoint subtrees")


def analyze(folder):
    manifest = json.loads((folder / "controlled.json").read_text())
    assert (
        sha(folder / "controlled.json")
        == json.loads((folder / "runtime.json").read_text())["controlled_sha256"]
    )
    assert manifest["phase_ranges"]["changed"] == [CHANGE, END] and len(manifest["seeds"]) == 24
    summary = defaultdict(Counter)
    examples = defaultdict(list)
    for name in ("hetero", "interaction"):
        fn = name + ".npz"
        events = name + ".jsonl.gz"
        assert (
            sha(folder / fn) == manifest["ledgers"][fn]
            and sha(folder / events) == manifest["event_ledgers"][events]
        )
        seeds = set()
        with (
            np.load(folder / fn, allow_pickle=False) as data,
            gzip.open(folder / events, "rt") as stream,
        ):
            for line in stream:
                row = json.loads(line)
                seed = row["seed"]
                assert seed not in seeds and row["law"] == name
                seeds.add(seed)
                ids = data[f"seed_{seed}_tree_ids"]
                probs = data[f"seed_{seed}_probabilities"]
                bases = data[f"seed_{seed}_bases"]
                bits = data[f"seed_{seed}_feature_masks"]
                truth = data[f"seed_{seed}_true_probabilities"]
                catalog = [thaw(t) for t in row["tree_catalog"]]
                law = Law(name, row["coordinates"])
                measured = {}
                for ci, delay in enumerate(manifest["delays"]):
                    for mode in MODES:
                        mi = manifest["native_policies"].index(mode)
                        assert mi == manifest["policies"].index(mode)
                        seq = ids[ci, mi]
                        assert np.all(seq >= 0)
                        trees = [catalog[i] for i in seq]
                        for i in np.unique(seq):
                            if i not in measured:
                                measured[i] = law.measure(catalog[i])
                            selected = seq == i
                            z = np.log(bases[selected, :, 1] / bases[selected, :, 2])
                            s = sig(z + route(catalog[i], bits[selected]))
                            d = bases[selected, :, 1:3].sum(axis=-1)
                            np.testing.assert_allclose(
                                probs[ci, mi, selected, :, 1], d * s, atol=3e-15, rtol=0
                            )
                            np.testing.assert_allclose(
                                probs[ci, mi, selected, :, 2], d * (1 - s), atol=3e-15, rtol=0
                            )
                        states = [measured[i] for i in seq]
                        event = row["clocks"][str(delay)]["policies"][mode]
                        counts = path_summary(law, mode, states, trees, event)
                        pi = probs[ci, mi, CHANGE:, :, 1:3]
                        norm = pi.sum(axis=-1, keepdims=True)
                        counts["case_risk"] = (
                            -float((truth[CHANGE:, :, 1:3] * np.log(pi / norm)).sum()) / 64
                        )
                        summary[name, delay, mode].update(counts)
                        if mode == "conditional" and name == "interaction":
                            examples[name, delay].append((seed, dict(counts)))
                law.check_dense(
                    catalog[ids[0, manifest["native_policies"].index("conditional"), -1]]
                )
        assert seeds == set(manifest["seeds"])
    return summary, examples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fixture", action="store_true", help="exercise only the small synthetic trees"
    )
    parser.add_argument(
        "--detail", action="store_true", help="print path-by-path primary hidden topology counts"
    )
    args = parser.parse_args()
    fixture()
    if args.fixture:
        return
    totals, examples = analyze(ROOT / "results")
    for (name, d, mode), c in totals.items():
        assert sum(c[k] for k in ("cover0", "cover1", "cover2")) == 24 * 160
        print(
            f"{name} d={d} {mode}", json.dumps(dict(sorted(c.items())), default=lambda x: x.item())
        )
        print(
            "  per-hour cube / topology refit / original-case",
            *[round(c[k] / 3840, 9) for k in ("risk", "fit", "case_risk")],
        )
    if args.detail:
        for (_, d), group in examples.items():
            for seed, c in group:
                print(
                    "primary hidden",
                    d,
                    seed,
                    {
                        k: c.get(k, 0)
                        for k in (
                            "cover0",
                            "cover1",
                            "cover2",
                            "exact_issues",
                            "onset_leaf",
                            "onset_A",
                            "onset_B",
                            "onset_H",
                            "onset_other",
                            "root_H",
                            "root_other",
                            "lock_exits",
                            "regains_complete",
                            "first_full_issue",
                            "this_root_origin",
                            "this_root_effective",
                        )
                    },
                )


if __name__ == "__main__":
    main()
