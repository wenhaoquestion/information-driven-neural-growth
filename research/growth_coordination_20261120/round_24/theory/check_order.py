"""Three small three-feature tapes using the frozen R22 stump bank and R24 literal gate."""

from dataclasses import dataclass
from itertools import combinations, product
from math import log
from pathlib import Path
import sys

import numpy as np

ROUND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROUND.parent / "round_22/prototype"))
sys.path.insert(0, str(ROUND / "prototype"))
from gate_head import GateHead
from residual_fixture import Oracle, index_state
from residual_head import ResidualHead

WARM = 24
CELLS = np.array(list(product((0, 1), repeat=3)), dtype=np.uint8)
X = np.tile(np.repeat(CELLS, 4, axis=0), (2, 1))
Q = np.full((64, 4), 0.25)
M = np.full(64, 0.5)
GRID = np.array([-1.5, -1, -0.5, -0.25, -0.125, 0, 0.125, 0.25, 0.5, 1, 1.5])
TOPS = [()] + [(i,) for i in range(3)] + list(combinations(range(3), 2))
IDS = {
    key: np.array([sum(int(c[j]) * 2 ** (len(key) - i - 1) for i, j in enumerate(key)) for c in CELLS])
    for key in TOPS
}
WHOLE, NEST = log(20), log(10)


def table(values, wrong_stump=False):
    return np.array(
        [values[2 * (int(x) ^ int(z) if wrong_stump else int(x)) + int(w)] for x, z, w in CELLS]
    )


def tape(case):
    crossed = case == "wrong first stump"
    warm = table((0, 1, 3, 4) if case == "veto" else (1, 1, 2, 4), crossed)
    early = table((0, 0, 0, 4) if crossed else (0, 0, 3, 4), crossed)
    late = np.array([3 if x != z else 1 for x, z, w in CELLS])
    return np.array([warm] * WARM + [early] * 8 + ([] if case == "veto" else [late] * 22))


def label_block(k, warm):
    once = (np.arange(4) < k[:, None]).reshape(-1).astype(np.int8)
    a = np.tile(once, 2)
    b = (np.arange(64) % 2).astype(np.int8)
    if not warm:
        a[32:] = -1
        b[:] = -1
    return np.column_stack((a, b)), once


def assert_close(x, y):
    np.testing.assert_allclose(x, y, atol=2e-10, rtol=0)


def check_fit(hist, options, counts, prices):
    """Reconstruct all penalized leaf objectives from counts and original bank prices."""
    source = np.array(hist)
    size = np.where(source < WARM, 8, 4)[:, None, None]
    npos = counts[source, :, None] * (size / 4)
    z = np.log(prices[source] / (1 - prices[source]))[:, :, None] + GRID
    rows = (size * np.logaddexp(0, z) - npos * z).sum(axis=0)
    for top, f in options.items():
        groups = IDS[top]
        for i, offset in enumerate(f.state[1]):
            known = int(size.sum()) * sum(groups == i)
            assert known == f.counts[i] and known >= 8
            losses = rows[groups == i].sum(axis=0) + GRID**2 / 2
            assert_close(losses, f.costs[i])
            assert_close(losses[GRID == offset], min(losses))


@dataclass
class Run:
    opens: dict
    reviews: dict
    states: list
    losses: np.ndarray
    prices: np.ndarray


