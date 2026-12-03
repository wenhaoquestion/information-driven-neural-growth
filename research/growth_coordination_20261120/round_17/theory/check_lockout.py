"""Exact small-panel witnesses for sequential confirmation on the full triple catalog."""

from dataclasses import dataclass
from functools import cache
from itertools import combinations, product
import math
from pathlib import Path
import sys

import numpy as np

WARM, END = 24, 82
GATE = math.log(10)
EMPTY = ((), 0.0)
TRIPLES = list(combinations(range(12), 3))
U = (0, 1)
X = (0, 1, 2)
W = (0, 1, 4)
PROTO = Path(__file__).resolve().parents[1] / "prototype"


def sig(v):
    return 1 / (1 + np.exp(-v))


def setup(name):
    if name != "lockout":
        z = np.ones((1, 12), dtype=np.int8)
        if name == "coarse_pulse":
            counts = [
                [50] if t < 62 else [34] if t == 62 else [46] if t <= 70 else [52]
                for t in range(END)
            ]
        else:
            counts = [[50] if t < 64 else [43] if t <= 70 else [52] for t in range(END)]
    else:
        z = np.ones((4, 12), dtype=np.int8)
        z[:, [2, 4]] = np.array(list(product((-1, 1), repeat=2)))
        assert np.array_equal(z[:, [2, 4]], np.array([[-1, -1], [-1, 1], [1, -1], [1, 1]]))
        counts = [
            [12] * 4 if t < 56 else [16, 8, 16, 8] if t == 56 else [16, 15, 10, 8]
            for t in range(END)
        ]
    return z, np.asarray(counts)


def signs(z, e):
    return np.prod(z[:, e], axis=1) if e else np.zeros(len(z))


def loss(z, success, n, state):
    edge, d = state
    eta = 1.25 + d * signs(z, edge)
    return float(np.sum(n * np.logaddexp(0.0, eta) - success * eta))


@dataclass
class Trial:
    start: int
    old: tuple
    new: tuple
    sent: list
    used: int = 0
    gain: float = 0.0


def reference(z, counts, L, H, fit):
    # Each feature column is constant on each of the n-type groups. Rank the
    # earliest physical tuple with each sign vector; later aliases always tie.
    reps = {}
    for edge in TRIPLES:
        reps.setdefault(tuple(signs(z, edge)), edge)
    b = 64 // len(z)

    def rank(t, state):
        s = counts[t - L - 3 : t - L + 1].sum(axis=0)
        n = 4 * b
        options = {EMPTY, state}
        for column, edge in reps.items():
            phi = np.asarray(column)
            if fit:

                def grad(d):
                    return float(phi @ (n * sig(1.25 + d * phi) - s))

                if grad(-1) >= 0:
                    d = -1.0
                elif grad(1) <= 0:
                    d = 1.0
                else:
                    lo, hi = -1.0, 1.0
                    while hi - lo > 1e-12:
                        mid = (lo + hi) / 2
                        if grad(mid) >= 0:
                            hi = mid
                        else:
                            lo = mid
                    d = (lo + hi) / 2
                options.add((edge, d) if d else EMPTY)
            else:
                options.update((edge, d) for d in (-1.0, -0.5, 0.5, 1.0))
        values = {a: round(loss(z, s, n, a), 10) for a in options}
        v = min(values.values())
        return state if values[state] == v else min(a for a in options if values[a] == v)

    active = EMPTY
    trial = None
    states = {}
    sent = {}
    events = []
    obs = {}
    discard = set()
    counterfactual = {}
    for t in range(WARM, len(counts) + L):
        due = t - L
        if due in sent and due not in discard:
            assert trial and trial.start == sent[due]
            g = loss(z, counts[due], b, trial.old) - loss(z, counts[due], b, trial.new)
            trial.used += 1
            trial.gain += g
            terminal = t >= len(counts)
            reason = (
                "upper"
                if trial.gain >= GATE
                else "lower"
                if trial.gain <= -GATE
                else "horizon"
                if trial.used == H
                else "terminal_censored"
                if terminal and due == trial.sent[-1]
                else None
            )
            if reason:
                overlap = tuple(i for i in trial.sent if i > due)
                discard.update(overlap)
                events.append(
                    (
                        trial.start,
                        due,
                        None if terminal else t,
                        trial.old,
                        trial.new,
                        trial.used,
                        trial.gain,
                        reason,
                        overlap,
                    )
                )
                if reason == "upper" and not terminal:
                    active = trial.new
                trial = None
        if t >= len(counts):
            continue
        states[t] = active
        obs[t] = loss(z, counts[t], b, active)
        if trial is None:
            new = rank(t, active)
            if new != active:
                trial = Trial(t, active, new, [])
        else:
            counterfactual[t] = rank(t, active)
        if trial and len(trial.sent) < H:
            trial.sent.append(t)
            sent[t] = trial.start
    return dict(
        states=states, events=events, sent=sent, discard=discard, obs=obs, wait_rank=counterfactual
    )


@cache
def cube_risk(coef, state):
    z = np.array(list(product((-1, 1), repeat=12)), dtype=np.int8)
    ans = 0.0
    for e in (-1, 1):
        parent = 0.4 * e + 0.65 * z[:, 3] + signs(z, U)
        truth = sig(parent + coef * signs(z, X))
        eta = parent + state[1] * signs(z, state[0])
        ans += 32 * float(np.mean(np.logaddexp(0.0, eta) - truth * eta))
    return ans


