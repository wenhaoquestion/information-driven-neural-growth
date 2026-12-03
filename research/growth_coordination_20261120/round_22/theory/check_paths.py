"""Finite R22 policy paths. Independent count arithmetic, checked against the native gate."""

from dataclasses import dataclass
from functools import cache
from itertools import product
from pathlib import Path
import sys

import numpy as np

ROUND = Path(__file__).resolve().parents[1]
OFF = (-1.5, -1.0, -0.5, -0.25, -0.125, 0.0, 0.125, 0.25, 0.5, 1.0, 1.5)
K = len(OFF)
W = 24
CELLS = np.array(list(product((0, 1), repeat=2)))
N = 8  # Known and held-out cohorts each have eight physical hours in each of the four cells.
ZERO = (0, 5)


def leaf(k):
    return (0, k)


def branch(j, left, right):
    return (1, j, left, right)


def walk(tree, path=(), used=()):
    yield path, tree, used
    if tree[0]:
        for side, child in enumerate(tree[2:]):
            yield from walk(child, path + (side,), used + (tree[1],))


def replace(tree, path, node):
    if not path:
        return node
    _, j, lo, hi = tree
    return (
        branch(j, replace(lo, path[1:], node), hi)
        if path[0] == 0
        else branch(j, lo, replace(hi, path[1:], node))
    )


@cache
def route(tree):
    if tree[0] == 0:
        return np.full(len(CELLS), tree[1], dtype=int)
    return np.where(CELLS[:, tree[1]], route(tree[3]), route(tree[2]))


@cache
def options(tree):
    edits = [(tree, "hold", ())]
    for path, node, used in walk(tree):
        if node[0] == 0:
            edits.extend(
                (replace(tree, path, leaf(k)), "refit", path) for k in range(K) if k != node[1]
            )
            if len(path) < 2:
                for j in set(range(CELLS.shape[1])) - set(used):
                    edits.extend(
                        (replace(tree, path, branch(j, leaf(a), leaf(b))), "split", path)
                        for a, b in product(range(K), repeat=2)
                    )
        elif not (node[2][0] or node[3][0]):
            edits.extend((replace(tree, path, leaf(k)), "merge", path) for k in range(K))

    def tie(entry):
        t, kind, _ = entry
        return (kind != "hold", sum(not n[0] for _, n, _ in walk(t)), t)

    edits.sort(key=tie)
    return edits, np.array([route(t) for t, _, _ in edits])


def loss_table(n, pos):
    b = np.array(OFF)
    return n * np.logaddexp(0, b) - (pos[:, None] * b)


def score(tree, table):
    return table[np.arange(len(CELLS)), route(tree)].sum()


def nominate(I, train):
    opts, routes = options(I)
    scores = train[np.arange(len(CELLS)), routes].sum(axis=1)
    i = np.argmin(np.round(scores, 10))
    T, edit, path = opts[i]
    if edit != "split":
        return T, edit, None
    parents = [replace(I, path, leaf(k)) for k in range(K)]
    p_loss = np.round([score(p, train) for p in parents], 10)
    P = I if np.round(score(I, train), 10) == p_loss.min() else parents[p_loss.argmin()]
    return T, edit, P


@dataclass
class Run:
    trees: list
    decisions: list
    requests: list
    losses: np.ndarray


