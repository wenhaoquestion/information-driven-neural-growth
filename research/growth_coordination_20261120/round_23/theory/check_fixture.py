"""Literal all-k native switch paths on a constructed two-feature tape; no study archives."""

import argparse
from dataclasses import dataclass, replace
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

PREVIOUS = Path(__file__).resolve().parents[2] / "round_22"
sys.path.insert(0, str(PREVIOUS / "theory"))
sys.path.insert(0, str(PREVIOUS / "prototype"))
import check_paths as previous
from gate_head import GateHead

W, N = previous.W, previous.N
G, U = "guarded", "unguarded"
CLOCKS = (1, 2)
TOL = 5e-11


def readonly(a):
    a.setflags(write=False)
    return a


@dataclass(frozen=True)
class Tape:
    counts: tuple
    x: np.ndarray
    q: np.ndarray
    m: np.ndarray
    released: np.ndarray
    held: np.ndarray
    rates: np.ndarray

    def digest(self):
        h = sha256()
        for a in (self.x, self.q, self.m, self.released, self.held, self.rates):
            h.update(a.tobytes(order="C"))
        return h.hexdigest()


def source():
    first = previous.tape()[: W + 9]
    counts = tuple(
        first + [(2, 0, 2, 0)] * 3 + [(2, 2, 2, 2)] * 2 + [(3, 3, 3, 3)] + [(5, 1, 1, 5)] * 13
    )
    x = np.tile(np.repeat(previous.CELLS, N, axis=0), (2, 1)).astype(np.uint8)
    r = np.array(counts)
    cohort = (np.arange(N) < r[:, :, None]).reshape(len(r), -1).astype(np.int8)
    labels = np.tile(cohort[:, :, None], (1, 2, 2))
    labels[:, :, 1] = np.arange(len(x)) % 2
    labels[W:, 32:, 0] = -1
    labels[W:, :, 1] = -1
    known_law = np.repeat((r + 1) / (N + 2), N, axis=1)
    return Tape(
        counts, *map(readonly, (x, np.full((64, 4), 0.25), np.full(64, 0.5), labels, cohort, known_law))
    )


def nll(p, y):
    return -np.sum(y * np.log(p) + (1 - y) * np.log1p(-p), axis=1)


def frozen_scores(values):
    # All fixtures have identical logits within a covariate cell and across cohorts.
    return None if values is None else tuple(values[:32:N])


def live_state(head):
    e = head._engine
    r = e._review
    review = (
        None
        if r is None
        else (
            r["origin"],
            r["edit"],
            r["incumbent_tree"],
            r["nominee_tree"],
            r["parent_tree"],
            tuple(r["issued"]),
            r["panels_used"],
            r["cumulative_known_a"],
            r["cumulative_gain"],
            r.get("cumulative_gain_tp"),
            r.get("cumulative_gain_pi"),
        )
    )
    inflight = tuple(
        (t, st["origin"], st["index"], *(frozen_scores(st[k]) for k in ("a", "sa", "pa")))
        for t, st in e._pending.items()
    )
    return (e.tree, tuple(block[0] for block in e._history), review, inflight)


@dataclass
class PathRun:
    predictions: np.ndarray
    losses: np.ndarray
    states: list
    closures: dict
    terminal: list


def literal(tape, delay, first, k):
    """Start over for every k. Only the selector consulted at release is changed."""
    other = U if first == G else G
    head = GateHead(2, first, delay, W)
    predictions, states, terminal = [], [], []
    closures = {}
    n = len(tape.counts)
    for t in range(n):
        current = t - W + 1
        head._engine.policy = first if current <= k else other
        if t >= delay:
            report = head.release(t - delay, tape.released[t - delay])
            if report["review"] is not None:
                closures[current] = report["review"]
        issued = head.issue(t, tape.q, tape.x, m=tape.m)
        if t >= W:
            predictions.append(issued.a_probabilities[32:].copy())
            states.append(live_state(head))
    for t in range(n - delay, n):
        report = head.release(t, tape.released[t], terminal=True)
        if report["review"]:
            terminal.append(report["review"])
    assert all(r["effective_issue_id"] is None and not r["installed"] for r in terminal)
    p = np.array(predictions)
    return PathRun(
        p, np.column_stack((nll(p, tape.held[W:]), nll(p, tape.rates[W:]))), states, closures, terminal
    )


def from_counts(tree, counts):
    offsets = np.array(previous.OFF)[previous.route(tree)]
    return sum(N * np.logaddexp(0, offsets) - counts * offsets)


def check_endpoint(run, tape, delay, guarded):
    # A second implementation enumerates all admissible tree edits using four-cell counts.
    r = previous.simulate(tape.counts, delay, guarded)
    assert [s[0] for s in run.states] == r.trees[W:]
    np.testing.assert_allclose(run.losses[:, 0], r.losses[W:], rtol=0, atol=TOL)
    expected = [
        from_counts(t, N * (np.array(c) + 1) / (N + 2)) for t, c in zip(r.trees[W:], tape.counts[W:])
    ]
    np.testing.assert_allclose(run.losses[:, 1], expected, rtol=0, atol=TOL)