def native(z, counts, L, H, fit, ref):
    from amplitude_head import AmplitudeHead

    mode = f"{'fitted' if fit else 'coarse'}_h{H}"
    h = AmplitudeHead(12, mode, L, WARM)
    n = 64 // len(z)
    zz = np.repeat(z, n, axis=0)
    q = np.full(64, sig(0.25))
    state = lambda i, c: (h.physical_terms[i] or (), float(c))

    def same(actual, wanted):
        assert actual[0] == wanted[0] and abs(actual[1] - wanted[1]) < 1.1e-12, (actual, wanted)

    done = []
    dropped = []
    shadows = {}
    offers = {s: b for s, _, _, _, b, *_ in ref["events"]}
    for t in range(len(counts) + L):
        origin = t - L
        if origin >= 0:
            y = np.concatenate([(np.arange(n) < k).astype(np.int8) for k in counts[origin]])
            r = h.release(origin, y, terminal=t >= len(counts))
            g, v = r["progress"], r["review"]
            if g and g["discarded"]:
                assert not g["used"] and g["gain"] is None and g["cumulative_gain"] is None
                dropped.append(origin)
            if v:
                done.append(v)
        if t >= len(counts):
            continue
        panel = h.issue(t, q, zz)
        if t >= WARM:
            assert h.entries[panel.anchor_id] == (*U, 1.0)
            a = state(panel.incumbent_id, panel.incumbent_coef)
            same(a, ref["states"][t])
            eta = 1.25 + a[1] * signs(zz, a[0])
            np.testing.assert_allclose(panel.probabilities, sig(eta), rtol=0, atol=5e-15)
            if panel.shadow_id is not None:
                shadows[t] = panel.review_origin
                wanted = offers[shadows[t]]
                same(state(panel.shadow_id, panel.shadow_coef), wanted)
                np.testing.assert_allclose(
                    panel.shadow_probabilities,
                    sig(1.25 + wanted[1] * signs(zz, wanted[0])),
                    rtol=0,
                    atol=2e-13,
                )
    assert (
        shadows == ref["sent"]
        and sorted(dropped) == sorted(ref["discard"])
        and len(done) == len(ref["events"])
    )
    for receipt, (start, due, effective, a, b, used, gain, reason, overlap) in zip(
        done, ref["events"]
    ):
        assert (
            receipt["origin"],
            receipt["block_id"],
            receipt["panels_used"],
            receipt["reason"],
            tuple(receipt["discarded_issue_ids"]),
        ) == (start, due, used, reason, overlap)
        assert receipt["effective_issue_id"] == (effective if reason == "upper" else None)
        assert receipt["terminal"] == (effective is None)
        assert receipt["qualified"] == (reason == "upper") and receipt["installed"] == (
            reason == "upper" and effective is not None
        )
        assert abs(receipt["cumulative_gain"] - gain) < 1e-8
        same(state(receipt["incumbent_id"], receipt["incumbent_coef"]), a)
        same(state(receipt["nominee_id"], receipt["nominee_coef"]), b)
    work = h.accounting()["scored"]
    assert work["shadow_rows_issued"] == 64 * len(shadows)
    assert work["discarded_shadow_rows"] == 64 * len(dropped)
    assert work["used_shadow_rows"] == 64 * (len(shadows) - len(dropped))
    assert work["pending_payload_bytes_written"] == 64 * (
        (len(counts) - WARM) * 20 + 16 * len(shadows)
    )


def run(name, L, fit):
    z, counts = setup(name)
    pulse = name != "lockout"
    arms = {H: reference(z, counts, L, H, fit) for H in (1, 8)}
    for H, path in arms.items():
        native(z, counts, L, H, fit, path)
        print(
            name,
            L,
            ("fitted" if fit else "coarse"),
            H,
            "shadows, discarded",
            len(path["sent"]),
            len(path["discard"]),
        )
        print(
            "  upper crossings",
            [
                (s, r, t, a, b, k, round(g, 5), extra)
                for s, r, t, a, b, k, g, why, extra in path["events"]
                if why == "upper"
            ],
        )
    diff = []
    real = []
    for t in range(WARM, len(counts)):
        truth = 0.0 if t < 56 or (pulse and t >= 72) else -0.625 if pulse else -1.0
        diff.append(cube_risk(truth, arms[8]["states"][t]) - cube_risk(truth, arms[1]["states"][t]))
        real.append(arms[8]["obs"][t] - arms[1]["obs"][t])
    groups = ((56, 72), (72, END)) if pulse else ((56, 70), (70, END))
    print(
        "  H8 minus H1 cube/observed by issue range",
        [
            (
                a,
                b,
                round(sum(diff[a - WARM : b - WARM]), 7),
                round(sum(real[a - WARM : b - WARM]), 7),
            )
            for a, b in groups
        ],
    )
    if name == "lockout" and not fit:
        blocked = 60 if L == 2 else 59
        assert arms[8]["wait_rank"][blocked] == (X, -0.5) and arms[8]["states"][blocked] == EMPTY
    if (name == "coarse_pulse" and not fit or name == "fitted_pulse" and fit) and L == 2:
        crossing = next(r for r in arms[8]["events"] if r[7] == "upper")
        assert crossing[1] == 70 and crossing[2] == 72 and crossing[-1] == (71,)
        assert all(a == EMPTY for a in arms[1]["states"].values())
    return arms


if __name__ == "__main__":
    sys.path.insert(0, str(PROTO))
    for name, L, fit in product(("lockout", "coarse_pulse", "fitted_pulse"), (2, 1), (False, True)):
        run(name, L, fit)
    z, counts = setup("coarse_pulse")
    short = counts[:72]
    path = reference(z, short, 2, 8, False)
    assert path["events"][-1][0:3] == (64, 70, None) and path["events"][-1][7:] == ("upper", (71,))
    assert all(state == EMPTY for state in path["states"].values())
    native(z, short, 2, 8, False, path)
    print("Verified 24 native paths and a terminal qualification without service")