def run(case, d, mode):
    counts = tape(case)
    head = GateHead(3, "bank", d, WARM)
    policy = Oracle(3, mode, d, WARM)
    native = ResidualHead(3, mode, d, WARM)
    states = []
    out = []
    prices = []
    opens = {}
    reviews = {}

    def release(t, terminal):
        y, _ = label_block(counts[t], t < WARM)
        head.release(t, y, terminal=terminal)
        stage, rev = policy.release(t, y[:, 0], terminal)
        check = native.release(t, y, terminal=terminal)["review"]
        assert (check is None) == (rev is None)
        if rev is not None:
            assert (check["decision_role"], check["effective_issue_id"], check["post_state"]) == (
                rev["role"],
                rev["effective"],
                index_state(rev["post"]),
            )
            o = rev["origin"]
            reviews[o] = rev
            n = min(4, len(counts) - o)
            assert rev["known"] == 32 * n and rev["decisive"] == o + n - 1
            assert rev["terminal"] == (o + 3 + d >= len(counts))
            if rev["installed"]:
                assert rev["effective"] == o + 3 + d
            fitted = rev["states"]
            totals = {}
            for role, (top, offsets) in fitted.items():
                off = np.array(offsets)[IDS[top]]
                total = 0.0
                for r in range(o, o + n):
                    z = np.log(prices[r] / (1 - prices[r])) + off
                    total += sum(4 * np.logaddexp(0, z) - counts[r] * z)
                totals[role] = total
                assert_close(total, rev["loss"][role])
            refit = totals["I"] - totals["R"] >= WHOLE
            can = (
                "T" in totals
                and totals["I"] - totals["T"] >= WHOLE
                and all(totals[k] - totals["T"] >= NEST for k in ("R", "S0", "S1") if k in totals)
            )
            role = ("T" if can else "R" if refit else "I") if n == 4 else "censored"
            assert role == rev["role"]

    for t in range(len(counts)):
        if t >= d:
            release(t - d, False)
        p = head.issue(t, Q, X, m=M)
        b = p.a_probabilities
        prices.append(b[:32:4])
        assert_close(b, np.tile(np.repeat(prices[t], 4), 2))
        issued = policy.issue(t, p.probabilities, b, X)
        native_issue = native.issue(t, b, X, joint=p.probabilities)
        assert native_issue.state == index_state(issued["state"])
        assert_close(native_issue.a_probabilities, issued["a"])
        for role, state in issued["roles"].items():
            assert native_issue.role_states[role] == index_state(state)
            assert_close(native_issue.role_a_probabilities[role], issued["prob"][role])
        if t >= WARM and (t - WARM) % (3 + d) == 0:
            hist = list(range(t - d - 3, t - d + 1))
            assert hist == [v[0] for v in policy.history[-4:]]
            fit = policy.fit_at_open
            check_fit(hist, fit, counts, np.array(prices))
            roles = policy.ticket["roles"].copy()
            incumbent = roles["I"][0]
            eligible = [
                top
                for top in TOPS
                if set(incumbent) < set(top) and (mode == "direct" or len(top) == len(incumbent) + 1)
            ]
            assert roles["R"] == fit[incumbent].state
            if eligible:
                top = min(eligible, key=lambda k: (fit[k].value, len(k), k))
                assert roles["T"] == fit[top].state
                if not incumbent and len(top) == 2:
                    assert all(roles["S" + str(j)] == fit[(key,)].state for j, key in enumerate(top))
            else:
                assert "T" not in roles
            opens[t] = (roles, {top: f.value for top, f in fit.items()})
        if t >= WARM:
            states.append(issued["state"])
            held = label_block(counts[t], False)[1]
            p = issued["a"][32:]
            out.append(-np.where(held, np.log(p), np.log1p(-p)).sum())
            truth = np.repeat(counts[t] / 4, 4)
            assert_close(out[-1], -sum(truth * np.log(p) + (1 - truth) * np.log1p(-p)))
            top, off = issued["state"]
            indexed = np.array(off)[IDS[top]]
            p0 = np.repeat(prices[t], 4)
            assert np.array_equal(p[np.repeat(indexed, 4) == 0], p0[np.repeat(indexed, 4) == 0])
    for t in range(len(counts) - d, len(counts)):
        release(t, True)
    return Run(opens, reviews, states, np.array(out), np.array(prices))


def describe(a):
    for o, entry in a.reviews.items():
        gains = entry["gains"]
        roles = entry["states"]
        print(
            " open",
            o,
            "T",
            roles.get("T"),
            "R",
            roles["R"],
            "S0/S1",
            roles.get("S0"),
            roles.get("S1"),
            "gains",
            tuple(
                round(gains[k], 6) if gains[k] is not None else None
                for k in ("ti", "tr", "ts0", "ts1", "ri")
            ),
            "choice",
            entry["role"],
            "first served",
            entry["effective"],
        )


def main():
    for case in ("wrong pair", "wrong first stump", "veto"):
        for d in (2, 1):
            staged, direct = (run(case, d, k) for k in ("staged", "direct"))
            assert np.array_equal(staged.prices, direct.prices)
            print(
                case,
                "lag",
                d,
                "staged/direct held losses",
                round(sum(staged.losses), 6),
                round(sum(direct.losses), 6),
                "gain",
                round(sum(staged.losses - direct.losses), 6),
            )
            for mode, one in (("staged", staged), ("direct", direct)):
                print(
                    " ",
                    mode,
                    "opening 24 penalized objectives",
                    {k: round(v, 6) for k, v in one.opens[24][1].items()},
                )
                describe(one)
            first_s = staged.reviews[24]
            first_d = direct.reviews[24]
            if case == "wrong pair":
                assert first_s["states"]["T"][0] == (0,) and first_d["states"]["T"][0] == (0, 2)
                assert first_s["role"] == first_d["role"] == "T"
                if d == 2:
                    assert staged.reviews[29]["role"] == "I"
                    assert (
                        staged.reviews[34]["post"][0] == (0, 1)
                        and staged.reviews[34]["effective"] == 39
                    )
                    assert sum(staged.losses - direct.losses) < -46
                else:
                    assert (
                        staged.reviews[28]["post"][0] == (0, 2)
                        and sum(staged.losses - direct.losses) > 25
                    )
            elif case == "wrong first stump":
                assert first_s["states"]["T"][0] == (2,) and first_d["states"]["T"][0] == (0, 1)
                assert first_s["role"] == first_d["role"] == "T"
                assert all(2 in st[0] for st in staged.states[3 + d :])
                assert sum(staged.losses - direct.losses) > 120
            else:
                assert first_s["role"] == "T" and first_s["states"]["T"][0] == (0,)
                assert first_d["role"] == "I" and first_d["states"]["T"][0] == (0, 2)
                assert first_d["gains"]["ti"] > 9 and 2 < first_d["gains"]["ts0"] < NEST
            if case != "veto":
                assert_close(staged.prices[37:], 0.5)
    correct = 32 * (np.logaddexp(0, 1) - 0.75)
    fixed = 32 * log(2)
    print(
        "stationary balanced tail: optimal grid XZ, optimum wrong projection, penalty in held nats/block",
        correct,
        fixed,
        fixed - correct,
    )
    assert fixed - correct > 4


if __name__ == "__main__":
    main()