def all_switches(tape, delay, first, horizons):
    length = len(tape.counts) - W
    paths = [literal(tape, delay, first, k) for k in range(length + 1)]
    check_endpoint(paths[0], tape, delay, first == U)
    check_endpoint(paths[-1], tape, delay, first == G)
    sign = 1 if first == G else -1
    diagonal = np.zeros((length, length, 2))
    events = []
    for i, (before, after) in enumerate(zip(paths, paths[1:])):
        t = i + 1
        np.testing.assert_array_equal(before.predictions[:i], after.predictions[:i])
        assert before.states[:i] == after.states[:i]
        raw = sign * (before.losses - after.losses)
        assert not np.any(raw[:i])
        diagonal[i, : length - i] = raw[i:]
        if before.states[i] == after.states[i]:
            assert before.states[i:] == after.states[i:]
            np.testing.assert_array_equal(before.predictions, after.predictions)
            continue
        r0, r1 = before.closures[t], after.closures[t]
        for key in (
            "origin",
            "block_id",
            "reason",
            "incumbent_tree",
            "nominee_tree",
            "parent_tree",
            "panels_used",
            "issued_issue_ids",
            "gain_ti",
            "gain_tp",
            "gain_pi",
            "dispositions",
        ):
            assert r0[key] == r1[key]
        assert r0["origin"] < r0["block_id"] + delay == W + i
        assert r0["edit"] == "split" and r0["reason"] == "upper"
        assert r0["dispositions"][U] == "T" and r0["dispositions"][G] in ("P", "I")
        # A full pending ticket from the preceding issue (possibly partly consumed) survives.
        prior = after.states[i - 1][2]
        assert prior[0] == r0["origin"] and prior[3:5] == (r0["nominee_tree"], r0["parent_tree"])
        assert prior[6] + 1 == r0["panels_used"]
        assert prior[5] == tuple(r0["issued_issue_ids"])
        early, late = raw[i : i + 3].sum(axis=0), raw[i + 3 :].sum(axis=0)
        events.append((t, r0["origin"] - W + 1, r0["panels_used"], r0["dispositions"][G], early, late))
        if horizons:
            print(
                " individual horizons",
                first,
                delay,
                t,
                np.round(diagonal[i, : length - i].T, 6).tolist(),
            )
    total = diagonal.sum(axis=(0, 1))
    by_issue = sum((sign * (a.losses - b.losses) for a, b in zip(paths, paths[1:])))
    np.testing.assert_allclose(by_issue, sign * (paths[0].losses - paths[-1].losses), atol=TOL, rtol=0)
    np.testing.assert_allclose(total, by_issue.sum(axis=0), atol=TOL, rtol=0)
    early, late = diagonal[:, :3].sum(axis=(0, 1)), diagonal[:, 3:].sum(axis=(0, 1))
    np.testing.assert_allclose(early + late, total, atol=TOL, rtol=0)
    print(
        "lag/prefix",
        delay,
        first,
        "switch t/origin/looks/guarded action, early, later, total (observed/true)",
    )
    for t, o, looks, role, e, l in events:
        print(t, o, looks, role, *(np.round(z, 6).tolist() for z in (e, l, e + l)))
    print(
        "sum early, later, later-minus-early, total",
        *(np.round(z, 6).tolist() for z in (early, late, late - early, total)),
    )
    return paths, events, late - early, total


def truncated_horizon(tape):
    """The first fork closes in drain with five issues, then gains one panel per extra issue."""
    for length in (5, 6, 7, 8):
        end = W + length
        cut = replace(
            tape,
            counts=tape.counts[:end],
            released=tape.released[:end],
            held=tape.held[:end],
            rates=tape.rates[:end],
        )
        u, g = (literal(cut, 2, rule, length) for rule in (U, G))
        gain = u.losses - g.losses
        if length == 5:
            assert [r["decision_role"] for r in u.terminal] == ["T"]
            assert [r["decision_role"] for r in g.terminal] == ["P"]
        np.testing.assert_array_equal(u.predictions[:5], g.predictions[:5])
        np.testing.assert_allclose(
            gain.sum(axis=0),
            (length - 5) * np.array([0.15655384701321, 0.10655384701321]),
            rtol=0,
            atol=TOL,
        )


def main(horizons=False):
    tape = source()
    digest = tape.digest()
    length = len(tape.counts) - W
    print("scored panels, held hours, common input SHA-256", length, 32 * length, digest)
    truncated_horizon(tape)
    for d in CLOCKS:
        h, gh, excess_g, total_g = all_switches(tape, d, G, horizons)
        j, uj, excess_u, total_u = all_switches(tape, d, U, horizons)
        np.testing.assert_array_equal(h[0].predictions, j[-1].predictions)
        np.testing.assert_array_equal(h[-1].predictions, j[0].predictions)
        np.testing.assert_allclose(total_g, total_u, atol=TOL, rtol=0)
        print("endpoint losses U/G (observed/true)", h[0].losses.sum(axis=0), h[-1].losses.sum(axis=0))
        if d == 2:
            assert [v[0] for v in gh] == [6, 14, 16] and [v[0] for v in uj] == [6, 15]
            assert np.all(excess_g > [9, 4]) and np.all(excess_u < [-4, -7])
            assert np.all(gh[0][-1] + gh[0][-2] > [13, 7])
            assert np.all(uj[0][-1] + uj[0][-2] < [-1, -7])
            assert any(e[0] * (e[0] + l[0]) < 0 for *_, e, l in gh)
        if d == 1:
            assert any(event[3] == "I" for event in uj)
    assert tape.digest() == digest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--horizons", action="store_true", help="print the per-switch per-issue contributions"
    )
    main(parser.parse_args().horizons)