def simulate(blocks, delay, guard, fallback=True):
    tables = [loss_table(N, np.array(pos)) for pos in blocks]
    # Every synthetic warm cell is exactly balanced. Both cohorts are observed
    # then, so each warm block carries twice one cohort's post-cut mass.
    train = [tab * (2 if t < W else 1) for t, tab in enumerate(tables)]
    I = ZERO
    pending = None
    issued = {}
    trees = []
    decisions = []
    requests = []

    def settle(u, t):
        nonlocal pending, I
        if pending is None or issued.get(u) != pending["o"]:
            return
        r = pending
        r["used"] += 1
        r["g"] += score(I, tables[u]) - score(r["T"], tables[u])
        if r["P"] is not None:
            r["p"] += score(I, tables[u]) - score(r["P"], tables[u])
        bound = np.log(20 if r["P"] is not None else 10)
        close = None
        if r["g"] >= bound:
            close = "upper"
        elif r["g"] <= -bound:
            close = "lower"
        elif r["used"] == 4:
            close = "horizon"
        if close is None and (
            t != len(blocks) or u < max(v for v, orig in issued.items() if orig == r["o"])
        ):
            return
        if close is None:
            close = "censored"
        choice = "keep"
        if close == "upper" and (r["P"] is None or not guard or r["g"] - r["p"] >= np.log(10)):
            choice = "nominee"
        elif r["P"] is not None and close != "censored" and fallback and r["p"] >= np.log(20):
            choice = "parent"
        decisions.append(
            (r["o"], u, t, close, choice, r["edit"], I, r["T"], r["P"], r["g"], r["p"])
        )
        if t < len(blocks) and choice != "keep":
            I = r["T"] if choice == "nominee" else r["P"]
        pending = None

    for t in range(len(blocks)):
        if t >= delay:
            settle(t - delay, t)
        if t >= W and pending is None:
            hist = list(range(t - delay - 3, t - delay + 1))
            fit = sum(train[u] for u in hist)
            T, edit, P = nominate(I, fit)
            requests.append((t, I, T, P, edit, len(options(I)[0])))
            if T != I:
                pending = dict(o=t, T=T, P=P, edit=edit, g=0.0, p=0.0, used=0)
        if pending is not None and t - pending["o"] < 4:
            issued[t] = pending["o"]
        trees.append(I)
    for u in range(len(blocks) - delay, len(blocks)):
        settle(u, len(blocks))
    return Run(trees, decisions, requests, np.array([score(x, y) for x, y in zip(trees, tables)]))


def compare(blocks, d=2, fallback=True):
    a = simulate(blocks, d, False, fallback)
    b = simulate(blocks, d, True, fallback)
    return a, b, a.losses - b.losses


def tape(tail=18):
    return (
        [(4, 4, 4, 4)] * W
        + [(6, 8, 6, 8)] * 3
        + [(6, 6, 6, 6)] * 2
        + [(5, 5, 5, 5)]
        + [(3, 7, 7, 3)] * tail
    )


def edit_decomposition(run, tables):
    initial = run.trees[W]
    total = 0.0
    for t in range(W + 1, len(tables)):
        before, after = run.trees[t - 1 : t + 1]
        if before != after:
            total += sum(score(after, tab) - score(before, tab) for tab in tables[t:])
    direct = sum(local - score(initial, tab) for local, tab in zip(run.losses[W:], tables[W:]))
    assert abs(total - direct) < 1e-11
    return total


def check_native(blocks, d, mode, ref):
    sys.path.insert(0, str(ROUND / "prototype"))
    from gate_head import GateHead

    head = GateHead(2, mode, d, W)
    x = np.tile(np.repeat(CELLS, N, axis=0), (2, 1)).astype(np.uint8)
    q = np.full((len(x), 4), 0.25)
    p = np.full(len(x), 0.5)
    reviews = []

    def labels(t):
        cohort = np.concatenate([np.arange(N) < k for k in blocks[t]]).astype(np.int8)
        ax = np.tile(cohort, 2)
        by = np.tile(np.arange(N) % 2, 8).astype(np.int8)
        if t >= W:
            ax[len(cohort) :] = -1
            by[:] = -1
        return np.column_stack((ax, by)), cohort

    def release(t, terminal):
        y, _ = labels(t)
        out = head.release(t, y, terminal=terminal)
        if out["review"] is not None:
            reviews.append(out["review"])

    for t in range(len(blocks)):
        if t >= d:
            release(t - d, False)
        panel = head.issue(t, q, x, m=p)
        assert panel.tree == ref.trees[t]
        for tree, forecast in (
            (panel.tree, panel.a_probabilities),
            (panel.shadow_tree, panel.shadow_a_probabilities),
            (panel.parent_tree, panel.parent_a_probabilities),
        ):
            if tree is not None:
                logits = np.array(OFF)[route(tree)]
                expected = np.tile(np.repeat(1 / (1 + np.exp(-logits)), N), 2)
                assert np.allclose(expected, forecast, rtol=0, atol=4e-15)
        _, obs = labels(t)
        pred = panel.a_probabilities[len(obs) :]
        actual = -np.where(obs, np.log(pred), np.log1p(-pred)).sum()
        assert abs(actual - ref.losses[t]) < 5e-12
        if panel.ranking is not None:
            _, I, T, P, edit, n = next(z for z in ref.requests if z[0] == t)
            r = panel.ranking
            assert (
                r["incumbent_tree"],
                r["winner_tree"],
                r["parent_tree"],
                r["candidate_count"],
            ) == (
                I,
                T,
                P,
                n,
            )
    for t in range(len(blocks) - d, len(blocks)):
        release(t, True)
    assert len(reviews) == len(ref.decisions)
    for archived, direct in zip(reviews, ref.decisions):
        o, u, t, reason, who, edit, I, T, P, gti, gpi = direct
        assert (archived["origin"], archived["block_id"], archived["edit"]) == (o, u, edit)
        assert archived["reason"] == ("terminal_censored" if reason == "censored" else reason)
        role = (
            "censored"
            if reason == "censored"
            else {"nominee": "T", "parent": "P", "keep": "I"}[who]
        )
        assert archived["decision_role"] == role and abs(archived["gain_ti"] - gti) < 5e-12
        if P is not None:
            assert abs(archived["gain_pi"] - gpi) < 5e-12
            assert abs(archived["gain_tp"] - (gti - gpi)) < 5e-12
        assert archived["effective_issue_id"] == (
            t if t < len(blocks) and role in ("T", "P") else None
        )
    return head.accounting()["scored"]


def main():
    blocks = tape()
    tables = [loss_table(N, np.array(counts)) for counts in blocks]
    for d, fb in product((2, 1), (True, False)):
        u, g, gain = compare(blocks, d, fb)
        path_diff = edit_decomposition(u, tables) - edit_decomposition(g, tables)
        assert abs(path_diff - gain[W:].sum()) < 1e-11
        if d == 2 and fb:
            o, _, t, _, choice, _, _, split, parent, ti, pi = g.decisions[0]
            assert (o, t, choice) == (26, 29, "parent") and ti > np.log(20) and pi - ti > 0.8
            frozen = np.array([score(split, tab) - score(parent, tab) for tab in tables[t:]])
            adaptation = sum(
                (score(ut, tab) - score(split, tab)) - (score(gt, tab) - score(parent, tab))
                for ut, gt, tab in zip(u.trees[t:], g.trees[t:], tables[t:])
            )
            assert min(frozen) > 0.15 and np.allclose(frozen, gain[29], rtol=0, atol=1e-12)
            assert abs(frozen.sum() + adaptation - path_diff) < 1e-11 and gain[W:].sum() < -33
            assert g.trees[t:] == [leaf(7)] * (len(blocks) - t)
            end = branch(1, branch(0, leaf(2), leaf(10)), branch(0, leaf(10), leaf(2)))
            assert u.trees[41] != end and u.trees[42:] == [end] * (len(blocks) - 42)
            print("fork T/I,P/I,T/P", ti, pi, ti - pi, "first held-out service", gain[29])
            print("frozen fork, subsequent adaptation", frozen.sum(), adaptation)
            print(
                "chronological contributions",
                [
                    (lo, hi, float(gain[lo:hi].sum()))
                    for lo, hi in [(24, 29), (29, 39), (39, 42), (42, 48)]
                ],
            )
            pt = loss_table(N, np.array(blocks[-1]))
            assert nominate(end, 4 * pt)[1] == "hold"
            T, edit, _ = nominate(leaf(7), 4 * pt)
            per = score(leaf(7), pt) - score(T, pt)
            assert (edit, T) == ("refit", leaf(8)) and 0 < 4 * per < np.log(10)
            print(
                "one parity panel root(0.25) -> root(0.5) gain",
                per,
                "long-run ordinary gain per block",
                gain[-1],
            )
        ext = compare(tape(tail=30), d, fb)[2]
        assert np.allclose(ext[: len(gain)], gain, atol=1e-13, rtol=0)
        print(
            "delay",
            d,
            "fallback",
            fb,
            "U/G held-out loss",
            u.losses[W:].sum(),
            g.losses[W:].sum(),
            "U-G",
            gain[W:].sum(),
            "tail per block",
            gain[-1],
        )
        for tag, ref in [("unguarded", u), ("guarded", g)]:
            mode = tag if fb else tag + "_no_fallback"
            work = check_native(blocks, d, mode, ref)
            fields = (
                "rankings",
                "ranked_candidates",
                "shadow_panels",
                "used_shadow_panels",
                "discarded_shadow_panels",
                "routed_predicate_tests",
                "operating_parent_issue_rows",
                "operating_parent_new_forecast_rows",
                "operating_parent_loss_rows",
                "operating_parent_new_loss_rows",
                "audit_parent_issue_rows",
                "matched_split_closures",
                "matched_service_extra_forecast_rows",
            )
            print(mode, {k: work[k] for k in fields})


if __name__ == "__main__":
    main()
